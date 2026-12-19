# scripts/ 顶层工具清单（机器生成）

> **本文件由 `scripts/gen_tools_inventory.py` 生成——禁手改**；刷新=`py -3 scripts/gen_folder_docs.py --refresh`（随目录文档刷新链）或直跑该脚本（`--check` 可对账）。
> 范围=git 跟踪态顶层 `*.py|*.js|*.mjs`（子目录与 gitignore 本地件不在内）；用途=模块 docstring 首行。
> 场景化路由（要做什么→用哪个）见 [../README.md](../README.md) 场景速查表。

生成时间：2026-12-20 00:36

共 **261** 件（门禁与校验 123 · 批次与登记 12 · 统计与对账 3 · 生成与索引 11 · 运维与临时区 1 · 工具 104 · 一次性（下划线前缀） 7）

## 门禁与校验（123）

| 脚本 | 用途 |
|:---|:---|
| `check_action_refs.py` | W1067 · action ref 完整性门禁——「CI 引用的每个 action 必须是该仓库真实存在的完整 SHA」。 |
| `check_agents_layers.py` | AGENTS 分层完整性门禁（第 41 槽 · W709）——L1 摘要层与 L2 主题层的结构防线。 |
| `check_archive_health.py` | check_archive_health.py — 归档区健康探针（W994 建·报告型 exit 0）。 |
| `check_audit_trigger.py` | check_audit_trigger.py — 对抗式审查触发器（W1000 建·与复盘触发器同族的第三哨）。 |
| `check_backlog_review.py` | check_backlog_review.py — Backlog 登记面对账触发器（W1021 建·与对抗审查触发器同族第四哨）。 |
| `check_batch_naming.py` | check_batch_naming.py — 批次命名 v2 判据（W1428 立·P0 只报不拦） |
| `check_capacity_budget.py` | check_capacity_budget.py — 架构方案 v2 §8.3「容量阈值（10 条）」实算门禁（W1205）。 |
| `check_cascade_line_anchor.py` | check_cascade_line_anchor.py — 级联三文档面「行锚定」不变量自证（跨批复用判据 · W1005 建） |
| `check_chapter_stats_sync.py` | check_chapter_stats_sync.py — chapter_stats 双源同步校验（S-24 家族化首对·W699）。 |
| `check_character_appearance_sync.py` | check_character_appearance_sync.py — 人物出场统计双源同步校验（S-24 家族化·W1518·第 85 门禁 |
| `check_chart_colorblind.py` | check_chart_colorblind.py — 第 29 门禁 · 图表配色色盲安全（PD-1a · W653） |
| `check_chart_content_completeness.py` | check_chart_content_completeness.py — 第 82 门禁 · 图表内容完备度（W1266 线 A1 · 建尺子 |
| `check_chart_data.py` | check_chart_data.py — 图表静态自洽门禁（W551 挂载·verify_delivery 第 24 门禁）。 |
| `check_chart_degrade.py` | check_chart_degrade.py — 第 30 门禁 · 窄屏降级声明（PD-1b · W654） |
| `check_chart_design_parity.py` | check_chart_design_parity.py — chart-design 中英对拍检查（W1105·design 审查 P3-9） |
| `check_chart_label_clipping.py` | check_chart_label_clipping.py — 第 83 门禁 · SVG 标签裁切与重叠（W1266 批二 · 线 B1） |
| `check_chart_values.js` | W1265 批一（判据补盲 1-1）：EN 面独立基线文件——分面冻结·分面拒通过。 |
| `check_citability.py` | 第 28 门禁 · 可视化可引用性检查（check_citability.py） |
| `check_citations.py` | 原著引文硬验证（W503 第 20 门禁·W737 扩展三检）：规范引文行 + 归属对白 + 语料保真。 |
| `check_claude_md.py` | CLAUDE.md 速查层完整性门禁（第 32 门禁 · W667/S-02）——防速查层断链与数字腐烂。 |
| `check_commit_scope.py` | check_commit_scope.py — 第 51 门禁：提交范围（索引 ⊆ 本批 spec·W1007 挂槽） |
| `check_content_consistency.py` | check_content_consistency.py — W555 方案 C 数据内容一致性检查（L1 站内自洽 / L2 站-datase |
| `check_content_hygiene.py` | check_content_hygiene.py — 全仓内容卫生扫描（W973 沉淀·W967 问责的全仓版探针）。 |
| `check_contract_smoke.js` | scripts/check_contract_smoke.js — W583：契约冒烟门禁（O3·file:// EMBEDDED 路径） |
| `check_corruption.py` | check_corruption.py — 机械腐蚀与插件引用静态门禁（W424 复盘沉淀） |
| `check_crop.py` | check_crop.py — 验站点版与 og 卡「裁切没有切坏主体」 |
| `check_cross_line_rewrite.py` | check_cross_line_rewrite.py — 同族扫描：改写面正则的「跨行静默删内容」风险清单 |
| `check_csp_drift.py` | check_csp_drift.py — 内联脚本 CSP 零漂移**增量**判据（W1110 新增第 56 槽）。 |
| `check_css_decl_separators.py` | 声明分隔门禁（第 35 门禁 · W673/WP-2.6）——防 CSS 缺分号静默吞声明。 |
| `check_css_inline_residue.py` | check_css_inline_residue.py — 页面内联 CSS「选择器残渣」判据（W1273 立） |
| `check_css_orphan_selectors.py` | 孤立选择器门禁（第 36 门禁 · W673/WP-2.6）——防选择器残缀/裸标签残缺行。 |
| `check_css_var_refs.py` | CSS 变量引用门禁（第 34 门禁 · W672/WP-1.4）——防 style 块引用未定义 CSS 变量。 |
| `check_css_var_selfref.py` | check_css_var_selfref.py — CSS 变量**自引用**判据（W1110 新增·随第 54/55/56 槽同批建置）。 |
| `check_dark_heatmap_ramps.py` | check_dark_heatmap_ramps.py — 热力图暗色态色阶可见性守卫（暗色门禁第 80 槽的离线前置判据）。 |
| `check_dark_state_gate.js` | scripts/check_dark_state_gate.js — W579：暗色态门禁（O2 常驻化，挂 screenshot-review |
| `check_dashboard_kpi.py` | check_dashboard_kpi.py — 第 68 门禁 · 首页 KPI 与统计快照对拍（W1170） |
| `check_data_badge_coverage.py` | check_data_badge_coverage.py — 第 66 门禁 · 数据徽标覆盖（W1167 · MVP 迁移批③） |
| `check_data_copy_chain.py` | check_data_copy_chain.py — 数据副本链值级对账门禁（W920 建置·B-W855-04 清偿）。 |
| `check_data_drift.js` | W1265 批一（判据补盲 1-6）：扩面到 site/en（138 页）——原实现只扫 site/data。 |
| `check_dataset_manifest.py` | 第 63 门禁：dataset 清单与 schema 对拍（README ↔ 磁盘 / 量纲 / 端点 / 空值 / 废弃标记）。 |
| `check_dataset_provenance.py` | 人物关系数据溯源校验器（W1138 建·W1141 挂第 61 槽）。 |
| `check_db_schema.py` | check_db_schema.py — DB schema 门禁（W917 建置·B-DB-05 清偿）。 |
| `check_dep_vulns.py` | check_dep_vulns.py — 依赖漏洞巡检（W1432 建·推送后自动处理） |
| `check_design_asset_manifest.py` | check_design_asset_manifest.py — assets/design 目录清单对拍判据（W1135·遗留③） |
| `check_design_doc_drift.py` | check_design_doc_drift.py — 设计令牌文档对账门禁（PD-5 · W652） |
| `check_design_identity.py` | check_design_identity.py — 视觉语言的「身份」判据（W1264 立·E-250 机器化） |
| `check_doc_numbers.py` | check_doc_numbers.py — 文案数字与证据件键值逐字对表闸（W1116 建） |
| `check_doc_size_budget.py` | check_doc_size_budget.py — 治理文档体积窗口门禁（W960 建 · 文档规范 §8 机器化）。 |
| `check_doc_sync.py` | 文档口径体检 doc-sync（第 31 门禁 · W663）——代码/提交是真值源，文档当前态声明是派生物。 |
| `check_docker_pin.py` | check_docker_pin.py — W1194：Dockerfile 基础镜像必须钉到不可变 digest。 |
| `check_dual_source_scan.py` | check_dual_source_scan.py — 双源对发现器（S-24·W699）。 |
| `check_dynamic_links.py` | check_dynamic_links.py — JS 动态链接存在性门禁（补 lint_links 静态扫描盲区）。 |
| `check_embedded_stale_markers.py` | 第 38 门禁：页面内嵌残留标记（W693·W692 报告 A-01 用户裁决挂载）。 |
| `check_emoji_icons.py` | W949 · 报告型探针：UI 图标位 emoji 残留 + 图标渲染正确性 |
| `check_en_data_source.py` | check_en_data_source.py — 第 78 门禁 · EN 数据源语言隔离（W1265 批一·判据补盲 1-2）。 |
| `check_external_rule_coverage.py` | check_external_rule_coverage.py — W1196：外部规则覆盖面审计守卫。 |
| `check_fallback_fidelity.py` | check_fallback_fidelity.py — 第 79 门禁 · 回退块保真度（W1265 批一·判据补盲 1-8）。 |
| `check_folder_docs.py` | check_folder_docs.py — 目录文档新鲜度门禁（W780 建立·verify_delivery 第 45 槽）。 |
| `check_frontmatter.py` | 元信息块 v2 门禁（W501 第 18 门禁）：校验 docs/01-06 新文件含血缘 + 核验状态 4 字段。 |
| `check_glossary.py` | 术语一致性门禁（W502 第 19 门禁）：术语表.md ↔ dataset/glossary.json 双向同步 + 规范词锚定。 |
| `check_gov_doc_claims.py` | check_gov_doc_claims.py — 治理文档数字断言对账器（W967 建·举一反三沉淀）。 |
| `check_governance_docs.py` | check_governance_docs.py — 治理文档维护契约门禁（W477 后 WARN 起步 · W781 转正 FAIL） |
| `check_gsap_motion.py` | check_gsap_motion.py — GSAP 动效写法机检门禁（W957·**独立脚本·不改管控文件**）。 |
| `check_html_head_content.py` | head 内容合法性门禁（第 33 门禁 · W672/WP-1.3）——防注入器把 body 内容写进 <head>。 |
| `check_icon_fields.py` | W949 · 第 50 门禁扩展：字段图标位判据（avatar / icon / flag / stage） |
| `check_index_health.py` | 索引健康门禁（W500 转正，verify_delivery 第 17 门禁）。 |
| `check_inlined_css.py` | check_inlined_css.py — 页面样式来源完整性门禁（W495 转正 · W1274 口径修订）。 |
| `check_install_pins.py` | check_install_pins.py — W1194：workflow 安装命令必须钉到精确版本。 |
| `check_interaction_binding.py` | check_interaction_binding.py — 交互绑定门禁（W908 建置·T-18/A-T07-05）。 |
| `check_js_syntax.js` | W591（经用户批准）：非 JS 数据块（application/ld+json、application/json、importmap 等） |
| `check_js_syntax.py` | Check inline JS syntax in HTML files using `node --check`. |
| `check_json_copies.py` | check_json_copies.py — 第 81 门禁 · 页面引用 → 已部署 闭合性（W1265 批一·判据补盲 1-10） |
| `check_kpi_card_base.py` | kpi-card 基类门禁（第 37 门禁 · W673/WP-2.6）——防全局基类再被批量操作洗掉 / 页面漏分发。 |
| `check_lfs_text_purity.py` | check_lfs_text_purity.py — 文本文件不得被 LFS 托管（W1214 立·PR #171 CI 红灯根因判据） |
| `check_mobile_viewport.py` | check_mobile_viewport.py — 第 64 门禁 · 移动视口触摸与裁剪（W1165 · V4 375px 回归） |
| `check_motion_ban.py` | check_motion_ban.py — Phase E E6 转正门禁（D4 动效禁止清单） |
| `check_motion_guard.py` | check_motion_guard.py — d3 动效守卫覆盖率判据（W1135·遗留① 根治 + 防复发） |
| `check_nav_parity.py` | check_nav_parity.py — 第 65 门禁 · 导航一致性（W1167 · MVP 迁移批③） |
| `check_no_brand_refs.py` | check_no_brand_refs.py — 品牌字面量零命中守卫（W836·N2「归档检测器复活到活面」） |
| `check_no_goatcounter.py` | check_no_goatcounter.py — 统计「具名例外面」对账守卫（W806 建立 · W1167 重指向）。 |
| `check_no_hardcoded_endpoint.py` | check_no_hardcoded_endpoint.py — 产物面「服务端地址硬编码」守卫（W1205 · 契约 C-8） |
| `check_orchestration_refs.py` | check_orchestration_refs.py —— 编排面引用存在性门禁（W1154 新建·基础设施审计 §6 建议）。 |
| `check_page_admission.py` | check_page_admission.py — 新建页准入门禁（W916 建置·C-W818-01 清偿·静态版）。 |
| `check_page_css_deps.py` | check_page_css_deps.py — 页面样式表依赖普查（W1273 立·批三归并的硬前置） |
| `check_parser_anchor_coverage.py` | check_parser_anchor_coverage.py — 解析器锚点覆盖面扫描（W965 沉淀·W964 双虫探针常驻化）。 |
| `check_path_form.py` | 路径形态机检（R-3）。堵住坑表里出现 155 次的「路径形态」类返工。 |
| `check_perf_shadow.py` | check_perf_shadow.py — 性能影子槽判据件（W849 建立·verify_delivery 第 47 门禁）。 |
| `check_periodic_ops.py` | check_periodic_ops.py — 周期运维到期机器哨（W1517 建·周期运维清单 W1222 清单的到期面）。 |
| `check_pitfall_id_unique.py` | check_pitfall_id_unique.py —— 坑表编号唯一性判据（W1106 建）。 |
| `check_pitfalls_split.py` | check_pitfalls_split.py —— 坑表六主题拆分结构判据（W1290 拆分的结构守卫）。 |
| `check_placeholder_hash_carrier.py` | check_placeholder_hash_carrier.py — 构建期占位符不得落在 CSP 哈希载体上（第 71 槽 · W1210） |
| `check_plan_template.py` | check_plan_template.py — 第 48 门禁：计划方案模板符合性（增量口径·W860） |
| `check_powershell_parse.py` | check_powershell_parse.py — PowerShell 脚本可解析性判据（W1110 新增第 55 槽）。 |
| `check_public_layer_coverage.py` | check_public_layer_coverage.py — 公共层样式覆盖率下限与棘轮（W1264 立） |
| `check_public_repo_secrets.py` | check_public_repo_secrets.py — 公开仓敏感内容扫描（可复跑防线） |
| `check_reader_integrity.py` | 第 62 门禁：site/reader 完整性（C1 占位词 / C2 GitHub 链接 / C3 单 h1 / C4 标题唯一）。 |
| `check_reader_rss_fresh.py` | check_reader_rss_fresh.py — reader 站与 RSS 产物新鲜度门禁（W1232·审计登记「reader/rss  |
| `check_reference_gaps.py` | check_reference_gaps.py — T3 引用缺口清单（双轴可复算扫描·W1505 建）。 |
| `check_refresh_order.py` | 生成器产物顺序断言（R-5）。堵住「先 refresh 再 add」这类隐性知识（W1019 实证）。 |
| `check_registration_surface.py` | check_registration_surface.py — 登记面一致性自检闸（W1116 建） |
| `check_repo_layout.py` | check_repo_layout.py — 第 52 门禁：仓库布局（W1011 挂槽·用户 2026-10-29「全都做」） |
| `check_screenshot_gates.js` | check_screenshot_gates.js — 图表/渲染动态门禁（W551 新建，挂 screenshot-review workfl |
| `check_screenshot_scope.py` | check_screenshot_scope.py — 截图审查 scope 判定（单一事实源·W1126 建） |
| `check_screenshot_theme_delta.py` | check_screenshot_theme_delta.py — 明暗两态截图必须真的不同（W1264 立·E-245 机器化） |
| `check_script_coverage.py` | check_script_coverage.py — 根级工具脚本覆盖门禁（第 42 槽 · W751 挂载） |
| `check_search_index_fresh.py` | check_search_index_fresh.py — 站内搜索索引新鲜度门禁（W809 建立·verify_delivery 第 46 槽 |
| `check_segment_gaps.py` | check_segment_gaps.py — 历史缺口体检（W1127·T74 遗留 B 的前置） |
| `check_seo_head.py` | check_seo_head.py — SEO head 完整性常驻检查（W591 SEO 清零）。 |
| `check_stat_events.py` | check_stat_events.py — 第 67 槽 · 统计事件契约对拍（W1168） |
| `check_story_timeline_sync.py` | check_story_timeline_sync.py — 故事内时间线双源同步校验（W694 六轮外审 P1-4 落地）。 |
| `check_structure.py` | check_structure.py — 全站内联 <style> CSS 结构平衡静态门禁（W457 沉淀） |
| `check_svg_text_contrast.py` | check_svg_text_contrast.py — 第 80 门禁 · 图表 SVG 文字对比度 ≥ 3:1（W1265 批一·判据补盲  |
| `check_template_contract.py` | check_template_contract.py — 第 69 槽 · 模板结构契约 / 检索假阳性判据（W1178）。 |
| `check_token_coverage.py` | check_token_coverage.py — Phase E E6 转正门禁（M2/M3：页面私有 <style> 令牌覆盖率） |
| `check_tooltip_spacing.py` | check_tooltip_spacing.py — tooltip 多行间距判据（W1135·遗留② 根治 + 防复发） |
| `check_vermilion_solid.js` | ---------- 纯逻辑（导出供单测·不触浏览器） ---------- |
| `check_w_range_literal.py` | check_w_range_literal.py — W 号区间字面量门禁（W628 挂载·第 27 门禁）。 |
| `detect_unwrapped_tables.py` | Detect tables without horizontal scroll wrapper in site/data HTML files. |
| `lint_links.py` | lint_links.py — 站内/外链校验工具（纯标准库）。 |
| `validate_en.py` | Validate an EN viz page: chrome CJK must be whitelist-only; script CJK m |
| `verify_chapters.py` | 验证 text-search.html 100 回文本完整性。 |
| `verify_delivery.py` | verify_delivery.py — 零依赖交付校验门禁（Senior Developer 设立） |
| `verify_v2_pages.js` | v2.0 新功能验证：dashboard 全站搜索浮层 + 3 新页面加载 + console 错误检查 |

