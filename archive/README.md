# archive/ — 项目归档区

> **定位**：退役文件的统一存放处（W734 归档体系统一 · 2026-10-13；W735 全仓大归档）。归档件只追加、禁回溯修改（文档规范 §11.2）。
> **配套规则**：`docs/00-导读/文档规范.md` §5「归档根与分类」——触发条件（退役替换 / 体积超限）+ 分类归置 + 命名规范。
> **归档工具**：`scripts/archive_file.py`（W735 建）——单件/小批归档（git mv + 引用扫描 + 台账登记一次性完成）。
> **台账维护**：每次归档在本文件「二、归档台账」追加一行（工具自动 / 大批量批处理手动登记）。

---

## 一、结构（按类归置 · 用到才建）

```
archive/
├── README.md                    ← 本文件（总索引 + 台账）
├── docs/                        ← 文档类（.md/.txt 等）
│   ├── CHANGELOG-ARCHIVE.md         CHANGELOG 历史段（一级归档）
│   ├── CHANGELOG-ARCHIVE-tier2.md
│   ├── CHANGELOG-ARCHIVE-tier2-W400-W559.md   范围件（W400-W559·W995 拆分定形）   超 1MB 二级归档
│   ├── HANDOVER-ARCHIVE.md          交接文档滚动淘汰的历史里程碑块
│   ├── file-index-ARCHIVE.md        文件索引历史段
│   ├── AGENTS-ARCHIVE.md            AGENTS.md 脚注沿革
│   ├── STRUCTURE-ARCHIVE.md         STRUCTURE.md 历史详细清单
│   ├── plans/                       已完结方案/计划/评估档（28 件·W735 迁入）
│   ├── specs/                       早期设计稿（8 件·W735 迁入）
│   ├── _dev/                        开发草稿区（10 件·W735 迁入·含来源子目录）
│   ├── w550-shot-review/            W550 截图审查产物（11 件·来源成组）
│   ├── templates/                   历史模板归馆（3 件·W797·采用率 0%·W1014 补声明）
│   └── 复盘报告/                    工作复盘报告（9 件·滚动归档）
├── hyperframes/                 ← 视频化架构 compositions（W206·W1157 退役整迁·22 件）
└── scripts/                     ← 脚本类（.py/.js/.json/.txt 等）
    ├── （45 件）                    历史一次性脚本（早期迁移）
    ├── audit/                       早期 W051-W102 验证脚本（10 件·含自身 README）
    ├── attic/                       原 scripts/_attic 整迁（32 件·自含 README）
    ├── batches/                     批次一次性产物（W735 迁入起·按 W 段分桶）
    │   ├── w4xx/ w5xx/ w6xx/ w7xx/ w8xx/ w9xx/ w10xx/   各 W 段：spec / 级联清单 / 一次性脚本 / 中间产物
    │   └── misc/                    无 W 号件（早期 fix/audit/diag 89 + W977 批量 +60 + W1011 归位 +1 = 内容 150·计数见台账组行）
    └── review-pass3/                W557 三轮全站审查产物（105 件·含 prompts/）
```

**分类原则**：类别强制定档（docs/scripts/data/config… 按文件格式类推），二级分组按需启用（来源成组或量超 ~50 件时用子目录）；不预建空目录。

---

## 二、归档台账

> 组级登记（目录整迁）+ 单件登记（核心归档件）。逐件明细见 `scripts/output/file-index.md` 对应 W 段。

