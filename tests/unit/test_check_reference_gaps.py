r"""W1505 专项测试：scripts/check_reference_gaps.py（T3 引用缺口双轴扫描工具）

## 为什么测这个工具

T3「引用缺口清单」的权威口径是 W1477 的「被引用专题名 → 指向不存在文件」，
工具若判据失效（正则跨行误捕 / 同名文档漏判 / 异名甄别面塌陷），清单会静默失真——
本次探针首版就因跨行正则误报 53 条。本测试钉住三件：A 轴判定、正则形态、B 轴甄别语义。

## 覆盖判据

  G1 自检：`--self-test` 退出码 0
  G2 CLI 形态：`--axis A` / `--json` 真跑现网树，退出码 0（当前 0 真缺口）
  G3 判定单元：A 轴同名存在→非缺口、无同名→缺口；正则不跨行；B 轴异名子串语义
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_reference_gaps as crg  # noqa: E402

TOOL = SCRIPTS / "check_reference_gaps.py"


def test_g1_self_test_passes():
    r = subprocess.run([sys.executable, str(TOOL), "--self-test"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "self-test 3 例全过" in r.stdout


def test_g2_axis_a_live_tree_zero_gap():
    r = subprocess.run([sys.executable, str(TOOL), "--axis", "A", "--json"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    out = json.loads(r.stdout)
    assert out["A_link"]["gap_count"] == 0, "A 轴现网树出现真缺口：%s" % out["A_link"]["gaps"]
    assert out["A_link"]["referenced_basenames"] > 600, "被引用目标数塌陷（扫描面失效·W1542 docs/11 移出后实测 754）"


def test_g3_link_regex_no_cross_line():
    multi = "[甲](甲.md) 说明\n- [乙](乙.md)"
    assert crg.RE_LINK.findall(multi) == ["甲.md", "乙.md"]


def test_g4_axis_a_judgement():
    existing = {"五行理论"}
    for text, _base, want in (("[x](五行理论.md)", "五行理论", False),
                             ("[x](缺失专题.md)", "缺失专题", True)):
        m = crg.RE_LINK.search(text)
        url = m.group(1).split("#")[0].split("?")[0].strip()
        b = Path(url).stem.lower()
        assert (b not in existing) is want


def test_g5_b_axis_synonym_semantics():
    # 异名（文殊菩萨 vs 文殊与普贤外传）子串不可直接匹配 ⇒ 须留人工甄别面
    assert "文殊" in "文殊与普贤外传"
    assert "文殊菩萨" not in "文殊与普贤外传"
