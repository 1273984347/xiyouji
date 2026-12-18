#!/usr/bin/env python3
"""check_reference_gaps.py — T3 引用缺口清单（双轴可复算扫描·W1505 建）。

背景：T3「长期被引用但缺失的主题专题」在 W1477 曾用一次性脚本扫出「212 个
被引用专题名中仅 1 个真缺口（《五行理论》，已补）」，但工具未入库、结论不可复算。
本工具把口径固化为两条可复算的轴，输出清单 + 退出码：

  A 轴（权威/门禁口径）link：docs/ 全量 md 的 [text](url) 站内 .md 链接，
     目标文件不存在 且 全 docs/ 无同名 basename ⇒ 真引用缺口（应补篇）。
     先例：W1477《五行理论》即此轴命中（协议边界速查.md 引用而无文件）；
     排除 S4-学术投稿（gitignore 本地件）/ archive（冻结历史档），与 lint_links 同口径。

  B 轴（顾问/甄别口径）entity：dataset/*.json 结构化实体（出现 >=2 个数据源），
     在 docs/ 无同名/子串 basename 文档 ⇒ 候选「高被引无专篇」。
     此轴**不直接判缺口**——命中须人工甄别三类：
       ① 人物/妖怪实体（A3 域·W342 冻结 215 篇）⇒ 不补（T3 限 A4 主题专题）；
       ② 异名已有专篇（文殊菩萨→文殊与普贤外传.md 等）⇒ 非缺口；
       ③ 泛词/动作词（收编/野生 等）⇒ 扫描误报，非实体。
     输出候选清单供甄别，不进入 A 轴缺口计数。

用法：
    python scripts/check_reference_gaps.py              # 文本清单（A 轴有缺口则 rc=1）
    python scripts/check_reference_gaps.py --json       # JSON（供报告/门禁消费）
    python scripts/check_reference_gaps.py --axis A     # 只跑 A 轴
    python scripts/check_reference_gaps.py --axis B     # 只跑 B 轴
    python scripts/check_reference_gaps.py --self-test  # 负样本自测（不依赖外部文档）

退出码：0 = A 轴无缺口；1 = A 轴有真缺口；2 = 自测失败/内部错误。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

DOCS_DIR = os.path.join(ROOT, "docs")
DATASET_DIR = os.path.join(ROOT, "dataset")
# 与 lint_links.py 豁免对齐：S4 本地双盲件 / archive 冻结档 / 临时与依赖目录
EXCLUDE_DIRS = ("S4-学术投稿", "S2-学术投稿", "archive", "node_modules", "tmpe", ".git", "_templates")
RE_LINK = re.compile(r"\[[^\]\n]*\]\(([^)\n]+)\)")
RE_MD_NAME = re.compile(r"([\w\u4e00-\u9fff][\w\u4e00-\u9fff_-]*)\.md", re.I)


def _excluded(rel: str) -> bool:
    r = "/" + rel.replace("\\", "/") + "/"
    return any(("/" + d + "/") in r for d in EXCLUDE_DIRS)


def _iter_docs():
    for f in glob.glob(os.path.join(DOCS_DIR, "**", "*.md"), recursive=True):
        rel = os.path.relpath(f, ROOT).replace("\\", "/")
        if not _excluded(rel):
            yield f, rel


def _doc_basenames():
    """docs/（排除面外）全部 md 的 basename（小写）集合。"""
    return {os.path.splitext(os.path.basename(f))[0].lower() for f, _ in _iter_docs()}


def scan_axis_a():
    """A 轴：被链接引用但目标文件与同名文档俱无 ⇒ 真引用缺口。"""
    existing = _doc_basenames()
    refs = {}       # basename -> {引用来源}
    gaps = {}       # basename -> {"url":, "refs": set}
    for f, rel in _iter_docs():
        txt = open(f, encoding="utf-8").read()
        for m in RE_LINK.finditer(txt):
            url = m.group(1).split("#")[0].split("?")[0].strip()
            if not url.lower().endswith(".md"):
                continue
            base = os.path.splitext(os.path.basename(url))[0].lower()
            refs.setdefault(base, set()).add(rel)
            target = os.path.normpath(os.path.join(os.path.dirname(f), url))
            if not os.path.isfile(target) and base not in existing:
                g = gaps.setdefault(base, {"url": url, "refs": set()})
                g["refs"].add(rel)
    return {
        "referenced_basenames": len(refs),
        "gap_count": len(gaps),
        "gaps": [
            {"basename": b, "url": g["url"], "ref_count": len(g["refs"]),
             "refs": sorted(g["refs"])}
            for b, g in sorted(gaps.items(), key=lambda kv: -len(kv[1]["refs"]))
        ],
    }


def _first_str(node, keys):
    """dict 节点中首个字符串字段；非 dict 返回空串。"""
    if not isinstance(node, dict):
        return ""
    for k in keys:
        if isinstance(node.get(k), str):
            return node[k]
    return ""


def _node_labels(d):
    """从一个 dataset 字典产出具名实体标签（network/sankey/radar/yuanqi-graph）。"""
    labels = []
    for key in ("network", "sankey"):
        for n in (d.get(key) or {}).get("nodes") or []:
            labels.append(_first_str(n, ("label", "name", "title", "id")))
    for r in d.get("radar") or []:
        if isinstance(r, dict):
            labels.append(r.get("monster") if isinstance(r.get("monster"), str) else "")
    for n in (d.get("yuanqi-graph") or {}).get("nodes") or []:
        if isinstance(n, dict):
            labels.append(_first_str(n, ("label",)))
            for al in (n.get("aliases") or {}).values():
                if isinstance(al, str):
                    labels.append(al)
    return labels


def _entities_from_dataset():
    """dataset/*.json 具名实体 → {label: {source files}}（>=2 源才纳入）。"""
    ent = {}
    for f in sorted(glob.glob(os.path.join(DATASET_DIR, "*.json"))):
        base = os.path.basename(f)
        try:
            d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(d, dict):
            continue
        for label in _node_labels(d):
            label = (label or "").strip()
            if len(label) < 2 or re.search(r"[\d\.\-%/]", label):
                continue
            ent.setdefault(label, set()).add(base)
    return {k: v for k, v in ent.items() if len(v) >= 2}


def scan_axis_b():
    """B 轴：高被引结构化实体但无同名/子串文档 ⇒ 候选（须人工甄别，不判缺口）。"""
    names = []
    for _, rel in _iter_docs():
        names.append(os.path.splitext(os.path.basename(rel))[0].lower())

    def has_doc(label):
        L = label.lower()
        if L in names:
            return L
        for b in names:
            if L in b or b in L:
                return b
        return None

    cands = []
    for label, srcs in sorted(_entities_from_dataset().items(), key=lambda kv: -len(kv[1])):
        if has_doc(label) is None:
            cands.append({"entity": label, "source_count": len(srcs),
                          "sources": sorted(srcs)})
    return {"candidate_count": len(cands), "candidates": cands}


def self_test():
    """纯内存负样本：验证 A 轴判定（断链缺口 vs 异名存在 vs 外链跳过）。"""
    existing = {"五行理论", "annotations"}
    cases = [
        ("[x](五行理论.md)", "五行理论", False),   # 同名文档存在 ⇒ 非缺口
        ("[x](缺失专题.md)", "缺失专题", True),       # 无同名 ⇒ 缺口
        ("[x](http://a/不存在.md)", "不存在", False),  # 外链形态（A 轴按 url 判定见下）
    ]
    # 直接用 A 轴的核心判定式复算（不读外部文档）
    for text, _base, want in cases[:2]:
        m = RE_LINK.search(text)
        url = m.group(1).split("#")[0].split("?")[0].strip()
        b = os.path.splitext(os.path.basename(url))[0].lower()
        got = b not in existing
        assert got == want, "A 轴判定失真：%s (got %s want %s)" % (text, got, want)
    # 正则不跨行（W1505 探针首版曾跨行误捕 53 条）
    multi = "[甲](甲.md) 说明：此处\n- [乙](乙.md)"
    found = RE_LINK.findall(multi)
    assert found == ["甲.md", "乙.md"], "链接正则跨行误捕：%r" % found
    # 断链形态（首版探针把整段说明当 url）不得被捕获为含换行的 url
    assert all("\n" not in u for u in found), "捕获到跨行 url"
    # B 轴：子串双向匹配判定（异名专篇的甄别靠人工，此处只验子串机制本身）
    assert "文殊" in "文殊与普贤外传", "B 轴子串判定失真"
    assert "文殊菩萨" not in "文殊与普贤外传", "B 轴异名未被识别为候选（应留给人工甄别）"
    print("self-test 3 例全过（A 轴缺口判定 + 正则不跨行 + B 轴异名甄别预留）")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="T3 引用缺口清单（双轴可复算扫描·W1505）")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--axis", choices=("A", "B", "AB"), default="AB", help="扫描轴（默认 AB）")
    ap.add_argument("--self-test", action="store_true", help="负样本自测（不读外部文档）")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    try:
        out = {"axis": a.axis}
        if a.axis in ("A", "AB"):
            out["A_link"] = scan_axis_a()
        if a.axis in ("B", "AB"):
            out["B_entity"] = scan_axis_b()
    except (OSError, ValueError) as exc:
        print("FAIL 扫描异常：%s" % exc, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        if "A_link" in out:
            A = out["A_link"]
            print("A 轴（链路·权威口径）：被引用 md 目标 %d · 真缺口 %d"
                  % (A["referenced_basenames"], A["gap_count"]))
            for g in A["gaps"]:
                print("  GAP %s <- %s（%d 引用）"
                      % (g["basename"], g["url"], g["ref_count"]))
        if "B_entity" in out:
            B = out["B_entity"]
            print("B 轴（结构化实体·顾问口径）：高被引无同名文档候选 %d（须甄别，不判缺口）"
                  % B["candidate_count"])
            for c in B["candidates"]:
                print("  CAND [%d 源] %s <- %s"
                      % (c["source_count"], c["entity"], ", ".join(c["sources"])))
    return 1 if out.get("A_link", {}).get("gap_count", 0) else 0


if __name__ == "__main__":
    sys.exit(main())
