#!/usr/bin/env python3
"""tx_reserve.py — 开工原子事务（重构 Phase 2 交付物·方案 §5.3）。

`tx_reserve(W)` 一次完成四动作（原四步手工：reserve_w 取号 → ledger_backfill
认领 → release_prep spec 骨架 → HANDOVER 在途手写）：
  ① 对账表 max+1 取号（只认表格行首 W 号·W1455 口径）
  ② 认领行追加（纯追加语义不变·窗口自检复用 ledger_backfill.cmd_append_claim）
  ③ spec 骨架生成（release_prep --init·消除「spec 迟到致开工 preflight 假红」W1582/W1583 实证）
  ④ HANDOVER 在途登记（锚点行改写·他批在途即拒）

并发互斥：对账表锁文件 O_CREAT|O_EXCL（内容 PID+时间戳）互斥「读 max → 写认领行 →
写 claimed 事件」整段；锁陈旧判定（超时或持有者 pid 不存）→ 人工确认清理并记审计
事件（不自动删——方案原文口径）。
失败即 abandoned（封存·号不复用）：认领行状态格改「abandoned（封存·不复用）」+
abandoned 事件入账，不回滚出脏号（四点拍板④）。

绕行检测双保险（方案 §5.3）：
  ① 旧入口（reserve_w/ledger_backfill/release_prep）加 wrapper——执行后断言 claimed
    事件已落，未登记即红（本模块提供 assert_claimed_event 供三处 wrapper 调用）；
  ② 结构性交叉校验 check_claimed_events——对账表在途认领行必须伴随同号 claimed 事件
    （preflight 3.47 接线），abandoned 封存行不在在途面（gate_common DONE_PREFIXES）。
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

LEDGER = ROOT / "docs" / "00-导读" / "W批次编号对账表.md"
EVENTS = ROOT / "scripts" / "output" / "_batch_events.jsonl"
HANDOVER = ROOT / "HANDOVER.md"
LOCK = ROOT / "scripts" / "output" / "_ledger.lock"
STALE_S = 1800          # 锁陈旧超时（秒）——超时或 pid 不存即判陈旧
W_ROW_RE = re.compile(r"^\|\s*W(\d{3,4})\s*\|")
# 在途锚点行形态（W1590 首跑实证 B1）：只认行首 `>` + `**当前在途 =` 的锚点行本体——
# 旧实现按子串「当前在途 = 无」找行，会命中 HANDOVER 维护契约行里的示例文（「当前在途 = 无|W####」）。
# 解析 token 仍由 gate_common.parse_handover_inflight 单源负责（此处只定位行）。
_ANCHOR_LINE_RE = re.compile(r"^\s*>\s*\*\*当前在途\s*=\s*")


class TxError(RuntimeError):
    """开工原子事务失败（调用方按 abandoned 语义处置）。"""


# ------------------------------------------------------------------ 锁 ----
def _pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def acquire_lock(lock_path):
    """O_CREAT|O_EXCL 原子建锁（内容 PID+时间戳）；陈旧/占用均按方案口径处置。"""
    lock_path = pathlib.Path(lock_path)
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, json.dumps({"pid": os.getpid(), "ts": time.time()},
                                ensure_ascii=False).encode("utf-8"))
        os.close(fd)
        return
    except FileExistsError:
        pass
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8") or "{}")
    except (OSError, ValueError):
        data = {}
    pid, ts = data.get("pid"), data.get("ts", 0)
    if (time.time() - ts) > STALE_S or not _pid_alive(int(pid or 0)):
        raise TxError(
            "锁陈旧（pid=%s ts=%.0f）——按方案 §5.3 人工确认无在途后删 %s 并记审计"
            "事件（不自动删）" % (pid, ts, lock_path))
    raise TxError("取号锁被另一事务持有（pid=%s）——并发稍后重试" % pid)


def release_lock(lock_path):
    try:
        os.unlink(str(lock_path))
    except FileNotFoundError:
        pass


# ------------------------------------------------------------- 事件账 ----
def read_events(events_path):
    p = pathlib.Path(events_path)
    if not p.exists():
        return []
    return [json.loads(ln) for ln in
            p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def append_event(events_path, ev):
    with open(str(events_path), "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")


def assert_claimed_event(w, events_path=EVENTS):
    """绕行检测双保险①：旧入口开启类操作后必须已有同号 claimed 事件。"""
    for e in read_events(events_path):
        if e.get("batch") == "W%d" % w and e.get("to_state") == "claimed":
            return
    print("FAIL  开工原子事务绕行检测：W%d 无 claimed 事件——旧入口不得绕开状态机，"
          "请改用 python scripts/tx_reserve.py --title \"...\"（方案 §5.3 双保险①）" % w)
    sys.exit(1)


# ------------------------------------------------------------- 台账 ----
def _ledger_max(ledger_path):
    """只认台账表格行首的 W 号（W1455 口径）。"""
    mx = 0
    for line in pathlib.Path(ledger_path).read_text(encoding="utf-8").splitlines():
        m = W_ROW_RE.match(line)
        if m:
            mx = max(mx, int(m.group(1)))
    return mx


def _mark_abandoned(ledger_path, w):
    """把本批认领行状态格改「abandoned（封存·不复用）」（拍板④·不回滚出脏号）。"""
    p = pathlib.Path(ledger_path)
    lines = p.read_text(encoding="utf-8").splitlines()
    hit = False
    for i, line in enumerate(lines):
        m = W_ROW_RE.match(line)
        if m and int(m.group(1)) == w:
            cells = line.split("|")
            if len(cells) > 5:
                cells[5] = " abandoned（封存·不复用） "
                lines[i] = "|".join(cells)
                hit = True
            break
    if hit:
        p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")
    return hit


def check_claimed_events(ledger_path, events_path, epoch=None):
    """绕行检测双保险②：在途认领行必须伴随同号 claimed 事件（preflight 3.47 接线）。

    口径（方案 §5.3「对账表**新增**认领行必须伴随同号 claimed 事件」——增量判据，
    不追溯事件层启用前的历史行）：
      · W >= epoch（事件层启用批次·batch_events.EVENT_LOG_EPOCH_BATCH=1585）的在途
        行：必须同号 claimed 事件，缺即违例；
      · W < epoch 的历史行：事件层启用前无事件可依 ⇒ 不适用（否则 W1545 等历史遗留
        「进行中」行永远误报——实测 5 条）；
      · abandoned 封存行不在在途面（is_inflight_status 排除）。
    返回违例 W 列表（sorted）；epoch=None 时取 batch_events.EVENT_LOG_EPOCH_BATCH。
    """
    from utils import gate_common as _gc
    if epoch is None:
        import batch_events as _be
        epoch = _be.EVENT_LOG_EPOCH_BATCH
    text = pathlib.Path(ledger_path).read_text(encoding="utf-8")
    inflight = set()
    for line in text.splitlines():
        m = W_ROW_RE.match(line)
        if m and _gc.is_inflight_status(line.split("|")[5] if len(line.split("|")) > 5 else ""):
            inflight.add(int(m.group(1)))
    claimed = {e.get("batch") for e in read_events(events_path)
               if e.get("to_state") == "claimed"}
    return sorted(w for w in inflight
                  if w >= epoch and ("W%d" % w) not in claimed)


# ------------------------------------------------------- 四步动作面 ----
def _runner_claim(ledger_path, w, desc, touches, session):
    import ledger_backfill as lb
    args = argparse.Namespace(w=w, desc=desc, session=session, touches=touches)
    rc = lb.cmd_append_claim(args, str(ledger_path))
    if rc != 0:
        raise TxError("认领行追加失败 rc=%d" % rc)


def _runner_spec(root, w, title):
    """spec 骨架生成——直接调 release_prep.init_spec（不走其 CLI main）。

    为什么不 subprocess 调 `release_prep.py --init`：W1589 给 release_prep CLI 加了
    绕行检测 wrapper（main() 执行 --init 后断言 claimed 事件已落），而事务的 claimed
    事件在四动作**尾部落账**（中途失败要能 abandoned）⇒ 事务内部走 CLI 会被自己的
    wrapper 拦成「无 claimed 事件」假红、事务必败（W1589 自测用 fake_spec 没暴露，
    因为 fake 绕开了真实路径）。直接 import 调函数是事务的合法内部路径——wrapper
    仍拦手工 CLI 绕行（双保险①语义不减）。
    """
    out = root / "scripts" / "output" / ("_w%d_spec.json" % w)
    out.parent.mkdir(parents=True, exist_ok=True)
    import release_prep as rp
    rc = rp.init_spec("W%d" % w, title, str(out))
    if rc != 0:
        raise TxError("spec 骨架生成失败 rc=%d" % rc)


def _anchor_token(text):
    """当前在途锚点 token 集合：无 → set()；锚点缺失/不可解析 → None。

    解析单源 = gate_common.parse_handover_inflight（与第 22 槽/preflight 第 8 检同口径）。
    """
    from utils import gate_common as _gc
    return _gc.parse_handover_inflight(text)


def _set_handover(handover_path, w, title):
    """在途锚点改写（幂等）：无→本批；已是本批→跳过；他批在途→拒。

    W1590 首跑实证两缺陷（已根修·回归锁见 tests/unit/test_w1589_tx_reserve.py）：
      B1 旧实现用 `^([^\\n]*当前在途 = 无[^\\n]*\\n)` 找替换行 ⇒ 命中 HANDOVER 维护契约
         行里的示例文（「当前在途 = 无|W####」）⇒ 把契约行改没、真锚点没动（双锚并存）。
         修法：只认锚点行形态（行首 `>` + `**当前在途 =`），并断言行数恰好 1。
      B2 旧模板 `**当前在途 = W%d %s**` 把 title 塞进粗体（title 自带 W 号还重复）⇒
         batch_closeout.clear_handover_inflight_text 的 `**当前在途 = W\\d+**` 匹配不到
         ⇒ closestatus 翻不了「无」。修法：`**当前在途 = W%d**（%s；…）`（粗体止于号码）。
    """
    p = pathlib.Path(handover_path)
    text = p.read_text(encoding="utf-8")
    cur = _anchor_token(text)
    if cur is None:
        raise TxError("HANDOVER 缺「当前在途 = 无|W####」锚点行可登记")
    if cur == {w}:
        return
    if cur:
        raise TxError("他批在途（%s）未清——并发开工拒绝"
                      % "、".join("W%d" % x for x in sorted(cur)))
    hits = [i for i, ln in enumerate(text.splitlines()) if _ANCHOR_LINE_RE.match(ln)]
    if len(hits) != 1:
        raise TxError("HANDOVER 在途锚点行应恰好 1 行（现 %d 行）" % len(hits))
    lines = text.splitlines()
    lines[hits[0]] = ("> **当前在途 = W%d**（%s；tx.reserve 骨架登记——当前步骤：开工；"
                      "下一步：施工（本行由批次随后充实））" % (w, title))
    p.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="")


def tx_reserve(w=None, title="未命名批", touches="", session="tx",
               root=ROOT, ledger=LEDGER, events=EVENTS, handover=HANDOVER,
               lock=LOCK, fail_at=None):
    """开工原子事务主流程；fail_at ∈ {claim,spec,handover,event,None} 供注入测试。

    返回取到的 W 号；任一步失败 → 认领行 abandoned 封存 + abandoned 事件 + 抛 TxError。
    """
    acquire_lock(lock)
    try:
        mx = _ledger_max(ledger)
        if w is None:
            w = mx + 1
        elif w != mx + 1:
            raise TxError("取号必须 max+1（台账 max=%d，请求 %d）" % (mx, w))
        batch = "W%d" % w
        used = {e.get("batch") for e in read_events(events)}
        if batch in used:
            raise TxError("%s 已有状态机事件（号封存不复用）" % batch)
        # 预检（写行之前）：单在途锚可用性——并发第二请求在此被拒，不产生脏行
        _cur = _anchor_token(pathlib.Path(handover).read_text(encoding="utf-8"))
        if _cur is None:
            raise TxError("HANDOVER 缺「当前在途 = 无|W####」锚点行可登记")
        if _cur:
            raise TxError("他批在途（%s）未清——并发开工拒绝"
                          % "、".join("W%d" % x for x in sorted(_cur)))
        if fail_at == "claim":
            raise TxError("注入：认领失败")
        _runner_claim(ledger, w, title, touches, session)
        if fail_at == "spec":
            raise TxError("注入：spec 骨架失败")
        _runner_spec(root, w, title)
        if fail_at == "handover":
            raise TxError("注入：HANDOVER 登记")
        _set_handover(handover, w, title)
        if fail_at == "event":
            raise TxError("注入：事件落账")
        append_event(events, {"batch": batch, "from_state": None,
                              "to_state": "claimed", "ts": time.time(),
                              "evidence": {"touches": touches}, "note": None})
        return w
    except Exception:
        try:
            if _mark_abandoned(ledger, w):
                append_event(events, {"batch": "W%d" % w, "from_state": None,
                                      "to_state": "abandoned", "ts": time.time(),
                                      "evidence": {"reason": str(sys.exc_info()[1])[:80]},
                                      "note": "封存·号不复用（拍板④·claimed 未落=事务未成）"})
        except Exception:
            pass
        raise
    finally:
        release_lock(lock)


def tx_resume(w, title="未命名批", touches="", session="tx", root=ROOT,
              ledger=LEDGER, events=EVENTS, handover=HANDOVER, lock=LOCK):
    """注入 3：施工中断后从状态机续跑（幂等——已完成的步骤跳过）。"""
    acquire_lock(lock)
    try:
        claimed = any(e.get("batch") == "W%d" % w and e.get("to_state") == "claimed"
                      for e in read_events(events))
        if not claimed:
            spec = root / "scripts" / "output" / ("_w%d_spec.json" % w)
            if not spec.exists():
                _runner_spec(root, w, title)
            _set_handover(handover, w, title)
            append_event(events, {"batch": "W%d" % w, "from_state": None,
                                  "to_state": "claimed", "ts": time.time(),
                                  "evidence": {"resume": True}, "note": None})
            return w
        # claimed 已落 → 补齐 spec/HANDOVER 缺件（幂等）
        spec = root / "scripts" / "output" / ("_w%d_spec.json" % w)
        if not spec.exists():
            _runner_spec(root, w, title)
        try:
            _set_handover(handover, w, title)
        except TxError:
            pass  # 已是本批在途
        return w
    finally:
        release_lock(lock)


# ---------------------------------------------------------------- CLI ----
def _st_env(td):
    """自测夹具（W1589）：临时台账/事件/交接 + fake_spec 注入。"""
    ledger = td / "ledger.md"
    ledger.write_text(
        "# 台账\n| W 号 | 描述 | hash | 级联 | 状态 | 会话 | touches |\n"
        "|---|---|---|---|---|---|---|\n"
        "| W1584 | 旧批 | h | — | 已收官 | s | t |\n", encoding="utf-8")
    events = td / "events.jsonl"
    handover = td / "HANDOVER.md"
    handover.write_text("> **当前在途 = 无**（占位说明）\n", encoding="utf-8")
    lock = td / "lock"
    kw = dict(root=td, ledger=ledger, events=events, handover=handover,
              lock=lock, session="st")

    def fake_spec(root, w, title):
        (root / "scripts" / "output").mkdir(parents=True, exist_ok=True)
        (root / "scripts" / "output" / ("_w%d_spec.json" % w)).write_text(
            "{}", encoding="utf-8")

    import tx_reserve as tx  # 本文件以模块态复用
    tx._runner_spec = fake_spec
    return {"tx": tx, "td": td, "ledger": ledger, "events": events,
            "handover": handover, "kw": kw}


def _st_reset_handover(env):
    env["handover"].write_text("> **当前在途 = 无**（占位说明）\n", encoding="utf-8")


def _st_step1_happy(env):
    """1 正常路径：四动作齐 + claimed 事件（台账基号 1584 ⇒ max+1=1585=事件层 epoch）。"""
    tx, kw = env["tx"], env["kw"]
    fails = []
    w = tx.tx_reserve(title="t1", **kw)
    if w != 1585:
        fails.append("取号应 max+1=1585（现 %r）" % w)
    if len(tx.read_events(env["events"])) != 1:
        fails.append("claimed 事件应恰 1 笔")
    if "W1585" not in env["handover"].read_text(encoding="utf-8"):
        fails.append("HANDOVER 在途应登记 W1585")
    return fails


def _st_step2_concurrent(env):
    """2 并发（注入 1）：双线程同时取号——锁互斥+单在途锚预检 ⇒ 恰一成功，
    败者在写行前被拒（无脏行）。"""
    import threading
    tx, kw, events = env["tx"], env["kw"], env["events"]
    fails = []
    _st_reset_handover(env)
    results = []
    barrier = threading.Barrier(2)

    def _racer(n):
        barrier.wait()
        try:
            results.append(("w", tx.tx_reserve(title="t2-%d" % n, **kw)))
        except tx.TxError as e:
            results.append(("err", str(e)))
        except Exception as e:  # 非预期异常即失败
            results.append(("crash", repr(e)))

    ths = [threading.Thread(target=_racer, args=(i,)) for i in range(2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    ws = [v for k, v in results if k == "w"]
    others = [v for k, v in results if k != "w"]
    if len(ws) != 1:
        fails.append("并发应恰一成功（锁互斥+单在途锚）：%r" % (results,))
    if len(others) != 1:
        fails.append("并发败者应恰一 TxError：%r" % (results,))
    if ws and ws[0] != 1586:
        fails.append("成功方应取 1586（max+1）：%r" % (ws,))
    if "abandoned" in [e.get("to_state") for e in tx.read_events(events)]:
        fails.append("预检拒单不应产生 abandoned 行（败者写行前被拒）")
    return fails


def _st_step3_abandoned(env):
    """3 注入 fail_at=spec → abandoned 封存·号不复用。"""
    tx, kw, ledger = env["tx"], env["kw"], env["ledger"]
    fails = []
    _st_reset_handover(env)
    try:
        tx.tx_reserve(title="t3", fail_at="spec", **kw)
        fails.append("注入 fail_at=spec 应抛 TxError")
    except tx.TxError:
        pass
    states = [e.get("to_state") for e in tx.read_events(env["events"])]
    if states.count("abandoned") != 1:
        fails.append("abandoned 事件应恰 1 笔")
    if "abandoned（封存·不复用）" not in ledger.read_text(encoding="utf-8"):
        fails.append("认领行应标 abandoned 封存")
    w4 = tx.tx_reserve(title="t4", **kw)
    if w4 != 1588:
        fails.append("封存号不复用：下一号应 1588（现 %r）" % w4)
    return fails


def _st_step4_resume(env):
    """4 注入 3 续跑：中断后 tx_resume 补齐（1589 abandoned 后 resume 1590）。"""
    tx, kw, events = env["tx"], env["kw"], env["events"]
    fails = []
    _st_reset_handover(env)
    try:
        tx.tx_reserve(title="t5", fail_at="handover", **kw)  # 1589 abandoned
        fails.append("注入 fail_at=handover 应抛 TxError")
    except tx.TxError:
        pass
    w5 = tx.tx_resume(1590, title="t5r", **kw)
    if w5 != 1590:
        fails.append("resume 应取 1590")
    if not any(e.get("batch") == "W1590" and e.get("to_state") == "claimed"
               for e in tx.read_events(events)):
        fails.append("resume 应补 claimed 事件")
    return fails


def _st_step5_crosscheck(env):
    """5 双保险②：在途无 claimed 事件=违例；事件层启用前（<1585）历史行不追溯。"""
    tx, ledger, events = env["tx"], env["ledger"], env["events"]
    fails = []
    led = ledger.read_text(encoding="utf-8")
    ledger.write_text(
        led.replace("abandoned（封存·不复用）", "在途（认领·未收官）", 1),
        encoding="utf-8")
    if 1587 not in tx.check_claimed_events(ledger, events):
        fails.append("交叉校验应抓到 W1587 在途缺 claimed")
    with ledger.open("a", encoding="utf-8") as fh:
        fh.write("| W1545 | 历史遗留进行中 | — | — | **进行中**（待提交） | s | t |\n")
    if 1545 in tx.check_claimed_events(ledger, events):
        fails.append("历史行 W1545（< epoch）不应误报")
    return fails


def _self_test():
    import tempfile
    fails = []
    with tempfile.TemporaryDirectory() as td:
        env = _st_env(pathlib.Path(td))
        for step in (_st_step1_happy, _st_step2_concurrent, _st_step3_abandoned,
                     _st_step4_resume, _st_step5_crosscheck):
            fails.extend(step(env))
    if fails:
        for f in fails:
            print("FAIL  %s" % f)
        return 1
    print("自测通过：锁互斥/取号 max+1/abandoned 封存号不复用/续跑/交叉校验")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--title", help="批次标题（spec 骨架与 HANDOVER 骨架用）")
    ap.add_argument("--touches", default="", help="touch 清单（逗号分隔）")
    ap.add_argument("--session", default="tx")
    ap.add_argument("--w", type=int, default=None, help="显式 W 号（必须=max+1）")
    ap.add_argument("--resume", type=int, metavar="W", help="中断续跑")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()
    try:
        if args.resume:
            w = tx_resume(args.resume, title=args.title or "未命名批",
                          touches=args.touches, session=args.session)
        else:
            if not args.title:
                ap.error("--title 必填（或 --resume/--self-test）")
            w = tx_reserve(args.w, title=args.title, touches=args.touches,
                           session=args.session)
    except TxError as e:
        print("FAIL  %s" % e)
        return 1
    print("OK    W%d 原子事务完成（认领行+spec 骨架+HANDOVER 在途+claimed 事件）" % w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
