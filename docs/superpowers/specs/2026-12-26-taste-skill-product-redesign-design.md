# Taste-Skill 产品化重设计规格（契约先行 · 双品牌 · 模板化迁移）

> 批次：W1545 落盘 → **W1547 修订**（2026-12-26 用户裁定「A：HTTP 优先 + 离线快照」后改写 §2.3 / §3.1 / §3.3 / §4.2 / §4.4 / §5.1 / §5.3 / §6 / §7 / §8 / §9）
> 日期：2026-12-26
> 状态：设计已获用户批准（路线 C + 图表级契约），本文为权威规格
> 方法论来源：`D:\open-source\taste-skill`（Taste Skill 2.6）·结构库 312 标杆站点 / 8 类页面节奏 / 15 种滚动架构
> 决策人：用户（2026-12-26 四项问卷裁定）

---

## 1. 目标与非目标

### 1.1 目标

以 Taste Skill 的方法论与素材库重做本项目的数据设计与页面体系，产出**双层产品**：

- **读者层**：面向大众读者的沉浸式阅读与探索（免费层 + 订阅层）
- **工作台层**：面向深度用户的数据工作台（订阅层）

五条已裁定决策（不可从本规格推翻）：

| # | 决策 | 裁定 |
|---|------|------|
| D1 | 产品形态 | 大众读者订阅 + 数据工作台**双层** |
| D2 | 视觉边界 | **中英双品牌并存**（中文站保题材气质 / 英文站走国际设计系统） |
| D3 | 交付范围 | **样板先行 + 模板化批量迁移** |
| D4 | 数据设计 | **统一契约 + 派生层 + 图表映射**（三层齐做） |
| D5 | 部署形态 | **HTTP 优先 + 离线快照**（2026-12-26 裁定·取代原「`file://` 直开为准绳」；路线 A） |

### 1.2 非目标

- 不改动 `dataset/` 原始 JSON（唯一编辑源，见 §3.1）
- 不在本批做代码施工（施工由后续批按本规格执行）
- 不删改 `site/data/` 现有 90 页（迁移按批次推进，旧页在迁移完成前保持可运行）
- 不新建 `docs/11-方案报告/`（W1542 已整目录删除，本规格落 `docs/superpowers/specs/`）

---

## 2. 现状基线（全部实测取证，非估计）

> 取证时间 2026-12-26，工作树 HEAD = W1541（W1542 改动在途未提交）。
> 本节数字是迁移排期的基准，任何后续修订须以实测覆盖本节。

### 2.1 页面层

| 事实 | 实测值 | 取证方式 |
|------|--------|---------|
| `site/data/` HTML 总数 | 91 | `glob site/data/*.html` |
| **待迁移真实页数** | **90** | 排除模板壳 `_shell.html`（README 与门禁 `stats.py` 同口径） |
| 页面生成方式 | **无页面工厂**——90 页各自独立手写 HTML + D3 | 逐页读 `site/data/timeline.html` 等；`scripts/new_page.py` 仅是脚手架 |
| D3 调用形态 | **2569 次调用 / 55 个去重方法 / 覆盖 76 页**（select 1453 · scaleLinear 208 · axisBottom 134 · axisLeft 129 · scaleBand 103 · arc 49 · line 42 · forceSimulation 20 · sankey 13 …） | `grep 'd3\.[a-zA-Z]+\('` **分页到底**（limit 400 × 7 轮·排除 `_shell.html`） |
| 数据加载形态 | **62 页含 `fetch()`** / **52 页含 `EMBEDDED_DATA`** / **32 页两者兼有** | 全量唯一文件计数（分页到底，排除截断误读） |
| `fetch` 目标路径 | `json/xxx.json`（相对路径），实测 18 处调用 | `grep` 提取字面量 |
| 无图表页 | 90 页中 **14 页不含 D3 调用**（纯文本/索引/静态页） | 覆盖页数 76 < 90 实测差 |

### 2.2 数据层

