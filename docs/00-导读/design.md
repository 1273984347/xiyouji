# design.md — 设计令牌消费文档（机器生成）

> 生成来源：export_design_tokens@W652
> 生成模型：机械生成（非 LLM·scripts/export_design_tokens.py）
> 核验状态：未核验

> **勿手改**：本文件由 `python scripts/export_design_tokens.py` 从单一事实源 `site/tokens.css` 生成，
> 再生成即覆盖。对账门禁 `check_design_doc_drift.py` 校验本文档 ↔ CSS 双向一致（PD-5·AC-2）。
> 本文件不含生成日期等易变字段——保证「再生成逐字节一致」的反篡改比对（PD-5 检查 1）可长期成立。

覆盖声明总数 **563**（light 160 / dark 55 / 其他 348）·来源节 8 个。修改令牌请改 `site/tokens.css` 后重跑导出。

## Light 主题（:root）

### 子集化 webfont（W334 · 本地托管 · file:// 可用 · 零外部依赖）（34）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--bg` | `var(--surface-canvas)` | 页面整体背景：宣纸暖白 |
| `--paper` | `var(--surface-raised)` | 卡片 / section 内容区背景 |
| `--paper-warm` | `var(--surface-sunken)` | 暖调浅底：注条 / 徽band底 |
| `--dark` | `#221D16` | 玄墨深色区块（开篇诗 / 深色节奏段）  对背景 14.71:1 |
| `--dark-text` | `#F2EBDC` | 深色区块上的文字  亮度比 1.04（非信息色） |
| `--ink` | `var(--text-primary)` | 主文字：墨 |
| `--ink-soft` | `var(--text-secondary)` | 次级文字：浅墨 |
| `--ink-faint` | `var(--text-tertiary)` | 三级文字：淡墨（meta / 编号） |
| `--accent` | `var(--accent-primary)` | 主强调色：朱砂红（全站唯一彩色强调） |
| `--accent-soft` | `#E9B885` | 浅赭金：徽章底 / 渐变高光  对背景 1.58:1 |
| `--accent-2` | `#7FA8C9` | W1261：青蓝·仅作边框 / 徽章底（与朱砂 ΔE 43.5·与软金 ΔE 34.9·不与数据序列色混用） |
| `--accent-3` | `var(--text-secondary)` | W1261：次级文本语义（警示色由徽章底色承担·不再与数据序列色混用） |
| `--accent-4` | `var(--text-tertiary)` | W1261：三级文本语义（正向色由徽章底色承担·与 --ok 同值） |
| `--rebel` | `#8C2A2A` | 反派 / 警示色：暗朱红  对背景 7.45:1 |
| `--chart-1` | `var(--series-1)` | 朱砂 |
| `--chart-2` | `var(--series-2)` | 靛蓝 |
| `--chart-3` | `var(--series-3)` | 赭金 |
| `--chart-4` | `var(--series-4)` | 苔绿 |
| `--chart-5` | `var(--series-5)` | 米灰 |
| `--chart-6` | `var(--series-6)` | 赭石（备用第 6 系列） |
| `--line` | `var(--border-subtle)` | 发丝线：浅米褐 |
| `--shadow` | `none` |  |
| `--shadow-lift` | `none` |  |
| `--shadow-2` | `0 2px 8px rgba(35, 32, 26, 0.12)` | W1332（L-14②）：theme-init 浮动夜读钮兜底阴影令牌化（亮态） |
| `--dur-fast` | `150ms` | 按压、toggle、色彩切换 |
| `--dur-base` | `250ms` | hover、行高亮、tooltip |
| `--dur-slow` | `500ms` | 卡片入场、区块 reveal |
| `--ease-out-quart` | `cubic-bezier(0.25, 1, 0.5, 1)` | 均匀精致·默认 |
| `--ease-out-expo` | `cubic-bezier(0.16, 1, 0.3, 1)` | 果断自信·大位移入场 |
| `--ease-in-out-soft` | `cubic-bezier(0.65, 0, 0.35, 1)` | 往返对称·展开收起 |
| `--font-serif` | `'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'STSong', serif` |  |
| `--font-sans` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` |  |
| `--font-mono` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` |  |
| `--font-code` | `'JetBrains Mono', 'Consolas', 'Menlo', monospace` | W1261：数据位去等宽（禁科技感·规范 §1.2 字体三分）——数字扫读优先；对齐由各处 font-variant-numeric: tabular-nums 承担（实测 Noto Sans SC 数字等宽 55.5px@100px） |

### v3 · W476 纸感轻立体令牌层（DESIGN.md §4A）（30）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--elev-0` | `none` |  |
| `--elev-1` | `var(--shadow)` |  |
| `--elev-2` | `var(--shadow-lift)` |  |
| `--elev-3` | `0 4px 10px rgba(35, 32, 26, 0.10), 0 12px 32px rgba(35, 32, 26, 0.12)` |  |
| `--elev-4` | `0 8px 18px rgba(35, 32, 26, 0.14), 0 24px 56px rgba(35, 32, 26, 0.16)` |  |
| `--radius-pill` | `999px` |  |
| `--border-hairline` | `1px solid var(--line)` |  |
| `--border-accent` | `1px solid var(--accent)` |  |
| `--accent-deep` | `var(--accent-muted)` | 700 档：active/按钮渐变终点 |
| `--accent-tint` | `color-mix(in srgb, var(--accent) 10%, var(--paper))` | 100 档选中底 |
| `--accent-wash` | `color-mix(in srgb, var(--accent) 5%, var(--bg))` | 050 档 band 底 |
| `--ink-tint` | `color-mix(in srgb, var(--ink) 5%, var(--bg))` | 极浅墨 band 底 |
| `--ok` | `var(--accent-4)` |  |
| `--ok-bg` | `color-mix(in srgb, var(--accent-4) 10%, var(--paper))` |  |
| `--warn` | `var(--accent-3)` |  |
| `--warn-bg` | `color-mix(in srgb, var(--accent-3) 10%, var(--paper))` |  |
| `--danger` | `var(--rebel)` |  |
| `--danger-bg` | `color-mix(in srgb, var(--rebel) 8%, var(--paper))` |  |
| `--info` | `var(--accent-2)` |  |
| `--info-bg` | `color-mix(in srgb, var(--accent-2) 10%, var(--paper))` |  |
| `--text-step-0` | `1rem` |  |
| `--text-step-1` | `1.25rem` |  |
| `--text-step-2` | `1.5625rem` |  |
| `--text-step-3` | `1.953rem` |  |
| `--text-step-4` | `2.441rem` |  |
| `--text-step-5` | `3.052rem` |  |
| `--text-hero` | `clamp(1.75rem, 1.2rem + 2.5vw, 2.75rem)` |  |
| `--leading-tight` | `1.3` |  |
| `--leading-heading` | `1.4` |  |
| `--leading-body` | `1.80` |  |

