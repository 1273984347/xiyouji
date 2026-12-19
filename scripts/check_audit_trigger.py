#!/usr/bin/env python3
"""check_audit_trigger.py — 对抗式审查触发器（W1000 建·与复盘触发器同族的第三哨）。

背景：W998 批的 subagent 对抗式审查（迁移守恒/门禁实跑/代码缺陷全查）一次抓出
P1×2/P2×4——证明「写哨兵的人也需要被哨兵盯」。本触发器把这类审查从「想起来才派」
变成「每 ≥20 批机器点名」。条款与触发点双件套（W824 纪律·防干扰日志断档模式复发）。

判据（单一·台账即事实源）：
  A1 台账**状态列**含事件 token「对抗审查已派发」的认领行，其**最大 W 号**距当前 max(W) ≥ 20 批 → 触发。
  找不到 token 行 → 按「从未审查」处理，直接触发（fail-closed·宁假警不漏警）。
  含泛词「对抗式审查」但**无 token** 的行只出 NOTE（疑似未打标·不重置计数）——W1003 修（B1）。

口径两条铁则（W1003 定）：
  · **字样 ≠ 事件**：泛词会出现在「修复审查发现的问题」「审查常驻化批」等非派发行里，
    以字样当事件会被无关批次**静默重置计数**（漏警实证：41 批未真审仍判未触发）⇒ 必须用 token；
    且 token **只在状态列认**（整行 grep 会被「描述 token 本身」的行命中·W1004 自伤实证）。
  · **max 而非文件序**：台账允许后补登记/让号（W931/W935），低号行可能排在末尾 ⇒
    取文件末条会把 gap 算错（实证：真实 24 批报 28 批）⇒ 取含 token 行的最大 W 号。
  · **归档同扫**（W1008 补 I2）：台账行按 60 行窗滚动归档到
    `archive/docs/W批次编号对账表-ARCHIVE.md` ⇒ 只读正本会让「审查行已归档」被误判成
    「从未审查」（假警）。判据 = 正本 ∪ 归档 的 token 行取 max。

只提示不拦截：exit 恒 0；派发动作 = 会话按 docs/agent/adversarial-audit-prompt.md
模板派发 subagent，登记行须在**状态列**写 token「对抗审查已派发」才被本器认得。

W1514 模板迭代机械化（用户 2026-12-19 令「模板怎么随项目进展同步更新」）：
  · 模板校准戳门禁：解析头部「上次校准：W####」，`maxW − 校准W ≥ 20` WARN、
    ≥40 preflight FAIL；最近带 token 的审查批 > 校准戳（审查已回写但没刷新戳）亦 WARN；
    戳缺失/不可解析 WARN fail-closed（模板维护条款从「靠人记」改为机器对拍）。
  · 动态上下文生成：`--emit-prompt` 按模板替换 `{{AUDIT_SCOPE}}` / `{{BATCH_CLAIMS}}` /
    `{{CHANGED_SCOPE}}`，自动抽取台账范围、上次审查以来各批声明（CHANGELOG 标题/首条 +
    台账描述）、改动文件（CHANGELOG 文件行 + 在途 touches）与 stats 规模事实。

用法：
  py -3 scripts/check_audit_trigger.py            # 打印状态（exit 0）
  py -3 scripts/check_audit_trigger.py --emit-prompt   # 生成当期派发 prompt（stdout）
  py -3 scripts/check_audit_trigger.py --self-test
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# W1315：台账路径与解析下沉共享层（入口只向下引用·消 preflight ↔ 本器互引成环）
from utils.gate_common import (  # noqa: E402
    ARCHIVE_LEDGER_REL,
    LEDGER_REL,
    ROOT,
    parse_ledger,
)

THRESHOLD = 20
TOKEN = "对抗审查已派发"     # 事件 token（派发会话登记时写入认领行任意格）
LEGACY_WORD = "对抗式审查"   # 泛词——只用于「疑似未打标」提示，不计为事件
TEMPLATE_REL = os.path.join("docs", "agent", "adversarial-audit-prompt.md")
ROLE_TEMPLATES = {
    "closeout": os.path.join("docs", "agent", "closeout-agent-prompt.md"),
    "reconcile": os.path.join("docs", "agent", "reconcile-agent-prompt.md"),
    "text-audit": os.path.join("docs", "agent", "text-audit-agent-prompt.md"),
}
_ROLE_PH_RE = re.compile(r"\{\{([A-Z_]+)\}\}")
CALIB_RE = re.compile(r"上次校准[：:]\s*W(\d{3,4})")
PH_SCOPE = "{{AUDIT_SCOPE}}"
PH_CLAIMS = "{{BATCH_CLAIMS}}"
PH_CHANGED = "{{CHANGED_SCOPE}}"
TEMPLATE_PLACEHOLDERS = (PH_SCOPE, PH_CLAIMS, PH_CHANGED)
_PLACEHOLDER_RE = re.compile(r"\{\{(AUDIT_SCOPE|BATCH_CLAIMS|CHANGED_SCOPE)\}\}")
_RE_CL_SECTION = re.compile(
    r"^###\s+(?:v\d+\.\d+\.\d+（[^）]*）：\s*W(\d+)|W(\d+)（[^）]*）：)\s*(.*)$"
)
_RE_LEDGER_DESC = re.compile(r"^\|\s*W(\d{3,4})\s*\|\s*([^|]+?)\s*\|")


def scan_rows(ledger_text):
    """→ (有 token 的 W 号列表, 只含泛词的 W 号列表)。

    **token 只在「状态列」认**（W1004 收口）：整行 grep 会被「描述这个 token 自己」的行命中——
    本批台账行写「触发器改认事件 token『…』」即把自己判成一次派发（实证自伤）。
    状态列是「这批最后怎么样了」的唯一权威格，描述性文字只会出现在主题/摘要列 ⇒ 位置判定。
    """
    token_ws, legacy_ws = [], []
    for row in parse_ledger(ledger_text)["rows"]:
        status = row.get("status") or ""
        # W1022 修（审查 P1-3·fail-open）：**在途行不计事件**。原实现只认 token 字样，
        # 而认领行在派发时就写「在途（对抗审查已派发·审查中）」⇒ 写一行在途登记即可把
        # 本哨清零，审查中断/丢弃后再不报警（实测 W1022 在途行把「W998 已 23 批」压回 0）。
        # 语义：token 标记的是「已派发这一事实」，但**事件完结**才应重置计数。
        if status.startswith("在途"):
            continue
        if TOKEN in status:
            token_ws.append(row["w"])
        elif LEGACY_WORD in status:
            legacy_ws.append(row["w"])
    return token_ws, legacy_ws


def last_audit_batch(ledger_text):
    """最近一次「已派发」事件的批次号 = 含 token 行的**最大 W 号**；无 → None。

    max 而非文件序：台账允许后补登记/让号，低号行可能追加在末尾（W931/W935 明确合法），
    文件序会把 gap 算歪（W1003 B2 实证：真实 24 批报 28 批）。
    """
    token_ws, _legacy = scan_rows(ledger_text)
    return max(token_ws) if token_ws else None


def evaluate(ledger_text, archive_text=""):
    """→ (触发?, 提示行)。纯逻辑入口供单测。

    archive_text：归档台账（行窗滚动迁出的旧行）——与正本合并后取 token max，
    否则「审查行被归档」会退化成「从未审查」假警（W1008 I2）。
    """
    max_w = parse_ledger(ledger_text)["max_w"]
    merged = ledger_text + "\n" + (archive_text or "")
    token_ws, legacy_ws = scan_rows(merged)
    last = max(token_ws) if token_ws else None
    suspect = sorted(w for w in legacy_ws if w not in token_ws)
    notes = []
    if suspect:
        notes.append("疑似未打标：W%s 提到「%s」但无 token「%s」——不重置计数；若确为审查批请补 token"
                     % ("/W".join(str(w) for w in suspect[-3:]), LEGACY_WORD, TOKEN))
    if max_w is None:
        return True, ["⚠ 对抗审查触发器不可判定：台账无 W 行（fail-closed）"] + notes
    if last is None:
        return True, ["⚠ 对抗审查触发：台账无「%s」登记行（按从未审查处理·fail-closed）——按模板派发"
                      "（docs/agent/adversarial-audit-prompt.md）" % TOKEN] + notes
    gap = max_w - last
    if gap >= THRESHOLD:
        return True, ["⚠ 对抗审查触发：距上次对抗审查（W%d·已派发）已 %d 批 ≥ %d"
                      "——按 docs/agent/adversarial-audit-prompt.md 模板派发 subagent，登记行须写 token「%s」"
                      % (last, gap, THRESHOLD, TOKEN)] + notes
    return False, ["对抗审查触发器：距上次（W%d）%d 批 < %d——未触发" % (last, gap, THRESHOLD)] + notes


HARD_MULTIPLIER = 2


def hard_triggered(ledger_text, archive_text=""):
    """W1164 用户裁决：超阈 1 倍（40 批）⇒ preflight FAIL 硬拦（WARN 债单失灵实证：
    对抗审查 85 批才清偿）。不可判定/从未审查不硬拦（该态走 WARN fail-closed·首装期不卡死）。"""
    merged = ledger_text + chr(10) + (archive_text or "")
    max_w = parse_ledger(merged)["max_w"]
    token_ws, _legacy = scan_rows(merged)
    if max_w is None or not token_ws:
        return False
    return max_w - max(token_ws) >= THRESHOLD * HARD_MULTIPLIER


def parse_template_calibration(template_text):
    """模板头部「上次校准：W####」→ W 号；缺失/不可解析 → None（W1514）。"""
    m = CALIB_RE.search(template_text or "")
    return int(m.group(1)) if m else None


