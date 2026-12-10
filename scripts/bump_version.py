#!/usr/bin/env python3
"""
bump_version.py — 降级六文档同步（W393）的辅助同步工具

每次工程 W### 不再手工同步 README/STRUCTURE/项目说明/file-index 四份辅助文档
（它们已降级为 WARN 不阻断）。在发布里程碑（或页脚版本前进）时，跑一次本脚本
把辅助 4 份补齐到 site/dukou-engine.html 页脚当前的 v / W，消除 verify_delivery 的 WARN。

用法：
  python scripts/bump_version.py                 # 自动从 site/dukou-engine.html 读 v/W，note 取 W 号
  python scripts/bump_version.py --note "W393 降级六文档同步"
  python scripts/bump_version.py --version v2.3.18 --w W393 --note "发布说明"
  python scripts/bump_version.py --desc "W417 文档健康治理"   # 同时替换版本行主描述（W417 增强）

零依赖：仅标准库。幂等：重复运行不产生重复条目。

W417 增强（修复 W413/W414/W415 三次同模式踩坑）：
  1) --desc 替换版本行主描述（此前只改版本号+追加 W，主描述仍是旧 W，需手动补）
  2) 全文件 W001-W### 范围替换（README 开发者区/双索引等深处残留一次性清零）
  3) 页脚 3 个简单页脚（index/cross-time-danmaku/tag-cloud）自动同步
"""

import argparse
import datetime
import os
import re
import sys

# W576：守卫根=项目根（曾误算 scripts/ 自身·AUX_VERSION_DOCS 全误判越界）·W761 收敛至 utils/path_guard
from utils.path_guard import PROJECT_ROOT, make_guard

_w536_guard_open = make_guard(PROJECT_ROOT)

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(_HERE, ".."))
HTML = os.path.join(ROOT, "site", "dukou-engine.html")
AUX_VERSION_DOCS = [
    "README.md",
    "STRUCTURE.md",
    os.path.join("docs", "00-导读", "项目说明.md"),
]
FILE_INDEX = os.path.join(ROOT, "scripts", "output", "file-index.md")

# W417 增强：W 范围替换 + 页脚 3 个简单页脚同步
SYNC_DOCS = AUX_VERSION_DOCS + [FILE_INDEX,
                                os.path.join(ROOT, "HANDOVER.md"),
                                os.path.join(ROOT, "CHANGELOG.md"),
                                os.path.join(ROOT, "site", "index.html"),
                                os.path.join(ROOT, "site", "data", "cross-time-danmaku.html"),
                                os.path.join(ROOT, "site", "data", "tag-cloud.html")]


