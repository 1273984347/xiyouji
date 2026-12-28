# 详解西游记 · 设计规范

> 本文件记录项目前端视觉与交互规范，确保 91 个可视化页面（D3.js/Three.js）+ dashboard 入口在「宣纸刻本 Xuan Edition」基调下保持一致性（**W1261 设计语言重定**），并兼容 v0.9.1 引入的 Name That UI 组件语言。
>
> 适用对象：所有 `site/` 下的 HTML 页面、后续新增可视化页、dashboard 迭代。
>
> **维护契约**：本文档是设计规范权威源，只允许结构性编辑——① 新增设计体系用「子节 / 字母后缀」（如 §4A），禁止打乱 §1–§11 既有编号；② 规范变更必须**就地修订**对应章节并更新 §11 相关文件；③ 批次/版本引用只作来源注记（如 §5 W460–W463），禁止堆批次历史（历史归 CHANGELOG）；④ 与 文档规范 / 交接文档 冲突时以文档规范为准。

---

## 1. 设计原则

### 1.1 视觉基调：宣纸刻本 Xuan Edition（W1261 重定）

- **灵感来源**：明代刻本、宣纸、朱砂批点、水墨层次（**文化符号保留**）。
- **核心隐喻**：把《西游记》的文本解读做成「可翻阅的数字刻本」，数据图表是「批注」，交互组件是「目录签」。
- **氛围关键词**：温润、厚重、留白、克制。
- **执行方式全换**：拟物 → 纯平面 · 渐变光晕 → 无 · 全衬线正文 → 无衬线正文 + 衬线标题 ·
  等宽数据 → 无衬线数据（等宽仅留给代码与引文）· 面板化 → 1px 边 + 留白 · 纸纹噪点 → 无。

> **W1261 重定说明**：原「古典宣纸风」把文化符号与执行方式捆绑（暖白底 #FAF7F0 + 纸感轻立体 +
> 三色渐变 hero + 径向光晕 + 全站衬线正文），经 W1259 全站审查量出可测代价（112 处 SVG 文字
> 对比度 < 3:1、最差 1.1:1；87–108 页图表标签裁切/重叠；45 枚图标全用 transform 凑栅格；
> 2409 次硬编码色 + 29,285 处硬编码间距）。故拆为两层：**保留符号**（宣纸 / 墨骨 / 朱砂 / 衬线标题）、
> **重做执行**（几何、平面、去装饰、信息优先）。完整规范见
> 视觉重设计规范 v2-2026-11-16（W1542 瘦身移出·git 历史 bd574a080 可恢复）。
- **v3 演进（W476）**：基调不变，叠加「纸感轻立体」层次体系——详见 §4A（四级海拔 / 渐变白名单 / 排版阶梯 / 微交互清单）。

### 1.2 信息层级

1. **Hero 区**：深色渐变 + 大号标题，建立页面情绪。
2. **Section 卡片**：浅色底 + 细边框，承载主要内容。
3. **KPI / 数据卡片**：白底 + 阴影，作为入口或数据摘要。
4. **微件（badge/tab）**：小尺寸、低对比、圆角，用于分类与状态。

### 1.3 两条设计语言的边界

