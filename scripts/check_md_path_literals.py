#!/usr/bin/env python3
"""check_md_path_literals.py — 权威面 md 散文路径字面存在性门禁（W1573 挂第 89 槽）。

## 沿革：为什么挂这条槽

W1542/W1544 瘦身批的「断链改写」靠人工改写散文中的路径提及，漏网 2 处（HANDOVER §零 死指针、
STRUCTURE 报告复盘层旧描述）⇒ W1561 全量补扫实测现役 md 死路径字面 112 目标/143 处（权威面
6 处实缺陷，含根 README 直指不存在的原文全文 txt）⇒ W1567 T22 权威面归零后按「同类二犯转
检查」铁律挂槽（L-34 清偿·方案 §10.1/§10.5）。lint_links 只覆盖 markdown 链接形态，本槽
补的就是「散文中的路径字面」这一盲域。

## 检查口径

- 扫描域（权威面）：根权威 md（README*/STRUCTURE/AGENTS/DESIGN/CONTRIBUTING/SECURITY/CLAUDE）
  + docs/00-导读 + docs/agent（含 archive-criteria 正本）+ docs/10-方法论沉淀。
- 匹配形态：`docs|source|assets|dataset|modernization|packaging|mcp-server/...<仓库扩展名>`
  的路径字面，且磁盘不存在 → 记 FAIL。前面带 `/`（URL 片段）或 `archive/`（W1544 声明惯例
  指针）的命中不判。
- 豁免文件：CHANGELOG.md / TODOS.md / docs/00-导读/W批次编号对账表.md / docs/00-导读/遗留总账.md
  ——历史登记行与证据引用行属合法历史记录（L-34 口径），不判。
- 豁免形态补（W1578）：命中 .gitignore 的路径字面放行——声明「本地产物不入仓」的引用
  （如 DRL真循环.md 对 drl-r1-findings.md 的引用）语义诚实，且 CI 无本地文件时
  磁盘存在性判定必然误报，故按 check-ignore 口径豁免。
- 清算入账面：docs/11-方案报告/ 与 docs/01-06 内容面等不在本槽域（报告引史与内容面 source_refs
  语义另案）。

## 用法

    python scripts/check_md_path_literals.py             # 门禁模式（--gate 等价）
    python scripts/check_md_path_literals.py --gate      # 同上（verify_delivery 调用形态）
    python scripts/check_md_path_literals.py --self-test # 注入式自测（不触仓库）

退出码：0 全过；1 有残留（gate 模式打印 FAIL 行）；2 参数/环境错（fail-closed）。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 根层 md 豁免（仅历史登记/证据引用面）——根权威面（README*/STRUCTURE/AGENTS/DESIGN 等）
# 是本槽的被扫对象而非豁免对象（W1573 首版把被扫面错写成豁免面·自测负样本揪出）
AUTH_ROOT_FILES_EXEMPT = {
    "CHANGELOG.md", "TODOS.md", "HANDOVER.md",  # 历史登记行/在途行引用·L-34 口径豁免
}
AUTH_DIRS = [
    os.path.join("docs", "00-导读"),
    os.path.join("docs", "agent"),
    os.path.join("docs", "10-方法论沉淀"),
]
AUTH_DIR_EXEMPT = {
    "docs/00-导读/W批次编号对账表.md",
    "docs/00-导读/遗留总账.md",
    # W1577：坑表叙事=历史教训记录（同 CHANGELOG 性质·正文引用旧脚本路径属叙事不判）
    "docs/agent/archive-criteria/pitfalls-topics/cascade-changelog.md",
    "docs/agent/archive-criteria/pitfalls-topics/css-visual.md",
    "docs/agent/archive-criteria/pitfalls-topics/data-trust.md",
    "docs/agent/archive-criteria/pitfalls-topics/flow-collab.md",
    "docs/agent/archive-criteria/pitfalls-topics/git-concurrency.md",
    "docs/agent/archive-criteria/pitfalls-topics/js-csp-runtime.md",
    # W1577：E1 铁律=历史事故记录表；归档分卷=退役机制手册（同叙事豁免）
    "docs/10-方法论沉淀/E1铁律.md",
    "docs/10-方法论沉淀/归档分卷维护手册.md",
}

# 路径字面：仓库相对形态 + 仓库扩展名；(?<!archive/) 豁免声明惯例指针，(?<!/) 豁免 URL 片段
# W1577（L-37 清偿）：前缀补 scripts/site（权威面散文引用脚本/站点文件同为路径字面）
# W1578：modernization/brand 为用户令本地排除件（.git/info/exclude·不入仓）——引用属
# 本地产物指针，磁盘判定在 CI 必误报，故整前缀豁免（同 archive/ 声明惯例精神）。
LOCAL_ONLY_PREFIX = "modernization/brand/"
PATH_RE = re.compile(
    r"(?<!archive/)(?<!/)((?:docs|source|assets|dataset|modernization|packaging|mcp-server|scripts|site)"
    r"/[A-Za-z0-9\u4e00-\u9fff._/\-]+\.(?:md|py|json|js|html|txt|yml|yaml|jsonld|webmanifest|xml|csv))"
)


def iter_auth_files(root):
    """产出 (相对路径, 绝对路径)：权威面全部待扫 md 文件。"""
    base = os.path.join(root) if root else "."
    for fn in sorted(os.listdir(base)):
        fp = os.path.join(base, fn)
        if fn.endswith(".md") and fn not in AUTH_ROOT_FILES_EXEMPT and os.path.isfile(fp):
            yield fn.replace("\\", "/"), fp
    for d in AUTH_DIRS:
        dp = os.path.join(base, d)
        for dirpath, dirnames, filenames in os.walk(dp):
            dirnames[:] = [x for x in dirnames if x != "__pycache__"]
            for fn in sorted(filenames):
                if not fn.endswith(".md"):
                    continue
                fp = os.path.join(dirpath, fn)
                rel = os.path.relpath(fp, base).replace("\\", "/")
                if rel in AUTH_DIR_EXEMPT:
                    continue
                yield rel, fp


def scan_tree(root):
    """扫描权威面：返回 (残留列表 [(字面, 出处 rel:line)], 扫描文件数)。"""
    hits = []
    count = 0
    for rel, fp in iter_auth_files(root):
        count += 1
        try:
            text = open(fp, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for m in PATH_RE.findall(line):
                if m.startswith(LOCAL_ONLY_PREFIX):
                    continue
                if not exists_cs(root, m):
                    hits.append((m, f"{rel}:{i}"))
    return hits, count

_dirs_cache = {}

def _listdir_cs(dirpath):
    """目录 listings 缓存（供大小写敏感存在性判定）。"""
    key = os.path.normcase(dirpath)
    if key not in _dirs_cache:
        try:
            _dirs_cache[key] = os.listdir(dirpath)
        except OSError:
            _dirs_cache[key] = None
    return _dirs_cache[key]

def exists_cs(root, relpath):
    """大小写敏感存在性判定（W1228 陷阱：Windows os.path.exists 放行大小写错写）。"""
    cur = root
    for seg in relpath.replace("/", os.sep).split(os.sep):
        listing = _listdir_cs(cur)
        if listing is None or seg not in listing:
            return False
        cur = os.path.join(cur, seg)
    return os.path.isfile(cur)


def git_ignored(root, literals):
    """check-ignore 批量过滤：声明本地产物（.gitignore 命中）的引用放行（W1578）。"""
    if not literals:
        return set()
    try:
        r = subprocess.run(
            ["git", "-C", root, "check-ignore", "--stdin"],
            input=os.linesep.join(literals), capture_output=True, text=True, timeout=60,
        )
        return set(x for x in r.stdout.splitlines() if x.strip())
    except (OSError, subprocess.TimeoutExpired):
        return set()  # git 不可用时 fail-closed：不豁免，按原判据走


def run_gate(root=ROOT):
    hits, count = scan_tree(root)
    literals = [h[0] for h in hits]
    ignored = git_ignored(root, literals)
    kept = []
    for item in hits:
        if item[0] not in ignored:
            kept.append(item)
    hits = kept
    print(f"---- 第 89 门禁 md 路径字面：残留 {len(hits)}（扫描 {count} 文件）----")
    for lit, src in hits[:20]:
        print(f"FAIL  {lit}  <- {src}")
    if len(hits) > 20:
        print(f"FAIL  ...（其余 {len(hits) - 20} 处略）")
    return 1 if hits else 0


def self_test():
    """注入式自测：合成最小权威面树——死路径必红、archive 前缀与 URL 片段必放行。"""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "docs", "00-导读"), exist_ok=True)
        real_target = os.path.join(tmp, "docs", "00-导读", "真文件.md")
        with open(real_target, "w", encoding="utf-8") as fh:
            fh.write("# 真\n")
        with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as fh:
            fh.write(
            "# 根\n"
            "- 死路径：docs/00-导读/不存在.md\n"
            "- 声明惯例：archive/docs/旧档.md\n"
            "- URL 片段：https://github.com/x/y/blob/main/docs/真文件.md\n"
        )
        hits, count = scan_tree(tmp)
        lits = [h[0] for h in hits]
        if count < 1 or lits != ["docs/00-导读/不存在.md"]:
            print(f"FAIL 自测不符：count={count} hits={lits}")
            return 1
        print("OK 自测通过：死路径必红 / archive 前缀与 URL 片段放行")
        return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="权威面 md 散文路径字面存在性门禁")
    ap.add_argument("--gate", action="store_true", help="门禁模式（与默认等价）")
    ap.add_argument("--self-test", action="store_true", help="注入式自测（不触仓库）")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.gate or True:
        if args.self_test and args.gate:
            print("FAIL --gate 与 --self-test 互斥")
            return 2
        return run_gate(ROOT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