| 事实 | 实测值 |
|------|--------|
| `dataset/*.json` 数据集 | 45 份 + `dataset/entities/` 2 份聚合 |
| 数据字典 | 各集独立编码手册（如 `dataset/CODING.md`：E-01~E-07 关系规则、W-1~W-4 权重档、E/W 判定示例） |
| 既有派生层 | `modernization/content/`（W1538 确立的**唯一派生只读包**）· 实测：89 个 JSON（不含 `index.json`/`entities.json`）+ 879 个 MD + `index.json` + `entities.json` |
| 既有校验器 | `check_content_sync.py`（S1~S4 四项漂移判据）+ `check_invariants.py`（22 条不变量） |
| 派生层计数口径 | README 声称的「44 数据集 + 878 篇 MD」为 W1538 生成时快照；2026-12-26 实测已漂移至 **89 JSON + 879 MD** ⇒ 计数须实读，不引用文档旧值 |

### 2.3 设计层与门禁

| 事实 | 实测值 |
|------|--------|
| 现役令牌 | `site/tokens.css` + `site/system.css`（单一事实源，每页内联） |
| 现役视觉语言 | 宣纸刻本 Xuan Edition（`#F5F0E4` 底 / `#C0392B` 朱砂强调 / 衬线标题 + 无衬线正文） |
| 门禁 | 85 项（内联 CSS 一致性、CSP 哈希同步、暗色计数、色盲 ΔE≥10、SVG 对比度、SEO、导航注入、搜索索引、统计链） |
| 硬约束 | 零外域依赖（除 GoatCounter）；动效 ≤600ms；暗色态独立取值 |（**`file://` 直开不再是硬约束**·2026-12-26 改走 HTTP 优先 + 离线快照，见 §3.3） |

### 2.4 Taste Skill 实测产出

| 调用 | 结果 |
|------|------|
| `style.mjs dashboard` | 8 候选：spotlight / folio / proof / directory / ledger-room / switchboard / inline / worktop |
| `style.mjs site --all` | 40 候选（terrain / library / catalogue / measure / threshold / panorama / feature …） |
| `architecture.mjs deal --page software` | **命中 `sticky-spine`**（一页一处固定脊柱，3–4 步过程逐步换状态） |
| `style.mjs site --from …` | **命中 `catalogue`**（按作品本身排序 + 窄侧索引） |
| `start/` 资产 | `opening.html` + `opening.css` + `font.css` + `OFL.txt` + `menu.css/js` 可直接取用 |
| 环境 | Node 24.14.0 ✓ / Chrome + Edge ✓（脚本要求 Node 22+） |

> **已知工具限制**：`architecture.mjs deal --page` 只接受 `software|tech|product|place|service|gaming`，**不接受 `dashboard`**——工作台架构改以 `software` 类发牌，结果有效。`style.mjs` 无 `editorial` kind（合法 kind：site/product/portfolio/place/software/dashboard）。
> **计数方法说明**：本规格所有全量计数（页面数 / 数据加载形态 / D3 调用）均以**分页到底**方式实测得出。早期一次 D3 grep 因结果达到上限而截断（`has_more: true`，返回数恰等于上限 900），其数字为下界而非全量，已在 §2.1 更正。

---

## 3. 数据层设计

### 3.1 派生层单一落点（消除双派生根）

**决策：复用 `modernization/content/`，不新建 `dataset/derived/`。**

W1538 已确立「唯一内容源 = `docs/` + `dataset/` + `source/`；`modernization/content/` = 派生只读包」的单向同步范式。若另建 `dataset/derived/`，将出现**两套派生根**，造成：同步方向歧义、漂移判据双写、构建器不知读哪一份。

