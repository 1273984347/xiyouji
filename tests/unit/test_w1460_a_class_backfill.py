"""W1460 A 类补测：1 条确认幽灵的守卫 + 3 条「无锚点」条目的判据化。

W1459 核验结论驱动本批：
- **幽灵 1 条**（js-csp L13）：`fullPage` 截图不触发 IntersectionObserver，须滚动穿透；
  原锚点 `_w554_review.js` 已被 W735 归档 ⇒ 本批把逻辑**接进现役 `batch_screenshots.js`** 并加守卫。
- **无锚点 3 条判据化**（L45 门禁依赖核对 / L141 workflow paths 过滤 / L261 就绪链一次 push）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


# ---------------- 幽灵补测：滚动穿透 ----------------

def test_screenshot_chain_has_scroll_through():
    """js-csp L13：`fullPage` 截图前必须逐屏滚动穿透，否则 `.reveal-in` 区块截成空白。

    原锚点 `scripts/_w554_review.js` 已于 W735 归档 ⇒ W1460 把逻辑接进现役截图链。
    """
    p = SCRIPTS_DIR / "batch_screenshots.js"
    assert p.is_file(), "现役截图链缺失"
    text = p.read_text(encoding="utf-8", errors="replace")
    assert "scrollTo" in text and "innerHeight" in text, "截图链缺滚动穿透（幽灵未补齐）"
    assert "fullPage" in text, "截图模式变了（守卫需同步）"
    # 顺序：滚动穿透必须在 screenshot 之前
    i_scroll = text.index("scrollTo")
    i_shot = text.index("fullPage: true")
    assert i_scroll < i_shot, "滚动穿透在截图之后（无效）"


# ---------------- L141：required check 的 workflow 不得加 paths 过滤 ----------------

def test_required_check_workflows_have_no_paths_filter():
    """flow-collab L141：给 workflow 加 paths 过滤会缩小验证面 ⇒ required check 可能永不产生。

    判据：承载 required check 的 workflow（ci / security）不得有 `paths:` 键；
    其余 workflow 允许（fuzz / pages / perf 非 required）。
    """
    required_workflows = ["ci.yml", "security.yml"]
    bad = []
    for name in required_workflows:
        p = ROOT / ".github" / "workflows" / name
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if re.search(r"^\s{0,8}paths:", text, re.M):
            bad.append(name)
    assert not bad, "required check 所在 workflow 加了 paths 过滤（PR 可能永久卡）：%s" % bad


# ---------------- L45：门禁的外部运行时依赖必须在 CI 装 ----------------

def test_gate_external_runtime_deps_installed_in_ci():
    """flow-collab L45：门禁脚本硬依赖的外部包（如 playwright）必须在 CI 装好。

    病根：本地有依赖 ⇒ 本地全绿；CI 无依赖 ⇒ require 抛 MODULE_NOT_FOUND ⇒ 门禁建置即红
    （W757 实证：`check_chart_values.js` 硬依赖 playwright，而 CI job 未装）。
    """
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8", errors="replace")
    needed = set()
    for p in SCRIPTS_DIR.glob("*.js"):
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"require\(['\"]([^'\"./][\w@/\-]*)['\"]\)", text):
            needed.add(m.group(1).split("/")[0])
    # 只校验第三方包（排除 node 内置）
    builtin = {"fs", "path", "url", "child_process", "http", "https", "os", "crypto",
               "util", "events", "stream", "zlib", "assert", "readline", "vm", "tty",
               "net", "dns", "cluster", "module", "process", "buffer", "v8",
               "async_hooks", "perf_hooks", "worker_threads", "string_decoder",
               "querystring", "punycode", "constants", "timers"}
    third = sorted(needed - builtin)
    missing = [pkg for pkg in third if not re.search(re.escape(pkg), ci)]
    assert not missing, "门禁脚本依赖但 CI 未安装：%s" % missing


# ---------------- L261：就绪链一次跑完一次 push ----------------

def test_push_gate_covers_unpushed_commits():
    """flow-collab L261：就绪链须一次跑完并一次 push；全量门禁只当验收器。

    机器形态：push-gate 的改动集必须覆盖**已提交未推送**的范围（`@{u}...HEAD`），
    否则「先提交再跑判据」会漏掉新文件（与 E-323 同源）。
    """
    p = SCRIPTS_DIR / "pre_push_gate.py"
    text = p.read_text(encoding="utf-8", errors="replace")
    assert re.search(r"@\{u\}|未推送|unpushed", text), \
        "push-gate 未覆盖「已提交未推送」范围（E-323 同源缺口）"
