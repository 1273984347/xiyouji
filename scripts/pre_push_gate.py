#!/usr/bin/env python3
"""pre_push_gate.py —— 推送前一命令真全量（W1215）。

## 病根（W1214 两轮 CI 浪费实证）

「本地全量门禁绿」的『全量』此前是**散文语义**——verify_delivery（71 槽）不含
pytest（体积窗 C7 / HANDOVER 概要块等判据只在 pytest 面）、不含 agent-guardrails
（复杂度/结构档只在 safe_commit 钩子里跑）⇒ **三绿不同源**：交接者各自只跑自己
那一面就宣布「全绿」，push 后 CI 两连红（guardrails 复杂度 18>15 + pytest C7 概要
块 7>6），每轮 ≈25 job × 15-25 分钟，而两个红灯**本地各 0.5 s 就能测出**。

## 本脚本把「真全量」变成可执行语义：四步一命令，任一步红即非 0 退出

  1. guardrails  pwsh scripts/guardrails/check_changed.ps1（ruff 风格/结构档 + api_diff）
  2. verify      python scripts/verify_delivery.py --scope full（71 槽交付门禁·CI Delivery Gate 同轨）
  3. pytest      python -m pytest tests -q（体积窗 C7 / HANDOVER 概要块等判据载体）
  4. ci_sim      python scripts/ci_sim.py（CI 侧预演·clean worktree 门禁；
                 **工作树有未提交改动时自动 SKIP**——预演目标 HEAD 不含未提交批，
                 跑了只会给旧提交的假安心 ⇒ 提交后、推送前这一步才有意义；
                 脏度在**四步开始前**快照——步骤本身会重写跟踪态生成物）

## 用法

    python scripts/pre_push_gate.py                 # 全四步（提交前/推送前判据）
    python scripts/pre_push_gate.py --skip-pytest   # 迭代期快跑（汇总行明确标注「非推送判据」）
    python scripts/pre_push_gate.py --steps         # 只打印步骤序

## 退出码

    0 = 所选步全绿（--skip-* 或 ci_sim 自跳过时汇总行标「非推送判据」）
    1 = 有步红
    2 = 基础设施缺失（fail-closed：判据脚本本体不在/不可执行 ⇒ 宁可中止不放行）

## gate 令牌（W1531 立·W1594 schema 2·W1595 schema 3 全量收据）

    令牌只由**真全量链**落盘：main 在 aggregate 后构造收据 make_receipt(results, user_skip,
    ci_sim_auto_note) → write_fingerprint(receipt)。**用户主动 --skip-*（任一）不落令牌**；
    ci_sim 因工作树未提交自动跳过（收官链 gate 节点在提交前跑·结构性形态）⇒ 收据如实记
    partial=True + partial_cause=ci_sim_dirty_tree（推送面由 .githooks/pre-push 的
    ci_sim --push-gate --fast 补位）。write_fingerprint 无有效收据**拒写**（手工/脚本直调不可
    产出令牌——W1594 fix 笔根因：改 schema 后手工重写令牌，utc 与提交仅隔 8 秒，全量链根本
    没跑 ⇒ 第 73 槽红过闸）。收据判据 valid_receipt 与消费方 check_gate_fingerprint.decide_token 同源。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

from check_gate_fingerprint import (  # noqa: E402
    RECEIPT_CAUSE_CI_SIM_DIRTY,
    RECEIPT_CAUSE_CLEAN,
    RECEIPT_STEPS,
    valid_receipt,
)

STEP_ORDER = ("regen", "guardrails", "jscheck", "verify", "pytest", "ci_sim")
if STEP_ORDER != RECEIPT_STEPS:   # 步序单源锁：收据步集（check_gate_fingerprint）与本编排器同步
    raise RuntimeError("pre_push_gate.STEP_ORDER 与 check_gate_fingerprint.RECEIPT_STEPS 漂移")
STEP_DESC = {
    "regen": "run_all.py 数据再生（CI Delivery Gate 前置步同轨·W1279 缺口根修）",
    "guardrails": "agent-guardrails（ruff 风格/结构档 + api_diff·铁律 20）",
    "jscheck": "改动的 .js 语法冒烟（node --check·W1461/L23④）",
    "verify": "verify_delivery --scope full（71 槽交付门禁·Delivery Gate 同轨）",
    "pytest": "pytest tests -q（体积窗 C7/HANDOVER 概要块等判据载体）",
    "ci_sim": "ci_sim（CI 侧预演·clean worktree·工作树未提交时 SKIP）",
}
REQUIRED_FILES = {
    "verify": os.path.join("scripts", "verify_delivery.py"),
    "pytest": None,  # 解释器模块形态·无仓内文件
    "ci_sim": os.path.join("scripts", "ci_sim.py"),
}
TAIL_PASS = 12   # PASS 时每步回显的输出尾行数
TAIL_FAIL = 60   # FAIL 时回显的尾行数（排障面）


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def select_steps(skip):
    """按 --skip-* 过滤步骤·顺序恒为 STEP_ORDER（纯函数·供单测断言）。"""
    return [s for s in STEP_ORDER if not skip.get(s)]


def _ci_sim_should_run(tree_dirty):
    """ci_sim 步预检（纯函数）：工作树未提交 ⇒ SKIP（HEAD 不含未提交批·跑了是旧提交假安心）。"""
    if tree_dirty:
        return False, "工作树有未提交改动——预演目标 HEAD 不含本批，提交后重跑才有意义"
    return True, ""


def plan_run(skip, tree_dirty):
    """运行计划（纯函数·供单测）：返回 (steps, partial, ci_sim_skip_note)。

    判据降级口径：**任一** --skip-*（含 --skip-regen：W1279 立 regen 的原意即「本地全绿
    ≠CI 全绿」，跳过它就不是推送判据——W1595 前漏计 regen 致 --skip-regen 可产出
    「真全量·推送判据」令牌）或 ci_sim 因工作树未提交自跳过 ⇒ 汇总行标「非推送判据」
    （自跳过与「本批无 .py 改动致 guardrails SKIP」不同：后者是无可检项，不降低覆盖）。
    令牌面（W1595）：用户 --skip-* ⇒ 不落令牌；仅 ci_sim 自跳过 ⇒ 落带成因收据的令牌
    （main 以 user_skip 与 ci_sim 自跳过注记分别判·不靠 partial 一个布尔）。
    tree_dirty 须由调用方在**任何步骤开始前**快照——步骤本身会重写跟踪态生成物
    （W1215 审查实证：全量 pytest 触发 w1167_nav_inject --dry-run 重写 _w1167_nav_plan.json）。
    """
    steps = select_steps(skip)
    partial = any(skip.get(s) for s in STEP_ORDER)
    note = ""
    if "ci_sim" in steps:
        ok, why = _ci_sim_should_run(tree_dirty)
        if not ok:
            partial = True
            note = why
    return steps, partial, note


def aggregate(results, partial):
    """汇总（纯函数·供单测）：results = [(name, status, seconds, note)]。

    status ∈ PASS / FAIL / SKIP。返回 (exit_code, 汇总行, 逐步行列表)。
    exit：任一 FAIL ⇒ 1；否则 0（SKIP 不算红·但 partial 模式汇总行标注「非推送判据」）。
    """
    lines = []
    fail = 0
    for name, status, secs, note in results:
        line = "%-6s %-10s %8.1fs" % (status, name, secs)
        if note:
            line += "  " + note
        lines.append(line)
        if status == "FAIL":
            fail += 1
    tag = " · ".join("%s %s" % (n, s) for n, s, _t, _n in results)
    total = sum(t for _n, _s, t, _n2 in results)
    verdict = "---- pre_push_gate：%d/%d 步绿·耗时 %.0fs%s----" % (
        sum(1 for _n, s, _t, _n2 in results if s == "PASS"), len(results), total,
        "（部分模式·非推送判据）" if partial else "（真全量·推送判据）")
    return (1 if fail else 0), "%s ｜ %s" % (verdict, tag), lines


def _changed_py():
    """本批 .py 改动清单（复用 batch_closeout 三态并集·引用不复制）。

    W1333（E-323）根修：三态并集只看工作树/索引/未跟踪 ⇒ 「先提交再跑本判据」时恒空
    ⇒ guardrails 必 SKIP ⇒ 已提交但未推送的新 .py 从未过 ruff ⇒ CI Code Quality 首红
    （实证：w1333_a1_crossref.py B007）。⇒ 并入「未推送提交」范围（@{u}...HEAD）。
    """
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import batch_closeout  # 依赖缺失 ImportError 自然抛出（铁律 23·不吞不包）

    files = list(batch_closeout._changed_py_files())
    rc, out = run(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"])
    up = (out or "").strip().splitlines()[-1].strip() if rc == 0 and (out or "").strip() else ""
    if up:
        rc2, out2 = run(["git", "-c", "core.quotepath=false", "diff", "--name-only", "%s...HEAD" % up])
        if rc2 == 0:
            files += [ln.strip() for ln in (out2 or "").splitlines() if ln.strip().endswith(".py")]
    seen, uniq = set(), []
    for f in files:
        if f not in seen:
            seen.add(f)
            uniq.append(f)
    return uniq


def _changed_js():
    """本批 .js 改动清单（三态并集 + 未推送提交范围，与 `_changed_py` 同口径）。

    **W1461（L23④）**：条目要求「JS/工具脚本改动推送前必须以真实参数冒烟一次」，
    而此前 `pre_push_gate` 完全不看 .js ⇒ 该纪律无锚点。本函数补上改动集来源。
    """
    rc, out = run(["git", "-c", "core.quotepath=false", "diff", "--name-only", "HEAD"])
    files = [ln.strip() for ln in (out or "").splitlines() if ln.strip().endswith(".js")] if rc == 0 else []
    rc_o, out_o = run(["git", "-c", "core.quotepath=false", "ls-files", "--others", "--exclude-standard"])
    if rc_o == 0:
        files += [ln.strip() for ln in (out_o or "").splitlines() if ln.strip().endswith(".js")]
    rc_u, out_u = run(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"])
    up = (out_u or "").strip().splitlines()[-1].strip() if rc_u == 0 and (out_u or "").strip() else ""
    if up:
        rc2, out2 = run(["git", "-c", "core.quotepath=false", "diff", "--name-only", "%s...HEAD" % up])
        if rc2 == 0:
            files += [ln.strip() for ln in (out2 or "").splitlines() if ln.strip().endswith(".js")]
    seen, uniq = set(), []
    for f in files:
        if f not in seen and os.path.isfile(os.path.join(ROOT, f)):
            seen.add(f)
            uniq.append(f)
    return uniq


def run_jscheck(js_changed):
    """jscheck 步：改动的 .js 逐个 `node --check`；无改动则 SKIP。

    边界（诚实标注）：`node --check` 只覆盖**语法层**，不覆盖运行时（L23④ 的原话）。
    运行时冒烟需各脚本自己的 `--dry-run` / `--self-test`，形态不一，暂不在此统一跑。
    """
    t0 = time.time()
    if not js_changed:
        return ("jscheck", "SKIP", 0.0, "无 .js 改动")
    bad = []
    for f in js_changed:
        rc, out = run(["node", "--check", f])
        if rc != 0:
            bad.append("%s: %s" % (f, (out or "").strip().splitlines()[-1:] or ""))
    if bad:
        print("[jscheck] " + "\n[jscheck] ".join(bad))
        return ("jscheck", "FAIL", time.time() - t0, "%d/%d 语法失败" % (len(bad), len(js_changed)))
    return ("jscheck", "PASS", time.time() - t0, "%d 件 .js 语法通过" % len(js_changed))


def run_regen():
    """W1279 结构缺口根修：CI Delivery Gate 有 run_all.py 前置再生步而本地 pre_push_gate
    没有 ⇒ 「本地全绿」≠「CI 全绿」（实测：提交快照与生成器输出脱节的数据漂移 3 条 +
    暗色回归，推送后首曝，两轮红修 ≈60 分钟）。补上此步 ⇒ 本地推送判据与 CI 逐字同轨。"""
    t0 = time.time()
    rc, out = run([sys.executable, "scripts/run_all.py"])
    tail = [ln for ln in out.splitlines() if ln.strip()][-8:]
    print("[regen] " + "\n[regen] ".join(tail) if tail else "[regen] (无输出)")
    return ("regen", "PASS" if rc == 0 else "FAIL", time.time() - t0,
            "" if rc == 0 else "exit=%d" % rc)


def run_guardrails(py_changed):
    """guardrails 步：有 .py 改动才跑；无则 SKIP（零成本语义·与铁律 20 对齐）。"""
    t0 = time.time()
    if not py_changed:
        return ("guardrails", "SKIP", time.time() - t0, "本批无 .py 改动")
    ps1 = os.path.join(ROOT, "scripts", "guardrails", "check_changed.ps1")
    if not os.path.isfile(ps1):
        return ("guardrails", "FAIL", time.time() - t0, "check_changed.ps1 缺失（fail-closed）")
    rc, out = run(["pwsh", "-File", ps1])
    tail = [ln for ln in out.splitlines() if ln.strip()][-TAIL_FAIL if rc else -TAIL_PASS:]
    print("[guardrails] " + "\n[guardrails] ".join(tail) if tail else "[guardrails] (无输出)")
    if rc != 0:
        return ("guardrails", "FAIL", time.time() - t0, "exit=%d" % rc)
    return ("guardrails", "PASS", time.time() - t0, "%d 件 .py" % len(py_changed))


def run_verify():
    t0 = time.time()
    rc, out = run([sys.executable, "scripts/verify_delivery.py", "--scope", "full"])
    tail = [ln for ln in out.splitlines() if ln.strip()][-TAIL_FAIL if rc else -TAIL_PASS:]
    print("[verify] " + "\n[verify] ".join(tail) if tail else "[verify] (无输出)")
    return ("verify", "PASS" if rc == 0 else "FAIL", time.time() - t0,
            "" if rc == 0 else "exit=%d" % rc)


def run_pytest():
    """W1526 ②：单档 xdist `-n auto --dist loadgroup`——按模块聚簇分发（每模块每
    worker 只 import 一次），实测 2503 例全绿等价（两轮 94.3s/122.9s·串行 171.7s）。
    真仓集成测试已由 tests/conftest.py 的 sync2/dump patch 隔离（W1526 R4）；serial_repo
    标记保留为调试选档面（`-m serial_repo` 单跑）。xdist 缺件回退串行（fresh clone 不炸链）。
    pytest.ini 不放 addopts——CI 3-shard 矩阵已并行，避免两套调度叠加。"""
    t0 = time.time()
    probe = run([sys.executable, "-c", "import xdist"])
    if probe[0] == 0:
        cmd = [sys.executable, "-m", "pytest", "tests", "-q",
               "-n", "auto", "--dist", "loadgroup"]
    else:
        cmd = [sys.executable, "-m", "pytest", "tests", "-q"]
        print("[pytest] NOTE pytest-xdist 不可用 ⇒ 串行（pip install pytest-xdist 可提速）")
    rc, out = run(cmd)
    tail = [ln for ln in out.splitlines() if ln.strip()][-TAIL_FAIL if rc else -TAIL_PASS:]
    print("[pytest] " + "\n[pytest] ".join(tail) if tail else "[pytest] (无输出)")
    return ("pytest", "PASS" if rc == 0 else "FAIL", time.time() - t0,
            "" if rc == 0 else "exit=%d" % rc)


def run_ci_sim():
    t0 = time.time()
    rc, out = run([sys.executable, "scripts/ci_sim.py"])
    tail = [ln for ln in out.splitlines() if ln.strip()][-TAIL_FAIL if rc else -TAIL_PASS:]
    print("[ci_sim] " + "\n[ci_sim] ".join(tail) if tail else "[ci_sim] (无输出)")
    return ("ci_sim", "PASS" if rc == 0 else "FAIL", time.time() - t0,
            "" if rc == 0 else "exit=%d" % rc)


def _infra_missing(steps, root=None):
    """基础设施反查（fail-closed）：判据脚本本体不在 ⇒ 宁可退出 2 也不假绿。root 可注入供单测。"""
    root = root or ROOT
    missing = []
    for s in steps:
        req = REQUIRED_FILES.get(s)
        if req and not os.path.isfile(os.path.join(root, req)):
            missing.append("%s（%s 不存在）" % (s, req))
    if "guardrails" in steps and not os.path.isfile(
            os.path.join(root, "scripts", "guardrails", "check_changed.ps1")):
        missing.append("guardrails（scripts/guardrails/check_changed.ps1 不存在）")
    return missing


GATE_FINGERPRINT = os.path.join("scripts", "output", "_prepush_gate_fingerprint.json")


def _sha256_file(path):
    """文件字节 sha256（令牌 spec_hash 锚·W1594）。"""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _top_changelog_batch():
    """CHANGELOG 顶段 W 号（与 mutation_lab._worktree_top_segment_w 同一轻量口径）。"""
    try:
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as fh:
            head = fh.read(4000)
    except OSError:
        return ""
    m = re.search(r"^#{2,3}\s+(?:\[?v[0-9.]+\]?\s*[(（]?\s*)?W(\d+)", head, re.M)
    return m.group(1) if m else ""


def _spec_anchor():
    """spec_hash 锚（W1594·令牌 schema 2）：顶段批号 spec 文件的 sha256。"""
    w = _top_changelog_batch()
    if not w:
        return "", ""
    rel = os.path.join("scripts", "output", "_w%s_spec.json" % w)
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        return rel, ""
    return rel, _sha256_file(path)


def _content_anchor():
    """暂存态内容锚（W1594）：index 三元组 (mode,blob,path) 规范化 sha256。

    排除自记录面（check_gate_fingerprint.anchor_excluded 单源·W1596：令牌件自身/状态机
    事件日志/result.json/步产物）——write_fingerprint 在锚定之后才落盘令牌与链尾记账
    ⇒ 自指不可知（同台账 hash「提交内容含自身 hash ⇒ 同笔内写不对」纪律）。锚随 safe_commit
    的索引态提交进入待推树；消费方（check_gate_fingerprint）对 HEAD 树做同口径
    重算比对——gate 后「暂存改写」再提交 ⇒ 锚变 ⇒ 拒推（§7 注入 5）。
    """
    from check_gate_fingerprint import anchor_from_stage
    rc, out = run(["git", "-c", "core.quotepath=false", "ls-files", "--stage"])
    return anchor_from_stage(out) if rc == 0 else ""


def make_receipt(results, user_skip, ci_sim_auto_note=""):
    """gate 收据（W1595·令牌 schema 3）：results → {"partial", "partial_cause", "steps", "summary"}。

    user_skip（任一 --skip-*）⇒ None：用户主动跳步的运行没有「真全量」可作证，不落令牌。
    ci_sim_auto_note 非空 = ci_sim 因工作树未提交自动跳过（收官链 gate 节点的结构性形态）
    ⇒ 收据如实记 partial=True + 成因 ci_sim_dirty_tree（消费方 valid_receipt 同源认可）。
    """
    if user_skip:
        return None
    cause = RECEIPT_CAUSE_CI_SIM_DIRTY if ci_sim_auto_note else RECEIPT_CAUSE_CLEAN
    return {"partial": bool(ci_sim_auto_note),
            "partial_cause": cause,
            "steps": {name: status for name, status, _t, _n in results},
            "summary": " · ".join("%s %s" % (n, s) for n, s, _t, _n in results)}


def write_fingerprint(receipt=None):
    """W1531（前提审计 R2/B3·E-220 机判化）：gate 全绿后落盘树指纹。

    消费方=.githooks/pre-push（check_gate_fingerprint.py）：gate 后新增提交 ≥2 笔
    ⇒ gate 验过的树 ≠ 待推的树 ⇒ 拒推并要求重跑本链。W1530 实证：gate 05:04 对
    主笔树跑（210s）后 6h 追加 fix 笔（重建 4 页 reader 未跟 gen_rss），
    第 73 槽 rss 落红溜过 pre-push 快档（五关键槽位不含 reader/RSS 新鲜度）。
    落盘失败只 WARN（指纹缺失=钩子渐进启用，不拦）。

    W1594（Phase 5·方案 §6 第 5 行）升级为令牌 schema 2：+`content_anchor`
    （暂存态 index 三元组规范化 sha256·排除令牌文件自身＝自指不可知，W1321 语义：
    暂存改写即失效）与 `spec_hash`（顶段批号 spec 文件 sha256）。legacy 指纹
    （无 content_anchor）由消费方按笔数规则降级兼容。

    W1595 升级 schema 3：+`run`（全量收据·make_receipt 产出）。**无有效收据拒写**并
    返回 False——W1594 fix 笔根因：改 schema 后手工直调本函数重写令牌（utc 与提交
    仅隔 8 秒，全量链没跑）⇒ CHANGELOG 改了 rss 未跟、第 73 槽红却持 all-green 令牌。
    收据判据 valid_receipt 与消费方同源。返回 True=已落盘 / False=拒写或落盘失败。
    """
    if not valid_receipt(receipt):
        print("FAIL  gate 令牌拒写：无有效全量收据（令牌只能由本脚本真全量链落盘·"
              "手工/脚本直调不可产出令牌）⇒ 请跑 python scripts/pre_push_gate.py")
        return False
    rc, out = run(["git", "rev-parse", "HEAD"])
    if rc != 0:
        print("WARN  gate 指纹落盘失败（rev-parse rc=%d）——pre-push 比对将按缺指纹降级" % rc)
        return False
    anchor = _content_anchor()
    spec_rel, spec_hash = _spec_anchor()
    fp = {
        "head": out.strip(),
        "branch": "main",
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "steps": "all-green",
        "schema": 3,
        "content_anchor": anchor,
        "spec_rel": spec_rel,
        "spec_hash": spec_hash,
        "run": receipt,
    }
    try:
        os.makedirs(os.path.dirname(GATE_FINGERPRINT), exist_ok=True)
        with open(GATE_FINGERPRINT, "w", encoding="utf-8") as fh:
            json.dump(fp, fh, ensure_ascii=False, indent=1)
        print("OK    gate 令牌已落盘 %s（head=%s·anchor=%s·spec=%s·收据 %s）"
              % (GATE_FINGERPRINT, fp["head"][:10], anchor[:10] or "不可用",
                 (spec_rel + "@" + spec_hash[:10]) if spec_hash else "未锚",
                 receipt.get("summary") or ""))
    except OSError as exc:
        print("WARN  gate 指纹落盘失败（%s）——pre-push 比对将按缺指纹降级" % exc)
        return False
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description="推送前一命令真全量（W1215）")
    ap.add_argument("--skip-regen", action="store_true", help="跳过数据再生（迭代期·非推送判据形态）")
    ap.add_argument("--skip-pytest", action="store_true", help="跳过 pytest（迭代期·非推送判据）")
    ap.add_argument("--skip-ci-sim", action="store_true", help="跳过 ci_sim")
    ap.add_argument("--steps", action="store_true", help="只打印步骤序")
    a = ap.parse_args(argv)
    if a.steps:
        for s in STEP_ORDER:
            print("%-10s %s" % (s, STEP_DESC[s]))
        return 0
    skip = {"regen": a.skip_regen, "pytest": a.skip_pytest, "ci_sim": a.skip_ci_sim}
    # 脏度在四步开始前快照：pytest 会重写跟踪态生成物，步骤后再取会误判「提交后推送前」为脏
    tree_dirty = _tree_dirty() if not skip["ci_sim"] else False
    steps, partial, ci_sim_skip = plan_run(skip, tree_dirty)
    missing = _infra_missing(steps)
    if missing:
        print("FAIL  基础设施缺失（fail-closed）：%s" % "；".join(missing))
        return 2
    py_changed = _changed_py() if "guardrails" in steps else []
    js_changed = _changed_js() if "jscheck" in steps else []
    results = []
    for s in steps:
        if s == "regen":
            results.append(run_regen())
        elif s == "guardrails":
            results.append(run_guardrails(py_changed))
        elif s == "jscheck":
            results.append(run_jscheck(js_changed))
        elif s == "verify":
            results.append(run_verify())
        elif s == "pytest":
            results.append(run_pytest())
        elif s == "ci_sim":
            if ci_sim_skip:
                results.append(("ci_sim", "SKIP", 0.0, ci_sim_skip))
            else:
                results.append(run_ci_sim())
    code, verdict, lines = aggregate(results, partial)
    for ln in lines:
        print("  " + ln)
    print(verdict)
    if code == 0:
        # 令牌面（W1595）：用户主动 --skip-* ⇒ 不落令牌；仅 ci_sim 自跳过 ⇒ 带成因收据落令牌
        user_skip = any(skip.get(s) for s in STEP_ORDER)
        receipt = make_receipt(results, user_skip, ci_sim_skip)
        if receipt is None:
            print("NOTE  用户 --skip-* 模式（非推送判据）——不落 gate 令牌；推送判据须无 --skip-* 重跑")
        else:
            write_fingerprint(receipt)
    return code


def _tree_dirty():
    rc, out = run(["git", "status", "--porcelain"])
    if rc != 0:
        # 查询失败按保守语义：视为 dirty（宁可 SKIP 也不假跑旧 HEAD）
        return True
    return bool(out.strip())


if __name__ == "__main__":
    sys.exit(main())