| 层 | 路径 | 可写性 | 职责 |
|----|------|--------|------|
| 唯一编辑源 | `dataset/*.json` + `docs/` + `source/` | **可编辑**（人工编码） | 事实与编码的唯一真相 |
| 派生只读包 | `modernization/content/` | **禁手改**（管线生成） | 规范化 + 契约化 + 聚合 + 校验 |
| 派生只读包（权威根） | `modernization/content/dataset/`（契约化 JSON） | 生成物·**禁手改** | 契约数据的唯一权威派生根（HTTP 直供的主数据源） |
| 发布镜像 | `site/content/dataset/`（契约 JSON 的构建期副本） | 生成物·**禁手改** | 静态托管可达的发布形态（Pages 只发布 `site/`）·**必须与权威根同哈希** |
| 构建期产物 | `site/data/`（页面 HTML + 离线快照） | 生成物 | 页面消费的数据引用 + 离线快照 |

同步管线在既有 9 步之后**追加契约化一步**：

```bash
python modernization/tools/normalize.py . modernization/content modernization/stats/normalization.json
python modernization/tools/aggregate.py
python modernization/tools/align_citations.py
python modernization/tools/verify_citations.py --write
python modernization/tools/review_citations.py --apply-hybrid
python modernization/tools/review_citations.py --apply-df
python modernization/tools/contract.py            # 新增：契约化归一（§3.2）
python modernization/tools/validate.py modernization/content
python modernization/tools/check_content_sync.py
python modernization/tools/check_invariants.py --root .
```

### 3.2 统一契约四型

45 份散装 JSON 收敛为四型 + 共享语义。新契约**不重造**编码规则——现有 `CODING.md` 的 E-01~E-07 与 W-1~W-4 原样升格为契约枚举。

| 契约类型 | 语义 | 关键字段 | 对应现役数据集 |
|---------|------|---------|--------------|
| `entity` | 人物/地点/物件实体 | `id`, `name`, `aliases`, `chapters[]`, `faction` | `dataset/entities/*.json`、`character-relationship-3d.json` |
| `relation` | 有向关系边 | `source`, `target`, `type`, `weight`, `evidence`, `chapters[]` | 各 `*-network.json`、`edge-wukong-tangseng.json` |
| `event` | 回目内事件 | `id`, `chapter`, `actors[]`, `location`, `summary`, `order` | `timeline.json`、`81-hardships.json` |
| `metric` | 标量指标序列 | `name`, `unit`, `values[]`, `method`, `scale` | 各统计/雷达/热力图 JSON |

**共享语义**（跨型通用，继承项目既有约定）：

| 字段 | 取值 | 依据 |
|------|------|------|
| `chapter` / `回目` | 整数 1–100 或 `null`（须同时给 `chapter_scope`）；**禁 0 作哨兵** | 既有 `_schema` 约定（W1149） |
| `evidence` | `文本事实` / `解读假设` | `CODING.md` §2.2 |
| `provenance` | 来源 + 批次 + 编码规则版本 + 边界声明 | `CODING.md` §2.1 `meta` |
| `weight_scale` | `0-1` / `0-10` / `0-100` + 值须落在量纲内 | 既有 `_schema.weight_scale` |
| `type`（relation） | E-01 师徒 / E-02 亲缘 / E-03 从属授职 / E-04 敌对冲突 / E-05 合作互助 / E-06 索取授予 / E-07 同僚并列 | `CODING.md` §3 |
| `weight`（relation） | W-1 核心 1.0 / W-2 多次 0.8 / W-3 单次 0.6 / W-4 间接 0.4 | `CODING.md` §4 |

### 3.3 交付形态：HTTP 优先 + 离线快照（路线 A·2026-12-26 用户裁定）

**裁定变更**：原设计以「`file://` 双击直开」为验收准绳（因 `file://` 阻断本地 JSON `fetch`，故强制构建期内联）。用户 2026-12-26 裁定改走 **HTTP 优先 + 离线快照**，理由是本项目两条主交付路径**本来就已是 http(s)**（GitHub Pages = HTTPS；Electron 桌面版运行时走本地 127.0.0.1 静态服务），`file://` 仅为次要兜底路径。

**变更后果**：

