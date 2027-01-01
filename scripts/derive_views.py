#!/usr/bin/env python3
"""derive_views.py — 派生视图对拍渲染器（重构 Phase 3·W1590·stdlib only）.

设计权威：docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md §5.1/§6。
状态机事件日志（scripts/output/_batch_events.jsonl）是唯一事实源；HANDOVER 在途锚点、
台账状态列降为它的派生视图。本模块只做「派生 + 对拍」（只读·不写文档）：

  · derive_states(events)            → {batch: 末态}
  · derived_inflight(events)         → 在途批号（升序 int 列表）
  · expected_category(state)         → inflight | done | abandoned | failed | unknown
  · check(ledger, handover, events)  → 违例列表（空 = 三方一致）
  · check_repo(root)                 → 读三件并 check（preflight 3.48 与 CLI 共用）

判据（三条·同源纪律：解析一律复用 utils.gate_common，不另写正则）：
  ① HANDOVER「当前在途」锚点（parse_handover_inflight）== 派生在途集合
     （无 ↔ 空集 · W# 逐一对应）；锚点缺失/不可解析 fail-closed；
  ② 台账状态列（is_inflight_status）↔ 派生类别：
     在途 = 末态 ∈ {claimed, in_flight, gates_green}（closeout_done 之前）；
     已收官 = 末态 ∈ {closeout_done, committed, pushed, closed}；
     abandoned 封存 = 非在途；failed 可恢复中间态不判；
  ③ epoch = batch_events.EVENT_LOG_EPOCH_BATCH（1585）：事件层启用前批次无事件
     可依，不追溯；epoch 内「台账在途但无事件」= 旧路径绕行另一种形态，判违例。

CLI:
  python scripts/derive_views.py            # 派生视图只读报告
  python scripts/derive_views.py --check    # 对拍现行文档（rc 1=有违例）
  python scripts/derive_views.py --self-test
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

_HERE = pathlib.Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

ROOT = _HERE.parent
LEDGER_REL = pathlib.Path("docs") / "00-导读" / "W批次编号对账表.md"
HANDOVER_REL = pathlib.Path("HANDOVER.md")
EVENTS_REL = pathlib.Path("scripts") / "output" / "_batch_events.jsonl"

INFLIGHT_STATES = frozenset({"claimed", "in_flight", "gates_green"})
DONE_STATES = frozenset({"closeout_done", "committed", "pushed", "closed"})
_ROW_RE = re.compile(r"^\|\s*W(\d{3,4})\s*\|")
_SEP = "、"


def derive_states(events):
    """事件列表 → {batch: 末态}（重放取最后一条·与 batch_events.current_state 同口径）。"""
    out = {}
    for e in events:
        b = e.get("batch")
        if isinstance(b, str) and b.startswith("W"):
            out[b] = e.get("to_state")
    return out


def expected_category(state):
    """派生台账类别：inflight / done / abandoned / failed / unknown。"""
    if state in INFLIGHT_STATES:
        return "inflight"
    if state in DONE_STATES:
        return "done"
    if state == "abandoned":
        return "abandoned"
    if state == "failed":
        return "failed"
    return "unknown"


def derived_inflight(events, epoch=None):
    """派生在途批号（升序 int 列表）；epoch 给定时只算 >= epoch 的批次。"""
    st = derive_states(events)
    return sorted(int(b[1:]) for b, s in st.items()
                  if s in INFLIGHT_STATES and (epoch is None or int(b[1:]) >= epoch))


def render_inflight_token(inflight_ws):
    """在途批号列表 → HANDOVER 锚点 token 形态（无 | W####、W####）。"""
    return _SEP.join("W%d" % w for w in inflight_ws) if inflight_ws else "无"


def _default_epoch():
    import batch_events as _be
    return _be.EVENT_LOG_EPOCH_BATCH


def ledger_status_by_w(ledger_text):
    """台账 → {W 号: 状态列原文}（状态列 = split("|")[5]，与 gate_common 同口径）。"""
    out = {}
    for line in (ledger_text or "").splitlines():
        m = _ROW_RE.match(line)
        if m:
            cells = line.split("|")
            out[int(m.group(1))] = cells[5] if len(cells) > 5 else ""
    return out


def _check_handover(handover_text, inflight, issues):
    """① HANDOVER 在途锚点 ↔ 派生在途集合。"""
    from utils import gate_common as gc
    actual = gc.parse_handover_inflight(handover_text or "")
    if actual is None:
        issues.append("HANDOVER「当前在途」锚点缺失或不可解析（fail-closed）")
    elif actual != set(inflight):
        issues.append("HANDOVER 在途锚点=%s ≠ 派生在途=%s（状态机事件日志口径）"
                      % (render_inflight_token(sorted(actual)),
                         render_inflight_token(inflight)))


