## W1448 链内产物自动登记（2026-12-10）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1448 | 认领行 W1448 |
| scripts/（2 件） | W1448 | plan 增 chain_artifacts（命中转 to_register）+ |
| scripts/output/（1 件） | W1448 | 本批 spec |
| tests/unit/（1 件） | W1448 | 6 例单测（链内转登记 / 链外仍拦 / 不重复 / 无集合 / rename  |
| TODOS.md | W1448 | 在途登记 |
| HANDOVER.md | W1448 | 当前在途 |
| CHANGELOG.md | W1448 | 本批变更记录 |

## W1447 收官状态自动翻转（2026-12-09）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1447 | 级联/刷新产物再产 |
| archive/docs/（5 件） | W1447 | 级联/刷新产物再产 |
| docs/00-导读/（2 件） | W1447 | 认领行 W1447 + 收官链状态翻转 |
| scripts/（1 件） | W1447 | 链尾 closestatus 步 + flip_ledger_status_te |
| scripts/output/（12 件） | W1447 | 本批 spec |
| site/（4 件） | W1447 | 页脚版本推进 |
| site/data/（2 件） | W1447 | 页脚版本推进 |
| tests/unit/（1 件） | W1447 | 三纯函数 10 例单测（幂等 / 只动状态列 / 说明段保留 / 顺序断言） |
| TODOS.md | W1447 | 在途登记 → 收官链自动清空 |
| HANDOVER.md | W1447 | 当前在途 → 收官链自动归位 |
| CHANGELOG.md | W1447 | 本批变更记录 |
| AGENTS.md | W1447 | 级联/刷新产物再产 |
| CITATION.cff | W1447 | 级联/刷新产物再产 |
| README.md | W1447 | 级联/刷新产物再产 |
| STRUCTURE.md | W1447 | 级联/刷新产物再产 |

## W1446 CSP 增量判据应动面语义提取（2026-12-09）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1446 | 认领行 W1446 |
| scripts/（1 件） | W1446 | `_extract_spec_pages` 语义提取 + 通配展开 + 前两格限 |
| scripts/output/（1 件） | W1446 | 本批 spec |
| TODOS.md | W1446 | 在途登记 W1446 |
| HANDOVER.md | W1446 | 当前在途 W1446 |
| CHANGELOG.md | W1446 | 本批变更记录 |

## W1445 极限目标提示词改写模板落盘 + 坑表 434 条二犯分层诊断（2026-12-09）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1445 | 认领行 W1445 + 腾窗迁出 W1385-W1386 |
| docs/10-方法论沉淀/（2 件） | W1445 | 极限压测型/全局诊断型提示词的本仓改写法（两套模板 + 填空对照 + 跨项目适配 |
| docs/11-方案报告/（2 件） | W1445 | 434 条坑三层分层 + 14 条复发梯队 + 37 条可机检清单与实施顺序 |
| scripts/output/（1 件） | W1445 | 本批 spec |
| TODOS.md | W1445 | 在途登记 W1445 |
| HANDOVER.md | W1445 | 当前在途 W1445 |
| CHANGELOG.md | W1445 | 本批变更记录 |

## W1444 台账文件清单实存性判据（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1444 | W1410 改名遗留订正 + 认领行 |
| docs/11-方案报告/（1 件） | W1444 | 必刷面再产 |
| scripts/（1 件） | W1444 | 第 9 项台账文件清单实存性判据 + T9-T12 自测 |
| scripts/output/（5 件） | W1444 | 本批 spec |
| tests/unit/（2 件） | W1444 | 必刷面再产 |
| TODOS.md | W1444 | 在途登记 W1444 |
| HANDOVER.md | W1444 | 当前在途 W1444 |
| CHANGELOG.md | W1444 | 本批变更记录 |
| pytest.ini | W1444 | 必刷面再产 |

## W1443 P2 三项清偿：铁律数判据根修 / 台账幽灵文件 / stats-index 表格断裂（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（2 件） | W1443 | W1436 幽灵文件订正 + 台账归档 + 认领行 |
| docs/11-方案报告/（1 件） | W1443 | 必刷面再产 |
| scripts/（2 件） | W1443 | C6 铁律数声明对拍判据 + T8/T9 负样本 + T1 修复 |
| scripts/output/（6 件） | W1443 | 重渲染表格连续 |
| tests/unit/（2 件） | W1443 | 必刷面再产 |
| AGENTS.md | W1443 | 铁律数声明 24 改 25 |
| CLAUDE.md | W1443 | 铁律数声明 24 改 25 |
| TODOS.md | W1443 | 在途登记 + T8/T9/T10 移除 |
| HANDOVER.md | W1443 | 当前在途 W1443 |
| pytest.ini | W1443 | 必刷面再产 |

## W1442 P1 安全批 agent-web tools.ts Windows 保护路径绕过根修（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（2 件） | W1442 | 台账认领行 |
| docs/11-方案报告/（1 件） | W1442 | 必刷面再产 |
| scripts/output/（5 件） | W1442 | 本批 spec |
| tests/unit/（2 件） | W1442 | 必刷面再产 |
| xiyouji-agent-web/server/（2 件） | W1442 | guardPath 入口形态守卫（拒 ADS/尾点空格） |
| TODOS.md | W1442 | 在途登记 W1442 + 闭合 L-21 |
| HANDOVER.md | W1442 | 当前在途 W1442 |
| CHANGELOG.md | W1442 | 本批变更记录 |
| pytest.ini | W1442 | 必刷面再产 |

## W1441 项目口径量化对比报告入库 + 项目说明 4 项口径保留（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（2 件） | W1441 | 项目状态段新增口径诚实声明 4 项保留 |
| docs/11-方案报告/（3 件） | W1441 | 一页量化对比报告：三层交叉验证 + 门禁实跑 + 4 项口径保留 |
| scripts/output/（5 件） | W1441 | 本批 spec |
| tests/unit/（2 件） | W1441 | 必刷面再产 |
| TODOS.md | W1441 | 在途登记 W1441 |
| HANDOVER.md | W1441 | 当前在途 W1441 |
| CHANGELOG.md | W1441 | 本批变更记录 |
| pytest.ini | W1441 | 必刷面再产 |

## W1440 path-injection 守卫收敛（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1440 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1440 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1440 | path-injection 守卫收敛 |
| docs/11-方案报告/（1 件） | W1440 | 必刷面再产 |
| scripts/output/（13 件） | W1440 | 本批 spec |
| site/（3 件） | W1440 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1440 | 级联/索引/统计/探针再产 |
| tests/unit/（2 件） | W1440 | 必刷面再产 |
| xiyouji-agent-web/server/（1 件） | W1440 | 守卫收敛：归一 + 单条件 startsWith（根/前缀一次解析复用） |
| TODOS.md | W1440 | path-injection 守卫收敛 |
| HANDOVER.md | W1440 | path-injection 守卫收敛 |
| CHANGELOG.md | W1440 | path-injection 守卫收敛 |
| pytest.ini | W1440 | 必刷面再产 |
| AGENTS.md | W1440 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1440 | 级联/索引/统计/探针再产 |
| README.md | W1440 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1440 | 级联/索引/统计/探针再产 |

## W1439 Code scanning 告警清理（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1439 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1439 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1439 | Code scanning 清理 |
| scripts/output/（11 件） | W1439 | 本批 spec |
| site/（3 件） | W1439 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1439 | 级联/索引/统计/探针再产 |
| xiyouji-agent-web/server/（1 件） | W1439 | 4 处 sink 补 resolve+startsWith 边界断言 |
| TODOS.md | W1439 | Code scanning 清理 |
| HANDOVER.md | W1439 | Code scanning 清理 |
| CHANGELOG.md | W1439 | Code scanning 清理 |
| AGENTS.md | W1439 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1439 | 级联/索引/统计/探针再产 |
| README.md | W1439 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1439 | 级联/索引/统计/探针再产 |

## W1438 A2b 力导向判据去抖动（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1438 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1438 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1438 | A2b 判据去抖动 |
| scripts/output/（11 件） | W1438 | 本批 spec |
| site/（3 件） | W1438 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1438 | 级联/索引/统计/探针再产 |
| tests/e2e/（1 件） | W1438 | A2b 改 sim.tick×20 判据（去 rAF 依赖） |
| TODOS.md | W1438 | A2b 判据去抖动 |
| HANDOVER.md | W1438 | A2b 判据去抖动 |
| CHANGELOG.md | W1438 | A2b 判据去抖动 |
| AGENTS.md | W1438 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1438 | 级联/索引/统计/探针再产 |
| README.md | W1438 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1438 | 级联/索引/统计/探针再产 |

