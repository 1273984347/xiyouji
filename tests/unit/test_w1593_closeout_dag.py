"""W1593 Phase 4 收官链 DAG 化：图合法性 / 调度器 / 状态续跑 / §7 注入 4·8·12 正反例.

覆盖：
  · 真实图：无环、写作用域冲突必有先后序、gate/mutation 仅依赖 sync（可并行）、
    closestatus 依赖全部其它节点、STEPS 步名全覆盖（单源守卫）
  · 调度器：独立节点并行、依赖先后序、写同一作用域锁串行、heavy 配额（1=串行/2=并行）
  · §7 注入 4：gate 红 ⇒ fail-fast 不派发下游 + 不追写 closeout_done（状态停 gates_green）
  · §7 注入 8：旧轨/新轨/跨轨改动各自触发对应检查（invariants 仅新轨激活）
  · §7 注入 12：mutation 一次性副本零泄漏事后断言（残留即判红）
  · 状态机续跑：green_from_results 读 result.json 协议判绿·已绿节点不重放
"""
import json
import pathlib
import sys
import time
import types

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import batch_events as be  # noqa: E402
import batch_result  # noqa: E402
import closeout_dag as dag  # noqa: E402
from closeout_dag import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    classify_tracks,
    closeout_event_allowed,
    green_from_results,
    mutation_guard,
    mutation_postcheck,
    record_closeout_done,
    required_checks,
    run_graph,
    validate_graph,
)


def _node(name, deps=(), writes=(), heavy=False, when=None):
    return dag.Node(name, tuple(deps), tuple(writes), heavy, name, when)


def _timed_runners(specs, log):
    """name→sleep 秒 的假 runner；log 记 (name, start, end)。"""
    def mk(name, dur):
        def _run(_ctx):
            t0 = time.monotonic()
            time.sleep(dur)
            log.append((name, t0, time.monotonic()))
            return True
        return _run

    return {n: mk(n, d) for n, d in specs.items()}


def _iv(log, name):
    for n, s, e in log:
        if n == name:
            return s, e
    raise AssertionError("无运行记录：%s" % name)


def _recorder(called):
    def mk(name):
        def _run(_ctx):
            called.append(name)
            return True
        return _run

    return mk


# ---------------------------------------------------------------- 图合法性（真实图）

def test_real_graph_valid_gate_mutation_parallel():
    nodes = dag.build_nodes()
    assert validate_graph(nodes) == []
    import batch_closeout as bc
    assert set(bc.step_order()) <= set(nodes)           # 单源守卫：STEPS 步名全覆盖
    assert nodes["gate"].deps == ("sync",)              # gate 只依赖写完成
    assert nodes["mutation"].deps == ("sync",)
    closure = dag._closure(nodes)
    assert "gate" not in closure["mutation"] and "mutation" not in closure["gate"]
    # W1596：closestatus 收束全部内容节点；链尾 finalize/seal 在其后成尾链（不入 ALL 依赖·否则成环）
    assert set(nodes["closestatus"].deps) == set(nodes) - {"closestatus", "finalize", "seal"}
    assert nodes["finalize"].deps == ("closestatus",) and nodes["seal"].deps == ("finalize",)
    assert dag.topo_order(nodes)[-3:] == ["closestatus", "finalize", "seal"]   # seal 必须是最后一个写者
    layer = dag.topo_layers(nodes)
    assert layer["mutation"] == layer["gate"]           # 同层 ⇒ 并行候选
    plan = dag.format_plan(nodes)
    assert "mutation[heavy] ∥ gate[heavy]" in plan
    assert dag._self_test() == 0


def test_validate_graph_rejects_cycle_unknown_and_reports_conflicts():
    assert any("未知依赖" in e for e in validate_graph({"a": _node("a", deps=("b",))}))
    cyc = {"a": _node("a", deps=("b",)), "b": _node("b", deps=("a",))}
    assert any("环" in e for e in validate_graph(cyc))
    conf = {"a": _node("a", writes=("x.md",)), "b": _node("b", writes=("x.md",))}
    assert validate_graph(conf) == [], "无序写重叠由运行时写锁串行，不判图非法"
    assert dag.write_conflicts(conf) == [("a", "b")]
    ordered = {"a": _node("a", writes=("x.md",)), "b": _node("b", deps=("a",), writes=("x.md",))}
    assert dag.write_conflicts(ordered) == []


def test_scope_overlap_glob_prefix():
    assert dag._scope_overlap(("site/**",), ("site/rss.xml",))
    assert dag._scope_overlap(("docs/**",), ("docs/a.md",))
    assert not dag._scope_overlap(("site/**",), ("site2/x.html",))
    assert not dag._scope_overlap(("x.md",), ("y.md",))


# ---------------------------------------------------------------- 调度器语义

