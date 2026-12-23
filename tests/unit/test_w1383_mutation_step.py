"""W1383：变异测试台接入收官链的行为锁（W1530 契约更新）。

锁三件事：① 声明序与调用序一致（regsurface < mutation < csp）；② 链内只有一条
`mutation_lab --apply`（W1530：副本生命周期内聚测试台，链不再复刻 worktree 细节），
且 rc≠0 即判该步失败（fail-closed）；③ 链内永不出现全量 `git add -A`。
另锁测试台的 ran=0 / 漏跑防假绿守卫与「拒绝复用已存在副本」。
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import batch_closeout as bc  # noqa: E402


def test_declaration_order():
    order = bc.step_order()
    assert order.index("regsurface") < order.index("mutation") < order.index("csp")
    # 既有末两个改文件步的顺序锁仍成立（W1404：sync 只读步插在 cspcheck 之后）
    assert order[-4:-2] == ["csp", "cspcheck"]


def test_mutation_step_delegates_copies_to_lab(monkeypatch):
    """W1530：链→测试台只有一次 --apply（自带 --profile 定界），链内不再管 worktree。"""
    calls = []

    def fake_run(args, cwd=None):
        calls.append(" ".join(str(a) for a in args))
        return 0, "OK"

    monkeypatch.setattr(bc, "run", fake_run)
    rc = bc._run_mutation()
    assert rc is True, calls
    appl = [c for c in calls if "--apply" in c]
    assert len(appl) == 1, calls
    assert "--profile" in appl[0], "定界计时须随链输出入档（W1530）"
    assert not any("worktree" in c for c in calls), "副本生命周期已内聚测试台·链内不得复刻"
    assert not any(" add " in c and "-A" in c for c in calls), "收官链不得出现全量 add"


def test_mutation_step_fail_closed(monkeypatch):
    """lab 缺失 / apply 非 0 都必须让该步返回 False（中止整链）。"""
    monkeypatch.setattr(bc, "run", lambda args, cwd=None: (1, "bad"))
    assert bc._run_mutation() is False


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


def test_lab_refuses_reusing_existing_copy(tmp_path):
    """W1530：一次性副本路径已存在即拒绝（防污染语义随副本生命周期一起迁进测试台）。"""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import mutation_lab as ml

    existing = tmp_path / "xiyouji-mut-s0"
    existing.mkdir()
    err = ml._create_copy(str(existing))
    assert err and "拒绝复用" in err, err


def test_lab_report_guards_missing_specs():
    """W1530 防分片假绿：实跑数 != 应跑数 ⇒ rc=1（漏跑明细打印）。"""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import mutation_lab as ml

    results = [{"id": "MUT-001", "status": "ok"}]
    assert ml._report(results, {}, False, 3) == 1
    assert ml._report(results, {}, False, 1) == 0
    assert ml._report([], {}, False, 0) == 1  # ran=0 仍判失败（W1383 语义不变）
