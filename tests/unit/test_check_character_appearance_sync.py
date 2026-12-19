"""W1518 单元测试·人物出场双源同步校验（第 85 门禁）。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_character_appearance_sync  # noqa: E402


def test_diff_keys_equal_returns_empty():
    fresh = {"total_chapters": 100, "characters": [{"name": "孙悟空"}]}
    assert check_character_appearance_sync.diff_keys(fresh, dict(fresh)) == []


def test_diff_keys_detects_value_and_missing_and_extra():
    fresh = {"total_chapters": 100, "characters": [{"name": "孙悟空"}]}
    page = {"total_chapters": 99, "extra": 1}
    issues = check_character_appearance_sync.diff_keys(fresh, page)
    assert any("total_chapters" in s for s in issues)
    assert any("characters" in s and "缺键" in s for s in issues)
    assert any("extra" in s and "多键" in s for s in issues)


def test_self_test_cli_passes():
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / "check_character_appearance_sync.py"), "--self-test"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=120, cwd=str(ROOT),
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "SELF-TEST PASS" in r.stdout


def test_gate_mounted_in_verify_delivery():
    src = (SCRIPTS / "verify_delivery.py").read_text(encoding="utf-8")
    assert "check_character_appearance_sync.py" in src
    assert "第 85 门禁 人物出场双源同步" in src
