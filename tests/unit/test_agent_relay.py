"""W1485 单元测试·agent_relay.py（Lv.4-2 接力调度器：选角色 / 传契约 / 记录状态）。

覆盖契约：
- init 幂等 + plan 负样本拒入 + run 目录越界拒入（任务记忆只落 relay-runs/）
- 状态机完整走通（review → fix → verify → done），handoff 由调度器生成且过 handoff.v1
- 补丁越出 scope.files 必红；FAIL 回退 reviewer（round+1）；预算用满升级 human；INFRA 直接升级
- 脚本化 verifier（换实现）产出过 verification.v1 的 verification.json；FAIL 不自行归因
- 调度器全程只写 run 目录（机器断言：run 外零写入）
"""
# ruff: noqa: E402 — sys.path 注入后才能导入仓内脚本；第 42 槽 E3 判据要求裸 import 行
import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import agent_protocol
import agent_relay
import agent_relay as ar


def _plan(**over):
    p = {
        "schema": "relay-plan.v1",
        "task": "T7 L-26 复验",
        "batch": "W1485",
        "scope": {"files": ["scripts/a11y_audit.py", "tests/unit/test_a11y_audit.py"], "non_goals": ["不改阈值"]},
        "verify_commands": ["python scripts/agent_validate.py --gate a11y --json",
                            "python -m pytest tests/unit/test_a11y_audit.py -q"],
        "max_rounds": 3,
    }
    p.update(over)
    return p


def _findings(two=True):
    items = [{
        "id": "F-001", "gate": "a11y", "code": "E2-2", "file": "scripts/a11y_audit.py", "line": 530,
        "precision": "exact", "severity": "P1", "message": "行号硬编码 0", "evidence": "ev1",
        "suggested_action": "取真实行号",
    }]
    if two:
        items.append({
            "id": "F-002", "gate": "a11y", "code": "E2-2", "file": "scripts/a11y_audit.py", "line": 496,
            "precision": "exact", "severity": "P1", "message": "内联裸声明不可见", "evidence": "ev2",
        })
    return {"schema": "findings.v1", "task": "T7 L-26 复验", "batch": "W1485", "role": "reviewer",
            "created_at": "2026-12-17T10:00:00+08:00", "findings": items}


def _verification(verdict="PASS", failed=None, task="T7 L-26 复验", batch="W1485", rnd=1):
    gates = [{"gate": "a11y", "verdict": "PASS", "exit": 0, "count": 0, "command": "c1"}]
    if verdict == "PASS":
        gates.append({"gate": "pytest", "verdict": "PASS", "exit": 0, "count": 63, "command": "c2"})
    elif verdict == "INFRA":
        gates.append({"gate": "pytest", "verdict": "INFRA", "exit": 2, "command": "c2"})
    else:
        gates.append({"gate": "pytest", "verdict": "FAIL", "exit": 1, "count": 0, "command": "c2"})
    return {"schema": "verification.v1", "task": task, "batch": batch, "role": "verifier", "round": rnd,
            "ran_at": "2026-12-17T10:10:00+08:00", "gates": gates, "verdict": verdict,
            "failed_finding_ids": failed if failed is not None else ([] if verdict == "PASS" else ["F-001"]),
            "created_at": "2026-12-17T10:10:00+08:00"}


def _w(path: Path, doc: dict):
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")


def _sediment(requested=False, outcome="PASS", cls="none", detail="一轮通过"):
    lessons = [{"id": "L-001", "summary": "行号须取真实源码位置", "carrier":
                "project_memory" if requested else "task_only"}]
    if requested:
        lessons[0]["target"] = "pitfalls"
    return {
        "schema": "sediment.v1", "task": "T7 L-26 复验", "batch": "W1485", "role": "curator",
        "round": 1, "created_at": "2026-12-17T10:20:00+08:00", "outcome": outcome,
        "attribution": {"class": cls, "detail": detail}, "lessons": lessons,
        "promotion": {"requested": requested, "requires_governor_approval": True},
    }


