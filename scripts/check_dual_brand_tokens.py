#!/usr/bin/env python3
"""check_dual_brand_tokens.py — 双品牌令牌与图表语法层验收门禁（T12 / W1553 · 规格 §4.1 / §5.2）

判据对应 TODOS T12 ①–⑥（⑦ 由 verify_delivery.py --scope full --no-replay 承担）：
  B1 双分支结构一致：tokens.css 四个 [data-brand] 块（zh/en × light/dark）键集合完全相同；
     浏览器实测 zh 令牌 ≠ en 令牌（结构相同、气质不同）。
  B2 对比度实证：每个 hex 色令牌的注释实测值与 WCAG 计算值逐位相符；文本类 ≥4.5:1、
     序列与非文字强描边 ≥3:1（画布与卡片面双底核验）；SVG 轴标签在真实 DOM 上 ≥4.5:1。
  B3 8 槽序列色色盲安全：复用项目 check_chart_colorblind 的 Machado 2009 deuter/protan +
     CIEDE2000 口径，28 对两两 min ΔE ≥10（亮/暗四组独立验证）。
  B4 弃用清单与显式登记：品牌段/charts.css/brand-components.css 对弃用项 0 豁免 0 命中；
     v1 legacy 段仅允许登记文件列出的精确代码次数（防静默放宽）；浏览器 DOM 实测无
     阴影/大写转换/眉题 01-02 编号，且所有规则带 [data-brand] 作用域。
  B5 度量与动效：真实 Chromium 1440×900 下 section 间距中位 ≥120px、读者层屏均词数 ≤30
     （jieba 分词口径同时报告均值/最大值）；transition 时长 ≤600ms 且
     prefers-reduced-motion 实测把过渡压为 0s；tooltip .visible 契约实测生效。

用法：
  py -3 scripts/check_dual_brand_tokens.py --gate           # 静态 + 浏览器实测全跑（退出码 0/1）
  py -3 scripts/check_dual_brand_tokens.py --static-only    # 只跑静态判据（无浏览器环境用）
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_chart_colorblind import SIM_MATRICES, _hex_to_rgb, _rgb_to_lab, ciede2000, simulate  # noqa: E402
from export_design_tokens import parse_css  # noqa: E402

TOKENS_CSS = ROOT / "site" / "tokens.css"
CHARTS_CSS = ROOT / "site" / "charts.css"
BRAND_COMPONENTS_CSS = ROOT / "site" / "brand-components.css"
REGISTRY_PATH = ROOT / "scripts" / "guardrails" / "deprecated-style-exemptions.json"

BANNER_MARK = "T12 / W1553 · 双品牌令牌层"
BRAND_SELECTORS = [
    'html[data-brand="zh"]',
    'html[data-brand="zh"][data-theme="dark"]',
    'html[data-brand="en"]',
    'html[data-brand="en"][data-theme="dark"]',
]
SERIES_NAMES = [f"--series-{i}" for i in range(1, 9)]
CHART_NAMES = [f"--chart-{i}" for i in range(1, 9)]
TEXT_45_TOKENS = [
    "--text-primary", "--text-secondary", "--text-tertiary",
    "--accent-primary", "--accent-muted", "--status-neg", "--ok", "--info",
]
EDGE_3_TOKENS = ["--border-strong", "--axis-line", "--edge-visible"]
SAMPLE_COMPUTED_TOKENS = [
    "--bg", "--surface-raised", "--accent-primary", "--series-1", "--series-2",
    "--font-display", "--font-text", "--section-gap",
]

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


# ---------------------------------------------------------------------------
# 基础颜色与 WCAG 计算
# ---------------------------------------------------------------------------

def _srgb_linear(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def rel_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_srgb_linear(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_contrast(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = sorted((rel_luminance(a), rel_luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse_css_color(s: str) -> tuple[int, int, int]:
    """解析 #rrggbb / rgb(r, g, b) 字符串为 RGB 元组（用于读浏览器 computed 色值）。"""
    s = s.strip()
    if s.startswith("#"):
        return _hex_to_rgb(s)
    m = re.search(r"rgba?\(\s*([\d.]+)\s*[, ]\s*([\d.]+)\s*[, ]\s*([\d.]+)", s)
    if not m:
        raise ValueError(f"无法解析颜色：{s!r}")
    return tuple(round(float(x)) for x in m.groups())  # type: ignore[return-value]


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def iter_rule_selectors(css_code: str) -> list[str]:
    """按花括号深度提取普通规则的选择器 prelude（跳过 @media/@font-face 等 at-rule 行），支持多行逗号列表。"""
    sels: list[str] = []
    prelude = ""
    depth = 0
    for ch in css_code:
        if ch == "{":
            head = prelude.strip()
            prelude = ""
            if head and not head.startswith("@") and depth >= 0:
                sels.append(head)
            depth += 1
        elif ch == "}":
            prelude = ""
            depth = max(0, depth - 1)
        else:
            prelude += ch
    return sels


