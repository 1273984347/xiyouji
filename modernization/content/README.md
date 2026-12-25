# xiyouji 规范化内容包

从 `1273984347/xiyouji` 核心内容资产（docs/00–09 读者向内容 + dataset + source 原文）
静态转换而来，未运行原仓库代码，未修改 GitHub。生成工具在 `../tools/`：
`normalize.py`（转换）与 `validate.py`（校验）。

## 目录结构

```
content/
├── chapters/    chapter-001.md … chapter-100.md   逐回解读
├── characters/  character-001.md …                人物分析
├── topics/      topic-/culture-/poetry-/essay-/applied-/cognition-/spirit-/guide-/reference-*.md
├── source/      source-001.md … source-100.md     原文（带段落锚点）
│                deep-reading-001.md …             深读（shendu）
├── dataset/     44 个规范化 JSON + catalog.json + _schemas/*.schema.json
└── index.json   全量索引（id/type/title/path/关联）
```

`dataset/text-search.json`（2.14 MB 搜索索引）是生成产物，未进内容包，
在 `dataset/catalog.json` 中以 `status: excluded-generated` 登记，构建时再生。

## 命名与 ID 规范

- 文件名 = ID = slug，英文前缀 + 三位编号：`chapter-001`、`character-061`、`topic-123`。
- `chapter-*` 与 `source-*` 编号即回号（1–100），天然稳定。
- 其余编号按原文件名排序一次性分配并冻结在 `index.json` 中；**新增内容只在尾部追加编号，
  不重排已有编号**，保证 ID 永久稳定。`original_path` 保留溯源。
- 标题、分类等中文信息只放在 frontmatter，不进文件名。

## Frontmatter Schema

每篇 Markdown 以 YAML frontmatter 开头：

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` / `slug` | string | 稳定唯一 ID，与文件名一致 |
| `type` | enum | chapter / character / topic / essay / guide / reference / source / deep_reading |
| `title` | string | 原 H1 标题 |
| `category` | string | 逐回解读 / 人物分析 / 主题专题 / 文化背景 / 诗词歌赋 / 个人随笔 / 学以致用 / 提升认知 / 精神塑造 / 导读 / 原文 / 深读 / 引用与网络解读 |
| `chapter_no` | int \| null | 回号（chapter/source/deep_reading 有值；deep_reading 为原文注释中的推测对应回号） |
| `summary` | string \| null | 摘要：逐回取「剧情梗概」首段，其余取首个实质段落，截断 180 字；原文为 null |
| `tags` | string[] | 分类 + 轨标（教学讲解/学术研究/个人创作/跨界趣谈）+ 人物/主题类别拆分 |
| `characters` | string[] | 出场/提及人物。逐回取原 `chapter-meta` 的 main_characters；其余按 dataset 实体名（56 人）在正文出现 ≥3 次提取，上限 12 |
| `places` | string[] | 同上，地点实体 61 个 |
| `chapter_refs` | int[] | 正文提及的回号（解析「第X回」「第X-Y回」） |
| `source_refs` | object[] | 原文引用：`{chapter_no, anchor: "source-001", paragraph: null}`；段落级定位待 AI 导读层填充 |
| `related` | string[] | 正文内部链接解析到的目标 ID |
| `verification_status` | string \| null | 原文标注的核验状态（未核验 / 引文已核验），无标注为 null |
| `original_path` | string | 原仓库相对路径 |
| `word_count` | int | 去空白字符数 |
| `updated` | null | 浅克隆无可靠日期，暂空；接入 git 历史后回填 |
| 可选 | | `track` 轨标、`category_detail` 人物/主题类别原文、`provenance` 生成来源/出处、`couplet` 回目对联（chapter）、`paragraph_count` 原文段落数（source） |

提取不到的字段一律留空（null / []），不编造；各字段覆盖率见规范化报告。

## 原文锚点规范

- 原文每段前有 HTML 注释锚点 `<!-- p001 -->`，段号在该回内从 1 顺序编号。
- 引用格式：`source-001#p012` = 第 1 回原文第 12 段。渲染时注释不可见，
  阅读站可据此生成段落级 permalink；AI 导读回答引用原文时必须给出此格式锚点。
- 解读侧 `source_refs[].paragraph` 预留段落号，当前为 null（回级引用已全覆盖，
  段落级对齐需语义匹配，不在本次自动规范化范围内）。

## Dataset 规范

