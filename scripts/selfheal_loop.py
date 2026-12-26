#!/usr/bin/env python3
"""selfheal_loop.py — Lv.5-2 受控扩面最小包（相对链接窄场景 + 最小权限 + manifest 审批 + 回滚 + 指标）。

## 定位（W1489 建·W1493 冻结扩面·W1494 Lv.5-2 最小包）

只处理一个窄场景：**非正文治理/报告/索引目录内的相对链接断链**（目标以 `.md`/`.html` 结尾）。
流程固定：观察（扫描断链）→ 诊断（按同名文件唯一定位）→ 生成 manifest + 候选 patch（只写 run 目录，
**不碰源文件**）→ Harness 验证（git apply --check + 打补丁后范围内断链归零 + 策略检查）→
Governor 审批（绑定 patch + manifest 双 sha）→ apply → 批门禁/提交；门禁红可 revert 留痕。

## 硬边界

- 允许根冻结 5 条（W1493 用户令，见 `ALLOWED_ROOTS` 与冻结守卫单测）：`docs/11-方案报告`、
  `docs/agent`、`docs/10-方法论沉淀`、`docs/S4-学术投稿/06-文献`、`docs/S4-学术投稿/02-大纲与规划`。
- 禁止面：`docs/01-`~`docs/06-`、`dataset/`、`site/`、`source/`、`archive/` 一律拒改。
- **Lv.5-2 最小权限（W1494）**：`docs/agent` 内治理本体不得被自修正触碰——黑名单含 `AGENTS.md`、
  `gates.md`、`MAINTAINING.md`、`agent-relay-protocol.md`、`INDEX.md`、`README.md`、
  `pitfalls*`、`relay-runs/**`（`path_forbidden` 统一拒绝，扫描阶段也跳过）。
- **manifest 多候选一次审批**：`manifest.json` 逐文件记 `sha256_before` / `sha256_after` 与逐处
  edit；`approve` 绑定 `patch_sha256` + `manifest_sha256`；`apply` 校验双 sha + 每文件 before 未漂移，
  落盘后逐文件比对 after（不符即自动反打回滚并失败）；`revert --note` 逆向恢复并写 `reverted.json`。
- **停线指标**：`stats` 汇总候选/通过/审批/应用/回滚；同一场景最近 10 个候选中回滚（误报）≥2
  ⇒ `stopline_active` 为真，`run` 拒绝新候选（需 Governor 复核后人工处置）。
- **D2 双轨（W1495 · 用户 2026-12-17 三条同意）**：轨由 `git check-ignore` 自动判定并记入
  `report/manifest/verify/approve`（A=tracked 走批门禁+CI；B=gitignored local-only 如 S4，本地仓
  提交、永不 push）；**一次 run 混轨拒绝**；B 轨 `apply` 必须 `--track B`（或 `--track local`）
  二次确认；A 轨门禁红仍由人工 `revert --run --note` 回滚（不自动批调用）。
- 审批缝隙：`apply` 必须同时存在 `verify.json`(PASS) + `approve.json`（Governor 显式审批且双 sha
  对得上）；本脚本自身不调用 `approve`/`apply`，部署仍走批次门禁与人工提交。

## 用法

    python scripts/selfheal_loop.py run --scope docs/11-方案报告 [--scope docs/10-方法论沉淀] --run docs/agent/relay-runs/<run>
    python scripts/selfheal_loop.py verify --run docs/agent/relay-runs/<run>
    python scripts/selfheal_loop.py approve --run docs/agent/relay-runs/<run> --note "<Governor 理由>"
    python scripts/selfheal_loop.py apply --run docs/agent/relay-runs/<run>
    python scripts/selfheal_loop.py revert --run docs/agent/relay-runs/<run> --note "<门禁红/误报原因>"
    python scripts/selfheal_loop.py stats
    python scripts/selfheal_loop.py --self-test
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RELAY_ROOT = os.path.join(ROOT, "docs", "agent", "relay-runs")
SCENARIO = "internal-relative-links"
ANCHOR_SCENARIO = "anchor-drift-internal-fragment"
SCHEMA = "selfheal.v2"
MANIFEST_SCHEMA = "selfheal-manifest.v1"
# W1493（用户 2026-12-17 令）扩面冻结：允许根固定为下列 5 条，不再新增；新增根/新诊断类别须走
# Lv.5-2 设计审批（协议 §十）并同步修订冻结守卫单测（tests/unit/test_selfheal_loop.py）。
ALLOWED_ROOTS = ("docs/11-方案报告", "docs/agent", "docs/10-方法论沉淀", "docs/S4-学术投稿/06-文献", "docs/S4-学术投稿/02-大纲与规划")
FORBIDDEN_PREFIXES = (
    "docs/01-", "docs/02-", "docs/03-", "docs/04-", "docs/05-", "docs/06-",
    "dataset/", "site/", "source/", "archive/",
)
# W1494 最小权限：docs/agent 内治理本体（协议/门禁/坑表/模板/索引/运行产物）永不自动改。
AGENT_FORBIDDEN_FILES = (
    "docs/agent/AGENTS.md", "docs/agent/archive-criteria/gates.md",
    "docs/agent/MAINTAINING.md", "docs/agent/agent-relay-protocol.md",
    "docs/agent/INDEX.md", "docs/agent/README.md",
)
AGENT_FORBIDDEN_PREFIXES = ("docs/agent/relay-runs/", "docs/agent/archive-criteria/pitfalls-topics/")
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$", re.M)
EXPLICIT_ANCHOR_RE = re.compile(r"<a\s+[^>]*(?:name|id)=[\"']([^\"']+)[\"']", re.I)
ANCHOR_MIN_SCORE = 0.75
ANCHOR_MIN_MARGIN = 0.08
PATCH_FILE = "candidate.patch"
MANIFEST_FILE = "manifest.json"
REPORT_FILE = "report.json"
VERIFY_FILE = "verify.json"
APPROVE_FILE = "approve.json"
APPLIED_FILE = "applied.json"
REVERTED_FILE = "reverted.json"
STOPLINE_WINDOW = 10
STOPLINE_MAX_FALSE_POSITIVE = 2


def _now() -> str:
    return datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def _sha_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _write_json(path: str, doc: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def _read_json(path: str):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _posix(rel: str) -> str:
    return rel.replace("\\", "/")


def _mask_code(text: str) -> str:
    """遮蔽代码块/行内代码（保持行号对齐），只留真实 Markdown 链接可被扫描。"""
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), text)


def _is_narrow_target(url: str) -> bool:
    """窄场景：仅 .md/.html 相对链接（排除外链/锚点/占位/裸词）。"""
    u = url.strip()
    if not u or u.startswith(("#", "http://", "https://", "mailto:", "tel:", "file:")):
        return False
    if any(ch in u for ch in "<>{}*|"):
        return False
    path = u.split("#", 1)[0].split("?", 1)[0]
    return path.endswith(".md") or path.endswith(".html")


def scope_allowed(repo_root: str, scope_rel: str) -> bool:
    scope = _posix(os.path.normpath(scope_rel))
    if os.path.isabs(scope) or scope.startswith(".."):
        return False
    full = os.path.realpath(os.path.join(repo_root, scope))
    root = os.path.realpath(repo_root)
    if os.path.commonpath([full, root]) != root:
        return False
    return any(scope == r or scope.startswith(r + "/") for r in ALLOWED_ROOTS)


def is_governance_path(rel: str) -> bool:
    """W1494 最小权限：docs/agent 内治理本体文件/目录（自修正永不可触）。"""
    rel = _posix(os.path.normpath(rel))
    if rel in AGENT_FORBIDDEN_FILES:
        return True
    if rel.startswith(AGENT_FORBIDDEN_PREFIXES):
        return True
    return rel.startswith("docs/agent/") and os.path.basename(rel).startswith("pitfalls")


def path_forbidden(rel: str) -> bool:
    rel = _posix(os.path.normpath(rel))
    if any(rel == p.rstrip("/") or rel.startswith(p) for p in FORBIDDEN_PREFIXES):
        return True
    return is_governance_path(rel)


def _git_ignored(repo_root: str, rel: str) -> bool:
    """git check-ignore：0=ignored→B 轨；1=tracked→A 轨；其他错误按 S4 路径约定 fail-closed 归 B。"""
    p = subprocess.run(["git", "check-ignore", "-q", "--", rel], cwd=repo_root,
                       capture_output=True)
    if p.returncode in (0, 1):
        return p.returncode == 0
    return _posix(os.path.normpath(rel)).startswith("docs/S4-学术投稿/")


def track_of(repo_root: str, scope_rel: str) -> str:
    """W1495 D2 双轨：A=tracked 文档（走批门禁+CI）；B=gitignored local-only（如 S4·永不 push）。"""
    return "B" if _git_ignored(repo_root, scope_rel) else "A"


def _iter_scope_files(repo_root: str, scope_rel: str):
    top = os.path.join(repo_root, scope_rel)
    for dirpath, _dirs, files in os.walk(top):
        for fn in sorted(files):
            if not fn.endswith((".md", ".html")):
                continue
            full = os.path.join(dirpath, fn)
            rel = _posix(os.path.relpath(full, repo_root))
            if path_forbidden(rel):
                continue
            yield rel, full


def scan_broken(repo_root: str, scope_rel: str, overrides: dict | None = None) -> list:
    """观察：返回范围内断链列表 [{file,line,target}]（overrides: rel→虚拟内容）。"""
    broken = []
    overrides = overrides or {}
    for rel, full in _iter_scope_files(repo_root, scope_rel):
        txt = overrides.get(rel)
        if txt is None:
            with open(full, encoding="utf-8") as fh:
                txt = fh.read()
        masked = _mask_code(txt)
        base = os.path.dirname(full)
        for m in LINK_RE.finditer(masked):
            url = m.group(1)
            if not _is_narrow_target(url):
                continue
            target = url.split("#", 1)[0].split("?", 1)[0]
            resolved = os.path.normpath(os.path.join(base, target))
            if not os.path.exists(resolved):
                line = masked.count("\n", 0, m.start()) + 1
                broken.append({"file": rel, "line": line, "target": url})
    return broken



def _slug(text: str) -> str:
    """GitHub 式 heading slug（小写/去标点/空格→-；CJK 保留）。"""
    t = re.sub(r"<[^>\n]+>", "", text).strip().lower()
    t = re.sub(r"[^\w\-\u4e00-\u9fff ]", "", t)
    return t.replace(" ", "-")


def _anchor_set(text: str) -> set:
    """标题 slug（重复标题补 -N）∪ 显式 <a id/name>。"""
    out: set = set()
    seen: dict = {}
    for m in HEADING_RE.finditer(text):
        base = _slug(m.group(2))
        n = seen.get(base, 0)
        seen[base] = n + 1
        out.add(base if n == 0 else "%s-%d" % (base, n))
    out.update(EXPLICIT_ANCHOR_RE.findall(text))
    return out


def scan_anchor_broken(repo_root: str, scope_rel: str, overrides: dict | None = None) -> list:
    """观察（anchor-drift 场景）：同文件 #fragment 指向不存在的标题锚点。"""
    broken = []
    overrides = overrides or {}
    for rel, full in _iter_scope_files(repo_root, scope_rel):
        txt = overrides.get(rel)
        if txt is None:
            with open(full, encoding="utf-8") as fh:
                txt = fh.read()
        masked = _mask_code(txt)
        anchors = _anchor_set(txt)
        low = {a.lower() for a in anchors}
        for m in LINK_RE.finditer(masked):
            u = m.group(1).strip()
            if not u.startswith("#") or len(u) < 2:
                continue
            frag = urllib.parse.unquote(u[1:])
            if frag in anchors or frag.lower() in low:
                continue
            line = masked.count("\n", 0, m.start()) + 1
            broken.append({"file": rel, "line": line, "target": u, "fragment": frag})
    return broken