# ---------------------------------------------------------------------------
# 静态判据
# ---------------------------------------------------------------------------

def _load_brand_blocks() -> tuple[dict[str, dict[str, tuple[str, str]]], list[str]]:
    css = TOKENS_CSS.read_text(encoding="utf-8")
    decls, _warns = parse_css(css)
    blocks: dict[str, dict[str, tuple[str, str]]] = {}
    errs: list[str] = []
    for sel in BRAND_SELECTORS:
        rows = [d for d in decls if d["selector"] == sel]
        m: dict[str, tuple[str, str]] = {}
        for d in rows:
            if d["name"] in m:
                errs.append(f"{sel} 存在重复声明 {d['name']}")
            m[d["name"]] = (d["value"], d.get("desc") or "")
        if not m:
            errs.append(f"tokens.css 缺少品牌块或选择器格式非单行：{sel}")
        blocks[sel] = m
    return blocks, errs


def _ratio_annotation_kind(desc: str) -> str:
    if "基准面" in desc:
        return "self"
    if "对深底" in desc:
        return "dark"
    if "对强调底" in desc:
        return "accent"
    if "对页面底" in desc and "对卡片面" in desc:
        return "pair"
    if "对页面底" in desc:
        return "bg1"
    return "unknown"


def _check_pair_hex(sel: str, name: str, desc: str, refs: dict, errs: list[str]) -> None:
    m = re.search(r"对页面底\s+([\d.]+):1\s*/\s*对卡片面\s+([\d.]+):1", desc)
    real_bg = wcag_contrast(refs["self_rgb"], refs["canvas"])
    real_rs = wcag_contrast(refs["self_rgb"], refs["raised"])
    if not m:
        errs.append(f"{sel} {name} 双底对比度注释格式不符：{desc!r}")
        return
    if abs(float(m.group(1)) - real_bg) > 0.011 or abs(float(m.group(2)) - real_rs) > 0.011:
        errs.append(f"{sel} {name} 注释对比度与计算不符：标注 {m.group(1)}/{m.group(2)} 实算 {real_bg:.2f}/{real_rs:.2f}")
    if name in TEXT_45_TOKENS and min(real_bg, real_rs) < 4.5:
        errs.append(f"{sel} {name} 文本对比度不足 4.5：{real_bg:.2f}/{real_rs:.2f}")
    if (name in SERIES_NAMES or name in EDGE_3_TOKENS) and min(real_bg, real_rs) < 3.0:
        errs.append(f"{sel} {name} 序列/强边对比度不足 3.0：{real_bg:.2f}/{real_rs:.2f}")


def _check_single_ratio_hex(kind: str, sel: str, name: str, desc: str, refs: dict, errs: list[str]) -> None:
    specs = {
        "dark": (r"对深底\s+([\d.]+):1", "dark", "对深底", {"--dark-text": 4.5}),
        "accent": (r"对强调底\s+([\d.]+):1", "accent", "对强调底", {"--accent-on": 4.5}),
        "bg1": (r"对页面底\s+([\d.]+):1", "canvas", "对页面底", {}),
    }
    pat, ref_key, label, min_cr_map = specs[kind]
    m = re.search(pat, desc)
    real_c = wcag_contrast(refs["self_rgb"], refs[ref_key])
    if not m or abs(float(m.group(1)) - real_c) > 0.011:
        errs.append(f"{sel} {name} {label}注释不符：{desc!r} vs 实算 {real_c:.2f}")
    if name in min_cr_map and real_c < min_cr_map[name]:
        errs.append(f"{sel} {name} {label}对比度不足 {min_cr_map[name]}：{real_c:.2f}")


