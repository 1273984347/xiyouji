"""pytest 全局配置：sys.path 设置 + 公共 fixtures。

将 scripts/ 加入 sys.path，使 `utils` 包与 `B_人物` 命名空间包可被 import。
"""
import os
import sys
from pathlib import Path

# 将 scripts/ 加入 sys.path（character_nlp.py 内部 `from utils.text_loader import ...` 依赖此设置）
import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# W1526 ②（pytest xdist 两档分跑）：「写真仓/跑真仓子进程」的集成测试在并行 workers
# 下互相踩踏（实测：真仓 main() 测试的 rc 被 concurrent 写面打翻）。分档判据——
# 并行档 = `-m "not serial_repo"`（纯 tmp/只读·可任意并发），串行档 = `-m serial_repo`
# （本清单模块·独占跑）。判据等价性 = 两档合集 == 原单档全集。清单外新写真仓测试入此列。
REAL_REPO_TEST_MODULES = frozenset({
    "test_w1102_batch_closeout",     # 裸 main()（真 _status_paths/_changed_py_files）
    "test_w1114_version_surface",    # main() + version_surface 真面
    "test_w1391_tool_batch",         # main() resume + real-gate 两例
    "test_w1232_gates",              # gen_rss 子进程冒烟（真仓读面）
    "test_w1215_count_markers",      # 真 stats.json/坑表计数读取
    "test_ledger_first_hash",        # ledger_backfill 真仓提交索引读取
    "test_w1525_ledger_slide",       # cmd_append_claim 真仓路径语义
})


def pytest_collection_modifyitems(config, items):
    """按模块清单自动打 serial_repo 标记（xdist 两档分跑的选档依据）。"""
    for item in items:
        if Path(str(item.fspath)).stem in REAL_REPO_TEST_MODULES:
            item.add_marker(pytest.mark.serial_repo)


# ---------------------------------------------------------------- 单测写盘哨（W1596·E-340）
# 「裸 main 测试写真仓产物面」第三现（W1525 → W1526 → W1596）转机器检查：会话首尾比对仓库面，
# 泄漏即红。判据实现见 tests/_repo_leak_sentinel.py；只在控制器进程判（xdist worker 不判）。
_TESTS_DIR = str(Path(__file__).resolve().parent)
if _TESTS_DIR not in sys.path:
    sys.path.append(_TESTS_DIR)     # 置尾：不抢占 scripts/ 的同名模块解析

import _repo_leak_sentinel as _leak  # noqa: E402

_LEAK_BEFORE = None


def _leak_debug(msg):
    """诊断行（LEAK_SENTINEL_DEBUG=1 时输出到 stderr·供排查哨为何未判/未启用）。"""
    if os.environ.get("LEAK_SENTINEL_DEBUG"):
        print("[leak-sentinel] " + msg, file=sys.stderr)


def pytest_sessionstart(session):
    global _LEAK_BEFORE
    is_worker = bool(getattr(session.config, "workerinput", None))
    if is_worker:
        return                      # xdist worker：判据只在控制器（worker 间并发会互相假阳）
    _LEAK_BEFORE = _leak.snapshot()
    _leak_debug("sessionstart: before=%s" % ("disabled" if _LEAK_BEFORE is None else len(_LEAK_BEFORE)))


def pytest_sessionfinish(session, exitstatus):
    if getattr(session.config, "workerinput", None) or _LEAK_BEFORE is None:
        return
    leaks, new_status = _leak.verdict(_LEAK_BEFORE, _leak.snapshot(), exitstatus)
    _leak_debug("sessionfinish: leaks=%d exitstatus=%s->%s" % (len(leaks), exitstatus, new_status))
    if leaks:
        print(_leak.banner(leaks))
        session.exitstatus = new_status


@pytest.fixture
def sample_text():
    """含人物名 + 标准引语 + 倒装引语的测试文本。

    使用 \u201c / \u201d（中文左右双引号）匹配 character_nlp.py 的引语正则。
    """
    return (
        "第一回 灵根育孕源流出。\n"
        "那猴王在山中游玩，忽见行者走来。\n"
        "孙悟空道：\u201c俺老孙去也！\u201d\n"
        "八戒笑道：\u201c师父，我饿了。\u201d\n"
        "\u201c大师兄，等等我！\u201d猪八戒喊道。\n"
    )


@pytest.fixture
def sample_chapters():
    """两回测试文本：[(num, title, text), ...]。

    - 第 1 回：仅孙悟空（猴王/孙悟空别名）
    - 第 2 回：孙悟空 + 猪八戒 + 沙僧（用于共现与统计测试）
    """
    return [
        (1, "第一回 灵根育孕源流出", "那猴王孙悟空在花果山游玩。"),
        (2, "第二回 悟彻菩提真妙理", "行者孙悟空与八戒同行。沙僧挑担。"),
    ]
