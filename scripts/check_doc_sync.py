#!/usr/bin/env python3
"""文档口径体检 doc-sync（第 31 门禁 · W663）——代码/提交是真值源，文档当前态声明是派生物。

移植自 GateKeeper / 千问大赛仓 doc-sync 机制（W663 经验移植批；D2 裁决：对账表登记即豁免）。
四类窄句式白名单（宁窄勿误，防误伤历史叙述——历史段/方案档/复盘档一律不进扫描面）：
  C1 README 抬头「当前版本 vX（日期）**： W###」 ≡ CHANGELOG 顶段三元组
  C2 交接文档头链链首「- **vX W###」 ≡ CHANGELOG 顶段（v + W）
  C3 AGENTS §4.2 门禁清单最高编号 == verify_delivery.py 实况最高槽位
     C4 提交-版段对账：近 15 条 commit subject 中的 W### ⊆ CHANGELOG 版段集合 ∪ 对账表登记行；
     认领行强制（W720）：CHANGELOG 现役段 W 号须有对账表「表格行」——预留豁免 bullet 不算认领；
     C4-e 级联清单强校验（W722）：pre-commit staged ⊇ 当批 _cascade_files 清单（无清单 NOTE·staged 空不适用）；
     C4-f 文件清单入库对账（W723）：现役段「文件」行路径 ⊆ HEAD 树 且 无工作树残留（W537③ 清偿·手工件唯一防线·缺行 NOTE）；
          W906 三态：残留为「他方批次登记行纯追加」（| WNNN 形态·零删改）时降 NOTE——并行在途非漏 add（W904 实录）
  C5 聚合数字对账（W703 建·W704 实体化）：18 式高危聚合句式 × 现役叙述面（README/STRUCTURE/AGENTS/项目说明全文 +
     CHANGELOG 仅「全站页数口径」块行）vs scripts/output/stats.json（scripts/stats.py 磁盘实算·实体化 tracked）；
     C5b 数字实体标记：<!--stats:KEY--> 前置数字 == stats.json[KEY].value（键未登记=fail-closed；
          W830 扩展面：docs/11-方案报告 现役报告 *.md（W830-W900 根层·W901 起递归）+ pytest.ini
          亦入标记对账——只跑标记、
          不跑句式白名单与 C5c 裸数字（辅助叙述面宁窄勿误）；计划方案/ 子目录刻意除外：计划件为
          时点快照，其引用的基线数字随批次冻结（同 CHANGELOG 历史段纪律·禁回溯改写），由计划自身的
          「聚合数字当批现测」条款在开工批复核（T04 AC-07 34/35 vs 现役 37 实例））；
     C5c 裸聚合数字：标记/句式覆盖外的 N[页项篇个类] 判红（W904 收口——W703 起步策略的终态·74 处清零后转；
          实体化加 <!--stats:KEY--> 或豁免：整行 EXEMPT_MARK 前缀 / 命中后置紧跟 EXEMPT_MARK·W904 新增只豁免该命中）；
     C5d stats 实算对账（W718）：scripts/stats.py --check（stats.json vs 磁盘实算）零差异——
     「检查过零差异」有机器背书，漂移未刷新（漏跑 --w）当场 FAIL（W715 实例的防线）；
     基线/首跑等时点值靠句式表设计豁免（不进句式形态），新聚合量须先登记 stats.py META 键表
  C6 版本行 desc 分隔符体检（W841）：README / STRUCTURE / 项目说明三处「当前批次」版本行的 desc 段
     禁含 · ； —。缺口来源——batch_cascade.precheck() 早已 fail-closed 禁这些字符，但只管「走
     batch_cascade 的 spec」；W826 的段是手工写入的（无 _w826_spec.json），precheck 从未被调用，
     于是 desc 里的「·」把三处锚点正则（·A1-A6 / —A1-A6 / ·详细变更见）全部顶掉，此后任何批
     都级联不了。版本行是 desc 的唯一落点，扫它就把手工路径一并闭上。文档非空但版本行形态不识别
     按 FAIL 计（形态变更会让本支静默失效）。
豁免：行级 <!--doc-sync:exempt 原因-->；.git/shallow 存在时 C4 跳过（pre-commit 本地为主执行点）。
用法：--check（默认）只读校验，0 FAIL 才过；--self-test 注入式负样本 35 例（纯合成输入·C5e 读数面亦注入·不读磁盘·不改真实文件）；
     --json 供 CI 消费。本脚本绝不修改任何文件。
"""

import glob
import json
import os
import re
import subprocess
import sys

from doc_areas import BOARD_KEY_NAMES, board_count_mismatches  # W1110（P-3 L2）：C10 复算式共享单一事实源

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

RE_CHANGELOG_TOP = re.compile(
    r"^###\s+(?:v(\d+\.\d+\.\d+)|W(\d+))（([^）]*)）：\s*(?:W(\d+))?", re.M
)  # W711 双形态：历史 vX.Y.Z（date）：W### / 新段 W###（date）：标题
RE_CHANGELOG_SECT = re.compile(
    r"^###\s+(?:v\d+\.\d+\.\d+（[^）]*）：\s*W(\d+)|W(\d+)（[^）]*）：)", re.M
)  # wnum = g1(历史) or g2(新)
RE_README_HEAD = re.compile(
    r"当前(?:版本\s*v\d+\.\d+\.\d+|批次\s*W(\d+))（([^）]+)）\*\*：\s*(?:W(\d+))?", re.M
)  # wnum = g1(新·批次后) or g3(历史·冒号后)
RE_JIAOJIE_HEAD = re.compile(r"^-\s*\*\*(?:v\d+\.\d+\.\d+\s+)?W(\d+)", re.M)  # W711 双形态（ver 可选·wnum 捕获）
RE_AGENTS_ITEM = re.compile(r"^(\d+)\.\s\*\*", re.M)
RE_VERIFY_SLOT = re.compile(r"第\s*(\d+)\s*(?:槽|门禁)")
RE_COMMIT_W = re.compile(r"(?<![A-Za-z0-9])[Ww](\d{3,4})(?!\d)")
RE_TABLE_ROW_W = re.compile(r"^\|\s*W(\d{3,4})\s*\|", re.M)
RE_TABLE_DEFER = re.compile(r"^-\s*\*\*((?:W\d{3,4})(?:\s*/\s*W\d{3,4})*)\*\*", re.M)
RE_STATS_PATTERNS = [  # (正则, (键...), 语境词[None=无·小写包含判定]) —— 键值与 scripts/output/stats.json 对账
    (re.compile(r"HTML 共 (\d+) 页"), ("html_total",), None),
    (
        re.compile(r"site/data (\d+) \+ site/en (\d+) \+ site 根 (\d+) \+ site/reader (\d+)"),
        ("site_data_html", "site_en_html", "site_root_html", "site_reader_html"),
        None,
    ),
    (re.compile(r"CSP 覆盖 (\d+) 页"), ("csp_covered",), None),
    (re.compile(r"(\d+) 页哈希 0 漂移"), ("csp_covered",), None),
    (re.compile(r"扫 (\d+) 文件"), ("scan_files",), None),
    (re.compile(r"(\d+) 页扫描"), ("seo_scanned",), "seo"),
    (re.compile(r"扫 (\d+) 页"), ("seo_scanned",), "seo"),
    (re.compile(r"同步 (\d+) 页"), ("inline_css_pages",), None),
    (re.compile(r"(\d+) 个[^，。）]*?可视化页"), ("visualization_pages",), None),
    (re.compile(r"(\d+) 可视化页"), ("visualization_pages",), None),
    (re.compile(r"(\d+) 项自动化门禁"), ("gate_count",), None),
    (re.compile(r"共 (\d+) 篇"), ("a1_a6_docs",), None),
    (re.compile(r"已建 (\d+) 篇"), ("methodology_docs",), "方法论"),
    (re.compile(r"(\d+) 个 JSON 文件"), ("json_count",), None),
    (re.compile(r"site/data/ 共 (\d+) 个 HTML"), ("site_data_html",), None),
    (re.compile(r"A-AH (\d+) 类"), ("script_classes",), None),
    (re.compile(r"按 (\d+) 类组织"), ("script_classes",), None),
    (re.compile(r"(\d+) 类子目录全建"), ("script_classes",), None),
]
RE_CHANGELOG_SCOPE = re.compile(r"^> \*\*全站页数口径\*\*.*$", re.M)  # CHANGELOG 扫描域=口径块行
RE_FILE_LIST_LINE = re.compile(r"^> - \*\*文件\*\*：(.+)$", re.M)  # W723 C4-f：四件套「文件」行
RE_BATCH_REGISTRY_ROW = re.compile(r"^\| W\d{3,4} ")  # W906 C4-f 三态：他方批次登记行形态
# W1014：git status 的合法状态位组合（X=索引态·Y=工作树态）——用于 -z 模式下严格判别
# 「带状态位的脏件记录」与「rename/copy 的 old path 记录（无状态位前缀）」。
_GIT_STATUS_CODES = frozenset(
    c1 + c2
    for c1 in (" ", "M", "A", "D", "R", "C", "U", "?", "!")
    for c2 in (" ", "M", "A", "D", "R", "C", "U", "?", "!")
)
RE_FILE_TOKEN = re.compile(
    r"^(?:CHANGELOG|README|STRUCTURE|AGENTS|CLAUDE|CONTRIBUTING|CITATION)\.cff?$"
    r"|.+\.(?:py|js|mjs|cjs|ts|tsx|jsx|md|json|jsonl|cff|txt|html|css|xml|yml|yaml|toml|ini|cfg|sh|ps1|csv|svg|example)$"
)  # 路径 token 判定：根级治理文件白名单 或 带已知后缀（含 / 的子目录路径）
# W813 扩面：原正则只认 .py/.js/.mjs/.md/.json/.cff/.txt/.html/.css/.xml/.yml，
# .ts/.tsx/.cjs/.jsonl/.yaml/.toml/.ini/.cfg/.sh/.ps1/.csv/.svg/.example 全部被**静默滤除**——
# 而滤除即「不被校验」：W808 声明 34 项，C4-f 实际只认 5 项（丢弃 29 项·全是 .ts/.tsx），
# 于是「手工件漏 add」这条防线在 W808 这类前端批上等于不存在。
# 实证（负样本对照）：同一漏 add 形态，.py 被判红、.ts 只出 NOTE 静默放行。
# 覆盖面判据：凡仓内实际存在且会被手工编辑的文本类文件，其后缀都须在列；
# 二进制资产（.png/.woff2/.ttf 等）不列——「文件」行本就只登记手工编辑件。
RE_STATS_MARK = re.compile(
    r"(\d+)\s*[页项篇个类]?\s*<!--stats:([a-z_0-9]+)-->"
)  # W704 数字实体标记（紧贴/句尾双形态·key 后置·渲染隐藏）
RE_BARE_AGG = re.compile(
    r"(?<![A-Za-z])\d+\s*(?:页|项|篇|个|类)"
)  # C5c 裸聚合数字（W704 起步·W904 起判红；W904 补词边界——「S1 项目/A2 个人随笔」类编号假阳性实证·字母后邻数字不计）
C5_DOC_NAMES = {
    "readme": "README.md",
    "structure": "STRUCTURE.md",
    "agents": "AGENTS.md",
    "xiangmu": "项目说明.md",
    "contributing": "CONTRIBUTING.md",
    "koujing": "统计口径说明.md",
}  # W713 补 CONTRIBUTING（第 27 门禁叙述面已含·C5 面对齐）；W769 补统计口径说明（自称「唯一口径来源」却不在扫描域·W760 F-9 实证）

