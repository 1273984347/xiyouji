#!/usr/bin/env python3
"""html_inject.py — 站点 HTML 脚本标签注入公共实现（W1511 提取·行为保持）。

背景：`scripts/inject_rum.py` 与 `scripts/inject_visit_log.py` 历史上是 95 行中
80 行逐字重复的两份拷贝（仅目标脚本、MARKER 与文档措辞不同）。W1511 把扫描、相对
路径计算、幂等跳过、`</head>`/`</body>` 前插入、`--check` 只报告、写盘守卫收敛到
本模块；两个入口脚本保留原文件名、原常量名与原输出文案（逐字不变，保脚本覆盖门禁
与既有调用面）。

公共 API：
  compute_script_rel_src(site_dir, rel_script, html_path)  相对 src（POSIX 分隔符）
  inject_script_tag(html_path, site_dir, rel_script, marker, check_only=False, guard=None)
  run_injector(site_dir, rel_script, marker, check_only)   扫描 site 全部 HTML 并打印统计
"""
from __future__ import annotations

import os
import sys

from utils.path_guard import PROJECT_ROOT, make_guard

_GUARD_OPEN = make_guard(PROJECT_ROOT)


def compute_script_rel_src(site_dir, rel_script, html_path):
    """返回从 html 所在目录到 <site_dir>/<rel_script> 的相对路径（POSIX 分隔符）。"""
    target_abs = os.path.join(site_dir, rel_script)
    rel = os.path.relpath(target_abs, os.path.dirname(html_path))
    return rel.replace(os.sep, "/")


def inject_script_tag(html_path, site_dir, rel_script, marker, check_only=False, guard=None):
    """幂等注入一行 script 标签到 html（返回注入结果词：skip/would-inject/injected/no-anchor）。"""
    with open(html_path, encoding="utf-8") as f:
        content = f.read()

    if marker in content:
        return "skip"  # 已注入，幂等跳过

    rel_src = compute_script_rel_src(site_dir, rel_script, html_path)
    tag = '  <script defer src="%s"></script>\n' % rel_src

    # 优先注入到 </head> 前；无 head 则退到 </body> 前；都没有则跳过
    if "</head>" in content or "</HEAD>" in content:
        anchor = "</head>" if "</head>" in content else "</HEAD>"
        new_content = content.replace(anchor, tag + anchor, 1)
    elif "</body>" in content or "</BODY>" in content:
        anchor = "</body>" if "</body>" in content else "</BODY>"
        new_content = content.replace(anchor, tag + anchor, 1)
    else:
        return "no-anchor"

    if check_only:
        return "would-inject"

    opener = guard or _GUARD_OPEN
    with opener(html_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    return "injected"


def run_injector(site_dir, rel_script, marker, check_only):
    """扫描 site_dir 下全部 .html 并逐页注入；输出文案与历史两脚本逐字一致。"""
    html_files = []
    for root, _dirs, files in os.walk(site_dir):
        for fn in files:
            if fn.endswith(".html"):
                html_files.append(os.path.join(root, fn))
    html_files.sort()

    stats = {"injected": 0, "skip": 0, "no-anchor": 0, "would-inject": 0}
    for hp in html_files:
        rel = os.path.relpath(hp, site_dir)
        result = inject_script_tag(hp, site_dir, rel_script, marker, check_only=check_only)
        stats[result] = stats.get(result, 0) + 1
        if result in ("injected", "would-inject", "no-anchor"):
            print("[%s] %s" % (result, rel))

    print("\n=== 统计 ===")
    print("  扫描文件数: %d" % len(html_files))
    print("  注入/待注入: %d" % (stats["injected"] + stats["would-inject"]))
    print("  已跳过(幂等): %d" % stats["skip"])
    print("  无锚点(跳过): %d" % stats["no-anchor"])
    if check_only:
        print("(check-only 模式，未写入任何文件)")
    return stats


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.stderr.write("html_inject 是公共模块，请调用 scripts/inject_rum.py 或 inject_visit_log.py\n")
        sys.exit(2)
