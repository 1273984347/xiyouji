#!/usr/bin/env python3
"""入口 → 脚本映射生成器（X-1）。只读，输出 JSON。

为什么需要：磁盘 scripts/check_*.py 有 102 个，verify_delivery.py 只引用 69 个；
其余由 .github/workflows/*.yml 与钩子调用。同一脚本从不同入口触发时 scope 与相邻槽位不同，
AIOps 的槽位映射若只按槽号建，会误判。本工具产出「入口三列映射」的地基数据。

用法：
  py -3 .workbuddy/pending/checks/build_entry_map.py --out .workbuddy/aiops/knowledge/entry_map.json  # brand-ban 历史留痕（W1386 豁免登记）

输出：{generated_at, entry_count, script_count, entries:[{entry, kind, script, line, raw}]}

复用：`collect_entries(root)` 为模块级函数，gen_entry_map.py 直接调用（W1373）。
"""
import argparse
import collections
import datetime
import glob
import json
import os
import re
import sys


def _find_root(start: str) -> str:
    """向上找仓库根（pytest.ini 或 .git）。禁用固定层数：本脚本既可能在
    .workbuddy/pending/checks/（3 层）运行，也可能在 scripts/（1 层）运行，  # brand-ban 历史留痕（W1386 豁免登记）
    写死层数会在落地后把 ROOT 指到盘根（W1373 实测：入口数 0，扫描路径成了盘根下的 .github）。"""
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, "pytest.ini")) or os.path.isdir(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(start)
        cur = parent


ROOT = _find_root(os.path.dirname(os.path.abspath(__file__)))
CALL_RE = re.compile(r"(?:python3?|py -3(?:\.\d+)?|node)\s+[\"']?(scripts/[\w./-]+\.(?:py|js))")
# 弱引用：任意位置出现 scripts/xxx.py（变量拼接、npm script、python -m 之外的间接形态）。
# 单独标记 strength=weak，供消费方按需过滤——它的价值是把覆盖率从 30/102 抬到可用区间，
# 代价是可能收进注释里的路径，故不与强引用混用。
WEAK_RE = re.compile(r"(scripts/[\w./-]+\.(?:py|js))")
REF_RE = re.compile(r"check_[a-z0-9_]+\.py")


def _scan_line(line, lineno, entry, kind, out):
    """单行扫描（W1386 自 scan_file 拆出·行为不变）：强引用收集 + 去重后的弱引用。"""
    strong = set()
    for m in CALL_RE.finditer(line):
        strong.add(m.group(1))
        out.append({"entry": entry, "kind": kind, "script": m.group(1),
                    "line": lineno, "strength": "strong", "raw": line.strip()[:160]})
    for m in WEAK_RE.finditer(line):
        if m.group(1) in strong:
            continue
        out.append({"entry": entry, "kind": kind, "script": m.group(1),
                    "line": lineno, "strength": "weak", "raw": line.strip()[:160]})


def scan_file(path, entry, kind, out):
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for lineno, line in enumerate(fh, 1):
                _scan_line(line, lineno, entry, kind, out)
    except OSError:
        pass


def _collect_script_refs(p, rel, entries):
    """编排脚本内的 check_* 引用收集（W1386 自 collect_entries 拆出·行为不变）。"""
    with open(p, encoding="utf-8", errors="ignore") as fh:
        for lineno, line in enumerate(fh, 1):
            for m in REF_RE.finditer(line):
                entries.append({"entry": rel, "kind": "script-ref",
                                "script": "scripts/" + m.group(0),
                                "line": lineno, "strength": "ref",
                                "raw": line.strip()[:160]})


def collect_entries(root):
    """扫描四类强入口（workflow / hook / 两个编排脚本），返回去重排序后的条目列表。

    单一事实源：main() 与 gen_entry_map.py 都走这里，扫描口径只维护一次。
    """
    root = os.path.abspath(root)
    entries = []

    for wf in sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml"))):
        scan_file(wf, os.path.basename(wf), "workflow", entries)

    # A 组 #8（W1373）：钩子入口只扫**已跟踪的 .githooks/**。
    # W1387 根修：原实现回退本机 .git/hooks——那是机器运行态（W424 手写 pre-commit 引用
    # verify_delivery.py），会把本机态污染进提交的映射 ⇒ CI 干净检出重算必失配
    # （W1387 实证：ENTRY-MAP 钩子行两机不一致 → CI Delivery Gate 入口索引 2 FAIL·
    # 历次推送被其他红掩盖）。干净克隆/CI 上 .githooks/ 本就随检出存在，本机回退
    # 分支没有任何它覆盖而 .githooks 覆盖不了的入口；本机钩子态由 .githooks/ 承载
    # （W1288 迁仓内·git config core.hooksPath 启用·E-312）。
    for hook in ("pre-commit", "pre-push", "post-commit", "post-merge"):
        p = os.path.join(root, ".githooks", hook)
        if os.path.exists(p):
            scan_file(p, "hook:" + hook, "hook", entries)
            entries.append({"entry": "hook:" + hook, "kind": "hook-source",
                            "script": "(.githooks)", "line": 0, "strength": "meta",
                            "raw": p})

    for rel in ("scripts/pre_push_gate.py", "scripts/batch_closeout.py"):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            scan_file(p, rel, "script", entries)
            _collect_script_refs(p, rel, entries)

    uniq = {}
    for e in entries:
        uniq[(e["entry"], e["script"])] = e
    entries = sorted(uniq.values(), key=lambda x: (x["entry"], x["script"]))

    return entries


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-entries", type=int, default=6,
                    help="入口数下限；低于判为源发现失效并退出码 2（0 = 关闭）")
    ap.add_argument("--min-scripts", type=int, default=30,
                    help="脚本数下限；低于判为源发现失效并退出码 2（0 = 关闭）")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    entries = collect_entries(root)

    by_entry = collections.Counter(e["entry"] for e in entries)
    n_scripts = len({e["script"] for e in entries})

    # 产量下限守卫（v1.2·2026-11-24）：CI 目录改路径 / 调用形态变化时，旧行为会静默产出空映射。
    if args.min_entries and len(by_entry) < args.min_entries:
        print("FAIL  入口数 %d 低于下限 %d，疑似源发现失效；未写出 out 文件。" % (len(by_entry), args.min_entries))
        print("  已扫描: %s" % os.path.join(root, ".github", "workflows", "*.yml"))
        for k, v in by_entry.most_common():
            print("  entry %-28s %3d" % (k, v))
        print("  处置：① 确认 .github/workflows 与 .git/hooks 是否改路径 → 同步 scan 列表；"
              "② 确属正常缩减则加 --min-entries %d" % max(1, len(by_entry)))
        return 2
    if args.min_scripts and n_scripts < args.min_scripts:
        print("FAIL  脚本数 %d 低于下限 %d，疑似调用形态变化（如改用 npm run / python -m）；未写出 out 文件。"
              % (n_scripts, args.min_scripts))
        print("  处置：① 检查 CALL_RE/WEAK_RE 是否仍匹配当前写法；② 确属正常缩减则加 --min-scripts %d"
              % max(1, n_scripts))
        return 2

    payload = {
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "entry_count": len(by_entry),
        "script_count": n_scripts,
        "by_entry": dict(by_entry.most_common()),
        "entries": entries,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)

    print("entries=%d  distinct_scripts=%d" % (len(by_entry), payload["script_count"]))
    for k, v in by_entry.most_common(12):
        print("  %-28s %3d" % (k, v))
    print("out=%s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
