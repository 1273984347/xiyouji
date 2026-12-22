#!/usr/bin/env python3
"""gen_sitemap.py — site/sitemap.xml 生成器（W591 SEO 清零）。

方案：docs/superpowers/plans/2026-09-21-demand-side-optimization-master-plan.md WP-C 第 5 条。

规则：
  - 遍历 site/**/*.html，排除常量 EXCLUDE（模板壳/本地工具页/404）
  - <lastmod> 取 git log -1 --format=%cs -- <file>（无 git 历史回落当天日期）
  - priority：根页 0.9 / data/ 0.8 / en/ 0.6；changefreq 统一 monthly
  - 凡页面增删或改标题的批次，收尾须重跑本脚本（写入当批收尾清单）

用法：python scripts/gen_sitemap.py
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SITEMAP = SITE / "sitemap.xml"
BASE = "https://1273984347.github.io/xiyouji/"

EXCLUDE = {
    "_template.html",        # 模板壳
    "data/_shell.html",      # 可视化模板壳
    "rum-viewer.html",       # 本地工具页
    "visit-viewer.html",     # 本地工具页
    "data/81-hardships-view.html",           # 辅助视图页（与现役 sitemap 门禁期望集一致）
    "data/character-relationship-3d-view.html",  # 辅助视图页（同上）
}


def _lastmod_map() -> dict:
    """一次 `git log` 全史扫描建「site 相对路径 → 最后触及日期(%cs)」映射（W1526 根修）。

    病根（④ 实测）：原实现对每页 spawn 一次 `git log -1`（878 页 ⇒ 878 次 Windows 进程
    spawn ≈ 160.9s，index 步 67.4s 的大头）。等价口径：git log 新→旧遍历，路径**首次**
    出现所在 commit 即其最后触及 commit——与逐文件 `git log -1 -- <path>` 同值。
    """
    out = subprocess.run(
        # core.quotePath=false：非 ASCII 路径不加八进制引号（E-201 同族——引号形态会让
        # 中文页 miss 映射 ⇒ 回落 today，实测 12-07 页被判成 12-22）
        ["git", "-c", "core.quotePath=false", "log", "--format=@%cs", "--name-only", "--", "site/"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    ).stdout
    date = ""
    m: dict = {}
    for ln in out.split("\n"):
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith("@"):
            date = ln[1:]
        elif ln not in m:
            m[ln] = date
    return m


def lastmod(repo_rel: str, today: str, mmap: dict | None = None) -> str:
    if mmap is not None:
        out = mmap.get(repo_rel, "")
    else:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", repo_rel],
            cwd=ROOT, capture_output=True, text=True,
        ).stdout.strip()
    # W1215 补笔（CI R3 时区窗根修）：%cs 按本机时区渲染（UTC+8 凌晨提交会比 UTC「超前一天」）
    # ⇒ 钳到 UTC 当天：任何时区的 verify（第 26 槽 R3「lastmod 不晚于当天」）都不判「未来」。
    return min(out, today) if out else today


def main() -> None:
    # W1215 补笔：基准日期一律 **UTC 当天**（原 time.strftime 本地日期在 UTC+8 凌晨
    # 推送时比 CI（UTC runner）的「当天」早一天 ⇒ R3 假红·PR #172 实证）。
    today = time.strftime("%Y-%m-%d", time.gmtime())
    pages = sorted(
        p.relative_to(SITE).as_posix()
        for p in SITE.rglob("*.html")
        if p.relative_to(SITE).as_posix() not in EXCLUDE
    )
    mmap = _lastmod_map()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f"<!-- W591 SEO 清零·sitemap 由 scripts/gen_sitemap.py 生成·{len(pages)} 页面"
        f"（EXCLUDE: {', '.join(sorted(EXCLUDE))}） -->",
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for rel in pages:
        prio = "0.9" if "/" not in rel else ("0.8" if rel.startswith("data/") else "0.6")
        lm = lastmod("site/" + rel, today, mmap)
        lines.append(
            f"  <url><loc>{BASE}{rel}</loc><lastmod>{lm}</lastmod>"
            f"<changefreq>monthly</changefreq><priority>{prio}</priority></url>"
        )
    lines.append("</urlset>")
    # W1348：显式 newline="\n"——默认平台换行会让工作树留 CRLF（与 eol=lf 契约背离·每次重跑留脏）
    SITEMAP.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"[OK] {SITEMAP.relative_to(ROOT)} {len(pages)} URLs")


if __name__ == "__main__":
    sys.exit(main())
