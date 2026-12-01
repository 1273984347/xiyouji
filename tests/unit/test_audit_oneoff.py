"""audit_oneoff.py 单元测试（第 42 槽测试面 · W1368）

锁住 A 组 #5 的守卫语义：
  1. 空目录 + 默认 `--min-files` → 退出码 2 且**不写产物**（「没扫到」不得伪装「全干净」）
  2. 空目录 + 显式 `--min-files 0` → 退出码 0 且写出空结果（有意为之的局部/空扫描仍可用）

同一份测试在应用前（.workbuddy/pending/checks/）与应用后（scripts/）都可用。  # brand-ban 历史留痕（W1386 豁免登记）
"""
import json
import subprocess
import sys
from pathlib import Path


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()

# 第 42 槽（check_script_coverage）兼容分支的判据锚点：语料含 `scripts/<name>` 字面量即算覆盖。
# 不要改成路径拼接，否则字面量消失、第 42 槽会报假红。
CANON_REL = "scripts/audit_oneoff.py"
PENDING_REL = ".workbuddy/pending/checks/audit_oneoff.py"  # brand-ban 历史留痕（W1386 豁免登记）


def find_script() -> Path:
    for cand in (ROOT / CANON_REL, ROOT / PENDING_REL):
        if cand.exists():
            return cand
    raise AssertionError("audit_oneoff.py 未找到：scripts/ 与 .workbuddy/pending/checks/ 均无")  # brand-ban 历史留痕（W1386 豁免登记）


def run(*args: str):
    return subprocess.run([sys.executable, str(find_script())] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=180)


def test_empty_dir_fails_closed(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "out.json"
    r = run("--dir", str(empty), "--out", str(out))
    assert r.returncode == 2, "空集必须 fail-closed，而不是静默成功"
    assert "低于下限" in r.stdout
    assert not out.exists(), "守卫失败时不得写出产物"


def test_empty_dir_allowed_when_guard_disabled(tmp_path):
    empty = tmp_path / "empty2"
    empty.mkdir()
    out = tmp_path / "out2.json"
    r = run("--dir", str(empty), "--out", str(out), "--min-files", "0")
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.exists(), "显式关闭守卫时必须写出产物"
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert payload["total"] == 0 and payload["unreferenced"] == 0
