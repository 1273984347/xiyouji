"""W1583 事件层 v0 正反例测试（INV-24 五硬检查 + event_replay 语义）.

判据：正例=真实仓数据五检查全过/重放无冲突/试演 27 回删事件 31 回爆；
反例=五检查各自在最小变异下正确判红（E1 锚点/E2 外键/E3 链/E4 难簿/E5 合卷）。
"""
import copy
import json
import pathlib
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
TOOLS = REPO / "modernization" / "tools"
EVENTS_DIR = REPO / "modernization" / "content" / "events"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import check_invariants as ci  # noqa: E402
import event_replay as er  # noqa: E402


@pytest.fixture(scope="module")
def real():
    return (er.load_events(EVENTS_DIR),
            er.load_json(EVENTS_DIR, "schema-v0.json"))


@pytest.fixture(scope="module")
def ctx():
    return ci.Ctx(str(REPO))


FAKE_HEX = "a" * 64


def _fake_anchor_maps(events):
    """真实事件用到的锚点 → 假哈希（正反例测试免全量 3220 段哈希）。"""
    keys = set()
    for ev in events:
        keys.add(ev["anchor_start"])
        keys.add(ev["anchor_end"])
    return {k: FAKE_HEX for k in keys}


# ------------------------------------------------------- 重放器正例 ----
def test_replay_clean(real):
    events, schema = real
    st, applied = er.replay(er.mainline_events(er.active_events(events)),
                            schema)
    # W1586：事件账随批增长 → 与 manifest.json 单源对账（W830 教训·禁字面钉数）
    manifest_count = json.loads(
        (EVENTS_DIR / "manifest.json").read_text(encoding="utf-8"))["event_count"]
    assert len(applied) == manifest_count
    assert st["holders"]["jinlan-jiasha"] == "tangseng"
    assert st["holders"]["bajiaoshan"] == "sunwukong"
    assert st["trials"]["max_no"] == 4


def test_rehearse_omit_ch27_conflicts_at_ch31(real):
    events, schema = real
    closing = er.load_json(EVENTS_DIR, "closing_manifest.json")
    r = er.rehearse(events, schema, "ev-027-wukong-lidui-04efd2", closing)
    assert r["verdict"] == "conflict"
    assert r["first_conflict"]["event_id"] == "ev-031-wukong-guidui-00beed"
    assert r["first_conflict"]["chapter"] == 31
    assert "离队" in r["first_conflict"]["reason"]
    assert r["disclaimer"].startswith("已编码规则内")


def test_holder_query_ch30_kasha(real):
    events, schema = real
    r = er.holder_at(er.mainline_events(er.active_events(events)),
                     schema, "jinlan-jiasha", 30)
    assert r["holder"] == "tangseng"
    assert r["covered"] is True


def test_departures_query(real):
    events, schema = real
    r = er.departures(er.mainline_events(er.active_events(events)),
                      schema, "sunwukong")
    assert r["departures"] == 1
    assert r["rounds"][0]["from_chapter"] == 27
    assert r["rounds"][0]["to_chapter"] == 31


def test_open_threads_balanced_after_t28(real):
    # W1586 后 thread 通道已覆盖：30 条试点全配平（未了结=空）
    events, _ = real
    r = er.open_threads(events)
    assert r["covered"] is True
    assert r["open"] == []


def test_supersede_filters_replay(real):
    events, schema = real
    mut = copy.deepcopy(events)
    fix = next(e for e in mut if e["event_id"] == "ev-061-bajiaoshan-dihui-632f10")
    fix["status"] = "superseded"
    fix["supersedes"] = "ev-060-bajiaoshan-pian-c71125"
    ae = er.mainline_events(er.active_events(mut))
    assert "ev-060-bajiaoshan-pian-c71125" not in {e["event_id"] for e in ae}


# ------------------------------------------------------- 重放器反例 ----
def test_status_precondition_conflict(real):
    events, schema = real
    mut = copy.deepcopy(events)
    ev = next(e for e in mut if e["event_id"] == "ev-027-wukong-lidui-04efd2")
    ev["from_status"] = "离队"  # 声明前态与重放推导（初始 在队）不符
    with pytest.raises(er.Conflict) as exc:
        er.replay(er.mainline_events(er.active_events(mut)), schema)
    assert ev["event_id"] in str(exc.value)


def test_custody_chain_conflict(real):
    events, schema = real
    mut = copy.deepcopy(events)
    ev = next(e for e in mut if e["event_id"] == "ev-017-jiasha-guihuan-a7b78d")
    ev["from_entity"] = "tangseng"  # 归还声明 from 与推导持有者（黑熊）不符
    with pytest.raises(er.Conflict):
        er.replay(er.mainline_events(er.active_events(mut)), schema)


# ------------------------------------------------------- INV-24 正例 ----
INV = {"id": "INV-24-events-layer", "statement": "事件层五硬检查（测试桩）",
       "severity": "error"}


