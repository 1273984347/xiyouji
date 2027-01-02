# 对抗式审查派发模板（W1000 沉淀 · 触发器 scripts/check_audit_trigger.py）

> **上次校准：W1599**（W1599 审查回批：① C 项补「链尾 seal 令牌 partial 分辨」检查项——两份独立报告均把 `ci_sim_dirty_tree` 合法形态误报为疑点，证明该判据须写进清单；② 新增派发时限纪律——22 批全区间对 subagent 上下文预算过大，两轮超时（110min 终止/40min 中断）实证须收敛范围+时限指令+超时即出覆盖声明报告；③ B 项源码深读欠账登记遗留总账 L-39。校准含义见文末「模板自身的维护」；W1514 起由 `check_audit_trigger.py`
> 机器对拍：距校准 ≥20 批 WARN、≥40 批 preflight FAIL；审查批晚于校准戳亦 WARN）
>
> **何时用**：触发器 ≥20 批点名时，或重大机制落地后主动派发。派发者 = 任意会话，
> 被派发者 = subagent（general-purpose），**只读不改**——审查者不修复，修复由派发会话
> 按发现清单执行（审查与修复分离，防「自己查自己改」的宽容偏差）。
>
> **派发 prompt 生成（W1514）**：运行 `python scripts/check_audit_trigger.py --emit-prompt`
> 自动填充三个占位符——AUDIT_SCOPE（审查区间/上次审查/校准戳/在途批/规模事实）、
> BATCH_CLAIMS（上次审查以来各批声明）、CHANGED_SCOPE（声明改动文件清单）——
> 模板只保留稳定骨架，当期事实不手抄；手工派发时须替换模板正文中的占位符。
>
> **为什么是「一个」subagent**：A–G 七项存在**交叉印证**（例：B 项看到 `i/lf w/crlf`，
> 才能与 D 项的 `open(...,"w")` 串成「eol 契约背离」这条 P2；拆开则各自只看到一半）。
> 该并行的是**穷举取证**，不是判断——切分方法与派发骨架见
> parallel-evidence-template.md（W1544 archive 移出·git 历史可恢复）（W1520 迁档）。

## 派发 prompt 模板（复制后把「被审查声明」换成当期实际）