### z-index 层级令牌：topnav/遮罩/抽屉/tooltip 统一层级（tooltip 高于 topnav 防遮挡）（4）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--z-nav` | `50` |  |
| `--z-mask` | `55` |  |
| `--z-drawer` | `60` |  |
| `--z-tooltip` | `70` |  |

### v4 · W826 令牌增量（W851 阶段 1 落地·纯加法·零消费新名）（21）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--gap-tight` | `var(--space-3)` |  |
| `--gap-base` | `var(--space-5)` |  |
| `--gap-loose` | `var(--space-6)` |  |
| `--gap-block` | `var(--space-7)` |  |
| `--gap-section` | `var(--space-10)` |  |
| `--gap-hero` | `var(--space-12)` |  |
| `--container-read` | `760px` |  |
| `--container-content` | `1120px` |  |
| `--container-wide` | `1320px` |  |
| `--grid-columns` | `12` |  |
| `--grid-gutter` | `var(--space-6)` |  |
| `--type-display` | `600 clamp(34px, 4.4vw, 56px) / 1.15 var(--font-serif)` |  |
| `--type-title` | `600 24px / 1.30 var(--font-serif)` |  |
| `--type-subtitle` | `500 18px / 1.50 var(--font-serif)` |  |
| `--type-lead` | `400 17px / 1.75 var(--font-sans)` |  |
| `--type-body` | `400 15px / 1.80 var(--font-sans)` |  |
| `--type-label` | `500 13px / 1.50 var(--font-sans)` |  |
| `--type-caption` | `400 12px / 1.60 var(--font-sans)` |  |
| `--type-eyebrow` | `500 12px / 1.40 var(--font-mono)` |  |
| `--type-number` | `500 32px / 1.10 var(--font-mono)` |  |
| `--accent-text` | `var(--accent-primary)` | W1261：朱砂文字色 = accent-primary（同一朱砂·避免第二种难辨红） |

### W1260 · 宣纸刻本（Xuan Edition）语义令牌层（71）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#F5F0E4` | 页面底·暖宣纸        亮度比 1.0（非信息色）（基准） |
| `--surface-raised` | `#FCFAF4` | 卡片面·微亮于底        亮度比 1.09（非信息色） |
| `--surface-sunken` | `#EDE7D6` | 图表底/槽位·微沉        亮度比 1.09（非信息色） |
| `--surface-inset` | `#E6DFCC` | 内嵌代码/次级面        亮度比 1.17（非信息色） |
| `--text-primary` | `#1C1A17` | 主文本·墨             对背景 15.27:1 |
| `--text-secondary` | `#4A463F` | 次级文本              对背景 8.25:1 |
| `--text-tertiary` | `#6B665C` | 三级文本/轴标签        对背景 5.02:1 |
| `--text-inverse` | `#FCFAF4` | 反白文本  亮度比 1.09（非信息色） |
| `--border-subtle` | `#DCD3BF` | 卡片边                亮度比 1.31（非信息色）（装饰件·非信息） |
| `--border-strong` | `#B7AC94` | 输入框/聚焦边          对背景 1.98:1 |
| `--axis-line` | `#C9BFA8` | 坐标轴线              对背景 1.61:1 |
| `--edge-visible` | `#8E7D62` | 可见描边（图形辅助连线·对背景 3.51:1·达图形门槛 3:1） |
| `--grid-line` | `#E8E1CF` | 网格线（仅横向·极浅）   亮度比 1.15（非信息色） |
| `--accent-primary` | `#C0392B` | 朱砂·全站唯一彩色强调   对背景 4.78:1 |
| `--status-neg` | `#8C2A2A` | 警示/警示性暗朱红（替代旧 --rebel）  对背景 7.45:1 |
| `--accent-muted` | `#7E2A1F` | 强调的悬停/按下态      对背景 8.25:1 |
| `--series-1` | `#C0392B` | 朱砂  对背景 4.78:1 |
| `--series-2` | `#40619E` | 靛    对背景 5.4:1 |
| `--series-3` | `#8E7D62` | 赭    对背景 3.51:1 |
| `--series-4` | `#3A473A` | 苔    对背景 8.62:1 |
| `--series-5` | `#6B665E` | 淡墨  对背景 5.01:1 |
| `--series-6` | `#472A4C` | 紫檀  对背景 10.84:1 |
| `--series-7` | `#678A93` | 青灰  对背景 3.28:1 |
| `--series-8` | `#6D4E65` | 紫梅  对背景 6.31:1 |
| `--font-display` | `'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'STSong', serif` |  |
| `--font-text` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` |  |
| `--font-data` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` |  |
| `--size-hero` | `clamp(1.75rem, 1.2rem + 2.4vw, 2.75rem)` |  |
| `--size-section` | `clamp(1.25rem, 1.1rem + 0.6vw, 1.5rem)` |  |
| `--size-body` | `1rem` |  |
| `--size-label` | `0.8125rem` | 轴标签 13px·对 bg 5.02 |
| `--size-micro` | `0.75rem` |  |
| `--space-1` | `2px` |  |
| `--space-2` | `4px` |  |
| `--space-3` | `8px` |  |
| `--space-4` | `12px` |  |
| `--space-5` | `20px` |  |
| `--space-6` | `24px` |  |
| `--space-7` | `32px` |  |
| `--space-8` | `40px` |  |
| `--space-9` | `48px` |  |
| `--space-10` | `64px` |  |
| `--space-11` | `80px` |  |
| `--space-12` | `96px` |  |
| `--sp-6` | `6px` |  |
| `--sp-10` | `10px` |  |
| `--sp-14` | `14px` |  |
| `--sp-16` | `16px` |  |
| `--sp-18` | `18px` |  |
| `--sp-22` | `22px` |  |
| `--sp-26` | `26px` |  |
| `--sp-28` | `28px` |  |
| `--sp-30` | `30px` |  |
| `--sp-36` | `36px` |  |
| `--sp-44` | `44px` |  |
| `--sp-60` | `60px` |  |
| `--sp-72` | `72px` |  |
| `--sp-34` | `34px` |  |
| `--sp-38` | `38px` |  |
| `--sp-42` | `42px` |  |
| `--sp-50` | `50px` |  |
| `--sp-56` | `56px` |  |
| `--sp-90` | `90px` |  |
| `--indent-0` | `0` |  |
| `--indent-1` | `1rem` |  |
| `--indent-2` | `2rem` |  |
| `--indent-3` | `3rem` |  |
| `--radius-sm` | `2px` |  |
| `--radius-md` | `4px` |  |
| `--radius-lg` | `6px` |  |
| `--radius-xl` | `8px` |  |

