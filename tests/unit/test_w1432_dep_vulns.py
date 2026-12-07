"""依赖漏洞巡检脚本测试（W1432）。

锁死 `scripts/check_dep_vulns.py` 的口径：
  · `npm audit --json` 解析（fixAvailable 布尔 / 对象两形态）；
  · 严重度归并与未知值回落 info；
  · high / critical 才阻断（low / moderate 报告不阻断——上游未必有修复版）；
  · 自检汇总行。

纯函数用例不触发网络与 npm；W1432 的实跑证据见 CHANGELOG 段。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_dep_vulns as dep  # noqa: E402


def _sample():
    return {"vulnerabilities": {
        "glob": {"severity": "moderate", "range": "<=14.0.5", "fixAvailable": True},
        "ws": {"severity": "high", "range": "<8.23.0", "fixAvailable": {"version": "8.23.0"}},
        "odd": {"severity": "unknown-level", "range": "*"},
    }}


def test_parse_npm_audit_two_fix_shapes():
    pkgs = dep.parse_npm_audit(_sample())
    assert pkgs["glob"]["fix"] is True
    assert pkgs["ws"]["fix"] == "8.23.0"


def test_severity_counts_and_unknown_fallback():
    counts = dep.count_severities(dep.parse_npm_audit(_sample()))
    assert counts == {"info": 1, "low": 0, "moderate": 1, "high": 1, "critical": 0}


def test_merge_sorts_by_severity_and_totals():
    merged = dep.merge_reports({"a": dep.parse_npm_audit(_sample())})
    assert merged["totals"]["total"] == 3
    assert merged["details"][0]["package"] == "ws", "high 必须排在最前"


def test_only_high_and_critical_block():
    assert dep.has_blocking({"totals": {s: 0 for s in dep.SEV_ORDER}}) is False
    only_mod = {s: 0 for s in dep.SEV_ORDER}
    only_mod["moderate"] = 4
    only_mod["total"] = 4
    assert dep.has_blocking({"totals": only_mod}) is False
    only_mod["high"] = 1
    assert dep.has_blocking({"totals": only_mod}) is True


def test_python_surfaces_cover_hashed_lockfile():
    """W1433：Python 面必须同时覆盖直依赖与哈希锁——30 条 Dependabot 告警全在后者。"""
    assert "scripts/requirements.txt" in dep.REQ_FILES
    assert "scripts/requirements-hashed.txt" in dep.REQ_FILES


def test_self_test_summary_line():
    assert dep.self_test() == 0
