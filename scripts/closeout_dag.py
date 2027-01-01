#!/usr/bin/env python3
"""closeout_dag.py — 收官链 DAG 编排器（重构 Phase 4·方案 §6 Phase 4·W1593）。

线性链病根：batch_closeout 的 20 步固定链把只读重活 mutation（基线 95.5s）排在
大头 gate（200.8s）之前——两者没有数据依赖（mutation 自建副本·不写主树，W1530
已审计），却因为「线性」被迫串行（W1583 基线二者合计占 74.7%）。

DAG 化的四条硬约束（方案 §6 Phase 4 行）：
  ① 只读检查并行：写步仍是严格串行链；只读步按最小依赖前移（selfref 到链首、
     pycompile 与写步并行）；gate 只依赖 sync（写完成）⇒ mutation ∥ gate 并行；
  ② 写同一文件锁串行：每节点声明 writes 作用域——静态校验「冲突 ⇒ 必有先后序」，
     运行时派发前检查运行中节点的作用域冲突（冲突则等待，不并发写）；
  ③ 资源配额/错峰：heavy 节点（mutation/gate）并发受 heavy_slots 配额约束；
     并发期 mutation 副本配额降配（MUT_JOBS 3→2）避免与 pytest -n auto 抢满 CPU；
  ④ 按状态机续跑不靠人记步骤名：--resume 读 result.json 协议
     （scripts/output/_results/<batch>/<node>.json）的 verdict=pass 判绿跳过已绿节点；
     门禁红（任一节点 fail）不追写 closeout_done 事件——状态机停在 gates_green（§7 注入 4）。

用法：
  python scripts/batch_closeout.py --spec scripts/output/_w####_spec.json --dag
  python scripts/closeout_dag.py --spec scripts/output/_w####_spec.json --list
  python scripts/closeout_dag.py --spec scripts/output/_w####_spec.json --resume
  python scripts/closeout_dag.py --self-test
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

_SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

ROOT = os.path.dirname(_SCRIPTS)

# 写作用域通配：closestatus 依赖「除自己以外的全部节点」
ALL = "*"
# dry-run 语义同旧链：只跑到 precheck（含），不落盘
DRY_NODES = ("cascade", "archive", "rebuild", "precheck")

# 新轨（modernization/**）条件节点；双轨触发清单单源=gate_registry.TRACK_CHECK_NODES（W1594）
NEW_TRACK_PREFIX = "modernization/"
# 状态机事件日志（链尾记账写作用域 token）
EVENTS_SCOPE = "scripts/output/_batch_events.jsonl"


class Node:
    """DAG 节点声明：deps=数据依赖；writes=写作用域（锁/冲突判据）；heavy=CPU 重。"""

    __slots__ = ("name", "deps", "writes", "heavy", "desc", "when")

    def __init__(self, name, deps=(), writes=(), heavy=False, desc="", when=None):
        self.name = name
        self.deps = tuple(deps)
        self.writes = tuple(writes)
        self.heavy = bool(heavy)
        self.desc = desc or name
        self.when = when


# 节点表（声明序=同层派发优先级·mutation 先于 gate ⇒ heavy_slots=1 时退化为旧链序）。
# 依赖口径：写步成严格串行链（每写步依赖前一写步及其前置只读闸）；只读步挂最小依赖；
#   gate 只依赖 sync（写完成），mutation 同依赖 sync 且互不依赖 ⇒ 二者并行（Phase 4 主收益）。
# 写作用域 token：路径前缀/`**` 通配/符号面（ledger/git-index/spec）。
_SPECS = [
    ("cascade", (), ("CHANGELOG.md", "HANDOVER.md", "TODOS.md", "AGENTS.md", "CITATION.cff",
                     "README.md", "README.en.md", "STRUCTURE.md", "site/**", "docs/**"),
     False, None, "级联落段（batch_cascade --apply）"),
    ("selfref", (), (), False, None, "CSS 变量自引用体检（只读·前移至链首与 cascade 并行）"),
    ("archive", ("cascade",), ("ledger", "CHANGELOG.md"), False, None, "腾窗（须在 precheck 之前）"),
    ("rebuild", ("archive",), ("CHANGELOG.md",), False, None, "幂等段重建（须在 precheck 之前）"),
    ("precheck", ("rebuild",), (), False, None, "台账预检（正本同号多行/行数窗口·只读）"),
    ("add", ("precheck", "selfref"), ("git-index",), False, None, "git add 本批改动"),
    ("pycompile", ("add",), (), False, None, "py_compile 语法自检（只读·与写步并行）"),
    ("backfill", ("pycompile",), ("ledger",), False, None, "台账 hash 缺口反填"),
    ("stats", ("backfill",), ("scripts/output/stats.json", "docs/**", "README.md"),
     False, None, "stats.py --w"),
    ("versions", ("stats",), ("README.md", "STRUCTURE.md", "docs/**", "CITATION.cff",
                              ".github/**", "git-index"), False, None, "版本面推进"),
    ("refreshartifacts", ("versions",), ("scripts/output/**", "site/**", "git-index"),
     False, None, "探针报告+渲染复核两态刷新"),
    ("index", ("refreshartifacts",), ("site/**", "scripts/output/**"), False, None, "搜索索引+文档索引"),
    ("entrymap", ("index",), ("docs/**", "scripts/output/**", "git-index"), False, None, "入口索引重生"),
    ("csp", ("entrymap",), ("site/**", "git-index"), False, None, "generate_csp（最后改文件的写步）"),
    ("cspcheck", ("csp",), (), False, None, "CSP 零漂移校验（只读）"),
    ("docnums", ("csp",), (), False, None, "文案数字↔证据件对表闸（只读·读最终产物）"),
    ("regsurface", ("entrymap",), (), False, None, "登记面一致性闸（七项·只读）"),
    ("sync", ("cspcheck", "docnums", "regsurface"), ("spec", "git-index", "scripts/output/**"),
     False, None, "链后补位 chain_sync（须在 gate 之前）"),
    ("mutation", ("sync",), (), True, None, "判据变异规格自证（只读·重 CPU·不写主树）"),
    ("invariants", (), (), False, lambda tracks: "new" in tracks,
     "modernization 不变量（新轨条件节点·旧轨不激活）"),
    ("gate", ("sync",), ("scripts/output/**", "site/rss.xml"), True, None,
     "真全量门禁 pre_push_gate（只依赖写完成·与 mutation 并行）"),
    ("sync2", ("gate",), ("spec", "git-index", "scripts/output/**"), False, None,
     "gate 后补收 chain_sync"),
    ("closestatus", (ALL,), ("ledger", "HANDOVER.md", "CHANGELOG.md", "site/rss.xml", "git-index"),
     False, None, "收官三处翻转（全部内容节点绿之后·门禁未全绿不得翻面）"),
    ("finalize", ("closestatus",), ("spec", "git-index", "scripts/output/**", EVENTS_SCOPE), False, None,
     "链尾记账：closeout_done 事件+补登记+补暂存（seal 之前·spec 定稿）"),
    ("seal", ("finalize",), ("scripts/output/**"), False, None,
     "链尾封印：差集⊆翻面白名单 + docs 档复核 → 在最终暂存树上铸令牌"),
]
# 链尾节点（W1596）：不进 closestatus 的 ALL 依赖（否则成环）；seal 必须是最后一个写者。
_TAIL = ("finalize", "seal")

# seal 差集白名单：gate 绿之后、seal 之前**允许**变化的翻面内容面（closestatus/sync2/finalize 的合法写入）；
# verify 自身声明的写盘面由 verify_write_paths() 从 _STRICT_GATES.writes 单源派生（W1597/E-343），
# 自记录面（anchor_excluded）不计差集。此外任何路径在 gate 后变化 ⇒ 不铸令牌（fail-closed）。
SEAL_DELTA_ALLOW = (
    "docs/00-导读/W批次编号对账表.md",   # 台账状态列/hash 翻面
    "HANDOVER.md",                      # 在途清零
    "CHANGELOG.md",                     # 现役段状态行翻转
    "site/rss.xml",                     # closestatus 联动 gen_rss
)


def verify_write_paths():
    """verify_delivery 声明的合法写盘面（单源·_STRICT_GATES.writes）。

    W1597 实证根因（E-343）：closestatus 翻转后必须跑 `verify_delivery.py --scope docs`
    复核（安全边界③），第 49 槽「朱砂实底」在页面 sha 变化时会重写增量缓存
    scripts/output/_vermilion_solid_cache.json（verify_delivery 该槽 writes 声明），
    ⇒ gate 快照之后的差集含该文件。W1596 的 SEAL_DELTA_ALLOW 只列了 4 个翻面件，
    漏了 verify 自身声明的写盘面 ⇒ seal 误拒不铸令牌。从 writes 声明派生而非手抄路径，
    两侧永不漂移；白名单外任何内容件变化仍 fail-closed。
    """
    from verify_delivery import _STRICT_GATES
    return tuple(p for g in _STRICT_GATES for p in (g.writes or ()))


def seal_delta_allow(spec_rel="", allow=SEAL_DELTA_ALLOW):
    """seal 差集允许面单源：翻面白名单 + verify 声明写盘面 + 本批 spec。"""
    return set(allow) | set(verify_write_paths()) | ({spec_rel} if spec_rel else set())


def node_names():
    return [s[0] for s in _SPECS]


NODE_NAMES = node_names()


def build_nodes():
    """节点表（声明序 OrderedDict 语义·Python 3.7+ dict 保序）。

    ALL 依赖 = 全部**非链尾**节点：closestatus 收束所有内容节点；finalize/seal 在其后成尾链。
    """
    nodes = {}
    for name, deps, writes, heavy, when, desc in _SPECS:
        real = (tuple(n for n in NODE_NAMES if n != name and n not in _TAIL)
                if ALL in deps else tuple(deps))
        nodes[name] = Node(name, real, writes, heavy, desc, when)
    return nodes


def _scope_overlap(a, b):
    """两写作用域集合是否相交（token 相等，或 `x/**` 前缀通配命中）。"""
    sa, sb = set(a), set(b)
    if sa & sb:
        return True
    for x in sa:
        for y in sb:
            if x.endswith("/**") and (y == x[:-3] or y.startswith(x[:-2])):
                return True
            if y.endswith("/**") and (x == y[:-3] or x.startswith(y[:-2])):
                return True
    return False


def topo_order(nodes):
    """Kahn 拓扑排序（同批就绪按声明序稳定）；有环返回 None。"""
    names = list(nodes)
    indeg = {}
    for n in names:
        indeg[n] = sum(1 for d in nodes[n].deps if d in nodes)
    ready = [n for n in names if indeg[n] == 0]
    out = []
    while ready:
        n = ready.pop(0)
        out.append(n)
        for m in names:
            if n in nodes[m].deps:
                indeg[m] -= 1
                if indeg[m] == 0:
                    ready.append(m)
        ready.sort(key=names.index)
    return out if len(out) == len(names) else None


def topo_layers(nodes):
    """节点层号（最长路径分层）——同层无依赖即并行候选。"""
    layer = {}
    for n in topo_order(nodes) or []:
        deps = [d for d in nodes[n].deps if d in layer]
        layer[n] = 0 if not deps else 1 + max(layer[d] for d in deps)
    return layer


def _closure(nodes):
    """name → 传递依赖集合（验证写冲突先后序用）。"""
    out = {}
    for n in topo_order(nodes) or []:
        acc = set()
        for d in nodes[n].deps:
            if d in nodes:
                acc.add(d)
                acc |= out.get(d, set())
        out[n] = acc
    return out


def validate_graph(nodes):
    """图合法性：未知依赖 / 有环（任一即返回错误串）。

    写作用域重叠**不算错误**——无序重叠由运行时写锁串行（write_conflicts 可查清单）；
    只有「必须并发写同一文件」才不可能，而那在依赖建模层面即被本函数之外的语义拒绝。
    """
    errs = []
    for n, nd in nodes.items():
        for d in nd.deps:
            if d not in nodes:
                errs.append("未知依赖：%s → %s" % (n, d))
    if topo_order(nodes) is None:
        errs.append("存在环（拓扑排序失败）")
    return errs


def write_conflicts(nodes):
    """无依赖先后序但写作用域重叠的节点对（运行时由写锁串行·供 --list 审计）。"""
    order = topo_order(nodes)
    if order is None:
        return []
    closure = _closure(nodes)
    out = []
    names = list(nodes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if a in closure.get(b, set()) or b in closure.get(a, set()):
                continue
            if _scope_overlap(nodes[a].writes, nodes[b].writes):
                out.append((a, b))
    return out


def inactive_nodes(nodes, tracks):
    """条件节点未激活集（invariants：仅新轨改动激活）。"""
    return {n for n, nd in nodes.items() if nd.when is not None and not nd.when(tracks)}


# ---------------------------------------------------------------- 双轨触发（§7-8）

def classify_tracks(paths):
    """登记面路径 → 触及轨道集合：old（默认）/ new（modernization/**）。"""
    tracks = set()
    for p in paths or ():
        rel = str(p).replace("\\", "/").strip()
        if rel.startswith("./"):
            rel = rel[2:]
        if not rel:
            continue
        tracks.add("new" if rel.startswith(NEW_TRACK_PREFIX) else "old")
    return tracks


def required_checks(tracks):
    """给定触及轨道 → 必有检查节点名（单源=gate_registry.TRACK_CHECK_NODES·W1594）。"""
    from gate_registry import TRACK_CHECK_NODES
    out = []
    for t in sorted(tracks):
        for c in TRACK_CHECK_NODES.get(t, ()):
            if c not in out:
                out.append(c)
    return out


def tracks_for_spec(spec_path):
    """spec.file_index_rows 第一列路径 → 轨道集合（缺 spec/空 ⇒ 按旧轨）。"""
    if not spec_path or not os.path.isfile(spec_path):
        return {"old"}
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    paths = []
    for row in spec.get("file_index_rows") or []:
        cells = [c.strip() for c in str(row).strip().strip("|").split("|")]
        if cells and cells[0] and cells[0] != "文件":
            paths.append(cells[0])
    tracks = classify_tracks(paths)
    return tracks or {"old"}


# ---------------------------------------------------------------- 调度器

def _call_node(name, runner, ctx, probe):
    """执行一个节点（worker 线程）：返回 {ok, err, elapsed, before, after}。"""
    before = probe() if probe else None
    t0 = time.monotonic()
    ok, err = True, ""
    try:
        ok = bool(runner(ctx))
    except Exception as exc:  # noqa: BLE001 — 节点异常按红处理（fail-closed）
        ok, err = False, "%s: %s" % (type(exc).__name__, exc)
    elapsed = time.monotonic() - t0
    after = probe() if probe else None
    return {"ok": ok, "err": err, "elapsed": elapsed, "before": before, "after": after}


def _after_done(nodes, name, res, state, heavy_running):
    """完成回收：更新状态与 heavy 配额（主线程调用；on_done 回调由 run_graph 按窗口决定时机）。"""
    if nodes[name].heavy:
        heavy_running.discard(name)
    state[name] = "pass" if res["ok"] else "fail"


def _can_start(nodes, name, state, running, heavy_running, heavy_slots):
    """就绪判据：依赖全绿/跳过 + heavy 配额余量 + 运行中节点写作用域无冲突。"""
    nd = nodes[name]
    if state[name] != "pending":
        return False
    if not all(state[d] in ("pass", "skip", "skipped_green") for d in nd.deps):
        return False
    if nd.heavy and len(heavy_running) >= heavy_slots:
        return False
    return not any(_scope_overlap(nd.writes, nodes[o].writes) for o in running.values())


def _submit_node(ex, nodes, name, runners, state, running, heavy_running, probe, on_before_start):
    """派发一个节点（主线程）：before 钩子 → 入池 → 状态/配额记账。"""
    nd = nodes[name]
    if on_before_start:
        on_before_start(name)
    ctx = {"name": name, "heavy_peers": len(heavy_running) if nd.heavy else 0,
           "heavy_running": frozenset(heavy_running)}
    running[ex.submit(_call_node, name, runners[name], ctx, probe)] = name
    state[name] = "running"
    if nd.heavy:
        heavy_running.add(name)


def _dispatch(ex, nodes, names, runners, state, running, heavy_running,
              heavy_slots, max_workers, probe, on_before_start, failed):
    """尽量派发就绪节点（失败期间不派新节点·fail-fast）。"""
    while failed is None and len(running) < max(1, int(max_workers)):
        nxt = next((x for x in names
                    if _can_start(nodes, x, state, running, heavy_running, heavy_slots)), None)
        if nxt is None:
            break
        _submit_node(ex, nodes, nxt, runners, state, running, heavy_running, probe, on_before_start)


def run_graph(nodes, runners, *, resume_green=(), inactive=(), max_workers=4,
              heavy_slots=2, probe=None, on_before_start=None, on_done=None,
              defer_while=()):
    """按依赖 DAG 调度节点（fail-fast / 写作用域锁 / heavy 配额 / 状态续跑跳过）。

    defer_while：这些节点（如 gate）运行期间，其它节点完成后的 on_done 回调延后到窗口关闭后
    按完成序补发——W1593 实跑根因：gate 内 verify 的「仓库面零变化」纯读前提哨会把编排器
    自身 result.json 落盘（mutation 在 gate 运行中完成 ⇒ 新文件出现在 git status）判成未声明
    变化 ⇒ 编排器写盘必须避开该窗口（窗口关闭后立即补发，不丢结果）。

    返回 {"states","failed","order","durations","wall","ok","skipped_green","skipped"}。
    states 取值：pending / running / pass / fail / skip（条件未激活）/ skipped_green（续跑判绿）。
    """
    errs = validate_graph(nodes)
    if errs:
        raise ValueError("DAG 非法：%s" % "；".join(errs))
    names = list(nodes)
    state = {}
    for n in names:
        if n in resume_green:
            state[n] = "skipped_green"
        elif n in inactive:
            state[n] = "skip"
        else:
            state[n] = "pending"
    running = {}
    heavy_running = set()
    deferred = []
    defer_set = set(defer_while)
    durations = {}
    order = []
    failed = None
    t_wall = time.monotonic()

    def _flush():
        while deferred:
            n, r = deferred.pop(0)
            if on_done:
                on_done(n, r)

    ex = ThreadPoolExecutor(max_workers=max(1, int(max_workers)), thread_name_prefix="dag")
    try:
        while True:
            _dispatch(ex, nodes, names, runners, state, running, heavy_running,
                      heavy_slots, max_workers, probe, on_before_start, failed)
            if not running:
                break
            done, _ = wait(list(running), return_when=FIRST_COMPLETED)
            for fut in done:
                name = running.pop(fut)
                res = fut.result()
                durations[name] = res["elapsed"]
                order.append(name)
                _after_done(nodes, name, res, state, heavy_running)
                if not res["ok"] and failed is None:
                    failed = name
                if not on_done:
                    continue
                if name not in defer_set and (defer_set & set(running.values())):
                    deferred.append((name, res))       # 敏感窗口内：延后落盘
                else:
                    on_done(name, res)
            if deferred and not (defer_set & set(running.values())):
                _flush()
    finally:
        ex.shutdown(wait=True)
    ok = failed is None and all(s in ("pass", "skip", "skipped_green") for s in state.values())
    return {"states": state, "failed": failed, "order": order, "durations": durations,
            "wall": time.monotonic() - t_wall, "ok": ok,
            "skipped_green": [n for n in names if state[n] == "skipped_green"],
            "skipped": [n for n in names if state[n] == "skip"]}


# ---------------------------------------------------------------- 续跑判绿 / 零泄漏断言

def green_from_results(batch, root=None):
    """按 result.json 协议（_results/<batch>/<node>.json）判绿集——状态机续跑判据。"""
    import batch_result
    recs = batch_result.read_results(batch, root or ROOT)
    return {n for n, r in recs.items() if n in NODE_NAMES and r.get("verdict") == "pass"}


def green_result_rels(batch, green, root=None):
    """续跑判绿节点的 result.json 相对路径（实存才列）——续跑须并入链内产物面（防越界拦）。"""
    base = os.path.join(root or ROOT, "scripts", "output", "_results", batch)
    out = []
    for n in sorted(green):
        if os.path.isfile(os.path.join(base, "%s.json" % n)):
            out.append("scripts/output/_results/%s/%s.json" % (batch, n))
    return out


def mutation_postcheck(root=None):
    """§7 注入 12 事后断言：mutation 一次性副本零泄漏主树（空串=干净）。"""
    root = os.path.abspath(root or ROOT)
    left = sorted(glob.glob(os.path.join(os.path.dirname(root), "xiyouji-mut-s*")))
    if left:
        return "副本目录残留：%s" % "、".join(os.path.basename(p) for p in left)
    r = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    stale = [ln.split(" ", 1)[1] for ln in (r.stdout or "").splitlines()
             if ln.startswith("worktree ") and "xiyouji-mut" in ln]
    if stale:
        return "worktree 管理面残留：%s" % "；".join(stale)
    return ""


def mutation_guard(ok, root=None):
    """mutation 收尾守卫：测试台 rc=0 且副本零泄漏才算过；返回 (ok, 违例说明)。"""
    if not ok:
        return False, ""
    msg = mutation_postcheck(root)
    return (False, msg) if msg else (True, "")


def closeout_event_allowed(out, a):
    """§7 注入 4：门禁红不得进入下一状态——全绿且非 skip-gate/dry 才追写 closeout_done。"""
    if getattr(a, "dry_run", False) or getattr(a, "skip_gate", False):
        return False
    return out.get("failed") is None and bool(out.get("ok"))


def record_closeout_done(batch, a, tracks):
    """全绿收尾：状态机 gates_green → closeout_done（幂等·越态不写·红路径不调用）。"""
    import batch_events as be
    prev = be.current_state(batch)
    if prev == "closeout_done":
        print("[dag] 状态机已在 closeout_done ⇒ 幂等跳过事件追写")
        return True
    if prev != "gates_green":
        print("[dag] WARN 当前态=%s ≠ gates_green ⇒ 不追写 closeout_done（防越态）" % prev)
        return False
    ev = be.append_event(batch, "closeout_done", evidence={
        "closeout_artifacts": "scripts/output/_%s_step_artifacts.json" % batch.lower(),
        "verify_log": "scripts/output/_results/%s/gate.json" % batch,
        "runner": "closeout_dag（DAG 编排器）", "tracks": sorted(tracks)}, note="DAG 节点全绿+closestatus 完成")
    print("[dag] 状态机事件已追写：%s → %s" % (ev.get("from_state"), ev.get("to_state")))
    return True


# ---------------------------------------------------------------- 链尾封印（W1596·作者拍板 (a)）

def _git_out(*args):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout or "", r.stderr or ""


def gate_index_rel(batch):
    return "scripts/output/_results/%s/gate.index" % batch


def node_result_rel(batch, node):
    """节点 result.json 协议件路径（与 batch_result.write_result 同口径·`_results/<批>/<节点>.json`）。"""
    return "scripts/output/_results/%s/%s.json" % (batch, node)


def seal_result_rel(batch):
    return node_result_rel(batch, "seal")


def snapshot_index(batch):
    """gate 绿后（sync2 起跑前）对暂存态拍快照——seal 差集的基线（自记录面·不进锚）。"""
    rc, out, err = _git_out("ls-files", "--stage")
    if rc != 0:
        print("[dag] FAIL gate 快照失败（ls-files rc=%d）%s" % (rc, err[:120]))
        return ""
    rel = gate_index_rel(batch)
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    return rel


def _index_map(text):
    """`git ls-files --stage` 文本 → {path: "mode blob"}。"""
    out = {}
    for ln in (text or "").splitlines():
        if not ln.strip():
            continue
        meta, _, path = ln.partition("\t")
        parts = meta.split()
        if len(parts) < 3 or not path:
            continue
        rel = path.replace("\\", "/")
        # 同路径多 stage（冲突态）取首条即可——收官链不应出现冲突态
        out.setdefault(rel, "%s %s" % (parts[0], parts[1]))
    return out


def index_delta_outside(base_text, now_text, allow=SEAL_DELTA_ALLOW, spec_rel=""):
    """gate 快照 vs 当前暂存态：白名单与自记录面之外的变更路径（空=可封印）。

    纯函数供单测。allow=允许变化的内容面；spec_rel=本批 spec（sync2/finalize 补登记合法改写）。
    """
    from check_gate_fingerprint import anchor_excluded
    base, now = _index_map(base_text), _index_map(now_text)
    delta = {p for p in set(base) | set(now) if base.get(p) != now.get(p)}
    allowed = seal_delta_allow(spec_rel, allow)
    return sorted(p for p in delta if p not in allowed and not anchor_excluded(p))


def _receipt_matches_gate_result(run, batch):
    """gate 收据 ↔ gate 节点 result.json 对拍（两件由不同组件在同一时刻写出·防陈旧/手造收据）。"""
    import batch_result
    from check_gate_fingerprint import valid_receipt
    if not valid_receipt(run):
        return "gate 收据缺失或无效（valid_receipt 判据）"
    recs = batch_result.read_results(batch, ROOT)
    g = recs.get("gate") or {}
    if g.get("verdict") != "pass":
        return "gate 节点 result.json 非 pass（%r）" % g.get("verdict")
    return ""


def seal_node(a, batch, bc, *, verify_cmd=None, receipt=None):
    """链尾封印：在**最终暂存树**上铸令牌（全量 gate 已在翻面前跑过·收据沿用其 run）。

    判据（任一不满足 ⇒ 不铸令牌·fail-closed）：
      ① 差集 ⊆ 白名单：gate 快照之后只有 closestatus 翻面件/本批 spec/自记录面变化；
      ② docs 档复核绿：翻面件（台账/HANDOVER/CHANGELOG/rss）经 verify --scope docs 重验；
      ③ gate 收据有效且与 gate 节点 result.json 对拍一致。
    收据增 post_gate 元数据（差集清单+复核结论）供审计；校验方不强制（独立全量跑的令牌更强）。
    verify_cmd/receipt 可注入（单测）；缺省读仓内令牌文件的 run 块。
    """
    if getattr(a, "skip_gate", False):
        print("[seal] NOTE --skip-gate ⇒ 不铸令牌（门禁未跑·提交前须单跑 pre_push_gate）")
        return True
    import pre_push_gate as ppg
    from check_gate_fingerprint import anchor_excluded
    base_path = os.path.join(ROOT, gate_index_rel(batch))
    if not os.path.isfile(base_path):
        print("[seal] FAIL 缺 gate 快照 %s（sync2 起跑前应拍）⇒ 不铸令牌" % gate_index_rel(batch))
        return False
    with open(base_path, encoding="utf-8") as fh:
        base_text = fh.read()
    rc, now_text, err = _git_out("ls-files", "--stage")
    if rc != 0:
        print("[seal] FAIL ls-files rc=%d ⇒ 不铸令牌" % rc)
        return False
    spec_rel = getattr(a, "spec", None) or ""
    spec_rel = os.path.relpath(spec_rel, ROOT).replace("\\", "/") if spec_rel else ""
    base_map, now_map = _index_map(base_text), _index_map(now_text)
    viol = sorted(p for p in set(base_map) | set(now_map)
                  if base_map.get(p) != now_map.get(p)
                  and p not in seal_delta_allow(spec_rel)
                  and not anchor_excluded(p))
    if viol:
        print("[seal] FAIL gate 后白名单外变更 %d 件 ⇒ 不铸令牌：%s" % (len(viol), viol[:6]))
        return False
    delta_all = sorted(p for p in set(base_map) | set(now_map) if base_map.get(p) != now_map.get(p))
    if verify_cmd is None:
        verify_cmd = [sys.executable, os.path.join("scripts", "verify_delivery.py"), "--scope", "docs"]
    r = subprocess.run(verify_cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    tail = [ln for ln in (r.stdout or "").splitlines() if ln.strip()][-3:]
    print("[seal] docs 档复核：%s" % (" | ".join(tail) if tail else "(无输出)"))
    if r.returncode != 0:
        print("[seal] FAIL docs 档复核 rc=%d ⇒ 不铸令牌" % r.returncode)
        return False
    if receipt is None:
        import json as _json
        tok_path = os.path.join(ROOT, "scripts", "output", "_prepush_gate_fingerprint.json")
        try:
            with open(tok_path, encoding="utf-8") as fh:
                tok = _json.load(fh)
            receipt = tok.get("run")
            # 收据必须出自**本批**的 gate 运行（令牌 spec_rel 指向本批 spec）——防 --resume/陈旧令牌借用
            if str(tok.get("spec_rel") or "").replace("\\", "/").lower() != (
                    "scripts/output/_w%s_spec.json" % str(batch).lower().lstrip("w")):
                print("[seal] FAIL 令牌 spec_rel=%r 不指向本批 spec ⇒ 收据非本批 gate 运行" % tok.get("spec_rel"))
                return False
        except (OSError, ValueError):
            receipt = None
    why = _receipt_matches_gate_result(receipt, batch)
    if why:
        print("[seal] FAIL %s ⇒ 不铸令牌" % why)
        return False
    full = dict(receipt, post_gate={
        "delta": delta_all, "docs_verify": "PASS",
        "baseline": gate_index_rel(batch)})
    ok = ppg.write_fingerprint(full)
    print("[seal] %s（差集 %d 件全在白名单·docs 复核绿·收据沿用 gate 全量 run）"
          % ("令牌已在最终暂存树铸成" if ok else "令牌铸写失败", len(delta_all)))
    return bool(ok)


def stage_seal_outputs(batch):
    """seal 之后落盘的自记录面补暂存（本批结果目录全部 + 令牌 + 步产物）——spec 已在 finalize 定稿。

    W1596 四跑实证：`finalize.json` 在 finalize 自己的 chain_sync **之后**才落盘（on_done 写 result）
    ⇒ 无人登记/补暂存 ⇒ 以本批结果目录整体为补暂存面（已在索引里的重复 add 是空操作）。
    """
    res_dir = os.path.join(ROOT, "scripts/output/_results", batch)
    abspaths = [p for p in sorted(glob.glob(os.path.join(res_dir, "*"))) if os.path.isfile(p)]
    abspaths += [os.path.join(ROOT, "scripts/output/_prepush_gate_fingerprint.json"),
                 os.path.join(ROOT, "scripts/output/_%s_step_artifacts.json" % str(batch).lower())]
    paths = [os.path.relpath(p, ROOT).replace("\\", "/") for p in abspaths if os.path.isfile(p)]
    if not paths:
        return True
    # W1596（E-339）：外部只读 git 抢锁 ⇒ 有界等锁
    from utils.git_lock import add_with_lock_wait

    def _run2(args):
        rc, out, err = _git_out(*args[1:])
        return rc, out + err
    rc, _out = add_with_lock_wait(_run2, paths, log=print)
    if rc != 0:
        print("[seal] FAIL 自记录面补暂存失败（rc=%d）%s" % (rc, _out.strip()[-120:]))
        return False
    print("[seal] 自记录面已暂存 %d 件（本批结果目录全部 + 令牌 + 步产物）" % len(paths))
    return True


def finalize_node(a, batch, bc, out, tracks):
    """链尾记账（seal 之前）：closeout_done 事件 + 预登记链尾产物 + 补登记/补暂存 ⇒ spec 定稿。

    预登记含 finalize 自己的 result.json——它在下方的 chain_sync **之后**才由 on_done 落盘，
    不预登记就会成为「无人登记的协议件」（W1596 四跑实证）；seal 侧 stage_seal_outputs 负责补暂存。
    """
    if closeout_event_allowed(out, a):
        record_closeout_done(batch, a, tracks)
    spec_path = getattr(a, "spec", None)
    if spec_path and os.path.isfile(spec_path):
        with open(spec_path, encoding="utf-8") as fh:
            spec = json.load(fh)
        rows = spec.setdefault("file_index_rows", [])
        for rel in (node_result_rel(batch, "finalize"), seal_result_rel(batch), gate_index_rel(batch)):
            if not any(str(r).strip().strip("|").split("|")[0].strip() == rel for r in rows):
                rows.append("| %s | %s | seal 节点产物（预登记·W1596） |" % (rel, batch))
        with open(spec_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(spec, fh, ensure_ascii=False, indent=2)
    rc = _finalize_sync(a, batch, strict=True)
    if rc:
        print("[finalize] FAIL chain_sync rc=%d（越界脏件未处置）" % rc)
        return False
    return True


# ---------------------------------------------------------------- 真实收官驱动

class _RunState:
    """一次 DAG 收官的计量与落盘面（step_artifacts + result.json 协议）。"""

    def __init__(self, a, batch, bc, tracks):
        self.a = a
        self.batch = batch
        self.bc = bc
        self.tracks = sorted(tracks)
        self.step_arts = {}
        self.step_times = {}
        self.result_rels = []

    def before_start(self, name):
        if self.a.dry_run:
            return
        if name in ("sync", "gate"):
            self.bc._dump_step_artifacts(self.batch, self.step_arts, self.step_times)
        if name == "sync2":
            # W1596：gate 刚绿、任何翻面之前对暂存态拍快照——seal 差集基线（sync2 只依赖 gate）
            rel = snapshot_index(self.batch)
            if rel:
                self.a._chain_artifacts.add(rel)

    def on_done(self, name, res):
        import batch_result
        arts = set()
        if res["before"] is not None and res["after"] is not None:
            arts = set(res["after"]) - set(res["before"])
        self.step_arts[name] = sorted(arts)
        self.step_times[name] = round(res["elapsed"], 1)
        if self.a.dry_run:          # dry 不落盘（不写 result.json / 不计链内产物）
            print("[dag] %s %-16s %6.1fs（dry）" % ("PASS" if res["ok"] else "FAIL", name, res["elapsed"]))
            return
        chain = self.a._chain_artifacts
        chain |= arts
        rel = self._write_result(name, res, batch_result)
        if rel:
            chain.add(rel)
            self.result_rels.append(rel)
        print("[dag] %s %-16s %6.1fs%s"
              % ("PASS" if res["ok"] else "FAIL", name, res["elapsed"],
                 ("  :: " + res["err"][:200]) if res["err"] else ""))

    def _write_result(self, name, res, batch_result):
        try:
            p = batch_result.write_result(
                self.batch, name, "pass" if res["ok"] else "fail",
                exit_code=0 if res["ok"] else 1, mutations=[], writes=self.step_arts[name],
                duration_ms=int(res["elapsed"] * 1000), root=ROOT,
                env={"dag": True, "tracks": self.tracks, "err": (res["err"] or "")[:200]})
            return os.path.relpath(str(p), ROOT).replace("\\", "/")
        except OSError as exc:
            print("[dag] WARN result.json 落盘失败 %s：%s" % (name, exc))
            return ""


def _run_invariants():
    """新轨条件节点：modernization/tools/check_invariants.py（方案 §2-7 双轨检查都跑）。"""
    tool = os.path.join(ROOT, "modernization", "tools", "check_invariants.py")
    if not os.path.isfile(tool):
        print("[invariants] 判据缺失 ⇒ fail-closed")
        return False
    r = subprocess.run([sys.executable, tool, "--root", "."], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    tail = [ln for ln in (r.stdout or "").splitlines() if ln.strip()][-3:]
    print("[invariants] " + ("\n[invariants] ".join(tail) if tail else "(无输出)"))
    return r.returncode == 0


def _mutation_node(a, batch, ctx, bc):
    """mutation 节点：并发期降配 MUT_JOBS 3→2（资源配额/错峰）+ 副本零泄漏断言。"""
    prior = os.environ.get("MUT_JOBS")
    demoted = bool(ctx.get("heavy_peers"))
    if demoted:
        os.environ["MUT_JOBS"] = "2"
        print("[dag] mutation 与 heavy 并发（%s）⇒ MUT_JOBS 配额降为 2（错峰）" % sorted(ctx.get("heavy_running")))
    try:
        ok = bc.STEP_RUNNERS["mutation"](a, batch)
    finally:
        if demoted:
            if prior is None:
                os.environ.pop("MUT_JOBS", None)
            else:
                os.environ["MUT_JOBS"] = prior
    ok2, msg = mutation_guard(ok)
    if msg:
        print("[dag] FAIL mutation 副本零泄漏断言红：%s" % msg)
    elif ok2:
        print("[dag] mutation 副本零泄漏断言通过（无 xiyouji-mut-s* 残留）")
    return ok2


def _step_runner(bc, name, a, batch):
    def _run(_ctx):
        return bc.STEP_RUNNERS[name](a, batch)
    return _run


def _make_runners(a, batch, bc):
    fixed = {
        "invariants": lambda _ctx: _run_invariants(),
        "sync2": lambda _ctx: bc._step_sync(a, batch),
        "closestatus": lambda _ctx: bc._step_closestatus(a, batch),
        "mutation": lambda ctx: _mutation_node(a, batch, ctx, bc),
        # finalize/seal 只在全部内容节点绿后才被派发（fail-fast）⇒ 此处 ok 恒真
        "finalize": lambda _ctx: finalize_node(a, batch, bc, {"failed": None, "ok": True}, tracks_for_spec(a.spec)),
        "seal": lambda _ctx: seal_node(a, batch, bc),
    }
    return {n: (fixed[n] if n in fixed else _step_runner(bc, n, a, batch)) for n in NODE_NAMES}


def _normalize_args(a):
    a.spec = getattr(a, "spec", None)
    a.paths = list(getattr(a, "paths", None) or [])
    a.dry_run = bool(getattr(a, "dry_run", False))
    a.skip_gate = bool(getattr(a, "skip_gate", False))
    a.resume = bool(getattr(a, "resume", False))
    a.resume_from = getattr(a, "resume_from", "") or ""
    a.max_workers = max(1, int(getattr(a, "max_workers", 4) or 4))
    a.heavy_slots = max(1, int(getattr(a, "heavy_slots", 2) or 2))
    a._chain_artifacts = set()


def _resolve_batch(a):
    batch = getattr(a, "batch", None)
    spec = getattr(a, "spec", None)
    if not batch and spec and os.path.isfile(spec):
        with open(spec, encoding="utf-8") as fh:
            batch = json.load(fh).get("batch")
    return str(batch) if batch else ""


def _resume_green(a, nodes, bc):
    """续跑判绿集：(green, err)。--resume=result.json 协议（不记步名）；--resume-from=旧接口。"""
    if a.resume:
        green = green_from_results(a.batch, ROOT) & set(nodes)
        print("[dag] --resume：result.json 判绿 %d 节点（%s）" % (len(green), "、".join(sorted(green)) or "无"))
        return green, ""
    if not a.resume_from:
        return set(), ""
    seq = bc.step_order()
    if a.resume_from not in seq:
        return set(), "未知 --resume-from 步名 %r（可用：%s）" % (a.resume_from, "、".join(seq))
    print("[dag] --resume-from %s ⇒ 线性序前 %d 步视作已绿（旧接口兼容）" % (a.resume_from, seq.index(a.resume_from)))
    return set(seq[:seq.index(a.resume_from)]), ""


def _finalize_sync(a, batch, strict=False):
    """收官补登记+补暂存（sync2 之后新落的 result.json/事件日志/翻面件）。

    W1596 起作为 DAG `finalize` 节点在 seal **之前**执行 ⇒ spec 在铸令牌前定稿；
    strict=True 时 chain_sync 红即返回 rc（节点 fail-closed），否则只 WARN（旧语义）。
    """
    import chain_sync
    spec_path = getattr(a, "spec", None)
    if not spec_path or not os.path.isfile(spec_path):
        return 1 if strict else 0
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    arts = set(getattr(a, "_chain_artifacts", None) or ())
    arts.add("scripts/output/_%s_step_artifacts.json" % batch.lower())
    arts.add(EVENTS_SCOPE)
    arts.add(gate_index_rel(batch))
    spec["chain_artifacts"] = sorted(set(spec.get("chain_artifacts") or ()) | arts)
    with open(spec_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=2)
    rc = chain_sync.main(["--spec", spec_path, "--apply"])
    if rc != 0 and not strict:
        print("[dag] WARN 收尾补登记 chain_sync rc=%d（检查越界脏件）" % rc)
    return rc


def _finish_run(a, batch, bc, state, out, tracks):
    failed = out["failed"]
    if a.dry_run:
        print("[dry-run] DAG 预检%s（未落盘·%.1fs）"
              % ("通过" if out["ok"] else "失败@" + str(failed), out["wall"]))
        return 0 if out["ok"] else 1
    bc._dump_step_artifacts(batch, state.step_arts, state.step_times)
    total = sum(state.step_times.values())
    print("[closeout] 计时汇总（DAG）：%s ｜ 节点合计 %.1fs ｜ 墙钟 %.1fs ｜ 并行重叠 %.1fs"
          % (bc._fmt_step_times(state.step_times, bc.step_order() + ["sync2", "finalize", "seal"]),
             total, out["wall"], max(0.0, total - out["wall"])))
    if failed is not None:
        print("[closeout] FAIL 步 %s（DAG）⇒ 修复后 --resume 按 result.json 协议续跑（已绿节点自动跳过）"
              % failed)
        return 1
    # W1596：closeout_done 事件与补登记已前移至 finalize 节点；seal 之后只剩自记录面补暂存
    if not stage_seal_outputs(batch):
        return 1
    print("---- 收官链完成（DAG）：%d 节点全绿 → closestatus → finalize → seal（令牌锚=最终暂存树）----"
          % len(out["states"]))
    return 0


def run_closeout(a):
    """真实收官驱动（batch_closeout --dag / closeout_dag CLI 共用入口）。"""
    import batch_closeout as bc
    batch = _resolve_batch(a)
    if not batch:
        print("[dag] FAIL 缺 batch（--batch 或 spec.batch）")
        return 2
    _normalize_args(a)
    a.batch = batch
    tracks = tracks_for_spec(a.spec)
    nodes = build_nodes()
    errs = validate_graph(nodes)
    if errs:
        for e in errs:
            print("[dag] FAIL 图非法：%s" % e)
        return 2
    green, err = _resume_green(a, nodes, bc)
    if err:
        print("[dag] FAIL " + err)
        return 2
    if a.dry_run:
        nodes = {n: nd for n, nd in nodes.items() if n in DRY_NODES}
        green = set()
    elif (a.resume or a.resume_from) and green:
        bc._inject_resume_artifacts(a)
        if not a.resume_from:
            a.resume_from = "resume"
    if green and not a.dry_run:
        a._chain_artifacts |= set(green_result_rels(batch, green))
    inactive = inactive_nodes(nodes, tracks)
    state = _RunState(a, batch, bc, tracks)
    print("[dag] 收官 DAG 启动：%s｜%d 节点｜轨道=%s｜并行上限=%d｜heavy 配额=%d"
          % (batch, len(nodes), "、".join(sorted(tracks)), a.max_workers, a.heavy_slots))
    out = run_graph(nodes, _make_runners(a, batch, bc), resume_green=green, inactive=inactive,
                    max_workers=a.max_workers, heavy_slots=a.heavy_slots,
                    probe=lambda: bc._status_paths(),
                    on_before_start=state.before_start, on_done=state.on_done,
                    defer_while=("gate",))
    if out["skipped_green"]:
        print("[dag] 续跑判绿跳过：%s" % "、".join(out["skipped_green"]))
    if out["skipped"]:
        print("[dag] 条件节点未激活（轨道=%s）：%s" % ("、".join(sorted(tracks)), "、".join(out["skipped"])))
    return _finish_run(a, batch, bc, state, out, tracks)


# ---------------------------------------------------------------- 计划视图 / CLI

def format_plan(nodes=None):
    """DAG 分层计划（人读视图·--list）。"""
    nodes = nodes or build_nodes()
    layer = topo_layers(nodes)
    lines = ["[closeout-dag] %d 节点 / %d 层（同层无依赖＝并行候选）"
             % (len(nodes), max(layer.values()) + 1)]
    for lv in range(max(layer.values()) + 1):
        parts = []
        for n in nodes:
            if layer[n] != lv:
                continue
            nd = nodes[n]
            tag = "heavy" if nd.heavy else ("条件·新轨" if nd.when is not None else "")
            parts.append(n + ("[%s]" % tag if tag else ""))
        lines.append("  L%-2d %s" % (lv, " ∥ ".join(parts)))
    conflicts = write_conflicts(nodes)
    if conflicts:
        lines.append("  写锁串行对：%s" % "、".join("%s↔%s" % p for p in conflicts))
    else:
        lines.append("  写锁串行对：无（写步已由依赖链全序·运行时锁为兜底）")
    return "\n".join(lines)


def _self_test():
    nodes = build_nodes()
    errs = validate_graph(nodes)
    if errs:
        print("FAIL 图非法：%s" % "；".join(errs))
        return 1
    import batch_closeout as bc
    missing = set(bc.step_order()) - set(nodes)
    if missing:
        print("FAIL 节点表缺 STEPS 步：%s" % sorted(missing))
        return 1
    for bad in ("gate", "mutation"):
        if nodes[bad].deps != ("sync",):
            print("FAIL %s 应只依赖 sync：%r" % (bad, nodes[bad].deps))
            return 1
    closure = _closure(nodes)
    if "gate" in closure["mutation"] or "mutation" in closure["gate"]:
        print("FAIL mutation 与 gate 不得互相依赖（应可并行）")
        return 1
    if set(nodes["closestatus"].deps) != set(nodes) - {"closestatus", "finalize", "seal"}:
        print("FAIL closestatus 应依赖全部内容节点（链尾 finalize/seal 除外）")
        return 1
    order = topo_order(nodes) or []
    if order[-3:] != ["closestatus", "finalize", "seal"]:
        print("FAIL 链尾应为 closestatus → finalize → seal（实得 %r）" % order[-3:])
        return 1
    print("self-test OK: %d 节点无环·写步全序（锁兜底 %d 对）·gate/mutation 仅依赖 sync·"
          "closestatus 收束内容节点·finalize→seal 封尾（令牌锚=最终暂存树）"
          % (len(nodes), len(write_conflicts(nodes))))
    return 0


def build_parser():
    ap = argparse.ArgumentParser(description="收官链 DAG 编排器（Phase 4·W1593）")
    ap.add_argument("--spec", help="本批 spec json 路径")
    ap.add_argument("--batch", help="批号（缺省从 spec 读）")
    ap.add_argument("--paths", nargs="*", default=[], help="额外需 add 的路径")
    ap.add_argument("--skip-gate", action="store_true", help="跳过 gate 步（迭代期）")
    ap.add_argument("--dry-run", action="store_true", help="只跑到 precheck（不落盘）")
    ap.add_argument("--resume", action="store_true",
                    help="按 result.json 协议判绿跳过已绿节点（状态机续跑·不记步骤名）")
    ap.add_argument("--resume-from", default="", help="旧接口兼容：线性序该步之前视作已绿")
    ap.add_argument("--max-workers", type=int, default=4, help="并行节点上限（默认 4）")
    ap.add_argument("--heavy-slots", type=int, default=2,
                    help="heavy 节点并发配额（默认 2=mutation∥gate 允许；1=退化为串行）")
    ap.add_argument("--list", action="store_true", help="打印 DAG 分层计划")
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    return ap


def main(argv=None):
    a = build_parser().parse_args(argv)
    if a.self_test:
        return _self_test()
    if a.list:
        print(format_plan())
        return 0
    if a.resume_from and a.dry_run:
        print("[dag] --resume-from 与 --dry-run 互斥：续跑语义是「前面的步已绿」")
        return 2
    return run_closeout(a)


def run_from_args(a):
    """batch_closeout --dag 委派入口（a 为 batch_closeout.main 的 argparse 命名空间）。"""
    return run_closeout(a)


def linear_tail(a, batch):
    """线性链链尾（与 DAG 同尾·W1596）：closestatus 之后 finalize → seal → 自记录面补暂存。

    线性 main 在 gate 绿后、sync2 之前须先 snapshot_index（差集基线）；本函数返回 0=全过。
    """
    _normalize_args(a)
    a.batch = batch
    if not finalize_node(a, batch, None, {"failed": None, "ok": True}, tracks_for_spec(a.spec)):
        return 1
    if not seal_node(a, batch, None):
        return 1
    return 0 if stage_seal_outputs(batch) else 1


if __name__ == "__main__":
    sys.exit(main())