## W1437 静态 JS scope 收窄小批验证（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1437 | 级联/索引/统计/探针再产 |
| archive/docs/（5 件） | W1437 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1437 | 静态 JS 收窄小批验证 |
| scripts/（1 件） | W1437 | 补 archive/ 前缀与 site 非 HTML 白名单（收窄补盲） |
| scripts/output/（12 件） | W1437 | 本批 spec |
| site/（3 件） | W1437 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1437 | 级联/索引/统计/探针再产 |
| site/static/（1 件） | W1437 | 注释补边界说明（零行为） |
| TODOS.md | W1437 | 静态 JS 收窄小批验证 |
| HANDOVER.md | W1437 | 静态 JS 收窄小批验证 |
| CHANGELOG.md | W1437 | 静态 JS 收窄小批验证 |
| AGENTS.md | W1437 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1437 | 级联/索引/统计/探针再产 |
| README.md | W1437 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1437 | 级联/索引/统计/探针再产 |

## W1436 3D 页判据加固与 CI 提速批（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1436 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1436 | 台账行归档（超窗迁出） |
| docs/00-导读/（2 件） | W1436 | 3D 判据加固与 CI 提速 |
| docs/11-方案报告/（1 件） | W1436 | 级联/索引/统计/探针再产 |
| scripts/（3 件） | W1436 | rel3dPerf 透传/投影/自测 T14 |
| scripts/output/（15 件） | W1436 | 本批 spec |
| site/（3 件） | W1436 | 级联/索引/统计/探针再产 |
| site/data/（3 件） | W1436 | 首帧埋点（rel3d-init/first-frame） |
| site/en/（1 件） | W1436 | 同步 W1435 分片修法 + 首帧埋点 |
| tests/unit/（3 件） | W1436 | 双页规模上限 + 埋点回读判据 |
| TODOS.md | W1436 | 3D 判据加固与 CI 提速 |
| HANDOVER.md | W1436 | 3D 判据加固与 CI 提速 |
| CHANGELOG.md | W1436 | 3D 判据加固与 CI 提速 |
| pytest.ini | W1436 | 级联/索引/统计/探针再产 |
| AGENTS.md | W1436 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1436 | 级联/索引/统计/探针再产 |
| README.md | W1436 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1436 | 级联/索引/统计/探针再产 |

## W1435 3D 页 TBT 稳定化批（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1435 | 级联/索引/统计/探针再产 |
| docs/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| docs/00-\345\257\274\350\257\273/（2 件） | W1435 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1435 | 3D 页 TBT 稳定化 |
| docs/11-\346\226\271\346\241\210\346\212\245\345\221\212/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| docs/11-方案报告/（2 件） | W1435 | 级联/索引/统计/探针再产 |
| scripts/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| scripts/output/（17 件） | W1435 | 本批 spec |
| site/（3 件） | W1435 | 级联/索引/统计/探针再产 |
| site/data/（4 件） | W1435 | 共享单位几何/阵营材质 + 分片构建 |
| site/static/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| tests/e2e/（1 件） | W1435 | 级联/索引/统计/探针再产 |
| tests/unit/（4 件） | W1435 | 结构判据：单位几何/材质共享/分片让帧 |
| TODOS.md | W1435 | 3D 页 TBT 稳定化 |
| HANDOVER.md | W1435 | 3D 页 TBT 稳定化 |
| CHANGELOG.md | W1435 | 3D 页 TBT 稳定化 |
| AGENTS.md | W1435 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1435 | 级联/索引/统计/探针再产 |
| README.md | W1435 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1435 | 级联/索引/统计/探针再产 |
| pytest.ini | W1435 | 级联/索引/统计/探针再产 |

## W1434 第 43 槽 CI 红根修批（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1434 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1434 | 级联/索引/统计/探针再产 |
| docs/（1 件） | W1434 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1434 | 第 43 槽 CI 红根修 |
| docs/11-方案报告/（2 件） | W1434 | 级联/索引/统计/探针再产 |
| scripts/（1 件） | W1434 | 级联/索引/统计/探针再产 |
| scripts/output/（17 件） | W1434 | 本批 spec |
| site/（3 件） | W1434 | 级联/索引/统计/探针再产 |
| site/data/（3 件） | W1434 | 级联/索引/统计/探针再产 |
| site/static/（1 件） | W1434 | 图形描述符按 svg 缓存（第 43 槽 CI 根修） |
| tests/e2e/（1 件） | W1434 | 级联/索引/统计/探针再产 |
| tests/unit/（3 件） | W1434 | 级联/索引/统计/探针再产 |
| TODOS.md | W1434 | 第 43 槽 CI 红根修 |
| HANDOVER.md | W1434 | 第 43 槽 CI 红根修 |
| CHANGELOG.md | W1434 | 第 43 槽 CI 红根修 |
| AGENTS.md | W1434 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1434 | 级联/索引/统计/探针再产 |
| README.md | W1434 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1434 | 级联/索引/统计/探针再产 |
| pytest.ini | W1434 | 级联/索引/统计/探针再产 |

## W1433 复盘与陈旧告警处置批（2026-12-08）

| 文件 | W | 说明 |
|---|---|---|
| archive/docs/（5 件） | W1433 | 级联/索引/统计/探针再产 |
| docs/00-导读/（2 件） | W1433 | 复盘与告警处置 |
| docs/11-方案报告/（4 件） | W1433 | 复盘与告警处置 |
| scripts/（3 件） | W1433 | 复盘与告警处置 |
| scripts/output/（16 件） | W1433 | 级联/索引/统计/探针再产 |
| site/（3 件） | W1433 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1433 | 级联/索引/统计/探针再产 |
| tests/e2e/（1 件） | W1433 | 级联/索引/统计/探针再产 |
| tests/unit/（3 件） | W1433 | 复盘与告警处置 |
| HANDOVER.md | W1433 | 复盘与告警处置 |
| TODOS.md | W1433 | 复盘与告警处置 |
| AGENTS.md | W1433 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1433 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1433 | 级联/索引/统计/探针再产 |
| README.md | W1433 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1433 | 级联/索引/统计/探针再产 |
| pytest.ini | W1433 | 级联/索引/统计/探针再产 |

## W1432 依赖漏洞处理与推送后自动巡检批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1432 | 依赖面修复与巡检机制 |
| archive/docs/（6 件） | W1432 | 依赖面修复与巡检机制 |
| docs/00-导读/（2 件） | W1432 | 依赖面修复与巡检机制 |
| docs/10-方法论沉淀/（1 件） | W1432 | 依赖面修复与巡检机制 |
| docs/11-方案报告/（1 件） | W1432 | 级联/索引/统计/探针再产 |
| scripts/（2 件） | W1432 | 依赖面修复与巡检机制 |
| scripts/lighthouse/（2 件） | W1432 | 依赖面修复与巡检机制 |
| scripts/output/（17 件） | W1432 | 依赖面修复与巡检机制 |
| site/（3 件） | W1432 | 级联/索引/统计/探针再产 |
| site/data/（2 件） | W1432 | 级联/索引/统计/探针再产 |
| tests/e2e/（1 件） | W1432 | 级联/索引/统计/探针再产 |
| tests/unit/（3 件） | W1432 | 依赖面修复与巡检机制 |
| xiyouji-desktop/（2 件） | W1432 | 依赖面修复与巡检机制 |
| xiyouji-desktop/tests/（1 件） | W1432 | 依赖面修复与巡检机制 |
| HANDOVER.md | W1432 | 依赖面修复与巡检机制 |
| TODOS.md | W1432 | 依赖面修复与巡检机制 |
| AGENTS.md | W1432 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1432 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1432 | 级联/索引/统计/探针再产 |
| README.md | W1432 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1432 | 级联/索引/统计/探针再产 |
| pytest.ini | W1432 | 级联/索引/统计/探针再产 |