| 归档件 | 来源 | 归档批次 | 日期 | 原因 |
|---|---|---|---|---|
| `archive/docs/CHANGELOG-ARCHIVE.md` | CHANGELOG.md 历史段（v2.3.32-v2.3.293·W417-W699 区间） | W511 · W422 · W681 · W736 滚动 | 滚动 | 体积超限一级归档 |
| `archive/docs/CHANGELOG-ARCHIVE-tier2.md` | 同上早期段（v0.1-v2.3.31 区间） | W513 建 · W422 追加 | 滚动 | 超 1MB 二级归档 |
| `archive/docs/HANDOVER-ARCHIVE.md` | 交接文档历史里程碑块 | 滚动（W534 语义） | 滚动 | 交接文档滚动淘汰 |
| `archive/docs/file-index-ARCHIVE.md` | file-index.md 历史段（W031-W699 区间） | W511 · W422 · W736 滚动 | 滚动 | 索引反向滚动 |
| `archive/docs/AGENTS-ARCHIVE.md` | AGENTS.md 脚注沿革（W458-W700 起） | 滚动（W709 起） | 滚动 | AGENTS 分层滚动淘汰 |
| `archive/docs/STRUCTURE-ARCHIVE.md` | STRUCTURE.md 历史详细清单 | 历史滚动 | 滚动 | 结构文档瘦身 |
| `archive/scripts/batches/w9xx/`（71 件·W1002 入 72·W1004 转正迁出 `_w988_subject.py`） | `scripts/_w9xx_*.py` 一次性/诊断脚本 | W1002 | 2026-10-29 | 批次收官归档（三档归位定式·第 42 门禁 C4 起判） |
| `archive/scripts/batches/w10xx/`（8 件·新桶） | `scripts/_w10xx_*.py` 一次性/诊断脚本（四位号首批） | W1002 | 2026-10-29 | 批次收官归档（同上·新段桶建立） |
| `docs/w550-shot-review/`（11 件） | W550 五轮截图审查会话产物 | W550 后整组归档 | 滚动 | 批次完结·来源成组 |
| `docs/复盘报告/`（9 件） | docs/10-方法论沉淀 复盘报告（5 件 09-05~09-16 滚动 + 4 件 10-01~10-06 W735 迁入） | 滚动 · W735 | 滚动 | 时点性报告·间隔归档 |
| `scripts/`（45 件） | 原 scripts/archive 整体迁入 | W734 迁入 | 2026-10-13 | 历史一次性脚本存档 |
| `scripts/audit/`（10 件+README） | 原 scripts/audit/archive 整迁 | W734 迁入 | 2026-10-13 | 早期验证脚本存档 |
| `docs/plans/`（28 件） | docs/superpowers/plans 已完结方案/计划/评估 | W735 | 2026-10-13 | 批次完结归档（保留 8 件活跃/待办/被引用件） |
| `docs/specs/`（8 件） | docs/superpowers/specs 早期设计稿 | W735 | 2026-10-13 | 批次完结归档 |
| `docs/_dev/`（10 件） | docs/_dev 开发草稿（v07v08 计划/v0.8 构思/三份 2026-10-02 报告组） | W735 | 2026-10-13 | 草稿区清理（保留来源子目录结构） |
| `scripts/attic/`（32 件） | 原 scripts/_attic 整迁（自含 README） | W735 | 2026-10-13 | 历史存档区归位 |
| `scripts/batches/`（544 件） | scripts/ 根下 _ 件 + scripts/output 批次产物（spec/级联清单/一次性脚本/中间产物）+ tmpe 晋升批次工具（W742 起·首批=fix_quotes×4 归 w7xx） | W735 | 2026-10-13 | 已完结批次一次性产物归档（保留活跃线 _s4~_s7/活跃基线/被现役引用工具） |
| `scripts/review-pass3/`（105 件） | scripts/output/review-pass3（W557 三轮全站审查产物） | W735 | 2026-10-13 | 批次完结·组级归档 |

---


---
| `archive/scripts/batches/misc/`（+60 件） | scripts/ 顶层 `_` 一次性件（引用剔除后本组 60 件） | W977 | 2026-10-27 | 一次性/诊断件批量退役（体检登记项·语料级引用剔除后 287 件入库·15 件现役硬保留·152 件 S4 本地件不入仓） |
| `archive/scripts/batches/w6xx/`（+2 件） | scripts/ 顶层 `_` 一次性件（引用剔除后本组 2 件） | W977 | 2026-10-27 | 一次性/诊断件批量退役（体检登记项·语料级引用剔除后 287 件入库·15 件现役硬保留·152 件 S4 本地件不入仓） |
| `archive/scripts/batches/w7xx/`（+31 件） | scripts/ 顶层 `_` 一次性件（引用剔除后本组 31 件） | W977 | 2026-10-27 | 一次性/诊断件批量退役（体检登记项·语料级引用剔除后 287 件入库·15 件现役硬保留·152 件 S4 本地件不入仓） |
| `archive/scripts/batches/w8xx/`（+42 件·W1012 再入 4 件大基线 JSON ≈33MB） | scripts/ 顶层 `_` 一次性件（引用剔除后本组 42 件） | W977 | 2026-10-27 | 一次性/诊断件批量退役（体检登记项·语料级引用剔除后 287 件入库·15 件现役硬保留·152 件 S4 本地件不入仓） |
| `archive/scripts/batches/w9xx/`（+151 件） | scripts/ 顶层 `_` 一次性件（引用剔除后本组 151 件·含 1 件 _w954_review_evidence 复盘取证锚点复位） | W977 | 2026-10-27 | 一次性/诊断件批量退役（体检登记项·语料级引用剔除后 287 件入库·15 件现役硬保留·152 件 S4 本地件不入仓） |