| 项 | 原（构建期内联） | 现（HTTP 优先 + 离线快照） |
|----|-----------------|--------------------------|
| 数据供给 | 构建期内联进 HTML | **HTTP 直取** `modernization/content/dataset/` 契约化 JSON |
| 页面包体 | 每页内联 ⇒ 重复膨胀 | 按需取 ⇒ **显著缩小** |
| 数据更新 | 改数据须重跑 90 页生成 + 发版 | **数据与页面发布解耦**（只更新 JSON） |
| 服务端能力 | 不存在 ⇒ 订阅/鉴权不可实现 | **解锁**（路线 A 的关键收益） |
| 离线可用 | 天然具备 | 由**离线快照**补齐（构建器额外产出单文件 HTML） |
| CORS/CSP | `default-src 'self'` 封死跨源 | 可放开（按需，仍禁外域脚本） |

**部署落点映射（必读·否则 HTTP 404）**：

Pages workflow 只发布 `site/`（`.github/workflows/pages.yml` 的 upload 路径），而契约产物落在 `modernization/content/dataset/`——**不在发布范围内**。因此构建期须做**服务映射**：

| 产物 | 源路径 | 发布路径（HTTP） | 说明 |
|------|--------|------------------|------|
| 契约化数据集 | `modernization/content/dataset/*.json`（**权威根**） | `site/content/dataset/*.json`（**发布镜像**） | 构建期复制（**只读包内容，原样复制不改写**）·两者须同哈希（`check_content_publish.py`） |
| 全局索引 | 现有 `site/data/search-index-*.js` | 不变 | 已在 `site/` 内 |

- **页面 endpoint**：**由生成器按输出文件深度统一计算相对 URL**，spec 内只存资源标识（`<name>.json`），不写死路径：
  - 输出到 `site/index.html`（深度 0）→ `content/dataset/<name>.json`
  - 输出到 `site/en/*.html`（深度 1）→ `../content/dataset/<name>.json`
  - 输出到 `site/data/*.html`（深度 1）→ `../content/dataset/<name>.json`
  - **禁写根路径** `/content/...`：Pages 部署在子路径 `/xiyouji/` 下，根路径解析会 404。与现役 `json/xxx.json` 相对引用同口径，Electron 本地服务亦按相对路径解析 ⇒ 一套生成逻辑通吃两种宿主与全部页面深度
- **Electron**：**无需改打包脚本**（Electron 本地服务按相对路径解析，深度问题同样由生成器解决）——`xiyouji-desktop/scripts/prepare-content.mjs` 明写「本脚本不复制 site/：electron-builder extraResources 直接取 ../site」，故 `site/content/` 作为 `site/` 子目录**自动随包**。**实施要求**：在 Electron 侧验证 `site/content/dataset/` 在 `extraResources` 产物中存在（断言归入 `xiyouji-desktop/tests/` 对应测试），若 extraResources 有白名单则需扩名单
- **门禁**：新增 `check_content_publish.py`——断言「契约产物已复制到 `site/content/dataset/` 且与源哈希一致」，防漏复制导致线上 404

**三层交付物**：

1. **主路径（HTTP）**——页面 `fetch` 契约化 JSON（**相对路径·由生成器按输出深度计算**，见下方 endpoint 口径）。Pages 直接暴露静态产物；Electron 本地服务同时供页面与数据。**正确性的前提**。
2. **离线快照（构建期产出）**——构建器额外生成**单文件 HTML**（数据内联、无外部依赖），供无网络环境分发。**快照是派生物，不是一等公民**；它由同一 spec 生成，不允许手工维护。
3. **全局索引**——`site/data/search-index-*.js`（沿用现有形态，供站内检索与 `xiyouji-agent-web` 复用）。

**兼容策略**：现役 32 页同时含 `fetch` 与 `EMBEDDED_DATA` 两个标记。**抽样证实**回退语义确实存在（`site/data/81-hardships.html` 第 520 行注释「嵌入式 fallback 数据（fetch 失败时使用）」+ 第 931 行 `return EMBEDDED_DATA`），但**未逐页验证全部 32 页**——该形态「天然适配本路线」（HTTP 下 fetch 成功即走主路径，回退分支只在离线快照场景生效）。故迁移期无需为现役页面做强制改造；新页面按「fetch 优先 + 快照兜底」统一生成。