## W1431 批次命名 v2 P3 迁移批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1431 | 级联/索引/统计/探针再产 |
| archive/docs/（5 件） | W1431 | 级联/索引/统计/探针再产 |
| assets/promo/（1 件） | W1431 | P3 引用同步与产物再产 |
| docs/00-导读/（3 件） | W1431 | P3 引用同步与产物再产 |
| docs/11-方案报告/（1 件） | W1431 | 级联/索引/统计/探针再产 |
| docs/agent/（1 件） | W1431 | P3 引用同步与产物再产 |
| docs/superpowers/（1 件） | W1431 | P3 引用同步与产物再产 |
| scripts/（12 件） | W1431 | P3 引用同步与产物再产 |
| scripts/output/（364 件） | W1431 | 旧名（git mv 迁出·3 位号） |
| scripts/utils/（1 件） | W1431 | P3 引用同步与产物再产 |
| site/（3 件） | W1431 | P3 引用同步与产物再产 |
| site/data/（2 件） | W1431 | 级联/索引/统计/探针再产 |
| tests/e2e/（1 件） | W1431 | 级联/索引/统计/探针再产 |
| tests/unit/（6 件） | W1431 | P3 引用同步与产物再产 |
| xiyouji-agent-web/deploy/（1 件） | W1431 | P3 引用同步与产物再产 |
| HANDOVER.md | W1431 | P3 引用同步与产物再产 |
| STRUCTURE.md | W1431 | P3 引用同步与产物再产 |
| TODOS.md | W1431 | P3 引用同步与产物再产 |
| AGENTS.md | W1431 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1431 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1431 | 级联/索引/统计/探针再产 |
| README.md | W1431 | 级联/索引/统计/探针再产 |
| pytest.ini | W1431 | 级联/索引/统计/探针再产 |

## W1430 批次命名 v2 P2 迁移批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1430 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1430 | 台账超窗按工具迁出 W1370-W1371 |
| assets/design/（2 件） | W1430 | 旧名（git mv 迁出） |
| assets/promo/（7 件） | W1430 | 旧名（git mv 迁出） |
| docs/（1 件） | W1430 | 文档索引链接同步新名 |
| docs/00-导读/（2 件） | W1430 | 认领与收官行 |
| docs/11-方案报告/（38 件） | W1430 | 旧名（git mv 迁出） |
| docs/superpowers/（3 件） | W1430 | 旧名（git mv 迁出） |
| scripts/（4 件） | W1430 | 入口索引再生 |
| scripts/output/（14 件） | W1430 | 入口索引再生 |
| site/（3 件） | W1430 | 级联/索引/统计/探针再产 |
| site/data/（3 件） | W1430 | 搜索索引再生 |
| site/static/（3 件） | W1430 | 旧名（git mv 迁出） |
| tests/e2e/（1 件） | W1430 | 级联/索引/统计/探针再产 |
| tests/unit/（3 件） | W1430 | 1 例锁分册登记 |
| TODOS.md | W1430 | 续接面与级联 |
| HANDOVER.md | W1430 | 续接面与级联 |
| AGENTS.md | W1430 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1430 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1430 | 级联/索引/统计/探针再产 |
| README.md | W1430 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1430 | 级联/索引/统计/探针再产 |
| pytest.ini | W1430 | 级联/索引/统计/探针再产 |

## W1429 批次命名 v2 P1 迁移批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1429 | 两处注释同步新文件名 |
| archive/docs/（5 件） | W1429 | 级联/索引/统计/探针再产 |
| docs/00-导读/（1 件） | W1429 | 认领与收官行 |
| docs/11-方案报告/（1 件） | W1429 | 级联/索引/统计/探针再产 |
| docs/agent/（1 件） | W1429 | E-260 证据指针同步新文件名 |
| scripts/（3 件） | W1429 | 入口索引再生 |
| scripts/output/（15 件） | W1429 | 入口索引再生 |
| site/（3 件） | W1429 | 页脚版本面/CSP/产物再产（versions·refresh 步） |
| site/data/（2 件） | W1429 | 页脚版本面/CSP/产物再产（versions·refresh 步） |
| tests/e2e/（3 件） | W1429 | 旧名（git mv 迁出） |
| tests/unit/（6 件） | W1429 | 旧名（git mv 迁出） |
| HANDOVER.md | W1429 | 续接面与级联 |
| TODOS.md | W1429 | 续接面与级联 |
| AGENTS.md | W1429 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1429 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1429 | 级联/索引/统计/探针再产 |
| README.md | W1429 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1429 | 级联/索引/统计/探针再产 |
| pytest.ini | W1429 | 级联/索引/统计/探针再产 |

## W1428 批次命名 v2 规范 P0 批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1428 | 级联/索引/统计/探针再产 |
| archive/docs/（6 件） | W1428 | 台账超窗按工具迁出 W1368-W1369 |
| docs/00-导读/（3 件） | W1428 | 认领行 + W1427 行版段占位回填（预检判红） |
| docs/11-方案报告/（1 件） | W1428 | 级联/索引/统计/探针再产 |
| scripts/（1 件） | W1428 | 新增批次命名判据（增量/全量/自检 14 例/工具产物豁免） |
| scripts/output/（9 件） | W1428 | 本批 touched |
| site/（3 件） | W1428 | 页脚版本面/CSP/产物再产（versions·refresh 步） |
| site/data/（2 件） | W1428 | 页脚版本面/CSP/产物再产（versions·refresh 步） |
| tests/unit/（3 件） | W1428 | 18 例锁口径（覆盖四判据 + 两类豁免 + 大小写冲突） |
| HANDOVER.md | W1428 | 续接面与级联 |
| TODOS.md | W1428 | 续接面与级联 |
| AGENTS.md | W1428 | 级联/索引/统计/探针再产 |
| CHANGELOG.md | W1428 | 级联/索引/统计/探针再产 |
| CITATION.cff | W1428 | 级联/索引/统计/探针再产 |
| README.md | W1428 | 级联/索引/统计/探针再产 |
| STRUCTURE.md | W1428 | 级联/索引/统计/探针再产 |
| pytest.ini | W1428 | 级联/索引/统计/探针再产 |

## W1427 交接三层人机双轨批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（3 件） | W1427 | 42 行版段列回填为自身 W 号 + W1427 认领行（修正多写一格） |
| scripts/（1 件） | W1427 | 新增 _step_ledger_edition（版段占位判红·自读原文）+ 修正 |
| HANDOVER.md | W1427 | 续接面与级联 |
| TODOS.md | W1427 | 续接面与级联 |

## W1426 交接三层单一职责批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| archive/docs/（1 件） | W1426 | 超窗归档（W1366-W1367 迁入） |
| docs/00-导读/（3 件） | W1426 | 认领登记 + 回窗（59 行） |
| scripts/（1 件） | W1426 | 新增 _step_legacy_links（悬空引用/账本沉底双向判红·按章节判 |
| HANDOVER.md | W1426 | 续接面与级联 |
| TODOS.md | W1426 | 续接面与级联 |

## W1425 暗色基线遗漏登记批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（2 件） | W1425 | 认领登记 + 回窗 |
| scripts/output/（1 件） | W1425 | 入口索引重生成（修 W1422 遗留漂移） |
| HANDOVER.md | W1425 | 续接面与级联 |
| TODOS.md | W1425 | 续接面与级联 |

## W1424 暗色门禁覆盖补强批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1424 | 编排注释同步口径与基线页数 |
| docs/00-导读/（1 件） | W1424 | 认领登记 + 回窗 |
| scripts/（2 件） | W1424 | charts 面口径钉死（按内容含 svg·与语言无关·初判不成立留痕） |
| scripts/output/（1 件） | W1424 | 补入 4 个 EN 独有图表页实测行（168→172·均零缺陷） |
| HANDOVER.md | W1424 | 续接面与级联 |
| TODOS.md | W1424 | 续接面与级联 |

## W1423 D4 判据落地批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| archive/scripts/（1 件） | W1423 | 级联/索引/统计再产 |
| docs/00-导读/（2 件） | W1423 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1423 | R-2 报批材料与落地状态 + 度量口径更正 |
| docs/agent/（1 件） | W1423 | 第 12 槽描述扩间距判据（含允许值现读设计） |
| scripts/（1 件） | W1423 | W1423 扩间距裸值判据（_space_fails·允许值现读 tokens. |
| scripts/output/（1 件） | W1423 | 级联/索引/统计再产 |
| site/（4 件） | W1423 | 孤值归并或令牌传播重灌 |
| site/data/（6 件） | W1423 | 孤值归并或令牌传播重灌 |
| site/en/（7 件） | W1423 | 孤值归并或令牌传播重灌 |
| site/reader/（635 件） | W1423 | 孤值归并或令牌传播重灌 |
| tests/unit/（1 件） | W1423 | 适配 PageStats 属性访问 + 3 例间距判据单测 |
| DESIGN.md | W1423 | §4A.9 档数 13→19 + 补机器判据条 |
| HANDOVER.md | W1423 | 续接面与级联 |
| TODOS.md | W1423 | 续接面与级联 |

