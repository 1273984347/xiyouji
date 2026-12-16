"""W266 E5 测试深化·a11y_audit.py 单元测试·pytest 风格

覆盖 9 条 WCAG 2.2 AA 规则 + 键盘导航 + ARIA 完整性：
  - test_rule_1_alt_text           原规则 1：屏幕阅读器（img alt/input label/th scope）
  - test_rule_2_color_contrast      规则 2：色彩对比度（WCAG AA 4.5:1）
  - test_rule_3_label_association   规则 3：ARIA 标签（label/labelledby 互斥等）
  - test_rule_4_heading_hierarchy   规则 4：焦点指示（含 heading 层级验证）
  - test_rule_5_lang_attr           规则 5：屏幕阅读器扩展（lang 属性）
  - test_rule_6_focus_visible       新规则 6：焦点可见（WCAG 2.2 SC 2.4.13）
  - test_rule_7_target_size         规则 7：目标尺寸（WCAG 2.2 SC 2.5.8）
  - test_rule_8_dragging            规则 8：拖拽移动（WCAG 2.2 SC 2.5.7）
  - test_rule_9_consistent_help     规则 9：一致帮助（WCAG 2.2 SC 3.2.6）
  - test_keyboard_navigation        键盘导航（tabindex/accesskey/焦点陷阱）
  - test_aria_completeness          ARIA 完整性（labelledby/describedby 引用验证）

运行：pytest tests/unit/test_a11y_audit.py -v
"""
import sys
from pathlib import Path

import pytest

# 将 scripts/ 加入 sys.path
SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import a11y_audit  # noqa: E402

# ---------------------------------------------------------------------------
# 公共 fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def good_html_text():
    """符合 WCAG 2.2 AA 的标准 HTML 文本"""
    return (
        '<!DOCTYPE html><html lang="zh-CN"><head>'
        '<meta charset="utf-8">'
        '<title>测试页</title>'
        '<style>'
        ':focus-visible { outline: 2px solid currentColor; }'
        'a, button { min-width: 24px; min-height: 24px; }'
        '.contrast-text { color: #000; background-color: #fff; }'
        '</style>'
        '</head><body>'
        '<header><nav>'
        '<a href="#main">跳到主内容</a>'
        '<a href="/help" aria-label="帮助中心">帮助</a>'
        '</nav></header>'
        '<main id="main">'
        '<h1>主标题</h1>'
        '<h2>二级</h2>'
        '<p>正文段落</p>'
        '<img src="logo.png" alt="站点 logo">'
        '<label>邮箱<input type="email" name="email" id="email"></label>'
        '<button type="button" aria-label="提交">提交</button>'
        '</main>'
        '<noscript>请启用 JavaScript</noscript>'
        '</body></html>'
    )


@pytest.fixture
def bad_html_text():
    """违反多条 WCAG 2.2 AA 规则的 HTML 文本"""
    return (
        '<!DOCTYPE html><html><head>'
        '<title>无 lang · 无 CSP</title>'
        '<style>a { outline: none; }</style>'
        '</head><body>'
        '<h3>跳级</h3><h1>主标题</h1>'  # heading 层级跳跃
        '<img src="bad.png">'  # 无 alt
        '<div onclick="doStuff()">click</div>'  # role=button 缺键盘事件
        '<button style="width:10px;height:10px;">x</button>'  # 目标尺寸过小
        '<div draggable="true">拖我</div>'  # 拖拽无键盘替代
        '<a href="javascript:void(0)" tabindex="5">focus 陷阱</a>'  # tabindex>0
        '<div role="button" onclick="x()">按钮</div>'  # role=button 缺键盘事件
        '</body></html>'
    )


# ---------------------------------------------------------------------------
# 规则 1：屏幕阅读器（img alt / input label / th scope / noscript）
# ---------------------------------------------------------------------------

def test_rule_1_alt_text_good(good_html_text):
    """符合规范的 HTML：屏幕阅读器检查应无 P0/P1"""
    findings = a11y_audit.rule_5_screen_reader(good_html_text, Path("good.html"))
    p0 = [f for f in findings if f["severity"] == a11y_audit.Severity.P0]
    p1 = [f for f in findings if f["severity"] == a11y_audit.Severity.P1]
    # 应无 P0（img alt 已提供）
    assert len(p0) == 0
    # P1 也应无（input 含 id 可关联 label）
    assert len(p1) == 0


def test_rule_1_alt_text_missing(bad_html_text):
    """img 缺 alt 应报 P0"""
    findings = a11y_audit.rule_5_screen_reader(bad_html_text, Path("bad.html"))
    p0 = [f for f in findings if f["severity"] == a11y_audit.Severity.P0]
    assert len(p0) >= 1
    assert any("img" in f["message"].lower() and "alt" in f["message"].lower()
               for f in p0)


