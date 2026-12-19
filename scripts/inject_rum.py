#!/usr/bin/env python3
"""
W390 · P0 埋点注入脚本

遍历 site/ 下所有 *.html，按文件相对站点根目录的深度，
幂等地注入一行 <script defer src=".../js/rum.js"></script> 到 </head> 前。

路径计算使用 os.path.relpath，天然适配：
  - 站点根页 (site/index.html)        -> js/rum.js
  - 一级子目录 (site/data/x.html)     -> ../js/rum.js
  - 更深目录 (site/chapters/a/b.html) -> ../../js/rum.js

幂等：若已包含 "rum.js" 字样则跳过，可重复运行不重复注入。

用法:
  python scripts/inject_rum.py            # 注入
  python scripts/inject_rum.py --check     # 仅报告哪些文件缺 rum.js，不写入

W1511：扫描/注入/统计骨架收敛到 utils/html_inject.py（与 inject_visit_log.py 共享·
行为与输出逐字不变）。
"""

import os
import sys

from utils.html_inject import compute_script_rel_src, inject_script_tag, run_injector

SITE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
RELPATH_FROM_SITE = os.path.join("js", "rum.js")
MARKER = "rum.js"


def compute_rel_src(html_path):
    """返回从 html 所在目录到 js/rum.js 的相对路径（POSIX 分隔符）。"""
    return compute_script_rel_src(SITE_DIR, RELPATH_FROM_SITE, html_path)


def inject(html_path, check_only=False):
    return inject_script_tag(html_path, SITE_DIR, RELPATH_FROM_SITE, MARKER, check_only=check_only)


def main():
    return run_injector(SITE_DIR, RELPATH_FROM_SITE, MARKER, check_only="--check" in sys.argv)


if __name__ == "__main__":
    main()
