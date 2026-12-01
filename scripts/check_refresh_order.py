#!/usr/bin/env python3
"""生成器产物顺序断言（R-5）。堵住「先 refresh 再 add」这类隐性知识（W1019 实证）。

背景：生成器按 git 索引收集文件；refresh 后若未 git add，下一次门禁读到的仍是旧索引，
表现为「目录文档红，提示先 git add 再 refresh」的循环。人记住了，机器没记住。

判据：对给定路径逐个执行 `git status --porcelain -- <path>`；
  状态为 " M"（工作区改动未暂存）或 " D" ⇒ 违规，打印应执行的 git add 命令。
  状态为 "M "/"A "/"??" 不判违规（已暂存或新文件待首加，属正常批内态）。

退出码：默认 0；`--strict` 有违规返回 1。可直接插在任一生成器之后。
用法：
  py -3 .workbuddy/pending/checks/check_refresh_order.py --paths docs/INDEX.md scripts/output/file-index.md --strict  # brand-ban 历史留痕（W1386 豁免登记）
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


def porcelain(path: str, root: str = ROOT):
    """返回状态行列表。注意：**不能 strip 整串**——git 状态码首字符是空格（" M"=未暂存），
    strip 会把空格吃掉、`M ` 与 ` M` 混为一谈（2026-11-24 由 tests/ 实测抓出）。"""
    r = subprocess.run(["git", "status", "--porcelain", "--", path],
                       cwd=root, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode != 0:
        # git 失败（非仓库 / 权限 / 索引锁）时不能当「无改动」——那是最危险的空绿
        return None, r.returncode, (r.stderr or "").strip()
    return [ln for ln in r.stdout.splitlines() if ln.strip()], 0, ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", nargs="+", required=True)
    ap.add_argument("--root", default=ROOT, help="git 工作树根（测试时指向临时仓库）")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    bad = []
    for p in args.paths:
        lines, rc, err = porcelain(p, args.root)
        if lines is None:
            bad.append(p)
            print("FAIL    %s  git status 失败（exit %d）：%s" % (p, rc, err[:120] or "无 stderr"))
            continue
        if not lines:
            print("OK      %s（无改动）" % p)
            continue
        # XY 语义：X=索引态，Y=工作区态。Y 非空格即「工作区有未暂存改动」——
        # 覆盖 " M" / "MM" / "MD" / " D"；"??" 未跟踪与 "M " 已暂存不算违规。
        code = lines[0][:2]
        unstaged = len(code) == 2 and code[0] != "?" and code[1] not in (" ",)
        if unstaged:
            bad.append(p)
            print("VIOLATION %s  状态=%r ⇒ 先执行：git add %s" % (p, code, p))
        else:
            print("OK      %s  状态=%r（已暂存或新文件）" % (p, code))

    print("checked=%d violations=%d" % (len(args.paths), len(bad)))
    if bad:
        print("提示：生成器按 git 索引读取时，未暂存的改动不可见；先 add 再跑下一轮。")
    if args.strict and bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
