#!/usr/bin/env python3
"""W1531（前提审计 R2/B3·E-220 机判化）：pre-push 比对 gate 树指纹/令牌。

E-220「一次 push 带齐全部内容禁中途追加 commit」此前是纯纪律——W1530 实证：
pre_push_gate 05:04 全绿（210s）后 6 小时追加 fix 笔（重建 4 页 reader 未跟
gen_rss），第 73 槽 rss 落红溜过 pre-push 快档（FAST_GATES 五关键槽位不含
reader/RSS 新鲜度）⇒ 「gate 验过的树 = 待推的树」这一前提是裸前提。

判据（W1594 升级为令牌 schema 2·W1321 语义锚暂存态）：
  pre_push_gate.py 全绿时落盘 scripts/output/_prepush_gate_fingerprint.json：
    - schema 2：head + content_tree（`git write-tree`＝gate 时点暂存态树）+
      spec_hash（顶段批号 spec 文件 sha256）；
    - legacy：仅 head（渐进兼容·只按笔数规则）。
  本脚本在 pre-push 比对——gate 后新增提交（``git rev-list --count <head>..HEAD``）：
    ≥2 笔                → 拒推（W1531 原规则）
    ≤1 笔 + content_tree → 待推树（HEAD^{tree}）必须 == content_tree：
                            gate 后「暂存改写」再提交 ⇒ 树变 ⇒ 拒推（§7 注入 5）
    ≤1 笔 + spec_hash    → spec 文件必须与 gate 时点一致（被改写 ⇒ 拒推）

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
import subprocess
import sys

FINGERPRINT = os.path.join("scripts", "output", "_prepush_gate_fingerprint.json")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RC_PASS = 0
RC_REJECT = 1
RC_MISSING = 2
RC_CORRUPT = 3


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


def decide_token(fp, new_count, head_tree, spec_hash_now):
    """schema-2 令牌判定（W1594·纯函数供单测）。

    fp=None → 渐进；content_tree 缺失（legacy）→ 退化笔数规则；
    注入 5：gate 后「暂存改写」再提交 ⇒ head_tree ≠ content_tree ⇒ 拒推；
    spec 改写 ⇒ spec_hash 不一致 ⇒ 拒推。
    """
    if fp is None:
        return RC_MISSING, ("[pre-push] 未找到 gate 树指纹（渐进启用不拦）——"
                            "建议推送前跑 python scripts/pre_push_gate.py")
    if new_count > 1:
        return RC_REJECT, ("[pre-push] 拒推：gate 后新增 %d 笔——gate 验过的树 ≠ 待推的树"
                           "（E-220 禁中途追加·W1530 实证形态）⇒ 重跑 python scripts/pre_push_gate.py"
                           % new_count)
    tree = fp.get("content_tree") or ""
    if not tree:
        return RC_PASS, ("[pre-push] gate 树指纹比对通过（gate 后新增 %d 笔·legacy 指纹仅笔数规则）"
                         % new_count)
    if head_tree != tree:
        return RC_REJECT, ("[pre-push] 拒推：待推树 ≠ gate 验过的暂存态（W1321 语义·§7 注入 5）"
                           "——gate 后内容被改写 ⇒ 重跑 python scripts/pre_push_gate.py")
    want = fp.get("spec_hash") or ""
    rel = fp.get("spec_rel") or "spec"
    if want and spec_hash_now and spec_hash_now != want:
        return RC_REJECT, ("[pre-push] 拒推：spec 在 gate 后被改写（%s）⇒ 重跑 "
                           "python scripts/pre_push_gate.py" % rel)
    return RC_PASS, ("[pre-push] gate 令牌比对通过（暂存态树+spec 锚一致·gate 后新增 %d 笔）"
                     % new_count)


def _git(*args):
    p = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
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
    fp2 = {"content_tree": "T1", "spec_hash": "S1", "spec_rel": "spec.json"}
    tok_cases = [
        ("令牌树一致放行", (fp2, 1, "T1", "S1"), RC_PASS),
        ("令牌树改写拒推(注入5)", (fp2, 1, "T2", "S1"), RC_REJECT),
        ("令牌spec改写拒推", (fp2, 1, "T1", "S2"), RC_REJECT),
        ("令牌双笔拒推", (fp2, 2, "T1", "S1"), RC_REJECT),
        ("legacy令牌退化笔数", ({"head": "abc"}, 1, "T1", "S1"), RC_PASS),
        ("令牌缺指纹渐进", (None, 1, "T1", "S1"), RC_MISSING),
    ]
    for name, args, want in tok_cases:
        got = decide_token(*args)[0]
        if got != want:
            fails.append("%s: want %d got %d" % (name, want, got))
    print("self-test: %d/%d 通过" % (len(cases) + len(tok_cases) - len(fails),
                                     len(cases) + len(tok_cases)))
    return 1 if fails else 0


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
    head_tree = ""
    if fp.get("content_tree"):
        rc3, out3, err3 = _git("rev-parse", "HEAD^{tree}")
        if rc3 != 0:
            print("[pre-push] HEAD 树解析失败（%s）⇒ 保守拦推" % (err3[:80] or out3[:80]))
            return RC_CORRUPT
        head_tree = out3
    spec_hash_now = ""
    spec_rel = fp.get("spec_rel") or ""
    spec_hash_want = fp.get("spec_hash") or ""
    if spec_hash_want and spec_rel:
        spec_path = os.path.join(ROOT, spec_rel)
        if os.path.isfile(spec_path):
            spec_hash_now = _sha256_file(spec_path)
    rc2, msg = decide_token(fp, new_count, head_tree, spec_hash_now)
    print(msg)
    if rc2 == RC_REJECT:
        rc4, subjects, _ = _git("log", "--reverse", "--format=%h %s",
                                fp_head.strip() + "..HEAD")
        if rc4 == 0 and subjects:
            for ln in subjects.split("\n"):
                print("[pre-push]   追加笔: " + ln[:100])
    return rc2


if __name__ == "__main__":
    sys.exit(main())
