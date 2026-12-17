"""治理门禁台账文件清单判据（W1492：只认 git tracked，去磁盘存在兜底）。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_governance_docs as cgd  # noqa: E402

_ROW = "| W900 | 主题 | abc1234 | W900 | **已收官**（abc1234） | s | — | 本会话 | %s |\n"


def test_ghost_path_red():
    issues = cgd.ledger_file_list_issues(_ROW % "scripts/real_gate.py · scripts/ghost_gate.js", {"scripts/real_gate.py"}, set())
    assert len(issues) == 1 and "ghost_gate.js" in issues[0]


def test_tracked_path_pass():
    assert cgd.ledger_file_list_issues(_ROW % "scripts/real_gate.py", {"scripts/real_gate.py"}, set()) == []


def test_disk_existing_but_untracked_red():
    """存在磁盘但不在 git 索引（如 ignored/local-only 目录）：必须红，防本地绿 CI 红。"""
    assert (ROOT / "scripts/check_governance_docs.py").exists()
    issues = cgd.ledger_file_list_issues(_ROW % "scripts/check_governance_docs.py", set(), set())
    assert len(issues) == 1 and "check_governance_docs.py" in issues[0]


def test_archive_basename_pass_and_prose_ignored():
    assert cgd.ledger_file_list_issues(_ROW % "scripts/_moved_probe.py", set(), {"_moved_probe.py"}) == []
    assert cgd.ledger_file_list_issues(_ROW % "package-lock.json · scripts/x*.js · DESIGN §4A", set(), set()) == []


def test_real_ledger_clean_with_real_inputs():
    """真实台账在当前 tracked/archive 输入下零 FAIL（CI 同口径回归）。"""
    ledger = (ROOT / "docs/00-导读/W批次编号对账表.md").read_text(encoding="utf-8")
    assert cgd.ledger_file_list_issues(ledger, cgd._tracked_files(), cgd._archive_basenames()) == []


def test_self_test_all_pass(capsys):
    assert cgd._self_test() == 0
    out = capsys.readouterr().out
    assert "FAIL" not in out and "T13" in out
