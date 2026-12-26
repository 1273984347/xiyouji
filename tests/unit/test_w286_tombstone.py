"""w286 自锁墓碑：运行必须拒绝（防 SD 编号错位重演）。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import w286_merge_yuanwen_shendu


def test_w286_refuses_to_run():
    assert w286_merge_yuanwen_shendu.main() == 2
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "w286_merge_yuanwen_shendu.py")],
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "自锁" in proc.stderr
