#!/usr/bin/env python3
"""判据变异测试台（X-3）。默认只统计覆盖率，不动任何文件。

核心命题：门禁的 self-test 只证明「脚本能跑且对已知样例判对」，不证明「能抓到被注入的缺陷」。
只有「往受检对象里注入一个真缺陷 → 门禁必须转红」才能证明判据有效。

三种模式：
  --coverage           列出全部门禁脚本，标记哪些已有变异规格（默认模式）
  --plan               对指定脚本做启发式扫描，打印可注入点（阈值/返回/断言），只读
  --apply --worktree X 在给定工作树副本里执行规格（必须显式给 --worktree，绝不在主工作树执行）
  --apply [--jobs K]   W1530 杠杆 ③：不给 --worktree 时自建 K 个**一次性副本**并发跑（缺省 K=2-3
                       按核数·MUT_JOBS 覆盖），规格从共享队列取、跑完即删副本。一规格一副本是
                       硬约束：注入的缺陷对全树可见，同副本内并跑会互相串红（负对照尤其）。
                       `--profile` 另打逐规格耗时（定界数据·不改判定）。

规格字段 `node_deps`（W1380）：为 true 时把主库 `scripts/node_modules` 下的 playwright 两包拷进副本（gitignore 导致 worktree 不含它们，缺依赖会让门禁崩溃被误记判红）。\n\n规格字段 `timeout`（W1380）：门禁执行超时秒数（默认 300，浏览器全扫门禁可调大）。\n\n规格字段 `stage`（W1378）：为 true 时把注入后的文件 `git add` 进副本索引，用于验证读索引的判据（第 51 槽「提交范围」）；收尾 `git reset` 还原索引态。\n\n规格字段 `expect_marker`（W1376）：期望判红时必须由门禁自己打出的字样。缺它则「脚本崩了」
也会被当成「抓到缺陷」——`.js` 用错解释器就是典型（Python 解析 JS 必报错 ⇒ 假阳性）。

用法：
  py -3 .workbuddy/pending/checks/mutation_lab.py --coverage  # brand-ban 历史留痕（W1386 豁免登记）
  py -3 .workbuddy/pending/checks/mutation_lab.py --plan --script scripts/check_doc_sync.py  # brand-ban 历史留痕（W1386 豁免登记）
  py -3 .workbuddy/pending/checks/mutation_lab.py --apply --worktree .workbuddy/tmp/mut-01 --only MUT-001  # brand-ban 历史留痕（W1386 豁免登记）
"""
import argparse
import glob
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time

# W1585 F7 根修：K 副本基线 git 操作串行化（共享 `.git/objects` 对象写竞态，见 cmd_prepare 注）
_BASELINE_GIT_LOCK = threading.Lock()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils.gate_common import find_repo_root  # noqa: E402

ROOT = find_repo_root(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, "scripts", "output", "mutation-specs.json")


