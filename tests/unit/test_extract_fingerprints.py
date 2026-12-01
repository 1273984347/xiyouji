"""extract_fingerprints.py 单元测试（第 42 槽测试面 · W1369）

覆盖：
  1. 单源解析：3 条条目中 1 条无元信息 ⇒ entries=3 / missing_meta=1，且带号条目取到 E-NN
  2. 无 "⇒" 的条目计入 missing_fix
  3. 产量下限守卫：--min-entries 99 ⇒ 退出码 2 且不写产物

同一份测试在应用前（.workbuddy/pending/checks/）与应用后（scripts/）都可用。  # brand-ban 历史留痕（W1386 豁免登记）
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
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()

# 第 42 槽兼容分支判据锚点：语料含 `scripts/<name>` 字面量即算覆盖（勿改路径拼接）
CANON_REL = "scripts/extract_fingerprints.py"
PENDING_REL = ".workbuddy/pending/checks/extract_fingerprints.py"  # brand-ban 历史留痕（W1386 豁免登记）

SAMPLE = """# 样例坑表

- **判据靠子串定位会误判**（W9001 实证·E-201·跨项目通用·判据域）：用子串当唯一判据 ⇒ 纪律：改用结构锚点。
- **无元信息的早期条目**：只写了现象与根因。
- **有号但无修法段**（W9002 实证·E-202·跨项目通用·流程域）：这种条目只能做症状匹配。
"""


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("extract_fingerprints.py 未找到：scripts/ 与 .workbuddy/pending/checks/ 均无")  # brand-ban 历史留痕（W1386 豁免登记）


def run(*args: str):
    return subprocess.run([sys.executable, str(find_script())] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=180)


def test_parse_three_entries(tmp_path):
    src = tmp_path / "p.md"
    src.write_text(SAMPLE, encoding="utf-8")
    out = tmp_path / "fp.json"
    r = run("--src", str(src), "--out", str(out), "--min-entries", "1")
    assert r.returncode == 0, r.stdout + r.stderr
    d = json.loads(out.read_text(encoding="utf-8"))
    assert d["entry_count"] == 3
    assert d["missing_meta"] == 1, "第 2 条无元信息，应计入 missing_meta"
    assert d["missing_fix"] >= 1, "第 3 条无 ⇒ 修法段"
    ids = [i["id"] for i in d["items"] if i["id"]]
    assert ids == ["E-201", "E-202"], ids


def test_entry_guard_blocks_low_yield(tmp_path):
    src = tmp_path / "p.md"
    src.write_text(SAMPLE, encoding="utf-8")
    out = tmp_path / "never.json"
    r = run("--src", str(src), "--out", str(out), "--min-entries", "99")
    assert r.returncode == 2, "低于下限必须 fail-closed"
    assert "低于下限" in r.stdout
    assert not out.exists(), "守卫失败时不得写产物"