def _check_ledger(ledger_text, states, epoch, issues):
    """②③ 台账状态列 ↔ 派生类别（epoch 内·事件覆盖批次）。"""
    from utils import gate_common as gc
    led = ledger_status_by_w(ledger_text)
    for b, s in sorted(states.items(), key=lambda kv: int(kv[0][1:])):
        w = int(b[1:])
        if w < epoch:
            continue
        cat = expected_category(s)
        if cat == "failed":
            continue
        if w not in led:
            issues.append("台账无 W%d 行（状态机有事件·台账缺行）" % w)
            continue
        infl = gc.is_inflight_status(led[w])
        if cat == "inflight" and not infl:
            issues.append("台账 W%d 状态=%r 但状态机末态=%s（应为在途）"
                          % (w, led[w].strip()[:30], s))
        elif cat in ("done", "abandoned") and infl:
            issues.append("台账 W%d 状态=%r 但状态机末态=%s（应为已收官/封存·非在途）"
                          % (w, led[w].strip()[:30], s))
    for w, cell in led.items():
        if w >= epoch and gc.is_inflight_status(cell) and ("W%d" % w) not in states:
            issues.append("台账 W%d 在途但状态机无事件记录（旧路径绕行？）" % w)


def check(ledger_text, handover_text, events, epoch=None):
    """派生视图对拍。返回违例描述列表（空 = 一致）。"""
    if epoch is None:
        epoch = _default_epoch()
    issues = []
    states = derive_states(events)
    inflight = derived_inflight(events, epoch=epoch)
    _check_handover(handover_text, inflight, issues)
    _check_ledger(ledger_text, states, epoch, issues)
    return issues


def _load_repo(root=None):
    root = pathlib.Path(root or ROOT)
    led = (root / LEDGER_REL).read_text(encoding="utf-8")
    hov = (root / HANDOVER_REL).read_text(encoding="utf-8")
    evp = root / EVENTS_REL
    events = ([json.loads(ln) for ln in evp.read_text(encoding="utf-8").splitlines()
               if ln.strip()] if evp.is_file() else [])
    return led, hov, events


def check_repo(root=None, epoch=None):
    """从仓库根读三件并 check（preflight 3.48 / CLI --check 共用入口）。"""
    led, hov, events = _load_repo(root)
    return check(led, hov, events, epoch=epoch)


def already_closed(events, w, inflight, fails):
    """本批是否**已翻面**（closestatus 重跑幂等·W1596）：末态 ∈ DONE_STATES、派生在途=无、三方对拍零违例。

    链尾 seal 之后若还需重新验证（改了脚本/测试/文档）必须重跑链；closestatus 再次到达时三处已翻、
    在途=无——此前一律按「本批不在途」拒翻 ⇒ 翻面后的重跑不可续（W1596 五跑实证）。
    三条件缺一不可：末态未到收官态而在途=无 = 登记漂移（拒）；三方有违例 = 不一致（拒）。
    """
    state = derive_states(events).get("W%d" % w)
    return state in DONE_STATES and inflight == [] and not fails


def closestatus_precheck(ledger_text, handover_text, events, w, epoch=None):
    """closestatus 前置闸（§7 注入 6·W1592）：closestatus 前在途未清必须红。

    可翻条件（空 fails 才许翻·任一不满足即拒翻并保留现场）：
      ① 三方对拍零违例（check：HANDOVER 在途锚点 / 台账状态列 ↔ 状态机事件一致）；
      ② 派生在途集合 == [w]（仅本批在途——他批在途未清、或本批不在途 → 红）；
         或（重跑幂等·W1596）本批已翻面：末态 ∈ DONE_STATES 且派生在途=无 且 ① 零违例——
         此时翻转函数本身幂等（「均无需翻转」），放行只为让链尾 finalize/seal 可重跑。
    """
    if epoch is None:
        epoch = _default_epoch()
    fails = list(check(ledger_text, handover_text, events, epoch=epoch))
    inflight = derived_inflight(events, epoch=epoch)
    if inflight != [w] and not already_closed(events, w, inflight, fails):
        fails.append("在途未清：派生在途=%s（closestatus 要求仅本批 W%d 在途）"
                     % (render_inflight_token(inflight), w))
    return fails


def closestatus_precheck_repo(root, w, epoch=None):
    """closestatus 前置闸仓库入口（batch_closeout 调用·读三件即判）。"""
    led, hov, events = _load_repo(root)
    return closestatus_precheck(led, hov, events, w, epoch=epoch)


# ------------------------------------------------------------ self-test ----
def _st_events():
    ev = [{"batch": "W1600", "to_state": s}
          for s in ("claimed", "in_flight", "gates_green", "closeout_done", "committed")]
    ev.append({"batch": "W1601", "to_state": "claimed"})
    ev.append({"batch": "W1500", "to_state": "claimed"})  # < epoch：不追溯
    return ev


def _st_ledger():
    rows = ["| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |",
            "|---|---|---|---|---|---|---|",
            "| W1600 | 旧批 | h | c | **已收官** | s | t |",
            "| W1601 | 在途批 | — | — | 在途（认领·未收官） | s | t |",
            "| W1500 | 历史在途 | — | — | **进行中**（待提交） | s | t |"]
    return "\n".join(rows)


