#!/usr/bin/env python3
"""build_pages.py — 图表级 page spec 页面生成器（T13 / W1554 · 规格 §4.2–4.4）

输入：modernization/page-specs/*.spec.json + 契约数据 modernization/content/dataset/*.json
输出：
  - HTTP 主路径页面 HTML（site/<spec.output>）：外链公共层 CSS + 本地渲染器 JS +
    HTTP 相对 endpoint fetch（禁根路径）+ EMBEDDED_DATA 离线回退（规格 §3.3 兼容策略）；
    <main id="spec-app"> 标记区由纯函数 render_main_block 产出（供门禁逐字节对拍防手改）。
  - 构建期离线快照（<spec.snapshot> 位于 assets/snapshots/）：**同一 spec + 同一数据 + 同一渲染器**
    生成的单文件 HTML（内联 CSS 剥离 @font-face、内联 JS、内联数据），双击 file:// 独立可用。
  - 发布镜像：modernization/content/dataset/*.json → site/content/dataset/*.json 原样字节复制并同哈希。
  - build-manifest.json：spec/数据/renderer 哈希 + 相对 endpoint + 快照/主页面路径（无时间戳·可确定性复算）。

9 步收尾链（顺序按仓库实证修正并留痕，任一非 0 立即中止 fail-fast）：
  1. 渲染四样板主页面 + 离线快照 + 发布镜像复制 + 相对 URL 计算 + build-manifest 写入
  2. 数据源徽标注入（w1167_badge_inject.py --apply）
  3. 主导航注入（w1167_nav_inject.py --apply）
  4. SEO head 注入（inject_seo_head.py）
  5. sitemap 重生成（gen_sitemap.py）
  6. 搜索索引重生成（_gen_search_index.py）
  7. CSP 哈希重算（generate_csp.py —— **移到全部 HTML 注入之后**，对齐 new_page.run_post 与
     batch_closeout「csp 放末位防注入后哈希失配」实证序，落实铁律 3）
  8. 色盲安全门禁实跑（check_chart_colorblind.py --gate）—— **回修规格原第 8 步
     `--generate-baseline`**：新页色板本身已过 ΔE≥12.9 零违规，不应重写存量冻结豁免基线
     （豁免/基线只减不增纪律 + 铁律 16⑦），直接以硬门禁判 0 FAIL。
  9. 统计刷新（stats.py --w <批号>）

附带 `--register-baseline` 模式：为新生成的 4 个 site/data/ 页向第 43 槽基线登记**真实探针实测的
ok / na 行**（严格拒绝任何 `fail` 行入库——基线 fail 豁免数保持 0 不增；只覆盖登记这 4 页自身行）。

用法：
  py -3 scripts/build_pages.py --batch W1554
  py -3 scripts/build_pages.py --register-baseline
"""
from __future__ import annotations

import argparse
import html
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_page_spec import (  # noqa: E402
    CSS_RELS,
    DATA_DIR,
    DATA_END,
    DATA_START,
    MAIN_END,
    MAIN_START,
    MANIFEST_PATH,
    RENDERER_REL,
    compute_relative_endpoint,
    compute_relative_to_site_resource,
    load_specs,
    render_data_script_block,
    render_main_block,
    render_snapshot_script_block,
    sha256_bytes,
    spec_canonical_sha,
    validate_spec,
)

MIRROR_DIR = ROOT / "site" / "content" / "dataset"
SNAPSHOT_SCRIPT_START = "<!-- SPEC-SNAPSHOT-SCRIPT:START -->"
SNAPSHOT_SCRIPT_END = "<!-- SPEC-SNAPSHOT-SCRIPT:END -->"


def esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def sync_publish_mirror() -> list[str]:
    """原样字节复制契约产物到 Pages 发布范围 site/content/dataset/ 并逐件核对哈希。"""
    MIRROR_DIR.mkdir(parents=True, exist_ok=True)
    copied = []
    for src in sorted(DATA_DIR.glob("*.json")):
        dst = MIRROR_DIR / src.name
        shutil.copyfile(src, dst)
        if dst.read_bytes() != src.read_bytes() or sha256_bytes(dst.read_bytes()) != sha256_bytes(src.read_bytes()):
            raise SystemExit(f"发布镜像哈希不一致：{src.name}")
        copied.append(src.name)
    return copied


