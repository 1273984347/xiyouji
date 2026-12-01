#!/usr/bin/env python3
"""路径形态机检（R-3）。堵住坑表里出现 155 次的「路径形态」类返工。

判据（三条，均可给出行号）：
  P1  Python/Node 源码中出现**被引号包裹**的 MSYS 路径前缀（形如 引号 + /c/ + 后续路径）。
      本文档不写出该形态的完整字面量——写出来会命中自己（2026-11-30 实测：本文件第 5 行
      曾因此被判 P1，属自伤）。判据正则见 QUOTED_MSYS。
      ——坑表 shell 场景表：路径传 Python 必须用盘符形态 C:/...，/c/ 形态会导致 open() 失败。
  P2  .ps1/.psm1 中出现 `echo $?` ——PowerShell 中 $? 是布尔，不能当退出码用。
  P3  .py/.js 中出现 `Set-Content`/`Add-Content` ——文本写入应走 Write 工具或 Python open()。

口径说明（避免误报，实测校准）：
  - 只认「引号紧跟 /c/ /d/ /e/ /f/」的形态，不认注释里的 a/**/b/**/c/** 与 URL（首次实现用
    宽匹配在 scripts/node_modules 命中 18 行，全部为注释与 URL ⇒ 已收窄）。
  - 默认排除 node_modules、.git、archive、site/static/js/d3*（第三方产物）。

退出码：
  0  无违规，或违规但未加 `--strict`（仅报告）
  1  `--strict` 且违规数 > 0（可挂 pre-commit）
  2  扫描文件数 < `--min-scanned`（缺省 300）⇒ 判为扫描面塌陷，**不写出 out 文件**
     （理由：`violations=0` 与「一个文件都没扫到」输出完全相同，后者会被误当作清洁证明）

用法：
  py -3 .workbuddy/pending/checks/check_path_form.py --scan scripts tests --out .workbuddy/aiops/signals/path_form.json --strict  # brand-ban 历史留痕（W1386 豁免登记）
  py -3 .workbuddy/pending/checks/check_path_form.py --scan docs --min-scanned 0   # 局部扫描须显式关守卫  # brand-ban 历史留痕（W1386 豁免登记）
"""
import argparse
import glob
import json
import os
import re
import sys

QUOTED_MSYS = re.compile(r"""["']/[cdef]/[^"']{0,120}["']""")
PS_ECHO_Q = re.compile(r"\becho\s+\$\?")
PS_WRITE = re.compile(r"\b(?:Set-Content|Add-Content)\b")
# A 组 #9：原实现用 os.sep 拼 "\archive\" 做子串匹配，当 --scan 根就是 archive 时
# 路径形如 "archive\x.py"（无前导分隔符）⇒ 一条也排不掉。改为按目录名逐段判断。
EXCLUDE_DIR_NAMES = {"node_modules", ".git", "archive"}


def _excluded(p: str) -> bool:
    norm = os.path.normpath(p)
    return bool(EXCLUDE_DIR_NAMES & set(norm.split(os.sep)))


def iter_files(roots):
    for root in roots:
        for pat in ("**/*.py", "**/*.js", "**/*.ps1", "**/*.psm1"):
            for p in glob.glob(os.path.join(root, pat), recursive=True):
                if _excluded(p):
                    continue
                if re.search(r"site/static/js/(d3|three)", p):
                    continue
                yield p


def _check_line(path, lineno, line, out):
    """单行规则判定（W1386 自 check 拆出·行为不变）：注释行与 URL 行跳过，按扩展名分档。"""
    stripped = line.lstrip()
    if stripped.startswith("#") or stripped.startswith("//"):
        return
    if "http://" in line or "https://" in line:
        return
    ext = os.path.splitext(path)[1].lower()
    if ext in (".py", ".js"):
        if QUOTED_MSYS.search(line):
            out.append((path, lineno, "P1", "MSYS 路径前缀（应改盘符形态 C:/...）", line.strip()[:140]))
    elif ext in (".ps1", ".psm1"):
        if PS_ECHO_Q.search(line):
            out.append((path, lineno, "P2", "PowerShell echo $?（$? 是布尔，不能当退出码）", line.strip()[:140]))
        # P3 只对 .ps1/.psm1 生效：Set-Content 在 .py/.js 里只能是字符串或文档，
        # 永远不可能被执行 ⇒ 对非 ps 文件判定必然误报（2026-11-30 实测：本文件
        # docstring、正则定义、消息串三处被自己判红）。
        if PS_WRITE.search(line):
            out.append((path, lineno, "P3", "ps 写文件 cmdlet（文本写入应走 open() 或 Write 工具）", line.strip()[:140]))


def check(path):
    out = []
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            for lineno, line in enumerate(fh, 1):
                _check_line(path, lineno, line, out)
    except OSError:
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", nargs="+", default=["scripts"])
    ap.add_argument("--out", default="")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--min-scanned", type=int, default=300,
                    help="扫描文件数下限；低于判为扫描面塌陷并退出码 2（局部扫描请显式给 0）")
    args = ap.parse_args()

    files = list(iter_files(args.scan))

    # 扫描面守卫（v1.1·2026-11-24）：`violations=0` 与「一个文件都没扫到」在输出上完全一样。
    # 根路径写错 / 目录改名 ⇒ 静默报「零违规」，比误报更危险（会被当作清洁证明）。
    if args.min_scanned and len(files) < args.min_scanned:
        print("FAIL  扫描文件数 %d 低于下限 %d，疑似 --scan 路径失效；判定结果不可信。"
              % (len(files), args.min_scanned))
        print("  实际扫描根: %s" % " ".join(args.scan))
        print("  处置：① 确认这些路径存在且含 .py/.js/.ps1/.psm1 文件；"
              "② 局部扫描属预期场景时显式加 --min-scanned 0")
        return 2

    hits = []
    for f in files:
        hits.extend(check(f))
    for path, lineno, rule, msg, raw in hits:
        print("VIOLATION %s:%d [%s] %s\n    %s" % (path, lineno, rule, msg, raw))
    print("scanned=%d violations=%d" % (len(files), len(hits)))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"scanned": len(files),
                       "violations": [{"file": p, "line": loc, "rule": r, "msg": m, "raw": w}
                                      for p, loc, r, m, w in hits]},
                      fh, ensure_ascii=False, indent=1)
    if args.strict and hits:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
