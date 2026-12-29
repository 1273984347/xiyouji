#!/usr/bin/env python3
"""batch_shadow.py — 影子编排器（重构 Phase 1·决策面零副作用·不切主路径）.

对给定 spec 依次运行四个只读决策面并按统一协议落结果：
  1 preflight    python scripts/preflight_check.py --touches <spec touches> --self <W>
  2 check_spec   python scripts/release_prep.py --check-spec <spec>
  3 cascade_dry  python scripts/batch_cascade.py --spec <spec>（缺省即 dry-run）
  4 verify_docs  python scripts/verify_delivery.py --scope docs
零副作用设计：cascade 只跑 dry-run 面；verify 是只读检查。影子结果与真实收官
链（batch_closeout 落 step_artifacts）经 batch_result.diff_results 做结构化对比
（N≥2 批·一个 docs 批+一个 modernization 批·Phase 1 出口判据）。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import batch_result  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _run(cmd, timeout):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="ignore", timeout=timeout)
    return r, int((time.time() - t0) * 1000)



def self_test():
    """内置自检（gate 42 C1 实质调用面）。"""
    assert len(shadow_steps()) == 4
    names = [s[0] for s in shadow_steps()]
    assert names == ["preflight", "check_spec", "cascade_dry", "verify_docs"]
    print("self-test OK: 影子决策面 4 步定义完整")
    return 0

def shadow_steps(touches=None, spec_path=None, batch_no=None):
    """四决策面定义（单源·self_test 与 shadow_run 共用）。"""
    return [
        ("preflight", [sys.executable, "scripts/preflight_check.py",
                       "--touches", touches or "", "--self", batch_no or "W"], 600),
        ("check_spec", [sys.executable, "scripts/release_prep.py",
                        "--check-spec", spec_path or "x.json"], 120),
        ("cascade_dry", [sys.executable, "scripts/batch_cascade.py",
                         "--spec", spec_path or "x.json"], 600),
        ("verify_docs", [sys.executable, "scripts/verify_delivery.py",
                         "--scope", "docs"], 900),
    ]


def shadow_run(spec, batch, out_log=None):
    """决策面影子序列。返回每步 verdict 汇总；结果落 batch_result 协议面。"""
    spec_path = pathlib.Path(ROOT, spec)
    spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
    # 决策面 touches 取 spec file_index_rows 第一格路径
    paths = []
    for row in spec_data.get("file_index_rows", []):
        cells = [c.strip() for c in str(row).strip().strip("|").split("|")]
        if cells and cells[0] and cells[0] != "文件":
            paths.append(cells[0])
    touches = ",".join(sorted(set(paths)))
    steps = shadow_steps(touches, str(spec_path), spec_data["batch"])
    summary = {}
    for name, cmd, timeout in steps:
        r = None
        try:
            r, ms = _run(cmd, timeout)
            verdict = "pass" if r.returncode == 0 else "fail"
            tail = (r.stdout + r.stderr).strip()[-2000:]
        except subprocess.TimeoutExpired:
            ms, verdict, tail = timeout * 1000, "fail", "timeout"
        batch_result.write_result(batch, name, verdict,
                                  exit_code=getattr(r, "returncode", -1)
                                  if r is not None else -1,
                                  mutations=[], writes=[],
                                  duration_ms=ms, root=str(ROOT),
                                  env={"cmd": " ".join(str(c) for c in cmd[:2])})
        summary[name] = verdict
        line = f"[shadow] {name}: {verdict} ({ms}ms)"
        print(line)
        if out_log:
            with pathlib.Path(out_log).open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        if verdict == "fail":
            print(tail)
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", default=None, help="本批 spec json 路径")
    ap.add_argument("--batch", default=None, help="批号（如 W1585）")
    ap.add_argument("--out-log", default=None)
    ap.add_argument("--compare", nargs=2, metavar=("A", "B"),
                    help="对比两批影子结果（等价退出码 0）")
    ap.add_argument("--self-test", action="store_true", dest="self_test")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.spec or not args.batch:
        ap.error("--spec 与 --batch 必填（--self-test 除外）")
    if args.compare:
        old = batch_result.read_results(args.compare[0], str(ROOT))
        new = batch_result.read_results(args.compare[1], str(ROOT))
        diffs = batch_result.diff_results(old, new)
        print(json.dumps({"equivalent": not diffs, "diffs": diffs},
                         ensure_ascii=False, indent=1))
        return 0 if not diffs else 1
    summary = shadow_run(args.spec, args.batch, args.out_log)
    ok = all(v == "pass" for v in summary.values())
    print(json.dumps({"batch": args.batch, "all_pass": ok,
                      "steps": summary}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
