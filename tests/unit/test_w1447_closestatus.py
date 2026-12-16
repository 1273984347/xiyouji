"""W1447/E-311① 收官三处翻转单测。

背景：状态列此前靠人手动翻 ⇒ 每批欠一笔回填 ⇒ pre-push 闸门「本批已推多笔」告警
（CI 轮数放大）+ preflight 登记滞后噪声（E-311 实证 4 批同时滞后）。
本批把「台账状态列 + TODOS §一 + HANDOVER 在途」的翻转机器化进收官链尾。

覆盖：
  1. 台账状态列：进行中 → 已收官；**版段列占位（空/破折号/含「待回填」）同批补为本行 W 号**
     （T9/F-001·W1427），已非占位保持原样；其余列逐字不动；已收官幂等；
     已收官+版段占位只补版段（F-002 自愈）；8/9 格行兼容；
     负样本：未补版段的已收官输出按 preflight W1427 判据必红；
  2. TODOS §一：条目块清为「（无——…）」且 `> 条目形态` 说明段保留；未命中幂等；
  3. HANDOVER 在途：W#### → 无；断点括号说明保留；
  4. 步骤顺序：closestatus 必须排在 gate 之后（门禁未绿不得翻）。
"""
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402

HEADER = (
    "| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches |\n"
    "|----|------|------------|---------------|------|---------|---------|\n"
)

# T9/F-003：W1447 夹具改为**认领态占位**（`—（待回填）`），与 ledger_backfill 产出一致，
# 不再预填 W1447 掩盖「flip 不填版段列」的缺陷。
LEDGER = (
    HEADER
    + "| W1446 | 旧批 | 49640472c | W1446 | **已收官**（49640472c·git 反填·共 1 笔） | a | b |\n"
    + "| W1447 | 本批 | — | —（待回填） | 进行中 | a | b |\n"
)

EDITION_IDX = 4   # 含首尾竖线 split("|") 后的版段列位次
STATUS_IDX = 5    # 同上·状态列位次


def _row(text, wid):
    return [ln for ln in text.split("\n") if ln.startswith("| %s " % wid)][0]


def _cells(line):
    return line.split("|")


def _preflight_edition_problems(tmp_path, monkeypatch, ledger_text):
    """按 preflight W1427 同款判据（_step_ledger_edition：已收官行版段须 fullmatch W\\d{4}）判台账。"""
    import preflight_check as pc
    p = tmp_path / "ledger.md"
    p.write_text(ledger_text, encoding="utf-8")
    monkeypatch.setattr(pc, "ROOT", str(tmp_path))
    monkeypatch.setattr(pc, "LEDGER", "ledger.md")
    problems = []
    pc._step_ledger_edition(problems)
    return problems


def test_flip_ledger_in_progress_to_closed():
    new, changed = bc.flip_ledger_status_text(LEDGER, 1447)
    assert changed is True
    assert "**已收官**（hash 待下批反填）" in new
    assert "进行中" not in new
    # T9/F-001：翻状态同批把占位版段列补为本行 W 号
    assert _cells(_row(new, "W1447"))[EDITION_IDX].strip() == "W1447"


def test_flip_fills_edition_and_keeps_other_columns_verbatim():
    """T9/F-001：版段占位 → 严格填为 W1447；状态翻已收官；其余列逐字不动。"""
    new, changed = bc.flip_ledger_status_text(LEDGER, 1447)
    assert changed is True
    old_c, new_c = _cells(_row(LEDGER, "W1447")), _cells(_row(new, "W1447"))
    assert len(old_c) == len(new_c), "列数不得变化"
    assert old_c[EDITION_IDX].strip() == "—（待回填）"
    assert new_c[EDITION_IDX] == " W1447 "
    assert old_c[STATUS_IDX].strip() == "进行中"
    assert new_c[STATUS_IDX] == " **已收官**（hash 待下批反填） "
    for j in range(len(old_c)):
        if j not in (EDITION_IDX, STATUS_IDX):
            assert old_c[j] == new_c[j], "其它列被改动：cells[%d] %r → %r" % (j, old_c[j], new_c[j])


def test_flip_ledger_only_touches_status_column():
    """W1488/T9 后语义为「只动状态列 + 版段列」；函数名沿用历史名（E-199 防误判为切除/改名）。"""
    """其它行（W1446 等）不得被顺手改（W1289 教训：终态结论不丢）。"""
    new, _ = bc.flip_ledger_status_text(LEDGER, 1447)
    old_row = _row(LEDGER, "W1446")
    new_row = _row(new, "W1446")
    assert old_row == new_row, "已收官行被改动"


def test_flip_ledger_idempotent_when_already_closed():
    """已收官且版段已是有效 W 号 ⇒ 原样返回 text, False（既有幂等契约不变）。"""
    new, changed = bc.flip_ledger_status_text(LEDGER, 1446)
    assert changed is False
    assert new == LEDGER