@pytest.fixture
def run_dir(tmp_path, monkeypatch):
    root = tmp_path / "docs" / "agent" / "relay-runs"
    root.mkdir(parents=True)
    monkeypatch.setattr(ar, "ROOT", str(tmp_path))
    monkeypatch.setattr(ar, "RELAY_ROOT", str(root))
    run = root / "W1485"
    run.mkdir()
    _w(run / "plan.json", _plan())
    return run


def _advance_to_verify(run: Path):
    assert ar.main(["init", "--run", str(run)]) == 0
    _w(run / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run)]) == 0
    assert ar.main(["tick", "--run", str(run), "--fix-applied", "--changed", "scripts/a11y_audit.py"]) == 0


# ---------------------------------------------------------------------------
# 边界与 init
# ---------------------------------------------------------------------------

def test_resolve_run_rejects_outside_relay_root(tmp_path, monkeypatch):
    root = tmp_path / "relay-runs"
    root.mkdir()
    monkeypatch.setattr(ar, "RELAY_ROOT", str(root))
    with pytest.raises(ValueError):
        ar.resolve_run(str(tmp_path))
    with pytest.raises(ValueError):
        ar.resolve_run(str(root / ".." / "escape"))
    assert ar.resolve_run(str(root / "x")) == str((root / "x").resolve())


def test_init_creates_state_and_is_idempotent(run_dir, capsys):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["phase"], st["round"], st["next_role"], st["status"]) == ("review", 1, "reviewer", "active")
    _w(run_dir / "state.json", dict(st, round=9))
    assert ar.main(["init", "--run", str(run_dir)]) == 0  # 幂等不覆盖
    assert json.loads((run_dir / "state.json").read_text(encoding="utf-8"))["round"] == 9
    assert "幂等跳过" in capsys.readouterr().out
    assert ar.main(["init", "--run", str(run_dir), "--force"]) == 0
    assert json.loads((run_dir / "state.json").read_text(encoding="utf-8"))["round"] == 1


def test_init_rejects_invalid_plan(run_dir):
    _w(run_dir / "plan.json", _plan(verify_commands=[]))
    assert ar.main(["init", "--run", str(run_dir)]) == 1
    assert not (run_dir / "state.json").exists()


def test_tick_without_init_fails(run_dir):
    assert ar.main(["tick", "--run", str(run_dir)]) == 1


# ---------------------------------------------------------------------------
# 状态机
# ---------------------------------------------------------------------------

def test_full_happy_path(run_dir, capsys):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "WAIT reviewer" in capsys.readouterr().out

    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    out = capsys.readouterr().out
    assert "NEXT fixer" in out
    h = json.loads((run_dir / "handoff-review-to-fix.json").read_text(encoding="utf-8"))
    assert h["schema"] == "handoff.v1" and h["finding_ids"] == ["F-001", "F-002"]
    assert h["scope"]["files"] == ["scripts/a11y_audit.py", "tests/unit/test_a11y_audit.py"]
    assert h["findings_ref"].endswith("docs/agent/relay-runs/W1485/findings.json")
    assert agent_protocol.validate_document("handoff", h) == []

    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "WAIT fixer" in capsys.readouterr().out
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied", "--changed", "scripts/a11y_audit.py"]) == 0
    assert "NEXT verifier" in capsys.readouterr().out
    hv = json.loads((run_dir / "handoff-fix-to-verify.json").read_text(encoding="utf-8"))
    assert hv["from_role"] == "fixer" and hv["to_role"] == "verifier"
    assert len(hv["verify_commands"]) == 2 and hv["state"]["verify"] == "in_progress"
    assert agent_protocol.validate_document("handoff", hv) == []

    _w(run_dir / "verification.json", _verification("PASS"))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "NEXT curator" in capsys.readouterr().out
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "WAIT curator" in capsys.readouterr().out
    _w(run_dir / "sediment.json", _sediment(False))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "DONE" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("done", "done", "none")
    assert [e["event"] for e in st["history"]] == [
        "findings_accepted", "handoff_issued", "fix_applied", "handoff_issued", "verification_pass",
        "sediment_accepted"]
    # 终态幂等
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "done" in capsys.readouterr().out