def test_run_graph_parallel_and_dependency_order():
    log = []
    nodes = {"a": _node("a"), "b": _node("b"), "c": _node("c", deps=("a", "b"))}
    out = run_graph(nodes, _timed_runners({"a": 0.25, "b": 0.25, "c": 0.05}, log), max_workers=4)
    assert out["ok"] and out["failed"] is None
    assert set(out["states"].values()) == {"pass"}
    a0, a1 = _iv(log, "a")
    b0, b1 = _iv(log, "b")
    c0, _c1 = _iv(log, "c")
    assert min(a1, b1) > max(a0, b0), "独立节点应并行（时间重叠）"
    assert c0 >= max(a1, b1) - 0.01, "依赖节点须在两父节点之后启动"
    assert out["wall"] < 0.50, "并行墙钟应显著小于串行（0.55s）"


def test_write_scope_lock_serializes_same_target():
    log = []
    nodes = {"a": _node("a", writes=("shared.md",)), "b": _node("b", writes=("shared.md",))}
    out = run_graph(nodes, _timed_runners({"a": 0.2, "b": 0.2}, log), max_workers=4)
    assert out["ok"]
    a0, a1 = _iv(log, "a")
    b0, b1 = _iv(log, "b")
    assert b0 >= a1 - 0.01 or a0 >= b1 - 0.01, "写同一作用域必须锁串行（不得重叠）"


def test_write_scope_distinct_runs_parallel():
    log = []
    nodes = {"a": _node("a", writes=("x.md",)), "b": _node("b", writes=("site/**",))}
    out = run_graph(nodes, _timed_runners({"a": 0.2, "b": 0.2}, log), max_workers=4)
    assert out["ok"]
    a0, a1 = _iv(log, "a")
    b0, b1 = _iv(log, "b")
    assert min(a1, b1) > max(a0, b0), "无冲突写作用域可并行"


def test_heavy_slots_quota():
    nodes = {"h1": _node("h1", heavy=True), "h2": _node("h2", heavy=True)}
    log1 = []
    out1 = run_graph(nodes, _timed_runners({"h1": 0.18, "h2": 0.18}, log1),
                     max_workers=4, heavy_slots=1)
    a0, a1 = _iv(log1, "h1")
    b0, b1 = _iv(log1, "h2")
    assert b0 >= a1 - 0.01 or a0 >= b1 - 0.01, "heavy_slots=1 ⇒ 退化为串行（旧链序）"
    log2 = []
    out2 = run_graph(nodes, _timed_runners({"h1": 0.18, "h2": 0.18}, log2),
                     max_workers=4, heavy_slots=2)
    a0, a1 = _iv(log2, "h1")
    b0, b1 = _iv(log2, "h2")
    assert min(a1, b1) > max(a0, b0), "heavy_slots=2 ⇒ mutation∥gate 并行"
    assert out1["ok"] and out2["ok"]


# ---------------------------------------------------------------- §7 注入 4

def test_injection4_fail_fast_gate_red_blocks_downstream():
    nodes = {
        "gate": _node("gate", heavy=True),
        "sync2": _node("sync2", deps=("gate",)),
        "closestatus": _node("closestatus", deps=("gate", "sync2")),
    }
    called = []

    def gate_fail(_ctx):
        called.append("gate")
        return False

    def other(_ctx):
        called.append("other")
        return True

    out = run_graph(nodes, {"gate": gate_fail, "sync2": other, "closestatus": other})
    assert out["ok"] is False and out["failed"] == "gate"
    assert called == ["gate"]
    assert out["states"]["sync2"] == "pending"
    assert out["states"]["closestatus"] == "pending"
    assert closeout_event_allowed(out, types.SimpleNamespace(dry_run=False, skip_gate=False)) is False


def test_closeout_event_allowed_green_only():
    good = {"ok": True, "failed": None}
    a = types.SimpleNamespace(dry_run=False, skip_gate=False)
    assert closeout_event_allowed(good, a) is True
    assert closeout_event_allowed(good, types.SimpleNamespace(dry_run=False, skip_gate=True)) is False
    assert closeout_event_allowed(good, types.SimpleNamespace(dry_run=True, skip_gate=False)) is False
    bad = {"ok": False, "failed": "gate"}
    assert closeout_event_allowed(bad, a) is False


def test_record_closeout_done_state_guard(monkeypatch):
    calls = []
    a = types.SimpleNamespace(dry_run=False, skip_gate=False)

    def fake_append(batch, state, **kw):
        calls.append((batch, state, kw))
        return {"from_state": "gates_green", "to_state": state}

    monkeypatch.setattr(be, "append_event", fake_append)
    monkeypatch.setattr(be, "current_state", lambda _b: "gates_green")
    assert record_closeout_done("W1593", a, {"old"}) is True
    assert calls and calls[0][0] == "W1593" and calls[0][1] == "closeout_done"
    ev_keys = set(calls[0][2].get("evidence") or {})
    assert {"closeout_artifacts", "verify_log"} <= ev_keys, "closeout_done 必带出口证据键（batch_events 校验）"
    calls.clear()
    monkeypatch.setattr(be, "current_state", lambda _b: "closeout_done")
    assert record_closeout_done("W1593", a, {"old"}) is True      # 幂等
    assert calls == []
    monkeypatch.setattr(be, "current_state", lambda _b: "in_flight")
    assert record_closeout_done("W1593", a, {"old"}) is False     # 越态不写
    assert calls == []


