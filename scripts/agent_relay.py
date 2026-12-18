#!/usr/bin/env python3
"""agent_relay.py — Lv.4-2 接力调度器（手动触发·只做三件事：选角色 / 传契约 / 记录状态）。

## 定位

Lv.4-1 定了三份契约（findings.v1 / handoff.v1 / verification.v1）与三角色边界；
本文件把「谁在什么时候拿什么契约」变成可复算的状态机——**不是自动调度器**：
不调用模型、不起守护进程、不自动派 Agent；每一步仍由人（主会话）手动触发 `tick` /
`run-verifier`。调度器只做三件事：

1. **选角色**：按 `state.json` 的 phase 决定下一个角色（reviewer / fixer / verifier / human）。
2. **传契约**：校验上游产物后生成 handoff.v1（review→fix、fix→verify）写进 run 目录。
3. **记录状态**：维护 `state.json`（round / phase / status / history / 预算）。

## 记忆分区（Lv.4-2）

- **任务记忆** = run 目录（`docs/agent/relay-runs/<run>/`）内的 plan/state/findings/handoff/
  verification——一次性、只在本任务有效。调度器**只写 run 目录**（`resolve_run` 强制
  commonpath 落在 `docs/agent/relay-runs/` 内），机械上不可能改项目记忆。
- **项目记忆** = AGENTS / RULES / pitfalls / CHANGELOG / 遗留总账等治理载体。只有 Governor
  （人）按批次流程沉淀；调度器没有任何写项目记忆的代码路径。

## 治理（对应 Lv.4-2 Boss）

- **成本上限**：plan.max_rounds（默认 3）；verification FAIL 且已用满轮次 ⇒ 升级 human。
- **责任归属**：每轮 verdict 落在 verification.v1 的 failed_finding_ids；FAIL 自动回退
  reviewer（round+1），不互相甩锅。
- **冲突仲裁**：verdict=INFRA（工具/环境故障，非修复质量）直接升级 human 仲裁；预算超限
  同样升级 human（System Governor）。

## 用法

    python scripts/agent_relay.py init --run docs/agent/relay-runs/<run>      # 读 run/plan.json → state.json
    python scripts/agent_relay.py tick --run docs/agent/relay-runs/<run>      # 校验产物并推进状态机
    python scripts/agent_relay.py tick --run ... --fix-applied --changed a.py # fixer 补丁落盘后确认
    python scripts/agent_relay.py status --run docs/agent/relay-runs/<run>
    python scripts/agent_relay.py run-verifier --run ...                      # 换实现：脚本化 verifier
    python scripts/agent_relay.py --self-test

产物命名：round 1 用 `<stem>.json`（findings / handoff-review-to-fix / handoff-fix-to-verify /
verification）；round r>1 用 `<stem>-r{r}.json`（与 W1484 真实运行产物兼容）。
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import agent_protocol as ap  # noqa: E402  # 协议单一事实源（校验器不复制）

RELAY_ROOT = os.path.join(ROOT, "docs", "agent", "relay-runs")
STEM_FINDINGS = "findings"
STEM_HANDOFF_R2F = "handoff-review-to-fix"
STEM_HANDOFF_F2V = "handoff-fix-to-verify"
STEM_VERIFICATION = "verification"
DEFAULT_MAX_ROUNDS = 3
STATE_SCHEMA = "relay-state.v1"
PLAN_SCHEMA = "relay-plan.v1"
GATE_ENUM = ("doc-sync", "a11y", "csp-drift", "pytest")
_VALID_PHASES = ("review", "fix", "verify", "sediment", "approval")


def _now() -> str:
    return datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()


def _derive_trace_id(plan: dict[str, object]) -> str:
    """trace_id：plan 显式优先；否则 <batch>:<task> 派生（任务记忆内可追溯）。"""
    tid = plan.get("trace_id")
    if isinstance(tid, str) and tid.strip():
        return tid.strip()
    return "%s:%s" % (plan.get("batch", ""), plan.get("task", ""))


def _check_trace_id(doc: dict[str, object], state: dict[str, object]) -> None:
    """产物若携带 trace_id 必须与 state 一致（跨角色链路可追溯；未携带＝兼容旧产物）。"""
    tid = doc.get("trace_id")
    if tid and state.get("trace_id") and tid != state["trace_id"]:
        raise ValueError("trace_id 不一致：产物 %s ≠ state %s" % (tid, state["trace_id"]))


def _budget_exceeded(state: dict[str, object]) -> str | None:
    """预算上限检查：max_tokens（--tokens-used 累计上报）与 max_minutes（墙钟）。"""
    mt = state.get("max_tokens")
    used = state.get("tokens_used", 0)
    if isinstance(mt, int) and isinstance(used, int) and used > mt:
        return "tokens_used %s > max_tokens %s" % (used, mt)
    mm = state.get("max_minutes")
    started = state.get("created_at")
    if isinstance(mm, (int, float)) and isinstance(started, str) and started:
        try:
            t0 = datetime.datetime.fromisoformat(started)
        except ValueError:
            t0 = None
        if t0 is not None:
            elapsed = (datetime.datetime.now().astimezone() - t0).total_seconds() / 60.0
            if elapsed > float(mm):
                return "elapsed %.1fmin > max_minutes %s" % (elapsed, mm)
    return None


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def resolve_run(run_dir: str) -> str:
    """任务记忆写盘边界：run 目录必须落在 docs/agent/relay-runs/ 之内。"""
    real = os.path.realpath(os.path.abspath(run_dir))
    root = os.path.realpath(RELAY_ROOT)
    if os.path.commonpath([real, root]) != root:
        raise ValueError("run 目录必须位于 docs/agent/relay-runs/ 内（任务记忆不落项目记忆）：%s" % run_dir)
    return real


def artifact_path(run: str, stem: str, rnd: int) -> str:
    name = "%s.json" % stem if rnd == 1 else "%s-r%d.json" % (stem, rnd)
    return os.path.join(run, name)


def _write_json(path: str, doc: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def _read_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate_plan(plan) -> list:
    """plan.json 内部结构校验（调度器输入，不在三份对外契约内）。"""
    errs = []
    if not isinstance(plan, dict):
        return ["plan 必须是 JSON 对象"]
    if plan.get("schema") != PLAN_SCHEMA:
        errs.append("plan.schema 应为 %s" % PLAN_SCHEMA)
    for key in ("task", "batch"):
        if not isinstance(plan.get(key), str) or not plan.get(key):
            errs.append("plan.%s 缺失或非字符串" % key)
    if not re.match(r"^W\d{4}$", str(plan.get("batch", ""))):
        errs.append("plan.batch 形态应为 W####")
    scope = plan.get("scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("files"), list) or not scope.get("files"):
        errs.append("plan.scope.files 须为非空数组")
    elif not isinstance(scope.get("non_goals", []), list):
        errs.append("plan.scope.non_goals 须为数组")
    cmds = plan.get("verify_commands")
    if not isinstance(cmds, list) or not cmds or not all(isinstance(c, str) and c.strip() for c in cmds):
        errs.append("plan.verify_commands 须为非空字符串数组")
    mr = plan.get("max_rounds", DEFAULT_MAX_ROUNDS)
    if not isinstance(mr, int) or isinstance(mr, bool) or mr < 1:
        errs.append("plan.max_rounds 须为 ≥1 的整数")
    tid = plan.get("trace_id")
    if tid is not None and (not isinstance(tid, str) or not tid.strip()):
        errs.append("plan.trace_id 若给出须为非空字符串")
    mt = plan.get("max_tokens")
    if mt is not None and (not isinstance(mt, int) or isinstance(mt, bool) or mt < 1):
        errs.append("plan.max_tokens 若给出须为 ≥1 的整数")
    mm = plan.get("max_minutes")
    if mm is not None and (not isinstance(mm, (int, float)) or isinstance(mm, bool) or mm < 1):
        errs.append("plan.max_minutes 若给出须为 ≥1 的数")
    allowed = plan.get("allowed_finding_ids")
    if allowed is not None and (not isinstance(allowed, list) or not all(isinstance(x, str) for x in allowed)):
        errs.append("plan.allowed_finding_ids 若给出须为字符串数组")
    return errs


def _new_state(plan: dict) -> dict:
    state = {
        "schema": STATE_SCHEMA,
        "task": plan["task"],
        "batch": plan["batch"],
        "round": 1,
        "phase": "review",
        "status": "active",
        "next_role": "reviewer",
        "max_rounds": int(plan.get("max_rounds", DEFAULT_MAX_ROUNDS)),
        "trace_id": _derive_trace_id(plan),
        "tokens_used": 0,
        "created_at": _now(),
        "history": [],
    }
    if plan.get("max_tokens") is not None:
        state["max_tokens"] = int(plan["max_tokens"])
    if plan.get("max_minutes") is not None:
        state["max_minutes"] = plan["max_minutes"]
    return state


def _history_append(state: dict, event: str, artifact: str | None = None, digest: str | None = None) -> None:
    state.setdefault("history", []).append(
        {"at": _now(), "round": state["round"], "event": event, "artifact": artifact, "sha256": digest}
    )


def _ensure_handoff(run: str, plan: dict, state: dict, stage: str) -> str:
    """写契约（幂等）：stage ∈ review_to_fix / fix_to_verify。返回 handoff 路径。"""
    rnd = state["round"]
    stem = STEM_HANDOFF_R2F if stage == "review_to_fix" else STEM_HANDOFF_F2V
    path = artifact_path(run, stem, rnd)
    if os.path.exists(path):
        return path
    findings_rel = os.path.relpath(artifact_path(run, STEM_FINDINGS, 1), ROOT).replace("\\", "/")
    if stage == "review_to_fix":
        fpath = artifact_path(run, STEM_FINDINGS, rnd)
        doc = _read_json(fpath)
        ids = [f["id"] for f in doc["findings"]]
        allowed = plan.get("allowed_finding_ids")
        if allowed is not None:
            ids = [i for i in ids if i in allowed]
        if not ids:
            raise ValueError("findings 中没有落在 plan.allowed_finding_ids 范围内的条目")
        handoff = {
            "schema": "handoff.v1",
            "task": plan["task"],
            "batch": plan["batch"],
            "from_role": "reviewer",
            "to_role": "fixer",
            "round": rnd,
            "findings_ref": findings_rel,
            "finding_ids": ids,
            "scope": {"files": list(plan["scope"]["files"]), "non_goals": list(plan["scope"].get("non_goals", []))},
            "context": plan.get("context", ""),
            "state": {"review": "done", "fix": "in_progress", "verify": "pending"},
            "created_at": _now(),
            "trace_id": state.get("trace_id") or _derive_trace_id(plan),
        }
    else:
        handoff = {
            "schema": "handoff.v1",
            "task": plan["task"],
            "batch": plan["batch"],
            "from_role": "fixer",
            "to_role": "verifier",
            "round": rnd,
            "findings_ref": findings_rel,
            "finding_ids": _current_finding_ids(run, rnd),
            "scope": {"files": list(plan["scope"]["files"]), "non_goals": list(plan["scope"].get("non_goals", []))},
            "verify_commands": list(plan["verify_commands"]),
            "context": plan.get("context", ""),
            "state": {"review": "done", "fix": "done", "verify": "in_progress"},
            "created_at": _now(),
            "trace_id": state.get("trace_id") or _derive_trace_id(plan),
        }
    errs = ap.validate_document("handoff", handoff)
    if errs:
        raise ValueError("生成的 handoff 违约：%s" % "; ".join(errs))
    _write_json(path, handoff)
    return path


def _current_finding_ids(run: str, rnd: int) -> list:
    r2f = artifact_path(run, STEM_HANDOFF_R2F, rnd)
    return list(_read_json(r2f)["finding_ids"])


def _rel(path: str) -> str:
    return os.path.relpath(path, ROOT).replace("\\", "/")


def _tick_review(run: str, plan: dict, state: dict) -> str:
    rnd = state["round"]
    fpath = artifact_path(run, STEM_FINDINGS, rnd)
    if not os.path.exists(fpath):
        return "WAIT reviewer -> %s" % _rel(fpath)
    errs = ap.validate_file(fpath, "findings")[0]
    if errs:
        raise ValueError("findings 违约：%s" % "; ".join(errs))
    _check_trace_id(_read_json(fpath), state)
    hpath = _ensure_handoff(run, plan, state, "review_to_fix")
    _history_append(state, "findings_accepted", _rel(fpath), _sha256(fpath))
    _history_append(state, "handoff_issued", _rel(hpath), _sha256(hpath))
    state["phase"] = "fix"
    state["next_role"] = "fixer"
    return "NEXT fixer -> 按 %s 出补丁（scope=%d 文件）" % (_rel(hpath), len(plan["scope"]["files"]))


def _check_changed(changed: str, scope_files: list) -> None:
    if not changed:
        return
    given = [c.strip() for c in changed.split(",") if c.strip()]
    outside = [c for c in given if c.replace("\\", "/") not in scope_files]
    if outside:
        raise ValueError("补丁越出 scope.files：%s" % ", ".join(outside))


def _tick_fix(run: str, plan: dict, state: dict, fix_applied: bool, changed: str) -> str:
    if not fix_applied:
        return "WAIT fixer -> 补丁落盘后执行 tick --fix-applied（契约 %s）" % _rel(
            artifact_path(run, STEM_HANDOFF_R2F, state["round"])
        )
    _check_changed(changed, plan["scope"]["files"])
    hpath = _ensure_handoff(run, plan, state, "fix_to_verify")
    _history_append(state, "fix_applied", None, None)
    _history_append(state, "handoff_issued", _rel(hpath), _sha256(hpath))
    state["phase"] = "verify"
    state["next_role"] = "verifier"
    return "NEXT verifier -> 按 %s 跑 verify_commands（%d 条）" % (_rel(hpath), len(plan["verify_commands"]))


def _apply_verdict(run: str, state: dict, vpath: str, doc: dict) -> str:
    verdict = doc["verdict"]
    digest = _sha256(vpath)
    if verdict == "PASS":
        _history_append(state, "verification_pass", _rel(vpath), digest)
        state["phase"] = "sediment"
        state["next_role"] = "curator"
        return "NEXT curator -> 写 %s（沉淀与归因·sediment.v1）" % _rel(
            artifact_path(run, "sediment", state["round"]))
    if verdict == "INFRA":
        _history_append(state, "escalated", _rel(vpath), digest)
        state["status"] = "escalated"
        state["phase"] = "escalated_to_human"
        state["next_role"] = "human"
        return "ESCALATE verdict=INFRA -> Governor 仲裁（%s）" % _rel(vpath)
    if state["round"] < state["max_rounds"]:
        _history_append(state, "verification_fail_requeue", _rel(vpath), digest)
        state["round"] = state["round"] + 1
        state["phase"] = "review"
        state["next_role"] = "reviewer"
        return "RETRY round=%d -> 回退 reviewer（failed=%s）" % (state["round"], ",".join(doc["failed_finding_ids"]))
    _history_append(state, "escalated", _rel(vpath), digest)
    state["status"] = "escalated"
    state["phase"] = "escalated_to_human"
    state["next_role"] = "human"
    return "ESCALATE 预算用满（%d/%d 轮 FAIL）-> Governor 仲裁" % (state["round"], state["max_rounds"])


def _tick_verify(run: str, plan: dict, state: dict) -> str:
    vpath = artifact_path(run, STEM_VERIFICATION, state["round"])
    if not os.path.exists(vpath):
        return "WAIT verifier -> %s" % _rel(vpath)
    doc = _read_json(vpath)
    errs = ap.validate_document("verification", doc)
    if errs:
        raise ValueError("verification 违约：%s" % "; ".join(errs))
    _check_trace_id(doc, state)
    allowed = set(_current_finding_ids(run, state["round"]))
    extra = [i for i in doc["failed_finding_ids"] if i not in allowed]
    if extra:
        raise ValueError("failed_finding_ids 越出本轮 finding_ids：%s" % ", ".join(extra))
    return _apply_verdict(run, state, vpath, doc)


def _tick_sediment(run: str, plan: dict, state: dict) -> str:
    spath = artifact_path(run, "sediment", state["round"])
    if not os.path.exists(spath):
        return "WAIT curator -> %s" % _rel(spath)
    errs = ap.validate_file(spath, "sediment")[0]
    if errs:
        raise ValueError("sediment 违约：%s" % "; ".join(errs))
    doc = _read_json(spath)
    _check_trace_id(doc, state)
    if doc.get("outcome") != "PASS":
        raise ValueError("本轮 verification=PASS，sediment.outcome 应为 PASS（实际 %r）" % doc.get("outcome"))
    _history_append(state, "sediment_accepted", _rel(spath), _sha256(spath))
    promo = doc.get("promotion", {})
    if promo.get("requested") is True:
        state["phase"] = "approval"
        state["next_role"] = "human"
        state["status"] = "awaiting_governor"
        return "NEXT governor -> approve --run %s（promotion.requested=true·审批缝隙）" % _rel(run)
    state["status"] = "done"
    state["phase"] = "done"
    state["next_role"] = "none"
    return "DONE（沉淀完成·无项目记忆提升请求）"


def cmd_init(args) -> int:
    run = resolve_run(args.run)
    plan_path = os.path.join(run, "plan.json")
    if not os.path.exists(plan_path):
        print("FAIL  缺 %s" % _rel(plan_path))
        return 1
    plan = _read_json(plan_path)
    errs = validate_plan(plan)
    if errs:
        print("FAIL  plan 违约：%s" % "; ".join(errs))
        return 1
    state_path = os.path.join(run, "state.json")
    if os.path.exists(state_path) and not args.force:
        print("OK    已存在 state.json（幂等跳过；--force 重置）")
        return 0
    _write_json(state_path, _new_state(plan))
    print("OK    init 完成：round=1 phase=review next=reviewer")
    return 0


def _dispatch_tick(run: str, plan: dict, state: dict, args) -> str:
    phase = state["phase"]
    if phase == "review":
        return _tick_review(run, plan, state)
    if phase == "fix":
        return _tick_fix(run, plan, state, getattr(args, "fix_applied", False), getattr(args, "changed", ""))
    if phase == "verify":
        return _tick_verify(run, plan, state)
    if phase == "sediment":
        return _tick_sediment(run, plan, state)
    if phase == "approval":
        return "WAIT governor -> approve --run %s（promotion 待审批）" % _rel(run)
    raise ValueError("未知 phase：%r" % phase)


def cmd_tick(args) -> int:
    run = resolve_run(args.run)
    state_path = os.path.join(run, "state.json")
    if not os.path.exists(state_path):
        print("FAIL  未 init（缺 state.json）")
        return 1
    plan = _read_json(os.path.join(run, "plan.json"))
    errs = validate_plan(plan)
    if errs:
        print("FAIL  plan 违约：%s" % "; ".join(errs))
        return 1
    state = _read_json(state_path)
    if state.get("status") in ("done", "escalated", "closed"):
        print("OK    %s（终态，幂等）" % state["status"])
        return 0
    # 成本上限：token 累计上报（手工计量面）→ 超限即升级，不静默绿、不无限重试
    tokens_used = getattr(args, "tokens_used", None)
    if tokens_used is not None:
        if tokens_used < 0:
            print("FAIL  --tokens-used 须为 ≥0 的整数")
            return 1
        state["tokens_used"] = int(state.get("tokens_used", 0)) + int(tokens_used)
    over = _budget_exceeded(state)
    if over:
        _history_append(state, "budget_exceeded", None, over)
        state["status"] = "escalated"
        state["phase"] = "escalated_to_human"
        state["next_role"] = "human"
        _write_json(state_path, state)
        print("ESCALATE 成本上限超限（%s）-> Governor 仲裁" % over)
        return 0
    try:
        if state.get("phase") not in _VALID_PHASES:
            raise ValueError("未知 phase：%r" % state.get("phase"))
        msg = _dispatch_tick(run, plan, state, args)
    except ValueError as exc:
        print("FAIL  %s" % exc)
        return 1
    _write_json(state_path, state)
    print(msg)
    return 0


def cmd_status(args) -> int:
    run = resolve_run(args.run)
    state_path = os.path.join(run, "state.json")
    if not os.path.exists(state_path):
        print("FAIL  缺 state.json")
        return 1
    state = _read_json(state_path)
    print("round=%s/%s phase=%s status=%s next=%s" % (
        state["round"], state["max_rounds"], state["phase"], state["status"], state["next_role"]))
    print("trace_id=%s tokens_used=%s max_tokens=%s max_minutes=%s" % (
        state.get("trace_id", "-"), state.get("tokens_used", 0),
        state.get("max_tokens", "-"), state.get("max_minutes", "-")))
    return 0


def _load_run_state(run: str):
    run = resolve_run(run)
    state_path = os.path.join(run, "state.json")
    if not os.path.exists(state_path):
        raise ValueError("缺 state.json（未 init）")
    return run, state_path, _read_json(state_path)


def cmd_approve(args) -> int:
    """System Governor 审批缝隙：promotion 提项目记忆须人明确确认（调度器不代写项目记忆）。"""
    try:
        run, state_path, state = _load_run_state(args.run)
    except ValueError as exc:
        print("FAIL  %s" % exc)
        return 1
    note = (args.note or "").strip()
    if state.get("phase") != "approval":
        print("FAIL  当前 phase=%s，非 approval（无待审批 promotion）" % state.get("phase"))
        return 1
    if not note:
        print("FAIL  approve 必须给 --note（裁决理由）")
        return 1
    rec = {"at": _now(), "action": "approve_promotion", "by": "human", "note": note}
    state.setdefault("approvals", []).append(rec)
    sed_path = artifact_path(run, "sediment", state["round"])
    _history_append(state, "governor_approval", _rel(sed_path), _sha256(sed_path))
    state["status"] = "done"
    state["phase"] = "done"
    state["next_role"] = "none"
    _write_json(state_path, state)
    print("OK    Governor 已批准 promotion（%s）；项目记忆落盘仍由 Governor 走批流程执行" % note)
    return 0


def cmd_govern(args) -> int:
    """System Governor 冲突仲裁：升级态必须归因到 角色/协议/判据 并记录裁决。"""
    try:
        run, state_path, state = _load_run_state(args.run)
    except ValueError as exc:
        print("FAIL  %s" % exc)
        return 1
    note = (args.note or "").strip()
    if state.get("status") != "escalated":
        print("FAIL  当前 status=%s，非 escalated（无需仲裁）" % state.get("status"))
        return 1
    if args.class_ not in ("role", "protocol", "criterion"):
        print("FAIL  --class 须为 role/protocol/criterion")
        return 1
    if not note:
        print("FAIL  govern 必须给 --note（裁决理由）")
        return 1
    state.setdefault("history", []).append({
        "at": _now(), "round": state["round"], "event": "governor_arbitration",
        "artifact": None, "sha256": None, "class": args.class_,
        "decision": args.decision, "note": note,
    })
    if args.decision == "requeue":
        state["round"] = state["round"] + 1
        state["phase"] = "review"
        state["next_role"] = "reviewer"
        state["status"] = "active"
        msg = "GOVERN requeue -> round=%d reviewer（归因=%s）" % (state["round"], args.class_)
    elif args.decision == "accept":
        state["status"] = "done"
        state["phase"] = "done"
        state["next_role"] = "none"
        msg = "GOVERN accept -> 终态 done（归因=%s）" % args.class_
    else:
        state["status"] = "closed"
        state["phase"] = "done"
        state["next_role"] = "none"
        msg = "GOVERN close -> 终态 closed（归因=%s）" % args.class_
    _write_json(state_path, state)
    print(msg)
    return 0


def cmd_list(args) -> int:
    root = os.path.realpath(args.root or RELAY_ROOT)
    if not os.path.isdir(root):
        print("FAIL  %s 不是目录" % root)
        return 1
    rows = []
    for name in sorted(os.listdir(root)):
        sp = os.path.join(root, name, "state.json")
        if not os.path.isfile(sp):
            continue
        st = _read_json(sp)
        rows.append("%-8s %-14s %-18s round=%s/%s next=%s" % (
            st.get("batch", "?"), name, "%s/%s" % (st.get("status"), st.get("phase")),
            st.get("round"), st.get("max_rounds"), st.get("next_role")))
    for r in rows:
        print(r)
    print("---- %d 个 run ----" % len(rows))
    return 0


# ---------------------------------------------------------------------------
# 换实现：脚本化 verifier（Lv.4-2 通关判据实证——同一 verification.v1 契约，
# verifier 角色由 LLM Agent 换成确定性脚本，协议不变）
# ---------------------------------------------------------------------------
def gate_name(cmd: str) -> str:
    m = re.search(r"--gate\s+([a-z0-9-]+)", cmd)
    if m and m.group(1) in GATE_ENUM:
        return m.group(1)
    if "pytest" in cmd:
        return "pytest"
    raise ValueError("无法从命令推断 gate 名（需 --gate <枚举> 或含 pytest）：%s" % cmd)


def parse_count(cmd: str, stdout: str):
    m = re.search(r"(\d+)\s+passed", stdout)
    if m:
        return int(m.group(1))
    m = re.search(r'"count"\s*:\s*(\d+)', stdout)
    if m:
        return int(m.group(1))
    return None


def _default_runner(argv: list, cwd: str):
    try:
        p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout, p.stderr
    except OSError as exc:
        return 127, "", str(exc)


def _split_cmd(cmd: str) -> list:
    return [tok.strip('"') for tok in shlex.split(cmd, posix=False)]


def _verification_doc(plan: dict, run: str, rnd: int, results: list) -> dict:
    gates = []
    for cmd, (rc, out, _err) in zip(plan["verify_commands"], results, strict=True):
        verdict = "PASS" if rc == 0 else "FAIL"
        g = {"gate": gate_name(cmd), "verdict": verdict, "exit": rc, "command": cmd}
        cnt = parse_count(cmd, out or "")
        if cnt is not None:
            g["count"] = cnt
        gates.append(g)
    verdicts = [g["verdict"] for g in gates]
    overall = "PASS" if all(v == "PASS" for v in verdicts) else "FAIL"
    now = _now()
    # 脚本化 verifier 不自行归因：FAIL 时按交接单 finding_ids 整单回退（与 Lv.4-1 语义一致）
    failed = []
    if overall != "PASS":
        handoff = _read_json(artifact_path(run, STEM_HANDOFF_F2V, rnd))
        failed = list(handoff["finding_ids"])
    return {
        "schema": "verification.v1",
        "task": plan["task"],
        "batch": plan["batch"],
        "trace_id": _derive_trace_id(plan),
        "role": "verifier",
        "round": rnd,
        "ran_at": now,
        "gates": gates,
        "verdict": overall,
        "failed_finding_ids": failed,
        "created_at": now,
    }


def run_verifier(run_dir: str, runner=None) -> tuple:
    """脚本化 verifier：只执行 handoff 的 verify_commands，写当前轮 verification.json。"""
    run = resolve_run(run_dir)
    state = _read_json(os.path.join(run, "state.json"))
    if state.get("phase") != "verify":
        raise ValueError("当前 phase=%s，非 verify（先 tick --fix-applied）" % state.get("phase"))
    plan = _read_json(os.path.join(run, "plan.json"))
    handoff = _read_json(artifact_path(run, STEM_HANDOFF_F2V, state["round"]))
    cmds = handoff["verify_commands"]
    run_fn = runner or _default_runner
    results = [run_fn(_split_cmd(cmd), ROOT) for cmd in cmds]
    doc = _verification_doc(plan, run, state["round"], results)
    errs = ap.validate_document("verification", doc)
    if errs:
        raise ValueError("verification 违约：%s" % "; ".join(errs))
    vpath = artifact_path(run, STEM_VERIFICATION, state["round"])
    _write_json(vpath, doc)
    return doc, vpath


def cmd_run_verifier(args) -> int:
    try:
        doc, vpath = run_verifier(args.run)
    except ValueError as exc:
        print("FAIL  %s" % exc)
        return 1
    for g in doc["gates"]:
        print("  %-8s %s exit=%s count=%s" % (g["gate"], g["verdict"], g["exit"], g.get("count", "-")))
    print("%s  %s -> %s" % ("OK" if doc["verdict"] == "PASS" else "FAIL", doc["verdict"], _rel(vpath)))
    return 0 if doc["verdict"] == "PASS" else 1


def _st_samples():
    return {
        "cli_split": _split_cmd('python -m pytest "a b.py" -q'),
        "gate_validate": gate_name("python scripts/agent_validate.py --gate a11y --json"),
        "gate_pytest": gate_name("python -m pytest tests/unit/x.py -q"),
        "count_pytest": parse_count("pytest", "63 passed in 1.2s"),
        "count_harness": parse_count("agent_validate", '{"count": 0, "verdict": "PASS"}'),
    }


def self_test() -> int:
    failed = 0
    s = _st_samples()
    cases = [
        ("T1 shlex 拆分保留引号内容", s["cli_split"] == ["python", "-m", "pytest", "a b.py", "-q"]),
        ("T2 --gate 推断", s["gate_validate"] == "a11y" and s["gate_pytest"] == "pytest"),
        ("T3 计数解析", s["count_pytest"] == 63 and s["count_harness"] == 0),
        ("T4 产物命名 r1 无后缀 / r2 带后缀",
         artifact_path("d", "findings", 1).endswith("findings.json")
         and artifact_path("d", "findings", 2).endswith("findings-r2.json")),
        ("T5 run 目录越界必拒（任务记忆边界）",
         _raises(lambda: resolve_run(os.path.join(ROOT, "docs", "agent")))),
        ("T6 合法 run 目录接受",
         resolve_run(os.path.join(RELAY_ROOT, "W1484")).startswith(os.path.realpath(RELAY_ROOT))),
        ("T7 plan 负样本（缺 verify_commands）必红",
         bool(validate_plan({"schema": PLAN_SCHEMA, "task": "t", "batch": "W1484",
                             "scope": {"files": ["a.py"], "non_goals": []}}))),
    ]
    for label, ok in cases:
        print("%s  %s" % ("PASS" if ok else "FAIL", label))
        failed += 0 if ok else 1
    print("---- %d 例，%d FAIL ----" % (len(cases), failed))
    return 0 if failed == 0 else 1


def _raises(fn) -> bool:
    try:
        fn()
    except ValueError:
        return True
    return False


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in argv:
        return self_test()
    ap_cli = argparse.ArgumentParser(description="Lv.4-2 接力调度器（手动触发·选角色/传契约/记录状态）")
    sub = ap_cli.add_subparsers(dest="cmd", required=True)
    p_init = sub.add_parser("init", help="读 plan.json 初始化 state.json")
    p_init.add_argument("--run", required=True)
    p_init.add_argument("--force", action="store_true")
    p_tick = sub.add_parser("tick", help="校验当前产物并推进状态机")
    p_tick.add_argument("--run", required=True)
    p_tick.add_argument("--fix-applied", action="store_true", help="fixer 补丁已落盘（手动确认）")
    p_tick.add_argument("--changed", default="", help="补丁文件清单（逗号分隔，校验 ⊆ scope.files）")
    p_tick.add_argument("--tokens-used", type=int, default=None,
                        help="本次累计已用 token（手工上报；累计值写入 state.tokens_used，超 max_tokens 即升级）")
    p_status = sub.add_parser("status", help="查看当前状态")
    p_status.add_argument("--run", required=True)
    p_ver = sub.add_parser("run-verifier", help="换实现：脚本化 verifier（只跑 verify_commands）")
    p_ver.add_argument("--run", required=True)
    p_app = sub.add_parser("approve", help="Governor 审批缝隙：批准项目记忆提升（promotion）")
    p_app.add_argument("--run", required=True)
    p_app.add_argument("--note", required=True)
    p_gov = sub.add_parser("govern", help="Governor 冲突仲裁：升级态归因与裁决")
    p_gov.add_argument("--run", required=True)
    p_gov.add_argument("--class", dest="class_", required=True)
    p_gov.add_argument("--decision", required=True, choices=["requeue", "accept", "close"])
    p_gov.add_argument("--note", required=True)
    p_list = sub.add_parser("list", help="跨批列出 relay-runs 状态（多批连续运行可读）")
    p_list.add_argument("--root", default=None)
    args = ap_cli.parse_args(argv)
    handlers = {"init": cmd_init, "tick": cmd_tick, "status": cmd_status, "run-verifier": cmd_run_verifier,
                "approve": cmd_approve, "govern": cmd_govern, "list": cmd_list}
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
