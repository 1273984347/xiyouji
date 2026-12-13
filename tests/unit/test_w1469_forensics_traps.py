"""W1469 取证枚举四陷阱（W563-W566 三犯沉淀·④ W649 补录）。

| # | 陷阱 | 可判性 | 本批判据 |
|---|---|---|---|
| ① | 站点/全仓级枚举用 shell 单层 glob | **可判** | 断言 `.sh` 无「无路径前缀的顶层 glob 遍历」 |
| ② | `grep -n` 行号前缀与其他输出混读 | **弱（人读错·机器难判）** | 断言脚本不把 `grep -n` 输出当结构化数据解析 |
| ③ | ugrep 循环失真 | **可判** | 断言仓内脚本不用 ugrep（改用 Python 重扫） |
| ④ | 磁盘存在 ≠ 已跟踪 | **可判（语义级）** | 断言「判仓库归属」的实现必须出现 `ls-files` |

实测现状：四条的触发面当前**全为 0**——本批是「防回退」而非「修缺陷」。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _shell_files():
    return sorted(SCRIPTS_DIR.rglob("*.sh")) + sorted((ROOT / ".githooks").rglob("*.sh"))


# ---------------- ① shell 单层 glob ----------------

# 顶层单层 glob：`for x in *.md` / `for x in *.py`（无目录前缀 ⇒ 只匹配当前层）
_TOPLEVEL_GLOB = re.compile(r"^\s*(for\s+\w+\s+in|)\s*\*\.\w+\b")


def find_toplevel_glob(src: str):
    """纯函数：找出无路径前缀的顶层单层 glob 遍历行号。"""
    out = []
    for ln, line in enumerate(src.splitlines(), 1):
        s = line.strip()
        # 只豁免注释行与「以 echo 起首」的提示文案；循环体内的 echo 不豁免（否则漏检最常见形态）
        if s.startswith("#") or s.startswith("echo"):
            continue
        m = _TOPLEVEL_GLOB.match(line)
        if not m:
            continue
        # `for f in *.md` 且无 `**` / 无目录前缀 ⇒ 单层
        if "**" in s or "/" in s.split(" in ")[-1]:
            continue
        out.append(ln)
    return out


def test_no_toplevel_shell_glob_in_repo_wide_enumeration():
    """① 仓级枚举禁 shell 单层 glob（`for f in *.md` 只扫当前层·曾漏 scripts/B_人物/ 子目录）。"""
    offenders = []
    for p in _shell_files():
        bad = find_toplevel_glob(p.read_text(encoding="utf-8", errors="replace"))
        offenders += ["%s:%d" % (p.name, ln) for ln in bad]
    assert not offenders, "发现顶层单层 glob 遍历（应用 find 或 Python glob recursive）：%s" % offenders[:5]


def test_glob_detector_negative_sample():
    """检测器自测：单层 glob 必检；`**` 与带目录前缀放行。"""
    assert find_toplevel_glob("for f in *.md; do echo $f; done\n") == [1]
    assert find_toplevel_glob("for f in docs/*.md; do :; done\n") == []
    assert find_toplevel_glob("for f in **/*.md; do :; done\n") == []


# ---------------- ③ ugrep ----------------

def test_no_ugrep_in_repo_scripts():
    """③ 禁 ugrep（循环失真·同会话三犯）——循环内检索一律 Python 重扫。"""
    offenders = []
    for p in list(SCRIPTS_DIR.rglob("*.py")) + list(SCRIPTS_DIR.rglob("*.sh")):
        if "node_modules" in p.as_posix():
            continue
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        # 只查「调用」形态（注释里提到 ugrep 是允许的——本文件自己就提到）
        for ln, line in enumerate(src.splitlines(), 1):
            s = line.strip()
            if s.startswith("#") or s.startswith('"""') or s.startswith("'"):
                continue
            if re.search(r"(^|[\s\"'])(ug|ugrep)\s+-", s):
                offenders.append("%s:%d" % (p.relative_to(ROOT).as_posix(), ln))
    assert not offenders, "发现 ugrep 调用（循环失真风险）：%s" % offenders[:5]


# ---------------- ④ 磁盘存在 ≠ 已跟踪 ----------------

def test_repo_membership_checks_use_git_ls_files():
    """④ 判「文件是否在仓库内」必须核 `git ls-files`，不得只看磁盘存在。

    判据形态：凡函数名/注释含「跟踪 / tracked / 入库 / 仓库内」语义的实现，其函数体里
    必须出现 `ls-files`（或调用已封装此判定的公共函数）。W649 实证：见 `docs/S4-学术投稿/`
    目录在磁盘即判「投稿包滞留待出库」，实际 W620 已 untrack 出库 ⇒ 失真前提污染三份产物。
    """
    import ast
    offenders = []
    for p in sorted(SCRIPTS_DIR.glob("check_*.py")):
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(src)
        except (OSError, SyntaxError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            name = node.name.lower()
            doc = ast.get_docstring(node) or ""
            # 收窄口径（首版把任何 docstring 含「跟踪」的都算进来 ⇒ 大量误报）
            intent = ("track" in name
                      or any(k in doc for k in ("是否跟踪", "是否入库", "在仓库内", "已入库", "tracked?")))
            if not intent:
                continue
            body = ast.get_source_segment(src, node) or ""
            if "ls-files" not in body:
                offenders.append("%s::%s" % (p.name, node.name))
    assert not offenders, "「判仓库归属」的函数未核 git ls-files（磁盘存在≠已跟踪）：%s" % offenders[:5]


def test_membership_probe_demonstrates_both_axes():
    """④ 端到端：磁盘存在与索引存在是两个独立事实，判据必须能区分。

    用仓内一个**已 gitignore 但磁盘存在**的路径验证：`os.path.exists` 为真而 `ls-files` 为空。
    """
    import subprocess
    import tempfile
    # 造一个磁盘存在但未跟踪的文件（放 tmpe/·已 gitignore）
    tmpdir = ROOT / "tmpe"
    if not tmpdir.is_dir():
        tmpdir = ROOT
    with tempfile.NamedTemporaryFile(dir=str(tmpdir), suffix=".txt", delete=False, mode="w", encoding="utf-8") as fh:
        fh.write("probe")
        probe = fh.name
    try:
        assert Path(probe).exists(), "probe 未落盘"
        r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "--error-unmatch", probe],
                           cwd=str(ROOT), capture_output=True, text=True)
        assert r.returncode != 0 or not (r.stdout or "").strip(), \
            "未跟踪文件竟出现在 ls-files 输出（判据本身有误）"
    finally:
        Path(probe).unlink(missing_ok=True)