## 批次与登记（12）

| 脚本 | 用途 |
|:---|:---|
| `archive_file.py` | archive_file.py — 项目归档工具（W735 建·文档规范 §5 配套执行器）。 |
| `archive_ledger_rows.py` | archive_ledger_rows.py — 台账对账表行归档常驻工具（W970 建·W968 一次性拆分的工具化）。 |
| `archive_segments.py` | archive_segments.py — 治理文档版段滚动归档常驻工具（W960 建 · W921 三道守恒断言沉淀）。 |
| `archive_tier2.py` | archive_tier2.py — 归档件二级归档工具（W994 建·文档规范 §11.2 tier-2 条款执行器）。 |
| `batch_cascade.py` | batch_cascade.py — W 批次文档级联常驻脚本（W542 新建·AGENTS §4.3 三新规④配套）。 |
| `check_review_trigger.py` | check_review_trigger.py — 复盘触发器（W956 建 · W954 复盘报告 P-43-02 / WF-08-b）。 |
| `ledger_backfill.py` | ledger_backfill.py — 台账登记行的**独占回填**工具（W931 共享面串行化机制·层 2 判据 B） |
| `ledger_close_check.py` | ledger_close_check.py — 台账**收官回填**自检（W931 共享面串行化机制·层 2 判据 C） |
| `ledger_mutation_test.py` | _w933_mutation_test.py — W933 三个新判据的**可证伪性**验证（反向验证） |
| `preflight_check.py` | preflight_check.py — 批次开工前置核验器（S-33 落地 · W736 建 · 复盘第 38 篇 §3）。 |
| `release.py` | release.py — 版本发布一致性助手 |
| `release_prep.py` | release_prep.py — 批次发布预检器（S-31 落地 · W736 建 · 复盘第 38 篇 §3）。 |

