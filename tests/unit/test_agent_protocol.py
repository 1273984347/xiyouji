"""W1484 单元测试·agent_protocol.py（Lv.4-1 接力协议校验器）。

覆盖契约：
- 三份 schema 正例通过 / 负例必红（枚举外、缺必填、额外字段、模式不符）
- schema 字段自动推断 kind；未知 schema fail-closed
- validate_file 文件不可解析 → ValueError（CLI 转 exit 2）
- CLI：合规 0 / 违规 1 / 文件缺失 2；--self-test 0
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
import agent_protocol as ap


def _findings_ok():
    return ap._sample_findings(True)


def _handoff_ok():
    return ap._sample_handoff(True)


def _verification_ok():
    return ap._sample_verification(True)


def test_schemas_load_all_three():
    for kind in ("findings", "handoff", "verification"):
        schema = ap.load_schema(kind)
        assert schema["type"] == "object"


def test_findings_valid_passes():
    assert ap.validate_document("findings", _findings_ok()) == []


def test_findings_unknown_severity_red():
    doc = _findings_ok()
    doc["findings"][0]["severity"] = "urgent"
    errs = ap.validate_document("findings", doc)
    assert any("severity" in e for e in errs)


def test_findings_missing_id_red():
    doc = _findings_ok()
    del doc["findings"][0]["id"]
    errs = ap.validate_document("findings", doc)
    assert any("id" in e and "缺少必填字段" in e for e in errs)


def test_findings_line_must_be_positive_int_or_null():
    doc = _findings_ok()
    doc["findings"][0]["line"] = 0
    assert any("line" in e for e in ap.validate_document("findings", doc))
    doc["findings"][0]["line"] = None
    assert ap.validate_document("findings", doc) == []


def test_findings_additional_property_red():
    doc = _findings_ok()
    doc["findings"][0]["extra"] = 1
    assert any("extra" in e for e in ap.validate_document("findings", doc))


def test_handoff_valid_passes():
    assert ap.validate_document("handoff", _handoff_ok()) == []


def test_handoff_missing_finding_ids_red():
    doc = _handoff_ok()
    del doc["finding_ids"]
    errs = ap.validate_document("handoff", doc)
    assert any("finding_ids" in e for e in errs)


def test_handoff_state_missing_key_red():
    doc = _handoff_ok()
    del doc["state"]["verify"]
    errs = ap.validate_document("handoff", doc)
    assert any("verify" in e for e in errs)


def test_verification_valid_passes():
    assert ap.validate_document("verification", _verification_ok()) == []


def test_verification_failed_ids_pattern_red():
    doc = _verification_ok()
    doc["verdict"] = "FAIL"
    doc["failed_finding_ids"] = ["F-1"]
    errs = ap.validate_document("verification", doc)
    assert any("failed_finding_ids" in e for e in errs)


def test_verification_gate_unknown_red():
    doc = _verification_ok()
    doc["gates"][0]["gate"] = "deploy"
    errs = ap.validate_document("verification", doc)
    assert any("gate" in e for e in errs)


def test_infer_kind_roundtrip():
    assert ap.infer_kind(_findings_ok()) == "findings"
    assert ap.infer_kind(_handoff_ok()) == "handoff"
    assert ap.infer_kind(_verification_ok()) == "verification"
    assert ap.infer_kind({"schema": "unknown.v9"}) is None
    assert ap.infer_kind([1, 2]) is None


def test_validate_file_infers_kind(tmp_path):
    p = tmp_path / "findings.json"
    p.write_text(json.dumps(_findings_ok(), ensure_ascii=False), encoding="utf-8")
    errors, kind = ap.validate_file(str(p))
    assert (errors, kind) == ([], "findings")


def test_validate_file_bad_json_raises(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError):
        ap.validate_file(str(p))


def test_validate_file_missing_raises():
    with pytest.raises(ValueError):
        ap.validate_file("does/not/exist.json")


def test_validate_file_unknown_schema_red(tmp_path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps({"schema": "mystery.v1"}), encoding="utf-8")
    errors, _ = ap.validate_file(str(p))
    assert errors and "无法识别" in errors[0]


def test_cli_exit_codes(tmp_path, capsys):
    good = tmp_path / "g.json"
    good.write_text(json.dumps(_findings_ok(), ensure_ascii=False), encoding="utf-8")
    assert ap.main(["validate", "--file", str(good)]) == 0
    assert "OK" in capsys.readouterr().out

    bad = tmp_path / "b.json"
    bad.write_text(json.dumps({"schema": "findings.v1"}), encoding="utf-8")
    assert ap.main(["validate", "--file", str(bad)]) == 1
    assert "FAIL" in capsys.readouterr().out

    assert ap.main(["validate", "--file", str(tmp_path / "nope.json")]) == 2
    assert "INFRA" in capsys.readouterr().out


def test_cli_kind_override_rejects_wrong_kind(tmp_path):
    p = tmp_path / "h.json"
    p.write_text(json.dumps(_handoff_ok(), ensure_ascii=False), encoding="utf-8")
    # 内容为 handoff，但显式 --kind findings ⇒ schema 字段 const 不符必红
    assert ap.main(["validate", "--kind", "findings", "--file", str(p)]) == 1


def test_duplicate_finding_ids_red():
    doc = _findings_ok()
    doc["findings"].append(dict(doc["findings"][0]))
    errs = ap.validate_document("findings", doc)
    assert any("重复" in e for e in errs)


def test_verification_fail_requires_failed_ids():
    doc = _verification_ok()
    doc["verdict"] = "FAIL"
    doc["failed_finding_ids"] = []
    errs = ap.validate_document("verification", doc)
    assert any("failed_finding_ids" in e for e in errs)
    doc["failed_finding_ids"] = ["F-001"]
    doc["gates"][0]["verdict"] = "FAIL"
    doc["gates"][0]["exit"] = 1
    assert ap.validate_document("verification", doc) == []


def test_verification_overall_must_match_gates():
    doc = _verification_ok()
    doc["gates"][0]["verdict"] = "FAIL"
    doc["gates"][0]["exit"] = 1
    errs = ap.validate_document("verification", doc)
    assert any("不一致" in e for e in errs)
    doc["verdict"] = "FAIL"
    doc["failed_finding_ids"] = ["F-001"]
    assert ap.validate_document("verification", doc) == []


def test_verification_pass_with_failed_ids_red():
    doc = _verification_ok()
    doc["failed_finding_ids"] = ["F-001"]
    errs = ap.validate_document("verification", doc)
    assert any("必须为空" in e for e in errs)


def test_verification_infra_dominates():
    doc = _verification_ok()
    doc["gates"].append({"gate": "csp-drift", "verdict": "INFRA", "exit": 2})
    errs = ap.validate_document("verification", doc)
    assert any("INFRA" in e for e in errs)
    doc["verdict"] = "INFRA"
    assert ap.validate_document("verification", doc) == []


def test_self_test_all_green(capsys):
    assert ap.self_test() == 0
    assert "0 FAIL" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# W1488 Lv.4-3 第四契约：sediment.v1（沉淀角色）
# ---------------------------------------------------------------------------

def test_schema_sediment_loads():
    assert ap.load_schema("sediment")["title"].startswith("sediment.v1")


def test_sediment_valid_passes_and_kind_inferred():
    doc = ap._sample_sediment(True)
    assert ap.validate_document("sediment", doc) == []
    assert ap.infer_kind(doc) == "sediment"


def test_sediment_fail_without_attribution_red():
    doc = ap._sample_sediment(True)
    doc["outcome"] = "FAIL"
    doc["attribution"] = {"class": "none", "detail": "x"}
    assert any("role/protocol/criterion" in e for e in ap.validate_document("sediment", doc))
    doc["attribution"] = {"class": "role", "detail": " "}
    assert any("detail" in e for e in ap.validate_document("sediment", doc))
    doc["attribution"] = {"class": "protocol", "detail": "handoff 缺字段"}
    assert ap.validate_document("sediment", doc) == []


def test_sediment_pass_with_attribution_class_red():
    doc = ap._sample_sediment(True)
    doc["attribution"] = {"class": "criterion", "detail": "不应有"}
    assert any("none" in e for e in ap.validate_document("sediment", doc))


def test_sediment_promotion_requires_project_memory_lesson():
    doc = ap._sample_sediment(True)
    doc["lessons"] = [{"id": "L-001", "summary": "only task", "carrier": "task_only"}]
    assert any("project_memory" in e for e in ap.validate_document("sediment", doc))


def test_sediment_duplicate_lesson_ids_red():
    doc = ap._sample_sediment(True)
    doc["lessons"].append(dict(doc["lessons"][0]))
    assert any("重复" in e for e in ap.validate_document("sediment", doc))


def test_sediment_requires_governor_approval_const_true():
    doc = ap._sample_sediment(True)
    doc["promotion"]["requires_governor_approval"] = False
    assert any("requires_governor_approval" in e for e in ap.validate_document("sediment", doc))


def test_sediment_cli_validate(tmp_path):
    p = tmp_path / "sediment.json"
    p.write_text(json.dumps(ap._sample_sediment(True), ensure_ascii=False), encoding="utf-8")
    assert ap.main(["validate", "--file", str(p)]) == 0


# ---------------------------------------------------------------------------
# W1508 · trace_id 可选字段：四契约一致，带/不带均可过，非串必拒
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("kind", ["findings", "handoff", "verification", "sediment"])
def test_trace_id_optional_absent_still_passes(kind):
    """旧产物不带 trace_id 仍须过（可选字段，不得破坏既有产物兼容）。"""
    doc = getattr(ap, "_sample_%s" % kind)(True)
    assert "trace_id" not in doc
    assert ap.validate_document(kind, doc) == []


@pytest.mark.parametrize("kind", ["findings", "handoff", "verification", "sediment"])
def test_trace_id_present_valid_passes(kind):
    doc = getattr(ap, "_sample_%s" % kind)(True)
    doc["trace_id"] = "W1508:task-x"
    assert ap.validate_document(kind, doc) == []


@pytest.mark.parametrize("kind", ["findings", "handoff", "verification", "sediment"])
def test_trace_id_non_string_or_empty_red(kind):
    doc = getattr(ap, "_sample_%s" % kind)(True)
    doc["trace_id"] = 123
    assert ap.validate_document(kind, doc) != []
    doc2 = getattr(ap, "_sample_%s" % kind)(True)
    doc2["trace_id"] = ""
    assert ap.validate_document(kind, doc2) != []
