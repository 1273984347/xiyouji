"""check_path_form.py 单元测试（第 42 槽测试面 · W 待定）

同一份测试在「应用前」与「应用后」都可用：优先找 scripts/ 下的正本，
回退到备件包 .workbuddy/pending/checks/。  # brand-ban 历史留痕（W1386 豁免登记）

覆盖三条判据：
  1. 干净文件 → 退出码 0
  2. 含 MSYS 路径字面量 → --strict 下退出码 1 且输出 P1
  3. 扫描面不足（空目录，默认 --min-scanned 300）→ 退出码 2（"没扫到"不得伪装"零违规"）
"""
import os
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
CANON_REL = "scripts/check_path_form.py"
PENDING_REL = ".workbuddy/pending/checks/check_path_form.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("check_path_form.py 未找到：scripts/ 与 .workbuddy/pending/checks/ 均无（定位失败必须报错，不能 skip 成绿）")  # brand-ban 历史留痕（W1386 豁免登记）


def run(script: Path, *args: str):
    return subprocess.run([sys.executable, str(script)] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=120)


def test_clean_file_passes(tmp_path):
    # 样本与 L58 同纪律：完整形态不落测试源码（防自家检查器判本文件 local_path·E-324 批内修）。
    win_path_example = "C:/" + "Users/a"
    (tmp_path / "ok.py").write_text("x = '%s'\n" % win_path_example, encoding="utf-8")
    r = run(find_script(), "--scan", str(tmp_path), "--min-scanned", "0", "--strict")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "violations=0" in r.stdout


def test_msys_path_violates(tmp_path):
    # 样本刻意不在源码里写成「引号 + /c/」的完整字面量：否则本文件会被自家检查器判 P1（自伤）。
    msys_example = "/" + "c/Users/someone/file.txt"
    (tmp_path / "bad.py").write_text('p = "%s"\n' % msys_example, encoding="utf-8")
    r = run(find_script(), "--scan", str(tmp_path), "--min-scanned", "0", "--strict")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "[P1]" in r.stdout


def test_empty_scan_surface_is_not_clean(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    r = run(find_script(), "--scan", str(empty), "--strict")
    assert r.returncode == 2, "扫描面塌陷必须退出码 2，而不是报零违规"
    assert "低于下限" in r.stdout


def test_quoted_url_not_flagged(tmp_path):
    (tmp_path / "url.py").write_text('u = "https://example.com/c/page"\n', encoding="utf-8")
    r = run(find_script(), "--scan", str(tmp_path), "--min-scanned", "0", "--strict")
    assert r.returncode == 0, "URL 中的 /c/ 不应被判为 MSYS 路径"