def _default_jobs():
    """一次性副本并发度（W1530 杠杆 ③）：缺省 3 副本（下限 2·上限 3）。

    定界实测（35 规格·本机 20 核）：串行 49.4s；K=2 39.3s / K=3 35.7s / K=4 36.6s / K=6 34.9s
    ——K≥3 就触底，因为副本开工耗时从 7.6s 涨到 11.2s（克隆是纯 IO），且每副本的文件面
    各自冷启缓存，规格合计随 K 反胀（39.8s → 62-67s）。再增副本只多占 1GB 磁盘不多省时，
    故上限取 3。`MUT_JOBS` 环境变量可覆盖（低配 CI 降到 2、验证面手动拉高）。
    """
    try:
        env = int(os.environ.get("MUT_JOBS", "").strip() or 0)
        if env > 0:
            return env
    except ValueError:
        pass
    return max(2, min(3, (os.cpu_count() or 4) // 4))


def load_specs(path=None):
    spec = path or SPEC
    if not os.path.exists(spec):
        return []
    with open(spec, encoding="utf-8") as fh:
        return json.load(fh).get("specs", [])


# W1400 自校准通道：规格里禁写「会随批次漂移的计数字面量」（MUT-014 实证——坑位每增一条
# 就要手改 find 片段一次，忘改则 find_not_matched，改错方向则规格恒绿但实际没注入缺陷）。
# 写法 `{{stats:KEY}}` / `{{stats:KEY-N}}`，执行期按 stats.json 现值解析。
RE_STATS_TOKEN = re.compile(r"\{\{stats:([A-Za-z0-9_]+)(?:-(\d+))?\}\}")
STATS_REL = os.path.join("scripts", "output", "stats.json")


def load_stats(base=None):
    """读 stats.json → 扁平 {键: 数值}。

    stats.json 的值是元数据对象（`{"value": N, "domain": ...}`），不是裸数字——
    不摊平会让 Token 解析出整个 dict 的字符串（W1400 实证）。
    """
    p = os.path.join(base or ROOT, STATS_REL)
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        try:
            raw = json.load(fh)
        except ValueError:
            return {}
    out = {}
    for k, v in (raw or {}).items():
        out[k] = v.get("value") if isinstance(v, dict) and "value" in v else v
    return out


def resolve_tokens(text, stats=None):
    """解析规格文本里的 `{{stats:KEY}}` / `{{stats:KEY-N}}`。

    fail-closed：键不存在或对非整数做减法一律抛错——Token 写错必须炸，
    绝不能留下字面量让 find 静默失配（那与「规格永绿」是同一类假绿）。
    """
    s = str(text)
    if "{{stats:" not in s:
        return s
    st = load_stats() if stats is None else stats

    def _sub(mo):
        key, dec = mo.group(1), mo.group(2)
        if key not in st:
            raise KeyError("规格 Token 引用了 stats.json 不存在的键：%s" % key)
        val = st[key]
        if dec:
            if not isinstance(val, int):
                raise TypeError("Token 减法要求整数键：%s=%r" % (key, val))
            val -= int(dec)
        return str(val)

    return RE_STATS_TOKEN.sub(_sub, s)


def all_gates():
    py = sorted(glob.glob(os.path.join(ROOT, "scripts", "check_*.py")))
    js = sorted(glob.glob(os.path.join(ROOT, "scripts", "check_*.js")))
    return [os.path.relpath(p, ROOT).replace("\\", "/") for p in py + js]


def cmd_coverage():
    specs = load_specs()
    gates = all_gates()
    covered = {}
    for s in specs:
        covered.setdefault(s["script"], []).append(s["id"])
    n_cov = len([g for g in gates if g in covered])
    print("gates=%d  covered=%d  uncovered=%d  coverage=%.1f%%"
          % (len(gates), n_cov, len(gates) - n_cov, 100.0 * n_cov / max(1, len(gates))))
    for g in gates:
        mark = ",".join(covered.get(g, [])) or "-"
        print("  %-52s %s" % (g, mark))
    print("\n未覆盖的门禁 = 未验证的 oracle。建议按历史 FAIL 频次从高到低补规格（见 aiops 报告 §6.2）。")
    return 0


def cmd_plan(script):
    p = os.path.join(ROOT, script)
    if not os.path.exists(p):
        print("FAIL 脚本不存在: %s" % script)
        return 2
    pats = [
        (r"^\s*(?:if|elif).*(?:>=|<=|==|!=|>|<)\s*\d+", "阈值/比较点：改 ±1 应触发判红"),
        (r"^\s*return\s+0\b", "成功返回点：改为 1 可测失败路径是否真被消费"),
        (r"fail_msg\s*=|rep\.fail\(", "失败上报点：确认上游是否真的把它当 FAIL"),
        (r"except\s+Exception", "异常吞没点：确认是否 fail-open"),
    ]
    hits = []
    with open(p, encoding="utf-8", errors="ignore") as fh:
        for lineno, line in enumerate(fh, 1):
            for rx, why in pats:
                if re.search(rx, line):
                    hits.append((lineno, why, line.strip()[:110]))
                    break
    print("%s  可注入点=%d" % (script, len(hits)))
    for lineno, why, raw in hits[:25]:
        print("  L%-4d %-34s %s" % (lineno, why, raw))
    if len(hits) > 25:
        print("  （其余 %d 处省略；仅打印前 25 处）" % (len(hits) - 25))
    return 0


def _ensure_node_deps(wt, script):
    """为 .js 门禁准备浏览器依赖（W1380）。

    根因：playwright 装在**主库** `scripts/node_modules/`（被 .gitignore 排除），
    git worktree 副本不含它 ⇒ 门禁 require('playwright') 抛错 ⇒ 被误记「判红成功」的假阳性。
    Node 从脚本所在目录向上找 node_modules，故只需把 playwright 两包拷进副本的
    `scripts/node_modules/`；幂等（已存在则跳过），只拷必需两包（19MB）不拷全量（34MB）。
    返回 (ok, detail)。
    """
    if not script.endswith(".js"):
        return True, ""
    src_root = os.path.join(ROOT, "scripts", "node_modules")
    dst_root = os.path.join(wt, "scripts", "node_modules")
    need = ("playwright", "playwright-core")
    missing = [d for d in need if not os.path.isdir(os.path.join(src_root, d))]
    if missing:
        return False, "主库缺 playwright 依赖：" + ",".join(missing)
    made = []
    for d in need:
        dst = os.path.join(dst_root, d)
        if os.path.isdir(dst):
            continue
        os.makedirs(dst_root, exist_ok=True)
        shutil.copytree(os.path.join(src_root, d), dst)
        made.append(d)
    return True, ("已拷入 " + ",".join(made)) if made else "已就绪"


def _git_in(wt, args):
    """在副本里跑一条 git 命令，返回 (rc, 输出)。"""
    r = subprocess.run(["git", "-C", wt] + list(args), capture_output=True,
                       text=True, encoding="utf-8", errors="ignore", timeout=120)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _inside(child, parent):
    """child 是否等于 parent 或位于其下（均取 realpath，防 ../ 与符号链接绕过）。"""
    c, p = os.path.realpath(child), os.path.realpath(parent)
    # 盘根形态（D://）经 rstrip 后为 D:，再拼分隔符才是 D://，否则 "D:" + "\\" 永远匹配不上
    p = p.rstrip("\\/") or p
    return c == p or c.startswith(p + os.sep)


def cmd_prepare(wt):
    """为变异测试准备副本基线（W1383）：刷新目录文档 → 全量暂存 → 提交基线提交。

    为什么放在测试台而不是收官链：收官链有「禁用 git add -A」的源码级锁（防代提他方件），
    而副本是独立临时仓库、全量暂存没有代提风险。把副本生命周期内聚到测试台，
    收官链只负责建 worktree 与清理，职责边界清晰。

    前置：调用方已建好 git worktree；本函数只在该目录内操作，绝不碰主树。
    """
    if not wt or not os.path.isdir(wt):
        print("FAIL --prepare 需要已存在的副本目录")
        return 2
    root_real = os.path.realpath(ROOT)
    wt_real = os.path.realpath(wt)
    if wt_real == root_real or _inside(root_real, wt_real):
        print("REFUSED --prepare 指向主工作树或其祖先")
        return 2
    # W1521：目录文档层退役——副本基线不再刷新 INDEX（镜像/差异由 apply 期同步面承担）。
    for args in (["git", "add", "-A"],
                 ["git", "commit", "--allow-empty", "--no-verify", "-qm", "baseline: mutation check"]):
        # W1392 根修：**空基线合法**。本批不改判据脚本时，副本与 HEAD 无差 ⇒ refresh 也不产生
        # 任何改动（W1391 修掉 tools-inventory 时间戳恒异后，副本首次真「干净」）⇒ 原 `git commit`
        # 报「nothing to commit」⇒ 整链在 mutation 步中止（W1392 实测）。基线提交的用途只是给
        # `check_pitfall_id_unique` 一个差分原点，**内容是否变化与它无关** ⇒ `--allow-empty`。
        # W1450 根修：副本共享主仓 `core.hooksPath=.githooks` ⇒ 基线 commit 会触发 pre-commit
        # （里面跑 verify full ≈4 分钟）⇒ 实测 120s 超时整链中止。基线是**测试台内部提交**
        # （不入主库·只给差分原点）⇒ `--no-verify` 正确，不是跳过门禁。
        # W1585 根修（F7·两批实证 W1584/W1585）：K 副本并发基线 commit 共享主仓
        # `.git/objects`，同内容 tree 对象并发写同一路径 ⇒ Windows Permission denied
        # ⇒ fail-closed（变异本体 ran=34 bad=0 仍 rc=1）。修=基线 git 操作进程内串行
        # （threading 锁）+ 对象写竞态有界重试——竞态窗口即消失，K 并发执行期不受影响。
        for attempt in range(3):
            with _BASELINE_GIT_LOCK:
                r = subprocess.run(args, cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180)
            if r.returncode == 0:
                break
            blob = r.stdout + r.stderr
            if attempt < 2 and ("Permission denied" in blob
                                or "failed to write commit object" in blob):
                time.sleep(1.5 * (attempt + 1))
                continue
            print("FAIL 副本基线命令失败 %s :: %s" % (args, blob.strip()[-300:]))
            return 1
    print("OK 副本基线就绪：%s" % wt)
    return 0


def _sync_targets_from_main(wt, wt_real, specs):
    """把主树现势覆盖进副本的 spec 目标面 + stats.json（锚点纪元对齐·W1385）。

    specs 的 find 锚由 test_mutation_specs 钉在主树工作树内容，而副本基线是 HEAD ⇒
    批次内推进活计数（如 pitfalls_total 429→430）时「锚点面（主树）」与
    「注入面（副本=HEAD）」必然分叉 ⇒ MUT-014 find_not_matched（W1385 实证）。
    同步集 = ① 全部 replace_text 的 target（锚点面）；② scripts/output/stats.json
    （C5b 对账的另一端——doc 标记与 stats 值必须同纪元，否则注入后「数字恰好一致」
    反而判绿）。副本随链清理、主树零接触；create_file 的目标本就不该存在，不在同步集。
    """
    synced = []
    seen = set()
    for s in specs:
        for m in s.get("mutations", []):
            t = m.get("target")
            if not t or m.get("type") == "create_file" or t in seen:
                continue
            seen.add(t)
            src = os.path.join(ROOT, t)
            dst = os.path.join(wt, t)
            if os.path.isfile(src) and os.path.isfile(dst) and _inside(dst, wt_real):
                shutil.copyfile(src, dst)
                synced.append(t)
    stats_rel = os.path.join("scripts", "output", "stats.json")
    stats_src = os.path.join(ROOT, stats_rel)
    stats_dst = os.path.join(wt, stats_rel)
    if os.path.isfile(stats_src) and os.path.isfile(stats_dst):
        shutil.copyfile(stats_src, stats_dst)
        if stats_rel not in synced:
            synced.append(stats_rel)
    return synced


def _collect_change_paths():
    """主树相对 HEAD 的差异面 ∪ 未跟踪面（--no-renames 防改名旧侧路径被折叠·W1520）。"""
    paths = set()
    for argv in (["ls-files", "--others", "--exclude-standard"],
                 ["diff", "--name-only", "--no-renames", "HEAD"]):
        out = subprocess.run(
            ["git", "-c", "core.quotepath=false"] + argv,
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=False,
        )
        if out.returncode == 0:
            paths.update(x.strip() for x in out.stdout.splitlines() if x.strip())
    return paths


def _prune_empty_parents(start, wt_real):
    """镜像删除后自下而上清掉变空的父目录（磁盘空目录会被第 45 槽 C1 判缺两件套）。"""
    parent = start
    while parent and os.path.realpath(parent) != wt_real and os.path.isdir(parent)             and not os.listdir(parent):
        os.rmdir(parent)
        parent = os.path.dirname(parent)


def _mirror_files(paths, wt, wt_real):
    """逐路径镜像：主树存在则覆盖复制进副本，主树不存在则删副本侧并清空父目录。"""
    synced, removed = [], 0
    for rel in sorted(paths):
        src = os.path.join(ROOT, rel)
        dst = os.path.join(wt, rel)
        if not _inside(dst, wt_real):
            continue
        if os.path.isfile(src):
            parent = os.path.dirname(dst)
            if parent and not os.path.isdir(parent):
                os.makedirs(parent, exist_ok=True)
            shutil.copyfile(src, dst)
            synced.append(rel)
        elif os.path.isfile(dst):
            os.remove(dst)
            removed += 1
            _prune_empty_parents(os.path.dirname(dst), wt_real)
    if removed:
        print("[apply] 副本镜像删除 %d 件（主树已删/改名旧侧·W1520）" % removed)
    return synced


def _mirror_git_index(wt, attempts=3):
    """副本工作树 → 副本 index（`git add -A`·W1524 根修替代 W1520 的 index 文件镜像）。

    W1520 的 index 文件镜像在「主树级联写了 CHANGELOG 但未暂存」时失效——副本索引被
    设成主树暂存态（CHANGELOG = 旧批 blob），归属判定落旧批 ⇒ MUT-023 green 控误红。
    根修 = 弃 index 镜像，改 `git add -A` 于副本内：副本索引 = 副本工作树 = 主树镜像内容，
    三态（index/worktree/HEAD 差异）自然同构。写的是副本自己的 index，不碰主树。

    W1530 分片并发实测出现过一次 rc=128（多副本共写共享 `.git/objects` 管理面的瞬态竞争）：
    退避重试 + **把 stderr 打全**（原先只报 rc 导致根因不可查·E-199 取证口径）。三次仍失败
    才降级为 WARN——后续规格若因此判红，由 `ran/bad` 汇总兜住（不静默放行）。
    """
    last = ""
    for i in range(attempts):
        r = subprocess.run(["git", "add", "-A"], cwd=wt, capture_output=True,
                           text=True, encoding="utf-8", errors="ignore", check=False)
        if r.returncode == 0:
            print("[apply] 副本索引重建（git add -A·索引 = 镜像后工作树·W1524 根修）")
            return True
        last = ((r.stdout or "") + (r.stderr or "")).strip()[-200:]
        if i < attempts - 1:
            time.sleep(1.5 * (i + 1))
    print("[apply] WARN 副本 git add -A 失败（rc=128 类·重试 %d 次）：%s ——索引口径门禁可能误红"
          % (attempts, last))
    return False


def _worktree_top_segment_w(wt):
    """副本 CHANGELOG 顶段 W 号（与 check_commit_scope 同一归属口径的轻量复算）。"""
    try:
        with open(os.path.join(wt, "CHANGELOG.md"), encoding="utf-8") as fh:
            head = fh.read(4000)
    except OSError:
        return ""
    m = re.search(r"^#{2,3}\s+(?:\[?v[0-9.]+\]?\s*[(（]?\s*)?W(\d+)", head, re.M)
    return m.group(1) if m else ""


def _mirror_spec_registration(wt):
    """副本暂存面补登记进副本 spec（等价收官链 sync 步·第 51 槽负对照前置态·W1520）。

    镜像索引后，副本暂存面（含删除侧/链生成产物）往往超出与副本同步的 spec 快照——主树里
    这由收官链 sync 步的「补登记」在 gate 前兜住，但 mutation 步排在 sync 之前 ⇒ 副本里
    第 51 槽会拿「未补登记的 spec」对全量暂存面判红，负对照 MUT-023 被误判红。此处等价
    模拟补登记；MUT-021 的「spec 外暂存必红」语义不受影响——它变异时新暂存的文件仍不在 rows。
    """
    staged = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--cached", "--name-only"],
        cwd=wt, capture_output=True, text=True, encoding="utf-8", check=False)
    if staged.returncode != 0 or not staged.stdout.strip():
        return
    seg = _worktree_top_segment_w(wt)
    spec_rel = "scripts/output/_w%s_spec.json" % seg if seg else ""
    spec_path = os.path.join(wt, spec_rel) if spec_rel else ""
    if not spec_rel or not os.path.isfile(spec_path):
        print("[apply] NOTE 补登记镜像跳过（副本无 %s）" % (spec_rel or "顶段 spec"))
        return
    try:
        with open(spec_path, encoding="utf-8") as fh:
            spec = json.load(fh)
        rows = spec.get("file_index_rows") or []
        have = set()
        for r in rows:
            m = re.match(r"\|\s*([^|]+?)\s*\|", str(r))
            if m:
                have.add(m.group(1).strip())
        extra = [x for x in staged.stdout.splitlines() if x.strip() and x.strip() not in have]
        if extra:
            spec["file_index_rows"] = list(rows) + [
                "| %s | %s | mutation-worktree 镜像补登记（等价收官链 sync 步） |" % (x, seg)
                for x in extra]
            with open(spec_path, "w", encoding="utf-8", newline="") as fh:
                json.dump(spec, fh, ensure_ascii=False, indent=2)
            print("[apply] 副本 spec 补登记 %d 件（暂存面对齐·等价 sync 步·W1520）" % len(extra))
    except (ValueError, OSError) as exc:
        print("[apply] WARN 补登记镜像失败：%s" % str(exc)[:160])


def _sync_changes_from_main(wt, wt_real):
    """把主树相对 HEAD 的**全部差异镜像**进副本（W1520 根修·扩自 W1403 的 _sync_untracked_from_main）。

    负对照类规格的目标是「登记型文档」（如 scripts/README.md 列出目录下工具），其判据要
    对照**树里是否存在被登记的文件**。副本基于 HEAD ⇒ 主树的未提交差异在副本里不成比例：

    - **只新增不同步删除/改名**：W1403 面向「纯新增批」够用；结构性搬迁批（R+D：脚本/
      文档迁移、目录出库）会同时改主树的登记型文档（INDEX/README 被 refresh 重生成且带
      未暂存修改）——副本里 HEAD 的旧登记文档 + 同步进来的新件 + HEAD 独有的旧件三者
      互相矛盾 ⇒ 门禁报漂移 ⇒ 负对照 MUT-020 被误判红（全量跑必现·单跑复现不出，因为
      单跑只同步该规格自己的 target，不带全批差异）。
    - **只镜像文件不镜像索引态**：第 45 槽 C3（gen 系「按 Git 索引收集」）与第 51 槽
      （暂存集 ⊆ spec 全集）对照的是**副本自己的 git 索引**——HEAD 索引里的旧件仍判
      「索引有·清单无」。
    三步解法：① 文件镜像（`--no-renames` 差异面 ∪ 未跟踪面·主树有则复制/无则删除+清空
    父目录）；② **索引镜像**（主树 index 文件直接复制为副本 index——共享对象库 ⇒
    staged blob 全部可达；写的是副本自己的 index 路径，不碰主树）；③ **补登记镜像**
    （副本暂存面 ∖ spec rows 逐件补行，等价主树 sync 步）。不镜像 .gitignore 件（others 已排除）。
    """
    synced = _mirror_files(_collect_change_paths(), wt, wt_real)
    if not _mirror_git_index(wt):
        return synced
    _mirror_spec_registration(wt)
    return synced
def _apply_one_mutation(wt, wt_real, spec_id, m, backups, results):
    """应用单条变异（原 cmd_apply 内层循环体·W1385 拆出·行为不变）。

    成功（含 create_file 就地写入）返回 True；失败已记 results 返回 False
    （调用方据此终止本规格后续变异，与原 break 语义一致）。
    """
    target = os.path.join(wt, m["target"])
    if not _inside(target, wt_real):
        results.append({"id": spec_id, "status": "target_outside_worktree", "target": m["target"]})
        return False
    # create_file 的目标**本就不该存在**，故存在性检查对它跳过（W1378）
    if m["type"] != "create_file" and not os.path.isfile(target):
        results.append({"id": spec_id, "status": "target_missing", "target": m["target"]})
        return False
    if m["type"] == "create_file":
        # W1378：新建文件（供「新增文件」类判据：提交范围/spec 反查、脚本覆盖、元信息块）
        # 目标原本不存在是常态；存在则视为 target_exists（避免覆盖既有文件）
        if os.path.exists(target):
            results.append({"id": spec_id, "status": "target_exists", "target": m["target"]})
            return False
        backups.setdefault(target, None)  # None ⇒ 收尾时删除
        try:
            content = resolve_tokens(m.get("content") or "", stats=load_stats(wt))
        except (KeyError, TypeError) as exc:
            results.append({"id": spec_id, "status": "token_unresolved", "target": m["target"],
                            "detail": str(exc)[:160]})
            return False
        with open(target, "w", encoding="utf-8", newline="") as fh:
            fh.write(content)
        return True
    with open(target, encoding="utf-8", errors="surrogateescape", newline="") as fh:
        text = fh.read()
    # W1400：find / replace 先过自校准 Token（stats 取值以副本为准，与目标文件同源）
    try:
        st = load_stats(wt)
        if isinstance(m, dict):
            m = dict(m)
            for k in ("find", "replace", "content"):
                if isinstance(m.get(k), str):
                    m[k] = resolve_tokens(m[k], stats=st)
    except (KeyError, TypeError) as exc:
        results.append({"id": spec_id, "status": "token_unresolved", "target": m.get("target"),
                        "detail": str(exc)[:160]})
        return False
    if m["type"] == "replace_text":
        if m["find"] not in text:
            results.append({"id": spec_id, "status": "find_not_matched", "target": m["target"]})
            return False
        new_text = text.replace(m["find"], m["replace"], 1)
    elif m["type"] == "delete_line":
        lines = text.split("\n")
        kept = [ln for ln in lines if m["find"] not in ln]
        if len(kept) == len(lines):
            results.append({"id": spec_id, "status": "find_not_matched", "target": m["target"]})
            return False
        new_text = "\n".join(kept)
    else:
        results.append({"id": spec_id, "status": "unsupported_type", "type": m["type"]})
        return False
    backups.setdefault(target, text)
    with open(target, "w", encoding="utf-8", newline="") as fh:
        fh.write(new_text)
    return True


def _run_gate_once(wt, gate, s, results):
    """跑一次门禁并记结果（ok / MISMATCH / red_without_marker·原 cmd_apply 门禁段拆出）。"""
    # gate 已拼过 wt 前缀，cwd 又是 wt ⇒ 必须传绝对路径，否则被拼两次、python 以 exit 2 退出，
    # 而 exit 2 会被当成「门禁判红」记成功（假 ok，2026-11-30 实测抓出）
    # W1376 根修：.js 门禁必须用 node 启动。原实现一律 sys.executable ⇒ Python 解析 JS
    # 必然 SyntaxError、退出码非零 ⇒ 被记成「门禁判红」的**假阳性**（规格会虚假通过）。
    exe = "node" if gate.endswith(".js") else sys.executable
    # W1380：.js 浏览器门禁需要 playwright——主库在 scripts/node_modules（gitignore），
    # 副本不含 ⇒ 拷入两包（幂等）。失败则记 deps_failed，绝不当成「判红成功」。
    if s.get("node_deps"):
        dep_ok, dep_msg = _ensure_node_deps(wt, s["script"])
        if not dep_ok:
            results.append({"id": s["id"], "status": "deps_failed", "detail": dep_msg[:200]})
            return
    # W1377：支持 spec.args —— 报告型门禁（如 check_folder_docs --gate）只有带参才 fail-closed，
    # 不带参跑出来的 rc 恒 0，规格会「通过」但根本没验判据。
    r = subprocess.run([exe, os.path.abspath(gate)] + list(s.get("args") or []), cwd=wt, capture_output=True,
                       text=True, encoding="utf-8", errors="ignore",
                       timeout=int(s.get("timeout") or 300))
    turned_red = r.returncode != 0
    expect_red = s.get("expect", "FAIL") == "FAIL"
    status = "ok" if turned_red == expect_red else "MISMATCH"
    # W1376：expect_marker —— 判红还必须**由判据自己**打出预期字样。
    # 否则「脚本崩了 / 解释器错 / 参数错」都会被当成「成功抓到缺陷」，规格形同虚设。
    mk = s.get("expect_marker") or ""
    if status == "ok" and expect_red and mk and mk not in (r.stdout or ""):
        status = "red_without_marker"
    results.append({"id": s["id"], "status": status,
                    "exit": r.returncode, "expect": s.get("expect"),
                    "turned_red": turned_red,
                    "marker": mk if mk else None})


def _restore_backups(wt, backups, staged):
    """还原全部被注入文件（create_file 的 None ⇒ 删除）并退回副本索引态（原 finally 体拆出）。"""
    for target, text in backups.items():
        try:
            if text is None:
                if os.path.exists(target):
                    os.unlink(target)
            else:
                with open(target, "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
        except OSError as exc:
            print("RESTORE_FAIL %s :: %s" % (target, exc))
    if staged:
        rc_r, out_r = _git_in(wt, ["reset", "--"] + staged)
        if rc_r != 0:
            print("UNSTAGE_FAIL %s :: %s" % (staged, out_r.strip()[:200]))
    if backups:
        print("restored %d file(s)" % len(backups))


def _apply_one_spec(wt, wt_real, s, results, timings=None):
    """注入单规格全部变异 → 按需 stage → 跑门禁（原 cmd_apply 每规格段·W1385 拆出·行为不变）。

    W1530：`timings` 为 dict 时记本规格墙钟秒（--profile 定界面·不改判定语义）。
    """
    _t0 = time.perf_counter()
    gate = os.path.join(wt, s["script"])
    if not os.path.isfile(gate):
        results.append({"id": s["id"], "status": "gate_missing", "gate": s["script"]})
        return
    backups = {}
    staged = []
    try:
        ok = True
        for m in s["mutations"]:
            if not _apply_one_mutation(wt, wt_real, s["id"], m, backups, results):
                ok = False
                break
        # W1378：spec.stage —— 把注入后的文件 `git add` 进副本索引，供读索引的判据（第 51 槽
        # 「提交范围」= 索引 ⊆ spec）验证。只在副本里做，finally 用 `git reset` 还原索引态。
        if ok and s.get("stage"):
            rels = [m["target"].replace("\\", "/") for m in s["mutations"]]
            rc_s, out_s = _git_in(wt, ["add", "--"] + rels)
            if rc_s != 0:
                results.append({"id": s["id"], "status": "stage_failed", "detail": out_s.strip()[:200]})
                ok = False
            else:
                staged = rels
        if ok:
            _run_gate_once(wt, gate, s, results)
    finally:
        _restore_backups(wt, backups, staged)
    if timings is not None:
        timings[s["id"]] = round(time.perf_counter() - _t0, 2)


def cmd_apply_sharded(jobs, spec_path, profile=False, only=""):
    """W1530 杠杆 ③：K 个**一次性副本**并发跑完整规格集（共享队列·跑完即删）。

    为什么必须一规格一副本（而不是在一个副本里并发）：注入的缺陷对**全树可见**，
    同副本内并跑会让 A 规格的缺陷把 B 规格的门禁判红——负对照（expect=PASS）尤其
    会被这种串扰误判成「判据失灵」。副本之间对象库共享、索引/工作树各自独立，
    所以并发成本只有克隆（实测 6.9s/副本）与磁盘（约 1GB/副本）。

    调度用共享队列（work-stealing）而非静态分桶：逐规格耗时跨两个数量级
    （实测 0.06s-7.6s），静态分桶会把最长链压在某一桶上，队列让空闲副本立刻取下一条。

    fail-closed 三面：① 副本建不起来/基线失败 ⇒ 该副本记 shard_error 且整链 rc≠0；
    ② 汇总 `ran != 规格数` ⇒ 分片漏跑判红（_report 的防假绿守卫）；
    ③ finally 必删副本并 prune——失败路径也不留 GB 级垃圾。
    """
    specs = [x for x in load_specs(spec_path) if not only or x["id"] == only]
    if not specs:
        print("FAIL 无规格可跑（mutation-specs.json 为空或 --only 未命中）")
        return 1
    k = max(1, min(int(jobs or 1), len(specs)))
    if k == 1:
        return _single_fallback(_copy_path(0), specs, profile)
    q = queue.Queue()
    for s in specs:
        q.put(s)
    results, timings, errors, locks = [], {}, [], threading.Lock()
    phases = {}
    paths = [_copy_path(i) for i in range(k)]
    threads = [
        threading.Thread(target=_shard_loop,
                         args=(i, paths[i], q, specs, results, timings, errors, locks, phases),
                         name="mut-s%d" % i)
        for i in range(k)
    ]
    t0 = time.perf_counter()
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    wall = time.perf_counter() - t0
    with locks:
        results = list(results)
        timings = dict(timings)
        errors = list(errors)
    print("[apply] 分片并发 jobs=%d 墙钟=%.1fs（副本一次性·队列取满即止）" % (k, wall))
    if phases:
        # 每副本两段：_setup = clone+基线+同步，_specs = 规格执行——分片收益饱和时根因在此
        print("[apply] 副本耗时 " + "  ".join("%s=%.1fs" % (key, phases[key]) for key in sorted(phases)))
    for e in errors:
        print("SHARD_ERROR %s" % e)
    _prune_worktrees()
    rc = _report(results, timings, profile, len(specs))
    return 1 if errors else rc


def _single_fallback(wt, specs, profile):
    """jobs=1 的单副本路径：仍由测试台自建自删（与分片模式共用守卫与汇总口径）。"""
    err = _shard_prepare(wt)
    if err:
        print("SHARD_ERROR %s" % err)
        return 1
    try:
        _sync_copy_to_main(wt, os.path.realpath(wt), specs)
        results, timings = _apply_specs(wt, os.path.realpath(wt), specs)
        return _report(results, timings, profile, len(specs))
    finally:
        _remove_copy(wt)
        _prune_worktrees()


def _copy_path(i):
    """副本目录：与仓库根同级的 `xiyouji-mut-s<i>`（在仓外·绝不落在主工作树内）。"""
    return os.path.abspath(os.path.join(ROOT, os.pardir, "xiyouji-mut-s%d" % i))


def _create_copy(wt, attempts=3):
    """建一次性副本（`git worktree add --detach <wt> HEAD`）。

    并发 add 会抢 `.git/worktrees` 管理面 ⇒ 失败按 2s 退避重试（不是绕过，是把
    「同时建 K 个副本」这一并发前提做实）。已存在的目录一律拒绝复用（防污染）。
    """
    if os.path.exists(wt):
        return "副本路径已存在，拒绝复用（防污染）：%s" % wt
    last = ""
    for i in range(attempts):
        r = subprocess.run(["git", "worktree", "add", "--detach", wt, "HEAD"], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8", errors="ignore",
                           timeout=1800)
        if r.returncode == 0:
            return ""
        last = ((r.stdout or "") + (r.stderr or "")).strip()[-200:]
        if not os.path.isdir(wt):  # add 失败可能留下半成品目录·重试前必须清干净
            continue
        rc2 = subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT,
                             capture_output=True, text=True, encoding="utf-8", errors="ignore",
                             timeout=900)
        if rc2.returncode != 0 and os.path.exists(wt):
            return "副本半成品无法清理：%s :: %s" % (wt, last)
        time.sleep(2.0 * (i + 1))
    return "建副本失败（重试 %d 次）：%s" % (attempts, last)


def _prune_worktrees():
    """回收 worktree 管理面（一次性·只在**所有副本删完后**调用）。

    W1530 根修：prune 会扫改 `.git/worktrees` 全局管理面，原先挂在每个副本的删除收尾里，
    与另两个仍存活的副本的 `git add -A` 并发 ⇒ 实测 rc=128 瞬态失败。收敂到编排尾部单次执行。
    """
    subprocess.run(["git", "worktree", "prune"], cwd=ROOT, capture_output=True,
                   text=True, encoding="utf-8", errors="ignore", timeout=300)


def _remove_copy(wt):
    """删副本（幂等·失败只报不抛，由调用方计入 SHARD_ERROR 可见面·不在此 prune）。"""
    if not os.path.exists(wt):
        return ""
    r = subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", errors="ignore",
                       timeout=900)
    if r.returncode != 0:
        return "副本清理失败（需手动 git worktree remove --force %s）：%s" % (wt, ((r.stdout or "") + (r.stderr or "")).strip()[-200:])
    return ""


