# xiyouji 全量清点数据

- 仓库：https://github.com/1273984347/xiyouji
- 清点日期：2026-12-25
- 方法：浅克隆（`--depth 1`，单分支）到本地后**静态清点**——只读文件大小与文本行数，未运行仓库的任何代码、脚本、构建或测试，未修改 GitHub。
- 口径：工作树不含 `.git`；大小为文件字节数（MB = 10⁶ 字节）；行数只统计可识别的文本文件（二进制/图片/字体不计行）；407 个 Git LFS 指针文件按指针大小计入，其真实对象体积未下载、未计入。

## 1. 总量（确切值）

| 指标 | 数值 |
|---|---:|
| 工作树文件总数 | **8,026** |
| 工作树总大小 | **389.06 MB**（389,058,277 字节） |
| 文本文件数 / 文本总行数 | 6,950 个 / **2,220,536 行** |
| 二进制或未解析文件 | 1,076 个 |
| `.git` 大小（浅克隆，仅 HEAD 一层历史） | **183.26 MB** |
| Git LFS 指针文件 | 407 个（多在 `assets/promo/`，真实图片体积未计入） |
| 空文件 | 58 个 |
| 入库的 `node_modules` / `__pycache__` | 0 / 0 |

一句话：**真正的内容资产只占约 5.9% 体积，其余 94% 是生成产物、治理机器、归档账本、字体与图片。**

## 2. 按顶层目录

| 目录 | 文件数 | 占文件数 | 大小 | 占体积 | 文本行数 | 性质 |
|---|---:|---:|---:|---:|---:|---|
| `site/` | 1,754 | 21.9% | 134.13 MB | 34.5% | 605,679 | 生成的静态站产物 |
| `scripts/` | 1,922 | 23.9% | 71.21 MB | 18.3% | 878,477 | 脚本 + 输出快照 |
| `archive/` | 1,738 | 21.7% | 60.21 MB | 15.5% | 290,956 | 历史归档账本 |
| `docs/` | 1,258 | 15.7% | 55.29 MB | 14.2% | 257,726 | 内容 + 方案报告 |
| `assets/` | 523 | 6.5% | 49.52 MB | 12.7% | 39,930 | 字体/设计/游戏/宣传 |
| `tests/` | 247 | 3.1% | 9.79 MB | 2.5% | 33,646 | 测试（多为截图基线） |
| `source/` | 215 | 2.7% | 3.21 MB | 0.8% | 22,291 | 原文 |
| `dataset/` | 47 | 0.6% | 2.78 MB | 0.7% | 27,656 | 结构化数据 |
| `xiyouji-agent-web/` | 144 | 1.8% | 1.39 MB | 0.4% | 35,177 | AI 对话应用 |
| `packaging/` | 104 | 1.3% | 0.68 MB | 0.2% | 14,815 | 分析工具包 |
| 根目录 | 26 | 0.3% | 0.42 MB | 0.1% | 4,326 | 文档与配置 |
| `xiyouji-desktop/` | 18 | 0.2% | 0.22 MB | 0.1% | 5,737 | Electron 桌面版 |
| `.github/` | 21 | 0.3% | 0.15 MB | <0.1% | 2,734 | CI 与模板 |
| `mcp-server/` | 3 | <0.1% | 0.04 MB | <0.1% | 957 | MCP 服务 |
| `.agent/`、`.githooks/`、`tmpe/` | 6 | <0.1% | 0.03 MB | <0.1% | 429 | 治理状态 |

## 3. 按扩展名（分组）

| 类型 | 文件数 | 大小 | 占体积 | 行数 |
|---|---:|---:|---:|---:|
| 图片（png/webp/jpg/svg 等） | 1,150 | 122.86 MB | 31.6% | — |
| HTML/CSS | 959 | 79.38 MB | 20.4% | 596,459 |
| JSON/JSONL | 1,654 | 70.99 MB | 18.2% | 984,345 |
| Markdown | 1,552 | 39.89 MB | 10.3% | 332,961 |
| 字体（ttf/woff2） | 11 | 33.33 MB | 8.6% | — |
| Python | 1,317 | 10.63 MB | 2.7% | 226,922 |
| JS/TS | 310 | 4.91 MB | 1.3% | 51,125 |
| txt | 947 | 1.12 MB | 0.3% | 22,019 |
| YAML/TOML/INI | 24 | 0.13 MB | <0.1% | 2,763 |
| 其他 | 102 | 约 25.8 MB* | 6.6% | — |