def test_flip_ledger_unknown_batch_is_noop():
    new, changed = bc.flip_ledger_status_text(LEDGER, 1400)
    assert changed is False
    assert new == LEDGER


@pytest.mark.parametrize("placeholder", ["—（待回填）", "—", "——", "", "  ", "-"])
def test_flip_all_placeholder_editions_are_filled(placeholder):
    """F-001：空 / 破折号 / 含「待回填」均视为占位 ⇒ 填 W 号。"""
    ledger = HEADER + "| W1447 | 本批 | — | %s | 进行中 | a | b |\n" % placeholder
    new, changed = bc.flip_ledger_status_text(ledger, 1447)
    assert changed is True
    assert _cells(_row(new, "W1447"))[EDITION_IDX].strip() == "W1447"


@pytest.mark.parametrize("edition", ["W1447", "W1440", "见 CHANGELOG"])
def test_flip_keeps_non_placeholder_edition(edition):
    """F-001：版段已非占位（如已有 Wxxxx）⇒ 保持原样，只翻状态。"""
    ledger = HEADER + "| W1447 | 本批 | — | %s | 进行中 | a | b |\n" % edition
    new, changed = bc.flip_ledger_status_text(ledger, 1447)
    assert changed is True
    old_c, new_c = _cells(_row(ledger, "W1447")), _cells(_row(new, "W1447"))
    assert new_c[EDITION_IDX] == old_c[EDITION_IDX], "非占位版段被改写"
    assert "已收官" in new_c[STATUS_IDX]


@pytest.mark.parametrize("placeholder", ["—（待回填）", "—", "", "——"])
def test_closed_row_with_placeholder_edition_is_healed(tmp_path, monkeypatch, placeholder):
    """F-002：状态已「已收官」但版段仍占位（旧版翻转/人工手翻遗留）⇒ 只补版段，其余列逐字不动。"""
    closed_row = "| W1448 | 旧批 | abc1234 | %s | **已收官**（abc1234·git 反填·共 1 笔） | a | b |" % placeholder
    ledger = HEADER + closed_row + "\n"
    new, changed = bc.flip_ledger_status_text(ledger, 1448)
    assert changed is True
    old_c, new_c = _cells(closed_row), _cells(_row(new, "W1448"))
    assert len(old_c) == len(new_c)
    assert new_c[EDITION_IDX] == " W1448 "
    for j in range(len(old_c)):
        if j != EDITION_IDX:
            assert old_c[j] == new_c[j], "自愈只应改版段列：cells[%d] %r → %r" % (j, old_c[j], new_c[j])
    # 自愈后 W1427 判据转绿
    assert _preflight_edition_problems(tmp_path, monkeypatch, new) == []


def test_closed_row_with_valid_edition_stays_untouched():
    """F-002 幂等边界：已收官 + 版段有效 ⇒ 不得误改。"""
    ledger = HEADER + "| W1448 | 旧批 | abc1234 | W1448 | **已收官**（abc1234·git 反填·共 1 笔） | a | b |\n"
    new, changed = bc.flip_ledger_status_text(ledger, 1448)
    assert changed is False
    assert new == ledger


@pytest.mark.parametrize("row_tpl", [
    # 9 格现行行（9 数据格·split 11 段）
    "| W1448 | 本批 | aaa1111 | —（待回填） | 进行中 | 主会话 | a.py | 本会话（W1448） | a.py, b.md |",
    # 8 格行（8 数据格·split 10 段：缺末列）
    "| W1448 | 本批 | aaa1111 | —（待回填） | 进行中 | 主会话 | a.py | 本会话（W1448） |",
    # 7 格旧行（7 数据格·split 9 段·与 LEDGER 夹具同形）
    "| W1448 | 本批 | aaa1111 | —（待回填） | 进行中 | 主会话 | a.py |",
    # 行尾无尾竖线（split 8 段）
    "| W1448 | 本批 | aaa1111 | —（待回填） | 进行中 | 主会话 | a.py",
])
def test_flip_compatible_with_8_and_9_cell_rows(row_tpl):
    """F-003：8 格/9 格行（及 7 格旧行、无尾竖线）版段列位次一致 ⇒ 补填 W 号且格数不变。"""
    ledger = HEADER + row_tpl + "\n"
    new, changed = bc.flip_ledger_status_text(ledger, 1448)
    assert changed is True
    old_c, new_c = _cells(row_tpl), _cells(_row(new, "W1448"))
    assert len(old_c) == len(new_c), "格数不得变化"
    assert new_c[EDITION_IDX] == " W1448 "
    assert "已收官" in new_c[STATUS_IDX]
    assert "进行中" not in new_c[STATUS_IDX]
    for j in range(len(old_c)):
        if j not in (EDITION_IDX, STATUS_IDX):
            assert old_c[j] == new_c[j], "cells[%d] 被改动" % j