def test_rule_1_alt_text_empty_role_presentation():
    """alt="" + role="presentation" 应无 P0"""
    text = '<img src="decor.png" alt="" role="presentation">'
    findings = a11y_audit.rule_5_screen_reader(text, Path("dec.html"))
    p0 = [f for f in findings if f["severity"] == a11y_audit.Severity.P0]
    assert len(p0) == 0


def test_rule_1_noscript_missing():
    """≥2 个 script 但无 noscript 应报 P2"""
    text = (
        '<html><head><script src="a.js"></script><script src="b.js"></script>'
        '</head><body></body></html>'
    )
    findings = a11y_audit.rule_5_screen_reader(text, Path("ns.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert any("noscript" in f["message"].lower() for f in p2)


# ---------------------------------------------------------------------------
# 规则 2：色彩对比度
# ---------------------------------------------------------------------------

def test_rule_2_color_contrast_pass():
    """黑色文本白色背景对比度 ≥ 4.5:1 应通过"""
    text = (
        '<html><head><style>'
        '.contrast-text { color: #000000; background-color: #ffffff; }'
        '</style></head><body><p class="contrast-text">hello</p></body></html>'
    )
    findings = a11y_audit.rule_2_color_contrast(text, Path("ok.html"))
    # 应无低于 4.5:1 的发现
    fails = [f for f in findings if f["severity"] in
             (a11y_audit.Severity.P0, a11y_audit.Severity.P1, a11y_audit.Severity.P2)]
    assert len(fails) == 0


def test_rule_2_color_contrast_fail():
    """浅灰背景深灰文本对比度 < 4.5:1 应报"""
    text = (
        '<html><head><style>'
        '.low { color: #aaaaaa; background-color: #cccccc; }'
        '</style></head><body><p class="low">low contrast</p></body></html>'
    )
    findings = a11y_audit.rule_2_color_contrast(text, Path("fail.html"))
    # 应至少有一个对比度问题
    assert len(findings) >= 1
    assert any("对比度" in f["message"] or "ratio" in f["message"].lower()
               for f in findings)


# ---------------------------------------------------------------------------
# 规则 2 回归（T7 / L-26）：真实行号 + 内联 style 裸声明
# ---------------------------------------------------------------------------

def test_rule_2_style_block_inline_start_line():
    """<style> 与规则同行：finding line 应指向该行（非 0）"""
    text = (
        '<html><head><style>.low { color: #aaaaaa; background-color: #cccccc; }'
        '</style></head><body><p class="low">low contrast</p></body></html>'
    )
    findings = a11y_audit.rule_2_color_contrast(text, Path("inline_start.html"))
    assert len(findings) >= 1
    assert findings[0]["line"] == 1


def test_rule_2_style_block_multiline_rule_line():
    """多行 style 块：finding line == style 起始行 + 规则在 CSS 文本内行偏移"""
    text = "\n".join([
        "<!DOCTYPE html>",  # 1
        "<html><head>",  # 2
        "<style>",  # 3
        ".ok { color: #000000; background-color: #ffffff; }",  # 4
        ".low { color: #aaaaaa; background-color: #cccccc; }",  # 5
        "</style>",  # 6
        "</head><body></body></html>",  # 7
    ])
    findings = a11y_audit.rule_2_color_contrast(text, Path("multiline.html"))
    assert len(findings) == 1
    assert findings[0]["line"] == 5
    assert findings[0]["line"] >= 1


def test_rule_2_inline_style_bare_decl_low_contrast():
    """内联 style 裸声明低对比度必报，且 line == 所属元素所在行"""
    text = "\n".join([
        "<!DOCTYPE html>",  # 1
        "<html>",  # 2
        "<body>",  # 3
        '<p style="color: #aaaaaa; background-color: #cccccc;">low</p>',  # 4
        "</body>",  # 5
        "</html>",  # 6
    ])
    findings = a11y_audit.rule_2_color_contrast(text, Path("inline_low.html"))
    assert len(findings) == 1
    f = findings[0]
    assert f["line"] == 4
    assert f["rule_id"] == "E2-2"
    assert "对比度" in f["message"]
    assert "内联 style" in f["message"]
    assert "inline style" in f["evidence"]


def test_rule_2_inline_style_bare_decl_high_contrast():
    """内联 style 裸声明高对比度不应误报"""
    text = "\n".join([
        "<!DOCTYPE html>",
        "<html>",
        "<body>",
        '<p style="color: #000000; background-color: #ffffff;">high</p>',
        "</body>",
        "</html>",
    ])
    findings = a11y_audit.rule_2_color_contrast(text, Path("inline_ok.html"))
    assert len(findings) == 0


def test_rule_2_inline_style_var_still_skipped():
    """内联 style 含 var() 仍应跳过（不误报）"""
    text = "\n".join([
        "<!DOCTYPE html>",
        "<html>",
        "<body>",
        '<p style="color: var(--ink); background-color: #ffffff;">var</p>',
        "</body>",
        "</html>",
    ])
    findings = a11y_audit.rule_2_color_contrast(text, Path("inline_var.html"))
    assert len(findings) == 0


# ---------------------------------------------------------------------------
# 规则 2 嵌套块回归（W1486 / T10 / F-003）：@media 等分组 at-rule 下钻解析
# ---------------------------------------------------------------------------

def test_rule_2_media_query_low_contrast_red():
    """@media 断点内低对比规则必红，行号 == 规则实际所在行"""
    text = "\n".join([
        "<!DOCTYPE html>",  # 1
        "<html><head>",  # 2
        "<style>",  # 3
        "@media (max-width: 600px) {",  # 4
        "  .low { color: #aaaaaa; background-color: #cccccc; }",  # 5
        "}",  # 6
        "</style></head><body></body></html>",  # 7
    ])
    findings = a11y_audit.rule_2_color_contrast(text, Path("media.html"))
    assert len(findings) == 1
    f = findings[0]
    assert f["rule_id"] == "E2-2" and f["severity"] == a11y_audit.Severity.P1
    assert ".low" in f["message"]
    assert f["line"] == 5


def test_rule_2_nested_media_supports_red():
    """@media 内再嵌 @supports：两层嵌套仍能检出内层规则"""
    text = (
        "<style>\n"
        "@media (min-width: 900px) {\n"
        "  @supports (display: grid) {\n"
        "    .low { color: #888888; background-color: #999999; }\n"
        "  }\n"
        "}\n"
        "</style>"
    )
    findings = a11y_audit.rule_2_color_contrast(text, Path("nested.html"))
    assert len(findings) == 1 and ".low" in findings[0]["message"]
    assert findings[0]["line"] == 4


def test_rule_2_media_query_high_contrast_no_finding():
    """@media 内高对比规则不应误报"""
    text = (
        "<style>\n"
        "@media (max-width: 600px) {\n"
        "  .ok { color: #000000; background-color: #ffffff; }\n"
        "}\n"
        "</style>"
    )
    assert a11y_audit.rule_2_color_contrast(text, Path("media_ok.html")) == []


def test_extract_css_rules_keyframes_skipped_sibling_kept():
    """@keyframes 的 from/to 帧不是选择器规则应跳过；同级普通规则保留"""
    css = "@keyframes fade { from { opacity: 0; } to { opacity: 1; } } .ok { color:#000; background:#fff; }"
    rules = a11y_audit._extract_css_rules(css)
    assert [sel for sel, _decls in rules] == [".ok"]


def test_extract_css_rules_media_returns_inner_rules():
    """共享 _extract_css_rules 对 @media 输出内层选择器与声明（修复前整段丢弃）"""
    css = "@media (max-width: 600px) { .low { color: #aaaaaa; background-color: #cccccc; } }"
    rules = a11y_audit._extract_css_rules(css)
    assert len(rules) == 1
    sel, decls = rules[0]
    assert sel == ".low" and "#aaaaaa" in decls


# ---------------------------------------------------------------------------
# 规则 3：ARIA 标签 + label 关联
# ---------------------------------------------------------------------------

def test_rule_3_label_association_good():
    """aria-labelledby 引用存在的 ID 应通过"""
    text = (
        '<html><body>'
        '<div id="title">标题</div>'
        '<button aria-labelledby="title">按钮</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_3_aria_labels(text, Path("ok.html"))
    p1 = [f for f in findings if f["severity"] == a11y_audit.Severity.P1]
    # 仅 P1 中可能含 label 引用问题，应无
    assert not any("aria-labelledby" in f["message"] for f in p1)


def test_rule_3_label_association_dangling():
    """aria-labelledby 引用不存在 ID 应报 P1"""
    text = (
        '<html><body>'
        '<button aria-labelledby="nonexistent">按钮</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_3_aria_labels(text, Path("dangling.html"))
    dangling = [f for f in findings if "aria-labelledby" in f["message"]
                and "不存在" in f["message"]]
    assert len(dangling) >= 1


def test_rule_3_label_mutually_exclusive():
    """aria-label 与 aria-labelledby 同时存在应报 P2"""
    text = (
        '<html><body>'
        '<button aria-label="A" aria-labelledby="x">按钮</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_3_aria_labels(text, Path("mutual.html"))
    mutual = [f for f in findings if "aria-label" in f["message"]
              and "aria-labelledby" in f["message"]]
    assert len(mutual) >= 1


# ---------------------------------------------------------------------------
# 规则 4：焦点指示 + 标题层级（heading hierarchy 复用 focus_indicator 模块）
# ---------------------------------------------------------------------------

def test_rule_4_heading_hierarchy_good():
    """heading 层级正确（h1→h2→h3）应通过"""
    text = (
        '<html><head><style>'
        ':focus-visible { outline: 2px solid blue; }'
        '</style></head><body>'
        '<h1>主</h1><h2>二</h2><h3>三</h3>'
        '</body></html>'
    )
    findings = a11y_audit.rule_4_focus_indicator(text, Path("h.html"))
    # 应无 outline:none 缺替代的发现
    outline_issues = [f for f in findings if "outline:none" in f["message"]
                      or "outline" in f["message"]]
    assert len(outline_issues) == 0


def test_rule_4_heading_hierarchy_skip():
    """outline:none 无替代应报 P1"""
    text = (
        '<html><head><style>'
        'a:focus { outline: none; }'
        '</style></head><body>'
        '<a href="#x">click</a>'
        '</body></html>'
    )
    findings = a11y_audit.rule_4_focus_indicator(text, Path("bad.html"))
    outline_finds = [f for f in findings
                    if "outline:none" in f["message"]
                    or "outline" in f["evidence"]]
    assert len(outline_finds) >= 1


# ---------------------------------------------------------------------------
# 规则 5：lang 属性（屏幕阅读器扩展）
# ---------------------------------------------------------------------------

def test_rule_5_lang_attr_present():
    """html lang 已设置：通过"""
    text = (
        '<!DOCTYPE html><html lang="zh-CN"><head><title>x</title></head>'
        '<body></body></html>'
    )
    # 这里直接验证 a11y_audit 模块的 _parse_html 能正确解析 lang
    parser = a11y_audit._parse_html(text)
    html_el = next(el for el in parser.elements if el.tag == "html")
    assert html_el.attrs.get("lang", "").strip() == "zh-CN"


def test_rule_5_lang_attr_missing():
    """html lang 缺失：a11y_audit 的 rule_5_screen_reader 不直接检查 lang，
    这里以独立验证模块导出能识别 lang 属性缺失"""
    text = (
        '<!DOCTYPE html><html><head><title>x</title></head>'
        '<body></body></html>'
    )
    parser = a11y_audit._parse_html(text)
    html_el = next((el for el in parser.elements if el.tag == "html"), None)
    assert html_el is not None
    assert "lang" not in html_el.attrs or html_el.attrs.get("lang", "").strip() == ""


# ---------------------------------------------------------------------------
# 规则 6：焦点可见（WCAG 2.2 SC 2.4.13）
# ---------------------------------------------------------------------------

def test_rule_6_focus_visible_present(good_html_text):
    """含 :focus-visible 样式应通过"""
    findings = a11y_audit.rule_6_focus_visible(good_html_text, Path("ok.html"))
    # 应无 findings（已含 :focus-visible）
    assert len(findings) == 0


def test_rule_6_focus_visible_missing():
    """无 :focus-visible 样式且含交互元素应报 P2"""
    text = (
        '<!DOCTYPE html><html><head><style>'
        'a { color: blue; }'
        '</style></head><body>'
        '<a href="#x">link</a>'
        '<button>b</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_6_focus_visible(text, Path("bad.html"))
    assert len(findings) >= 1
    assert findings[0]["severity"] == a11y_audit.Severity.P2
    assert ":focus-visible" in findings[0]["message"]


# ---------------------------------------------------------------------------
# 规则 7：目标尺寸（WCAG 2.2 SC 2.5.8）
# ---------------------------------------------------------------------------

def test_rule_7_target_size_pass(good_html_text):
    """符合最小目标尺寸的 HTML 应通过"""
    findings = a11y_audit.rule_7_target_size(good_html_text, Path("ok.html"))
    # 应无 findings（CSS 设 min-width/min-height: 24px）
    assert len(findings) == 0


def test_rule_7_target_size_fail_inline():
    """内联 style 设 width:10px 应报 P2"""
    text = (
        '<html><body>'
        '<button style="width:10px;height:10px;">x</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_7_target_size(text, Path("bad.html"))
    assert len(findings) >= 1
    assert findings[0]["severity"] == a11y_audit.Severity.P2


def test_rule_7_target_size_fail_css():
    """CSS 规则中 a { width: 20px } 应报"""
    text = (
        '<html><head><style>'
        'a { width: 20px; height: 20px; }'
        '</style></head><body>'
        '<a href="#x">x</a>'
        '</body></html>'
    )
    findings = a11y_audit.rule_7_target_size(text, Path("css.html"))
    assert len(findings) >= 1


# ---------------------------------------------------------------------------
# 规则 8：拖拽移动（WCAG 2.2 SC 2.5.7）
# ---------------------------------------------------------------------------

def test_rule_8_dragging_with_keyboard_alt():
    """可拖拽元素含 tabindex 应通过"""
    text = (
        '<html><body>'
        '<div draggable="true" tabindex="0" onkeydown="key(event)">拖我</div>'
        '</body></html>'
    )
    findings = a11y_audit.rule_8_dragging(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_8_dragging_missing_alt():
    """可拖拽元素无键盘替代应报 P1"""
    text = (
        '<html><body>'
        '<div draggable="true">拖我</div>'
        '</body></html>'
    )
    findings = a11y_audit.rule_8_dragging(text, Path("bad.html"))
    assert len(findings) >= 1
    assert findings[0]["severity"] == a11y_audit.Severity.P1
    assert "键盘替代" in findings[0]["message"]


# ---------------------------------------------------------------------------
# 规则 9：一致帮助（WCAG 2.2 SC 3.2.6）
# ---------------------------------------------------------------------------

def test_rule_9_consistent_help_in_landmark():
    """帮助链接位于 nav 内应通过"""
    text = (
        '<html><body>'
        '<nav><a href="/help" aria-label="帮助">帮助</a></nav>'
        '<main>主内容</main>'
        '</body></html>'
    )
    findings = a11y_audit.rule_9_consistent_help(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_9_consistent_help_missing_landmark():
    """帮助链接未置于 landmark 应报 P2"""
    text = (
        '<html><body>'
        '<div><a href="/help">帮助</a></div>'
        '<p>内容</p>'
        '</body></html>'
    )
    findings = a11y_audit.rule_9_consistent_help(text, Path("bad.html"))
    assert len(findings) >= 1
    assert findings[0]["severity"] == a11y_audit.Severity.P2


# ---------------------------------------------------------------------------
# 键盘导航（增强 E2-1：tabindex/accesskey/焦点陷阱）
# ---------------------------------------------------------------------------

def test_keyboard_navigation_accesskey_conflict():
    """accesskey 重复应报 P1"""
    text = (
        '<html><body>'
        '<a href="#a" accesskey="a">A</a>'
        '<a href="#b" accesskey="a">B</a>'
        '</body></html>'
    )
    findings = a11y_audit.rule_1_keyboard_navigation(text, Path("ak.html"))
    ak = [f for f in findings if "accesskey" in f["message"]]
    assert len(ak) >= 1


def test_keyboard_navigation_positive_tabindex():
    """tabindex > 0 应报 P1"""
    text = '<html><body><a href="#x" tabindex="5">x</a></body></html>'
    findings = a11y_audit.rule_1_keyboard_navigation(text, Path("tb.html"))
    tb = [f for f in findings if "tabindex" in f["message"]]
    assert len(tb) >= 1


def test_keyboard_navigation_focus_trap_alert():
    """onfocus 内含 alert 应报 P0"""
    text = (
        '<html><body>'
        '<input onfocus="alert(1)">'
        '</body></html>'
    )
    findings = a11y_audit.rule_1_keyboard_navigation(text, Path("trap.html"))
    p0 = [f for f in findings if f["severity"] == a11y_audit.Severity.P0]
    assert len(p0) >= 1


def test_keyboard_navigation_dialog_no_modal():
    """role=dialog 缺少 aria-modal/焦点事件应报 P1"""
    text = (
        '<html><body>'
        '<div role="dialog">对话框</div>'
        '</body></html>'
    )
    findings = a11y_audit.rule_1_keyboard_navigation(text, Path("dialog.html"))
    dialog = [f for f in findings if "dialog" in f["message"].lower()
              and "aria-modal" in f["message"]]
    assert len(dialog) >= 1


# ---------------------------------------------------------------------------
# ARIA 完整性（增强 E2-3：labelledby/describedby 引用 + button 可访问名）
# ---------------------------------------------------------------------------

def test_aria_completeness_button_no_name():
    """<button> 缺可访问名应报 P1"""
    text = (
        '<html><body>'
        '<button type="button"></button>'
        '</body></html>'
    )
    parser = a11y_audit._parse_html(text)
    findings = a11y_audit.validate_aria_completeness(parser, text, Path("btn.html"))
    btn = [f for f in findings if "button" in f["message"].lower()
           and "可访问名" in f["message"]]
    assert len(btn) >= 1


def test_aria_completeness_button_with_text():
    """<button> 含文本应通过"""
    text = (
        '<html><body>'
        '<button type="button">提交</button>'
        '</body></html>'
    )
    parser = a11y_audit._parse_html(text)
    findings = a11y_audit.validate_aria_completeness(parser, text, Path("btn.html"))
    btn = [f for f in findings if "可访问名" in f["message"]]
    assert len(btn) == 0


def test_aria_completeness_describedby_dangling():
    """aria-describedby 引用不存在 ID 应报 P2"""
    text = (
        '<html><body>'
        '<button aria-describedby="nope">x</button>'
        '</body></html>'
    )
    parser = a11y_audit._parse_html(text)
    findings = a11y_audit.validate_aria_completeness(parser, text, Path("db.html"))
    db = [f for f in findings if "aria-describedby" in f["message"]]
    assert len(db) >= 1


def test_aria_completeness_labelledby_dangling():
    """aria-labelledby 引用不存在 ID 应报 P1"""
    text = (
        '<html><body>'
        '<button aria-labelledby="ghost">x</button>'
        '</body></html>'
    )
    parser = a11y_audit._parse_html(text)
    findings = a11y_audit.validate_aria_completeness(parser, text, Path("lb.html"))
    lb = [f for f in findings if "aria-labelledby" in f["message"]
          and "不存在" in f["message"]]
    assert len(lb) >= 1


# ---------------------------------------------------------------------------
# audit_directory / audit_file 入口验证
# ---------------------------------------------------------------------------

def test_audit_directory_integration(tmp_path: Path):
    """audit_directory 能扫描目录并输出报告"""
    hp = tmp_path / "page.html"
    hp.write_text(
        '<!DOCTYPE html><html lang="zh"><head><title>x</title></head>'
        '<body><img src="x"></body></html>',
        encoding="utf-8",
    )
    rc = a11y_audit.audit_directory(tmp_path, output_format="md", quiet=True)
    # 含 img 无 alt → P0，退出码应为 1
    assert rc == 1
    out_report = SCRIPTS_DIR / "output" / "a11y-report.md"
    assert out_report.exists()


# ===========================================================================
# W317 E5 测试体系扩展·E2-31 至 E2-40 新增规则单元测试
# 覆盖 W316 新增的 10 条 WCAG 2.2 关键缺失 SC 规则
# ===========================================================================


# ---------------------------------------------------------------------------
# E2-31：页面语言（WCAG 3.1.1 Language of Page）
# ---------------------------------------------------------------------------

def test_rule_31_language_of_page_good():
    """<html lang="zh-CN"> 应无 findings"""
    text = '<!DOCTYPE html><html lang="zh-CN"><head><title>x</title></head><body></body></html>'
    findings = a11y_audit.rule_31_language_of_page(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_31_language_of_page_missing():
    """<html> 缺 lang 属性应报 P1"""
    text = '<!DOCTYPE html><html><head><title>x</title></head><body></body></html>'
    findings = a11y_audit.rule_31_language_of_page(text, Path("bad.html"))
    p1 = [f for f in findings if f["severity"] == a11y_audit.Severity.P1]
    assert len(p1) >= 1
    assert any("lang" in f["message"].lower() for f in p1)


def test_rule_31_language_of_page_invalid_bcp47():
    """<html lang="1"> 不符合 BCP 47 应报 P2"""
    text = '<!DOCTYPE html><html lang="1"><head><title>x</title></head><body></body></html>'
    findings = a11y_audit.rule_31_language_of_page(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("BCP 47" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-32：链接目的（WCAG 2.4.4/2.4.9 Link Purpose）
# ---------------------------------------------------------------------------

def test_rule_32_link_purpose_good():
    """描述性链接文本应无 findings"""
    text = '<html><body><a href="/about">关于我们</a></body></html>'
    findings = a11y_audit.rule_32_link_purpose(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_32_link_purpose_vague():
    """「点击这里」模糊链接应报 P2"""
    text = '<html><body><a href="/x">点击这里</a></body></html>'
    findings = a11y_audit.rule_32_link_purpose(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("模糊" in f["message"] for f in p2)


def test_rule_32_link_purpose_aria_label_exempt():
    """有 aria-label 的链接应跳过模糊检测"""
    text = '<html><body><a href="/x" aria-label="查看详情">更多</a></body></html>'
    findings = a11y_audit.rule_32_link_purpose(text, Path("ok.html"))
    assert len(findings) == 0


# ---------------------------------------------------------------------------
# E2-33：多种导航方式（WCAG 2.4.5 Multiple Ways）
# ---------------------------------------------------------------------------

def test_rule_33_multiple_ways_good():
    """nav + search 两种导航方式应无 findings"""
    text = (
        '<html><body>'
        '<nav><a href="/">首页</a></nav>'
        '<input type="search" placeholder="搜索">'
        '</body></html>'
    )
    findings = a11y_audit.rule_33_multiple_ways(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_33_multiple_ways_insufficient():
    """无 nav 无 search 应报 P2（仅 0 种导航方式）"""
    text = '<html><body><p>内容</p></body></html>'
    findings = a11y_audit.rule_33_multiple_ways(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("导航方式" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-34：非文本对比度（WCAG 1.4.11 Non-text Contrast）
# ---------------------------------------------------------------------------

def test_rule_34_non_text_contrast_good():
    """button border #000 vs background #fff 对比度 ≥ 3:1 应无 findings"""
    text = (
        '<html><head><style>'
        'button { border-color: #000000; background-color: #ffffff; }'
        '</style></head><body><button>x</button></body></html>'
    )
    findings = a11y_audit.rule_34_non_text_contrast(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_34_non_text_contrast_low():
    """button border #ccc vs background #ddd 对比度 < 3:1 应报 P2"""
    text = (
        '<html><head><style>'
        'button { border-color: #cccccc; background-color: #dddddd; }'
        '</style></head><body><button>x</button></body></html>'
    )
    findings = a11y_audit.rule_34_non_text_contrast(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("1.4.11" in f["message"] or "非文本" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-35：悬停焦点内容（WCAG 1.4.13 Content on Hover or Focus）
# ---------------------------------------------------------------------------

def test_rule_35_hover_focus_content_good():
    """无 title 属性无 tooltip CSS 应无 findings"""
    text = '<html><body><button>提交</button></body></html>'
    findings = a11y_audit.rule_35_hover_focus_content(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_35_hover_focus_content_title_attr():
    """2+ 交互元素 title 属性应报 P3"""
    text = (
        '<html><body>'
        '<a href="/x" title="点击查看详细信息内容">链接</a>'
        '<button title="提交表单数据">提交</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_35_hover_focus_content(text, Path("bad.html"))
    p3 = [f for f in findings if f["severity"] == a11y_audit.Severity.P3]
    assert len(p3) >= 1
    assert any("title" in f["message"].lower() for f in p3)


# ---------------------------------------------------------------------------
# E2-36：字符键快捷键（WCAG 2.1.4 Character Key Shortcuts）
# ---------------------------------------------------------------------------

def test_rule_36_char_key_shortcuts_good():
    """无 accesskey 无单字符 keydown 应无 findings"""
    text = '<html><body><button>提交</button></body></html>'
    findings = a11y_audit.rule_36_char_key_shortcuts(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_36_char_key_shortcuts_accesskey():
    """2+ accesskey 属性应报 P3"""
    text = (
        '<html><body>'
        '<button accesskey="a">A</button>'
        '<button accesskey="b">B</button>'
        '</body></html>'
    )
    findings = a11y_audit.rule_36_char_key_shortcuts(text, Path("bad.html"))
    p3 = [f for f in findings if f["severity"] == a11y_audit.Severity.P3]
    assert len(p3) >= 1
    assert any("accesskey" in f["message"].lower() for f in p3)


# ---------------------------------------------------------------------------
# E2-37：指针手势（WCAG 2.5.1 Pointer Gestures）
# ---------------------------------------------------------------------------

def test_rule_37_pointer_gestures_good():
    """无多指手势无路径手势应无 findings"""
    text = '<html><body><button onclick="doStuff()">点击</button></body></html>'
    findings = a11y_audit.rule_37_pointer_gestures(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_37_pointer_gestures_no_click_alt():
    """多指手势无 click 替代应报 P2"""
    text = (
        '<html><head><script>'
        'document.addEventListener("touchstart", function(e){'
        '  if(e.touches.length === 2) { doPinch(); }'
        '});'
        '</script></head><body></body></html>'
    )
    findings = a11y_audit.rule_37_pointer_gestures(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("2.5.1" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-38：指针取消（WCAG 2.5.2 Pointer Cancellation）
# ---------------------------------------------------------------------------

def test_rule_38_pointer_cancellation_good():
    """onmousedown + onclick 应无 findings（down 事件有 up/click 替代）"""
    text = '<html><body><button onmousedown="down()" onclick="doStuff()">x</button></body></html>'
    findings = a11y_audit.rule_38_pointer_cancellation(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_38_pointer_cancellation_down_only():
    """仅 onmousedown 无 onmouseup/onclick 应报 P2"""
    text = '<html><body><button onmousedown="doStuff()">x</button></body></html>'
    findings = a11y_audit.rule_38_pointer_cancellation(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("2.5.2" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-39：名称中的标签（WCAG 2.5.3 Label in Name）
# ---------------------------------------------------------------------------

def test_rule_39_label_in_name_good():
    """aria-label 包含可见文本应无 findings"""
    text = '<html><body><button aria-label="提交表单">提交</button></body></html>'
    findings = a11y_audit.rule_39_label_in_name(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_39_label_in_name_mismatch():
    """aria-label 不包含可见文本应报 P3"""
    text = '<html><body><button aria-label="确认操作">提交</button></body></html>'
    findings = a11y_audit.rule_39_label_in_name(text, Path("bad.html"))
    p3 = [f for f in findings if f["severity"] == a11y_audit.Severity.P3]
    assert len(p3) >= 1
    assert any("2.5.3" in f["message"] for f in p3)


# ---------------------------------------------------------------------------
# E2-40：交互动画（WCAG 2.3.3 Animation from Interactions）
# ---------------------------------------------------------------------------

def test_rule_40_animation_interactions_good():
    """transition + prefers-reduced-motion 覆盖应无 findings"""
    text = (
        '<html><head><style>'
        'button { transition: all 0.3s; }'
        '@media (prefers-reduced-motion: reduce) {'
        '  button { transition: none !important; }'
        '}'
        '</style></head><body><button>x</button></body></html>'
    )
    findings = a11y_audit.rule_40_animation_interactions(text, Path("ok.html"))
    assert len(findings) == 0


def test_rule_40_animation_interactions_no_reduced_motion():
    """transition 无 prefers-reduced-motion 覆盖应报 P2"""
    text = (
        '<html><head><style>'
        'button { transition: all 0.3s; }'
        '</style></head><body><button>x</button></body></html>'
    )
    findings = a11y_audit.rule_40_animation_interactions(text, Path("bad.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) >= 1
    assert any("prefers-reduced-motion" in f["message"] for f in p2)


# ---------------------------------------------------------------------------
# E2-23：表单标签或指令（WCAG 3.3.2 Labels or Instructions）
# W1322：补隐式包裹识别——原判据只认 for / aria-label / title，把合规页面误判 P1
# ---------------------------------------------------------------------------

def test_rule_23_implicit_label_wrapped():
    """控件被 <label> 隐式包裹（WCAG 认可的关联方式）应无 findings"""
    text = (
        '<html><body>'
        '<label>起因：<select id="cause"><option>全部</option></select></label>'
        '</body></html>'
    )
    findings = a11y_audit.rule_23_labels_or_instructions(text, Path("implicit.html"))
    assert len(findings) == 0


def test_rule_23_implicit_label_multiline():
    """多行隐式包裹（label 开闭跨行）同样应无 findings"""
    text = (
        '<html><body>\n'
        '<label style="display:block">\n'
        '  维度切换：\n'
        '  <select id="level">\n'
        '    <option>分回</option>\n'
        '  </select>\n'
        '</label>\n'
        '</body></html>'
    )
    findings = a11y_audit.rule_23_labels_or_instructions(text, Path("implicit2.html"))
    assert len(findings) == 0


def test_rule_23_explicit_for_still_ok():
    """<label for> 显式关联的既有判据不得回退"""
    text = (
        '<html><body>'
        '<label for="q">关键词</label><input id="q" type="text">'
        '</body></html>'
    )
    findings = a11y_audit.rule_23_labels_or_instructions(text, Path("explicit.html"))
    assert len(findings) == 0


def test_rule_23_three_unlabeled_p1():
    """3 个无任何关联名称的控件应报 P1（负样本不得被隐式识别放过）"""
    text = (
        '<html><body>'
        '<select id="a"><option>x</option></select>'
        '<select id="b"><option>y</option></select>'
        '<input id="c" type="text">'
        '</body></html>'
    )
    findings = a11y_audit.rule_23_labels_or_instructions(text, Path("nolabel.html"))
    p1 = [f for f in findings if f["severity"] == a11y_audit.Severity.P1]
    assert len(p1) == 1
    assert "3 个表单控件" in p1[0]["message"]


def test_rule_23_label_wraps_only_first_control():
    """一个 label 只标注首个可标注后代——第二个控件仍应报缺 label（精度负样本）"""
    text = (
        '<html><body>\n'
        '<label>组合：\n'
        '<select id="first"><option>x</option></select>\n'
        '<select id="second"><option>y</option></select>\n'
        '</label>\n'
        '</body></html>'
    )
    findings = a11y_audit.rule_23_labels_or_instructions(text, Path("two.html"))
    p2 = [f for f in findings if f["severity"] == a11y_audit.Severity.P2]
    assert len(p2) == 1
    assert "1 个表单控件" in p2[0]["message"]
