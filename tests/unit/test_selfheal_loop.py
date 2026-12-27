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
    assert "OBSERVE track=A broken=2 resolved=2" in out and "VERIFY PASS" in out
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


# ---------------------------------------------------------------------------
# W1494 Lv.5-2 最小包：治理黑名单 / manifest 多候选 / 回滚 / 停线指标
# ---------------------------------------------------------------------------

def test_governance_blacklist_forbidden_and_scan_skips(repo_and_out):
    repo = repo_and_out
    for rel in ("docs/agent/AGENTS.md", "docs/agent/archive-criteria/gates.md",
                "docs/agent/MAINTAINING.md", "docs/agent/agent-relay-protocol.md",
                "docs/agent/INDEX.md", "docs/agent/README.md", "docs/agent/pitfalls.md",
                "docs/agent/archive-criteria/pitfalls-topics/css.md", "docs/agent/relay-runs/x/report.json"):
        assert sh.path_forbidden(rel), rel
        assert sh.is_governance_path(rel), rel
    assert not sh.path_forbidden("docs/agent/notes.md")
    # 治理文件中的断链即便在允许根内也不进入扫描候选
    (repo / "docs" / "agent" / "MAINTAINING.md").write_text("- [坏](不存在.md)\n", encoding="utf-8")
    (repo / "docs" / "agent" / "notes.md").write_text("- [好](r.md)\n", encoding="utf-8")
    (repo / "docs" / "11-方案报告" / "r.md").write_text("# r\n", encoding="utf-8")
    found = sh.scan_broken(str(repo), "docs/agent")
    assert [b["file"] for b in found] == ["docs/agent/notes.md"]


def test_policy_check_rejects_governance_diag(repo_and_out):
    repo = repo_and_out
    diags = [{"file": "docs/agent/MAINTAINING.md", "line": 1, "old_target": "x.md",
              "new_target": "x.md", "resolved_candidate": "docs/11-方案报告/r.md"}]
    errs = sh._policy_check(str(repo), "docs/agent", diags)
    assert errs and "治理本体" in errs[0]


def test_manifest_multi_scope_apply_and_tamper(repo_and_out, capsys):
    repo = repo_and_out
    meth = repo / "docs" / "10-方法论沉淀"
    meth.mkdir(parents=True)
    (repo / "docs" / "11-方案报告" / "目标二.md").write_text("# 二\n", encoding="utf-8")
    (meth / "note.md").write_text("- [二](目标二.md)\n", encoding="utf-8")
    rd = _run_dir(repo)
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--scope", "docs/10-方法论沉淀",
                  "--run", str(rd), "--root", str(repo)])
    assert rc == 0
    capsys.readouterr()
    manifest = json.loads((rd / "manifest.json").read_text(encoding="utf-8"))
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    assert manifest["scopes"] == ["docs/S4-学术投稿/06-文献", "docs/10-方法论沉淀"]
    assert [f["file"] for f in manifest["files"]] == [
        "docs/10-方法论沉淀/note.md", "docs/S4-学术投稿/06-文献/PDF/INDEX.md"]
    assert all(f["sha256_before"] and f["sha256_after"] for f in manifest["files"])
    assert report["manifest_sha256"] == _sha(rd / "manifest.json")
    assert sh.main(["approve", "--run", str(rd), "--note", "批准多文件"]) == 0
    # manifest 被篡改 → apply 拒绝且不改源文件
    before_note = _sha(meth / "note.md")
    original = (rd / "manifest.json").read_bytes()
    (rd / "manifest.json").write_bytes(original + b" ")
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 1
    assert _sha(meth / "note.md") == before_note
    (rd / "manifest.json").write_bytes(original)
    # 恢复后 apply 成功，两文件均修复
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 0
    assert sh.scan_broken(str(repo), "docs/S4-学术投稿/06-文献") == []
    assert sh.scan_broken(str(repo), "docs/10-方法论沉淀") == []
    applied = json.loads((rd / "applied.json").read_text(encoding="utf-8"))
    assert len(applied["files"]) == 2
    assert applied["manifest_sha256"] == report["manifest_sha256"]


