"""W1532 两观察项根治单测。

背景（前提审计 W1531 留观察项 → 用户令「根治」）：
  R3 CHANGELOG 状态行死字段——状态行登记后全史零回写（「待提交·单笔模式」停留至推送后），
  读者按字面误判未提交。根治=closestatus 翻转本批状态行（联动 gen_rss 同笔保障）+
  check_doc_sync C11 顶段终态对拍（提交面拦截复发）。
  第 73 槽口径分裂——「重跑归绿但提交史笔序仍落后」无害假绿面：产物面 max(提交, mtime)
  口径（W1232 防鸡生蛋）下不可提交修复（死红），根治=closestatus 联动消除成因+NOTE 显性化。

覆盖：
  1. flip_changelog_status_line：现行「认领 W####·待提交·单笔模式」命中且残尾丢弃；
     旧「认领登记 W####」变体兼容；已翻转幂等 False；其他批行不动；
  2. assert_changelog_status_closed：待提交红 / 已提交绿 / 段不存在放行 / 无状态行放行；
  3. check_doc_sync._check_c11_top_status_final：已提交+待提交红 / 已提交+终态绿 /
     无该 W 提交放行 / 三位与四位批次号提交形态兼容（w999/w0999）。
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402
from check_doc_sync import _check_c11_top_status_final  # noqa: E402

CHANGELOG_CURRENT = (
    "### W1531（2026-12-24）：标题行\n\n"
    "> - **来源**：…\n"
    "> - **状态**：已落地（认领 W1531·待提交·单笔模式）。\n"
)
CHANGELOG_LEGACY = (
    "### W1500（2026-11-14）：标题行\n\n"
    "> - **状态**：已落地（认领登记 W1500·待提交）。\n"
)
CHANGELOG_CLOSED = (
    "### W1531（2026-12-24）：标题行\n\n"
    "> - **状态**：已落地（认领 W1531·已提交·hash 待下批反填）。\n"
)


# ---------- 1. flip ----------

def test_flip_current_form_drops_tail():
    new, ch = bc.flip_changelog_status_line(CHANGELOG_CURRENT, 1531)
    assert ch
    assert "已提交·hash 待下批反填）。" in new, "残尾「·单笔模式」必须丢弃（与实际笔数矛盾）"
    assert "待提交" not in new


def test_flip_legacy_claimed_form():
    new, ch = bc.flip_changelog_status_line(CHANGELOG_LEGACY, 1500)
    assert ch
    assert "认领登记 W1500·已提交·hash 待下批反填" in new


def test_flip_idempotent_and_scoped():
    new, ch = bc.flip_changelog_status_line(CHANGELOG_CLOSED, 1531)
    assert not ch, "已翻转行幂等"
    # 其他批号行不动
    _, ch2 = bc.flip_changelog_status_line(CHANGELOG_CURRENT, 1530)
    assert not ch2


def test_flip_and_assert_three_digit_batch():
    """W1536（对抗审查 P2-3）：三位批次号 W999 不得因 %04d 产 w0999 而静默失效。"""
    text = (
        "### W999（2026-10-01）：三位批标题\n\n"
        "> - **状态**：已落地（认领 W999·待提交·单笔模式）。\n"
    )
    new, ch = bc.flip_changelog_status_line(text, 999)
    assert ch, "W999 状态行必须被翻转"
    assert "已提交·hash 待下批反填" in new and "待提交" not in new
    assert bc.assert_changelog_status_closed(text, 999)[0] is False, "W999 待提交必须判红（不得放行）"
    assert bc.assert_changelog_status_closed(new, 999)[0] is True


# ---------- 2. 断言 ----------

def test_assert_red_on_pending():
    ok, _ = bc.assert_changelog_status_closed(CHANGELOG_CURRENT, 1531)
    assert not ok


def test_assert_green_on_closed_and_absent():
    assert bc.assert_changelog_status_closed(CHANGELOG_CLOSED, 1531)[0]
    assert bc.assert_changelog_status_closed("", 1531)[0], "无段放行"
    assert bc.assert_changelog_status_closed("### W1531（2026-12-24）：无状态行段\n", 1531)[0]


# ---------- 3. C11 判据 ----------

def _c11(changelog, subjects):
    issues, notes = [], []
    _check_c11_top_status_final({"changelog": changelog, "subjects": subjects}, issues, notes)
    return issues


def test_c11_red_when_committed_but_pending():
    issues = _c11(CHANGELOG_CURRENT, ["feat(w1531): 前提审计清偿"])
    assert issues and issues[0].startswith("C11:")


def test_c11_green_when_final_form():
    assert _c11(CHANGELOG_CLOSED, ["feat(w1531): 前提审计清偿"]) == []


def test_c11_skip_when_not_committed():
    assert _c11(CHANGELOG_CURRENT, ["feat(w1600): 别的批"]) == []


def test_c11_both_widths_of_batch_number():
    legacy_text = CHANGELOG_LEGACY
    assert _c11(legacy_text, ["feat(w1500): 三位形态"]), "三位 w1500 必须命中"
    # 前导零形态 w01500 同样命中（0* 吞前导零）
    issues = _c11(legacy_text, ["feat(w01500): 前导零形态"])
    assert issues and issues[0].startswith("C11:"), "w01500 前导零形态也指 W1500·应命中"
