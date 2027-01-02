# TODOS.md — 待办清单（实时更新 · 完成即删）

> 轨标：任务清单（运维面）
> **维护契约**：① 本文件只列**未完成**项——每完成一项先跑该行的「判据」，再**从本文件删除**，结论写入 CHANGELOG（批次面）与 HANDOVER（状态面）；② 新增项必须带**判据**（可执行、可复算），无判据不进表；③ **续接可见性（W1411 立·W1521 收敛为单源）**：在途状态唯一落 [HANDOVER.md](HANDOVER.md)「当前在途」（本文件不再承载在途，原 §一 已退役）；后续任务随时登记 §二；任何时刻中断，接手方按 HANDOVER → 台账即可续做；④ 每会话并行会话各自登记后续项，收官只删自己那项。⑤ **「最后更新」头行模板（W1555 立·第 74 槽 C7 + 登记面闸机器判红）**：只留最新 1–3 批，每条只写「YYYY-MM-DD（W### 主题）」且 ≤40 字；禁止写判据/实测/单测等验证细节、禁止堆历史（结论写 CHANGELOG）；超出即红，判据唯一事实源 `scripts/utils/update_chain.py`。
> **交接三层（W1426·文档规范 §3.1）**：本文件＝**后续队列**（状态与断点见 [HANDOVER.md](HANDOVER.md)）；跨批未清偿欠账只在 [docs/00-导读/遗留总账.md](docs/00-导读/遗留总账.md) 记 L-xx。被排期的欠账须在本文件写明「清偿 L-xx」，收官回填总账——**不得只写总账**（账本沉底＝中断后接不上）。
> 录入规则细则见 [docs/00-导读/文档规范.md](docs/00-导读/文档规范.md)；批次流程见 [docs/10-方法论沉淀/批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md)。
> 最后更新：2027-01-02（W1599 治理周期批：对抗审查派发与Backlog对账）·2027-01-02（W1598 T34依赖高危修复批）·2027-01-02（W1597 前批台账hash与pushed事件反填批）·（W1550 及更早批次详见 CHANGELOG.md）


## 一、挂起交付（下一批首笔提交带走）

> 用户 2026-11-27 裁决：不单独占一次推送，并入**下一批 W 批次的首笔提交**。


## 二、待办