## W1422 D4 第三步 手写页间距归并批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| archive/scripts/（1 件） | W1422 | 级联/索引/统计再产 |
| docs/00-导读/（2 件） | W1422 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1422 | D4 第三步落地块（含 5,390→8,073 口径订正） |
| scripts/output/（1 件） | W1422 | 级联/索引/统计再产 |
| site/（11 件） | W1422 | 自含页补 --sp-16/18/28 页内副本（缺定义会导致间距归零） |
| site/data/（91 件） | W1422 | 裸间距同值替换为令牌（零视觉变化） |
| site/en/（138 件） | W1422 | 裸间距同值替换为令牌（零视觉变化） |
| site/reader/（635 件） | W1422 | 裸间距同值替换为令牌（零视觉变化） |
| DESIGN.md | W1422 | §4A.9 记录归并结果与残留三分类（流式/微调/负值） |
| HANDOVER.md | W1422 | 续接面与级联 |
| TODOS.md | W1422 | 续接面与级联 |

## W1421 Security 收尾批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| .githooks/（1 件） | W1421 | 第 3 步接入品牌守卫（fail-closed·后续步骤重编号） |
| docs/00-导读/（1 件） | W1421 | 认领登记 + 回窗 |
| docs/agent/（1 件） | W1421 | §4.2 补钩子链与上提理由、存量基线条 |
| scripts/（1 件） | W1421 | 改「存量基线 + 零新增」分流 + 4 例基线自测 + 指纹函数 |
| scripts/output/（1 件） | W1421 | 新增·存量基线 10 条（禁改面历史文献·按行指纹放行） |
| xiyouji-agent-web/（2 件） | W1421 | 锁定 dompurify 3.4.17 → 3.5.1（audit 归零） |
| HANDOVER.md | W1421 | 续接面与级联 |
| TODOS.md | W1421 | 续接面与级联 |

## W1420 Security 依赖漏洞修复批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1420 | 认领登记 + 回窗 |
| scripts/（1 件） | W1420 | filelock 4.2.10 → 4.3.3（双哈希同步·附 CVE 与定点复 |
| HANDOVER.md | W1420 | 续接面与级联 |
| TODOS.md | W1420 | 续接面与级联 |

## W1419 D4 第二步 reader 生成器令牌化批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1419 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1419 | D4 前两步落地块回写（含 reader 636 页口径订正） |
| scripts/（1 件） | W1419 | STYLE 26 个间距分量改令牌 + 段首口径注释（版式特值登记） |
| scripts/output/（1 件） | W1419 | 导航注入计划再产（build_reader 内 w1167 步骤） |
| site/reader/（635 件） | W1419 | reader 产物重生成（build_reader） |
| DESIGN.md | W1419 | §4A.9 reader 条由「未动」改「已改模板」并写收敛数 |
| HANDOVER.md | W1419 | 续接面与级联 |
| TODOS.md | W1419 | 续接面与级联 |

## W1418 D4 第一步 间距密集区补档批（2026-12-07）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（2 件） | W1418 | 认领登记 + 回窗 |
| scripts/output/（1 件） | W1418 | 令牌导出产物（export_design_tokens） |
| site/（3 件） | W1418 | 令牌传播链重灌（inline_css --force·--sp-* 入内联副本） |
| site/data/（1 件） | W1418 | 令牌传播链重灌（inline_css --force·--sp-* 入内联副本） |
| site/reader/（635 件） | W1418 | 令牌传播链重灌（inline_css --force·--sp-* 入内联副本） |
| DESIGN.md | W1418 | 新增 §4A.9 间距刻度（两段式/命名两类/栅格口径订正） |
| HANDOVER.md | W1418 | 续接面与级联 |
| TODOS.md | W1418 | 续接面与级联 |

## W1417 R-1 落地批（2026-12-06）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1417 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1417 | R-1 落地状态回写（已批准·不新开槽） |
| docs/agent/（1 件） | W1417 | 第 12 槽描述同步（含 W1022 私有块识别口径订正） |
| scripts/（1 件） | W1417 | 第 12 槽扩圆角裸值判据（_radius_fails + 按声明计数 + se |
| HANDOVER.md | W1417 | 续接面与级联 |
| TODOS.md | W1417 | 续接面与级联 |

## W1416 残留圆角定档批（2026-12-06）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1416 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1416 | D5 定档表回写 + 报批项 R-1 豁免材料 |
| site/（4 件） | W1416 | 自含页补 --radius-md/lg/pill 本地副本（W1273 先例）并 |
| site/data/（14 件） | W1416 | 残留裸圆角逐页定档（W1416·按元素语义） |
| site/en/（19 件） | W1416 | 残留裸圆角逐页定档（W1416·按元素语义） |
| HANDOVER.md | W1416 | 续接面与级联 |
| TODOS.md | W1416 | 续接面与级联 |

## W1415 B 档圆角与断点收敛批（2026-12-06）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1415 | 级联/版本面再产 |
| archive/docs/（6 件） | W1415 | 级联回窗产物（archive 步） |
| archive/scripts/（3 件） | W1415 | 批内脚本归位（圆角/断点变换器·含自含页可达性守卫） |
| docs/00-导读/（3 件） | W1415 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1415 | 体检报告 D5/D6 落地状态与口径订正回写 |
| docs/agent/（1 件） | W1415 | 第 35 槽描述同步补洞口径 |
| scripts/（1 件） | W1415 | 第 35 槽补第三通道 _open_tail_defect + 正负样本自测 6 |
| scripts/output/（14 件） | W1415 | 级联/索引/统计再产 |
| site/（10 件） | W1415 | 圆角零视觉映射 / 断点归并 / 失效声明修补（B 档页面侧） |
| site/data/（10 件） | W1415 | 圆角零视觉映射 / 断点归并 / 失效声明修补（B 档页面侧） |
| site/en/（58 件） | W1415 | 圆角零视觉映射 / 断点归并 / 失效声明修补（B 档页面侧） |
| site/reader/（635 件） | W1415 | 圆角零视觉映射 / 断点归并 / 失效声明修补（B 档页面侧） |
| DESIGN.md | W1415 | §4A.5 补登第五档 + 真值口径注同步 |
| HANDOVER.md | W1415 | 续接面与级联 |
| TODOS.md | W1415 | 续接面与级联 |
| AGENTS.md | W1415 | 版本面推进（agents_note 级联·幂等） |
| CHANGELOG.md | W1415 | 级联/版本面再产 |
| CITATION.cff | W1415 | 版本面推进（agents_note 级联·幂等） |
| README.md | W1415 | 版本面推进（agents_note 级联·幂等） |
| STRUCTURE.md | W1415 | 版本面推进（agents_note 级联·幂等） |

## W1414 A 档设计契约文档订正批（2026-12-06）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1414 | 版本面推进（幂等） |
| archive/docs/（5 件） | W1414 | 级联回窗（脚注迁出） |
| docs/00-导读/（2 件） | W1414 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1414 | D6 归因精度修正 + A 档落地状态回写 |
| scripts/output/（12 件） | W1414 | 本批新增 |
| site/（4 件） | W1414 | 页脚版本面/CSP 再算（versions/csp 步） |
| site/data/（2 件） | W1414 | 页脚版本面/CSP 再算（versions/csp 步） |
| DESIGN.md | W1414 | §4A.4 / §4A.5 / §4A.6 三节就地订正（圆角真值 / 死令牌标注 / 断点三层化） |
| TODOS.md | W1414 | 进行中条目登记与收官清理 |
| HANDOVER.md | W1414 | 在途锚点 + 级联 |
| CHANGELOG.md | W1414 | 级联·现役段 |
| AGENTS.md | W1414 | 版本面推进·脚注轮换（agents_note 级联） |
| README.md | W1414 | 版本面推进（幂等） |
| STRUCTURE.md | W1414 | 版本面推进（幂等） |
| CITATION.cff | W1414 | 版本面推进（幂等） |

## W1413 全站设计一致性体检批（2026-12-06）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1413 | 版本面推进（幂等） |
| archive/docs/（5 件） | W1413 | 级联回窗（脚注迁出） |
| docs/00-导读/（2 件） | W1413 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1413 | 本批新增·审查报告（只读审计 · 7 条盲区 + 4 条自证伪 + 四档建议路线 |
| scripts/（1 件） | W1413 | 本批新增·内部探针（875 页盲区维度实测 · `_` 前缀不纳根级覆盖强制） |
| scripts/output/（12 件） | W1413 | 本批新增 |
| site/（4 件） | W1413 | 页脚版本面/CSP 再算（versions/csp 步） |
| site/data/（2 件） | W1413 | 页脚版本面/CSP 再算（versions/csp 步） |
| TODOS.md | W1413 | 进行中条目登记与收官清理 |
| HANDOVER.md | W1413 | 在途锚点 + 级联 |
| CHANGELOG.md | W1413 | 级联·现役段 |
| AGENTS.md | W1413 | 版本面推进·脚注轮换（agents_note 级联） |
| README.md | W1413 | 版本面推进（幂等） |
| STRUCTURE.md | W1413 | 版本面推进（幂等） |
| CITATION.cff | W1413 | 版本面推进（幂等） |

