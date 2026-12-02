# 读者数据源恢复方案（跨访客 UV 可复算 · 2026-12-02 立项）

> 日期：2026-12-02 · 状态：**方案待裁决**（需用户选定服务与账号动作） · 来源：W1395 复算实证（`fetch_gate_stats.py` → HTTP 404）
> 关联：`docs/11-方案报告/调研与数据复盘/访问统计方案.md`（退役与现状）· `读者数据复盘.md`（判定记录）· `scripts/judge_gate.py`（判定分支）· `scripts/check_no_goatcounter.py`（防回退守卫）

## 一、为什么要恢复（问题定义）

`judge_gate` 的三个分支（分发 / 中间态 / 归档）全部依赖「7 日 UV」与「30 日 UV」两个输入，而这两个值现在**没有任何可采集来源**：

- GoatCounter（W425 接入）已于 W806 退役，页面埋点与 CSP 外域放行全部移除，并加了 `check_no_goatcounter.py` 防回退守卫；
- W981（2026-10-27）曾实测 API 恢复（30 日 UV=78），但 **W1395 实测再报 404**（token 仍在 `.env`）⇒ 站点侧已不存在；
- 仓内仅存 `visit-log.js`（localStorage · 单浏览器可见）与 `rum.js`（CWV · 线上零外发）——都不能跨访客聚合。

⇒ 现状是**判定链的输入端悬空**：冻结条款、内容扩容、分发决策都建立在一个取不到数的指标上。恢复数据源不是"给站点加个统计"，而是**让冻结条款重新具备可执行性**。

## 二、硬约束（选型前先排除）

1. **静态站**：GitHub Pages，无自有服务端进程；任何方案必须能在纯静态 + 外部端点形态下工作。
2. **零 PII**：不得采集 IP 明文、UA 指纹、Cookie 身份；聚合口径只需「独立访客数（UV）」。
3. **可离线复算**：UV 必须能导出成**快照件入库**（JSON/MD），使 `judge_gate --uv7/--uv30` 可复算、判定可追溯（这是 W465 闸门的原始设计前提：输入 + 阈值 + 分支 + 时间全记录）。
4. **与守卫兼容**：`check_no_goatcounter.py` 目前"出现即红"。恢复任何统计源都必须**同批改守卫白名单**（只放行具名端点），否则门禁与方案互斥。
5. **成本 0 或近似 0**：一人工作室，无运维预算；优先免费额度内或纯静态可承受的方案。
6. **不破坏现有交付链**：CSP（`generate_csp.py` 重算哈希）、Scorecard（pinned-dependencies）、Screenshot Review 都不能因此变红。

## 三、候选矩阵

| # | 方案 | 跨访客 | 30 日窗口 | 快照可入库 | 成本 | 运维 | 与守卫兼容 | 结论 |
|---|---|---|---|---|---|---|---|---|
| A | **Cloudflare Worker + KV/D1 自建端点** | ✅ | ✅（按日分区键聚合） | ✅（自有 API 导出 JSON） | 免费额度（10 万请求/日） | 需维护 1 个 Worker | 需改守卫白名单（具名 `*.workers.dev` 端点） | **推荐** |
| B | Cloudflare Web Analytics（托管） | ✅ | ⚠️ 仅面板视图（无官方导出 API） | ❌ 难以入库复算 | 免费 | 零 | 需 CSP 放行 | 备选（只解决"能看"，不解决"可复算"） |
| C | Umami / Plausible 自托管（Fly/Railway） | ✅ | ✅（有 API） | ✅ | 有月费或需常驻实例 | 中（实例+DB 升级） | 需 CSP + 守卫改动 | 不推荐（运维与成本不匹配） |
| D | 重建 GoatCounter（新账号或自托管） | ✅ | ✅ | ✅（其 API 已适配本仓脚本） | 免费额度/自托管成本 | 低-中 | **与守卫正面冲突**（守卫就是为退役它而建） | 不推荐（技术上最省事，制度上最贵：要撤一条已立裁决） |
| E | 无埋点旁证（GitHub repo traffic API：views/clones 14 天） | ❌ 只统计仓库页，不是站点读者 | ❌ 仅 14 天 | ✅ | 免费 | 零 | 无关 | 仅作旁证，不能当 UV |

**推荐 A**，理由三条：① 唯一同时满足「可导出快照 + 30 日窗口可复算 + 零成本」；② 端点与库表都是自有资产，指标口径（UV = 去重访客数）由我们定义，不必迁就第三方面板；③ 出问题时降级路径清晰（停用端点 → 判定退回"以快照复算"，与今天状态等价，不会更糟）。