def _anchor_candidates(repo_root: str, rel: str, fragment: str) -> list:
    path = os.path.join(repo_root, rel)
    with open(path, encoding="utf-8") as fh:
        anchors = sorted(_anchor_set(fh.read()))
    cands = difflib.get_close_matches(fragment, anchors, n=3, cutoff=0.45)
    scored = []
    for c in cands:
        scored.append((round(difflib.SequenceMatcher(None, fragment, c).ratio(), 4), c))
    return sorted(scored, reverse=True)


def diagnose_anchor(repo_root: str, broken: list) -> tuple:
    """诊断（anchor-drift 场景）：仅高置信唯一 slug 出候选；其余 unresolved 不猜。"""
    diags, unresolved = [], []
    for b in broken:
        scored = _anchor_candidates(repo_root, b["file"], b["fragment"])
        top = scored[0][0] if scored else 0.0
        margin = (scored[0][0] - scored[1][0]) if len(scored) > 1 else 1.0
        if scored and top >= ANCHOR_MIN_SCORE and margin >= ANCHOR_MIN_MARGIN:
            diags.append({
                "file": b["file"], "line": b["line"], "old_target": b["target"],
                "new_target": "#" + scored[0][1], "resolved_candidate": b["file"],
                "rule": "unique-anchor-slug", "old_fragment": b["fragment"],
                "new_fragment": scored[0][1], "score": round(top, 3),
            })
        else:
            unresolved.append({
                "file": b["file"], "line": b["line"], "target": b["target"],
                "fragment": b["fragment"], "candidates": [c for _sc, c in scored],
            })
    return diags, unresolved

