#!/usr/bin/env python3
"""build.py — lint_links_rs 构建入口（W1533 ST-05 补位）。

把此前散落在会话中的 `CARGO_TARGET_DIR=... cargo build --release ...` 固化
为仓内可复算入口；默认产物缓存 `tmpe/rust-target`（gitignore），可用
`--path <目录>` 覆盖，便于跨克隆与 CI 复现。

用法（完整可粘贴）：
    python scripts/lint_links_rs/build.py
    python scripts/lint_links_rs/build.py --path D:/xiyouji/tmpe/rust-target
    python scripts/lint_links_rs/build.py --check --check-dir .
    python scripts/lint_links_rs/build.py --run --dir .

--run --dir <目录>：构建后执行 Rust 产物并透传退出码（Makefile links / ci_sim 接入入口）。
--check --check-dir <目录>：构建后对指定目录做 Python/Rust 双轨逐行对拍（0 差异方返回 0）。
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PILOT = Path(__file__).resolve().parent
MANIFEST = PILOT / "Cargo.toml"


def find_cargo():
    """先查 PATH，再查用户 cargo bin（Windows/POSIX 双形态）。"""
    c = shutil.which("cargo")
    if c:
        return c
    home = Path.home() / ".cargo" / "bin"
    for name in ("cargo.exe", "cargo"):
        cand = home / name
        if cand.is_file():
            return str(cand)
    return None


def main():
    ap = argparse.ArgumentParser(description="lint_links_rs 构建入口")
    ap.add_argument("--path", default=str(ROOT / "tmpe" / "rust-target"),
                    help="CARGO_TARGET_DIR 目标目录（默认 tmpe/rust-target·gitignore）")
    ap.add_argument("--run", action="store_true",
                    help="构建后执行 Rust 产物并透传退出码")
    ap.add_argument("--dir", default="site",
                    help="--run 的扫描目录（默认 site；Makefile/ci_sim 传 .）")
    ap.add_argument("--check", action="store_true",
                    help="构建后运行 Python/Rust 双轨逐行对拍")
    ap.add_argument("--check-dir", default="site",
                    help="--check 的对拍目录（默认 site）")
    args = ap.parse_args()
    cargo = find_cargo()
    if not cargo:
        print("[ERROR] 未找到 cargo；请先安装 Rust 工具链（rustup）：https://rustup.rs/", file=sys.stderr)
        return 2
    target_dir = Path(args.path)
    if not target_dir.is_absolute():
        target_dir = (ROOT / target_dir).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env["CARGO_TARGET_DIR"] = str(target_dir)
    cmd = [cargo, "build", "--release", "--manifest-path", str(MANIFEST)]
    t0 = time.perf_counter()
    r = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    for line in (r.stdout + r.stderr).splitlines():
        print(line)
    if r.returncode != 0:
        print("[ERROR] cargo build 失败（退出码 %d）" % r.returncode, file=sys.stderr)
        return r.returncode
    exe = target_dir / "release" / ("lint_links_rs.exe" if os.name == "nt" else "lint_links_rs")
    if not exe.is_file():
        print("[ERROR] 构建成功但找不到产物：%s" % exe, file=sys.stderr)
        return 3
    print("[OK] 产物：%s（%.1f KB）·耗时 %.2fs" % (exe, exe.stat().st_size / 1024,
                                                 time.perf_counter() - t0))
    rv = subprocess.run([cargo, "--version"], capture_output=True, text=True,
                        encoding="utf-8", errors="replace")
    print("[OK] 工具链：%s" % (rv.stdout.strip() or cargo))
    if args.run:
        r = subprocess.run([str(exe), "--dir", args.dir], cwd=str(ROOT))
        return r.returncode
    if args.check:
        py = subprocess.run([sys.executable, str(ROOT / "scripts" / "lint_links.py"), "--dir", args.check_dir],
                            cwd=str(ROOT), capture_output=True)
        rs = subprocess.run([str(exe), "--dir", args.check_dir], cwd=str(ROOT), capture_output=True)
        a = py.stdout.decode("utf-8", "replace").splitlines()
        b = rs.stdout.decode("utf-8", "replace").splitlines()
        diffs = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y]
        ok = py.returncode == rs.returncode and len(a) == len(b) and not diffs
        print("[CHECK] python/rc=%d lines=%d | rust/rc=%d lines=%d | diff=%d => %s"
              % (py.returncode, len(a), rs.returncode, len(b), len(diffs),
                 "PASS" if ok else "FAIL"))
        if diffs:
            print("  首处差异：L%d\n    PY: %s\n    RS: %s" % diffs[0], file=sys.stderr)
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
