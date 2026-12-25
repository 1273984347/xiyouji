# xiyouji 现代化：审计、内容规范化、人物聚合层、引文对齐核验、关系图谱、取经路线与 AI 导读检索

本目录是 2026-12-25 对本仓库做的一次现代化梳理的全部成果，**只新增文件，未改动仓库现有任何文件**。它不替换现有站点与形态，而是先把「内容资产」从治理机器与生成产物中分离出来，整理成一份干净、结构化、可被新阅读站、AI 导读或 MCP 直接消费的内容包，供后续决策使用。

## 背景

仓库维护活跃（审计时 main 推进到 W1532 批），依赖版本也不旧。问题在于形态与治理：全量清点 8,026 个文件 / 389.06 MB 中，核心内容资产（逐回解读、人物、专题、原文、结构化数据）只占约 5.9% 体积，其余是整站生成产物、脚本输出快照、归档账本、字体与图片。上一代 AI 靠流程与文档自我约束的脚手架，维护成本已高于收益。

## 成果清单

| 目录 | 内容 |
|---|---|
| `reports/` | 10 份报告：现代化审计、全量清点、内容规范化、人物变体聚合分析、聚合层执行结果、段落级引用对齐、引文核验、人物关系图谱、取经路线、AI 导读检索原型 |
| `content/` | 规范化内容包：878 篇 Markdown（逐回解读 100、原文 100、人物等条目）+ 44 个数据集 JSON 与 schema + `index.json`（922 条）+ `entities.json`（129 实体 / 241 条目） |
| `tools/` | 十个脚本：规范化、聚合、校验、引用对齐、引文核验、图谱构建/绘图、路线构建/绘图、AI 导读检索（`normalize.py`、`aggregate.py`、`validate.py`、`align_citations.py`、`verify_citations.py`、`build_graph.py`、`draw_graph.py`、`build_route.py`、`draw_route.py`、`guide_retrieval.py`） |
| `stats/` | 统计/逐条结果 JSON：规范化、聚合、引用对齐、引文核验，以及 `character-graph.json`、`journey-route.json`、导读评测集/结果/示例 |

## 关键数字（提交前复检实测）

- `tools/validate.py content` 校验全绿：878 个 Markdown、ID 全唯一、errors/warnings 为空，44/44 数据集通过 schema。
- 逐回解读 1–100 回齐全，原文 1–100 回齐全并带段落锚点（`source-001#p012` 形式）。
- 人物聚合：129 个实体覆盖 241 条条目，无遗漏、无重复归属；主条目 130 个（金角银角双主条目）；`in_search_index` 为 true 229 / false 12（存档变体与合集退出检索）。
- 内部链接 resolved 3,764 / broken 147；147 条为指向被排除过程文档的已知链接，非新增断链。
- 段落级引用对齐：5,699 条 `source_refs` 中 644 条（高置信 600、中置信 44）已回写段落锚点，覆盖 275 篇文档；逐回解读 100/100 回全部高置信对齐；497 条显式原文引文误引 0 条。详见 `reports/xiyouji-citation-alignment.md`。
- 引文核验：15,891 条候选引文逐条分级（exact 10,405 / near 266 / paraphrase 309 / not_found 362 / other_source 4,549）；文档核验状态已回写（verified 131、verified_with_variants 26、needs_review 236、no_citations 385）。详见 `reports/xiyouji-citation-verification.md`。
- 人物关系图谱：129 节点 / 738 边（显式关系边 107 条带证据、共现边 631 条标注为推断信号）；观音连接度最高（60）。详见 `reports/xiyouji-character-graph.md`，数据 `stats/character-graph.json`。
- 取经路线：42 站（去程 40 + 回程 2），覆盖第 12–100 回全部 89 回无缺口；真实地名 3 站给大致经纬度，虚构/半虚构只给示意坐标。详见 `reports/xiyouji-journey-route.md`，数据 `stats/journey-route.json`。
- AI 导读检索原型：16,678 个文本块 / 910 篇文档，字符 n-gram BM25 + 实体别名/图谱邻居扩展 + 抽取式回答包（区分原文证据/解读观点/个人创作，证据不足拒答）；36 题评测 Recall@5 = 1.0（样本内，评测集与同义词表同步调过）、Hit@1 = 0.531、拒答正确率 1.0。详见 `reports/xiyouji-ai-guide-retrieval.md`。
- 图片与索引未随 PR 提交：图谱/路线 4 张 PNG 与约 38MB 的导读索引 `stats/guide-index.json.gz` 为二进制文件，不符合快照 UTF-8 限制；可分别由 `tools/draw_graph.py`、`tools/draw_route.py` 本地生成图片（输出到 `figures/`），由 `tools/guide_retrieval.py --build` 重建索引。

## 如何使用

- 读报告：从 `reports/xiyouji-modernization-audit.md` 开始，清点细节在 `reports/xiyouji-inventory.md`。
- 用内容：`content/README.md` 是内容包规范（ID、frontmatter、原文锚点、实体层）；`content/index.json` 是全量索引，`content/entities.json` 是人物实体层。
- 复跑校验：`python3 tools/validate.py content`（在本目录下运行）。
- 复跑对齐/核验（默认 dry-run）：`python3 tools/align_citations.py --out stats/citation-alignment.json`、`python3 tools/verify_citations.py --out stats/citation-verification.json`（提交的逐条数据因单文件过大拆为 `stats/citation-verification-summary.json` 与 `part{1,2,3}`）。
- 重新生成：`tools/normalize.py` 与 `tools/aggregate.py` 记录了从原仓库内容到内容包的转换逻辑；聚合脚本幂等。
- 图谱/路线/导读：`python3 tools/build_graph.py`、`python3 tools/build_route.py` 重建数据；`python3 tools/draw_graph.py`、`python3 tools/draw_route.py` 生成图片到 `figures/`；`python3 tools/guide_retrieval.py --build` 重建索引后即可查询，如 `python3 tools/guide_retrieval.py "孙悟空为什么被赶走"`。

## 与原仓库的关系

- 内容包源自仓库 `docs/`、`dataset/`、`source/` 的核心资产，转换时保留 `original_path` 字段可回溯原文出处。
- 原有 `site/`、桌面版、agent-web、MCP 等形态本 PR 一律未动；是否退役/瘦身见审计报告的保留/瘦身/替换/删除清单，需维护者决策。
- 本目录可独立存在，也可作为新仓库/新站点的唯一内容源；删除本目录不影响现有任何功能。

## 未做事项

- 未做新版阅读站（原型已按维护者决定删除，不在本 PR 内）。
- 未删除或移动仓库现有文件，未处理依赖漏洞 issue。段落级引用对齐与引文核验已追加（见上）；无引文证据的回级引用保持回级，未强行对齐。
- 236 篇文档核验状态为 needs_review、人物合集个别未拆分等遗留问题见各报告。

## 后续建议

1. 维护者 review 本目录与审计结论，决定目标形态（一份结构化内容 + 一个 Web/PWA + 带原文引用的 AI 导读 + 薄 MCP）。
2. 若采纳，再分阶段处理生成产物入库、治理瘦身与形态退役；每阶段独立 PR。
3. 内容层下一步：处理 needs_review 清单、跨回直引补登记、dataset 字段异构治理。
