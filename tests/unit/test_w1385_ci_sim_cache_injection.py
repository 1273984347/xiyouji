"""W1385 行为锁（两件）：① ci_sim 探针缓存注入；② 收官链 cascade 步 manifest 自 add。

① 背景：两口径 SVG 探针的 W1301 跨 run 缓存（scripts/output/_svg_probe_cache_*.json）
是 gitignore 本地件 ⇒ ci_sim 的临时 worktree 天然空缓存 ⇒ 每次付全量采集
（graphic scope-all 最重）。本批在 worktree 建好后从主树拷缓存进去。
锁三件事：存在即拷贝且字节一致 / 缺失 fail-open（返回空、不建目录）/ 注入调用确实
挂在 worktree 建立之后、门禁循环之前。注入本身零语义改动：W1301 缓存键（页 sha +
探针 sha + 口径元数据）不匹配时探针自动全量重采，fail-closed 在探针自身。

② 背景（W1384 实证的 HEAD 漂移根修）：gen_folder_docs 按 git 索引收集（W896 口径），
cascade 步落盘的 manifest 若滞留未跟踪态，链内 refresh 生成的 INDEX.md 少一件入库
⇒ 下一轮 HEAD 检出第 45 槽 C3「索引有清单无」幽灵红。本批让 cascade 步 --apply
成功后立即自 add manifest（与 entrymap 步「产物本步自 add」同范式）。
锁：apply 成功即 add / dry-run 不 add / manifest 缺失 fail-open。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import batch_closeout as bc  # noqa: E402
import ci_sim  # noqa: E402

GRAPHIC = "_svg_probe_cache_graphic.json"
BODY = "_svg_probe_cache_body.json"


def test_inject_copies_existing_caches_byte_exact(tmp_path):
    src_out = tmp_path / "main" / "scripts" / "output"
    src_out.mkdir(parents=True)
    payloads = {
        GRAPHIC: '{"version":1,"probe_sha":"abc","params":{},"rows":[{"page":"a","state":"S1","sha":"x"}]}',
        BODY: '{"version":1,"probe_sha":"def"}',
    }
    for name, body in payloads.items():
        (src_out / name).write_text(body, encoding="utf-8")
    wt = tmp_path / "wt"
    wt.mkdir()
    got = ci_sim._inject_probe_caches(str(wt), root=str(tmp_path / "main"))
    assert sorted(got) == [BODY, GRAPHIC], got
    for name, body in payloads.items():
        assert (wt / "scripts" / "output" / name).read_text(encoding="utf-8") == body, name


def test_inject_missing_caches_is_noop(tmp_path):
    (tmp_path / "main").mkdir()  # 主树无 scripts/output（首次运行/被清）⇒ 全跳过
    wt = tmp_path / "wt"
    wt.mkdir()
    got = ci_sim._inject_probe_caches(str(wt), root=str(tmp_path / "main"))
    assert got == []
    assert not (wt / "scripts" / "output").exists(), "缺失缓存不应在 worktree 建目录"


def test_inject_partial_copies_only_existing(tmp_path):
    src_out = tmp_path / "main" / "scripts" / "output"
    src_out.mkdir(parents=True)
    (src_out / BODY).write_text("{}", encoding="utf-8")
    wt = tmp_path / "wt"
    wt.mkdir()
    got = ci_sim._inject_probe_caches(str(wt), root=str(tmp_path / "main"))
    assert got == [BODY]
    assert (wt / "scripts" / "output" / BODY).exists()
    assert not (wt / "scripts" / "output" / GRAPHIC).exists()


def test_injection_wired_into_main_flow():
    """声明锁：注入必须在 main() 里、且位于 worktree add 之后、门禁循环之前。"""
    src = (ROOT / "scripts" / "ci_sim.py").read_text(encoding="utf-8")
    assert "def _inject_probe_caches(" in src, "注入函数缺失"
    assert "_inject_probe_caches(wt)" in src, "main 未调用注入"
    add_pos = src.index('worktree", "add"')
    inj_pos = src.index("_inject_probe_caches(wt)")
    loop_pos = src.index("for label, tmpl in gates:")
    assert add_pos < inj_pos < loop_pos, "注入须在 worktree add 之后、门禁循环之前"


# ---------------- ② cascade 步 manifest 自 add（W1385 根修） ----------------


def _fake_env(tmp_path, monkeypatch, manifest_body=None):
    """搭 cascade 测试环境：可写 spec + 可选 manifest；返回 (spec_path, calls)。"""
    out_dir = tmp_path / "scripts" / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    if manifest_body is not None:
        (out_dir / "_w1385_cascade_files.txt").write_text(manifest_body, encoding="utf-8")
    spec = tmp_path / "spec.json"
    spec.write_text("{}", encoding="utf-8")
    calls = []

    def fake_run(args, cwd=None):
        calls.append([str(a) for a in args])
        return 0, ""

    monkeypatch.setattr(bc, "run", fake_run)
    monkeypatch.setattr(bc, "ROOT", str(tmp_path))
    return spec, calls


def test_cascade_apply_self_adds_manifest(tmp_path, monkeypatch):
    """--apply 成功 ⇒ manifest 立即自 add（INDEX 少件入库的根修）。"""
    spec, calls = _fake_env(tmp_path, monkeypatch, manifest_body="scripts/a.py\n")
    assert bc._run_cascade(str(spec), "W1385", dry=False) is True
    adds = [c for c in calls if c[:2] == ["git", "add"]]
    assert adds and any("_w1385_cascade_files.txt" in " ".join(c) for c in adds), calls


def test_cascade_dry_run_neither_applies_nor_adds(tmp_path, monkeypatch):
    """dry-run 语义：不传 --apply、不触 manifest（保持 dry 不落盘不变量）。"""
    spec, calls = _fake_env(tmp_path, monkeypatch, manifest_body="scripts/a.py\n")
    assert bc._run_cascade(str(spec), "W1385", dry=True) is True
    assert calls and not any("--apply" in c for c in calls), calls
    assert not any(c[:2] == ["git", "add"] for c in calls), calls


def test_cascade_missing_manifest_fail_open(tmp_path, monkeypatch):
    """manifest 不存在（非级联批）⇒ 步骤仍 True、无 add（等价旧行为）。"""
    spec, calls = _fake_env(tmp_path, monkeypatch, manifest_body=None)
    assert bc._run_cascade(str(spec), "W1385", dry=False) is True
    assert not any(c[:2] == ["git", "add"] for c in calls), calls


def test_cascade_self_add_fail_closed_on_git_error(tmp_path, monkeypatch):
    """git add 非零 ⇒ 步骤 False（不带病续链）。"""
    out_dir = tmp_path / "scripts" / "output"
    out_dir.mkdir(parents=True)
    (out_dir / "_w1385_cascade_files.txt").write_text("x\n", encoding="utf-8")
    spec = tmp_path / "spec.json"
    spec.write_text("{}", encoding="utf-8")

    def fake_run(args, cwd=None):
        if args[:2] == ["git", "add"]:
            return 128, "error"
        return 0, ""

    monkeypatch.setattr(bc, "run", fake_run)
    monkeypatch.setattr(bc, "ROOT", str(tmp_path))
    assert bc._run_cascade(str(spec), "W1385", dry=False) is False


def test_cascade_self_add_source_lock():
    """声明锁：自 add 块必须挂在 _run_cascade 的 apply 成功路径里（防搬运丢失）。

    **W1450 口径变更**：锁的对象从「本地拼老命名 `_cascade_files_<批号>.txt`」改为
    「走 `_manifest_relpath` 单一来源」。原测试锁的正是错误实现——夹具造老命名、
    代码找老命名、测试恒绿，而真实 cascade 产物是新命名 ⇒ 自 add 18 批从未执行。
    """
    src = (ROOT / "scripts" / "batch_closeout.py").read_text(encoding="utf-8")
    assert "manifest 自 add" in src, "自 add 块缺失"
    apply_pos = src.index("cmd.append('--apply')")
    add_pos = src.index("_manifest_relpath(batch)")
    assert apply_pos < add_pos, "自 add 必须在 apply 之后"
    assert "_cascade_files_%s.txt" % "" not in src, "禁本地拼接清单名（W1450 契约）"


def test_mutation_lab_syncs_targets_to_main_tree():
    """声明锁：变异台必须把 spec 目标面 + stats.json 对齐主树现势（锚点纪元对齐·W1385）。

    反证：MUT-014 的 find 锚（HANDOVER 活计数标记）由守卫测试钉在主树值，而副本基线是
    HEAD——批次内推进计数时两判据必然分叉（find_not_matched 实证），不同步则每批
    计数推进必红。stats.json 必须同同步：C5b 对账两端（doc 标记 ↔ stats 值）不同纪元
    ⇒ 注入后「数字恰好一致」反而判绿。W1385 拆分后同步逻辑在 _sync_targets_from_main
    helper，cmd_apply 必须调用它（声明与实现双钉）。
    """
    src = (ROOT / "scripts" / "mutation_lab.py").read_text(encoding="utf-8")
    assert "def _sync_targets_from_main(" in src, "同步 helper 缺失"
    assert "锚点纪元对齐" in src, "同步块缺失"
    helper_pos = src.index("def _sync_targets_from_main(")
    call_pos = src.index("= _sync_targets_from_main(wt, wt_real, specs)")
    apply_pos = src.index("def cmd_apply(")
    assert apply_pos < call_pos, "cmd_apply 必须调用同步 helper"
    assert helper_pos < apply_pos, "helper 须先于 cmd_apply 定义"
    assert "shutil.copyfile" in src[helper_pos:apply_pos], "同步未落 copyfile"
