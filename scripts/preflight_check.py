#!/usr/bin/env python
"""preflight_check.py — 批次开工前置核验器（S-33 落地 · W736 建 · 复盘第 38 篇 §3）。

并发场景动工前跑一次，把「取号并发族」事故（W659/W660 → W726 两代）拦在开工之前。
八项核验：
  1. fetch origin —— 远端可达（Windows 走系统 Git；fetch 失败自动降级 GitHub API 通道·W732 实证备路）
  2. origin/main 顶部 —— 提交哈希 + 标题（供撞号判定）
  3. 对账表取号 —— 已认领最大 W 号 + 现势下一自由号（二者不衔接时告警）
  4. touches 在途盘点 + 交集拒绝 —— W739 建：在途批次 touches 列盘点；
     传 --touches 声明本批手工共享面，与在途批次有交集 → FAIL（拒绝并行·等对方收官）；
     W956 起（P-43-01）「在途」加 git 条件：台账标在途而 git 已有该 W 提交 = 登记滞后，
     告警不拒绝（并发保护不再被自身历史欠账卡死——W954 开工 8 条 FAIL 实证）
  5. 工作树态 —— staged / 未暂存 / 未跟踪 简表
  6. 环境 —— 仓库根校验 + python/pytest/ruff 可用性
  7. 台账 hash 空缺 —— 状态列已收官但 hash 列空/占位、且 git 已有该 W 提交
     ⇒ WARN（W1289·告警不拒绝·不改退出码·不参与 touches 交集拒绝）
  8. 续接可见性 —— 声明 --self W#### 时，TODOS.md §一 与 HANDOVER.md「当前在途」
     必须同步登记该号（W1411·用户 2026-12-04 令：进行中/后续任务随时写进文档，
     中断后可按文档接手）⇒ 缺登记/两处不同步 = FAIL 拒绝开工

用法：
    python scripts/preflight_check.py [--no-fetch] [--touches <逗号分隔的共享文件清单>] [--self W###]

典型动工流（认领 W739 后）：
    python scripts/preflight_check.py --touches "AGENTS.md, docs/agent/pitfalls.md" --self W739

退出码：0=无风险项；1=有风险（fetch 双通道失败 / 取号异常 / touches 交集冲突 / 续接面未登记或未同步 / 不在仓库根）。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils import gate_common as _gc  # noqa: E402

# W1315：共享知识下沉 utils/gate_common（入口只向下引用·消入口互引成环）。
# 下列绑定 = 显式再导出面（测试与旧消费方按 preflight_check.<name> 取用）；
# 实现本体只在 gate_common 一份，禁止在本文件复制。
ROOT = _gc.ROOT
LEDGER = _gc.LEDGER_REL
parse_ledger = _gc.parse_ledger
_split_touches = _gc._split_touches
_locate_status = _gc._locate_status
_locate_touches = _gc._locate_touches

REPO_SLUG = "1273984347/xiyouji"  # GitHub API 降级通道用（W732 实证）
SYSTEM_GIT = r"C:\Program Files\Git\bin\git.exe"


def git_bin():
    """Windows 优先系统 Git（规避 schannel）；其余平台/环境回退 PATH。"""
    return SYSTEM_GIT if os.path.exists(SYSTEM_GIT) else "git"


def run(args, timeout=60):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


# W1160 根修：补「已合并」——兄弟会话以 PR 合并收官的登记形态（W1137/W1147 实证：状态列
# 已写「**已合并（PR #142·8f724d1f）**」而 is_inflight 不识别 ⇒ preflight 每批误报「登记滞后」WARN）。
# W1339（P-11 根修）：补「占位空号」——W1228 起引入的**空号终态**登记形态（W1262 实证：
# 状态列写「占位空号（成果已并入 W1263 收官）」被误判在途 ⇒ touches 假交集拒绝新批开工）。
# W1411：状态词表与在途判定下沉 gate_common（单一来源·第 22 槽共用同一口径）；
# 本文件保留 DONE_PREFIXES 与 is_inflight 公开面（测试与旧消费方按
# preflight_check.is_inflight / DONE_PREFIXES 取用），判定本体只在 gate_common 一份。
DONE_PREFIXES = _gc.DONE_PREFIXES

# W1315：状态列 / touches 列的内容定位与台账解析已下沉 `utils/gate_common.py`
# （`_locate_status_idx` / `_locate_status` / `_locate_touches` / `_split_touches` /
# `parse_ledger`）——本文件只 import，不复制实现（禁按固定下标的取义见 gate_common 注释）。


def _dir_base(tok):
    """目录形态归一：``X/**`` 与 ``X/`` → ``X``；文件路径返回 None。"""
    if tok.endswith("/**") and len(tok) > 3:
        return tok[:-3]
    if tok.endswith("/") and len(tok) > 1:
        return tok[:-1]
    return None


def norm_touch(tok):
    """touches token 语义归一（W1449·纯函数）。

    **分工要说准**：上游 `_split_touches` 已做「全角括号注记整体丢弃」(W903)、
    「反引号包裹解析」(W934)、「多分隔符切分」(W897)、「首尾 strip」——所以真实链路里
    带注记/尾空格**不达本函数即已归一**。本函数是 `touches_conflict` 的**入口防御层**
    （防直接调用方绕过上游），并补两类上游确实不处理的形态：
      ① 反斜杠 ``docs\\x\\**``——Windows 手写/脚本传入，前缀锚定按 ``/`` 判必失败；
      ② 前导 ``./``——``--touches ./scripts/a.py`` 与 ``scripts/a.py`` 字面不等。
    **归一不是放宽**：只会让原本漏掉的真实撞面被发现（判据强度↑）；返回给调用方的
    仍是**原始 token**，便于人读。
    """
    t = (tok or "").strip().strip("`").strip()
    t = t.replace("\\", "/")
    while t.startswith("./"):
        t = t[2:]
    # 尾部括号注记兜底：仅在 `**` 或 `/` 之后出现时剥离（避免误伤 `a(b).py` 这类真实文件名）
    t = re.sub(r"(\*\*|/)\s*[（(].*$", r"\1", t).strip()
    return t


def _prefix_hit(dir_tok, path_tok):
    """目录 token 是否覆盖路径 token（前缀锚定整段 ``X/``·兄弟同名不误报）。

    **W1450**：无尾斜杠的 token（``docs/a``）也当目录候选——只匹配 ``docs/a/`` 前缀，
    兄弟 ``docs/ab.py`` 或以 ``docs/a`` 为文件名的路径都不命中，故不会误报。
    """
    base = _dir_base(dir_tok)
    if base is None:
        base = dir_tok
    if not base:
        return False
    return path_tok == base or path_tok.startswith(base + "/")


def _glob_hit(pat, path):
    """通配 token（含 ``*`` / ``?``）→ 路径匹配（纯函数·W1450）。

    实测漏判：``**/*.py``（裸通配）与 ``scripts/**/x.py``（中间通配）此前走字面比较恒不命中。
    语义：``**`` 跨目录（``.*``）、``*`` 单段（``[^/]*``）、``?`` 单字符（``[^/]``）。
    """
    if '*' not in pat and '?' not in pat:
        return False
    rx = re.escape(pat)
    rx = rx.replace(r'\*\*', '\x00').replace(r'\*', '[^/]*').replace(r'\?', '[^/]')
    rx = rx.replace('\x00', '.*')
    try:
        return re.fullmatch(rx, path) is not None
    except re.error:
        return False


def touches_conflict(inflight_touches, mine):
    """纯函数：在途批次 touches 与本批 touches 的冲突元素清单（空=可并行）。

    **W1449**：入口先 `norm_touch` 归一（反斜杠 / 前导 `./` / 尾部注记兜底）。
    **W1450**：补通配语义（`**/*.py`、`scripts/**/x.py`）与无尾斜杠目录（`docs/a`）。
    命中集返回**原始 token** 供人读；W903 对称前缀语义与「兄弟同名不误报」不变。
    """
    hits = set()
    inf = sorted(set(inflight_touches))
    mn = sorted(set(mine))
    for ra in inf:
        a = norm_touch(ra)
        if not a:
            continue
        for rb in mn:
            b = norm_touch(rb)
            if not b:
                continue
            if (a == b or _prefix_hit(a, b) or _prefix_hit(b, a)
                    or _glob_hit(a, b) or _glob_hit(b, a)):
                hits.update((ra, rb))
    return sorted(hits)


# W935 判据 E：登记类共享面（台账认领行 + 方案报告 README 登记行）——**天然并发**，不得参与
#   touches 交集拒绝。病根：每个批次都要写这两面（登记自己那行）⇒ 交集检查对它们**恒红**
#   ⇒ 纪律在**准入阶段**被架空（实测 W930/W931/W934 三方在途时，任何新批次都撞台账）。
#   保障改由「纯追加 + 精确暂存（update-index --cacheinfo）+ 回填行指纹校验」承担
#   （规范 §11.0 规则二）；硬冲突（其它共享面）仍照旧拒绝。
_REGISTER_SURFACES = ("docs/00-导读/W批次编号对账表.md", "docs/11-方案报告/README.md")


def _is_register_surface(tok: str) -> bool:
    """该 touches token 是否属于登记类共享面（台账 / 方案报告 README）。

    **W1451**：先 `norm_touch` 归一——旧实现直接比对原始串 ⇒ `--touches
    ./docs/00-导读/W批次编号对账表.md` 与反斜杠形态被判「非登记面」⇒ 进硬面拒绝集 ⇒
    与任何在途批的台账声明相撞即**误拒开工**（假红，阻断并行）。与 W1449/W1450 同族：
    判据消费的是归一后的语义形态，不是字面。
    """
    t = norm_touch(tok)
    return any(t == s or t.startswith(s + "/") for s in _REGISTER_SURFACES)


def classify_touch_hits(inflight, mine, self_num=None):
    """本批 touches 分派：硬面拒绝集 + 登记面仅提示集（W1451·纯函数·可测）。

    两层语义（W935 判据 E）：登记类共享面每批必写 ⇒ 若参与交集拒绝，纪律在准入阶段
    被架空；故只 NOTE 不计拒绝，保障改由「纯追加 + 精确暂存 + 回填行指纹」承担。
    返回 (mine_hard, mine_reg, bad, reg_hits)。
    """
    mine_hard = {t for t in mine if not _is_register_surface(t)}
    mine_reg = {t for t in mine if _is_register_surface(t)}
    reg_hits = []
    for r in inflight:
        if r["w"] == self_num:
            continue
        c = touches_conflict(r["touches"], mine_reg)
        if c:
            reg_hits.append((r["w"], sorted(c)))
    return mine_hard, mine_reg, rejection_pairs(inflight, mine_hard, self_num), reg_hits


def duplicate_wnums(rows: list[dict]) -> list[int]:
    """台账中**同一 W 号出现多行**的号列表（W935 判据 A1 · 撞号的机器特征）。

    病根与修正（原判据 A 假定「登记顺序 = 号顺序」）：
      · 真撞号的**可机检特征**是「同一个号被登记了两行」（两方各写一行）；
      · 「本批登记前被更晚的号插队」属**插队**（可接受：先落地者保留·后补登记），
        不是撞号 ⇒ 旧判据把它判 FAIL 会误伤后补登记。
    ⇒ 撞号检测改为「同号多行」；插队改为 NOTE 提醒。
    """
    seen: dict[int, int] = {}
    for r in rows:
        w = r.get("w")
        if isinstance(w, int):
            seen[w] = seen.get(w, 0) + 1
    return sorted(w for w, n in seen.items() if n > 1)


# W821：§8 干扰日志的机器触发点提示（真触发才输出·用户裁决 2026-10-20）。
# 背景：W741 立的两周干扰日志（路线图 §8）自 2026-10-16 起断档 4 天 128 提交零登记，
# 而该期间实际发生 ≥2 次强制触发事件——根因是「该日志无任何机器防线·纯自觉动作」。
# 本提示把「靠人记得写日志」变成「机器在真发生时喊一声」，**不改变任何判定与退出码**。
INTERFERENCE_LOG_HINT = (
    "⚠     并行冲突事件待登记：本次命中机器触发点（§8 日志窗口已于 2026-10-24 收官归档·W922 裁决）"
    "——请在 docs/superpowers/plans/2026-10-14-interference-governance-roadmap.md "
    "的 §8 表追加一行（日期/会话/事件类/共享面/读时状态/写时状态/损失返工）"
)


def interference_log_hint(reason):
    """构造 §8 干扰日志待登记提示行（带命中原因）。返回单行字符串。

    纯函数形态——供 --self-test 与单测直接断言。
    """
    return "%s（命中：%s）" % (INTERFERENCE_LOG_HINT, reason)


def is_inflight(status):
    """在途判定（W1411 起判定本体下沉 `utils.gate_common.is_inflight_status`·单一词表）。

    状态列剥空白/星号后不以「已收官/已闭环/已合并/已让号/已撤销/占位空号」开头即在途
    （W739→W741→W1160→W1339 沿革；回归形态见 test_inflight_* 族）。
    W956 起本判定只答「登记面语义」；是否参与 touches 交集拒绝由 main() 的 git 条件二分裁定
    （台账标在途而 git 已有该 W 提交 = 登记滞后·告警不拒绝）。
    """
    return _gc.is_inflight_status(status)


# W956（P-43-01·WF-08-a）：登记面自愈——「在途」判定加 git 条件。
# 病根（W954 复盘报告 FAM-40 实证）：台账状态列是**声明**不是事实源——8 个陈旧「在途」
# 批次（实为 7 批已落库 + 1 批已停止）的 touches 与新批次交集非空 ⇒ preflight 被**自身的
# 历史欠账**恒红拒绝（并发保护被欠账卡死·本系列第一次开工即 8 条 FAIL）。
# 修法：参与交集拒绝的「在途」须同时满足「台账标在途 AND git 无该 W 提交」；
# 台账标在途但 git 已有提交 ⇒ **登记滞后**——告警不拒绝（不改退出码语义），
# 由该批自己按收官流程回填状态列（ledger_backfill.py --from-git 支持脚本反填）。
# 口径：git 提交识别只认 subject 的批次标签形态——``type(w###):`` 与 scope 段逗号分隔
# 形态 ``type(scope,w###):``（W1211 实测：仓内存在 ``fix(ci,w1191):`` 这类多标签 scope，
# 原正则只认「括号内恰好是 w+数字」⇒ P-43-01 反填对半数批次判不出「无批次标签提交」）
# ——正文/散文里提及别批号（「承接 W###」「W### 教训」）**不计**，
# 防止引用性提及误降真在途批次的 touches 防护。
_RE_COMMIT_TAG = re.compile(
    r"^(?:[0-9a-f]{7,12}\s+)?[a-z0-9._-]+\(([^)]*)\):", re.IGNORECASE)
_RE_SCOPE_WNUM = re.compile(r"^w\d{3,4}$", re.IGNORECASE)
# P-43-01（W1228 根修）：描述段开头 W 形态——``type(scope)?: W#### 主题``。仓内批次提交的
# 既成惯例（W1209 ``chore(repo): W1209 仓库体积治理``·W1210 ``chore(repo): W1210 …``·
# W1226/W1227 同形），原判据只认 scope 段 ⇒ 反填对这类批次判「无批次标签提交」。
# 精确线：**描述段以 W 号开头**才算批次标签——散文提及（「承接 W###」「按 W### 计划」
# 「复盘引用 W###」）描述段不以 W 开头 ⇒ 不计，防误降真在途批次的 touches 防护
# （``chore: 提及 W940 教训`` 这类 W1211 负样本语义保持）。
_RE_DESC_WNUM = re.compile(
    r"^(?:[0-9a-f]{7,12}\s+)?[a-z0-9._-]+(?:\([^)]*\))?:\s*w(\d{3,4})\b", re.IGNORECASE)


def wnum_commit_index(subjects):
    """git log ``%h %s`` 行列表 → {W 号(int): [提交数, 首笔短 hash]}。

    **输入顺序契约（W1272 立）**：``subjects`` 必须按**提交时间正序**（最早一笔在前）
    ——``git log`` 默认倒序输出（最新在前）⇒ 直接喂默认输出会把**末笔**当成首笔
    （W1272 实证：``git log --all`` 倒序 ⇒ 工具取到的"首笔"实为末笔 9774d167f，
    而真首笔是 62f280e0e ⇒ 台账 hash 列（语义=首笔）会被写坏）。
    ⇒ 两个调用方一律加 ``--reverse``；本函数取**首个命中**即首笔。

    批次标签形态（大小写不敏感）——
    ① **首个括号组内逗号分隔的每一项都算批次标签**：``type(w###):`` ·
       ``type(scope,w###):`` · ``type(w###,scope):``；
    ② **描述段开头 W 形态**：``type(scope)?: W#### 主题``（P-43-01·W1228 根修）。
    一笔提交含多个批次标签时**各号各计一笔**（同号在一笔内只计一次，防双形态重复计数）。
    散文形态（「承接 W###」「引用 W### 报告」「…(见 w### 讨论)」）**不计**——
    防误降真在途批次的 touches 防护。
    """
    idx = {}
    for line in subjects or []:
        seen = set()
        m = _RE_COMMIT_TAG.search(line)
        if m:
            for part in m.group(1).split(","):
                token = part.strip()
                if not _RE_SCOPE_WNUM.match(token):
                    continue
                w = int(token[1:])
                if w in seen:
                    continue
                seen.add(w)
                rec = idx.setdefault(w, [0, ""])
                rec[0] += 1
                if not rec[1]:
                    rec[1] = line.split(" ", 1)[0]  # 首列 = %h 短 hash
        md = _RE_DESC_WNUM.match(line.strip())
        if md:
            w = int(md.group(1))
            if w not in seen:
                seen.add(w)
                rec = idx.setdefault(w, [0, ""])
                rec[0] += 1
                if not rec[1]:
                    rec[1] = line.split(" ", 1)[0]
    return idx



def git_log_subjects(git_bin: str, cwd: str = None) -> list:
    """git log --all --reverse --format=%h %s → 行列表（**正序：最早一笔在前**）。

    W1272：``git log`` 默认倒序输出（最新在前）⇒ 直接喂默认输出会让
    ``wnum_commit_index`` 把**末笔**当成首笔（台账 hash 列语义=首笔·W1229 段「末笔格
    批处理」确立）⇒ 顺序契约**单源化**到本函数：两个调用方（preflight_check 的登记
    滞后判定 / ledger_backfill 的自动反填）一律走这里 ⇒ 禁各自手写 --reverse
    （两处各写一次 ⇒ 将来必漂移·同族：判据单源原则）。
    """
    r = subprocess.run([git_bin, "log", "--all", "--reverse", "--format=%h %s"],
                       cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120)
    if r.returncode != 0:
        raise RuntimeError("git log 失败（rc=%s）：%s"
                           % (r.returncode, (r.stderr or "").strip()[:120]))
    return r.stdout.splitlines()

def split_inflight_lagged(inflight_all, committed, self_num=None):
    """登记面在途行二分为 (真在途, 登记滞后)——P-43-01 纯函数形态（供单测直接断言）。

    committed = wnum_commit_index 产物；self 行永不入 lagged（自己的在途行在主流程里
    本就排除出交集检查，lagged 告警只指向**他方**陈旧行）。
    """
    truly, lagged = [], []
    for r in inflight_all:
        if r["w"] != self_num and r["w"] in committed:
            lagged.append(r)
        else:
            truly.append(r)
    return truly, lagged


# W1289：台账「关联 commit」列（hash 列·语义=该批**首笔**提交 hash）的空缺形态判定。
#
# 病根（实证·W1289 批开工前实测）：台账状态列写「已收官」而 hash 列仍是空/占位
# （「—」「—（待回填）」）的批次**静默累积**——现有「登记滞后」判据只管
# 「状态列在途 + git 已有该 W 提交」这一族，对本族（**已收官 + hash 空缺**）
# **完全不告警** ⇒ hash 列长期空缺 ⇒ 台账「W#↔commit 对照」失效。
# 实测已累积 8 行（W1260/W1275/W1276/W1280-W1284）。
#
# 本函数只判「hash 单元格是否处于空/占位形态」（**不复制** ledger_backfill.py 的回填逻辑·
# 也不改它）——归一化口径：剥空白/星号/反引号后为空串·或以破折号类占位符开头·
# 或含「待回填」占位词。
_HASH_PLACEHOLDER_PREFIXES = ("—", "–", "-", "－", "无", "(空)", "（空）")
_HASH_PLACEHOLDER_WORDS = ("待回填",)


def hash_is_unfilled(hash_cell):
    """hash 列是否处于「空/占位」形态（=未回填）。纯函数。

    归一化：剥空白 + 星号 + 反引号（台账 hash 形态含反引号包裹·如 18eebbaca 被反引号包住）
    ⇒ 空串 / 以破折号类占位符开头 / 含「待回填」⇒ 判未回填。
    """
    t = re.sub(r"[\s*`]+", "", hash_cell or "")
    if not t:
        return True
    if any(w in t for w in _HASH_PLACEHOLDER_WORDS):
        return True
    return t.startswith(_HASH_PLACEHOLDER_PREFIXES)


def find_hash_unfilled(rows, committed, self_num=None):
    """纯函数：命中「台账已收官但 hash 列空缺，且 git 已有该 W 批次标签提交」的行。

    W1289（告警不拒绝·与「登记滞后」同为 WARN 级·不改退出码·不参与 touches 交集拒绝）。
    判定三要素**同时**成立才命中：
      ① 状态列已收官——口径**复用** is_inflight（非在途即已收官·含已收官/已闭环/已合并/
         已让号/已撤销）；不另写一套状态词表（单一来源）。
      ② hash 列为空/占位形态（hash_is_unfilled）。
      ③ 该 W 号在 committed（wnum_commit_index 产物）里——**防误报**：
         只读批次无提交是正常态（无提交 ⇒ 无从回填 ⇒ 不该喊）。
    self 行排除：本批自身的行永不入命中集（与 split_inflight_lagged 的 self 语义一致——
    自己的行由本批自己按收官流程回填·preflight 不对自己喊）。
    """
    committed = committed or {}
    out = []
    for r in rows or []:
        w = r.get("w")
        if w == self_num:
            continue
        if is_inflight(r.get("status", "")):
            continue
        if not hash_is_unfilled(r.get("hash", "")):
            continue
        if w not in committed:
            continue
        out.append(r)
    return out




def rejection_pairs(inflight, mine_hard, self_num=None):
    """纯函数：交集拒绝集——排除本批自身（W976 修）。

    旧病根：认领行先入台账后，preflight 复跑时自己的在途行照进拒绝循环，必然
    自撞 FAIL——docstring 与 NOTE 文案都声称「本批自己·交集检查已排除」，代码却
    未排除（W976 实证：认领 W976 后自查即红）。
    """
    bad = []
    for r in inflight:
        if r["w"] == self_num:
            continue
        c = touches_conflict(r["touches"], mine_hard)
        if c:
            bad.append((r["w"], c))
    return bad


def summarize_porcelain(text):
    """porcelain -z 输出 → {staged, unstaged, untracked, items}。"""
    out = {"staged": 0, "unstaged": 0, "untracked": 0, "items": []}
    for item in text.split("\0"):
        if len(item) < 4:
            continue
        status, path = item[:2], item[3:]
        out["items"].append((status.strip() or "??", path))
        if status == "??":
            out["untracked"] += 1
        else:
            if status[0] not in " ?":
                out["staged"] += 1
            if status[1] not in " ?":
                out["unstaged"] += 1
    return out


def step_fetch(git, no_fetch):
    """fetch origin；失败时降级 GitHub API。返回 (ok, 描述行)。"""
    if no_fetch:
        return True, "（--no-fetch 跳过·未核验远端）"
    r = run([git, "fetch", "origin"])
    if r.returncode == 0:
        return True, "OK（系统 Git）"
    try:
        url = f"https://api.github.com/repos/{REPO_SLUG}/commits?sha=main&per_page=1"
        req = urllib.request.Request(url, headers={"User-Agent": "xiyouji-preflight"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp)
        sha = data[0]["sha"][:8]
        msg = data[0]["commit"]["message"].splitlines()[0][:60]
        return True, f"fetch 失败（rc={r.returncode}）→ GitHub API 降级通道：main@{sha} {msg}"
    except Exception as exc:  # noqa: BLE001 — 报告原始异常即可
        return False, f"fetch 失败（rc={r.returncode}）且 API 降级通道失败：{exc}"


def _ruff_version_drift_line(ver_line):
    """W1069 env-sync：ruff 实际版本 vs requirements 声明对拍；不符返回提示行（否则 None）。

    W1158 自 step_env 拆出（宽档 too-many-nested-blocks 6>4 根治·行为零变化）。
    """
    req_p = os.path.join(ROOT, "scripts", "requirements-hashed.txt")
    try:
        import re as _re
        _m = _re.search(r"(?m)^ruff==([\w.]+)", open(req_p, encoding="utf-8").read())
        _want = _m.group(1) if _m else None
        _got = ver_line.split()[-1] if ver_line else ""
        if _want and _got and _got != _want:
            return (f"⚠ ruff 版本漂移：本地 {_got} ≠ requirements {_want}"
                    f"——pip install --require-hashes -r scripts/requirements-hashed.txt 对齐（CI 用声明版·版本差=lint 规则差）")
    except OSError:
        pass
    return None


def step_env():
    """环境核验：返回 (ok, [报告行])。W1158 拆 _ruff_version_drift_line（行为零变化）。"""
    lines = []
    ok = True
    lines.append(f"python（本脚本）={sys.version.split()[0]}")
    # W1014：统一 sys.executable——上方报的是本脚本解释器版本，pytest/ruff 必须用**同一**
    # 解释器测才自洽（原 `py` if which 属「按 PATH 形状挑」·且可能与 sys.version 不同体·AGENTS §4.3）
    launcher = sys.executable
    for name, cmd in (("pytest", [launcher, "-m", "pytest", "--version"]),
                      ("ruff", [launcher, "-m", "ruff", "--version"])):
        try:
            r = run(cmd, timeout=30)
        except Exception:  # noqa: BLE001
            ok = False
            lines.append(f"{name}=不可用（调用异常）")
            continue
        if r.returncode != 0:
            ok = False
            lines.append(f"{name}=不可用（rc={r.returncode}·复跑门禁前需修复）")
            continue
        ver_line = r.stdout.strip().splitlines()[0]
        lines.append(f"{name}={ver_line}")
        # W1069 env-sync（用户批「都可做」）：关键工具实际版本 vs requirements 声明对拍——
        # 本日实证：本地 ruff 0.16.7 vs CI 0.17.3 的版本差令 5 处 lint 红只有 CI 能看见。
        # 只对拍 ruff（其余工具无 ==锁定行）；不符 = WARN（提示对齐，不阻断动工）。
        if name == "ruff":
            drift = _ruff_version_drift_line(ver_line)
            if drift:
                lines.append(drift)
    return ok, lines


def _step_root(problems):
    """0) 仓库根校验。返回 (git, ok)。W1158 自 main 拆出（复杂度 47>15 根治·行为零变化）。"""
    if not os.path.exists(os.path.join(ROOT, "scripts", "batch_cascade.py")):
        print("FAIL  非 xiyouji 仓库根（scripts/batch_cascade.py 缺失）")
        return None, False
    print(f"OK    仓库根：{ROOT}")
    return git_bin(), True


def _step_fetch_and_remote(git, no_fetch, problems):
    """1) fetch / 降级通道 + 2) origin/main 顶部。W1158 自 main 拆出。"""
    fetch_ok, fetch_line = step_fetch(git, no_fetch)
    print(("OK    fetch：") if fetch_ok else "FAIL  fetch：", fetch_line)
    if not fetch_ok:
        problems.append("远端核验失败——撞号风险不可判")
    if no_fetch:
        print("WARN  --no-fetch：远端状态以本地 origin/main 引用为准（可能滞后）")
    r = run([git, "log", "--oneline", "-1", "origin/main"])
    remote_top = r.stdout.strip()[:100] if r.returncode == 0 else "（读取失败）"
    print(f"OK    origin/main 顶部：{remote_top}")


def _load_ledger(problems):
    """3) 对账表读取。返回 ledger dict（失败时空壳 + FAIL 留痕）。W1158 自 main 拆出。"""
    try:
        text = open(os.path.join(ROOT, LEDGER), encoding="utf-8").read()
        return parse_ledger(text)
    except OSError as exc:
        print("FAIL  对账表读取失败：", exc)
        problems.append("对账表不可读")
        return {"max_w": None, "bullet_w": None, "rows": []}


def _step_ledger_numbering(ledger, problems):
    """3) 取号解析与现势 bullet 交叉核验。W1158 自 main 拆出。"""
    if ledger["max_w"]:
        next_free = ledger["max_w"] + 1
        print(f"OK    取号：已认领 max=W{ledger['max_w']} → 下一自由号 W{next_free}（表头规则 max+1）")
        b = ledger["bullet_w"]
        if b == next_free:
            print(f"OK    现势 bullet 交叉核验：W{b} 与 max+1 一致")
        elif b == ledger["max_w"]:
            print(f"NOTE  现势 bullet（W{b}）指向 max 号——该号已认领/进行中窗口（收官 chore 后轮换）")
        elif b is not None and b < ledger["max_w"]:
            # W1228：预留豁免 bullet 系列已碑化（对账表停用块·W737 定「取号唯一依据 = max+1」
            # ·reserve_w.py 为现役取号工具）——末条 bullet 停在 W862 属历史遗迹而非漂移，
            # 降为 NOTE（WARN 只保留给 bullet 超前 max 的真异常·见下支）。
            print(f"NOTE  现势 bullet（W{b}）落后 max=W{ledger['max_w']}——预留豁免 bullet 系列"
                  f"已碑化（W737 起·取号唯一依据 = max+1 + reserve_w），历史 bullet 不再轮换·非漂移")
        else:
            print(f"WARN  现势 bullet（W{b}）与 max+1（W{next_free}）不衔接——人工核对台账")
        print(f"TIP   建议动工批次号 = W{next_free}（认领后先登记对账表再施工）")
    else:
        print("FAIL  取号解析失败（未找到 W 行）")
        problems.append("取号异常")


def _step_collision_and_selfnum(git, ledger, self_num, problems):
    """3.4) 撞号检测（判据 A）+ 取号校验 + 台账脏行提示（判据 B'）。W1158 自 main 拆出。"""
    if ledger.get("rows"):
        _dups = duplicate_wnums(ledger["rows"])
        if _dups:
            print(f"FAIL  撞号检测：台账中同一 W 号出现多行 {_dups}——"
                  "同一个号被两方各登记一行（撞号）·请人工裁决（先落地者保留·另一方让号）")
            problems.append(f"撞号：台账中 W{_dups} 出现多行")
        else:
            print("OK    撞号检测：台账无同号多行（未被两方重复登记）")
    if self_num is not None and ledger.get("rows"):
        _self_row = next((r for r in ledger["rows"] if r["w"] == self_num), None)
        if _self_row is None:
            print(f"NOTE  取号校验：本批 W{self_num} 的认领行尚未登记——"
                  "按新规则应「先登记认领行并提交·再复跑本脚本」")
        elif ledger["max_w"] == self_num:
            print(f"OK    取号校验：W{self_num} 是台账最新登记号（无更晚登记）")
        else:
            _later = sorted(r["w"] for r in ledger["rows"] if r["w"] > self_num)
            print(f"NOTE  取号校验：W{self_num} 之后有更晚的登记号 {_later}——"
                  "本批属**后补登记**（先落地者保留·非撞号）·后续批次请以 max+1 为准")
    _r_led = run([git, "status", "--porcelain", "--", LEDGER])
    if _r_led.returncode == 0 and _r_led.stdout.strip():
        print(f"NOTE  台账工作树有未提交改动（{_r_led.stdout.strip()[:70]}）——"
              "提交时**勿整文件 git add**（会把他方在途行代提交）："
              "用 git update-index --cacheinfo 精确暂存本批行，或用 scripts/ledger_backfill.py 回填")


