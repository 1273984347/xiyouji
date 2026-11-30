"""收官链 entrymap 步单元测试（W1375）

覆盖：
  1. 声明序：entrymap 必须排在 index 之后、docnums 之前（索引依赖的文档提及面此时才定稿）
  2. 行为锁：main() 实际调用链里确实执行了 gen_entry_map（防 STEPS 声明与实现双写漂移）
  3. fail-closed：生成器非零退出 ⇒ 整步返回 False（不带病提交）
  4. 自 add：产物 `scripts/ENTRY-MAP.md` 与 `scripts/output/entry-map.json` 进入 git add 的 pathspec
"""
import sys
from pathlib import Path

import pytest


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()
sys.path.insert(0, str(ROOT / "scripts"))

import batch_closeout as bc  # noqa: E402


def test_entrymap_step_declared_between_index_and_docnums():
    """声明序：index < entrymap < docnums（文档提及面在 index 步之后才定稿）。"""
    order = bc.step_order()
    assert "entrymap" in order, order
    assert order.index("index") < order.index("entrymap") < order.index("docnums"), order
    assert order.index("entrymap") < order.index("csp"), order


def test_entrymap_step_runs_gen_entry_map(monkeypatch):
    """行为锁：_run_entrymap 先跑生成器、再 --check（两次调用都在）。"""
    calls = []

    def fake_run(args, cwd=None):
        calls.append(" ".join(str(a) for a in args))
        return 0, "total=249  x=1\n---- 入口索引门禁：0 FAIL / 249 脚本 ----"

    monkeypatch.setattr(bc, "run", fake_run)
    monkeypatch.setattr(bc, "_add_paths", lambda paths: True)

    assert bc._run_entrymap() is True
    gen = [c for c in calls if "gen_entry_map.py" in c]
    assert len(gen) == 2, calls
    assert "--check" not in gen[0] and "--check" in gen[1], calls


def test_entrymap_step_fails_closed_on_generator_error(monkeypatch):
    """生成器非零退出（产量守卫触发）⇒ 整步 False，且不再执行 --check。"""
    calls = []

    def fake_run(args, cwd=None):
        calls.append(" ".join(str(a) for a in args))
        return 2, "FAIL  扫描到 3 个脚本，低于下限 100"

    monkeypatch.setattr(bc, "run", fake_run)
    monkeypatch.setattr(bc, "_add_paths", lambda paths: True)

    assert bc._run_entrymap() is False
    assert not any("--check" in c for c in calls), calls


def test_entrymap_step_stages_both_artifacts(monkeypatch):
    """自 add：两个产物必须出现在 pathspec 里（add 步在链首，产物在其后写出）。"""
    staged = []

    monkeypatch.setattr(bc, "run", lambda args, cwd=None: (0, "---- 入口索引门禁：0 FAIL / 249 脚本 ----"))
    monkeypatch.setattr(bc, "_add_paths", lambda paths: staged.extend(paths) or True)

    assert bc._run_entrymap() is True
    assert "scripts/ENTRY-MAP.md" in staged, staged
    assert "scripts/output/entry-map.json" in staged, staged
