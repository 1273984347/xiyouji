"""W1308 单元测试·治理文档归档腾窗（迁出量最小化 + 两面同下界对齐 + 编号规则段保护）

覆盖：
  - plan_by_size      迁出量 = 「体积刚好达标」的**最小**段数（原实现以 chunk 为固定步长
                       ⇒ 在「正本段数 < chunk + 保留底线」时被迫迁到击穿铁律 22 底线；
                       实测 file-index 正本 50 段·仅超窗 820 B ⇒ 原实现迁 44 段⇒剩 6 段⇒断言红）
  - _rule_seg_index   末尾文件级块内的编号规则串**不构成**迁出禁令（CHANGELOG 假阳性：
                       规则串实际在「## [Unreleased]」块内·该块不随段迁出）
  - plan_align_below  对齐迁出：迁出 W < min_w 的段；迁出块会含编号规则段时 fail-closed
  - 集成               仓内两面正本按体积腾窗后：两面同下界 + 各留 ≥ 20 段（AGENTS 铁律 22）

运行：py -3 -m pytest tests/unit/test_archive_segments_migration_plan.py -v
"""
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import archive_segments as A  # noqa: E402
import batch_cascade as bc  # noqa: E402

MAX_DOC_BYTES = 262144


def _hits(text, re_seg):
    return [(A._wnum(m), m.start()) for m in re_seg.finditer(text)]


def test_plan_by_size_migrates_minimal_segments():
    """迁出 k 段后体积达标，且迁出 k-1 段仍超窗 ⇒ k 即最小达标段数。"""
    re_seg = A.RE_FI_SEG
    body = "x" * 900
    text = "".join("## W%d 标题\n\n%s\n\n" % (w, body) for w in range(1300, 1247, -1))
    cap = len(text.encode("utf-8")) - 1000
    cut, moved = A.plan_by_size(text, re_seg, cap, chunk=50)
    assert moved, "超窗必须有迁出"
    hits = _hits(text, re_seg)
    n = len(hits)
    k = len(moved)
    assert len(text[:hits[n - k][1]].encode("utf-8")) <= cap
    assert len(text[:hits[n - k + 1][1]].encode("utf-8")) > cap


def test_plan_by_size_respects_rule_segment_guard():
    """编号规则段不得被迁出：真禁令（治理声明行形态·以「>」开头的引用行）⇒ fail-closed。"""
    re_seg = A.RE_FI_SEG
    parts = ["## W%d 标题\n\n| a | W%d | 说明 |\n\n" % (w, w) for w in range(1300, 1290, -1)]
    parts.append("## W1289 标题\n\n> **编号规则**：每个版本段标注唯一 W 号（W001-W1289）。\n\n")
    text = "".join(parts)
    hits = _hits(text, re_seg)
    assert A._rule_seg_index(hits, text) == len(hits) - 1
    with pytest.raises(AssertionError):
        A.plan_align_below(text, re_seg, 1290)


def test_registry_row_marker_is_not_a_guard():
    """W1309：表格**登记行**里的「编号规则段推进（W001-W####）」不是锚点 ⇒ 不设迁出禁令。

    病根：原判据把 file-index 最老段误判为「不可迁出段」⇒ max_k=0 ⇒ 体积窗永远无法腾窗。
    """
    re_seg = A.RE_FI_SEG
    parts = ["## W%d 标题\n\n| a | W%d | 说明 |\n\n" % (w, w) for w in range(1300, 1291, -1)]
    parts.append("## W1290 标题\n\n| CHANGELOG.md | W1290 | 本批段 + 编号规则段推进（W001-W1290） |\n\n")
    text = "".join(parts)
    hits = _hits(text, re_seg)
    assert A._rule_seg_index(hits, text) is None


def test_rule_string_in_tail_block_is_not_a_guard():
    """CHANGELOG 形态：规则串落在末尾文件级块（Unreleased）内 ⇒ 不构成迁出禁令。"""
    re_seg = A.TARGETS["changelog"]["re_seg"]
    text = ("### v1.0（2026-01-01）：W1300\n\n内容\n\n"
            "# 更新日志\n\n## [Unreleased]\n\n"
            "> **W### 编号规则**：每个版本段标注唯一 W### ID（W001-W1300）。\n")
    hits = _hits(text, re_seg)
    assert hits and A._rule_seg_index(hits, text) is None


def test_plan_align_below_moves_strictly_below_min_w():
    re_seg = A.RE_FI_SEG
    text = "".join("## W%d 标题\n\nx\n\n" % w for w in range(1300, 1293, -1))
    cut, moved = A.plan_align_below(text, re_seg, 1296)
    assert moved == [1295, 1294]
    cut, moved = A.plan_align_below(text, re_seg, 1294)
    assert moved == [] and cut is None