\* 其他中含 5 个无扩展名大文件（`scripts/output/_w1076_j2_after` 等快照，合计 25.51 MB，归入 scripts/output）。

细项：`.html` 937 个 / 78.94 MB；`.png` 350 个 / 70.81 MB；`.json` 1,641 个 / 69.97 MB；`.webp` 626 个 / 51.68 MB；`.md` 1,552 个 / 39.89 MB；`.ttf` 仅 3 个就 25.67 MB；`.py` 1,317 个 / 10.63 MB。

## 4. 分类汇总（本报告口径，互不重叠的部分）

| 类别 | 构成 | 文件数 | 大小 | 占体积 |
|---|---|---:|---:|---:|
| **核心内容资产** | `docs/00–09` + `dataset/` + `source/` | 937 | 22.81 MB | **5.9%** |
| 生成产物（站点） | `site/` 全部 | 1,754 | 134.13 MB | 34.5% |
| 脚本与输出 | `scripts/` 全部（其中 `scripts/output/` 1,468 个 / 66.04 MB） | 1,922 | 71.21 MB | 18.3% |
| 归档账本 | `archive/` 全部 | 1,738 | 60.21 MB | 15.5% |
| 过程文档 | `docs/` 中 00–09 之外（以 `11-方案报告` 为主） | 583 | 38.47 MB | 9.9% |
| 素材 | `assets/`（字体 31.62 MB、设计 15.20 MB、游戏 2.51 MB、宣传指针 0.19 MB） | 523 | 49.52 MB | 12.7% |
| 测试 | `tests/`（截图基线 png 占 8.31 MB） | 247 | 9.79 MB | 2.5% |
| 产品代码（手写为主） | agent-web + desktop + mcp-server + packaging | 269 | 2.33 MB | 0.6% |
| CI/配置/根文档/治理状态 | `.github/` + 根目录 + `.agent/` 等 | 53 | 0.60 MB | 0.2% |

两个重叠视角（帮助理解，不与上表相加）：

- `site/` + `scripts/output/` = 3,222 个文件 / 200.18 MB，占全仓 **51.5%**——一半体积是可再生成的产物与快照。
- `archive/` + `scripts/` + 过程文档 = 4,243 个文件 / 169.89 MB，占 **43.7%**——治理与账本的总体量。

## 5. 各目录内部构成（关键项）

- **`site/`**：`reader/` 639 个 / 60.06 MB，`static/` 547 个 / 56.09 MB，`en/` 290 个 / 9.41 MB，`data/` 251 个 / 7.80 MB，根层 20 个 / 0.74 MB。其中 HTML 878 个 / 75.19 MB、webp 466 个 / 51.66 MB——本质是整站构建产物入库。
- **`scripts/`**：`output/` 1,468 个 / 66.04 MB（占 scripts 的 93%）；根层脚本 266 个 / 3.93 MB；其余为 rag、guardrails、utils 及各主题分析子目录。**scripts 下 Python 文件确切值 306 个**（含子目录；全仓 Python 共 1,317 个，其中 archive 里有 711 个历史脚本）。
- **`archive/`**：`scripts/` 1,619 个 / 48.92 MB（历史脚本与批次快照，含多个 8–9.5 MB 的 baseline JSON），`docs/` 111 个 / 11.17 MB。
- **`assets/`**：`fonts/` 8 个 / 31.62 MB（单个 `NotoSerifSC-var.ttf` 25.13 MB，为全仓最大文件），`design/` 66 个 / 15.20 MB，`game/` 33 个 / 2.51 MB，`promo/` 416 个文件但只有 0.19 MB——**407 个是 Git LFS 指针**，真实宣传图体积不在工作树内。
- **`tests/`**：`unit/` 214 个 / 1.25 MB，`e2e/` 19 个 / 8.42 MB（截图基线），根层 13 个。按文件名模式全仓测试文件共 263 个 / 39,852 行。
- **`xiyouji-agent-web/`**：`server/` 61 个、`src/` 43 个、`deploy/` 15 个、根层 17 个，另有 evals/e2e/fuzz——手写代码量不大（全目录 1.39 MB）。
- **`packaging/`**：只有一个子项目 `xiyouji-analysis`（104 个文件 / 0.68 MB），是把分析脚本打包成 Python 工具包（34 类文本分析），**与桌面打包无关**——修正上一轮“大概率随 desktop 退役”的推断，它更像可保留的独立工具包。
- **`xiyouji-desktop/`**：18 个文件 / 0.22 MB，Electron 壳本身很薄，成本在打包/签名/更新链而非代码量。

