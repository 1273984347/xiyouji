# 交付门禁体系全量定义（85 槽 · L2 主题层 · W709 自 AGENTS §4.2 迁入·W713 补正第 41 槽归组与标题同步·W751 补第 42 槽·W753 补第 43 槽·W768 补第 44 槽·W780 补第 45 槽·W809 补第 46 槽·W849 补第 47 槽·W860 补第 48 槽·W883 补第 49 槽·W961 补第 50 槽·W1045 补第 51/52 槽入标题并订正槽数 50 → 52·W1110 补第 54/55/56 槽并订正槽数 53 → 56·W1165 补第 64 槽并订正槽数·W1167 补第 65/66 槽并订正槽数 64 → 66·W1168 补第 67 槽并订正槽数 66 → 67·W1170 补第 68 槽·W1178 补第 69 槽并订正槽数 68 → 69·W1208 补第 70 槽并订正槽数 69 → 70·W1210 补第 71 槽并订正槽数 70 → 71·W1232 补第 72/73/74 槽并订正槽数 71 → 74·W1266 补第 82/83 槽并订正槽数 81 → 83·W1336 补第 84 槽并订正槽数 83 → 84·W1518 补第 85 槽并订正槽数 84 → 85）

> **📖 阅读契约（W709）**：查表型——改 site/、加门禁、动 verify_delivery.py 时按编号查；每条含完整口径与历史实证；编号与 AGENTS §4.2 摘要一一对应。
> **何时读**：门禁失败要懂原因 / 新增门禁要挂槽 / 复核某条防线范围。**读完你应该能**：说出任一槽位拦什么、豁免与基线在哪。

## 何时触发速查

| 组 | 槽位 | 主题 | 负样本锚点 | 失败排查 |
|---|---|---|---|---|
| 内容与同步类（1-5） | 1-5 | 六文档同步、范围漂移检测、A4 计数一致（EXPECT_A4 209 篇）、学术研究轨显式引用、A1 导航相邻性 | `tests/unit/test_w1461_pitfall_backfill.py`（验证栏证据）· `tests/unit/test_w1474_rebuild_segment_boundary.py` | 改文档/版本段后跑 `verify_delivery.py --scope docs`；看 FAIL 行尾的「跑 xxx 刷新」 |
| 结构与加载类（6-11） | 6-11 | docs 全量链接校验、sitemap 覆盖、CSP 漂移、数据漂移、内联脚本语法、CSS 结构平衡 | `scripts/mutation_lab.py`（X-3 变异测试台 38 条）· `generate_csp.py --check` | 内联脚本改动 → `generate_csp.py`；站点改动 → `gen_sitemap.py` / `_gen_search_index.py` |
| 声明与完整性类（12-15） | 12-15 | token 覆盖率、动效禁止清单、a11y 对比度、INLINED CSS 完整性 | 各 check 脚本 `--self-test` | `docs/agent/gates.md` 第 12-15 槽定义 + DESIGN.md §5 |
| 数据与一致性类（16-26） | 16-26 | Skills 索引一致性、索引健康、元信息块 v2、术语一致性、原著引文硬验证、动态链接门禁、治理文档维护契约、旁文档同步、图表静态自洽、数据内容一致性、SEO head | `check_citations.py` / `check_glossary.py` 自测 + 探针三件（`svg_text_contrast_probe` ×2 + `_w1266_render_legend.py`） | 新篇 → 引文/术语/元信息块三件；改 dashboard → 探针刷新 + KPI 68 槽 |
| 编号与质量防线类（27-64） | 27-64 | W 号区间字面量、可视化可引用性、色盲安全、窄屏降级声明、文档口径体检、CLAUDE.md 速查层完整性、head 内容合法性、CSS 变量引用、声明分隔、孤立选择器、kpi-card 基类、页面内嵌残留标记、故事内时间线双源同步、chapter_stats 双源同步、AGENTS 分层完整性、根级脚本覆盖、目录文档新鲜度、搜索索引新鲜度、性能影子槽、朱砂实底限额、GSAP 写法机检 | `mutation_lab.py`（38 条）· 各脚本 `--self-test` | `check_doc_sync --gate`（口径块/漏 add）；`gen_folder_docs.py --refresh`（目录新鲜）；`_gen_search_index.py`（搜索索引） |

## 分层验证（L0–L6·移植 stock-scanner「L0–L10 分层·不可跳级」·W1479）

> **原则**：门禁按「**快 → 慢、便宜 → 贵**」分层，**不可跳级**（上一层的漏检会被层间夹带放大）；
> 门禁与 pytest **必须串行**（并行会互相污染工作树）。stock-scanner 为 L0–L10（11 层）；
> 本仓合并为 **7 层（L0–L6）**——对应关系见末列。

| 层 | 内容 | 命令入口 | 前置（须先过） | 对应 stock-scanner |
|---|---|---|---|---|
| **L0 语法** | py_compile / ruff（.py）；`node --check`（.js） | `py -3 -m py_compile` · `py -3 -m ruff check` · `node --check` | 无 | L0 语法 |
| **L1 快检** | 文档面门禁（`--scope docs`） | `py -3 scripts/verify_delivery.py --scope docs` | L0 | L1 快检 |
| **L2 同步** | stats / docs_index / rebuild_section / folder_docs / search_index / CSP | 各重建脚本（见本文件「真相源与生成物」节） | L1 | — （stock 无独立层） |
| **L3 渲染与探针** | 探针三件（body/graphic 对比度 + 渲染档案） | `node scripts/svg_text_contrast_probe.js …` · `_w1266_render_legend.py` | L2 | L2 渲染 |
| **L4 全量 verify** | 85 槽全量（`--scope full`） | `py -3 scripts/verify_delivery.py --scope full` | L3 | L3–L6 打包 |
| **L5 单测** | pytest tests/unit（含 W1461/W1474 判据、C7 体积窗） | `py -3 -m pytest tests/unit -q` | L4 | L7–L8 打包 |
| **L6 CI 预演** | `ci_sim`（重生成、两个口径探针、工作树干净断言） | `py -3 scripts/ci_sim.py` | L5 | L9–L10 打包 |

**为什么不可跳级**：L1 省掉 → L4 才红（贵）；L2 省掉 → L4 口径块/索引红（连锁）；L3 省掉 → L4 第 80/82 槽判「探针报告陈旧」fail-closed。

**对应关系**：stock-scanner 的 L0–L10 切得更细（分层是它对「大仓 + 多服务」的细粒度）；本仓只有单站单仓，7 层已够——**移植的是「分层 + 不可跳级 + 串行」三条原则**，不是层数。

## 真相源与生成物（W1479 立·W1520 自 RULES.md §1.5 迁入）

> **病根**：改生成物不跑真相源（门禁一跑就红、还得回滚）；或改真相源忘了重建（C4-f 漏 add 判据拦）。

| 是什么 | 真相源 | 生成物 | 重建命令 |
|---|---|---|---|
| 文档正文 | `docs/**/*.md` | `site/reader/**/*.html`（+ nav 注入） | `py -3 scripts/build_reader.py` |
| 文档索引 | `docs/` 目录实存 | `docs/INDEX.md` | `py -3 scripts/docs_index.py` |
| CHANGELOG 段 | spec `changelog_body` | `CHANGELOG.md` | `py -3 scripts/rebuild_section.py --batch W#### --spec … --apply` |
| 文件索引 | 仓库实存文件 | `scripts/output/file-index.md` | 同上 |
| 搜索索引 | `docs/` + `site/` | `site/data/search-index-docs.js` / `search-index-zh.js` / `site/en/search-index-en.js` | `py -3 scripts/_gen_search_index.py` |
| sitemap | `site/` 页集合 | `site/sitemap.xml` | `py -3 scripts/gen_sitemap.py` |
| CSP 哈希 | 站点内联脚本 | 各页 CSP meta（`generate_csp.py` 写） | `py -3 scripts/generate_csp.py` |
| 统计 | 磁盘实算 | `scripts/output/stats.json` | `py -3 scripts/stats.py --w W####` |
| RSS | reader 页集 | `site/rss.xml` | `py -3 scripts/gen_rss.py` |
| 归档滚动 | 超限 CHANGELOG 段 | `archive/docs/CHANGELOG-ARCHIVE*.md` | 收官链 `batch_closeout.py` |
| 对比度探针报告 | 页面渲染结果 | `scripts/output/svg_text_contrast_report.json` / `_graphic_report.json` | `node scripts/svg_text_contrast_probe.js` |
| 渲染档案 | 页面渲染实况 | `scripts/output/chart-legend-render-audit.json` | `py -3 scripts/output/_w1266_render_legend.py` |

**铁则**（编目形态用连字符——数字编号会被「编号条目数」对拍误计为门禁条目）：

- **生成物一律不手改** —— 改它们 ⇒ 改真相源后重跑对应重建命令。
- **改真相源 ⇒ 必须重建 + `git add`** —— 忘了重建，第 73 槽（reader/RSS 新鲜度）/ C4-f（漏 add）会判红。
- **改 `docs/03` `docs/04` 增篇 ⇒ 连带一排**：`stats.py` → `docs_index.py` → `build_reader.py` → `gen_rss.py` → `gen_sitemap.py` → `_gen_search_index.py` → `generate_csp.py` → `gen_folder_docs.py --refresh` → 探针三件（`svg_text_contrast_probe` ×2 + `_w1266_render_legend.py`）。**漏哪个都会在 verify 里红**。

## 完整定义

以下为 AGENTS §4.2 原文全量（W709 迁入·仅按组分节·W713 补正：第 41 槽归组+速查表 4 处截断/缺字+标题 40→41）：

### 4.2 交付门禁体系（verify_delivery.py，pre-commit 强制）

> **pre-commit 钩子链（`.githooks/pre-commit`·W1397 根修后为唯一权威提交门禁）**：① gitleaks 敏感信息拦截（不可用则显式 WARN）→ ② `verify_delivery.py --scope auto`（下列 1–85 槽）→ **③ `check_no_brand_refs.py` 品牌字面量守卫（W1421 上提·fail-closed：退出码 1=有新增命中 / 2=判据未执行，两者皆拦）** → ④ 提交前三问提醒 → ⑤ 领先未推送提醒 → ⑥ 残留件计数。
> **为什么 ③ 要上提（W1421 实证）**：该守卫此前**只在 CI `security.yml` 跑**，本地提交面不跑 ⇒ W1412 在 CHANGELOG/归档/台账/spec 写下宿主机品牌字面量时本地全绿，攒 18 笔后才在推送时判红。「判据存在但不在提交面」等于拦不住，与「把纪律变成提交前判据」的取向相悖。
> **存量基线**：`scripts/output/_brand_refs_baseline.json`（10 条·禁改面历史文献：CHANGELOG 历史段 / archive 归档 / 台账历史行 / 历史批 spec）。判据仍是**零新增**——按「文件 + 归一化整行」指纹放行，换一句话写同一个词照样判红（基线不是文件白名单）。

### 内容与同步类（1-5）

1. **六文档同步**（核心 2 硬门禁：CHANGELOG.md + HANDOVER.md 必须含当前 v/W——期望版本由 verify_delivery 动态取自 CHANGELOG 现役版段，dukou-engine.html 页脚降级为新鲜度 WARN（W518 起）；辅助 4 仅 WARN：README / STRUCTURE / 项目说明 / file-index）
2. **范围漂移检测**（html 最高 W ≤ 文档+归档最高 W）
3. **A4 计数一致（EXPECT_A4 字面量「209 篇」）** + **A1-A6 真实计数（六板块顶层 .md 磁盘计数 == README「共 N 篇」声明，当前 N=632<!--stats:a1_a6_docs-->；W1050 起 README 无声明时 fallback 对拍 AGENTS §1 同款 stats 标记值，两处都缺才 WARN——防豁免致校验静默失明）**
4. **学术研究轨显式引用**（105 篇）
5. **A1 导航相邻性**（上一回=N-1·下一回=N+1）

### 结构与加载类（6-11）

6. **docs 全量链接校验**（lint_links 0 broken·W699 扩自 docs/01 至 docs 全量·W700 五改后内建五豁免=fenced+inline code 去噪/git check-ignore 本地产物/archive 冻结档/POSIX 根绝对路径跳过/_w588_ce.html 快照件）
7. **sitemap 覆盖**、**site/data 回退模式**（两条共占第 7 槽·历史形态不拆以保 C2 三方对账不改）
8. **CSP 漂移**（generate_csp.py --check，877<!--stats:csp_covered--> 页哈希 0 漂移·页数随口径演进以实跑为准）——**重建操作规程（PRE-26·W742）**：reader/站点产物重建必须四连跑 `build_reader → inline_css → generate_csp → chapter-stats EMBEDDED 重灌`，缺一步即本门禁或第 40 门禁双源红（W737 实证：build_reader 直出无 INLINED·EMBEDDED 漏重灌）
9. **数据漂移**（check_data_drift.js；W563 扩展：site/data/json 部署副本逐字节对账 47 副本基线 + 页面副本引用存在性 + 副本路径形态解析回原件 + EMBEDDED 单源页页名↔同名原件回退——对账面 44→46 页/71→74 项）、**腐蚀/插件**（check_corruption.py）
10. **内联脚本语法**（check_js_syntax.js，node vm.Script 批量编译，含 EN 站）
11. **CSS 结构平衡**（check_structure.py，括号/引号/url 闭合）

### 声明与完整性类（12-15）

12. **token 覆盖率**（check_token_coverage.py，W493 转正：页面私有 `<style>` 块 UI 裸色——无豁免注释页必须 0、带 `e-track-exempt` 注释页 ≤ 登记 N；真裸 box-shadow 必须 0；INLINED 副本跳过，私有块识别靠 `<!-- INLINED CSS … -->` 标记配对〔W1022 订正：原文「`tokens.css —` 注释特征」为 W1019 已废的脆弱判据〕；**W1417 扩圆角裸值判据**：`border-radius` 只允许 `var(--radius-sm|md|lg|xl|pill)` / `50%` / `0` 三形态，其余判红——`50%` 与 `0` 是 R-1 已批准的**形态豁免**〔按值形态放行、非文件白名单·复核期 180 天·度量按声明计数输出 50%／0 处数〕；--self-test 10 例）；**W1423 再扩间距裸值判据（R-2 已批准）**：私有块内间距属性（padding/margin/gap 及单边/row-gap/column-gap）的每个 px 分量，只允许 ① 令牌值 ② 算式函数（calc/min/max/clamp）内的流式留白 ③ 1–15px 微调 ④ 负值 ⑤ 0，其余判红；**允许值从 `site/tokens.css` 现读**（不硬编码 ⇒ 加档自动生效、判据与令牌表不脱钩）；度量输出 流式/微调/负值 三类处数供复核
13. **动效禁止清单**（check_motion_ban.py，W493 转正：cubic-bezier 负值 / 360° 旋转 / animation infinite / parallax，白名单仅 .chart-loading/.chart-fade-in）
14. **a11y 全规则**（a11y_audit.py，W493 挂载·W1322 强化：E2-2 对比度 P0+P1=0 阻断，WCAG 2.2 AA 正文 ≥4.5:1；**全 40 条规则 P1 合计=0 锁**——原判据只解析 E2-2，其余 39 条 P1 无阻断位；W1322 修 12 条后上锁，P2/P3 不阻断）
15. **INLINED CSS 完整性**（check_inlined_css.py，W495 转正：data/EN 页 INLINED 标记块内容 ≥20KB——防 W493 式「224 页内联块被清空而 14 门禁全绿漏网」回归）

### 数据与一致性类（16-26）