def _read(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def _write(p, c):
    with _w536_guard_open(p, "w", encoding="utf-8") as f:
        f.write(c)


def parse_footer():
    html = _read(HTML)
    m = re.search(r"v(\d+\.\d+\.\d+)\s+W(\d+)", html)
    if not m:
        print("ERROR 无法从 %s 解析 vX.Y.Z W### 页脚" % HTML)
        sys.exit(2)
    return m.group(1), "W" + m.group(2)


def bump_version_line(c, old_ver, new_ver, w, note, desc=None):
    """替换「当前版本」行：版本号 + 主描述（--desc）+ 确保含 W token。

    W500 增强：同时覆盖 "- **当前版本**："（项目说明次级版本行）——该行历史格式
    仅含版本号、无 W 后缀，故次级行只替换版本号，不追加 W token（防格式漂移）。
    """
    def repl(mt):
        line = mt.group(0)
        is_secondary = line.lstrip().startswith("- **")
        line = line.replace("v" + old_ver, "v" + new_ver)
        # 主描述替换（W417 增强）：把行首 "：W### 旧描述（…）" 换成新 W + desc（剥离 desc 的 W 前缀防重复）。
        # 仅匹配首个括号（[^）\n] 禁跨括号嵌套），且不带 \s*· 后缀——避免吞掉 "）— A1-A6 共 611 篇（…201 篇）·" 等后续内容（W417 实测修复）
        if desc and w not in line and not is_secondary:
            desc_clean = re.sub(r"^W\d{3,4}\s*", "", desc).strip()
            # **W1453 根修**：原正则 `([：:])\s*W\d{3,4}…` 要求「冒号后直接是 W」，但真实
            # 版本行形态是 `> **当前版本**：v2.3.73 W1443 …`——**版本号夹在冒号与 W 之间**
            # ⇒ 恒不匹配 ⇒ 主描述从未被替换，一直靠行尾追加 `+ W###（note）` 兜着
            # （W1453 负样本实证）。改为可选版本段 `(?:v[\d.]+\s*)?` 并**保留**它。
            line = re.sub(
                r"([：:])\s*((?:v[\d.]+\s*)?)W\d{3,4}[^\n]*?（[^）\n]*?）",
                lambda m2: m2.group(1) + " " + m2.group(2) + w + " " + desc_clean,
                line,
                count=1,
            )
        if w not in line and not is_secondary:
            line = line.rstrip() + " + " + w + ("（" + note + "）" if note else "") + "\n"
        return line

    pat = r"^(?:> \**当前版本|-\s*\*\*当前版本\*\*)[^\n]*v" + re.escape(old_ver) + r"[^\n]*\n"
    return re.sub(pat, repl, c, flags=re.M)


def _plan_d_guard():
    """W714 方案 D 停用守卫：四辅助文档版本行已归 batch_cascade（当前批次形态）·
    本工具的 v 形态写入会回退形态——检测到新形态即拒绝并提示。"""
    for d in ("README.md", "STRUCTURE.md", "docs/00-导读/项目说明.md"):
        try:
            c = open(os.path.join(ROOT, d), encoding="utf-8").read()
        except OSError:
            continue
        head = c[:400]
        if "当前批次" in head or "当前批次：" in head:
            print("STOP  方案 D（W711）后本工具停用：%s 已是「当前批次」新形态，" % d)
            print("      版本行由 batch_cascade 每批维护；W 范围替换等存量收敛场景请改用一次性脚本（参照 _w702_edits.py 形态）。")
            sys.exit(0)


def _resolve_versions(args):
    """版本/W 号解析（W1233 拆出）：显式参数优先·缺省读页脚。返回 (new_ver, w, old_ver)。"""
    if args.version and args.w:
        new_ver = args.version.lstrip("v")
        w = args.w if args.w.startswith("W") else "W" + args.w
    else:
        new_ver, w = parse_footer()
    old_ver = None
    for d in AUX_VERSION_DOCS:
        m = re.search(r"当前版本\s+v(\d+\.\d+\.\d+)", _read(os.path.join(ROOT, d)))
        if m:
            old_ver = m.group(1)
            break
    if not old_ver:
        print("ERROR 无法推断旧版本号（辅助文档缺少「当前版本 vX.Y.Z」）")
        sys.exit(2)
    return new_ver, w, old_ver


def _sync_range_and_footers(old_ver, new_ver, old_w, w, changed):
    """0) 全文件 W001-W### 范围替换 + 页脚 3 个 v/W 替换（W417 增强·W1233 拆出）。"""
    for p in SYNC_DOCS:
        c = _read(p)
        if not c:
            continue
        c2 = c
        # W001-W### 现役范围声明替换（W417 增强）：仅命中精确现役锚点，
        # 绝不触碰历史描述（"W001-W087 已归档"/"W001-W099 对应"/W414 段内旧范围）
        c2 = re.sub(r"W### ID（W001-W\d{3,4}）", "W### ID（W001-" + w + "）", c2)      # CHANGELOG 编号规则 + README 双索引
        c2 = re.sub(r"# 更新日志（W001-W\d{3,4}）", "# 更新日志（W001-" + w + "）", c2)  # README 目录树
        c2 = re.sub(r"正向时间线，W001-W\d{3,4}；", "正向时间线，W001-" + w + "；", c2)  # 交接文档 CHANGELOG 范围
        # 页脚简单格式（index/cross-time-danmaku/tag-cloud）：v2.3.30 · W415
        c2 = re.sub(r"v" + re.escape(old_ver) + r"\s*·\s*W" + old_w,
                    "v" + new_ver + " · " + w, c2)
        if c2 != c:
            _write(p, c2)
            changed.append(p)


def _sync_aux_version_docs(old_ver, new_ver, w, note, desc, changed):
    """1) 三份版本文档：更新版本行 + 补 W token + 主描述（W1233 拆出）。"""
    for d in AUX_VERSION_DOCS:
        p = os.path.join(ROOT, d)
        c = _read(p)
        if not c:
            continue
        new_c = bump_version_line(c, old_ver, new_ver, w, note, desc)
        if new_c != c:
            _write(p, new_c)
            changed.append(d)


def _append_file_index(new_ver, today, w, note, changed):
    """2) file-index.md：补版本说明 + 追加里程碑段（W1233 拆出）。"""
    fi = _read(FILE_INDEX)
    if ("v" + new_ver) not in fi:
        fi = fi.rstrip() + "\n\n> 当前版本 v%s（%s）\n" % (new_ver, today)
        changed.append(FILE_INDEX)
    header = "\n## %s %s（%s）\n\n| 文件 | W | 说明 |\n|---|---|---|\n" % (w, note, today)
    if ("## %s " % w) not in fi:
        fi = fi.rstrip() + "\n" + header
        _write(FILE_INDEX, fi)
        if FILE_INDEX not in changed:
            changed.append(FILE_INDEX)


def main():
    _plan_d_guard()
    ap = argparse.ArgumentParser(description="降级六文档同步：辅助 4 份一键补齐")
    ap.add_argument("--version", help="目标版本号，如 v2.3.18（缺省读页脚）")
    ap.add_argument("--w", help="目标 W 号，如 W393（缺省读页脚）")
    ap.add_argument("--note", default="", help="里程碑一句话说明")
    ap.add_argument("--desc", default="", help="W417 增强：新版本行主描述（如 'W417 文档健康治理'）")
    args = ap.parse_args()

    new_ver, w, old_ver = _resolve_versions(args)
    note = args.note or w
    desc = args.desc or note
    today = datetime.date.today().isoformat()
    old_w = str(int(w[1:]) - 1).zfill(3)
    changed = []

    _sync_range_and_footers(old_ver, new_ver, old_w, w, changed)
    _sync_aux_version_docs(old_ver, new_ver, w, note, desc, changed)
    _append_file_index(new_ver, today, w, note, changed)

    print("已同步辅助文档：")
    for f in changed:
        print("  - " + f)
    if not changed:
        print("  （辅助文档均已是最新 v%s %s，无改动）" % (new_ver, w))
    print("提示（W417）：")
    print("  - site/dukou-engine.html 页脚为长链格式，需人工在头部插入 v%s %s 段" % (new_ver, w))
    print("  - 交接文档「Git HEAD」/版本号列表/接续编号（当前 W%s·下一 W%d）需人工核对" % (old_w, int(w[1:]) + 1))


if __name__ == "__main__":
    main()