## html[data-brand="zh"]

### T12 / W1553 · 双品牌令牌层（zh catalogue · en switchboard）（87）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#F7F2E9` | 基准面 1.00:1（非信息色） |
| `--surface-raised` | `#FCF9F3` | 对页面底 1.06:1（表面层级·非信息色） |
| `--surface-sunken` | `#EBE3D4` | 对页面底 1.14:1（表面层级·非信息色） |
| `--surface-inset` | `#E2D8C5` | 对页面底 1.27:1（表面层级·非信息色） |
| `--bg` | `var(--surface-canvas)` | 映射 --surface-canvas |
| `--paper` | `var(--surface-raised)` | 映射 --surface-raised |
| `--paper-warm` | `var(--surface-sunken)` | 映射 --surface-sunken |
| `--dark` | `#2B2118` | 对页面底 14.12:1（深色带底·非信息色） |
| `--dark-text` | `#F5EEE3` | 对深底 13.66:1 |
| `--text-primary` | `#2B241E` | 对页面底 13.71:1 / 对卡片面 14.55:1 |
| `--text-secondary` | `#4A413A` | 对页面底 8.93:1 / 对卡片面 9.48:1 |
| `--text-tertiary` | `#6B5E52` | 对页面底 5.62:1 / 对卡片面 5.97:1 |
| `--text-inverse` | `var(--surface-raised)` | 映射 --surface-raised（反白前景） |
| `--ink` | `var(--text-primary)` | 映射 --text-primary |
| `--ink-soft` | `var(--text-secondary)` | 映射 --text-secondary |
| `--ink-faint` | `var(--text-tertiary)` | 映射 --text-tertiary |
| `--accent-primary` | `#A3472B` | 对页面底 5.39:1 / 对卡片面 5.72:1 |
| `--accent` | `var(--accent-primary)` | 映射 --accent-primary |
| `--accent-text` | `var(--accent-primary)` | 映射 --accent-primary（文字与图形同强调色） |
| `--accent-muted` | `#7E341D` | 对页面底 7.86:1 / 对卡片面 8.34:1（悬停/按下） |
| `--accent-deep` | `var(--accent-muted)` | 映射 --accent-muted |
| `--accent-on` | `#FCF9F3` | 对强调底 5.72:1（实底按钮上的文字） |
| `--accent-soft` | `#E8D2C7` | 对页面底 1.30:1（浅染底·非文字前景） |
| `--accent-tint` | `#F0E2D9` | 对页面底 1.14:1（选中浅染·非文字前景） |
| `--accent-wash` | `#F6EDE5` | 对页面底 1.04:1（轻染带底·非文字前景） |
| `--accent-2` | `var(--series-6)` | 映射 --series-6（辅助边框·不作序列外独立色） |
| `--accent-3` | `var(--text-secondary)` | 映射 --text-secondary |
| `--accent-4` | `var(--ok)` | 映射 --ok（正向状态文本） |
| `--status-neg` | `#9E2A2B` | 对页面底 6.68:1 / 对卡片面 7.09:1（警示文字/图形） |
| `--ok` | `#2C6E49` | 对页面底 5.48:1 / 对卡片面 5.82:1（正向状态） |
| `--info` | `#2B5F8F` | 对页面底 6.00:1 / 对卡片面 6.37:1（信息状态） |
| `--rebel` | `var(--status-neg)` | 映射 --status-neg |
| `--danger` | `var(--status-neg)` | 映射 --status-neg |
| `--border-subtle` | `#DED5C4` | 对页面底 1.31:1（功能容器细边·非文字） |
| `--border-strong` | `#8C7D6B` | 对页面底 3.58:1 / 对卡片面 3.80:1（输入/聚焦强边） |
| `--axis-line` | `#8C7D6B` | 对页面底 3.58:1 / 对卡片面 3.80:1（坐标轴线） |
| `--edge-visible` | `#7A6B59` | 对页面底 4.62:1 / 对卡片面 4.90:1（可见连线） |
| `--grid-line` | `#E9E1D2` | 对页面底 1.16:1（网格线·非信息弱参考） |
| `--line` | `var(--border-subtle)` | 映射 --border-subtle |
| `--border-hairline` | `1px solid var(--line)` | 映射 1px 功能细边 |
| `--shadow` | `none` | 禁发光与拟物投影 |
| `--shadow-lift` | `none` | 禁浮起阴影 |
| `--elev-1` | `none` | 平面层级（无阴影） |
| `--elev-2` | `none` | 平面层级（无阴影） |
| `--elev-3` | `none` | 平面层级（无阴影） |
| `--elev-4` | `none` | 平面层级（无阴影） |
| `--dur-fast` | `150ms` | 动效档位 ≤600ms |
| `--dur-base` | `250ms` | 动效档位 ≤600ms |
| `--dur-slow` | `500ms` | 动效档位 ≤600ms |
| `--series-1` | `#183244` | 对页面底 11.93:1 / 对卡片面 12.66:1（序列 1） |
| `--series-2` | `#C6655D` | 对页面底 3.47:1 / 对卡片面 3.69:1（序列 2） |
| `--series-3` | `#4F291C` | 对页面底 11.30:1 / 对卡片面 11.99:1（序列 3） |
| `--series-4` | `#B564DD` | 对页面底 3.23:1 / 对卡片面 3.43:1（序列 4） |
| `--series-5` | `#6B5F1E` | 对页面底 5.74:1 / 对卡片面 6.09:1（序列 5） |
| `--series-6` | `#4E6097` | 对页面底 5.47:1 / 对卡片面 5.80:1（序列 6） |
| `--series-7` | `#308888` | 对页面底 3.76:1 / 对卡片面 3.99:1（序列 7） |
| `--series-8` | `#4136BF` | 对页面底 7.52:1 / 对卡片面 7.98:1（序列 8） |
| `--chart-1` | `var(--series-1)` | 映射 --series-1 |
| `--chart-2` | `var(--series-2)` | 映射 --series-2 |
| `--chart-3` | `var(--series-3)` | 映射 --series-3 |
| `--chart-4` | `var(--series-4)` | 映射 --series-4 |
| `--chart-5` | `var(--series-5)` | 映射 --series-5 |
| `--chart-6` | `var(--series-6)` | 映射 --series-6 |
| `--chart-7` | `var(--series-7)` | 映射 --series-7 |
| `--chart-8` | `var(--series-8)` | 映射 --series-8 |
| `--font-display` | `'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'STSong', serif` | 标题字体（本地/系统栈·零外域） |
| `--font-text` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` | 正文/UI 字体（无等宽大写标签） |
| `--font-data` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` | 数值字体（配 tabular-nums） |
| `--font-serif` | `var(--font-display)` | 标题栈别名 |
| `--font-sans` | `var(--font-text)` | 正文栈别名（覆盖 v1 供公共 body 规则消费） |
| `--font-mono` | `var(--font-text)` | 数据标签去等宽化（覆盖 v1 别名） |
| `--size-hero` | `clamp(2.75rem, 2rem + 3vw, 5rem)` | 首屏标题字号 |
| `--size-section` | `clamp(1.5rem, 1.3rem + 0.8vw, 2rem)` | 章节标题字号 |
| `--size-body` | `1rem` | 正文字号 16px |
| `--size-label` | `0.8125rem` | 轴标签 13px（配 text-tertiary ≥4.5:1） |
| `--size-micro` | `0.75rem` | 微注字号 12px |
| `--type-display` | `700 clamp(2.75rem, 2rem + 3vw, 5rem) / 1.12 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-title` | `600 clamp(1.5rem, 1.3rem + 0.8vw, 2rem) / 1.25 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-body` | `400 1rem / 1.8 var(--font-text)` | 正文排版角色 |
| `--type-label` | `500 0.8125rem / 1.5 var(--font-text)` | 标签排版角色（非大写非等宽） |
| `--space-13` | `128px` | 节距基准档（中位 ≥120px 硬规矩） |
| `--section-gap` | `var(--space-13)` | section 纵向间距（映射 128px） |
| `--brand-opening-min-h` | `0px` | catalogue 首屏开口高度（zh 96svh 开口 / en 工作台紧凑头 0px） |
| `--brand-shell-cols` | `14rem minmax(0, 1fr)` | 外壳栅格列模板 |
| `--brand-shell-areas` | `"rail main"` | 外壳栅格区域 |
| `--brand-rail-display` | `block` | 侧栏索引显隐（catalogue 窄侧索引 / switchboard 隐藏） |
| `--brand-scope-display` | `none` | 顶部范围条显隐（switchboard scope 条 / catalogue 隐藏） |

