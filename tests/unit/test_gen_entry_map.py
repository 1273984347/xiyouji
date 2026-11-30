"""gen_entry_map.py 单元测试（第 42 槽测试面 · W1373）

覆盖：
  1. 归类优先级链：门禁 > CI > 钩子 > Makefile > 脚本互调 > 单测覆盖 > 文档指令 > 无入口
     （含 Makefile 配方行以 tab 开头的解析——跳过 tab 行会让该来源全部漏掉）
  2. 强弱分流：只在注释里提到（无执行语义）⇒ 无入口，不得洗成「被调用」
  3. 确定性：连续生成字节一致，`--check` 通过；人为改动后 `--check` 退出码 1
  4. 两道产量守卫：脚本数下限、门禁注册数为 0 —— 均 fail-closed 且不写产物
"""
import json
import subprocess
import sys
from pathlib import Path

# 第 42 槽兼容分支判据锚点（勿改：判据认「完整路径出现即算覆盖」）
CANON_REL = "scripts/gen_entry_map.py"


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / "pytest.ini").exists() or (p / ".git").exists():
            return p
    raise AssertionError("找不到仓库根（向上未发现 pytest.ini / .git）：%s" % here)


ROOT = _repo_root()
SCRIPT = ROOT / CANON_REL


def run(*args: str):
    return subprocess.run([sys.executable, str(SCRIPT)] + list(args),
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="ignore", timeout=180)


def make_root(tmp_path: Path) -> Path:
    """合成树：七个脚本分别只命中一种入口，用于验证优先级链互不串味。"""
    root = tmp_path / "fakeroot"
    (root / "scripts").mkdir(parents=True)
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".githooks").mkdir()
    (root / "docs").mkdir()
    (root / "tests" / "unit").mkdir(parents=True)

    for name in ("check_gate.py", "check_ci.py", "check_hook.py", "check_inner.py",
                 "check_tested.py", "check_doc.py", "check_orphan.py", "check_weak.py",
                 "check_make.py"):
        (root / "scripts" / name).write_text("# stub\n", encoding="utf-8")

    # Makefile 目标（配方行以 tab 开头——W1373 曾把 tab 行当注释跳过，导致该来源全漏）
    (root / "Makefile").write_text(
        ".PHONY: gate\n\ngate: ## 闸门\n\tpython scripts/check_make.py --strict\n",
        encoding="utf-8")

    # 门禁注册（同时含脚本互调 与 弱引用，验证优先级与强弱分流）
    (root / "scripts" / "verify_delivery.py").write_text(
        'Gate(section="x", script="check_gate.py")\n'
        'subprocess.run([sys.executable, os.path.join(_HERE, "scripts/check_inner.py")])\n'
        "# 备注：check_weak.py 已停用\n",
        encoding="utf-8")
    (root / ".github" / "workflows" / "ci.yml").write_text(
        "jobs:\n  t:\n    steps:\n      - run: py -3 scripts/check_ci.py\n", encoding="utf-8")
    (root / ".githooks" / "pre-push").write_text(
        "#!/bin/sh\npy -3 scripts/check_hook.py\n", encoding="utf-8")
    (root / "tests" / "unit" / "test_check_tested.py").write_text(
        "import check_tested\n", encoding="utf-8")
    (root / "docs" / "guide.md").write_text(
        "运行 `py -3 scripts/check_doc.py` 即可。\n", encoding="utf-8")
    return root


def gen(root: Path, *extra: str):
    out_md = root / "scripts" / "ENTRY-MAP.md"
    out_json = root / "scripts" / "output" / "entry-map.json"
    r = run("--root", str(root), "--min-scripts", "1", *extra)
    return r, out_md, out_json


def test_classification_priority_chain(tmp_path):
    root = make_root(tmp_path)
    r, out_md, out_json = gen(root)
    assert r.returncode == 0, r.stdout + r.stderr
    assert out_md.exists() and out_json.exists(), r.stdout

    d = json.loads(out_json.read_text(encoding="utf-8"))
    cat = {row["script"].split("/")[-1]: row["cat"] for row in d["rows"]}

    assert cat["check_gate.py"] == "gate", cat
    assert cat["check_ci.py"] == "ci", cat
    assert cat["check_hook.py"] == "hook", cat
    assert cat["check_inner.py"] == "script", cat
    assert cat["check_tested.py"] == "test", cat
    assert cat["check_make.py"] == "make", cat
    assert cat["check_doc.py"] == "doc", cat
    assert cat["check_orphan.py"] == "none", cat
    # 弱引用（仅注释提及）不得洗成「脚本互调」
    assert cat["check_weak.py"] == "none", "注释放 check_weak 不算调用：%s" % cat

    # 摘要计数与行数自洽
    for key, n in d["by_category"].items():
        assert n == sum(1 for row in d["rows"] if row["cat"] == key), (key, n)


def test_deterministic_and_check_detects_stale(tmp_path):
    root = make_root(tmp_path)
    r, out_md, out_json = gen(root)
    assert r.returncode == 0, r.stdout + r.stderr
    first = (out_md.read_bytes(), out_json.read_bytes())

    r2, _, _ = gen(root)
    assert r2.returncode == 0, r2.stdout + r2.stderr
    assert (out_md.read_bytes(), out_json.read_bytes()) == first, "同输入必须字节一致（含无时间戳）"

    ok = run("--root", str(root), "--min-scripts", "1", "--check")
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "一致" in ok.stdout
    # 末行汇总行供 verify_delivery 严格段取 ok 详情（W1374 挂第 45 槽旁）
    assert ok.stdout.strip().splitlines()[-1].startswith("---- 入口索引门禁：0 FAIL / "), ok.stdout

    # 人为篡改 ⇒ 必须判过期（否则本文件会静默腐烂）
    out_md.write_text(out_md.read_text(encoding="utf-8") + "\n手改一行\n", encoding="utf-8")
    stale = run("--root", str(root), "--min-scripts", "1", "--check")
    assert stale.returncode == 1, stale.stdout
    assert "过期" in stale.stdout
    assert stale.stdout.strip().splitlines()[-1].startswith("---- 入口索引门禁："), stale.stdout


def test_guard_blocks_low_script_count(tmp_path):
    root = make_root(tmp_path)
    r = run("--root", str(root), "--min-scripts", "9999")
    assert r.returncode == 2, "脚本数低于下限必须 fail-closed"
    assert "低于下限" in r.stdout
    assert not (root / "scripts" / "ENTRY-MAP.md").exists()
    assert not (root / "scripts" / "output" / "entry-map.json").exists()


def test_guard_blocks_zero_gate_registry(tmp_path):
    root = make_root(tmp_path)
    (root / "scripts" / "verify_delivery.py").unlink()
    r = run("--root", str(root), "--min-scripts", "1")
    assert r.returncode == 2, "门禁注册为 0 说明 GATE_RE 失效，必须 fail-closed：%s" % r.stdout
    assert "门禁注册数 0" in r.stdout
    assert not (root / "scripts" / "ENTRY-MAP.md").exists()