| 语言 | 来源 | 使用场景 | 核心特征 |
|:---|:---|:---|:---|
| 宣纸刻本 | 项目原生（W1261 重定） | 可视化页、hero、section、insight-box | 暖宣纸底、墨骨、朱砂单点强调、几何平面 |
| Name That UI 组件 | [Name That UI](https://namethatui.com/) | dashboard 筛选、搜索、徽章、空状态 | pill tab、搜索框、badge、a11y |

> 规则：Name That UI 组件的颜色、圆角、间距必须复用项目 token，禁止直接照搬原站色彩。

---

## 2. 设计 Token

### 2.1 基础色彩（语义层 · W1261 宣纸刻本）

> **W1261 裁决**：全站设计语言由「古典宣纸风（拟物 + 暖白 #FAF7F0）」改为「宣纸刻本 Xuan Edition」
> —— 暖宣纸底 + 墨骨 + 朱砂单点强调；执行方式全换（去拟物 / 去渐变光晕 / 去全衬线正文 /
> 去等宽数据 / 去面板化），**保留文化符号（宣纸、墨骨、朱砂、衬线标题）**。
> 方向来源：丙 Neo-Xuan（贴主题）+ 甲 Ink Editorial（严格栅格、直接标注、卡片仅 1px 边）。
> 乙 Terminal Dark 出局（科技感违禁）。完整裁决见
> 全站可视化视觉重设计-规范与方向裁决材料-2026-11-16（W1542 瘦身移出·git 历史 bd574a080 可恢复）。

```css
:root {
    /* —— 表面层（4 面）—— */
    --surface-canvas: #F5F0E4;   /* 页面底·暖宣纸   对 bg 1.00 */
    --surface-raised: #FCFAF4;   /* 卡片面·微亮于底 对 bg 1.03 */
    --surface-sunken: #EDE7D6;   /* 图表底/槽位     对 bg 1.09 */
    --surface-inset:  #E6DFCC;   /* 内嵌代码/次级面 对 bg 1.13 */

    /* —— 文本层（3 阶·文字一律用色不用阴影）—— */
    --text-primary:   #1C1A17;   /* 主文本·墨   对 bg 15.27 */
    --text-secondary: #4A463F;   /* 次级文本     对 bg 8.25 */
    --text-tertiary:  #6B665C;   /* 三级/轴标签 对 bg 5.02 */

    /* —— 描边与图形辅助线（独立成层）—— */
    --border-subtle:  #DCD3BF;   /* 卡片边（装饰件·非信息） */
    --border-strong:  #B7AC94;   /* 输入框/聚焦边 */
    --axis-line:      #C9BFA8;   /* 坐标轴线 */
    --grid-line:      #E8E1CF;   /* 网格线（仅横向·极浅）*/

    /* —— 唯一强调色（朱砂单点）—— */
    --accent-primary: #C0392B;   /* 朱砂·全站唯一彩色强调 对 bg 4.78 */
    --accent-muted:   #7E2A1F;   /* 强调的悬停/按下态          对 bg 5.62 */
}
```

> **令牌表硬规矩**：每个颜色令牌旁必须标注其对背景的**实测对比度**。
> 理由：旧令牌表只有色值没有比值，于是「浅底深字还是深底浅字」全靠人记——
> 这直接导致了 W1259 审查出的 112 处 SVG 文字对比度不足（最差 1.1:1）。
> 把比值写进令牌表本身，就是最便宜的防线。

### 2.1b 数据序列（8 槽有序 · 色盲安全）

```css
:root {
    --series-1: #C0392B;   /* 朱砂 对背景 4.78:1 · 第一序列 = 强调色 */
    --series-2: #40619E;   /* 靛   对背景 5.4:1  */
    --series-3: #8E7D62;   /* 赭   对背景 3.51:1 */
    --series-4: #3A473A;   /* 苔   对背景 8.62:1 */
    --series-5: #6B665E;   /* 淡墨 对背景 5.01:1 */
    --series-6: #472A4C;   /* 紫檀 对背景 10.84:1 */
    --series-7: #678A93;   /* 青灰 对背景 3.28:1 */
    --series-8: #6D4E65;   /* 陶   对背景 6.31:1 */
}
```

暗色态为**独立取值**（非亮色反色）：朱砂 #E0604F / 靛 #669EAA / 赭 #C1BE8B / 苔 #879B85 /
青灰 #76749E / 陶 #AF5B5E / 雾青 #92B7B0 / 紫檀 #8E7782（定义见 site/tokens.css 暗色组）。

**色盲可辨性是硬约束**：8 槽的两两配对在 Machado 2009 两型矩阵（deuter / protan）下
最小 CIEDE2000 ΔE 必须 ≥ 10（门槛即第 29 槽的既有阈值）。
实测亮色组 min ΔE = **12.03**、暗色组 = **11.04**；
暗色组另须每槽亮度 ≥ 0.17（第 56 槽暗色态判据把亮度 < 0.16 的形状判为不可见）。

> 旧令牌 `--chart-1..6` 与 `--accent-2..4` **已就地重定向**到本层（不追加第二套声明，
> 以免同主题重名产生 `_override_2` 键并击穿门禁第 5 项「暗色计数」）。
> 页面**只消费不重定义**——若页面需新的语义名，在 `tokens.css` 定义后使用。

### 2.1c 旧令牌 → 新语义层映射（消费侧收敛）

| 旧令牌 | 新语义层 | 说明 |
|:---|:---|:---|
| `--bg` | `--surface-canvas` | 页面底 |
| `--paper` | `--surface-raised` | 卡片面 |
| `--paper-warm` | `--surface-sunken` | 注条/徽带底 |
| `--ink` | `--text-primary` | 主文本 |
| `--ink-soft` | `--text-secondary` | 次级文本 |
| `--ink-faint` | `--text-tertiary` | 三级文本/轴标签 |
| `--line` | `--border-subtle` | 分隔线 |
| `--accent` | `--accent-primary` | 朱砂强调 |
| `--accent-deep` | `--accent-muted` | 强调深档 |
| `--shadow` / `--shadow-lift` / `--elev-0..2` | `none` | 纯平面化（禁拟物） |
| `--elev-3` / `--elev-4` | 弱投影 | **仅浮层**用（弹窗/tooltip 与背景区分） |
| `--font-mono` | `--font-data`（无衬线） | 数据位去等宽（禁科技感） |
| `--font-code` | 等宽（新增） | **仅**代码与引文原文（等宽是语义需要） |

> 暗色态为**独立取值**而非亮色反色（规范原则②）：暗色块自带一套表面/文本/序列值，
> 与亮色同值即为反色实现 ⇒ 属缺陷。判定标准见规范 §1.1 原则②。

### 2.2 扩展 Token（v0.9.1 Name That UI 迁移新增）

> **令牌归属说明（W1105 审计订正）**：本节所列 15 个扩展令牌**不在 `site/tokens.css`** 中——
> 它们是**页面私有变量**（各仅在 1 个页面内联声明），因此**不受单一事实源约束**，
> 令牌对账门禁（`check_design_doc_drift.py`）以「页面本地声明白名单」放行 ⇒
> **本节不构成「已定义在公共令牌源」的承诺**。
>
> 现役消费面实测（site/ 全量 `var()` 引用）：`--badge-*` 8 个各 2 页 · `--cross-table-*` 2 个各 3 页 ·
> `--focus-ring-clear` 2 页；**`--focus-ring-accent` 与 `--focus-ring-accent-soft` 在 site/ 页面零消费**
> （仅本文件下方的示例代码段引用）⇒ 二者为**死令牌**，建议后续迁入 `tokens.css` 或连同示例一并移除。
>
> 消费面实测命令与逐项数字见 设计文件审查报告-2026-11-02（W1542 瘦身移出·git 历史可恢复）。

```css
:root {
    /* badge tokens */
    --badge-a-l-bg: rgba(90, 122, 58, 0.12);
    --badge-a-l-border: rgba(90, 122, 58, 0.25);
    --badge-m-u-bg: rgba(58, 107, 140, 0.12);
    --badge-m-u-border: rgba(58, 107, 140, 0.25);
    --badge-v-ah-bg: rgba(122, 82, 48, 0.12);
    --badge-v-ah-border: rgba(122, 82, 48, 0.25);
    --badge-q-plus-bg: rgba(200, 70, 58, 0.10);
    --badge-q-plus-border: rgba(200, 70, 58, 0.22);
    --badge-q-plusplus-bg: rgba(233, 184, 133, 0.18);
    --badge-q-plusplus-border: rgba(233, 184, 133, 0.35);

    /* focus ring tokens */
    --focus-ring-accent: rgba(200, 70, 58, 0.25);
    --focus-ring-accent-soft: rgba(233, 184, 133, 0.20);
    --focus-ring-clear: rgba(233, 184, 133, 0.35);

    /* table tokens */
    --cross-table-header-bg: #f5e9d4;
    --cross-table-highlight-bg: #fde8e6;
}
```

> 规则：新增组件必须先定义 token，再写样式；禁止在 CSS 中直接使用裸十六进制 / rgba（除 token 定义本身）。

### 2.3 色彩使用映射

| 元素 | Token | 说明 |
|:---|:---|:---|
| 页面背景 | `--bg` | 全局 |
| 卡片背景 | `--paper` | section、kpi-card、empty-state |
| 主标题 | `--ink` | h1-h3、value |
| 正文/描述 | `--ink-soft` | desc、subtitle |
| 主强调 | `--accent` | section-title 下划线、active tab、highlight |
| hover 边框 | `--accent-soft` | kpi-card:hover、tab:hover |
| 分类 A-L | `--accent-4` | badge-a-l |
| 分类 M-U | `--accent-2` | badge-m-u |
| 分类 V-AH | `--accent-3` | badge-v-ah |
| 分类 Q+ | `--accent` | badge-q-plus |
| 分类 Q++ | `--accent-3` / `--accent-soft` | badge-q-plusplus |

### 2.4 字体

```css
font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", serif;
```

- 标题与正文统一使用宋体/衬线体，营造书卷气。
- 标签、徽章、数据标签使用 `JetBrains Mono` 等宽字体：`font-family: "JetBrains Mono", monospace;`。
- 字号阶梯：
  - Hero 标题：`2.2rem`
  - Section 标题：`1.3rem`
  - KPI value：`2rem`
  - 正文/描述：`0.85rem - 0.95rem`
  - 标签/徽章：`0.68rem - 0.82rem`

### 2.5 间距与圆角

| 元素 | 圆角 | 内边距 | 外边距 |
|:---|:---|:---|:---|
| Section | `8px` | `28px` | `0 0 24px 0` |
| KPI card | `8px` | `20px` | — |
| Filter tab | `20px`（pill） | `6px 14px` | — |
| Search input | `20px`（pill） | `7px 34px 7px 36px` | — |
| Category badge | `10px` | `2px 8px` | `0 0 0 8px` |
| Empty state | `8px` | `44px 24px` | — |
| Table wrapper | `6px` | — | `12px 0 0 0` |

### 2.6 品牌图标（favicon · W1137）

- **单一事实源**：`site/static/icons/`（与 PWA manifest 同源）——SVG 用 `logo-mark-light.svg`（墨线山势 + 朱砂日点），PNG/apple-touch 用 `icon-192.png`；**禁止另造第二品牌标记**。
- 全站 857 页 `<head>` 统一注入三行（深度感知相对路径）：

```html
<link rel="icon" type="image/png" sizes="192x192" href=".../static/icons/icon-192.png">
<link rel="icon" type="image/svg+xml" href=".../static/icons/logo-mark-light.svg">
<link rel="apple-touch-icon" href=".../static/icons/icon-192.png">
```

- 新增页面（含模板壳 `_template.html`）必须携带这三行；页脚批次链访客可见面只允许 W 号短令牌（W1137 R-02 根修·批次描述权威载体为 CHANGELOG）。

---

## 3. 布局

### 3.1 容器

```css
.container {
    max-width: 1200px;
    margin: -30px auto 60px;
    padding: 0 24px;
    position: relative;
    z-index: 2;
}
```

- 最大宽度 1200px，居中。
- 负上边距 `-30px` 让内容区稍微叠入 hero，形成层次感。

### 3.2 KPI 网格

```css
.kpi-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
    margin-bottom: 32px;
}
```

- 自适应列，最小 240px。
- 与 chart-row（`minmax(280px, 1fr)`）区分。

### 3.3 Hero

```css
.hero {
    position: relative;
    overflow: hidden;
    background: #221D16;                    /* 玄墨纯色（W334 弃三色渐变） */
    background-image: url('static/images/ink-mountains-hero.webp');
    background-size: cover;
    background-position: center 70%;
    background-blend-mode: soft-light;
    color: var(--dark-text);
    padding: clamp(44px, 7vw, 72px) clamp(20px, 5vw, 80px);
}
```

- 玄墨纯色底 + 水墨山形背景图（soft-light 叠加），**无三色渐变、无径向光晕**（W1261 去装饰层）。
- W1319：`.hero` 合并为 system.css 单处定义（原 tokens 覆写层与 system 基础层两份已并入实测值）；`::after` 光晕层已清零 → 规则删除，页面私有 `::after`（55 页自建渐变）不受影响。

---

## 4. 组件

### 4.1 Filter Tab（分类过滤标签）

```html
<div class="filter-tabs" role="group" aria-label="专题分类筛选">
    <button class="filter-tab active" data-category="all" aria-pressed="true">全部 34</button>
    <button class="filter-tab" data-category="a-l" aria-pressed="false">A-L 基础 7</button>
    <!-- ... -->
</div>
```

```css
.filter-tab {
    padding: 6px 14px;
    border: 1px solid var(--line);
    border-radius: 20px;
    background: var(--paper);
    color: var(--ink-soft);
    font-size: 0.82rem;
    cursor: pointer;
    transition: all 0.2s;
    font-family: "JetBrains Mono", monospace;
}
.filter-tab:hover { border-color: var(--accent-soft); color: var(--accent); }
.filter-tab.active { background: var(--accent); color: #fff8ec; border-color: var(--accent); }
.filter-tab:focus-visible { outline: none; box-shadow: 0 0 0 3px var(--focus-ring-accent); }
```

- 形状：pill（大圆角）。
- 状态：default / hover / active / focus-visible。
- 计数：由 JS 动态更新，格式为「标签 数量」。
- A11y：`role="group"`、`aria-label`、`aria-pressed` 必须存在。

### 4.2 Search Box（搜索框）

```html
<div class="search-box" id="search-box">
    <svg class="search-icon" ...><!-- 搜索图标 --></svg>
    <input type="search" id="topic-search" placeholder="搜索专题..." aria-controls="topic-grid" aria-label="搜索专题">
    <button class="clear-btn" id="clear-search" type="button" aria-label="清除搜索">×</button>
</div>
```

```css
.search-box input {
    padding: 7px 34px 7px 36px;
    border: 1px solid var(--line);
    border-radius: 20px;
    background: var(--paper);
    color: var(--ink);
    width: 240px;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.search-box input:focus,
.search-box input:focus-visible {
    outline: none;
    border-color: var(--accent-soft);
    box-shadow: 0 0 0 3px var(--focus-ring-accent-soft);
}
.search-box .clear-btn {
    position: absolute;
    right: 6px;
    top: 50%;
    transform: translateY(-50%);
    /* 仅在输入有值时显示：.search-box.has-value .clear-btn { display: flex; } */
}
.search-box input::-webkit-search-decoration,
.search-box input::-webkit-search-cancel-button,
.search-box input::-webkit-search-results-button,
.search-box input::-webkit-search-results-decoration {
    display: none;
}
```

- 图标：左侧 SVG，颜色 `--ink-soft`，`pointer-events: none`。
- 清除按钮：右侧圆形按钮，输入有值时显示。
- Debounce：150ms，避免输入时频繁重排。
- 原生 WebKit 搜索控件必须隐藏，防止与自定义清除按钮冲突。
- A11y：`aria-controls`、`aria-label`。

### 4.3 Category Badge（分类徽章）

```html
<span class="category-badge badge-a-l">A-L</span>
```

```css
.category-badge {
    display: inline-block;
    font-size: 0.68rem;
    padding: 2px 8px;
    border-radius: 10px;
    margin-left: 8px;
    letter-spacing: 0.05em;
    font-family: "JetBrains Mono", monospace;
    vertical-align: middle;
}
.badge-a-l { background: var(--badge-a-l-bg); color: var(--accent-4); border: 1px solid var(--badge-a-l-border); }
.badge-m-u { background: var(--badge-m-u-bg); color: var(--accent-2); border: 1px solid var(--badge-m-u-border); }
.badge-v-ah { background: var(--badge-v-ah-bg); color: var(--accent-3); border: 1px solid var(--badge-v-ah-border); }
.badge-q-plus { background: var(--badge-q-plus-bg); color: var(--accent); border: 1px solid var(--badge-q-plus-border); }
.badge-q-plusplus { background: var(--badge-q-plusplus-bg); color: var(--accent-3); border: 1px solid var(--badge-q-plusplus-border); }
```

- 徽章颜色必须来自 token，禁止硬编码。
- 与 filter-tab 的分类一一对应。

### 4.4 Empty State（空状态）

```html
<div class="empty-state hidden" id="topic-empty">
    未找到与「<span class="empty-query"></span>」相关的专题。
</div>
```

```css
.empty-state {
    grid-column: 1 / -1;
    text-align: center;
    padding: 44px 24px;
    color: var(--ink-soft);
    font-size: 0.95rem;
    border: 1px dashed var(--line);
    border-radius: 8px;
    background: var(--paper);
}
.empty-state.hidden { display: none; }
.empty-state .empty-query { color: var(--accent); font-weight: 600; }
```

- 必须跨整行（`grid-column: 1 / -1`）。
- 默认隐藏，无匹配结果时显示。
- 查询词高亮使用 `--accent`。

### 4.5 KPI Card

```html
<a class="kpi-card" href="data/xxx.html">
    <div class="label">分类名 <span class="category-badge badge-a-l">A-L</span></div>
    <div class="value">38</div>
    <div class="desc">描述文字</div>
    <div class="detail">补充信息</div>
</a>
```

```css
.kpi-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 20px;
    box-shadow: var(--shadow);
    text-decoration: none;
    color: inherit;
    display: block;
    transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(60, 40, 20, 0.12), 0 8px 24px rgba(60, 40, 20, 0.1);
    border-color: var(--accent-soft);
}
```

- 整卡可点击，使用 `<a>` 标签保持语义。
- Hover 时轻微上浮 + 阴影加深。
- `.label` 内可放徽章，使用 flex 对齐。

### 4.6 Section

```css
.section {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 28px;
    box-shadow: var(--shadow);
    margin-bottom: 24px;
}
.section-title {
    font-size: 1.3rem;
    margin-bottom: 6px;
    padding-bottom: 6px;
    border-bottom: 2px solid var(--accent);
    display: inline-block;
}
```

- Section 标题下方使用 `--accent` 2px 下划线作为视觉锚点。

### 4.7 Table Wrapper

```css
.table-wrapper {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    border: 1px solid var(--line);
    border-radius: 6px;
    margin-top: 12px;
}
.table-wrapper .cross-table {
    margin-top: 0;
    border: none;
    min-width: 480px;
}
.cross-table th {
    background: var(--cross-table-header-bg);
    color: var(--accent-3);
    font-weight: 600;
}
.cross-table td:first-child {
    background: var(--bg);
    font-weight: 600;
    text-align: left;
}
.cross-table .highlight {
    background: var(--cross-table-highlight-bg);
    color: var(--accent);
    font-weight: 600;
}
```

- 表格必须包裹在 `.table-wrapper` 中，确保移动端横向滚动。
- 表头使用 `--cross-table-header-bg`，高亮使用 `--cross-table-highlight-bg`。

### 4.8 Insight Box

```css
.insight-box {
    background: linear-gradient(135deg, #fff8ec 0%, #f5e9d4 100%);
    border-left: 4px solid var(--accent);
    padding: 20px 24px;
    border-radius: 4px;
    margin-top: 16px;
}
```

- 用于数据洞察/结论，左侧 4px 朱砂边框。

---

## 4B. 图表选型与数据契约（PD-1b · W654 入档）

> 本章为 §6 响应式的图表侧配套：每族一行五字段（数据形态约束 → 该图型 → 禁用条件 → 站内代表页 → 窄屏降级方案），共 10 族 50 格。
> 机判三件套：`python scripts/check_chart_data.py --spec-check DESIGN.md`（表体行 9·空单元格 0）；措辞↔实现错配由第 24 门禁 R3 拦截；窄屏形态声明由第 30 门禁 check_chart_degrade 校验（页面注释 `chart-degrade: 四值枚举`）。

| 数据形态约束 | 该图型 | 禁用条件 | 站内代表页 | 窄屏降级方案 |
|---|---|---|---|---|
| 分类型频次/计数对比（类别 ≤20·单值） | 柱/条形图（d3 rect+scaleBand） | 类别为连续数值区间时禁用（改面积/折线）；标签超 8 字横排禁用 | site/data/character-presence-timeline.html | degrade: stacked |
| 连续时序/有序维度趋势（≥2 序列） | 折线图（d3.line） | 无序类别维度禁用；单点数据禁用 | site/data/aesthetics.html | degrade: simplified |
| 占比构成（部分与整体·类别 ≤8） | 弧形图（d3.pie+d3.arc·含环形） | 类别 >8 禁用（改条形）；负值/零值占比禁用；多环嵌套禁用；**等分索引盘（`d3.pie().value(1)`）不适用本条，但禁以「占比 N%」措辞描述（R8）** | site/data/character-semantic-network.html | degrade: stacked |
| 多分类网络关系（节点 20-200·边有语义） | 力导向图（d3.forceSimulation）·分层+力混合（forceX/forceY 按类型锚定） | 节点 >200 禁用（改分层分页）；纯层级数据禁用（改树图）；**「>200」须渲染态判定**（静态解析 3/22 页失效且高估·见下方力导向族实测注） | site/data/character-dynamic-network.html | degrade: simplified |
| 多源汇聚-分发流量（左中右分层·无环路） | 桑基图（d3.sankey+插件脚本） | 环路数据禁用；节点 >60 禁用（窄屏不可读） | site/data/guanyin-six-roles-network.html | degrade: scroll-x |
| 时序强度叠加（连续量·需趋势强调） | 面积图（d3.area；**堆叠**用 d3.stack） | 多序列**半透明重叠** >2 层禁用（实测：α≥0.25 时第 3 层相邻色带 CIEDE2000 已 <10·W1361 合成实验）；**本条只管重叠（overlay），`d3.stack` 堆叠分段不适用** | site/data/cognitive-psychology.html | degrade: simplified |
| 层级包含关系 + 数值面积编码 | 矩形树图（d3.treemap） | 层级 >3 层禁用（标签放不下）；要求精确数值对比禁用 | site/data/aesthetics.html | degrade: scroll-x |
| 双向成对关系矩阵（实体 × 实体对称流量） | 和弦图（d3.chord） | 实体 >30 禁用（弧重叠）；非对称关系禁用 | site/data/four-heavenly-kings-artifacts.html | degrade: scroll-x |
| 三维场景 / 高密度边渲染（性能兜底） | 画布 / 3D（canvas 2D + THREE.WebGL） | WebGL 不可用必须回退（三页先例）；无交互需求禁用（改 SVG） | site/data/character-relationship-3d.html | degrade: simplified |
| 多实体 × 多维度同构评分（维度 ≤8·单图实体 ≤3） | 雷达图（自绘 polygon + 径向刻度） | 维度 >8 禁用（改热力矩阵·相邻轴不可分辨）；单图系列 >3 禁用（改「单选实体雷达 + 全量排序点图」）；多数轴取值齐平禁用（常量轴无信息）；无精确比较需求禁用（改点图/表） | site/data/language-style-radar.html | degrade: simplified |

> **雷达族辖区（W1350）**：R5（雷达规模）判据同时覆盖 `site/en/` 镜像页——EN 页与 ZH 同受「维度 ≤8 / 单图实体 ≤3」约束；R4（族注册）仍限 `site/data/`（选型章登记对象是中文数据图表页）。

> **力导向族实测基线（W1354 · A-1 取证）**：22 个命中 `d3.forceSimulation` / `THREE.` / `d3.geo*` 签名的页面逐页实测——节点最多 **35**（character-dynamic-network）· 边最多 **131**（relationships）· **0 页触及 >200 阈值**（余量 5.7 倍）⇒ 该禁用条件为**前瞻性条款**，现役无存量超限页、**不设基线冻结文件**；**且不立 R6 门禁**（W1355 决策：无超限页时新增一条恒不触发的红线，只增维护面与误判风险，阈值余量已在本注留证）。**受控出口（W1357）**：若未来出现 >200 节点的页面，出口为 **Canvas 2D + 分页/聚合**（先例 `site/data/perf-canvas-rendering.html` 已跑通离屏缓冲），**不得砍数据**；出口不预先立判据，按首批实际出现时再定阈值与降级声明。**判定口径**：`>200` 须以**渲染态**实测为准——① 静态数组字面量解析在 **3/22 页失效**（relationships / monster-female-network / intertextuality-network 的 node/link 由运行时构造，无字面数组）；② 同一静态解析会把注释与正则里的方括号当成数组跨度而**高估**（relationships 静态算 40 节点/383 边·渲染实测 23/131）。故**禁以静态解析结果判红**。

> **三族声明位与降级耦合（W1358）**：力导向 / 地图 / 3D 三类图元现在各有页级声明位——`<!-- chart-force-meta: family=force -->`（38 页）、`<!-- chart-map-meta: projection=geo|schematic basemap=self -->`（6 页）、`<!-- chart-3d-meta: … -->`（3 页）。第 30 门禁增「族 ↔ 降级档耦合」：**这三族页面的 `chart-degrade` 不得为 `n/a`**（n/a＝本页无需降级，对它们即假声明）；`stacked` / `scroll-x` / `simplified` 均为真降级方案，放行。**力导向声明位只标族不标节点数**——静态解析与渲染态两次实测都无法稳定复算同页节点/边数（同一页出现 27/23/41 三值），按铁律 15 不写迎合判据的数字；待口径稳定后再补计数字段。

> **弧形/面积规模实测（W1354 取证 · W1355 结论订正）**：
> ① **弧形「类别 ≤8」**：21 页渲染态实测，多数 ≤8；`chart-design` 12 等分日晷与 **karma-reincarnation `chart-karma-pie` 10 类**同为 `d3.pie().value(1)` 的**等分索引盘**（每类恰 1 例）⇒ **不属占比构成·不适用本条**。W1354 曾判其为「类别超限违规」属**误判**——真正的缺陷在文案（以「占比 10%」描述等分排布）；W1355 已订正文案为「等分索引·非占比构成」并立 **R8 判据**（等分盘禁称「占比 N%」）。
> ② **面积「多序列重叠」**：13 页渲染态实测；`four-dimensional-research-network` 的 `timeline-svg` 用 `d3.stack()` + `stackOffsetNone` ⇒ **真堆叠**（分段互不重叠）⇒ **不属本条**。W1354 判其「4 层违规」同为**误判**——本条禁用理由是**半透明重叠不可辨**，堆叠不涉及透明叠加。
> ⑤ **阈值由 3 收紧为 2（W1362 · 依 W1361 实测）**：以本站 8 槽序列色 + 底色 `#F5F0E4` + 实测 `fill-opacity` 三档（0.15/0.25/0.35）做自底向上 alpha 合成并算相邻色带 CIEDE2000——**α=0.15 时第 2 层即跌破本站门槛 ΔE≥10（6.01→2.20）；α=0.25/0.35 时第 3 层跌破（10.61→4.23 / 15.64→6.92）** ⇒ 原「>3 层」**偏宽松**，实测可辨上限约 2 层，故本行禁用条件改为 **>2 层**。**代理指标限制**：ΔE00 为常视计算（未做 Machado 色盲矩阵），且未计入图例/直接标注的补偿效应 ⇒ 该实验能证明「3 偏宽」，不能证明「2 最优」；若后续有真实 3 层叠加页出现，须先做人眼可辨实验再定夺。复算：`python tmpe/_w1361_threshold_exp.py`。
> ③ **判定口径（防再犯）**：弧形族先分辨 **占比构成（受类别 ≤8 约束）** 与 **等分索引盘（不受本条约束·受 R8 措辞约束）**；面积族先分辨 **overlay 半透明重叠（受本条约束）** 与 **stack 堆叠（`d3.stack` 出现即归 stack·不受约束）**。W1354 两条误判的共同根因是「未先分形态、直接按页级计数判红」——补任何族规模判据前必须先过分辨。
> ④ 口径提醒：以 `path` 弧线命令 `A` 计类别、以闭合填充路径计面积层，**会把桑基/雷达的多段路径误并入面积桶**（实测 karma 桑基被计 10 层）——复算时须按 svg id 区分，勿以页级合计下结论。

## 4A. 纸感轻立体体系（Phase E · W476 宪改）

> 本章为 Phase E 视觉高级感升级（W476–W483）的**宪法层**，2026-08-18 经用户确认三项前提：① 采纳「纸感轻立体」方向 ② 暗色模式纳入 E7 ③ 归档闸门冻结边界 E1。
> 与 §1-4 旧条文冲突时以本章为准（「0-2px 圆角」「无厚重阴影」为 v2 基线表述，v3 起演进）；**§5 动效契约不受本章影响**，微交互一律落在 §5 预算内。
> 令牌唯一事实源：`site/tokens.css` v3；组件实现：`site/system.css`；传播：`scripts/inline_css.py --force`。

### 4A.1 演进声明

- 方向：**平面克制 → 纸感轻立体**。气质对标「故宫数字馆藏的雅致 × Linear 的信息密度与工程精致」。
- 三不变：宣纸底（--bg）、墨骨（--ink 系）、朱砂单点强调（--accent 唯一彩色强调）。
- 三引入：系统性海拔层次（4A.2）、克制的渐变白名单（4A.3）、模块化排版节奏（4A.4）。
- 层次靠「三级纸色 + 海拔令牌」共同营造：底 --bg / 卡 --paper / 卡内嵌块 --paper-warm，不靠堆阴影。

### 4A.2 四级海拔体系（阴影令牌）

| 令牌 | 语义 | 使用场景 |
|:---|:---|:---|
| `--elev-0` | 无阴影，仅发丝线 | 静态内容块、表格 |
| `--elev-1` | 静止浮起（= 原 --shadow） | 卡片/section 默认态 |
| `--elev-2` | 交互浮起（= 原 --shadow-lift） | 卡片 hover、按钮 hover、active tab |
| `--elev-3` | 中层悬浮 | tooltip、dropdown、sticky 导航 |
| `--elev-4` | 高层遮罩 | modal、移动端抽屉 |

- 阴影色一律**墨色低 alpha**（rgba(35,32,26,·)），禁纯黑阴影。
- 交互语法：hover = 海拔升一级 + `translateY(-2px)` + 边框色档位上移，时长 `--dur-base`（250ms）。
- 页面禁止硬编码阴影值；旧条文中的 hover 阴影（如 kpi-card）逐步迁回令牌。

### 4A.3 渐变白名单（仅三处）

1. hero 背景：玄墨双色微渐变（#221D16 → #2A231A，明度差 ≤ 6%）+ 既有 radial 淡金高光保留。
2. 主按钮：朱砂微渐变（--accent → --accent-deep，垂直向，明度差 ≤ 5%）。
3. 骨架屏 shimmer（.chart-loading 呼吸骨架延续）。

其余位置**禁止渐变**；禁止大面积彩色渐变、霓虹光效——与宣纸气质冲突。

### 4A.4 排版阶梯（模块化字号）

- 比率 **1.25（大三度）**，令牌 `--text-step-0…--text-step-5`（1 / 1.25 / 1.5625 / 1.953 / 2.441 / 3.052rem）。
- 角色映射：step-0 正文 / step-1 小节标题 / step-2 section 标题 / step-3 页标题 / step-4-5 hero 与 KPI 大数字。
- hero 用 fluid：`--text-hero: clamp(1.75rem, 1.2rem + 2.5vw, 2.75rem)`。
- 行高令牌：`--leading-tight 1.3 / --leading-heading 1.4 / --leading-body 1.75`。
- 字体分工不变（标题宋 / 正文黑 / 数字等宽）；KPI 与表格数字统一 `font-variant-numeric: tabular-nums`。
- **现役口径（W1414 标注）**：`--text-step-0…5` 为**未启用的一代方案**——六令牌定义在 `site/tokens.css`，但全站消费位为 **0**（`system.css` 0 次、页面私有块 0 页、含 INLINED 副本毛计 0 次）。现役排版角色正本是 §4C 的 `--type-*` 九角色族：已启用 `--type-body`（body 基础正文）与 `--type-number`（kpi 组件）两角色，其余 7 个为预留。**新页排版一律取 `--type-*`，勿再引用 `--text-step-*`**；本节上文六档级数保留为设计意图存档，非现役契约。

### 4A.5 圆角与边框令牌

- `--radius-sm 2px / --radius-md 4px / --radius-lg 6px / --radius-xl 8px / --radius-pill 999px`；卡片默认 md，弹层 lg，pill 仅 tab/搜索/徽章，xl 为用户卡与内容块的次级档（W1415 依实测补登：全站 118 处 8px 属事实标准）。
- **真值口径（W1414 订正）**：圆角数值以 `site/tokens.css` 为唯一真值，本节与 `docs/00-导读/design.md`（导出脚本生成的令牌总表，勿手改）同步维持。旧文本曾写「md 6px / lg 10px」，与令牌差 2px / 4px，而全站 815 页按令牌渲染 ⇒ 文档是错方；该漂移长期静默存在，因第 5 槽 `check_design_doc_drift.py` 只判「覆盖 / 虚构 / 令牌名存在性」，不比对数值。新增或改动圆角档位须令牌、本节两处同改并重跑 `export_design_tokens.py`。
- `--border-hairline: 1px solid var(--line)`；`--border-accent: 1px solid var(--accent)`。

### 4A.6 断点系统

- **规范五档**：sm 640 / md 768 / lg 1024 / xl 1280 / 2xl 1536；最小验收视口 **375px**（对齐 Phase 3 W472）。xl 1280 与 2xl 1536 当前零页面使用，为预留档。
- **准入档（W1414 补登）**：`480px` 为手机档——全站 92 页在用，是事实标准，此前长期未登记；`520px` 属 §6.1 组件级历史口径（实测零使用），不再新增引用。
- CSS media query 不能读 var，上述数值即规范常量；页面内媒体查询统一取**规范五档 + 准入档 480**。
- **禁新增**：规范与准入档之外的取值不得新写。W1413 体检实测存量 13 处属待归并漂移（900 / 760 / 720 / 960 / 639 / 420），收敛路径见 全站设计一致性体检报告-2026-12-06 B 档（W1542 瘦身移出·git 历史可恢复）。
- ≤768px 顶部导航转抽屉（E5 落地）；图表降级策略见 Phase E 方案 E6。

### 4A.7 微交互清单（时长档取自 §5 契约）

| 组件 | 微交互 | 时长 |
|:---|:---|:---|
| 按钮 | hover 上浮 / active scale(0.98) / focus-visible 双层 ring | 150ms |
| 卡片 | elev-1→2 + 边框转朱砂档 | 250ms |
| 链接 | 下划线 background-size 展开 | 150ms |
| 导航 | active 指示条 transform 滑动；sticky 后 elev-3 | 250ms |
| 滚动显现 | IO + .reveal-in（fade + 8px 上移，一次性，RM 直达终态）——仅根页/section 级 | 500ms |

- **禁止清单**（门禁扫描）：bounce 弹跳、360° 旋转、持续循环背景动效、parallax。
- JS 微交互载体以 Phase 3 W471 motion.js 决策为准；CSS 微交互一律走 system.css 工具类。

### 4A.8 体积预算红线

- tokens.css 与 system.css 内联进现役 **637 页**（`inline_css.py --force` 实测 re-synced 637；另有 235 页以外链形态直引源文件——W1319 口径，W1105 时代为 330 页），**每 +1KB ≈ 全站 +637KB**。
- Phase E 预算：system ≤ +6KB（18.9→≤24.9KB）；每批以 `wc -c` 复核并写入批次记录。
- **tokens 预算（W851 上调 +2KB → +3KB）**：现役基线 20,799 B（W476 纸感层后实测）→ 上限 **23,799 B**。Phase E 原「tokens ≤ +2KB（5.7→≤7.7KB）」为 v3 前口径，W476 增层后未同步，已废止；v4 令牌增量（W851 落地 +2,240 B）按新预算验收（J4）。
- 超预算时砍微交互工具类，不砍色彩/海拔令牌；perf-budget html 分项 50KB 逐批复核。
- **口径（双轨·以净重判达标）**：源文件（`site/tokens.css` / `site/system.css`）保留完整注释与 W 号
  追溯，计**毛重**；`inline_css.py` 在传播为每页内联副本时剥离块注释（`strip_comments`），页内实际
  字节计**净重**。本预算的约束对象是「每页内联体积」（见上条 +225KB/KB），注释对渲染零贡献，
  故**达标判据以净重为准**——源文件可继续用注释承载设计决策，不为压数字牺牲可追溯性。
- **现役实测（W1319 重算）**：system 毛重 54,763 B / 剥注释净重 37,670 B / 压缩内联净重 30,257 B；tokens 毛重 44,781 B / 剥注释净重 27,747 B / 压缩内联净重 23,766 B；共享基线块**页内实测 54,067 B**（`check_capacity_budget._inline_css_split` 口径·容量 #2b 机制线 57,344 B·余量 3,277 B）。旧 W1105 值（system 29,353/23,541、tokens 23,039/16,245、单页块 39,323 B）为 39 KB 时代口径，已被 56 KB 机制线与 W1318 压缩链取代。

### 4A.9 间距刻度（密集区 2px 步进·W1418）

- **两段式刻度**：小值区（2–18px）按 **2px 步进**；大值区（20–96px）按 4px 步进。
- **命名分两类，序号不得重排**：
  - `--space-1…--space-12`（**序号命名**：2 / 4 / 8 / 12 / 20 / 24 / 32 / 40 / 48 / 64 / 80 / 96）——现役大盘，871 页在消费，**序号即契约**；
  - `--sp-<px>`（**值命名**，现役 19 档：`--sp-6 / --sp-10 / --sp-14 / --sp-16 / --sp-18` 密集区缺口 + `--sp-22 / --sp-26 / --sp-28 / --sp-30 / --sp-36 / --sp-44 / --sp-60 / --sp-72` 版面留白与节距 + `--sp-34 / --sp-38 / --sp-42 / --sp-50 / --sp-56 / --sp-90` 孤值补齐）——令牌名即像素值，插入新档永不重排，后续可机械迁移为唯一刻度。2 / 4 / 8 / 12 / 20 / 24 / 32 / 40 / 48 / 64 / 80 / 96 仍取 `--space-*`，不重复定义，避免同一数值出现第二个事实源。
- **为什么不是把 6 / 10 / 14 塞进 12 槽序号体系**：那必须重排序号，等于一次性改写 871 页的消费位；值命名是唯一零破坏的加法。
- **实测依据（W1415 体检·手写页 239 页）**：裸间距 px 分量 5,390 处 / 32 种取值，主力为 `14px(4502)` `10px(3587)` `6px(1844)` `16px(999)` `18px(943)`；4px 栅格符合率仅 **30.7%**——实际节奏是 2px 步进，与旧 12 档令牌系统性错位，故补档而非改值。
- **机器判据（W1423·R-2 已批准）**：第 12 槽已扩「间距裸值」判据——私有块内间距属性只允许令牌值 / 算式函数内流式留白 / 1–15px 微调 / 负值 / 0；**允许值从 `tokens.css` 现读**，加档即自动生效。此后「禁止新写裸 px 间距」由提交即拦的机器判据保障，不再只靠本节文字。
- **使用口径**：新页与新增组件取 `--sp-*` / `--space-*`，**禁止新写裸 px 间距**；存量裸值走「新页强制 + 存量冻结」的增量收敛，不做一次性清洗（理由见 全站设计一致性体检报告-2026-12-06 §六 C 档（W1542 瘦身移出·git 历史可恢复））。
- **W1422 归并结果（手写页 238 页）**：裸间距 px 分量 8,073 → 归并 **5,760 处（71%）** 到令牌（零视觉变化·同值替换），残留 **2,313 处**全部落在三类、均属有意保留：① **流式函数留白 1,841 处**（`clamp(min, vw, max)` / `min()` / `max()` / `calc()`——响应式留白随视口变化，与固定刻度不同范畴，且替入 var 会稀释可读性）；② **微调值 410 处**（`1px` 126 / `5px` 72 / `3px` 63 / `7px` 46 / `9px` 45 / `15px` 39 为主——边框补偿与光学配平，随字号与行高等比例变化，不属刻度）；③ **负值 62 处**（`margin: -Npx` 的负向拉动，令牌只定义正值）。
- **reader 生成器（636 页 · 占全站裸间距 73%）· W1419 已改模板**：`scripts/build_reader.py` 的 STYLE 内 26 个可映射 px 分量全部改为 `--sp-*` / `--space-*`（零视觉变化）；余下 **9 类版式呼吸特值**（28 导航下距 / 34 标题上距 / 26 小节下距 / 36 页脚上距 / 44 分块上距与空态 / 72 版尾底距 / 3·5·9 徽标垂直配平）**有意保留**，依据是它们随正文 17px × 行高 1.9 ≈ 32px 的垂直韵律派生、按 4px 栅格归并会破坏阅读版面，已在 STYLE 段首登记并写明理由。reader 侧裸间距由 14,614 → 7,630 处，其余全部是上述特值。
- **栅格口径订正**：tokens.css 旧注释称「8pt 栅格」，与实际取值（2 / 4 / 8 / 12 / 20…）不符——准确表述是**两段式步进**（小值 2px / 大值 4px），本节为准。

### 4C. v4 设计迁移（W826 起·阶段 1 令牌纯加法）

> 上游规格：界面视觉重设计细化规格 v4-2026-10-20（W826·五条用户裁决 + §4 令牌终稿 + §7 J1-J6 验收·W1542 瘦身移出·git 历史可恢复）。本节为规范侧落档，随迁移推进逐批更新。

**阶段 1（W851·令牌落地·纯加法）**：v4 令牌增量落进 `site/tokens.css`，现役页面视觉零变化。

- **落成时的状态（历史事实·保留）**：34 个新名 / 35 处定义（间距刻度 13 + 语义 gap 6 + 容器三档 3 + 栅格 2 + 排版角色 9 + `--accent-text` 浅暗各 1）。J1 机检（`scripts/j1_name_audit.py`）在**落成当批**验证：与现役名交集 0、页面内联抢先定义 0、全站 `var()` 引用 0。
- **撞名项显式 defer**：`--chart-1..6` 重述（`--chart-3` 改值命中 42 消费页）、`--accent-soft` 重述（332 消费页·同值空转）、暗色 `--accent` 改值、暗色 `--chart-3/5` 新增——按 J1「同名即语义改变 → 破坏纯加法」拆出，随迁移批逐页 proof 后再落。
- **视觉零变化证明（J2）**：`scripts/visual_regression_probe.py` 对 23 页（J2 采样 21 + 预支引用页 2）浅暗双主题、15s 地板等待 + DOM 静默收敛后采集 computed style 前后对拍，差异 0。
- **预支引用处置**：`journey-geo-semiotics` 中英两页曾以 `var(--space-N, 回退值)` 预支 v4 名（回退值与终稿刻度不一致·落地即改渲染）——W851 冻结为当前字面值（渲染零变化），令牌 adoption 随该页迁移批执行。
- **体积（J4）**：tokens.css 20,799 → 23,039 B（+2,240 B·§4A.8 预算同批上调为 +3KB）。
- **传播与 CSP（J3）**：落地后 `inline_css.py --force` 同步内联副本；CSP 只哈希内联 `<script>`（style-src 为 unsafe-inline），CSS 增量零漂移。
- **机器可读导出**：`docs/00-导读/design.md` 与 `scripts/output/design-tokens.json` 由 `export_design_tokens.py` 从 tokens.css 再生成（反篡改比对·落地同批同步）。

**阶段 2+（迁移批·每批 ≤10 页·W826 §6）**：根页与入口 8 页（B1）先行，随后 reader 与 data 分批；每批前后各采一次 J2 快照，消费新令牌的页面同时承载 defer 的改值项。

**现况口径（W1151 订正·含 W1144 补录）**：阶段 1 当批的「全站 `var()` 引用 0」是**落成时的历史事实**，
此后迁移批已逐步消费 v4 令牌 ⇒ 现役实测（源级消费位 + 组件覆盖面·位置级剔除内联副本后统计）：

| 令牌族 | 现役消费 | 状态 |
|---|---|---|
| `--space-*`（间距刻度 13） | **854** / 855 页 | 已大面积落地 |
| `--container-*`（容器三档 3） | **639** / 855 页 | 已落地 |
| `--gap-*`（语义 gap 6） | **3 页 12 位**（W1144·B1 三根页·别名等值） | 已启用 |
| `--type-*`（排版角色 9） | **`--type-number` × system.css kpi 组件实现（覆盖 ~230 kpi 组件页）+ dukou-engine 页内影子副本 2 位**（W1151·等值消费·J2 22 页双主题零差异）；**`--type-body` × body 基础正文**（W1152·语义消费 + 改值 1.75→1.80·J2 22 页逐属性对拍：line-height 16,554 处因子传递 + 4 处图表轴标签 1px 自适应重排为次生确定性效应、其余 31 属性零差异） | 两角色启用 |
| `--grid-*`（栅格 2） | **0** | **W1152 终裁：不迁移**——全站现役栅格均为语义 2/3/4 列（`repeat(2/3/4,1fr)`·无一处 `repeat(12,…)`/独立 gutter 位），v4 §5 十张组件卡亦无 grid 令牌位 ⇒ 强推 12 列栅格 = 高风险重构零收益；两令牌保留定义（供未来真需 12 列的新页），回归锁 `test_w1152_body_lh_alignment.py` 兼防 body/leading 分叉 |

⇒ **语义角色族已从 0 启动**（gap 3 页 / type 1 角色·grid 待裁定）⇒ 阶段 2+ 迁移批继续以语义角色族为主目标。
**W1151 根修与消费记录**：type 九定义值序「字重 族 字号/行高」经 `font: var()` 展开不合 shorthand 文法
（字号须在族前）⇒ IACVT 死令牌（浏览器实证：font 栈全回落默认值）——tokens.css 已订正为合法序
「字重 字号/行高 族」（四值语义零变化·订正时消费位 0 ⇒ 渲染零影响）；
消费形态 = `font: var(--type-number)` + `color`/`font-variant-numeric` 就地补位
（font shorthand 会重置 font-variant-numeric，探针实证）。**全站等值残余簇 0**（终态机扫）。
**登记的后续批范围（W1152 复盘后余量）**：① ~~body 行高 1.75→1.80~~ **已落地（W1152）**——body 语义消费
`--type-body`（font shorthand·重置的 style/variant 在 body 本为初始 normal）+ `--leading-body` 同批 1.75→1.80
对齐（孤儿刻度令牌留旧值 = 与正文行高分叉的地雷·防患于未然；页自有 `var(--leading-body)` 消费实测 0·
唯一消费位即 body）；② B1 masthead 自有排版（clamp 78px/900 等）与 v4 角色无等值位 ⇒ 不强迁（保留页面
个性·裁定记录）；③ ~~`--grid-columns` 栅格重构裁定~~ **已裁定（W1152）：不迁移**（见上表 grid 行）；
④ v4 余量 = 其余 7 个 type 角色在 B1/B2+ 页面的逐页消费（等值位机扫为准）+ en/reader 随传播自动跟随。
（实测口径与命令见 设计文件审查报告-2026-11-02 §二 C（W1542 瘦身移出·git 历史可恢复））

---

## 5. 动画与交互（墨韵动效规范 · W460-W463 固化）

> 本章为全站动效的**强制性契约**（源自墨韵体系 W460-W463 的实践收敛）。新页面开发、既有页面改造均须遵守；门禁以本章为审查口径。

### 5.1 时长预算（三档 + 白名单例外）

| 档位 | 预算 | 适用 |
|:---|:---|:---|
| 反馈 | ≤150ms | hover 指示条、按钮按压、tooltip 显隐 |
| 状态 | ≤250ms | 过滤切换、tab 激活、卡片过滤进入 |
| 入场 | ≤600ms | 图表标记入场、行 stagger、路径 draw-in |

**白名单例外**（仅此两处，新增须走规范变更）：
- hero 区强调动效：600ms
- KPI count-up：900ms（`easeOutExpo`·`1 - 2^(-10t)`）
- 一次性叙事演出（W674 登记·criticism-history 解剖剧场）：`wordFloat 5s / bladeCut 6s / crackOpen 6s`——`animation … 1` 播放一次后停在终态，非循环/交互反馈动效；配「重演」按钮（点击重置 `animation` 强制 reflow 后恢复）与 reduced-motion 专项豁免（`animation: none` 回基础可见态）。

全站硬指标：`d3 .duration(N)` 数字形态 N ≤ 600（路径 draw-in 的 3000/1800/1500 旧值已全部归一，见 W462）；`.transition()` 裸调用必须显式 `.duration()`。

### 5.2 缓动令牌（tokens.css 单一事实源）

```css
--dur-fast: 150ms;   --dur-base: 250ms;   --dur-slow: 500ms;
--ease-out-quart;    --ease-out-expo;     --ease-in-out-soft;
--shadow-lift;       /* 卡片浮起阴影 */
```

禁止裸 `ease`/`linear` 新增使用；D3 侧统一 `d3.easeCubicOut`（入场）/`d3.easeCubicInOut`（状态）。

### 5.3 reduced-motion 双守卫（强制）

D3 transition **不受** CSS `prefers-reduced-motion` 全局覆写控制，必须 JS 侧显式短路：

- **调用点级**（默认）：`.duration(MOYUN_RM?0:N)` / `.delay(MOYUN_RM?0:N)`，页面首个含 transition 的内联块顶部注入 `var MOYUN_RM` 守卫（matchMedia 检测 + try/catch fail-open）。
- **prototype 级**（表达式形态页专用）：`.duration(DUR)`/`.delay(i*80)` 等变量/表达式调用点正则不可达时，patch `d3.transition.prototype.duration/delay` 归零（W462 实测有效·try/catch fail-open）。

CSS 侧动效由 system.css 全局 `@media (prefers-reduced-motion: reduce)` 覆写兜底。

### 5.4 Tooltip 契约（全站统一）

- **类名**：`.chart-tooltip`（system.css 定义：宣纸底 `var(--paper)` + 发丝边 + `--shadow-lift` + 250ms opacity 过渡）。**禁止**页面私有 `.tooltip{}` 盒样式块。
- **显隐**：`.classed('visible', true/false)` 切换（CSS `.visible{opacity:1}`）。禁止 `transition().style('opacity', 0.9x)` 动态显隐。
- **静态 div 形态**：`<div class="chart-tooltip" id="xxx">`（id 保留·JS 查询不变）；派生选择器（`.tip-title`/`.tip-row`/`.tip-meta`/`strong`）挂 `.chart-tooltip` 作用域。
- **配色映射**：tooltip 内文字一律宣纸底语义色——强调 `var(--accent)`（朱砂）、正文 `var(--ink)`、次要 `var(--ink-soft)`/`var(--ink-faint)`。禁止暗底金/奶油色（#e9b885/#f4d4b2/#d9cdb8 等·W461/W462 已全量重映射）。
- **移动/钳制**：跟随 mousemove，`left/top` 需视口钳制防溢出。

### 5.5 KPI count-up 契约

- 触发：IntersectionObserver threshold 0.5，触发一次即 unobserve。
- 动画：900ms easeOutExpo，千分位 `toLocaleString('zh-CN')`，**终值精确还原原文**。
- 过滤：仅纯数字/千分位（`/^[\d,]+$/`）；浮点、文本型 value（如人名）跳过。
- 时序：KPI 元素在 `await loadData()` 之后创建的，count-up 须轮询等待（100ms×50·上限 5s）。
- **fail-open 铁律**：HTML 内已含终值文本；reduced-motion / IO 不可用 / 任何异常时保持终值静态显示。

### 5.6 表格动效（opt-in）

- 行 hover：暖纸底 + 左缘 2px 朱砂指示条（inset box-shadow）——全局默认。
- 行入场 stagger：`.table-anim` opt-in 类（`--row-i` 驱动·第 12 行起 220ms 封顶·纯 CSS animation 终态可见）。
- 长表 sticky：`.table-wrap--sticky`（行数 > 30 启用·thead sticky 65vh）。

### 5.7 fetch loading 态（.chart-loading）

fetch 主导页（无 EMBEDDED 同步回退）在数据到达前于图表区显示骨架：

- 类：`.chart-loading`（system.css：呼吸底块·纯 CSS animation·RM 下停帧可见）。
- 移除时机：数据 render 前 `remove()`；fetch 失败且无回退时替换为错误提示（不永久骨架）。
- fail-open：EMBEDDED 同步渲染页（全站绝大多数）**不接**此类——无空白等待期，接入反而引入闪烁（W461 边际收益评估结论）。

### 5.8 动画性能红线

- 只动 `transform` / `opacity`；禁止布局属性（width/height/top/left）参与动画。
- `will-change` 仅在必要元素上设置，动画结束移除。
- forceSimulation 页禁入场 stagger（与 force tick 冲突）；resize 重渲染直达终态不重播（ANIMATE 首帧门控）。
- 批量改动后必跑：`generate_csp.py`（改内联脚本）+ `check_structure.py`（改 CSS）+ duration ≤600 扫描。

### 5.9 卡片过滤动画（保留：dashboard 老契约）

```css
.kpi-card.filter-enter {
    animation: cardFadeIn 0.25s ease;
}
@keyframes cardFadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}
```

- 过滤后重新进入视口的卡片播放淡入动画。
- 隐藏卡片使用 `.hidden { display: none; }`，不参与动画。

---

## 6. 响应式

### 6.1 断点

```css
@media (max-width: 768px) { /* 平板/手机 */ }
@media (max-width: 520px) { /* 窄屏手机 */ }
```

### 6.2 Dashboard 过滤栏

```css
@media (max-width: 768px) {
    .filter-bar { flex-direction: column; align-items: stretch; }
    .search-box { margin-left: 0; width: 100%; }
    .search-box input { width: 100%; }
}
```

- 768px 以下：过滤标签与搜索框垂直堆叠，搜索框占满宽度。
- 520px 以下：保持垂直堆叠，注意搜索框左侧图标与右侧清除按钮不要遮挡文字（input padding 需保留）。

### 6.3 KPI 网格

- 默认 `minmax(240px, 1fr)`，窄屏自动变为单列，无需额外媒体查询。

### 6.4 表格

- 所有表格必须包裹 `.table-wrapper`。
- 移动端通过横向滚动查看完整表格，禁止压缩列宽导致文字换行混乱。

### 6.5 浏览器支持矩阵（W1562 裁决·盲点审计 B1 显性化）

- **支持目标**：近两年 evergreen 版本的 Chrome / Edge / Firefox / Safari（桌面）与 iOS Safari / Android Chromium（移动）。
- **不支持**：IE 全版本、Legacy Edge、国产壳浏览器的历史兼容视图。
- **自动化覆盖**：Playwright chromium 单核（E2E / 图表探针 / 截图审查）；firefox 与 webkit **未自动化（显式豁免，非支持承诺）**——CSS/JS 仅使用基线广泛可用特性，不按 UA 分叉。

---

## 7. 无障碍（a11y）

### 7.1 焦点

- 所有可交互元素必须有可见焦点环。
- 使用 `:focus-visible` 而非 `:focus`，避免鼠标点击时显示焦点环。
- 焦点环颜色来自 token：`--focus-ring-accent`、`--focus-ring-accent-soft`、`--focus-ring-clear`。

### 7.2 ARIA

| 元素 | 属性 |
|:---|:---|
| filter-tabs 容器 | `role="group"`、`aria-label="专题分类筛选"` |
| filter-tab | `aria-pressed="true/false"` |
| search input | `aria-controls="topic-grid"`、`aria-label="搜索专题"` |
| clear button | `aria-label="清除搜索"`、`type="button"` |
| empty state | `aria-live="polite"`（动态更新时屏幕阅读器播报） |
| div 按钮 | `role="button"`、`tabindex="0"`、Enter/Space 键盘处理 |

### 7.3 屏幕阅读器

- 徽章使用 `<span>`，不单独作为交互元素。
- 过滤结果变化时，通过 `aria-live="polite"` 告知用户当前结果数量。

### 7.4 色彩对比

- `--ink` (#2c2418) 在 `--paper` (#ffffff) 上对比度充足。
- `--accent` (#c8463a) 在 `--bg` (#faf7f2) 上用于小面积强调，避免作为大段背景。

---

## 8. 代码约定

### 8.1 F6 页面骨架（可视化页）

```text
fetchJson → loadData → main → renderXxx × N → window.__lastData cache → resize debounce 250ms → main() direct call
```

- 所有数据可视化页必须遵循此骨架，保证一致性。

### 8.2 数据回退

```javascript
function fetchJson(path, fallbackKey) {
    return fetch(path)
        .then(r => r.json())
        .catch(() => window.EMBEDDED_DATA[fallbackKey]);
}
```

- 支持 `file://` 协议直接打开，无外部 JSON 依赖。

### 8.3 XSS 预防

- 用户生成内容必须使用 D3 `.text()` 或 DOM `textContent`。
- `.html()` 仅用于开发者信任的 `EMBEDDED_DATA`。

### 8.4 空数据保护

```javascript
if (!data || data.length === 0) {
    container.append("div").text("暂无数据").attr("class", "empty-state");
    return;
}
```

---

## 9. 新增组件流程

1. **提取模式**：参考 Name That UI 等站点，提炼可复用模式。
2. **定义 token**：在 `:root` 中新增语义化 token（如 `--badge-x-bg`）。
3. **编写组件**：使用 token，遵循间距/圆角/动画规范。
4. **补充 a11y**：添加必要 ARIA 属性和 `:focus-visible`。
5. **响应式测试**：在 768px、520px、1920px 下检查布局。
6. **DRL 审查**：跑 deep review loop，确保无 P0/P1。
7. **更新 DESIGN.md**：把新组件加入本文档。
8. **同步影响面**：CHANGELOG / file-index / README / STRUCTURE / 项目说明 / project_memory。

---

## 10. 禁忌清单

- ❌ 禁止在 CSS 中直接使用裸色值（token 定义除外）。
- ❌ **禁止渐变光晕 / 发光 / 霓虹**（W1261）——hero `::after` 径向光晕已移除，装饰层不承载信息。
- ❌ **禁止卡片阴影与拟物抬升**（W1261）——层级用 1px 边 + 留白表达；`--elev-0..2` 一律 `none`，
  仅浮层（弹窗 / tooltip）保留 `--elev-3/4` 弱投影以与背景区分。
- ❌ **禁止等宽字体用于数据位**（W1261）——数据/轴标签/表格数字用 `--font-data`（无衬线）；
  等宽（`--font-code`）**仅**用于代码与引文原文。
- ❌ **禁止图标用 `transform=` 缩放凑栅格**（W1261）——坐标直接对齐 24×24 栅格，
  视觉边距 ≥ 2px（实测下限 2.42px），重心偏移 ≤ 1.2px（实测上限 0.95px）。
- ❌ **禁止多色强调**（W1261）——朱砂 `--accent-primary` 是全站唯一彩色强调，其余一律灰阶
  （数据序列 `--series-1..8` 是有序灰阶递降，第一槽 = 朱砂）。
- ❌ 禁止 filter-tab 使用 `data-count` 静态属性，计数必须由 JS 动态生成。
- ❌ 禁止搜索框显示浏览器原生清除按钮（必须用 CSS 隐藏 WebKit 搜索装饰）。
- ❌ 禁止表格直接放在 section 中而不包裹 `.table-wrapper`。
- ❌ 禁止 div 伪按钮无 `role`、`tabindex`、键盘事件。
- ❌ 禁止在 D3 `.style(name, value)` 中传函数，使用 `.each()` 模式处理条件样式。
- ❌ 禁止新增可视化页脱离 F6 骨架。

---

## 11. 相关文件

- [site/dashboard.html](site/dashboard.html) — Name That UI 组件落地实例
- [site/data/cross-time-danmaku.html](site/data/cross-time-danmaku.html) — v0.9.1 创意升级（星图/弹幕/地图）
- [CHANGELOG.md](CHANGELOG.md) — W010 / W010.1 变更记录
- scripts/output/file-index.md（file-index 已于 W1521 退役·反向检索用 git log） — 反向索引
- project_memory.md（Trae memory 项目级设计约定补充，路径见本地 memory 目录）

---

## 12. 品牌识别系统（新中式 · 2026-12-26）

> 品牌层规范；细则与资产见 `modernization/brand/README.md`（本地工作稿·按 2026-12-26 裁决仅本地保留、未入库，git 历史与本地目录可查）。
> 执行层（token / 组件 / 动效 / 无障碍）仍以 §1–§11 为准；本章不推翻既有「宣纸刻本」符号，
> 只把它从「风格描述」升级为「品牌系统」。

### 12.1 品牌名与定位

- **品牌名：取经录**（唯一；页眉 / 字标 / OG / 图标 / favicon 一律用它）；副标「详解西游记 · 一百回数字人文」。
- 基调：**新中式**——现代平面秩序（栅格 / 留白 / 无衬线正文）+ 中式符号抽象化（纸色·墨·朱砂 / 印 / 界行 / 回目 / 圈点批注）。
  不做复古刻本（纸纹 / 线装 / 拟物），不做国潮流行（金边 / 祥云 / 飞檐 / 宫墙红）。
- `MOYUN_RM` 仅作历史动效契约前缀保留在代码，不再作品牌露出。

### 12.2 品牌三锚点

| 锚点 | 定义 | 出现位置 |
|---|---|---|
| 印 Seal | 朱砂方印 + 纸色内框线 + 宋体单字「取」 | 页眉左、favicon、PWA 图标、OG 左上、图表角批点 |
| 字 Type | 宋体标题（Noto Serif SC）/ 无衬线正文与数据（Noto Sans SC）/ 等宽仅代码与引文（JetBrains Mono） | 全站 |
| 线 Rule | 1px 界行线（`#DCD3BF`）+ 大留白（计白当黑，留白 ≥ 1/3） | 版面边界与图表 |

### 12.3 品牌色（沿用既有 token）

- 宣纸 `#F5F0E4`（`--surface-canvas`）· 墨 `#1C1A17`（`--text-primary`）· 朱砂 `#C0392B`（`--accent-primary`，唯一强调）
- 辅助：靛 `#40619E`（`--series-2`）· 赭 `#8E7D62`（`--series-3`）

### 12.4 品牌层禁用（叠加 §10）

- ❌ 水墨晕染 / 纸纹噪点 / 笔刷纹理（复古拟物）
- ❌ 金色描边 / 渐变 / 发光 / 霓虹
- ❌ 祥云 / 飞檐 / 灯笼 / 宫墙红（国潮符号）
- ❌ 毛玻璃 / 3D 浮卡 / 大圆角卡片
- ❌ 多色强调（只留朱砂单点）

### 12.5 品牌资产

`modernization/brand/assets/`：`seal-mark.svg` / `wordmark-light.svg` / `og-cover.svg` / `icon-512.svg` /
`icon-maskable-512.svg` / `favicon-32.svg`（SVG 矢量源）。
生成：`python modernization/brand/generate_assets.py`；预览：`modernization/brand/preview.html`。
落地顺序（改页面）见 `modernization/brand/README.md` §9，另批执行。

## 13. 双品牌令牌与迁移期双轨（Taste-Skill · T12 / W1553）

> 权威规格：`docs/superpowers/specs/2026-12-26-taste-skill-product-redesign-design.md` §4.1 / §5.2（D2 中英双品牌并存）。

### 13.1 三层文件分工

| 文件 | 职责 | 品牌 hex 值 |
|---|---|---|
| `site/tokens.css`（末尾品牌段） | 四块令牌：`html[data-brand="zh"]`、`html[data-brand="zh"][data-theme="dark"]` 与对应 `en` 两块；**键集合完全相同（87 键）**、取值各自独立 | 有（zh 基底 taste-skill `flour-terracotta`；en 基底 `white-link-blue`） |
| `site/charts.css` | 图表语法层：轴/网格/8 序列/图例/tooltip/状态/揭示动效与 reduced-motion 守卫 | **0 hex**（只消费 `var(--...)` 令牌） |
| `site/brand-components.css` | 组件版式层：catalogue 开口与窄侧索引（zh）/ switchboard 范围条与工作区（en）共用 `.b-*` 骨架，形态由 `--brand-shell-*` / `--brand-*-display` 驱动 | **0 hex** |

### 13.2 迁移期双轨与弃用纪律

- **旧页零影响**：上方 v1 `:root` 与 `html[data-theme="dark"]` 原样保留（不删不改 `--surface-canvas: #F5F0E4`、`--accent-primary: #C0392B`）；未挂 `data-brand` 的现役页计算样式不变。挂 `data-brand` 仅允许出现在新生成页/新组件根上。
- **弃用清单在新作用域硬清零**：`#F5F0E4`、`#C0392B`、非 `none` 阴影（发光/拟物）、`text-transform: uppercase`（等宽大写标签）、`repeat(3, …)`（卡片三连）、装饰分隔线（`hr`/`.divider` 顶边线）、`01/02` 眉题编号在品牌令牌段、`charts.css`、`brand-components.css` 中 **0 豁免 0 命中**。
- **迁移期豁免显式登记**：v1 保留的两个旧 hex 仅在 `tokens.css` 品牌段标记之前的 legacy 代码区允许按登记次数存在（`#f5f0e4` ×1、`#c0392b` ×4），登记于 `scripts/guardrails/deprecated-style-exemptions.json`；多一次少一次都判红，杜绝「静默放宽门禁」。90 页迁移清零后随 v1 段一并退役。
- **序列色色盲门槛**：8 槽 `--series-1..8`（与 `--chart-1..8` 同源映射）在 Machado 2009 deuter/protan 模拟下两两 CIEDE2000 min ΔE 分别为 zh-light 14.29 / zh-dark 12.92 / en-light 16.09 / en-dark 15.25（阈值 ≥10）。

### 13.3 复算命令

```bash
py -3 scripts/check_dual_brand_tokens.py --gate           # 静态 + Chromium computed 实测（①–⑥）
py -3 scripts/verify_delivery.py --scope full --no-replay # ⑦ 全量门禁实跑
```
