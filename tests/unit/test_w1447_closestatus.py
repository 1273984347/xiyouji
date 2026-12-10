"""W1447/E-311① 收官三处翻转单测。

背景：状态列此前靠人手动翻 ⇒ 每批欠一笔回填 ⇒ pre-push 闸门「本批已推多笔」告警
（CI 轮数放大）+ preflight 登记滞后噪声（E-311 实证 4 批同时滞后）。
本批把「台账状态列 + TODOS §一 + HANDOVER 在途」的翻转机器化进收官链尾。

覆盖：
  1. 台账状态列：进行中 → 已收官；**只动状态列**（hash/备注不丢）；已收官幂等；
  2. TODOS §一：条目块清为「（无——…）」且 `> 条目形态` 说明段保留；未命中幂等；
  3. HANDOVER 在途：W#### → 无；断点括号说明保留；
  4. 步骤顺序：closestatus 必须排在 gate 之后（门禁未绿不得翻）。
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402

LEDGER = (
    "| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches |\n"
    "|----|------|------------|---------------|------|---------|---------|\n"
    "| W1446 | 旧批 | 49640472c | W1446 | **已收官**（49640472c·git 反填·共 1 笔） | a | b |\n"
    "| W1447 | 本批 | — | W1447 | 进行中 | a | b |\n"
)


def test_flip_ledger_in_progress_to_closed():
    new, changed = bc.flip_ledger_status_text(LEDGER, 1447)
    assert changed is True
    assert "**已收官**（hash 待下批反填）" in new
    assert "进行中" not in new


def test_flip_ledger_only_touches_status_column():
    """hash 列与备注列不得被顺手改（W1289 教训：终态结论不丢）。"""
    new, _ = bc.flip_ledger_status_text(LEDGER, 1447)
    old_row = [ln for ln in LEDGER.split("\n") if ln.startswith("| W1446")][0]
    new_row = [ln for ln in new.split("\n") if ln.startswith("| W1446")][0]
    assert old_row == new_row, "已收官行被改动"


def test_flip_ledger_idempotent_when_already_closed():
    new, changed = bc.flip_ledger_status_text(LEDGER, 1446)
    assert changed is False
    assert new == LEDGER


def test_flip_ledger_unknown_batch_is_noop():
    new, changed = bc.flip_ledger_status_text(LEDGER, 1400)
    assert changed is False
    assert new == LEDGER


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
