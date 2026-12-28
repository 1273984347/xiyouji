#!/usr/bin/env python3
"""check_snapshot_parity.py — 第 88 门禁：离线快照 == HTTP 主路径数据（W1557 · T14/L-32）

判据（W1547 规格 §3.3 · 交付形态「HTTP 优先 + 离线快照」的对拍半边）：
  Q1 快照对拍  每个 build-manifest 页面的离线快照（assets/snapshots/*.html）内嵌
               `const EMBEDDED_DATA = <JSON>` 与其 HTTP endpoint 数据
               （site/content/dataset/<asset>）**JSON 语义等值**
               （canonical JSON 逐键对拍·不依赖键序与空白）
  Q2 页内回退  样板页本体（site/samples/*.html）的内嵌 EMBEDDED_DATA 回退块
               与同一 endpoint 等值（fetch 失败回退不能是另一份数据）
  Q3 相对端点  endpoint 须为**相对路径**（`../content/dataset/...` 形态·禁根路径
               `/content/...`——Pages 部署在子路径 /xiyouji/ 下根路径会 404）

用法：
  py -3 scripts/check_snapshot_parity.py --gate        # 门禁模式：退出码 0/1 + 汇总行
  py -3 scripts/check_snapshot_parity.py --self-test   # 负样本自证（篡改副本 ⇒ 必红）
  py -3 scripts/check_snapshot_parity.py --help
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "modernization" / "page-specs" / "build-manifest.json"
SITE_DIR = ROOT / "site"
SNAPSHOTS_DIR = ROOT / "assets" / "snapshots"
MARKER = "---- 第 88 门禁 快照对拍："

#: self-test 副本注入用（默认正式目录）
SITE_DIR_OVERRIDE = None
SNAPSHOTS_DIR_OVERRIDE = None
MANIFEST_OVERRIDE = None

#: EMBEDDED_DATA 内联块提取（单行 JSON 字面量·build_pages 渲染口径）
EMBEDDED_RE = re.compile(r"const EMBEDDED_DATA = (.*?);\s*(?:\n|$)")


def _site() -> pathlib.Path:
    return SITE_DIR_OVERRIDE or SITE_DIR


def _snapshots_dir() -> pathlib.Path:
    return SNAPSHOTS_DIR_OVERRIDE or SNAPSHOTS_DIR


def _manifest_path() -> pathlib.Path:
    return MANIFEST_OVERRIDE or MANIFEST


def _canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True)


def _extract_embedded(html_path: pathlib.Path) -> str | None:
    """取首个 EMBEDDED_DATA 字面量；缺失/不可解析返回 None。"""
    m = EMBEDDED_RE.search(html_path.read_text(encoding="utf-8"))
    if m is None:
        return None
    try:
        json.loads(m.group(1))
    except (ValueError, TypeError):
        return None
    return m.group(1)


def run_checks() -> tuple[int, list[str]]:
    """跑 Q1/Q2/Q3 三判据 → (对拍页数, 失败列表)。"""
    site = _site()
    fails: list[str] = []
    if not _manifest_path().is_file():
        return 0, ["build-manifest 缺失：%s" % _manifest_path()]
    manifest = json.loads(_manifest_path().read_text(encoding="utf-8"))
    specs = manifest.get("specs") or {}
    n = 0
    for name, sp in sorted(specs.items()):
        output, snapshot, endpoint = sp.get("output"), sp.get("snapshot"), sp.get("endpoint")
        if not (output and snapshot and endpoint):
            fails.append("%s: manifest 条目缺 output/snapshot/endpoint" % name)
            continue
        n += 1
        if endpoint.startswith("/"):
            fails.append("Q3 %s: endpoint 为根路径 %s（Pages 子路径部署会 404·须相对）"
                         % (name, endpoint))
        asset = endpoint.rsplit("/", 1)[-1]
        http_path = site / "content" / "dataset" / asset
        if not http_path.is_file():
            fails.append("%s: HTTP 数据缺失：%s（跑 build_pages 重建镜像）" % (name, http_path))
            continue
        want = _canonical(json.loads(http_path.read_text(encoding="utf-8")))
        faces = (("Q1 快照", _snapshots_dir() / pathlib.Path(snapshot).name),
                 ("Q2 页内回退", site / output))
        for label, page in faces:
            if not page.is_file():
                fails.append("%s %s: 页面缺失 %s" % (name, label, page.name))
                continue
            raw = _extract_embedded(page)
            if raw is None:
                fails.append("%s %s: 未找到可解析的 EMBEDDED_DATA 内联块" % (name, label))
                continue
            got = _canonical(json.loads(raw))
            if got != want:
                fails.append("%s %s: 内联数据与 HTTP 主路径不等值（%s·快照漂移·跑 build_pages 重建）"
                             % (name, label, asset))
    return n, fails


def _self_test() -> int:
    """负样本自证：真实 site/、assets/snapshots 与 manifest 副本上注入 Q1/Q2/Q3 坏态 ⇒ 必红。"""
    global SITE_DIR_OVERRIDE, SNAPSHOTS_DIR_OVERRIDE, MANIFEST_OVERRIDE
    results = []
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="parity_selftest_"))
    try:
        for label, inject in (
            ("Q1 快照漂移", _tamper_snapshot),
            ("Q2 页内回退漂移", _tamper_page),
            ("Q3 根路径端点", _tamper_manifest_endpoint),
        ):
            ws = tmp / label[:2]
            shutil.copytree(SITE_DIR, ws / "site", ignore=shutil.ignore_patterns("node_modules"))
            shutil.copytree(SNAPSHOTS_DIR, ws / "assets" / "snapshots")
            SITE_DIR_OVERRIDE = ws / "site"
            SNAPSHOTS_DIR_OVERRIDE = ws / "assets" / "snapshots"
            MANIFEST_OVERRIDE = inject(ws)
            try:
                _, fails = run_checks()
                ok = bool(fails) and any(label[:2] in f for f in fails)
                results.append((label, ok, fails[0] if fails else "-"))
            finally:
                SITE_DIR_OVERRIDE = None
                SNAPSHOTS_DIR_OVERRIDE = None
                MANIFEST_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("== 快照对拍门禁负样本自证 ==")
    allok = True
    for label, ok, sample in results:
        print("  %s %s（%s）" % ("OK  " if ok else "FAIL", label, sample))
        allok = allok and ok
    print("== 自证结论：%s ==" % ("全部可判红·脚本有效" if allok else "存在不可判红项·脚本无效"))
    return 0 if allok else 1


def _tamper_snapshot(ws: pathlib.Path) -> pathlib.Path | None:
    snap = ws / "assets" / "snapshots" / "S3-workbench.html"
    snap.write_text(EMBEDDED_RE.sub(
        'const EMBEDDED_DATA = {"drifted": true};\n', snap.read_text(encoding="utf-8"),
        count=1), encoding="utf-8")
    return None


def _tamper_page(ws: pathlib.Path) -> pathlib.Path | None:
    page = ws / "site" / "samples" / "spec-workbench.html"
    page.write_text(EMBEDDED_RE.sub(
        'const EMBEDDED_DATA = {"drifted": true};\n', page.read_text(encoding="utf-8"),
        count=1), encoding="utf-8")
    return None


def _tamper_manifest_endpoint(ws: pathlib.Path) -> pathlib.Path:
    """端点改根路径（Q3）——manifest 外置到工作区并返回其路径供 override。"""
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    first = next(iter(m["specs"]))
    m["specs"][first]["endpoint"] = "/content/dataset/emotional-heatmap.json"
    mp = ws / "build-manifest.tampered.json"
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return mp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", action="store_true", help="门禁模式：退出码 0/1 + 汇总行")
    ap.add_argument("--self-test", action="store_true", help="负样本自证")
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()

    n, fails = run_checks()
    for f in fails:
        print("FAIL  %s" % f)
    print("%s%d 个页面对拍 · %s" % (MARKER, n, "OK" if not fails else "FAIL %d" % len(fails)))
    if args.gate:
        return 0 if not fails else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
