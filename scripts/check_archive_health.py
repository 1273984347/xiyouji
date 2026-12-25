#!/usr/bin/env python3
"""check_archive_health.py — 归档区健康探针（W994 建·报告型 exit 0）。

背景（W824 定律再实证）：文档规范 §11.2 的「归档件超 1MB → 二级归档」自 W513 执行一次后
掉档——W994 体检实测 CHANGELOG-ARCHIVE 1198KB / file-index-ARCHIVE 1070KB 双双破线零反应。
本探针把三条纯文字条款机器化：
  T1 tier-2 判距：一级归档件 vs 1MB（§11.2）——≥800KB WARN·破线 ⚠（修法=archive_tier2.py）
  T2 归档 scripts 台账对账：顶层散件须有单件行；batches/ 段目录须有组行覆盖（archive/README.md）
  T3 冷存储语义标注：batches/README.md 须含冷存储/禁运行警告（W836 教训：归档件 ROOT 上溯
     失效·直接运行会错——无标注则后来者可能误跑）
  T4 汇总：归档区 tracked 体积/件数

用法：
  py -3 scripts/check_archive_health.py            # 报告（exit 0·破线行 ⚠ 前缀）
  py -3 scripts/check_archive_health.py --strict   # 破线/缺标注 exit 1（门禁候选）
  py -3 scripts/check_archive_health.py --self-test
"""

from __future__ import annotations

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIMIT = 1024 * 1024  # §11.2 一级归档 1MB 线
WARN = 800 * 1024  # 判距预警线（80%）
T1_FILES = (
    "CHANGELOG-ARCHIVE.md",
    "file-index-ARCHIVE.md",
    "HANDOVER-ARCHIVE.md",
    "AGENTS-ARCHIVE.md",
    "STRUCTURE-ARCHIVE.md",
    "W批次编号对账表-ARCHIVE.md",
)
COLD_MARKS = ("冷存储", "禁运行", "不可直接运行", "ROOT 上溯")
# W1335：archive/docs 总量上限（分卷之后仍须防「每卷都在线下、总量无人管」）
ARCH_DOCS_CAP = 12 * 1024 * 1024


def t5_archive_coverage(arch_dir=None, ledger_rows=None):
    """T5：归档分卷覆盖完备性（W1335·纯函数）。

    判据：**台账登记过的 W 号**必须在正本或某归档卷找到段；找不到且该行无
    「占位空号/让号/成果已并入」类说明 ⇒ 缺段；同家族内一号多卷 ⇒ 重复。
    返回 dict(missing, duplicates, explained, checked)（缺失时 checked/missing 均可复算）。
    """
    import gen_archive_manifest as gam

    arch_dir = arch_dir or os.path.join(ROOT, "archive", "docs")
    fams = {}
    for fam in gam.FAMILIES:
        _vols, union, dup = gam.scan_family(arch_dir, fam)
        union |= gam.live_numbers(fam)
        fams[fam] = {"_union": union, "duplicates": dup}
    rows = ledger_rows if ledger_rows is not None else gam.load_ledger_rows()
    return gam.t5_coverage(fams, rows, exemptions=gam.load_t5_exemptions())


def t6_arch_docs_total(arch_dir=None):
    """T6：archive/docs 总量（字节）——超 ARCH_DOCS_CAP 判红。"""
    arch_dir = arch_dir or os.path.join(ROOT, "archive", "docs")
    total = 0
    for dp, _dn, fs in os.walk(arch_dir):
        for f in fs:
            fp = os.path.join(dp, f)
            if os.path.exists(fp):
                total += os.path.getsize(fp)
    return total


