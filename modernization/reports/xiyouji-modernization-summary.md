# xiyouji 现代化总报告

- 日期：2026-12-25
- 仓库：`1273984347/xiyouji`，main 基线 `29c2467`
- 范围：2026-12-25 当日全部现代化工作汇总。数字均核对自各阶段报告与本地数据；PR 状态为 2026-12-25 约 10:06 CST 只读实查。

---

## 1. 一页摘要

### 问题诊断

项目不是没人维护，而是**被早期 AI 工作流过度维护**：全量清点工作树 **8,026 个文件 / 389.06 MB / 文本 222 万行**，浅克隆 `.git` 已 183 MB；真正的内容资产（逐回解读、人物、专题、数据集、原文）只有 **937 个文件 / 22.81 MB，占体积 5.9%**。其余是 `site/` 生成产物（134 MB）、`scripts/output/` 快照（66 MB）、`archive/` 与过程文档、字体图片。依赖版本本身不旧（React 19 / Vite 8 / TS 7 等），过时的是形态与治理：五种形态重叠维护、批次账本式治理。

目标形态：**一份结构化内容源 + 一个 Web/PWA 阅读应用 + 带原文引用的 AI 导读 + 薄 MCP 层**。

### 做了什么

一天内把「内容地基」整条链做完并验证：审计清点 → 内容规范化 → 人物实体聚合 → 段落级引用对齐 → 15,891 条引文核验与待复核清零 → 人物关系图谱 → 取经路线 → AI 导读检索（含排序改进与留出评测）→ 仓库瘦身方案与批 0 防回潮。全部成果以**只新增 `modernization/` 目录**的方式进入 PR #190，未改动仓库现有文件；阅读站原型按作者决定暂停并已删除（可恢复回收站内）。

### 当前状态（2026-12-25 实查）

