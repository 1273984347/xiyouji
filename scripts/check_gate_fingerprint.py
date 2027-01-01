#!/usr/bin/env python3
"""W1531（前提审计 R2/B3·E-220 机判化）：pre-push 比对 gate 树指纹/令牌。

E-220「一次 push 带齐全部内容禁中途追加 commit」此前是纯纪律——W1530 实证：
pre_push_gate 05:04 全绿（210s）后 6 小时追加 fix 笔（重建 4 页 reader 未跟
gen_rss），第 73 槽 rss 落红溜过 pre-push 快档（FAST_GATES 五关键槽位不含
reader/RSS 新鲜度）⇒ 「gate 验过的树 = 待推的树」这一前提是裸前提。

判据（W1594 升级为令牌 schema 2·W1321 语义锚暂存态；W1595 升级 schema 3·+全量收据）：
  pre_push_gate.py 全绿时落盘 scripts/output/_prepush_gate_fingerprint.json：
    - schema 3：schema 2 全部字段 + run（全量收据：各步状态 + partial=False）——
      write_fingerprint 无有效收据拒写（手工/脚本直调不可产出令牌）；
    - schema 2：head + content_anchor（gate 时点**暂存态** index 三元组规范化
      sha256·排除**自记录面**＝令牌件/状态机事件日志/result.json/步产物·W1596 出锚单源
      anchor_excluded）+ spec_hash（顶段批号 spec 文件 sha256）；
      **无 run 收据的 schema 2 令牌拒推**（W1594 fix 笔手工写入形态）；
    - legacy：仅 head（渐进兼容·只按笔数规则）。
  本脚本在 pre-push 比对——gate 后新增提交（``git rev-list --count <head>..HEAD``）：
    ≥2 笔                  → 拒推（W1531 原规则）；**例外（W1596）**：恰 2 笔且尾笔只含
                              状态机事件日志且纯追加（committed 事件 chore 笔）→ 放行
    ≤1 笔 + content_anchor → 先验全量收据 run（valid_receipt·同源判据），
                              再验待推树（HEAD^{tree} 同口径锚·排除自记录面）一致：
                              gate 后「暂存改写」再提交 ⇒ 锚变 ⇒ 拒推（§7 注入 5）
    ≤1 笔 + spec_hash      → spec 文件必须与 gate 时点一致（被改写 ⇒ 拒推）

退出码（.githooks/pre-push 按此分流）：
  0 = 放行           1 = 拒推（笔数/树/spec 任一不符）
  2 = 指纹缺失（渐进启用·WARN 不拦——首次部署/指纹被清理时容错）
  3 = 指纹损坏或 git 异常（保守拦·重跑 pre_push_gate 即解）

边界：笔数规则之外新增「树/spec 内容锚」——内容面由 verify/pytest 承载，令牌只锚
「gate 验过的暂存态 = 待推提交的树」这一等价前提；令牌文件属生成物（output/），
不手改——改了就是 3 号出口的语义。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys

FINGERPRINT = os.path.join("scripts", "output", "_prepush_gate_fingerprint.json")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RC_PASS = 0
RC_REJECT = 1
RC_MISSING = 2
RC_CORRUPT = 3

TOKEN_REL = "scripts/output/_prepush_gate_fingerprint.json"
EVENTS_REL = "scripts/output/_batch_events.jsonl"

# 内容锚排除面（W1596·作者拍板 (a)「事件日志排除出锚」）：令牌只锚**内容**；编排器/门禁的
# 自记录按定义在判定之后才写得出（gate 结果、状态机事件、步产物、令牌自身）⇒ 不可锚。
# 这些面若进锚，链尾每次记账都让令牌失配——W1590–W1595 每批被迫二次全量刷令牌的根源。
# gate 侧 anchor_from_stage 与消费侧 anchor_from_ls_tree 同口径（anchor_excluded 单源）。
ANCHOR_EXCLUDE_REL = (TOKEN_REL, EVENTS_REL)
ANCHOR_EXCLUDE_PREFIX = ("scripts/output/_results/",)
ANCHOR_EXCLUDE_RE = re.compile(r"^scripts/output/_w\d{4}_step_artifacts\.json$")


def anchor_excluded(rel):
    """路径是否属内容锚排除面（编排器/门禁自记录·非内容）。"""
    rel = (rel or "").replace("\\", "/")
    return (rel in ANCHOR_EXCLUDE_REL
            or rel.startswith(ANCHOR_EXCLUDE_PREFIX)
            or bool(ANCHOR_EXCLUDE_RE.match(rel)))

# 全量收据（W1595·令牌 schema 3）：令牌只能由 pre_push_gate **真全量链**落盘。
# W1594 fix 笔实证（根因）：改令牌 schema 后手工直调 write_fingerprint 重写令牌——
# 令牌 utc 02:34:22Z 与提交 02:34:30Z 仅隔 8 秒，不可能跑完 regen→verify→pytest→
# ci_sim ⇒ CHANGELOG 改了 rss 未跟（第 73 槽红）却持 all-green 令牌过 pre-push。
# 收据 = 各步状态 + partial 成因：写入方 fail-fast（无收据拒写）、本模块校验方
# fail-closed（无收据拒推）**同源判据** valid_receipt。
RECEIPT_STEPS = ("regen", "guardrails", "jscheck", "verify", "pytest", "ci_sim")
RECEIPT_SKIP_OK = ("guardrails", "jscheck")   # 仅「无可检项」步允许 SKIP（本批无 .py/.js 改动·不降低覆盖）
# partial 的唯一合法成因：收官链 gate 节点在**提交前**跑（工作树必脏）⇒ ci_sim 自动跳过
# （预演目标 HEAD 不含未提交批·W1215 语义）；推送面由 .githooks/pre-push 的
# `ci_sim --push-gate --fast` 补位。用户主动 --skip-* 不是合法成因 ⇒ 不落令牌（pre_push_gate.main）。
RECEIPT_CAUSE_CLEAN = ""
RECEIPT_CAUSE_CI_SIM_DIRTY = "ci_sim_dirty_tree"


def valid_receipt(run):
    """收据有效性（纯函数·写入方与校验方共用）。

    有效 ⇔ dict · partial_cause ∈ {"", "ci_sim_dirty_tree"} 且 partial 与成因严格一致
    （无成因 ⇒ partial False 且 ci_sim PASS；ci_sim_dirty_tree ⇒ partial True 且 ci_sim SKIP）
    · steps 键集 == RECEIPT_STEPS（缺步/多键皆无效）· regen/verify/pytest 必须 PASS
    （guardrails/jscheck 允许 SKIP=无可检项）。用户 --skip-* 产不出合法收据。
    """
    if not isinstance(run, dict):
        return False
    cause = run.get("partial_cause")
    if cause not in (RECEIPT_CAUSE_CLEAN, RECEIPT_CAUSE_CI_SIM_DIRTY):
        return False
    if run.get("partial") is not (cause != RECEIPT_CAUSE_CLEAN):
        return False
    steps = run.get("steps")
    if not isinstance(steps, dict) or set(steps) != set(RECEIPT_STEPS):
        return False
    want_ci = "SKIP" if cause == RECEIPT_CAUSE_CI_SIM_DIRTY else "PASS"
    if steps["ci_sim"] != want_ci:
        return False
    for name, status in steps.items():
        if name == "ci_sim":
            continue
        if status == "PASS":
            continue
        if status == "SKIP" and name in RECEIPT_SKIP_OK:
            continue
        return False
    return True


def _norm_anchor(triples):
    """规范化三元组 → sha256（排序后逐行 "mode blob path"）。"""
    return hashlib.sha256("\n".join(sorted(triples)).encode("utf-8")).hexdigest()


def anchor_from_stage(text):
    """`git ls-files --stage` 文本 → 暂存态内容锚（排除自记录面·gate 侧）。"""
    triples = []
    for ln in (text or "").splitlines():
        if not ln.strip():
            continue
        meta, _, path = ln.partition("\t")
        parts = meta.split()
        if len(parts) < 3 or not path:
            continue
        rel = path.replace("\\", "/")
        if anchor_excluded(rel):
            continue
        triples.append("%s %s %s" % (parts[0], parts[1], rel))
    return _norm_anchor(triples)


def anchor_from_ls_tree(text):
    """`git ls-tree -r HEAD` 文本 → 待推树内容锚（同口径·排除自记录面·消费侧）。"""
    triples = []
    for ln in (text or "").splitlines():
        if not ln.strip():
            continue
        meta, _, path = ln.partition("\t")
        parts = meta.split()
        if len(parts) < 3 or not path:
            continue
        rel = path.replace("\\", "/")
        if anchor_excluded(rel):
            continue
        triples.append("%s %s %s" % (parts[0], parts[2], rel))
    return _norm_anchor(triples)


def decide(fp_head, new_count):
    """W1531 legacy 判定（保留·单测与 legacy 指纹共用）：(指纹 head, 新增笔数) → (退出码, 文案)。"""
    if fp_head is None:
        return RC_MISSING, ("[pre-push] 未找到 gate 树指纹（渐进启用不拦）——"
                            "建议推送前跑 python scripts/pre_push_gate.py")
    if new_count <= 1:
        return RC_PASS, ("[pre-push] gate 树指纹比对通过（gate 后新增 %d 笔）" % new_count)
    return RC_REJECT, ("[pre-push] 拒推：gate 后新增 %d 笔——gate 验过的树 ≠ 待推的树"
                       "（E-220 禁中途追加·W1530 实证形态）⇒ 重跑 python scripts/pre_push_gate.py"
                       % new_count)


def decide_token(fp, new_count, head_tree, spec_hash_now, trailing_files=None, trailing_append_only=False):
    """schema-2/3 令牌判定（W1594·纯函数供单测）。

    fp=None → 渐进；content_anchor 缺失（legacy）→ 退化笔数规则；
    注入 5：gate 后「暂存改写」再提交 ⇒ head_tree（待推内容锚）≠ content_anchor ⇒ 拒推；
    spec 改写 ⇒ spec_hash 不一致 ⇒ 拒推。
    形参名沿本批 v1（`head_tree`）——锚自指根修后其语义＝**排除自记录面的内容锚**
    （非裸树 hash）；批内 API 不变（api_diff Strict 零破坏）。

    W1596 尾笔纯事件放行（作者拍板 (a)·事件日志出锚的配套）：gate 后第 2 笔若**只含**
    状态机事件日志且**纯追加**（committed 事件 chore 笔的合法形态）⇒ 内容锚不变 ⇒ 放行；
    第 2 笔触及任何其它文件 / 非纯追加 / ≥3 笔 ⇒ 仍拒推（≤1 笔规则不放宽）。
    """
    if fp is None:
        return RC_MISSING, ("[pre-push] 未找到 gate 树指纹（渐进启用不拦）——"
                            "建议推送前跑 python scripts/pre_push_gate.py")
    two_ok = (new_count == 2 and bool(trailing_files)
              and all(str(p).replace("\\", "/") == EVENTS_REL for p in trailing_files)
              and bool(trailing_append_only))
    if new_count > 1 and not two_ok:
        return RC_REJECT, ("[pre-push] 拒推：gate 后新增 %d 笔——gate 验过的树 ≠ 待推的树"
                           "（E-220 禁中途追加·W1530 实证形态）⇒ 重跑 python scripts/pre_push_gate.py"
                           % new_count)
    anchor = fp.get("content_anchor") or ""
    if not anchor:
        return RC_PASS, ("[pre-push] gate 树指纹比对通过（gate 后新增 %d 笔·legacy 指纹仅笔数规则）"
                         % new_count)
    if not valid_receipt(fp.get("run")):
        return RC_REJECT, ("[pre-push] 拒推：gate 令牌无有效全量收据（W1595 前手工/局部模式写入形态·"
                           "W1594 fix 笔实证）⇒ 重跑 python scripts/pre_push_gate.py"
                           "（令牌禁手写·write_fingerprint 无收据拒写）")
    if head_tree != anchor:
        return RC_REJECT, ("[pre-push] 拒推：待推树 ≠ gate 验过的暂存态（W1321 语义·§7 注入 5）"
                           "——gate 后内容被改写 ⇒ 重跑 python scripts/pre_push_gate.py")
    want = fp.get("spec_hash") or ""
    rel = fp.get("spec_rel") or "spec"
    if want and spec_hash_now and spec_hash_now != want:
        return RC_REJECT, ("[pre-push] 拒推：spec 在 gate 后被改写（%s）⇒ 重跑 "
                           "python scripts/pre_push_gate.py" % rel)
    if two_ok:
        return RC_PASS, ("[pre-push] gate 令牌比对通过（gate 后新增 2 笔·尾笔仅状态机事件日志纯追加·"
                         "内容锚与 spec 锚一致）")
    return RC_PASS, ("[pre-push] gate 令牌比对通过（暂存态锚+spec 锚一致·gate 后新增 %d 笔）"
                     % new_count)


def _git(*args):
    p = subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=false", *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _self_test():
    """W1531：decide 判定矩阵自检；W1594 增 decide_token 注入 5 矩阵。"""
    cases = [
        ("缺指纹渐进", (None, 0), RC_MISSING),
        ("零笔放行", ("abc", 0), RC_PASS),
        ("单笔放行", ("abc", 1), RC_PASS),
        ("双笔拒推", ("abc", 2), RC_REJECT),
        ("多笔拒推", ("abc", 5), RC_REJECT),
    ]
    fails = []
    for name, args, want in cases:
        got = decide(*args)[0]
        if got != want:
            fails.append("%s: want %d got %d" % (name, want, got))
    run_ok = {"partial": False, "partial_cause": "", "steps": {s: "PASS" for s in RECEIPT_STEPS}}
    fp2 = {"content_anchor": "T1", "spec_hash": "S1", "spec_rel": "spec.json", "run": run_ok}
    fp_noreceipt = {k: v for k, v in fp2.items() if k != "run"}
    fp_partial = dict(fp2, run=dict(run_ok, partial=True))
    tok_cases = [
        ("令牌锚一致放行", (fp2, 1, "T1", "S1"), RC_PASS),
        ("令牌锚改写拒推(注入5)", (fp2, 1, "T2", "S1"), RC_REJECT),
        ("令牌spec改写拒推", (fp2, 1, "T1", "S2"), RC_REJECT),
        ("令牌双笔拒推", (fp2, 2, "T1", "S1"), RC_REJECT),
        ("legacy令牌退化笔数", ({"head": "abc"}, 1, "T1", "S1"), RC_PASS),
        ("令牌缺指纹渐进", (None, 1, "T1", "S1"), RC_MISSING),
        ("无收据令牌拒推(W1595)", (fp_noreceipt, 1, "T1", "S1"), RC_REJECT),
        ("partial收据令牌拒推(W1595)", (fp_partial, 1, "T1", "S1"), RC_REJECT),
        ("尾笔纯事件追加放行(W1596)", (fp2, 2, "T1", "S1", [EVENTS_REL], True), RC_PASS),
        ("尾笔含内容件拒推(W1596)", (fp2, 2, "T1", "S1", [EVENTS_REL, "x.md"], True), RC_REJECT),
        ("尾笔非纯追加拒推(W1596)", (fp2, 2, "T1", "S1", [EVENTS_REL], False), RC_REJECT),
        ("三笔仍拒推(W1596)", (fp2, 3, "T1", "S1", [EVENTS_REL], True), RC_REJECT),
    ]
    for name, args, want in tok_cases:
        got = decide_token(*args)[0]
        if got != want:
            fails.append("%s: want %d got %d" % (name, want, got))
    print("self-test: %d/%d 通过" % (len(cases) + len(tok_cases) - len(fails),
                                     len(cases) + len(tok_cases)))
    return 1 if fails else 0


def trailing_commit_evidence():
    """尾笔取证（W1596）：HEAD 这一笔改了哪些路径、是否纯追加。

    返回 (files, append_only)；diff-tree 失败 ⇒ ([], False)——取证失败即不适用尾笔放行，
    不因异常放宽。
    """
    rc, out, err = _git("-c", "core.quotepath=false", "diff-tree", "--no-commit-id",
                        "--name-only", "-r", "HEAD")
    if rc != 0:
        print("[pre-push] diff-tree 失败（%s）⇒ 不适用尾笔放行" % (err[:80] or out[:80]))
        return [], False
    files = [ln.strip() for ln in out.splitlines() if ln.strip()]
    rc2, out2, _ = _git("-c", "core.quotepath=false", "diff-tree", "--no-commit-id",
                        "--numstat", "-r", "HEAD")
    rows = [ln.split("\t") for ln in out2.splitlines() if ln.strip()] if rc2 == 0 else []
    append_only = bool(rows) and all(len(r) == 3 and r[1] == "0" for r in rows)
    return files, append_only


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        return _self_test()
    if not os.path.isfile(os.path.join(ROOT, FINGERPRINT)):
        rc, msg = decide_token(None, 0, "", "")
        print(msg)
        return rc
    try:
        with open(os.path.join(ROOT, FINGERPRINT), encoding="utf-8") as fh:
            fp = json.load(fh)
        fp_head = fp["head"]
        if not isinstance(fp_head, str) or not fp_head.strip():
            raise ValueError("head 字段缺失")
    except (OSError, ValueError, KeyError) as exc:
        print("[pre-push] gate 指纹不可读（%s）⇒ 保守拦推；重跑 python scripts/pre_push_gate.py" % exc)
        return RC_CORRUPT
    rc, out, err = _git("rev-list", "--count", fp_head.strip() + "..HEAD")
    if rc != 0:
        print("[pre-push] rev-list 失败（%s）⇒ 保守拦推" % (err[:80] or out[:80]))
        return RC_CORRUPT
    try:
        new_count = int(out or "0")
    except ValueError:
        print("[pre-push] rev-list 输出不可解析（%r）⇒ 保守拦推" % out[:40])
        return RC_CORRUPT
    trailing_files, trailing_append_only = [], False
    if new_count == 2:
        # W1596：第 2 笔若只含状态机事件日志且纯追加 ⇒ 放行（committed 事件 chore 笔合法形态）
        trailing_files, trailing_append_only = trailing_commit_evidence()
    head_anchor = ""
    if fp.get("content_anchor"):
        rc3, out3, err3 = _git("ls-tree", "-r", "HEAD")
        if rc3 != 0:
            print("[pre-push] HEAD 树解析失败（%s）⇒ 保守拦推" % (err3[:80] or out3[:80]))
            return RC_CORRUPT
        head_anchor = anchor_from_ls_tree(out3)
    spec_hash_now = ""
    spec_rel = fp.get("spec_rel") or ""
    spec_hash_want = fp.get("spec_hash") or ""
    if spec_hash_want and spec_rel:
        spec_path = os.path.join(ROOT, spec_rel)
        if os.path.isfile(spec_path):
            spec_hash_now = _sha256_file(spec_path)
    rc2, msg = decide_token(fp, new_count, head_anchor, spec_hash_now,
                             trailing_files, trailing_append_only)
    print(msg)
    if rc2 == RC_REJECT:
        rc4, subjects, _ = _git("log", "--reverse", "--format=%h %s",
                                fp_head.strip() + "..HEAD")
        if rc4 == 0 and subjects:
            for ln in subjects.split("\n"):
                print("[pre-push]   追加笔: " + ln[:100])
    return rc2


# 语义正名别名（W1594 锚自指根修后入参为内容锚·保留 v1 名为批内 API 兼容）
decide_token_anchor = decide_token


if __name__ == "__main__":
    sys.exit(main())
