# Agent 接力协议（Lv.4-1 → Lv.4-2 → Lv.4-3 集群治理 → Lv.5-1 窄场景自修正 → Lv.5-2 设计草案）

> 轨标：治理协议 · 建立：W1484（Lv.4-1）· 扩展：W1485（Lv.4-2）· 扩展：W1488（Lv.4-3）· 扩展：W1489（Lv.5-1）· 设计：W1493（Lv.5-2 草案）
> 定位：**三角色 + 三契约 + 手动触发调度器**的最小接力协议——审查只产出 findings，修复只消费 findings 出补丁，复验只跑 Harness 出 verdict；调度器只做三件事（选角色 / 传契约 / 记录状态），不调用模型、不自动派活。不扩角色、不做集群。
> 入口：docs/agent/（README.md 已随目录文档层退役·W1521）· 门禁语义：[gates.md](gates.md) · 产物样例：relay-runs 运行态（W1520 起不入库·`docs/agent/relay-runs/`，由 `agent_relay.py` 按需本地重建）

## 一、角色与边界（固定三角色，Lv.4-1 不加人）

| 角色 | 唯一输出 | 只做什么 | 明确不做 |
|---|---|---|---|
| 审查 reviewer | `findings.json`（findings.v1） | 读代码/证据/既有记录，列出缺陷：id、gate、file、line、precision、severity、message、evidence、suggested_action | 不改任何仓库文件；不替修复拿主意 |
| 修复 fixer | 代码/测试补丁（受 handoff.scope.files 限定） | 消费 findings 与 handoff，按 finding 逐条修根因并补回归测试 | 不重新审计扩范围；不改 scope 之外文件 |
| 复验 verifier | `verification.json`（verification.v1） | 只执行 handoff.verify_commands（`agent_validate` Harness + 预设验收命令），记录逐 gate verdict/exit/count 与 failed_finding_ids | 不判断「应该改什么」；不改代码 |

调度者（人/主会话手动触发）：Lv.4-1 手工写 handoff；Lv.4-2 起由 `scripts/agent_relay.py` 把「选角色 / 传契约 / 记录状态」机械化，但仍**手动触发**（无守护进程/无自动派 Agent）。

## 二、三份最小 Schema（scripts/agent_protocol/*.schema.json）

| 契约 | 文件 | 必填要点 | 说明 |
|---|---|---|---|
| findings.v1 | `scripts/agent_protocol/findings.schema.json` | schema/task/batch/role(=reviewer)/created_at/findings[]；finding 必填 id(`F-\d{3}`)/gate/file/line/precision/severity/message | finding 形态与 harness.v1 记录对齐（gate/code/file/line/precision/message）；file/line 不确定允许 null，不编造 |
| handoff.v1 | `scripts/agent_protocol/handoff.schema.json` | schema/task/batch/from_role/to_role/round/findings_ref/finding_ids/scope{files,non_goals}/state{review,fix,verify}/created_at；可选 verify_commands/context | 上下文只经文件传递：findings_ref 指向 findings.json，finding_ids 限定范围，scope 写死可改与不可改 |
| verification.v1 | `scripts/agent_protocol/verification.schema.json` | schema/task/batch/role(=verifier)/round/ran_at/gates[{gate,verdict,exit,count?,command?}]/verdict/failed_finding_ids/created_at | verdict ∈ PASS/FAIL/INFRA；FAIL 时 failed_finding_ids 非空并回到审查/修复 |

校验器（stdlib-only·只读·不调度·不写盘）：

```bash
python scripts/agent_protocol.py validate --file docs/agent/relay-runs/<run-id>/findings.json   # 示例；relay-runs 已出库（W1520）·历史 run 存 git 历史
python scripts/agent_protocol.py validate --kind handoff --file <handoff.json>
python scripts/agent_protocol.py --self-test
```

退出码：0 合规 / 1 契约违规 / 2 基础设施错误（文件不可读/JSON 不可解析）。实现只覆盖本项目 schema 用到的 JSON Schema 子集（type/const/enum/required/properties/additionalProperties(false)/items/minItems/minLength/pattern/minimum），不引入 jsonschema 第三方依赖（CI 走 hashed requirements）。

**跨字段不变量（schema 表达不了·校验器强制）**：① findings 的 id 必须唯一（handoff/verification 按 id 对账）；② verification 总体 verdict 必须与逐 gate verdict 一致（严重度 INFRA > FAIL > PASS）；③ verdict=PASS 时 failed_finding_ids 必须为空；④ verdict=FAIL 时必须非空（失败可回退到审查，上下文不丢）。

## 三、手动调度五步（一次接力 = 一轮 round）

1. **审查**：派 reviewer（只写 `findings.json`）→ 调度者跑 `agent_protocol.py validate`。
2. **交接（review→fix）**：调度者写 `handoff-review-to-fix.json`（findings_ref / finding_ids / scope.files / non_goals / state）。
3. **修复**：派 fixer（只消费 findings+handoff，写 scope 内补丁）→ 调度者 `git diff --name-only` 核对未越界。
4. **交接（fix→verify）**：调度者写 `handoff-fix-to-verify.json`，`verify_commands` 预先写死（如 `python scripts/agent_validate.py --gate a11y --json`、`python -m pytest tests/unit/test_a11y_audit.py -q`）。
5. **复验**：派 verifier（只跑 verify_commands，写 `verification.json`）。verdict=PASS → 收口；FAIL → `failed_finding_ids` 非空，回退到第 1 步（回审查，不回「互相甩锅」）。

