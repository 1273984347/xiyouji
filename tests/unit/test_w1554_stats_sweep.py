"""test_w1554_stats_sweep.py — stats.py C5b CHANGELOG 口径块 sweep 域根修单测（W1554）

根因：旧 sweep_markers 裸子串 find("## [Unreleased]") 命中历史 W 段正文里的反引号引用，
把扫面截进历史段导致底部真口径块漏扫（C5b 六键漂移假红），且 head+tail 拼接重排段落。
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import stats as S  # noqa: E402


def test_sweep_changelog_text_skips_history_mentions_and_preserves_order():
    text = (
        "# 更新日志头部口径区\n"
        "> 计数 10<!--stats:html_total--> 头部标记应刷新\n"
        "### W1554（2026-12-28）：顶段\n"
        "> 当前段内 55<!--stats:html_total--> 属段体不属头部与 Unreleased\n\n"
        "### W1537（2026-12-26）：历史段含 `## [Unreleased]` 反引号引用\n"
        "> 历史示例 999<!--stats:html_total--> 绝不许改\n\n"
        "### W1536（2026-12-26）：更早历史段\n"
        "> 再一条 888<!--stats:html_total--> 不改\n\n"
        "## [Unreleased]\n"
        "> **全站页数口径**：HTML 共 878<!--stats:html_total--> 页（site/data 91<!--stats:site_data_html-->）\n"
    )
    values = {"html_total": 882, "site_data_html": 91}

    def sub(ln):
        return S.RE_STAT_MARK.sub(
            lambda m: (str(values[m.group("key")]) + m.group("mark"))
            if m.group("key") in values and str(values[m.group("key")]) != m.group("num")
            else m.group(0),
            ln,
        )

    out = S._sweep_changelog_text(text, sub)
    lines = out.split("\n")
    # 1. 顶部非历史行刷新
    assert "882<!--stats:html_total-->" in lines[1] and "55<!--stats:html_total-->" in out
    # 2. 历史段正文反引号不误判，历史标记原样保留
    assert "999<!--stats:html_total-->" in out and "888<!--stats:html_total-->" in out
    # 3. 底部真 [Unreleased] 内口径块被刷新，且位置仍在历史段之后（未重排）
    assert out.rindex("## [Unreleased]") > out.index("### W1537")
    assert "> **全站页数口径**：HTML 共 882<!--stats:html_total--> 页（site/data 91<!--stats:site_data_html-->）" in out
    # 4. 行数完全不变
    assert len(lines) == len(text.split("\n"))
