#!/usr/bin/env python3
"""
W403 · 本地访问记录注入脚本（localStorage 自建基线）

遍历 site/ 下所有 *.html，按文件相对站点根目录的深度，
幂等地注入一行 <script defer src=".../js/visit-log.js"></script> 到 </head> 前。

路径计算使用 os.path.relpath，天然适配：
  - 站点根页 (site/index.html)        -> js/visit-log.js
  - 一级子目录 (site/data/x.html)     -> ../js/visit-log.js
  - 更深目录 (site/chapters/a/b.html) -> ../../js/visit-log.js

幂等：若已包含 "visit-log.js" 字样则跳过，可重复运行不重复注入。

用法:
  python scripts/inject_visit_log.py             # 注入
  python scripts/inject_visit_log.py --check      # 仅报告哪些文件缺注入，不写入

W1511：扫描/注入/统计骨架收敛到 utils/html_inject.py（与 inject_rum.py 共享·
行为与输出逐字不变）。
"""

import os
import sys

from utils.html_inject import compute_script_rel_src, inject_script_tag, run_injector

SITE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
RELPATH_FROM_SITE = os.path.join("js", "visit-log.js")
# 精确匹配已注入的 script 标签闭合特征（避免正文提到 visit-log.js 的伪幂等）
MARKER = 'visit-log.js"></script>'


def compute_rel_src(html_path):
    """返回从 html 所在目录到 js/visit-log.js 的相对路径（POSIX 分隔符）。"""
    return compute_script_rel_src(SITE_DIR, RELPATH_FROM_SITE, html_path)


def inject(html_path, check_only=False):
    return inject_script_tag(html_path, SITE_DIR, RELPATH_FROM_SITE, MARKER, check_only=check_only)


def main():
    return run_injector(SITE_DIR, RELPATH_FROM_SITE, MARKER, check_only="--check" in sys.argv)


if __name__ == "__main__":
    main()