| PR | 内容 | 状态 |
|---|---|---|
| [#190](https://github.com/1273984347/xiyouji/pull/190) | 现代化全部成果，`modernization/` 内 **1,015 文件 / 31 提交**，head `6dc4708` | open，未合并（等作者决定）；`mergeable_state=blocked`；20 个 check：17 success、1 skipped、**2 failure（Delivery Gate、CodeQL）** |
| [#191](https://github.com/1273984347/xiyouji/pull/191) | 瘦身批 0：`.gitignore` 白名单 + CONTRIBUTING 体积约定 + CI 体积门禁（workflow 由作者手动添加），3 文件 / 2 提交，head `5527c82` | open，未合并；23 个 check：21 success、1 skipped、1 进行中（Delivery Gate），暂无失败；`mergeable_state=blocked` |

两个 PR 的 blocked 原因未完全查清：现有工具查不到分支保护规则细节；#190 有 2 个 check 失败、#191 尚有 1 个 check 未完成，blocked 与必需检查未满足一致，需在仓库 Settings → Branches 确认必需检查清单。

### 下一步决策清单

1. PR #190 是否合并（合并前需处理或豁免 Delivery Gate / CodeQL 两个失败 check，并确认 blocked 的必需检查）。
2. PR #191 是否合并（等 Delivery Gate 跑完）。
3. 瘦身 A/B 批是否执行、`archive/` 去留。
4. `site/` 方向：等新站替代还是先补构建工程。
5. 异本标注与「上届」讹字后续是否修底本。

---

## 2. 全链成果表

报告在仓库内 `modernization/reports/`（PR #190 分支）。

| 阶段 | 产出 | 关键数字 | 报告 |
|---|---|---|---|
| 现代化审计 | 形态/治理诊断、目标形态 | 五形态重叠；依赖不旧，形态过时 | `xiyouji-modernization-audit.md` |
| 全量清点 | 逐目录文件/体积/行数 | 8,026 文件 / 389.06 MB；核心 937 文件 / 22.81 MB = 5.9% | `xiyouji-inventory.md` |
| 内容规范化 | 统一 ID/frontmatter 内容包 | **852 篇文档 + 44 数据集**；逐回解读 100、原文 100 齐全；原文段落锚点 `pNNN`；内部链接改写 3,764/3,911，真断链 0 | `xiyouji-content-normalization.md` |
| 人物变体分析 | 变体关系定性 | 215 条目中 43 组多版本 / 144 条；结论聚合不合并，变体为互补视角 | `xiyouji-character-variants.md` |
| 实体聚合层 | `entities.json` + index v2 | **129 实体**（人物 83/群体 14/器物 14/体系 7/地点 7/专题 4），覆盖 241 条目；index 922 条 | `xiyouji-aggregation-result.md` |
| 段落级引用对齐 | `source_refs` 锚点回写 | 5,699 条中 **644 条（11.3%）**高/中置信回写，275 篇；逐回解读 100/100 对齐；低置信 63 条不回写；无证据 4,992 条保持回级 | `xiyouji-citation-alignment.md` |
| 引文核验流水线 | 15,891 条候选引文分级 | exact 10,405 / near 266 / paraphrase 309 / not_found 362 / other_source 4,549；显式引文 497 条**误引 0** | `xiyouji-citation-verification.md` |
| 待复核处理 | 671 条逐条分类 | 误报 340 / 合理转述 15 / 转述冒充 261 / 真误引 40 / 其他典籍 12 / 异本存疑 3；needs_review 236→103 | `xiyouji-citation-review.md` |
| C 类混合方案 | 去引号转述 + 核心换原句 | 19 条换原文原句带锚点、241 条去引号改「据第N回概括」；needs_review 103→30 | `xiyouji-citation-hybrid.md` |
| D/F 类处理 | 真误引修正 + 异本标注 | D 35 条：31 换原句、4 改转述；F 3 条标异本；**needs_review 30→0**，最终 verified 225 / variants 131 / no_citations 422（778 篇口径） | `xiyouji-citation-df.md` |
| 人物关系图谱 | `character-graph.json` + 2 张 PNG | **129 节点 / 738 边**（显式关系 107 带证据、共现 631 标推断）；观音连接度第一（60） | `xiyouji-character-graph.md` |
| 取经路线 | `journey-route.json` + 地图/进度图 PNG | **42 站**覆盖第 12–100 回无缺口；真实地名 3、半虚构 5、纯虚构 34，虚构不编经纬度 | `xiyouji-journey-route.md` |
| AI 导读检索原型 | BM25 索引 + 抽取式回答包 | **16,678 块** / 910 文档；别名展开、回目/站点识别、图谱扩展、核验加权、外传标注 | `xiyouji-ai-guide-retrieval.md` |
| 排序改进 v2 | 意图识别 + 证据重排 + 留出评测 | Hit@1 旧集 0.531→0.812；**留出 test Hit@1 0.944**、Recall@5 1.0；证据首条回目正确率旧集 0.931 | `xiyouji-ai-guide-ranking-v2.md` |
| 仓库瘦身方案 | 分级清单与测算 | A 级低风险 135.8 MB / B 级 69.1 MB / C 级 142.4 MB；全做剩 41.7 MB（−89%）；不建议历史重写 | `xiyouji-repo-slimming-plan.md` |
| 瘦身批 0 | PR #191 | `.gitignore` 白名单 + CI 体积门禁（单文件 2 MiB / PR 总增量 10 MiB），门禁对本 PR 已 success | PR #191 说明 |

---

## 3. 质量与诚实口径

### 验证强度

- **抽样校准**：对齐高/中置信各抽 20 条全对；核验每档抽 20 条，exact/near/other_source 20/20、paraphrase 19/20、not_found 18/20；复核分类分层抽 47 条约 91% 精确；图谱显式边首轮抽 30 条发现 2 条误抽，修正后复抽 30 条基本全对；路线抽 17 站回目对应准确，42/42 证据关键词命中。
- **显式引文误引 0**：497 条标注「原文引文（第N回）」全部在所称回目找到（488 exact + 9 near）。
- **不强行对齐**：无证据的 4,992 条引用保持回级，低置信 63 条不回写；共现边明确标推断，虚构地点不编经纬度。
- **校验与幂等**：每轮 `validate.py` 全绿、重跑 changed=0、回写前备份清单可回滚。

### 样本内 vs 留出

导读评测旧 36 题与同义词表同步调过，Recall@5=1.0 是样本内结果；排序 v2 新建 40 题分 dev/test，调参只看 dev，**test 只跑一次：Recall@5 1.0、Hit@1 0.944**。但 test 拒答只有 0.5（「唐僧的身份证号码是多少」误判可回答，每集拒答题仅 2 道），未据 test 回头调参，此短板真实存在。

### 已知局限

- **二进制未入 PR**：4 张 PNG（图谱/路线）与约 38 MB 导读索引因提交方式不支持二进制未随 PR #190 提交，可由 `draw_graph.py`/`draw_route.py` 生成图片、`guide_retrieval.py --build` 重建索引。
- **Workflow 权限**：Muse GitHub App 未申请 Workflows 权限，无法代推 `.github/workflows/*`；批 0 门禁由作者手动添加。已向 Muse 团队提交反馈。
- **PR blocked**：原因未完全查清，见第 1 节；#190 有 Delivery Gate 与 CodeQL 两个失败 check 待处理或豁免。
- **评论文字旧措辞**：个别赏析以旧误引措辞为据（如「傲天一声」、「长生不老」逐字拆解），引文已改、观点未动，待作者斟酌。
- **「上届」讹字**：底本 3 处「上届」对 41 处「上界」，像来源文本系统性用字，无对校证据未改基准。
- **异本**：第九回陈光蕊故事为通行本异本，底本未收，已明确标注，未删除内容。
- **内容包与原目录并存**：`modernization/content/` 是规范化副本，合并后是否以它为唯一内容源、同步策略如何，需决策。

---

## 4. 资产清单

### 内容包（`modernization/content/`）

- `chapters/` 100 回逐回解读、`source/` 100 回原文（段落锚点 `<!-- pNNN -->`，引用格式 `source-001#p012`）
- `characters/` 人物条目（241 条经实体聚合）、`topics/` 专题、`dataset/` 44 个结构化数据集
- `entities.json` 129 实体层、`index.json` 922 条索引；frontmatter 含核验状态、段落级 `source_refs`

### 工具（`modernization/tools/`，均可重复运行，写操作多为 dry-run 默认）

| 工具 | 用途 |
|---|---|
| `normalize.py` / `aggregate.py` / `validate.py` | 内容规范化、实体聚合、全量校验 |
| `align_citations.py` | 段落级引用对齐 |
| `verify_citations.py` | 引文抽取与分级核验（`--write` 回写） |
| `review_citations.py` | 待复核分类、C 类混合、D/F 处理（`--apply-hybrid` / `--apply-df`） |
| `build_graph.py` / `draw_graph.py` | 关系图谱构建与绘图 |
| `build_route.py` / `draw_route.py` | 取经路线构建与绘图 |
| `guide_retrieval.py` | 导读索引构建与查询（`--build` / `"问题"` / `--json` / `--eval`） |

### 数据（`modernization/stats/`）

规范化/聚合统计、对齐与核验逐条数据（核验数据在 PR 中拆为 summary + 3 part）、复核/混合/D-F 处理清单、图谱、路线、导读评测集与结果（含留出集）。本地另有各阶段回滚备份清单与导读索引（未入 PR）。

---

## 5. 路线图（建议顺序）

1. **合并决策**：先处理 #190 两个失败 check 与 blocked 必需检查，再决定合并 #190、#191。前置：作者拍板。合并后 `modernization/` 成为仓库正式资产。
2. **瘦身 A/B 批**：A 级 135.8 MB 低风险删除、 B 级 69.1 MB 迁归档分支，独立 PR 分批。前置：#190 合并；`archive/` 去留拍板。不做历史重写。
3. **新站 / PWA 或 Space**：以内容包为唯一内容源做阅读体验（章节、实体变体、原文锚点、图谱、路线）。前置：`site/` 方向拍板（新站替代旧站后 C 级 142.4 MB 才可动，旧站现由 Pages 直接部署 `site/`，删之即下线）。原型曾做过一版，作者决定暂停，重启需重新确认形态。
4. **AI 导读接 LLM**：检索层已就绪，接生成层时用引用约束提示词（只用证据、锚点引用、拒答规则），并补拒答评测与忠实度评测。前置：拒答短板修复、留出集扩充。
5. **MCP 薄层**：基于 `entities.json`/`index.json`/图谱/路线提供查询接口。前置：内容源定版。
6. **学习系统**：结合作者 `shixi` 的间隔重复思路做西游记学习路径。前置：新站或导读形态确定。

---

## 6. 决策清单（需作者拍板）

| # | 事项 | 推荐 | 理由 |
|---|---|---|---|
| 1 | PR #190 合并 | 处理失败 check 后合并 | 成果全在 `modernization/`、零改现有文件，风险低；blocked 需先确认必需检查 |
| 2 | PR #191 合并 | CI 跑完无失败即合并 | 纯防回潮规则，不删文件，与 #190 无冲突 |
| 3 | `archive/` 去留 | 迁归档分支 | 60 MB 过程归档不进主仓，历史可追溯 |
| 4 | `site/` 方向 | 等新站替代，不为旧站补构建 | 旧站生成/手写混合无单一构建入口；现删即下线 |
| 5 | 历史重写 | 不做 | 删文件不减 `.git` 历史，重写使 hash/PR/账本全错位 |
| 6 | 内容源唯一化 | 合并后逐步以 `modernization/content/` 为唯一源 | 消除双份维护；需定同步过渡策略 |
| 7 | 异本/讹字 | 维持标注，有对校证据再修底本 | 无证据不改基准 |
| 8 | 新站形态 | Web/PWA 或 Space 二选一重启 | 原型已暂停删除，需重新确认 |

---

*本报告汇总 2026-12-25 当日工作；各阶段细节见第 2 节所列报告。PR 状态为当日约 10:06 CST 实查，之后 CI 进展可能变化。*
