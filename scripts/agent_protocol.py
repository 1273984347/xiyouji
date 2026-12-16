#!/usr/bin/env python3
"""agent_protocol.py — Lv.4-1 双 Agent 手动接力协议校验器（stdlib-only）。

## 定位

只做一件事：按三份最小 JSON Schema 校验接力产物（findings / handoff / verification）。
**不是调度器**——Lv.4-1 调度由人工（主会话）手动触发；本脚本不改文件、不调 Agent、
不写盘，只读入 JSON 并返回退出码（0 通过 / 1 契约违规 / 2 基础设施错误）。

## 三份契约（scripts/agent_protocol/*.schema.json）

- findings.v1     审查 Agent 唯一输出；finding 形态与 harness.v1 记录对齐
- handoff.v1      角色间交接单：findings_ref + finding_ids + scope + state
- verification.v1 复验 Agent 输出：逐 gate verdict + 总体 verdict + failed_finding_ids

## 用法

    python scripts/agent_protocol.py validate --file <artifacts>/findings.json
    python scripts/agent_protocol.py validate --kind handoff --file <artifacts>/handoff.json
    python scripts/agent_protocol.py --self-test

校验器只实现本项目 schema 用到的 JSON Schema 子集：
type / const / enum / required / properties / additionalProperties(false) /
items / minItems / minLength / pattern / minimum（stdlib-only·不引入 jsonschema 依赖）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_DIR = os.path.join(HERE, "agent_protocol")

SCHEMAS = {
    "findings": "findings.schema.json",
    "handoff": "handoff.schema.json",
    "verification": "verification.schema.json",
    "sediment": "sediment.schema.json",  # W1488 Lv.4-3 第四角色（沉淀 curator）
}
# schema 字段 → kind（validate 未显式给 --kind 时据此推断；未知即契约违规）
SCHEMA_ID_TO_KIND = {
    "findings.v1": "findings",
    "handoff.v1": "handoff",
    "verification.v1": "verification",
    "sediment.v1": "sediment",
}

_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "null": type(None),
}


def _is_type(value, name: str) -> bool:
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "boolean":
        return isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def load_schema(kind: str) -> dict:
    with open(os.path.join(SCHEMA_DIR, SCHEMAS[kind]), encoding="utf-8") as f:
        return json.load(f)


def _err(errors: list, path: str, msg: str) -> None:
    errors.append("%s: %s" % (path, msg))


def _validate_string(node: str, schema: dict, path: str, errors: list) -> None:
    if "minLength" in schema and len(node) < schema["minLength"]:
        _err(errors, path, "长度应 ≥ %d（实际 %d）" % (schema["minLength"], len(node)))
    if "pattern" in schema and not re.search(schema["pattern"], node):
        _err(errors, path, "不匹配模式 %s（实际 %r）" % (schema["pattern"], node))


def _validate_number(node, schema: dict, path: str, errors: list) -> None:
    if "minimum" in schema and node < schema["minimum"]:
        _err(errors, path, "应 ≥ %s（实际 %s）" % (schema["minimum"], node))


def _validate_array(node: list, schema: dict, path: str, errors: list) -> None:
    if "minItems" in schema and len(node) < schema["minItems"]:
        _err(errors, path, "元素数应 ≥ %d（实际 %d）" % (schema["minItems"], len(node)))
    if "maxItems" in schema and len(node) > schema["maxItems"]:
        _err(errors, path, "元素数应 ≤ %d（实际 %d）" % (schema["maxItems"], len(node)))
    if "items" in schema:
        for i, item in enumerate(node):
            _validate(item, schema["items"], "%s[%d]" % (path, i), errors)


def _validate_object(node: dict, schema: dict, path: str, errors: list) -> None:
    for key in schema.get("required", []):
        if key not in node:
            _err(errors, path, "缺少必填字段 %r" % key)
    props = schema.get("properties", {})
    for key, val in node.items():
        if key in props:
            _validate(val, props[key], "%s.%s" % (path, key), errors)
        elif schema.get("additionalProperties") is False:
            _err(errors, path, "出现契约外字段 %r" % key)


def _validate(node, schema: dict, path: str, errors: list) -> None:
    """递归校验（只覆盖本项目 schema 子集；未知关键字不臆测语义）。"""
    if "const" in schema and node != schema["const"]:
        _err(errors, path, "值应恒为 %r（实际 %r）" % (schema["const"], node))
    if "enum" in schema and node not in schema["enum"]:
        _err(errors, path, "不在枚举 %r 内（实际 %r）" % (schema["enum"], node))
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_is_type(node, t) for t in types):
            _err(errors, path, "类型应为 %s（实际 %s）" % ("|".join(types), type(node).__name__))
            return  # 类型已错，后续按类型校验无意义
    if isinstance(node, str):
        _validate_string(node, schema, path, errors)
    elif isinstance(node, (int, float)) and not isinstance(node, bool):
        _validate_number(node, schema, path, errors)
    elif isinstance(node, list):
        _validate_array(node, schema, path, errors)
    elif isinstance(node, dict):
        _validate_object(node, schema, path, errors)


def _sem_findings(data: dict) -> list:
    errs: list = []
    if isinstance(data.get("findings"), list):
        ids = [f.get("id") for f in data["findings"] if isinstance(f, dict) and "id" in f]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errs.append("$.findings: finding id 重复 %r（对账需唯一）" % dup)
    return errs


def _sem_verification(data: dict) -> list:
    errs: list = []
    verdict = data.get("verdict")
    failed = data.get("failed_finding_ids")
    gates = data.get("gates")
    if isinstance(gates, list):
        gv = [g.get("verdict") for g in gates if isinstance(g, dict)]
        if "INFRA" in gv:
            expected = "INFRA"
        elif "FAIL" in gv:
            expected = "FAIL"
        else:
            expected = "PASS"
        if verdict != expected:
            errs.append("$.verdict: 总体 verdict=%r 与逐 gate verdict %r 不一致（应为 %s）"
                        % (verdict, gv, expected))
    if verdict == "PASS" and failed:
        errs.append("$.failed_finding_ids: verdict=PASS 时必须为空")
    if verdict == "FAIL" and not failed:
        errs.append("$.failed_finding_ids: verdict=FAIL 时不得为空（失败必须可回退到审查）")
    return errs


def _sem_sediment(data: dict) -> list:
    """沉淀契约不变量：失败必须归因到 角色/协议/判据；提项目记忆必须有 project_memory 教训。"""
    errs: list = []
    outcome = data.get("outcome")
    attr = data.get("attribution") if isinstance(data.get("attribution"), dict) else {}
    cls = attr.get("class")
    detail = str(attr.get("detail", "")).strip()
    if outcome == "PASS":
        if cls != "none":
            errs.append("$.attribution.class: outcome=PASS 时应为 none（实际 %r）" % cls)
    elif outcome in ("FAIL", "ESCALATED"):
        if cls not in ("role", "protocol", "criterion"):
            errs.append("$.attribution.class: outcome=%s 必须归因到 role/protocol/criterion（实际 %r）"
                        % (outcome, cls))
        if not detail:
            errs.append("$.attribution.detail: 失败归因（%s）时 detail 不得为空" % cls)
    lessons = data.get("lessons")
    if isinstance(lessons, list):
        ids = [x.get("id") for x in lessons if isinstance(x, dict) and "id" in x]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            errs.append("$.lessons: lesson id 重复 %r" % dup)
        promo = data.get("promotion") if isinstance(data.get("promotion"), dict) else {}
        has_project = any(isinstance(x, dict) and x.get("carrier") == "project_memory" for x in lessons)
        if promo.get("requested") is True and not has_project:
            errs.append("$.promotion.requested=true 时 lessons 至少一条 carrier=project_memory")
    return errs


_SEMANTICS = {
    "findings": _sem_findings,
    "verification": _sem_verification,
    "sediment": _sem_sediment,
}


def validate_semantics(kind: str, data) -> list:
    """跨字段不变量（schema 子集表达不了的协议语义；按 kind 分派到各 _sem_*）。"""
    if not isinstance(data, dict):
        return []
    fn = _SEMANTICS.get(kind)
    return fn(data) if fn else []


def validate_document(kind: str, data) -> list:
    """校验已解析的文档（schema + 跨字段语义），返回错误串列表（空 = 通过）。"""
    errors: list = []
    _validate(data, load_schema(kind), "$", errors)
    errors.extend(validate_semantics(kind, data))
    return errors


def infer_kind(data) -> str | None:
    if isinstance(data, dict):
        return SCHEMA_ID_TO_KIND.get(data.get("schema"))
    return None


def validate_file(path: str, kind: str | None = None) -> tuple:
    """返回 (errors, kind)。文件不可解析时抛 ValueError（调用方转 exit 2）。"""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as exc:
        raise ValueError("无法读取 %s：%s" % (path, exc)) from exc
    except json.JSONDecodeError as exc:
        raise ValueError("JSON 不可解析 %s：%s" % (path, exc)) from exc
    kind = kind or infer_kind(data)
    if kind not in SCHEMAS:
        return (["$: 无法识别 schema（应显式 --kind 或 schema ∈ findings/handoff/verification）"], kind or "?")
    return (validate_document(kind, data), kind)


# ---------------------------------------------------------------------------
# 自测（--self-test）：三契约各 1 正例 + 负例（缺必填/枚举外/额外字段/模式不符）
# ---------------------------------------------------------------------------
def _sample_findings(ok: bool = True) -> dict:
    doc = {
        "schema": "findings.v1",
        "task": "T7 L-26 a11y 对比度判据根修",
        "batch": "W1484",
        "role": "reviewer",
        "created_at": "2026-12-17T01:00:00+08:00",
        "findings": [
            {
                "id": "F-001",
                "gate": "a11y",
                "code": "E2-2",
                "file": "scripts/a11y_audit.py",
                "line": 510,
                "precision": "exact",
                "severity": "P1",
                "message": "E2-2 findings 行号硬编码 0",
                "evidence": "findings.append(_finding(file_path, 0, R_CONTRAST, ...))",
                "suggested_action": "行号取 style 块/规则所在行",
            }
        ],
    }
    if not ok:
        doc["findings"][0]["severity"] = "urgent"  # 枚举外
    return doc


def _sample_handoff(ok: bool = True) -> dict:
    doc = {
        "schema": "handoff.v1",
        "task": "T7 L-26 a11y 对比度判据根修",
        "batch": "W1484",
        "from_role": "reviewer",
        "to_role": "fixer",
        "round": 1,
        "findings_ref": "docs/agent/relay-runs/W1484/findings.json",
        "finding_ids": ["F-001", "F-002"],
        "scope": {
            "files": ["scripts/a11y_audit.py", "tests/unit/test_a11y_audit.py"],
            "non_goals": ["不改判据阈值", "不碰 site/ 页面"],
        },
        "context": "TODOS §二 T7 / 遗留总账 L-26",
        "state": {"review": "done", "fix": "in_progress", "verify": "pending"},
        "created_at": "2026-12-17T01:05:00+08:00",
    }
    if not ok:
        del doc["finding_ids"]  # 缺必填
    return doc


def _sample_verification(ok: bool = True) -> dict:
    doc = {
        "schema": "verification.v1",
        "task": "T7 L-26 a11y 对比度判据根修",
        "batch": "W1484",
        "role": "verifier",
        "round": 1,
        "ran_at": "2026-12-17T01:30:00+08:00",
        "gates": [
            {"gate": "a11y", "verdict": "PASS", "exit": 0, "count": 0,
             "command": "python scripts/agent_validate.py --gate a11y --json"},
            {"gate": "pytest", "verdict": "PASS", "exit": 0,
             "command": "python -m pytest tests/unit/test_a11y_audit.py -q"},
        ],
        "verdict": "PASS",
        "failed_finding_ids": [],
        "created_at": "2026-12-17T01:30:00+08:00",
    }
    if not ok:
        doc["extra"] = True  # additionalProperties: false
    return doc


def _sample_sediment(ok: bool = True) -> dict:
    doc = {
        "schema": "sediment.v1",
        "task": "T7 L-26 a11y 对比度判据根修",
        "batch": "W1484",
        "role": "curator",
        "round": 1,
        "created_at": "2026-12-17T02:30:00+08:00",
        "outcome": "PASS",
        "attribution": {"class": "none", "detail": "round 1 一次通过"},
        "lessons": [
            {"id": "L-001", "summary": "行号取真实源码位置而非常量 0", "carrier": "project_memory",
             "target": "pitfalls"},
            {"id": "L-002", "summary": "F-003 @media 嵌套块另行登记 T10", "carrier": "task_only"},
        ],
        "promotion": {"requested": True, "requires_governor_approval": True},
    }
    if not ok:
        doc["schema"] = "sediment.v0"
    return doc


def self_test() -> int:
    cases = [
        ("T1 findings 正例通过", _sample_findings(True), "findings", 0),
        ("T2 findings 枚举外必红", _sample_findings(False), "findings", 1),
        ("T3 handoff 正例通过", _sample_handoff(True), "handoff", 0),
        ("T4 handoff 缺必填必红", _sample_handoff(False), "handoff", 1),
        ("T5 verification 正例通过", _sample_verification(True), "verification", 0),
        ("T6 verification 额外字段必红", _sample_verification(False), "verification", 1),
    ]
    failed = 0
    for label, doc, kind, expect in cases:
        n = len(validate_document(kind, doc))
        ok = (n == 0) if expect == 0 else (n > 0)
        print("%s  %s" % ("PASS" if ok else "FAIL", label))
        failed += 0 if ok else 1
    # T7 字段级细节：finding id 模式不符 / 类型错 / 缺失字段名出现在错误串里
    bad = _sample_findings(True)
    bad["findings"][0]["id"] = "X1"
    errs = validate_document("findings", bad)
    ok7 = any("不匹配模式" in e for e in errs)
    print("%s  T7 finding id 模式不符报出具体字段" % ("PASS" if ok7 else "FAIL"))
    failed += 0 if ok7 else 1
    # T8 推断 kind：schema 字段决定；未知 schema 返回 None
    ok8 = infer_kind(_sample_handoff(True)) == "handoff" and infer_kind({"schema": "nope"}) is None
    print("%s  T8 schema 字段推断 kind" % ("PASS" if ok8 else "FAIL"))
    failed += 0 if ok8 else 1
    # T9 handoff 角色枚举约束（from_role 不可为任意串）
    badh = _sample_handoff(True)
    badh["from_role"] = "scheduler"
    ok9 = any("from_role" in e for e in validate_document("handoff", badh))
    print("%s  T9 handoff 角色枚举外必红" % ("PASS" if ok9 else "FAIL"))
    failed += 0 if ok9 else 1
    # T10 跨字段：FAIL 无 failed_finding_ids（无法回退到审查）必红
    badv = _sample_verification(True)
    badv["verdict"] = "FAIL"
    ok10 = any("failed_finding_ids" in e for e in validate_document("verification", badv))
    print("%s  T10 verification FAIL 无 failed_finding_ids 必红" % ("PASS" if ok10 else "FAIL"))
    failed += 0 if ok10 else 1
    # T11 跨字段：逐 gate FAIL 而总体自报 PASS 必红
    badv2 = _sample_verification(True)
    badv2["gates"][1]["verdict"] = "FAIL"
    ok11 = any("不一致" in e for e in validate_document("verification", badv2))
    print("%s  T11 verification 总体 verdict 与逐 gate 不一致必红" % ("PASS" if ok11 else "FAIL"))
    failed += 0 if ok11 else 1
    # T12 findings：id 重复必红（handoff 按 id 对账会歧义）
    dupf = _sample_findings(True)
    dupf["findings"].append(dict(dupf["findings"][0]))
    ok12 = any("重复" in e for e in validate_document("findings", dupf))
    print("%s  T12 findings id 重复必红" % ("PASS" if ok12 else "FAIL"))
    failed += 0 if ok12 else 1
    # W1488 Lv.4-3 第四契约 sediment.v1：正例通过 + 失败无归因必红 + 提项目记忆无载体必红
    sed = _sample_sediment(True)
    ok13 = validate_document("sediment", sed) == []
    print("%s  T13 sediment 正例通过" % ("PASS" if ok13 else "FAIL"))
    failed += 0 if ok13 else 1
    bad_sed = _sample_sediment(True)
    bad_sed["outcome"] = "FAIL"
    bad_sed["attribution"] = {"class": "none", "detail": ""}
    ok14 = bool(validate_document("sediment", bad_sed))
    print("%s  T14 sediment 失败未归因必红" % ("PASS" if ok14 else "FAIL"))
    failed += 0 if ok14 else 1
    bad_sed2 = _sample_sediment(True)
    bad_sed2["lessons"] = [{"id": "L-001", "summary": "只留任务记忆", "carrier": "task_only"}]
    bad_sed2["promotion"] = {"requested": True, "requires_governor_approval": True}
    ok15 = bool(validate_document("sediment", bad_sed2))
    print("%s  T15 sediment 提项目记忆须有 project_memory 教训" % ("PASS" if ok15 else "FAIL"))
    failed += 0 if ok15 else 1
    print("---- %d 例，%d FAIL ----" % (len(cases) + 9, failed))
    return 0 if failed == 0 else 1


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Lv.4-1 接力协议 schema 校验器（只读·不调度）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pv = sub.add_parser("validate", help="校验一份接力产物 JSON")
    pv.add_argument("--file", required=True)
    pv.add_argument("--kind", choices=sorted(SCHEMAS), default=None)
    args = ap.parse_args(argv)
    try:
        errors, kind = validate_file(args.file, args.kind)
    except ValueError as exc:
        print("INFRA  %s" % exc)
        return 2
    if errors:
        print("FAIL  %s（%s）" % (args.file, kind))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("OK  %s（%s）" % (args.file, kind))
    return 0


if __name__ == "__main__":
    sys.exit(main())
