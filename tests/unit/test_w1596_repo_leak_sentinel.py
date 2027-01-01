"""W1596（E-340）：单测写盘哨——「裸 main 测试写真仓产物面」第三现转机器检查.

病根史：W1525（_w9999_step_artifacts 随单测漂移）→ W1526 R4（sync2 收 gate 期改写面）→
W1596（链尾快照落 scripts/output/_results/W9999/gate.index·成为 chain_sync 的越界件）。
前两次都靠「记得补 monkeypatch」，第三次靠 conftest 会话首尾比对仓库面判泄漏。
"""
import pathlib
import subprocess
import sys
from types import SimpleNamespace

TESTS = pathlib.Path(__file__).resolve().parent.parent
if str(TESTS) not in sys.path:
    sys.path.append(str(TESTS))

import _repo_leak_sentinel as sent  # noqa: E402


def H(s):
    """内容指纹占位。"""
    return "h-" + s


# ---------------------------------------------------------------- 纯函数

def test_leak_delta_kinds_sorted_by_path():
    before = {"a": (" M", H("a1")), "b": ("??", H("b")), "e": (" M", H("e"))}
    after = {"a": (" M", H("a2")), "c": ("??", H("c")), "e": ("M ", H("e")), "d": ("A ", H("d"))}
    assert sent.leak_delta(before, after) == [
        ("a", "changed"),      # 内容变
        ("b", "removed"),      # 会话中消失（同样是仓库面被改写）
        ("c", "new"),          # 新未跟踪件（W1596 实证形态）
        ("d", "new"),
        ("e", "status"),       # 内容没变但索引态变（单测动了 git add）
    ]


def test_leak_delta_clean_repo_is_still_checked_and_none_disables():
    assert sent.leak_delta({}, {"x": ("??", H("x"))}) == [("x", "new")]   # 干净仓 ≠ 未启用
    assert sent.leak_delta({}, {}) == []
    assert sent.leak_delta(None, {"x": ("??", H("x"))}) == []              # 非 git 仓 ⇒ 哨不启用
    assert sent.leak_delta({"x": ("??", H("x"))}, None) == []


def test_verdict_sets_red_only_when_green():
    assert sent.verdict({}, {"x": ("??", H("x"))}, 0) == ([("x", "new")], 1)
    assert sent.verdict({}, {"x": ("??", H("x"))}, 2)[1] == 2      # 原已更红 ⇒ 不洗白
    assert sent.verdict({"x": ("??", H("x"))}, {"x": ("??", H("x"))}, 0) == ([], 0)
    assert sent.verdict(None, None, 0) == ([], 0)


def test_banner_lists_leaks_with_cap():
    text = sent.banner([("p%02d" % i, "new") for i in range(45)], limit=40)
    assert "45 处" in text and "[new] p00" in text and "[new] p39" in text and "余 5 处略" in text


# ---------------------------------------------------------------- 真仓快照（临时 git 仓）

def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True)


def test_snapshot_on_temp_repo_covers_untracked_dirty_and_ignores_ignored(tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "core.autocrlf", "false")
    _git(tmp_path, "config", "user.email", "t@example.com")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "tracked.txt").write_text("one\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "init")
    (tmp_path / "ignored.txt").write_text("x", encoding="utf-8")
    monkeypatch.setattr(sent, "REPO_ROOT", str(tmp_path))     # 哨绑定仓根——切到临时仓
    assert sent.snapshot() == {}                                     # 干净仓（忽略件不计）
    (tmp_path / "tracked.txt").write_text("two\n", encoding="utf-8")
    (tmp_path / "leak.json").write_text("{}", encoding="utf-8")
    snap = sent.snapshot()
    assert set(snap) == {"tracked.txt", "leak.json"}
    assert snap["tracked.txt"][0] == " M" and snap["leak.json"][0] == "??"
    (tmp_path / "leak.json").write_text('{"a":1}', encoding="utf-8")
    assert sent.leak_delta(snap, sent.snapshot()) == [("leak.json", "changed")]


def test_snapshot_none_outside_git(tmp_path, monkeypatch):
    monkeypatch.setattr(sent, "REPO_ROOT", str(tmp_path))
    assert sent.snapshot() is None


# ---------------------------------------------------------------- conftest 钩子

def _conftest():
    import conftest  # noqa: PLC0415 — pytest 已以同名模块加载本件（tests/ 在 sys.path）
    return conftest


def test_sessionfinish_flags_leak_and_sets_exitstatus(monkeypatch, capsys):
    cf = _conftest()
    monkeypatch.setattr(cf, "_LEAK_BEFORE", {})
    monkeypatch.setattr(cf._leak, "snapshot", lambda: {"x": ("??", H("x"))})
    session = SimpleNamespace(config=SimpleNamespace(), exitstatus=0)
    cf.pytest_sessionfinish(session, 0)
    assert session.exitstatus == 1
    out = capsys.readouterr().out
    assert "单测写盘哨" in out and "[new] x" in out


def test_sessionfinish_clean_keeps_exitstatus(monkeypatch):
    cf = _conftest()
    same = {"x": ("??", H("x"))}
    monkeypatch.setattr(cf, "_LEAK_BEFORE", dict(same))
    monkeypatch.setattr(cf._leak, "snapshot", lambda: dict(same))
    session = SimpleNamespace(config=SimpleNamespace(), exitstatus=0)
    cf.pytest_sessionfinish(session, 0)
    assert session.exitstatus == 0


def test_hooks_are_noop_for_xdist_worker_and_when_disabled(monkeypatch):
    cf = _conftest()
    monkeypatch.setattr(cf, "_LEAK_BEFORE", None)
    session = SimpleNamespace(config=SimpleNamespace(workerinput={"workerid": "gw0"}), exitstatus=0)
    cf.pytest_sessionstart(session)
    assert cf._LEAK_BEFORE is None                                   # worker 不拍快照
    monkeypatch.setattr(cf, "_LEAK_BEFORE", {})
    monkeypatch.setattr(cf._leak, "snapshot", lambda: {"x": ("??", H("x"))})
    cf.pytest_sessionfinish(session, 0)
    assert session.exitstatus == 0                                   # worker 不判
    session2 = SimpleNamespace(config=SimpleNamespace(), exitstatus=0)
    monkeypatch.setattr(cf, "_LEAK_BEFORE", None)
    cf.pytest_sessionfinish(session2, 0)
    assert session2.exitstatus == 0                                  # 哨未启用（None）不判
