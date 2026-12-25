#!/usr/bin/env python3
"""_w1533_attrib.py — W1533 阶段 0 段耗时结构归因与 Go/No-Go 判定。

输入：scripts/output/_w1533_rust_profile.json（由 scripts/_w1533_profile.py 产出）
方法：AST 解析 scripts/verify_delivery.py 的 _SimpleGate/_StrictGate/_BespokeGate
      得到「段名 → 脚本 / runner」，再读取脚本 imports 判断是否含浏览器或图像依赖。
口径：段合计＝78 个有 subprocess 计时的委托段之和；另 10 个内联段不经过
      _scoped_run，未单独计时（88 段实跑全绿由 verify_delivery 自洽锁保证）。
"""
import ast
import collections
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
PROFILE = os.path.join(SCRIPTS, "output", "_w1533_rust_profile.json")
OUT = os.path.join(SCRIPTS, "output", "_w1533_rust_attribution.json")
GO_THRESHOLD = 40.0
BROWSER_OR_IMAGE = re.compile(
    r"^\s*(?:import|from)\s+(?:playwright|PIL|selenium|cv2)|chromium\.launch|sync_playwright",
    re.M,
)


def gate_map():
    tree = ast.parse(open(os.path.join(SCRIPTS, "verify_delivery.py"), encoding="utf-8").read())
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in (
            "_SimpleGate", "_StrictGate", "_BespokeGate"
        ):
            d = {}
            for kw in node.keywords:
                if kw.arg in ("section", "script", "runner"):
                    try:
                        d[kw.arg] = ast.literal_eval(kw.value)
                    except (ValueError, SyntaxError):
                        pass
            if "section" in d:
                out[d["section"]] = d
    return out


def classify(section, gate, body):
    if section == "a11y对比":
        return "bespoke_browser"
    if gate.get("runner") == "node":
        return "node"
    if BROWSER_OR_IMAGE.search(body):
        return "python_browser_or_image"
    if not gate.get("script"):
        return "bespoke_other"
    return "python_text"


def main():
    prof = json.load(open(PROFILE, encoding="utf-8"))
    gates = gate_map()
    timings = prof["timings"]
    total = prof["total_segment_seconds"]
    sums = collections.defaultdict(float)
    counts = collections.Counter()
    rows = []
    for section, sec in timings.items():
        gate = gates.get(section, {})
        script = gate.get("script", "")
        path = os.path.join(SCRIPTS, script) if script else ""
        body = open(path, encoding="utf-8", errors="replace").read() if path and os.path.isfile(path) else ""
        cat = classify(section, gate, body)
        sums[cat] += sec
        counts[cat] += 1
        rows.append({"section": section, "seconds": round(sec, 2), "category": cat, "script": script})
    if abs(sum(sums.values()) - total) > 0.05:
        raise SystemExit("FAIL: 分类合计与段合计不一致（fail-closed）")
    pct = {k: round(v / total * 100, 1) for k, v in sums.items()}
    text_pct = pct.get("python_text", 0.0)
    out = {
        "source_profile": "scripts/output/_w1533_rust_profile.json",
        "gate_rc": prof["rc"],
        "timed_segments": prof["segment_count"],
        "declared_sections": 88,
        "inline_untimed_segments": 88 - prof["segment_count"],
        "total_segment_seconds": total,
        "parallel_body_wall_seconds": round(prof["parallel"]["body_wall"], 2),
        "parallel_leverage": round(total / prof["parallel"]["body_wall"], 2),
        "categories": {
            k: {"segments": counts[k], "seconds": round(v, 2), "pct": pct[k]}
            for k, v in sorted(sums.items(), key=lambda kv: -kv[1])
        },
        "python_text_pct": text_pct,
        "go_threshold_pct": GO_THRESHOLD,
        "decision": "Go" if text_pct >= GO_THRESHOLD else "No-Go",
        "caveat": "段合计口径；并行墙钟收益受 4 路并行关键路径约束，上限不超过 python_text_pct。",
        "rows": rows,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("WROTE", OUT)
    print("decision=%s python_text=%.1f%% (threshold %.1f%%)" % (out["decision"], text_pct, GO_THRESHOLD))
    print("wall=%.2fs segment_total=%.2fs leverage=%.2fx" % (
        out["parallel_body_wall_seconds"], total, out["parallel_leverage"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
