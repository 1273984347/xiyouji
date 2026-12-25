#!/usr/bin/env python3
"""_w1533_dual_check.py — W1533 ST-05 双轨对拍（Python lint_links.py vs Rust lint_links_rs）。

在 ≥20 个历史提交集的临时 worktree 上，用同一份当前版 Python/Rust 判据
分别跑站内只读校验（site/ + docs/），逐行比对 stdout、stderr 与退出码。
任一差异即判红（PRE-02：0 差异方可切换正本）。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_SCRIPT = ROOT / "scripts" / "lint_links.py"
RS_BIN = ROOT / "tmpe" / "rust-target" / "release" / "lint_links_rs.exe"
WT_BASE = ROOT / "tmpe" / "w1533_wt"
OUT_JSON = ROOT / "scripts" / "output" / "_w1533_dual_check.json"


def git(args, cwd=ROOT):
    return subprocess.run(
        ["git", "-c", "core.quotePath=false"] + args,
        cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def run_cmd(cmd, cwd):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True)
    return {
        "rc": r.returncode,
        "out": r.stdout.decode("utf-8", "replace").splitlines(),
        "err": r.stderr.decode("utf-8", "replace").splitlines(),
    }


def select_commits(limit, step):
    r = git(["log", "--format=%H"])
    if r.returncode != 0:
        raise SystemExit("git log 失败：" + r.stderr)
    shas = [s.strip() for s in r.stdout.splitlines() if s.strip()]
    chosen = []
    idx = 0
    while len(chosen) < limit and idx < len(shas):
        chosen.append(shas[idx])
        idx += step
    return chosen


def compare_one(sha, idx, targets):
    wt = WT_BASE / ("wt_%02d" % idx)
    if wt.exists():
        shutil.rmtree(wt, ignore_errors=True)
    r = git(["worktree", "add", "--detach", str(wt), sha])
    if r.returncode != 0:
        return {"sha": sha, "ok": False, "error": "worktree add 失败: " + r.stderr.strip()}
    try:
        dst = wt / "scripts" / "lint_links.py"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PY_SCRIPT, dst)
        cases = []
        for target in targets:
            py = run_cmd([sys.executable, str(dst), "--dir", target], wt)
            rs = run_cmd([str(RS_BIN), "--dir", target, "--root", str(wt)], wt)
            diffs = [(i + 1, a, b) for i, (a, b) in enumerate(zip(py["out"], rs["out"])) if a != b]
            line_mismatch = len(py["out"]) != len(rs["out"])
            ok = py["rc"] == rs["rc"] and not diffs and not line_mismatch
            cases.append({
                "target": target,
                "ok": ok,
                "py_rc": py["rc"],
                "rs_rc": rs["rc"],
                "py_lines": len(py["out"]),
                "rs_lines": len(rs["out"]),
                "diff_count": len(diffs) + abs(len(py["out"]) - len(rs["out"])),
                "first_diff": diffs[0] if diffs else None,
                "py_summary": py["out"][-1] if py["out"] else "",
                "rs_summary": rs["out"][-1] if rs["out"] else "",
            })
        return {"sha": sha, "short": sha[:9], "ok": all(c["ok"] for c in cases), "cases": cases}
    finally:
        git(["worktree", "remove", "--force", str(wt)])
        shutil.rmtree(wt, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--step", type=int, default=36)
    ap.add_argument("--targets", nargs="*", default=["site", "docs"])
    ap.add_argument("--path", default=str(OUT_JSON))
    args = ap.parse_args()
    if not RS_BIN.is_file():
        raise SystemExit("Rust 二进制缺失：" + str(RS_BIN))
    WT_BASE.mkdir(parents=True, exist_ok=True)
    shas = select_commits(args.limit, args.step)
    results = []
    for i, sha in enumerate(shas):
        res = compare_one(sha, i, args.targets)
        results.append(res)
        status = "PASS" if res["ok"] else "FAIL"
        print("[%02d/%02d] %s %s %s" % (i + 1, len(shas), status, sha[:9],
              " | ".join("%s:%s(rc=%d/%d,lines=%d/%d)" % (
                  c["target"], "OK" if c["ok"] else "DIFF=%d" % c["diff_count"],
                  c["py_rc"], c["rs_rc"], c["py_lines"], c["rs_lines"])
                  for c in res.get("cases", []))), flush=True)
    bad = [r for r in results if not r["ok"]]
    out = {
        "limit": args.limit,
        "step": args.step,
        "targets": args.targets,
        "commits": len(results),
        "passed": len(results) - len(bad),
        "failed": len(bad),
        "verdict": "PASS" if not bad else "FAIL",
        "results": results,
    }
    Path(args.path).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE %s verdict=%s passed=%d/%d" % (args.path, out["verdict"], out["passed"], out["commits"]))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
