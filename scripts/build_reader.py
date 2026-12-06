r"""
build_reader.py — 站内阅读器渲染器（W593 单板块 → W660 多板块映射驱动）

板块表（SECTIONS）驱动：六源目录 → reader 子目录；01 逐回保留 chNNN 命名与
prev/next 连载语义，02-06 按文件名排序 prev/next；reader/index.html 升级六板块分组目录。

链接改写规则（W593 四规则 + W660 扩充·深度感知）：
  ① 板块内 md 互链 → 同目录 .html（01 的 第NNN回-*.md → chNNN.html；README.md 除外→blob）
  ② 跨板块 docs md → {up}{sub}/{name}.html（01 → {up}chNNN.html）
  ③ site 资源 ../../site/… → {up}data/…
  ③b 非六板块 docs（00-导读/07-09/10/治理/模板）→ GitHub blob（站外保留）
  ④ http/锚点保持
未识别 .md 链接 → 残留清单（非零退出）。

用法：python scripts/build_reader.py            # 全量渲染 01-06
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "reader"
BLOB = "https://github.com/1273984347/xiyouji/blob/main/docs/"
REPO_BLOB = "https://github.com/1273984347/xiyouji/blob/main/"
BASE = "https://1273984347.github.io/xiyouji/"
OG_IMAGE = BASE + "static/img/og-cover-ink-zh.jpg"   # W880：reader 生成器仅产出中文页 → 取中文站分享图

# 板块表：源目录名 → (子目录, 板块标题)。01 特殊：chNNN 命名+数字 prev/next。
SECTIONS = [
    ("01-全书逐回解读", "", "逐回解读"),
    ("02-人物深度分析", "people", "人物深度"),
    ("03-主题与情节专题", "themes", "主题专题"),
    ("04-文化与历史背景", "culture", "文化背景"),
    ("05-诗词歌赋", "poetry", "诗词歌赋"),
    ("06-个人随笔", "essays", "个人随笔"),
]
SUB = {src: sub for src, sub, _ in SECTIONS}
BOARD_DIRS = {src for src, _, _ in SECTIONS}

STYLE = """
  /* —— 间距口径（W1419 固化·改样式前先读）——
     · 组件间距一律取令牌：小值区 6/10/14/16/18 → --sp-6…--sp-18（值命名·W1418）；
       网格档 2/4/8/12/20/24/32/40/48/64/80/96 → --space-1…12（序号命名·**序号即契约·勿重排**）。
     · 下列 6 类是本阅读器的**版式呼吸**特值，不属间距刻度、**有意保留**（勿顺手归并）：
       28px 导航下距 / 34px 标题上距 / 26px 小节下距 / 36px 页脚上距 / 44px 分块上距与空态 / 72px 版尾底距。
       依据：这些值随正文 17px × 行高 1.9 ≈ 32px 的呼吸节奏派生，按 4px 栅格归并会破坏阅读版面的垂直韵律。
     · 徽标类微调（3px / 5px / 9px）为标签内垂直配平，随字号变化，同样保留。
     · 新增样式**禁写裸 px 间距**；确需新特值，须在本段登记并写明版式理由。 */  .reader-wrap { max-width: var(--container-read); margin: 0 auto; padding: 0 var(--sp-16) 72px; }
  .reader-topnav { display: flex; flex-wrap: wrap; gap: var(--sp-14); align-items: center;
    padding: var(--sp-14) 0; border-bottom: 1px solid var(--line); margin-bottom: 28px;
    font-size: 14px; }
  .reader-topnav a { color: var(--accent-text); text-decoration: none; }
  .reader-topnav a:hover { text-decoration: underline; }
  .reader-topnav .brand { color: var(--ink); font-weight: 700; }
  .reader-body { font-family: var(--font-serif, serif); color: var(--ink);
    line-height: 1.9; font-size: 17px; }
  .reader-body h1 { font-size: 28px; line-height: var(--leading-tight); margin: var(--space-4) 0 var(--space-5); }
  .reader-body h2 { font-size: 21px; margin: 34px 0 var(--space-4); padding-left: var(--sp-10);
    border-left: 3px solid var(--accent); }
  .reader-body h3 { font-size: 18px; margin: var(--space-6) 0 var(--sp-10); }
  .reader-body blockquote { margin: var(--sp-14) 0; padding: var(--space-3) var(--sp-14); color: var(--ink-soft);
    background: var(--paper-warm, var(--paper)); border-left: 3px solid var(--ink-faint); }
  .reader-body a { color: var(--accent-text); }
  .reader-body hr { border: 0; border-top: 1px solid var(--line); margin: var(--space-7) 0; }
  .reader-meta { color: var(--ink-soft); font-size: 13px; margin: 0 0 26px; }
  .reader-pn { display: flex; justify-content: space-between; gap: var(--space-4); margin-top: 44px;
    padding-top: var(--sp-18); border-top: 1px solid var(--line); font-size: 15px; }
  .reader-pn a { color: var(--accent-text); text-decoration: none; }
  .reader-pn a:hover { text-decoration: underline; }
  .reader-pn .off { color: var(--ink-faint); }
  .reader-idx { list-style: none; padding: 0; margin: var(--space-6) 0 0;
    display: grid; grid-template-columns: 1fr; gap: var(--space-1); }
  @media (min-width: 640px) { .reader-idx { grid-template-columns: 1fr 1fr; } }
  .reader-idx a { display: block; padding: 9px var(--space-4); color: var(--ink); text-decoration: none;
    border: 1px solid var(--line); border-radius: var(--radius-sm, 4px); font-size: 14px; }
  .reader-idx a:hover { border-color: var(--accent); color: var(--accent-text); }
  .reader-idx .no { color: var(--ink-faint); font-family: var(--font-mono, monospace); margin-right: var(--space-3); }
  .reader-group { margin: 34px 0 var(--space-3); font-size: 19px; font-weight: 700; color: var(--ink);
    border-bottom: 2px solid var(--accent); padding-bottom: var(--sp-6); }
  /* W847 阅读页体验封装：工具条 / 进度条 / 折叠段 / 每页反馈 */
  .reader-toolbar { display: flex; flex-wrap: wrap; gap: var(--sp-10); align-items: center;
    justify-content: space-between; margin: 0 0 var(--space-5); padding: var(--space-3) var(--sp-10);
    border: 1px solid var(--line); border-radius: var(--radius-sm, 4px);
    font-size: 13px; color: var(--ink-soft); }
  .reader-toolbar .grp { display: flex; align-items: center; gap: var(--sp-6); }
  .reader-toolbar button { font: inherit; color: var(--ink); background: transparent;
    border: 1px solid var(--line); border-radius: var(--radius-sm, 4px);
    padding: 3px var(--sp-10); cursor: pointer; }
  .reader-toolbar button:hover { border-color: var(--accent); color: var(--accent-text); }
  .reader-toolbar button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent-text); }
  .reader-progress { position: fixed; top: 0; left: 0; height: 3px; width: 0;
    background: var(--accent); z-index: 50; }
  .reader-body details.reader-fold { margin: var(--sp-18) 0; border: 1px solid var(--line);
    border-left: 3px solid var(--accent); border-radius: var(--radius-sm, 4px);
    background: var(--paper-warm, var(--paper)); }
  .reader-body details.reader-fold > summary { cursor: pointer; padding: var(--sp-10) var(--sp-14);
    font-size: 21px; font-weight: 700; color: var(--ink); }
  .reader-body details.reader-fold > summary::before { content: "▸ "; color: var(--accent); }
  .reader-body details.reader-fold[open] > summary::before { content: "▾ "; }
  .reader-body details.reader-fold[open] > summary { border-bottom: 1px solid var(--line); }
  .reader-fold-body { padding: var(--sp-6) var(--sp-14) var(--sp-10); }
  .reader-feedback { margin-top: 44px; padding: var(--sp-18) 0 var(--space-3); border-top: 1px solid var(--line);
    font-size: 14px; color: var(--ink-soft); }
  .reader-feedback .fb-row { display: flex; flex-wrap: wrap; gap: var(--sp-10); align-items: center;
    margin-top: var(--sp-10); }
  .reader-feedback a { color: var(--ink); text-decoration: none; border: 1px solid var(--line);
    border-radius: var(--radius-sm, 4px); padding: 5px var(--sp-14); }
  .reader-feedback a:hover { border-color: var(--accent); color: var(--accent-text); }
  /* W888：百回母版插画（浅底宣纸版·暗色模式下隐藏——浅底图贴深底会成亮斑） */
  .chapter-plate { margin: 28px auto 36px; max-width: 420px; }
  .chapter-plate img { width: 100%; height: auto; display: block; opacity: .92; }
  html[data-theme="dark"] .chapter-plate { display: none; }
