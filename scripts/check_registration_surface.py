#!/usr/bin/env python3
"""check_registration_surface.py — 登记面一致性自检闸（W1116 建）

为什么需要它（W1113~W1115 实证）：加一个 CHANGELOG 段 + 一个台账认领行，会连带
六个登记面必须同步，而收官链八/九步**不覆盖**其中任何一项：
  ① 台账本批行的「CHANGELOG 版段」列（漏回填 ⇒ 永久「—（待回填）」）
  ② HANDOVER「最后更新」链首（漏更新 ⇒ 与现役段不一致·治理契约判红）
  ③ CHANGELOG 编号规则段上限（漏 bump ⇒「W001-W1114」与最新段不一致）
  ④ HANDOVER + TODOS「最后更新」链条目数/单条模板（W1555：两文档同口径走 utils.update_chain）
  ⑤ file-index 的本批段登记（漏同步 ⇒ 索引健康判红）
  ⑥ 台账正本数据行数（加行前未腾窗 ⇒ 行数窗判红）
  ⑦ 本批在途认领行须伴随同号 claimed 事件（W1589·方案 §5.3 双保险② regsurface 侧
     交叉对拍；与 preflight 3.47 同源同判据 tx_reserve.check_claimed_events）

本闸把七项做成可执行断言，收官链末位必跑；任一项不符即判红并给出改法。
数据行口径复用 scripts/archive_ledger_rows.py 的 ROW_RE（唯一事实源·不另写正则）。

用法：
    py -3 scripts/check_registration_surface.py --batch W1116
    py -3 scripts/check_registration_surface.py --batch W1116 --json
退出码：0 全绿 / 1 有 FAIL
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

# W1555：交接链唯一判据/裁剪事实源
from utils import update_chain as uc  # noqa: E402

ROOT = os.environ.get("XIYOUJI_ROOT") or os.path.dirname(_HERE)
LEDGER = "docs/00-导读/W批次编号对账表.md"
CHANGELOG = "CHANGELOG.md"
HANDOVER = "HANDOVER.md"
TODOS = "TODOS.md"
WINDOW = 200  # W1544（B 级瘦身批 2）：archive 退役·台账行窗 60→200（与 gate_common.LEDGER_WINDOW 同步）


def _read(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def _row_re():
    """复用仓内唯一事实源的行解析（archive_ledger_rows.ROW_RE）·不另写正则。"""
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, "archive_ledger_rows.py")
    if not os.path.isfile(p):
        return None
    sp = importlib.util.spec_from_file_location("_alr_row_re", p)
    mod = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(mod)
    except Exception:
        return None
    return getattr(mod, "ROW_RE", None)


def _top_w(chg):
    m = re.search(r"^### W(\d{4})", chg or "", re.M)
    return int(m.group(1)) if m else None


def _ledger_rows(text, row_re):
    return [ln for ln in (text or "").splitlines() if row_re.match(ln)]


def _rule_upper(text):
    r"""CHANGELOG 编号规则段上限（W001-W####）的取值——**只取编号规则段本体那一行**。

    W1119 实证：旧实现取**全文首个** W001-W(\d{4}) 匹配 ⇒ 首个匹配可能落在历史段的
    陈述正文里（如 W1117 段正文写「编号规则 W001-W1118」）⇒ 误当成「编号规则段上限」
    ⇒ 判红而实际本体行已是新值。
    ⇒ 改为：先定位含 **W### 编号规则** 的行（编号规则段本体），再在**该行内**取值；
      找不到本体行则回退旧行为（全文首个匹配）·判据强度不降：仍要求该值 == 现役段。
    """
    for ln in (text or "").split(chr(10)):
        if "**W### 编号规则**" in ln:
            m = re.search(r"W001-W(\d{4})", ln)
            if m:
                return m.group(1)
            break
    m = re.search(r"W001-W(\d{4})", text or "")
    return m.group(1) if m else ""


def _check_update_chains(top, docs, fails, notes):
    """②④ 交接文档「最后更新」链首与条目模板（W1555：HANDOVER + TODOS 同口径）。

    判据本体在 utils.update_chain（条目 ≤3 · 单条 ≤40 字「日期（W### 主题）」· 禁验证细节 ·
    指针不计条目）；本函数只补「链首 == CHANGELOG 现役段」与文档缺失 fail-closed。
    """
    for name, text in docs:
        if text is None:
            fails.append("%s 缺失 ⇒ 交接链不可核（fail-closed）" % name)
            continue
        lines = uc.find_chain_lines(text)
        if not lines:
            fails.append("%s 无「最后更新」行 ⇒ 交接链首未维护" % name)
            continue
        for i, line in enumerate(lines, 1):
            fails.extend(uc.check_line(line, name))
            entries = uc.split_line(line)[1]
            m = re.match(r"^\d{4}-\d{2}-\d{2}（(?:v[\d.]+\s+)?W(\d+)", entries[0]) if entries else None
            if m and int(m.group(1)) != top:
                fails.append("%s 第 %d 处「最后更新」链首 W%s ≠ CHANGELOG 现役段 W%d ⇒ 每批须前置最新条目"
                             % (name, i, m.group(1), top))
        notes.append("%s 最后更新 %d 处（链首与条目模板已核）" % (name, len(lines)))

def _check_rule_and_index(top, batch, chg, fails, notes):
    """③ 编号规则段上限（W1121 结构拆分；⑤ file-index 段登记随目录文档层退役·W1521）。"""
    # ③ CHANGELOG 编号规则段上限
    up = _rule_upper(chg or "")
    if not up:
        fails.append("CHANGELOG 编号规则段上限不可解析")
    elif int(up) != top:
        fails.append("CHANGELOG 编号规则段上限 W001-W%s ≠ 现役段 W%d ⇒ 同步该段" % (up, top))
    else:
        notes.append("CHANGELOG 编号规则段上限 = W%d" % top)


def _check_claimed_event(batch):
    """⑦ W1589·方案 §5.3 双保险②：本批在途认领行须伴随同号 claimed 事件。

    同源判据 = tx_reserve.check_claimed_events（与 preflight 3.47 同一函数，禁两处各写
    一套）。本批非在途（已收官/abandoned）⑦ 不适用——收官链 regsurface 步在本批
    closestatus 之前跑、此时本批仍在途，故正常路径必被核到。
    返回 fails 列表（空=过）。
    """
    led = _read(LEDGER)
    if led is None:
        return []  # 台账缺失由 ① 报；⑦ 不重复判红
    st = None
    for ln in led.splitlines():
        if re.match(r"^\|\s*W%s\s*\|" % int(batch), ln):
            cells = ln.split("|")
            st = cells[5] if len(cells) > 5 else ""
            break
    if st is None:
        return []  # 无本批行 ⇒ ① 已报「认领行未登记」
    try:
        import tx_reserve as tx
        from utils import gate_common as gc
    except Exception as e:  # 判据不可用 fail-closed（不得静默跳过）
        return ["⑦ claimed 事件交叉校验不可用（tx_reserve 导入失败：%s）" % e]
    if not gc.is_inflight_status(st):
        return []  # 本批已收官/abandoned ⇒ 不在途，⑦ 不适用
    events = os.path.join(ROOT, "scripts", "output", "_batch_events.jsonl")
    if not os.path.isfile(events):
        return ["⑦ 事件日志缺失（%s）⇒ claimed 交叉校验 fail-closed" % events]
    viol = tx.check_claimed_events(os.path.join(ROOT, LEDGER), events)
    if int(batch) in viol:
        return ["⑦ 台账 W%s 在途认领行无同号 claimed 事件 ⇒ 旧路径绕行（方案 §5.3 双保险②）"
                "——补 claimed 事件（tx_reserve）后重跑" % batch]
    return []


def check_all(batch):
    """返回 (fails, notes)；fails 为可执行改法描述列表。"""
    fails = []
    notes = []
    chg = _read(CHANGELOG)
    led = _read(LEDGER)
    hov = _read(HANDOVER)
    todos = _read(TODOS)
    row_re = _row_re()
    if row_re is None:
        return ["行解析唯一事实源不可用（scripts/archive_ledger_rows.py 缺失或不可导入）"], notes
    top = _top_w(chg)
    if top is None:
        return ["CHANGELOG 顶段 W 号不可解析"], notes
    notes.append("现役段 W%d" % top)

    # ① 台账本批行的 CHANGELOG 版段列
    rows = _ledger_rows(led, row_re)
    hit = None
    for ln in rows:
        if re.match(r"^\|\s*W%d\s*\|" % int(batch), ln):
            hit = ln
            break
    if hit is None:
        fails.append("台账无 W%s 行（认领行未登记？）" % batch)
    else:
        cols = [c.strip() for c in hit.split("|")]
        seg = cols[4] if len(cols) > 4 else ""
        if not seg:
            fails.append("台账 W%s 行的 CHANGELOG 版段列为空 ⇒ 跑 ledger_backfill.py --w %s --cascade \"W%s（<日期>）\"" % (batch, batch, batch))
        elif seg.startswith("—"):
            notes.append("台账 W%s 版段列仍待回填（回填发生在收官之后·下一批 precheck 复核）" % batch)
        else:
            notes.append("台账 W%s 版段列 = %s" % (batch, seg))

    # ⑥ 台账正本数据行数 ≤ 窗口
    n = len(rows)
    if n > WINDOW:
        fails.append("台账正本 %d 数据行 > 窗口 %d ⇒ 先 archive_ledger_rows.py --keep %d --apply" % (n, WINDOW, WINDOW - 1))
    else:
        notes.append("台账正本 %d 数据行 ≤ 窗口 %d" % (n, WINDOW))

    _check_update_chains(top, [("HANDOVER.md", hov), ("TODOS.md", todos)], fails, notes)
    _check_rule_and_index(top, batch, chg, fails, notes)
    fails.extend(_check_claimed_event(batch))  # ⑦ W1589 双保险②
    return fails, notes


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    batch = None
    as_json = "--json" in argv
    for i, a in enumerate(argv):
        if a == "--batch" and i + 1 < len(argv):
            batch = argv[i + 1]
    if not batch:
        print("用法：py -3 scripts/check_registration_surface.py --batch W#### [--json]")
        return 2
    m = re.match(r"^W?(\d{4})$", batch.strip())
    if not m:
        print("批号形态非法：%s" % batch)
        return 2
    batch = m.group(1)
    fails, notes = check_all(batch)
    for n in notes:
        print("NOTE  " + n)
    for f in fails:
        print("FAIL  " + f)
    if as_json:
        print(json.dumps({"fail": len(fails)}, ensure_ascii=False))
    if fails:
        print("---- 登记面一致性闸：%d FAIL ----" % len(fails))
        return 1
    print("---- 登记面一致性闸：七项全通过 ----")
    return 0


if __name__ == "__main__":
    sys.exit(main())