> **验收含义**：新页面以「**HTTP 直开且数据完整渲染**」为准绳；离线能力以「**生成的离线快照独立打开且数据完整**」为准绳。**不再要求**「仓库内双击 `site/index.html` 即完整可用」。

> **待定项（不阻塞契约层）**：离线快照的打包形态（单文件 HTML / zip 包 / 多文件目录）由设计层批定稿；服务端形态（Pages 静态 + 外部 API 服务 vs 自建）属产品化决策，待服务化批评估。

### 3.4 数据→图表映射（统一映射层）

图表类型决策从 90 页实测的 **55 个 D3 方法 / 2569 次调用**收敛为 **10 个 archetype**（§4.3），映射规则：

- 契约型 → archetype 的**允许集**（例如 `relation` → `network` / `matrix` / `list`，不允许 `metric` 出网络图）
- 字段 → 编码通道（x/y/color/size/facet）
- 单位与量纲校验（`weight_scale` 声明值须落在量纲内，违反即构建失败）

---

## 4. 页面层设计

### 4.1 双品牌

| 品牌 | 目标 | Taste Skill 选型 | 语言/字体 | 气质 |
|------|------|-----------------|-----------|------|
| `zh` 取经录 | 大众读者（免费 + 订阅） | `site` 类 → **catalogue** | 中文；衬线标题 + 无衬线正文 | 保题材识别度（插画/纸墨素材），结构与组件全按 Taste Skill 规范重做 |
| `en` | 国际读者 | `software` 类 → **switchboard** | 英文；Latin 字体 | 纯国际设计系统，不带中式符号 |

工作台（双品牌共用同一套信息架构，品牌只换令牌与文案层）：**`sticky-spine`** 架构。

令牌层升级：`tokens.css` 改为 `[data-brand="zh"|"en"]` 双分支；每色标注**实测对比度**（沿用现役硬规矩）；暗色态独立取值（非亮色反色）；8 槽序列色两两 ΔE≥10（Machado 2009 双型矩阵）。

**弃用清单**（现役宣纸刻本体系中明确作废的部分）：宣纸暖白 `#F5F0E4`、朱砂 `#C0392B` 强调体系、装饰性规则线、`01/02` 眉题编号、等宽大写标签、卡片三连排比、发光/拟物投影、重复巨型标题、装饰性箭头。

**保留的项目硬规矩**（不因换设计而放松）：单强调色或无强调、字阶步进约 5×、section 间距中位 128px、屏均词数（读者层按 editorial 24 词 / 工作台按 software 68 词）、动效 ≤600ms + reduced-motion 守卫、tooltip 统一、图表数值一律走令牌。

### 4.2 图表级页面契约（page spec）

每个可视化页对应一个 spec 文件，字段：

```yaml
id: character-network
title: 人物关系网络
brand: zh                     # zh | en
archetype: network            # §4.3 枚举
data:
  contract: relation          # 契约型
  source: dataset/character-relationship-3d.json
  derived: modernization/content/dataset/character-relationship-3d.json
  asset: character-relationship-3d.json   # 资源标识（仅存文件名·相对 URL 由生成器按输出深度计算）
encoding:                     # 字段 → 编码通道
  x: null
  y: null
  color: faction
  size: weight
sections:                     # 章节序列（数据工作台用）
  - { kind: kpi, from: entities.count }
  - { kind: chart, archetype: network }
  - { kind: table, archetype: ledger }
layout:
  architecture: classic-stack # 或 sticky-spine 等
  motion: [text-split-reveal, counter]
```

**契约粒度**：图表级——数据源 + 图表类型 + 轴/编码 + 字段映射 + 章节序列 + 布局 archetype + 品牌。

### 4.3 十个页面 archetype（自实测 55 个 D3 方法收敛）

