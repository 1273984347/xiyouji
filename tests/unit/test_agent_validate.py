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
    file, line, precision = av.locate("C8", r"C8: docs\agent\archive-criteria\gates.md 同段重复（L42 与 L48）")
    assert (file, line, precision) == ("docs/agent/archive-criteria/gates.md", 48, "exact")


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
    # W1483 扩面后三门禁（原双门禁断言随注册表扩展合法过时·本断言保留防缩水）
    assert set(av.CHECKS) == {"a11y", "csp-drift", "doc-sync"}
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


# ---- W1480：适配器归因修复 D1-D6 回归（消息串逐字取自 2026-12-16 观察期真实信封
# tmpe/obs_harness_1216/*.json——非合成；判据消息形态漂移时本组会红） ----

M_C5 = ("C5: README.md:301「99 项自动化门禁」=99 ≠ stats.json gate_count=84"
        "（跑 python scripts/stats.py --w <批号> 刷新或修正文档）")
M_C5B_AGENTS = "C5b: AGENTS.md:3 标记数字 631 ≠ stats.json a1_a6_docs=632（跑 python scripts/stats.py --w <批号> 刷新）"
M_C5C = ("C5c: 裸聚合数字 1 处未实体化（W904 起判红——实体化加 <!--stats:KEY-->；豁免：整行或命中后置 "
         "<!--doc-sync:exempt-->·常量/历史时点/功能描述适用·前 20）：README.md:302「9 篇」")
M_C1 = "C1: README 抬头（2026-11-27）W1337 ≠ CHANGELOG 顶段（2026-12-15）W1479"
M_C2 = "C2: 交接头链 W1478 ≠ CHANGELOG 顶段 W1479"
M_C3 = "C3: gates.md 门禁清单止于 83，verify 实况最高槽位 84（声明落后于代码实况）"
M_C4G = ("C4-g: 台账 W1478 的 hash 68a7a25b4d6e6f5acd0ea2883a686e3f78cb5370 不在 main 历史链上"
         "（压缩/改写后失效·须改指承载 commit；确属存量则登记遗留总账「存量豁免基线」）")
M_C4_CLAIM = "C4: CHANGELOG 现役段 W1479 无对账表认领行（动工前须先在本表登记·预留豁免 bullet 不算认领·W719 流程遗漏实例）"
M_C4_COMMIT = "C4: 提交「test(w9487): 观察期伪造未登记提交（worktree·永不推送）」的 W9487 无 CHANGELOG 版段且未在对账表登记"
M_C10 = "C10: 板块 06-个人随笔（a2_docs）内容篇数异源复算 45 ≠ stats.json a2_docs=44（排除集口径漂移或未刷新 stats）"
M_C5D = "C5d: stats.json 与磁盘实算漂移（FAIL  2 键漂移——重跑 python scripts/stats.py --w <批号> 刷新）"
M_C5E_TOPIC = "C5e: 坑表主题「CSS / 视觉渲染」声明 90 条 ≠ 实测 91 条（改完坑表须实算分项·W1024 实证）"
M_C5E_SUM = "C5e: 坑表分项声明之和 434 ≠ 实测条目之和 435"
M_C5E_AGENTS = "C5e: AGENTS 分项「CSS / 视觉渲染」声明 91 ≠ 坑表 90 条（W1044 补分项对拍）"


def _rec(message):
    return av.to_record("doc-sync", av.CHECKS["doc-sync"], message)


def test_w1480_d1_colon_line_exact():
    assert (_rec(M_C5)["file"], _rec(M_C5)["line"], _rec(M_C5)["precision"]) == ("README.md", 301, "exact")
    assert (_rec(M_C5B_AGENTS)["file"], _rec(M_C5B_AGENTS)["line"],
            _rec(M_C5B_AGENTS)["precision"]) == ("AGENTS.md", 3, "exact")
    assert (_rec(M_C5C)["file"], _rec(M_C5C)["line"], _rec(M_C5C)["precision"]) == ("README.md", 302, "exact")


def test_w1480_d1_ratio_not_line():
    r = _rec("C5: 对比度 2.85:1 低于阈值 4.5:1（无文件路径形态）")
    assert r["file"] is None and r["line"] is None and r["precision"] == "none"


