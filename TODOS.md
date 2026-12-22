# TODOS.md — 待办清单（实时更新 · 完成即删）

> 轨标：任务清单（运维面）
> **维护契约**：① 本文件只列**未完成**项——每完成一项先跑该行的「判据」，再**从本文件删除**，结论写入 CHANGELOG（批次面）与 HANDOVER（状态面）；② 新增项必须带**判据**（可执行、可复算），无判据不进表；③ **续接可见性（W1411 立·W1521 收敛为单源）**：在途状态唯一落 [HANDOVER.md](HANDOVER.md)「当前在途」（本文件不再承载在途，原 §一 已退役）；后续任务随时登记 §二；任何时刻中断，接手方按 HANDOVER → 台账即可续做；④ 每会话并行会话各自登记后续项，收官只删自己那项。
> **与总账分工（W1426·文档规范 §3.1）**：本文件＝**后续队列**；跨批未清偿欠账只在 [docs/00-导读/遗留总账.md](docs/00-导读/遗留总账.md) 记 L-xx。被排期的欠账须在本文件写明「清偿 L-xx」，收官回填总账——**不得只写总账**（账本沉底＝中断后接不上）。
> 录入规则细则见 [docs/00-导读/文档规范.md](docs/00-导读/文档规范.md)；批次流程见 [docs/10-方法论沉淀/批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md)。
> 最后更新：2026-12-23（T8 parse5 漏洞处置登记·Dependency Audit 红因）

## 一、挂起交付（下一批首笔提交带走）

> 用户 2026-11-27 裁决：不单独占一次推送，并入**下一批 W 批次的首笔提交**。

- **（W1525 收官登记 2026-12-22）本 TODOS 行 + 末批反填的台账 W1524 hash** 由 W1526 首笔带走——随批 autodraft 自然入库，无需单独动作
- 另有一未决机理项随 W1526 根因：主笔 1de0aedc4 漏 rss/vermilion/w9999 三件重刷产物（三事实矛盾未闭环·已录 chore 143834865 笔信息）——W1526 开工时先查，若定位须落坑表

## 二、待办

| # | 方向 | 事项 | 判据（怎么算做完） |
|---|---|---|---|
| T5 | S2 分享发布 | 12 篇 A2 随笔 + 15 篇 A4 专题 → 博客 / 公众号 / 知乎（**外发动作需用户拍板**） | 用户裁决后逐篇发布并回填链接 |
| T6 | S4 学术投稿 | 基于 `docs/04-文化与历史背景/` + 学术论文索引 50 条撰写投稿 | 用户裁决后成稿并通过引文硬验证 |
| T7 | 工程化 | **W1526 慢步治理批**（用户 2026-12-22 令「收官完 W1525 后按此开」·四杠杆已全拍板·W1525 step_seconds 实测立项）：**首步=漏三件机理根因**（主笔 1de0aedc4 漏 rss/vermilion/w9999·落坑表或守卫）；杠杆 ① verify 段间并行化（155.4s·85 槽多数独立）② pytest xdist（171.7s）③ mutation 分桶/共享 worktree（58.1s）④ L-02 页 sha 缓存模式推广至 index 等（67.4s） | 收官链 step_seconds 合计较 W1525 基线 **543.5s 下降 ≥25%** 且 pre_push_gate 全绿；漏件机理定位并落坑表/守卫 |
| T8 | 工程化/安全 | **agent-web parse5 漏洞处置**（GHSA-wp8c-jm64-5g84·high×2·semver 内无修复须 --force 跨大版本）+ Dependency Audit workflow 红（自动开 PR 被仓库设置拦：GHA 不允许创建 PR）——两条路：① 用户在仓库 Settings→Actions→General 勾选「Allow GitHub Actions to create and approve pull requests」后重跑自动开 PR；② 本地 `npm audit fix --force --package-lock-only` + agent-web 构建/测试实测后随批提交（--force 会升 cheerio/parse5 大版本·须实测渲染链）。暴露面参考：agent-web 仅回环监听本地工具·DoS 风险实际较低，但 main CI 面须归绿 | 判据：Dependency Audit workflow 对 main 恢复 success（gh run list）且 parse5 版本脱离 GHSA-wp8c-jm64-5g84 受影响区间（npm ls parse5） |

## 三、使用方式（一分钟）

```bash
# 接手：先看 HANDOVER「当前在途」与本文件待办判据
Get-Content HANDOVER.md -TotalCount 40
Get-Content TODOS.md -TotalCount 30

# 做完一项：跑该行判据 → 从本文件删除该行 → 更新「最后更新」行 → 结论写 CHANGELOG/HANDOVER
```