## 6. 内容资产完整性

- **逐回解读** `docs/01-全书逐回解读/`：102 个文件 / 5.27 MB / 38,556 行；按文件名提取回目编号，**1–100 回全部齐全，无缺号**（102 = 100 回 + 索引类文件）。
- **人物分析** `docs/02-人物深度分析/`：217 个 / 4.06 MB。**主题专题** `docs/03-主题与情节专题/`：212 个 / 5.50 MB。
- `docs/` 其余：`11-方案报告` **506 个 / 37.33 MB**（占 docs 体积 68%，是过程文档而非内容），`04-文化与历史背景` 46 个，`06-个人随笔` 46 个，`05-诗词歌赋` 21 个，`00-导读` 14 个，`10-方法论沉淀` 30 个，`agent`/`superpowers`/`12-提示词库` 等 44 个。
- **frontmatter**：`docs/01–03` 的 528 个 Markdown **全部没有 YAML frontmatter**——内容规范化（阶段 1）需要批量补齐，这项工作量此前被低估。
- **`dataset/`**：47 个文件 = **45 个 JSON + 2 个 Markdown**（README、CODING）；45 个 JSON **全部可解析**。除 `text-search.json`（2.14 MB，搜索索引，生成产物）外，其余 44 个合计约 0.63 MB，均为小型结构化数据（人物/地点实体、关系网络、八十一难、时间线、术语表等）。
- **`source/` 原文**：215 个 / 3.21 MB，其中 `原文/分回` 103 个 / 2.18 MB（分回原文），`原文/shendu` 105 个 / 0.98 MB，`引用与网络解读` 5 个。

## 7. 最大 20 个文件

| 大小 | 文件 |
|---:|---|
| 25.13 MB | `assets/fonts/source/NotoSerifSC-var.ttf` |
| 9.46 MB | `archive/scripts/batches/w8xx/_w876_baseline_after.json` |
| 9.46 MB | `archive/scripts/batches/w8xx/_w876_baseline_before.json` |
| 8.19 MB | `scripts/output/_w1076_j2_after` |
| 8.02 MB | `archive/scripts/batches/w8xx/_w851_visual_snapshot_after.json` |
| 8.02 MB | `archive/scripts/batches/w8xx/_w851_visual_snapshot_before.json` |
| 7.95 MB | `scripts/output/_w1076_j2_before` |
| 6.92 MB | `scripts/output/_w1080_j2_before` |
| 3.64 MB | `assets/fonts/source/NotoSerifSC-VF.woff2` |
| 3.33 MB | `archive/scripts/batches/w9xx/_w999_sheet.png` |
| 2.54 MB | `scripts/output/_w0984_sheet.png` |
| 2.48 MB | `scripts/output/_w0983_sheet.png` |
| 2.37 MB | `assets/design/screenshots/full-page-light.png` |
| 2.23 MB | `scripts/output/_w0988_card_sheet.png` |
| 2.14 MB | `dataset/text-search.json` |
| 2.04 MB | `scripts/output/_w1080_j2_after` |
| 1.61 MB | `scripts/output/_w0988_sheet-banner.png` |
| 1.60 MB | `tests/e2e/baseline/narratology-16d-network.png` |
| 1.55 MB | `scripts/output/_w1078_color_inventory.json` |
| 1.33 MB | `assets/design/screenshots/dir-h.png` |

最大 20 个文件里，**没有一个是内容资产**：1 个字体源文件、其余全是快照/基线/截图/索引。

## 8. 依赖与形态复核

