#!/usr/bin/env python3
"""archive_ledger_rows.py — 台账对账表行归档常驻工具（W970 建·W968 一次性拆分的工具化）。

职责：台账正本（docs/00-导读/W批次编号对账表.md）超窗时，把最老的行按**号序**迁入
archive/docs/W批次编号对账表-ARCHIVE.md（W968 建容器）。与 archive_segments.py（段式）
互补：台账是表格行且行序有穿插（W968 实证 52 处），必须按号切分而非位置切分。

守恒断言（五道，与 W968 迁移同款）：
  A1 行数守恒：拆前行数 = 留存 + 迁出
  A2 内容守恒：迁出行逐条字节出现在迁后归档
  A3 正本非行内容逐字节不动
  A4 parse_ledger 语义不变：max W 不变、在途行集合不变、迁出最大号 < 留存最小号
  A5 归档行保持原文件相对顺序

窗口：正本 60 行（check_doc_size_budget C5 硬判据）。默认 --keep 59（预留当批认领 +1）。

用法：
  py -3 scripts/archive_ledger_rows.py --dry-run
  py -3 scripts/archive_ledger_rows.py --apply
  py -3 scripts/archive_ledger_rows.py --keep 55 --apply
退出码：0 成功；1 断言失败（零落盘）。
"""
from __future__ import annotations

import argparse
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preflight_check as pf  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join("docs", "00-导读", "W批次编号对账表.md")
ARC = os.path.join("archive", "docs", "W批次编号对账表-ARCHIVE.md")
ROW_RE = re.compile(r"^\| W(\d{3,4}) ")

# 占位 touches 形态（台账「—」「—（待其登记）」「—（待回填）」等）——**不算真实 touches**。
# 理由（W1204 实证）：并行会话的**预约占位行** touches 填的是占位符而非文件清单，
# 若按「非空即真实」判定 ⇒ 这类行被判真在途 ⇒ 永不迁出 ⇒ 而它恰好是最老行时
# **窗口被锁死**（正本 61 行 > keep 60），工具自报「在途行占满窗口·须人工处置」。
# 真实故障形态：一个**从未开工**的预约号（W1140·2026-11-06 留的占位）把整条收官链卡住。
# 判定与 preflight 的「真在途」同源：状态在途 + touches 真实 + 非「已停止/让号留痕」。
_PLACEHOLDER_WORDS = ('待其登记', '待回填', '待补')
_PUNCT_ONLY = set('—–-_ （）()·、.。')


def _is_placeholder_touch(token: str) -> bool:
    """单个 touches token 是否为占位形态。"""
    t = str(token).strip()
    if not t:
        return True
    if any(w in t for w in _PLACEHOLDER_WORDS):
        return True
    return all(ch in _PUNCT_ONLY for ch in t)


def _real_touches(touches) -> list:
    """touches → 真实文件清单（滤掉占位形态）。"""
    if not touches:
        return []
    toks = [touches] if isinstance(touches, str) else list(touches)
    return [str(t).strip() for t in toks
            if not _is_placeholder_touch(str(t)) and str(t).strip()]


def _is_real_inflight(status: str, touches) -> bool:
    """**真在途**判定（唯一实现·本文件三处调用同源）。"""
    if not pf.is_inflight(status):
        return False
    if re.search(r'已停止|让号留痕', status):
        return False
    return bool(_real_touches(touches))


def _status_of(line):
    """台账行 → 状态列（第 6 格·index 5）——A4 在途判定的行级形态（W1147）。"""
    cells = [c.strip() for c in line.split("|")]
    return cells[5] if len(cells) > 5 else ""


