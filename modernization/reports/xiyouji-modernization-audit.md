# xiyouji 现代化审计报告

- 仓库：https://github.com/1273984347/xiyouji
- 审计日期：2026-12-25
- 审计方式：只读。未修改 GitHub、未提交、未开 issue/PR、未运行仓库代码。
- 最新已核实提交：2026-12-24，W1532 批（`29c2467f`）。
- **2026-12-25 已补全量清点**（浅克隆后静态统计，未运行仓库代码）：确切总量与分类数据见 [xiyouji-inventory.md](xiyouji-inventory.md)，本报告数字已据此更新；与首轮下限值的差异对照见清点报告第 9 节。

## 审计范围与数据口径（重要）

首轮审计因克隆触发执行风险检查、GitHub 接口限流，只能给出下限值。2026-12-25 已补做全量清点：浅克隆（`--depth 1`）后静态统计文件大小与文本行数，未运行仓库的任何代码、脚本、构建或测试。

全量确切值：**工作树 8,026 个文件 / 389.06 MB / 文本 2,220,536 行；浅克隆 `.git` 183.26 MB**。口径：工作树不含 `.git`；407 个 Git LFS 指针文件按指针大小计入（真实对象未下载）；行数只统计文本文件。首轮下限（≥1,254 文件 / ≥39.4 MB）只覆盖了约 16% 的文件，本报告已全部替换为确切值。

仍未验证：测试实际通过率、依赖漏洞当前真实状态（未跑 audit）、LFS 真实总大小、全历史 `.git` 体积、全仓密钥扫描、dataset 字段级质量。不做推测填充。

## 执行摘要

**结论：这个项目不是“没人维护了”，而是“用上一代 AI 的工作方式维护得太用力了”。**

- 维护非常活跃：2026-12-24 还在提交，已推进到 W1532 批；提交信息显示全量 gate 约 215 秒、收官链约 357 秒、pytest 2527 个用例（提交信息自述，未独立复跑）。
- 全量清点确切值：**8,026 个文件 / 389.06 MB / 文本 222 万行**，浅克隆 `.git` 就有 183 MB。**核心内容资产（docs/00–09 + dataset + source）只有 937 个文件 / 22.81 MB，占体积 5.9%**；`site/` 生成产物（134 MB）+ `scripts/output/` 快照（66 MB）占 51.5%，`archive/` + `scripts/` + 过程文档占 43.7%。
- 依赖并不旧：agent-web 用 React 19.3、Vite 8.3、TypeScript 7、Express 5.2、Tailwind 4.3、Node ≥22.12；desktop 用 Electron 44.9、electron-builder 26.18。这些都是很新的版本。
- 真正过时的是**形态与治理**：同一份内容同时维护静态站、Electron 桌面版、带 PostgreSQL 双写/审计/合规的 agent-web、MCP server、打包目录五种形态；再叠加 scripts 下 306 个 Python 脚本（全仓 Python 1,317 个，711 个在 archive 里）、12 个 CI workflow、W 批次编号体系和 60 MB 的归档账本。上一代模型不可靠，需要靠流程和文档把自己管住；2026 年的 Agent 能自己审查、验证、修复，这套脚手架的边际收益已经低于它的维护成本。
- **最值钱的资产完好且可迁移**：100 回逐回解读（102 个文件、约 5.27 MB）、人物分析 217 个文件、主题专题 212 个文件、45 个结构化数据集 JSON（全部可解析）。这些应该原样保留，成为新架构的唯一内容源。
- 现代化方向一句话：**一份结构化内容 + 一个现代 Web/PWA 阅读应用 + 带原文引用的 AI 导读 + 一层薄 MCP**；其余形态和治理层大幅瘦身或退役。

## 1. 量化证据

### 1.1 全量规模（2026-12-25 清点确切值）

工作树共 **8,026 个文件 / 389.06 MB / 文本 2,220,536 行**（文本文件 6,950 个，二进制 1,076 个）；浅克隆 `.git` 183.26 MB；另有 407 个 Git LFS 指针文件（真实体积未计入）。