def _shard_prepare(wt):
    """建副本 + 副本基线（返回错误文本·空串=成功）。W1536：失败路径必须删副本（防 GB 级残留）。"""
    err = _create_copy(wt)
    if err:
        return err
    if cmd_prepare(wt) != 0:
        rem = _remove_copy(wt)
        return "副本基线失败：%s%s" % (wt, ("（清理失败：%s）" % rem) if rem else "")
    return ""


def _shard_loop(idx, wt, q, specs, results, timings, errors, locks, phases=None):
    """一个副本的一生：建副本 → 同步主树现势 → 从队列取规格串行跑 → 取空即删副本。

    队列空即结束（不是 barrier）：K 个副本可能因克隆快慢错开开工，晚开工的副本
    自然取到更少规格——覆盖完整性由汇总处 `ran == len(specs)` 兜底判红。
    `phases` 记本副本的「开工耗时（clone+基线+同步）/ 规格耗时」——分片收益饱和时，
    这两列就是根因所在（W1530 实测：K 越大开工越慢，墙钟在 ~35s 触底）。
    """
    t_setup = time.perf_counter()
    err = _shard_prepare(wt)
    if err:
        with locks:
            errors.append("s%d %s" % (idx, err))
        return
    local, local_t = [], {}
    t_sync = time.perf_counter()
    t_specs = t_sync
    try:
        wt_real = os.path.realpath(wt)
        _sync_copy_to_main(wt, wt_real, specs)
        t_specs = time.perf_counter()
        while True:
            try:
                s = q.get_nowait()
            except queue.Empty:
                break
            _apply_one_spec(wt, wt_real, s, local, local_t)
    except Exception as exc:  # 单副本异常不得拖垮其余副本（但要记红）
        with locks:
            errors.append("s%d 执行异常：%r" % (idx, exc))
    finally:
        with locks:
            results.extend(local)
            timings.update(local_t)
            if phases is not None:
                phases["s%d_setup" % idx] = round(t_sync - t_setup, 2)
                phases["s%d_specs" % idx] = round(time.perf_counter() - t_specs, 2)
        rm = _remove_copy(wt)
        if rm:
            with locks:
                errors.append("s%d %s" % (idx, rm))


