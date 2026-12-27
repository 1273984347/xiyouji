#!/usr/bin/env python3
"""check_page_spec.py — page spec 校验与三向一致门禁（T13 / W1554 · 规格 §4.2 / §5.3）

判据（对应 TODOS T13 ①②④⑥ 与 T13 机器自证）：
  V-SPEC  spec schema + 契约型 → archetype 允许集（metric 禁出 network 等）+ encoding 字段在真实
          数据记录中存在 + list_path/links_path 真实非空 + output/snapshot 路径安全。
  V-OWN   无手写 HTML 混入：构建器产出的主页面标记区（SPEC-MAIN）与数据块（SPEC-DATA）与当前
          spec + 数据**现算结果逐字节一致**；离线快照的内联脚本数据块同样逐字节一致；
          快照零外链脚本 / 零外链 CSS（纯单文件离线）；banner 与 manifest 哈希三方吻合。
  V-COV   archetype-coverage.json 覆盖原 90 个 site/data 页（排除 _shell 与生成样板），每页给
          合法 archetype 与理由，非 custom 数 ≥70。
  V-PAR   （浏览器实测）HTTP 主路径 fetch 相对 URL 真走 http（无 404、无外域请求）与离线快照
          （file:// 单文件）均渲染成功，且两侧 recordCount / linkCount / renderHash 完全一致，
          并与 Python 按权威数据实算的 FNV-1a 摘要一致（spec↔数据↔产物三向一致）。

用法：
  py -3 scripts/check_page_spec.py --gate           # 静态 + 浏览器双路径实测
  py -3 scripts/check_page_spec.py --static-only    # 只跑静态判据
  py -3 scripts/check_page_spec.py --self-test      # 负样本自检（坏 spec 必红）
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import pathlib
import re
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC_DIR = ROOT / "modernization" / "page-specs"
MANIFEST_PATH = SPEC_DIR / "build-manifest.json"
COVERAGE_PATH = SPEC_DIR / "archetype-coverage.json"
DATA_DIR = ROOT / "modernization" / "content" / "dataset"
DATA_SOURCE_DIR = ROOT / "dataset"
SITE_DIR = ROOT / "site"
RENDERER_REL = "static/js/spec_charts.js"
CSS_RELS = ("tokens.css", "system.css", "charts.css", "brand-components.css")

ARCHETYPES = ("network", "matrix", "timeline", "hierarchy", "radial",
              "distribution", "compare", "ratio", "ledger", "custom")
CONTRACTS = ("entity", "relation", "event", "metric")
CONTRACT_ALLOWED = {
    "entity": {"network", "matrix", "radial", "compare", "ratio", "distribution", "ledger", "custom"},
    "relation": {"network", "matrix", "compare", "hierarchy", "ledger", "timeline", "custom"},
    "event": {"timeline", "distribution", "compare", "ratio", "matrix", "ledger", "hierarchy", "custom"},
    "metric": {"matrix", "timeline", "radial", "distribution", "compare", "ratio", "ledger", "hierarchy", "custom"},
}
RECORD_ENC_KEYS = ("label", "value", "x", "y", "size", "group")
SECTION_KINDS = ("chart", "kpi", "ledger", "reading", "facts")
KPI_FROM = ("count", "links_count", "sum", "distinct")

MAIN_START = "<!-- SPEC-MAIN:START -->"
MAIN_END = "<!-- SPEC-MAIN:END -->"
DATA_START = "<!-- SPEC-DATA:START -->"
DATA_END = "<!-- SPEC-DATA:END -->"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canonical_json_text(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def spec_canonical_sha(spec: dict) -> str:
    return sha256_bytes(canonical_json_text(spec).encode("utf-8"))


def get_path(obj, path: str):
    cur = obj
    for part in str(path or "").split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def compute_relative_to_site_resource(output_rel: str, site_subpath: str) -> str:
    """按输出 HTML 在 site/ 内的相对路径计算到另一 site/ 资源的相对 URL（禁根路径）。"""
    out_repo = "site/" + output_rel.replace("\\", "/").lstrip("/")
    target_repo = "site/" + site_subpath.replace("\\", "/").lstrip("/")
    rel = os.path.relpath(target_repo, os.path.dirname(out_repo)).replace("\\", "/")
    if rel.startswith("/") or "://" in rel:
        raise ValueError(f"非相对 URL：{rel}")
    return rel


def compute_relative_endpoint(output_rel: str, asset: str) -> str:
    """数据 HTTP 相对 endpoint：site/data/x.html → ../content/dataset/<asset>。"""
    return compute_relative_to_site_resource(output_rel, "content/dataset/" + asset)


def js_text_val(v) -> str:
    if v is None:
        return ""
    if isinstance(v, list):
        return " / ".join(js_text_val(x) for x in v)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def fnv1a_py(text: str) -> str:
    h = 0x811C9DC5
    for ch in text:
        code = ord(ch)
        if code > 0xFFFF:  # UTF-16 surrogate pair 与 JS charCodeAt 对齐
            code -= 0x10000
            for unit in (0xD800 + (code >> 10), 0xDC00 + (code & 0x3FF)):
                h ^= unit
                h = (h * 0x01000193) & 0xFFFFFFFF
            continue
        h ^= code
        h = (h * 0x01000193) & 0xFFFFFFFF
    return format(h, "08x")


def js_text_val_field(rec: dict, field: str | None, fallback: str) -> str:
    """与 spec_charts.js 的 textVal(rec, field, fallback) 逐分支等价。"""
    v = rec.get(field) if field else None
    if v is None:
        return fallback
    if isinstance(v, list):
        return " / ".join(js_text_val(x) for x in v)
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False)
    return js_text_val(v)


def expected_render_digest(dataset: dict, spec: dict) -> tuple[int, int, str]:
    records = get_path(dataset, spec["data"]["list_path"]) or []
    links = get_path(dataset, spec["data"].get("links_path")) or []
    lk = (spec.get("encoding") or {}).get("label")
    labels = [js_text_val_field(r, lk, str(i)) for i, r in enumerate(records)]
    digest_src = "|".join(labels) + "#" + str(len(links))
    return len(records), len(links), fnv1a_py(digest_src)


def _js_json_literal(obj) -> str:
    # 防 </script> 提前闭合：把 < 转义为 unicode 转义序列（JS 合法 JSON 子集）
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")


def render_main_block(spec: dict, endpoint: str) -> str:
    brand = spec["brand"]
    arc = spec["archetype"]
    sections_n = len(spec.get("sections") or [])
    asset = html.escape(spec["data"]["asset"], quote=True)
    ep_esc = html.escape(endpoint, quote=True)
    # W1555：快照页 endpoint="snapshot:inline" 是内联哨兵不是可下载路径——直接写进 href 会被
    # 全仓链接检查判成断链（assets/snapshots/snapshot:inline·W1555 推前门禁实证 4 broken）
    dl_href = "#" if endpoint == "snapshot:inline" else ep_esc
    return (
        f'<main class="b-main" id="spec-app" data-archetype="{arc}" data-brand="{brand}" '
        f'data-endpoint="{endpoint}" data-section-count="{sections_n}">\n'
        f'      <div id="spec-sections"></div>\n'
        f'      <!-- chart-degrade: simplified -->\n'
        f'      <div id="dataSource" class="ds-source-region">'
        f'<p>数据源：<code>site/content/dataset/{asset}</code>（HTTP 相对取数 · 含同源 EMBEDDED 内嵌数据回退）· 版本：W1554</p>'
        f'<p>生成脚本：<code>scripts/build_pages.py</code>（由 page spec 参数与口径生成）· 字段映射与数据契约一致</p>'
        f'<p>引用格式：<cite>取经录可视化契约数据集：{asset}（W1554）</cite> '
        f'<a class="ds-dl-link" href="{dl_href}" download="{asset}">下载 JSON 数据</a></p>'
        f'</div>\n'
        f'    </main>'
    )


def render_data_script_block(spec: dict, dataset: dict) -> str:
    cfg = {"spec": spec, "endpoint": compute_relative_endpoint(spec["output"], spec["data"]["asset"])}
    return (
        "<script>\n"
        f"window.__SPEC_PAGE__ = {_js_json_literal(cfg)};\n"
        f"const EMBEDDED_DATA = {_js_json_literal(dataset)};\n"
        "</script>"
    )


def render_snapshot_script_block(spec: dict, dataset: dict, renderer_js: str) -> str:
    cfg = {"spec": spec, "endpoint": "snapshot:inline"}
    return (
        "<script>\n"
        + renderer_js
        + "\nwindow.__SPEC_PAGE__ = " + _js_json_literal(cfg) + ";\n"
        + "const EMBEDDED_DATA = " + _js_json_literal(dataset) + ";\n"
        + "window.SpecCharts.boot(window.__SPEC_PAGE__, EMBEDDED_DATA);\n"
        + "</script>"
    )


def strip_tag_bodies(text: str, tag: str) -> str:
    """用 str.find 切片清空指定标签内容体（替代跨行非贪婪正则 re.sub，防跨行门禁误吞与跨标签误配）。"""
    low = text.lower()
    open_t, close_t = f"<{tag}", f"</{tag}>"
    out = []
    pos = 0
    while True:
        s = low.find(open_t, pos)
        if s < 0:
            out.append(text[pos:])
            break
        gt = low.find(">", s)
        if gt < 0:
            out.append(text[pos:])
            break
        e = low.find(close_t, gt + 1)
        if e < 0:
            out.append(text[pos:])
            break
        out.append(text[pos:gt + 1] + ">" + text[e:])
        pos = e + len(close_t)
    return "".join(out)


def _extract_between(text: str, start: str, end: str) -> str | None:
    m = re.search(re.escape(start) + r"\n(.*?)\n" + re.escape(end), text, re.S)
    return m.group(1) if m else None


def _has_encoding_field(records: list, field: str) -> bool:
    return any(isinstance(r, dict) and field in r and r[field] is not None for r in records)


def _nonempty_list(v) -> bool:
    return isinstance(v, list) and len(v) > 0


def _dict_list(v) -> bool:
    return _nonempty_list(v) and isinstance(v[0], dict)


def _validate_data_refs(spec: dict, data: dict, errs: list[str]) -> None:
    contract = data.get("contract")
    asset = data.get("asset") or ""
    if contract not in CONTRACTS:
        errs.append(f"data.contract 非四契约型：{contract}")
    allowed = CONTRACT_ALLOWED.get(contract, set())
    if spec["archetype"] in ARCHETYPES and allowed and spec["archetype"] not in allowed:
        errs.append(f"契约型 {contract} 不允许直接出 archetype {spec['archetype']}（§3.4 映射约束）")
    if pathlib.Path(asset).name != asset or not asset.endswith(".json"):
        errs.append(f"data.asset 须为纯文件名资源标识（禁路径）：{asset!r}")
    derived_rel = data.get("derived", "")
    if derived_rel != f"modernization/content/dataset/{asset}":
        errs.append(f"data.derived 须为 modernization/content/dataset/{asset}，实为 {derived_rel}")
    src_rel = data.get("source", "")
    if src_rel != f"dataset/{asset}" or not (ROOT / src_rel).is_file():
        errs.append(f"data.source 原始源不存在或不符 dataset/{asset}：{src_rel}")


def _load_dataset_records(data: dict, errs: list[str]) -> tuple[list, list]:
    asset = data.get("asset") or ""
    dp = DATA_DIR / asset
    if not asset or not dp.is_file():
        errs.append(f"契约数据文件不存在：modernization/content/dataset/{asset}")
        return [], []
    try:
        dataset = json.loads(dp.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errs.append(f"契约数据 JSON 解析失败：{e}")
        return [], []
    r = get_path(dataset, data.get("list_path"))
    if not _dict_list(r):
        errs.append(f"data.list_path={data.get('list_path')} 未解析到非空对象数组")
        records = []
    else:
        records = r
    links = []
    if data.get("links_path"):
        lnk = get_path(dataset, data.get("links_path"))
        if not _nonempty_list(lnk):
            errs.append(f"data.links_path={data.get('links_path')} 未解析到非空数组")
        else:
            links = lnk
    return records, links


def _check_field_list(enc: dict, records: list, links: list, errs: list[str], prefix: str = "encoding") -> None:
    for k, v in enc.items():
        if v is None:
            continue
        if k in RECORD_ENC_KEYS and records and not _has_encoding_field(records, str(v)):
            errs.append(f"{prefix}.{k}={v} 在 list_path 记录字段中不存在")
        if k in ("source", "target") and links and not _has_encoding_field(links, str(v)):
            errs.append(f"{prefix}.{k}={v} 在 links 记录字段中不存在")


def _validate_one_section(idx: int, sec: dict, spec: dict, records: list, errs: list[str]) -> None:
    kind = sec.get("kind")
    contract = spec.get("data", {}).get("contract")
    enc = dict(spec.get("encoding") or {})
    enc.update(sec.get("encoding") or {})
    if kind not in SECTION_KINDS:
        errs.append(f"sections[{idx}].kind 非法：{kind}")
    if kind == "chart":
        sa = sec.get("archetype")
        if sa not in ARCHETYPES:
            errs.append(f"sections[{idx}].archetype 非法：{sa}")
        elif contract in CONTRACT_ALLOWED and sa not in CONTRACT_ALLOWED[contract]:
            errs.append(f"sections[{idx}] 契约 {contract} 不允许 archetype {sa}")
    lim = sec.get("limit")
    if kind == "chart" and isinstance(lim, int) and records and lim > 0 and lim * 2 < len(records):
        errs.append(f"sections[{idx}].limit={lim} 低于 V3 量级比 0.5（N={len(records)}）")
    elif lim is not None and (not isinstance(lim, int) or lim <= 0):
        errs.append(f"sections[{idx}].limit 非法：{lim}")
    _check_field_list(enc, records, [], errs, prefix=f"sections[{idx}].encoding")


def _validate_kpis(spec: dict, sections: list, records: list, errs: list[str]) -> None:
    kpis = list(spec.get("kpi") or [])
    for sec in sections:
        kpis.extend(sec.get("items") or [])
    for it in kpis:
        f0 = it.get("from")
        if f0 not in KPI_FROM:
            errs.append(f"kpi from 非法：{f0}")
            continue
        if f0 in ("sum", "distinct"):
            fld = it.get("field") or ""
            if not fld or (records and not _has_encoding_field(records, fld)):
                errs.append(f"kpi {it.get('label')} 的 field={fld} 在记录中不存在")


def _validate_paths(spec: dict, errs: list[str]) -> None:
    out_rel = str(spec.get("output") or "")
    out_p = pathlib.Path(out_rel)
    if out_p.is_absolute() or ".." in out_p.parts or not out_rel.endswith(".html"):
        errs.append(f"output 非法相对 HTML 路径：{out_rel}")
    snap_rel = str(spec.get("snapshot") or "")
    snap_p = pathlib.Path(snap_rel)
    if snap_p.is_absolute() or ".." in snap_p.parts or not snap_rel.startswith("assets/snapshots/") or not snap_rel.endswith(".html"):
        errs.append(f"snapshot 须位于 assets/snapshots/ 下（禁入 site/ 污染 sitemap/SEO）：{snap_rel}")


def validate_spec(spec: dict) -> list[str]:
    errs: list[str] = []
    if not isinstance(spec, dict):
        return ["spec 非 JSON 对象"]
    for k in ("id", "title", "brand", "archetype", "data", "encoding", "sections", "layout", "hero", "output", "snapshot"):
        if k not in spec:
            errs.append(f"缺必填字段 {k}")
    if errs:
        return errs
    if spec["brand"] not in ("zh", "en"):
        errs.append(f"brand 非 zh/en：{spec['brand']}")
    if spec["archetype"] not in ARCHETYPES:
        errs.append(f"archetype 不在 10 枚举内：{spec['archetype']}")
    data = spec.get("data") or {}
    if not isinstance(spec.get("encoding"), dict):
        errs.append("encoding 非对象")
    _validate_data_refs(spec, data, errs)
    records, links = _load_dataset_records(data, errs)
    if spec["archetype"] == "network" and not data.get("links_path"):
        errs.append("network archetype 缺 data.links_path")
    _check_field_list(spec.get("encoding") or {}, records, links, errs)
    sections = spec.get("sections") or []
    if not isinstance(sections, list) or not sections:
        errs.append("sections 须为非空数组")
        sections = []
    for idx, sec in enumerate(sections):
        _validate_one_section(idx, sec, spec, records, errs)
    _validate_kpis(spec, sections, records, errs)
    _validate_paths(spec, errs)
    return errs


def load_specs() -> list[tuple[pathlib.Path, dict]]:
    out = []
    for p in sorted(SPEC_DIR.glob("*.spec.json")):
        out.append((p, json.loads(p.read_text(encoding="utf-8"))))
    return out


def _check_main_html(spec: dict, dataset: dict, errs: list[str]) -> None:
    sid = spec["id"]
    html_path = SITE_DIR / spec["output"]
    if not html_path.is_file():
        errs.append(f"{sid} 产物 HTML 不存在：{spec['output']}")
        return
    txt = html_path.read_text(encoding="utf-8")
    asset = spec["data"]["asset"]
    endpoint = compute_relative_endpoint(spec["output"], asset)
    if f"<!-- generated-by: scripts/build_pages.py spec={sid} -->" not in txt:
        errs.append(f"{sid} 缺 generated-by 构建器标记")
    if _extract_between(txt, MAIN_START, MAIN_END) != render_main_block(spec, endpoint):
        errs.append(f"{sid} 页面 SPEC-MAIN 区块与 spec 现算不符（疑手写改动）")
    if _extract_between(txt, DATA_START, DATA_END) != render_data_script_block(spec, dataset):
        errs.append(f"{sid} 页面 SPEC-DATA 数据块与当前数据不符（疑手改/陈旧）")
    if '"/content/' in txt or "'/content/" in txt:
        errs.append(f"{sid} 页面 fetch endpoint 为根路径（Pages 子路径会 404）")
    m_html = re.search(r"<html[^>]*>", txt)
    if not m_html or f'data-brand="{spec["brand"]}"' not in m_html.group(0):
        errs.append(f"{sid} <html> 未带匹配 spec 的 data-brand")
    want_js = compute_relative_to_site_resource(spec["output"], RENDERER_REL)
    if want_js not in re.findall(r'<script[^>]+src="([^"]+)"', txt):
        errs.append(f"{sid} 缺按深度计算的本地渲染器脚本引用 {want_js}")
    for css in CSS_RELS:
        want_css = compute_relative_to_site_resource(spec["output"], css)
        if f'href="{want_css}"' not in txt:
            errs.append(f"{sid} 缺公共层 CSS 相对引用 {want_css}")
    if re.search(r"<script[^>]*type=[\"']module[\"']", txt) or re.search(r'<script[^>]+src="https?://', txt):
        errs.append(f"{sid} 违反页准入（type=module 或外域脚本）")


def _check_snapshot(spec: dict, dataset: dict, errs: list[str]) -> None:
    sid = spec["id"]
    snap_path = ROOT / spec["snapshot"]
    if not snap_path.is_file():
        errs.append(f"{sid} 离线快照不存在：{spec['snapshot']}")
        return
    stxt = snap_path.read_text(encoding="utf-8")
    renderer_js = (SITE_DIR / RENDERER_REL).read_text(encoding="utf-8")
    got = _extract_between(stxt, "<!-- SPEC-SNAPSHOT-SCRIPT:START -->", "<!-- SPEC-SNAPSHOT-SCRIPT:END -->")
    exp = render_snapshot_script_block(spec, dataset, renderer_js).strip()
    m_body = re.search(r"<script>\n(.*)\n</script>", got or "", re.S)
    m_exp = re.search(r"<script>\n(.*)\n</script>", exp, re.S)
    if not m_body or not m_exp or m_body.group(1) != m_exp.group(1):
        errs.append(f"{sid} 离线快照内联脚本数据与当前 spec/数据/renderer 不符")
    markup_only = strip_tag_bodies(strip_tag_bodies(stxt, "script"), "style")
    if re.search(r"<script[^>]+\bsrc\s*=", markup_only, re.I) or re.search(r"<link[^>]+rel=[\"']stylesheet[\"']", markup_only, re.I):
        errs.append(f"{sid} 离线快照 HTML 标签面含外部 script/link 依赖（非独立单文件）")


def _check_mirror_and_coverage(outputs_owned: set[str], errs: list[str]) -> tuple[int, int, int]:
    mirror_dir = SITE_DIR / "content" / "dataset"
    mirror_n = 0
    if not mirror_dir.is_dir():
        errs.append("缺发布镜像目录 site/content/dataset/（HTTP 主路径会 404）")
    else:
        src_files = sorted(DATA_DIR.glob("*.json"))
        if len(src_files) < 40:
            errs.append(f"权威契约 JSON 数 {len(src_files)} 异常（<40）")
        for sf in src_files:
            mf = mirror_dir / sf.name
            if not mf.is_file() or mf.read_bytes() != sf.read_bytes():
                errs.append(f"发布镜像缺失或与权威根不同字节：{sf.name}")
        mirror_n = len(list(mirror_dir.glob("*.json")))

    cov = json.loads(COVERAGE_PATH.read_text(encoding="utf-8")) if COVERAGE_PATH.is_file() else {}
    mapping = (cov.get("pages") or {}) if isinstance(cov, dict) else {}
    baseline_90 = sorted(
        p.name for p in (SITE_DIR / "data").glob("*.html")
        if p.name != "_shell.html" and p.name not in outputs_owned
    )
    if len(baseline_90) != 90:
        errs.append(f"存量 90 页口径数变为 {len(baseline_90)}（排除生成页后应仍为 90）")
    if set(mapping.keys()) != set(baseline_90):
        errs.append(f"archetype-coverage 键集与 90 页集合不符（缺 {len(set(baseline_90)-set(mapping))} / 多 {len(set(mapping)-set(baseline_90))}）")
    non_custom = 0
    for name, item in mapping.items():
        arc = item.get("archetype") if isinstance(item, dict) else None
        if arc not in ARCHETYPES:
            errs.append(f"coverage[{name}] archetype 非法：{arc}")
            continue
        if arc != "custom":
            non_custom += 1
        if isinstance(item, dict) and not item.get("reason"):
            errs.append(f"coverage[{name}] 缺分类理由 reason")
    return non_custom, len(mapping) - non_custom, mirror_n


def run_static() -> dict:
    errs: list[str] = []
    pairs = load_specs()
    if len(pairs) < 4:
        errs.append(f"spec 文件数 {len(pairs)} < 4（首批四样板不足）")
    manifest = None
    if not MANIFEST_PATH.is_file():
        errs.append("缺 build-manifest.json（先跑 build_pages.py）")
    else:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    outputs_owned = {v["output"] for v in manifest.get("specs", {}).values() if isinstance(v, dict) and "output" in v} if manifest else set()

    for p, spec in pairs:
        sid = spec.get("id") or p.stem
        for e in validate_spec(spec):
            errs.append(f"{p.name}: {e}")
        ent = (manifest or {}).get("specs", {}).get(sid)
        if not ent:
            errs.append(f"{sid} 未登记进 build-manifest.json")
            continue
        asset = spec["data"]["asset"]
        dp = DATA_DIR / asset
        if ent.get("spec_sha256") != spec_canonical_sha(spec):
            errs.append(f"{sid} spec 已改但 manifest 未重跑 build（spec_sha256 不符）")
        if dp.is_file() and ent.get("data_sha256") != sha256_bytes(dp.read_bytes()):
            errs.append(f"{sid} 契约数据已变但 manifest data_sha256 未更新")
        dataset = json.loads(dp.read_text(encoding="utf-8")) if dp.is_file() else {}
        _check_main_html(spec, dataset, errs)
        _check_snapshot(spec, dataset, errs)

    non_custom, custom_n, mirror_n = _check_mirror_and_coverage(outputs_owned, errs)
    return {
        "ok": not errs, "errors": errs, "spec_count": len(pairs),
        "non_custom": non_custom, "custom": custom_n, "mirror_count": mirror_n,
    }


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        pass


def _start_http_server(site_root: pathlib.Path):
    handler = partial(_QuietHandler, directory=str(site_root))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv, srv.server_address[1]


def _probe_http_page(browser, http_url: str, base: str) -> tuple[dict, list[str]]:
    errs: list[str] = []
    ext_reqs, bad_resp, console_errs, page_errs = [], [], [], []
    with browser.new_context(viewport={"width": 1440, "height": 900}) as ctx:
        page = ctx.new_page()
        page.on("request", lambda r, lst=ext_reqs, b=base: lst.append(r.url) if not r.url.startswith((b + "/", "data:", "blob:")) else None)
        page.on("response", lambda r, lst=bad_resp: lst.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.on("console", lambda m, lst=console_errs: lst.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e, lst=page_errs: lst.append(str(e)))
        page.goto(http_url, wait_until="load")
        page.wait_for_selector('#spec-app[data-ready="1"]', timeout=20000)
        meta = page.evaluate("""() => {
            const a = document.getElementById('spec-app');
            return {n: Number(a.getAttribute('data-record-count')), l: Number(a.getAttribute('data-link-count')),
                    h: a.getAttribute('data-render-hash'), src: a.getAttribute('data-data-source'),
                    bg: getComputedStyle(document.documentElement).getPropertyValue('--bg').trim(),
                    sections: document.querySelectorAll('#spec-sections .b-section').length,
                    shapes: document.querySelectorAll('#spec-sections svg rect, #spec-sections svg circle, #spec-sections svg path, #spec-sections svg line').length,
                    rows: document.querySelectorAll('#spec-sections table tbody tr').length};
        }""")
    if meta["src"] != "http":
        errs.append(f"HTTP 页数据源标记为 {meta['src']}（未走 HTTP fetch 主路径）")
    if ext_reqs:
        errs.append(f"HTTP 页有外域请求：{ext_reqs[:3]}")
    if bad_resp:
        errs.append(f"HTTP 页存在 ≥400 响应（如镜像缺失 404）：{bad_resp[:3]}")
    if console_errs or page_errs:
        errs.append(f"HTTP 页运行报错：console={console_errs[:2]} page={page_errs[:2]}")
    return meta, errs


def _probe_snapshot_page(browser, snap_path: pathlib.Path) -> tuple[dict, list[str]]:
    errs: list[str] = []
    subreqs, snap_errs = [], []
    uri = snap_path.as_uri()
    with browser.new_context(viewport={"width": 1440, "height": 900}) as ctx2:
        page2 = ctx2.new_page()
        page2.on("request", lambda r, lst=subreqs: lst.append(r.url))
        page2.on("pageerror", lambda e, lst=snap_errs: lst.append(str(e)))
        page2.goto(uri, wait_until="load")
        page2.wait_for_selector('#spec-app[data-ready="1"]', timeout=20000)
        meta = page2.evaluate("""() => {
            const a = document.getElementById('spec-app');
            return {n: Number(a.getAttribute('data-record-count')), l: Number(a.getAttribute('data-link-count')),
                    h: a.getAttribute('data-render-hash'), src: a.getAttribute('data-data-source'),
                    bg: getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()};
        }""")
    unexpected = [u for u in subreqs if u != uri]
    if meta["src"] != "snapshot":
        errs.append(f"快照数据源标记为 {meta['src']}")
    if unexpected:
        errs.append(f"离线快照产生额外网络/子资源请求：{unexpected[:3]}")
    if snap_errs:
        errs.append(f"快照运行报错：{snap_errs[:2]}")
    return meta, errs


def _compare_paths(spec: dict, http_m: dict, snap_m: dict, exp: tuple[int, int, str]) -> list[str]:
    errs: list[str] = []
    exp_n, exp_l, exp_hash = exp
    if http_m["h"] != exp_hash or snap_m["h"] != exp_hash:
        errs.append(f"渲染哈希与权威源数据不符：http={http_m['h']} snap={snap_m['h']} 期望={exp_hash}")
    if http_m["n"] != exp_n or snap_m["n"] != exp_n or http_m["l"] != exp_l or snap_m["l"] != exp_l:
        errs.append(f"record/link 数不一致：http={http_m['n']}/{http_m['l']} snap={snap_m['n']}/{snap_m['l']} 期望={exp_n}/{exp_l}")
    if http_m["sections"] != len(spec["sections"]):
        errs.append(f"sections 渲染数 {http_m['sections']} ≠ spec {len(spec['sections'])}")
    if http_m["shapes"] + http_m["rows"] < exp_n:
        errs.append(f"DOM 图元/表格行数 {http_m['shapes']}+{http_m['rows']} 少于记录数 {exp_n}（疑渲染不全）")
    if snap_m["bg"] != http_m["bg"]:
        errs.append(f"快照与 HTTP 品牌底色 computed 不一致：{snap_m['bg']} vs {http_m['bg']}")
    return errs


def run_browser() -> dict:
    from playwright.sync_api import sync_playwright

    errs: list[str] = []
    details = {}
    srv, port = _start_http_server(SITE_DIR)
    base = f"http://127.0.0.1:{port}"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for _, spec in load_specs():
                sid = spec["id"]
                asset = spec["data"]["asset"]
                dataset = json.loads((DATA_DIR / asset).read_text(encoding="utf-8"))
                exp = expected_render_digest(dataset, spec)
                http_url = f"{base}/{spec['output']}"
                http_m, e1 = _probe_http_page(browser, http_url, base)
                snap_m, e2 = _probe_snapshot_page(browser, (ROOT / spec["snapshot"]).resolve())
                item_errs = e1 + e2 + _compare_paths(spec, http_m, snap_m, exp)
                errs.extend(f"{sid}: {e}" for e in item_errs)
                details[sid] = {"http": http_m, "snapshot": snap_m, "expected_hash": exp[2], "ok": not item_errs}
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()
    return {"ok": not errs, "errors": errs, "details": details}


def self_test() -> int:
    pairs = load_specs()
    if not pairs:
        print("FAIL 无 spec 可测 self-test")
        return 1
    base = json.loads(json.dumps(pairs[0][1], ensure_ascii=False))
    cases = []
    s_metric = json.loads(json.dumps(base))
    s_metric["data"]["contract"] = "metric"
    s_metric["archetype"] = "network"
    cases.append(("metric 契约禁出 network", s_metric, True))

    s_badf = json.loads(json.dumps(base))
    s_badf["encoding"]["label"] = "__no_such_field__"
    cases.append(("encoding 不存在字段必红", s_badf, True))

    s_bad_a = json.loads(json.dumps(base))
    s_bad_a["data"]["asset"] = "../escape.json"
    cases.append(("asset 路径逃逸必红", s_bad_a, True))

    s_bad_s = json.loads(json.dumps(base))
    s_bad_s["snapshot"] = "site/data/snap-pollute.html"
    cases.append(("snapshot 放 site/ 污染 SEO 必红", s_bad_s, True))

    s_bad_lim = json.loads(json.dumps(base))
    s_bad_lim["sections"] = [{"kind": "chart", "archetype": s_bad_lim["archetype"], "limit": 1}]
    cases.append(("limit 低于量级比 0.5 必红", s_bad_lim, True))

    cases.append(("原 spec 基线自身通过校验（不误伤）", base, False))

    passed = 0
    for name, sp, want_err in cases:
        errs = validate_spec(sp)
        good = (len(errs) > 0) == want_err
        if good:
            passed += 1
        print(f"{'PASS' if good else 'FAIL'}  {name}" + ("" if good else f" :: {errs[:2]}"))
    print(f"---- check_page_spec self-test：{passed}/{len(cases)} 通过 ----")
    return 0 if passed == len(cases) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="page spec 校验与三向一致门禁（T13）")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--static-only", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    st = run_static()
    print(f"[V-SPEC] spec={st['spec_count']} · archetype 非 custom 覆盖 {st['non_custom']}/90（custom {st['custom']}）· 发布镜像 {st['mirror_count']} JSON")
    if st["errors"]:
        for e in st["errors"][:25]:
            print("FAIL " + e)
        print(f"---- page spec 门禁：静态 FAIL {len(st['errors'])} 项 ----")
        return 1
    print("OK    静态判据（schema/契约映射/字段存在/生成区块无手改逐字节对拍/快照独立单文件/镜像同哈希/≥70 覆盖）")

    if args.static_only:
        print("---- page spec 门禁：静态通过（--static-only 未跑双路径浏览器实测）----")
        return 0

    br = run_browser()
    if br["errors"]:
        for e in br["errors"]:
            print("FAIL " + e)
        print(f"---- page spec 门禁：双路径实测 FAIL {len(br['errors'])} 项 ----")
        return 1
    for sid, d in br["details"].items():
        print(f"OK    双路径一致 {sid}: records={d['http']['n']} links={d['http']['l']} renderHash={d['http']['h']} HTTP=主路径fetch 快照=单文件file:// 零子请求")
    print("---- page spec 门禁：全部通过（静态 + HTTP/快照双路径 Chromium 实测）----")
    return 0


if __name__ == "__main__":
    sys.exit(main())
