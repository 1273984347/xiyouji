#!/usr/bin/env python3
"""test_ci_sim_batch_binding.py — 「本批已推笔数」判据的批次号绑定守卫（W1366）。

背景：pre-push hook 用 `grep -oE 'W[0-9]{4}'` 提取批次号，只认大写；而仓内提交
标题的批次号主体是**小写** `w####`（`fix(w1365): …`）⇒ batch 恒为空 ⇒ 该判据
恒静默恒绿（声明≠落地·铁律 E1）。

覆盖三条：① 提取大小写不敏感且规范大写；② 匹配大小写不敏感；③ 批次号解析不出
时**判红**（fail closed）而非静默当 0。标题列表一律**注入**，不依赖 `git log -n 40`
窗口内容（窗口随提交滚动老化⇒依赖它的测试必然腐坏）。
"""
from __future__ import annotations

import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_spec = importlib.util.spec_from_file_location("ci_sim", os.path.join(ROOT, "scripts", "ci_sim.py"))
ci = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci)


@pytest.mark.parametrize("subject,expected", [
    ("fix(w1365): 收官链产物入库", "W1365"),
    ("fix(W1365): 收官链产物入库", "W1365"),
    ("feat(w1358+w1359): 三族声明位 + 区间复盘", "W1358"),
    ("chore: 无批次号的提交", ""),
    ("", ""),
])
def test_extract_batch_is_case_insensitive(subject, expected):
    """提取：大小写不敏感 + 规范大写；多 W 号取第一个；无 W 号返回空串。"""
    assert ci._extract_batch(subject) == expected


def test_count_batch_subjects_case_insensitive():
    """匹配：大小写不敏感（同一批两种大小写写法都应计入）。"""
    subjects = ["fix(w1363): a", "chore(w1363): b", "feat(w1364): c"]
    assert ci._count_batch_subjects(subjects, "W1363") == 2
    assert ci._count_batch_subjects(subjects, "w1363") == 2
    assert ci._count_batch_subjects(subjects, "") == 0


def test_batch_pushed_count_fails_closed_when_batch_unresolvable():
    """批次号解析不出 ⇒ 判红（fail closed）且明说不可用，不静默当 0 放行。"""
    rc, n, msg = ci._batch_pushed_count("", subjects=["chore: 无批次号的提交"])
    assert rc != 0, "批次号不可用时必须判红（否则判据静默恒绿·W1366）"
    assert n == 0
    assert "未统计" in msg


def test_batch_pushed_count_falls_back_to_head_subject():
    """batch 传空 ⇒ 用标题列表首行（HEAD 标题）兜底提取。"""
    rc, n, msg = ci._batch_pushed_count("", subjects=["fix(w1366): 批次号绑定修复", "chore(w1366): 台账回填"])
    assert rc == 0
    assert n == 2
    assert "W1366" in msg


def test_batch_pushed_count_counts_injected_subjects():
    """注入式计数：同批 ≥2 笔 ⇒ 调用处能触发「CI 轮数被放大」告警（阈值 n>=2）。"""
    rc, n, _msg = ci._batch_pushed_count(
        "W1363", subjects=["fix(w1363): a", "fix(w1363): b", "fix(w1364): c"])
    assert rc == 0
    assert n == 2


def test_hook_extraction_is_case_insensitive():
    """hook 提取命令必须大小写不敏感（-i）——否则 batch 恒空、判据恒绿。

    只认**可执行行**（跳过注释行）：注释里保留旧写法作对照说明是刻意为之，
    全文匹配会把说明文字误判为残留写法（断言只认可执行行的既有口径）。
    """
    with open(os.path.join(ROOT, ".githooks", "pre-push"), encoding="utf-8") as f:
        hook = f.read()
    code = "\n".join(ln.strip() for ln in hook.splitlines()
                     if ln.strip() and not ln.strip().startswith("#"))
    assert "grep -oiE" in code, "hook 提取命令未启用大小写不敏感（-i）"
    assert "grep -oE" not in code, "hook 仍用大小写敏感的提取写法"
