"""W1453 级联面判据（#11 / #13 / #15）——存量守卫 + 防回退断言。

三条都不是「新机制」，而是把**已经修过的坑**变成机器断言，防回退：

- **#11**（`bump_version.py` 三坑）：① file-index 空壳段（表头有、数据行无）；
  ② 版本行替换吞掉「）— A1-A6 …」等结构尾缀（W417 实证）。
- **#13**（行尾）：全仓 tracked 文本必须 LF（`.gitattributes` 的 `* text=auto eol=lf` 生效性）。
- **#15**（CSS 注释剥离）：剥离块注释后，`<!-- INLINED CSS … -->` 标记仍可被
  容量判据识别（W1019 实证：为压体积剥注释曾把门禁的识别特征串一起删掉）。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import bump_version as bv  # noqa: E402

# ---------------- #11：file-index 空壳段 + 版本行结构尾缀 ----------------

def test_file_index_has_no_shell_section():
    """#11①：file-index.md 任何「## W###」段都不得只有表头与分隔行、没有数据行。"""
    text = (ROOT / "scripts" / "output" / "file-index.md").read_text(encoding="utf-8")
    shells = []
    for m in re.finditer(r"(\| 文件 \| W \| 说明 \|\n\|[-| ]+\|\n)(?!\|)", text):
        head = text.rfind("\n## ", 0, m.start())
        shells.append(text[head:head + 50].replace("\n", " "))
    assert not shells, "file-index 出现空壳段（表头后无数据行）：%s" % shells[:3]


def test_bump_version_line_keeps_structural_tail():
    """#11②：版本行替换不得吞掉「）— A1-A6 共 N 篇」这类结构尾缀（W417 实证）。"""
    text = (
        "> **当前版本**：v2.3.73 W1445 旧描述（说明）— A1-A6 共 611 篇（209 篇）· 另附\n"
    )
    out = bv.bump_version_line(text, "2.3.73", "2.3.74", "W1453", "新描述", desc="W1453 新描述")
    assert "— A1-A6 共 611 篇" in out, "结构尾缀被替换吞掉"
    assert "v2.3.74" in out
    assert "W1453" in out


def test_bump_version_line_only_touches_version_line():
    """#11 附带：正文里出现同样的版本号不得被误改（范围限定在行首形态）。"""
    text = (
        "正文提及 v2.3.73 但不在行首形态。\n"
        "> **当前版本**：v2.3.73 W1445 旧描述（说明）\n"
    )
    out = bv.bump_version_line(text, "2.3.73", "2.3.74", "W1453", "新描述", desc="W1453 新描述")
    assert "正文提及 v2.3.73" in out, "正文中的版本号被误改（范围替换污染）"
    assert "v2.3.74 W1453" in out


# ---------------- #13：全仓 tracked 文本 LF ----------------

_TEXT_SUFFIX = (".md", ".py", ".json", ".html", ".css", ".js", ".cff", ".txt",
                ".yml", ".yaml", ".ini", ".xml", ".ts", ".sh")


def test_index_side_text_is_lf():
    """#13：仓库定形 = **索引侧（blob）** 行尾必须 LF。

    `git ls-files --eol` 的 `i/` 是索引侧、`w/` 是工作树侧。本仓实测：`i/crlf` = 0，
    但 `w/crlf` 有 101 + `w/mixed` 9 —— 那是 Windows checkout 缓存（历史 checkout 后
    `eol=lf` 属性未回写），**不影响仓库内容**。判据取 `i/` 侧 ⇒ CI 与本地同口径，
    且不受 checkout 历史干扰；取 `w/` 侧会把平台缓存问题当成仓库缺陷。
    """
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--eol"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, "git ls-files --eol 失败"
    bad = [ln for ln in r.stdout.splitlines() if "i/crlf" in ln or "i/mixed" in ln]
    assert not bad, "索引侧存在 CRLF/mixed（.gitattributes 的 eol=lf 未生效）：%s" % bad[:5]


# ---------------- #15：注释剥离后 INLINED 标记仍可识别 ----------------

def test_inlined_marker_survives_comment_strip():
    """#15：剥离 CSS 块注释后，`<!-- INLINED CSS … -->` 标记必须仍在且可被正则识别。

    真实链路：`inline_css.py` 压体积时会剥块注释；容量判据靠标记识别共享块。
    若剥注释连带删标记 ⇒ 判据失明（W1019 实证：228 页误判）。
    """
    import check_capacity_budget as ccb
    sample = (
        '<!-- INLINED CSS tokens.css — 勿手改 -->\n'
        '<style>\n/* 这是块注释 */\n:root{--c-bg:#fff}\n</style>\n'
    )
    stripped = re.sub(r"/\*.*?\*/", "", sample, flags=re.S)
    assert "INLINED CSS" in stripped, "注释剥离把标记一起删了"
    assert ccb.INLINED_MARKER_RE.search(stripped), "剥离后容量判据的标记正则不再匹配"


# ---------------- #12 / #14 / #16 ----------------

def test_assert_artifacts_staged_detects_missing(monkeypatch):
    """#12：链内产物有未进索引者 ⇒ 断言必须红（落盘 ∩ 已 add 集合相等）。"""
    import batch_closeout as bc
    monkeypatch.setattr(bc, "run", lambda args, cwd=None: (0, "a.py\0"))
    assert bc.assert_artifacts_staged(["a.py"]) is True
    assert bc.assert_artifacts_staged(["a.py", "b.py"]) is False


def test_assert_artifacts_staged_empty_is_ok():
    import batch_closeout as bc
    assert bc.assert_artifacts_staged([]) is True


def test_prereg_drops_nonexistent_paths(tmp_path, monkeypatch):
    """#14：预注册表也是登记面 ⇒ 须用磁盘实况校正（不存在的路径不得进 chain_artifacts）。"""
    import json as _json

    import batch_closeout as bc
    (tmp_path / "exists.py").write_text("x", encoding="utf-8")
    tbl = tmp_path / "closeout_step_artifacts.json"
    tbl.write_text(_json.dumps({"stable_union": ["exists.py", "ghost.py"]}), encoding="utf-8")
    monkeypatch.setattr(bc, "ROOT", str(tmp_path))
    got = bc._load_prereg_artifacts(str(tbl))
    assert "exists.py" in got
    assert "ghost.py" not in got


def test_reservation_issues_missing_self():
    """#16：本批号不在有效预约集 ⇒ 报（开批先预约）。"""
    import preflight_check as pf
    assert pf.reservation_issues({1453}, 1453) == []
    issues = pf.reservation_issues({1452}, 1453)
    assert issues and "1453" in issues[0]


def test_reservation_issues_empty_table_not_judged():
    """空表（CI / 表过期）⇒ 不可判，不报（不可判 ≠ 违规）。"""
    import preflight_check as pf
    assert pf.reservation_issues(set(), 1453) == []
    assert pf.reservation_issues(set(), None) == []
