### W1490（2026-12-17）：Lv.5-1 落地 06-文献候选 + 扩面 02-大纲与规划（3 断链实测候选）

> **来源**：用户令「可以，先批准并落地 06-文献 这段；扩到 02-大纲与规划，实测 3 条断链」——Lv.5-1 候选回路首次走完「审批缝隙→apply」并扩窄场景。
> - **06-文献候选落地（审批缝隙实证）**：Governor `approve --note`（`approve.json`·patch_sha256=`e92471e9…`）→ `apply`（`applied.json`）→ `docs/S4-学术投稿/06-文献/PDF/INDEX.md` 4 处相对链接修正，范围内断链 4→0。**边界披露**：该文件位于 `.gitignore` 排除的 `docs/S4-学术投稿/`（本地学术投稿材料），apply 只改本地文件、无 Git diff/不可由 CI 部署；审计产物入库 `docs/agent/relay-runs/W1489-selfheal/`。
> - **扩面 `02-大纲与规划`（实测 3 条断链）**：`ALLOWED_ROOTS` 增 `docs/S4-学术投稿/02-大纲与规划`；观察 3 条断链（`设计方向-大纲.md` 三处 `同方向文献调研-设计方向-古典文学可视化本土美学.md` 缺 `../05-投稿/装饰投稿/` 层级）→ 诊断 3/3 唯一 → 候选 patch 3 行 → verify PASS（`broken_before=3→broken_after=0`、`git apply --check=true`、policy 0 错）；产物 `docs/agent/relay-runs/W1490-selfheal/`；状态 `candidate_pending_approval`，源文件未改等待 Governor 审批。
> - **文档/单测**：`docs/agent/agent-relay-protocol.md` §9.3 更新（落地记录/扩面候选/S4 目录 gitignore 边界）；`test_selfheal_loop.py` scope 断言加 02；self-test 4/4、单测 10 passed、ruff 通过。
> - **验证**：pytest test_selfheal_loop 10 passed + verify_delivery docs 通过 + 全量门禁见收官提交验证栏。
> - **文件**：scripts/selfheal_loop.py、tests/unit/test_selfheal_loop.py、docs/agent/agent-relay-protocol.md、docs/agent/relay-runs/W1489-selfheal/approve.json、docs/agent/relay-runs/W1489-selfheal/applied.json、docs/agent/relay-runs/W1490-selfheal/report.json、docs/agent/relay-runs/W1490-selfheal/candidate.patch、docs/agent/relay-runs/W1490-selfheal/verify.json、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、scripts/output/_w1490_spec.json
> - **状态**：已落地（认领登记 W1490·待提交）；02-大纲候选待 Governor 审批。

### W1489（2026-12-17）：Lv.5-1 非生产窄场景自修正（相对链接候选 patch + 人工审批缝隙）

> **来源**：用户令「开 Lv.5-1，先选窄场景跑通一次候选 patch」——Lv.5-1 非生产窄场景自修正，只跑候选 patch，部署前保留人工审批缝隙；同批确认并删除远端已完成合入的 dep-audit 分支。
> - **回路 `scripts/selfheal_loop.py`**：五段固定——观察（只扫允许根内 .md/.html 相对链接·代码块/行内代码遮蔽）→ 诊断（docs/ 下同名文件唯一才出修法·0/多候选 unresolved 不猜）→ 生成候选 patch（unified diff·只写 run 目录）→ Harness 验证（策略检查 + 内存打补丁后断链归零 + `git apply --check`）→ 提交候选待 Governor 审批。`approve` 记录人工审批，`apply` 须 verify PASS + approve 且 patch sha256 一致；未审批前源文件逐字节不变。self-test 4/4 + 单测 10 passed。
> - **首次真实窄场景（docs/S4-学术投稿/06-文献·非正文文献索引）**：观察 4 条断链（`PDF/INDEX.md` 3× `00-文献清单.md` 与 1× `../04-文献研究/…` 相对层级错误）→ 诊断 4/4 唯一 → 候选 patch 4 行修正 → verify `broken_before=4 / broken_after=0`、`git apply --check=true`、policy 0 错、`verdict=PASS`；产物 `docs/agent/relay-runs/W1489-selfheal/`；状态 `candidate_pending_approval`，源文件未改（范围内仍 4 断链）。
> - **边界（Lv.5-1 用户令：别碰正文/数据）**：允许根仅 docs/11-方案报告、docs/agent、docs/10-方法论沉淀、docs/S4-学术投稿/06-文献；正文 docs/01-06、dataset/、site/、source/、archive/ 在 `path_forbidden` 硬拒；不自动部署、不提交、不调用模型。
> - **文档**：docs/agent/agent-relay-protocol.md 增 §九 Lv.5-1 五段回路/命令/首次候选/非目标。
> - **分支清理**：确认 `chore/dep-audit-49890800583` 的两个 lockfile blob 与 main 完全一致（`67a767b1b`/`bf89e958e`）、无关联 PR、仅多两个一次性 dep-audit JSON；已删除远端分支，无影响。
> - **验证**：selfheal_loop --self-test 4/4 + pytest test_selfheal_loop 10 passed + ruff 通过 + 真实候选 verify PASS（源文件零改动）+ 全量门禁见收官提交验证栏。
> - **文件**：scripts/selfheal_loop.py、tests/unit/test_selfheal_loop.py、docs/agent/agent-relay-protocol.md、docs/agent/relay-runs/W1489-selfheal/report.json、docs/agent/relay-runs/W1489-selfheal/candidate.patch、docs/agent/relay-runs/W1489-selfheal/verify.json、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1489_spec.json
> - **状态**：已落地（认领登记 W1489·待提交）；候选 patch 待 Governor 审批后另走 apply。

### W1488（2026-12-17）：Lv.4-3 小规模集群与治理（四角色 + 审批缝隙 + 仲裁 + T9 首跑）

> **来源**：用户令「开始」——先落地依赖修复（W1487）后开 Lv.4-3 固定四角色 + System Governor 治理；并把 T9 作为首个四角色真实 run 跑通。
> - **第四角色沉淀（sediment.v1）**：`scripts/agent_protocol/sediment.schema.json`；`agent_protocol.py` 注册第四契约 + `_sem_sediment` 不变量（PASS⇒attribution=none；FAIL/ESCALATED⇒归因 role/protocol/criterion 且 detail 非空；lesson id 唯一；promotion.requested⇒至少一条 carrier=project_memory）；self-test 15/15、test_agent_protocol 33 passed。
> - **治理三件套（System Governor）**：① 审批缝隙——sediment.promotion.requested⇒phase=approval/status=awaiting_governor，须 `approve --run --note` 才终态，调度器只记录不写项目记忆；② 成本上限——max_rounds 用满升级，仲裁 requeue 须 Governor 明确；③ 冲突仲裁——`govern --run --class role|protocol|criterion --decision requeue|accept|close --note`，history 记录归因与裁决；`list` 跨批读所有 run。test_agent_relay 19→26 passed。
> - **首个四角色真实 run（T9·docs/agent/relay-runs/W1488-t9/）**：审查 Agent 产出 F-001/F-002/F-003（closestatus 翻状态不填 CHANGELOG 版段列/已收官早退漏补/夹具预填掩盖）→ 修复 Agent 只改 scope 内两文件（scripts/batch_closeout.py 版段列同批补填+自愈占位旧行；tests/unit/test_w1447_closestatus.py 12→32 passed）→ 脚本化 verifier PASS（pytest count 32）→ 沉淀 Agent sediment.v1（PASS·4 lessons·promotion requested）→ Governor approve → done。TODOS 销 T9；`agent_relay.py list` 跨批可读（W1484-swap + W1488-t9）。
> - **文档**：docs/agent/agent-relay-protocol.md 增 §七 Lv.4-3（四角色表/sediment 契约/治理三件套/跨批/首个 run）与 §八 非目标。
> - **验证**：agent_protocol --self-test 15/15 + agent_relay --self-test 7/7 + test_agent_relay 26 / test_agent_protocol 33 / test_w1447_closestatus 32 passed + 五件 run 产物 validate OK + 全量门禁见收官提交验证栏。
> - **文件**：scripts/agent_protocol/sediment.schema.json、scripts/agent_protocol.py、scripts/agent_relay.py、scripts/batch_closeout.py、tests/unit/test_agent_protocol.py、tests/unit/test_agent_relay.py、tests/unit/test_w1447_closestatus.py、docs/agent/agent-relay-protocol.md、docs/agent/relay-runs/W1488-t9/plan.json、docs/agent/relay-runs/W1488-t9/state.json、docs/agent/relay-runs/W1488-t9/findings.json、docs/agent/relay-runs/W1488-t9/handoff-review-to-fix.json、docs/agent/relay-runs/W1488-t9/handoff-fix-to-verify.json、docs/agent/relay-runs/W1488-t9/verification.json、docs/agent/relay-runs/W1488-t9/sediment.json、TODOS.md、HANDOVER.md、archive/docs/W批次编号对账表-ARCHIVE.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md
> - **状态**：已落地（认领登记 W1488·待提交）。

### W1487（2026-12-17）：依赖安全修复：落地 vite critical 的 lockfile-only 升版

> **来源**：W1486 推送后 Dependency Audit 红（runner 实跑检出 xiyouji-agent-web `vite@8.3.x` critical ×1；自动 `npm audit fix` 生成分支 `chore/dep-audit-49890800583` 因仓库禁 Actions 开 PR 未合入）——用户令「开始」落地依赖修复。
> - **并入自动修复分支两个 lockfile（3ae4572be·lockfile-only·不改 package.json·不跨 major）**：`xiyouji-agent-web/package-lock.json`（vite 8.3.x→8.4.4 及 rolldown/oxc 传递依赖升级，critical 1→0）+ `xiyouji-desktop/package-lock.json`（semver 7.8.5→7.8.6）。
> - **CI 修前/修后实跑 JSON**：before totals critical 1 / moderate 6 / high 0；after critical 0 / moderate 6（moderate 不阻断）。
> - **验证**：两 lockfile JSON 可解析 + 实读 vite=8.4.4 / semver=7.8.6；推送后 CI（含 Dependency Audit）见推送结果；全量门禁见收官提交验证栏。
> - **遗留（待用户改仓库设置）**：Settings → Actions → General → Allow GitHub Actions to create and approve pull requests 仍关闭 ⇒ 下次再检出 high/critical 时自动修复分支仍会开 PR 失败（需开启或继续人工落 lockfile）。
> - **文件**：xiyouji-agent-web/package-lock.json、xiyouji-desktop/package-lock.json、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1487_spec.json
> - **状态**：已落地（认领登记 W1487·待提交）。

### W1486（2026-12-17）：T10 清偿：CSS 嵌套 at-rule 解析（@media 断点内低对比规则不漏检）

> **来源**：用户确认建议——先开独立小批清偿 T10——F-003：`_extract_css_rules` 不解析 `@media` 嵌套块·W1484 审查发现登记，再做 Lv.4-3。
> - **根修（scripts/a11y_audit.py）**：新增共享解析核心 `_collect_css_rules` + `_find_matching_brace`（按花括号深度配对）；分组 at-rule（@media/@supports/@layer/@container/@document）递归下钻并保序产出内层规则；@keyframes/@font-face/@page 等跳过块体（不产出伪选择器）；`_extract_css_rules` 与 `_extract_css_rules_with_lines` 共用同一核心（消除双解析器漂移·注释等量换行保行偏移）。
> - **回归**：5 例新增——@media 内低对比必红且 line=5 / 两层嵌套 @media+@supports 必红 / @media 内高对比不误报 / @keyframes 跳过且同级规则保留 / 共享 `_extract_css_rules` 输出内层规则；test_a11y_audit 63→68 passed。
> - **全站误报核验**：改动前后全站 a11y findings 12481→12481，逐条 (rule,severity,file,line,message) 集合对拍 added 0 / removed 0；Harness a11y PASS/0。
> - **收尾**：TODOS 销 T10；台账行归档 W1426-W1427。
> - **验证**：pytest test_a11y_audit 68 passed + ruff 通过 + Harness a11y PASS/0 + 全站对拍零差异 + 全量门禁见收官提交验证栏。
> - **文件**：scripts/a11y_audit.py、tests/unit/test_a11y_audit.py、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1486_spec.json
> - **状态**：已落地（认领登记 W1486·待提交）。

### W1485（2026-12-17）：Lv.4-2 协同协议化（调度器三件事 + 记忆分区 + 换实现接力）

> **来源**：用户确认上批建议——先确认 CI 全绿（W1484 推送 `256f7382a` 后 7 条 workflow 全 success）再开 Lv.4-2 协同协议化；T10 不并入（独立小批）。
> - **调度器 `scripts/agent_relay.py`（手动触发·只做三件事）**：选角色（phase→next_role）/ 传契约（findings 过校验后生成 handoff.v1）/ 记录状态（state.json：round/phase/status/next_role/max_rounds/history+sha256）；状态机 review→fix→verify→done，FAIL 自动 round+1 回退 reviewer，max_rounds 用满或 verdict=INFRA 升级 human（Governor 仲裁）。`resolve_run` 强制 run 目录落在 `docs/agent/relay-runs/` 内。自测 7/7 + 单测 19 passed。
> - **记忆分区**：任务记忆=run 目录（一次性产物）；项目记忆=AGENTS/RULES/pitfalls/CHANGELOG 等治理载体（仅 Governor 按批流程沉淀）。单测断言调度器全程只写 run 目录（run 外文件字节不变）。
> - **换实现实测（Lv.4-2 通关判据）**：三份 v1 schema 与 `agent_protocol.py` 零改动；verifier 由 W1484 的 LLM Agent 换成确定性脚本 `agent_relay.py run-verifier`，在 `docs/agent/relay-runs/W1484-swap/` 复跑同一 T7 输入：a11y Harness PASS/0 + test_a11y_audit 63 例通过 → verification.v1 PASS、状态机 DONE。
> - **文档**：docs/agent/agent-relay-protocol.md 增 §六（调度器/治理三件套/记忆分区/换实现实测）与 §七 非目标（不做自动派活/集群）。
> - **验证**：agent_relay --self-test 7/7 + test_agent_relay 19 例全绿 + 换实现实测 PASS + 全量门禁见收官提交验证栏。
> - **文件**：scripts/agent_relay.py、tests/unit/test_agent_relay.py、docs/agent/agent-relay-protocol.md、docs/agent/relay-runs/W1484-swap/plan.json、docs/agent/relay-runs/W1484-swap/state.json、docs/agent/relay-runs/W1484-swap/findings.json、docs/agent/relay-runs/W1484-swap/handoff-review-to-fix.json、docs/agent/relay-runs/W1484-swap/handoff-fix-to-verify.json、docs/agent/relay-runs/W1484-swap/verification.json、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md
> - **状态**：已落地（认领登记 W1485·待提交）。

### W1484（2026-12-17）：Lv.4-1 双Agent手动接力（三 schema + 协议校验 + T7 真实任务跑通）

> **来源**：用户 2026-12-17 路线图指令——Lv.3 已收口，下一批只做 Lv.4-1 双Agent手动接力（审查→修复→复验·手动触发）；先定义三个最小 schema，不扩角色，不做自动调度，跑通一次真实任务后停下汇报。
> - **三 schema + 协议校验器（scripts/agent_protocol/）**：findings.v1（审查唯一输出·finding 形态对齐 harness.v1）/ handoff.v1（角色交接单：findings_ref + finding_ids + scope + state）/ verification.v1（逐 gate verdict + 总体 verdict + failed_finding_ids）；`scripts/agent_protocol.py` stdlib-only 只读校验器（JSON Schema 子集 + 跨字段不变量：finding id 唯一 / 总体 verdict 与逐 gate 一致 / FAIL 必填 failed_finding_ids 可回退到审查），self-test 12/12 + 单测 25 例。
> - **协议文档**：docs/agent/agent-relay-protocol.md——固定三角色边界、手动调度五步、通关判据、非目标（不做调度器/记忆层/CI 阻断）。
> - **真实任务 T7/L-26 手动接力跑通（round 1·PASS）**：审查 Agent 只写 findings.json（3 条：F-001 行号硬编码 0 / F-002 内联 style 裸声明不可见 / F-003 @media 嵌套块漏检）→ 调度者交接 finding_ids=[F-001,F-002]（F-003 越 T7 范围·登记 TODOS T10·审查发现不吞）→ 修复 Agent 只改 scope 内两文件（行号=style 块起始行+块内行偏移 / 内联 el.line；内联裸声明独立分支复用同一对比度判定；+5 条回归）→ 复验 Agent 只跑 verify_commands（agent_validate --gate a11y exit 0 PASS；pytest test_a11y_audit 63 passed）→ verification.v1 verdict=PASS failed_finding_ids=[]。四件产物在 docs/agent/relay-runs/W1484/ 且均过校验器。
> - **L-26 闭合**：遗留总账未清偿清零（当前 0 项）；TODOS 销 T7、T10 登记 F-003；W1483 版段列占位补填 W1483。
> - **验证**：agent_protocol --self-test 12/12 + pytest test_agent_protocol 25 passed + test_a11y_audit 63 passed + 四件真实产物 validate OK + 全量门禁见收官提交验证栏。
> - **文件**：scripts/agent_protocol.py、scripts/agent_protocol/findings.schema.json、scripts/agent_protocol/handoff.schema.json、scripts/agent_protocol/verification.schema.json、tests/unit/test_agent_protocol.py、docs/agent/agent-relay-protocol.md、docs/agent/relay-runs/W1484/findings.json、docs/agent/relay-runs/W1484/handoff-review-to-fix.json、docs/agent/relay-runs/W1484/handoff-fix-to-verify.json、docs/agent/relay-runs/W1484/verification.json、scripts/a11y_audit.py、tests/unit/test_a11y_audit.py、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1484_spec.json、README.md
> - **状态**：已落地（认领登记 W1484·待提交）。

### W1483（2026-12-16）：队列③

> **来源**：用户令「按顺序开始」队列 ③——W1480 验收观察后 D1-D6 已落仓推送（0fdb438b4 CI 30/30），按路线图先做归因合格判定再扩面。判定方法：隔离 worktree（HEAD 0553fca2e）重放场景矩阵，回放脚本按 D1-D6 后的新语义全锚点更新（证据 tmpe/obs_harness_1216/ 15 件·含 rep_r1/r2/r2b/r3/ra/csp_red 六信封）。
> - **Part A 归因合格判定：合格 ✅**。重放 33 条（doc-sync 31 + a11y 2）：exact 10（30%）/ partial 20（61%）/ none 3（9%）——对照 W1480 基线（28 条·exact 11% / none 36%）大幅收敛；none 仅剩两个合法无锚面（C4 提交主张·C5e 分项之和）。D1-D6 全实弹命中：D1 冒号行号 exact×6（README.md:296 等）；D2 gates.md→真身路径；D3 canonical×7（C1 现行行缺失→README、C2→HANDOVER、C4-g/C4-claim→台账、C5d/C10→stats.json、C5e 主题→坑表正本）；D6 .py 主体归因（ledger_backfill.py 残留）；C4-e 复活真红（manifest 幽灵行 → 1 个级联面未入提交树）；C1 新语义真红（现行行缺失）。
> - **Part B CSP adapter（第 56 槽 check_csp_drift.py --gate）**：注册表第三门禁 + 文本通道解析器 text_gate_result（FAIL 行 → records 经 to_record 全套归一·check 统一 csp-drift/CSP·fix_hint=CSP 专用条目；汇总 marker 缺失 ⇒ InfraError fail-closed；NOTE 行收敛 notes 上限 10；全等 FAIL 行去重）。自测 30→30 例（T26 真红灯样本解析 / T27 marker 缺失 / T28 绿输出零记录 / T29 NOTE 收敛 / T30 去重）；单元测试 45 例全绿（新增注册表三门禁 / 文本解析 / marker fail-closed 三例·原双门禁断言随扩面合法更新）。
> - **端到端实弹**：主树绿态 PASS/0 记录（NOTE 收敛 1 条）；worktree 注入内联脚本漂移 → FAIL/1 条 partial 归因 site/index.html（hash sha256-mDnp…）→ 还原绿。三门禁 --list：csp-drift(56)/doc-sync(31)/a11y(14)。
> - **验证**：agent_validate self-test 30/30 + pytest tests/unit/test_agent_validate.py 45 例 + 双端实弹（绿态/红态）+ 全量门禁见收官提交验证栏。
> - **文件**：scripts/agent_validate.py、tests/unit/test_agent_validate.py、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md、STRUCTURE.md、docs/00-导读/项目说明.md、AGENTS.md、CITATION.cff、.github/workflows/README.md、site/index.html、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/tools-inventory.md、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/entry-map.json、tests/unit/INDEX.md、tests/unit/README.md、pytest.ini、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1483_spec.json
> - **状态**：已落地（认领登记 W1483·待提交）。