def calibration_evaluate(ledger_text, archive_text="", template_text=""):
    """模板校准戳新鲜度判定（W1514）→ (warn触发?, hard?, 提示行)。

    判据：① 戳缺失/不可解析 → WARN fail-closed（不硬拦）；
    ② maxW − 校准W ≥ 20 → WARN，≥ 40 → FAIL（与审查触发器同阈值）；
    ③ 最近带 token 的审查批 > 校准戳 → WARN（审查已回批但未刷新校准戳）。
    """
    merged = ledger_text + "\n" + (archive_text or "")
    parsed = parse_ledger(merged)
    max_w = parsed["max_w"]
    token_ws, _legacy = scan_rows(merged)
    last_audit = max(token_ws) if token_ws else None
    calib = parse_template_calibration(template_text)
    if max_w is None:
        return False, False, ["⚠ 对抗审查模板校准不可判定：台账无 W 行（fail-closed）"]
    if calib is None:
        return True, False, [
            "⚠ 对抗审查模板校准戳缺失/不可解析（期望头部「上次校准：W####」）——请回写模板"
            "（docs/agent/adversarial-audit-prompt.md）"
        ]
    gap = max_w - calib
    lines = []
    triggered = False
    if last_audit is not None and last_audit > calib:
        triggered = True
        lines.append(
            "⚠ 对抗审查模板未随审查回写：最近审查批 W%d > 模板校准戳 W%d——"
            "请按收尾义务回写检查项并刷新「上次校准」" % (last_audit, calib)
        )
    if gap >= THRESHOLD:
        triggered = True
        lines.append(
            "⚠ 对抗审查模板校准滞后：距上次校准（W%d）已 %d 批 ≥ %d——"
            "请复核模板并更新校准戳（`--emit-prompt` 可自动生成当期上下文）" % (calib, gap, THRESHOLD)
        )
    if not triggered:
        lines.append("对抗审查模板校准：上次校准 W%d（距当前 %d 批 < %d）" % (calib, gap, THRESHOLD))
    return triggered, gap >= THRESHOLD * HARD_MULTIPLIER, lines