# C6 版本行 desc 分隔符体检（W841）——手工写段绕过 batch_cascade.precheck 的兜底。
# 缺口实证：batch_cascade.precheck() 早已 fail-closed 禁 desc 含 · ； —，但那只覆盖「走 batch_cascade 的 spec」；
# W826 的段是**手工写入**的（output 下仅三个 _w826_*.py 审计脚本·无 _w826_spec.json），precheck 从未被调用，
# 于是 desc 里的「·」把三处版本行锚点正则（·A1-A6 / —A1-A6 / ·详细变更见）全部顶掉，
# 之后任何批都级联不了（W827 施工时撞上，改 · 为 、后十面断言立过）。
# 版本行是 desc 的唯一落点，扫它就把手工路径一并闭上——这是 precheck 之外必须有的第二道。
# 形态： (输入键, 显示名, 版本行正则·捕获组 1 为 desc 起至行尾, 尾锚点元组)
C6_SURFACES = (
    ("readme", "README.md", re.compile(r"^>\s*\*\*当前批次\s*W\d+（[^）]*）\*\*：(.+)$", re.M), ("·A1-A6",)),
    ("structure", "STRUCTURE.md", re.compile(r"^>\s*当前批次：W\d+（[^）]*）—\s*(.+)$", re.M), ("—A1-A6",)),
    ("xiangmu", "项目说明.md", re.compile(r"^>\s*当前批次\s*W\d+（[^）]*）：(.+)$", re.M), ("·详细变更见",)),
)
C6_BANNED_SEPS = ("·", "；", "—")  # 与 batch_cascade.precheck 的 desc 黑名单同口径（双源一致性由本支兜底）


def _foreign_append_only(paths):
    """W906：判定哪些 dirty 文件的未暂存改动是「他方批次登记行的纯追加」。

    口径：`git diff -- <path>` 正文行中零「-」行，且全部非空「+」行 strip 后匹配
    RE_BATCH_REGISTRY_ROW（台账认领行「| WNNN 」形态）。只认纯追加——他方在位
    编辑（改状态列等）含删改行，仍属真残留照旧判红。git 探测不可用（None）时该
    文件不计入（判据保守回退原 FAIL 语义·fail-closed 方向）。
    """
    out = set()
    for p in paths:
        lines = _git_output_lines(["diff", "--", p], strip=False)
        if lines is None:
            continue
        adds, dels = [], 0
        for ln in lines:
            if ln.startswith("---") or ln.startswith("+++"):
                continue
            if ln.startswith("-"):
                dels += 1
            elif ln.startswith("+"):
                adds.append(ln[1:].strip())
        if dels == 0 and adds and all(RE_BATCH_REGISTRY_ROW.match(a) for a in adds):
            out.add(p)
    return out


def c5b_extra_surfaces():
    """W830：C5b 实体标记对账扩展面（只跑标记·不跑句式与裸数字·宁窄勿误）。

    ① pytest.ini：头注 collected 计数实体化——原 602 字面量无任何对账，W830 审查实证其已漂移至 770；
    ② docs/11-方案报告/**/*.md 递归（W901 起随目录分区改递归·W830-W900 为根层非递归 glob）：
       现役报告自称「当前态盘点」，其 stats 实体标记须随 stats.json 活——W830 审查实证系统架构方案
       report_docs=30 过期（现役 37）却无门禁兜底；W900 目录分区把带标记件移入子目录后根层 glob
       失明（披露于 W900 段），W901 经用户批准改递归恢复覆盖。
    **计划方案/ 子目录刻意除外**：计划件是时点快照，其引用的基线数字随批次冻结（同 CHANGELOG 历史段
    纪律·禁回溯改写），由计划自身的「聚合数字当批现测」条款在开工批复核（T04 AC-07 34/35 实例；
    W901 实测该子目录 8 件带冻结 stats 标记·入面即假红·除外条款随递归化原样保留）。
    """
    paths = [
        os.path.join(ROOT, "pytest.ini"),
        os.path.join(ROOT, "site", "index.html"),
    ]  # W913：站点聚合数字失真面（B-W855-01·772 篇漂移实证）纳入标记对账
    paths.append(
        os.path.join(ROOT, "docs", "agent", "gates.md")
    )  # W1050：gates.md 判据文本含 stats 标记（第 3 槽「当前 N=…」）——W1048 实证 615 旧值滞留（sweep 覆盖缺口·不修复则旧值漂移必重演）
    paths += sorted(
        p
        for p in glob.glob(os.path.join(ROOT, "docs", "11-方案报告", "**", "*.md"), recursive=True)
        if os.sep + "计划方案" + os.sep not in p
    )
    # W1215：坑位计数链生成器化三面（pitfalls.md **不入本面**——其正文含历史示例标记
    # （E-195「615<!--stats:a1_a6_docs-->」实证叙述）·整文件扫必假红，段头改由 C5e
    # 声明↔实测对拍 + stats 窄域 sweep（仅段头行）双网兜住）
    paths.append(os.path.join(ROOT, "HANDOVER.md"))  # 坑位总数两处 + a4_docs 等实体标记
    paths.append(os.path.join(ROOT, ".agent", "skills", "puti-shouye", "SKILL.md"))  # 坑位总数两处
    paths.append(os.path.join(ROOT, "docs", "agent", "pitfalls.md"))  # 跳转壳坑位总数一处
    return paths


EXEMPT_MARK = "<!--doc-sync:exempt"
ARCHIVE_CHANGELOGS = sorted(glob.glob(os.path.join(ROOT, "archive", "docs", "CHANGELOG-ARCHIVE*.md")))
# W1150：台账归档件（archive_ledger_rows.py 迁出行落此）——C4 登记集须并入（镜像 W1014
# CHANGELOG 归档注入先例），否则腾窗迁走的行号一旦被近期提交 subject 引用即假红
# （W1150 实证：腾窗迁出 W1085 行后，W1147 两条提交信息里的 W1085 判「未登记」）。
ARCHIVE_LEDGER = os.path.join(ROOT, "archive", "docs", "W批次编号对账表-ARCHIVE.md")
# W1145 根修：W995 按 W 段把 tier2 拆成 CHANGELOG-ARCHIVE-tier2-W400-W559.md 等分册，
# 原读取面只列两个主档 ⇒ 分册里的版段（如 W492）对 C4 不可见 ⇒ 提交信息提到即误判「未登记」。
# 改为通配全部分册（集合语义·顺序无关），并补 2 例回归锁。
ARCHIVE_TABLES = sorted(glob.glob(os.path.join(ROOT, "archive", "docs", "W批次编号对账表*.md")))
# W1151 根修：台账腾窗（W960 立窗·archive_ledger_rows --apply 迁最老行入归档表）与 C4 登记
# 集合只读现役表互搏——W1147 批为满足 C4 重建 W1085 行，下批腾窗依法迁走后 C4 又红
# （W1151 实证：747ed75e/26e446a7 提交信息提 W1085 ⇒ 2 FAIL）。登记面正本 = 现役表 ∪ 归档表
# ⇒ C4 注册集合读两面（同 W1145 CHANGELOG 侧 T5 同型根修）；「未登记必红」语义不变
# （真未登记号两面皆无·仍判红），补回归锁。


def changelog_top(text):
    """现役顶段 → (date, wnum)。W711 方案 D：新段 wnum 在「### W###」处、历史段在「：W###」处。"""
    m = RE_CHANGELOG_TOP.search(text)
    if not m:
        return None
    return (m.group(3), int(m.group(2) or m.group(4)))


def changelog_section_ws(text):
    out = set()
    for a, b in RE_CHANGELOG_SECT.findall(text):
        out.add(a or b)  # 字符串契约（C4 的 RE_COMMIT_W 提取物为字符串）
    return out


def table_registered_ws(text):
    ws = set(RE_TABLE_ROW_W.findall(text))
    for m in RE_TABLE_DEFER.finditer(text):
        ws |= set(RE_COMMIT_W.findall(m.group(1)))
    return ws


def agents_gate_list_max(agents_text):
    """W1279 兼容形态：旧结构（§4.2 摘要）按原解析；地图结构（无 4.2）返回 None——
    调用方 _check_c3_agents_slots 已改为声明面 = gates.md（W1279 重锚）。"""
    m = re.search(r"### 4\.2[^\n]*\n(.*?)### 4\.3", agents_text, re.S)
    if not m:
        return None
    nums = [int(x) for x in RE_AGENTS_ITEM.findall(m.group(1))]
    return max(nums) if nums else None


def gates_gate_list_max(gates_text):
    """W1279：声明面 = gates.md 门禁条目 max（RE_AGENTS_ITEM 同 41 槽形态）。"""
    nums = [int(x) for x in RE_AGENTS_ITEM.findall(gates_text)]
    return max(nums) if nums else None


def verify_slot_max(verify_src):
    nums = [int(x) for x in RE_VERIFY_SLOT.findall(verify_src)]
    return max(nums) if nums else None


def file_list_paths(changelog, wnum):
    """W723 C4-f：解析现役段「文件」行的 repo 相对路径清单（W537③ 清偿）。
    token 按分隔符切分+剥全角括号注释；非路径 token（描述词）滤除。段缺失/行缺失返回 (None, [])。"""
    seg = re.search(rf"^### W{wnum:03d}（.*?(?=^### |\Z)", changelog, re.M | re.S)
    if not seg:
        return None, []
    m = RE_FILE_LIST_LINE.search(seg.group(0))
    if not m:
        return None, []
    out = []
    for tok in re.split(r"[、；;，,\s]+", m.group(1)):
        tok = re.sub(r"（[^）\n\r]*）", "", tok).strip("·。")
        if tok and RE_FILE_TOKEN.match(tok):
            out.append(tok)
    return True, out


def stats_value(stats, key):
    """stats.json 实体形态（W704 {value,...}）兼容平面值（W703 过渡）。"""
    e = stats.get(key)
    return e.get("value") if isinstance(e, dict) else e


def line_has_exempt(text, match):
    line_start = text.rfind("\n", 0, match.start()) + 1
    line_end = text.find("\n", match.end())
    if line_end == -1:
        line_end = len(text)
    return EXEMPT_MARK in text[line_start:line_end]


# W1306 C4-g：台账 hash 历史链有效性（治「压缩推送把原 commit 挤出历史链 ⇒ 台账 hash 悬空」复发）
# 判定口径：**必须**用 `git rev-list HEAD`（历史链上的全量 sha）做前缀匹配，**不得**用
# `git rev-parse --verify`（那只查对象库存在性 ⇒ 被压缩掉的 commit 仍在库里 ⇒ **假阳性**）。
# 存量豁免：已知悬空行登记在 `docs/00-导读/遗留总账.md`「存量豁免基线」节 ⇒ 基线内 NOTE、
# 基线外 FAIL（与第 80/82 槽同款「存量基线 + 基线外新增」口径 ⇒ 判据上线即红是设计失败）。
LEDGER_MAIN = os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md")
LEDGER_DEBT = os.path.join(ROOT, "docs", "00-导读", "遗留总账.md")
RE_LEDGER_HASH_REF = re.compile(r"^\| W(\d{3,4}) \| ([0-9a-f]{7,40}) \|", re.M)
RE_LEDGER_ROW = re.compile(r"^\| W\d{3,4} \|")
RE_DEBT_ITEM = re.compile(r"^\| \*\*L-\d+\*\*", re.M)


def _read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return ""


def parse_ledger_hash_refs(text):
    """从台账文本提取 (W号, hash) 对。

    hash 列定位：**相对状态格**（hash = 状态格 - 2），与 preflight_check 同款 doctrine
    （主题列含裸竖线致行右移时仍能定位正确）；状态格取**从左往右第一个**含收官/在途词的格。
    """
    out = []
    for line in text.splitlines():
        if not RE_LEDGER_ROW.match(line):
            continue
        cells = line.split("|")
        s_idx = -1
        for i in range(1, len(cells)):
            if re.search(r"(已收官|已闭环|在途|进行中)", cells[i]):
                s_idx = i
                break
        if s_idx < 3:
            continue
        h = cells[s_idx - 2].strip()
        if not re.fullmatch(r"[0-9a-f]{7,40}", h):
            continue
        out.append((cells[1].strip(), h))
    return out


def eval_ledger_hash_refs(refs, ancestors, baseline):
    """refs=[(w, hash)]·ancestors=set(全量 sha)·baseline=set(W号·存量豁免)⇒ (issues, notes)"""
    issues, notes = [], []
    cache = {}

    def prefixes(length):
        if length not in cache:
            cache[length] = {a[:length] for a in ancestors}
        return cache[length]

    for w, h in refs:
        if h.lower() in prefixes(len(h)):
            continue
        if w in baseline:
            notes.append("C4-g: 台账 %s 的 hash %s 不在历史链上（存量豁免·遗留总账基线登记）" % (w, h))
        else:
            issues.append(
                "C4-g: 台账 %s 的 hash %s 不在 main 历史链上（压缩/改写后失效·"
                "须改指承载 commit；确属存量则登记遗留总账「存量豁免基线」）" % (w, h)
            )
    return issues, notes


