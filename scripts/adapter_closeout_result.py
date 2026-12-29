#!/usr/bin/env python3
"""adapter_closeout_result.py — 收官链→result.json 协议适配器（Phase 1·外置零侵入）.

不改动 batch_closeout.py 一个字节：读取收官链已落盘的两个事实源——
  1. scripts/output/_w<N>_step_artifacts.json（steps/step_seconds·链内产物面）
  2. 收官链 stdout 日志（--log 传入·提取各步 PASS/FAIL 与 mutation 明细）
转写为 batch_result 协议结果面（scripts/output/_results/<batch>/*.json）。
Phase 2/4 编排器接管后，本适配器职责并入编排器；现作为影子采集器使用。

用法：python scripts/adapter_closeout_result.py --batch W1584 --log <closeout.log>
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import batch_result  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

MUT_RE = re.compile(
    r'\{"id": "(MUT-\d+)", "status": "(ok|bad)", "exit": (-?\d+), '
    r'"expect": "(PASS|FAIL)", "turned_red": (true|false)')


def mutate_records(text):
    """从日志提取 mutation 明细（可比字段 mutations[] 的元素）。"""
    out = []
    for m in MUT_RE.finditer(text):
        out.append({"id": m.group(1), "status": m.group(2),
                    "expect": m.group(4), "turned_red": m.group(5) == "true"})
    return out


def _verdict_from_text(text):
    # closestatus/gate 的失败形态：「FAIL 步 <name>」/「PASS」
    m = re.search(r'\[(closeout|mutation|gate|sync)\].*FAIL 步 (\w+)', text)
    return m.group(2) if m else None



def self_test():
    """内置自检（gate 42 C1 实质调用面）。"""
    lines = [
        "[mutation] ran=1 bad=0",
        '{"id": "MUT-999", "status": "ok", "exit": 1, '
        '"expect": "FAIL", "turned_red": true, "marker": "m"}',
        "[closeout] FAIL 步 closestatus",
    ]
    synthetic = "\n".join(lines)
    recs = mutate_records(synthetic)
    assert recs and recs[0]["id"] == "MUT-999" and recs[0]["turned_red"]
    assert _verdict_from_text(synthetic) == "closestatus"
    print("self-test OK: mutation 明细与 FAIL 步提取正常")
    return 0

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--batch", default=None)
    ap.add_argument("--log", default=None, help="收官链 stdout 日志")
    ap.add_argument("--strict", action="store_true",
                    help="日志含 FAIL 步时 verdict=fail（缺省按步产物面判 pass）")
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.batch or not args.log:
        ap.error("--batch 与 --log 必填（--self-test 除外）")
    art = pathlib.Path(ROOT, f"scripts/output/_{args.batch[1:].lower()}_step_artifacts.json")
    if not art.exists():
        # 批号形态 W### → _w###_step_artifacts.json
        art = pathlib.Path(ROOT, f"scripts/output/_{args.batch.lower()}_step_artifacts.json")
    text = pathlib.Path(args.log).read_text(encoding="utf-8", errors="ignore")
    mutations = mutate_records(text)
    secs = {}
    steps_written = []
    if art.exists():
        data = json.loads(art.read_text(encoding="utf-8"))
        secs = data.get("step_seconds", {})
        for step, files in (data.get("steps") or {}).items():
            batch_result.write_result(
                args.batch, step, "pass", exit_code=0,
                mutations=mutations if step == "mutation" else [],
                writes=files or [],
                duration_ms=int(secs.get(step, 0) * 1000), root=str(ROOT))
            steps_written.append(step)
    bad = _verdict_from_text(text)
    if bad:
        batch_result.write_result(args.batch, bad, "fail", exit_code=1,
                                  mutations=mutations, writes=[],
                                  duration_ms=int(secs.get(bad, 0) * 1000),
                                  root=str(ROOT))
        steps_written.append(bad + "(fail)")
    print(json.dumps({"batch": args.batch, "steps": steps_written,
                      "mutations": len(mutations),
                      "strict_fail": bad}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