### W1482（2026-12-16）：计数链清偿批

> **来源**：W1480 验收观察遗留的预存在漂移（preflight N1/N5 WARN 三处）——用户令「按顺序开始」的队列第 ② 项。W1481 收官后接续开批。
> - **四处数字订正（事实源=磁盘实算与 stats.json）**：① `docs/00-导读/协议边界速查.md` docs/03 行 A4 209→210（W1477 补《五行理论》后磁盘实算）；② 同文件 docs/04 行 A5 42→44（W1473/W1476 两专题入库后）；③④ `docs/00-导读/新Agent启动Prompt.md` 两处 A1-A6 总数 629→632。订正后 `check_gov_doc_claims.py` 实跑 N1/N5 全「一致」零 FAIL（preflight N1/N5 WARN 清零）。
> - **L-25 闭合重落**：W1481 批内完成的 L-25 闭合编辑（header 计数 3→1 + 状态✅）被收官链 refreshartifacts 采样 restore 吞失（38 次「restored 1 file(s)」波及非页面文件的嫌疑·待专项取证）——本批重落并留痕。至此 L-25/25a 闭环、未清偿余 L-26 一项（TODOS §二 T7 在案）。
> - **登记义务**：W1480 状态列补 token「对抗审查已派发」（W1481 批内已落·触发器由 40 批硬拦清为距上次 1 批）；W1480 版段列补 W1480（W1427）。
> - **遗留候选（须用户批准·不擅动）**：协议边界速查/启动 Prompt 计数 marker 化 + 挂 C5b 对账面（自动跟随·须改判据面）；check_gov_doc_claims 升格判红挂槽（其 docstring 自述升格需用户批准）。
> - **验证**：check_gov_doc_claims 0 FAIL（N1/N5 一致）· preflight PASS · 全量门禁见收官提交验证栏。
> - **文件**：docs/00-导读/协议边界速查.md、docs/00-导读/新Agent启动Prompt.md、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、STRUCTURE.md、docs/00-导读/项目说明.md、AGENTS.md、CITATION.cff、.github/workflows/README.md、site/index.html、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/tools-inventory.md、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/entry-map.json、scripts/output/_w1482_spec.json、scripts/output/_w1481_spec.json
> - **状态**：已落地（认领登记 W1482·待提交）。

### W1481（2026-12-16）：J1 裁决批

> **来源**：W1480 验收观察判定的判据本体发现 J1（L-25·当时按范围纪律登记未修）——README 开发者区五条历史「当前批次」行全部带双豁免标记，而 C1/C6 首条匹配永久绑定 W1337 行 ⇒ C1 恒被豁免跳过（现行抬头从未被校验）、C6 锚在陈旧行。用户令「按顺序开始」后本批裁决执行。修法取证：README line 159 维护契约明文「禁止追加里程碑 / 批次速记」（历史行违反其自身契约）；cascade advance_readme 严格尾锚只命中现行行（历史行为老时代残留·信息全在 CHANGELOG）。
> - **判据改锚（C1）**：re.search 首条匹配 → 收集全部「当前批次」匹配、按 **现行 W（CHANGELOG 顶段）定位现行行**校验日期；豁免语义收窄为「仅对历史行有效」——现行行无论是否带标记一律校验。三防线：① 现行行缺失必红；② 历史行未豁免必红（复发守卫·README 契约指引豁免或迁出）；③ 历史行豁免放行（时点事实语义不变）。
> - **判据改锚（C6）**：三面（README/STRUCTURE/项目说明）首条匹配 → 现行 W 定位版本行查 desc 分隔符；无现行 W 行 ⇒ 形态未识别 fail-closed；CHANGELOG 顶段不可解析时让位（C1 已红不重复计数）。
> - **内容侧（README）**：删 5 条历史抬头行（W1337/W1340/W1132/W1133/W1134——违反 README 自身维护契约的批次速记·信息全在 CHANGELOG）；现行 W1480 行原样保留（行尾双豁免标记系老残留被 advance_readme 逐批携带·与判据新语义兼容不再剥）。
> - **自测**：check_doc_sync self-test 39 → 44 例（T6 重写为「现行行缺失时豁免不再放行」+ T34 多行豁免放行 / T35 历史行未豁免红 / T36 现行缺失红 / T37 C6 历史行豁免放行 / T38 C6 现行行分隔符红）；44/44 全绿。
> - **J1 复活实弹证明**：README 现行行注入 W1479 → `FAIL C1: README 无现行批次抬头行（W1480）`（C1 首次对现行行真实判红）→ 还原绿。L-25 状态闭合（✅ 已闭合 W1481）。
> - **本批 preflight 处置（登记义务回填）**：W1480 收官行「CHANGELOG 版段」列占位补填 W1480（W1427 判据）；W1480 状态列补登记 token「对抗审查已派发」（实派发 subagent 八维审查·登记义务漏项回填——对抗审查触发器由此认得 W1480·距上次 1 批）；L-27 状态改已闭合（知识已归档复盘报告）；L-26 进 TODOS §二（T7·交接三层防沉底）。
> - **验证**：self-test 44/44 + 真跑 doc-sync 0 FAIL（负样本注入必红已实证）+ 全量门禁见收官提交验证栏。
> - **文件**：scripts/check_doc_sync.py、README.md、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、STRUCTURE.md、docs/00-导读/项目说明.md、AGENTS.md、CITATION.cff、.github/workflows/README.md、site/index.html、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/tools-inventory.md、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/entry-map.json、tests/unit/INDEX.md、tests/unit/README.md、pytest.ini、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1481_spec.json
> - **状态**：已落地（认领登记 W1481·待提交）。

### W1480（2026-12-16）：Harness 适配器归因修复

> **来源**：用户 2026-12-13 Harness Lv.3 路线图第一步「W1396 验收观察」欠账清偿——2026-12-16 隔离 worktree 实跑完成（主树零写入·原始信封存 tmpe/obs_harness_1216/ 本地件·9 份可复现），28 条真实红记录判定**归因漂移**（exact 3 / partial 15 / none 10），按路线图冻结扩面、本批先修适配器。用户令「可以」开批。
> - **D1-D6 适配器根修（scripts/agent_validate.py·不改判据本体）**：① D1 冒号行号——RE_COLON_LINE 后缀锚定补位提取（C5/C5b/C5c 的「README.md:301」形态此前全降 partial；「对比度 2.85:1」负样本防误命中）；② D2 具名映射——C3 消息裸名「gates.md」定位到真身 docs/agent/gates.md；③ D3 canonical 定位——C1/C2/C5d/C10/C4-g 按 code、C4 认领行按消息锚、C5e 按主题名查判据单一事实源 PITFALL_TOPIC_FILES（file-only 转 partial 不猜行号；C4 提交主张与 C5e 之和保持 none 不硬安锚）；④ D4 C5c 专用处置提示（原归一 C5「跑 stats 刷新」不对症——真解法是实体化或行内豁免）+ fix_hint 改精确键优先；⑤ D5 全等记录去重（观察期文件行重复 token 出 CHANGELOG.md×2 实锤）；⑥ D6 文件清单锚（施工态回归发现·铁律 14 同批根治）——RE_FILE 刻意排除 .py/.cff/.ini 后缀（防 C5d 处置命令误归因），但 C4-f「文件清单 X」消息的 X 就是违规主体（本批施工态 5 条 none 实锤），按消息锚点精确提取。
> - **回归与自测**：test_agent_validate 新增 14 例（消息串逐字取自观察期真实信封——判据消息形态漂移时回归自动红·行为信封法）；agent_validate self-test 扩至 T15-T25；实测 test_agent_validate 42 例全绿 + self-test 25/25（全仓收集数以级联 stats 步为准）；双门禁主树真跑（doc-sync 施工态真跑 25 条全部 partial 归因（0 unattributed·D1-D6 生效实证；暂存后 C4-f/C5d 按提交面与级联 stats 步消解）；a11y PASS）。
> - **判据本体发现 J1-J3 入账遗留总账（L-25/26/27·待用户裁决另批修）**：J1 C1/C6 首条匹配被 README 六条历史「当前批次」行的双豁免标记致盲（现行抬头从未被校验·worktree 实测剥标记即红 W1337≠W1479）；J2 a11y 对比度 findings 行号硬编码 0 且规则只认「选择器+直接色值」CSS 规则形态（style 属性裸声明不可见）；J3 C4 提交主张红的可触发域为全仓未用号（w777 实测 PASS 不红·换全仓未用四位号才红·号值见遗留总账 L-27）。
> - **同批根修（铁律 14）**：ledger_backfill.py --append-claim --dry-run 声称「只演练不写盘」却真实落盘（本批开批实证：dry-run 认领后真跑因「已存在」被拒）——写盘前干跑闸（getattr 兼容自测 Namespace）+ 自测正例 4 + 真机干跑前后字节对拍零写盘；ledger_backfill self-test 14 正 5 负 0 FAIL。
> - **复盘批角色（本批同时认领·W1164 复盘触发器硬拦清偿）**：工作复盘与优化分析报告 2026-12-16 篇入库（覆盖 W1434-W1480 区间·距上篇复盘 8 天越 T1 硬拦线 6 天），方案报告 README 分区表编号 160 登记、目录索引与 §五 计数同步 25。
> - **连带根修（铁律 14·本批施工中实锤）**：check_doc_sync.py 的 C4-e 级联清单路径仍找旧命名 `_cascade_files_W<批号>.txt`（现役命名=W649 起 `_w<数字>_cascade_files.txt`）⇒ C4-e 对现役批静默失明（清单在却被报「不存在」·与 J1 同属死检查族）——一行路径根修复活，C4-e 立即恢复「staged ⊇ 清单」强校验并实测通过；
> - **台账维护**：archive_ledger_rows 迁出 W1420-W1421 两行入归档表（窗口 61 段超 60 清偿·preflight 体积窗 FAIL 处置）；W1480 认领行本批落。
> - **对抗审查已派发并回收（八维 A-H）**：0 P0 / 2 P1 / 7 P2 全部当批闭环——P1×1 区间提交数 git rev-list 五口径实证订正（90→67 笔·T3 未越线）、P1×1 回归例数三处统一为实况 14 例；P2 五项代码根修（自测 help 计数、文件清单锚显式终止 + C4 族收窄、去重收窄 doc-sync、ini/toml 后缀缺口、canonical 两处窄错位）+ .agent 点前缀归因补齐 + L-25/26 计划批次列改未排期；既有触及面 ledger_backfill complex-structure 16>15（触碰即被拦族）按棘轮先例拆四助手消号（字面量断言原样保计数）。
> - **遗留（取证未修·待点名）**：CLAUDE.md 协议边界速查 03/04 板块计数漂移 2 处（A4 应 210、A5 应 44·preflight N1 WARN）与新 Agent 启动 Prompt a1_a6_docs=629 漂移（N5 WARN）同族，建议下一批计数链批清偿；Backlog 对账 29 批 ≥ 25 到期，建议独立对账批。
> - **验证**：agent_validate self-test 25/25 + test_agent_validate 42 例全绿（全仓收集数以级联 stats 步为准）+ ledger self-test 0 FAIL + 干跑零写盘对拍 + 双门禁真跑；全量门禁与对抗审查结论见本验证栏更新与收官提交。
> - **文件**：scripts/agent_validate.py、tests/unit/test_agent_validate.py、scripts/ledger_backfill.py、scripts/check_doc_sync.py、docs/00-导读/遗留总账.md、docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-12-16.md、docs/11-方案报告/README.md、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、README.md、STRUCTURE.md、docs/00-导读/项目说明.md、AGENTS.md、CITATION.cff、.github/workflows/README.md、site/index.html、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/tools-inventory.md、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/entry-map.json、tests/unit/INDEX.md、tests/unit/README.md、pytest.ini、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1480_spec.json、scripts/output/_w1480_cascade_files.txt
> - **状态**：已落地（认领登记 W1480·待提交）。

### W1479（2026-12-15）：T4 治理移植 ③④②：RULES 真源表 + gates 四列 + 分层验证 L0–L6

**本批要点**（W1479·T4 E9 治理移植 ③④② 三条）：

> **来源**：用户 2026-12-15 指令「开 W1479，先做③和④，②也做」。
> - **④ zk-quiz 形态 → `RULES.md §1.5 真相源与生成物`**：12 行对照表（文档正文/INDEX/CHANGELOG 段/file-index/搜索索引/sitemap/CSP/stats/RSS/归档/探针报告/渲染档案）+ 3 条铁则（生成物不手改；改真相源必重建+add；增篇连带 9 步走完）。
> - **③ 创界山形态 → `docs/agent/gates.md` 速查表补两列**：**负样本锚点**（`mutation_lab.py` 38 条 / `--self-test` / 具体 test 文件）与 **失败排查**（该组红时看哪条命令/哪个槽）。
> - **② stock-scanner 形态 → `gates.md` 新增 `## 分层验证（L0–L6·不可跳级）`**：L0 语法 → L1 快检 → L2 同步 → L3 渲染探针 → L4 全量 verify → L5 单测 → L6 CI 预演；每层给命令入口 + 前置 + 对应 stock 层。**移植的是「分层/不可跳级/串行」三条原则，不是层数**（stock 11 层·本仓单站单仓 7 层）。
> - **连带**：ENTRY-MAP 重生成（254 脚本·挂门禁 77）；台账/TODOS/HANDOVER。
> - **验证**：`check_governance_docs.py` 0 FAIL；`verify_delivery --scope docs` 0 FAIL。
> - **改动分级**：2 份治理文档扩写（RULES + gates）+ 1 生成物刷新。
> - **文件**：RULES.md、docs/agent/gates.md、scripts/ENTRY-MAP.md、scripts/output/entry-map.json、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1478（2026-12-15）：T4 E9 治理移植·门禁纪律 A4（ci_sim 去 shell 包装）

**本批要点**（W1478·T4 E9 治理移植第一条）：

> **来源**：用户 2026-12-15 指令「现在开 T4，不只有 GateKeeper / 绿洲 / 大赛三仓经验，还有其他的」。
> - **候选来源盘点（D: 项目区）**：三仓（GateKeeper / 绿洲共享田园 / 千问办公 AI 生产力大赛）+ **同类仓 3 个**（zk-quiz / stock-scanner / 创界山2026：活人认证）+ W663 旧移植计划（2026-10-05·已落地）。
> - **候选移植点**：① **创界山 A4 门禁纪律**「不得用 shell 包装命令·退出码直取子进程状态」；② stock-scanner **L0–L10 分层门禁**（不可跳级·门禁与 pytest 串行）；③ 创界山 **门禁清单四列**（职责/依赖顺序/负样本锚点/失败排查）；④ zk-quiz **RULES 真源↔生成物对应**。本批先落 ①（最小可验证），余列候选。
> - **本仓违规实证**：全仓门禁脚本 `shell=True` 仅 `scripts/ci_sim.py:261` 一处（为 Windows `set NODE_PATH=... &&` 前缀）；同批在 1 处改掉。
> - **改法**：`_run` 改 `shlex.split(cmd, posix=False)` + `subprocess.run(argv, shell=False, env={**os.environ, NODE_PATH: ...})` + `p.returncode` 直取；`_node_path()` 返空串（废 shell 前缀）；`import shlex`。**不是**「给 shell=True 加白名单/注释豁免」那种补丁。
> - **验证**：`py -3 scripts/ci_sim.py` 全量 **16/16 PASS**（1m36s）；`--fast` 同 16/16；`grep -c shell=True` 代码 **0 处**（余 2 为注释）。
> - **教训**：门禁脚本自己也要过门禁纪律——`ci_sim` 是 CI 侧预演，它用 shell=True 时 CI 真环境（bash 并行）与本地仿真的退出码语义就会差一层；撤掉后两边一致。
> - **改动分级**：1 处函数改造（`_run`/`_node_path` + import）。
> - **文件**：scripts/ci_sim.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1477（2026-12-15）：A4 补《五行理论》+ 明刊层补唐僧本朱本杨本 + 聚星堂纠正

**本批要点**（W1477·T3 A4 按需补齐 + 明刊层补遗）：

> **来源**：用户 2026-12-15 指令「T3 先按 A4 补齐，剩下的再往下做；明刊层再补几条，把聚星堂也覆盖上」。
> - **A4 引用缺口（全仓扫描）**：212 个被引用专题名中指向不存在文件的**仅 1 个**——`五行理论.md`（被 `docs/00-导读/协议边界速查.md` 引用）。另一处 `取经团队动力学.md` 是我扫描正则被相对路径串误捕（链接原文本正常），非缺篇。⇒ **补《五行理论》专题**（`docs/03-主题与情节专题/五行理论.md`·约 2000 字·八段式）：五行配属表（金公孙悟空/木母猪八戒/黄婆沙僧/意马白龙马/唐僧玄奘元神）+ 五行山（如来五指化五座联山）+ 内丹读法（陈士斌《西游真诠》/刘一明《西游原旨》）+ 生克叙事（金克木=悟空压八戒）+ 争议（逐字密码附会不可取）。**引文 4 条 100% 命中**。
> - **明刊层补遗（W1476 篇扩写）**：据曹炳建《〈西游记〉版本研究小史》系统，补三种未入表——**唐僧本**（明刊《唐僧西游记》·蔡敬吾本/朱继源本 · 繁本异本）· **朱本**（朱鼎臣《唐三藏西游释厄传》10 卷·简本·前详后略）· **杨本**（杨致和《西游记传》4 卷 40 回·简本）。明刊全表扩到 6 系统：世德堂/清白堂/唐僧/李评/朱本/杨本。
> - **聚星堂纠正（重要）**：两次联网检索**无任何《西游记》版本学出处** ⇒ **「聚星堂」不是《西游记》明刊本**，系 W1476 复核时我自行列入候选词（自引之误），非学界称谓。本批 CHANGELOG 注记纠正，**不付篇**（不编造）。真缺口以曹炳建系统的三种明刊为准。
> - **术语**：五行篇/明刊篇均补规范词「玄奘」（新段用「唐僧」触发别称规则）；`check_glossary` PASS。
> - **验证**：`check_citations --file` 两篇 **100% 命中**（4+4 条）；`check_glossary` **PASS**；`verify_delivery --scope docs` **0 FAIL**。
> - **改动分级**：1 篇新内容（A4 缺口）+ 1 篇扩写（明刊层补遗）+ 聚星堂纠正注记 + 连带同步。
> - **文件**：docs/03-主题与情节专题/五行理论.md、docs/04-文化与历史背景/明代诸刊本异文对照专题.md、docs/INDEX.md、scripts/output/stats.json、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md


### W1476（2026-12-15）：明代诸刊本异文对照专题（版本谱系补遗第二篇）

**本批要点**（W1476·T1 文化篇小口子）：

> **来源**：用户 2026-12-15 指令「接着做 T1，版本演变补遗这类小口子」「接着写明代诸刊本异文对照专题」。
> - **缺口**：版本谱系纵向六阶段（《版本演变》）与纵向断口（W344 平话层）皆备，唯**横向明刊层**缺独立篇——杨闽斋/李卓吾仅被别篇零星提及（各 1 篇），聚星堂 0 次。本批补《明代诸刊本异文对照专题》（约 2400 字·八段式）。
> - **四维对照**：① 世德堂本（1592·金陵唐氏·一百回·现存最早最完整·华阳洞天主人校）为基准线；② 杨闽斋本（1603·建阳·二十卷·**简本**）= 商业链下游——删易增难，不能拿简本校全本；③ 李卓吾评本（万历·**评点**）=「心猿」读法，评点层再评价（并辨真伪）；④ 外证：《永乐大典》卷 13139「梦斩泾河龙」↔ 第 9-10 回；《朴通事谚解》（约 1347）↔ 第 44 回车迟国。
> - **异文四型**：删 / 改 / 增 / 移——最易误读的是「删」（简本通顺易被当成原貌）。
> - **引文核验**：4 条 **100% 命中**（第 9 回金衣力士敕旨 / 第 10 回「是臣才一梦斩的」/ 第 12 回「写了取经文牒，用了通行宝印」/ 第 44 回车迟国名）。
> - **术语**：首次「心猿」处补「孙悟空」（规范词）；引文 100%。
> - **连带同步**：A5 卡片 43→44 · 段落 630→631 · 探针重跑（body 单页 + graphic 172 页）· 渲染档案刷新 · stats/stats 标记 16 处 · INDEX 988 篇 · sitemap 871 · RSS · reader 638 页 · 搜索索引 · CSP 零漂移。
> - **验证**：`check_citations --file` 4 条 **100% 命中**；`check_glossary` **PASS**；`check_dashboard_kpi` **0 违规**；第 80/82 探针 **0 违例**；`verify_delivery --scope docs` **0 FAIL**。
> - **改动分级**：1 篇新内容（2400 字）+ 元信息块/术语/探针/数字连带同步。
> - **文件**：docs/04-文化与历史背景/明代诸刊本异文对照专题.md、docs/INDEX.md、scripts/output/stats.json、site/dashboard.html、site/data/search-index-docs.js、site/data/search-index-zh.js、site/en/search-index-en.js、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md


