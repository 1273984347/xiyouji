#!/usr/bin/env python3
"""ci_sim.py — CI 侧预演工具（W894·用户批准根修的配套工具）

## 为什么存在

多 Agent 共享同一工作树时，**本地门禁红 ≠ CI 门禁红**：

- 本地工作树里可能有并行批的**未落库件**（未跟踪）⇒ 旧口径的门禁（实算扫物理工作树）
  会判红「盘上多 N 项」；
- 而 CI 是**干净检出**（无那些未落库件）⇒ CI 侧其实绿。

于是「本地红 / CI 绿」只能靠**在干净检出里实测**来判定——手工做要一串命令（建 worktree →
跑若干门禁 → 删 worktree），极易漏跑或忘删。本工具把这条链固化为**一条命令**。

## 用法

```bash
py -3 scripts/ci_sim.py                 # 对 HEAD 做关键门禁预演（默认）
py -3 scripts/ci_sim.py --ref <commit>  # 预演指定提交
py -3 scripts/ci_sim.py --full          # 追加全量 verify_delivery --scope full（慢）
py -3 scripts/ci_sim.py --keep          # 保留临时 worktree（调试用·需手动清理）
py -3 scripts/ci_sim.py --ci-steps      # 先复现 CI 前置步骤序列（重生成 → 探针现跑 → 还原 → 干净断言）再跑门禁（W1287）
```

## 只读保证

本工具**不改主工作树任何文件**：只在系统临时目录建 `git worktree`（detached），在其中
跑门禁，结束后 `git worktree remove --force` 清理。门禁在干净检出里若产生缓存类副产物
（如 `scripts/output/*.json` 增量缓存），只落在临时 worktree 内，随清理一并消失。

## 探针缓存注入（W1385）

两口径 SVG 探针的 W1301 跨 run 缓存（`scripts/output/_svg_probe_cache_{graphic,body}.json`）
是 **gitignore 本地件** ⇒ 新建 worktree 天然空缓存 ⇒ ci_sim 每次付全量采集（graphic
scope-all 最重）。W1385 起：worktree 建好后把主树热缓存**拷入** worktree 再跑探针。

注入是**纯加速**：W1301 缓存键 = 页内容 sha + 探针脚本 sha + 口径元数据（阈值/底色口径/
扫描面/状态集/工具开关），任一不匹配 ⇒ 探针自动回落全量重采（fail-closed 在探针自身）⇒
注入只可能加速、不可能改变判定。缓存文件不入库、也不进干净断言——
`git ls-files --others --exclude-standard` 按 .gitignore 排除该文件族（E-308 判据面不变）。

"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

sys.path.insert(0, HERE)
from utils import gate_common as _gc  # noqa: E402 — 宿主运行态判据单一事实源（W1408）

# (标签, 命令模板) —— {py} = 解释器前缀，{root} = worktree 根
GATES = [
    ("stats 对账", "{py} scripts/stats.py --check"),
    ("文档口径体检(第31槽)", "{py} scripts/check_doc_sync.py --check"),
    ("索引健康(第17槽)", "{py} scripts/check_index_health.py"),
    ("计划方案合规(第48槽)", "{py} scripts/check_plan_template.py --gate"),
    ("跨行改写(W1014建)", "{py} scripts/check_cross_line_rewrite.py --gate"),
    ("CSP 零漂移", "{py} scripts/generate_csp.py --check"),
    ("全仓链接", "{py} scripts/lint_links_rs/build.py --run --dir ."),
    ("交互绑定(W908建)", "{py} scripts/check_interaction_binding.py --gate"),
    ("页准入(W916建)", "{py} scripts/check_page_admission.py --gate"),
    ("DB schema(W917建)", "{py} scripts/check_db_schema.py --gate"),
    ("副本链对账(W920建)", "{py} scripts/check_data_copy_chain.py --gate"),
    ("占位符哈希载体(第71槽)", "{py} scripts/check_placeholder_hash_carrier.py --gate"),
    ("LFS 文本纯净性(W1214建)", "{py} scripts/check_lfs_text_purity.py --gate"),
    ("分析包同步(W1230接·P3#24)", "{py} scripts/package_analysis_sync.py --check"),
    ("搜索语料同步(W1316建)", "{py} scripts/sync_search_corpus.py --check"),
]

# CI 前置步骤序列（W1287·复现 CI workflow 的真实动作顺序）
# W1409：真实 CI 的探针缓存走 actions/cache 增量键（`svg-probe-v2-<probe_sha>-<run_id>`
#   + restore-keys 前缀取最近一份）——本仿真不模拟 cache 服务，而是直接把主树热缓存
#   拷进 worktree（`_inject_probe_caches`），等价于「restore 命中」这一分支；
#   探针侧的页级 sha 校验不变，故仿真仍能验证「命中即跳过、未命中即全采」的正确性链。
CI_STEPS = [
    ("CI: 重生成输出数据", "{py} scripts/run_all.py"),
    # W1295：真实 CI 已把两口径合并为**单 step 内 bash 并行**（`&` + `wait`）⇒ 墙钟省 ≈5m43s；
    # 本仿真保留**串行等价**（Windows 本地无 POSIX `&`/`wait`）⇒ 仿真验证的是「两口径产物
    # 与 page_sha 覆盖」这条**正确性链**（第 80 槽 fail-closed 依赖它）·加速形态属 CI 墙钟面·不入仿真。
    ("CI: graphic 口径探针现跑（串行等价·真实 CI 为并行）", "{nodepath} node scripts/svg_text_contrast_probe.js --bg-mode graphic --scope all --out scripts/output/svg_text_contrast_graphic_report.json"),
    ("CI: body 口径探针现跑", "{nodepath} node scripts/svg_text_contrast_probe.js --bg-mode body --scope data,en --out scripts/output/svg_text_contrast_report.json"),
    ("CI: 还原探针产物", "git checkout -- scripts/output/svg_text_contrast_graphic_report.json scripts/output/svg_text_contrast_report.json"),
]


def _node_path() -> str:
    """W1478：返回空串（废除 `set "NODE_PATH=..." &&` shell 前缀）。

    NODE_PATH 改由 `_run` 的 env 注入——不再需要命令串里拼 shell 语法，
    因此 `shell=True` 可撤（移植创界山门禁纪律 A4）。
    """
    return ""


# W1385：SVG 探针跨 run 缓存注入——把主树热缓存带进干净检出（病根与 fail-closed 语义见模块头）。
PROBE_CACHE_FILES = ("_svg_probe_cache_graphic.json", "_svg_probe_cache_body.json")


def _inject_probe_caches(wt: str, root: str | None = None) -> list:
    """把主树的探针增量缓存拷进 worktree scripts/output/（缺失即跳过·纯加速零语义改动）。

    返回实际拷贝的文件名列表（供 main 打印与单测断言）。root 参数仅供单测注入，
    生产路径恒为主工作树 ROOT。
    """
    src_root = root if root is not None else ROOT
    copied = []
    for name in PROBE_CACHE_FILES:
        src = os.path.join(src_root, "scripts", "output", name)
        if not os.path.isfile(src):
            continue  # 主树无缓存（首次运行/已被清）⇒ 探针全采，等价旧行为
        dst_dir = os.path.join(wt, "scripts", "output")
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copyfile(src, os.path.join(dst_dir, name))
        copied.append(name)
    return copied


# 推前闸门项（W1287·把「一批 = 一轮 CI」从纪律变机器约束）
PUSH_GATE_ITEMS = [
    ("闸门: 推送笔数(单笔或连续批次积压)", "__UNPUSHED__"),
    ("闸门: 本批已推笔数告警", "__BATCHCOUNT__"),
    ("闸门: 主工作树干净(含未跟踪)", "__CLEAN_MAIN__"),
]

# 快档关键槽位（推前约 2 分钟；完整档再加 CI 步骤序列 + 全量门禁）
FAST_GATES = [
    ("文档口径体检(第31槽)", "{py} scripts/check_doc_sync.py --check"),
    ("图表内容完备度(第82槽)", "{py} scripts/check_chart_content_completeness.py"),
    ("SVG 标签裁切(第83槽)", "{py} scripts/check_chart_label_clipping.py"),
    ("SVG 文字对比度(第80槽·探针新鲜度)", "{py} scripts/check_svg_text_contrast.py"),
    ("reader/RSS 新鲜度(第73槽·W1531 补——W1530 实证 rss 漏件溜过快档)", "{py} scripts/check_reader_rss_fresh.py --gate"),
    ("CSP 零漂移", "{py} scripts/generate_csp.py --check"),
]


def _py() -> str:
    """解释器前缀：Windows 用 py -3（仓内约定），其余用 python3。"""
    if os.name == "nt":
        return "py -3"
    return "python3"


def _assert_clean_worktree(wt: str) -> tuple[int, str]:
    """CI 侧产物面断言：worktree 内有未提交/未还原的差异即红（W1287·E-308 机器化）。"""
    # 内容级判定（git diff 已按 .gitattributes 做 EOL 归一）⇒ 行尾差异不误伤，
    # 而「入库文件内容真被改动且未还原」判红（W1287·E-308 机器化）。
    # 内容级判定（git diff 已按 .gitattributes 做 EOL 归一）⇒ 行尾差异不误伤；
    # 并上未跟踪文件（git diff 不覆盖 untracked ⇒ 否则 CI 步骤新建的产物会漏检）。
    # W1408：未跟踪面**排除宿主/工具运行态目录**（顶层点号目录·删了下次会话即重建）——
    # 否则每次推送都被「宿主会话目录存在」判红（实证：W1408 推送首轮被此项拦下）。
    d = subprocess.run(["git", "-c", "core.quotePath=false", "-C", wt, "diff", "--name-only"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    u = subprocess.run(["git", "-c", "core.quotePath=false", "-C", wt, "ls-files", "--others", "--exclude-standard"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    untracked = [ln for ln in (u.stdout or "").splitlines()
                 if ln.strip() and not _gc.is_host_state_path(ln.strip())]
    dirty = [ln for ln in (d.stdout or "").splitlines() if ln.strip()] + untracked
    if not dirty:
        return 0, "入库文件与未跟踪文件均无改动（宿主运行态目录不计）"
    return 1, "入库/未跟踪文件被改动且未还原：%s" % " | ".join(dirty[:6])


def _changelog_batches() -> set:
    """CHANGELOG 中已立段的批次号集合（段标题形态：`### W####（` 或 `### vX（…）：W####（`）。"""
    p = os.path.join(ROOT, "CHANGELOG.md")
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            txt = f.read()
    except OSError:
        return set()
    return {"W" + m for m in re.findall(r"(?m)^###\s+(?:v[\d.]+（[^）]*）：)?W(\d+)（", txt)}


def _unpushed_commits() -> tuple[int, str]:
    """推送笔数判据（W1287 立「一次推送只带 1 笔」·W1363 放宽为「单笔或连续批次积压」）。

    为什么放宽（W1363 实证）：origin/main 停在 W1340，本地积压 45 笔（14 批历史 + 本会话
    10 批）。原判据的**原意**是「同一批的修复笔不得拆成多轮 CI」，而非「历史积压也要逐笔」；
    逐笔推需 45 轮 CI ≈ 60 分钟，与判据原意无关。故改为：
      n ≤ 1 ⇒ 单笔模式直接通过；
      n > 1 ⇒ 必须同时满足 ①每笔可解析 W 号 ②W 号时间序单调不减（禁回插旧批）
              ③每个 W 号在 CHANGELOG 有独立段（批次可追溯）⇒ 视为「连续批次积压」放行。
    任一条不满足 ⇒ 仍按原判据拒绝。
    """
    p = subprocess.run(["git", "-C", ROOT, "log", "--reverse", "--format=%s", "origin/main..HEAD"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    subjects = [ln for ln in (p.stdout or "").splitlines() if ln.strip()]
    n = len(subjects)
    if n <= 1:
        return 0, "未推送提交数=%d（单笔模式）" % n
    wnums = []
    for s in subjects:
        m = re.search(r"[Ww](\d{3,4})", s)
        if not m:
            return 1, "未推送提交数=%d·但有一笔缺 W 号：%s" % (n, s[:48])
        wnums.append(int(m.group(1)))
    if wnums != sorted(wnums):
        return 1, "未推送提交数=%d·W 号非单调（%s）⇒ 禁回插旧批" % (
            n, "/".join("W%d" % w for w in wnums[:8]))
    missing = sorted({w for w in wnums if ("W%d" % w) not in _changelog_batches()})
    if missing:
        return 1, "未推送提交数=%d·批次缺 CHANGELOG 段：%s ⇒ 先补段再推" % (
            n, "/".join("W%d" % w for w in missing[:8]))
    return 0, "未推送提交数=%d（积压模式·%d 个批次均有 CHANGELOG 段·W%d→W%d）" % (
        n, len(set(wnums)), wnums[0], wnums[-1])


_BATCH_RE = re.compile(r"[Ww](\d{4})")


def _extract_batch(subject: str) -> str:
    """从提交标题提取批次号并规范为 `W####`（大小写不敏感）。

    W1366 根修：仓内提交标题的批次号主体是**小写** `w####`（`fix(w1365): …`），
    旧 hook 用 `grep -oE 'W[0-9]{4}'` 只认大写 ⇒ batch 恒为空 ⇒
    「本批已推笔数」判据恒静默恒绿（声明≠落地·铁律 E1）。
    """
    m = _BATCH_RE.search(subject or "")
    return ("W" + m.group(1)) if m else ""


def _count_batch_subjects(subjects: list, batch: str) -> int:
    """统计标题列表中属于该批的笔数（大小写不敏感）。

    纯函数：单测注入标题列表即可测，不依赖 `git log -n 40` 窗口内容
    （窗口随提交滚动老化 ⇒ 依赖它的测试必然腐坏）。
    """
    if not batch:
        return 0
    key = batch.lower()
    return sum(1 for s in subjects if key in s.lower())


def _batch_pushed_count(batch: str, subjects: list | None = None) -> tuple[int, int, str]:
    """本批已推送的提交数（按 subject 里的 W 号计数）——用于告警「轮数已被放大」。

    返回 (rc, n, msg)：rc=1 ⇒ 「统计不可用」（批次号解析不出 ⇒ fail closed，
    不静默当 0 放行·W1366）；batch 传空时用 HEAD 标题兜底提取，显式值优先。
    """
    if subjects is None:
        p = subprocess.run(["git", "-C", ROOT, "log", "--format=%s", "-n", "40"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        subjects = (p.stdout or "").splitlines()
    key = batch or _extract_batch(subjects[0] if subjects else "")
    if not key:
        return 1, 0, "本批已推送提交数=未统计（提交标题未含 W 号·判据不可用）"
    n = _count_batch_subjects(subjects, key)
    return 0, n, ("本批已推送提交数=%d（batch=%s）" % (n, key))


def _run(cmd: str, cwd: str) -> tuple[int, str]:
    """argv 直调（**W1478 移植创界山门禁纪律 A4**：不用 shell 包装·退出码直取子进程）。

    原 `subprocess.run(cmd, shell=True)` 为了 Windows `set "NODE_PATH=..." &&` 前缀 ——
    那层 shell 包装会吞退出码/受 shell 解析影响（A4 禁例）。现在 NODE_PATH 由 env 注入，
    `shlex.split(cmd, posix=False)` 拆 argv、`shell=False` 直调、returncode 原样直取。
    `posix=False` 保留 Windows 反斜杠路径不被当转义。
    """
    try:
        env = dict(os.environ)
        env["NODE_PATH"] = os.path.join(ROOT, "scripts", "node_modules")
        argv = shlex.split(cmd, posix=False)
        p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=1800)
        return p.returncode, ((p.stdout or "") + (p.stderr or ""))
    except subprocess.TimeoutExpired:
        return 99, "超时（1800s）"


def _add_worktree(wt: str, ref: str, attempts: int = 3) -> tuple[int, str]:
    """建临时 worktree（W1593：并发期有界退避重试）。

    W1530 实证：多进程并发 `git worktree add` 会瞬态抢 `.git/worktrees` 管理面
    （rc=128 / Windows Permission denied）。mutation_lab 侧已有退避重试；收官链 DAG 化
    后本步（gate 内）与 mutation 并行——两者都操作同一仓库的 worktree 管理面 ⇒ 本步
    同样加有界退避（3 次·1.5s 递增）；失败仍返回非 0（语义与旧实现一致）。
    半成品目录先 `worktree remove --force` + 清理再重试（同 mutation_lab 口径）。
    """
    last = ""
    for i in range(max(1, attempts)):
        r = subprocess.run(["git", "-c", "core.autocrlf=false", "-C", ROOT,
                            "worktree", "add", "--detach", wt, ref],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0:
            return 0, ""
        last = (r.stderr or r.stdout or "").strip()
        if os.path.exists(wt):
            subprocess.run(["git", "-C", ROOT, "worktree", "remove", "--force", wt],
                           capture_output=True, text=True)
            shutil.rmtree(wt, ignore_errors=True)
        if i < attempts - 1:
            time.sleep(1.5 * (i + 1))
    return 1, last


def _cleanup_worktree(wt: str, tmp: str, keep: bool) -> None:
    """收尾：保留或移除临时 worktree（拆出仅为压 main() 的分支数·行为不变）。"""
    if keep:
        print("（--keep：保留 worktree 于 %s，手动清理：git worktree remove --force %s）" % (wt, wt))
        return
    subprocess.run(["git", "-C", ROOT, "worktree", "remove", "--force", wt],
                   capture_output=True, text=True)
    shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="CI 侧预演（worktree 干净检出跑关键门禁）")
    ap.add_argument("--ref", default="HEAD", help="预演目标（默认 HEAD）")
    ap.add_argument("--full", action="store_true", help="追加全量 verify_delivery --scope full")
    ap.add_argument("--keep", action="store_true", help="保留临时 worktree（调试用）")
    ap.add_argument("--ci-steps", action="store_true",
                    help="先复现 CI 的前置步骤序列（重生成产物 → 探针现跑 → 还原 → 干净断言）再跑门禁（W1287）")
    ap.add_argument("--push-gate", action="store_true",
                    help="推前闸门：推送笔数（单笔 / 连续批次积压·W1363 放宽）·工作树干净（含未跟踪）·关键槽位绿（W1287）")
    ap.add_argument("--fast", action="store_true", help="闸门快档（仅工作树/提交数/关键槽位·约 2 分钟）")
    ap.add_argument("--batch", default="", help="批次号（W###）·用于统计本批已推送笔数并告警")
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="ci_sim_")
    wt = os.path.join(tmp, "wt")
    print("== CI 侧预演 ==")
    print("目标：%s    worktree：%s" % (args.ref, wt))

    add_rc, add_msg = _add_worktree(wt, args.ref)
    if add_rc != 0:
        print("建 worktree 失败：%s" % add_msg)
        shutil.rmtree(tmp, ignore_errors=True)
        return 2

    # W1385：主树探针热缓存注入（两口径探针在干净检出里不再从零全采）。
    injected = _inject_probe_caches(wt)
    if injected:
        print("缓存注入：%s（W1301 键含页 sha+探针 sha+口径·不匹配探针自动全采）" % "、".join(injected))

    results = []
    try:
        gates = list(GATES)
        if args.push_gate:
            # 快档 = 闸门项 + 关键槽位（约 2 分钟）；完整档 = + CI 步骤序列 + 全量门禁
            base = FAST_GATES if args.fast else gates
            gates = PUSH_GATE_ITEMS + base
            if args.ci_steps or not args.fast:
                gates = CI_STEPS + [("CI: 工作树干净断言", "__CLEAN__")] + gates
        elif args.ci_steps:
            gates = CI_STEPS + [("CI: 工作树干净断言", "__CLEAN__")] + gates
        if args.full:
            gates.append(("全量交付门禁", "{py} scripts/verify_delivery.py --scope full"))
        for label, tmpl in gates:
            if tmpl == "__CLEAN__":
                rc, out = _assert_clean_worktree(wt)
            elif tmpl == "__CLEAN_MAIN__":
                rc, out = _assert_clean_worktree(ROOT)
            elif tmpl == "__UNPUSHED__":
                rc, out = _unpushed_commits()
            elif tmpl == "__BATCHCOUNT__":
                rc, n, msg = _batch_pushed_count(args.batch)
                out = msg + ("　⇒ 告警：本批已推多笔 ⇒ CI 轮数被放大，后续批次须合并推送"
                             if n >= 2 else "")
            else:
                cmd = tmpl.format(py=_py(), root=wt, nodepath=_node_path())
                rc, out = _run(cmd, wt)
            tail = ""
            for ln in reversed(out.strip().split("\n")):
                if ln.strip():
                    tail = ln.strip()
                    break
            results.append((label, rc, tail))
            print("%-28s %s  %s" % (label, "PASS" if rc == 0 else "FAIL(%d)" % rc, tail[:120]))
    finally:
        _cleanup_worktree(wt, tmp, args.keep)

    failed = [r for r in results if r[1] != 0]
    print("---- CI 侧预演：%d 项，PASS %d，FAIL %d ----" % (len(results), len(results) - len(failed), len(failed)))
    if failed:
        print("失败项：%s" % "、".join(r[0] for r in failed))
        print("提示：本地红而此处绿 = 本地工作树含他方未落库件（本地红/CI 绿分歧族）；"
              "两处都红 = 真问题，须修到此处也绿。")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