def test_apply_rejects_drifted_source(repo_and_out, capsys):
    repo = repo_and_out
    rd = _run_dir(repo)
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(rd),
                    "--root", str(repo)]) == 0
    assert sh.main(["approve", "--run", str(rd), "--note", "ok"]) == 0
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    src.write_text(src.read_text(encoding="utf-8") + "\n手工改动\n", encoding="utf-8")
    before = _sha(src)
    capsys.readouterr()
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 1
    assert "漂移" in capsys.readouterr().out and _sha(src) == before


def test_revert_restores_bytes_and_logs(repo_and_out, capsys):
    repo = repo_and_out
    rd = _run_dir(repo)
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    original = src.read_bytes()
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(rd),
                    "--root", str(repo)]) == 0
    assert sh.main(["approve", "--run", str(rd), "--note", "ok"]) == 0
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 0
    assert src.read_bytes() != original
    capsys.readouterr()
    assert sh.main(["revert", "--run", str(rd), "--note", "门禁红回滚", "--root", str(repo)]) == 0
    assert src.read_bytes() == original
    reverted = json.loads((rd / "reverted.json").read_text(encoding="utf-8"))
    assert reverted["reason"] == "门禁红回滚"
    assert "回滚" in capsys.readouterr().out
    # 二次回滚拒绝（已回滚）
    assert sh.main(["revert", "--run", str(rd), "--note", "再滚", "--root", str(repo)]) == 1


def test_revert_rejects_drifted_file(repo_and_out, capsys):
    repo = repo_and_out
    rd = _run_dir(repo)
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(rd),
                    "--root", str(repo)]) == 0
    assert sh.main(["approve", "--run", str(rd), "--note", "ok"]) == 0
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 0
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    src.write_text(src.read_text(encoding="utf-8") + "\n又改了\n", encoding="utf-8")
    capsys.readouterr()
    assert sh.main(["revert", "--run", str(rd), "--note", "回滚", "--root", str(repo)]) == 1
    assert "漂移" in capsys.readouterr().out


def test_stopline_triggers_after_two_reverts_in_window(repo_and_out, capsys):
    repo = repo_and_out
    relay = repo / "docs" / "agent" / "relay-runs"
    for i in range(2):
        rd = relay / ("old-%d" % i)
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "report.json").write_text(json.dumps({
            "scenario": sh.SCENARIO, "observed_at": "2026-12-17T0%d:00:00+08:00" % (i + 1),
        }), encoding="utf-8")
        (rd / "reverted.json").write_text(json.dumps({"reason": "误报"}), encoding="utf-8")
    assert sh.stopline_active(str(repo)) is True
    assert sh.main(["stats", "--root", str(repo)]) == 0
    out = capsys.readouterr().out
    assert "reverted=2" in out and "stopline=active" in out
    # 停线激活时 run 拒绝新候选
    assert sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(_run_dir(repo)),
                    "--root", str(repo)]) == 1
    assert "停线激活" in capsys.readouterr().out


def test_stopline_clear_with_single_revert(repo_and_out, capsys):
    repo = repo_and_out
    rd = repo / "docs" / "agent" / "relay-runs" / "old-0"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "report.json").write_text(json.dumps({
        "scenario": sh.SCENARIO, "observed_at": "2026-12-17T01:00:00+08:00",
    }), encoding="utf-8")
    (rd / "reverted.json").write_text(json.dumps({"reason": "误报"}), encoding="utf-8")
    assert sh.stopline_active(str(repo)) is False
    assert sh.main(["stats", "--root", str(repo)]) == 0
    assert "stopline=clear" in capsys.readouterr().out

# ---------------------------------------------------------------------------
# W1495 D2 双轨：git check-ignore 自动定轨 / 混轨拒绝 / B 轨 apply 二次确认
# ---------------------------------------------------------------------------

def _ignore_s4(repo: Path) -> None:
    (repo / ".gitignore").write_text("docs/S4-学术投稿/\n", encoding="utf-8")


