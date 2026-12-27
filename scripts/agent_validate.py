#!/usr/bin/env python3
"""agent_validate.py — Validation Harness phase-2：双门禁适配器（W1396 建 / W1398 扩面 / W1480 归因修复）。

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

# W1480 D3：C5e 主题 → 坑表正本文件映射复用判据本体的单一事实源（不复制·防双源漂移）。
from check_doc_sync import PITFALL_TOPIC_FILES  # noqa: E402 — 同目录判据模块

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = "harness.v1"

# ---------------------------------------------------------------------------
# 注册表：phase-1 仅一项。args 是该判据的机器通道（--json 必须保留）。
# ---------------------------------------------------------------------------
CHECKS = {
    "csp-drift": {
        "slot": 56,
        "script": "check_csp_drift.py",
        "args": ("--gate",),
        "timeout": 300,
        "anchor": "docs/agent/archive-criteria/gates.md（第 56 槽）",
        "title": "CSP 增量漂移（本批改动页 ∩ 漂移页）",
        "output": "text",
        "marker": "---- 第 56 门禁 CSP 增量漂移：",
    },
    "doc-sync": {
        "slot": 31,
        "script": "check_doc_sync.py",
        "args": ("--check", "--json"),
        "timeout": 180,
        "anchor": "docs/agent/archive-criteria/gates.md（第 31 槽）",
        "title": "文档口径体检",
        "json_keys": ("issues", "notes"),
    },
    "a11y": {
        "slot": 14,
        "script": "a11y_audit.py",
        "args": ("--dir", "site", "--format", "json", "--quiet"),
        "timeout": 300,
        "anchor": "docs/agent/archive-criteria/gates.md（第 14 槽）",
        "title": "a11y 对比度与全规则 P1 锁",
        # 与 verify_delivery._gate_a11y 同实参；脚本自身 rc 只覆盖 P0，
        # 门禁语义（P0+P1 与全规则 P1 锁）由 a11y_adapter 复算，不改判据本体。
        "json_keys": ("summary", "findings"),
    },
}

# 判据 code → 处置提示（C1-C8 有专用提示；C9/C10 及未来 code 走 FALLBACK，见 T7）。
# W1480 D4：C5c 补专用提示——原来归一到 C5 的「跑 stats 刷新」不对症（裸数字的解法是
# 实体化或豁免，刷新 stats 不消红）；fix_hint() 改为「精确键优先、族前缀兜底」。
FIX_HINTS = {
    "C1": "README 抬头（W/日期）与 CHANGELOG 顶段对齐；或给该行加 doc-sync:exempt 豁免",
    "C2": "HANDOVER 头链链首 W 与 CHANGELOG 顶段对齐",
    "C3": "AGENTS 门禁清单上限与 gates.md/verify 实况对齐（84 槽）",
    "C4": "本批四件套/文件清单/台账 hash 与 git 事实对齐（见 gates.md 第 31 槽 C4 各支）",
    "C5": "跑 py -3 scripts/stats.py --w <批号> 刷新口径；禁手改 <!--stats:KEY--> 标记",
    "C5c": "裸聚合数字实体化：加 <!--stats:KEY--> 标记（新聚合量先登记 scripts/stats.py META）；"
           "常量/历史时点用行内 <!--doc-sync:exempt--> 豁免",
    "C6": "三处版本行 desc 段去掉 · ； — 分隔符",
    "C7": "首页展示块与 stats.json 权威值对拍后同步",
    "C8": "删除级联插入造成的同段重复行，保留一份",
    "CSP": "跑 python scripts/generate_csp.py 重算内联脚本哈希（铁律 3：改内联脚本后必跑）",
}
FALLBACK_HINT = (
    "该判据无专用处置提示——读 docs/agent/archive-criteria/gates.md（第 31 槽）对应支；"
    "不要用豁免/白名单把红灯压绿（铁律 15）"
)

# a11y 规则 → 处置提示（E2-2 为现役 P0/P1 阻断高频；其余走通用 fallback）。
A11Y_FIX_HINTS = {
    "E2-2": "对比度不足：WCAG 2.2 AA 正文 ≥4.5:1 / 大文本 ≥3:1；修前景色或底色，不降阈值",
}
A11Y_FALLBACK_HINT = (
    "该 a11y 规则无专用处置提示——读 docs/agent/archive-criteria/gates.md（第 14 槽）与 DESIGN.md；"
    "P0/P1 必须修，不许用基线或豁免压绿（铁律 15）"
)

RE_CODE = re.compile(r"^([A-Z]\d+[a-z]?(?:-[a-z])?)\s*:")
# 只认文档/数据面（md/html/json/css/js/yaml）。刻意不含 .py：判据消息里的
# 「python scripts/stats.py …」是处置命令，不是违规文件（W1396 实测误归因）。
# 第二支为根目录 md 通式（pitfalls.md / TODOS.md / DESIGN.md 等），前置断言防嵌套误吞。
RE_FILE = re.compile(
    r"((?:docs|site|scripts|tests|archive|dataset|source|\.github|\.agent)/[\w.\\/\-]+\.(?:md|html|json|css|js|ya?ml))"
    r"|(?<![/\w])([A-Za-z][\w.-]*\.(?:md|ini|toml|cff))"
)  # W1480 审查轮：branch1 增 .agent（点前缀目录此前经 branch2 丢首点）；branch2 增 ini/toml/cff
# （json/txt 刻意不进 branch2——裸「stats.json」是 C5d 的对比目标而非叙事文件，交给 canonical D3）
RE_LINE_PAIR = re.compile(r"L(\d+)\s*与\s*L(\d+)")  # C8：第一个是前次，第二个是违规行
RE_LINE = re.compile(r"(?:L|行\s*)(\d+)")
# W1480 D1：冒号行号（判据 where= 形态「README.md:301」）——后缀锚定，防「对比度 2.85:1」
# 这类比例串被当行号（.85 不在扩展名表内 ⇒ 不命中）。RE_LINE 先行，本式只补位。
RE_COLON_LINE = re.compile(r"\.(?:md|html|json|css|js|ya?ml|cff|txt|ini|toml)[:：](\d+)")
# W1480 D6（观察期回归发现·铁律 14 同批根治）：RE_FILE 刻意不含 .py（防 C5d 的
# 「重跑 python scripts/stats.py」处置命令被当违规文件），但 C4-f 的「文件清单 X 残留/未入
# 提交树」消息里 X 就是违规主体（W1480 施工态实锤：agent_validate.py/test_agent_validate.py/
# ledger_backfill.py/CITATION.cff/pytest.ini 五条全落 none）——按消息锚点精确提取。
# W1480 审查轮（P2-2）：终止锚改显式双形态（防「有/未」入路径名的截断隐患·当前全树零实例）。
RE_FILELIST = re.compile(r"文件清单 (\S+?)(?: 有工作树| 未入提交树|（|$)")
# W1480 D2：判据消息给「裸文件名」但根下并无此件——具名映射到真身路径
# （C3 消息只写「gates.md」，实际是 docs/agent/archive-criteria/gates.md，观察期实测定向到不存在的根文件）。
KNOWN_BARE_NAMES = {
    "gates.md": os.path.join("docs", "agent", "archive-criteria", "gates.md"),
}
# W1480 D3：code → canonical file（判据消息不带任何路径时按 code 给诚实定位——
# 只给文件不给行号 ⇒ precision 仍是 partial，不猜行号）。观察期 10 条 none 记录里
# 8 条可由此表回到 partial；C4 提交主张与 C5e 之和两条保持 none（无单一可指文件）。
CANONICAL_FILES = {
    "C1": "README.md",
    "C2": "HANDOVER.md",
    "C5d": "scripts/output/stats.json",
    "C10": "scripts/output/stats.json",
    "C4-g": "docs/00-导读/W批次编号对账表.md",
}  # 信封 file 字段仓内惯例为正斜杠（与 a11y_result 归一一致）——直接字面量，不走 os.path.join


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
    W1480 D1：RE_LINE 不中时补试冒号行号（「README.md:301」形态）；D2：裸文件名经
    KNOWN_BARE_NAMES 映射到真身路径（C3 的「gates.md」→ docs/agent/archive-criteria/gates.md）。
    """
    msg = (message or "").replace("\\", "/")
    mf = RE_FILE.search(msg)
    path = (mf.group(1) or mf.group(2)) if mf else None
    if path is None and code.startswith("C4"):
        # W1480 D6：C4-f 的「文件清单 <路径>」形态（RE_FILE 不认 .py 后缀）；
        # 审查轮收窄到 C4 族（「文件清单 」锚仅 C4-f 两支消息使用）。
        mf2 = RE_FILELIST.search(msg)
        if mf2:
            path = mf2.group(1).rstrip("。；,，")
    if path and "/" not in path:
        known = KNOWN_BARE_NAMES.get(path)
        if known:
            path = known.replace("\\", "/")
    line = None
    mp = RE_LINE_PAIR.search(msg)
    if code.startswith("C8") and mp:
        line = int(mp.group(2))
    else:
        ml = RE_LINE.search(msg)
        if ml:
            line = int(ml.group(1))
        else:
            mc = RE_COLON_LINE.search(msg)
            if mc:
                line = int(mc.group(1))
    # 只有行号没有文件也算 partial——不能标 none 后从 unattributed 中消失。
    precision = "exact" if path and line else ("partial" if path or line else "none")
    return path, line, precision