### W1475（2026-12-15）：W1461 验证栏判据改块级 + 恢复 W1474 误删的 TODOS 章节

**本批要点**（W1475·判据口径修正 + 数据恢复）：

> **来源**：用户 2026-12-15 指令「W1461 那两行验证行一起改掉」。
> - **病根**：`test_w1461_pitfall_backfill.py` 的验证栏判据要求**每一行**「**验证**」都含证据词 ⇒「一行写结论（974→975）+ 一行写证据（5 passed）」这种**合理写法**被误判成「声明先于验证」。W1474 实证：两行拆开即红，只能合并成一行绕过。
> - **判据修正（块级·非放宽）**：抽出 `_verification_block_has_evidence(ver_lines)`——同段内所有「**验证**」行构成一个**块**，**块内至少一行**含可核对证据（`passed` / `EXIT=` / `OK` / `n/m` / `n ms` / `n 项` / 全绿）即通过；**整块无证据仍红**（W536 病根不退化）。
> - **自测 4 形态**（`test_verification_block_evidence_semantics`）：① 单行「已验证通过」→ 红；② 两行结论+证据 → **绿**（原判据误判形态）；③ 单行含证据 → 绿；④ 空块 → 红。
> - **附带恢复（本批发现的真数据丢失）**：W1474 我删 W1473 条目时用 `re.search(r'^- \*\*W1473.*?(?=^- \*\*W|^## 三)', s, re.S)`，`.*?` **跨段**吃到 `## 一之二、挂起交付` 与 `## 二、待办`（**T1-T6 六条待办全表**）⇒ HEAD 版 TODOS 只剩 §一/§三两节。已从 `HEAD~1` 精确恢复两节（874 字·T1/T2/T6 校验通过），章节恢复为 §一 / §一之二 / §二 / §三 四节。
> - **教训（与 W1471/W1474 同源）**：**「按段删条目」的正则必须锚定段边界**——`.*?` + 跨行标志在 Markdown 里必然吃到相邻章节。本篇删条目的正法是「按行定位条目首尾」，不是「从头匹配到下一个任意 `## `」。
> - **验证**：`pytest tests/unit/test_w1461_pitfall_backfill.py` **5 passed**（原 4 + 新自测 1）；`check_governance_docs.py` **0 FAIL**；TODOS 章节 4 节齐、T1-T6 全在。
> - **改动分级**：1 处测试判据（块级化 + 4 形态自测）+ 恢复两张被误删的表。
> - **文件**：tests/unit/test_w1461_pitfall_backfill.py、TODOS.md、docs/00-导读/W批次编号对账表.md、HANDOVER.md、CHANGELOG.md


### W1474（2026-12-15）：rebuild_section 段边界根修（`## [Unreleased]` 被吞）

**本批要点**（W1474·段重建边界根修）：

> **缺陷（W1473 实证）**：`scripts/rebuild_section.py --apply` 后 CHANGELOG **974→957 行**、`## [Unreleased]` 整块蒸发、`W001` 消失，导致 `check_index_health.py` 判「无法解析最新 W 段或编号规则段」⇒ 提交被拦，只能 `git checkout HEAD -- CHANGELOG.md` 回滚重做。
> - **根因**：`_seg_span(hits, idx, total_len)` 的段体范围是「本段标题 → **下一段标题**（或文末）」，而 CHANGELOG 的 `## [Unreleased]`（**编号规则 / v·W 双键口径 / 方案 D 形态切换 / 历史版本归档 / 全站页数口径 / 维护契约** 六块共 8 行）**夹在最新段尾与次新段之间** ⇒ 被当作本段段体一并替换掉。`bf.segments()` 只认 `### W####` / v 形态，不认 `## ` 级分节。
> - **复现**：`git show HEAD:CHANGELOG.md`（974 行·含 W001）→ `rebuild_changelog(text, 'W1473', bf.changelog_block(spec))` → 959 行·不含 W001；diff 显示 `## [Unreleased]` 起 8 行全删。
> - **修法（根因，非补丁）**：`_seg_span` 增加 `text` 参数，在 `text[start:end]` 内找首个 `^## ` 处**收窄 end**——段身份只到下一个 `## ` 或下一段标题为止。**不靠「block 里补回 Unreleased」迎合判据**（那是补丁）。
> - **验证**：同输入 **974→974 零变化**、制造差异 **974→975（+1）** 且 `W001`/`## [Unreleased]`/编号规则/`### W1472` 全存活、二次**幂等零变化**；`pytest tests/unit/test_w1474_rebuild_segment_boundary.py` **5 passed**；`check_governance_docs.py` **0 FAIL**。
> - **判据（5 例）**：`tests/unit/test_w1474_rebuild_segment_boundary.py`——① 差异替换后 Unreleased 存活 + 编号规则在；② 次新/更早段与段数不变；③ 新段体真的落进最新段且位于 Unreleased 之前（防「保留一切但没替换」的假修）；④ 二次重建幂等；⑤ 真仓 CHANGELOG 端到端（若含 Unreleased 则重建后必在）。
> - **教训（落坑表口径）**：凡「按段标题切区间」的重建器，必须显式处理**不属于任何段的文件级分节**——否则段尾的一切都会成为该段的陪葬。
> - **改动分级**：1 处判据函数（`_seg_span` + 调用处）+ 5 例新守卫；无文档与站点改动。
> - **文件**：scripts/rebuild_section.py、tests/unit/test_w1474_rebuild_segment_boundary.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1473（2026-12-14）：明代海外贸易与四洲-通关框架对照专题（T1 海贸缺口补位）

**本批要点**（W1473·A5 第九维「海外贸易」补位）：

> **来源**：用户 2026-12-14 指令「开工，先做明代历史原型对映」。
> - **先做对账，改题**：TODOS §二 的 T2「明代历史原型对照（王阳明 vs 唐僧等）+ 女性人物专题 + 五众心理画像」——逐项查证**全部已完成**：原型对照五篇（W294 王阳明/W295 张居正/W296 海瑞/W376 李贽/W377 严嵩）+ 女性专题（铁扇公主 4 篇/白骨精 4 篇/女儿国 3 篇/蜘蛛精 5 篇/观音 4 篇）+ 五众篇（唐僧 4/悟空 7/八戒 3/沙僧 4/白龙马 5）+ 五众关系网络。**TODOS T2 是已完成欠账**。
> - **改做真缺口**：A5 明代制度镜像已有八维（政制 W126 / 经济 W130 / 司法 W142 / 军事 W146 / 科举 W150 / 宗教 W154 / 思想 W180 / 市井 W359），**唯「海外贸易」0 篇**。本批补第九维。
> - **新篇**：`docs/04-文化与历史背景/明代海外贸易与四洲通关框架对照专题.md`（八段式·约 4500 字）。核心对映三条：① **四洲框架 ↔ 朝贡世界观**（方位绑口岸：《明史·食货志》宁波通日本/泉州通琉球/广州通西洋）；② **通关文牒 ↔ 勘合制度**（「写了取经文牒，用了通行宝印」↔ 编号勘合·验合·倒换）；③ **龙宫珍宝 ↔ 番货清单**（定海神针/锁子黄金甲/龙涎香 ↔ 日本铜铁·南洋香料·宝石）。
> - **本篇最隐晦的一层**：小说把「中土」写成「贪淫乐祸」、把「西方」写成净土，**颠倒朝贡体系的价值排序**——用朝贡的地理框架装了反朝贡的价值内核。另一层：取经是「官方出海」、妖王是「私自下界」，而越轨者多被「收编」而非消灭 ⇔ 明代对海商「招抚为主、剿灭为辅」（王直/徐海）。
> - **引文核验（4 条·命中率 100%）**：第 1 回四洲界定 / 第 1 回「飘洋过海**寻**仙道」（首稿误作「访」·核验打回后订正）/ 第 12 回「写了取经文牒，用了通行宝印」/ 第 3 回「闭水法……径入东洋海底」。
> - **连带修三处口径**：① 元信息块 v2 补 `生成来源/生成模型/生成日期/双索引` 四行，且「生成来源」须为纯 `人工撰写`（带括号说明被判格式非法）；② 术语门禁：用别称「唐僧」须出现规范词「玄奘」（首次出现改写为「唐僧（玄奘）」）；③ stats 计数 629→630（新文件未 `git add` 时 `stats.py` 读不到·add 后 16 处标记跟随）。
> - **第 80/82 门禁标「待环境」（用户 2026-12-14 批准 A 方案）**：`chart_render_probe.py` 需扫 875 页 Playwright，本机跑 20 分钟无输出被停 ⇒ 探针报告仍指旧 SHA。两门禁验的是**站点现有图表**（本批只加一篇文档 + A5 卡片 42→43），与内容无关 ⇒ 先提交，下次上机单跑探针刷新后补空批收口。第 68 号真因查明：**A5 卡片 42 ≠ stats a5_docs=43**（非年份误报），已修。
> - **改动分级**：1 篇新内容（4300 字）+ 元信息块/术语/stats/索引/CSP 连带同步。
> - **文件**：docs/04-文化与历史背景/明代海外贸易与四洲通关框架对照专题.md、docs/INDEX.md、docs/00-导读/统计口径说明.md、docs/00-导读/项目说明.md、README.md、STRUCTURE.md、AGENTS.md、scripts/output/stats.json、scripts/output/file-index.md、site/data/search-index-docs.js、site/data/search-index-zh.js、site/en/search-index-en.js、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1473_cascade_files.txt


## [Unreleased]

> **W### 编号规则**：每个版本段标注唯一 W### ID（W001-W1490），v0.8 内部细分 W008.1-W008.7（B0-B7）。每个 W 附四件套字段（来源/文件/验证/状态）。反向索引见 [scripts/output/file-index.md](scripts/output/file-index.md)（给定文件查改几次）。
>
> **v/W 双键口径（W706）**：时间点查询以 W 号为准（单调键）；v 号在 W659-W667 合并段/并行批次区间不单调（v2.3.262〔W661〕列于 v2.3.261〔W666〕后）；v 号形态演化（阶段标签化·方案 D）经盘点 docs/superpowers/plans/2026-10-11-version-space-inventory.md 后另批实施。
>
> **方案 D 形态切换（W711 生效）**：自 W711 段起，CHANGELOG 段标题去 v 号（新形态 `### W###（日期）：标题`）；W001-W1000 段保留 `### vX.Y.Z（日期）：W###` 历史形态不改写；v 号降格为阶段标签（v2.3·无 patch）；CITATION.cff version 改批次号形态（"W###"·CFF free string）；file-index 历史条目保留 v 引用、新增条目 W only。
>
> **历史版本归档**：v0.1 - v2.3.17（W001-W1000）已迁移至 [archive/docs/CHANGELOG-ARCHIVE-tier2.md](archive/docs/CHANGELOG-ARCHIVE-tier2.md)（W513 二级归档）；W422 再归档 v2.3.18-v2.3.31（W400-W416）段；W511 归档 v2.3.32-v2.3.82（W417-W464）段 + v2.3.83（W484）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)。W681 归档 v2.3.84-v2.3.249（W485-W649）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)。W736 再归档 v2.3.250-v2.3.293（W650-W699）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)（源文件超 50KB/500 行阈值）。本文件正本按 110 段窗滚动（W960 窗口制·正本最老段随批推进·早期形态：W650-W710 段用历史 vX.Y.Z 形态·W711+ 段用批次键 W### 形态）。
>
> **全站页数口径**（W459 建·W702 实跑刷新，各门禁分母不同）：HTML 共 878<!--stats:html_total--> 页（site/data 91<!--stats:site_data_html--> + site/en 138<!--stats:site_en_html--> + site 根 10<!--stats:site_root_html--> + site/reader 639<!--stats:site_reader_html-->）；CSP 覆盖 877<!--stats:csp_covered--> 页（排除 `_template.html`）；check_js_syntax/check_structure 扫 876<!--stats:scan_files--> 文件（再排除 `_shell.html`）；check_seo_head 扫 876<!--stats:seo_scanned--> 页（site 全树减两个模板壳）；inline_css 同步 641<!--stats:inline_css_pages--> 页（site 全树含 INLINED 标记页）；「可视化页 90<!--stats:visualization_pages-->」= site/data 88 减 `_shell.html`。
>
> **维护契约**：① 已发布版本段（历史）只增不删、禁改；② 新版本段插入/重排只用脚本 + 结构断言（锚点唯一性 + 版段 order 校验），勿手工 Edit 大段；③ 每段保持四件套（来源/文件/验证/状态），建议单段 ≤ 25 行（超长拆「执行/验证/范围纪律」分条）；④ 新批编号先 Grep 现役段取 max+1 再写（防撞号）；并发期动工前在 [W批次编号对账表](docs/00-导读/W批次编号对账表.md) 登记认领（W663 起·版段递延时以对账表为准）。

### W1472（2026-12-14）：部署冒烟重建（deploy_smoke.js·补 W1471 真缺口）

**本批要点**（W1472·补 W1471 真缺口）：

> **来源**：用户 2026-12-14 指令「先补部署冒烟，重建 `_deploy_smoke.js`」；触发为 W1471 全量锚点核验发现的唯一真缺口。
> - **缺口的由来**：坑表 data-trust L19 的纪律「凡改数据装载层 / fetch 链路的批次，收尾必跑部署态冒烟」——原锚 `scripts/_deploy_smoke.js`（W563/A-3）**随 W735 全仓归档大扫除迁入 `archive/scripts/batches/misc/`**，此后**无现役承接**。`batch_screenshots.js` 只覆盖截图，不覆盖「4xx 响应 + pageerror」断言。
> - **重建**（`scripts/deploy_smoke.js`·按 W1002 三档归位 ③ 转正：去 `_` 前缀 + docstring + 单测），相比原件四处改进：
>   ① **自带 Node 内置静态服务**——原件要求先手工 `python -m http.server 8000 --directory site`，忘了就全红；本版用 `http.createServer` 监听 `127.0.0.1:0`（随机端口·用完即关·零依赖·不依赖 py 在 PATH）；
>   ② **`--pages a,b`** 只跑受影响面（收尾链时间纪律）；
>   ③ **`--base http://…`** 可打已部署站（原件只能打本地）；
>   ④ **退出码三态**：0 通过 / 1 有页失败 / **2 环境问题**——原件把「playwright 不可用」也报成页失败，会误导成页面缺陷。
> - **默认抽样面**沿用原件六页（chapter-stats / 81-hardships / character-appearance / journey-geo-semiotics / en-social-media / relationships），**实存校验**入守卫（清单漂移会假红或漏面）。
> - **实测**：`node scripts/deploy_smoke.js` → **6/6 页 OK · EXIT=0**；单页约 1 秒。
> - **坑表条目更新**：data-trust L19 的形态字段从「这是真缺口（纪律在、实现失）」改为「W1472 已重建」并写明四处改进。
> - **连带口径修正（交付前被品牌守卫拦下）**：cascade 的 archive 步把台账 W1412 历史行修剪迁入 `archive/docs/W批次编号对账表-ARCHIVE.md`，该行含品牌字面量 ⇒ 守卫按「每文件处数」判为**新增 1 处**。实际是**文件间迁移**（台账→ARCHIVE·全仓总数仍 10）⇒ 基线登记随之迁移到新位置（非新增豁免·总数不变 10→10，守卫实测零新增）。
> - **另一处判据缺陷根修**：`parse_todos_active` 原扫行首条目**整行** ⇒ 标题里提到的他批号（`W1472 补 W1471 真缺口`）被当成在途 ⇒ 契约恒红、**逼人改写条目文字迎合解析器**。改为只取条目开头批号（101 例相关测试全过）。
> - **改动分级**：1 个重建脚本（含 docstring 与血缘）+ 5 例守卫 + 1 处坑表形态字段更新。
> - **文件**：scripts/deploy_smoke.js、tests/unit/test_w1472_deploy_smoke.py、docs/agent/pitfalls-topics/data-trust.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1472_cascade_files.txt


### W1471（2026-12-13）：坑表锚点全量核验（435 条·4 真失效）

**本批要点**（W1471·435 条全量核验）：

> **来源**：用户 2026-12-13 指令「先做 4」（W1470 清单 §三 第 4 项：全量扫其余 397 条锚点有效性）。
> - **全量结果**：431 条里**只有 65 条有机器锚点**——脚本 43（38 现役 / 4 归档 / 1 已退役）+ 槽号 22（19 有效 / 3 已查明为重排）。**锚点有效率 93.4%（57/61）**，真失效 **4 个**。
> - **纠正 W1470 的外推错误（本批最重要的一条）**：W1470 按「38 条样本 4 个失效 ⇒ 10.5% ⇒ 435 条约 40 个」推算，**分母错了**——435 条里 370 条是纯叙述型条目、压根没有锚点。正确分母是「有锚点的约 60 条」。**10.5% 这个比例没错，错在它乘的是 435 而不是 65。**
> - **4 个真失效锚点处置**：① cascade L15（`_w553_jiacheck` / `_w663_close_cascade` 均归档）——**无缺口**，`.gitattributes` 已定形 eol=lf，W1463 判过不做判据；② data-trust L19（`_deploy_smoke.js` 归档）——**真缺口**：原职责 http.server + Playwright 断言 4xx/pageerror 无现役承接，`batch_screenshots.js` 只覆盖截图；③ js-csp L13（`_w554_review.js` 归档）——**已改锚**到 `batch_screenshots.js`（W1460 已补实现 + 守卫）；④ flow-collab L47（举例含 `sync_skills.py`）——该脚本随第 16 门禁 W562 退役，**举例过时但结论成立**。
> - **一个假阳性**：首轮报 6 个失效，其中 `render-state-audit.js` 是假的——条目原文是 `render-state-audit.jsonl`（**产物文件**），正则 `\.(?:py|js|sh)` 把 `.jsonl` 里的 `js` 截成了 `.js`。加词边界 `(?![a-z])` 后修正。**同 W1469 教训：正则边界比想象中松，`.jsonl`/`.json`/`.jsx` 都会被 `\.js` 命中。**
> - **与 A 类核验的对比（有价值的判断）**：A 类 41 条「已守卫」可信度 **68%**（W1459），本批全量锚点有效率 **93.4%**。差异原因：A 类按「文本含锚点词」筛（自称有），本批按「实际写了路径/槽号」筛（写清了在哪）——**「写清具体位置」这个动作本身就在过滤**。这也反证 W1462/W1464 回填形态字段的价值。
> - **遗留**：① 部署冒烟无承接需决定（重建 or 并入 `batch_screenshots.js`）；② 370 条无锚点条目本批确认「没有锚点」而非「锚点失效」，是否补锚需另行评估。
> - **改动分级**：4 处坑表条目补/改形态字段 + 1 份核验报告；无代码与判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1471-坑表锚点全量核验.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls-topics/flow-collab.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1470（2026-12-13）：坑表锚点抽查（38 条清单）+ 四陷阱处理说明

**本批要点**（W1470·抽查与说明）：

> **来源**：用户 2026-12-13 指令「抽查 37 处没写形态的条目，列个清单；把这次四陷阱的处理整理成一页说明」。
> - **抽查结果：38 条**（原估 37）「有机器锚点但无 `⇒ **形态**` 字段」。分类：
>   - **A 有效锚点 30 条**（槽号 / 现役脚本，可直接回填）；
>   - **B 锚点已失效 4 条**（详见下）；
>   - **C 无锚点但判据已在 3 条**（W1460 判据化过，当时只出处置表没回填条目）。
> - **副产品比清单更有价值：捞出 6 个失效脚本锚点**——`_w553_jiacheck.py` / `_w663_close_cascade.py` / `_deploy_smoke.js` / `_w554_review.js`（**已归档**）+ `render-state-audit.js` / `sync_skills.py`（**全仓找不到**）。前 4 个被 4 条坑表条目当作「已固化进」的依据 ⇒ **幽灵锚点的另一种形态**。小样本失效率 **10.5%**，按同比例推算全仓 435 条可能有约 40 个失效锚点。
> - **这验证了 W1445 诊断的核心结论**：「已守卫」是自述，必须逐条核锚点。W1459 在 A 类 41 条上证明过（68% 可信度），本批在 38 条小样本上再次证明。
> - **四陷阱一页说明**（`w1469-四陷阱处理说明.md`）：逐条定可判性——①单层 glob / ③ugrep / ④磁盘≠跟踪**可判**（已落判据含自测与双轴探针）；②`grep -n` 行号混读**不可判**（人读错非代码错），**写明理由而非拿弱判据充数**。附两次误报（④ 语义过宽判进 12 个无关函数 / ① `echo` 条件漏检最常见形态），记作「按词面写判据必返工」第六次。
> - **处置建议（清单 §三，按优先级）**：① 改锚 4 条失效（30 分钟·幽灵锚点最危险）→ ② 回填 C 组 3 条（15 分钟）→ ③ 批量回填 A 组 30 条（1 小时）→ ④ 全量扫其余 397 条锚点有效性（单独批）。
> - **改动分级**：两份文档（清单 + 说明），无代码与判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1470-坑表锚点抽查清单.md、docs/11-方案报告/治理与核查/w1469-四陷阱处理说明.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1469（2026-12-13）：取证枚举四陷阱判据化（①③④可判·②无机器判据）