def render_hero_and_rail(spec: dict) -> tuple[str, str, str]:
    hero_cfg = spec.get("hero") or {}
    layout = spec.get("layout") or {}
    scope_name = hero_cfg.get("scope_name") or spec["title"]
    t1, t2, tlabel = ("Overview", "Details", "View tabs") if spec.get("brand") == "en" else ("总览", "明细", "视图切换")
    scope = (
        '<div class="b-scope">'
        f'<span class="b-scope-name">{esc(scope_name)}</span>'
        f'<div class="b-tabs" role="tablist" aria-label="{esc(tlabel)}">'
        f'<button class="b-tab" type="button" aria-selected="true">{esc(t1)}</button>'
        f'<button class="b-tab" type="button" aria-selected="false">{esc(t2)}</button>'
        "</div></div>"
    )
    hero_title = hero_cfg.get("title") or spec["title"]
    hero_lead = hero_cfg.get("lead") or ""
    hero = (
        '<div class="b-page-hero">'
        f'<h1 class="b-hero-title">{esc(hero_title)}</h1>'
        f'<p class="b-hero-lead">{esc(hero_lead)}</p>'
        "</div>"
    )
    rail_items = layout.get("rail_items") or [spec["title"]]
    lis = []
    for i, item in enumerate(rail_items):
        cur = ' aria-current="page"' if i == 0 else ""
        lis.append(f'<li><span class="b-rail-link"{cur}>{esc(item)}</span></li>')
    rail = '<nav class="b-rail" aria-label="页面索引"><ul class="b-rail-list">' + "".join(lis) + "</ul></nav>"
    return scope, hero, rail


def render_main_document(spec: dict, dataset: dict, css_hrefs: list[str], js_src: str) -> str:
    brand = spec["brand"]
    lang = "zh-CN" if brand == "zh" else "en"
    links = "".join(f'<link rel="stylesheet" href="{esc(h)}">\n' for h in css_hrefs)
    scope, hero, rail = render_hero_and_rail(spec)
    asset = spec["data"]["asset"]
    endpoint = compute_relative_endpoint(spec["output"], asset)
    main_block = render_main_block(spec, endpoint)
    data_block = render_data_script_block(spec, dataset)
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{lang}" data-brand="{brand}">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(spec['title'])}</title>\n"
        f'<meta name="description" content="{esc((spec.get("hero") or {}).get("lead") or spec["title"])}">\n'
        + links
        + "</head>\n<body>\n"
        + f"<!-- generated-by: scripts/build_pages.py spec={esc(spec['id'])} -->\n"
        + scope + "\n"
        + hero + "\n"
        + '<div class="b-shell">\n'
        + rail + "\n"
        + MAIN_START + "\n" + main_block + "\n" + MAIN_END + "\n"
        + "</div>\n"
        + DATA_START + "\n" + data_block + "\n" + DATA_END + "\n"
        + f'<script src="{esc(js_src)}"></script>\n'
        + "<script>\nwindow.SpecCharts.boot(window.__SPEC_PAGE__, EMBEDDED_DATA);\n</script>\n"
        + "</body>\n</html>\n"
    )


def strip_font_faces(css_text: str) -> str:
    """离线快照内联 CSS 剥离 @font-face：用花括号配对切片（不用跨行 re.sub 删改，防跨行误吞）。

    避免单文件在异机查找不存在字体路径，回退系统宋/黑体。
    """
    out = []
    pos = 0
    while True:
        at = css_text.find("@font-face", pos)
        if at < 0:
            out.append(css_text[pos:])
            break
        brace = css_text.find("{", at)
        if brace < 0:
            out.append(css_text[pos:])
            break
        out.append(css_text[pos:at])
        depth = 0
        end = brace
        while end < len(css_text):
            ch = css_text[end]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end += 1
                    break
            end += 1
        out.append("/* @font-face removed in offline snapshot */")
        pos = end
    return "".join(out)


