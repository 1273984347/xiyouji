"""test_page_spec_t13.py — T13 page spec / 生成器 / 10 archetype / 双路径一致单测（W1554）

覆盖 TODOS T13 判据①②④⑥ 与收尾链组成（判据③⑤在收官验证与人工看图）：
  - 相对 endpoint 深度 0/1/2 计算（禁根路径）
  - 10 archetype 枚举与契约型映射约束（metric 禁 network）+ 负样本真红
  - 生成器 SPEC-MAIN 标记区无手写混入校验（篡改副本必红）
  - 90 页 archetype 覆盖非 custom ≥70
  - Chromium 实测 HTTP 主路径 vs 离线快照一致，以及 10/10 archetype 全部能渲染非空内容
"""
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_page_spec as C  # noqa: E402
from build_pages import post_chain_plan  # noqa: E402
from check_page_spec import (  # noqa: E402
    ARCHETYPES,
    compute_relative_endpoint,
    load_specs,
    run_browser,
    run_static,
    validate_spec,
)


def test_relative_endpoint_depth_and_no_root():
    assert compute_relative_endpoint("index.html", "a.json") == "content/dataset/a.json"
    assert compute_relative_endpoint("data/x.html", "a.json") == "../content/dataset/a.json"
    assert compute_relative_endpoint("data/v2/x.html", "a.json") == "../../content/dataset/a.json"
    for rel in ("index.html", "data/x.html", "data/v2/x.html"):
        ep = compute_relative_endpoint(rel, "a.json")
        assert not ep.startswith("/") and "://" not in ep


def test_post_chain_plan_nine_steps_with_render_and_safe_order():
    # 第 1 步为渲染+镜像+快照（builder 内部），外部 8 步 ⇒ 合计 9 步
    plan = post_chain_plan("W1554")
    assert len(plan) == 8
    names = [n for n, _ in plan]
    scripts_flat = " ".join(" ".join(c) for _, cmds in plan for c in cmds)
    # CSP 必须在导航/SEO/徽标注入之后计算哈希（防注入后内联哈希失配）
    assert scripts_flat.index("generate_csp.py") > scripts_flat.index("w1167_nav_inject.py")
    assert scripts_flat.index("generate_csp.py") > scripts_flat.index("inject_seo_head.py")
    assert scripts_flat.index("generate_csp.py") > scripts_flat.index("w1167_badge_inject.py")
    # 色盲步用 --gate 校验而非重写冻结基线 --generate-baseline
    assert "--generate-baseline" not in scripts_flat
    assert "check_chart_colorblind.py" in scripts_flat and "--gate" in scripts_flat
    assert names[0] == "徽标与统计桥注入"


def test_ten_archetypes_enum():
    assert len(ARCHETYPES) == 10
    assert set(ARCHETYPES) == {"network", "matrix", "timeline", "hierarchy", "radial",
                              "distribution", "compare", "ratio", "ledger", "custom"}


def test_validate_spec_negative_matrix():
    specs = load_specs()
    assert len(specs) == 4
    base = specs[0][1]
    for spec in [s[1] for s in specs]:
        assert validate_spec(spec) == []

    bad_metric = dict(base, data=dict(base["data"], contract="metric"), archetype="network")
    assert validate_spec(bad_metric)
    bad_field = dict(base, encoding=dict(base["encoding"], label="__missing__"))
    assert validate_spec(bad_field)
    bad_snap = dict(base, snapshot="site/data/pollute.html")
    assert validate_spec(bad_snap)


def test_static_checks_and_no_hand_edit(monkeypatch, tmp_path):
    st = run_static()
    assert st["ok"], st["errors"]
    assert st["non_custom"] >= 70

    # 篡改 SPEC-MAIN 内的 section-count 属性 ⇒ _check_main_html 必须报「手写改动」
    fake_site = tmp_path / "site"
    (fake_site / "samples").mkdir(parents=True)
    src_html = pathlib.Path("site/samples/spec-home.html")
    txt = src_html.read_text(encoding="utf-8").replace('data-section-count="8"', 'data-section-count="99"')
    assert "SPEC-MAIN" in txt
    (fake_site / "samples" / "spec-home.html").write_text(txt, encoding="utf-8", newline="\n")
    monkeypatch.setattr(C, "SITE_DIR", fake_site)
    spec_home = next(s for _p, s in load_specs() if s["id"] == "S1-home")
    errs = []
    C._check_main_html(spec_home, {}, errs)
    assert any("手写改动" in e for e in errs)


def test_cli_static_subprocess():
    r = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_page_spec.py"), "--static-only"],
        capture_output=True, text=True, timeout=120, encoding="utf-8",
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "page spec 门禁" in r.stdout


def test_browser_dual_path_and_all_10_archetypes():
    from playwright.sync_api import Error as PWError
    from playwright.sync_api import sync_playwright
    try:
        res = run_browser()
    except PWError as exc:
        if "Executable doesn't exist" in str(exc) or "launch" in str(exc).lower():
            pytest.skip(f"Chromium 未安装（CI pytest-unit 环境）——本地 --gate 实跑覆盖：{str(exc)[:80]}")
        raise
    assert res["ok"], res["errors"]

    # 10 个 archetype 渲染器逐一在浏览器里渲染验证（非空 SVG/表格且零 JS 异常）
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page()
            pg.goto(pathlib.Path("site/samples/spec-character-network.html").resolve().as_uri())
            pg.wait_for_selector('#spec-app[data-ready="1"]', timeout=15000)
            out = pg.evaluate("""(types) => {
                const app = document.getElementById('spec-app');
                app.innerHTML = '<div id="spec-sections"></div>';
                const spec = {
                    id: 'test-all', title: 'All', brand: 'zh', archetype: 'custom',
                    data: {list_path: 'nodes', links_path: 'links'},
                    encoding: {label: 'name', value: 'importance', size: 'importance', group: 'faction', source: 'source', target: 'target'},
                    sections: types.map((t, i) => t === 'ledger'
                        ? {kind: 'ledger', title: t}
                        : {kind: 'chart', archetype: t, title: t})
                };
                const payload = EMBEDDED_DATA;
                window.SpecCharts.renderPage({spec: spec, endpoint: ''}, payload);
                return types.map((t, i) => {
                    const sec = document.querySelectorAll('#spec-sections .b-section')[i];
                    const svgShapes = sec.querySelectorAll('svg rect, svg circle, svg path, svg line').length;
                    const rows = sec.querySelectorAll('table tbody tr').length;
                    return {type: t, ok: (svgShapes > 0 || rows > 0), svgShapes: svgShapes, rows: rows};
                });
            }""", list(ARCHETYPES))
            b.close()
    except PWError as exc:
        if "Executable doesn't exist" in str(exc):
            pytest.skip(f"Chromium 未安装：{str(exc)[:80]}")
        raise
    assert len(out) == 10
    for row in out:
        assert row["ok"], f"archetype {row['type']} 渲染为空：{row}"
