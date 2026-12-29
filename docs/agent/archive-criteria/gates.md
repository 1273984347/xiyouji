# 交付门禁体系全量定义（89 槽 · L2 主题层 · W709 自 AGENTS §4.2 迁入·W713 补正第 41 槽归组与标题同步·W751 补第 42 槽·W753 补第 43 槽·W768 补第 44 槽·W780 补第 45 槽·W809 补第 46 槽·W849 补第 47 槽·W860 补第 48 槽·W883 补第 49 槽·W961 补第 50 槽·W1045 补第 51/52 槽入标题并订正槽数 50 → 52·W1110 补第 54/55/56 槽并订正槽数 53 → 56·W1165 补第 64 槽并订正槽数·W1167 补第 65/66 槽并订正槽数 64 → 66·W1168 补第 67 槽并订正槽数 66 → 67·W1170 补第 68 槽·W1178 补第 69 槽并订正槽数 68 → 69·W1208 补第 70 槽并订正槽数 69 → 70·W1210 补第 71 槽并订正槽数 70 → 71·W1232 补第 72/73/74 槽并订正槽数 71 → 74·W1266 补第 82/83 槽并订正槽数 81 → 83·W1336 补第 84 槽并订正槽数 83 → 84·W1518 补第 85 槽并订正槽数 84 → 85·W1548 补第 86 槽并订正槽数 85 → 86·W1557 补第 87/88 槽并订正槽数 86 → 88·W1573 补第 89 槽并订正槽数 88 → 89）

> **📖 阅读契约（W709）**：查表型——改 site/、加门禁、动 verify_delivery.py 时按编号查；每条含完整口径与历史实证；编号与 AGENTS §4.2 摘要一一对应。
> **何时读**：门禁失败要懂原因 / 新增门禁要挂槽 / 复核某条防线范围。**读完你应该能**：说出任一槽位拦什么、豁免与基线在哪。

## 何时触发速查

| 组 | 槽位 | 主题 | 负样本锚点 | 失败排查 |
|---|---|---|---|---|
| 内容与同步类（1-5） | 1-5 | 六文档同步、范围漂移检测、A4 计数一致（EXPECT_A4 209 篇）、学术研究轨显式引用、A1 导航相邻性 | `tests/unit/test_w1461_pitfall_backfill.py`（验证栏证据）· `tests/unit/test_w1474_rebuild_segment_boundary.py` | 改文档/版本段后跑 `verify_delivery.py --scope docs`；看 FAIL 行尾的「跑 xxx 刷新」 |
| 结构与加载类（6-11） | 6-11 | docs 全量链接校验、sitemap 覆盖、CSP 漂移、数据漂移、内联脚本语法、CSS 结构平衡 | `scripts/mutation_lab.py`（X-3 变异测试台 38 条）· `generate_csp.py --check` | 内联脚本改动 → `generate_csp.py`；站点改动 → `gen_sitemap.py` / `_gen_search_index.py` |
| 声明与完整性类（12-15） | 12-15 | token 覆盖率、动效禁止清单、a11y 对比度、INLINED CSS 完整性 | 各 check 脚本 `--self-test` | `docs/agent/gates.md` 第 12-15 槽定义 + DESIGN.md §5 |
| 数据与一致性类（16-26） | 16-26 | Skills 索引一致性、索引健康、元信息块 v2、术语一致性、原著引文硬验证、动态链接门禁、治理文档维护契约、旁文档同步、图表静态自洽、数据内容一致性、SEO head | `check_citations.py` / `check_glossary.py` 自测 + 探针三件（`svg_text_contrast_probe` ×2 + `_w1266_render_legend.py`） | 新篇 → 引文/术语/元信息块三件；改 dashboard → 探针刷新 + KPI 68 槽 |
| 编号与质量防线类（27-64） | 27-64 | W 号区间字面量、可视化可引用性、色盲安全、窄屏降级声明、文档口径体检、CLAUDE.md 速查层完整性、head 内容合法性、CSS 变量引用、声明分隔、孤立选择器、kpi-card 基类、页面内嵌残留标记、故事内时间线双源同步、chapter_stats 双源同步、AGENTS 分层完整性、根级脚本覆盖、~~目录文档新鲜度（W1521 退役）~~、搜索索引新鲜度、性能影子槽、朱砂实底限额、GSAP 写法机检 | `mutation_lab.py`（36 条）· 各脚本 `--self-test` | `check_doc_sync --gate`（口径块/漏 add）；`_gen_search_index.py`（搜索索引） |

## 分层验证（L0–L6·移植 stock-scanner「L0–L10 分层·不可跳级」·W1479）

> **原则**：门禁按「**快 → 慢、便宜 → 贵**」分层，**不可跳级**（上一层的漏检会被层间夹带放大）；
> 门禁与 pytest **必须串行**（两层并行会互相污染工作树；门禁**段内**并行自 W1530 起是允许的——
> 委托段以「仓库面纯读」为前提，前提失效由并行前提哨判红，见 §4.2 末）。stock-scanner 为 L0–L10（11 层）；
> 本仓合并为 **7 层（L0–L6）**——对应关系见末列。

| 层 | 内容 | 命令入口 | 前置（须先过） | 对应 stock-scanner |
|---|---|---|---|---|
| **L0 语法** | py_compile / ruff（.py）；`node --check`（.js） | `py -3 -m py_compile` · `py -3 -m ruff check` · `node --check` | 无 | L0 语法 |
| **L1 快检** | 文档面门禁（`--scope docs`） | `py -3 scripts/verify_delivery.py --scope docs` | L0 | L1 快检 |
| **L2 同步** | stats / docs_index / rebuild_section / search_index / CSP | 各重建脚本（见本文件「真相源与生成物」节） | L1 | — （stock 无独立层） |
| **L3 渲染与探针** | 探针三件（body/graphic 对比度 + 渲染档案） | `node scripts/svg_text_contrast_probe.js …` · `_w1266_render_legend.py` | L2 | L2 渲染 |
| **L4 全量 verify** | 89 槽全量（`--scope full`） | `py -3 scripts/verify_delivery.py --scope full` | L3 | L3–L6 打包 |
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
- **改 `docs/03` `docs/04` 增篇 ⇒ 连带一排**：`stats.py` → `docs_index.py` → `build_reader.py` → `gen_rss.py` → `gen_sitemap.py` → `_gen_search_index.py` → `generate_csp.py` → 探针三件（`svg_text_contrast_probe` ×2 + `_w1266_render_legend.py`）。**漏哪个都会在 verify 里红**。

