"""W1591 T32 最后更新链写入器正反例（F1 病历：TODOS 链有闸无写入器）.

覆盖：upsert_entry（inserted 置顶/裁尾/指针保留 · unchanged 幂等 · replaced 同号替换）
· 不合规条目 fail-closed · write_todos 落盘 · batch_cascade._face_todos 挂面 · spec 取条目。
"""
import pathlib
import sys

import pytest

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from utils import update_chain as uc  # noqa: E402
from write_todos_chain import apply_entry, entry_from_spec, write_todos  # noqa: E402

BASE = ("> 最后更新：2026-12-31（W1590 旧批）·2026-12-31（W1589 旧批）·"
        "2026-12-30（W1588 旧批）·（W1550 及更早批次详见 CHANGELOG.md）\n正文\n")


def test_upsert_inserted_prepend_and_trim():
    line = uc.find_chain_line(BASE)
    new_line, st = uc.upsert_entry(line, "2026-12-31（W1591 新批）")
    assert st == "inserted"
    assert new_line.startswith("> 最后更新：2026-12-31（W1591 新批）·2026-12-31（W1590 旧批）")
    _, entries, pointers = uc.split_line(new_line)
    assert [uc._entry_num(e) for e in entries] == [1591, 1590, 1589]
    assert pointers == ["（W1550 及更早批次详见 CHANGELOG.md）"]
    assert uc.check_line(new_line, "TODOS.md") == []


def test_upsert_unchanged_idempotent():
    line = uc.find_chain_line(BASE)
    new_line, st = uc.upsert_entry(line, "2026-12-31（W1591 新批）")
    again, st2 = uc.upsert_entry(new_line, "2026-12-31（W1591 新批）")
    assert st2 == "unchanged" and again == new_line


def test_upsert_replaces_same_batch_and_moves_front():
    line = uc.find_chain_line(BASE)
    new_line, st = uc.upsert_entry(line, "2026-12-31（W1589 改写）")
    assert st == "replaced"
    assert new_line.startswith("> 最后更新：2026-12-31（W1589 改写）·2026-12-31（W1590 旧批）")
    assert new_line.count("W1589") == 1


def test_upsert_invalid_entry_raises():
    line = uc.find_chain_line(BASE)
    with pytest.raises(ValueError):
        uc.upsert_entry(line, "没有日期前缀")
    with pytest.raises(ValueError):
        uc.upsert_entry(line, "2026-12-31（W1591 单测验证细节）")


def test_apply_and_write_todos_tmp(tmp_path):
    (tmp_path / "TODOS.md").write_text(BASE, encoding="utf-8")
    st = write_todos("2026-12-31（W1591 新批）", root=tmp_path, apply=True)
    assert st == "inserted"
    t = (tmp_path / "TODOS.md").read_text(encoding="utf-8")
    assert t.splitlines()[0].startswith("> 最后更新：2026-12-31（W1591 新批）·")
    assert write_todos("2026-12-31（W1591 新批）", root=tmp_path, apply=False) == "unchanged"
    new_text, st2 = apply_entry(BASE, "2026-12-31（W1591 新批）")
    assert st2 == "inserted" and new_text != BASE


def test_face_todos_registers_pending(monkeypatch):
    import batch_cascade as bc
    ctx = type("Ctx", (), {})()
    ctx.entry = "2026-12-31（W1591 新批）"
    ctx.pend = []
    monkeypatch.setattr(bc, "load", lambda p: (BASE, "\n"))
    bc._face_todos(ctx)
    assert len(ctx.pend) == 1
    p, s, _nl = ctx.pend[0]
    assert p == "TODOS.md" and "W1591 新批" in s.splitlines()[0]


def test_entry_from_spec(tmp_path):
    sp = tmp_path / "spec.json"
    sp.write_text('{"head_entry": "2026-12-31（W1591 测试）"}', encoding="utf-8")
    assert entry_from_spec(sp) == "2026-12-31（W1591 测试）"
