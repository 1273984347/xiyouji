"""W1489 单元测试·selfheal_loop.py（Lv.5-1 非生产窄场景自修正候选回路）。

覆盖：
- 窄场景扫描：仅 .md/.html 相对链接；跳过代码块/行内代码/外链/锚点
- 允许根与禁止面策略（docs/S4 06-文献允许；docs/03 正文禁止）
- 唯一同名诊断 vs 0/多候选 unresolved（不猜）
- run：生成候选 patch + verify PASS，且源文件逐字节不变
- 审批缝隙：未审批/未 verify 不得 apply；approve 记录后 apply 才修改源文件
- patch 被篡改后 approve/apply 拒绝（sha256 锚定）
"""
# ruff: noqa: E402 — sys.path 注入后才能导入仓内脚本；第 42 槽 E3 判据要求裸 import 行
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import selfheal_loop
import selfheal_loop as sh


def _mkrepo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / "docs" / "agent" / "relay-runs").mkdir(parents=True)
    (repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF").mkdir(parents=True)
    (repo / "docs" / "S4-学术投稿" / "04-文献研究").mkdir(parents=True)
    (repo / "docs" / "03-主题与情节专题").mkdir(parents=True)
    (repo / "docs" / "11-方案报告").mkdir(parents=True)
    # 目标文件存在
    (repo / "docs" / "S4-学术投稿" / "06-文献" / "00-文献清单.md").write_text("# 清单\n", encoding="utf-8")
    (repo / "docs" / "S4-学术投稿" / "04-文献研究" / "综述地图.md").write_text("# 地图\n", encoding="utf-8")
    # 源文件：2 条真断链 + 1 条代码块伪链接 + 1 条外链
    body = (
        "# INDEX\n\n"
        "- [清单](00-文献清单.md)\n"
        "- [地图](../04-文献研究/综述地图.md)\n"
        "- [外链](https://example.com/x.md) [锚](#top)\n"
        "```\n[伪](不存在.md)\n```\n"
        "- 行内 `[伪](无.md)` 例子\n"
    )
    (repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md").write_text(body, encoding="utf-8")
    return repo


def _run_dir(repo: Path) -> Path:
    return repo / "docs" / "agent" / "relay-runs" / "W1489-test"


def test_allowed_roots_frozen():
    """W1493 扩面冻结守卫：允许根固定 5 条；变更须 Governor 审批并同步改本断言。"""
    assert sh.ALLOWED_ROOTS == (
        "docs/11-方案报告",
        "docs/agent",
        "docs/10-方法论沉淀",
        "docs/S4-学术投稿/06-文献",
        "docs/S4-学术投稿/02-大纲与规划",
    )
    assert not sh.scope_allowed("D:/x", "docs/S4-学术投稿/05-投稿")


def test_scan_only_real_relative_links(repo_and_out):
    repo = repo_and_out
    broken = sh.scan_broken(str(repo), "docs/S4-学术投稿/06-文献")
    assert [(b["line"], b["target"]) for b in broken] == [
        (3, "00-文献清单.md"), (4, "../04-文献研究/综述地图.md")]


def test_scope_allowed_and_forbidden():
    assert sh.scope_allowed("D:/x", "docs/S4-学术投稿/06-文献")
    assert sh.scope_allowed("D:/x", "docs/S4-学术投稿/06-文献/PDF")
    assert sh.scope_allowed("D:/x", "docs/S4-学术投稿/02-大纲与规划")
    assert not sh.scope_allowed("D:/x", "docs/S4-学术投稿/05-投稿")
    assert not sh.scope_allowed("D:/x", "docs/03-主题与情节专题")
    assert not sh.scope_allowed("D:/x", "../outside")
    assert sh.path_forbidden("docs/03-主题与情节专题/x.md")
    assert sh.path_forbidden("site/index.html")
    assert sh.path_forbidden("dataset/81-hardships.json")
    assert not sh.path_forbidden("docs/S4-学术投稿/06-文献/PDF/INDEX.md")


def test_diagnose_unique_vs_ambiguous(repo_and_out):
    repo = repo_and_out
    broken = sh.scan_broken(str(repo), "docs/S4-学术投稿/06-文献")
    diags, unresolved = sh.diagnose(str(repo), broken)
    assert len(diags) == 2 and not unresolved
    assert diags[0]["new_target"] == "../00-文献清单.md"
    assert diags[1]["new_target"] == "../../04-文献研究/综述地图.md"
    # 重名 → unresolved 不猜
    (repo / "docs" / "11-方案报告" / "00-文献清单.md").write_text("# dup\n", encoding="utf-8")
    _, unresolved2 = sh.diagnose(str(repo), broken)
    assert len(unresolved2) == 1 and unresolved2[0]["target"] == "00-文献清单.md"


@pytest.fixture
def repo_and_out(tmp_path):
    return _mkrepo(tmp_path)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_run_generates_verified_candidate_without_touching_source(repo_and_out, capsys):
    repo = repo_and_out
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    before = _sha(src)
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(_run_dir(repo)),
                  "--root", str(repo)])
    assert rc == 0
    assert _sha(src) == before, "候选阶段不得改源文件"
    out = capsys.readouterr().out
    assert "OBSERVE broken=2 resolved=2" in out and "VERIFY PASS" in out
    report = json.loads((_run_dir(repo) / "report.json").read_text(encoding="utf-8"))
    verify = json.loads((_run_dir(repo) / "verify.json").read_text(encoding="utf-8"))
    assert report["status"] == "candidate_pending_approval"
    assert report["patch_sha256"] == verify["patch_sha256"]
    assert (verify["verdict"], verify["broken_before"], verify["broken_after"]) == ("PASS", 2, 0)
    assert verify["git_apply_check"] is True
    patch = (_run_dir(repo) / "candidate.patch").read_text(encoding="utf-8")
    assert "-- [清单](00-文献清单.md)" in patch
    assert "+- [清单](../00-文献清单.md)" in patch
    assert "+++ b/docs/S4-学术投稿/06-文献/PDF/INDEX.md" in patch