## W1412 审计欠账复核与 MCP 真装批（2026-12-05）

| 文件 | W | 说明 |
|---|---|---|
| docs/00-导读/（1 件） | W1412 | 认领登记 + 回窗 |
| mcp-server/（3 件） | W1412 | fastmcp 钉版改 fastmcp[server]>=4,<5（0.x 重发 |
| scripts/output/（1 件） | W1412 | 本批新增 |
| TODOS.md | W1412 | 进行中条目登记与收官清理 |
| HANDOVER.md | W1412 | 在途锚点 + 级联 |
| CHANGELOG.md | W1412 | 级联·现役段 |

## W1411 续接可见性铁律批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1411 | 版本面级联 |
| archive/docs/（6 件） | W1411 | 回窗（台账迁出） |
| docs/00-导读/（3 件） | W1411 | 接手先读 TODOS 断点 |
| docs/10-方法论沉淀/（1 件） | W1411 | 第 1 步续接登记 / 第 7 步续接清理 |
| docs/11-方案报告/（1 件） | W1411 | stats 纪元面 |
| docs/agent/（1 件） | W1411 | 第 22 槽补检查 8 口径 |
| scripts/（3 件） | W1411 | 检查 8 续接可见性 + self-test 8/8 |
| scripts/output/（16 件） | W1411 | 本批新增 |
| scripts/utils/（1 件） | W1411 | 续接面解析与状态词表下沉（单源） |
| site/（4 件） | W1411 | 页脚版本面 |
| site/data/（2 件） | W1411 | 页脚版本面 |
| tests/unit/（2 件） | W1411 | refresh 派生面 |
| AGENTS.md | W1411 | 铁律 25 + 版本面级联（脚注轮换） |
| TODOS.md | W1411 | 维护契约 + 进行中条目 + T1/T2 行修复 |
| HANDOVER.md | W1411 | 在途锚点 + 契约第 ⑥ 条 + 级联 |
| CHANGELOG.md | W1411 | 级联·现役段 |
| pytest.ini | W1411 | stats 纪元面 |
| README.md | W1411 | 版本面级联 |
| STRUCTURE.md | W1411 | 版本面级联 |
| CITATION.cff | W1411 | 版本面级联 |

## W1410 可视化数据门禁提并发批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1410 | verify 调用加 --profile（段级耗时进 CI 日志） |
| archive/docs/（6 件） | W1410 | 回窗（台账迁出） |
| docs/00-导读/（2 件） | W1410 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1410 | stats 纪元面 |
| scripts/（2 件） | W1410 | 默认 workers 5→8（实测 -21%·判定零变化） |
| scripts/output/（16 件） | W1410 | 本批新增 |
| site/（3 件） | W1410 | 页脚版本面 |
| site/data/（2 件） | W1410 | 页脚版本面 |
| tests/unit/（3 件） | W1410 | 新增 3 例静态守卫 |
| CHANGELOG.md | W1410 | 级联·现役段 |
| HANDOVER.md | W1410 | 级联 + 进度面 |
| pytest.ini | W1410 | stats 纪元面 |
| README.md | W1410 | 版本面级联 |
| STRUCTURE.md | W1410 | 版本面级联 |
| AGENTS.md | W1410 | 版本面级联（脚注轮换） |
| CITATION.cff | W1410 | 版本面级联 |

## W1409 CI 探针缓存增量键根修批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1409 | 探针缓存 restore/save 改增量键（run_id + 前缀） |
| archive/docs/（6 件） | W1409 | 回窗（台账迁出） |
| docs/00-导读/（2 件） | W1409 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1409 | stats 纪元面 |
| scripts/（2 件） | W1409 | CI_STEPS 注释同步缓存策略（仿真注入等价 restore 命中） |
| scripts/output/（16 件） | W1409 | 本批新增 |
| site/（3 件） | W1409 | 页脚版本面 |
| site/data/（2 件） | W1409 | 页脚版本面 |
| tests/unit/（3 件） | W1409 | 新增 3 例键形态守卫 |
| CHANGELOG.md | W1409 | 级联·现役段 |
| HANDOVER.md | W1409 | 级联 + 进度面 |
| pytest.ini | W1409 | stats 纪元面 |
| README.md | W1409 | 版本面级联 |
| STRUCTURE.md | W1409 | 版本面级联 |
| AGENTS.md | W1409 | 版本面级联（脚注轮换） |
| CITATION.cff | W1409 | 版本面级联 |

## W1408 Security 品牌守卫复红根修批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1408 | 版本面级联 |
| archive/docs/（6 件） | W1408 | 回窗（台账迁出） |
| docs/00-导读/（2 件） | W1408 | 认领登记 + 回窗 |
| docs/11-方案报告/（1 件） | W1408 | stats 纪元面 |
| scripts/（3 件） | W1408 | 跳过表改「固定 + 点号白名单」通用规则（去品牌字面量） |
| scripts/output/（17 件） | W1408 | 对应行改写（去字面量·注明回退） |
| site/（3 件） | W1408 | 页脚版本面 |
| site/data/（2 件） | W1408 | 页脚版本面 |
| tests/unit/（4 件） | W1408 | 新增 2 例宿主目录判据 |
| .gitignore | W1408 | 回退 W1406 的宿主目录忽略行 |
| CHANGELOG.md | W1408 | 级联·现役段 |
| HANDOVER.md | W1408 | 级联 + 进度面 |
| pytest.ini | W1408 | stats 纪元面 |
| README.md | W1408 | 版本面级联 |
| STRUCTURE.md | W1408 | 版本面级联 |
| AGENTS.md | W1408 | 版本面级联（脚注轮换） |
| CITATION.cff | W1408 | 版本面级联 |

## W1407 计划方案存量债清偿批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1407 | 版本面级联 |
| archive/docs/（6 件） | W1407 | 回窗（台账迁出） |
| docs/00-导读/（2 件） | W1407 | 认领登记 + 回窗 |
| docs/11-方案报告/（12 件） | W1407 | 补执行摘要 |
| docs/agent/（1 件） | W1407 | 第 48 槽补记两处口径根修 |
| scripts/（2 件） | W1407 | C28 等价写法 + §12 记录类判据适用范围（C28 哨兵） |
| scripts/output/（16 件） | W1407 | 本批新增 |
| site/（3 件） | W1407 | 页脚版本面 |
| site/data/（2 件） | W1407 | 页脚版本面 |
| tests/unit/（3 件） | W1407 | 新增 3 例判据机器判据 |
| CHANGELOG.md | W1407 | 级联·现役段 |
| HANDOVER.md | W1407 | 级联 + 进度面 |
| TODOS.md | W1407 | 删 T8（判据满足） |
| pytest.ini | W1407 | stats 纪元面 |
| README.md | W1407 | 版本面级联 |
| STRUCTURE.md | W1407 | 版本面级联 |
| AGENTS.md | W1407 | 版本面级联（脚注轮换） |
| CITATION.cff | W1407 | 版本面级联 |

## W1406 归档工具与段数窗同源批（2026-12-04）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1406 | 版本面级联 |
| archive/docs/（6 件） | W1406 | 回窗 |
| docs/00-导读/（3 件） | W1406 | §8 修法指引改默认双窗档 |
| docs/11-方案报告/（1 件） | W1406 | stats 纪元面 |
| scripts/（4 件） | W1406 | 默认档改双窗（plan_to_windows 段数+字节取严） |
| scripts/output/（9 件） | W1406 | 本批新增 |
| scripts/utils/（1 件） | W1406 | SEG_WINDOW/SEG_WINDOW_BYTES_FLOOR 下沉（单一事 |
| site/（3 件） | W1406 | 页脚版本面 |
| site/data/（2 件） | W1406 | 页脚版本面 |
| tests/unit/（3 件） | W1406 | 新增 6 例双窗判据 |
| CHANGELOG.md | W1406 | 级联·现役段 |
| HANDOVER.md | W1406 | 级联 + 进度面 |
| TODOS.md | W1406 | 删 T7（判据满足） |
| pytest.ini | W1406 | stats 纪元面 |
| README.md | W1406 | 版本面级联 |
| STRUCTURE.md | W1406 | 版本面级联 |
| AGENTS.md | W1406 | 版本面级联（脚注轮换） |
| CITATION.cff | W1406 | 版本面级联 |

