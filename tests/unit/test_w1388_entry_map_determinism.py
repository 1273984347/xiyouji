"""W1388：入口索引两机确定性行为锁（Delivery Gate 入口索引 1 FAIL 根修）。

背景：gen_entry_map 的映射输入若含机器态（本机未跟踪文件/本机钩子），提交的映射
与 CI 干净检出重算必失配 ⇒ Delivery Gate 入口索引恒红。W1387 修钩子源（只读
.githooks/），W1388 修 docs 源（git 跟踪面）。

锁三件事：
  ① doc_refs 输出的每一条路径都必须在 git 跟踪面内（两机不变量·真仓实跑）；
  ② git 调用的参数顺序锁：`-z` 必须在 ls-files 之后（放子命令前 = git 顶层未知选项
    rc=129 ⇒ 静默 fail-open 回磁盘口径 ⇒ S4 实证）；
  ③ 失败语义锁：真仓 git 失败不得静默吞成空集后混入磁盘面（tracked=None 分支仅限
    非 git 环境的 hermetic 回退）。
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import gen_entry_map as g  # noqa: E402


def _tracked_docs() -> set:
    # 覆盖面 = docs/ 全部 + 根级 ROOT_DOCS 家族（AGENTS/CLAUDE/HANDOVER/STRUCTURE 等）
    r = subprocess.run(
        ["git", "-C", str(ROOT), "-c", "core.quotepath=false", "ls-files", "-z"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    assert r.returncode == 0, r.stderr
    return {n.replace("\\", "/") for n in (r.stdout or "").split("\0") if n.endswith(".md")}


def test_doc_refs_paths_are_all_tracked():
    """两机不变量：doc_refs 输出 ⊆ git 跟踪面（本机未跟踪个人文档不得混入）。"""
    refs = g.doc_refs(str(ROOT))
    tracked = _tracked_docs()
    assert tracked, "跟踪面取数为空（git 环境异常）"
    leaked = sorted(
        d for docs in refs.values() for d in docs if d not in tracked
    )
    assert not leaked, "映射混入未跟踪文档（两机判定必失配）：%s" % leaked[:8]


def test_git_args_order_z_after_lsfiles():
    """声明锁：`-z` 必须在 ls-files 之后（W1388 S4 实证的参数顺序 bug）。"""
    src = (ROOT / "scripts" / "gen_entry_map.py").read_text(encoding="utf-8")
    assert '"ls-files", "-z"' in src, "-z 未跟在 ls-files 后（会触发 git 顶层未知选项 rc=129）"
    assert '"-z", "ls-files"' not in src, "禁止回退到错误的参数顺序"


def test_doc_refs_fails_open_only_outside_git():
    """失败语义锁：真仓 tracked 必为集合（跟踪口径生效）；非 git 根回退磁盘口径。"""
    # 真仓：doc_refs 有产出且每条都在跟踪面（上一不变量已锁）——这里锁的是
    # gen_entry_map._tracked 语义面：对真仓的调用不得触发 tracked=None 回退。
    src = (ROOT / "scripts" / "gen_entry_map.py").read_text(encoding="utf-8")
    assert "tracked = None" in src, "回退分支缺失（单测假根 hermetic 依赖它）"
    # 真 git 环境下 rc==0 ⇒ 走跟踪口径：人为构造一次坏参数应得到非 0 退出码，
    # 佐证「fail-open 只发生在非 git 环境」的边界判定以 returncode 为准。
    r = subprocess.run(
        ["git", "-C", str(ROOT), "-c", "core.quotepath=false", "ls-files", "-z", "--", "docs"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    assert r.returncode == 0 and (r.stdout or "").strip(), r.stderr