## html[data-brand="zh"][data-theme="dark"]

### T12 / W1553 · 双品牌令牌层（zh catalogue · en switchboard）（87）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#221B15` | 基准面 1.00:1（非信息色） |
| `--surface-raised` | `#2E251D` | 对页面底 1.13:1（表面层级·非信息色） |
| `--surface-sunken` | `#1A140F` | 对页面底 1.07:1（表面层级·非信息色） |
| `--surface-inset` | `#372D23` | 对页面底 1.26:1（表面层级·非信息色） |
| `--bg` | `var(--surface-canvas)` | 映射 --surface-canvas |
| `--paper` | `var(--surface-raised)` | 映射 --surface-raised |
| `--paper-warm` | `var(--surface-sunken)` | 映射 --surface-sunken |
| `--dark` | `#16110D` | 对页面底 1.10:1（深色带底·非信息色） |
| `--dark-text` | `#EFE7DB` | 对深底 15.29:1 |
| `--text-primary` | `#EFE7DB` | 对页面底 13.86:1 / 对卡片面 12.24:1 |
| `--text-secondary` | `#C9BFB2` | 对页面底 9.37:1 / 对卡片面 8.28:1 |
| `--text-tertiary` | `#A89C8E` | 对页面底 6.32:1 / 对卡片面 5.59:1 |
| `--text-inverse` | `var(--surface-raised)` | 映射 --surface-raised（反白前景） |
| `--ink` | `var(--text-primary)` | 映射 --text-primary |
| `--ink-soft` | `var(--text-secondary)` | 映射 --text-secondary |
| `--ink-faint` | `var(--text-tertiary)` | 映射 --text-tertiary |
| `--accent-primary` | `#E08A63` | 对页面底 6.46:1 / 对卡片面 5.71:1 |
| `--accent` | `var(--accent-primary)` | 映射 --accent-primary |
| `--accent-text` | `var(--accent-primary)` | 映射 --accent-primary（文字与图形同强调色） |
| `--accent-muted` | `#EBA07E` | 对页面底 7.98:1 / 对卡片面 7.05:1（悬停/按下） |
| `--accent-deep` | `var(--accent-muted)` | 映射 --accent-muted |
| `--accent-on` | `#221B15` | 对强调底 6.46:1（实底按钮上的文字） |
| `--accent-soft` | `#553B2C` | 对页面底 1.66:1（浅染底·非文字前景） |
| `--accent-tint` | `#453226` | 对页面底 1.41:1（选中浅染·非文字前景） |
| `--accent-wash` | `#3A2C22` | 对页面底 1.27:1（轻染带底·非文字前景） |
| `--accent-2` | `var(--series-6)` | 映射 --series-6（辅助边框·不作序列外独立色） |
| `--accent-3` | `var(--text-secondary)` | 映射 --text-secondary |
| `--accent-4` | `var(--ok)` | 映射 --ok（正向状态文本） |
| `--status-neg` | `#F08A7E` | 对页面底 6.99:1 / 对卡片面 6.18:1（警示文字/图形） |
| `--ok` | `#8CCF9E` | 对页面底 9.33:1 / 对卡片面 8.25:1（正向状态） |
| `--info` | `#8EC5F2` | 对页面底 9.24:1 / 对卡片面 8.16:1（信息状态） |
| `--rebel` | `var(--status-neg)` | 映射 --status-neg |
| `--danger` | `var(--status-neg)` | 映射 --status-neg |
| `--border-subtle` | `#3F352A` | 对页面底 1.42:1（功能容器细边·非文字） |
| `--border-strong` | `#847462` | 对页面底 3.77:1 / 对卡片面 3.33:1（输入/聚焦强边） |
| `--axis-line` | `#847462` | 对页面底 3.77:1 / 对卡片面 3.33:1（坐标轴线） |
| `--edge-visible` | `#9A8874` | 对页面底 4.98:1 / 对卡片面 4.40:1（可见连线） |
| `--grid-line` | `#2E261E` | 对页面底 1.14:1（网格线·非信息弱参考） |
| `--line` | `var(--border-subtle)` | 映射 --border-subtle |
| `--border-hairline` | `1px solid var(--line)` | 映射 1px 功能细边 |
| `--shadow` | `none` | 禁发光与拟物投影 |
| `--shadow-lift` | `none` | 禁浮起阴影 |
| `--elev-1` | `none` | 平面层级（无阴影） |
| `--elev-2` | `none` | 平面层级（无阴影） |
| `--elev-3` | `none` | 平面层级（无阴影） |
| `--elev-4` | `none` | 平面层级（无阴影） |
| `--dur-fast` | `150ms` | 动效档位 ≤600ms |
| `--dur-base` | `250ms` | 动效档位 ≤600ms |
| `--dur-slow` | `500ms` | 动效档位 ≤600ms |
| `--series-1` | `#CFF1AC` | 对页面底 13.62:1 / 对卡片面 12.03:1（序列 1） |
| `--series-2` | `#258383` | 对页面底 3.77:1 / 对卡片面 3.33:1（序列 2） |
| `--series-3` | `#C6A77B` | 对页面底 7.46:1 / 对卡片面 6.59:1（序列 3） |
| `--series-4` | `#A1A1DE` | 对页面底 7.02:1 / 对卡片面 6.20:1（序列 4） |
| `--series-5` | `#BE46BE` | 对页面底 3.89:1 / 对卡片面 3.44:1（序列 5） |
| `--series-6` | `#5B9334` | 对页面底 4.59:1 / 对卡片面 4.05:1（序列 6） |
| `--series-7` | `#F1ACB7` | 对页面底 9.17:1 / 对卡片面 8.10:1（序列 7） |
| `--series-8` | `#C9DEF3` | 对页面底 12.32:1 / 对卡片面 10.89:1（序列 8） |
| `--chart-1` | `var(--series-1)` | 映射 --series-1 |
| `--chart-2` | `var(--series-2)` | 映射 --series-2 |
| `--chart-3` | `var(--series-3)` | 映射 --series-3 |
| `--chart-4` | `var(--series-4)` | 映射 --series-4 |
| `--chart-5` | `var(--series-5)` | 映射 --series-5 |
| `--chart-6` | `var(--series-6)` | 映射 --series-6 |
| `--chart-7` | `var(--series-7)` | 映射 --series-7 |
| `--chart-8` | `var(--series-8)` | 映射 --series-8 |
| `--font-display` | `'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', 'STSong', serif` | 标题字体（本地/系统栈·零外域） |
| `--font-text` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` | 正文/UI 字体（无等宽大写标签） |
| `--font-data` | `'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif` | 数值字体（配 tabular-nums） |
| `--font-serif` | `var(--font-display)` | 标题栈别名 |
| `--font-sans` | `var(--font-text)` | 正文栈别名（覆盖 v1 供公共 body 规则消费） |
| `--font-mono` | `var(--font-text)` | 数据标签去等宽化（覆盖 v1 别名） |
| `--size-hero` | `clamp(2.75rem, 2rem + 3vw, 5rem)` | 首屏标题字号 |
| `--size-section` | `clamp(1.5rem, 1.3rem + 0.8vw, 2rem)` | 章节标题字号 |
| `--size-body` | `1rem` | 正文字号 16px |
| `--size-label` | `0.8125rem` | 轴标签 13px（配 text-tertiary ≥4.5:1） |
| `--size-micro` | `0.75rem` | 微注字号 12px |
| `--type-display` | `700 clamp(2.75rem, 2rem + 3vw, 5rem) / 1.12 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-title` | `600 clamp(1.5rem, 1.3rem + 0.8vw, 2rem) / 1.25 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-body` | `400 1rem / 1.8 var(--font-text)` | 正文排版角色 |
| `--type-label` | `500 0.8125rem / 1.5 var(--font-text)` | 标签排版角色（非大写非等宽） |
| `--space-13` | `128px` | 节距基准档（中位 ≥120px 硬规矩） |
| `--section-gap` | `var(--space-13)` | section 纵向间距（映射 128px） |
| `--brand-opening-min-h` | `0px` | catalogue 首屏开口高度（zh 96svh 开口 / en 工作台紧凑头 0px） |
| `--brand-shell-cols` | `14rem minmax(0, 1fr)` | 外壳栅格列模板 |
| `--brand-shell-areas` | `"rail main"` | 外壳栅格区域 |
| `--brand-rail-display` | `block` | 侧栏索引显隐（catalogue 窄侧索引 / switchboard 隐藏） |
| `--brand-scope-display` | `none` | 顶部范围条显隐（switchboard scope 条 / catalogue 隐藏） |

