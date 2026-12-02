"""W1396 单元测试·agent_validate.py（Validation Harness phase-1 单门禁适配器）。

覆盖契约（不是覆盖判据本身）：
- 混合流取末行 JSON / 失败即 InfraError（fail-closed）
- C8 行号取第二个、无位置信息不猜
- 未知判据 code 走 fallback（T7·无 KeyError）
- 信封 schema 齐全、退出码镜像底层（0/1/2）
- 默认零写盘；--json 的 stdout 是纯 JSON；--out 才落盘

运行：py -3 -m pytest tests/unit/test_agent_validate.py -q
"""
# ruff: noqa: E402 — sys.path 注入后才能导入仓内脚本；第 42 槽 E3 判据要求裸 import 行
import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import agent_validate
import agent_validate as av

FAKE_ONE = 'NOTE  x\n---- 第 31 门禁 ----\n{"issues": ["C8: HANDOVER.md 同段重复（L42 与 L48 相隔 6 行）"], "notes": ["C1: 豁免"]}'


def _fake_runner(rc=1, stdout=FAKE_ONE):
    def run(cmd, timeout):
        return rc, stdout, ""
    return run


def test_last_json_line_mixed_stream():
    assert av.last_json_line(FAKE_ONE)["issues"]


def test_last_json_line_fail_closed():
    with pytest.raises(av.InfraError):
        av.last_json_line("NOTE only, no json")


def test_c8_line_takes_second():
    assert av.locate("C8", "C8: HANDOVER.md 同段重复（L42 与 L48 相隔 6 行）") == ("HANDOVER.md", 48, "exact")


def test_no_location_is_null():
    assert av.locate("C1", "C1: README 未解析出抬头句") == (None, None, "none")


def test_unknown_code_falls_back():
    for code in ("C9", "C10", "Z99"):
        rec = av.to_record("doc-sync", av.CHECKS["doc-sync"], code + ": 未来新增判据")
        assert rec["check"] == "doc-sync/" + code
        assert rec["fix_hint"] == av.FALLBACK_HINT


def test_backslash_nested_path_normalized():
    file, line, precision = av.locate("C8", r"C8: docs\agent\gates.md 同段重复（L42 与 L48）")
    assert (file, line, precision) == ("docs/agent/gates.md", 48, "exact")


def test_line_only_is_partial_and_attributed():
    env = av.envelope("doc-sync", {"rc": 1, "records": [
        av.to_record("doc-sync", av.CHECKS["doc-sync"], "C3: L12")], "notes": []})
    assert env["records"][0]["precision"] == "partial"
    assert env["unattributed"] == []


def test_json_without_gate_keys_rejected():
    with pytest.raises(av.InfraError):
        av.last_json_line('{"comment": "not a gate result"}')


def test_out_failure_becomes_error_envelope(monkeypatch, capsys):
    def boom(path, data):
        raise av.InfraError("disk full")
    monkeypatch.setattr(av, "write_out", boom)
    monkeypatch.setattr(av, "run_gate", lambda name: {"rc": 0, "records": [], "notes": []})
    rc = av.main(["--gate", "doc-sync", "--json", "--out", "tmpe/unwritable.json"])
    assert rc == 2
    assert json.loads(capsys.readouterr().out)["verdict"] == "ERROR"


def test_variant_code_c5d():
    assert av.code_of("C5d: stats.json 漂移") == "C5d"
    assert av.fix_hint("C5d") == av.FIX_HINTS["C5"]


def test_remedy_path_not_attributed():
    assert av.locate("C5d", "C5d: stats.json 漂移——重跑 python scripts/stats.py --w W1396")[0] is None


def test_record_precision_partial():
    rec = av.to_record("doc-sync", av.CHECKS["doc-sync"], "C4-b: HANDOVER.md 未含 W1396")
    assert rec["file"] == "HANDOVER.md"
    assert rec["line"] is None
    assert rec["precision"] == "partial"


def test_envelope_schema_and_exit():
    env = av.envelope("doc-sync", av.run_gate("doc-sync", runner=_fake_runner()))
    assert env["schema"] == "harness.v1"
    assert env["verdict"] == "FAIL" and env["exit"] == 1
    assert env["count"] == 1
    assert env["records"][0]["line"] == 48
    assert set(env) >= {"gate", "slot", "head", "dirty", "ran_at", "count",
                        "records", "unattributed", "notes", "summary"}


def test_envelope_green():
    env = av.envelope("doc-sync", av.run_gate("doc-sync", runner=_fake_runner(0, '{"issues": [], "notes": []}')))
    assert env["verdict"] == "PASS" and env["exit"] == 0 and env["count"] == 0


def test_json_stdout_is_pure(monkeypatch, capsys):
    monkeypatch.setattr(av, "run_gate", lambda name: {"rc": 0, "records": [], "notes": []})
    rc = av.main(["--gate", "doc-sync", "--json"])
    assert rc == 0
    out = capsys.readouterr().out
    assert json.loads(out)["schema"] == "harness.v1"