| 顶层目录 | 文件数 | 体积 | 占体积 | 性质判断 |
|---|---:|---:|---:|---|
| `site/` | 1,754 | 134.13 MB | 34.5% | 整站生成产物入库（HTML 878 个、webp 466 个） |
| `scripts/` | 1,922 | 71.21 MB | 18.3% | 脚本 + `output/` 快照（1,468 个 / 66.04 MB） |
| `archive/` | 1,738 | 60.21 MB | 15.5% | 历史脚本（1,619 个）+ 账本归档 |
| `docs/` | 1,258 | 55.29 MB | 14.2% | 内容 + `11-方案报告`（506 个 / 37.33 MB） |
| `assets/` | 523 | 49.52 MB | 12.7% | 字体 31.62 MB、设计 15.20 MB、游戏、LFS 指针 |
| `tests/` | 247 | 9.79 MB | 2.5% | 截图基线 png 占 8.31 MB |
| `source/` | 215 | 3.21 MB | 0.8% | 原文（分回 103 个 + shendu 105 个） |
| `dataset/` | 47 | 2.78 MB | 0.7% | 45 个 JSON（全部可解析）+ 2 个 Markdown |
| `xiyouji-agent-web/` | 144 | 1.39 MB | 0.4% | AI 对话应用 |
| `packaging/` | 104 | 0.68 MB | 0.2% | 分析工具包 xiyouji-analysis |
| 根目录 | 26 | 0.42 MB | 0.1% | 文档与配置 |
| `xiyouji-desktop/` | 18 | 0.22 MB | 0.1% | Electron 桌面版 |
| `.github/` | 21 | 0.15 MB | <0.1% | 12 个 workflow + 模板 |
| `mcp-server/` | 3 | 0.04 MB | <0.1% | MCP 服务 |

按类型：图片 1,150 个 / 122.86 MB（31.6%），HTML/CSS 959 个 / 79.38 MB，JSON 1,654 个 / 70.99 MB，Markdown 1,552 个 / 39.89 MB（10.3%），字体 11 个 / 33.33 MB，Python 1,317 个 / 10.63 MB，JS/TS 310 个 / 4.91 MB。最大 20 个文件里没有一个是内容资产——1 个字体源文件（25.13 MB），其余全是快照、基线截图与搜索索引。

**读法**：这是一个“内容被产物与治理包围”的仓库。核心内容只占 5.9% 体积；现代化要保护的是这 22.81 MB，要动刀的是其余 366 MB。详细分类与差异对照见清点报告。

### 1.2 文档膨胀的具体证据

| 文件 | 大小 |
|---|---:|
| `CHANGELOG.md` | 约 169 KB |
| `DESIGN.md` | 约 57 KB |
| `HANDOVER.md` | 约 40 KB |
| `STRUCTURE.md` | 约 36 KB |
| `README.md` + `README.en.md` | 约 23 KB + 24 KB |
| `AGENTS.md` | 约 12 KB |
| `.github/workflows/README.md` | 约 23 KB |
| `xiyouji-agent-web/DEVELOPMENT.md` | 约 32 KB |

`docs/11-方案报告/` 506 个文件 / 37.33 MB，占 docs 体积 68%——过程文档比全部核心内容还大。`archive/docs/` 下 111 个文件合计 11.17 MB，最大几个全是账本归档：`CHANGELOG-ARCHIVE-tier2.md` 约 1.04 MB、`CHANGELOG-ARCHIVE.md` 约 0.96 MB、`W批次编号对账表-ARCHIVE.md` 约 0.95 MB、多份 `file-index-ARCHIVE*.md` 合计数 MB。

这些文件对“接手方续做”曾经有价值，但它们记录的是**过程**，不是**产品**。Git 历史本身已经保存了过程；把过程再以 MB 级 Markdown 形式放进工作树，会污染搜索、拖慢克隆、让新 Agent 每次都要先读账本才能干活。

### 1.3 治理机器的规模

