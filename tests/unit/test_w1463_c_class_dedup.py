"""W1463 C 类去重后唯一真新增：#2 隐式 stdlib 属性依赖（E-34）。

去重结论（30 条候选 → 27 重合 / 1 可做 / 2 不做）见
`docs/11-方案报告/治理与核查/w1463-C类去重与落地.md`。

本条病根（W1005 实证）：`check_plan_template.py` 写 `R.io.open(full, ...)`（`R` = 被 import 的
`plan_template_review`）——依赖对方模块**恰好也** `import io`。对方某天删掉那个 import 或不是
同一条 import 链，调用点就 `AttributeError`，而错误在**新增调用点**时才引爆（存量调用点早已跑通）。
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# stdlib 里常被「借道」的模块名（对方模块恰好 import 过，调用方就以为能透传）
_STDLIB_NAMES = {
    "io", "os", "sys", "re", "json", "time", "pathlib", "subprocess", "shutil",
    "collections", "hashlib", "base64", "datetime", "tempfile", "glob", "itertools",
}


def find_implicit_attribute_deps(src: str):
    """纯函数：找出「借道被 import 模块的属性」形态（E-34）。

    **收窄后的口径**（首版误报 `datetime.datetime.now()` 这类合法写法，已订正）：
    只有 `X.<stdlib名>.<attr>` 且 **X 是同名 import 的别名**、且 **X != 中间段** 才算。
    例：`import plan_template_review as R` 后写 `R.io.open(...)` ⇒ X=R（别名）、中间段=io（不同名）⇒ 报。
    `import datetime` 后写 `datetime.datetime.now()` ⇒ X==中间段 ⇒ 合法，不报。
    `m.re.xxx`（m 是正则对象）⇒ X 不是 import 别名 ⇒ 不报。
    """
    aliases = set()
    for m in re.finditer(r"^\s*import\s+[\w.]+\s+as\s+([A-Za-z_]\w*)", src, re.M):
        aliases.add(m.group(1))
    if not aliases:
        return []
    pat = re.compile(r"\b([A-Za-z_]\w*)\.(%s)\." % "|".join(sorted(_STDLIB_NAMES)))
    out = []
    for m in pat.finditer(src):
        head, mid = m.group(1), m.group(2)
        if head in aliases and head != mid:
            out.append(m.group(0))
    return out


def test_no_implicit_stdlib_attribute_dependency():
    """全仓 `scripts/*.py` 不得出现 `X.<stdlib>.<attr>` 形态（E-34 防回退）。

    正解：要么自己 `import io` 后用 `io.open(...)`，要么让对方模块显式暴露该能力
    （而显式暴露也不能靠"恰好 import 过"——要 `from io import open as _open` 这类明确导出）。
    """
    hits = []
    for p in sorted(SCRIPTS_DIR.glob("*.py")):
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        found = find_implicit_attribute_deps(src)
        if found:
            hits.append("%s: %s" % (p.name, found[:2]))
    assert not hits, "存在隐式 stdlib 属性依赖（E-34）：%s" % hits[:5]


def test_detector_catches_known_pattern():
    """负样本自测：检测器对 E-34 的原始形态必须报红，对正解形态必须放行。"""
    bad = "import plan_template_review as R\ndata = R.io.open(full, 'r')\n"
    assert len(find_implicit_attribute_deps(bad)) == 1
    # 合法形态：同名嵌套（datetime.datetime）/ 非 import 别名（m.re）
    ok = "import datetime\nt = datetime.datetime.now()\nm.re.split(',')\n"
    assert find_implicit_attribute_deps(ok) == []

    good = "import io\ndata = io.open(full, 'r')\nother = sys.argv\n"
    assert find_implicit_attribute_deps(good) == []


def test_check_scripts_parse_as_ast():
    """附带：`scripts/*.py` 必须可 AST 解析（隐式属性依赖的静态检测前提）。

    若某脚本语法坏掉，AST 类检测会静默跳过它 —— 这里是那道兜底。
    """
    bad = []
    for p in sorted(SCRIPTS_DIR.glob("*.py")):
        try:
            ast.parse(p.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError as exc:
            bad.append("%s: %s" % (p.name, exc.msg))
    assert not bad, "脚本无法 AST 解析：%s" % bad[:5]
