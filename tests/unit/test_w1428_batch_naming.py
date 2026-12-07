"""批次命名 v2 判据测试（W1428·P0）。

锁死 `scripts/check_batch_naming.py` 的四条判据与两类豁免——口径正本是
`docs/00-导读/文档规范.md` §4.4.1。全部为纯函数调用（合成路径字符串），
零写盘、零 git 依赖；唯一例外是 `self_test()` 汇总行回归。

W1428 取证背景：全仓 2,497 个批次号文件名、793 种形态，其中三类结构缺陷
（大小写并存 / 3 位与 4 位混排致字典序 ≠ 号序 / docs 批次号位置四种漂移）
无法靠人工审阅兜住。本测试的每一条都对应一个实测形态，不是假想用例。
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_batch_naming as naming  # noqa: E402


def codes(path):
    return [c for c, _ in naming.check_name(path)]


@pytest.mark.parametrize("path", [
    "docs/11-方案报告/计划方案/w1040-任务分级协议入库.md",
    "tests/unit/test_w1428_batch_naming.py",
    "scripts/w1327_related_links.py",
    "scripts/output/_w1428_spec.json",
    "scripts/output/w1428/cascade.txt",
    "assets/promo/plate-set/w1013-plate-preview.png",
])
def test_compliant_shapes_pass(path):
    assert codes(path) == []


def test_three_digit_width_is_flagged():
    assert codes("scripts/output/_w997_spec.json") == ["N1"]


def test_uppercase_key_is_flagged():
    # 实测形态：执行前计划-W1040-主题.md 同时犯大小写与位置两条
    assert codes("docs/11-方案报告/计划方案/执行前计划-W1040-任务分级.md") == ["N2", "N3"]


def test_docs_batch_key_must_lead():
    assert codes("docs/11-方案报告/w1040-任务分级协议入库.md") == []
    assert codes("docs/11-方案报告/任务分级协议入库-w1040.md") == ["N3"]


def test_separator_required_after_key():
    # 实测形态：W761工具链…（3 位 + 大写 + 键后直接接汉字 + 位置漂移，四条全犯）
    assert codes("docs/11-方案报告/W761工具链可维护性重构报告.md") == ["N1", "N2", "N4", "N3"]


def test_tests_position():
    assert codes("tests/unit/test_w1428_x.py") == []
    assert codes("tests/unit/w1428_test_x.py") == ["N3"]


def test_scripts_root_vs_subdir():
    assert naming.family_of("scripts/w1428_x.py") == "scripts_root"
    assert naming.family_of("scripts/tools/w1428_x.py") == "scripts_sub"
    assert codes("scripts/w1428-x.py") == ["N3"]


def test_artifact_flat_and_dir_forms_both_ok():
    assert codes("scripts/output/_w1428_probe.json") == []
    assert codes("scripts/output/w1428/probe.json") == []


def test_archive_is_permanently_exempt():
    assert codes("archive/docs/CHANGELOG-ARCHIVE-tier2-W400-W559.md") == []


def test_tool_artifact_is_exempt_but_listed():
    # _cascade_files_W####.txt 由 batch_cascade 生成，收敛属 P3
    assert codes("scripts/output/_cascade_files_W1428.txt") == []
    rep = naming.audit(["scripts/output/_cascade_files_W1428.txt"])
    assert rep["tool_exempt"] == 1
    assert rep["bad"] == 0


def test_case_collision_detected():
    groups = naming.case_collisions(["a/W1.md", "a/w1.md", "a/b.md"])
    assert len(groups) == 1
    assert set(groups[0]) == {"a/W1.md", "a/w1.md"}


def test_unrelated_names_untouched():
    assert codes("README.md") == []
    assert codes("docs/00-导读/文档规范.md") == []


def test_self_test_summary_line():
    assert naming.self_test() == 0
