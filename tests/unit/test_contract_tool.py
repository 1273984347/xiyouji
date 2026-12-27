"""test_contract_tool.py — 契约化工具判据单测（W1548）

要点：dry-run 默认**不写盘** · `--apply` 后产物含三元组 · 对 `dataset/` **只读**
· 归一记录带 source_path/source_index。
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TOOLS = ROOT / "modernization" / "tools"
CONTRACT_DIR = ROOT / "modernization" / "content" / "contract"
sys.path.insert(0, str(TOOLS))

import contract  # noqa: E402

PY = sys.executable


def test_source_content_sha256_line_endings_canonical():
    """source_sha 建立在 LF 规范化字节上：CRLF/LF 同值，内容变更必不同值。"""
    import hashlib
    lf = '{\n  "k": "第一行"\n}\n'.encode()
    crlf = lf.replace(b"\n", b"\r\n")
    assert contract.source_content_sha256(lf) == hashlib.sha256(lf).hexdigest()
    assert contract.source_content_sha256(crlf) == contract.source_content_sha256(lf)
    assert contract.source_content_sha256(b'{"k": 1}') != contract.source_content_sha256(b'{"k": 2}')


def _run(*args):
    return subprocess.run([PY, str(TOOLS / "contract.py")] + list(args),
                          capture_output=True, text=True, cwd=str(ROOT), timeout=300)


def _run_isolated(tmpdir):
    """在**隔离的输出目录**跑 --apply（不改真实派生产物）。

    原因：真实派生产物带 generated_at·测试重写会污染工作树 ⇒ pytest 后必脏。
    做法：复制 contract.py 与期望集到临时目录·令其 MOD/REPO 指向临时副本。
    """
    import shutil
    tools_dir = pathlib.Path(tmpdir) / "tools"
    content_dir = pathlib.Path(tmpdir) / "content"
    shutil.copytree(TOOLS, tools_dir)
    (content_dir / "contract").mkdir(parents=True, exist_ok=True)
    # 把工具的 MOD/REPO 改指临时副本（源数据仍读真实 dataset/·只读不写）
    src = (tools_dir / "contract.py").read_text(encoding="utf-8")
    src = src.replace('MOD = HERE.parent', 'MOD = pathlib.Path(%r)' % str(pathlib.Path(tmpdir)))
    src = src.replace('REPO = MOD.parent', 'REPO = pathlib.Path(%r)' % str(ROOT))
    (tools_dir / "contract.py").write_text(src, encoding="utf-8")
    return subprocess.run([PY, str(tools_dir / "contract.py"), "--apply", "--batch", "W1548"],
                          capture_output=True, text=True, cwd=str(ROOT), timeout=300)


def test_detect_does_not_write():
    """--detect 只输出映射草稿，不写盘。"""
    before = sorted(p.name for p in CONTRACT_DIR.glob("*.json"))
    r = _run("--detect")
    assert r.returncode == 0, r.stderr
    after = sorted(p.name for p in CONTRACT_DIR.glob("*.json"))
    assert before == after


def test_check_mode_does_not_write():
    """--check 只校验不写盘。"""
    target = CONTRACT_DIR
    before = {p.name: p.stat().st_mtime_ns for p in target.glob("*.json")}
    _run("--check")
    after = {p.name: p.stat().st_mtime_ns for p in target.glob("*.json")}
    assert before == after


def test_apply_produces_triplet_and_indexes(tmp_path):
    """--apply 产物含 generator/generated_at/source_sha 三元组 + source_path/source_index。

    在隔离输出目录跑（不写真实派生产物·免污染工作树）。
    """
    r = _run_isolated(str(tmp_path))
    assert r.returncode == 0, r.stderr
    p = pathlib.Path(str(tmp_path)) / "content" / "contract" / "character-relationship-3d.json"
    obj = json.loads(p.read_text(encoding="utf-8"))
    meta = obj["meta"]
    assert meta["generator"] == "modernization/tools/contract.py"
    assert meta["generated_at"]
    assert meta["source_sha"]
    rel = obj["relation"]
    assert rel, "关系桶不应为空"
    assert rel[0].get("source_path") == "links"
    assert rel[0].get("source_index") == 0


def test_source_dataset_untouched(tmp_path):
    """工具对 dataset/ 只读——跑完源文件内容不变。"""
    src = ROOT / "dataset" / "character-relationship-3d.json"
    before = src.read_bytes()
    _run_isolated(str(tmp_path))
    assert src.read_bytes() == before


def test_expectations_cover_all_datasets():
    """冻结期望集覆盖 45 份数据集且每份含记录路径。"""
    exp = json.loads((TOOLS / "contract_expectations.json").read_text(encoding="utf-8"))
    assert len(exp["datasets"]) == 45
    for f, v in exp["datasets"].items():
        assert v["records"], "%s 无记录路径" % f
        for r in v["records"]:
            assert r["type"] in ("entity", "relation", "event", "metric", "auxiliary")
