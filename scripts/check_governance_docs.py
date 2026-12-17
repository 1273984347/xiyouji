#!/usr/bin/env python3
"""check_governance_docs.py — 治理文档维护契约门禁（W477 后 WARN 起步 · W781 转正 FAIL）

防「追加式乱写」（W419-W424 启动 Prompt / 交接文档膨胀先例，2026-08-18 治理）：
  1. 新Agent启动Prompt.md 五段骨架（【第 1 步】…【第 5 步】顺序）与「维护契约」存在
  2. 启动 Prompt 不含过时口径黑名单（旧 LHCI / 安全快照 / 速记段标题）
  3. 启动 Prompt 关键短语重复上限（generate_csp / 209 / LCP ≤ 2）
  4. 交接文档「当前 HEAD」与 CHANGELOG 最新版本段一致（版本 vX.Y.Z + W###；短 SHA 会逐 commit 变动，不作为校验项）
  5. CHANGELOG 编号规则 W001-W### 与最新版本段 W 一致
  6. 文档规范 §11.5 登记的 10 份治理文档均含「维护契约」
  7. 交接文档全部「最后更新」行（头部滚动链 + 尾页脚历史链）链首条目均与
     CHANGELOG 现役版段一致（W518 新增·防连续漏更）
  8. 续接可见性（W1411·用户 2026-12-04 令）：TODOS.md §一「进行中」↔ HANDOVER.md
     「当前在途」↔ 台账在途行三方一致——进行中/后续任务随时可查，中断可按文档接手
退出码：0 全过；1 任一检查失败。
"""

import os
import re
import subprocess
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from utils.gate_common import (  # noqa: E402
    LEDGER_REL,
    is_inflight_status,
    parse_handover_inflight,
    parse_ledger,
    parse_todos_active,
)


