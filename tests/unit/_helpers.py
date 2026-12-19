"""tests/unit 公共测试辅助（W1512 收敛四处重复实现）。

历史重复（W1512 体检）：
  - `_repo_root()` 在 test_check_path_form.py 与 test_check_refresh_order.py 逐字重复；
  - `_run()` subprocess 样板在 test_check_chart_data.py 与 test_check_chart_design_parity.py 重复；
  - `test_cli_check_pass()` 在 test_w1327_related_links.py 与 test_w1330_dashboard_interactions.py 逐字重复。

本模块只放不依赖具体门禁语义的通用件；各测试仍保留自己的脚本路径与断言文案。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def find_repo_root() -> Path:
    """向上找仓库根（pytest.ini 或 .git）。固定层数在不同测试目录深度下会取到
    不同目录（A 组 #2：原 parents[3] 迁到 tests/unit 后曾指向错误盘根）。"""
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


def run_gate(gate_path: Path, root: Path, *args: str, timeout: int = 120, encoding: str | None = None):
    """以当前解释器在仓库根执行门禁脚本；encoding 非空时启用 utf-8 宽松解码。"""
    kwargs = {"capture_output": True, "text": True, "timeout": timeout, "cwd": str(root)}
    if encoding:
        kwargs.update(encoding=encoding, errors="replace")
    return subprocess.run([sys.executable, str(gate_path), *args], **kwargs)


def assert_cli_check_pass(script: Path, root: Path, needle: str = "CHECK PASS") -> None:
    """CLI `--check` 在真实仓树必须退出 0 且输出含指定通过标记。"""
    r = run_gate(script, root, "--check", encoding="utf-8")
    assert r.returncode == 0, (r.stdout or "")[-1200:]
    assert needle in r.stdout