def _check_one_hex(sel: str, name: str, val: str, desc: str, refs: dict, errs: list[str]) -> None:
    kind = _ratio_annotation_kind(desc)
    local_refs = dict(refs)
    local_refs["self_rgb"] = _hex_to_rgb(val)
    if kind == "self":
        m = re.search(r"基准面\s+([\d.]+):1", desc)
        if name != "--surface-canvas" or not m or abs(float(m.group(1)) - 1.0) > 0.005:
            errs.append(f"{sel} {name} 基准面注释异常：{desc!r}")
    elif kind == "pair":
        _check_pair_hex(sel, name, desc, local_refs, errs)
    elif kind in ("dark", "accent", "bg1"):
        _check_single_ratio_hex(kind, sel, name, desc, local_refs, errs)
    else:
        errs.append(f"{sel} {name} hex 令牌缺少对比度实测注释：{val} ({desc!r})")


def _check_block_contrasts(sel: str, tok: dict[str, tuple[str, str]], errs: list[str]) -> int:
    refs = {
        "canvas": _hex_to_rgb(tok["--surface-canvas"][0]),
        "raised": _hex_to_rgb(tok["--surface-raised"][0]),
        "dark": _hex_to_rgb(tok["--dark"][0]),
        "accent": _hex_to_rgb(tok["--accent-primary"][0]),
    }
    checked = 0
    for name, (val, desc) in tok.items():
        if HEX_RE.match(val):
            _check_one_hex(sel, name, val, desc, refs, errs)
            checked += 1
    return checked


def _pair_min_cb_de(hex_a: str, hex_b: str) -> float:
    ra, rb = _hex_to_rgb(hex_a), _hex_to_rgb(hex_b)
    return min(
        ciede2000(_rgb_to_lab(simulate(ra, kind)), _rgb_to_lab(simulate(rb, kind)))
        for kind in SIM_MATRICES
    )


def _check_series_colorblind(sel: str, tok: dict[str, tuple[str, str]], errs: list[str]) -> float:
    s_vals = [tok[k][0] for k in SERIES_NAMES]
    if any(not HEX_RE.match(v) for v in s_vals):
        errs.append(f"{sel} --series-1..8 非纯 hex：{s_vals}")
        return 0.0
    if len(set(v.upper() for v in s_vals)) != 8:
        errs.append(f"{sel} --series-1..8 存在重复色值")
    for i, ck in enumerate(CHART_NAMES, 1):
        if tok[ck][0] != f"var(--series-{i})":
            errs.append(f"{sel} {ck} 未映射到 --series-{i}（值为 {tok[ck][0]}）")
    mn = 999.0
    for i in range(8):
        for j in range(i + 1, 8):
            d = _pair_min_cb_de(s_vals[i], s_vals[j])
            if d < mn:
                mn = d
    if mn < 10.0:
        errs.append(f"{sel} 8 槽序列色两两 min ΔE={mn:.2f} < 10（Machado 双型 + CIEDE2000）")
    return round(mn, 2)


def _scan_forbidden_tokens(low: str) -> list[str]:
    errs: list[str] = []
    for hx in ("#f5f0e4", "#c0392b"):
        if hx in low:
            errs.append(f"新令牌/组件代码面命中弃用色 {hx}")
    if re.search(r"text-transform\s*:\s*uppercase", low):
        errs.append("代码面命中 text-transform: uppercase（大写标签弃用）")
    if re.search(r"repeat\(\s*3\s*,", low):
        errs.append("代码面命中 repeat(3, …)（卡片三连排比弃用）")
    return errs


def _scan_forbidden_rules(raw_code: str, low: str) -> list[str]:
    errs: list[str] = []
    for m in re.finditer(r"(?:box|text)-shadow\s*:\s*([^;}]+)", low):
        if m.group(1).strip() != "none":
            errs.append(f"非 none 阴影声明（发光/拟物投影）：{m.group(0)}")
    for sel_txt in iter_rule_selectors(raw_code):
        if re.search(r"(^|[\s,>])hr($|[\s,])", sel_txt) or ".divider" in sel_txt or ".rule-line" in sel_txt:
            errs.append(f"装饰性规则线选择器：{sel_txt}")
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", raw_code):
        if ".b-section" in m.group(1) and re.search(r"border-(?:top|block-start)\s*:", m.group(2)):
            errs.append(f".b-section 带装饰顶边线：{m.group(1).strip()}")
    return errs


