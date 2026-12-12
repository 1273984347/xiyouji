"""W1466 E-201 根治：CJK 路径的 git 取数面必须禁用八进制转义。

**这是坑表唯一的 T0 级坑（五次复发）**：W814 / W1014 / W1016 三次记过，W1167 第五次复发。

病根：`git ls-files` / `git diff --name-only` 默认 `core.quotePath=true`——路径含非 ASCII 时
输出成 `"docs/\345\205\250..."` 八进制转义，下游按路径处理必然找不到文件（而报错形式往往是
「文件不存在」或「清单为空」，指向错误方向）。

两种正解：① `-z`（NUL 分隔 + 不转义）② `-c core.quotePath=false`（关闭转义，仍换行分隔）。
本仓统一取 ②（改动小、不动下游分割逻辑）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# 会输出路径的 git 子命令
_PATH_CMDS = re.compile(r'"(ls-files|diff)"\s*,\s*"--name-only"|"(ls-files)"')
_GIT_CALL = re.compile(r"\[\s*['\"]git['\"]")


def scan_missing_quotepath(src: str):
    """纯函数：找出「git 取数但未关 quotepath 也未用 -z」的调用行。"""
    bad = []
    for ln, line in enumerate(src.splitlines(), 1):
        if not (_GIT_CALL.search(line) or "git -c" in line or "git -C" in line):
            continue
        if not re.search(r'(ls-files|diff"\s*,\s*"--name-only"|show"\s*,\s*"--name-only")', line):
            continue
        if "-z" in line or "quotePath=false" in line or "quotepath=false" in line:
            continue
        bad.append(ln)
    return bad


def test_all_git_path_queries_disable_quotepath():
    """全仓 `scripts/**/*.py` 的 git 取数调用必须关掉路径转义（E-201·T0 五次复发）。"""
    offenders = []
    for p in sorted(SCRIPTS_DIR.rglob("*.py")):
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for ln in scan_missing_quotepath(src):
            offenders.append("%s:%d" % (p.relative_to(ROOT).as_posix(), ln))
    assert not offenders, "git 取数面未关 quotepath（CJK 路径会被八进制转义）：%s" % offenders[:5]


def test_detector_negative_sample():
    """负样本自测：未关 quotepath 的形态必须被检出；两种正解必须放行。"""
    bad = 'subprocess.run(["git", "ls-files"], capture_output=True)\n'
    assert scan_missing_quotepath(bad) == [1]

    ok_quotepath = 'subprocess.run(["git", "-c", "core.quotePath=false", "ls-files"])\n'
    assert scan_missing_quotepath(ok_quotepath) == []

    ok_z = 'subprocess.run(["git", "ls-files", "-z"])\n'
    assert scan_missing_quotepath(ok_z) == []


def test_quotepath_actually_works_on_cjk_path():
    """端到端：关闭 quotepath 后，含中文的路径必须原样输出（不是八进制转义）。"""
    import subprocess
    r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "docs/00-导读"],
                       cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    assert lines, "未取到任何文件（路径或参数有误）"
    assert any("导读" in ln for ln in lines), "路径被转义（quotePath 未生效）"
    assert not any("\\3" in ln for ln in lines), "出现八进制转义残片"