def test_track_detection_auto_and_mixed_scope_refused(repo_and_out, capsys):
    repo = repo_and_out
    (repo / "docs" / "10-方法论沉淀").mkdir(parents=True)
    # 无 .gitignore 时 S4 视为 tracked（A）；写入 ignore 后 S4→B，普通文档根仍 A
    assert sh.track_of(str(repo), "docs/S4-学术投稿/06-文献") == "A"
    _ignore_s4(repo)
    assert sh.track_of(str(repo), "docs/S4-学术投稿/06-文献") == "B"
    assert sh.track_of(str(repo), "docs/S4-学术投稿/02-大纲与规划") == "B"
    assert sh.track_of(str(repo), "docs/11-方案报告") == "A"
    assert sh.track_of(str(repo), "docs/10-方法论沉淀") == "A"
    capsys.readouterr()
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--scope", "docs/10-方法论沉淀",
                  "--run", str(_run_dir(repo)), "--root", str(repo)])
    assert rc == 1
    out = capsys.readouterr().out
    assert "混轨禁止" in out and "A/B" in out


def test_b_track_requires_secondary_confirmation_on_apply(repo_and_out, capsys):
    repo = repo_and_out
    _ignore_s4(repo)
    rd = _run_dir(repo)
    src = repo / "docs" / "S4-学术投稿" / "06-文献" / "PDF" / "INDEX.md"
    before = _sha(src)
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(rd), "--root", str(repo)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "OBSERVE track=B" in out
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    manifest = json.loads((rd / "manifest.json").read_text(encoding="utf-8"))
    verify = json.loads((rd / "verify.json").read_text(encoding="utf-8"))
    assert (report["track"], manifest["track"], verify["track"]) == ("B", "B", "B")
    assert sh.main(["approve", "--run", str(rd), "--note", "批准 B 轨"]) == 0
    approve = json.loads((rd / "approve.json").read_text(encoding="utf-8"))
    assert approve["track"] == "B"
    # 缺 --track / --track A 均拒绝且源文件不变
    capsys.readouterr()
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 1
    assert "二次确认" in capsys.readouterr().out and _sha(src) == before
    assert sh.main(["apply", "--run", str(rd), "--track", "A", "--root", str(repo)]) == 1
    assert "不一致" in capsys.readouterr().out and _sha(src) == before
    # --track local 等值 B：二次确认通过，落盘成功
    assert sh.main(["apply", "--run", str(rd), "--track", "local", "--root", str(repo)]) == 0
    assert _sha(src) != before
    assert sh.scan_broken(str(repo), "docs/S4-学术投稿/06-文献") == []


def test_a_track_apply_and_wrong_track_flag_refused(repo_and_out, capsys):
    repo = repo_and_out
    _ignore_s4(repo)
    base = repo / "docs" / "11-方案报告"
    (base / "target").mkdir(parents=True, exist_ok=True)
    (base / "target" / "目标.md").write_text("# 目标\n", encoding="utf-8")
    (base / "a.md").write_text("- [目标](目标.md)\n", encoding="utf-8")
    rd = _run_dir(repo)
    rc = sh.main(["run", "--scope", "docs/11-方案报告", "--run", str(rd), "--root", str(repo)])
    assert rc == 0
    assert "OBSERVE track=A" in capsys.readouterr().out
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    assert report["track"] == "A"
    assert sh.main(["approve", "--run", str(rd), "--note", "批准 A 轨"]) == 0
    # 传 B/local 视为轨不符拒绝
    assert sh.main(["apply", "--run", str(rd), "--track", "B", "--root", str(repo)]) == 1
    assert "不一致" in capsys.readouterr().out
    # A 轨无需二次确认，直接 apply 成功
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 0
    assert "[目标](target/目标.md)" in (base / "a.md").read_text(encoding="utf-8")


def test_track_tampered_in_report_rejected(repo_and_out, capsys):
    repo = repo_and_out
    rd = _run_dir(repo)
    rc = sh.main(["run", "--scope", "docs/S4-学术投稿/06-文献", "--run", str(rd), "--root", str(repo)])
    assert rc == 0
    # 当前 S4 未 ignore（track=A）；把 report/manifest/approve 轨改成 B 模拟伪造
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    assert report["track"] == "A"
    report["track"] = "B"
    (rd / "report.json").write_text(json.dumps(report), encoding="utf-8")
    capsys.readouterr()
    assert sh.main(["verify", "--run", str(rd), "--root", str(repo)]) == 1
    verify = json.loads((rd / "verify.json").read_text(encoding="utf-8"))
    assert any("track" in e for e in verify["policy_errors"])


