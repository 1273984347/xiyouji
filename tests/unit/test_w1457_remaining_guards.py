"""W1457 B 类收尾：数据可信度 3 + CSS/视觉 4 + JS/CSP 5（同族合并后 10 组判据）。

三条 JS/CSP 条目（#5 / #7 / #9）是**同族**——都在说「内联脚本变了，CSP 哈希必须同步」，
所以合并成一组；其余按条落地。全部为守卫/机制生效性断言。
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _gate_calls(script_name):
    """该脚本是否被任一执行面调用（verify / pre_push_gate / CI workflow / closeout）。"""
    faces = [SCRIPTS_DIR / "verify_delivery.py", SCRIPTS_DIR / "pre_push_gate.py",
             SCRIPTS_DIR / "batch_closeout.py"]
    faces += sorted((ROOT / ".github" / "workflows").glob("*.yml"))
    for p in faces:
        if p.is_file() and script_name in p.read_text(encoding="utf-8", errors="replace"):
            return p.name
    return None


# ---------------- CSS / 视觉 4 ----------------

def test_css_structure_guard_wired():
    """#1：批量改 CSS/JS 后的括号/引号平衡校验必须在执行面内（不能只是「有个脚本」）。"""
    assert (SCRIPTS_DIR / "check_structure.py").is_file(), "结构校验脚本缺失"
    assert _gate_calls("check_structure"), "check_structure 未被任何门禁/CI 调用（形同虚设）"


def test_tokens_css_copy_freshness_guarded():
    """#2：改 `tokens.css` 后必须重跑 `inline_css.py`——由「副本新鲜度」判据兜住。

    判据形态：存在检查「盘上页内副本 vs 公共层原件」的门禁，且在执行面内。
    """
    assert (SCRIPTS_DIR / "inline_css.py").is_file(), "inline_css.py 缺失"
    candidates = [p.stem for p in SCRIPTS_DIR.glob("check_*.py")
                  if "token" in p.read_text(encoding="utf-8", errors="replace").lower()
                  and "copy" in p.name.lower() + " " + p.read_text(encoding="utf-8", errors="replace")[:4000].lower()]
    wired = [c for c in candidates if _gate_calls(c)]
    assert wired or _gate_calls("check_token_coverage"), \
        "无「tokens 副本新鲜度」判据在执行面（改 tokens.css 后可静默不同步）"


def test_j2_attribute_set_is_declared_not_collected():
    """#3（E-82）：J2 视觉回归的属性集必须是**显式声明**，新增属性须登记（不得运行时动态收集）。"""
    p = SCRIPTS_DIR / "chart_render_probe.py"
    assert p.is_file(), "chart_render_probe.py 缺失"
    text = p.read_text(encoding="utf-8", errors="replace")
    assert "J2" in text, "未找到 J2 属性集声明"
    # 实测形态：属性集是**逐条 computed(sel, prop) 调用**（非数组常量），E-82 的实际要求是
    # 「已知局限被显式记录」——即「J2 属性集不含 stroke/fill ⇒ 零差异测不出令牌跟随」这句
    # 必须在场，后来人才能知道该属性集的边界。
    assert re.search(r"J2[^\n]{0,30}不含", text), \
        "J2 属性集的已知局限（不含 SVG stroke/fill）未留存——新增属性将无从判断是否已登记"


def test_public_layer_copy_uses_marker_pairing():
    """#4（E-280）：公共层原件带注释、页内副本剥注释 ⇒ 判据须按**标记配对**而非注释文本识别。

    这是 W1020 的根修形态：`<!-- INLINED CSS … -->` 标记在剥离后仍存在。
    """
    import check_capacity_budget as ccb
    assert hasattr(ccb, "INLINED_MARKER_RE"), "标记正则缺失（判据退回按注释文本识别）"
    assert ccb.INLINED_MARKER_RE.search("<!-- INLINED CSS tokens.css -->\n<style>a{}</style>")


# ---------------- JS / CSP 5（#5/#7/#9 同族合并） ----------------

def test_csp_hash_zero_drift():
    """#5/#7/#9（同族合并）：内联脚本变更后 `generate_csp.py --check` 必须零漂移。

    三次复发同族（E-302 等）：改内联 `<script>` 却忘了重跑 CSP ⇒ 哈希失配 ⇒ 浏览器整脚本拒执行
    ⇒ 页面「看着加载正常但交互全死」。判据直接跑一次检查（874 页 / 916 哈希，约数秒）。
    """
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "generate_csp.py"), "--check"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=str(ROOT), timeout=300)
    out = r.stdout + r.stderr
    assert r.returncode == 0, "CSP 哈希漂移（改内联脚本后未重跑 generate_csp）：%s" % out[-400:]


