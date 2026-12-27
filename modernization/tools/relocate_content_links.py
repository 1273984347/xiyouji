#!/usr/bin/env python3
"""INV-20 根因清偿：把已生成派生包中未重定位的站内相对链接原位修正。

只改失效链接的 target，不重跑 normalize（避免覆盖后续引文核验/实体聚合等加工结果），
与 normalize.py 共用 link_relocation.relocate_markdown 同一契约。

用法：
    python modernization/tools/relocate_content_links.py --check   # 只报告待修数，不写盘
    python modernization/tools/relocate_content_links.py           # 原位修正
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parent
REPO = MOD.parent
CONTENT = MOD / "content"
from link_relocation import relocate_markdown  # noqa: E402


def entries():
    data = json.loads((CONTENT / "index.json").read_text(encoding="utf-8"))
    return {e["path"]: e["original_path"] for e in data["entries"]
            if e.get("path") and e.get("original_path")}


def run(write: bool):
    mapping = entries()
    files = 0
    links_fixed = 0
    for out_rel, src_rel in sorted(mapping.items()):
        out_file = CONTENT / out_rel
        if not out_file.is_file() or out_file.suffix != ".md":
            continue
        src_file = REPO / src_rel
        if not src_file.is_file():
            continue
        text = out_file.read_text(encoding="utf-8")
        try:
            new_text = relocate_markdown(text, src_file, out_rel, REPO, CONTENT)
        except Exception as exc:  # fail-closed：源文件定位异常不静默放过
            raise RuntimeError(f"relocate failed: {out_rel} <- {src_rel}: {exc}") from exc
        if new_text != text:
            files += 1
            links_fixed += sum(1 for a, b in zip(text.splitlines(), new_text.splitlines(), strict=False)
                               if a != b)
            if write:
                out_file.write_text(new_text, encoding="utf-8", newline="\n")
    return files, links_fixed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只统计待修文件/行数，不写盘")
    args = ap.parse_args()
    files, lines = run(write=not args.check)
    tag = "CHECK" if args.check else "FIXED"
    print(f"[{tag}] files={files} changed_lines={lines}")
    return 1 if args.check and lines > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
