#!/usr/bin/env python3
"""W1538 回写脚本：把 content 侧的引文修正与核验状态回写到唯一内容源（原 docs/ + dataset/ + source/）。

背景：2026-12-25 现代化会话在 modernization/content/ 做了引文复核修正（citation-df.json /
citation-hybrid.json 的 occurrences 替换）与核验状态回写，但当时「只新增 modernization/、
未改现有文件」。W1538 定「原目录为唯一编辑源，modernization/content 为派生只读包」
⇒ 这批修正必须回写源一次，否则重跑 normalize 管线即丢失。

用法：
  python modernization/tools/backwrite_source.py --dry-run
  python modernization/tools/backwrite_source.py --apply
输出：modernization/stats/backwrite-source-report.json（无论 dry-run 均写报告）
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parent
CONTENT = MOD / "content"
STATS = MOD / "stats"
INDEX = CONTENT / "index.json"

STATUS_MAP = {
    "verified": "引文已核验",
    "verified_with_variants": "引文已核验",
    "no_citations": "未核验",  # 源「核验状态」只允许元信息块 v2 三值枚举（无引文=未核验）
}
STATUS_LINE_RE = re.compile(r"^(?P<prefix>(?:>\s*)?)核验状态[:：][^\n]*$", re.M)


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def src_path(entry):
    """条目 original_path（去 # 片段）→ 仓库内路径（相对 cwd）。"""
    p = (entry.get("original_path") or "").split("#")[0]
    return p


def collect_edits(index_entries):
    """汇总两来源的引文修正：{doc_id: [(old, new), ...]}。"""
    edits = {}
    for fname in ("citation-df.json", "citation-hybrid.json"):
        p = STATS / fname
        if not p.exists():
            continue
        data = load_json(p)
        for it in data.get("items", []):
            did = it.get("doc_id")
            if not did:
                continue
            for oc in it.get("occurrences") or []:
                old, new = oc.get("old_fragment"), oc.get("new_fragment")
                if old and new:
                    edits.setdefault(did, []).append((old, new))
    return edits


def apply_edits(text, pairs):
    hit = already = miss = 0
    misses = []
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new, 1)
            hit += 1
        elif new in text:
            already += 1
        else:
            miss += 1
            misses.append(old[:80])
    return text, hit, already, miss, misses


def apply_status(text, status):
    target = STATUS_MAP.get(status)
    if not target:
        return text, False
    m = STATUS_LINE_RE.search(text)
    if not m:
        return text, False
    line = "%s核验状态：%s" % (m.group("prefix"), target)
    if m.group(0) == line:
        return text, False
    return text[:m.start()] + line + text[m.end():], True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    apply = args.apply and not args.dry_run
    if not (args.apply or args.dry_run):
        ap.error("必须指定 --dry-run 或 --apply")

    idx = load_json(INDEX)
    entries = idx.get("entries", [])
    by_id = {e.get("id"): e for e in entries if e.get("id")}
    edits = collect_edits(entries)

    report = {
        "generated_by": "modernization/tools/backwrite_source.py",
        "applied": apply,
        "docs_touched": [],
        "occurrences_hit": 0,
        "occurrences_already_applied": 0,
        "occurrences_miss": 0,
        "misses": [],
        "status_updated": 0,
        "status_skipped": [],
    }
    touched = {}
    for did, pairs in sorted(edits.items()):
        e = by_id.get(did)
        if not e:
            continue
        rel = src_path(e)
        p = pathlib.Path(rel)
        if not p.exists():
            report["status_skipped"].append("%s: missing %s" % (did, rel))
            continue
        text = p.read_text(encoding="utf-8")
        new_text, hit, already, miss, misses = apply_edits(text, pairs)
        report["occurrences_hit"] += hit
        report["occurrences_already_applied"] += already
        report["occurrences_miss"] += miss
        report["misses"].extend({"doc_id": did, "old": x} for x in misses)
        if new_text != text:
            touched[rel] = new_text

    # W1538：同一源文件可能对应多个内容包条目（人物合集被拆分为多条变体）⇒ 状态行歧义，
    # 只对「唯一对应」的源文件回写状态；多条目组跳过并登记（由 check_content_sync 记 known-gap）。
    groups = {}
    for e in entries:
        if e.get("path", "").endswith(".md"):
            groups.setdefault(src_path(e), []).append(e)
    for rel, es in sorted(groups.items()):
        if len(es) > 1:
            report["status_skipped"].append("%s: 多条目组（%d 条）状态歧义·跳过" % (rel, len(es)))
            continue
        e = es[0]
        st = e.get("verification_status")
        if not st:
            continue
        p = pathlib.Path(rel)
        if not p.exists():
            report["status_skipped"].append("%s: missing %s" % (e.get("id"), rel))
            continue
        text = touched.get(rel) or p.read_text(encoding="utf-8")
        new_text, changed = apply_status(text, st)
        if changed:
            report["status_updated"] += 1
            touched[rel] = new_text

    report["docs_touched"] = sorted(touched)
    if apply:
        for rel, text in touched.items():
            pathlib.Path(rel).write_text(text, encoding="utf-8", newline="")
    out = STATS / "backwrite-source-report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[backwrite] %s docs=%d hit=%d miss=%d status_updated=%d -> %s"
          % ("APPLY" if apply else "DRY-RUN", len(report["docs_touched"]),
             report["occurrences_hit"], report["occurrences_miss"],
             report["status_updated"], out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