| archetype | 承载内容 | 典型页 |
|-----------|---------|--------|
| `network` | 实体关系图（力导向） | 人物关系、妖界网络 |
| `matrix` | 热力矩阵 / 交叉表 | 情感热力图、批评史 |
| `timeline` | 事件时序 | 成书史、人物轨迹 |
| `hierarchy` | 分层树 / 桑基 | 组织结构、关系分层 |
| `radial` | 雷达 / 极坐标 | 能力雷达、性格画像 |
| `distribution` | 直方 / 分布 / 箱线 | 词频、难度分布 |
| `compare` | 对比条 / 分组柱 | 阵营对比、指标对比 |
| `ratio` | 占比 / 环图 | 势力分布、词类占比 |
| `ledger` | 台账表（可排序可筛选） | 妖怪名录、索引 |
| `custom` | **长尾逃逸口** | 3D 关系页、异形实验页 |

**`custom` 逃逸口**：约 20% 异形页保留手写实现，但强制套用新令牌与新组件层（视觉一致、可访问性达标），仅页面结构由作者自定义。

### 4.4 构建器

`scripts/build_pages.py`（Python，贴合项目既有脚本栈与 `new_page.py` 惯例）。

**输入**：page spec + 派生数据 → **输出**：`site/data/*.html`

**构建器内置收尾链**（顺序敏感，参照 `new_page.py` 的 `run_post` 已验证次序）：

1. 渲染页面 HTML（数据走 HTTP 引用 + 双品牌令牌 + 组件层）**并额外产出离线快照**（数据内联的单文件 HTML）
1b. **发布镜像复制**：把 `modernization/content/dataset/*.json` 复制到 `site/content/dataset/`（原样复制·禁改写）——Pages 只发布 `site/`，此步不做则线上 404
1c. **相对 URL 计算**：按输出文件深度算出 `content/dataset/<name>.json` 的相对前缀（根页无前缀 / `en/` 与 `data/` 上一级），写入页面 fetch 目标——spec 只存资源标识，路径不写死在 spec 里
2. CSP 哈希重算（`generate_csp.py`）
3. 导航注入（`w1167_nav_inject.py --apply`）
4. SEO head 注入（`inject_seo_head.py`）
5. 数据源徽标注入（`w1167_badge_inject.py --apply`）
6. sitemap 重生成（`gen_sitemap.py`）
7. 搜索索引重生成（`_gen_search_index.py`）
8. 色盲基线刷新（`check_chart_colorblind.py --generate-baseline`）
9. 统计刷新（`stats.py --w <批号>`）

> **失败即停（fail-fast）**：任一步非 0 立即中止——继续跑只会叠加更难定位的错误。

### 4.5 首批四个样板

| # | 页面 | 品牌 | archetype / 架构 | 验证目标 |
|---|------|------|-----------------|---------|
| S1 | 首页 | zh | catalogue（开口）+ 8 section | 读者层第一屏与信息架构 |
| S2 | 章节阅读页（100 回 reader） | zh | 沉浸阅读（阅读列） | 长文阅读排版与证据面板 |
| S3 | 数据工作台 | zh + en | switchboard + sticky-spine | 工作台范围/视图切换与固定脊柱 |
| S4 | 人物关系网络 | zh | network | archetype 生成器对真实数据的承载力 |

**样板验收 = 契约回修依据**：4 样板跑通后回修契约，再据此批量迁移 90 页。

---

## 5. 迁移策略

### 5.1 节奏

```
W1545  设计规格落盘（本批·无代码）
  ↓
W####  契约层：contract.py + 四型 schema + 校验器接入
  ↓
W####  部署形态定稿：HTTP 路径规范 + 发布映射 + 离线快照形态 + CSP 放宽边界（§3.3 待定项）
  ↓
W####  设计层：双品牌 tokens.css + charts.css + 组件层
  ↓
W####  构建器：build_pages.py + 收尾链
  ↓
W####  样板 S1–S4（4 页·逐页目视验收）
  ↓
W####…  90 页按 archetype 分批迁移（每批独立 W 号）
  ↓
W####  英文站迁移（en/ 镜像）
  ↓
W####  桌面版（Electron）跟随 site/ 变更适配
  ↓
W####  旧令牌体系退役（tokens.css v1 清理）
```

