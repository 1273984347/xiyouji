# xiyouji 内容规范化报告

- 日期：2026-12-25
- 输入：本地浅克隆 本仓库的本地浅克隆（只读）（只读，未运行原仓库代码，未修改 GitHub）
- 输出内容包：`modernization/content/`（943 个文件 / 22.51 MB）
- 工具：`modernization/tools/normalize.py`、`modernization/tools/validate.py`（均为新写脚本，转换在沙箱中运行）
- 规范说明：内容包内 `content/README.md`

## 1. 做了什么

把核心内容资产从「528+ 篇无 frontmatter 的 Markdown + 散落的元数据注释/引用块」
整理成统一结构的内容包：每篇带 YAML frontmatter、英文编号 slug（=ID）、
内部链接重写、原文段落锚点、全量 `index.json`、dataset 目录与 JSON Schema。

### 内容结构摸底结论（设计依据）

- `docs/01` 逐回解读 100 篇结构最规整：每篇都有 H1、HTML 注释 `chapter-meta`
  （回号/对联/主要人物/地点 JSON）、轨标、核验状态、关联链接——元数据其实齐全，只是藏在注释里。
- `docs/02` 人物 215 篇、`docs/03` 专题 210 篇：有轨标（约八成）、核验状态（全有），
  无结构化人物/地点/回号字段，需从正文提取。
- `docs/04–09` 文化/诗词/随笔/学以致用/认知/精神共 123 篇，形态同专题。
- `docs/00` 导读 14 篇中只有 4 篇是读者向内容（阅读指南、术语表、缘起总纲、项目说明），
  其余 8 篇是过程文档（W 批次对账、Agent 启动 Prompt 等），已排除并登记。
- `source/原文/分回` 100 回原文齐全；`shendu` 103 篇是深读评论（非原文），
  每篇注释里有推测对应回号；`引用与网络解读` 2 篇。
- `dataset` 45 个 JSON 全部可解析，结构异构（图谱 nodes/links、时间线、实体表等），
  其中 `text-search.json`（2.14 MB）是搜索索引生成产物。

## 2. 转换对照