## W1405 计划方案探针口径根修批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| archive/docs/（1 件） | W1405 | 回窗（段数窗 65→63·迁出 W1341-W1342） |
| docs/11-方案报告/（1 件） | W1405 | stats 纪元面 |
| scripts/（1 件） | W1405 | 口径根修：缺口表滤 N/A + 配对动态化 + 汇总块 |
| scripts/output/（5 件） | W1405 | 本批新增 |
| tests/unit/（2 件） | W1405 | refresh 派生面 |
| CHANGELOG.md | W1405 | 级联·现役段 |
| HANDOVER.md | W1405 | 级联 |
| pytest.ini | W1405 | stats 纪元面 |

## W1404 补位接链与脚注订正批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1404 | 本批 touched |
| .githooks/（1 件） | W1404 | 本批 touched |
| .github/workflows/（1 件） | W1404 | 本批 touched |
| archive/docs/（6 件） | W1404 | 本批 touched |
| docs/00-导读/（3 件） | W1404 | 本批 touched |
| docs/10-方法论沉淀/（1 件） | W1404 | 本批 touched |
| docs/11-方案报告/（1 件） | W1404 | 本批 touched |
| docs/agent/（8 件） | W1404 | 本批 touched |
| docs/agent-guardrails/（2 件） | W1404 | 本批 touched |
| scripts/（12 件） | W1404 | 本批 touched |
| scripts/output/（20 件） | W1404 | 本批 touched |
| site/（4 件） | W1404 | 本批 touched |
| site/data/（3 件） | W1404 | 本批 touched |
| tests/unit/（8 件） | W1404 | 本批 touched |
| .pre-commit-config.yaml | W1404 | 本批 touched |
| AGENTS.md | W1404 | 本批 touched |
| CHANGELOG.md | W1404 | 本批 touched |
| CITATION.cff | W1404 | 本批 touched |
| HANDOVER.md | W1404 | 本批 touched |
| pitfalls.md | W1404 | 本批 touched |
| pytest.ini | W1404 | 本批 touched |
| README.md | W1404 | 本批 touched |
| STRUCTURE.md | W1404 | 本批 touched |

## W1403 收官链补位机械化批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1403 | 本批 touched |
| .githooks/（1 件） | W1403 | 本批 touched |
| .github/workflows/（1 件） | W1403 | 本批 touched |
| archive/docs/（6 件） | W1403 | 本批 touched |
| docs/00-导读/（3 件） | W1403 | 本批 touched |
| docs/10-方法论沉淀/（1 件） | W1403 | 本批 touched |
| docs/11-方案报告/（1 件） | W1403 | 本批 touched |
| docs/agent/（8 件） | W1403 | 本批 touched |
| docs/agent-guardrails/（2 件） | W1403 | 本批 touched |
| scripts/（9 件） | W1403 | 本批 touched |
| scripts/output/（19 件） | W1403 | 本批 touched |
| site/（4 件） | W1403 | 本批 touched |
| site/data/（3 件） | W1403 | 本批 touched |
| tests/unit/（7 件） | W1403 | 本批 touched |
| .pre-commit-config.yaml | W1403 | 本批 touched |
| AGENTS.md | W1403 | 本批 touched |
| CHANGELOG.md | W1403 | 本批 touched |
| CITATION.cff | W1403 | 本批 touched |
| HANDOVER.md | W1403 | 本批 touched |
| pitfalls.md | W1403 | 本批 touched |
| pytest.ini | W1403 | 本批 touched |
| README.md | W1403 | 本批 touched |
| STRUCTURE.md | W1403 | 本批 touched |

## W1402 降级路径坑位补录批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1402 | 本批 touched |
| .githooks/（1 件） | W1402 | 本批 touched |
| .github/workflows/（1 件） | W1402 | 本批 touched |
| archive/docs/（6 件） | W1402 | 本批 touched |
| docs/00-导读/（3 件） | W1402 | 本批 touched |
| docs/11-方案报告/（1 件） | W1402 | 本批 touched |
| docs/agent/（8 件） | W1402 | 本批 touched |
| docs/agent-guardrails/（2 件） | W1402 | 本批 touched |
| scripts/（7 件） | W1402 | 本批 touched |
| scripts/output/（18 件） | W1402 | 本批 touched |
| site/（4 件） | W1402 | 本批 touched |
| site/data/（3 件） | W1402 | 本批 touched |
| tests/unit/（6 件） | W1402 | 本批 touched |
| .pre-commit-config.yaml | W1402 | 本批 touched |
| AGENTS.md | W1402 | 本批 touched |
| CHANGELOG.md | W1402 | 本批 touched |
| CITATION.cff | W1402 | 本批 touched |
| HANDOVER.md | W1402 | 本批 touched |
| pitfalls.md | W1402 | 本批 touched |
| pytest.ini | W1402 | 本批 touched |
| README.md | W1402 | 本批 touched |
| STRUCTURE.md | W1402 | 本批 touched |

## W1401 推送链路坑位补录批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1401 | 本批 touched |
| .githooks/（1 件） | W1401 | 本批 touched |
| .github/workflows/（1 件） | W1401 | 本批 touched |
| archive/docs/（6 件） | W1401 | 本批 touched |
| docs/00-导读/（3 件） | W1401 | 本批 touched |
| docs/11-方案报告/（1 件） | W1401 | 本批 touched |
| docs/agent/（8 件） | W1401 | 本批 touched |
| docs/agent-guardrails/（2 件） | W1401 | 本批 touched |
| scripts/（5 件） | W1401 | 本批 touched |
| scripts/output/（17 件） | W1401 | 本批 touched |
| site/（4 件） | W1401 | 本批 touched |
| site/data/（3 件） | W1401 | 本批 touched |
| tests/unit/（5 件） | W1401 | 本批 touched |
| .pre-commit-config.yaml | W1401 | 本批 touched |
| AGENTS.md | W1401 | 本批 touched |
| CHANGELOG.md | W1401 | 本批 touched |
| CITATION.cff | W1401 | 本批 touched |
| HANDOVER.md | W1401 | 本批 touched |
| pitfalls.md | W1401 | 本批 touched |
| pytest.ini | W1401 | 本批 touched |
| README.md | W1401 | 本批 touched |
| STRUCTURE.md | W1401 | 本批 touched |

## W1400 对抗审查与 Backlog 对账批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1400 | 本批 touched |
| .githooks/（1 件） | W1400 | 本批 touched |
| .github/workflows/（1 件） | W1400 | 本批 touched |
| archive/docs/（6 件） | W1400 | 本批 touched |
| docs/00-导读/（3 件） | W1400 | 本批 touched |
| docs/11-方案报告/（1 件） | W1400 | 本批 touched |
| docs/agent/（8 件） | W1400 | 本批 touched |
| docs/agent-guardrails/（2 件） | W1400 | 本批 touched |
| scripts/（5 件） | W1400 | 本批 touched |
| scripts/output/（16 件） | W1400 | 本批 touched |
| site/（4 件） | W1400 | 本批 touched |
| site/data/（3 件） | W1400 | 本批 touched |
| tests/unit/（5 件） | W1400 | 本批 touched |
| .pre-commit-config.yaml | W1400 | 本批 touched |
| AGENTS.md | W1400 | 本批 touched |
| CHANGELOG.md | W1400 | 本批 touched |
| CITATION.cff | W1400 | 本批 touched |
| HANDOVER.md | W1400 | 本批 touched |
| pitfalls.md | W1400 | 本批 touched |
| pytest.ini | W1400 | 本批 touched |
| README.md | W1400 | 本批 touched |
| STRUCTURE.md | W1400 | 本批 touched |

## W1399 CI 观测面坑位补录批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1399 | 本批 touched |
| archive/docs/（5 件） | W1399 | 本批 touched |
| docs/00-导读/（2 件） | W1399 | 本批 touched |
| docs/11-方案报告/（1 件） | W1399 | 本批 touched |
| docs/agent/（7 件） | W1399 | 本批 touched |
| scripts/output/（12 件） | W1399 | 本批 touched |
| tests/unit/（2 件） | W1399 | 本批 touched |
| AGENTS.md | W1399 | 本批 touched |
| CHANGELOG.md | W1399 | 本批 touched |
| CITATION.cff | W1399 | 本批 touched |
| HANDOVER.md | W1399 | 本批 touched |
| README.md | W1399 | 本批 touched |
| STRUCTURE.md | W1399 | 本批 touched |
| pitfalls.md | W1399 | 本批 touched |
| pytest.ini | W1399 | 本批 touched |

