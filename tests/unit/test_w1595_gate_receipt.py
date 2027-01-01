"""W1595：gate 令牌绑定全量收据（schema 3）——W1594 fix 笔根因根修 + 第 73 槽 rss 陈旧修复.

根因（W1594 fix 笔实证）：改令牌 schema 后手工直调 pre_push_gate.write_fingerprint 重写令牌——
令牌 utc 02:34:22Z 与提交 02:34:30Z 仅隔 8 秒，regen→verify→pytest→ci_sim 全量链根本没跑
⇒ CHANGELOG 改了 site/rss.xml 未跟（第 73 槽红）却持 all-green 令牌过 pre-push。
同批发现第二缺口：--skip-regen 未计入 partial，可产出「真全量·推送判据」令牌却不跑 regen。

覆盖：
  · valid_receipt 纯函数矩阵（写入方 fail-fast 与校验方 fail-closed 同源判据）
  · write_fingerprint 无收据/收据不全 ⇒ 拒写且零落盘；有效收据 ⇒ schema 3 嵌 run
  · make_receipt：用户 --skip-* ⇒ None；ci_sim 因树脏自跳过 ⇒ 带成因收据（链的结构性形态）
  · plan_run：--skip-regen 计入 partial
  · decide_token：W1594 fix 笔形态（有锚无收据）拒推；legacy 退化规则不破
  · main 接线端到端：净树全量落净收据令牌；树脏自跳过落成因收据令牌；--skip-* 三开关零落盘
  · gate_registry：readerRSS 族 W1594 二犯记账 ⇒ 退出退役候选
"""
import json
import pathlib
import subprocess
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import pre_push_gate as ppg  # noqa: E402
from check_gate_fingerprint import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    RC_PASS,
    RC_REJECT,
    RECEIPT_CAUSE_CI_SIM_DIRTY,
    RECEIPT_STEPS,
    decide_token,
    valid_receipt,
)
from gate_registry import INCIDENTS, retire_candidates  # noqa: E402  # E3 覆盖判据：from-import 形态

RUN_OK = {"partial": False, "partial_cause": "", "steps": {s: "PASS" for s in RECEIPT_STEPS}}
RUN_AUTOSKIP = {"partial": True, "partial_cause": RECEIPT_CAUSE_CI_SIM_DIRTY,
                "steps": dict(RUN_OK["steps"], ci_sim="SKIP")}


def _receipt(**over):
    steps = dict(RUN_OK["steps"], **over.pop("steps", {}))
    base = dict(RUN_OK, steps=steps, summary="s")
    base.update(over)
    return base


# ---------------------------------------------------------------- 单源锁 + 收据判据矩阵

def test_step_order_single_source_lock():
    assert ppg.STEP_ORDER == RECEIPT_STEPS, "编排器步序与收据步集必须同源"


def test_valid_receipt_matrix():
    assert valid_receipt(RUN_OK)
    assert valid_receipt(_receipt(steps={"guardrails": "SKIP", "jscheck": "SKIP"})), "无可检项步 SKIP 不降覆盖"
    assert valid_receipt(RUN_AUTOSKIP), "ci_sim 因树脏自跳过 = 合法成因（链内 gate 节点形态）"
    assert not valid_receipt(None) and not valid_receipt({}) and not valid_receipt("all-green")
    assert not valid_receipt(_receipt(partial=True)), "partial 无成因无效（用户 skip 形态）"
    assert not valid_receipt(_receipt(partial_cause="user_skip")), "未知成因无效"
    assert not valid_receipt(dict(RUN_AUTOSKIP, steps=RUN_OK["steps"])), "成因 ci_sim_dirty_tree 但 ci_sim PASS ⇒ 自相矛盾"
    assert not valid_receipt(dict(RUN_AUTOSKIP, partial=False)), "有成因却 partial=False ⇒ 自相矛盾"
    assert not valid_receipt(_receipt(partial=0)), "partial 须严格布尔（0 不算 False）"
    assert not valid_receipt(_receipt(steps={"ci_sim": "SKIP"})), "净收据下 ci_sim SKIP 无效"
    steps = dict(RUN_OK["steps"])
    del steps["verify"]
    assert not valid_receipt({"partial": False, "partial_cause": "", "steps": steps}), "缺步（verify 没跑）无效"
    assert not valid_receipt(_receipt(steps={"extra": "PASS"})), "多键无效"
    assert not valid_receipt(_receipt(steps={"verify": "SKIP"})), "verify SKIP 无效（非无可检项步）"
    assert not valid_receipt(_receipt(steps={"regen": "SKIP"})), "regen SKIP 无效（W1279 原意）"
    assert not valid_receipt(_receipt(steps={"pytest": "SKIP"})), "pytest SKIP 无效"
    assert not valid_receipt(_receipt(steps={"pytest": "FAIL"})), "任一步 FAIL 无效"
    assert not valid_receipt(dict(RUN_AUTOSKIP, steps=dict(RUN_AUTOSKIP["steps"], verify="FAIL"))), "自跳过不免除其余步红"


