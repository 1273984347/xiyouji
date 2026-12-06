#!/usr/bin/env python3
"""_w1415_radius_bp.py — W1415 B 档：圆角零视觉映射 + 断点近似档归并 + 失效声明修补。

口径（三条硬约束）：
① 只动**页面私有 `<style>` 块**——按 `<!-- INLINED CSS … -->` 与紧随 `<style>` 的配对识别
   共享层副本并整块跳过（与 gate_common.iter_private_style_blocks 同源契约）。
② 圆角只替换**单值精确等值**：`border-radius: 4px` → `var(--radius-md)`；
   多值（`4px 4px 0 0`）、含 var/calc/百分比的写法一律不动——改多值会改变视觉意图。
③ 断点只归并三个**方向无争议**的近似档：639→640（笔误 +1px）、760→768、720→768
   （均向 §4A.6 规范档 md 768 靠拢）；900/960/420 按用户裁决保留待实测。

用法：python scripts/_w1415_radius_bp.py [--apply]   # 缺省 dry-run
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(ROOT, "site")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from utils.gate_common import STYLE_BLOCK_RE, INLINED_STYLE_RE  # noqa: E402

SITE = os.path.join(ROOT, "site")
TOK = {"2px": "--radius-sm", "4px": "--radius-md", "6px": "--radius-lg",
       "8px": "--radius-xl", "999px": "--radius-pill"}
RADIUS_RE = re.compile(r"(border-radius\s*:\s*)(\d+(?:\.\d+)?px|999px)(\s*)(?=[;}\n])")
BP_MAP = {"639": "640", "760": "768", "720": "768"}
BP_RE = re.compile(r"\((max|min)-width(\s*:\s*)(639|760|720)(px\))")
# 失效声明：border-radius 值后缺分号，直接换行接下一属性
MISSING_SEMI_RE = re.compile(r"(border-radius\s*:\s*[^;{}\n\"]+?)(\s*\n\s*)(?=[a-z-]+\s*:)")


def token_reachable(src):
    """该页能否解析 `var(--radius-*)`：有本页令牌定义，或有 tokens/system.css 外链。

    W1415 实证教训：`site/404.html` 是**自含页**（不参与 inline_css 分发，仅自建间距与
    强调色副本，无圆角令牌）——把 `border-radius: 6px` 换成 `var(--radius-lg)` 会让
    computed value invalid ⇒ 回退 initial(0) ⇒ 圆角静默归零。此类页必须保持字面值。
    """
    if re.search(r"--radius-(sm|md|lg|xl|pill)\s*:", src):
        return True
    return bool(re.search(r'<link[^>]+href="[^"]*(?:tokens|system)[^"]*\.css"', src, re.I))


def private_blocks(src):
    """返回私有 style 块 [(start, end)]——跳过 INLINED 副本块的整段 span。"""
    inlined = []
    for m in INLINED_STYLE_RE.finditer(src):
        inlined.append((m.start(), m.end()))
    out = []
    for m in STYLE_BLOCK_RE.finditer(src):
        s, e = m.start(1), m.end(1)
        if any(a <= s < b for a, b in inlined):
            continue
        out.append((s, e))
    return out


def transform(block, stats):
    def rad(m):
        val = m.group(2)
        tok = TOK.get(val)
        if not tok:
            return m.group(0)
        stats["radius"][tok] += 1
        return m.group(1) + "var(" + tok + ")" + m.group(3)

    # 失效声明必须先补分号，否则 radius 正则看到的仍是畸形串
    def semi(m):
        stats["semicolon"] += 1
        return m.group(1) + ";" + m.group(2)

    block = MISSING_SEMI_RE.sub(semi, block)
    block = RADIUS_RE.sub(rad, block)

    def bp(m):
        stats["bp"][m.group(3)] += 1
        return "(" + m.group(1) + m.group(2) + BP_MAP[m.group(3)] + m.group(4)

    block = BP_RE.sub(bp, block)
    return block


def main():
    apply_ = "--apply" in sys.argv
    stats = {"radius": {k: 0 for k in TOK.values()}, "bp": {k: 0 for k in BP_MAP},
             "semicolon": 0, "skipped_selfcontained": []}
    touched = []
    for dp, _d, fs in os.walk(SITE):
        for name in sorted(fs):
            if not name.endswith(".html"):
                continue
            full = os.path.join(dp, name)
            src = open(full, encoding="utf-8", errors="replace").read()
            if not token_reachable(src):
                stats["skipped_selfcontained"].append(
                    os.path.relpath(full, SITE).replace(os.sep, "/"))
                continue
            spans = private_blocks(src)
            if not spans:
                continue
            before = dict(stats["radius"]), dict(stats["bp"]), stats["semicolon"]
            pieces, last = [], 0
            for s, e in spans:
                pieces.append(src[last:s])
                pieces.append(transform(src[s:e], stats))
                last = e
            pieces.append(src[last:])
            new = "".join(pieces)
            changed = (stats["radius"] != before[0] or stats["bp"] != before[1]
                       or stats["semicolon"] != before[2])
            if not changed:
                continue
            touched.append(os.path.relpath(full, SITE).replace(os.sep, "/"))
            if apply_:
                open(full, "w", encoding="utf-8", newline="").write(new)

    print("%s：改动页 %d" % ("APPLY" if apply_ else "DRY-RUN", len(touched)))
    print("  圆角映射： " + "  ".join("%s=%d" % (k, v) for k, v in stats["radius"].items()
                                        if v))
    print("  断点归并： " + "  ".join("%s→%s %d 处" % (k, BP_MAP[k], v)
                                        for k, v in stats["bp"].items() if v))
    print("  失效声明补分号：%d 处" % stats["semicolon"])
    print("  合计圆角 %d 处" % sum(stats["radius"].values()))
    if stats["skipped_selfcontained"]:
        print("  跳过自含页（无圆角令牌定义/外链）：" + "、".join(stats["skipped_selfcontained"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