def move(keep, apply, src_p=None, arc_p=None):
    if arc_p is None and not os.path.isdir(os.path.join(ROOT, "archive")):
        # W1544（B 级瘦身批 2）：仓库 archive/ 已移出 ⇒ 行腾窗退役·优雅跳过（自测注入 arc_p 不受影响）
        print("[SKIP] 台账归档容器已移出（W1544 B 级瘦身）·跳过行腾窗")
        return 0
    src_p = src_p or os.path.join(ROOT, SRC)
    arc_p = arc_p or os.path.join(ROOT, ARC)
    lines = open(src_p, encoding="utf-8", newline="").read().split("\n")
    row_idx = [i for i, ln in enumerate(lines) if ROW_RE.match(ln)]
    assert row_idx, "正本无行（结构异常）"
    ws = {i: int(ROW_RE.match(lines[i]).group(1)) for i in row_idx}
    ordered = sorted(row_idx, key=lambda i: -ws[i])  # 号降序
    # W1149：在途行必须保留（旧实现按纯号序切分，会把最老的在途行一起迁走 ⇒ A4 丢行）。
    led_rows = pf.parse_ledger("\n".join(lines))["rows"]
    inflight_idx = set()
    for j, i in enumerate(row_idx):
        r = led_rows[j]
        if _is_real_inflight(r["status"], r["touches"]):
            inflight_idx.add(i)
    keep_set = set(ordered[:keep]) | inflight_idx
    move_idx = [i for i in row_idx if i not in keep_set]
    # W1147 根修（A4 死锁解）：在途行**永不迁出**——最老行恰为在途时，迁出集合排除之
    # （保留在正本·占 keep 窗口），否则「窗口满 + 最老行在途 + A4 在途不许迁」三约束死锁
    # （W1144 实测 W1085/W1087 让号留痕行连续崩 A4）。在途判定与 A4 同源（preflight.is_inflight）。
    _move_set = set(move_idx)
    _inflight_idx = {i for j, i in enumerate(row_idx)
                     if i in _move_set
                     and _is_real_inflight(_status_of(lines[i]), led_rows[j]["touches"])}
    if _inflight_idx:
        print("  注：跳过在途行 %s（A4 在途不迁·保留正本）"
              % sorted(ws[i] for i in _inflight_idx))
        keep_set |= _inflight_idx
        move_idx = [i for i in move_idx if i not in _inflight_idx]
    if not move_idx:
        if len(row_idx) > keep:
            print("无迁出行但正本 %d 行 > keep %d（在途行占满窗口·须人工处置）" % (len(row_idx), keep))
            return 1
        print("无迁出行（正本 %d 行 ≤ keep %d）" % (len(row_idx), keep))
        return 0
    # W1526 根修（E-331 同族·行尾保真）：源台账为 CRLF 基底时，newline='' 读入的行尾带
    # \r ⇒ 原样写进 LF 归档即成混合行尾（W1524 已归一一次、W1526 认领腾窗再犯·实测
    # CRLF=4/LF=1498 被 test_w1453 行尾纯度判据拦下）。迁出行落档前剥 \r（A2/A5 断言
    # 以剥后形态对账，守恒口径不变）。
    moved_lines = [lines[i].rstrip("\r") for i in move_idx]
    moved_ws = [ws[i] for i in move_idx]
    kept_ws = [ws[i] for i in sorted(keep_set)]
    assert set(move_idx).isdisjoint(keep_set), "迁出与留存集合交叠（异常）"

    arc_txt = open(arc_p, encoding="utf-8", newline="").read() if os.path.exists(arc_p) else ""
    anl = "\r\n" if "\r\n" in arc_txt else "\n"
    new_arc = arc_txt
    if new_arc and not new_arc.endswith(anl):
        new_arc += anl
    note = "- %s（修剪迁入 %d 行·W%d-W%d·号序切分）" % (
        datetime.date.today().isoformat(), len(moved_lines), min(moved_ws), max(moved_ws))
    new_arc += note + anl + "\n".join(moved_lines).replace("\n", anl) + anl

    new_lines = [ln for i, ln in enumerate(lines) if i not in set(move_idx)]
    src_text = "\n".join(new_lines)

    # A1 行数守恒
    assert len(row_idx) == len(keep_set) + len(move_idx)
    # A2 内容守恒
    for mln in moved_lines:
        assert mln in new_arc, "迁出行未入档：" + mln[:50]
    # A3 非行内容逐字节不动
    old_nonrow = [ln for i, ln in enumerate(lines) if i not in set(row_idx)]
    new_nonrow = [ln for i, ln in enumerate(new_lines) if not ROW_RE.match(ln)]
    assert old_nonrow == new_nonrow, "非行内容被改动"
    # A4 parse_ledger 语义不变
    led = pf.parse_ledger(src_text)
    led_before = pf.parse_ledger("\n".join(lines))
    assert led["max_w"] == led_before["max_w"] == max(kept_ws), "max W 异常"
    assert pf.duplicate_wnums(led["rows"]) == [], "正本同号多行"
    # 只比「真在途」（有 touches 且状态非收官/停止）——已停止/让号行的 touches 是占位
    def _real_inflight(led):
        return [r["w"] for r in led["rows"]
                if _is_real_inflight(r["status"], r["touches"])]
    inflight_before = _real_inflight(led_before)
    inflight_after = _real_inflight(led)
    # A4 放宽（W997 实证）：并行会话会在扫描与落盘之间追加认领行（读-写窗口），
    # 在途集合只许增不许减——减少才是真回归（已收官行被误迁）。
    if inflight_before != inflight_after:
        lost = [w for w in inflight_before if w not in inflight_after]
        assert not lost, "在途行丢失：%s" % lost
        print("  注：在途集合较扫描时新增（并行追加）·容忍")
    # A5 归档内迁出块 = 注记行 + 迁出行按**源文件相对顺序**逐字节一致。
    # 按号切分、不要求号升序——台账行序穿插是常态（W968 实证 52 处）；旧断言
    # moved_ws == sorted(moved_ws) 与此矛盾，迁出段物理序降序时必崩（W976 修）。
    assert new_arc.endswith(note + anl + "\n".join(moved_lines).replace("\n", anl) + anl), \
        "归档内迁出块与源相对顺序不一致"

    print("迁出 %d 行（W%d-W%d）·正本留 %d 行（W%d-W%d）"
          % (len(moved_lines), min(moved_ws), max(moved_ws), len(kept_ws), min(kept_ws), max(kept_ws)))
    if apply:
        with open(src_p, "w", encoding="utf-8", newline="") as f:
            f.write(src_text)
        with open(arc_p, "w", encoding="utf-8", newline="") as f:
            f.write(new_arc)
        # W1525 根修（报告保真）：原打印用 SRC/ARC 常量而非实参路径 ⇒ 自测/注入路径时
        # 输出误导为仓内正本（实测：临时件自测打印「已落盘 docs\00-导读\…」）⇒ 打实参
        # （不换算相对路径——本机 temp 在 C: 仓在 D:，os.path.relpath 跨盘即 ValueError）。
        print("已落盘 %s + %s" % (src_p, arc_p))
    return 0