## W1398 Validation Harness phase-2 a11y 单门禁接入批（2026-12-03）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1398 | 本批 touched |
| archive/docs/（6 件） | W1398 | 本批 touched |
| docs/00-导读/（2 件） | W1398 | 本批 touched |
| docs/11-方案报告/（1 件） | W1398 | 本批 touched |
| scripts/（2 件） | W1398 | 本批 touched |
| scripts/output/（16 件） | W1398 | 本批 touched |
| site/（3 件） | W1398 | 本批 touched |
| site/data/（2 件） | W1398 | 本批 touched |
| tests/unit/（3 件） | W1398 | 本批 touched |
| AGENTS.md | W1398 | 本批 touched |
| CITATION.cff | W1398 | 本批 touched |
| README.md | W1398 | 本批 touched |
| STRUCTURE.md | W1398 | 本批 touched |
| CHANGELOG.md | W1398 | 本批 touched |
| HANDOVER.md | W1398 | 本批 touched |
| TODOS.md | W1398 | 本批 touched |
| pytest.ini | W1398 | 本批 touched |

## W1397 pre-commit 失效 P0 根修批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .githooks/（1 件） | W1397 | 本批 touched |
| .github/workflows/（1 件） | W1397 | 本批 touched |
| archive/docs/（6 件） | W1397 | 本批 touched |
| docs/00-导读/（2 件） | W1397 | 本批 touched |
| docs/11-方案报告/（1 件） | W1397 | 本批 touched |
| docs/agent/（1 件） | W1397 | 本批 touched |
| scripts/（3 件） | W1397 | 本批 touched |
| scripts/output/（16 件） | W1397 | 本批 touched |
| site/（3 件） | W1397 | 本批 touched |
| site/data/（2 件） | W1397 | 本批 touched |
| tests/unit/（4 件） | W1397 | 本批 touched |
| AGENTS.md | W1397 | 本批 touched |
| CHANGELOG.md | W1397 | 本批 touched |
| CITATION.cff | W1397 | 本批 touched |
| HANDOVER.md | W1397 | 本批 touched |
| README.md | W1397 | 本批 touched |
| STRUCTURE.md | W1397 | 本批 touched |
| TODOS.md | W1397 | 本批 touched |
| pytest.ini | W1397 | 本批 touched |

## W1396 Validation Harness phase-1 单门禁适配器批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1396 | 本批 touched |
| archive/docs/（6 件） | W1396 | 本批 touched |
| docs/00-导读/（2 件） | W1396 | 本批 touched |
| docs/11-方案报告/（1 件） | W1396 | 本批 touched |
| scripts/（4 件） | W1396 | 本批 touched |
| scripts/output/（16 件） | W1396 | 本批 touched |
| site/（3 件） | W1396 | 本批 touched |
| site/data/（2 件） | W1396 | 本批 touched |
| tests/unit/（3 件） | W1396 | 本批 touched |
| AGENTS.md | W1396 | 本批 touched |
| CHANGELOG.md | W1396 | 本批 touched |
| CITATION.cff | W1396 | 本批 touched |
| HANDOVER.md | W1396 | 本批 touched |
| README.md | W1396 | 本批 touched |
| STRUCTURE.md | W1396 | 本批 touched |
| TODOS.md | W1396 | 本批 touched |
| pytest.ini | W1396 | 本批 touched |

## W1395 判定口径订正与数据源恢复方案批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1395 | 级联派生面 |
| archive/docs/（6 件） | W1395 | 级联派生面 |
| docs/00-导读/（2 件） | W1395 | W1395 认领行 |
| docs/11-方案报告/（3 件） | W1395 | stats 纪元面（collected 计数） |
| docs/superpowers/（3 件） | W1395 | 新增：数据源恢复方案（候选矩阵+判据+需裁决三项） |
| scripts/（1 件） | W1395 | 级联派生面 |
| scripts/output/（16 件） | W1395 | 级联派生面 |
| site/（4 件） | W1395 | 级联派生面 |
| site/data/（3 件） | W1395 | 级联派生面 |
| tests/unit/（3 件） | W1395 | gen_folder_docs 拾取新测试 |
| xiyouji-agent-web/（2 件） | W1395 | tar 7.5.22→8.0.4 |
| xiyouji-desktop/（2 件） | W1395 | tar 7.5.22→8.0.4（跨 major·唯一补丁版本） |
| AGENTS.md | W1395 | 级联派生面 |
| CHANGELOG.md | W1395 | 本批段 |
| CITATION.cff | W1395 | 级联派生面 |
| HANDOVER.md | W1395 | 冻结条款末句订正为三档同源 + 本批进度 |
| README.md | W1395 | 级联派生面 |
| STRUCTURE.md | W1395 | 级联派生面 |
| pytest.ini | W1395 | stats 纪元面（collected 2095） |

## W1394 tar 跨 major 升版批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1394 | 级联派生面 |
| archive/docs/（6 件） | W1394 | 级联派生面 |
| docs/00-导读/（2 件） | W1394 | W1394 认领行 |
| docs/11-方案报告/（1 件） | W1394 | stats 纪元面（collected 计数） |
| scripts/（1 件） | W1394 | 级联派生面 |
| scripts/output/（16 件） | W1394 | 级联派生面 |
| site/（4 件） | W1394 | 级联派生面 |
| site/data/（3 件） | W1394 | 级联派生面 |
| tests/unit/（3 件） | W1394 | gen_folder_docs 拾取新测试 |
| xiyouji-agent-web/（2 件） | W1394 | tar 7.5.22→8.0.4 |
| xiyouji-desktop/（2 件） | W1394 | tar 7.5.22→8.0.4（跨 major·唯一补丁版本） |
| AGENTS.md | W1394 | 级联派生面 |
| CHANGELOG.md | W1394 | 本批段 |
| CITATION.cff | W1394 | 级联派生面 |
| HANDOVER.md | W1394 | 级联派生面 |
| README.md | W1394 | 级联派生面 |
| STRUCTURE.md | W1394 | 级联派生面 |
| pytest.ini | W1394 | stats 纪元面（collected 2095） |

## W1393 CI 债 forward-fix 批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（2 件） | W1393 | 级联派生面 |
| archive/docs/（6 件） | W1393 | 级联派生面 |
| docs/00-导读/（2 件） | W1393 | W1393 认领行 |
| docs/11-方案报告/（1 件） | W1393 | stats 纪元面（collected 计数） |
| scripts/（2 件） | W1393 | 级联派生面 |
| scripts/lighthouse/（1 件） | W1393 | 按 CI 同版本 npm10 重生成（恢复被 npm11 误裁的必需条目） |
| scripts/output/（17 件） | W1393 | 级联派生面 |
| site/（4 件） | W1393 | 级联派生面 |
| site/data/（3 件） | W1393 | 级联派生面 |
| tests/unit/（2 件） | W1393 | gen_folder_docs 拾取新测试 |
| xiyouji-agent-web/（1 件） | W1393 | ws 8.21.3→8.23.1（新公告：pong 无界内存耗尽·生产依赖阻断） |
| AGENTS.md | W1393 | 级联派生面 |
| CHANGELOG.md | W1393 | 本批段 |
| CITATION.cff | W1393 | 级联派生面 |
| HANDOVER.md | W1393 | 级联派生面 |
| README.md | W1393 | 级联派生面 |
| STRUCTURE.md | W1393 | 级联派生面 |
| pytest.ini | W1393 | stats 纪元面（collected 2095） |

## W1392 构建期依赖安全债清偿批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1392 | 级联派生面 |
| archive/docs/（6 件） | W1392 | 级联派生面 |
| docs/00-导读/（2 件） | W1392 | W1392 认领行 |
| docs/11-方案报告/（1 件） | W1392 | stats 纪元面（collected 计数） |
| scripts/（3 件） | W1392 | 级联派生面 |
| scripts/lighthouse/（1 件） | W1392 | glob 14.0.4→14.0.7 / minimatch→11.0.10 / |
| scripts/output/（15 件） | W1392 | 级联派生面 |
| site/（4 件） | W1392 | 级联派生面 |
| site/data/（3 件） | W1392 | 级联派生面 |
| tests/unit/（3 件） | W1392 | gen_folder_docs 拾取新测试 |
| xiyouji-desktop/（1 件） | W1392 | cross-spawn 7.0.6→7.1.2 / minimatch 同期升版 |
| AGENTS.md | W1392 | 级联派生面 |
| CHANGELOG.md | W1392 | 本批段 |
| CITATION.cff | W1392 | 级联派生面 |
| HANDOVER.md | W1392 | 级联派生面 |
| README.md | W1392 | 级联派生面 |
| STRUCTURE.md | W1392 | 级联派生面 |
| pytest.ini | W1392 | stats 纪元面（collected 2095） |