def test_fix_changed_outside_scope_fails(run_dir, capsys):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    rc = ar.main(["tick", "--run", str(run_dir), "--fix-applied", "--changed", "scripts/a11y_audit.py,docs/x.md"])
    assert rc == 1
    assert "越出 scope.files" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["phase"] == "fix"


def test_invalid_findings_schema_fails_closed(run_dir, capsys):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    bad = _findings()
    bad["findings"][0]["severity"] = "urgent"
    _w(run_dir / "findings.json", bad)
    assert ar.main(["tick", "--run", str(run_dir)]) == 1
    assert "findings 违约" in capsys.readouterr().out
    assert not (run_dir / "handoff-review-to-fix.json").exists()


def test_allowed_finding_ids_filters_handoff(run_dir):
    _w(run_dir / "plan.json", _plan(allowed_finding_ids=["F-001"]))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    h = json.loads((run_dir / "handoff-review-to-fix.json").read_text(encoding="utf-8"))
    assert h["finding_ids"] == ["F-001"]


def test_fail_requeues_reviewer_next_round_with_suffixed_names(run_dir, capsys):
    _advance_to_verify(run_dir)
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-001"]))
    capsys.readouterr()
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    out = capsys.readouterr().out
    assert "RETRY round=2" in out and "回退 reviewer" in out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["round"], st["phase"], st["next_role"]) == (2, "review", "reviewer")
    # round 2 产物走 -r2 后缀
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    out_wait = capsys.readouterr().out
    assert "WAIT reviewer" in out_wait and "findings-r2.json" in out_wait
    _w(run_dir / "findings-r2.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert (run_dir / "handoff-review-to-fix-r2.json").exists()
    h2 = json.loads((run_dir / "handoff-review-to-fix-r2.json").read_text(encoding="utf-8"))
    assert h2["round"] == 2 and agent_protocol.validate_document("handoff", h2) == []


def test_budget_exhausted_escalates_to_human(run_dir, capsys):
    _w(run_dir / "plan.json", _plan(max_rounds=1))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied"]) == 0
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-001"]))
    capsys.readouterr()
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "ESCALATE" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("escalated", "escalated_to_human", "human")


def test_infra_escalates_immediately(run_dir, capsys):
    _advance_to_verify(run_dir)
    _w(run_dir / "verification.json", _verification("INFRA", failed=["F-001"]))
    capsys.readouterr()
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "ESCALATE verdict=INFRA" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["next_role"], st["round"]) == ("escalated", "human", 1)


def test_failed_ids_outside_round_finding_ids_rejected(run_dir, capsys):
    _advance_to_verify(run_dir)
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-999"]))
    capsys.readouterr()
    assert ar.main(["tick", "--run", str(run_dir)]) == 1
    assert "越出本轮 finding_ids" in capsys.readouterr().out


def test_status_and_cli_output(run_dir, capsys):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    assert ar.main(["status", "--run", str(run_dir)]) == 0
    out = capsys.readouterr().out
    assert "phase=review" in out and "next=reviewer" in out


# ---------------------------------------------------------------------------
# 换实现：脚本化 verifier（同一 verification.v1 契约）
# ---------------------------------------------------------------------------

def test_scripted_verifier_passes_and_matches_schema(run_dir, capsys):
    _advance_to_verify(run_dir)
    calls = []

    def runner(argv, cwd):
        calls.append((argv, cwd))
        if "pytest" in " ".join(argv):
            return 0, "63 passed in 1.2s", ""
        return 0, json.dumps({"count": 0, "verdict": "PASS"}), ""

    doc, vpath = ar.run_verifier(str(run_dir), runner=runner)
    assert len(calls) == 2 and str(calls[0][1]) == str(ar.ROOT)
    assert doc["verdict"] == "PASS" and doc["failed_finding_ids"] == []
    assert [g["gate"] for g in doc["gates"]] == ["a11y", "pytest"]
    assert doc["gates"][1]["count"] == 63 and doc["gates"][0]["count"] == 0
    assert agent_protocol.validate_document("verification", doc) == []
    assert json.loads(Path(vpath).read_text(encoding="utf-8"))["schema"] == "verification.v1"
    # 产物交给状态机 → sediment → done（无 promotion 请求）
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "NEXT curator" in capsys.readouterr().out
    _w(run_dir / "sediment.json", _sediment(False))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    assert ar.main(["status", "--run", str(run_dir)]) == 0
    assert "status=done" in capsys.readouterr().out