```text
你是资深审查员，对 D:\xiyouji 仓库（Windows，git-bash 环境）做一次严格对抗式审查。
只读不改——你的职责是找问题、给证据，不修复。凡声明过的事情都要对拍实况，
凡新代码都要读实现找缺陷。

## 背景（被审查对象）
{{AUDIT_SCOPE}}

{{BATCH_CLAIMS}}
（不信任上述声明，逐条对拍实况）

## 必查清单（逐项执行，给命令输出作证据）
A. 仓库完整性：git status / git log -5 / HEAD 与 origin 关系 / git ls-files --eol 全量行尾普查 /
   **跨平台文件名大小写核对**（W1228 校准新增：工具常量里的归档/数据文件名 vs `git ls-files`
   实名逐字符比对——Windows 大小写不敏感会把写错的常量掩盖成「一直正常」，Linux/CI 即死；
   实证：archive_segments.py 曾把 file-index-ARCHIVE.md 写成大写形态存活 40+ 批）
   **W1534 校准新增·单笔与推送边界**：核对台账「hash 待下批反填」是否为单笔模式正常态（W1523），
   `scripts/output/_prepush_gate_fingerprint.json` 是否覆盖当前 HEAD、ahead 是否清零（W1531），
   不把待反填误报成未提交。
B. 守恒对拍：各治理文件正本+归档合看，抽查 5 个迁移样本逐字节比对；
   **W1534 校准新增·归档滚动**：归档检索必须读 `archive/docs/CHANGELOG-ARCHIVE*.md` 全卷（含 tier2 范围卷，
   W1518 实证只读单卷会漏判）；CHANGELOG 正本下界与归档范围卷一致，`gen_archive_manifest.py --check` 通过。
C. 门禁实跑：verify_delivery --scope docs 与 --scope full、check_doc_size_budget、
   check_gov_doc_claims、check_parser_anchor_coverage、check_doc_sync、各触发器 --self-test；
   **W1534 校准新增·并行与安全面**：若声明并发/性能改造（W1526/W1530），核对 jobs=1 与默认并行的
   OK/WARN/FAIL 行序列一致；依赖安全按 `.github/workflows/dependency-audit.yml` 口径核对
   `check_dep_vulns.py --strict --json --skip-python`（high/critical 判红，low/moderate 报告；
   ignore-with-expiry 须有理由与到期条件；npm 修复禁 `--force` 跨 major 除非用户批准，W1527/W1534）。
   **W1599 校准新增·链尾 seal 令牌 partial 分辨**：看到 `scripts/output/_prepush_gate_fingerprint.json`
   为 `partial=true·partial_cause=ci_sim_dirty_tree` 且 head 落后于当前 HEAD 时，先按 W1595/W1596
   判据分辨——`ci_sim_dirty_tree` 是唯一合法 partial 成因（收官链 gate 在提交前跑·工作树必脏 ⇒
   ci_sim 自跳过，推送面由 `.githooks/pre-push` 的 `ci_sim --push-gate --fast` 补位）；guardrails/
   jscheck SKIP 属 `RECEIPT_SKIP_OK`「无可检项」；head 落后是链尾 seal 设计（令牌锚=提交前最终暂存树·
   排除自记录面）。只有「用户主动 `--skip-*` 不落令牌」「partial 与成因不一致」「成因非白名单」才是
   真缺陷。实证：W1599 两份独立报告均把该合法形态误报为 P2 疑点 ⇒ 分辨判据必须进清单，勿再误报。
D. 代码审查（读源码找缺陷·重点边界与并发）：{{CHANGED_SCOPE}}
   **W1513 校准新增**：① 生成物比较判据不得用字节相等替代语义对拍（gzip/zlib 跨平台字节差异曾让
   W1512 Linux CI 红——只比解码内容+结构，不比压缩字节）；② ignores/白名单不得吞掉子项目源码——
   实跑 `npx eslint <子项目目录> --no-ignore` 验证无现行掩盖、仅排除 node_modules/dist/generated。
   **W1534 校准新增**：双轨实现（如 `scripts/lint_links_rs` 与 Python 原实现，W1533）须有等价对拍与回退路径，
   禁止只换实现不留语义对拍；脚本去重（W1519）后公开函数集不变、薄包装与共享实现行为一致、self-test 输出逐字对拍。
E. 文档三层一致性：AGENTS 铁律与计数 / CLAUDE.md ≤60 行 / pitfalls 分节计数 / 脚注五态；
   **W1534 校准新增·治理精简口径**：六文档同步已收敛核心 2（CHANGELOG + HANDOVER，W1521），
   README/STRUCTURE/项目说明/工作流 README 版本行退役；TODOS §一 退役、在途单源落 HANDOVER；
   CHANGELOG 文件行只列 ≤8 关键手工件（W1524），全量以 spec.file_index_rows 为准。
F. 同族残留：活性文档「只进不出」症状 / 正本指针目标存在性 /
   **跳号与让号留痕核对**（W1228 校准新增：CHANGELOG 段号序列 vs 台账认领行 vs
   预约集三源合看——跳过的号必须有让号/撤销留痕行，无痕 = 占号闭环缺口；
   实证：W1213 被并入 W1214 执行但无让号行·W1200 纯空号双源皆无痕） /
   **周期义务到期日非空**（「最近执行/下次到期」列恒空 = 提醒机制空转·W1228 实证） /
   **W1534 校准新增**：退役槽/铁律编号保留碑注且不再引用（W1520-W1522）；C11 顶段 CHANGELOG 状态行
   必须为「已提交·hash 待下批反填」不得含「待提交」（W1532）；归档/退役文件不算缺失或过期。
   **W1536 校准新增·退役面残留**：退役文件/面被删后，检查仍引用它的工具与死字段（W1536 实证：
   `backfill_changelog.py` 引用已退役 file-index/已删面函数、`agents_note` 预检消费方已删、
   归档清单未随滚动刷新）——凡退役面须同步清引用或恢复薄实现，并用 CLI 冒烟单测钉住。
G. 多 Agent 并发现场：最近提交交错 / 在途改动 / index.lock；
   **W1534 校准新增**：并发 verify/mutation 场景下只读 git 命令应带 `GIT_OPTIONAL_LOCKS=0`（W1530），
   检查 index.lock/临时 worktree/截图目录是否互相污染。

## 输出要求
1. 总体判定（一句话）
2. 发现清单按严重级：P0（阻断/丢失/假绿）P1（真缺陷尽快修）P2（应修不急）P3（备注）
   ——每条带证据（文件:行号或命令输出）与建议修法
3. 声明与实况不符项单列（「声明 X·实测 Y」格式）
4. 通过项简列（一行一件）
注意：tmpe/ 为 gitignore 本地临时区不算发现；archive/ 追加式不改写是设计；
并行会话在途痕迹如实报告但不计 P 级（除非造成实际损坏）。绝对不要修改任何文件。
```

