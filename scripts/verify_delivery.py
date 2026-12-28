#!/usr/bin/env python3
"""
verify_delivery.py — 零依赖交付校验门禁（Senior Developer 设立）

解决两类工程顽疾：
  1) 「旧疾」：单文件连续多次 Edit 时描述段丢失 → 校验文档均含最新版本号 + W### 里程碑 token。
  2) 「范围漂移」：已评审/已记录 scope 之外又发生了改动（如 html 里出现 W334 标记但文档只记到 W333）
     → 校验 site/dukou-engine.html 中引用的所有 W### 是否都已在文档中记录。

降级六文档同步（W393）：
  - 核心 2 份（CHANGELOG.md / HANDOVER.md）= 跨 session 连续性真载体，缺失 v/W 仍【阻断】。
  - W1521：辅助 4 份的版本行检查随级联面收缩退役（四份文件冻结为快照不再每批推进），
    仅核心 2 份（CHANGELOG/HANDOVER）保留对拍。

动态期望版本（W518）：六文档同步的期望 v/W 不再锚定 dukou-engine.html 页脚（滞后型
  手工工件，辅助文档升版后必现"不含旧版"噪音 WARN），改为动态取 CHANGELOG 倒序首个
  版段（现役段）；页脚自身降级为新鲜度被检对象，落后现役段仅【WARN 不阻断】。

fail-closed 委派语义（W831·用户批准修 B1/B2·CLAUDE.md 第 10 条授权）：门禁子进程崩溃/
  超时/输出不可解析/汇总结构缺失 = 判据不可执行 → 一律 FAIL。原 _run_simple_gate 异常记
  WARN、a11y 段 JSON 解析失败记 OK，使「从未通过的门禁」伪装「通过」、整轮仍报核心全部
  通过 + exit 0（T03 审查实证·本轮根除）；唯一例外为 Gate.missing_warn 登记的运行期缺失
  降级（W424 M2·仅 2 个 node 段·显式 opt-in）。

零依赖：仅标准库。可直接运行：
  python scripts/verify_delivery.py            # 静态校验（提交前门禁）
  python scripts/verify_delivery.py --health   # 额外探测 RAG /health（环境项，仅告警不阻断）

退出码：核心 FAIL 1；仅辅助 WARN 0。可直接挂到 .git/hooks/pre-commit（辅助 WARN 不再阻断提交）。

结构（W728 重构：原 905 行单体 main() 拆为五层·行为与输出逐字节不变；
  W1530 段间并行：main() = 串行序章（11 内联段）→ 并行主体（委托段·普通/浏览器双池限流）
  → 段缓冲按声明序回放 → 收尾，报告行序列与串行版逐行等价）：
  模块级常量 → scope 分级工具 → 版本解析工具 → _Reporter/_GateContext（上报与执行态）
  → 并行编排工具（_Task/_run_body/_check_parallel_premise）
  → 门禁参数表（_SimpleGate×18 / _StrictGate×34·委托合计 52）→ 通用 runner×2 → 13 个段函数
  → 收尾三函数 → main() 编排（执行序 == EXPECTED_SECTION_NAMES 声明序·段自洽锁对账；
    段数以 len(EXPECTED_SECTION_NAMES) 运行时实读为准，本文不写死数字——S-1 前提订正）。

并发旋钮（W1530）：`--jobs N` / `--browser-jobs N`（或 VERIFY_JOBS / VERIFY_BROWSER_JOBS），
  `--jobs 1` 即完全串行基准轨（等价性对拍的左半边）；段名由调用点显式传给 ctx.run，
  运行期仓库面一旦变化由「并行前提哨」判红（委托段必须是纯读函数这一前提的机器守卫）。
"""

import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

from doc_areas import AREA_DIRS, count_content_md

# S-2（W1370）：保留真实 subprocess.run 引用。原实现用全局猴补丁
# `subprocess.run = self._scoped_run` 做 scope 短路，副作用是任何模块的 subprocess 调用都被拦截，
# 且调试时 `subprocess.run` 的行为与直觉不符。
# W1386：三行 import（urllib.request/typing/doc_areas）原落在 _RAW_RUN 之后（E402 ×3·
# CI Code Quality 存量红）——经用户批准上移至顶部 import 块（语义零变化·import 在模块
# 加载时执行与位置无关；doc_areas 为 scripts/ 本地模块，sys.path[0] 即 scripts/）。
_RAW_RUN = subprocess.run

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(_HERE, ".."))  # scripts/.. = 项目根 xiyouji

# 降级六文档同步（W393·W1521 收敛）：核心 2 份硬门禁；辅助 4 份版本行检查退役（冻结快照）
# W413 修正（2026-08-09）：严格审查后交接文档恢复入库（无敏感内容），恢复为核心硬门禁
# 门禁段自洽锁声明（VERIFY_SECTIONS·W663/T3）：下方名单 == main() 内阻断门禁段标记，
# 每段段首 section(name) 上报、收尾断言缺段即红——防「段被删/注释后其余全绿」的假象。
EXPECTED_SECTION_NAMES = [
    "期望版本",
    "dukou页脚",
    "六文档同步",
    "范围漂移",
    "A4计数",
    "A1-A6计数",
    "学术引用",
    "A1导航",
    "docs链接",
    "sitemap覆盖",
    "内嵌回退",
    "双源漂移",
    "CSP漂移",
    "腐蚀插件",
    "内联语法",
    "CSS平衡",
    "token覆盖",
    "动效禁令",
    "a11y对比",
    "INLINED完整",
    "动态链接",
    "治理契约",
    "索引健康",
    "元信息块",
    "术语一致",
    "引文核验",
    "图表自洽",
    "数据一致",
    "SEOhead",
    "可引用性",
    "设计令牌对账",
    "色盲安全",
    "降级声明",
    "文档口径",
    "CLAUDE速查",
    "head内容",
    "CSS变量引用",
    "声明分隔",
    "孤立选择",
    "kpi基类",
    "内嵌残留",
    "时间线双源",
    "chapter双源",
    "AGENTS分层",
    "脚本覆盖",
    "可视化数据",
    "英文站",
    "入口索引",
    "搜索索引",
    "性能影子",
    "计划方案合规",
    "契约门禁",
    "发布镜像",
    "快照对拍",
    "md路径字面",
    "朱砂实底",
    "GSAP写法",
    "仓库布局",
    "提交范围",
    "图表中英对拍",
    "坑表编号唯一",
    "PowerShell解析",
    "CSP增量漂移",
    "CSS变量自引用",
    "动效守卫覆盖",
    "design 资产清单",
    "tooltip 多行间距",
    "数据集溯源",
    "reader完整性",
    "数据集清单",
    "移动视口",
    "导航一致性",
    "数据徽标",
    "统计事件契约",
    "模板结构契约",  # W1178：第 69 槽·恒跑——读 1 HTML·毫秒级
    "dashboard KPI",  # W1170：恒跑——读 1 HTML + 1 JSON·毫秒级
    "产物服务地址",  # W1208：第 70 槽·恒跑——扫产物面服务端地址·秒级
    "占位符哈希载体",  # W1210：第 71 槽·恒跑——占位符不得落在 CSP 哈希载体上·秒级
    "emoji残留棘轮",  # W1232：第 72 槽·恒跑——静态残留基线棘轮（只降不升）·秒级
    "readerRSS新鲜度",  # W1232：第 73 槽·恒跑——reader/RSS 产物新鲜度（git 视角）·秒级
    "治理文档体积窗口",  # W1232：第 74 槽·恒跑——P2-4 升格（体积阈值/段行密度硬判据）·秒级
    "明暗两态截图差异",  # W1264：第 75 槽·恒跑——E-245 机器化（底色读数 + 字节数双校验）·分钟级
    "公共层样式覆盖率",  # W1264：第 76 槽·恒跑——样式治理棘轮（现役 113/953=11.9% 宽口径）·秒级
    "视觉身份判据",  # W1264：第 77 槽·恒跑——E-250 机器化（暖承载/冷数据配比·现役 56.1%）·秒级
    "EN数据源隔离",  # W1265：第 78 槽·恒跑——EN 页不得指向中文数据集（存量冻结）·秒级
    "回退块保真",  # W1265：第 79 槽·恒跑——回退块不得为 mock·条目数须等于真值·秒级
    "SVG文字对比度",  # W1265：第 80 槽·恒跑——SVG 文字对比度 ≥ 3:1（采信探针报告）·秒级
    "页面引用闭合",  # W1265：第 81 槽·恒跑——页面引用 → 已部署闭合性（存量冻结）·秒级
    "图表内容完备度",  # W1266：第 82 槽·恒跑——图表内容层四项（来源标注/结论段/tooltip/图例·存量冻结）·秒级
    "SVG标签裁切",  # W1266：第 83 槽·恒跑——SVG 标签裁切与重叠（四向越界 + 同容器重叠·窄宽双口径·采信探针报告）·秒级
    "归档覆盖",  # W1336：第 84 槽·恒跑——T5 覆盖完备性（台账收官号须有段）+ T6 archive/docs 总量
    "人物出场双源",  # W1518：第 85 槽——character_appearance 重跑真值 ↔ 页面 EMBEDDED 全量对拍
]

# ---- scope 分级（W698·用户裁决「动工」，P2-2 落地）：pre-commit 按变更路径跑受影响门禁子集 ----
# 四态：full=全量（缺省·CI verify-delivery job·批收尾七步③恒为 full）；docs=文档轨子集；
# site=页面轨+级联相关文档段；auto=按变更路径白名单分类（任何越界文件保守回退 full）。
# 19 个恒跑段（= _SCOPE_CORE 全集·W713 补齐原漏 7 段的自洽锁盲区·W1007 加「提交范围」·W1011 加「仓库布局」·W1014 实核=14·W1141 加「数据集溯源」=15·W1149 加「reader完整性」「数据集清单」=17·W1167 加「导航一致性」「数据徽标」=19·W1178 加「模板结构契约」=20）恒跑不跳；跳过只作用于
# 57 个 subprocess 委托段（70 段 - 13 内联/bespoke·W1149 实核：_SIMPLE×18+_STRICT×37 注册表派生·W1167 加 65/66 两 STRICT 段·W781 校数口径随批更新）：_scoped_run 统一短路，
# _GATE_SUMMARY_MARKERS 兜住防静默跳过 wrapper 的汇总行
# 校验（fake stdout 含段标记，wrapper 不会误判「缺汇总行」）；段自洽锁按 scope 断言子集。
_DOC_FILES_RE = re.compile(
    r"^(docs/.+\.md|(CHANGELOG|HANDOVER|README|STRUCTURE|CLAUDE)\.md|"
    r"scripts/output/file-index(-archive)?\.md|CITATION\.cff|"
    r"\.github/workflows/README\.md|AGENTS\.md|dataset/glossary\.json)$"
)
_SITE_FILES_RE = re.compile(r"^(site/.+\.(html|css|js|xml)|dataset/.+\.json|scripts/output/data/.+\.json)$")
SCOPE_DOCS_SECTIONS = {
    "入口索引",
    "docs链接",
    "治理契约",
    "索引健康",
    "元信息块",
    "术语一致",
    "引文核验",
    "文档口径",
    "CLAUDE速查",
    "搜索索引",
    "计划方案合规",
}
SCOPE_SITE_SECTIONS = {
    "双源漂移",
    "CSP漂移",
    "腐蚀插件",
    "内联语法",
    "CSS平衡",
    "token覆盖",
    "动效禁令",
    "a11y对比",
    "INLINED完整",
    "动态链接",
    "图表自洽",
    "数据一致",
    "SEOhead",
    "可引用性",
    "设计令牌对账",
    "色盲安全",
    "降级声明",
    "head内容",
    "朱砂实底",
    "CSS变量引用",
    "声明分隔",
    "孤立选择",
    "kpi基类",
    "内嵌残留",
    "时间线双源",
    "chapter双源",
    "人物出场双源",
    "可视化数据",
    "英文站",
    "文档口径",
    "索引健康",
    "治理契约",
    "AGENTS分层",
    "搜索索引",
    "性能影子",
    "图表中英对拍",  # W1105：chart-design 中英两版数值 + 强制契约标记齐平（读页面 ⇒ site 轨）
    "CSP增量漂移",  # W1110：本批改动的内联脚本字节 vs CSP meta（读页面 ⇒ site 轨）
    "动效守卫覆盖",  # W1135：d3 动效守卫覆盖率（读页面 ⇒ site 轨）
    "tooltip 多行间距",  # W1135：tooltip 多行间距（运行层 playwright·读页面 ⇒ site 轨）
}
_SCOPE_CORE = {  # W713：11 个内联廉价段全集入 core（原仅 4 段·旁文档/A4/A1-A6/学术/A1导航/sitemap/内嵌回退 7 段不在任何 scope 集=自洽锁盲区）
    "期望版本",
    "dukou页脚",
    "六文档同步",
    "范围漂移",
    "A4计数",
    "A1-A6计数",
    "学术引用",
    "A1导航",
    "sitemap覆盖",
    "内嵌回退",
    "GSAP写法",
    "仓库布局",  # W1011：毫秒级、与 scope 无关
    "公共层样式覆盖率",  # W1264：恒跑——样式治理棘轮与改动范围无关（扫 875 页 + 公共层 CSS·秒级）
    "视觉身份判据",  # W1264：恒跑——视觉身份退化与改动范围无关（扫全站通用色·秒级）
    "提交范围",  # W1007：必须恒跑——代提可能发生在任何 scope 的提交里（docs 提交也能夹带）
    "坑表编号唯一",  # W1110：恒跑——任何提交都可能改坑表（新增条目撞号须当场红）
    "PowerShell解析",  # W1110：恒跑——.ps1 语法/编码面与改动范围无关（tracked 口径·毫秒级）
    "CSS变量自引用",  # W1110：恒跑——CSS 变量语义与改动范围无关（扫 site/ 全树·毫秒级）
    "数据集溯源",  # W1141：恒跑——数据集字段契约与改动范围无关（读 dataset JSON·毫秒级）
    "reader完整性",  # W1149：恒跑——reader 占位/链接/h1/标题与改动范围无关（扫 623 页·秒级）
    "数据集清单",  # W1149：恒跑——README/量纲/哨兵/端点/空值与改动范围无关（读 dataset JSON·毫秒级）
    "移动视口",  # W1165：恒跑——CSS/JS 契约与改动范围无关（读 2 个文件 + 报告 JSON·毫秒级）
    "导航一致性",  # W1167：恒跑——audit-1 major 判据化，859 页静态扫描毫秒级，与改动范围无关
    "数据徽标",  # W1167：恒跑——story-2 AC1/AC3 判据化，88 页静态扫描毫秒级
    "统计事件契约",  # W1168：恒跑——事件清单↔发射面双向对拍与改动范围无关（静态扫描·秒级）
    "模板结构契约",  # W1178：第 69 槽·恒跑——读 1 HTML·毫秒级
    "dashboard KPI",  # W1170：恒跑——读 1 HTML + 1 JSON 逐项对拍·毫秒级
    "产物服务地址",  # W1208：第 70 槽·恒跑——扫产物面服务端地址·秒级
    "占位符哈希载体",  # W1210：第 71 槽·恒跑——占位符不得落在 CSP 哈希载体上·秒级
    "emoji残留棘轮",  # W1232：第 72 槽·恒跑——静态残留基线棘轮（只降不升）·秒级
    "readerRSS新鲜度",  # W1232：第 73 槽·恒跑——reader/RSS 产物新鲜度（git 视角）·秒级
    "治理文档体积窗口",  # W1232：第 74 槽·恒跑——P2-4 升格（体积阈值/段行密度硬判据）·秒级
    "EN数据源隔离",  # W1265：第 78 槽·恒跑——EN 页 fetch 目标不得指向中文数据集·秒级
    "回退块保真",  # W1265：第 79 槽·恒跑——回退块不得含 mock/条目数须等于真值·秒级
    "SVG文字对比度",  # W1265：第 80 槽·恒跑——SVG 文字对比度 ≥ 3:1（采信探针报告）·秒级
    "页面引用闭合",  # W1265：第 81 槽·恒跑——页面引用 → 已部署闭合性·秒级
    "图表内容完备度",  # W1266：第 82 槽·恒跑——图表内容层四项·存量冻结·秒级
    "SVG标签裁切",  # W1266：第 83 槽·恒跑——SVG 标签裁切与重叠·采信探针报告·秒级
    "归档覆盖",  # W1336：第 84 槽·恒跑——T5 覆盖完备性 + T6 总量（与改动范围无关·秒级）
}
# _GATE_SUMMARY_MARKERS 已由 _STRICT_GATES 元组派生（W781 R-1·见 _STRICT_GATES 定义后），
# 手工字典删除——挂槽漏登记即启动期断言红（W780 实证：漏登记会在 --scope 跳过路径爆「缺汇总行」假红）