def test_run_rejects_scope_outside_allowed_roots(repo_and_out, capsys):
    repo = repo_and_out
    rc = sh.main(["run", "--scope", "docs/03-主题与情节专题", "--run", str(_run_dir(repo)),
                  "--root", str(repo)])
    assert rc == 1
    assert "允许根" in capsys.readouterr().out


def test_verify_fails_when_unresolved_present(repo_and_out, capsys):
    repo = repo_and_out
    (repo / "docs" / "11-方案报告" / "00-文献清单.md").write_text("# dup\n", encoding="utf-8")
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(_run_dir(repo)),
                  "--root", str(repo)])
    assert rc == 1
    out = capsys.readouterr().out
    assert "unresolved=1" in out and "VERIFY FAIL" in out
    verify = json.loads((_run_dir(repo) / "verify.json").read_text(encoding="utf-8"))
    assert verify["verdict"] == "FAIL"


def test_apply_requires_approval(repo_and_out, capsys):
    repo = repo_and_out
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    before = _sha(src)
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(_run_dir(repo)),
                    "--root", str(repo)]) == 0
    capsys.readouterr()
    # 未审批 → apply 拒绝，源文件不变
    assert sh.main(["apply", "--run", str(_run_dir(repo)), "--root", str(repo)]) == 1
    assert _sha(src) == before and "审批" in capsys.readouterr().out
    # 空 note approve 拒绝
    assert sh.main(["approve", "--run", str(_run_dir(repo)), "--note", " "]) == 1
    # Governor 审批后 apply 才修改源文件
    assert sh.main(["approve", "--run", str(_run_dir(repo)), "--note", "批准修复文献索引断链"]) == 0
    assert _sha(src) == before, "approve 本身不改源文件"
    assert sh.main(["apply", "--run", str(_run_dir(repo)), "--root", str(repo)]) == 0
    assert _sha(src) != before
    txt = src.read_text(encoding="utf-8")
    assert "[清单](../00-文献清单.md)" in txt and "[地图](../../04-文献研究/综述地图.md)" in txt
    assert (sh.scan_broken(str(repo), "docs/S4-学术投稿/06-文献")) == []
    assert (_run_dir(repo) / "applied.json").exists()


def test_tampered_patch_rejected_after_approval(repo_and_out, capsys):
    repo = repo_and_out
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(_run_dir(repo)),
                    "--root", str(repo)]) == 0
    assert sh.main(["approve", "--run", str(_run_dir(repo)), "--note", "ok"]) == 0
    p = _run_dir(repo) / "candidate.patch"
    p.write_text(p.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    capsys.readouterr()
    assert sh.main(["apply", "--run", str(_run_dir(repo)), "--root", str(repo)]) == 1
    assert "不一致" in capsys.readouterr().out


def test_policy_check_flags_forbidden_target(repo_and_out):
    repo = repo_and_out
    diags = [{"file": "docs/11-方案报告/r.md", "line": 1, "old_target": "x.md",
              "new_target": "x.md", "resolved_candidate": "docs/03-主题与情节专题/x.md"}]
    errs = sh._policy_check(str(repo), "docs/11-方案报告", diags)
    assert errs and "禁止面" in errs[0]


def test_self_test_green(capsys):
    assert sh.self_test() == 0
    assert "0 FAIL" in capsys.readouterr().out