## 派发会话的收尾义务

1. 审查报告回来后 **P0/P1 立即修，P2 同批或次批修，P3 甄别留痕**（铁律 14）；
   - **P2 必须编号化登记进遗留总账**（`docs/00-导读/遗留总账.md`「一、未清偿项」区，给 L-xx + 归因）⇒ 否则该批收官时**第 31 门禁 C4-h 判红**（W1306 立）——**P2 不得只留在报告/聊天里**，否则又变成看不见的滚动队列；
2. 修复与审查登记**同一批次号**落台账，认领行**必须在状态列写事件 token「对抗审查已派发」**（主题/摘要列写不算——描述本机制的行会自伤命中）（触发器只认 token，不认泛词「对抗式审查」——W1003 起：泛词会出现在「修审查问题」这类非派发行里，按字样判定会被静默重置计数）;
3. 修复批 CHANGELOG 段带「声明与实况不符项」小节（如 W998 先例）；
4. subagent 报告原文不入库（本地件），证据行号摘进 CHANGELOG 段即可。
5. **给历史事件补 token**（W1021 实证·坑表第 118 条）：凡「以登记 token 为事实源」的周期触发器，
   首次上线时历史事件必然没打过 token ⇒ 器会立刻报「从未做过」假警。**建器与补 token 必须同批**。
6. **在途不计事件**（W1022 实证·本模板曾漏）：认领行在派发时就写「在途（…已派发）」，
   若判据只认 token 字样，**写一行在途登记即可永久压制该哨**（实测把「已 23 批」压回 0）。
   事件语义应是「完结」而非「开始」。
7. **回写模板**（本节是被 W1022 审查发现后才补的）：审查结束后自问一句——
   「本次是否产生了应回写本模板的新检查项？」有则**就地并入对应小节并全篇去重**；
   **无论有无新增都刷新头部校准戳为当前批**（无新增写复核批号即可）——W1514 起
   机器对拍 `check_audit_trigger.py`：审查批晚于校准戳会 WARN。只把教训写进 CHANGELOG
   而不回写模板，下批照旧会漏。

## 模板自身的维护

- **校准戳**：头部「上次校准：W####」。**W1514 起机器对拍**：`check_audit_trigger.py`
  解析本戳——`maxW − 校准W ≥ 20` WARN、`≥ 40` preflight FAIL；最近带 token 的审查批
  晚于校准戳（审查后未回写）亦 WARN；戳缺失/不可解析 WARN fail-closed。
  每次审查回批都刷新戳（无新增检查也写复核批号），避免「模板比项目老一代」。
- **当期事实不手抄**：派发 prompt 由 `--emit-prompt` 生成（自动读取台账/CHANGELOG/
  stats.json 填模板正文三个占位符：AUDIT_SCOPE / BATCH_CLAIMS / CHANGED_SCOPE）；
  模板正文只维护稳定通用检查项。
- **每条检查项可追溯**：新增项须标来源批次（如「W1022 补」「W1513 校准新增」），便于判断是否过期。
- **数字必须现测**：模板里写死的槽数/阈值/文件名会随批次漂移（W1534 复核实测 verify 88 段、坑表 440 条；
  旧示例 52→57 段/115→118 条已过期）。回写时**先实跑再落笔**，不要沿用上一版的数字。
- **不另立补充篇**：就地并入保持单一权威，另起「补充/后续」会造成第二事实源。

## 成本与节奏参考

- W998 首跑：subagent 约 40 分钟 / 3.9M tokens / 59 次工具调用，覆盖 A-G 全项；
- **W1599 实证·派发时限纪律**：22 批全区间（W1577–W1598·含流水线重构大量新码）对 subagent
  上下文预算过大——全区间版 110 分钟未出报告被派发会话终止；收敛版（3 批重点码+时限指令）
  约 40 分钟完成 A/D 项但 B/C 仍超时中断。**纪律**：① 派发 prompt 必须带时限指令与「超时即出
  覆盖声明报告」要求；② 区间 >10 批时按模块分组派发或明确「B 项只审声明改动最重的 N 个文件」；
  ③ 未覆盖项必须登记遗留总账（L-39 先例），禁以「跑过」当「审过」；
- 20 批阈值下约每周触发一次（按当前并行节奏）；重大机制落地后可主动提前派发。
