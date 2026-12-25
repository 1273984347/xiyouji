"""W1537 回归锁：`## [Unreleased]` 块沉在 `# 更新日志` 之前时不得被归档迁出。

病根（W1537 实证）：`_tail_block_start` 先找 `# 更新日志`，命中即返回；而现行 CHANGELOG
布局是「段区 → `## [Unreleased]`（编号规则行/全站页数口径/维护契约）→ `# 更新日志`」，
⇒ tail 取到 `# 更新日志` ⇒ 迁出块 s[cut:tail] 把 Unreleased 整块一并搬进归档
⇒ versions 步 `advance_changelog_rule` fail-closed「未找到锚点」。
修法：两锚都找、取最早者。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import archive_segments as a  # noqa: E402

RE_SEG = re.compile(r"(?m)^### (?:v[\d.]+（[^）]*）：W(\d+)|W(\d+)（[^）]*）：)")

SAMPLE = (
    "### W1537（2026-12-26）：新段\n\n内容\n\n"
    "### W1536（2026-12-26）：旧段\n\n内容\n\n"
    "### W1473（2026-12-14）：最老段\n\n内容\n\n"
    "## [Unreleased]\n\n"
    "> **W### 编号规则**：每个版本段标注唯一 W### ID（W001-W1537）。\n"
    "> **维护契约**：历史段只增不删。\n\n"
    "# 更新日志\n\n"
    "> 阅读契约\n"
)


def test_tail_block_start_takes_earliest_anchor():
    """Unreleased 在 # 更新日志 之前 ⇒ tail 必须取更早的 Unreleased 起点。"""
    tail = a._tail_block_start(SAMPLE)
    assert tail == SAMPLE.index("## [Unreleased]")


def test_move_keeps_unreleased_block_and_rule_line():
    """迁出最老段时 Unreleased 块（含编号规则串）必须留守正本，不随段进归档。"""
    cut, moved_ws = a.plan(SAMPLE, RE_SEG, 2)
    assert moved_ws == [1473], moved_ws
    moved, kept, tail = a._split_for_move(SAMPLE, cut)
    assert "W1473" in moved and "W1473" not in kept
    assert "## [Unreleased]" not in moved
    assert "（W001-W1537）" in kept
    assert "（W001-W1537）" not in moved
    assert kept.endswith(SAMPLE[tail:])
    assert a._a3_ok(kept, SAMPLE, cut, tail) is True


def test_only_hash_anchor_still_works():
    """仅 `# 更新日志` 锚（无 Unreleased）⇒ 仍取该位置（原 W1130 行为不回归）。"""
    src = (
        "### W1130（2026-11-04）：新段\n\n内容 A\n\n"
        "### W1129（2026-11-04）：旧段\n\n内容 B\n\n"
        "# 更新日志\n\n> 阅读契约\n"
    )
    assert a._tail_block_start(src) == src.index("# 更新日志")
