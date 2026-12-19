"""file_scan.py — guardrails 共享的 Python 文件扫描工具（W1519 去重）。

`iter_py_files` 原在 check_nested_comprehension.py 与 once_call.py 各写一份，
W1519 收敛到此模块；两脚本保留同名薄包装维持公开函数集不变。
"""
from __future__ import annotations

from pathlib import Path

SKIP_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    "archive",
    "tmpe",
    ".mypy_cache",
    ".ruff_cache",
    ".pytest_cache",
    "dist",
}


def iter_py_files(targets: list[str]) -> list[Path]:
    """展开目标路径中的 .py 文件（跳过 SKIP_DIRS·去重排序）。"""
    files: list[Path] = []
    for raw in targets:
        p = Path(raw)
        if p.is_file() and p.suffix == ".py":
            files.append(p.resolve())
        elif p.is_dir():
            for f in p.rglob("*.py"):
                if not any(part in SKIP_DIRS for part in f.parts):
                    files.append(f.resolve())
    return sorted(set(files))