def _git_ancestors():
    try:
        out = subprocess.run(
            ["git", "rev-list", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=180
        )
        if out.returncode != 0:
            return None
        return set(out.stdout.split())
    except Exception:
        return None


def _check_c4g_ledger_hash_refs(inp, issues, notes):
    """C4-g：台账 hash 须真在 main 历史链上（--is-ancestor 口径·存量豁免见遗留总账）。"""
    text = _read_text(LEDGER_MAIN)
    if not text:
        return
    ancestors = _git_ancestors()
    if ancestors is None:
        issues.append("C4-g: 无法取得 git rev-list HEAD（git 调用失败）⇒ 本支 fail-closed 拒绝通过")
        return
    baseline = {"W" + w for w, _h in RE_LEDGER_HASH_REF.findall(_read_text(LEDGER_DEBT))}
    refs = parse_ledger_hash_refs(text)
    i, n = eval_ledger_hash_refs(refs, ancestors, baseline)
    issues.extend(i)
    notes.extend(n)


def _check_c4h_audit_p2_registered(inp, issues, notes):
    """C4-h：对抗审查的 P2 级发现必须**编号化登记**进遗留总账（防「只在报告/聊天里说」的滚动队列复发）。"""
    changelog = inp.get("changelog") or ""
    m = re.search(r"^### W\d{3,4}（.*?(?=^### |\Z)", changelog, re.M | re.S)
    if not m:
        return
    seg = m.group(0)
    if "P2" not in seg:
        return
    debt = _read_text(LEDGER_DEBT)
    if not debt:
        issues.append("C4-h: 现役段含 P2 级审查发现，但读不到遗留总账 ⇒ 本支 fail-closed 拒绝通过")
        return
    head = debt.split("## 二、")[0] if "## 二、" in debt else debt
    if not RE_DEBT_ITEM.search(head):
        issues.append(
            "C4-h: 现役段含 P2 级审查发现，但遗留总账「未清偿项」区无编号化登记（L-xx）"
            "——P2 不得只留在报告/聊天里（须入账可批量清零）"
        )


def _check_c6_version_desc_seps(inp, issues, notes):
    """C6：三处版本行的 desc 段禁含分隔符（W841）。

    为什么要有这一支：batch_cascade.precheck() 早就 fail-closed 地禁 desc 含 · ； —，
    但那只管「走 batch_cascade 的 spec」；段一旦手工写入（W826 实证）就完全绕过 precheck。
    版本行是 desc 的唯一落点，扫它能把手工路径一并闭上。

    W1481 根修（L-25/J1 同源）：原实现各面 re.search **首条匹配**——README 开发者区的
    历史「当前批次」行会劫持锚点（现行版本行从未被查·恰是下一批级联锚点的唯一落点）。
    改为按 **现行 W**（CHANGELOG 顶段）定位版本行；无现行 W 行 ⇒ 形态未识别 fail-closed。
    CHANGELOG 顶段不可解析时本支直接让位（C1 已红·不重复计数）。

    fail-closed 口径：文档非空但现行 W 版本行形态不识别 → 报 FAIL（形态变更会让本支静默
    失效，这正是 W813 记过的「滤除即不被校验」同族）；文档为空 → 跳过（合成输入场景）。
    """
    _top = changelog_top(inp["changelog"])
    top_w = _top[1] if _top else None
    if top_w is None:
        return
    for key, name, pat, tails in C6_SURFACES:
        text = inp.get(key) or ""
        if not text.strip():
            continue
        m = None
        for _m in pat.finditer(text):
            _wm = re.search(r"当前批次[:：]?\s*W(\d+)", _m.group(0))
            if _wm and int(_wm.group(1)) == top_w:
                m = _m
                break
        if m is None:
            issues.append(
                "C6: %s 现行批次（W%d）版本行形态未识别——历史行占位或锚点漂移"
                "（期望「当前批次 W###（日期）」抬头·L-25 根修）" % (name, top_w)
            )
            continue
        raw = m.group(1)
        cut = len(raw)
        for t in tails:
            i = raw.find(t)
            if i != -1:
                cut = min(cut, i)
        desc = raw[:cut]
        hit = [s for s in C6_BANNED_SEPS if s in desc]
        if hit:
            issues.append(
                "C6: %s 版本行 desc 含分隔符「%s」——写入后会使下一批级联锚点正则失配"
                "（W826 实证：三处全断·任何批都无法落段）。改用「、」或空格分隔" % (name, "".join(hit))
            )


def _check_c7_homepage_showcase(inp, issues, notes):
    """C7：GitHub 仓库主页展示位断言（W889）。

    GitHub 查找 README 的优先级是 `.github/` > 根目录 > `docs/`——`.github/README.md`
    一旦存在即**抢占仓库主页展示位**，真实项目门面（根 README.md）永远上不了主页。
    W889 抓线上渲染 HTML 实证：主页渲染的是 `.github/` 目录导读（"这个目录装什么"），
    而非项目门面（在线体验/桌面版下载/内容规模）。
    故：根 README.md 在位时，`.github/README.md` 必须不存在。

    `docs/README.md` 在优先级链第三位：根 README.md 在位时它不抢位（不判红）；根 README.md
    若被删则它上位——记 NOTE 提示，不判红（本仓 `docs/README.md` 为 W779 生成物·超出本批处置范围）。
    """
    sc = inp.get("showcase")
    if not sc:
        return
    if sc.get("root_readme") and sc.get("github_readme"):
        issues.append(
            "C7: `.github/README.md` 存在且根 README.md 在位——GitHub 主页 README 优先级为"
            "`.github/` > 根目录 > `docs/`，该文件会抢占仓库主页展示位（真实门面永不上主页）。"
            "改名 `.github/README-internal.md` 或删除（社区解法·GitHub 讨论 #163997）"
        )
    if sc.get("docs_readme") and sc.get("root_readme"):
        notes.append(
            "C7: `docs/README.md` 处于优先级链第三位——根 README.md 在位时它不抢位；"
            "若根 README.md 被删则它上位，须同步处置"
        )


def evaluate(inp):
    """纯函数核对：inputs 为注入真值与文档文本的 dict，返回 (issues, notes)。

    issues 元素以 C1:/C2:/C3:/C4: 前缀定性，供 --self-test 断言。
    W730 重构：177 行单体拆为 C1-C5d 六个检查函数（见下方 _check_*）+ 本编排体。
    """
    issues, notes = [], []
    top = changelog_top(inp["changelog"])
    if not top:
        issues.append("C1: CHANGELOG 未解析出现役顶段（期望 ### W###（日期）：标题 或历史 ### vX.Y.Z（日期）：W###）")
        top = ("?", "?")
    date, wnum = top

    _check_c1_readme_head(inp, date, wnum, issues, notes)
    _check_c2_jiaojie_head(inp, wnum, issues, notes)
    _check_c3_agents_slots(inp, issues)
    _check_c4_commit_ledger(inp, issues, notes)
    _check_c5_aggregate_stats(inp, issues, notes)
    _check_c5d_stats_recheck(inp, issues)
    _check_c9_conflict_marks(inp, issues)
    _check_c10_stats_independent(inp, issues)
    _check_c6_version_desc_seps(inp, issues, notes)
    _check_c4g_ledger_hash_refs(inp, issues, notes)
    _check_c4h_audit_p2_registered(inp, issues, notes)
    _check_c7_homepage_showcase(inp, issues, notes)
    _check_c8_dup_long_lines(inp, issues, notes)
    return issues, notes


# ---- C8 治理文档同段重复（W1052·W1046 方案 G-01 落地）----
# 根因：W1048 诊断实证 AGENTS.md 铁律 14/15 整段双写（级联插入事故·必载层自带补丁痕迹），
# 既有门禁无一能拦（41 槽 check_agents_layers.py 查结构不查同段重复）。
# 窄判据防误报：仅扫治理权威面；strip 后整行全等、长度 ≥60（滤表格分隔行/短行/空行）、
# 行首非「|」（表格内容行）、非代码围栏内行，**相邻窗口（≤3 行）内**出现 ≥2 次即 FAIL——
# 「相邻」限定回归方案 G-01 语义：拦级联插入事故（整段贴两遍），放过跨章节合理引用
# （W1052 实证 HANDOVER 索引行跨 120 行的重复属结构性冗余另案，不在本判据射程）。
C8_MIN_LEN = 60
C8_WINDOW = 3
C8_FILES = (
    "AGENTS.md",
    "HANDOVER.md",
    os.path.join("docs", "agent", "gates.md"),
    "pitfalls.md",  # W1157 正本迁根（docs/agent/ 留跳转壳）
)


def _check_c8_dup_long_lines(inp, issues, notes):
    """C8：治理文档同段重复检测（W1052）。相邻窗口内 strip 后整行全等长行 ≥2 次即红。"""
    texts = inp.get("c8_texts") or {}
    for rel in C8_FILES:
        text = texts.get(rel)
        if not text:
            continue
        in_fence = False
        last_ln = {}  # 行文本 -> 上次出现的行号
        for no, raw in enumerate(text.splitlines(), 1):
            ln = raw.strip()
            if ln.startswith("```") or ln.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence or not ln or ln.startswith("|") or len(ln) < C8_MIN_LEN:
                continue
            prev = last_ln.get(ln)
            if prev is not None and no - prev <= C8_WINDOW:
                issues.append(
                    "C8: %s 同段重复（L%d 与 L%d 相隔 %d 行·%d 字符）：「%s…」——级联插入事故形态，保留一份"
                    % (rel, prev, no, no - prev, len(ln), ln[:40])
                )
            last_ln[ln] = no


def _check_c1_readme_head(inp, date, wnum, issues, notes):
    """C1：README 抬头 (W, date) == CHANGELOG 顶段（W711 双形态）。

    W1481 根修（L-25/J1·五次失明实证）：原实现 re.search **首条匹配**——README 开发者区的
    历史「当前批次」行（W1337 等五条·全部带豁免标记）永久占位 ⇒ C1 恒被豁免跳过，现行抬头
    从未被校验。改为收集全部「当前批次」匹配，按 **W 号定位现行行**（W == CHANGELOG 顶段）
    后校验日期；豁免只对**历史行**有意义——现行行无论是否带标记一律校验。三防线：
    ① 现行行缺失必红；② 历史行未豁免必红（README 维护契约禁批次速记·须豁免或迁出）；
    ③ 历史行豁免 → 放行（时点事实豁免语义不变）。
    """
    rows = []  # (wnum, date, exempt)
    for m1 in RE_README_HEAD.finditer(inp["readme"]):
        wn = int(m1.group(1) or m1.group(3) or 0)
        rows.append((wn, m1.group(2), line_has_exempt(inp["readme"], m1)))
    cur = [r for r in rows if r[0] == wnum]
    if not cur:
        issues.append(
            "C1: README 无现行批次抬头行（W%d）——历史行占位或抬头缺失"
            "（首条匹配已被历史豁免行劫持·L-25 根修）" % wnum
        )
    else:
        _wn, dt, _exempt = cur[0]
        if dt != date:
            issues.append(
                "C1: README 抬头（%s）W%d ≠ CHANGELOG 顶段（%s）W%d" % (dt, _wn, date, wnum)
            )
    stale = [(w, d) for w, d, ex in rows if w != wnum and not ex]
    if stale:
        issues.append(
            "C1: README 历史抬头行未豁免（%s）——README 禁批次速记（维护契约）"
            "须豁免或迁出（L-25 根修·复发守卫）" % "、".join("W%d" % w for w, _d in stale[:5])
        )


def _check_c2_jiaojie_head(inp, wnum, issues, notes):
    """C2：交接文档头链链首 W == CHANGELOG 顶段。W730 提取。"""
    m2 = RE_JIAOJIE_HEAD.search(inp["jiaojie"])
    if not m2:
        issues.append("C2: 交接文档未解析出头链链首「- **W###」")
    elif line_has_exempt(inp["jiaojie"], m2):
        notes.append("C2: 交接头链行带 doc-sync:exempt 豁免，跳过")
    elif int(m2.group(1)) != wnum:
        issues.append("C2: 交接头链 W%s ≠ CHANGELOG 顶段 W%s" % (m2.group(1), wnum))


def _check_c3_agents_slots(inp, issues):
    """C3：gates.md 门禁清单上限 == verify_delivery 实况最高槽位（W1279 重锚：声明面移 gates.md）。"""
    a_max = gates_gate_list_max(inp.get("gates_md") or inp["agents"])
    v_max = verify_slot_max(inp["verify_src"])
    if a_max is None or v_max is None:
        issues.append("C3: 解析失败（gates.md 清单=%s / verify 槽位=%s·fail-closed）" % (a_max, v_max))
    elif a_max != v_max:
        issues.append("C3: gates.md 门禁清单止于 %d，verify 实况最高槽位 %d（声明落后于代码实况）" % (a_max, v_max))


def _c4_registered_ws(inp):
    """C4 登记集合：CHANGELOG 段号 + 归档段号 + 对账表现役行 + 台账归档表行。

    W1150/W1151 并行同题双根修的合并形态：archive_ledger_text（W1150·单文件键·
    自测轨 T5b 注入面）∪ archive_tables_text（W1151·glob 键·容未来分册）——
    两键并集语义幂等，真实轨两键同源（同一归档文件）·双读无害。
    """
    reg = changelog_section_ws(inp["changelog"])
    # W1014 hermetic 修：归档登记文本经 inp 注入（真实轨 gather 读盘·自测轨注入空文本）。
    # 原实现在此处 open(ARCHIVE_CHANGELOGS) 直读磁盘，使「未登记 W 必红」负样本一旦被
    # CHANGELOG 瘦身批迁进归档（W777 由 4ab32ad1/W921 迁入）即从「未登记」变「已登记」，
    # T4 自测被内容迁移悄悄蚀坏、C4 可证伪性失效——判据的读取源不该与被测输入耦合。
    for text in inp.get("archive_changelogs_text", []):
        reg |= changelog_section_ws(text)
    reg |= table_registered_ws(inp["table"])
    # W1151：腾窗迁入归档表的登记行仍是登记面正本的一部分——只读现役表 ⇒ 腾窗批
    # （W960 窗口纪律）必然制造「已登记→不可见」假红（W1085 实证）。
    for text in inp.get("archive_tables_text", []):
        reg |= table_registered_ws(text)
    # W1150：台账归档行并入登记集（W1014 对称管线·见 ARCHIVE_LEDGER 注释）
    if inp.get("archive_ledger_text"):
        reg |= table_registered_ws(inp["archive_ledger_text"])
    return reg
def _c4_commit_ws_check(inp, reg, issues, notes=None):
    """C4：提交信息的**批次主张**须有 CHANGELOG 版段或对账表登记。

    W1235 根修（判据过宽·假红）：原实现把标题内**每一个** W 形态 token 都当批次主张，
    对未登记者一律判红。于是 `test_w266_…` 这类测试套件名、`_w1230_spec.json` 这类文件名
    片段、以及「+ w266 恒真断言修复」这类正文引用，都会被要求「有版段或有台账行」——
    而它们**永不会是批次**（W1234 提交标题当场踩中：w266 既无版段也无台账行 ⇒ 第 31 槽
    恒红，且无论怎么补都只能靠造一条假台账行「洗绿」，属最坏的那种迎合）。
    判据收窄到「标题首个 W 号」＝该提交所属批次的主张；其余 token 只记 NOTE（可见不阻断）。
    """
    for s in inp["subjects"]:
        s2 = re.sub(r"W\d{3,4}\s*[-–—]\s*W\d{3,4}", "", s)  # W711：区间形态（W001-W710 等）下限非实体号·剔除后再提取
        ws = RE_COMMIT_W.findall(s2)
        if not ws:
            continue
        if ws[0] not in reg:
            issues.append("C4: 提交「%s」的 W%s 无 CHANGELOG 版段且未在对账表登记" % (s[:60], ws[0]))
        extra = sorted({w for w in ws[1:] if w not in reg})
        if extra and notes is not None:
            notes.append(
                "C4: 提交「%s」正文提及未登记 W 号 %s（非批次主张·测试套件名/文件名片段常见·不判红）"
                % (s[:40], "/".join(extra))
            )
    # C4 认领行强制（W720·W719 流程遗漏根修）：现役段 W 号须有对账表「表格行」登记——
    # 预留豁免 bullet（- **WXXX**：现势下一自由号…）不算认领；此前 C4 只查 W 号在登记集合，
    # 两种形态不可区分，动工未先登记认领行不会被拦（W719 实证被豁免 bullet 救场）
def _c4_claim_row_check(inp, issues):
    """C4：现役段 W 号须有对账表「表格行」认领登记（W720）。"""
    top = changelog_top(inp["changelog"])
    if top and ("%03d" % top[1]) not in set(RE_TABLE_ROW_W.findall(inp["table"])):
        issues.append(
            "C4: CHANGELOG 现役段 W%03d 无对账表认领行（动工前须先在本表登记·预留豁免 bullet 不算认领·W719 流程遗漏实例）"
            % top[1]
        )
    # C4-e 级联清单强校验（W722·用户裁决 2A·W649 漏 add 族机械化）：最终提交树（HEAD 树 ∪ staged·
    # amend 补件场景 staged 仅含新增·本门禁自证修正）⊇ 当批级联清单；
    # 清单不存在→NOTE（手工级联批须自建清单·pitfalls git 类义务）；
    # staged 空（CI/普通跑）→本项不适用
def _c4_cascade_manifest_check(inp, issues, notes):
    """C4-e：级联清单强校验（W722）——清单文件须全部入提交树。"""
    staged = inp.get("staged") or []
    if staged:
        mf = inp.get("cascade_manifest")
        if mf is None:
            notes.append(
                "C4-e: 当批级联清单不存在（手工级联批须自建 scripts/output/_cascade_files_*.txt·pitfalls git 类义务）"
            )
        else:
            _tree = set(staged) | set(inp.get("head_tree") or [])
            _missing = [ln for ln in mf if ln and ln not in _tree]
            if _missing:
                issues.append(
                    "C4-e: %d 个级联面未入提交树（漏 add·W649）：/%s" % (len(_missing), "、/".join(_missing[:5]))
                )
    # C4-f 文件清单入库对账（W723·W537③ 八批旧账清偿·手工件漏 add 三犯根修）：
    # 现役段「文件」行的路径 token ⊆ HEAD 树 且 无工作树未提交残留——
    # 级联清单只列级联面，手工编辑件（脚本/文档）唯此防线（W721/W722 三处漏 add 实证）；
    # 缺「文件」行/无路径 token → NOTE（四件套缺件或形态不合规·起步策略，成文 pitfalls）
def _c4_file_entry_check(f, _tree2, _dirty, _foreign, issues, notes):
    """C4-f 单文件条目核对：入提交树 + 工作树残留（他方纯追加登记行豁免）。"""
    if f not in _tree2:
        issues.append("C4-f: 文件清单 %s 未入提交树（W537③·手工件漏 add 族）" % f)
    elif f in _dirty:
        if f in _foreign:
            notes.append(
                "C4-f: 文件清单 %s 工作树残留为并行批次登记行纯追加"
                "（他方在途·非漏 add·W906 三态——以 HEAD 为准不重做）" % f
            )
        else:
            issues.append("C4-f: 文件清单 %s 有工作树未提交残留（漏 add）" % f)
def _c4_file_list_check(inp, issues, notes):
    """C4-f：现役段「文件」行路径须入提交树且无工作树残留（W723）。"""
    top = changelog_top(inp["changelog"])
    if top:
        has_line, fl = file_list_paths(inp["changelog"], top[1])
        if has_line is None:
            notes.append("C4-f: 现役段缺「文件」行（四件套缺件·W723 起级联 precheck 强制）")
        elif not fl:
            notes.append("C4-f: 「文件」行无可解析路径 token（须写 repo 相对路径·见 pitfalls git 类）")
        else:
            _tree2 = set(inp.get("head_tree") or []) | set(inp.get("staged") or [])  # pre-commit 首提场景与 C4-e 同语义
            _dirty = set(inp.get("dirty") or [])
            _foreign = inp.get("foreign_append_only") or set()
            for f in fl:
                _c4_file_entry_check(f, _tree2, _dirty, _foreign, issues, notes)
def _check_c4_commit_ledger(inp, issues, notes):
    """C4：提交-版段对账 + 认领行强制（W720）+ 级联清单（C4-e·W722）+ 文件清单入库（C4-f·W723）。

    W730 提取：浅克隆早退（仅 NOTE）；对账表登记即豁免（D2）。
    """
    if inp.get("shallow"):
        notes.append("C4: 浅克隆环境（.git/shallow），提交对账跳过（pre-commit 本地为主执行点）")
        return
    reg = _c4_registered_ws(inp)
    _c4_commit_ws_check(inp, reg, issues, notes)
    _c4_claim_row_check(inp, issues)
    _c4_cascade_manifest_check(inp, issues, notes)
    _c4_file_list_check(inp, issues, notes)
def _check_stats_marker(m, where, stats, issues):
    """C5b 单标记对账（W830 提取：主叙述面与扩展面共用·判据一致防双源漂移）。"""
    key_name = m.group(2)
    want = stats_value(stats, key_name)
    got = int(m.group(1))
    if want is None:
        issues.append("C5b: %s 标记 <!--stats:%s--> 键未登记——先登记 scripts/stats.py META" % (where, key_name))
    elif got != want:
        issues.append(
            "C5b: %s 标记数字 %d ≠ stats.json %s=%s（跑 python scripts/stats.py --w <批号> 刷新）"
            % (where, got, key_name, want)
        )


def _c5_scan_lines(inp):
    """C5 扫描面：CHANGELOG 口径块 + 现役叙述面逐行。"""
    scans = [("CHANGELOG 口径块", ln) for ln in RE_CHANGELOG_SCOPE.findall(inp["changelog"])]
    for key in C5_DOC_NAMES:
        text = inp[key]
        if key == "agents":
            cut = text.find(chr(10) + "*本文件由")  # 版本脚注=历史沿革记录（W514 时点实况等）·不在扫描域
            if cut != -1:
                text = text[:cut]
        for i, ln in enumerate(text.splitlines(), 1):
            scans.append(("%s:%d" % (C5_DOC_NAMES[key], i), ln))
    return scans
def _c5_pattern_check(scans, stats, issues):
    """C5：句式白名单数字 vs stats.json 对账。"""
    for where, ln in scans:
        if EXEMPT_MARK in ln:
            continue
        for pat, keys, ctx in RE_STATS_PATTERNS:
            m = pat.search(ln)
            if not m or (ctx and ctx not in ln.lower()):
                continue
            for gi, key_name in enumerate(keys, 1):
                want = stats_value(stats, key_name)
                got = int(m.group(gi))
                if want is None:
                    issues.append(
                        "C5: stats.json 缺键 %s（%s 命中「%s」）——新聚合量须先登记 scripts/stats.py"
                        % (key_name, where, m.group(0))
                    )
                elif got != want:
                    issues.append(
                        "C5: %s「%s」=%d ≠ stats.json %s=%d（跑 python scripts/stats.py --w <批号> 刷新或修正文档）"
                        % (where, m.group(0), got, key_name, want)
                    )

    # C5b 数字实体标记对账（W704）：<!--stats:KEY--> 前置数字 == stats.json[KEY].value；键未登记 fail-closed
    # C5c 裸聚合数字（W904 起判红·W703「收敛后转 FAIL」终态；标记/句式覆盖位之外）
    # 豁免两形态：①整行前缀 EXEMPT_MARK（W704 起的行级豁免·跳过整行一切判定；W904 收紧为**行首**形态——
    #              原「行内含即整行跳」会吞掉后置豁免行上的标记对账·T30 负样本实证·现存零使用零迁移）
    #            ②命中后置豁免（W904 新增）：裸命中后紧跟（可隔空白）EXEMPT_MARK 只豁免该命中，
    #              行内其余判定（句式/标记对账）照跑——供「混排行」（如既有 stats 标记又含常量数字）精确豁免。
def _c5_bare_agg_check(scans, stats, issues):
    """C5c：裸聚合数字（W904 起判红）+ C5b 实体标记对账。"""
    bare_hits = []
    for where, ln in scans:
        if ln.lstrip().startswith(EXEMPT_MARK):
            continue
        covered = set()
        for pat, _keys, ctx in RE_STATS_PATTERNS:
            for m in pat.finditer(ln):
                if not ctx or ctx in ln.lower():
                    covered.update(range(m.start(), m.end()))
        for m in RE_STATS_MARK.finditer(ln):
            covered.update(range(m.start(), m.end()))
            _check_stats_marker(m, where, stats, issues)
        for m in RE_BARE_AGG.finditer(ln):
            if m.start() in covered:
                continue
            if ln[m.end() :].lstrip().startswith(EXEMPT_MARK):
                continue  # 后置精确豁免（W904）：只豁免本命中
            bare_hits.append("%s「%s」" % (where, m.group(0)))
    if bare_hits:
        issues.append(
            "C5c: 裸聚合数字 %d 处未实体化（W904 起判红——实体化加 <!--stats:KEY-->；豁免：整行或命中后置 "
            "<!--doc-sync:exempt-->·常量/历史时点/功能描述适用·前 20）：%s%s"
            % (len(bare_hits), "；".join(bare_hits[:20]), "…" if len(bare_hits) > 20 else "")
        )

    # W830 扩展面 C5b 标记对账（只标记·不句式·不裸数字·rationale 见 c5b_extra_surfaces docstring）
def _c5_extra_surfaces_check(inp, stats, issues):
    """W830 扩展面 C5b 标记对账（只标记·不句式·不裸数字）。"""
    for rel, text in (inp.get("reports_extra") or {}).items():
        for i, ln in enumerate(text.splitlines(), 1):
            if EXEMPT_MARK in ln:
                continue
            for m in RE_STATS_MARK.finditer(ln):
                _check_stats_marker(m, "%s:%d" % (rel, i), stats, issues)

    # C5e 坑表分项计数三向一致（W1025·W1024 实证）
    # 病根：坑表各主题标题写「（N 条）」、AGENTS 有总数与分项行、HANDOVER 有两处总数——
    # 四处全靠手改。实证 AGENTS 分项停在 25/25/15/10/28=109 长期无人核（总数声明已到 118），
    # 而 W1024 手算 118+4=121、实算为 122。此类「分项之和 vs 总数」偏差机器可查，不该靠人核。
# W1215：主题名 → stats 键（计数链生成器化单一事实源——pitfalls.md 段头 / AGENTS 分项行 /
# stats sweep 三处共用此映射；新增主题必须在此登记键名，缺键 = stats build 判红）
PITFALL_THEME_KEYS = {
    "CSS / 视觉渲染": "pitfalls_css",
    "JS / CSP / 运行时": "pitfalls_js",
    "git / 提交 / 并发": "pitfalls_git",
    "级联 / CHANGELOG": "pitfalls_cascade",
    "数据 / 内容可信度": "pitfalls_data",
    "流程 / 协作 / 取证": "pitfalls_flow",
}
# W1290：坑表正本按六主题**拆分为多文件**（用户批准的结构性方案·写窗按主题独立）。
# 正本文件在 docs/agent/pitfalls-topics/；仓库根 pitfalls.md 降级为**索引壳**（不含 `- **` 条目行）。
# 取数面收敛为**合并读取**：六文件各自带一段 `### <主题>（N 条）` 段头 ⇒ 合并后按 `^### ` 切分
# 仍切得出六段 ⇒ **既有解析逻辑零改动**（只换文本来源·语义等价）。
PITFALL_TOPIC_FILES = {
    "CSS / 视觉渲染": os.path.join("docs", "agent", "pitfalls-topics", "css-visual.md"),
    "JS / CSP / 运行时": os.path.join("docs", "agent", "pitfalls-topics", "js-csp-runtime.md"),
    "git / 提交 / 并发": os.path.join("docs", "agent", "pitfalls-topics", "git-concurrency.md"),
    "级联 / CHANGELOG": os.path.join("docs", "agent", "pitfalls-topics", "cascade-changelog.md"),
    "数据 / 内容可信度": os.path.join("docs", "agent", "pitfalls-topics", "data-trust.md"),
    "流程 / 协作 / 取证": os.path.join("docs", "agent", "pitfalls-topics", "flow-collab.md"),
}


def pitfall_topic_merged_text():
    """六主题正本合并文本（按主题顺序·段间空行分隔）——各读取面的唯一取数源。"""
    parts = []
    for _rel in PITFALL_TOPIC_FILES.values():
        with open(os.path.join(ROOT, _rel), encoding="utf-8") as _f:
            parts.append(_f.read())
    return "\n".join(parts)
# W1215：C5e 句式对账在**剥 stats 标记文本**上进行 ⇒ 既有句式与旧形态逐字兼容，
# 标记数字与实值的对齐由 sweep 自动跟随 + C5b 对账面负责（两网各司其职不重复）
RE_STAT_MARK_ANY = re.compile(r"<!--stats:[a-z_0-9]+-->")


def strip_stat_marks(text):
    """剥 stats 实体标记（供 C5e 句式对账·W1215·与 stats.py sweep 的窄域口径配套）。"""
    return RE_STAT_MARK_ANY.sub("", text)


def pitfall_theme_counts(inp=None):
    """坑表主题计数取数面（C5e 对账与 stats sweep 共用·W1215 生成器化·引用不复制）。

    返回 (declared, actual)：declared = 段头声明 {主题名: N}；actual = 实测 {主题名: N}。
    段头形态 `### <名>（N 条）`——N 可带 stats 标记（sweep 自动跟随后的形态·剥离后匹配）。
    """
    def _text(key, rel):
        if inp is not None and inp.get(key) is not None:
            return inp[key]
        with open(os.path.join(ROOT, rel), encoding="utf-8") as _f:
            return _f.read()

    # W1290：正本拆六主题文件 ⇒ 取数面改为「六主题合并文本」（注入路径仍优先用 inp 提供的文本，
    # 自测合成输入与旧单文件六段形态**同构**⇒ 既有解析逻辑与自测均不改）。
    if inp is not None and inp.get("pitfalls") is not None:
        _t = strip_stat_marks(inp["pitfalls"])
    else:
        _t = strip_stat_marks(pitfall_topic_merged_text())
    _declared, _actual = {}, {}
    for _seg in re.split(r"(?m)^### ", _t)[1:]:
        _head, _, _rest = _seg.partition("\n")
        _m = re.search(r"^(.*?)（(\d+) 条）", _head)
        if not _m:
            continue
        _name = _m.group(1).strip()
        _body = re.split(r"(?m)^## ", _rest)[0]
        _declared[_name] = int(_m.group(2))
        _actual[_name] = len([_l for _l in _body.split("\n") if _l.startswith("- **")])
    return _declared, _actual


def _c5e_pitfall_counts(issues):
    """C5e：坑表分项计数三向一致（W1025·W1044 补分项对拍）。

    **W1136 根修**：原实现直读磁盘（pitfalls.md / AGENTS.md / HANDOVER.md / SKILL.md）
    ⇒ 自测的合成输入无法覆盖它 ⇒ 真实文件一旦失配，T7「干净输入零误报」/ T9
    「行级豁免放行」必被污染（假红），且**读取源与被测输入耦合**（承 W1014 对
    _c4_registered_ws 的同类根修）⇒ 本函数**公开签名不变**并委托私有助手
    _c5e_pitfall_counts_injected（可注入文本·inp=None 时回退读盘）。
    """
    return _c5e_pitfall_counts_injected(None, issues)


def _c5e_pitfall_counts_injected(inp, issues):
    """C5e 主体（可注入文本·inp=None 时回退读盘·W1136 根修）。"""
    def _text(key, rel):
        if inp is not None and inp.get(key) is not None:
            return inp[key]
        with open(os.path.join(ROOT, rel), encoding="utf-8") as _f:
            return _f.read()

    try:
        _declared, _actual = pitfall_theme_counts(inp)  # W1215：取数面单一事实源（段头标记剥离内建）
        _sum_decl = sum(_declared.values())
        _sum_act = sum(_actual.values())
        for _k, _v in _declared.items():
            if _v != _actual.get(_k, 0):
                issues.append(
                    "C5e: 坑表主题「%s」声明 %d 条 ≠ 实测 %d 条（改完坑表须实算分项·W1024 实证）"
                    % (_k, _v, _actual.get(_k, 0))
                )
        if _sum_decl != _sum_act:
            issues.append("C5e: 坑表分项声明之和 %d ≠ 实测条目之和 %d" % (_sum_decl, _sum_act))
        # W1058：对账面补 SKILL.md 两处（W1051 ASM-09 已画出的 6 点清单此前只扫 2 类载体——
        # W1055/W1056 两次坑表 +1 均漏 SKILL 实证盲区；形态：L6「N 条·六主题」/ L65「N 条完整教训」）
        # W1215 补两盲区形态：AGENTS「完整 N 条见」/ HANDOVER「N 条坑·六主题」——
        # W1214 实证 321 漏改两处即此形态（既有 pattern 只锁「条坑位」/「（N 条·六主题）」两形态）；
        # 匹配统一在**剥标记文本**上进行（markers 由 sweep 自动跟随·句式与旧形态逐字兼容）
        for _key, _disp, _rel, _pat in (
            ("agents", "AGENTS.md", "AGENTS.md", r"(\d+) 条坑位"),
            ("agents", "AGENTS.md", "AGENTS.md", r"完整 (\d+) 条见"),
            ("jiaojie", "HANDOVER.md", "HANDOVER.md", r"（(\d+) 条·六主题）"),
            ("jiaojie", "HANDOVER.md", "HANDOVER.md", r"(\d+) 条坑·六主题"),
            ("skill", os.path.join(".agent", "skills", "puti-shouye", "SKILL.md"),
             os.path.join(".agent", "skills", "puti-shouye", "SKILL.md"), r"(\d+) 条·六主题"),
            ("skill", os.path.join(".agent", "skills", "puti-shouye", "SKILL.md"),
             os.path.join(".agent", "skills", "puti-shouye", "SKILL.md"), r"(\d+) 条完整教训"),
        ):
            for _mm in re.finditer(_pat, strip_stat_marks(_text(_key, _rel))):
                if int(_mm.group(1)) != _sum_act:
                    issues.append("C5e: %s 声明 %d 条 ≠ 坑表实测 %d 条" % (_disp, int(_mm.group(1)), _sum_act))
        # W1044 补：AGENTS §4.3 六主题**分项**逐项对拍（原只核总数 ⇒ 分项长期陈旧而门禁看不见·
        # W1043 审查实证：分项之和 123 ≠ 总数 133）。
        _a = strip_stat_marks(_text("agents", "AGENTS.md"))  # W1215：剥标记后匹配（分项行带 stats 标记）
        _seg = re.search(
            r"CSS / 视觉渲染（(\d+)）·JS / CSP / 运行时（(\d+)）·git / 提交 / 并发（(\d+)）"
            r"·级联 / CHANGELOG（(\d+)）·数据 / 内容可信度（(\d+)）·流程 / 协作 / 取证（(\d+)）",
            _a,
        )
        if not _seg:
            issues.append("C5e: AGENTS.md 六主题分项行不可解析（fail-closed）")
        else:
            _order = [
                "CSS / 视觉渲染",
                "JS / CSP / 运行时",
                "git / 提交 / 并发",
                "级联 / CHANGELOG",
                "数据 / 内容可信度",
                "流程 / 协作 / 取证",
            ]
            for _k, _num in zip(_order, _seg.groups(), strict=True):
                if int(_num) != _declared.get(_k, -1):
                    issues.append(
                        "C5e: AGENTS 分项「%s」声明 %s ≠ 坑表 %d 条（W1044 补分项对拍）"
                        % (_k, _num, _declared.get(_k, -1))
                    )
    except OSError as _e:
        issues.append("C5e: 坑表分项对账不可读（%s）——fail-closed" % _e)


def _check_c5_aggregate_stats(inp, issues, notes):
    """C5 聚合数字对账 + C5b 实体标记 + C5c 裸数字报告（W703/W704）。

    W730 提取：句式白名单 × 现役叙述面（README/STRUCTURE/AGENTS/项目说明/CONTRIBUTING +
    CHANGELOG 口径块）vs stats.json；标记键未登记/数字失配 fail-closed；裸聚合数字 W904 起判红。
    stats 缺失 fail-closed 早退（原 else 分支等价）。
    """
    stats = inp.get("stats")
    if not stats:
        issues.append("C5: scripts/output/stats.json 缺失或不可解析——先跑 python scripts/stats.py（fail-closed）")
        return
    scans = _c5_scan_lines(inp)
    _c5_pattern_check(scans, stats, issues)
    _c5_bare_agg_check(scans, stats, issues)
    _c5_extra_surfaces_check(inp, stats, issues)
    _c5e_pitfall_counts_injected(inp, issues)
def _check_c5d_stats_recheck(inp, issues):
    """C5d：stats.py --check（stats.json vs 磁盘实算）零差异背书（W718）。W730 提取。"""
    if not inp.get("stats_check_ok", False):
        issues.append(
            "C5d: stats.json 与磁盘实算漂移（%s）——跑 python scripts/stats.py --w <批号> 刷新"
            % inp.get("stats_check_tail", "stats --check 未通过")
        )


def c9_report_surfaces():
    """C9 冲突标记对账的**方案报告扫描面**（W1130 立·根修我方 W1127 带入的缺陷）。

    病根（W1127 实证）：C9 的 surfaces 只有 5 个治理文件（CHANGELOG / HANDOVER / 台账 /
    AGENTS / STRUCTURE）⇒ **方案报告目录（含 计划方案/ 子目录）完全不在扫描面内** ⇒ 我方
    W1127 合并冲突时把**未清理的冲突标记**带进 T79 报告并合入 main ⇒ 门禁仍报 0 FAIL
    ⇒ 后续任何读该文件的工具/正则都可能被标记行误导。

    与 C5b 的「计划方案/ 子目录刻意除外」**不冲突**：那条除外针对的是**聚合数字 / 实体标记
    对账**（计划件是时点快照·其引用的基线数字随批次冻结·入面即假红）；而**冲突标记是结构
    缺陷**，不是时点快照数字 ⇒ 不该被同一理由排除。⇒ 本扫描面覆盖
    docs/11-方案报告/**/*.md 全递归（含 计划方案/）。

    豁免：报告件若**刻意引用**冲突标记字面量（教学/复盘场景），行内带
    <!--doc-sync:exempt--> 者跳过（结构缺陷不应静默豁免·须显式声明）。
    """
    base = os.path.join(ROOT, "docs", "11-方案报告")
    out = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in (".git", "__pycache__"))
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                out.append(os.path.join(dirpath, fn))
    # W1157 根修：10-方法论沉淀/README.md（治理索引件）实存孤儿冲突标记
    # （「<<<<<<< Updated upstream」随合并入库且扫描面不含它 ⇒ 假绿），纳入扫描面。
    readme10 = os.path.join(ROOT, "docs", "10-方法论沉淀", "README.md")
    if os.path.exists(readme10):
        out.append(readme10)
    return out


