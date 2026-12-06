#!/usr/bin/env python3
"""_w1422_spacing_merge.py — W1422：手写页（site 根 + data + en）裸间距归并到令牌。

口径（三条硬约束）：
① 只动**页面私有 `<style>` 块**——按 `<!-- INLINED CSS … -->` 标记配对识别共享层副本并整块跳过；
   `site/reader/**` 不在本脚本范围（其间距由生成器模板产出·W1419 已单独令牌化）。
② 只换**单值精确等值**：组件命中 `^Npx$` 且 N 在令牌表内才替换；
   含 `calc()/min()/max()/clamp()` 的声明**整条跳过**（替换成 var 会改变运算语义）、负值跳过、
   多值里只有命中的分量替换（其余原样保留）。
③ 零视觉变化：每个映射都是同值替换（令牌定义即该 px 值），故不改任何渲染结果。

用法：python scripts/_w1422_spacing_merge.py [--apply]   # 缺省 dry-run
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
TOK = {2: "--space-1", 4: "--space-2", 8: "--space-3", 12: "--space-4", 20: "--space-5",
       24: "--space-6", 32: "--space-7", 40: "--space-8", 48: "--space-9", 64: "--space-10",
       80: "--space-11", 96: "--space-12",
       6: "--sp-6", 10: "--sp-10", 14: "--sp-14", 16: "--sp-16", 18: "--sp-18",
       22: "--sp-22", 26: "--sp-26", 28: "--sp-28", 30: "--sp-30",
       36: "--sp-36", 44: "--sp-44", 60: "--sp-60", 72: "--sp-72",
       34: "--sp-34", 38: "--sp-38", 42: "--sp-42", 50: "--sp-50", 56: "--sp-56", 90: "--sp-90"}
SP = re.compile(r"(?P<prop>(?:padding|margin|gap|row-gap|column-gap)"
                r"(?:-(?:top|bottom|left|right))?)\s*:\s*(?P<val>[^;}]+)", re.I)
FUNC = re.compile(r"calc\(|min\(|max\(|clamp\(")  # 只跳运算符函数；var() 与 px 混写是合法的，不得误伤
PART = re.compile(r"^(\d+(?:\.\d+)?)px$")


def private_blocks(src):
    inlined = [(m.start(), m.end()) for m in INLINED_STYLE_RE.finditer(src)]
    return [(m.start(1), m.end(1)) for m in STYLE_BLOCK_RE.finditer(src)
            if not any(a <= m.start(1) < b for a, b in inlined)]


def merge_value(val, stats):
    """返回替换后的值串（未命中则原样）。"""
    out = []
    for part in val.split():
        m = PART.match(part)
        if m:
            num = float(m.group(1))
            key = int(num) if num == int(num) else None
            if key is not None and key in TOK:
                out.append("var(%s)" % TOK[key])
                stats[key] += 1
                continue
        out.append(part)
    return " ".join(out)


def main():
    apply_ = "--apply" in sys.argv
    from collections import Counter
    stats = Counter()
    pages = []
    for dp, _d, fs in os.walk(SITE):
        rel_dir = os.path.relpath(dp, SITE).replace("\\", "/")
        if rel_dir == "reader" or rel_dir.startswith("reader/"):
            continue
        for name in sorted(fs):
            if not name.endswith(".html"):
                continue
            full = os.path.join(dp, name)
            src = open(full, encoding="utf-8", errors="replace").read()
            spans = private_blocks(src)
            if not spans:
                continue
            before = sum(stats.values())
            pieces, last = [], 0
            for s, e in spans:
                block = src[s:e]
                buf, p = [], 0
                for m in SP.finditer(block):
                    val = " ".join(m.group("val").split())
                    if FUNC.search(val):
                        continue  # 含函数运算：整条跳过，避免改语义
                    new = merge_value(val, stats)
                    if new == val:
                        continue
                    buf.append(block[p:m.start("val")])
                    buf.append(new)
                    p = m.end("val")
                if buf:
                    buf.append(block[p:])
                    block = "".join(buf)
                pieces.append(src[last:s]); pieces.append(block); last = e
            pieces.append(src[last:])
            if sum(stats.values()) == before:
                continue
            pages.append(os.path.relpath(full, SITE).replace(os.sep, "/"))
            if apply_:
                open(full, "w", encoding="utf-8", newline="").write("".join(pieces))
    total = sum(stats.values())
    print("%s：映射 %d 处 / 改动 %d 页" % ("APPLY" if apply_ else "DRY-RUN", total, len(pages)))
    for k in sorted(stats):
        print("  %3dpx → %-11s %5d 处" % (k, TOK[k], stats[k]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
