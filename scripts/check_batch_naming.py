#!/usr/bin/env python3
"""check_batch_naming.py — 批次命名 v2 判据（W1428 立·P0 只报不拦）

## 为什么需要它（W1428 取证）

全仓 `git ls-files` 中带批次号的文件实测 2,497 个、**793 种命名形态**，其中三类结构性
缺陷无法靠人工审阅兜住：

1. **大小写并存**：文件名小写 `w` 1,823 个 / 大写 `W` 650 个，同一目录两种写法混排
   （`scripts/output/_w099_spec.json` 与 `_cascade_files_W1002.txt`）。Windows 大小写
   不敏感、CI（Linux）敏感 ⇒ 同一引用两平台行为不同。
2. **号位宽度并存**：3 位 1,398 个 / 4 位 1,099 个 ⇒ **字典序 ≠ 号序**（实测
   `_w099_spec.json` 排在 `_w1002_spec.json` 之后）。
3. **批次号位置漂移**：docs 同一目录出现 `执行前计划-W1040-主题.md` /
   `W1265-批次报告-….md` / `…报告-W1045.md` / `W761工具链…` 四种位置，glob 抓不全。

口径正本见 `docs/00-导读/文档规范.md` §4.4.1。本脚本是该节的机器判据。

## 判据（四条）

- **N1 宽度**：批次号必须 4 位零填充（`w0042` / `w1428`）；3 位 = 违规。
- **N2 大小写**：文件名里的批次键必须小写 `w`（正文仍写大写 `W####`，不在本脚本范围）。
- **N3 位置**：按文件族固定——
  `docs/` 首段 `w####-`；`tests/` `test_w####_`；`scripts/` 根级 `w####_`；
  `scripts/output/` 平铺 `_w####_` 或目录 `w####/`；`assets/`·`site/` `w####-`。
- **N4 分隔符**：批次键后须为 `-` / `_` / `.`，不得直接接字母或数字。

**豁免**：`archive/**` 永久豁免（铁律 8 禁擅改归档）；`scripts/output/_cascade_files_W####.txt`
与 `_s7_W####_msg.txt` 为 **W1431 前的历史产物**（生成器已改吐 `_w####_cascade_files.txt`），
本脚本显式豁免并在输出里单列，不静默跳过。

## 两种模式

- **增量（默认）**：只查暂存区新增/改名（`git diff --cached --diff-filter=ARC`）与未跟踪件
  ——即「本批新引入的文件名」，存量不重复报警。默认只报（退出码 0），`--strict` 判红。
- **全量（`--full`）**：对 `git ls-files` 全量做分族审计（只报不拦，除非 `--strict`），
  用于 P1-P3 迁移排期；**不建冻结基线**——2,497 行基线只会变成维护税（W1428 裁决）。

## 用法

  python scripts/check_batch_naming.py                  # 增量检查（报告）
  python scripts/check_batch_naming.py --strict         # 增量检查（违规即 exit 1）
  python scripts/check_batch_naming.py --full           # 存量分族审计
  python scripts/check_batch_naming.py --full --json    # 机器可读（stdout）
  python scripts/check_batch_naming.py --self-test      # 自检 12 例

退出码：0=通过/只报；1=--strict 下有违规；2=判据不可执行（git 不可用·fail-closed）。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BATCH_RE = re.compile(r"(?i)(?<![0-9a-z])w(\d{3,4})(?![0-9])")
# 既有工具产物（P3 随 batch_cascade / closeout 改造收敛）——显式豁免，输出单列
TOOL_ARTIFACT_RE = re.compile(
    r"(?i)^_(?:cascade_files|cascade)_w\d{3,4}\.txt$"
    r"|^_s7_w\d{3,4}_(?:msg|spec)\.(?:txt|json)$"
)
EXEMPT_PREFIX = "archive/"


def _git(args: list[str]) -> str | None:
    """git 读取（quotePath=false 保证中文路径原样返回）；失败返回 None 由调用方 fail-closed。"""
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotePath=false", "-C", ROOT] + args,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except OSError:
        return None
    if r.returncode != 0:
        return None
    return r.stdout


def family_of(path: str) -> str:
    """按仓内相对路径判定文件族（顺序敏感：scripts/output 先于 scripts/）。"""
    p = path.replace("\\", "/")
    if p.startswith(EXEMPT_PREFIX):
        return "archive"
    if p.startswith("docs/"):
        return "docs"
    if p.startswith("tests/"):
        return "tests"
    if p.startswith("scripts/output/"):
        return "artifacts"
    if p.startswith("scripts/"):
        return "scripts_root" if "/" not in p[len("scripts/"):] else "scripts_sub"
    if p.startswith("assets/") or p.startswith("site/"):
        return "assets"
    return "other"


def _add(out: list[tuple[str, str]], code: str, msg: str) -> None:
    """去重追加（同一文件多处同型缺陷只报一条）。"""
    if (code, msg) not in out:
        out.append((code, msg))


def _token_violations(tokens: list[re.Match], base: str) -> list[tuple[str, str]]:
    """N1 宽度 / N2 大小写 / N4 分隔符——逐批次键判定。"""
    out: list[tuple[str, str]] = []
    for m in tokens:
        key, digits = m.group(0), m.group(1)
        if len(digits) != 4:
            _add(out, "N1", f"批次号须 4 位零填充：{key}")
        if key[0] != "w":
            _add(out, "N2", f"批次键须小写 w：{key}")
        nxt = base[m.end()] if m.end() < len(base) else ""
        if nxt and nxt not in "-_.":
            _add(out, "N4", f"批次键后须用 - _ . 分隔：{key}{nxt}")
    return out


def _normalize_width(base: str, tokens: list[re.Match]) -> str:
    """把批次键补成 4 位——位置判据只看位置，3 位号只由 N1 报一次，不连带误报。"""
    norm = base
    for m in reversed(tokens):
        norm = norm[:m.start()] + "w" + m.group(1).zfill(4) + norm[m.end():]
    return norm


def _position_violation(fam: str, norm: str, path: str) -> str:
    """N3 位置——按文件族返回首条违规说明；空串表示合规。"""
    if fam == "docs":
        first = list(BATCH_RE.finditer(norm))[0]
        if first.start() != 0 or not norm[first.end():].startswith("-"):
            return "docs 批次号须在文件名首段且后接 -（w####-主题.md）"
    elif fam == "tests":
        if not re.match(r"(?i)^test_w\d{4}[_.]", norm):
            return "tests 须形如 test_w####_<被测对象>.py"
    elif fam == "scripts_root":
        if not re.match(r"(?i)^w\d{4}_", norm):
            return "scripts 根级须形如 w####_<动作>_<对象>.py"
    elif fam == "artifacts":
        if not (re.match(r"(?i)^_w\d{4}_", norm) or re.match(r"(?i)^w\d{4}/", path)):
            return "产物须形如 _w####_<角色>.<ext> 或 w####/<文件>"
    elif fam == "assets":
        if not (re.match(r"(?i)^w\d{4}-", norm) or re.search(r"(?i)(^|/)w\d{4}/", path)):
            return "资产须形如 w####-<用途>.<ext>"
    return ""


def check_name(path: str) -> list[tuple[str, str]]:
    """单文件判据：返回 [(规则号, 说明)]；空列表 = 合规或与批次号无关。"""
    p = path.replace("\\", "/")
    fam = family_of(p)
    if fam == "archive":
        return []
    base = p.rsplit("/", 1)[-1]
    if fam == "artifacts" and TOOL_ARTIFACT_RE.match(base):
        return []
    tokens = list(BATCH_RE.finditer(base))
    if not tokens:
        return []
    norm = _normalize_width(base, tokens)
    out = _token_violations(tokens, base)
    msg = _position_violation(fam, norm, p)
    if msg:
        _add(out, "N3", msg)
    return out


def collect_incremental() -> list[str]:
    """本批新引入的文件名：暂存区 A/R/C + 未跟踪件（不查存量修改）。"""
    out: list[str] = []
    diff = _git(["diff", "--cached", "--name-status", "--diff-filter=ARC", "--no-renames"]) or ""
    for ln in diff.splitlines():
        parts = ln.split("\t")
        if len(parts) >= 2 and parts[-1]:
            out.append(parts[-1])
    others = _git(["ls-files", "--others", "--exclude-standard"]) or ""
    out.extend(x for x in others.splitlines() if x)
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq


def collect_tracked() -> list[str] | None:
    text = _git(["ls-files"])
    if text is None:
        return None
    return [x for x in text.splitlines() if x]


def case_collisions(paths: list[str]) -> list[list[str]]:
    """同目录仅大小写不同的同名文件（Linux 可共存、Windows 互覆）。"""
    groups: dict[tuple[str, str], list[str]] = {}
    for p in paths:
        p = p.replace("\\", "/")
        d, _, b = p.rpartition("/")
        groups.setdefault((d.lower(), b.lower()), []).append(p)
    return [v for v in groups.values() if len(v) > 1]


def audit(paths: list[str]) -> dict:
    """全量/增量共用：返回违规明细与分族统计。"""
    bad: list[tuple[str, list[tuple[str, str]]]] = []
    stats: dict[str, dict[str, int]] = {}
    tool_exempt = 0
    for p in paths:
        fam = family_of(p)
        base = p.replace("\\", "/").rsplit("/", 1)[-1]
        if fam == "artifacts" and TOOL_ARTIFACT_RE.match(base):
            tool_exempt += 1
            continue
        vs = check_name(p)
        st = stats.setdefault(fam, {"total": 0, "bad": 0})
        st["total"] += 1
        if vs:
            st["bad"] += 1
            bad.append((p, vs))
    coll = []
    for g in case_collisions(paths):
        lowered = {x.lower() for x in g}
        if len(lowered) > 1:
            coll.append(g)
    return {"files": len(paths), "bad": len(bad), "details": bad, "stats": stats,
            "tool_exempt": tool_exempt, "collisions": coll}


def _print_report(rep: dict, full: bool, strict: bool) -> int:
    print("---- 批次命名 v2 判据（%s）----" % ("全量审计" if full else "增量"))
    for fam in sorted(rep["stats"]):
        st = rep["stats"][fam]
        print("  %-12s 文件 %4d · 违规 %4d" % (fam, st["total"], st["bad"]))
    if rep["tool_exempt"]:
        print("  工具产物豁免 %d 件（W1431 前历史清单·生成器已改吐 _w####_cascade_files.txt）" % rep["tool_exempt"])
    cap = 200 if full else 50
    for p, vs in rep["details"][:cap]:
        print("  FAIL  %s" % p)
        for code, msg in vs:
            print("        [%s] %s" % (code, msg))
    if len(rep["details"]) > cap:
        print("  … 余 %d 件（用 --json 取全量）" % (len(rep["details"]) - cap))
    for g in rep["collisions"]:
        print("  FAIL  大小写冲突同目录：%s" % " / ".join(g))
    print("---- 批次命名：%d 违规 / %d 文件 ----" % (rep["bad"], rep["files"]))
    if strict and (rep["bad"] or rep["collisions"]):
        return 1
    return 0


def self_test() -> int:
    cases = [
        ("scripts/output/_w1428_spec.json", 0),
        ("scripts/output/_w099_spec.json", 1),           # N1 3 位
        ("scripts/output/_cascade_files_W1002.txt", 0),   # 工具产物豁免
        ("docs/11-方案报告/计划方案/w1040-任务分级协议入库.md", 0),
        ("docs/11-方案报告/计划方案/执行前计划-W1040-任务分级.md", 2),  # N2+N3
        ("tests/unit/test_w1428_batch_naming.py", 0),
        ("tests/unit/test_w266_legacy.js", 1),           # N1 3 位（合成路径·非仓内实文件）
        ("scripts/w1327_related_links.py", 0),
        ("scripts/w1327-related-links.py", 1),            # N3 分隔符
        ("assets/promo/plate-set/w1013-plate-preview.png", 0),
        ("assets/promo/plate-set/preview-w9999-sheet.png", 1),  # N3（合成路径）
        ("archive/docs/CHANGELOG-ARCHIVE-tier2-W400-W559.md", 0),  # 归档豁免
        ("README.md", 0),
    ]
    ok = 0
    for path, want in cases:
        vs = check_name(path)
        good = len(vs) == want
        ok += good
        extra = "" if good else "  实得 %s" % vs
        print("%s  %s 期望 %d 违规 实得 %d%s" % ("PASS" if good else "FAIL", path, want, len(vs), extra))
    coll = case_collisions(["a/W1.md", "a/w1.md"])
    good = len(coll) == 1
    ok += good
    print("%s  T14 大小写冲突同目录必中" % ("PASS" if good else "FAIL"))
    print("%d/%d 通过" % (ok, len(cases) + 1))
    return 0 if ok == len(cases) + 1 else 1


def main() -> int:
    argv = sys.argv[1:]
    if "--self-test" in argv:
        return self_test()
    full = "--full" in argv
    strict = "--strict" in argv
    as_json = "--json" in argv

    paths = collect_tracked() if full else collect_incremental()
    if paths is None:
        print("FAIL  判据不可执行：git 不可用（fail-closed·禁静默放行）")
        return 2
    if not paths:
        print("---- 批次命名：0 违规 / 0 文件（本批无新增或改名件）----")
        return 0
    rep = audit(paths)
    if as_json:
        details = []
        for p, vs in rep["details"]:
            rules = []
            for code, msg in vs:
                rules.append([code, msg])
            details.append({"path": p, "rules": rules})
        print(json.dumps({"mode": "full" if full else "incremental", "files": rep["files"],
                          "bad": rep["bad"], "details": details,
                          "stats": rep["stats"], "collisions": rep["collisions"]},
                         ensure_ascii=False, indent=1))
        return 0
    return _print_report(rep, full, strict)


if __name__ == "__main__":
    sys.exit(main())