## 四、通关判据（Lv.4-1）

一次真实任务里，三个角色交接不丢上下文，失败能回到审查而不是互相甩锅。可核对形态：

- 三份产物（findings / handoff / verification）全部过 `agent_protocol.py validate`；
- handoff 的 findings_ref/finding_ids 与 findings.json 一致（上下文不靠会话记忆）；
- fixer 改动文件 ⊆ handoff.scope.files（越界即失败）；
- verifier 的 gates 命令 ⊆ handoff.verify_commands，且 verdict 与 harness exit 镜像一致；
- FAIL 时 `failed_finding_ids` 非空且流程回到审查（本轮如 PASS，回环路径由协议与校验器负样本保证）。

## 五、首次真实任务（W1484 · T7/L-26 · round 1 PASS）

- 任务：T7——清偿遗留总账 L-26（a11y_audit E2-2 对比度 findings 行号硬编码 0 + 仅认 CSS 规则形态）。
- 产物（全部过 `agent_protocol.py validate`）：`docs/agent/relay-runs/W1484/` 下 `findings.json`、`handoff-review-to-fix.json`、`handoff-fix-to-verify.json`、`verification.json`。
- 实跑链路：
  1. 审查 Agent（只写 findings.json）：3 条 finding——F-001 行号硬编码 0（P1·exact·a11y_audit.py:530）、F-002 内联 style 裸声明不可见（P1·exact·:496）、F-003 `_extract_css_rules` 不解析 @media 嵌套块（P2·exact·:277）。
  2. 调度者交接：`finding_ids=[F-001,F-002]`；F-003 越出 T7 范围，写入 non_goals 并登记 TODOS T10（审查发现不吞）。
  3. 修复 Agent（只改 scope.files 两文件）：行号=style 块起始行+块内行偏移 / 内联 el.line；内联裸声明走独立分支复用同一对比度判定；新增 5 条回归；`scripts/a11y_audit.py` +129/-33、`tests/unit/test_a11y_audit.py` +80。
  4. 复验 Agent（只跑 verify_commands）：`agent_validate --gate a11y --json` exit 0 / PASS / count 0；`pytest tests/unit/test_a11y_audit.py -q` exit 0 / 63 passed → `verification.verdict=PASS`、`failed_finding_ids=[]`。
- 失败回环路径本轮未触发（一次 PASS）；回退语义由校验器不变量 ③④ 与负样本单测锁定（FAIL 必填 failed_finding_ids 且必须回审查/修复，不甩锅）。

## 六、Lv.4-2 调度器（`scripts/agent_relay.py`·手动触发·只做三件事）

### 6.1 三件事与状态机

- **选角色**：按 `state.json` 的 `phase` 决定 next_role（reviewer / fixer / verifier / human）。
- **传契约**：上游产物过 schema 校验后，调度器生成 `handoff.v1`（review→fix、fix→verify）写入 run 目录，不手写。
- **记录状态**：维护 `state.json`（`relay-state.v1`：round / phase / status / next_role / max_rounds / history），每次推进追加 history（event + artifact + sha256）。

**trace_id（链路追踪 ID·W1508 补齐）**：四契约（findings / handoff / verification / sediment）均含**可选** `trace_id` 字段。派生规则＝plan 显式 `trace_id` 优先，否则缺省 `<batch>:<task>`；`state.json` 落 `trace_id`，调度器生成的 handoff 与脚本化 verifier 的 verification 写同一值。**产物若携带 `trace_id` 必须与 state 一致，否则 tick 必红**（跨角色链路可追溯）；旧产物不带该字段仍然过校验（可选字段，不得破坏既有产物兼容）。

```text
init: plan.json → state(round=1, phase=review, next=reviewer)
tick(phase=review)  : findings 合规 → 生成 handoff-review-to-fix → phase=fix
tick(phase=fix)     : --fix-applied 且 --changed ⊆ scope.files → 生成 handoff-fix-to-verify → phase=verify
tick(phase=verify)  : verification.v1 合规 → PASS:done / FAIL:round+1 回退 reviewer / 预算满或 INFRA:升级 human
tick(任意 phase)    : --tokens-used 累计超 max_tokens 或墙钟超 max_minutes → escalated（先于阶段推进判定）
```

run 目录文件：`plan.json`（调度输入：task/batch/scope/verify_commands/max_rounds/max_tokens/max_minutes/trace_id/allowed_finding_ids）、`state.json`、各轮产物；round 1 命名 `findings.json` 等，round r>1 用 `-r{r}` 后缀。

### 6.2 治理三件套（对应 Lv.4-2 Boss）