def _step_touches(git, ledger, args, self_num, problems):
    """3.5) touches 在途盘点 + 交集拒绝（W739）+ git 条件二分（W956·P-43-01）。W1158 自 main 拆出。"""
    inflight_all = [r for r in ledger.get("rows", []) if is_inflight(r["status"]) and r["touches"]]
    # W1272：走 git_log_subjects（正序·最早在前）⇒ 告警里的「首笔」是真首笔。
    try:
        committed = wnum_commit_index(git_log_subjects(git))
    except RuntimeError as exc:
        committed = {}
        print("WARN  git 提交面读取失败（%s）——登记滞后判定退化：全部按真在途从严保护" % exc)
    inflight, lagged = split_inflight_lagged(inflight_all, committed, self_num)
    for lr in lagged:
        _n, _first = committed[lr["w"]]
        print(f"WARN  登记滞后 W{lr['w']}：台账标在途·git 已有 {_n} 笔提交（首笔 {_first}）——"
              "不计入在途拒绝（P-43-01·告警不拒绝）·请按收官流程回填状态列"
              "（ledger_backfill.py --from-git 可脚本反填）")
    if inflight_all:
        for r in inflight_all:
            print(f"NOTE  在途批次 W{r['w']} touches：{', '.join(sorted(r['touches']))}"
                  + ("（本批自己·交集检查已排除）" if r["w"] == self_num else "")
                  + ("（登记滞后·已退出拒绝集）" if any(lr is r for lr in lagged) else ""))
    else:
        print("OK    touches：无在途批次声明 touches（级联面由 batch_cascade 单写路径保护·无需声明）")
    if args.touches:
        mine = _split_touches(args.touches)
        # W935 判据 E：登记类共享面（台账 / 方案报告 README）**排除**出交集拒绝——
        #   每个批次都要写这两面（登记自己那行）⇒ 交集对它们恒红 ⇒ 纪律在准入阶段被架空。
        #   并发保障改由「纯追加 + 精确暂存 + 回填行指纹」承担（规范 §11.0 规则二）。
        # W1451：分派逻辑抽 `classify_touch_hits`（纯函数·可测），此处只消费结果。
        mine_hard, mine_reg, bad, reg_hits = classify_touch_hits(inflight, mine, self_num)
        inflight_others = [r for r in inflight if r["w"] != self_num]
        for w, c in bad:
            print(f"FAIL  touches 交集（在途 W{w}）：{', '.join(c)}——共享文件并行写风险·等对方收官或人工裁决")
            problems.append(f"touches 与在途批次 W{w} 冲突：{', '.join(c)}")
        if reg_hits:
            print("NOTE  登记类共享面命中（台账 / 方案报告 README）："
                  + "；".join("W%d×%s" % (w, ",".join(c)) for w, c in reg_hits)
                  + "——按 §11.0 规则二并发写保障：纯追加 + 精确暂存（update-index --cacheinfo）"
                    "+ 回填行指纹（scripts/ledger_backfill.py）·不计入拒绝")
        # W821：触发③（preflight 交集拒绝）——真触发才提示登记 §8 干扰日志
        if bad:
            print(interference_log_hint("preflight 交集拒绝"))
        if not bad:
            print(f"OK    touches 交集检查：本批声明 {len(mine)} 项·与在途批次（{len(inflight_others)} 个声明方）无交集")
    return committed


