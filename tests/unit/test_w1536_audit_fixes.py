"""W1536 对抗审查发现修复回归测试（P1-1 / P2-1 / P2-2 / P2-4 / P2-5）。"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import batch_cascade as bc  # noqa: E402
import mutation_lab as ml  # noqa: E402


def _run(args, timeout=120):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(args, cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout, env=env)


def test_backfill_changelog_cli_dry_run_and_refresh_current():
    """P1-1：两条 CLI 路径自 W1521 断链后必须可跑（file-index 退役 + 已删面引用清理）。"""
    for args in (["--dry-run"], ["--refresh-current", "--dry-run"]):
        r = _run([sys.executable, str(SCRIPTS / "backfill_changelog.py")] + args)
        assert r.returncode == 0, r.stdout + r.stderr


def test_agents_face_restored_so_agents_note_not_dead_field():
    """P2-4：agents_note 消费面恢复（否则预检强制字段落点为零）。"""
    assert callable(getattr(bc, "_face_agents", None))


def test_archive_manifest_and_health_clean():
    """P2-1 / P2-2：归档清单对拍一致、归档健康探针 0 待办。"""
    r = _run([sys.executable, str(SCRIPTS / "gen_archive_manifest.py"), "--check"])
    assert r.returncode == 0, r.stdout + r.stderr
    h = _run([sys.executable, str(SCRIPTS / "check_archive_health.py")])
    assert h.returncode == 0
    assert "0 项待办" in h.stdout, h.stdout


def test_shard_prepare_cleans_copy_on_prepare_failure(tmp_path, monkeypatch):
    """P2-5：副本基线失败必须删除副本，不得留 GB 级残留阻断后续运行。"""
    wt = str(tmp_path / "xiyouji-mut-s0")
    os.makedirs(wt)
    removed = []
    monkeypatch.setattr(ml, "_create_copy", lambda w: "")
    monkeypatch.setattr(ml, "cmd_prepare", lambda w: 1)
    monkeypatch.setattr(ml, "_remove_copy", lambda w: removed.append(w) or "")
    err = ml._shard_prepare(wt)
    assert "副本基线失败" in err
    assert removed == [wt], "失败路径未调用 _remove_copy"