| # | 方向 | 事项 | 判据（怎么算做完） |
|---|---|---|---|
| T36 | xiyouji-agent-web 剩余 6 项依赖 high（W1598 作者裁决「登记风险」） | `check_dep_vulns.py --strict` exit 1·6 项 high 全在 xiyouji-agent-web：`@tdesign/web-components-chat@1.3.5`、`cherry-markdown@0.11.17`（内嵌 `jsdom@20.0.3`+`parse5@7.3.0`）、`domutils@3.2.2`、`htmlparser2@10.1.0`、`jsdom@29.1.1`、`parse5@8.1.1`——`fixAvailable=True` 但非 `--force` 不可消解；agent-web 为仅回环监听平行入口（引擎凭证缺配·非公开部署面）·Dependency Audit 工作流对剩余 high 走 GitHub issue 登记不判红 | 待 cherry-markdown / @tdesign/web-components-chat 上游修复版可升级时：改 package.json 跨 major + 实测 agent-web 构建与回归 + `python scripts/check_dep_vulns.py --strict` exit 0；在此之前保持登记风险基线（W1598 已安全修复 4 份 lockfile·high 10→6） |
| T37 | 清偿 L-39：对抗审查 B 项源码深读欠账 | W1599 两轮审查派发（全区间版 110min 超时终止·收敛版 40min 中断）均未完成 B 项——closeout_dag/check_gate_fingerprint/batch_closeout/tx_reserve/batch_events 五核心件边界与并发深读欠账（总账 L-39·已以最小面补证 self-test+valid_receipt 现势） | 下次对抗审查触发（或主动提前）时 B 项优先补：逐文件出具 P 级清单；或对五核心件开专项审查批；收官时本行删除并回填总账 L-39 状态 |
| T35 | 收官链 gate∥mutation 时序探针负载假红 | W1596 dogfood 二跑：DAG 默认 `--heavy-slots 2` 下 mutation（34 规格·重 CPU 210s）与 gate 并行，verify 第 43 门禁浏览器探针 `site/en/narrative-experiment.html :: PROBE dom-unstable (regress) ms=7322 stable=false samples=7`（采样预算 3000ms 被拖到 7.3s 仍采不到连续稳定签名）；单跑 `node scripts/check_chart_values.js --check` 228 页 0 FAIL·probe_error 0 页 ⇒ 负载假红非内容回归（同族 W1554 采样饥饿假红：已修的是「样本数不足」通道，本次是「样本够但签名持续变」通道）；本批以 `--heavy-slots 1` 串行化 heavy 节点收官 | 三选一待作者拍板：a 默认改 `--heavy-slots 1`（弃 Phase 4 的 gate∥mutation 并行收益换探针稳定）/ b 第 43 门禁对 `regress` 类 dom-unstable 加「串行复测定性」（单页复测一次·稳定即过·仍不稳才红·把 W1554「先单跑定性」机器化）/ c 探针采样时抑制页内动效（仅对 regress 类）。拍板后按项开批并补坑表 |
| T33 | 事件层扩面裁决（原误登 T31·W1595 重号订正） | T28 批量收官于 source_direct 通道诚实规模 54 线（W1588·低于报告估算 150–200：差距=估算含解读推断通道与 cycle 线）——扩面三选一待作者拍板：a 接受 54 线为 v1 正本 / b 开 interpretation 通道 v1.1（解读文档现成因果判断·不进主线重放单独通道）/ c T29 cycle 线（紧箍咒 N 次等） | 作者裁决入账后按裁决执行（a=清零销号·b/c=按通道开批） |
| T5 | S2 分享发布 | 12 篇 A2 随笔 + 15 篇 A4 专题 → 博客 / 公众号 / 知乎（**外发动作需用户拍板**） | 用户裁决后逐篇发布并回填链接 |
| T6 | S4 学术投稿 | 基于 `docs/04-文化与历史背景/` + 学术论文索引 50 条撰写投稿 | 用户裁决后成稿并通过引文硬验证 |
| T29 | 事件层 v0 后扩量 | 法宝 20→73 覆盖率棘轮+占位实体升轨 entities.json+graph（INV-22 同步）+第二批不变量（thread 配平/允许表/milestone 类型化·INV-25 起） | T27 六步判据已全绿（W1583 实测）；扩量节奏与公开边界逐项拍板；**重构期间暂停**（2026-12-30 拍板·见 T30） |
| T30 | 批次流水线架构级重构（绞杀者六阶段） | 按 `docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md` 执行：Phase 0 基线冻结（W1583 已收官·工作树净后即开）→1 result.json 协议+状态机+影子对比→2 开工原子事务→3 派生视图禁手工同步→4 收官链 DAG 化→5 门禁聚合+gate 退役线→6 切主入口删旧路径（已交付：Phase 0 W1584·Phase 1 W1585-W1586·Phase 2 W1589·Phase 3 W1590-W1592·Phase 4 W1593·Phase 5 W1594 + 令牌收据补丁 W1595 + 链尾 seal/事件出锚 W1596（作者拍板 (a)·feat 笔直接可推·dogfood 两红两修：E-339 写侧等锁 / E-340 单测写盘哨）；下一：Phase 6 切主入口=作者拍板）；合同＝不变量等价或更强（文档 §2 九条）；病历锚纪律（文档 §4·无病历不立项） | 每阶段：故障注入十项全绿（文档 §7）+影子决策面对比一致+可回滚；退役线退役动作须作者批；Phase 6 前提＝无绕过路径实证（含「凭证不可手写」基线·W1595）+作者拍板 |
| T31 | mutation_lab 基线 commit 竞态根修 | F7（Phase0 基线记录 §三）：双副本并发 `git commit` 共享主 `.git/objects` 写同一 tree 对象→Windows Permission denied→mutation 步 fail-closed（W1584 首证·W1530 引入·概率性 flake·变异本体 ran=34 bad=0 仍 rc=1）；根修＝基线 commit 串行锁或副本对象库隔离（选一落地并写明取舍） | 连续 ≥3 轮 mutation 步零 Permission denied 全绿+原 34 规格全过语义不回归（test_mutation_specs+正反例不破） |

## 三、使用方式（一分钟）

```bash
# 接手：先看 HANDOVER「当前在途」与本文件待办判据
Get-Content HANDOVER.md -TotalCount 40
Get-Content TODOS.md -TotalCount 30

# 做完一项：跑该行判据 → 从本文件删除该行 → 更新「最后更新」行 → 结论写 CHANGELOG/HANDOVER
```