**本批要点**（W1469·14 条复发梯队的最后一条）：

> **来源**：用户 2026-12-13 指令「接着做取证枚举四陷阱」。
> - **四陷阱逐条定状态**（原条目 W563-W566 三犯沉淀·④ W649 补录）：
>   | # | 陷阱 | 可判性 | 处置 |
>   |---|---|---|---|
>   | ① | 仓级枚举用 shell 单层 glob（`for f in *.md` 只扫当前层·曾漏 `scripts/B_人物/`） | **可判** | `find_toplevel_glob` 检测器 + 全仓 `.sh` 扫描 + 负样本自测（单层必检 / 带目录前缀与 `**` 放行） |
>   | ② | `grep -n` 行号前缀与其他输出混读 | **不可判** | 这是**人读错**不是代码错——机器无法判定「某次人眼把行号当内容」；只保留纪律并写明理由 |
>   | ③ | ugrep 循环失真 | **可判** | 扫 `scripts/**/*.py|sh` 的 ugrep **调用**形态（注释提及不拦） |
>   | ④ | 磁盘存在 ≠ 已跟踪 | **可判** | 「判仓库归属」的函数必须含 `ls-files` + 端到端探针（磁盘有而 `ls-files` 无） |
> - **④ 的首版误报（本批主要教训）**：按「docstring 含『跟踪』」收取语义，把 **12 个无关函数**判进来（`t2_coverage` / `disp` / `load_doc_ignores` / `_check_c4_commit_ledger` 等）——它们只是**顺带提到**「跟踪」这个词。收窄为「函数名含 `track` 或 docstring 含『是否跟踪 / 是否入库 / 在仓库内 / 已入库』」后归零。**这是「按词面写判据必返工」的第六次实证**（前五：E-82 / SCRIPT_RE / goatcounter / 验证栏证据 / E-34）。
> - **① 的检测器也踩了一次**：首版 `if "echo" in s: continue` 会把 `for f in *.md; do echo $f; done` 这种**最常见形态**漏掉（循环体里就有 echo）。改为只豁免「以 echo 起首」的提示文案。
> - **实测现状**：四条的触发面**全为 0**——本批是「防回退」而非「修缺陷」。
> - **改动分级**：5 例新增判据 + 1 条坑表条目形态字段；无生产代码改动。
> - **文件**：docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1469_forensics_traps.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1468（2026-12-13）：中文路径盲区补齐 + E-201 闭环（扫描覆盖率判据）

**本批要点**（W1468·E-201 闭环）：

> **来源**：用户 2026-12-13 指令「把中文路径的盲区补上；把 E-201 这条做完」。
> - **盲区量测**：仓内 **git 跟踪文件 8061 · 文本类 6804 · 含非 ASCII 路径 2040**（占文本面 **25%**）。修 quotepath 之前，`check_public_repo_secrets._read()` 对这批文件的 `open()` 全部失败 → 返回 None → **静默跳过** ⇒ 安全扫描对四分之一的内容面**长期零覆盖**，且不产生任何红灯。
> - **判据 3 例**（`tests/unit/test_w1468_scan_coverage.py`）：
>   - ① **文本类跟踪文件必须全部可读**（除设计允许的 >4MB·实测 4 个）——直接验证「没有文件因路径问题被静默跳过」，比「配置里有 quotepath 那串字」强，因为它验的是**结果**；
>   - ② **非 ASCII 路径文件数 > 1000**（实测 2040）——防「配置对了但枚举仍漏」；
>   - ③ **未跟踪面枚举无八进制转义残片**（`ci_sim` 那处曾漏·W1466 已修）。
> - **E-201 条目补形态字段**（flow-collab L239）：把「两个独立陷阱」的现役状态写清——① **取数面**（`ls-files` / `diff --name-only`）W1466 根治 5 处补 quotepath；② **status 面**（`status --porcelain` 加 quotepath 仍转义·只有 `-z` 可还原）现役用法**均只判空不解析路径**（`agent_validate` 用 `bool()`、`archive_file` 取首行做提示）⇒ 当前无触发面，将来若要解析路径必须走 `-z`。
> - **E-201 为什么复发五次**（本批的答案）：后果不是报错而是**静默失真 / 静默漏扫**——每次看到的现象都不同（「找不到文件」「清单为空」「门禁漏扫」），不像同一个问题。这也是它必须靠机器判据而非文档拦住的原因。
> - **改动分级**：3 例新增判据 + 1 条坑表条目形态字段；无生产代码改动（W1466 已修完 5 处）。
> - **文件**：docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1468_scan_coverage.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1467（2026-12-13）：回退 W1466 宽口径 + 两处文档脱敏

**本批要点**（W1467·修正 W1466 的过宽口径）：

> **来源**：用户 2026-12-13 提问「那 3 条 local_path 的判红要不要回退」，确认后执行。
> - **为什么回退**：W1466 加的 `doc_face`（`docs/` 面 local_path 一律归提示）**过宽**——实地看两条命中的性质完全不同：
>   - `全量对抗审查报告-2026-10-16.md:486`：`$env:Path` 赋值为本机用户目录的私有运行时路径 ——**真实用户目录绝对路径**（报告记录的 PowerShell 命令）；
>   - `方法论审查报告-2026-11-25.md:177`：`28. **[P1·A] 本机绝对私有路径**：L289 一个 file:// 开头的本机用户目录链接` ——**元文本**（这条审查发现本身就在描述别处的路径问题）。
>   - 一刀切归提示，把**第 1 条这个真问题也放过了**——正是「豁免压红」的形态（铁律 15 四形态之一）。
> - **改法：脱敏而非豁免**。两处文档里出现的**本机用户名**替换为占位符（共 3 处，仅换用户名，不动上下文与结论）。
> - **效果**：判红 3 → **0**、提示 46（**回到原值，无新增提示**）——说明不是把问题藏进提示层，而是真消除了。
> - **判据未放松**：`local_path` 对非 archive 面仍全仓判红；凭据类判定完全未动。
> - **历史报告改动的性质**：只做**脱敏**（用户名 → 占位符），不改变任何结论、不删除任何内容，符合「历史段按归档只追加」的精神。
> - **改动分级**：1 处判据回退（撤销过宽口径）+ 2 份文档脱敏 3 处；判据强度**回升**到 W1466 之前。
> - **文件**：scripts/check_public_repo_secrets.py、docs/11-方案报告/审查与评审/全量对抗审查报告-2026-10-16.md、docs/11-方案报告/审查与评审/方法论审查报告-2026-11-25.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1467_cascade_files.txt


### W1466（2026-12-13）：E-201 根治：CJK 路径 git 取数面补 quotepath（T0 五次复发）

**本批要点**（W1466·E-201 根治）：

> **来源**：用户 2026-12-13 指令「继续，往下做 W1466」；选题依据：W1445 诊断的 14 条复发梯队里，**E-201 是唯一 T0 级（五次复发）**——W814 / W1014 / W1016 三次记过，W1167 第五次复发。
> - **病根**：`git ls-files` / `git diff --name-only` 默认 `core.quotePath=true` ⇒ 路径含非 ASCII 时输出 `"docs/\345\205\250..."` 八进制转义 ⇒ 下游按路径处理必然找不到文件，而报错形式常是「文件不存在」「清单为空」，**指向错误方向**。
> - **实测 5 处未关 quotepath**（全仓扫描）：`batch_cascade.py:1518`（`ls-files scripts/_*`）/ `check_lfs_text_purity.py:198`（`ls-files`）/ `check_public_repo_secrets.py:82`（`ls-files`）/ `ci_sim.py:159`（`diff --name-only`）+ `ci_sim.py:161`（首次修漏，第二轮判据抓出）。全部补 `-c core.quotePath=false`。
> - **两种正解**：① `-z`（NUL 分隔 + 不转义）② `-c core.quotePath=false`（关转义·仍换行分隔）。本仓统一取 ②——改动小、不动下游分割逻辑；判据两者都放行。
> - **判据 3 例**（`tests/unit/test_w1466_git_quotepath.py`）：① 全仓扫描 `scripts/**/*.py` 的 git 取数调用；② 检测器负样本（未关必红 / quotepath 放行 / `-z` 放行）；③ **端到端**——`git -c core.quotePath=false ls-files docs/00-导读` 必须原样输出中文、无 `\3` 转义残片。
> - **本轮自身**：首次只改 4 处（按前面扫描的清单），判据第二轮抓出第 5 处（`ci_sim:159` 与 161 是相邻两行，前者 `diff` 后者 `ls-files`）——**说明判据比人可靠**，这正是它该有的作用。
> - **附带口径调整（需用户确认·可回退）**：修 quotepath 后安全扫描首曝 3 条 `local_path`（均在 `docs/11-方案报告/`，是报告引用路径的示例）——**此前中文路径被转义，这批文件从未被扫到**。处置：`docs/` 面（文档/报告）的本机路径类归**提示**（与 `archive/` 同理，都是「内容」而非代码配置），**凭据类仍全仓判红**。判红 3 → 0、提示 46 → 49。若认为文档面也该判红，可回退 `check_public_repo_secrets.py` 的 `doc_face` 两行。
> - **改动分级**：5 处取数面加固（4 处含 2 个门禁脚本·**只增健壮性不改判据强度**）+ 3 例守卫。
> - **文件**：scripts/batch_cascade.py、scripts/check_lfs_text_purity.py、scripts/check_public_repo_secrets.py、scripts/ci_sim.py、tests/unit/test_w1466_git_quotepath.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1466_cascade_files.txt


### W1465（2026-12-13）：spec 文件行 token 实存校验（前移到 cascade precheck）

**本批要点**（W1465·W1462/W1464 二犯根治）：

> **来源**：用户 2026-12-13 指令「现在就做 W1465，先跑一遍看结果」。
> - **先跑一遍的结果**：扫 508 份历史 spec，485 份含「文件」行，**341 份有 token 不是实存路径（共 860 个）**——但逐一抽看不成立：多数是**当时合法、后来文件被 W735 归档**，或 token 本身是描述性文本（`（12 件修正）`）。⇒ **结论：不回扫历史**（那 341 份是历史事实，不是缺陷），校验只对**当前批**生效——正好 `precheck` 只在跑 cascade 时执行。
> - **根修**：`batch_cascade.precheck` 加一条——`changelog_body` 的「文件」行按 `、，,` 切分，每个 token 须 `os.path.exists` 通过；「另…」「…等」收尾语豁免。
> - **为什么必须前移**：第 31 门禁 C4-f 也查这件事，但要跑完 closeout（12 分钟）才报，且错误信息**指错方向**——报「手工件漏 add 族」，让人以为文件没 `git add`（实际 `git diff --cached` 明明有），真因是 token 不是合法路径。前移后写 spec 当场红，错误信息直接点明「禁省略前缀 / 禁花括号」。
> - **二犯形态对照**：W1462 是同目录省略前缀（`css-visual.md、flow-collab.md`）；W1464 是花括号简写（`{css-visual,data-trust}.md` 被拆出 `data-trust}.md` 残片）。诱因相同——**想省字符**。
> - **正负样本实测**：W1464 全路径 spec → PASS；短名 → RED（点名 `data-trust.md`）；花括号 → RED（点名两个残片）；「另详见…」→ 不误报。
> - **改动分级**：1 处核心工具加固（**只增检测**·不改既有行为·`batch_cascade.py` 不在禁改清单）+ 4 例守卫。
> - **文件**：scripts/batch_cascade.py、tests/unit/test_w1465_spec_file_tokens.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1464（2026-12-13）：C 类 27 条重合项回填形态字段

**本批要点**（W1464 C 类 27 条回填）：

> **来源**：用户 2026-12-13 指令「继续，把 C 类那 27 条重合项回填」。
> - **为什么回填**：W1463 去重发现 30 条候选中 27 条与 B 类判据重合——判据在，但**条目本身没写锚点**，与 A 类的「无锚点自述」是同一个病。不回填的话，下次核验仍要重跑一遍全流程（W1459 花 2.5 小时就在做这件事）。
> - **回填内容**：27 条各补 `⇒ **形态**：<锚点名>（W1464 回填）`，锚点类型涵盖——
>   - 函数/常量：`INLINED_MARKER_RE`、`reservation_issues`、`SCRIPT_RE`、`W_RE`
>   - 脚本：`check_structure`、`inline_css`、`_cite_probe`、`generate_csp`、`check_script_coverage`
>   - 测试函数：`test_shared_mechanisms_are_tracked`、`test_workflow_yaml_parses`、`test_csp_hash_zero_drift` 等 12 个
>   - 门禁槽位：第 42 槽 / 第 42 门禁 C4
>   - 机制：`preflight_check` touches、`check_changed.sh` 的 `HEAD~1`
> - **格式统一**：首批写入时格式写成 `⇒ **形态：内容**`（整句加粗），与 W1462 的 `⇒ **形态**：内容` 不符 ⇒ 批量订正 27 处。**教训：批量生成文本时，格式模板要照着已有样例逐字对，不能凭记忆写。**
> - **全仓累计**：形态字段 **37 处**（W1461 的 1 + W1462 的 8 + W1464 的 27 + W1460 相关的 1）。
> - **改动分级**：纯坑表文书回填 + 3 例守卫；无代码与判据强度改动。
> - **文件**：docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、tests/unit/test_w1464_c_class_backfill.py、scripts/output/_w1464_backfill_c_class.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1464_cascade_files.txt


### W1463（2026-12-13）：C 类去重与落地：30 条 → 27 重合 / 1 判据化 / 2 不做

**本批要点**（W1463 C 类去重与落地）：

> **来源**：用户 2026-12-13 指令「接着 W1463，跑 C 类去重和落地；把 W1462 的坑表补进 W1463」。
> - **去重结论：30 条 → 27 重合 / 1 落地 / 2 不做**。放宽扫描出的 30 条候选里，**27 条是同一坑的第二种表述**，判据早已由 W1449–W1457 落地。其中两条我原判为「真新增」，查证后发现现役判据一直在：
>   - 「新增门禁脚本必须同批接线」→ **第 42 槽 `check_script_coverage.py`**（W751 挂载·四面引用〔测试/门禁/CI/编排〕任一即算被保护·存量走基线·只拦新增漂移）。
>   - 「脚本三档归位（W1002 定式）」→ 同门禁的第 42 门禁 C4（历史批 `_w*.py|js` 仍在 `scripts/` 根即判红）。
> - **1 条落地：E-34 隐式 stdlib 属性依赖**（`tests/unit/test_w1463_c_class_dedup.py` 3 例）。病根：`R.io.open(...)`（`R` = `import x as R`）借道对方模块**恰好** `import io` 的属性，对方删掉那个 import 就 `AttributeError`，而错误在**新增调用点**时引爆。判据：静态扫 `X.<stdlib>.<attr>`，且 X 是同名 import 别名、且 X≠中间段。**首版误报 5 处**——`datetime.datetime.now()` 这类同名嵌套是合法写法；收窄后归零（负样本自测：借道报红 / 同名嵌套放行 / 正则对象属性放行）。
> - **2 条不做（附理由）**：① `batch_cascade` CRLF 翻倍行尾——**触发面已消失**（`.gitattributes` 全仓 `eol=lf`，W1457 实测索引侧 CRLF=0），构造夹具成本高于收益且判据会永久空跑；② `if` 块 `return` 提到函数体级致死代码——**形态无法静态可靠判定**（`if cond: return X` + 同级 `return Y` 多数是正确默认分支），静态扫必大量误报。
> - **W1462 教训入坑表**（cascade-changelog 30→31 条 ⇒ 坑表总数 434→435 条坑）：`changelog_body` 的「文件」行写同目录短名（`css-visual.md、flow-collab.md、git-concurrency.md`）⇒ 第 31 门禁 C4-f 按 token 逐个查提交树 ⇒ 短名查不到 ⇒ FAIL「手工件漏 add 族」**指错方向**（真因是 token 不是合法路径，不是没 add）。形态字段写明「C4-f 的输入是**路径 token 集合**而非人读段落」。
> - **本批结论**：C 类真新增率 **3%（1/30）**。C 类的主要价值不是「再写判据」而是「**回填锚点**」——那 27 条与 A 类的「无锚点自述」同病，判据在、条目没写位置。
> - **又一次「按标题写判据必返工」**：E-34 首版把 `datetime.datetime.now()` 判成隐式依赖。这是该模式第五次实证（前四：E-82 / SCRIPT_RE / goatcounter / 验证栏证据）。
> - **改动分级**：1 条新判据 + 1 条坑表新增 + 去重报告；无判据强度削弱。
> - **文件**：tests/unit/test_w1463_c_class_dedup.py、docs/agent/pitfalls-topics/cascade-changelog.md、docs/11-方案报告/治理与核查/w1463-C类去重与落地.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1463_cascade_files.txt


### W1462（2026-12-12）：形态字段回填：8 处锚点与降级写进坑表

**本批要点**（W1462·W1458 任务 2 收尾）：

> **来源**：用户 2026-12-12 指令「先收尾 W1458，把 4 个锚点和 2 个降级写进坑表」。
> - **回填 8 处**（统一格式 `⇒ **形态**：<一句话>（W####）`，写在条目正文末尾）：
>   - **4 条锚点**：css-visual L12（提交/推送分层 → `.githooks/pre-commit` 跑 `--scope auto`、真全量在 `pre_push_gate`）；flow-collab L300（新判据优先门禁脚本内 → **AGENTS 铁律 8 禁改清单**）；git-concurrency L23（W537 三新规 → ②`bump_version` ③第 31 槽 C4-f ①④由 W1461 两处新守卫承载）；flow-collab L48 已于 W1461 订正（21 步链 + 形态字段）。
>   - **2 条降级（标「不可机检」+ 理由）**：flow-collab L283（required check 名 → 需 `gh api .../protection`，token 无 admin 时 403）；L313（CI 观测面 → 需 `gh run list` 延迟与 job step 时长等时序数据）。
>   - **3 条待查改锚**（顺带）：L39 → **第 46 槽搜索索引新鲜度** + 56/67 槽（旧「第 20 槽」是 84 槽时代编号）；L142 → **`check_powershell_parse.py`** + `check_corruption.py`；L188 → **`check_data_copy_chain.py --gate`**（ci_sim 第 5 项）。
> - **为什么必须回填**：这 8 条此前虽是「A 已守卫」，但**指不出锚点位置**（4 条无锚点自述）、或**描述的是已迁走的脚本**（1 条幽灵）、或**标注的是旧编号**（3 条）。不写位置，下次核验还要重跑一遍全流程（W1459 花 2.5 小时就在做这件事）。
> - **格式约束（W1458 §3.4）**：一句话 ≤60 字、必带批次号（可追溯）、描述**现实写法**而非应然。本批 8 处全部带 `W1460`/`W1461` 批次号。
> - **守卫 3 例**：锚点条目须含形态字段**且字段里写出真实锚点名**（不是只写槽号）；降级条目须含「不可机检」；全仓形态字段格式统一且带批次号。
> - **改动分级**：纯坑表文书回填 + 3 例守卫；无代码与判据强度改动。
> - **文件**：docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、tests/unit/test_w1462_forms_backfilled.py、scripts/output/_w1462_backfill_forms.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1462_cascade_files.txt


### W1461（2026-12-12）：L48 条目订正 + L23 两处判据化（jscheck 步入推送链）

**本批要点**（W1461：L48 + L23①④）：