| Boss | 处置 |
|---|---|
| 协调地狱 | 单一状态机 + run 目录内状态文件；人只读 `state.json` / 触发 `tick`，不靠会话记忆 |
| 责任不清 | 角色↔产物一一对应（reviewer→findings / fixer→scope 内补丁 / verifier→verification）；FAIL 由 `failed_finding_ids` 整单回退 reviewer，不互相甩锅 |
| 成本爆炸 | `plan.max_rounds`（默认 3）硬上限；用满仍 FAIL ⇒ `status=escalated`、`next=human`（System Governor 仲裁）；INFRA 不耗轮次直接升级 |

**成本上限三档（W1508 补齐）**：`max_rounds`（轮次，默认 3）＋ `max_tokens`（token 预算）＋ `max_minutes`（墙钟分钟）。后两者为**可选**，plan 给出即生效、缺省不设限（既有行为零变化）。
- `max_tokens` 的计量面是**手工上报**：`tick --tokens-used <n>` 累计写入 `state.tokens_used`——本仓调度器**不调用模型**，无自动 token 计量面，故取「声明上限 + 人工/外层上报累计」形态；若要自动计量须先有调用层。
- 任一上限触顶 ⇒ `status=escalated`、`phase=escalated_to_human`、`next_role=human`，history 记 `budget_exceeded`；**此后 tick 幂等拒推进**（不静默绿、不无限重试），须经 Governor 仲裁（`govern`）才可继续。

**状态名映射（blocked ≡ 现有实现）**：外部框架常用的 `blocked` 在本实现拆为两个语义更细的终态——**`escalated`**（预算用尽 / INFRA / 需人仲裁）与 **`awaiting_governor`**（等待 Governor 审批缝隙放行，如项目记忆提升）。两者对上层都是「停等人」，与 `blocked` 等价；**状态值不改名**（避免既有 run 产物与脚本兼容面破裂），仅在此处给出语义映射。

### 6.3 记忆分区（任务记忆 vs 项目记忆）

- **任务记忆**＝run 目录（`docs/agent/relay-runs/<run>/`）内全部文件：一次性，只在本次任务有效；调度器 `resolve_run` 强制 run 目录 commonpath 落在 `docs/agent/relay-runs/` 之内，**机器保证调度器只写任务记忆**。
- **项目记忆**＝AGENTS / pitfalls / CHANGELOG / 遗留总账 / 协议本体等治理载体：只有 Governor（人）按批次流程沉淀，禁止把一次性任务上下文写进长期规则。
- 提升条件：只有被复用的教训才由 Governor 提炼并落到项目内载体（坑表/方法论/CHANGELOG）。
- **TTL 现状说明（W1508 如实标注）**：任务记忆的「一次性」目前由**约定 + 目录边界**保证（run 目录不入长期载体、产物不跨批复用），**尚未有强制 TTL 字段或自动清理机制**。若将来要机器强制 TTL（按时间或轮次自动清理 run 目录），需另开批并同步 `resolve_run` 的边界判据——本批不扩面。

### 6.4 换实现实测（Lv.4-2 通关判据）

- 协议不变：三份 v1 schema 与 `agent_protocol.py` 零改动。
- 换角色实现：verifier 从 **LLM Agent**（W1484 实跑）换成 **确定性脚本** `agent_relay.py run-verifier`（只读 handoff.verify_commands → 子进程跑命令 → 写 verification.v1）；reviewer/fixer 沿用 W1484 Agent 产物。
- 实证 run：`docs/agent/relay-runs/W1484-swap/`（plan → init → tick → tick --fix-applied → `run-verifier` 实跑 `agent_validate --gate a11y` PASS/0 + `pytest test_a11y_audit` 63 passed → tick DONE）。同一 `verification.v1` 契约下认定一致，状态机到达 `status=done`。
- 可换边界：任意角色只要产出符合对应 schema 的文件即可接入；`agent_relay.py` 不为具体模型/实现写特例（脚本化 verifier 是首个非 Agent 实现）。

## 七、Lv.4-3 小规模集群 + 治理（固定四角色 + System Governor）

### 7.1 四角色固定（不扩到十几个）

| 角色 | 产物 | 只做什么 |
|---|---|---|
| 审查 reviewer | findings.v1 | 读代码/证据列缺陷，不改文件 |
| 修复 fixer | scope 内补丁 | 只消费 findings+handoff 修根因，不重新审计 |
| 验证 verifier | verification.v1 | 只跑 verify_commands 出 verdict（Agent 或脚本实现） |
| **沉淀 curator** | **sediment.v1** | 把本轮结果提炼为教训，并把失败归因到 **role / protocol / criterion** 之一；只提 promotion 请求，**不直接改项目记忆** |

`sediment.v1`（`scripts/agent_protocol/sediment.schema.json`）必填：schema/task/batch/role(=curator)/round/created_at/outcome(PASS|FAIL|ESCALATED)/attribution{class,detail}/lessons[{id,summary,carrier(task_only|project_memory,target?)}]/promotion{requested,requires_governor_approval=true}。跨字段不变量：① outcome=PASS ⇒ attribution.class=none；② outcome=FAIL/ESCALATED ⇒ class ∈ role/protocol/criterion 且 detail 非空（**失败必须可归因，不接受「模型今天不行」**）；③ lesson id 唯一；④ promotion.requested=true ⇒ 至少一条 carrier=project_memory。

