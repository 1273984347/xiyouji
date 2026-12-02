"""W1397 机器判据：提交钩子单一权威目录（防 E-312 复发）。

根因：core.hooksPath=.githooks 而 .githooks/ 只有 pre-push ⇒ .git/hooks/pre-commit
被旁路，gates.md「pre-commit 强制」成为假机制；install_hooks.sh 又写回旧目录。
本测试把「单一目录 + 全链内容 + 安装目标」变成可执行断言，不再靠文档记忆。

运行：py -3 -m pytest tests/unit/test_hook_wiring.py -q
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
HOOK = ROOT / ".githooks" / "pre-commit"
INSTALL = ROOT / "scripts" / "install_hooks.sh"


def test_versioned_precommit_exists_and_executable():
    assert HOOK.is_file(), "仓库 .githooks/pre-commit 缺失（随 clone 入库的唯一权威提交门禁）"
    # Windows 文件系统不保留 exec 位 ⇒ 以 Git 索引模式为准（fresh clone 即 100755）。
    out = subprocess.run(
        ["git", "ls-files", "-s", "--", ".githooks/pre-commit"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    assert out.startswith("100755 "), "版本化 pre-commit 在 Git 索引中不可执行（%r）" % out[:40]


def test_precommit_contains_full_gate_chain():
    body = HOOK.read_text(encoding="utf-8")
    assert "verify_delivery.py" in body and "--scope auto" in body
    assert "gitleaks" in body
    assert "agent-guardrails block" in body and "check_changed.sh" in body
    assert body.rstrip().endswith("exit 0")


def test_precommit_has_no_machine_absolute_path():
    body = HOOK.read_text(encoding="utf-8")
    assert "/c/Users/" not in body, "版本化钩子含机器绝对路径（fresh clone 不可移植）"
    assert "C:\\Users\\" not in body


def test_installer_targets_single_hook_dir():
    body = INSTALL.read_text(encoding="utf-8")
    assert 'HOOKS_DIR="$TARGET/.githooks"' in body
    assert 'HOOK="$HOOKS_DIR/pre-commit"' in body
    assert 'HOOKS_DIR="$TARGET/.git/hooks"' not in body, "安装器仍写回被旁路的 .git/hooks"


def test_installer_warns_when_hookspath_not_set():
    body = INSTALL.read_text(encoding="utf-8")
    assert "core.hooksPath" in body and "config --get" in body


def test_push_hook_still_present():
    assert (ROOT / ".githooks" / "pre-push").is_file()


def test_push_hook_executable_in_index_and_chains_lfs():
    """W1400（对抗审查 P1-1）：pre-push 也必须 100755 且显式链 git lfs。

    根因：Windows 的 exec 位不被文件系统保留 ⇒ 只在工作树 `ls -l` 看是 -rwxr-xr-x，
    但索引里仍是 100644 ⇒ POSIX/CI fresh clone 上 git 直接忽略该钩子（静默失效，E-312 同族）；
    core.hooksPath 又会旁路 .git/hooks/pre-push（git-lfs 写入的上传钩子）⇒ LFS 对象推前漏传。
    """
    out = subprocess.run(
        ["git", "ls-files", "-s", "--", ".githooks/pre-push"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    assert out.startswith("100755 "), "版本化 pre-push 在 Git 索引中不可执行（%r）" % out[:40]
    body = (ROOT / ".githooks" / "pre-push").read_text(encoding="utf-8")
    assert 'git lfs pre-push "$@"' in body, "pre-push 未链 LFS 上传钩子（hooksPath 已旁路 .git/hooks/pre-push）"
