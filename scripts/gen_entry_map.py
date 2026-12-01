#!/usr/bin/env python3
"""scripts/ 入口分类索引生成器（S-4 方案 B · W1373）。

为什么需要：scripts/ 下 200+ 个脚本，只有 76 个挂在交付门禁里，其余靠 CI workflow、
git 钩子、其他脚本或文档命令触发。新人（或新会话）打开目录只看得到文件名，看不出
「谁在调它、改了要不要跑门禁」。本工具生成 scripts/ENTRY-MAP.md，按入口类型分类。

为什么是索引而不是物理分层（S-4 方案 A 已评估否决）：移动位置只改坐标、不增信息，
却要动 344 处引用（Makefile 26 处 / tests 119 文件 / docs 17 文件 / 脚本互调 182 文件），
漏一处不报错、表现为「那一段没跑」。索引直接回答原问题，且它本身就是将来若真做 A 的迁移清单。

数据源（五类强入口）：
  1. 门禁：verify_delivery.py 里的 Gate(script="<name>") 注册
  2. CI：.github/workflows/*.yml（与 build_entry_map 同一扫描口径，直接复用其 collect_entries）
  3. 钩子：.githooks/*（在版）或 .git/hooks/*
  4. 脚本互调：scripts/ 下其他脚本正文中出现本脚本文件名（含 subprocess 调用、import 注释等）
  5. 文档指令：docs/ 与根级治理文档中出现的 scripts/<name> 路径
     排除 archive/、CHANGELOG.md、scripts/output/ 与本文件自身 —— 它们是历史与产物，
     纳入会把几乎全部脚本都标成「文档指令」，信号消失。

第 4 类不可省：只按前 3 + 文档归类时，实测有 73 个脚本落到「无入口」，其中大量是
`check_*.py`——它们是**被其他门禁脚本调起的子检查**，标成「无入口/一次性」是错误结论。

归类优先级（每个脚本只进一类，避免重复计数）：
  门禁 > CI > 钩子 > 脚本互调 > 文档指令 > 无入口

确定性：输出不含时间戳，同一输入必得同一字节。故 `--check` 可作陈旧性判据（不一致 exit 1）。

用法：
  py -3 scripts/gen_entry_map.py                  # 生成 ENTRY-MAP.md 与 output/entry-map.json
  py -3 scripts/gen_entry_map.py --check          # 只比对不写；过期或产物缺失 exit 1
  py -3 scripts/gen_entry_map.py --min-scripts 100  # 产量守卫（缺省 100，0 = 关闭）

退出码：0 成功/一致；1 --check 发现过期；2 产量守卫失败（不写任何产物）。
"""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_entry_map  # noqa: E402  （同目录，复用其扫描口径）

MD_PATH = os.path.join("scripts", "ENTRY-MAP.md")
JSON_PATH = os.path.join("scripts", "output", "entry-map.json")

GATE_RE = re.compile(r'script="([^"\s]+\.(?:py|js))"')
REF_RE = re.compile(r"(scripts/[\w./-]+\.(?:py|js))")
# 裸文件名（用于「脚本互调」）：`foo.py` / `scripts/foo.py` 都能命中（不含斜杠，故只取到末段）
NAME_RE = re.compile(r"([\w.-]+\.(?:py|js))")
# 导入形态：`import x` / `import x as y` / `from scripts import x` —— 这些行里没有 ".py" 字样，
# 只靠 NAME_RE 会整体漏掉（实测 tests/ 多用 `import batch_cascade as bc` 这种写法）。
IMPORT_LINE_RE = re.compile(r"^\s*(?:from\s+([\w.]+)\s+)?import\s+(.+?)(?:\s+#.*)?$")


def _import_modules(line: str) -> set:
    """从 import 语句里取候选模块名（只取末段，如 a.b.c → c）。"""
    m = IMPORT_LINE_RE.match(line)
    if not m:
        return set()
    raw = " ".join(x for x in (m.group(1), m.group(2)) if x)
    return {t.split(".")[-1] for t in re.findall(r"[\w.]+", raw) if t}