---
| `archive/scripts/batches/w9xx/_w988_close.py` | `scripts/_w988_close.py` | W992 | 2026-10-27 | W988 并行批遗留一次性件·零引用·W992 定向退役 |
| `archive/scripts/batches/w9xx/_w988_pitfalls2.py` | `scripts/_w988_pitfalls2.py` | W992 | 2026-10-27 | W988 并行批遗留一次性件·零引用·W992 定向退役 |
| `archive/scripts/batches/w9xx/_w988_record_adoption.py` | `scripts/_w988_record_adoption.py` | W992 | 2026-10-27 | W988 并行批遗留一次性件·零引用·W992 定向退役 |
| `archive/scripts/batches/w9xx/_w988_sync_87.py` | `scripts/_w988_sync_87.py` | W992 | 2026-10-27 | W988 并行批遗留一次性件·零引用·W992 定向退役 |

---
| `archive/scripts/`（顶层存量 +51 件） | scripts/ 顶层工具与一次性件（W735 大归档直接落顶层·非批次段·含 w286 禁重跑族与目录 README/index；W1520 入 _retired_verify_chapters.py） | W735·W994 补登记·W1520·W1536 订正 | 2026-10-28 | 存量组行补登记（W994 归档健康探针 T2 对账基线·此前仅结构树目录级提及；W1536 订正计数 53→51 与正则形态） |
| `archive/scripts/batches/w4xx/`（+11 件） | scripts/ 顶层 `_` 一次性件（W400 段·W735 迁入） | W735·W994 补登记 | 2026-10-28 | 存量组行补登记（W994 归档健康探针 T2 对账基线·此前仅结构树目录级提及） |
| `archive/scripts/batches/w5xx/`（+149 件） | scripts/ 顶层 `_` 一次性件（W500 段·W735 迁入） | W735·W994 补登记 | 2026-10-28 | 存量组行补登记（W994 归档健康探针 T2 对账基线·此前仅结构树目录级提及） |

---
| `archive/docs/CHANGELOG-ARCHIVE-tier2-W400-W559.md` | CHANGELOG-ARCHIVE-tier2.md 拆分范围件（W400-W559·144 段·W994 迁入） | W994 迁入 · W995 拆分定形 | 2026-10-28 | tier-2 容器 1044KB 破 1MB·按 W 段拆分（主人授权） |
| `archive/docs/file-index-ARCHIVE-tier2.md` | file-index-ARCHIVE.md 二级归档（目录节 W031-W048 时代·10 节） | W994 建 | 2026-10-28 | tier-2 容器 1070KB 破 1MB 首建 |
| `archive/docs/CHANGELOG-ARCHIVE-tier2-W951-W1000.md` | CHANGELOG-ARCHIVE.md 二级归档范围件（W951-W1000·48 段·W1518 迁入） | W1518 | 2026-12-20 | 一级归档 1527KB 破 1MB 触发（archive_tier2.py·守恒五道） |
| `archive/docs/CHANGELOG-ARCHIVE-tier2-W1001-W1151.md` | CHANGELOG-ARCHIVE.md 二级归档范围件（W1001-W1151·135 段·W1518 迁入） | W1518 | 2026-12-20 | 同上（连续第二轮迁出至一级 899KB） |

---
| `archive/scripts/batches/w10xx/_w1005_*.py`（16 件·补登记） | `scripts/_w1005_*.py` 一次性/诊断脚本 | W1006（提交 cf1f1946） | 2026-10-29 | 批次收官归档·**W1014 补登记**（W1006 入库时未追加台账组行·正是 `check_archive_health` T2 只验「段是否被提及」不核段级计数的漏检面·该行已随 W1014 上岗双向对账） |
| `archive/scripts/batches/w10xx/_w1013_*.py`（16 件·代收） | `scripts/_w1013_*.py` og-image 第二轮工作件（inventory/master/read/roster_check/derive_prepare/download/prepare/retry/retry2/sheet/stage/verify/make_spec/align_files/fix_desc 等） | W1013 主体在 2feba57c | 2026-10-29 | 脚本三档归位②·**W1014 代收**（W1013 已收官·登记 W1014 后台账 max 前移使这 16 件降为「历史批滞留」·第 42 门禁 C4 哨兵判红即本行为所补·与 W1012 并行收尾件代收先例同型） |
| `archive/scripts/batches/w10xx/`（累计 40 件 = w1001×8 + w1005×16 + w1013×16） | 同上三位号首批桶 | W1002 建 · W1006/W1014 增 | 2026-10-29 | 段级计数补正声明（原组行「8 件」为 W1002 建桶时口径·后续批次增量随上两行登记·不再回填历史行） |