- **CI workflow 确切值：12 个**（`.github/workflows/` 下 12 个 yml + 1 个 README），与上一轮一致。
- **package.json 共 5 个**：`xiyouji-agent-web`、`xiyouji-desktop`、`scripts`（playwright/pixelmatch/pngjs + eslint）、`scripts/lighthouse`（@lhci/cli）、`archive/hyperframes`（playwright ^1.40，历史归档）。锁文件 4 个（agent-web 313 KB、scripts/lighthouse 148 KB、desktop 124 KB、scripts 37 KB）。
- **agent-web**：React 19.3、Vite 8.3、TypeScript 7.0、Express 5.2、Tailwind 4.3、Node ≥22.12，overrides 10 条——与上一轮一致，依赖确实新。
- **desktop**：Electron 44.9.1、electron-builder 26.18.0、electron-updater 6.8.9，overrides 4 条——一致。
- **Python 配置**：根 `pyproject.toml` 只有 ruff 配置；`mcp-server/pyproject.toml` 依赖 `fastmcp[server]>=4,<5`、Python ≥3.10；`packaging/xiyouji-analysis/pyproject.toml` 为标准 setuptools 包；`scripts/requirements.txt` 精确钉版（jieba、pillow 13.0.0、markdown、ruff、pytest 9.1.1、PyYAML 等）。

## 9. 与上一轮下限值的差异对照

| 指标 | 上一轮（下限） | 全量确切值 | 修正说明 |
|---|---:|---:|---|
| 总文件数 | ≥1,254 | **8,026** | 下限只覆盖约 16%，低估 6.4 倍 |
| 工作树体积 | ≥39.4 MB | **389.06 MB** | 低估约 10 倍 |
| `site/` | ≥20 个 / 0.74 MB | 1,754 个 / 134.13 MB | 上轮只数了根层；实际是整站产物入库，全仓最大目录 |
| `scripts/` | ≥266 个 / 3.93 MB | 1,922 个 / 71.21 MB | 上轮只数了根层；`output/` 快照占 66 MB |
| `archive/` | ≥84 个 / 10.01 MB | 1,738 个 / 60.21 MB | 上轮严重低估；历史脚本+快照为主 |
| `docs/` | ≥706 个 / 17.22 MB | 1,258 个 / 55.29 MB | 且 68% 体积是 `11-方案报告`，非内容 |
| `assets/` | ≥42 个 / 3.45 MB | 523 个 / 49.52 MB | 字体源文件 + 设计截图 + 407 个 LFS 指针 |
| `tests/` | ≥13 个 / 0.12 MB | 247 个 / 9.79 MB | 截图基线占 8.31 MB |
| `xiyouji-agent-web/` | ≥17 个 / 0.37 MB | 144 个 / 1.39 MB | 仍是小目录，结论不变 |
| `dataset/` | 47 个 / 2.72 MB | 47 个 / 2.78 MB | 基本一致（45 JSON + 2 MD） |
| Markdown | ≥767 个 / 27.32 MB | 1,552 个 / 39.89 MB | 占体积 10%，非上轮所说“约七成” |
| Python | ≥299 个 / 3.84 MB | 1,317 个 / 10.63 MB | 711 个在 archive 里 |
| scripts 下 Python | ≥234 个 | **306 个** | 确切值 |
| CI workflow | 12 个 | 12 个 | 一致 |
| `.git` | 约 151 MB（未核实） | 183.26 MB（浅克隆） | 全历史克隆只会更大 |

**被修正的结论**：
1. “Markdown 占已确认体积约七成”不成立——全量下 Markdown 只占 10.3%，体积主体是图片（31.6%）、生成 HTML（20.4%）、JSON 快照/索引（18.2%）和字体（8.6%）。
2. “产品代码占比很小”需要拆分：手写产品代码确实小（0.6%），但 `site/` 生成产物是全仓最大目录（34.5%），上一轮把 site 当成 20 个文件的入口页是误判。
3. `packaging/` 不是桌面打包辅助，而是独立的分析工具包，存废应单独评估。
4. 内容规范化工作量上调：528 篇核心内容无 frontmatter。

**被确认的结论**：依赖版本新、12 个 workflow、治理机器过重、内容资产（100 回齐全、dataset 全部可解析、原文分回完整）完好可迁移——且全量数据让“治理/产物 >> 内容”的判断比上一轮更强：核心内容只占 5.9% 体积。

## 10. 仍未验证项

- 测试实际通过率（2527 个用例为提交信息自述，未运行）。
- 依赖漏洞当前真实状态（未跑 `npm audit` / `pip-audit`；issue #188 的误报判断基于版本文件核对）。
- Git LFS 真实对象总大小（407 个指针未下载）。
- 全历史 `.git` 体积（本次为浅克隆 183.26 MB）。
- 全仓密钥扫描（未做）。
- dataset 字段级质量（只验证了 JSON 可解析与顶层结构，未逐字段核查）。