| 类别 | 原位置 | 数量 | 内容包位置 |
|---|---|---:|---|
| 逐回解读 chapter | docs/01 | **100（1–100 齐全）** | chapters/chapter-001…100.md |
| 人物分析 character | docs/02 | 215 | characters/character-*.md |
| 主题专题 topic | docs/03+04+05+07+08+09 | 284 | topics/{topic,culture,poetry,applied,cognition,spirit}-*.md |
| 个人随笔 essay | docs/06 | 44 | topics/essay-*.md |
| 导读 guide | docs/00（读者向 4 篇） | 4 | topics/guide-*.md |
| 引用 reference | source/引用与网络解读 | 2 | topics/reference-*.md |
| 原文 source | source/原文/分回 | **100（1–100 齐全）** | source/source-001…100.md |
| 深读 deep_reading | source/原文/shendu | 103 | source/deep-reading-*.md |
| 数据集 dataset | dataset/*.json | 44 纳入 + 1 排除 | dataset/ + catalog.json + _schemas/ |
| **合计** | | **852 篇文档 + 44 数据集** | 943 文件 / 22.51 MB |

原选中文件合计 20.42 MB，内容包 22.51 MB，增量来自 frontmatter、index.json（0.85 MB）
与 schema 文件；相对全仓 389 MB，内容包只有其 5.8%。

排除项（已登记在统计中）：各目录 README/INDEX 17 个、docs/00 过程文档 8 个、
`dataset/text-search.json` 1 个（生成产物，构建时再生）。docs/10 方法论、docs/11 方案报告、
docs/12 提示词库未纳入（过程性内容，非读者向资产）。

## 3. 规范要点

- **ID/slug**：英文前缀+三位编号，文件名=ID=slug；chapter/source 编号即回号；
  其余按原文件名排序一次性分配并冻结，新增只追加不重排；`original_path` 溯源。
- **Frontmatter**：id/type/title/slug/category/chapter_no/summary/tags/characters/
  places/chapter_refs/source_refs/related/verification_status/original_path/
  word_count/updated + 可选 track/category_detail/provenance/couplet/paragraph_count。
  提取不到留空，不编造。
- **人物/地点**：逐回用原 chapter-meta；其余按 dataset 实体名（56 人/61 地）
  在正文出现 ≥3 次提取，上限 12——是「提及」而非「主角」语义，消费方需知晓。
- **原文锚点**：原文每段前插入 `<!-- pNNN -->`，引用格式 `source-001#p012`；
  解读侧 `source_refs` 给出回级引用，`paragraph` 预留待段落级对齐。
- **Dataset**：结构不变、格式统一；`catalog.json` 登记全部 45 个（含排除项）；
  每个纳入的 JSON 有推断合并的 JSON Schema（类型取并集、required 取交集）。

## 4. 校验结果（validate.py 全绿）

- 852 篇 Markdown frontmatter 全部可解析，必填字段齐全；**ID 852 个全部唯一**，
  slug/文件名/ID 一致；chapter 与 source 均为 1–100 无缺号。
- `index.json` 896 条（852 文档 + 44 数据集），与文件一一对应，无悬空路径。
- 内部链接：正文 Markdown 链接共 3,911 条内部 .md 链接，**3,764 条成功重写并可解析（96.2%）**；
  其余 147 条指向被排除的过程文档（CHANGELOG、方法论等，目标在原仓库存在，
  **真断链为 0**）。另有 1,141 条指向旧 `site/*.html` 生成页的链接保留原样，
  新站上线后应映射到新路由或降级为纯文本。
- Dataset：44/44 通过各自 JSON Schema 校验。注意 schema 由数据推断，
  校验的意义是「schema 准确描述当前数据形状」，不是独立的质量保证；
  推断过程暴露了异构字段（见 §5）。
- 原文锚点：100 回段落锚点全部顺序无跳号，`paragraph_count` 与实际一致。
- 原文锚点覆盖率：chapter/deep_reading 的 `source_refs` 回级覆盖 203/203（100%）；
  全部文档中 549/852（64.4%）有 source_refs（其余为不引用具体回目的专题/随笔/原文自身）。

### 字段覆盖率（852 篇）

| 字段 | 覆盖 | 说明 |
|---|---:|---|
| id/type/title/slug/category/tags/original_path/word_count | 100% | |
| summary | 724（85.0%） | 原文 100 篇按设计为 null；实际缺失仅 28 篇（深读 27 + 专题 1，多为短文） |
| characters | 765（89.8%） | 缺失多为抽象专题/深读短文 |
| places | 688（80.8%） | |
| chapter_refs | 649（76.2%） | 人物 105 篇、专题 93 篇正文未以「第X回」形式引用 |
| source_refs | 549（64.4%） | 见上 |
| related | 428（50.2%） | 其余篇目正文无内部 .md 链接 |
| verification_status | 632（74.2%） | 未核验 513、引文已核验 119；原文/深读无此标注 |
| chapter_no | 266（31.2%） | 仅 chapter/source/deep_reading 适用（266/266 全覆盖） |
| updated | 0% | 浅克隆无可靠日期，留空待 git 历史回填 |

## 5. 内容质量问题清单

| 严重程度 | 问题 | 证据 |
|---|---|---|
| 中 | **核验状态大面积未核验** | 632 篇有标注中 513 篇（81%）为「未核验」，仅 119 篇「引文已核验」；AI 导读引用时应透传此状态 |
| 中 | **人物多版本并存** | 215 篇人物中含外传 21、深化专题 30、方向二深化等变体；同名多版本组 19 组。阅读站需做「主条目+变体」聚合，否则人物页重复 |
| 中 | **dataset 字段异构** | 14 个数据集的数组元素字段不一致（如同一字段 int/string/null 混用、部分元素缺键），schema 已以类型并集/可选键如实描述；消费方不能假设字段恒定 |
| 低 | 深读短文 | 30 篇 deep_reading 正文 <500 字（最短 195 字），且 27 篇提不出摘要，疑似未完稿 |
| 低 | 旧站链接残留 | 1,141 条 `site/*.html` 链接指向生成页，新站需路由映射表 |
| 低 | 过程文档链接 | 147 条链接指向 CHANGELOG/方法论等被排除文档 |
| 无 | 编码/标题/重复 | UTF-8 解码错误 0、缺 H1 0、重复标题 0、完全重复正文 0——基础卫生很好 |
| 信息 | narratology-13d 已废弃 | dataset 中自带 `deprecated` 标记，catalog 已透传，消费方应跳过 |

## 6. 需人工判断的事项

1. **人物变体聚合**：19 组同名多版本（正传/外传/深化）谁是主条目、是否合并，
   涉及编辑判断，未自动处理；index 中可按 title 前缀分组。
2. **docs/00 排除清单**：8 篇过程文档被排除、4 篇纳入，是按「读者向」标准的人工划线，
   请确认（尤其《项目说明》《版本概览》边界）。
3. **段落级引用对齐**：`source_refs[].paragraph` 全为 null。解读引文与原文段落的
   精确对齐需要语义匹配+抽检，建议在 AI 导读阶段用检索结果回填。
4. **updated 日期**：需完整 git 历史按文件最后提交时间回填，浅克隆做不到。
5. **summary 质量**：自动摘要取首段，可能不是最佳导语；重要篇目建议人工润色。
6. **characters/places 语义**：提及提取会把「路过提及」算入，人物页聚合时需按频次/位置再过滤。

## 7. 下一步建议

1. **新阅读站直接消费内容包**：`index.json` 建路由，chapters+source 对照阅读，
   related/characters/places 做侧栏，dataset 驱动图谱/地图/时间线，构建时生成搜索索引。
2. **AI 导读以段落为检索单元**：source 段落锚点 + 解读段落，回答强制带
   `source-NNN#pXXX` 引用，并透传 `verification_status`。
3. 内容包进新仓库作为唯一事实源后，旧仓的 site/scripts/archive 即可按审计报告退役；
   编号冻结规则写入新仓 CONTRIBUTING，避免 ID 漂移。
