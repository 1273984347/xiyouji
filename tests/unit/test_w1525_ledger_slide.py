"""W1525 单元测试·认领插行前自动腾窗（ledger_backfill.slide_window_before_claim）

覆盖三形态（与脚本自测组 4 同源·pytest 侧回归锁）：
  S1 满窗（60 行 + 认领 1 > 60）⇒ 先迁最老行再认领，认领后正本恰回窗口；
  S2 窗口内（59 行）⇒ 零迁移、不建归档；
  S3 满窗 dry-run 认领 ⇒ 零写盘（腾窗是写盘副作用 ⇒ 必须在 dry 闸之后）。

运行：py -3 -m pytest tests/unit/test_w1525_ledger_slide.py -v
"""
import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import ledger_backfill as lb  # noqa: E402

_CLOSED = "| W%d | 行%d | h | v | **已收官**（h） | s | t |"


def _make_ledger(tmp_path, name, n_rows):
    """建临时台账：W900 起 n_rows 行已收官数据行（结构同 archive_ledger_rows 自测样本）。"""
    led = tmp_path / name
    rows = [_CLOSED % (900 + i, 900 + i) for i in range(n_rows)]
    led.write_text("# 台账样本\n\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="")
    return led


def _data_rows(led):
    return [ln for ln in led.read_text(encoding="utf-8").splitlines()
            if ln.startswith("| W")]


def test_s1_full_window_slides_then_claims(tmp_path):
    win = lb.LEDGER_WINDOW  # W1544：窗随 gate_common（原硬编码 60）
    led = _make_ledger(tmp_path, "l.md", win)
    assert lb.slide_window_before_claim(str(led)) == 0
    arc = tmp_path / "l-ARCHIVE.md"
    assert len(_data_rows(led)) == win - 1, "腾窗后正本应留 窗口-1 行"
    assert arc.exists() and "| W900 " in arc.read_text(encoding="utf-8"), "最老行 W900 应入归档"
    assert "| W900 " not in "\n".join(_data_rows(led))
    _new_w = 900 + win + 10  # 避开样本行号段（原 W960 会与样本撞号）
    ns = argparse.Namespace(w=_new_w, desc="腾窗后认领", session="自测",
                            touches="x.py", dry_run=False)
    assert lb.cmd_append_claim(ns, str(led)) == 0
    rows = _data_rows(led)
    assert len(rows) == win, "认领后正本应恰回窗口行数"
    assert any(r.startswith("| W%d " % _new_w) for r in rows), "新认领行应在表尾"


def test_s2_within_window_no_slide(tmp_path):
    win = lb.LEDGER_WINDOW
    led = _make_ledger(tmp_path, "l.md", win - 1)
    assert lb.slide_window_before_claim(str(led)) == 0
    assert not (tmp_path / "l-ARCHIVE.md").exists(), "窗口内不得建归档"
    assert len(_data_rows(led)) == win - 1


def test_s3_dry_run_claim_never_slides(tmp_path):
    led = _make_ledger(tmp_path, "l.md", lb.LEDGER_WINDOW)
    before = led.read_text(encoding="utf-8")
    ns = argparse.Namespace(w=900 + lb.LEDGER_WINDOW + 10, desc="干跑批", session="自测",
                            touches="x.py", dry_run=True)
    assert lb.cmd_append_claim(ns, str(led)) == 0
    assert led.read_text(encoding="utf-8") == before, "dry-run 满窗认领零写盘（含腾窗）"
    assert not (tmp_path / "l-ARCHIVE.md").exists()