def test_scripted_verifier_fail_returns_whole_handoff_ids(run_dir):
    _advance_to_verify(run_dir)

    def runner(argv, cwd):
        if "pytest" in " ".join(argv):
            return 1, "1 failed", ""
        return 0, json.dumps({"count": 0}), ""

    doc, _ = ar.run_verifier(str(run_dir), runner=runner)
    assert doc["verdict"] == "FAIL"
    assert doc["failed_finding_ids"] == ["F-001", "F-002"]
    assert agent_protocol.validate_document("verification", doc) == []


def test_scripted_verifier_wrong_phase_raises(run_dir):
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    with pytest.raises(ValueError):
        ar.run_verifier(str(run_dir))


def test_gate_name_and_count_parsing():
    assert ar.gate_name("python scripts/agent_validate.py --gate csp-drift --json") == "csp-drift"
    with pytest.raises(ValueError):
        ar.gate_name("echo hi")
    assert ar.parse_count("pytest", "2401 passed, 7 skipped") == 2401
    assert ar.parse_count("agent_validate", '{"verdict": "PASS", "count": 2}') == 2
    assert ar.parse_count("x", "no numbers") is None


def test_self_test_green(capsys):
    assert ar.self_test() == 0
    assert "0 FAIL" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# 记忆边界：调度器只写 run 目录
# ---------------------------------------------------------------------------

def test_scheduler_writes_only_inside_run_dir(run_dir, tmp_path, monkeypatch):
    sentinel_dir = tmp_path / "project-memory"
    sentinel_dir.mkdir()
    sentinel = sentinel_dir / "AGENTS.md"
    sentinel.write_text("project memory\n", encoding="utf-8")
    before = sentinel.read_bytes()

    _advance_to_verify(run_dir)

    def runner(argv, cwd):
        return 0, "63 passed" if "pytest" in " ".join(argv) else '{"count": 0}', ""

    ar.run_verifier(str(run_dir), runner=runner)
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    _w(run_dir / "sediment.json", _sediment(True))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["approve", "--run", str(run_dir), "--note", "批准沉淀候选"]) == 0
    assert sentinel.read_bytes() == before
    written = sorted(p.name for p in run_dir.iterdir())
    assert written == sorted([
        "plan.json", "state.json", "findings.json", "handoff-review-to-fix.json",
        "handoff-fix-to-verify.json", "verification.json", "sediment.json",
    ])


# ---------------------------------------------------------------------------
# Lv.4-3：第四角色（沉淀）+ 审批缝隙 + 冲突仲裁 + 多批 list
# ---------------------------------------------------------------------------

def _to_sediment(run: Path):
    _advance_to_verify(run)
    _w(run / "verification.json", _verification("PASS"))
    assert ar.main(["tick", "--run", str(run)]) == 0
    st = json.loads((run / "state.json").read_text(encoding="utf-8"))
    assert (st["phase"], st["next_role"]) == ("sediment", "curator")


