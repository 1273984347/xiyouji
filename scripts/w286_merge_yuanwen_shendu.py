#!/usr/bin/env python3
"""自锁墓碑：w286_merge_yuanwen_shendu.py 已退役，禁止重跑。

原脚本曾批量合并 A1 深度解读，重跑会使 SD 编号再次错位（原 AGENTS 铁律 9）。
2026-12-26 合并后收尾将其转为机器自锁：任何调用一律拒绝退出，
以检查替代散文纪律。原实现见 git 历史。
"""

import sys


def main() -> int:
    print(
        "拒绝运行：w286_merge_yuanwen_shendu.py 已退役并自锁。\n"
        "重跑会使 A1 深度解读 SD 编号再次错位。如确需同类批量合并，"
        "请新写带防重跑锁的脚本并经作者批准，不得复活本脚本。",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
