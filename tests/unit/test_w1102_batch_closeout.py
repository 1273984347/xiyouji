import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))

import batch_closeout as bc  # noqa: E402


def test_step_order_puts_csp_last():
    """CSP 重算与 --check 必须是最后两个**改文件**步（W1215：只读 gate 步挂其尾）。"""
    order = bc.step_order()
    assert order[0] == 'cascade', order  # W1215：级联落段链首（含滚动补滚）
    assert order[1] == 'archive', order
    # W1404：sync（链后补位）插在 cspcheck 与 gate 之间 ⇒ 「改文件步」末端是 cspcheck，
    #   只读步为 sync + gate；csp 仍是最后两个**重算**步之一。
    assert order[-4:-2] == ['csp', 'cspcheck'], order
    assert order[-2:] == ['sync', 'gate'], order
    assert order.index('csp') > order.index('stats')
    assert order.index('csp') > order.index('index')
    assert order.index('csp') > order.index('refresh')


def test_selfref_step_is_after_precheck_and_before_csp():
    """自引用前置体检排在台账预检之后、CSP 之前。"""
    order = bc.step_order()
    assert order.index('selfref') == order.index('precheck') + 1
    assert order.index('selfref') < order.index('csp')


def test_ledger_duplicate_rows_detected():
    text = '| W1100 | a |\n| W1101 | b |\n| W1101 | c |\n'
    assert bc.ledger_duplicate_rows(text) == ['W1101']


def test_ledger_precheck_blocks_over_window(tmp_path):
    led = tmp_path / 'ledger.md'
    rows = ''.join('| W%04d | x |\n' % i for i in range(1, 62))
    led.write_text(rows, encoding='utf-8')
    ok, msgs = bc.precheck_ledger(str(led), window=60)
    assert ok is False
    assert any('腾窗' in m for m in msgs)


def test_ledger_precheck_blocks_duplicate(tmp_path):
    led = tmp_path / 'ledger.md'
    led.write_text('| W1100 | a |\n| W1100 | b |\n', encoding='utf-8')
    ok, msgs = bc.precheck_ledger(str(led))
    assert ok is False
    assert any('同号多行' in m for m in msgs)


def test_refresh_until_stable_converges(monkeypatch):
    """refresh 迭代：快照不再变化即判定收敛。"""
    seq = [['a'], ['a'], ['b'], ['b']]
    calls = {'n': 0}

    def fake_run(args, cwd=None):
        if args[1].endswith('gen_folder_docs.py'):
            calls['n'] += 1
            return 0, 'ok'
        return 0, ''

    def fake_snapshot():
        idx = min(calls['n'], len(seq)) - 1
        return seq[idx]

    monkeypatch.setattr(bc, 'run', fake_run)
    # W1455：main 尾部现在还有 closestatus（翻转台账/TODOS/HANDOVER）与 dump（写盘 + 刷新），
    # 单测必须一并隔离，否则会真改仓库并因 verify 红而 rc=1。
    monkeypatch.setattr(bc, '_step_closestatus', lambda a, b: True)
    monkeypatch.setattr(bc, '_dump_step_artifacts', lambda batch, arts: None)
    monkeypatch.setattr(bc, 'snapshot_index', fake_snapshot)
    good, logs = bc.refresh_until_stable(max_rounds=4)
    assert good is True
    assert any('收敛' in line for line in logs)


def test_selfref_precheck_skips_when_judgement_missing(monkeypatch):
    """判据缺失必须**中止**（fail-closed）而非静默跳过。

    W1112 收官笔·独立盲审 M3：原实现「缺失 => 跳过 => 收官链照样绿」⇒ 判据被删/改名时
    该步静默失效且全链无红灯。⇒ 缺失即 return False。

    **函数名沿用旧名**：guardrails 的 api_diff 判据把 tests/ 下的 test 函数也当「公开 API」
    ⇒ 改名即被判「破坏性删除」而阻断提交（仓内实测）。名实不符之处以本 docstring 说明；
    待下一批把 tests/ 排除出「公开 API」范围后再改名为 ..._blocks_when_judgement_missing。
    """
    monkeypatch.setattr(bc.os.path, 'isfile', lambda p: False)
    ok, msgs = bc.selfref_precheck()
    assert ok is False, '判据缺失未中止（静默失效）'
    assert any('fail-closed' in m or '中止' in m for m in msgs)


