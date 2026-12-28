#!/usr/bin/env python3
"""push_mirror_backup.py — 仓库备份链（W1569·T18 方案 a·用户批准）。

把当前 main 推到专用私有备份仓 xiyouji-backup 的 public-mirror 孤儿分支。
推送后 ls-remote 双端校验 SHA 一致；失败/不一致 exit 非 0。

用法：
    python scripts/push_mirror_backup.py                # 推送+校验
    python scripts/push_mirror_backup.py --dry-run      # 只打印将推什么
    python scripts/push_mirror_backup.py --remote <名>   # 默认 private

首次使用（每克隆一次性，同 hooksPath 纪律）：
    git remote add backup https://github.com/1273984347/xiyouji-backup.git

背景（W1569 演练实录）：备份目标原定 xiyouji-private，实推被其服务端 LFS 校验拒
（GH008·307 unknown objects；仓级 LFS 开关 API DELETE/POST 均 404 不可关）⇒ 改建
专用私有仓 xiyouji-backup（LFS 默认关·指针直接收）。

纪律：
- 非阻断设计——备份是冗余防线不是闸门，远端不可达打 WARN 不阻塞收官。
- 推送带 --no-verify：备份推发生在成功推送之后，不应再过 origin 的 pre-push 闸门链
  （W1569 演练实证：钩子链对私有远端跑 LFS 上传/指纹/ci_sim 全部误伤并拒绝）。
- LFS 范围口径：public-mirror 只含 git 历史（LFS 指针形态）——promo 二进制（407 件）不
  推私有仓 LFS（账号共享配额 1GB·挤占会危及公开站图片）；其备份=origin LFS 库+本地
  .git/lfs。改动此口径须用户拍板。
"""
from __future__ import annotations

import argparse
import subprocess
import sys

MAIN_REF = "main"
MIRROR_REF = "public-mirror"
DEFAULT_REMOTE = "backup"


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="主仓 main -> 私有远端 public-mirror 备份推送")
    ap.add_argument("--remote", default=DEFAULT_REMOTE, help="默认 backup（专用备份仓）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    local = run(["git", "rev-parse", MAIN_REF])
    if local.returncode != 0:
        print("FAIL 本地无 main 分支")
        return 2
    sha = local.stdout.strip()

    if args.dry_run:
        print(f"DRY-RUN 将推 {MAIN_REF}({sha[:10]}) -> {args.remote}:{MIRROR_REF}")
        return 0

    push = run(["git", "push", "--no-verify", args.remote, f"{MAIN_REF}:{MIRROR_REF}"])
    if push.returncode != 0:
        print(f"WARN 备份推送失败（非阻断·不阻塞收官）：{push.stderr.strip()[:200]}")
        return 1

    ls = run(["git", "ls-remote", args.remote, MIRROR_REF])
    remote_sha = ls.stdout.split()[0] if ls.stdout.strip() else ""
    if remote_sha == sha:
        print(f"OK 备份已同步 {MAIN_REF}({sha[:10]}) -> {args.remote}:{MIRROR_REF}")
        return 0
    print(f"WARN 备份校验不一致：local={sha[:10]} remote={remote_sha[:10]}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