def _check_c9_conflict_marks(inp, issues):
    """C9：治理面文档禁含 Git 冲突标记（W1105 立·独立盲审 H1 实证）。

    W1096 实证：rebase 冲突用「取某一侧」批量解决生成物时**顺手把正文治理件也处理了**
    ⇒ 三件套随提交入库（台账正本表格渲染断裂），而第 31 门禁 C2/C4 在含标记的台账上
    **仍报 0 FAIL** ⇒ 该形态属门禁盲区。

    判据 = 治理面文档（CHANGELOG / HANDOVER / 台账 / AGENTS / STRUCTURE / 方案报告 README）
    全文不得出现行首冲突标记。扫描面刻意取「治理面」而非全仓（历史归档件里可能含示例文本）。
    """
    surfaces = {
        "CHANGELOG.md": inp.get("changelog", ""),
        "HANDOVER.md": inp.get("jiaojie", ""),
        "docs/00-导读/W批次编号对账表.md": inp.get("table", ""),
        "AGENTS.md": inp.get("agents", ""),
        "STRUCTURE.md": inp.get("structure", ""),
    }
    # W1130：并入**方案报告目录**扫描面（根修「报告件不在 C9 扫描面 ⇒ 带标记入库仍 0 FAIL」）
    surfaces.update(inp.get("c9_report_texts") or {})
    pat = re.compile(r"^(<<<<<<< |=======\s*$|>>>>>>> )", re.M)
    for name, text in surfaces.items():
        if not text:
            continue
        _is_report = name.startswith("docs/11-方案报告/")
        hits = []
        for i, ln in enumerate(text.split(chr(10))):
            if not pat.match(ln):
                continue
            if _is_report and EXEMPT_MARK in ln:
                continue  # 报告件显式豁免（刻意引用标记字面量）
            hits.append(i + 1)
        if hits:
            issues.append("C9: %s 含 Git 冲突标记（L%d 等 %d 处）——治理面不得带标记入库" % (name, hits[0], len(hits)))


