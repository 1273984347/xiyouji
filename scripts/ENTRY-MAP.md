# scripts/ 入口分类索引（自动生成）

> 本文件由 `scripts/gen_entry_map.py` 生成，**勿手改**——改脚本后重跑生成器。
> 重新生成：`py -3 scripts/gen_entry_map.py`　｜　校验是否过期：`py -3 scripts/gen_entry_map.py --check`
>
> 数据源：`verify_delivery.py` 的 `Gate(script=…)` 注册 · `.github/workflows/*.yml` · `.githooks/*` · `Makefile` 目标 · `scripts/` 内其他脚本正文中的文件名引用 · `tests/` 单测引用 · `docs/` 与根级治理文档中的 `scripts/<name>`（排除 `archive/`、`CHANGELOG.md`、`scripts/output/`）。
>
> 归类规则：每个脚本只进一类，优先级 **门禁 > CI > 钩子 > Makefile > 脚本互调 > 单测覆盖 > 文档指令 > 无入口**；所以「CI 独立」= 有 CI 调用但没挂门禁，「钩子」= 钩子调用但没挂门禁。统计面：`scripts/*.py` 与 `*.js` 共 **272** 个。

## 摘要

| 类别 | 脚本数 | 含义 |
|---|---:|---|
| 挂门禁 | 80 | 由 verify_delivery.py 注册，跑交付门禁即执行；**改它必须先跑 `--scope docs`** |
| CI 独立 | 27 | 由 .github/workflows 调用、未挂门禁，push 时在 CI 执行 |
| 钩子 | 2 | 由 git 钩子调用、且未挂门禁 |
| Makefile 目标 | 11 | 无门禁/CI/钩子入口，由 Makefile 目标触发（人工 `make <目标>`） |
| 脚本互调 | 70 | 无门禁/CI/钩子/Makefile 入口，由 scripts/ 下其他脚本调起（子检查、辅助工具） |
| 单测覆盖 | 51 | 无门禁/CI/钩子/脚本调用，但 tests/ 有单测引用（第 42 槽测试面）；跑 pytest 时执行 |
| 文档指令 | 5 | 只在文档里出现，靠文档中的命令人工触发 |
| 无入口 | 26 | 五类入口都没命中：多为一次性/取证脚本，也可能是漏登记的入口——**不要直接删，先确认** |

### 口径与局限（读表前必看）

- **统计面**：仅 `scripts/*.py` 与 `scripts/*.js`。子目录 `scripts/guardrails/`、`scripts/output/` 不在内。
- **未纳入的入口**：`.pre-commit-config.yaml`（其引用项均已在门禁/钩子中）、`package.json`（本仓无）、`site/` 下的 js。
- **「脚本互调」「单测覆盖」的判据**：同一行内同时出现文件名与执行语义（`scripts/` 路径 / `import` / `subprocess` / `Popen` / `runpy` / `exec(`）；只有注释提及的记入 JSON 的 `weak_refs`，不进正表。
- **本表不判断「是否仍在用」**：`无入口` 只是「七个入口面都没有痕迹」，不等于可删——先 `git log -1 -- <路径>` 看最近改动与提交消息。
- **入口来源只列本类**：一个脚本可能同时被 CI 与文档调用，按优先级只显示命中的最高类别；完整多入口数据见 `scripts/output/entry-map.json` 的 `ci`/`hook`/`make`/`tests`/`docs` 字段。

## 挂门禁（80）

