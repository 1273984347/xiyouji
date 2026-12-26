#!/usr/bin/env python3
"""test_preflight_touches.py — 批次开工前置核验器的 touches 解析与交集判定（W897 批）

背景：W896 批实测发现 `scripts/preflight_check.py` 的 touches 解析**只按逗号切分**，
而台账的 touches 列自 W739 起实际用「·」分隔 ⇒ 整串被当成一项 ⇒
**交集检查恒空假绿** ⇒「PREFLIGHT PASS·无交集」是无效结论（撞面防护形同虚设）。

本测试锁定三件事：
  ① `_split_touches` 兼容多分隔符（, ， 、 · •）；
  ② `_locate_touches` 能正确解析台账格式（含「·」的 touches 列）；
  ③ `touches_conflict` 在解析正确时能真的报出交集（不再恒空）。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import preflight_check as pf  # noqa: E402


@pytest.mark.parametrize("raw,expect", [
    ("a.py,b.py", {"a.py", "b.py"}),
    ("a.py·b.py", {"a.py", "b.py"}),
    ("a.py、b.py", {"a.py", "b.py"}),
    ("a.py，b.py", {"a.py", "b.py"}),
    ("a.py • b.py", {"a.py", "b.py"}),
    ("a.py", {"a.py"}),
    ("", set()),
    ("  a.py  ,  b.py  ", {"a.py", "b.py"}),
])
def test_split_touches_multi_separator(raw, expect):
    assert pf._split_touches(raw) == expect


def test_locate_touches_reads_middle_dot_column():
    """台账格式：末列是 touches 且用「·」分隔（真实台账写法）。"""
    cells = ["W895", "标题", "abc123", "已立段", "**已收官**", "主会话", "a.py·b.py"]
    assert pf._locate_touches(cells) == {"a.py", "b.py"}


def test_locate_touches_placeholder_is_empty_set():
    for ph in getattr(pf, "_TOUCHES_PLACEHOLDERS", ("—", "-", "")):
        cells = ["W895", "标题", "abc123", "已立段", "**已收官**", "主会话", ph]
        assert pf._locate_touches(cells) == set(), "占位符 %r 应归一为空集" % ph


def test_rejection_pairs_excludes_self_claim():
    """认领后的 preflight 复跑不得自撞（W976 修）：self_num 行必须退出拒绝集。

    旧病根：拒绝循环遍历全部在途行含自己 ⇒ 认领 W976 后自查必红，
    而代码 docstring 与 NOTE 文案都声称「本批自己·交集检查已排除」。
    """
    inflight = [
        {"w": 962, "touches": ["scripts/batch_cascade.py"]},
        {"w": 976, "touches": ["scripts/batch_cascade.py", "CHANGELOG.md"]},
    ]
    bad = pf.rejection_pairs(inflight, {"scripts/batch_cascade.py"}, self_num=976)
    assert bad == [(962, ["scripts/batch_cascade.py"])]
    # 不传 self_num 时保持旧行为（全量拒绝集·返回参与命中的双方元素去重排序）
    assert pf.rejection_pairs(inflight, {"scripts/batch_cascade.py"}) == [
        (962, ["scripts/batch_cascade.py"]),
        (976, ["scripts/batch_cascade.py"]),
    ]


def test_conflict_is_detected_across_separators():
    """回归锁定：台账侧用「·」、命令行侧用「·」时，交集必须报得出（不再恒空）。"""
    ledger_touches = pf._split_touches("scripts/a.py·scripts/b.py")
    mine = pf._split_touches("scripts/b.py·scripts/c.py")
    assert pf.touches_conflict(ledger_touches, mine) == ["scripts/b.py"]
    # 反向：完全不相交时不得误报
    assert pf.touches_conflict(pf._split_touches("x.py·y.py"), pf._split_touches("z.py")) == []


# ---- W903：语义归一族（注记剥离 + 目录前缀匹配·机制审查报告 F1）----

def test_split_touches_strips_annotation():
    """带尾注声明的元素须归一为纯路径（W901 认领行实证形态）。"""
    assert pf._split_touches("scripts/check_doc_sync.py（管控件·用户已批）") == {"scripts/check_doc_sync.py"}


def test_wildcard_dir_conflicts_with_file_inside():
    """X/** 目录声明 vs 对方具体文件声明必须报冲突（旧字面比对恒空·假绿）。"""
    ledger = pf._split_touches("docs/11-方案报告/**（22 文件移动 + README 重构）")
    mine = pf._split_touches("docs/11-方案报告/README.md")
    assert pf.touches_conflict(ledger, mine) != []


def test_dir_slash_form_conflicts_with_file_inside():
    """X/ 斜杠目录形态同样前缀命中。"""
    assert pf.touches_conflict({"docs/11-方案报告/"}, {"docs/11-方案报告/计划方案/T01.md"}) != []


def test_prefix_match_is_bidirectional():
    """本方声明目录、对方声明具体文件时同样命中（对称）。"""
    # W1157：pitfalls 正本迁根后样例改用仍在 docs/agent/ 的 gates.md（机制不变·样例随迁）
    assert pf.touches_conflict({"docs/agent/archive-criteria/gates.md"}, {"docs/agent/**"}) != []


def test_prefix_match_no_false_positive_on_sibling_names():
    """前缀须整段（X/）——同名前缀的兄弟路径不得误报。"""
    assert pf.touches_conflict({"CHANGELOG.md"}, {"CHANGELOGS.md"}) == []
    assert pf.touches_conflict({"docs/x"}, {"docs2/y"}) == []


def test_w900_ledger_row_replay():
    """W900 认领行原文回放：通配+注记形态 vs 并行批可能声明的任一子目录文件。"""
    w900 = pf._split_touches(
        "docs/11-方案报告/**（22 文件移动 + README 重构）· docs/10-方法论沉淀/多Agent干扰治理与touches纪律.md · CHANGELOG.md")
    other = pf._split_touches("docs/11-方案报告/审查与评审/架构评审报告-2026-10-21.md · site/index.html")
    hits = pf.touches_conflict(w900, other)
    assert any("架构评审报告" in h for h in hits), "目录面撞车必须被机器拦下（W825/W893 两起漏拦的根因）"

# ---- W908：状态列定位放宽（嵌套括号长尾收官格·A-T07 族配套 ST-07）----

def test_locate_status_nested_paren_tail():
    """W906 式长尾收官格（含嵌套括号证据）必须被识别为已收官——原单层紧匹配拒识。"""
    cells = ["W906", "主题", "hash", "版段",
             "**已收官**（b7e2d697·self-test 33/33（T32/T33 双向锁）·verify 全绿）",
             "主会话", "a.py·b.py"]
    assert pf._locate_status(cells).startswith("**已收官**")
    assert not pf.is_inflight(pf._locate_status(cells))


def test_locate_status_pipe_split_row_still_finds_status():
    """主题含竖线切碎行（W825 形态）时·长尾收官格仍能右起定位（不再依赖 cells[4] 回退）。"""
    cells = ["W906", "主题左", "主题右含竖线段", "hash", "版段",
             "**已收官**（hash·证据（嵌套））", "主会话", "a.py"]
    assert "已收官" in pf._locate_status(cells)

# ---- W1449：touches 入口归一的负样本（上游已处理 vs 本层兜底，分工要测准）----



@pytest.mark.parametrize("raw,expect", [
    ("docs\\11-方案报告\\**", "docs/11-方案报告/**"),
    ("./scripts/foo.py", "scripts/foo.py"),
    ("  `scripts/foo.py`  ", "scripts/foo.py"),
    ("docs/11-方案报告/**（说明）", "docs/11-方案报告/**"),
    ("scripts/a(b).py", "scripts/a(b).py"),
    ("", ""),
])
def test_norm_touch_normalizes(raw, expect):
    assert pf.norm_touch(raw) == expect


def test_backslash_dir_declaration_hits():
    """① 反斜杠目录声明（上游不处理）：旧实现按 `/` 锚定必漏。"""
    hits = pf.touches_conflict(["docs\\11-方案报告\\**"], ["docs/11-方案报告/x.md"])
    assert hits, "反斜杠目录声明必须命中"


def test_dot_slash_prefix_hits():
    """② 前导 `./`（上游不处理）：`--touches ./a.py` 与 `a.py` 旧口径字面不等。"""
    hits = pf.touches_conflict(["./scripts/foo.py"], ["scripts/foo.py"])
    assert hits, "前导 ./ 必须归一后命中"


def test_split_touches_strips_fullwidth_note_upstream():
    """③ 上游分工：全角注记由 `_split_touches` 整体丢弃（W903）——本层不重复承担。"""
    split = pf._split_touches("docs/11-方案报告/**（22 文件移动）· CHANGELOG.md")
    assert "docs/11-方案报告/**" in split
    assert all("（" not in t for t in split)


def test_sibling_prefix_not_false_positive():
    """负样本：兄弟同名目录（docs/x vs docs2/y）不得误报（W903 锚定整段 X/）。"""
    assert pf.touches_conflict(["docs/x/"], ["docs2/y.py"]) == []


def test_real_paren_in_filename_not_mangled():
    """负样本：真实文件名含半角括号不得被注记剥离误伤。"""
    assert pf.touches_conflict(["scripts/a(b).py"], ["scripts/a(b).py"])

# ---- W1450：通配语义与无尾斜杠目录（探测实证的三处残余漏判）----

@pytest.mark.parametrize("inflight,mine", [
    ("**/*.py", "scripts/x.py"),
    ("scripts/**/x.py", "scripts/a/x.py"),
    ("docs/a", "docs/a/b.md"),
])
def test_glob_and_no_slash_dir_hits(inflight, mine):
    """裸通配 / 中间通配 / 无尾斜杠目录 —— 旧实现走字面比较恒不命中（W1450 探测）。"""
    assert pf.touches_conflict(pf._split_touches(inflight), pf._split_touches(mine)), \
        "%s 应命中 %s" % (inflight, mine)