def _check_c10_stats_independent(inp, issues):
    """C10：stats 板块计数**异源复算**（W1105 立·独立盲审 H2 实证）。

    W1096 实证：scripts/stats.py 的板块计数排除集写死小写 "index.md"（大小写敏感）
    ⇒ 目录清单改名成 INDEX.md 后**不再被排除** ⇒ 07/08/09 三板块对外篇数**各虚增 1**；
    而 C5d 用 stats.py --check（**同一实现**）实算 ⇒ 实算与存值**自洽 ⇒ 门禁不红**。
    ⇒ 结论：「门禁绿」只证明「实现与自身一致」，不证明「实现对」。

    本判据用**独立实现**复算板块内容篇数（自己遍历目录 + 自己定排除集·不调 stats.py 内部函数），
    与 stats.json 对账 ⇒ 排除集写错时**必然漂移** ⇒ 口径漂移不再是静默缺陷。

    排除集按**大小写不敏感**（README/index 皆为生成件·两种写法都排除）。
    """
    stats = inp.get("stats")
    if not isinstance(stats, dict):
        return
    # W1110（P-3 L2）：复算式抽到 doc_areas.board_count_mismatches（共享单一事实源）——
    # 本判据与 agent_start 的 L2 告警**同源复用**，避免两处实现漂移（原内联实现在此）。
    for key, computed, stored in board_count_mismatches(stats):
        issues.append(
            "C10: 板块 %s（%s）内容篇数异源复算 %d ≠ stats.json %s=%d（排除集口径漂移或未刷新 stats）"
            % (BOARD_KEY_NAMES.get(key, key), key, computed, key, stored)
        )


