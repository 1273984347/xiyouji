#!/usr/bin/env python3
"""W1410 单测：可视化数据门禁的并发默认值与 CI 段级耗时开关。

背景（W1410 实测）：第 43 槽 `check_chart_values.js` 早有 worker 池（默认 5·上限 8），
耗时主体是每页「goto → 等 SVG → 等稳定 → 求值」的等待而非纯 CPU，故 5→8 仍有收益：
2/3/5/8 四档 = 116.9s / 87.0s / 58.9s / 46.7s（判定 0 FAIL·影子报数一致）。

判据（静态面·防回退）：
  · 默认 workers 必须是 8（改回 5 就退回 59s 档）
  · `--workers` 的上限钳制必须允许到 8（否则默认值会被调参路径卡掉）
  · CI 的 verify 调用必须带 `--profile`（否则段级耗时又只能靠本地复现）
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JS = ROOT / "scripts" / "check_chart_values.js"
CI = ROOT / ".github" / "workflows" / "ci.yml"


def test_default_workers_is_eight():
    text = JS.read_text(encoding="utf-8")
    assert "const cfg = { mode: 'gate', workers: 8" in text, \
        "默认 workers 不是 8（W1410 实测 5→8 省 21%，见本文件头）"


def test_workers_clamp_allows_eight():
    text = JS.read_text(encoding="utf-8")
    assert "Math.min(8, parseInt(argv[++i], 10)" in text, \
        "--workers 上限钳制不得低于 8，否则默认 8 会被参数路径卡回低位"


def test_ci_verify_runs_with_profile():
    text = CI.read_text(encoding="utf-8")
    assert "python scripts/verify_delivery.py --profile" in text, \
        "CI 的 verify 调用须带 --profile（段级耗时排行须进 CI 日志·E-325）"