def cmd_apply(wt, only, spec_path, profile=False):
    """在**非主工作树**里注入变异 → 跑门禁 → 无论成败都还原原文件。

    安全约束（A 组 #1 修复）：
      1. `--worktree` 解析 realpath 后若等于仓库根、或为仓库根的祖先 ⇒ 拒绝
         （原实现只判 isdir，传 `.` 即被接受，可在主树就地改坏门禁脚本）；
      2. 每个 target 必须落在 worktree 内（防 `../` 越界写到主树）；
      3. 改写前保存原文，`finally` 逐文件还原；还原失败单独报 RESTORE_FAIL（不吞）。
    W1385 拆分：目标面同步（_sync_targets_from_main）/ 单变异应用（_apply_one_mutation）/
    门禁执行（_run_gate_once）/ 单规格编排与还原（_apply_one_spec + _restore_backups）
    ——本函数自 W1372 落地即超结构档上限（E-323「先提交再跑判据」致新增 .py 从未过
    guardrails· latent），本批加同步块后被重新扫描当场暴露，借拆分归位。

    W1530 `--profile`：只加计时与汇总打印（定界数据入档），判定语义与退出码不变。
    """
    err = _refuse_bad_worktree(wt)
    if err:
        print(err)
        return 2

    specs = [x for x in load_specs(spec_path) if not only or x["id"] == only]
    wt_real = os.path.realpath(wt)
    _sync_copy_to_main(wt, wt_real, specs)
    results, timings = _apply_specs(wt, wt_real, specs)
    return _report(results, timings, profile, len(specs))


