"""W1383：变异测试台接入收官链的行为锁。

锁三件事：① 声明序与调用序一致（regsurface < mutation < csp）；② mutation 步
走测试台 --prepare + --apply 两步且 --worktree 指向副本而非主树；③ 副本路径
已存在时 fail-closed（拒绝复用他方副本）。另锁测试台的 ran=0 防假绿守卫。
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import batch_closeout as bc  # noqa: E402


def test_declaration_order():
    order = bc.step_order()
    assert order.index("regsurface") < order.index("mutation") < order.index("csp")
    # 既有末两个改文件步的顺序锁仍成立（W1404：sync 只读步插在 cspcheck 之后）
    assert order[-4:-2] == ["csp", "cspcheck"]


def test_mutation_step_calls_prepare_then_apply(monkeypatch):
    calls = []

    def fake_run(args, cwd=None):
        calls.append(" ".join(str(a) for a in args))
        return 0, "OK"

    monkeypatch.setattr(bc, "run", fake_run)
    rc = bc._run_mutation()
    assert rc is True, calls
    prep = next(i for i, c in enumerate(calls) if "--prepare" in c)
    appl = next(i for i, c in enumerate(calls) if "--apply" in c)
    assert prep < appl, calls
    assert any("worktree" in c and "add" in c for c in calls), calls
    assert any("worktree" in c and "prune" in c for c in calls), calls  # finally 清理（prune 无条件执行）
    assert not any(" add " in c and "-A" in c for c in calls), "收官链不得出现全量 add"


def test_mutation_step_refuses_existing_worktree(monkeypatch, tmp_path):
    monkeypatch.setattr(bc, "os", bc.os)  # no-op：显式声明依赖面
    wt = os.path.abspath(os.path.join(bc.ROOT, os.pardir, "xiyouji-mut-check"))
    if os.path.exists(wt):
        pytest.skip("副本路径已存在（他方在途）·不删他方目录")
    os.makedirs(wt)
    try:
        assert bc._run_mutation() is False
    finally:
        os.rmdir(wt)


def test_prepare_has_no_completedprocess_unpack():
    """cmd_prepare 曾写 `rc, out = subprocess.run(...)`（CompletedProcess 不可解包）——
    单测 fake_run 掩盖了它，真跑才暴露（W1383 实证）。锁源码不得再出现该形态。"""
    src = open(os.path.join(ROOT, "scripts", "mutation_lab.py"), encoding="utf-8").read()
    assert "rc, out = subprocess.run(" not in src, "CompletedProcess 解包 bug 复发"


def test_lab_empty_run_is_failure():
    """ran=0 必须判失败——空跑不能冒充「全部通过」。"""
    src = open(os.path.join(ROOT, "scripts", "mutation_lab.py"), encoding="utf-8").read()
    assert "return 0 if results and not bad else 1" in src, "ran=0 守卫缺失"
    assert "--prepare" in src, "副本基线准备能力缺失"
