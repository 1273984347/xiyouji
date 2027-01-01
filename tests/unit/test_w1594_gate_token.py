"""W1594 Phase 5：gate 令牌（content_anchor+spec_hash·W1321 语义锚暂存态）+ 统一门禁注册表/退役线 + §7 注入 9/5.

覆盖：
  · decide_token 判定矩阵（笔数 / 暂存态树 / spec 锚 / legacy 退化 / 缺指纹渐进）
  · §7 注入 5：gate 后「暂存改写」再提交 ⇒ 待推树 ≠ gate 验过的树 ⇒ 令牌失效拒推（真 git 仓）
  · §7 注入 9：节点判据=结构化退出码——stdout 打 PASS 但 rc=1 不得判绿
    （管道 `cmd | tail` 会吞退出码 ⇒ 编排器判据只取 subprocess list 形态的 rc，不读 stdout 文案）
  · gate_registry：四族聚合计数/槽位字段契约/双轨触发单源/退役线纯函数
"""
import json
import pathlib
import subprocess
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import batch_closeout as bc  # noqa: E402
import closeout_dag as dag  # noqa: E402
import gate_registry as gr  # noqa: E402
import pre_push_gate as ppg  # noqa: E402
from check_gate_fingerprint import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    RC_MISSING,
    RC_PASS,
    RC_REJECT,
    anchor_from_ls_tree,
    anchor_from_stage,
    decide,
    decide_token,
)
from gate_registry import TRACK_CHECK_NODES  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）

# W1595 起令牌须带全量收据 run（valid_receipt 同源判据）——本文件只验锚/spec 语义，收据恒给满绿
RUN_OK = {"partial": False, "partial_cause": "", "steps": {s: "PASS" for s in ppg.STEP_ORDER}}
FP2 = {"content_anchor": "T1", "spec_hash": "S1", "spec_rel": "spec.json", "run": RUN_OK}


# ---------------------------------------------------------------- 注入 5（令牌判定矩阵）

def test_decide_token_matrix():
    assert decide_token(FP2, 1, "T1", "S1")[0] == RC_PASS
    assert decide_token(FP2, 1, "T2", "S1")[0] == RC_REJECT, "注入 5：gate 后暂存改写 ⇒ 树锚失效"
    assert decide_token(FP2, 1, "T1", "S2")[0] == RC_REJECT, "spec 在 gate 后被改写 ⇒ 失效"
    assert decide_token(FP2, 2, "T1", "S1")[0] == RC_REJECT, "≥2 笔仍拒推（W1531 原规则）"
    assert decide_token({"head": "abc"}, 1, "T1", "S1")[0] == RC_PASS, "legacy 指纹退化笔数规则"
    assert decide_token(None, 1, "T1", "S1")[0] == RC_MISSING, "缺令牌渐进不拦"
    assert decide_token(FP2, 0, "T1", "")[0] == RC_PASS, "spec 现值缺失不判（容错）"
    from check_gate_fingerprint import decide_token_anchor  # noqa: E402  # E3 形态
    assert decide_token_anchor is decide_token, "语义正名别名必须同源（批内 API 不变）"


def test_decide_legacy_matrix_unchanged():
    assert decide(None, 0)[0] == RC_MISSING
    assert decide("abc", 1)[0] == RC_PASS
    assert decide("abc", 2)[0] == RC_REJECT


def test_injection5_staged_rewrite_invalidates_token(tmp_path):
    """真 git 仓：gate 时点暂存锚=T1 → 暂存改写并提交 → HEAD 树锚≠T1 ⇒ 拒推。"""
    repo = tmp_path / "repo"
    repo.mkdir()

    def g(*args):
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        assert r.returncode == 0, (r.stderr or r.stdout)[-300:]
        return r.stdout

    g("init", "-q")
    g("config", "user.email", "t@example.com")
    g("config", "user.name", "t")
    (repo / "a.txt").write_text("gate-covered\n", encoding="utf-8")
    g("add", "a.txt")
    anchor_at_gate = anchor_from_stage(g("ls-files", "--stage"))
    g("commit", "-q", "-m", "gate")
    head_before = g("rev-parse", "HEAD").strip()
    (repo / "a.txt").write_text("rewritten-after-gate\n", encoding="utf-8")
    g("add", "a.txt")
    g("commit", "-q", "-m", "rewrite")
    head_anchor = anchor_from_ls_tree(g("ls-tree", "-r", "HEAD"))
    assert head_anchor != anchor_at_gate, "暂存改写 ⇒ 内容锚必变"
    fp = {"head": head_before, "content_anchor": anchor_at_gate, "spec_hash": "", "run": RUN_OK}
    assert decide_token(fp, 1, head_anchor, "")[0] == RC_REJECT, "注入 5：暂存改写必须使令牌失效"
    fp_ok = {"head": head_before, "content_anchor": head_anchor, "spec_hash": "", "run": RUN_OK}
    assert decide_token(fp_ok, 1, head_anchor, "")[0] == RC_PASS


# ---------------------------------------------------------------- 注入 9（rc 为判据）

