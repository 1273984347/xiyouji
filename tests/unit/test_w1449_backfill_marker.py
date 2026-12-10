"""W1449：backfill 回填 hash 时清理「hash 待下批反填」占位标记。

背景：W1447 起收官链把状态直接翻「**已收官**（hash 待下批反填）」，hash 列留空等下一批
backfill。但 backfill 只动 hash 列（W1289 教训），填完 hash 后那句占位仍在 ⇒ 台账出现
「hash 已填 / 文字仍说待填」的自相矛盾（W1448 收官后实测发现）。

本函数只清**机器自己写的占位短句**，不改终态结论（人写的收官证据一字不动）。
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ledger_backfill as lb  # noqa: E402


def test_clears_marker_when_hash_backfilled():
    cells = ["W1447", "标题", "8788ffb63", "W1447", "**已收官**（hash 待下批反填）", "会话", "a.py"]
    changes = [("hash", 2, "8788ffb63")]
    n = lb.clear_pending_hash_marker(cells, changes)
    assert n == 1
    assert cells[4] == "**已收官**（git 反填）"
    assert "hash 待下批反填" not in "".join(cells)


def test_noop_when_only_status_changed():
    """未回填 hash ⇒ 不动（避免把仍在途的行提前清标记）。"""
    cells = ["W1447", "标题", "—", "W1447", "**已收官**（hash 待下批反填）", "会话", "a.py"]
    before = list(cells)
    assert lb.clear_pending_hash_marker(cells, [("status", 4, "**已收官**")]) == 0
    assert cells == before


def test_keeps_human_evidence_intact():
    """终态结论里的其它内容不得被动（W1289 教训）。"""
    cells = ["W1447", "标题", "x", "W1447",
             "**已收官**（hash 待下批反填·verify 全绿·单测 10 passed）", "会话", "a.py"]
    lb.clear_pending_hash_marker(cells, [("hash", 2, "x")])
    assert "verify 全绿" in cells[4]
    assert "单测 10 passed" in cells[4]
    assert "hash 待下批反填" not in cells[4]


def test_no_marker_noop():
    cells = ["W1447", "标题", "x", "W1447", "**已收官**（8788ffb63·git 反填）", "会话", "a.py"]
    before = list(cells)
    assert lb.clear_pending_hash_marker(cells, [("hash", 2, "x")]) == 0
    assert cells == before