### 5.2 迁移期双轨

迁移完成前，**旧页保持可运行**（各自内联旧令牌 + 旧组件层）；新页用新令牌。两套并存时：

- 旧页不强制迁移（按 archetype 分批推进）
- `tokens.css` 升级须**保持 v1 令牌可用**（新令牌以 `[data-brand]` 分支新增，不删 v1 变量），直到旧页清零
- 门禁的内联 CSS 一致性检查在迁移期须同时承认两套（明确登记豁免，不得静默放宽）

### 5.3 门禁适配

既有 85 项继续有效。新增：

| 新增门禁 | 判据 |
|---------|------|
| `check_contract.py` | 契约化产物符合四型 schema + 共享语义 + 量纲约束 |
| `check_page_spec.py` | spec ↔ 派生数据 ↔ 页面产物三向一致（字段/编码/章节序列/品牌） |
| `check_derived_sync.py` | 派生层内容哈希与源一致（复用 `check_content_sync.py` 通道，扩展 S5 契约项） |
| `check_content_publish.py` | 契约产物已复制到 `site/content/dataset/` 且与源哈希一致（防线上 404） |
| `check_snapshot_parity.py` | 离线快照内联数据 == HTTP 主路径数据（哈希对拍，防双份漂移） |

---

## 6. 验收口径

### 6.1 数据层

| # | 判据 | 口径 |
|---|------|------|
| D1 | 45 份数据集全部契约化 | 45/45 可映射到四型，无「无类型」残留 |
| D2 | 编码规则不丢 | E-01~E-07 与 W-1~W-4 枚举值域零丢失（源 ↔ 契约双向可查） |
| D3 | 派生根唯一 + 镜像受控 | **唯一权威派生根 = `modernization/content/`**；允许 `site/content/dataset/` 作为**发布镜像**存在，但必须与权威根同哈希（由 `check_content_publish.py` 对拍）⇒ 不存在「两个各自演化的派生根」 |
| D4 | 派生层禁手改 | `check_content_sync.py` 全绿（含新增契约项 S5） |
| D5 | **HTTP 可用** | 样板页 HTTP 直开，数据完整渲染，零外域请求（除 GoatCounter 统计） |
| D6 | **离线快照可用** | 样板页的离线快照独立打开且数据完整（快照由构建器生成·禁手工维护） |
| D7 | 契约产物可直接 HTTP 服务 | 契约化 JSON 无内嵌相对路径依赖，可被静态服务器直接响应（不需转译） |
| D8 | **发布映射闭合** | `check_content_publish.py` 断言契约产物已复制到 `site/content/dataset/` 且与源哈希一致（防线上 404） |

### 6.2 设计层

| # | 判据 | 口径 |
|---|------|------|
| V1 | 双品牌生效 | zh 页令牌 ≠ en 页令牌，结构相同、气质不同 |
| V2 | 对比度实测 | 每个颜色令牌标注实测对比度；SVG 文字对比度门禁 0 FAIL |
| V3 | 色盲安全 | 8 槽序列色两两 min ΔE≥10（暗色态独立验证） |
| V4 | 弃用清单清零 | 宣纸暖白 / 朱砂强调 / 装饰规则线 / 01-02 眉题 / 等宽大写标签 / 卡片三连 / 发光 在新页面 0 命中 |
| V5 | 度量对齐 | 读者层屏均词数 ≤30（editorial 基线 24）；section 间距中位 ≥120px |
| V6 | 动效契约 | 时长 ≤600ms；reduced-motion 守卫逐点到位 |
| V7 | 目视验收 | **每个样板页我本人看过渲染图**（1440 + 390 双尺寸），不以探针数字替代 |

### 6.3 页面层

