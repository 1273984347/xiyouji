#!/usr/bin/env python3
"""gen_contract_map.py — 从冻结期望集生成映射表（确定性·W1548）

**唯一合法路径**：`contract_expectations.json`（人工审核冻结的静态快照）
→ `contract_map.json`（记录级定型映射表）。

**禁止**用 `contract.py --detect`（探测器输出）生成映射表——那会让映射表与
判定逻辑同源 ⇒「映射表 ≡ 产物」只能证明同口径（假绿·盲审 F1）。
本脚本存在的意义就是把这条纪律**机械化**：映射表只能由冻结集派生。

用法：
    python modernization/tools/gen_contract_map.py            # 写盘
    python modernization/tools/gen_contract_map.py --check    # 只校验是否一致（退出码 0/1）
    python modernization/tools/gen_contract_map.py --help
"""
from __future__ import annotations

import argparse
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
TOOLS = HERE
MAP_PATH = TOOLS / "contract_map.json"
EXPECT_PATH = TOOLS / "contract_expectations.json"

NOTE = ("45 份源数据集的记录级定型映射表。权威来源为 contract_expectations.json"
        "（人工审核冻结的静态快照）；本表由冻结集派生，不独立判定。"
        "生成器：modernization/tools/gen_contract_map.py（禁由 detector 生成）。")


def build_map(exp):
    """由冻结期望集构造映射表（纯函数·确定性）。"""
    out = {
        "version": exp.get("version", "1.0.0"),
        "coding_doc": exp.get("coding_doc", "dataset/CODING.md"),
        "note": NOTE,
        "datasets": [],
    }
    for f, v in exp["datasets"].items():
        e = {
            "file": f,
            "contract_type": v["contract_type"],
            "records": [
                {"path": r["path"], "type": r["type"], "count": r["count"],
                 "basis": "冻结期望集（人工审核）"}
                for r in v["records"]
            ],
        }
        if v.get("weight_scale"):
            e["weight_scale"] = v["weight_scale"]
        out["datasets"].append(e)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="只校验映射表与冻结集一致（不写盘）")
    args = ap.parse_args(argv)

    if not EXPECT_PATH.exists():
        print("FAIL 冻结期望集缺失：%s" % EXPECT_PATH)
        return 1
    exp = json.loads(EXPECT_PATH.read_text(encoding="utf-8"))
    want = build_map(exp)
    want_text = json.dumps(want, ensure_ascii=False, indent=2) + "\n"

    if args.check:
        if not MAP_PATH.exists():
            print("FAIL 映射表缺失：%s（跑 python modernization/tools/gen_contract_map.py）" % MAP_PATH)
            return 1
        cur_text = MAP_PATH.read_text(encoding="utf-8")
        if cur_text != want_text:
            print("FAIL 映射表与冻结期望集不一致（跑 python modernization/tools/gen_contract_map.py 重建）")
            return 1
        print("---- 映射表一致性：%d 份数据集 · OK ----" % len(want["datasets"]))
        return 0

    MAP_PATH.write_text(want_text, encoding="utf-8")
    print("映射表已生成：%s · %d 份数据集" % (MAP_PATH.name, len(want["datasets"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