# ---- W1277 verify 回放缓存（对抗审查后立项·用户批准改门禁脚本）----
# 痛点（E-265 家族实测）：同一内容状态重复跑 --scope full（4 分钟级）——收官链/推送判据/
# 提交钩子在无变化树上重复全量。判据：HEAD + git status --porcelain 的 sha256（暂存∪工作树
# 任意差异即失配 ⇒ 永不掩盖真实改动）；命中且上次全量绿 ⇒ 回放汇总（退出码 0）。
# 仅 --scope full 生效；--no-replay 强制全跑；CI 全新检出 hash 必失配 ⇒ 不受影响。
_REPLAY_STATE_PATH = os.path.join(ROOT, 'scripts', 'output', '_verify_replay_state.json')


def _tree_state_hash():
    """HEAD + git status --porcelain 的 sha256（内容状态指纹·任意差异即失配）。"""
    import hashlib
    import subprocess

    def _g(*a):
        try:
            r = _RAW_RUN(['git'] + list(a), capture_output=True, text=True,
                               encoding='utf-8', errors='replace', timeout=60)
            return r.stdout if r.returncode == 0 else ''
        except (OSError, subprocess.SubprocessError):
            return ''
    raw = _g('rev-parse', 'HEAD') + chr(10) + _g('status', '--porcelain')
    return hashlib.sha256(raw.encode('utf-8', 'replace')).hexdigest()


def _replay_full_run():
    """回放命中 → 返回汇总行文本；未命中/状态异常 → None。"""
    import json
    try:
        with open(_REPLAY_STATE_PATH, encoding='utf-8') as f:
            state = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(state, dict) or state.get('exit') != 0:
        return None
    if state.get('hash') != _tree_state_hash():
        return None
    return state.get('summary') or '核心全部通过 ✅（回放）'


def _record_replay(fails, warns, summary):
    """全量绿后记录状态指纹；失败路径删除旧状态（防陈旧绿回放）。"""
    import json
    try:
        if fails:
            try:
                os.remove(_REPLAY_STATE_PATH)
            except OSError:
                pass
            return
        with open(_REPLAY_STATE_PATH, 'w', encoding='utf-8') as f:
            json.dump({'hash': _tree_state_hash(), 'exit': 0, 'fails': fails,
                       'warns': warns, 'summary': summary}, f, ensure_ascii=False, indent=1)
    except OSError:
        pass  # 状态记录失败不阻断门禁本身（缓存是优化非判据）


def _parse_scope(argv):
    """解析 --scope full|auto|docs|site（缺省 full；非法值回退 full）。"""
    for i, a in enumerate(argv):
        if a == "--scope" and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith("--scope="):
            return a.split("=", 1)[1]
    return "full"