| 脚本 | 入口来源 |
|---|---|
| `scripts/check_agents_layers.py` | verify_delivery.py |
| `scripts/check_archive_health.py` | verify_delivery.py |
| `scripts/check_chapter_stats_sync.py` | verify_delivery.py |
| `scripts/check_character_appearance_sync.py` | verify_delivery.py |
| `scripts/check_chart_colorblind.py` | verify_delivery.py |
| `scripts/check_chart_content_completeness.py` | verify_delivery.py |
| `scripts/check_chart_data.py` | verify_delivery.py |
| `scripts/check_chart_degrade.py` | verify_delivery.py |
| `scripts/check_chart_design_parity.py` | verify_delivery.py |
| `scripts/check_chart_label_clipping.py` | verify_delivery.py |
| `scripts/check_chart_values.js` | verify_delivery.py |
| `scripts/check_citability.py` | verify_delivery.py |
| `scripts/check_citations.py` | verify_delivery.py |
| `scripts/check_claude_md.py` | verify_delivery.py |
| `scripts/check_commit_scope.py` | verify_delivery.py |
| `scripts/check_content_consistency.py` | verify_delivery.py |
| `scripts/check_content_publish.py` | verify_delivery.py |
| `scripts/check_contract.py` | verify_delivery.py |
| `scripts/check_corruption.py` | verify_delivery.py |
| `scripts/check_csp_drift.py` | verify_delivery.py |
| `scripts/check_css_decl_separators.py` | verify_delivery.py |
| `scripts/check_css_orphan_selectors.py` | verify_delivery.py |
| `scripts/check_css_var_refs.py` | verify_delivery.py |
| `scripts/check_css_var_selfref.py` | verify_delivery.py |
| `scripts/check_dashboard_kpi.py` | verify_delivery.py |
| `scripts/check_data_badge_coverage.py` | verify_delivery.py |
| `scripts/check_data_drift.js` | verify_delivery.py |
| `scripts/check_dataset_manifest.py` | verify_delivery.py |
| `scripts/check_dataset_provenance.py` | verify_delivery.py |
| `scripts/check_design_asset_manifest.py` | verify_delivery.py |
| `scripts/check_design_doc_drift.py` | verify_delivery.py |
| `scripts/check_design_identity.py` | verify_delivery.py |
| `scripts/check_doc_size_budget.py` | verify_delivery.py |
| `scripts/check_doc_sync.py` | verify_delivery.py |
| `scripts/check_dynamic_links.py` | verify_delivery.py |
| `scripts/check_embedded_stale_markers.py` | verify_delivery.py |
| `scripts/check_emoji_icons.py` | verify_delivery.py |
| `scripts/check_en_data_source.py` | verify_delivery.py |
| `scripts/check_fallback_fidelity.py` | verify_delivery.py |
| `scripts/check_frontmatter.py` | verify_delivery.py |
| `scripts/check_glossary.py` | verify_delivery.py |
| `scripts/check_governance_docs.py` | verify_delivery.py |
| `scripts/check_gsap_motion.py` | verify_delivery.py |
| `scripts/check_html_head_content.py` | verify_delivery.py |
| `scripts/check_index_health.py` | verify_delivery.py |
| `scripts/check_inlined_css.py` | verify_delivery.py |
| `scripts/check_js_syntax.js` | verify_delivery.py |
| `scripts/check_json_copies.py` | verify_delivery.py |
| `scripts/check_kpi_card_base.py` | verify_delivery.py |
| `scripts/check_md_path_literals.py` | verify_delivery.py |
| `scripts/check_mobile_viewport.py` | verify_delivery.py |
| `scripts/check_motion_ban.py` | verify_delivery.py |
| `scripts/check_motion_guard.py` | verify_delivery.py |
| `scripts/check_nav_parity.py` | verify_delivery.py |
| `scripts/check_no_hardcoded_endpoint.py` | verify_delivery.py |
| `scripts/check_perf_shadow.py` | verify_delivery.py |
| `scripts/check_pitfall_id_unique.py` | verify_delivery.py |
| `scripts/check_placeholder_hash_carrier.py` | verify_delivery.py |
| `scripts/check_plan_template.py` | verify_delivery.py |
| `scripts/check_powershell_parse.py` | verify_delivery.py |
| `scripts/check_public_layer_coverage.py` | verify_delivery.py |
| `scripts/check_reader_integrity.py` | verify_delivery.py |
| `scripts/check_reader_rss_fresh.py` | verify_delivery.py |
| `scripts/check_repo_layout.py` | verify_delivery.py |
| `scripts/check_screenshot_theme_delta.py` | verify_delivery.py |
| `scripts/check_script_coverage.py` | verify_delivery.py |
| `scripts/check_search_index_fresh.py` | verify_delivery.py |
| `scripts/check_seo_head.py` | verify_delivery.py |
| `scripts/check_snapshot_parity.py` | verify_delivery.py |
| `scripts/check_stat_events.py` | verify_delivery.py |
| `scripts/check_story_timeline_sync.py` | verify_delivery.py |
| `scripts/check_structure.py` | verify_delivery.py |
| `scripts/check_svg_text_contrast.py` | verify_delivery.py |
| `scripts/check_template_contract.py` | verify_delivery.py |
| `scripts/check_token_coverage.py` | verify_delivery.py |
| `scripts/check_tooltip_spacing.py` | verify_delivery.py |
| `scripts/check_vermilion_solid.js` | verify_delivery.py |
| `scripts/gen_entry_map.py` | verify_delivery.py |
| `scripts/generate_csp.py` | verify_delivery.py |
| `scripts/validate_en.py` | verify_delivery.py |

