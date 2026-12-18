"""W1472 部署冒烟重建守卫。

**背景**：坑表 data-trust L19 的纪律「凡改数据装载层 / fetch 链路的批次，收尾必跑部署态冒烟」
原锚 `scripts/_deploy_smoke.js` 随 W735 归档 ⇒ 纪律无现役承接（W1471 全量锚点核验发现）。
本批重建为 `scripts/deploy_smoke.js`（按 W1002 三档归位 ③ 转正：去 `_` 前缀 + docstring + 本守卫）。

**相比原件的改进**：① 自带 Node 内置静态服务（原件要求手工先起 `python -m http.server`）；
② `--pages` 可指范围；③ `--base` 可打外部站点。
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPT = ROOT / "scripts" / "deploy_smoke.js"
SITE = ROOT / "site"


def test_deploy_smoke_exists_and_is_promoted():
    """脚本存在且已转正（不在 `_` 前缀·按 W1002 三档归位 ③）。"""
    assert SCRIPT.is_file(), "部署冒烟脚本缺失（data-trust L19 纪律无承接·W1471 发现的真缺口）"
    assert not SCRIPT.name.startswith("_"), "应转正为非 `_` 前缀（跨批复用脚本）"
    src = SCRIPT.read_text(encoding="utf-8")
    assert "W1472" in src, "缺重建血缘注释（应写明原件位置与归档批次）"
    assert "archive/scripts/batches/misc/_deploy_smoke.js" in src, "未指明原件路径"


def test_deploy_smoke_starts_its_own_server():
    """必须自带静态服务——原件要求手工前置 `python -m http.server`，忘了就全红。"""
    src = SCRIPT.read_text(encoding="utf-8")
    assert "http.createServer" in src, "未用 Node 内置 http 起服务"
    assert re.search(r"listen\(0,\s*'127\.0\.0\.1'", src), "未监听随机端口（127.0.0.1）"
    assert "--base" in src, "缺 --base（打外部站点）"
    assert "--pages" in src, "缺 --pages（收尾链只跑受影响面）"


def test_deploy_smoke_avoids_chromium_unsafe_ports():
    """随机端口必须避开 Chromium 禁用端口（net::ERR_UNSAFE_PORT·W1506 实证 5061）。"""
    src = SCRIPT.read_text(encoding="utf-8")
    assert "UNSAFE_PORTS" in src and "ERR_UNSAFE_PORT" in src, "缺不安全端口避让说明/常量"
    assert "5061" in src, "禁用端口表缺 5061（W1506 实证命中端口）"
    assert re.search(r"UNSAFE_PORTS\.has\(port\)", src), "未在 listen 回调里对端口做避让判定"


def test_deploy_smoke_default_pages_all_exist():
    """默认抽样面的每一页必须在 site/ 下实存——清单漂移会让冒烟假红或漏面。"""
    src = SCRIPT.read_text(encoding="utf-8")
    m = re.search(r"const DEFAULT_PAGES = \[(.*?)\];", src, re.S)
    assert m, "未找到 DEFAULT_PAGES 清单"
    pages = re.findall(r"'([^']+)'", m.group(1))
    assert len(pages) >= 6, "默认抽样面少于 6 页（原件口径）"
    missing = [p for p in pages if not (SITE / p).is_file()]
    assert not missing, "默认抽样页不存在：%s" % missing


def test_deploy_smoke_exit_codes_are_three_way():
    """退出码须三态：0 通过 / 1 有页失败 / 2 环境问题。

    区分环境问题是关键——原件把「playwright 不可用」也报成页失败，会误导成页面缺陷。
    """
    src = SCRIPT.read_text(encoding="utf-8")
    assert "process.exit(2)" in src, "缺环境问题退出码（应区分 2 与页面失败）"
    assert "process.exit(fail ? 1 : 0)" in src, "缺 0/1 二态退出"
    assert "环境问题" in src, "缺「环境问题」提示文案（防把环境故障读成页面缺陷）"


def test_deploy_smoke_runs_on_one_page():
    """端到端：单页冒烟必须可跑通（用仓内最稳的 data/chapter-stats.html）。"""
    node = subprocess.run(["node", "--check", str(SCRIPT)], capture_output=True, text=True)
    assert node.returncode == 0, "语法错误：%s" % node.stderr[:200]
    r = subprocess.run(["node", str(SCRIPT), "--pages", "data/chapter-stats.html"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=180,
                       encoding="utf-8", errors="replace")
    assert r.returncode in (0, 2), "单页冒烟异常退出 %d：%s" % (r.returncode, (r.stdout or r.stderr)[-300:])
    if r.returncode == 2:
        # 环境问题（CI 无 playwright）不算失败
        assert "环境问题" in (r.stdout + r.stderr), "退出码 2 但无环境问题说明"
