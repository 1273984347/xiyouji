#!/usr/bin/env python3
"""源文档 → 派生内容包的站内相对链接重定位契约（normalize 与迁移共用）。

根因：派生包输出目录层级与源文档不同，源文档中的 ../../site/*.html、
../../CHANGELOG.md、../../scripts/*.py 等相对链接若按原文照搬，派生后
会指向 modernization/site/* 等不存在的路径（INV-20 1,142 条 known-gap）。

契约：按源文档目录解析真实目标；目标必须存在于仓库根内（fail-closed），
再计算「从派生输出目录到该目标」的相对路径。已有效的派生链接不参与重定位
（幂等，不误改内容包内部相对链接）。
"""
from __future__ import annotations

import os
import pathlib
import re

LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def relocate_target(target, src_file, out_file, repo, out_root):
    """返回 (new_target, relocated)；目标不存在或越出仓库则原样返回 (target, False)。

    src_file : 源文档绝对路径（Path）
    out_file : 派生文档相对 out_root 的 Posix 路径（str）
    repo     : 仓库根绝对路径（Path）
    out_root : 派生内容包根绝对路径（Path）
    """
    path_part, sep, frag = target.partition("#")
    if not path_part or path_part.startswith(("http://", "https://", "mailto:")):
        return target, False
    resolved = (src_file.parent / path_part).resolve()
    if not (resolved.is_file() and resolved.is_relative_to(repo)):
        return target, False
    out_dir = out_root / pathlib.PurePosixPath(out_file).parent
    rel = os.path.relpath(resolved, out_dir).replace("\\", "/")
    if sep:
        rel += f"#{frag}"
    return rel, True


def relocate_markdown(text, src_file, out_file, repo, out_root):
    """只重定位「当前在输出目录下已失效」的链接；已有效链接原样保留（幂等）。"""
    out_dir = out_root / pathlib.PurePosixPath(out_file).parent

    def repl(m):
        bang, label, target = m.groups()
        path_part = target.partition("#")[0]
        if not path_part or path_part.startswith(("http://", "https://", "mailto:")):
            return m.group(0)
        if (out_dir / path_part).exists():
            return m.group(0)
        new_target, ok = relocate_target(target, src_file, out_file, repo, out_root)
        return f"{bang}[{label}]({new_target})" if ok else m.group(0)

    return LINK_RE.sub(repl, text)