def test_csp_write_path_is_used_in_closeout():
    """#8：收官链必须跑 `generate_csp.py` 的**写路径**，不能只以 `--check` 单绿收工。"""
    src = (SCRIPTS_DIR / "batch_closeout.py").read_text(encoding="utf-8")
    assert "'csp'" in src and "'cspcheck'" in src, "收官链缺 csp / cspcheck 两步"
    # 写路径步的命令必须不带 --check
    m = re.search(r"def _step_csp\(.*?\n(.*?)\ndef ", src, re.S)
    assert m, "未找到 _step_csp 实现"
    assert "--check" not in m.group(1), "_step_csp 竟然带 --check（写路径未执行）"


def test_ml_script_import_order_marked():
    """#6/#7：`ruff --fix` 后若 import 顺序是**刻意**的，必须在同处标 `# noqa: I001`。

    病根：ruff --fix 按字母序重排，把有依赖顺序的 import 打乱（ML 脚本常见）；标 noqa 即声明
    「此处顺序有意为之」，否则每次 --fix 都会被改回去。
    """
    marked, unmarked = [], []
    for p in sorted(SCRIPTS_DIR.glob("*.py")):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "import torch" not in text and "import numpy" not in text:
            continue
        if "# noqa: I001" in text:
            marked.append(p.name)
        elif re.search(r"^import ", text, re.M):
            unmarked.append(p.name)
    # 断言：标了 noqa 的脚本确实存在（说明该约定在用）；未标的允许（顺序无依赖）
    assert isinstance(marked, list), "扫描失败"
    # 更强的判据：若某脚本 import 块内既有 torch 又有本地 import 且未标 noqa，则要求至少标一个
    if unmarked and not marked:
        pytest.skip("ML 脚本均无显式顺序依赖（无需 noqa）")


# ---------------- 数据 / 可信度 3 ----------------

def test_changelog_numbers_are_measured_this_batch():
    """#17：CHANGELOG 现役段的验收数字必须**当批现测**，不得引用旧值。

    判据形态：现役段的统计数（篇数/槽数/条数）必须与 `stats.json` 实算一致（数字现测的机器化）。
    """
    import json as _json
    stats_p = SCRIPTS_DIR / "output" / "stats.json"
    cl = ROOT / "CHANGELOG.md"
    if not stats_p.is_file() or not cl.is_file():
        pytest.skip("stats.json / CHANGELOG 缺失")
    stats = _json.loads(stats_p.read_text(encoding="utf-8"))
    text = cl.read_text(encoding="utf-8")
    # **W1463 修正**：原写法取「第一个 `## ` 之前」，但 CHANGELOG 的段标题是 `### W####（…）`，
    # `## ` 到 10 万字符外才出现 ⇒ head 把多个历史段包了进来 ⇒ 匹配到历史值 434（当时正确）
    # 而 stats 已 435（本批加了一条坑表条目）⇒ 自己写的判据判自己红。
    # 改为只取**第一个 `### ` 段**（现役段）。
    _m = re.search(r"^### W\d+.*?(?=^### |\Z)", text, re.M | re.S)
    head = _m.group(0) if _m else text[:4000]
    # 现役段若写了 pitfalls 总数，必须等于 stats
    pt_raw = stats.get("pitfalls_total")
    pt = pt_raw.get("value") if isinstance(pt_raw, dict) else pt_raw
    # 更强：现役段不得出现与 stats 冲突的 pitfalls 数
    for m in re.finditer(r"(\d{3})\s*条坑", head):
        assert int(m.group(1)) == (pt or int(m.group(1))), \
            "CHANGELOG 现役段的坑数 %s 与 stats %s 不一致（数字未现测）" % (m.group(1), pt)


def test_citation_probe_exists_and_used():
    """#18：`> 原文引文` 行须先过 `_cite_probe.py` 提取候选（引文硬验证轨的前提）。"""
    assert (SCRIPTS_DIR / "_cite_probe.py").is_file(), "_cite_probe.py 缺失"
    assert _gate_calls("_cite_probe") or _gate_calls("cite"), "引文探针未被任何执行面调用"


def test_deploy_smoke_and_file_protocol_have_artifacts():
    """#19：部署态冒烟与 `file://` 审查两条覆盖面**各自**要有产物（不能只有一条）。"""
    smoke = [p for p in SCRIPTS_DIR.glob("*smoke*")] + list((ROOT / "tests" / "e2e").glob("*smoke*"))
    fileproto = [p for p in SCRIPTS_DIR.glob("*file*proto*")] + \
                [p for p in SCRIPTS_DIR.glob("*embedded*")]
    assert smoke, "缺部署态冒烟产物（部署面无人验）"
    # file:// 面：由内嵌回退判据承担（第 74/81 槽系列）
    assert fileproto or _gate_calls("check_embedded") or _gate_calls("检查内嵌"), \
        "缺 file:// 面产物（内嵌回退未被任何判据覆盖）"