def test_promotion_requires_governor_approval(run_dir, capsys):
    _to_sediment(run_dir)
    capsys.readouterr()
    _w(run_dir / "sediment.json", _sediment(True))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "NEXT governor" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("awaiting_governor", "approval", "human")
    # 未批不得进入终态；tick 幂等等待
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "WAIT governor" in capsys.readouterr().out
    # 无 note 的 approve 拒绝
    assert ar.main(["approve", "--run", str(run_dir), "--note", " "]) == 1
    assert ar.main(["approve", "--run", str(run_dir), "--note", "教训值得入坑表"]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("done", "done", "none")
    assert st["approvals"][0]["action"] == "approve_promotion" and st["approvals"][0]["by"] == "human"
    events = [e["event"] for e in st["history"]]
    assert "governor_approval" in events and events.index("governor_approval") > events.index("sediment_accepted")
    # 非 approval 阶段重复 approve 必红
    assert ar.main(["approve", "--run", str(run_dir), "--note", "x"]) == 1


def test_sediment_outcome_must_match_verification(run_dir):
    _to_sediment(run_dir)
    bad = _sediment(False)
    bad["outcome"] = "FAIL"
    bad["attribution"] = {"class": "role", "detail": "不应出现"}
    _w(run_dir / "sediment.json", bad)
    assert ar.main(["tick", "--run", str(run_dir)]) == 1


def test_sediment_invalid_schema_fails_closed(run_dir):
    _to_sediment(run_dir)
    bad = _sediment(False)
    bad["attribution"] = {"class": "none", "detail": "x"}
    bad["outcome"] = "PASS"
    bad["promotion"] = {"requested": True, "requires_governor_approval": True}  # 无 project_memory 教训
    _w(run_dir / "sediment.json", bad)
    assert ar.main(["tick", "--run", str(run_dir)]) == 1


def test_govern_arbitrates_escalated_with_attribution(run_dir, capsys):
    _w(run_dir / "plan.json", _plan(max_rounds=1))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied"]) == 0
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-001"]))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    st0 = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st0["status"] == "escalated"
    # 非法归因类必拒
    assert ar.main(["govern", "--run", str(run_dir), "--class", "mood", "--decision", "requeue",
                    "--note", "x"]) == 1
    assert ar.main(["govern", "--run", str(run_dir), "--class", "criterion", "--decision", "requeue",
                    "--note", "判据阈值误报，人工复判后重跑"]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["round"], st["next_role"]) == ("active", "review", 2, "reviewer")
    arb = [e for e in st["history"] if e["event"] == "governor_arbitration"][-1]
    assert (arb["class"], arb["decision"]) == ("criterion", "requeue")
    # 非 escalated 状态下 govern 必拒
    assert ar.main(["govern", "--run", str(run_dir), "--class", "role", "--decision", "accept",
                    "--note", "x"]) == 1


def test_govern_accept_and_close_terminate(run_dir, capsys):
    _w(run_dir / "plan.json", _plan(max_rounds=1))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied"]) == 0
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-001"]))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    assert ar.main(["govern", "--run", str(run_dir), "--class", "role", "--decision", "accept",
                    "--note", "修复角色漏改，接受现状"]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("done", "done", "none")
    # 终态幂等
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "done" in capsys.readouterr().out