## CI 独立（27）

| 脚本 | 入口来源 |
|---|---|
| `scripts/_audit_render_states.js` | `screenshot-review.yml` |
| `scripts/a11y_audit.py` | `ci.yml` |
| `scripts/batch_screenshots.js` | `screenshot-review.yml` |
| `scripts/chart_render_probe.py` | `ci.yml` |
| `scripts/check_action_refs.py` | `security.yml`、`workflow-lint.yml` |
| `scripts/check_contract_smoke.js` | `screenshot-review.yml` |
| `scripts/check_dark_state_gate.js` | `screenshot-review.yml` |
| `scripts/check_dep_vulns.py` | `dependency-audit.yml` |
| `scripts/check_docker_pin.py` | `security.yml` |
| `scripts/check_external_rule_coverage.py` | `security.yml` |
| `scripts/check_install_pins.py` | `security.yml` |
| `scripts/check_no_brand_refs.py` | `security.yml` |
| `scripts/check_no_goatcounter.py` | `ci.yml` |
| `scripts/check_orchestration_refs.py` | `ci.yml` |
| `scripts/check_screenshot_gates.js` | `screenshot-review.yml` |
| `scripts/check_screenshot_scope.py` | `screenshot-review.yml` |
| `scripts/ci_repair_apt_mirror.py` | `ci.yml`、`screenshot-review.yml` |
| `scripts/ci_sim.py` | `ci-sim.yml` |
| `scripts/detect_unwrapped_tables.py` | `screenshot-review.yml` |
| `scripts/external_rule_scope.py` | `workflow-lint.yml` |
| `scripts/run_all.py` | `ci.yml` |
| `scripts/sec002_negative_probe.py` | `security.yml` |
| `scripts/security_scan.py` | `security.yml` |
| `scripts/slice_screenshots.py` | `screenshot-review.yml` |
| `scripts/svg_text_contrast_probe.js` | `ci.yml` |
| `scripts/verify_delivery.py` | `ci.yml` |
| `scripts/visual_regression_probe.py` | `ci.yml` |

## 钩子（2）

| 脚本 | 入口来源 |
|---|---|
| `scripts/check_gate_fingerprint.py` | `hook:pre-push` |
| `scripts/pre_push_gate.py` | `hook:pre-push` |

## Makefile 目标（11）

| 脚本 | 入口来源 |
|---|---|
| `scripts/check_cross_line_rewrite.py` | make `cross-line` |
| `scripts/check_lfs_text_purity.py` | make `lfs-text-purity` |
| `scripts/data_validate.py` | make `data-validate` |
| `scripts/docs_index.py` | make `docs-index` |
| `scripts/gen_archive_manifest.py` | make `archive-manifest` |
| `scripts/gen_version_footer.py` | make `dukou-footer` |
| `scripts/ledger_backfill.py` | make `ledger` |
| `scripts/ledger_close_check.py` | make `ledger` |
| `scripts/ledger_mutation_test.py` | make `ledger` |
| `scripts/lint_links.py` | make `links` |
| `scripts/release.py` | make `release` |

## 脚本互调（70）

