"""W1589 Phase 2 原子事务正反例（方案 §5.3/§7 注入 1-3）.

注入 1 并发取号不重号（锁互斥+单在途锚预检）；注入 2 认领失败不回滚出脏号
（abandoned 封存·号不复用）；注入 3 中断续跑（tx_resume 幂等）；双保险②交叉校验
（在途缺 claimed=违例·abandoned 不在在途面）；DONE_PREFIXES 收 abandoned。
"""
import json
import pathlib
import sys
import threading

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import tx_reserve as tx  # noqa: E402
from tx_reserve import TxError  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
from utils import gate_common as gc  # noqa: E402

_ORIG_RUNNER_SPEC = tx._runner_spec  # 真实 spec 生成路径（回归测锁用）


@pytest.fixture()
def env(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.md"
    ledger.write_text(
        "# 台账\n| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |\n"
        "|---|---|---|---|---|---|---|\n"
        "| W1584 | 旧批 | h | — | 已收官 | s | t |\n", encoding="utf-8")
    events = tmp_path / "events.jsonl"
    events.write_text("", encoding="utf-8")
    handover = tmp_path / "HANDOVER.md"
    handover.write_text("> **当前在途 = 无**（占位说明）\n", encoding="utf-8")

    def fake_spec(root, w, title):
        out = root / "scripts" / "output"
        out.mkdir(parents=True, exist_ok=True)
        (out / ("_w%d_spec.json" % w)).write_text("{}", encoding="utf-8")

    # monkeypatch 收口（原为直接赋值 ⇒ 泄漏到同进程其它测试）
    monkeypatch.setattr(tx, "_runner_spec", fake_spec)
    return {"root": tmp_path, "ledger": ledger, "events": events,
            "handover": handover, "lock": tmp_path / "lock", "session": "t"}


def _reset_handover(env):
    env["handover"].write_text("> **当前在途 = 无**（占位说明）\n", encoding="utf-8")


def test_happy_path_four_actions(env):
    w = tx.tx_reserve(title="t1", **env)
    assert w == 1585
    led = env["ledger"].read_text(encoding="utf-8")
    assert "| W1585 |" in led and "在途" in led
    assert "W1585" in env["handover"].read_text(encoding="utf-8")
    evs = tx.read_events(env["events"])
    assert [e["to_state"] for e in evs] == ["claimed"]
    spec = env["root"] / "scripts" / "output" / "_w1585_spec.json"
    assert spec.exists()


def test_inject1_concurrent_distinct_numbers(env):
    results = []
    barrier = threading.Barrier(2)

    def racer(n):
        barrier.wait()
        try:
            results.append(("w", tx.tx_reserve(title="c%d" % n, **env)))
        except TxError as e:
            results.append(("err", str(e)))

    ths = [threading.Thread(target=racer, args=(i,)) for i in range(2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    ws = [v for k, v in results if k == "w"]
    assert len(ws) == 1          # 单在途锚+锁互斥 ⇒ 恰一成功
    assert ws == [1585]          # max+1
    # 败者在写行前被拒 ⇒ 无脏行无 abandoned
    assert "abandoned" not in [e.get("to_state")
                               for e in tx.read_events(env["events"])]
    assert len(env["ledger"].read_text(encoding="utf-8").splitlines()) == 5


def test_inject2_abandoned_sealed_not_reused(env):
    _reset_handover(env)
    with pytest.raises(TxError):
        tx.tx_reserve(title="t3", fail_at="spec", **env)
    # claimed 事件在事务尾部落账——中途失败即只有 abandoned（事务未成）
    states = [e.get("to_state") for e in tx.read_events(env["events"])]
    assert states == ["abandoned"]
    led = env["ledger"].read_text(encoding="utf-8")
    assert "abandoned（封存·不复用）" in led
    # 号不复用：下一号 = 封存号 + 1（独立环境自 101 起）
    w = tx.tx_reserve(title="t4", **env)
    assert w == 1586
    assert not gc.is_inflight_status("abandoned（封存·不复用）")


def test_inject3_resume_after_interruption(env):
    _reset_handover(env)
    with pytest.raises(TxError):
        tx.tx_reserve(title="t5", fail_at="handover", **env)
    _reset_handover(env)
    w = tx.tx_resume(1590, title="t5r", **env)
    assert w == 1590
    evs = tx.read_events(env["events"])
    assert any(e.get("batch") == "W1590" and e.get("to_state") == "claimed"
               for e in evs)
    # 幂等：再 resume 不加事件
    n = len(evs)
    tx.tx_resume(1590, title="t5r", **env)
    assert len(tx.read_events(env["events"])) == n


def test_cross_check_missing_claimed_is_violation(env):
    tx.tx_reserve(title="t1", **env)
    assert tx.check_claimed_events(env["ledger"], env["events"]) == []
    # 改造：claimed 事件抹去 → 同号在途即违例
    evs = tx.read_events(env["events"])
    env["events"].write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in evs
                  if e.get("to_state") != "claimed") + "\n", encoding="utf-8")
    assert tx.check_claimed_events(env["ledger"], env["events"]) == [1585]


def test_done_prefixes_contains_abandoned():
    """拍板④：abandoned 为终态词（不在在途面）——防重演 W1545 词表外自造态。"""
    assert "abandoned" in gc.DONE_PREFIXES
    assert not gc.is_inflight_status("abandoned（封存·不复用）")
    assert gc.is_inflight_status("在途（认领·未收官）")


def test_wrapper_assert_red_without_claimed(env, capsys):
    """双保险①：旧入口 wrapper 在缺 claimed 事件时必须 exit 1（绕行=红）。"""
    with pytest.raises(SystemExit):
        tx.assert_claimed_event(1585, env["events"])
    out = capsys.readouterr().out
    assert "tx_reserve.py" in out


# ---- W1589 续接根修（2026-12-31）：epoch 判据 / 真实 spec 路径 / regsurface ⑦ ----

def test_epoch_skips_pre_event_layer_history(env):
    """事件层启用前（< 1585）的历史在途行不误报（实测 W1545 等 5 条）；
    epoch 后的在途行缺 claimed 才算违例。"""
    with env["ledger"].open("a", encoding="utf-8") as f:
        f.write("| W1545 | 历史遗留进行中 | — | — | **进行中**（待提交） | s | t |\n")
        f.write("| W1600 | 新在途无事件 | — | — | 在途（认领·未收官） | s | t |\n")
    viol = tx.check_claimed_events(env["ledger"], env["events"])
    assert 1545 not in viol        # 历史行不追溯
    assert viol == [1600]


def test_epoch_constant_matches_real_event_log_head():
    """同源锁：EVENT_LOG_EPOCH_BATCH == 真实 _batch_events.jsonl 首笔 batch 号。"""
    import batch_events as be
    real = (pathlib.Path(__file__).resolve().parent.parent.parent
            / "scripts" / "output" / "_batch_events.jsonl")
    evs = tx.read_events(real)
    assert evs, "真实事件日志为空"
    assert int(evs[0]["batch"][1:]) == be.EVENT_LOG_EPOCH_BATCH


def test_real_runner_spec_end_to_end(env, monkeypatch):
    """W1589 续接根修回归：tx_reserve 走真实 release_prep.init_spec（非 fake）。

    病根：_runner_spec 原以 subprocess 调 `release_prep.py --init` ⇒ 触发 release_prep
    的绕行检测 wrapper（断言 claimed 事件已落）⇒ 而 claimed 在事务尾部落账 ⇒ 事务必败。
    修法=直接 import 调 init_spec（wrapper 只拦 CLI 手工绕行）。本测锁真实路径端到端成功。
    """
    monkeypatch.setattr(tx, "_runner_spec", _ORIG_RUNNER_SPEC)
    w = tx.tx_reserve(title="real-spec", **env)
    spec_f = env["root"] / "scripts" / "output" / ("_w%d_spec.json" % w)
    assert spec_f.is_file()
    data = json.loads(spec_f.read_text(encoding="utf-8"))
    assert data["batch"] == "W%d" % w
    assert data["title"] == "real-spec"


def test_regsurface_item7_claimed_crosscheck(tmp_path, monkeypatch):
    """regsurface ⑦（W1589 双保险②）：在途认领行无 claimed=FAIL；补 claimed 后过；
    已收官行 ⑦ 不适用（不误伤历史收官批）。"""
    import check_registration_surface as reg
    led = tmp_path / "docs" / "00-导读" / "W批次编号对账表.md"
    led.parent.mkdir(parents=True)
    led.write_text(
        "| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |\n"
        "|---|---|---|---|---|---|---|\n"
        "| W1589 | 样例 | — | — | 在途（认领·未收官） | s | t |\n"
        "| W1580 | 旧批 | h | W1580 | **已收官** | s | t |\n", encoding="utf-8")
    out = tmp_path / "scripts" / "output"
    out.mkdir(parents=True)
    ev = out / "_batch_events.jsonl"
    ev.write_text("", encoding="utf-8")
    monkeypatch.setattr(reg, "ROOT", str(tmp_path))
    fails = reg._check_claimed_event("1589")
    assert any("⑦" in f for f in fails), fails
    ev.write_text(json.dumps({"batch": "W1589", "to_state": "claimed"}) + "\n",
                  encoding="utf-8")
    assert reg._check_claimed_event("1589") == []
    assert reg._check_claimed_event("1580") == []   # 已收官：⑦ 不适用


# ---- W1590 首跑回归锁（Phase 2 tx_reserve 首次真跑暴露 B1/B2 两缺陷）----

def test_set_handover_realistic_contract_line_untouched(tmp_path):
    """B1：维护契约行里的示例文「当前在途 = 无|W####」不得被当锚点改写（旧实现命中它
    把契约行改没、真锚点没动）；B2：锚点 `**当前在途 = W####**` 粗体止于号码（title 入
    括号），否则 batch_closeout 的 clear_handover_inflight_text 匹配不到 ⇒ closestatus
    翻不了「无」。"""
    import batch_closeout as bc
    h = tmp_path / "HANDOVER.md"
    contract = "> **维护契约**：§一开头「当前在途 = 无|W####」是机器锚点——说明文"
    anchor = "> **当前在途 = 无**（旧说明）"
    h.write_text(contract + "\n\n" + anchor + "\n", encoding="utf-8")
    tx._set_handover(h, 1590, "W1590 测试批")
    text = h.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[0] == contract                      # 契约行原样不动
    assert lines[2].startswith("> **当前在途 = W1590**（W1590 测试批；")
    assert "W1590 W1590" not in text                 # 标题 W 号不重复进粗体
    assert tx._anchor_token(text) == {1590}
    cleared, changed = bc.clear_handover_inflight_text(text, 1590)
    assert changed and "**当前在途 = 无**" in cleared


def test_set_handover_rejects_missing_or_duplicated_anchor(tmp_path):
    """锚点缺失 / 多锚（B1 事故态）都必须 fail-closed。"""
    h = tmp_path / "HANDOVER.md"
    h.write_text("> 无锚点文\n", encoding="utf-8")
    with pytest.raises(TxError):
        tx._set_handover(h, 1590, "X")
    h.write_text("> **当前在途 = 无**（a）\n> **当前在途 = 无**（b）\n", encoding="utf-8")
    with pytest.raises(TxError):
        tx._set_handover(h, 1590, "X")