def test_w1427_gate_red_without_edition_fill_green_after_flip(tmp_path, monkeypatch):
    """F-003 负样本：未补版段的输出按 preflight _step_ledger_edition 判据必红；flip 输出必绿。"""
    flipped, changed = bc.flip_ledger_status_text(LEDGER, 1447)
    assert changed is True
    # 复现旧版 closestatus：只翻状态、版段仍占位
    stale = flipped.replace("| W1447 | 本批 | — | W1447 |", "| W1447 | 本批 | — | —（待回填） |")
    assert stale != flipped, "负样本构造失败（夹具形态已变）"
    stale_problems = _preflight_edition_problems(tmp_path, monkeypatch, stale)
    assert stale_problems, "未填版段的已收官行必须被 W1427 判据判红（负样本失效）"
    # 正样本：flip 输出已补版段 ⇒ 判据通过
    assert _preflight_edition_problems(tmp_path, monkeypatch, flipped) == []


def test_clear_todos_keeps_contract_note():
    text = (
        "## 一、进行中\n\n"
        "> 条目形态（第 22 槽 C8 机检）：`- **W#### 标题**` 打头。\n\n"
        "- **W1447 本批标题**\n"
        "  - 已完成：x\n"
        "  - 当前步骤：y\n\n"
        "## 一之二、挂起交付\n\n（无）\n"
    )
    new, changed = bc.clear_todos_active_text(text, 1447)
    assert changed is True
    assert "W1447 本批标题" not in new
    assert "## 一之二" in new
    assert "（无——W1447" in new


def test_clear_todos_keeps_note_block():
    text = (
        "## 一、进行中\n\n"
        "> 条目形态（第 22 槽 C8 机检）：说明段必须在翻转后保留。\n\n"
        "- **W1447 x**\n  - 已完成：y\n\n"
        "## 一之二、挂起交付\n"
    )
    new, _ = bc.clear_todos_active_text(text, 1447)
    assert "> 条目形态" in new, "说明段被误删"


def test_clear_todos_other_batch_is_noop():
    text = "## 一、进行中\n\n> 说明\n\n- **W1448 别批**\n  - 已完成：z\n\n## 一之二、挂起交付\n"
    new, changed = bc.clear_todos_active_text(text, 1447)
    assert changed is False
    assert new == text


def test_clear_handover_inflight():
    text = "> **当前在途 = W1447**（2026-12-09 开工：xxx）\n"
    new, changed = bc.clear_handover_inflight_text(text, 1447)
    assert changed is True
    assert "**当前在途 = 无**" in new
    assert "2026-12-09 开工：xxx" in new, "断点说明被误删"


def test_clear_handover_idempotent():
    text = "> **当前在途 = 无**（W1446 已收官）\n"
    new, changed = bc.clear_handover_inflight_text(text, 1447)
    assert changed is False
    assert new == text


def test_closestatus_outside_steps_keeps_csp_contract():
    """closestatus 不入 STEPS ⇒ 既有「csp/cspcheck 末两步」契约（6 条单测硬断言）不被破坏；
    它由 main 在步骤循环之后单独调用（只改 markdown，不改内联脚本）。"""
    order = bc.step_order()
    assert "closestatus" not in order, "closestatus 不得入 STEPS（会破 csp 末两步契约）"
    assert order.index("csp") < order.index("cspcheck"), "cspcheck 必须在 csp 之后"
    # cspcheck 之后只允许不改内联脚本的步（sync 只暂存/登记，gate 只读）
    assert set(order[order.index("cspcheck") + 1:]) <= {"sync", "gate"}, \
        "cspcheck 之后出现了可能改内联脚本的步：%s" % order[order.index("cspcheck") + 1:]
    assert hasattr(bc, "_step_closestatus"), "链尾翻转入口缺失"


def test_flip_preserves_event_token_in_status():
    """W1451：状态列原有括号注记（如 Backlog 对账 token）必须保留——否则对账批翻转后 token 丢失，
    触发器下批再点名，形成「对账-丢失-再点名」循环。"""
    ledger = (
        "| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches |\n"
        "|----|------|------------|---------------|------|---------|---------|\n"
        "| W1451 | 本批 | — | W1451 | 进行中（Backlog 对账已执行） | a | b |\n"
    )
    new, changed = bc.flip_ledger_status_text(ledger, 1451)
    assert changed is True
    assert "**已收官**" in new
    assert "Backlog 对账已执行" in new, "事件 token 被翻转覆盖"
    assert "hash 待下批反填" in new


def test_flip_without_note_has_no_dangling_separator():
    """无注记时不得产生「（hash 待下批反填·）」这种空尾巴。"""
    new, _ = bc.flip_ledger_status_text(LEDGER, 1447)
    assert "·）" not in new
