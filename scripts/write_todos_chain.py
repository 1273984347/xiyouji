#!/usr/bin/env python3
"""write_todos_chain.py — TODOS「最后更新」链写入器（W1591·T32·F1 病历照单）.

F1 病历（Phase0 基线记录 §三）：TODOS「最后更新」链**有闸无写入器**——判据在
（utils.update_chain.check_line + check_registration_surface），写入靠手工前置
（W1582 当日实证）。本脚本 = 写入器：

  · 把本批条目（缺省取 spec.head_entry，形如「YYYY-MM-DD（W#### 主题）」）幂等
    upsert 进 TODOS.md 唯一「最后更新」链首并裁到 ≤3 条（同批号替换·指针保留）；
  · 同一实现已接入 batch_cascade `_face_todos`（级联落盘面·每批自动写）；
    本 CLI 供单跑/补写/自检。

用法：
  python scripts/write_todos_chain.py --spec scripts/output/_w####_spec.json [--apply]
  python scripts/write_todos_chain.py --entry "2026-12-31（W1591 示例）" [--apply]
  python scripts/write_todos_chain.py --self-test
（缺省 dry-run 只报告不写盘；--apply 才写）。退出码：0 成功 / 1 失败。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from utils import update_chain as uc  # noqa: E402

ROOT = _HERE.parent
TODOS = ROOT / "TODOS.md"


def entry_from_spec(spec_path):
    """从 spec.head_entry 取本批条目（缺省来源）。"""
    data = json.loads(pathlib.Path(spec_path).read_text(encoding="utf-8"))
    return str(data.get("head_entry") or "").strip()


def apply_entry(text, entry):
    """把 entry 写进 TODOS 文本的唯一「最后更新」链。返回 (new_text, status)。"""
    line = uc.find_chain_line(text)
    if line is None:
        raise ValueError("TODOS.md 无「最后更新」链行")
    new_line, status = uc.upsert_entry(line, entry)
    if status == "unchanged":
        return text, status
    return text.replace(line, new_line, 1), status


def write_todos(entry, root=ROOT, apply=False):
    """对 <root>/TODOS.md 执行写入（apply=False 只报告）。返回 status。"""
    p = pathlib.Path(root) / "TODOS.md"
    text = p.read_text(encoding="utf-8")
    new_text, status = apply_entry(text, entry)
    if apply and status != "unchanged":
        p.write_text(new_text, encoding="utf-8", newline="")
    return status


def _self_test():
    fails = []
    base = ("> 最后更新：2026-12-31（W1590 旧批）·2026-12-31（W1589 旧批）·"
            "2026-12-30（W1588 旧批）·（W1550 及更早批次详见 CHANGELOG.md）\n正文\n")
    new, st = apply_entry(base, "2026-12-31（W1591 新批）")
    head = new.splitlines()[0]
    if st != "inserted":
        fails.append("新批应 inserted（现 %r）" % st)
    if not head.startswith("> 最后更新：2026-12-31（W1591 新批）·2026-12-31（W1590 旧批）"):
        fails.append("新批应置顶：%r" % head[:80])
    if "W1588 旧批" in head:
        fails.append("链满 3 条应裁尾（W1588 应被裁）：%r" % head[:120])
    if "（W1550 及更早批次详见 CHANGELOG.md）" not in head:
        fails.append("指针项应保留")
    again, st2 = apply_entry(new, "2026-12-31（W1591 新批）")
    if st2 != "unchanged" or again != new:
        fails.append("幂等重跑应 unchanged/原样")
    rep, st3 = apply_entry(new, "2026-12-31（W1591 改名后）")
    if st3 != "replaced" or not rep.splitlines()[0].startswith("> 最后更新：2026-12-31（W1591 改名后）·"):
        fails.append("同批号应 replaced 并置顶：%r / %r" % (st3, rep.splitlines()[0][:60]))
    try:
        apply_entry(base, "没有日期前缀的坏条目")
        fails.append("不合规条目应抛 ValueError")
    except ValueError:
        pass
    if fails:
        for f in fails:
            print("FAIL  %s" % f)
        return 1
    print("自测通过：inserted 置顶/裁尾/指针保留/幂等 unchanged/同号 replaced/坏条目 fail-closed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", help="从 spec.head_entry 取条目")
    ap.add_argument("--entry", help="直接给条目「YYYY-MM-DD（W#### 主题）」")
    ap.add_argument("--file", default=str(TODOS), help="目标文档（缺省仓内 TODOS.md）")
    ap.add_argument("--apply", action="store_true", help="落盘（缺省只报告）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return _self_test()
    entry = (args.entry or "").strip()
    if not entry and args.spec:
        entry = entry_from_spec(args.spec)
    if not entry:
        print("FAIL  --entry 或 --spec 至少给一个（或 --self-test）")
        return 1
    p = pathlib.Path(args.file)
    try:
        text = p.read_text(encoding="utf-8")
        new_text, status = apply_entry(text, entry)
    except ValueError as e:
        print("FAIL  %s" % e)
        return 1
    if args.apply and status != "unchanged":
        p.write_text(new_text, encoding="utf-8", newline="")
    print("%s  最后更新链 entry=%s（status=%s%s）"
          % ("OK   " if args.apply or status == "unchanged" else "DRY  ",
             entry, status, "" if args.apply or status == "unchanged" else "·加 --apply 落盘"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