def _load_stats():
    try:
        with open(os.path.join(ROOT, "scripts", "output", "stats.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _parse_status_z(raw):
    """纯函数：解析 `git status --porcelain -z` 原始串 → 工作树脏件路径列表（W1016 抽出供测）。

    -z 格式：记录以 NUL 分隔；正常件为 `XY<space>path`；rename/copy 为**两条**记录
    （首条带 `XY ` 状态位 = new path，次条**无状态位前缀** = old path）。
    只收 **Y 位非空**（工作树态有改动）者——dirty 语义是「工作树有未暂存改动」，已暂存件
    （`M `·Y 位为空）不算（原实现用 `ln[1] != " "` 表达，-z 版须等价保留）。
    """
    recs = [x for x in (raw or "").split("\0") if x.strip()]
    out = []
    for rec in recs:
        # 判据须用「前两字符是合法状态码」而非「rec[1] != 空格」——后者会把 old path 的
        # 首两字符（sc/ma/do…）误判为状态位 ⇒ 收进 "ipts/_w1013_*.py" 这类截断路径（实测）。
        if len(rec) > 3 and rec[:2] in _GIT_STATUS_CODES and rec[1] != " ":
            out.append(rec[3:])
    return out


def _git_status_z():
    """`git status --porcelain -z` 的**未转义原路径**记录列表（W1014 中文路径修）。

    为什么另起一个函数：`_git_output_lines` 按**行**拆分（splitlines），而 -z 模式是
    **NUL** 分隔——共用函数会把整串当一行。且 porcelain 对非 ASCII 路径即便加
    `core.quotePath=false` 仍输出带引号的八进制转义（实测 "docs/00-\\345\\257…"），
    非 -z 模式无法还原真路径 ⇒ 中文路径件被 C4-f 误判「漏 add」。
    """
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotePath=false", "status", "--porcelain", "-z"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=30,
        )
    except Exception:  # noqa: BLE001
        return None
    if r.returncode != 0:
        return None
    return _parse_status_z(r.stdout)


def _git_output_lines(args, strip=True, timeout=30):
    """运行 git 命令并返回 stdout 行列表（strip=True 逐行剥空/去空行；False 原样保留）；
    非零退出或异常返回 None（W730 提取：gather 内三处同构 subprocess 块合一）。"""
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotePath=false"] + args,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=timeout,
        )
    except Exception:  # noqa: BLE001
        return None
    if r.returncode != 0:
        return None
    if strip:
        return [ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()]
    return (r.stdout or "").splitlines()