状态机（Lv.4-3 扩展）：`review → fix → verify → sediment → (approval) → done`；FAIL 在预算内 round+1 回退 reviewer；预算用满/INFRA → `escalated` 等待 Governor 仲裁。

### 7.2 治理三件套（System Governor）

| 治理面 | 机制 |
|---|---|
| **审批缝隙**（关键写操作必须人确认） | curator 的 `promotion.requested=true` ⇒ 状态进 `awaiting_governor`（phase=approval），必须由 Governor 执行 `agent_relay.py approve --run <dir> --note "<理由>"` 才可终态；调度器只记录审批，**不写项目记忆**（promotion 落盘仍由 Governor 走批流程） |
| **成本上限** | `plan.max_rounds`（默认 3）硬上限；VERIFY FAIL 达上限 ⇒ escalated；仲裁 `requeue` 须 Governor 明确加轮（人工承担成本增量） |
| **冲突仲裁** | 升级态由 Governor 用 `agent_relay.py govern --run <dir> --class role|protocol|criterion --decision requeue|accept|close --note "..."` 裁决；history 记录 class/decision/note（可归因） |

Governor 命令：`approve`（审批 promotion）/`govern`（仲裁升级）/`list`（跨批读所有 run 状态）。人类角色从「编排者」变为 System Governor：定义边界（plan.scope）、审批例外（approve）、处理仲裁（govern）。

### 7.3 跨批连续运行（可读性）

`python scripts/agent_relay.py list` 扫描 `docs/agent/relay-runs/*/state.json`，按 run 输出 batch/status/phase/round/next——多批 run 并在同一根下；每个 run 状态文件隔离（任务记忆互不污染）。

### 7.4 首个四角色真实 run（W1488 · T9）

- run：`docs/agent/relay-runs/W1488-t9/`（plan → review findings → handoff → fix 补丁 → 脚本化 verifier → sediment → Governor approve → done；产物全部过 schema 校验）。
- 与 `W1484-swap`（Lv.4-2 换实现 run）并存，`agent_relay.py list` 跨批可读（W1484 + W1488）。

## 八、非目标（Lv.4-3 明确不做·留给 Lv.5 及以后）

- 不做自动派活守护进程/消息队列/多模型并行集群（角色固定 4 个，调度仍手动触发）。
- 调度器不调用任何模型；模型/Agent 的派发仍由人手动触发或由确定性脚本执行明示命令。
- 不把 schema 校验升格为门禁/CI 阻断（升格须另行审批）。
- 不碰正文/数据自动修改（Lv.5 议题：先在非生产窄场景自演化，正文/数据永远人工审批）。

## 九、Lv.5-1 非生产窄场景自修正（`scripts/selfheal_loop.py`·候选 patch + 人工审批缝隙）

> 只做**一个窄场景**：治理/文献索引类非正文目录内的**相对链接断链**（目标为 `.md`/`.html`）。正文（docs/01-06）、数据（dataset/）、站点（site/）永不自动改。

### 9.1 五段回路（观察 → 诊断 → 候选 → 验证 → 提交待批）

| 段 | 机制 | 写盘边界 |
|---|---|---|
| 观察 | `scan_broken()`：只扫允许根内 `.md/.html`，代码块/行内代码遮蔽后匹配相对链接，目标不存在即断链 | 只读 |
| 诊断 | `diagnose()`：按**同名文件在 docs/ 下唯一**才生成修法（重算相对路径）；0 或多候选 → `unresolved` 不猜 | 只读 |
| 生成候选 | `build_patch()` 产出 unified diff `candidate.patch` + `report.json` | 只写 run 目录（`docs/agent/relay-runs/<run>/`） |
| Harness 验证 | `verify`：策略检查（允许根/禁止面）+ 内存打补丁后范围内断链归零 + `git apply --check` → `verify.json`（PASS/FAIL） | 只写 run 目录 |
| 审批缝隙 | 默认 `status=candidate_pending_approval`；`apply` 必须有 `verify.json`(PASS) + `approve.json`（Governor 显式 `approve --note` 且 patch sha256 一致）；否则拒绝 | 未审批前源文件逐字节不变 |

### 9.2 命令（手动触发）

    python scripts/selfheal_loop.py run --scope docs/S4-学术投稿/06-文献 --run docs/agent/relay-runs/W1489-selfheal
    python scripts/selfheal_loop.py verify --run docs/agent/relay-runs/W1489-selfheal
    python scripts/selfheal_loop.py approve --run docs/agent/relay-runs/W1489-selfheal --note "<Governor 理由>"
    python scripts/selfheal_loop.py apply --run docs/agent/relay-runs/W1489-selfheal

`apply` 后仍需正常批流程：`verify_delivery` → 提交/推送（部署在批次门禁与 Governor 手中，脚本不提交不推送）。

### 9.3 真实窄场景候选记录