## 统计与对账（3）

| 脚本 | 用途 |
|:---|:---|
| `fetch_gate_stats.py` | W535：GoatCounter 取数自动化 — 决策闸门（W465/W530）的 Step 2 输入。 |
| `judge_gate.py` | W465 决策闸门判定脚本（Phase 3 路线图 v7 · W530 落地）。 |
| `stats.py` | 聚合数字统计器 stats（W703 建·W704 实体化）——从磁盘实算生成 scripts/output/stats.json（tracke |

## 生成与索引（11）

| 脚本 | 用途 |
|:---|:---|
| `gen_archive_manifest.py` | gen_archive_manifest.py — 归档分卷清单生成与校验（W1335 建 · 归档分卷 C 先行 · B 终态） |
| `gen_compliance_migration.mjs` | gen_compliance_migration.mjs — 从 DDL 事实源生成 PG 合规列迁移（W1205 · D-3 合规批） |
| `gen_dataset_index.py` | 生成 dataset/README.md 数据索引（从磁盘实读，替代手工维护的 41 行表）。 |
| `gen_entry_map.py` | scripts/ 入口分类索引生成器（S-4 方案 B · W1373）。 |
| `gen_folder_docs.py` | gen_folder_docs.py — 为全仓目录补齐 INDEX.md / README.md（W779 批·用户令「检查所有文件夹，添加  |
| `gen_og_cover.py` | gen_og_cover.py — 生成社交分享封面 site/static/img/og-cover.png（W591 SEO 清零）。 |
| `gen_rss.py` | gen_rss.py — 生成 site/rss.xml（B-1·W644）。 |
| `gen_sitemap.py` | gen_sitemap.py — site/sitemap.xml 生成器（W591 SEO 清零）。 |
| `gen_tools_inventory.py` | gen_tools_inventory.py — scripts/ 顶层工具清单生成器（W985 建·P-44-05 同族：登记面跟手工较劲的最 |
| `gen_version_footer.py` | gen_version_footer.py — dukou 页脚批次链生成器（W1336 建·用户 2026-11-27「页脚改脚本生成」） |
| `generate_csp.py` | generate_csp.py — 全站 CSP（Content Security Policy）生成 / 注入 / 校验 |

