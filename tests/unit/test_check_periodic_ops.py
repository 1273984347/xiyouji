"""W1517 单元测试·check_periodic_ops.py（周期运维到期机器哨）。"""
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from check_periodic_ops import evaluate, parse_checklist  # noqa: E402

SAMPLE = (
    "| 频率 | 动作 | 判据 / 命令 | 最近执行 | 下次到期 |\n"
    "|:--:|:---|:---|:---|:---|\n"
    "| 每月 | PG 恢复演练 | restore-drill | —（未执行） | **2026-12-14**（+30 天） |\n"
    "| 每季 | 归档回放 | verify | — | **2027-02-14** |\n"
    "| 事件驱动 | 降级登记 | handover | 落点 | — |\n"
)


def test_parse_checklist_keeps_only_dated_rows():
    rows = parse_checklist(SAMPLE)
    assert len(rows) == 2
    assert rows[0]["action"] == "PG 恢复演练"
    assert rows[0]["due"] == "2026-12-14"
    assert rows[1]["due"] == "2027-02-14"


def test_parse_checklist_skips_header_and_separator():
    rows = parse_checklist("| 频率 | 动作 | x | y | z |\n|:--:|:--:|---|:--|---|\n")
    assert rows == []


def test_overdue_warn_and_30_day_hard_threshold():
    rows = parse_checklist(SAMPLE)
    warns, hards = evaluate("2026-12-19", rows)
    assert len(warns) == 1 and "已逾期 5 天" in warns[0] and hards == []
    warns2, hards2 = evaluate("2027-01-13", rows)
    assert len(warns2) == 1 and len(hards2) == 1 and "已逾期 30 天" in hards2[0]


def test_due_date_today_is_not_overdue():
    rows = parse_checklist(SAMPLE)
    warns, _ = evaluate("2026-12-14", rows)
    assert warns == []


def test_real_checklist_pg_drill_is_parsed():
    root = Path(__file__).resolve().parent.parent.parent
    text = (root / "docs" / "agent" / "periodic-ops-checklist.md").read_text(encoding="utf-8")
    rows = parse_checklist(text)
    # W1529 回填后健康态：最近执行 W1529·下次到期 2027-01-23（解析面随实况更新）
    row = next(r for r in rows if r["action"].startswith("PG 恢复演练"))
    assert row["due"] == "2027-01-23" and "W1529" in text


def test_self_test_and_cli_modes():
    script = str(SCRIPTS_DIR / "check_periodic_ops.py")
    r = subprocess.run([sys.executable, script, "--self-test"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    # W1529 回填后 due=2027-01-23 ⇒ 逾期日锚随实况改 2027-02-05（due+13 天·同样越过阈值）
    r2 = subprocess.run([sys.executable, script, "--today", "2027-02-05"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    assert r2.returncode == 0 and "PG 恢复演练" in r2.stdout and "已逾期" in r2.stdout
    r3 = subprocess.run([sys.executable, script, "--today", "2027-02-05", "--strict"],
                        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    assert r3.returncode == 1
