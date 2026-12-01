#!/usr/bin/env python3
"""risk_precheck.py — 提交前风险预判（C-1·只读·不阻断）。

目的：在跑完整门禁之前，按**路径形态**提示「这批改动大概率会踩哪几个槽」，
让提交者先跑最可能红的几条判据，而不是每次都全量跑一遍。

设计边界（重要）：
  - **只提示，不阻断**：退出码恒 0（`--strict` 时若有 HIGH 才返回 1，供流水线选用）。
  - **不做推理**：规则是「路径 + 少量内容特征」的固定表，不做语义判断。
  - **不替代门禁**：提示错了不产生后果；门禁才是唯一判据。
  - 规则来源：备件包 X-5（跨领域对标后的「防错优先」结论），阈值经 2026-12 实测校准。

用法：
  py -3 scripts/risk_precheck.py                      # 读暂存区（git diff --cached）
  py -3 scripts/risk_precheck.py --paths a b --explain
  py -3 scripts/risk_precheck.py --json
"""
import argparse
import json
import os
import re
import subprocess
import sys


def _find_root(start: str) -> str:
    """向上找仓库根（pytest.ini 或 .git）。固定层数在不同落地位置会指错——
    备件包内是 3 层（checks→pending→.workbuddy→root），落地到 scripts/ 是 1 层。"""  # brand-ban 历史留痕（W1386 豁免登记）
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, "pytest.ini")) or os.path.isdir(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(start)
        cur = parent


ROOT = _find_root(os.path.dirname(os.path.abspath(__file__)))

# 规则表：(编号, 级别, 判定正则, 疑似槽位, 一句话理由 + 建议先跑的命令)
RULES = [
    ("RK-1", "MID", r"^docs/.*\.md$", "3 / 31",
     "docs 改动常触发文档计数链", "py -3 scripts/check_doc_sync.py"),
    ("RK-2", "MID", r"^site/data/.*\.html$", "9 / 25",
     "可视化页改动常触发数据漂移/内嵌回退判据", "py -3 scripts/check_data_drift.js"),
    ("RK-3", "HIGH", r"^scripts/(check_|verify_delivery)", "54 / 29 / 49",
     "改门禁/判据脚本本身，注册表与自洽锁最易失配", "py -3 scripts/verify_delivery.py --scope docs"),
    ("RK-4", "MID", r"^site/(static/js/|tokens\.css)", "12 / 34 / 50",
     "动 JS/CSS 令牌易触发 CSP 哈希与动效契约", "py -3 scripts/generate_csp.py"),
    ("RK-5", "HIGH", r"^docs/.*\.md$", "1 / 51",
     "改文档但未同时改 CHANGELOG，提交范围/同步判据易红", "py -3 scripts/check_commit_scope.py"),
    ("RK-6", "HIGH", r"^scripts/output/_w\d+_spec\.json$", "51",
     "spec 与索引须一致；spec 行写错会直接挡住提交", "py -3 scripts/check_commit_scope.py"),
]

COUNT_RE = re.compile(r"共\s*\d+\s*[篇项条]|\d+\s*<!--stats:")


def staged_paths():
    r = subprocess.run(["git", "-c", "core.quotePath=false", "diff", "--cached", "--name-only"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return [ln.strip().replace("\\", "/") for ln in r.stdout.splitlines() if ln.strip()]


def hit(rule_re, paths):
    rx = re.compile(rule_re)
    return [p for p in paths if rx.search(p)]


def _collect_findings(paths):
    """规则表扫描（W1386 自 main 拆出·行为不变）：RK-5 为「改 docs 未带 CHANGELOG」成对规则。"""
    findings = []
    for code, level, rx, slots, why, cmd in RULES:
        hits = hit(rx, paths)
        if not hits:
            continue
        if code == "RK-5" and any(p == "CHANGELOG.md" for p in paths):
            continue
        findings.append({"rule": code, "level": level, "slots": slots,
                         "why": why, "cmd": cmd, "paths": hits[:5], "count": len(hits)})
    return findings


def _count_form_in_docs(paths):
    """RK-1 内容特征加成探测（W1386 自 main 拆出·行为不变）：docs 改动且出现计数形态。"""
    doc_hits = [p for p in paths if p.startswith("docs/") and p.endswith(".md")]
    for p in doc_hits[:20]:
        try:
            with open(os.path.join(ROOT, p), encoding="utf-8", errors="ignore") as fh:
                if COUNT_RE.search(fh.read(20000)):
                    return True
        except OSError:
            continue
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", nargs="+", default=None, help="待判路径；缺省读暂存区")
    ap.add_argument("--explain", action="store_true", help="打印命中原因与建议命令")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="存在 HIGH 命中时返回 1（缺省恒 0）")
    args = ap.parse_args()

    paths = [p.replace("\\", "/") for p in (args.paths or staged_paths())]
    if not paths:
        print("NOTE  无待判路径（暂存区为空）。这是预判工具，不是门禁——空输入不算失败。")
        return 0

    findings = _collect_findings(paths)

    # RK-1 的内容特征加成：docs 改动且出现计数形态 → 升为 HIGH
    doc_hits = [p for p in paths if p.startswith("docs/") and p.endswith(".md")]
    if doc_hits and _count_form_in_docs(paths):
        findings.append({"rule": "RK-1b", "level": "HIGH", "slots": "3 / 31",
                         "why": "docs 正文含「共 N 篇/N 条」类计数形态（第 31 槽 C5/C5d 高危）",
                         "cmd": "py -3 scripts/check_doc_sync.py",
                         "paths": doc_hits[:5], "count": len(doc_hits)})

    if args.json:
        print(json.dumps({"paths": len(paths), "findings": findings}, ensure_ascii=False, indent=2))
    else:
        print("== risk_precheck：%d 条路径，%d 条提示 ==" % (len(paths), len(findings)))
        for f in findings:
            print("%-4s [%s] 疑似槽 %s · %d 个文件" % (f["level"], f["rule"], f["slots"], f["count"]))
            if args.explain:
                print("       理由：%s" % f["why"])
                print("       建议先跑：%s" % f["cmd"])
                for p in f["paths"]:
                    print("       · %s" % p)
        if not findings:
            print("（无命中：本次路径不在规则表覆盖形态内——不代表无风险，门禁仍须跑）")

    if args.strict and any(f["level"] == "HIGH" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
