# Agent 接力协议（Lv.4-1 · 手动调度）

> 轨标：治理协议（Lv.4-1 产出）· 建立：W1484（2026-12-17）
> 定位：**三角色 + 三契约 + 人工调度**的最小接力协议——审查只产出 findings，修复只消费 findings 出补丁，复验只跑 Harness 出 verdict。不扩角色、不做自动调度、不做集群。
> 入口：[docs/agent/README.md](README.md) · 门禁语义：[gates.md](gates.md) · 产物样例：[relay-runs/W1484/](relay-runs/W1484/)

## 一、角色与边界（固定三角色，Lv.4-1 不加人）

| 角色 | 唯一输出 | 只做什么 | 明确不做 |
|---|---|---|---|
| 审查 reviewer | `findings.json`（findings.v1） | 读代码/证据/既有记录，列出缺陷：id、gate、file、line、precision、severity、message、evidence、suggested_action | 不改任何仓库文件；不替修复拿主意 |
| 修复 fixer | 代码/测试补丁（受 handoff.scope.files 限定） | 消费 findings 与 handoff，按 finding 逐条修根因并补回归测试 | 不重新审计扩范围；不改 scope 之外文件 |
| 复验 verifier | `verification.json`（verification.v1） | 只执行 handoff.verify_commands（`agent_validate` Harness + 预设验收命令），记录逐 gate verdict/exit/count 与 failed_finding_ids | 不判断「应该改什么」；不改代码 |

调度者（Lv.4-1 = 人工/主会话手动触发）：选角色、传契约、记录状态（写 handoff.json），不做自动编排。

## 二、三份最小 Schema（scripts/agent_protocol/*.schema.json）

| 契约 | 文件 | 必填要点 | 说明 |
|---|---|---|---|
| findings.v1 | `scripts/agent_protocol/findings.schema.json` | schema/task/batch/role(=reviewer)/created_at/findings[]；finding 必填 id(`F-\d{3}`)/gate/file/line/precision/severity/message | finding 形态与 harness.v1 记录对齐（gate/code/file/line/precision/message）；file/line 不确定允许 null，不编造 |
| handoff.v1 | `scripts/agent_protocol/handoff.schema.json` | schema/task/batch/from_role/to_role/round/findings_ref/finding_ids/scope{files,non_goals}/state{review,fix,verify}/created_at；可选 verify_commands/context | 上下文只经文件传递：findings_ref 指向 findings.json，finding_ids 限定范围，scope 写死可改与不可改 |
| verification.v1 | `scripts/agent_protocol/verification.schema.json` | schema/task/batch/role(=verifier)/round/ran_at/gates[{gate,verdict,exit,count?,command?}]/verdict/failed_finding_ids/created_at | verdict ∈ PASS/FAIL/INFRA；FAIL 时 failed_finding_ids 非空并回到审查/修复 |

校验器（stdlib-only·只读·不调度·不写盘）：

```bash
python scripts/agent_protocol.py validate --file docs/agent/relay-runs/W1484/findings.json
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

## 六、非目标（Lv.4-1 明确不做·留给 Lv.4-2/Lv.4-3）

- 不做自动调度器、不做消息队列、不做多角色并行（Lv.4-2 协同协议化 / Lv.4-3 小规模集群）。
- 不做记忆层（任务记忆 vs 项目记忆）——Lv.4-2 议题。
- 不把 schema 校验升格为门禁/CI 阻断（本批只做协议与校验器；升格须另行审批）。