def test_govern_close_sets_closed(run_dir, capsys):
    _w(run_dir / "plan.json", _plan(max_rounds=1))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied"]) == 0
    _w(run_dir / "verification.json", _verification("FAIL", failed=["F-001"]))
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    assert ar.main(["govern", "--run", str(run_dir), "--class", "protocol", "--decision", "close",
                    "--note", "协议缺口关闭"]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"]) == ("closed", "done")


def test_list_reports_multiple_batch_runs(run_dir, capsys):
    # 第二个 run（模拟相邻批次）同根下并存
    other = run_dir.parent / "W1484-swap"
    other.mkdir()
    _w(other / "state.json", {"schema": "relay-state.v1", "task": "t", "batch": "W1484",
                              "round": 1, "phase": "done", "status": "done",
                              "next_role": "none", "max_rounds": 3, "history": []})
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    assert ar.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "W1484" in out and "W1485" in out and "2 个 run" in out


# ---------------------------------------------------------------------------
# W1508 · Lv.4-2 字面对齐：trace_id 链路一致性 + 成本上限（max_tokens / max_minutes）
# ---------------------------------------------------------------------------

def test_state_trace_id_derived_and_handoff_carries_it(run_dir):
    """plan 未给 trace_id 时按 <batch>:<task> 派生；handoff 与 state 一致。"""
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["trace_id"] == "W1485:T7 L-26 复验"
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    h = json.loads((run_dir / "handoff-review-to-fix.json").read_text(encoding="utf-8"))
    assert h["trace_id"] == st["trace_id"]
    assert agent_protocol.validate_document("handoff", h) == []


def test_plan_explicit_trace_id_wins(run_dir):
    _w(run_dir / "plan.json", _plan(trace_id="trace-abc-123"))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["trace_id"] == "trace-abc-123"


def test_plan_invalid_trace_id_and_budget_rejected(run_dir):
    _w(run_dir / "plan.json", _plan(trace_id="   "))
    assert ar.main(["init", "--run", str(run_dir)]) == 1
    _w(run_dir / "plan.json", _plan(max_tokens=0))
    assert ar.main(["init", "--run", str(run_dir)]) == 1
    _w(run_dir / "plan.json", _plan(max_minutes=0))
    assert ar.main(["init", "--run", str(run_dir)]) == 1
    _w(run_dir / "plan.json", _plan(max_tokens="many"))
    assert ar.main(["init", "--run", str(run_dir)]) == 1
    assert not (run_dir / "state.json").exists()


def test_trace_id_mismatch_between_artifact_and_state_fails(run_dir):
    """findings 携带的 trace_id 与 state 不一致 ⇒ 必红（跨角色链路可追溯）。"""
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    f = _findings()
    f["trace_id"] = "someone-elses-trace"
    _w(run_dir / "findings.json", f)
    assert ar.main(["tick", "--run", str(run_dir)]) == 1
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["phase"] == "review"  # 未推进


def test_tokens_budget_exceeded_escalates_and_blocks_progress(run_dir, capsys):
    """token 超 max_tokens ⇒ escalated + history 记 budget_exceeded；再 tick 不推进。"""
    _w(run_dir / "plan.json", _plan(max_tokens=100))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir), "--tokens-used", "60"]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["tokens_used"] == 60 and st["status"] == "active"

    assert ar.main(["tick", "--run", str(run_dir), "--tokens-used", "60"]) == 0
    out = capsys.readouterr().out
    assert "ESCALATE" in out and "max_tokens" in out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert (st["status"], st["phase"], st["next_role"]) == ("escalated", "escalated_to_human", "human")
    assert st["tokens_used"] == 120
    assert any(e["event"] == "budget_exceeded" for e in st["history"])

    # 终态幂等：再 tick 不推进、不静默绿
    assert ar.main(["tick", "--run", str(run_dir), "--tokens-used", "1"]) == 0
    assert "escalated" in capsys.readouterr().out
    st2 = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st2["tokens_used"] == 120  # 终态不再累计


def test_minutes_budget_exceeded_escalates(run_dir, capsys):
    """max_minutes 用墙钟：把 state.created_at 推到过去 ⇒ 超限升级。"""
    _w(run_dir / "plan.json", _plan(max_minutes=1))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    st["created_at"] = "2026-01-01T00:00:00+08:00"
    _w(run_dir / "state.json", st)
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    out = capsys.readouterr().out
    assert "ESCALATE" in out and "max_minutes" in out
    st2 = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st2["status"] == "escalated"


def test_no_budget_configured_regression_unchanged(run_dir, capsys):
    """未设预算时行为与既有回归一致：正常推进、无 budget_exceeded。"""
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert "NEXT fixer" in capsys.readouterr().out
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert st["status"] == "active" and st["phase"] == "fix"
    assert not any(e["event"] == "budget_exceeded" for e in st["history"])


def test_status_shows_trace_id_and_budget(run_dir, capsys):
    _w(run_dir / "plan.json", _plan(max_tokens=500, max_minutes=30))
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    capsys.readouterr()
    assert ar.main(["status", "--run", str(run_dir)]) == 0
    out = capsys.readouterr().out
    assert "trace_id=" in out and "max_tokens=500" in out and "max_minutes=30" in out


def test_scripted_verifier_output_carries_trace_id(run_dir):
    """脚本化 verifier（换实现）产出的 verification.json 带同一 trace_id。"""
    assert ar.main(["init", "--run", str(run_dir)]) == 0
    _w(run_dir / "findings.json", _findings())
    assert ar.main(["tick", "--run", str(run_dir)]) == 0
    assert ar.main(["tick", "--run", str(run_dir), "--fix-applied"]) == 0
    doc, vpath = ar.run_verifier(str(run_dir), runner=lambda cmd, root: (0, "OK", ""))
    st = json.loads((run_dir / "state.json").read_text(encoding="utf-8"))
    assert doc["trace_id"] == st["trace_id"]
    assert agent_protocol.validate_document("verification", doc) == []