@pytest.mark.parametrize("inflight,mine", [
    ("**/*.py", "docs/x.md"),
    ("docs/a", "docs/ab.py"),
    ("scripts/*.py", "scripts/sub/x.py"),
])
def test_glob_negative_no_false_positive(inflight, mine):
    """负样本：通配不跨段匹配、无尾斜杠目录不误伤兄弟名、单段 * 不进子目录。"""
    assert pf.touches_conflict(pf._split_touches(inflight), pf._split_touches(mine)) == []


def test_manifest_naming_contract_single_source():
    """W1450 契约：清单命名唯一来源 = gate_common.manifest_relpath（禁本地复刻）。"""
    from utils import gate_common as gc
    assert gc.manifest_relpath("W1449") == "scripts/output/_w1449_cascade_files.txt"
    src = (Path(__file__).resolve().parent.parent.parent / "scripts" / "batch_closeout.py").read_text(
        encoding="utf-8")
    assert "_cascade_files_%s.txt" % "" not in src, "batch_closeout 仍在本地拼清单名（契约漂移）"

# ---- W1451：登记面识别归一 + 分派逻辑（此前埋在 main 里，零测试）----

@pytest.mark.parametrize("tok,expect", [
    ("docs/00-导读/W批次编号对账表.md", True),
    ("docs/11-方案报告/README.md", True),
    ("`docs/11-方案报告/README.md`", True),
    ("./docs/00-导读/W批次编号对账表.md", True),
    ("docs\\00-导读\\W批次编号对账表.md", True),
    ("scripts/foo.py", False),
    ("docs/00-导读/项目说明.md", False),
])
def test_register_surface_normalizes_before_match(tok, expect):
    """W1451：登记面识别必须先归一——旧实现比对原始串 ⇒ `./` 与反斜杠形态被当硬面 ⇒ 误拒。"""
    assert pf._is_register_surface(tok) is expect