# W1014 接线升格：原为死常量（定义即弃·且漏 w10xx）——现作段全集权威源，T2 用它与磁盘
# batches/<段>/ 双向对账，「新桶未在 _STRICT 枚举 / 枚举了但磁盘无」即报，堵死桶漂移盲区。
# W1105 根修：段全集**从磁盘 tracked 自动派生**，不再维护手写常量。
#
# 原形态是硬编码枚举 ⇒ 每新建一个批次段目录（w1071/w1073/…/w1100）都必然滞后，
# 表现为 T2「磁盘新桶未入 BATCHES_SEG 枚举」告警 ⇒ 该失败模式被逐个补枚举掩盖，
# 每批都要记得改本常量（9 次滞后实证）。⇒ 改为派生：**磁盘有段即段全集**，
# 于是「新建段目录」的必做动作只剩一处——archive/README.md 补组行（segs_missing 判据）。
#
# 保留 BATCHES_SEG 名字与调用面（自测/外部引用兼容），但它现在是**派生值**而非声明。
def _disk_batches_segments():
    """磁盘 tracked 的 batches/<段>/ 段全集（纯函数·供自测注入）。"""
    import subprocess as _sp

    out = _sp.run(
        # W1155（深度审计 #72）：原实现无 -C ROOT ⇒ 子目录/cwd 变化时取面错位（同一脚本
        # 两种 cwd 两种结论）；并显式检查 returncode（git 失败时 stdout 空 ⇒ 段集空 ⇒ 假绿）。
        ["git", "-C", ROOT, "-c", "core.quotepath=false", "ls-files"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if out.returncode != 0:
        raise SystemExit("FAIL git ls-files 不可用（archive 段全集权威源失效·fail-closed）")
    out = out.stdout
    pre = "archive/scripts/batches/"
    segs = set()
    for p in out.splitlines():
        if p.startswith(pre):
            parts = p[len(pre) :].split("/")
            if len(parts) >= 2 and parts[0]:
                segs.add(parts[0])
    return sorted(segs)


BATCHES_SEG = tuple(_disk_batches_segments())


def _kb(n: int) -> str:
    return "%.0fKB" % (n / 1024)


def t1_sizes(arch_dir):
    """T1：一级归档件体积 → [(名, 字节, 超线?, 预警?)]（纯函数·供单测）。"""
    rows = []
    for name in T1_FILES:
        p = os.path.join(arch_dir, name)
        size = os.path.getsize(p) if os.path.exists(p) else -1
        rows.append((name, size, size > LIMIT, WARN <= size <= LIMIT))
    return rows


def t2_coverage(tracked, readme_text, batches_seg=None):
    r"""T2：归档 scripts 台账对账（纯函数·W994 语义：组行/计数对账而非逐件行——
    W735 存量 200+ 件从未逐件登记是既定形态，逐件检查会误报风暴）。

    tracked = archive/scripts/ 下全部 tracked 相对路径（repo 根相对·posix）。
    检查三面：
      ① 顶层文件（depth-1）：README 须有顶层存量组行 `| \`archive/scripts/\`（顶层存量 +N 件）`
         且 N == 磁盘实数（计数漂移即报）；
      ② 子目录（attic/audit/review-pass3 等）：README 须提及 `archive/scripts/<dir>`；
      ③ batches/<段>/：README 须有 `archive/scripts/batches/<段>` 组行或结构树提及。
      ④ （W1014 接线升格）段全集双向对账：磁盘 batches 段 ⊆ BATCHES_SEG（声明全集·新桶
         未入枚举即报）∪ 枚举段须存在于磁盘 tracked（防声明陈腐·同第 52 槽 L3 语义）。
         batches_seg=None 时跳过（保持纯函数既有调用面兼容·自测用默认档）。
    返回 dict(top_disk, top_row, subdirs_missing, segs_missing, segs_unlisted, segs_stale)。
    """
    top, subdirs, segs = [], set(), set()
    for rel in tracked:
        rest = rel[len("archive/scripts/") :]
        if rest.startswith("batches/"):
            parts = rest.split("/")
            if len(parts) >= 3 and parts[1]:
                segs.add(parts[1])  # batches/<段>/<文件> 才算段成员；batches 自身 README/index 不算
        elif "/" in rest:
            subdirs.add(rest.split("/", 1)[0])
        elif rest:
            top.append(rest)
    m = re.search(r"\|\s*`archive/scripts/`（顶层存量 \+(\d+) 件）", readme_text)
    top_row = int(m.group(1)) if m else None
    subdirs_missing = sorted(
        d for d in subdirs if (d + "/") not in readme_text and ("archive/scripts/%s" % d) not in readme_text
    )
    segs_missing = sorted(s for s in segs if ("batches/%s" % s) not in readme_text)
    # ④ W1014 接线升格：BATCHES_SEG 由死常量上岗为「段全集权威源」——双向对账
    segs_unlisted = segs_stale = []
    if batches_seg is not None:
        declared = set(batches_seg)
        segs_unlisted = sorted(s for s in segs if s not in declared)
        segs_stale = sorted(s for s in declared if s not in segs)
    return {
        "top_disk": len(top),
        "top_row": top_row,
        "subdirs_missing": subdirs_missing,
        "segs_missing": segs_missing,
        "segs_unlisted": segs_unlisted,
        "segs_stale": segs_stale,
    }


def t3_cold_warning(readme_text):
    return any(m in readme_text for m in COLD_MARKS)


def _t2_accounting(cov, lines, problems):
    """W1155（提取降复杂度）：T2 顶层/子目录/段目录对账判定（自 run 内联块下沉）。"""
    if cov["top_row"] is None:
        problems.append("T2 顶层存量组行缺失")
        lines.append(
            "T2  ⚠ 顶层存量组行缺失（磁盘 %d 件）——修法=archive/README.md 台账补 `archive/scripts/`（顶层存量 +N 件）行"
            % cov["top_disk"]
        )
    elif cov["top_row"] != cov["top_disk"]:
        problems.append("T2 顶层计数漂移：台账 %d ≠ 磁盘 %d" % (cov["top_row"], cov["top_disk"]))
        lines.append(
            "T2  ⚠ 顶层计数漂移：台账 + %d 件 ≠ 磁盘 %d 件——修法=更新顶层组行计数" % (cov["top_row"], cov["top_disk"])
        )
    else:
        lines.append(
            "T2  顶层存量对账一致（%d 件）·子目录缺 %s·段目录缺 %s"
            % (cov["top_disk"], cov["subdirs_missing"] or "无", cov["segs_missing"] or "无")
        )
    if cov["subdirs_missing"]:
        problems.append("T2 子目录未登记：%s" % cov["subdirs_missing"])
        lines.append("T2  ⚠ 子目录缺结构树/台账提及：%s" % "、".join(cov["subdirs_missing"]))
    if cov["segs_missing"]:
        problems.append("T2 段目录缺组行：%s" % cov["segs_missing"])
        lines.append("T2  ⚠ 段目录缺组行：%s" % "、".join(cov["segs_missing"]))
    # W1014 接线升格：段全集双向对账（BATCHES_SEG 上岗·堵死新桶漂移与声明陈腐盲区）
    if cov["segs_unlisted"]:
        problems.append("T2 段全集派生与磁盘不符：%s" % cov["segs_unlisted"])
        lines.append("T2  ⚠ 段全集派生值与磁盘不一致：%s——修法=重跑本脚本刷新派生" % "、".join(cov["segs_unlisted"]))
    if cov["segs_stale"]:
        problems.append("T2 段全集派生含磁盘不存在的段：%s" % cov["segs_stale"])


def _t5_t6_report(lines, gate_problems, docs_dir):
    """T5/T6 判定与汇总行（W1336 提取降复杂度·同 `_t2_accounting` 形态）。

    返回需并入 problems 的条目（= gate_problems 本身，便于 run() 一行收口）。
    """
    # T5（W1335）：分卷覆盖完备性——台账登记号必须在正本或某卷找到段（空号行须自带说明）
    cov5 = t5_archive_coverage(docs_dir)
    if cov5["duplicates"]:
        for fam, dup in cov5["duplicates"].items():
            sample = ", ".join("W%s" % w for w in list(dup)[:5])
            gate_problems.append("T5 %s 家族同号多卷：%d 号（%s…）" % (fam, len(dup), sample))
            lines.append("T5  ⚠ %s 家族同号多卷 %d 号（%s…）——修法=保留一卷·另一卷人工核后迁出"
                         % (fam, len(dup), sample))
    if cov5["missing"]:
        sample = ", ".join("W%d" % w for w in cov5["missing"][:8])
        gate_problems.append("T5 台账登记但无段：%d 号（%s…）" % (len(cov5["missing"]), sample))
        lines.append("T5  ⚠ 台账登记但正本与归档均无段：%d 号（%s…）——修法=补段或在该台账行标注"
                     "「占位空号/让号」" % (len(cov5["missing"]), sample))
    else:
        lines.append("T5  覆盖完备：台账 %d 号全部有段或自带空号说明（豁免 %d 号·显式豁免簿 %d 号）"
                     % (cov5["checked"], cov5["explained"], len(cov5["exempt"])))
    # T6（W1335）：archive/docs 总量上限
    docs_total = t6_arch_docs_total(docs_dir)
    if docs_total > ARCH_DOCS_CAP:
        gate_problems.append("T6 archive/docs 总量 %s 超 %s" % (_kb(docs_total), _kb(ARCH_DOCS_CAP)))
        lines.append("T6  ⚠ archive/docs 总量 %s 超上限 %s——修法=归档分流/裁量"
                     % (_kb(docs_total), _kb(ARCH_DOCS_CAP)))
    else:
        lines.append("T6  archive/docs 总量 %s（上限 %s）" % (_kb(docs_total), _kb(ARCH_DOCS_CAP)))
    return gate_problems


def run(strict=False, prefix="", gate=False):
    import tracked_files as tf

    lines, problems = [], []
    # W1336：T5/T6 升为**阻断门禁**（用户 2026-11-27 批准）——--gate 模式下只有这两族的
    # 问题决定退出码；T1b/T2/T3 属存量债务与报告面，不参与阻断（避免门禁变成长期常红）。
    gate_problems = []
    arch = os.path.join(ROOT, "archive")
    if not os.path.isdir(os.path.join(arch, "docs")):
        # W1544（B 级瘦身批 2）：archive/ 整体移出（git 历史可恢复）⇒ 归档健康门禁退役·优雅跳过
        if gate:
            print("---- 归档覆盖门禁（T5/T6）：0 FAIL（归档已 W1544 退役·跳过）----")
        print("归档健康探针：archive/ 已移出（W1544 B 级瘦身）·0 项待办·跳过")
        return 0

    # T1
    for name, size, over, warn in t1_sizes(arch and os.path.join(arch, "docs")):
        if size < 0:
            continue
        mark = ""
        if over:
            mark = "  ⚠ 破 1MB 线——修法=py -3 scripts/archive_tier2.py"
            problems.append("T1 %s %s 破线" % (name, _kb(size)))
        elif warn:
            # 判距预警只标记不入 problems——W994 review 修正：回线后两件常驻 800KB+ 预警带，
            # strict 若判红则门禁候选永红（语义对齐 docstring「破线/缺标注 exit 1」）
            mark = "  (判距预警 ≥800KB)"
        lines.append("T1  %-38s %8s%s" % (name, _kb(size), mark))
    # T1b：tier2 容器体积报告（§11.2 无 tier-3 形态·>1MB 打「登记观察」浮出待政策）
    for name in sorted(os.listdir(os.path.join(arch, "docs"))):
        if "-tier2" not in name or not name.endswith(".md"):
            continue  # 容器=基名 -tier2.md + 范围件 -tier2-W<lo>-W<hi>.md（W995 拆分约定）
        p = os.path.join(arch, "docs", name)
        size = os.path.getsize(p)
        # W995 升格：拆分约定落地后 tier2 单件 ≤1MB 可执行（archive_tier2 容量判断自动开新范围件）
        # → 破线从「登记观察」升为 problem（strict 判红·修法=按 W 段拆分）
        if size > LIMIT:
            problems.append("T1b %s %s 破线——修法=按 W 段拆分为范围命名件" % (name, _kb(size)))
            lines.append("T1b %-38s %8s  ⚠ 破 1MB——修法=按 W 段拆分为范围命名件（W995 约定）" % (name, _kb(size)))
        else:
            lines.append("T1b %-38s %8s" % (name, _kb(size)))

    # T2（W1155 提取降复杂度：对账细节下沉 _t2_accounting）
    tracked = sorted(
        r.replace(os.sep, "/") for r in tf.tracked_files() if r.replace(os.sep, "/").startswith("archive/scripts/")
    )
    readme_p = os.path.join(arch, "README.md")
    readme = open(readme_p, encoding="utf-8", errors="replace").read() if os.path.exists(readme_p) else ""
    cov = t2_coverage(tracked, readme, batches_seg=BATCHES_SEG)
    _t2_accounting(cov, lines, problems)
    # T3
    batches_readme = os.path.join(arch, "scripts", "batches", "README.md")
    btxt = open(batches_readme, encoding="utf-8", errors="replace").read() if os.path.exists(batches_readme) else ""
    if t3_cold_warning(btxt):
        lines.append("T3  冷存储/禁运行警告在位（batches/README.md）")
    else:
        problems.append("T3 batches/README 缺冷存储警告")
        lines.append("T3  ⚠ batches/README.md 缺冷存储/禁运行警告（W836：归档件 ROOT 上溯失效·误跑会错）")

    # T4
    total = (
        sum(os.path.getsize(os.path.join(dp, f)) for dp, _dn, fs in os.walk(arch) for f in fs)
        if os.path.isdir(arch)
        else 0
    )
    lines.append("T4  归档区合计 %s（tracked %d 件·archive/scripts 下）" % (_kb(total), len(tracked)))

    problems.extend(_t5_t6_report(lines, gate_problems, os.path.join(arch, "docs")))

    for ln in lines:
        print(prefix + ln)
    if gate:
        # 阻断模式：汇总行形态固定（verify 的 StrictGate 以 marker 判定「真跑过」）
        print("---- 归档覆盖门禁（T5/T6）：%d FAIL ----" % len(gate_problems))
        return 1 if gate_problems else 0
    print("---- 归档健康探针：%d 项待办（报告型·修法见各行）----" % len(problems))
    if strict and problems:
        return 1
    return 0


def _self_test() -> int:
    import tempfile

    fails = []
    # t1_sizes：超线/预警/正常
    td = tempfile.mkdtemp()
    for name, kb in (("CHANGELOG-ARCHIVE.md", 1100), ("file-index-ARCHIVE.md", 850), ("AGENTS-ARCHIVE.md", 10)):
        open(os.path.join(td, name), "wb").write(b"x" * (kb * 1024))
    rows = dict((n, (s, o, w)) for n, s, o, w in t1_sizes(td))
    if (not rows["CHANGELOG-ARCHIVE.md"][1]) or (not rows["file-index-ARCHIVE.md"][2]) or rows["AGENTS-ARCHIVE.md"][1]:
        fails.append("T1 判定错")
    # t2_coverage：顶层计数对账/子目录/段目录
    tracked = [
        "archive/scripts/_old_a.py",
        "archive/scripts/legacy.py",
        "archive/scripts/attic/x.py",
        "archive/scripts/batches/w9xx/_b.py",
    ]
    readme = (
        "| `archive/scripts/`（顶层存量 +2 件） | … | W | d | r |\n"
        "结构树提及 archive/scripts/attic 与 archive/scripts/batches/w9xx 组行"
    )
    cov = t2_coverage(tracked, readme)
    if cov["top_disk"] != 2 or cov["top_row"] != 2 or cov["subdirs_missing"] or cov["segs_missing"]:
        fails.append("T2 齐备态判定错：%s" % cov)
    cov2 = t2_coverage(tracked + ["archive/scripts/new_orphan.py"], readme)
    if cov2["top_row"] != 2 or cov2["top_disk"] != 3:
        fails.append("T2 计数漂移判定错：%s" % cov2)
    cov3 = t2_coverage(tracked, readme.replace("batches/w9xx", "batches/w8xx"))
    if cov3["segs_missing"] != ["w9xx"]:
        fails.append("T2 段缺组行判定错：%s" % cov3)
    # cov4：W1014 接线升格——段全集双向对账可证伪（磁盘新桶未入枚举 / 枚举陈腐）
    seg_enum = ("w9xx",)  # 只枚举 w9xx
    # ① tracked 有 w10xx 但枚举无 → segs_unlisted 抓到（正是本仓 W1006 前 BATCHES_SEG 漏 w10xx 的盲区）
    t_unlisted = tracked + ["archive/scripts/batches/w10xx/_c.py"]
    c4 = t2_coverage(t_unlisted, readme + " batches/w10xx", batches_seg=seg_enum)
    if c4["segs_unlisted"] != ["w10xx"]:
        fails.append("T2 cov4 新桶未入枚举应抓到 w10xx：%s" % c4["segs_unlisted"])
    # ② 枚举有 w5xx 但磁盘无 → segs_stale 抓到（声明陈腐）
    c5 = t2_coverage(tracked, readme + " batches/w9xx", batches_seg=("w5xx", "w9xx"))
    if c5["segs_stale"] != ["w5xx"] or c5["segs_unlisted"]:
        fails.append("T2 cov5 枚举陈腐应抓到 w5xx 且 unlisted 空：%s" % c5)
    # ③ 默认档（batches_seg=None）双向键均空——保持既有调用面兼容
    if t2_coverage(t_unlisted, readme + " batches/w10xx")["segs_unlisted"]:
        fails.append("T2 cov6 batches_seg=None 不应触发对账")
    # t3
    if t3_cold_warning("无警告文本") or not t3_cold_warning("本目录为冷存储·禁运行"):
        fails.append("T3 判定错")
    print()
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：tier-2 判距/orphan/冷存储判定（判据可证伪）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="归档区健康探针（W994·T5/T6 阻断档 W1336）")
    ap.add_argument("--strict", action="store_true", help="破线/缺标注 exit 1（门禁候选）")
    ap.add_argument("--gate", action="store_true",
                    help="阻断档：仅 T5 覆盖完备性 / T6 总量超标 ⇒ exit 1（第 84 槽）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    return run(strict=args.strict, gate=args.gate)


if __name__ == "__main__":
    sys.exit(main())
