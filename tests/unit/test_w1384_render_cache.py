"""W1384：渲染复核增量缓存的行为锁。

背景：`_w1266_render_legend.py --all` 每次全量重扫 180 页浏览器（7m25s），
尽管产物里已存每页 sha 且门禁逐页校验 sha 一致性。本批加页级缓存。

锁三件事：① sha 口径 LF 归一（与门禁一致）；② 旧档案缺失/损坏 fail-open 到空缓存；
③ 主循环确实按 sha 分流（命中复用、变化重扫、删除页消失），且源码保留 pending 结构。
"""
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

# 脚本在 scripts/output/ 下（非标准包），按路径加载
spec = importlib.util.spec_from_file_location(
    "w1266_render", ROOT / "scripts" / "output" / "_w1266_render_legend.py"
)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_page_sha_lf_normalized(tmp_path):
    p = tmp_path / "a.html"
    p.write_bytes(b"<p>x</p>\r\n<p>y</p>\r\n")
    got = mod._page_sha(p)
    want = hashlib.sha256(b"<p>x</p>\n<p>y</p>\n").hexdigest()[:12]
    assert got == want, (got, want)


def test_load_prev_missing_or_corrupt_is_empty(tmp_path):
    assert mod._load_prev(tmp_path / "none.json") == {}
    bad = tmp_path / "bad.json"
    bad.write_text("{ not json", encoding="utf-8")
    assert mod._load_prev(bad) == {}
    need = ("page", "sha", "pageVerdict", "verdict", "basis", "legendItems",
            "visibleLegend", "seriesEvidence", "consoleErrors", "static", "svgKinds")
    full = {k: "v" for k in need}
    full["page"] = "site/a.html"
    ok = tmp_path / "ok.json"
    ok.write_text(json.dumps({"rows": [
        full,
        {"page": "site/b.html", "sha": "abc"},  # 缺判定字段 ⇒ 过滤（防 fail-open 复用）
    ]}), encoding="utf-8")
    assert mod._load_prev(ok) == {"site/a.html": full}


def test_main_loop_uses_sha_gating():
    src = (ROOT / "scripts" / "output" / "_w1266_render_legend.py").read_text(encoding="utf-8")
    assert "def _page_sha(" in src and "def _load_prev(" in src, "缓存辅助函数缺失"
    assert "hit.get(\"sha\") == sha" in src, "缺 sha 比对分支"
    assert "for rel, sha in pending:" in src, "主循环未按 pending 分流"
    assert "rows.append(hit)" in src, "命中未复用旧记录"
    assert "缓存命中" in src and "重扫" in src, "缺增量统计输出"


def test_freshness_gate_still_checks_sha():
    """缓存不能削弱门禁：新鲜度校验仍逐页比 sha。"""
    src = (ROOT / "scripts" / "check_chart_content_completeness.py").read_text(encoding="utf-8")
    assert "recorded_sha != page_sha" in src, "新鲜度门禁的 sha 比对被移除"
