"""W1519 单元测试·脚本去重第二批（gate_common 共享工具与薄包装）."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS = ROOT / "scripts"
for p in (SCRIPTS, SCRIPTS / "guardrails"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import check_audit_trigger as cat  # noqa: E402
import check_backlog_review as cbr  # noqa: E402
import check_frontmatter as cf  # noqa: E402
import check_glossary as cg  # noqa: E402
import check_nested_comprehension as cnc  # noqa: E402
import file_scan  # noqa: E402
import once_call as oc  # noqa: E402
from utils import gate_common as gc  # noqa: E402


def test_find_repo_root_matches_repo_layout():
    assert gc.find_repo_root(str(ROOT / "tests")) == str(ROOT)
    assert cat.ROOT == str(ROOT)


def test_cli_main_dispatches_self_test_and_check(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["prog", "--self-test"])
    assert gc.cli_main(lambda: 9, lambda: 0) == 0
    monkeypatch.setattr(sys, "argv", ["prog"])
    assert gc.cli_main(lambda: 7, lambda: 0) == 7


def test_ledger_text_shared_and_wrappers():
    expected = gc.ledger_text_for_preflight()
    assert expected[0].strip()
    assert cat.ledger_text_for_preflight() == expected
    assert cbr.ledger_text_for_preflight() == expected


def test_iter_content_files_shared_and_wrappers():
    files = list(gc.iter_content_files())
    assert files, "内容文件清单不得为空"
    assert all(p.startswith("docs/") and p.endswith(".md") and not p.endswith("/README.md") for p in files)
    assert list(cf.iter_content_files()) == list(gc.iter_content_files(cf.ROOT))
    assert list(cg.iter_content_files()) == list(gc.iter_content_files(cg.ROOT))


def test_guardrails_iter_py_files_wrappers():
    targets = [str(SCRIPTS / "guardrails")]
    expected = file_scan.iter_py_files(targets)
    assert expected
    assert cnc.iter_py_files(targets) == expected
    assert oc.iter_py_files(targets) == expected
