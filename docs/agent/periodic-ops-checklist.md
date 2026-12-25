# 周期运维清单（月 / 季 / 半年 · W1222 制度化落地）

> **定位**：操作面**跟踪器**——口径与判据正本 = [系统架构v2迁移施工手册 §6.2](../11-方案报告/设计与架构方案/系统架构v2迁移施工手册-2026-11-13.md)（W1221 立）；两处冲突时以手册为准，本文件只追「做了没有、何时做的」。
> **用法**：每执行一行，填「最近执行」（W 号 + 日期）并更新「下次到期」；到期未执行 = 在 HANDOVER「零、当前阻塞」登记一行，不得静默跳过。
> **机器哨（W1517）**：`python scripts/check_periodic_ops.py` 解析本表「下次到期」列——逾期 WARN、逾期 ≥30 天 preflight FAIL；每批开工 preflight 自动提示。

| 频率 | 动作 | 判据 / 命令 | 最近执行 | 下次到期 |
|:--:|:---|:---|:---|:---|
| 每月 | PG 恢复演练：恢复到临时实例并断言行数一致 | `bash xiyouji-agent-web/deploy/pg/bin/restore-drill.sh`（git-bash·PG 实例运行中）；逐表行数相等 | **W1529（2026-12-23）**：sessions 74/messages 142/feedback 4/schema_migrations 2 四表源=恢复全等（backup.sh -X stream 根修后首演练·环境=%LOCALAPPDATA%/pg16·二进制 pgsql/bin·凭据 w934_pg.env·备份/演练根=D:/pg-drill 分盘） | **2027-01-23**（+30 天） |
| 每季 | 审计归档回放 + 克隆重建演练 | 归档可读；克隆重建后 `python scripts/verify_delivery.py` 全绿 | —（未执行·W1222 建卡） | **2027-02-14**（W1228 补·建卡日+92 天） |
| 每半年 | 等保自查：留存期执行率 + 分级覆盖率 + 审计缺口窗口复核 | 三项均 100% / 缺口窗口 = 0 | —（未执行·W1222 建卡） | **2027-05-14**（W1228 补·建卡日+181 天） |
| 事件驱动 | 审计降级发生时：缺口窗口登记 HANDOVER（起止时间 / 影响范围 / 恢复动作 / 能否补记） | 缺口窗口必须可见·不得静默（收官清单 §9 已有同名事件行） | 制度落点见 W1222 | — |
| 每批收官 | `python scripts/batch_closeout.py --spec scripts/output/_w####_spec.json` | 收官链全绿（本项日常化·详见 [batch-closeout-checklist.md](../../archive/docs/batch-closeout-checklist.md)，不在此重复展开） | 随批 | — |
| 推送前 | `python scripts/pre_push_gate.py` | 六步全绿·无「判据降级」标注（W1531 订正：regen→guardrails→jscheck→verify→pytest→ci_sim） | 随批 | — |

> **历史执行记录**：本表 2026-11-14（W1222）建立；建卡前的月度/季度动作无本表追溯（手册 §6.2 自 W1205 起即载口径，但无执行跟踪面）——如实登记，不补记。
> **W1517 阻塞登记（已于 W1529 订正并清偿）**：「本机无 PostgreSQL 运行时」与事实不符——%LOCALAPPDATA%/pg16 免安装实例（16.4·W934/W1204 建）一直存在，真实缺口是 **① 实例未运行 ② backup.sh -X none -R 依赖 archive_mode=on 的归档 WAL 而本机归档 0 段**（W1529 根修=-X stream 自包含备份）。2026-12-23 演练通过后本项清偿；下次到期 2027-01-23。