# 强引用上下文：同一行里出现执行语义才算「真调用」（见 script_refs 说明）
STRONG_CTX = re.compile(r"scripts/|\bimport\b|\bfrom\b|subprocess|Popen|runpy|check_output|exec\(")

# 文档扫描面：根级治理文档 + docs/ 全量；显式排除历史与产物
ROOT_DOCS = ("AGENTS.md", "CLAUDE.md", "HANDOVER.md", "STRUCTURE.md",
             "README.md", "DESIGN.md", "pitfalls.md")
DOC_EXCLUDE_PREFIX = ("archive/", "scripts/output/", "docs/11-方案报告/")

CAT_ORDER = ("gate", "ci", "hook", "make", "script", "test", "doc", "none")
CAT_LABEL = {
    "gate": "挂门禁",
    "ci": "CI 独立",
    "hook": "钩子",
    "make": "Makefile 目标",
    "script": "脚本互调",
    "test": "单测覆盖",
    "doc": "文档指令",
    "none": "无入口",
}
CAT_MEANING = {
    "gate": "由 verify_delivery.py 注册，跑交付门禁即执行；**改它必须先跑 `--scope docs`**",
    "ci": "由 .github/workflows 调用、未挂门禁，push 时在 CI 执行",
    "hook": "由 git 钩子调用、且未挂门禁",
    "make": "无门禁/CI/钩子入口，由 Makefile 目标触发（人工 `make <目标>`）",
    "script": "无门禁/CI/钩子/Makefile 入口，由 scripts/ 下其他脚本调起（子检查、辅助工具）",
    "test": "无门禁/CI/钩子/脚本调用，但 tests/ 有单测引用（第 42 槽测试面）；跑 pytest 时执行",
    "doc": "只在文档里出现，靠文档中的命令人工触发",
    "none": "五类入口都没命中：多为一次性/取证脚本，也可能是漏登记的入口——**不要直接删，先确认**",
}