"""


# W847 AC-22：这些 H2 段在章节页折叠为 <details>（其余板块页无同名 H2，天然空转）。
# 「原文全文」一并折叠是实测逼出来的：只折剧情梗概+深度解读时，折叠态高度平均仍有 84.2%
# （中位 91.6%·100 页里仅 17 页达标），达不到 AC 的 ≤60%——因为原文全文占正文约 48.9%。
FOLD_SECTIONS = ("剧情梗概", "深度解读", "原文全文")
# W888：百回母版插画（chap-07/14/15/23/27/30 六张 1:1 母版·同一母版按「可参数化铺一百回」设计·
# 本批只落有图的六回·其余 94 回无母版图——母版是「该回的配图」而非全站装饰）。
CHAPTER_PLATES = {
    "ch007.html": "chap-07.webp",
    "ch014.html": "chap-14.webp",
    "ch015.html": "chap-15.webp",
    "ch023.html": "chap-23.webp",
    "ch027.html": "chap-27.webp",
    "ch030.html": "chap-30.webp",
}
ISSUE_NEW = "https://github.com/1273984347/xiyouji/issues/new"


def fold_sections(body_html: str, names: tuple[str, ...] = FOLD_SECTIONS) -> tuple[str, int]:
    """把指定 H2 段包进 <details>（W847）。返回 (新 HTML, 折叠节数)。

    按 <h2> 边界切分正文，命中的段整段（含其后到下一个 h2 之前的内容）包进 details；
    h2 本身由 summary 承载（不再重复输出），折叠态只留一行标题。
    """
    parts = re.split(r"(<h2>[^<]*</h2>)", body_html)
    if len(parts) < 3:
        return body_html, 0
    out = [parts[0]]
    folded = 0
    for i in range(1, len(parts), 2):
        h2 = parts[i]
        content = parts[i + 1] if i + 1 < len(parts) else ""
        name = re.sub(r"</?h2>", "", h2).strip()
        if name in names:
            # W1333（reader 阅读体验）：首个折叠默认展开（剧情梗概）——此前三个折叠全收起
            # ⇒ 回目页首屏可读内容为零；其余折叠保持收起（渐进披露）。
            open_attr = " open" if folded == 0 else ""
            out.append('<details class="reader-fold"%s><summary>%s</summary>'
                       '<div class="reader-fold-body">' % (open_attr, html.escape(name)))
            out.append(content)
            out.append("</div></details>\n")
            folded += 1
        else:
            out.append(h2)
            out.append(content)
    return "".join(out), folded


def toolbar_html(rel_in_reader: str) -> str:
    """阅读工具条 + 顶部进度条（W847 AC-23）。data-page 供脚本作 localStorage 键。"""
    return f"""  <div class="reader-toolbar" data-reader-tools="1" data-page="reader/{rel_in_reader}">
    <div class="grp">
      <button type="button" data-act="bookmark" aria-pressed="false">收藏本页</button>
      <span data-role="status" aria-live="polite"></span>
    </div>
    <div class="grp">
      <button type="button" data-act="toggle-all">展开全部</button>
      <span>字号</span>
      <button type="button" data-act="font-minus" aria-label="减小字号">A−</button>
      <button type="button" data-act="font-plus" aria-label="增大字号">A＋</button>
    </div>
  </div>
  <div class="reader-progress" aria-hidden="true" data-reader-progress="1"></div>"""


def feedback_html(title: str, url: str) -> str:
    """每页反馈（W847 AC-24）：纯链接跳 GitHub Issue 新建页并预填标题与正文，零外域脚本。"""
    def link(kind: str, label: str, hint: str) -> str:
        t = quote(f"[阅读反馈·{kind}] {title}")
        b = quote(f"页面：{url}\n\n{hint}\n")
        return f'<a href="{ISSUE_NEW}?title={t}&amp;body={b}" rel="noopener">{label}</a>'

    return ("  <div class=\"reader-feedback\">\n"
            "    <span>这页有帮助吗？</span>\n"
            "    <div class=\"fb-row\">%s%s</div>\n"
            "  </div>" % (link("有帮助", "有帮助", "（可留一句你觉得好的地方）"),
                          link("待改进", "待改进", "（哪里不清楚、哪里写错了？）")))


def _blob_url(rel_path: str) -> str:
    """把 docs 相对链接映射为 GitHub blob URL：docs 子目录走 docs/，仓库根目录走根路径。"""
    rel_path = re.sub(r"^(\.\./)+", "", rel_path)
    first = rel_path.split("/")[0]
    root_dir = ROOT / first
    docs_dir = ROOT / "docs" / first
    if "/" in rel_path and docs_dir.is_dir() and not root_dir.is_dir():
        return BLOB + rel_path
    return REPO_BLOB + rel_path


def demote_extra_headings(md: str) -> str:
    """多一级标题文档：首个 `#` 保留 h1，其后所有标题整体降一级，避免页面出现多个 h1。

    只在代码围栏外判断标题；首个 `#` 之前的标题不动，第二个 `#` 起整体 +1（上限 6）。
    """
    lines = md.splitlines()
    fence = None
    top_idx = []
    for i, ln in enumerate(lines):
        m = re.match(r"^\s*(```|~~~)", ln)
        if m:
            tag = m.group(1)
            fence = None if fence == tag else (fence or tag)
            continue
        if fence is None and re.match(r"^#\s", ln):
            top_idx.append(i)
    if len(top_idx) < 2:
        return md
    start = top_idx[1]
    out = []
    for i, ln in enumerate(lines):
        if i >= start and fence is None:
            m = re.match(r"^(#+)(\s.*)$", ln)
            if m:
                ln = "#" * min(6, len(m.group(1)) + 1) + m.group(2)
        m2 = re.match(r"^\s*(```|~~~)", ln)
        if m2:
            tag = m2.group(1)
            fence = None if fence == tag else (fence or tag)
        out.append(ln)
    return "\n".join(out)


def rewrite_links(md: str, docs_root: str, up: str, up2: str, up3: str) -> tuple[str, list[str]]:
    """深度感知改写。up = 页面到 reader 根的相对前缀（'' 或 '../'）。

    ① 板块内 md 互链（README.md 除外→blob）
    ② 跨板块 md → {up}{sub}/{name}.html（01 → {up}chNNN.html）
    ③ site 资源 ../../site/… → {up}…
    ③b 非六板块 md（../x/*.md 与 ../../x.md）→ GitHub blob
    ④ http/锚点保持
    """
    # ① 板块内 md 互链（README.md → 板块目录页·W661 footer-meta blob 改链收敛）
    if docs_root == "01-全书逐回解读":
        md = re.sub(r"\]\(\.?/?(第\d{3}回-[^)]*\.md)\)",
                    lambda m: "](ch" + m.group(1)[1:4] + ".html)", md)
        md = re.sub(r"\]\(\.?/?README\.md\)", "](index.html)", md)
    else:
        md = re.sub(r"\]\((\.?/?(?!README\.md)[^)/]+\.md)\)",
                    lambda m: "](" + m.group(1).lstrip("./")[:-3] + ".html)", md)
        md = re.sub(r"\]\(\.?/?README\.md\)", "](index.html)", md)
    # ② 跨板块 md 互链（深度感知）
    def cross_cat(m: re.Match) -> str:
        d, fn = m.group(1), m.group(2)
        sub = SUB.get(d)
        if sub is None:
            return m.group(0)
        if d == "01-全书逐回解读":
            return "](" + up + "ch" + fn[1:4] + ".html)"
        return "](" + up + sub + "/" + fn[:-3] + ".html)"

    md = re.sub(r"\]\(\.\./(0[1-6]-[^/]+)/([^)/]+\.md)\)", cross_cat, md)
    # ③ site 资源（up2 由调用方传入：data 在 reader 根上一级）
    md = md.replace("](../../site/", "](" + up2)
    # ③c 仓库根的 scripts 引用（up3 由调用方传入）
    md = md.replace("](../../scripts/", "](" + up3 + "scripts/")
    # ③b 非六板块 md → GitHub blob（按真实仓库路径选 docs/ 或仓库根）
    # 先处理两级相对路径，避免被「../dir/file」规则把 dir 误读为 ..
    md = re.sub(r"\]\(\.\./\.\./((?!site/)[^)]+\.md)\)",
                lambda m: "](" + _blob_url(m.group(1)) + ")", md)
    md = re.sub(r"\]\(\.\./((?!0[1-6]-)[^)/]+\.md)\)",
                lambda m: "](" + _blob_url(m.group(1)) + ")", md)
    md = re.sub(r"\]\(\.\./([^)/]+)/([^)/]+\.md)\)",
                lambda m: "](" + _blob_url(m.group(1) + "/" + m.group(2)) + ")", md)
    # 审计残留
    left = [u for u in re.findall(r"\]\(([^)]+)\)", md)
            if u.endswith(".md") and not u.startswith("http")]
    return md, left


def extract(md: str) -> tuple[str, str | None]:
    """返回 (H1 文本, chapter-meta 的 full_title)。"""
    m = re.search(r"^# (.+)$", md, re.M)
    h1 = m.group(1).strip() if m else ""
    c = re.search(r"chapter-meta: (\{.*?\})", md)
    full = None
    if c:
        try:
            full = json.loads(c.group(1)).get("full_title")
        except json.JSONDecodeError:
            full = None
    return h1, full


def head(rel: str, title: str, desc: str) -> str:
    # 深度按 site/reader/ 内相对路径计（剥掉 URL 用 reader/ 前缀）
    rel_in_reader = rel[len("reader/"):] if rel.startswith("reader/") else rel
    prefix = "../" * (rel_in_reader.count("/") + 1)
    url = BASE + "reader/" + rel
    t = html.escape(title, quote=True)
    d = html.escape(desc, quote=True)
    return f"""<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; script-src-attr 'none'; style-src 'self' 'unsafe-inline'; img-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-src 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{t}</title>
<!-- SEO:INJECTED -->
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="192x192" href="{prefix}static/icons/icon-192.png">
<link rel="icon" type="image/svg+xml" href="{prefix}static/icons/logo-mark-light.svg">
<link rel="apple-touch-icon" href="{prefix}static/icons/icon-192.png">
<link rel="stylesheet" href="{prefix}tokens.css">
<link rel="stylesheet" href="{prefix}system.css">
<script src="{prefix}js/theme-init.js"></script>
<script src="{prefix}js/reader-enhance.js" defer></script>
<style>{STYLE}</style>"""


def page_shell(rel: str, title: str, desc: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
{head(rel, title, desc)}
</head>
<body>
<main class="reader-wrap">
{body}
</main>
</body>
</html>
"""


def build_themes_hub() -> int:
    """WP-E：A4 主题导航 hub——docs/03 前缀族机械分组（取经X / 西游与X / 其他音序平铺）。

    分组依据=README 命名规范（README 无文章列表·2026-09-21 实测），不人工归类。
    返回链接数（机判：== docs/03 当期篇数 == EXPECT_A4 同源）。
    """
    src = ROOT / "docs" / "03-主题与情节专题"
    mds = sorted(p for p in src.glob("*.md") if p.name != "README.md")
    groups: dict[str, list[tuple[str, str]]] = {"取经X学专题": [], "西游与X专题": [], "其他专题": []}
    for p in mds:
        name = p.stem
        head = next((ln[2:].strip() for ln in p.read_text(encoding="utf-8").splitlines()
                     if ln.startswith("# ")), name)
        if name.startswith("取经"):
            groups["取经X学专题"].append(("themes/" + name + ".html", head))
        elif name.startswith("西游与"):
            groups["西游与X专题"].append(("themes/" + name + ".html", head))
        else:
            groups["其他专题"].append(("themes/" + name + ".html", head))
    total = sum(len(v) for v in groups.values())
    body = ('<div class="reader-topnav">\n'
            '    <a class="brand" href="index.html">详解西游记 · 站内阅读</a>\n'
            '    <a href="../index.html">站点首页</a>\n'
            '  </nav>\n  <article class="reader-body">\n'
            '    <h1 style="font-size:26px;">主题专题导航 hub</h1>\n'
            '    <p class="reader-meta">按 README 命名规范前缀族机械分组（共 %d 篇·不人工归类）。</p>\n' % total)
    for gtitle, items in groups.items():
        items = sorted(items, key=lambda x: x[1])
        body += '<div class="reader-group">%s（%d）</div>\n<ul class="reader-idx">\n' % (gtitle, len(items))
        body += "\n".join('<li><a href="%s">%s</a></li>' % r for r in items)
        body += "\n</ul>\n"
    body += "  </article>"
    (OUT / "themes-hub.html").write_text(
        page_shell("themes-hub.html", "主题专题导航 hub",
                   "《西游记》主题专题导航 hub（%d 篇·前缀族机械分组）" % total, body),
        encoding="utf-8", newline="\n")
    return total


def _prev_next_html(target: str | None, label: str, dup: str) -> str:
    """上下篇导航链接 HTML（原 main 内 pn_html·W733 提级）。"""
    if not target:
        return f'<span class="off">{label}（无）</span>'
    return f'<a href="{dup}{target}">{label}</a>'


def _collect_section_files(src, sub, docs_root):
    """收集板块 md 文件并构建渲染清单（W733 提取）；返回 [(out_rel, fname, display)]。"""
    files = sorted(p for p in src.glob("*.md") if p.name != "README.md")
    assert files, f"{docs_root} 无 md"

    rendered: list[tuple[str, str, str]] = []  # (out_rel, fname, display)
    for f in files:
        md = f.read_text(encoding="utf-8")
        h1, _full = extract(md)
        out_name = f"ch{int(f.name[1:4]):03d}.html" if docs_root == "01-全书逐回解读" else f.stem + ".html"
        out_rel = (sub + "/" + out_name) if sub else out_name
        rendered.append((out_rel, f.name, h1 or f.stem))
    if docs_root != "01-全书逐回解读":
        rendered.sort(key=lambda x: x[1])
    return rendered


_PROVENANCE_BLOCK_RE = re.compile(
    r"<blockquote>\s*(?:<blockquote>\s*)?<p>(生成来源：.*?)</p>\s*(?:</blockquote>\s*)?</blockquote>\s*",
    re.S,
)
# W1139 R-02 二级：混合溯源块（轨标/引用/原文引文等学术面与出处/核验状态混排）中的
# 工程字段行——学术面行（轨标/引用/原文引文/主题类别/数据指标）一律保留。
# 行首锚定（行首或换行后）：正文散文「…都有出处：…」的行中「出处：」不被误吞。
_PROVENANCE_LINE_RE = re.compile(r"(?:^|(?<=\n))(?:出处|核验状态|生成来源|生成模型|生成日期)：[^\n<]*")


def _strip_v1_provenance(body_html: str) -> str:
    """W1139（R-02 根修·用户 2026-11-06 指令「三个都做」）：工程溯源字样不进访客可见面。

    docs md 源**保持不动**（可信度轨契约与第 18/20 门禁不受影响）；渲染层两级剥离：
    ① 纯溯源块（仅含 生成来源/生成模型/生成日期/核验状态 的 blockquote·01 逐回双嵌套
       与 02-06 单层）→ 整块替换为机读注释；
    ② 混合块（学术面混排工程字段行）→ 按行剥离 出处/核验状态/生成来源/生成模型/生成日期，
       轨标/引用/原文引文/主题类别/数据指标等访客有价值的行保留；剥离字段汇总为块尾机读注释。
    机器守卫（铁律 15）：剥离后可见文本（去注释）不得再含 生成来源/生成模型/生成日期/核验状态
    字段形态——fail-closed（正文散文中的「出处：」一词不受影响：行锚定 + 字段键不含裸「出处」）。
    search.html 内嵌索引里的 docs 摘要属语料数据面，不在本变换范围（登记于批次报告）。
    """
    def _to_comment(m: re.Match) -> str:
        # 行界类 [^\n>]+：语义同 <[^>]+>（语料中标签不跨行）且不可跨行——
        # 满足跨行改写门禁（check_cross_line_rewrite·可跨行 [^…]* × 固定替换 = 高危形态）。
        text = re.sub(r"<[^\n>]+>", "", m.group(1)).strip()
        text = text.replace("--", "－－")  # 防注释内容截断注释
        return f"<!-- provenance(v1, machine-only · W1139 R-02): {text} -->\n"

    out = _PROVENANCE_BLOCK_RE.sub(_to_comment, body_html)

    def _strip_mixed(m: re.Match) -> str:
        span = m.group(0)
        stripped = _PROVENANCE_LINE_RE.findall(span)
        if not stripped:
            return span
        cleaned = _PROVENANCE_LINE_RE.sub("", span)
        joined = " / ".join(s.strip() for s in stripped).replace("--", "－－")
        return cleaned.rstrip() + f"\n<!-- provenance(v2, machine-only · W1139 R-02): {joined} -->\n"

    out = re.sub(r"<blockquote>.*?</blockquote>", _strip_mixed, out, flags=re.S)

    visible = re.sub(r"<!--.*?-->", "", out, flags=re.S)
    for key in ("生成来源", "生成模型", "生成日期", "核验状态"):
        assert key not in visible, f"渲染正文可见面残留溯源字样「{key}」（R-02 渲染层守卫）"
    return out


def _render_one_page(src, docs_root, cat_title, rendered, idx):
    """渲染单页（链接改写/markdown/上下篇导航/shell 写盘）（W733 提取）；返回未识别链接清单。"""
    out_rel, fname, _disp = rendered[idx]
    depth = out_rel.count("/")
    up = "../" * depth
    up2 = "../" * (depth + 1)
    up3 = "../" * (depth + 2)
    md = (src / fname).read_text(encoding="utf-8")
    md, leftovers = rewrite_links(md, docs_root, up, up2, up3)
    md = demote_extra_headings(md)
    body_html = markdown.markdown(md, extensions=["tables"])
    h1, full = extract((src / fname).read_text(encoding="utf-8"))
    title = full or h1 or out_rel
    desc = f"{title}——《详解西游记》{cat_title}"

    prev_rel = rendered[idx - 1][0] if idx > 0 else None
    next_rel = rendered[idx + 1][0] if idx + 1 < len(rendered) else None

    dup = depth * "../"
    prev_html = _prev_next_html(prev_rel, "← 上一篇", dup)
    next_html = _prev_next_html(next_rel, "下一篇 →", dup)
    home = (dup + "index.html") if depth else "index.html"

    blob = f"{BLOB}{docs_root}/{fname}"
    body_html, _n_folded = fold_sections(body_html)  # W847 AC-22
    body_html = _strip_v1_provenance(body_html)  # W1139 R-02：溯源块出访客可见面
    # W888：百回母版插画（仅六回有母版图·插在回目 H1 之后）
    plate = CHAPTER_PLATES.get(out_rel.rsplit("/", 1)[-1])
    if plate:
        plate_html = (
            "\n<figure class=\"chapter-plate\" aria-hidden=\"true\">"
            "\n<img src=\"%s../static/images/%s\" alt=\"\" loading=\"lazy\" decoding=\"async\">"
            "\n</figure>" % (up, plate)
        )
        m_h1 = re.search(r"</h1>", body_html)
        if m_h1:
            body_html = body_html[:m_h1.end()] + plate_html + body_html[m_h1.end():]
    rel_in_reader = out_rel[len("reader/"):] if out_rel.startswith("reader/") else out_rel
    body = f"""  <nav class="reader-topnav">
    <a class="brand" href="{home}">详解西游记 · 站内阅读</a>
    <a href="{up}../index.html">站点首页</a>
    <a href="{blob}" rel="noopener">在 GitHub 查看源文件</a>
  </nav>
{toolbar_html(rel_in_reader)}
  <article class="reader-body">
{body_html}
  </article>
{feedback_html(title, BASE + "reader/" + rel_in_reader)}
  <nav class="reader-pn">{prev_html}{next_html}</nav>"""
    (OUT / out_rel).parent.mkdir(parents=True, exist_ok=True)
    (OUT / out_rel).write_text(
        page_shell(out_rel, title, desc, body), encoding="utf-8", newline="\n")
    return leftovers


REDIRECT_SECTIONS = {"themes": "themes-hub.html"}


def _render_section_index(sub, cat_title, entries) -> None:
    """板块目录页（02-06·目录页位于 sub/ 内·条目链接补 ../ 前缀）（W733 提取）。"""
    if sub in REDIRECT_SECTIONS:
        target = REDIRECT_SECTIONS[sub]
        self_url = BASE + "reader/" + sub + "/index.html"
        stub = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; script-src-attr 'none'; style-src 'self' 'unsafe-inline'; img-src 'self'; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-src 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex,follow">
<title>{cat_title} · 目录（已并入导航 hub）</title>
<meta name="description" content="{cat_title}目录已并入主题专题导航 hub。">
<link rel="canonical" href="{self_url}">
<meta property="og:title" content="{cat_title} · 目录（已并入导航 hub）">
<meta property="og:description" content="{cat_title}目录已并入主题专题导航 hub。">
<meta property="og:type" content="website">
<meta property="og:url" content="{self_url}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="192x192" href="../../static/icons/icon-192.png">
<link rel="icon" type="image/svg+xml" href="../../static/icons/logo-mark-light.svg">
<link rel="apple-touch-icon" href="../../static/icons/icon-192.png">
<meta http-equiv="refresh" content="0; url=../{target}">
<style>body{{font-family:serif;background:#FAF7F0;color:#23201A;display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0}}a{{color:#C8463A}}</style>
</head>
<body>
<main><p>{cat_title}目录已并入 <a href="../{target}">主题专题导航 hub</a>（正在跳转…）。</p></main>
</body>
</html>
"""
        (OUT / sub / "index.html").write_text(stub, encoding="utf-8", newline="\n")
        return
    items = "\n".join(f'<li><a href="../{rel}">{disp}</a></li>' for rel, disp in entries)
    (OUT / sub / "index.html").write_text(
        page_shell(sub + "/index.html", f"{cat_title} · 目录",
                   f"《详解西游记》{cat_title}目录（{len(entries)} 篇）",
                   f'<h1 style="font-size:26px;">{cat_title}</h1>\n<ul class="reader-idx">\n{items}\n</ul>'),
        encoding="utf-8", newline="\n")


# W865 D2：总目录页检索工具条（样式只在本页生效·不进 page_shell·避免 622 页连带改写）
CATALOG_TOOLS_CSS = """  <style>
    .catalog-tools { margin: 0 0 24px; padding: 14px 16px; background: var(--paper-warm);
      border: 1px solid var(--line); border-radius: var(--radius-md); }
    .catalog-tools-row { display: flex; gap: 10px; align-items: center; }
    .catalog-tools input { flex: 1; min-width: 0; font-family: var(--font-sans); font-size: 15px;
      padding: 9px 12px; border: 1px solid var(--line); border-radius: var(--radius-sm);
      background: var(--paper); color: var(--ink); }
    .catalog-tools input:focus { outline: none; border-color: var(--accent);
      box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 15%, transparent); }
    .catalog-count { font-family: var(--font-mono); font-size: 12px; color: var(--ink-faint);
      white-space: nowrap; }
    .catalog-jump { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .catalog-jump a { font-size: 13px; color: var(--accent-2); text-decoration: none;
      border: 1px solid var(--line); border-radius: var(--radius-pill); padding: 5px 12px;
      background: var(--paper); }
    .catalog-jump a:hover { border-color: var(--accent); color: var(--accent); }
    .reader-idx li.is-flash > a { background: color-mix(in srgb, var(--accent) 16%, var(--paper));
      border-color: var(--accent); }
    .reader-idx li[hidden], .reader-group[hidden] { display: none; }
    @media (max-width: 640px) {
      .catalog-tools-row { flex-direction: column; align-items: stretch; }
      .catalog-count { text-align: right; }
    }
  </style>
"""


def _catalog_tools_html(groups, n_total):
    """检索工具条：即时过滤框 + 命中计数 + 分组跳转锚点（W865 D2）"""
    jump = "".join(
        '<a href="#catalog-group-%d">%s</a>' % (i, title) for i, title in enumerate(groups))
    return (
        '  <div class="catalog-tools" data-catalog-tools>\n'
        '    <div class="catalog-tools-row">\n'
        '      <input id="catalogFilter" type="search" autocomplete="off" '
        'aria-label="按回号或关键词过滤目录" '
        'placeholder="输入回号（如 42）或人物 / 主题关键词">\n'
        '      <span class="catalog-count" data-role="count">全部 %d 条</span>\n'
        '    </div>\n'
        '    <nav class="catalog-jump" aria-label="分组跳转">%s</nav>\n'
        '  </div>\n' % (n_total, jump))


def _render_root_index(sections_out, n_hub) -> None:
    """总目录页：六板块分组（顶部附主题 hub 入口）+ 检索工具条（W733 提取·W865 D2 扩展）"""
    n_total = sum(len(entries) for _, entries in sections_out)
    idx_body = CATALOG_TOOLS_CSS
    idx_body += '<h1 style="font-size:26px;">站内阅读 · 全目录</h1>\n'
    idx_body += _catalog_tools_html([t for t, _ in sections_out], n_total)
    idx_body += '<p><a href="themes-hub.html"><strong>主题专题导航 hub</strong>（%d 篇·按族分组）</a></p>\n' % n_hub
    for gi, (cat_title, entries) in enumerate(sections_out):
        idx_body += (f'<div class="reader-group" id="catalog-group-{gi}">'
                     f'{cat_title}（{len(entries)}）</div>\n<ul class="reader-idx">\n')
        idx_body += "\n".join(f'<li><a href="{rel}">{disp}</a></li>' for rel, disp in entries)
        idx_body += "\n</ul>\n"
    (OUT / "index.html").write_text(
        page_shell("index.html", "站内阅读 · 全目录",
                   "《详解西游记》站内阅读目录（六板块）", idx_body),
        encoding="utf-8", newline="\n")


def _inline_reader_css() -> None:
    """生成后把 reader 的相对 CSS 链接内联，恢复单文件自包含（W1149）。"""
    import inline_css
    counts = inline_css.inline_dir(str(OUT))
    print("[OK] reader CSS 内联：inlined=%d re-synced=%d skip-no-link=%d skip-inlined=%d"
          % (counts["inlined"], counts["re-synced"], counts["skip-no-link"], counts["skip-inlined"]))


def main() -> None:
    docs = ROOT / "docs"
    OUT.mkdir(parents=True, exist_ok=True)
    hub_only = "--hub" in sys.argv

    n_pages = 0
    sections_out: list[tuple[str, list[tuple[str, str]]]] = []
    leftovers_all: list[str] = []

    if hub_only:
        n = build_themes_hub()
        _inline_reader_css()
        print(f"[OK] themes-hub 生成（{n} 链接）→ site/reader/themes-hub.html")
        return

    for docs_root, sub, cat_title in SECTIONS:
        src = docs / docs_root
        rendered = _collect_section_files(src, sub, docs_root)
        entries = [(rel, disp) for rel, _, disp in rendered]
        sections_out.append((cat_title, entries))

        for idx in range(len(rendered)):
            leftovers_all += [(rendered[idx][0], u) for u in _render_one_page(src, docs_root, cat_title, rendered, idx)]
            n_pages += 1
        # 板块目录页（02-06）——目录页位于 sub/ 内·条目链接补 ../ 前缀
        if sub:
            _render_section_index(sub, cat_title, entries)
            n_pages += 1

    # 总目录：六板块分组（顶部附主题 hub 入口·全量跑同步重建 hub 防重渲删页）
    n_hub = build_themes_hub()
    n_pages += 1
    _render_root_index(sections_out, n_hub)
    n_pages += 1
    _inline_reader_css()

    print(f"[OK] 生成 {n_pages} 页（含内容页/板块目录/总目录）→ site/reader/")

    # W1232 根修（第 65 槽复踩）：reader 重建以自身模板覆盖全部页面 ⇒ w1167 导航正本
    # 注入（NAV-CANONICAL MARK + 主导航结构）被整体洗掉 ⇒ 65 槽 15 页「MARK 0 次」红
    # （W1225 截图 scope 判据同族：重建流水线缺口）。重建收尾自动补注入，流水线自愈。
    import subprocess
    for inject_script in ("w1167_nav_inject.py", "w1167_analytics_inject.py"):
        inj = subprocess.run([sys.executable, str(ROOT / "scripts" / inject_script), "--apply"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        print("[OK] %s 补注入：" % inject_script,
              (inj.stdout or "").strip().splitlines()[-1] if (inj.stdout or "").strip() else "rc=%d" % inj.returncode)
        if inj.returncode != 0:
            print("[FAIL] %s 失败（rc=%d）：%s" % (inject_script, inj.returncode, (inj.stderr or "").strip()[:200]))
    if leftovers_all:
        print(f"[WARN] 未识别的 .md 链接 {len(leftovers_all)} 处：")
        for loc, u in leftovers_all[:10]:
            print("  ", loc, u)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