## html[data-brand="en"]

### T12 / W1553 · 双品牌令牌层（zh catalogue · en switchboard）（87）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#FFFFFF` | 基准面 1.00:1（非信息色） |
| `--surface-raised` | `#F4F5F7` | 对页面底 1.09:1（表面层级·非信息色） |
| `--surface-sunken` | `#EBEBEB` | 对页面底 1.19:1（表面层级·非信息色） |
| `--surface-inset` | `#E2E5EA` | 对页面底 1.26:1（表面层级·非信息色） |
| `--bg` | `var(--surface-canvas)` | 映射 --surface-canvas |
| `--paper` | `var(--surface-raised)` | 映射 --surface-raised |
| `--paper-warm` | `var(--surface-sunken)` | 映射 --surface-sunken |
| `--dark` | `#14171C` | 对页面底 17.96:1（深色带底·非信息色） |
| `--dark-text` | `#F4F6F9` | 对深底 16.59:1 |
| `--text-primary` | `#111111` | 对页面底 18.88:1 / 对卡片面 17.31:1 |
| `--text-secondary` | `#33383F` | 对页面底 11.81:1 / 对卡片面 10.83:1 |
| `--text-tertiary` | `#4C4C4C` | 对页面底 8.59:1 / 对卡片面 7.87:1 |
| `--text-inverse` | `var(--surface-raised)` | 映射 --surface-raised（反白前景） |
| `--ink` | `var(--text-primary)` | 映射 --text-primary |
| `--ink-soft` | `var(--text-secondary)` | 映射 --text-secondary |
| `--ink-faint` | `var(--text-tertiary)` | 映射 --text-tertiary |
| `--accent-primary` | `#0A3BD1` | 对页面底 8.21:1 / 对卡片面 7.52:1 |
| `--accent` | `var(--accent-primary)` | 映射 --accent-primary |
| `--accent-text` | `var(--accent-primary)` | 映射 --accent-primary（文字与图形同强调色） |
| `--accent-muted` | `#072A99` | 对页面底 11.67:1 / 对卡片面 10.69:1（悬停/按下） |
| `--accent-deep` | `var(--accent-muted)` | 映射 --accent-muted |
| `--accent-on` | `#FFFFFF` | 对强调底 8.21:1（实底按钮上的文字） |
| `--accent-soft` | `#C1CCEF` | 对页面底 1.60:1（浅染底·非文字前景） |
| `--accent-tint` | `#D6DDF2` | 对页面底 1.36:1（选中浅染·非文字前景） |
| `--accent-wash` | `#E4E8F4` | 对页面底 1.22:1（轻染带底·非文字前景） |
| `--accent-2` | `var(--series-6)` | 映射 --series-6（辅助边框·不作序列外独立色） |
| `--accent-3` | `var(--text-secondary)` | 映射 --text-secondary |
| `--accent-4` | `var(--ok)` | 映射 --ok（正向状态文本） |
| `--status-neg` | `#B42318` | 对页面底 6.57:1 / 对卡片面 6.03:1（警示文字/图形） |
| `--ok` | `#157F3D` | 对页面底 5.08:1 / 对卡片面 4.66:1（正向状态） |
| `--info` | `#0A3BD1` | 对页面底 8.21:1 / 对卡片面 7.52:1（信息状态） |
| `--rebel` | `var(--status-neg)` | 映射 --status-neg |
| `--danger` | `var(--status-neg)` | 映射 --status-neg |
| `--border-subtle` | `#E2E4E8` | 对页面底 1.27:1（功能容器细边·非文字） |
| `--border-strong` | `#6B7280` | 对页面底 4.83:1 / 对卡片面 4.43:1（输入/聚焦强边） |
| `--axis-line` | `#6B7280` | 对页面底 4.83:1 / 对卡片面 4.43:1（坐标轴线） |
| `--edge-visible` | `#6B7280` | 对页面底 4.83:1 / 对卡片面 4.43:1（可见连线） |
| `--grid-line` | `#ECEEF1` | 对页面底 1.16:1（网格线·非信息弱参考） |
| `--line` | `var(--border-subtle)` | 映射 --border-subtle |
| `--border-hairline` | `1px solid var(--line)` | 映射 1px 功能细边 |
| `--shadow` | `none` | 禁发光与拟物投影 |
| `--shadow-lift` | `none` | 禁浮起阴影 |
| `--elev-1` | `none` | 平面层级（无阴影） |
| `--elev-2` | `none` | 平面层级（无阴影） |
| `--elev-3` | `none` | 平面层级（无阴影） |
| `--elev-4` | `none` | 平面层级（无阴影） |
| `--dur-fast` | `150ms` | 动效档位 ≤600ms |
| `--dur-base` | `250ms` | 动效档位 ≤600ms |
| `--dur-slow` | `500ms` | 动效档位 ≤600ms |
| `--series-1` | `#142548` | 对页面底 15.13:1 / 对卡片面 13.87:1（序列 1） |
| `--series-2` | `#B8781E` | 对页面底 3.66:1 / 对卡片面 3.35:1（序列 2） |
| `--series-3` | `#44181C` | 对页面底 15.07:1 / 对卡片面 13.82:1（序列 3） |
| `--series-4` | `#349373` | 对页面底 3.77:1 / 对卡片面 3.46:1（序列 4） |
| `--series-5` | `#4F5418` | 对页面底 8.03:1 / 对卡片面 7.37:1（序列 5） |
| `--series-6` | `#4682BE` | 对页面底 4.04:1 / 对卡片面 3.70:1（序列 6） |
| `--series-7` | `#185454` | 对页面底 8.62:1 / 对卡片面 7.91:1（序列 7） |
| `--series-8` | `#51389F` | 对页面底 8.69:1 / 对卡片面 7.97:1（序列 8） |
| `--chart-1` | `var(--series-1)` | 映射 --series-1 |
| `--chart-2` | `var(--series-2)` | 映射 --series-2 |
| `--chart-3` | `var(--series-3)` | 映射 --series-3 |
| `--chart-4` | `var(--series-4)` | 映射 --series-4 |
| `--chart-5` | `var(--series-5)` | 映射 --series-5 |
| `--chart-6` | `var(--series-6)` | 映射 --series-6 |
| `--chart-7` | `var(--series-7)` | 映射 --series-7 |
| `--chart-8` | `var(--series-8)` | 映射 --series-8 |
| `--font-display` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 标题字体（本地/系统栈·零外域） |
| `--font-text` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 正文/UI 字体（无等宽大写标签） |
| `--font-data` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 数值字体（配 tabular-nums） |
| `--font-serif` | `var(--font-display)` | 标题栈别名 |
| `--font-sans` | `var(--font-text)` | 正文栈别名（覆盖 v1 供公共 body 规则消费） |
| `--font-mono` | `var(--font-text)` | 数据标签去等宽化（覆盖 v1 别名） |
| `--size-hero` | `clamp(1.5rem, 1.25rem + 1vw, 2rem)` | 首屏标题字号 |
| `--size-section` | `clamp(1.25rem, 1.1rem + 0.5vw, 1.5rem)` | 章节标题字号 |
| `--size-body` | `1rem` | 正文字号 16px |
| `--size-label` | `0.8125rem` | 轴标签 13px（配 text-tertiary ≥4.5:1） |
| `--size-micro` | `0.75rem` | 微注字号 12px |
| `--type-display` | `610 clamp(1.5rem, 1.25rem + 1vw, 2rem) / 1.18 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-title` | `610 clamp(1.25rem, 1.1rem + 0.5vw, 1.5rem) / 1.22 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-body` | `400 1rem / 1.8 var(--font-text)` | 正文排版角色 |
| `--type-label` | `500 0.8125rem / 1.5 var(--font-text)` | 标签排版角色（非大写非等宽） |
| `--space-13` | `128px` | 节距基准档（中位 ≥120px 硬规矩） |
| `--section-gap` | `var(--space-13)` | section 纵向间距（映射 128px） |
| `--brand-opening-min-h` | `0px` | catalogue 首屏开口高度（zh 96svh 开口 / en 工作台紧凑头 0px） |
| `--brand-shell-cols` | `minmax(0, 1fr)` | 外壳栅格列模板 |
| `--brand-shell-areas` | `"main"` | 外壳栅格区域 |
| `--brand-rail-display` | `none` | 侧栏索引显隐（catalogue 窄侧索引 / switchboard 隐藏） |
| `--brand-scope-display` | `flex` | 顶部范围条显隐（switchboard scope 条 / catalogue 隐藏） |