| 脚本 | 入口来源 |
|---|---|
| `scripts/_check_json_copies.py` | `check_json_copies.py` |
| `scripts/_cite_probe.py` | `agent_start.py`、`check_claude_md.py` |
| `scripts/_gen_search_index.py` | `agent_start.py`、`build_pages.py`（另 3 处） |
| `scripts/_render_scope.js` | `check_dark_state_gate.js` |
| `scripts/agent_protocol.py` | `agent_relay.py` |
| `scripts/agent_validate.py` | `agent_protocol.py`、`agent_relay.py` |
| `scripts/archive_ledger_rows.py` | `batch_closeout.py`、`check_doc_size_budget.py`（另 2 处） |
| `scripts/archive_segments.py` | `check_doc_size_budget.py`、`preflight_check.py` |
| `scripts/archive_tier2.py` | `check_archive_health.py` |
| `scripts/backfill_changelog.py` | `batch_closeout.py`、`check_segment_gaps.py`（另 1 处） |
| `scripts/batch_cascade.py` | `archive_segments.py`、`backfill_changelog.py`（另 3 处） |
| `scripts/batch_closeout.py` | `build_entry_map.py`、`closeout_dag.py`（另 1 处） |
| `scripts/batch_events.py` | `closeout_dag.py`、`derive_views.py`（另 1 处） |
| `scripts/batch_result.py` | `adapter_closeout_result.py`、`batch_shadow.py`（另 1 处） |
| `scripts/batch_spec.py` | `backfill_changelog.py`、`batch_closeout.py`（另 2 处） |
| `scripts/build_entry_map.py` | `gen_entry_map.py` |
| `scripts/build_pages.py` | `check_content_publish.py`、`check_page_spec.py` |
| `scripts/build_reader.py` | `check_reader_rss_fresh.py` |
| `scripts/cascade_idempotence.py` | `batch_cascade.py` |
| `scripts/cascade_lock.py` | `batch_cascade.py`、`preflight_check.py` |
| `scripts/chain_sync.py` | `batch_closeout.py`、`closeout_dag.py` |
| `scripts/chart_label_clipping_probe.js` | `check_chart_label_clipping.py` |
| `scripts/check_audit_trigger.py` | `preflight_check.py` |
| `scripts/check_backlog_review.py` | `preflight_check.py` |
| `scripts/check_data_copy_chain.py` | `ci_sim.py` |
| `scripts/check_db_schema.py` | `ci_sim.py` |
| `scripts/check_doc_numbers.py` | `batch_closeout.py` |
| `scripts/check_gov_doc_claims.py` | `preflight_check.py` |
| `scripts/check_interaction_binding.py` | `ci_sim.py` |
| `scripts/check_page_admission.py` | `ci_sim.py` |
| `scripts/check_page_spec.py` | `build_pages.py` |
| `scripts/check_periodic_ops.py` | `preflight_check.py` |
| `scripts/check_registration_surface.py` | `batch_closeout.py` |
| `scripts/check_review_trigger.py` | `preflight_check.py` |
| `scripts/closeout_dag.py` | `batch_closeout.py`、`gate_registry.py` |
| `scripts/derive_views.py` | `batch_closeout.py`、`preflight_check.py` |
| `scripts/doc_areas.py` | `agent_start.py`、`check_doc_sync.py`（另 1 处） |
| `scripts/export_design_tokens.py` | `check_chart_colorblind.py`、`check_design_doc_drift.py`（另 1 处） |
| `scripts/fetch_gate_stats.py` | `stat_event_probe.py` |
| `scripts/gate_registry.py` | `closeout_dag.py` |
| `scripts/gen_dataset_index.py` | `check_dataset_manifest.py` |
| `scripts/gen_rss.py` | `check_reader_rss_fresh.py` |
| `scripts/gen_sitemap.py` | `agent_start.py`、`build_pages.py`（另 1 处） |
| `scripts/inject_seo_head.py` | `agent_start.py`、`build_pages.py`（另 1 处） |
| `scripts/inject_service_endpoint.py` | `check_no_hardcoded_endpoint.py`、`generate_csp.py` |
| `scripts/inline_css.py` | `agent_start.py`、`build_reader.py`（另 3 处） |
| `scripts/interaction_components.py` | `interaction_state_probe.py` |
| `scripts/interaction_state_probe.py` | `interaction_components.py` |
| `scripts/judge_gate.py` | `fetch_gate_stats.py` |
| `scripts/mobile_viewport_probe.py` | `agent_start.py`、`check_mobile_viewport.py` |
| `scripts/mutation_lab.py` | `batch_closeout.py` |
| `scripts/package_analysis_sync.py` | `ci_sim.py` |
| `scripts/plan_template_review.py` | `check_plan_template.py` |
| `scripts/preflight_check.py` | `archive_ledger_rows.py`、`batch_shadow.py`（另 3 处） |
| `scripts/rebuild_section.py` | `batch_cascade.py`、`batch_closeout.py` |
| `scripts/release_prep.py` | `batch_shadow.py`、`tx_reserve.py` |
| `scripts/relink_public_css.py` | `check_token_coverage.py` |
| `scripts/reserve_w.py` | `preflight_check.py` |
| `scripts/scan_targets.py` | `check_emoji_icons.py` |
| `scripts/stats.py` | `agent_start.py`、`agent_validate.py`（另 7 处） |
| `scripts/subject_band.py` | `check_crop.py` |
| `scripts/sync_search_corpus.py` | `ci_sim.py` |
| `scripts/tmpe_tidy.py` | `batch_cascade.py` |
| `scripts/tracked_files.py` | `check_archive_health.py`、`check_corruption.py`（另 2 处） |
| `scripts/tx_reserve.py` | `check_registration_surface.py`、`ledger_backfill.py`（另 3 处） |
| `scripts/version_surface.py` | `batch_cascade.py`、`batch_closeout.py` |
| `scripts/w1167_analytics_inject.py` | `build_pages.py`、`check_no_goatcounter.py` |
| `scripts/w1167_badge_inject.py` | `agent_start.py`、`build_pages.py`（另 2 处） |
| `scripts/w1167_nav_inject.py` | `agent_start.py`、`build_pages.py`（另 3 处） |
| `scripts/w1327_related_links.py` | `check_batch_naming.py` |