def render_snapshot_document(spec: dict, dataset: dict, inline_css: str, renderer_js: str) -> str:
    brand = spec["brand"]
    lang = "zh-CN" if brand == "zh" else "en"
    scope, hero, rail = render_hero_and_rail(spec)
    main_block = render_main_block(spec, "snapshot:inline")
    script_block = render_snapshot_script_block(spec, dataset, renderer_js)
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{lang}" data-brand="{brand}" data-snapshot="1">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(spec['title'])} · 离线快照</title>\n"
        f"<style>\n{inline_css}\n</style>\n"
        "</head>\n<body>\n"
        + f"<!-- generated-by: scripts/build_pages.py spec={esc(spec['id'])} (offline snapshot) -->\n"
        + scope + "\n"
        + hero + "\n"
        + '<div class="b-shell">\n'
        + rail + "\n"
        + MAIN_START + "\n" + main_block + "\n" + MAIN_END + "\n"
        + "</div>\n"
        + SNAPSHOT_SCRIPT_START + "\n" + script_block + "\n" + SNAPSHOT_SCRIPT_END + "\n"
        + "</body>\n</html>\n"
    )


def step_render(batch: str, specs: list[tuple[pathlib.Path, dict]]) -> dict:
    for _p, spec in specs:
        errs = validate_spec(spec)
        if errs:
            raise SystemExit(f"spec {spec.get('id')} 校验失败，拒绝生成：{errs}")
    mirror_names = sync_publish_mirror()
    site_dir = ROOT / "site"
    css_full = "\n".join((site_dir / c).read_text(encoding="utf-8") for c in CSS_RELS)
    snap_css = strip_font_faces(css_full)
    renderer_js = (site_dir / RENDERER_REL).read_text(encoding="utf-8")
    renderer_sha = sha256_bytes((site_dir / RENDERER_REL).read_bytes())

    manifest = {
        "generator": "scripts/build_pages.py",
        "batch": batch,
        "renderer_sha256": renderer_sha,
        "mirror_files": mirror_names,
        "specs": {},
    }
    for _p, spec in specs:
        sid = spec["id"]
        asset = spec["data"]["asset"]
        dataset = json.loads((DATA_DIR / asset).read_text(encoding="utf-8"))
        css_hrefs = [compute_relative_to_site_resource(spec["output"], c) for c in CSS_RELS]
        js_src = compute_relative_to_site_resource(spec["output"], RENDERER_REL)
        main_html = render_main_document(spec, dataset, css_hrefs, js_src)
        snap_html = render_snapshot_document(spec, dataset, snap_css, renderer_js)

        out_p = site_dir / spec["output"]
        snap_p = ROOT / spec["snapshot"]
        out_p.parent.mkdir(parents=True, exist_ok=True)
        snap_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(main_html, encoding="utf-8", newline="\n")
        snap_p.write_text(snap_html, encoding="utf-8", newline="\n")

        manifest["specs"][sid] = {
            "spec_file": str(next(p for p, s in specs if s["id"] == sid).relative_to(ROOT)).replace("\\", "/"),
            "output": spec["output"],
            "snapshot": spec["snapshot"],
            "endpoint": compute_relative_endpoint(spec["output"], asset),
            "spec_sha256": spec_canonical_sha(spec),
            "data_sha256": sha256_bytes((DATA_DIR / asset).read_bytes()),
            "brand": spec["brand"],
            "archetype": spec["archetype"],
        }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[1/9] 渲染 {len(specs)} 个样板主页面 + 离线快照 + 发布镜像 {len(mirror_names)} JSON + manifest")
    return manifest


def post_chain_plan(batch: str) -> list[tuple[str, list[list[str]]]]:
    """8 个外部收尾步骤（加上第 1 步渲染共 9 步）；每步可含多条顺序执行的注入命令。"""
    py = sys.executable
    return [
        ("徽标与统计桥注入", [
            [py, "scripts/w1167_badge_inject.py", "--apply"],
            [py, "scripts/w1167_analytics_inject.py", "--apply"],
        ]),
        ("主导航注入", [[py, "scripts/w1167_nav_inject.py", "--apply"]]),
        ("SEO head 注入", [[py, "scripts/inject_seo_head.py"]]),
        ("sitemap 重生成", [[py, "scripts/gen_sitemap.py"]]),
        ("搜索索引重生成", [[py, "scripts/_gen_search_index.py"]]),
        ("CSP 哈希重算", [[py, "scripts/generate_csp.py"]]),
        ("色盲安全门禁实跑（--gate·不重写冻结基线）", [[py, "scripts/check_chart_colorblind.py", "--gate"]]),
        ("统计刷新", [[py, "scripts/stats.py", "--w", batch]]),
    ]


