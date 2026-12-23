"""W1530（T7 杠杆 ①③）并行编排与一次性副本的回归锁。

并行改造最怕两类静默退化：**报告串行/并行不一致**（人读的顺序变了 yet 没人报警）与
**并发把互斥前提踩空**（段写盘 / 同副本串扰）。这里锁的是编排语义本身——
真仓 A-B 逐行等价对拍另见 CHANGELOG W1530 验证栏（tmpe/w1530_verify_{seq2,par}.log 形态）。
"""
import inspect
import json
import os
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import mutation_lab as ml  # noqa: E402
import verify_delivery as vd  # noqa: E402


class FakeCtx:
    """最小 ctx 替身：只承载编排真正消费的接口（rep/jobs/browser_jobs/section）。"""

    def __init__(self, jobs=4, browser_jobs=2):
        self.rep = vd._Reporter()
        self.jobs = jobs
        self.browser_jobs = browser_jobs
        self.sections_ran = []

    def section(self, name):
        self.sections_ran.append(name)


def _task(name, fn, browser=False):
    return vd._Task(name, fn, browser)


# --------------------------------------------------------------------------- 上报缓冲

def test_reporter_buffers_per_section_and_flushes_in_declaration_order(capsys):
    """段内上报入缓冲，flush 按**声明序**回放——执行序不得渗进报告序。"""
    rep = vd._Reporter()
    for name in ("c", "a", "b"):
        rep.bind(name)
        rep.ok("%s-1" % name)
        rep.warn("%s-2" % name)
        rep.unbind()
    first = capsys.readouterr().out
    assert first == "", "绑定缓冲后不得直印（并行会交错输出）"
    rep.flush(["a", "b", "c"])
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert [ln.split()[-1] for ln in lines] == ["a-1", "a-2", "b-1", "b-2", "c-1", "c-2"]
    assert lines[0].startswith("OK") and lines[1].startswith("WARN")


def test_reporter_unbound_still_prints_and_counts(capsys):
    """编排线程（health/段自洽锁）沿用直印；计数不受缓冲影响（退出码根基）。"""
    rep = vd._Reporter()
    rep.fail("外部红")
    rep.bind("X")
    rep.fail("段内红")
    rep.unbind()
    assert capsys.readouterr().out.startswith("FAIL  外部红")
    rep.flush(["X"])
    assert "FAIL  段内红" in capsys.readouterr().out
    assert rep.fails == 2


