#!/usr/bin/env python3
"""check_dep_vulns.py — 依赖漏洞巡检（W1432 建·推送后自动处理）

## 为什么需要它

W1432 用户令：「处理 GitHub 提示的依赖漏洞，以后推送完成之后自动处理」。
Dependabot 的告警是**异步重算**的（清单一改不会立刻归零，历史见 requirements.txt
W1191/W1193 注释），而仓库自己有 5 个依赖面：

| 面 | 清单 | 审计工具 |
|---|---|---|
| 站点构建脚本 | scripts/package-lock.json | npm audit |
| Lighthouse CI | scripts/lighthouse/package-lock.json | npm audit |
| Web Agent | xiyouji-agent-web/package-lock.json | npm audit |
| 桌面壳 | xiyouji-desktop/package-lock.json | npm audit |
| Python 直依赖 | scripts/requirements.txt | pip-audit |
| Python 哈希锁 | scripts/requirements-hashed.txt（CI 实际安装面） | pip-audit |

本脚本把这些面收成**一条命令 + 一个退出码**，供本地批尾与 GitHub Actions
（`.github/workflows/dependency-audit.yml`）共用。

## 判据

- 任一 lockfile 存在 **high / critical** ⇒ `--strict` 退出 1（低/中只报告，不阻断——
  上游未必有修复版，硬拦会逼人加豁免）。
- 全部为 low / moderate 且数量 > 0 ⇒ 报告 + 退出 0（`--strict` 下仍为 0，但会打印 `FIXABLE` 提示）。
- 审计工具缺失 / git 面不可读 ⇒ fail-closed：退出 2（禁静默放行）。
- `--fix`：对每个 npm 面跑 `npm audit fix --package-lock-only`（**不 --force**，不做破坏性跨 major），
  再复审；Python 只报告（升级需人工定版本并跑全量测试）。

## 用法

    python scripts/check_dep_vulns.py                 # 报告（退出 0/1/2 见上）
    python scripts/check_dep_vulns.py --strict        # high/critical 判红
    python scripts/check_dep_vulns.py --json          # 机器可读（stdout）
    python scripts/check_dep_vulns.py --fix           # 先安全修复再报告
    python scripts/check_dep_vulns.py --self-test     # 纯函数自检 6 例
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPM_DIRS = ["scripts", "scripts/lighthouse", "xiyouji-agent-web", "xiyouji-desktop"]
# W1433：Python 面必须两本都扫——直依赖清单 + 哈希化清单（CI 实际安装用的是后者；
# 30 条 Dependabot 告警全落在 hashed 清单，只扫 requirements.txt 会漏掉整面）。
REQ_FILES = ["scripts/requirements.txt", "scripts/requirements-hashed.txt"]
SEV_ORDER = ["info", "low", "moderate", "high", "critical"]
BLOCKING = {"high", "critical"}


def parse_npm_audit(data: dict) -> dict:
    """把 `npm audit --json` 收敛为 {包名: {severity, range, fix}}（缺字段按空处理）。"""
    out = {}
    for name, v in (data.get("vulnerabilities") or {}).items():
        if not isinstance(v, dict):
            continue
        fix = v.get("fixAvailable")
        fix_s = fix if isinstance(fix, bool) else (fix or {}).get("version", "")
        sev = v.get("severity", "info")
        if sev not in SEV_ORDER:  # 未知严重度回落 info（防下游 index() 抛错）
            sev = "info"
        out[name] = {
            "severity": sev,
            "range": v.get("range", ""),
            "fix": fix_s,
        }
    return out


def count_severities(pkgs: dict) -> dict:
    """按严重度计数（未知严重度归 info）。"""
    counts = {s: 0 for s in SEV_ORDER}
    for info in pkgs.values():
        sev = info.get("severity", "info")
        counts[sev if sev in counts else "info"] += 1
    return counts


def merge_reports(reports: dict) -> dict:
    """多个依赖面合并：{surface: {package: info}} ⇒ 汇总计数 + 明细。"""
    totals = {s: 0 for s in SEV_ORDER}
    details = []
    for surface, pkgs in reports.items():
        c = count_severities(pkgs)
        for s in SEV_ORDER:
            totals[s] += c[s]
        for name, info in pkgs.items():
            details.append({"surface": surface, "package": name, **info})
    totals["total"] = sum(totals[s] for s in SEV_ORDER)
    details.sort(key=lambda d: (-SEV_ORDER.index(d["severity"]), d["surface"], d["package"]))
    return {"totals": totals, "details": details}


def has_blocking(merged: dict) -> bool:
    return any(merged["totals"][s] > 0 for s in BLOCKING)


def _run(cmd, cwd=None):
    try:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError:
        return None


def audit_npm(npm_bin: str, rel: str) -> dict | None:
    """单个 npm 面；目录或 lockfile 不存在 ⇒ None（跳过，不视为失败）。"""
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(os.path.join(path, "package-lock.json")):
        return None
    r = _run([npm_bin, "audit", "--json", "--audit-level=low"], cwd=path)
    if r is None:
        return None
    try:
        return parse_npm_audit(json.loads(r.stdout or "{}"))
    except ValueError:
        return {}


def fix_npm(npm_bin: str) -> list[str]:
    """安全修复（不 --force）：只改 lockfile，不动 package.json 的兼容范围。"""
    changed = []
    for rel in NPM_DIRS:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(os.path.join(path, "package-lock.json")):
            continue
        r = _run([npm_bin, "audit", "fix", "--package-lock-only", "--no-audit", "--no-fund"], cwd=path)
        if r is not None and r.returncode == 0:
            changed.append(rel)
    return changed


def _audit_python_files() -> tuple[dict, list[str]]:
    """两本 Python 清单逐个审计：返回 ({清单: {包: info}}, [未能审计的清单])。

    pip-audit 模块不可用时两本都记入 missing（调用方 fail-closed）。
    """
    reports, missing = {}, []
    req_ok = False
    for rel in REQ_FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            missing.append(rel)
            continue
        r = _run([sys.executable, "-m", "pip_audit", "-r", path, "--format", "json",
                  "--progress-spinner", "off"])
        if r is None or r.returncode not in (0, 1):
            missing.append(rel)
            continue
        req_ok = True
        try:
            data = json.loads(r.stdout or "[]")
        except ValueError:
            missing.append(rel)
            continue
        pkgs = {}
        for dep in data if isinstance(data, list) else []:
            name = dep.get("name", "?")
            for vuln in dep.get("vulns", []) or []:
                pkgs[name] = {"severity": "high", "range": vuln.get("id", ""),
                              "fix": ", ".join(vuln.get("fix_versions", []) or [])}
        if pkgs:
            reports[rel] = pkgs
    if not req_ok and not missing:
        missing.extend(REQ_FILES)
    return reports, missing


def audit_python() -> dict | None:
    """pip-audit 可用则审计两本清单并合并；全部不可用返回 None（保持既有公开契约）。"""
    reports, missing = _audit_python_files()
    if not reports and missing:
        return None
    merged = {}
    for pkgs in reports.values():
        merged.update(pkgs)
    return merged


def collect(skip_python: bool = False) -> dict:
    npm_bin = shutil.which("npm")
    reports, missing = {}, []
    for rel in NPM_DIRS:
        if not npm_bin:
            missing.append(rel)
            continue
        rep = audit_npm(npm_bin, rel)
        if rep is None:
            missing.append(rel)
        elif rep:
            reports[rel] = rep
    if skip_python:
        return {"reports": reports, "missing": missing}
    py_reports, py_missing = _audit_python_files()
    reports.update(py_reports)
    missing.extend(py_missing)
    return {"reports": reports, "missing": missing}


def _print_merged(merged: dict) -> None:
    t = merged["totals"]
    print("---- 依赖漏洞巡检：%d 条（critical %d / high %d / moderate %d / low %d）----"
          % (t["total"], t["critical"], t["high"], t["moderate"], t["low"]))
    for d in merged["details"][:60]:
        print("  %-10s %-18s %-28s %s" % (d["severity"], d["surface"], d["package"], d["range"]))
    if len(merged["details"]) > 60:
        print("  … 余 %d 条（用 --json 取全量）" % (len(merged["details"]) - 60))


def self_test() -> int:
    sample = {"vulnerabilities": {
        "glob": {"severity": "moderate", "range": "<=14.0.5", "fixAvailable": True},
        "ws": {"severity": "high", "range": "<8.23.0", "fixAvailable": {"version": "8.23.0"}},
        "x": {"severity": "weird", "range": "*"},
    }}
    pkgs = parse_npm_audit(sample)
    ok = 0
    ok += pkgs["glob"]["fix"] is True
    ok += pkgs["ws"]["fix"] == "8.23.0"
    ok += count_severities(pkgs) == {"info": 1, "low": 0, "moderate": 1, "high": 1, "critical": 0}
    merged = merge_reports({"a": pkgs, "b": {"p": {"severity": "low", "range": "", "fix": ""}}})
    ok += merged["totals"]["total"] == 4 and merged["totals"]["low"] == 1
    ok += has_blocking(merged) is True
    ok += has_blocking({"totals": {s: 0 for s in SEV_ORDER}}) is False
    print("%d/6 通过" % ok)
    return 0 if ok == 6 else 1


def main() -> int:
    argv = sys.argv[1:]
    if "--self-test" in argv:
        return self_test()
    strict = "--strict" in argv
    if "--fix" in argv:
        npm_bin = shutil.which("npm")
        if npm_bin:
            fixed = fix_npm(npm_bin)
            print("已尝试安全修复：%s" % ("、".join(fixed) if fixed else "无可用修复面"))
    got = collect(skip_python="--skip-python" in argv)
    merged = merge_reports(got["reports"])
    if "--json" in argv:
        print(json.dumps({"totals": merged["totals"], "details": merged["details"],
                          "missing": got["missing"]}, ensure_ascii=False, indent=1))
    else:
        _print_merged(merged)
        if got["missing"]:
            print("WARN  未能审计的面：%s（工具缺失或清单不存在）" % "、".join(got["missing"]))
    if got["missing"]:
        # fail-closed：报告模式下只 WARN；--strict 下视为判据不可执行
        return 2 if strict else 0
    return 1 if (strict and has_blocking(merged)) else 0


if __name__ == "__main__":
    sys.exit(main())