def test_injection9_rc_not_stdout():
    """节点判据=结构化退出码；stdout 打 PASS 但 rc=1 不得判绿。

    危害面：`cmd | tail` 管道形态会吞前置退出码（bash 无 pipefail 时 rc=tail 的 0）
    ⇒ 编排器判据只取 subprocess list 形态（无 shell）的 rc，不读 stdout 文案。
    """
    nodes = {"n": dag.Node("n")}

    def runner(_ctx):
        rc, out = bc.run([sys.executable, "-c", "print('PASS'); import sys; sys.exit(1)"])
        assert "PASS" in out, "危害面在场：stdout 文案是 PASS"
        return rc == 0          # 判据只认 rc

    out = dag.run_graph(nodes, {"n": runner})
    assert out["states"]["n"] == "fail" and out["failed"] == "n"

    def runner_ok(_ctx):
        rc, _out = bc.run([sys.executable, "-c", "import sys; sys.exit(0)"])
        return rc == 0

    out2 = dag.run_graph(nodes, {"n": runner_ok})
    assert out2["states"]["n"] == "pass"


# ---------------------------------------------------------------- 令牌落盘（schema 2 锚字段·W1595 起嵌收据升 schema 3）

def test_write_fingerprint_schema2(tmp_path, monkeypatch):
    monkeypatch.setattr(ppg, "GATE_FINGERPRINT", str(tmp_path / "fp.json"))
    stage = ("100644 blobaaaa 0\ta.txt\n"
             "100644 blobbbbb 0\tscripts/output/_prepush_gate_fingerprint.json\n")

    def fake_run(args):
        if "ls-files" in args and "--stage" in args:
            return (0, stage)
        return (0, "head123abc\n")

    monkeypatch.setattr(ppg, "run", fake_run)
    assert ppg.write_fingerprint(RUN_OK) is True
    data = json.loads((tmp_path / "fp.json").read_text(encoding="utf-8"))
    assert data["head"] == "head123abc"
    assert data["steps"] == "all-green"
    assert data["schema"] == 3 and data["run"] == RUN_OK, "W1595：令牌嵌全量收据"
    import hashlib
    want = hashlib.sha256(b"100644 blobaaaa a.txt").hexdigest()
    assert data["content_anchor"] == want, "锚=排除令牌件后的 index 三元组规范化 sha256"
    assert data["spec_rel"].endswith("_spec.json")
    assert len(data["spec_hash"]) == 64, "顶段批号 spec 存在 ⇒ spec_hash 必锚"


# ---------------------------------------------------------------- 统一注册表 / 退役线

def test_registry_families_and_slot_contract():
    sl = gr.slots()
    fams = {}
    for s in sl:
        fams[s["family"]] = fams.get(s["family"], 0) + 1
    assert fams["verify"] == len(gr.verify_sections()) and fams["verify"] >= 50
    assert fams["invariants"] == len(gr.invariant_ids()) == 24
    assert fams["mutation"] == 34
    assert fams["dag"] == len(gr.dag_nodes()) == 25   # W1596：23 + 链尾 finalize/seal
    ids = [s["id"] for s in sl]
    assert len(ids) == len(set(ids)), "四族聚合槽位 id 全局唯一"
    for s in sl:
        assert set(s) == {"id", "family", "track", "guards_failure_class",
                          "last_incident_batch", "retire_after"}, "§8 字段契约"


def test_track_check_nodes_single_source():
    nodes = set(gr.dag_nodes())
    for _track, ids in TRACK_CHECK_NODES.items():
        assert set(ids) <= nodes, "双轨触发清单必须是 DAG 节点子集"
    assert dag.required_checks({"old"}) == list(TRACK_CHECK_NODES["old"])
    assert dag.required_checks({"new"}) == list(TRACK_CHECK_NODES["new"])
    both = set(dag.required_checks({"old", "new"}))
    assert both == set(TRACK_CHECK_NODES["old"]) | set(TRACK_CHECK_NODES["new"])


def test_retire_candidates_math():
    cands = {(c["family"], c["id"]) for c in gr.retire_candidates(max_batch=1593)}
    assert ("verify", "提交范围") in cands, "W1448 → 145 批未复发"
    # W1595 订正：readerRSS 族 W1594 fix 笔二犯（手工令牌绕过全量）⇒ last_incident=1594 ⇒ 不再是候选
    assert ("verify", "readerRSS新鲜度") not in cands, "W1594 二犯 ⇒ 退役候选必须被拉回"
    assert ("dag", "gate") not in cands, "W1593 → 0 批（不到阈值）"
    assert gr.retire_candidates(max_batch=1450) == [], "无病历到期 ⇒ 空候选"
    again = {(c["family"], c["id"]) for c in gr.retire_candidates(max_batch=1624)}
    assert ("verify", "readerRSS新鲜度") in again, "自 W1594 起 30 批未复发才回候选"


def test_gate_registry_self_test_execution():
    r = subprocess.run([sys.executable, str(SCRIPTS / "gate_registry.py"), "--self-test"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, (r.stdout + r.stderr)[-400:]