def template_text_for_preflight():
    """读模板正文（缺失/不可读 → 空串，由校准判定走 fail-closed WARN）。"""
    try:
        with open(os.path.join(ROOT, TEMPLATE_REL), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def template_texts_for_preflight():
    """全部同族模板正文 → [(rel, text)]（缺失按空串→校准判定 fail-closed WARN·W1516）。"""
    out = []
    for rel in (TEMPLATE_REL,) + tuple(ROLE_TEMPLATES.values()):
        try:
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                out.append((rel, f.read()))
        except OSError:
            out.append((rel, ""))
    return out


def _label_calibration_lines(rel, lines):
    if rel == TEMPLATE_REL:
        return lines
    name = os.path.basename(rel)
    return ["%s：%s" % (name, line.replace("对抗审查模板", "角色模板")) for line in lines]


def calibration_hard_triggered(ledger_text, archive_text="", template_text=None):
    """模板校准滞后 ≥ 2×阈值 → preflight FAIL 判据（W1514 单模板 / W1516 同族全扫）。"""
    if template_text is not None:
        _triggered, hard, _lines = calibration_evaluate(ledger_text, archive_text, template_text)
        return hard
    for _rel, text in template_texts_for_preflight():
        _triggered, hard, _lines = calibration_evaluate(ledger_text, archive_text, text)
        if hard:
            return True
    return False


def _clip(text, limit=220):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _ledger_desc_map(text):
    out = {}
    for line in (text or "").splitlines():
        m = _RE_LEDGER_DESC.match(line)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return out


def parse_changelog_sections(text):
    """CHANGELOG 现役段 → {W: [标题, 正文行...]}（W1514 · 供 --emit-prompt 抽声明）。"""
    sections, cur, body = {}, None, []
    for line in (text or "").splitlines():
        m = _RE_CL_SECTION.match(line)
        if m:
            if cur is not None:
                sections[cur] = body
            cur = int(m.group(1) or m.group(2))
            body = [m.group(3).strip()]
        elif cur is not None:
            body.append(line)
    if cur is not None:
        sections[cur] = body
    return sections


def _file_paths_from_body(body):
    out = []
    for line in body:
        if "**文件**" not in line:
            continue
        m = re.search(r"\*\*文件\*\*：\s*(.+)$", line)
        if not m:
            continue
        for item in re.split(r"[、,，]", m.group(1).strip()):
            p = item.strip().strip("`").strip()
            if p and p not in out:
                out.append(p)
    return out


def _read_stats():
    try:
        with open(os.path.join(ROOT, "scripts", "output", "stats.json"), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return {k: (v.get("value") if isinstance(v, dict) else v) for k, v in data.items()}


_PROMPT_STAT_LABELS = (
    ("gate_count", "门禁槽"),
    ("pitfalls_total", "坑位"),
    ("pytest_collected", "pytest 收集"),
    ("visualization_pages", "可视化页"),
    ("html_total", "HTML 页"),
)
_PLACEHOLDER_TOUCHES = {"—", "-", "－", "无", "n/a", "N/A", "(空)", "（空）"}
_EMPTY_CLAIMS = ["（自上次审查后无已收官批次声明；若为机制批请自查当前在途改动并手工补充被审对象）"]


def _ledger_snapshot(ledger_text, archive_text=""):
    merged = ledger_text + "\n" + (archive_text or "")
    parsed = parse_ledger(merged)
    rows = {}
    for row in parsed["rows"]:
        rows.setdefault(row["w"], row)
    token_ws, _legacy = scan_rows(merged)
    closed = [r["w"] for r in parsed["rows"] if not (r.get("status") or "").startswith("在途")]
    return {
        "max_w": parsed["max_w"],
        "rows": rows,
        "live_rows": parse_ledger(ledger_text)["rows"],
        "last_audit": max(token_ws) if token_ws else None,
        "closed_max": max(closed) if closed else (parsed["max_w"] or 0),
    }


def _scope_audit_lines(snap):
    last_audit = snap["last_audit"]
    if last_audit is None:
        return ["- 上次对抗审查：无 token 记录（按从未审查处理）"]
    raw_hash = (snap["rows"].get(last_audit, {}).get("hash") or "").strip("` ")
    hash_txt = "（%s）" % raw_hash if re.fullmatch(r"[0-9a-f]{7,40}", raw_hash) else ""
    lines = ["- 上次对抗审查：W%d%s" % (last_audit, hash_txt)]
    closed_max = snap["closed_max"]
    if closed_max > last_audit:
        lines.append("- 待审已收官区间：W%d–W%d（%d 批）"
                     % (last_audit + 1, closed_max, closed_max - last_audit))
    else:
        lines.append("- 待审已收官区间：无（上次审查后尚无已收官批次）")
    return lines


def _scope_inflight_and_stats(snap, desc_map, stats):
    lines = []
    max_w, rows = snap["max_w"], snap["rows"]
    if max_w is not None and max_w in rows and (rows[max_w].get("status") or "").startswith("在途"):
        lines.append("- 在途/派发批：W%d %s（在途不计入被审已收官声明）"
                     % (max_w, _clip(desc_map.get(max_w, "（台账无描述）"), 160)))
    facts = ["%s %s" % (label, stats[k]) for k, label in _PROMPT_STAT_LABELS
             if stats and stats.get(k) is not None]
    if facts:
        lines.append("- 当前规模（scripts/output/stats.json）：%s" % " · ".join(facts))
    return lines


def _prompt_scope(snap, template_text, desc_map, stats):
    max_w = snap["max_w"]
    scope = ["- 当前台账 max W：%s" % ("W%d" % max_w if max_w else "不可判定")]
    scope.extend(_scope_audit_lines(snap))
    calib = parse_template_calibration(template_text)
    if calib is not None and max_w is not None:
        scope.append("- 模板校准戳：W%d（距当前 %d 批）" % (calib, max_w - calib))
    else:
        scope.append("- 模板校准戳：缺失/不可解析")
    scope.extend(_scope_inflight_and_stats(snap, desc_map, stats))
    scope.append("- 生成来源：scripts/check_audit_trigger.py --emit-prompt（W1514 起）")
    return scope


def _claim_line(w, body, desc_map):
    if not body:
        return "- W%d：%s" % (w, _clip(desc_map.get(w, "（无 CHANGELOG 段与台账描述）"), 240))
    text = body[0].strip()
    for line in body[1:]:
        s = line.strip()
        if s.startswith("> - "):
            text += "；" + s[4:].strip()
            break
    return "- W%d：%s" % (w, _clip(text, 240))


def _prompt_claim_lines(snap, sections, desc_map):
    last_audit, closed_max = snap["last_audit"], snap["closed_max"]
    if last_audit is None or closed_max <= last_audit:
        return list(_EMPTY_CLAIMS)
    lines = [_claim_line(w, sections.get(w), desc_map)
             for w in range(last_audit + 1, closed_max + 1) if w in snap["rows"]]
    return lines or list(_EMPTY_CLAIMS)


def _add_unique_path(items, raw):
    p = (raw or "").strip().strip("`").strip()
    if p and p not in _PLACEHOLDER_TOUCHES and p not in items:
        items.append(p)


def _collect_batch_paths(snap, sections, changed):
    last_audit = snap["last_audit"]
    if last_audit is None:
        return
    for w in range(last_audit + 1, snap["closed_max"] + 1):
        for p in _file_paths_from_body(sections.get(w) or []):
            _add_unique_path(changed, p)
        for p in sorted((snap["rows"].get(w) or {}).get("touches") or []):
            _add_unique_path(changed, p)


def _changed_paths(snap, sections):
    changed = []
    _collect_batch_paths(snap, sections, changed)
    for row in snap["live_rows"]:
        if (row.get("status") or "").startswith("在途"):
            for p in sorted(row.get("touches") or []):
                _add_unique_path(changed, p)
    return changed


def _changed_text(changed, last_audit):
    if not changed:
        return "（未从 CHANGELOG 文件行/台账 touches 解析到改动——请手工补充当期新增或改动工具清单）"
    shown = changed[:60]
    tail = "……等（完整清单见各批 CHANGELOG 文件行）" if len(changed) > len(shown) else ""
    return "上次审查（%s）以来声明改动 %d 个：%s%s" % (
        "W%d" % last_audit if last_audit is not None else "无记录", len(changed), "、".join(shown), tail)


def build_prompt(template_text, ledger_text, archive_text="", changelog_text="", stats=None):
    """纯函数：按模板占位符注入当期事实（W1514 · 单测可注入）。

    占位符：{{AUDIT_SCOPE}}（区间/上次审查/校准戳/在途批/规模事实）、
    {{BATCH_CLAIMS}}（上次审查以来已收官各批声明：CHANGELOG 标题+首条，缺段回退台账描述）、
    {{CHANGED_SCOPE}}（声明改动文件：各批 CHANGELOG 文件行 ∪ 台账 touches）。
    """
    missing = [p for p in TEMPLATE_PLACEHOLDERS if p not in (template_text or "")]
    if missing:
        raise ValueError("模板缺少占位符：%s" % "、".join(missing))
    snap = _ledger_snapshot(ledger_text, archive_text)
    sections = parse_changelog_sections(changelog_text)
    desc_map = _ledger_desc_map(ledger_text)
    replacements = {
        "AUDIT_SCOPE": "\n".join(_prompt_scope(snap, template_text, desc_map, stats)),
        "BATCH_CLAIMS": "\n".join(_prompt_claim_lines(snap, sections, desc_map)),
        "CHANGED_SCOPE": _changed_text(_changed_paths(snap, sections), snap["last_audit"]),
    }
    return _PLACEHOLDER_RE.sub(lambda m: replacements[m.group(1)], template_text)


def build_prompt_from_repo():
    """读取仓内模板/台账/CHANGELOG/stats → 生成派发 prompt（--emit-prompt 入口）。"""
    with open(os.path.join(ROOT, TEMPLATE_REL), encoding="utf-8") as f:
        template_text = f.read()
    with open(os.path.join(ROOT, LEDGER_REL), encoding="utf-8", newline="") as f:
        ledger_text = f.read()
    try:
        with open(os.path.join(ROOT, ARCHIVE_LEDGER_REL), encoding="utf-8", newline="") as f:
            archive_text = f.read()
    except OSError:
        archive_text = ""
    try:
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
            changelog_text = f.read()
    except OSError:
        changelog_text = ""
    return build_prompt(template_text, ledger_text, archive_text, changelog_text, _read_stats())


def ledger_text_for_preflight():
    """W1164：hard_triggered 的取数面（正本+归档·与 notice_lines 同源）。归档缺失不阻断。"""
    text = open(os.path.join(ROOT, LEDGER_REL), encoding="utf-8", newline="").read()
    try:
        archived = open(os.path.join(ROOT, ARCHIVE_LEDGER_REL), encoding="utf-8", newline="").read()
    except OSError:
        archived = ""
    return text, archived


def _w_label(w):
    return "W%d" % w if w else "不可判定"


def _repo_exists(rel):
    return "存在" if os.path.exists(os.path.join(ROOT, rel)) else "尚未生成"


def _closeout_values(snap, ledger_text, batch_w):
    max_w = snap["max_w"]
    suffix = "w%d" % max_w if max_w else "w####"
    spec_rel = "scripts/output/_%s_spec.json" % suffix
    cascade_rel = "scripts/output/_%s_cascade_files.txt" % suffix
    live = {r["w"]: r for r in parse_ledger(ledger_text)["rows"]}
    status = (live.get(max_w) or {}).get("status") or "无"
    ctx = "\n".join([
        "- 当前台账 max W：%s（状态：%s）" % (batch_w, status),
        "- spec：%s（%s）" % (spec_rel, _repo_exists(spec_rel)),
        "- 级联清单：%s（%s）" % (cascade_rel, _repo_exists(cascade_rel)),
    ])
    return {"BATCH_W": batch_w, "SPEC_PATH": spec_rel, "CASCADE_FILES": cascade_rel, "PIPELINE_CONTEXT": ctx}


def _reconcile_values(snap, ledger_text, targets):
    live = parse_ledger(ledger_text)["rows"]
    inflight = [r for r in live if (r.get("status") or "").startswith("在途")]
    ctx = "\n".join([
        "- 当前台账 max W：%s" % _w_label(snap["max_w"]),
        "- 在途批次：%s" % ("、".join("W%d" % r["w"] for r in inflight) or "无"),
        "- 正本登记行数：%d" % len(live),
    ])
    target = (targets or "").strip() or "（请派发人补充待核对条目原文）"
    return {"RECONCILE_CONTEXT": ctx, "RECONCILE_TARGETS": target}


def _text_audit_values(snap, ledger_text, files):
    live = parse_ledger(ledger_text)["rows"]
    auto_docs = []
    for row in live:
        if not (row.get("status") or "").startswith("在途"):
            continue
        for p in sorted(row.get("touches") or []):
            if p.endswith(".md") and p not in _PLACEHOLDER_TOUCHES and p not in auto_docs:
                auto_docs.append(p)
    targets = (files or "").strip() or ("、".join(auto_docs) if auto_docs else "（请派发人补充待诊断文件清单）")
    ctx = "\n".join([
        "- 当前台账 max W：%s" % _w_label(snap["max_w"]),
        "- 在途批次文档面：%s" % ("、".join(auto_docs) if auto_docs else "无（可显式传 --files）"),
    ])
    return {"TEXT_AUDIT_CONTEXT": ctx, "TARGET_FILES": targets}


def build_role_prompt(role, template_text, ledger_text, archive_text="", targets="", files=""):
    """角色模板占位符注入（W1516·纯函数·单测可注入）。"""
    if role not in ROLE_TEMPLATES:
        raise ValueError("未知角色模板：%s" % role)
    snap = _ledger_snapshot(ledger_text, archive_text)
    batch_w = "W%d" % snap["max_w"] if snap["max_w"] else "（台账不可判定）"
    if role == "closeout":
        repl = _closeout_values(snap, ledger_text, batch_w)
    elif role == "reconcile":
        repl = _reconcile_values(snap, ledger_text, targets)
    else:
        repl = _text_audit_values(snap, ledger_text, files)
    out = _ROLE_PH_RE.sub(lambda m: repl.get(m.group(1), m.group(0)), template_text)
    left = sorted(set(_ROLE_PH_RE.findall(out)))
    if left:
        raise ValueError("角色模板存在未识别占位符：%s" % "、".join(left))
    return out


def build_role_prompt_from_repo(role, targets="", files=""):
    """读仓内角色模板/台账 → 生成派发 prompt（--emit-role-prompt 入口·W1516）。"""
    rel = ROLE_TEMPLATES.get(role)
    if not rel:
        raise ValueError("未知角色模板：%s" % role)
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        template_text = f.read()
    ledger_text = open(os.path.join(ROOT, LEDGER_REL), encoding="utf-8", newline="").read()
    try:
        archive_text = open(os.path.join(ROOT, ARCHIVE_LEDGER_REL), encoding="utf-8", newline="").read()
    except OSError:
        archive_text = ""
    return build_role_prompt(role, template_text, ledger_text, archive_text, targets, files)


def notice_lines():
    """preflight 提示位入口。"""
    try:
        text = open(os.path.join(ROOT, LEDGER_REL), encoding="utf-8", newline="").read()
    except OSError as e:
        return ["⚠ 对抗审查触发器不可读台账（%s）——fail-closed 按已触发处理" % e]
    try:
        archived = open(os.path.join(ROOT, ARCHIVE_LEDGER_REL), encoding="utf-8", newline="").read()
    except OSError:
        archived = ""   # 归档缺失不阻断：正本判据仍成立，只是少了历史行
    _, lines = evaluate(text, archived)
    for _rel, _tpl in template_texts_for_preflight():
        _trig, _hard, cal_lines = calibration_evaluate(text, archived, _tpl)
        lines.extend(_label_calibration_lines(_rel, cal_lines))
    return lines


def _self_test_t6_b2_max(rows):
    """T6（B2 回归）token 在 W1000、max=1024、末尾追加低号 token 补登记行 W996 → last 必须取 1000。"""
    b2 = rows(token_at=1000, upto=1024, start=1000,
              extra=["| W996 | 补登记（欠账补齐） | a | b | 已收官（对抗审查已派发） | s | z |"])
    ok6, lines6 = evaluate(b2)
    fails = []
    if not ok6:
        fails.append("T6 B2 回归：24 批应触发")
    elif not any("W1000" in x and "24 批" in x for x in lines6):
        fails.append("T6 B2 回归：应报「W1000…24 批」而非按文件序算 28 批：%s" % lines6)
    return fails


def _self_test_b_regressions(rows):
    """T5（B1）/T6（B2）回归组——W1161 自 _self_test 抽出（复杂度降档·文案逐字保留）。"""
    fails = []
    # T5（B1 回归）41 批未真审，末行只提泛词「对抗式审查」→ 必须触发（旧实现被静默重置）
    b1 = rows(token_at=None, upto=1040, start=1001,
              extra=["| W1041 | 修 W998 遗留问题 | a | b | 已收官（对抗式审查修复批·未打 token） | s | q |"])
    ok5b, lines5b = evaluate(b1)
    if not ok5b:
        fails.append("T5 B1 回归：泛词行不得重置计数（应触发）")
    if not any("疑似未打标" in x for x in lines5b):
        fails.append("T5 B1 回归：应给出「疑似未打标」提示")

    # T6（B2 回归）token 在 W1000、max=1024、末尾追加低号 token 补登记行 W996 → last 必须取 1000
    b2 = rows(token_at=1000, upto=1024, start=1000,
              extra=["| W996 | 补登记（欠账补齐） | a | b | 已收官（对抗审查已派发） | s | z |"])
    ok6, lines6 = evaluate(b2)
    if not ok6:
        fails.append("T6 B2 回归：24 批应触发")
    elif not any("W1000" in x and "24 批" in x for x in lines6):
        fails.append("T6 B2 回归：应报「W1000…24 批」而非按文件序算 28 批：%s" % lines6)
    return fails


def _self_test_calibration(rows):
    """W1514 模板校准戳五态（19 不触发 / 20 WARN / 40 hard / 缺失 fail-closed / 审查未回写）。"""
    fails = []
    for upto, want_trig, want_hard, want_tok in (
        (1019, False, False, None),
        (1020, True, False, "20 批"),
        (1040, True, True, None),
    ):
        trig, hard, cl = calibration_evaluate(
            rows(token_at=1000, start=1000, upto=upto), "", "上次校准：W1000")
        if (trig, hard) != (want_trig, want_hard):
            fails.append("T10 校准 %d 批期望(%s,%s) 实得(%s,%s)：%s"
                         % (upto, want_trig, want_hard, trig, hard, cl))
        elif want_tok and not any(want_tok in x for x in cl):
            fails.append("T10 校准 %d 批提示缺 %s：%s" % (upto, want_tok, cl))
    trig, hard, cl = calibration_evaluate(rows(token_at=1000, upto=1005, start=1000), "", "")
    if not trig or hard or not any("缺失" in x for x in cl):
        fails.append("T12 校准戳缺失应 WARN fail-closed 不 hard：%s" % cl)
    unref_ref = rows(start=1001, upto=1015,
                     extra=["| W1005 | 常规批 | a | b | 已收官（对抗审查已派发） | s | x |"])
    trig, hard, cl = calibration_evaluate(unref_ref, "", "上次校准：W1002")
    if not trig or not any("未随审查回写" in x for x in cl):
        fails.append("T13 审查批晚于校准戳应报未回写：%s" % cl)
    rows20 = (chr(10).join("| W%d | a | x | b | 已收官 | s | z |" % w for w in range(1001, 1021))
              + chr(10) + "| W1000 | a | x | b | 已收官（对抗审查已派发） | s | z |")
    rows40 = (chr(10).join("| W%d | a | x | b | 已收官 | s | z |" % w for w in range(1001, 1041))
              + chr(10) + "| W1000 | a | x | b | 已收官（对抗审查已派发） | s | z |")
    if calibration_hard_triggered(rows20, "", "上次校准：W1000"):
        fails.append("T11 校准 gap 20 误 hard")
    if not calibration_hard_triggered(rows40, "", "上次校准：W1000"):
        fails.append("T11 校准 gap 40 未 hard")
    return fails


def _self_test_prompt_build(rows):
    """W1514 --emit-prompt 占位符替换与缺占位符 fail-closed。"""
    fails = []
    tpl = "SCOPE:\n{{AUDIT_SCOPE}}\nCLAIMS:\n{{BATCH_CLAIMS}}\nCHANGED:\n{{CHANGED_SCOPE}}"
    cl_text = ("### W1001（2026-01-01）：批次一\n\n> - **文件**：a.py、b.md\n\n"
               "### W1002（2026-01-02）：批次二\n\n> - **文件**：c.py\n")
    led = rows(start=1000, upto=1002).replace(
        "| W1000 | 常规批 | a | b | 已收官 | s | x |",
        "| W1000 | 常规批 | a | b | 已收官（对抗审查已派发） | s | x |",
    ) + "\n| W1003 | 在途批 | a | b | 在途（认领·未收官） | s | x |"
    prompt = build_prompt(tpl, led, "", cl_text, {"gate_count": 84})
    if "{{" in prompt or "W1001：" not in prompt or "a.py" not in prompt or "门禁槽 84" not in prompt:
        fails.append("T14 --emit-prompt 上下文替换不完整：%s" % prompt)
    try:
        build_prompt("无占位符", led)
        fails.append("T15 模板缺占位符应报错")
    except ValueError:
        pass
    return fails


def _self_test_role_prompts(rows):
    """W1516 角色模板同族注入三态（closeout/reconcile/text-audit）。"""
    fails = []
    led = (rows(token_at=1000, start=1000, upto=1002)
           + "\n| W1003 | 在途批 | a | b | 在途（认领·未收官） | s | docs/a.md · scripts/x.py |")
    tpl = "批 {{BATCH_W}} spec {{SPEC_PATH}} cascade {{CASCADE_FILES}}\n{{PIPELINE_CONTEXT}}"
    out = build_role_prompt("closeout", tpl, led)
    if "{{" in out or "W1003" not in out or "_w1003_spec.json" not in out or "_w1003_cascade_files.txt" not in out:
        fails.append("T16 closeout 角色模板注入不完整：%s" % out)
    out2 = build_role_prompt("reconcile", "{{RECONCILE_CONTEXT}}\n{{RECONCILE_TARGETS}}", led, targets="BL-1 原文")
    if "{{" in out2 or "BL-1 原文" not in out2 or "在途批次：W1003" not in out2:
        fails.append("T17 reconcile 角色模板注入不完整：%s" % out2)
    out3 = build_role_prompt("text-audit", "{{TEXT_AUDIT_CONTEXT}}\n{{TARGET_FILES}}", led)
    if "{{" in out3 or "docs/a.md" not in out3:
        fails.append("T18 text-audit 角色模板注入不完整：%s" % out3)
    return fails


def _self_test() -> int:
    """七态自证：阈值两侧 / 不可判定 / 散文豁免 / B1 字样不重置 / B2 取 max 不取文件序 / 疑似提示。"""
    fails = []

    def rows(token_at=None, upto=1021, start=1001, extra=None):
        out = []
        for w in range(start, upto + 1):
            body, status = "常规批", "已收官"
            if token_at and w == token_at:
                status = "已收官（对抗审查已派发·subagent 派发 P1×2/P2×4 清偿）"
            out.append("| W%d | %s | a | b | %s | s | x |" % (w, body, status))
        if extra:
            out.extend(extra)
        return "\n".join(out)

    # T1 21 批间隔（token 在 W1000）→ 触发
    ok, lines = evaluate(rows(token_at=1000, start=1000))
    if not ok or not lines[0].startswith("⚠"):
        fails.append("T1 21 批间隔应触发")

    # T2 5 批间隔 → 不触发
    ok5, lines5 = evaluate(rows(token_at=1000, upto=1005, start=1000))
    if ok5 or not any("未触发" in x for x in lines5):
        fails.append("T2 5 批间隔不应触发：%s" % lines5)

    # T3 无台账行 → 不可判定（fail-closed）
    ok3, _ = evaluate("")
    if not ok3:
        fails.append("T3 空台账应 fail-closed 触发")

    # T4 散文提及不算登记行 → 仍触发
    ok4, _ = evaluate("散文里提对抗审查已派发但不是台账行\n| W1005 | 常规批 | a | b | 已收官 | s | x |")
    if not ok4:
        fails.append("T4 非台账行提及不应计为登记")

    # T5/T6（B1/B2 回归）抽 helper（W1161 复杂度降档·文案逐字保留）
    fails.extend(_self_test_b_regressions(rows))

    # T6b 主题列写 token、状态列没有 → 不算派发（W1004 自伤实证）
    ok6b, lines6b = evaluate("| W1005 | 触发器改认事件 token「对抗审查已派发」 | a | b | 已收官 | s | x |")
    if not ok6b:
        fails.append("T6b 主题列提及 token 不应计为派发（应触发）")

    # T8（I2 回归）正本无 token、归档有 token → 不得退化成「从未审查」
    ok8, lines8 = evaluate("| W1005 | 常规批 | a | b | 已收官 | s | x |",
                           archive_text="| W990 | 常规批 | a | b | 已收官（对抗审查已派发） | s | y |")
    if ok8 or not any("W990" in x and "未触发" in x for x in lines8):
        fails.append("T8 归档 token 应被计入（应判「距上次 W990 未触发」·不得报「从未审查」）：%s" % lines8)

    # T7 当前批等于 token 批（gap 0）→ 不触发
    ok7, _ = evaluate("| W1005 | 常规批 | a | b | 已收官（对抗审查已派发） | s | x |")
    if ok7:
        fails.append("T7 同批派发不应触发")

    # T9（W1022 P1-3 回归·fail-open）在途行即使写了 token 也**不得重置计数**——
    # 原实现只认字样，写一行在途登记即可永久压制本哨（实测把「W998 已 23 批」压回 0）。
    ok9, lines9 = evaluate(rows(token_at=1000, upto=1024, start=1000,
                                extra=["| W1025 | 在途审查 | a | b | 在途（对抗审查已派发·审查中） | s | x |"]))
    if not ok9 or not any("W1000" in y and "25 批" in y for y in lines9):
        fails.append("T9 在途行不得重置计数（应以 W1000 计 25 批触发）：%s" % lines9)

    # W1514 模板校准戳与 --emit-prompt（抽 helper 控复杂度·同 W1161 先例）
    fails.extend(_self_test_calibration(rows))
    fails.extend(_self_test_prompt_build(rows))
    fails.extend(_self_test_role_prompts(rows))

    print()
    # W1164 hard 判据双态锁（独立断言·不进 fails 主链）
    assert not hard_triggered("| W1000 | a | x | b | 已收官（对抗审查已派发） | s | z |"), "gap 0 误硬拦"
    rows40 = (chr(10).join("| W%d | a | x | b | 已收官 | s | z |" % w for w in range(1001, 1041))
              + chr(10) + "| W1000 | a | x | b | 已收官（对抗审查已派发） | s | z |")
    assert hard_triggered(rows40), "gap 40 未硬拦（升格失效）"
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：阈值两侧/不可判定/散文豁免/B1 字样不重置/B1b 主题列不算/B2 取 max/归档同扫/同批 八态"
          "+hard 双态+校准戳五态+emit-prompt 占位符+角色模板三态（判据可证伪）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="对抗式审查触发器（W1000）")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--emit-prompt", action="store_true",
                    help="按模板生成含当期上下文的派发 prompt（stdout·W1514）")
    ap.add_argument("--emit-role-prompt", choices=sorted(ROLE_TEMPLATES),
                    help="生成角色模板派发 prompt（closeout/reconcile/text-audit·W1516）")
    ap.add_argument("--targets", default="", help="--emit-role-prompt reconcile 的待核对条目原文")
    ap.add_argument("--files", default="", help="--emit-role-prompt text-audit 的目标文件清单（缺省取在途台账文档面）")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    if args.emit_prompt:
        try:
            print(build_prompt_from_repo())
        except (OSError, ValueError) as exc:
            print("FAIL  生成派发 prompt 失败：%s" % exc, file=sys.stderr)
            return 1
        return 0
    if args.emit_role_prompt:
        try:
            print(build_role_prompt_from_repo(args.emit_role_prompt, args.targets, args.files))
        except (OSError, ValueError) as exc:
            print("FAIL  生成角色模板 prompt 失败：%s" % exc, file=sys.stderr)
            return 1
        return 0
    for line in notice_lines():
        print(("WARN  " if line.startswith("⚠") else "NOTE  ") + line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