def fix_hint(code: str) -> str:
    """code → 处置提示；未知 code 回落通用提示（T7：无 KeyError）。

    W1480 D4：精确键优先（C5c 有专用提示），无精确键再按族前缀归一
    （C5d / C5e → C5；C4-b / C4-e / C4-f / C4-g → C4——判据族的处置同源）。
    """
    if (code or "") in FIX_HINTS:
        return FIX_HINTS[code]
    m = re.match(r"[A-Z]\d+", code or "")
    return FIX_HINTS.get(m.group(0) if m else "", FALLBACK_HINT)


def canonical_file(code: str, message: str):
    """W1480 D3：判据消息不带路径时按 code / 消息锚点给诚实定位（file-only ⇒ partial）。

    返回 None = 保持 none（C4 提交主张、C5e 之和——没有单一可指文件，不硬安锚点）。
    C5e 主题名 → 坑表正本文件取 check_doc_sync.PITFALL_TOPIC_FILES（单一事实源·不复制映射）。
    """
    if code in CANONICAL_FILES:
        base = CANONICAL_FILES[code]
        if code == "C1" and "未解析出现役顶段" in (message or ""):
            # W1480 审查轮（P2-5①）：仅 C1 的「CHANGELOG 未解析出现役顶段」病灶在 CHANGELOG；
            # 锚不可放宽到「含 CHANGELOG」——失配消息（「≠ CHANGELOG 顶段」）病灶仍在 README
            return "CHANGELOG.md"
        if code == "C4-g" and "无法取得" in (message or ""):
            # W1480 审查轮（P2-5②）：git 基础设施 fail-closed，无单一可指文件
            return None
        return base
    msg = message or ""
    if code.startswith("C4") and "无对账表认领行" in msg:
        return CANONICAL_FILES["C4-g"]
    if code == "C5e":
        m = re.search(r"坑表主题「([^」]+)」", msg)
        if m:
            topic = PITFALL_TOPIC_FILES.get(m.group(1))
            if topic:
                return topic.replace("\\", "/")
        if "AGENTS 分项" in msg:
            return "AGENTS.md"
    return None


