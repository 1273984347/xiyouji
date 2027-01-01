"""W1596（E-339）：链内 git add 写侧等锁——外部只读 git 刷索引抢 index.lock 的根修.

病根（W1596 dogfood 首跑实证）：DAG 跑到 entrymap，`gen_entry_map -> OK`，随后 `git add` 报
`Unable to create '.git/index.lock': File exists` ⇒ 整链 FAIL（CLOSEOUT_EXIT=1），seal 未及实跑。
同族：W833 首犯（提交撞 pre-commit 钩子持锁）· W1530 读侧根治（GIT_OPTIONAL_LOCKS=0）·
本批写侧根治（有界等锁重试·活锁不删）。E-331/E-332 同为「git 索引锁串扰」族。
"""
import pathlib
import re
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import batch_closeout as bc  # noqa: E402
import chain_sync  # noqa: E402
import closeout_dag as dag  # noqa: E402
import utils.git_lock as gl  # noqa: E402
from utils.git_lock import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    LOCK_RETRY_S,
    add_with_lock_wait,
    is_lock_contention,
    retry_delay,
)

REAL_LOCK_MSG = ("fatal: Unable to create 'D:/xiyouji/.git/index.lock': File exists.\n\n"
                 "Another git process seems to be running in this repository, "
                 "or the lock file may be stale")


# ---------------------------------------------------------------- 判据纯函数

def test_is_lock_contention_only_matches_index_lock_create_failure():
    assert is_lock_contention(REAL_LOCK_MSG)
    assert is_lock_contention("fatal: unable to create '.git/INDEX.LOCK': Permission denied")  # 大小写
    assert not is_lock_contention("fatal: pathspec 'docs/x' did not match any files")
    assert not is_lock_contention("error: cannot lock ref 'refs/heads/main'")   # ref 锁不是索引锁
    assert not is_lock_contention("fatal: Unable to create '.../HEAD.lock'")     # 非索引锁不重试
    assert not is_lock_contention("")
    assert not is_lock_contention(None)


def test_retry_delay_walks_backoff_then_none():
    assert [retry_delay(i, REAL_LOCK_MSG) for i in range(len(LOCK_RETRY_S))] == list(LOCK_RETRY_S)
    assert retry_delay(len(LOCK_RETRY_S), REAL_LOCK_MSG) is None      # 耗尽 ⇒ 如实失败
    assert retry_delay(0, "fatal: pathspec did not match") is None    # 非锁错不重试
    assert retry_delay(0, REAL_LOCK_MSG, delays=()) is None            # 零预算=关闭重试


# ---------------------------------------------------------------- 等锁 add 行为

def _flaky(calls, fails, out=REAL_LOCK_MSG, rc=128):
    def run_fn(args):
        calls.append(list(args))
        if len(calls) <= fails:
            return rc, out
        return 0, ""
    return run_fn


def test_add_with_lock_wait_retries_then_succeeds(monkeypatch):
    calls, waits, logs = [], [], []
    monkeypatch.setattr(gl.time, "sleep", waits.append)
    rc, out = add_with_lock_wait(_flaky(calls, fails=2), ["a", "b"], log=logs.append)
    assert (rc, out) == (0, "")
    assert waits == [0.5, 1.0]                       # 退避序列逐级
    assert len(calls) == 3 and calls[0] == calls[2]  # 幂等重试·同 pathspec
    assert len(logs) == 2 and "活锁不删" in logs[0]


def test_add_with_lock_wait_non_lock_failure_fails_fast(monkeypatch):
    calls, waits, logs = [], [], []
    monkeypatch.setattr(gl.time, "sleep", waits.append)
    bad = "fatal: pathspec 'docs/x' did not match any files"
    rc, _ = add_with_lock_wait(_flaky(calls, fails=9, out=bad), ["docs/x"], log=logs.append)
    assert rc == 128 and len(calls) == 1 and waits == [] and logs == []   # 真错误不拖成等待


def test_add_with_lock_wait_exhausts_and_reports_honestly(monkeypatch):
    calls, waits = [], []
    monkeypatch.setattr(gl.time, "sleep", waits.append)
    run_fn = _flaky(calls, fails=99)
    rc, out = add_with_lock_wait(run_fn, ["x"])
    assert rc == 128 and "index.lock" in out          # 耗尽 ⇒ 返回最后一次失败（不伪造成功）
    assert len(calls) == len(LOCK_RETRY_S) + 1 and waits == list(LOCK_RETRY_S)


# ---------------------------------------------------------------- 落点接线

def test_batch_add_paths_goes_through_lock_wait(monkeypatch):
    calls, waits = [], []
    monkeypatch.setattr(gl.time, "sleep", waits.append)
    monkeypatch.setattr(bc, "run", _flaky(calls, fails=1))
    assert bc._add_paths(["HANDOVER.md"]) is True    # 一次撞锁后暂存成功
    assert len(calls) == 2 and calls[0][:3] == ["git", "add", "--"] and waits == [0.5]


_RAW_ADD = re.compile(r"""['"]git['"]\s*,\s*['"]add['"]|['"]add['"]\s*,\s*['"]--['"]""")


def test_chain_modules_have_no_raw_git_add_outside_helper():
    """源级守卫（同类第三现转机器检查）：链内 git add 只许经 utils.git_lock.add_with_lock_wait。"""
    for mod in (bc, chain_sync, dag):
        src = pathlib.Path(mod.__file__).read_text(encoding="utf-8")
        raw = [ln for ln in src.splitlines() if _RAW_ADD.search(ln) and not ln.strip().startswith("#")]
        assert raw == [], (mod.__name__, raw)
        assert "add_with_lock_wait" in src
    # batch_closeout 五处落点（add 步/cascade 清单/refreshartifacts/步产物/closestatus）+ import
    bc_src = pathlib.Path(bc.__file__).read_text(encoding="utf-8")
    assert bc_src.count("add_with_lock_wait(") == 5