## html[data-brand="en"][data-theme="dark"]

### T12 / W1553 · 双品牌令牌层（zh catalogue · en switchboard）（87）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#0A0D14` | 基准面 1.00:1（非信息色） |
| `--surface-raised` | `#131824` | 对页面底 1.10:1（表面层级·非信息色） |
| `--surface-sunken` | `#07090F` | 对页面底 1.02:1（表面层级·非信息色） |
| `--surface-inset` | `#1D2533` | 对页面底 1.26:1（表面层级·非信息色） |
| `--bg` | `var(--surface-canvas)` | 映射 --surface-canvas |
| `--paper` | `var(--surface-raised)` | 映射 --surface-raised |
| `--paper-warm` | `var(--surface-sunken)` | 映射 --surface-sunken |
| `--dark` | `#06080D` | 对页面底 1.03:1（深色带底·非信息色） |
| `--dark-text` | `#E9EDF3` | 对深底 17.05:1 |
| `--text-primary` | `#E9EDF3` | 对页面底 16.54:1 / 对卡片面 15.10:1 |
| `--text-secondary` | `#C4CBD6` | 对页面底 11.90:1 / 对卡片面 10.86:1 |
| `--text-tertiary` | `#9AA4B5` | 对页面底 7.73:1 / 对卡片面 7.05:1 |
| `--text-inverse` | `var(--surface-raised)` | 映射 --surface-raised（反白前景） |
| `--ink` | `var(--text-primary)` | 映射 --text-primary |
| `--ink-soft` | `var(--text-secondary)` | 映射 --text-secondary |
| `--ink-faint` | `var(--text-tertiary)` | 映射 --text-tertiary |
| `--accent-primary` | `#5AB9FC` | 对页面底 9.05:1 / 对卡片面 8.26:1 |
| `--accent` | `var(--accent-primary)` | 映射 --accent-primary |
| `--accent-text` | `var(--accent-primary)` | 映射 --accent-primary（文字与图形同强调色） |
| `--accent-muted` | `#8ACBFD` | 对页面底 11.14:1 / 对卡片面 10.17:1（悬停/按下） |
| `--accent-deep` | `var(--accent-muted)` | 映射 --accent-muted |
| `--accent-on` | `#0A0D14` | 对强调底 9.05:1（实底按钮上的文字） |
| `--accent-soft` | `#233B54` | 对页面底 1.69:1（浅染底·非文字前景） |
| `--accent-tint` | `#1C2D40` | 对页面底 1.39:1（选中浅染·非文字前景） |
| `--accent-wash` | `#182333` | 对页面底 1.23:1（轻染带底·非文字前景） |
| `--accent-2` | `var(--series-6)` | 映射 --series-6（辅助边框·不作序列外独立色） |
| `--accent-3` | `var(--text-secondary)` | 映射 --text-secondary |
| `--accent-4` | `var(--ok)` | 映射 --ok（正向状态文本） |
| `--status-neg` | `#FF8A80` | 对页面底 8.51:1 / 对卡片面 7.77:1（警示文字/图形） |
| `--ok` | `#7AD99A` | 对页面底 11.31:1 / 对卡片面 10.32:1（正向状态） |
| `--info` | `#5AB9FC` | 对页面底 9.05:1 / 对卡片面 8.26:1（信息状态） |
| `--rebel` | `var(--status-neg)` | 映射 --status-neg |
| `--danger` | `var(--status-neg)` | 映射 --status-neg |
| `--border-subtle` | `#232C3B` | 对页面底 1.38:1（功能容器细边·非文字） |
| `--border-strong` | `#5B677A` | 对页面底 3.39:1 / 对卡片面 3.10:1（输入/聚焦强边） |
| `--axis-line` | `#5B677A` | 对页面底 3.39:1 / 对卡片面 3.10:1（坐标轴线） |
| `--edge-visible` | `#7D8CA3` | 对页面底 5.69:1 / 对卡片面 5.20:1（可见连线） |
| `--grid-line` | `#1B2230` | 对页面底 1.22:1（网格线·非信息弱参考） |
| `--line` | `var(--border-subtle)` | 映射 --border-subtle |
| `--border-hairline` | `1px solid var(--line)` | 映射 1px 功能细边 |
| `--shadow` | `none` | 禁发光与拟物投影 |
| `--shadow-lift` | `none` | 禁浮起阴影 |
| `--elev-1` | `none` | 平面层级（无阴影） |
| `--elev-2` | `none` | 平面层级（无阴影） |
| `--elev-3` | `none` | 平面层级（无阴影） |
| `--elev-4` | `none` | 平面层级（无阴影） |
| `--dur-fast` | `150ms` | 动效档位 ≤600ms |
| `--dur-base` | `250ms` | 动效档位 ≤600ms |
| `--dur-slow` | `500ms` | 动效档位 ≤600ms |
| `--series-1` | `#EAD9C3` | 对页面底 14.08:1 / 对卡片面 12.85:1（序列 1） |
| `--series-2` | `#1C7D5D` | 对页面底 3.83:1 / 对卡片面 3.50:1（序列 2） |
| `--series-3` | `#65C65D` | 对页面底 9.06:1 / 对卡片面 8.27:1（序列 3） |
| `--series-4` | `#867FD2` | 对页面底 5.53:1 / 对卡片面 5.05:1（序列 4） |
| `--series-5` | `#C48D91` | 对页面底 7.00:1 / 对卡片面 6.39:1（序列 5） |
| `--series-6` | `#95B8DA` | 对页面底 9.39:1 / 对卡片面 8.57:1（序列 6） |
| `--series-7` | `#7D7D1C` | 对页面底 4.46:1 / 对卡片面 4.07:1（序列 7） |
| `--series-8` | `#B5408E` | 对页面底 3.78:1 / 对卡片面 3.45:1（序列 8） |
| `--chart-1` | `var(--series-1)` | 映射 --series-1 |
| `--chart-2` | `var(--series-2)` | 映射 --series-2 |
| `--chart-3` | `var(--series-3)` | 映射 --series-3 |
| `--chart-4` | `var(--series-4)` | 映射 --series-4 |
| `--chart-5` | `var(--series-5)` | 映射 --series-5 |
| `--chart-6` | `var(--series-6)` | 映射 --series-6 |
| `--chart-7` | `var(--series-7)` | 映射 --series-7 |
| `--chart-8` | `var(--series-8)` | 映射 --series-8 |
| `--font-display` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 标题字体（本地/系统栈·零外域） |
| `--font-text` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 正文/UI 字体（无等宽大写标签） |
| `--font-data` | `'Public Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif` | 数值字体（配 tabular-nums） |
| `--font-serif` | `var(--font-display)` | 标题栈别名 |
| `--font-sans` | `var(--font-text)` | 正文栈别名（覆盖 v1 供公共 body 规则消费） |
| `--font-mono` | `var(--font-text)` | 数据标签去等宽化（覆盖 v1 别名） |
| `--size-hero` | `clamp(1.5rem, 1.25rem + 1vw, 2rem)` | 首屏标题字号 |
| `--size-section` | `clamp(1.25rem, 1.1rem + 0.5vw, 1.5rem)` | 章节标题字号 |
| `--size-body` | `1rem` | 正文字号 16px |
| `--size-label` | `0.8125rem` | 轴标签 13px（配 text-tertiary ≥4.5:1） |
| `--size-micro` | `0.75rem` | 微注字号 12px |
| `--type-display` | `610 clamp(1.5rem, 1.25rem + 1vw, 2rem) / 1.18 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-title` | `610 clamp(1.25rem, 1.1rem + 0.5vw, 1.5rem) / 1.22 var(--font-display)` | 字重 字号/行高 字体 合法 shorthand |
| `--type-body` | `400 1rem / 1.8 var(--font-text)` | 正文排版角色 |
| `--type-label` | `500 0.8125rem / 1.5 var(--font-text)` | 标签排版角色（非大写非等宽） |
| `--space-13` | `128px` | 节距基准档（中位 ≥120px 硬规矩） |
| `--section-gap` | `var(--space-13)` | section 纵向间距（映射 128px） |
| `--brand-opening-min-h` | `0px` | catalogue 首屏开口高度（zh 96svh 开口 / en 工作台紧凑头 0px） |
| `--brand-shell-cols` | `minmax(0, 1fr)` | 外壳栅格列模板 |
| `--brand-shell-areas` | `"main"` | 外壳栅格区域 |
| `--brand-rail-display` | `none` | 侧栏索引显隐（catalogue 窄侧索引 / switchboard 隐藏） |
| `--brand-scope-display` | `flex` | 顶部范围条显隐（switchboard scope 条 / catalogue 隐藏） |