def test_collect_paths_uses_spec_rows_and_extras(tmp_path):
    """防代提：待 add 集合 = spec.file_index_rows 第 1 列 + 显式 --paths。"""
    spec = tmp_path / 'spec.json'
    spec.write_text(json.dumps({'file_index_rows': [
        '| a.py | W1 | x |', '| b.py | W1 | x |']}), encoding='utf-8')
    assert bc.collect_paths(str(spec), ['c.py']) == ['a.py', 'b.py', 'c.py']


def _code_string_text(src):
    """返回源码中**非 docstring** 的字符串字面量文本（AST 口径）。

    W1298：判「禁全量暂存」时必须排除**说明性文本**（docstring 里常引用反例
    如「禁 git add -A」）⇒ 否则判据会误伤自己的说明 ⇒ 口径收为「只看真实代码里的字符串」。
    """
    import ast
    tree = ast.parse(src)
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = getattr(node, 'body', None)
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                docs.add(id(body[0].value))
    return "\n".join(n.value for n in ast.walk(tree)
                     if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs)


def test_source_has_no_git_add_all():
    """防代提承诺的行为锁：脚本内不得出现**全量暂存**（git add -A / git add --all）。

    W1298 订正（原口径过宽·两处误伤面）：
      ① 旧版用**裸字面量**代理「无全量暂存」⇒ 把与 git 无关的同名参数
         （_w1266_render_legend.py --all·W1297 刷新步引入）也判红；
      ② 改形态锚定后仍误伤 **docstring 里的反例引用**（collect_paths 的说明文字
         「禁 git add -A」）⇒ 口径再收一层：**AST 排除 docstring**，只看真实代码里的字符串。

    判据强度未降：真实代码里出现 git add --all / git add -A（命令文本形态或参数数组形态）
    仍一律判红 ⇒ 防代提承诺守住。
    """
    src = open(bc.__file__, encoding='utf-8').read()
    assert "'-A'" not in src
    assert '"-A"' not in src
    code = _code_string_text(src)
    # 形态 1：命令文本形态（run("git add --all")）
    assert not re.search(r'git\s+add\b[^\n]*?(-A|--all)\b', code), '源码出现全量暂存命令'
    # 形态 2：参数数组形态（["git", "add", "--all"]）
    assert not re.search(r'["\']add["\']\s*,\s*["\'](-A|--all)["\']', code), '源码出现全量暂存参数数组'


def test_no_git_add_all_guard_has_negative_sample():
    """判据自证：构造含全量暂存的假源码 ⇒ 判据必须命中（防「永不判红」的假绿）。"""
    fake_arr = 'cmd = ["git", "add", "--all"]\n'
    assert re.search(r'["\']add["\']\s*,\s*["\'](-A|--all)["\']', fake_arr)
    fake_txt = 'run("git add --all")\n'
    assert re.search(r'git\s+add\b[^\n]*?(-A|--all)\b', fake_txt)


