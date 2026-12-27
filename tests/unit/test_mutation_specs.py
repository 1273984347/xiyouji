"""变异规格防腐烂测试（W1376）

规格文件 `scripts/output/mutation-specs.json` 最容易的失效方式不是写错，而是**悄悄过期**：
被改的文件重命名、被判据覆盖的那段文本被改写、门禁脚本改名 —— 规格仍写着，但 `find` 再也匹配不上，
于是 `--apply` 静默跳过（`find_not_matched`），覆盖率数字却照旧好看。

本测试把「规格可用性」变成机器判据：任何一条规格的 script / target / find 与仓库实况脱钩即 FAIL。
"""
import json
import sys
from pathlib import Path

CANON_SPEC = "scripts/output/mutation-specs.json"
REQUIRED = ("id", "script", "mutations", "expect", "note")


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()


def load():
    return json.loads((ROOT / CANON_SPEC).read_text(encoding="utf-8"))


def test_spec_schema_and_unique_ids():
    d = load()
    specs = d["specs"]
    assert specs, "规格为空"
    ids = [s["id"] for s in specs]
    assert len(ids) == len(set(ids)), "规格 id 重复：%s" % ids
    for s in specs:
        for k in REQUIRED:
            assert s.get(k), "%s 缺字段 %s" % (s.get("id"), k)
        assert s["expect"] in ("FAIL", "PASS"), "%s expect 非法：%s" % (s["id"], s["expect"])
        # expect=FAIL 必须有判红字样——否则「脚本崩了」会被当成「抓到缺陷」（W1376）
        if s["expect"] == "FAIL":
            assert s.get("expect_marker"), "%s 缺 expect_marker" % s["id"]
        assert s["mutations"], "%s 无 mutations" % s["id"]
        for m in s["mutations"]:
            assert m["type"] in ("replace_text", "delete_line", "create_file"), \
                "%s 未知 type：%s" % (s["id"], m["type"])
            if m["type"] == "create_file":
                assert m.get("content") is not None, "%s create_file 缺 content" % s["id"]


def test_every_spec_target_and_find_still_match():
    """防腐烂：script 存在、target 存在、find 片段仍在文件里。

    W1400：find / replace 支持 `{{stats:KEY}}` 自校准 Token——判定前按 stats.json 现值解析，
    与 `mutation_lab._apply_one_mutation` 同一解析器（口径同源，禁止测试与执行器各写一套）。
    """
    sys.path.insert(0, str(ROOT / "scripts"))
    import mutation_lab as ml

    stats = ml.load_stats()
    bad = []
    for s in load()["specs"]:
        if not (ROOT / s["script"]).is_file():
            bad.append("%s: 门禁脚本不存在 %s" % (s["id"], s["script"]))
            continue
        for m in s["mutations"]:
            tp = ROOT / m["target"]
            if m["type"] == "create_file":
                # create_file 的目标**本就不该存在**（W1378）；存在反而说明上轮没清理干净
                if tp.exists():
                    bad.append("%s: create_file 目标已存在（残留？）%s" % (s["id"], m["target"]))
                continue
            if not tp.is_file():
                bad.append("%s: 目标不存在 %s" % (s["id"], m["target"]))
                continue
            text = tp.read_text(encoding="utf-8", errors="surrogateescape")
            try:
                find = ml.resolve_tokens(m["find"], stats=stats)
            except (KeyError, TypeError) as exc:
                bad.append("%s: Token 不可解析（%s）——%s" % (s["id"], m["target"], exc))
                continue
            if find not in text:
                bad.append("%s: find 片段已失效（%s）——改判据或被改文件后须同步更新规格"
                           % (s["id"], m["target"]))
    assert not bad, "规格与仓库实况脱钩：\n  " + "\n  ".join(bad)


def test_stats_token_resolver_and_mut014_self_calibration():
    """W1400 根修锁：Token 三态（取值 / 减法 / 未知键 fail-closed）+ MUT-014 不得退回字面量。"""
    sys.path.insert(0, str(ROOT / "scripts"))
    import mutation_lab as ml

    assert ml.resolve_tokens("{{stats:pitfalls_total}}", stats={"pitfalls_total": 431}) == "431"
    assert ml.resolve_tokens("{{stats:pitfalls_total-1}}", stats={"pitfalls_total": 431}) == "430"
    assert ml.resolve_tokens("plain", stats={}) == "plain"
    for bad_stats, token in (({}, "{{stats:pitfalls_total}}"),
                             ({"pitfalls_total": "x"}, "{{stats:pitfalls_total-1}}")):
        try:
            ml.resolve_tokens(token, stats=bad_stats)
        except (KeyError, TypeError):
            pass
        else:
            raise AssertionError("Token 未 fail-closed：%s / %r" % (token, bad_stats))

    mut014 = next(s for s in load()["specs"] if s["id"] == "MUT-014")
    find = mut014["mutations"][0]["find"]
    assert "{{stats:pitfalls_total}}" in find, "MUT-014 find 退回计数字面量（每增一条坑位即失效）"
    assert not any(ch.isdigit() for ch in find), "MUT-014 find 仍含硬编码数字：%s" % find


def test_has_negative_controls():
    """必须存在负对照（expect=PASS）：否则「永远红的门禁」也能通过全部 FAIL 规格。"""
    specs = load()["specs"]
    neg = [s["id"] for s in specs if s["expect"] == "PASS"]
    assert len(neg) >= 2, "负对照不足 2 条：%s" % neg


