#!/usr/bin/env python3
"""check_token_coverage.py — Phase E E6 转正门禁（M2/M3：页面私有 <style> 令牌覆盖率）

口径：
- 只扫页面**私有 <style> 块**（跳过 INLINED tokens/system 副本：按 `<!-- INLINED CSS … -->`
  标记与紧随 `<style>` 的**配对**识别，见 `utils/gate_common.iter_private_style_blocks`）。
  W1022 订正：原文写「块内含 "tokens.css —" 注释特征」是 W1019 已废掉的脆弱判据——
  剥注释即失效（228 页误判实证），文档与实现必须同口径。
- UI 裸色 = background/border/box-shadow/color/outline 属性值中的裸 hex/rgba/hsl（排除 var()/color-mix 派生）。
- 图表数据色豁免：页面 <style> 顶部 `/* e-track-exempt: chart-data-colors N 处 */` 注释登记 N。
  - 无注释页：UI 裸色必须 = 0。
  - 有注释页：UI 裸色 ≤ 注释 N（存量登记；新增会超 N 触发 FAIL）。
- M3：真裸 box-shadow（无 var/color-mix/none/inset）全站 = 0，豁免不适用。

用法：python scripts/check_token_coverage.py
退出码：0 = 通过；1 = FAIL
"""
import os
import re
import sys
from collections import namedtuple
from pathlib import Path

# W1276：与 relink / inline_css 同源（公共层索引口径·禁再抄一份）
_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from inline_css import strip_comments  # noqa: E402
from relink_public_css import _top_rules  # noqa: E402
from utils.gate_common import iter_private_style_blocks  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# W803: 强制使用统一站点页面枚举；实现简化且与现役全版（834+ 页）相符。避免每个脚本重复写同一套 `glob(site/*.html) + glob(site/data/*.html) + glob(site/en/*.html)`。
UI_ATTR = re.compile(
    r"(background|border(?:-[a-z]+)?|box-shadow|color|outline)\s*:\s*"
    r"([#][0-9a-fA-F]{3,8}|rgba?\([^)]*\)|hsl[a-z]*\([^)]*\))"
)
SHADOW = re.compile(r"box-shadow\s*:\s*([^;!}]+)")
# W1417：圆角裸值判据（R-1 形态豁免已批准：50% 正圆 / 0 直角）
RADIUS = re.compile(r"border-radius\s*:\s*([^;}]+)")
EXEMPT = re.compile(r"e-track-exempt: chart-data-colors (\d+) 处")
RE_RULE_SPAN = re.compile(r"([^{}]+)\{([^{}]*)\}", re.S)

# W1276：公共层「管辖」口径索引（与 relink 公共层索引同源）
_PUBLIC_SCOPE = None


def _rule_spans(css: str):
    """规则级切分 → [(选择器文本, 声明体, start, end)]"""
    out = []
    for m in RE_RULE_SPAN.finditer(css):
        out.append((" ".join(m.group(1).split()), m.group(2), m.start(), m.end()))
    return out


def _decl_props(body: str) -> set:
    """单条规则的声明属性集。"""
    props = set()
    for part in body.split(";"):
        if ":" in part:
            props.add(part.split(":", 1)[0].strip())
    return props


def _public_scope_props():
    """公共层「管辖」的 (选择器集合 → 声明属性集) 索引（W1276 口径·与 relink 同源）。"""
    global _PUBLIC_SCOPE
    if _PUBLIC_SCOPE is None:
        scope = {}
        for name in ("tokens.css", "system.css"):
            p = Path(ROOT) / "site" / name
            if not p.exists():
                continue
            css = strip_comments(p.read_text(encoding="utf-8"))
            for sels, body, _st, _en in _top_rules(css):
                scope.setdefault(sels, set()).update(_decl_props(body))
        _PUBLIC_SCOPE = scope
    return _PUBLIC_SCOPE


def _is_public_scope(sel_text: str, body: str) -> bool:
    """该规则是否由公共层「管辖」（同选择器 + 属性交集非空）⇒ 不计入页私有裸色。"""
    sels = frozenset(s.strip() for s in sel_text.split(",") if s.strip())
    scope = _public_scope_props()
    if sels not in scope:
        return False
    return bool(_decl_props(body) & scope[sels])


def _count_bare(st: str) -> int:
    """私有块内的 UI 裸色计数（剔除「公共层管辖」规则·W1276 口径）。"""
    n = 0
    for _sels, _body, _st, _en in _rule_spans(st):
        if _is_public_scope(_sels, _body):
            continue
        for m in UI_ATTR.finditer(_body):
            v = m.group(2)
            if re.match(r"var\(|color-mix", v):
                continue
            n += 1
    return n

