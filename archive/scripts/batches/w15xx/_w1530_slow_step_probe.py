#!/usr/bin/env python3
"""_w1530_slow_step_probe.py — W1530（T7 余量 ①③）慢步定界探针（批次可重放·只读主树）

用途：把「收官链两步慢在哪、改造后收益多少」变成一条命令可复算的实测面，
     而不是留在当日会话里（W1523 教训：计时不落盘即失）。

```bash
py -3 archive/scripts/batches/w15xx/_w1530_slow_step_probe.py verify            # ①串行/并行 A-B 对拍 + 写盘普查
py -3 archive/scripts/batches/w15xx/_w1530_slow_step_probe.py mutation 1 3 4    # ③副本串行 vs 分片并发
```

W1530 定界基线（本机 20 核 / 15.6GB·2026-12-23 实跑·本文即取数现场）：
  ① verify --scope full：串行 wall 139.0s（段合计 218.8s）→ jobs=4 **64.2s**（2.17×）；
     jobs=6 66.9s、jobs=8 65.3s ⇒ 墙钟在 4 触底（再加只涨内存，段合计反从 218.8s 涨到 311.3s）。
     写盘普查：88 段全跑前后逐文件 (size, mtime) 比对，唯一写盘者是第 75 段自身截图
     `scripts/output/theme-delta-shots/`（已 gitignore）⇒ 委托段确为纯读函数，可整批并发。
  ② mutation --apply：单副本 49.3s = clone 6.9 + prepare 0.7 + 同步 0.2 + **35 规格串行 39.8**
     + remove 1.7（最长单规格 MUT-014 7.6s）；jobs=3 → **35.7s**、jobs=4 36.6s、jobs=6 34.9s
     ⇒ 副本开工耗时（clone+基线）随并发从 7.6s 涨到 11.2s、规格合计从 39.8s 涨到 62-67s，
     收益在 3 副本触底（每副本约 1GB 磁盘）⇒ 缺省 jobs=3。
输出与串行版逐行等价的判据（脚本内置比对·排除头行与 --profile 计时块）：
  两次运行的 OK/WARN/FAIL 行序列必须完全一致——并行只改执行序，不改报告序。
"""
import os
import subprocess
import sys
import time

SKIP_DIRS = {".git", "tmpe", "node_modules", ".pytest_cache", ".ruff_cache",
             ".mypy_cache", "__pycache__", ".next", ".venv"}


def find_root():
    p = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(p, "pytest.ini")) or os.path.isdir(os.path.join(p, ".git")):
            return p
        up = os.path.dirname(p)
        if up == p:
            raise SystemExit("找不到仓库根（pytest.ini/.git）")


ROOT = find_root()
OUT = os.path.join(ROOT, "tmpe")


def _snap():
    """全树 (size, mtime_ns) 快照——比 `git status` 更能抓到 gitignore 产物的写盘。"""
    out = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            try:
                st = os.stat(p)
            except OSError:
                continue
            out[os.path.relpath(p, ROOT).replace("\\", "/")] = (st.st_size, st.st_mtime_ns)
    return out


def _report_lines(stdout):
    """取报告行序列（剥掉头行与 --profile 计时块——这两处按设计会随并发度变化）。"""
    rows, in_profile = [], False
    for ln in (stdout or "").splitlines():
        if ln.startswith("---- verify_delivery"):
            continue
        if ln.startswith("==== 段耗时排行"):
            in_profile = True
        elif ln.startswith("==== 交付校验汇总"):
            in_profile = False
        if not in_profile and ln.strip():
            rows.append(ln.rstrip())
    return rows


def _verify_once(jobs):
    t0 = time.perf_counter()
    before = _snap()
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "verify_delivery.py"),
                        "--scope", "full", "--profile", "--no-replay", "--jobs", str(jobs)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=ROOT, timeout=3600)
    wall = time.perf_counter() - t0
    after = _snap()
    written = [k for k in set(before) | set(after) if before.get(k) != after.get(k)]
    p = os.path.join(OUT, "w1530_probe_verify_jobs%s.log" % jobs)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(r.stdout or "")
    return {"jobs": jobs, "rc": r.returncode, "wall": round(wall, 1),
            "written": sorted(written), "lines": _report_lines(r.stdout), "log": p}


def cmd_verify():
    os.makedirs(OUT, exist_ok=True)
    base = _verify_once(1)
    par = _verify_once(4)
    same = base["lines"] == par["lines"]
    print("串行 jobs=1 : rc=%d wall=%.1fs 段行数=%d" % (base["rc"], base["wall"], len(base["lines"])))
    print("并行 jobs=4 : rc=%d wall=%.1fs 段行数=%d" % (par["rc"], par["wall"], len(par["lines"])))
    print("报告行逐行等价：%s" % ("YES" if same else "NO（下列为差异行）"))
    if not same:
        if len(base["lines"]) != len(par["lines"]):
            print("  行数不等：%d vs %d（并行漏段/多段的直接证据）"
                  % (len(base["lines"]), len(par["lines"])))
        for a, b in zip(base["lines"], par["lines"], strict=False):
            if a != b:
                print("  - %s\n  + %s" % (a, b))
    print("运行期写盘件（两段各自）：jobs=1 %d 件 / jobs=4 %d 件" % (len(base["written"]), len(par["written"])))
    for k in sorted(set(base["written"]) | set(par["written"]))[:12]:
        print("  ", k)
    return 0 if same else 1


def cmd_mutation(jobs_list):
    lab = os.path.join(ROOT, "scripts", "mutation_lab.py")
    wt = os.path.abspath(os.path.join(ROOT, os.pardir, "xiyouji-mut-probe"))
    for j in jobs_list:
        t0 = time.perf_counter()
        if int(j) == 1:
            # 基准轨：链原形态（单副本 + 显式 --worktree）
            for args in (["git", "worktree", "add", "--detach", wt, "HEAD"],
                         [sys.executable, lab, "--prepare", wt]):
                subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=1800)
            r = subprocess.run([sys.executable, lab, "--apply", "--worktree", wt, "--profile"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               cwd=ROOT, timeout=3600)
            subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT,
                           capture_output=True, timeout=900)
            subprocess.run(["git", "worktree", "prune"], cwd=ROOT, capture_output=True, timeout=300)
        else:
            r = subprocess.run([sys.executable, lab, "--apply", "--jobs", str(j), "--profile"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               cwd=ROOT, timeout=3600)
        wall = time.perf_counter() - t0
        keep = [ln for ln in (r.stdout or "").splitlines()
                if ln.startswith(("[apply] 分片并发", "[apply] 副本耗时", "ran=", "  规格数="))]
        print("jobs=%s wall=%.1fs rc=%d" % (j, wall, r.returncode))
        for ln in keep:
            print("   ", ln)
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if mode == "verify":
        sys.exit(cmd_verify())
    if mode == "mutation":
        sys.exit(cmd_mutation(sys.argv[2:] or ["1", "3"]))
    print(__doc__)
    sys.exit(2)
