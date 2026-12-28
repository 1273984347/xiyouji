"""W1569：备份链脚本形态锁（第 42 槽 G1 测试引用面）。

覆盖 push_mirror_backup.py 的三个不触网形态：
1. --dry-run 只打印不推（exit 0 + 输出含 DRY-RUN）；
2. 契约常量文本锁（镜像分支名/默认远端=专用备份仓）；
3. 推送命令带 --no-verify（备份推不过 origin 闸门链·W1569 演练实证）。
"""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT_REL = "scripts/push_mirror_backup.py"
SCRIPT = os.path.join(ROOT, SCRIPT_REL)


def _run(args):
    return subprocess.run(
        [sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=60
    )


def test_dry_run_prints_without_pushing():
    r = _run(["--dry-run"])
    assert r.returncode == 0
    assert "DRY-RUN" in r.stdout


def test_contract_constants():
    src = open(SCRIPT, encoding="utf-8").read()
    assert 'MIRROR_REF = "public-mirror"' in src
    assert 'DEFAULT_REMOTE = "backup"' in src


def test_push_uses_no_verify():
    src = open(SCRIPT, encoding="utf-8").read()
    assert '"--no-verify"' in src, "备份推必须带 --no-verify（不过 origin 闸门链·W1569 实证）"