def _row(w, touches):
    return {"w": w, "status": "进行中", "touches": touches}


def test_classify_hard_surface_still_rejects():
    """硬面照旧拒绝：本批声明 site 页，在途批也声明同一页 ⇒ 进 bad。"""
    inflight = [_row(9001, ["site/index.html"])]
    _hard, _reg, bad, reg_hits = pf.classify_touch_hits(inflight, ["site/index.html"], 9002)
    assert [w for w, _c in bad] == [9001]
    assert reg_hits == []


def test_classify_register_surface_only_notes():
    """登记面只 NOTE 不拒绝：本批与在途批同时写台账 ⇒ bad 空、reg_hits 有（W935 判据 E）。"""
    inflight = [_row(9001, ["docs/00-导读/W批次编号对账表.md"])]
    _hard, reg, bad, reg_hits = pf.classify_touch_hits(
        inflight, ["docs/00-导读/W批次编号对账表.md"], 9002)
    assert bad == [], "登记面不得进拒绝集（否则纪律在准入阶段被架空）"
    assert reg_hits and reg_hits[0][0] == 9001
    assert reg == {"docs/00-导读/W批次编号对账表.md"}


def test_classify_mixed_surface_splits_correctly():
    """混合声明：台账进登记面、site 页进硬面 ⇒ 只报 site 冲突，台账只 NOTE。"""
    inflight = [_row(9001, ["docs/00-导读/W批次编号对账表.md", "site/index.html"])]
    mine = ["docs/00-导读/W批次编号对账表.md", "site/index.html"]
    hard, reg, bad, reg_hits = pf.classify_touch_hits(inflight, mine, 9002)
    assert hard == {"site/index.html"}
    assert reg == {"docs/00-导读/W批次编号对账表.md"}
    assert [w for w, _c in bad] == [9001]
    assert [w for w, _c in reg_hits] == [9001]


def test_classify_excludes_self_batch():
    """排除本批自身：自己的在途行不得自撞（W976）。"""
    inflight = [_row(9002, ["site/index.html"])]
    _hard, _reg, bad, reg_hits = pf.classify_touch_hits(inflight, ["site/index.html"], 9002)
    assert bad == []
    assert reg_hits == []


def test_classify_multiple_inflight_batches():
    """多批并发：两批各自撞不同面 ⇒ 两条独立拒绝，顺序按传入序。"""
    inflight = [_row(9001, ["site/index.html"]), _row(9003, ["scripts/x.py"])]
    _hard, _reg, bad, _rh = pf.classify_touch_hits(inflight, ["site/index.html", "scripts/x.py"], 9002)
    assert [w for w, _c in bad] == [9001, 9003]


def test_classify_clean_when_no_overlap():
    """无交集 ⇒ 两集皆空（防恒红）。"""
    inflight = [_row(9001, ["docs/a/"])]
    _hard, _reg, bad, reg_hits = pf.classify_touch_hits(inflight, ["scripts/x.py"], 9002)
    assert bad == [] and reg_hits == []