- **首次候选（W1489 → W1490 落地）**：scope `docs/S4-学术投稿/06-文献`；观察 **4 条断链**（`PDF/INDEX.md` 中 3× `00-文献清单.md` 与 1× `../04-文献研究/…` 相对路径层级错误）→ 诊断 4/4 唯一 → 候选 patch 4 行；`verify` PASS（4→0、apply --check、policy 0 错）；W1490 Governor 审批（`approve.json`）后 `apply`（`applied.json`），范围内断链归零。
- **扩面候选（W1490 产出 → W1491 落地）**：ALLOWED_ROOTS 增 `docs/S4-学术投稿/02-大纲与规划`；scope `docs/S4-学术投稿/02-大纲与规划`；观察 **3 条断链**（`设计方向-大纲.md` 中 3 处 `同方向文献调研-设计方向-古典文学可视化本土美学.md` 应指向 `../05-投稿/装饰投稿/`）→ 诊断 3/3 唯一 → `verify` PASS（3→0、apply --check、policy 0 错）；产物 `docs/agent/relay-runs/W1490-selfheal/`；W1491 Governor `approve --note` 后 `apply`（`approve.json` / `applied.json`），范围内断链 3→0。
- **父仓登记纪律（W1492）**：S4 是本地-only（父仓 .gitignore 忽略、CI 克隆不存在），父仓台账/CHANGELOG/门禁登记**只写 git tracked 路径**，不得登记 S4 实际路径或 `.git`；治理门禁台账文件清单判据只认 `git ls-files`（不再用磁盘存在兜底），否则会出现「本地绿、CI 红」。
- **边界说明（S4 目录性质 · W1491 更新）**：`docs/S4-学术投稿/` 是**本地学术投稿材料**——由**目录内独立本地 Git 仓**（`docs/S4-学术投稿/.git`，**不配置任何 remote**、历史仅本地）纳管（565+ 文件、`__pycache__`/`*.pyc` 不入库）；父仓库 `.gitignore` 仍整目录忽略（`git ls-files docs/S4-学术投稿` = 0），因此**公开 GitHub 仓库零暴露**，S4 的 apply 也不会产生父仓 Git diff / 不经 CI 部署。审计留痕仍落父仓 `docs/agent/relay-runs/`（`report/verify/candidate.patch/approve/applied`）。若日后需公开 S4，须 Governor 单独决策并审查脱敏，不属于自修正回路权限。

### 9.4 非目标与扩面冻结（Lv.5-1 边界 · W1493 冻结）

- 不改正文/数据/门禁语义/豁免规则；不自动部署；不调模型；不做多场景通用自演化（转 Lv.5-2 设计，见 §十）。
- **扩面冻结（用户 2026-12-17 令·W1493）**：`ALLOWED_ROOTS` 冻结于现有 5 条（`docs/11-方案报告`、`docs/agent`、`docs/10-方法论沉淀`、`docs/S4-学术投稿/06-文献`、`docs/S4-学术投稿/02-大纲与规划`），不再新增允许根；`05-投稿` 等 32 条多候选/缺失目标断链保持人工处置、不纳入自修正。冻结由 `tests/unit/test_selfheal_loop.py::test_allowed_roots_frozen` 守卫：新增根必须改测试并走 Governor 审批。

## 十、Lv.5-2 受控扩面闭环（W1493 起草 → W1494 最小包已实施·D2 细则待拍板）

### 10.1 背景与定位

- Lv.5-1 已交付「相对链接断链」窄场景五段回路，并在 06-文献 / 02-大纲 两处实测落地 7 处断链（范围归零）；扩面按 §9.4 冻结。
- Lv.5-2 **不直接扩大目录**：先定死边界与提升通道，再用「一类一入」纳新诊断类型。本草案只设计、不实施；待拍板项见 §10.4。

### 10.2 三个待决问题（显式推荐）

| # | 问题 | 推荐 | 理由 | 备选与代价 |
|---|---|---|---|---|
| D1 | 公开站页面 / 正文是否永久排除？ | **是·永久排除** `docs/01-06`、`dataset/`、`source/`、`site/`；自修正只作用于治理/报告类 tracked 文档与本地 S4 | 公开页是发布面，自动候选的误报/内容风险会直接外溢并牵连引文与门禁；排除后不可逆风险为零 | 若未来开放，须独立 Lv+ 并做脱敏/灰度/回滚演练，成本高 |
| D2 | 候选提升通道？ | **双轨**：A 轨 tracked 文档（approve→apply→常规批门禁→commit/push，CI 可见）；B 轨 local-only S4（approve→apply→本地嵌套仓提交，永不推送） | tracked 改动必须走 CI 可见路径、不能绕门禁；S4 按 §9.3 永不公开，只能本地留痕 | 单轨统一会导致 S4 暴露或 tracked 绕门禁，均不可接受 |
| D3 | 扩面方式？ | **一类一入审批制**：新诊断类须提交「判据规则 + 必红/必绿样本 + 假阳性预扫报告 + 影响目录清单」，Governor 批准后单独小批落地；不做通用自动演化 | 每类判据误报形态不可预知，批量放权等于把未验证判据扩散全仓 | 直接放权自动发现新场景：实现省事但误报可控性最差，不推荐 |