## Dark 主题（html[data-theme="dark"]·夜读模式）

### 夜读模式（W489）：全站 dark 令牌组——html[data-theme] 由 js/theme-init.js 挂载（32）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--bg` | `var(--surface-canvas)` |  |
| `--ink` | `var(--text-primary)` |  |
| `--ink-soft` | `var(--text-secondary)` |  |
| `--ink-faint` | `var(--text-tertiary)` |  |
| `--paper` | `var(--surface-raised)` |  |
| `--paper-warm` | `var(--surface-sunken)` |  |
| `--line` | `var(--border-subtle)` |  |
| `--accent` | `var(--accent-primary)` |  |
| `--accent-deep` | `var(--accent-muted)` |  |
| `--accent-soft` | `#E8A99F` |  |
| `--accent-tint` | `rgba(224, 96, 79, 0.14)` |  |
| `--accent-wash` | `rgba(224, 96, 79, 0.08)` |  |
| `--accent-2` | `#7FA8C9` | 青蓝·仅作边框/底色（暗底提亮） |
| `--accent-3` | `var(--text-secondary)` | W1261：暗底次级文本 |
| `--accent-4` | `var(--text-tertiary)` | W1261：暗底三级文本 |
| `--chart-1` | `var(--series-1)` |  |
| `--chart-2` | `var(--series-2)` |  |
| `--chart-3` | `var(--series-3)` |  |
| `--chart-4` | `var(--series-4)` |  |
| `--chart-5` | `var(--series-5)` |  |
| `--chart-6` | `var(--series-6)` |  |
| `--ok` | `#8FBF7F` |  |
| `--warn` | `#D0A35C` |  |
| `--danger` | `#D96C5C` |  |
| `--rebel` | `#D96C5C` | W1332（L-13⑤ 同族）：暗色下与 danger 同值——原亮色 #8C2A2A 压暗底仅 1.92:1 |
| `--info` | `#7FA8C9` |  |
| `--elev-0` | `none` |  |
| `--elev-1` | `none` |  |
| `--elev-2` | `none` |  |
| `--elev-3` | `0 1px 2px rgba(0, 0, 0, 0.40)` |  |
| `--elev-4` | `0 8px 24px rgba(0, 0, 0, 0.45)` |  |
| `--shadow-2` | `0 2px 8px rgba(0, 0, 0, 0.45)` | W1332（L-14②）：暗态浮动夜读钮阴影 |