## 完整定义

以下为 AGENTS §4.2 原文全量（W709 迁入·仅按组分节·W713 补正：第 41 槽归组+速查表 4 处截断/缺字+标题 40→41）：

### 4.2 交付门禁体系（verify_delivery.py，pre-commit 强制）

> **pre-commit 钩子链（`.githooks/pre-commit`·W1397 根修后为唯一权威提交门禁）**：① gitleaks 敏感信息拦截（不可用则显式 WARN）→ ② `verify_delivery.py --scope auto`（下列 1–89 槽）→ **③ `check_no_brand_refs.py` 品牌字面量守卫（W1421 上提·fail-closed：退出码 1=有新增命中 / 2=判据未执行，两者皆拦）** → ④ 提交前三问提醒 → ⑤ 领先未推送提醒 → ⑥ 残留件计数。
> **为什么 ③ 要上提（W1421 实证）**：该守卫此前**只在 CI `security.yml` 跑**，本地提交面不跑 ⇒ W1412 在 CHANGELOG/归档/台账/spec 写下宿主机品牌字面量时本地全绿，攒 18 笔后才在推送时判红。「判据存在但不在提交面」等于拦不住，与「把纪律变成提交前判据」的取向相悖。
> **存量基线**：`scripts/output/_brand_refs_baseline.json`（10 条·禁改面历史文献：CHANGELOG 历史段 / archive 归档 / 台账历史行 / 历史批 spec）。判据仍是**零新增**——按「文件 + 归一化整行」指纹放行，换一句话写同一个词照样判红（基线不是文件白名单）。

> **段间并行编排（W1530·T7 杠杆 ①）**：`main()` = 串行序章（11 个内联段·跨段共享量 `ctx.ver/wnum/max_w_html/doc_all` 只在这条链上流动）→ **并行主体**（全部 subprocess 委托段：普通段池 `--jobs`（缺省 2-4 按核数）+ 浏览器段池 `--browser-jobs`（缺省 2）双轨限流）→ 段缓冲按 `EXPECTED_SECTION_NAMES` 声明序回放。三条不变量：① **输出序 ≠ 执行序**——报告行序列与串行版逐行一致（`--jobs 1` 即串行基准轨，等价性对拍用它）；② **委托段必须是仓库面的纯读函数**——运行期 `git status` 指纹一旦变化即 FAIL（并行前提哨·同 E-331「链后写入盲区」族），段内 `git` 只读命令统一带 `GIT_OPTIONAL_LOCKS=0` 取消刷写索引；③ 段名由调用点显式传给 `ctx.run(section=...)`，不再取「最后登记的那一段」（并发下会串段计时与短路）。实测：`--scope full` 串行 139.0s → jobs=4 **64.2s**（jobs=6/8 反不再降）。新增/迁移门禁段只需继续往参数表加行——调度按脚本源码自动识别浏览器段，无手工名单。

### 内容与同步类（1-5）

1. **六文档同步**——（核心 2 硬门禁：CHANGELOG.md + HANDOVER.md 必须含当前 v/W——期望版本由 verify_delivery 动态取自 CHANGELOG 现役版段，dukou-engine.html 页脚降级为新鲜度 WARN（W518 起）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-1）
2. **范围漂移检测**——（html 最高 W ≤ 文档+归档最高 W）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-2）
3. **A4 计数一致（EXPECT_A4 字面量「209 篇」）**——+ **A1-A6 真实计数（六板块顶层 .md 磁盘计数 == README「共 N 篇」声明，当前 N=632<!--stats:a1_a6_docs-->……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-3）
4. **学术研究轨显式引用**——（105 篇）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-4）
5. **A1 导航相邻性**——（上一回=N-1·下一回=N+1）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-5）
### 结构与加载类（6-11）