def to_record(name: str, spec: dict, issue: str) -> dict:
    code = code_of(issue)
    path, line, precision = locate(code, issue)
    if path is None and line is None:
        # W1480 D3：消息无路径且无行号 → 按 code/消息锚点给 canonical file（不猜行号）。
        canon = canonical_file(code, issue)
        if canon:
            path, precision = canon, "partial"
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


def dedupe_records(records: list) -> list:
    """W1480 D5：判据对文件行重复 token 会发射全等记录（观察期 CHANGELOG.md×2 实测）——
    按 (check, file, line, message) 去重，保序保留首条。"""
    seen = set()
    out = []
    for r in records:
        key = (r.get("check"), r.get("file"), r.get("line"), r.get("message"))
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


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


def text_gate_result(name: str, spec: dict, stdout, rc):
    """文本通道判据（无 JSON 机器面·W1483：check_csp_drift 第 56 槽）。

    FAIL 行 → records（经 to_record 归一：RE_FILE/冒号行号/canonical 全套适用）；
    check code 统一标 CSP、fix_hint 走 CSP 专用条目；NOTE 行收敛为 notes（上限 10）。
    汇总 marker 缺失 ⇒ InfraError（fail-closed·W1396 机器通道失效契约）。
    """
    lines = (stdout or "").splitlines()
    marker = spec["marker"]
    if not any(marker in ln for ln in lines):
        raise InfraError("判据 stdout 缺汇总 marker（%r·判据崩溃或通道失效）" % marker[:40])
    records = []
    for ln in lines:
        if not ln.startswith("FAIL"):
            continue
        rec = to_record(name, spec, ln)
        rec["check"] = "%s/CSP" % name
        rec["fix_hint"] = FIX_HINTS["CSP"]
        records.append(rec)
    notes = [ln.strip() for ln in lines if ln.strip().startswith("NOTE")][:10]
    return {"rc": rc, "records": dedupe_records(records), "notes": notes}