## 运维与临时区（1）

| 脚本 | 用途 |
|:---|:---|
| `tmpe_tidy.py` | tmpe_tidy.py — tmpe 本地临时区策略化治理工具（W738 起·策略源=tmpe/policy.yml）。 |

## 工具（104）

| 脚本 | 用途 |
|:---|:---|
| `a11y_audit.py` | a11y_audit.py - 全站可访问性审查脚本 |
| `acceptance_snapshot.py` | acceptance_snapshot.py — W496 转正工具：验收数字当批现测速览。 |
| `agent_protocol.py` | agent_protocol.py — Lv.4-1 双 Agent 手动接力协议校验器（stdlib-only）。 |
| `agent_relay.py` | agent_relay.py — Lv.4-2 接力调度器（手动触发·只做三件事：选角色 / 传契约 / 记录状态）。 |
| `agent_start.py` | Agent 开局状态摘要 agent_start（W705 建·W707 加 --task）——把「读文档的负担」转移到系统。 |
| `agent_validate.py` | agent_validate.py — Validation Harness phase-2：双门禁适配器（W1396 建 / W1398 扩面 |
| `agg_entities.py` | agg_entities.py — B-5 聚合器先行（W651 启动·读 100 回 chapter-meta 出 entities 两类） |
| `audit_oneoff.py` | 一次性产物引用审计（清理前必跑）。回答「这 809 个 _* 文件能不能删」。 |
| `audit_repo.py` | 全仓深度审计可复用入口（W1149 沉淀）。 |
| `backfill_changelog.py` | CHANGELOG / file-index 递延段补写器（W842）。 |
| `baseline_snapshot.py` | baseline_snapshot.py — W464 Phase 3 观测基线快照生成器（入库脚本） |
| `batch_closeout.py` | batch_closeout.py —— 落段收官一键脚本（工具层·不碰门禁脚本）。 |
| `batch_screenshots.js` | Default top-level pages to screenshot beyond site/data/*.html. |
| `batch_spec.py` | batch_spec.py — 级联 spec 的唯一解析入口（W1009·两处重复实现合并） |
| `build_entry_map.py` | 入口 → 脚本映射生成器（X-1）。只读，输出 JSON。 |
| `build_reader.py` | build_reader.py — 站内阅读器渲染器（W593 单板块 → W660 多板块映射驱动） |
| `bump_footer_version.py` | 将站点 footer 版本印章从旧版本升到新版本（默认 v2.3.8 W357 -> v2.3.9 W358，可 --from/--to 指定） |
| `bump_version.py` | bump_version.py — 降级六文档同步（W393）的辅助同步工具 |
| `cascade_idempotence.py` | cascade_idempotence.py — 级联**插入型面**的幂等写入原语（W1122）。 |
| `cascade_lock.py` | cascade_lock.py — 级联运行锁（W991 建·W982 缓建①层的重启设计）。 |
| `chain_sync.py` | chain_sync.py — 收官链「链后产物」与「级联清单登记」的机械化补位（W1403）。 |
| `chart_label_clipping_probe.js` | S3 移动视口（375x812）——**不参与基线冻结**（基线态 = S1）：窄屏下图表多为横向滚动 |
| `chart_render_probe.py` | 逐段渲染探针：定位图表色改动下 DOM 塌缩的真实成因（W1084）。 |
| `ci_repair_apt_mirror.py` | ci_repair_apt_mirror.py — CI runner apt 源回退修复（W1211） |
| `ci_sim.py` | ci_sim.py — CI 侧预演工具（W894·用户批准根修的配套工具） |
| `color_delta_guard.py` | color_delta_guard.py — ΔL* 阈值机器判据（补偿失配可接受幅度·W1103） |
| `containment_block_scan.py` | containment_block_scan.py — 包含块退化族静态扫描（CSS 特性 × fixed/sticky 规则交叉面） |
| `data_validate.py` | data_validate.py — output/data/ JSON 结构完整性校验 |
| `debug_page.js` | Debug a web page using Playwright. Capture console messages and/or page  |
| `deploy_smoke.js` | 默认抽样面：覆盖「数据装载 / fetch 链路」六类代表页（与原件一致，均为现役页） |
| `diagnose_overflow.js` | 批量诊断 mobile (375x812) 视口下所有页面的横向溢出根因 |
| `dismiss_pillow_alerts.py` | 批量关闭 / 恢复 GitHub Dependabot 的 pillow 告警（W1202·GitHub「Security and qualit |
| `dismiss_scorecard_alerts.py` | 批量关闭 / 恢复 GitHub Code scanning 的 Scorecard 整体评级告警（W1205 子任务 A）。 |
| `doc_areas.py` | doc_areas.py — A1-A6 内容板块目录与计数口径的单一事实源（W728 重构提取）。 |
| `docs_index.py` | docs_index.py — 自动生成 docs/ 目录索引 |
| `drl_spotcheck.py` | drl_spotcheck.py — DRL 真循环 spot-check 工具 |
| `embed_json.py` | embed_json.py — 通用 JSON 嵌入工具 |
| `export_design_tokens.py` | export_design_tokens.py — 设计令牌机器可读导出（PD-5 · W652） |
| `external_rule_scope.py` | external_rule_scope.py — W1197：外部规则扫描面的共享识别。 |
| `extract_datasets.js` | extract_datasets.js — 从 site/data/*.html 提取 EMBEDDED_DATA 为 dataset/*.js |
| `extract_fingerprints.py` | 坑表 → 指纹库抽取器（X-2）。只读坑表，输出结构化 JSON，不修改任何源文件。 |
| `extract_strings.py` | Dump every chrome text node and every CJK-bearing script literal from a  |
| `fixed_ancestor_probe.py` | fixed_ancestor_probe.py — 运行时包含块退化探针（position:fixed 元素 offsetParent ∈ {n |
| `font_weight_probe.py` | 暗色字重探针（W1134）——证明「暗色模式字重降档」真实生效。 |
| `history_grep.py` | history_grep.py — 归档面检索（W1340 · P1-3「迁出后正本不可检索」根修）。 |
| `icon_probe.js` | — |
| `ime_scroll_probe.py` | IME 防误发 + 阈值滚动探针（W1134）——证明两项交互修复真实生效。 |
| `inject_chart_a11y.py` | inject_chart_a11y.py — 可视化页 a11y 模块加载器注入器（W701·BL-20·W773 加 --dir）。 |
| `inject_descriptions.py` | inject_descriptions.py — 全站 meta description 注入 + title 清理（W641）。 |
| `inject_rum.py` | W390 · P0 埋点注入脚本 |
| `inject_seo_head.py` | inject_seo_head.py — 全站 SEO head 注入器（W591 SEO 清零·幂等）。 |
| `inject_service_endpoint.py` | inject_service_endpoint.py — 静态产物服务地址注入（部署期）· W1205 契约 C-8 |
| `inject_visit_log.py` | W403 · 本地访问记录注入脚本（localStorage 自建基线） |
| `inline_css.py` | inline_css.py — 将数据页的外部 ../tokens.css + ../system.css <link> 标签 |
| `interaction_components.py` | interaction_components.py — 全站开合组件清单（W1147 待办①·交互后态门禁覆盖的数据面）。 |
| `interaction_state_probe.py` | interaction_state_probe.py — 交互后态探针（W1147 待办①·12 类开合组件清单驱动）。 |
| `j1_name_audit.py` | j1_name_audit.py — J1 命名冲突审计（W851·设计迁移阶段 1 验收件） |
| `mobile_viewport_probe.py` | mobile_viewport_probe.py — 移动视口渲染探针（W1165 · V4 375px 回归）。 |
| `mutation_lab.py` | 判据变异测试台（X-3）。默认只统计覆盖率，不动任何文件。 |
| `new_page.py` | new_page.py — 可视化页面脚手架 |
| `obs_sample.py` | obs_sample.py — OBS-10/11/14 逐批采样件（W850 建·Q2 裁决的取数入口）。 |
| `optimize-html-size.py` | W230 E3 · HTML 文件体积优化脚本 |
| `package_analysis_sync.py` | package_analysis_sync.py — B-7：把 scripts/ A-H 类目分析脚本同步进 pip 包 analyses/ |
| `patch_ratio.py` | patch_ratio.py — 补丁比影子度量（W1053 M-01·W1046 方案 M-01·不挂槽不拦提交）。 |
| `perf_monitor.py` | W267 E6 性能监控深化·Core Web Vitals 持续监控 + RUM + 警报 + 趋势 + 预算 |
| `perf_optimize.py` | perf_optimize.py - 全站性能优化脚本 |
| `plan_template_review.py` | plan_template_review.py — 计划方案对《任务计划、执行与经验沉淀系统提示词》模板的符合性复核探针 |
| `plates_verify.py` | plates_verify.py — 内页专题题图成套的机器判据（尺寸 / 顶部留白 / 墨量 / 朱砂 / 实心块 / 边框 / 纸色） |
| `pre-commit-validate.py` | pre-commit-validate.py — E3 收尾文档同步铁律·自动化校验门禁 |
| `pre_push_gate.py` | pre_push_gate.py —— 推送前一命令真全量（W1215）。 |
| `pre_release_screenshot.py` | pre_release_screenshot.py — 迭代发布前增强版截图审查集成脚本 |
| `rebuild_section.py` | rebuild_section.py — 幂等段重建独立入口（W1120·工具层·不接收官链主链）。 |
| `relink_public_css.py` | — |
| `render_check.js` | W701：file:// 下 @font-face 以 origin 'null' 加载站内字体触发 CORS 策略提示， |
| `render_classify_probe.js` | 滚动穿透（触发 IntersectionObserver 懒渲染 · 防「图在视口外未渲染」被误判为无图） |
| `reserve_w.py` | reserve_w.py — 批次号预约（防并行会话撞号·W1041 立） |
| `review_sweep.py` | review_sweep.py — 全变动复审扫荡器（S-25·W699）。 |
| `risk_precheck.py` | risk_precheck.py — 提交前风险预判（C-1·只读·不阻断）。 |
| `run_all.py` | run_all.py — 批量运行 A-AH 34 类分析脚本 |
| `safe_commit.py` | safe_commit.py — 并行会话 ref-lock 竞争安全提交（W698·P2-2） |
| `scan_targets.py` | W941 · UI 图标位 emoji 基准扫描器（机检判据·独立于替换逻辑） |
| `sec002_negative_probe.py` | SEC-002 精确化判据的负样本自证（W1062 立·W1063 收紧修订）。 |
| `security_scan.py` | W268 E8 安全深化·本地安全扫描工具 |
| `selfheal_loop.py` | selfheal_loop.py — Lv.5-2 受控扩面最小包（相对链接窄场景 + 最小权限 + manifest 审批 + 回滚 + 指标 |
| `slice_screenshots.py` | Slice full-page screenshots into fixed-height chunks for pixel-level rev |
| `source_collate.py` | source_collate.py — 原文考据三方对拍器（S-23·W699）。 |
| `spot_check_nlp.py` | spot-check character_nlp.py 输出数据。 |
| `stat_event_probe.py` | stat_event_probe.py — 统计事件运行面取证探针（W1168·第 67 槽的动态证据链） |
| `subject_band.py` | subject_band.py — 主体检测与派生裁切（不写盘·纯函数·W988 建·W1004 由归档桶转正） |
| `svg_text_contrast_probe.js` | W1286：**惰性加载 playwright**——自测（--self-test）是纯数据判定·不启浏览器； |
| `sync_data_json.py` | W678 WP-6.1：dataset 生成器输出 → site/data/json 部署副本 单向同步（清单制）。 |
| `sync_search_corpus.py` | sync_search_corpus.py — 站内搜索语料生成器（W1316 建·W1317 压缩存储·W1512 载荷拆离）。 |
| `tracked_files.py` | tracked_files.py — 目标提交树文件集合（W894 批·门禁实算口径的单一事实源） |
| `version_surface.py` | version_surface.py — 版本面（跨文件字面量）幂等推进器（W1114）。 |
| `visual_regression_probe.py` | visual_regression_probe.py — J2 视觉回归探针（W851 建·设计迁移阶段 1 验收件） |
| `w1167_analytics_inject.py` | w1167_analytics_inject.py — 第⑤步 双轨统计注入器（A 方案：GA4 海外面 + GoatCounter 大陆面） |
| `w1167_badge_inject.py` | W1167② 三态数据徽标分发生成器（正本=本文件；文案与 spark-output 链路 STATUS_* 对齐）。 |
| `w1167_nav_inject.py` | W1167① 主导航单组件分发生成器（正本=本文件内 CANONICAL，改导航只改这里）。 |
| `w1327_related_links.py` | W1327/W1328 页脚同类关联链接生成器（正本=本文件内规则，改推荐口径只改这里）。 |
| `w1330_recent_inject.py` | W1330 最近浏览埋点注入器（正本=本文件；目标页固定 site/data/**）。 |
| `w1331_chart_portrait_fix.py` | _w1331_chart_portrait_fix.py — W1331 竖版图表根修注入（一次性·可重复运行）。 |
| `w1331_chart_portrait_probe.py` | _w1331_chart_portrait_probe.py — W1331 竖版图表专项·渲染探针（一次性）。 |
| `w1333_a1_crossref.py` | w1333_a1_crossref.py — A1 逐回解读交叉引用补全（W1333·内容质量深化）。 |
| `worktree_rehearse.py` | worktree_rehearse.py — worktree 预演法工具化（W701·S-26·用户圈选开工）。 |

## 一次性（下划线前缀）（7）

| 脚本 | 用途 |
|:---|:---|
| `__init__.py` | 《详解西游记》分析脚本包（W424 S1 打包：regular package）。 |
| `_audit_render_states.js` | W1066：OUT 改为可由 --out 覆盖（分片时各写自己的产物文件·CI 再合并） |
| `_check_json_copies.py` | _check_json_copies.py — 兼容入口（W563/A-3 旧名）→ 委托给 scripts/check_json_copies |
| `_check_pipeline_consistency.py` | 创意三明治管线一致性轻量校验（P3-7，W508 沉淀）。 |
| `_cite_probe.py` | 引文候选提取探针（E-A 沉淀，W507 永久化）。 |
| `_gen_search_index.py` | W594：标题关键词数组（中文 jieba 切词、英文按词干拆分），供前端 +4 加权，≤12 个。 |
| `_render_scope.js` | scripts/_render_scope.js — W1192：渲染审计「采集面」口径单一来源 |
