"""W1434 第 43 槽 CI 红根修的结构判据：label-contrast 禁止「每条文本重扫全 SVG」。

背景：`site/static/js/label-contrast.js` 原实现对每条 `<text>` 重新
`svg.querySelectorAll` 全部图形并逐条 `getComputedStyle + getBBox + getCTM`，
character-appearance.html 单次 apply ≈ 11.6 万次强制布局读，慢核 CI 上把
`DOMContentLoaded` 拖过 20s ⇒ 第 43 门禁整槽 probe_error（实证见 CHANGELOG W1434）。

本判据不测墙钟时间（机器相关·会抖），只钉**结构因**：
① 图形扫描全文件只允许出现在 `shapeDescriptors` 一处；
② `coveringShapeFrom` 是纯数学判定，不得出现任何布局读；
③ `apply` 必须按 `<svg>` 缓存描述符；
④ 导出面 13 键不得破坏。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JS = ROOT / "site" / "static" / "js" / "label-contrast.js"
SRC = JS.read_text(encoding="utf-8")

SHAPE_SCAN = 'querySelectorAll("rect,circle,ellipse,polygon,path")'
LAYOUT_READS = ("querySelectorAll", "getComputedStyle", "getBBox", "getCTM", "closest(")


def _fn_body(name: str) -> str:
    """截取 `function <name>(...) {` 到其配对闭括号之间的实现体（够判结构·不做 AST）。"""
    start = SRC.index("function %s(" % name)
    i = SRC.index("{", start)
    depth = 0
    for j in range(i, len(SRC)):
        if SRC[j] == "{":
            depth += 1
        elif SRC[j] == "}":
            depth -= 1
            if depth == 0:
                return SRC[i + 1:j]
    raise AssertionError("函数 %s 花括号不配对" % name)


def test_shape_scan_appears_exactly_once():
    """图形扫描只允许在 shapeDescriptors 一处（重扫即本批根因复发）。"""
    assert SRC.count(SHAPE_SCAN) == 1, "图形扫描出现 %d 处，应仅 shapeDescriptors 一处" % SRC.count(SHAPE_SCAN)
    assert SHAPE_SCAN in _fn_body("shapeDescriptors")


def test_covering_shape_from_is_pure_math():
    """描述符判定不得含任何布局读——这正是 11.6 万次强制布局的来源。"""
    body = _fn_body("coveringShapeFrom")
    hits = [k for k in LAYOUT_READS if k in body]
    assert hits == [], "coveringShapeFrom 出现布局读：%s" % hits


def test_fix_text_accepts_cached_descriptors():
    body = _fn_body("fixText")
    assert "coveringShapeFrom(" in body
    assert "descs || shapeDescriptors(svg)" in body, "fixText 必须支持复用传入的描述符"


def test_apply_caches_descriptors_per_svg():
    body = _fn_body("apply")
    assert "new Map()" in body, "apply 必须按 <svg> 缓存（Map）"
    assert "cache.get(svg)" in body and "cache.set(svg" in body


def test_public_api_keys_unchanged():
    """导出面 13 键逐字锁定（W1434 声称 public API 不变）。"""
    expected = {
        "apply", "auto", "fixText", "contrast", "luminance", "parseColor",
        "normBox", "over", "nearestCssBg", "coveringShape",
        "TARGET_CR", "PREFERRED_CR", "HALO_MIN_SEPARATION",
    }
    block = SRC[SRC.rindex("return {"):]
    keys = set(re.findall(r"^\s{8}(\w+):", block, re.M))
    assert keys == expected, "导出面漂移：多 %s / 少 %s" % (sorted(keys - expected), sorted(expected - keys))
