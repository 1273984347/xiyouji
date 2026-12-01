#!/usr/bin/env python3
"""一次性产物引用审计（清理前必跑）。回答「这 809 个 _* 文件能不能删」。

方法：用 `git grep -F -f <名单>` 在整个仓库（排除 scripts/output 自身）做一次批量字面量检索。
不用「逐个文件 grep」——809 × 全仓会慢到不可用；git grep 是 C 实现，一次扫完。

输出：{total, referenced, unreferenced, items:[{file, hits, refs[]}]}
   unreferenced = 无任何引用的候选删除项（仍须人看一眼再删）。

用法：
  py -3 .workbuddy/pending/checks/audit_oneoff.py --dir scripts/output --out .workbuddy/aiops/reports/oneoff_audit.json  # brand-ban 历史留痕（W1386 豁免登记）
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="scripts/output")
    ap.add_argument("--pattern", default="_*")
    ap.add_argument("--limit", type=int, default=0, help="0=全部")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-files", type=int, default=100,
                    help="文件数下限；低于判为目录/模式失效并退出码 2（0 = 关闭）")
    ap.add_argument("--min-referenced-ratio", type=float, default=0.5,
                    help="被引用比例下限；低于判为 git grep 失效并退出码 2（0 = 关闭）")
    args = ap.parse_args()

    base = os.path.join(ROOT, args.dir)
    names = sorted(n for n in os.listdir(base)
                   if n.startswith(args.pattern.replace("*", "")) and os.path.isfile(os.path.join(base, n)))
    if args.limit:
        names = names[:args.limit]
    if not names:
        # A 组 #5：原实现此处 return 0，早于 --min-files / --min-referenced-ratio 两道守卫 ⇒
        # `--dir` 写错＝「成功且无产物」，调用方会把「没扫到」当「全干净」。
        if args.min_files:
            print("FAIL  匹配文件数 0（%s / %s），低于下限 %d；未写出 out 文件。"
                  % (args.dir, args.pattern, args.min_files))
            print("  处置：确认 --dir/--pattern 是否写错；确属空目录请显式加 --min-files 0")
            return 2
        print("names=0（--min-files 0 已显式关闭守卫，按空结果写出）")
        payload0 = {"dir": args.dir, "total": 0, "referenced": 0, "unreferenced": 0, "items": []}
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(payload0, fh, ensure_ascii=False, indent=1)
        print("out=%s" % args.out)
        return 0

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as fh:
        fh.write("\n".join(names))
        listfile = fh.name

    try:
        r = subprocess.run(
            ["git", "grep", "-F", "-I", "-n", "-f", listfile, "--", ":!" + args.dir],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    finally:
        os.unlink(listfile)

    # git grep 退出码语义：0=有匹配，1=无匹配（合法，可能全部无引用），>1=真错误。
    if r.returncode > 1:
        print("FAIL  git grep 异常退出（code %d），无法判定引用关系；未写出 out 文件。" % r.returncode)
        print("  stderr: %s" % (r.stderr or "").strip()[:300])
        return 2

    refs = {}
    for line in (r.stdout or "").splitlines():
        head = line.split(":", 2)[0]
        for n in names:
            if n in line:
                refs.setdefault(n, set()).add(head)

    items = [{"file": n, "hits": len(refs.get(n, ())), "refs": sorted(refs.get(n, ()))[:5]}
             for n in names]
    unref = [i for i in items if i["hits"] == 0]

    # 产量守卫（v1.2·2026-11-24）。此工具的危险失败模式是「全部判为无引用」⇒ 误删，
    # 故主判据是「被引用比例下限」，而不是只卡文件总数。
    total = len(names)
    referenced = len(items) - len(unref)
    if args.min_files and total < args.min_files:
        print("FAIL  文件数 %d 低于下限 %d，疑似 --dir/--pattern 失效；未写出 out 文件。"
              % (total, args.min_files))
        print("  处置：确认 `%s` 下确有 %d 个以上匹配文件，或显式下调 --min-files" % (args.dir, args.min_files))
        return 2
    ratio = (referenced / total) if total else 0.0
    if args.min_referenced_ratio and ratio < args.min_referenced_ratio:
        print("FAIL  被引用比例 %.1f%% 低于下限 %.1f%%（referenced=%d / total=%d），疑似 git grep 失效；未写出 out 文件。"
              % (ratio * 100, args.min_referenced_ratio * 100, referenced, total))
        print("  危险：此状态下全部文件都会被判为「可删」，按清单删除会误删在用的历史产物。")
        print("  处置：① 确认当前目录是 git 仓库根且 git 可用；② 抽查任一已知被引用文件是否出现在 refs 中")
        return 2

    payload = {"dir": args.dir, "total": total, "referenced": referenced,
               "unreferenced": len(unref), "items": items}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)

    print("total=%d referenced=%d unreferenced=%d" % (len(names), payload["referenced"], len(unref)))
    for i in unref[:10]:
        print("  候选删除: %s" % i["file"])
    print("out=%s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