def _refuse_bad_worktree(wt):
    """单副本安全守卫（返回 None=放行）：绝不在主工作树或其祖先里注入缺陷。"""
    if not wt or not os.path.isdir(wt):
        return "REFUSED 必须显式给 --worktree 且目录存在；本工具绝不在主工作树注入缺陷"
    wt_real, root_real = os.path.realpath(wt), os.path.realpath(ROOT)
    if wt_real == root_real or _inside(root_real, wt_real):
        return (
            "REFUSED --worktree 指向主工作树或其祖先：%s\n"
            "  本工具会就地改写受检文件，主树一律不允许；请用 git worktree add 建副本，"
            "或让 --apply --jobs N 自建一次性副本。" % wt_real
        )  # brand-ban 历史留痕（W1386 豁免登记）
    return None


def _sync_copy_to_main(wt, wt_real, specs):
    """把主树现势同步进副本（锚点纪元对齐 + 全差异镜像 + 副本索引/登记面重建）。"""
    synced = _sync_targets_from_main(wt, wt_real, specs)
    synced += _sync_changes_from_main(wt, wt_real)
    if synced:
        print("[apply] 目标面对齐主树现势 %d 件（锚点纪元对齐·W1385）" % len(synced))


def _apply_specs(wt, wt_real, specs):
    """在本副本内**串行**跑完整规格清单（同副本内绝不并发——注入面是全树可见的）。"""
    results, timings = [], {}
    for s in specs:
        _apply_one_spec(wt, wt_real, s, results, timings)
    return results, timings