### 10.3 建议的 Lv.5-2 最小实施包（批准后另批）

1. **允许根最小权限（收缩 `docs/agent`）**：目录白名单 + 文件黑名单——排除 `AGENTS.md`、`RULES.md`、`pitfalls*`、`gates.md`、`MAINTAINING.md`、本协议、各 `INDEX.md`/`README.md`、`relay-runs/**`；自修正不得改治理本体（当前 `docs/agent` 整目录放行是 Lv.5-1 的已知宽口）。
2. **manifest 多候选一次审批**：一个 run 可含多文件 manifest（逐文件 sha256 + 统一 patch）；`approve` 绑定 manifest sha；`apply` 校验全部 sha 后一次性落盘；任一门禁红即 `revert` 并把失败写回 run（回滚留痕）。
3. **机器判据**：policy 黑白名单单测（黑名单路径必拒）；manifest sha 篡改拒绝；回滚路径测试；允许根冻结守卫（已有）。
4. **观察指标与停线**：记录 候选提出/批准/拒绝数、误报率、门禁回归次数；同一类 10 次候选出现 ≥2 次误报 ⇒ 自动停该诊断类并升级 Governor；任何治理文件命中黑名单 ⇒ 立即停线。

### 10.4 拍板记录（3 项）

1. **D1 公开站页面/正文永久排除**——用户 2026-12-17 已同意（✅）。
2. **D3/A 轨边界 允许根 `docs/agent` 黑名单排除治理文档**——用户 2026-12-17 已同意（✅）。
3. **实施节奏 首包只做治理硬化（最小权限 + manifest + 回滚 + 观察指标），不新增诊断场景**——用户 2026-12-17 令「先改最小包」（✅ 已按此实施，见 §10.6）。
4. **D2 双轨落地**——用户 2026-12-17 三条全部同意（✅）：一次 run 不混轨 + `git check-ignore` 自动定轨并在 report/manifest/verify/approve 标注；B 轨 `apply` 需 `--track B`（或 `--track local`）二次确认；A 轨门禁红保持人工 `revert`（不自动批调用）。已按此写入脚本（W1495·见 §10.6/§10.7）。

### 10.5 非目标（Lv.5-2 边界）

- 不改正文/数据/门禁语义/豁免规则；不接模型；不自动推送/部署；不纳 `05-投稿` 多候选/缺目标断链；不做跨仓库通用自演化。

### 10.6 W1494 最小包实施记录（已落地）

| 项 | 实施 |
|---|---|
| 最小权限黑名单 | `AGENT_FORBIDDEN_FILES`(`AGENTS.md`/`RULES.md`/`gates.md`/`MAINTAINING.md`/`agent-relay-protocol.md`/`INDEX.md`/`README.md`) + `pitfalls*` + `relay-runs/**`：`is_governance_path()` 统一拒绝，扫描阶段跳过、`_policy_check` 命中即报错 |
| manifest 多候选 | `run` 支持多个 `--scope`；`manifest.json`（`selfheal-manifest.v1`）逐文件记 `sha256_before`/`sha256_after`/`edits` 与 `patch_sha256`；`report.json` 记 `manifest_sha256` |
| 双 sha 审批/应用 | `verify.json`/`approve.json`/`apply` 全链校验 patch+manifest 双 sha；`apply` 前逐文件 before 未漂移，落盘后逐文件 after 不符即自动反打回滚并失败 |
| 回滚 | `revert --run --note`：校验 current==after → 反打 patch → 校验恢复==before → 写 `reverted.json`；二次/漂移拒绝 |
| 停线指标 | `stats` 汇总 candidates/applied/reverted/stopline；同一场景最近 10 个候选回滚（误报）≥2 ⇒ `stopline_active` 阻断新 `run`（Governor 复核后处置）；`--self-test` 5/5、`test_selfheal_loop` 19 passed |
| D2 双轨强制（W1495） | `track_of()` 按 `git check-ignore` 自动判 A/B 并记入 report/manifest/verify/approve（截获篡改：verify 校验 track 与当前实况一致）；**一次 run 混轨直接拒绝**；B 轨（local-only）`apply` 必须 `--track B`（或 `--track local`）二次确认；`--track` 与候选轨不符拒绝；A 轨门禁红仍人工 `revert --run --note`（推荐已获同意） |
| 测试 | `test_selfheal_loop` 19→**23 passed**（新增：双轨判定与混轨拒绝 / B 轨 apply 二次确认与 `--track local` 等值通过 / A 轨错传 B 拒绝 / report track 篡改 verify 必拒）；`--self-test` 5→**6/6** |

### 10.7 D2 双轨落地细则（已拍板·W1495 已落地）

