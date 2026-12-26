"""W1464 C 类 27 条重合项回填守卫。

W1463 去重结论：30 条候选里 27 条与 B 类判据重合（同一坑的第二种表述）。本批给这 27 条补
`⇒ **形态**：<锚点>（W####）`——让「已守卫」不再是自述，而是可追到具体判据。

三条排除在外的：CRLF（触发面已消失）/ if-return 死代码（形态难判）/ 隐式属性（W1463 已落地）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TOPICS = ROOT / "docs" / "agent" / "archive-criteria" / "pitfalls-topics"

# 27 条：(文件, 关键词, 必须出现在形态字段里的锚点特征)
BACKFILLED = [
    ("cascade-changelog.md", "机械剥离 CSS 注释", "INLINED_MARKER_RE"),
    ("cascade-changelog.md", "并行会话撞", "reservation_issues"),
    ("css-visual.md", "括号/引号平衡", "check_structure"),
    ("css-visual.md", "inline_css", "inline_css"),
    ("css-visual.md", "J2 视觉回归", "chart_render_probe"),
    ("css-visual.md", "公共层原件", "INLINED_MARKER_RE"),
    ("data-trust.md", "验收数字", "test_changelog_numbers_are_measured_this_batch"),
    ("data-trust.md", "_cite_probe", "_cite_probe"),
    ("flow-collab.md", "新增门禁脚本必须同批接线", "check_script_coverage"),
    ("flow-collab.md", "共享机制必须写入仓库内文件", "test_shared_mechanisms_are_tracked"),
    ("flow-collab.md", "跨批通用判据脚本必须留在", "test_script_root_resolution_matches_location"),
    ("flow-collab.md", "取值优先级", "正例C"),
    ("flow-collab.md", "合成密钥", "test_no_high_entropy_secret_in_test_fixtures"),
    ("flow-collab.md", "冒号陷阱", "test_workflow_yaml_parses"),
    ("flow-collab.md", "台账最大号", "W_RE"),
    ("flow-collab.md", "占号", "test_reserve_root_is_repo_root"),
    ("flow-collab.md", "大小写不敏感", "SCRIPT_RE"),
    ("flow-collab.md", "重指向判据", "test_no_goatcounter_guard_relocated_not_deleted"),
    ("flow-collab.md", "扫描面必须宽于", "test_shell_install_guard_covers_whole_repo"),
    ("flow-collab.md", "回到基线重跑", "test_baseline_rerun_discipline_documented"),
    ("flow-collab.md", "改动集", "HEAD~1"),
    ("git-concurrency.md", "脚本三档归位", "check_script_coverage"),
    ("git-concurrency.md", "touches", "preflight_check"),
    ("js-csp-runtime.md", "generate_csp", "generate_csp"),
    ("js-csp-runtime.md", "isort", "noqa: I001"),
    ("js-csp-runtime.md", "第三次复发", "test_csp_hash_zero_drift"),
    ("js-csp-runtime.md", "CSP 哈希失配", "_step_cspcheck"),
]


def _entries(topic, keyword):
    return [ln for ln in (TOPICS / topic).read_text(encoding="utf-8").splitlines()
            if ln.startswith("- **") and keyword in ln]


def test_c_class_backfill_all_have_form_with_anchor():
    """27 条重合项必须带形态字段，且字段里写出**真实锚点名**（不是「已由 B 类覆盖」这类空话）。"""
    bad = []
    for topic, key, anchor in BACKFILLED:
        rows = _entries(topic, key)
        if not rows:
            bad.append("%s / %s：找不到条目" % (topic, key))
            continue
        # 可能多行命中（同一关键词出现在多条），任一带形态即可
        hit = next((r for r in rows if "⇒ **形态**" in r and anchor in r), None)
        if hit is None:
            with_form = [r for r in rows if "⇒ **形态**" in r]
            if not with_form:
                bad.append("%s / %s：缺形态字段" % (topic, key))
            else:
                bad.append("%s / %s：形态里缺锚点名 %r" % (topic, key, anchor))
    assert not bad, "C 类回填不全：%s" % bad[:5]


def test_form_count_meets_target():
    """形态字段总数须达到回填目标（W1462 的 8 + W1461 的 1 + W1464 的 27 ≥ 36）。"""
    total = sum((TOPICS / p.name).read_text(encoding="utf-8").count("⇒ **形态**：")
                for p in TOPICS.glob("*.md"))
    assert total >= 36, "形态字段仅 %d 处（目标 ≥36）" % total


def test_no_refilled_entry_lacks_batch_tag():
    """每条形态字段都必须带实测批次号（可追溯是哪批核的）。"""
    bad = []
    for p in TOPICS.glob("*.md"):
        for ln in p.read_text(encoding="utf-8").splitlines():
            if "⇒ **形态**" in ln and not re.search(r"W1[0-9]{3}", ln):
                bad.append("%s: %s" % (p.name, ln[-40:]))
    assert not bad, "形态字段缺批次号：%s" % bad[:3]
