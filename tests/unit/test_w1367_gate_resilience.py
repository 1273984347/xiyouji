#!/usr/bin/env python3
"""test_w1367_gate_resilience.py — 第 43 门禁抗抖动与诊断明细 + release 批次号截断的守卫单测（W1367）。

背景三条：
  ① 第 43 门禁 fail-closed——单页探针硬超时（CI 上偶发慢页）会被放大成整槽红
     （历史实证：偶发 6 页 probe_error 判红，重跑即绿；本地同提交态 0 FAIL）；
  ② verify 的标准 tail 只回显 stdout 末 1 行 ⇒ 失败页面名不进 CI 日志，
     每次 flaky 只能靠重跑定位；
  ③ release.yml 的批次号提取用 `W[0-9]{3}` ⇒ 把 W1366 截成 W136 ⇒ 发布说明批次号写错。

覆盖：脚本内建自检仍绿（含瞬态判定用例）· 第 43 槽 fail_tail 已是 stdout6 ·
stdoutN 回显确实带出多行明细 · stdout4 旧口径不变 · release 提取正则兼容 3/4 位且从
真实 CHANGELOG 首段抽到完整 4 位批次号 · 脚本的整页重试路径与瞬态判定函数在位。
"""
from __future__ import annotations

import importlib.util
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_spec = importlib.util.spec_from_file_location(
    "verify_delivery", os.path.join(ROOT, "scripts", "verify_delivery.py"))
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)


def _code_lines(path):
    """只取可执行行（跳过注释行）——全文匹配会把说明文字误判为残留写法。"""
    with open(path, encoding="utf-8") as f:
        return "\n".join(line.strip() for line in f.read().splitlines()
                         if line.strip() and not line.strip().startswith("#"))


def _slot43():
    gates = [g for g in v._STRICT_GATES if getattr(g, "section", "") == "可视化数据"]
    assert len(gates) == 1, "第 43 槽定义数异常：%d" % len(gates)
    return gates[0]


def test_self_test_green_with_transient_case():
    """脚本内建自检必须全绿，且含新增的瞬态判定用例（重试逻辑的回归防线）。"""
    p = subprocess.run(["node", os.path.join(ROOT, "scripts", "check_chart_values.js"), "--self-test"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout or ""
    assert p.returncode == 0, out[-900:] + (p.stderr or "")[-400:]
    assert "T13 瞬态判定" in out, "瞬态判定用例缺失（重试逻辑未纳入自检）"
    m = re.search(r"---- chart-values self-test：(\d+)/(\d+) 通过 ----", out)
    assert m, out[-300:]
    assert m.group(1) == m.group(2), "self-test 未全绿：%s" % m.group(0)


def test_slot43_fail_tail_is_stdout6():
    """第 43 槽失败回显必须是 stdout6（带出 probe_error 页 / FAIL 明细行）。"""
    assert _slot43().fail_tail == "stdout6"


def test_strict_fail_detail_carries_detail_lines():
    """stdoutN 回显要带出多行（此前只取末 1 行 ⇒ 失败页面名丢失）。"""
    gate = _slot43()
    out = [
        "扫描 3 页",
        "FAIL site/data/a.html :: V1 fail:probe-error",
        "probe_error 页：site/data/a.html(重试后仍失败), site/data/b.html(重试后仍失败)",
        "---- 第 43 门禁 可视化数据断言：12 FAIL ----",
    ]
    detail = v._strict_fail_detail(gate, out, [])
    assert "probe_error 页" in detail
    assert "site/data/a.html" in detail
    assert "可视化数据断言" in detail


def test_strict_fail_detail_keeps_stdout4_backward_compat():
    """既有 stdout4 段口径不变（向后兼容·不波及其它严格段）。"""
    gates = [g for g in v._STRICT_GATES if getattr(g, "fail_tail", "") == "stdout4"]
    assert gates, "stdout4 先例段缺失（既有口径被改坏）"
    out = ["l1", "l2", "l3", "l4", "l5"]
    assert v._strict_fail_detail(gates[0], out, []) == " / ".join(out[-4:])


def test_release_batch_regex_handles_four_digits():
    """release 提取命令兼容 3/4 位批次号，且从真实 CHANGELOG 首段抽到完整 4 位号。"""
    code = _code_lines(os.path.join(ROOT, ".github", "workflows", "release.yml"))
    assert "W[0-9]{3,4}" in code, "release 提取命令未兼容 4 位批次号"
    assert "grep -oE 'W[0-9]{3}'" not in code, "release 仍用三位截断写法"
    with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
        first = f.readline()
    seg = re.match(r"^### (v[\d.]+（[^）]*）：)?W\d{3,4}", first)
    assert seg, "CHANGELOG 首段形态异常：%s" % first[:80]
    got = re.search(r"W\d{3,4}", seg.group(0)).group(0)
    want = re.search(r"W\d{3,4}", first).group(0)
    assert got == want and len(got) == 5, "首段批次号抽取不一致：%s vs %s" % (got, want)


def test_probe_retry_path_present():
    """整页重试路径与瞬态判定函数必须在位（可执行行口径）。"""
    path = os.path.join(ROOT, "scripts", "check_chart_values.js")
    with open(path, encoding="utf-8") as f:
        js = f.read()
    code = "\n".join(line.strip() for line in js.splitlines()
                     if line.strip() and not line.strip().startswith("//"))
    assert "function isTransientProbeError" in code, "瞬态判定函数缺失"
    assert "isTransientProbeError(p.probeError)" in code, "worker 路径未按瞬态判定触发重试"
    assert "probeRetried" in code, "重试标记未透传（汇总行无法标注「重试后仍失败」）"
    assert "pageTimeoutMs: 40000" in code, "单页超时阈值未上调（CI 瞬时慢页余量不足）"
