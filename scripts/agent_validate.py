#!/usr/bin/env python3
"""agent_validate.py — Validation Harness phase-2：双门禁适配器（W1396 建 / W1398 扩面）。

## 定位（必读）

**聚合器原型，不是门禁**；退出码镜像底层（0 绿 / 1 红 / 2 基础设施缺失）。
只做三件事：调用一条既有判据 → 把输出转成结构化记录 → 按需落盘。
不改判定、不改 CI、不改钩子、不 commit、不 push。

phase-2 注册两项：doc-sync（第 31 槽）/ a11y（第 14 槽）。不是完整 H1 聚合器。
扩面 = 在 CHECKS 加一行 + 必要时写一个归一函数（如 a11y_result），不改判据本体。

## 只读契约（W1396 用户令）

- `--json` 只写 stdout，**默认零写盘**；
- 只有显式 `--out <path>` 才落盘（临时文件 + os.replace 原子写）；
- `--no-out` 为显式声明，与默认等价；`--list` / `--self-test` 恒不写盘。

## 用法

    python scripts/agent_validate.py --list
    python scripts/agent_validate.py --gate doc-sync
    python scripts/agent_validate.py --gate doc-sync --json
    python scripts/agent_validate.py --gate doc-sync --json --out tmpe/harness_last.json
    python scripts/agent_validate.py --gate a11y --json
    python scripts/agent_validate.py --self-test

## 结构化契约（harness.v1）

    记录：{check, slot, file, line, precision, message, fix_hint, anchor}
      - file / line 允许 None（提取不到不猜）；
      - precision ∈ exact（file+line）/ partial（仅 file）/ none；
      - 未知判据 code 走 FIX_HINTS 的通用 fallback，不抛 KeyError（T7）。
    信封：{schema, gate, slot, head, dirty, ran_at, exit, verdict, count,
           records, unattributed, notes, summary}

## 数据源

`scripts/check_doc_sync.py --check --json`（键 issues/notes）与
`scripts/a11y_audit.py --dir site --format json --quiet`（键 summary/findings），
均与 verify_delivery 挂槽同实参。判据 stdout 可能混有 NOTE / 汇总行，JSON 在**末行** ⇒
从末行向前找首个含该门禁必需键的可解析 JSON；找不到即 exit 2（fail-closed）。
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = "harness.v1"

# ---------------------------------------------------------------------------
# 注册表：phase-1 仅一项。args 是该判据的机器通道（--json 必须保留）。
# ---------------------------------------------------------------------------
CHECKS = {
    "doc-sync": {
        "slot": 31,
        "script": "check_doc_sync.py",
        "args": ("--check", "--json"),
        "timeout": 180,
        "anchor": "docs/agent/gates.md（第 31 槽）",
        "title": "文档口径体检",
        "json_keys": ("issues", "notes"),
    },
    "a11y": {
        "slot": 14,
        "script": "a11y_audit.py",
        "args": ("--dir", "site", "--format", "json", "--quiet"),
        "timeout": 300,
        "anchor": "docs/agent/gates.md（第 14 槽）",
        "title": "a11y 对比度与全规则 P1 锁",
        # 与 verify_delivery._gate_a11y 同实参；脚本自身 rc 只覆盖 P0，
        # 门禁语义（P0+P1 与全规则 P1 锁）由 a11y_adapter 复算，不改判据本体。
        "json_keys": ("summary", "findings"),
    },
}

# 判据 code → 处置提示（C1-C8 有专用提示；C9/C10 及未来 code 走 FALLBACK，见 T7）。
FIX_HINTS = {
    "C1": "README 抬头（W/日期）与 CHANGELOG 顶段对齐；或给该行加 doc-sync:exempt 豁免",
    "C2": "HANDOVER 头链链首 W 与 CHANGELOG 顶段对齐",
    "C3": "AGENTS 门禁清单上限与 gates.md/verify 实况对齐（84 槽）",
    "C4": "本批四件套/文件清单/台账 hash 与 git 事实对齐（见 gates.md 第 31 槽 C4 各支）",
    "C5": "跑 py -3 scripts/stats.py --w <批号> 刷新口径；禁手改 <!--stats:KEY--> 标记",
    "C6": "三处版本行 desc 段去掉 · ； — 分隔符",
    "C7": "首页展示块与 stats.json 权威值对拍后同步",
    "C8": "删除级联插入造成的同段重复行，保留一份",
}
FALLBACK_HINT = (
    "该判据无专用处置提示——读 docs/agent/gates.md（第 31 槽）对应支；"
    "不要用豁免/白名单把红灯压绿（铁律 15）"
)

# a11y 规则 → 处置提示（E2-2 为现役 P0/P1 阻断高频；其余走通用 fallback）。
A11Y_FIX_HINTS = {
    "E2-2": "对比度不足：WCAG 2.2 AA 正文 ≥4.5:1 / 大文本 ≥3:1；修前景色或底色，不降阈值",
}
A11Y_FALLBACK_HINT = (
    "该 a11y 规则无专用处置提示——读 docs/agent/gates.md（第 14 槽）与 DESIGN.md；"
    "P0/P1 必须修，不许用基线或豁免压绿（铁律 15）"
)

RE_CODE = re.compile(r"^([A-Z]\d+[a-z]?(?:-[a-z])?)\s*:")
# 只认文档/数据面（md/html/json/css/js/yaml）。刻意不含 .py：判据消息里的
# 「python scripts/stats.py …」是处置命令，不是违规文件（W1396 实测误归因）。
# 第二支为根目录 md 通式（pitfalls.md / TODOS.md / DESIGN.md 等），前置断言防嵌套误吞。
RE_FILE = re.compile(
    r"((?:docs|site|scripts|tests|archive|dataset|source|\.github)/[\w.\\/\-]+\.(?:md|html|json|css|js|ya?ml))"
    r"|(?<![/\w])([A-Za-z][\w.-]*\.md)"
)
RE_LINE_PAIR = re.compile(r"L(\d+)\s*与\s*L(\d+)")  # C8：第一个是前次，第二个是违规行
RE_LINE = re.compile(r"(?:L|行\s*)(\d+)")


class InfraError(RuntimeError):
    """判据不可执行 / 机器通道失效（→ exit 2，不冒充通过）。"""


def _now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _git(*args: str) -> str:
    try:
        p = subprocess.run(
            ["git", "-c", "core.quotePath=false", *args],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
        )
        return (p.stdout or "").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def code_of(issue: str) -> str:
    """取判据 code（C4-b / C8 …）；无 code 返回空串。"""
    m = RE_CODE.match(issue or "")
    return m.group(1) if m else ""


def locate(code: str, message: str) -> tuple:
    """提取 (file, line, precision)。提取不到即 None——不猜、不编造。

    Windows 反斜杠路径先归一为 /，否则 (?<![/\\w]) 前置断言会把嵌套路径误判为根文件。
    """
    msg = (message or "").replace("\\", "/")
    mf = RE_FILE.search(msg)
    path = (mf.group(1) or mf.group(2)) if mf else None
    line = None
    mp = RE_LINE_PAIR.search(msg)
    if code.startswith("C8") and mp:
        line = int(mp.group(2))
    else:
        ml = RE_LINE.search(msg)
        if ml:
            line = int(ml.group(1))
    # 只有行号没有文件也算 partial——不能标 none 后从 unattributed 中消失。
    precision = "exact" if path and line else ("partial" if path or line else "none")
    return path, line, precision


def fix_hint(code: str) -> str:
    """code → 处置提示；未知 code 回落通用提示（T7：无 KeyError）。

    变体归一：C5d / C5e → C5；C4-b → C4（判据族的处置同源）。
    """
    m = re.match(r"[A-Z]\d+", code or "")
    return FIX_HINTS.get(m.group(0) if m else "", FALLBACK_HINT)


def to_record(name: str, spec: dict, issue: str) -> dict:
    code = code_of(issue)
    path, line, precision = locate(code, issue)
    return {
        "check": "%s/%s" % (name, code or "NA"),
        "slot": spec["slot"],
        "file": path,
        "line": line,
        "precision": precision,
        "message": issue,
        "fix_hint": fix_hint(code),
        "anchor": spec["anchor"],
    }


def a11y_result(name: str, spec: dict, payload: dict, script_rc: int) -> dict:
    """a11y 归一：记录 P0/P1 findings，并按第 14 槽语义复算门禁退出码。

    a11y_audit 自身 rc 仅覆盖 P0；verify 第 14 槽还拦 E2-2 的 P0+P1 与全规则 P1 锁。
    这里复算同一判据（只引用语义、不改判据本体），避免「脚本绿但门禁红」的假绿。
    """
    summary = payload.get("summary")
    e22 = summary.get("E2-2") if isinstance(summary, dict) else None
    if not isinstance(e22, dict):
        raise InfraError("a11y 汇总缺 summary.E2-2 结构（判据不可执行·fail-closed）")
    p01 = (e22.get("P0", 0) or 0) + (e22.get("P1", 0) or 0)
    p1_all = sum((v.get("P1", 0) or 0) for v in summary.values() if isinstance(v, dict))
    records = []
    notes = []
    nonblocking = {}
    for f in payload.get("findings") or []:
        if not isinstance(f, dict):
            continue
        sev = str(f.get("severity") or "")
        rule = str(f.get("rule_id") or "NA")
        line = f.get("line")
        line = int(line) if isinstance(line, (int, str)) and str(line).isdigit() else None
        path = (f.get("file") or "").replace("\\", "/") or None
        rec = {
            "check": "%s/%s/%s" % (name, rule, sev),
            "slot": spec["slot"],
            "file": path,
            "line": line,
            "precision": "exact" if path and line else ("partial" if path or line else "none"),
            "message": str(f.get("message") or ""),
            "fix_hint": A11Y_FIX_HINTS.get(rule, A11Y_FALLBACK_HINT),
            "anchor": spec["anchor"],
        }
        if sev in ("P0", "P1"):
            records.append(rec)
        else:
            # 非阻断项按规则聚合计数，不逐条进 notes（实测 12430 条会淹没 Agent）。
            key = "%s/%s" % (rule, sev)
            nonblocking[key] = nonblocking.get(key, 0) + 1
    if nonblocking:
        top = sorted(nonblocking.items(), key=lambda kv: -kv[1])[:10]
        notes.append("a11y 非阻断项 %d 条（P2/P3·按规则聚合）：%s"
                     % (sum(nonblocking.values()),
                        "、".join("%s×%d" % (k, v) for k, v in top)))
    # summary 报了 P1 但 findings 未带该级（判据形态漂移）⇒ 补一条可追溯记录，防静默失明。
    if p1_all and not any(r["check"].endswith("/P1") for r in records):
        records.append({
            "check": "%s/summary/P1" % name, "slot": spec["slot"], "file": None, "line": None,
            "precision": "none",
            "message": "全规则 P1 合计 %d（findings 未携带 P1 明细·W1322 锁）" % p1_all,
            "fix_hint": A11Y_FALLBACK_HINT, "anchor": spec["anchor"],
        })
    gate_rc = 1 if (p01 or p1_all) else script_rc
    return {"rc": gate_rc, "records": records, "notes": notes}


def _json_ok(obj, required_keys):
    return isinstance(obj, dict) and set(required_keys) <= set(obj)


def last_json_line(stdout: str, required_keys: tuple = ("issues", "notes")) -> dict:
    """取含 required_keys 的 JSON；先试整体（缩进多行），再试末行（混合流）；失败 → InfraError。

    doc-sync 的 JSON 在末行，a11y_audit --format json 用 indent=2 输出多行——
    两种形态都要吃，否则「判据绿但 Harness ERROR」= 假红灯（W1398 实证）。
    """
    text = (stdout or "").strip()
    lines = text.splitlines()
    # 从后往前找 JSON 起点：先试整体，再试「该行起至末尾」的多行块，最后试单行。
    probes = [text]
    probes.extend(lines[-1:])  # doc-sync 单行末行
    # 只认行首 '{'（顶层 JSON 起点），避免缩进子对象导致 O(n²) 候选拼接。
    for i in range(len(lines) - 1, -1, -1):
        if lines[i].startswith("{"):
            probes.append("\n".join(lines[i:]))
    for cand in probes:
        try:
            obj = json.loads(cand)
        except ValueError:
            continue
        if _json_ok(obj, required_keys):
            return obj
    raise InfraError(
        "判据 stdout 无合规 JSON（缺 %s·判据崩溃或通道失效）" % "/".join(required_keys))


def _subprocess_runner(cmd: list, timeout: int) -> tuple:
    env = dict(os.environ)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        p = subprocess.run(
            cmd, cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, env=env,
        )
    except subprocess.TimeoutExpired as exc:
        raise InfraError("判据超时（%ss）：%s" % (timeout, " ".join(cmd))) from exc
    except (OSError, subprocess.SubprocessError) as exc:
        raise InfraError("判据无法执行（%s）：%s" % (type(exc).__name__, " ".join(cmd))) from exc
    return p.returncode, p.stdout or "", p.stderr or ""


def run_gate(name: str, runner=None) -> dict:
    """调用一条判据并归因。runner 可注入（单测不跑真门禁）。"""
    spec = CHECKS[name]
    script = os.path.join(HERE, spec["script"])
    if not os.path.isfile(script):
        raise InfraError("判据脚本缺失：%s（fail-closed）" % spec["script"])
    runner = runner or _subprocess_runner
    rc, stdout, _stderr = runner([sys.executable, script, *spec["args"]], spec["timeout"])
    payload = last_json_line(stdout, spec.get("json_keys", ("issues", "notes")))
    if name == "a11y":
        return a11y_result(name, spec, payload, rc)
    issues = payload.get("issues") or []
    notes = payload.get("notes") or []
    return {"rc": rc, "records": [to_record(name, spec, i) for i in issues], "notes": notes}


def envelope(name: str, result: dict) -> dict:
    records = result["records"]
    by_code = {}
    by_precision = {}
    for r in records:
        key = r["check"].split("/", 1)[1]
        by_code[key] = by_code.get(key, 0) + 1
        by_precision[r["precision"]] = by_precision.get(r["precision"], 0) + 1
    rc = result["rc"]
    return {
        "schema": SCHEMA,
        "gate": name,
        "slot": CHECKS[name]["slot"],
        "head": _git("rev-parse", "--short", "HEAD"),
        "dirty": bool(_git("status", "--porcelain")),
        "ran_at": _now(),
        "exit": 0 if rc == 0 else 1,
        "verdict": "PASS" if rc == 0 else "FAIL",
        "count": len(records),
        "records": records,
        "unattributed": [r["message"] for r in records if not (r["file"] or r["line"])],
        "notes": result["notes"],
        "summary": {"by_code": by_code, "by_precision": by_precision},
    }


def error_envelope(name: str, exc: Exception) -> dict:
    return {
        "schema": SCHEMA, "gate": name, "slot": CHECKS.get(name, {}).get("slot"),
        "head": _git("rev-parse", "--short", "HEAD"), "dirty": bool(_git("status", "--porcelain")),
        "ran_at": _now(), "exit": 2, "verdict": "ERROR", "count": 0, "records": [],
        "unattributed": [], "notes": [], "summary": {}, "error": "%s: %s" % (type(exc).__name__, exc),
    }


def write_out(path: str, data: dict) -> None:
    """显式 --out 才走这里：临时文件 + os.replace（同分区原子）。"""
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    tmp = "%s.tmp.%d" % (path, os.getpid())
    # 不新增显式 raise（api_diff 视异常签名变化为破坏性）——OSError 自然上抛，main 统一转 ERROR。
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def render_human(env: dict) -> str:
    lines = ["== Validation Harness · %s（第 %s 槽）==" % (env["gate"], env["slot"])]
    lines.append("%-5s %d 条结构化错误（%d 条 NOTE）"
                 % (env["verdict"], env["count"], len(env.get("notes") or [])))
    for i, r in enumerate(env["records"], 1):
        loc = "%s:%s" % (r["file"] or "（未定位）", r["line"] if r["line"] is not None else "-")
        lines.append("  %d) [%s] %s" % (i, r["check"], loc))
        lines.append("     %s" % r["message"])
        lines.append("     fix: %s" % r["fix_hint"])
    if env.get("error"):
        lines.append("ERROR %s" % env["error"])
    lines.append("---- harness：%s（exit %d）----" % (env["verdict"], env["exit"]))
    return "\n".join(lines)


def _self_test() -> int:
    """T1-T7：纯函数 + 注入 runner；不跑真门禁、不写盘。"""
    cases = []

    def case(name, fn):
        try:
            cases.append((name, bool(fn()), ""))
        except Exception as exc:  # noqa: BLE001 — 自测要把异常变成 FAIL 行
            cases.append((name, False, "%s: %s" % (type(exc).__name__, exc)))

    case("T1 混合流取末行 JSON", lambda: last_json_line(
        'NOTE  x\n---- 汇总 ----\n{"issues": [], "notes": []}') == {"issues": [], "notes": []})
    case("T2 末行不可解析即 InfraError", lambda: _raises(lambda: last_json_line("no json here")))
    case("T3 C8 行号取第二个", lambda: locate("C8", "C8: HANDOVER.md 同段重复（L42 与 L48 相隔 6 行）")
         == ("HANDOVER.md", 48, "exact"))
    case("T4 无位置信息 → null/none", lambda: locate("C1", "C1: README 未解析出抬头句")
         == (None, None, "none"))
    case("T5 C1-C8 fix_hint 全覆盖", lambda: all(k in FIX_HINTS for k in
                                                 ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8")))
    case("T6 rc=1 → FAIL/exit1", lambda: _fake_envelope(1)["verdict"] == "FAIL"
         and _fake_envelope(1)["exit"] == 1)
    case("T7 未知 code 不崩且用 fallback", lambda: _unknown_code_ok())
    case("T8 信封 schema 键齐全", lambda: set(envelope("doc-sync", {"rc": 0, "records": [], "notes": []}))
         >= {"schema", "gate", "slot", "head", "dirty", "ran_at", "exit", "verdict",
             "count", "records", "unattributed", "notes", "summary"})
    case("T9 C5d 变体 code 归一", lambda: code_of("C5d: x") == "C5d"
         and fix_hint("C5d") == FIX_HINTS["C5"])
    case("T10 处置命令路径不误归因", lambda: locate(
        "C5d", "C5d: stats.json 漂移——重跑 python scripts/stats.py --w W1396")[0] is None)
    case("T11 反斜杠嵌套路径归一", lambda: locate(
        "C8", r"C8: docs\agent\gates.md 同段重复（L42 与 L48）")[:2]
        == ("docs/agent/gates.md", 48))
    case("T12 仅行号也算 partial", lambda: locate("C3", "C3: 第 L12 行漂移")[2] == "partial")
    case("T13 无 issues/notes 的 JSON 不采信", lambda: _raises(
        lambda: last_json_line('{"comment": "not a gate result"}')))
    case("T14 仅行号不落 unattributed", lambda: envelope(
        "doc-sync", {"rc": 1, "records": [to_record("doc-sync", CHECKS["doc-sync"], "C3: L12")],
                     "notes": []})["unattributed"] == [])

    bad = 0
    for name, ok, err in cases:
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  -> " + err) if err else ""))
        bad += 0 if ok else 1
    print("---- agent_validate self-test：%d/%d 通过 ----" % (len(cases) - bad, len(cases)))
    return 1 if bad else 0


def _raises(fn) -> bool:
    try:
        fn()
    except InfraError:
        return True
    return False


def _fake_envelope(rc: int) -> dict:
    issues = '{"issues": ["C8: HANDOVER.md 同段重复（L42 与 L48）"], "notes": []}'
    return envelope("doc-sync", run_gate("doc-sync", runner=lambda cmd, t: (rc, issues, "")))


def _unknown_code_ok() -> bool:
    rec = to_record("doc-sync", CHECKS["doc-sync"], "Z99: 未来新增判据")
    return rec["fix_hint"] == FALLBACK_HINT and rec["check"] == "doc-sync/Z99"


def _print_list() -> None:
    print("%-10s %-6s %-24s %s" % ("gate", "slot", "script", "anchor"))
    for name, spec in CHECKS.items():
        print("%-10s %-6s %-24s %s" % (name, spec["slot"], spec["script"], spec["anchor"]))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Validation Harness phase-2：doc-sync / a11y 双门禁适配器（聚合器原型，不是门禁；"
                    "退出码镜像底层：0 绿 / 1 红 / 2 基础设施缺失）")
    ap.add_argument("--gate", choices=sorted(CHECKS), help="要调用的判据（--list 查看注册表）")
    ap.add_argument("--json", action="store_true", help="stdout 只输出 harness.v1 JSON（默认不写盘）")
    ap.add_argument("--out", default="", help="显式落盘路径（如 tmpe/harness_last.json）；缺省不写")
    ap.add_argument("--no-out", action="store_true", help="显式声明不写盘（与默认等价）")
    ap.add_argument("--list", action="store_true", help="列出注册表（不写盘）")
    ap.add_argument("--self-test", action="store_true", help="契约自测 T1-T14（不写盘、不跑真门禁）")
    a = ap.parse_args(argv)

    if a.list:
        _print_list()
        return 0
    if a.self_test:
        return _self_test()
    if not a.gate:
        ap.error("需要 --gate（phase-1 仅 doc-sync；用 --list 查看注册表）")

    try:
        env = envelope(a.gate, run_gate(a.gate))
        if a.out and not a.no_out:
            write_out(a.out, env)
    except (InfraError, OSError) as exc:
        env = error_envelope(a.gate, exc)

    if a.json:
        print(json.dumps(env, ensure_ascii=False, indent=2))
    else:
        print(render_human(env))
    return env["exit"]


if __name__ == "__main__":
    sys.exit(main())
