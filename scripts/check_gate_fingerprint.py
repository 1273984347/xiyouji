#!/usr/bin/env python3
"""W1531（前提审计 R2/B3·E-220 机判化）：pre-push 比对 gate 树指纹。

E-220「一次 push 带齐全部内容禁中途追加 commit」此前是纯纪律——W1530 实证：
pre_push_gate 05:04 全绿（210s）后 6 小时追加 fix 笔（重建 4 页 reader 未跟
gen_rss），第 73 槽 rss 落红溜过 pre-push 快档（FAST_GATES 五关键槽位不含
reader/RSS 新鲜度）⇒ 「gate 验过的树 = 待推的树」这一前提是裸前提。

判据：pre_push_gate.py 全绿时落盘 scripts/output/_prepush_gate_fingerprint.json
（head=gate 时点 HEAD）；本脚本在 pre-push 比对——gate 后新增提交（
``git rev-list --count <fp.head>..HEAD``）：
  0/1 笔  → 放行（1 笔 = gate→safe_commit 常态；0 笔 = HEAD 未动或回退）
  ≥2 笔   → 拒推：gate 验过的树 ≠ 待推的树，重跑 python scripts/pre_push_gate.py

退出码（.githooks/pre-push 按此分流）：
  0 = 放行           1 = 拒推（≥2 笔）
  2 = 指纹缺失（渐进启用·WARN 不拦——首次部署/指纹被清理时容错）
  3 = 指纹损坏或 git 异常（保守拦·重跑 pre_push_gate 即解）

边界：判据只数「gate 后新增笔数」，不校验提交内容（内容面由 verify/pytest 承载）；
指纹文件属生成物（output/），不手改——改了就是 3 号出口的语义。
"""
from __future__ import annotations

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
    """纯函数判定（供单测）：(fp_head 是否取到, gate 后新增笔数) → (退出码, 文案)。

    口径：0/1 笔放行——1 笔是「gate 验工作树 → safe_commit 打包」的常态单笔；
    ≥2 笔即 E-220 点名的「中途追加」形态（W1530 实证两笔）。
    """
    if fp_head is None:
        return RC_MISSING, ("[pre-push] 未找到 gate 树指纹（渐进启用不拦）——"
                            "建议推送前跑 python scripts/pre_push_gate.py")
    if new_count <= 1:
        return RC_PASS, ("[pre-push] gate 树指纹比对通过（gate 后新增 %d 笔）" % new_count)
    return RC_REJECT, ("[pre-push] 拒推：gate 后新增 %d 笔——gate 验过的树 ≠ 待推的树"
                       "（E-220 禁中途追加·W1530 实证形态）⇒ 重跑 python scripts/pre_push_gate.py"
                       % new_count)


def _git(*args):
    p = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def _self_test():
    """W1531：decide 判定矩阵自检（该红时真红——MAINTAINING 判据纪律）。"""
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
    print("self-test: %d/%d 通过" % (len(cases) - len(fails), len(cases)))
    return 1 if fails else 0


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        return _self_test()
    if not os.path.isfile(os.path.join(ROOT, FINGERPRINT)):
        rc, msg = decide(None, 0)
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
    rc2, msg = decide(fp_head, new_count)
    print(msg)
    if rc2 == RC_REJECT:
        rc3, subjects, _ = _git("log", "--reverse", "--format=%h %s",
                                fp_head.strip() + "..HEAD")
        if rc3 == 0 and subjects:
            for ln in subjects.split("\n"):
                print("[pre-push]   追加笔: " + ln[:100])
    return rc2


if __name__ == "__main__":
    sys.exit(main())
