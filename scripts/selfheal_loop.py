#!/usr/bin/env python3
"""selfheal_loop.py — Lv.5-1 非生产窄场景自修正回路（候选 patch + 人工审批缝隙）。

## 定位（W1489）

只处理一个窄场景：**非正文治理/报告目录内的相对链接断链**（目标以 `.md`/`.html` 结尾）。
流程固定五段：观察（扫描断链）→ 诊断（按同名文件唯一定位）→ 生成候选 patch（只写 run 目录，
**不碰源文件**）→ Harness 验证（git apply --check + 打补丁后范围内断链归零 + 策略检查）→
提交候选 patch 等待人工审批。

## 硬边界（Lv.5-1 用户令：别碰正文/数据）

- 允许根：`docs/11-方案报告`、`docs/agent`、`docs/10-方法论沉淀`、`docs/S4-学术投稿/06-文献`、`docs/S4-学术投稿/02-大纲与规划`（治理/报告/文献索引/大纲规划类非正文资产）。
- 禁止面：`docs/01-`~`docs/06-`（解读正文）、`dataset/`、`site/`、`source/` 一律拒改（policy 断言）。
- 审批缝隙：`apply` 必须同时存在 `verify.json`(PASS) + `approve.json`（Governor 显式审批且
  patch sha256 对得上）；本脚本自身不调用 `approve`/`apply`，部署仍走批次门禁与人工提交。
- 调度器/回路只写 run 目录（`docs/agent/relay-runs/` 下）；未审批前源文件逐字节不变。

## 用法

    python scripts/selfheal_loop.py run --scope docs/11-方案报告 --run docs/agent/relay-runs/<run>
    python scripts/selfheal_loop.py verify --run docs/agent/relay-runs/<run>
    python scripts/selfheal_loop.py approve --run docs/agent/relay-runs/<run> --note "<Governor 理由>"
    python scripts/selfheal_loop.py apply --run docs/agent/relay-runs/<run>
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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RELAY_ROOT = os.path.join(ROOT, "docs", "agent", "relay-runs")
SCENARIO = "internal-relative-links"
SCHEMA = "selfheal.v1"
# W1493（用户 2026-12-17 令）扩面冻结：允许根固定为下列 5 条，不再新增；新增根/新诊断类别须走
# Lv.5-2 设计审批（协议 §十）并同步修订冻结守卫单测（tests/unit/test_selfheal_loop.py）。
ALLOWED_ROOTS = ("docs/11-方案报告", "docs/agent", "docs/10-方法论沉淀", "docs/S4-学术投稿/06-文献", "docs/S4-学术投稿/02-大纲与规划")
FORBIDDEN_PREFIXES = (
    "docs/01-", "docs/02-", "docs/03-", "docs/04-", "docs/05-", "docs/06-",
    "dataset/", "site/", "source/", "archive/",
)
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
PATCH_FILE = "candidate.patch"
REPORT_FILE = "report.json"
VERIFY_FILE = "verify.json"
APPROVE_FILE = "approve.json"
APPLIED_FILE = "applied.json"


def _now() -> str:
    return datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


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


def path_forbidden(rel: str) -> bool:
    rel = _posix(os.path.normpath(rel))
    return any(rel == p.rstrip("/") or rel.startswith(p) for p in FORBIDDEN_PREFIXES)


def _iter_scope_files(repo_root: str, scope_rel: str):
    top = os.path.join(repo_root, scope_rel)
    for dirpath, _dirs, files in os.walk(top):
        for fn in sorted(files):
            if fn.endswith((".md", ".html")):
                full = os.path.join(dirpath, fn)
                yield _posix(os.path.relpath(full, repo_root)), full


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


def _git_apply_check(repo_root: str, patch_path: str) -> tuple:
    p = subprocess.run(["git", "apply", "--check", patch_path], cwd=repo_root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def _policy_check(repo_root: str, scope_rel: str, diags: list) -> tuple:
    errs = []
    if not scope_allowed(repo_root, scope_rel):
        errs.append("scope 不在允许根（%s）内：%s" % ("/".join(ALLOWED_ROOTS), scope_rel))
    for d in diags:
        if path_forbidden(d["file"]) or path_forbidden(d["resolved_candidate"]):
            errs.append("触碰禁止面（正文/数据/site）：%s → %s" % (d["file"], d["resolved_candidate"]))
    return errs


def cmd_run(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    if os.path.commonpath([os.path.realpath(run_dir), os.path.realpath(os.path.join(repo, "docs", "agent", "relay-runs"))]) \
            != os.path.realpath(os.path.join(repo, "docs", "agent", "relay-runs")):
        print("FAIL  run 目录必须位于 docs/agent/relay-runs/ 内（任务记忆边界）")
        return 1
    if not scope_allowed(repo, args.scope):
        print("FAIL  scope 越出 Lv.5-1 允许根（%s）：%s" % ("/".join(ALLOWED_ROOTS), args.scope))
        return 1
    os.makedirs(run_dir, exist_ok=True)
    broken = scan_broken(repo, args.scope)
    diags, unresolved = diagnose(repo, broken)
    overrides = _apply_diags_virtual(repo, diags)
    patch = build_patch(repo, overrides)
    patch_path = os.path.join(run_dir, PATCH_FILE)
    with open(patch_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(patch)
    report = {
        "schema": SCHEMA, "scenario": SCENARIO, "scope": _posix(os.path.normpath(args.scope)),
        "observed_at": _now(), "broken_found": broken, "diagnoses": diags, "unresolved": unresolved,
        "patch_ref": PATCH_FILE, "patch_sha256": _sha256(patch_path),
        "policy": {"non_production_assets": True, "allowed_roots": list(ALLOWED_ROOTS)},
        "status": "candidate_pending_approval",
    }
    _write_json(os.path.join(run_dir, REPORT_FILE), report)
    print("OBSERVE broken=%d resolved=%d unresolved=%d" % (len(broken), len(diags), len(unresolved)))
    for d in diags:
        print("  FIX %s:%s %s -> %s" % (d["file"], d["line"], d["old_target"], d["new_target"]))
    if args.no_verify:
        return 0
    return cmd_verify(argparse.Namespace(run=run_dir, root=repo))


def cmd_verify(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    try:
        report = _read_json(os.path.join(run_dir, REPORT_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  读取 report.json 失败：%s" % exc)
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    if not os.path.isfile(patch_path) or _sha256(patch_path) != report.get("patch_sha256"):
        print("FAIL  candidate.patch 缺失或 sha256 与 report 不一致")
        return 1
    errs = _policy_check(repo, report["scope"], report["diagnoses"])
    overrides = {}
    try:
        overrides = _apply_diags_virtual(repo, report["diagnoses"])
    except (ValueError, OSError) as exc:
        errs.append(str(exc))
    remaining = scan_broken(repo, report["scope"], overrides) if not errs else ["<skipped>"]
    rc, msg = _git_apply_check(repo, patch_path)
    if rc != 0:
        errs.append("git apply --check 失败：%s" % msg)
    verdict = "PASS" if (not errs and not remaining and not report.get("unresolved")) else "FAIL"
    doc = {
        "schema": "selfheal-verify.v1", "scenario": SCENARIO, "scope": report["scope"],
        "patch_sha256": report["patch_sha256"], "broken_before": len(report["broken_found"]),
        "broken_after": len(remaining) if remaining != ["<skipped>"] else -1,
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
        report = _read_json(os.path.join(run_dir, REPORT_FILE))
        verify = _read_json(os.path.join(run_dir, VERIFY_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  缺 report/verify：%s" % exc)
        return 1
    if verify.get("verdict") != "PASS" or verify.get("patch_sha256") != report.get("patch_sha256"):
        print("FAIL  verify 未 PASS 或 patch sha256 不一致，不得审批")
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    if not os.path.isfile(patch_path) or _sha256(patch_path) != report["patch_sha256"]:
        print("FAIL  candidate.patch 已被改动（sha 不符）")
        return 1
    _write_json(os.path.join(run_dir, APPROVE_FILE), {
        "schema": "selfheal-approval.v1", "approved_by": "human-governor", "note": note,
        "patch_sha256": report["patch_sha256"], "approved_at": _now(),
    })
    print("OK    已记录 Governor 审批（%s）；apply 前源文件仍未被修改" % note)
    return 0


def cmd_apply(args) -> int:
    repo = os.path.abspath(args.root or ROOT)
    run_dir = os.path.abspath(args.run)
    try:
        report = _read_json(os.path.join(run_dir, REPORT_FILE))
        verify = _read_json(os.path.join(run_dir, VERIFY_FILE))
        approve = _read_json(os.path.join(run_dir, APPROVE_FILE))
    except (OSError, json.JSONDecodeError) as exc:
        print("FAIL  缺 report/verify/approve（未过审批缝隙不得 apply）：%s" % exc)
        return 1
    sha = report.get("patch_sha256")
    if not (verify.get("verdict") == "PASS" and verify.get("patch_sha256") == sha
            and approve.get("patch_sha256") == sha):
        print("FAIL  审批/验证 sha 不一致，拒绝 apply")
        return 1
    patch_path = os.path.join(run_dir, PATCH_FILE)
    if _sha256(patch_path) != sha:
        print("FAIL  candidate.patch 与审批版本不一致，拒绝 apply")
        return 1
    rc, msg = _git_apply_check(repo, patch_path)
    if rc != 0:
        print("FAIL  git apply --check 失败：%s" % msg)
        return 1
    p = subprocess.run(["git", "apply", patch_path], cwd=repo, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        print("FAIL  git apply 失败：%s" % (p.stdout + p.stderr).strip())
        return 1
    _write_json(os.path.join(run_dir, APPLIED_FILE), {
        "schema": "selfheal-applied.v1", "patch_sha256": sha, "applied_at": _now(),
    })
    print("OK    候选 patch 已应用（未提交）；请跑 verify_delivery 并走批次提交/部署")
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
        ]
        diags, unresolved = diagnose(td, broken)
        cases.append(("T4 唯一同名诊断", len(diags) == 1 and not unresolved
                      and diags[0]["new_target"] == "../../03-主题/目标.md"))
    for label, ok in cases:
        print("%s  %s" % ("PASS" if ok else "FAIL", label))
        failed += 0 if ok else 1
    print("---- %d 例，%d FAIL ----" % (len(cases), failed))
    return 0 if failed == 0 else 1


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--self-test" in argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Lv.5-1 窄场景自修正候选回路（默认不写源文件）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run", help="观察→诊断→生成候选 patch→验证（不 apply）")
    p_run.add_argument("--scope", required=True)
    p_run.add_argument("--run", required=True)
    p_run.add_argument("--root", default=None)
    p_run.add_argument("--no-verify", action="store_true")
    p_ver = sub.add_parser("verify", help="Harness：git apply --check + 打补丁后范围内断链归零")
    p_ver.add_argument("--run", required=True)
    p_ver.add_argument("--root", default=None)
    p_app = sub.add_parser("approve", help="Governor 审批缝隙（记录审批，不改源文件）")
    p_app.add_argument("--run", required=True)
    p_app.add_argument("--note", required=True)
    p_app.add_argument("--root", default=None)
    p_ap = sub.add_parser("apply", help="仅当 verify PASS 且有 Governor 审批时应用候选 patch")
    p_ap.add_argument("--run", required=True)
    p_ap.add_argument("--root", default=None)
    args = ap.parse_args(argv)
    handlers = {"run": cmd_run, "verify": cmd_verify, "approve": cmd_approve, "apply": cmd_apply}
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
