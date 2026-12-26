"""w286 自锁墓碑：运行必须拒绝（防 SD 编号错位重演）。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_w286_refuses_to_run():
    proc = subprocess.run(
        [sys.executable, "scripts/w286_merge_yuanwen_shendu.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "自锁" in proc.stderr
