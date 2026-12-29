#!/usr/bin/env python3
"""batch_result.py — 统一结构化结果协议（重构 Phase 1·stdlib only）.

每步统一落 `scripts/output/_results/<batch>/<step>.json`；编排器（Phase 4）
只认本协议，不信 shell 管道退出码。可比/排除字段来自 Phase 0 基线冻结记录 §七
（黄金样本终版）：diff 只看可比字段，时间戳/耗时/随机序不进判据——防重放假红。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from datetime import UTC, datetime

RESULTS_DIR = "scripts/output/_results"

# 可比字段（Phase 0 §七终版）
COMPARABLE = ["verdict", "exit_code", "mutations", "writes", "step"]
# 排除字段（落盘但不进 diff 判据）
EXCLUDED = ["ts", "duration_ms", "env"]


def _dir(root, batch):
    return pathlib.Path(root) / RESULTS_DIR / batch


def write_result(batch, step, verdict, exit_code=0, log_path=None,
                 mutations=None, writes=None, duration_ms=0, root=None,
                 env=None):
    """落盘一步结构化结果，返回文件路径。verdict ∈ {pass, fail, skip}。"""
    d = _dir(root or pathlib.Path(__file__).resolve().parent.parent, batch)
    d.mkdir(parents=True, exist_ok=True)
    rec = {
        "step": step,
        "batch": batch,
        "verdict": verdict,
        "exit_code": exit_code,
        "mutations": mutations or [],
        "writes": writes or [],
        "log_path": log_path or "",
        "duration_ms": duration_ms,
        "ts": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "env": env or {},
    }
    p = d / f"{step}.json"
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + "\n",
                 encoding="utf-8")
    return p


def read_results(batch, root=None):
    d = _dir(root or pathlib.Path(__file__).resolve().parent.parent, batch)
    out = {}
    if d.is_dir():
        for p in sorted(d.glob("*.json")):
            out[p.stem] = json.loads(p.read_text(encoding="utf-8"))
    return out


def _comparable_view(rec):
    return {k: rec.get(k) for k in COMPARABLE}


def diff_results(old, new, only_steps=None):
    """两组结果按可比字段结构化 diff（排除字段不进判据）。

    返回差异列表：[] = 等价（影子对比一致的判据）。
    """
    diffs = []
    steps = sorted(set(old) | set(new))
    if only_steps:
        steps = [s for s in steps if s in only_steps]
    for step in steps:
        a, b = old.get(step), new.get(step)
        if a is None or b is None:
            diffs.append({"step": step, "kind": "missing",
                          "in": "old" if a else "new"})
            continue
        va, vb = _comparable_view(a), _comparable_view(b)
        for k in COMPARABLE:
            if va.get(k) != vb.get(k):
                diffs.append({"step": step, "kind": "field", "field": k,
                              "old": va.get(k), "new": vb.get(k)})
    return diffs



def self_test():
    """内置自检（gate 42 C1 实质调用面）。"""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        write_result("WSELF", "step", "pass", writes=["a"], root=td)
        recs = read_results("WSELF", root=td)
        assert recs["step"]["verdict"] == "pass"
        assert diff_results(recs, recs) == []
    print("self-test OK: 协议读写与 diff 往返一致")
    return 0

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--show", metavar="BATCH", help="打印批次全部步骤结果")
    ap.add_argument("--diff", nargs=2, metavar=("OLD_BATCH", "NEW_BATCH"),
                    help="两批结果按可比字段 diff（影子对比判据）")
    ap.add_argument("--root", default=None)
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    args = ap.parse_args(argv)
    root = args.root
    if args.self_test:
        return self_test()
    if args.show:
        print(json.dumps(read_results(args.show, root),
                         ensure_ascii=False, indent=1))
        return 0
    if args.diff:
        old, new = args.diff
        diffs = diff_results(read_results(old, root), read_results(new, root))
        print(json.dumps({"equivalent": not diffs, "diffs": diffs},
                         ensure_ascii=False, indent=1))
        return 0 if not diffs else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