# ---------------------------------------------------------------------------
# W1497 T12：锚点漂移诊断类（同文件 #fragment · 高置信唯一才修 · 人工留白）
# ---------------------------------------------------------------------------

def _write_anchor_fixture(repo: Path) -> Path:
    p = repo / "docs" / "11-方案报告" / "anchor.md"
    p.write_text(
        "# 根\n"
        "## 附录 A 复算命令\n"
        "- [ok](#附录-a-复算命令)\n"
        "- [bad](#附录-a复算命令)\n"
        "- [manual](#毫无关系zzz)\n"
        "<a id=\"explicit\"></a>\n"
        "- [e](#explicit)\n"
        "```\n- [code](#不存在)\n```\n",
        encoding="utf-8",
    )
    return p


def test_anchor_scan_skips_ok_explicit_code_and_finds_two(repo_and_out):
    repo = repo_and_out
    _write_anchor_fixture(repo)
    broken = sh.scan_anchor_broken(str(repo), "docs/11-方案报告")
    assert [(b["line"], b["target"]) for b in broken] == [
        (4, "#附录-a复算命令"), (5, "#毫无关系zzz")]
    diags, unresolved = sh.diagnose_anchor(str(repo), broken)
    assert len(diags) == 1 and diags[0]["new_target"] == "#附录-a-复算命令"
    assert diags[0]["rule"] == "unique-anchor-slug"
    assert len(unresolved) == 1 and unresolved[0]["target"] == "#毫无关系zzz"


def test_anchor_run_verify_approve_apply(repo_and_out, capsys):
    repo = repo_and_out
    src = _write_anchor_fixture(repo)
    before = src.read_bytes()
    rd = _run_dir(repo)
    rc = sh.main(["run", "--scenario", "anchor-drift", "--scope", "docs/11-方案报告",
                  "--run", str(rd), "--root", str(repo)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "OBSERVE track=A broken=2 resolved=1 unresolved=1" in out
    assert "scenario=anchor-drift-internal-fragment" in out and "VERIFY PASS" in out
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    verify = json.loads((rd / "verify.json").read_text(encoding="utf-8"))
    assert report["scenario"] == sh.ANCHOR_SCENARIO and verify["scenario"] == sh.ANCHOR_SCENARIO
    assert (verify["verdict"], verify["broken_before"], verify["broken_after"], verify["unresolved"]) == ("PASS", 2, 1, 1)
    assert src.read_bytes() == before, "候选阶段不得改源文件"
    assert sh.main(["approve", "--run", str(rd), "--note", "T12 批准高置信锚点"]) == 0
    assert sh.main(["apply", "--run", str(rd), "--root", str(repo)]) == 0
    txt = src.read_text(encoding="utf-8")
    assert "- [bad](#附录-a-复算命令)" in txt, "高置信唯一应被修正到正确 slug"
    assert "- [bad](#附录-a复算命令)" not in txt, "旧错 slug 应消失"
    assert "[ok](#附录-a-复算命令)" in txt and "[e](#explicit)" in txt
    after = sh.scan_anchor_broken(str(repo), "docs/11-方案报告")
    assert [b["target"] for b in after] == ["#毫无关系zzz"], "人工 1 处应保留"
    # verify 前 apply：patch 校验链完整
    applied = json.loads((rd / "applied.json").read_text(encoding="utf-8"))
    assert applied["files"] and applied["files"][0]["file"] == "docs/11-方案报告/anchor.md"


def test_anchor_verify_rejects_undeclared_leftover(repo_and_out, capsys):
    repo = repo_and_out
    _write_anchor_fixture(repo)
    rd = _run_dir(repo)
    assert sh.main(["run", "--scenario", "anchor-drift", "--scope", "docs/11-方案报告",
                    "--run", str(rd), "--root", str(repo)]) == 0
    report_path = rd / "report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["unresolved"] = []  # 抹掉已声明的人工留白
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    capsys.readouterr()
    assert sh.main(["verify", "--run", str(rd), "--root", str(repo)]) == 1
    verify = json.loads((rd / "verify.json").read_text(encoding="utf-8"))
    assert verify["verdict"] == "FAIL" and verify["broken_after"] == 1