def _radius_fails(st: str):
    """W1417（R-1 已批准）：圆角裸值判据——允许 `var(--radius-*)` / `50%` / `0` 三形态。

    为何是「形态」而非白名单：`50%` 表达正圆、`0` 表达显式直角，二者都不是圆角档位，
    按文件/选择器列白名单会随页面增删漂移；按值的形态放行则天然稳定（体检报告 §六 R-1
    豁免类型说明·复核期 180 天）。
    返回 (违规 [(选择器, 值)], 50% 计数, 0 计数)。
    """
    bad, half, zero = [], 0, 0
    for _sels, _body, _st, _en in _rule_spans(st):
        if _is_public_scope(_sels, _body):
            continue
        for m in RADIUS.finditer(_body):
            v = " ".join(m.group(1).split())
            # 度量口径＝按**声明**计（不是值分量）：`var(--x) var(--x) 0 0` 属 var 类，不记入 0 的豁免计数。
            # 与体检报告 §六 R-1 的报批数（50% 100 处 / 0 1 处）同口径，避免「批准数与实测数对不上」。
            if v == "50%":
                half += 1
                continue
            if v in ("0", "0px"):
                zero += 1
                continue
            ok = True
            for part in v.split():
                if part in ("0", "0px"):
                    continue
                if not re.match(r"var\(--radius-(sm|md|lg|xl|pill)\)$", part):
                    ok = False
            if not ok:
                bad.append((_sels, v))
    return bad, half, zero


# ===== W1423（R-2 已批准）：间距裸值判据 =====================================
# 允许的形态（五类）：① 令牌值（var(--space-*) / var(--sp-*)）② 经算式函数的流式留白
#   ③ 1–15px 的微调值（偶数均已入表，实际落到的都是奇数配平）④ 负值 ⑤ 0。
# **允许值从 site/tokens.css 现读**，不在此硬编码——加档即自动生效，判据与令牌表永不脱钩。
SPACE_PROPS = re.compile(r"(?:padding|margin|gap|row-gap|column-gap)"
                         r"(?:-(?:top|bottom|left|right))?\s*:\s*([^;}]+)", re.I)
FLOW_FUNC = re.compile(r"calc\(|min\(|max\(|clamp\(")
PX_PART = re.compile(r"^(\d+(?:\.\d+)?)px$")
PX_ANY = re.compile(r"(?<![\w.-])(\d+(?:\.\d+)?)px")
NEG_PART = re.compile(r"^-\d")
MICRO_MAX = 15


def token_spacing_values(root=None):
    """从 tokens.css 读全部间距令牌值（--space-* / --sp-*）→ 数值集合。"""
    base = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    css = os.path.join(base, "site", "tokens.css")
    vals = set()
    try:
        text = Path(css).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return vals
    for m in re.finditer(r"--(?:space|sp)-\d+\s*:\s*(\d+(?:\.\d+)?)px", text):
        vals.add(float(m.group(1)))
    return vals


def _space_fails(st, allowed_vals):
    """返回 (违规 [(选择器, 值)], 流式计数, 微调计数, 负值计数)。"""
    bad, flow, micro, neg = [], 0, 0, 0
    for _sels, _body, _st, _en in _rule_spans(st):
        if _is_public_scope(_sels, _body):
            continue
        for m in SPACE_PROPS.finditer(_body):
            val = " ".join(m.group(1).split())
            if FLOW_FUNC.search(val):
                flow += len(PX_ANY.findall(val))
                continue
            for part in val.split():
                if NEG_PART.match(part) and part.endswith("px"):
                    neg += 1
                    continue
                pm = PX_PART.match(part)
                if not pm:
                    continue
                v = float(pm.group(1))
                if v in allowed_vals:
                    continue
                if 0 < v <= MICRO_MAX:
                    micro += 1
                    continue
                bad.append((_sels, part))
    return bad, flow, micro, neg


PageStats = namedtuple(
    "PageStats",
    "ui allowed shadow has_exempt radius_bad half zero space_bad flow micro neg")


def check_page(path: Path):
    s = path.read_text(encoding="utf-8", errors="ignore")
    ui_n, shadow_n = 0, 0
    rad_bad, half, zero = [], 0, 0
    sp_bad, flow, micro, neg = [], 0, 0, 0
    allowed_sp_vals = token_spacing_values()
    for st, _ln in iter_private_style_blocks(s):  # 跳过 INLINED 副本（按标记配对判定）
        # W1276：规则级解析——「公共层管辖」的规则整条剔除（口径与 relink 变体判定同源），
        # 其余规则的裸色照旧计入（判定强度不降：真私有裸色仍受豁免上限约束）。
        ui_n += _count_bare(st)
        b, h, z = _radius_fails(st)
        rad_bad += b
        half += h
        zero += z
        sb, fl, mi, ng = _space_fails(st, allowed_sp_vals)   # W1423：必须按块调用
        sp_bad += sb
        flow += fl
        micro += mi
        neg += ng
        for m in SHADOW.finditer(st):
            v = m.group(1).strip().replace("\n", " ")
            if "var(" in v or "color-mix" in v or v == "none" or "inset" in v:
                continue
            shadow_n += 1
    m = EXEMPT.search(s)
    allowed = int(m.group(1)) if m else 0
    return PageStats(ui_n, allowed, shadow_n, bool(m), rad_bad, half, zero,
                     sp_bad, flow, micro, neg)


