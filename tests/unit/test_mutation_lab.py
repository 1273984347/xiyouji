"""mutation_lab.py 单元测试（第 42 槽测试面 · W1372）

锁住 A 组 #1 修复后的三条安全语义：
  1. `--coverage` 能在落地位置正确解析仓库根（曾因固定层数在 scripts/ 下指到盘根）
  2. `--apply --worktree .`（主工作树）必须拒绝，退出码 2
  3. 副本注入：门禁判红后**原文件必须还原**，且退出码 0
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
CANON_REL = "scripts/mutation_lab.py"
PENDING_REL = ".workbuddy/pending/checks/mutation_lab.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("mutation_lab.py 未找到")


def run(*args: str):
    return subprocess.run([sys.executable, str(find_script())] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=180)


def test_coverage_resolves_repo_root():
    r = run("--coverage")
    assert r.returncode == 0, r.stdout + r.stderr
    first = r.stdout.splitlines()[0]
    gates = int(first.split("gates=")[1].split()[0])
    assert gates >= 100, "门禁数异常（%d）——仓库根解析可能仍指错" % gates


def test_apply_refuses_main_worktree():
    r = run("--apply", "--worktree", ".", "--only", "NOPE")
    assert r.returncode == 2, "主工作树必须被拒绝"
    assert "REFUSED" in r.stdout


def test_apply_mutates_then_restores(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    (wt / "target.txt").write_text("OK\n", encoding="utf-8")
    (wt / "gate.py").write_text(
        "import sys,os\n"
        "p=os.path.join(os.path.dirname(__file__),'target.txt')\n"
        "sys.exit(1 if 'BROKEN' in open(p,encoding='utf-8').read() else 0)\n",
        encoding="utf-8")
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"specs": [{
        "id": "T1", "slot": 1, "script": "gate.py",
        "mutations": [{"target": "target.txt", "type": "replace_text",
                       "find": "OK", "replace": "BROKEN"}],
        "expect": "FAIL"}]}, ensure_ascii=False), encoding="utf-8")

    r = run("--apply", "--worktree", str(wt), "--spec", str(spec))
    assert r.returncode == 0, r.stdout + r.stderr
    assert '"status": "ok"' in r.stdout
    assert "restored 1 file(s)" in r.stdout
    assert (wt / "target.txt").read_text(encoding="utf-8") == "OK\n", "注入后必须还原原文件"