def run_gate(name: str, runner=None) -> dict:
    """调用一条判据并归因。runner 可注入（单测不跑真门禁）。"""
    spec = CHECKS[name]
    script = os.path.join(HERE, spec["script"])
    if not os.path.isfile(script):
        raise InfraError("判据脚本缺失：%s（fail-closed）" % spec["script"])
    runner = runner or _subprocess_runner
    rc, stdout, _stderr = runner([sys.executable, script, *spec["args"]], spec["timeout"])
    if spec.get("output") == "text":
        return text_gate_result(name, spec, stdout, rc)
    payload = last_json_line(stdout, spec.get("json_keys", ("issues", "notes")))
    if name == "a11y":
        # W1480 审查轮（P2-3）：去重仅限 doc-sync——a11y 的静态文案规则可对同文件同行
        # 两个同罪元素产出全等记录（合法同形·E2-2 行号 0 抬高碰撞面），不适用全等去重。
        return a11y_result(name, spec, payload, rc)
    issues = payload.get("issues") or []
    notes = payload.get("notes") or []
    result = {"rc": rc, "records": dedupe_records([to_record(name, spec, i) for i in issues]),
              "notes": notes}  # W1480 D5：doc-sync 消息全带区分 token，全等即真重复
    return result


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
    """T1-T25：纯函数 + 注入 runner；不跑真门禁、不写盘。"""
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
        "C8", r"C8: docs\agent\archive-criteria\gates.md 同段重复（L42 与 L48）")[:2]
        == ("docs/agent/archive-criteria/gates.md", 48))
    case("T12 仅行号也算 partial", lambda: locate("C3", "C3: 第 L12 行漂移")[2] == "partial")
    case("T13 无 issues/notes 的 JSON 不采信", lambda: _raises(
        lambda: last_json_line('{"comment": "not a gate result"}')))
    case("T14 仅行号不落 unattributed", lambda: envelope(
        "doc-sync", {"rc": 1, "records": [to_record("doc-sync", CHECKS["doc-sync"], "C3: L12")],
                     "notes": []})["unattributed"] == [])
    # ---- W1480 D1-D6 回归（消息串取自 2026-12-16 观察期真实信封） ----
    case("T15 冒号行号提取（D1·观察期实锤形态）", lambda: locate(
        "C5", "C5: README.md:301「99 项自动化门禁」=99 ≠ stats.json gate_count=84"
              "（跑 python scripts/stats.py --w <批号> 刷新或修正文档）")
        == ("README.md", 301, "exact"))
    case("T16 比例串 2.85:1 不误当行号（D1 负样本）", lambda: locate(
        "C5", "C5: 对比度 2.85:1 低于阈值（无文件路径形态）")[1] is None)
    case("T17 C3 裸名具名映射（D2）", lambda: locate(
        "C3", "C3: gates.md 门禁清单止于 83，verify 实况最高槽位 84（声明落后于代码实况）")
        == ("docs/agent/archive-criteria/gates.md", None, "partial"))
    case("T18 C1 canonical 定位（D3）", lambda: to_record(
        "doc-sync", CHECKS["doc-sync"],
        "C1: README 抬头（2026-11-27）W1337 ≠ CHANGELOG 顶段（2026-12-15）W1479")["file"]
        == "README.md")
    case("T19 C5e 主题映射走判据单一事实源（D3）", lambda: canonical_file(
        "C5e", "C5e: 坑表主题「CSS / 视觉渲染」声明 90 条 ≠ 实测 91 条（改完坑表须实算分项）")
        == "docs/agent/archive-criteria/pitfalls-topics/css-visual.md")
    case("T20 C5c 提示对症且 C5d 仍走族提示（D4）", lambda: "实体化" in fix_hint("C5c")
        and fix_hint("C5d") == FIX_HINTS["C5"])
    case("T21 全等记录去重（D5·观察期 CHANGELOG.md×2 实锤）", lambda: len(dedupe_records([
        {"check": "doc-sync/C4-f", "file": "CHANGELOG.md", "line": None, "message": "m"},
        {"check": "doc-sync/C4-f", "file": "CHANGELOG.md", "line": None, "message": "m"}])) == 1)
    case("T22 C4-f .py 主体经文件清单锚提取（D6·施工态实锤）", lambda: locate(
        "C4-f", "C4-f: 文件清单 scripts/agent_validate.py 有工作树未提交残留（漏 add）")
        == ("scripts/agent_validate.py", None, "partial")
        and locate("C4-f", "C4-f: 文件清单 CITATION.cff 有工作树未提交残留（漏 add）")
        == ("CITATION.cff", None, "partial"))
    case("T23 处置命令 .py 路径仍不误归因（T10 同款·D6 不倒退）", lambda: locate(
        "C5d", "C5d: stats.json 漂移——重跑 python scripts/stats.py --w W1480")[0] is None)
    # ---- W1483：CSP adapter（文本通道）----
    _RED = ("FAIL  CSP 漂移：site/index.html 第 1 段内联块（哈希 sha256-a6xNcEZTfP5+） —— "
            "本批改动页 ∩ 漂移页命中；该段内联脚本字节已变但 CSP meta 未同步｜修复：python scripts/generate_csp.py")
    _GREEN_OUT = "基点：0553fca2（merge-base origin/main HEAD）·本批改动页 4 个\n---- 第 56 门禁 CSP 增量漂移：0 FAIL ----"
    _RED_OUT = "基点：0553fca2·本批改动页 4 个\n" + _RED + "\n---- 第 56 门禁 CSP 增量漂移：1 FAIL ----"

    def _text(out):
        # rc 模拟判据语义：汇总行「漂移：0 FAIL」⇒ 0，否则 1（"0 FAIL" 含子串 FAIL·不能按子串判）
        return text_gate_result("csp-drift", CHECKS["csp-drift"], out, 0 if "：0 FAIL ----" in out else 1)

    case("T26 CSP 文本通道解析（W1483·真红灯样本）", lambda: (
        (lambda r: (r["records"][0]["file"], r["records"][0]["check"], r["records"][0]["fix_hint"] == FIX_HINTS["CSP"]))(_text(_RED_OUT))
        == ("site/index.html", "csp-drift/CSP", True)))
    case("T27 CSP 汇总 marker 缺失 ⇒ InfraError（fail-closed）", lambda: _raises(
        lambda: text_gate_result("csp-drift", CHECKS["csp-drift"], "基点：x\n（无汇总行）", 1)))
    case("T28 CSP 绿输出 ⇒ 零记录 rc=0", lambda: (
        (lambda r: r["records"] == [] and r["rc"] == 0)(_text(_GREEN_OUT))))
    case("T29 CSP NOTE 行收敛为 notes（上限 10）", lambda: (
        (lambda r: 1 <= len(r["notes"]) <= 10)(_text(
            "NOTE a\nNOTE b\n" + _GREEN_OUT))))
    case("T30 CSP 全等 FAIL 行去重", lambda: (
        (lambda r: len(r["records"]) == 1)(_text(_RED_OUT + "\n" + _RED + "\n---- 第 56 门禁 CSP 增量漂移：2 FAIL ----"))))
    case("T24 文件清单锚不截断含「未」的路径（审查轮 P2-2 负样本）", lambda: locate(
        "C4-f", "C4-f: 文件清单 docs/03-主题与情节专题/未解之谜.md 有工作树未提交残留（漏 add）")
        == ("docs/03-主题与情节专题/未解之谜.md", None, "partial"))
    case("T25 C1 的 CHANGELOG 分支 canonical（审查轮 P2-5①）", lambda: to_record(
        "doc-sync", CHECKS["doc-sync"],
        "C1: CHANGELOG 未解析出现役顶段（期望 ### W###（日期）：标题）")["file"] == "CHANGELOG.md")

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
    ap.add_argument("--self-test", action="store_true", help="契约自测 T1-T25（不写盘、不跑真门禁）")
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