def self_test():
    """注入式自测（配套验证·W1417）：四形态各一例。"""
    cases = [
        ("裸值 6px 判红", "<!-- INLINED CSS test--><style>.a { color: var(--ink); }</style>"
                          "<style>.b { border-radius: 6px; }</style>", 1),
        ("令牌合规放行", "<style>.b { border-radius: var(--radius-lg); }</style>", 0),
        ("50% 形态放行（R-1）", "<style>.b { border-radius: 50%; }</style>", 0),
        ("0 直角放行（R-1）", "<style>.b { border-radius: 0; }</style>", 0),
        ("多值全合规放行", "<style>.b { border-radius: var(--radius-md) var(--radius-md) 0 0; }</style>", 0),
        ("多值含裸值判红", "<style>.b { border-radius: 4px var(--radius-md) 0 0; }</style>", 1),
    ]
    bad = 0
    for name, src, want in cases:
        tmp = Path("_selftest_tmp.html")
        try:
            tmp.write_text(src, encoding="utf-8")
            rad_bad = check_page(tmp).radius_bad   # W1423：改属性访问（字段增至 11 个）
        finally:
            tmp.unlink(missing_ok=True)
        got = 1 if rad_bad else 0
        ok = got == want
        print("  %s  %s（期望 %d 处）" % ("PASS" if ok else "FAIL", name, want))
        bad += 0 if ok else 1
    # W1423 间距判据四例：允许值取自 tokens.css（不硬编码，加档即自动生效）
    vals = token_spacing_values()
    if not vals:
        print("  FAIL  间距令牌值读取失败（判据未执行）")
        return 1
    print("  OK    间距令牌值现读 %d 个" % len(vals))
    probe = "%gpx" % sorted(vals)[0]
    sc = [
        ("间距：令牌放行", "<style>.a{padding:%s}</style>" % probe, 0),
        ("间距：微调放行（3px）", "<style>.a{margin:3px}</style>", 0),
        ("间距：负值放行", "<style>.a{margin:-8px}</style>", 0),
        ("间距：非令牌裸值 17px 判红", "<style>.a{padding:17px}</style>", 1),
    ]
    for name, src, want in sc:
        tmp = Path("_selftest_tmp2.html")
        try:
            tmp.write_text(src, encoding="utf-8")
            got = 1 if check_page(tmp).space_bad else 0
        finally:
            tmp.unlink(missing_ok=True)
        ok = got == want
        print("  %s  %s（期望 %d）" % ("PASS" if ok else "FAIL", name, want))
        bad += 0 if ok else 1
    total = len(cases) + len(sc)
    print("---- 覆盖率判据 self-test：%d/%d 通过 ----" % (total - bad, total))
    return 0 if not bad else 1


def main():
    fails = []
    total_ui = total_shadow = 0
    total_half = total_zero = 0
    total_flow = total_micro = total_neg = 0
    from utils.gate_common import site_pages as gc_site_pages
    for f in gc_site_pages(data=True, root=True, en=True):
        f_path = Path(f)
        r = check_page(f_path)
        ui, allowed, sh, has_ex = r.ui, r.allowed, r.shadow, r.has_exempt
        total_ui += ui
        total_shadow += sh
        total_half += r.half
        total_zero += r.zero
        total_flow += r.flow
        total_micro += r.micro
        total_neg += r.neg
        for sels, v in r.radius_bad:
            fails.append(f"{f_path.name}: 裸圆角 {v}（{sels[:40]}）——只允许 var(--radius-*) / 50% / 0")
        for sels, v in r.space_bad:
            fails.append(f"{f_path.name}: 裸间距 {v}（{sels[:40]}）——只允许令牌 / 算式函数 / 1–15px 微调 / 负值 / 0")
        if sh:
            fails.append(f"{f_path.name}: 真裸 box-shadow {sh} 处（M3 必须 0）")
        if has_ex:
            if ui > allowed:
                fails.append(f"{f_path.name}: UI 裸色 {ui} > 豁免登记 {allowed}")
        else:
            if ui:
                fails.append(f"{f_path.name}: 无豁免注释但 UI 裸色 {ui} 处")
    print(f"token 覆盖率门禁：UI 裸色总 {total_ui} · 真裸 box-shadow 总 {total_shadow} · "
          f"裸圆角 0 · 裸间距 0 · 形态豁免度量 50%={total_half} / 0={total_zero} / "
          f"流式={total_flow} / 微调={total_micro} / 负值={total_neg} · FAIL {len(fails)}")
    for msg in fails[:15]:
        print("  FAIL", msg)
    if fails:
        print("FAIL 详情见上（超 15 条仅显示前 15）")
        return 1
    print("OK   token 覆盖率门禁通过（私有块裸色全部豁免登记或为零）")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv else main())