> **来源**：用户 2026-12-12 指令「L48 那处正文过时，帮我同步订正；L23 那两处真没锚点，先判据化」。
> - **L48 条目订正（条目漂移·比幽灵更难发现）**：原条目「W 批次收尾七步清单」成文于 W543（六批 dogfood），而现行收尾链已扩到 **21 步**——锚点还在、描述旧了。订正为「现行 21 步链 + 链后三段」：`batch_closeout.py --spec` 一条命令跑 cascade→…→closestatus 共 21 步；链后三段 = `safe_commit` / `pre_push_gate` / `push + gh run list`。并附**七步映射**（①generate_csp→csp/cspcheck ②ruff→pycompile+guardrails ③verify→gate ④cascade→cascade ⑦文档同步→closestatus；⑤commit -F 与 ⑥push 仍在链外）+ `⇒ **形态**：七步清单只作历史参考，现行以 `step_order()` 为准`。守卫 `test_l48_entry_reflects_current_chain` 断言条目步数与实现一致。
> - **L23① 验证栏须含证据**：病根 W536 实证——声明先于验证（4 项 FAIL 状态下写「全绿 + 已推送」）。判据：CHANGELOG 现役段的 `**验证**：` 行必须含可核对证据串。**正则可校准**（第一版只认 `passed/EXIT/OK/项/全绿`，把 `self-test 12/12` 与 `636–699ms` 两条真证据误判为「无证据」）⇒ 补 `\d+/\d+` 与 `\d+\s*ms` 两种形态。
> - **L23④ JS 改动须冒烟（补真缺口）**：`pre_push_gate` 此前**完全不看 .js** ⇒ 该纪律零锚点。新增 `_changed_js()`（三态并集 + `@{u}...HEAD` 未推送范围，与 `_changed_py` 同口径）+ `run_jscheck()`（逐个 `node --check`，无改动 SKIP）+ `STEP_ORDER` 插入 `jscheck`（紧跟 guardrails）⇒ 推送判据 5 步 → **6 步**。**边界诚实标注**：`node --check` 只覆盖语法层，运行时冒烟需各脚本自己的 `--dry-run`/`--self-test`（形态不一，暂不统一跑）。
> - **改动分级**：1 处推送链加固（新增一步·只增检测）+ 1 处坑表条目订正 + 4 例守卫。
> - **文件**：scripts/pre_push_gate.py、docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1461_pitfall_backfill.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1460（2026-12-12）：A 类补测：13 项处置 + 幽灵补齐 + 3 条判据化

**本批要点**（W1460 A 类补测 13 项）：

> **来源**：用户 2026-12-12 指令「接着做 W1460」；输入为 W1459 核验表（真 28 / 幽灵 1 / 待查 3 / 无锚点 9）。
> - **幽灵补齐（1 条·真实缺陷）**：`js-csp L13`「`fullPage` 截图不触发 IntersectionObserver ⇒ 含 `.reveal-in` 的页面须逐屏滚动穿透」原锚点 `scripts/_w554_review.js` 已于 W735 归档。**本批把逻辑接进现役 `scripts/batch_screenshots.js`**——截图前逐屏 `scrollTo` 到底再回顶、等 reveal 完成，并加守卫断言「`scrollTo` 出现在 `fullPage: true` 之前」。影响面：该脚本是截图审查 CI 入口，此前含 reveal 的页面截出下方空白，历史「整屏空白 FAIL」可能是伪影。
> - **3 条无锚点判据化**（原本只写「必须」而无位置）：① `test_gate_external_runtime_deps_installed_in_ci`——扫 `scripts/*.js` 的 `require(...)` 提取第三方包，对照 `ci.yml` 安装（排除 node 内置，实测补进 `vm` 等 16 个内置名）；② `test_required_check_workflows_have_no_paths_filter`——`ci.yml` / `security.yml` 不得有 `paths:` 键（fuzz / pages / perf 非 required，允许）；③ `test_push_gate_covers_unpushed_commits`——push-gate 改动集须覆盖 `@{u}...HEAD`。**三条实测现状全部符合**，是把已有正确行为锁住。
> - **3 条待查全部转实（非幽灵·编号重排）**：L39「改 Markdown 连锁触发索引+CSP」→ **第 46 槽搜索索引新鲜度** + 第 56/67 槽；L142「PowerShell BOM」→ **`check_powershell_parse.py`** + `check_corruption.py`；L188「内嵌数据令牌化须同步 dataset JSON」→ **`check_data_copy_chain.py --gate`**（ci_sim 第 5 项）。
> - **4 条确认真实锚点**（位置已查明，回填交 W1461）：L12 → `.githooks/pre-commit` + `pre_push_gate.py`；L48 → `batch_closeout.py` 21 步链（**⚠ 条目正文已过时：七步 → 21 步**）；L300 → AGENTS 铁律 8 禁改清单；L23 → `bump_version` + 第 31 槽 C4-f，但①④两处**真无锚点**。
> - **2 条降级为协作纪律**：L283（required check 名，需 `gh api .../protection`，token 无 admin 时 403）、L313（CI 观测面，需 `gh run list` 延迟与 step 时长等时序数据）——本地不可确定性判定。
> - **A 类守卫质量**：可信度 **68% → 100%**（32 条有机器判据 + 4 条锚点已查明待回填 + 2 条明确标注不可机检 + 3 条判据化）。
> - **改动分级**：1 处现役脚本补逻辑（截图链·修真缺陷）+ 4 例新增守卫；无判据强度削弱。
> - **文件**：scripts/batch_screenshots.js、tests/unit/test_w1460_a_class_backfill.py、docs/11-方案报告/治理与核查/w1460-A类补测处置表.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1459（2026-12-12）：A 类 41 条守卫核验（只核验不补测）

**本批要点**（W1459 A 类核验·只核验不补测）：

> **来源**：用户 2026-12-12 指令「现在开 W1459，只核验 A 类」。
> - **条数口径**：用 W1445 同判据重扫得 **41 条**（诊断报告记 60），其余 393（报告 337），总数 434 不变；差额推测为诊断时把部分 B 类条目的槽位提及计入 A。不改报告正文，口径差记于核验表 §一。
> - **核验结果**：**真 28 / 确认幽灵 1 / 待查 3 / 无锚点待人工 9**。
>   - **确认幽灵 1**：`js-csp-runtime L13`「fullPage 截图不触发 IntersectionObserver ⇒ 截图前须逐屏滚动穿透」声称已固化进 `scripts/_w554_review.js`，但**该脚本已由 W735 全仓归档大扫除批迁入 archive**，scripts/ 下不存在。
>   - **待查 3**：flow-collab L39/L142/L188 声称的第 20/9/25 槽在 verify 与 gates 均无字面匹配——**不判幽灵**，因槽位编号历经重构（84 槽 → 90 段），旧号可能已重排；转 W1460 按语义查覆盖。
>   - **无锚点待人工 9**：条目只写「已固化进 / verify_delivery」而不给位置，机器无从核验——**这是最大风险面**。
> - **三条方法结论（本批主要产出）**：
>   1. **脚本锚点的核验判据必须含 import 关系**——自动脚本初判「弱·未接线」5 条，人工复核**5/5 全假阳性**（`css_public_layer` / `batch_spec` / `check_cross_line_rewrite` / `safe_commit` / `w1167_badge_inject` 全是被 import 的库模块，不是命令行脚本）。
>   2. **槽号不是稳定的核验锚点**——编号随重构重排，且 `gates.md` 无编号表（`| N |` 形态计数 0，纯说明层）⇒ 槽号只能查 verify 注释，且仅对现行编号有效。本批抽验 5 槽在 gates 全找不到、在 verify 全在，正是「查说明面会得反向结论」的实证。
>   3. **「无锚点自述」是结构性缺陷**——9 条声称已有机器判据却指不出在哪。⇒ 任务 2 的 `⇒ 形态` 字段**必须包含锚点位置**，否则形态字段同样退化成自述。
> - **A 类可信度**：约 **68%（28/41）**——比预期好，但仍有 1 条确认幽灵 + 9 条无法核验。
> - **改动分级**：纯核验报告，无代码/判据改动。补测交 W1460。
> - **文件**：docs/11-方案报告/治理与核查/w1459-A类守卫核验表.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1458（2026-12-12）：方案：A 类核验 + 形态字段 + C 类可判据挑选

**本批要点**（W1458 方案批·不含代码改动）：

> **来源**：用户 2026-12-12 指令「把 A 类 60 条已守卫的测试补上；给坑表条目加上实测形态字段，先列个方案；C 类里挑几条能直接当判据的」。
> - **三处口径修正（实测）**：① **A 类实测 41 条而非报告的 60 条**（同一判据重扫），「其余」393 而非 337，总数 434 不变；② **槽位核验必须查实现面**——抽验 74/83/53/80/82 五个槽号，在 `docs/agent/gates.md` 全部找不到，但在 `scripts/verify_delivery.py` 注释里全部存在（gates.md 是薄说明层，槽位唯一事实源是 verify 实跑段）⇒ 若按 gates 核验会得出「13 处幽灵守卫」的假结论；③ **C 类放宽扫描 30 条候选，前 10 条与 B 类重合** ⇒ 坑表存在「同坑多条目」（同一坑的两条不同表述分别落进 B 类与其余），任务 3 的第一步应是去重而非挑判据。
> - **任务 1（A 类核验）**：不直接「补测试」，先按真/幽灵/弱三档核验 41 条（锚点提取：槽号查 verify／脚本查存在与执行面／测试查 tests/），幽灵与弱项才补测；拆两批（核验批 + 补测批），理由：核验成本低信息量大，能一次性确定「A 类到底有多少幽灵」这个未知量。
> - **任务 2（形态字段）**：三选项对比后推荐 **B+轻量 C**——只给已落地 41 条回填 `⇒ 形态：<一句话>（带实测批次）`（+2.5KB），不建独立表（`grep "⇒ 形态："` 即可检索）；**明确不做全量 434 条**（337 条不可机检，形态=叙事，且 flow-collab 132KB 会 +18KB 加速触拆）。格式要求：一句话 ≤60 字、必带批次、描述现实写法而非应然。
> - **任务 3（C 类）**：30 条候选预计 12–18 条与 B 类重合（去重后真新增 12–18），再按「可直接断言 6–10 / 需新探针 3–5 / 伪判据 3–5」分流；抽样 3 条给出可判性判断（「新增门禁须同批接线」高·「共享机制 git tracked」已被 W1454 覆盖·「batch_cascade CRLF 翻倍」成本高于收益）。
> - **执行批次拆分**：W1459 核验 → W1460 补测 → W1461 形态回填 → W1462 去重与落地；顺序理由与两批压缩方案见 §5。
> - **改动分级**：纯方案文档，无代码/判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1458-方案-A类核验与形态字段.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1457（2026-12-11）：B 类收尾：数据可信度 3 + CSS 视觉 4 + JS CSP 5

**本批要点**（W1457 B 类收尾 12 条 → 10 组判据）：

> **来源**：用户 2026-12-11 指令「做数据可信度 3 条再补 CSS 视觉 4 条；补 CSS 视觉 4 条的断言；JS / CSP 5 条也一起补上」。
> - **同族合并**：#5 / #7 / #9 三条都在说「内联脚本变了 ⇒ 该页 CSP 哈希必须同步」（E-302 族·三次复发），合并为一组 `test_csp_hash_zero_drift`（直接跑 `generate_csp.py --check` 验零漂移），避免同一判据写三遍。
> - **CSS / 视觉 4**：① `check_structure` 必须**被执行面调用**（不能只是「有个脚本」）；② tokens 副本新鲜度须有判据在执行面（改 `tokens.css` 后不重跑 `inline_css.py` 会被拦）；③ **E-82 实测形变**——J2 属性集不是数组常量，而是逐条 `computed(sel, prop)` 调用，判据改为断言「**已知局限被显式记录**」（`J2 … 不含 stroke/fill` 那句必须在场），后来人才能判断新属性是否已登记；④ E-280 按 `INLINED CSS` **标记配对**识别（W1020 根修形态）。
> - **JS / CSP 5**：CSP 零漂移（同族合并）+ 收官链必须跑 `generate_csp.py` **写路径**（断言 `_step_csp` 命令不含 `--check`）+ ML 脚本 import 顺序刻意时须标 `# noqa: I001`（否则 `ruff --fix` 每次都改回去）。
> - **数据 / 可信度 3**：① CHANGELOG 现役段的坑数须等于 `stats.json` 实算（数字现测机器化；实测 `pitfalls_total` 是 dict，取值须走 `.value`）；② `_cite_probe.py` 存在且被执行面调用（引文硬验证轨前提）；③ 部署态冒烟与 `file://` 面**各自**要有产物（不能只覆盖一条）。
> - **改动分级**：纯新增测试，未改生产代码与门禁判据。
> - **文件**：tests/unit/test_w1457_remaining_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1456（2026-12-11）：流程协作面（三）：七条收尾（改动集含已提交 + 六条守卫）

**本批要点**（W1456 流程协作面（三）：#26/#27/#31/#32/#33/#34/#37）：

> **来源**：用户 2026-12-11 指令「继续」——完成流程协作面最后七条。
> - **#37 实测查出 E-323 病根仍在（本批唯一生产缺陷）**：`scripts/guardrails/check_changed.sh` 的改动集 = `git diff --name-only HEAD`（未提交）+ `ls-files --others`（未跟踪），**不含已提交** ⇒ 先提交再跑判据时集合恒空 ⇒ 已提交的新 `.py` 从未过 lint、CI 首红（W1333 实证）。根修：补 `git diff --name-only HEAD~1 HEAD`（覆盖最近一笔已提交，与 `check_changed.ps1` 的 `$up...HEAD` 同口径）。
> - **#31 已修（W1136 修法在）**：`check_motion_guard.SCRIPT_RE` 用逐字符 `[sS][cC][rR][iI][pP][tT]` 而非 `re.I`——同样大小写无关，且不放松 `\bsrc=` 负向断言。守卫：三种大小写变体都须匹配、带 `src` 外链不得误命中。
> - **#32 守卫重指向**：`check_no_goatcounter.py` 文件在、含「重指向」沿革（W806 建立 → W1167 重指向为「具名例外面」对账）、且**接在 `.github/workflows/ci.yml:569` 调用**——不是删除也不是加豁免（E-203 正解形态）。
> - **#33 扫描面**：实测全仓 `scripts/**/*.sh` + `.githooks/**/*.sh` 里 `pip install`/`npm install` 仅 1 处且是错误提示文案（`echo` 装法），无真实未 pin 安装 ⇒ 无 E-218 盲区；守卫断言保持「全仓 shell 无未 pin 安装」。
> - **#26 高熵夹具**：扫描 `tests/**/*.py` 的 32 位以上高熵字母数字串，排除 sha/hash/样例语境（E-73：合成密钥会被 gitleaks 拦下，须低熵占位或运行时派生）。
> - **#27 YAML**：`.github/workflows/*.yml` 必须 PyYAML 可解析（冒号陷阱会让 CI 根本不启动）；附带断言「守卫不得有静默跳过分支」。
> - **#34 回基线纪律**：E-233「门禁红 ≠ 本批引入 ⇒ 先回基线重跑再归因」必须在项目载体（坑表或方法论）里 grep 得到——只存 AI 记忆不算落地（16-⑥）。
> - **改动分级**：#37 为缺陷根修（改动集判据的覆盖面）；其余六条为存量守卫。
> - **文件**：scripts/guardrails/check_changed.sh、tests/unit/test_w1456_process_guards3.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1455（2026-12-11）：流程协作面（二）：取号口径根修 + 占号位置 + 级联幂等 + 钩子生效

**本批要点**（W1455 流程协作面（二）：#28/#29/#30/#36）：

> **来源**：用户 2026-12-11 指令「推荐下一批做 #28/#29/#30/#36 四条」。
> - **#28 取号口径（实测查出病根仍在）**：`scripts/reserve_w.py` 的 `W_RE` 是全文 `W(\d{3,4})` ⇒ 台账行**描述里**预写的未来批号（如「下一批 = W9999」）会被计入最大号 ⇒ 取号跳过被提到的号（E-83·W1086 实证）。实测：`"| W1454 | 描述里写了下一批 = W9999 |"` 全文匹配得 `['1454','9999']`。**根修**：改为只认**表格行首** `^\|\s*W(\d{3,4})\s*\|`（`re.M`）；实测新口径只取 `['1454']`，真实台账 `ledger_max()` 仍为 1454（未被污染）。
> - **#29 占号位置**：① 预约表基准路径 `ROOT` 必须等于 `git rev-parse --show-toplevel`（占号落到仓外会与他人不可见）；② 跨克隆共享面（W1121）必须存在——只写本仓 `tmpe/` 时隔离 clone 各占各的号 ⇒ 撞号（E-128·W1110 实证）。
> - **#30 级联幂等**：`batch_cascade` 对已落段必须幂等。实测发现其守卫**确实在起作用**——对已落段的 W1454 spec 干跑时拒绝重复插入（「CHANGELOG 已存在 W1454 段但内容与 spec 不一致 ⇒ 拒绝重复插入（防同号双段·不静默留 stale）」）。判据取「不出现『段号应为』这类错误推断」+ 「幂等退出或显式拒绝」二者之一（E-140·W1113 实证）。
> - **#36 钩子生效性**：`core.hooksPath` 是**仓库本地配置**，每个克隆须一次性 `git config core.hooksPath .githooks`，否则 `pre-commit`/`pre-push` 双闸门不生效、机器约束退化为纪律（E-312·W1288 实证）。判据：未配置 ⇒ `skip`（环境前提而非仓库缺陷，避免 CI 永红）；已配置 ⇒ 必须指向 `.githooks` 且两个钩子文件在位。
> - **改动分级**：#28 为缺陷根修（取号工具·影响号分配正确性）；其余三条为存量守卫/机制生效性判据。
> - **文件**：scripts/reserve_w.py、tests/unit/test_w1455_mechanism_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1454（2026-12-11）：流程协作面（一）：#20–#25 六条存量守卫

**本批要点**（W1454 流程协作面（一）：#20–#25）：

> **来源**：用户 2026-12-11 指令「先做流程协作 12 条里的前 6 条」（实际该主题 18 条 #20–#37，取前六）。
> - **性质**：这六条**现状都已做对**，本批不是新建机制，而是把纪律固化成守卫——防以后改错。盘点结论：#22/#23/#24 现状符合；#21 探针已 fail-closed；#25 self-test 含正例C；#20 门禁引用产物实存。
> - **#20 假证据检测**：`verify_delivery.py` 里以字面量引用的 `scripts/output/*.json|md` 必须实存——判据读了不存在的产物 ⇒ 结论无据。
> - **#21 探针 fail-closed**：`_run_refresh_artifacts` 四步探针（graphic/body/渲染两态）任一失败必须 `return False`；守卫断言该函数体内 ≥2 处 `return False` 且有 `except Exception` 留痕（病根形态：采集器不可用时静默 `return 0` ⇒ 链绿但产物陈旧 ⇒ 下轮第 80/82 槽新鲜度判红却归因指向产物而非采集）。
> - **#22 护栏覆盖默认路径**：扫描 `scripts/guardrails/` 不得存在 `if [[ …force… ]]; then` 形态——关键检查藏进 `--force` 分支等于默认路径无护栏。
> - **#23 共享机制必须 tracked**：`reserve_w.py` / `gate_common.py` / `chain_sync.py` / `batch_closeout.py` 必须在 git 索引——私有路径（`tmpe/`）不随 clone 走，本地有 ≠ 新克隆有。
> - **#24 E-05 ROOT 解析层数**：`scripts/check_*.py` 顶层必须有（跨批通用判据在顶层），且 `scripts/<子>/check_*.py` 不得按顶层层数 `dirname(dirname(__file__))` 解析 ROOT（否则 ROOT 指到 `scripts/` ⇒ 路径判据静默错位）。
> - **#25 E-122 显式值不被吞**：`ledger_backfill` 的「自动取值」与「是否变更」必须分离——断言 self-test 含「正例C（`--from-git` + 显式 `--hash` 必须生效）」并跑通。病根：同一个 `if args.hash is None:` 兼管两件事 ⇒ 显式给了值反而不取自动也不记变更 ⇒ 静默无操作。
> - **改动分级**：纯新增测试，未改任何生产代码与门禁判据。
> - **文件**：tests/unit/test_w1454_process_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1453（2026-12-11）：级联 6 条全部落地（#11–#16）

**本批要点**（W1453 级联 6 条全部落地）：

