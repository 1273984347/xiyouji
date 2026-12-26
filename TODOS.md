# TODOS.md — 待办清单（实时更新 · 完成即删）

> 轨标：任务清单（运维面）
> **维护契约**：① 本文件只列**未完成**项——每完成一项先跑该行的「判据」，再**从本文件删除**，结论写入 CHANGELOG（批次面）与 HANDOVER（状态面）；② 新增项必须带**判据**（可执行、可复算），无判据不进表；③ **续接可见性（W1411 立·W1521 收敛为单源）**：在途状态唯一落 [HANDOVER.md](HANDOVER.md)「当前在途」（本文件不再承载在途，原 §一 已退役）；后续任务随时登记 §二；任何时刻中断，接手方按 HANDOVER → 台账即可续做；④ 每会话并行会话各自登记后续项，收官只删自己那项。
> **与总账分工（W1426·文档规范 §3.1）**：本文件＝**后续队列**；跨批未清偿欠账只在 [docs/00-导读/遗留总账.md](docs/00-导读/遗留总账.md) 记 L-xx。被排期的欠账须在本文件写明「清偿 L-xx」，收官回填总账——**不得只写总账**（账本沉底＝中断后接不上）。
> 录入规则细则见 [docs/00-导读/文档规范.md](docs/00-导读/文档规范.md)；批次流程见 [docs/10-方法论沉淀/批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md)。
> 最后更新：2026-12-27（W1550 T12 事项改为明确施工行动指令：按规格开始设计层施工——落地双品牌令牌 + charts.css + 弃用清单 + 运行全量门禁验证（本批只登记待办·不施工））·2026-12-27（W1549 Taste-Skill 重设计后续待办登记 + L-30 缺口登记（T15 清偿）：T12 双品牌令牌 / T13 page spec + 生成器 + 四样板 / T14 发布镜像与快照门禁）·2026-12-26（W1548 契约层施工：统一契约四型 + 45 份数据集记录级定型 + 契约门禁第 86 槽（13 项判据 + 9 类负样本自证）+ 映射表生成器 + A10 端点缺口登记 T11）·2026-12-26（W1544 B 级瘦身批 2：archive/ 整体删除 57.47 MiB + 归档机制退役）·2026-12-26（W1542 B 级瘦身批 1：docs/11-方案报告 整体删除 8.59 MiB + 链接与门禁适配）·2026-12-26（W1541 A 级瘦身收尾：剩余无引用历史快照与 NotoSansSC woff2 移出 24.03 MiB）·2026-12-26（W1540 A 级瘦身批 2：源字体 3 ttf 与截图 PNG 159 个移出 64.92 MiB，链接改写）·2026-12-26（W1539 A 级瘦身批 1：scripts/output 无引用历史快照删除 1169 件）·2026-12-26（W1538 唯一内容源与同步策略：原目录唯一源 + content 派生只读 + 回写源 + 同步校验）·2026-12-26（W1537 三份角色模板校准戳同步 W1536）·2026-12-26（W1536 对抗审查回批：P1 断链修复 + P2 五项根修 + 模板校准 W1536）·2026-12-24（T9/T10 清偿删行：W1531 前提审计清偿批落地——pre-push 树指纹闸+FAST_GATES 补第 73 槽/preflight 3.56 ahead 欠账检/flip 模板字样根修+存量 9 行清洗/T10 三处文档订正；判据=新单测 8 例+closestatus 回归 29 例全绿+三项活体验证，详见 CHANGELOG W1531 段）·2026-12-24（T8 清偿：gen_rss 补跑第 73 槽归绿·rss 内容无 diff（20 条已含 W1530）·「mtime 口径在重跑后归绿而提交史仍落后」弱点已记入 W1531 段附记）·2026-12-24（T7 完成删行：W1530 交付 ①verify 段间并行 与 ③mutation 一次性副本并发，收官链合计约 357s（续跑段实测 349.2s＋前段五步 8.1s）较 W1525 基线 543.5s −34%·pre_push_gate 全绿；§一两行 W1525/W1526 挂起项经核实已随批闭合，按「完成即删」清行）

## 一、挂起交付（下一批首笔提交带走）

> 用户 2026-11-27 裁决：不单独占一次推送，并入**下一批 W 批次的首笔提交**。


## 二、待办

