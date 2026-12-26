#!/usr/bin/env python3
"""聚合数字统计器 stats（W703 建·W704 实体化）——从磁盘实算生成 scripts/output/stats.json（tracked）。

第 31 门禁 C5（check_doc_sync.py 聚合数字对账）的基准真值：治理文档现役叙述面中的
高危聚合句式与 <!--stats:KEY--> 实体标记一律与本文件产物对账，不一致 = FAIL。
第 31 门禁 C5d（W718 挂载）：本脚本 --check（stats.json vs 磁盘实算）由 doc-sync 每批
verify 恒跑背书——「检查过零差异」有机器记录，「漂移未刷新」当场红（W715 漏 --w 实例的防线）。

实体化形态（W704·用户方案「数字制度化」）：每个键 = {value, domain, generator,
introduced_by, last_changed_by}——数字有身份（可正查来源、可反查 W 号）。
变更史落 scripts/output/stats-changelog.json（重跑时 diff 旧值自动追加·--w 记批次），
stats-index.md（W→stats key 反向索引·与 file-index 同构）随史重渲染。

变更史 schema（stats-changelog-v1·W718）：{"_schema", "_field_notes", "entries": [
  {w, date, time, changes: [{key, from, to}], note?}]}——时序流水账（append-only·
只记值变更；零差异检查不入史，由 C5d 门禁与 CHANGELOG 验证栏背书）；按 W 反查用
stats-index.md 反向段（本文件渲染产物）。首条 W704（changes=[]）系建账批开发迭代
产物（终版条件式 append 不可产生·首入库时已在），保留作建账时点标记（note 注明）。

用法：python scripts/stats.py [--w W704]   # 生成/刷新 stats.json + 变更史 + 反向索引
      python scripts/stats.py --check      # 与磁盘现存 stats.json 对比（应零差异·自证）
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

# W894：目标提交树口径（git ls-files）——同目录模块·无需 sys.path 调整
import tracked_files as tf

RE_STAT_MARK = re.compile(r"(?P<num>\d+)\s*[页项篇个类]?\s*(?P<mark><!--stats:(?P<key>[a-z_0-9]+)-->)")  # 与 check_doc_sync.RE_STATS_MARK 同源（W704·key 含数字 a1_a6_docs 形态）

# P-44-05 主叙述面（与 check_doc_sync.C5_DOC_NAMES 同源·六文件 + CHANGELOG 口径块）
C5_MAIN_FILES = (
    "README.md", "STRUCTURE.md", "AGENTS.md", "CONTRIBUTING.md",
    os.path.join("docs", "00-导读", "项目说明.md"),
    os.path.join("docs", "00-导读", "统计口径说明.md"),
)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "output", "stats.json")
HIST = os.path.join(HERE, "output", "stats-changelog.json")
INDEX = os.path.join(HERE, "output", "stats-index.md")


CONTENT_DIRS = ["01-全书逐回解读", "02-人物深度分析", "03-主题与情节专题", "04-文化与历史背景", "05-诗词歌赋", "06-个人随笔"]
INLINED_MARK = "(tokens.css + system.css)"  # inline_css.py 注入的标记行特征
HIST_SCHEMA = "stats-changelog-v1"  # W718：变更史结构版本（旧 list 形态 load 时自动迁移）

HIST_FIELD_NOTES = {  # v1 自描述（W718 挑刺第十六次 P1-3/P2：防手工维护漂移+声明查找分工）
    "shape": "时序流水账（append-only·只记值变更）·按 W 反查用 stats-index.md 反向段（本文件渲染产物）",
    "w": "产生变更的批次号（建账前/未记批为 null）",
    "date": "YYYY-MM-DD",
    "time": "HH:MM:SS（W718 起·迁移旧条目为 null）",
    "changes": "值变更 [{key, from, to}]（from/to 为 int·建账前旧值 null）",
    "note": "可选·人工考古注（如首条 W704 建账时点标记）",
    "checks": "零差异检查不入本文件——第 31 门禁 C5d（stats --check 对账·W718 挂载）每批 verify 恒跑背书，检查记录权威载体=verify 输出与 CHANGELOG 验证栏",
}


def migrate_hist(raw):
    """变更史形态归一：旧 list → v1 dict（_schema+_field_notes+entries）；v1 原样返回。
    迁移时补 time=None 与 W704 建账条目来源 note（W718 考古：终版条件式 append 不可产生该
    空条目，系建账批开发迭代产物·首入库时已在——保留作建账时点标记，不删史）。"""
    if isinstance(raw, dict) and raw.get("_schema") == HIST_SCHEMA:
        return raw, False
    entries = [dict(e) for e in raw] if isinstance(raw, list) else []
    for e in entries:
        e.setdefault("time", None)
        if e.get("w") == "W704" and e.get("changes") == []:
            e["note"] = "建账批空变更时点标记（W704 批开发迭代产物·终版条件式 append 不可产生·W718 考古注）"
    return {"_schema": HIST_SCHEMA, "_field_notes": HIST_FIELD_NOTES, "entries": entries}, True

# 实体元数据（W704 登记制：新键必须在此登记 domain 与口径起点；introduced_by=口径首次定义批次，
# 即「该数字成为正式对账口径」的批次——非历史首次出现批次·语义见 stats-index 表头注·W716 补明）
META = {
    "html_total": {"domain": "site/**/*.html（递归全站）", "introduced_by": "W459"},
    "site_data_html": {"domain": "site/data/*.html", "introduced_by": "W459"},
    "site_en_html": {"domain": "site/en/*.html", "introduced_by": "W528"},
    "site_root_html": {"domain": "site/*.html", "introduced_by": "W459"},
    "site_reader_html": {"domain": "site/reader/**/*.html", "introduced_by": "W593"},
    "visualization_pages": {"domain": "site/data_html − _shell.html", "introduced_by": "W459"},
    "csp_covered": {"domain": "html_total − _template.html（generate_csp TEMPLATE_EXCLUDE）", "introduced_by": "W459"},
    "scan_files": {"domain": "html_total − _template.html − _shell.html（check_js_syntax/check_structure）", "introduced_by": "W459"},
    "seo_scanned": {"domain": "html_total − 两模板壳（check_seo_head SEO_EXCLUDE）", "introduced_by": "W591"},
    "inline_css_pages": {"domain": "site 全树含 INLINED 标记页", "introduced_by": "W459"},
    "gate_count": {"domain": "scripts/verify_delivery.py「第 N 槽/门禁」max", "introduced_by": "W493"},
    "a1_a6_docs": {"domain": "docs/01-06 六板块顶层内容 .md（排除 README）", "introduced_by": "W505"},
    "a4_docs": {"domain": "docs/03-主题与情节专题/*.md（排除 README）", "introduced_by": "W722"},  # W722：A4 计数实体化（三处同改·用户裁决 6A）
    # W904：C5c 收敛——分板块/分层板块键（口径对齐 a4_docs：顶层 .md 排 README；STRUCTURE A5「4 篇」陈旧值即由本批键当场纠正）
    "a2_docs": {"domain": "docs/06-个人随笔/*.md（排除 README）", "introduced_by": "W904"},
    "a3_docs": {"domain": "docs/02-人物深度分析/*.md（排除 README）", "introduced_by": "W904"},
    "a5_docs": {"domain": "docs/04-文化与历史背景/*.md（排除 README）", "introduced_by": "W904"},
    "a6_docs": {"domain": "docs/05-诗词歌赋/*.md（排除 README）", "introduced_by": "W904"},
    "learn_docs": {"domain": "docs/07-学以致用/*.md（排除 README）", "introduced_by": "W904"},
    "cognition_docs": {"domain": "docs/08-提升认知/*.md（排除 README）", "introduced_by": "W904"},
    "spirit_docs": {"domain": "docs/09-精神塑造/*.md（排除 README）", "introduced_by": "W904"},
    "methodology_docs": {"domain": "docs/10-方法论沉淀/*.md（含索引 README）", "introduced_by": "W070"},
    "script_classes": {"domain": "scripts/[A-Z]_* 类目录数", "introduced_by": "W528"},
    "report_docs": {"domain": "docs/11-方案报告/**/*.md（含索引 README·W757 目录改名与子目录化）", "introduced_by": "W737"},
    # W830：测试集收集数实体化——原 pytest.ini 头注「602 passed」字面量无任何对账，
    # W830 审查实证其漂移至 770（W808 测试三件套 + W816/W825 修复批新增）而无门禁兜底
    "pytest_collected": {"domain": "pytest --collect-only -q 收集数（tests/e2e 浏览器套件按 pytest.ini addopts 排除·W401 决议）", "introduced_by": "W830"},
    # W1053 M-02（W1046 方案）：豁免/白名单存量实体化——「豁免只增不减」的度量基础
    "w864_entries": {"domain": "scripts/output/_w0864_accent_exemptions.json batches[].exemptions 条目合计", "introduced_by": "W1053"},
    "icon_allowlist_entries": {"domain": "scripts/output/_w0949_icon_field_allowlist.json 顶层数组长度", "introduced_by": "W1053"},
    # W1215：坑位计数族（取数面 = check_doc_sync.pitfall_theme_counts·计数链生成器化）
    "pitfalls_total": {"domain": "pitfalls.md 六主题实测条目之和（E-NN 本体口径）", "introduced_by": "W1215"},
    "pitfalls_css": {"domain": "pitfalls.md 主题「CSS / 视觉渲染」实测条目数", "introduced_by": "W1215"},
    "pitfalls_js": {"domain": "pitfalls.md 主题「JS / CSP / 运行时」实测条目数", "introduced_by": "W1215"},
    "pitfalls_git": {"domain": "pitfalls.md 主题「git / 提交 / 并发」实测条目数", "introduced_by": "W1215"},
    "pitfalls_cascade": {"domain": "pitfalls.md 主题「级联 / CHANGELOG」实测条目数", "introduced_by": "W1215"},
    "pitfalls_data": {"domain": "pitfalls.md 主题「数据 / 内容可信度」实测条目数", "introduced_by": "W1215"},
    "pitfalls_flow": {"domain": "pitfalls.md 主题「流程 / 协作 / 取证」实测条目数", "introduced_by": "W1215"},
}


def _exemption_count(rel_path, list_key=None):
    """豁免簿条目实算（W1053 M-02·W1046 方案）：豁免/白名单存量纳入 stats 对账。

    fail-closed（W830 同语义）：文件缺失/解析失败 → RuntimeError——豁免簿是 tracked 件，
    缺失即仓库状态异常，禁静默 0 掩盖。
      · _w0864_accent_exemptions.json：dict.batches[W#].exemptions 列表合计（实测 256）；
      · _w0949_icon_field_allowlist.json：顶层数组长度（实测 71）。
    """
    fp = os.path.join(ROOT, rel_path)
    try:
        with open(fp, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as exc:
        raise RuntimeError("豁免簿读取失败 %s：%s" % (rel_path, exc)) from exc
    if list_key:
        try:
            return sum(len(seg.get(list_key, [])) for seg in d["batches"].values())
        except (AttributeError, TypeError) as exc:
            raise RuntimeError("豁免簿形态漂移 %s（期望 batches[].%s 列表）：%s" % (rel_path, list_key, exc)) from exc
    if not isinstance(d, list):
        raise RuntimeError("豁免簿形态漂移 %s（期望顶层数组）" % rel_path)
    return len(d)


def _pytest_collected():
    """pytest 收集数实算（W830）：`--collect-only -q` 解析末行「N tests collected」。

    fail-closed：pytest 不可用 / 收集失败 / 解析失败 → RuntimeError（调用方转 FAIL·判据未执行即红·
    与「不允许从未运行/从未通过的门禁存在」铁则同族）——禁静默返回 None 写坏 stats.json。
    """
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", "-q"],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("pytest --collect-only 执行失败：%s" % exc) from exc
    m = re.search(r"(\d+) tests? collected", (r.stdout or "") + (r.stderr or ""))
    if r.returncode != 0 or not m:
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
        raise RuntimeError(
            "pytest --collect-only rc=%s 且无 collected 行（尾行：%s）" % (r.returncode, tail[-1][:120] if tail else "无输出")
        )
    return int(m.group(1))


def build():
    """目标提交树实算（W894·用户批准根修）：返回 {key: value} 平面值（实体包装在 main 做）。

    W894 起实算基准从「物理工作树扫描」改为「Git 索引（`git ls-files`）」——索引
    = 已跟踪 + 已暂存新增 = **将要入库的内容**。并行批的未落库件（未跟踪）因此
    不再把计数算高 ⇒ 本地 `--check` 不再因他方在途件判红、CI 侧口径一致。

    口径细节：
      · `htmls` 等价原 `glob(site/**/*.html)`（含 _template/_shell 两个模板壳）；
      · `inlined` 仍逐文件读内容（判 INLINED 标记）——读取对象限定在索引内文件；
      · `classes` 原为 `scripts/` 下首字母大写的**目录**数（磁盘口径）→ 改为
        「索引内 scripts/<Dir>/ 下有文件」的目录数（未跟踪目录不计入）。
    """
    tracked = tf.tracked_files()

    def _in(prefix: str, suffix: str, direct: bool = False) -> list[str]:
        out = []
        for p in tracked:
            if not p.startswith(prefix) or not p.endswith(suffix):
                continue
            rest = p[len(prefix):]
            if direct and "/" in rest:
                continue
            out.append(p)
        return out

    htmls_rel = _in("site/", ".html")
    htmls = [os.path.join(ROOT, p) for p in htmls_rel]
    data_htmls_rel = _in("site/data/", ".html", direct=True)
    template_n = sum(1 for p in htmls_rel if os.path.basename(p) == "_template.html")
    shell_n = sum(1 for p in htmls_rel if os.path.basename(p) == "_shell.html")

    inlined = 0
    for p in htmls:
        try:
            with open(p, encoding="utf-8", errors="ignore") as f:
                if INLINED_MARK in f.read():
                    inlined += 1
        except OSError:
            continue

    with open(os.path.join(HERE, "verify_delivery.py"), encoding="utf-8") as f:
        gate_max = max(int(x) for x in re.findall(r"第\s*(\d+)\s*(?:槽|门禁)", f.read()))

    a1_a6 = 0
    for d in CONTENT_DIRS:  # W1215 随档根修：原 genexp 套 list-comp 触 guardrails 嵌套档（改显式循环·语义等价）
        a1_a6 += sum(
            1 for p in _in("docs/%s/" % d, ".md", direct=True)
            if not os.path.basename(p).startswith("README")
        )  # 口径对齐 verify 第 3 门禁：板块顶层内容 .md（排除各板块 README.md·615=621-6）
    a4 = len([p for p in _in("docs/03-主题与情节专题/", ".md", direct=True)
              if not os.path.basename(p).startswith("README")])
    methodology = len(_in("docs/10-方法论沉淀/", ".md", direct=True))
    _sec = lambda d: len([p for p in _in(d, ".md", direct=True) if os.path.basename(p).lower() not in ("readme.md", "index.md")])  # noqa: E731  # W904 分板块键同口径
    a2_docs, a3_docs, a5_docs, a6_docs = _sec("docs/06-个人随笔/"), _sec("docs/02-人物深度分析/"), _sec("docs/04-文化与历史背景/"), _sec("docs/05-诗词歌赋/")
    learn_docs, cognition_docs, spirit_docs = _sec("docs/07-学以致用/"), _sec("docs/08-提升认知/"), _sec("docs/09-精神塑造/")
    classes = sorted({p.split("/")[1] for p in tracked
                      if p.startswith("scripts/") and p.count("/") == 2
                      and p.split("/")[1][:1].isalpha() and p.split("/")[1][:1].isupper()})

    return {
        "html_total": len(htmls_rel),
        "site_data_html": len(data_htmls_rel),
        "site_en_html": len(_in("site/en/", ".html", direct=True)),
        "site_root_html": len(_in("site/", ".html", direct=True)),
        "site_reader_html": len(_in("site/reader/", ".html")),
        "visualization_pages": len(data_htmls_rel) - shell_n,
        "csp_covered": len(htmls_rel) - template_n,
        # W716：两键当前同算式系近似实算——分母以各器实际排除集为准（三器现同分母=全站减两模板壳），
        # 某器排除面将来变化时须同批改本算式（scan_files/seo_scanned 为两门禁独立分母·刻意不合并）
        "scan_files": len(htmls_rel) - template_n - shell_n,
        "seo_scanned": len(htmls_rel) - template_n - shell_n,
        "inline_css_pages": inlined,
        "gate_count": gate_max,
        "a1_a6_docs": a1_a6,
        "a4_docs": a4,
        "a2_docs": a2_docs, "a3_docs": a3_docs, "a5_docs": a5_docs, "a6_docs": a6_docs,  # W904
        "learn_docs": learn_docs, "cognition_docs": cognition_docs, "spirit_docs": spirit_docs,
        "methodology_docs": methodology,
        # json_count 键已移除（W716）：scripts/output/data/ 系 gitignored 本地产物（.gitignore:59），
        # 依赖它的键在无本地产物环境 --check 必红，违反「tracked 基准 CI 可复现」原则（W703 声明对它不成立）
        "script_classes": len(classes),
        "report_docs": len(_in("docs/11-方案报告/", ".md")),
        "pytest_collected": _pytest_collected(),  # W830：fail-closed（ RuntimeError → main 转 FAIL）
        # W1053 M-02（W1046 方案）：豁免/白名单存量实体化——「豁免只增不减」的度量基础，
        # C5b 标记自动跟随（登记面引用 <!--stats:w864_entries--> 等即被对账）。
        "w864_entries": _exemption_count("scripts/output/_w0864_accent_exemptions.json", "exemptions"),
        "icon_allowlist_entries": _exemption_count("scripts/output/_w0949_icon_field_allowlist.json"),
        # W1215：坑位计数链生成器化（取数面复用 check_doc_sync.pitfall_theme_counts·引用不复制）——
        # pitfalls 段头 / AGENTS 分项行 / 各治理文档总数标记由 sweep 自动跟随，「9 处手工同步」退役；
        # 未知主题名在 _pitfall_stats 内直接抛出（fail-closed）
        **_pitfall_stats(),
    }


def _pitfall_stats():
    """坑位计数族（W1215·取数面 = check_doc_sync.pitfall_theme_counts 单一事实源）。

    返回 {pitfalls_total: N, pitfalls_<theme>: N×6}。未知主题名直接抛 KeyError
    （新主题须先在 check_doc_sync.PITFALL_THEME_KEYS 登记键名·fail-closed 防静默漏扫）。
    """
    import check_doc_sync as _cds
    _declared, _actual = _cds.pitfall_theme_counts()
    out = {"pitfalls_total": sum(_actual.values())}
    for _name, _n in _actual.items():
        _key = _cds.PITFALL_THEME_KEYS.get(_name)
        if _key is None:
            raise KeyError(
                "pitfalls.md 出现未登记主题「%s」——先在 check_doc_sync.PITFALL_THEME_KEYS 登记键名" % _name
            )
        out[_key] = _n
    return out


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def render_index(hist, entities):
    """stats-index.md：正向（key 卡）+ 反向（W→变更·倒序）·与 file-index 同构。"""
    lines = [
        "# stats 反向索引（W704 建·与 file-index 同构的第二实体索引）",
        "",
        "> 由 `python scripts/stats.py` 自动生成·禁手改；变更史=scripts/output/stats-changelog.json。",
        "> 正向：给定 stats key 查口径与来路；反向：给定 W 号查它变更了哪些数字。",
        "",
        "## 正向：stats key 实体卡",
        "",
        # W716 字段语义注：三字段（introduced_by/last_changed_by 为批次视角·generator 恒同值故省略列）。
        # W1443（L-24 根修）：注释必须放在表格**之前**——Markdown 表头分隔行与数据行之间插入
        # 非表格行会令表格渲染断裂（原位置在 `|---|---|` 之后、首条数据之前）。
        "> **字段语义（W716 注）**：`introduced_by`=口径首次**正式化**批次（非历史首次出现批次）；`last_changed_by`=stats.py **检出**值变更的最近批次（建账前变更不记，如 site/reader 621→622 系主题枢纽页批次新增、早于建账）；`generator` 恒为 `scripts/stats.py` 故省略列。",
        "",
        "| key | value | domain | introduced_by | last_changed_by |",
        "|---|---|---|---|---|",
    ]
    for k in sorted(entities):
        e = entities[k]
        lines.append("| %s | %s | %s | %s | %s |" % (k, e["value"], e["domain"], e["introduced_by"], e["last_changed_by"]))
    lines += ["", "## 反向：W → stats key 变更（新→旧）", ""]
    for entry in reversed(hist["entries"]):
        w = entry.get("w") or "（未记 W）"
        stamp = entry.get("date", "")
        if entry.get("time"):
            stamp += " " + entry["time"]
        lines.append("### %s（%s）" % (w, stamp))
        if entry.get("note"):
            lines.append("- 注：%s" % entry["note"])
        for ch in entry.get("changes", []):
            lines.append("- %s: %s → %s" % (ch["key"], ch["from"], ch["to"]))
        if not entry.get("changes"):
            lines.append("- （无变更·例行重跑）")
        lines.append("")
    with open(INDEX, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def sweep_markers(values, files=None, narrow_pred=None):
    """P-44-05：C5b 对账面 stats 标记自动跟随实算源——登记面零手工。

    面 = check_doc_sync 权威面：C5_DOC_NAMES 六文件 + CHANGELOG 口径块 + c5b_extra_surfaces()
    （pytest.ini / site/index.html / docs/11-方案报告 递归排除 计划方案）。只更新**本批重算键**
    的前置数字；历史冻结面天然不在面上。CHANGELOG 特殊约束：只扫首个「### W」段之前的
    口径块——历史段含字面标记叙述（W913 段「615<!--stats:a1_a6_docs-->」实证），整文件扫必污染。

    返回 (更新数, 明细行)。

    W1215 增补：pitfalls.md **正本**以**窄域**入面——只扫 `### ` 主题段头行（正文含历史示例
    标记，E-195 引用「615<!--stats:a1_a6_docs-->」实证叙述，整文件 sub 必误改历史叙述）；
    段头声明数字与实值的对齐另由 C5e 声明↔实测对拍兜底（双网各司其职）。窄域按 **ROOT 相对
    路径恰为 pitfalls.md 或落在 docs/agent/archive-criteria/pitfalls-topics/ 下** 判定（W1215 实证：basename
    判定会把 docs/agent/pitfalls.md 跳转壳误伤成窄域 ⇒ 壳的计数标记漏 sweep ⇒ C5b 假红；
    W1291：六主题正本迁入后窄域判定一并迁，否则段头声明永久滞后 ⇒ C2/C3 判红）；
    narrow_pred 可注入供单测。
    """
    import check_doc_sync as _cds  # 同目录·取权威面定义（面漂移=门禁与跟随同源漂移）

    if narrow_pred is None:
        def narrow_pred(fp):
            try:
                rel = os.path.relpath(fp, ROOT).replace("\\", "/")
            except ValueError:  # 跨盘（pytest tmp 在别盘）——非正本 ⇒ 全扫
                return False
            # W1291：六主题正本迁入后，**窄域判定须一并迁**——此前只认「路径恰为 pitfalls.md」
            # ⇒ 六主题正本段头标记永不入 sweep 面 ⇒ 段头声明永久滞后 ⇒ C2/C3 判红
            # （W1290 拆分遗留：当时声明==实算，缺口隐形；本批加 E-315 即暴露）。
            if rel == "pitfalls.md":
                return True
            return rel.startswith("docs/agent/archive-criteria/pitfalls-topics/") and rel.endswith(".md")

    if files is None:
        files = [os.path.join(ROOT, rel) for rel in C5_MAIN_FILES]
        files.append(os.path.join(ROOT, "CHANGELOG.md"))
        files += _cds.c5b_extra_surfaces()
        files.append(os.path.join(ROOT, "pitfalls.md"))  # W1215：段头主题计数窄域 sweep
        # W1291：六主题正本入面（正本迁到 docs/agent/archive-criteria/pitfalls-topics/ 后，段头声明与契约段
        # 「同族」行的 stats 标记若不入 sweep 面 ⇒ 永久滞后 ⇒ C2/C3 判红）——文件清单引用
        # check_doc_sync.PITFALL_TOPIC_FILES 单一事实源（禁复制清单）。
        files += [os.path.join(ROOT, _rel) for _rel in _cds.PITFALL_TOPIC_FILES.values()]
    updated, details = 0, []
    for fp in files:
        if not os.path.isfile(fp):
            continue
        with open(fp, encoding="utf-8", newline="") as fh:
            text = fh.read()
        if os.path.basename(fp) == "CHANGELOG.md":
            # W1232 域修正：级联滚动把现役段推到文件最顶后，头部口径块被挤进
            # ## [Unreleased] 段（实证：口径块现居 805 行）⇒ 旧截断「首个 ### W 段之前」
            # 恒空 ⇒ C5b 六键恒红。新域 = 首个 ### W 段之前 ∪ [Unreleased] 段体。
            cut = text.find("\n### ")
            head = text[:cut] if cut != -1 else text
            rest = text[cut:] if cut != -1 else ""
            u_start = rest.find("## [Unreleased]")
            if u_start != -1:
                u_end = rest.find("\n### ", u_start + 1)
                seg_end = u_end if u_end != -1 else len(rest)
                head = head + "\n" + rest[u_start:seg_end]
                rest = rest[:u_start] + rest[seg_end:]
            text, tail = head, rest
        else:
            tail = ""
        narrow = narrow_pred(fp)  # W1215：正本只扫 ### 段头行（壳全扫）
        hits = []

        def _sub(m, _hits=hits):
            key = m.group("key")
            want = values.get(key)
            if want is None or str(want) == m.group("num"):
                return m.group(0)
            _hits.append("%s %s→%s" % (key, m.group("num"), want))
            return "%s%s" % (want, m.group("mark"))

        if narrow:
            # 窄域行集合（W1291 定稿）：**行内含 `<!--stats:pitfalls_*` 标记的行**——
            # 即全部**声明面**（根壳「计数」行 + 六主题正本表表格行 + 各主题正本段头条数行
            # + 契约段「同族」分项行）；正文含历史示例标记（a1_a6_docs 等**其他键**），
            # 整文件扫必误改历史叙述 ⇒ 禁宽域。行内判定 ⇒ 新增声明面自动入域，无需再改本处。
            new_text = "\n".join(
                RE_STAT_MARK.sub(_sub, ln) if "<!--stats:pitfalls_" in ln else ln
                for ln in text.split("\n")
            ) + tail
        else:
            new_text = RE_STAT_MARK.sub(_sub, text) + tail
        if hits:
            with open(fp, "w", encoding="utf-8", newline="") as fh:
                fh.write(new_text)
            updated += len(hits)
            try:
                disp = os.path.relpath(fp, ROOT)
            except ValueError:  # 跨盘（pytest tmp 在别盘）——显示用绝对路径
                disp = fp
            details.append("%s：%s" % (disp, "；".join(hits[:6])))
    return updated, details


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w", help="本批 W 号（记入变更史；缺省记 null 并提示）")
    ap.add_argument("--check", action="store_true", help="与磁盘现存 stats.json 对账（应零差异）")
    args = ap.parse_args()

    try:
        values = build()
    except RuntimeError as exc:
        # W830：pytest_collected fail-closed——判据未执行即红（--check 与写盘两路同语义）
        print("FAIL  %s（fail-closed·判据未执行即红·修好 pytest 再跑）" % exc)
        return 1
    old_entities = load_json(OUT, {})
    if args.check:
        diffs = {k: ((old_entities.get(k) or {}).get("value"), v) for k, v in values.items() if (old_entities.get(k) or {}).get("value") != v}
        for k, (o, n) in sorted(diffs.items()):
            print("DRIFT %s: stats.json=%s 磁盘实算=%s" % (k, o, n))
        print(("FAIL  %d 键漂移——重跑 python scripts/stats.py --w <批号> 刷新" if diffs else "OK    stats.json 与磁盘实算零差异（%d 键）") % (len(diffs) or len(values)))
        return 1 if diffs else 0

    today = datetime.date.today().isoformat()
    now = datetime.datetime.now()
    generated_at = now.strftime("%Y-%m-%dT%H:%M:%S")  # W716：补时分秒（同日多批可区分）
    old_plain = {k: (e.get("value") if isinstance(e, dict) else e) for k, e in old_entities.items()}
    changes = [{"key": k, "from": old_plain.get(k), "to": v} for k, v in sorted(values.items()) if old_plain.get(k) != v]
    hist, migrated = migrate_hist(load_json(HIST, []))
    if changes:
        if not args.w:
            print("WARN  检出 %d 键变更但未给 --w——变更史将以 w=null 登记（建议 --w <批号>）" % len(changes))
        hist["entries"].append({"date": today, "time": now.strftime("%H:%M:%S"), "w": args.w, "changes": changes})  # W718：time 字段
        with open(HIST, "w", encoding="utf-8", newline="\n") as f:
            json.dump(hist, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
    elif migrated:
        with open(HIST, "w", encoding="utf-8", newline="\n") as f:  # W718：结构迁移写回（无变更也落盘一次）
            json.dump(hist, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print("OK    变更史已迁移 %s（旧 list → entries·W704 条目补注）" % HIST_SCHEMA)

    entities = {}
    for k, v in values.items():
        old_e = old_entities.get(k) if isinstance(old_entities.get(k), dict) else {}
        last_changed = old_e.get("last_changed_by") or META[k]["introduced_by"]
        if any(c["key"] == k for c in changes):
            last_changed = args.w or last_changed
        entities[k] = {
            "value": v,
            "domain": META[k]["domain"],
            "generator": "scripts/stats.py",
            "introduced_by": META[k]["introduced_by"],
            "last_changed_by": last_changed,
        }
    out = {"_generated": generated_at, "_generator": "scripts/stats.py（W704 实体化·第 31 门禁 C5 对账基准·改口径批次须同批 --w 刷新）", "_format": "entity-v1"}
    out.update(entities)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    render_index(hist, entities)

    sw_n, sw_details = sweep_markers(values)  # P-44-05：标记面跟随实算（C5b 绿由构造保证）
    for d in sw_details:
        print("MARK  %s" % d)

    for k in sorted(values):
        mark = " *" if any(c["key"] == k for c in changes) else ""
        print("%s = %s%s" % (k, values[k], mark))
    print("OK    -> %s%s" % (os.path.relpath(OUT, ROOT), "（变更 %d 键→changelog+index 已更新）" % len(changes) if changes else "（无变更）"))
    print("OK    标记面跟随 %d 处（C5b 对账面·P-44-05）" % sw_n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