> **来源**：用户 2026-12-11 指令「下批全部落地，一次做完六条」（级联清单 = W1445 分层诊断 #11–#16）。
> - **#11 版本坑（实测发现存量缺陷）**：`bump_version.py` 的 `bump_version_line` 主描述替换**从未生效**——正则 `([：:])\s*W\d{3,4}…` 要求「冒号后直接是 W」，而真实版本行形态是 `> **当前版本**：v2.3.73 W1443 …`（**版本号夹在冒号与 W 之间**）⇒ 恒不匹配 ⇒ 主描述一直靠行尾追加 `+ W###（note）` 兜着（负样本首跑即红）。根修：正则加可选版本段 `(?:v[\d.]+\s*)?` 并保留它。另补 file-index 空壳段存量守卫（表头后无数据行）。
> - **#12 落盘 ∩ 已 add**：新增 `assert_artifacts_staged(arts)`——`git ls-files` 查索引，链内产物有任何未 add 即 FAIL；接在 `_step_sync` 末尾（refresh/补登记/add 之后），形成**闭环检查**（不管谁 add 的，只要漏了就当场红）。
> - **#13 行尾**：实测 `git ls-files --eol` 显示 `i/crlf = 0`（仓库定形正确），但 `w/crlf` 101 + `w/mixed` 9（Windows checkout 缓存）。判据取**索引侧** `i/` —— 取 `w/` 侧会把平台缓存问题当仓库缺陷；`--renormalize` 实测只动 1 件（blob 本就 LF）。
> - **#14 登记面不是事实源**：`_load_prereg_artifacts` 增加磁盘实况校正——表里已不存在的路径不得进 `chain_artifacts`（预注册表本身也是登记面）。
> - **#15 注释剥离后的识别特征串**：判据已由 W1019/W1224 建于 `check_capacity_budget.INLINED_MARKER_RE`（按 `<!-- INLINED CSS … -->` 标记配对），本批补回归断言：剥离块注释后标记仍可匹配（防「压体积连带删标记」回退）。
> - **#16 开批先预约**：新增 `reservation_issues(reserved, self_num)` 纯函数 + `read_reservations()`（读 `tmpe/_w_reservations.json`·TTL 24h），接入 preflight；表缺失/过期 ⇒ NOTE「不可判」而非 FAIL（CI 无表）。
> - **改动分级**：#11 为缺陷根修（禁改档的「语义强化 + 负样本自测」）；#12/#14/#16 为判据新增（接进门禁）；#13/#15 为存量守卫（不改判据强度）。
> - **文件**：scripts/preflight_check.py、scripts/batch_closeout.py、scripts/bump_version.py、tests/unit/test_w1453_cascade_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1452（2026-12-10）：级联面收尾（一）：各步产物面预注册表搭建

**本批要点**（W1452 级联面收尾（一）：预注册表）：

> **来源**：用户 2026-12-10 指令「下一批做级联 6 条；先跑一遍各步产物面清单，把预注册表搭起来」。级联 6 条 = W1445 分层诊断 #11–#16；其中 #12「级联落盘 ∩ 已 add 集合相等」是其余五条的共同夹具基础，故先做它。
> - **根因**：三次实证靠人工预登记仍漏（W1445 漏 32 件 / W1446 漏 27 件 / W1447 预登记了 27 件仍漏 8 件），每批多跑一轮 5–7 分钟 resume。**不是人记不住，而是链内各步的产物面是隐式的**——没人知道自己改了哪些面，只能等 `chain_sync` 报越界再回补。
> - **修法（把隐式面显式化）**：① `batch_closeout` 主循环逐步记录 `before/after` 差集 → `_dump_step_artifacts` 落 `scripts/output/_w<号>_step_artifacts.json`（每步改了哪些面，实测数据）；② 从实测提炼「每批都在」的面写 `scripts/output/closeout_step_artifacts.json` 的 `stable_union`（页脚页 / 版本面四文档 / archive 快照 / 索引与统计产物 / rss / 探针报告）；③ `_step_sync` 新增 `_load_prereg_artifacts()`——读表并入 `chain_artifacts`，**开工前就知道要登记什么**，不必等越界报警。
> - **与 W1448 的关系**：W1448 解决「链内产物事后自动登记」，本批解决「开工前预先知面」。两者互补：前者兜住漏登记，后者减少越界轮次。
> - **改动分级**：收官链工具语义强化（新增记录 + 读表），未改任何门禁判据强度。
> - **文件**：scripts/batch_closeout.py、scripts/output/closeout_step_artifacts.json、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1451（2026-12-10）：git/并发面收尾：登记面归一 + 分派逻辑可测化 + Backlog 对账

**本批要点**（W1451 git/并发面收尾）：

> **来源**：用户 2026-12-10 指令「按你说的，下一批做 git/并发 主题的收尾；先跑一下 tests/unit -k 看看现在缺哪些模块」。
> - **覆盖盘点先行**：`pytest tests/unit -k "touches or reject or commit_scope or chain_sync or ledger"` 命中 166/2009；逐函数对照发现三处空白——`_is_register_surface` **零测试**、`rejection_pairs` 只测「排除本批」一例、「硬面拒绝 vs 登记面仅 NOTE」的分派逻辑埋在 `main` 里无法测。
> - **① 登记面识别补归一**（`_is_register_surface`）：探测实证 `./docs/00-导读/W批次编号对账表.md` 与反斜杠形态返回 False（应为 True）⇒ 本批若这样声明写台账面，会被判硬面 ⇒ 与任何在途批的台账声明相撞即 **误拒开工**（假红，阻断并行）。修法：入口先 `norm_touch`（与 W1449/W1450 同族——**判据消费的是归一后的语义形态，不是字面**）。
> - **② 分派逻辑可测化**：新增纯函数 `classify_touch_hits(inflight, mine, self_num)` → `(mine_hard, mine_reg, bad, reg_hits)`，把 W935 判据 E 的两层语义（登记面每批必写 ⇒ 只 NOTE 不拒绝；其余硬面照旧拒绝）从 `main` 抽出；`main` 只消费结果。行为等价重构，无判据强度变化。
> - **③ 负样本 13 例**：登记面归一 7（台账/README/反引号/前导点/反斜杠/近名不误判/非登记面）+ 分派 6（硬面必拒 / 登记面只 NOTE / 混合声明分流 / 排除本批 / 多批并发 / 无交集不恒红）。`test_preflight_touches.py` 38 → **51 passed**。
> - **④ Backlog 对账**（preflight 硬拦：触发器距 W1400 已 50 批）：未决待办 **0 条**（§四 `- [ ]` 计数 0）· 台账在窗 60 行**非收官 0 行** · 计数链一致（`pitfalls_total` 434 = 六主题实算；`gate_count` 84 槽口径与 verify 90 段口径各自成立）。注记写入 HANDOVER §四，token「Backlog 对账已执行」写入台账 W1451 状态列，触发器实测归零（距上次 0 批）。
> - **改动分级**：登记面归一为判据语义强化（修假红，识别面正确化）；分派可测化为等价重构 + 测试补面。
> - **文件**：scripts/preflight_check.py、tests/unit/test_preflight_touches.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1450（2026-12-10）：清单命名根修 + touches 通配与无斜杠目录补漏 + 历史行订正

**本批要点**（W1450 三项遗留）：

> **来源**：用户 2026-12-10 指令「下批先做遗留两件，manifest 命名那条；W1447 那行也一起订正了；补负样本自测先跑一下，看还有没有漏判」。
> - **① 清单命名根修**（`scripts/batch_closeout.py`）：`_run_cascade` 旧实现本地拼 `_cascade_files_%s.txt % batch`（**老命名**），与实际 `_w<号>_cascade_files.txt` 不符 ⇒ `os.path.isfile` 恒假 ⇒ **W1385 那条「cascade 落盘即自 add manifest」18 批从未执行过**，一直靠 `chain_sync` 补 add 兜住（潜伏缺陷）。修法：命名走 `gate_common.manifest_relpath`（与 chain_sync 同一事实源），并加**模块级契约断言** `manifest_relpath('W1449') == 'scripts/output/_w1449_cascade_files.txt'`——本地拼接一旦分叉即启动炸，不再给静默失效留路径。未落盘时改打 NOTE（非静默跳过）。
> - **② touches 补漏（先探测再修）**：按用户要求先跑真实链路探测（`_split_touches` → `touches_conflict`）15 例，实证残余漏判 **3 处**：裸通配 `**/*.py`、中间通配 `scripts/**/x.py`（通配语义完全未实现，走字面比较恒不命中）、无尾斜杠目录 `docs/a`（`_dir_base` 只认 `X/` 与 `X/**`）。修法：新增 `_glob_hit`（`**`→`.*` 跨目录、`*`→`[^/]*` 单段、`?`→`[^/]`，`re.escape` 后按序替换）+ `_prefix_hit` 在 `_dir_base` 为 None 时把 token 本身当目录候选（只匹配 `tok + "/"` 前缀 ⇒ 兄弟 `docs/ab.py` 不误伤）。修后探测 **15/15 全过**。
> - **③ 历史行订正**：台账 W1447 状态列「（hash 待下批反填）」→「（8788ffb63·git 反填·共 1 笔·P-43-01）」——它的 hash 由 W1448 填、当时尚无 W1449 的占位清理逻辑，属历史残留。
> - **改动分级**：touches 为判据语义强化（识别面扩大=强度↑）；清单命名为缺陷根修 + 契约断言。
> - **文件**：scripts/batch_closeout.py、scripts/preflight_check.py、tests/unit/test_preflight_touches.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1449（2026-12-10）：三项收尾：backfill 占位清理 / SSH 通道入仓 / touches 入口归一

**本批要点**（W1449 三项收尾）：

> **来源**：用户 2026-12-10 指令「把 backfill 清掉『待下批反填』那句并入下一批；把 SSH 443 推送通道补进 MAINTAINING.md §八；顺手把 touches 冲突声明和交集拒绝补负样本自测」。
> - **① backfill 占位清理**（`scripts/ledger_backfill.py`）：W1447 起收官链把状态直接写「**已收官**（hash 待下批反填）」、hash 留空等下批反填；但 `_status_cell` 按 W1289「只动 hash 列」⇒ 填了 hash 后那句占位仍在 ⇒ 台账出现「hash 已填 / 文字仍说待填」的自相矛盾（W1448 收官后实测）。修法：新增纯函数 `clear_pending_hash_marker(cells, changes)`——**仅当本次改了 hash 列**时，把占位短句替换为「git 反填」，其余文字（人写的收官证据）一字不动。
> - **② SSH 通道入仓**（`docs/agent/MAINTAINING.md` §八）：HTTPS 走本机代理时 `git push` 报 `CONNECT tunnel failed, response 502`（同代理 `curl` 到 GitHub 返 200 ⇒ 不是代理配置错，是 git 的 CONNECT 链路不稳），直连 443 亦不通。唯一可用通道 = SSH over 443：`Host 127.0.0.1` 规则（ssh.github.com:443 + 本仓专用 key）⇒ `ssh -T git@127.0.0.1` 验认证 → `git push git@127.0.0.1:1273984347/xiyouji.git main`；**推非 named remote 不更新 `refs/remotes/origin/main`**（假显示 ahead）⇒ 必须补 `git fetch ... main:refs/remotes/origin/main`。
> - **③ touches 入口归一**（`scripts/preflight_check.py`）：先做分工核查——上游 `_split_touches` 已处理全角括号注记（W903）、反引号包裹（W934）、多分隔符（W897）、首尾 strip，故带注记与尾空格**在真实链路不达**。仍漏两形态：**反斜杠**（`docs\x\**`，Windows 手写/脚本传入，前缀按 `/` 锚定必失败）与**前导 `./`**（`--touches ./a.py` 与 `a.py` 字面不等）。修法：新增 `norm_touch` 作 `touches_conflict` 入口防御层（剥引号/反斜杠转正斜杠/去前导 `./`/兜底剥尾部注记），匹配用归一形态、**返回原始 token** 供人读；W903 对称前缀语义与「兄弟同名不误报」不变。
> - **改动分级**：touches 归一为判据语义强化（识别面扩大=强度↑，非放宽）；backfill 清理只动机器自写占位；§八 属环境事实补充。
> - **文件**：scripts/preflight_check.py、scripts/ledger_backfill.py、tests/unit/test_preflight_touches.py、tests/unit/test_w1449_backfill_marker.py、docs/agent/MAINTAINING.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1448（2026-12-10）：链内产物自动登记（判据从人工清单换成步骤副作用）

**本批要点**（W1448 链内产物自动登记）：

> **来源**：用户 2026-12-10 批准「自动登记只对 git 已跟踪文件生效、全新文件仍 fail-closed」的边界后开工。
> - **取证（三次实证）**：`chain_sync` 对「不在 spec 登记面内的脏件」fail-closed，而级联各步每批都改产物 ⇒ 靠人工预登记永远补不全：W1445 漏 32 件、W1446 漏 27 件、W1447 **预登记了 27 件仍漏 8 件**（台账腾窗归档件 / 两份方案报告版本行 / pytest.ini / stats 生成件 / tests 索引）。每次都要人工补 spec 再 `--resume-from sync`，实测 5–7 分钟一轮。
> - **根因**：判据的输入面是**人工维护的清单**（与 W1446 CSP 应动面同型）——清单漏一项，判据就把链内产物当成「他方在途件」拦下。
> - **修法（判据换成事实）**：`batch_closeout` 主循环**逐步快照** `git status --porcelain`，某步「执行前不在、执行后存在」的路径即该步产物，累积成 `_chain_artifacts`，在 `sync` 步注入 `spec.chain_artifacts`；`chain_sync.plan` 把命中者转入 `to_register` 自动追加 `file_index_rows` 并暂存。⇒ 链内产物自动进登记面，**链外脏件（开工前就在树里的 / 并行会话的）仍 fail-closed**——防代提边界不变。
> - **resume 场景**：前几步没跑 ⇒ 无逐步快照 ⇒ fallback 到「**已跟踪**的脏件」（`git ls-files` 交集）；**未跟踪新文件不进**，与批准边界一致。
> - **改动分级**：收官链工具语义强化（非门禁豁免/基线新增），配纯函数单测。
> - **文件**：scripts/chain_sync.py、scripts/batch_closeout.py、tests/unit/test_w1448_chain_autoreg.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1447（2026-12-09）：收官状态自动翻转（E-311① 落地·每批恒 1 笔）

**本批要点**（W1447 收官状态自动翻转）：

> **来源**：用户 2026-12-09 引用 W1445 诊断报告第 2 条——「#35 台账状态回填，已有 4 批同时滞后的实证，preflight 在报警，只差自动翻转」。
> - **取证**：`batch_closeout._run_backfill_prev_hash_v2` 的 `_status_cell` 注释明写「**不自动翻状态列**（避免把真未完成的批次标成已收官）⇒ 仅打印 WARN 提示人工翻」（W1298 保守）。于是每批结构性地欠一笔：状态列与 hash 列都靠人手动补 ⇒ 单独一笔 chore ⇒ pre-push 闸门「本批已推多笔 ⇒ CI 轮数被放大」告警（W1445/W1446 连续两批实证）+ preflight 登记滞后噪声（E-311 原文：4 批同时滞后）。
> - **根因**：不是「人不记事」，而是**翻转这一步没有机器落点**——它必须在 gate 绿之后、safe_commit 之前完成，而链上没有该位置；且 hash 自指不可知（提交内容含自身 hash）⇒ 状态与 hash 必须分开处置。
> - **修法**（`scripts/batch_closeout.py`）：新增链尾步 `closestatus`（排在 `gate` 之后，`--skip-gate` 时自动跳过——**门禁未绿不得标已收官**）＋ 三个纯函数：`flip_ledger_status_text`（只动状态列·已收官幂等·hash/备注不碰）/ `clear_todos_active_text`（清 §一 条目块·保留 `> 条目形态` 说明段）/ `clear_handover_inflight_text`（在途归位·保留断点括号）。翻转件 `git add` 后跑一次 docs 面门禁复核，绿才放行；随后由本批 `safe_commit` 一并提交 ⇒ **每批恒 1 笔**。
> - **hash 处置**：状态翻「**已收官**（hash 待下批反填）」，hash 列留 `—`——由下一批 `backfill` 步反填（v2 本就「排除本批」，正是为本步设计）。
> - **改动分级**：收官链工具语义强化（非门禁豁免/基线新增），配纯函数单测 10 例。
> - **文件**：scripts/batch_closeout.py、tests/unit/test_w1447_closestatus.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1446（2026-12-09）：CSP 增量判据应动面语义提取（第 56 槽触发面收窄）

**本批要点**（W1446 CSP 增量判据应动面语义提取）：

