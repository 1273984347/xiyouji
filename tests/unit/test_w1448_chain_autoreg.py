"""W1448 链内产物自动登记单测。

背景：`chain_sync` 对「不在 spec 登记面内的脏件」fail-closed，而级联各步每批都会改产物
⇒ 三次实证靠人工预登记仍漏（W1445 漏 32 件 / W1446 漏 27 件 / W1447 预登记 27 仍漏 8 件）
⇒ 每批多跑一轮 resume。

修法（用户 2026-12-10 批准边界）：**判据从「人工清单」换成「链内步骤的真实副作用」**——
batch_closeout 逐步快照 `git status` 差集，命中者自动登记；链外脏件仍 fail-closed。
resume 场景无逐步快照 ⇒ fallback 到「已跟踪脏件」，未跟踪新文件仍拦。

覆盖：
  1. plan：链内产物进 to_register、不进 strays；
  2. plan：链外脏件仍进 strays（防代提边界不变）；
  3. plan：已登记件不重复进 to_register；
  4. parse_status_paths：rename 取新名 / 反斜杠归一 / 空行跳过。
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402
import chain_sync as cs  # noqa: E402

SPEC = {
    "batch": "W9999",
    "file_index_rows": [
        "| scripts/foo.py | W9999 | 本批手改 |",
    ],
}


def test_plan_routes_chain_artifact_to_register():
    dirty = ["scripts/foo.py", "site/index.html"]
    p = cs.plan(SPEC, dirty, "", manifest_exists=False, chain_artifacts=["site/index.html"])
    assert p["to_register"] == ["site/index.html"]
    assert "site/index.html" not in p["strays"]


def test_plan_keeps_offchain_dirty_as_stray():
    """链外脏件（开工前就在树里的 / 并行会话的）必须仍判越界——防代提边界不变。"""
    dirty = ["site/index.html", "other/session-file.md"]
    p = cs.plan(SPEC, dirty, "", manifest_exists=False, chain_artifacts=["site/index.html"])
    assert p["strays"] == ["other/session-file.md"]


def test_plan_does_not_reregister_listed_path():
    dirty = ["scripts/foo.py"]
    p = cs.plan(SPEC, dirty, "", manifest_exists=False, chain_artifacts=["scripts/foo.py"])
    assert p["to_register"] == [], "已登记件不得重复登记"


def test_plan_without_chain_artifacts_keeps_all_stray():
    dirty = ["site/index.html"]
    p = cs.plan(SPEC, dirty, "", manifest_exists=False)
    assert p["strays"] == ["site/index.html"]
    assert p["to_register"] == []


def test_parse_status_paths_rename_takes_new_name():
    text = "R  old/a.html -> new/b.html\n M site\\index.html\n\n?? untracked.txt\n"
    got = bc.parse_status_paths(text)
    assert "new/b.html" in got
    assert "old/a.html" not in got
    assert "site/index.html" in got
    assert "untracked.txt" in got
    assert "" not in got


def test_parse_status_paths_empty():
    assert bc.parse_status_paths("") == set()
    assert bc.parse_status_paths(None) == set()


def test_parse_status_paths_z_keeps_cjk_intact():
    """E-201：唯一可还原非 ASCII 的形态是 -z（非 -z 会八进制转义·实测 core.quotePath=false 也照转）。"""
    text = " M docs/00-导读/项目说明.md\0R  new/c.html\0old/c.html\0?? site/index.html\0"
    got = bc.parse_status_paths_z(text)
    assert "docs/00-导读/项目说明.md" in got, "中文路径被转义或丢失"
    assert "new/c.html" in got
    assert "old/c.html" not in got, "rename 旧侧不得计入"
    assert "site/index.html" in got


def test_parse_status_paths_z_empty():
    assert bc.parse_status_paths_z("") == set()
    assert bc.parse_status_paths_z(None) == set()