def test_w1480_d2_gates_md_known_name():
    r = _rec(M_C3)
    assert (r["file"], r["line"], r["precision"]) == ("docs/agent/archive-criteria/gates.md", None, "partial")


def test_w1480_d3_canonical_files():
    assert _rec(M_C1)["file"] == "README.md" and _rec(M_C1)["precision"] == "partial"
    assert _rec(M_C2)["file"] == "HANDOVER.md"
    assert _rec(M_C4G)["file"] == "docs/00-导读/W批次编号对账表.md"
    assert _rec(M_C4_CLAIM)["file"] == "docs/00-导读/W批次编号对账表.md"
    assert _rec(M_C10)["file"] == "scripts/output/stats.json"
    assert _rec(M_C5D)["file"] == "scripts/output/stats.json"
    assert _rec(M_C5E_TOPIC)["file"] == "docs/agent/archive-criteria/pitfalls-topics/css-visual.md"
    assert _rec(M_C5E_AGENTS)["file"] == "AGENTS.md"


def test_w1480_d3_none_stays_none():
    # 提交主张与 C5e 之和没有单一可指文件——不得硬安锚点（保持 unattributed 可见）
    for m in (M_C4_COMMIT, M_C5E_SUM):
        r = _rec(m)
        assert r["file"] is None and r["precision"] == "none"


def test_w1480_d4_hints():
    assert "实体化" in av.fix_hint("C5c") and "exempt" in av.fix_hint("C5c")
    assert av.fix_hint("C5d") == av.FIX_HINTS["C5"]
    assert av.fix_hint("C5b") == av.FIX_HINTS["C5"]
    assert av.fix_hint("C4-g") == av.FIX_HINTS["C4"]


def test_w1480_d5_dedupe_via_run_gate():
    issues = json.dumps({"issues": [M_C4_COMMIT, M_C4_COMMIT], "notes": []})
    result = av.run_gate("doc-sync", runner=lambda cmd, t: (1, issues, ""))
    assert result["rc"] == 1 and len(result["records"]) == 1


def test_w1480_d6_filelist_anchor():
    # D6：C4-f 消息的 .py/.cff/.ini 主体（RE_FILE 刻意不含这些后缀——防 C5d 处置命令误归因；
    # 但「文件清单 X」里 X 就是违规主体，W1480 施工态 5 条 none 实锤）
    r = _rec("C4-f: 文件清单 scripts/agent_validate.py 有工作树未提交残留（漏 add）")
    assert (r["file"], r["precision"]) == ("scripts/agent_validate.py", "partial")
    assert _rec("C4-f: 文件清单 CITATION.cff 有工作树未提交残留（漏 add）")["file"] == "CITATION.cff"
    assert _rec("C4-f: 文件清单 pytest.ini 有工作树未提交残留（漏 add）")["file"] == "pytest.ini"


def test_w1480_p2_suffix_and_agent_prefix():
    # 审查轮 P2-4：ini 后缀进冒号行号表 + branch2（C5b 的 pytest.ini:12 形态此前落 none）
    r = _rec("C5b: pytest.ini:12 标记数字 770 ≠ stats.json collected=2370（跑 python scripts/stats.py --w <批号> 刷新）")
    assert (r["file"], r["line"], r["precision"]) == ("pytest.ini", 12, "exact")
    # 审查轮 P2-7：.agent 点前缀目录经 branch1 完整归因（此前丢首点得 agent/skills/…）
    r = _rec("C5b: .agent/skills/puti-shouye/SKILL.md:65 标记数字 434 ≠ stats.json pitfalls_total=435（跑 python scripts/stats.py --w <批号> 刷新）")
    assert (r["file"], r["line"]) == (".agent/skills/puti-shouye/SKILL.md", 65)