## W1391 工具链判据化批与复盘触发器双址根修（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1391 | 本批改动 |
| archive/docs/（6 件） | W1391 | 本批改动 |
| docs/00-导读/（2 件） | W1391 | 本批改动 |
| docs/10-方法论沉淀/（1 件） | W1391 | 本批改动 |
| docs/11-方案报告/（1 件） | W1391 | 本批改动 |
| docs/agent/（1 件） | W1391 | 本批改动 |
| docs/superpowers/（1 件） | W1391 | 本批改动 |
| scripts/（5 件） | W1391 | 本批改动 |
| scripts/output/（16 件） | W1391 | 本批改动 |
| site/（3 件） | W1391 | 本批改动 |
| site/data/（2 件） | W1391 | 本批改动 |
| tests/unit/（3 件） | W1391 | 本批改动 |
| AGENTS.md | W1391 | 本批改动 |
| CHANGELOG.md | W1391 | 本批改动 |
| CITATION.cff | W1391 | 本批改动 |
| HANDOVER.md | W1391 | 本批改动 |
| README.md | W1391 | 本批改动 |
| STRUCTURE.md | W1391 | 本批改动 |
| pytest.ini | W1391 | 本批改动 |

## W1390 复盘报告与 lfs 修复方案文档批（2026-12-02）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1390 | 级联派生面 |
| archive/docs/（9 件） | W1390 | 级联派生面 |
| docs/00-导读/（2 件） | W1390 | W1390 认领行 |
| docs/agent/（6 件） | W1390 | 级联派生面 |
| docs/superpowers/（3 件） | W1390 | 新增：lfs fail-closed 修复方案（git -z 同族审计唯一真遗留 |
| scripts/（1 件） | W1390 | 重生成（报告/方案引用脚本面更新） |
| scripts/output/（16 件） | W1390 | refresh 派生面 |
| site/（4 件） | W1390 | 级联派生面 |
| site/data/（3 件） | W1390 | 级联派生面 |
| tests/unit/（2 件） | W1390 | 级联派生面 |
| AGENTS.md | W1390 | 级联派生面 |
| CHANGELOG.md | W1390 | 级联派生面 |
| CITATION.cff | W1390 | 级联派生面 |
| HANDOVER.md | W1390 | 级联派生面 |
| README.md | W1390 | 级联派生面 |
| STRUCTURE.md | W1390 | 级联派生面 |
| pitfalls.md | W1390 | 级联派生面 |

## W1389 入口索引 git 参数顺序与跟踪面口径终修（2026-12-01）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1389 | 级联派生面 |
| archive/docs/（6 件） | W1389 | 级联派生面 |
| docs/00-导读/（2 件） | W1389 | W1388 回填行 + W1389 认领行 |
| docs/11-方案报告/（1 件） | W1389 | stats 标记刷新（pytest_collected 2078→2081） |
| docs/agent/（6 件） | W1389 | 级联派生面 |
| scripts/（2 件） | W1389 | 重生成（S4 条目 93→0） |
| scripts/output/（16 件） | W1389 | 级联派生面 |
| site/（3 件） | W1389 | 级联派生面 |
| site/data/（3 件） | W1389 | 级联派生面 |
| tests/unit/（3 件） | W1389 | 级联派生面 |
| AGENTS.md | W1389 | 级联派生面 |
| CHANGELOG.md | W1389 | 级联派生面 |
| CITATION.cff | W1389 | 级联派生面 |
| HANDOVER.md | W1389 | 级联派生面 |
| README.md | W1389 | 级联派生面 |
| STRUCTURE.md | W1389 | 级联派生面 |
| pitfalls.md | W1389 | 级联派生面 |
| pytest.ini | W1389 | stats 标记刷新（pytest_collected 2078→2081） |

## W1388 入口索引 docs 扫描跟踪面口径（2026-12-01）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1388 | 级联派生面 |
| archive/docs/（6 件） | W1388 | 级联派生面 |
| docs/00-导读/（2 件） | W1388 | W1387 回填行 + W1388 认领行 |
| docs/agent/（6 件） | W1388 | 级联派生面 |
| scripts/（2 件） | W1388 | 重生成（docs 条目去本机未跟踪面） |
| scripts/output/（15 件） | W1388 | 级联派生面 |
| site/（3 件） | W1388 | 级联派生面 |
| site/data/（3 件） | W1388 | 级联派生面 |
| tests/unit/（2 件） | W1388 | 级联派生面 |
| AGENTS.md | W1388 | 级联派生面 |
| CHANGELOG.md | W1388 | 级联派生面 |
| CITATION.cff | W1388 | 级联派生面 |
| HANDOVER.md | W1388 | 级联派生面 |
| README.md | W1388 | 级联派生面 |
| STRUCTURE.md | W1388 | 级联派生面 |
| pitfalls.md | W1388 | 级联派生面 |

## W1387 入口索引钩子扫描确定性根修（2026-12-01）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1387 | 级联派生面 |
| archive/docs/（6 件） | W1387 | 级联派生面 |
| docs/00-导读/（2 件） | W1387 | W1386 回填行 + W1387 认领行 |
| docs/agent/（6 件） | W1387 | 级联派生面 |
| scripts/（2 件） | W1387 | 重生成（钩子行去本机态污染） |
| scripts/output/（10 件） | W1387 | 级联派生面 |
| site/（3 件） | W1387 | 级联派生面 |
| site/data/（3 件） | W1387 | 级联派生面 |
| tests/unit/（2 件） | W1387 | 级联派生面 |
| AGENTS.md | W1387 | 级联派生面 |
| CHANGELOG.md | W1387 | 级联派生面 |
| CITATION.cff | W1387 | 级联派生面 |
| HANDOVER.md | W1387 | 级联派生面 |
| README.md | W1387 | 级联派生面 |
| STRUCTURE.md | W1387 | 级联派生面 |
| pitfalls.md | W1387 | 级联派生面 |

## W1386 CI 债清偿 forward-fix（2026-12-01）

| 文件 | W | 说明 |
|---|---|---|
| .github/workflows/（1 件） | W1386 | 级联派生面 |
| archive/docs/（6 件） | W1386 | 级联派生面 |
| docs/00-导读/（2 件） | W1386 | W1385 回填行 + W1386 认领行 |
| docs/agent/（6 件） | W1386 | 级联派生面 |
| scripts/（9 件） | W1386 | 品牌行级标记（docstring 历史用法行） |
| scripts/output/（10 件） | W1386 | 级联派生面 |
| site/（3 件） | W1386 | 级联派生面 |
| site/data/（3 件） | W1386 | 级联派生面 |
| tests/unit/（9 件） | W1386 | 级联派生面 |
| xiyouji-agent-web/（1 件） | W1386 | npm audit fix（react-router 2 high·regist |
| AGENTS.md | W1386 | 级联派生面 |
| CHANGELOG.md | W1386 | 级联派生面 |
| CITATION.cff | W1386 | 级联派生面 |
| HANDOVER.md | W1386 | 级联派生面 |
| README.md | W1386 | 级联派生面 |
| STRUCTURE.md | W1386 | 级联派生面 |
| pitfalls.md | W1386 | 级联派生面 |

## W1385 ci_sim 探针缓存注入（2026-12-01）

| 文件 | W | 说明 |
|---|---|---|
| .agent/skills/（1 件） | W1385 | stats 标记刷新 |
| .github/workflows/（1 件） | W1385 | 级联派生面 |
| archive/docs/（7 件） | W1385 | 级联派生面 |
| docs/00-导读/（3 件） | W1385 | 认领行 + 归档迁出 2 行 |
| docs/11-方案报告/（1 件） | W1385 | stats 标记刷新 |
| docs/agent/（7 件） | W1385 | 订正：变异台纪律项改无序形态（计数面归纯·E-324 ③） |
| scripts/（6 件） | W1385 | 改造：cascade manifest 自 add（W1385 根修）+ E74 |
| scripts/output/（17 件） | W1385 | refresh 派生面 |
| scripts/rag/（2 件） | W1385 | 改写嵌套推导式→显式循环（guardrails 债清偿·行为不变） |
| site/（3 件） | W1385 | 级联派生面 |
| site/data/（3 件） | W1385 | 级联派生面 |
| tests/unit/（5 件） | W1385 | 级联派生面 |
| AGENTS.md | W1385 | 级联派生面 |
| CHANGELOG.md | W1385 | 级联派生面 |
| CITATION.cff | W1385 | 级联派生面 |
| HANDOVER.md | W1385 | 级联派生面 |
| README.md | W1385 | 级联派生面 |
| STRUCTURE.md | W1385 | 级联派生面 |
| pitfalls.md | W1385 | E-324 反查行 |
| pytest.ini | W1385 | stats collected 刷新 |

> **维护契约**：本索引按 W 追加登记（每文件 1 行 + 一句摘要），历史段禁改；新增/变更文件必须先有 CHANGELOG 对应 W 段再登记（双索引铁律），禁止无 W 段单独登记。
