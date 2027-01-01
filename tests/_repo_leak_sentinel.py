"""单测写盘哨（W1596·E-340）——「裸 main 测试写真仓产物面」第三现转机器检查。

病根史：W1525（_w9999_step_artifacts 随单测漂移）→ W1526 R4（sync2 收 gate 期改写面）→
W1596（链尾快照落 scripts/output/_results/W9999/gate.index·成为 chain_sync 的越界件）。
三次都靠「记得补 monkeypatch」——第四次不该再靠记性。

判据：pytest 会话首尾各拍一次仓库面快照，会后出现「新路径 / 内容变化 / 索引态变化」即判泄漏
⇒ 会话 exitstatus 置红并列出泄漏件。
- 只在控制器进程判（xdist worker 不判·避免并发假阳）；非 git 仓 ⇒ 静默不启用；
- 只看 git status 会列出的面（忽略件不计）——正是 chain_sync 判「越界」的同一面；
- 取数自带 GIT_OPTIONAL_LOCKS=0：哨自己不去抢 index.lock（E-331/E-339 同族）。
"""
from __future__ import annotations

import hashlib
import os
import subprocess

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SNAP_ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0")


def _entry_fingerprint(path):
    """工作树件的内容指纹（目录/缺失 ⇒ None）。"""
    full = os.path.join(REPO_ROOT, path)
    if not os.path.isfile(full):
        return None
    with open(full, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def snapshot():
    """仓库面快照 {path: (xy, 内容指纹)}；非 git 仓 / git 失败 ⇒ None（哨不启用）。"""
    try:
        r = subprocess.run(
            ["git", "-c", "core.quotepath=false", "status", "--porcelain=v1", "-z",
             "--untracked-files=all"],
            cwd=REPO_ROOT, capture_output=True, env=_SNAP_ENV, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    out = r.stdout.decode("utf-8", errors="replace")
    fields = [f for f in out.split("\0") if f]
    snap = {}
    i = 0
    while i < len(fields):
        entry = fields[i]
        i += 1
        if len(entry) < 4 or entry[2] != " ":
            continue
        xy, path = entry[:2], entry[3:].replace("\\", "/")
        if xy[0] in "RC" and i < len(fields):   # 改名/复制项后随一个原路径字段
            i += 1
        snap[path] = (xy, _entry_fingerprint(path))
    return snap


def leak_delta(before, after):
    """会话前后快照差集 → [(path, kind)]（按路径排序）。kind ∈ new/changed/status。

    纯函数供单测。before/after 任一为 None ⇒ []（哨未启用）；空快照 {} = 干净仓，照常比对。
    """
    if before is None or after is None:
        return []
    leaks = []
    for path in sorted(set(before) | set(after)):
        if path not in before:
            leaks.append((path, "new"))
        elif path not in after:
            leaks.append((path, "removed"))
        elif before[path][1] != after[path][1]:
            leaks.append((path, "changed"))
        elif before[path][0] != after[path][0]:
            leaks.append((path, "status"))
    return leaks


def verdict(before, after, exitstatus=0):
    """(leaks, 新 exitstatus)。有泄漏且原为绿 ⇒ exitstatus=1；原已更红则保持（不洗白也不加重）。"""
    leaks = leak_delta(before, after)
    return leaks, (1 if leaks and exitstatus == 0 else exitstatus)


def banner(leaks, limit=40):
    lines = ["", "=" * 78,
             "单测写盘哨（W1596·E-340）：本会话向仓库面写入了 %d 处——单测禁写真仓产物面，" % len(leaks),
             "须隔离（tmp_path / monkeypatch 写盘步·同 W1455/W1525/W1526 惯例）。泄漏件："]
    for path, kind in leaks[:limit]:
        lines.append("  [%s] %s" % (kind, path))
    if len(leaks) > limit:
        lines.append("  …（余 %d 处略）" % (len(leaks) - limit))
    lines.append("=" * 78)
    return "\n".join(lines)