def read_rel(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def footer_freshness_issues(handoff_text, newest_wnum):
    """检查 7：交接文档每处「最后更新」行链首条目须为 CHANGELOG 现役段同批（W518 新增）。

    newest_wnum 形如 "712"（CHANGELOG 现役段 W 号·W711 起批次键唯一）。
    条目形如 `最后更新：YYYY-MM-DD（W### 标题…）`，历史条目兼容 `（vX.Y.Z W### …）`；
    交接文档头部滚动链与尾页脚历史链各一处，全部扫描（各链历史条目允许滞后，只校验链首）。
    """
    matches = list(re.finditer(r"最后更新：\d{4}-\d{2}-\d{2}（(?:v([\d.]+)\s+)?W(\d+)", handoff_text))  # W711 双形态
    if not matches:
        return ["交接文档未解析出任何「最后更新」最新条目（期望 …（vX.Y.Z W###…）格式）"]
    exp = newest_wnum  # W711：批次键唯一（ver 退出对账）
    issues = []
    for i, m in enumerate(matches, 1):
        got = m.group(2)
        if got != exp:
            issues.append(
                "第 %d 处「最后更新」链首条目 W%s 与 CHANGELOG 现役段 W%s 不一致（每批须前置最新条目）"
                % (i, got, exp)
            )
    return issues


def resume_visibility_issues(todos_text, handover_text, ledger_rows, committed_wnums=None):
    """检查 8（W1411·用户 2026-12-04 令）：续接可见性三面一致 → 问题清单。

    用户原令：「进行中的任务和后续要进行的任务，都必须随时写进文档并同步更新
    HANDOVER 和 TODOS，避免突然中断任务后，不能随时接手中断任务。」
    判据三条：
      ① TODOS §一「进行中」条目集合 == HANDOVER「当前在途」集合（两处必须同步）；
      ② 每个活动项在台账有登记行且状态确为在途（收官未删 = 残留，必红）；
      ③ 台账真在途（无批次标签提交）的批次必须已写入文档——`committed_wnums=None`
         表示 git 不可用（浅克隆/异常），本向跳过（与 preflight W956 的登记滞后口径一致：
         已有提交的旧行属「登记滞后」，告警不在此硬判，避免历史欠账卡死提交）。
    """
    issues = []
    active = parse_todos_active(todos_text)
    if active is None:
        issues.append("TODOS.md 未解析出「## 一、进行中」段（进行中任务不可见）")
        active = set()
    inflight = parse_handover_inflight(handover_text)
    if inflight is None:
        issues.append("HANDOVER.md 未解析出「当前在途 = 无|W####」锚点行（在途状态不可见）")
        inflight = set()
    if active != inflight:
        issues.append(
            "TODOS §一 进行中 %s ≠ HANDOVER「当前在途」%s（两处须同步更新）"
            % (sorted(active), sorted(inflight))
        )
    ledger = {}
    for r in ledger_rows or []:
        if isinstance(r.get("w"), int):
            ledger[r["w"]] = r.get("status", "")
    for w in sorted(active):
        if w not in ledger:
            issues.append("TODOS §一 进行中 W%d 在台账无登记行（先认领再施工）" % w)
        elif not is_inflight_status(ledger[w]):
            issues.append(
                "TODOS §一 进行中 W%d 的台账状态已收官（%s）——收官须同批删除该项"
                % (w, (ledger[w] or "").strip()[:24])
            )
    if committed_wnums is not None:
        for w in sorted(w for w, st in ledger.items() if is_inflight_status(st)):
            if w not in committed_wnums and w not in active:
                issues.append(
                    "台账在途 W%d 未登记到 TODOS §一 / HANDOVER「当前在途」——中断即无法接手" % w
                )
    return issues


# —— 检查 9：台账文件清单实存性（W1444·L-23 残余根修）——
# 背景：W1436 行曾登记 `scripts/check_rel3d_perf.js`（HEAD 与全历史均无），台账是
# 「批次动了哪些文件」的唯一账簿 ⇒ 幽灵路径使对拍与取证失真。此前无任何判据覆盖。
#
# 口径设计（防假红三原则）：
#   ① **只扫正本**（现役窗口 59 行）——归档台账是禁改历史（铁律 8），历史失配不可修，
#      扫它只能靠基线豁免（又开一份豁免，违背「豁免只减不增」）；
#   ② **只认严格路径形态**：含 `/`、无通配符 `*`、无 `§`、无空格、首段属已知顶层目录、
#      basename 含扩展名。台账允许裸基名简写（`package-lock.json` 实存于子目录）与
#      散文注记（`DESIGN §4A.9`），这类一律不判——判了就是一片假红；
#   ③ **三类放行**：git tracked 即在库；磁盘目录；archive/ 下有同名件（归档迁移形态，
#      如 `_w1413_dim_probe.py` 已迁 archive/scripts/batches/w14xx/）。
# 存量实测（W1444）：正本严格形态失配仅 1 项（W1410 改名遗留，已同批订正）⇒ 零基线。
_LEDGER_TOP_DIRS = ("scripts/", "docs/", "site/", "tests/", "archive/", "assets/",
                    "xiyouji-agent-web/", "xiyouji-desktop/", ".github/", "deploy/",
                    "timeline/", "dataset/", "src/", "mcp-server/", "packaging/")


def _strict_path_tokens(file_cell):
    """文件清单格 → 严格路径 token 列表（滤掉裸基名/通配符/散文注记）。"""
    cell = re.sub(r"（[^\n）]*）", "", file_cell or "")
    out = []
    for p in re.split(r"[·,，]", cell):
        p = p.strip().strip("`").strip()
        if not p or "*" in p or "§" in p or " " in p:
            continue
        if not p.startswith(_LEDGER_TOP_DIRS):
            continue
        if "." not in os.path.basename(p):
            continue
        out.append(p)
    return out


def ledger_file_list_issues(ledger_text, tracked, archive_bases):
    """检查 9（纯函数·可注入自测）：正本台账「文件清单」列不得含幽灵路径。"""
    issues = []
    for line in (ledger_text or "").splitlines():
        m = re.match(r"^\|\s*W(\d{3,4})\s*\|", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 9:
            continue
        for p in _strict_path_tokens(cells[-1]):
            # 只认 git 索引内路径（W1492 去磁盘兜底）：ignored/local-only 目录在本机存在但 CI 克隆没有，
            # 放行 os.path.isdir 会造成「本地绿、CI 红」。archive 迁移形态仍按 basename 放行。
            if p in tracked:
                continue
            if os.path.basename(p) in archive_bases:
                continue
            issues.append("台账 W%s 文件清单含库内不存在的路径：%s（改登实存件或删该 token）"
                          % (m.group(1), p))
    return issues


def _tracked_files():
    """git 索引文件名集合（失败返回空集 ⇒ 判据退化为仅查磁盘，不静默放行）。"""
    try:
        r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60)
        return set((r.stdout or "").splitlines())
    except Exception:  # noqa: BLE001 — git 不可用 ⇒ 空集（后续仍按磁盘判，fail-soft 不假绿）
        return set()


def _archive_basenames():
    """archive/ 下全部文件名（归档迁移形态放行用）。"""
    out = set()
    for _root, _dirs, files in os.walk(os.path.join(ROOT, "archive")):
        out.update(files)
    return out


def _committed_wnums_or_none():
    """git 已提交批次号集合（批次标签口径·与 preflight 同源）；浅克隆/异常返回 None。"""
    try:
        from preflight_check import git_bin, git_log_subjects, wnum_commit_index

        r = subprocess.run(
            [git_bin(), "rev-parse", "--is-shallow-repository"],
            cwd=ROOT, capture_output=True, text=True, timeout=30,
        )
        if (r.stdout or "").strip() == "true":
            return None
        return set(wnum_commit_index(git_log_subjects(git_bin(), cwd=ROOT)))
    except Exception:  # noqa: BLE001 — git 面不可用 ⇒ 跳过该方向（其余判据仍生效）
        return None


def _numbering_rule_issues(changelog, cm):
    """检查 5：CHANGELOG 编号规则 W001-W### 与最新版本段一致 → 问题清单。

    W1119 取位修复：旧实现取全文首个 W001-W<数字> 匹配 ⇒ 首个匹配可能落在历史段陈述正文
    ⇒ 改为定位「编号规则段本体」行（含 **W### 编号规则**）再取值·判据强度不降。
    """
    issues = []
    _rule_line = None
    for _ln in (changelog or "").split(chr(10)):
        if "**W### 编号规则**" in _ln:
            _rule_line = _ln
            break
    wm = re.search(r"W001-W(\d+)", _rule_line if _rule_line is not None else (changelog or ""))
    if wm and cm:
        cw5 = cm.group(2) or cm.group(3)  # W713：历史形态下 W 号在 group(3)（与检查 4/7 同款·原裸取 group(2) 历史段恒误报）
        if cw5 and wm.group(1) != cw5:
            issues.append("CHANGELOG 编号规则 W001-W%s 与最新段 W%s 不一致" % (wm.group(1), cw5))
    return issues


def main():
    issues = []

    prompt = read_rel("docs/00-导读/新Agent启动Prompt.md")
    handoff = read_rel("HANDOVER.md")
    changelog = read_rel("CHANGELOG.md")

    # 1. 启动 Prompt 五段骨架 + 维护契约
    steps = [int(m) for m in re.findall(r"【第 (\d) 步", prompt)]
    if steps != [1, 2, 3, 4, 5]:
        issues.append("启动 Prompt 五段骨架异常（期望 1-5 顺序，实际 %s）" % steps)
    if "维护契约" not in prompt:
        issues.append("启动 Prompt 缺少「维护契约」头注")

    # 2. 启动 Prompt 过时口径黑名单
    blacklist = [
        "5000→4500", "CLS 0.3→0.2", "159 页", "680 内联脚本哈希",
        "W420-W424 治理要点", "复盘沉淀速记",
    ]
    for pat in blacklist:
        if pat in prompt:
            issues.append("启动 Prompt 含过时口径「%s」（应删除，只留现役值）" % pat)

    # 3. 启动 Prompt 关键短语重复上限
    for phrase, cap in (("generate_csp", 2), ("209", 2), ("LCP", 2)):
        cnt = prompt.count(phrase)
        if cnt > cap:
            issues.append("启动 Prompt 短语「%s」出现 %d 次（上限 %d，应去重）" % (phrase, cnt, cap))

    # 4. 交接文档 HEAD 与 CHANGELOG 最新版本段一致
    hm = re.search(r"当前 HEAD = (?:v([\d.]+)\s+)?W(\d+)", handoff)  # W711 双形态
    cm = re.search(r"^### (?:v([\d.]+)|W(\d+))（.*?）：(?:W(\d+))?", changelog, re.M)
    if not hm or not cm:
        issues.append("无法解析 HEAD 或 CHANGELOG 最新段（hm=%s cm=%s）" % (bool(hm), bool(cm)))
    else:
        hw = hm.group(2)
        cw = cm.group(2) or cm.group(3)
        if hw != cw:
            issues.append("交接文档 HEAD W%s 与 CHANGELOG 最新段 W%s 不一致" % (hw, cw))
    # 5. CHANGELOG 编号规则 W001-W### 与最新版本段一致
    issues.extend(_numbering_rule_issues(changelog, cm))

    # 6. §11.5 登记的 10 份治理文档均含维护契约
    gov_docs = [
        "docs/00-导读/新Agent启动Prompt.md", "HANDOVER.md", "AGENTS.md", "STRUCTURE.md",
        "CHANGELOG.md", "DESIGN.md", "README.md", "docs/00-导读/项目说明.md",
        "scripts/output/file-index.md", "docs/10-方法论沉淀/README.md",
    ]
    missing = [rel for rel in gov_docs if "维护契约" not in read_rel(rel)]
    if missing:
        issues.append("以下治理文档缺少「维护契约」：%s" % "、".join(missing))

    # 7. 交接文档全部「最后更新」行与 CHANGELOG 现役段一致（W518 新增·防连续漏更）
    if cm:
        issues.extend(footer_freshness_issues(handoff, cm.group(2) or cm.group(3)))

    # 8. 续接可见性（W1411·用户 2026-12-04 令）：TODOS §一 ↔ HANDOVER 在途 ↔ 台账
    try:
        todos = read_rel("TODOS.md")
        ledger_rows = parse_ledger(read_rel(LEDGER_REL))["rows"]
        issues.extend(resume_visibility_issues(todos, handoff, ledger_rows,
                                               _committed_wnums_or_none()))
    except OSError as exc:
        issues.append("续接面不可读（TODOS.md / 台账）：%s" % exc)

    # 9. 台账文件清单实存性（W1444·L-23 残余根修）：正本严格路径形态必须在库
    try:
        issues.extend(ledger_file_list_issues(read_rel(LEDGER_REL),
                                               _tracked_files(), _archive_basenames()))
    except OSError as exc:
        issues.append("台账不可读（文件清单实存性）：%s" % exc)

    if issues:
        for it in issues:
            print("FAIL  " + it)
        print("治理文档维护契约检查失败：%d 项" % len(issues))
        return 1
    print("治理文档维护契约通过（骨架/黑名单/重复/HEAD/编号/契约覆盖/最后更新新鲜度/续接可见性/文件清单实存性 9 项全过）")
    return 0


_TODOS_OK = (
    "## 一、进行中\n\n"
    "- **W1411 续接可见性铁律**（2026-12-04）\n"
    "  - 当前步骤：落地判据\n"
    "  - 下一步：收官\n"
    "\n## 二、待办\n\n| # | 方向 | 事项 | 判据 |\n|---|---|---|---|\n"
)
_HANDOVER_OK = "> **当前在途 = W1411（续接可见性铁律）**（W1400–W1410 均已提交入库）\n"
_TODOS_IDLE = "## 一、进行中\n\n（无——W1407 已于 2026-12-04 收官）\n\n## 二、待办\n"
_HANDOVER_IDLE = "> **当前在途 = 无**（W1400–W1410 均已提交入库）\n"


def _self_test():
    """W1053 G-06 三例（最后更新新鲜度）+ W1411 五例（续接可见性三面一致）。"""
    cases = []

    # T1-T3：最后更新新鲜度（W1053 G-06）
    good = "最后更新：2026-10-31（W1052 标题）·2026-10-30（W1051 旧）\n"
    cases.append(("T1 链首一致放行（G-06）", not footer_freshness_issues(good, "1052")))
    cases.append(("T2 链首滞后必红（G-06）",
                  bool(footer_freshness_issues(good.replace("（W1052 标题）", "（W1050 标题）"), "1052"))))
    cases.append(("T3 无条目必红（G-06）", bool(footer_freshness_issues("无更新行文本", "1052"))))

    # T4-T8：续接可见性（W1411）
    led = [{"w": 1411, "status": "进行中"}, {"w": 1410, "status": "**已收官**（40c16b31a）"}]
    cases.append(("T4 三方一致放行", not resume_visibility_issues(
        _TODOS_OK, _HANDOVER_OK, led, committed_wnums=set())))
    cases.append(("T5 HANDOVER 未同步必红", bool(resume_visibility_issues(
        _TODOS_OK, _HANDOVER_IDLE, led, committed_wnums=set()))))
    cases.append(("T6 台账已收官但 TODOS 未清必红", bool(resume_visibility_issues(
        _TODOS_OK, _HANDOVER_OK,
        [{"w": 1411, "status": "**已收官**（abc1234）"}], committed_wnums={1411}))))
    cases.append(("T7 台账真在途但文档未登记必红", bool(resume_visibility_issues(
        _TODOS_IDLE, _HANDOVER_IDLE, led, committed_wnums=set()))))
    cases.append(("T8 登记滞后行放行（git 已有提交）", not resume_visibility_issues(
        _TODOS_IDLE, _HANDOVER_IDLE, led, committed_wnums={1411})))

    # T9-T12：台账文件清单实存性（W1444·L-23 残余根修）
    _row = ("| W900 | 主题 | abc1234 | W900 | **已收官**（abc1234） | s | — | 本会话 | %s |\n")
    tracked = {"scripts/real_gate.py", "tests/unit/test_real.py"}
    arch = {"_moved_probe.py"}
    cases.append(("T9 幽灵路径必红（L-23 形态）", bool(ledger_file_list_issues(
        _row % "scripts/real_gate.py · scripts/ghost_gate.js", tracked, arch))))
    cases.append(("T10 实存路径放行", not ledger_file_list_issues(
        _row % "scripts/real_gate.py · tests/unit/test_real.py", tracked, arch)))
    cases.append(("T11 裸基名/通配符/散文注记放行（防假红）", not ledger_file_list_issues(
        _row % "package-lock.json · scripts/output/_w900_batch*.json · DESIGN §4A.9", tracked, arch)))
    cases.append(("T12 archive 迁移形态放行", not ledger_file_list_issues(
        _row % "scripts/_moved_probe.py", tracked, arch)))
    cases.append(("T13 未追踪实存路径必红（无磁盘兜底·防本地绿 CI 红）", bool(ledger_file_list_issues(
        _row % "scripts/check_governance_docs.py", set(), arch))))

    ok_all = True
    for name, ok in cases:
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
        ok_all &= ok
    print("---- governance-docs self-test：%d/%d 通过 ----"
          % (sum(1 for _, ok in cases if ok), len(cases)))
    return 0 if ok_all else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(_self_test())
    sys.exit(main())
