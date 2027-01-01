#!/usr/bin/env python3
"""chain_sync.py — 收官链「链后产物」与「级联清单登记」的机械化补位（W1403）。

## 为什么存在（W1400/W1401/W1402 三批各红一次）

`batch_closeout` 的 `add` 步在 `refresh / stats / versions / refreshartifacts` **之前**执行，
而这些步每批都会改写若干产物（朱砂缓存、rss、tools-inventory、SVG 探针报告、站点页脚面…）。
结果：链跑完 → 工作树必留若干「已登记但未暂存」的残留 ⇒ 第 31 门禁 C4-f 判「漏 add」；
同一处还漏 `scripts/output/_w####_cascade_files.txt`（级联清单由 cascade 生成，spec 无法预知它
会不会出现）⇒ 第 51 门禁判「代提风险·extra」。

三批的人工处置完全同构：补 spec 行 → 改 CHANGELOG 文件行 → `git add`。本脚本把那三步固化。

## 它做什么（幂等·可反复跑）

1. **补登记**：`scripts/output/_w####_cascade_files.txt` 存在而 spec.file_index_rows /
   `changelog_body` 的文件行缺它 ⇒ 补上（写回 spec 文件）。
2. **补暂存**：把 spec 已登记的路径里「脏了但没进索引」的件 `git add`。
3. **fail-closed**：工作树有脏件却**不在 spec 登记面内** ⇒ 列出并退出 1（那是真·代提风险，
   或人手漏登记——两种都必须让人看见，不许静默 add）。

## 用法

    py -3 scripts/chain_sync.py --spec scripts/output/_w####_spec.json          # 只报告
    py -3 scripts/chain_sync.py --spec scripts/output/_w####_spec.json --apply  # 落盘+暂存
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_LINE_PREFIX = "> - **文件**："


def load_spec(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def dump_spec(path, spec):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=2)


def row_paths(spec):
    """spec.file_index_rows 的第 1 列（路径集合）。"""
    out = []
    for row in spec.get("file_index_rows") or []:
        cells = str(row).strip().strip("|").split("|")
        if cells and cells[0].strip():
            rel = cells[0].strip()
            if rel.startswith("./"):  # 只剥一个前缀；lstrip("./") 会把 .github/ 剥成 github/
                rel = rel[2:]
            out.append(rel)
    return out


def ensure_manifest_row(spec, manifest):
    """把级联清单登记进 file_index_rows 与 changelog_body 的文件行（幂等）。"""
    changed = False
    batch = spec.get("batch", "")
    rows = spec.setdefault("file_index_rows", [])
    if manifest not in row_paths(spec):
        rows.append("| %s | %s | 本批 touched |" % (manifest, batch))
        changed = True
    body = spec.get("changelog_body", "") or ""
    if FILE_LINE_PREFIX in body and manifest not in body:
        lines = body.split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith(FILE_LINE_PREFIX):
                lines[i] = ln.rstrip() + "、" + manifest
                changed = True
                break
        spec["changelog_body"] = "\n".join(lines)
    return changed


# W1408：**宿主/工具运行态目录**（点号前缀的顶层目录）不属本批脏件——名字由宿主产品决定、
# 不入仓、删了下次会话即重建（多数承载项目记忆）。判据单一事实源在 utils/gate_common
# （chain_sync / ci_sim / tracked_files 三处同一 doctrine：只看仓库内容面）。
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import gate_common as _gc  # noqa: E402
from utils.git_lock import add_with_lock_wait  # noqa: E402

# 兼容既有调用/单测名：语义委托共享层，不在本文件重复实现。
_is_host_state = _gc.is_host_state_path


def dirty_paths(root=ROOT):
    """工作树 + 索引里的脏件（含未跟踪·排除 tmpe/ 等由 .gitignore 处理的面与宿主运行态点号目录）。

    W1595：`--untracked-files=all`——与 batch_closeout._status_paths 同口径（整目录未跟踪
    不折叠成 `dir/`）：补暂存按文件命中登记行，越界判定报具体文件而非目录项。
    """
    out = subprocess.run(
        ["git", "-c", "core.quotepath=false", "status", "--porcelain", "--untracked-files=all"],
        cwd=root, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    if out.returncode != 0:
        raise SystemExit("FAIL chain_sync：git status 失败（rc=%d）%s" % (out.returncode, out.stderr[:200]))
    paths = []
    for ln in out.stdout.splitlines():
        if len(ln) < 4:
            continue
        p = ln[3:].strip()
        if " -> " in p:  # rename：两侧都算脏
            paths.extend(x.strip() for x in p.split(" -> "))
        elif p:
            if not _is_host_state(p):
                paths.append(p)
    return sorted(set(paths))


def _rel_to_root(path):
    """把任意路径折成仓库相对形态；跨盘符（C:/ vs D:/）时退回绝对形态——relpath 会抛 ValueError。"""
    try:
        return os.path.relpath(path, ROOT).replace("\\", "/")
    except ValueError:
        return os.path.abspath(path).replace("\\", "/")


def stable_paths(spec, dirty, spec_path=""):
    """spec 已登记且确实脏了的路径（应补暂存）；spec 自身永远算稳定件。"""
    listed = set(row_paths(spec))
    self_rel = _rel_to_root(spec_path) if spec_path else ""
    return [p for p in dirty if p in listed or (self_rel and p == self_rel)]


def stray_paths(spec, dirty, spec_path=""):
    """脏了但不在登记面内的件 ⇒ 代提风险或漏登记（fail-closed）。"""
    listed = set(row_paths(spec))
    self_rel = _rel_to_root(spec_path) if spec_path else ""
    return [p for p in dirty if p not in listed and p != self_rel]


def missing_paths(paths):
    """待暂存面里工作树已不存在的路径（W1429：git mv/rm 的旧侧）。

    重命名批的 spec 必须同时登记旧名（第 51 槽按 rename 两侧判），但旧名已不在磁盘上，
    对它 `git add` 会整批 pathspec 失败（rc=128）。这里显式列出并跳过——删除/改名
    由 `git mv` / `git rm` 本身入索引，不靠 add 补。
    """
    return [p for p in paths if not os.path.exists(os.path.join(ROOT, p))]


def results_rel_prefix(batch):
    """本批 result.json 协议目录前缀（`scripts/output/_results/<批>/`·编排器专属写面）；无批号 ⇒ ""。"""
    b = str(batch or "").strip()
    return "scripts/output/_results/%s/" % b if b else ""


def plan(spec, dirty, spec_path="", manifest_exists=None, chain_artifacts=None):
    """链后补位计划。

    **W1448**：`chain_artifacts` = 收官链**各步实际产生**的改动集合（由 batch_closeout 逐步
    快照差集得到）。命中者不再判越界，转入 `to_register` 自动登记——判据从「人工清单」
    换成「链内步骤的真实副作用」，同 W1446「应动面语义提取」的思路。
    链外脏件（开工前就在树里的 / 并行会话的）仍 fail-closed，防代提边界不变。
    """
    manifest = _gc.manifest_relpath(spec.get("batch", ""))
    if manifest_exists is None:
        manifest_exists = os.path.isfile(os.path.join(ROOT, manifest))
    row_gap = manifest_exists and manifest not in row_paths(spec)
    to_stage = stable_paths(spec, dirty, spec_path)
    listed = set(row_paths(spec))
    auto = {p for p in (chain_artifacts or ()) if p not in listed and p != manifest}
    # W1596：本批结果目录（result.json 协议件）是编排器**专属写面**——续跑时上轮失败节点留下的
    # verdict=fail 件既不在本轮产物集（节点尚未重跑）也不在登记面 ⇒ 曾被判「越界脏件」断链
    # （三跑实证：gate/mutation/sync.json 三件）。目录内的脏件一律属链内产物；他批结果目录照旧越界。
    res_prefix = results_rel_prefix(spec.get("batch", ""))
    # 「已登记不再登记」不可漏（W1596 四跑实证：漏掉 ⇒ 每跑一次 chain_sync 重复登记一轮·141 行/83 路径）
    auto |= {p for p in dirty
             if p not in listed and res_prefix and p.replace("\\", "/").startswith(res_prefix)}
    strays = [p for p in stray_paths(spec, dirty, spec_path) if p != manifest and p not in auto]
    # **W1448 修正**：不看 `p in dirty`——`dirty` 只覆盖未暂存面，而链内产物常已被前面
    # 步骤 `git add`（如 refreshartifacts / entrymap 步自 add）⇒ 它们不在 dirty 却已在索引
    # 里 ⇒ 只能由第 51 槽（索引面）发现，形成「chain_sync 说 0 越界 / 第 51 槽说 2 件 extra」
    # 的口径分叉。改为：链内产物且文件实存 ⇒ 一律登记（登记面与索引面同口径）。
    to_register = [p for p in sorted(auto) if os.path.exists(os.path.join(ROOT, p))]
    return {"manifest": manifest, "row_gap": row_gap, "to_stage": to_stage,
            "strays": strays, "to_register": to_register}


def main(argv=None):
    ap = argparse.ArgumentParser(description="收官链链后产物补登记与补暂存（W1403）")
    ap.add_argument("--spec", required=True, help="本批 spec json 路径")
    ap.add_argument("--apply", action="store_true", help="落盘并 git add（缺省只报告）")
    args = ap.parse_args(argv)

    path = args.spec
    spec = load_spec(path)
    dirty = dirty_paths()
    p = plan(spec, dirty, path, chain_artifacts=spec.get("chain_artifacts") or ())
    print("[chain_sync] batch=%s 脏件=%d 待补暂存=%d 待补登记=%s 自动登记=%d 越界=%d"
          % (spec.get("batch"), len(dirty), len(p["to_stage"]), "是" if p["row_gap"] else "否",
             len(p["to_register"]), len(p["strays"])))
    for x in p["to_stage"]:
        print("  + stage  %s" % x)
    for x in p["to_register"]:
        print("  ~ auto   %s（链内产物·W1448 自动登记）" % x)
    missing = missing_paths(p["to_stage"])
    for x in missing:
        print("  - skip   %s（工作树已不存在·改名/删除由 git mv/rm 入索引）" % x)
    for x in p["strays"]:
        print("  ! stray  %s（不在 spec 登记面内且非链内产物·禁自动 add）" % x)
    if not args.apply:
        print("[chain_sync] 干跑结束（--apply 落盘）")
        return 1 if p["strays"] else 0

    changed = ensure_manifest_row(spec, p["manifest"]) if p["row_gap"] else False
    if changed:
        dump_spec(path, spec)
        print("  ~ 已补登记 %s" % p["manifest"])
    # W1448：链内产物自动登记（只追加清单行 ⇒ 该件进入登记面，第 51 槽不再判 extra）
    if p["to_register"]:
        rows = spec.setdefault("file_index_rows", [])
        for x in p["to_register"]:
            rows.append("| %s | %s | 链内产物自动登记（W1448） |" % (x, spec.get("batch", "")))
        dump_spec(path, spec)
        changed = True
        print("  ~ 已登记 %d 件链内产物（spec.file_index_rows）" % len(p["to_register"]))
    stage = [p for p in p["to_stage"] if p not in missing]
    stage.extend(p["to_register"])
    if changed and p["manifest"] not in stage:
        stage.append(p["manifest"])
    if path and _rel_to_root(path) not in stage:
        stage.append(_rel_to_root(path))          # spec 自身有变 ⇒ 一并暂存
    if stage:
        # W1596（E-339）：外部只读 git 刷索引抢 index.lock ⇒ 有界等锁重试（活锁不删）
        def _run_add(args):
            r = subprocess.run(args, cwd=ROOT, check=False, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            return r.returncode, (r.stdout or "") + (r.stderr or "")
        rc, _out = add_with_lock_wait(_run_add, stage, log=print)
        print("  ~ 已暂存 %d 件（rc=%d）" % (len(stage), rc))
        if rc != 0:
            # W1429 根修：旧实现只打印 rc 不判——rc=128 时仍打印 OK，等于「暂存静默失败」。
            print("[chain_sync] FAIL：git add 失败（rc=%d）——先处理失败路径再续跑：%s" % (rc, _out.strip()[-300:]))
            return 1
    if p["strays"]:
        print("[chain_sync] FAIL：%d 件越界脏件未处置（补登记或还原后再跑）" % len(p["strays"]))
        return 1
    print("[chain_sync] OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