- `scripts/` 下 Python 脚本确切值 306 个（全仓 Python 1,317 个，其中 archive 里躺着 711 个历史脚本）；单个 `scripts/verify_delivery.py` 约 130 KB——一个验证脚本比很多完整应用还大。`scripts/output/` 有 1,468 个快照/基线文件 / 66.04 MB，占 scripts 体积 93%。
- `.github/workflows/` 有 12 个 workflow：`ci.yml`（约 37 KB）、`screenshot-review.yml`（约 24 KB）、`release.yml`（约 15 KB）、`perf.yml`（约 11 KB）、`security.yml`、`workflow-lint.yml`、`dependency-audit.yml`、`dependency-review.yml`、`ci-sim.yml`、`fuzz.yml`、`scorecard.yml`、`pages.yml`，外加 23 KB 的 workflow 说明文档。
- 根目录还有 `.pre-commit-config.yaml`、`.githooks/`、`Makefile`、`pytest.ini`、`eslint.config.mjs`、`mypy.ini`、`pitfalls.md`、`TODOS.md` 等多层入口。
- 提交信息自述：全量 gate 约 215 秒，收官链约 357 秒（优化前 543 秒），verify 有 73 个“槽位”。对一个个人数字人文项目，这是企业级发布流水线的成本。

判断：这套机器解决的是“上一代模型改一处漏三处”的问题。2026 年的 Agent 有更强的上下文、工具调用和自检能力，保留**少量高价值检查**（链接检查、数据校验、构建冒烟）即可，73 槽 gate 和批次账本可以退役。

### 1.4 生成产物入库

已确认的生成/派生产物直接进了仓库：

- `site/` 整个目录就是生成产物：1,754 个文件 / 134.13 MB（reader 639 个、static 547 个、en 290 个、data 251 个），占全仓 34.5%。
- `scripts/output/` 1,468 个快照文件 / 66.04 MB，含多个 7–8 MB 的 before/after 快照。
- `dataset/text-search.json` 约 2.14 MB，是搜索索引，属于可再生成产物（全仓最大单文件实为字体源文件 `assets/fonts/source/NotoSerifSC-var.ttf`，25.13 MB）。
- `site/sitemap.xml` 约 159 KB、`site/rss.xml`、多个由模板生成的 `site/*.html`（`_template.html` 约 72 KB，`dashboard.html` 约 103 KB，`index.html` 约 70 KB）。
- `assets/fonts/` 8 个文件 / 31.62 MB（字体源文件入库）；`assets/design/` 66 个 / 15.20 MB（设计稿与截图）。
- `assets/promo/` 416 个文件只有 0.19 MB——已确认其中 **407 个是 Git LFS 指针**，真实宣传图体积未计入工作树，克隆与带宽成本要另算。

生成产物入库的代价：每次内容变更都要连带提交索引、sitemap、RSS，提交信息里已经出现“前笔 pathspec 漏 site 面”“gen_rss 补跑归绿”这类连带修复。现代化后应在构建时生成，不进仓库。

### 1.5 依赖清单（已核实）

