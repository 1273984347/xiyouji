"""W1596：链尾 seal 节点——令牌锚定最终暂存树 + 事件日志出锚（作者 2027-01-01 拍板 (a)）.

病根（W1595 实跑确认）：DAG 的 gate 在 closestatus/sync2 之前，后者翻写 CHANGELOG/HANDOVER/台账/rss
并记账 result.json/事件日志 ⇒ 链内令牌的锚恒不等于提交树 ⇒ feat 笔必被 decide_token 拒 ⇒ 每批被迫
二次全量跑（≈5 分钟）或手工刷令牌（W1590–W1595 的 habit）。
修法：① 全量 gate 仍在翻面之前（守「门禁未全绿不得翻面」）；② gate 刚绿时拍 gate.index 快照；
③ 链尾 finalize（记账·spec 定稿）→ seal（差集 ⊆ 白名单 + docs 档复核 → 在最终暂存树铸令牌）；
④ 内容锚排除自记录面（令牌件/事件日志/result.json/步产物）；⑤ 校验方放行「尾笔纯事件追加」的
committed 事件 chore 笔（内容锚不变）。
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
import pre_push_gate as ppg  # noqa: E402
from check_gate_fingerprint import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    EVENTS_REL,
    RC_PASS,
    RC_REJECT,
    anchor_excluded,
    anchor_from_ls_tree,
    anchor_from_stage,
    decide_token,
)
from closeout_dag import (  # noqa: E402  # E3 覆盖判据：from-import 形态
    SEAL_DELTA_ALLOW,
    finalize_node,
    index_delta_outside,
    seal_delta_allow,
    seal_node,
    stage_seal_outputs,
    verify_write_paths,
)
from gate_registry import TRACK_CHECK_NODES  # noqa: E402  # E3 覆盖判据：from-import 形态

RUN_OK = {"partial": False, "partial_cause": "", "steps": {s: "PASS" for s in ppg.STEP_ORDER}}
LEDGER, HANDOVER, CHANGELOG, RSS = SEAL_DELTA_ALLOW


# ---------------------------------------------------------------- ④ 内容锚排除面

def test_anchor_excluded_matrix():
    for rel in ("scripts/output/_prepush_gate_fingerprint.json", EVENTS_REL,
                "scripts/output/_results/W1596/gate.json", "scripts/output/_results/W1595/seal.json",
                "scripts/output/_results/W1596/gate.index",
                "scripts/output/_w1596_step_artifacts.json"):
        assert anchor_excluded(rel), rel
    for rel in ("CHANGELOG.md", "HANDOVER.md", LEDGER, "site/rss.xml",
                "scripts/output/_w1596_spec.json", "scripts/output/stats.json",
                "scripts/output/_results.json"):          # 前缀须带斜杠：_results.json 不是目录
        assert not anchor_excluded(rel), rel
    assert anchor_excluded("scripts\\output\\_batch_events.jsonl"), "反斜杠归一"


def test_anchor_functions_ignore_self_record_family():
    stage = "100644 blobA 0\tCHANGELOG.md\n100644 blobB 0\tsite/rss.xml\n"
    base = anchor_from_stage(stage)
    same = anchor_from_stage(stage + "100644 blobE 0\t" + EVENTS_REL + "\n"
                             + "100644 blobR 0\tscripts/output/_results/W1596/gate.json\n"
                             + "100644 blobT 0\tscripts/output/_prepush_gate_fingerprint.json\n"
                             + "100644 blobS 0\tscripts/output/_w1596_step_artifacts.json\n")
    assert same == base, "自记录面进不进暂存态都不改内容锚"
    changed = anchor_from_stage(stage.replace("blobA", "blobZ"))
    assert changed != base, "内容件 blob 变 ⇒ 锚必变"
    tree = "100644 blob A\tCHANGELOG.md\n100644 blob E\t" + EVENTS_REL + "\n"
    assert anchor_from_ls_tree(tree) == anchor_from_ls_tree("100644 blob A\tCHANGELOG.md\n")


# ---------------------------------------------------------------- ⑤ 尾笔纯事件追加放行

def test_decide_token_trailing_events_only():
    fp = {"content_anchor": "T1", "spec_hash": "S1", "spec_rel": "s.json", "run": RUN_OK}
    assert decide_token(fp, 2, "T1", "S1", [EVENTS_REL], True)[0] == RC_PASS, "committed 事件 chore 笔放行"
    assert decide_token(fp, 2, "T1", "S1", [EVENTS_REL, "CHANGELOG.md"], True)[0] == RC_REJECT, "尾笔触及内容件拒"
    assert decide_token(fp, 2, "T1", "S1", [EVENTS_REL], False)[0] == RC_REJECT, "非纯追加拒"
    assert decide_token(fp, 2, "T1", "S1", [], True)[0] == RC_REJECT, "无尾笔清单不适用放行"
    assert decide_token(fp, 2, "T1", "S1")[0] == RC_REJECT, "缺省参数=旧规则（双笔拒）"
    assert decide_token(fp, 3, "T1", "S1", [EVENTS_REL], True)[0] == RC_REJECT, "≥3 笔仍拒"
    assert decide_token(fp, 2, "T2", "S1", [EVENTS_REL], True)[0] == RC_REJECT, "放行不免除内容锚比对"
    assert decide_token(fp, 2, "T1", "S2", [EVENTS_REL], True)[0] == RC_REJECT, "放行不免除 spec 锚比对"
    bad = dict(fp, run=dict(RUN_OK, partial=True))
    assert decide_token(bad, 2, "T1", "S1", [EVENTS_REL], True)[0] == RC_REJECT, "放行不免除收据校验"


# ---------------------------------------------------------------- ③ seal 差集纯函数

def _ls(entries):
    return "".join("100644 %s 0\t%s\n" % (blob, p) for p, blob in entries)


def test_index_delta_outside_whitelist_and_self_records():
    base = _ls([(LEDGER, "l1"), ("HANDOVER.md", "h1"), (CHANGELOG, "c1"), ("site/rss.xml", "r1"),
                ("docs/x.md", "x1"), (EVENTS_REL, "e1"), ("scripts/output/_w1596_spec.json", "s1")])
    now = _ls([(LEDGER, "l2"), ("HANDOVER.md", "h2"), (CHANGELOG, "c2"), ("site/rss.xml", "r2"),
               ("docs/x.md", "x1"), (EVENTS_REL, "e9"),
               ("scripts/output/_w1596_spec.json", "s2"),
               ("scripts/output/_results/W1596/seal.json", "n1"),            # 新增自记录面
               ("scripts/output/_w1596_step_artifacts.json", "n2"),
               ("scripts/output/_prepush_gate_fingerprint.json", "n3")])
    assert index_delta_outside(base, now, spec_rel="scripts/output/_w1596_spec.json") == [], \
        "翻面四件 + 本批 spec + 自记录面 = 合法差集"
    bad = now.replace("100644 x1 0\tdocs/x.md", "100644 x9 0\tdocs/x.md")
    assert index_delta_outside(base, bad, spec_rel="scripts/output/_w1596_spec.json") == ["docs/x.md"], "内容件漂移"
    added = now + "100644 n9 0\tsite/data/new.json\n"
    assert index_delta_outside(base, added, spec_rel="scripts/output/_w1596_spec.json") == ["site/data/new.json"]
    removed = "".join(ln for ln in now.splitlines(True) if "docs/x.md" not in ln)
    assert index_delta_outside(base, removed, spec_rel="scripts/output/_w1596_spec.json") == ["docs/x.md"], "删除也算差集"
    assert index_delta_outside(base, now) == ["scripts/output/_w1596_spec.json"], "不传 spec_rel ⇒ spec 变化算差集"


def test_seal_delta_allow_covers_verify_writes():
    """W1597/E-343：白名单须从 verify_delivery 的 writes 声明派生。

    closestatus 翻转后跑 `verify --scope docs`，第 49 槽「朱砂实底」在页面 sha 变化时
    重写增量缓存 _vermilion_solid_cache.json ⇒ gate 快照后的差集含该文件；W1596 白名单
    只列 4 个翻面件，seal 误拒。判据修＝单源派生，禁止手抄路径或恢复文件绕过。
    """
    from verify_delivery import _STRICT_GATES
    declared = {p for g in _STRICT_GATES for p in (g.writes or ())}
    assert declared, "verify 必须声明写盘面"
    assert declared <= set(verify_write_paths()), "派生面须覆盖全部声明路径"
    assert declared <= seal_delta_allow(), "seal 允许面须覆盖 verify 写盘面"
    base = _ls([("docs/x.md", "x1")])
    now = base + "".join("100644 a1 0\t%s\n" % p for p in sorted(declared))
    assert index_delta_outside(base, now) == [], "verify 合法写盘面变化不误红 seal"
    bad = now + "100644 a9 0\tdocs/unexpected.md\n"
    assert index_delta_outside(base, bad) == ["docs/unexpected.md"], "白名单外真内容仍 fail-closed"


# ---------------------------------------------------------------- ③ seal 节点（桩）

class _A:
    dry_run = False
    skip_gate = False
    spec = ""
    _chain_artifacts = None


def _seal_env(tmp_path, monkeypatch, *, base_entries, now_entries, gate_verdict="pass"):
    root = tmp_path / "root"
    (root / "scripts" / "output" / "_results" / "W9999").mkdir(parents=True, exist_ok=True)
    (root / "scripts" / "output" / "_results" / "W9999" / "gate.index").write_text(_ls(base_entries), encoding="utf-8")
    (root / "scripts" / "output" / "_results" / "W9999" / "gate.json").write_text(
        json.dumps({"step": "gate", "batch": "W9999", "verdict": gate_verdict}), encoding="utf-8")
    monkeypatch.setattr(dag, "ROOT", str(root))
    monkeypatch.setattr(dag, "_git_out", lambda *a: (0, _ls(now_entries), ""))
    calls = []
    monkeypatch.setattr(ppg, "write_fingerprint", lambda receipt=None: calls.append(receipt) or True)
    ok_cmd = [sys.executable, "-c", "import sys; sys.exit(0)"]
    return root, calls, ok_cmd


_FLIP = [(LEDGER, "l1"), ("HANDOVER.md", "h1"), (CHANGELOG, "c1"), ("site/rss.xml", "r1"), ("docs/x.md", "x1")]


def test_seal_mints_on_final_tree_with_post_gate_receipt(tmp_path, monkeypatch):
    now = [(LEDGER, "l2"), ("HANDOVER.md", "h2"), (CHANGELOG, "c2"), ("site/rss.xml", "r2"), ("docs/x.md", "x1"),
           (EVENTS_REL, "e9"), ("scripts/output/_results/W9999/seal.json", "n1")]
    _root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=now)
    assert seal_node(_A(), "W9999", None, verify_cmd=ok, receipt=RUN_OK) is True
    assert len(calls) == 1
    rec = calls[0]
    assert rec["steps"] == RUN_OK["steps"] and rec["partial_cause"] == ""
    assert set(rec["post_gate"]["delta"]) == {LEDGER, HANDOVER, CHANGELOG, "site/rss.xml", EVENTS_REL,
                                              "scripts/output/_results/W9999/seal.json"}
    assert rec["post_gate"]["docs_verify"] == "PASS"


def test_seal_refuses_when_content_drifted_after_gate(tmp_path, monkeypatch):
    now = [(LEDGER, "l2"), ("HANDOVER.md", "h1"), (CHANGELOG, "c1"), ("site/rss.xml", "r1"), ("docs/x.md", "x9")]
    _root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=now)
    assert seal_node(_A(), "W9999", None, verify_cmd=ok, receipt=RUN_OK) is False
    assert calls == [], "白名单外变更 ⇒ 不铸令牌"


def test_seal_refuses_when_docs_verify_red(tmp_path, monkeypatch):
    now = [(LEDGER, "l2"), ("HANDOVER.md", "h1"), (CHANGELOG, "c1"), ("site/rss.xml", "r1"), ("docs/x.md", "x1")]
    _root, calls, _ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=now)
    red = [sys.executable, "-c", "import sys; sys.exit(1)"]
    assert seal_node(_A(), "W9999", None, verify_cmd=red, receipt=RUN_OK) is False and calls == []


def test_seal_refuses_bad_receipt_or_gate_result(tmp_path, monkeypatch):
    now = list(_FLIP)
    _root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=now, gate_verdict="fail")
    assert seal_node(_A(), "W9999", None, verify_cmd=ok, receipt=RUN_OK) is False, "gate 节点 result 非 pass"
    _root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=now)
    assert seal_node(_A(), "W9999", None, verify_cmd=ok, receipt=None) is False, "注入 None=无效收据"
    assert calls == []


def test_seal_refuses_receipt_from_other_batch_token(tmp_path, monkeypatch):
    """receipt 缺省读仓内令牌：spec_rel 不指向本批 ⇒ 拒（防 --resume/陈旧令牌借用收据）。"""
    root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=list(_FLIP))
    (root / "scripts" / "output" / "_prepush_gate_fingerprint.json").write_text(json.dumps(
        {"spec_rel": "scripts/output/_w1595_spec.json", "run": RUN_OK}), encoding="utf-8")
    a = _A()
    a.spec = str(root / "scripts" / "output" / "_w9999_spec.json")
    assert seal_node(a, "W9999", None, verify_cmd=ok) is False and calls == []
    (root / "scripts" / "output" / "_prepush_gate_fingerprint.json").write_text(json.dumps(
        {"spec_rel": "scripts\\output\\_w9999_spec.json", "run": RUN_OK}), encoding="utf-8")
    assert seal_node(a, "W9999", None, verify_cmd=ok) is True and len(calls) == 1, "本批令牌（反斜杠归一）放行"


def test_seal_skip_gate_mints_nothing(tmp_path, monkeypatch):
    _root, calls, ok = _seal_env(tmp_path, monkeypatch, base_entries=_FLIP, now_entries=list(_FLIP))
    a = _A()
    a.skip_gate = True
    assert seal_node(a, "W9999", None, verify_cmd=ok, receipt=RUN_OK) is True and calls == []


def test_seal_without_snapshot_fails_closed(tmp_path, monkeypatch):
    root = tmp_path / "root"
    (root / "scripts" / "output" / "_results" / "W9999").mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(dag, "ROOT", str(root))
    calls = []
    monkeypatch.setattr(ppg, "write_fingerprint", lambda receipt=None: calls.append(receipt) or True)
    assert seal_node(_A(), "W9999", None, verify_cmd=[sys.executable, "-c", "pass"], receipt=RUN_OK) is False
    assert calls == []


# ---------------------------------------------------------------- ③ finalize 节点 + 补暂存 + 结构

def test_finalize_preregisters_seal_outputs_and_freezes_spec(tmp_path, monkeypatch):
    spec_path = tmp_path / "_w9999_spec.json"
    spec_path.write_text(json.dumps({"batch": "W9999", "file_index_rows": ["| CHANGELOG.md | W9999 | 本批改动 |"]}),
                         encoding="utf-8")
    a = _A()
    a.spec = str(spec_path)
    a._chain_artifacts = {"scripts/output/_results/W9999/gate.json"}
    seen = {}
    monkeypatch.setattr(dag, "record_closeout_done", lambda *x, **k: seen.setdefault("done", True))
    import chain_sync
    monkeypatch.setattr(chain_sync, "main", lambda argv: seen.setdefault("argv", argv) and 0)
    assert finalize_node(a, "W9999", None, {"failed": None, "ok": True}, {"old"}) is True
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    rows = [r.split("|")[1].strip() for r in spec["file_index_rows"]]
    assert "scripts/output/_results/W9999/seal.json" in rows and "scripts/output/_results/W9999/gate.index" in rows
    assert "scripts/output/_results/W9999/finalize.json" in rows, "finalize 自己的 result.json 须预登记"
    assert set(spec["chain_artifacts"]) >= {"scripts/output/_results/W9999/gate.json",
                                            "scripts/output/_results/W9999/gate.index",
                                            EVENTS_REL, "scripts/output/_w9999_step_artifacts.json"}
    assert seen["argv"][-1] == "--apply" and seen.get("done")
    assert finalize_node(a, "W9999", None, {"failed": None, "ok": True}, {"old"}) is True, "幂等"
    for key in ("seal.json", "finalize.json", "gate.index"):
        assert len([r for r in spec["file_index_rows"] if key in r]) == 1, key   # 不重复登记


def test_finalize_fails_closed_when_chain_sync_red(tmp_path, monkeypatch):
    spec_path = tmp_path / "_w9999_spec.json"
    spec_path.write_text(json.dumps({"batch": "W9999", "file_index_rows": []}), encoding="utf-8")
    a = _A()
    a.spec = str(spec_path)
    import chain_sync
    monkeypatch.setattr(chain_sync, "main", lambda argv: 1)
    monkeypatch.setattr(dag, "record_closeout_done", lambda *x, **k: True)
    assert finalize_node(a, "W9999", None, {"failed": None, "ok": True}, {"old"}) is False


def test_stage_seal_outputs_adds_only_existing(tmp_path, monkeypatch):
    root = tmp_path / "root"
    (root / "scripts" / "output" / "_results" / "W9999").mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    for rel in ("scripts/output/_results/W9999/seal.json", "scripts/output/_results/W9999/gate.index",
                "scripts/output/_results/W9999/finalize.json",
                "scripts/output/_prepush_gate_fingerprint.json"):
        p = root / rel
        p.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(dag, "ROOT", str(root))
    assert stage_seal_outputs("W9999") is True
    staged = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only"], capture_output=True,
                            text=True).stdout.split()
    assert set(staged) == {"scripts/output/_results/W9999/seal.json", "scripts/output/_results/W9999/gate.index",
                           "scripts/output/_results/W9999/finalize.json",
                           "scripts/output/_prepush_gate_fingerprint.json"}, \
        "本批结果目录全部入 add（含 finalize.json——它在 finalize 自己的 chain_sync 之后才落盘）；不存在的步产物不进 add"


def test_node_result_rel_matches_batch_result_path():
    """单源锁：链尾预登记/补暂存用的 result 路径必须与 batch_result.write_result 的落盘路径同口径。"""
    import batch_result
    base = str(batch_result._dir("", "W9999")).replace("\\", "/")      # batch_result 的目录口径（空根=相对）
    for node in ("finalize", "seal"):
        assert base + "/" + node + ".json" == dag.node_result_rel("W9999", node)


def test_closestatus_precheck_idempotent_after_flip():
    """五跑实证：四跑已翻面（末态 closeout_done·在途=无）后因改代码重跑链，closestatus 前置闸以
    「本批不在途」拒翻 ⇒ 翻面后的重跑不可续。现：已翻面（末态 ∈ DONE_STATES·在途=无·三方一致）幂等放行。"""
    import derive_views as dv
    led = ("| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |\n|---|---|---|---|---|---|---|\n"
           "| W1604 | 批 | h | c | **已收官** | s | t |\n")
    hov_none = "> **当前在途 = 无**（测试）\n"
    done = [{"batch": "W1604", "to_state": s}
            for s in ("claimed", "in_flight", "gates_green", "closeout_done")]
    assert dv.closestatus_precheck(led, hov_none, done, 1604, epoch=1585) == []
    assert dv.already_closed(done, 1604, [], []) is True
    assert dv.already_closed(done[:3], 1604, [], []) is False      # 末态仍在途 ⇒ 不算已翻面
    assert dv.already_closed(done, 1604, [], ["x"]) is False       # 三方有违例 ⇒ 不放行
    assert dv.already_closed(done, 1604, [1601], []) is False      # 他批在途 ⇒ 不放行
    fails = dv.closestatus_precheck(led.replace("W1604", "W1600"), hov_none, [], 1604, epoch=1585)
    assert any("在途未清" in f for f in fails), "本批无事件不在途 仍须拒翻"
    assert dv._self_test() == 0


def test_dag_tail_structure_and_registry():
    nodes = dag.build_nodes()
    assert dag.validate_graph(nodes) == []
    assert dag.topo_order(nodes)[-3:] == ["closestatus", "finalize", "seal"]
    assert nodes["seal"].deps == ("finalize",) and nodes["finalize"].deps == ("closestatus",)
    assert not nodes["seal"].heavy and not nodes["finalize"].heavy
    assert "seal" in TRACK_CHECK_NODES["old"]
    assert dag._self_test() == 0


def test_linear_tail_order(tmp_path, monkeypatch):
    order = []
    monkeypatch.setattr(dag, "finalize_node", lambda *a, **k: order.append("finalize") or True)
    monkeypatch.setattr(dag, "seal_node", lambda *a, **k: order.append("seal") or True)
    monkeypatch.setattr(dag, "stage_seal_outputs", lambda *a, **k: order.append("stage") or True)
    assert dag.linear_tail(_A(), "W9999") == 0 and order == ["finalize", "seal", "stage"]
    monkeypatch.setattr(dag, "seal_node", lambda *a, **k: False)
    assert dag.linear_tail(_A(), "W9999") == 1


def test_linear_main_wires_tail():
    """线性 main 经 _chain_tail 与 DAG 同尾（快照 → sync2 → closestatus → finalize/seal）。"""
    text = pathlib.Path(bc.__file__).read_text(encoding="utf-8")
    tail_src = text[text.index("def _chain_tail("):text.index("# ===== W1308")]
    assert "_cd.snapshot_index(batch)" in tail_src and "_cd.linear_tail(a, batch)" in tail_src
    assert "if not _chain_tail(a, batch, names, step_arts, step_times):" in text
    # 快照只在有 spec 时拍；finalize/seal 同理（无 spec = 无锚可封印·既有「无 spec ⇒ 跳过」惯例）
    assert tail_src.index("_cd.snapshot_index(batch)") < tail_src.index("_step_sync(a, batch)") \
        < tail_src.index("_cd.linear_tail(a, batch)")


def test_chain_tail_without_spec_neither_snapshots_nor_seals(monkeypatch):
    """E-340（W1596 dogfood 实证）：裸 --batch 跑（单测哨批号）曾把快照写进真仓
    scripts/output/_results/W9999/gate.index ⇒ chain_sync 越界件。无 spec ⇒ 两件都不做。"""
    calls = []
    monkeypatch.setattr(dag, "snapshot_index", lambda batch: calls.append("snap") or "rel")
    monkeypatch.setattr(dag, "linear_tail", lambda a, b: calls.append("tail") or 0)
    monkeypatch.setattr(bc, "_step_sync", lambda a, b: True)
    monkeypatch.setattr(bc, "_finish_chain", lambda *a, **k: True)
    a = _A()
    a.spec, a._chain_artifacts = None, set()
    assert bc._chain_tail(a, "W9999", ["add"], {}, {}) is True
    assert calls == []


def test_chain_tail_with_spec_snapshots_then_seals(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(dag, "snapshot_index", lambda batch: calls.append("snap") or "rel")
    monkeypatch.setattr(dag, "linear_tail", lambda a, b: calls.append("tail") or 0)
    monkeypatch.setattr(bc, "_step_sync", lambda a, b: True)
    monkeypatch.setattr(bc, "_finish_chain", lambda *a, **k: True)
    spec = tmp_path / "_w9999_spec.json"
    spec.write_text("{}", encoding="utf-8")
    a = _A()
    a.spec, a._chain_artifacts = str(spec), set()
    assert bc._chain_tail(a, "W9999", ["add"], {}, {}) is True
    assert calls == ["snap", "tail"] and "rel" in a._chain_artifacts   # 快照入链内产物面
    monkeypatch.setattr(dag, "linear_tail", lambda a, b: 1)
    assert bc._chain_tail(a, "W9999", ["add"], {}, {}) is False        # 封印失败 ⇒ 链尾红