def test_inv24_passes_on_repo(ctx):
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "pass", res.get("failures")
    manifest_count = json.loads(
        (EVENTS_DIR / "manifest.json").read_text(encoding="utf-8"))["event_count"]
    assert res["examined"] == manifest_count


# ------------------------------------------------------- INV-24 反例 ----
@pytest.fixture()
def checker_env(monkeypatch, tmp_path):
    """免全量哈希：锚点两表（实际/钉）与事件装载全部可控。"""
    pinned_file = tmp_path / "anchor-hashes.json"
    pinned_file.write_text("{}", encoding="utf-8")

    def install(mutated_events, mutated_manifest=None, mutated_closing=None,
                anchor_actual=None, anchor_pinned=None):
        anchors = _fake_anchor_maps(er.load_events(EVENTS_DIR))  # 正本锚点面
        actual = anchor_actual if anchor_actual is not None else dict(anchors)
        pinned = anchor_pinned if anchor_pinned is not None else dict(anchors)
        orig_load_json = er.load_json
        monkeypatch.setattr(ci, "source_paragraph_hashes",
                            lambda c: (actual, []))
        monkeypatch.setattr(ci, "find_file",
                            lambda stats, root, name: pinned_file)
        monkeypatch.setattr(
            ci.Ctx, "load_json",
            lambda self, p: {"hashes": pinned}
            if str(p).endswith("anchor-hashes.json")
            else json.loads(pathlib.Path(p).read_text(encoding="utf-8")))
        monkeypatch.setattr(er, "load_events", lambda d: mutated_events)
        monkeypatch.setattr(
            er, "load_json",
            lambda d, name: (mutated_manifest
                             if name == "manifest.json" and mutated_manifest
                             else mutated_closing
                             if name == "closing_manifest.json"
                             and mutated_closing
                             else orig_load_json(d, name)))
    return install


def test_inv24_e1_red_on_missing_anchor(ctx, checker_env):
    events = copy.deepcopy(er.load_events(EVENTS_DIR))
    events[0]["anchor_end"] = "source-003#p999"  # 序仍合法但锚点原文不存在
    checker_env(events)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("E1" in f and "p999" in f for f in res["failures"])


def test_inv24_e1_red_on_drift(ctx, checker_env):
    events = copy.deepcopy(er.load_events(EVENTS_DIR))
    actual = _fake_anchor_maps(events)
    pinned = _fake_anchor_maps(events)
    pinned[events[0]["anchor_start"]] = "b" * 64  # 钉表与实际哈希不一致=漂移
    checker_env(events, anchor_actual=actual, anchor_pinned=pinned)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("漂移" in f for f in res["failures"])


def test_inv24_e2_red_on_unknown_entity(ctx, checker_env):
    events = copy.deepcopy(er.load_events(EVENTS_DIR))
    events[0]["from_entity"] = "no-such-entity"
    checker_env(events)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("E2 entity_id 不可解析: no-such-entity" in f
               for f in res["failures"])


def test_inv24_e3_red_on_chain_break(ctx, checker_env):
    events = copy.deepcopy(er.load_events(EVENTS_DIR))
    ev = next(e for e in events if e["event_id"] == "ev-052-jingubang-quhui-1a7989")
    ev["from_entity"] = "tangseng"  # 与上一笔 to（独角兕）断裂
    checker_env(events)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("E3" in f for f in res["failures"])


def test_inv24_e4_red_on_dup_trial_name(ctx, checker_env):
    events = copy.deepcopy(er.load_events(EVENTS_DIR))
    n1 = next(e for e in events if e["event_id"] == "ev-099-trial-n1-ca209b")
    n2 = next(e for e in events if e["event_id"] == "ev-099-trial-n2-b4d3cb")
    n2["trial"]["name"] = n1["trial"]["name"]
    checker_env(events)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("E4 trial 重名" in f for f in res["failures"])


def test_inv24_e5_red_on_closing_drift(ctx, checker_env):
    manifest = er.load_json(EVENTS_DIR, "manifest.json")
    closing = copy.deepcopy(er.load_json(EVENTS_DIR, "closing_manifest.json"))
    closing["artifacts"][0]["expected_holder"] = "niumowang"
    checker_env(er.load_events(EVENTS_DIR), manifest, closing)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("E5" in f and "合卷不符" in f for f in res["failures"])


def test_inv24_red_on_manifest_count_drift(ctx, checker_env):
    manifest = copy.deepcopy(er.load_json(EVENTS_DIR, "manifest.json"))
    manifest["event_count"] = 999
    checker_env(er.load_events(EVENTS_DIR), manifest)
    res = ci.check_events_layer(ctx, INV)
    assert res["status"] == "fail"
    assert any("manifest event_count" in f for f in res["failures"])
