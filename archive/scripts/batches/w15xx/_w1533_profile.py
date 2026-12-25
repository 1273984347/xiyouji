#!/usr/bin/env python3
"""_w1533_profile.py — W1533 阶段 0 无侵入段耗时剖析。

只包装 verify_delivery._print_summary 捕获 rep.timings 全量（88 段），
不修改任何现役门禁脚本；产出 scripts/output/_w1533_rust_profile.json。
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import verify_delivery as V  # noqa: E402

_captured = {}
_orig = V._print_summary


def _wrap(rep, profile=False, parallel=None):
    _captured["timings"] = dict(rep.timings)
    _captured["parallel"] = parallel or {}
    _captured["fails"] = rep.fails
    _captured["warns"] = rep.warns
    return _orig(rep, profile=profile, parallel=parallel)


V._print_summary = _wrap
sys.argv = ["verify_delivery.py", "--scope", "full", "--profile"]
rc = V.main()
out = {
    "rc": rc,
    "total_segment_seconds": round(sum(_captured["timings"].values()), 2),
    "segment_count": len(_captured["timings"]),
    "parallel": _captured["parallel"],
    "fails": _captured["fails"],
    "warns": _captured["warns"],
    "timings": dict(sorted(_captured["timings"].items(), key=lambda kv: -kv[1])),
}
path = os.path.join(ROOT, "scripts", "output", "_w1533_rust_profile.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("WROTE %s segments=%d rc=%s" % (path, out["segment_count"], rc))
sys.exit(rc)
