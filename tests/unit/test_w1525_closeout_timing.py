"""W1525 单元测试·收官链计时落盘（batch_closeout 计时面）

背景（W1523 欠账）：「各步计时入报告」此前只活在当日会话——实测 _w1523/_w1524_step_
artifacts.json 均为空壳、CHANGELOG 验证栏无数字 ⇒ 跨会话即失。本批给 closeout 各步
monotonic 计时并随步面同件落盘（step_seconds 键），本文件锁三件事：
  T1 dump 写入 step_seconds 且 resume 场景（第二次只跑部分步）旧计时保留；
  T2 step_seconds 空缺时（None/漏传）payload 仍成立且不回退兼容性；
  T3 _fmt_step_times 汇总行：resume 跳过的步略去、closestatus 恒收尾、空计时空串。

运行：py -3 -m pytest tests/unit/test_w1525_closeout_timing.py -v
"""
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402


def _dump_path(tmp_path):
    return tmp_path / "scripts" / "output" / "_w1525_step_artifacts.json"


def _dump(tmp_path, batch, arts, times):
    bc._dump_step_artifacts(batch, arts, times)
    return json.loads(_dump_path(tmp_path).read_text(encoding="utf-8"))


def test_t1_dump_writes_and_merges_step_seconds(tmp_path, monkeypatch):
    monkeypatch.setattr(bc, "ROOT", str(tmp_path))
    data = _dump(tmp_path, "W1525", {"archive": ["a.txt"]}, {"archive": 0.3, "gate": 120.4})
    assert data["step_seconds"] == {"archive": 0.3, "gate": 120.4}
    # resume 场景：链断后 --resume-from gate 只有 gate 一步 ⇒ 旧步计时/步面都保留（同 W1521 合并语义）
    data2 = _dump(tmp_path, "W1525", {"gate": []}, {"gate": 118.0})
    assert data2["step_seconds"] == {"archive": 0.3, "gate": 118.0}
    assert data2["steps"]["archive"] == ["a.txt"]


def test_t2_dump_without_times_keeps_payload_valid(tmp_path, monkeypatch):
    monkeypatch.setattr(bc, "ROOT", str(tmp_path))
    data = _dump(tmp_path, "W1525", {"add": ["b.txt"]}, None)
    assert data["steps"] == {"add": ["b.txt"]}
    assert data["step_seconds"] == {}, "缺计时面 ⇒ 空 dict（键恒在·消费方免判键）"


def test_t3_fmt_step_times_skips_and_appends_closestatus():
    times = {"archive": 0.3, "gate": 120.4, "closestatus": 0.5}
    s = bc._fmt_step_times(times, ["cascade", "archive", "gate"])
    assert "archive 0.3s" in s and "gate 120.4s" in s and "closestatus 0.5s" in s
    assert "cascade" not in s, "resume 跳过的步（无计时）自动略去"
    assert bc._fmt_step_times({}, ["gate"]) == "", "空计时 ⇒ 空串"
