"""W1391 工具批回归锁：lfs fail-closed / 收官链单源+续跑 / 必刷面判据化。

三组锁对应本批三件改动（复盘报告 S-01/S-02 与 lfs 修复方案配套）：
  ① `check_lfs_text_purity._git_bytes` 核 rc —— E-145 同族：包装层不核退出码 ⇒ 判据假绿；
  ② `batch_closeout` 的 STEPS 成为**唯一执行源** + `--resume-from` 按表序切片（S-01）；
  ③ `batch_cascade` 的必刷面判据 —— refresh 5 件 + stats 纪元面 3 件（S-02）。

锁的取向：都锁「判据自己瞎了也必须炸」。②锁集合与顺序双相等（防表/实现再双写），
①锁 git 故障时门禁 rc=2 而非 0（防 fail-open 复发）。
"""
from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import batch_cascade as bc_cascade  # noqa: E402
import batch_closeout as bc  # noqa: E402


def _load_lfs():
    spec = importlib.util.spec_from_file_location(
        "check_lfs_text_purity_w1391", ROOT / "scripts" / "check_lfs_text_purity.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fake_run(rc, stdout=b"", stderr=b"fatal: unknown switch"):
    def run(cmd, **kwargs):  # noqa: ARG001 — 只取 returncode/stdout/stderr 三面
        return types.SimpleNamespace(returncode=rc, stdout=stdout, stderr=stderr)

    return run


# ===== ① lfs fail-closed =====


def test_git_bytes_raises_on_nonzero_rc(monkeypatch):
    """单元锁：_git_bytes 遇 rc≠0 必须抛，不得静默返回 b""。"""
    mod = _load_lfs()
    monkeypatch.setattr(mod, "subprocess", types.SimpleNamespace(run=_fake_run(129)))
    with pytest.raises(RuntimeError) as ei:
        mod._git_bytes(str(ROOT), "ls-files", "-s", "-z")
    assert "rc=129" in str(ei.value)
    assert "ls-files" in str(ei.value)


def test_gate_fails_closed_when_git_breaks(monkeypatch):
    """语义锁（本批核心）：git 故障 ⇒ 门禁 rc=2 判红；rc=0 即「判据瞎了仍亮绿」。"""
    mod = _load_lfs()
    monkeypatch.setattr(mod, "subprocess", types.SimpleNamespace(run=_fake_run(129)))
    assert mod.run_gate() == 2


def test_real_repo_index_entries_not_empty():
    """不变量锁：真仓追踪面非空——防「修 fail-closed 顺手把正常路径改成空表」。"""
    mod = _load_lfs()
    assert len(mod.index_entries(str(ROOT))) > 100


def test_real_gate_passes_on_clean_repo():
    """行为不变对拍：正常仓上判据仍 rc=0（else 分支零变化）。"""
    mod = _load_lfs()
    assert mod.run_gate() == 0


# ===== ② 收官链单源 + resume（S-01） =====


def test_step_runners_match_step_order():
    """单源锁：执行器表与 STEPS **顺序与集合**双相等（防再双写漂移·W1112 教训）。"""
    assert list(bc.STEP_RUNNERS) == bc.step_order()


def test_resume_slice_semantics():
    """切片语义：空 ⇒ 全表；已知步 ⇒ 从该步到链尾；未知步 ⇒ 报错不降级为全跑。"""
    full, err = bc.resume_slice("")
    assert err == "" and full == bc.step_order()

    part, err2 = bc.resume_slice("stats")
    order = bc.step_order()
    assert err2 == "" and part == order[order.index("stats"):]
    assert part[0] == "stats" and part[-1] == "gate"

    bad, err3 = bc.resume_slice("nosuch")
    assert bad == [] and "未知步名" in err3


def test_main_resume_from_runs_only_suffix(monkeypatch):
    """行为锁：main(--resume-from X) 实际只执行 X 及其后（前段一步不跑）。"""
    calls = []

    def _rec(name):
        def runner(args, batch):  # noqa: ARG001 — 只记录执行序
            calls.append(name)
            return True

        return runner

    names = bc.step_order()
    monkeypatch.setattr(bc, "STEP_RUNNERS", {n: _rec(n) for n in names})
    monkeypatch.setattr(bc, '_step_closestatus', lambda a, b: True)   # W1455：尾部写盘隔离
    monkeypatch.setattr(bc, '_dump_step_artifacts', lambda batch, arts: None)
    rc = bc.main(["--batch", "W9999", "--resume-from", "versions"])
    assert rc == 0
    assert calls == names[names.index("versions"):]


def test_resume_from_rejects_dry_run():
    """互斥锁：--resume-from 与 --dry-run 同时给 ⇒ rc=2（dry 的「通过」不是「已绿」）。"""
    assert bc.main(["--batch", "W9999", "--dry-run", "--resume-from", "stats"]) == 2


# ===== ③ 必刷面判据化（S-02） =====


def test_required_refresh_surfaces_shape():
    """清单形态锁：8 件 = refresh 5 + stats 纪元面 3（P-01 点名的三件）。"""
    items = bc_cascade.REQUIRED_REFRESH_SURFACES
    assert len(items) == 8
    epoch = [p for p in items if p in ("pytest.ini",
                                       "scripts/output/_vermilion_solid_cache.json")]
    assert len(epoch) == 2
    assert any(p.endswith("系统架构方案v2-目标态与落地路线-2026-10-25.md") for p in items)
    assert "tests/unit/INDEX.md" in items and "scripts/output/tools-inventory.md" in items
    # 反例锁：stats 三件产物**不属于**本清单（它们是 stats 步无条件产物，漏登记风险低；
    #   首版曾误列为纪元面 ⇒ 判据盯着低危件、放过真高危件）
    assert not [p for p in items if p.startswith("scripts/output/stats")]


def test_required_refresh_surfaces_all_exist():
    """现实锁：清单里每个路径必须真实存在——路径改名而清单不改 ⇒ 判据静默失效。"""
    assert [p for p in bc_cascade.REQUIRED_REFRESH_SURFACES if not (ROOT / p).is_file()] == []


def test_refresh_surface_warnings_detects_missing():
    """判据能抓：缺一行必须点名；齐备必须零告警（双向）。"""
    items = bc_cascade.REQUIRED_REFRESH_SURFACES
    rows = ["| %s | W1391 | 说明 |" % p for p in items[:-1]]
    assert bc_cascade.refresh_surface_warnings({"file_index_rows": rows}) == [items[-1]]

    full = ["| %s | W1391 | 说明 |" % p for p in items]
    assert bc_cascade.refresh_surface_warnings({"file_index_rows": full}) == []
    assert bc_cascade.refresh_surface_warnings({}) == list(items)


def test_introducing_batch_spec_satisfies_check():
    """回归锚：**引入本判据的那一批**（W1391）的 spec 必须 8/8 齐备。

    为什么锚 W1391 而不是「上一批」：W1390 是纯文档批，本批实测它确实没碰
    pytest.ini / 系统架构方案v2 / 朱砂缓存——用「上一批必 8/8」当锚，等于把
    「每批都改纪元面」写进判据（假设），首批就误红。
    """
    spec_path = ROOT / "scripts" / "output" / "_w1391_spec.json"
    if not spec_path.is_file():
        pytest.skip("W1391 spec 已不在（历史产物清理）")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    assert bc_cascade.refresh_surface_warnings(spec) == []


# ===== ⑤ tools-inventory 重写幂等（时间戳入产物 ⇒ 判据不可复现）=====


def test_tools_inventory_regen_is_idempotent(tmp_path, monkeypatch):
    """重写锁：内容未变时 regen 不得重写文件（否则每批留残留 ⇒ C4-f 红 + ci_sim 恒 SKIP）。"""
    import gen_tools_inventory as gti

    out = tmp_path / "inv.md"
    monkeypatch.setattr(gti, "OUT", str(out))
    monkeypatch.setattr(gti, "collect_entries", lambda: [("a.py", '"""工具甲。"""\n')])
    gti.regen()
    assert out.is_file()
    # 把时间戳改成旧值再 regen：若实现仍无条件重写，时间戳会被刷回当前时刻
    stale = "\n".join(
        "生成时间：2000-01-01 00:00" if ln.startswith("生成时间：") else ln
        for ln in out.read_text(encoding="utf-8").splitlines()
    ) + "\n"
    out.write_text(stale, encoding="utf-8")
    gti.regen()
    assert out.read_text(encoding="utf-8") == stale, "内容未变却被重写（时间戳又前进了）"
    # 内容变化时必须重写（否则形成「永不更新」的假绿）
    monkeypatch.setattr(gti, "collect_entries", lambda: [("a.py", '"""工具乙。"""\n')])
    gti.regen()
    assert "工具乙" in out.read_text(encoding="utf-8")


# ===== ④ 复盘触发器目录面双址（W1391 顺手根修·同属「判据失明」族）=====


def test_review_trigger_dir_face_sees_archived_report():
    """目录面锁：迁档后的最新报告必须被看见（否则每批误报「该复盘」→ 2× 阈值硬拦假阻塞）。"""
    import check_review_trigger as crt

    rv = crt.find_last_review_by_dir(str(ROOT))
    assert rv is not None, "目录面两址都没扫到任何复盘报告"
    assert rv["date"] >= "2026-12-01", rv
    assert rv["w"] > 0, rv


def test_review_dirs_covers_both_homes():
    """形态锁：第一址保持原常量（向后兼容），第二址为迁档目录。"""
    import check_review_trigger as crt

    assert crt.REVIEW_DIRS[0] == crt.REVIEW_DIR
    assert len(crt.REVIEW_DIRS) == 2
    assert all((ROOT / d).is_dir() for d in crt.REVIEW_DIRS)