def test_reporter_counters_and_timings_survive_concurrency():
    """8 线程 × 50 次上报：计数与段计时不得丢更新（并行版最容易破的一处）。"""
    rep = vd._Reporter()

    def worker():
        for _ in range(50):
            rep.fail("f")
            rep.warn("w")
            rep.bump_timing("T", 0.01)

    ths = [threading.Thread(target=worker) for _ in range(8)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    assert rep.fails == 400 and rep.warns == 400
    assert abs(rep.timings["T"] - 8 * 50 * 0.01) < 1e-6


# --------------------------------------------------------------------------- 调度

def test_run_body_serial_path_is_declaration_order():
    """jobs=1 基准轨：严格按提交序执行（并行版等价性对拍的左半边就是它）。"""
    ctx = FakeCtx(jobs=1, browser_jobs=1)
    seen = []
    tasks = [_task("s%d" % i, (lambda i=i: seen.append(i))) for i in range(6)]
    vd._run_body(ctx, tasks)
    assert seen == [0, 1, 2, 3, 4, 5]
    assert ctx.rep.fails == 0


def test_run_body_honours_two_pool_caps():
    """普通段池与浏览器段池各自限流：并发峰值不得越界，且两池真并发（不是一串一等）。"""
    lock = threading.Lock()
    live = {"plain": 0, "browser": 0}
    peak = {"plain": 0, "browser": 0}
    done = []

    def make(kind):
        def fn():
            with lock:
                live[kind] += 1
                peak[kind] = max(peak[kind], live[kind])
            time.sleep(0.06)
            with lock:
                live[kind] -= 1
                done.append(kind)
        return fn

    ctx = FakeCtx(jobs=3, browser_jobs=1)
    tasks = ([_task("p%d" % i, make("plain")) for i in range(9)]
             + [_task("b%d" % i, make("browser"), browser=True) for i in range(4)])
    vd._run_body(ctx, tasks)
    assert peak["plain"] <= 3, peak
    assert peak["browser"] <= 1, peak
    assert len(done) == 13 and done.count("browser") == 4


def test_invoke_turns_exception_into_fail_not_silence():
    """段函数抛异常必须就地记红（线程里没人接手就会被 future 吞成假绿）。"""
    ctx = FakeCtx(jobs=1)

    def boom():
        raise RuntimeError("判据炸了")

    vd._invoke(ctx, _task("会炸的段", boom))
    ctx.rep.flush(["会炸的段"])
    assert ctx.rep.fails == 1


def test_run_body_survives_exception_and_still_runs_all_tasks():
    """一个段炸不影响其余段跑完（段自洽锁随后还会兜缺段）。"""
    ctx = FakeCtx(jobs=4)
    done = []

    def ok():
        done.append(1)

    def boom():
        raise ValueError("x")

    tasks = [_task("bad", boom)] + [_task("good%d" % i, ok) for i in range(5)]
    vd._run_body(ctx, tasks)
    assert len(done) == 5
    assert ctx.rep.fails == 1


# --------------------------------------------------------------------------- 段名显式化

def test_gate_context_run_requires_explicit_section():
    """`ctx.run(..., section=)` 是必填关键字——「当前段＝最后登记的那一段」已随并行退役。"""
    p = inspect.signature(vd._GateContext.run).parameters["section"]
    assert p.kind is inspect.Parameter.KEYWORD_ONLY and p.default is inspect.Parameter.empty
    assert "section" in inspect.signature(vd._GateContext._scoped_run).parameters


def test_scoped_run_times_by_explicit_section_not_last_registered(monkeypatch):
    """回归锁：并行下计时/短路归属按传入段名，不看登记表末尾（原实现会串到别的段）。"""
    ctx = object.__new__(vd._GateContext)
    ctx.rep = vd._Reporter()
    ctx.scope = "docs"
    ctx.active_sections = {"甲段"}
    ctx.sections_ran = ["乙段"]  # 末尾是「乙段」，但本次调用的是「甲段」
    ctx._reg_lock = threading.Lock()
    called = {}

    def fake_run(cmd, *a, **kw):
        called.update(kw)
        return "RAN"

    ctx._real_run = fake_run
    out = vd._GateContext.run(ctx, ["x"], section="甲段")
    assert out == "RAN"
    assert called.get("env", {}).get("GIT_OPTIONAL_LOCKS") == "0", "并行段须关掉 git 可选索引锁"
    assert "甲段" in ctx.rep.timings and "乙段" not in ctx.rep.timings
    # 反向：不在生效集的段名（乙段）应被短路，而不是被末尾登记项蒙混过去
    ctx.sections_ran = ["甲段"]
    skipped = vd._GateContext.run(ctx, ["y"], section="乙段")
    assert isinstance(skipped, vd._SkipResult)


def test_repo_state_sig_changes_when_tree_written(tmp_path, monkeypatch):
    """前提哨取的是 `git status --porcelain`——有写盘就必须可见（否则守卫是空的）。"""
    monkeypatch.setattr(vd, "ROOT", str(tmp_path))
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    before, err = vd._repo_state_sig()
    assert err == ""
    (tmp_path / "new.txt").write_text("x\n", encoding="utf-8")
    after, _ = vd._repo_state_sig()
    assert before != after and "new.txt" in after


def test_parallel_premise_fail_closed_on_midrun_write(monkeypatch, capsys):
    """运行期仓库面变化 ⇒ 记红（并行纯读前提失效·含 E-331 同族的段内写盘）。"""
    ctx = FakeCtx(jobs=6)
    before = " M CHANGELOG.md\n"
    monkeypatch.setattr(vd, "_repo_state_sig",
                        lambda: (before + "?? scripts/output/polluted.json\n", ""))
    vd._check_parallel_premise(ctx, before, profile=True)
    ctx.rep.flush([])
    out = capsys.readouterr().out
    assert ctx.rep.fails == 1
    assert "并行编排的纯读前提失效" in out and "polluted.json" in out


def test_parallel_premise_green_when_tree_untouched():
    ctx = FakeCtx(jobs=6)
    orig = vd._repo_state_sig
    vd._repo_state_sig = lambda: (" M CHANGELOG.md\n", "")
    try:
        vd._check_parallel_premise(ctx, " M CHANGELOG.md\n", profile=False)
    finally:
        vd._repo_state_sig = orig
    assert ctx.rep.fails == 0


def test_parallel_premise_tolerates_declared_writes(monkeypatch, capsys):
    """注册行 `writes=` 声明过的变化放行（朱砂增量缓存就是这一类·仍全程可审计）。"""
    ctx = FakeCtx(jobs=6)
    before = " M CHANGELOG.md\n"
    monkeypatch.setattr(vd, "_repo_state_sig",
                        lambda: (before + " M scripts/output/_vermilion_solid_cache.json\n", ""))
    vd._check_parallel_premise(ctx, before, profile=True,
                               declared=("scripts/output/_vermilion_solid_cache.json",))
    ctx.rep.flush([])
    assert ctx.rep.fails == 0
    assert "仅注册行声明过的写盘面变化" in capsys.readouterr().out


def test_parallel_premise_missing_start_fingerprint_is_red(monkeypatch):
    """起点指纹取不到时不得走「无变化」放行（否则守卫在最该报警的时候静默）。"""
    ctx = FakeCtx(jobs=6)
    monkeypatch.setattr(vd, "_repo_state_sig", lambda: (" M x.md\n", ""))
    vd._check_parallel_premise(ctx, None, profile=False)
    assert ctx.rep.fails == 1


def test_undeclared_matches_files_and_directory_prefix():
    """目录型声明（以 / 结尾）覆盖其下全部；文件型精确匹配；未声明的一律列出来。"""
    declared = ("scripts/output/theme-delta-shots/", "scripts/output/_vermilion_solid_cache.json")
    changed = {"scripts/output/theme-delta-shots/data-dark.png",
               "scripts/output/_vermilion_solid_cache.json",
               "site/rss.xml"}
    assert vd._undeclared(changed, declared) == ["site/rss.xml"]


def test_premise_lines_catch_status_flip():
    """「M ␣」↔「␣M」（暂存后又改写）也是变化——取整行而非只取路径（E-331 同族形态）。"""
    a = vd._premise_lines(" M site/rss.xml\n")
    b = vd._premise_lines("M  site/rss.xml\n")
    assert a != b
    assert vd._premise_paths({"R  old.md -> new.md"}) == {"new.md"}


# --------------------------------------------------------------------------- 浏览器段识别

def test_browser_gate_classification_is_evidence_based():
    """浏览器段按脚本源码判定（新增 playwright 段自动归类·不养手工名单）。"""
    assert vd._is_browser_gate("check_chart_values.js") is True
    assert vd._is_browser_gate("check_citability.py") is False
    assert vd._is_browser_gate("不存在的脚本.py") is False


def test_jobs_parsing_precedence(monkeypatch):
    """CLI > 环境变量 > 默认；`--jobs 1` 是等价性对拍的基准轨入口。"""
    monkeypatch.delenv("VERIFY_JOBS", raising=False)
    assert vd._parse_jobs(["x", "--jobs", "2"])[0] == 2
    assert vd._parse_jobs(["x", "--jobs=3"])[0] == 3
    monkeypatch.setenv("VERIFY_JOBS", "5")
    assert vd._parse_jobs(["x"])[0] == 5
    assert vd._parse_jobs(["x", "--jobs", "7"])[0] == 7
    monkeypatch.setenv("VERIFY_JOBS", "非法值")
    assert vd._parse_jobs(["x"])[0] == vd._DEFAULT_JOBS
    assert vd._parse_jobs(["x", "--browser-jobs", "1"]) == (max(1, vd._DEFAULT_JOBS), 1)


# --------------------------------------------------------------------------- ③ 一次性副本

def _make_temp_repo(tmp_path):
    repo = tmp_path / "src"
    repo.mkdir()
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1")

    def g(*args):
        return subprocess.run(["git"] + list(args), cwd=str(repo), check=True,
                              capture_output=True, text=True, env=env,
                              encoding="utf-8", errors="ignore")

    g("init", "-q")
    g("config", "user.email", "t@t")
    g("config", "user.name", "t")
    (repo / "gate.py").write_text(
        "import os,sys\n"
        "p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'target.txt')\n"
        "sys.exit(1 if 'BROKEN' in open(p,encoding='utf-8').read() else 0)\n",
        encoding="utf-8")
    (repo / "target.txt").write_text("OK\n", encoding="utf-8")
    g("add", "-A")
    g("commit", "-qm", "base")
    return repo


def _spec(idx):
    return {"id": "MUT-%03d" % idx, "slot": idx, "section": "s", "script": "gate.py",
            "expect": "FAIL", "expect_marker": "", "note": "t",
            "mutations": [{"target": "target.txt", "type": "replace_text",
                           "find": "OK", "replace": "BROKEN"}]}


def test_shard_loop_covers_queue_once_and_removes_copy(tmp_path, monkeypatch):
    """每个规格恰好跑一次、副本用完即删——分片漏跑/副本残留是并行新失败模式。"""
    import queue as _q

    repo = _make_temp_repo(tmp_path)
    monkeypatch.setattr(ml, "ROOT", str(repo))
    monkeypatch.setattr(ml, "SPEC", os.path.join(str(repo), "specs.json"))
    copies = [ml._copy_path(i) for i in range(2)]
    monkeypatch.setattr(ml, "_copy_path", lambda i, _c=copies: _c[i])

    q = _q.Queue()
    for i in range(5):
        q.put(_spec(i))
    results, timings, errors, locks, phases = [], {}, [], threading.Lock(), {}
    ths = [threading.Thread(target=ml._shard_loop,
                            args=(i, copies[i], q, [], results, timings, errors, locks, phases))
           for i in range(2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()

    assert errors == [], errors
    ids = sorted(json.loads(json.dumps(r))["id"] for r in results)
    assert ids == ["MUT-%03d" % i for i in range(5)], ids
    assert all(r["status"] == "ok" for r in results), results
    for c in copies:
        assert not os.path.exists(c), "副本必须随副本线程收尾清理"
    assert any(k.endswith("_setup") for k in phases) and any(k.endswith("_specs") for k in phases)


def test_shard_prepare_refuses_main_repo(tmp_path, monkeypatch):
    """`_create_copy` 的目录守卫在主树路径同样生效（副本一律在仓外·拒绝复用）。"""
    monkeypatch.setattr(ml, "ROOT", str(tmp_path / "repo"))
    os.makedirs(tmp_path / "repo")
    existing = tmp_path / "repo" / "xiyouji-mut-s0"
    existing.mkdir()
    err = ml._create_copy(str(existing))
    assert "拒绝复用" in err


def test_single_fallback_runs_and_cleans_up(tmp_path, monkeypatch):
    """--jobs 1 单副本路径：全部规格各跑一次 + 副本删除（与分片模式共用同一套汇总口径）。"""
    repo = _make_temp_repo(tmp_path)
    monkeypatch.setattr(ml, "ROOT", str(repo))
    monkeypatch.setattr(ml, "_copy_path", lambda i: str(tmp_path / "copy-s0"))
    rc = ml._single_fallback(ml._copy_path(0), [_spec(1), _spec(2)], False)
    assert rc == 0
    assert not os.path.exists(str(tmp_path / "copy-s0"))