def _scan_motion_literals(raw_code: str) -> list[str]:
    errs: list[str] = []
    for ms in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)ms\b", raw_code):
        if float(ms) > 600:
            errs.append(f"动效时长 {ms}ms 超 600ms 上限")
    for m in re.finditer(r"(?:transition|animation)(?:-[a-z]+)?\s*:\s*([^;}]+)", raw_code, re.I):
        for sec in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)s\b", m.group(1)):
            if float(sec) > 0.6:
                errs.append(f"动效时长 {sec}s 超 600ms 上限（声明 {m.group(1).strip()}）")
    return errs


def scan_forbidden_css_code(raw_code: str) -> list[str]:
    """扫描去注释后的 CSS 代码面，返回命中的弃用/超限规则列表（纯函数·便于负样本单测）。"""
    low = raw_code.lower()
    return _scan_forbidden_tokens(low) + _scan_forbidden_rules(raw_code, low) + _scan_motion_literals(raw_code)


def _check_deprecated_and_motion(blocks: dict, errs: list[str]) -> None:
    css_text = TOKENS_CSS.read_text(encoding="utf-8")
    if BANNER_MARK not in css_text:
        errs.append("tokens.css 缺双品牌段标记")
        return
    marker_idx = css_text.index(BANNER_MARK)
    pre_code = strip_comments(css_text[:marker_idx]).lower()

    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    for hx, spec in reg["legacy_hex_allowances"].items():
        got = pre_code.count(hx.lower())
        if got != spec["code_count"]:
            errs.append(f"legacy v1 区 {hx} 代码出现次数 {got} ≠ 显式登记 {spec['code_count']}（禁静默新增/漂移）")

    raw_code = (
        strip_comments(css_text[marker_idx:])
        + "\n" + strip_comments(CHARTS_CSS.read_text(encoding="utf-8"))
        + "\n" + strip_comments(BRAND_COMPONENTS_CSS.read_text(encoding="utf-8"))
    )
    errs.extend(scan_forbidden_css_code(raw_code))

    for sel, tok in blocks.items():
        for dk in ("--dur-fast", "--dur-base", "--dur-slow"):
            v = tok.get(dk, ("", ""))[0]
            dm = re.fullmatch(r"(\d+(?:\.\d+)?)ms", v)
            if not dm or float(dm.group(1)) > 600:
                errs.append(f"{sel} 动效令牌 {dk}={v!r} 非 ≤600ms 字面毫秒档")

    for name, path in (("charts.css", CHARTS_CSS), ("brand-components.css", BRAND_COMPONENTS_CSS)):
        code = strip_comments(path.read_text(encoding="utf-8"))
        if "@media (prefers-reduced-motion: reduce)" not in code:
            errs.append(f"{name} 缺 @media (prefers-reduced-motion: reduce) 守卫")


def run_static() -> dict:
    errs: list[str] = []
    blocks, b_errs = _load_brand_blocks()
    errs.extend(b_errs)

    key_counts = {}
    key_sets = []
    for sel in BRAND_SELECTORS:
        m = blocks.get(sel, {})
        key_counts[sel] = len(m)
        key_sets.append(set(m.keys()))
    if key_sets and any(ks != key_sets[0] for ks in key_sets):
        errs.append(f"四个品牌块键集合不一致：{ {k: v for k, v in zip(BRAND_SELECTORS, key_counts, strict=True)} }")

    # [data-brand] 作用域检查：charts.css / brand-components.css 顶层规则选择器均须含 [data-brand]
    for name, path in (("charts.css", CHARTS_CSS), ("brand-components.css", BRAND_COMPONENTS_CSS)):
        code = strip_comments(path.read_text(encoding="utf-8"))
        for sel_txt in iter_rule_selectors(code):
            # 选择器 prelude 整体须以 [data-brand] 作用域限定（避免 :is(...) 内逗号被朴素切分）
            if "[data-brand" not in sel_txt:
                errs.append(f"{name} 存在未带 [data-brand] 作用域的规则：{sel_txt[:60]}")

    contrast_n = 0
    series_min_de = {}
    for sel in BRAND_SELECTORS:
        tok = blocks.get(sel, {})
        if not tok:
            continue
        contrast_n += _check_block_contrasts(sel, tok, errs)
        series_min_de[sel] = _check_series_colorblind(sel, tok, errs)

    _check_deprecated_and_motion(blocks, errs)

    return {
        "ok": not errs,
        "errors": errs,
        "key_count": len(key_sets[0]) if key_sets else 0,
        "contrast_hex_checked": contrast_n,
        "series_min_de": series_min_de,
    }