def _basename_candidates(repo_root: str, target: str) -> list:
    name = os.path.basename(target.split("#", 1)[0].split("?", 1)[0])
    hits = []
    top = os.path.join(repo_root, "docs")
    for dirpath, _dirs, files in os.walk(top):
        if name in files:
            hits.append(_posix(os.path.relpath(os.path.join(dirpath, name), repo_root)))
    return sorted(set(hits))


def diagnose(repo_root: str, broken: list) -> tuple:
    """诊断：同名文件唯一才给修法，0/多候选一律 unresolved（不猜）。"""
    diags, unresolved = [], []
    for b in broken:
        cands = _basename_candidates(repo_root, b["target"])
        if len(cands) != 1:
            unresolved.append(dict(b, candidates=cands))
            continue
        src_dir = os.path.dirname(os.path.join(repo_root, b["file"]))
        new_rel = _posix(os.path.relpath(os.path.join(repo_root, cands[0]), src_dir))
        diags.append({
            "file": b["file"], "line": b["line"], "old_target": b["target"],
            "new_target": new_rel, "resolved_candidate": cands[0], "rule": "unique-basename",
        })
    return diags, unresolved


def _apply_diags_virtual(repo_root: str, diags: list) -> dict:
    """在内存中应用替换（源文件零写入），返回 {rel: new_text}。"""
    by_file: dict = {}
    for d in diags:
        by_file.setdefault(d["file"], []).append(d)
    overrides = {}
    for rel, items in by_file.items():
        with open(os.path.join(repo_root, rel), encoding="utf-8", newline="") as fh:
            lines = fh.readlines()
        for d in items:
            idx = d["line"] - 1
            old = "](" + d["old_target"] + ")"
            new = "](" + d["new_target"] + ")"
            if idx < 0 or idx >= len(lines) or lines[idx].count(old) != 1:
                raise ValueError("替换锚点不唯一/缺失：%s:%s %s" % (rel, d["line"], old))
            lines[idx] = lines[idx].replace(old, new, 1)
        overrides[rel] = "".join(lines)
    return overrides


