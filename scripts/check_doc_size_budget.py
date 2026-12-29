#!/usr/bin/env python3
"""check_doc_size_budget.py — 治理文档体积窗口门禁（W960 建 · 文档规范 §8 机器化）。

背景：§8 的「CHANGELOG / file-index > 50KB 或 500 行 → 归档」自 W511 时代起就是**纯条文**——
verify 54 段零体积判据、CI 零检查、级联每批只插不问，结果 CHANGELOG 长到 480KB/145 段
（超旧线 9.6 倍）、file-index 431KB/247 段（自 W511 后从未归档）。这与 W824 干扰日志断档、
第 43 篇复盘断档同族：**靠自觉的机制必掉档**（W824 实证），本门禁是同族第三个触发器。

判据（W960 立窗·W921「正本 110 段」先例沉淀为正式口径·W1120 补体积第二阈值·
W1340 把段数窗改为**由字节窗推导**——原固定 110 段在 3.7KB/段的实态下约 430KB ≫ 262KB
⇒ 段数判据永不先触发（「名存实亡」）；现段数窗 = MAX_DOC_BYTES ÷ 每段设计上限 4KB = 64 段，
与体积窗同源且**先于**体积窗触发，恢复「条数」维度的真实保护）：
  C1 CHANGELOG 正本段数 ≤ SEG_WINDOW（超窗 FAIL）
  C2 file-index 正本段数 ≤ SEG_WINDOW（超窗 FAIL）
  C8 正本体积字节 ≤ MAX_DOC_BYTES（262144·单一事实源在 utils/gate_common·W1315 下沉）
     —— **双阈值「先到者为准」**：段数窗与字节窗任一超即红（W1120 立）
     —— 字节阈值常量自 W1315 起由共享层持有（原寄居 batch_closeout 顶层 ⇒ 入口互引成环）
     —— CHANGELOG 字节窗自 W1583 起退役（用户拍板·W1544 滚动退役的续篇：只增面无处置手段）；
        对账表/pitfalls/AGENTS 字节窗保留
  C7  交接文档（HANDOVER + TODOS）「最后更新」链：条目 ≤3 · 单条 ≤40 字「日期（W### 主题）」·
      禁验证细节（W1555 起 TODOS 同判·唯一事实源 utils/update_chain；此前只查 HANDOVER）
  报告值（不判红）：四文件行数 / 交接链条目数 / HANDOVER 里程碑概要块数 / AGENTS 脚注体积
  （旧 50KB 线按 W921 后实态废止·由本门禁的窗口制替代，见文档规范 §8；
    KB 自 W1120 起由报告值升为判据·口径同步见文档规范 §8 的 W1120 双阈值条目）。

接线：preflight_check.py 开工判据（超窗 FAIL 拦截开工·修法=跑 scripts/archive_segments.py）；
batch_cascade.py 落盘后提示位（每批收官报一次体积态）。

用法：
  py -3 scripts/check_doc_size_budget.py              # 门禁（exit 1 = 超窗）
  py -3 scripts/check_doc_size_budget.py --report     # 只报不判
  py -3 scripts/check_doc_size_budget.py --self-test
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# W1315：体积阈值与台账行窗的**单一事实源**在 utils/gate_common（原寄居 batch_closeout 顶层·
# W1119 立；入口模块兼职共享库导致 8 模块强连通）。共享层导入失败 ⇒ 模块加载即抛错
# （比原「引用失败静默降级为 None」更早暴露且无法被吞掉）。
# W1555：交接文档「最后更新」链唯一判据/裁剪（同行注释不得接在 noqa 后——ruff 判 noqa 失效）
from utils import gate_common as _gc  # noqa: E402
from utils import update_chain as _uc  # noqa: E402

# W1315：下列绑定 = 显式再导出面（单测按本模块取用）；实现本体只在 gate_common 一份。
MAX_DOC_BYTES = _gc.MAX_DOC_BYTES
LEDGER_WINDOW = _gc.LEDGER_WINDOW
check_footnote_shape = _gc.check_footnote_shape
footnote_tail_shape_ok = _gc.footnote_tail_shape_ok

RE_CL_SEG = re.compile(r"^### (?:v[\d.]+（[^）]*）：W(\d+)|W(\d+)（[^）]*）：)", re.M)
RE_FI_SEG = re.compile(r"^## (W\d+) ", re.M)
RE_HANDOVER_BLOCK = re.compile(r"^- \*\*(?:v[\d.]+ )?W\d+[^*]*\*+：", re.M)

# 正本窗口（文档规范 §8·W960 立窗·W1340 段数窗由字节窗推导）
# 台账行窗口单一事实源 = utils/gate_common.LEDGER_WINDOW（W1315 下沉）
#
# W1340（P2 根修）：段数窗原为固定 110，而实测段均 ≈3.7KB ⇒ 110 段 ≈ 430KB，
# 体积窗（262144B）恒先触发 ⇒ 段数判据形同虚设。现按「每段设计上限 4KB」反推：
#   SEG_WINDOW = 262144 ÷ 4096 = 64 段
# 该值 < 体积窗可容纳的段数（按当前段均 ≈69 段）⇒ 段数窗**先于**体积窗生效，
# 恢复「条数爆炸」维度的保护；同时给体积窗留出约 25KB 水位。
#
# W1406（P2 根修）：推导式下沉到 utils/gate_common（与 archive_segments 同源）——
# 原实现只在本门禁持有 ⇒ 归档工具默认体积档看不到段数窗 ⇒ 段数先触线时「无段可迁」
# 而门禁判红（W1405 手工 --keep 绕过实证）。此处保留同名再导出（单测按本模块取用）。
SEG_WINDOW_BYTES_FLOOR = _gc.SEG_WINDOW_BYTES_FLOOR
SEG_WINDOW = _gc.SEG_WINDOW
assert SEG_WINDOW * SEG_WINDOW_BYTES_FLOOR <= MAX_DOC_BYTES, "段数窗与体积窗推导关系被破坏"

WINDOWS = {
    os.path.join("CHANGELOG.md"): SEG_WINDOW,
    os.path.join("docs", "00-导读", "W批次编号对账表.md"): LEDGER_WINDOW,
}
# W1583（用户 2026-12-30 拍板）：CHANGELOG 字节窗退役——W1544 已拍板退役归档机制
# （段滚动在容器缺失时优雅跳过），字节窗失去处置手段却仍在判红=结构性死墙
# （本批实证 262295>262144 超线 151 字节·门禁消息指向已退役工具）。
# 段数窗 C1 保留（现 103/128·到线前需同款拍板）；对账表字节窗保留（行窗 200 仍在）。
BYTE_WINDOW_RETIRED = {os.path.join("CHANGELOG.md")}
# W1278 瘦身治理挂窗（用户批准挂载）：pitfalls/AGENTS 独立字节上限
# （瘦身后现值棘轮·防回涨——本批 pitfalls 二层化 407.6→284.8KB、AGENTS §4.2/§6 摘要化 48.2→31.8KB 后挂窗）
BYTE_CAPS = {
    os.path.join("pitfalls.md"): 262144,  # 索引壳（W1290：正本拆出后此处为索引·仍与全局同窗）
    # W1290（用户 2026-11-21 明确裁决「坑表按主题拆分为多文件 + 写窗按主题独立·彻底解除单文件天花板」）：
    # 六个主题正本文件**各自**与全局 MAX_DOC_BYTES 同窗；**总量不设闸**——某主题涨满即该主题再拆细。
    # 这是**用户批准的窗口口径变更**（非自行放宽判据）：原口径为「单文件 262144」，
    # 现口径为「每主题文件各 262144·总量不设闸」⇒ 写窗天花板由 1×262144 变为 6×262144。
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "css-visual.md"): 262144,
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "js-csp-runtime.md"): 262144,
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "git-concurrency.md"): 262144,
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "cascade-changelog.md"): 262144,
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "data-trust.md"): 262144,
    os.path.join("docs", "agent", "archive-criteria", "pitfalls-topics", "flow-collab.md"): 262144,
    os.path.join("AGENTS.md"): 34000,
}


REPORT_FILES = WINDOWS | {
    os.path.join("AGENTS.md"): None,
    os.path.join("HANDOVER.md"): None,
    os.path.join("TODOS.md"): None,
}
# W1555：「最后更新」链走同一判据的两份交接文档（原先只有 HANDOVER·TODOS 无上限实证堆到 1574 字）
CHAIN_DOCS = (os.path.join("HANDOVER.md"), os.path.join("TODOS.md"))


def count_segments(text, kind):
    """按文件种类数正本段数（kind: changelog|file-index）。"""
    if kind == "changelog":
        return len(RE_CL_SEG.findall(text))
    if kind == "ledger":
        return len(re.findall(r"(?m)^\| W\d{3,4} ", text))
    return len(RE_FI_SEG.findall(text))


def evaluate(counts):
    """{相对路径: 段数} → 超窗 FAIL 清单（空 = 合规）——纯函数。

    键归一：调用方可能传正斜杠形态（collect 用 os.path.join 在 Windows 产生反斜杠），
    两侧都查一次——W960 单测实证键形态不一致会把「超窗」误判成「缺文件」。
    """
    fails = []
    for rel, window in WINDOWS.items():
        n = counts.get(rel)
        if n is None:
            n = counts.get(rel.replace("\\", "/"))
        if n is None:
            fails.append("体积窗口 C%s: %s 不可读（fail-closed）" % (len(fails) + 1, rel))
        elif n > window:
            # 修法指引按文件种类分治（W976）：台账是表格行且行序穿插，归档工具是
            # archive_ledger_rows.py（W970 建）——段式 archive_segments.py 不管台账，
            # 旧文案对台账是死路指引（实测：C3 超窗期台账修剪器恰在 A5 崩溃期）。
            tool = ("scripts/archive_ledger_rows.py --apply（台账行归档）"
                    if "对账表" in rel else "scripts/archive_segments.py 归档")
            fails.append(
                "体积窗口 C%d: %s 正本 %d 段 > 窗口 %d 段——先跑 %s 再动工（文档规范 §8·W960 立窗）"
                % (len(fails) + 1, rel, n, window, tool))
    return fails


def evaluate_sizes(sizes):
    """体积第二阈值判据：正本体积字节 ≤ MAX_DOC_BYTES → FAIL 清单（空 = 合规）。

    W1120 立：段数窗口只管「条数」管不住「单条超长」⇒ 实测段面曾达 390.8KB / 109 段
    （段数在窗内·体积已超 256KiB 约 1.5 倍）⇒ 补字节第二阈值，**双阈值先到者为准**。

    sizes: {相对路径: 字节数}；键归一与 evaluate 同口径（两种分隔形态都查）。
    """
    fails = []
    # W1278 瘦身治理挂窗：pitfalls/AGENTS 独立字节上限（瘦身后现值棘轮·防回涨）
    #   ——BYTE_CAPS 文件未进 sizes（自测注入形态）⇒ 视为未测量跳过（不与 fail-closed 混判）；
    #   实盘取数面 _collect_sizes 已同时采集。
    # W1583：BYTE_WINDOW_RETIRED 面（CHANGELOG）不进字节判（滚动已退役·只增面无处置手段）。
    cap_map = {rel: MAX_DOC_BYTES for rel in WINDOWS
               if rel not in BYTE_WINDOW_RETIRED}
    cap_map.update({rel: cap for rel, cap in BYTE_CAPS.items()})
    for rel, cap in cap_map.items():
        n = sizes.get(rel)
        if n is None:
            n = sizes.get(rel.replace("\\", "/"))
        if n is None:
            if rel not in BYTE_CAPS:
                fails.append("体积窗口 C8: %s 体积不可读（fail-closed）" % rel)
            continue
        if n > cap:
            if rel in BYTE_CAPS:
                fails.append(
                    "体积窗口 C8: %s 正本 %d 字节 > W1278 挂载上限 %d 字节"
                    "——pitfalls 二层化 / AGENTS 摘要化的瘦身续批纠偏（W1278 挂载窗棘轮）"
                    % (rel, n, cap))
            else:
                fails.append(
                    "体积窗口 C8: %s 正本 %d 字节 > 体积上限 %d 字节"
                    "——先跑 scripts/archive_segments.py --target changelog --max-bytes %d --chunk 50 --apply"
                    "归档腾窗（文档规范 §8·W1120 双阈值）"
                    % (rel, n, MAX_DOC_BYTES, MAX_DOC_BYTES))
    return fails


def _collect_sizes():
    """实盘取正本体积字节数 → (sizes, 报告行)。读失败 ⇒ 键缺失 ⇒ 交 evaluate_sizes 判红。"""
    sizes, lines = {}, []
    for rel in list(WINDOWS) + list(BYTE_CAPS):
        try:
            with open(os.path.join(ROOT, rel), "rb") as f:
                data = f.read()
        except OSError as e:
            lines.append("体积阈值  %-38s 体积读取失败（%s）" % (rel, e))
            continue
        sizes[rel] = len(data)
        if rel in BYTE_WINDOW_RETIRED:
            lines.append("体积阈值  %-38s %8d 字节 / 字节窗已退役（W1583·段数窗 %d 段仍判）"
                         % (rel, len(data), WINDOWS.get(rel, 0)))
        else:
            lines.append("体积阈值  %-38s %8d 字节 / 上限 %s 字节  %s"
                         % (rel, len(data), MAX_DOC_BYTES,
                            "超限!" if len(data) > MAX_DOC_BYTES else "ok"))
    return sizes, lines


def _read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", newline="") as f:
        return f.read()


def collect():
    """实盘取数 → (counts, report_lines, extra_fails)。"""
    counts, lines, extra_fails = {}, [], []
    for rel in REPORT_FILES:
        try:
            t = _read(rel)
        except OSError as e:
            counts[rel] = None
            lines.append("体积窗口  %-38s 读取失败（%s）" % (rel, e))
            continue
        kb = len(t.encode("utf-8")) / 1024
        nlines = t.count("\n") + 1
        if rel in WINDOWS:
            if "对账表" in rel:
                kind = "ledger"
            else:
                kind = "changelog" if "CHANGELOG" in rel else "file-index"
            n = count_segments(t, kind)
            counts[rel] = n
            window = WINDOWS[rel]
            mark = "超窗!" if n > window else "ok"
            lines.append("体积窗口  %-38s %7.1f KB %6d 行  段 %4d / 窗口 %d  %s"
                         % (rel, kb, nlines, n, window, mark))
            if kind == "file-index":
                extra_fails.extend(_fileindex_row_density(t))
        else:
            extra = ""
            if "HANDOVER" in rel:
                extra, face_fails = _handover_face(t)
                extra_fails.extend(face_fails)
            elif "AGENTS" in rel:
                extra, face_fails = _agents_face(t)
                extra_fails.extend(face_fails)
                extra_fails.extend(_agents_budget(t))  # W1148 a 方案：正本双预算
            if rel in CHAIN_DOCS:
                # W1555：HANDOVER/TODOS 同一判据（条目 ≤3 · 单条 ≤40 字 · 禁验证细节）
                _lines = _uc.find_chain_lines(t)
                if not _lines:
                    extra_fails.append("体积窗口 C7: %s 无「最后更新」链行" % os.path.basename(rel))
                for _line in _lines:
                    extra_fails.extend(["体积窗口 C7: " + f for f in _uc.check_line(_line, os.path.basename(rel))])
                if _lines:
                    extra += "  链条目 %s" % "/".join(str(len(_uc.split_line(_l)[1])) for _l in _lines)
            lines.append("体积报告  %-38s %7.1f KB %6d 行%s" % (rel, kb, nlines, extra))

    extra_fails.extend(_version_line_anchors())
    return counts, lines, extra_fails


def _fileindex_row_density(t, cap=200):
    """file-index 单段行数密度判据（W1142 立式·T4 防复发）。

    病根：巨批（W1139 实测 861 行段 ≈ +74KB）逐文件行把登记面顶破体积窗，且与
    「同下界 + 保留 ≥20 段」无解。机制修法 = 写入侧自动分组（batch_spec.fi_group_rows）；
    本判据拦**绕过写入侧**的段（手搓/工具遗漏）——任一段 `|` 行数 > cap 即 FAIL，
    指引用分组立式重写该段。纯文本判据·对幂等重写后的分组段天然绿。
    """
    fails = []
    seg = None
    rows = 0
    for ln in t.splitlines():
        m = re.match(r"^## (W\d+)", ln)
        if m:
            if seg is not None and rows > cap:
                fails.append("file-index %s 段 %d 行 > %d（巨批须目录分组立式："
                             "batch_spec.fi_group_rows / 腾窗改压缩）" % (seg, rows, cap))
            seg, rows = m.group(1), 0
        elif ln.startswith("| ") and not ln.startswith("| 文件 |"):  # W1142（P3-3）：|---| 分支死代码移除（外层 | 前缀已排除）
            rows += 1
    if seg is not None and rows > cap:
        fails.append("file-index %s 段 %d 行 > %d（巨批须目录分组立式："
                     "batch_spec.fi_group_rows / 腾窗改压缩）" % (seg, rows, cap))
    return fails


# W1148 立式（a 方案·防「Agent 懒读」继续恶化）：AGENTS 正本双预算——
# 正文字节 ≤ 48KB（现势 43.2KB·余量 ~11%）+ 铁律 ≤ 30 条（现势 25·余量 5）；
# 「增量配对」不可机判（需历史快照）→ 归级联面：级联后条数增量 >0 时 WARN 提示等量精简。
# 超限修法 = 摘要层下放（铁律细节迁 L2 pitfalls/门禁·宪法只留恒真高频短句）。
AGENTS_BODY_BYTES_CAP = 48 * 1024
AGENTS_RULES_CAP = 30
_RE_AGENTS_RULE = re.compile(r"^\d+\. \*\*", re.M)


def _agents_budget(t):
    """AGENTS 正本双预算判据（a 方案·W1148）→ FAIL 清单（空 = 合规）。"""
    fails = []
    k = t.find("*本文件由")
    body = t[:k] if k != -1 else t
    body_bytes = len(body.encode("utf-8"))
    # 段内限缩：只数「## 6. 必须遵守的铁律」段（全文 ^N. ** 会把各级有序列表一并算入·实测 86）
    _r0 = t.find("## 6. 必须遵守的铁律")
    _r1 = t.find("## 7.", _r0) if _r0 != -1 else -1
    rules = len(_RE_AGENTS_RULE.findall(t[_r0:_r1])) if _r0 != -1 and _r1 != -1 else 0
    if body_bytes > AGENTS_BODY_BYTES_CAP:
        fails.append("体积窗口 C9: AGENTS.md 正本 %d B > 48KB 预算（防 Agent 懒读·W1148 立式）"
                     "——修法=摘要层下放（铁律细节迁 L2 pitfalls/gates·宪法只留恒真高频短句）" % body_bytes)
    if rules > AGENTS_RULES_CAP:
        fails.append("体积窗口 C9: AGENTS.md 铁律 %d 条 > 30 条上限（W1148 立式）"
                     "——新增铁律须等量精简旧条目（合并/下放），或并入既有条目正文" % rules)
    return fails


def _handover_face(t):
    """HANDOVER 面判据：概要块计数 + C7-4/5/6 + C6 → (extra 文本, extra_fails)。

    W1120：从 collect() 等价拆出（结构档宽档阈值：复杂度 21 > 15 / 分支 22 > 16）。
    拆分只做结构搬迁·判据与文案逐字不变（既有单测 test_c7_* 与 test_footnote_* 覆盖）。
    """
    h1 = t.find("## 一、当前进度")
    pm = t.find("> 历史概要（W")
    blocks = len(RE_HANDOVER_BLOCK.findall(t[h1:pm])) if 0 <= h1 < pm else -1
    extra = "  概要块 %d" % blocks
    extra += "（>6 须滚·W511 留 5 版口径）" if blocks > 6 else ""
    fails = []
    if not re.search(r"当前 HEAD = W\d{3,4}（[^）]*；详见 CHANGELOG）。", t):
        fails.append(
            "体积窗口 C7: HANDOVER「当前 HEAD」句形态失配（W973 清理批实证·级联下批锚点被破坏）"
            "——修法=恢复「当前 HEAD = W###（…；详见 CHANGELOG）。」")
    # W1555：「最后更新」链条目判据已收敛到 utils.update_chain（HANDOVER+TODOS 同源·
    # 原内联 regex 只认 HANDOVER 且与登记面闸/裁剪器三套口径）——collect() 统一调用。
    if blocks > 6:
        fails.append(
            "体积窗口 C7: HANDOVER 概要块 %d > 6（里程碑只插不旋·W961/W963 积 19 块实证）"
            "——修法=走 batch_cascade 滚动淘汰最老块" % blocks)
    # W1555 根修：历史概要指针行只做指针——滚动履历此前逐批追加成 348 字长行（W1341→W1533）
    for pl in [ln for ln in t.splitlines() if ln.lstrip().startswith("> 历史概要（")]:
        if re.search(r"滚动：W\d", pl):
            fails.append(
                "体积窗口 C7: HANDOVER 历史概要指针行含滚动履历——只做指针，逐批履历写 CHANGELOG")
        if len(pl) > 160:
            fails.append(
                "体积窗口 C7: HANDOVER 历史概要指针行 %d 字 > 160——只做指针（履历写 CHANGELOG）" % len(pl))
    hkb = len(t.encode("utf-8")) / 1024
    if hkb > 45:
        fails.append(
            "体积窗口 C6: HANDOVER.md %.1f KB > 45 KB——五区只进不出复发"
            "（W973 契约·修法=已完成条目清除+叙事迁 HANDOVER-ARCHIVE+指针化）" % hkb)
    return extra, fails


def _agents_face(t):
    """AGENTS 面判据：版本脚注体积 + C3 + C4 → (extra 文本, extra_fails)。

    W1120：从 collect() 等价拆出（fs<0 时两段判据皆不执行·与原实现同口径）。
    """
    fs = t.find("*本文件由")
    if fs < 0:
        return "", []
    # W1137 根修：find('\n') 为 -1（脚注=末行且无换行尾·AGENTS.md 恒为该形态）时
    # t[fs:-1] 会把末字节剥掉——本仓固定尾句的收尾「*」被吞 ⇒ 剥家具失败 ⇒ 条目恒 +19 字误判
    # （往批 note 短未触顶·W1137 note=119 首踩）。末行无换行时取到文件尾。
    _nl = t.find("\n", fs)
    fline = t[fs:] if _nl == -1 else t[fs:_nl]
    fkb = len(fline.encode("utf-8")) / 1024
    extra = "  版本脚注 %.1f KB" % fkb
    fails = []
    if fkb > 4:
        fails.append(
            "体积窗口 C3: AGENTS.md 版本脚注 %.1f KB > 4 KB——滚动器切分失明或条目超长"
            "（W964 定形契约·修法=双形态切分+条目 ≤300 字+存量迁归档）" % fkb)
    # W965 C4：逐条定形判据（比聚合 4KB 更细——五条各 290 字的脚注可绕过 C3）
    # W999 修：原嵌在 HANDOVER>45KB 分支内——死门控（HANDOVER 瘦身后 C4 永不执行）
    # W1014：判据抽出为 check_footnote_shape（纯函数·供单测证伪），口径与写入侧对齐
    bad = check_footnote_shape(fline)
    if bad:
        fails.append(
            "体积窗口 C4: AGENTS.md 脚注 %d 条违规定形（W965 逐条判据·W1014 剥固定尾句后计）：%s"
            % (len(bad), "；".join(bad[:3])))
    return extra, fails


def _version_line_anchors():
    """C7-1/2/3：三文档版本行锚尾 → extra_fails 列表（锚尾是下批级联的 regex 依赖）。

    W1120：从 collect() 等价拆出（文件缺失仍静默跳过·归 C5/C4-f 等既有判据管）。
    """
    c7_faces = (
        ("README.md",
         r"(?m)^> \*\*当前批次 W\d{3,4}（20\d{2}-\d{2}-\d{2}）\*\*：.*·A1-A6", "锚尾 ·A1-A6"),
        ("STRUCTURE.md",
         r"(?m)^> 当前批次：W\d{3,4}（20\d{2}-\d{2}-\d{2}）— .*—\s*A1-A6", "锚尾 —A1-A6"),
        (os.path.join("docs", "00-导读", "项目说明.md"),
         r"(?m)^> 当前批次 W\d{3,4}（20\d{2}-\d{2}-\d{2}）：.*·详细变更见", "锚尾 ·详细变更见"),
    )
    fails = []
    for rel, pat, tail_name in c7_faces:
        try:
            ft = _read(rel)
        except OSError:
            continue  # 文件缺失归 C5/C4-f 等既有判据管
        if not re.search(pat, ft):
            fails.append(
                "体积窗口 C7: %s 版本行 %s 失配（手搓破坏级联锚点·W955/W961/W963 实证）"
                "——修法=恢复「当前批次 W###（日期）：…%s」形态或走 batch_cascade 级联" % (rel, tail_name, tail_name))
    return fails


def gate_lines():
    """门禁入口：返回 (FAIL 清单, 输出行)。"""
    counts, lines, extra_fails = collect()
    sizes, size_lines = _collect_sizes()
    return evaluate(counts) + evaluate_sizes(sizes) + extra_fails, lines + size_lines


def main() -> int:
    ap = argparse.ArgumentParser(description="治理文档体积窗口门禁（W960）")
    ap.add_argument("--report", action="store_true", help="只报不判（exit 0）")
    ap.add_argument("--gate", action="store_true", help="门禁模式（W1232 第 74 槽挂载·缺省即判红·此旗标为显式标记）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    fails, lines = gate_lines()
    for line in lines:
        print(line)
    if args.report:
        return 0
    if fails:
        for f in fails:
            print("FAIL ", f)
        print("---- 第 74 门禁 治理文档体积窗口：%d FAIL（修法=按各 FAIL 行内指引跑对应归档工具）----" % len(fails))
        return 1
    print("---- 第 74 门禁 治理文档体积窗口：0 FAIL（窗口 %s）----" % WINDOWS)
    return 0


def _self_test_size_threshold(fails):
    """W1120 体积第二阈值自测（W1583 起 CHANGELOG 退役面反向锁）。"""
    cap = MAX_DOC_BYTES
    at = {rel: cap for rel in WINDOWS}
    if evaluate_sizes(at) != []:
        fails.append("负样本：恰好等于字节上限必须 0 FAIL")
    ledger_rel = [rel for rel in WINDOWS if rel not in BYTE_WINDOW_RETIRED][0]
    over = dict(at)
    over[ledger_rel] = cap + 1
    out_sz = evaluate_sizes(over)
    if len(out_sz) != 1 or "C8" not in out_sz[0] or "archive_segments" not in out_sz[0]:
        fails.append("超字节上限（非退役面）必须恰好 1 条 C8 FAIL 且指引 archive_segments")
    over2 = dict(at)
    over2[list(WINDOWS)[0]] = cap + 1
    if evaluate_sizes(over2) != []:
        fails.append("W1583 退役面：CHANGELOG 超字节上限必须 0 FAIL（BYTE_WINDOW_RETIRED）")
    if evaluate_sizes({}) == []:
        fails.append("负样本：体积不可读必须 fail-closed 判红（禁静默跳过）")


def _self_test() -> int:
    fails = []

    # count_segments：两种段标题形态
    cl = "\n".join(["### W958（2026-10-26）：a", "x", "### W957（2026-10-26）：b",
                    "### v2.3.9（2026-08-01）：W900 c", "尾巴"])
    if count_segments(cl, "changelog") != 3:
        fails.append("changelog 段计数应 3（含旧 v 前缀形态）")
    fi = "\n".join(["## W958 标题（2026-10-26）", "| a | b |", "## W957 标题（d）"])
    if count_segments(fi, "file-index") != 2:
        fails.append("file-index 段计数应 2")

    # evaluate：窗口边界（SEG_WINDOW 过 / +1 红）+ 缺文件 fail-closed
    w = SEG_WINDOW
    if evaluate({"CHANGELOG.md": w, os.path.join("scripts", "output", "file-index.md"): w, os.path.join("docs", "00-导读", "W批次编号对账表.md"): LEDGER_WINDOW}) != []:
        fails.append("负样本：恰在窗口上必须 0 FAIL")
    out = evaluate({"CHANGELOG.md": w + 1, os.path.join("scripts", "output", "file-index.md"): 5, os.path.join("docs", "00-导读", "W批次编号对账表.md"): LEDGER_WINDOW})
    if len(out) != 1 or str(w + 1) not in out[0]:
        fails.append("窗口 +1 段必须恰好产出 1 条 FAIL 且带计数")
    if evaluate({}) == []:
        fails.append("负样本：文件缺失必须 fail-closed 判红（禁静默跳过）")

    # 修法指引分治（W976）：台账超窗必须指向 archive_ledger_rows（段式工具不管台账）
    out_led = evaluate({"CHANGELOG.md": w, os.path.join("scripts", "output", "file-index.md"): w,
                        os.path.join("docs", "00-导读", "W批次编号对账表.md"): LEDGER_WINDOW + 1})
    if len(out_led) != 1 or str(LEDGER_WINDOW + 1) not in out_led[0] or "archive_ledger_rows" not in out_led[0]:
        fails.append("台账超窗必须恰好 1 条 FAIL 且指引 archive_ledger_rows")

    # ---- W1120 体积第二阈值（字节）·判据须可证伪（W1583 起抽独立函数） ----
    _self_test_size_threshold(fails)

    # W1555：交接链判据（条目 ≤3 · 单条 ≤40 字 · 禁验证细节）——正负样本自证
    ok_line = ("> 最后更新：2026-12-28（W1554 T13 四样板落地）·2026-12-28（W1553 T12 双品牌令牌）"
               "·2026-12-27（W1551 INV-20 根因清偿）·（W1550 及更早批次详见 CHANGELOG.md）")
    if _uc.check_line(ok_line, "TODOS.md") != []:
        fails.append("正样本：3 条合法链必须 0 FAIL（指针不计条目）")
    bad4 = ok_line.replace("·2026-12-27（W1551 INV-20 根因清偿）", "·2026-12-27（W1551 a）·2026-12-26（W1550 b）")
    if not any("> 3" in f for f in _uc.check_line(bad4, "TODOS.md")):
        fails.append("负样本：4 条 > 3 必须判红")
    long_entry = "> 最后更新：2026-12-28（W1554 T13 四样板落地" + "x" * 30 + "）"
    if not any("> 40" in f for f in _uc.check_line(long_entry, "TODOS.md")):
        fails.append("负样本：单条 >40 字必须判红")
    if not any("判据=" in f for f in _uc.check_line("> 最后更新：2026-12-28（W1554 判据=全绿）", "TODOS.md")):
        fails.append("负样本：条目含验证细节必须判红")

    print()
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：计数两形态 + 窗口边界 + 缺件 fail-closed（判据可证伪）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
