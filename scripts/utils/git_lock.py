"""git 写侧等锁（W1596 根修·E-331 同族的写侧·E-339）。

病根：收官链的 ``git add`` 与**外部只读 git**（IDE/宿主的 status 刷新索引）抢 ``.git/index``。
只读侧 W1530 已统一带 ``GIT_OPTIONAL_LOCKS=0``，但那只约束本仓门禁内的 git——宿主、
并行会话、杀软扫描器的 git 不受约束 ⇒ 写侧必须自带等锁（W833 首犯于提交·W1596 二犯于
entrymap 步的 ``git add``：生成成功、暂存撞锁、整链 FAIL）。

纪律（W833）：**活锁不删**——这里只做有界退避重试；耗尽后如实失败。长锁（pre-commit 钩子期
数分钟级）不在硬等范围，由人按 W833「确认无 git 进程后方可清理」处置。
"""
from __future__ import annotations

import time

# 退避序列（秒）：外部 status 刷新为亚秒级持锁 ⇒ 首等即解；总预算 7.5s 覆盖慢盘/杀软扫描窗口。
LOCK_RETRY_S = (0.5, 1.0, 2.0, 4.0)


def is_lock_contention(output):
    """git 输出是否为 index.lock 竞态（``Unable to create '.../index.lock'``·大小写不敏感）。

    只认「创建 index.lock 失败」这一形态——其它失败（pathspec 不匹配/权限/仓库损坏）一律
    不重试，避免把真错误拖成一串等待。
    """
    low = (output or "").lower()
    return "unable to create" in low and "index.lock" in low


def retry_delay(attempt, output, delays=LOCK_RETRY_S):
    """本次 ``git add`` 失败后应等待的秒数（None=不重试·如实失败）。attempt 从 0 起。

    纯函数供单测。
    """
    if attempt >= len(delays) or not is_lock_contention(output):
        return None
    return delays[attempt]


def add_with_lock_wait(run_fn, paths, *, log=None, delays=LOCK_RETRY_S, sleep=None):
    """``git add -- <paths>``：index.lock 竞态 ⇒ 有界退避重试（git add 幂等·重试安全）。

    run_fn(args) -> (rc, out)，out 合并 stdout+stderr；sleep 缺省 time.sleep（单测注入免真等）。
    每次等锁经 log 回显（链日志可见·不静默）。返回最后一次的 (rc, out)。
    """
    sleeper = sleep or time.sleep
    args = ["git", "add", "--"] + list(paths)
    attempt = 0
    while True:
        rc, out = run_fn(args)
        wait = retry_delay(attempt, out, delays)
        if rc == 0 or wait is None:
            return rc, out
        attempt += 1
        if log:
            log("[git-lock] index.lock 竞态（他方 git 进程持锁·活锁不删）——第 %d 次等 %.1fs 后重试"
                % (attempt, wait))
        sleeper(wait)
