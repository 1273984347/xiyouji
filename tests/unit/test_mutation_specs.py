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
    """防腐烂：script 存在、target 存在、find 片段仍在文件里。"""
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
            if m["find"] not in text:
                bad.append("%s: find 片段已失效（%s）——改判据或被改文件后须同步更新规格"
                           % (s["id"], m["target"]))
    assert not bad, "规格与仓库实况脱钩：\n  " + "\n  ".join(bad)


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


def test_runner_picks_node_for_js_gates():
    """W1376 根修锁：.js 门禁必须用 node 启动（用 python 会 SyntaxError ⇒ 假阳性）。"""
    sys.path.insert(0, str(ROOT / "scripts"))
    import mutation_lab as ml  # noqa: F401  存在性断言
    src = (ROOT / "scripts" / "mutation_lab.py").read_text(encoding="utf-8")
    assert 'node" if gate.endswith(".js")' in src, "mutation_lab 未按扩展名选解释器"
    assert "expect_marker" in src, "mutation_lab 未接入 expect_marker"