def _step_hash_unfilled(ledger, committed, self_num):
    """3.55) 台账 hash 列空缺告警（W1289）——**告警不拒绝**·不改退出码。

    病根（实证）：台账状态列已写「已收官」而 hash 列仍是空/占位（「—」「—（待回填）」）
    的批次**静默累积**——「登记滞后」判据只覆盖「状态在途 + git 已有提交」这一族，
    对本族完全不告警 ⇒ hash 列长期空缺 ⇒「W#↔commit 对照」失效（实测已累积 8 行）。

    口径：命中 = 状态已收官（复用 is_inflight·单一来源）AND hash 列为空/占位
    AND git 已有该 W 批次标签提交（防误报：只读批次无提交是正常态）。
    本批自身行排除（self 语义同 split_inflight_lagged）。
    """
    hits = find_hash_unfilled(ledger.get("rows", []), committed, self_num)
    for hr in hits:
        _hn, _hfirst = committed.get(hr["w"], [0, ""])
        print(f"NOTE  hash 待反填 W{hr['w']}：git 已有该 W 提交（{_hn} 笔·首笔 {_hfirst}）"
              "⇒ 下一批收官链 backfill 步自动反填（W1523 起不物理回填·人工核验用 ledger_backfill.py --from-git）")


def _step_push_debt():
    """3.56) 推送欠账可见化（W1531·前提审计 R5/B2）：ahead>0 → WARN（不拒绝）。

    病根（W1530 实证）：「当前在途 = 无」与 ahead 2 未推送并存——在途锚语义只含
    「开工中批次」，推送欠账无开工面对账位；E-310「收官第 7 步与推送同批」此前只有
    pre-commit ⑤ 提醒位（提交时刻 vs 开工时刻）。本检补开工面可见化：并行会话
    收官未推是合法中间态 ⇒ WARN 不入 problems（不拒绝·不打断认领流程）。
    """
    r = run([git_bin(), "rev-list", "--count", "@{u}..HEAD"])
    if r.returncode != 0:
        print("NOTE  推送欠账：不可判（无上游或 git 异常）")
        return
    n = int(r.stdout.strip() or "0")
    if n <= 0:
        print("OK    推送欠账：ahead=0")
        return
    oldest = ""
    r2 = run([git_bin(), "log", "@{u}..HEAD", "--reverse", "--format=%s"])
    if r2.returncode == 0 and r2.stdout.strip():
        first = r2.stdout.strip().split("\n")[0]
        m = re.search(r"[Ww](\d{4})", first)
        oldest = "·最老笔 W%s" % m.group(1) if m else "·最老笔「%s」" % first[:24]
    print("WARN  推送欠账：ahead=%d%s——E-310 收官与推送同批·下批首推优先清偿" % (n, oldest))


