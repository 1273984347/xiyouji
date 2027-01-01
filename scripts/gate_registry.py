#!/usr/bin/env python3
"""gate_registry.py — 双轨统一门禁注册表 + 退役线（重构 Phase 5·方案 §6 第 5 行/§8）。

统一聚合四族门禁（**描述性单源**——不接管任何执行语义，执行面仍是
verify_delivery / check_invariants / closeout_dag / mutation_lab 各自正本）：
  ① verify_delivery 段注册表（EXPECTED_SECTION_NAMES 实时导入·现役 92 段）
  ② modernization 不变量（modernization/stats/invariants.json 的 invariants[].id·24 条）
  ③ 收官链 DAG 节点（closeout_dag 节点表·23 节点）
  ④ mutation 规格集（scripts/output/mutation-specs.json·34 规格）

§8 退役线字段（治理债务驱动·非病历锚）：每槽 `guards_failure_class`（守护的失败类）
+ `last_incident_batch`（该类最后实证批次）+ `retire_after`（默认 30 批未复发）；
超阈值自动进**退役候选**清单——仅评审不自动删，退役须作者批并附复挂判据；
不改变任何 gate 的现行执行语义与覆盖面。

profile（双轨触发单源）：track → 必有检查节点集；closeout_dag.required_checks
从本模块取 TRACK_CHECK_NODES（W1594 起不再各自维护一份）。
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT + "/scripts" not in sys.path and os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

DEFAULT_RETIRE_AFTER = 30     # §8：30 批未复发进退役候选（仅评审）
LEDGER = os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md")
INVARIANTS_JSON = os.path.join(ROOT, "modernization", "stats", "invariants.json")
MUTATION_SPECS = os.path.join(ROOT, "scripts", "output", "mutation-specs.json")

# 已知病历 → 槽位级 last_incident_batch（只录可考证的；未录=未归类·退役评审时补录）
INCIDENTS = {
    ("verify", "文档口径"): ("统计/口径数字漂移（C5d 族·续跑跳过派生步）", 1593),
    ("verify", "入口索引"): ("派生索引陈旧（ENTRY-MAP 族）", 1593),
    ("verify", "提交范围"): ("链内产物未登记（代提风险·第 51 槽族）", 1448),
    # W1595 记账：W1594 fix 笔改令牌 schema 后手工重写令牌（utc 与提交仅隔 8 秒·全量链未跑）
    # ⇒ CHANGELOG 改了 rss 未跟、本槽真红却持 all-green 令牌过 pre-push。63 批未复发刚进
    # 退役候选即二犯 ⇒ 本槽不可退役；根修 = 令牌绑定全量收据（write_fingerprint 无收据拒写）。
    ("verify", "readerRSS新鲜度"): ("rss 漏件溜过快档/手工令牌绕过全量（第 73 槽族·W1594 二犯）", 1594),
    ("dag", "gate"): ("gate 运行期仓库面未声明变化（verify 纯读前提哨·W1593）", 1593),
    ("dag", "closestatus"): ("在途未清即翻面（§7 注入 6 族·W1592 前置闸前）", 1588),
    ("dag", "mutation"): ("副本基线 commit 对象写竞态（F7·T31）", 1584),
}

# 双轨触发单源（W1594 起从 closeout_dag 移入）：track → 必有检查节点
# W1596：旧轨增 seal（链尾封印·在最终暂存树铸令牌——缺它则 feat 笔推不出去·自 enforcing）
TRACK_CHECK_NODES = {
    "old": ("cascade", "regsurface", "docnums", "cspcheck", "gate", "seal"),
    "new": ("invariants",),
}


def verify_sections():
    """verify_delivery 段名（实时导入·不复制清单）。"""
    import verify_delivery as vd
    return list(vd.EXPECTED_SECTION_NAMES)


def invariant_ids():
    """modernization 不变量 id 清单（数据文件缺失/形态漂移 → 空表并注明）。"""
    try:
        with open(INVARIANTS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
        return [str(i.get("id") or i.get("name") or "") for i in data.get("invariants") or []]
    except (OSError, ValueError, AttributeError):
        return []


def mutation_spec_ids():
    """mutation 规格集 id 清单（文件缺失 → 空表）。"""
    try:
        with open(MUTATION_SPECS, encoding="utf-8") as fh:
            data = json.load(fh)
        items = data if isinstance(data, list) else data.get("specs") or []
        return [str(s.get("id") or "") for s in items]
    except (OSError, ValueError, AttributeError):
        return []


def dag_nodes():
    """收官链 DAG 节点（closeout_dag 节点表·懒导入防循环）。"""
    import closeout_dag as cd
    return list(cd.NODE_NAMES)


def _slot(family, gid, track):
    fc, last = INCIDENTS.get((family, gid), ("未归类（退役评审时补录）", None))
    return {"id": gid, "family": family, "track": track,
            "guards_failure_class": fc, "last_incident_batch": last,
            "retire_after": DEFAULT_RETIRE_AFTER}


def slots():
    """全量槽位清单（四族聚合·id 全局唯一性由 --self-test 把关）。"""
    out = []
    for name in verify_sections():
        out.append(_slot("verify", name, "old"))
    for gid in invariant_ids():
        out.append(_slot("invariants", gid, "new"))
    for name in dag_nodes():
        out.append(_slot("dag", name, "shared"))
    for gid in mutation_spec_ids():
        out.append(_slot("mutation", gid, "old"))
    return out


def ledger_max_batch(path=None):
    """台账 max W 号（退役线「批数」度量基准·不可读返回 None）。"""
    try:
        with open(path or LEDGER, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return None
    nums = [int(m) for m in re.findall(r"^\|\s*W(\d{3,4})\s*\|", text, re.M)]
    return max(nums) if nums else None


def retire_candidates(max_batch=None, path=None):
    """§8 退役候选：last_incident 距今 ≥ retire_after 批的槽位（仅评审清单·不自动删）。"""
    now = max_batch if max_batch is not None else ledger_max_batch(path)
    if now is None:
        return []
    return [s for s in slots()
            if s["last_incident_batch"] is not None
            and now - s["last_incident_batch"] >= s["retire_after"]]


def profiles():
    """track → 必有检查/门禁面（§7 注入 8 的机器口径·描述性）。"""
    sec = verify_sections()
    inv = invariant_ids()
    return {
        "old": sec + mutation_spec_ids(),
        "new": inv,
        "cross": sec + mutation_spec_ids() + inv,
    }


def format_report():
    """人读报告（--report）。"""
    sl = slots()
    fams = {}
    for s in sl:
        fams.setdefault(s["family"], []).append(s)
    lines = ["[gate-registry] 槽位 %d（%s）"
             % (len(sl), " · ".join("%s %d" % (k, len(v)) for k, v in sorted(fams.items())))]
    known = [s for s in sl if s["last_incident_batch"] is not None]
    lines.append("  已录病历 %d 槽 / 未归类 %d 槽（退役评审时补录）"
                 % (len(known), len(sl) - len(known)))
    now = ledger_max_batch()
    cands = retire_candidates()
    lines.append("  退役候选（≥%d 批未复发·仅评审）：%s"
                 % (DEFAULT_RETIRE_AFTER,
                    "、".join("%s/%s" % (c["family"], c["id"]) for c in cands) or "无"
                    + ("" if now is None else "（台账 max=W%d）" % now)))
    prof = profiles()
    lines.append("  profile：old=%d · new=%d · cross=%d"
                 % (len(prof["old"]), len(prof["new"]), len(prof["cross"])))
    return "\n".join(lines)


def _self_test():
    fails = []
    sec = verify_sections()
    if len(sec) < 50:
        fails.append("verify 段清单异常小（%d）——导入面漂移" % len(sec))
    inv = invariant_ids()
    if not inv:
        fails.append("invariants 清单为空（数据文件缺失/形态漂移）")
    nodes = dag_nodes()
    for track, ids in TRACK_CHECK_NODES.items():
        for gid in ids:
            if gid not in nodes:
                fails.append("TRACK_CHECK_NODES[%s] 的 %s 不在 DAG 节点表" % (track, gid))
    ids = [s["id"] for s in slots()]
    if len(ids) != len(set(ids)):
        fails.append("槽位 id 重复（四族聚合面冲突）")
    if fails:
        for f in fails:
            print("FAIL " + f)
        return 1
    print(format_report())
    print("self-test OK: 四族聚合一致·双轨触发单源在案")
    return 0


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="双轨统一门禁注册表 + 退役线报告（Phase 5·W1594）")
    ap.add_argument("--report", action="store_true", help="打印槽位/病历/退役候选/profile 报告")
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    a = ap.parse_args(argv)
    if a.self_test:
        return _self_test()
    print(format_report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