- 44 个 JSON 原样规范化（UTF-8、2 空格缩进），结构不变。
- `dataset/catalog.json`：每个数据集的 id/title/path/schema/status/顶层键。
- `dataset/_schemas/<name>.schema.json`：由数据推断合并的 JSON Schema
  （数组元素类型取并集、required 取键交集），描述当前数据的真实形状，
  含异构字段（如同一字段 int/string 混用会以类型数组呈现）。
- 新增/修改 dataset 时应先更新 schema 再改数据，并跑 `validate.py`。

## 内部链接

正文中的 Markdown 内部链接已重写为内容包内相对路径（如 `../characters/character-061.md`）。
指向被排除的过程文档（CHANGELOG、方法论等）的 147 条链接保留原样，
在新阅读站中应渲染为纯文本或指向旧仓库。

## 如何消费（新阅读站 / AI 导读）

1. 以 `index.json` 为入口建路由与导航，不扫目录猜结构。
2. 阅读页：`chapters/chapter-NNN.md` + `source/source-NNN.md` 对照渲染，
   用 `related`/`characters`/`places` 做侧栏关联。
3. 搜索：构建时对 frontmatter + 正文建索引（替代旧 `text-search.json`）。
4. AI 导读：以 source 段落（`source-NNN#pXXX`）+ 解读段落为检索单元，
   回答必须带锚点引用；`verification_status` 可用于提示内容可信度。
5. 图谱/地图/时间线：直接吃 `dataset/`（entities、关系网络、81-hardships、timeline 等）。

## 重新生成与校验

```bash
python3 ../tools/normalize.py <repo-clone> ./content ../normalization-stats.json
python3 ../tools/validate.py ./content
```

## 实体聚合层（entities.json）

人物变体聚合（2026-12-25 执行，方案见审计/变体分析报告）：215 篇人物条目
按同名+别名聚合为实体，原文、ID、路径全部不变；合集文件
（character-056/126/135/092）独有段落抽出为 character-216…241 新条目
（frontmatter `derived_from` 标注来源），合集本体保留。

- `entities.json`：实体层。每实体含 `entity_id`（英文 slug）、`name`、
  `aliases`、`entity_type`（character/group/artifact/place/system/topic）、
  `primary_entry`（双人实体为两条）、`entries[]`（entry_id / variant_type /
  genre / is_primary / facet / in_search_index，合集条目另含 `contains`
  子篇目登记）。
- `variant_type`：`primary` 正传主条目 / `deep_dive` 方向二 / `gaiden` 外传 /
  `academic` 深化专题 / `comparison` 对照 / `facet` 身份面（如玄奘、金蝉子
  之于唐僧）/ `archive` 同题落选稿 / `collection` 合集容器。
  `archive` 与 `collection` 的 `in_search_index=false`，AI 导读检索应排除；
  外传（gaiden/facet）为个人创作，引用时须标注，不得当作原著事实。
- 主条目标准：正传优先，无正传用深化专题，外传永不作主条目
  （单篇实体与百花羞/虾兵/迦叶等无正传组除外），金角银角双主条目。
- 非人物条目已改标 type/category（artifact/group/system/place/topic），
  文件仍在 `characters/`，ID 不变。
- 阅读站以实体为路由、变体作页签；旧 character-XXX 路由保留并跳转到
  实体页对应页签。`index.json` 条目同步含 entity_id/variant_type/
  is_primary/in_search_index 字段。
- 重新生成：`python3 ../tools/aggregate.py`（幂等；聚合前清单在
  `../pre-aggregation-manifest.json`）。

## 段落级引用对齐（2026-12-25）

`tools/align_citations.py` 将 `source_refs` 从回级对齐到段落级：
以正文引文片段与原文段落做规范化精确/模糊匹配，置信分档
high（精确长片段）/ medium（短片段或强模糊）/ low（弱证据，不回写）。
高+中置信共 644 条已回写 frontmatter：`paragraph`（段号）、
`alignment_anchor`（如 `source-027#p029`）、`alignment_confidence`、
`alignment_method`、`aligned_paragraphs`（该回全部有引文证据的段落，
按证据权重排序，`paragraph` 为首选）。`index.json` 条目同步含
`aligned_source_refs`。全量结果与未对齐清单在
`../citation-alignment.json`，报告见审计报告目录的
`xiyouji-citation-alignment.md`。重新运行：
`python3 ../tools/align_citations.py --write`（幂等；不带 `--write`
为 dry-run）。注意：原文每回末段「单字解释」为字表附录，已排除匹配；
`source_refs` 中大量条目只是回目提及、无引文证据，保持回级不强行对齐。