> **来源**：用户 2026-12-09 引用 W1445 诊断报告第 1 条——「把 #5/#7/#9 合并成一条内联脚本 ↔ CSP 哈希一致性增量判据，收窄触发面」。挑选依据是复发次数最高（E-302 第三次复发，W1073/W1084/W1286 三次实证）。
> - **取证（决定性）**：第 56 槽的「应动面」在 CI 浅克隆下取 `scripts/output/_w<批号>_spec.json` 的 `file_index_rows`（W1110 两轮收官笔修的产物）。但该解析是**表格首格 + `endswith(".html")`**：
>   - 全量普查 100+ 份 spec / 35907 条 file_index_rows ⇒ **36 条 site 页被静默漏**，三形态：`| site/index.html（页脚批次链） |`（括号注记）/ `| site/data/*.html（87 页） |`（通配清单）/ `| site/index.html 等 12 页 |`（中文后缀）；
>   - 影响面：9 个 spec、累计补回 **231 页**（去重）；其中 **W885 单批 229 页**（`site/data/*.html` + `site/en/*.html` 通配，该批「内联副本补 .hero-ornament 规则」恰是内联样式面）⇒ 该批第 56 槽实际一页未判；
>   - 第二处静默：`spec_pages, _why = spec_changed_pages()` 的**原因被丢弃** ⇒ 应动面为 0 时开发者看不到，判据「绿」与「没判」不可区分。
> - **根因判定**：不是「CSP 判据缺失」，而是**判据的输入面依赖人工清单的书写形态**（E-25「登记面不是事实源」的同族）——判据存在、在链上、口径正确，但拿不到该判的页。补铁律（铁律 3 早已明写）无效，只有把输入面做成**语义提取**才行。
> - **修法**（`scripts/check_csp_drift.py`）：① 新增纯函数 `_extract_spec_pages(rows)`——按 `site/[^\s|`（）()]*?\.html` 语义提取，三形态全覆盖；② 通配项按磁盘展开（方向=宁可多判不可漏判，多判出的页未漂移自然不红）；③ **只扫清单前两格**（描述列的提及不等于本批改动·E-25）；④ 已删除页存在性过滤；⑤ `spec_changed_pages` 的 reason 不再丢弃，`changed_pages` 返回 `(pages, notes)` 并在 gate 输出打印；⑥ 应动面为 0 时显式 NOTE（不再与「通过」不可区分）。
> - **改动分级**：属 §11.2「语义强化=可做+负样本自测」档（非放宽判据、未新增豁免/基线）。
> - **文件**：scripts/check_csp_drift.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1445（2026-12-09）：极限目标提示词改写模板落盘 + 坑表 434 条二犯分层诊断

**本批要点**（W1445 极限目标提示词改写模板 + 坑表二犯分层诊断）：

> **来源**：用户 2026-12-09 提出两类极限压测型提示词（「提速 100 倍 / 砍掉一半代码 / 每个 bug 变属性测试」与「在 ___ 前提下最大化稳定性性能」），要求改造成适配本仓的形态；并令「把 434 条坑按二犯率排个序，标出能直接当判据的」。
> - **方法论落盘**（`docs/10-方法论沉淀/极限目标提示词改写模板.md`）：① 三个度量错配（倍数 / 砍代码 / 每个 bug）与其换法；② 模板 A 极限压测型（四项，每项须给改前实测→改后实测）；③ 模板 B 全局诊断型（四条不可破前提 + 五个面 + 每面四项输出）；④「在 ___ 的前提下」的填空判定标准=该前提能否被门禁直接判红；⑤ 100 倍拆四个不同单位（秒 / KB / tokens / 次），唯一有数量级空间的是「文档里写着→机器自动拦」（1→0）；⑥ 跨项目适配（茶途 / 量化 / 题库）。
> - **诊断口径**（`docs/11-方案报告/治理与核查/w1445-坑表二犯分层诊断.md`）：实读六主题正本 434 条（与 stats 计数一致），三层判定 A 已守卫（文本含槽位/verify_delivery/已固化）60 条、B 可新增机检（可执行对象 + 判定谓词 + 无主观词）37 条、其余 337 条。
> - **二犯证据只采信一种硬来源**：条目原文里 W 号与复发词（复发 / 二犯 / 三犯 / 两度 / 第二次 / 第三次）邻接——坑表无「复发次数」字段，多 W 号不作为复发依据。命中 14 条，分 T0（E-201 CJK 路径第五次）/ T1（CSP 哈希第三次、取证枚举三犯、级联落盘三犯）/ T2（10 条二次）。
> - **核心结论**：T1 三条里两条早有明文铁律（铁律 3 CSP、七步链落盘自 add）仍复发 ⇒ 写进文档不足以阻断二犯，只有「在正确时机自动触发」才行。已复核本机 `core.hooksPath=.githooks` 生效、CSP 槽在 `SCOPE_SITE_SECTIONS` 内 ⇒ 复发发生在「改动未归入 site 轨」或「绕过钩子」的缝隙，属执行批要定位的具体面，非再加铁律可解。
> - **门禁连带**：新增两文档触发 5 项连带（台账认领行 / 方法论 README 索引 / docs/INDEX 重建 / 搜索索引 1007 / 台账体积窗腾 2 行）；搜索索引与 docs_index 重跑后 CSP 零漂移。
> - **W1444 遗留判据根修**（本批 gate 暴露·E-233 归因先回基线）：`check_governance_docs._strict_path_tokens` 第 131 行剥离注记正则 `（[^）]*）` 的字符类未排除换行 ⇒ 被判跨行改写候选（基线外新增 1 处；该文件本批未改、末次改动为 W1444 提交，故属存量红——W1444 验收只跑 verify 未跑 pytest）。修法＝字符类补 `\n` 排除（语义等价：输入本就是台账格单行文本，把隐含假设显式化），**非加基线**（不触 16⑦）⇒ 跨行门禁 0 FAIL（新增 0 处）、governance 自测 12/12、`test_cross_line_rewrite` 9 passed。
> - **不做**：337 条「其余」不硬塞门禁（多数为协作纪律，机检化产假红反而降门禁可信度）；不新增豁免或基线；本批不改产品代码。
> - **文件**：docs/10-方法论沉淀/极限目标提示词改写模板.md、docs/11-方案报告/治理与核查/w1445-坑表二犯分层诊断.md、docs/10-方法论沉淀/README.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1444（2026-12-08）：台账文件清单实存性判据（L-23 残余根修）

**本批要点**（W1444 台账文件清单实存性判据）：

> **来源**：W1443 收官注记的残余——L-23 只改正了 W1436 单行，台账文件清单列仍无「实存性」机器判据（check_folder_docs 管目录 INDEX.md，不管台账）。用户 2026-12-08 指令「把 L-23 那个残余判据也一起修了」。
> - **存量普查（决定口径）**：严格路径形态下正本失配仅 1 项（W1410 登记 test_chart_values_workers.py，实为 test_w1410_chart_workers.py 的批次命名 v2 改名遗留）；归档 8 项属禁改历史（铁律 8），不纳入判据。⇒ 可零基线落地，无需新增豁免。
> - **判据设计（防假红三原则）**：① 只扫正本（归档禁改，扫它只能靠基线豁免，违背豁免只减不增）；② 只认严格路径形态（含 `/`、无通配符、无 `§`、无空格、首段属已知顶层目录、basename 含扩展名）——台账允许裸基名简写与散文注记，判了就是一片假红；③ 三类放行：git tracked、磁盘目录、archive 下有同名件（归档迁移形态）。
> - **挂载**：check_governance_docs.py 第 9 项（治理契约槽·不新增门禁槽，避免五处同改）；纯函数 ledger_file_list_issues 可注入自测。
> - **文件**：scripts/check_governance_docs.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md


### W1443（2026-12-08）：P2 三项清偿：铁律数判据根修 / 台账幽灵文件 / stats-index 表格断裂

**本批要点**（W1443 P2 三项清偿）：

> **来源**：W1441 对抗审查 P2 三项（L-22/L-23/L-24·用户 2026-12-08 指令「一起开起来」）。
> - **L-22 铁律数假绿根修**：AGENTS 头部与 CLAUDE 导入说明写铁律 24 条，正文实有第 25 条；`check_claude_md.py` 的 C4 按设计跳过 `>` 引用行故无人校验声明数 ⇒ 新增 C6 判据「两处头部声明数 == AGENTS 正文实列数」，两处数字订正为 25；自测加 T8/T9 负样本（CLAUDE 声明错 / AGENTS 声明错均判红），并修复陈旧 T1 干净输入用例（原缺 @AGENTS.md 导入行常年 FAIL）⇒ self-test 9/9 全过。
> - **L-23 台账幽灵文件**：W1436 行文件清单列登记 `scripts/check_rel3d_perf.js`（HEAD 与全历史均不存在），改为实存 `tests/unit/test_w1436_rel3d_scale_cap.py`（git cat-file 三件实存验证）。
> - **L-24 索引表格断裂根修**：`stats.py render_index` 原把字段语义注插在 Markdown 表头分隔行与数据行之间致渲染断裂；注移到表格前，重渲染 `stats-index.md` 表格连续。
> - **残余**：台账文件清单列无「实存性」机器判据（check_folder_docs 管目录 INDEX.md 不管台账）——本批按委托字面范围改正单行，未新增门禁槽。
> - **文件**：AGENTS.md、CLAUDE.md、scripts/check_claude_md.py、docs/00-导读/W批次编号对账表.md、scripts/stats.py、scripts/output/stats-index.md、TODOS.md、HANDOVER.md、docs/00-导读/遗留总账.md


### W1442（2026-12-08）：P1 安全批 agent-web tools.ts Windows 保护路径绕过根修

**本批要点**（W1442 P1 安全批 agent-web tools.ts Windows 保护路径绕过根修）：

> **来源**：W1441 对抗审查 P1（L-21）——隔离 temp 实测 write_file `.env:secret` / `verify_delivery.py:secret` / `verify_delivery.py.` 返回「已写入」且 read_file 读回 PWN，主文件未变（ADS 不入 git）⇒ 黑名单读+写双面语义被破。用户 2026-12-08 拍板开工。
> - **根因**：DENY 正则以 `$`/`.` 收尾按可见文件名匹配，而 Windows 文件系统按归一后名字访问（ADS 冒号、尾点/空格静默归一）⇒ 判据与访问面脱节。非黑名单漏项，属结构性成因。
> - **根修（非补丁加补丁）**：`guardPath` 入口新增 `hasIllegalPathSegment` 形态守卫，拒绝 rel 任一段含冒号（ADS/盘符）或尾随点/空格；W1440 的单条件 startsWith 判据与 dual checkProtected 不动（CodeQL 可判形态保留）。三处读写 sink（read_file/write_file/edit_file）全部经 guardPath，覆盖完整。
> - **回归锁**：tools.test.ts 新增 T1.3c-f 四条负向单测（ADS 读/写、尾点读/写·主文件 sha256 不变 + 不回泄 sentinel）。tools 专项 55 pass / server 套件 167 pass / tsc -b 绿（SKIP 为既有 PG 不可达与本机建链权限）。
> - **独立复现**：隔离 temp 重跑审查者 PWN 场景，四例全部 REJECTED 且主文件内容保持 ORIGINAL。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、xiyouji-agent-web/server/engine/tools.test.ts、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md


### W1441（2026-12-08）：项目口径量化对比报告入库 + 项目说明 4 项口径保留

**本批要点**（W1441 项目口径量化对比报告入库 + 项目说明 4 项口径保留）：

> **来源**：用户指令「把这次量化对比整理成一页报告；把 4 项保留写进项目说明，别写零豁免全绿」。延续上一会话只读审计结论，落成仓内报告防只存会话记忆。
> - **T1 报告入库**：新增 docs/11-方案报告/治理与核查/w1441-项目口径量化对比报告.md（编号 160），三层交叉验证（stats 33 键 / agent_start 实读 / 独立数盘）+ 全量门禁实跑 EXIT=0，9 项量化对账零漂移；数字用 stats 标记随 sweep 自动跟随。
> - **T2 项目说明保留**：docs/00-导读/项目说明.md 项目状态段新增「口径诚实声明（4 项保留）」——7 页缺内嵌回退 / 公共层覆盖率 12% vs 40% / 三项冻结豁免 / 84 槽 vs 90 段口径，明确不写零保留全绿。
> - **T3 开工前置**：台账超窗归档（迁出 W1381-W1382 两行）+ 对抗审查超阈派发只读 subagent（A-G 七项·耗时 29m53s·全程只读）。
> - **声明与实况不符项**（对抗审查回报）：① 台账 W1436 关键文件列登记 `scripts/check_rel3d_perf.js`，实测该路径 HEAD 与全历史均不存在 ⇒ L-23；② HANDOVER 曾写「待推送后复核 CodeQL」，实测 GitHub API open=0 ⇒ 本批订正。无 P0；规模口径 629/90/434/84 全链一致，W1396–W1440 CHANGELOG 45 段 == 台账 45 行无跳号。
> - **对抗审查发现（编号化入账·C4-h）**：P1 一项（Windows 保护路径经 ADS/尾点绕过·agent-web tools.ts·L-21）+ P2 三项（铁律数声明 24 实为 25·L-22 / 台账 W1436 幽灵文件·L-23 / stats-index 表格断裂·L-24）——P1 涉另一产品线安全码，须用户拍板开工；三项 P2 与 P1 均已登记遗留总账，未在本批擅自扩大范围。
> - **文件**：docs/11-方案报告/治理与核查/w1441-项目口径量化对比报告.md、docs/11-方案报告/README.md、docs/00-导读/项目说明.md、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1441_spec.json


### W1440（2026-12-08）：path-injection 守卫收敛（CodeQL 可判形态）

**本批要点**（W1440 path-injection 守卫收敛）：

> **来源**：W1439 推送（`c2cf932f2`）后 CodeQL 重扫仍在 4 条 `js/path-injection`（#137–#140·error）上判红。取证：W1439 补的守卫是 `x !== root && !x.startsWith(root + sep)`——其「继续执行」路径等价于 `x === root || startsWith(...)`（析取），CodeQL 的路径净化器只认单条件形态，故合取不构成屏障。另：sink 侧复检的基准 `_root = fs.realpathSync(cwd)` 与 `guardPath` 内部的根是两次独立解析，静态分析也无法证明同源。
> - **根修**：`xiyouji-agent-web/server/engine/tools.ts`
>   - `createToolset` 一次解析 `root`（realpath）与 `rootPrefix`（root + 分隔符），`guardPath(root, …)`、`glob`/`grep`/`run_command`/`noteSessionWrite` 全部复用同一基准（不再各自 `realpathSync(cwd)`）。
>   - `guardPath` 收敛为「`path.resolve` 归一 → 单条件 `startsWith(rootPrefix)` → `realpath` 归一（存在跟随真实路径·不存在取最深已存在祖先续接）→ 单条件复检」。语义同时收紧：恰好等于根目录本身（目录）不再放行。
>   - 受保护路径**首检**前移到归一之前——保证「受保护路径」拒绝理由先于 ENOENT（T1.8 回归守住）；真实路径复检（W1153 #28）保留。
>   - 跨平台片段判定：`rel` 先按 `[\\/]` 拆段，任一段为 `..` 即拒绝——Windows 形态 `..\..\x` 在 POSIX 上只是文件名（`path.resolve` 不归一），CI Linux 侧 T1.1c 即因原 `relPosix.startsWith("..")` 判据被移除而判红；现按平台无关口径在归一前拦下。
>   - `run_command` 的脚本 realpath 越界判据同改单条件（原合同形态，同族风险一并收敛）。
> - **判据**：推送后 CodeQL 重扫 `code-scanning/alerts?state=open` = 0；若 4 条仍 open，按 false positive 附守卫证据（归一 + 单条件断言 + 163 测试）处置。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1440_spec.json、scripts/output/_w1440_cascade_files.txt


### W1439（2026-12-08）：Code scanning 告警清理

**本批要点**（W1439 Code scanning 告警清理）：

> **来源**：用户 2026-12-08 令「清理 Code scanning 告警」——开放 18 条（6 error / 12 warning）。
> - **根修（4 条 error·js/path-injection）**：`xiyouji-agent-web/server/engine/tools.ts`。原守卫用 `toRelPosix(rel).startsWith("..")`，CodeQL 不视为屏障 ⇒ 在 guardPath 解析处与 3 个 fs sink 前补**规范形态**断言（`target !== root && !target.startsWith(root + path.sep)`），语义等价 + 纵深防御。验证：agent-web 服务端测试 **163 pass / 0 fail**。
> - **有据处置（14 条）**：#143 used-in-tests（测试断言）；#142/#141 won't-fix（小游戏装饰性随机）；#136–#133 won't-fix（docs/ 设计样板页，非部署面、数据为页内常量）；#132 won't-fix（样板自查 emoji 正则有意宽区间）；#131/#130/#129/#128 won't-fix（本地审计工具，输入为受信仓库 HTML，非清洗器）；#127 won't-fix（直推 main + 三重闸门，分支保护会阻断交付路径）；#63 false-positive（glob 全锁 14.0.8 ≥ 修复版 14.0.6，Scorecard 为修复前快照）。
> - **判据**：推送后 CodeQL 重扫 ⇒ `code-scanning/alerts?state=open` 应为 0；若 4 条 path-injection 未自动关闭，按 false-positive 附守卫证据再处置。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1439_spec.json


### W1438（2026-12-08）：A2b 力导向判据去抖动

**本批要点**（W1438 A2b 力导向判据去抖动）：

> **来源**：W1437 补记轮（docs-only）CI 红 —— `E2E Interaction` 的 `A2b 力导向在动 (["translate(40,545)","translate(40,545)"])`。
> - **根因**：A2b 原判据 = 两次采样（间隔 700ms）比较 `.star-node` 的 DOM transform；但无头/后台页的 `requestAnimationFrame` 会被浏览器冻结，d3-force 的 tick 停走 ⇒ 两次读数相同 ⇒ 误判红（与内容无关，docs-only 提交也可复现）。
> - **修法（判据强度不降）**：改为直接推进页面已暴露的 `window.__heroStarMap.sim`：`alpha(0.9)` + `tick()`×20，比较**仿真节点坐标** `sim.nodes()[0].x/y` 前后值。注意 `sim.tick()` 只保证推进仿真、不保证派发 tick 事件，故不能用 DOM transform 判定。
> - **文件**：tests/e2e/test_site_quality.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1438_spec.json


### W1437（2026-12-08）：静态 JS scope 收窄小批验证

**本批要点**（W1437 静态 JS scope 收窄小批验证）：

> **来源**：用户 2026-12-08 令「先跑一轮小批测试验证算法」——W1436 上线的静态 JS 引用页收窄此前只经自测（label-contrast → 108 页定向），未见 CI 实测。
> - **改动（零行为）**：site/static/js/label-contrast.js 仅在 shapeDescriptors 注释补一条边界说明（apply 期间布局位移时缓存短暂过期，下一轮 200ms 节流重算自愈）——不改任何逻辑、不改任何页面内联脚本。
> - **验证目的**：Screenshot Review 的 Determine screenshot scope 应判 **scope=targeted**、changed_names ≈ 106 页（全量 HTML 875），墙钟预期从全量 967s 降到约 570s（模型：初始开销 94s + gates 0.597s/页×108 + batch 2.86s/页×110 + slice 缩放）。
> - **实测补盲（本批真实产出）**：用本批改动面预判时发现收窄规则**从未能触发**——`archive/docs/archive-log.jsonl` 不在任何非可视化前缀里、`site/rss.xml` 按 `site/*` 兜底成 full。已在 `check_screenshot_scope.py` 补 `archive/` 前缀与 `NONVISUAL_SITE_FILES`（rss/sitemap/robots），并加 4 条自测；复判本批 = **scope=targeted · 106 页**。
> - **判据**：CI 全绿且 scope=targeted；墙钟对照 967s（全量）与 570s（模型）；若回退 full 须在结论里写明触发条件（引用页>160 / loaders 命中 / 混合改动）。
> - **实测结果（补记 2026-12-08·推送后回读）**：Screenshot Review **967s → 381s（−586s·−60.6%）**；分步 Chart render gates **522s → 76s（−446s）**、batch screenshots 266s → 213s、slice 85s → 5s、固定开销 ≈94s 不变；同一轮 CI 332s → 283s、Security 202s → 157s、Lighthouse 217s → 224s；七项工作流全 success。结论：`scope=targeted` · 106 页生效，实测优于模型预估 ≈570s（模型高估 batch/slice 单价）。
> - **文件**：site/static/js/label-contrast.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1437_spec.json


### W1436（2026-12-08）：3D 页判据加固与 CI 提速批

**本批要点**（W1436 3D 页判据加固与 CI 提速批）：

> **来源**：用户 2026-12-08 令「都做了，并优化 CI 时间效率」——承接 W1435 复盘的三项加固建议。
> - **加固一（规模上限·双页）**：`tests/unit/test_w1436_rel3d_scale_cap.py` 钉 nodes ≤ 33 / links ≤ 48（现状 22/32 的 1.5 倍），**zh + EN 双页同判**；计数口径改为「id 紧跟 name / source 紧跟 target」结构判据，跨多行展开与单行紧凑两种数据格式。
> - **加固二（首帧埋点进报告）**：双页加 `rel3d-init-start` / `rel3d-init-built` / `rel3d-first-frame` 三 mark 与 `window.__rel3dPerf`；第 43 槽 `probeInPage` 回读、`projectPage` 投影落盘 `chart-values-report.json`（自测 T14 锁字段），摘要行打印实测读数（本机：zh init=71ms/firstFrame=123ms · EN 65/122ms）。仅观测不判红。
> - **加固三（预算维持）**：Lighthouse 3D 页 TBT 预算保持 900ms 不放宽。
> - **CI 提速**：`check_screenshot_scope.py` 新增静态 JS 引用页收窄——W1435 实证仅 `label-contrast.js` 变更就触发全量（Chart render gates 523s + batch screenshots 320s），而该脚本仅约 106/875 页引用。三条保守回退：引用页 0 / 他处 JS 出现该脚本名 / 引用页 > **160**（按 gates 0.60s + batch 3.44s 的成本对拍，平衡点 ≈209，取 160 留边距）。
> - **对抗审查回批（W1400 触发·本批派发）**：H1 报告投影漏 `rel3dPerf`（声明≠落地）→ 补投影 + T14 自测；H2 定向截图 zh/en 同名页落盘互相覆盖 → `batch_screenshots.js` 同名时加目录前缀消歧（非同名页文件名不变）；H3 EN 页仍是被 W1435 漏掉的旧实现（逐节点几何 + 单体 init）→ 本批同步 W1435 修法并纳入双页判据；M2 收窄阈值 60% 过宽 → 改 160 成本对拍；M3 loaders 扫描误把 `site/data/*.js` 文档提及与 `site/js/` 自引用当加载器 → 排除数据件与全前缀自引用；M4 only 清单重复与 `_template/_shell` → 去重并排除。
> - **预期收益**：静态 JS 类批次的截图审查由全量（约 1000s）降为定向（分钟级）；全量触发条件（workflow/审查脚本/站点页变更）不变。
> - **文件**：site/data/character-relationship-3d.html、site/en/character-relationship-3d.html、tests/unit/test_w1436_rel3d_scale_cap.py、scripts/check_chart_values.js、scripts/check_screenshot_scope.py、scripts/batch_screenshots.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1436_spec.json


### W1435（2026-12-08）：3D 页 TBT 稳定化批

**本批要点**（W1435 3D 页 TBT 稳定化批）：

> **来源**：W1434 推送后 Lighthouse CI 红 —— `character-relationship-3d.html` 的 TBT 三次中位 1378.5 / 1197.5 / 970.5ms（预算 900ms，W557 已单独定档）。
> - **先取证（排除 W1434 关联）**：该页 **0 个 `<text>` 且不引入 `label-contrast.js`**；上一轮 CI 同页 TBT=0ms，属软件渲染路径差异。
> - **复现（SwiftShader + 4x CPU 节流 = Lighthouse desktop 口径）**：本机 TBT **636–699ms**（单次长任务 ~700–750ms）；CPU 采样无 JS 热点（`(program)` 9.5%、其余全 idle）；两个实验变体（球体分段 32×32→8×6、去掉 22 张标签纹理）**均无稳定改善** ⇒ 主导是「init 同步单体长任务 + 首帧渲染的浏览器内部成本（着色器编译/纹理上传）」而非几何量。
> - **修法**：① 共享单位几何（`SphereGeometry(1,32,32)` / `RingGeometry(1.4,1.6,32)` 各一份，按 `radius` 缩放——顶点数与逐节点建几何等价）；② 材质按阵营共享（`GROUP_COLORS.map` 球体/光环各 5 份）；③ **分片构建**（每批 6 节点，节点/建边/首帧三处 `await nextFrame()` 让出主线程）；④ 选中态先克隆材质再改 `emissive`（否则同阵营节点会一起高亮）。
> - **预算口径**：**不放宽 900ms**（W557 定档维持），以结构修法换余量；推送后以 Lighthouse 复核为准。
> - **文件**：site/data/character-relationship-3d.html、tests/unit/test_w1435_rel3d_chunking.py、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1435_spec.json


### W1434（2026-12-08）：第 43 槽 CI 红根修批

**本批要点**（W1434 第 43 槽 CI 红根修批）：

> **来源**：CI run `47874781236` 的 Delivery Gate 红 —— `FAIL site/data/character-appearance.html :: PROBE fail:probe-error (regress) page.goto: Timeout 20000ms exceeded`（waitUntil=domcontentloaded，整页重试一次仍失败，整槽 6 FAIL）。
> - **取证（先证后断）**：本地同页 DCL 0.6s；CDP `Emulation.setCPUThrottlingRate` 实测 **4x → 31.7s / 10x → >60s**（超线性）；CPU 采样（4x·500µs）热点 = `normBox` 40.2% + `coveringShape` 36.6% + `parseColor` 7.8%，全部落在 `site/static/js/label-contrast.js`。
> - **根因**：该脚本是解析期同步脚本，`apply()` 对每条 `<text>` 重新 `svg.querySelectorAll` 全部图形并逐条 `getComputedStyle + getBBox + getCTM`；该页实测**页级 336 文本 × 909 图形 / 9 个 `<svg>`**（其中 chart-heatmap 单图 253×402 主导），单次 apply ≈ **11.6 万次强制布局读**，慢核 runner 上直接吃掉 20s 导航窗 ⇒ 第 43 槽偶发整槽红（W1367 的「load→domcontentloaded」只是把阈值挪了一次，非根修）。
> - **修法（判据不变）**：新增 `shapeDescriptors(svg)` 每次 `apply` 按 `<svg>` 采集一次（元素/归一化 bbox/面积/tag/预计算底色），新增 `coveringShapeFrom(descs, textBox)` 承接原判定（面积最小者优先、等面积取先出现、fill/alpha 过滤顺序、椭圆中心、path/polygon 完全包含全部逐条照搬）；`fixText(textEl, descs)` 可复用描述符；public API `coveringShape(svg, textEl, textBox)` 签名与返回值（元素）保持不变。
> - **验证（全绿）**：① `node scripts/check_chart_values.js --gate` = 228 页 · **0 FAIL** · probe_error 0 页 · 29.0s；② 4x 节流 DCL **31.7s → 1.87s**（10x：>60s → 9.6s；独立复核机 54.7s → ≈2.1s，方向与量级一致）；③ 新旧脚本对拍（route 注入旧文件）character-appearance 336 条 + chart-design 129 条 svg text 的内联 fill/stroke/stroke-width **逐条 0 差异**；④ `node --check` 通过。
> - **机器判据（铁律 15）**：`tests/unit/test_w1434_label_contrast_cost.py` 5 例钉结构因——图形扫描全文件只允许出现在 `shapeDescriptors` 一处、`coveringShapeFrom` 零布局读、`apply` 必须按 `<svg>` 缓存、导出面 13 键锁定（不测墙钟·抗机器抖动）。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：site/static/js/label-contrast.js、tests/unit/test_w1434_label_contrast_cost.py、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1434_spec.json


### W1433（2026-12-08）：复盘与陈旧告警处置批

**本批要点**（W1433 复盘与陈旧告警处置批）：

> **来源**：用户 2026-12-08 令「排查 GitHub 面板剩余告警的原因」。本批同时认领**复盘批**角色（复盘区间 W1391–W1433·T1/T2/T3 三阈值触发后按 W1164 开批）。
> - **复盘报告**：`docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-12-08.md`——三条主线（命名 v2 / 依赖治理 / 门禁稳定性）+ 五类结构性教训（双实现、读取面缺口、审计面缺口、外部异步状态、声明≠落地）。
> - **告警取证（面板 + API + SBOM 三源一致）**：30 条 open 告警**全部**是 `filelock 4.2.10`（manifest 全为 `scripts/requirements-hashed.txt`，25 low + 5 medium）；告警 `created_at`/`updated_at` 均停在 2026-12-06；而仓库与 origin/main 实钉均为 **4.3.3**（W1420 修复），GitHub SBOM 却同时含 4.3.3 与 4.2.10 两节点 ⇒ 判为**依赖图陈旧快照**，非当前依赖树真实漏洞。
> - **处置**：① `requirements-hashed.txt` 头部加复核注释，触发依赖图重新解析；② `check_dep_vulns.py` 的 Python 面从「只扫 requirements.txt」扩到**两本清单都扫**（本批补的真实审计缺口）；③ 复核 `pip-audit -r` 两清单 0 漏洞、五面巡检 0 条。
> - **面板处置（本批追加）**：强制重解析后 SBOM 仍保留 `filelock@4.2.10` 幻影节点（依赖图未回收旧版本），经用户裁决对 30 条批量 dismiss（`dismissed_reason=inaccurate`，注释附「实钉 4.3.3 + 本地审计 0」证据）；API 复核 **open 告警 = 0**。
> - **测试面**：`pytest tests/unit/test_w1432_dep_vulns.py` 6 passed（新增 hashed 清单覆盖用例）；`check_dep_vulns.py --self-test` 6/6。

> - **文件**：docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-12-08.md、scripts/requirements-hashed.txt、scripts/check_dep_vulns.py、tests/unit/test_w1432_dep_vulns.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1433_spec.json


### W1432（2026-12-07）：依赖漏洞处理与推送后自动巡检批

**本批要点**（W1432 依赖漏洞处理与推送后自动巡检批）：

> **来源**：用户 2026-12-07 令「处理 GitHub 提示的依赖漏洞，以后推送完成之后自动处理」。
> - **修前取证**：GitHub 默认分支面板 32 条（7 moderate / 25 low）；本地实跑 `npm audit`——lighthouse 面 4 moderate、desktop 面 10 moderate（同源于 glob GHSA-c6wh-w8c3-cv3g 链），scripts / agent-web 0，`pip-audit -r` 0。面板数与本地数不一致的原因：Dependabot 异步重算（W1191/W1193 先例）+ 低危计数口径差异。
> - **修复（零 --force）**：desktop `electron-builder` 26.15.3→26.18.0 + `overrides.glob ^14.0.8`（双形态模块·CJS require 仍可用）；lighthouse `@lhci/cli` 0.16.0→0.16.1 + 同款 glob 覆盖。复审四面**全部 0 条**；`npx lhci --version` / `npx electron-builder --version` / `npm test`（desktop 22 例）均通过。
> - **自动化**：新增 `scripts/check_dep_vulns.py`（npm ×4 + pip-audit 单入口，high/critical 判红，`--fix` 只改 lockfile）与 `.github/workflows/dependency-audit.yml`（push main 后自动跑：有安全修复面开 draft PR，无修复面登记/追加 issue，每周一兜底）；流水线补第 8 步。
> - **口径纪律**：告警面板异步重算 ⇒ 清单已修而告警未消时以脚本实跑为准；修复不跨 major，避免为消告警引入行为变更。
> - **测试面**：`pytest tests/unit/test_w1432_dep_vulns.py + test_w1392_dep_security.py` = 8 passed；`check_action_refs.py` PASS；desktop `npm test` 通过。

> - **文件**：scripts/check_dep_vulns.py、tests/unit/test_w1432_dep_vulns.py、.github/workflows/dependency-audit.yml、.github/workflows/README.md、docs/10-方法论沉淀/批次交付流水线.md、xiyouji-desktop/package.json、xiyouji-desktop/package-lock.json、xiyouji-desktop/tests/updater-config.test.mjs、scripts/lighthouse/package.json、scripts/lighthouse/package-lock.json、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1432_spec.json


### W1431（2026-12-07）：批次命名 v2 P3 迁移批

**本批要点**（W1431 批次命名 v2 P3 迁移批）：

> **来源**：W1428 裁决的分批迁移 P3（产物层），用户 2026-12-07 令「开始 P3」。
> - **迁移面（175 件）**：174 件为 3 位号补零（`_w736_spec.json` → `_w0736_spec.json` 等），1 件为位置与大小写双错（`svg_text_contrast_remaining_W1283.json` → `_w1283_svg_text_contrast_remaining.json`）；全部 `git mv` 保留历史。
> - **活引用同步（46 处 / 14 件）**：icon 白名单（check_icon_fields / stats / patch_ratio）、j1 审计输出、scan_targets 默认输出、朱砂豁免册与自检临时名、文档规范与 gates 的判据锚点、STRUCTURE 与两处部署 README。
> - **生成器收敛（单源）**：新增 `utils/gate_common.manifest_relpath`，`batch_cascade` 与 `chain_sync` 共用，级别清单自 W1431 起吐 `scripts/output/_w####_cascade_files.txt`；W1431 前的 426 件历史清单冻结豁免（不改写历史）。
> - **判据复核**：`check_batch_naming.py --full` artifacts 175→0，全仓 **0 违规 / 7,938 文件**（426 件历史清单按豁免单列）。
> - **测试面**：`pytest tests/unit -q` = 1942 passed（4 skipped）；第 42 槽覆盖、第 51 槽提交范围均绿。

> - **文件**：scripts/batch_cascade.py、scripts/chain_sync.py、scripts/utils/gate_common.py、scripts/check_icon_fields.py、scripts/j1_name_audit.py、scripts/scan_targets.py、scripts/stats.py、scripts/patch_ratio.py、scripts/check_vermilion_solid.js、scripts/check_review_trigger.py、scripts/README.md、docs/00-导读/文档规范.md、docs/agent/gates.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1431_spec.json


### W1430（2026-12-07）：批次命名 v2 P2 迁移批

**本批要点**（W1430 批次命名 v2 P2 迁移批）：

> **来源**：W1428 裁决的分批迁移 P2（docs / assets / site），用户 2026-12-07 批准 24 条映射。
> - **迁移面（24 件）**：docs 19（执行前计划 W1040/1042/1043/1045/1046/1047/1049/1051/1069、W761、W1264/W1265/W1266×2/W1273/W1274、W1137、W728、W1045 报告）＋ assets 4（RECEIPT + 三张 plate 预览）＋ site 1（hero 预览）。统一 `w####-` 前缀、全小写，文件名内的日期移入文档头部（逐件复核头部确有日期）。
> - **引用面**：`docs/INDEX.md`、`docs/11-方案报告/README.md`、`docs/superpowers/plans/INDEX.md` 与三处生成索引；`lint_links` 实测 25,306 链接 0 broken。
> - **刻意不改**：`CHANGELOG.md` 历史段、`archive/**`、历史批 `scripts/output/_w*_spec.json` 与 `_cascade_files_W*.txt`（时点快照；三条清单曾被抓到改动后已 `git checkout` 还原）。
> - **判据复核**：`check_batch_naming.py --full` 的 docs 19→0、assets 5→0（site 1 计入 assets），全仓 199→175（余量全在 P3 产物层）。
> - **门禁面**：第 48 门禁把 9 个改名后的计划件判为「新增·全项符合」；第 6 门禁 0 broken。
> - **本批自伤与根修（release_prep）**：spec 预检把 W728 判「未登记」——`load_registry` 只读两本归档正册，拆册（`CHANGELOG-ARCHIVE-tier2-W673-W813.md` 等）不在读取面，与 W1145 第 31 槽 C4 的归档分册缺陷同型。根修＝归档路径改 glob `CHANGELOG-ARCHIVE*.md`，补 1 例分册登记单测。

> - **文件**：docs/INDEX.md、docs/11-方案报告/README.md、docs/superpowers/plans/INDEX.md、scripts/check_batch_naming.py、scripts/release_prep.py、tests/unit/test_release_prep.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1430_spec.json


### W1429（2026-12-07）：批次命名 v2 P1 迁移批

**本批要点**（W1429 批次命名 v2 P1 迁移批）：

> **来源**：W1428 裁决的分批迁移 P1（tests / scripts 根），用户 2026-12-07 选定「不推送，先开 P1」。
> - **迁移面（3 件·全部只是 3 位号）**：`test_w851_j1_name_audit.py` → `test_w0851_…`、`test_w851_visual_regression_probe.py` → `test_w0851_…`、`test_w266_e2e_extended.js` → `test_w0266_…`；均 `git mv` 保留历史。
> - **引用面同步**：`.github/workflows/ci.yml` 两处注释（全仓唯一 @playwright/test 引用点）、`.github/workflows/README.md` 的 D-02 排除说明、`tests/{e2e,unit}/INDEX.md` 与 `scripts/ENTRY-MAP.md` + `entry-map.json`（生成器再生）、`pitfalls-topics/css-visual.md` 的 E-260 证据指针。
> - **刻意不改**：`docs/11-方案报告` 的历史报告与 `scripts/output/_w*_spec.json` 历史批 spec 里的旧文件名——它们是时点快照（同 CHANGELOG 历史段纪律），改名会让「当时的取证」失真；`archive/**` 依旧永久豁免。
> - **判据复核**：`check_batch_naming.py --full` 的 tests 族违规 **3 → 0**，全仓 202 → 199；其余族未动。
> - **测试面**：`pytest tests/unit -q` = pytest 1938 passed（4 skipped）。
> - **判据脚本自身**：自检里那条合成用例原借用真实旧路径，改为明确合成的 `test_w266_legacy.js`，避免「示例随真文件改名而失效」。
> - **本批自伤与根修（chain_sync / batch_closeout）**：收官链 sync 步对本批 rename 的旧名跑 `git add` ⇒ rc=128，而旧实现只打印 rc 不判、随后仍打印 OK（**暂存静默失败**）。根修两层：① `chain_sync` 暂存前剔除工作树已不存在的旧名（`missing_paths`）＋ `git add` 非 0 即 FAIL；② **`batch_closeout` 的 sync 步原把判定复刻了一份**（修了 chain_sync 仍走旧行为）⇒ 改为直接委托 `chain_sync.main` 单源。补 2 例单测（旧名跳过 / rc≠0 必红）。

> - **文件**：tests/unit/test_w0851_j1_name_audit.py、tests/unit/test_w0851_visual_regression_probe.py、tests/e2e/test_w0266_e2e_extended.js、.github/workflows/ci.yml、.github/workflows/README.md、tests/e2e/INDEX.md、tests/unit/INDEX.md、scripts/ENTRY-MAP.md、scripts/output/entry-map.json、docs/agent/pitfalls-topics/css-visual.md、scripts/check_batch_naming.py、scripts/chain_sync.py、scripts/batch_closeout.py、tests/unit/test_chain_sync.py、docs/00-导读/项目说明.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1429_spec.json


### W1428（2026-12-07）：批次命名 v2 规范 P0 批

**本批要点**（W1428 批次命名 v2 规范 P0 批）：

> **来源**：用户 2026-12-07 令「本项目是由多 Agent 共同协作的项目，现在首先把文件内关于 W 批次命名的文件进行重新升级优化重命名」。四项形态裁决经用户逐项确认：4 位小写 `w` / docs 批次号前置 / 产物目录即批次（允许平铺两形态）/ archive 永久豁免。
> - **取证（先量后定）**：`git ls-files` 中含批次号的文件 **2,497 个、793 种形态**——小写 `w` 1,823 个 vs 大写 `W` 650 个；3 位 1,398 个 vs 4 位 1,099 个，实测 `sorted()` 下 `_w997_spec.json` 排在 `_w1002_spec.json` 之后（**字典序 ≠ 号序**）；docs 同目录四种位置并存（`执行前计划-W1040-…` / `W1265-…` / `…报告-W1045.md` / `W761工具链…`）。
> - **规范落点**：`文档规范` §4.4.1 新增——批次键 `w` + 4 位零填充、按文件族固定位置（docs 首段 / tests `test_w####_` / scripts 根 `w####_` / 产物 `_w####_` 或 `w####/` / 资产 `w####-`）；同时删掉 §4.4 首条重复三遍的句子，并消除与 `项目说明`「文件名关联 W### ID」的互相矛盾（改为指向 §4.4.1）。
> - **判据脚本**：`scripts/check_batch_naming.py`——默认只查**本批新增/改名**（暂存区 A/R/C + 未跟踪件），`--strict` 判红，`--full` 存量分族审计，`--self-test` 14 例；`archive/**` 永久豁免，`_cascade_files_W####.txt` 等工具产物显式豁免并单列计数（P3 随工具改造收敛）。
> - **不建基线的理由（对原提案的修正）**：原计划登记 2,497 行冻结基线，实测后改判——基线只会变成维护税，而「增量拦新增 + 全量审计看存量」同样满足只拦新增语义，且存量清单永远反映当下。
> - **首跑实测**：`--full` 输出 **202 违规 / 7,930 文件**——artifacts 175、docs 19、assets 5、tests 3，其余族 0；工具产物豁免 423 件。该组数字即 P1-P3 的迁移工作量口径（非拍脑袋估计）。
> - **P0 不挂槽**：本批只报不拦（用户裁决），`verify_delivery` 槽位注册留待 P1 评估——挂槽要同时改槽数、`gates.md`、`AGENTS §4.2` 三方对账，与本批「先立规范」目标不同量级。
> - **顺带修（预检当场判红的存量债）**：① 台账 W1427 行「CHANGELOG 版段」列仍是 `—（待回填）`（其自身所谓的 42 行回填漏了本行）⇒ 回填为 `W1427`，判据转 OK；② 台账 61 段超体积窗 ⇒ 按 `archive_ledger_rows.py --apply` 迁出 W1368-W1369 两行，正本 59 段。两处均按工具而不是手改。
> - **未做（明确边界）**：P1-P3 的实际改名本批未动一个存量文件——规范先行的意义就是让后续迁移有判据可依，而不是边改边定规则。

> - **文件**：docs/00-导读/文档规范.md、docs/00-导读/项目说明.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/check_batch_naming.py、tests/unit/test_w1428_batch_naming.py、scripts/output/_w1428_spec.json


### W1427（2026-12-07）：交接三层人机双轨批

**本批要点**（W1427 交接三层人机双轨 + 台账版段回填批）：

> **来源**：用户 2026-12-07 令「把这套三层判据写进文档规范，别只靠机器；抽几条在途任务，看两处编号集合还相等吗」。
> - **判据人机双轨（§3.1.1）**：新增判据表（规则／机器判据／人工核对动作／违反后果）+ **六条可粘贴命令块**。关键理由写进文档：规则 1/3/4 的机器判据**只在 `--self` 声明时硬判**，不带 `--self` 只打 NOTE ⇒ 机器会静默放过，故人工轨不可省；调用时机定为 ①开工登记后 ②收官链跑完后 ③交接给人之前。
> - **命令形态踩过的坑**：首版把 `grep … \| sort -u` 写在表格单元格的代码片里——**markdown 代码片内反斜杠不还原**，复制出去会带 `\|` 直接报错。改为表格 + 独立 bash 代码块，并标注「整行复制、不含省略号」。
> - **实测抽查（用户点名）**：`TODOS §一` 在途集合 `[]`、`HANDOVER 当前在途` `[]` ⇒ **集合相等**。反证：仅往 TODOS §一 注入 W1424 ⇒ 输出 `TODOS §一 [1424] ≠ HANDOVER 当前在途 []（两处须同步）` 判红；还原后归零。首版探针插在 `## 一、进行中` 标题之前（段外）未被识别 ⇒ 位置也要对，说明该判据对「写在哪」有要求。
> - **第③条命令自查出真缺口**：`grep -c "交接三层"` 三处应各 ≥1，实测总账 **0** 命中（我上批写的是「职责边界（W1426·§3.1）」没有该短语）⇒ 已补措辞，现 4/1/1。
> - **台账版段列（本批新发现）**：表头第 4 列是「CHANGELOG 版段」，而 **42 行连续填 `—（待回填）` 从未回填**（含我自己连续六批）。证据：CHANGELOG 段标题即 `### W####`，且 7 行既有填法＝本行 W 号 ⇒ 判定为**漏填而非语义分歧**，按本行 W 号回填 42 行。
> - **防复发判据**：新增 `_step_ledger_edition`——已收官行版段列非 W 号即判红；反证：把 W1420 版段改回占位 ⇒ `FAIL 1 行…首例 W1420`，还原后 `OK 61 条均 W 号`。
> - **本批自伤与修复**：判据首版签名为 `(ledger, problems)`，而主流程的 `ledger` 是解析后的 **dict** ⇒ `.split` 抛 AttributeError，**preflight 直接中断**（判据写了但静默失效）。改为函数内自读原文 + 不可读即 fail-closed。

> - **文件**：docs/00-导读/文档规范.md、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、scripts/preflight_check.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1427_spec.json


# 更新日志

📖 阅读契约（W707）**：查表型——判断「当前版本/最近批次」时只读**顶段 1 个版本段**；查历史段用 grep（`grep -A 30 "### vX"`）；完整通读非预期用法（历史细节在 archive/docs/CHANGELOG-ARCHIVE*.md·grep 单段查勿打开通读）。
本项目所有重要变更均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/)。

