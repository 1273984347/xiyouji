#!/usr/bin/env python3
"""batch_events.py — W 批次状态机事件日志（重构 Phase 1·stdlib only·append-only）.

设计权威：docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md
§5.1 映射表正本（W1584 锁定）。七态线性主链 + failed 可恢复 + abandoned 封存 +
pushed 唯一人工迁移（须口令审批件）。事件日志是唯一事实源，派生视图（HANDOVER/
TODOS/CHANGELOG/台账）在 Phase 3 改由本日志渲染——本模块 Phase 1 只落协议与
迁移判定，不改任何现行脚本行为（影子模式）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from datetime import UTC, datetime

DEFAULT_LOG = "scripts/output/_batch_events.jsonl"

# 事件层启用批次（W1589·Phase 2）：`_batch_events.jsonl` 首笔事件即 W1585（Phase 1 状态机
# 落地批）。W < 本常量的台账行属「事件层启用前」的历史行——没有 claimed 事件可依，
# tx_reserve.check_claimed_events 不适用（不追溯）。同源锁：tests/unit/test_w1589_tx_reserve.py
# 断言本常量 == 真实事件日志首笔 batch 号，防两侧漂移。
EVENT_LOG_EPOCH_BATCH = 1585

# 七态线性主链（§5.1 正本·顺序即现行步骤序）
STATES = ["claimed", "in_flight", "gates_green", "closeout_done",
          "committed", "pushed", "closed"]
LINEAR = {STATES[i]: STATES[i + 1] for i in range(len(STATES) - 1)}
TERMINAL = {"closed"}
# failed 可恢复：修复后回失败前最后一个绿态（续跑只允许已绿步之后）
# abandoned 封存：永不复用（max+1 自然跳过），认领行不删除只加标记

# 逐态入口条件（§5.1 映射表·required = 事件 payload 必带证据键）
ENTRY_EVIDENCE = {
    "claimed": ["claim_row", "spec_skeleton"],
    "in_flight": ["touches"],
    "gates_green": ["preflight_log", "check_spec_log"],
    "closeout_done": ["closeout_artifacts", "verify_log"],
    "committed": ["commit_hash", "ledger_hash_backfilled"],
    "pushed": ["approval_hash", "origin_head"],
    "closed": ["ci_run_green", "registration_surface"],
}


class TransitionError(Exception):
    pass


def _log_path(path=None):
    if path:
        return pathlib.Path(path)
    root = pathlib.Path(__file__).resolve().parent.parent
    return root / DEFAULT_LOG


def _now():
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_hash(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def read_events(path=None):
    p = _log_path(path)
    if not p.exists():
        return []
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise SystemExit(f"事件日志第 {i} 行非合法 JSON: {e}") from None
    return out


def validate_transition(cur, to_state):
    """迁移合法性（None 返回=合法；字符串返回=拒绝原因）。纯函数便于测试。"""
    if to_state == "abandoned":
        if cur != "claimed":
            return f"当前 {cur}，abandoned 仅允许从 claimed（未施工即弃）"
        return None
    if to_state == "failed":
        if cur not in STATES:
            return f"当前 {cur} 不可转 failed"
        return None
    if to_state not in STATES:
        return f"未知状态 {to_state}"
    if cur == "failed":
        if to_state == "pushed":
            return "failed 恢复只允许回绿态（不可直接 pushed）"
        return None
    if cur is None:
        if to_state != "claimed":
            return "首事件必须是 claimed"
        return None
    if LINEAR.get(cur) != to_state:
        return f"非法迁移 {cur} → {to_state}（线性主链不可跳/倒）"
    return None


def append_event(batch, to_state, evidence=None, path=None, note=None):
    """追加一条状态迁移事件；非法迁移拒绝写入（fail-closed）。

    规则（§5.1 正本）：
    - 主链只允许线性顺序（不可跳态、不可倒序）；
    - failed → 任意绿态合法（恢复边·修复后续跑回退点），不可直跳 pushed；
    - abandoned 只能从 claimed 进入（取号后未施工即弃），进入即封存；
    - pushed 必须带 approval_hash（口令审批件 hash，无审批不得迁移）；
    - closed 为终态。
    """
    events = read_events(path)
    hist = [e for e in events if e.get("batch") == batch]
    if any(e.get("to_state") == "abandoned" for e in hist):
        raise TransitionError(f"{batch} 已 abandoned（封存·永不复用）")
    if any(e.get("to_state") == "closed" for e in hist):
        raise TransitionError(f"{batch} 已 closed（终态）")
    cur = current_state(batch, path)
    reason = validate_transition(cur, to_state)
    if reason:
        raise TransitionError(f"{batch} {reason}")
    missing = [k for k in ENTRY_EVIDENCE.get(to_state, [])
               if not (evidence or {}).get(k)]
    if missing:
        raise TransitionError(f"{batch} → {to_state} 缺出口证据键: {missing}")
    if to_state == "pushed" and not (evidence or {}).get("approval_hash"):
        raise TransitionError("pushed 必须 approval_hash（口令审批件）")
    ev = {"batch": batch, "from_state": cur, "to_state": to_state,
          "ts": _now(), "evidence": evidence or {}, "note": note}
    p = _log_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    return ev


def current_state(batch, path=None):
    """重放事件日志得当前态；failed 后续恢复事件正常覆盖（append_event 已验迁移合法性）。"""
    cur = None
    for e in read_events(path):
        if e.get("batch") != batch:
            continue
        cur = e.get("to_state")
    return cur


def last_green(batch, path=None):
    """failed 恢复点：失败前最后一个绿态。"""
    cur = None
    for e in read_events(path):
        if e.get("batch") != batch:
            continue
        t = e.get("to_state")
        if t == "failed":
            return cur
        if t in STATES:
            cur = t
    return cur


def is_sealed(batch, path=None):
    """abandoned 封存查询（供取号侧跳过封存号·铁律 17 放行带标记行）。"""
    return any(e.get("batch") == batch and e.get("to_state") == "abandoned"
               for e in read_events(path))


def approval_hash(approval_file):
    return file_hash(approval_file)


def self_test():
    """内置自检（gate 42 C1 实质调用面·E1 经测试面 subprocess 调用）。"""
    assert len(STATES) == 7 and STATES[0] == "claimed" and STATES[-1] == "closed"
    assert all(s in ENTRY_EVIDENCE for s in STATES)
    assert LINEAR["committed"] == "pushed"
    assert validate_transition(None, "in_flight") is not None
    assert validate_transition("claimed", "abandoned") is None
    assert validate_transition("failed", "pushed") is not None
    assert validate_transition("closed", "claimed") is not None
    print("self-test OK: 状态机不变量 7 断言全过")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log", default=None, help="事件日志路径（缺省仓内约定）")
    ap.add_argument("--show", metavar="BATCH", help="查看批次当前态")
    ap.add_argument("--all", action="store_true", help="列出全部批次当前态")
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.show:
        print(json.dumps({"batch": args.show,
                          "state": current_state(args.show, args.log),
                          "last_green": last_green(args.show, args.log),
                          "sealed": is_sealed(args.show, args.log)},
                         ensure_ascii=False))
        return 0
    if args.all:
        seen = {}
        for e in read_events(args.log):
            seen[e["batch"]] = e.get("to_state")
        for b, s in sorted(seen.items()):
            print(b, s)
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