### W1260 · 宣纸刻本 · 暗色态（独立令牌·非反色）（23）

| 令牌 | 值 | 说明 |
|---|---|---|
| `--surface-canvas` | `#1A1714` | 深墨褐·亮度比 1.0（非信息色）（基准） |
| `--surface-raised` | `#23201C` | 卡片面                亮度比 1.1（非信息色） |
| `--surface-sunken` | `#16130F` | 图表底/槽位            亮度比 1.04（非信息色） |
| `--surface-inset` | `#2E2A25` | 内嵌面                亮度比 1.25（非信息色） |
| `--text-primary` | `#F2EDE2` | 对背景 15.29:1 |
| `--text-secondary` | `#C6BFB0` | 对背景 9.76:1 |
| `--text-tertiary` | `#9A9384` | 轴标签·对背景 5.85:1 |
| `--border-subtle` | `#332E28` | 卡片边·亮度比 1.33（非信息色） |
| `--border-strong` | `#4A443B` | 输入框边·对背景 1.85:1 |
| `--axis-line` | `#3A352E` | 轴线·亮度比 1.47（非信息色） |
| `--edge-visible` | `#6B665E` | 可见描边（暗底提亮·对背景 3.3:1） |
| `--grid-line` | `#2E2A25` | 网格线·亮度比 1.25（非信息色） |
| `--accent-primary` | `#E0604F` | 朱砂提亮·对背景 5.06:1 |
| `--status-neg` | `#D9705F` | 警示色（暗底提亮）           对背景 5.47:1 |
| `--accent-muted` | `#E98070` | 对背景 6.62:1 |
| `--series-1` | `#E0604F` | 对背景 5.06:1 |
| `--series-2` | `#669EAA` | 对背景 5.98:1 |
| `--series-3` | `#C1BE8B` | 对背景 9.35:1 |
| `--series-4` | `#879B85` | 对背景 6.0:1 |
| `--series-5` | `#76749E` | 对背景 4.05:1 |
| `--series-6` | `#AF5B5E` | 对背景 3.81:1 |
| `--series-7` | `#92B7B0` | 对背景 8.18:1 |
| `--series-8` | `#8E7782` | 对背景 4.34:1 |