# ---------------------------------------------------------------- 写入方 fail-fast

def _stub_writer(monkeypatch, tmp_path):
    monkeypatch.setattr(ppg, "GATE_FINGERPRINT", str(tmp_path / "fp.json"))
    monkeypatch.setattr(ppg, "run", lambda args: (0, "head123abc\n"))
    monkeypatch.setattr(ppg, "_content_anchor", lambda: "ANCHOR")
    monkeypatch.setattr(ppg, "_spec_anchor", lambda: ("scripts/output/_x_spec.json", "S" * 64))
    return tmp_path / "fp.json"


def test_write_refuses_without_receipt(tmp_path, monkeypatch, capsys):
    fp = _stub_writer(monkeypatch, tmp_path)
    assert ppg.write_fingerprint() is False, "W1594 fix 笔形态：手工直调必须拒写"
    assert not fp.exists(), "拒写 = 零落盘"
    assert ppg.write_fingerprint(None) is False
    assert "pre_push_gate.py" in capsys.readouterr().out, "拒写文案须指向全量链入口"
    assert not fp.exists()


def test_write_refuses_bad_receipt(tmp_path, monkeypatch):
    fp = _stub_writer(monkeypatch, tmp_path)
    assert ppg.write_fingerprint(_receipt(partial=True)) is False
    assert ppg.write_fingerprint(_receipt(steps={"verify": "SKIP"})) is False
    assert ppg.write_fingerprint({"partial": False, "steps": "all-green"}) is False
    assert not fp.exists()


def test_write_schema3_embeds_receipt(tmp_path, monkeypatch):
    fp = _stub_writer(monkeypatch, tmp_path)
    assert ppg.write_fingerprint(RUN_OK) is True
    data = json.loads(fp.read_text(encoding="utf-8"))
    assert data["schema"] == 3 and data["steps"] == "all-green"
    assert data["run"] == RUN_OK and valid_receipt(data["run"]), "令牌嵌全量收据且自验有效"
    assert data["content_anchor"] == "ANCHOR" and data["spec_hash"] == "S" * 64
    # W1594 锚字段语义不破：schema 2 的两个锚仍在
    assert {"head", "content_anchor", "spec_rel", "spec_hash"} <= set(data)


# ---------------------------------------------------------------- 收据构造 + partial 口径

def test_make_receipt_semantics():
    results = [(s, "PASS", 1.0, "") for s in RECEIPT_STEPS]
    assert ppg.make_receipt(results, user_skip=True) is None, "用户 --skip-* 没有「真全量」可作证"
    r = ppg.make_receipt(results, user_skip=False)
    assert valid_receipt(r) and r["partial"] is False and r["partial_cause"] == ""
    skip_results = [(s, "SKIP" if s == "ci_sim" else "PASS", 0.0,
                     "工作树有未提交改动" if s == "ci_sim" else "") for s in RECEIPT_STEPS]
    r2 = ppg.make_receipt(skip_results, user_skip=False,
                          ci_sim_auto_note="工作树有未提交改动——预演目标 HEAD 不含本批")
    assert valid_receipt(r2) and r2["partial"] is True and r2["partial_cause"] == RECEIPT_CAUSE_CI_SIM_DIRTY
    bad = [("regen", "PASS", 1.0, ""), ("verify", "FAIL", 2.0, "exit=1")]
    assert not valid_receipt(ppg.make_receipt(bad, user_skip=False)), "FAIL 步进不了有效收据"


def test_skip_regen_counts_as_partial():
    steps, partial, note = ppg.plan_run({"regen": True}, tree_dirty=False)
    assert "regen" not in steps and partial is True and note == ""
    code, verdict, _ = ppg.aggregate([("verify", "PASS", 1.0, "")], partial=partial)
    assert code == 0 and "非推送判据" in verdict and "真全量" not in verdict, "跳 regen 不得自称真全量"
    _s, p_full, _n = ppg.plan_run({}, tree_dirty=False)
    assert p_full is False, "无 skip 且树净仍是真全量"


# ---------------------------------------------------------------- 校验方 fail-closed