def _git_changed_files():
    """staged ∪ unstaged 变更文件集合；git 不可用/失败 → None（回退 full）。
    未跟踪的 docs/site 内容文件（.md/.html/.json）在场 → None（树态含未验证新文件，
    跳过任一门禁族都不安全；tmpe/ 临时区豁免）。"""
    files = set()
    for args in (["diff", "--cached", "--name-only"], ["diff", "--name-only"]):
        try:
            r = _RAW_RUN(
                ["git", "-c", "core.quotePath=false"] + args, cwd=ROOT, capture_output=True, text=True, timeout=30
            )
        except Exception:
            return None
        if r.returncode != 0:
            return None
        files |= {ln.strip().replace("\\", "/") for ln in r.stdout.splitlines() if ln.strip()}
    try:
        r = _RAW_RUN(
            ["git", "-c", "core.quotePath=false", "ls-files", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if r.returncode == 0:
            for ln in r.stdout.splitlines():
                ln = ln.strip().replace("\\", "/")
                if ln and not ln.startswith("tmpe/") and (_DOC_FILES_RE.match(ln) or _SITE_FILES_RE.match(ln)):
                    return None
    except Exception:
        return None
    return files


def _classify_scope(files):
    """白名单分类：全部命中 doc-ish → docs；含 site-ish（含站点+级联混合批）→ site；
    任何越界文件（门禁脚本/workflow/tests/baseline/一次性脚本等）→ full（保守缺省）。"""
    norm = sorted(f.replace("\\", "/") for f in files)
    if any(not (_DOC_FILES_RE.match(f) or _SITE_FILES_RE.match(f)) for f in norm):
        return "full"
    if any(_SITE_FILES_RE.match(f) for f in norm):
        return "site"
    return "docs"


CORE_DOCS = [
    "CHANGELOG.md",
    "HANDOVER.md",
]
AUX_DOCS = [
    "README.md",
    "STRUCTURE.md",
    os.path.join("docs", "00-导读", "项目说明.md"),
    # W1521：file-index.md 随目录文档双轨层退役（本体出库·归档面保留可追溯）
]
DOCS = CORE_DOCS + AUX_DOCS
HTML = os.path.join(ROOT, "site", "dukou-engine.html")

# 四份含 A4 计数语义的文档（W413 修正：交接文档恢复入库，恢复 4 份检查）
A4_DOCS = ["README.md", "STRUCTURE.md", os.path.join("docs", "00-导读", "项目说明.md"), "HANDOVER.md"]
EXPECT_A4 = "209 篇"  # 真实计数（W342 199→201 起步，W400 后实际 209）

# 归档文件（W417 新增）：归档后旧 W### 仍纳入范围漂移可追溯扫描，避免误报
# W513：CHANGELOG-ARCHIVE 二级归档层（W001-W399）同纳入扫描
ARCHIVE_DOCS = [
    os.path.join("archive", "docs", "CHANGELOG-ARCHIVE.md"),
    os.path.join("archive", "docs", "CHANGELOG-ARCHIVE-tier2.md"),
    # W995：tier2 按 W 段拆分约定（主人授权）——范围命名件逐件登记（§11.2 tier2 须登记条款）
    os.path.join("archive", "docs", "CHANGELOG-ARCHIVE-tier2-W400-W559.md"),
    os.path.join("archive", "docs", "CHANGELOG-ARCHIVE-tier2-W951-W1000.md"),
    os.path.join("archive", "docs", "CHANGELOG-ARCHIVE-tier2-W1001-W1151.md"),
    os.path.join("archive", "docs", "file-index-ARCHIVE.md"),
    os.path.join("archive", "docs", "file-index-ARCHIVE-tier2.md"),
    os.path.join("archive", "docs", "HANDOVER-ARCHIVE.md"),
]

# A1-A6 内容板块真实文件计数 vs README 声明（W417 新增，防计数声明失真）
# 目录单一事实源在 doc_areas.AREA_DIRS（W728 与 sync_docs 共享·防双份手工表漂移）；
# 展示标签属呈现层留本文件。计数口径 = count_content_md（排除各板块 README.md）。
A_AREAS = list(
    zip(
        ("A1 逐回解读", "A2 个人随笔", "A3 人物分析", "A4 主题专题", "A5 文化背景", "A6 诗词歌赋"),
        AREA_DIRS,
        strict=True,  # 标签数与目录数必须一致（6=6·长度失配即口径装配错误）
    )
)


def _read(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def latest_version_from_changelog(text):
    """从 CHANGELOG 文本解析现役（最新）版段 → (X.Y.Z|None, W##)；无版段返回 (None, None)。

    W711 方案 D 双形态：历史段 `### vX.Y.Z（日期）：W###`（ver=X.Y.Z）/ 新段 `### W###（日期）：标题`（ver=None·批次键唯一）。
    """
    m = re.search(r"^###\s+(?:v(\d+\.\d+\.\d+)|W(\d+))（[^）]*）", text, re.M)
    if not m:
        return (None, None)
    ver = m.group(1)
    wnum = m.group(2)
    if wnum is None:
        m2 = re.search(r"^###\s+(?:v\d+\.\d+\.\d+|W\d+)（[^）]*）：\s*W(\d+)", text, re.M)
        wnum = m2.group(1) if m2 else None
    return (ver, wnum)


def parse_footer_version(text, anchor=None):
    """解析版本标记 → (X.Y.Z|None, W##)。

    W711 双形态：历史「vX.Y.Z W###」/ 新条目「W###」（ver=None）。
    anchor=可选定位正则（先锚定区段再取首个版本标记——页脚/头部正文混有其他 W### 时必给，
    W708 review 教训：宽匹配会咬正文 W 号）。
    """
    if anchor:
        m0 = re.search(anchor, text)
        if not m0:
            return (None, None)
        text = text[m0.start() :]
    m = re.search(r"(?:v(\d+\.\d+\.\d+)\s+)?W(\d+)", text)
    return (m.group(1), m.group(2)) if m else (None, None)


# ---------------------------------------------------------------------------
# 上报与执行态（W728 重构：原 main() 内闭包/局部态提取为类）
# ---------------------------------------------------------------------------


class _Reporter:
    """门禁三级上报器：FAIL/WARN/OK 打印与计数。

    退出码语义由 _print_summary 消费：核心 FAIL>0 → exit 1；仅辅助 WARN → exit 0
    （W393 降级六文档同步：辅助文档缺失/滞后不阻断提交）。

    W1530 段间并行：段内上报先进「本段缓冲」（线程局部），全部段执行完再按
    EXPECTED_SECTION_NAMES 声明序回放——**并发只改执行序，不改报告序**，串行版逐行等价。
    未绑定缓冲的调用（编排线程：scope 头行 / health 探活 / 段自洽锁 / 汇总）直接打印。
    """

    def __init__(self):
        self.fails = 0
        self.warns = 0
        self.timings = {}  # W1037：段级耗时（--profile 输出）
        self._lock = threading.Lock()  # W1530：计数/timings 跨线程累加
        self._tls = threading.local()  # W1530：当前线程的段缓冲（None=直印）
        self._buffers = {}  # W1530：section → [(level, msg)]

    def bind(self, section):
        """并行段开工：本线程后续上报入该段缓冲（由 _invoke 成对调用 unbind）。"""
        buf = self._buffers.setdefault(section, [])
        self._tls.buf = buf
        return buf

    def unbind(self):
        self._tls.buf = None

    def _emit(self, level, msg):
        buf = getattr(self._tls, "buf", None)
        if buf is None:
            print("%-4s  %s" % (level, msg))
        else:
            buf.append((level, msg))

    def bump_timing(self, section, seconds):
        """W1530：段计时累加（同段多次 subprocess 合一）——线程安全。"""
        with self._lock:
            self.timings[section] = self.timings.get(section, 0.0) + seconds

    def flush(self, order):
        """按声明序回放段缓冲（执行序与输出序解耦的收口·返回回放行数）。"""
        n = 0
        for name in list(order) + [k for k in self._buffers if k not in set(order)]:
            for level, msg in self._buffers.pop(name, []):
                print("%-4s  %s" % (level, msg))
                n += 1
        return n

    def fail(self, msg):
        with self._lock:
            self.fails += 1
        self._emit("FAIL", msg)

    def warn(self, msg):
        with self._lock:
            self.warns += 1
        self._emit("WARN", msg)

    def ok(self, msg):
        self._emit("OK", msg)


class _SkipResult:
    """scope 跳过时返回的伪造成功结果（W698）。

    stdout 带 _GATE_SUMMARY_MARKERS 汇总行标记——防静默跳过 wrapper 的
    「缺汇总行」校验被误触发（严格门禁段照常能过 marker 检查）。
    """

    def __init__(self, name, scope):
        marker = _GATE_SUMMARY_MARKERS.get(name, "")
        self.returncode = 0
        self.stdout = ((marker + "\n") if marker else "") + "（--scope %s 跳过）" % scope
        self.stderr = ""


class _GateContext:
    """门禁执行上下文：scope 分级态 + 段登记 + subprocess 统一短路 + 跨段共享量。

    时序契约（W698 立·S-2/W1370 改造）：原实现以「构造末尾安装 subprocess.run 猴补丁」实现短路，
    现改为显式 `ctx.run()`——module 级 git 助手走 `_RAW_RUN`，因此不再存在「补丁装早了导致
    auto 档退化为 docs 子集」的时序陷阱。

    W1530 段间并行：`ctx.run()` 的 `section` 改为**必填**——原「当前段」取自
    `sections_ran[-1]` 是串行时代的隐式全局态，并发下会串段（短路判定与计时都可能记到
    别的段上）。段名由调用点显式传入，登记与计时一律线程安全。
    """

    def __init__(self, reporter):
        self.rep = reporter
        self.scope = _parse_scope(sys.argv)
        if self.scope == "auto":
            changed = _git_changed_files()
            self.scope = "full" if changed is None else _classify_scope(changed)
        if self.scope not in ("full", "docs", "site"):
            self.scope = "full"
        if self.scope == "full":
            self.active_sections = set(EXPECTED_SECTION_NAMES)
        else:
            # W1155（深度审计 #5）：混合批被 _classify_scope 归 site ⇒ 文档侧 11 段
            # （元信息块/术语一致/引文核验/docs 链接等）在 pre-commit auto 下全部跳过。
            # 实际上 site 批经常连带 docs 面（台账/CHANGELOG/报告登记）⇒ site 档取两集并集。
            if self.scope == "site":
                self.active_sections = _SCOPE_CORE | SCOPE_SITE_SECTIONS | SCOPE_DOCS_SECTIONS
            else:
                self.active_sections = _SCOPE_CORE | SCOPE_DOCS_SECTIONS
        self.jobs, self.browser_jobs = _parse_jobs(sys.argv)
        print(
            "---- verify_delivery --scope %s（生效段 %d/%d·并发 jobs=%d/browser_jobs=%d）----"
            % (
                self.scope,
                len(self.active_sections),
                len(EXPECTED_SECTION_NAMES),
                self.jobs,
                self.browser_jobs,
            )
        )
        self.sections_ran = []
        self._reg_lock = threading.Lock()  # W1530：段登记跨线程
        # 跨段共享量（原 main() 局部变量·段间数据流经此传递——W1530 并行主体不含其中任何一环）
        self.ver = None  # 现役版本 X.Y.Z|None（期望版本段解析·六文档/页脚/旁文档段消费）
        self.wnum = None  # 现役 W###（同上）
        self.max_w_html = 0  # dukou-engine.html 全文最高 W###（范围漂移段消费）
        self.doc_all = ""  # 六文档全文拼接（范围漂移段消费）
        self._real_run = _RAW_RUN  # S-2：显式引用真实实现，不再改写全局函数

    def section(self, name):
        """登记段名（段自洽锁 + scope 短路的「当前段」判定均消费此列表）。"""
        with self._reg_lock:
            self.sections_ran.append(name)

    def run(self, cmd, *args, section, **kwargs):
        """门禁段执行子进程的唯一入口（S-2）：等价于原猴补丁效果，但调用点显式可见。

        W1530：`section` 必填——短路判定与段计时的归属段不再依赖「最后登记的那一段」。
        """
        return self._scoped_run(cmd, *args, section=section, **kwargs)

    def _scoped_run(self, cmd, *args, section, **kwargs):
        """subprocess 层统一短路（W698）：当前段不在生效集 → 打印跳过 + 伪造成功结果。"""
        cur = section
        if self.scope != "full" and cur not in self.active_sections:
            self.rep.ok("跳过 [%s]（--scope %s 未覆盖）" % (cur, self.scope))
            return _SkipResult(cur, self.scope)
        # W1037：段级计时（同一段内多次 subprocess 累加）——供 --profile 出耗时排行
        _t0 = time.perf_counter()
        if "env" not in kwargs:
            # W1530：并行段共用同一环境面——GIT_OPTIONAL_LOCKS=0 让门禁内的只读 git 命令
            # （status/diff/ls-files）不去刷写 .git/index，消除并发 index.lock 竞态（E-331 同族）。
            kwargs["env"] = _GATE_ENV
        try:
            return self._real_run(cmd, *args, **kwargs)
        finally:
            self.rep.bump_timing(cur, time.perf_counter() - _t0)


# ---------------------------------------------------------------------------
# 段间并行编排（W1530·T7 杠杆 ①）
# ---------------------------------------------------------------------------
# 立项依据（W1526/W1530 实测）：--scope full 串行墙钟 139.0-151.3s（随机器负载方差·W1528
# 复盘已锚「计时方差按分项看」），其中前三段（可视化数据 28.4 / a11y对比 24.7 /
# 明暗两态截图差异 19.8）占 48%，其余 80+ 段各 0.1-8.7s——串行＝纯排队。
# 并行前提（普查结论·取数件 archive/scripts/batches/w15xx/_w1530_slow_step_probe.py）：
#   ① 委托段除注册行 `writes=` 声明者外全是「仓库面的纯读函数」：全量跑前后逐文件
#      (size, mtime) 比对 + 运行期 status 指纹比对实测——第 75 段产截图在 gitignore 目录内，
#      第 49 段（朱砂）会重写随批入库的增量缓存（已在注册行声明·链内由 sync2 补收）；
#   ② 委托段之间无 ctx 共享量——跨段数据流只存在于 11 个内联段（期望版本→页脚/六文档→范围漂移），
#      故内联段保持串行序章，委托段整批进并行主体；
#   ③ git 只读命令在并发下会抢 .git/index 的 optional lock ⇒ 子进程统一带
#      GIT_OPTIONAL_LOCKS=0（不改变判定，只取消「顺手刷新索引」这一副作用）。
# 前提失效的机器守卫 = _check_parallel_premise()：运行期仓库面一旦变化即刻 FAIL（含并行会话
# 改动的场景，消息直说两种成因），使「段写盘」不会以并发假绿/假红的形态潜逃（E-331 同族）。

_GATE_ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
# 浏览器段识别（playwright/chromium 启真浏览器·内存与并发都要单独限流）
_BROWSER_SRC_RE = re.compile(r"playwright|chromium")
_BROWSER_SRC_CACHE = {}
# 并发默认值：普通段池 2-4（本机实测 jobs=1 139.0s / 4 64.2s / 6 66.9s / 8 65.3s——墙钟在 4 就
# 触底，再加只涨内存），浏览器段池固定 2（Chromium 单实例数百 MB·本机可用内存仅 5GB 级）。
_DEFAULT_JOBS = max(2, min(4, ((os.cpu_count() or 4) + 1) // 2))
_DEFAULT_BROWSER_JOBS = 2


def _env_int(name, default):
    """环境变量取整数（缺失/非法回退默认值——环境面是优化项，不允许把门禁跑炸）。"""
    try:
        return int(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


def _parse_jobs(argv):
    """解析 --jobs/--browser-jobs（缺省取 VERIFY_JOBS/VERIFY_BROWSER_JOBS，再缺省取默认值）。

    `--jobs 1` = 完全串行路径（并行版等价性对拍的基准轨·W1530 验收判据消费此档）。
    """
    jobs = _env_int("VERIFY_JOBS", _DEFAULT_JOBS)
    bjobs = _env_int("VERIFY_BROWSER_JOBS", _DEFAULT_BROWSER_JOBS)
    for i, a in enumerate(argv):
        if a == "--jobs" and i + 1 < len(argv):
            jobs = _env_int_default(argv[i + 1], jobs)
        elif a.startswith("--jobs="):
            jobs = _env_int_default(a.split("=", 1)[1], jobs)
        elif a == "--browser-jobs" and i + 1 < len(argv):
            bjobs = _env_int_default(argv[i + 1], bjobs)
        elif a.startswith("--browser-jobs="):
            bjobs = _env_int_default(a.split("=", 1)[1], bjobs)
    return max(1, jobs), max(1, bjobs)


def _env_int_default(raw, default):
    try:
        return int(str(raw).strip() or default)
    except ValueError:
        return default


def _is_browser_gate(script):
    """该委托脚本是否自启浏览器（读脚本源码判定·不维护手工名单——新增浏览器段自动归类）。"""
    hit = _BROWSER_SRC_CACHE.get(script)
    if hit is None:
        try:
            with open(os.path.join(_HERE, script), encoding="utf-8", errors="ignore") as fh:
                hit = bool(_BROWSER_SRC_RE.search(fh.read()))
        except OSError:
            hit = False
        _BROWSER_SRC_CACHE[script] = hit
    return hit


class _Task(NamedTuple):
    """并行主体的一个段任务：段名 + 执行闭包 + 是否浏览器段 + 该段声明的写盘面。"""

    section: str
    fn: object
    browser: bool = False
    writes: tuple = ()


def _invoke(ctx, task, sem=None):
    """执行一个段任务：绑定本线程缓冲 → （限流）执行 → 异常 fail-closed 记红 → 解绑。

    串行版里段函数抛异常会直接崩掉整个 verify（非零退出·不假绿）；并行版里线程异常若无人
    接手就会被 future 静默吞掉 ⇒ 必须就地捕获并记 FAIL，语义对齐 _run_strict_gate 的 crash 即拦。
    """
    ctx.rep.bind(task.section)
    try:
        if sem is not None:
            sem.acquire()
        try:
            task.fn()
        finally:
            if sem is not None:
                sem.release()
    except Exception as e:
        ctx.rep.fail("段 %s 执行异常（W1530 并行编排·判据未产出即红·fail-closed）: %r" % (task.section, e))
    finally:
        ctx.rep.unbind()


def _drain(ctx, tasks, workers):
    """一组段任务按 workers 并发跑完（workers<=1 退化为顺序执行·与串行基准轨同形）。"""
    if not tasks:
        return
    if workers <= 1:
        for t in tasks:
            _invoke(ctx, t)
        return
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(lambda t: _invoke(ctx, t), tasks))


def _run_body(ctx, tasks):
    """并行主体调度：普通段池 + 浏览器段池双轨并发（两池各自限流，互不占坑）。

    提交顺序保持 EXPECTED_SECTION_NAMES 声明序，输出顺序由 _Reporter.flush 回放保证——
    调度只影响何时跑，不影响报告里谁先谁后（串行/并行逐行等价的根基）。
    """
    browser = [t for t in tasks if t.browser]
    plain = [t for t in tasks if not t.browser]
    if ctx.jobs <= 1 and ctx.browser_jobs <= 1:
        _drain(ctx, tasks, 1)  # 串行基准轨：严格按声明序
        return
    if not browser:
        _drain(ctx, plain, ctx.jobs)
        return
    th = threading.Thread(target=_drain, args=(ctx, plain, ctx.jobs), name="verify-plain")
    th.start()
    _drain(ctx, browser, ctx.browser_jobs)
    th.join()


def _repo_state_sig():
    """并行前提指纹：`git status --porcelain` 原文（任何写盘/删除都会改变它）。"""
    try:
        r = _RAW_RUN(["git", "status", "--porcelain"], capture_output=True, text=True,
                     encoding="utf-8", errors="replace", timeout=120, env=_GATE_ENV, cwd=ROOT)
    except Exception as e:
        return None, "git status 执行异常（前提哨不可执行·fail-closed）: %r" % e
    if r.returncode != 0:
        return None, "git status 退出码 %d（前提哨不可执行·fail-closed）" % r.returncode
    return r.stdout, ""


def _premise_lines(sig):
    """`git status --porcelain` 文本 → 整行集合（含状态前缀，「M ␣」↔「␣M」翻转也算变化）。"""
    return {ln for ln in (sig or "").splitlines() if ln.strip()}


def _premise_paths(lines):
    """状态行集合 → 路径集合（rename 取新名侧）。"""
    out = set()
    for ln in lines:
        p = ln[3:].strip().replace("\\", "/")
        if " -> " in p:
            p = p.split(" -> ", 1)[1]
        if p:
            out.add(p.strip('"'))
    return out


def _undeclared(changed_paths, declared):
    """变化路径中未被注册行 `writes=` 声明的部分（目录声明以 / 结尾匹配其下全部）。"""
    undeclared = []
    for p in sorted(changed_paths):
        if not any(p == d or (d.endswith("/") and p.startswith(d)) for d in declared):
            undeclared.append(p)
    return undeclared


def _check_parallel_premise(ctx, sig_before, profile, declared=()):
    """W1530 机器守卫：门禁运行期间除注册行声明过的写盘面外，仓库面必须零变化。

    红时两种成因都要查：① 某段在写盘却没声明（改脚本、或给它补 `writes=` 并说明理由）；
    ② 并行会话在同一工作树改动（等其收尾后复跑）。E-331「重刷产物在链内逃逸」同族防线——
    声明面就是「谁有副作用」的唯一清单，不做全局放行。
    """
    if sig_before is None:
        ctx.rep.fail("并行前提哨起点指纹不可得（前一次 git status 失败·本轮判定不作数）")
        return
    sig_after, err = _repo_state_sig()
    if err:
        ctx.rep.fail("并行前提哨无法执行：%s" % err)
        return
    before, after = _premise_lines(sig_before), _premise_lines(sig_after)
    if before == after:
        if profile:
            ctx.rep.ok("并行前提：门禁运行期仓库面零变化（%d 段·声明写盘面 %d 处·jobs=%d）"
                       % (len(ctx.sections_ran), len(declared), ctx.jobs))
        return
    undeclared = _undeclared(_premise_paths(after ^ before), declared)
    if not undeclared:
        if profile:
            ctx.rep.ok("并行前提：运行期仅注册行声明过的写盘面变化（%d 件·jobs=%d）"
                       % (len(_premise_paths(after ^ before)), ctx.jobs))
        return
    ctx.rep.fail(
        "门禁运行期仓库面发生未声明变化（并行编排的纯读前提失效·%d 件）：%s"
        "——成因①该段在写盘却没登记 writes（补声明并说明理由，或让它移出并行主体）"
        "②并行会话同树改动（收尾后复跑）" % (len(undeclared), ", ".join(undeclared[:8]))
    )


# ---------------------------------------------------------------------------
# subprocess 委托门禁参数表（W728 重构：35 个同构段的差异收编于表·同构收编于 runner）
# ---------------------------------------------------------------------------


class _SimpleGate(NamedTuple):
    """简单委托门禁参数行（18 段·crash→WARN 不阻断）。

    消息口径与重构前逐段内联版逐字节一致：
      ok_msg——成功消息（%s=尾行首行·空则「无输出」）；
      fail_msg/warn_msg——失败/异常消息前缀（fail 由 runner 统一拼「（exit %d）：%s」后缀）；
      fail_suffix——fail 消息尾缀（仅 CSP漂移 有：改内联脚本后须重跑的提示）；
      tail_out/tail_err——尾行切片（stdout/stderr 各末 N 行）；
      fail_tail——fail 消息中尾行上限（12 段 [:6]·治理契约 [:4]·6 段全量因 tail≤4 条等价）；
      runner——py=sys.executable / node=node；
      missing_warn——FileNotFoundError 专用 WARN（仅 2 个 node 段：运行时缺失语义·W424 M2
      受控降级；W831 起未登记 missing_warn 的段遇运行器缺失按 fail-closed 记 FAIL）；
      severity——fail=非零退出即 FAIL / warn=非零退出仅 WARN（治理契约·W499 起不阻断；
      注意：severity 只管「退出码口径」，子进程崩溃/超时任何段都 FAIL·W831 B1 根修）。
    """

    section: str
    script: str
    args: tuple = ()
    timeout: int = 120
    ok_msg: str = ""
    fail_msg: str = ""
    warn_msg: str = ""
    tail_out: int = 2
    tail_err: int = 2
    fail_tail: int = 6
    runner: str = "py"
    missing_warn: str = ""
    fail_suffix: str = ""
    severity: str = "fail"
    writes: tuple = ()  # W1530：该段在门禁模式下确会写的路径（目录以 / 结尾）——并行前提哨白名单


class _StrictGate(NamedTuple):
    """严格委托门禁参数行（_STRICT_GATES 共 35 段·crash 即拦 + 汇总行防静默跳过·W650 同款四段式）。

    与简单段差异：① 执行异常直接 FAIL（不静默放过）；② 退出码 0 还须校验 stdout 含
    marker 汇总行（防 wrapper 假绿）；③ ok 详情取 stdout 指定行（ok_line=-1 末行/
    -2 次末行·4 个双源门禁取次末行）；④ AGENTS分层 fail 尾行口径特殊（stdout4）。
    """

    section: str
    script: str
    args: tuple = ()
    timeout: int = 120
    marker: str = ""
    crash_msg: str = ""
    fail_msg: str = ""
    marker_msg: str = ""
    ok_msg: str = ""
    ok_line: int = -1
    fail_tail: str = "tail6"
    runner: str = (
        "py"  # W751：py=sys.executable（默认·既有 15 段行为不变）/ node=node（第 43 槽 check_chart_values.js）
    )
    writes: tuple = ()  # W1530：门禁模式下确会写的路径（目录以 / 结尾）——并行前提哨据此放行


# a11y对比（第 20 段·bespoke）之前的 7 个简单委托段（执行序=EXPECTED_SECTION_NAMES 声明序）
_SIMPLE_GATES_PRE_A11Y = [
    _SimpleGate(
        section="双源漂移",
        script="check_data_drift.js",
        runner="node",
        missing_warn="node 不可用，跳过数据漂移检查（W424 M2）",
        ok_msg="数据漂移检查通过（%s）",
        fail_msg="数据漂移检查失败",
        warn_msg="数据漂移检查执行异常（W424 M2）: %s",
    ),
    _SimpleGate(
        section="CSP漂移",
        script="generate_csp.py",
        args=("--check",),
        timeout=180,
        ok_msg="CSP 校验通过（%s）",
        fail_msg="CSP 漂移",
        fail_suffix="（改内联脚本后须重跑 python scripts/generate_csp.py）",
        warn_msg="CSP 校验执行异常（W424）: %s",
    ),
    _SimpleGate(
        section="腐蚀插件",
        script="check_corruption.py",
        ok_msg="腐蚀/插件引用门禁通过（%s）",
        fail_msg="腐蚀/插件引用门禁失败",
        warn_msg="腐蚀/插件引用门禁执行异常（W424 复盘沉淀）: %s",
    ),
    _SimpleGate(
        section="内联语法",
        script="check_js_syntax.js",
        runner="node",
        missing_warn="node 不可用，跳过内联脚本语法门禁（W457）",
        ok_msg="内联脚本语法门禁通过（%s）",
        fail_msg="内联脚本语法错误",
        warn_msg="内联脚本语法门禁执行异常（W457）: %s",
    ),
    _SimpleGate(
        section="CSS平衡",
        script="check_structure.py",
        ok_msg="CSS 结构平衡通过（%s）",
        fail_msg="CSS 结构异常",
        warn_msg="CSS 结构平衡门禁执行异常（W457）: %s",
    ),
    _SimpleGate(
        section="token覆盖",
        script="check_token_coverage.py",
        timeout=180,
        ok_msg="token 覆盖率门禁通过（%s）",
        fail_msg="token 覆盖率违规",
        warn_msg="token 覆盖率门禁执行异常（W493）: %s",
    ),
    _SimpleGate(
        section="动效禁令",
        script="check_motion_ban.py",
        ok_msg="动效禁止清单门禁通过（%s）",
        fail_msg="动效禁止清单违规",
        warn_msg="动效禁止清单门禁执行异常（W493）: %s",
    ),
]

# a11y对比 之后的 11 个简单委托段
_SIMPLE_GATES_POST_A11Y = [
    _SimpleGate(
        section="INLINED完整",
        script="check_inlined_css.py",
        ok_msg="INLINED CSS 门禁通过（%s）",
        fail_msg="INLINED CSS 块异常",
        warn_msg="INLINED CSS 门禁执行异常（W495）: %s",
    ),
    _SimpleGate(
        section="动态链接",
        script="check_dynamic_links.py",
        ok_msg="动态链接门禁通过（%s）",
        fail_msg="动态链接死链",
        warn_msg="动态链接门禁执行异常（W459）: %s",
    ),
    # 治理契约：W781 转正 FAIL 阻断（2026-08-18 WARN 起步策略两月监测期满·当前 0 告警零成本转正；
    # 尾行口径 4+2·fail 取前 4）
    _SimpleGate(
        section="治理契约",
        script="check_governance_docs.py",
        timeout=60,
        tail_out=4,
        fail_tail=4,
        ok_msg="治理文档维护契约通过（%s）",
        fail_msg="治理文档维护契约违规",
        warn_msg="治理文档维护契约门禁执行异常: %s",
    ),
    _SimpleGate(
        section="索引健康",
        script="check_index_health.py",
        ok_msg="索引健康门禁通过（%s）",
        fail_msg="索引健康异常",
        warn_msg="索引健康门禁执行异常（W500）: %s",
    ),
    _SimpleGate(
        section="元信息块",
        script="check_frontmatter.py",
        ok_msg="元信息块 v2 门禁通过（%s）",
        fail_msg="元信息块 v2 缺字段/枚举非法",
        warn_msg="元信息块 v2 门禁执行异常（W501）: %s",
    ),
    _SimpleGate(
        section="术语一致",
        script="check_glossary.py",
        ok_msg="术语一致性门禁通过（%s）",
        fail_msg="术语一致性异常",
        warn_msg="术语一致性门禁执行异常（W502）: %s",
    ),
    _SimpleGate(
        section="引文核验",
        script="check_citations.py",
        args=("--dir", "docs"),
        ok_msg="原著引文核验通过（%s）",
        fail_msg="原著引文未命中/格式错误",
        warn_msg="原著引文核验门禁执行异常（W503）: %s",
    ),
    # 图表自洽（W551：W550 全站截图审查实证三类批量图表缺陷——10 页桑基缺引用/4 组饼图措辞×树图
    # 实现错配——均为门禁盲区积累数月后人工清账，本门禁文本层拦同类复发；需真实渲染的遮挡/空带/
    # 溢出/桑基运行时由 check_screenshot_gates.js（screenshot-review workflow 动态步）覆盖）
    _SimpleGate(
        section="图表自洽",
        script="check_chart_data.py",
        ok_msg="图表静态自洽门禁通过（%s）",
        fail_msg="图表静态自洽异常",
        warn_msg="图表静态自洽门禁执行异常（W551）: %s",
    ),
    _SimpleGate(
        section="数据一致",
        script="check_content_consistency.py",
        args=("--gate",),
        timeout=180,
        tail_out=1,
        ok_msg="数据内容一致性门禁通过（%s）",
        fail_msg="数据内容一致性异常",
        warn_msg="数据内容一致性门禁执行异常（W555）: %s",
    ),
    # W1521 退役：第 27 槽「W 区间字面量」随级联面收缩退役（判据脚本同批出库）——
    # README/STRUCTURE/项目说明/workflows README 不再滚动推进，叙述面 W 区间冻结为快照；
    # 现役 W 的活面只剩 CHANGELOG 编号规则段（第 17 槽）与 CITATION.cff（级联保留面）。
    _SimpleGate(
        section="SEOhead",
        script="check_seo_head.py",
        tail_out=1,
        ok_msg="SEO head 门禁通过（%s）",
        fail_msg="SEO head 异常",
        warn_msg="SEO head 门禁执行异常（W630）: %s",
    ),
]

# 严格委托段（第 28-63 门禁·「第 NN 门禁」字面量即第 41 门禁 C2 对账源·禁改写）
_STRICT_GATES = [
    _StrictGate(
        section="可引用性",
        script="check_citability.py",
        args=("--gate",),
        marker="---- 第 28 门禁：",
        crash_msg="可视化可引用性门禁执行异常（第 28 门禁·crash 即拦不静默放过·W650 对齐 W631 防静默跳过）: %s",
        fail_msg="可引用性基线外违规",
        marker_msg="可引用性门禁输出缺汇总行（疑似未真正扫描·防静默跳过 W650）：%r",
        ok_msg="可视化可引用性门禁通过（%s）",
    ),
    _StrictGate(
        section="设计令牌对账",
        script="check_design_doc_drift.py",
        marker="---- 设计令牌对账：",
        crash_msg="设计令牌对账门禁执行异常（PD-5·crash 即拦）: %s",
        fail_msg="设计令牌对账漂移",
        marker_msg="设计令牌对账输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="设计令牌文档对账通过（%s）",
    ),
    _StrictGate(
        section="色盲安全",
        script="check_chart_colorblind.py",
        args=("--gate",),
        marker="---- 第 29 门禁 色盲安全：",
        crash_msg="色盲安全门禁执行异常（第 29 槽·crash 即拦）: %s",
        fail_msg="色盲安全基线外违规",
        marker_msg="色盲安全门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="色盲安全门禁通过（%s）",
    ),
    _StrictGate(
        section="降级声明",
        script="check_chart_degrade.py",
        marker="---- 第 30 门禁 降级声明：",
        crash_msg="降级声明门禁执行异常（第 30 槽·crash 即拦）: %s",
        fail_msg="降级声明缺失/非法",
        marker_msg="降级声明门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="降级声明门禁通过（%s）",
    ),
    _StrictGate(
        section="文档口径",
        script="check_doc_sync.py",
        marker="---- 第 31 门禁 文档口径体检：",
        crash_msg="文档口径体检执行异常（第 31 槽·crash 即拦）: %s",
        fail_msg="文档口径体检失配",
        marker_msg="文档口径体检输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="文档口径体检通过（%s）",
    ),
    _StrictGate(
        section="CLAUDE速查",
        script="check_claude_md.py",
        timeout=60,
        marker="---- 第 32 门禁 CLAUDE.md 速查层：",
        crash_msg="CLAUDE.md 速查层门禁执行异常（第 32 槽·crash 即拦）: %s",
        fail_msg="CLAUDE.md 速查层失配",
        marker_msg="CLAUDE.md 速查层门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="CLAUDE.md 速查层门禁通过（%s）",
    ),
    _StrictGate(
        section="head内容",
        script="check_html_head_content.py",
        marker="---- 第 33 门禁 head 内容：",
        crash_msg="head 内容门禁执行异常（第 33 槽·crash 即拦）: %s",
        fail_msg="head 内容违例",
        marker_msg="head 内容门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="head 内容门禁通过（%s）",
    ),
    _StrictGate(
        section="CSS变量引用",
        script="check_css_var_refs.py",
        marker="---- 第 34 门禁 CSS 变量引用：",
        crash_msg="CSS 变量引用门禁执行异常（第 34 槽·crash 即拦）: %s",
        fail_msg="CSS 变量引用违例",
        marker_msg="CSS 变量引用门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="CSS 变量引用门禁通过（%s）",
    ),
    _StrictGate(
        section="声明分隔",
        script="check_css_decl_separators.py",
        marker="---- 第 35 门禁 声明分隔：",
        crash_msg="声明分隔门禁执行异常（第 35 槽·crash 即拦）: %s",
        fail_msg="声明分隔违例",
        marker_msg="声明分隔门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="声明分隔门禁通过（%s）",
    ),
    _StrictGate(
        section="孤立选择",
        script="check_css_orphan_selectors.py",
        marker="---- 第 36 门禁 孤立选择器：",
        crash_msg="孤立选择器门禁执行异常（第 36 槽·crash 即拦）: %s",
        fail_msg="孤立选择器违例",
        marker_msg="孤立选择器门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="孤立选择器门禁通过（%s）",
    ),
    _StrictGate(
        section="kpi基类",
        script="check_kpi_card_base.py",
        marker="---- 第 37 门禁 kpi 基类：",
        crash_msg="kpi 基类门禁执行异常（第 37 槽·crash 即拦）: %s",
        fail_msg="kpi 基类违例",
        marker_msg="kpi 基类门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="kpi 基类门禁通过（%s）",
    ),
    _StrictGate(
        section="内嵌残留",
        script="check_embedded_stale_markers.py",
        timeout=180,
        marker="---- 第 38 门禁 页面内嵌残留标记：",
        crash_msg="内嵌残留门禁执行异常（第 38 槽·crash 即拦）: %s",
        fail_msg="内嵌残留标记命中",
        marker_msg="内嵌残留门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="内嵌残留门禁通过（%s）",
        ok_line=-2,
    ),
    _StrictGate(
        section="时间线双源",
        script="check_story_timeline_sync.py",
        marker="---- 第 39 门禁 故事内时间线双源同步：",
        crash_msg="时间线双源门禁执行异常（第 39 槽·crash 即拦）: %s",
        fail_msg="时间线双源失配",
        marker_msg="时间线双源门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="时间线双源门禁通过（%s）",
        ok_line=-2,
    ),
    _StrictGate(
        section="chapter双源",
        script="check_chapter_stats_sync.py",
        timeout=300,
        marker="---- 第 40 门禁 chapter_stats 双源同步：",
        crash_msg="chapter双源门禁执行异常（第 40 槽·crash 即拦）: %s",
        fail_msg="chapter双源漂移",
        marker_msg="chapter双源门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="chapter双源门禁通过（%s）",
        ok_line=-2,
    ),
    _StrictGate(
        section="AGENTS分层",
        script="check_agents_layers.py",
        marker="---- 第 41 门禁 AGENTS 分层完整性：",
        crash_msg="AGENTS 分层门禁执行异常（第 41 槽·crash 即拦）: %s",
        fail_msg="AGENTS 分层失配",
        marker_msg="AGENTS 分层门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="AGENTS 分层完整性通过（%s）",
        ok_line=-2,
        fail_tail="stdout4",
    ),
    _StrictGate(
        section="脚本覆盖",
        script="check_script_coverage.py",
        marker="---- 第 42 门禁 根级脚本覆盖：",
        crash_msg="脚本覆盖门禁执行异常（第 42 槽·crash 即拦）: %s",
        fail_msg="根级脚本覆盖缺口",
        marker_msg="脚本覆盖门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="根级脚本覆盖通过（%s）",
        ok_line=-2,
    ),
    _StrictGate(
        section="可视化数据",
        script="check_chart_values.js",
        args=("--gate",),
        runner="node",
        timeout=300,
        marker="---- 第 43 门禁 可视化数据断言：",
        crash_msg="可视化数据断言门禁执行异常（第 43 槽·crash 即拦）: %s",
        fail_msg="可视化数据断言缺口",
        fail_tail="stdout6",  # W1367：失败回显带出 probe_error 页 / FAIL 明细（可诊断）
        marker_msg="可视化数据断言门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="可视化数据断言通过（%s）",
        ok_line=-2,
    ),
    _StrictGate(
        section="英文站",
        script="validate_en.py",
        args=("--all",),
        timeout=180,
        marker="EN validate:",
        crash_msg="英文站校验执行异常（第 44 槽·crash 即拦）: %s",
        fail_msg="英文站 CJK 违规（script CJK=0 / chrome 白名单）",
        marker_msg="英文站校验输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="英文站校验通过（%s）",
        ok_line=-1,
    ),
    # W1521 退役：第 45 槽「目录文档新鲜度」随 gen_folder_docs 目录文档
    # 双轨层一并退役（判据脚本本体同批出库）（治理精简第二批·用户令「化繁为简」）——INDEX.md 逐文件清单与磁盘实况
    # 本就同源（git ls-files 可随时复算），每批 refresh 的机器对拍收益低于其流程成本；
    # 槽号 45 保留于 gates.md 碑注（编号不回收·防历史引用错位），verify 实况最高槽位不受影响。
    _StrictGate(
        section="入口索引",
        script="gen_entry_map.py",
        args=("--check",),
        timeout=120,
        marker="---- 入口索引门禁：",
        crash_msg="入口索引门禁执行异常（W1374 挂载·crash 即拦）: %s",
        fail_msg=(
            "scripts/ENTRY-MAP.md 或 scripts/output/entry-map.json 与实况不一致"
            "（改/加/删脚本后未重新生成）——修法：python scripts/gen_entry_map.py"
            " 然后 git add scripts/ENTRY-MAP.md scripts/output/entry-map.json"
        ),
        marker_msg="入口索引门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="入口索引通过：%s",
        ok_line=-1,
    ),
    _StrictGate(
        section="搜索索引",
        script="check_search_index_fresh.py",
        args=("--gate",),
        timeout=300,
        marker="---- 第 46 门禁 搜索索引新鲜度：",
        crash_msg="搜索索引新鲜度门禁执行异常（第 46 槽·crash 即拦）: %s",
        fail_msg="站内搜索索引陈旧（页面内嵌索引 ≠ 生成器实算·重跑 python scripts/_gen_search_index.py 刷新并重算 CSP 哈希）",
        marker_msg="搜索索引门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="搜索索引新鲜度通过（%s）",
        ok_line=-1,
    ),
    _StrictGate(
        section="性能影子",
        script="check_perf_shadow.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 47 门禁 性能影子：",
        crash_msg="性能影子槽执行异常（第 47 槽·crash 即拦）: %s",
        fail_msg="性能影子槽采集面缺失（perf.yml collect.url 的页面不在了·先修断链再看数字）",
        marker_msg="性能影子槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="性能影子槽通过（%s）",
        ok_line=-1,
    ),
    _StrictGate(
        section="计划方案合规",
        script="check_plan_template.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 48 门禁 计划方案合规：",
        crash_msg="计划方案合规槽执行异常（第 48 槽·crash 即拦）: %s",
        fail_msg="计划方案模板符合性不达标（新增/修改的计划方案文件引入了缺失判据·补齐后重跑）",
        marker_msg="计划方案合规槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="计划方案合规槽通过（%s）",
        ok_line=-1,
    ),
    # W1548：契约门禁（统一数据契约层·14 项判据 A1-A12 + 共享语义两项；W1556 A10 升阻断 + A12 拓扑登记表）·第 86 槽
    _StrictGate(
        section="契约门禁",
        script="check_contract.py",
        args=("--gate",),
        timeout=180,
        marker="---- 契约门禁：",
        crash_msg="契约门禁槽执行异常（crash 即拦）: %s",
        fail_msg="统一数据契约不达标（覆盖/枚举/量纲/派生根/冻结期望集对拍/端点悬挂/拓扑登记表任一红）",
        marker_msg="契约门禁槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="契约门禁槽通过（%s）",
        ok_line=-1,
    ),
    # W1557：发布镜像闭合与同哈希（W1547 规格 D8·契约 JSON 构建期镜像进 Pages 发布范围）·第 87 槽
    _StrictGate(
        section="发布镜像",
        script="check_content_publish.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 87 门禁 发布镜像：",
        crash_msg="发布镜像槽执行异常（第 87 槽·crash 即拦）: %s",
        fail_msg="发布镜像不达标（覆盖/同哈希/零多杂任一红·跑 build_pages 重建镜像）",
        marker_msg="发布镜像槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="发布镜像门禁通过（%s）",
        ok_line=-1,
    ),
    # W1557：离线快照 == HTTP 主路径数据对拍（W1547 规格 §3.3·防双份漂移）·第 88 槽
    _StrictGate(
        section="快照对拍",
        script="check_snapshot_parity.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 88 门禁 快照对拍：",
        crash_msg="快照对拍槽执行异常（第 88 槽·crash 即拦）: %s",
        fail_msg="快照对拍不达标（EMBEDDED 内联数据与 HTTP 主路径不等值或端点非相对·跑 build_pages 重建）",
        marker_msg="快照对拍槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="快照对拍门禁通过（%s）",
        ok_line=-1,
    ),
    # W1573：权威面 md 散文路径字面存在性（L-34 挂槽·盲点 B9 类防线——lint_links 只覆盖
    # markdown 链接形态，散文路径提及是盲域·W1542 断链改写漏网同根）·第 89 槽
    _StrictGate(
        section="md路径字面",
        script="check_md_path_literals.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 89 门禁 md 路径字面：",
        crash_msg="md 路径字面槽执行异常（第 89 槽·crash 即拦）: %s",
        fail_msg="权威面 md 死路径字面残留（跑 check_md_path_literals.py 看 FAIL 行·修复或按 L-34 口径豁免）",
        marker_msg="md 路径字面槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="md 路径字面门禁通过（%s）",
        ok_line=-1,
    ),
    # W899：timeout 600 → 1800——CI runner 上 856 页 browser 实测慢于本地（本地约 4.5 分钟·
    # CI 慢 2~3 倍）⇒ 600s 超时即被判「crash 即拦」红（W831 语义·非判据失败）。
    # 只放宽时限，不改判据与阈值。
    _StrictGate(
        section="朱砂实底",
        script="check_vermilion_solid.js",
        runner="node",
        args=("--gate",),
        timeout=1800,
        # W1530 普查实证：--gate 模式在页面 sha 变化时会重写增量缓存/报告（随批入库件）。
        # 声明而非豁免——并行前提哨只放行这两条路径，其它段写盘照样判红（同 E-331 族防线）。
        writes=("scripts/output/_vermilion_solid_cache.json", "scripts/output/_vermilion_solid_report.json"),
        marker="---- 第 49 门禁 朱砂实底：",
        crash_msg="朱砂实底槽执行异常（第 49 槽·crash 即拦）: %s",
        fail_msg="朱砂实底限额违规（有页面非豁免实底 >3 处·收敛或补登记豁免后重跑）",
        marker_msg="朱砂实底槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="朱砂实底限额门禁通过（%s）",
        ok_line=-1,
    ),
    # W960（用户 2026-10-26 批准）：GSAP 动效写法门禁挂第 50 槽——
    # site/static/js/ 下的自有 JS 原不在任何静态门禁扫描域内（check_motion_ban 只扫 HTML + 两份 CSS；
    # check_js_syntax 只扫 HTML 内联脚本）⇒ 载体写坏（回弹缓动 / 超时长 / 大角度旋转 / 视差字面量）时
    # 全站门禁全绿。判据自带负样本自测（8/8），豁免只对写法类规则（J3/J4/J7）开放且逐条打印不静默。
    _StrictGate(
        section="GSAP写法",
        script="check_gsap_motion.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 50 门禁 GSAP 写法：",
        crash_msg="GSAP 写法槽执行异常（第 50 槽·crash 即拦）: %s",
        fail_msg="GSAP 动效写法违例（时长 / 缓动白名单 / 禁旋转 / 禁循环 / 布局属性·详见脚本输出）",
        marker_msg="GSAP 写法槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="GSAP 动效写法门禁通过（%s）",
        ok_line=-1,
    ),
    # W1007：提交范围门禁挂第 51 槽——代提三次（W989/W1002/W1004）同一处方：一份提交混进另一批在途件。
    # safe_commit --expect-spec 只在走它时生效（`git commit` 直提可绕），本槽把它挪进唯一硬门禁入口，
    # 任何提交路径都绕不过。归属判定看索引 CHANGELOG 顶段（新增段=本批；否则 HEAD 现役段=回填）。
    # W1011：仓库布局门禁挂第 52 槽——用户「整理分类」的长期形态：把「哪个目录装什么」变成判据，
    # 否则一次性搬家三个月后又长出错位文件（本批在根目录逮到 _tmp_chap_sheet.py 与三个空壳目录）。
    _StrictGate(
        section="仓库布局",
        script="check_repo_layout.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 52 门禁 仓库布局：",
        crash_msg="仓库布局槽执行异常（第 52 槽·crash 即拦）: %s",
        fail_msg="仓库布局违规（根目录出现未声明文件 / 顶层出现未声明目录 / 白名单陈腐·见脚本输出）",
        marker_msg="仓库布局槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="仓库布局门禁通过（%s）",
        ok_line=-1,
    ),
    _StrictGate(
        section="提交范围",
        script="check_commit_scope.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 51 门禁 提交范围：",
        crash_msg="提交范围槽执行异常（第 51 槽·crash 即拦）: %s",
        fail_msg="提交范围越界（索引含本批 spec 之外的文件＝代提风险·摘出他方在途件后重跑）",
        marker_msg="提交范围槽输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="提交范围门禁通过（%s）",
        ok_line=-1,
    ),
    _StrictGate(
        section="图表中英对拍",
        script="check_chart_design_parity.py",
        timeout=120,
        marker="---- chart-design 中英对拍：",
        crash_msg="图表中英对拍槽执行异常（第 53 槽·crash 即拦）: %s",
        fail_msg="chart-design 中英数值漂移或强制契约标记缺一侧（W1105 新增第 53 槽）",
        marker_msg="图表中英对拍槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="图表中英对拍门禁通过（%s）",
        ok_line=-1,
    ),
    # W1110：坑表编号唯一性判据挂第 54 槽——该工具自 W1106 建置后一直「就绪未接线」，
    # W1107 批已登记为「下一批接线」事项，本批兑现。病根：第 31 门禁只统计**条数**、
    # 不校验**编号唯一性** ⇒ 两批各占同一号时计数链五处全绿而检索静默取到错的那条
    # （W1109 收敛 16 组真重号后本槽成为常驻防线）。
    _StrictGate(
        section="坑表编号唯一",
        script="check_pitfall_id_unique.py",  # 基点由脚本内解析（本批开叉点）·不写死 HEAD
        timeout=120,
        marker="---- 坑表编号唯一性：",
        crash_msg="坑表编号唯一性槽执行异常（第 54 槽·crash 即拦）: %s",
        fail_msg="坑表条目编号撞既有编号（新增条目撞号·按 E-NN 检索会取到错条目）",
        marker_msg="坑表编号唯一性槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="坑表编号唯一性门禁通过（%s）",
        ok_line=-1,
    ),
    # W1110：PowerShell 脚本可解析性判据挂第 55 槽——仓内 .ps1 此前零机器判据：
    # 语法写坏只在运行时报错 ⇒ pre-commit 守门链静默失效；且含非 ASCII 的 .ps1 缺 UTF-8 BOM
    # 时 Windows PowerShell 5.1 的 -File 加载器回退 ANSI 代码页 ⇒ CJK 关键字解析静默死亡（E-68）。
    _StrictGate(
        section="PowerShell解析",
        script="check_powershell_parse.py",
        args=("--gate",),
        timeout=300,
        marker="---- 第 55 门禁 PowerShell 解析：",
        crash_msg="PowerShell 解析槽执行异常（第 55 槽·crash 即拦）: %s",
        fail_msg="PowerShell 脚本语法错误或含非 ASCII 缺 UTF-8 BOM（PS 5.1 解析静默死亡·E-68）",
        marker_msg="PowerShell 解析槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="PowerShell 解析门禁通过（%s）",
        ok_line=-1,
    ),
    # W1110：内联脚本 CSP 零漂移**增量**判据挂第 56 槽——既有第 8 槽是全站校验，
    # 不区分「谁改的」且无归因信息；本槽按交集判红（本批改动页 ∩ 漂移页）+ merge-base 基点
    # 逐段字节比对 + 失败信息三要素（漂移页 / 命中段 / 修复命令）。
    _StrictGate(
        section="CSP增量漂移",
        script="check_csp_drift.py",
        args=("--gate",),
        timeout=300,
        marker="---- 第 56 门禁 CSP 增量漂移：",
        crash_msg="CSP 增量漂移槽执行异常（第 56 槽·crash 即拦）: %s",
        fail_msg="本批改动的内联脚本字节已变但 CSP meta 未同步（跑 python scripts/generate_csp.py）",
        marker_msg="CSP 增量漂移槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="CSP 增量漂移门禁通过（%s）",
        ok_line=-1,
    ),
    # W1110：CSS 变量自引用判据挂第 57 槽——本批施工⑤核档时实测抓出的真实缺陷：
    # W1108 批把 chart-design 两页 INLINED 副本 :root 里的图表令牌定义改成「--chart-1: var(--chart-1)」
    # 自引用 ⇒ 浏览器在 computed-value time 判为**无效值** ⇒ getComputedStyle 返回**空串**
    # ⇒ 连带动使用它的 --accent 一并失效 ⇒ 图表主题色回落为黑/继承色。
    # 这类缺陷全绿（CSP/结构/内联语法等门禁都不看 CSS 变量语义·页面照常渲染只是颜色不对）⇒ 机器判据缺位是根因。
    _StrictGate(
        section="CSS变量自引用",
        script="check_css_var_selfref.py",
        args=("--gate",),
        timeout=180,
        marker="---- CSS 变量自引用：",
        crash_msg="CSS 变量自引用槽执行异常（第 57 槽·crash 即拦）: %s",
        fail_msg="CSS 变量自引用（--X: var(--X)）⇒ 浏览器解析为空串·连带引用变量一并失效",
        marker_msg="CSS 变量自引用槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="CSS 变量自引用门禁通过（%s）",
        ok_line=-1,
    ),
    # W1135：d3 动效守卫覆盖率判据挂第 58 槽——站内 reduced-motion 契约（DESIGN.md §5.3）
    # 要求用户开启「减少动态效果」时 d3 图表的 .duration()/.delay() 必须归零，但既有门禁
    # 只清零**裸数字实参**（BARE）⇒ **表达式实参**（EXPR）未套守卫 ⇒ reduced-motion 用户
    # 仍会经历动效与延迟（机器判据缺位是根因）；守卫变量名须枚举 MOYUN_RM 与 REDUCE_MOTION
    # 两种命名（只认一种会漏判真实缺陷）。
    _StrictGate(
        section="动效守卫覆盖",
        script="check_motion_guard.py",
        timeout=180,
        marker="---- 第 58 门禁 动效守卫覆盖：",
        crash_msg="动效守卫覆盖槽执行异常（第 58 槽·crash 即拦）: %s",
        fail_msg="d3 动效实参未套守卫变量（GUARDED 之外的实参形态一律判红·本批新增第 58 槽）",
        marker_msg="动效守卫覆盖槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="动效守卫覆盖门禁通过（%s）",
        ok_line=-1,
    ),
    # W1135：assets/design 目录清单对拍判据挂第 59 槽——design 审查 P2-5 实测目录文档
    # 声明过磁盘上不存在的文件，且代码块里的旧目录树整段指向已废弃的一次性工作区；既有门禁
    # 无一在管「声明 vs 磁盘」⇒ 清单失准只能靠人工发现。
    _StrictGate(
        section="design 资产清单",
        script="check_design_asset_manifest.py",
        timeout=180,
        marker="---- 第 59 门禁 design 资产清单对拍：",
        crash_msg="design 资产清单对拍槽执行异常（第 59 槽·crash 即拦）: %s",
        fail_msg="assets/design 清单声明与磁盘实况失准（声明存在但磁盘不存在即判红·本批新增第 59 槽）",
        marker_msg="design 资产清单对拍槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="design 资产清单对拍门禁通过（%s）",
        ok_line=-1,
    ),
    # W1135：tooltip 多行间距判据挂第 60 槽——W1105 批把 EN 站私有 .tooltip{} 盒样式收敛为
    # 规范 .chart-tooltip，但遗留 ZH 页的旧类名规则从未命中（死代码）⇒ tooltip 多行内容一直
    # 挤在一起；本槽在运行层（playwright 真实计算样式）把该修复变成机器判据。
    _StrictGate(
        section="tooltip 多行间距",
        script="check_tooltip_spacing.py",
        timeout=300,
        marker="---- 第 60 门禁 tooltip 多行间距：",
        crash_msg="tooltip 多行间距槽执行异常（第 60 槽·crash 即拦）: %s",
        fail_msg="tooltip 多行间距不合规（规范规则未命中/间距未取 --space-2/旧死规则残留·本批新增第 60 槽）",
        marker_msg="tooltip 多行间距槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="tooltip 多行间距门禁通过（%s）",
        ok_line=-1,
    ),
    # W1141：数据集溯源判据挂第 61 槽——22 节点/32 边关系数据补溯源字段后，若后续编辑
    # 删字段/改回目/把权重写出 0-1 都不会红；本槽把 dataset/CODING.md 的字段契约变成
    # 提交前硬判据（含页面 EMBEDDED 同步标记）。
    _StrictGate(
        section="数据集溯源",
        script="check_dataset_provenance.py",
        timeout=120,
        marker="---- 第 61 门禁 数据集溯源：",
        crash_msg="数据集溯源槽执行异常（第 61 槽·crash 即拦）: %s",
        fail_msg="数据集溯源字段缺失/引用不闭合/回目或权重越界（本批新增第 61 槽）",
        marker_msg="数据集溯源槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="数据集溯源门禁通过（%s）",
        ok_line=-2,
    ),
    # W1149：reader 完整性四判据（占位词 / GitHub 链接 / 单 h1 / 标题唯一）合并为一条门禁，
    # 避免为同一产物族拆四个槽；判据与自测在 check_reader_integrity.py。
    _StrictGate(
        section="reader完整性",
        script="check_reader_integrity.py",
        timeout=120,
        marker="---- 第 62 门禁 reader 完整性：",
        crash_msg="reader 完整性槽执行异常（第 62 槽·crash 即拦）: %s",
        fail_msg="reader 占位词/GitHub 链接/h1/标题唯一性违规（本批新增第 62 槽）",
        marker_msg="reader 完整性槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="reader 完整性门禁通过（%s）",
        ok_line=-1,
    ),
    # W1149：dataset 清单与 schema 对拍——README 41/44 与体积失真、权重两套量纲、
    # sankey 数字端点无声明、chapter=0 哨兵、17 空数组 + 1 null 无归类。
    _StrictGate(
        section="数据集清单",
        script="check_dataset_manifest.py",
        timeout=120,
        marker="---- 第 63 门禁 数据集清单：",
        crash_msg="数据集清单槽执行异常（第 63 槽·crash 即拦）: %s",
        fail_msg="dataset README/量纲/哨兵/端点/空值状态违规（本批新增第 63 槽）",
        marker_msg="数据集清单槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="数据集清单门禁通过（%s）",
        ok_line=-1,
    ),
    # W1165（V4 375px 回归）：移动视口触摸尺寸与内容裁剪契约。实测 99 页中 84 页触摸目标低于
    # WCAG 2.5.8 的 24px 线，根因分散四层（cite 样式寄生 JS / 页脚 nav 不换行 / 图例项无触摸尺寸 /
    # 5 列网格挤压）。本槽做毫秒级静态契约校验（CSS/JS 单一事实源 key 声明）＋ 采信探针全量报告；
    # 探针本体（84 秒/99 页）不进 pre-commit，由批收尾手动执行。
    _StrictGate(
        section="移动视口",
        script="check_mobile_viewport.py",
        # W1265（1-5）：接入 --scope en ⇒ EN 138 页纳入移动视口断言（A8 静态契约 + B4 EN 档探针报告采信）
        args=("--scope", "en"),
        timeout=60,
        marker="---- 第 64 门禁 移动视口：",
        crash_msg="移动视口槽执行异常（第 64 槽·crash 即拦）: %s",
        fail_msg="移动视口触摸/裁剪契约违规（本批新增第 64 槽）",
        marker_msg="移动视口槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="移动视口门禁通过（%s）",
        ok_line=-1,
    ),
    # W1167（MVP 迁移批③）：audit-1 唯一 major 的判据化——主导航正本分发全站一致（brief 定量
    # 「导航一致率 100%」机器形态）。判据同源引用 w1167_nav_inject 正本，不复制清单。
    _StrictGate(
        section="导航一致性",
        script="check_nav_parity.py",
        timeout=120,
        marker="---- 第 65 门禁 导航一致性：",
        crash_msg="导航一致性槽执行异常（第 65 槽·crash 即拦）: %s",
        fail_msg="主导航正本一致性违规（第 65 槽·audit-1 判据化）",
        marker_msg="导航一致性槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="导航一致性门禁通过（%s）",
        ok_line=-1,
    ),
    # W1167：story-2 三态徽标覆盖+读者语言判据化（audit-6 透明度不一致的清偿面）。
    _StrictGate(
        section="数据徽标",
        script="check_data_badge_coverage.py",
        timeout=60,
        marker="---- 第 66 门禁 数据徽标：",
        crash_msg="数据徽标槽执行异常（第 66 槽·crash 即拦）: %s",
        fail_msg="三态徽标覆盖/文案违规（第 66 槽·story-2 判据化）",
        marker_msg="数据徽标槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="数据徽标门禁通过（%s）",
        ok_line=-1,
    ),
    # W1168（统计单轨收敛批）：埋点契约判据化——metric 蓝图 11 组 must 事件与仓内发射面双向对拍。
    # 根因面：此前「事件有没有埋」只有人工读 spark-output/metric.json，删调用/改事件名/清单与
    # 代码漂移全链零红灯（W1167 双轨期实证 nav_click 声明式属性被剥壳即静默失效）。
    # 判据同源引用 w1167_nav_inject / w1167_badge_inject / generate_csp 正本，不复制清单。
    _StrictGate(
        section="统计事件契约",
        script="check_stat_events.py",
        timeout=60,
        marker="---- 第 67 门禁 统计事件契约：",
        crash_msg="统计事件契约槽执行异常（第 67 槽·crash 即拦）: %s",
        fail_msg="统计事件清单与发射面漂移（第 67 槽·埋点契约判据化）",
        marker_msg="统计事件契约槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="统计事件契约门禁通过（%s）",
        ok_line=-1,
    ),
    # W1170（V1 首批）：首页 KPI 卡片与 stats.json 权威值对拍——实测 5 项全部滞后（累计少 41 篇）
    # 且同页段落文字与卡片自相矛盾（文字 44/215/209 vs 卡片 43/199/199）。硬编码数字无联动机制，
    # 本项目按「读 1 HTML + 1 JSON」毫秒级恒跑，防再滞后。
    # W1178：把「检索假阳性」变成机器判据——类名/CSS 命中不等于结构存在。
    # W1177 实证：grep -c cite-block = 7 全是 CSS 选择器，HTML 结构 0，新页 C3 判红。
    _StrictGate(
        section="模板结构契约",
        script="check_template_contract.py",
        timeout=60,
        marker="---- 第 69 门禁 模板契约：",
        crash_msg="模板契约槽执行异常（第 69 槽·crash 即拦）: %s",
        fail_msg="模板结构契约违规（本批新增第 69 槽）",
        marker_msg="模板契约槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="模板结构契约门禁通过（%s）",
        ok_line=-1,    ),
    _StrictGate(
        section="dashboard KPI",
        script="check_dashboard_kpi.py",
        timeout=60,
        marker="---- 第 68 门禁 dashboard KPI：",
        crash_msg="dashboard KPI 槽执行异常（第 68 槽·crash 即拦）: %s",
        fail_msg="首页 KPI 与 stats.json 失配（本批新增第 68 槽）",
        marker_msg="dashboard KPI 槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="dashboard KPI 门禁通过（%s）",
        ok_line=-1,    ),
    # W1208：把 C-8「产物面禁硬编码服务端地址」守卫挂上第 70 槽——此前该守卫只有
    # 人工跑（脚本自证 6/6 + pytest 11/11），**未接任何提交门禁 ⇒ 产物面回填一处
    # 回环地址不会被拦**（本批盲审 P2-3）。恒跑：判据与改动范围无关。
    _StrictGate(
        section="产物服务地址",
        script="check_no_hardcoded_endpoint.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 70 门禁 产物服务地址：",
        crash_msg="产物服务地址槽执行异常（第 70 槽·crash 即拦）: %s",
        fail_msg="产物面存在硬编码服务端地址（契约 C-8 禁止·本批新增第 70 槽）",
        marker_msg="产物服务地址槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="产物服务地址门禁通过（%s）",
        ok_line=-1,    ),
    # W1210：把坑表 E-225 的正解（占位符只许落在**非哈希载体**上）从「人工一次性实测」
    # 升级为常驻机器门禁——W1207 实测「内联 script 块内占位符命中 0」但那是一次性人工
    # 读数，无防复发机制；W1208 方案档 §13.10 明列本项为「明确未做·建议下一并挂槽」。
    # 恒跑：判据与改动范围无关（任何提交都可能夹带产物面占位符改写）。
    _StrictGate(
        section="占位符哈希载体",
        script="check_placeholder_hash_carrier.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 71 门禁 占位符哈希载体：",
        crash_msg="占位符哈希载体槽执行异常（第 71 槽·crash 即拦）: %s",
        fail_msg="构建期占位符落在 CSP 哈希载体上（内联 <script> 块 / <script src> 属性）·部署期替换即失配⇒脚本被浏览器拒执行（本批新增第 71 槽）",
        marker_msg="占位符哈希载体槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="占位符哈希载体门禁通过（%s）",
        ok_line=-1,    ),
    # W1232：第 72 槽 emoji 残留棘轮（审计登记「emoji/icon 探针挂槽裁决」清偿）——
    # 623 处存量一刀 FAIL 不可执行，裁决为「静态残留只降不升」基线棘轮
    # （scripts/output/emoji-residue-baseline.txt·超基线判红·低于不自动收紧）；
    # browser 实测段（图标渲染正确性）仍全量硬判据。恒跑。
    _StrictGate(
        section="emoji残留棘轮",
        script="check_emoji_icons.py",
        args=("--gate", "--no-browser"),
        timeout=300,
        marker="---- 第 72 门禁 emoji 残留棘轮：",
        crash_msg="emoji 残留棘轮槽执行异常（第 72 槽·crash 即拦）: %s",
        fail_msg="emoji 残留超基线或图标渲染判据 FAIL（只降不升棘轮·本批新增第 72 槽）",
        marker_msg="emoji 残留棘轮槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="emoji 残留棘轮门禁通过（%s）",
        ok_line=-1,
    ),
    # W1232：第 73 槽 reader/RSS 产物新鲜度（审计登记「reader/rss 新鲜度门禁」清偿）——
    # git 视角产物提交时间 ≥ 输入（docs/01-06 + source + 生成器）最新变更；
    # 工作树 mtime 兜「已重建待提交」窗口。首跑实证抓到 reader/rss 双陈旧欠账并随批重建。
    _StrictGate(
        section="readerRSS新鲜度",
        script="check_reader_rss_fresh.py",
        args=("--gate",),
        timeout=300,
        marker="---- reader/RSS 新鲜度：",
        crash_msg="reader/RSS 新鲜度槽执行异常（第 73 槽·crash 即拦）: %s",
        fail_msg="reader/RSS 产物落后于输入（重跑 build_reader.py / gen_rss.py·本批新增第 73 槽）",
        marker_msg="reader/RSS 新鲜度槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="reader/RSS 新鲜度门禁通过（%s）",
        ok_line=-1,
    ),
    # W1232：第 74 槽治理文档体积窗口（P2-4·对抗审查 2026-11-06 登记待批·用户令开工即批）——
    # check_doc_size_budget 判据本体（体积阈值/段行密度/C7 概要块）此前只在 preflight
    # 提示位（WARN 不阻断·pre-commit 不可见）；升格 verify 槽后体积超窗/密度超限阻断提交。
    _StrictGate(
        section="治理文档体积窗口",
        script="check_doc_size_budget.py",
        args=("--gate",),
        timeout=120,
        marker="---- 第 74 门禁 治理文档体积窗口：",
        crash_msg="治理文档体积窗口槽执行异常（第 74 槽·crash 即拦）: %s",
        fail_msg="治理文档体积超窗或密度超限（腾窗=archive_segments.py·本批新增第 74 槽）",
        marker_msg="体积窗口槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="治理文档体积窗口门禁通过（%s）",
        ok_line=-1,    ),

    # W1264：第 75 槽明暗两态截图差异（E-245 机器化）——
    # 坑位 E-245：视觉改动的截图「看起来不一样」不等于「真的不一样」（暗色态可能整版复制亮色图，
    # 而探针全绿）。本槽对抽样页产出明暗两态截图并做**双校验**：底色 computed 读数必须不同且
    # 暗态更暗 + 两态 PNG 字节数必须不同。fail-closed（探针无有效输出即判红）。
    _StrictGate(
        section="明暗两态截图差异",
        script="check_screenshot_theme_delta.py",
        args=(),
        timeout=600,
        # W1530 普查实证：本段产 4 页×2 态截图与探针脚本，全在 gitignore 目录内（对
        # 仓库面指纹不可见），登记在此是让「谁在写盘」在注册面一眼可查。
        writes=("scripts/output/theme-delta-shots/",),
        marker="---- 明暗两态截图差异判据：",
        crash_msg="明暗两态截图差异槽执行异常（第 75 槽·crash 即拦）: %s",
        fail_msg="明暗两态截图未真不同（暗色态可能未生效或暗色图复制亮色图·E-245·本批新增第 75 槽）",
        marker_msg="明暗两态截图差异槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="明暗两态截图差异门禁通过（%s）",
        ok_line=-1,
    ),

    # W1264：第 76 槽公共层样式覆盖率下限与棘轮——「换皮能否终结拼贴感」不取决于设计
    # 多好看，而取决于新语言的公共层能管住多少页面样式（现役 113/953 = 11.9% 宽口径）。
    # 本槽把「样式治理水平」变成可量化持续指标：低于下限判红（棘轮不许退）·未达目标仅 WARN。
    _StrictGate(
        section="公共层样式覆盖率",
        script="check_public_layer_coverage.py",
        args=(),
        timeout=300,
        marker="---- 公共层覆盖率：",
        crash_msg="公共层覆盖率槽执行异常（第 76 槽·crash 即拦）: %s",
        fail_msg="公共层样式覆盖率低于下限（棘轮破·拼贴感将复现·本批新增第 76 槽）",
        marker_msg="公共层覆盖率槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="公共层样式覆盖率门禁通过（%s）",
        ok_line=-1,
    ),

    # W1264：第 77 槽视觉身份判据（E-250 机器化）——「禁令会定义答案空间」，正解可能被挡在
    # 答案空间外 ⇒ 产出「正确但无身份」的东西。本槽把「身份」变成可量化指标：全站通用色
    # （覆盖 ≥80% 页·去重口径）的暖承载/冷数据配比。默认只报告不判定（下限=0），
    # 待基线确认后再设棘轮下限。fail-closed（未扫到 HTML 即判红）。
    _StrictGate(
        section="视觉身份判据",
        script="check_design_identity.py",
        args=("--min-warm-ratio", "0"),
        timeout=300,
        marker="---- 视觉身份判据：",
        crash_msg="视觉身份判据槽执行异常（第 77 槽·crash 即拦）: %s",
        fail_msg="视觉语言身份退化（暖承载占比低于下限·E-250·本批新增第 77 槽）",
        marker_msg="视觉身份判据槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="视觉身份判据门禁通过（%s）",
        ok_line=-1,
    ),

    # W1265 批一（判据补盲）——第 78 槽 EN 数据源语言隔离：
    # EN 页的 fetch 目标指向 ../data/json/（中文数据集）⇒ http(s) 部署形态下英文站整段渲染中文
    # （审查报告 P0-1·13 页/38 调用点）。判据：EN 页装载目标不得落在中文数据集目录。
    _StrictGate(
        section="EN数据源隔离",
        script="check_en_data_source.py",
        args=(),
        timeout=120,
        marker="---- 第 78 门禁 EN 数据源语言隔离：",
        crash_msg="EN 数据源隔离槽执行异常（第 78 槽·crash 即拦）: %s",
        fail_msg="EN 页 fetch 目标指向中文数据集（英文站渲染中文·本批新增第 78 槽）",
        marker_msg="EN 数据源隔离槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="EN 数据源隔离门禁通过（%s）",
        ok_line=-1,
    ),

    # W1265：第 79 槽回退块保真度——AGENTS L101 铁律「内嵌回退」的实质判据：
    # 回退块不得是 mock 假数据，且条目数须等于真值（现行 3 页 mock 回退·含 EN 对应页）。
    _StrictGate(
        section="回退块保真",
        script="check_fallback_fidelity.py",
        args=(),
        timeout=120,
        marker="---- 第 79 门禁 回退块保真度：",
        crash_msg="回退块保真度槽执行异常（第 79 槽·crash 即拦）: %s",
        fail_msg="回退块含 mock 或条目数不等于真值（离线形态数据残缺·本批新增第 79 槽）",
        marker_msg="回退块保真度槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="回退块保真度门禁通过（%s）",
        ok_line=-1,
    ),

    # W1265：第 80 槽 SVG 文字对比度 ≥ 3:1（审查报告 P1-5：5 页/112 处·最差 cr=1.1）。
    # 探针本体：scripts/svg_text_contrast_probe.js（file:// 口径·4 态·批收尾手动跑）。
    # 采信探针报告 scripts/output/svg_text_contrast_report.json（file:// 口径·4 态）；
    # 报告缺失 = fail-closed（拒绝通过——证据不在即判据未执行）。
    _StrictGate(
        section="SVG文字对比度",
        script="check_svg_text_contrast.py",
        args=(),
        timeout=120,
        marker="---- 第 80 门禁 SVG 文字对比度：",
        crash_msg="SVG 文字对比度槽执行异常（第 80 槽·crash 即拦）: %s",
        fail_msg="图表 SVG 文字对比度 < 3:1（不可读文字·本批新增第 80 槽）",
        marker_msg="SVG 文字对比度槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="SVG 文字对比度门禁通过（%s）",
        ok_line=-1,
    ),

    # W1265：第 81 槽页面引用 → 已部署闭合性（审查报告 P2-5：74 页/222 个 fetch 目标 http 下 404
    # 静默回退内嵌）。扩展 _check_json_copies.py；--closure-only 只判闭合面（副本对账仍为本地自检）。
    _StrictGate(
        section="页面引用闭合",
        script="check_json_copies.py",
        args=("--closure-only",),
        timeout=120,
        marker="---- 第 81 门禁 页面引用闭合性：",
        crash_msg="页面引用闭合性槽执行异常（第 81 槽·crash 即拦）: %s",
        fail_msg="页面 fetch 目标未部署（http 下 404 静默回退·本批新增第 81 槽）",
        marker_msg="页面引用闭合性槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="页面引用闭合性门禁通过（%s）",
        ok_line=-1,
    ),
    # W1266：第 82 槽图表内容完备度（内容层四项：来源标注 / 结论段 / tooltip / 图例）。
    # 含渲染级复核（RENDER_RULEBOOK）与页面哈希防绕过闸；基线内=存量不计 FAIL。
    _StrictGate(
        section="图表内容完备度",
        script="check_chart_content_completeness.py",
        args=(),
        timeout=180,
        marker="---- 第 82 门禁 图表内容完备度：",
        crash_msg="图表内容完备度槽执行异常（第 82 槽·crash 即拦）: %s",
        fail_msg="图表内容完备度基线外新增违例（内容层四项·本批新增第 82 槽）",
        marker_msg="图表内容完备度槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="图表内容完备度门禁通过（%s）",
        ok_line=-1,
    ),
    # W1266：第 83 槽 SVG 标签裁切与重叠（四向越界 + 同容器重叠·窄宽双口径并列）。
    # 采信 chart_label_clipping_probe.js 的报告（报告缺失/零命中 ⇒ fail-closed）。
    _StrictGate(
        section="SVG标签裁切",
        script="check_chart_label_clipping.py",
        args=(),
        timeout=120,
        marker="---- 第 83 门禁 SVG 标签裁切与重叠：",
        crash_msg="SVG 标签裁切与重叠槽执行异常（第 83 槽·crash 即拦）: %s",
        fail_msg="SVG 标签裁切与重叠基线外新增违例（窄宽双口径·本批新增第 83 槽）",
        marker_msg="SVG 标签裁切与重叠槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="SVG 标签裁切与重叠门禁通过（%s）",
        ok_line=-1,
    ),
    # W1336：第 84 槽 归档覆盖（T5 覆盖完备性 + T6 总量·用户 2026-11-27 批准升为阻断）。
    # 只拦 T5/T6——T1b/T2/T3 属存量债务与报告面，避免门禁长期常红（见 --gate 语义）。
    _StrictGate(
        section="归档覆盖",
        script="check_archive_health.py",
        args=("--gate",),
        timeout=180,
        marker="---- 归档覆盖门禁（T5/T6）：",
        crash_msg="归档覆盖槽执行异常（第 84 槽·crash 即拦）: %s",
        fail_msg="归档覆盖失配（台账声明已收官的号缺段 / 同号多卷 / archive/docs 总量超限）",
        marker_msg="归档覆盖槽输出缺汇总行（疑似未真正执行·防静默跳过）: %r",
        ok_msg="归档覆盖门禁通过（%s）",
        ok_line=-1,
    ),
    # W1518：第 85 槽 人物出场双源（S-24 家族化补对·character_appearance 重跑真值 ↔ 页面 EMBEDDED）。
    # 与第 40 槽同族：重跑确定性分析器为真值，使校验器在 CI 可复现；漂移即 FAIL。
    _StrictGate(
        section="人物出场双源",
        script="check_character_appearance_sync.py",
        timeout=300,
        marker="---- 第 85 门禁 人物出场双源同步：",
        crash_msg="人物出场双源门禁执行异常（第 85 槽·crash 即拦）: %s",
        fail_msg="人物出场双源漂移",
        marker_msg="人物出场双源门禁输出缺汇总行（疑似未真正执行·防静默跳过）：%r",
        ok_msg="人物出场双源门禁通过（%s）",
        ok_line=-2,
    ),
]
# ---- 注册表派生与一致性防线（W781 R-1·挂槽「五处同改」收敛）----
# 派生：section→marker 映射自 _STRICT_GATES 元组（W780 实证对拍逐项相等）——新挂槽只改
# 门禁元组与 EXPECTED_SECTION_NAMES 两处，漏改由 _assert_registry_consistent() 启动期
# fail-fast（防静默跳过/CI 红延迟暴露·K11 接线缺失型同族）。
_GATE_SUMMARY_MARKERS = {g.section: g.marker for g in _STRICT_GATES if getattr(g, "marker", "")}

# 仅 full 档生效的门禁段（刻意登记·不在任何 scope 子集）：仓库全域面，docs/site 变更子集
# 不触碰其判据分母——漏登记此集合的段会在 R-1 断言红（W713 内联段盲区同族的显式化）。
_FULL_ONLY_SECTIONS = {"脚本覆盖", "目录文档", "design 资产清单", "明暗两态截图差异", "契约门禁",
                       "发布镜像", "快照对拍", "md路径字面"}


def _assert_registry_consistent() -> None:
    """启动期注册表一致性断言（W781 R-1）：挂槽漏改任一手工面当场红，不等到 CI。

    四查：① 门禁段名互不重复；② 元组段名 ⊆ EXPECTED_SECTION_NAMES（W780 实证漏
    「目录文档」于顺序表·旧自洽锁单向查缺抓不到多段）；③ 元组相对序 == EXPECTED 相对序
    （执行序漂移即红）；④ 不在任何 scope 子集的段必须登记 _FULL_ONLY_SECTIONS。
    """
    gate_sections = [g.section for _l in (_SIMPLE_GATES_PRE_A11Y, _SIMPLE_GATES_POST_A11Y, _STRICT_GATES) for g in _l]
    dupes = sorted({s for s in gate_sections if gate_sections.count(s) > 1})
    assert not dupes, "门禁段名重复（挂槽漏改·R-1）： %r" % dupes
    expected_set = set(EXPECTED_SECTION_NAMES)
    missing = [s for s in gate_sections if s not in expected_set]
    assert not missing, "门禁元组段名未入 EXPECTED_SECTION_NAMES（挂槽漏改·R-1·W780 第 45 槽同型）： %r" % missing
    order_in_expected = [n for n in EXPECTED_SECTION_NAMES if n in set(gate_sections)]
    assert order_in_expected == gate_sections, "门禁执行序与 EXPECTED_SECTION_NAMES 相对序不一致（R-1）： %r vs %r" % (
        gate_sections,
        order_in_expected,
    )
    unscoped = set(gate_sections) - _SCOPE_CORE - SCOPE_DOCS_SECTIONS - SCOPE_SITE_SECTIONS
    unregistered = sorted(unscoped - _FULL_ONLY_SECTIONS)
    assert not unregistered, "门禁段不在任何 scope 子集且未登记 _FULL_ONLY_SECTIONS（R-1）： %r" % unregistered


def _run_simple_gate(ctx, gate):
    """简单委托门禁通用体（W728 重构）：替代原 18 个同构 try/run/tail 段。

    输出口径与逐段内联版逐字节一致；scope 跳过时经 ctx._scoped_run 拿伪造结果走 ok 路径。
    W831 B1 根修（用户批准·T03 D-01 遗留·CLAUDE.md 第 10 条）：异常路径由 WARN 改 FAIL——
    子进程崩溃/超时 = 判据不可执行，记 WARN 会使 18/33 委托段崩溃即降级、整轮仍「核心全部
    通过 ✅」+ exit 0（假绿面根除·对齐 _run_strict_gate 语义）；唯一保留的 WARN 是
    Gate.missing_warn 登记的运行期缺失降级（W424 M2·仅 2 个 node 段·显式 opt-in）。
    """
    ctx.section(gate.section)
    exe = "node" if gate.runner == "node" else sys.executable
    cmd = [exe, os.path.join(_HERE, gate.script)] + list(gate.args)
    try:
        r = ctx.run(cmd, capture_output=True, text=True, timeout=gate.timeout, section=gate.section)
    except FileNotFoundError as e:
        if gate.missing_warn:
            ctx.rep.warn(gate.missing_warn)  # W424 M2 登记式降级（node 运行期缺失·受控）
        else:
            ctx.rep.fail(gate.warn_msg % e)  # 未登记降级 → fail-closed（判据不可执行即红）
        return
    except Exception as e:
        ctx.rep.fail(gate.warn_msg % e)  # W831：crash/timeout → FAIL（原 WARN·假绿面根除）
        return
    tail = r.stdout.splitlines()[-gate.tail_out :] + r.stderr.splitlines()[-gate.tail_err :]
    first = tail[0] if tail else "无输出"
    if r.returncode == 0:
        ctx.rep.ok(gate.ok_msg % first)
    elif gate.severity == "warn":
        ctx.rep.warn(
            "%s（exit %d）：%s%s" % (gate.fail_msg, r.returncode, " / ".join(tail[: gate.fail_tail]), gate.fail_suffix)
        )
    else:
        ctx.rep.fail(
            "%s（exit %d）：%s%s" % (gate.fail_msg, r.returncode, " / ".join(tail[: gate.fail_tail]), gate.fail_suffix)
        )


def _strict_fail_detail(gate, stdout_lines, stderr_lines):
    """严格段失败回显明细（W1367：fail_tail 参数化推广为 stdoutN·"stdout4" 向后兼容）。

    标准口径 = stdout 末 1 行 + stderr 末 2 行；"stdoutN" = stdout 末 N 行。
    第 43 槽用 "stdout6" ⇒ 失败消息带出「probe_error 页 / FAIL 明细」行——此前只回显
    末 1 行汇总，失败页面名不进 CI 日志 ⇒ 每次 flaky 只能靠重跑定位。
    """
    ft = gate.fail_tail if isinstance(gate.fail_tail, str) else ""
    if ft.startswith("stdout"):
        n = int(ft[6:]) if ft[6:].isdigit() else 4
        return " / ".join(stdout_lines[-n:])
    tail = stdout_lines[-1:] + stderr_lines[-2:]
    return " / ".join(tail[:6])


def _run_strict_gate(ctx, gate):
    """严格委托门禁通用体（W728 重构）：crash 即拦 + 汇总行防静默跳过（W650 四段式）。

    与原 15 个逐段内联版输出逐字节一致；AGENTS分层 的 fail 尾行口径（stdout 末 4 行）
    经 fail_tail="stdout4" 参数化，其余段为标准 tail（stdout 末 1 行 + stderr 末 2 行）。
    """
    ctx.section(gate.section)
    exe = "node" if gate.runner == "node" else sys.executable
    try:
        r = ctx.run(
            [exe, os.path.join(_HERE, gate.script)] + list(gate.args),
            capture_output=True,
            text=True,
            timeout=gate.timeout,
            section=gate.section,
        )
    except Exception as e:
        ctx.rep.fail(gate.crash_msg % e)
        return
    if r.returncode != 0:
        detail = _strict_fail_detail(gate, r.stdout.splitlines(), r.stderr.splitlines())
        ctx.rep.fail("%s（exit %d）：%s" % (gate.fail_msg, r.returncode, detail))
    elif gate.marker not in r.stdout:
        ctx.rep.fail(gate.marker_msg % r.stdout[-160:])
    else:
        lines = r.stdout.splitlines()
        if gate.ok_line == -1:
            detail = lines[-1] if lines else "无输出"
        else:
            detail = lines[-2] if len(lines) >= 2 else "无输出"
        ctx.rep.ok(gate.ok_msg % detail)


# ---------------------------------------------------------------------------
# 内联逻辑段函数（11 个非委托段 + 2 个 bespoke 委托段·W728 重构从 main() 提取）
# ---------------------------------------------------------------------------


def _gate_expected_version(ctx):
    """期望版本：动态取自 CHANGELOG 现役版段（W518；页脚为滞后型手工工件，降级为新鲜度检查）。"""
    ctx.section("期望版本")
    ctx.ver, ctx.wnum = latest_version_from_changelog(_read(os.path.join(ROOT, "CHANGELOG.md")))
    if ctx.wnum is None:
        ctx.rep.fail("CHANGELOG.md 未解析出现役版段（期望 ### W###（日期）：标题 或历史 ### vX.Y.Z（日期）：W###）")
    else:
        ctx.rep.ok("期望批次动态取自 CHANGELOG 现役段 %sW%s" % (("v%s " % ctx.ver) if ctx.ver else "", ctx.wnum))


def _gate_dukou_footer(ctx):
    """dukou 页脚：新鲜度（落后现役仅 WARN）+ 全文 W### 扫描（max_w_html 供范围漂移段）。"""
    ctx.section("dukou页脚")
    html = _read(HTML)
    if not html:
        ctx.rep.fail("找不到 %s（未生成或被忽略）" % HTML)
    html_w = [int(x) for x in re.findall(r"W(\d{3,4})", html)]
    ctx.max_w_html = max(html_w) if html_w else 0

    # W711：footer 标签内联正则（页面正文含治理文档版本链引用·宽锚会误命中——锚定 <footer> 标签内首链目）
    m_f = re.search(r"<footer>.{0,200}?(?:v([\d.]+)\s+)?W(\d{3,4})", html, re.S)
    fver, fwnum = (m_f.group(1), m_f.group(2)) if m_f else (None, None)
    if fwnum:  # W711：fver 可 None（W-only 新条目）·批次键比对
        if ctx.wnum and int(fwnum) < int(ctx.wnum):
            ctx.rep.warn(
                "dukou-engine.html 页脚版本 %sW%s 落后于现役 W%s"
                "（页脚为手工工件，建议随批升版，不阻断）" % (("v%s " % fver) if fver else "", fwnum, ctx.wnum)
            )
        else:
            ctx.rep.ok("dukou-engine.html footer 版本 %sW%s" % (("v%s " % fver) if fver else "", fwnum))
    else:
        ctx.rep.fail("dukou-engine.html footer 未解析出 vX.Y.Z W###")


def _gate_six_docs(ctx):
    """降级六文档同步校验（W393·W1521 收敛）：核心 2 份缺失 v/W 阻断。

    W1521：辅助 4 份（README/STRUCTURE/项目说明/file-index）的版本行检查随级联面收缩退役
    ——四份文件不再每批推进，字面量冻结为快照，对拍语义失效；A4 计数检查独立保留。
    顺带累积 doc_all（六文档全文拼接）供范围漂移段消费。
    """
    ctx.section("六文档同步")
    for d in DOCS:
        p = os.path.join(ROOT, d)
        c = _read(p)
        ctx.doc_all += c
        if d not in CORE_DOCS:
            ctx.rep.ok("%s 随级联面收缩冻结为快照（W1521·不再对拍版本行）" % d)
            continue
        if not c:
            ctx.rep.fail("缺失核心文档: %s" % d)
            continue
        if ctx.ver and ("v" + ctx.ver) not in c:
            ctx.rep.fail("%s 不含版本 v%s（旧疾风险·核心阻断）" % (d, ctx.ver))
            continue
        if ctx.wnum and ("W" + ctx.wnum) not in c:
            ctx.rep.fail("%s 不含 W%s 里程碑 token（旧疾风险·核心阻断）" % (d, ctx.wnum))
            continue
        ctx.rep.ok("%s 含 %sW%s" % (d, ("v%s / " % ctx.ver) if ctx.ver else "", ctx.wnum))


def _gate_scope_drift(ctx):
    """范围漂移检测：html 引用 W### 不得超出六文档+归档已记录范围（W417 归档纳入扫描）。"""
    ctx.section("范围漂移")
    doc_w = [int(x) for x in re.findall(r"W(\d{3,4})", ctx.doc_all)]
    for a in ARCHIVE_DOCS:
        doc_w += [int(x) for x in re.findall(r"W(\d{3,4})", _read(os.path.join(ROOT, a)))]
    max_w_doc = max(doc_w) if doc_w else 0
    if ctx.max_w_html > max_w_doc:
        ctx.rep.fail(
            "范围漂移：%s 引用到 W%d，但六文档+归档最高仅记到 W%d（疑似未记录的改动，需补记或回退）"
            % (os.path.basename(HTML), ctx.max_w_html, max_w_doc)
        )
    else:
        ctx.rep.ok("无范围漂移（html 最高 W%d ≤ 文档+归档最高 W%d）" % (ctx.max_w_html, max_w_doc))


def _gate_a4_count(ctx):
    """A4 计数一致性（W722 双形态·**W1477 改动态读 stats a4_docs**）。

    病根：W722 把数字写死成 209 ⇒ A4 增篇（209→210）后判据恒红，只能改文档数字
    迎合判据（补丁）。W1477 改为读 `scripts/output/stats.json` 的 `a4_docs.value`
    （与 stats 生成器同源）；读不到 ⇒ fail-closed（不认可信）。双形态保留：
    裸字面量「N 篇」或实体标记「N<!--stats:a4_docs--> 篇」。
    """
    ctx.section("A4计数")
    import json as _json
    try:
        _n = _json.load(open(os.path.join(ROOT, "scripts/output/stats.json"), encoding="utf-8"))["a4_docs"]["value"]
    except Exception as _e:
        ctx.rep.fail("A4 计数判据无法读取 stats.json a4_docs（fail-closed）：%s" % _e)
        return
    _a4_re = re.compile(r"%d(?:<!--stats:a4_docs-->)?\s*篇" % _n)
    miss = []
    for d in A4_DOCS:
        c = _read(os.path.join(ROOT, d))
        if not _a4_re.search(c):
            miss.append(d)
    if miss:
        ctx.rep.fail("A4 计数不一致（缺 '%d 篇/%d<!--stats:a4_docs--> 篇'）：%s" % (_n, _n, ", ".join(miss)))
    else:
        ctx.rep.ok("A4 计数一致（四份文档均含 '%d 篇' 或实体标记形态）" % _n)


def _gate_a1_a6_count(ctx):
    """A1-A6 真实文件计数 vs README 声明（W417 新增，防计数声明失真；口径见 doc_areas）。"""
    ctx.section("A1-A6计数")
    readme_txt = _read(os.path.join(ROOT, "README.md"))
    m_cnt = re.search(r"共\s*(\d+)\s*篇", readme_txt)
    actual_total = 0
    for name, d in A_AREAS:
        n = count_content_md(d)
        if n < 0:
            ctx.rep.warn("%s 目录缺失: %s" % (name, d))
            continue
        actual_total += n
    if m_cnt:
        declared = int(m_cnt.group(1))
        if actual_total == declared:
            ctx.rep.ok(
                "A1-A6 真实文件计数 %d 篇 == README 声明 %d 篇（排除各板块 README.md）" % (actual_total, declared)
            )
        else:
            ctx.rep.fail(
                "A1-A6 真实文件计数 %d 篇 != README 声明 %d 篇（计数漂移，需同步 README 声明）"
                % (actual_total, declared)
            )
    else:
        # W1050：README 带 doc-sync:exempt 无「共 N 篇」声明 ⇒ fallback 对拍 AGENTS §1 的 stats 标记值
        # （stats 标记由 stats.py --w sweep 机器自动跟随·非手写字面量），两处都缺才 WARN。
        agents_txt = _read(os.path.join(ROOT, "AGENTS.md"))
        m_mark = re.search(r"(\d+)\s*<!--stats:a1_a6_docs-->", agents_txt)
        if m_mark:
            declared = int(m_mark.group(1))
            if actual_total == declared:
                ctx.rep.ok(
                    "A1-A6 真实文件计数 %d 篇 == AGENTS §1 stats 标记 %d 篇（README 无声明走 fallback 口径·排除各板块 README.md）"
                    % (actual_total, declared)
                )
            else:
                ctx.rep.fail(
                    "A1-A6 真实文件计数 %d 篇 != AGENTS §1 stats 标记 %d 篇（计数漂移·README 无声明走 fallback 口径）"
                    % (actual_total, declared)
                )
        else:
            ctx.rep.warn("README 未找到 '共 N 篇' 声明且 AGENTS 无 a1_a6_docs 标记，跳过 A1-A6 计数校验")


def _gate_academic_citations(ctx):
    """学术研究轨显式引用门禁（W452 新增：可核查引用硬性化）。"""
    ctx.section("学术引用")
    acad_total = 0
    acad_missing = []
    for r, _, fns in os.walk(os.path.join(ROOT, "docs")):
        for fn in fns:
            if not fn.endswith(".md"):
                continue
            c = _read(os.path.join(r, fn))
            m = re.search(r"^> 轨标：([^\r\n]+)", c, re.M)
            if not m or m.group(1).strip() != "学术研究":
                continue
            acad_total += 1
            if not re.search(r"^> 引用：.*学术论文索引", c, re.M):
                acad_missing.append(os.path.join(r, fn))
    if acad_total == 0:
        ctx.rep.warn("未发现 学术研究 轨文档，跳过显式引用门禁")
    elif acad_missing:
        ctx.rep.fail(
            "学术研究 轨文档 %d 篇缺显式引用（缺 '> 引用：' 学术论文索引 链接）：%s"
            % (len(acad_missing), ", ".join(acad_missing[:5]))
        )
    else:
        ctx.rep.ok("学术研究 轨文档 %d 篇均含显式引用（> 引用：学术论文索引 链接）" % acad_total)


def _gate_a1_navigation(ctx):
    """A1 导航相邻性断言（W422：每回导航行须指向相邻回·第1回无上/第100回无下）。"""
    ctx.section("A1导航")
    ch_dir = os.path.join(ROOT, "docs", "01-全书逐回解读")
    nav_fail = []
    if os.path.isdir(ch_dir):
        for fn in sorted(os.listdir(ch_dir)):
            m = re.match(r"^第(\d+)回-", fn)
            if not m or not fn.endswith(".md"):
                continue
            num = int(m.group(1))
            c = _read(os.path.join(ch_dir, fn))
            nm = re.search(r"(?m)^>\s*导航：.*$", c)
            if not nm:
                nav_fail.append("第%d回 无导航行" % num)
                continue
            line = nm.group(0)
            pm = re.search(r"\[上一回\]\(第(\d+)回", line)
            xm = re.search(r"\[下一回\]\(第(\d+)回", line)
            if num > 1:
                if not pm or int(pm.group(1)) != num - 1:
                    nav_fail.append("第%d回 上一回 -> %s（期望第%d回）" % (num, pm.group(1) if pm else "无", num - 1))
            elif pm:
                nav_fail.append("第1回 不应有上一回链接")
            if num < 100:
                if not xm or int(xm.group(1)) != num + 1:
                    nav_fail.append("第%d回 下一回 -> %s（期望第%d回）" % (num, xm.group(1) if xm else "无", num + 1))
            elif xm:
                nav_fail.append("第100回 不应有下一回链接")
    if nav_fail:
        ctx.rep.fail("A1 导航相邻性异常 %d 处（示例：%s）" % (len(nav_fail), nav_fail[0]))
    else:
        ctx.rep.ok("A1 导航相邻性 100/100（上一回=N-1·下一回=N+1·第1回无上/第100回全书完）")


def _gate_docs_links(ctx):
    """docs 全量链接校验（W422 建置 docs/01·W699 扩为 docs 全量：挂载即绿 5191 链接 0 broken；
    lint_links 内建三豁免=archive 冻结档/gitignore 本地件/fenced+inline code 去噪）。"""
    ctx.section("docs链接")
    try:
        r = ctx.run(
            [sys.executable, os.path.join(_HERE, "lint_links.py"), "--dir", os.path.join(ROOT, "docs")],
            capture_output=True,
            text=True,
            timeout=300,
            section="docs链接",
        )
        if r.returncode == 0:
            ctx.rep.ok("docs 全量链接校验通过（lint_links 0 broken）")
        else:
            # W700 热修：tail 只捞 BROKEN/汇总行——原 stdout[-3:] 会混入 OK 行（CI 首跑实证）
            tail = [x for x in r.stdout.splitlines() if "[BROKEN]" in x or "校验完成" in x][
                -3:
            ] + r.stderr.splitlines()[-3:]
            ctx.rep.fail("docs 存在 broken 链接（lint_links exit %d）：%s" % (r.returncode, " / ".join(tail)))
    except Exception as e:
        ctx.rep.fail("docs 链接校验执行异常: %s" % e)


def _gate_sitemap(ctx):
    """sitemap 覆盖校验（W422：防新增页面漏收录，W417 曾手工补 69→154；统计/预览页按白名单排除）。"""
    ctx.section("sitemap覆盖")
    sm_txt = _read(os.path.join(ROOT, "site", "sitemap.xml"))
    site_dir = os.path.join(ROOT, "site")
    EXCLUDED_SM = {
        "rum-viewer.html",
        "visit-viewer.html",
        "_template.html",
        "data/81-hardships-view.html",
        "data/character-relationship-3d-view.html",
        "data/_shell.html",
    }
    if sm_txt and os.path.isdir(site_dir):
        locs = set()
        for m in re.finditer(r"<loc>([^<]+)</loc>", sm_txt):
            u = m.group(1).strip().rstrip("/")
            # 剥 scheme+host 前缀：与原 `re.sub(r"^https?://[^/]+/", "", u)` 语义等价
            # （host 取首个 "/" 之前；host 为空或其后无 "/" 时原样返回），
            # 但不用正则——`[^/]+` 可跨行匹配且替换为空串 ⇒ 会被「跨行改写」守卫判为高危真删。
            if u.startswith(("http://", "https://")):
                parts = u.split("/", 3)          # ["https:", "", host, rest]
                if len(parts) == 4 and parts[2]:
                    u = parts[3]
            u = u[len("xiyouji/") :] if u.startswith("xiyouji/") else u
            locs.add(u if u else "index.html")
        actual = set()
        for root, _dirs, fnames in os.walk(site_dir):
            for fn in fnames:
                if fn.endswith(".html"):
                    rel = os.path.relpath(os.path.join(root, fn), site_dir).replace("\\", "/")
                    actual.add(rel)
        expected = {x for x in actual if x not in EXCLUDED_SM}
        miss = sorted(expected - locs)
        extra = sorted(locs - expected)
        if miss or extra:
            ctx.rep.fail(
                "sitemap 与 site 不一致：缺 %d 页（%s）、多余 %d 页（%s）"
                % (len(miss), miss[:3], len(extra), extra[:3])
            )
        else:
            ctx.rep.ok("sitemap 覆盖一致（%d 页，排除统计/预览页 %d 个）" % (len(locs), len(EXCLUDED_SM)))
    else:
        ctx.rep.warn("sitemap.xml 或 site/ 缺失，跳过 sitemap 覆盖校验")


_EMBED_RE = re.compile(r"EMBEDDED_DATA|const\s+EMBEDDED|FALLBACK|INLINE|MOCK_DATA|const\s+data\s*=|text-search-app")
# W1281：剔除公共层内联副本标记注释（<!-- INLINED CSS … -->）后再判「是否含数据内嵌回退」
# ⇒ 此前 INLINE 误匹配该注释 ⇒ site/data 全页假通过，剔除后露出真正缺回退的页。
_INLINED_MARKER_RE = re.compile(r"<!--\s*INLINED CSS.*?-->", re.S)
# W1281：存量缺口冻结清单（真缺 file:// 数据回退·非本批引入·待专项补齐）
_EMBED_FALLBACK_KNOWN = {
    "81-hardships-view.html",
    "character-dynamic-network.html",
    "character-relationship-3d-view.html",
    "customs-pass-route.html",
    "journey-spacetime.html",
    "perf-canvas-rendering.html",
    "search.html",
}


def _has_embedded_fallback(path):
    """页内是否含数据内嵌回退（剔除公共层内联副本标记注释·W1281）。"""
    txt = _INLINED_MARKER_RE.sub("", _read(path))
    return bool(_EMBED_RE.search(txt))


def _gate_embedded_fallback(ctx):
    """site/data 内嵌回退模式静态检查（W422：file:// 铁律的自动验证）。"""
    ctx.section("内嵌回退")
    data_dir = os.path.join(ROOT, "site", "data")
    no_emb = []
    frozen = []
    count = 0
    if not os.path.isdir(data_dir):
        ctx.rep.fail("site/data 目录缺失（判据分母不存在·fail-closed）")
        return
    for fn in sorted(os.listdir(data_dir)):
        if not fn.endswith(".html"):
            continue
        count += 1
        if _has_embedded_fallback(os.path.join(data_dir, fn)):
            continue
        (frozen if fn in _EMBED_FALLBACK_KNOWN else no_emb).append(fn)
    if no_emb:
        ctx.rep.fail(
            "site/data 有 %d/%d 页缺内嵌回退模式（file:// 直开风险）：%s"
            % (len(no_emb), count, ", ".join(no_emb[:5]))
        )
    if frozen:
        ctx.rep.warn(
            "site/data 存量缺内嵌回退 %d 页（已冻结登记·真缺 file:// 数据回退·待专项补齐）：%s"
            % (len(frozen), ", ".join(frozen[:5]))
        )


def _gate_a11y(ctx):
    """a11y 对比度门禁（W493 E6 转正：M1 WCAG AA，P0/P1 阻断；bespoke=JSON 汇总解析）。

    W831 B2 根修（用户批准·T03 D-01 遗留）：原实现三处 fail-open——① JSON 解析异常 →
    rep.ok「summary 解析跳过」；② 缺 summary/E2-2 键 → p01=0 静默判绿（_count_by_rule 虽
    预置全规则 0 值，但任何输出形态漂移都走这条静默绿路）；③ 外层异常 → rep.warn。三者
    都使「判据不可执行」伪装成「通过」。现改 fail-closed：解析失败/结构不符/子进程异常
    一律 FAIL（对齐 _run_strict_gate 与 _run_simple_gate W831 语义）。
    """
    ctx.section("a11y对比")
    a11y_py = os.path.join(_HERE, "a11y_audit.py")
    try:
        r = ctx.run(
            [sys.executable, a11y_py, "--dir", "site", "--format", "json", "--quiet"],
            capture_output=True,
            text=True,
            timeout=300,
            section="a11y对比",
        )
    except Exception as e:
        ctx.rep.fail("a11y 对比度门禁执行异常（判据不可执行·fail-closed·W831）: %s" % e)
        return
    if isinstance(r, _SkipResult):
        # W839 回归修复：scope 跳过时 _scoped_run 返回伪造结果（stdout 为「（--scope X 跳过）」，
        # 跳过提示已由其打印）；W834 改 fail-closed 后误把该提示串送 json.loads → docs 档提交必红。
        # 跳过不是「判据不可执行」，直接返回，不重复上报。
        return
    if r.returncode != 0:
        ctx.rep.fail("a11y_audit 失败（exit %d）：%s" % (r.returncode, (r.stderr or r.stdout).splitlines()[-1:]))
        return
    try:
        rep = json.loads(r.stdout)
    except Exception as e:
        ctx.rep.fail("a11y 审计输出不可解析（判据不可执行·fail-closed·W831）: %s" % str(e)[:120])
        return
    s = rep.get("summary") if isinstance(rep, dict) else None
    e22 = s.get("E2-2") if isinstance(s, dict) else None
    if not isinstance(e22, dict):
        ctx.rep.fail("a11y 汇总缺 summary.E2-2 结构（判据不可执行·fail-closed·W831）")
        return
    p01 = (e22.get("P0", 0) or 0) + (e22.get("P1", 0) or 0)
    if p01 == 0:
        ctx.rep.ok("a11y 对比度门禁通过（E2-2 P0/P1=0）")
    else:
        ctx.rep.fail("a11y 对比度 P0+P1=%d（M1 WCAG AA 阻断）" % p01)
        return

    # W1322 语义强化：全规则 P1=0 锁。
    # 原判据只解析 summary.E2-2 ⇒ 其余 39 条规则的 P1 没有任何阻断位（实测长期躺平
    # 12 条：4 条 E2-23 检测器假阳性已根修、8 条真实问题已修）。锁 = 合计 P1>0 即红，
    # 防止新增页面把 P1 重新带进来；P2/P3 仍不阻断（保持原判据强度不变）。
    p1_all = sum((v.get("P1", 0) or 0) for v in s.values() if isinstance(v, dict))
    if p1_all == 0:
        ctx.rep.ok("a11y 全规则 P1=0（40 条规则·W1322 锁）")
    else:
        hit = [k for k, v in s.items() if isinstance(v, dict) and (v.get("P1", 0) or 0)]
        ctx.rep.fail("a11y 全规则 P1=%d（涉 %s·W1322 锁）" % (p1_all, "、".join(hit)))


# ---------------------------------------------------------------------------
# 收尾（health 探活 / 段自洽锁 / 汇总退出码）
# ---------------------------------------------------------------------------


def _probe_health(rep):
    """可选 RAG /health 探活（仅告警，不阻断；WARN 直印不计入 warns 计数）。"""
    if "--health" in sys.argv:
        try:
            r = urllib.request.urlopen("http://127.0.0.1:8777/health", timeout=5)
            body = json.loads(r.read().decode("utf-8"))
            rep.ok("/health 存活：%s" % body)
        except Exception as e:
            print("WARN  /health 不可达（环境项，不阻断提交）：%s" % e)


def _check_section_lock(ctx):
    """门禁段自洽锁（VERIFY_SECTIONS·W663/T3）：声明段集合 == 实跑段集合，缺段即红。

    W698 scope 分级：非 full 档按生效子集断言，full 档仍断言全量 46 段。
    """
    expected_sections = (
        list(EXPECTED_SECTION_NAMES)
        if ctx.scope == "full"
        else [n for n in EXPECTED_SECTION_NAMES if n in ctx.active_sections]
    )
    ran_set = set(ctx.sections_ran)
    missing_sections = [n for n in expected_sections if n not in ran_set]
    # W781 R-1：补反向查（实跑多出声明外段=挂槽漏 EXPECTED·旧单向查放过了第 45 槽实证）
    extra_sections = [n for n in dict.fromkeys(ctx.sections_ran) if n not in set(EXPECTED_SECTION_NAMES)]
    if missing_sections or extra_sections:
        ctx.rep.fail(
            "门禁段实跑 %d ≠ 声明 %d：缺 %s 多 %s（VERIFY_SECTIONS 自洽锁·--scope %s）"
            % (
                len(ran_set),
                len(expected_sections),
                "、".join(missing_sections) or "无",
                "、".join(extra_sections) or "无",
                ctx.scope,
            )
        )
    else:
        ctx.rep.ok(
            "门禁段自洽锁：实跑 %d 段 == 声明 %d 段（--scope %s）" % (len(ran_set), len(expected_sections), ctx.scope)
        )


def _print_summary(rep, profile=False, parallel=None):
    """汇总与退出码：核心 FAIL>0 → 1；仅辅助 WARN → 0。"""
    if profile and getattr(rep, "timings", None):
        tot = sum(rep.timings.values())
        rows = sorted(rep.timings.items(), key=lambda kv: -kv[1])
        print("\n==== 段耗时排行（--profile·合计 %.1fs）====" % tot)
        for name, sec in rows[:12]:
            pct = (sec / tot * 100) if tot else 0
            print("  %-16s %7.2fs  %5.1f%%  %s" % (name, sec, pct, "#" * max(1, int(pct / 2))))
        if len(rows) > 12:
            rest = sum(v for _, v in rows[12:])
            print(
                "  %-16s %7.2fs  %5.1f%%  （其余 %d 段）"
                % ("…其余", rest, rest / tot * 100 if tot else 0, len(rows) - 12)
            )
        if parallel:
            # W1530：段合计＝串行排队总时长，并行主体墙钟才是实际等待时间——比值即杠杆 ① 收益
            print(
                "  并行主体墙钟 %.1fs（jobs=%d/browser_jobs=%d·段合计 %.1fs）"
                % (parallel["body_wall"], parallel["jobs"], parallel["browser_jobs"], tot)
            )
    print("\n==== 交付校验汇总 ====")
    if rep.fails == 0:
        print("核心全部通过 ✅" + ("（%d 项辅助 WARN，不阻断）" % rep.warns if rep.warns else ""))
        return 0
    print("%d 项核心 FAIL ❌（%d 项辅助 WARN）" % (rep.fails, rep.warns))
    return 1


_INLINE_GATES = (
    _gate_expected_version,
    _gate_dukou_footer,
    _gate_six_docs,
    _gate_scope_drift,
    _gate_a4_count,
    _gate_a1_a6_count,
    _gate_academic_citations,
    _gate_a1_navigation,
    _gate_docs_links,
    _gate_sitemap,
    _gate_embedded_fallback,
)  # W1530：串行序章名单 == EXPECTED_SECTION_NAMES 前 11 项（跨段共享量只在此链上流动）


def _body_tasks(ctx):
    """并行主体任务表（W1530）：委托段全量，顺序 == EXPECTED_SECTION_NAMES 声明序。

    a11y对比 是 bespoke 委托段（夹在两批简单段中间·第 20 段），与表段同走线程调度。
    `writes` 随注册行带入——前提哨据此区分「已声明的增量缓存」与「意外写盘」。
    """
    tasks = [
        _Task(g.section, lambda g=g: _run_simple_gate(ctx, g), _is_browser_gate(g.script), g.writes)
        for g in _SIMPLE_GATES_PRE_A11Y
    ]
    tasks.append(_Task("a11y对比", lambda: _gate_a11y(ctx), _is_browser_gate("a11y_audit.py")))
    tasks += [
        _Task(g.section, lambda g=g: _run_simple_gate(ctx, g), _is_browser_gate(g.script), g.writes)
        for g in _SIMPLE_GATES_POST_A11Y
    ]
    tasks += [
        _Task(g.section, lambda g=g: _run_strict_gate(ctx, g), _is_browser_gate(g.script), g.writes)
        for g in _STRICT_GATES
    ]
    return tasks


def main():
    """交付门禁编排（W728 表驱动 → W1530 段间并行）。

    三段式：串行序章（11 内联段·唯一有跨段数据流的一层）→ 并行主体（全部委托段）
    → 段缓冲按声明序回放 + 收尾。**执行序与输出序解耦**：报告行序列与串行版逐行一致，
    `--jobs 1` 为等价性对拍的基准轨（W1530 验收判据）。
    新增/调整门禁段只改对应参数表项或段函数，main() 编排面保持稳定。
    """
    _assert_registry_consistent()  # W781 R-1：注册表一致性启动期防线
    profile = "--profile" in sys.argv
    if _parse_scope(sys.argv) == 'full' and '--no-replay' not in sys.argv and not profile:
        _replay = _replay_full_run()
        if _replay is not None:
            print('[replay] 内容状态 hash 命中（同状态上次全量绿）——回放汇总·跳过重跑（--no-replay 强制全跑）')
            print(_replay)
            return 0
    rep = _Reporter()
    ctx = _GateContext(rep)
    sig_before, _sig_err = _repo_state_sig()
    # —— 串行序章：内联逻辑段（11）——
    for fn in _INLINE_GATES:
        fn(ctx)
    # —— 并行主体：subprocess 委托段（浏览器段单独限流）——
    _t_body = time.perf_counter()
    body = _body_tasks(ctx)
    declared = {w for t in body for w in t.writes}
    _run_body(ctx, body)
    body_wall = time.perf_counter() - _t_body
    # —— 收尾（顺序即旧版：段输出 → 前提哨 → health → 段自洽锁 → 汇总）——
    rep.flush(EXPECTED_SECTION_NAMES)
    _check_parallel_premise(ctx, sig_before, profile, declared)
    _probe_health(rep)
    _check_section_lock(ctx)
    _rc = _print_summary(
        rep,
        profile=profile,
        parallel={"body_wall": body_wall, "jobs": ctx.jobs, "browser_jobs": ctx.browser_jobs},
    )
    if _parse_scope(sys.argv) == 'full' and _rc == 0 and '--no-replay' not in sys.argv:
        _record_replay(rep.fails, rep.warns, '核心全部通过 ✅' + ('（%d 项辅助 WARN，不阻断）' % rep.warns if rep.warns else ''))
    return _rc


if __name__ == "__main__":
    sys.exit(main())
