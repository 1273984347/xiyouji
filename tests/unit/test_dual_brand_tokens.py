"""test_dual_brand_tokens.py — T12 双品牌令牌门禁单测（W1553）

覆盖：
  1. 真实仓库静态判据全绿（键集一致 / 124 处对比度注释与实算吻合 / 色盲 min ΔE≥10 / 弃用登记一致）
  2. v1 legacy 令牌保留（规格 §5.2 旧页不破契约：--surface-canvas=#F5F0E4、--accent-primary=#C0392B 未删未改）
  3. 负样本真红：色盲撞色、注释伪造、7 类弃用/超限 CSS 代码逐一判红（防判据形同虚设）
  4. Chromium 实测判据（CI pytest-unit 无浏览器时显式 skip 并说明，不静默冒充通过）
"""
import copy
import pathlib
import subprocess
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import batch_cascade as BC  # noqa: E402
from check_dual_brand_tokens import (  # noqa: E402
    TOKENS_CSS,
    _check_block_contrasts,
    _check_series_colorblind,
    _load_brand_blocks,
    run_browser,
    run_static,
    scan_forbidden_css_code,
)


def test_static_gate_passes_on_repo():
    res = run_static()
    assert res["ok"], res["errors"]
    assert res["key_count"] == 87
    assert res["contrast_hex_checked"] == 124
    for sel, de in res["series_min_de"].items():
        assert de >= 10.0, f"{sel} min ΔE={de}"


def test_legacy_v1_tokens_preserved_and_brand_overrides_differ():
    blocks, errs = _load_brand_blocks()
    assert not errs
    zh = blocks['html[data-brand="zh"]']
    en = blocks['html[data-brand="en"]']
    # v1 原值仍在（旧页无 data-brand ⇒ 不受影响）
    assert zh["--surface-canvas"][0] != "#F5F0E4"  # 新品牌不用旧宣纸暖白
    assert zh["--accent-primary"][0] != "#C0392B"   # 新品牌不用旧朱砂
    assert zh["--surface-canvas"][0] != en["--surface-canvas"][0]
    assert zh["--font-display"][0] != en["--font-display"][0]
    # 公共 tokens.css 顶部 legacy :root 值未被改动
    text = TOKENS_CSS.read_text(encoding="utf-8")
    assert "--surface-canvas: #F5F0E4;" in text
    assert "--accent-primary: #C0392B;" in text


def test_negative_series_collision_turns_red():
    blocks, _ = _load_brand_blocks()
    tok = copy.deepcopy(blocks['html[data-brand="zh"]'])
    # 把 series-2 改成与 series-1 完全相同 ⇒ 该对 ΔE=0，必须判红
    tok["--series-2"] = (tok["--series-1"][0], tok["--series-2"][1])
    errs = []
    de = _check_series_colorblind("test", tok, errs)
    assert de < 10.0
    assert any("min ΔE" in e for e in errs)


def test_negative_fabricated_contrast_comment_turns_red():
    blocks, _ = _load_brand_blocks()
    tok = copy.deepcopy(blocks['html[data-brand="zh"]'])
    val = tok["--text-primary"][0]
    tok["--text-primary"] = (val, "对页面底 99.99:1 / 对卡片面 99.99:1")
    errs = []
    _check_block_contrasts("test", tok, errs)
    assert any("注释对比度与计算不符" in e for e in errs)


@pytest.mark.parametrize("bad_css", [
    "[data-brand] .x { color: #C0392B; }",
    "[data-brand] .x { background: #f5f0e4; }",
    "[data-brand] .x { text-transform: uppercase; }",
    "[data-brand] .x { box-shadow: 0 0 12px #000000; }",
    "[data-brand] .x { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }",
    "[data-brand] .divider { height: 1px; }",
    "[data-brand] .b-section { border-top: 1px solid #000; }",
    "[data-brand] .x { transition: opacity 800ms ease; }",
    "[data-brand] .x { transition: transform 1.2s ease; }",
])
def test_negative_deprecated_css_patterns_turn_red(bad_css):
    assert scan_forbidden_css_code(bad_css), f"未判红：{bad_css}"


def test_clean_css_passes_forbidden_scan():
    good = "[data-brand] .x { color: var(--ink); box-shadow: none; transition: opacity var(--dur-base) ease; }"
    assert scan_forbidden_css_code(good) == []


def test_browser_gate_passes_or_explicit_skip_without_browser():
    pytest.importorskip("playwright.sync_api")
    from playwright.sync_api import Error as PWError
    try:
        res = run_browser()
    except PWError as exc:
        if "Executable doesn't exist" in str(exc) or "launch" in str(exc).lower():
            pytest.skip(f"Chromium 未安装（CI pytest-unit 不装浏览器）——本地 --gate 实跑覆盖：{str(exc)[:80]}")
        raise
    assert res["ok"], res["errors"]


# —— PR #194 极简 AGENTS 与 batch_cascade._face_agents 兼容根修回归（W1553） ——

def test_cascade_face_agents_skips_minimal_footer_idempotently(monkeypatch):
    minimal_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "*本文件由极简根指令" in minimal_text
    monkeypatch.setattr(BC, "load", lambda _p: (minimal_text, "\n"))
    ctx = types.SimpleNamespace(
        pend=[],
        spec={"agents_note": "2026-12-28（W1553）测试条目。"},
        batch="W1553", new_w=1553,
    )
    BC._face_agents(ctx)
    assert ctx.pend == []


def test_cascade_face_agents_legacy_chain_still_appends(monkeypatch):
    legacy_text = (
        "正文\n*本文件由 AGENTS 通读（W709 建）；"
        "2026-12-25（W1550）条目甲；2026-12-26（W1551）条目乙；"
        "2026-12-27（W1552）条目丙。如与上述权威文档冲突，以权威文档为准。*\n"
    )
    monkeypatch.setattr(BC, "load", lambda _p: (legacy_text, "\n"))
    ctx = types.SimpleNamespace(
        pend=[],
        spec={"agents_note": "2026-12-28（W1553）测试条目。"},
        batch="W1553", new_w=1553,
    )
    BC._face_agents(ctx)
    assert len(ctx.pend) == 1 and ctx.pend[0][0] == "AGENTS.md"
    assert "2026-12-28（W1553）测试条目" in ctx.pend[0][1]


def test_cascade_face_agents_unknown_footer_fail_closed(monkeypatch):
    monkeypatch.setattr(BC, "load", lambda _p: ("正文\n*未知脚注形态*\n", "\n"))
    ctx = types.SimpleNamespace(
        pend=[], spec={"agents_note": "2026-12-28（W1553）测试条目。"}, batch="W1553", new_w=1553,
    )
    with pytest.raises(AssertionError):
        BC._face_agents(ctx)



def test_cli_static_only_subprocess_end_to_end():
    """真 subprocess 跑 CLI（满足第 42 槽 E3 实质执行判据，并验证 CLI 退出码与汇总行）。"""
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_dual_brand_tokens.py"), "--static-only"],
        capture_output=True, text=True, timeout=120,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "双品牌令牌门禁" in r.stdout