def test_main_executes_steps_in_declared_order(monkeypatch):
    """行为锁：main() 实际调用序列必须与 STEPS 声明顺序一致。

    W1112 收官笔·独立盲审 M1：STEPS 常量与 main() 实现是**双写** ⇒ 只断言 STEPS 顺序时，
    改 main() 顺序而不动 STEPS 仍全绿。⇒ 此例锁**实际调用序列**：
    add -> refresh -> stats -> index(搜索/文档) -> csp -> cspcheck。

    **W1117 订正**（跨批改动·留痕见 CHANGELOG W1117 段与 T68 §2.2 B-06）：
    原断言把 index 排在 stats **之前**；W1117 实测该序致**内嵌索引陈旧**——
    版本面推进（versions）会改 README/STRUCTURE/项目说明等 docs 条目 ⇒ 索引若早于 versions 生成，
    内嵌索引不含推进后的内容 ⇒ 第 46 槽「搜索索引新鲜度」判红（本批实测：字段漂移 + 内嵌索引陈旧）。
    ⇒ index 步改到 versions 之后（versions 仍紧邻 stats 之后 ⇒ 并行会话 W1116 的四条顺序断言全成立）。
    """
    calls = []

    def fake_run(args, cwd=None):
        calls.append(' '.join(str(a) for a in args))
        return 0, 'CSP ok'

    monkeypatch.setattr(bc, 'run', fake_run)
    monkeypatch.setattr(bc, 'snapshot_index', lambda: ['x'])
    monkeypatch.setattr(bc, 'precheck_ledger', lambda *a, **k: (True, []))
    monkeypatch.setattr(bc, 'selfref_precheck', lambda: (True, ['通过']))
    # W1298：刷新步（L-01 治本·W1297 引入）会真调 node+playwright 采集器 ⇒ 单测环境
    #   （CI 单测 job 未装 playwright ⇒ 报 "Cannot find module 'playwright'"）必然 rc=1。
    #   单测验的是**步骤顺序**不验采集 ⇒ 此处 mock 掉刷新步（生产链仍 fail-closed）。
    monkeypatch.setattr(bc, '_run_refresh_artifacts', lambda **k: True)
    monkeypatch.setitem(bc.STEP_RUNNERS, 'sync', lambda a, b: True)  # W1453：sync 会真跑刷新/断言，单测须隔离

    rc = bc.main(['--batch', 'W9999', '--paths', 'README.md'])
    assert rc == 0

    def first(pred):
        return next(i for i, c in enumerate(calls) if pred(c))

    i_arch = first(lambda c: 'archive_segments.py' in c)
    i_add = first(lambda c: c.startswith('git add'))
    i_ref = first(lambda c: 'gen_folder_docs.py' in c)
    i_doc = first(lambda c: 'docs_index.py' in c)
    i_idx = first(lambda c: '_gen_search_index.py' in c)
    i_stat = first(lambda c: 'stats.py' in c)
    i_csp = first(lambda c: 'generate_csp.py' in c and '--check' not in c)
    i_chk = first(lambda c: 'generate_csp.py' in c and '--check' in c)
    # W1119：腾窗步须在 precheck 之前（precheck fail-closed 中止 ⇒ 腾窗排其后即死路径）
    #           且须在 add 之前（腾窗会改 CHANGELOG/file-index ⇒ 先 add 会把迁前态带进提交）
    # W1216：index 步内序对调（docs_index 在前）——搜索索引内嵌 docs/INDEX.md 派生字段，
    #         原序遇新增文档批必留陈旧内嵌 ⇒ 第 46 槽 C2/C3 轮流补红（E-230 同族）
    assert i_arch < i_add < i_ref < i_stat < i_doc < i_idx < i_csp < i_chk, calls
    # W1215：cascade 步声明为链首（本调用无 --spec ⇒ cascade 跳过不经 run() 可见·故只断言声明序）
    assert bc.step_order()[0] == 'cascade', bc.step_order()
    assert bc.step_order()[1] == 'archive', bc.step_order()
    assert bc.step_order().index('archive') < bc.step_order().index('precheck'), bc.step_order()
    # index 步须在 versions 步之后（见 docstring·W1117）⇒ versions 不经 run() 可见，故断言声明位置
    order = bc.step_order()
    assert order.index('index') > order.index('versions')
    assert order.index('versions') == order.index('stats') + 1
    assert order[-4:-2] == ['csp', 'cspcheck']
    assert order[-2:] == ['sync', 'gate']