---
| `archive/docs/templates/`（3 件：article-template / handoff-checklist / validation-checklist） | `docs/_templates/` 未被采用的历史模板 | W797（提交 32f37255） | 2026-10-26 | 历史模板归馆（采用率 0%）·**W1014 补登记**（该批只写 STRUCTURE.md 叙述未追加本台账行·结构树亦缺该目录） |
| `archive/docs/W批次编号对账表-ARCHIVE.md` | 对账表正本行窗滚动淘汰的历史行（W908 前） | W968（提交 08a92a7f） | 2026-10-26 | 台账窗口制拆分新容器（正本 446.6→150.3KB）·**W1014 补登记**（此前仅 `archive/docs/index.md` 生成物列出·台账无行；亦为 `check_archive_health` T1 监控对象） |
| `archive/docs/w-b-critique.md` | W735 大归档期 docs 侧评论草稿 | W735（提交 1fd372b4） | 2026-10-13 | 批次完结归档·**W1014 补登记**（W735 组行按目录登记·此单件未入目录） |

---
| `archive/scripts/batches/w7xx/`（+139 件·W1017 归档） | `scripts/output/` 历史级联清单/批次规格/一次性脚本与审图件（W701-W799 段·四处零引用扫描确认） | W1017 | 2026-10-29 | 产物目录回归「活产物单一职责」（续 W1012）：`scripts/output` 跟踪件 689→323，历史件按批号入段 |
| `archive/scripts/batches/w8xx/`（+146 件·W1017 归档） | `scripts/output/` 历史件（W800-W899 段·同上扫描口径） | W1017 | 2026-10-29 | 同上；本段含 `_w851_tokens_prelanding.css`、`_w876_*` 等一次性产物 |
| `archive/scripts/batches/w9xx/`（+75 件·W1017 归档） | `scripts/output/` 历史件（W900-W999 段·同上扫描口径） | W1017 | 2026-10-29 | 同上；本段含 3 张审图 PNG（`_w999_sheet` 3.18MB / `_w986_chap_sheet` / `_w986_family_sheet`）与 `_w9xx_serve.err` 运行日志 |
| `archive/scripts/batches/w10xx/`（+6 件·W1017 归档） | `scripts/output/` 历史件（W1000-W1015 段·同上扫描口径） | W1017 | 2026-10-29 | 同上；**保留** W1010+ 的 `_cascade_files_W*.txt` 与全部 `_w*_spec.json`（前者被 CHANGELOG 文件行引用、后者被 `backfill_changelog.py` 全量 glob） |
| `archive/scripts/batches/w7xx|w8xx|w9xx|w10xx/`（合计 +366 件·W1017） | `scripts/output/` 历史产物 | W1017 | 2026-10-29 | 段级计数声明：归档后 w7xx 240 内容件 / w8xx 192 / w9xx 302 / w10xx 46（元数据 README.md+index.md 各 +2 不计入 N 件） |
| `archive/scripts/batches/w1071/`（3 件） | W1071 交互修复第一批（站内搜索链接化 + 问浮窗生产早退 + og 残留清理）的一次性工作件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1073/`（8 件） | W1073 D-1 首屏插画深色变体批（母版批次号订正实证）的一次性脚本与审图件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1074/`（3 件） | W1074 交互修复第二+三批（回站 hub / 阅读目录页补壳 / 跳转页去 noindex）的一次性工作件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1076/`（8 件） | W1076 v4 视觉体系迁移首站 B1（根页与入口 8 页）的一次性施工脚本与探针件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1078/`（4 件） | W1078 全站硬编码颜色盘点批（B2 落地面·只读盘点）的盘点工具与取证件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1079/`（4 件） | W1079 图表色工程批·形态取证与三档方案（档 1 可执行方案推演）的一次性探针件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1080/`（5 件） | W1080 图表色工程批·档 1 假设证伪与回退的一次性取证件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1089/`（3 件） | W1089 图表色工程批·档 1 扩展批 1（口径订正与六页施工）的一次性工具与取证件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：BATCHES_SEG 改为磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/scripts/batches/w1100/`（5 件） | W1100 档 3 落层分类盘点（只读批·1412 处口径与工程次序定案）的一次性盘点脚本与取证件 | W1105 | 2026-11-02 | 存量段组行补登记（W1105 根修：段目录磁盘自动派生 ⇒ 新建段目录的必做动作只剩本行登记一处·此前硬编码枚举每批必滞后） |
| `archive/hyperframes/`（22 件·整目录迁） | `hyperframes/`（视频化架构 compositions·W206 建·最冷顶层目录：output 空·无 workflow 引用） | W1157 | 2026-11-07 | 用户令全仓文件重构分类整理批——退役顶层目录归位（TOP_DIRS 同步摘除·4 门禁脚本接线更新） |
| `archive/docs/workflows-readme-history.md` | `.github/workflows/README.md` 的 W450-W1156 CI 变更流水账单行（27KB） | W1157 | 2026-11-07 | 用户令全仓文件重构分类整理批——README 拆分：留使用说明·历史明细归档 |
| `archive/scripts/batches/w1169/`（3 件） | W1169 图表触摸交互批（5 个数据页 tooltip 改 Pointer Events·2026-11-08 归档）的一次性施工脚本 | W1218 | 2026-11-13 | 段目录组行补登记（check_archive_health T2 体检「段目录缺组行」3 项清偿） |
| `archive/scripts/batches/w1175/`（3 件） | W1175 方案 §7 核验订正批（逐条按仓内证据复算 v5 方案并清偿登记·2026-11-08 归档）的一次性核验脚本 | W1218 | 2026-11-13 | 段目录组行补登记（check_archive_health T2 体检「段目录缺组行」3 项清偿） |
| `archive/scripts/batches/w1176/`（3 件） | W1176 术语表可视化页批（V2 首批·数据管道根修与孤儿数据落地·2026-11-08 归档）的一次性施工脚本 | W1218 | 2026-11-13 | 段目录组行补登记（check_archive_health T2 体检「段目录缺组行」3 项清偿） |
| `archive/scripts/batches/w1331/`（3 件） | W1331 竖版图表专项（静态普查/双视口报告合并/T112 视觉遗留核验）的一次性脚本 | W1518 | 2026-12-20 | 段目录组行补登记（check_archive_health T2 体检「段目录缺组行」3 项清偿） |
| `archive/scripts/batches/w1332/`（2 件） | W1332 暗色对比度专项（探针 + 深底浅字令牌误用根修）的一次性脚本 | W1518 | 2026-12-20 | 段目录组行补登记（同上） |
| `archive/scripts/batches/w14xx/`（3 件） | W1413/W1415/W1422 设计一致性体检与圆角/间距令牌归并的一次性脚本 | W1518 | 2026-12-20 | 段目录组行补登记（同上） |
| `archive/scripts/batches/w15xx/`（4 件） | W1530 慢步探针与 W1533 Rust 试点剖析/归因/双轨对拍的一次性脚本 | W1536 | 2026-12-26 | 段目录组行补登记（check_archive_health T2 体检「段目录缺组行」清偿） |