def _report(results, timings, profile, expected):
    """统一汇总打印 + 退出码（单副本与分片模式共用同一判据口径）。

    W1383：ran=0 也算失败——规格全被跳过（gate_missing/target_missing）时 bad=0，
    空跑不能冒充「全部通过」（防假绿，与 expect_marker 同族纪律）。
    W1530：`expected` 为应跑规格数，实跑不足即「分片漏跑」——同一守卫覆盖并行新失败模式。
    """
    for x in results:
        print(json.dumps(x, ensure_ascii=False))
    bad = [x for x in results if x.get("status") != "ok"]
    ran = len(results)
    print("ran=%d bad=%d" % (ran, len(bad)))
    if profile:
        print(_profile_block(timings))
    if ran != expected:
        print("FAIL 应跑 %d 条规格、实跑 %d 条（漏跑=%s·防分片假绿）"
              % (expected, ran, ",".join(sorted({"MUT-%03d" % (i + 1) for i in range(expected)}
                                                - {x.get("id") for x in results}))[:200]))
        return 1
    return 0 if results and not bad else 1


def _profile_block(timings):
    """W1530 定界打印：逐规格耗时降序（供 T7 ③ 重设计与后续回归取数）。"""
    lines = ["==== mutation 定界（--profile）===="]
    if timings:
        rows = sorted(timings.items(), key=lambda kv: -kv[1])
        lines.append("  规格数=%d 合计=%.2fs 最长=%s %.2fs"
                     % (len(timings), sum(timings.values()), rows[0][0], rows[0][1]))
        for sid, sec in rows:
            lines.append("    %-10s %7.2fs" % (sid, sec))
    else:
        lines.append("  （未开 --profile 或无规格计时）")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--script", default="")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--prepare", default="", help="准备副本基线（内部用·收官链调用）")
    ap.add_argument("--worktree", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--jobs", type=int, default=_default_jobs(),
                    help="--apply 未给 --worktree 时自建的一次性副本数（W1530 杠杆 ③·缺省按核数 2-4）")
    ap.add_argument("--profile", action="store_true",
                    help="--apply 附加定界计时（逐规格秒数·W1530·不影响判定）")
    ap.add_argument("--spec", default=SPEC, help="变异规格文件（缺省 .workbuddy/pending/mutations.json）")  # brand-ban 历史留痕（W1386 豁免登记）
    args = ap.parse_args()
    if args.prepare:
        return cmd_prepare(args.prepare)
    if args.apply:
        if args.worktree:
            return cmd_apply(args.worktree, args.only, args.spec, profile=args.profile)
        return cmd_apply_sharded(args.jobs, args.spec, profile=args.profile, only=args.only)
    if args.plan:
        if not args.script:
            print("FAIL --plan 需要 --script")
            return 2
        return cmd_plan(args.script)
    return cmd_coverage()


if __name__ == "__main__":
    sys.exit(main())