def _step_cascade_lock():
    """3.6) 级联运行锁状态（W991·①层重启）：只提示不拦截。W1158 自 main 拆出。"""
    try:
        import cascade_lock

        _held, _lock_info = cascade_lock.status()
        if _held:
            import time as _t

            print("WARN  级联运行锁活动：%s@%s（%.0f 秒）——共享面正被级联写·此刻的 verify/preflight 读数可能撞中态"
                  % (_lock_info.get("holder"), _lock_info.get("batch"),
                     _t.time() - _lock_info.get("ts", 0)))
    except Exception as _exc:  # noqa: BLE001 — 提示位故障留痕不阻断
        print(f"WARN  级联锁状态不可读（{_exc}）")


_HANDOFF_FACES = ("CHANGELOG.md", "HANDOVER.md", "README.md", "STRUCTURE.md",
                  "docs/00-导读/项目说明.md", ".github/workflows/README.md",
                  "site/index.html", "site/data/cross-time-danmaku.html",
                  "site/data/tag-cloud.html", "site/dukou-engine.html",
                  "AGENTS.md", "CITATION.cff", "scripts/output/file-index.md")


def reservation_issues(reserved, self_num):
    """#16（W1453）：开批先预约——本批号须在有效预约集中。纯函数，可单测。

    预约表在 `tmpe/_w_reservations.json`（不入库）⇒ CI / 浅检出读到空表时**不报**
    （不可判 ≠ 违规）。本地有表却缺本号 ⇒ 说明跳过了 `reserve_w.py reserve`
    ⇒ 并行会话撞号风险（W1039/W1040 实证：两会话同取一号）。
    """
    if self_num is None or not reserved:
        return []
    if int(self_num) not in reserved:
        return ["W%d 未在有效预约表中——开批须先跑 python scripts/reserve_w.py reserve" % int(self_num)]
    return []