**分轨判定（不由人挑）**：按路径自动定轨——被父仓 `.gitignore` 忽略（`git check-ignore` 命中）的允许根（当前只有 `docs/S4-学术投稿/*`）走 **B 轨 local-only**；其余 tracked 允许根（`docs/11-方案报告`、`docs/10-方法论沉淀`、`docs/agent` 黑名单外内容文档）走 **A 轨 tracked**。**建议一次 run 不混轨**（A/B 分 run），因为两者审批后的落地动作不同（A 需批门禁+提交推送，B 只本地提交），混轨会让「这个 patch 到底该不该 push」产生歧义。

| 段 | A 轨（tracked 文档） | B 轨（local-only S4） |
|---|---|---|
| 观察/候选/verify | `run` 只写 run 目录（入库留痕）；manifest 记 tracked 文件 sha | 同 A；manifest 记本地 S4 文件 sha（父仓无 diff） |
| 审批 | Governor `approve --note`（双 sha 绑定） | 同 A（Governor 必须知情：CI 无法验证 B 轨文件） |
| 落盘 | `apply` 改工作区文件 | `apply` 改本地 S4 文件 |
| 门禁/提交 | 必跑 `verify_delivery.py` 全量 → `safe_commit` → push → CI 7/7；run 目录审计产物与改动同批入库 | 不需要也不产生父仓代码 diff；本地 S4 独立仓（无 remote）提交该改动；父仓只提交 run 目录审计产物 |
| 失败/门禁红 | `revert --note` 回滚文件并写 `reverted.json`（计停线），按批提交回滚 | `revert --note` 恢复本地文件 + 本地仓反向提交 |
| 审计与信任边界 | CI 可见、可复核、可自动部署 | 仅本地审批+本地仓记录；永不 push、不进 Pages、不写 S4 路径进父仓台账（W1492 教训） |

- **拍板与落地（用户 2026-12-17 三条同意 · W1495 实施）**：
  1. ✅ 一次 run 不混轨：`cmd_run` 对全部 `--scope` 求轨集合，多轨直接 FAIL「混轨禁止」；`track_of()` 用 `git check-ignore`（非 git 环境按 S4 约定 fail-closed 归 B）判定，`track` 写入 `report/manifest/verify/approve` 四处并跨文件校验；`verify` 另核当前轨与 report 一致（防伪造）。
  2. ✅ B 轨 `apply` 二次确认：`--track B` 或 `--track local`（等价）方可落盘；不传或传错（A/B 不符）一律拒绝并保持源文件不变。
  3. ✅ A 轨门禁红 `revert` 保持人工命令：`revert --run <run> --note "<门禁红/误报原因>"`（不自动批调用；具体命令见 §9.2 同族用法）。
- **A 轨命令序列**：`run --scope <tracked 根>` → `verify` → `approve --note` → `apply` → `verify_delivery.py` 全量 → `safe_commit` → push → CI；门禁红 `revert --note`。
- **B 轨命令序列**：`run --scope docs/S4-学术投稿/06-文献`（track=B）→ `verify` → `approve --note` → `apply --track local` → 本地 S4 独立仓提交（无 remote）；父仓只提交 run 审计产物；门禁/误报 `revert --note`。


## 十一、锚点漂移诊断预扫（W1496 预扫 → W1497 用户批准并落地同文件高置信类）

### 11.1 口径与范围

- **候选类**：同文件 / 相对 `.md` 链接的 `#fragment` 断锚（目标标题被改写、编号重排、空格→连字符差异、手写 TOC 误拼等导致的「锚点漂移」）。**只诊断**：不改源文件、不改 `selfheal_loop.py`、不新增运行命令，待 Governor 按 §10.2 D3「一类一入」批准后另批落地。
- **扫描范围（冻结）**：5 个允许根内 `.md` 共 **470 个文件**：`docs/11-方案报告`、`docs/agent`、`docs/10-方法论沉淀`、`docs/S4-学术投稿/06-文献`、`docs/S4-学术投稿/02-大纲与规划`。排除：正文 `docs/01-06`、`dataset/`、`source/`、`site/`、`archive/`、外链/`file:` 链接、空 fragment、代码块与行内代码。
- **锚点集合口径**：GitHub 式 heading slug（小写、去标点、空格→`-`、重复标题后缀 `-N`）∪ 显式 `<a name/id>`；链接 fragment URL-decode 后精确匹配（大小写回退）。目标文件内 `.html` 支持 `id/name`；目标缺失单列。

### 11.2 预扫结果（report 原在 relay-runs/W1496-anchor-drift/——relay-runs 已出库 W1520·git 历史可恢复）

| 指标 | 数值 |
|---|---|
| 扫描 .md 文件 | 470 |
| `#fragment` 链接 | 1148（同文件 1146 / 跨文件 2） |
| 命中合法锚点 | 1116（97.2%） |
| **断锚** | **32（2.8%）**——全部在 `docs/11-方案报告`；其余 4 个允许根 0 |
| 目标文件缺失 | 0 |
| 高置信唯一候选（可自动生成候选） | 27（top 相似度 ≥0.75 且领先 ≥0.08） |
| 人工/模糊（不猜） | 5 |