## 单测覆盖（51）

| 脚本 | 入口来源 |
|---|---|
| `scripts/acceptance_snapshot.py` | `tests/unit/test_w1230_execution_faces.py` |
| `scripts/adapter_closeout_result.py` | `tests/unit/test_w1585_batch_state_machine.py` |
| `scripts/agent_relay.py` | `tests/unit/test_agent_relay.py` |
| `scripts/agent_start.py` | `tests/unit/test_w1104_agent_start_freshness.py` |
| `scripts/audit_oneoff.py` | `tests/unit/test_audit_oneoff.py` |
| `scripts/audit_repo.py` | `tests/unit/test_w1149_reader_dataset.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/batch_shadow.py` | `tests/unit/test_w1585_batch_state_machine.py` |
| `scripts/bump_version.py` | `tests/unit/test_w1453_cascade_guards.py` |
| `scripts/check_batch_naming.py` | `tests/unit/test_w1428_batch_naming.py` |
| `scripts/check_capacity_budget.py` | `tests/unit/test_w1205_batch_scripts.py`、`tests/unit/test_w1453_cascade_guards.py`（另 1 处） |
| `scripts/check_crop.py` | `tests/unit/test_w1230_wire_archive.py` |
| `scripts/check_css_inline_residue.py` | `tests/unit/test_css_inline_residue.py` |
| `scripts/check_dark_heatmap_ramps.py` | `tests/unit/test_dark_heatmap_ramps.py` |
| `scripts/check_dual_brand_tokens.py` | `tests/unit/test_dual_brand_tokens.py` |
| `scripts/check_page_css_deps.py` | `tests/unit/test_page_css_deps.py` |
| `scripts/check_path_form.py` | `tests/unit/test_check_path_form.py` |
| `scripts/check_pitfalls_split.py` | `tests/unit/test_pitfalls_split.py` |
| `scripts/check_public_repo_secrets.py` | `tests/unit/test_check_public_repo_secrets.py`、`tests/unit/test_w1468_scan_coverage.py` |
| `scripts/check_reference_gaps.py` | `tests/unit/test_check_reference_gaps.py` |
| `scripts/check_refresh_order.py` | `tests/unit/test_check_refresh_order.py` |
| `scripts/check_segment_gaps.py` | `tests/unit/test_w1127_closeout_tools.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/color_delta_guard.py` | `tests/unit/test_w1103_color_delta_guard.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/containment_block_scan.py` | `tests/unit/test_w1147_probes.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/deploy_smoke.js` | `tests/unit/test_w1472_deploy_smoke.py` |
| `scripts/dismiss_pillow_alerts.py` | `tests/unit/test_dismiss_pillow_alerts.py` |
| `scripts/dismiss_scorecard_alerts.py` | `tests/unit/test_dismiss_scorecard_alerts.py` |
| `scripts/drl_spotcheck.py` | `tests/test_drl_spotcheck.py` |
| `scripts/embed_json.py` | `tests/unit/test_embed_json.py` |
| `scripts/extract_fingerprints.py` | `tests/unit/test_extract_fingerprints.py` |
| `scripts/fixed_ancestor_probe.py` | `tests/unit/test_w1147_probes.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/font_weight_probe.py` | `tests/unit/test_w1134_interaction_probes.py` |
| `scripts/history_grep.py` | `tests/unit/test_history_grep.py` |
| `scripts/ime_scroll_probe.py` | `tests/unit/test_w1134_interaction_probes.py` |
| `scripts/j1_name_audit.py` | `tests/unit/test_w0851_j1_name_audit.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/new_page.py` | `tests/unit/test_new_page.py` |
| `scripts/obs_sample.py` | `tests/unit/test_obs_sample.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/perf_optimize.py` | `tests/unit/test_perf_optimize.py`、`tests/unit/test_w1230_execution_faces.py` |
| `scripts/plates_verify.py` | `tests/unit/test_w1230_wire_archive.py` |
| `scripts/pre-commit-validate.py` | `tests/unit/test_tool_scripts_cli.py` |
| `scripts/pre_release_screenshot.py` | `tests/unit/test_tool_scripts_cli.py` |
| `scripts/push_mirror_backup.py` | `tests/unit/test_w1569_push_mirror_backup.py` |
| `scripts/risk_precheck.py` | `tests/unit/test_risk_precheck.py` |
| `scripts/safe_commit.py` | `tests/unit/test_batch_spec.py`、`tests/unit/test_safe_commit_expect_spec.py`（另 1 处） |
| `scripts/selfheal_loop.py` | `tests/unit/test_selfheal_loop.py` |
| `scripts/stat_event_probe.py` | `tests/unit/test_w1168_stat_events.py` |
| `scripts/w1330_recent_inject.py` | `tests/unit/test_w1330_dashboard_interactions.py` |
| `scripts/w1331_chart_portrait_fix.py` | `tests/unit/test_w1331_chart_portrait.py` |
| `scripts/w1331_chart_portrait_probe.py` | `tests/unit/test_w1331_chart_portrait.py` |
| `scripts/w1333_a1_crossref.py` | `tests/unit/test_w1333_a1_crossref.py` |
| `scripts/w286_merge_yuanwen_shendu.py` | `tests/unit/test_w286_tombstone.py` |
| `scripts/write_todos_chain.py` | `tests/unit/test_w1591_update_chain_writer.py` |

