#!/usr/bin/env python3
"""W1409 单测：CI 探针增量缓存的键形态守卫。

病根（W1409 取证）：restore 与 save 曾共用**固定键** `svg-probe-v1-<probe_sha>`；
GitHub `actions/cache` 对已存在的键**永不覆盖** ⇒ save 静默失败 ⇒ 缓存冻结在首次那份快照
⇒ 每批页脚版本号变化使全站 page_sha 全变 ⇒ 探针近全量重采（实测 430s→569s→631s，
占 CI 16 分钟里的 10.5 分钟）。

判据（防回退）：
  · save 键必须含 `github.run_id`（本次 run 唯一，才能每轮落一份新缓存）
  · restore 必须带 `restore-keys` 前缀（取最近一份），且前缀与键前缀一致
  · 旧的固定键形态不得再出现（它已冻结且永不更新）
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CI = ROOT / ".github" / "workflows" / "ci.yml"


def _cache_steps():
    wf = yaml.safe_load(CI.read_text(encoding="utf-8"))
    found = {}
    for job in wf["jobs"].values():
        for step in job.get("steps", []):
            name = step.get("name", "")
            if "SVG probe incremental cache" in name:
                found["restore" if name.startswith("Restore") else "save"] = step
    return found


def test_probe_cache_key_is_per_run_unique():
    """save 与 restore 用同一「probe_sha + run_id」键：每轮落新缓存，restore 走前缀取最近。"""
    steps = _cache_steps()
    assert set(steps) == {"restore", "save"}, "缓存 restore/save 两步必须成对存在"
    save_key = steps["save"]["with"]["key"]
    assert "github.run_id" in save_key, "save 键须含 run_id（否则同键永不覆盖·W1409 病根）"
    assert save_key == steps["restore"]["with"]["key"], "restore/save 键必须同源"


def test_restore_has_prefix_fallback():
    """restore-keys 前缀必须以 '-' 结尾，且键本身以该前缀开头（否则取不到上一轮缓存）。"""
    restore = _cache_steps()["restore"]["with"]
    keys = str(restore.get("restore-keys", "")).strip()
    assert keys, "restore 必须声明 restore-keys（否则 run_id 唯一键永远 miss）"
    prefix = keys.splitlines()[0].strip()
    assert prefix.endswith("-"), "restore-keys 前缀应以 '-' 结尾：%r" % prefix
    assert restore["key"].startswith(prefix), "restore 键须以 restore-keys 前缀开头"


def test_legacy_fixed_key_is_gone():
    """旧的固定键（无 run_id）不得再出现——它会被 cache 服务视为已存在而拒绝覆盖。"""
    text = CI.read_text(encoding="utf-8")
    assert "svg-probe-v1-${{ hashFiles" not in text, "旧固定键残留：它永不更新（W1409 病根）"
