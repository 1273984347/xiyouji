"""W1585 Phase 1 正反例：状态机事件日志 + result 协议 + 影子 diff + 适配器.

设计权威：docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md
§5.1 映射表正本（W1584 锁定）。故障注入语义（§7-1/2/4/6/10/11）在状态机层的
对应判据在本文件钉死；编排器层（Phase 4）复用同一批注入。
导入纪律（E402/E3·ruff 与 gate 42 C1 双约束）：模块导入一律函数内
sys.path.insert + import（test_mutation_specs 判例）；gate 42 C1 覆盖走
E1 执行形态（test_self_test_entrypoints 以字面 `python scripts/<name>` 调用）。
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EVENTS_LOG = str(ROOT / "scripts/output/_batch_events.jsonl")


def _import(name):
    sys.path.insert(0, str(ROOT / "scripts"))
    return __import__(name)


class BatchStateMachineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = str(Path(self.tmp.name) / "events.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def _chain(self, batch="W9001", upto="committed"):
        """走七态主链到 committed（pushed 需审批件，链内不带）。"""
        ev = [
            ("claimed", {"claim_row": "283", "spec_skeleton": "scripts/output/_x.json"}),
            ("in_flight", {"touches": "a.md"}),
            ("gates_green", {"preflight_log": "pf.log", "check_spec_log": "cs.log"}),
            ("closeout_done", {"closeout_artifacts": "art.json", "verify_log": "v.log"}),
            ("committed", {"commit_hash": "abc", "ledger_hash_backfilled": "283"}),
        ]
        upto_i = [s for s, _ in ev].index(upto)
        be = _import("batch_events")
        for state, evidence in ev[:upto_i + 1]:
            be.append_event(batch, state, evidence=evidence, path=self.log)

    def test_happy_path_seven_states_in_order(self):
        be = _import("batch_events")
        self._chain()
        be.append_event("W9001", "pushed", evidence={
            "approval_hash": "deadbeef", "origin_head": "abc"}, path=self.log)
        be.append_event("W9001", "closed", evidence={
            "ci_run_green": "run1", "registration_surface": "ledger"}, path=self.log)
        self.assertEqual(be.current_state("W9001", self.log), "closed")
        with self.assertRaises(be.TransitionError):
            be.append_event("W9001", "in_flight", path=self.log)

    def test_skip_state_rejected(self):
        be = _import("batch_events")
        be.append_event("W9002", "claimed", evidence={
            "claim_row": "1", "spec_skeleton": "s"}, path=self.log)
        with self.assertRaises(be.TransitionError):
            be.append_event("W9002", "closeout_done", path=self.log)

    def test_backward_transition_rejected(self):
        be = _import("batch_events")
        self._chain("W9003", upto="gates_green")
        with self.assertRaises(be.TransitionError):
            be.append_event("W9003", "in_flight", path=self.log)

    def test_entry_evidence_required(self):
        be = _import("batch_events")
        be.append_event("W9004", "claimed", evidence={
            "claim_row": "1", "spec_skeleton": "s"}, path=self.log)
        be.append_event("W9004", "in_flight", evidence={
            "touches": "a.md"}, path=self.log)
        with self.assertRaises(be.TransitionError):
            be.append_event("W9004", "gates_green", evidence={
                "check_spec_log": "cs.log"}, path=self.log)

    def test_failed_recovery_only_to_green_and_never_direct_pushed(self):
        be = _import("batch_events")
        self._chain("W9005", upto="closeout_done")
        be.append_event("W9005", "failed", path=self.log)
        self.assertEqual(be.current_state("W9005", self.log), "failed")
        self.assertEqual(be.last_green("W9005", self.log), "closeout_done")
        with self.assertRaises(be.TransitionError):
            be.append_event("W9005", "pushed", evidence={
                "approval_hash": "x", "origin_head": "y"}, path=self.log)
        be.append_event("W9005", "closeout_done", evidence={
            "closeout_artifacts": "art", "verify_log": "v"}, path=self.log)
        self.assertEqual(be.current_state("W9005", self.log), "closeout_done")

    def test_abandoned_sealed_never_reused(self):
        be = _import("batch_events")
        be.append_event("W9006", "claimed", evidence={
            "claim_row": "1", "spec_skeleton": "s"}, path=self.log)
        be.append_event("W9006", "abandoned", path=self.log)
        self.assertTrue(be.is_sealed("W9006", self.log))
        with self.assertRaises(be.TransitionError):
            be.append_event("W9006", "in_flight", path=self.log)
        self._chain("W9007", upto="committed")
        with self.assertRaises(be.TransitionError):
            be.append_event("W9007", "abandoned", path=self.log)

    def test_pushed_requires_approval_hash(self):
        be = _import("batch_events")
        self._chain("W9008")
        with self.assertRaises(be.TransitionError):
            be.append_event("W9008", "pushed", evidence={
                "origin_head": "abc"}, path=self.log)
        be.append_event("W9008", "pushed", evidence={
            "approval_hash": "cafe", "origin_head": "abc"}, path=self.log)
        self.assertEqual(be.current_state("W9008", self.log), "pushed")

    def test_append_only_no_rewrite(self):
        be = _import("batch_events")
        self._chain("W9009", upto="gates_green")
        p = Path(self.log)
        before = p.read_text(encoding="utf-8")
        be.append_event("W9009", "closeout_done", evidence={
            "closeout_artifacts": "a", "verify_log": "b"}, path=self.log)
        after = p.read_text(encoding="utf-8")
        self.assertTrue(after.startswith(before))  # 只追加不改写

    def test_validate_transition_pure_table(self):
        be = _import("batch_events")
        self.assertIsNone(be.validate_transition("claimed", "in_flight"))
        self.assertIsNone(be.validate_transition("claimed", "abandoned"))
        self.assertIsNotNone(be.validate_transition("committed", "claimed"))
        self.assertIsNotNone(be.validate_transition(None, "pushed"))
        self.assertIsNone(be.validate_transition("failed", "committed"))


class BatchResultProtocolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_write_read_roundtrip(self):
        br = _import("batch_result")
        br.write_result("W9010", "gate", "pass", exit_code=0,
                        mutations=[{"id": "MUT-001"}],
                        writes=["a.json"], duration_ms=100, root=self.root)
        rec = br.read_results("W9010", root=self.root)["gate"]
        self.assertEqual(rec["verdict"], "pass")
        self.assertEqual(rec["mutations"], [{"id": "MUT-001"}])
        self.assertEqual(rec["writes"], ["a.json"])

    def test_diff_ignores_excluded_fields(self):
        # 同一判定、不同时间戳/耗时 → 等价（排除字段不进判据·防重放假红）
        br = _import("batch_result")
        br.write_result("W9011", "gate", "pass", duration_ms=100, root=self.root)
        br.write_result("W9012", "gate", "pass", duration_ms=999, root=self.root)
        diffs = br.diff_results(br.read_results("W9011", root=self.root),
                                br.read_results("W9012", root=self.root))
        self.assertEqual(diffs, [])

    def test_diff_flags_verdict_and_writes(self):
        br = _import("batch_result")
        br.write_result("W9013", "gate", "pass", writes=["a"], root=self.root)
        br.write_result("W9014", "gate", "fail", writes=["b"], root=self.root)
        diffs = br.diff_results(br.read_results("W9013", root=self.root),
                                br.read_results("W9014", root=self.root))
        kinds = {(d["step"], d["kind"], d.get("field")) for d in diffs}
        self.assertIn(("gate", "field", "verdict"), kinds)
        self.assertIn(("gate", "field", "writes"), kinds)

    def test_diff_missing_step_reported(self):
        br = _import("batch_result")
        br.write_result("W9015", "gate", "pass", root=self.root)
        diffs = br.diff_results(br.read_results("W9015", root=self.root), {})
        self.assertEqual(diffs[0]["kind"], "missing")


class AdapterCloseoutResultTest(unittest.TestCase):
    def test_adapter_parses_log_and_artifacts(self):
        acr = _import("adapter_closeout_result")
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "chain.log"
            log.write_text(
                '[mutation] ran=34 bad=0\n'
                '{"id": "MUT-004", "status": "ok", "exit": 1, "expect": "FAIL", '
                '"turned_red": true, "marker": "违例 1 处"}\n'
                '[closeout] FAIL 步 closestatus\n', encoding="utf-8")
            # 步产物面在主仓（W1584 已提交）→ 只验证 mutation 明细与 FAIL 步提取
            recs = acr.mutate_records(log.read_text(encoding="utf-8"))
            self.assertEqual(recs[0]["id"], "MUT-004")
            self.assertTrue(recs[0]["turned_red"])
            self.assertEqual(acr._verdict_from_text(
                log.read_text(encoding="utf-8")), "closestatus")


class SelfTestEntrypointsTest(unittest.TestCase):
    """gate 42 C1 E1 执行形态：字面 `python scripts/<name>` 逐条调用四面自检。

    四条显式不合并循环——E1 正则要求语料含字面 `python scripts/<名>`，
    f-string 循环不构成覆盖（check_script_coverage.covered_set 口径）。
    """

    def _run_self_test(self, cmd_text):
        r = subprocess.run(cmd_text, shell=True, cwd=str(ROOT),
                           capture_output=True, text=True,
                           encoding="utf-8", errors="ignore", timeout=120)
        self.assertEqual(r.returncode, 0,
                         f"{cmd_text}: {(r.stderr or r.stdout)[-300:]}")

    def test_self_test_batch_events(self):
        self._run_self_test("python scripts/batch_events.py --self-test")

    def test_self_test_batch_result(self):
        self._run_self_test("python scripts/batch_result.py --self-test")

    def test_self_test_batch_shadow(self):
        self._run_self_test("python scripts/batch_shadow.py --self-test")

    def test_self_test_adapter_closeout_result(self):
        self._run_self_test("python scripts/adapter_closeout_result.py --self-test")

    def test_events_cli_show_real_log(self):
        r = subprocess.run(
            ["python", "scripts/batch_events.py", "--show", "W1585",
             "--log", EVENTS_LOG],
            cwd=str(ROOT), capture_output=True, text=True,
            encoding="utf-8", errors="ignore", timeout=60)
        self.assertEqual(r.returncode, 0)
        # 真实事件账随批推进（施工期断言「处于合法态」而非钉死某一态）——合法态取单源 STATES：
        # W1596 实证手抄清单漏 pushed/closed，W1585 推进到 pushed 后此例即红（活数据禁字面钉同族）
        state = json.loads(r.stdout)["state"]
        be = _import("batch_events")
        self.assertIn(state, [None, *be.STATES])


if __name__ == "__main__":
    unittest.main()
