"""W1462 形态字段回填守卫：A 类查明的 8 处须带 `⇒ **形态**`，且降级项明确标注。

W1458 方案 §3.4 的格式要求：`⇒ **形态**：<一句话>（带实测批次）`，写在条目正文末尾。
本批把 W1460/W1461 查明的锚点与降级写进坑表，此测试防回退（防有人重写条目时丢掉形态字段）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TOPICS = ROOT / "docs" / "agent" / "archive-criteria" / "pitfalls-topics"


def _entry(topic, keyword):
    for ln in (TOPICS / topic).read_text(encoding="utf-8").splitlines():
        if ln.startswith("- **") and keyword in ln:
            return ln
    return ""


ANCHORED = [
    ("css-visual.md", "提交期与推送期的门禁必须分层", "pre_push_gate"),
    ("flow-collab.md", "改/加 Markdown 会连锁触发搜索索引与 CSP", "第 46 槽"),
    ("flow-collab.md", "BOM 二分法", "check_powershell_parse"),
    ("flow-collab.md", "页面内嵌数据令牌化时必须同步 dataset JSON 副本", "check_data_copy_chain"),
    ("flow-collab.md", "新判据接入 CI 优先", "铁律 8"),
    ("git-concurrency.md", "W537 三新规", "bump_version"),
]

DOWNGRADED = [
    ("flow-collab.md", "required check 名是分支保护的匹配键"),
    ("flow-collab.md", "CI 观测面两条纪律"),
]


def test_anchored_entries_have_form_field():
    """6 条已查明锚点的条目必须带形态字段，且字段里要写出**真实锚点名**（不是只写槽号）。"""
    missing = []
    for topic, key, anchor in ANCHORED:
        entry = _entry(topic, key)
        assert entry, "找不到条目：%s / %s" % (topic, key)
        if "⇒ **形态**" not in entry:
            missing.append("%s / %s（缺形态字段）" % (topic, key))
        elif anchor not in entry:
            missing.append("%s / %s（形态里缺锚点名 %r）" % (topic, key, anchor))
    assert not missing, "形态字段回填不全：%s" % missing


def test_downgraded_entries_marked_not_machine_checkable():
    """2 条降级项必须明确标注「不可机检」并给出理由，避免下次又被误判为「已守卫」。"""
    bad = []
    for topic, key in DOWNGRADED:
        entry = _entry(topic, key)
        assert entry, "找不到条目：%s / %s" % (topic, key)
        if "⇒ **形态**" not in entry or "不可机检" not in entry:
            bad.append("%s / %s" % (topic, key))
    assert not bad, "降级项未标注不可机检：%s" % bad


def test_form_field_format_is_consistent():
    """形态字段格式统一：`⇒ **形态**：` 起首，且带批次号（可追溯是哪批测的）。"""
    bad = []
    for topic in ("css-visual.md", "flow-collab.md", "git-concurrency.md",
                  "cascade-changelog.md", "data-trust.md", "js-csp-runtime.md"):
        for ln in (TOPICS / topic).read_text(encoding="utf-8").splitlines():
            if "⇒ **形态**" not in ln:
                continue
            if not re.search(r"⇒ \*\*形态\*\*：", ln):
                bad.append("%s: 形态标记格式异常" % topic)
            elif not re.search(r"W1[0-9]{3}", ln):
                bad.append("%s: 形态字段缺批次号 | %s" % (topic, ln[-40:]))
    assert not bad, "形态字段格式问题：%s" % bad[:5]
