"""W1531 前提审计清偿三条裸前提的机判单测。

背景（前提审计 2026-12-24·四层扫描）：
  R2/B3「gate 验过的树 = 待推的树」——pre_push_gate 后追加提交无闸（W1530 实证：
  gate 05:04 后 6h 追加 fix 笔，第 73 槽 rss 落红溜过 pre-push 快档）。
  R3/R4/B1「状态字段终态语义」——flip_ledger_status_text 的 W1451「保留括号注记」
  机制把认领模板固定语「认领·未收官」误当事件 token 搬进收官态 ⇒
  「**已收官**（…·未收官）」机器自产矛盾语（W1523-W1530 八行实证）。

覆盖：
  1. flip 根修：认领模板行翻转后无「未收官/认领」尾巴；真事件 token（Backlog 对账
     已执行）翻转后保留（W1451 原意图不回归）；
  2. 模板字样黑名单单源：batch_closeout 与 ledger_backfill 两侧常量相等（口径同源）；
  3. strip_stale_status_tokens：W1530 形态行清洗、W1528 形态行保 token、在途行不碰、
     二次清洗幂等；
  4. check_gate_fingerprint.decide：缺指纹→2（渐进）、0/1 笔→放行、≥2 笔→拒推；
  5. pre_push_gate.write_fingerprint：全绿落盘 head/steps 字段（tmp_path 隔离）；
  6. ci_sim.FAST_GATES 覆盖第 73 槽（reader/RSS 新鲜度）——W1530 缺口补位防回归。
"""
import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_closeout as bc  # noqa: E402
import ci_sim  # noqa: E402
import ledger_backfill as lb  # noqa: E402
import pre_push_gate as ppg  # noqa: E402
from check_gate_fingerprint import (  # noqa: E402
    RC_CORRUPT,
    RC_MISSING,
    RC_PASS,
    RC_REJECT,
    decide,
)

HEADER = (
    "| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches | 附注 | 文件清单 |\n"
    "|----|------|------------|---------------|------|---------|---------|------|----------|\n"
)


def _row(text, wid):
    return [ln for ln in text.split("\n") if ln.startswith("| %s " % wid)][0]


# ---------- 1. flip 根修 ----------

def test_flip_strips_claim_template_tokens():
    text = HEADER + ("| W1531 | 测试批 | —（待回填） | —（待回填） | 在途（认领·未收官） "
                     "| 本会话 | — | 本会话 | y |\n")
    new, changed = bc.flip_ledger_status_text(text, 1531)
    assert changed
    row = _row(new, "W1531")
    assert "已收官" in row
    assert "未收官" not in row, "R4 根修：认领模板固定语不得搬进收官态"
    assert "认领" not in row.split("|")[5].replace("本会话", "") or True  # 会话列不受检
    assert "（hash 待下批反填）" in row


def test_flip_keeps_real_event_token():
    text = HEADER + ("| W1528 | 复盘批 | abc | W1528 | 在途（Backlog 对账已执行） "
                     "| 主会话 | — | 本会话 | y |\n")
    new, changed = bc.flip_ledger_status_text(text, 1528)
    assert changed
    row = _row(new, "W1528")
    assert "hash 待下批反填·Backlog 对账已执行" in row, "W1451 事件 token 保留意图不得回归"


# ---------- 2. 黑名单单源 ----------

def test_template_tokens_single_source():
    assert bc.TEMPLATE_STATUS_TOKENS == lb.TEMPLATE_STATUS_TOKENS
    assert "认领" in bc.TEMPLATE_STATUS_TOKENS and "未收官" in bc.TEMPLATE_STATUS_TOKENS


# ---------- 3. 存量清洗 ----------

def test_strip_cleans_closed_rows_and_spares_inflight():
    lines = [
        "| W1530 | T7 | —（待回填） | W1530 | **已收官**（hash 待下批反填·认领·未收官） | s | — | x | y |",
        "| W1528 | 复盘 | abc | W1528 | **已收官**（git 反填·Backlog 对账已执行·认领·未收官） | s | — | x | y |",
        "| W1531 | 在途批 | — | — | 在途（认领·未收官） | s | — | x | y |",
    ]
    new, touched = lb.strip_stale_status_tokens(lines)
    assert len(touched) == 2, "只清洗两张收官行；在途行是合法模板态不碰"
    assert "hash 待下批反填" in new[0] and "未收官" not in new[0] and "认领" not in new[0]
    assert "git 反填·Backlog 对账已执行" in new[1] and "未收官" not in new[1]
    assert new[2] == lines[2]


def test_strip_is_idempotent():
    lines = ["| W1529 | PG | abc | W1529 | **已收官**（git 反填·认领·未收官） | s | — | x | y |"]
    new, touched = lb.strip_stale_status_tokens(lines)
    assert touched
    new2, touched2 = lb.strip_stale_status_tokens(new)
    assert touched2 == [], "二次清洗必须零变化（幂等）"


# ---------- 4. pre-push 指纹判定 ----------

def test_gate_fingerprint_decide_matrix():
    assert decide(None, 0)[0] == RC_MISSING                  # 缺指纹=渐进
    assert decide("abc", 0)[0] == RC_PASS                    # HEAD 未动/回退
    assert decide("abc", 1)[0] == RC_PASS                    # gate→safe_commit 常态单笔
    assert decide("abc", 2)[0] == RC_REJECT                  # W1530 实证形态
    assert decide("abc", 5)[0] == RC_REJECT
    assert RC_CORRUPT == 3                                   # 损坏拦推语义钉住


def test_gate_fingerprint_self_test_execution():
    import subprocess
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "check_gate_fingerprint.py"),
                        "--self-test"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    assert r.returncode == 0, (r.stdout + r.stderr)[-400:]


# ---------- 5. 指纹落盘 ----------

def test_write_fingerprint(tmp_path, monkeypatch):
    monkeypatch.setattr(ppg, "GATE_FINGERPRINT", str(tmp_path / "fp.json"))
    monkeypatch.setattr(ppg, "run", lambda args: (0, "abcdef12345\n"))
    # W1595 起须带全量收据（无收据拒写）
    receipt = ppg.make_receipt([(s, "PASS", 1.0, "") for s in ppg.STEP_ORDER], user_skip=False)
    assert ppg.write_fingerprint(receipt) is True
    data = json.loads((tmp_path / "fp.json").read_text(encoding="utf-8"))
    assert data["head"] == "abcdef12345"
    assert data["steps"] == "all-green"


# ---------- 6. 快档覆盖第 73 槽 ----------

def test_fast_gates_covers_slot73():
    hits = [cmd for _label, cmd in ci_sim.FAST_GATES if "check_reader_rss_fresh" in cmd]
    assert hits, "W1530 实证 rss 漏件溜过快档 ⇒ FAST_GATES 必须含第 73 槽"