| # | 方向 | 事项 | 判据（怎么算做完） |
|---|---|---|---|
| T5 | S2 分享发布 | 12 篇 A2 随笔 + 15 篇 A4 专题 → 博客 / 公众号 / 知乎（**外发动作需用户拍板**） | 用户裁决后逐篇发布并回填链接 |
| T6 | S4 学术投稿 | 基于 `docs/04-文化与历史背景/` + 学术论文索引 50 条撰写投稿 | 用户裁决后成稿并通过引文硬验证 |
| T11 | 契约层深化 | **A10 关系端点悬挂 368/1476（24.9%）**——归一层已把悬挂从 460 降至 368，剩余根因是**源数据拓扑本身跨数组**（边指向与节点集不同的数组，如 `narratology.links` → `narratology.dimensions` 而 dimensions 被判为 metric 桶）⇒ 零悬挂须逐数据集核定拓扑 | `py -3 scripts/check_contract.py --gate` 输出「端点悬挂 0/1476」且 A10 由 WARN 升为阻断判据（盲审 F5·本批已登记缺口） |
| T12 | 设计层：双品牌令牌 | **请按规格开始设计层施工：落地双品牌令牌、charts.css 和弃用清单，并运行全量门禁验证。**（规格 §4.1 + §4.2：`tokens.css` 升 `[data-brand=zh\|en]` 双分支（zh→taste-skill `catalogue`·en→`switchboard`）+ 新建 `charts.css` 图表语法层（与品牌令牌分离）+ 弃用清单清理（宣纸暖白 `#F5F0E4`／朱砂 `#C0392B` 体系／装饰规则线／01-02 眉题／等宽大写标签／卡片三连／发光）。**迁移期两套令牌并存须显式登记豁免**（禁静默放宽门禁），旧令牌待 90 页迁移完再退役 | ① `tokens.css` 双分支生效：zh 页令牌 ≠ en 页令牌而结构相同（实测取样对拍）② 每色标注**实测对比度**·SVG 文字对比度门禁 0 FAIL ③ 8 槽序列色两两 min ΔE≥10（暗色态独立验证）④ 弃用清单在新页面 0 命中 ⑤ 读者层屏均词数 ≤30（editorial 基线 24）·section 间距中位 ≥120px ⑥ 动效 ≤600ms + reduced-motion 守卫逐点到位 ⑦ **全量门禁验证**：`py -3 scripts/verify_delivery.py --scope full --no-replay` 核心全部通过（实跑·非回放） |
| T13 | 页面层：图表级 page spec + 生成器 + 四样板 | 规格 §4.2–4.5：定义图表级 page spec（数据源→图表类型→轴编码→字段映射→章节序列→布局 archetype→品牌）· 落 **10 个 archetype**（network/matrix/timeline/hierarchy/radial/distribution/compare/ratio/ledger/custom·含 `custom` 长尾逃逸口）· 建 `scripts/build_pages.py` 生成器（内置 9 步收尾链）· 首批 **S1 首页 / S2 章节阅读页 / S3 数据工作台 / S4 人物关系网络** 四样板。规格 §5.1 节奏：契约层已完成（W1548）→ 设计层（T12）→ 本项 | ① 四样板全部由生成器产出·无手写 HTML 混入 ② **HTTP 主路径取数 + 构建期离线快照**双路径均能渲染且数据一致（W1547 裁定：主路径 HTTP 相对取数·离线快照由构建器从同一 spec 产出·禁手工维护；**不要求**现役 `site/data/*.html` 在 `file://` 下直接 fetch 渲染）③ 收尾链 9 步 0 门禁 FAIL（CSP/SEO/导航/搜索索引/色盲/统计全绿）④ 90 页中 ≥70 页可由 10 archetype 表达（余走 `custom`）⑤ **每样板页我本人看过 1440 + 390 双尺寸渲染图**（不以探针数字替代）⑥ spec↔数据↔产物三向一致校验绿 |
| T14 | 发布镜像与快照门禁 | 规格 §3.1/§3.3（W1547 裁定）：契约产物在 `modernization/content/dataset/` 而 Pages workflow 只发布 `site/` ⇒ 构建期须复制出 `site/content/dataset/` 发布镜像（**哈希须与权威根一致**），页面 endpoint 一律**相对路径**（`../content/dataset/<name>.json`·禁根路径·Pages 部署在子路径 `/xiyouji/` 下根路径会 404）· 新增 `check_content_publish.py`（发布镜像存在且同哈希）+ `check_snapshot_parity.py`（快照数据 == HTTP 主路径数据）· Electron 侧断言产物含 `content/dataset/` | ① `python scripts/check_content_publish.py` → 发布镜像存在且哈希与 `modernization/content/` 一致 ② `python scripts/check_snapshot_parity.py` → 快照与 HTTP 主路径逐数据集一致 ③ Pages 预览环境抽验 ≥5 页数据加载无 404 ④ Electron 打包产物含 `site/content/dataset/` |
| T15 | 判据面修复：**清偿 L-30** | **MUT-009 变异规格失效（W1548 编辑事故）**——W1548 插入 gates.md 第 86 槽时把第 85 条行尾整段截断并拼接进第 86 条 ⇒ 第 85 条「人物出场双源同步」只剩标题（正文与 `#slot-85` 归档指针丢失）·第 86 条末尾混入无关内容 ⇒ MUT-009 变异目标不再使第 41 槽编号对拍失配 ⇒ 变异不转红 ⇒ 收官链 mutation 步 fail-closed。**归因 W1548**（`git show 487f0278d -- docs/agent/gates.md` 实证），**非 W1549 漂移**。**修法**：恢复第 85 条完整行尾 + 第 86 条末尾移除无关内容（边界复位）· 不改判据逻辑只复边界 | ① `docs/agent/gates.md` 第 85 条含完整正文与 `#slot-85` 指针·第 86 条末尾无第 85 条内容 ② `python scripts/mutation_lab.py --only MUT-009 --apply` 输出 `turned_red: true` ③ 全量 `python scripts/mutation_lab.py --apply` 输出 `ran=34 bad=0` ④ `python scripts/verify_delivery.py --scope full` 核心全部通过 ⑤ `py -3 -m pytest tests/unit -q` 全绿 ⑥ 清偿后回填遗留总账 L-30 状态为「✅ 已闭合」并递减「未清偿项」计数 |

## 三、使用方式（一分钟）

```bash
# 接手：先看 HANDOVER「当前在途」与本文件待办判据
Get-Content HANDOVER.md -TotalCount 40
Get-Content TODOS.md -TotalCount 30

# 做完一项：跑该行判据 → 从本文件删除该行 → 更新「最后更新」行 → 结论写 CHANGELOG/HANDOVER
```
