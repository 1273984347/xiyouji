#!/usr/bin/env python3
"""check_periodic_ops.py — 周期运维到期机器哨（W1517 建·周期运维清单 W1222 清单的到期面）。

背景：docs/agent/periodic-ops-checklist.md 只靠人看日期（W1228 审到「到期日恒空 = 提醒空转」），
2026-12-14 到期的每月 PG 恢复演练已逾期而 preflight 无任何提示。本器解析清单表格的
「下次到期」列，把到期义务转成机器提示：
  · 任一到期日 < 今天 → 逾期 WARN（输出到期日、逾期天数、最近执行原文）
  · 逾期 ≥ 30 天 → 额外输出 hard 行（preflight 可升级 FAIL）
  · 表格无到期行/文件不可读 → fail-closed 提示，不静默跳过
JSON/表格只读，不写任何文件。

用法：
  py -3 scripts/check_periodic_ops.py                 # 打印状态（exit 0·提示位口径）
  py -3 scripts/check_periodic_ops.py --today 2026-12-19
  py -3 scripts/check_periodic_ops.py --strict        # 有逾期即 exit 1（人工/CI 可选）
  py -3 scripts/check_periodic_ops.py --self-test
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKLIST_REL = os.path.join("docs", "agent", "periodic-ops-checklist.md")
RE_DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")
HARD_DAYS = 30


def parse_checklist(text):
    """清单 markdown 表格 → [{frequency, action, command, last, due}]（只取有到期日的行）。"""
    rows = []
    for line in (text or "").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 5:
            continue
        if "频率" in cells[0] or set(cells[0]) <= set(":- "):
            continue
        m = RE_DATE.search(cells[4])
        if not m:
            continue
        rows.append({
            "frequency": cells[0],
            "action": cells[1],
            "command": cells[2],
            "last": cells[3],
            "due": m.group(1),
        })
    return rows


def evaluate(today, rows, hard_days=HARD_DAYS):
    """→ (warn_lines, hard_lines)。today 可为 date 或 'YYYY-MM-DD'；纯函数可注入。"""
    if isinstance(today, str):
        today = datetime.date.fromisoformat(today)
    overdue = []
    for row in rows:
        try:
            due = datetime.date.fromisoformat(row["due"])
        except ValueError:
            continue
        days = (today - due).days
        if days > 0:
            overdue.append((days, row))
    warn_lines, hard_lines = [], []
    for days, row in sorted(overdue, key=lambda x: (-x[0], x[1]["due"])):
        msg = ("⚠ 周期运维逾期：%s（%s·到期 %s·已逾期 %d 天；最近执行：%s）"
               % (row["action"], row["frequency"], row["due"], days, row["last"]))
        warn_lines.append(msg)
        if days >= hard_days:
            hard_lines.append(msg)
    return warn_lines, hard_lines


def run_check(today=None):
    """读仓内清单并评估 → (lines, hard_lines)。读失败/空表 fail-closed。"""
    today = today or datetime.date.today()
    try:
        with open(os.path.join(ROOT, CHECKLIST_REL), encoding="utf-8") as f:
            text = f.read()
    except OSError as exc:
        return ["⚠ 周期运维清单不可读（%s）——fail-closed" % exc], []
    rows = parse_checklist(text)
    if not rows:
        return ["⚠ 周期运维清单无到期行（fail-closed）——检查 %s 表格形态" % CHECKLIST_REL], []
    warns, hards = evaluate(today, rows)
    if warns:
        return warns, hards
    return ["周期运维清单：%d 项有到期日 · 逾期 0 项" % len(rows)], []


def _self_test() -> int:
    sample = (
        "| 频率 | 动作 | 判据 / 命令 | 最近执行 | 下次到期 |\n"
        "|:--:|:---|:---|:---|:---|\n"
        "| 每月 | PG 恢复演练 | restore-drill | —（未执行） | **2026-12-14**（+30 天） |\n"
        "| 每季 | 归档回放 | verify | — | **2027-02-14** |\n"
        "| 事件驱动 | 降级登记 | handover | 落点 | — |\n"
    )
    fails = []
    rows = parse_checklist(sample)
    if len(rows) != 2 or rows[0]["due"] != "2026-12-14":
        fails.append("解析应跳过无到期行且取到 2026-12-14：%s" % rows)
    warns, hards = evaluate("2026-12-19", rows)
    if len(warns) != 1 or "已逾期 5 天" not in warns[0] or hards:
        fails.append("5 天逾期应 WARN 不 hard：%s / %s" % (warns, hards))
    warns2, hards2 = evaluate("2027-01-13", rows)
    if len(warns2) != 1 or len(hards2) != 1 or "已逾期 30 天" not in hards2[0]:
        fails.append("30 天逾期应 hard：%s / %s" % (warns2, hards2))
    warns3, _ = evaluate("2026-12-14", rows)
    if warns3:
        fails.append("到期当日不应算逾期：%s" % warns3)
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：解析/逾期 WARN/30 天 hard/到期当日边界（判据可证伪）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="周期运维到期机器哨（W1517）")
    ap.add_argument("--today", default="", help="覆盖今天（YYYY-MM-DD·复算用）")
    ap.add_argument("--strict", action="store_true", help="存在逾期即 exit 1（默认 exit 0 提示位口径）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    lines, hards = run_check(args.today or None)
    for line in lines:
        print(("WARN  " if line.startswith("⚠") else "NOTE  ") + line)
    if args.strict and lines and lines[0].startswith("⚠"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
