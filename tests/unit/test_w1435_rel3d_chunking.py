"""W1435 3D 页 TBT 稳定化的结构判据：禁止回到「每节点独立几何/材质 + 单体初始化」。

背景：character-relationship-3d.html 原实现每节点 `new SphereGeometry(radius,32,32)` +
独立材质 + 22 张 CanvasTexture，全部塞在 `load` 的同步 init 里；Lighthouse desktop
4x CPU 节流下整段 init 成为单个长任务，TBT 三次中位 970–1378ms（预算 900ms）。

本判据不测墙钟（CI 机器差异大），只钉结构因：
① 球体/光环只允许一份单位几何，按 radius 缩放（顶点数与 32×32 等价）；
② 材质按阵营共享（GROUP_COLORS.map 两份：球体/光环）；
③ 节点构建必须分片让帧（BATCH + requestAnimationFrame + 至少 3 处 await nextFrame）；
④ 禁止 `SphereGeometry(radius` / `RingGeometry(radius` 这类逐节点几何。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "site" / "data" / "character-relationship-3d.html"
SRC = HTML.read_text(encoding="utf-8")


def test_single_unit_sphere_geometry():
    assert SRC.count("new THREE.SphereGeometry(") == 1, "球体几何必须全页只建一次（共享单位球）"
    assert "new THREE.SphereGeometry(1, 32, 32)" in SRC
    assert "new THREE.SphereGeometry(radius" not in SRC, "禁止逐节点按 radius 建球体几何"


def test_single_unit_ring_geometry():
    assert SRC.count("new THREE.RingGeometry(") == 1, "光环几何必须全页只建一次（共享单位环）"
    assert "new THREE.RingGeometry(1.4, 1.6, 32)" in SRC
    assert "new THREE.RingGeometry(radius" not in SRC


def test_shared_materials_per_group():
    assert SRC.count("GROUP_COLORS.map(") >= 2, "球体与光环材质须按阵营各建一份（GROUP_COLORS.map）"
    assert "sphereMats[node.group]" in SRC and "ringMats[node.group]" in SRC


def test_scaled_meshes():
    assert "mesh.scale.setScalar(radius)" in SRC
    assert "ring.scale.setScalar(radius)" in SRC


def test_build_is_chunked_across_frames():
    assert "const BATCH = 6;" in SRC
    assert "requestAnimationFrame(resolve)" in SRC
    assert SRC.count("await nextFrame()") >= 3, "节点/建边/首帧之间必须各有让帧点"
    # 分片构建必须发生在 load 的 init 内（buildScene 自执行）
    assert "(async function buildScene()" in SRC


def test_selection_clones_shared_material():
    """共享材质下选中态必须克隆，否则同阵营节点会一起高亮。"""
    assert "mesh.material = mesh.material.clone()" in SRC
    assert "mesh.userData.ownMat = true" in SRC
