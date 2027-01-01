"""W1592 §7 注入 6 正反例：closestatus 前在途未清必须红.

判据 = derive_views.closestatus_precheck（三方对拍零违例 + 派生在途 == [本批]）；
接线 = batch_closeout._step_closestatus 翻面前的前置闸（红则零写盘·fail-closed）。
"""
import json
import pathlib
import sys
import types

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import derive_views as dv  # noqa: E402
from derive_views import closestatus_precheck as _csp  # noqa: E402  # E3 覆盖形态

EV_CLEAN = [
    {"batch": "W1591", "to_state": "committed"},
    {"batch": "W1592", "to_state": "claimed"},
    {"batch": "W1592", "to_state": "in_flight"},
    {"batch": "W1592", "to_state": "gates_green"},
]
LEDGER_CLEAN = (
    "| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |\n"
    "|---|---|---|---|---|---|---|\n"
    "| W1591 | 旧批 | h | c | **已收官** | s | t |\n"
    "| W1592 | 本批 | — | — | 在途（认领·未收官） | s | t |\n")
HOV_CLEAN = "> **当前在途 = W1592**（测试）\n"


def _mk_repo(tmp_path, events, ledger, hov):
    (tmp_path / "docs" / "00-导读").mkdir(parents=True)
    (tmp_path / "docs" / "00-导读" / "W批次编号对账表.md").write_text(ledger, encoding="utf-8")
    (tmp_path / "HANDOVER.md").write_text(hov, encoding="utf-8")
    (tmp_path / "scripts" / "output").mkdir(parents=True)
    ev = "\n".join(json.dumps(e, ensure_ascii=False) for e in events) + "\n"
    (tmp_path / "scripts" / "output" / "_batch_events.jsonl").write_text(ev, encoding="utf-8")
    return tmp_path


def test_precheck_clean_passes():
    assert _csp(LEDGER_CLEAN, HOV_CLEAN, EV_CLEAN, 1592, epoch=1585) == []


def test_precheck_red_when_other_batch_inflight():
    ev = EV_CLEAN + [{"batch": "W1593", "to_state": "claimed"}]
    led = LEDGER_CLEAN + "| W1593 | 他批 | — | — | 在途（认领·未收官） | s | t |\n"
    fails = _csp(led, "> **当前在途 = W1592、W1593**（测试）\n", ev, 1592, epoch=1585)
    assert any("在途未清" in f and "W1592" in f for f in fails), fails


def test_precheck_green_when_self_already_closed():
    """W1596 订正：原「本批不在途 ⇒ 红」样本恰好是**已翻面**形态（末态 closeout_done·台账已收官·
    在途=无）——链尾 seal 之后改了代码须重跑链，closestatus 再次到达即此态，此前拒翻 ⇒ 翻面后的
    重跑不可续（W1596 五跑实证）。现判为已翻面 ⇒ 幂等放行（翻转函数本身零写盘）。"""
    ev = EV_CLEAN + [{"batch": "W1592", "to_state": "closeout_done"}]
    led = LEDGER_CLEAN.replace("在途（认领·未收官）", "**已收官**")
    assert _csp(led, "> **当前在途 = 无**（测试）\n", ev, 1592, epoch=1585) == []


def test_precheck_red_when_self_not_inflight():
    """本批**未到收官态**却不在途（台账登记在途而无事件 = 登记漂移）⇒ 仍红。"""
    ev = [{"batch": "W1591", "to_state": "committed"}]
    fails = _csp(LEDGER_CLEAN, "> **当前在途 = 无**（测试）\n", ev, 1592, epoch=1585)
    assert any("在途未清" in f for f in fails), fails


def test_precheck_red_when_already_closed_but_three_way_inconsistent():
    """已翻面放行的前提是三方对拍零违例：末态 closeout_done 而台账仍是「在途」⇒ 红。"""
    ev = EV_CLEAN + [{"batch": "W1592", "to_state": "closeout_done"}]
    fails = _csp(LEDGER_CLEAN, "> **当前在途 = 无**（测试）\n", ev, 1592, epoch=1585)
    assert any("应为已收官" in f for f in fails), fails


def test_precheck_red_when_handover_anchor_mismatch():
    fails = _csp(LEDGER_CLEAN, "> **当前在途 = 无**（测试）\n", EV_CLEAN, 1592, epoch=1585)
    assert any("≠ 派生在途" in f for f in fails), fails


def test_closestatus_step_red_zero_write(tmp_path, monkeypatch):
    """注入 6：closestatus 前在途未清 → _step_closestatus 返回 False 且零写盘。"""
    import batch_closeout as bc
    ev = EV_CLEAN + [{"batch": "W1593", "to_state": "claimed"}]
    led = LEDGER_CLEAN + "| W1593 | 他批 | — | — | 在途（认领·未收官） | s | t |\n"
    repo = _mk_repo(tmp_path, ev, led, "> **当前在途 = W1592、W1593**（测试）\n")
    monkeypatch.setattr(bc, "ROOT", str(repo))
    a = types.SimpleNamespace(skip_gate=False)
    assert bc._step_closestatus(a, "W1592") is False
    now = (repo / "docs" / "00-导读" / "W批次编号对账表.md").read_text(encoding="utf-8")
    row = [ln for ln in now.splitlines() if ln.startswith("| W1592 ")][0]
    assert "在途（认领·未收官）" in row, "红路径不得翻台账"
    assert "当前在途 = W1592、W1593" in (repo / "HANDOVER.md").read_text(encoding="utf-8")
