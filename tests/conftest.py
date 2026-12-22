"""pytest 全局配置：sys.path 设置 + 公共 fixtures。

将 scripts/ 加入 sys.path，使 `utils` 包与 `B_人物` 命名空间包可被 import。
"""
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
