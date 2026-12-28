"""test_w1557_publish_parity.py — 第 87/88 门禁单测（W1557 · T14/L-32）

要点：真仓绿（镜像 43/43 同哈希·4 页快照对拍 OK）· 负样本注入必红（缺件/篡改/多杂/
快照漂移/页内回退漂移/根路径端点）· 门禁脚本 --gate/--self-test 端到端退出码对账。
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_content_publish as CP  # noqa: E402
import check_snapshot_parity as SP  # noqa: E402

PY = sys.executable


def test_publish_gate_green_on_real_repo():
    """第 87 门禁：真仓镜像 43/43 同哈希零多杂 ⇒ gate 退出码 0。"""
    r = subprocess.run([PY, str(ROOT / "scripts" / "check_content_publish.py"), "--gate"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "OK" in r.stdout


def test_snapshot_parity_gate_green_on_real_repo():
    """第 88 门禁：真仓 4 页快照/回退与 HTTP 数据等值 ⇒ gate 退出码 0。"""
    r = subprocess.run([PY, str(ROOT / "scripts" / "check_snapshot_parity.py"), "--gate"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "OK" in r.stdout


def test_publish_self_test_all_red():
    """第 87 门禁自证：缺件/篡改/多杂三类全部可判红。"""
    r = subprocess.run([PY, str(ROOT / "scripts" / "check_content_publish.py"), "--self-test"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "全部可判红" in r.stdout


def test_snapshot_parity_self_test_all_red():
    """第 88 门禁自证：快照漂移/页内回退漂移/根路径端点三类全部可判红。"""
    r = subprocess.run([PY, str(ROOT / "scripts" / "check_snapshot_parity.py"), "--self-test"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=300)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "全部可判红" in r.stdout


def test_publish_p1_missing_mirror_file_red():
    """P1：镜像缺件 ⇒ 判红（真副本注入）。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_p87_"))
    try:
        a, m = tmp / "a", tmp / "m"
        shutil.copytree(CP.AUTH_DIR, a)
        shutil.copytree(CP.MIRROR_DIR, m)
        victim = sorted(m.glob("*.json"))[0]
        victim.unlink()
        CP.AUTH_DIR_OVERRIDE = a
        CP.MIRROR_DIR_OVERRIDE = m
        try:
            _, fails = CP.run_checks()
            assert any("P1" in f for f in fails), fails
        finally:
            CP.AUTH_DIR_OVERRIDE = None
            CP.MIRROR_DIR_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_publish_p2_tampered_hash_red():
    """P2：镜像被篡改 ⇒ 哈希不一致判红。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_p87_"))
    try:
        a, m = tmp / "a", tmp / "m"
        shutil.copytree(CP.AUTH_DIR, a)
        shutil.copytree(CP.MIRROR_DIR, m)
        victim = sorted(m.glob("*.json"))[0]
        victim.write_text(victim.read_text(encoding="utf-8") + "\n<!-- drift -->", encoding="utf-8")
        CP.AUTH_DIR_OVERRIDE = a
        CP.MIRROR_DIR_OVERRIDE = m
        try:
            _, fails = CP.run_checks()
            assert any("P2" in f for f in fails), fails
        finally:
            CP.AUTH_DIR_OVERRIDE = None
            CP.MIRROR_DIR_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_publish_p3_extra_file_red():
    """P3：镜像多出权威根之外文件 ⇒ 判红（受控面）。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_p87_"))
    try:
        a, m = tmp / "a", tmp / "m"
        shutil.copytree(CP.AUTH_DIR, a)
        shutil.copytree(CP.MIRROR_DIR, m)
        (m / "stale-orphan.json").write_text("{}\n", encoding="utf-8")
        CP.AUTH_DIR_OVERRIDE = a
        CP.MIRROR_DIR_OVERRIDE = m
        try:
            _, fails = CP.run_checks()
            assert any("P3" in f for f in fails), fails
        finally:
            CP.AUTH_DIR_OVERRIDE = None
            CP.MIRROR_DIR_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_snapshot_parity_q3_root_endpoint_red():
    """Q3：endpoint 根路径 ⇒ 判红（manifest 外置注入）。"""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t_p88_"))
    try:
        ws = tmp / "ws"
        shutil.copytree(SP.SITE_DIR, ws / "site", ignore=shutil.ignore_patterns("node_modules"))
        shutil.copytree(SP.SNAPSHOTS_DIR, ws / "assets" / "snapshots")
        m = json.loads(SP.MANIFEST.read_text(encoding="utf-8"))
        first = next(iter(m["specs"]))
        m["specs"][first]["endpoint"] = "/content/dataset/emotional-heatmap.json"
        mp = ws / "manifest.json"
        mp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
        SP.SITE_DIR_OVERRIDE = ws / "site"
        SP.SNAPSHOTS_DIR_OVERRIDE = ws / "assets" / "snapshots"
        SP.MANIFEST_OVERRIDE = mp
        try:
            _, fails = SP.run_checks()
            assert any("Q3" in f for f in fails), fails
        finally:
            SP.SITE_DIR_OVERRIDE = None
            SP.SNAPSHOTS_DIR_OVERRIDE = None
            SP.MANIFEST_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_gates_master_slot_entries_consistent():
    """gates 正本：标题槽数 == 编号条目数 == max 且无缺号（87/88 在位）。"""
    import re
    t = (ROOT / "docs" / "agent" / "archive-criteria" / "gates.md").read_text(encoding="utf-8")
    title_n = int(re.search(r"（(\d+) 槽", t).group(1))
    nums = [int(x) for x in re.findall(r"^(\d+)\. \*\*", t, re.M)]
    assert title_n == len(nums) == max(nums), (title_n, len(nums), max(nums))
    assert sorted(set(range(1, max(nums) + 1)) - set(nums)) == []
    assert {87, 88} <= set(nums)
