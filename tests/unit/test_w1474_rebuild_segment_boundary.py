"""W1474 `rebuild_section` 段边界守卫。

**缺陷**（W1473 实证）：`_seg_span` 把「段标题 → 下一段标题」整块当段体，而 CHANGELOG 的
`## [Unreleased]`（编号规则 / v·W 双键口径 / 方案 D / 归档说明 / 页数口径 / 维护契约六块）
**夹在最新段尾与次新段之间** ⇒ 被当段体一并替换掉。

**后果链**：`rebuild_section.py --apply` 后 CHANGELOG 974→957 行、`## [Unreleased]` 整块蒸发、
`W001` 消失 ⇒ `check_index_health.py` 判「CHANGELOG 无法解析最新 W 段或编号规则段」⇒ 提交被拦，
只能 `git checkout HEAD -- CHANGELOG.md` 回滚重做。

**修法**：段边界不得越过文件级分节 `^## `（`_seg_span` 收窄 end）。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "scripts"))

import backfill_changelog as bf  # noqa: E402
import rebuild_section as rs  # noqa: E402

# 最小同构样本：最新段 + Unreleased 块 + 次新段 + 编号规则（形态与真 CHANGELOG 一致）
SAMPLE = """### W1474（2026-12-14）：当前批次

**本批要点**：旧内容。

## [Unreleased]

> **W### 编号规则**：每个版本段标注唯一 W### ID（W001-W1474）。

> **维护契约**：① 历史段只增不删；② 只用脚本改。

### W1473（2026-12-13）：次新批次

**本批要点**：次新内容。

### W1472（2026-12-12）：更早批次

**本批要点**：更早内容。
"""


def _spec(title_body):
    return {"batch": "W1474", "date": "2026-12-14", "title": "当前批次",
            "changelog_body": title_body}


def _rebuild(text, body):
    blk = bf.changelog_block(_spec(body))
    return rs.rebuild_changelog(text, "W1474", blk)


def test_unreleased_block_survives_rebuild_change():
    """差异替换后 `## [Unreleased]` 必须原样保留（W1473 就是丢在这里）。"""
    out, changed, _ = _rebuild(SAMPLE, "\n\n**本批要点**：新内容。\n")
    assert changed, "内容不同却判零变化"
    assert "## [Unreleased]" in out, "Unreleased 分节被段体替换吃掉（W1473 复发）"
    assert "W### ID（W001-W1474）" in out, "编号规则段丢失 ⇒ check_index_health 会判红"
    assert "维护契约" in out, "维护契约块丢失"


def test_older_segments_and_tail_survive():
    """替换最新段不得波及次新/更早段，且段数不变。"""
    out, _, _ = _rebuild(SAMPLE, "\n\n**本批要点**：新内容。\n")
    assert "### W1473（2026-12-13）：次新批次" in out
    assert "### W1472（2026-12-12）：更早批次" in out
    assert "次新内容" in out and "更早内容" in out
    assert len(rs._hits(out, "changelog")) == len(rs._hits(SAMPLE, "changelog"))


def test_new_body_actually_applied():
    """差异必须真的落进最新段（防「保留一切但没替换」的假修）。"""
    out, _, _ = _rebuild(SAMPLE, "\n\n**本批要点**：新内容。\n")
    assert "新内容" in out
    assert "旧内容" not in out, "旧段体未替换"
    # 且新内容必须在 Unreleased 之前（段身份正确）
    assert out.index("新内容") < out.index("## [Unreleased]")


def test_idempotent_second_run():
    """二次重建必须零变化（幂等核心）。"""
    once, _, _ = _rebuild(SAMPLE, "\n\n**本批要点**：新内容。\n")
    twice, changed, note = _rebuild(once, "\n\n**本批要点**：新内容。\n")
    assert not changed, "二次重建非幂等：%s" % note
    assert twice == once


def test_file_index_heading_not_self_match():
    """W1518 回归：file-index 的 `## W#### ` 段标题不得被 _seg_span 当成自身终点。"""
    fi = ("## W1474 当前批次（2026-12-14）\n\n"
          "| 文件 | W | 说明 |\n|---|---|---|\n| a.py | W1474 | x |\n\n"
          "## W1473 次新批次（2026-12-13）\n\n"
          "| 文件 | W | 说明 |\n|---|---|---|\n| b.py | W1473 | y |\n\n")
    spec = {"batch": "W1474", "date": "2026-12-14", "title": "当前批次",
            "file_index_rows": ["| a.py | W1474 | x |"]}
    block = bf.file_index_block(spec)
    out, _changed, _ = rs.rebuild_file_index(fi, "W1474", block)
    assert out.count("## W1474") == 1, "段标题自匹配导致整块重复粘连"
    assert "## W1473 次新批次" in out, "次新段被吞"
    out2, changed2, _ = rs.rebuild_file_index(out, "W1474", block)
    assert not changed2 and out2 == out, "修正后二次重建必须幂等"


def test_real_changelog_section_boundary_intact():
    """真仓 CHANGELOG：若含 `## [Unreleased]`，段重建后它必须还在（端到端）。"""
    root = Path(__file__).resolve().parent.parent.parent
    text = (root / "CHANGELOG.md").read_text(encoding="utf-8-sig")
    if "## [Unreleased]" not in text:
        return  # 该形态被整体重构时本守卫自然失效，不误判
    m = re.search(r"^### .*?W(\d{3,4})", text, re.M)
    assert m, "真 CHANGELOG 未解析出段标题"
    w = "W" + m.group(1)
    spec = {"batch": "W1474", "date": "2026-12-14", "title": "x",
            "changelog_body": "\n\n**本批要点**：W1474 端到端试跑（不应入库）。\n"}
    out, changed, _ = rs.rebuild_changelog(text, "W1474", bf.changelog_block(spec))
    if changed:
        assert "## [Unreleased]" in out, "真 CHANGELOG 的 Unreleased 块被吞（W1473 复发）"
    assert w in out or int(m.group(1)) > 1474