**xiyouji-agent-web/package.json**（Node ≥22.12）
- 运行时：react / react-dom 19.3、react-router-dom 7.18、express 5.2、better-sqlite3 13.0、pg 8.23、zod 4.6、dompurify 3.5、tdesign-react 1.18、@tdesign-react/chat 1.1、lucide-react 1.48、dotenv 18、uuid 14。
- 开发：vite 8.3、typescript 7.0、vitest 5.0、tailwindcss 4.3、jsdom 29.1、@testing-library/*、fast-check、@jazzer.js/core（fuzz）。
- 有 10 条 `overrides` 钉住传递依赖（mermaid、katex、markdown-it、tar 等），说明依赖治理做得细，但也说明依赖面很宽。

**xiyouji-desktop/package.json**（Node ≥22，version 2.3.0）
- electron 44.9.1、electron-builder 26.18.0、electron-updater 6.8.9，另有 4 条 overrides。

**Python 侧**
- 根 `pyproject.toml` 只有 ruff 配置（target py311），没有统一的项目元数据/依赖声明；pytest 配置在 `pytest.ini`。
- `mcp-server/pyproject.toml` 独立存在；`mcp-server/xiyouji_mcp.py` 单文件约 30 KB，对应测试 `tests/test_xiyouji_mcp.py` + `test_xiyouji_mcp_extra.py` 合计约 56 KB——测试比实现还大近一倍，是治理过重的又一例。

## 2. 各形态存废评估

| 形态 | 现状证据 | 建议 |
|---|---|---|
| `site/` 静态站 | 已有 `manifest.webmanifest` + `sw.js`（约 3.9 KB），本质已是 PWA 雏形；页面为模板生成的静态 HTML | **保留并升级为唯一产品面**：现代框架重写阅读体验，构建时生成静态页 + PWA 离线 |
| `xiyouji-desktop/` Electron | 壳内嵌静态站 + 自动更新；为此维护 electron-builder 三平台打包、签名、更新通道 | **退役**：PWA 可安装、可离线，覆盖桌面场景；Electron 的打包/签名/漏洞面不值得为个人项目保留 |
| `xiyouji-agent-web/` | 功能野心最大：检索、引用守卫、安全、权限、备份、指标、合规、审计归档、PostgreSQL 双写、加密——测试文件清单本身就说明它按“企业 AI 平台”在建 | **瘦身保留核心**：只留“带原文引用的 AI 导读”一条链路；PG 双写、合规审计、指标平台等对个人项目是过度工程，砍掉或降级为本地 SQLite |
| `mcp-server/` | 单文件 Python，约 30 KB，职责清晰 | **保留，做薄**：只暴露内容查询工具（查回目、查人物、语义搜索），数据来自同一内容源 |
| `packaging/` | 全量清点确认：只有一个子项目 `xiyouji-analysis`（104 个文件 / 0.68 MB），是把 34 类文本分析脚本打包成的独立 Python 工具包，与桌面打包无关 | **单独评估**：可保留为独立工具包，或随内容层一起规范化；不随 desktop 退役 |
| `dataset/` + `source/` | dataset 47 个文件（45 JSON 全部可解析 + 2 MD）；source 215 个 / 3.21 MB（分回原文 103 个、shendu 105 个） | **核心资产，保留并规范化** |
| `assets/game/` | 14 个单文件小游戏 HTML + QA 报告/拼图 | 内容资产，可作为“互动”栏目挂进新站；QA 拼图移出仓库 |
| `archive/`、`tmpe/`、`.agent/` | archive 1,738 个文件 / 60.21 MB（历史脚本 1,619 个 + 账本）；tmpe/.agent 各 2 个文件 | 移出主仓库或删除；历史交给 Git |

重复维护的直接证据：同一内容至少有四条发布链（site 静态生成、desktop 内嵌 site、agent-web 自带检索语料、mcp 自带数据访问），提交信息中“site 面漏提交”“rss 随 CHANGELOG 同批重生成”“搜索索引面补提交”都是多形态联动的摩擦成本。

## 3. 内容资产价值与可迁移性

这是项目真正的护城河，质量信号很好：

- `docs/01-全书逐回解读/`：102 个文件、5.27 MB——按文件名核对，**1–100 回全部齐全、无缺号**（102 = 100 回 + 索引类文件）。
- `docs/02-人物深度分析/`：217 个文件、约 4.06 MB。
- `docs/03-主题与情节专题/`：212 个文件、约 5.50 MB。
- `docs/04-文化与历史背景/` 46 个、`docs/05-诗词歌赋/` 21 个、`docs/06-个人随笔/` 46 个，另有导读、方法论等。
- `dataset/` 47 个文件（45 个 JSON 全部可解析 + README/CODING）：`chapters-metadata.json`（约 48 KB）、`81-hardships.json`（八十一难）、`entities/characters.json`、`entities/locations.json`、多张关系网络（人物、权力、妖怪生态、叙事学等）、`timeline.json`、`glossary.json`、`journey-map-interactive.json` 等。命名与粒度说明数据已经结构化到可直接驱动图谱/地图/时间线 UI 的程度。
- `TODOS.md` 显示还有 12 篇随笔 + 15 篇专题待外发、学术投稿计划——内容仍在产出，不是死资产。

可迁移性判断：Markdown + JSON 是最易迁移的格式。现代化不需要“转换内容”，只需要：① 给每篇内容补齐统一 frontmatter（回目、人物、地点、主题标签）；② 把 dataset 的字段规范写成 schema 并做一次校验；③ 原文与解读建立稳定锚点（回目 + 段落 ID），供 AI 引用定位。字段级质量未逐字段核查（只验证了 JSON 可解析与顶层结构）。另注意：`docs/01–03` 的 528 个 Markdown **全部没有 YAML frontmatter**，阶段 1 的批量补齐工作量要按这个数估。

## 4. 安全与依赖风险（结合 issue #188 核对）

issue #188《[自动巡检] 依赖漏洞待处理（high/critical）》报告 9 个 high，集中在 agent-web 的 jsdom/parse5 与 desktop 的 electron-builder 链。但与当前依赖文件核对后，**这张单子不能照抄执行**：

- **parse5**：W1527 提交（2026-12-22）自述已将 parse5 7.3.0 → 8.1.1 并称 `npm audit` 0 漏洞；当前 `package.json` 中 parse5 不是直接依赖。issue 仍列 parse5 且给出的“修复版本 31.3.0”明显是 jsdom 的版本号串位——巡检脚本的映射有 bug。
- **jsdom**：当前 devDependency 为 `^29.1.1`，已不在 issue 所列 20.0.0–27.0.0 漏洞区间内。
- **desktop 链**：当前 electron-builder 26.18.0、electron 44.9.1，且有 tar/glob/minimatch/semver 的 overrides；issue 建议“修复到 26.0.9”反而是降级，且其漏洞区间包含 `>=26.0.10`，与建议自相矛盾。

结论：issue #188 大概率是**陈旧快照 + 巡检脚本误报**的混合体。正确动作不是按单升级/降级，而是：① 修复巡检脚本的版本映射；② 在能安全运行的环境里对两个 package 重新跑一次 `npm audit` 拿到当前真实状态（本次未验证）；③ 若 desktop 按本报告退役，其整条 Electron 漏洞面自然消失。另注意 agent-web 的 `overrides` 有 10 条，长期钉版本会掩盖上游修复，瘦身时应逐条复核必要性。

其他风险面：agent-web 持有 `.env.example`、Dockerfile、PG 连接与加密存储——功能越企业化，密钥与数据面越大；瘦身到本地优先后风险面同步缩小。仓库内未发现明文密钥的证据（未做全仓密钥扫描，未验证）。

## 5. 现代化目标架构

克制版，只保留四层：

1. **内容层（唯一事实源）**：`content/` 下 Markdown（逐回/人物/专题）+ `data/` 下 JSON（dataset 规范化）+ 原文。统一 frontmatter 与 schema 校验，构建时生成搜索索引、sitemap、RSS——不入库。
2. **阅读层（唯一产品面）**：一个现代 Web 应用（可沿用 React 19 + Vite 8 的现有栈，避免换栈成本），静态生成 + PWA 离线。核心体验：逐回阅读（原文/解读对照）、人物与地点图谱（直接吃 dataset 的关系网络）、取经路线地图、八十一难时间线、全文 + 语义搜索。
3. **AI 导读层**：在阅读层内嵌问答，检索范围限定在原文 + 解读，回答必须带回目/段落引用（复用 agent-web 已有的 citationGuard 思路，但实现做薄）。模型走可配置的 OpenAI 兼容接口，不自建平台。
4. **MCP 层**：保留现有 Python MCP，瘦身为只读查询工具，数据与内容层同源，让外部 Agent 也能查这套知识库。

明确不做：自建账号体系、PostgreSQL 双写、合规审计平台、Electron 打包、73 槽 gate、批次账本。

### 保留 / 瘦身 / 替换 / 删除清单

- **保留**：`docs/01–06` 内容、`dataset/`（规范化后）、原文源、`assets/game/` 小游戏、`mcp-server/` 核心查询、agent-web 的引用守卫思路与检索语料构建方法。
- **瘦身**：agent-web（砍 PG/合规/指标/审计，只留导读链路）、CI（12 个 workflow → 3 个：构建+测试、链接/数据校验、依赖巡检）、scripts（306 个 Python + 66 MB output 快照 → 只留构建与校验必需的个位数脚本，快照全删）、README（一份中文 + 一份英文，各控制在合理长度）。
- **替换**：site 的模板生成方式 → 现代框架静态生成；`dataset/text-search.json` 入库索引 → 构建时生成；Electron 桌面版 → PWA 安装。
- **删除/移出**：`archive/` 账本（60.21 MB）、`site/` 生成产物（134.13 MB，改构建时生成）、`scripts/output/` 快照（66.04 MB）、字体源文件（31.62 MB，改子集化 woff2 或外部托管）、`CHANGELOG/DESIGN/HANDOVER/STRUCTURE` 的过程性内容（保留精简版设计说明）、QA 拼图、生成产物、W 批次编号体系、`.agent/` 与 `tmpe/` 的过程状态。

## 6. 分阶段路线图

工作量为 Agent 协作人天估算（人做决策与验收、Agent 做执行），仅供排期参考。

### 阶段 0：冻结与备份（0.5 天）
- 目标：给旧形态留档，避免瘦身误伤内容。
- 工作：打 tag、导出内容目录清单、确认内容资产边界。
- 风险：低。验收：tag 存在，内容清单可复算。

### 阶段 1：内容规范化（2–4 天）
- 目标：内容成为可编程的唯一事实源。
- 工作：统一 frontmatter；dataset 写 schema 并校验；原文段落锚点；抽样核查字段完整性。
- 风险：存量格式不一致，批量脚本需人工抽检。验收：100 回 + 专题全部通过 schema 校验，抽样引用锚点可定位。

### 阶段 2：新阅读站 MVP（3–5 天）
- 目标：一个能打开、能读、能搜的新站。
- 工作：见下方 MVP 范围；构建时生成索引/sitemap/RSS；PWA 离线。
- 风险：视觉设计容易膨胀——先克制。验收：见 MVP 验收标准。

### 阶段 3：AI 导读（2–3 天）
- 目标：带原文引用的问答上线。
- 工作：语料切分与检索（本地向量或关键词+语义混合）、引用定位、拒答边界（超出语料不编造）。
- 风险：引用准确率。验收：抽 20 个问题，引用回目正确率 ≥90%，无引用不作答。

### 阶段 4：瘦身与退役（1–2 天）
- 目标：仓库体积与维护面显著下降。
- 工作：退役 desktop/packaging、archive 移出、CI 精简、scripts 精简、修复依赖巡检脚本并重跑 audit 关闭/更新 #188。
- 风险：误删仍被引用的脚本——靠阶段 0 的 tag 兜底。验收：工作树从 8,026 个文件 / 389 MB 降到内容量级（目标 <1,500 个文件 / <50 MB，不含 LFS）；CI 只剩 3 个 workflow 且全绿。

### 阶段 5（可选）：图谱与互动增强（2–4 天）
- 人物关系图谱、取经路线、八十一难时间线、小游戏栏目整合。数据现成，主要是 UI 工作。

### 最小可演示原型（MVP）范围

- 首页 + 100 回目录 + 逐回阅读页（原文/解读对照、上下回导航）。
- 全文搜索（构建时索引）+ 按人物/地点筛选。
- 一个人物页样板（关系图谱吃 `entities/characters.json` 与关系网络数据）。
- PWA：可安装、离线可读已缓存回目。
- 明确不含：AI 问答（阶段 3）、账号、评论、桌面打包。
- 验收：任意一回从首页 ≤3 次点击到达；搜索“紧箍”能命中相关回目与专题；断网刷新已读回目可读；构建产物不回写仓库。

## 7. 总结

xiyouji 的问题从来不是内容不够好，而是**为内容修的庙太大**：五种形态、73 槽 gate、MB 级账本，把一个人的数字人文项目维护成了企业流水线。2026 年的 AI 不再需要这套脚手架——它需要的是干净的内容源和清晰的产品面。

推荐下一步：先做阶段 0+1（冻结备份 + 内容规范化，约 3 天量级），同时用 MVP 验证新阅读体验；确认手感对了，再执行阶段 4 的瘦身退役。全量清点已完成（8,026 个文件 / 389 MB，核心内容仅 5.9%），删除类操作以阶段 0 的 tag 为回滚点、按清点报告的分类清单执行即可。
