# TODOS.md — 待办清单（实时更新 · 完成即删）

> 轨标：任务清单（运维面）
> **维护契约**：① 本文件只列**未完成**项——每完成一项先跑该行的「判据」，再**从本文件删除**，结论写入 CHANGELOG（批次面）与 HANDOVER（状态面）；② 新增项必须带**判据**（可执行、可复算），无判据不进表；③ **续接可见性（W1411 立·W1521 收敛为单源）**：在途状态唯一落 [HANDOVER.md](HANDOVER.md)「当前在途」（本文件不再承载在途，原 §一 已退役）；后续任务随时登记 §二；任何时刻中断，接手方按 HANDOVER → 台账即可续做；④ 每会话并行会话各自登记后续项，收官只删自己那项。⑤ **「最后更新」头行模板（W1555 立·第 74 槽 C7 + 登记面闸机器判红）**：只留最新 1–3 批，每条只写「YYYY-MM-DD（W### 主题）」且 ≤40 字；禁止写判据/实测/单测等验证细节、禁止堆历史（结论写 CHANGELOG）；超出即红，判据唯一事实源 `scripts/utils/update_chain.py`。
> **交接三层（W1426·文档规范 §3.1）**：本文件＝**后续队列**（状态与断点见 [HANDOVER.md](HANDOVER.md)）；跨批未清偿欠账只在 [docs/00-导读/遗留总账.md](docs/00-导读/遗留总账.md) 记 L-xx。被排期的欠账须在本文件写明「清偿 L-xx」，收官回填总账——**不得只写总账**（账本沉底＝中断后接不上）。
> 录入规则细则见 [docs/00-导读/文档规范.md](docs/00-导读/文档规范.md)；批次流程见 [docs/10-方法论沉淀/批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md)。
> 最后更新：2026-12-28（W1557 T14 发布镜像与快照门禁①②）·2026-12-28（W1556 T11 契约拓扑核定清偿 L-31）·2026-12-28（W1554 T13 页面生成器与四样板落地）·（W1550 及更早批次详见 CHANGELOG.md）

## 一、挂起交付（下一批首笔提交带走）

> 用户 2026-11-27 裁决：不单独占一次推送，并入**下一批 W 批次的首笔提交**。


## 二、待办

| # | 方向 | 事项 | 判据（怎么算做完） |
|---|---|---|---|
| T5 | S2 分享发布 | 12 篇 A2 随笔 + 15 篇 A4 专题 → 博客 / 公众号 / 知乎（**外发动作需用户拍板**） | 用户裁决后逐篇发布并回填链接 |
| T6 | S4 学术投稿 | 基于 `docs/04-文化与历史背景/` + 学术论文索引 50 条撰写投稿 | 用户裁决后成稿并通过引文硬验证 |
| T14 | 发布镜像与快照门禁 | 清偿 L-32（**W1557 已落地①②·余 ③④ 两残留**）：① `check_content_publish.py` 挂第 87 槽——镜像 43/43 同哈希零多杂 ✅ ② `check_snapshot_parity.py` 挂第 88 槽——4 页快照/页内回退与 HTTP 数据等值 + endpoint 相对路径 ✅（镜像本体与相对 endpoint 已由 W1554 build_pages 建好，本批补门禁防线）。**余 ③ Pages 部署后抽验 ≥5 页数据加载无 404（须先推送·两门禁已给本地保证）④ Electron 侧断言打包产物含 `site/content/dataset/`（须 xiyouji-desktop 本地检出——规格 §3.3 断言归其 tests/·打包脚本无需改：extraResources 整取 ../site）** | ①② 已闭环：`py -3 scripts/check_content_publish.py --gate` 与 `py -3 scripts/check_snapshot_parity.py --gate` 双绿 + 自证 6 类负样本全红 + `tests/unit/test_w1557_publish_parity.py` 9 例；③ 推送后 live 抽验 ≥5 页零 404；④ xiyouji-desktop 检出后 tests/ 增断言并跑其测试 |
| T15 | Backlog 对账 | preflight 触发（W1556 实证：距上次对账 W1528 已 27 批 ≥ 25·HANDOVER Backlog 登记面按 41% 滞后率衰减）：对 HANDOVER Backlog 登记面做一次对账批——逐条以 git 与测试实况复核（非条目自述），已发生条目清除、仍活条目校正表述 | ① `py -3 scripts/preflight_check.py --touches "<清单>" --self W#` 输出不再出现「Backlog 对账触发」WARN（对账批号刷新）② 对账后每条可指认 git 实况（commit/门禁输出）或明确删除 ③ `verify_delivery.py --scope full` 全绿 |

## 三、使用方式（一分钟）

```bash
# 接手：先看 HANDOVER「当前在途」与本文件待办判据
Get-Content HANDOVER.md -TotalCount 40
Get-Content TODOS.md -TotalCount 30

# 做完一项：跑该行判据 → 从本文件删除该行 → 更新「最后更新」行 → 结论写 CHANGELOG/HANDOVER
```