def test_pycompile_step_runs_after_add(monkeypatch):
    """W1128 行为锁：pycompile 步**实际被调用**且排在 add 之后。

    为什么要行为锁：STEPS 常量与 main() 实现是**双写** ⇒ 只断言声明顺序时，
    改 main() 而不动 STEPS 仍全绿（既有 test_main_executes_steps_in_declared_order
    同源教训）。⇒ 此例既断言调用发生，也断言它在 add 之后。

    排位理由：pycompile 要看**索引态**（add 之后本批改动才在索引里），故必须
    排在 add 之后；而 refresh/stats 等生成步在 add 之后跑，若 pycompile 排在它们
    之后则坏文件已进索引 ⇒ 故取「紧随 add」的位置。
    """
    calls = []

    def fake_run(args, cwd=None):
        calls.append(' '.join(str(a) for a in args))
        return 0, 'ok'

    monkeypatch.setattr(bc, 'run', fake_run)
    monkeypatch.setattr(bc, 'snapshot_index', lambda: ['x'])
    monkeypatch.setitem(bc.STEP_RUNNERS, 'sync', lambda a, b: True)  # W1453：单测隔离
    monkeypatch.setattr(bc, 'precheck_ledger', lambda *a, **k: (True, []))
    monkeypatch.setattr(bc, 'selfref_precheck', lambda: (True, ['通过']))
    monkeypatch.setattr(bc, '_run_pycompile', lambda: calls.append('pycompile') or True)
    # W1298：同 test_main_executes_steps_in_declared_order ⇒ mock 掉刷新步（采集器·单测环境无 playwright）
    monkeypatch.setattr(bc, '_run_refresh_artifacts', lambda **k: True)

    rc = bc.main(['--batch', 'W9999', '--paths', 'README.md'])
    assert rc == 0
    assert 'pycompile' in calls, calls

    def first(pred):
        return next(i for i, c in enumerate(calls) if pred(c))

    i_add = first(lambda c: c.startswith('git add'))
    i_pyc = first(lambda c: c == 'pycompile')
    assert i_add < i_pyc, calls
    # 声明顺序同步断言（防 STEPS 与实现漂移）
    order = bc.step_order()
    assert order.index('pycompile') == order.index('add') + 1, order


def test_dry_run_never_writes(monkeypatch):
    """W1215 审查修复锁：--dry-run 不得向写盘步传 --apply（cascade/archive/rebuild 一律 dry）。

    病根（审查实证）：链首 cascade --apply 位于 dry-run 早退之前 ⇒ 预检会实写本批段落，
    却打印「未落盘」。
    """
    calls = []

    def fake_run(args, cwd=None):
        calls.append(' '.join(str(a) for a in args))
        return 0, 'dry ok'

    monkeypatch.setattr(bc, 'run', fake_run)
    monkeypatch.setattr(bc, 'snapshot_index', lambda: ['x'])
    monkeypatch.setattr(bc, 'precheck_ledger', lambda *a, **k: (True, []))
    monkeypatch.setattr(bc, 'selfref_precheck', lambda: (True, ['通过']))

    rc = bc.main(['--batch', 'W9999', '--paths', 'README.md', '--dry-run'])
    assert rc == 0
    assert calls, calls
    offenders = [c for c in calls if '--apply' in c]
    assert not offenders, offenders
    assert any('--dry-run' in c for c in calls), calls


def test_apply_backfill_uses_injectable_runner(monkeypatch):
    """W1318 回归：台账回填子进程必须走 bc.run（可注入面），禁直连 subprocess。

    病根（W1315 连带发现·W1317 实证）：`_apply_backfill` 原用 `_sp.run` 直连
    ⇒ `test_main_executes_steps_in_declared_order` 只 mock `bc.run` 时，`bc.main()`
    会**真实执行 ledger_backfill.py 并回填本仓台账**（每跑一次 pytest 就多一笔
    工作树改动；W1317 收官时因此额外产生两笔提交）。

    变异自证：把实现退回 `_sp.run`，本用例必红（subprocess.run 已被替换为抛错桩）。
    """
    import subprocess as _subprocess

    calls = []

    def fake_run(args, cwd=None):
        calls.append([str(a) for a in args])
        return 0, ''

    def boom(*args, **kwargs):
        raise AssertionError('直连 subprocess 被禁：回填必须走 bc.run（可注入面）')

    monkeypatch.setattr(bc, 'run', fake_run)
    monkeypatch.setattr(_subprocess, 'run', boom)

    bc._apply_backfill('D:/nonexistent-root', [(1317, 'abc1234', True)], dry=False)

    assert calls, '回填未调用 bc.run'
    assert any('ledger_backfill.py' in part for part in calls[0]), calls[0]