def test_runner_supports_stage_and_create_file():
    """W1378 能力锁：stage（造索引态）与 create_file（新建文件）必须在实现里存在。"""
    src = (ROOT / "scripts" / "mutation_lab.py").read_text(encoding="utf-8")
    assert 's.get("stage")' in src, "mutation_lab 未接入 stage"
    assert '"create_file"' in src, "mutation_lab 未接入 create_file"
    assert '"add", "--"' in src and '"reset", "--"' in src, "stage 未做 add/reset 成对"

def test_runner_supports_node_deps_and_timeout():
    """W1380 能力锁：浏览器门禁依赖自准备（node_deps）与超时可配（timeout）。"""
    src = (ROOT / "scripts" / "mutation_lab.py").read_text(encoding="utf-8")
    assert "def _ensure_node_deps(" in src, "缺 _ensure_node_deps"
    assert 's.get("node_deps")' in src, "node_deps 未接入执行链"
    assert "playwright-core" in src, "依赖清单未含 playwright-core"
    assert 's.get("timeout")' in src and "300" in src, "timeout 未接入执行链"


def test_ratchet_gate_specs_present():
    """W1382：棘轮门禁须有一破一守两条规格，且私有 class 数拉开梯度。"""
    import re
    specs = json.loads((ROOT / "scripts" / "output" / "mutation-specs.json").read_text(encoding="utf-8"))["specs"]
    by_id = {s["id"]: s for s in specs}
    bad = by_id["MUT-037"]["mutations"][0]["content"]
    few = by_id["MUT-038"]["mutations"][0]["content"]
    n_bad = len(re.findall(r"zzmutclass\d+", bad))
    n_few = len(re.findall(r"zzmutfew\d+", few))
    assert n_bad >= 40 and n_few == 5, (n_bad, n_few)
    assert by_id["MUT-037"]["expect"] == "FAIL" and by_id["MUT-038"]["expect"] == "PASS"


def test_closure_gate_spec_uses_registered_args():
    """W1381：check_json_copies 的规格必须带 verify 注册的 --closure-only。"""
    import re
    vd = (ROOT / "scripts" / "verify_delivery.py").read_text(encoding="utf-8")
    blocks = re.split(r"\n    _(?:Strict|Simple)Gate\(", vd)
    reg = [b for b in blocks if "check_json_copies.py" in b]
    assert reg and "--closure-only" in reg[0], "verify 注册的实参变了"
    specs = json.loads((ROOT / "scripts" / "output" / "mutation-specs.json").read_text(encoding="utf-8"))["specs"]
    for sid in ("MUT-035", "MUT-036"):
        sp = next(x for x in specs if x["id"] == sid)
        assert "--closure-only" in sp.get("args", []), "%s 实参未对齐注册面" % sid


def test_browser_gate_specs_present():
    """W1380：两个浏览器门禁必须各有规格，且声明 node_deps=True。"""
    specs = json.loads((ROOT / "scripts" / "output" / "mutation-specs.json").read_text(encoding="utf-8"))["specs"]
    by_id = {s["id"]: s for s in specs}
    for sid, script in (("MUT-033", "check_vermilion_solid.js"), ("MUT-034", "check_chart_values.js")):
        assert sid in by_id, "%s 缺失" % sid
        sp = by_id[sid]
        assert sp["script"].endswith(script), (sid, sp["script"])
        assert sp.get("node_deps") is True, "%s 未声明 node_deps" % sid
        assert sp.get("expect_marker"), "%s 缺 expect_marker" % sid


def test_runner_picks_node_for_js_gates():
    """W1376 根修锁：.js 门禁必须用 node 启动（用 python 会 SyntaxError ⇒ 假阳性）。"""
    sys.path.insert(0, str(ROOT / "scripts"))
    import mutation_lab as ml  # noqa: F401  存在性断言
    src = (ROOT / "scripts" / "mutation_lab.py").read_text(encoding="utf-8")
    assert 'node" if gate.endswith(".js")' in src, "mutation_lab 未按扩展名选解释器"
    assert "expect_marker" in src, "mutation_lab 未接入 expect_marker"


def test_mut009_targets_current_gates_top_slot():
    """W1551/L-30 根修锁：MUT-009 必须变异 gates.md 当前顶槽。

    第 41 槽 C2 只对账 gates.md 条目 max 与 verify_delivery 最高槽位；
    W1548 新增第 86 槽后顶槽从 85→86，而 MUT-009 仍改 85 ⇒ 变异不再转红
    （L-30 / T15）。本断言使「新增槽位漏同步变异目标」在单测面立刻可见，
    不依赖收官链 68 秒变异运行（修机制而非补单次数据）。
    """
    import re
    gates = (ROOT / "docs" / "agent" / "archive-criteria" / "gates.md").read_text(encoding="utf-8")
    top = max(int(x) for x in re.findall(r"^(\d+)\. \*\*", gates, re.M))
    specs = json.loads((ROOT / CANON_SPEC).read_text(encoding="utf-8"))["specs"]
    mut = next(x for x in specs if x["id"] == "MUT-009")
    find = mut["mutations"][0]["find"]
    m = re.match(r"^(\d+)\. \*\*", find)
    assert m and int(m.group(1)) == top, (
        f"MUT-009 目标槽 {find[:20]!r} ≠ gates.md 当前顶槽 {top}（新增槽位须同步变异目标）")