# ---------------------------------------------------------------- 状态机续跑

def test_resume_by_result_protocol_skips_green(tmp_path):
    batch_result.write_result("WTEST", "cascade", "pass", root=str(tmp_path))
    batch_result.write_result("WTEST", "archive", "fail", exit_code=1, root=str(tmp_path))
    batch_result.write_result("WTEST", "preflight", "pass", root=str(tmp_path))  # 影子面·非节点名
    green = green_from_results("WTEST", tmp_path)
    assert green == {"cascade"}
    called = []
    mk = _recorder(called)
    nodes = {"cascade": _node("cascade"), "archive": _node("archive", deps=("cascade",)),
             "gate": _node("gate", deps=("archive",))}
    runners = {n: mk(n) for n in nodes}
    out = run_graph(nodes, runners, resume_green=green)
    assert out["ok"] is True
    assert out["states"]["cascade"] == "skipped_green"
    assert called == ["archive", "gate"], "已绿节点不得重放；失败/未跑节点续跑"


# ---------------------------------------------------------------- §7 注入 8（双轨）

def test_injection8_tracks_trigger_required_checks():
    assert classify_tracks(["docs/00-导读/x.md"]) == {"old"}
    assert classify_tracks(["modernization/content/a.md"]) == {"new"}
    assert classify_tracks(["docs/a.md", "modernization/content/a.md"]) == {"old", "new"}
    assert classify_tracks([]) == set()
    old_req = required_checks({"old"})
    for name in ("cascade", "regsurface", "docnums", "cspcheck", "gate"):
        assert name in old_req
    assert required_checks({"new"}) == ["invariants"]
    assert set(required_checks({"old", "new"})) == set(old_req) | {"invariants"}
    nodes = dag.build_nodes()
    for tracks in ({"old"}, {"new"}, {"old", "new"}):
        inactive = dag.inactive_nodes(nodes, tracks)
        assert ("invariants" in inactive) == ("new" not in tracks)
        called = []
        mk = _recorder(called)
        out = run_graph(nodes, {n: mk(n) for n in nodes}, inactive=inactive)
        assert out["ok"]
        if "new" in tracks:
            assert "invariants" in called, "新轨改动必须触发 invariants"
        else:
            assert "invariants" not in called and out["states"]["invariants"] == "skip"
        for c in required_checks(tracks):
            assert c in called, "轨道 %s 的必有检查 %s 未执行" % (sorted(tracks), c)


def test_tracks_for_spec_reads_rows(tmp_path):
    sp = tmp_path / "spec.json"
    sp.write_text(json.dumps({"file_index_rows": ["| modernization/content/a.md | W1 | x |"]}),
                  encoding="utf-8")
    assert dag.tracks_for_spec(sp) == {"new"}
    sp2 = tmp_path / "s2.json"
    sp2.write_text(json.dumps({"file_index_rows": ["| scripts/x.py | W1 | x |"]}),
                   encoding="utf-8")
    assert dag.tracks_for_spec(sp2) == {"old"}
    assert dag.tracks_for_spec(tmp_path / "missing.json") == {"old"}


# ---------------------------------------------------------------- §7 注入 12（零泄漏）

def test_injection12_mutation_copy_zero_leak(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    assert mutation_postcheck(repo) == ""
    assert mutation_guard(False, repo) == (False, "")
    assert mutation_guard(True, repo) == (True, "")
    leak = tmp_path / "xiyouji-mut-s0"
    leak.mkdir()
    assert mutation_postcheck(repo) == "副本目录残留：xiyouji-mut-s0"
    assert mutation_guard(True, repo) == (False, "副本目录残留：xiyouji-mut-s0")
    leak.rmdir()
    assert mutation_postcheck(repo) == ""


# ---------------------------------------------------------------- 敏感窗口延后落盘（W1593 实跑根因）

def test_defer_while_gate_running_flushes_after():
    """gate 运行期间完成节点的 on_done 延后到窗口关闭（verify 纯读前提哨：编排器 result.json
    落盘不得落入 gate 运行窗口）；gate 自身完成回调不延后。"""
    order = []
    log = []
    nodes = {"mutation": _node("mutation", heavy=True), "gate": _node("gate", heavy=True)}
    runners = _timed_runners({"mutation": 0.1, "gate": 0.35}, log)

    def on_done(name, res):
        order.append((name, res["ok"]))

    out = run_graph(nodes, runners, max_workers=4, heavy_slots=2,
                    on_done=on_done, defer_while=("gate",))
    assert out["ok"]
    assert order[0] == ("gate", True), "gate 完成回调立即；mutation 结果须延后到 gate 结束后"
    assert order[1] == ("mutation", True)
    assert len(order) == 2


def test_green_result_rels_lists_existing_only(tmp_path):
    d = tmp_path / "scripts" / "output" / "_results" / "WT"
    d.mkdir(parents=True)
    (d / "cascade.json").write_text("{}", encoding="utf-8")
    rels = dag.green_result_rels("WT", {"cascade", "archive"}, root=tmp_path)
    assert rels == ["scripts/output/_results/WT/cascade.json"]
