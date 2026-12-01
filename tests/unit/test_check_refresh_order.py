"""check_refresh_order.py 单元测试（第 42 槽测试面 · W 待定）

用临时 git 仓库验证三种状态语义（不碰主仓库）：
  1. 无改动 → 退出码 0
  2. 工作区已改但未暂存（` M`）→ --strict 下退出码 1，并给出 git add 提示
  3. 已暂存（`M `）→ 退出码 0（批内正常态）

依赖脚本的 --root 参数（测试专用入口，缺省仍指向仓库根）。
"""
import subprocess
import sys
from pathlib import Path

import pytest


def _repo_root() -> Path:
    """向上找仓库根（pytest.ini 或 .git）。固定层数会在 tests/unit/ 与 .workbuddy/pending/tests/  # brand-ban 历史留痕（W1386 豁免登记）
    两种深度下取到不同目录（A 组 #2：原 parents[3] 迁到 tests/unit 后指向 D:////）。"""
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()


# 第 42 槽（check_script_coverage）的覆盖判据有一条兼容分支：
# 语料中出现 `scripts/<name>` 完整字面量即算「四面覆盖」。下面这行是**判据锚点**，
# 不要改成 os.path.join 拼接，否则字面量消失、落地后第 42 槽会报假红（A 组 #3）。
CANON_REL = "scripts/check_refresh_order.py"
PENDING_REL = ".workbuddy/pending/checks/check_refresh_order.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("check_refresh_order.py 未找到：scripts/ 与 .workbuddy/pending/checks/ 均无（定位失败必须报错，不能 skip 成绿）")  # brand-ban 历史留痕（W1386 豁免登记）


def git(repo: Path, *args: str):
    return subprocess.run(["git"] + list(args), cwd=str(repo), capture_output=True,
                          text=True, encoding="utf-8", errors="ignore")


def init_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.invalid")
    git(repo, "config", "user.name", "t")
    (repo / "a.txt").write_text("v1\n", encoding="utf-8")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-q", "-m", "init")
    return repo


def run(script: Path, repo: Path, *args: str):
    return subprocess.run([sys.executable, str(script), "--root", str(repo)] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=120)


def test_clean_worktree_passes(tmp_path):
    repo = init_repo(tmp_path)
    r = run(find_script(), repo, "--paths", "a.txt", "--strict")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "violations=0" in r.stdout


def test_unstaged_change_violates(tmp_path):
    repo = init_repo(tmp_path)
    (repo / "a.txt").write_text("v2\n", encoding="utf-8")
    r = run(find_script(), repo, "--paths", "a.txt", "--strict")
    assert r.returncode == 1, "未暂存改动必须判违规"
    assert "git add a.txt" in r.stdout


def test_staged_change_passes(tmp_path):
    repo = init_repo(tmp_path)
    (repo / "a.txt").write_text("v3\n", encoding="utf-8")
    git(repo, "add", "a.txt")
    r = run(find_script(), repo, "--paths", "a.txt", "--strict")
    assert r.returncode == 0, "已暂存属批内正常态，不应判违规"
