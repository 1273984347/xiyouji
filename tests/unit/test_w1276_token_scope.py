"""W1276 单元测试·token 覆盖率的「公共层管辖」口径修订（scripts/check_token_coverage.py）

背景（W1276 实测）：公共层外链化后，公共层规则的**页内变体**（声明与原件不同·未被剥离）
留在页内私有块里 ⇒ 该判据按「页私有块裸色」计数时全站每页多计 1 处（实测新增项恒为
`.hero{background:#221D16}`）⇒ 属口径失配而非新增裸色。修法：统计时剔除「与公共层同选择器
且属性交集非空」的规则（口径与 relink 的公共层变体判定同源）。

判据：
  R1 公共层管辖规则（同选择器 + 属性交集非空）⇒ 不计入页私有裸色
  R2 真私有裸色（选择器不命中公共层）⇒ 照旧计入（判定强度不降）
  R3 无豁免注释但仍有私有裸色 ⇒ 判红（负向：防口径修订把门槛放宽成真空）

运行：py -3 -m pytest tests/unit/test_w1276_token_scope.py -v
"""
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_token_coverage as ctc  # noqa: E402


def _page(tmp_path, name, css, exempt=None):
    head = "<html><head><style>" + css + "</style></head><body>x</body></html>"
    if exempt is not None:
        head = ("<html><head><style>/* e-track-exempt: chart-data-colors %d 处 */"
                % exempt + css + "</style></head><body>x</body></html>")
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(head, encoding="utf-8")
    return p


def test_r1_public_scope_rule_not_counted(tmp_path):
    """公共层管辖规则（.hero 的 background 属性）⇒ 不计入页私有裸色。"""
    p = _page(tmp_path, "a.html", ".hero{background:#221D16}")
    r = ctc.check_page(p)
    assert r.ui == 0, "公共层管辖规则的裸色不应计入（口径随外链形态修订）"


def test_r2_private_bare_color_still_counted(tmp_path):
    """真私有裸色（.brand 不在公共层）⇒ 照旧计入（判定强度不降）。"""
    p = _page(tmp_path, "b.html", ".brand{background:#221D16}")
    ui = ctc.check_page(p).ui
    assert ui == 1, "真私有裸色必须照旧计入"


def test_r3_no_exemption_with_private_color_fails(tmp_path, capsys):
    """负向：无豁免注释但有私有裸色 ⇒ 仍判红（口径修订不得把门槛放宽成真空）。"""
    p = _page(tmp_path, "c.html", ".brand{background:#221D16}")
    r = ctc.check_page(p)
    assert r.ui == 1 and r.allowed == 0 and not r.has_exempt, \
        "该页应落在「无豁免但有裸色」分支"


# --------------------------- W1417：圆角裸值判据（配套验证） ---------------------------

def test_r4_bare_radius_fails(tmp_path):
    """W1417：私有块裸圆角（6px）⇒ 判红。R-1 只放行 var(--radius-*) / 50% / 0。"""
    p = _page(tmp_path, "d.html", ".x{border-radius:6px}")
    rb = ctc.check_page(p).radius_bad
    assert len(rb) == 1 and rb[0][1] == "6px", "裸圆角必须判红"


def test_r5_radius_form_exemptions_pass(tmp_path):
    """W1417：50%（正圆）与 0（直角）是已批准的形态豁免 ⇒ 放行且计入度量。"""
    p = _page(tmp_path, "e.html", ".a{border-radius:50%}.b{border-radius:0}")
    st = ctc.check_page(p)
    rb, half, zero = st.radius_bad, st.half, st.zero
    assert not rb, "50% 与 0 不得判红"
    assert half == 1 and zero == 1, "形态豁免须按声明计数（度量口径与报批数一致）"


def test_r6_radius_multi_value_with_zero_not_counted(tmp_path):
    """W1417：var() 多值中的 0 分量属合规，且**不计入** 0 的豁免度量（防度量虚增）。"""
    p = _page(tmp_path, "f.html", ".c{border-radius:var(--radius-md) var(--radius-md) 0 0}")
    st = ctc.check_page(p)
    rb, zero = st.radius_bad, st.zero
    assert not rb, "全令牌多值应放行"
    assert zero == 0, "var 多值里的 0 分量不得计入豁免度量"


# --------------------------- W1423：间距裸值判据（R-2·配套验证） ---------------------------

def test_r7_bare_spacing_over_15_fails(tmp_path):
    """W1423：非令牌且 >15px 的裸间距 ⇒ 判红（17px 不在令牌表·且超微调区）。"""
    r = ctc.check_page(_page(tmp_path, "g.html", ".x{padding:17px}"))
    assert len(r.space_bad) == 1 and r.space_bad[0][1] == "17px", "裸间距必须判红"


def test_r8_spacing_form_exemptions_counted(tmp_path):
    """W1423：微调（3px）与负值放行并计入度量；算式函数内的值放行且计入流式。"""
    r = ctc.check_page(_page(tmp_path, "h.html",
                             ".a{margin:3px}.b{margin:-8px}.c{padding:clamp(17px,3vw,40px)}"))
    assert not r.space_bad, "三类形态不得判红"
    assert r.micro == 1 and r.neg == 1, "微调与负值须按声明计数"
    assert r.flow == 2, "算式函数内的 px 分量计入流式度量"


def test_r9_spacing_allowed_from_tokens_not_hardcoded(tmp_path):
    """W1423：允许值取自 tokens.css ⇒ 令牌档位即合法（不硬编码，加档自动生效）。"""
    vals = ctc.token_spacing_values()
    assert 6 and 14 in vals or 6 in vals, "间距令牌值应读到"
    v = sorted(vals)[0]
    r = ctc.check_page(_page(tmp_path, "i.html", ".a{padding:%gpx}" % v))
    assert not r.space_bad, "令牌档位内的值应放行"
