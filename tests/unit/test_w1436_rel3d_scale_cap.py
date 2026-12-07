"""W1436 3D 页加固判据：数据规模上限 + 首帧埋点在位（zh 与 EN 双页同判）。

背景：W1435 把 character-relationship-3d 的首帧成本压到预算内，但首帧成本随
节点数（球体/光环/标签纹理）与边数线性增长；若无人设上限，后续加几个角色节点
就可能把 TBT 顶回 900ms。本判据只做三件事：

① 规模上限：nodes ≤ 33 / links ≤ 48（现状 22/32 的 1.5 倍，留出合理扩写余量，
   同时把首帧成本锁在同量级）；超限须先复测 Lighthouse TBT 再改本判据。
② 埋点在位：zh 与 EN 双页都必须保留 rel3d-init-start / rel3d-init-built /
   rel3d-first-frame 三个 mark 与 window.__rel3dPerf（第 43 槽报告回读）。
③ 分片在位：双页都必须有 buildScene 分片构建（W1435 修法不得只落 zh 页）。

计数口径（W1436 对抗审查修正）：zh 页为多行展开格式、EN 页为单行紧凑格式，
统一按「id 紧跟 name」「source 紧跟 target」的结构判据计数，两种格式同匹配。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGES = [
    ROOT / "site" / "data" / "character-relationship-3d.html",
    ROOT / "site" / "en" / "character-relationship-3d.html",
]

NODE_CAP = 33
LINK_CAP = 48

NODE_RE = re.compile(r"id:\s*\d+,\s*\n?\s*name:")
LINK_RE = re.compile(r"source:\s*\d+,\s*\n?\s*target:\s*\d+,")


def _blocks(src: str):
    nodes = src[src.index("nodes: ["):src.index("links: [")]
    links = src[src.index("links: ["):]
    return nodes, links


def test_node_count_within_cap():
    for page in PAGES:
        src = page.read_text(encoding="utf-8")
        nodes, _ = _blocks(src)
        n = len(NODE_RE.findall(nodes))
        assert n > 0, "%s nodes 解析失败（数据格式变更？）" % page.name
        assert n <= NODE_CAP, "%s 节点数 %d 超上限 %d——首帧成本随节点线性增长，扩写前先复测 TBT" % (page.name, n, NODE_CAP)


def test_link_count_within_cap():
    for page in PAGES:
        src = page.read_text(encoding="utf-8")
        _, links = _blocks(src)
        n = len(LINK_RE.findall(links))
        assert n > 0, "%s links 解析失败（数据格式变更？）" % page.name
        assert n <= LINK_CAP, "%s 边数 %d 超上限 %d——扩写前先复测 TBT" % (page.name, n, LINK_CAP)


def test_first_frame_marks_present():
    for page in PAGES:
        src = page.read_text(encoding="utf-8")
        for mark in ("rel3d-init-start", "rel3d-init-built", "rel3d-first-frame"):
            assert 'performance.mark("%s")' % mark in src, "%s 缺首帧埋点 mark：%s" % (page.name, mark)
        assert "window.__rel3dPerf = {" in src
        assert "firstFrameMs:" in src and "initMs:" in src


def test_chunked_build_present():
    for page in PAGES:
        src = page.read_text(encoding="utf-8")
        assert "(async function buildScene()" in src, "%s 缺分片构建（W1435 修法未落到该页）" % page.name
        assert "const BATCH = 6;" in src


def test_probe_reads_rel3d_perf():
    """第 43 槽必须回读埋点并写入报告（否则埋点等于没埋）。"""
    gate = (ROOT / "scripts" / "check_chart_values.js").read_text(encoding="utf-8")
    assert "rel3dPerf: window.__rel3dPerf || null" in gate
    assert "rel3dPerf: (payload && payload.rel3dPerf) || null" in gate
    assert "rel3dPerf: p.rel3dPerf || null" in gate, "报告投影缺 rel3dPerf（声明已写入报告必须落地）"
    assert "3D 首帧埋点" in gate
