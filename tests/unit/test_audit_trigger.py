"""W1003 单元测试·check_audit_trigger.py（对抗式审查触发器）。

背景：W1000 建器时台账 W1000 行 touches 声明过本文件但**从未创建**（声明与实物不符，W1002 审查 B-02）。
本批补齐，并把 B1/B2 两条判据缺陷钉成回归：
  · B1（字样≠事件）：末行只提泛词「对抗式审查」不得重置计数（旧实现会静默漏警）；
  · B2（max 而非文件序）：末尾补登记的低号 token 行不得把 last 拉低（旧实现按文件序取末条）。

运行：py -m pytest tests/unit/test_audit_trigger.py -v
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_audit_trigger as cat  # noqa: E402

TOKEN = cat.TOKEN


def ledger(token_at=None, start=1001, upto=1021, extra=()):
    """token 只写在**状态列**（第 5 格）——W1004 起的位置判定。"""
    rows = []
    for w in range(start, upto + 1):
        status = "已收官（对抗审查已派发·subagent 派发）" if w == token_at else "已收官"
        rows.append("| W%d | 常规批 | a | b | %s | s | x |" % (w, status))
    rows.extend(extra)
    return "\n".join(rows)


def test_threshold_triggers_at_20():
    ok, lines = cat.evaluate(ledger(token_at=1000, start=1000))          # gap 21
    assert ok and lines[0].startswith("⚠")
    ok20, _ = cat.evaluate(ledger(token_at=1000, start=1000, upto=1020))  # gap 20（边界含）
    assert ok20 is True


def test_under_threshold_silent():
    ok, lines = cat.evaluate(ledger(token_at=1000, start=1000, upto=1005))
    assert ok is False and any("未触发" in x for x in lines)


def test_empty_ledger_fail_closed():
    ok, _ = cat.evaluate("")
    assert ok is True


def test_prose_mention_not_counted():
    ok, _ = cat.evaluate("散文里提 %s 但不是台账行\n| W1005 | 常规批 | a | b | 已收官 | s | x |" % TOKEN)
    assert ok is True


def test_b1_generic_word_does_not_reset_clock():
    """B1 回归：41 批未派发 + 末行只提泛词 → 仍触发，且给出「疑似未打标」提示。"""
    text = ledger(upto=1040, extra=["| W1041 | 修 W998 遗留问题 | a | b | 已收官（对抗式审查修复批·未打 token） | s | q |"])
    ok, lines = cat.evaluate(text)
    assert ok is True
    assert any("疑似未打标" in x for x in lines)


def test_b2_backfilled_lower_row_does_not_shift_last():
    """B2 回归：末尾补登记低号 token 行 → last 取 max（W1000），gap 报 24 而非 28。"""
    text = ledger(token_at=1000, start=1000, upto=1024,
                  extra=["| W996 | 补登记（欠账补齐） | a | b | 已收官（%s） | s | z |" % TOKEN])
    ok, lines = cat.evaluate(text)
    assert ok is True
    assert any("W1000" in x and "24 批" in x for x in lines), lines


def test_same_batch_no_trigger():
    ok, _ = cat.evaluate("| W1005 | 常规批 | a | b | 已收官（%s） | s | x |" % TOKEN)
    assert ok is False


def test_token_in_topic_cell_does_not_count():
    """W1004 自伤回归：主题/摘要列写 token（如台账行描述本机制）不得判为一次派发。"""
    ok, _ = cat.evaluate("| W1005 | 触发器改认事件 token「%s」 | a | b | 已收官 | s | x |" % TOKEN)
    assert ok is True


def test_archive_ledger_token_counts():
    """I2 回归（W1008）：审查行被行窗归档后，判据仍要从归档台账认得它——不得退化成「从未审查」。"""
    ok, lines = cat.evaluate("| W1005 | 常规批 | a | b | 已收官 | s | x |",
                             archive_text="| W990 | 常规批 | a | b | 已收官（%s） | s | y |" % TOKEN)
    assert ok is False, lines
    assert any("W990" in x and "未触发" in x for x in lines), lines


def test_self_test_cli_passes():
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "check_audit_trigger.py"), "--self-test"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr


# ---------------------------------------------------------------------------
# W1514：模板校准戳门禁 + --emit-prompt 动态上下文
# ---------------------------------------------------------------------------


def test_template_calibration_parse_and_thresholds():
    tpl = "> **上次校准：W1000**\n"
    assert cat.parse_template_calibration(tpl) == 1000
    assert cat.parse_template_calibration("没有戳") is None

    trig, hard, _ = cat.calibration_evaluate(
        ledger(token_at=1000, start=1000, upto=1019), "", tpl)
    assert trig is False and hard is False

    trig, hard, lines = cat.calibration_evaluate(
        ledger(token_at=1000, start=1000, upto=1020), "", tpl)
    assert trig is True and hard is False
    assert any("校准滞后" in x and "20 批" in x for x in lines), lines

    trig, hard, _ = cat.calibration_evaluate(
        ledger(token_at=1000, start=1000, upto=1040), "", tpl)
    assert trig is True and hard is True


def test_template_calibration_missing_is_warn_fail_closed_not_hard():
    trig, hard, lines = cat.calibration_evaluate(
        ledger(token_at=1000, upto=1005, start=1000), "", "")
    assert trig is True and hard is False
    assert any("缺失" in x for x in lines), lines


def test_template_calibration_audit_after_calibration_warns_unrefreshed():
    """审查批已回写（token max > 校准戳）→ 即使批次差 <20 也 WARN 提醒刷新戳。"""
    text = ledger(start=1001, upto=1015,
                  extra=["| W1005 | 常规批 | a | b | 已收官（%s） | s | x |" % TOKEN])
    trig, hard, lines = cat.calibration_evaluate(text, "", "上次校准：W1002")
    assert trig is True and hard is False
    assert any("未随审查回写" in x for x in lines), lines


def test_build_prompt_fills_scope_claims_and_changed_files():
    template = "SCOPE\n{{AUDIT_SCOPE}}\nCLAIMS\n{{BATCH_CLAIMS}}\nCHANGED\n{{CHANGED_SCOPE}}\n"
    text = ledger(token_at=1000, start=1000, upto=1002)
    text += "\n| W1003 | 在途派发批 | a | b | 在途（认领·未收官） | s | scripts/new_tool.py |"
    changelog = (
        "### W1001（2026-01-01）：批次一\n\n> - **来源**：x\n> - **文件**：scripts/a.py、tests/a.py\n\n"
        "### W1002（2026-01-02）：批次二\n\n> - **文件**：scripts/b.py\n"
    )
    out = cat.build_prompt(template, text, "", changelog,
                           {"gate_count": 84, "pytest_collected": 2537})
    assert "{{" not in out
    assert "当前台账 max W：W1003" in out
    assert "上次对抗审查：W1000" in out
    assert "- W1001：批次一" in out and "- W1002：批次二" in out
    assert "scripts/a.py" in out and "scripts/b.py" in out and "scripts/new_tool.py" in out
    assert "门禁槽 84" in out and "pytest 收集 2537" in out
    assert "在途/派发批：W1003" in out


def test_build_prompt_rejects_template_without_placeholders():
    with pytest.raises(ValueError):
        cat.build_prompt("无占位符", ledger(token_at=1000, start=1000, upto=1002))


def test_build_prompt_is_single_pass_claims_keep_literal_placeholders():
    """W1514 CI 回归：声明正文里提及占位符字面量不得被二次替换（单轮 sub）。"""
    template = "{{AUDIT_SCOPE}}\n{{BATCH_CLAIMS}}\n{{CHANGED_SCOPE}}"
    text = ledger(token_at=1000, start=1000, upto=1001)
    changelog = (
        "### W1001（2026-01-01）：批次一\n\n"
        "> - **说明**：模板占位符 {{AUDIT_SCOPE}} 与 {{CHANGED_SCOPE}}\n"
        "> - **文件**：a.py\n"
    )
    out = cat.build_prompt(template, text, "", changelog)
    assert "模板占位符 {{AUDIT_SCOPE}} 与 {{CHANGED_SCOPE}}" in out
    assert "当前台账 max W" in out


def test_emit_prompt_cli_real_repo():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "check_audit_trigger.py"), "--emit-prompt"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "{{" not in r.stdout
    assert "当前台账 max W" in r.stdout
    assert "生成来源：scripts/check_audit_trigger.py --emit-prompt" in r.stdout


# ---------------------------------------------------------------------------
# W1516：角色模板同族机械化（校准戳 + --emit-role-prompt）
# ---------------------------------------------------------------------------


def test_build_role_prompt_closeout_fills_batch_and_paths():
    text = ledger(token_at=1000, start=1000, upto=1002)
    text += "\n| W1003 | 在途派发批 | a | b | 在途（认领·未收官） | s | docs/a.md · scripts/x.py |"
    tpl = "批 {{BATCH_W}} spec {{SPEC_PATH}} cascade {{CASCADE_FILES}}\n{{PIPELINE_CONTEXT}}"
    out = cat.build_role_prompt("closeout", tpl, text)
    assert "{{" not in out
    assert "W1003" in out and "_w1003_spec.json" in out and "_w1003_cascade_files.txt" in out


def test_build_role_prompt_reconcile_injects_context_and_targets():
    text = ledger(token_at=1000, start=1000, upto=1002)
    text += "\n| W1003 | 在途派发批 | a | b | 在途（认领·未收官） | s | x |"
    out = cat.build_role_prompt(
        "reconcile", "{{RECONCILE_CONTEXT}}\n{{RECONCILE_TARGETS}}", text, targets="BL-1 原文")
    assert "{{" not in out
    assert "在途批次：W1003" in out and "BL-1 原文" in out


def test_build_role_prompt_text_audit_auto_picks_inflight_docs():
    text = ledger(token_at=1000, start=1000, upto=1002)
    text += "\n| W1003 | 在途派发批 | a | b | 在途（认领·未收官） | s | docs/a.md · scripts/x.py |"
    out = cat.build_role_prompt("text-audit", "{{TEXT_AUDIT_CONTEXT}}\n{{TARGET_FILES}}", text)
    assert "docs/a.md" in out and "scripts/x.py" not in out
    assert cat.build_role_prompt("text-audit", "{{TARGET_FILES}}", text, files="docs/b.md") == "docs/b.md"


def test_build_role_prompt_rejects_unknown_placeholder_and_role():
    with pytest.raises(ValueError):
        cat.build_role_prompt("closeout", "{{UNKNOWN}}", ledger(token_at=1000, start=1000, upto=1002))
    with pytest.raises(ValueError):
        cat.build_role_prompt("other", "x", "")


def test_all_role_templates_have_calibration_stamp():
    root = Path(__file__).resolve().parent.parent.parent
    for rel in (cat.TEMPLATE_REL,) + tuple(cat.ROLE_TEMPLATES.values()):
        text = (root / rel).read_text(encoding="utf-8")
        assert cat.parse_template_calibration(text) is not None, rel


def test_emit_role_prompt_cli_real_repo():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "check_audit_trigger.py"),
                        "--emit-role-prompt", "closeout"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "{{" not in r.stdout
    assert "scripts/output/_w" in r.stdout
    assert "级联清单" in r.stdout
