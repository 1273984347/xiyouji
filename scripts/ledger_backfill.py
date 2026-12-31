#!/usr/bin/env python3
"""ledger_backfill.py — 台账登记行的**独占回填**工具（W931 共享面串行化机制·层 2 判据 B）

背景（病根）
------------
台账（`docs/00-导读/W批次编号对账表.md`）是多会话共享面，两类操作性质完全不同：

- **纯追加**（新增认领行）：行级独立，**可并发**（各自新增一行不覆盖彼此）；
- **回填**（改既有行的 hash / 状态 / touches 列）：**会 lost update** ——
  两方都按自己读到的旧行改，后写者静默覆盖先写者，而台账里看不出谁覆盖了谁。

本工具只管第二类：**回填前锁定目标行的内容指纹，回填后输出新指纹，提交前可复核**。

用法
----
  # 1) 回填：改 hash / 状态 / touches 三列（其余列逐字不动）
  py -3 scripts/ledger_backfill.py --w W931 --hash 57762fa3 --status "**已收官**（57762fa3·…）"

  # 2) 提交前复核：确认目标行自上一步起没被他人改动（指纹一致才 PASS）
  py -3 scripts/ledger_backfill.py --w W931 --verify <上一步输出的新指纹>

  # 3) 带基线断言的回填：--expect 给出你**读到**的旧指纹，不一致则拒绝改写
  py -3 scripts/ledger_backfill.py --w W931 --hash … --expect <读到的旧指纹>

  # 4) 追加认领行（纯追加·不改任何既有行；插行前自动腾窗——正本 +1 将超窗时先迁最老行·W1525）
  py -3 scripts/ledger_backfill.py --append-claim --w W931 --desc "…" --session "主会话 2026-10-25" --touches "a.py · b.md"

  # 5) 干跑 / 自测
  py -3 scripts/ledger_backfill.py --w W931 --hash x --dry-run
  py -3 scripts/ledger_backfill.py --self-test

退出码：0=成功；1=判红（指纹不符 / 行不存在 / 列定位失败 / 自测失败）。
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import os
import re
import tempfile

from preflight_check import (  # W956/P-43-01：提交识别判据单源（复用 preflight 同一函数）
    git_log_subjects,
    wnum_commit_index,
)
from utils.gate_common import (  # W1525：台账行窗常量单源（preflight 5.6/C5·batch_closeout 同源）
    LEDGER_WINDOW,  # utils 已在本件依赖链上（preflight_check→gate_common）·零新增
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_REL = "docs/00-导读/W批次编号对账表.md"
LEDGER = os.path.join(ROOT, LEDGER_REL)

RE_W_ROW = re.compile(r"^\|\s*W(\d{3,4})\s*\|")
RE_STATUS_CELL = re.compile(r"^(?:已收官|已闭环|在途|进行中|未复核)")
PLACEHOLDER_HASH = "—（待回填）"

SYSTEM_GIT = r"C:\Program Files\Git\bin\git.exe"


def _git_bin():
    """与 preflight_check 同口径：Windows 优先系统 Git，其余回退 PATH。"""
    return SYSTEM_GIT if os.path.exists(SYSTEM_GIT) else "git"


def git_commit_index():
    """git log --all（%h %s）→ wnum_commit_index 索引；git 不可用抛 RuntimeError。"""
    # W1272：走 preflight_check.git_log_subjects（正序·最早在前）⇒ 取到的「首个命中」
    # 才是台账 hash 列语义要求的**首笔**（原实现取到的是末笔）⇒ 顺序契约单源。
    # raise 集合保持不变（api_diff 判据：公开函数的 raise 集合变化判破坏·W1143 同族）。
    try:
        _subjects = git_log_subjects(_git_bin())
    except RuntimeError as _exc:
        raise RuntimeError(str(_exc)) from _exc
    return wnum_commit_index(_subjects)


def compose_git_status(w, index):
    """P-43-01 后半：由提交索引合成收官状态文本（不再人工手写「已收官（hash…）」）。

    返回 None = 该 W 号在 git 无批次标签提交——**不能**反填收官状态（可能仍在途·判红不走此路）。
    """
    rec = index.get(w)
    if not rec:
        return None
    count, first = rec
    return "**已收官**（%s·git 反填·共 %d 笔·P-43-01）" % (first, count)


def fingerprint(text: str) -> str:
    """行指纹：sha256 前 12 位（对行首尾空白不敏感，对内容敏感）。"""
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:12]


def locate_cells(cells: list[str]) -> dict[str, int]:
    """按**内容锚点**定位各列下标（标准 7 列行与 8 列行皆成立·W1121）。

    **入参契约（W1406 补明）**：cells 必须是**去首尾边界**的实格表
    （即 `[c.strip() for c in line.strip().strip("|").split("|")]`），与
    `gate_common.parse_ledger` 同口径；若传 `line.split("|")`（含首尾空串），
    末格下标会落在尾部空串上，回填 touches 时静默把行写多一格（W1406 实证）。

    病根（2026-11-04 实测）：原实现按「从右起固定偏移」定位（touches=n-2 ·
    session=n-3 · status=n-4 · cascade=n-5 · hash=n-6），并用「右起首个状态形态格」
    修正 status——但该修正循环的左边界写死为 5（range(n-2, 5, -1) **不含 5**）
    ⇒ 对**多一列 files** 的 8 列行（cells 长 10）整体偏移一格 ⇒ status 被写进
    「认领会话」格、hash 被写进「级联」格（干跑实测：status 旧值显示为主会话列）。

    ⇒ 根修：以**状态格内容**（「在途」/「已收官」形态）为唯一锚点定位 status，
      hash/cascade = status 前两格，session = status 后一格，touches = 末格。
      判据强度不降：锚点找不到 ⇒ fail-closed（列定位失败），**不做位置兜底**。
    """
    n = len(cells)
    if n < 7:
        raise ValueError("行格数不足 7（最少 7 格行）·实得 %d" % n)
    status_idx = None
    for i in range(n - 2, 1, -1):
        norm = re.sub(r"[\s*]+", "", cells[i])
        if RE_STATUS_CELL.match(norm):
            status_idx = i
            break
    if status_idx is None:
        raise ValueError("找不到状态形态格（在途/已收官）·列定位失败")
    if status_idx < 3:
        raise ValueError("状态格位置异常（下标 %d）·列定位失败" % status_idx)
    # W1272：touches 取**末格**（n-1）——与本函数 docstring 的原述一致（原述「touches =
    # 末格」但实现写的是 n-2 ⇒ 9 格现行行会指到「本会话」列 ⇒ 回填 touches 写错格；
    # 7 格旧行的末格本就是 touches 列 ⇒ n-1 对两种形态都成立）。
    # 与 preflight_check 的实际消费面（末格=本批文件清单）同源 ⇒ 回填即生效。
    return {"status": status_idx,
            "hash": status_idx - 2,
            "cascade": status_idx - 1,
            "session": status_idx + 1,
            "touches": n - 1}


def read_ledger(path: str) -> list[str]:
    with open(path, encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write_ledger(path: str, lines: list[str]) -> None:
    """写回台账（W965 修：按文件主导行尾重建全部边界）。

    病根：`"\\n".join` 对 CRLF 文件的**新插入行**留下裸 LF 尾边界（原既有行的 \\r
    挂在行尾幸存、新行没有）——每次 append-claim 引入一个裸 LF，五次认领五处混行尾。
    现按主导行尾 rstrip 后统一重建：内容零变化、行尾全量归一。
    """
    joined = "\n".join(lines)
    nl = "\r\n" if joined.count("\r\n") * 20 >= joined.count("\n") else "\n"
    out = nl.join(ln.rstrip("\r\n") for ln in lines)
    if not out.endswith(nl):
        out += nl
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(out)


def find_row(lines: list[str], wnum: int) -> int:
    for i, ln in enumerate(lines):
        m = RE_W_ROW.match(ln)
        if m and int(m.group(1)) == wnum:
            return i
    return -1


def _resolve(explicit, auto):
    """取值优先级：**显式值优先**，显式缺失才用机器反填值。

    返回 (值, 是否产生变更)。

    W1042 根因修法：原实现把「取值优先级」与「是否产生变更」耦合在同一个
    `if args.X is None:` 判断里 —— 显式给了 --status/--hash 时，既不取自动值、
    **也不记录 change** ⇒ 显式值被**静默吞掉**（帮助文案写「显式可覆盖」·
    实测 W1015 回填时状态列没写上，只能绕走 else 分支）。同族缺陷：
    `--cascade` 只在 else 分支处理 ⇒ `--from-git --cascade X` 也被吞。

    本函数把两件事彻底分离：显式值有值 ⇒ 显式值生效并产生变更；
    显式值缺失 ⇒ 用机器反填值（若有）并产生变更；两者皆无 ⇒ 不产生变更。
    """
    if explicit is not None:
        return explicit, True
    if auto is not None:
        return auto, True
    return None, False


def _resolve_changes(args, loc, auto_status, auto_hash, auto_cascade):
    """统一决议：显式优先，其次机器反填（W1042 根因修法·三条列同一套语义）。

    W1121 结构拆分：从 cmd_backfill 抽出（行为不变·仅函数边界）。
    """
    changes = []
    for name, explicit, auto in (("status", args.status, auto_status),
                                 ("hash", args.hash, auto_hash),
                                 ("cascade", args.cascade, auto_cascade)):
        val, changed = _resolve(explicit, auto)
        if changed:
            changes.append((name, loc[name], val))
    if args.touches is not None:
        changes.append(("touches", loc["touches"], args.touches))
    return changes


def cmd_backfill(args, path: str, commit_index=None) -> int:
    """回填台账某行的 hash/级联hash/状态/touches 列。

    commit_index：可注入的提交索引（自测用·默认 None ⇒ 现场跑 git log）。
    """
    lines = read_ledger(path)
    idx = find_row(lines, args.w)
    if idx < 0:
        print("FAIL  台账中不存在 W%03d 行" % args.w)
        return 1
    line = lines[idx]
    old_fp = fingerprint(line)
    # W1406 根修：locate_cells 的契约是**去边界**的单元格表（单测与 gate_common.parse_ledger
    # 同口径），而本处原传 `line.split("|")`（含首尾边界空串）⇒ n-1 落在**尾部空串**上，
    # 写 touches 时把值追加成「第 10 格」（W1406 实证：W1406 行 9 格 → 11 个 split 段，
    # touches 写到下标 10 的边界位 ⇒ 行多出一格）。修法：先剥边界再定位，回写统一单空格形态。
    parts = line.split("|")
    if not parts or parts[0].strip() or parts[-1].strip():
        print("FAIL  台账行首尾缺「|」边界（结构异常）·W%03d" % args.w)
        return 1
    cells = [c.strip() for c in parts[1:-1]]
    try:
        loc = locate_cells(cells)
    except ValueError as exc:
        print("FAIL  列定位失败：%s" % exc)
        return 1

    if args.verify:
        if old_fp != args.verify:
            print("FAIL  指纹复核不符：期望 %s·实得 %s ⇒ 该行自回填后已被他人改动（W%03d）"
                  % (args.verify, old_fp, args.w))
            print("      处理：重读该行 → 确认他方改动内容 → 重新回填（勿覆盖）")
            return 1
        print("OK    指纹复核一致：W%03d = %s（可提交）" % (args.w, old_fp))
        return 0

    if args.expect and args.expect != old_fp:
        print("FAIL  基线指纹不符：--expect %s·实得 %s ⇒ 你读到的行已过期（他方已改）"
              % (args.expect, old_fp))
        print("      处理：重读该行 → 确认他方改动内容 → 再回填")
        return 1

    changes = []
    auto_status = auto_hash = auto_cascade = None
    if args.from_git:
        # P-43-01 后半：状态/hash 由 git 反填（机器事实源·人工不再手写「已收官（hash…）」）。
        # 显式 --hash/--status/--cascade 仍可覆盖（机器反填是默认值不是强制值）——
        # W1042 修：原先用 `if args.X is None:` 同时管「取自动值」与「记 change」，
        # 显式值被静默吞掉；现改为「先算自动值·再按显式优先统一决议」。
        cidx = commit_index if commit_index is not None else git_commit_index()
        auto_status = compose_git_status(args.w, cidx)
        if args.w in cidx:
            auto_hash = cidx[args.w][1]
        if auto_status is None and args.status is None:
            print("FAIL  W%03d 在 git 无批次标签提交（type(w###): 形态）——不能反填收官状态"
                  "（批次可能仍在途·先落库再回填）" % args.w)
            return 1
        if auto_hash is None and args.hash is None:
            print("FAIL  W%03d 在 git 无批次标签提交——不能反填 hash（先落库再回填）" % args.w)
            return 1

    changes = _resolve_changes(args, loc, auto_status, auto_hash, auto_cascade)
    if not changes:
        print("FAIL  未指定任何要改的列（--hash/--cascade/--status/--touches/--from-git）")
        return 1

    new_cells = list(cells)
    for name, i, val in changes:
        old_val = new_cells[i]
        new_cells[i] = val.strip()
        print("  · %-8s : 「%s」→「%s」" % (name, old_val, new_cells[i]))
    cleared = clear_pending_hash_marker(new_cells, changes)
    if cleared:
        print("  · %-8s : 「hash 待下批反填」→「git 反填」（W1449 占位标记清理·%d 处）"
              % ("状态列", cleared))
    # W1406：回写统一「| a | b |」单空格形态（cells 已去边界）——原实现保留 split 的空串
    # 边界再 "|".join，任何越界下标都会静默多出一格。
    new_line = "| " + " | ".join(new_cells) + " |"
    new_fp = fingerprint(new_line)

    if args.dry_run:
        print("OK    干跑完成（未写盘）·旧指纹 %s → 新指纹 %s" % (old_fp, new_fp))
        return 0

    lines[idx] = new_line
    write_ledger(path, lines)
    print("OK    已回填 W%03d·旧指纹 %s → 新指纹 %s" % (args.w, old_fp, new_fp))
    print("      提交前请复核：py -3 scripts/ledger_backfill.py --w %03d --verify %s" % (args.w, new_fp))
    return 0


def _arc_for(src_path: str):
    """腾窗迁移目标归档路径（W1525）：真实台账 ⇒ None（move() 默认仓内归档正本）；
    其它路径（自测临时件） ⇒ 同目录同名「-ARCHIVE.md」——自测零触碰仓内归档。"""
    if os.path.abspath(src_path) == os.path.abspath(LEDGER):
        return None
    return os.path.splitext(src_path)[0] + "-ARCHIVE.md"


def slide_window_before_claim(path: str, arc_p=None) -> int:
    """认领插行前自动腾窗（W1525·开工侧机械减负）。

    病根（流水线自产·W1520/W1522/W1524 三批手工实证）：台账行窗 60（gate_common.
    LEDGER_WINDOW·check_doc_size_budget C5 硬闸），认领 +1 行即 61 超窗 ⇒ 每批开工
    都要人在 preflight 前**记得**手工跑 archive_ledger_rows ⇒ 忘记即 preflight 红一轮。
    ⇒ 固化进认领唯一变更点：行数 +1 将超窗 ⇒ 先按窗口工具默认口径（keep=窗口-1）
    迁最老行再插行；迁移失败 WARN 不阻断认领（下游 C5 仍是硬闸 ⇒ 退化为原手工路径）。
    迁移判定/守恒断言（A1-A5·在途不迁·占位 touches 判定）全部单源复用
    archive_ledger_rows.move——不复制任何逻辑。
    """
    import archive_ledger_rows as _alr
    with open(path, encoding="utf-8", newline="") as f:
        rows = sum(1 for ln in f if _alr.ROW_RE.match(ln))
    if rows + 1 <= LEDGER_WINDOW:
        return 0
    print("认领前腾窗：正本 %d 行 + 认领 1 > 窗口 %d ⇒ 迁最老行（keep=%d）"
          % (rows, LEDGER_WINDOW, LEDGER_WINDOW - 1))
    return _alr.move(LEDGER_WINDOW - 1, True, src_p=path, arc_p=arc_p or _arc_for(path))


def cmd_append_claim(args, path: str) -> int:
    lines = read_ledger(path)
    if find_row(lines, args.w) >= 0:
        print("FAIL  台账已存在 W%03d 行（不可重复认领）" % args.w)
        return 1
    if not args.desc or not args.session:
        print("FAIL  --append-claim 需要 --desc 与 --session")
        return 1
    # W1272：列位防线——单元格内的裸竖线会把一行切多一格 ⇒ 列解析整体错位
    # （E-253 同族：曾致 4 个已收官行被误判「真在途」⇒ 窗口锁死）⇒ 写入前 fail-closed。
    for _label, _val in (("desc", args.desc), ("session", args.session), ("touches", args.touches or "")):
        if "|" in _val:
            print("FAIL  --append-claim 的 %s 含裸竖线（会致列错位）·请改用「／」或「·」" % _label)
            return 1
    # W1272：产出行改为**现行 9 格形态**（W 号·主题·关联 commit·CHANGELOG 版段·状态·
    # 认领会话·touches·本会话·文件清单）⇒ 旧 7 格行会被 locate_cells 直接判 fail-closed
    #（认领行因此无法收官回填 ⇒ 该批永久占着 touches 挡死后来者）。
    # touches 落在**末格**（= preflight 实际消费面）⇒ 认领即生效于并行交集拒绝。
    row = "| W%03d | %s | %s | %s | 在途（认领·未收官） | %s | — | 本会话（W%03d） | %s |" % (
        args.w, args.desc.strip(), PLACEHOLDER_HASH, PLACEHOLDER_HASH,
        args.session.strip(), args.w, args.touches.strip() if args.touches else "—")
    # W1480 根修：--dry-run 此前只挂在回填路径，append-claim 从不检查 ⇒ 声称「只演练不写盘」
    # 却真实落盘（2026-12-16 W1480 开批实证：--dry-run 认领后真跑因「已存在」被拒）。
    # 修法 = 写盘前显式干跑闸；getattr 兼容自测 Namespace（无该属性时按 false）。
    # W1525：写盘副作用（含认领前腾窗）一律在该闸**之后**——dry-run 零写盘语义不破。
    if getattr(args, "dry_run", False):
        print("DRY   只演练不写盘——将追加 W%03d 认领行（纯追加·未改任何既有行）·新行指纹 %s"
              % (args.w, fingerprint(row)))
        return 0
    # W1525：插行前自动腾窗——行数 +1 将超窗 ⇒ 先迁最老行再插（写盘 ⇒ 腾窗后必须重读）。
    if slide_window_before_claim(path) != 0:
        print("WARN  认领前腾窗失败（在途行占满窗口？）⇒ 继续认领，下游 check_doc_size_budget "
              "C5 会拦；转人工：py -3 scripts/archive_ledger_rows.py --apply")
    lines = read_ledger(path)
    if find_row(lines, args.w) >= 0:
        print("FAIL  台账已存在 W%03d 行（腾窗重读后发现·并行认领？）" % args.w)
        return 1
    # 插入到最后一个 W 行之后（表尾），不改任何既有行
    last = -1
    for i, ln in enumerate(lines):
        if RE_W_ROW.match(ln):
            last = i
    if last < 0:
        print("FAIL  台账中找不到任何 W 行（结构异常）")
        return 1
    lines.insert(last + 1, row)
    write_ledger(path, lines)
    print("OK    已追加 W%03d 认领行（纯追加·未改任何既有行）·新行指纹 %s" % (args.w, fingerprint(row)))
    print("      提交提示：若工作树同时有他方未提交的台账行，用 git update-index --cacheinfo 精确暂存本行，"
          "勿整文件 git add")
    return 0


# W1531（前提审计 R4 根修配套）：认领态模板（--append-claim 第 343 行固定字样）括号内语段。
# flip 收官翻转（batch_closeout.flip_ledger_status_text）与此处清洗共用同一黑名单——
# 两处名单分叉即「W1523-W1530 八行矛盾尾巴」复发形态（口径同源纪律·引用不复制的话
# 需跨模块引 batch_closeout 重依赖，故名单以测试锁定同步：tests/unit/test_w1531_premise_gates.py
# 断言两侧常量相等）。
TEMPLATE_STATUS_TOKENS = frozenset({"认领", "未收官"})


def strip_stale_status_tokens(lines):
    """W1531（R4 存量清洗）：已收官行状态列滤除认领模板固定字样，幂等纯函数。

    背景：flip_ledger_status_text 的 W1451「保留括号注记」机制本意是事件 token
    （如「Backlog 对账已执行」），但认领模板「在途（认领·未收官）」的固定语
    「认领/未收官」也被原样搬进收官态 ⇒ 「**已收官**（…·未收官）」机器自产矛盾语
    （W1523-W1530 八行实证）。flip 本体已根修（同批滤除），本函数清洗存量收官行。
    状态格定位同 utils.gate_common._locate_status_idx 口径（右起首个收官前缀格）；
    在途行（合法模板态）不以收官前缀开头 ⇒ 不碰。返回 (new_lines, [变更描述])。
    """
    out = []
    touched = []
    for line in lines:
        if not re.match(r"^\|\s*W\d{3,4}\s*\|", line):
            out.append(line)
            continue
        new_line, desc = _strip_one_row(line)
        if desc:
            touched.append(desc)
        out.append(new_line)
    return out, touched


def _strip_one_row(line):
    """单行清洗（W1531·strip_stale_status_tokens 主体拆出防嵌套超限）：返回 (新行, 变更描述或 None)。"""
    cells = line.split("|")
    st_idx = -1
    for i in range(len(cells) - 1, -1, -1):
        norm = re.sub(r"[\s*]+", "", cells[i])
        if norm.startswith("已收官") or norm.startswith("已闭环"):
            st_idx = i
            break
    if st_idx < 0:
        return line, None
    st = cells[st_idx]
    m = re.search(r"（([^）]*)）", st)
    if not m:
        return line, None
    segs = [s.strip() for s in m.group(1).split("·")]
    keep = [s for s in segs if s and s not in TEMPLATE_STATUS_TOKENS]
    if len(keep) == len(segs):
        return line, None            # 无模板字样（幂等零变化）
    new_inner = "·".join(keep)
    new_st = (st[:m.start()] + "（" + new_inner + "）" + st[m.end():]
              if new_inner else st[:m.start()] + st[m.end():])
    if new_st == st:
        return line, None
    cells[st_idx] = new_st
    return "|".join(cells), st.strip() + " ⇒ " + new_st.strip()


def cmd_strip_stale(args, path: str) -> int:
    """W1531：--strip-stale-status-tokens 执行面（读→清洗→dry-run 可演练→写盘）。"""
    lines = read_ledger(path)
    new_lines, touched = strip_stale_status_tokens(lines)
    if not touched:
        print("[strip] 无收官行含模板固定字样（幂等·零变化）")
        return 0
    for desc in touched:
        print("[strip] " + desc)
    if getattr(args, "dry_run", False):
        print("DRY   只演练不写盘——%d 行待清洗" % len(touched))
        return 0
    write_ledger(path, new_lines)
    print("OK    已清洗 %d 行并写盘" % len(touched))
    return 0


def _st_backfill_basic(path, fails):
    """自测组 1：回填/复核/基线/不存在四类（正例 1-2 与负例 1-3）。"""
    # 正例 1：回填 hash + 状态 → 成功、指纹变化
    rc = cmd_backfill(argparse.Namespace(w=930, hash="abc1234", cascade=None,
                                        status="**已收官**（abc1234·全绿）", touches=None,
                                        expect=None, verify=None, dry_run=True, from_git=False),
                      path)
    if rc != 0:
        fails.append("正例1 回填干跑应成功")
    # 正例 2：回填后 --verify 新指纹 → 通过
    lines = read_ledger(path)
    idx = find_row(lines, 930)
    new_fp = fingerprint(lines[idx])
    rc = cmd_backfill(argparse.Namespace(w=930, hash=None, cascade=None, status=None,
                                        touches=None, expect=None, verify=new_fp, dry_run=False,
                                        from_git=False),
                      path)
    if rc != 0:
        fails.append("正例2 指纹复核应通过")
    # 负例 1：--verify 旧指纹（行已变）→ 必须红
    rc = cmd_backfill(argparse.Namespace(w=930, hash=None, cascade=None, status=None,
                                        touches=None, expect=None, verify="deadbeef0000", dry_run=False,
                                        from_git=False),
                      path)
    if rc == 0:
        fails.append("负例1 陈旧指纹必须判红")
    # 负例 2：--expect 基线不符 → 必须红
    rc = cmd_backfill(argparse.Namespace(w=930, hash="zzz", cascade=None, status=None,
                                        touches=None, expect="deadbeef0000", verify=None, dry_run=False,
                                        from_git=False),
                      path)
    if rc == 0:
        fails.append("负例2 基线指纹不符必须判红")
    # 负例 3：不存在的 W 号 → 必须红
    rc = cmd_backfill(argparse.Namespace(w=777, hash="zzz", cascade=None, status=None,
                                        touches=None, expect=None, verify=None, dry_run=False,
                                        from_git=False),
                      path)
    if rc == 0:
        fails.append("负例3 行不存在必须判红")

def _st_compose_git_status(fails):
    """自测组 2：compose_git_status 纯函数与提交索引口径。"""
    # W956/P-43-01：compose_git_status 纯函数（正例绿 + 无提交负例 None）
    _idx = wnum_commit_index(["d093bf64 docs(w955): GSAP 计划子批", "e5b262e7 docs(w884): 审计落盘",
                             "92175003 chore(w884): 收官回填"])
    if compose_git_status(884, _idx) != "**已收官**（e5b262e7·git 反填·共 2 笔·P-43-01）":
        fails.append("compose_git_status 正例应合成 2 笔收官文本")
    if compose_git_status(777, _idx) is not None:
        fails.append("compose_git_status 无提交号必须返回 None（不可反填）")
    if wnum_commit_index(["chore: 提及 W940 教训但不带批次标签"]):
        fails.append("散文提及 W 号（无 type(w###): 标签）不得计入提交索引")

def _st_case_auto_backfill(path, fails, _idx932, _row932):
    """正例 A：--from-git 纯自动 ⇒ status + hash 均反填（W1480 棘轮：自 _st_from_git_precedence 拆出）。"""
    rc = cmd_backfill(argparse.Namespace(w=932, hash=None, cascade=None, status=None,
                                        touches=None, expect=None, verify=None, dry_run=False,
                                        from_git=True),
                      path, _idx932)
    if rc != 0:
        fails.append("正例A --from-git 自动反填应成功")
    else:
        if "abc1234" not in _row932():
            fails.append("正例A 自动反填 hash 应为首笔 abc1234")
        if "共 2 笔" not in _row932():
            fails.append("正例A 自动反填 status 应含「共 2 笔」")


def _st_case_explicit_status(path, fails, _idx932, _row932):
    """正例 B：--from-git + 显式 --status ⇒ 显式值生效（本批根因·原实现静默吞掉）。"""
    rc = cmd_backfill(argparse.Namespace(w=932, hash=None, cascade=None,
                                        status="**已收官**（显式覆盖）", touches=None,
                                        expect=None, verify=None, dry_run=False, from_git=True),
                      path, _idx932)
    if rc != 0:
        fails.append("正例B --from-git + 显式 --status 应成功")
    elif "显式覆盖" not in _row932():
        fails.append("正例B 显式 --status 必须生效（原实现被静默吞）")


def _st_case_explicit_hash(path, fails, _idx932, _row932):
    """正例 C：--from-git + 显式 --hash ⇒ 显式 hash 生效，status 仍走自动。"""
    rc = cmd_backfill(argparse.Namespace(w=932, hash="zzz9999", cascade=None, status=None,
                                        touches=None, expect=None, verify=None, dry_run=False,
                                        from_git=True),
                      path, _idx932)
    if rc != 0:
        fails.append("正例C --from-git + 显式 --hash 应成功")
    elif "zzz9999" not in _row932():
        fails.append("正例C 显式 --hash 必须生效")


def _st_case_explicit_cascade(path, fails, _idx932, _row932):
    """正例 D：--from-git + 显式 --cascade ⇒ 级联列被回填（同族吞参修复）。"""
    rc = cmd_backfill(argparse.Namespace(w=932, hash=None, cascade="cas7777", status=None,
                                        touches=None, expect=None, verify=None, dry_run=False,
                                        from_git=True),
                      path, _idx932)
    if rc != 0:
        fails.append("正例D --from-git + 显式 --cascade 应成功")
    elif "cas7777" not in _row932():
        fails.append("正例D 显式 --cascade 必须生效（原实现在 --from-git 下被吞）")


def _st_from_git_precedence(path, fails):
    """自测组 3：--from-git 的显式值优先级回归锁。"""
    # W1042 根因修复回归锁：--from-git 分支**不得吞掉**显式 --status/--hash/--cascade
    # （原实现把「取值优先级」与「是否产生变更」耦合在同一个 `is None` 判断里 ⇒ 显式值静默丢失；
    #   同族缺陷：--cascade 只在 else 分支处理 ⇒ --from-git --cascade X 也被吞）
    # W1480 棘轮：正例 A-D 拆四个助手（触碰即被拦·complex-structure 16>15 消号）；
    # fails.append("正例…") 字面量原样保留——自测末尾的动态计数按该源码模式统计。
    _idx932 = wnum_commit_index(["abc1234 feat(w932): 主体提交", "def5678 chore(w932): 收官回填"])

    def _row932():
        return next(row for row in read_ledger(path) if row.startswith("| W932 "))

    _st_case_auto_backfill(path, fails, _idx932, _row932)
    _st_case_explicit_status(path, fails, _idx932, _row932)
    _st_case_explicit_hash(path, fails, _idx932, _row932)
    _st_case_explicit_cascade(path, fails, _idx932, _row932)
    # 负例 4：--from-git 且该 W 无批次提交且未显式给 status ⇒ 必红（不可凭空反填收官状态）
    rc = cmd_backfill(argparse.Namespace(w=929, hash=None, cascade=None, status=None,
                                        touches=None, expect=None, verify=None, dry_run=False,
                                        from_git=True),
                      path, _idx932)
    if rc == 0:
        fails.append("负例4 无批次提交且无显式状态必须判红")
    # 正例 3：追加认领行（纯追加）
    rc = cmd_append_claim(argparse.Namespace(w=931, desc="机制批", session="主会话", touches="x.py"),
                           path)
    if rc != 0:
        fails.append("正例3 追加认领行应成功")
    # 负例 5：重复认领同号 → 必须红
    rc = cmd_append_claim(argparse.Namespace(w=931, desc="重复", session="主会话", touches="x.py"),
                           path)
    if rc == 0:
        fails.append("负例5 重复认领必须判红")
    # 正例 4（W1480）：--dry-run 认领 → rc=0 且零写盘（行数不变）
    _n_before = len(read_ledger(path))
    rc = cmd_append_claim(argparse.Namespace(w=999, desc="干跑批", session="自测",
                                             touches="x.py", dry_run=True),
                           path)
    _n_after = len(read_ledger(path))
    if rc != 0 or _n_after != _n_before:
        fails.append("正例4 append-claim 干跑必须 rc=0 且零写盘（W1480 根修回归）")

    print()
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    # 用例数动态统计（禁硬编码——W1042：硬编码汇总数会在加用例后失同步，
    # 「3 正例」实为 7 是典型形态）⇒ 从自身源码数「正例/负例」失败消息条数。
    _src = inspect.getsource(inspect.getmodule(_self_test))
    _pos = len(re.findall(r'fails\.append\("正例', _src))
    _neg = len(re.findall(r'fails\.append\("负例', _src))
    print("自测通过：%d 条正例断言绿 + %d 条负例断言红 + git 反填纯函数 3 例（判据可证伪）"
          % (_pos, _neg))

def _st_slide_before_claim(fails):
    """自测组 4（W1525）：认领插行前自动腾窗——满窗认领先迁最老行、窗口内零动作、dry-run 零写盘。"""
    import archive_ledger_rows as _alr
    from utils import gate_common as _gc
    _lw = _gc.LEDGER_WINDOW  # W1544：窗随 gate_common（归档退役 60→200）·自测动态构造
    _w_new = 900 + _lw + 10  # 认领号须大于样本最大号（避免同号重复被拒）
    td = tempfile.mkdtemp(prefix="w1525_slide_")
    _closed = "| W%d | 行%d | h | v | **已收官**（h） | s | t |"
    # 形态一：59 行（+1 认领 = 60 恰达标）⇒ 不迁移、不建归档
    sp1 = os.path.join(td, "l1.md")
    rows1 = [_closed % (900 + i, 900 + i) for i in range(_lw - 1)]
    with open(sp1, "w", encoding="utf-8", newline="") as f:
        f.write("# 台账样本\n\n" + "\n".join(rows1) + "\n")
    ap1 = os.path.splitext(sp1)[0] + "-ARCHIVE.md"
    if slide_window_before_claim(sp1) != 0 or os.path.exists(ap1):
        fails.append("正例5 窗口内认领不应触发迁移")
    # 形态二：60 行满窗 ⇒ 先迁最老行（W900）再认领 ⇒ 认领后正本恰回窗口 60 行
    sp2 = os.path.join(td, "l2.md")
    with open(sp2, "w", encoding="utf-8", newline="") as f:
        f.write("# 台账样本\n\n" + "\n".join(rows1 + [_closed % (900 + _lw - 1, 900 + _lw - 1)]) + "\n")
    ap2 = os.path.splitext(sp2)[0] + "-ARCHIVE.md"
    if slide_window_before_claim(sp2) != 0:
        fails.append("正例6 满窗认领前腾窗应成功")
    elif sum(1 for ln in read_ledger(sp2) if _alr.ROW_RE.match(ln)) != _lw - 1 \
            or "| W900 " not in open(ap2, encoding="utf-8", newline="").read() \
            or "| W900 " in "\n".join(read_ledger(sp2)):
        fails.append("正例6 满窗认领前应迁最老行 W900 入归档")
    if cmd_append_claim(argparse.Namespace(w=_w_new, desc="腾窗后认领", session="自测",
                                          touches="x.py", dry_run=False), sp2) != 0:
        fails.append("正例7 腾窗后认领应成功")
    else:
        rows_final = [ln for ln in read_ledger(sp2) if _alr.ROW_RE.match(ln)]
        if len(rows_final) != _lw or not any(ln.startswith("| W%d " % _w_new) for ln in rows_final):
            fails.append("正例7 认领后正本应恰 60 行且含 W960")
    # 形态三：满窗 dry-run 认领 ⇒ 零写盘（腾窗是写盘副作用 ⇒ 必须在 dry 闸之后）
    sp3 = os.path.join(td, "l3.md")
    with open(sp3, "w", encoding="utf-8", newline="") as f:
        f.write("# 台账样本\n\n" + "\n".join(rows1 + [_closed % (900 + _lw - 1, 900 + _lw - 1)]) + "\n")
    _n_before = len(read_ledger(sp3))
    if cmd_append_claim(argparse.Namespace(w=_w_new, desc="干跑批", session="自测",
                                          touches="x.py", dry_run=True), sp3) != 0:
        fails.append("正例8 满窗 dry-run 认领应成功")
    elif len(read_ledger(sp3)) != _n_before:
        fails.append("负例6 dry-run 满窗认领不得写盘（含腾窗）")


def _self_test() -> int:
    """自测：正例必绿 + 负例必红（负例红不了 ⇒ 判据无效，不算通过）。"""
    fails = []
    tmpdir = tempfile.mkdtemp(prefix="w931_backfill_")
    sample = (
        "# 台账样本\n\n"
        "| W930 | 布局批 | —（待回填） | —（待回填） | 在途（认领·未收官） | 主会话 | a.py · b.md |\n"
        "| W929 | 素材批 | —（待回填） | —（待回填） | 在途（认领·未收官） | 主会话 | c.py |\n"
        "| W932 | 工具批 | —（待回填） | —（待回填） | 在途（认领·未收官） | 主会话 | e.py |\n"
    )
    path = os.path.join(tmpdir, "ledger.md")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(sample)

    _st_backfill_basic(path, fails)
    _st_compose_git_status(fails)
    _st_from_git_precedence(path, fails)
    _st_slide_before_claim(fails)
    # W1155（深度审计 #1）：原实现无条件 return 0 ⇒ 自测负例全红仍 SELFTEST_RC=0
    # ⇒ 唯一自测永远绿·判据回归零报警。改按 fails 判（负样本命中即 1）。
    if fails:
        for f in fails:
            print("FAIL  " + f)
        print("---- ledger_backfill self-test：%d FAIL ----" % len(fails))
        return 1
    print("---- ledger_backfill self-test：0 FAIL ----")
    return 0


def clear_pending_hash_marker(cells, changes):
    """hash 列被回填时，清掉状态列里的「hash 待下批反填」占位标记（W1449·纯函数）。

    背景：W1447 起收官链把状态直接翻「**已收官**（hash 待下批反填）」；下一批 backfill
    填了 hash 却没清这句 ⇒ 台账出现「hash 已填 / 文字仍说待填」的自相矛盾。
    **不改终态结论**（W1289「只动 hash 列」的本意是防覆盖人写的收官证据；本函数只清理
    机器自己写的占位短句）。返回清理处数。
    """
    if not any(n == 'hash' for n, _i, _v in changes):
        return 0
    n = 0
    for i, c in enumerate(cells):
        if 'hash 待下批反填' in c:
            cells[i] = c.replace('hash 待下批反填', 'git 反填')
            n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description="台账登记行独占回填工具（W931 判据 B）")
    ap.add_argument("--w", type=int, default=0, help="W 号（如 931）")
    ap.add_argument("--hash", default=None, help="回填：提交 hash 列")
    ap.add_argument("--cascade", default=None, help="回填：级联 hash 列")
    ap.add_argument("--status", default=None, help="回填：状态列（须以「已收官/已闭环」开头才算收官）")
    ap.add_argument("--from-git", action="store_true",
                    help="P-43-01：状态/hash 由 git 反填（读该 W 号的 type(w###): 批次标签提交·"
                         "自动生成「已收官（首笔hash·git 反填·共 N 笔）」）；显式 --hash/--status 可覆盖")
    ap.add_argument("--touches", default=None, help="回填：touches 列")
    ap.add_argument("--expect", default=None, help="基线指纹断言：与当前行指纹不符则拒绝改写")
    ap.add_argument("--verify", default=None, help="提交前复核：当前行指纹是否等于给定值")
    ap.add_argument("--dry-run", action="store_true", help="只演练不写盘")
    ap.add_argument("--append-claim", action="store_true", help="追加认领行（纯追加）")
    ap.add_argument("--desc", default="", help="--append-claim 的描述")
    ap.add_argument("--session", default="", help="--append-claim 的认领会话")
    ap.add_argument("--strip-stale-status-tokens", action="store_true",
                    help="W1531：已收官行状态列滤除认领模板固定字样（认领/未收官·幂等清洗）")
    ap.add_argument("--ledger", default=LEDGER, help="台账路径（默认仓内）")
    ap.add_argument("--self-test", action="store_true", help="自测")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    if args.append_claim:
        rc_app = cmd_append_claim(args, args.ledger)
        if rc_app == 0:
            # Phase 2 绕行检测双保险①（方案 §5.3·W1589）：认领后必须已有同号
            # claimed 事件——未登记即红并指向 tx_reserve。
            import tx_reserve as _tx
            _tx.assert_claimed_event(args.w)
        return rc_app
    if args.strip_stale_status_tokens:
        return cmd_strip_stale(args, args.ledger)
    if not args.w:
        print("FAIL  需要 --w <W 号>")
        return 1
    return cmd_backfill(args, args.ledger)


if __name__ == "__main__":
    raise SystemExit(main())