def _find_root(start: str) -> str:
    """向上找仓库根（pytest.ini 或 .git）。禁用固定层数（同族缺陷见 build_entry_map）。"""
    cur = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(cur, "pytest.ini")) or os.path.isdir(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(start)
        cur = parent


ROOT = _find_root(os.path.dirname(os.path.abspath(__file__)))


def gate_scripts(root: str) -> dict:
    """verify_delivery.py 里注册的门禁脚本 → 注册次数（同一脚本可挂多槽）。"""
    p = os.path.join(root, "scripts", "verify_delivery.py")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8", errors="ignore") as fh:
        text = fh.read()
    return dict(collections.Counter(GATE_RE.findall(text)))


def _read_lines(path):
    """读文件为行列表（含行尾）；OSError 返回 None（W1387 拍平三站共用·行为不变）。"""
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            return fh.readlines()
    except OSError:
        return None


def _line_script_hits(line, known, me=None):
    """单行命中脚本集合（W1387 拆出·行为不变）：NAME_RE 直接命中 + import 模块扩展名命中。

    me 传入时从结果剔除自身（脚本互调不算「被自己调用」）；test_refs 场景传 None 不影响。
    """
    hits = set(NAME_RE.findall(line)) & known
    for mod in _import_modules(line):
        for ext in (".py", ".js"):
            if mod + ext in known:
                hits.add(mod + ext)
    hits.discard(me)
    return hits


def script_refs(root: str) -> dict:
    """scripts/ 下脚本 → {strong:set, weak:set} 引用它的其他脚本。

    强弱分流（与 build_entry_map 同思路）：命中的行里还带 `scripts/` 路径、`import`、
    `subprocess`/`Popen`/`exec`/`runpy` 等执行语义 ⇒ strong（真调用）；只在注释或
    说明文字里出现裸文件名 ⇒ weak。**只有 strong 才判「脚本互调」**——否则一条注释
    提及就能把死脚本洗成「被调用」，正是本索引要避免的错误结论。
    """
    on_disk = sorted(
        {os.path.basename(p) for p in glob.glob(os.path.join(root, "scripts", "*.py"))
         + glob.glob(os.path.join(root, "scripts", "*.js"))}
    )
    known = set(on_disk)
    out = collections.defaultdict(lambda: {"strong": set(), "weak": set()})
    for p in glob.glob(os.path.join(root, "scripts", "*.py")) + glob.glob(os.path.join(root, "scripts", "*.js")):
        me = os.path.basename(p)
        lines = _read_lines(p)
        if lines is None:
            continue
        for line in lines:
            for tok in _line_script_hits(line, known, me):
                key = "strong" if STRONG_CTX.search(line) else "weak"
                out[tok][key].add(me)
    return {k: {"strong": sorted(v["strong"]), "weak": sorted(v["weak"])} for k, v in out.items()}


def make_refs(root: str) -> dict:
    """Makefile 目标引用的脚本 → {name: [目标名]}（目标名取该行所属 make 规则）。

    不加这一类会把「只由 make 目标调用」的脚本误报成无引用——实测 ledger_mutation_test.py
    与 release.py 就属此类（Makefile 的 ledger / release 目标）。
    """
    p = os.path.join(root, "Makefile")
    out = collections.defaultdict(set)
    if not os.path.exists(p):
        return {}
    target = "(顶层)"
    for raw in open(p, encoding="utf-8", errors="ignore"):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        # 目标行形如 `release: ## 说明`；用 (?![:=]) 排除 `VAR := ...` 变量赋值。
        # 注意：配方行以 tab 开头（不能当注释跳过，否则脚本全部漏掉）。
        m = re.match(r"^([\w.-]+)\s*:(?![:=])", line)
        if m:
            target = m.group(1)
        for tok in re.findall(r"([\w./-]+\.(?:py|js))", line):
            out[os.path.basename(tok)].add(target)
    return {k: sorted(v) for k, v in out.items()}


def test_refs(root: str) -> dict:
    """tests/ 下引用了哪些脚本 → {name: [测试文件名]}。只认强引用（同 script_refs 判据）。

    单独成类的原因：第 42 槽（脚本覆盖判据）把「有单测」视为正式入口之一，
    只按门禁/CI/钩子/脚本/文档归类时，会把「有单测但没别处调」的脚本误报成无引用。
    """
    known = {os.path.basename(p) for p in glob.glob(os.path.join(root, "scripts", "*.py"))
             + glob.glob(os.path.join(root, "scripts", "*.js"))}
    out = collections.defaultdict(set)
    for p in glob.glob(os.path.join(root, "tests", "**", "*.py"), recursive=True):
        me = "tests/" + os.path.relpath(p, os.path.join(root, "tests")).replace("\\", "/")
        lines = _read_lines(p)
        if lines is None:
            continue
        for line in lines:
            if not STRONG_CTX.search(line):
                continue
            for tok in _line_script_hits(line, known):
                out[tok].add(me)
    return {k: sorted(v) for k, v in out.items()}


def doc_refs(root: str) -> dict:
    """文档中出现的 scripts/<name> → 提及该脚本的文档相对路径列表（排序、去重）。

    W1387 根修②：docs 扫描以 **git 已跟踪** 为准——原实现磁盘 glob 会把本机未跟踪的
    个人文档（如 docs/S4-学术投稿/·个人面·不在铁律 8 清单但永不入库）计入 ⇒ 提交的
    映射含 CI 干净检出没有的条目 ⇒ 两机判定必失配（W1387 实证：入口索引 JSON 侧
    1 FAIL）。两机确定性 = git ls-files 为唯一事实源（与 W1387 根修①钩子只读
    .githooks/ 同纪律：映射不得含机器态）。
    """
    out = collections.defaultdict(set)
    paths = [p for p in ROOT_DOCS if os.path.exists(os.path.join(root, p))]
    tracked = None
    # W1387 ②修正（W1388 实证）：`-z` 必须跟在 ls-files 之后——放在子命令前会被当成
    # git 顶层选项 rc=129 ⇒ 静默 fail-open 回磁盘口径 ⇒ 本机未跟踪面混进映射（S4 实证）。
    r = subprocess.run(
        ["git", "-C", root, "-c", "core.quotepath=false", "ls-files", "-z", "--", "docs"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if r.returncode == 0:
        # 真仓库 ⇒ 两机确定性口径（git 已跟踪为唯一事实源）。
        tracked = set()
        for name in (r.stdout or "").split("\0"):
            name = name.replace("\\", "/")
            if name.endswith(".md"):
                tracked.add(name)
    # 非 git 环境（单测假根）⇒ tracked=None 回退磁盘口径，保持测试 hermetic；
    # git 失败在真仓库不存在（preflight 五检前置），不构成判定面。
    for p in glob.glob(os.path.join(root, "docs", "**", "*.md"), recursive=True):
        rel = os.path.relpath(p, root).replace("\\", "/")
        if tracked is not None and rel not in tracked:
            continue
        paths.append(p)
    for p in paths:
        rel = os.path.relpath(p, root).replace("\\", "/")
        if rel.startswith(DOC_EXCLUDE_PREFIX) or rel == MD_PATH.replace("\\", "/"):
            continue
        lines = _read_lines(p)
        if lines is None:
            continue
        for line in lines:
            for m in REF_RE.finditer(line):
                out[m.group(1)].add(rel)
    return {k: sorted(v) for k, v in out.items()}


def classify(root: str):
    """返回 (rows, stats, total)。row: {script, cat, gate_slots, ci[], hook[], by_script[], docs[]}。"""
    gates = gate_scripts(root)
    entries = build_entry_map.collect_entries(root)
    inner = script_refs(root)
    tests_ = test_refs(root)
    makes = make_refs(root)
    docs = doc_refs(root)

    by_script = collections.defaultdict(lambda: {"ci": [], "hook": []})
    for e in entries:
        s = e["script"]
        if not s.startswith("scripts/"):
            continue  # 跳过 "(.githooks)" 这类 meta 行
        name = os.path.basename(s)
        if e["kind"] == "workflow":
            by_script[name]["ci"].append(e["entry"])
        elif e["kind"] == "hook":
            by_script[name]["hook"].append("hook:" + e["entry"].split(":", 1)[-1])

    on_disk = sorted(
        {os.path.basename(p) for p in glob.glob(os.path.join(root, "scripts", "*.py"))
         + glob.glob(os.path.join(root, "scripts", "*.js"))}
    )

    rows = []
    for name in on_disk:
        info = by_script.get(name, {"ci": [], "hook": []})
        cited = docs.get("scripts/" + name, [])
        ref = inner.get(name, {"strong": [], "weak": []})
        inners = ref["strong"]
        covered = tests_.get(name, [])
        mks = makes.get(name, [])
        if name in gates:
            cat = "gate"
        elif info["ci"]:
            cat = "ci"
        elif info["hook"]:
            cat = "hook"
        elif mks:
            cat = "make"
        elif inners:
            cat = "script"
        elif covered:
            cat = "test"
        elif cited:
            cat = "doc"
        else:
            cat = "none"
        rows.append({
            "script": "scripts/" + name,
            "cat": cat,
            "gate_slots": gates.get(name, 0),
            "ci": sorted(set(info["ci"])),
            "hook": sorted(set(info["hook"])),
            "by_script": inners,
            "make": mks,
            "tests": covered,
            "weak_refs": ref["weak"],
            "docs": cited,
        })

    stats = collections.Counter(r["cat"] for r in rows)
    return rows, stats, len(on_disk)


def _short(items, fmt="`%s`", cap=2):
    head = "、".join(fmt % x for x in items[:cap])
    return head + ("（另 %d 处）" % (len(items) - cap) if len(items) > cap else "")


def _src(r) -> str:
    """一行展示入口来源（只列该脚本所属类别对应的入口，其余类别不混入）。"""
    cat = r["cat"]
    if cat == "gate":
        n = r["gate_slots"]
        return "verify_delivery.py" + ("（%d 槽）" % n if n > 1 else "")
    if cat == "ci":
        return _short(r["ci"])
    if cat == "hook":
        return _short(r["hook"])
    if cat == "make":
        return "make " + _short(r["make"])
    if cat == "script":
        return _short(r["by_script"])
    if cat == "test":
        return _short(r["tests"])
    if cat == "doc":
        return _short(r["docs"])
    return "—"


def render(rows, stats, total: int) -> str:
    L = []
    L.append("# scripts/ 入口分类索引（自动生成）")
    L.append("")
    L.append("> 本文件由 `scripts/gen_entry_map.py` 生成，**勿手改**——改脚本后重跑生成器。")
    L.append("> 重新生成：`py -3 scripts/gen_entry_map.py`　｜　校验是否过期：`py -3 scripts/gen_entry_map.py --check`")
    L.append(">")
    L.append("> 数据源：`verify_delivery.py` 的 `Gate(script=…)` 注册 · `.github/workflows/*.yml` · `.githooks/*` · "
             "`Makefile` 目标 · `scripts/` 内其他脚本正文中的文件名引用 · `tests/` 单测引用 · "
             "`docs/` 与根级治理文档中的 `scripts/<name>`（"
             "排除 `archive/`、`CHANGELOG.md`、`scripts/output/`）。")
    L.append(">")
    L.append("> 归类规则：每个脚本只进一类，优先级 **门禁 > CI > 钩子 > Makefile > 脚本互调 > 单测覆盖 > 文档指令 > 无入口**；"
             "所以「CI 独立」= 有 CI 调用但没挂门禁，「钩子」= 钩子调用但没挂门禁。"
             "统计面：`scripts/*.py` 与 `*.js` 共 **%d** 个。" % total)
    L.append("")
    L.append("## 摘要")
    L.append("")
    L.append("| 类别 | 脚本数 | 含义 |")
    L.append("|---|---:|---|")
    for c in CAT_ORDER:
        L.append("| %s | %d | %s |" % (CAT_LABEL[c], stats.get(c, 0), CAT_MEANING[c]))
    L.append("")
    L.append("### 口径与局限（读表前必看）")
    L.append("")
    L.append("- **统计面**：仅 `scripts/*.py` 与 `scripts/*.js`。子目录 `scripts/guardrails/`、`scripts/output/` 不在内。")
    L.append("- **未纳入的入口**：`.pre-commit-config.yaml`（其引用项均已在门禁/钩子中）、`package.json`（本仓无）、`site/` 下的 js。")
    L.append("- **「脚本互调」「单测覆盖」的判据**：同一行内同时出现文件名与执行语义（`scripts/` 路径 / `import` / "
             "`subprocess` / `Popen` / `runpy` / `exec(`）；只有注释提及的记入 JSON 的 `weak_refs`，不进正表。")
    L.append("- **本表不判断「是否仍在用」**：`无入口` 只是「七个入口面都没有痕迹」，不等于可删——"
             "先 `git log -1 -- <路径>` 看最近改动与提交消息。")
    L.append("- **入口来源只列本类**：一个脚本可能同时被 CI 与文档调用，按优先级只显示命中的最高类别；"
             "完整多入口数据见 `scripts/output/entry-map.json` 的 `ci`/`hook`/`make`/`tests`/`docs` 字段。")
    L.append("")
    for c in CAT_ORDER:
        group = [r for r in rows if r["cat"] == c]
        L.append("## %s（%d）" % (CAT_LABEL[c], len(group)))
        L.append("")
        if not group:
            # 空段不留白：说明为什么空（如钩子调的脚本都已挂门禁 ⇒ 按优先级归入门禁）
            shadowed = [r for r in rows if (r["hook"] if c == "hook" else r["ci"] if c == "ci" else []) ]
            if c == "hook" and shadowed:
                L.append("（空）钩子当前调用的脚本均已挂门禁，按优先级归入「挂门禁」：%s。"
                         % "、".join("`%s`" % r["script"] for r in shadowed))
            elif c == "ci" and shadowed:
                L.append("（空）CI 调用的脚本均已挂门禁，按优先级归入「挂门禁」。")
            else:
                L.append("（空）本类别当前没有脚本命中。")
            L.append("")
            continue
        if c == "none":
            L.append("> 五类入口均未命中。多数是一次性/取证脚本，也可能是漏登记的入口——"
                     "**不要按本表直接删**，先用 `git log -1 -- <路径>` 看它最近被谁改。")
            L.append("")
            weak = [r for r in group if r["weak_refs"]]
            hard = [r for r in group if not r["weak_refs"]]
            if hard:
                L.append("**完全无引用（%d）**——各入口面与 `scripts/`、`tests/` 内均无痕迹：" % len(hard))
                L.append("")
                L.append("、".join("`%s`" % r["script"] for r in hard))
                L.append("")
            if weak:
                L.append("**仅被提及、无调用语义（%d）**——只在其他脚本的注释/说明里出现，"
                         "按 STRONG_CTX 判据不算调用：" % len(weak))
                L.append("")
                L.append("、".join("`%s`" % r["script"] for r in weak))
                L.append("")
            continue
        L.append("| 脚本 | 入口来源 |")
        L.append("|---|---|")
        for r in group:
            L.append("| `%s` | %s |" % (r["script"], _src(r)))
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--check", action="store_true", help="只比对不写；过期 exit 1")
    ap.add_argument("--min-scripts", type=int, default=100,
                    help="脚本总数下限；低于判为扫描面失效并 exit 2 且不写产物（0 = 关闭）")
    args = ap.parse_args()
    root = os.path.abspath(args.root)

    rows, stats, total = classify(root)

    # 产量守卫：扫描面失效（ROOT 指错、glob 路径变）时会静默产出空表
    if args.min_scripts and total < args.min_scripts:
        print("FAIL  扫描到 %d 个脚本，低于下限 %d，疑似 ROOT/glob 失效；未写出产物。"
              % (total, args.min_scripts))
        print("  处置：① 确认 --root 与 scripts/*.py 是否存在；② 确属正常缩减则加 --min-scripts %d" % max(1, total))
        return 2
    if stats.get("gate", 0) == 0:
        print("FAIL  门禁注册数 0：GATE_RE 未匹配 verify_delivery.py 的 Gate(script=…)，分类将全部失真；"
              "未写出产物。")
        print("  处置：确认 Gate 构造参数仍为 script=\"…\" 关键字形态。")
        return 2

    md = render(rows, stats, total)
    payload = {
        "source": "gen_entry_map.py",
        "total_scripts": total,
        "by_category": {c: stats.get(c, 0) for c in CAT_ORDER},
        "rows": [{"script": r["script"], "cat": r["cat"], "gate_slots": r["gate_slots"],
                  "ci": r["ci"], "hook": r["hook"], "by_script": r["by_script"], "make": r["make"], "tests": r["tests"], "weak_refs": r["weak_refs"], "docs": r["docs"]}
                 for r in rows],
    }
    js = json.dumps(payload, ensure_ascii=False, indent=1) + "\n"

    md_abs, js_abs = os.path.join(root, MD_PATH), os.path.join(root, JSON_PATH)
    if args.check:
        stale = []
        for path, want in ((md_abs, md), (js_abs, js)):
            if not os.path.exists(path):
                stale.append((path, "缺失"))
            elif open(path, encoding="utf-8").read() != want:
                stale.append((path, "内容过期"))
        if stale:
            print("FAIL  入口索引已过期：")
            for p, why in stale:
                print("  %s  %s" % (why, os.path.relpath(p, root).replace("\\", "/")))
            print("  处置：py -3 scripts/gen_entry_map.py")
            # 与其余门禁同形：末行为汇总行（供 verify_delivery 严格段取 ok 详情 / 人工速读）
            print("---- 入口索引门禁：%d FAIL / %d 脚本 ----" % (len(stale), total))
            return 1
        print("OK    入口索引与实况一致（%d 脚本）" % total)
        print("---- 入口索引门禁：0 FAIL / %d 脚本 ----" % total)
        return 0

    os.makedirs(os.path.dirname(js_abs), exist_ok=True)
    with open(md_abs, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md)
    with open(js_abs, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(js)
    print("total=%d  " % total + "  ".join("%s=%d" % (CAT_LABEL[c], stats.get(c, 0)) for c in CAT_ORDER))
    print("out=%s  %s" % (MD_PATH.replace("\\", "/"), JSON_PATH.replace("\\", "/")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
