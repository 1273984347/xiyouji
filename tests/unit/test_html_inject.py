"""W1511 回归锁：站点 HTML 脚本标签注入公共实现（utils/html_inject.py）。

锁定从 inject_rum.py / inject_visit_log.py 收敛出的行为契约：
  ① 相对路径按目录深度计算且用 POSIX 分隔符；
  ② 幂等跳过 / 优先 </head> 前、后退 </body> 前、无锚点返回 no-anchor；
  ③ --check 模式只报告不写盘；
  ④ 注入后的标签逐字形态（缩进两空格 + defer）。
"""

import os

from utils.html_inject import compute_script_rel_src, inject_script_tag


def test_rel_src_depth_and_posix_separators(tmp_path=None):
    site = os.path.join("repo", "site")
    rel_script = os.path.join("js", "rum.js")
    assert compute_script_rel_src(site, rel_script, os.path.join(site, "index.html")) == "js/rum.js"
    assert compute_script_rel_src(site, rel_script, os.path.join(site, "data", "a.html")) == "../js/rum.js"
    assert (
        compute_script_rel_src(site, rel_script, os.path.join(site, "chapters", "a", "b.html"))
        == "../../js/rum.js"
    )


def test_inject_before_head_and_idempotent(tmp_path):
    site = tmp_path / "site"
    (site / "data").mkdir(parents=True)
    page = site / "data" / "a.html"
    page.write_text("<html><head><title>t</title></head><body></body></html>", encoding="utf-8")
    tag = '  <script defer src="../js/rum.js"></script>\n'

    assert inject_script_tag(str(page), str(site), os.path.join("js", "rum.js"), "rum.js", guard=open) == "injected"
    text = page.read_text(encoding="utf-8")
    assert tag + "</head>" in text
    # 第二次遇到 MARKER 即幂等跳过
    assert inject_script_tag(str(page), str(site), os.path.join("js", "rum.js"), "rum.js") == "skip"


def test_inject_uppercase_head_and_body_fallback(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    p_head = site / "h.html"
    p_head.write_text("<HTML><HEAD></HEAD><BODY>x</BODY></HTML>", encoding="utf-8")
    assert (
        inject_script_tag(str(p_head), str(site), os.path.join("js", "visit-log.js"), "visit-log.js", guard=open)
        == "injected"
    )
    assert '  <script defer src="js/visit-log.js"></script>\n</HEAD>' in p_head.read_text(encoding="utf-8")

    p_body = site / "b.html"
    p_body.write_text("<html><body>hi</body></html>", encoding="utf-8")
    assert (
        inject_script_tag(str(p_body), str(site), os.path.join("js", "visit-log.js"), "visit-log.js", guard=open)
        == "injected"
    )
    assert '  <script defer src="js/visit-log.js"></script>\n</body>' in p_body.read_text(encoding="utf-8")


def test_no_anchor_and_check_only_do_not_write(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    p = site / "plain.html"
    p.write_text("<html><div>no anchors</div></html>", encoding="utf-8")
    assert inject_script_tag(str(p), str(site), os.path.join("js", "rum.js"), "rum.js") == "no-anchor"

    p2 = site / "ok.html"
    p2.write_text("<html><head></head><body></body></html>", encoding="utf-8")
    before = p2.read_text(encoding="utf-8")
    assert inject_script_tag(str(p2), str(site), os.path.join("js", "rum.js"), "rum.js", check_only=True) == "would-inject"
    assert p2.read_text(encoding="utf-8") == before, "check_only 绝不写盘"


def test_visit_log_precise_marker_skips_tag_but_injects_plain_mention(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    marker = 'visit-log.js"></script>'

    p_done = site / "done.html"
    p_done.write_text(
        '<html><head><script defer src="js/visit-log.js"></script></head><body></body></html>', encoding="utf-8"
    )
    assert inject_script_tag(str(p_done), str(site), os.path.join("js", "visit-log.js"), marker) == "skip"

    # 正文只提到 visit-log.js（无 script 闭合特征）不应被伪幂等跳过
    p_mention = site / "mention.html"
    p_mention.write_text("<html><head></head><body>见 visit-log.js 说明</body></html>", encoding="utf-8")
    assert (
        inject_script_tag(str(p_mention), str(site), os.path.join("js", "visit-log.js"), marker, guard=open)
        == "injected"
    )