def test_repo_faces_align_and_keep_floor():
    """仓内两面正本按体积腾窗后：两面同下界 + 各留 ≥ 20 段（AGENTS 铁律 22）。"""
    faces = ("changelog",)  # W1521：腾窗目标收敛 CHANGELOG 单面
    ws_all, plans = {}, {}
    for t in faces:
        s, _nl = bc.load(A.TARGETS[t]["src"])
        ws_all[t] = [A._wnum(m) for m in A.TARGETS[t]["re_seg"].finditer(s)]
        plans[t] = A.plan_by_size(s, A.TARGETS[t]["re_seg"], MAX_DOC_BYTES, 50)
    after = {}
    for t in faces:
        mv = plans[t][1]
        after[t] = A._min_after(ws_all[t], mv) if mv else min(ws_all[t])
    target = max(after.values())
    finals = {}
    for t in faces:
        s, _nl = bc.load(A.TARGETS[t]["src"])
        cut, mv = A.plan_align_below(s, A.TARGETS[t]["re_seg"], target)
        finals[t] = A._min_after(ws_all[t], mv)
        kept = s[:cut] if cut is not None else s
        assert len(A.TARGETS[t]["re_seg"].findall(kept)) >= 20
        assert len(kept.encode("utf-8")) <= MAX_DOC_BYTES
    assert len(set(finals.values())) == 1


# ---- W1406：归档工具默认档与第 74 槽段数窗同源（双窗「先到者为准」）----
# 病根：门禁是双阈值（段数 ≤ SEG_WINDOW 且 字节 ≤ MAX_DOC_BYTES），而归档工具默认只认字节
# ⇒ 段数先触线时工具报「无段可迁」、门禁判红 ⇒ 只能手工 --keep 绕过（W1405 实证）。
# 下列用例钉住「未手工传 --keep 时，工具判定与门禁判定一致」。


def _fi_text(n, body="x" * 200):
    """合成 file-index 正本：n 段降序（W 号 1400+n … 1401）。"""
    return "".join("## W%d 标题\n\n%s\n\n" % (w, body) for w in range(1400 + n, 1400, -1))


def test_dual_window_migrates_on_segment_window_only():
    """段数超窗 1 段 / 字节远未超线 ⇒ 仍须迁 1 段（原体积档在此报「无段可迁」）。"""
    text = _fi_text(A.gc.SEG_WINDOW + 1)
    assert len(text.encode("utf-8")) < MAX_DOC_BYTES
    cut, moved = A.plan_to_windows(text, A.RE_FI_SEG, A.gc.SEG_WINDOW, MAX_DOC_BYTES)
    assert cut is not None and len(moved) == 1


def test_dual_window_quiet_within_both_windows():
    """两窗皆未触线 ⇒ 无段可迁（不得因双窗改造而过度归档）。"""
    text = _fi_text(A.gc.SEG_WINDOW - 1)
    assert A.plan_to_windows(text, A.RE_FI_SEG, A.gc.SEG_WINDOW, MAX_DOC_BYTES) == (None, [])


def test_dual_window_byte_window_still_binds():
    """段数未超窗但单段巨胖 ⇒ 字节窗仍生效，且迁出量与 plan_by_size 完全一致。"""
    text = _fi_text(63, body="x" * 5000)
    budget = len(text.encode("utf-8")) - 12000
    cut, moved = A.plan_to_windows(text, A.RE_FI_SEG, A.gc.SEG_WINDOW, budget)
    cut_vol, moved_vol = A.plan_by_size(text, A.RE_FI_SEG, budget, 50)
    assert moved and (cut, moved) == (cut_vol, moved_vol)


def test_plan_for_face_default_is_dual_window():
    """_plan_for_face(keep=None, max_bytes=MAX) = 工具默认档 ⇒ 段数超窗即迁。"""
    text = _fi_text(A.gc.SEG_WINDOW + 1)
    cut, moved = A._plan_for_face(text, A.RE_FI_SEG, None, MAX_DOC_BYTES, 50, None, None)
    assert cut is not None and len(moved) == 1


def test_gate_and_tool_share_segment_window():
    """口径同源：第 74 槽段数窗 == 归档工具引用值 == gate_common 单一常量。"""
    import check_doc_size_budget as D

    assert D.SEG_WINDOW == A.gc.SEG_WINDOW
    assert D.SEG_WINDOW_BYTES_FLOOR == A.gc.SEG_WINDOW_BYTES_FLOOR


def test_dual_window_result_passes_gate_segment_count():
    """工具迁出后，用门禁自己的计数器复核 ⇒ 段数必 ≤ 窗（闭环判据，非自说自话）。"""
    import check_doc_size_budget as D

    text = _fi_text(A.gc.SEG_WINDOW + 1)
    cut, _moved = A.plan_to_windows(text, A.RE_FI_SEG, A.gc.SEG_WINDOW, MAX_DOC_BYTES)
    assert D.count_segments(text[:cut], "file-index") <= D.SEG_WINDOW
