"""test_check_contract.py — 契约门禁判据单测（W1548）

要点：负样本**真红**（7 类坏数据注入 ⇒ gate 非零）· 正常产物**真绿** ·
冻结期望集与产物逐条一致（类型 + 数量 + 双向）· 各新增判据有鉴别力。
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_contract as C  # noqa: E402

PY = sys.executable
CHECKER = ROOT / "scripts" / "check_contract.py"
TOOLS = ROOT / "modernization" / "tools"


def _run_gate():
    return subprocess.run([PY, str(CHECKER), "--gate"],
                          capture_output=True, text=True, cwd=str(ROOT), timeout=600)


def test_gate_passes_on_real_products():
    """真实产物上 gate 应绿（退出码 0）。"""
    r = _run_gate()
    assert r.returncode == 0, r.stdout + r.stderr
    assert C.MARKER in r.stdout


def test_self_test_proves_discrimination():
    """--self-test 须证明判据对坏数据可判红（否则脚本无效）。"""
    r = subprocess.run([PY, str(CHECKER), "--self-test"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "全部可判红" in r.stdout
    # 9 类坏数据各自须被捕获
    for kind in ("weight", "enum", "chapter", "id", "unit", "extra", "bandfact",
                 "nokind", "values"):
        assert ("注入[%s]" % kind) in r.stdout, "缺 %s 类负样本" % kind


def test_expectations_match_products():
    """A6：产物须与冻结期望集逐路径一致（类型 + 数量 + 双向反查）。"""
    n, fails = C.check_a6_expectations()
    assert not fails, fails[:5]
    assert n > 0


def test_a6_reverse_direction_catches_extra():
    """A6 反向对拍：产物多出期望集未登记的路径 ⇒ 判红（盲审 F1 根修）。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_a6_"))
    try:
        backup = tmp / "contract"
        shutil.copytree(C.CONTRACT_DIR, backup)
        p = backup / "characters.json"
        obj = json.loads(p.read_text(encoding="utf-8"))
        ghost = dict((obj.get("entity") or [{}])[0])
        ghost["source_path"] = "not_in_expectations"
        ghost["id"] = "ghost"
        obj.setdefault("entity", []).append(ghost)
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        line, fails = C._run_against(backup)
        assert any("未登记" in f for f in fails), fails[:3]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_a7_source_drift_detected():
    """A7 源漂移：产物 source_sha 与源不一致 ⇒ 判红。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_a7_"))
    try:
        backup = tmp / "contract"
        shutil.copytree(C.CONTRACT_DIR, backup)
        p = backup / "timeline.json"
        obj = json.loads(p.read_text(encoding="utf-8"))
        obj["meta"]["source_sha"] = "0" * 64
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        line, fails = C._run_against(backup)
        assert any("source_sha" in f for f in fails), fails[:3]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_a7_crlf_lf_invariant_and_content_change_still_red(monkeypatch, tmp_path):
    """CRLF 工作树与 LF 工作树同哈希（不误判）；真实内容改动仍判红（不放宽）。"""
    (tmp_path / "entities").mkdir()
    lf_bytes = (C.DATASET_DIR / "concept-device.json").read_bytes().replace(b"\r\n", b"\n")
    crlf_bytes = lf_bytes.replace(b"\n", b"\r\n")
    (tmp_path / "concept-device.json").write_bytes(crlf_bytes)
    monkeypatch.setattr(C, "DATASET_DIR", tmp_path)
    _, fails_crlf = C.check_a7_source_drift()
    assert not fails_crlf, fails_crlf

    obj = json.loads(lf_bytes.decode("utf-8"))
    obj["__probe__"] = "content-change"
    changed = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8").replace(b"\n", b"\r\n")
    (tmp_path / "concept-device.json").write_bytes(changed)
    _, fails_changed = C.check_a7_source_drift()
    assert any("source_sha" in f for f in fails_changed), fails_changed


def test_a8_id_uniqueness_detected():
    """A8 id 唯一性：同路径 id 重复 ⇒ 判红。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_a8_"))
    try:
        backup = tmp / "contract"
        shutil.copytree(C.CONTRACT_DIR, backup)
        p = backup / "characters.json"
        obj = json.loads(p.read_text(encoding="utf-8"))
        ents = obj.get("entity") or []
        if ents:
            dup = dict(ents[0])
            dup["id"] = ents[0].get("id")
            ents.append(dup)
            p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
            line, fails = C._run_against(backup)
            assert any("重复" in f for f in fails), fails[:3]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_a9_source_coverage_detected():
    """A9 源记录块覆盖：源块未登记 ⇒ 判红。"""
    exp = json.loads((TOOLS / "contract_expectations.json").read_text(encoding="utf-8"))
    for f, v in exp["datasets"].items():
        src = ROOT / f
        if not src.exists():
            continue
        obj = json.loads(src.read_text(encoding="utf-8"))
        blocks = C._source_blocks(obj)
        covered = {r["path"] for r in v["records"]}
        gaps = [p for p, _c, _n in blocks if p and p not in covered]
        assert not gaps, "%s 存在未覆盖源块：%s" % (f, gaps[:3])


def test_a11_map_and_aux_content():
    """A11：映射表与冻结集一致 + auxiliary 内容与源等值。"""
    n, fails = C.check_a11_map_and_aux_content()
    assert not fails, fails[:5]
    assert n > 0


def test_map_generator_is_deterministic():
    """映射表生成器：仅从冻结集派生·--check 判定一致（禁由 detector 生成）。"""
    r = subprocess.run([PY, str(TOOLS / "gen_contract_map.py"), "--check"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr


def test_detector_finds_single_object_records():
    """F2 根修：探测器须能发现「单个对象即一条记录」（edge-wukong.edge）。"""
    import contract  # noqa: E402
    detected = contract.detect_all()
    paths = {(e["file"], r["path"]) for e in detected for r in e["records"]}
    assert ("dataset/edge-wukong-tangseng.json", "edge") in paths, "探测器未发现单对象记录"