- **五处人工/模糊**：`外部评审回应与逐项核查报告-2026-10-17.md:19`（#七后续行动→七后续行动w776-全部执行完毕）、`工作复盘与优化分析报告-2026-11-27.md:24`（#附录-b-区间批次清单→…26-批主题分组）、`T10-…-2026-10-22.md:31`（#14-三项开放项…）、`T137-…-2026-11-23.md:20`（#附录，无对应标题）、`T26-…-2026-10-25.md:31`（#附录-c术语表与保留项清单→附录-c术语表）。
- **27 处高置信唯一**多为：TOC 手写 slug 缺编号前缀/空格连字符（如 `#附录-a复算命令与证据索引` → 正确 slug `附录-a-复算命令与证据索引`）、章节标题增补后缀（`七后续行动` → `七后续行动w776-全部执行完毕`）、编号重排（T26 旧 7/8/9 → 实为 11/12/13）等；**其中 `T137` 的 `#附录` 无候选，应保留人工**。
- **允许根外观察（不纳入候选）**：`docs/S3-方法论外部分享` 2 条（`CHANGELOG.md#W300` 窗口已归档 / `file-index.md#W300-…` 索引无该段）；`docs/S4` 1 条 `file://` 链接（非相对锚点，规则排除）。

### 11.3 假阳性与风险清单（落地前必须锁死）

1. slug 规则差异：GitHub 对全角标点、emoji、连续空格、重复标题后缀的处理细节可能与本探针不同 → 落地前用必红/必绿样本锁定（含重复标题与显式 `<a id>`）。
2. 同文件锚点自动改：仅允许「top 唯一 + margin 达标」生成候选；5 处模糊一律不猜（写入 `unresolved` 候选，不产出 patch）。
3. 跨文件/相对路径 + fragment 本次仅 2 条且全部合法；是否纳入首批可另议（建议**首批只做同文件锚点**，跨文件留后）。
4. 公开面边界沿用 §10.2 D1：`site/` 页面不纳入；`docs/11-方案报告` 属 A 轨（tracked），B 轨 S4 目前 0 断锚。
5. 站点外链/HTML 页面与 CSV/JSON 索引不在本类范围（不做跨类型推断）。

### 11.4 一类一入审批与 W1497 落地记录（已批·已落地）

- **批准（用户 2026-12-18 令「T12 批准，先处理 27 处高置信候选」）**：只做「允许根内同文件 `#fragment` 断锚」；首批仅收高置信唯一（top 相似度 ≥0.75 且领先 ≥0.08）；人工 5 处不猜。
- **落地件（W1497）**：`scripts/selfheal_loop.py` 新增场景常量 `ANCHOR_SCENARIO="anchor-drift-internal-fragment"` 与 `--scenario anchor-drift`（默认仍 `links`，旧场景语义不动）；`_slug` GitHub 式 heading slug（重复标题 `-N`）∪ 显式 `<a id/name>`；`scan_anchor_broken` / `diagnose_anchor`；manifest/report/verify/approve 全链记录 `scenario` 并互核；anchor verify 允许**已声明 unresolved 集**留存（`remaining ⊆ declared`，其余必零），防吞人工项；apply/revert/track/停线沿用原机制。
- **真实 run（`docs/agent/relay-runs/W1497-anchor-drift/`）**：scope `docs/11-方案报告`（A 轨）；`broken=32 resolved=27 unresolved=5 files=16`；verify `PASS broken_after=5 git_apply_check=True`；Governor `approve --note "T12 批准…"` → `apply`；27 处锚点修正落入 16 个文档，剩余 5 处人工留白（外部评审 10-17#七后续行动 / 工作复盘 11-27#附录-b / T10 14-三项开放项 / T137#附录 / T26#附录-c）。
- **测试**：`--self-test` 6→**7/7**（+T7 锚点 slug/重复后缀/显式锚）；`test_selfheal_loop` 23→**26 passed**（新增：锚点扫描跳过合法/显式/代码块；run→verify PASS→approve→apply 修 1 留 1；篡改未声明 unresolved 后 verify 必红）。
- **5 处人工收口（W1500·用户 2026-12-18 逐条确认「1–5 都同意」）**：只动 5 个报告的目录行、正文标题未改——① 外部评审 10-17:19 锚点+文字对齐 `### 七、后续行动（W776 全部执行完毕）`；② 工作复盘 11-27:24 对齐 `## 附录 B 区间批次清单（26 批·主题分组）`；③ T10:31 锚点+文字对齐 `## 14. 开放项的收敛建议（5 条开放条目 / 3 个根因·含实证修正）`（旧目录「三项开放项」为陈旧文案）；④ T137:20 目录 `[附录](#附录)` 全文件无对应标题/内容 → 删除死项后发现第 48 门禁 C03「附录」为新增缺失（模板要求 §4.2 附录；原仅 TOC 字面占位），遂按模板补齐**真实附录节「附录：复核命令与证据索引」**（只汇编正文已引用的 4 条复核入口与证据位置，不新增结论）并回填有效锚点；⑤ T26:31 对齐 `## 附录 C：术语表` 并删去不存在的「保留项清单」文案（正文仅第 337 行验收表一句提及，无清单）。复扫 `scan_anchor_broken(docs/11-方案报告)=0`；`--self-test` 7/7。