def build_patch(repo_root: str, overrides: dict) -> str:
    chunks = []
    for rel in sorted(overrides):
        with open(os.path.join(repo_root, rel), encoding="utf-8", newline="") as fh:
            old_lines = fh.readlines()
        new_lines = overrides[rel].splitlines(keepends=True)
        diff = difflib.unified_diff(old_lines, new_lines, fromfile="a/" + rel, tofile="b/" + rel)
        chunks.append("".join(diff))
    return "".join(chunks)


def _git_apply_check(repo_root: str, patch_path: str, reverse: bool = False) -> tuple:
    cmd = ["git", "apply"] + (["-R"] if reverse else []) + ["--check", patch_path]
    p = subprocess.run(cmd, cwd=repo_root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def _git_apply(repo_root: str, patch_path: str, reverse: bool = False) -> tuple:
    cmd = ["git", "apply"] + (["-R"] if reverse else []) + [patch_path]
    p = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def _policy_check(repo_root: str, scope_rel: str, diags: list) -> tuple:
    errs = []
    if not scope_allowed(repo_root, scope_rel):
        errs.append("scope 不在允许根（%s）内：%s" % ("/".join(ALLOWED_ROOTS), scope_rel))
    for d in diags:
        if path_forbidden(d["file"]) or path_forbidden(d["resolved_candidate"]):
            errs.append("触碰禁止面（正文/数据/site/治理本体）：%s → %s" % (d["file"], d["resolved_candidate"]))
    return errs


def _scopes_from_args(args) -> list:
    raw = args.scope if isinstance(args.scope, list) else [args.scope]
    return [_posix(os.path.normpath(s)) for s in raw]


def _build_manifest(repo: str, scopes: list, overrides: dict, diags: list,
                    patch_sha: str, track: str, scenario: str) -> dict:
    files = []
    for rel in sorted(overrides):
        rel_edits = [{"line": d["line"], "old_target": d["old_target"], "new_target": d["new_target"]}
                     for d in diags if d["file"] == rel]
        files.append({
            "file": rel,
            "sha256_before": _sha256(os.path.join(repo, rel)),
            "sha256_after": _sha_text(overrides[rel]),
            "edits": rel_edits,
        })
    return {
        "schema": MANIFEST_SCHEMA, "scenario": scenario, "track": track, "scopes": scopes,
        "files": files, "findings_total": len(diags), "patch_ref": PATCH_FILE,
        "patch_sha256": patch_sha, "created_at": _now(),
    }


def _load_docs(run_dir: str, names: tuple) -> tuple:
    docs = []
    for name in names:
        docs.append(_read_json(os.path.join(run_dir, name)))
    return tuple(docs)


def _manifest_file_errors(repo: str, manifest: dict, expect: str = "before") -> list:
    """校验 manifest 逐文件期望 sha（before=apply 前/after=apply 后）。"""
    errs = []
    key = "sha256_" + expect
    for item in manifest.get("files", []):
        path = os.path.join(repo, item["file"])
        if not os.path.isfile(path):
            errs.append("文件缺失：%s" % item["file"])
        elif _sha256(path) != item.get(key):
            errs.append("文件漂移（%s sha 不符）：%s" % (expect, item["file"]))
    return errs


def _sha_chain_ok(report: dict, verify: dict, approve: dict, manifest_path: str,
                  patch_path: str) -> bool:
    p_sha = report.get("patch_sha256")
    m_sha = report.get("manifest_sha256")
    track = report.get("track")
    return bool(
        p_sha and m_sha and track
        and verify.get("track") == track and approve.get("track") == track
        and verify.get("verdict") == "PASS"
        and verify.get("patch_sha256") == p_sha and verify.get("manifest_sha256") == m_sha
        and approve.get("patch_sha256") == p_sha and approve.get("manifest_sha256") == m_sha
        and os.path.isfile(manifest_path) and _sha256(manifest_path) == m_sha
        and os.path.isfile(patch_path) and _sha256(patch_path) == p_sha
    )


def _recent_candidates(repo: str) -> list:
    base = os.path.join(repo, "docs", "agent", "relay-runs")
    runs = []
    if not os.path.isdir(base):
        return runs
    for name in sorted(os.listdir(base)):
        rdir = os.path.join(base, name)
        rp = os.path.join(rdir, REPORT_FILE)
        if not os.path.isfile(rp):
            continue
        try:
            rep = _read_json(rp)
        except (OSError, json.JSONDecodeError):
            continue
        runs.append({
            "run": name, "scenario": rep.get("scenario"), "observed_at": rep.get("observed_at", ""),
            "reverted": os.path.isfile(os.path.join(rdir, REVERTED_FILE)),
            "applied": os.path.isfile(os.path.join(rdir, APPLIED_FILE)),
        })
    runs.sort(key=lambda r: r["observed_at"])
    return runs


def stopline_active(repo: str, scenario: str | None = None) -> bool:
    """停线判据：同一场景最近 10 个候选中回滚（误报）≥2 即激活；scenario=None 聚合全部。"""
    runs = _recent_candidates(repo)
    if scenario is not None:
        runs = [r for r in runs if r["scenario"] == scenario]
    recent = runs[-STOPLINE_WINDOW:]
    return sum(1 for r in recent if r["reverted"]) >= STOPLINE_MAX_FALSE_POSITIVE


def cmd_run(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    relay_root = os.path.realpath(os.path.join(repo, "docs", "agent", "relay-runs"))
    if os.path.commonpath([os.path.realpath(run_dir), relay_root]) != relay_root:
        print("FAIL  run 目录必须位于 docs/agent/relay-runs/ 内（任务记忆边界）")
        return 1
    scenario = ANCHOR_SCENARIO if getattr(args, "scenario", "links") == "anchor-drift" else SCENARIO
    if stopline_active(repo, scenario):
        print("FAIL  停线激活：最近 %d 个候选误报回溯 ≥%d（stats 可查），须 Governor 复核后处置"
              % (STOPLINE_WINDOW, STOPLINE_MAX_FALSE_POSITIVE))
        return 1
    scopes = _scopes_from_args(args)
    for sc in scopes:
        if not scope_allowed(repo, sc):
            print("FAIL  scope 越出 Lv.5-1 允许根（%s）：%s" % ("/".join(ALLOWED_ROOTS), sc))
            return 1
    tracks = sorted({track_of(repo, sc) for sc in scopes})
    if len(tracks) > 1:
        print("FAIL  混轨禁止：一次 run 只能单轨（A=tracked / B=local-only），当前跨 %s" % "/".join(tracks))
        return 1
    track = tracks[0]
    os.makedirs(run_dir, exist_ok=True)
    broken = []
    for sc in scopes:
        if scenario == ANCHOR_SCENARIO:
            broken.extend(scan_anchor_broken(repo, sc))
        else:
            broken.extend(scan_broken(repo, sc))
    if scenario == ANCHOR_SCENARIO:
        diags, unresolved = diagnose_anchor(repo, broken)
    else:
        diags, unresolved = diagnose(repo, broken)
    overrides = _apply_diags_virtual(repo, diags)
    patch = build_patch(repo, overrides)
    patch_path = os.path.join(run_dir, PATCH_FILE)
    with open(patch_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(patch)
    patch_sha = _sha256(patch_path)
    manifest = _build_manifest(repo, scopes, overrides, diags, patch_sha, track, scenario)
    manifest_path = os.path.join(run_dir, MANIFEST_FILE)
    _write_json(manifest_path, manifest)
    report = {
        "schema": SCHEMA, "scenario": scenario, "track": track, "scope": scopes[0], "scopes": scopes,
        "observed_at": _now(), "broken_found": broken, "diagnoses": diags, "unresolved": unresolved,
        "patch_ref": PATCH_FILE, "patch_sha256": patch_sha,
        "manifest_ref": MANIFEST_FILE, "manifest_sha256": _sha256(manifest_path),
        "policy": {"non_production_assets": True, "allowed_roots": list(ALLOWED_ROOTS),
                   "governance_blacklist": True},
        "status": "candidate_pending_approval",
    }
    _write_json(os.path.join(run_dir, REPORT_FILE), report)
    print("OBSERVE track=%s broken=%d resolved=%d unresolved=%d files=%d scenario=%s"
          % (track, len(broken), len(diags), len(unresolved), len(manifest["files"]), scenario))
    for d in diags:
        print("  FIX %s:%s %s -> %s" % (d["file"], d["line"], d["old_target"], d["new_target"]))
    if args.no_verify:
        return 0
    return cmd_verify(argparse.Namespace(run=run_dir, root=repo))


def _verify_remaining(repo: str, scenario: str, scopes: list, overrides: dict) -> list:
    remaining = []
    for sc in scopes:
        if scenario == ANCHOR_SCENARIO:
            remaining.extend(scan_anchor_broken(repo, sc, overrides))
        else:
            remaining.extend(scan_broken(repo, sc, overrides))
    return remaining


def _verify_verdict(scenario: str, report: dict, errs: list, remaining: list) -> tuple:
    if scenario == ANCHOR_SCENARIO:
        declared = {(u.get("file"), u.get("line"), u.get("target"))
                    for u in report.get("unresolved", [])}
        leftover = set() if remaining == ["<skipped>"] else {
            (r["file"], r["line"], r["target"]) for r in remaining}
        ok = remaining != ["<skipped>"] and leftover <= declared
    else:
        ok = not remaining and not report.get("unresolved")
    verdict = "PASS" if (not errs and ok) else "FAIL"
    after_count = len(remaining) if remaining != ["<skipped>"] else -1
    return verdict, after_count


def cmd_verify(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    try:
        report, manifest = _load_docs(run_dir, (REPORT_FILE, MANIFEST_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  读取 report/manifest 失败：%s" % exc)
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    manifest_path = os.path.join(run_dir, MANIFEST_FILE)
    errs = []
    if (not os.path.isfile(patch_path) or _sha256(patch_path) != report.get("patch_sha256")):
        print("FAIL  candidate.patch 缺失或 sha256 与 report 不一致")
        return 1
    if _sha256(manifest_path) != report.get("manifest_sha256"):
        errs.append("manifest.json 与 report 登记的 sha256 不一致")
    if manifest.get("patch_sha256") != report.get("patch_sha256"):
        errs.append("manifest.patch_sha256 与 report 不一致")
    scenario = report.get("scenario", SCENARIO)
    if manifest.get("scenario") != scenario:
        errs.append("manifest.scenario 与 report 不一致")
    scopes = report.get("scopes", [report.get("scope")])
    track = report.get("track")
    if manifest.get("track") != track:
        errs.append("manifest.track 与 report 不一致")
    for sc in scopes:
        if track_of(repo, sc) != track:
            errs.append("track 漂移/伪造：%s 当前轨 %s ≠ report %s" % (sc, track_of(repo, sc), track))
    for sc in scopes:
        errs.extend(_policy_check(repo, sc, report.get("diagnoses", [])))
    errs.extend(_manifest_file_errors(repo, manifest, "before"))
    overrides = {}
    try:
        overrides = _apply_diags_virtual(repo, report["diagnoses"])
    except (ValueError, OSError) as exc:
        errs.append(str(exc))
    remaining = ["<skipped>"] if errs else _verify_remaining(repo, scenario, scopes, overrides)
    rc, msg = _git_apply_check(repo, patch_path)
    if rc != 0:
        errs.append("git apply --check 失败：%s" % msg)
    verdict, after_count = _verify_verdict(scenario, report, errs, remaining)
    doc = {
        "schema": "selfheal-verify.v2", "scenario": scenario, "scope": report.get("scope"),
        "scopes": scopes, "track": track, "patch_sha256": report.get("patch_sha256"),
        "manifest_sha256": report.get("manifest_sha256"),
        "broken_before": len(report.get("broken_found", [])),
        "broken_after": after_count,
        "unresolved": len(report.get("unresolved", [])), "git_apply_check": rc == 0,
        "policy_errors": errs, "verdict": verdict, "verified_at": _now(),
    }
    _write_json(os.path.join(run_dir, VERIFY_FILE), doc)
    print("VERIFY %s broken_after=%s git_apply_check=%s errors=%d"
          % (verdict, doc["broken_after"], rc == 0, len(errs)))
    return 0 if verdict == "PASS" else 1


def cmd_approve(args) -> int:
    run_dir = os.path.abspath(args.run)
    note = (args.note or "").strip()
    if not note:
        print("FAIL  approve 必须给 --note（Governor 审批理由）")
        return 1
    try:
        report, verify = _load_docs(run_dir, (REPORT_FILE, VERIFY_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  缺 report/verify：%s" % exc)
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    manifest_path = os.path.join(run_dir, MANIFEST_FILE)
    ok = (verify.get("verdict") == "PASS"
          and verify.get("scenario") == report.get("scenario")
          and verify.get("track") == report.get("track")
          and verify.get("patch_sha256") == report.get("patch_sha256")
          and verify.get("manifest_sha256") == report.get("manifest_sha256")
          and os.path.isfile(patch_path) and _sha256(patch_path) == report.get("patch_sha256")
          and os.path.isfile(manifest_path) and _sha256(manifest_path) == report.get("manifest_sha256"))
    if not ok:
        print("FAIL  verify 未 PASS 或 patch/manifest sha256 不一致，不得审批")
        return 1
    _write_json(os.path.join(run_dir, APPROVE_FILE), {
        "schema": "selfheal-approval.v2", "approved_by": "human-governor", "note": note,
        "track": report.get("track"), "scenario": report.get("scenario"),
        "patch_sha256": report["patch_sha256"], "manifest_sha256": report["manifest_sha256"],
        "approved_at": _now(),
    })
    print("OK    已记录 Governor 审批（%s）；apply 前源文件仍未被修改" % note)
    return 0


def cmd_apply(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    try:
        report, verify, approve, manifest = _load_docs(
            run_dir, (REPORT_FILE, VERIFY_FILE, APPROVE_FILE, MANIFEST_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  缺 report/verify/approve/manifest（未过审批缝隙不得 apply）：%s" % exc)
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    manifest_path = os.path.join(run_dir, MANIFEST_FILE)
    chosen = getattr(args, "track", None)
    if chosen == "local":
        chosen = "B"
    if chosen and chosen != report.get("track"):
        print("FAIL  --track=%s 与候选轨 %s 不一致" % (chosen, report.get("track")))
        return 1
    if report.get("track") == "B" and chosen != "B":
        print("FAIL  B 轨（local-only）apply 需二次确认：--track B（或 --track local）")
        return 1
    if not _sha_chain_ok(report, verify, approve, manifest_path, patch_path):
        print("FAIL  审批/验证/清单 sha 不一致，拒绝 apply")
        return 1
    if (manifest.get("patch_sha256") != report["patch_sha256"]
            or manifest.get("track") != report.get("track")
            or manifest.get("scenario") != report.get("scenario")):
        print("FAIL  manifest 与 report 的 patch/track/scenario 不一致，拒绝 apply")
        return 1
    errs = _manifest_file_errors(repo, manifest, "before")
    if errs:
        print("FAIL  apply 前状态校验失败：%s" % "；".join(errs))
        return 1
    rc, msg = _git_apply_check(repo, patch_path)
    if rc != 0:
        print("FAIL  git apply --check 失败：%s" % msg)
        return 1
    rc, msg = _git_apply(repo, patch_path)
    if rc != 0:
        print("FAIL  git apply 失败：%s" % msg)
        return 1
    after_errs = _manifest_file_errors(repo, manifest, "after")
    if after_errs:
        _git_apply(repo, patch_path, reverse=True)
        print("FAIL  落盘后校验失败已自动回滚：%s" % "；".join(after_errs))
        return 1
    _write_json(os.path.join(run_dir, APPLIED_FILE), {
        "schema": "selfheal-applied.v2", "patch_sha256": report["patch_sha256"],
        "manifest_sha256": report["manifest_sha256"], "applied_at": _now(),
        "files": [{"file": f["file"], "sha256_after": f["sha256_after"]} for f in manifest["files"]],
    })
    print("OK    候选 manifest 已应用（%d 文件·未提交）；请跑 verify_delivery 并走批次提交/部署"
          % len(manifest.get("files", [])))
    return 0


def cmd_revert(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    note = (args.note or "").strip()
    if not note:
        print("FAIL  revert 必须给 --note（门禁红/误报原因）")
        return 1
    try:
        report, manifest = _load_docs(run_dir, (REPORT_FILE, MANIFEST_FILE))
        applied = _read_json(os.path.join(run_dir, APPLIED_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  缺 report/manifest/applied（未 apply 无物可回滚）：%s" % exc)
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    manifest_path = os.path.join(run_dir, MANIFEST_FILE)
    ok = (not os.path.isfile(os.path.join(run_dir, REVERTED_FILE))
          and applied.get("manifest_sha256") == report.get("manifest_sha256")
          and applied.get("patch_sha256") == report.get("patch_sha256")
          and _sha256(manifest_path) == report.get("manifest_sha256")
          and os.path.isfile(patch_path) and _sha256(patch_path) == report.get("patch_sha256"))
    if not ok:
        print("FAIL  已回滚或 sha 链不一致，拒绝 revert")
        return 1
    errs = _manifest_file_errors(repo, manifest, "after")
    if errs:
        print("FAIL  revert 前状态校验失败（文件已漂移）：%s" % "；".join(errs))
        return 1
    rc, msg = _git_apply_check(repo, patch_path, reverse=True)
    if rc != 0:
        print("FAIL  reverse apply --check 失败：%s" % msg)
        return 1
    rc, msg = _git_apply(repo, patch_path, reverse=True)
    if rc != 0:
        print("FAIL  reverse apply 失败：%s" % msg)
        return 1
    before_errs = _manifest_file_errors(repo, manifest, "before")
    if before_errs:
        print("FAIL  revert 后校验失败：%s" % "；".join(before_errs))
        return 1
    _write_json(os.path.join(run_dir, REVERTED_FILE), {
        "schema": "selfheal-reverted.v1", "reason": note,
        "patch_sha256": report["patch_sha256"], "manifest_sha256": report["manifest_sha256"],
        "reverted_at": _now(),
    })
    print("OK    候选 manifest 已回滚（%d 文件恢复 apply 前字节）；reverted.json 已留痕"
          % len(manifest.get("files", [])))
    return 0


def cmd_stats(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    runs = _recent_candidates(repo)
    cands = [r for r in runs if r["scenario"] == SCENARIO][-STOPLINE_WINDOW:]
    reverted = sum(1 for r in cands if r["reverted"])
    print("STATS candidates=%d applied=%d reverted=%d stopline=%s"
          % (len(runs), sum(1 for r in runs if r["applied"]), reverted,
             "active" if stopline_active(repo) else "clear"))
    return 0


def self_test() -> int:
    import tempfile
    failed = 0
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "docs", "11-方案报告", "a"))
        os.makedirs(os.path.join(td, "docs", "03-主题"))
        os.makedirs(os.path.join(td, "docs", "agent", "relay-runs"))
        src = os.path.join(td, "docs", "11-方案报告", "a", "r.md")
        open(src, "w", encoding="utf-8", newline="\n").write("[x](目标.md) `[y](code.md)`\n")
        open(os.path.join(td, "docs", "03-主题", "目标.md"), "w", encoding="utf-8").write("# t\n")
        broken = scan_broken(td, "docs/11-方案报告")
        cases = [
            ("T1 窄扫描命中且跳过行内代码", len(broken) == 1 and broken[0]["line"] == 1),
            ("T2 scope 允许根判定", scope_allowed(td, "docs/11-方案报告")
             and scope_allowed(td, "docs/agent") and not scope_allowed(td, "docs/03-主题")),
            ("T3 禁止面判定", path_forbidden("docs/03-主题/x.md") and path_forbidden("site/index.html")
             and not path_forbidden("docs/11-方案报告/a/r.md")),
            ("T4 治理本体黑名单", path_forbidden("docs/agent/archive-criteria/gates.md")
             and path_forbidden("docs/agent/archive-criteria/pitfalls-topics/css.md")
             and path_forbidden("docs/agent/relay-runs/x/y.json")
             and not path_forbidden("docs/agent/notes.md")),
        ]
        diags, unresolved = diagnose(td, broken)
        cases.append(("T5 唯一同名诊断", len(diags) == 1 and not unresolved
                      and diags[0]["new_target"] == "../../03-主题/目标.md"))
        cases.append(("T6 双轨判定（非仓兜底：11 方案=A / S4=B）",
                      track_of(td, "docs/11-方案报告") == "A"
                      and track_of(td, "docs/S4-学术投稿/06-文献") == "B"))
        anc = _anchor_set("# 一、标题\n## 附录 A 复算\n## Dup\n## Dup\n<a id=\"x\"></a>")
        cases.append(("T7 锚点 slug/重复后缀/显式锚", anc >= {"一标题", "附录-a-复算", "dup", "dup-1", "x"}))
    for label, ok in cases:
        print("%s  %s" % ("PASS" if ok else "FAIL", label))
        failed += 0 if ok else 1
    print("---- %d 例，%d FAIL ----" % (len(cases), failed))
    return 0 if failed == 0 else 1


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Lv.5-2 受控自修正回路（默认不写源文件）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run", help="观察→诊断→生成 manifest+候选 patch→验证（不 apply）")
    p_run.add_argument("--scope", required=True, action="append")
    p_run.add_argument("--scenario", choices=["links", "anchor-drift"], default="links",
                       help="诊断场景：links=相对链接（默认）；anchor-drift=同文件锚点漂移")
    p_run.add_argument("--run", required=True)
    p_run.add_argument("--root", default=None)
    p_run.add_argument("--no-verify", action="store_true")
    p_ver = sub.add_parser("verify", help="Harness：manifest + 策略 + git apply --check + 断链归零")
    p_ver.add_argument("--run", required=True)
    p_ver.add_argument("--root", default=None)
    p_app = sub.add_parser("approve", help="Governor 审批缝隙（绑定 patch+manifest 双 sha）")
    p_app.add_argument("--run", required=True)
    p_app.add_argument("--note", required=True)
    p_ver_root = sub.add_parser("revert", help="门禁红/误报时回滚已 apply 的 manifest 并留痕")
    p_ver_root.add_argument("--run", required=True)
    p_ver_root.add_argument("--note", required=True)
    p_ver_root.add_argument("--root", default=None)
    p_ap = sub.add_parser("apply", help="仅当 verify PASS + 审批 + 双 sha 一致时应用 manifest")
    p_ap.add_argument("--run", required=True)
    p_ap.add_argument("--track", choices=["A", "B", "local"], default=None,
                      help="D2 轨确认：B 轨（local-only）必须 --track B|local 二次确认")
    p_ap.add_argument("--root", default=None)
    p_st = sub.add_parser("stats", help="观察指标：候选/应用/回滚与停线状态")
    p_st.add_argument("--root", default=None)
    args = ap.parse_args(argv)
    handlers = {"run": cmd_run, "verify": cmd_verify, "approve": cmd_approve,
                "apply": cmd_apply, "revert": cmd_revert, "stats": cmd_stats}
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
