"""risk_precheck.py 单元测试（第 42 槽测试面 · W1372）

锁住三条语义：
  1. 门禁脚本路径命中 RK-3（HIGH），缺省退出码 0（只提示不阻断）；`--strict` 才返回 1
  2. RK-5 是成对规则：docs 改动**同时**带 CHANGELOG 时不再命中
  3. `--json` 输出可解析且含 findings
"""
import json
import subprocess
import sys
from pathlib import Path


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根：%s" % here)


ROOT = _repo_root()

# 第 42 槽兼容分支判据锚点（勿改路径拼接）
CANON_REL = "scripts/risk_precheck.py"
PENDING_REL = ".workbuddy/pending/checks/risk_precheck.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("risk_precheck.py 未找到")


def run(*args: str):
    return subprocess.run([sys.executable, str(find_script())] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=120)


def test_gate_script_hits_rk3_but_does_not_block():
    r = run("--paths", "scripts/check_doc_sync.py")
    assert r.returncode == 0, "预判工具缺省不得阻断"
    assert "RK-3" in r.stdout
    assert "HIGH" in r.stdout


def test_strict_returns_one_on_high():
    r = run("--paths", "scripts/verify_delivery.py", "--strict")
    assert r.returncode == 1, "--strict 下出现 HIGH 应返回 1"


def test_rk5_pair_rule_suppressed_when_changelog_present():
    r = run("--paths", "docs/00-导读/文档规范.md", "CHANGELOG.md")
    assert "RK-5" not in r.stdout, "同时改 CHANGELOG 时 RK-5 不应命中"


def test_json_payload_shape():
    r = run("--paths", "site/tokens.css", "--json")
    assert r.returncode == 0
    d = json.loads(r.stdout)
    assert d["paths"] == 1
    assert any(f["rule"] == "RK-4" for f in d["findings"])
