"""test_contract_schema.py — 契约 schema 判据单测（W1548）

要点：枚举值域须与 `dataset/CODING.md` **逐字一致**（不重造平行词表）·
量纲区间正确 · 回目哨兵（0）被拒 · 状态两态不发明 present。
"""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "modernization" / "tools"))

import contract_schema as S  # noqa: E402


def test_relation_types_match_coding_doc():
    """E-01~E-07 七个值须逐字出现在 CODING.md 正本。"""
    doc = (ROOT / "dataset" / "CODING.md").read_text(encoding="utf-8")
    assert len(S.RELATION_TYPES) == 7
    for t in S.RELATION_TYPES:
        assert t in doc, "关系类型 %s 不在 CODING.md" % t
        label = S.RELATION_TYPE_LABELS[t]
        assert label in doc, "关系类型 %s 的标签「%s」不在 CODING.md" % (t, label)


def test_weight_bands_match_coding_doc():
    """W-1~W-4 四档及其分值须与 CODING.md 正本一致。"""
    doc = (ROOT / "dataset" / "CODING.md").read_text(encoding="utf-8")
    assert S.WEIGHT_BANDS == {"W-1": 1.0, "W-2": 0.8, "W-3": 0.6, "W-4": 0.4}
    for band, value in S.WEIGHT_BANDS.items():
        assert band in doc, "权重档 %s 不在 CODING.md" % band
        assert ("%s" % value) in doc or ("%.1f" % value) in doc


def test_chapter_zero_is_rejected():
    """回目 0 哨兵必须被拒；1 与 100 合法。"""
    assert not S.chapter_ok(0)
    assert S.chapter_ok(1)
    assert S.chapter_ok(100)
    assert not S.chapter_ok(101)
    assert not S.chapter_ok(-1)
    assert S.chapter_ok(None)


def test_chapter_string_form_normalizes():
    """字符串回目形态「第 1 回」须能解析为整数。"""
    assert S.chapter_number("第 1 回") == 1
    assert S.chapter_number("第32-35回") == 32
    assert S.chapter_ok("第 12 回")


def test_weight_scale_ranges():
    """量纲区间：0-1 / 0-10 / 0-100。"""
    assert S.in_weight_scale(0.5, "0-1")
    assert not S.in_weight_scale(1.5, "0-1")
    assert S.in_weight_scale(9, "0-10")
    assert not S.in_weight_scale(11, "0-10")
    assert S.in_weight_scale(99, "0-100")
    assert not S.in_weight_scale(1.5, "unknown-scale")


def test_relation_band_lookup():
    """档位对拍：仅 W-1~W-4 四个值能命中。"""
    assert S.relation_band(1.0) == "W-1"
    assert S.relation_band(0.8) == "W-2"
    assert S.relation_band(0.6) == "W-3"
    assert S.relation_band(0.4) == "W-4"
    assert S.relation_band(0.5) is None


def test_status_has_only_two_values():
    """状态两态（none/unknown）——不发明 present 平行语义。"""
    assert S.STATUS_VALUES == ("none", "unknown")
    assert S.missing_status({}, "evidence") == "unknown"
    assert S.missing_status({"evidence": None}, "evidence") == "unknown"
    assert S.missing_status({"evidence": "文本事实"}, "evidence") is None


def test_relation_type_normalize_kinds():
    """关系 type 三形态：coded（rule）/ label（编号）/ freeform（自由词）。"""
    assert S.relation_type_normalize({"type": "师徒", "rule": "E-01"}) == ("coded", "E-01", "rule")
    assert S.relation_type_normalize({"type": "E-04"}) == ("label", "E-04", "type")
    assert S.relation_type_normalize({"type": "执取"}) == ("freeform", "执取", "type")
    assert S.relation_type_normalize({"relation": "de-localization"}) == ("freeform", "de-localization", "relation")
    assert S.relation_type_normalize({}) == (None, None, None)


def test_weight_kind_distinguishes_band_and_continuous():
    """档位权重（带 rule/weight_basis）与连续权重须区分。"""
    assert S.weight_kind({"rule": "E-01", "weight": 1.0}) == "band"
    assert S.weight_kind({"weight": 9}) == "continuous"
    assert S.weight_kind({"value": 3}) is None