def test_default_no_out(monkeypatch):
    called = []
    monkeypatch.setattr(av, "write_out", lambda path, data: called.append(path))
    monkeypatch.setattr(av, "run_gate", lambda name: {"rc": 0, "records": [], "notes": []})
    av.main(["--gate", "doc-sync", "--json"])
    assert called == []


def test_explicit_out_writes_valid_json(tmp_path, monkeypatch):
    target = tmp_path / "harness.json"
    monkeypatch.setattr(av, "run_gate", lambda name: {"rc": 0, "records": [], "notes": []})
    av.main(["--gate", "doc-sync", "--json", "--out", str(target)])
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["schema"] == "harness.v1" and data["gate"] == "doc-sync"


def test_error_envelope_is_exit2():
    env = av.error_envelope("doc-sync", av.InfraError("boom"))
    assert env["verdict"] == "ERROR" and env["exit"] == 2


def test_self_test_passes():
    assert av._self_test() == 0


# ---- W1398：a11y 注册项与归一适配（不改门禁本体） ----
def _a11y_payload(summary=None, findings=None):
    return {
        "summary": summary or {"E2-2": {"P0": 0, "P1": 0, "P2": 0, "P3": 0}},
        "findings": findings or [],
    }


def test_registry_has_two_gates():
    assert set(av.CHECKS) == {"a11y", "doc-sync"}
    assert av.CHECKS["a11y"]["slot"] == 14
    assert av.CHECKS["a11y"]["args"] == ("--dir", "site", "--format", "json", "--quiet")
    assert av.CHECKS["a11y"]["json_keys"] == ("summary", "findings")


def test_a11y_missing_summary_e2_is_infra_error():
    with pytest.raises(av.InfraError):
        av.a11y_result("a11y", av.CHECKS["a11y"], {"summary": {}, "findings": []}, 0)


def test_a11y_p1_blocks_even_if_script_rc_zero():
    summary = {"E2-2": {"P0": 0, "P1": 1, "P2": 0, "P3": 0}}
    payload = _a11y_payload(summary=summary, findings=[{
        "file": "site\\index.html", "line": 42, "rule_id": "E2-2",
        "severity": "P1", "message": "对比度 3.9:1",
    }])
    result = av.a11y_result("a11y", av.CHECKS["a11y"], payload, 0)
    assert result["rc"] == 1
    rec = result["records"][0]
    assert (rec["check"], rec["file"], rec["line"], rec["precision"]) == (
        "a11y/E2-2/P1", "site/index.html", 42, "exact")
    assert rec["fix_hint"] == av.A11Y_FIX_HINTS["E2-2"]


def test_a11y_p2_p3_non_blocking():
    payload = _a11y_payload(findings=[{
        "file": "site/index.html", "line": 9, "rule_id": "E9-9",
        "severity": "P2", "message": "一般提示",
    }])
    result = av.a11y_result("a11y", av.CHECKS["a11y"], payload, 0)
    assert result["rc"] == 0 and result["records"] == []
    assert result["notes"] and "E9-9/P2×1" in result["notes"][0]


def test_a11y_summary_p1_without_finding_adds_record():
    summary = {"E2-2": {"P0": 0, "P1": 0}, "E9-9": {"P0": 0, "P1": 2}}
    result = av.a11y_result("a11y", av.CHECKS["a11y"], _a11y_payload(summary), 0)
    assert result["rc"] == 1
    assert result["records"][0]["check"] == "a11y/summary/P1"
    assert "2" in result["records"][0]["message"]


def test_a11y_unknown_rule_uses_fallback():
    payload = _a11y_payload(findings=[{
        "file": "site/index.html", "line": 1, "rule_id": "Z99",
        "severity": "P0", "message": "未来规则",
    }])
    result = av.a11y_result("a11y", av.CHECKS["a11y"], payload, 1)
    assert result["records"][0]["fix_hint"] == av.A11Y_FALLBACK_HINT


def test_run_gate_dispatches_a11y():
    payload = json.dumps(_a11y_payload(findings=[{
        "file": "site/index.html", "line": 7, "rule_id": "E2-2",
        "severity": "P0", "message": "对比度不足",
    }]))
    result = av.run_gate("a11y", runner=lambda cmd, t: (1, payload, ""))
    assert result["rc"] == 1 and result["records"][0]["line"] == 7


def test_last_json_line_custom_keys():
    payload = json.dumps(_a11y_payload())
    assert av.last_json_line("NOTE x\n" + payload, ("summary", "findings"))["summary"]
    with pytest.raises(av.InfraError):
        av.last_json_line(payload, ("issues", "notes"))


def test_last_json_line_indented_multiline():
    payload = json.dumps(_a11y_payload(), indent=2)
    assert av.last_json_line("NOTE x\n" + payload, ("summary", "findings"))["findings"] == []
