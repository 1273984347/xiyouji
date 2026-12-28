#!/usr/bin/env python3
"""check_review_trigger.py — 复盘触发器（W956 建 · W954 复盘报告 P-43-02 / WF-08-b）。

背景：第 42→43 篇复盘之间断档 6 天 23 小时 / 159 个 W 号零复盘——该系列建立以来最长空窗，
而仓内对「复盘周期」没有任何机器防线：触发条款只写在复盘报告里、靠人记得，与 W824 干扰日志
「无机器触发点必掉档」同构（那条的实证 = 条款写得很硬仍断档 4 天 128 提交零登记）。
本脚本把「该复盘了」变成机器提示：任一判据成立即输出触发清单。

判据（三选一即触发，源自 P-43-02；与 P-43-01 登记面机器化同批落地——登记面状态不可信时
触发器会同样误判，故批次数口径自带排除规则、提交口径直接读 git 不经登记面）：
  T1 距上篇复盘 ≥ 3 天（上篇复盘 = **双源取较新者**：登记面（CHANGELOG 现役+归档两面·段标题点题
     或段正文认领「复盘批」角色）+ 目录面（docs/11-方案报告/工作复盘与优化分析报告/ 下最新报告
     文件）——W1051 实证：原口径只认「段标题含『工作复盘』」四字，而 W1042 段标题未点题（正文写
     「本批同时认领**复盘批**角色」）⇒ 10-30 的真复盘被漏认 ⇒ 触发器持续误报「该复盘」，
     并可能诱发重复复盘）；
  T2 上篇复盘之后的台账批次 ≥ 30（排除让号留痕 / 已停止行——不是批次）；
  T3 上篇复盘之后的提交数 ≥ 80（git log --since 上篇复盘日期 00:00，含复盘批当日提交，
     边界最多多计复盘批自己的收官提交·相对 80 阈值可忽略）。

只提示不拦截：exit 恒 0，供 preflight 提示位（W956 接线·W822「只提示不改判定」语义）与
批收尾手工调用；「待复盘」的台账标注由下一个批次按提示以认领流程执行——本脚本**不持台账
写面**（检查器写共享面会引入新的并发写风险，W820 教训）。

用法：
  py -3 scripts/check_review_trigger.py            # 打印状态（exit 0）
  py -3 scripts/check_review_trigger.py --self-test
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHANGELOG = os.path.join("CHANGELOG.md")
CHANGELOG_ARCHIVE = os.path.join("archive", "docs", "CHANGELOG-ARCHIVE.md")

RE_SEG_HEAD = re.compile(r"^### (?:v[\d.]+（[^）]*）：W(\d+)|W(\d+)（(20\d{2}-\d{2}-\d{2})）：)([^\n]*)", re.M)
RE_LEDGER_ROW = re.compile(r"^\|\s*W(\d{3,4})\s*\|")
# 非批次行：让号留痕（占号无产出属合规登记）与已停止（零提交会话终止·W954 标注口径）
NON_BATCH_MARKS = ("让号留痕", "已停止")
THRESHOLDS = {"days": 3, "batches": 30, "commits": 80, "exemptions_stale_days": 30}

# W1051 新增：目录面（复盘报告落盘目录）——独立于登记面的第二证据源
REVIEW_DIR = os.path.join("docs", "11-方案报告", "工作复盘与优化分析报告")
# W1391：目录面**双址**。病根（W1391 开工实证）：复盘系列曾整体迁档（W1390 把现役家并入
#   `archive/docs/复盘报告/`），而本常量仍指旧址 ⇒ 目录面看不到最新一篇（2026-12-01）⇒
#   触发器每批都报「距上篇复盘 4 天」并在 2× 阈值（6 天/60 批/160 提交）时**硬拦假阻塞**（W1164）。
#   修法：两址并扫、取最新（登记面/目录面双源 thereafter 仍由 pick_latest_review 合并）。
REVIEW_DIR_ARCHIVE = os.path.join("archive", "docs", "复盘报告")
# W1568：恢复现役址双源。病根：W1542 把目录面改成仅迁档目录，W1544 又整体移出 archive/ ⇒
#   目录面指向死路径，复盘清偿只剩登记面单源（第 163 期复盘开工实证：报告落现役址而哨仍认 W1528）。
#   修法：现役址+迁档址并扫取最新（双址哲学同 W1391）。
REVIEW_DIRS = (REVIEW_DIR, REVIEW_DIR_ARCHIVE)
# W1051 新增：段正文「认领复盘批角色」标记（信号 C）——带否定词前瞻，
#   「本批不认领复盘批角色」不命中；允许「认领**复盘批**角色」的加粗标记形态。
RE_REVIEW_BODY = re.compile(
    r"(?<!不)(?<!未)(?<!非)(?<!勿)(?:认领|兼任|兼)\s*\*{0,2}复盘\s*批")


def _iter_segments(text):
    """产出 (w, date, title, body)：段头由 RE_SEG_HEAD 定位，body = 段头至下一段头之间的全文。

    W1051：识别口径从「整串字面量」升级为**多信号**——段标题点题（信号 A/B）或段正文
    认领复盘批角色（信号 C）任一成立即视为复盘段。
    """
    ms = list(RE_SEG_HEAD.finditer(text))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        yield (int(m.group(1) or m.group(2)), m.group(3) or "",
               m.group(4) or "", text[m.start():end])


def is_review_segment(title, body):
    """段是否为「复盘段」——三信号任一成立即真（纯函数·可单测）。

    A 段标题含「工作复盘」        —— 历篇形态（第 42/43/44 篇标题均点题）
    B 段标题含「复盘批」          —— 「第 N 篇复盘批」形态
    C 段正文认领「复盘批」角色     —— W1042 实证形态：标题未点题，正文写「本批同时认领
                                     **复盘批**角色」⇒ 原口径漏认 ⇒ 触发器误报

    信号 C 带否定词前瞻（不/未/非/勿 + 认领）⇒ 「本批不认领复盘批角色」不命中。
    信号 D 段标题含「复盘报告」   —— W1390 实证形态：段的实质是「复盘报告入库」，
                                    但标题未用「工作复盘」四字也未写「复盘批」⇒ 登记面漏认
                                    （目录面双址兜住了结论，登记面却持续报不一致）。
    """
    if "工作复盘" in title:
        return True
    if "复盘批" in title:
        return True
    if "复盘报告" in title:
        return True
    return bool(RE_REVIEW_BODY.search(body))


def find_last_review(changelog_text):
    """CHANGELOG 文本（现役+归档拼接·降序）→ 上篇复盘 (w, date, title, source)；无则 None。

    纯函数：识别口径 = 三信号（见 is_review_segment）——不再绑定单一字面量。
    """
    for w, date, title, body in _iter_segments(changelog_text):
        if is_review_segment(title, body):
            return {"w": w, "date": date, "title": title.strip(), "source": "登记面"}
    return None


def find_last_review_by_dir(root=None):
    """目录面：复盘报告落盘目录（**双址**）下最新报告 → (w, date, title, source)；无则 None。

    独立证据面：复盘**报告文件真的落盘**这件事本身，比任何登记文字都权威
    ⇒ 段标题漏点题、CHANGELOG 段未写、登记滞后……都不再影响识别。

    取文件名日期最大者；W 号从文件首部（前 20 行）首个 W### 解析（首行 H1 即本批 W 号）。
    W1391 起扫描 `REVIEW_DIRS` 两址（现役目录 + 迁档目录），跨址取最新——
    系列迁档不再让本证据面失明。
    """
    root = root or ROOT
    best = None
    for rel in REVIEW_DIRS:
        d = os.path.join(root, rel)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if not fn.endswith(".md"):
                continue
            m = re.search(r"(\d{4}-\d{2}-\d{2})", fn)
            if not m:
                continue
            w = 0
            try:
                with open(os.path.join(d, fn), encoding="utf-8") as f:
                    head = "".join([f.readline() for _ in range(20)])
            except OSError:
                continue
            wm = re.search(r"W(\d{3,4})", head)
            if wm:
                w = int(wm.group(1))
            cand = {"w": w, "date": m.group(1), "title": fn[:-3], "source": "目录面"}
            if best is None or (cand["date"], cand["w"]) > (best["date"], best["w"]):
                best = cand
    return best


def pick_latest_review(a, b):
    """双源取较新者（日期优先·同日期取 W 号大者）；None 侧直接让位。"""
    if a is None:
        return b
    if b is None:
        return a
    return b if (b["date"], b["w"]) > (a["date"], a["w"]) else a


def batches_since(ledger_text, last_w):
    """上篇复盘之后的台账批次行数（排除让号留痕 / 已停止行）——纯函数。

    排除标记只扫**行尾状态区**（split 后末 4 格：状态/会话/touches/尾空）——
    描述列散文提及「让号留痕」（如本工具自己的批次行）不构成非批次行。
    """
    n = 0
    for line in ledger_text.splitlines():
        m = RE_LEDGER_ROW.match(line)
        if not m or int(m.group(1)) <= last_w:
            continue
        cells = line.split("|")
        status_zone = "|".join(cells[-4:]) if len(cells) >= 6 else line
        if any(mark in status_zone for mark in NON_BATCH_MARKS):
            continue
        n += 1
    return n


def evaluate(today, last_date, batches, commits, thresholds=None, exemptions_age=None):
    """判据评估 → 触发原因清单（空 = 未触发）——纯函数（today 由调用方注入·可测）。

    W1053 M-03 追加 T4：豁免簿 updated_at 距今 ≥30 天（30 天无清偿动作 ⇒ 建议开清偿批）
    ——exemptions_age=None 时不评估（旧调用兼容）。"""
    th = thresholds or THRESHOLDS
    th = thresholds or THRESHOLDS
    triggered = []
    try:
        d0 = datetime.date.fromisoformat(last_date)
        days = (today - d0).days
    except (ValueError, TypeError):
        days = None
    if days is None:
        triggered.append("T1 距上篇复盘 ≥{} 天（上篇日期不可解析：{}——按已触发处理·人工核对）".format(
            th["days"], repr(last_date)))
    elif days >= th["days"]:
        triggered.append("T1 距上篇复盘 %d 天 ≥ %d 天" % (days, th["days"]))
    if batches >= th["batches"]:
        triggered.append("T2 上篇复盘后批次 %d ≥ %d" % (batches, th["batches"]))
    if commits >= th["commits"]:
        triggered.append("T3 上篇复盘后提交 %d ≥ %d" % (commits, th["commits"]))
    if exemptions_age is not None and exemptions_age >= th.get("exemptions_stale_days", 30):
        triggered.append("T4 豁免簿 %d 天未减（updated_at 停更）≥ %d 天——建议开清偿批（豁免只增不减防线）"
                         % (exemptions_age, th.get("exemptions_stale_days", 30)))
    return triggered


HARD_MULTIPLIER = 2


def hard_triggered(today, last_date, batches, commits, thresholds=None):
    """W1164 用户裁决：任一维度超阈 **1 倍**（6 天/60 批/160 提交）⇒ preflight FAIL 硬拦。

    实证背景（复盘第 53 篇经验 3）：WARN 档债单失灵——复盘超阈约一倍（7 天/59 批/360 提交）
    才被清偿。硬拦只认「明确超 2×阈值」；日期不可解析（T1 不可判定态）不硬拦（该态已由
    evaluate 按「已触发」WARN 提示·首装期不卡死）。清偿动作 = 落盘复盘报告并使登记面可见。
    """
    th = thresholds or THRESHOLDS
    try:
        d0 = datetime.date.fromisoformat(last_date)
        if (today - d0).days >= th["days"] * HARD_MULTIPLIER:
            return True
    except (ValueError, TypeError):
        return False
    return batches >= th["batches"] * HARD_MULTIPLIER or commits >= th["commits"] * HARD_MULTIPLIER


def _git_commits_since(git, date):
    """git log --since 计数（读 git 不经登记面——P-43-01 口径）。失败返回 None（调用方降级）。"""
    try:
        r = subprocess.run([git, "log", "--since=%s 00:00" % date, "--format=%h"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60)
        if r.returncode != 0:
            return None
        return len([x for x in r.stdout.splitlines() if x.strip()])
    except (OSError, subprocess.TimeoutExpired):
        return None


def collect(git):
    """实盘取数（CHANGELOG 两面合看 + 复盘报告目录面 + 台账全量 + git 计数）→ 信息 dict（供 render/单测）。"""
    texts = []
    for rel in (CHANGELOG, CHANGELOG_ARCHIVE):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                texts.append(f.read())
    seg_review = find_last_review("\n".join(texts)) if texts else None
    dir_review = find_last_review_by_dir()
    review = pick_latest_review(seg_review, dir_review)
    info = {"review": review, "days": None, "batches": None, "commits": None,
            "errors": [], "notes": []}
    if seg_review and dir_review and (seg_review["date"], seg_review["w"]) \
            != (dir_review["date"], dir_review["w"]):
        info["notes"].append(
            "登记面与目录面不一致：登记面 W%d·%s / 目录面 W%d·%s——已取较新者"
            % (seg_review["w"], seg_review["date"], dir_review["w"], dir_review["date"]))
    if review is None:
        info["errors"].append("现役+归档两面与复盘报告目录面均未找到复盘段——复盘系列定位失败")
        return info
    ledger_p = os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md")
    ledger = open(ledger_p, encoding="utf-8").read() if os.path.exists(ledger_p) else ""
    info["batches"] = batches_since(ledger, review["w"])
    # W1053 M-03：豁免簿停更天数（T4 取数）——读不到 = None 不评估（fail-open：T4 是建议性触发）
    try:
        with open(os.path.join(ROOT, "scripts", "output", "_w0864_accent_exemptions.json"),
                  encoding="utf-8") as f:
            _ex = json.load(f)
        info["exemptions_age"] = (datetime.date.today()
                                  - datetime.date.fromisoformat(_ex["updated_at"])).days
    except (OSError, ValueError, KeyError, TypeError):
        info["exemptions_age"] = None
    try:
        d0 = datetime.date.fromisoformat(review["date"])
        info["days"] = (datetime.date.today() - d0).days
    except (ValueError, TypeError):
        info["errors"].append("上篇复盘日期不可解析：%r" % review["date"])
    info["commits"] = _git_commits_since(git, review["date"])
    if info["commits"] is None:
        info["errors"].append("git 提交计数失败——T3 判据本回合不可判定")
    return info


def render(info):
    """信息 dict → 提示行清单（触发行以 ⚠ 开头·preflight 提示位据此升 WARN）。"""
    lines = []
    rv = info.get("review")
    if rv is None:
        for e in info.get("errors", []):
            lines.append("⚠ 复盘触发器不可判定：" + e)
        if not info.get("errors"):
            lines.append("复盘触发器：未找到上篇复盘段（仓内尚无工作复盘系列）")
        return lines
    lines.append("复盘触发器：上篇 = %s（W%d·%s·%s）"
                 % (rv["title"][:40], rv["w"], rv["date"], rv.get("source", "登记面")))
    for n in info.get("notes", []):
        lines.append("ℹ " + n)
    errs = info.get("errors", [])
    for e in errs:
        lines.append("⚠ " + e)
    parts = []
    if info.get("days") is not None:
        parts.append("距今 %d 天" % info["days"])
    if info.get("batches") is not None:
        parts.append("后续批次 %d" % info["batches"])
    if info.get("commits") is not None:
        parts.append("后续提交 %d" % info["commits"])
    lines.append("复盘触发器现状：%s（判据：≥%d 天 / ≥%d 批 / ≥%d 提交·三选一）"
                 % (" · ".join(parts) or "（取数失败）",
                    THRESHOLDS["days"], THRESHOLDS["batches"], THRESHOLDS["commits"]))  # T4 见触发行
    triggered = evaluate(datetime.date.today(), rv["date"],
                         info.get("batches") or 0,
                         info.get("commits") or 0,
                         exemptions_age=info.get("exemptions_age"))
    if triggered:
        lines.append("⚠ 复盘触发：{} ——请认领复盘批（对账表登记·触发清单与周期栏带入报告）：{}".format(
            "；".join(triggered),
            "；".join(x.split(" ")[0] for x in triggered)))
    else:
        lines.append("复盘触发器：未触发")
    return lines


def hard_triggered_today(git):
    """W1164：preflight 硬拦取数面——collect 实盘 + hard_triggered（任一维度 ≥2×阈值）。

    取数不完整（days/batches/commits 为 None）⇒ 保守 False（该态由 evaluate 的
    不可判定 WARN 提示·不硬拦首装期）。"""
    try:
        info = collect(git)
    except Exception:  # noqa: BLE001 — 取数故障不硬拦（WARN 面已留痕）
        return False
    d, b, c = info.get("days"), info.get("batches"), info.get("commits")
    if not all(isinstance(x, int) for x in (d, b, c)):
        return False
    review = info.get("review")
    last_date = review["date"] if review else None
    import datetime as _dt
    return hard_triggered(_dt.date.today(), last_date, b, c)


def notice_lines(git):
    """preflight 提示位入口：返回提示行（异常由调用方兜底）。"""
    return render(collect(git))


def _self_test():
    """自测：正例必绿 + 负例必红（负例红不了 ⇒ 判据无效）。"""
    fails = []
    fails.extend(_self_test_locate_cases())
    fails.extend(_self_test_dir_and_merge_cases())
    fails.extend(_self_test_eval_cases())
    fails.extend(_self_test_batches_since_cases())

    print()
    # W1164 hard 判据五态锁（独立断言·抽 helper 防自测函数超档）
    _self_test_hard_locks()
    if fails:
        print("自测 %d 项不一致：%s" % (len(fails), fails))
        return 1
    print("自测通过：定位/计数/三判据/负样本/hard 五态全过（判据可证伪）")
    return 0


def _self_test_locate_cases():
    """find_last_review 定位与三信号识别案例组（W1164 复杂度降档拆出·文案逐字保留）。"""
    fails = []
    # find_last_review：复盘段与非复盘段混排（降序）→ 取最高复盘段
    sample = "\n".join([
        "### W960（2026-10-30）：某功能批",
        "### W956（2026-10-26）：第 44 篇工作复盘与优化分析报告入库批",
        "### W940（2026-10-25）：素材批",
        "### W795（2026-10-19）：第 42 篇工作复盘与优化分析报告入库批",
    ])
    rv = find_last_review(sample)
    if not rv or rv["w"] != 956 or rv["date"] != "2026-10-26":
        fails.append("find_last_review 应取最高工作复盘段 W956")
    if find_last_review("### W900（2026-10-20）：普通批\n") is not None:
        fails.append("无复盘段应返回 None")

    # W1051：三信号识别（标题点题 / 标题含复盘批 / 正文认领复盘批角色）
    w1042 = "\n".join([
        "### W960（2026-10-31）：某功能批",
        "### W1042（2026-10-30）：工具面根因修复与判据补覆盖批",
        "",
        "> **批号来源**：占号得 W1042；preflight PASS；复盘触发器三条全中 ⇒ 本批同时认领**复盘批**角色。",
    ])
    rv2 = find_last_review(w1042)
    if not rv2 or rv2["w"] != 1042 or rv2["date"] != "2026-10-30":
        fails.append("W1042 形态（标题未点题·正文认领复盘批角色）应被识别为上篇复盘")
    rv3 = find_last_review("### W960（2026-10-31）：第 45 篇复盘批\n")
    if not rv3 or rv3["w"] != 960:
        fails.append("段标题含「复盘批」应被识别为复盘段（信号 B）")
    # W1391：信号 D（标题含「复盘报告」）——W1390 形态（复盘报告入库但未用「工作复盘」字样）
    rv4 = find_last_review("### W960（2026-10-31）：复盘报告与修复方案文档批\n")
    if not rv4 or rv4["w"] != 960:
        fails.append("段标题含「复盘报告」应被识别为复盘段（信号 D·W1390 实证形态）")

    # 负样本：否定语境 + 仅散文提及 ⇒ 均不得命中
    if find_last_review("### W960（2026-10-31）：某功能批\n\n> 本批不认领复盘批角色。\n") is not None:
        fails.append("否定语境「不认领复盘批角色」不应命中（信号 C 否定词前瞻失效）")
    if find_last_review("### W960（2026-10-31）：某功能批\n\n> 参考上次工作复盘报告的口径。\n") is not None:
        fails.append("仅散文提及「工作复盘」的普通批不应命中")
    return fails


def _self_test_dir_and_merge_cases():
    """目录面与双源合并案例组（W1164 复杂度降档拆出·文案逐字保留）。"""
    fails = []
    # 目录面：最新报告文件（W1051 新增独立证据源）
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        rd = os.path.join(td, REVIEW_DIRS[0])
        os.makedirs(rd)
        for fn, head in (("工作复盘与优化分析报告-2026-10-30.md",
                          "# 工作复盘与优化分析报告-2026-10-30 — W1042 工具面根因修复\n"),
                         ("工作复盘与优化分析报告-2026-10-27.md",
                          "# 工作复盘与优化分析报告-2026-10-27 — W978 第 44 篇\n"),
                         ("README.md", "# 目录说明（无日期·应被跳过）\n")):
            with open(os.path.join(rd, fn), "w", encoding="utf-8") as f:
                f.write(head)
        drv = find_last_review_by_dir(td)
        if not drv or drv["date"] != "2026-10-30" or drv["w"] != 1042:
            fails.append("目录面应取最新报告（2026-10-30·W1042）")
        if find_last_review_by_dir(os.path.join(td, "不存在")) is not None:
            fails.append("目录面无该目录时返回 None")

    # 双源合并：与参数顺序无关
    a = {"w": 978, "date": "2026-10-27", "title": "A", "source": "登记面"}
    b = {"w": 1042, "date": "2026-10-30", "title": "B", "source": "目录面"}
    if pick_latest_review(a, b)["w"] != 1042 or pick_latest_review(b, a)["w"] != 1042:
        fails.append("pick_latest_review 应取较新者（与参数顺序无关）")
    if pick_latest_review(None, b)["w"] != 1042 or pick_latest_review(a, None)["w"] != 978:
        fails.append("pick_latest_review 单侧 None 时应让位给非 None 侧")
    return fails


def _self_test_eval_cases():
    """evaluate 三判据与 T4 豁免簿案例组（W1164 复杂度降档拆出·文案逐字保留）。"""
    fails = []
    today = datetime.date(2026, 10, 30)
    if evaluate(today, "2026-10-26", 0, 0) != ["T1 距上篇复盘 4 天 ≥ 3 天"]:
        fails.append("T1 应单独触发（4 天）")
    if evaluate(today, "2026-10-29", 30, 0) != ["T2 上篇复盘后批次 30 ≥ 30"]:
        fails.append("T2 应单独触发（30 批）")
    if evaluate(today, "2026-10-29", 0, 81) != ["T3 上篇复盘后提交 81 ≥ 80"]:
        fails.append("T3 应单独触发（81 提交）")
    if evaluate(today, "2026-10-29", 5, 10) != []:
        fails.append("负样本：2 天 5 批 10 提交必须不触发（空清单）")
    if evaluate(today, "", 0, 0)[0][:2] != "T1":
        fails.append("日期不可解析应按 T1 触发处理（fail-closed）")
    # W1053 M-03：T4 豁免簿停更
    if evaluate(today, "2026-10-29", 0, 0, exemptions_age=31) != [
            "T4 豁免簿 31 天未减（updated_at 停更）≥ 30 天——建议开清偿批（豁免只增不减防线）"]:
        fails.append("T4 应单独触发（31 天停更）")
    if evaluate(today, "2026-10-29", 0, 0, exemptions_age=29) != []:
        fails.append("T4 负样本：29 天停更必须不触发")
    if evaluate(today, "2026-10-29", 0, 0, exemptions_age=None) != []:
        fails.append("T4 负样本：None（取数失败）必须不评估")
    return fails


def _self_test_batches_since_cases():
    """batches_since 排除规则案例组（W1164 复杂度降档拆出·文案逐字保留）。"""
    fails = []
    ledger = "\n".join([
        "| W958 | 新批 | a | b | 在途 | s | x |",
        "| W957 | 让号留痕批 | — | — | 已收官（让号留痕·最终 W958） | s | — |",
        "| W956 | 停止批 | — | — | 已停止（零提交） | s | — |",
        "| W955 | 旧批 | a | b | 已收官 | s | y |",
    ])
    if batches_since(ledger, 955) != 1:
        fails.append("batches_since 应计 1（W958）——让号留痕/已停止/≤last 全部排除")
    if batches_since(ledger, 958) != 0:
        fails.append("batches_since 无后续行应计 0")
    return fails


def _self_test_hard_locks():
    """W1164 hard 五态锁（W1161 复杂度棘轮同款拆法·独立断言）。"""
    import datetime as _dt
    _today = _dt.date(2026, 11, 7)
    assert not hard_triggered(_today, "2026-11-05", 5, 20), "阈内误硬拦"
    assert hard_triggered(_today, "2026-10-30", 5, 20), "8 天 ≥6 天未硬拦（T1 维度失效）"
    assert hard_triggered(_today, "2026-11-06", 65, 20), "65 批 ≥60 未硬拦（T2 维度失效）"
    assert hard_triggered(_today, "2026-11-06", 5, 170), "170 提交 ≥160 未硬拦（T3 维度失效）"
    assert not hard_triggered(_today, "not-a-date", 5, 20), "日期不可解析不硬拦（首装期守卫）"


def main() -> int:
    ap = argparse.ArgumentParser(description="复盘触发器（W956·P-43-02）")
    ap.add_argument("--self-test", action="store_true", help="自测")
    args = ap.parse_args()
    if args.self_test:
        return _self_test()
    git = "git"
    if os.path.exists(r"C:\Program Files\Git\bin\git.exe"):
        git = r"C:\Program Files\Git\bin\git.exe"
    for line in render(collect(git)):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
