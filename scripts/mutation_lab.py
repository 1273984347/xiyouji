#!/usr/bin/env python3
"""判据变异测试台（X-3）。默认只统计覆盖率，不动任何文件。

核心命题：门禁的 self-test 只证明「脚本能跑且对已知样例判对」，不证明「能抓到被注入的缺陷」。
只有「往受检对象里注入一个真缺陷 → 门禁必须转红」才能证明判据有效。

三种模式：
  --coverage           列出全部门禁脚本，标记哪些已有变异规格（默认模式）
  --plan               对指定脚本做启发式扫描，打印可注入点（阈值/返回/断言），只读
  --apply --worktree X 在给定工作树副本里执行规格（必须显式给 --worktree，绝不在主工作树执行）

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
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils.gate_common import find_repo_root  # noqa: E402

ROOT = find_repo_root(os.path.dirname(os.path.abspath(__file__)))
SPEC = os.path.join(ROOT, "scripts", "output", "mutation-specs.json")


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
    r = subprocess.run([sys.executable, os.path.join(wt, "scripts", "gen_folder_docs.py"), "--refresh"],
                       cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=600)
    if r.returncode != 0:
        print("FAIL 副本基线刷新失败：" + (r.stdout + r.stderr).strip()[-300:])
        return 1
    for args in (["git", "add", "-A"],
                 ["git", "commit", "--allow-empty", "--no-verify", "-qm", "baseline: mutation check"]):
        # W1392 根修：**空基线合法**。本批不改判据脚本时，副本与 HEAD 无差 ⇒ refresh 也不产生
        # 任何改动（W1391 修掉 tools-inventory 时间戳恒异后，副本首次真「干净」）⇒ 原 `git commit`
        # 报「nothing to commit」⇒ 整链在 mutation 步中止（W1392 实测）。基线提交的用途只是给
        # `check_pitfall_id_unique` 一个差分原点，**内容是否变化与它无关** ⇒ `--allow-empty`。
        # W1450 根修：副本共享主仓 `core.hooksPath=.githooks` ⇒ 基线 commit 会触发 pre-commit
        # （里面跑 verify full ≈4 分钟）⇒ 实测 120s 超时整链中止。基线是**测试台内部提交**
        # （不入主库·只给差分原点）⇒ `--no-verify` 正确，不是跳过门禁。
        r = subprocess.run(args, cwd=wt, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=180)
        if r.returncode != 0:
            print("FAIL 副本基线命令失败 %s :: %s" % (args, (r.stdout + r.stderr).strip()[-300:]))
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


def _mirror_git_index(wt):
    """主树 index 文件 → 副本 index（共享对象库·三态同构）。返回 True=已镜像。

    注意：worktree 的 index 物理上位于主仓 .git/worktrees/<名>/index（不在副本目录内），
    故归属检查对 ROOT 而非副本目录（W1520 实证：对副本目录判会静默跳过）。
    """
    idx_main = subprocess.run(["git", "rev-parse", "--git-path", "index"], cwd=ROOT,
                              capture_output=True, text=True, encoding="utf-8", check=False)
    idx_wt = subprocess.run(["git", "rev-parse", "--git-path", "index"], cwd=wt,
                            capture_output=True, text=True, encoding="utf-8", check=False)
    if idx_main.returncode != 0 or idx_wt.returncode != 0:
        print("[apply] WARN 副本索引镜像跳过（rev-parse 失败）——索引口径门禁可能误红")
        return False
    src_idx = os.path.join(ROOT, idx_main.stdout.strip())
    dst_idx = idx_wt.stdout.strip()
    if not (os.path.isfile(src_idx) and os.path.isfile(dst_idx) and _inside(dst_idx, ROOT)
            and os.path.realpath(dst_idx) != os.path.realpath(src_idx)):
        print("[apply] WARN 副本索引镜像跳过（路径形态异常）——索引口径门禁可能误红")
        return False
    shutil.copyfile(src_idx, dst_idx)
    print("[apply] 副本索引镜像自主树 index（三态同构·W1520）")
    return True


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


def _apply_one_spec(wt, wt_real, s, results):
    """注入单规格全部变异 → 按需 stage → 跑门禁（原 cmd_apply 每规格段·W1385 拆出·行为不变）。"""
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


def cmd_apply(wt, only, spec_path):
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
    """
    if not wt or not os.path.isdir(wt):
        print("REFUSED 必须显式给 --worktree 且目录存在；本工具绝不在主工作树注入缺陷")
        return 2
    wt_real, root_real = os.path.realpath(wt), os.path.realpath(ROOT)
    if wt_real == root_real or _inside(root_real, wt_real):
        print("REFUSED --worktree 指向主工作树或其祖先：%s" % wt_real)
        print("  本工具会就地改写受检文件，主树一律不允许；请用 git worktree add 建副本，或复制到 .workbuddy/tmp/ 下。")  # brand-ban 历史留痕（W1386 豁免登记）
        return 2

    specs = [x for x in load_specs(spec_path) if not only or x["id"] == only]
    synced = _sync_targets_from_main(wt, wt_real, specs)
    synced += _sync_changes_from_main(wt, wt_real)
    if synced:
        print("[apply] 目标面对齐主树现势 %d 件（锚点纪元对齐·W1385）" % len(synced))

    results = []
    for s in specs:
        _apply_one_spec(wt, wt_real, s, results)

    for x in results:
        print(json.dumps(x, ensure_ascii=False))
    bad = [x for x in results if x.get("status") != "ok"]
    print("ran=%d bad=%d" % (len(results), len(bad)))
    # W1383：ran=0 也算失败——规格全被跳过（gate_missing/target_missing）时 bad=0，
    # 空跑不能冒充「全部通过」（防假绿，与 expect_marker 同族纪律）。
    return 0 if results and not bad else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--script", default="")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--prepare", default="", help="准备副本基线（内部用·收官链调用）")
    ap.add_argument("--worktree", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--spec", default=SPEC, help="变异规格文件（缺省 .workbuddy/pending/mutations.json）")  # brand-ban 历史留痕（W1386 豁免登记）
    args = ap.parse_args()
    if args.prepare:
        return cmd_prepare(args.prepare)
    if args.apply:
        return cmd_apply(args.worktree, args.only, args.spec)
    if args.plan:
        if not args.script:
            print("FAIL --plan 需要 --script")
            return 2
        return cmd_plan(args.script)
    return cmd_coverage()


if __name__ == "__main__":
    sys.exit(main())