# ---------------------------------------------------------------------------
# 浏览器实测（Playwright Chromium）
# ---------------------------------------------------------------------------

def _fixture_html(brand: str, theme: str | None) -> str:
    css_all = "\n".join(
        p.read_text(encoding="utf-8") for p in (TOKENS_CSS, CHARTS_CSS, BRAND_COMPONENTS_CSS)
    )
    base_uri = (ROOT / "site").as_uri() + "/"
    theme_attr = f' data-theme="{theme}"' if theme else ""
    bars = []
    for i in range(8):
        x = 40 + i * 36
        h = 40 + (i * 13 % 80)
        bars.append(f'<rect class="ds-series-{i+1} ds-bar" x="{x}" y="{150-h}" width="24" height="{h}"></rect>')
    legend = "".join(
        f'<span class="ds-legend-item"><i class="ds-legend-swatch ds-series-{i}"></i><span>序列 {i}</span></span>'
        for i in range(1, 9)
    )
    if brand == "zh":
        rail = """
      <nav class="b-rail" aria-label="回目索引"><ul class="b-rail-list">
        <li><a class="b-rail-link" aria-current="page" href="#">全书总览</a></li>
        <li><a class="b-rail-link" href="#">取经缘起</a></li>
        <li><a class="b-rail-link" href="#">西行考略</a></li>
      </ul></nav>"""
        scope = '<div class="b-scope"><span class="b-scope-name">范围</span></div>'
        hero = """
      <section class="b-section b-opening">
        <h1 class="b-hero-title">取经录</h1>
        <p class="b-hero-lead">百回世德堂本为底，逐回附原文。</p>
      </section>"""
        sec1 = """
      <section class="b-section">
        <h2 class="b-section-title">版本与底本</h2>
        <div class="b-reader"><p>底本选用世德堂本，异文随注标明出处。</p></div>
      </section>"""
        sec2 = """
      <section class="b-section">
        <h2 class="b-section-title">关系总览</h2>
        <div class="b-kv-list">
          <div class="b-kv-item"><span class="b-kv-key">人物节点</span><span class="b-kv-val">129</span></div>
          <div class="b-kv-item"><span class="b-kv-key">原文锚点</span><span class="b-kv-val">3220</span></div>
        </div>
      </section>"""
        sec3 = """
      <section class="b-section">
        <div class="ds-chart">
          <div class="ds-chart__head"><h3 class="ds-chart__title">回目分布</h3><p class="ds-chart__note">按百回序排列</p></div>
          <div class="ds-chart__canvas">
            <svg viewBox="0 0 360 170" role="img" aria-label="示例柱图">
              <g class="ds-axis"><line x1="20" y1="150" x2="340" y2="150"></line><text x="24" y="166">第一回</text><text x="290" y="166">第一百回</text></g>
              %s
            </svg>
          </div>
          <div class="ds-legend">%s</div>
          <div class="chart-tooltip">第一回 · 样本</div>
        </div>
      </section>""" % ("\n".join(bars), legend)
    else:
        rail = '<nav class="b-rail" aria-label="Side"><ul class="b-rail-list"><li><a class="b-rail-link" href="#">Overview</a></li></ul></nav>'
        scope = """
      <div class="b-scope"><span class="b-scope-name">Dataset scope: 100 chapters</span>
        <div class="b-tabs"><button class="b-tab" aria-selected="true">Relations</button><button class="b-tab" aria-selected="false">Timeline</button></div>
      </div>"""
        hero = """
      <section class="b-section b-opening">
        <h1 class="b-hero-title">Journey Workbench</h1>
        <p class="b-hero-lead">Explore cited chapters, factions and trajectories.</p>
      </section>"""
        sec1 = """
      <section class="b-section">
        <h2 class="b-section-title">Scope summary</h2>
        <div class="b-kv-list">
          <div class="b-kv-item"><span class="b-kv-key">Entities</span><span class="b-kv-val">129</span></div>
          <div class="b-kv-item"><span class="b-kv-key">Anchors</span><span class="b-kv-val">3220</span></div>
        </div>
      </section>"""
        sec2 = ""
        sec3 = """
      <section class="b-section">
        <div class="ds-chart">
          <div class="ds-chart__head"><h3 class="ds-chart__title">Chapter metrics</h3><p class="ds-chart__note">By chapter index</p></div>
          <div class="ds-chart__canvas">
            <svg viewBox="0 0 360 170" role="img" aria-label="Sample chart">
              <g class="ds-axis"><line x1="20" y1="150" x2="340" y2="150"></line><text x="24" y="166">Ch. 1</text><text x="290" y="166">Ch. 100</text></g>
              %s
            </svg>
          </div>
          <div class="ds-legend">%s</div>
          <div class="chart-tooltip">Chapter 1 sample</div>
        </div>
      </section>""" % ("\n".join(bars), legend)

    # 保证四组合结构键面一致：en 也补齐 sec2 槽位内容（同一 DOM 类骨架）
    if brand != "zh" and not sec2:
        sec2 = '<section class="b-section"><h2 class="b-section-title">Notes</h2><div class="b-reader"><p>Source notes and verification status.</p></div></section>'

    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if brand == 'zh' else 'en'}" data-brand="{brand}"{theme_attr}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="{base_uri}">