---
| rchive/scripts/batches/w10xx/_w1016_pick.py（1 件·代收） | scripts/_w1016_pick.py（缺口 68 回角色谱选材一次性件） | W1017 代收 | 2026-10-29 | 并行会话遗留（随 7771c9d3 入库·自称 W1016 而本会话已占该号）；登记 W1017 后其降为历史批滞留，第 42 门禁 C4 判「被四面引用的转正候选超配额」即此件——按 W1013 代收先例入档，其产出 scripts/output/_w1016_pick.json 保留原处（对方数据不丢） |

---

## 三、引用与检索约定

- **引用归档件**：一律写新路径（`archive/docs/...` / `archive/scripts/...`）；历史文档内的旧路径按「历史件保持原文」原则不改（文档规范 §4.11）。
- **检索**：`grep -rn "关键词" archive/`（归档区同样被全仓检索覆盖）；`git log --follow -- archive/路径` 追溯归档前的变更史。
- **禁改**：归档件内容冻结（只允许本体的滚动机制——如 CHANGELOG-ARCHIVE 追加新归档段——按各文件头部契约执行）。
- **门禁关系**：`lint_links.py` 默认排除 `archive/`（冻结档·链接不校验）；`verify_delivery.py` 的 `ARCHIVE_DOCS` 组对核心归档件做行数/结构健康检查。