6. **docs 全量链接校验**——（lint_links 0 broken·W699 扩自 docs/01 至 docs 全量·W700 五改后内建五豁免=fenced+inline code 去噪/git check-ignore 本地产物/archive 冻结档/POSIX 根绝对路径跳过/_w588_ce.html 快照件）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-6）
7. **sitemap 覆盖**——、**site/data 回退模式**（两条共占第 7 槽·历史形态不拆以保 C2 三方对账不改）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-7）
8. **CSP 漂移**——（generate_csp.py --check，881<!--stats:csp_covered--> 页哈希 0 漂移·页数随口径演进以实跑为准）——**重建操作规程（PRE-26·W742）**：reader/站点产物重建必须四连跑 `build_reader → inline_css → g……（脚本 generate_csp.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-8）
9. **数据漂移**——（check_data_drift.js；W563 扩展：site/data/json 部署副本逐字节对账 47 副本基线 + 页面副本引用存在性 + 副本路径形态解析回原件 + EMBEDDED 单源页页名↔同名原件回退——对账面 44→46 页/71→74 项）、**腐蚀/插件**（check_……（脚本 check_data_drift.js·全文：archive/docs/gates-detail-ARCHIVE.md#slot-9）
10. **内联脚本语法**——（check_js_syntax.js，node vm.Script 批量编译，含 EN 站）……（脚本 check_js_syntax.js·全文：archive/docs/gates-detail-ARCHIVE.md#slot-10）
11. **CSS 结构平衡**——（check_structure.py，括号/引号/url 闭合）……（脚本 check_structure.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-11）
### 声明与完整性类（12-15）

12. **token 覆盖率**——（check_token_coverage.py，W493 转正：页面私有 `<style>` 块 UI 裸色——无豁免注释页必须 0、带 `e-track-exempt` 注释页 ≤ 登记 N；真裸 box-shadow 必须 0……（脚本 check_token_coverage.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-12）
13. **动效禁止清单**——（check_motion_ban.py，W493 转正：cubic-bezier 负值 / 360° 旋转 / animation infinite / parallax，白名单仅 .chart-loading/.chart-fade-in）……（脚本 check_motion_ban.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-13）
14. **a11y 全规则**——（a11y_audit.py，W493 挂载·W1322 强化：E2-2 对比度 P0+P1=0 阻断，WCAG 2.2 AA 正文 ≥4.5:1；**全 40 条规则 P1 合计=0 锁**——原判据只解析 E2-2，其余 39 条 P1 无阻断位……（脚本 a11y_audit.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-14）
15. **INLINED CSS 完整性**——（check_inlined_css.py，W495 转正：data/EN 页 INLINED 标记块内容 ≥20KB——防 W493 式「224 页内联块被清空而 14 门禁全绿漏网」回归）……（脚本 check_inlined_css.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-15）
### 数据与一致性类（16-26）

16. **Skills 索引一致性**——（W498 挂载·W562 退役：skills/ 目录经用户确认整体删除，门禁与 check_skills_index.py/sync_skills.py 同步退役，编号保留……（脚本 check_skills_index.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-16）
17. **索引健康**——（check_index_health.py，W500 转正：file-index 段完整性/唯一性/最新段残留（豁免 W449-W463 损坏区·仅防新增）+ 方法论 README 双向覆盖（目录 md ↔ 索引链接·待创建占位 0）+ CHANGELOG 编号规则段上限 == 最新 W 段 + ……（脚本 check_index_health.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-17）
18. **元信息块 v2**——（check_frontmatter.py，W501 挂载：内容可信度轨——新文件（不在基线清单内）必须含血缘 + 核验状态 4 字段：生成来源（skill@commit 或 人工撰写）/生成模型（含「未记录」合法·禁编造）/生成日期 YYYY-MM-DD/核验状态三值枚举……（脚本 check_frontmatter.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-18）
19. **术语一致性**——（check_glossary.py，W502 挂载：术语表↔dataset/glossary.json 双向同步（--generate 解析生成·禁手改）+ 人物称谓组规范词锚定（传递归一 圣僧→唐僧→玄奘·复合词掩码 心猿意马/金公木母黄婆）……（脚本 check_glossary.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-19）
20. **原著引文硬验证**——（check_citations.py，W503 挂载·W737 扩为三检：① `> 原文引文（第N回）：“…”` 规范行对 dataset/text-search.json 去空白归一后精确子串命中……（脚本 check_citations.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-20）
21. **动态链接门禁**——（check_dynamic_links.py，W459 挂载：解析页面 JS 内拼接生成的链接目标（A1_DOC_MAP 映射、EN source_doc 等）并对仓库路径存在性断言，补 lint_links 静态盲区，死链 = FAIL 阻断提交）……（脚本 check_dynamic_links.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-21）
22. **治理文档维护契约**——（check_governance_docs.py，挂载即生效：八项检查扫描六文档与 TODOS——历史段遭改写 / 现役值残留多份 / 尾部追加速记段 / 「最后更新」新鲜度（W518 挂载：头部滚动链与尾页脚历史链两处链首条目均须 == CHANGELOG 现役段·finditer 全量扫描），……（脚本 check_governance_docs.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-22）
23. **旁文档同步**——（W526 挂载·**W1521 退役**·编号保留防历史引用错位）：判据对象＝.github/workflows/README.md 头部版本行与里程碑行 == CHANGELOG 现役段……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-23）
24. **图表静态自洽**——（W551 挂载：check_chart_data.py——R1 调用 d3.sankey( 必须引用 d3-sankey.min.js 且磁盘存在；R2 可见饼图系措辞（饼图/环形图/圆环图/Pie/Donut）×treemap 实现×无弧形实现 = 错配……（脚本 check_chart_data.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-24）
25. **数据内容一致性**——（W555 挂载，经用户确认：check_content_consistency.py --gate 第 25 门禁——W550 实证三类同页数字矛盾规则化：同实体对/同主语多值、图注数 vs 数组字面长、桑基去重节点数、案例数 vs 边数；--self-test 负样本 4/4……（脚本 check_content_consistency.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-25）
26. **SEO head**——（W630 挂载，经用户裁决：check_seo_head.py 第 26 门禁（slot 自 W591 预留·脚本 W591 建置）——og:image/canonical 全页覆盖·JSON-LD 内联有效·hreflang 配对（89 对）·sitemap 集合一致……（脚本 check_seo_head.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-26）
### 编号与质量防线类（27-47）

27. **W 号区间字面量**——（W628 挂载·**W1521 退役**·编号保留防历史引用错位）：判据对象＝现役叙述面（README/STRUCTURE/CONTRIBUTING/00-导读/方法论 README/workflows README 等）中「W001-Wxxx」覆盖上限 == CHANGELOG 现役 max W……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-27）
28. **可视化可引用性**——（2026-10-02 经用户裁决挂载·第 28 门禁：check_citability.py——B-6 第一步·slot 自 W638 预留·来源 W636 缺口发现/W637 升级路径/W638 出处四字段收编……（脚本 check_citability.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-28）
29. **色盲安全**——（check_chart_colorblind.py --gate，W653 挂载·PD-1a·D-6 裁决 WARN+基线冻结：Machado 二型模拟+CIEDE2000·ΔE<10 成对检查·基线 17428 对冻结、基线外新增 FAIL·口径=light 静态（暗色 computed 态归 ……（脚本 check_chart_colorblind.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-29）
30. **窄屏降级声明**——（check_chart_degrade.py，W654 挂载·PD-1b §4B 选型章配套：site/data 每页须声明 chart-degrade: stacked|scroll-x|simplified|n/a·静态解析不启浏览器·86 页声明全落·wrapper 防静默跳过同前）……（脚本 check_chart_degrade.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-30）
31. **文档口径体检**——（check_doc_sync.py，W663 挂载：五类反向对拍——C2 交接头链链首 ≡ 顶段 / C3 AGENTS §4.2 门禁清单上限 == verify 实况最高槽位 / C4 近 15 提交 W 号 ⊆ 版段 ∪ 对账……（脚本 check_doc_sync.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-31）·**W1524：C1/C4-f 降级**——C1（README 抬头对拍）随级联面收缩退役；C4-f（文件行入库对账）降级 NOTE（检出保留不阻断：推前闸门干净断言 + 51 槽 + autodraft 三层覆盖失效面）
32. **CLAUDE.md 速查层完整性**——（check_claude_md.py，W667 挂载：C1 指针文件存在性 / C2 章节锚点对拍（§N 节标题 + §N-M 节内条目）/ C3 行数 ≤60 / C4 正文禁漂移字面量（现役版本/W###/W 区间·元信息块血缘行豁免）——防速查层断链与数字腐烂……（脚本 check_claude_md.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-32）
33. **head 内容合法性**——（check_html_head_content.py，W672 挂载·WP-1.3：head 区间按序剥离 script/style/noscript 内容与注释后只允许 head 合法开标签（title/meta/link/style/script/base/noscript/template）……（脚本 check_html_head_content.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-33）
34. **CSS 变量引用**——（check_css_var_refs.py，W672 挂载·WP-1.4：style 块内无 fallback var(--x) 必须命中已知定义集——tokens ∪ 同文件 style 块 ∪ 内联 style 属性 ∪ JS 文本（扫描器 3 宽口径·--chain-color 运行时定义豁……（脚本 check_css_var_refs.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-34）
35. **声明分隔**——（check_css_decl_separators.py，W673 挂载·WP-2.6：CSS 缺分号=整条声明静默丢弃（442 处实证）——剥注释后换行形态+同行双通道判定·规则末条豁免（W673 WP-2.3 机械修复归零）……（脚本 check_css_decl_separators.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-35）
36. **孤立选择器**——（check_css_orphan_selectors.py，W673 挂载·WP-2.6：残缀行与后继规则拼成错误后代选择器致规则静默死亡（84 命中+130 连带=214 行删除实证）——逗号结尾合法列表豁免（W673 WP-2.4 修复归零·.detail- 族考古无果删除）……（脚本 check_css_orphan_selectors.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-36）
37. **kpi-card 基类**——（check_kpi_card_base.py，W673 挂载·WP-2.6：W557 基类被 W563 洗掉 122 页裸奔的双保险复发防线——C1 system.css 含全局 .kpi-card 别名基类 + C2 使用页 INLINED 块含该规则（link 直引 system.css 豁免……（脚本 check_kpi_card_base.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-37）
38. **页面内嵌残留标记**——（check_embedded_stale_markers.py，W693 挂载·W692 报告 A-01 用户裁决：json 副本修复批的 EMBEDDED 双路径回归防线——修复前旧值即标记（万圣公主遗物/白虎洞/中将级/STD：/六耳/芭蕉扇钉耙旧措辞/佛位/流沙河/稀柿同/geo3d 旧章值……（脚本 check_embedded_stale_markers.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-38）
39. **故事内时间线双源同步**——（check_story_timeline_sync.py --self-test 三负样本，W695 挂载·第 39 门禁：六轮外审 P1-4——timeline.py KEY_EVENTS 与 site/data/story-timeline.html EMBEDDED_DATA 为人工同步的机……（脚本 check_story_timeline_sync.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-39）
40. **chapter_stats 双源同步**——（check_chapter_stats_sync.py --self-test 两负样本，W699 挂载·第 40 门禁：chapter_stats.py 系纯 regex 确定性分析——重跑生成器为真值与 chapter-stats.html EMBEDDED_DATA 全量比对，gitigno……（脚本 check_chapter_stats_sync.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-40）
41. **AGENTS 分层完整性**——（check_agents_layers.py，W709 挂载·BL-24：L1 摘要层与 L2 主题层结构防线——C1 L2 三件存在含契约 / C2 编号三方对账（AGENTS §4.2 摘要 == gates.md 条目 == verify 实况最高槽位）/ C3 AGENTS 行数上限 ≤4……（脚本 check_agents_layers.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-41）
42. **根级脚本覆盖**——（check_script_coverage.py，W751 挂载）：scripts/ 根级非 `_` 前缀脚本的「有没有机器会跑它」防线（数量随批演进·以磁盘实算为准）——覆盖口径=**四面引用任一**（① tests/** 专项/E2E ② verify_delivery.py 门禁调用 ③ .……（脚本 check_script_coverage.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-42）
43. **可视化数据断言**——（check_chart_values.js，W753 建立·判据类门禁先普查后定阈·挂载与 verify_delivery 同批）：87 个 site/data 可视化页的「**页面真实渲染结果 ↔ 页面数据源**」一致性防线——W753 取证：第 24 槽只做静态文本自洽、tests/unit/……（脚本 check_chart_values.js·全文：archive/docs/gates-detail-ARCHIVE.md#slot-43）
44. **英文站 CJK 校验**——（validate_en.py --all，W768 挂载·W760 F-3 收口）：site/en 全站 138 页「script CJK=0 + chrome CJK 白名单」防线——W760 实证：`HANDOVER`/`V2可视化维度方案` 宣称「138 个 EN 页通过 validate_……（脚本 validate_en.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-44）
45. **目录文档新鲜度**——（W780 挂载·**W1521 退役**·编号保留防历史引用错位）：判据对象＝目录文档双轨层（gen_folder_docs 生成的 INDEX.md 逐文件清单 ↔ 磁盘实况对拍）……（判据见脚本·全文：archive/docs/gates-detail-ARCHIVE.md#slot-45）
> **相邻无编号段「入口索引」**（gen_entry_map.py --check，W1374 挂载·执行位紧跟第 45 槽）：判定 `scripts/ENTRY-MAP.md` 与 `scripts/output/entry-map.json` 与实况一致（入口面七类：门禁注册/CI workflow/git 钩子/Makefile 目标/脚本互调/单测引用/文档提及）。触发=增删脚本/改脚本引用/改治理文档提及面；修法=`python scripts/gen_entry_map.py` 后 `git add` 两产物；末行汇总 `---- 入口索引门禁：N FAIL / N 脚本 ----` 必现（防假绿）。全文：archive/docs/gates-detail-ARCHIVE.md#entry-map。
46. **搜索索引新鲜度**——（check_search_index_fresh.py --gate，W809 挂载）：站内搜索「页面内嵌索引 ↔ 生成器实算」对拍防线——W807 实证：索引自 2026-09-16 前后停更（771 条仅含 61 篇 doc 条目 + 9 条链接仍指向已改名的 `docs/11-报告复盘/` ……（脚本 check_search_index_fresh.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-46）
47. **性能影子槽**——（check_perf_shadow.py --gate，W849 挂载·W828 备料件 §五 单列审批项落地）：性能防线的「本地可见化」槽——perf.yml 是唯一性能门禁（Lighthouse CI · desktop 预设 · 5 URL · 3 runs · LCP ≤4000ms / ……（脚本 check_perf_shadow.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-47）
48. **计划方案合规槽**——（check_plan_template.py --gate，W860 挂载·用户 2026-10-22 明令「探针进门禁」）：docs/11-方案报告/计划方案/*.md 对《任务计划、执行与经验沉淀系统提示词（AI Agent 专用版）》的**结构符合性**防线——判据表（32 项结构判据）复用……（脚本 check_plan_template.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-48）
49. **朱砂实底限额**——（check_vermilion_solid.js --gate，W883 挂载·v4 规格 §3.2「机检口径（阶段 5 门禁落地）」的兑现）：W826 裁决 2（朱砂实底每页 ≤3 处·严口径）的常驻机器断言——B 渠迁移（W864-W873）只做了一次性收敛，本槽把这条线守成防线……（脚本 check_vermilion_solid.js·全文：archive/docs/gates-detail-ARCHIVE.md#slot-49）
50. **GSAP 写法**——（check_gsap_motion.py --gate，W961 挂载·W957 独立脚本升槽·用户批准改管控件）：site/static/js/ 自有 JS 的动效写法常驻机检——此前该目录不在任何静态门禁扫描域内……（脚本 check_gsap_motion.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-50）
51. **提交范围**——（check_commit_scope.py --gate，W1007 挂载·用户 2026-10-29 令「现在做」）：代提三次（W989 级联十四面 / W1002 审查 B3 / W1004 被 W1005 全量提交带走）同一处方——一份提交混进另一批的在途件，归属错位、复查无法按批追……（脚本 check_commit_scope.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-51）
52. **仓库布局**——（check_repo_layout.py --gate，W1011 挂载·用户 2026-10-29「对项目的所有文件进行整理分类」+「全都做」）：「整理分类」若只做一次性搬家，三个月后又长出错位文件——本批盘点即在根目录逮到 `_tmp_chap_sheet.py`（临时脚本）与三个各只装一个真……（脚本 check_repo_layout.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-52）
53. **图表中英对拍**——（check_chart_design_parity.py，W1105 挂载·design 审查 P3-9 实证）：chart-design 是同一页的中英两版（`site/data/chart-design.html` 与 `site/en/chart-design.html`），两页独立演进 ⇒……（脚本 check_chart_design_parity.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-53）
54. **坑表编号唯一**——（check_pitfall_id_unique.py，W1110 挂载·W1106 建置工具·W1107 登记「下一批接线」·本批兑现）：坑表条目的 E-NN 编号是「按编号检索教训」的**唯一键**，但第 31 门禁只统计**条数**、不校验**编号唯一性** ⇒ 两个批次各占同一号时，计数链五……（脚本 check_pitfall_id_unique.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-54）
55. **PowerShell 解析**——（check_powershell_parse.py，W1110 挂载·仓内 .ps1 此前零机器判据）：**病根两面**——① **语法面**：`.ps1` 写坏（括号不配、字符串未闭合）时 `pwsh -File` 只在**运行时**报错 ⇒ 该脚本若属 pre-commit 守门链（`scri……（脚本 check_powershell_parse.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-55）
56. **CSP 增量漂移**——（check_csp_drift.py，W1110 挂载·补既有第 8 槽的归因盲区）：既有第 8 槽 `generate_csp.py --check` 是**全站**校验——任一页内联脚本与 CSP meta 哈希失配即退出 1……（脚本 check_csp_drift.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-56）
57. **CSS 变量自引用**——（check_css_var_selfref.py，W1110 挂载·本批施工⑤核档时实测抓出的真实缺陷）：**病根**——W1108 批把 chart-design 两页 INLINED 副本 `:root` 里的图表令牌定义改成「`--chart-1: var(--chart-1)`」**自引用……（脚本 check_css_var_selfref.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-57）
58. **动效守卫覆盖**——（check_motion_guard.py，W1135 挂载·遗留① 根治 + 防复发）：**病根**——站内 reduced-motion 契约（DESIGN.md §5.3）要求用户开启「减少动态效果」时 d3 图表的 `.duration()/.delay()` 必须归零，但既有门禁只清零*……（脚本 check_motion_guard.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-58）
59. **design 资产清单对拍**——（check_design_asset_manifest.py，W1135 挂载·遗留③ 根治 + 防复发）：**病根**——design 审查 P2-5 实测 `assets/design/` 目录文档声明了磁盘上不存在的文件，且代码块里的旧目录树整段指向已废弃的一次性工作区（`tmpe/_rep……（脚本 check_design_asset_manifest.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-59）
60. **tooltip 多行间距**——（check_tooltip_spacing.py，W1135 挂载·遗留② 根治 + 防复发）：**病根**——W1105 批把 EN 站私有 `.tooltip{}` 盒样式收敛为规范 `.chart-tooltip`，但遗留 ZH 页的 `.tooltip div + div { margin……（脚本 check_tooltip_spacing.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-60）
61. **数据集溯源**——（check_dataset_provenance.py，W1141 挂载·数据层防退化）：**病根**——22 节点 / 32 边人物关系数据在 W1138 补齐 `faction` / `chapters` / `rationale` / `evidence` / `weight` 等溯源字段后……（脚本 check_dataset_provenance.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-61）
62. **reader 完整性**——（check_reader_integrity.py，W1149 挂载·622 页此前无专属判据）：**病根**——`site/reader` 由 `build_reader.py` 独立生成，既不进 `check_inlined_css` 的 `site/data|en` 扫描面，也没有占位/链接……（脚本 check_reader_integrity.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-62）
63. **数据集清单**——（check_dataset_manifest.py，W1149 挂载·dataset 快照层防退化）：**病根**——`dataset/README.md` 由一次性提取器生成后冻结，实测索引 41/44、体积与「40/80」声明失真、示例文件不存在……（脚本 check_dataset_manifest.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-63）
64. **移动视口**——（check_mobile_viewport.py，W1165 挂载·V4 375px 回归批产出）：**病根**——移动端可用性此前全门禁零覆盖：第 30 槽只查「是否声明了降级形态」，不查声明落地后的真实渲染；交互后态探针（W1147）覆盖开合组件但不量尺寸……（脚本 check_mobile_viewport.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-64）
65. **导航一致性**——（check_nav_parity.py，W1167 挂载·MVP 迁移批③）：**病根**——audit-1 唯一 major（跨页主导航不一致）以 20 个签名族实证（reader 616 页一套工具条、data 82 页一套、en 五套、root 各页各一套）……（脚本 check_nav_parity.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-65）
66. **数据徽标**——（check_data_badge_coverage.py，W1167 挂载·MVP 迁移批③）：**病根**——audit-6 透明度不一致：旧「数据源：」行实测 11 种口径（53 页「页面内嵌 EMBEDDED 数据…」行话、24 页「嵌入版本（如需加载最新数据…）」指引式、1 页完全缺失），……（脚本 check_data_badge_coverage.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-66）
67. **统计事件契约**——（check_stat_events.py，W1168 挂载·统计单轨收敛批）：**病根**——埋点面此前只有「人工读 `spark-output/metric.json`」一条判断路径：删掉一处 `XYstats.count(...)`、把事件名改成同义词、或清单与代码各说各话，页面照常渲染、CS……（脚本 check_stat_events.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-67）
68. **dashboard KPI**——（check_dashboard_kpi.py，W1170 挂载·V1「现有页面内容深化」首批）：**病根**——`site/dashboard.html` 的 A 系列 KPI 卡片是硬编码数字，与 `scripts/output/stats.json`（`scripts/stats.py` 磁盘……（脚本 check_dashboard_kpi.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-68）
69. **模板结构契约**——（check_template_contract.py·W1178）——把「检索假阳性」判据化：模板（及 `--target` 新页）必须含四项**完整标签串**（`<div class="cite-block">` / `<div id="dataSource">` / `<meta name="……（脚本 check_template_contract.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-69）
70. **产物服务地址**——（check_no_hardcoded_endpoint.py·W1208）——静态产物（L2）不得内嵌服务端地址（契约 C-8）：合法形态只有**构建期占位符**（文本位 `__XIJ_SERVICE_BASE__` / CSP 面 `https://xij-service-base.invali……（脚本 check_no_hardcoded_endpoint.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-70）
71. **占位符哈希载体**——（check_placeholder_hash_carrier.py·W1210）——构建期占位符**不得落在 CSP 哈希载体上**：内联 `<script>` 块正文（CSP `script-src 'sha256-…'` 的哈希输入）或 `<script src>` 属性值 ⇒ 部署期替换改字……（脚本 check_placeholder_hash_carrier.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-71）
### 第 69 槽 · 模板结构契约详细定义（check_template_contract.py · W1178）

**起因（检索假阳性两例）**：W1177 用 `grep -c cite-block site/_template.html` 得到 7 就判定
「模板已有引用块」，实际那 7 处全是 CSS 选择器（`.cite-block` / `.cite-item` / …），HTML 结构 0
⇒ 新页 citability C3 判红；W1175 只 grep `site/` 就断言「`STATUS_TEXT` 无定义」，实为正本在
`scripts/w1167_badge_inject.py`。两者共同点：**检索给了个数就下结论，且结论不可复算**。

**判据**：
- C1 结构存在性——模板必须含四项**完整标签串**：`<div class="cite-block">`（第 28 槽 C3）、
  `<div id="dataSource">`（C1/C2/C4 扫描锚点）、`<meta name="description"`（第 26 槽 R1）、
  `<!-- chart-degrade:`（第 30 槽）。**类名 / CSS 选择器命中一律不算证据**。
  `--target site/data/81-hardships.html` 时连同新页一起验（`--post` 的第 8 步）。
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

72. **emoji 残留棘轮**——（check_emoji_icons.py·W1232）——审计登记「emoji/icon 探针挂槽裁决」清偿：W941 起的 UI 图标位 emoji 残留 623 处存量一刀 FAIL 不可执行（同 W1155 1702 单侧键教训），挂载形态裁决为 「静态残留只降不升」基线棘轮——`scrip……（脚本 check_emoji_icons.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-72）
73. **reader/RSS 产物新鲜度**——（check_reader_rss_fresh.py·W1232）——审计登记「reader/rss 新鲜度门禁」 清偿：site/reader（build_reader.py 从 docs 生成 <!--stats:site_reader_html--> 页·随口径演进以实跑为准）与 site/rss.xml（gen_rss.py）此前零新鲜度 判据……**口径（W1532 消歧）**：产物面 = max(git 最后提交, 工作树 mtime)（W1232 防鸡生蛋）；「重跑归绿但提交史笔序仍落后」（rss 内容无 diff 不可提交）为无害假绿面，已显性化 NOTE；笔序成因此由 closestatus 联动 gen_rss 机判消除（W1532·CHANGELOG 翻转后必刷 rss 同笔提交）……（脚本 check_reader_rss_fresh.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-73）
74. **治理文档体积窗口**——（check_doc_size_budget.py·W1232·P2-4 升格）——对抗审查 2026-11-06 登记 「verify_delivery 不挂 check_doc_size_budget（C7/密度判据 pre-commit 不可见）·挂载=铁律 8 须用户批准」， 用户令开工即批……（脚本 check_doc_size_budget.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-74）
75. **明暗两态截图差异**——（check_screenshot_theme_delta.py·W1264·E-245 机器化）——坑位 E-245：视觉改动的 截图「看起来不一样」不等于「真的不一样」（暗色态可能整版复制亮色图，而探针全绿）……（脚本 check_screenshot_theme_delta.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-75）
76. **公共层样式覆盖率**——（check_public_layer_coverage.py·W1264·样式治理棘轮）——「换皮能否终结拼贴感」不取决于设计多好看，而取决于**新语言的公共层能管住多少页面样式**。实测现役：875 页实用 953 个 class，公共层覆盖 113（**11.9%** 宽口径·选择器……（脚本 check_public_layer_coverage.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-76）
77. **视觉身份判据**——（check_design_identity.py·W1264·E-250 机器化）——坑位 E-250：给「无上下文」设计任务写简报时，**禁令会定义答案空间**，把正解挡在空间外 ⇒ 产出「正确但无身份」的东西……（脚本 check_design_identity.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-77）
78. **EN 数据源语言隔离**——（check_en_data_source.py·W1265·机器盲区补齐·第 1 档 1-2）——EN 页不得装载中文数据集（解析后落在 site/data/json/ 即违例）。口径：解析页面 JSON 装载调用点（E1 字面量 / E2 动态拼接），http 语义以 site/ 为站根……（脚本 check_en_data_source.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-78）
79. **回退块保真度**——（check_fallback_fidelity.py·W1265·第 1 档 1-8）——离线回退块不得以 mock 充数：F1 变量名含 MOCK 或命中强标记表（mock 数据 / fallback mock / embedded mock / 示例数据 / 演示数据）即违例……（脚本 check_fallback_fidelity.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-79）
80. **SVG 文字对比度**——（check_svg_text_contrast.py + svg_text_contrast_probe.js·W1265·第 1 档 1-9）——SVG 文字对页面底色的对比度 ≥ 3:1（WCAG 相对亮度）……（脚本 check_svg_text_contrast.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-80）
81. **页面引用闭合性**——（check_json_copies.py·W1265·第 1 档 1-10；旧名 _check_json_copies.py 保留为兼容入口）——页面引用的 JSON 目标必须在部署面真实存在（不存在 ⇒ http 下 404 静默回退）……（脚本 check_json_copies.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-81）
82. **图表内容完备度**——（check_chart_content_completeness.py·W1266·批二新增）——内容层判据：C1 数据来源标注（来源语义词表 ∩ 真值源锚点词表**双命中**且归一化长度 ≥8 字符）· C2 结论/洞察段 · C3 tooltip 可查细节 · C4 多系列无图例（单系列须在豁……（脚本 check_chart_content_completeness.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-82）
83. **SVG 标签裁切与重叠**——（check_chart_label_clipping.py + chart_label_clipping_probe.js·W1266·批二新增）——量测：每个 svg text 的屏幕包围盒 vs **所属 svg 的视窗（元素内容盒）**（UA 默认 `svg:root{overflow:hi……（脚本 check_chart_label_clipping.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-83）
84. **归档覆盖（T5/T6）**——（check_archive_health.py --gate·W1336·用户 2026-11-27 批准升为阻断）——判据两条：**T5 覆盖完备性**——台账（正本 + 台账归档）里**声明已收官/已闭环/已落地/已推送**的 W 号，必须在 CHANGELOG 正本或 CHANGELOG 家……（脚本 check_archive_health.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-84）
85. **人物出场双源同步**——（check_character_appearance_sync.py·W1518·S-24 家族化补对）——`scripts/B_人物/character_appearance.py` 为确定性词频统计：重跑生成器得当前真值 JSON，与 `site/data/character-appearan……（脚本 check_character_appearance_sync.py·全文：archive/docs/gates-detail-ARCHIVE.md#slot-85）
86. **契约门禁槽**——（check_contract.py --gate，W1548 挂载）：统一数据契约层的**结构符合性**防线——判据 **14 项**（W1556 订正：A10 升阻断 + A12 新增）（A1 覆盖 45/45 · A2 分型必填（两级必填表·不以 null 占位冒充必填）· A3 枚举零丢失（含编码关系边记录级对拍）· A4 量纲合法（校验 weight↔档位**事实**而非自述字段）· A5 派生根唯一（全仓无 dataset/derived/）· A6 冻结期望集**双向**对拍（类型+数量+产物多出路径也判红）· A7 源漂移（source_sha 对拍·把 S5 能力并入本槽使其真正进交付链）· A8 id 唯一（主键 = 记录路径 + id）· A9 源记录块覆盖（源内每个叶子记录块须被期望集登记⇒缺口可见可测）· **A10 端点引用完整性·阻断级**（W1556 由 WARN 升级·零悬挂·实测 0/1156·拓扑裁定正本 contract_topology.json）· A11 映射表与 auxiliary 内容一致性（映射表仅由冻结集派生 + auxiliary 内容与源等值）· **A12 拓扑登记表一致性**（登记表 ↔ 冻结期望集 T1-T6 机器对拍·转级单改任一侧即红）· 共享语义回目 · 共享语义 evidence·unit）。配套：modernization/tools/contract.py（契约化工具·对 dataset/ 只读）+ contract_topology.json（拓扑核定登记表）+ contract_schema.py（枚举与量纲单一事实源）+ contract_expectations.json（人工审核冻结的静态快照）+ gen_contract_map.py（映射表生成器·仅从冻结集派生）。**负样本自证**：--self-test 在真实产物副本注入 **10 类**坏数据逐类必红（W1556 增 endpoints 端点悬挂类；含删 weight_kind 绕过量纲校验 / 篡改 metric values / 篡改 entity name）
87. **发布镜像槽**——（check_content_publish.py --gate，W1557 挂载·T14/L-32·规格 D8）：发布映射闭合防线——契约数据集的**构建期发布镜像**（build_pages.py 步 [1/9] 把 modernization/content/dataset/*.json 原样字节复制到 site/content/dataset/·Pages 只发布 site/，漏复制 ⇒ 线上 404）须满足三判据：**P1 覆盖**（权威根每件都有镜像）· **P2 同哈希**（每对 SHA-256 逐字节一致·禁改写）· **P3 零多杂**（镜像面不得有权威根之外文件——防权威根改名后的陈旧孤儿与「第二个派生根」回潮·规格 D3 镜像受控面）。**负样本自证**：真实镜像副本注入缺件/篡改/多杂三类逐类必红
88. **快照对拍槽**——（check_snapshot_parity.py --gate，W1557 挂载·T14/L-32·规格 §3.3）：交付形态「HTTP 优先 + 离线快照」的对拍半边——build-manifest 每页面的**离线快照**（assets/snapshots/*.html）与**样板页内嵌回退块**（site/samples/*.html）中的 `EMBEDDED_DATA` 须与 HTTP 主路径数据（site/content/dataset/<asset>）**JSON 语义等值**（canonical 逐键对拍·不依赖键序空白），且 endpoint 须为**相对路径**（禁 `/content/...` 根路径——Pages 部署在子路径 /xiyouji/ 下根路径会 404）。**负样本自证**：真实 site/ + snapshots + manifest 副本注入快照漂移/页内回退漂移/根路径端点三类逐类必红
89. **md 路径字面槽**——（check_md_path_literals.py --gate，W1573 挂载·L-34/盲点 B9）：权威面 md **散文中的路径字面**存在性——lint_links 只覆盖 markdown 链接形态，散文提及是盲域（W1542 断链改写漏网 2 处同根）。扫描域=根权威 md+docs/00-导读+docs/agent（含 archive-criteria 正本）+docs/10-方法论沉淀；豁免=CHANGELOG/TODOS/HANDOVER/对账表/遗留总账（历史登记与证据引用行）+`archive/` 前缀声明惯例+URL 片段。**负样本自证**：--self-test 合成树注入死路径（必红）/archive 前缀（放行）/URL 片段（放行）三形态逐一断言
## 判据变异测试台（X-3 · W1376 建 · W1377-W1382 扩至 38 条·历史高频门禁全覆盖）

> **为什么单列**：门禁的 `--self-test` 只证明「脚本能跑、对已知样例判对」；它不证明「能抓到被注入的缺陷」。只有「往受检对象里注入一个真缺陷 → 门禁必须转红」才算验证过判据。没有规格的门禁，等于**未验证的 oracle**。

**工具**：`scripts/mutation_lab.py`（只读；`--apply` 只在副本里注入，主工作树一律拒绝）

### 建副本（W1530 起：测试台自管一次性副本）

```bash
py -3 scripts/mutation_lab.py --apply --profile          # 缺省自建 3 个一次性副本并发跑（MUT_JOBS 覆盖）
py -3 scripts/mutation_lab.py --apply --worktree ../xiyouji-mut   # 单副本调试轨（显式给路径）
```

**为什么并发度落在 3 副本、且必须一副本一规格**（W1530 定界实测：串行 49.3s → jobs=3 35.7s，
jobs=4/6 分别 36.6/34.9s 不再涨）：注入的缺陷对**全树可见**，同一副本内并跑会让 A 规格的缺陷把
B 规格的门禁判红（负对照 `expect=PASS` 尤其被串扰误判成判据失灵）⇒ 只能复制隔离；而每副本约 1GB、
克隆是纯 IO（副本开工耗时 7.6s→11.2s），规格合计随并发反胀（39.8s→62-67s）⇒ 收益在 3 触底。
调度用共享队列（work-stealing）而非静态分桶：逐规格耗时跨两个数量级（0.06s-7.6s）。
防假绿三面：`ran != 规格数` 判红（分片漏跑）· 副本异常记 SHARD_ERROR 且 rc≠0 · 每副本 finally 必删。

**为什么不用「只拷文本件」的瘦拷贝**：瘦树 6345 文件 / 199MB / 27 秒更快，但 `目录文档 / 文档口径 / 脚本覆盖 / 降级声明` 等多类门禁的基线直接红（缺图片、缺 `scripts/output` 派生件），**只能覆盖约 10 个门禁**。完整 worktree 才能覆盖高频门禁——实测 20 条规格在 worktree 上 `ran=20 bad=0`。

**两条硬前置**：
1. 副本必须是**独立 git 仓库**（worktree 天然满足）。`check_pitfall_id_unique` 用 git 差分识别「新增条目」——无基线时重号只降级为 NOTE（W1376 实测：`新增条目 0 条`、rc=0；建基线后立刻 rc=1）。
2. 有 playwright 依赖的门禁（`check_chart_values` / `check_vermilion_solid`）在副本里需要规格带 `node_deps: true` 才跑得动（W1380 起自动拷 playwright 两包，见下「实操坑位」）——不带该字段的浏览器规格会在副本里崩溃并被误记「判红成功」。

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
| MUT-009 | 41 AGENTS分层 | 破坏 gates.md 顶槽（第 89 条）编号形态 | 红·`文档口径体检` |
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
