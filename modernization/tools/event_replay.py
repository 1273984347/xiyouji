#!/usr/bin/env python3
"""event_replay.py — 事件层 v0 重放器/查询器/试演器（W1583 spike·stdlib only）.

事件表（events.jsonl，只追加）+ 状态重放（按 (chapter, seq_in_chapter) 执行 active
事件）+ 合卷清单比对（closing_manifest.json）+ 试演（omit 一条事件后重放后文，
报告首个冲突）。设计权威：docs/11-方案报告/审查与评审/rust-xiyouji-comparison.md
§6 作者评审裁决——custody 与 use 分离、state 前后态不手工填、events.jsonl+manifest、
占位实体禁 null、试演只对 source_direct 主线 active 事件。

快照（snapshots）为生成物不入库，仅 --out 显式落盘。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

EVENT_TYPES_STATEFUL = {"custody", "status_change", "trial"}
CUSTODY_CHAIN_MODES = {"transfer", "lose", "return"}   # 进持有链连续性校验
CUSTODY_USE = "use"                                     # 预留：from==to，只校验持有人


class Conflict(Exception):
    """重放前置条件失败（事件声明的前态与重放推导的前态不一致）。"""

    def __init__(self, event_id, chapter, seq, reason):
        super().__init__(
            f"{event_id}（第 {chapter} 回 seq={seq}）：{reason}")
        self.event_id = event_id
        self.chapter = chapter
        self.seq = seq
        self.reason = reason


# ---------------------------------------------------------------- layout ---
def find_content_dir(root):
    """repo 根 / modernization/ / normalized 包三种布局自动探测。"""
    root = pathlib.Path(root).resolve()
    for cand in (root / "modernization" / "content", root / "content", root):
        if (cand / "events" / "events.jsonl").exists():
            return cand
    raise SystemExit("找不到 content/events/events.jsonl（--root 指错了？）")


# ----------------------------------------------------------------- load ---
def load_events(events_dir):
    path = pathlib.Path(events_dir) / "events.jsonl"
    events = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise SystemExit(f"events.jsonl 第 {i} 行非合法 JSON: {e}") from e
    return events


def load_json(events_dir, name):
    path = pathlib.Path(events_dir) / name
    return json.loads(path.read_text(encoding="utf-8"))


def active_events(events):
    """status==active 且未被任何事件的 supersedes 指向。"""
    superseded = {e.get("supersedes") for e in events if e.get("supersedes")}
    return [e for e in events
            if e.get("status") == "active" and e["event_id"] not in superseded]


def mainline_events(events):
    """试演与默认重放的输入面：source_direct 主线（variant_scope 为空）。"""
    return [e for e in events
            if e.get("evidence_level") == "source_direct"
            and not e.get("variant_scope")]


def ordered(events):
    return sorted(events, key=lambda e: (e["chapter"], e["seq_in_chapter"]))


# ---------------------------------------------------------------- state ---
def initial_state(schema):
    state = {"holders": {}, "statuses": {}, "trials": {}}
    for entity, decl in (schema.get("initial_states") or {}).items():
        if isinstance(decl, dict):
            state["statuses"][entity] = {"status": decl.get("status"),
                                         "since": decl.get("effective_chapter")}
        else:  # 兼容简写
            state["statuses"][entity] = {"status": decl, "since": None}
    return state


def status_at(state, entity, chapter):
    s = state["statuses"].get(entity)
    if s and (s.get("since") is None or chapter >= s["since"]):
        return s["status"]
    return None


def _holder(state, artifact):
    return state["holders"].get(artifact)


def apply_event(state, ev, schema):
    """校验前置条件后执行一笔事件；失败抛 Conflict（状态不被污染）。"""
    etype = ev["type"]
    placeholders = set((schema.get("placeholder_entities") or {}).keys())
    if etype == "custody":
        art = ev["artifact"]
        mode = ev.get("mode")
        frm, to = ev.get("from_entity"), ev.get("to_entity")
        cur = _holder(state, art)
        if mode == CUSTODY_USE:
            # 预留语义：动用不改持有链，只校验当前持有人==动用者
            if cur is None or frm != cur:
                raise Conflict(ev["event_id"], ev["chapter"],
                               ev["seq_in_chapter"],
                               f"动用者 {frm} 不是当前持有人 {cur}")
            return
        if mode == "acquire":
            if cur is not None and cur not in placeholders:
                raise Conflict(ev["event_id"], ev["chapter"],
                               ev["seq_in_chapter"],
                               f"{art} 已登记在 {cur}，不得重复入册")
            state["holders"][art] = to
            return
        if cur is None:
            raise Conflict(ev["event_id"], ev["chapter"],
                           ev["seq_in_chapter"],
                           f"{art} 无在账持有者，{mode} 无从谈起（须先 acquire）")
        if frm != cur:
            raise Conflict(ev["event_id"], ev["chapter"],
                           ev["seq_in_chapter"],
                           f"{mode} 声明 from={frm}，重放推导当前持有人={cur}")
        state["holders"][art] = to
        return
    if etype == "status_change":
        ent = ev["entity"]
        cur_status = status_at(state, ent, ev["chapter"])
        if cur_status != ev["from_status"]:
            raise Conflict(
                ev["event_id"], ev["chapter"], ev["seq_in_chapter"],
                f"{ent} 声明前状态 {ev['from_status']}，"
                f"重放推导={cur_status}")
        state["statuses"][ent] = {"status": ev["to_status"],
                                  "since": ev["chapter"]}
        return
    if etype == "trial":
        t = ev["trial"]
        prev = state["trials"].get("max_no", 0)
        if t["no"] != prev + 1:
            raise Conflict(ev["event_id"], ev["chapter"],
                           ev["seq_in_chapter"],
                           f"难簿序号须连续：期待 {prev + 1}，来了 {t['no']}")
        state["trials"][t["no"]] = t["name"]
        state["trials"]["max_no"] = t["no"]
        return
    # 其余类型 v0 不进状态机（登记面只查锚点/外键）


def replay(events, schema, upto_chapter=None):
    """顺序执行 active 主线事件；返回 (终态, 已执行事件列表)。"""
    state = initial_state(schema)
    applied = []
    for ev in ordered(events):
        if upto_chapter is not None and ev["chapter"] > upto_chapter:
            continue
        apply_event(state, ev, schema)
        applied.append(ev)
    return state, applied


def chapter_end_snapshots(events, schema):
    """回末状态快照（内存生成物）。返回 {chapter: {"holders":…, "statuses":…}}。"""
    state = initial_state(schema)
    snaps = {}
    cur_ch = None
    for ev in ordered(events):
        if cur_ch is not None and ev["chapter"] != cur_ch:
            snaps[cur_ch] = json.loads(json.dumps(state))  # 深拷贝
        apply_event(state, ev, schema)
        cur_ch = ev["chapter"]
    if cur_ch is not None:
        snaps[cur_ch] = json.loads(json.dumps(state))
    return snaps


# --------------------------------------------------------------- rehearse --
def rehearse(events, schema, omit_event_id, closing=None):
    """试演：略去一条事件后让后文全部通过同一组检查，返回结论。

    结论四档对应对方设计：当场不存在 / 后文首个冲突（带位置）/ 走完但合卷不过 /
    全部已编码规则通过。报告必带「已编码规则内」声明（§6.6 三档归因口径）。
    """
    mainline = mainline_events(active_events(events))
    rest = [e for e in mainline if e["event_id"] != omit_event_id]
    if len(rest) == len(mainline):
        return {"verdict": "no-such-event", "event_id": omit_event_id}
    state = initial_state(schema)
    steps = 0
    conflict = None
    for ev in ordered(rest):
        try:
            apply_event(state, ev, schema)
            steps += 1
        except Conflict as c:
            conflict = {"event_id": c.event_id, "chapter": c.chapter,
                        "seq": c.seq, "reason": c.reason}
            break
    out = {"verdict": "conflict" if conflict else "all-pass",
           "omitted": omit_event_id, "steps_passed_after": steps,
           "disclaimer": "已编码规则内反事实，非原文情节（§6.6）"}
    if conflict:
        out["first_conflict"] = conflict
    elif closing:
        bad = check_closing(state, closing)
        if bad:
            out["verdict"] = "closing-failed"
            out["closing_diff"] = bad
        else:
            out["closing_note"] = "合卷清单亦通过"
    else:
        out["closing_note"] = "合卷清单未在本试演中执行"
    return out


def check_closing(state, closing):
    """合卷清单比对（closing_manifest.json → 重放终态）。"""
    bad = []
    if not closing:
        return bad
    for entry in closing.get("artifacts", []):
        art, want = entry["artifact"], entry["expected_holder"]
        got = state["holders"].get(art)
        if got != want:
            bad.append({"artifact": art, "expected": want, "replayed": got})
    return bad


# ---------------------------------------------------------------- queries --
def holder_at(events, schema, artifact, chapter):
    """回末持有人查询（账本未覆盖回次显式声明）。"""
    state, _ = replay(events, schema, upto_chapter=chapter)
    covered = [e["chapter"] for e in active_events(events)
               if e["chapter"] <= chapter]
    return {"artifact": artifact, "chapter": chapter,
            "holder": state["holders"].get(artifact),
            "covered_events": len(covered),
            "covered": bool(covered)}


def departures(events, schema, entity):
    """离队次数与每次离队→归队的回次区间。"""
    seq = [(e["chapter"], e["to_status"])
           for e in ordered(mainline_events(active_events(events)))
           if e["type"] == "status_change" and e.get("entity") == entity]
    rounds, cur = [], None
    for ch, to in seq:
        if to == "离队" and cur is None:
            cur = {"from_chapter": ch}
        elif to in ("在队",) and cur is not None:
            cur["to_chapter"] = ch
            rounds.append(cur)
            cur = None
    if cur is not None:
        rounds.append(cur)  # 未归队
    return {"entity": entity, "departures": len(rounds), "rounds": rounds}


def open_threads(events):
    """未了结线索查询。v0 无 thread 事件 ⇒ 显式声明账本未覆盖（不回落检索猜）。"""
    opened = {}
    for e in ordered(active_events(events)):
        tid = e.get("thread_id")
        if e["type"] == "thread_open":
            opened[tid] = opened.get(tid, 0) + 1
        elif e["type"] == "thread_close":
            opened[tid] = opened.get(tid, 0) - 1
    return {"covered": any(e["type"].startswith("thread")
                           for e in active_events(events)),
            "open": [t for t, n in opened.items() if n > 0],
            "statement": None if any(e["type"].startswith("thread")
                                     for e in active_events(events))
            else "账本 thread 通道 v0 未覆盖（C 类试点后启用），无了结信息可答"}


# ------------------------------------------------------------------ CLI ---
def _fmt_holder(r):
    if not r["covered"]:
        return "账本未覆盖该回"
    return f"第 {r['chapter']} 回回末「{r['artifact']}」在：{r['holder'] or '未登记'}" \
           f"（据 {r['covered_events']} 笔在账事件）"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(
        pathlib.Path(__file__).resolve().parent.parent.parent))
    ap.add_argument("--query", choices=["holder", "departures", "open-threads"])
    ap.add_argument("--artifact")
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--entity")
    ap.add_argument("--rehearse", metavar="EVENT_ID",
                    help="试演：略去一条事件重放后文，报告首个冲突")
    ap.add_argument("--snapshots", metavar="DIR",
                    help="回末快照落盘目录（生成物·不入库）")
    ap.add_argument("--manifest-refresh", action="store_true",
                    help="按 events.jsonl/schema/closing_manifest 重算 manifest.json")
    args = ap.parse_args(argv)

    content = find_content_dir(args.root)
    ev_dir = content / "events"
    events = load_events(ev_dir)
    schema = load_json(ev_dir, "schema-v0.json")

    if args.manifest_refresh:
        closing = load_json(ev_dir, "closing_manifest.json")
        h = {}
        for name in ("events.jsonl", "schema-v0.json", "closing_manifest.json"):
            data = (ev_dir / name).read_bytes()
            # 行尾归一（CRLF/LF 检出差异不改变指纹；对齐仓内 LF 基线）
            norm = b"\n".join(data.splitlines()) + b"\n"
            h[name] = hashlib.sha256(norm).hexdigest()
        revs = [e for e in events if e.get("status") != "active"]
        chapters = sorted({e["chapter"] for e in events})
        type_counts = {}
        for e in events:
            type_counts[e["type"]] = type_counts.get(e["type"], 0) + 1
        manifest = {
            "id": "events-manifest",
            "schema_version": schema.get("schema_version"),
            "enabled": True,
            "event_count": len(events),
            "active_count": len(active_events(events)),
            "type_counts": type_counts,
            "covered_chapters": chapters,
            "covered_chapter_count": len(chapters),
            "chapter_window": [min(chapters), max(chapters)] if chapters else [],
            "needs_review_count": sum(1 for e in events
                                      if e.get("status") == "needs_review"),
            "ratchet_state": {
                "needs_review_max": sum(1 for e in events
                                        if e.get("status") == "needs_review"),
                "unresolved_name_max": 0,
            },
            "source_sha256": h,
            "note": "由 event_replay.py --manifest-refresh 生成；"
                    "ratchet_state 只许改善（needs_review/unresolved 只减不增）",
        }
        _ = closing, revs
        (ev_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8")
        print(f"manifest.json 已重算：{manifest['event_count']} 事件，"
              f"覆盖 {manifest['covered_chapter_count']} 回")
        return 0

    ae = mainline_events(active_events(events))
    if args.rehearse:
        closing = load_json(ev_dir, "closing_manifest.json")
        print(json.dumps(rehearse(events, schema, args.rehearse, closing),
                         ensure_ascii=False, indent=1))
        return 0
    if args.query == "holder":
        if not (args.artifact and args.chapter):
            ap.error("--query holder 需 --artifact 与 --chapter")
        print(_fmt_holder(holder_at(ae, schema, args.artifact, args.chapter)))
        return 0
    if args.query == "departures":
        if not args.entity:
            ap.error("--query departures 需 --entity")
        r = departures(ae, schema, args.entity)
        print(f"{r['entity']} 离队 {r['departures']} 次：")
        for rd in r["rounds"]:
            span = f"第 {rd['from_chapter']} 回 → 第 {rd.get('to_chapter', '?')} 回"
            print(f"  - {span}" + ("（账内未归队）" if "to_chapter" not in rd else ""))
        return 0
    if args.query == "open-threads":
        r = open_threads(events)
        if r["covered"]:
            print("未了结线索：", r["open"])
        else:
            print(r["statement"])
        return 0
    if args.snapshots:
        snaps = chapter_end_snapshots(ae, schema)
        out = pathlib.Path(args.snapshots)
        out.mkdir(parents=True, exist_ok=True)
        for ch, st in sorted(snaps.items()):
            p = out / f"chapter-{ch:03d}.json"
            p.write_text(json.dumps(
                {"chapter": ch, "end_state": st},
                ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{len(snaps)} 份回末快照已写 {out}（生成物·不入库）")
        return 0
    # 缺省：账本概况
    st, applied = replay(ae, schema)
    print(f"事件 {len(events)} 笔（active 主线 {len(ae)}），"
          f"覆盖回次 {len({e['chapter'] for e in ae})}，"
          f"重放执行 {len(applied)} 笔无冲突")
    print("宝物账末：", st["holders"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
