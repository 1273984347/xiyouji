"""W1555 单元测试·utils/update_chain.py —— 交接文档「最后更新」链唯一判据/裁剪。

病根：条目 ≤3 判据只覆盖 HANDOVER 且三处各写一套正则 ⇒ TODOS 头行堆 16 条/1574 字全绿。
本文件锁：条目上限 / 单条 40 字模板 / 禁验证细节 / 指针不计条目 / 裁剪幂等 / 行首识别。
运行：py -m pytest tests/unit/test_update_chain.py -v
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from utils import update_chain as uc  # noqa: E402

GOOD = ("> 最后更新：2026-12-28（W1554 T13 四样板落地）·2026-12-28（W1553 T12 双品牌令牌）"
        "·2026-12-27（W1551 INV-20 根因清偿）·（W1550 及更早批次详见 CHANGELOG.md）")


def test_good_chain_zero_fail_and_pointer_not_counted():
    assert uc.check_line(GOOD, "TODOS.md") == []
    _, entries, pointers = uc.split_line(GOOD)
    assert len(entries) == 3 and len(pointers) == 1


def test_four_entries_red():
    line = GOOD.replace("·2026-12-27（W1551 INV-20 根因清偿）",
                        "·2026-12-27（W1551 a）·2026-12-26（W1550 b）")
    fails = uc.check_line(line, "TODOS.md")
    assert any("条目 4 条 > 3" in f for f in fails), fails


def test_entry_length_boundary_40_pass_41_red():
    head = "2026-12-28（W1554 "
    tail = "）"
    e40 = head + "x" * (40 - len(head) - len(tail)) + tail
    assert len(e40) == 40
    assert uc.check_line("> 最后更新：" + e40, "TODOS.md") == []
    e41 = head + "x" * (41 - len(head) - len(tail)) + tail
    fails = uc.check_line("> 最后更新：" + e41, "TODOS.md")
    assert any("41 字 > 40" in f for f in fails), fails


def test_forbidden_validation_details_red():
    for bad in ("判据=", "实测", "单测", "验证="):
        line = "> 最后更新：2026-12-28（W1554 %s）" % bad
        fails = uc.check_line(line, "TODOS.md")
        assert any(bad in f for f in fails), (bad, fails)


def test_malformed_entry_red():
    fails = uc.check_line("> 最后更新：W1554 没有日期前缀", "TODOS.md")
    assert fails


def test_find_chain_lines_ignores_prose_mentions():
    text = "\n".join([
        "> **阅读契约**：文件末尾「最后更新」链。",
        GOOD,
        "文末注释：最后更新：2026-12-28（W1554 x）",
    ])
    lines = uc.find_chain_lines(text)
    assert len(lines) == 1 and lines[0].strip().startswith("> 最后更新：")


def test_trim_keeps_newest_three_and_pointer_idempotent():
    many = ("> 最后更新：2026-12-28（W1554 a）·2026-12-28（W1553 b）·2026-12-27（W1551 c）"
            "·2026-12-24（W1530 d）·（W1520 及更早批次详见 CHANGELOG.md）")
    out = uc.trim_line(many)
    assert uc.check_line(out, "TODOS.md") == []
    _, entries, pointers = uc.split_line(out)
    assert [e.split("（W")[1][:4] for e in entries] == ["1554", "1553", "1551"]
    assert pointers == ["（W1520 及更早批次详见 CHANGELOG.md）"]
    assert uc.trim_line(out) == out, "裁剪必须幂等"


def test_trim_bare_chain_without_prefix():
    """batch_cascade.trim_head_chain 传裸链（无 `> 最后更新：` 前缀）·须保持裸形态。"""
    bare = "2026-11-18（W1272 a）·2026-11-18（W1271 b）·2026-11-18（W1266 c）·（W1260 及更早批次详见 CHANGELOG.md）"
    out = uc.trim_line(bare)
    assert not out.startswith("> ") and out.startswith("2026-11-18（W1272 a）")
    assert len(uc.split_line(out)[1]) == 3
