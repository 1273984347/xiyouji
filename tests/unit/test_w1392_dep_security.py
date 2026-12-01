"""W1392 依赖安全债回归锁：锁文件补丁下限 + mutation 空基线。

两把锁对应本批两件事：
  ① 三处 lockfile 的受影响包必须 ≥ 已修复版本——审计是一次性动作，此锁让「有人回退或
     重新锁定到旧版」当场变红（不必等 dependabot 再报一轮）；
  ② `mutation_lab --prepare` 必须允许**空基线**——本批暴露：不改判据脚本时副本与 HEAD
     无差 ⇒ 原 `git commit` 报 nothing to commit ⇒ 收官链在 mutation 步中止。
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

# 受影响区间（W1392 修复前用三树旧锁跑 `npm audit` 实测导出·含 GHSA 对应 range 原文）。
# 判据口径 = 「锁文件里不得存在落在受影响区间内的版本」——**不是**「旧版本一律不合规」：
# 老 major（minimatch 3.x/5.x、glob 7.x）本就不在受影响面内，一刀切会误红。
AFFECTED_RANGES = {
    "cross-spawn": [">=7.0.0 <7.1.0"],              # Windows 批处理命令注入
    "minimatch": [">=7.4.0 <=11.0.7"],              # ReDoS / escape / 全局缓存内存耗尽（三区间并集）
    "glob": [">=13.0.5 <=14.0.5"],                  # ignore 模式缺 braceExpandMax 上限
    "ws": [">=8.0.0 <8.23.0"],                      # pong 无界内存耗尽
    # W1394：tar 的唯一补丁版本是 8.0.0（跨 major）；7.5.2x 全区间受影响
    "tar": [">=7.5.22 <8.0.0"],
}
LOCKS = [
    "scripts/package-lock.json",
    "xiyouji-desktop/package-lock.json",
    "xiyouji-agent-web/package-lock.json",
    "scripts/lighthouse/package-lock.json",
]


def _ver_tuple(v):
    return tuple(int(x) for x in v.split(".")[:3])


def _in_range(version, spec):
    """最小 semver 区间判定：支持 `>=a <b` / `>=a <=b` 两段式（本批够用，不引依赖）。"""
    import re

    ops = re.findall(r"(>=|>|<=|<)\s*(\d+\.\d+\.\d+)", spec)
    assert len(ops) == 2, "区间写法须为两段式：%r" % spec
    v = _ver_tuple(version)
    (lo_op, lo_v), (hi_op, hi_v) = ops
    lo, hi = _ver_tuple(lo_v), _ver_tuple(hi_v)
    ok_lo = v >= lo if lo_op == ">=" else v > lo
    ok_hi = v <= hi if hi_op == "<=" else v < hi
    return ok_lo and ok_hi


def test_no_lockfile_version_in_affected_range():
    """判据锁：三处锁文件中不得有版本落在受影响区间内（回退/重锁旧版即红）。"""
    hits = []
    for rel in LOCKS:
        lock = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for key, meta in (lock.get("packages") or {}).items():
            name = key.rsplit("node_modules/", 1)[-1]
            if name not in AFFECTED_RANGES or not isinstance(meta, dict) or "version" not in meta:
                continue
            v = meta["version"]
            for spec in AFFECTED_RANGES[name]:
                if _in_range(v, spec):
                    hits.append("%s@%s（%s ∈ %s）" % (name, v, rel, spec))
    assert not hits, "锁文件含受影响版本：" + "；".join(hits)


def test_range_check_self_proves():
    """判据自证：区间判定必须能抓（否则「0 命中」可能是判据自己瞎了）。"""
    assert _in_range("7.0.6", ">=7.0.0 <7.1.0") is True
    assert _in_range("7.1.2", ">=7.0.0 <7.1.0") is False
    assert _in_range("11.0.7", ">=7.4.0 <=11.0.7") is True
    assert _in_range("11.0.10", ">=7.4.0 <=11.0.7") is False
    assert _in_range("3.1.5", ">=7.4.0 <=11.0.7") is False   # 老 major 不在受影响面
    assert _in_range("8.22.0", ">=8.0.0 <8.23.0") is True
    assert _in_range("8.23.1", ">=8.0.0 <8.23.0") is False
    assert _in_range("7.5.24", ">=7.5.22 <8.0.0") is True    # 7.5.2x 全区间受影响（唯一补丁=8.0.0）
    assert _in_range("8.0.4", ">=7.5.22 <8.0.0") is False


def test_prepare_allows_empty_baseline(tmp_path):
    """行为锁：副本与 HEAD 无差时，--prepare 仍须成功（基线提交可为空）。"""
    import mutation_lab as ml

    wt = tmp_path / "mut"
    (wt / "scripts").mkdir(parents=True)
    # 桩：refresh 什么也不做（模拟「本批不改判据脚本 ⇒ 副本干净」）
    (wt / "scripts" / "gen_folder_docs.py").write_text(
        "import sys\nsys.exit(0)\n", encoding="utf-8")
    for cmd in (["git", "init", "-q"],):
        subprocess.run(cmd, cwd=wt, check=True)
    subprocess.run(["git", "-C", str(wt), "config", "user.name", "t"], check=True)
    subprocess.run(["git", "-C", str(wt), "config", "user.email", "t@example.com"], check=True)
    (wt / "README.md").write_text("x\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wt), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(wt), "commit", "-qm", "init"], check=True)

    assert ml.cmd_prepare(str(wt)) == 0, "空基线未被允许（nothing to commit 回归）"
    n = subprocess.run(["git", "-C", str(wt), "rev-list", "--count", "HEAD"],
                       capture_output=True, text=True).stdout.strip()
    assert n == "2", "基线提交未产生（应比初始提交多一笔，即使内容为空）"