| # | 判据 | 口径 |
|---|------|------|
| P1 | 契约可承载真实内容 | 4 样板全部由生成器产出，无手写 HTML 混入 |
| P2 | archetype 覆盖 | 90 页中 **≥70 页**可由 10 个 archetype 表达（14 页无图表不计入）；余量走 `custom` 逃逸口。覆盖率以样板期实测校准，不以 55 个 D3 方法数反推 |
| P3 | 收尾链完整 | 构建器产出页 0 门禁 FAIL（CSP/SEO/导航/索引/色盲/统计全绿） |
| P4 | 旧页不破 | 迁移期旧 90 页全部仍可打开、仍过门禁 |
| P5 | 快照与主路径一致 | 离线快照数据与 HTTP 数据哈希一致（防双份漂移） |

---

## 7. 风险与对冲

| 风险 | 概率 | 影响 | 对冲 |
|------|------|------|--------|
| 契约抽象过度，长尾页无法表达 | 中 | 高 | `custom` 逃逸口 + 样板期即验证承载力；必要时扩 archetype 而非强塞 |
| 双品牌令牌导致内联 CSS 体积膨胀 | 中 | 中 | 品牌差异收敛到令牌层；页面结构共用组件层；实测内联体积并与现役基线对比 |
| 迁移期两套令牌并存被门禁判红 | 高 | 中 | 迁移期豁免**显式登记**（不得静默放宽）；旧页清零后立即撤销 |
| **服务端缺失**（HTTP 优先后订阅/鉴权仍无承载） | 中 | 高 | 服务端形态属产品化决策，另立服务化批评估（Pages 静态 + 外部 API vs 自建）；契约层与页面层不依赖服务端，可先行交付 |
| **发布映射漏做**（契约产物未复制进 `site/` ⇒ HTTP 404） | 中 | **高** | 新增 `check_content_publish.py` 门禁（D8）；Electron `prepare-content` 增断言 |
| **离线快照与主路径数据漂移** | 中 | 高 | 快照由构建器从同一 spec 生成（禁手改）；门禁校验哈希一致（P5） |
| 放弃 `file://` 直开**损失既有卖点**（README 宣称双击即用） | 已发生 | 中 | 由离线快照补齐离线场景；README 表述改为「离线快照可独立打开」，不虚构 `file://` 直开能力 |
| Taste Skill 西方设计语言与中文字排版不匹配 | 中 | 中 | 中文站 `catalogue` 开口已实测产出可读排版；样本页用真实中文文案验证，不以英文样张结论替代 |
| 工作树与在途批次冲突 | **已发生** | 高 | 修订批只落规格、不碰他方在途件；待在途批次收官后再登记台账与 CHANGELOG |

---

## 8. 待用户裁定（不阻塞本规格落地）

| # | 事项 | 当前默认 |
|---|------|---------|
| Q1 | 样板 S1 首页是否保留「取经录」品牌名与印章标识 | 保留（品牌气质需求） |
| Q2 | 英文站是否同步产出 S1–S4 四样板，或先只做 S3 工作台 | 先做 S3（英文站信息价值最高处） |
| Q3 | 订阅层是否需要真实鉴权/付费墙，还是先以「数据工作台」形态承载深度内容 | 先不建鉴权（产品化第一阶段聚焦内容与数据呈现） |
| Q4 | 离线快照打包形态（单文件 HTML / zip / 多文件目录） | 单文件 HTML（分发最简） |
| Q5 | 服务端形态（Pages 静态 + 外部 API vs 自建） | 另立服务化批评估（不阻塞契约/页面层） |

---

## 9. 关联文档

- 现状规范：`DESIGN.md`（现役宣纸刻本设计规范，迁移完成后退役）、`STRUCTURE.md`、`README.md`
- 派生层决策：`modernization/CONTENT-SOURCE.md`（W1538）
- 门禁：`docs/agent/gates.md`（85 项槽位）
- 编码手册：`dataset/CODING.md`（E/W 规则正本）
- 方法论源：`D:\open-source\taste-skill`（Taste Skill 2.6 · MIT）
- 部署形态决策留痕：2026-12-26 用户裁定「A：HTTP 优先 + 离线快照」——本规格据此改写 §2.3 / §3.1 / §3.3 / §4.2 / §4.4 / §5.1 / §6 / §7
