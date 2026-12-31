"""W1590 Phase 3 派生视图正反例（方案 §6 Phase 3·preflight 3.48 判据）.

derive_views.check 三方对拍（HANDOVER 在途 ↔ 台账状态 ↔ 状态机事件）正反例：
clean 零违例 / 锚点不一致 / 锚点缺失 / 台账两向不一致 / epoch 不追溯 /
台账在途无事件 / abandoned 封存非在途；derive 纯函数 + 实仓 check_repo smoke。
"""
import pathlib
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import derive_views as dv  # noqa: E402
from derive_views import check as _dv_check  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）

HOV_OK = "> **当前在途 = W1601**（测试）\n"


def _events():
    ev = [{"batch": "W1600", "to_state": s}
          for s in ("claimed", "in_flight", "gates_green", "closeout_done", "committed")]
    ev.append({"batch": "W1601", "to_state": "claimed"})
    ev.append({"batch": "W1500", "to_state": "claimed"})  # < epoch：不追溯
    return ev


def _ledger():
    rows = ["| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |",
            "|---|---|---|---|---|---|---|",
            "| W1600 | 旧批 | h | c | **已收官** | s | t |",
            "| W1601 | 在途批 | — | — | 在途（认领·未收官） | s | t |",
            "| W1500 | 历史在途 | — | — | **进行中**（待提交） | s | t |"]
    return "\n".join(rows)


def test_derived_inflight_and_categories():
    ev = _events()
    assert dv.derived_inflight(ev) == [1500, 1601]
    assert dv.derived_inflight(ev, epoch=1585) == [1601]
    assert dv.expected_category("claimed") == "inflight"
    assert dv.expected_category("gates_green") == "inflight"
    assert dv.expected_category("committed") == "done"
    assert dv.expected_category("abandoned") == "abandoned"
    assert dv.render_inflight_token([]) == "无"
    assert dv.render_inflight_token([1601, 1602]) == "W1601、W1602"


def test_check_clean_zero_issue():
    assert _dv_check(_ledger(), HOV_OK, _events(), epoch=1585) == []


def test_check_handover_anchor_mismatch():
    issues = dv.check(_ledger(), "> **当前在途 = 无**（测试）\n", _events(), epoch=1585)
    assert any("≠ 派生在途" in s for s in issues), issues


def test_check_handover_anchor_missing():
    issues = dv.check(_ledger(), "无锚点文本\n", _events(), epoch=1585)
    assert any("锚点缺失" in s for s in issues), issues


def test_check_ledger_done_written_inflight():
    bad = _ledger().replace("| **已收官** |", "| 在途（认领·未收官） |")
    issues = dv.check(bad, HOV_OK, _events(), epoch=1585)
    assert any("应为已收官/封存" in s for s in issues), issues


def test_check_ledger_inflight_written_done():
    bad = _ledger().replace("在途（认领·未收官）", "**已收官**")
    issues = dv.check(bad, HOV_OK, _events(), epoch=1585)
    assert any("应为在途" in s for s in issues), issues


def test_check_ledger_inflight_without_events():
    led = _ledger() + "\n| W1602 | 幽灵在途 | — | — | 在途（认领·未收官） | s | t |"
    issues = dv.check(led, HOV_OK, _events(), epoch=1585)
    assert any("无事件记录" in s for s in issues), issues


def test_check_abandoned_sealed_not_inflight():
    ev = _events() + [{"batch": "W1603", "to_state": "claimed"},
                      {"batch": "W1603", "to_state": "abandoned"}]
    led = _ledger() + "\n| W1603 | 封存 | — | — | abandoned（封存·不复用） | s | t |"
    assert dv.check(led, HOV_OK, ev, epoch=1585) == []


def test_check_repo_live_smoke():
    """实仓对拍 smoke（preflight 3.48 同入口）：现行文档与状态机事件三方一致。"""
    assert dv.check_repo() == []