def _self_test() -> int:
    """自测（W976 重写）：不再复算切分逻辑，直接走 move() 全链路——
    升序穿插（W968 形态）、降序穿插（旧 A5 断言必崩形态）、无迁出三形态都必须成功；
    守恒五道（A1-A5）在 move() 内部生效，rc=0 即全过。旧自测的病根：自建样本的
    迁出集恰好物理升序，测不出判据会失败的最小形态（自测通过≠判据正确）。"""
    import tempfile

    def _run(rows_ws, keep):
        lines = ["| W%d | 行%d | a | b | 已收官 | s | x |" % (w, w) for w in rows_ws]
        txt = "# 台账样本\n\n" + "\n".join(lines) + "\n\n## ASCII\n- W# 三位数零填充（W001 形态）。\n"
        td = tempfile.mkdtemp()
        sp = os.path.join(td, "l.md")
        open(sp, "w", encoding="utf-8", newline="").write(txt)
        ap = os.path.join(td, "a.md")
        rc = move(keep, True, src_p=sp, arc_p=ap)
        src_after = open(sp, encoding="utf-8", newline="").read()
        arc_after = open(ap, encoding="utf-8", newline="").read() if os.path.exists(ap) else ""
        return rc, src_after, arc_after

    fails = []
    # 形态一（W968 实证）：行序≠号序·迁出集 {905,908} 物理序恰升序
    rc, src, arc = _run([910, 905, 912, 908, 911], 3)
    if rc != 0 or not all("| W%d " % w in arc for w in (905, 908)) or "| W905 " in src:
        fails.append("升序穿插形态失败（迁出/留存不符）")
    # 形态二：迁出集物理序**降序**（旧 A5 必崩的形态·W976 实证 914/915 真实台账）
    rc, src, arc = _run([914, 915, 913], 1)
    if rc != 0:
        fails.append("降序穿插形态失败（旧 A5 必崩形态未被修复覆盖）")
    elif arc.find("| W914 ") > arc.find("| W913 ") or "| W915 " not in src:
        fails.append("降序穿插形态归档序/留存错误")
    # 形态三：行数 ≤ keep·无需迁出（不建归档文件）
    rc, src, arc = _run([920, 919], 5)
    if rc != 0 or arc:
        fails.append("无迁出形态失败（不应落归档）")

    # 形态四（W1204 实证）：在途行的 touches 是**占位符**（「—（待其登记）」）⇒ 不算真在途
    #   ⇒ 窗口满时它可被迁出；否则一个**从未开工**的预约号会把整条收官链的窗口锁死
    #   （实测：正本 61 行 > keep 60 且无可迁出行 ⇒ 工具自报「在途行占满窗口·须人工处置」）
    lines4 = [
        "| W930 | 行930 | a | b | 在途（认领·未收官） | s | —（待其登记） |",
        "| W931 | 行931 | a | b | **已收官** | s | x |",
    ]
    txt4 = "# 台账样本\n\n" + "\n".join(lines4) + "\n\n## ASCII\n- W# 三位数零填充（W001 形态）。\n"
    td4 = tempfile.mkdtemp()
    sp4 = os.path.join(td4, "l.md")
    open(sp4, "w", encoding="utf-8", newline="").write(txt4)
    ap4 = os.path.join(td4, "a.md")
    rc4 = move(1, True, src_p=sp4, arc_p=ap4)
    src4 = open(sp4, encoding="utf-8", newline="").read()
    arc4 = open(ap4, encoding="utf-8", newline="").read() if os.path.exists(ap4) else ""
    if rc4 != 0 or "| W930 " not in arc4 or "| W930 " in src4:
        fails.append("占位 touches 的在途行未被迁出（窗口锁死形态·W1204 实证）")

    print()
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：升序/降序穿插 + 无迁出三形态 move() 全链路（判据可证伪）")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="台账对账表行归档（W970）")
    ap.add_argument("--keep", type=int, default=59, help="正本保留行数（默认 59=窗口 60-当批认领 1）")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    if not (args.apply or args.dry_run):
        ap.error("必须指定 --dry-run 或 --apply")
    return move(args.keep, args.apply)


if __name__ == "__main__":
    sys.exit(main())