def run_step_cmd(label: str, cmds: list[list[str]]) -> None:
    for cmd in cmds:
        r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            tail = (r.stdout + "\n" + r.stderr)[-2000:]
            raise SystemExit(f"收尾链步骤失败「{label}」（rc={r.returncode}）⇒ fail-fast 中止：\n{tail}")
        last_lines = [ln for ln in r.stdout.splitlines() if ln.strip()][-1:]
        print(f"      OK {label}" + (f" — {last_lines[0][:120]}" if last_lines else ""))


def build_all(batch: str, run_post: bool = True) -> int:
    specs = load_specs()
    if not specs:
        raise SystemExit("未找到任何 *.spec.json")
    step_render(batch, specs)
    if not run_post:
        return 0
    for idx, (label, cmd) in enumerate(post_chain_plan(batch), start=2):
        print(f"[{idx}/9] {label}")
        run_step_cmd(label, cmd)
    print(f"build_pages 9 步收尾链完成（批号 {batch}·0 失败）")
    return 0


def register_chart_baseline() -> int:
    """只探针生成的样板页并把 ok/na 行幂等写回第 43 槽基线（严禁任何 fail 行入库）。"""
    specs = load_specs()
    targets = sorted("site/" + s["output"] for _p, s in specs)
    names = [s["output"].split("/")[-1] for _p, s in specs]
    with tempfile.TemporaryDirectory(prefix="t13_g43_") as td:
        tmp_json = pathlib.Path(td) / "report.json"
        cmd = ["node", "scripts/check_chart_values.js", "--report", "--pages", ",".join(names), "--json", str(tmp_json)]
        r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        if r.returncode != 0 or not tmp_json.is_file():
            raise SystemExit(f"第 43 槽样板探针执行失败：{r.stdout[-800:]}\n{r.stderr[-800:]}")
        report = json.loads(tmp_json.read_text(encoding="utf-8"))
    raw_pages = report.get("pages")
    if isinstance(raw_pages, dict):
        by_page = raw_pages
    else:
        by_page = {p.get("page"): p for p in (raw_pages or []) if isinstance(p, dict)}
    items_order = ("V1", "V2", "V3", "V4", "V5", "PROBE")
    new_rows = []
    for t in targets:
        entry = by_page.get(t)
        if not entry:
            raise SystemExit(f"探针报告缺目标页 {t}（报告键示例 {list(by_page)[:3]}）")
        verdicts = entry.get("verdicts") or {}
        for it in items_order:
            v = verdicts.get(it) or {}
            status = v.get("status")
            reason = str(v.get("reason") or "missing").replace("|", "/")
            if status == "fail":
                raise SystemExit(f"拒绝冻结 fail 豁免：{t} {it} = {v}（先修页面到 ok/na）")
            st_field = "ok" if status == "ok" else f"{status}:{reason}"
            measured = str(v.get("measured") if v.get("measured") is not None else "-").replace("|", "/").replace("\n", " ")
            new_rows.append(f"{t}|{it}|{measured}|{st_field}")

    bpath = ROOT / "scripts" / "output" / "chart-values-baseline.txt"
    lines = bpath.read_text(encoding="utf-8").splitlines()
    tset = set(targets)
    kept = []
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#") and s.split("|")[0] in tset:
            continue
        kept.append(ln)
    before_fail = sum(1 for ln in kept if not ln.startswith("#") and "|fail:" in ln)
    merged = kept + new_rows
    after_fail = sum(1 for ln in merged if not ln.startswith("#") and "|fail:" in ln)
    assert after_fail == before_fail, "fail 冻结行数不得变化"
    bpath.write_text("\n".join(merged) + "\n", encoding="utf-8", newline="\n")
    print(f"[register-baseline] 已登记 {len(specs)} 页 × {len(items_order)} 项 = {len(new_rows)} 行（全 ok/na·fail 冻结数 {after_fail} 不变）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="T13 page spec 页面生成器")
    ap.add_argument("--batch", default="W1554")
    ap.add_argument("--no-post", action="store_true", help="只执行第 1 步渲染，不跑外部收尾链")
    ap.add_argument("--register-baseline", action="store_true", help="为样板页登记第 43 槽 ok/na 基线行（拒绝 fail）")
    args = ap.parse_args()
    if args.register_baseline:
        return register_chart_baseline()
    return build_all(args.batch, run_post=not args.no_post)


if __name__ == "__main__":
    sys.exit(main())