def gather():
    def rd(p):
        with open(p, encoding="utf-8") as f:
            return f.read()

    inputs = {
        "changelog": rd(os.path.join(ROOT, "CHANGELOG.md")),
        "readme": rd(os.path.join(ROOT, "README.md")),
        "jiaojie": rd(os.path.join(ROOT, "HANDOVER.md")),
        "agents": rd(os.path.join(ROOT, "AGENTS.md")),
        "gates_md": rd(os.path.join(ROOT, "docs", "agent", "gates.md")),  # W1279 C3 声明面重锚
        # W1136：C5e 读数面改注入（判据与读取源解耦·自测可 hermetic）
        # W1290：坑表正本拆六主题 ⇒ 注入面改「六主题合并文本」（与旧单文件六段形态同构）
        "pitfalls": pitfall_topic_merged_text(),
        "skill": rd(os.path.join(ROOT, ".agent", "skills", "puti-shouye", "SKILL.md")),
        "structure": rd(os.path.join(ROOT, "STRUCTURE.md")),
        "xiangmu": rd(os.path.join(ROOT, "docs", "00-导读", "项目说明.md")),
        "contributing": rd(os.path.join(ROOT, "CONTRIBUTING.md")),
        "koujing": rd(os.path.join(ROOT, "docs", "00-导读", "统计口径说明.md")),
        "verify_src": rd(os.path.join(HERE, "verify_delivery.py")),
        # W1014：归档登记文本在此读盘注入（判据与读取源解耦·见 _check_c4_commit_ledger）
        "archive_changelogs_text": [rd(p) for p in ARCHIVE_CHANGELOGS if os.path.exists(p)],
        # W1151：台账归档表同面注入（腾窗迁入行对 C4 仍可见·登记面 = 现役表 ∪ 归档表）
        "archive_tables_text": [rd(p) for p in ARCHIVE_TABLES if os.path.exists(p)],
        # W1150：台账归档行同款注入（真实轨读盘·自测轨注入空文本）
        "archive_ledger_text": rd(ARCHIVE_LEDGER) if os.path.exists(ARCHIVE_LEDGER) else "",
        "stats": _load_stats(),
        "table": rd(os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md")),
        # W830：C5b 扩展面（pytest.ini + 11-方案报告根层·只跑标记对账·见 c5b_extra_surfaces）
        "reports_extra": {
            os.path.relpath(p, ROOT).replace(os.sep, "/"): rd(p) for p in c5b_extra_surfaces() if os.path.exists(p)
        },
        "subjects": [],
        "shallow": os.path.exists(os.path.join(ROOT, ".git", "shallow")),
        # W889：GitHub 仓库主页展示位实况（.github/README.md 存在即抢占仓库主页）
        # W1052：C8 治理文档同段重复扫描面（判据与读取源解耦·self-test 可注入）
        # W1130：C9 冲突标记对账的方案报告扫描面（结构缺陷·不随 C5b 的「计划方案/ 除外」）
        "c9_report_texts": {
            os.path.relpath(p, ROOT).replace(os.sep, "/"): rd(p)
            for p in c9_report_surfaces() if os.path.exists(p)
        },
        "c8_texts": {
            rel: rd(os.path.join(ROOT, rel)) if os.path.exists(os.path.join(ROOT, rel)) else "" for rel in C8_FILES
        },
        "showcase": {
            "root_readme": os.path.isfile(os.path.join(ROOT, "README.md")),
            "github_readme": os.path.isfile(os.path.join(ROOT, ".github", "README.md")),
            "docs_readme": os.path.isfile(os.path.join(ROOT, "docs", "README.md")),
        },
    }
    try:
        r = subprocess.run(["git", "log", "--format=%s", "-15"], cwd=ROOT, capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            inputs.setdefault("git_err", r.stderr.strip()[:120])
        else:
            inputs["subjects"] = [ln for ln in r.stdout.splitlines() if ln.strip()]
    except Exception as e:  # noqa: BLE001 —— 环境无 git 时 fail-closed
        inputs["git_err"] = str(e)[:120]
    try:
        r = subprocess.run(  # W718 C5d：stats.py --check（stats.json vs 磁盘实算·实测 0.3s）
            # W830：timeout 60→180——stats --check 自 W830 起含 pytest --collect-only 实算（本机 0.3s·CI 留裕量）
            [sys.executable, os.path.join(HERE, "stats.py"), "--check"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=180,
        )
        inputs["stats_check_ok"] = r.returncode == 0
        _tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
        inputs["stats_check_tail"] = _tail[-1][:160] if _tail else ""
    except (OSError, subprocess.TimeoutExpired) as exc:
        inputs["stats_check_ok"] = False
        inputs["stats_check_tail"] = "stats --check 执行失败: %s" % exc
    # W722/W723 git 探测（W730 去重）：staged（C4-e）/ HEAD 树（C4-e 补件语义）/ 工作树残留（C4-f）
    staged_lines = _git_output_lines(["diff", "--cached", "--name-only"])
    inputs["staged"] = staged_lines if staged_lines is not None else []
    head_lines = _git_output_lines(["ls-tree", "-r", "HEAD", "--name-only"])
    inputs["head_tree"] = head_lines if head_lines is not None else []
    raw_status = _git_output_lines(["status", "--porcelain"], strip=False)
    _dirty = []
    if raw_status is not None:
        for ln in raw_status:
            if len(ln) > 3 and (ln[1] != " " or ln[:2] == "??"):
                _dirty.append(ln[3:].strip().strip('"'))
    # W1014 修中文路径乱码（C4-f 误判「未入提交树/漏 add」）：porcelain 对**非 ASCII** 路径
    # 输出带引号 + 八进制转义（"docs/00-\345\257…"）⇒ 上面 strip('"') 后仍是转义串，路径永
    # 匹配不上 ⇒ 中文路径件被误判漏 add。改用 -z 模式取未转义原路径（见 _git_status_z）。
    _dz = _git_status_z()
    if _dz is not None:
        inputs["dirty"] = _dz
    else:
        inputs["dirty"] = _dirty
    # W906 C4-f 三态：dirty 文件中未暂存 diff 为「他方批次登记行纯追加」者单列——
    # 并行会话在台账落认领行属他方在途（W904 收官提交被此形态拦停的实录），非本方漏 add
    inputs["foreign_append_only"] = _foreign_append_only(_dirty)
    try:
        _top = changelog_top(inputs["changelog"])
        # W1480 根修：清单命名自 W649 起为 _w<数字>_cascade_files.txt（batch_cascade 产物名），
        # 旧形态 _cascade_files_W<批号>.txt 永不存在 ⇒ C4-e 对现役批静默失明（NOTE 假通道）。
        _mp = os.path.join(ROOT, "scripts", "output", "_w%03d_cascade_files.txt" % _top[1]) if _top else None
        inputs["cascade_manifest"] = (
            [ln.strip() for ln in open(_mp, encoding="utf-8").read().splitlines() if ln.strip()]
            if _mp and os.path.exists(_mp)
            else None
        )
    except Exception:  # noqa: BLE001
        inputs["cascade_manifest"] = None
    if inputs.get("git_err") and not inputs["shallow"]:
        # 无 git 且非浅克隆：无法对账即 fail-closed（浅克隆已有跳过通道）
        inputs["force_c4_fail"] = inputs["git_err"]
    return inputs


def run_check():
    inp = gather()
    if inp.get("force_c4_fail"):
        print("FAIL  C4: git log 不可得且非浅克隆，提交对账 fail-closed：%s" % inp["force_c4_fail"])
        print("---- 第 31 门禁 文档口径体检：1 FAIL（C4 fail-closed）----")
        return 1, ["C4: git log 不可得"], []
    issues, notes = evaluate(inp)
    for it in issues:
        print("FAIL  " + it)
    for nt in notes:
        print("NOTE  " + nt)
    print(
        "---- 第 31 门禁 文档口径体检：%d FAIL · %d NOTE（C1 README 抬头 / C2 交接头链 / C3 门禁清单上限 / C4 提交-版段对账 / C5 聚合数字对账 / C5d stats 实算对账 / C5e 坑表分项 / C8 同段重复）----"
        % (len(issues), len(notes))
    )
    return (1 if issues else 0), issues, notes


_SELFTEST_BASE = {
    "changelog": "### W999（2026-10-05）：自测顶段\n\n### v9.9.8（2026-10-04）：W998 旧段\n",
    "readme": "> **当前批次 W999（2026-10-05）**：自测抬头行\n",
    "jiaojie": "- **W999 自测链首**：\n\n自测合成（6 条·六主题）\n",
    "agents": (
        "### 4.2 交付门禁\n\n30. **甲门**\n31. **乙门**\n\n### 4.3 其他\n\n"
        "自测合成 6 条坑位\n"
        "CSS / 视觉渲染（1）·JS / CSP / 运行时（1）·git / 提交 / 并发（1）"
        "·级联 / CHANGELOG（1）·数据 / 内容可信度（1）·流程 / 协作 / 取证（1）\n"
    ),
    "verify_src": "# ---- 第 30 槽 ----\n# ---- 第 31 槽 ----\n",
    "archive_changelogs_text": [],  # W1014：自测注入空归档文本（hermetic·不读磁盘）
    "archive_ledger_text": "",  # W1150：自测注入空台账归档文本（hermetic·不读磁盘）
    # W1136：C5e 亦注入（合成坑表声明数=实算数 ⇒ 干净输入零误报·不读磁盘）
    "pitfalls": (
        "### CSS / 视觉渲染（1 条）\n\n- **a**：自测注入\n\n"
        "### JS / CSP / 运行时（1 条）\n\n- **b**：自测注入\n\n"
        "### git / 提交 / 并发（1 条）\n\n- **c**：自测注入\n\n"
        "### 级联 / CHANGELOG（1 条）\n\n- **d**：自测注入\n\n"
        "### 数据 / 内容可信度（1 条）\n\n- **e**：自测注入\n\n"
        "### 流程 / 协作 / 取证（1 条）\n\n- **f**：自测注入\n"
    ),
    "skill": "自测合成 6 条·六主题\n自测合成 6 条完整教训\n",  # W1136：自测注入（C5e 不读磁盘）
    "subjects": ["feat(w999): 自测提交"],
    "table": "| W999 | x | y | z | s | c |\n- **W659 / W660**：递延登记\n",
    "structure": "",
    "xiangmu": "",
    "contributing": "",
    "koujing": "",
    "reports_extra": {},
    "stats_check_ok": True,
    "stats_check_tail": "",
    "staged": [],
    "head_tree": [],
    "cascade_manifest": None,
    "stats": {
        k: {"value": v}
        for k, v in {
            "gate_count": 31,
            "html_total": 100,
            "a1_a6_docs": 50,
            "methodology_docs": 6,
            "visualization_pages": 10,
            "csp_covered": 100,
            "scan_files": 100,
            "seo_scanned": 100,
            "inline_css_pages": 10,
            "json_count": 9,
            "script_classes": 34,
            "site_data_html": 10,
            "site_en_html": 10,
            "site_root_html": 10,
            "site_reader_html": 70,
        }.items()
    },
    "shallow": False,
    "showcase": {"root_readme": True, "github_readme": False, "docs_readme": False},
}


def _selftest_case(name, mutate, expect_prefix=None, expect_absent=False):
    """自测用例表条目（W1315：自 run_self_test 抽出·用例逐字保留）。"""
    return (name, mutate, expect_prefix, expect_absent)


_SELFTEST_CASES = [
    _selftest_case("T1 README 抬头改值必红", lambda d: d.update(readme=d["readme"].replace("W999", "W998")), "C1"),
    _selftest_case("T2 交接头链改值必红", lambda d: d.update(jiaojie=d["jiaojie"].replace("W999", "W997")), "C2"),
    _selftest_case(
        "T3 门禁清单上限失配必红",
        lambda d: d.update(agents=d["agents"].replace("31. **乙门**", "")),
        "C3",
    ),
    _selftest_case(
        "T4 提交带未登记 W 必红",
        lambda d: d.update(subjects=d["subjects"] + ["test(w777): 伪造未登记提交"]),
        "C4",
    ),
    _selftest_case(
        "T4b 正文提及测试套件号不判红（W1235·主张只取首个 W）",
        lambda d: d.update(subjects=d["subjects"] + ["feat(w999): 附带 w266 套件断言修复"]),
        "C4",
        expect_absent=True,
    ),
    _selftest_case(
        "T4c 主张号未登记必红，正文已登记号不得顶替（W1235·收窄不放宽）",
        lambda d: d.update(subjects=["feat(w997): 正文引用已登记 w999"]),
        "C4",
    ),
    _selftest_case(
        "T5 对账表登记即豁免（D2）",
        lambda d: d.update(subjects=["chore(w659): 递延批提交"]),
        "C4",
        expect_absent=True,
    ),
    _selftest_case(
        "T5b 台账归档行号引用即豁免（W1150·archive_ledger_text 注入生效）",
        lambda d: d.update(
            subjects=["fix(w776): 引用已腾窗归档行号的提交"],
            archive_ledger_text="| W776 | 归档行 | h1 | h2 | 已收官 | 会话 | a,b |\n",
        ),
        "C4",
        expect_absent=True,
    ),
    _selftest_case(
        "T5c 归档注入空文本仍拦未登记号（W1150·hermetic 不读磁盘）",
        lambda d: d.update(
            subjects=["fix(w775): 未登记且不在归档的提交"],
            archive_ledger_text="",
        ),
        "C4",
    ),
    _selftest_case(
        "T6 现行行缺失时豁免不再放行（L-25 根修·原「行级豁免跳过」语义作废）",
        lambda d: d.update(
            readme="> **当前批次 W996（2026-10-05）**：自测抬头行 <!--doc-sync:exempt 历史时点事实-->\n"
        ),
        "C1",
    ),
    _selftest_case("T7 干净输入零误报", lambda d: None),
    _selftest_case(
        "T8 聚合数字失配必红（C5）",
        lambda d: d.update(readme=d["readme"] + "每次提交需通过 99 项自动化门禁\n"),
        "C5:",
    ),
    _selftest_case(
        "T9 聚合数字行级豁免放行（C5）",
        lambda d: d.update(readme=d["readme"] + "每次提交需通过 99 项自动化门禁 <!--doc-sync:exempt 自测豁免-->\n"),
        "C5:",
        expect_absent=True,
    ),
    _selftest_case(
        "T10 stats.json 缺失 fail-closed（C5）",
        lambda d: d.update(stats=None),
        "C5:",
    ),
    _selftest_case(
        "T11 实体标记失配必红（C5b）",
        lambda d: d.update(readme=d["readme"] + "HTML 共 200<!--stats:html_total--> 页\n"),
        "C5b",
    ),
    _selftest_case(
        "T12 实体标记未登记键必红（C5b）",
        lambda d: d.update(readme=d["readme"] + "共 9<!--stats:unknown_key--> 个\n"),
        "C5b",
    ),
    _selftest_case(
        "T13 stats 实算漂移必红（C5d）",
        lambda d: d.update(stats_check_ok=False, stats_check_tail="DRIFT methodology_docs: stats.json=33 磁盘实算=34"),
        "C5d",
    ),
    _selftest_case(
        "T14 现役段无对账表认领行必红（C4·W720）",
        lambda d: d.update(table="- **W999**：现势下一自由号（递延豁免 bullet·非认领行）\n"),
        "C4",
    ),
    _selftest_case(
        "T15 级联面漏 add 必红（C4-e·W722）",
        lambda d: d.update(staged=["CHANGELOG.md"], cascade_manifest=["CHANGELOG.md", "README.md", "AGENTS.md"]),
        "C4-e",
    ),
    _selftest_case(
        "T16 amend 补件场景不误报（C4-e 语义修正·W722 实证）",
        lambda d: d.update(
            staged=["scripts/output/_cascade_files_W999.txt"],
            head_tree=["CHANGELOG.md", "README.md", "AGENTS.md"],
            cascade_manifest=["CHANGELOG.md", "README.md", "AGENTS.md", "scripts/output/_cascade_files_W999.txt"],
        ),
        "C4-e",
        expect_absent=True,
    ),
    _selftest_case(
        "T17 文件清单漏 add 必红（C4-f·W723）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n",
                "### W999（2026-10-05）：自测顶段\n\n> - **文件**：docs/a.md、docs/b.md（注）\n",
            ),
            head_tree=["docs/a.md"],
            dirty=[],
        ),
        "C4-f",
    ),
    _selftest_case(
        "T18 文件清单工作树残留必红（C4-f·W723）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n", "### W999（2026-10-05）：自测顶段\n\n> - **文件**：docs/a.md\n"
            ),
            head_tree=["docs/a.md"],
            dirty=["docs/a.md"],
        ),
        "C4-f",
    ),
    # W813：.ts/.tsx 扩面用例——原 RE_FILE_TOKEN 静默滤除 .ts/.tsx，
    # 于是「前端件漏 add」只出 NOTE 放行（实测：同一形态 .py 判红、.ts 放行）。
    # T19 钉住「.ts 漏 add 必红」，T20 钉住「多扩展名均被识别为路径 token」。
    _selftest_case(
        "T19 .ts 文件清单漏 add 必红（C4-f·W813 扩面）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n",
                "### W999（2026-10-05）：自测顶段\n\n> - **文件**：xiyouji-agent-web/server/errors.ts\n",
            ),
            head_tree=[],
            dirty=[],
        ),
        "C4-f",
    ),
    _selftest_case(
        "T20 .ts/.tsx/.jsonl/.yaml 等扩展名均被识别为路径 token（W813 覆盖面回归锁）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n",
                "### W999（2026-10-05）：自测顶段\n\n> - **文件**：a.ts、b.tsx、c.jsonl、d.yaml、e.toml、f.ini\n",
            ),
            head_tree=[],
            dirty=[],
        ),
        "C4-f",
    ),
    # W830：C5b 扩展面（11-方案报告根层 + pytest.ini·只跑标记对账）双向锁——
    # 失配必红（现役报告过期标记无门禁兜底的根修）+ 一致放行（不误伤时点快照外的新叙述面）
    _selftest_case(
        "T21 报告扩展面标记失配必红（C5b·W830）",
        lambda d: d.update(reports_extra={"docs/11-方案报告/x.md": "全站 HTML 共 200<!--stats:html_total--> 页\n"}),
        "C5b",
    ),
    _selftest_case(
        "T22 报告扩展面标记一致放行（C5b·W830）",
        lambda d: d.update(reports_extra={"docs/11-方案报告/x.md": "全站 HTML 共 100<!--stats:html_total--> 页\n"}),
        "C5b",
        expect_absent=True,
    ),
    # W904：C5c 转 FAIL 双向锁 + 后置精确豁免两向（豁免命中不红 / 同行既有标记对账不被豁免拆掉）
    _selftest_case(
        "T27 裸聚合数字必红（C5c·W904 转判红）",
        lambda d: d.update(readme=d["readme"] + "另有 9 篇文档\n"),
        "C5c",
    ),
    _selftest_case(
        "T28 命中后置豁免放行（C5c·W904）",
        lambda d: d.update(readme=d["readme"] + "另有 9 篇<!--doc-sync:exempt--> 常量文档\n"),
        "C5c",
        expect_absent=True,
    ),
    _selftest_case(
        "T29 后置豁免不拆同行标记对账（C5b 照跑·W904）",
        lambda d: d.update(readme=d["readme"] + "共 100<!--stats:html_total--> 页 + 9 篇<!--doc-sync:exempt--> 常量\n"),
        "C5c",
        expect_absent=True,
    ),
    _selftest_case(
        "T30 后置豁免行内标记失配仍红（C5b 不受豁免影响·W904）",
        lambda d: d.update(readme=d["readme"] + "共 200<!--stats:html_total--> 页 + 9 篇<!--doc-sync:exempt--> 常量\n"),
        "C5b",
    ),
    _selftest_case(
        "T31 编号假阳性不计（C5c·W904 词边界——S1 项目/A2 个人随笔类）",
        lambda d: d.update(readme=d["readme"] + "S1 项目方法论 + A2 个人随笔板块\n"),
        "C5c",
        expect_absent=True,
    ),
    # W906：C4-f 三态双向锁——他方登记行纯追加残留放行（W904 被并行 W905 认领行
    # 拦停的实录）/ 非追加形态（foreign 集不含）照旧必红
    _selftest_case(
        "T32 他方登记行纯追加残留放行（C4-f·W906 三态）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n",
                "### W999（2026-10-05）：自测顶段\n\n> - **文件**：docs/00-导读/W批次编号对账表.md\n",
            ),
            head_tree=["docs/00-导读/W批次编号对账表.md"],
            dirty=["docs/00-导读/W批次编号对账表.md"],
            foreign_append_only={"docs/00-导读/W批次编号对账表.md"},
        ),
        "C4-f",
        expect_absent=True,
    ),
    _selftest_case(
        "T33 残留非纯追加形态仍红（C4-f·W906 防误放——foreign 集不含即回退原语义）",
        lambda d: d.update(
            changelog=d["changelog"].replace(
                "### W999（2026-10-05）：自测顶段\n", "### W999（2026-10-05）：自测顶段\n\n> - **文件**：docs/a.md\n"
            ),
            head_tree=["docs/a.md"],
            dirty=["docs/a.md"],
            foreign_append_only=set(),
        ),
        "C4-f",
    ),

    # W841：C6 版本行 desc 分隔符体检双向锁——含分隔符必红（手工写段绕过 batch_cascade.precheck 的兜底）
    # + 「、」分隔放行（防误伤正常 desc）
    _selftest_case(
        "T23 版本行 desc 含分隔符必红（C6·W841）",
        lambda d: d.update(readme=d["readme"].replace("自测抬头行", "自测·抬头行")),
        "C6",
    ),
    _selftest_case(
        "T24 版本行 desc 用「、」分隔放行（C6·W841 防误伤）",
        lambda d: d.update(
            readme="> **当前批次 W999（2026-10-05）**：甲、乙、丙·A1-A6 共 50 篇\n",
            structure="> 当前批次：W999（2026-10-05）— 甲、乙、丙—A1-A6 共 50 篇\n",
            xiangmu="> 当前批次 W999（2026-10-05）：甲、乙、丙·详细变更见 CHANGELOG\n",
        ),
        "C6",
        expect_absent=True,
    ),
    # W889：C7 主页展示位——`.github/README.md` 存在即抢占 GitHub 仓库主页
    _selftest_case(
        "T25 主页展示位被抢必红（C7·W889）",
        lambda d: d.update(showcase={"root_readme": True, "github_readme": True, "docs_readme": False}),
        "C7",
    ),
    _selftest_case(
        "T26 主页展示位已改名则放行（C7·W889 防误伤）",
        lambda d: d.update(showcase={"root_readme": True, "github_readme": False, "docs_readme": True}),
        "C7",
        expect_absent=True,
    ),
    # W1052：C8 治理文档同段重复——铁律 14/15 双写事故形态（W1048 诊断实证）的防复发锁
    _selftest_case(
        "T30 治理文档长行整行双写必红（C8·W1052）",
        lambda d: d.update(
            c8_texts={
                "AGENTS.md": "14. **修实例必修根（W998 固化）**：修复暴露同类风险时同批或次批根治禁止「值得排期与等点号」收尾且检查任务按委托字面范围执行且跨会话教训权威落坑表。\n"
                "14. **修实例必修根（W998 固化）**：修复暴露同类风险时同批或次批根治禁止「值得排期与等点号」收尾且检查任务按委托字面范围执行且跨会话教训权威落坑表。\n"
            }
        ),
        "C8",
    ),
    # W1481（L-25/J1 根修）：C1/C6 现行 W 匹配的多行语义
    _selftest_case(
        "T34 多行：历史行豁免+现行行在位 ⇒ C1/C6 放行",
        lambda d: d.update(readme=(
            "> **当前批次 W996（2026-10-01）**：旧批次速记 <!--doc-sync:exempt-->\n"
            + d["readme"]
        )),
        "C1",
        expect_absent=True,
    ),
    _selftest_case(
        "T35 历史抬头行未豁免 ⇒ 红（复发守卫）",
        lambda d: d.update(readme=(
            "> **当前批次 W996（2026-10-01）**：旧批次速记\n" + d["readme"]
        )),
        "C1",
    ),
    _selftest_case(
        "T36 现行行缺失（仅历史豁免行）⇒ 红",
        lambda d: d.update(readme="> **当前批次 W996（2026-10-01）**：旧批次速记 <!--doc-sync:exempt-->\n"),
        "C1",
    ),
    _selftest_case(
        "T37 C6 锚现行行：历史行含分隔符但已豁免 ⇒ 放行",
        lambda d: d.update(readme=(
            "> **当前批次 W996（2026-10-01）**：旧·含分隔符 <!--doc-sync:exempt-->\n"
            + d["readme"]
        )),
        "C6",
        expect_absent=True,
    ),
    _selftest_case(
        "T38 C6 现行行 desc 含分隔符 ⇒ 红（历史行干净不顶包）",
        lambda d: d.update(readme=(
            "> **当前批次 W996（2026-10-01）**：旧批次速记 <!--doc-sync:exempt-->\n"
            + d["readme"].replace("自测抬头行", "自测·抬头行")
        )),
        "C6",
    ),
    _selftest_case(
        "T31 表格行/短行/代码围栏内重复放行（C8·W1052 防误伤）",
        lambda d: d.update(
            c8_texts={
                "AGENTS.md": "| A | B | C |\n| A | B | C |\n短行重复\n短行重复\n```\n围栏内长行重复一次不算重复长行重复一次不算\n围栏内长行重复一次不算重复长行重复一次不算\n```\n"
            }
        ),
        "C8",
        expect_absent=True,
    ),
]


def run_self_test():
    """注入式负样本/正样本（用例表见 _SELFTEST_CASES·纯合成输入·不改真实文件）。"""
    fails = 0
    for name, mutate, expect_prefix, expect_absent in _SELFTEST_CASES:
        data = dict(_SELFTEST_BASE)
        mutate(data)
        issues, _notes = evaluate(data)
        if expect_prefix is None:
            ok = not issues
        elif expect_absent:
            ok = not any(i.startswith(expect_prefix) for i in issues)
        else:
            ok = any(i.startswith(expect_prefix) for i in issues)
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
        if not ok:
            fails += 1
            for i in issues:
                print("      -> " + i)
    print("---- doc-sync self-test：%d/%d 通过 ----"
          % (len(_SELFTEST_CASES) - fails, len(_SELFTEST_CASES)))
    return 1 if fails else 0


def main():
    if "--self-test" in sys.argv:
        return run_self_test()
    code, issues, notes = run_check()
    if "--json" in sys.argv:
        print(json.dumps({"issues": issues, "notes": notes}))
    return code


if __name__ == "__main__":
    sys.exit(main())
