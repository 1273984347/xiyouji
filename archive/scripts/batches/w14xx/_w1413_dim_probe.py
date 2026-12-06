#!/usr/bin/env python3
"""_w1413_dim_probe.py — W1413 全站设计一致性体检·盲区维度探针（临时件·不入仓）

目的：测量「既有 84 槽门禁」未覆盖的设计维度在 875 页上的真实分布。
口径严格对齐既有实现：只扫页面**私有 <style> 块**（gate_common.iter_private_style_blocks
按 `<!-- INLINED CSS … -->` 配对识别），因此 INLINED 公共层副本不会污染统计。

已确认**有门禁**的维度（本探针不重复测）：
  色彩裸值 → 第 12 槽 check_token_coverage（UI_ATTR 仅 background/border/box-shadow/color/outline）
  对比度   → 第 14 槽 a11y_audit（E2-2 P0+P1=0）
  动效禁令 → 第 13 槽 / 第 50 槽 GSAP / 第 58 槽守卫覆盖 / 第 60 槽 tooltip
  朱砂实底 → 第 49 槽（≤3 处/页）
  移动视口 → 第 64 槽（A1-A7 静态契约）

本探针测 5 个**无判据**维度：
  U1 裸间距   padding/margin/gap 的 px 字面量（非 var/calc/0/auto/%）
  U2 裸字号   font-size 的 px/rem/em 字面量（非 var）
  U3 裸圆角   border-radius 字面量（非 var）
  U4 字体栈   font-family 声明中不含 var() 且家族不在规范集
  U5 断点     @media (max|min)-width 的取值分布（对齐 DESIGN §4A.6 五档）

输出：stdout 汇总表 + tmpe/_w1413_dim_probe.json
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(ROOT, "site")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from utils.gate_common import iter_private_style_blocks  # noqa: E402

SITE = os.path.join(ROOT, "site")

DECL = r"(padding|margin|gap|row-gap|column-gap|font-size|border-radius|font-family)"
DECL_RE = re.compile(DECL + r"\s*:\s*([^;}\"']+)", re.I)
MEDIA_RE = re.compile(r"@media[^{]*\((max|min)-width\s*:\s*([\d.]+)px\)", re.I)

# 规范断点（DESIGN.md §4A.6 五档 + §6.1 旧两档 768/520 + §4A.6 最小验收 375）
SPEC_BREAKPOINTS = {640, 768, 1024, 1280, 1536, 520, 375}

# 规范字体家族（DESIGN §2.4 + tokens.css 的 --font-* 取值）
SPEC_FAMILIES = {
    "noto serif sc", "source han serif sc", "songti sc", "serif",
    "noto sans sc", "source han sans sc", "pingfang sc", "microsoft yahei",
    "helvetica neue", "helvetica", "arial", "sans-serif",
    "jetbrains mono", "sf mono", "consolas", "monospace",
    "system-ui", "-apple-system", "blinkmacsystemfont", "segoe ui",
    "ui-serif", "ui-sans-serif", "ui-monospace", "inter",
}

SKIP_VAL = re.compile(r"var\(|calc\(|--|inherit|initial|unset|revert", re.I)
ZEROISH = re.compile(r"^(0|auto|none|normal|0px|0rem|0em)(\s+(0|auto|none|normal))*$", re.I)


def is_bare(text):
    """值里出现长度字面量且无 var/calc/关键字 ⇒ 裸值。"""
    if SKIP_VAL.search(text):
        return False
    if ZEROISH.match(text.strip()):
        return False
    return bool(re.search(r"[\d.]+(px|rem|em)\b", text, re.I))


def iter_html(base):
    for dirpath, _dirs, files in os.walk(base):
        for name in sorted(files):
            if name.endswith(".html"):
                full = os.path.join(dirpath, name)
                yield os.path.relpath(full, base).replace(os.sep, "/"), full


def main():
    stats = {
        "pages": 0,
        "U1_spacing": {"hits": 0, "pages": 0, "worst": []},
        "U2_fontsize": {"hits": 0, "pages": 0, "worst": []},
        "U3_radius": {"hits": 0, "pages": 0, "worst": []},
        "U4_fontfamily": {"hits": 0, "pages": 0, "samples": []},
        "U5_breakpoints": {},
        "U6_spacing_scale": {},
        "U7_fontsize_scale": {},
    }
    per_page = {}
    sp_vals = {}
    fs_vals = {}
    PX_RE = re.compile(r"([\d.]+)px", re.I)
    REM_RE = re.compile(r"([\d.]+)(rem|em)\b", re.I)

    for rel, full in iter_html(SITE):
        try:
            src = open(full, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        stats["pages"] += 1
        blocks = iter_private_style_blocks(src)
        css = "\n".join(b for b, _ in blocks)

        c = {"u1": 0, "u2": 0, "u3": 0, "u4": 0}
        for m in DECL_RE.finditer(css):
            prop = m.group(1).lower()
            val = m.group(2).strip()
            if prop in ("padding", "margin", "gap", "row-gap", "column-gap"):
                if is_bare(val):
                    c["u1"] += 1
                    for v in PX_RE.findall(val):
                        sp_vals[v] = sp_vals.get(v, 0) + 1
            elif prop == "font-size":
                if is_bare(val):
                    c["u2"] += 1
                    for v in PX_RE.findall(val):
                        fs_vals[v + "px"] = fs_vals.get(v + "px", 0) + 1
                    for v, u in REM_RE.findall(val):
                        fs_vals[v + u] = fs_vals.get(v + u, 0) + 1
            elif prop == "border-radius":
                if is_bare(val):
                    c["u3"] += 1
            elif prop == "font-family":
                if "var(" in val or val.strip().lower() in (
                        "inherit", "initial", "unset", "revert"):
                    continue
                fams = [f.strip().strip("\"'").lower() for f in val.split(",") if f.strip()]
                bad = [f for f in fams if f and f not in SPEC_FAMILIES]
                if bad:
                    c["u4"] += 1
                    if len(stats["U4_fontfamily"]["samples"]) < 12:
                        stats["U4_fontfamily"]["samples"].append(
                            {"page": rel, "decl": val[:110]})
        # 断点分布
        for m in MEDIA_RE.finditer(css):
            v = float(m.group(2))
            key = ("%g" % v) + "px"
            stats["U5_breakpoints"][key] = stats["U5_breakpoints"].get(key, 0) + 1
            c.setdefault("bp", set()).add(int(v) if v == int(v) else v)

        for k, key in (("u1", "U1_spacing"), ("u2", "U2_fontsize"), ("u3", "U3_radius"),
                       ("u4", "U4_fontfamily")):
            if c.get(k):
                stats[key]["hits"] += c[k]
                stats[key]["pages"] += 1
        if c.get("bp") and any(b not in SPEC_BREAKPOINTS for b in c["bp"]):
            stats.setdefault("U5_offspec_pages", 0)
            stats["U5_offspec_pages"] += 1
        per_page[rel] = c

    # worst 10
    for k, key in (("u1", "U1_spacing"), ("u2", "U2_fontsize"), ("u3", "U3_radius")):
        top = sorted(((v.get(k, 0), p) for p, v in per_page.items()), reverse=True)[:10]
        stats[key]["worst"] = [{"page": p, "n": n} for n, p in top if n]

    # U6 间距刻度：px 值分布 —— 是否落在 4px 栅格、取值种类数
    tot = sum(sp_vals.values())
    on4 = sum(n for v, n in sp_vals.items()
              if (lambda f: f == int(f) and int(f) % 4 == 0)(float(v)))
    stats["U6_spacing_scale"] = {
        "occurrences": tot,
        "distinct_values": len(sp_vals),
        "on_4px_grid_pct": round(100.0 * on4 / max(1, tot), 1),
        "top15": sorted(sp_vals.items(), key=lambda x: -x[1])[:15],
    }
    ftot = sum(fs_vals.values())
    stats["U7_fontsize_scale"] = {
        "occurrences": ftot,
        "distinct_values": len(fs_vals),
        "top15": sorted(fs_vals.items(), key=lambda x: -x[1])[:15],
    }

    out = os.path.join(ROOT, "tmpe", "_w1413_dim_probe.json")
    json.dump(stats, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("扫描页数：%d（仅页面私有 style 块）" % stats["pages"])
    for key, label in (("U1_spacing", "U1 裸间距"), ("U2_fontsize", "U2 裸字号"),
                       ("U3_radius", "U3 裸圆角"), ("U4_fontfamily", "U4 字体栈越界")):
        s = stats[key]
        print("%-14s 命中 %5d 处 / 涉及 %4d 页（%.1f%%）"
              % (label, s["hits"], s["pages"], 100.0 * s["pages"] / max(1, stats["pages"])))
        for w in s.get("worst", [])[:5]:
            print("               worst: %-52s %d" % (w["page"], w["n"]))
    print("U5 断点非规范页：%d" % stats.get("U5_offspec_pages", 0))
    bp = sorted(stats["U5_breakpoints"].items(), key=lambda x: -x[1])
    print("U5 断点分布（top12）：" + " · ".join("%s×%d" % (k, v) for k, v in bp[:12]))
    u6 = stats["U6_spacing_scale"]
    print("U6 间距刻度：%d 次 / %d 种取值 / 落在 4px 栅格 %.1f%%"
          % (u6["occurrences"], u6["distinct_values"], u6["on_4px_grid_pct"]))
    print("               top15: " + " · ".join("%spx×%d" % (v, n) for v, n in u6["top15"]))
    u7 = stats["U7_fontsize_scale"]
    print("U7 字号刻度：%d 次 / %d 种取值" % (u7["occurrences"], u7["distinct_values"]))
    print("               top15: " + " · ".join("%s×%d" % (v, n) for v, n in u7["top15"]))
    print("JSON → %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