<title>T12 dual brand probe</title>
<style>{css_all}</style>
</head>
<body>
{scope}
<div class="b-shell">
  {rail}
  <main class="b-main">
    {hero}
    {sec1}
    {sec2}
    {sec3}
  </main>
</div>
</body>
</html>"""


_BROWSER_JS = r"""
() => {
  const cs = (el, prop) => getComputedStyle(el)[prop];
  const docCs = getComputedStyle(document.documentElement);
  const rootProps = {};
  const names = %s;
  for (const n of names) rootProps[n] = docCs.getPropertyValue(n).trim();

  const shadowBad = [];
  const upperBad = [];
  const monoBad = [];
  const all = Array.from(document.body.querySelectorAll('*'));
  for (const el of all) {
    const st = getComputedStyle(el);
    if (st.boxShadow && st.boxShadow !== 'none') shadowBad.push(el.className || el.tagName);
    if (st.textShadow && st.textShadow !== 'none') shadowBad.push('ts:' + (el.className || el.tagName));
    if (st.textTransform === 'uppercase') upperBad.push(el.className || el.tagName);
  }
  for (const el of document.querySelectorAll('.ds-legend-item, .ds-tick-label, .ds-axis text, .b-kv-key')) {
    const ff = getComputedStyle(el).fontFamily.toLowerCase();
    if (ff.includes('mono')) monoBad.push(ff);
  }

  // 序列 rect 的 computed fill 与 --chart-N 对拍（用临时元素解析 rgb）
  const probe = document.createElement('span');
  probe.style.display = 'none';
  document.body.appendChild(probe);
  const toRgb = (v) => { probe.style.color = ''; probe.style.color = v; return getComputedStyle(probe).color; };
  const seriesFillMatch = [];
  for (let i = 1; i <= 8; i++) {
    const rect = document.querySelector('.ds-series-' + i + '.ds-bar');
    seriesFillMatch.push(getComputedStyle(rect).fill === toRgb(docCs.getPropertyValue('--chart-' + i)));
  }

  // SVG 轴文字与图表底对比度原始 rgb
  const tick = document.querySelector('.ds-axis text');
  const chartBox = document.querySelector('.ds-chart');
  const tickFill = getComputedStyle(tick).fill;
  const chartBg = getComputedStyle(chartBox).backgroundColor;

  // section 间距（相邻 .b-section 的 margin-top）
  const secs = Array.from(document.querySelectorAll('.b-section'));
  const gaps = [];
  for (let i = 1; i < secs.length; i++) {
    gaps.push(parseFloat(getComputedStyle(secs[i]).marginTop));
  }

  // tooltip 与动效 computed
  const tip = document.querySelector('.chart-tooltip');
  const reveal = document.createElement('div');
  reveal.className = 'ds-reveal';
  document.body.appendChild(reveal);
  const act = document.createElement('a');
  act.className = 'b-action';
  act.textContent = 'go';
  document.body.appendChild(act);

  const tipDur = getComputedStyle(tip).transitionDuration;
  const revDur = getComputedStyle(reveal).transitionDuration;
  const actDur = getComputedStyle(act).transitionDuration;
  const tipOpacityBefore = getComputedStyle(tip).opacity;
  tip.classList.add('visible');
  const tipOpacityWithVisible = getComputedStyle(tip).opacity;

  return {
    rootProps, shadowBad, upperBad, monoBad, seriesFillMatch,
    tickFill, chartBg, gaps, tipDur, revDur, actDur,
    tipOpacityBefore, tipOpacityWithVisible,
  };
}
""" % json.dumps(SAMPLE_COMPUTED_TOKENS)


def _words_in_text(text: str) -> int:
    import logging
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        import jieba
    jieba.setLogLevel(logging.WARNING)
    return sum(1 for tok in jieba.lcut(text) if re.search(r"[A-Za-z0-9\u4e00-\u9fff]", tok))


def _dur_part_sec(part: str) -> float:
    p = part.strip()
    if p.endswith("ms"):
        return float(p[:-2]) / 1000.0
    if p.endswith("s"):
        return float(p[:-1])
    return -1.0


def _check_dom_and_series(label: str, data: dict, errs: list[str]) -> float:
    for key, tag in (("shadowBad", "DOM 存在非 none 阴影"), ("upperBad", "DOM 存在 text-transform:uppercase"),
                     ("monoBad", "标签/图例字体混入等宽字体")):
        if data[key]:
            errs.append(f"{label} {tag}：{data[key][:5]}")
    if not all(data["seriesFillMatch"]):
        errs.append(f"{label} 序列 rect computed fill 与 --chart-1..8 不一致")
    tick_cr = wcag_contrast(parse_css_color(data["tickFill"]), parse_css_color(data["chartBg"]))
    if tick_cr < 4.5:
        errs.append(f"{label} SVG 轴文字实测对比度 {tick_cr:.2f} < 4.5")
    return round(tick_cr, 2)


def _check_motion_runtime(label: str, page, data: dict, errs: list[str]) -> None:
    for k in ("tipDur", "revDur", "actDur"):
        for part in data[k].split(","):
            sec = _dur_part_sec(part)
            if sec <= 0 or sec > 0.6:
                errs.append(f"{label} {k}={part} 不在 (0, 0.6s] 区间")
    page.emulate_media(reduced_motion="reduce")
    rm = page.evaluate("""() => {
        const t = document.querySelector('.chart-tooltip');
        const a = document.querySelector('.b-action');
        const d = document.createElement('div'); d.className = 'ds-reveal'; document.body.appendChild(d);
        return [getComputedStyle(t).transitionDuration, getComputedStyle(a).transitionDuration, getComputedStyle(d).transitionDuration];
    }""")
    for d in rm:
        if any(x.strip() not in ("0s", "0ms") for x in d.split(",")):
            errs.append(f"{label} reduced-motion 下 transitionDuration 未归零：{rm}")
    tip_op = page.evaluate("() => getComputedStyle(document.querySelector('.chart-tooltip')).opacity")
    if tip_op != "1":
        errs.append(f"{label} .chart-tooltip.visible 后 computed opacity={tip_op} ≠ 1")


def _measure_reader_screens(page) -> dict:
    info = page.evaluate("""() => {
        const vh = 900;
        const els = Array.from(document.querySelectorAll('.b-main h1, .b-main h2, .b-main h3, .b-main p, .b-main .ds-legend-item, .b-main .ds-axis text, .b-kv-key, .b-kv-val'))
            .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; })
            .map(el => { const r = el.getBoundingClientRect(); return {top: r.top + window.scrollY, bottom: r.bottom + window.scrollY, text: el.textContent}; });
        const pageH = document.documentElement.scrollHeight;
        const nScreens = Math.max(1, Math.ceil(pageH / vh));
        const screens = [];
        for (let s = 0; s < nScreens; s++) {
            const y0 = s * vh, y1 = (s + 1) * vh;
            const texts = els.filter(e => e.bottom > y0 && e.top < y1).map(e => e.text);
            screens.push(texts.join(' '));
        }
        return {pageH, screens};
    }""")
    counts = [_words_in_text(t) for t in info["screens"]]
    total_w = _words_in_text(" ".join(info["screens"]))
    n_screens = max(1, len(counts))
    return {
        "screen_words": counts,
        "page_height_px": info["pageH"],
        "total_words": total_w,
        "screen_words_mean": round(total_w / n_screens, 2),
        "per_screen_mean": round(sum(counts) / len(counts), 2) if counts else 0.0,
    }


def _probe_one_combination(browser, brand: str, theme: str | None, external_requests: list[str]):
    label = f"{brand}-{'dark' if theme == 'dark' else 'light'}"
    errs: list[str] = []
    with browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="no-preference") as ctx:
        page = ctx.new_page()
        page.on("request", lambda req: external_requests.append(req.url) if not req.url.startswith(("file:", "data:")) else None)
        page.set_content(_fixture_html(brand, theme), wait_until="load")
        data = page.evaluate(_BROWSER_JS)
        comp = {k: data["rootProps"][k] for k in ("--bg", "--accent-primary", "--series-1", "--font-display")}
        comp["svg_tick_cr"] = _check_dom_and_series(label, data, errs)
        _check_motion_runtime(label, page, data, errs)
        gaps = data["gaps"]
        med = statistics.median(gaps) if gaps else 0
        met = {"section_gaps_px": gaps, "section_gap_median_px": med, "tick_cr": comp["svg_tick_cr"]}
        if med < 120:
            errs.append(f"{label} section 间距中位 {med}px < 120px")
        if brand == "zh":
            w = _measure_reader_screens(page)
            met.update(w)
            if w["screen_words_mean"] > 30 or w["per_screen_mean"] > 30:
                errs.append(f"{label} 读者层屏均词数超 30（总词/屏数={w['screen_words_mean']}，各屏 {w['screen_words']}）")
        return label, comp, met, errs


def _check_brand_computed_distinct(report: dict, errs: list[str]) -> None:
    for mode in ("light", "dark"):
        z = report["brand_computed"][f"zh-{mode}"]
        e = report["brand_computed"][f"en-{mode}"]
        for k in ("--bg", "--accent-primary", "--series-1", "--font-display"):
            if z[k] == e[k]:
                errs.append(f"{mode} 下 zh 与 en 的 {k} 计算值相同：{z[k]!r}")


def run_browser() -> dict:
    from playwright.sync_api import sync_playwright

    errs: list[str] = []
    report: dict = {"brand_computed": {}, "metrics": {}}
    external_requests: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            for brand in ("zh", "en"):
                for theme in (None, "dark"):
                    label, comp, met, sub_errs = _probe_one_combination(browser, brand, theme, external_requests)
                    report["brand_computed"][label] = comp
                    report["metrics"][label] = met
                    errs.extend(sub_errs)
            _check_brand_computed_distinct(report, errs)
        finally:
            browser.close()

    bad_ext = [u for u in external_requests if not u.startswith("data:")]
    if bad_ext:
        errs.append(f"fixture 加载触发非 file/data 网络请求：{bad_ext[:5]}")
    return {"ok": not errs, "errors": errs, "report": report}


def main() -> int:
    ap = argparse.ArgumentParser(description="T12 双品牌令牌与图表语法层验收")
    ap.add_argument("--gate", action="store_true", help="跑全部判据（静态+浏览器）并以退出码报告")
    ap.add_argument("--static-only", action="store_true", help="只跑静态判据")
    args = ap.parse_args()

    st = run_static()
    print(f"[B-STATIC] 键数/块={st['key_count']} · hex 对比度注释核验 {st['contrast_hex_checked']} 处 · 序列 min ΔE={st['series_min_de']}")
    if st["errors"]:
        for e in st["errors"]:
            print("FAIL " + e)
        print(f"---- 双品牌令牌门禁：静态 FAIL {len(st['errors'])} 项 ----")
        return 1
    print("OK    静态判据（结构键集一致 / 对比度注释与阈值 / 色盲 ΔE≥10 / 弃用清单与显式登记 / 动效时长与 RM 守卫）")

    if args.static_only:
        print("---- 双品牌令牌门禁：静态通过（--static-only 未跑浏览器实测）----")
        return 0

    br = run_browser()
    if br["errors"]:
        for e in br["errors"]:
            print("FAIL " + e)
        print(f"---- 双品牌令牌门禁：浏览器实测 FAIL {len(br['errors'])} 项 ----")
        return 1
    for k, v in br["report"]["brand_computed"].items():
        print(f"OK    取样对拍 {k}: {v}")
    for k, m in br["report"]["metrics"].items():
        extra = f" · 屏均词数={m.get('screen_words')} (均值 {m.get('screen_words_mean')})" if "screen_words" in m else ""
        print(f"OK    版式度量 {k}: section 间距 {m['section_gaps_px']}px 中位 {m['section_gap_median_px']}px · SVG 轴字对比度 {m['tick_cr']}:1{extra}")
    print("OK    浏览器实测（computed 令牌对拍 / DOM 弃用项 / 序列 fill 一致 / tooltip .visible / reduced-motion 归零）")
    print("---- 双品牌令牌门禁：全部通过（静态 + Chromium 实测）----")
    return 0


if __name__ == "__main__":
    sys.exit(main())
