#!/usr/bin/env python3
"""test_chain_sync.py — 收官链补位脚本的单测（W1403）。

判据（纯函数面，不依赖当前工作树状态）：
  · row_paths 解析 spec 登记面
  · ensure_manifest_row 补 row + 补 CHANGELOG 文件行，且幂等
  · plan：清单缺口识别 / 稳定件与越界件分流 / spec 自身不算越界
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import chain_sync as cs  # noqa: E402
from chain_sync import ensure_manifest_row, plan, row_paths  # noqa: E402


def _spec(**kw):
    base = {
        "batch": "W9999",
        "file_index_rows": ["| a.md | W9999 | 本批 touched |", "| b.md | W9999 | 本批 touched |"],
        "changelog_body": "**本批要点**：\n> - **文件**：a.md、b.md\n",
    }
    base.update(kw)
    return base


def test_row_paths_parses_first_column():
    assert cs.row_paths(_spec()) == ["a.md", "b.md"]
    assert cs.row_paths({}) == []


def test_row_paths_keeps_dotfile_prefix_and_strips_single_dot_slash():
    """W1403 实证：`lstrip("./")` 是字符集剥离 ⇒ `.github/...` 被剥成 `github/...` ⇒ 登记行永远匹配不上。"""
    spec = _spec(file_index_rows=["| .github/workflows/README.md | W9999 | x |", "| ./a.md | W9999 | x |"])
    assert cs.row_paths(spec) == [".github/workflows/README.md", "a.md"]


def test_ensure_manifest_row_adds_row_and_body_path():
    spec = _spec()
    manifest = "scripts/output/_cascade_files_W9999.txt"
    assert cs.ensure_manifest_row(spec, manifest) is True
    assert manifest in cs.row_paths(spec)
    assert manifest in spec["changelog_body"]
    # 幂等：第二次不应再改
    assert cs.ensure_manifest_row(spec, manifest) is False


def test_ensure_manifest_row_no_file_line_is_tolerated():
    """无「文件」行时不硬造（四件套由 C4-f 另判），只补 row。"""
    spec = _spec(changelog_body="只有正文\n")
    manifest = "scripts/output/_cascade_files_W9999.txt"
    assert cs.ensure_manifest_row(spec, manifest) is True
    assert manifest in cs.row_paths(spec)
    assert "**文件**" not in spec["changelog_body"]


def test_plan_detects_row_gap_and_splits_stable_vs_stray():
    spec = _spec()
    dirty = ["a.md", "b.md", "c.md", "scripts/output/_w9999_cascade_files.txt"]
    p = cs.plan(spec, dirty, spec_path="scripts/output/_w9999_spec.json", manifest_exists=True)
    assert p["row_gap"] is True
    assert p["to_stage"] == ["a.md", "b.md"]
    assert p["strays"] == ["c.md"], "清单文件应被 handle 掉，不列越界"


def test_manifest_relpath_v2_shape():
    """W1431：清单名改用命名 v2（`_w####_cascade_files.txt`），与批次号位数无关。"""
    assert cs._gc.manifest_relpath("W1431") == "scripts/output/_w1431_cascade_files.txt"
    assert cs._gc.manifest_relpath("W731") == "scripts/output/_w0731_cascade_files.txt"


def test_plan_marks_spec_itself_stable_not_stray():
    spec = _spec()
    p = cs.plan(spec, ["scripts/output/_w9999_spec.json"], spec_path="scripts/output/_w9999_spec.json")
    assert p["to_stage"] == ["scripts/output/_w9999_spec.json"]
    assert p["strays"] == []


def test_plan_without_manifest_on_disk_has_no_gap():
    p = cs.plan(_spec(), ["a.md"], manifest_exists=False)
    assert p["row_gap"] is False
    assert p["to_stage"] == ["a.md"]


def test_main_dry_run_exit_zero_when_tree_clean(monkeypatch, tmp_path):
    """CLI 冒烟（第 42 槽 E3 要求的实质执行面）：干净树上干跑应 rc=0 且不落盘。"""
    spec = _spec()
    spec_path = tmp_path / "_w9999_spec.json"
    spec_path.write_text(__import__("json").dumps(spec, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(cs, "dirty_paths", lambda root=None: [])
    rc = cs.main(["--spec", str(spec_path)])
    assert rc == 0
    assert "W9999" in spec_path.read_text(encoding="utf-8"), "干跑不应改写 spec"


# ---- W1408：宿主运行态点号目录不进脏件判定面（品牌守卫复红根修的同批判据）----

def test_host_state_dot_dir_is_not_dirty_residue():
    """点号前缀顶层目录（宿主/工具运行态）不算本批脏件；仓库自用点号目录照常参与判定。"""
    assert cs._is_host_state(".some-host-state/memory/x.md") is True
    assert cs._is_host_state(".some-host-state") is True
    assert cs._is_host_state(".github/workflows/ci.yml") is False
    assert cs._is_host_state(".githooks/pre-commit") is False
    assert cs._is_host_state("scripts/chain_sync.py") is False


def test_dirty_paths_filters_host_state(monkeypatch):
    """dirty_paths 必须滤掉宿主点号目录行，同时保留正常脏件。"""
    fake = " M scripts/chain_sync.py\n?? .some-host-state/\n"

    class _R:
        returncode = 0
        stdout = fake
        stderr = ""

    monkeypatch.setattr(cs.subprocess, "run", lambda *a, **k: _R())
    assert cs.dirty_paths() == ["scripts/chain_sync.py"]


# ---- W1429：重命名批的旧名侧（git mv 后工作树不存在）不得拖垮整批暂存 ----

def test_missing_paths_detects_rename_source():
    """spec 必须登记旧名（第 51 槽按 rename 两侧判），但旧名已不在磁盘 ⇒ 暂存前须剔除。"""
    got = cs.missing_paths(["tests/unit/test_chain_sync.py", "tests/unit/__mv_away_for_w1429__.py"])
    assert got == ["tests/unit/__mv_away_for_w1429__.py"]


def test_main_fails_when_git_add_returns_nonzero(monkeypatch, tmp_path):
    """W1429 根修：旧实现打印 rc=128 后仍报 OK ⇒ 暂存静默失败；现须 fail-closed。"""
    spec = _spec(file_index_rows=["| tests/unit/test_chain_sync.py | W1429 | 现存件 |"])
    spec_path = tmp_path / "_w1429_spec.json"
    spec_path.write_text(__import__("json").dumps(spec, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(cs, "dirty_paths", lambda root=None: ["tests/unit/test_chain_sync.py"])

    class _R:
        returncode = 128
        stdout = ""
        stderr = "fatal: pathspec did not match"

    monkeypatch.setattr(cs.subprocess, "run", lambda *a, **k: _R())
    assert cs.main(["--spec", str(spec_path), "--apply"]) == 1