16. **Skills 索引一致性**（W498 挂载·W562 退役：skills/ 目录经用户确认整体删除，门禁与 check_skills_index.py/sync_skills.py 同步退役，编号保留；4 个通用会话技能的用户级副本不受影响）
17. **索引健康**（check_index_health.py，W500 转正：file-index 段完整性/唯一性/最新段残留（豁免 W449-W463 损坏区·仅防新增）+ 方法论 README 双向覆盖（目录 md ↔ 索引链接·待创建占位 0）+ CHANGELOG 编号规则段上限 == 最新 W 段 + 治理文档引用一致性（文档规范.md scripts 引用存在性·verify 挂载脚本存在性）；W526 扩展：段倒序断言（豁免区外 W 号严格递减·防尾部追加）+ 段缺失检测（CHANGELOG 现役版段须均有 file-index 登记段））
18. **元信息块 v2**（check_frontmatter.py，W501 挂载：内容可信度轨——新文件（不在基线清单内）必须含血缘 + 核验状态 4 字段：生成来源（skill@commit 或 人工撰写）/生成模型（含「未记录」合法·禁编造）/生成日期 YYYY-MM-DD/核验状态三值枚举；基线 frontmatter-baseline.txt 冻结存量 611 篇豁免；口径见文档规范 §4.6）
19. **术语一致性**（check_glossary.py，W502 挂载：术语表↔dataset/glossary.json 双向同步（--generate 解析生成·禁手改）+ 人物称谓组规范词锚定（传递归一 圣僧→唐僧→玄奘·复合词掩码 心猿意马/金公木母黄婆）；基线 glossary-baseline.txt 冻结存量 303 篇 383 条豁免·只拦新增；口径见文档规范 §4.7）
20. **原著引文硬验证**（check_citations.py，W503 挂载·W737 扩为三检：① `> 原文引文（第N回）：“…”` 规范行对 dataset/text-search.json 去空白归一后精确子串命中；② `X道：「……」` 归属对白行必须命中原著全文（防虚构台词冒充实录——W737 实证「名句赏析」57 条中 31 条两语料均不存在）；③ 语料保真检：text-search.json 100 回与 source/原文/分回（剥抬头/截附录/去空白）逐回全等（BL-19/W691 权威源不变式·W737 实证修复前 100/100 回漂移）。豁免区=「原文全文」照录区 + 【文学演绎】标记区（§4.12）；gitignored 本地工作区（S2/S3/S4 等）不进门禁分母；--self-test 9 例（含语料篡改负样本）；任何未命中 = FAIL·存量引文行 = 0 无豁免；语法见文档规范 §4.8/§4.12）
21. **动态链接门禁**（check_dynamic_links.py，W459 挂载：解析页面 JS 内拼接生成的链接目标（A1_DOC_MAP 映射、EN source_doc 等）并对仓库路径存在性断言，补 lint_links 静态盲区，死链 = FAIL 阻断提交）
22. **治理文档维护契约**（check_governance_docs.py，挂载即生效：八项检查扫描六文档与 TODOS——历史段遭改写 / 现役值残留多份 / 尾部追加速记段 / 「最后更新」新鲜度（W518 挂载：头部滚动链与尾页脚历史链两处链首条目均须 == CHANGELOG 现役段·finditer 全量扫描），W781 转正 FAIL 阻断——2026-08-18 WARN 起步策略两月监测期满·转正时点 0 告警零成本切换（脚本本就 exit 1·此前仅 verify 侧 severity=warn 压制））——**W1411 检查 8 续接可见性**（用户 2026-12-04 令）：TODOS §一「进行中」↔ HANDOVER「当前在途 = 无|W####」↔ 台账在途行三方一致——解析与状态词表单源下沉 `utils/gate_common.py`（`parse_todos_active` / `parse_handover_inflight` / `is_inflight_status`，preflight 第 8 检同源）；台账在途但 git 已有批次标签提交的行按 W956「登记滞后」口径放行（浅克隆跳过该向），其余三向恒判：两处不同步 / 收官未删 / 在途未登记 = FAIL；`--self-test` 8/8（T4-T8 注入式五例：一致放行/未同步必红/收官未清必红/在途未登记必红/登记滞后放行）
23. **旁文档同步**（W526 挂载：.github/workflows/README.md 头部版本行（vX.Y.Z W###）== CHANGELOG 现役段 + 里程碑行 W450-W### 上限 == 现役 W，任一不符 FAIL——W499/W525 两次实证旁文档滞后漏网，verify 覆盖外盲区封堵）
24. **图表静态自洽**（W551 挂载：check_chart_data.py——R1 调用 d3.sankey( 必须引用 d3-sankey.min.js 且磁盘存在；R2 可见饼图系措辞（饼图/环形图/圆环图/Pie/Donut）×treemap 实现×无弧形实现 = 错配。源自 W550 截图审查实证的 10 页桑基空渲染与 4 组饼图错配；需真实渲染的遮挡/空带/溢出/桑基运行时由 scripts/check_screenshot_gates.js 动态门禁覆盖（挂 screenshot-review workflow，pageerror/sankey-typeof/溢出/reveal/画布遮挡五类））
25. **数据内容一致性**（W555 挂载，经用户确认：check_content_consistency.py --gate 第 25 门禁——W550 实证三类同页数字矛盾规则化：同实体对/同主语多值、图注数 vs 数组字面长、桑基去重节点数、案例数 vs 边数；--self-test 负样本 4/4；基线 content-consistency-baseline.txt 冻结 W554 人工裁决 4 条误报·只拦新增；L2 站-dataset 对账与 L3 语义判读为报告型见 W554 审计报告）
26. **SEO head**（W630 挂载，经用户裁决：check_seo_head.py 第 26 门禁（slot 自 W591 预留·脚本 W591 建置）——og:image/canonical 全页覆盖·JSON-LD 内联有效·hreflang 配对（89 对）·sitemap 集合一致；876<!--stats:seo_scanned--> 页扫描（site 全树减两个模板壳·W702 校真）；SEO head 属静默腐烂面（W628 实证同族：W575 字面量腐烂 52 批无人察觉））

### 编号与质量防线类（27-47）

27. **W 号区间字面量**（W628 挂载，经用户指令防复发：check_w_range_literal.py 第 27 门禁——根因=外部综述照抄 README 过期字面量「W001-W575」（W628 审计叙述面 9 处漂移）：现役叙述面（README/STRUCTURE/CONTRIBUTING/新Agent启动Prompt/00-导读/方法论 README/workflows README/agent-web README）中「W001-Wxxx」覆盖上限字面量终点必须等于 CHANGELOG 现役 max W（含「对应」映射规则与「tier2」归档描述豁免·非 001 起始历史区间不在范围）+ CITATION.cff version 与现役版本同步；--self-test 负样本 4/4；历史段/级联自维护面豁免）
28. **可视化可引用性**（2026-10-02 经用户裁决挂载·第 28 门禁：check_citability.py——B-6 第一步·slot 自 W638 预留·来源 W636 缺口发现/W637 升级路径/W638 出处四字段收编。**批准开工=反转 B-6 三次「登记不开工」裁决，已在 registry 记账**。扫描区=`<div id="dataSource">` ∪ 含「数据源：」的字符串字面量（fetch/EMBEDDED 两态都收）；四项判据 C1 数据路径+版本 / C2 生成脚本+参数（**排除构建工具引用 inline_css.py·w334_font_subset.py——二者在 86/86 页命中，系 v1.0 草案假阳性源**）/ C3 引用格式任一锚点（报告另分 L0-L3 级）/ C4 下载入口或 EMBEDDED 声明；D1 范围仅 site/data 86 页；形态=WARN+基线冻结（scripts/output/citability-baseline.txt·首跑 344 行/missing 326·C1 2/86 C2 9/86 C3 1/86 C4 6/86）·基线外新增违规 FAIL·存量转 FAIL 时点=D4「missing 收敛至阈值以下」不预设日期；**判据类门禁必须先跑全站形态普查再写正则**（W638「存在性对≠分级对」的门禁侧教训）·--self-test 6 例含构建工具回归用例
29. **色盲安全**（check_chart_colorblind.py --gate，W653 挂载·PD-1a·D-6 裁决 WARN+基线冻结：Machado 二型模拟+CIEDE2000·ΔE<10 成对检查·基线 17428 对冻结、基线外新增 FAIL·口径=light 静态（暗色 computed 态归 PD-4）·wrapper 防静默跳过）
30. **窄屏降级声明**（check_chart_degrade.py，W654 挂载·PD-1b §4B 选型章配套：site/data 每页须声明 chart-degrade: stacked|scroll-x|simplified|n/a·静态解析不启浏览器·86 页声明全落·wrapper 防静默跳过同前）
31. **文档口径体检**（check_doc_sync.py，W663 挂载：五类反向对拍——C1 README 抬头 ≡ CHANGELOG 顶段三元组 / C2 交接头链链首 ≡ 顶段 / C3 AGENTS §4.2 门禁清单上限 == verify 实况最高槽位 / C4 近 15 提交 W 号 ⊆ 版段 ∪ 对账表登记（docs/00-导读/W批次编号对账表.md·D2 裁决：登记即豁免·W720 起现役段须有对账表「表格行」认领——预留豁免 bullet 不算认领·动工前未登记主提交即红）/ C5 聚合数字对账（W703·用户方案 A+C 修正形态：18 式高危聚合句式 × 现役叙述面〔README/STRUCTURE/AGENTS/项目说明全文+CHANGELOG 仅口径块行·AGENTS 版本脚注剥离〕vs scripts/output/stats.json〔scripts/stats.py 磁盘实算·实体化 tracked·每键 value/domain/introduced_by·改口径批次须同批 --w 刷新〕·基线/首跑时点值靠句式表设计豁免·新聚合量先登记 stats.py META）+ C5b 数字实体标记对账（治理文档现役关键数字 <!--stats:KEY--> 前置数字==value·键未登记 fail-closed·W704）+ C5c 裸聚合数字 NOTE 报告型（标记/句式覆盖外·起步策略收敛后转 FAIL·W704）+ C5d stats 实算对账（scripts/stats.py --check 零差异恒跑·「检查过零差异」机器背书·漂移未刷新当场 FAIL·W718 挑刺第十六次挂载）；行级豁免标记 <!--doc-sync:exempt 原因-->·浅克隆跳过 C4·C4-f 文件清单入库对账（W723：现役段「文件」行路径 ⊆ HEAD 树 ∪ staged 且无工作树残留·手工编辑件漏 add 的唯一防线·缺行/无路径 token 记 NOTE）——**W813 覆盖面扩面**：路径 token 正则原只认 10 类后缀（.py/.js/.mjs/.md/.json/.cff/.txt/.html/.css/.xml/.yml），.ts/.tsx/.cjs/.jsonl/.yaml/.toml/.ini/.cfg/.sh/.ps1/.csv/.svg/.example 被**静默滤除**——而滤除即「不被校验」，实测 W808 段声明 34 项只被认 5 项（丢弃 29 项·全为前端件）·「漏 add」防线在纯前端批上等于不存在（负样本对照：.py 判红、.ts 放行）；现已扩至仓内实际存在且会被手工编辑的文本类后缀（二进制资产不列·「文件」行只登记手工编辑件）·--self-test 20 例（18→20：新增 T19「.ts 漏 add 必红」+ T20「多扩展名覆盖面回归锁」）——**W830 C5b 扩展面（本批根修）**：原扫描域仅 README/STRUCTURE/AGENTS/项目说明/CONTRIBUTING/统计口径说明六件，`docs/11-方案报告/` 现役报告与 pytest.ini 的 stats 实体标记无任何对账——W830 审查实证两处过期漂移均无门禁兜底（系统架构方案 report_docs 字面 30 vs 现役 37；pytest.ini 头注 collected 602 vs 时点值见 W830 段）；扩展面 = `pytest.ini` + `docs/11-方案报告/*.md` 根层（**非递归 glob·计划方案/ 子目录刻意除外**：计划件为时点快照，其引用的基线数字随批次冻结，同 CHANGELOG 历史段纪律禁回溯改写，由计划自身「聚合数字当批现测」条款在开工批复核——T04 AC-07 34/35 vs 现役 37 实例），**只跑 C5b 标记对账、不跑 C5 句式白名单与 C5c 裸数字**（辅助叙述面宁窄勿误·主叙述面不变）；建置即红实证（先红后绿：扩展面纳入当场抓出系统架构方案 30≠36 → 订正后转绿）；自测 22/22（T21 扩展面标记失配必红 / T22 一致放行·双向锁）；`scripts/stats.py` 同批新增 `pytest_collected` 键（`pytest --collect-only -q` 实算·fail-closed：pytest 不可用/收集失败即 FAIL·禁静默写坏 stats.json·与「不允许从未运行的门禁存在」铁则同族））——**W1287 CI 侧产物面机器化**：CI 的 Delivery Gate 前加「工作树干净断言」（git status --porcelain 非空即红）⇒ 任何 CI 步骤改动了入库文件而未还原**当场红**，不再以「漏 add」形态延后到门禁阶段才报出（症状离根因远·排查成本高）；配套 scripts/ci_sim.py --ci-steps 在本地复现 CI 的前置步骤序列（重生成产物 → 探针现跑 → 还原 → 干净断言）且 worktree 改 LF 检出对齐 CI blob ⇒ 本地可提前暴露 CI 侧缺陷（E-308/E-309）。——**W1145 归档读取面根修（用户批准）**：C4 的归档登记面原硬编码两个主档（`CHANGELOG-ARCHIVE.md` / `CHANGELOG-ARCHIVE-tier2.md`），W995 按 W 段拆分出的 `CHANGELOG-ARCHIVE-tier2-W400-W559.md` 等**分册不在读取面** ⇒ 并行批提交提到 W492（其段在分册内）被误判「无 CHANGELOG 段且未登记」⇒ 集合改 glob 通配 `archive/docs/CHANGELOG-ARCHIVE*.md`（含未来分册·集合语义顺序无关）；回归锁 `tests/unit/test_w1145_archive_glob.py` 2 例（分册在读取面 / W492 段可被识别）——**W1151 台账归档面同型根修**：C4 注册集合原只读现役台账（`docs/00-导读/W批次编号对账表.md`），与台账腾窗纪律（W960·archive_ledger_rows 迁最老行入 `archive/docs/W批次编号对账表-ARCHIVE.md`）互搏——W1147 批为满足 C4 重建的 W1085 行被下批腾窗迁走后，已入库提交（ebbc06bd/a0787d65）信息里的 W1085 即假红 2 FAIL；根修 = 注册集合读两面（现役表 ∪ 归档表 glob `archive/docs/W批次编号对账表*.md`·同 W1145 CHANGELOG 侧同型根修）；「未登记必红」语义不变（真未登记号两面皆无仍红）；回归锁 `tests/unit/test_w1151_c4_archive_table.py` 3 例。
32. **CLAUDE.md 速查层完整性**（check_claude_md.py，W667 挂载：C1 指针文件存在性 / C2 章节锚点对拍（§N 节标题 + §N-M 节内条目）/ C3 行数 ≤60 / C4 正文禁漂移字面量（现役版本/W###/W 区间·元信息块血缘行豁免）——防速查层断链与数字腐烂；--self-test 7 例）
33. **head 内容合法性**（check_html_head_content.py，W672 挂载·WP-1.3：head 区间按序剥离 script/style/noscript 内容与注释后只允许 head 合法开标签（title/meta/link/style/script/base/noscript/template）——防 W657 式注入器把 body 内容写进 </head> 之前（foster parenting 视觉侥幸·源码畸形·50 页实证，W672 WP-1.1 移位根治）；--self-test 2 例）
34. **CSS 变量引用**（check_css_var_refs.py，W672 挂载·WP-1.4：style 块内无 fallback var(--x) 必须命中已知定义集——tokens ∪ 同文件 style 块 ∪ 内联 style 属性 ∪ JS 文本（扫描器 3 宽口径·--chain-color 运行时定义豁免）——防未定义变量 computed-value invalid 静默失效（616 处/62 种/62 文件，W672 WP-1.2 映射根治）；--self-test 2 例）
35. **声明分隔**（check_css_decl_separators.py，W673 挂载·WP-2.6：CSS 缺分号=整条声明静默丢弃（442 处实证）——剥注释后换行形态+同行双通道判定·规则末条豁免（W673 WP-2.3 机械修复归零）；**W1415 补第三通道「开规则行末缺分号」**：`{ ... prop: value` 同行起手且末缺分号、下一非空行仍是声明者此前整类漏判（实测 2 页 ZH/EN 镜像真实失效：圆角与 padding 同时被丢弃），判定函数 `_open_tail_defect` 与换行形态同豁免口径；--self-test 6 例）
36. **孤立选择器**（check_css_orphan_selectors.py，W673 挂载·WP-2.6：残缀行与后继规则拼成错误后代选择器致规则静默死亡（84 命中+130 连带=214 行删除实证）——逗号结尾合法列表豁免（W673 WP-2.4 修复归零·.detail- 族考古无果删除）；--self-test 2 例）
37. **kpi-card 基类**（check_kpi_card_base.py，W673 挂载·WP-2.6：W557 基类被 W563 洗掉 122 页裸奔的双保险复发防线——C1 system.css 含全局 .kpi-card 别名基类 + C2 使用页 INLINED 块含该规则（link 直引 system.css 豁免·模板壳排除）；--self-test 2 例）
38. **页面内嵌残留标记**（check_embedded_stale_markers.py，W693 挂载·W692 报告 A-01 用户裁决：json 副本修复批的 EMBEDDED 双路径回归防线——修复前旧值即标记（万圣公主遗物/白虎洞/中将级/STD：/六耳/芭蕉扇钉耙旧措辞/佛位/流沙河/稀柿同/geo3d 旧章值/13d/词牌分布/21 位说话者/708441 共 17 组·新增双路径修复随批登记标记），任一标记在作用域页面命中即 FAIL；--self-test 注入式负样本 2 例）
39. **故事内时间线双源同步**（check_story_timeline_sync.py --self-test 三负样本，W695 挂载·第 39 门禁：六轮外审 P1-4——timeline.py KEY_EVENTS 与 site/data/story-timeline.html EMBEDDED_DATA 为人工同步的机器防线：逐条比对 chapter/event/characters/顺序 + phase 区间映射；失配即 FAIL 阻断；改锚点须同批重灌页内嵌副本并重跑 generate_csp）
40. **chapter_stats 双源同步**（check_chapter_stats_sync.py --self-test 两负样本，W699 挂载·第 40 门禁：chapter_stats.py 系纯 regex 确定性分析——重跑生成器为真值与 chapter-stats.html EMBEDDED_DATA 全量比对，gitignored 本地 json 不作基准使校验器 CI 可复现；漂移即 FAIL 并按 W691 规则重灌页内嵌副本）

41. **AGENTS 分层完整性**（check_agents_layers.py，W709 挂载·BL-24：L1 摘要层与 L2 主题层结构防线——C1 L2 三件存在含契约 / C2 编号三方对账（AGENTS §4.2 摘要 == gates.md 条目 == verify 实况最高槽位）/ C3 AGENTS 行数上限 ≤450 / C4 指针目标存在；--self-test 5/5；BL-24 搬迁后本文件即 §4.2 全量真身，本条即第 41 槽真身·W713 自「附」节归组）

42. **根级脚本覆盖**（check_script_coverage.py，W751 挂载）：scripts/ 根级非 `_` 前缀脚本的「有没有机器会跑它」防线（数量随批演进·以磁盘实算为准）——覆盖口径=**四面引用任一**（① tests/** 专项/E2E ② verify_delivery.py 门禁调用 ③ .github/workflows/*.yml ④ Makefile），四面皆无者必须在 `scripts/output/script-coverage-baseline.txt` 显式登记并注明四类之一（①一次性/取证/人工审阅 ②会话直接执行 ③发布链/CI 编排 ④浏览器/布局）。C1 新增脚本四面无引用且未登记=FAIL（新增漂移即拦）；C2 基线陈腐行（脚本已删/重复行）=FAIL；C3 fail-closed 下限（脚本 ≥50 / 覆盖集 ≥15 / 豁免集 ≥10，防解析面塌陷成全绿空真）。建线取证：普查前 46/101 四面无引用（含 new_page.py 页面脚手架 / embed_json.py 嵌入器 / slice_screenshots.py 切片器——三个直接生成或改写站点产物的工具既无专项测试也不被任何门禁点名），本批补三件专测 + 根级 import 冒烟层后 → 67 四面引用 / 36 登记豁免 / 0 FAIL。**判据收窄说明**：原拟用 `--help` 冒烟，普查发现 17 个脚本忽略 `--help` 直接跑主逻辑（如 inline_css.py 真重写 857 页行尾、export_design_tokens.py 真改 generated 日期）+3 个直接跑全量主逻辑，故 CLI 契约面不入门禁，仅留 import 面；--self-test 5/5）

43. **可视化数据断言**（check_chart_values.js，W753 建立·判据类门禁先普查后定阈·挂载与 verify_delivery 同批）：87 个 site/data 可视化页的「**页面真实渲染结果 ↔ 页面数据源**」一致性防线——W753 取证：第 24 槽只做静态文本自洽、tests/unit/test_d3_data_processors.py 是「用 Python 重写 D3 逻辑」的模拟测试（不验证真实渲染）、截图审查只看布局，故 W676 批次的数据装载族缺陷只能靠人工发现。口径=Playwright file:// 直开（禁起本地服务）+「图元数 + KPI 文本」双签名稳定等待（W753 教训：只数元素会采到 count-up 中途值·实测 chapter-stats 采到 96/100）逐页真实渲染，五判据：V1 无 pageerror（数据装载失败第一信号）/ V2 视图非空（图表容器图元·2D 画布像素·Three 场景子对象·表格行·DOM 数据项任一 > 0——防「数据没装上但不报错」空图）/ V3 数据量级自洽（best-fit 数组长度 L 与图元数 S 满足 S/L ≥ 0.5；全站普查干净页比例 p00=0.82·p05=2.8，阈值为远端下限）/ V4 KPI 可复算（[data-value]/.kpi-value/.kpi-card .num 类数字须由数据源复算：数组长度/字段 sum·max·mean·uniq；与可复算计数型标量差 <2% 而不等 = 近失配 FAIL；完全对不上记 na 缺口，禁静默跳过）/ V5 数据源四要素（复用第 28 槽 C1-C4 口径·缺失只计缺口不 FAIL）。形态=基线冻结（scripts/output/chart-values-baseline.txt·87 页 × 6 项 = 522 行·基线外新增/回归/图元数跌破基线 50% 恶化 = FAIL·基线缺失拒绝通过）+ 缺口报告（na 逐页逐条进 chart-values-report.json）+ fail-closed（探针异常/超时/未产出结果 → PROBE 与 V1-V5 全 FAIL）+ 汇总行 `---- 第 43 门禁 可视化数据断言：N FAIL ----`；W753 首跑 0 FAIL·0 probe_error（耗时与逐页缺口为时点快照·不入判据文档——现势见 chart-values-report.json 与基线文件·A-T02-01 收敛）；--self-test 12 例注入式（空图/错值近失配/量级错配/探针异常/基线内不红/基线外必红/恶化必红/无视图意图记 na/缺口记 na）+ tests/unit/test_visualization_data.py 18 例 + tests/e2e/test_visualization_assertions.js 六族真渲染抽样）

44. **英文站 CJK 校验**（validate_en.py --all，W768 挂载·W760 F-3 收口）：site/en 全站 138 页「script CJK=0 + chrome CJK 白名单」防线——W760 实证：`HANDOVER`/`V2可视化维度方案` 宣称「138 个 EN 页通过 validate_en.py」，但此前三入口零接线（verify/CI/Makefile 均无）+ 被第 42 槽豁免基线豁免，6 页违规（search 内嵌中文语料 5458 CJK + chart-design 132 / chapter-stats 102 / methodology-matrix 48 / character-appearance 35 / relationships 1）长期在绿。本槽=接线 + 6 页整改完成态：`--all` 批量模式（OK/FAIL 汇总行 `EN validate:`）；豁免区=`/* SEARCH_INDEX:BEGIN */…/* SEARCH_INDEX:END */` 包裹的全文检索语料索引（引用语料区·与第 20 槽「原文全文」豁免同类）；5 页整改=zh→en 字典全域转形（chart-design 126 对 / methodology 32 对 / appearance 35 对·自映射保行为）+ 第 N 回→Chapter N + 四角标签键值化 + 调试串英译；第 42 槽基线移除 validate_en 豁免行；单页模式输出与旧版逐字节兼容（对拍留档）；CI 侧经 verify-delivery job 生效

45. **目录文档新鲜度**（check_folder_docs.py --gate，W780 挂载）：全仓在管目录（gen_folder_docs@W779 口径·245 个·治理树 docs/10-11 整体与 docs/01-06 顶层豁免）的「INDEX.md 逐文件清单 ↔ 磁盘实况」对拍防线——W779 落地即登记的漂移面：INDEX.md/README.md 是生成时点快照，目录增删后清单过期且无机器防线。五判据：C1 两件套在位（新目录未跑生成器即拦）/ C2 子目录清单（成员+计数）/ C3 文件清单（跨分组成员并集+计数）/ C4 H1 标题==目录名 / C5 目录文档未被 LFS 托管（W1214 立·索引 blob 口径：CI 侧 actions/checkout 默认不拉 LFS 真身⇒指针文本不可读⇒C2 连带判红而本地恒绿；判据读索引而非工作树才能本地提前发现）；README 正文豁免（数字声明带「生成时点」时点限定·非现役谎报·文档规范 §4.9 形态）；清单算法 import 生成器模块（GOVERNED_SKIP/in_scope 已提升模块级——单一事实源·生成器改口径门禁自动跟随）；跨平台纪律=pitfalls「latent 三问」合规（名字符串码点序比对·零 os.name/盘符/大小写语义断言·负样本合成树两平台可判）；--self-test 7 例注入式（1 正 6 负：fresh/增文件/删文件/增子目录/缺件/手改清单/H1 漂移）+ tests/unit/test_folder_docs_gate.py 16 例；修复路径=gen_folder_docs **--refresh**（按「生成来源：gen_folder_docs.py」元信息标记判所有权·仅重写生成物·人工维护件自动跳过——防 --force 误轰根 README.md 等手工档）；大小写冲突目录豁免（目录已有 INDEX.md 等变体→生成器 NTFS 覆写守卫不管理·gen.case_collides 按 listdir 真名小写判定两平台同构·W780 首跑实证 docs/ 目录 Windows 红 C2/Linux 红 C1 的分歧形态）；同批顺修 gates.md 速查表 27-42 存量漂移（43/44 槽挂载时漏更）

> **相邻无编号段「入口索引」**（gen_entry_map.py --check，W1374 挂载·执行位紧跟第 45 槽）：判定 `scripts/ENTRY-MAP.md` 与 `scripts/output/entry-map.json` 是否与实况一致——入口面取七类（门禁注册 / CI workflow / git 钩子 / Makefile 目标 / 脚本互调 / 单测引用 / 文档提及），按优先级各归一类。**触发场景**：新增/删除脚本、改动某脚本对另一脚本的引用、改 Handover 等治理文档提及面。**为何无编号**：给 39 个既有槽顺延重编号要改 CHANGELOG 与全部文档引用，风险远大于收益；本仓另有 18 个无编号 Gate 段同形态，故不做编号（`gate_count` 仍取「第 N 槽/门禁」max=84 不变）。**修法**：`python scripts/gen_entry_map.py` 后 `git add scripts/ENTRY-MAP.md scripts/output/entry-map.json`；**防假绿**：末行汇总 `---- 入口索引门禁：N FAIL / N 脚本 ----` 必须出现（缺行=未真正执行）；`--check` 输出不含时间戳，同输入必得同一字节（可幂等对拍）；单测 `tests/unit/test_gen_entry_map.py` 4 例。
46. **搜索索引新鲜度**（check_search_index_fresh.py --gate，W809 挂载）：站内搜索「页面内嵌索引 ↔ 生成器实算」对拍防线——W807 实证：索引自 2026-09-16 前后停更（771 条仅含 61 篇 doc 条目 + 9 条链接仍指向已改名的 `docs/11-报告复盘/` 致 GitHub 侧 404），W807 刷新（doc 61→111·失效目录引用 9→0）并把生成器恢复常驻，但**刷新动作本身无机器防线**——任何内容批次改 `docs/` 或 `site/` 后忘重跑生成器，索引即静默陈旧（用户搜不到新文档·老链接点不开）。四判据（W1317 拆 docs 共享件）：C1 三件索引数据件（docs 共享件 + zh/en 分语言件）与两页外链引用在位（`SEARCH_INDEX:BEGIN/END` 标记对齐全·共享件须先于本语言件加载·缺件即 FAIL——索引被手删则站内搜索退化为「无命中」而无人察觉）/ C2 docs 共享载荷 == 实算载荷 / C3 zh 页载荷 == 实算载荷 / C4 en 页同；逐条对拍（kind/标题/分类/摘要/URL/关键词·禁字节串比对——JSON 序列化细节变化会致假红）；期望载荷由 `scripts/_gen_search_index.py` 的 `build_indexes()` **纯计算**得出（W809 函数化：原实现 import 即写盘·门禁无法安全复用——函数化是挂槽前置；门禁只读不写，刷新动作 = `python scripts/_gen_search_index.py` + 重算 CSP 哈希）；fail-closed（jieba 缺失则 kw 退化为逐字·期望载荷不可信 → 报「环境缺依赖」并 FAIL·禁静默跳过假绿·与第 31/45 门禁同族纪律）；跨平台纪律=比对基于 JSON 值与路径字符串（零 os.name/盘符/大小写语义断言·负样本合成树两平台同构）；--self-test 7 例（1 正 6 负：一致/缺共享件/缺页面外链/外链顺序错/少条目/共享件字段漂移/常量名错位）+ tests/unit/test_check_search_index_fresh.py 5 例
47. **性能影子槽**（check_perf_shadow.py --gate，W849 挂载·W828 备料件 §五 单列审批项落地）：性能防线的「本地可见化」槽——perf.yml 是唯一性能门禁（Lighthouse CI · desktop 预设 · 5 URL · 3 runs · LCP ≤4000ms / CLS ≤0.3 / TBT ≤300ms·3D 页 12000/900），但它**不在 pre-commit 路径上**（要 Chrome + @lhci/cli、5 URL × 3 runs 是分钟级），且 CI 结果从未回流成仓内基线——于是「这次提交有没有让页面变慢」在每次提交时都没有数据可答。本槽按 W828 §五 的约定只做三件事：**挂槽、攒样本、不判红**。采六项静态成本代理（每页）：`html_bytes` / `head_bytes` / `inline_script_bytes`（无 src 的脚本内容字节）/ `local_dep_bytes`（本地外链依赖实测字节）/ `remote_refs`（外域引用条数）/ `blocking_head_refs`（head 内同步脚本 + 非 print 样式表），全部零依赖可算、跨机器同值。**为什么不直接跑 LHCI**：pre-commit 每次提交都跑，分钟级 + 依赖浏览器的门禁会被绕过；影子期要的是同口径连续样本，而 CI 的 LCP 受 runner 冷启与网络抖动影响、单点不可比；真数不另立口径——`--ingest .lighthouseci/assertion-results.json` 把 CI 的 LCP/CLS/TBT 并进**同一批样本**的 `lhci` 字段。**唯一会红的判据 C1**：perf.yml `collect.url` 的 5 页必须真实存在（缺页=CI 必 404 的真断链，不是阈值判断）；其余数字只记录。基线 `scripts/output/perf_shadow.json` 按批累积（同批重跑覆盖不重复追加），满 10 批后由用户单独裁决阈值（3D 页单独分档）——本槽**不设阈值、不碰体积预算**（html 50 KB 旧预算与现役单页均值 107.9 KB 矛盾，挂上去要么立刻红要么等于承认预算失效，故不采用）。**实测教训（自测首跑暴露）**：属性解析只认 `key=value` 会丢掉 `defer`/`async` 这类布尔属性，首个版本把 index.html 的三个 defer 脚本全算成阻塞 → 基线从第一笔就不可信；现按「布尔属性也收」解析，并在自测里锁死 defer / media=print 不计的语义。--self-test 7 例（解析三面 / 缺页 / 记录去重 / ingest 落位 / 汇总行 / 缺页判红负样本）

48. **计划方案合规槽**（check_plan_template.py --gate，W860 挂载·用户 2026-10-22 明令「探针进门禁」）：docs/11-方案报告/计划方案/*.md 对《任务计划、执行与经验沉淀系统提示词（AI Agent 专用版）》的**结构符合性**防线——判据表（32 项结构判据）复用 scripts/plan_template_review.py（W857 复核批产出），本槽只做**增量判定**。**增量口径**（避免存量 8 份不合规文档一上线即全红）：新增文件全项判（任一「不符合」判红）；修改文件取 HEAD 版本同判据求差集（仅本次引入的新不符合项判红·存量不符合项只 NOTE 提示）；未变更文件不看。**判据三处校准**（W857 实证·先质疑判据再质疑产物）：① 模板 §12 要求「一份交付物含十项」，仓内惯例拆《执行前计划》+《执行记录报告》两件落库 → 判据按件型分流（不适用项判 N/A·不计不符合），并另判「两件并集」覆盖度（单件判会系统性冤枉）；② 「执行摘要/本章结论/待确认事项」认等效形式（仓内用「0. 任务背景」「本批不做」「待验证」「待用户」）；③ 模糊词扫描排除自检行与引文块（否则文档自证行自命中→假红）。--self-test 7 例（1 正 6 负：新增合规 / 新增缺项必红 / 存量缺项不误判 / 新增缺项必红 / 补齐恢复必绿 / git 端到端未跟踪文件必红 / 清理后不再命中）。**W1407 两处口径根修（存量债清偿批·29 项硬不符合清零）**：④ §12「风险与偏差记录」认**内容等价写法**（偏差留档 / 风险与备选 / 风险与回退 / 偏差登记）——原判据只认字面四字，把实质合规的 3 份报告判成硬缺；⑤ §7/§12 的记录实体（C24/C25/C26/C29/C31）**收窄为「声明了 §12 交付物章才适用」**——已结批历史报告缺章时这些条目判 N/A 而非逐项硬缺（回溯补写等于事后编造记录），而**章存在性由 C28 单独哨兵**（缺章仍判 1 项不符合，缺口不被 N/A 吞掉）；机器判据见 tests/unit/test_check_plan_template.py 的 3 例（等价写法命中 / 缺章时 N/A+C28 红 / 有章时照常判缺）
49. **朱砂实底限额**（check_vermilion_solid.js --gate，W883 挂载·v4 规格 §3.2「机检口径（阶段 5 门禁落地）」的兑现）：W826 裁决 2（朱砂实底每页 ≤3 处·严口径）的常驻机器断言——B 渠迁移（W864-W873）只做了一次性收敛，本槽把这条线守成防线。**判据（与豁免登记簿 criterion 逐字对齐·不另立口径）**：浏览器计算样式实测（浅色·file:// 直开·禁起 http 服务）——元素自身 background-color == --accent（rgb(200,70,58)）且盒面积 >400px²；或 border-top-color == --accent 且 border-top-width ≥2px 且条带面积（宽×边框宽）>400px²（KPI 顶条形态）；每页**非豁免计数 >3 → FAIL**。**豁免**：读 scripts/output/_w0864_accent_exemptions.json（跨批次分册按 (page, tag.class) 求和扣减·扣成负数记 NOTE 陈旧豁免·条目缺 reason 直接抛错防无据豁免）——「随批递减」由各迁移批收敛后自行收缩登记簿实现。**范围**：site/data/*.html（89）+ site/ 根 8 页（除 _template.html）= 97 页（= W876 审计面·B 渠收敛面·W1154 订正页数）；reader/en 待各自迁移批落地后扩范围。**增量缓存**（浏览器门禁的全站成本控制）：96 页全扫约 4-5 分钟不能每提交都付——按页内容 sha1 只重扫变页（scripts/output/_vermilion_solid_cache.json 随批入库·缓存损坏自动回退全量·--full 强制全量）。**fail-closed**：任何页面探针异常/超时 → 该页 FAIL；playwright 缺失 → exit 2 不出 marker（由 StrictGate 记 crash·不出温和黄）。汇总行恒为 `---- 第 49 门禁 朱砂实底：N FAIL ----`（最后一行 stdout·防静默跳过）。--self-test 11 例（T1-T10 纯逻辑：临界/超限/全额豁免/部分豁免/陈旧豁免/多类合计/增量选页/类键归一化/跨批求和/缺 reason 抛错 + 自检汇总行）。**W883 顺带**：W876 审计器（site_audit.py）fill 口径由 ≥3px/盒面积校正为 ≥2px/条带面积（对齐本槽判据·HEAD 快照复跑 457/89 与原审计精确一致·此前后差 9 处 2px 顶条）。
50. **GSAP 写法**（check_gsap_motion.py --gate，W961 挂载·W957 独立脚本升槽·用户批准改管控件）：site/static/js/ 自有 JS 的动效写法常驻机检——此前该目录不在任何静态门禁扫描域内。判据 8 项全部可机器判定（J1 载体存在且 JS 语法可解析 / J2 禁用字面量零命中〔视差、无限循环、大角度旋转、回弹类与线性缓动、无缓动〕/ J3 动画时长 ≤0.6s / J4 缓动取值白名单等·全量口径见脚本 docstring）；同批订正 F9 裸 ease 判据假阳性。挂槽只改 verify_delivery 两处（EXPECTED_SECTION_NAMES + _STRICT_GATES·marker 由注册表派生）。

51. **提交范围**（check_commit_scope.py --gate，W1007 挂载·用户 2026-10-29 令「现在做」）：代提三次（W989 级联十四面 / W1002 审查 B3 / W1004 被 W1005 全量提交带走）同一处方——一份提交混进另一批的在途件，归属错位、复查无法按批追。W1006 先在 `safe_commit.py` 加 `--expect-spec`，但只在走它时生效（`git commit` 直提可绕，pre-commit 钩子在 `.git/hooks/` 未版本化）⇒ 本槽把它挪进唯一硬门禁入口。**判据**：① 归属批次＝索引态 `CHANGELOG.md` 顶段 W 号（与 HEAD 顶段不同＝本提交新增该段）否则 HEAD 顶段（回填/补账类归现役批）；② 应动全集＝该批 `scripts/output/_w####_spec.json` 的 `file_index_rows` 第 1 列；③ 索引态路径集（`diff --cached` + `diff.renames=false`，rename 两侧都在）⊄ 全集 ⇒ **FAIL**，列多出项（≤10）+ 改法。**不伪造红**：索引无暂存件 → NOTE 放行（非提交动作）；spec 缺失 → WARN 放行（判据不可执行）。**恒跑**：登记 `_SCOPE_CORE`（docs/site 提交同样判——代提不分轨）。**留痕**：`--self-test` 6 例（顶段优先/回退 HEAD/无段/子集放行/多出必拒/spec 空不判）、`--report` 打印判定过程；汇总行恒为 `---- 第 51 门禁 提交范围：N FAIL ----`（末行·防静默跳过）。

52. **仓库布局**（check_repo_layout.py --gate，W1011 挂载·用户 2026-10-29「对项目的所有文件进行整理分类」+「全都做」）：「整理分类」若只做一次性搬家，三个月后又长出错位文件——本批盘点即在根目录逮到 `_tmp_chap_sheet.py`（临时脚本）与三个各只装一个真文件的空壳目录（`tools/` `references/` `timeline/`）。**判据（三条）**：L1 根目录**文件** ∈ `ROOT_FILES` 白名单（治理与配置 24 项 + 生成物 `INDEX.md`），未声明即 FAIL 并提示去向（临时件→`tmpe/`、脚本→`scripts/`、文档→`docs/`、退役→`archive/`）；L2 顶层**目录** ∈ `TOP_DIRS`（13 个角色 + `OPTIONAL_DIRS` 的 tmpe/.github），前导 `.` 的隐藏目录不计，新增顶层目录须先在本文件与 STRUCTURE.md 声明角色；L3 声明了但磁盘不存在 ⇒ FAIL（防白名单陈腐）。**口径**：按 **git 视角**判定——被 `.gitignore` 忽略的本地件（`.env` / `.coverage` / 审计包）不计入布局。**恒跑**：登记 `_SCOPE_CORE`（毫秒级·与 scope 无关）。**留痕**：`--self-test` 5 例（干净态/根文件多出/顶层目录多出/隐藏目录豁免/白名单陈腐）、`--report` 列现状；汇总行恒为 `---- 第 52 门禁 仓库布局：N FAIL ----`（末行·防静默跳过）。**本批连带**：五项归位（`_tmp_chap_sheet.py`→archive、`tools/章节切分.py`→`scripts/A_文本基础/`、`references/例-佛法AI框架原始对话.txt`→`docs/10-方法论沉淀/`、`timeline/西游记大事年表.md`→`docs/04-文化与历史背景/`、`新Agent启动Prompt.md`→`docs/00-导读/`）+ 三判据改路径 + 12 页图片相对路径修复（`../../static/`→`../static/`·W1001 起就断）。

53. **图表中英对拍**（check_chart_design_parity.py，W1105 挂载·design 审查 P3-9 实证）：chart-design 是同一页的中英两版（`site/data/chart-design.html` 与 `site/en/chart-design.html`），两页独立演进 ⇒ 数值漂移与强制契约标记缺失都只能靠人工发现。**判据两条**：① **数值对拍**——两份 `chart_design_summary.json` 逐键（嵌套 dict/list 摊平成点分路径）比对：数值必须全等（差 >1e-9 即 FAIL）；非数值差异属本地化预期（青牛精→Green Ox Spirit 等）·只列 NOTE 不判红；单侧键即 FAIL。② **强制契约标记中英齐平**——`MOYUN_RM`（reduced-motion JS 守卫）/ `chart-tooltip`（tooltip 统一类名）/ `prefers-reduced-motion`（CSS 兜底降级）三标记任一单侧缺失即 FAIL（实证：EN 版曾缺 JS 守卫·本槽抓出）。**fail-closed**：页面或 summary.json 缺失/不可解析 ⇒ 退出码 2·不静默放过。**恒跑**：读页面 ⇒ 登记 site 轨 scope（`SCOPE_SITE_SECTIONS`）。**留痕**：`--report` 只报不判红；汇总行恒为 `---- chart-design 中英对拍：N FAIL ----`（末行·防静默跳过）；单测 `tests/unit/test_check_chart_design_parity.py` 6 例（现网实跑/数值判据/契约判据/挂载一致性/负样本自证/_walk 摊平）。

54. **坑表编号唯一**（check_pitfall_id_unique.py，W1110 挂载·W1106 建置工具·W1107 登记「下一批接线」·本批兑现）：坑表条目的 E-NN 编号是「按编号检索教训」的**唯一键**，但第 31 门禁只统计**条数**、不校验**编号唯一性** ⇒ 两个批次各占同一号时，计数链五处全绿、CI 全绿，而检索静默取到错的那一条（W1104 与 W1096 各占 E-91/E-92 的实测；W1109 已把 16 组真重号收敛为 0，本槽成为**常驻防线**）。**判据分层**（避免存量阻塞新批）：① **新增条目撞既有编号 ⇒ FAIL**（本次改动引入的条目行 vs 全表既有编号集合）② **存量同号 ⇒ NOTE**（列出编号与所属批次·供收敛批使用·不判红）③ **条目本体口径**：行首「- **」且含「（W#### 实证·E-NN）」⇒ 正文中**引用**别的编号不算本体（否则 E-01~E-43 满屏重复会成假阳性）。**恒跑**：登记 `_SCOPE_CORE`（任何提交都可能改坑表）。**留痕**：**基点由脚本内 `resolve_base()` 解析**（默认取本批开叉点 `git merge-base origin/main HEAD`·不可得回退 `origin/main`·再回退 `HEAD`）⇒ 「新增」= 本批引入；**基点不可得时**（CI 浅克隆）**退化为「坑表文件的工作树内容 vs HEAD 内容」逐行比对**（与基点无关）⇒ 仍有未提交新增时能抓到、不静默失效；**W1110 收官笔修（阻断 #2）**：原实现默认 `HEAD` ⇒ 提交后/CI 上「新增条目 0 条」⇒ 恒绿；且撞号判定原带「同批号豁免」⇒ 「同批内两条同号」与「新条目批号与既有字面相同」漏判（恰是本槽立项原场景）⇒ 现已**去掉该豁免**（同号即撞）；汇总行恒为 `---- 坑表编号唯一性：N FAIL ----`；单测 `tests/unit/test_w1106_pitfall_id_unique.py` 3 例 + 脚本 `--self-test` 2 例。

55. **PowerShell 解析**（check_powershell_parse.py，W1110 挂载·仓内 .ps1 此前零机器判据）：**病根两面**——① **语法面**：`.ps1` 写坏（括号不配、字符串未闭合）时 `pwsh -File` 只在**运行时**报错 ⇒ 该脚本若属 pre-commit 守门链（`scripts/guardrails/`），写坏即守卫**静默失效**；② **编码面**：含非 ASCII 的 `.ps1` 必须 UTF-8 with BOM —— Windows PowerShell 5.1 的 `-File` 加载器对**无 BOM** 文件回退 ANSI 代码页，CJK 系统上**解析器静默死亡**（E-68 实证），而 `pwsh`（PS 7）默认按 UTF-8 读 ⇒ **本机 pwsh 跑得通 ≠ 5.1 跑得通**，这条差异此前无门禁在管。**判据两条**：C1 **语法可解析性**——用官方 AST 解析器（`System.Management.Automation.Language.Parser::ParseFile`·**只读不执行**，不用试运行以避免副作用）逐文件解析，语法错误即 FAIL；解析器缺失（无 `pwsh`/`powershell`）⇒ **fail-closed 退出码 2**（与第 31/45 槽同族纪律）；C2 **编码面**——含非 ASCII 必须带 UTF-8 BOM（纯 ASCII 无 BOM 是安全的·ANSI 与 UTF-8 同解⇒不判红）。**扫描域**：tracked 的 `.ps1`（`git ls-files`）·`archive/` 豁免（归档件只追加不改写且不参与本仓守门链）·`tmpe/` 天然不在 tracked 面内。**恒跑**：登记 `_SCOPE_CORE`（与改动范围无关·tracked 口径·毫秒级）。**留痕**：`--report` 只报不判红；汇总行恒为 `---- 第 55 门禁 PowerShell 解析：N FAIL ----`；脚本 `--self-test` 7 例（含真实 AST 解析负样本 + 解析器缺失 fail-closed）。

56. **CSP 增量漂移**（check_csp_drift.py，W1110 挂载·补既有第 8 槽的归因盲区）：既有第 8 槽 `generate_csp.py --check` 是**全站**校验——任一页内联脚本与 CSP meta 哈希失配即退出 1；它能抓住「改完没重算」，但**不知「谁改的」**（存量漂移掩盖本批真问题，本批漂移被存量噪音淹没）且**无归因信息**（只打印 `DRIFT <page>`，不说「哪一段内联块变了」）。**判据三件**：① **交集判红**——FAIL 条件 = 本批改动页 ∩ CSP 漂移页 ≠ ∅（交集为空即通过⇒存量漂移不归本批）；② **命中判定**——以「改前基点」与「改后」的内联 `<script>` 块**逐段字节比对**（哈希口径与 `generate_csp.py` 逐字一致），字节变化的段即「本批碰过的内联块」⇒ 只对这些段判 CSP 哈希是否同步；**改前基点**优先 `git merge-base origin/main HEAD`（本批开叉点）·不可得时回退 `origin/main`·再回退 `HEAD`；且**改动页取「git diff 面 ∪ spec 应动面」**——spec 面（`scripts/output/_w<批号>_spec.json` 的 `file_index_rows`·仓内件 ⇒ 任何检出深度都可用）**W1110 收官笔修（阻断 #1·CI 实测）**：CI 的 `actions/checkout` 默认 `fetch-depth: 1` ⇒ `merge-base` **无输出**且 `origin/main` 引用**亦不存在** ⇒ 基点三级回退全落空 ⇒ 回退 `HEAD` ⇒ `git diff HEAD` 在干净检出为空 ⇒ 「改动页 0 个」⇒ **该槽在 CI 上对任何页都不判**（静默失效·本次 CI 实测确认）⇒ 兜底必须来自**仓内**而非 git 历史；③ **失败信息三要素**——漂移页清单 + 命中段标识（第几段内联块 / 哈希前 12 位）+ 修复命令（`python scripts/generate_csp.py`），缺一即判据不可用。**恒跑**：读页面 ⇒ 登记 site 轨 scope（`SCOPE_SITE_SECTIONS`）。**留痕**：`--report` 只报不判红；汇总行恒为 `---- 第 56 门禁 CSP 增量漂移：N FAIL ----`；脚本 `--self-test` 7 例（改后漂移必红 / 三要素齐全 / 已同步不误报 / 存量不归本批 / 无基点不漏判 / 段级命中）；**另加 pytest `tests/unit/test_w1110_gate_slots.py` 例**（与 `generate_csp` 哈希口径逐字一致 / meta 哈希去引号归一 / 交集判红不归本批）。

57. **CSS 变量自引用**（check_css_var_selfref.py，W1110 挂载·本批施工⑤核档时实测抓出的真实缺陷）：**病根**——W1108 批把 chart-design 两页 INLINED 副本 `:root` 里的图表令牌定义改成「`--chart-1: var(--chart-1)`」**自引用**；浏览器对自引用变量的处理是「该变量在当前元素上解析为**无效值**（invalid at computed-value time）」⇒ `getComputedStyle(el).getPropertyValue('--chart-1')` 返回**空串** ⇒ 连带动使用它的 `--accent: var(--chart-1)` 一并失效 ⇒ 图表主题色回落为黑/继承色。**实测证据**（Playwright 受控对照·同页换入改前版本再测）：改前 `--chart-1=#C8463A`·`--accent=#C8463A`·主题色 `rgb(200,70,58)` ✔；改后 `--chart-1=""`·`--accent=""`·主题色 `rgb(35,32,26)`（继承色）✘。**为何全链无红灯**：CSP 漂移/结构平衡/内联语法等门禁**都不看 CSS 变量语义** ⇒ 页面照常渲染（只是颜色不对）⇒ **机器判据缺位**是根因。**判据**：扫 `site/**/*.html` 的全部 `<style>` 块 + `site/` 下**全部 `.css`**（含 tokens.css 与 system.css·**W1110 收官笔修（盲审建议项 #2）**：原实现只收 tokens.css ⇒ 其余 .css 是盲区），任何 `--X: var(--X)` **同名**自引用 ⇒ FAIL（同名才判红·`--a: var(--b)` 是正常引用；带 fallback 的自引用**仍判红**——fallback 只在变量未定义时生效，而自引用场景下变量「已定义但无效」⇒ fallback 不生效 ⇒ 依然失效）。**恒跑**：毫秒级·与改动范围无关 ⇒ 登记 `_SCOPE_CORE`。**留痕**：`--report` 只报不判红；汇总行恒为 `---- CSS 变量自引用：N FAIL ----`；脚本 `--self-test` 6 例（自引用必红 / 正常引用不红 / fallback 自引用仍红 / 干净态不误报 / style 块内行号定位 / 多文件同查）；**W1110 收官笔修（盲审建议项 #3）**：原正则漏判「嵌套自引用 `--a: var(--b, var(--a))`」与「`VAR(` 大小写」⇒ 改为「取声明值 ⇒ 值里出现同名 `var(` 引用即判」（不看嵌套层数·正则加 IGNORECASE）；**另加 pytest `tests/unit/test_w1110_gate_slots.py` 例**（4 形态覆盖 + 3 正样本 + 覆盖域含 system.css）。
58. **动效守卫覆盖**（check_motion_guard.py，W1135 挂载·遗留① 根治 + 防复发）：**病根**——站内 reduced-motion 契约（DESIGN.md §5.3）要求用户开启「减少动态效果」时 d3 图表的 `.duration()/.delay()` 必须归零，但既有门禁只清零**裸数字实参**（BARE）⇒ **表达式实参**（EXPR，如 `.delay(1500 + i * 200)`）未套守卫 ⇒ reduced-motion 用户仍会经历动效与延迟（机器判据缺位是根因）。**判据**：扫 `site/` 全树内联脚本的 d3 动效调用点，实参按**括号平衡扫描**取宽口径（窄口径 `[^()]*` 形态正则会漏掉含嵌套括号的实参）后分三档——GUARDED（实参含守卫变量 `MOYUN_RM` 或 `REDUCE_MOTION`·站内两种命名皆可·只认一种会漏判真实缺陷）/ EXPR（含运算符·箭头函数·调用）/ BARE（纯数字）；GUARDED 之外的实参形态一律判红，含调用点的页另须声明守卫变量（用了未声明亦判红）。**恒跑**：读页面 ⇒ 登记 site 轨 scope（`SCOPE_SITE_SECTIONS`）。**留痕**：`--report` 只报不判红；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（fail-closed·`site/` 目录不存在即红）；汇总行恒为 `---- 第 58 门禁 动效守卫覆盖：N FAIL ----`；单测 `tests/unit/test_w1135_gates.py` 例（正样本套守卫放行 + 裸数字/表达式实参/缺守卫声明三负样本判红·退出码精确断言 1）。
59. **design 资产清单对拍**（check_design_asset_manifest.py，W1135 挂载·遗留③ 根治 + 防复发）：**病根**——design 审查 P2-5 实测 `assets/design/` 目录文档声明了磁盘上不存在的文件，且代码块里的旧目录树整段指向已废弃的一次性工作区（`tmpe/_reports/logo-explore-v2/`）；既有门禁无一在管「声明 vs 磁盘」⇒ 清单失准只能靠人工发现。**判据**：条目取三来源并集——① **反引号条目**（`path.ext` 形态·含路径分隔的按相对 `assets/design` 解析·否则按 md 所在目录解析）② **代码块目录树**（按**缩进栈**还原目录层级·只认反引号会让整段过期的树漏检）③ **命令形态路径条目**（非树行的命令 token）；**硬错**只判「声明存在但磁盘不存在」，外部引用 / 通配占位 / 枚举合并写法 / 仓库根引用四类降为 NOTE 不判红，「磁盘存在但未声明」只作 NOTE（目录文档未必穷举）。**恒跑**：判据分母是仓库全域面·docs/site 变更子集不触碰 ⇒ 登记 `_FULL_ONLY_SECTIONS`（仅 full 档生效）。**留痕**：`--report` 只报不判红；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（fail-closed·`assets/design/` 目录不存在即红）；汇总行恒为 `---- 第 59 门禁 design 资产清单对拍：N FAIL ----`；单测 `tests/unit/test_w1135_gates.py` 例（正样本放行 + 声明磁盘不存在负样本判红·退出码精确断言 1）。
60. **tooltip 多行间距**（check_tooltip_spacing.py，W1135 挂载·遗留② 根治 + 防复发）：**病根**——W1105 批把 EN 站私有 `.tooltip{}` 盒样式收敛为规范 `.chart-tooltip`，但遗留 ZH 页的 `.tooltip div + div { margin-top: var(--space-2); }` **类名不匹配 ⇒ 该规则从未命中**（死代码）⇒ tooltip 多行内容一直挤在一起；既有静态门禁不看浏览器计算样式 ⇒ 该类缺陷无红灯。**判据**（运行层·playwright·file:// 直开·亮/暗双主题 + `reduced_motion=reduce`）：CSSOM 中命中规范规则 `.chart-tooltip div + div` + tooltip 第二行计算样式 `margin-top` == `--space-2` 解析值 + 旧死规则 `.tooltip div + div` 残留为零 + 双主题读数一致。**恒跑**：读页面 ⇒ 登记 site 轨 scope（`SCOPE_SITE_SECTIONS`）。**留痕**：`--report` 只报不判红；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（playwright/浏览器不可用即红·fail-closed）；汇总行恒为 `---- 第 60 门禁 tooltip 多行间距：N FAIL ----`；单测 `tests/unit/test_w1135_gates.py` 例（真跑浏览器负样本 + 无浏览器时以 stubbed probe 走真实 main() 判定路径·退出码精确断言 1/0·不 skip）。

61. **数据集溯源**（check_dataset_provenance.py，W1141 挂载·数据层防退化）：**病根**——22 节点 / 32 边人物关系数据在 W1138 补齐 `faction` / `chapters` / `rationale` / `evidence` / `weight` 等溯源字段后，既有门禁没有一条读数据集字段：删掉 `rationale`、把 `chapters` 写出 1–100、或把 `weight` 写成 1.5，页面仍照常渲染、所有门禁仍全绿 ⇒ 数据层静默退化。**判据**：meta 必填键（`coding_version` / `provenance_batch` / `coder` / `updated` / `text_source` / `coding_doc` / `evidence_policy` / `weight_method` / `note`）；节点必填字段与阵营/证据枚举；边必填字段、`source`/`target` 闭合、`chapters` 1–100、`weight` 0–1、规则编号 E-01～E-07、`weight_basis` W-1～W-4、`relation == type`、重复 `(source,target,type)`、`disputed` 边 rationale；并校验 `dataset/edge-wukong-tangseng.json` 的 9 组事件、引文回目落在事件区间、**引文精确性**（每条直接引文去空白后必须是 `dataset/text-search.json` 对应回目原文的精确子串·W1145 起防止伪造/改写引文）、`edge_weight = max(event_weight)`；页面 `EMBEDDED_DATA` 必须含 `coding_version` 与 `provenance_batch` 同步标记。**恒跑**：读 `dataset/character-relationship-3d.json`（毫秒级·登记 `_SCOPE_CORE`）。**留痕**：汇总行恒为 `---- 第 61 门禁 数据集溯源：N FAIL ----`；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（fail-closed·JSON 不可读即红）；自测 `--self-test` 9 例负样本（3D 5 + 标杆 3 + 引文 1）；单测 `tests/unit/test_w1138_dataset_provenance.py` + `tests/unit/test_w1141_gate_mount.py` + `tests/unit/test_w1143_benchmark.py` + `tests/unit/test_w1145_quote_exactness.py`。

62. **reader 完整性**（check_reader_integrity.py，W1149 挂载·622 页此前无专属判据）：**病根**——`site/reader` 由 `build_reader.py` 独立生成，既不进 `check_inlined_css` 的 `site/data|en` 扫描面，也没有占位/链接/标题类判据 ⇒ 实测 205 页正文「（待补）」、199 条 GitHub 链接 `docs/source/` 前缀 404、33 页多 h1、3 组同题页全部靠人工发现。**判据四条**：C1 可见正文（剥 script/style/注释/标签后）禁「（待补）/待完善/内容建设中/TODO/FIXME/Lorem ipsum」；C2 GitHub `blob|tree/main/<path>` 必须映射到仓内真实文件（含 `../` 归一）；C3 内容页恰 1 个 h1（`meta refresh` 跳转页豁免）；C4 标题空白归一后全站唯一。**恒跑**：扫 623 页·秒级·登记 `_SCOPE_CORE`。**留痕**：`--report` 只报不判红；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（`site/reader` 无 HTML 即红）；汇总行恒为 `---- 第 62 门禁 reader 完整性：N FAIL（扫描 N 页） ----`；自测 6 例（四负样本各判红 + 正向页不误报 + 页数断言）；单测 `tests/unit/test_w1149_reader_dataset.py`。

63. **数据集清单**（check_dataset_manifest.py，W1149 挂载·dataset 快照层防退化）：**病根**——`dataset/README.md` 由一次性提取器生成后冻结，实测索引 41/44、体积与「40/80」声明失真、示例文件不存在；同时权重存在 0–1 与 4–10 两套量纲、4 个 sankey 用数字端点、9 节点 `chapter=0` 哨兵、17 空数组 + 1 null 无「无/待补」语义，均无机器判据。**判据五条**：C1 README 行 ↔ 磁盘文件 ↔ 大小（±5%/0.2KB）↔ 条目数；C2 含 weight/score 的文件必须声明 `_schema.weight_scale` 且数值落在声明量纲，sankey 数字端点必须声明 `link_endpoint_schema=index` 且索引 `< nodes.length`；C3 `chapter/回目` 只允许 1–100 或 `null`+`chapter_scope`，禁 0 哨兵；C4 空数组/null 必须有 `<field>_status` / `field_status` / `quote_status` 归类；C5 `deprecated` 必须有 note 与存在的 replacement_page。**恒跑**：读 46 个 JSON·毫秒级·登记 `_SCOPE_CORE`。**留痕**：`--report` 只报不判红；退出码 0 = 通过 / 1 = 判红 / 2 = 基础设施缺失（dataset 无 JSON 即红）；汇总行恒为 `---- 第 63 门禁 数据集清单：N FAIL（扫描 N 文件） ----`；自测 6 例；单测 `tests/unit/test_w1149_reader_dataset.py`。

64. **移动视口**（check_mobile_viewport.py，W1165 挂载·V4 375px 回归批产出）：**病根**——移动端可用性此前全门禁零覆盖：第 30 槽只查「是否声明了降级形态」，不查声明落地后的真实渲染；交互后态探针（W1147）覆盖开合组件但不量尺寸。W1165 以 Playwright 375×667 全量普查 99 页（`mobile_viewport_probe.py`·file:// 加载·84 秒），首跑 **84 页 FAIL**——cite 折叠标题 19px（88 页同构，样式寄生在 `cite-box.js` 的字符串数组，未引脚本的页面结构在而样式缺）、页脚 6 个导航链接被压缩到 18px 宽致中文逐字竖排（91 页）、可点击图例项 70×20、`select`/`input` 21–23px、`phase-timeline` 5 列网格在窄屏把卡片撑到 103px 并被裁剪（内容不可达）。
   **判据**（A 层 7 项静态契约·毫秒级恒跑）：A1 `site/system.css` 的 `.cite-details summary` 含 `min-height` ≥ 24px；A2 `@media (max-width:640px)` 块内 `.legend-item[role="button"]` 含 `min-height`；A3 `.site-footer nav` 含 `flex-wrap:wrap`；A4 `.site-footer nav a` 含 `white-space:nowrap` 且 `min-height` ≥ 24px；A5 `site/static/js/cite-box.js` 不得出现 `createElement('style')`（样式须留在 system.css，禁止倒退回脚本寄生）；A6 移动端 `.site-footer` 的 `padding-bottom` ≥ 54px（底部固定浮层 `.xy-fab-theme` 40px@bottom14 占 54px、`.rag-fab` 56px@bottom28 占 84px，无安全区即压住页脚右下链接——W1166 实证首页「反馈」被遮）；A7 移动端 `.site-mainnav .nav-item` 的 `min-height` **与** `min-width` 均 ≥ 24px（W1167：WCAG 2.5.8 判的是**双维**，只设高度会漏掉正本里「EN」两项字符宽实测 20px 的窄标签——B 层探针抓到 FAIL 6 页而 A 层当时零覆盖，故升格为静态契约，因探针刻意不进 pre-commit，只在 A 层锁住才防得住回退）。**B 层报告采信**：`scripts/output/mobile_viewport_report.json` 的 FAIL/ERROR 页数必须为 0；报告缺失不判红（NOTE 提示）；报告 mtime 早于 `system.css`/`cite-box.js` ⇒ NOTE 提示重跑（探针 84 秒，刻意不进 pre-commit）。
   **解析纪律（本槽自身三次踩坑）**：① 多选择器组（`.a,<换行>.b{}`）用「单选择器 + 紧跟 `{`」的正则会漏判 ⇒ 改为叶子规则解析后按逗号切分做**精确字符串比较**（同时避免 `.site-footer nav` 误命中 `.site-footer nav a`）；② CSS 注释会被选择器捕获正则吃进选择器文本（实测 `/* … */` + 换行 + `.cite-details summary` ⇒ 永不命中 ⇒ 对已落地修复持续误报）⇒ 解析前必须 `strip_comments`；③ `media_block` 只取**首个**同名 @media 块，而 system.css 实有 **6 个** `@media (max-width:768px)` 块（历史分批追加）⇒ 规则写在第 4 块即被判「缺失」，属判据自身失效；A1–A7 一律改用 `media_blocks` 聚合全部匹配块（640px 恰好只有一块，所以 A2/A6 此前没暴露此缺陷——**侥幸通过不等于判据正确**）。
   汇总行恒为 `---- 第 64 门禁 移动视口：契约 N 项 · 违规 N · 提示 M · OK|FAIL ----`（**契约数由 `CONTRACT_IDS` 派生，禁硬编码**——W1167 加 A7 时硬写的「6 项」当场失真，此类计数最容易漏改）；自测 7 例（4 正 + JS 回退 + 安全区缺失 + 只设高度不设宽度负样本）；探针自测 9 例（含「可滚动容器越界不计」与「真裁剪计 WARN」对偶）。恒跑（`_SCOPE_CORE`）。

65. **导航一致性**（check_nav_parity.py，W1167 挂载·MVP 迁移批③）：**病根**——audit-1 唯一 major（跨页主导航不一致）以 20 个签名族实证（reader 616 页一套工具条、data 82 页一套、en 五套、root 各页各一套）；分发后若无判据，一次手工「优化」某页导航即可回退到族系漂移，且计数链五处全绿无人亮灯。**判据四则**（同源引用正本 `scripts/w1167_nav_inject.py` 的 ZH/EN 六项清单——引用不复制，W1120 纪律）：N1 每页 `NAV-CANONICAL v1 w1167` MARK 恰一次（`_template.html` 模板源豁免）；N2 `.nav-item` 文本序==正本六项（en/ 分区用 EN 序）；N3 `aria-current="page"` ≤1（双高亮=判据级违规）；N4 有 MARK 无 `nav[aria-label=主导航]` 结构=破损红（防手工剥壳）。**移动抽屉说明**：375px 下 `.topnav nav` 由既有 `.nav-toggle` 抽屉机制收起（rect 高度 0），本槽为静态 HTML 判据不受影响；运行时命中区断言归移动批（Ask 4 捆绑）。汇总行恒为 `---- 第 65 门禁 导航一致性：页面 N · 违规 M · OK|FAIL ----`；自测 5 例（规范页/缺MARK/乱序/双高亮/结构剥壳）；退出码 0/1/2（正本模块不可读=fail-closed）。恒跑（`_SCOPE_CORE`·859 页静态扫描毫秒级）。

66. **数据徽标**（check_data_badge_coverage.py，W1167 挂载·MVP 迁移批③）：**病根**——audit-6 透明度不一致：旧「数据源：」行实测 11 种口径（53 页「页面内嵌 EMBEDDED 数据…」行话、24 页「嵌入版本（如需加载最新数据…）」指引式、1 页完全缺失），story-2 AC3 明令禁 EMBEDDED/mock 行话。**判据三则**（同源引用正本 `scripts/w1167_badge_inject.py` 的 MARK/classify/STATUS_TEXT）：B1 88 页（`_shell.html` 豁免）徽标 MARK 恰一次；B2 `data-status` ∈ {live,snapshot,sample} 且==正本 `classify`（live 以 `localhost:3000|/api/` grep 证据入列、sample 以人工证据清单——**零虚构分类**，business-model/graph-explorer 查证为真实分析页后剔除）；B3 `ds-label` 逐字==正本 STATUS_TEXT（防行话回潮：手改成 EMBEDDED 即红）。**兼容纪律**：`#dataSource` 是 39 页内联 JS 运行时槽（`innerHTML=` 写入）且 chart-a11y.js 依赖其存在——徽标作为规范静态表态兄弟插入，槽保留不动；旧行话文案统一登记批后清偿（CHANGELOG）。汇总行恒为 `---- 第 66 门禁 数据徽标：页面 N · 违规 M · OK|FAIL ----`；自测 5 例（规范/缺徽标/态越界/行话回潮/live误标）；退出码 0/1/2。恒跑（`_SCOPE_CORE`·毫秒级）。**W1266 扩面与组件修正**：扫描面由 site/data 扩到含 site 根页（实测 ZH 99 + EN 138）· 徽标组件 `border-radius` 由 999px 药丸改为 20px（**多行容器下 999px 的等效半径 = h/2 ⇒ 药丸退化为桶形 ⇒ 首/末行文字与圆点被切出浅色填充区**；横向并不溢出 ⇒ 只量「溢出量」会误判）· EN 138 页与 ZH 根页的徽标均带降级说明与来源标注。

67. **统计事件契约**（check_stat_events.py，W1168 挂载·统计单轨收敛批）：**病根**——埋点面此前只有「人工读 `spark-output/metric.json`」一条判断路径：删掉一处 `XYstats.count(...)`、把事件名改成同义词、或清单与代码各说各话，页面照常渲染、CSP 照常绿、六文档照常同步 ⇒ 零红灯（W1167 双轨期实证：手工剥壳后 `nav_click` 声明式属性静默消失，靠人工对比才发现）；GA4 轨退出后具名例外域从 4 收缩为 1，「哪些域允许出现」同样需要单一正本而非散落的注释。**判据五则**（真值 import 清单正本 `scripts/output/_w1168_stat_events.json` + `w1167_nav_inject.py` / `w1167_badge_inject.py` / `generate_csp.py`，引用不复制）：C1 事件名 slug 合法且全局唯一（重名即两个落点面无法区分）；C2 清单每项必须有落点，`files`（多页逐个）与 `file`（单页）两形态同等对待，落点缺失即红；C3 源面反向对拍——自有 `.py` 只看声明式属性、`.js` 另加 `.count('name')` 调用形态；模板串（含 `{}`/`%`/`$`/反引号）、vendor（`*.min.js`、d3、three）、判据与探针自身（`check_*`、`*probe*`）排除在发射面外，出现**未登记事件名即红**；C4 页面面（HTML 内联属性）同等对拍；C5 结构性要求：`spark-output/context/metric.json` 可读时逐条对名（不在清单降 NOTE），**不可读不判红**——首版把「该 gitignore 件存在」当硬判据，CI 侧恒 fail-closed 变红，属判据自身失效。C6 运行层必填且合法：`runtime_layer` ∈ `RUNTIME_LAYERS`（`bridge` / `goatcounter`）——运行面探针据此选读取层；W1168 实测探针按猜测只读桥层，而 `reset_view` 由 `data-goatcounter-click` 走计数入口层 ⇒ 接线完好而事件恒 0，「读哪一层」因此升格为清单必填面（合法集定义在 `check_stat_events.py`，探针 import 引用不复制）。**单轨纪律**：`data-goatcounter*=` 只允许出现在 `ANALYTICS v2` 块与正本注入器内（`check_no_goatcounter.py` 由「存在即红」重指向为「必须等于具名例外全集」），写入口唯一防手工散点埋点。汇总行恒为 `---- 第 67 门禁 统计事件契约： 组 N · 事件名 M · 违规 K · OK|FAIL ----`（形态沿用 65/66 槽，不另造第四种格式——多一种形态就多一处 marker 与人工读数的漂移面）；退出码 0/1/2（清单正本不可读=fail-closed）；单测 `tests/unit/test_w1168_stat_events.py`。恒跑（`_SCOPE_CORE`·静态扫描秒级）。运行面证据在 `scripts/stat_event_probe.py`（P1–P7·批收尾手动跑，不进 pre-commit）。

68. **dashboard KPI**（check_dashboard_kpi.py，W1170 挂载·V1「现有页面内容深化」首批）：**病根**——`site/dashboard.html` 的 A 系列 KPI 卡片是硬编码数字，与 `scripts/output/stats.json`（`scripts/stats.py` 磁盘实算的权威值）无任何联动，改动后只能靠人记得同步。W1170 实测 **5 项全部滞后、累计少 41 篇**：A2 43/44、A3 199/215、A4 199/209、A5 22/35、A6 12/13；更严重的是**同页自相矛盾**——上方段落文字写「A2 个人随笔 44 篇 + A3 人物分析 215 篇 + A4 主题专题 209 篇」，下方卡片却写 43/199/199，同一屏内两组数字打架（读者无法判断哪组可信）。
69. **模板结构契约**（check_template_contract.py·W1178）——把「检索假阳性」判据化：模板（及 `--target` 新页）必须含四项**完整标签串**（`<div class="cite-block">` / `<div id="dataSource">` / `<meta name="description"` / `<!-- chart-degrade:`），类名/CSS 命中不算证据；`--evidence KEYWORD` 输出行号 + 上下文 + 形态，只有非结构命中时告警。详见文末「第 69 槽 · 详细定义」。恒跑·`_SCOPE_CORE`·自测 4 例。
   **判据**（C1/C2/C3）：C1 **卡片存在性**——映射表内每个 label 前缀必须在页面找到对应 KPI 卡片，缺失即红（防卡片被删或 label 改名后静默通过）；C2 **数值一致**——卡片 `<div class="value">N</div>` 必须等于 `stats.json` 对应键的 value；C3 **段落合计**——`A1-A6 共 N 篇文档` 的 N 必须等于 `a1_a6_docs`。
   **映射表刻意写死**（label 前缀 → stats 键）：label 文案变更属页面重构，届时同步改此处；不做模糊匹配——「A3 · 人物深化」与「A3 · 人物分析」曾在同仓并存，模糊匹配会误配。
   汇总行恒为 `---- 第 68 门禁 dashboard KPI：卡片 5 · 段落 1 · 违规 N · OK|FAIL ----`；退出码 0/1/2（分母缺失 fail-closed）；自测 4 例（全一致放行 / 单项滞后必红 / 卡片缺失必红 / 段落合计失配必红）。恒跑（读 1 HTML + 1 JSON·毫秒级·`_SCOPE_CORE`）。

70. **产物服务地址**（check_no_hardcoded_endpoint.py·W1208）——静态产物（L2）不得内嵌服务端地址（契约 C-8）：合法形态只有**构建期占位符**（文本位 `__XIJ_SERVICE_BASE__` / CSP 面 `https://xij-service-base.invalid`·部署期替换·W1313）/ **部署期已声明地址**（须以 `--expected-endpoint` 或 `XIJ_SERVICE_BASE` 声明）/ **开发者本机档**（产物内须带显式标记 `xij-build-profile:developer-local endpoint=<地址>`·豁免可审计）；回环·内网地址与未声明裸域名一律判红。详见文末「第 70 槽 · 详细定义」。恒跑·`_SCOPE_CORE`·自测 6 例。
71. **占位符哈希载体**（check_placeholder_hash_carrier.py·W1210）——构建期占位符**不得落在 CSP 哈希载体上**：内联 `<script>` 块正文（CSP `script-src 'sha256-…'` 的哈希输入）或 `<script src>` 属性值 ⇒ 部署期替换改字节/改外域 ⇒ **整段内联脚本被浏览器拒执行**（页面照常渲染、功能全废·静态审查看不出来·W1207 坑表 E-225 实证）。合法载体（登记不判红）：CSP 声明面 `<meta http-equiv="Content-Security-Policy">`（不参与哈希计算）/ 旁挂 `<meta>` / 外部 JS（不受 sha256 约束）。详见文末「第 71 槽 · 详细定义」。恒跑·`_SCOPE_CORE`·自测 7 例。

### 第 69 槽 · 模板结构契约详细定义（check_template_contract.py · W1178）

**起因（检索假阳性两例）**：W1177 用 `grep -c cite-block site/_template.html` 得到 7 就判定
「模板已有引用块」，实际那 7 处全是 CSS 选择器（`.cite-block` / `.cite-item` / …），HTML 结构 0
⇒ 新页 citability C3 判红；W1175 只 grep `site/` 就断言「`STATUS_TEXT` 无定义」，实为正本在
`scripts/w1167_badge_inject.py`。两者共同点：**检索给了个数就下结论，且结论不可复算**。

**判据**：
- C1 结构存在性——模板必须含四项**完整标签串**：`<div class="cite-block">`（第 28 槽 C3）、
  `<div id="dataSource">`（C1/C2/C4 扫描锚点）、`<meta name="description"`（第 26 槽 R1）、
  `<!-- chart-degrade:`（第 30 槽）。**类名 / CSS 选择器命中一律不算证据**。
  `--target site/data/xxx.html` 时连同新页一起验（`--post` 的第 8 步）。
- C2 检索可复算——`--evidence KEYWORD [--scope all]` 输出命中行号、行文本与形态
  （结构 / CSS / 注释 / 其他）；命中全是非结构时显式告警「类名不构成结构存在的证据」。
- 默认只约束模板：历史页有各自的合规形态，全量套新契约会误伤存量。

**边界**：扫描面严格限定 `site/_template.html` + `site/data/*.html`（`--evidence --scope all`
可扩到 `scripts/`），不含脚本自身——E-167「守卫不能把自己判红」。自测反例在内存构造，
不落盘。恒跑（读 1–2 个 HTML·毫秒级·`_SCOPE_CORE`）；自测 4 例。
汇总行恒为 `---- 第 69 门禁 模板契约：契约 4 项 · 违规 N · OK|FAIL ----`。

### 第 70 槽 · 产物服务地址详细定义（check_no_hardcoded_endpoint.py · W1208）

**病根**：C-8 契约（W1205 立）要求「静态产物不得内嵌服务端地址」，配套守卫
`check_no_hardcoded_endpoint.py` 当批已交付（脚本自证 6/6 + pytest 11/11），但**未挂任何提交门禁**
⇒ 产物面回填一处回环地址不会被拦（盲审 P2-3 实证）。W1207 把存量 26 处清零后若无防复发机制，
缺口会原样回来。

**判据**（按命中位置分三类 role）：

- **csp**：命中行含 CSP 指令名（`connect-src` 等）⇒ 浏览器真连的位置；
- **network**：命中行含网络调用形态（`fetch(` / `XMLHttpRequest` / `src=` 等）⇒ 浏览器真连的位置；
- **prose**：其余（文案 / 注释 / 常量）。

**合法形态三选一**（其余一律判红）：① 构建期占位符（文本位 `__XIJ_SERVICE_BASE__`；CSP 面因 host-source 语法不容下划线，改用语法合法的保留域 `https://xij-service-base.invalid`·W1313 治本第 43 槽冻结项）；
② 部署期注入后的**已声明**地址（须以 `--expected-endpoint` 或环境变量 `XIJ_SERVICE_BASE` 声明）；
③ 开发者本机专用构建（产物内须带显式标记 `xij-build-profile:developer-local endpoint=<地址>`——
豁免**必须可审计**：标记可见 + 地址写明 + 清单落盘）。

**边界**：扫描面严格限定 `site/`（产物根），**不含脚本自身**（E-167「守卫不能把自己判红」）；
文本扩展名白名单 + `_headers` / `.htaccess` 单独纳入（平台层 CSP 面同样禁硬编码）。
默认档（`--root site`）判定「回环 / 内网 / 未声明裸域名」为违规；`--strict` 档连裸主机名提及也判红。
退出码 0 = 通过 / 1 = 判红 / 2 = 自测失败或用法错误。

**恒跑**：登记 `_SCOPE_CORE`（判据与改动范围无关——任何提交都可能夹带产物面回填）；
汇总行恒为 `---- 第 70 门禁 产物服务地址：违规 N · OK|FAIL ----`（`_StrictGate` 依此判
「确实执行过」·防静默跳过）；自测 6 例（硬编码必红 / 占位符必绿 / 本机档豁免且可审计 /
本地地址检测模式不算服务地址 / 未声明裸域名必红 / 已声明部署地址必绿）。

### 第 71 槽 · 占位符哈希载体详细定义（check_placeholder_hash_carrier.py · W1210）

**病根**：坑表 E-225（W1207 实证）已立正解——「占位符只许落在**非哈希载体**上（外部 JS /
`<meta>` / 平台层配置）」，并在 W1207 当批实测「内联 script 块内占位符命中 0」。但那是一次性
**人工读数**，**无防复发机制**：任何人把 `__XIJ_SERVICE_BASE__` 写进内联 `<script>` 块，
部署期替换即改该块字节 ⇒ `script-src 'sha256-…'` 哈希失配 ⇒ **整段脚本被浏览器拒执行**
（页面照常渲染、功能全废；静态审查看不出来——哈希由 `generate_csp.py` 算，注入脚本与生成器
两侧代码各自「正确」）。W1208 方案档 §13.10 明列本项为「明确未做·建议下一并挂槽」。

**判据四项**：

- **C1 内联 `<script>` 正文**——占位符落在哈希输入内 ⇒ 判红（角色 `inline_script`）；
  报告须给出 **块序号 + 该块当前 sha256 前 12 位**（定位到具体段·与第 56 槽命中段标识同形态）。
- **C2 `<script src>` 属性值**——替换后成外域 URL ⇒ CSP `script-src 'self' + sha256` 不含该域
  ⇒ 外链脚本被拒（同族断链·静态同样看不出）⇒ 判红（角色 `script_src`）。
- **C3 扫描面失效兜底（扫描面级·非逐页）**——整次扫描扫不到任何内联 `<script>` 块 ⇒
  **判红**（fail-closed·防「扫描器假绿」·E-223 族：扫描面失效不得显示成「没有违规」）。
  ⚠️ 口径是**整次扫描面**而非逐页：门禁扫全树（`site/`·915 个内联块）⇒ 恒不触发；
  但单独扫一个「只有外链 `<script src>`」的子目录时兜底会一并触发（这是**有意的**——
  该形态说明提取口径失效或产物形态剧变，须人看一眼裁决）。
- **C4 其余载体登记不判红**——CSP 声明面（`csp_meta`·不参与哈希计算·替换后 connect-src 仍合法）/
  旁挂 `<meta>`（`meta`）/ 外部 JS（`external_js`·不受 sha256 约束）/ 内联 style（`style`·
  `style-src` 带 `unsafe-inline` 不哈希化）。**登记不是放行**：角色分类让每一处占位符的载体
  可人工复核，避免「合法形态」变成不透明的豁免桶（E-223「豁免桶即逃逸口」）。

**口径同源（引用不复制·W1120 纪律）**：内联块的提取与哈希**直接 import `generate_csp`**
（`SCRIPT_RE` + `inline_script_hashes`），**不复制正则字面量**——第 56 槽 `check_csp_drift.py`
是复制式（注释写「必须逐字一致」），本槽改引用式以从根上杜绝两处正则分叉。自测含
「口径与 generate_csp 同源」一例（块正文与哈希逐字对齐）。

**边界**：扫描面为产物面 `site/`（可 `--root` 扩展），**不含脚本自身**（E-167「守卫不能把
自己判红」）；占位符 token 取自守卫脚本的单一事实源 `check_no_hardcoded_endpoint.PLACEHOLDER`
+ 通用形态 `__XIJ_[A-Z0-9_]+__`（覆盖未来新增的构建期占位符）。
退出码 0 = 通过 / 1 = 判红 / 2 = 自测失败或用法错误；`--report` 只报不判红。

**恒跑**：登记 `_SCOPE_CORE`（判据与改动范围无关——任何提交都可能夹带产物面占位符改写）；
汇总行恒为 `---- 第 71 门禁 占位符哈希载体：违规 N · OK|FAIL ----`（`_StrictGate` 依此判
「确实执行过」·防静默跳过）；自测 7 例（内联内必红 / script src 必红 / meta 必绿 /
外部 JS 必绿 / 扫描面失效必红 / 口径同源 / 合法页整体通过）。

72. **emoji 残留棘轮**（check_emoji_icons.py·W1232）——审计登记「emoji/icon 探针挂槽裁决」清偿：W941
起的 UI 图标位 emoji 残留 623 处存量一刀 FAIL 不可执行（同 W1155 1702 单侧键教训），挂载形态裁决为
「静态残留只降不升」基线棘轮——`scripts/output/emoji-residue-baseline.txt` 冻结当前计数，gate 判当前
计数 ≤ 基线（超基线判红·低于基线不自动收紧·收紧须人工 --record 并注明理由）；browser 实测段（图标
渲染正确性）不受基线豁免、仍全量硬判据。挂载用 `--gate --no-browser`（browser 段 CI 环境不稳·离线
探针伪影白名单族）。恒跑；汇总行恒为 `---- 第 72 门禁 emoji 残留棘轮：静态 N / 基线 M · OK|FAIL ----`。

73. **reader/RSS 产物新鲜度**（check_reader_rss_fresh.py·W1232）——审计登记「reader/rss 新鲜度门禁」
清偿：site/reader（build_reader.py 从 docs 生成 630 页）与 site/rss.xml（gen_rss.py）此前零新鲜度
判据。判据（git 视角·CI fetch-depth 0 有全历史）：产物最后提交时间 ≥ 输入面（docs/01-06 内容板块 +
source/ + build_reader.py + gen_rss.py 自身）最后变更时间；产物工作树 mtime 兜「已重建待提交」窗口
（收官链内重建先于提交·鸡生蛋窗口）。浅克隆无历史 = 判据未执行 exit 2（fail-closed）。首跑实证抓到
reader/rss 双陈旧欠账（docs/02 11-11 变更后未重建）并随批重建；连带根修 gen_rss.py 版段正则
（vX.Y.Z 形态退役后恒解析为空·rss 自 10-22 静默陈旧的根因）+ build_reader.py 收尾自动补
w1167_nav_inject --apply（重建洗掉导航正本的流水线缺口·第 65 槽 15 页复踩根修）。恒跑；汇总行恒为
`---- reader/RSS 新鲜度：输入最新 …· reader …· rss … ----`。

74. **治理文档体积窗口**（check_doc_size_budget.py·W1232·P2-4 升格）——对抗审查 2026-11-06 登记
「verify_delivery 不挂 check_doc_size_budget（C7/密度判据 pre-commit 不可见）·挂载=铁律 8 须用户批准」，
用户令开工即批。判据本体（体积阈值 262144B / 段行密度 200 行 / C7 概要块 / HANDOVER 窗口）此前只在
preflight 提示位（WARN 不阻断）；升格 verify 槽后体积超窗/密度超限阻断提交。汇总行恒为
`---- 第 74 门禁 治理文档体积窗口：N FAIL（窗口 …）----`。
**W1278 挂窗扩展**：BYTE_CAPS 新增 pitfalls.md ≤300000 字节 / AGENTS.md ≤34000 字节（pitfalls 二层化 407.6→284.8KB / AGENTS 摘要化 48.2→31.8KB 后的现值棘轮·防回涨；per-file cap·BYTE_CAPS 文件未测量跳过不与 fail-closed 混判）。
75. **明暗两态截图差异**（check_screenshot_theme_delta.py·W1264·E-245 机器化）——坑位 E-245：视觉改动的
截图「看起来不一样」不等于「真的不一样」（暗色态可能整版复制亮色图，而探针全绿）。实证：某次重渲染用
localStorage 置主题而样板只认 prefers-color-scheme 媒体查询 ⇒ 「暗色图」与「亮色图」字节数完全相同
（290,772 = 290,772）⇒ 暗色截图其实是亮色图重复写了一遍。**探针全绿 ≠ 产物正确**。本槽对抽样页
（index / data / reader / en）产出明暗两态截图并做**双校验**：① 底色 computed 读数必须不同且暗态更暗；
② 两态 PNG 字节数必须不同（相同 ⇒ 极可能是同一张图）。**双通道置主题**（colorScheme 上下文 + data-theme
属性）以覆盖两条主题通路。fail-closed（探针无有效输出即判红）。汇总行恒为
`---- 明暗两态截图差异判据：N FAIL ----`。

76. **公共层样式覆盖率**（check_public_layer_coverage.py·W1264·样式治理棘轮）——「换皮能否终结拼贴感」不取决于设计多好看，而取决于**新语言的公共层能管住多少页面样式**。实测现役：875 页实用 953 个 class，公共层覆盖 113（**11.9%** 宽口径·选择器；窄口径 9.5% 只数 .class 形式定义）。其余 88.1% 的样式落在页面私有层 ⇒ 每次改版都要逐页改 ⇒ 拼贴感必然复现。本槽把「样式治理水平」变成可量化持续指标：① 覆盖率低于下限（棘轮 11.8%＝实测 113/953=0.11857 向下取整）判红；② 未达目标 40% 仅 WARN；③ 列出未覆盖且使用最多的类 top-10 ⇒ 指出下一步该归并哪一族（现役首要目标＝reader 族 9 个高频类各约 630 次 + grp 1258 次 + legend-swatch 470 次）。汇总行恒为 `---- 公共层覆盖率：N FAIL ----`。

77. **视觉身份判据**（check_design_identity.py·W1264·E-250 机器化）——坑位 E-250：给「无上下文」设计任务写简报时，**禁令会定义答案空间**，把正解挡在空间外 ⇒ 产出「正确但无身份」的东西。实证：两个零参考方向都正确（可读/色盲安全/零依赖/交互真实生效），但视觉语言整体倒向冷绿仪器路线，与题材零同源 ⇒ 用户判「还不如现在的版本」。本槽把「身份」变成可量化指标：统计全站通用色（覆盖 ≥80% 页面·**去重口径**，内联副本会放大出现次数）的**暖承载（朱/赭/檀/褐）/ 冷数据（靛/黛/青/绿/紫）配比**。现役基线：暖承载 **56.1%** / 冷数据 19.5%（暖承载 = 冷数据的 2.9 倍）。默认只报告不判定（下限 0），待基线确认后再设棘轮下限。fail-closed（未扫到 HTML 即判红）。汇总行恒为 `---- 视觉身份判据：N FAIL ----`。

78. **EN 数据源语言隔离**（check_en_data_source.py·W1265·机器盲区补齐·第 1 档 1-2）——EN 页不得装载中文数据集（解析后落在 site/data/json/ 即违例）。口径：解析页面 JSON 装载调用点（E1 字面量 / E2 动态拼接），http 语义以 site/ 为站根。**基线冻结三档语义**（scripts/lib/freeze_gate.py 共用层）：基线内＝frozen 不计 FAIL、基线外新增＝FAIL、基线缺失＝fail-closed；`--strict` 切零容忍。实证：修前 131 条（E1 38 条/13 页 + E2 94 条/33 页）⇒ 英文站在 http 生产形态下「英文外壳 + 中文数据区」，且该缺陷此前**零门禁覆盖**。汇总行恒为 `---- 第 78 门禁 EN 数据源语言隔离：N FAIL ----`。

79. **回退块保真度**（check_fallback_fidelity.py·W1265·第 1 档 1-8）——离线回退块不得以 mock 充数：F1 变量名含 MOCK 或命中强标记表（mock 数据 / fallback mock / embedded mock / 示例数据 / 演示数据）即违例；F2 同路径数组长度或数值标量与真值不等（元素键集同族兜底）即违例。基线冻结 + `--strict`。实证：修前 3 页 mock 回退（真值 53 地点 → mock 5；40 人物 → mock 15；另 1 页 11 回/50 字段偏离）⇒ 违反 AGENTS §数据回退铁律。汇总行恒为 `---- 第 79 门禁 回退块保真度：N FAIL ----`。

80. **SVG 文字对比度**（check_svg_text_contrast.py + svg_text_contrast_probe.js·W1265·第 1 档 1-9）——SVG 文字对页面底色的对比度 ≥ 3:1（WCAG 相对亮度）。**两个口径的扫描面有意不同**：graphic 口径覆盖 **168 页**（`--scope all`·含站点根）× 4 态（桌面亮/暗 + 移动亮/暗）；body 口径维持 **W1265 原范围 162 页**（`--scope data,en`·探针 `--scope` 支持逗号组合）——body 粗口径只取「文字 vs 页面底色」⇒ 对「文字压卡片/色块」产生**语义性假红**（dashboard 16 条·KPI 大数字白字压卡片 vs 纸底 ⇒ CR 1.14）⇒ 根页的标签可读性由 graphic 口径覆盖，**双通道置主题**（colorScheme + data-theme）；量测 fill vs body 背景（`--bg-mode body|backdrop` 两口径并存）；豁免 paint-order:stroke 光晕标签；同页同态去重；报告缺失＝fail-closed。实证：修前 112 处 < 3:1（5 页·最差 cr=1.1）。**W1282 新增第三口径 `--bg-mode graphic`**：底色＝**几何上真正覆盖该文字的 SVG 图形**的 computed fill（`getBBox()` + `getCTM()` 归一化到同一 viewBox 用户空间·**禁用 getBoundingClientRect**）——修前两口径只找 CSS `backgroundColor`，而 SVG 图形底色是 `fill` 属性 ⇒「文字压在色块上」的真实对比度**从未被测量过**（81-hardships 白字压 `#e9b885` 实测 CR=1.80 却被 body 口径判绿⇒漏检）。graphic 口径按图形分档覆盖规则（rect 实心盒：中心点在 bbox 内且交集/文字面积 ≥ **0.6**；circle/ellipse：落在真实椭圆内；path/polygon：**仅 bbox 完全包含文字 bbox** 才算覆盖·宁可漏检不可误报）；多层取面积最小者；光晕按「与真实底色分离度 ≥3.0」才豁免（白字+白晕压浅底 ⇒ 豁免失效）。实证：site/data 全量 graphic 口径违例 **646 条 / 45 页**（body 口径 0 条）⇒ 存量面首次可见；**graphic 全量基线待另批决策后接入 CI**（现 `verify_delivery.py` 挂槽仍走 body 口径·既有门禁行为零变化）。**W1285 覆盖面与去重键补齐**：① **扫描面纳入站点根**（此前只扫 `site/data` + `site/en` ⇒ 根页 10 页从未被测过；含图页 6 个：about / curated / dashboard / dukou-engine / guide / index）⇒ 扫描页 162 → **168**；根页 rel 无子目录前缀（路径深度不同 ⇒ 公共工具引入路径为 `static/js/...` 而非 `../static/js/...`）。② **去重键含底色维度**（`svgId + 文案 + 底色来源 + 底色值`，去重时机在底色确定之后）——原键只有文案 ⇒ **同页同名但落在不同底色的文字只判第一个** ⇒ 其一被漏判；修复后实测暴露 **material-archaeology / power-resources** 等 40 条此前被掩盖的真违例（补接入公共工具后自动清零）。**探针自测扩至 13/13 全过**（新增「同名不同底色分别判定·同底色仍去重」+「稳定判据排除平凡解」两项断言）· 门禁自测同步扩至 **28/28**（新增 unstable fail-closed 端到端 3 例·含「报告缺 unstable_rows 字段 ⇒ fail-closed」·此前按缺字段→0 处理属 fail-open）。**W1285 第三处盲区（判定结果不可复现）**：探针 `waitStable()` 原以「指纹连续两次相同」为稳定判据 ⇒ 颜色动画的「平台期」可能被误判为稳定 ⇒ **采到动画中间态颜色** ⇒ 同一页在不同次跑动里判出不同结果。实证：A/B 对照（`git worktree` 取 HEAD 态页面·同一批页面分别用 HEAD 探针与本批探针实跑）两组结果**互不包含**（3 条 vs 63 条）⇒ 违例集合**随跑动波动** ⇒ 「全站 0 条」这类结论在探针未加固前**不可复现**。⇒ 修法四层：① 指纹须含**显示态**（`display`/`visibility`）⇒ 脚本延迟隐藏的标签（共享 avoidall 的 1200/3000/…ms `display:none`）能被稳定判据观测到；② 稳定要求**连续 3 次**指纹相同（原 2 次）+ 慢渲染页**放宽超时重试一次**；③ 稳定还须「已渲染产出（文字 **或** 图形）> 0」（排除「尚未渲染」这一平凡解·抽为纯函数 `isStableState`·单测可直接断言）；④ 未能稳定 ⇒ 该行记 `unstable`（探针退出码 4）⇒ 门禁 `unstable_rows > 0` ⇒ **fail-closed 拒绝通过**；且报告**缺** `unstable_rows` 字段（旧版探针产出）⇒ 同样 fail-closed（此前按缺字段→0 处理属 **fail-open**）。⚠ 另有第三形态：**判定面为空**（采集时刻该页该态无任何 `svg text`·多见于「图表滚出视口即卸载」的懒渲染页·实测 48 行）⇒ 无可判内容 ⇒ 不产生漏检 ⇒ **不记 unstable**、改记 `empty_rows`（报告里显式可见·供人工抽查）。**W1285 第五处同源化**：公共工具 `label-contrast.js` 的多层覆盖候选选择由「交集覆盖率最大」改为「**bbox 面积最小**」，与门禁 `pickCoveringShape()` 一致（原实现**连自己的注释「面积最小者」都不符**）⇒ 否则同一文字两侧选出不同底色 ⇒ 工具判达标而门禁判红（实证 chart-design 的「戌」：工具取黑扇形·门禁取橙扇形）。**body 口径也纳入 CI 现跑**：其入库报告新增全量 `page_sha` ⇒ stale 检测对它生效 ⇒ 页面一改而报告未刷新即 fail-closed（此前 body 报告无 `page_sha` ⇒ stale 检测对它**完全失效** ⇒ 该槽长期在读一份三天的陈旧报告）。**W1286 CI 侧产物面**：CI 现跑探针会**重写入库报告文件** ⇒ 工作树出现「未提交残留」⇒ 第 31 槽 C4-f（文件清单「漏 add」防线）把 **CI 自己的临时产物**判红（实证：本地 0 FAIL / CI 2 FAIL）⇒ CI 在现跑后加一步 `git checkout --` **还原工作树**；**检测不降级**——入库报告带全量 `page_sha` ⇒「报告陈旧」的 fail-closed 检测仍由**入库产物**承担（页面一改而报告未刷新 ⇒ 门禁照红），CI 现跑继续承担「页面在 CI 环境能渲染出图元」的自证职责（E-308）。

**W1284 双口径判定 · graphic 口径正式纳入 CI**（不改动 `verify_delivery.py` 挂槽·门禁脚本默认同时判 body 与 graphic 两口径·各自对拍自己的基线·基线声明 `bg_mode` 互不放行·**末行合并汇总**取两口径基线外新增之和⇒ 挂槽取末行即得两口径总判定）：① body 口径报告 `svg_text_contrast_report.json` + 基线 `svg-text-contrast-baseline.txt`（W1265 既有）；② graphic 口径报告 `svg_text_contrast_graphic_report.json` + 基线 `svg-text-contrast-graphic-baseline.txt`（**W1284 新建·冻结存量**）。门禁自测由 18 项扩到 **24 项**（新增双口径判定 4 项 + 报告陈旧检测等·W1285 复核订正：原写 22 与实跑 24 不符）· 探针自测由 9 项扩到 **10 项**（新增「图形底色乘 brightness 系数」）。显式传 `--report-file` / `--baseline` 时只判指定口径（CLI 语义不变）。**W1283 四处与页面侧修复工具同源化**（`site/static/js/label-contrast.js`·判据与工具必须共用同一套规则·E-287）：① 矩形档补「文字中心点须落在图形包围盒内」（原只看交集比例 ⇒ 边缘文字被误算覆盖）；② graphic 口径**无覆盖图形时回退最近 CSS 背景**（原回退 body 底色 ⇒ 工具按卡片底判达标而门禁按 body 判红 ⇒ 工具改完仍被判红）；③ 图形底色**乘 filter 提亮系数**（暗色态公共层提亮图形而 computed fill 仍是原色）；④ 光晕分离度按 **alpha 合成到底色后**计算（白描边 0.88 覆金黄底：纯白口径 3.18 / 合成口径 2.79 ⇒ 差 0.4 就判红不同）。探针自测由 8 项扩到 **9 项**（新增 graphic 回退口径断言）· 回归锁断言随口径更新。**实测**：全站 graphic 口径存量由 **1236 条 / 89 页**降至 **182 条 / 27 页**（通用工具铺开 89 页·页面各加一行外链 script·页面零逻辑改动）。汇总行恒为 `---- 第 80 门禁 SVG 文字对比度：N FAIL ----`。

81. **页面引用闭合性**（check_json_copies.py·W1265·第 1 档 1-10；旧名 _check_json_copies.py 保留为兼容入口）——页面引用的 JSON 目标必须在部署面真实存在（不存在 ⇒ http 下 404 静默回退）。解析规则：L1 字面量 / L2 前缀常量+字面量 / L3 前缀+文件名表 / L4 唯一表兜底 / L5 未解析（报出不计 FAIL）；副本对账保留（字节级·不再硬断言副本数）。基线冻结 + `--strict`。实证：修前 74 页 / 222 个调用点 404。汇总行恒为 `---- 第 81 门禁 页面引用闭合性：N FAIL ----`。
82. **图表内容完备度**（check_chart_content_completeness.py·W1266·批二新增）——内容层判据：C1 数据来源标注（来源语义词表 ∩ 真值源锚点词表**双命中**且归一化长度 ≥8 字符）· C2 结论/洞察段 · C3 tooltip 可查细节 · C4 多系列无图例（单系列须在豁免清单登记）。扫描面＝site 根 + site/data + site/en（237 页·**静态含图 176 页**）。**基线冻结三档语义**（`scripts/lib/freeze_gate.py`）：基线内＝存量不计 FAIL·基线外新增＝FAIL·基线缺失＝fail-closed·`--strict` 切零容忍。**渲染级复核 + 防绕过闸**：`RENDER_RULEBOOK` 按**渲染后图元实证**分类（逐 svg 分 `chart` / `illustration` / `small_graph` / `icon`，**不再用 id/class 关键词单判**——JS 动态创建的图表 svg 无 chart 类名）；页面级三分类 **has_chart 157 / env_blocked 11（file:// + headless 下未渲染·不等于无图）/ 真无图 8** ⇒ 静态口径高估 ≈ 8/176 ≈ **4.5%**（旧「43 页无图」口径作废：把 24 页真·有图页误判为无图）⇒ 渲染级**真缺口 129 条**（**W1286 已清偿**·本批末行 `0 FAIL`·基线外新增 0 条），静态存量基线 **175 → 32 条**（W1286 收紧·143 条已消解行删除；豁免登记失效行同步删除）。渲染档案 `scripts/output/_w1266_allrender.json` 带**页面内容哈希** ⇒ 页面一改档案即失效、豁免强制刷新（防「档案是门禁输入却随页面漂移悄悄失真」）。复算：`py -3 scripts/output/_w1266_render_legend.py [--all]`（18 页复核 / 176 页三分类）。汇总行恒为 `---- 第 82 门禁 图表内容完备度：N FAIL ----`。
83. **SVG 标签裁切与重叠**（check_chart_label_clipping.py + chart_label_clipping_probe.js·W1266·批二新增）——量测：每个 svg text 的屏幕包围盒 vs **所属 svg 的视窗（元素内容盒）**（UA 默认 `svg:root{overflow:hidden}` ⇒ 真实裁剪线在**内容盒**·非 border box）⇒ 越界 > **1.5px** 判裁切；同容器内两两相交 ≥ **4px²** 且交集/较小者 > **0.30** 判重叠；**窄口径（左+右）与宽口径（四向）双口径并列**（两者都对·差别在判据宽窄·非误差）；svg 视窗宽 < **200px** 不参与；**豁免须显式登记**（`chart-label-clipping-exemptions.txt`·有意裁剪须登记）；**三基准并排输出**（视窗 / border box / viewBox 映射矩形）⇒ 防「基准对照形同虚设」的假对照。基线冻结 + `--strict` + 探针报告缺失或零命中 ⇒ fail-closed。汇总行恒为 `---- 第 83 门禁 SVG 标签裁切与重叠：N FAIL ----`。

84. **归档覆盖（T5/T6）**（check_archive_health.py --gate·W1336·用户 2026-11-27 批准升为阻断）——判据两条：**T5 覆盖完备性**——台账（正本 + 台账归档）里**声明已收官/已闭环/已落地/已推送**的 W 号，必须在 CHANGELOG 正本或 CHANGELOG 家族任一归档卷找到段；行内自述「作废 / 在途 / 待批次落段 / 合并段 / 追记 / 收编 / 占位空号 / 让号」属合法无段；无法自述的历史缺口须在 `archive/docs/ARCHIVE-T5-EXEMPTIONS.md` 登记核实动作与结论（**禁止为让门禁变绿而加行**）；同家族内一号多卷 = 重复 FAIL。**T6 总量**——`archive/docs/` 递归字节合计 ≤ 12MB。口径边界：T1b（tier2 单卷破 1MB）/ T2（归档 scripts 台账对账）/ T3（冷存储标注）仍属报告面不进本槽，避免门禁长期常红。汇总行恒为 `---- 归档覆盖门禁（T5/T6）：N FAIL ----`。卷谱系与真实区间看 `archive/docs/ARCHIVE-MANIFEST.md`（gen_archive_manifest.py --check 对拍）。

85. **人物出场双源同步**（check_character_appearance_sync.py·W1518·S-24 家族化补对）——`scripts/B_人物/character_appearance.py` 为确定性词频统计：重跑生成器得当前真值 JSON，与 `site/data/character-appearance.html` 的 `EMBEDDED_DATA` 逐顶层键全量比对（`total_chapters` / `chapter_labels` / `characters` / `ranking` / `matrix` / `appear_in_chapters`），以重跑产物而非 gitignored 本地 JSON 为基准使 CI 可复现；漂移即 FAIL（exit 1），页面缺失/未闭合/JSON 不可解析 fail-closed。**恒跑**：读页面并重跑生成器 ⇒ 登记 site 轨 scope（`SCOPE_SITE_SECTIONS`）。**留痕**：`--self-test` 两负样本（标量/列表漂移）；汇总行恒为 `---- 第 85 门禁 人物出场双源同步：漂移 N 项 ----`；单测 `tests/unit/test_check_character_appearance_sync.py`。
---

---

## 判据变异测试台（X-3 · W1376 建 · W1377-W1382 扩至 38 条·历史高频门禁全覆盖）

> **为什么单列**：门禁的 `--self-test` 只证明「脚本能跑、对已知样例判对」；它不证明「能抓到被注入的缺陷」。只有「往受检对象里注入一个真缺陷 → 门禁必须转红」才算验证过判据。没有规格的门禁，等于**未验证的 oracle**。

**工具**：`scripts/mutation_lab.py`（只读；`--apply` 只在副本里注入，主工作树一律拒绝）

### 建副本（推荐：真 git worktree）

```bash
git worktree add --detach ../xiyouji-mut HEAD      # 实测 20 秒 / 979MB（完整检出 + 独立 git）
cd ../xiyouji-mut
py -3 scripts/gen_folder_docs.py --refresh          # 让派生的 INDEX.md 与副本自洽
git add -A && git commit -qm "baseline: refresh folder docs"
cd ../xiyouji && py -3 scripts/mutation_lab.py --apply --worktree ../xiyouji-mut
```

**为什么不用「只拷文本件」的瘦拷贝**：瘦树 6345 文件 / 199MB / 27 秒更快，但 `目录文档 / 文档口径 / 脚本覆盖 / 降级声明` 等多类门禁的基线直接红（缺图片、缺 `scripts/output` 派生件），**只能覆盖约 10 个门禁**。完整 worktree 才能覆盖高频门禁——实测 20 条规格在 worktree 上 `ran=20 bad=0`。

**两条硬前置**：
1. 副本必须是**独立 git 仓库**（worktree 天然满足）。`check_pitfall_id_unique` 用 git 差分识别「新增条目」——无基线时重号只降级为 NOTE（W1376 实测：`新增条目 0 条`、rc=0；建基线后立刻 rc=1）。
2. 有 playwright 依赖的门禁（`check_chart_values` / `check_vermilion_solid`）在副本里跑不了（无 `node_modules`）——它们不在此列，别硬配规格。

### 规格现状（`scripts/output/mutation-specs.json`）

**38 条 · 覆盖 32/113 门禁（28.3%）**，其中 32 条判红 + 6 条负对照。**历史 FAIL 频次 > 0 的门禁已全部覆盖**；剩余 81 个频次全为 0，清单见 `.workbuddy/reports/mutation-backlog-2026-12-01.md`。

| 规格 | 门禁 | 注入的缺陷 | 期望 |
|---|---|---|---|
| MUT-001 | 54 坑表编号唯一 | 新增条目改成既有 E-297 | 红·`撞既有编号` |
| MUT-002 | 32 CLAUDE速查 | 删掉 `@AGENTS.md` 导入指令 | 红·`缺 @AGENTS.md` |
| MUT-003 | 34 CSS变量引用 | 引用不存在的 `--ink-faint-typo` | 红·`未定义变量` |
| MUT-004 | 35 声明分隔 | 同行两条声明缺分号 | 红·`违例 1 处` |
| MUT-005 | 内联语法 | 插入 `var a = ;` | 红·`内联脚本语法错误` |
| MUT-006 | 腐蚀插件 | 还原 `""X""` 双引号翻倍 | 红·`硬错误` |
| MUT-007 | 40 chapter双源 | 内嵌 `total_chapters` 100→99 | 红·`漂移 1 项` |
| MUT-008 | 46 搜索索引 | 篡改索引条目标题 | 红·`条目数 期望` |
| MUT-009 | 41 AGENTS分层 | 破坏 gates.md 第 85 条编号形态 | 红·`1 FAIL` |
| MUT-010 | 36 孤立选择器 | 注入残缀行 + 下行 `{` | 红·`违例 1 处` |
| MUT-011 | 34（负对照） | 插入无关 CSS 注释 | **绿** |
| MUT-012 | 54（负对照） | 新增合法条目（全新 E-401） | **绿** |
| **MUT-013** | **45 目录文档**（历史 FAIL 15 次） | INDEX.md 少一条文件条目 | 红·`C3 文件清单漂移` |
| **MUT-014** | **31 文档口径**（7 次） | HANDOVER 坑表计数 现值→现值-1（`{{stats:pitfalls_total}}` 自校准 Token·W1400 起禁写字面量） | 红·`C5b:` |
| **MUT-015** | **17 索引健康**（3 次） | 清空某一批的文件索引段 | 红·`段为空壳` |
| **MUT-016** | **42 脚本覆盖**（2 次） | 豁免清单一行改成不存在的脚本名 | 红·`不在豁免清单` |
| **MUT-017** | **30 降级声明**（2 次） | 降级枚举值写成 `bogus` | 红·`违例 1 条` |
| **MUT-018** | 63 数据集清单 | 清单里的文件体积改错 | 红·`1 FAIL` |
| **MUT-019** | 内联残留 | style 块插入无主选择器残渣 | 红·`残渣：1 处` |
| **MUT-020** | 45 目录文档（负对照） | 改人工维护的目录 README | **绿** |
| **MUT-021** | **51 提交范围**（6 次） | 索引里塞一个不属于任何 spec 的新文件（`create_file`+`stage`） | 红·`代提风险` |
| **MUT-022** | **28 可引用性**（5 次） | 新建可视化页但无任何可引用锚点 | 红·`基线外违规` |
| **MUT-023** | 51 提交范围（负对照） | 暂存一个**在 spec 内**的文件 | **绿** |
| **MUT-024** | **82 图表内容完备度**（1 次） | 新建含图页但图元无 tooltip、缺来源/结论段 | 红·`无 tooltip 可查细节` |
| **MUT-025** | 64 移动视口 | 删 `.site-footer nav` 的 `flex-wrap`（A3 契约） | 红·`违规 1` |
| **MUT-026** | 70 产物服务地址 | 页面塞 `http://localhost:8080/api` | 红·`回环/内网地址硬编码` |
| **MUT-027** | 52 仓库布局 | 根目录建未声明文件 | 红·`未声明文件` |
| **MUT-028** | 治理契约 | 启动 Prompt 第 3 步改成第 9 步 | 红·`治理文档维护契约检查失败` |
| **MUT-029** | 79 回退块保真 | `EMBEDDED_DATA` 改名 `EMBEDDED_MOCK` | 红·`变量名含 MOCK` |
| **MUT-030** | **48 计划方案合规**（5 次） | 计划目录放 0 字节计划件 | 红·`0 字节` |
| **MUT-031** | 18 元信息块（2 次） | 新建正文缺四行血缘/核验元信息 | 红·`缺 '> 生成来源：' 行` |
| **MUT-032** | 设计令牌对账（2 次） | `--ink` 定义改名（声明仍在、实现消失） | 红·`问题 2` |
| **MUT-033** | **49 朱砂实底**（浏览器门禁） | 新建页放 4 块朱砂实底（>400px²） | 红·`非豁免 4 处` |
| **MUT-034** | **43 可视化数据断言**（浏览器门禁） | 新建页不在基线内（fail-closed 拒通过） | 红·`基线未覆盖 1 页` |
| **MUT-035** | **81 页面引用闭合**（1 次） | 新建页 fetch 未部署的 JSON | 红·`基线外新增 1 条` |
| **MUT-036** | 81 页面引用闭合（负对照） | 新建页 fetch 已部署的 JSON | **绿** |
| **MUT-037** | **76 公共层样式覆盖率**（1 次） | 新建页塞 40 个私有 class（只增分母不增分子） | 红·`棘轮破` |
| **MUT-038** | 76 公共层样式覆盖率（负对照） | 新建页只带 5 个私有 class | **绿** |

### 纪律（W1376 立·逐批增补；条目用无序列表——编号形态会混入第 42 槽「N. **」注册表计数正则·W1385 订正）

- **负对照不能省**：没有它们，「永远红的门禁」也能通过全部 FAIL 规格。
- **`expect_marker` 是硬要求**：判红还必须由**判据自己**打出预期字样。否则「脚本崩了 / 解释器不对 / 参数错」都算「抓到缺陷」——`.js` 用 Python 启动就是实例（W1376 实测）。
- **报告型门禁必须带 `args`**：`check_folder_docs` 不带 `--gate` 时 rc 恒 0，规格会「通过」但没验判据（W1377 加 `args` 字段）。
- **`stage`（造索引态）**：读索引的判据（第 51 槽「提交范围」）看不到工作树改动 ⇒ 规格须 `"stage": true`，测试台把注入文件 `git add` 进副本索引、收尾 `git reset` 还原（W1378）。
- **`create_file`（新建文件）**：验证「新增文件」类判据（提交范围 / 可引用性 / 图表完备度）。目标文件本就不该存在，测试台收尾会删除；`test_mutation_specs` 反而断言它**不应残留**。
- **判红的语义要对**：`check_commit_scope` 有「按文件集反查 spec」的兜底 ⇒ 暂存既有文件不会判红，必须造出**任何 spec 都不包含**的新文件才验得到（W1378 实测踩过）。
- **浏览器门禁要带 `node_deps: true` + `timeout`**：playwright 装在**主库** `scripts/node_modules/`（被 gitignore 排除），git worktree 副本不含 ⇒ 不拷依赖会让门禁崩溃、被误记「判红成功」（W1380 实测：上一批用 `NODE_PATH=/d/xiyouji/node_modules` 指错路径，真正在 `scripts/node_modules/`）。`node_deps` 从主库拷 playwright 两包（19MB）进副本，幂等；`timeout` 浏览器全扫可调大（MUT-034 用 900s）。
- **判据注册面决定注入面**：`check_json_copies` 全量跑报 158 条「内容漂移」（实为 CRLF/LF 行尾差异），但 verify 注册的是 `--closure-only`（只判闭合性）⇒ 规格必须对齐真实调用实参，不带该参数会验错判据（W1381）。同一脚本的不同模式可能是完全不同的门禁面。

**收官链自动执行（W1383）**：`batch_closeout.py` 新增 `mutation` 步（排 `regsurface` 之后、`csp` 之前，不破坏 `order[-3:-1]==['csp','cspcheck']` 锁）——自动建 `../xiyouji-mut-check` 副本 → `mutation_lab --prepare` 建基线 → `--apply` 跑全量 → `finally` 清理副本。fail-closed：副本已存在 / 基线失败 / apply 非 0 即中止整链；测试台 `ran=0` 也返回 rc=2（空跑不冒充全过）。**代价**：实测约 95 秒/批（副本 14s + 全量 71s + 清理），`--skip-gate` 时不跳过（本链功能步骤）。

**防腐烂**：`tests/unit/test_mutation_specs.py` 会核每条规格的 `script` / `target` / `find` 是否仍与仓库实况相符；改判据文本或改被改文件后规格失配即测红，逼着同步更新，而不是静默跳过。

**历史 FAIL 频次 > 0 的门禁已全部覆盖**（W1382 收官）。剩余 81 个频次 0 的门禁仍是未验证的 oracle，但无历史证据指向它们——按「改到哪块补哪条」增量处理，不专门刷。频次清单（含逐条阻断原因）见 `.workbuddy/reports/mutation-backlog-2026-12-01.md`（不进 `docs/`，避免与批次门禁耦合）。

**已解除的原阻断**：`check_json_copies` 按注册实参 `--closure-only` 验闭合性（W1381），`check_public_layer_coverage` 用单页 40 新 class 破棘轮（W1382，原判「必须批量改页」是错的）。

**原「本环境不可验」三类已全部解除**：`check_json_copies` 按注册实参 `--closure-only` 验闭合性（W1381）；`check_public_layer_coverage` 用单页 40 新 class 破棘轮（W1382）；两浏览器门禁用 `node_deps` 自动补 playwright（W1380）。

**一条实测结论（省掉一层机制）**：原以为 `check_plan_template` 需要「在副本里提交」能力才能验证，实测它的**目录卫生判据**（0 字节 / 无 `.md` 扩展名）直接扫目录 ⇒ 用 `create_file` 造一个 0 字节计划件即可判红（MUT-030）。同类：`check_frontmatter` 走基线清单而非 git diff（MUT-031）。⇒ 这两条都不需要提交能力，故未引入该机制（避免造用不上的代码）。