## 文档指令（5）

| 脚本 | 入口来源 |
|---|---|
| `scripts/extract_datasets.js` | `docs/superpowers/plans/2026-09-30-maintenance-backlog-registry.md` |
| `scripts/gen_og_cover.py` | `docs/superpowers/plans/2026-09-21-demand-side-optimization-master-plan.md` |
| `scripts/inject_rum.py` | `docs/00-导读/W批次编号对账表.md` |
| `scripts/inject_visit_log.py` | `docs/00-导读/W批次编号对账表.md` |
| `scripts/spot_check_nlp.py` | `docs/agent-guardrails/merge-patch.md`、`docs/superpowers/plans/2026-09-30-maintenance-backlog-registry.md` |

## 无入口（26）

> 五类入口均未命中。多数是一次性/取证脚本，也可能是漏登记的入口——**不要按本表直接删**，先用 `git log -1 -- <路径>` 看它最近被谁改。

**完全无引用（3）**——各入口面与 `scripts/`、`tests/` 内均无痕迹：

`scripts/_check_pipeline_consistency.py`、`scripts/patch_ratio.py`、`scripts/render_classify_probe.js`

**仅被提及、无调用语义（23）**——只在其他脚本的注释/说明里出现，按 STRONG_CTX 判据不算调用：

`scripts/__init__.py`、`scripts/agg_entities.py`、`scripts/archive_file.py`、`scripts/baseline_snapshot.py`、`scripts/bump_footer_version.py`、`scripts/check_content_hygiene.py`、`scripts/check_dual_source_scan.py`、`scripts/check_icon_fields.py`、`scripts/check_parser_anchor_coverage.py`、`scripts/debug_page.js`、`scripts/diagnose_overflow.js`、`scripts/extract_strings.py`、`scripts/icon_probe.js`、`scripts/inject_chart_a11y.py`、`scripts/inject_descriptions.py`、`scripts/optimize-html-size.py`、`scripts/perf_monitor.py`、`scripts/render_check.js`、`scripts/review_sweep.py`、`scripts/source_collate.py`、`scripts/sync_data_json.py`、`scripts/verify_v2_pages.js`、`scripts/worktree_rehearse.py`