def test_w1480_p2_canonical_narrowing():
    # 审查轮 P2-5①：C1 的 CHANGELOG parse-fail 病灶在 CHANGELOG 而非 README
    r = _rec("C1: CHANGELOG 未解析出现役顶段（期望 ### W###（日期）：标题 或历史 ### vX.Y.Z（日期）：W###）")
    assert r["file"] == "CHANGELOG.md"
    # 失配消息病灶仍在 README（收紧锚的负样本）
    assert _rec(M_C1)["file"] == "README.md"
    # 审查轮 P2-5②：C4-g 基础设施 fail-closed 无单一可指文件
    r = _rec("C4-g: 无法取得 git rev-list HEAD（git 调用失败）⇒ 本支 fail-closed 拒绝通过")
    assert r["file"] is None and r["precision"] == "none"


def test_w1480_p2_filelist_cjk_guard():
    # 审查轮 P2-2：显式终止锚不截断含「有/未」的路径名（全树现零实例·防潜伏）
    r = _rec("C4-f: 文件清单 docs/03-主题与情节专题/未解之谜.md 有工作树未提交残留（漏 add）")
    assert (r["file"], r["precision"]) == ("docs/03-主题与情节专题/未解之谜.md", "partial")


def test_w1483_registry_three_gates():
    assert set(av.CHECKS) == {"a11y", "csp-drift", "doc-sync"}
    assert av.CHECKS["csp-drift"]["slot"] == 56
    assert av.CHECKS["csp-drift"]["output"] == "text"
    assert av.CHECKS["csp-drift"]["marker"] == "---- 第 56 门禁 CSP 增量漂移："


_CSP_RED = ("基点：0553fca2·本批改动页 4 个\n"
            "FAIL  CSP 漂移：site/index.html 第 1 段内联块（哈希 sha256-a6xNcEZTfP5+） —— "
            "本批改动页 ∩ 漂移页命中；该段内联脚本字节已变但 CSP meta 未同步｜修复：python scripts/generate_csp.py\n"
            "---- 第 56 门禁 CSP 增量漂移：1 FAIL ----")


def test_w1483_csp_text_channel_parse():
    r = av.text_gate_result("csp-drift", av.CHECKS["csp-drift"], _CSP_RED, 1)
    assert r["rc"] == 1 and len(r["records"]) == 1
    rec = r["records"][0]
    assert (rec["file"], rec["check"], rec["precision"]) == ("site/index.html", "csp-drift/CSP", "partial")
    assert rec["fix_hint"] == av.FIX_HINTS["CSP"]
    assert "generate_csp" in rec["fix_hint"]


def test_w1483_csp_marker_missing_fail_closed():
    with pytest.raises(av.InfraError):
        av.text_gate_result("csp-drift", av.CHECKS["csp-drift"], "基点：x\n（无汇总行）", 1)


def test_w1480_p2_dedupe_docsync_only():
    # 审查轮 P2-3：去重仅限 doc-sync——a11y 同文件同行两条全等 finding 是合法同形
    finding = {"file": "site/x.html", "line": 9, "rule_id": "E9-9",
               "severity": "P0", "message": "<button> 缺少可访问名"}
    payload = json.dumps(_a11y_payload(findings=[finding, finding]))
    result = av.run_gate("a11y", runner=lambda cmd, t: (1, payload, ""))
    assert result["rc"] == 1 and len(result["records"]) == 2


def test_w1480_d6_remedy_command_still_not_attributed():
    # T10 同款不倒退：C5d 消息里「python scripts/stats.py」是处置命令，不是违规文件
    r = _rec("C5d: stats.json 与磁盘实算漂移——重跑 python scripts/stats.py --w W1480")
    assert r["file"] == "scripts/output/stats.json"  # canonical（D3）而非误归因的 .py 路径


def test_w1480_envelope_unattributed_shrinks():
    # 观察期 R2 场景回放：canonical 映射后 unattributed 只剩真无锚点的两条（提交主张 / C5e 之和）
    msgs = [M_C4_CLAIM, M_C5D, M_C10, M_C4G, M_C4_COMMIT, M_C5E_SUM]
    env = av.envelope("doc-sync", {"rc": 1, "records": [_rec(m) for m in msgs], "notes": []})
    assert env["unattributed"] == [M_C4_COMMIT, M_C5E_SUM]
    assert env["summary"]["by_precision"] == {"none": 2, "partial": 4}