def test_decide_token_rejects_w1594_fix_shape():
    """W1594 fix 笔令牌形态：schema 2·有 content_anchor·无 run ⇒ 必须拒推。"""
    fix_shape = {"head": "ce4c00ea9", "content_anchor": "A", "spec_rel": "s.json", "spec_hash": "S"}
    rc, msg = decide_token(fix_shape, 1, "A", "S")
    assert rc == RC_REJECT and "收据" in msg and "pre_push_gate.py" in msg
    assert decide_token(dict(fix_shape, run=dict(RUN_OK, partial=True)), 1, "A", "S")[0] == RC_REJECT
    assert decide_token(dict(fix_shape, run="all-green"), 1, "A", "S")[0] == RC_REJECT
    ok = dict(fix_shape, run=RUN_OK)
    assert decide_token(ok, 1, "A", "S")[0] == RC_PASS, "带有效收据且锚一致放行"
    assert decide_token(dict(fix_shape, run=RUN_AUTOSKIP), 1, "A", "S")[0] == RC_PASS, "链内自跳过收据放行"
    assert decide_token(ok, 1, "B", "S")[0] == RC_REJECT, "注入 5（暂存改写）仍拒"
    assert decide_token({"head": "abc"}, 1, "A", "S")[0] == RC_PASS, "legacy 退化笔数规则不破"


# ---------------------------------------------------------------- main 接线端到端

def _stub_main(monkeypatch, tmp_path):
    fp = _stub_writer(monkeypatch, tmp_path)
    monkeypatch.setattr(ppg, "_tree_dirty", lambda: False)
    monkeypatch.setattr(ppg, "_infra_missing", lambda steps, root=None: [])
    monkeypatch.setattr(ppg, "_changed_py", lambda: [])
    monkeypatch.setattr(ppg, "_changed_js", lambda: [])
    for name in RECEIPT_STEPS:
        # guardrails/jscheck 的 runner 带参（py_changed/js_changed）⇒ 桩吞任意位置参
        monkeypatch.setattr(ppg, "run_" + name, lambda *a, n=name: (n, "PASS", 0.0, ""))
    return fp


def test_main_full_mode_writes_receipted_token(tmp_path, monkeypatch):
    fp = _stub_main(monkeypatch, tmp_path)
    assert ppg.main([]) == 0
    data = json.loads(fp.read_text(encoding="utf-8"))
    assert data["schema"] == 3 and valid_receipt(data["run"])
    assert set(data["run"]["steps"]) == set(RECEIPT_STEPS)
    assert data["run"]["partial"] is False and data["run"]["partial_cause"] == ""


def test_main_dirty_tree_autoskip_writes_cause_receipt(tmp_path, monkeypatch):
    """收官链 gate 节点形态：提交前树脏 ⇒ ci_sim 自跳过 ⇒ 令牌照落但收据如实记成因。"""
    fp = _stub_main(monkeypatch, tmp_path)
    monkeypatch.setattr(ppg, "_tree_dirty", lambda: True)
    monkeypatch.setattr(ppg, "run_ci_sim", lambda: ("ci_sim", "PASS", 0.0, ""))  # 不应被调用
    assert ppg.main([]) == 0
    data = json.loads(fp.read_text(encoding="utf-8"))
    run = data["run"]
    assert valid_receipt(run) and run["partial"] is True
    assert run["partial_cause"] == RECEIPT_CAUSE_CI_SIM_DIRTY and run["steps"]["ci_sim"] == "SKIP"


def test_main_user_skip_modes_write_no_token(tmp_path, monkeypatch, capsys):
    for argv in (["--skip-pytest"], ["--skip-regen"], ["--skip-ci-sim"]):
        fp = _stub_main(monkeypatch, tmp_path)
        if fp.exists():
            fp.unlink()
        assert ppg.main(argv) == 0
        assert not fp.exists(), "%s：用户 skip 模式不得产出令牌" % argv
        assert "不落 gate 令牌" in capsys.readouterr().out


def test_main_red_writes_no_token(tmp_path, monkeypatch):
    fp = _stub_main(monkeypatch, tmp_path)
    monkeypatch.setattr(ppg, "run_verify", lambda: ("verify", "FAIL", 1.0, "exit=1"))
    assert ppg.main([]) == 1 and not fp.exists()


# ---------------------------------------------------------------- 注册表病历记账 + 自检

def test_registry_readerrss_second_offense_pulls_back_from_retirement():
    fc, last = INCIDENTS[("verify", "readerRSS新鲜度")]
    assert last == 1594 and "W1594" in fc
    cands = {(c["family"], c["id"]) for c in retire_candidates(max_batch=1595)}
    assert ("verify", "readerRSS新鲜度") not in cands, "二犯后不得仍在退役候选"


def test_self_tests_green():
    for script in ("check_gate_fingerprint.py", "gate_registry.py"):
        r = subprocess.run([sys.executable, str(SCRIPTS / script), "--self-test"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        assert r.returncode == 0, script + ": " + (r.stdout + r.stderr)[-400:]
