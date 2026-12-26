# CLAUDE.md — Claude Code 专属层

@AGENTS.md

> **导入说明**：上行 `@AGENTS.md` 为 Claude Code 确定性导入——每会话自动加载 Agent 行为地图
> （极简根指令 10 条 / 路由表 / 常用命令 / 治理契约指针）。本文件**不复制其内容**（W1279 退役收敛：
> 原 17 条速查的角色由地图承载，写作纪律归 docs/00-导读/文档规范.md §4.9、报告落位归 §11.1、
> 微批节奏归设计档）。

## Claude Code 专属

- 接手导航：本文件（导入自动生效）→ `python scripts/agent_start.py`（事实摘要）→ 按地图路由表行动。
- 改治理文件前先读 docs/agent/MAINTAINING.md（退役三标准 / 添加前四问 / 体积预算）。
- 本文件 ≤60 行（32 槽 C3）；禁版本号/计数漂移字面量（32 槽 C4）。