def read_reservations(path=None):
    """读有效预约集（TTL 内）→ {W 号:int}。表缺失/不可读 ⇒ 空集（调用方据此判「不可判」）。"""
    p = path or os.path.join(ROOT, "tmpe", "_w_reservations.json")
    if not os.path.isfile(p):
        return set()
    try:
        with open(p, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return set()
    if not isinstance(data, dict):
        return set()
    now = time.time()
    out = set()
    for key, val in data.items():
        try:
            w = int(str(key).lstrip("Ww"))
        except ValueError:
            continue
        ts = val.get("ts", 0) if isinstance(val, dict) else 0
        if not ts or now - ts < 24 * 3600:
            out.add(w)
    return out


def _step_resume_visibility(self_num, problems):
    """3.45) 续接可见性（W1411·用户 2026-12-04 令）：开工即登记·两处同步。

    用户原令：「进行中的任务和后续要进行的任务，都必须随时写进文档并同步更新
    HANDOVER 和 TODOS，避免突然中断任务后不能随时接手中断任务。」
    判据（声明 --self W#### 时硬判）：TODOS.md §一 有该号条目 AND HANDOVER.md
    「当前在途」锚点含该号 AND 两处集合相等——缺一即 FAIL（未登记不得开工：
    开工后中断则文档无断点，接手方无从恢复）。
    """
    if self_num is None:
        print("NOTE  续接可见性：未声明 --self，跳过开工登记核对（建议始终带 --self）")
        return
    try:
        hand = open(os.path.join(ROOT, "HANDOVER.md"), encoding="utf-8").read()
    except OSError as exc:
        print(f"FAIL  续接可见性：HANDOVER 不可读（{exc}）")
        problems.append("续接面不可读（HANDOVER.md）")
        return
    # W1521：在途状态唯一落 HANDOVER（TODOS 只承载后续队列）——检查收敛为单源。
    inflight = _gc.parse_handover_inflight(hand)
    if inflight is None:
        issues = ["HANDOVER.md 缺「当前在途 = 无|W####」锚点行"]
    elif self_num not in inflight:
        issues = [f"HANDOVER.md「当前在途」未含 W{self_num}"]
    else:
        issues = []
    if issues:
        for ln in issues:
            print("FAIL  续接可见性：" + ln)
        problems.append("续接面未登记（HANDOVER 单源·W1521 收敛）")
    else:
        print(f"OK    续接可见性：W{self_num} 已在 HANDOVER「当前在途」登记")


def _step_batch_hygiene(self_num, problems):
    """3.46) 批次卫生三检（W1581·用户令「为什么一直出现不解决」）：
    ① TODOS/HANDOVER 头行主题禁 ·（· 是条目分隔符·主题含 · 会被切分）
    ② spec 文件名精确断言（_w<N>_spec.json 不存在 → 51 槽静默跳过判据）
    ③ 台账认领行存在性（认领缺失 preflight 只 WARN → 收官 chain_sync 才炸）
    三项均由本会话 W1577-W1580 实证违反·升格为 preflight 开工硬判。"""
    issues = []
    # ① 头行主题禁 ·
    for doc, label in [("TODOS.md", "TODOS"), ("HANDOVER.md", "HANDOVER")]:
        fp = os.path.join(ROOT, doc)
        if not os.path.isfile(fp):
            continue
        for i, ln in enumerate(open(fp, encoding="utf-8", errors="ignore").read().splitlines(), 1):
            if "最后更新：" not in ln:
                continue
            entries = re.findall(r"（W\d{3,4}[^）]*）", ln)
            for e in entries:
                if "·" in e:
                    issues.append(f"{label} 头行 L{i} 主题含分隔符 ·（会被切条目）：{e[:40]}")
    # ② spec 文件名精确断言（--self 时检查）
    if self_num is not None:
        spec = os.path.join(ROOT, "scripts", "output", f"_w{self_num}_spec.json")
        if not os.path.exists(spec):
            issues.append(f"scripts/output/_w{self_num}_spec.json 不存在（spec 文件名必须精确 _w<N>_spec.json·带尾缀会导致 51 槽静默跳过）")
    # ③ 台账认领行存在性
    if self_num is not None:
        ledger_fp = os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md")
        ledger = open(ledger_fp, encoding="utf-8", errors="ignore").read() if os.path.isfile(ledger_fp) else ""
        if f"| W{self_num} |" not in ledger:
            issues.append(f"台账无 W{self_num} 认领行（append-claim 须在开工前执行）")
    if issues:
        for x in issues:
            print(f"FAIL  批次卫生：{x}")
        problems.append("批次卫生三检未过（W1581·头行禁·+spec 文件名+认领行）")
    else:
        print("OK    批次卫生三检通过（头行无 ··spec 文件名精确·认领行在位）")


def _step_ledger_edition(problems):
    """3.47) 台账「CHANGELOG 版段」列不得留占位（W1427）。

    病因（本批实证）：**六批连续**都往该列填 `—（待回填）` 并从未回填（实测 42 行占位）。
    列名是「CHANGELOG 版段」，而 CHANGELOG 的段标题就是 `### W####` ⇒ 该列应填**本行 W 号**。
    只对**已收官**行硬判（在途行允许空：CHANGELOG 段可能尚未写）。
    """
    try:
        text = open(os.path.join(ROOT, LEDGER), encoding="utf-8").read()
    except OSError as exc:
        print(f"FAIL  台账版段：对账表不可读（{exc}）·判据未执行")
        problems.append("对账表不可读（版段判据）")
        return
    rows = [ln for ln in text.split("\n") if ln.startswith("| W")]
    bad = []
    for ln in rows:
        cells = [c.strip() for c in ln.split("|")]
        if len(cells) < 6:
            continue
        wid, edition, status = cells[1], cells[4], cells[5]
        if not re.fullmatch(r"W\d{4}", wid):
            continue
        if "已收官" not in status:
            continue
        if not re.fullmatch(r"W\d{4}", edition):
            bad.append(wid)
    if bad:
        print(f"FAIL  台账版段：{len(bad)} 行已收官但「CHANGELOG 版段」列非 W 号"
              f"（占位/空·首例 {bad[0]}）")
        problems.append("台账「CHANGELOG 版段」列留占位（应填本行 W 号）")
    else:
        print(f"OK    台账版段：已收官行 {len(rows)} 条的版段列均为 W 号，无占位")


def _step_legacy_links(problems):
    """3.46) 交接三层一致性（W1426·用户 2026-12-07 令）——补 §3.1 的第 3、4 条硬规则。

    用户原令：「遗留总账难道不是已经被 TODOS 和 HANDOVER 冲突了吗？进行中的任务和后续要进行的任务
    必须写进 HANDOVER 和 TODOS，严格避免出现突然中断任务后，不能随时继续接手中断任务进行后续。」
    ⇒ 总账自称「唯一可见账本」而其「计划批次」列承载队列 ⇒ 与 TODOS 职责重叠。
    本判据只守「指针不悬空、账本不沉底」两条：
      ③ TODOS / HANDOVER 引用的 L-xx 必须在总账存在（接手方按号查得到）
      ④ 总账里**未闭合**的 L-xx 必须在 TODOS 出现（否则账上写着「下一批」，队列里没有条目）
    """
    try:
        todos = open(os.path.join(ROOT, "TODOS.md"), encoding="utf-8").read()
        hand = open(os.path.join(ROOT, "HANDOVER.md"), encoding="utf-8").read()
        ledger = open(os.path.join(ROOT, "docs", "00-导读", "遗留总账.md"),
                      encoding="utf-8").read()
    except OSError as exc:
        print(f"FAIL  交接三层：三份交接面不可读（{exc}）")
        problems.append("交接三层不可读（TODOS / HANDOVER / 遗留总账）")
        return
    ledger_ids = set(re.findall(r"\*\*(L-\d{2})\*\*", ledger))
    if not ledger_ids:
        print("FAIL  交接三层：总账未解析出任何 L-xx 编号（判据未执行）")
        problems.append("总账未解析出 L-xx（判据未执行）")
        return
    # 未闭合面按**章节**取：「一、未清偿项」段内且未标 ✅ 的行——不靠行内字样去猜
    #   （W1426 实证：已清偿表本无「状态」列 ⇒ 按字样判会把已清偿项误算成未闭合）。
    open_ids = set()
    seg = ledger
    i_one = ledger.find("## 一、未清偿项")
    i_two = ledger.find("## 二、已清偿项")
    if i_one >= 0 and i_two > i_one:
        seg = ledger[i_one:i_two]
    for line in seg.split("\n"):
        m = re.search(r"\*\*(L-\d{2})\*\*", line)
        if m and "已闭合" not in line:
            open_ids.add(m.group(1))
    referenced = set(re.findall(r"L-\d{2}", todos + hand))
    dangling = sorted(referenced - ledger_ids)
    silent = sorted(open_ids - set(re.findall(r"L-\d{2}", todos)))
    issues = []
    for i in dangling:
        issues.append(f"{i} 被 TODOS/HANDOVER 引用但总账无此号（悬空引用）")
    for i in silent:
        issues.append(f"{i} 在总账未闭合但 TODOS 无对应条目（账本沉底·中断后接不上）")
    # W1555：总账自身完整性——L 号唯一 + §一 标题计数 == 实有未闭合行（原 L-21 重号 + 标题「当前 0 项」
    # 与手工维护脱节均曾静默通过）
    for lid in sorted(ledger_ids):
        cnt = len(re.findall(r"\*\*" + re.escape(lid) + r"\*\*", ledger))
        if cnt > 1:
            issues.append(f"{lid} 在总账重号 {cnt} 次（每个欠账编号唯一，重号会让未闭合/已闭合判定串面）")
    m_cnt = re.search(r"## 一、未清偿项（当前 (\d+) 项）", ledger)
    if m_cnt and int(m_cnt.group(1)) != len(open_ids):
        issues.append(
            f"总账「一、未清偿项（当前 {m_cnt.group(1)} 项）」与实有未闭合行 {len(open_ids)} 项不一致")
    if issues:
        for ln in issues:
            print("FAIL  交接三层：" + ln)
        problems.append("交接三层指针不一致（文档规范 §3.1 规则 3/4）")
    else:
        print(f"OK    交接三层：总账 {len(ledger_ids)} 条（未闭合 {len(open_ids)}）· "
              f"引用 {len(referenced)} 个 L 号，无悬空、无沉底")


def _step_worktree(git):
    """4) 工作树态 + W982 手搓前置劝导（只提示不拦截）。W1158 自 main 拆出。"""
    r = run([git, "status", "--porcelain", "-z"])
    tree = summarize_porcelain(r.stdout)
    print(f"OK    工作树：staged={tree['staged']} 未暂存={tree['unstaged']} 未跟踪={tree['untracked']}")
    for status, path in tree["items"][:8]:
        print(f"       [{status}] {path}")
    # W982 三层方案③：手搓前置劝导——工作树含级联面未提交改动即提示走 batch_cascade
    # （只提示不拦截·W822 语义；中文路径经 core.quotepath=false 二次取数防转义漏配）
    try:
        _r2 = run([git, "-c", "core.quotepath=false", "status", "--porcelain", "-z"])
        _dirty = {it[1] for it in summarize_porcelain(_r2.stdout)["items"] if it[0] != "??"}
        _hit = sorted(_dirty & set(_HANDOFF_FACES))
        if _hit:
            print("NOTE  手搓劝导：工作树含级联面未提交改动 "
                  + ", ".join(_hit[:3]) + ("…共 %d 项" % len(_hit) if len(_hit) > 3 else "")
                  + "——版本面请走 batch_cascade 级联（手搓破坏锚点实证 W955/W961/W963·C7 门禁已在开工面把守）")
    except Exception as _exc:  # noqa: BLE001 — 劝导故障留痕不阻断（W822 语义）
        print(f"NOTE  手搓劝导不可用（{_exc}）")
    if len(tree["items"]) > 8:
        print(f"       ……另 {len(tree['items']) - 8} 项")


def _step_review_trigger(git, problems):
    """5.5) 复盘触发器提示位（W956·P-43-02）——提示不拦截；超阈 1 倍升格 FAIL（W1164 用户裁决）。"""
    # WARN 档语义（W822）保留：阈值内只输出提示行·故障降级 WARN 不阻断但禁静默跳过。
    # W1164 硬拦：任一维度 ≥ 2×阈值（6 天/60 批/160 提交）⇒ FAIL 进 problems（实证：
    # 复盘 WARN 债单超阈约一倍才被清偿——提示档对「重要不紧急」欠账无强制力）。
    try:
        import check_review_trigger as _crt

        for _line in _crt.notice_lines(git):
            print(("WARN  " if _line.startswith("⚠") else "NOTE  ") + _line)
        if _crt.hard_triggered_today(git):
            print("FAIL  复盘欠账超阈 1 倍（W1164 硬拦）——先认领复盘批（落盘复盘报告+登记面可见）再开新批")
            problems.append("复盘触发器超阈 1 倍（W1164 硬拦·清偿=复盘批）")
    except Exception as _exc:  # noqa: BLE001 — 提示位兜底（W822 语义）
        print(f"WARN  复盘触发器不可用（{_exc}）——本回合跳过复盘周期提示")


def _step_size_budget(problems):
    """5.6) 治理文档体积窗口（W960）——硬判据：超窗 FAIL 拦截开工。W1158 自 main 拆出。"""
    # 修法唯一 = scripts/archive_segments.py 归档（守恒断言五道）；门禁故障降级 WARN 禁静默跳过。
    try:
        import check_doc_size_budget as _dsb

        _dsb_fails, _dsb_lines = _dsb.gate_lines()
        for _line in _dsb_lines:
            print(("FAIL  " if "超窗!" in _line else "NOTE  ") + _line)
        for _f in _dsb_fails:
            problems.append(_f)
    except Exception as _exc:  # noqa: BLE001 — 判据不可执行须留痕（W809 fail-closed 族）
        print(f"WARN  体积窗口门禁不可用（{_exc}）——本回合跳过（禁静默·W960 建置纪律）")


def _step_gov_claims():
    """5.7) 治理文档数字断言对账提示位（W967·报告型 WARN 不拦截）。W1158 自 main 拆出。"""
    try:
        import check_gov_doc_claims as _gdc

        _gdc_lines, _gdc_fails = _gdc.check()
        for _line in _gdc_lines:
            print("NOTE  " + _line)
        for _f in _gdc_fails:
            print("WARN  " + _f)
    except Exception as _exc2:  # noqa: BLE001 — 提示位故障留痕不阻断
        print(f"WARN  数字断言对账器不可用（{_exc2}）——本回合跳过（禁静默）")


def _step_audit_trigger(problems):
    """5.75) 对抗式审查触发器（W1000）：≥20 批提示；≥40 批 FAIL（W1164 硬拦）。W1158 自 main 拆出。"""
    # 模板见 docs/agent/adversarial-audit-prompt.md；W1164：超阈 1 倍升格硬拦（85 批实证 WARN 失灵）。
    try:
        import check_audit_trigger as _cat

        for _line in _cat.notice_lines():
            print(("WARN  " if _line.startswith("⚠") else "NOTE  ") + _line)
        _lt, _la = _cat.ledger_text_for_preflight()
        if _cat.hard_triggered(_lt, _la):
            print("FAIL  对抗审查超阈 1 倍（W1164 硬拦）——先按 adversarial-audit-prompt 派发 subagent"
                  "（登记行写 token「对抗审查已派发」）再开新批")
            problems.append("对抗审查触发器超阈 1 倍（W1164 硬拦·清偿=派发+token）")
        if _cat.calibration_hard_triggered(_lt, _la):
            print("FAIL  对抗审查模板校准超阈 1 倍（W1514 硬拦）——复核 docs/agent/adversarial-audit-prompt.md"
                  " 检查项并更新「上次校准：W####」，再开新批")
            problems.append("对抗审查模板校准超阈 1 倍（W1514 硬拦·清偿=复核模板并刷新校准戳）")
    except Exception as _exc3:  # noqa: BLE001 — 提示位故障留痕不阻断
        print(f"WARN  对抗审查触发器不可用（{_exc3}）——本回合跳过（禁静默）")


def _step_backlog_trigger(problems):
    """5.8) Backlog 触发器（W1021）：≥25 批提示；≥50 批 FAIL（W1164 硬拦）。W1158 自 main 拆出。"""
    # 判据与对抗审查触发器同族（token 认状态列 / 取 max 不取文件序 / 归档同扫）。
    try:
        import check_backlog_review as _cbr

        for _line in _cbr.notice_lines():
            print(("WARN  " if _line.startswith("⚠") else "NOTE  ") + _line)
        _lt2, _la2 = _cbr.ledger_text_for_preflight()
        if _cbr.hard_triggered(_lt2, _la2):
            print("FAIL  Backlog 对账超阈 1 倍（W1164 硬拦）——先按 git 与测试实况核 HANDOVER Backlog"
                  "并在注记写 token「Backlog 对账已执行」再开新批")
            problems.append("Backlog 触发器超阈 1 倍（W1164 硬拦·清偿=对账注记）")
    except Exception as _exc4:  # noqa: BLE001 — 提示位故障留痕不阻断
        print(f"WARN  Backlog 对账触发器不可用（{_exc4}）——本回合跳过（禁静默）")


def _step_periodic_ops(problems):
    """5.9) 周期运维到期机器哨（W1517）：逾期 WARN；逾期 ≥30 天 FAIL 硬拦。"""
    try:
        import check_periodic_ops as _cpo

        _lines, _hards = _cpo.run_check()
        for _line in _lines:
            print(("WARN  " if _line.startswith("⚠") else "NOTE  ") + _line)
        if _hards:
            print("FAIL  周期运维义务逾期 ≥30 天（W1517 硬拦）——执行该义务或按清单在 HANDOVER §零登记阻塞")
            problems.append("周期运维到期超 30 天硬拦（清偿=执行义务或 HANDOVER §零登记）")
    except Exception as _exc5:  # noqa: BLE001 — 提示位故障留痕不阻断
        print(f"WARN  周期运维到期检查不可用（{_exc5}）——本回合跳过（禁静默）")


def main():
    ap = argparse.ArgumentParser(description="批次开工前置核验（S-33）")
    ap.add_argument("--no-fetch", action="store_true", help="跳过 fetch（离线/已核验时）")
    ap.add_argument("--touches", default="",
                    help="本批计划手工修改的共享文件清单（逗号分隔）——与在途批次 touches 取交集，"
                         "非空即拒绝并行（级联面由 batch_cascade 单写路径保护·无需声明）")
    ap.add_argument("--self", dest="self_w", default="",
                    help="本批 W 号（如 W739）——交集检查时排除自己的认领行（自己的 touches 不挡自己）")
    args = ap.parse_args()

    problems = []
    print("== 批次开工前置核验（preflight_check · S-33）==")

    # 0) 仓库根校验
    git, root_ok = _step_root(problems)
    if not root_ok:
        return 1

    # 1) fetch / 降级通道 + 2) origin/main 顶部
    _step_fetch_and_remote(git, args.no_fetch, problems)

    # 3) 对账表读取 + 取号
    ledger = _load_ledger(problems)
    _step_ledger_numbering(ledger, problems)

    # 3.4) 撞号检测 + 取号校验 + 台账脏行提示（W931 判据 A/B'·细则见函数注释）
    _sn = args.self_w.strip().lstrip("Ww")
    self_num = int(_sn) if _sn.isdigit() else None
    _step_collision_and_selfnum(git, ledger, self_num, problems)

    # 3.45) 续接可见性（W1411·用户 2026-12-04 令）：开工即登记 TODOS §一 + HANDOVER 在途
    _step_resume_visibility(self_num, problems)
    # 3.46) 批次卫生三检（W1581·头行禁·+spec 文件名+认领行）
    _step_batch_hygiene(self_num, problems)

    # 3.47) 开工原子事务交叉校验（W1589·方案 §5.3 双保险②）：台账在途认领行必须
    # 伴随同号 claimed 事件（abandoned 封存行不在在途面）——旧路径绕行=红。
    try:
        import tx_reserve as _txr
        _viol = _txr.check_claimed_events(
            os.path.join(ROOT, "docs", "00-导读", "W批次编号对账表.md"),
            os.path.join(ROOT, "scripts", "output", "_batch_events.jsonl"))
        if _viol:
            for _w in _viol:
                print("FAIL  开工原子事务交叉校验：W%d 在途认领行无同号 claimed 事件"
                      "（旧路径绕行=红·请改用 scripts/tx_reserve.py）" % _w)
            problems.append("开工原子事务交叉校验未过（§5.3 双保险②）")
        else:
            print("OK    开工原子事务交叉校验通过（在途认领行全部伴随 claimed 事件）")
    except ImportError as _e:
        print("NOTE  3.47 交叉校验跳过（tx_reserve 不可用：%s）" % _e)

    # 3.48) 派生视图对拍（W1590·Phase 3）：状态机事件日志 → HANDOVER 在途锚点/台账状态列
    # 派生值与现行文档必须三方一致（derive_views.check 同源判据·epoch 不追溯事件层前）。
    try:
        import derive_views as _dv
        _dv_issues = _dv.check_repo(ROOT)
        if _dv_issues:
            for _it in _dv_issues:
                print("FAIL  派生视图对拍：%s" % _it)
            problems.append("派生视图对拍未过（3.48·HANDOVER 在途/台账状态↔状态机事件）")
        else:
            print("OK    派生视图对拍通过（HANDOVER 在途↔台账状态↔状态机事件 三方一致）")
    except Exception as _e:  # 判据不可用 fail-closed（不得静默跳过）
        print("FAIL  3.48 派生视图对拍判据不可用（%s）" % _e)
        problems.append("派生视图对拍判据不可用（fail-closed）")

    # 3.455) 开批先预约（#16·W1453）：本批号须在有效预约集中（表缺失=不可判，不报）
    _rsv = read_reservations()
    _rsv_issues = reservation_issues(_rsv, self_num)
    for _i in _rsv_issues:
        print("FAIL  " + _i)
        problems.append(_i)
    if self_num is not None and not _rsv:
        print("NOTE  开批预约：#16 不可判（tmpe/_w_reservations.json 缺失或已过期）")
    elif not _rsv_issues:
        print("OK    开批预约：W%d 在有效预约集中" % (self_num or 0))

    # 3.46) 交接三层一致性（W1426）：L-xx 指针不悬空 + 总账未闭合项不沉底
    _step_legacy_links(problems)

    # 3.47) 台账「CHANGELOG 版段」列不得留占位（W1427·六批连续漏填实证）
    _step_ledger_edition(problems)

    # 3.5) touches 在途盘点 + 交集拒绝（W739）+ git 条件二分（W956·P-43-01）
    _committed = _step_touches(git, ledger, args, self_num, problems)

    # 3.55) 台账 hash 列空缺告警（W1289）——告警不拒绝·不改退出码·不参与 touches 交集拒绝
    _step_hash_unfilled(ledger, _committed, self_num)

    # 3.56) 推送欠账可见化（W1531·前提审计 R5/B2）——WARN 不拒绝·不改退出码
    _step_push_debt()

    # 3.6) 级联运行锁状态（W991·①层重启）
    _step_cascade_lock()

    # 4) 工作树态 + 手搓劝导（W982）
    _step_worktree(git)
    # W821 注：原拟的「触发①（开工 git status 发现非本会话变更）」已按用户裁决删除
    # （2026-10-20）——preflight 内无法可靠区分「本会话变更」与「他方变更」
    # （工作树里的已暂存件可能来自并行会话），按「staged>0 即提示」会在正常态误报，
    # 变成常态噪音。现役触发点只剩两个判据精确者：
    #   ② safe_commit ref-lock 竞争触发重试（safe_commit.py）
    #   ③ preflight touches 交集拒绝（本文件·上方）

    # 5) 环境
    env_ok, env_lines = step_env()
    for line in env_lines:
        print(("OK    " if env_ok else "WARN  ") + line)
    if not env_ok:
        problems.append("环境缺件（pytest/ruff）")

    # 5.5) 复盘触发器 + 5.6) 体积窗口（硬判据） + 5.7/5.75/5.8) 提示位族
    _step_review_trigger(git, problems)
    _step_size_budget(problems)
    _step_gov_claims()
    _step_audit_trigger(problems)
    _step_backlog_trigger(problems)
    _step_periodic_ops(problems)

    print("== 结论 ==")
    if problems:
        for p in problems:
            print("FAIL  " + p)
        return 1
    print("PREFLIGHT PASS——无风险项，可动工（认领流程：对账表登记 → 施工）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