**为什么不选 B**：它解决的只是"我想看看有没有人"，而冻结条款要的是"能复算的判定输入"。没有导出＝下次判定又要靠人抄面板，重演 GoatCounter 的老路（人抄→漂移→不可复算）。

## 四、实施步骤（建议单批 · 预估改动面中等）

1. **定口径（写入方案再动手）**：UV 定义 = 同一 `visitor_id` 在窗口内计 1 次；`visitor_id` = 每日轮换的 `sha256(site_salt + 日 + IP + UA)` 取前 16 位（**日轮换 ⇒ 不可跨日追踪个人**，只保留"当日独立访客"这一聚合量；不落 IP 明文）。
2. **端点**：Cloudflare Worker 两路由——`POST /hit`（页面加载时上报，返回 204，CORS 限定本站 origin）、`GET /stats?days=N`（返回 `{days:[{date, uv}], uv7, uv30}`，需 `x-admin-token` 头）。KV 按 `uv:YYYY-MM-DD:<hash>` 写键 + 计数，TTL 90 天。
3. **前端埋点**：新增 `site/js/uv-beacon.js`（`fetch(..., {method:'POST', keepalive:true, credentials:'omit'})`），仅统计 `text/html` 页面；**CSP 同批放行**该端点（`connect-src`），并跑 `generate_csp.py` 重算哈希。
4. **取数链**：新增 `scripts/fetch_uv_stats.py`（复用 `fetch_gate_stats.py` 的窗口口径与输出格式：`uv7`/`uv30` + `--json`），拉取后写 `scripts/output/uv-snapshot-YYYY-MM-DD.json`（**入库**，作为判定可复算的物证）。
5. **守卫改造**：`check_no_goatcounter.py` 从"出现即红"改为"**只允许具名例外全集**"（`uv-beacon.js` 的端点常量 + 该 Worker 域名），并加负样本锁（换成别的域即红）。
6. **验收与接线**：`judge_gate` 增加 `--from-snapshot <file>` 直读快照（免手抄）；HANDOVER 冻结条款的数据源现状改指向新方案。

## 五、验收判据（可复算）

- `py -3 scripts/check_no_goatcounter.py` 0 FAIL 且负样本（改域名字面量）必红；
- `py -3 scripts/fetch_uv_stats.py --json` 能取回真实 `uv7/uv30`，且同参数两次调用窗口一致（可复现）；
- 快照件入库后 `judge_gate --from-snapshot` 与手工代入数值结论一致（对拍）；
- CSP 零漂移（`generate_csp.py --check` 0 页）、Screenshot Review 与 perf 不新增红；
- 页面零 PII：抓包核验上报体只含 `{path, visitor_id_hash}`，无 IP/UA/Referer 明文。

## 六、需用户裁决（三项，缺一不可开工）

1. **服务选型**：A（Worker 自建，推荐）/ B（Cloudflare Web Analytics，只可视不可复算）/ C（自托管 Umami）；
2. **账号与凭据**：谁注册 Cloudflare 账号、`x-admin-token` 放哪（`.env` 本地 + CI secret 双写？）；
3. **是否接受"页面出现一次外域请求"**：这会**推翻 W806「零外域统计请求」裁决**——是本方案唯一的制度成本，必须由你明确点头（替代路径：自托管同域反代，代价是要有自己的域名+服务器）。

## 七、风险与降级

| 风险 | 触发条件 | 降级 |
|---|---|---|
| Worker 免费额度被刷 | 被恶意刷 `POST /hit` | 加 per-IP 速率限制（KV 计数）+ 端点开关；最坏停用 → 判定退回快照复算 |
| 上报被广告拦截器拦 | 访客装 uBlock 等 | 接受偏差并在方案里标注「样本偏低，判据看趋势不看绝对值」 |
| Cloudflare 不可达（大陆网络） | 读者主要在大陆 | 该方案采集面偏低估——不能当"读者少"的证据；需与 repos traffic 旁证交叉 |
| 改动牵扯 CSP/Scorecard 变红 | 埋点与端点声明形态不合规 | 埋点走同域外链 JS、端点常量集中在单一文件（Scorecard 与 CSP 都好核） |

## 八、与其它待办的关系

- 与内容扩容**解耦**：本方案落地前，内容批仍只能由「用户点名」开启（口径已在 W1395 订正为三档同源）；
- 与「分发」决策**耦合**：数据源恢复后第一次判定才有意义，届时若 30 日 UV 仍 <30，应按 W626 归档裁决处理内容线，而不是无限期挂"中间态"。
