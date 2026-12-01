"""build_entry_map.py 单元测试（第 42 槽测试面 · W1369）

覆盖：
  1. 从临时根目录的 workflow 文本中识别「解释器 + scripts/路径」强引用
  2. `hook-source` 元条目：在版 `.githooks/<hook>` 优先于 `.git/hooks/<hook>`（A 组 #8 修复的守卫）
  3. 产量守卫：--min-scripts 99 ⇒ 退出码 2 且不写产物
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

# 第 42 槽兼容分支判据锚点（勿改路径拼接）
CANON_REL = "scripts/build_entry_map.py"
PENDING_REL = ".workbuddy/pending/checks/build_entry_map.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("build_entry_map.py 未找到：scripts/ 与 .workbuddy/pending/checks/ 均无")  # brand-ban 历史留痕（W1386 豁免登记）


def run(*args: str):
    return subprocess.run([sys.executable, str(find_script())] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=180)


def make_root(tmp_path: Path) -> Path:
    root = tmp_path / "fakeroot"
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".github" / "workflows" / "ci.yml").write_text(
        "jobs:\n  t:\n    steps:\n      - run: py -3 scripts/check_alpha.py --strict\n",
        encoding="utf-8")
    (root / ".githooks").mkdir()
    (root / ".githooks" / "pre-push").write_text(
        "#!/bin/sh\npy -3 scripts/check_beta.py\n", encoding="utf-8")
    (root / ".git" / "hooks").mkdir(parents=True)
    (root / ".git" / "hooks" / "pre-push").write_text(
        "#!/bin/sh\npy -3 scripts/check_gamma.py\n", encoding="utf-8")
    return root


def test_workflow_strong_ref_detected(tmp_path):
    root = make_root(tmp_path)
    out = tmp_path / "em.json"
    r = run("--root", str(root), "--out", str(out), "--min-entries", "1", "--min-scripts", "1")
    assert r.returncode == 0, r.stdout + r.stderr
    d = json.loads(out.read_text(encoding="utf-8"))
    scripts = {e["script"] for e in d["entries"]}
    assert "scripts/check_alpha.py" in scripts, scripts


def test_githooks_preferred_over_git_hooks(tmp_path):
    root = make_root(tmp_path)
    out = tmp_path / "em2.json"
    r = run("--root", str(root), "--out", str(out), "--min-entries", "1", "--min-scripts", "1")
    assert r.returncode == 0, r.stdout + r.stderr
    d = json.loads(out.read_text(encoding="utf-8"))
    src = {e["script"] for e in d["entries"] if e.get("kind") == "hook-source"}
    assert "(.githooks)" in src, "在版 .githooks 应优先于 .git/hooks：%s" % src
    scripts = {e["script"] for e in d["entries"]}
    assert "scripts/check_beta.py" in scripts
    assert "scripts/check_gamma.py" not in scripts, "两者都在时应只取 .githooks"


def test_script_guard_blocks_low_yield(tmp_path):
    root = make_root(tmp_path)
    out = tmp_path / "never.json"
    r = run("--root", str(root), "--out", str(out), "--min-scripts", "99")
    assert r.returncode == 2, "低于下限必须 fail-closed"
    assert "低于脚本数下限" in r.stdout or "低于下限" in r.stdout
    assert not out.exists()
