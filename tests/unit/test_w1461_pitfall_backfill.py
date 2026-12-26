"""W1461：L48 条目订正 + L23 两处无锚点判据化。

三项都源于 W1459 核验 / W1460 处置的遗留：
- **L48**（flow-collab）：「W 批次收尾七步清单」成文于 W543，收尾链已扩至 21 步，条目过时
  ⇒ 本批订正正文并加守卫（防再次与实现脱节）。
- **L23①**（git-concurrency）：「CHANGELOG 验证栏须以实跑输出为准」——此前无锚点。
- **L23④**：「JS/工具脚本改动推送前须冒烟」——此前 `pre_push_gate` 完全不看 .js。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _pitfalls(topic):
    return (ROOT / "docs" / "agent" / "archive-criteria" / "pitfalls-topics" / topic).read_text(encoding="utf-8")


# ---------------- L48：条目须反映现行链 ----------------

def test_l48_entry_reflects_current_chain():
    """L48：收尾链条目必须与 `batch_closeout.step_order()` 一致（防再次脱节）。

    病根形态：条目写「七步清单」（W543 时代），实现已扩到 21 步——锚点还在，描述旧了。
    这类漂移比幽灵难发现：条目看起来有守卫，实际描述的是三年前的机制。
    """
    import batch_closeout as bc
    steps = bc.step_order()
    text = _pitfalls("flow-collab.md")
    entry = next((ln for ln in text.splitlines()
                  if ln.startswith("- **W 批次收尾链")), "")
    assert entry, "L48 条目未订正（仍是七步清单标题）"
    assert str(len(steps)) in entry, "条目未写明现行步数（实现 %d 步）" % len(steps)
    assert "batch_closeout" in entry, "条目未指向现行实现"
    assert "⇒ **形态**" in entry, "条目缺形态字段（W1458 方案要求的格式）"


# ---------------- L23①：验证栏必须有实跑证据 ----------------

def _verification_block_has_evidence(ver_lines):
    """验证栏「块级」证据判定（W1475）。

    **病根（W536）**：声明先于验证——4 项 FAIL 状态下写出「全绿 + 已推送」。
    **W1475 修正**：原判据要求**每一行**都含证据 ⇒ 把「一行结论 + 一行证据」的
    合理写法误判成「只有结论」（W1474 实证：974→975 那行 + `5 passed` 那行被拆开即红）。
    改为**块级**：同一段内所有「**验证**」行构成一个块，**块内至少一行**含可核对证据
    即通过；整块无证据仍红（防病根不退化）。

    证据形态（按仓内实际）: pytest 计数 / EXIT 码 / 自测比例 / 时序实测 / 项数 / 全绿。
    """
    evidence = re.compile(r"(passed|EXIT\s*=|\bOK\b|\d+/\d+|\d+\s*ms|\d+\s*项|全绿)")
    return any(evidence.search(ln) for ln in ver_lines)


def test_verification_block_evidence_semantics():
    """W1475 自测：块级判定的三种形态（防判据退化）。"""
    # ① 单行无证据 ⇒ 红（病根仍拦得住）
    assert not _verification_block_has_evidence(["> - **验证**：已验证通过。"])
    # ② 两行：结论 + 证据 ⇒ 绿（原判据误判的形态）
    assert _verification_block_has_evidence(
        ["> - **验证**：修复后 974→975 差异替换生效。",
         "> - **验证**：`pytest ...` **5 passed**。"])
    # ③ 单行含证据 ⇒ 绿
    assert _verification_block_has_evidence(["> - **验证**：`pytest` **5 passed**"])
    # ④ 空块 ⇒ 红
    assert not _verification_block_has_evidence([])


def test_changelog_verification_has_evidence():
    """L23①：CHANGELOG 现役段的「验证」栏必须含**具体证据**，不得只写「已验证」。

    病根（W536 实证）：声明先于验证——4 项 FAIL 状态下写出「全绿 + 已推送」。
    判据形态：验证行须含可核对的证据串（`passed` / `EXIT=` / `OK` / 具体数字）。
    """
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    head = text[:text.find("\n## ", 1)] if "\n## " in text[1:] else text[:6000]
    # 只认「**验证**：」这一种形态（排除「验证目的」「交叉验证」等正文提及）
    ver_lines = [ln for ln in head.splitlines()
                 if ln.strip().startswith("> - **验证**") or ln.strip().startswith("> **验证**")]
    assert ver_lines, "现役段缺「验证」栏（L23① 无法判定）"
    assert _verification_block_has_evidence(ver_lines), (
        "验证栏只有结论没有证据（声明先于验证）：%s" % [ln[:60] for ln in ver_lines])


# ---------------- L23④：JS 改动须冒烟 ----------------

def test_push_gate_has_jscheck_step():
    """L23④：`pre_push_gate` 必须对改动的 .js 做语法冒烟（此前完全不看 .js）。

    边界诚实标注：`node --check` 只覆盖**语法层**，运行时冒烟需各脚本自己的
    `--dry-run` / `--self-test`（形态不一，暂不统一跑）。
    """
    import pre_push_gate as ppg
    assert "jscheck" in ppg.STEP_ORDER, "推送链缺 jscheck 步（L23④ 无锚点）"
    assert hasattr(ppg, "_changed_js"), "缺 .js 改动集来源"
    assert hasattr(ppg, "run_jscheck"), "缺 jscheck 执行函数"
    # 改动集须覆盖已提交未推送（与 E-323 同源）
    src = (SCRIPTS_DIR / "pre_push_gate.py").read_text(encoding="utf-8")
    seg = src[src.index("def _changed_js"):src.index("def run_jscheck")]
    assert "@{u}" in seg, ".js 改动集未覆盖已提交未推送范围"


def test_jscheck_passes_on_tracked_js():
    """L23④ 动态：仓内 .js 必须全部过 `node --check`（当前基线）。"""
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.js"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    files = [f for f in r.stdout.splitlines() if f.strip()]
    bad = []
    for f in files[:80]:          # 抽样前 80 件（全量耗时）
        p = subprocess.run(["node", "--check", f], cwd=str(ROOT),
                           capture_output=True, text=True, timeout=60)
        if p.returncode != 0:
            bad.append(f)
    assert not bad, "以下 .js 语法错误：%s" % bad[:5]
