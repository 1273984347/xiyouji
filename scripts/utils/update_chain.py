#!/usr/bin/env python3
"""update_chain.py — 交接文档「最后更新」链的唯一判据 / 裁剪事实源（W1555 立）。

背景（W1555 根因）：`最后更新` 链条目 ≤3 的判据此前分散三处且各写一套正则——
  · check_doc_size_budget._handover_face（只查 HANDOVER·数 `20xx-xx-xx（`）
  · check_registration_surface._check_handover_chain（只查 HANDOVER·数 `W####`）
  · batch_cascade.trim_head_chain（只裁 HANDOVER·按 `·20xx-xx-xx（`）
三处都不覆盖 TODOS.md ⇒ TODOS 头行 16 批只增不删堆到 1574 字（16 条），门禁全绿。
根修=把判据收敛为唯一实现，并让两个交接文档（HANDOVER / TODOS）走同一口径：
  ① 条目上限 MAX_ENTRIES=3（超出判红）
  ② 单条模板「YYYY-MM-DD（W### 主题）」且 ≤MAX_ENTRY_CHARS 字（防把 CHANGELOG 摘要灌进来）
  ③ 条目禁含验证细节字样（判据= / 实测 / 单测 / 验证=）
指针项 `（W#### 及更早批次详见 CHANGELOG.md）` 不计条目、不占条目长度。
"""
from __future__ import annotations

import re

MARK = "最后更新："
MAX_ENTRIES = 3
MAX_ENTRY_CHARS = 40
FORBIDDEN_SNIPPETS = ("判据=", "实测", "单测", "验证=")

# 指针项：`（W#### 及更早…CHANGELOG…）`——不计条目
_POINTER_RE = re.compile(r"（W\d{3,5}\s*及更早[^）]*）")
# 条目头：日期（W### 空格或右括号
_ENTRY_HEAD_RE = re.compile(r"^\d{4}-\d{2}-\d{2}（W\d{3,5}(?:\s|）)")


def find_chain_lines(text):
    """从文档全文找出全部「最后更新」链条目行（行首形态）→ [行文本…]。

    只认行首（可带 `> ` 引用符）的 `最后更新：YYYY-MM-DD（` 形态——
    正文里仅提到「最后更新」字样的说明行不当作链条目（W1116 实证假阳）。
    """
    out = []
    for line in (text or "").splitlines():
        s = line.lstrip().lstrip(">").strip()
        if s.startswith(MARK) and re.match(r"^最后更新：\d{4}-\d{2}-\d{2}（", s):
            out.append(line)
    return out


def find_chain_line(text):
    """首条「最后更新」链行（无则 None）——兼容既有单链调用方。"""
    lines = find_chain_lines(text)
    return lines[0] if lines else None


def split_line(line):
    """拆一条链 → (prefix, entries, pointers)。

    prefix：`最后更新：` 及其之前的前缀（裸链文本时为空串）；
    entries：按 `·` 切开的条目列表（保留原始条目文本·已去首尾空白）；
    pointers：指针项原文列表（`（W#### 及更早…）`）。
    """
    line = line or ""
    idx = line.find(MARK)
    if idx != -1:
        prefix = line[:idx + len(MARK)]
        body = line[idx + len(MARK):].strip()
    else:
        prefix = ""
        body = line.strip()
    pointers = _POINTER_RE.findall(body)
    rest = _POINTER_RE.sub("", body)
    entries = [seg.strip() for seg in rest.split("·") if seg.strip()]
    return prefix, entries, pointers


def check_line(line, name="交接文档"):
    """检查一条链 → FAIL 文案列表（空=合规）。line 为 find_chain_line 的返回值。"""
    fails = []
    if line is None:
        return ["%s 无「最后更新」行 ⇒ 交接链首未维护" % name]
    _, entries, _ = split_line(line)
    if not entries:
        return ["%s「最后更新」行无条目光段 ⇒ 须形如「YYYY-MM-DD（W### 主题）」" % name]
    if len(entries) > MAX_ENTRIES:
        fails.append(
            "%s「最后更新」链条目 %d 条 > %d（上限）⇒ 只留最新 %d 条，其余查 CHANGELOG（历史已归档）"
            % (name, len(entries), MAX_ENTRIES, MAX_ENTRIES))
    for e in entries:
        if not _ENTRY_HEAD_RE.match(e):
            fails.append(
                "%s「最后更新」条目形态失配「%s」⇒ 须为「YYYY-MM-DD（W### 主题）」"
                % (name, e[:60]))
            continue
        if len(e) > MAX_ENTRY_CHARS:
            fails.append(
                "%s「最后更新」条目 %d 字 > %d（上限）：%s… ⇒ 头行只写「日期（W### 主题）」，结论写 CHANGELOG"
                % (name, len(e), MAX_ENTRY_CHARS, e[:MAX_ENTRY_CHARS]))
        for bad in FORBIDDEN_SNIPPETS:
            if bad in e:
                fails.append(
                    "%s「最后更新」条目含验证细节「%s」：%s… ⇒ 头行只写「日期（W### 主题）」，判据/实测写 CHANGELOG"
                    % (name, bad, e[:MAX_ENTRY_CHARS]))
                break
    return fails


def trim_line(line, keep=MAX_ENTRIES):
    """把链裁到最新 keep 条（保留 prefix 与全部指针项·幂等）。"""
    prefix, entries, pointers = split_line(line)
    if len(entries) <= keep:
        return line
    out = "·".join(entries[:keep])
    if pointers:
        out += "·" + "·".join(pointers)
    return prefix + out


_ENTRY_NUM_RE = re.compile(r"^\d{4}-\d{2}-\d{2}（(?:v[\d.]+ )?W(\d{3,5})")


def _entry_num(entry):
    m = _ENTRY_NUM_RE.match(entry or "")
    return int(m.group(1)) if m else None


def upsert_entry(line, entry, keep=MAX_ENTRIES):
    """把 entry 幂等 upsert 进「最后更新」链（W1591·写入器原语·F1 病历照单）。

    F1（Phase0 基线记录 §三）：TODOS「最后更新」链此前「有闸无写入器」——判据
    （check_line/check_registration_surface）在、写入靠手工前置（W1582 实证）。
    本函数是写入侧唯一原语：**同批号条目替换并置顶 · 新批条目置顶 · 裁到 keep 条**；
    指针项（（W#### 及更早…））原样保留。entry 须过 check_line 同判据（fail-closed）。

    返回 (new_line, status)；status ∈ inserted / replaced / unchanged。
    """
    entry = (entry or "").strip()
    fails = check_line("最后更新：" + entry)
    if fails:
        raise ValueError("最后更新链条目不合规：%s" % fails[0])
    bn = _entry_num(entry)
    prefix, entries, pointers = split_line(line)
    same = [e for e in entries if _entry_num(e) == bn]
    if entries and entries[0] == entry:
        return line, "unchanged"
    others = [e for e in entries if _entry_num(e) != bn]
    new_entries = [entry] + others
    out = prefix + "·".join(new_entries[:keep])
    if pointers:
        out += "·" + "·".join(pointers)
    return out, ("replaced" if same else "inserted")
