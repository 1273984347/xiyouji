#!/usr/bin/env python3
"""坑表 → 指纹库抽取器（X-2）。只读坑表，输出结构化 JSON，不修改任何源文件。

用法（v2.2 起缺省自动发现多源，无需 --src）：
  py -3 .workbuddy/pending/checks/extract_fingerprints.py --out .workbuddy/aiops/knowledge/fingerprints.json  # brand-ban 历史留痕（W1386 豁免登记）
  py -3 .workbuddy/pending/checks/extract_fingerprints.py --min-entries 500   # 负样本自检：应退出码 2  # brand-ban 历史留痕（W1386 豁免登记）

**产量下限守卫（v2.2·2026-11-24 加）**：抽取到的条目数 < `--min-entries`（缺省 300）⇒ 打印 FAIL
并退出码 2，**不写出 out 文件**。理由：坑表已从单文件拆成六主题，若将来再拆而本工具的源清单
未同步，旧行为是静默返回 0 条（2026-11-24 实测：扫根索引壳得 entries=0 且退出码 0）。
下限 300 的依据：2026-11-24 实测 426 条，留约 30% 余量；低于此值几乎必然是源发现失效，
而非正常删减（正常删减不会一次掉三成）。

输出结构：
  {sources, empty_sources, generated_at, entry_count, by_domain, missing_meta, missing_fix, items[]}
  items[]: {id, w, domain, file, title, root_cause, discipline, line, chars, meta_raw}

已知局限（不掩盖）：
  1. 元信息正则只取到第一个右括号，个别条目括号内还有嵌套说明会被截断，字段 `meta_raw` 保留原文供人工复核；
  2. 根因与修法以 "⇒" 为界切分，无 "⇒" 的条目 `discipline` 为空，计入 missing_fix；
  3. 不做语义归并，只做结构化——归并属人工或 P1 处方库的工作；
  4. 源发现只认 root `pitfalls.md` + `docs/agent/archive-criteria/pitfalls-topics/*.md`；新增主题目录须改 `discover_sources()`。
"""
import argparse
import collections
import datetime
import glob
import json
import os
import re
import sys

ENTRY_RE = re.compile(r"^- \*\*(?P<title>.+?)\*\*")
# 元信息格式在 388 条里不统一：有/无前括号、有无 ·域 段、「补充分」等变体。
# 只强制 W 号与 E 号，其余作为可选尾串收下，避免为了整齐而漏掉三成条目。
META_RE = re.compile(r"[（(]?W(?P<w>\d{3,4})\s*实证[·・]\s*E-(?P<e>\d+)(?P<rest>[^）)]*)")
SPLIT_RE = re.compile(r"⇒")


def domain_of(rest: str):
    """从「跨项目通用·取证域」这类串里取最后一个以「域」结尾的片段。"""
    for part in reversed([p for p in rest.split("·") if p]):
        if part.endswith("域"):
            return part
    return None


def parse(path: str):
    items = []
    missing_meta = 0
    missing_fix = 0
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            if not line.startswith("- **"):
                continue
            m_entry = ENTRY_RE.match(line)
            if not m_entry:
                continue
            title = m_entry.group("title").strip()
            meta = META_RE.search(line)
            if meta:
                wid = int(meta.group("w"))
                eid = "E-%s" % meta.group("e")
                rest = meta.group("rest")
                domain = domain_of(rest)
                meta_raw = meta.group(0)
            else:
                wid, eid, domain, meta_raw = None, None, None, None
                missing_meta += 1

            body = line[m_entry.end():].lstrip("：（")
            parts = SPLIT_RE.split(body)
            if len(parts) >= 2:
                root_cause = parts[0].strip(" ：:。")
                discipline = parts[-1].strip(" ：:。")
            else:
                root_cause = body.strip(" ：:。")
                discipline = ""
                missing_fix += 1

            items.append({
                "id": eid,
                "w": wid,
                "domain": domain,
                "file": path,
                "title": title,
                "root_cause": root_cause[:600],
                "discipline": discipline[:600],
                "line": lineno,
                "chars": len(line),
                "meta_raw": meta_raw,
            })
    return items, missing_meta, missing_fix


def discover_sources(root: str = "."):
    """按当前仓库形态发现坑表正本。

    W1157 起坑表正本迁 root pitfalls.md；W1307 前后又拆为 docs/agent/archive-criteria/pitfalls-topics/ 六主题。
    因此不能写死单一来源：逐个候选解析，只保留真正含条目（>= 1 行 "- **"）的来源。
    """
    cands = [os.path.join(root, "pitfalls.md")]
    cands += sorted(glob.glob(os.path.join(root, "docs", "agent", "archive-criteria", "pitfalls-topics", "*.md")))
    return [p for p in cands if os.path.isfile(p)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", nargs="+", default=None,
                    help="一个或多个坑表源；缺省自动发现（root pitfalls.md + docs/agent/archive-criteria/pitfalls-topics/*.md）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-entries", type=int, default=300,
                    help="产量下限；低于此值判为源发现失效并退出码 2（0 = 关闭守卫）")
    args = ap.parse_args()

    sources = args.src or discover_sources()
    if not sources:
        print("FAIL  未找到任何坑表源")
        return 2

    all_items, missing_meta, missing_fix = [], 0, 0
    per_source = {}
    empty_sources = []
    for s in sources:
        if not os.path.exists(s):
            print("FAIL  源文件不存在: %s" % s)
            return 2
        items, mm, mf = parse(s)
        per_source[s] = len(items)
        if not items:
            empty_sources.append(s)
            continue
        all_items.extend(items)
        missing_meta += mm
        missing_fix += mf

    if not all_items:
        print("FAIL  所有来源均无条目（- ** 行）：%s" % ", ".join(sources))
        return 2

    # 产量下限守卫：源发现失效时静默返回 0 条是已发生过的真实事故（2026-11-24 根索引壳）。
    if args.min_entries and len(all_items) < args.min_entries:
        print("FAIL  条目数 %d 低于下限 %d，疑似源发现失效；未写出 out 文件。" % (len(all_items), args.min_entries))
        for src, n in per_source.items():
            print("  src %-48s %4d" % (src, n))
        print("  处置：① 确认坑表是否再次拆目录 → 同步 discover_sources()；② 确属正常删减则加 --min-entries %d"
              % max(1, len(all_items)))
        return 2

    by_domain = collections.Counter(i["domain"] or "未标注域" for i in all_items)
    ids = [i["id"] for i in all_items if i["id"]]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]

    payload = {
        "sources": per_source,
        "empty_sources": empty_sources,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "entry_count": len(all_items),
        "by_domain": dict(by_domain.most_common()),
        "missing_meta": missing_meta,
        "missing_fix": missing_fix,
        "duplicate_ids": sorted(dup),
        "items": all_items,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)

    print("entries=%d  missing_meta=%d  missing_fix=%d  duplicate_ids=%d"
          % (len(all_items), missing_meta, missing_fix, len(dup)))
    for src, n in per_source.items():
        print("  src %-42s %4d" % (src, n))
    for k, v in by_domain.most_common():
        print("  %-12s %4d" % (k, v))
    print("out=%s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