def _self_test():
    fails = []
    ev = _st_events()
    led = _st_ledger()
    hov = "> **当前在途 = W1601**（测试）\n"

    def expect_clean(name, issues):
        if issues:
            fails.append("%s 应零违例：%r" % (name, issues))

    def expect_issue(name, issues, needle):
        if not any(needle in s for s in issues):
            fails.append("%s 应报含 %r 违例：%r" % (name, needle, issues))

    if derived_inflight(ev, epoch=1585) != [1601]:
        fails.append("derived_inflight 应=[1601]（epoch 前 W1500 不追溯·已收官不算）：%r"
                     % derived_inflight(ev, epoch=1585))
    expect_clean("clean 样本", check(led, hov, ev, epoch=1585))
    expect_issue("HANDOVER 锚点=无不一致",
                 check(led, "> **当前在途 = 无**（测试）\n", ev, epoch=1585), "≠ 派生在途")
    expect_issue("HANDOVER 锚点缺失",
                 check(led, "无锚点文本\n", ev, epoch=1585), "锚点缺失")
    bad_led = led.replace("| **已收官** |", "| 在途（认领·未收官） |")
    expect_issue("台账已收官态被写回在途",
                 check(bad_led, hov, ev, epoch=1585), "应为已收官/封存")
    bad_led2 = led.replace("在途（认领·未收官）", "**已收官**")
    expect_issue("台账在途被写成已收官",
                 check(bad_led2, hov, ev, epoch=1585), "应为在途")
    no_ev_led = led + "\n| W1602 | 幽灵在途 | — | — | 在途（认领·未收官） | s | t |"
    expect_issue("台账在途无事件",
                 check(no_ev_led, hov, ev, epoch=1585), "无事件记录")
    ab = ev + [{"batch": "W1603", "to_state": "claimed"},
               {"batch": "W1603", "to_state": "abandoned"}]
    ab_led = led + "\n| W1603 | 封存 | — | — | abandoned（封存·不复用） | s | t |"
    expect_clean("abandoned 封存行不算在途", check(ab_led, hov, ab, epoch=1585))
    if render_inflight_token([]) != "无" or render_inflight_token([1601, 1602]) != "W1601、W1602":
        fails.append("render_inflight_token 形态错")
    # closestatus 前置闸（W1596）：首翻 / 已翻面重跑幂等 / 本批不在途仍拒
    head = led.split("\n")[:2]
    ev_w1600 = ev[:5]                      # W1600 五事件到 committed
    ev_1604 = [{"batch": "W1604", "to_state": s}
               for s in ("claimed", "in_flight", "gates_green", "closeout_done")]
    hov_none = "> **当前在途 = 无**（测试）\n"

    def led_rows(*wns):
        return "\n".join(head + ["| W%d | 已收官批 | h | c | **已收官** | s | t |" % n for n in wns])

    if closestatus_precheck(led + "\n" + "| W1604 | 已收官批 | h | c | **已收官** | s | t |",
                            hov, ev + ev_1604, 1601, epoch=1585) != []:
        fails.append("closestatus 首翻：仅本批在途应放行")
    if closestatus_precheck(led_rows(1600, 1604), hov_none, ev_w1600 + ev_1604, 1604, epoch=1585) != []:
        fails.append("closestatus 已翻面重跑应幂等放行（末态 closeout_done·在途=无·三方一致）")
    if not any("在途未清" in s
               for s in closestatus_precheck(led_rows(1600), hov_none, ev_w1600, 1604, epoch=1585)):
        fails.append("closestatus：本批无事件不在途 应拒翻")
    if fails:
        for f in fails:
            print("FAIL  %s" % f)
        return 1
    print("自测通过：派生在途/锚点对拍/台账对拍/epoch 不追溯/abandoned 非在途/无事件在途判违例/"
          "closestatus 首翻与已翻面重跑幂等")
    return 0


# ----------------------------------------------------------------- CLI ----
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="对拍现行文档（rc 1=有违例）")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()
    led, hov, events = _load_repo(ROOT)
    states = derive_states(events)
    inflight = derived_inflight(events, epoch=_default_epoch())
    if args.check:
        issues = check(led, hov, events)
        if args.json:
            print(json.dumps({"ok": not issues, "issues": issues}, ensure_ascii=False))
        else:
            for it in issues:
                print("FAIL  " + it)
            print("OK    派生视图对拍通过（HANDOVER 在途 ↔ 台账状态 ↔ 状态机事件 三方一致）"
                  if not issues else "---- 派生视图对拍：%d 违例 ----" % len(issues))
        return 1 if issues else 0
    report = {"states": states, "derived_inflight": inflight,
              "categories": {b: expected_category(s) for b, s in states.items()},
              "epoch": _default_epoch()}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print("派生在途：%s" % render_inflight_token(inflight))
        for b in sorted(states, key=lambda x: int(x[1:])):
            print("  %s  末态=%-14s 派生类别=%s" % (b, states[b], expected_category(states[b])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
