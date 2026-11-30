# W 批次编号对账表（并发会话对账唯一依据 · W648 起回填·W663 起强制）

> **表头规则（四句）**：① 并发会话动工前先在本表登记认领 W#，**不另起编号**；② **不改他方行**——只追加或更新本会话认领的行；③ 争议以 git 历史为唯一事实源判定并回写；④ **touches 冲突声明（W739 起）**：认领时在 touches 列登记本批计划**手工修改**的共享文件（级联面由 batch_cascade 单写路径 + safe_commit pathspec 互斥保护·不列；对账表追加认领行属 append 安全操作·不列；但改本表表头/规则/历史行等**结构性**修改必须列）；动工前跑 `python scripts/preflight_check.py --touches <逗号分隔清单>` 与在途批次 touches 取交集——非空即拒绝并行（等对方收官）；历史行 touches 留空（空集不参与判定）。
> **与 CHANGELOG 的关系**：CHANGELOG 版段仍是批次内容登记的权威（四件套），本表只管**并发认领与对账**（W#↔commit 对照、递延状态可见化），两层不互相替代。
> **取号规则**：下一自由号 = 本表 max(W#)+1（CHANGELOG 维护契约④「Grep 现役段 max+1」在版段递延时可能滞后于已认领号——以本表为准，W659/W660 撞号险情即此产生）。
> **生成来源**：人工撰写（Agent 起草）。**生成模型**：GLM（本地 Agent 会话 2026-10-05）。**生成日期**：2026-10-05。**核验状态**：已核验（各行 hash 经 `git log` 实证回查，取证 HEAD = e5853c7）。

> **【停用块·W737 碑化】原「现势：下一自由号」快照块**最后维护于 W720（值 W721·已严重陈旧），曾致 W736 preflight「双现势源冲突」修复（parse_ledger 改为表格 max+1 权威 + 末条 bullet 交叉核验）。该块自 W737 起停止维护并碑化——**取号唯一依据 = 本表 max(W#)+1**；人类读者勿再引用本块取值。

| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches |
|----|------|------------|---------------|------|---------|---------|


- **W894**：已让给并行 **W895 批**（BL-33 收敛批·`58608c28` 先落地）——本会话的「门禁实算口径改造」批按**「先落地者保留」**让号，改用 **W896** 继续（台账主表 W896 行·CHANGELOG 顶段 W896）。让号依据：W895 的 CHANGELOG 段与六面版本行已先落入 HEAD（`85fd8266` 收官回填），本会话若沿用 W894 将造成版段倒序破坏与号序冲突。


## 递延批豁免登记（D2 裁决：对账表登记即可过 doc-sync 提交-版段对账）

- **W1130 / W1131 / W1132 / W1133**：统筹会话分配的并发在途批（治理收尾 / 口径补登 / 范围兜底 / 动效守卫）——本批 W1134 落段时按号序由各批自行回写，本号登记为**版段递延豁免**（登记即豁免·不占号）。

- **W875**：设计迁移 B11——版段递延登记豁免（顶段 W874·spec 入库，待补段批按号序回写 W875）。 ~~已由 W876 收尾批回写（_w876_backfill_w875.py 单段补数）~~

- **W877**：计划方案未落地项核查批——~~版段递延登记豁免（已由 W883 补段批按号序回写 W877-W882 六段）~~（CHANGELOG 顶段停在 W874·W875/W876 两批在递延链上·`batch_cascade` 断言「批次号应为 W875」不成立；spec 已入库 `scripts/output/_w877_spec.json`，待补段批按号序回写 W875 至 W877 三段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。

- **W873**：设计迁移 B10——版段递延登记豁免（顶段 W864·W865-W872 亦递延·spec 入库，待补段批按号序回写 W865-W873 九段）。 ~~已由 W874 补段批回写~~

- **W872**：设计迁移 B9——版段递延登记豁免（顶段 W864·W865-W871 亦递延·spec 入库，待补段批按号序回写 W865-W872）。 ~~已由 W874 补段批回写~~

- **W871**：设计迁移 B8——版段递延登记豁免（顶段 W864·W865-W870 亦递延·spec 入库，待补段批按号序回写 W865-W871）。 ~~已由 W874 补段批回写~~

- **W870**：设计迁移 B7——版段递延登记豁免（顶段 W864·W865-W869 亦递延·spec 入库，待补段批按号序回写 W865-W870）。 ~~已由 W874 补段批回写~~

- **W869**：设计迁移 B6——版段递延登记豁免（顶段 W864·W865-W868 亦递延·spec 入库，待补段批按号序回写 W865-W869）。 ~~已由 W874 补段批回写~~

- **W868**：设计迁移 B5——版段递延登记豁免（顶段 W864·W865-W867 亦递延·spec 入库，待补段批按号序回写 W865-W868）。 ~~已由 W874 补段批回写~~

- **W867**：设计迁移 B4 妖怪与神力 10 页——**版段递延登记豁免**（CHANGELOG 顶段 W864·W865/W866 亦在递延链上·batch_cascade 断言「批次号应为 W865」不成立；spec 已入库 `scripts/output/_w867_spec.json`，待补段批按号序回写 W865-W867 三段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。 ~~已由 W874 补段批回写~~

- **W866**：设计迁移 B3 人物主线 9 页——**版段递延登记豁免**（CHANGELOG 顶段 W864·W865 亦为递延批「不落段·spec 已入库供 backfill_changelog.py 按号序补段」·batch_cascade 断言「批次号应为 W865」不成立；按 W852-W862 先例递延，spec 已入库 `scripts/output/_w866_spec.json`，待补段批按号序回写 W865 与 W866 两段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。 ~~已由 W874 补段批回写~~

- **W862**：设计迁移 B1 根页与入口 8 页——**版段递延登记豁免**（CHANGELOG 顶段 W851·W852 至 W861 十批的版段均在递延链上·batch_cascade 断言「批次号应为 W852」不成立；按 W833-W840 先例递延，spec 已入库 `scripts/output/_w862_spec.json`，待补段批按号序一并回写 W852 至 W862 各段与双索引）。~~**已由 W863 补段批回写完毕**~~（CHANGELOG 149→160 段·顶段推进到 W862·本豁免条目转历史记录）。doc-sync 对本号凭本行登记豁免照常有效。

- **W659 / W660**：~~提交先于版段~~ → **已按 D1 以合并段 v2.3.259（2026-10-05，W663 领衔）补录登记**；doc-sync 对这两号凭本行登记豁免照常有效。
- 后续任何「chore/追加批递延版段」沿用同一通道：**先在本表登记，再提交**——登记即豁免，未登记的 W 号在 doc-sync 中按失配点名。
- **W697**：现势下一自由号（w696 收官提交信息预留引用·2026-10-10）——**预留登记豁免**，动工时按取号规则正式认领。
- **W703**：现势下一自由号（1d4a1f49 w701 收官提交信息预留引用·2026-10-11·W702 收官 chore 同款引用）——**预留登记豁免**，动工时按取号规则正式认领。
- **W705**：现势下一自由号（8f173545 w704 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W707**：现势下一自由号（b8c63129 w706 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W708**：现势下一自由号（c907834d w707 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W709**：现势下一自由号（5d9cf6c9 w708 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W710**：现势下一自由号（6f527828 w709 收官提交信息预留引用·2026-10-11·**本批流程遗漏教训=收官 chore 前必须为现势引用号加豁免 bullet**）——**预留登记豁免**，动工时按取号规则正式认领。
- **W711**：现势下一自由号（0a1d966f w710 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W712**：现势下一自由号（8e0ab952 w711 收官提交信息预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W713**：现势下一自由号（710b2176 w712 收官提交信息预留引用·2026-10-11·**同族第六犯——收官 chore 前为现势引用号加豁免应入 checklist**）——**预留登记豁免**，动工时按取号规则正式认领。
- **W714**：现势下一自由号（cdfb6909 w713 对账表现势行预留引用·2026-10-11）——**预留登记豁免**，动工时按取号规则正式认领。
- **W715**：现势下一自由号（113fbaab w714 收官提交信息预留引用·2026-10-11·**checklist 化后第二例例行登记**）——**预留登记豁免**，动工时按取号规则正式认领。
- **W716**：现势下一自由号（eded63b4 w715 收官提交信息预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W717**：现势下一自由号（af1246f5 w716 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W718**：现势下一自由号（e28d395d w717 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W719**：现势下一自由号（33222bbc w718 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W720**：现势下一自由号（18852a0c w719 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W721**：现势下一自由号（本次 w720 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W722**：现势下一自由号（270851a6 w721 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W723**：现势下一自由号（04308884 w722 对账表现势行预留引用·2026-10-12·checklist 例行）——**预留登记豁免**，动工时按取号规则正式认领。
- **W736**：现势下一自由号（358fa02a w735 收官级联后 checklist 例行·2026-10-13）——**预留登记豁免**，动工时按取号规则正式认领。
- **W738**：现势下一自由号（ac78b3a0 w737 收官级联后 checklist 例行·2026-10-14）——**预留登记豁免**，动工时按取号规则正式认领。
- **W739**：现势下一自由号（52ead5c8 w738 收官级联后 checklist 例行·2026-10-14）——**预留登记豁免**，动工时按取号规则正式认领。
- **W740**：现势下一自由号（65cdf7a0 w739 收官级联后 checklist 例行·2026-10-14）——**预留登记豁免**，动工时按取号规则正式认领。
- **W741**：现势下一自由号（bf21f578 w740 收官级联后 checklist 例行·2026-10-14）——**预留登记豁免**，动工时按取号规则正式认领。
- **W742**：现势下一自由号（ad74af86 w741 收官级联后 checklist 例行·2026-10-14）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W742 批）。
- **W743**：现势下一自由号（e13b121e w742 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领。
- **W744**：现势下一自由号（fd7359a4 w743 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W744 批）。
- **W745**：现势下一自由号（bb0bc7d5 w744 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W745 批）。
- **W746**：现势下一自由号（5d4a94ae w745 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W746 批）。
- **W747**：现势下一自由号（2182b9b6 w746 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W747 文档沉淀批·原排序加权批作废）。
- **W748**：现势下一自由号（d514e113 w747 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：第 40 篇复盘入库批·原路由版改写候选顺延）。
- **W749**：现势下一自由号（e20ec15f w748 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领（已消费：ML 坑族防守补登批）。
- **W750**：现势下一自由号（23ef852a w749 收官级联后 checklist 例行·2026-10-15）——**预留登记豁免**，动工时按取号规则正式认领。
- **W691**：下一自由号被 W690 收官级联提交文本（4643950「现势 W691」）提前引用——C4 豁免登记（2026-10-09 补记）；本号仍为自由号，认领时正常占用。
- **W750 / W751-W753**：W750 经前置实验证伪作废且**未产生提交**（编号不作数·见本表 W750 行）；W751-W753 三批于 2026-10-15 同会话并行收官（W751 根级工具链防护 / W752 Agent 安全加固 / W753 可视化数据断言），三批的**门禁面统一由 W751 单写**（并行批同面串行纪律·preflight 交集项即此），故 batch_cascade 编号锚点无法表达 W750 跳号，级联按 pitfalls「手工级联（跳号批）」先例执行并自建 `scripts/output/_cascade_files_W751.txt` 清单。**W754 补记**：该批遗留的三处结构缺陷（CHANGELOG W751 段头重复 / W736 段 NUL 字节污染 2 处 / W752-W753 段缺失）已由 W754 批修复并补登记（详见 CHANGELOG W754 段 T5）。
- **W755**：现势下一自由号（b8ce6ab1 w754 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：方法论深度篇扩建与治理口径统一批·390142fa）。
- **W756**：现势下一自由号（390142fa w755 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：人名用字语料纯度批·729e123b）。
- **W757**：现势下一自由号（729e123b w756 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领。
- **W758**：现势下一自由号（W757 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领。
- **W761**：现势下一自由号（c310b03b W760 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W761 工具链可维护性重构批·6d689244）。
- **W762**：现势下一自由号（6d689244 W761 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W762 W761 重构报告晋升批·2dd9c8a0）。
- **W763**：现势下一自由号（2dd9c8a0 W762 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W763 照录区字级篡改全量修复批·089bcd46）。
- **W764**：现势下一自由号（089bcd46 W763 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W764 命令白名单 pager 逃逸修复批·16264e20）。
- **W765**：现势下一自由号（16264e20 W764 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W765 a11y 辅助族注释统一与解析规则拆分批·2afdb995）。
- **W766**：现势下一自由号（2afdb995 W765 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W766 C 类引文静默删改修复批·44462938）。
- **W767**：现势下一自由号（44462938 W766 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W767 数据漂移门禁深比对批·356b81f3）。
- **W768**：现势下一自由号（356b81f3 W767 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W768 英文站校验接线批·deb95072）。
- **W769**：现势下一自由号（deb95072 W768 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W769 动效时长归一与口径说明修正批·a0c6c24b）。
- **W770**：现势下一自由号（a0c6c24b W769 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W770 引文豁免口径修正与数据链路对齐批·9e23b09c）。
- **W771**：现势下一自由号（9e23b09c W770 收官级联后 checklist 例行·2026-10-16）——**预留登记豁免**，动工时按取号规则正式认领。
- **W773**：现势下一自由号（46e50bd7 W772 计划入库纯文档批后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W760**：现势下一自由号（**并行会话在途占用**——全量对抗审查报告-2026-10-16.md 未跟踪态 + docs/11-方案报告/README.md 修改态·git status 实证·2026-10-16）——**预留登记豁免**（防 W761 误占撞号），动工时按取号规则正式认领。
- **W341 / W392（W760 F-9·A 类有提交未立段）**：两号工作量真实发生但**未立 CHANGELOG 段**——W341 = `906eb6a8` 死链巡检修复（早批未立段·另见 `archive/scripts/fix_links_w341.py` 命名承袭）、W392 = `32b8f225` 内容导读层建 `site/guide.html` + 修首页死链（提交信息完整·段缺失）。两号**不是作废**：补齐立段属归档内容补写（涉 archive/ 禁改面·须用户批准），本批只登记去向不补段；如后续要补段，按「新批次引用旧号」先例走递延通道而非回改历史。**结论**：区间内「缺号」≠「作废」——多数是**未立段的历史工作**，W 号单调递增性不受影响。
- **W466-W474 家族 / W480-W482（W760 F-9·B/C 两类）**：B 类 6 号（W466/W470/W472/W473/W474）系 2026-08-18 量化路线图预排，计划档处置列明文「❌ 未执行/重排新号」或「被 W493 替代」→ **预排未消耗**；同家族 W467-W469 连续预排同此。C 类 3 号（W480/W481/W482）系 phase-e 计划 E4/E5/E6 预排，计划档执行表（L258-260）自证实际由 **W491/W492/W493** 落地且已立段 → **预排未消耗、实际由新号承接**。**结论**：计划档预排号不构成对账义务；后续计划档立号时按 W750 先例（作废即登记）同步处置即可。
- **W774**：现势下一自由号（1e2b2eca W773 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W775**：现势下一自由号（b35480f9 W774 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W776**：现势下一自由号（1557b9f3 W775 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W777**：现势下一自由号（8d7d1995 W776 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W778**：现势下一自由号（06b09489 W777 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W779**：现势下一自由号（97082f7b W778 收官级联后 checklist 例行·2026-10-17）——**预留登记豁免**，动工时按取号规则正式认领。
- **W780**：现势下一自由号（91146369 W779 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W781**：现势下一自由号（7bc70917 W780 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W782**：现势下一自由号（18c74bef W781 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W783**：现势下一自由号（2b547dc4 W782 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W784**：现势下一自由号（6fe979aa W783 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W785**：现势下一自由号（bcb43c0b W784 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W786**：现势下一自由号（0ff0e5af W785 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W787**：现势下一自由号（ec469e0e W786 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领。
- **W788**：现势下一自由号（ad57c40a W787 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W788 JS 门禁死代码清理批）。
- **W789**：现势下一自由号（91ab3ca3 W788 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W789 外部门禁重构提案对盘登记批）。
- **W790**：现势下一自由号（e95036ff W789 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W790 外部评审第三轮回应登记批）。
- **W791**：现势下一自由号（4138cbdc W790 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W791 agent-web 攻击面负向测试批）。
- **W792**：现势下一自由号（bd56e35c W791 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W792 全仓待办计划状态核查批）。
- **W793**：现势下一自由号（4e52216e W792 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W793 PD-3 走查与 BL-31 退休批）。
- **W794**：现势下一自由号（92349505 W793 收官级联后 checklist 例行·2026-10-18）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W794 PD-3 裁决落地批）。
- **W795**：现势下一自由号（114d153c W794 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W795 第 42 篇复盘报告入库批）。
- **W796**：现势下一自由号（0efb5909 W795 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W796 提示词库整理入库批）。
- **W797**：现势下一自由号（694c1520 W796 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W797 历史模板归档批）。
- **W798**：现势下一自由号（0a1e4af8 W797 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W798 对拍模板转正批）。
- **W799**：现势下一自由号（54defcff W798 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W799 截图桶 TTL 收紧批）。
- **W800**：现势下一自由号（8eeb3b05 W799 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W800 第四轮外部评审回应批）。
- **W801**：现势下一自由号（7d360b9b W800 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W801 character_nlp 行为保持重构批）。
- **W802**：现势下一自由号（17f13756 W801 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W802 character_nlp 行为保持重构·二批）。
- **W803**：现势下一自由号（451c07bf W802 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W803 工具链行为保持重构批·收官 4c8b37fe）。
- **W804**：现势下一自由号（W803 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W804 桌面版三平台安装包与自动更新批·收官 29cf3f71）。

- **W805**：现势下一自由号（29cf3f71 W804 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W805 跨平台测试守卫热修批·收官 cf79c883）。
- **W806**：现势下一自由号（cf79c883 W805 收官级联后 checklist 例行·2026-10-19）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W806 GoatCounter 统计链彻底退役批·收官 0ef0e9b2）。
- **W807**：现势下一自由号（0ef0e9b2 W806 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W807 站内搜索索引刷新批·收官 c6ef4ce8）。
- **W808**：现势下一自由号（c6ef4ce8 W807 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W808 Web Agent 全栈加固批·收官 ff1a3181）。
- **W809**：现势下一自由号（ff1a3181 W808 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W809 站内搜索索引新鲜度门禁挂载批·收官 ff1a3181·实现随 W808 提交落库）。
- **W810**：现势下一自由号（ff1a3181 W809 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W810 站内搜索死代码清理批·收官 deb99b19）。
- **W811**：现势下一自由号（deb99b19 W810 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W811 CI 断链修复批·收官 9c9470f3）。
- **W812**：现势下一自由号（W811 撞号让出后顺延·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W812 去旧厂商 Agent 工具品牌化批·收官 569e601e）。
- **W813**：现势下一自由号（9c9470f3 W811 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W813 review 修复批·收官 61b2e36e）。
- **W816**：现势下一自由号（W815 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W816 门禁判据可信化批·收官 5173fe30）。
- **W817**：现势下一自由号（W816 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W817 agent-web 工具层边界加固批·收官 2c0acf1e）。
- **W818**：现势下一自由号（W817 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（并行会话认领·静态站与可视化页前端框架化选型评估批·本会话不争）。
- **W819**：现势下一自由号（W818 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W819 界面视觉重设计方向批·收官 d9cbf8de）。
- **W820**：现势下一自由号（W819 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（W820 由「数据库表设计审查」并行会话认领 · W821 由「系统架构方案」并行会话认领 · **实际下一自由号 W822** · 本会话不争）。（已消费：W820 干扰治理日志补登与机制自身缺陷修复批·收官 9898dffc）
- **W822**：现势下一自由号（W820 收官级联后 checklist 例行·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（已消费：W822 §8 干扰日志机器触发点批·并行会话认领·进行中）。
- **W824**：现势下一自由号（W823 认领后 max+1·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（W824 由「站内阅读入口打通」本会话认领·**两度让号后归位**：W825 归「agent-web SSE 修复」会话（18:45-18:46 先落地）、W826 归「界面视觉重设计细化批」（18:57:59 让出 W824）·方案件已落库·施工待下一轮）。
- **W825**：现势下一自由号（W824 认领后 max+1·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（W825 由「agent-web SSE 修复」会话认领·其 `sseStream.ts`/`useChat.ts` W825 标记 18:45-18:46 先落地·本会话不争）。
- **W826**：现势下一自由号（W825 认领后 max+1·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（W826 由「界面视觉重设计细化规格批」认领·18:57:59 由 W824 改名让出）。
- **W827**：现势下一自由号（W826 收官级联后 max+1·2026-10-20）——**预留登记豁免**，动工时按取号规则正式认领（在途占用：W824 站内阅读入口打通批 · W825 agent-web SSE 修复批 —— 号段链 W822→W823→W824→W825→W826→W827 已闭合无空号；我方 W826 的 CHANGELOG 段待顶段推进到 W825 后以 chore 追加批补写（batch_cascade 顶段序约束）· 本会话不争）（已消费：W823 数据库表设计审查批·收官 12ffc178 · W825 agent-web SSE 修复批·收官 719054bd · W825 段已由 batch_cascade 落库·顶段现为 W825）（W827 由「站内阅读入口打通」本会话预留为**入口打通施工批**——W824 段已落库成历史段禁改·施工按「顶段+1」另起 W827·待用户批准开工时正式认领；W828 预留为阅读页体验封装候选）。
- **W843**：现势下一自由号（W842 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（号序链已在 W842 恢复为「顶段+1」正常级联，W828/W829 的历史空号不再阻塞级联；W830-W841 十二批版段已由 W842 补段回填、台账列翻「已立段」）。
- **W845**：现势下一自由号（W844 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W843 已收官 `6ee3e160`：pitfalls 第 48/49 条 + 计数校准；W844 已收官 `3da00d28`：系统架构批四项。**待裁决/待批清单**：① Q5「dense 是否升为可选档」——已登记为架构方案开放项，等判断；② W829 阅读页体验封装——须先量化 622 页重建 diff（阈值 2000 行）再谈论；③ 性能门禁挂槽——`verify_delivery.py` 属管控件，须另批审批；④ W830 行所记 B1/B2 待办**已由 W834 关闭**（`_run_simple_gate` 与 a11y 段均改 fail-closed，12 例负样本回归在册），此行不再挂起。）
- **W846**：现势下一自由号（W845 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W845 已收官 `647dd4cb`：阅读页重建量化 262 行 / 51 文件，AC-21 达标、AC-25 生成侧已证。**W829 现已是「可开工」状态**（前置门槛已过），但仍须用户明示批准——它要动 622 页产物与生成器，并会顺带把那 51 页滞后的正文拉回与源一致。剩余待裁决项不变：Q5 dense 是否升可选档、性能门禁挂槽须另批。）
- **W847**：现势下一自由号（W846 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W846 已收官 `31de4cd9`：正文回灌 51 页 / 262 行。W847 = 阅读页体验封装本体（折叠 / 进度书签字号 / 每页反馈 / 幂等复验），用户已批「开工全部做完」；完成后 Q5 仍待裁决。）
- **W849**：现势下一自由号（W848 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W848 已收官 `e9a4cf56`：Q5 裁决落档——dense 升为显式可选档、默认仍 off，落点是 `scripts/rag/README.md` 裁决段 + 档位表口径标注 + 架构方案 §12.2/§7.1 回填。W847 提的「Q5 仍待裁决」到此清零。**待批项只剩「性能门禁挂槽」**（`verify_delivery.py` 属管控件，须另批明示批准）；Q2 仍等连续 10 批实测样本。）
- **W850**：现势下一自由号（W849 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W849 已收官 `c1a785d5`：第 47 槽「性能影子」挂上，perf.yml 五页 × 六项静态成本代理按批入库；**影子模式不判红、不设阈值**，攒满 10 批后单独裁决阈值（3D 页单独分档）。W848 记的「待批项只剩性能门禁挂槽」到此清零。**当前唯一挂起项 = Q2**（OBS-10–14 何时升硬门槛，需连续 10 批实测样本）；另：性能影子样本每批收官时跑一次 `--record` 入库。）
- **W848**：现势下一自由号（W847 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W847 已收官 `bb6b1f7f`：阅读页体验封装四项。W848 = Q5 裁决落档（dense 升为可选档·默认仍 off）；剩下的待批项只有「性能门禁挂槽」须另批。）
- **W851**：现势下一自由号（W850 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W850 已收官 `310e6010`：Q2 取数基建落地——`scripts/obs_sample.py` 把「等连续 10 批样本」从空转口号变成按批采集机制，三条指标分别计数、`--status` 看进度；**Q2 从「无数据可裁」进入「样本积累期」**（OBS-10 1/10·OBS-11 1/10·OBS-14 0/10）。首笔样本即证伪「今天可升硬门槛」：OBS-10 现役 9/857 页超 200 KB（最大 `en/relationships.html` 403,323 B）；OBS-11 五页中位 108 至 272 ms 远低于 1.5 s SLO。实测还照出一个洞：单次 LCP 同机相差十倍（116 与 1140 ms）→ 改每页 3 次取中位数、原始值入 `runs_ms`。**每批收尾两连采**：`obs_sample.py --record`（要 LCP 加 `--lcp`）+ `check_perf_shadow.py --record`。另顺修门禁槽数字面量存量漂移 24 处（46/45 → 47）。)
- **W852**：现势下一自由号（W851 认领后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（**已消费：W852** 站点 Hero 素材图成套批·收官 `5d0507de`·6 张 16:9 水墨淡彩 Hero 图·风格锚点逐字复用六次保证成套一致·CHANGELOG 版段递延待补；**W851 仍在其位在途**，其收官轮换时若见本行已被消费，勿再新开 W852 段。）
- **W853**：现势下一自由号（W852 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（**已消费：W853** 卡片封面素材图成套批·收官 `9ac3413d`·十二张 1:1 方图封面（1200×1200·精确 1:1）落盘 `site/static/images/`——锚点逐字复用 W852（仅构图几何改方幅）、底部净空带 299 至 617 px、严格朱砂 0.00% 至 1.03%、零文字零水印零落款；**CHANGELOG 版段递延**，W852 与 W853 两段待号序链恢复后由补段批按号序一并回写十面与双索引；**W854 为并行「界面布局审计批」在途**，其收官时若见现势已轮换至 W855 勿重复开段。）
- **W855**：现势下一自由号（W853 收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W853 已收官 `9ac3413d`：卡片封面素材图成套批·十二张 1:1 方图封面落盘 `site/static/images/`（底部净空带 299 至 617 px 供卡片标题叠字·严格朱砂 0.00% 至 1.03%·零文字零水印零落款）；**W854 为并行「界面布局审计批」在途**·本行按 max+1 轮换；若 W854 批收官时另写 W855 行，二者保留其一即可。**号序链恢复路径**（下一批执行）：① `python scripts/backfill_changelog.py --apply`（按号序补 W852 与 W853 两段 + file-index 双索引段）② `python scripts/backfill_changelog.py --apply --refresh-current`（以顶段 spec 把当前态各面刷到 W853）③ 之后 batch_cascade 恢复「顶段+1」正常级联。）
- **W1000**：非批次号里程碑引用豁免登记（W969 提交主题提及 W1000 号位迁移目标·D2 预留豁免不占号·C4 放行；W1000 号位迁移批=其前的 W969 施工）
- **W859**：现势下一自由号（W858 方案件批收官后 max+1·2026-10-21）——**预留登记豁免**，动工时按取号规则正式认领（W858 = 站点交互流程审查报告批·已交付《T07 任务计划执行与经验沉淀报告-2026-10-21.md》·**本号即 W859 施工批预留**：修 P-01 渡口页脚本回填（源 `dd52dd83`）+ P-03 导航抽屉分视口 + P-04 SW 预缓存清单 + P-05 检索注入失败可见化 + 新增交互绑定预防门禁·**待用户开工授权**；框架号 T-06 已让给并行 W857 批·其 spec 明写「补齐属后续 T-06 批」·2026-10-21 23:50 先落地·按「先落地者保留」让号）。**号序链恢复路径**（下一批执行）：① `python scripts/backfill_changelog.py --apply`（按号序补 W852 至 W857 六段 + file-index 双索引段）② `python scripts/backfill_changelog.py --apply --refresh-current`（以顶段 spec 把当前态各面刷到 W857）③ 之后 batch_cascade 恢复「顶段+1」正常级联。）
- **W828**：**已让给「系统架构方案批」**（备份与保留期 + 评测集扩充 + OBS-14 埋点等四项·用户已批「可以」·该批为 W827 之后的下一个实际施工方）——原我方「阅读页体验封装候选」预留号让出；**本行保留在递延登记集合内**（我方 commit 811e6c18 标题含 W828·C4 判据要求该号仍在登记集合）·我方候选顺延 **W829**。
- **W829**：阅读页体验封装候选（我方·入口打通施工批 W827 之后的第二个实际施工方·**尚未获批**·须先量化 622 页重建 diff·阈值 2000 行）——**预留登记豁免**，动工时按取号规则正式认领（须先在主表登记认领行再施工）；若 W828 收官时该候选仍未获批，我方主动让出并同步更新本行与计划文档。（**W830 实证注**：W829 已被并行会话**在途占用**——工作树 4 文件 `xiyouji-agent-web/server/{db.ts,chat.ts,routes.ts}` 与 `e2e/chat.e2e.mjs` 注释带 W829 标记（错误回显加固 + E2E 临时库隔离）且对账表无认领行；按「先落地者保留」判例视为已占，本候选预留事实失效·T04 会话应顺延改号并在开工前补认领行）
- **W830**：本批「计划方案三性审查 + 快照漂移门禁修复」认领（见主表 W830 行）——取号说明：max(W#)=W826 的下一自由号 W827/W828/W829 均已名花有主（W827=站内阅读入口打通施工预留·W828=系统架构方案批〔用户已批「可以」〕·W829=并行会话在途占用〔见上注〕），按顺延规则取 W830；现势 bullet 仍指 W827（其预留未动·由 T04 会话在获批开工时正式认领）。**B1/B2 待办登记（须用户单独批准）**：`scripts/verify_delivery.py` 的 `_run_simple_gate` fail-open（子进程异常→warn·18/33 委托段崩溃即降级 WARN·整轮仍「核心全部通过」+ exit 0·:634-652 实证）与 a11y 段 JSON 解析 fail-open 仍开放——T03 D-01 原定「另起 W817 待授权」，但 W817 已被 agent-web 加固批占用致两项悬空；**修复批号须用户明示（W830 之后）**；修复前「全量 0 FAIL」结论对子进程崩溃类故障不具备背书力。
- **W860**：现势下一自由号（W859 收官后 max+1·2026-10-22）——**预留登记豁免**，动工时按取号规则正式认领
- **W862**：现势下一自由号（W861 收官后 max+1·2026-10-22）——**预留登记豁免**，动工时按取号规则正式认领
## 登记 ASCII 纪律

- 追加行用表格行追加，禁改历史行（豁免状态翻转属「本会话自己的行」允许更新状态列）；
- hash 一律 `git log --oneline` 实证后转录，禁凭记忆；
- W# 三位数零填充（W001 形态），禁止 W663.1 式私生子编号（拆批走 W664 顺延）；W1000 起自然升位为四位（解析器已迁 3-4 位形态·W969）。
- 早期行已迁 archive/docs/W批次编号对账表-ARCHIVE.md（W968 窗口制拆分·正本保留最新 60 行·号占用留痕以正本+归档合看为准）





| W1310 | 绢本系列 8 张源件入仓（5472×3072 JPEG·与仓内同名件画面不同·像素级证实）·对抗审查已派发 | 41294e71c | —（待回填） | 已收官（W1310 登记滞后已订正·hash 41294e71c·CI 6/6 全绿） | mavis | — | 本会话（W1310） | assets/promo/silk-hero-src/（8 件源件 + SOURCE.md + 目录件 2 件）, docs/00-导读/W批次编号对账表.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T139-任务计划执行与经验沉淀报告-2026-11-24.md, scripts/output/_w1310_spec.json |
| W1311 | 历史行状态列订正（W1299/W1300/W1305/W1307/W1309/W1310 六行）+ 复盘批（T140·距上篇复盘 3 天触发） | 22885b0c71f49a6d34b1398e2b0e2ff947421f1e | —（待回填） | 已收官（W1311 六行状态订正 + T140 复盘批·hash 22885b0c7·W1312 收官链回填） | mavis | — | 本会话（W1311） | docs/00-导读/W批次编号对账表.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T140-任务计划执行与经验沉淀报告-2026-11-24.md, scripts/output/_w1311_spec.json |
| W1312 | EN cave-estate 嵌入回退数据归一化治本（file:// 下 22 个 text y=NaN 清零）+ 第 43 槽 EN 基线收紧 1 行 + verify_delivery 判据单测 18 例 | 3f06a7ea2a54c8465adb5b490f954bf6b2340cfb | —（待回填） | 已收官（EN 嵌入回退归一化 + EN 基线收紧 1 行 + 判据单测 18 例·全量门禁核心全过 + pytest 1873 passed·三批合并推送 ⇒ hash 待下一批按合并承载 commit 回填） | mavis | — | 本会话（W1312） | .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, pytest.ini, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1312.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1312_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-values-baseline-en.txt, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/en/cave-estate.html, site/index.html, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_verify_scope_fallback.py |
| W1313 | CSP 面占位符语法治本（connect-src 非法源清零·改用合法保留域占位源 https://xij-service-base.invalid·文本位保持原占位符·注入器双形态替换·第 43 槽 dukou 冻结项清零） | —（待回填） | —（待回填） | 已收官（CSP 面占位符语法治本 + 注入器双形态替换 + 第 43 槽 dukou 冻结项清零·第 43 槽 228 页 0 FAIL / 冻结 0 · 第 70/71 槽违规 0 · 三批合并推送 ⇒ hash 待下一批按合并承载 commit 回填） | mavis | — | 本会话（W1313） | scripts/check_no_hardcoded_endpoint.py, scripts/generate_csp.py, scripts/inject_service_endpoint.py, site/dukou-engine.html, site/en/dukou-engine.html, site/dashboard.html, site/index.html, site/_headers, tests/unit/test_check_no_hardcoded_endpoint.py, docs/agent/gates.md, scripts/output/chart-values-baseline-en.txt, CHANGELOG.md, HANDOVER.md, docs/00-导读/W批次编号对账表.md, scripts/output/_w1313_spec.json |
| W1314 | 交接文档结构断言判据校正（尾链改取「最后更新」行 + 四段骨架替代已退役的九段旧判据·两条存量假阳性清零） | 3f06a7ea2a54c8465adb5b490f954bf6b2340cfb | —（待回填） | 已收官（交接文档断言判据校正 + 两条存量假阳性清零·收官链写后自检全部通过·单测 7 例先红后绿·三批合并推送 ⇒ hash 待下一批按合并承载 commit 回填） | mavis | — | 本会话（W1314） | scripts/batch_cascade.py, tests/unit/test_w1314_handover_audit.py, CHANGELOG.md, HANDOVER.md, docs/00-导读/W批次编号对账表.md, scripts/output/_w1314_spec.json |
| W1315 | 门禁链共享知识下沉（常量链 MAX_DOC_BYTES/LEDGER_WINDOW/check_footnote_shape + 账本链 ROOT/LEDGER/ARCHIVE_LEDGER/parse_ledger 双下沉 utils/gate_common·8 模块依赖环清零 + 262144 兜底字面量清除） | 64a598b23 | W1315（2026-11-24） | 已收官（SCC 8→0 + 巨函数降至 ≤44 行 + 空体测试转真断言·hash 64a598b23 合并承载·全量门禁核心全过） | mavis | — | 本会话（W1315） | .github/workflows/README.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, scripts/batch_cascade.py, scripts/batch_closeout.py, scripts/check_audit_trigger.py, scripts/check_backlog_review.py, scripts/check_doc_size_budget.py, scripts/check_doc_sync.py, scripts/check_pitfalls_split.py, scripts/preflight_check.py, scripts/output/file-index.md, scripts/utils/gate_common.py, site/rss.xml, tests/test_narratology_data.py |
| W1316 | 站内搜索语料单源化（内嵌 chapters 第三副本清零·以 dataset/text-search.json 重建 100 回·新增 sync_search_corpus.py 生成器 + --check 干跑 + 单测 5 例） | 64a598b23 | W1316（2026-11-25） | 已收官（生成器落地 + 92 回字级修正 + 全量 1638 passed·hash 64a598b23 合并承载·核心门禁全过） | mavis | — | 本会话（W1316） | .github/workflows/README.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, pyproject.toml, pytest.ini, scripts/check_script_coverage.py, scripts/ci_sim.py, scripts/INDEX.md, scripts/output/_w1205_capacity_audit.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, scripts/output/_vermilion_solid_cache.json, scripts/sync_search_corpus.py, site/data/text-search.html, site/rss.xml, site/static/js/text-search-app.js, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_sync_search_corpus.py |
| W1317 | 站内搜索容量余量治理（索引去重 363KB：拆 search-index-docs.js 共享件 + 内嵌语料 gzip+base64 压缩存储 890KB·运行时 DecompressionStream 解压·容量 #4 2,965,520→1,713,688 B 54.5%·第 46 槽扩四判据·同批根修 line_check 行号语义改读底本 md） | 56369fa22 | W1317（2026-11-25） | 已收官（索引去重 + 语料 gzip+base64·容量 #4 94.3%→54.5%·第 46 槽 0 FAIL·三页浏览器实测零 console error·hash 56369fa22 独立推送提交） | mavis | — | 本会话（W1317） | scripts/_gen_search_index.py, scripts/check_search_index_fresh.py, scripts/check_screenshot_scope.py, scripts/check_capacity_budget.py, scripts/sync_search_corpus.py, scripts/audit/line_check.py, site/data/search-index-docs.js, site/data/search-index-zh.js, site/en/search-index-en.js, site/data/search.html, site/en/search.html, site/static/js/text-search-app.js, tests/unit/test_check_search_index_fresh.py, tests/unit/test_sync_search_corpus.py, docs/agent/gates.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/00-导读/W批次编号对账表.md, CHANGELOG.md, HANDOVER.md, scripts/output/_w1317_spec.json |
| W1318 | 容量 #2b 治本（共享基线块 68,902→57,296 B：无损压缩 + 全站 637 页重同步·机制线未动）+ batch_closeout 回填测试隔离根修（单测不再真改台账） | 79085c6e8 | W1318（2026-11-25） | 已收官（#2b 55.95 KiB 机制线内·#1 软线 9→7 页·#3 −7.05 MB·判据零放宽·hash 79085c6e8 首笔回填） | mavis | — | 本会话（W1318） | scripts/inline_css.py, scripts/batch_closeout.py, tests/unit/test_w1102_batch_closeout.py, site/reader（636 件）, site/dukou-engine.html, site/_template.html, site/data/_shell.html, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/00-导读/W批次编号对账表.md, CHANGELOG.md, HANDOVER.md, scripts/output/_w1318_spec.json |
| W1319 | CSS 源瘦身（零消费规则 16 条 + 死声明/重复层清零：共享基线块 57,296→54,067 B·余量 48→3,277 B）+ DESIGN §3.3 过时 hero 规格更正 | 52ccc58b7 | W1319（2026-11-25） | 已收官（#2b 余量 48→3,277 B·637 页重同步·validate 核心 88 槽全过 + pytest 1891 passed·两笔 52ccc58b7 + 77e246fb9·hash 首笔回填） | mavis | — | 本会话（W1319） | site/tokens.css, site/system.css, site/reader（634 件）, site/dukou-engine.html, site/_template.html, site/data/_shell.html, DESIGN.md, CHANGELOG.md, HANDOVER.md, docs/00-导读/W批次编号对账表.md, scripts/output/_w1319_spec.json |
| W1320 | Backlog 对账批（W1021 触发器 35 批点名）：W1288/W1289 遗留逐条实况核验（六结一常设）+ §二 候选陈旧项移出 + 计数链现势全一致 | 37b98188b | W1320（2026-11-25） | Backlog 对账已执行（待办=1 常设项：批级多笔推送·hash 37b98188b 首笔回填） | mavis | — | 本会话（W1320） | HANDOVER.md, CHANGELOG.md, docs/00-导读/W批次编号对账表.md, scripts/output/_w1320_spec.json |
| W1321 | 巨批分笔与多推送固化（批次交付流水线 §二 第 6/7 步 + §五 失败模式·选项①）+ safe_commit 索引态分歧机器判据（W1320 dukou 实证·单测 2 例） | 18844072c | W1321（2026-11-25） | 已收官（常设项固化 + 机器判据单测 2 例·hash 18844072c 首笔回填） | mavis | — | 本会话（W1321） | docs/10-方法论沉淀/批次交付流水线.md, HANDOVER.md, scripts/safe_commit.py, tests/unit/test_safe_commit_expect_spec.py, CHANGELOG.md, docs/00-导读/W批次编号对账表.md, scripts/output/_w1321_spec.json |
| W1322 | a11y P1 清零与全规则 P1 锁（E2-23 隐式 label 假阳性根修 + 六页 focus-visible + 热力图面板语义）+ 第 14 槽语义强化 | 279fd71e9560ed576d6295ec408d82824f683f49 | W1322（2026-11-25） | 已收官（a11y P1 清零 + 全规则 P1 锁·hash 下一批回填·E-311 纪律） | mavis | — | 本会话（W1322） | scripts/a11y_audit.py, tests/unit/test_a11y_audit.py, scripts/verify_delivery.py, docs/agent/gates.md, site/data/heaven-power-network.html, site/en/heaven-power-network.html, site/data/monster-hierarchy-network.html, site/en/monster-hierarchy-network.html, site/data/underworld-power-network.html, site/en/underworld-power-network.html, site/data/hardship-difficulty-heatmap.html |
| W1323 | 八十一难难度热力图深化（V2 余项）：五阶段难度地形（卡片 + 聚合表 + 实时洞察·中英双页·数值全部运行时计算） | 24b1f390d | —（待回填） | **已收官**（24b1f390d·git 反填·E-311） | mavis | — | 本会话（W1323） | site/data/hardship-difficulty-heatmap.html, site/en/hardship-difficulty-heatmap.html |
| W1324 | 方法论沉淀文档审查（28 篇只读评审 + 报告落位） | d7fce25c8 | —（待回填） | 已收官（W1324+W1325 合并提交·首笔回填） | 主会话 2026-11-25（W1324） | — | 本会话（W1324） | docs/11-方案报告/审查与评审/方法论审查报告-2026-11-25.md · docs/11-方案报告/README.md |
| W1325 | 方法论审查 P0-P3 全量处置（4 篇物理归档 + 1 篇合并 + 全目录指针/计数/路径修订） | d7fce25c8 | —（待回填） | 已收官（W1324+W1325 合并提交·首笔回填） | 主会话 2026-11-25（W1325） | — | 本会话（W1325） | docs/10-方法论沉淀/（27 篇非 README） · archive/docs/复盘报告/（5 件） · docs/INDEX.md · scripts/output/rag_index.json |
| W1326 | 两轮推送 CI 等待纪律（E-321 入坑表 + 流水线第 6 步/§五） | 7c6b20ae7 | —（待回填） | 已收官（首笔回填 7c6b20ae7） | 主会话 2026-11-25（W1326） | — | 本会话（W1326） | docs/agent/pitfalls-topics/git-concurrency.md · archive/docs/pitfalls-detail-ARCHIVE.md · pitfalls.md · docs/10-方法论沉淀/批次交付流水线.md |
| W1327 | 页脚同类关联链接补全（看板 50 卡→同类 3 条·45 页 footer 注入·check 模式锁覆盖/死链/自页/分类） | 8a9e418ee | —（待回填） | **已收官**（首笔回填 8a9e418ee·对抗审查已派发） | 主会话 2026-11-25（W1327） | — | 本会话（W1327） | scripts/w1327_related_links.py · site/data（45 页） · CHANGELOG.md · HANDOVER.md · docs/00-导读/W批次编号对账表.md · scripts/output/_w1327_spec.json |
| W1328 | V3 收尾：全站页脚关联补齐（85 页）+ 看板 #cat= 深链筛选 + 治理计数收口 | 841441cb2 | —（待回填） | **已收官**（首笔回填 841441cb2） | 主会话 2026-11-26（W1328） | — | 本会话（W1328） | scripts/w1327_related_links.py · site/data（85 页） · site/dashboard.html · tests/unit/test_w1327_related_links.py · HANDOVER.md · docs/00-导读/遗留总账.md · scripts/output/_w1328_spec.json |
| W1329 | V4 移动端回归：375/320 全量探针复跑与新增失败根修（页脚第三组后的触摸/溢出复核） | e9b5d3c73 | —（待回填） | **已收官**（首笔回填 e9b5d3c73） | 主会话 2026-11-26（W1329） | — | 本会话（W1329） | scripts/mobile_viewport_probe.py · site/system.css · site/data（按探针结果） · scripts/output/mobile_viewport_report*.json · CHANGELOG.md · HANDOVER.md |
| W1330 | V1 交互二期：看板搜索深链 #q= + 键盘 / 聚焦 + 最近浏览（localStorage）+ 回到顶部 | 134d664a8 | —（待回填） | **已收官**（首笔回填 134d664a8） | 主会话 2026-11-26（W1330） | — | 本会话（W1330） | site/dashboard.html · site/static/js/recent.js · site/data（90 页埋点） · scripts/w1330_recent_inject.py · tests/unit/test_w1330_dashboard_interactions.py · HANDOVER.md |
| W1331 | 竖版图表专项：165 页双视口探针 + 81 页窄屏根修（375/320 FAIL 0）+ T112 视觉遗留 24 项核验 | cb73ca594 | —（待回填） | **已收官**（首笔回填 cb73ca594） | 主会话 2026-11-26（W1331） | — | 本会话（W1331） | — |
| W1332 | 暗色对比度专项：夜读态探针 243 页 + 深底浅字根修 + 公共层 summary/--shadow-2 + L-13～L-15 闭合 | 6a6f9ca75 | —（待回填） | **已收官**（首笔回填 6a6f9ca75） | 主会话 2026-11-26（W1332） | — | 本会话（W1332） | — |
| W1333 | A1 逐回交叉引用（100 回 0 死链）+ reader 阅读体验（首个折叠 open）+ A5 两篇提质 | 954a6d50e | —（待回填） | **已收官**（首笔回填 954a6d50e） | 主会话 2026-11-26（W1333） | — | 本会话（W1333） | — |
| W1334 | 可观测性接入决策（方案 D：本地零依赖 trace，排除 Langfuse/OTel 自建）+ usage 前置（stream_options 承接 + 跨轮累计 + 结构化日志） | 8eafa3c1c | W1334（2026-11-27） | **已收官**（首笔回填 8eafa3c1c·同车安置他批遗留暂存件 4 件已在 CHANGELOG W1334 段披露） | 主会话 2026-11-27（W1334） | — | 本会话（W1334） | xiyouji-agent-web/server/engine/openai-compat.ts, xiyouji-agent-web/server/engine/types.ts, xiyouji-agent-web/server/engine/agent-loop.ts, xiyouji-agent-web/server/engine/openai-compat.test.ts, xiyouji-agent-web/server/chat.ts, xiyouji-agent-web/package.json, docs/11-方案报告/设计与架构方案/可观测性接入选型与决策-2026-11-27.md, docs/11-方案报告/README.md, CHANGELOG.md, HANDOVER.md |
| W1335 | 归档分卷收口（C 先行·B 终态）：清单双形态 + T5 覆盖/T6 总量判据 + 250 号宽范围卷 + 旧卷冻结只读 | 364544335 | W1335（2026-11-27） | **已收官**（首笔回填 364544335） | 主会话 2026-11-27（W1335） | — | 本会话（W1335） | scripts/gen_archive_manifest.py, scripts/check_archive_health.py, scripts/archive_tier2.py, tests/unit/test_w1335_archive_sharding.py, archive/docs/ARCHIVE-MANIFEST.md, archive/docs/ARCHIVE-T5-EXEMPTIONS.md, scripts/output/archive-manifest.json, docs/00-导读/文档规范.md, Makefile, CHANGELOG.md, HANDOVER.md |
| W1336 | 页脚版本生成化（gen_version_footer + make dukou-footer）+ 归档覆盖门禁第 84 槽（T5/T6 阻断·用户批准铁律 8 面改动） | cdd9513c6 | W1336（2026-11-27） | **已收官**（首笔回填 cdd9513c6） | 主会话 2026-11-27（W1336） | — | 本会话（W1336） | scripts/gen_version_footer.py, scripts/check_archive_health.py, scripts/verify_delivery.py, docs/agent/gates.md, Makefile, site/dukou-engine.html, CHANGELOG.md, HANDOVER.md |
| W1337 | 归档分卷维护手册（方法论第 30 篇：三层容器 / 清单寻址 / 六判据 / 六场景 / 反面清单 / 可证伪演练） | 42be83d01 | W1337（2026-11-27） | **已收官**（首笔回填 42be83d01） | 主会话 2026-11-27（W1337） | — | 本会话（W1337） | docs/10-方法论沉淀/归档分卷维护手册.md, docs/10-方法论沉淀/README.md, CHANGELOG.md, HANDOVER.md |
| W1338 | 复盘批 T1：W1312-W1337 二十六批全区间复盘（容量治本/推送编排/归档结构三线）·报告落 docs/11-方案报告/工作复盘与优化分析报告/ | 6e54fcc50 | W1338（2026-11-27） | **已收官**（6e54fcc50·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-27（W1338） | — | 本会话（W1338） | docs/11-方案报告/工作复盘与优化分析报告/,docs/11-方案报告/README.md,TODOS.md |
| W1339 | 方案 D 主体 D-1~D-5：本地问答 trace（server/trace.ts + /api/trace + trace:report + OBS-19）+ 同批根治 P-11 占位空号终态词 | bb1089b17 | W1339（2026-11-27） | **已收官**（bb1089b17·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-27（W1339） | — | 本会话（W1339） | xiyouji-agent-web/server/trace.ts,xiyouji-agent-web/server/trace.test.ts,xiyouji-agent-web/server/engine/agent-loop.ts,xiyouji-agent-web/server/engine/types.ts,xiyouji-agent-web/server/chat.ts,xiyouji-agent-web/server/routes.ts,xiyouji-agent-web/package.json,xiyouji-agent-web/scripts/trace-report.mjs,scripts/preflight_check.py,tests/unit/test_preflight_check.py,docs/11-方案报告/设计与架构方案/,docs/agent/agent-web.md,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md |
| W1340 | 腾窗工具链六项：默认体积档+水位+跨面事务+迁移台账+history_grep+段数窗由字节窗推导（P0-1/P0-2/P1-1/P1-2/P1-3/P2） | eb9fa4462 | W1340（2026-11-27） | **已收官**（eb9fa4462·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-27（W1340） | — | 本会话（W1340） | scripts/archive_segments.py,scripts/check_doc_size_budget.py,scripts/history_grep.py,tests/unit/test_archive_segments_transaction.py,tests/unit/test_history_grep.py,docs/00-导读/文档规范.md,docs/10-方法论沉淀/归档分卷维护手册.md,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md |
| W1341 | 图表选型审查报告落盘（90 页雷达/3D/双轴/画廊化体检） | 1985b657d | —（待回填） | **已收官**（1985b657d·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1341） | docs/11-方案报告/审查与评审/图表选型审查报告-2026-11-28.md,docs/11-方案报告/README.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,HANDOVER.md,scripts/output/file-index.md,.github/workflows/README.md,CITATION.cff,site/data/search-index-docs.js 
| W1342 | 雷达族入 DESIGN 4B 选型表 + check_chart_data 族注册判据 + 存量基线冻结 + 辅助文档页脚同步 | e591a3f6a | —（待回填） | **已收官**（e591a3f6a·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1342） | DESIGN.md,scripts/check_chart_data.py,scripts/output/radar-family-baseline.txt,tests/unit/test_check_chart_data.py,scripts/output/file-index.md,scripts/output/_w1342_spec.json,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,site/dukou-engine.html,site/index.html,site/data/cross-time-danmaku.html,site/data/tag-cloud.html,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,CITATION.cff,archive/docs/W批次编号对账表-ARCHIVE.md,docs/INDEX.md |
| W1343 | 雷达 P0 四页改造为单选实体雷达加全量排序点图（系列 17/16/15/14 降为 1） | 440704252 | —（待回填） | **已收官**（440704252·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1343） | site/data/monster-female-network.html,site/data/underworld-power-network.html,site/data/monster-capability-radar.html,site/data/monster-hierarchy-network.html,scripts/output/radar-family-baseline.txt,scripts/output/file-index.md,scripts/output/_w1343_spec.json,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md |
| W1344 | narratology 12d/16d 雷达改热力矩阵 + 三简单页脚链前插 W1344 | 91d98eb45 | —（待回填） | **已收官**（91d98eb45·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1344） | site/data/narratology-12d-network.html,site/data/narratology-16d-network.html,scripts/output/radar-family-baseline.txt,site/index.html,site/data/cross-time-danmaku.html,site/data/tag-cloud.html,site/dukou-engine.html,scripts/output/file-index.md,scripts/output/_w1344_spec.json,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md |
| W1345 | 雷达族 A 组 16 页降级为单选实体雷达加全量排序点图 + C 组 3 页取证处置 | 113027677 | —（待回填） | **已收官**（113027677·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1345） | site/data/（16 件 A 组 + 3 件 C 组）,scripts/output/radar-family-baseline.txt,scripts/output/file-index.md,scripts/output/_w1345_spec.json,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md |
| W1346 | Belbin 两页 9 轴雷达改热力矩阵 + P2 两页 3D 深度语义收口 | 38bf7eeb9 | —（待回填） | **已收官**（38bf7eeb9·git 反填·共 1 笔·P-43-01） | trae-build-web-data-visualization | — | 本会话（W1346） | site/data/relationships.html,site/data/pilgrim-team-dynamic-network.html,site/data/character-relationship-3d.html,site/data/journey-geo-3d.html,scripts/output/radar-family-baseline.txt,scripts/output/file-index.md,scripts/output/_w1346_spec.json,CHANGELOG.md,HANDOVER.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,docs/00-导读/W批次编号对账表.md,CITATION.cff,.github/workflows/README.md |
| W1347 | P3 标题结论化：82 个分析页 title/og:title/h1 改结论式 + 页脚标签回取专题名·对抗审查已派发 | 031124f96 | —（待回填） | **已收官**（031124f96·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1347） | site/data/*.html |
| W1348 | 对抗审查 P0 修复：注释内 title 污染页脚标签 + title 消费者收口 | 9ffd6a0ec | —（待回填） | **已收官**（9ffd6a0ec·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1348） | scripts/w1327_related_links.py,site/static/js/recent.js,site/static/js/chart-a11y.js,scripts/gen_sitemap.py |
| W1349 | h1 唯一性修复：两页正文重复 h1 删除 + 全站 h1 单例判据 | 6cbfaed98 | —（待回填） | **已收官**（6cbfaed98·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1349） | site/data/character-semantic-network.html,site/data/theological-intervention-network.html,tests/unit/test_page_h1_unique.py |
| W1350 | EN 雷达族收口：27 页对齐 ZH 形态 + R5 判据扩面至 EN | 784eb155d | —（待回填） | **已收官**（784eb155d·git 反填·共 3 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1350） | site/en/*.html,scripts/check_chart_data.py |
| W1351 | EN 四人物页补五轴雷达（静态预渲染）+ 文案指向图 + 内容完备度四项 | 138818337 | —（待回填） | **已收官**（138818337·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1351） | site/en/character-*.html |
| W1352 | H1 单例判据全站化：site 全量扫描 + 补漏 | 4a4457f23 | —（待回填） | **已收官**（4a4457f23·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1352） | tests/unit/test_page_h1_unique.py,site/**/*.html |
| W1353 | 可视化插件三批（A/B/C）执行前计划落库 | 3fd01cb56 | —（待回填） | **已收官**（3fd01cb56·与 W1354 合并一笔提交·执行前计划落库） | 主会话 2026-11-28 | — | 本会话（W1353） | docs/11-方案报告/计划方案/执行前计划-T141-可视化插件三批落地方案.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · scripts/output/_w1353_spec.json · CHANGELOG.md · HANDOVER.md |
| W1354 | DESIGN §4B 力导向行轻量登记（形态 + 实测基线 + 判定口径） | 3fd01cb56 | —（待回填） | **已收官**（3fd01cb56·与 W1353 合并一笔提交·口径行+R7+取证登记） | 主会话 2026-11-28 | — | 本会话（W1354） | DESIGN.md |
| W1355 | 雷达族口径英文补齐与等分盘措辞整改 | e7fcf68b4 | —（待回填） | **已收官**（e7fcf68b4·git 反填·共 1 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1355） | DESIGN.md · scripts/check_chart_data.py · site/data/karma-reincarnation.html · site/en |
| W1356 | 图表无障碍键盘路径与数据表回退 | 3d8ba5c13 | —（待回填） | **已收官**（3d8ba5c13·与 W1357 合并一笔提交·键盘路径+数据表回退） | 主会话 2026-11-28 | — | 本会话（W1356） | site/static/js/chart-a11y.js |
| W1357 | 地图族口径声明与三维语义取证 | 3d8ba5c13 | —（待回填） | **已收官**（3d8ba5c13·与 W1356 合并一笔提交·地图口径+R9+3D 语义） | 主会话 2026-11-28 | — | 本会话（W1357） | DESIGN.md · scripts/check_chart_data.py · site/data · site/en |
| W1358 | 三族声明位与窄屏降级耦合判据 | 117cd664f | —（待回填） | **已收官**（117cd664f·与 W1359 合并一笔提交·三族声明位+降级耦合） | 主会话 2026-11-28 | — | 本会话（W1358） | DESIGN.md · scripts/check_chart_degrade.py · site/data · site/en |
| W1359 | 区间复盘批（W1353-W1358 六批） | 117cd664f | —（待回填） | **已收官**（117cd664f·与 W1358 合并一笔提交·区间复盘） | 主会话 2026-11-28 | — | 本会话（W1359） | docs/11-方案报告 |
| W1360 | 面积族形态分类清单（复盘 P1） | 551b023f6 | —（待回填） | **已收官**（551b023f6·面积族形态分类清单） | 主会话 2026-11-28 | — | 本会话（W1360） | docs/11-方案报告 |
| W1361 | 面积族阈值实测与堆叠形态订正 | 3a6a92243 | —（待回填） | **已收官**（3a6a92243·阈值实测与堆叠勘误） | 主会话 2026-11-28 | — | 本会话（W1361） | docs/11-方案报告 |
| W1362 | 面积族重叠阈值收紧为二层 | 2f9f8968e | —（待回填） | **已收官**（2f9f8968e·§4B 面积阈值 3→2） | 主会话 2026-11-28 | — | 本会话（W1362） | DESIGN.md · docs/11-方案报告 |
| W1363 | 推送笔数判据放宽为连续批次积压 | 0ca49de14 | —（待回填） | **已收官**（0ca49de14·git 反填·共 4 笔·P-43-01） | 主会话 2026-11-28 | — | 本会话（W1363） | scripts/ci_sim.py · README.md · docs/10-方法论沉淀/批次交付流水线.md |
| W1364 | 宣纸淡彩插画族 48 张成套（4 画幅 × 12 题材） | e23f03681 | —（待回填） | **已收官**（e23f03681·git 反填·共 2 笔·插画族暂存 assets/promo/ 未上线） | 主会话 2026-11-28 | assets/promo/ink-set/ · assets/promo/INDEX.md | 本会话（W1364） | assets/promo/ink-set/ · assets/promo/INDEX.md |
| W1365 | 热力图暗色态色阶不可见修复（10 页·ZH/EN 各 5） | 3de7a4884 | —（待回填） | **已收官**（3de7a4884·git 反填·共 2 笔 + 收尾补笔） | 主会话 2026-11-28 | site/data/relationships.html · site/data/pilgrim-team-dynamic-network.html · site/data/narratology-12d-network.html · site/data/narratology-16d-network.html · site/en/relationships.html · site/en/pilgrim-team-dynamic-network.html · site/en/narratology-12d-network.html · site/en/narratology-16d-network.html · scripts/check_dark_heatmap_ramps.py · tests/unit/test_dark_heatmap_ramps.py | 本会话（W1365） |
| W1366 | pre-push hook 批次号提取与「本批已推笔数」判据绑定修复 | —（待回填） | —（待回填） | **在途** | 主会话 2026-11-29 | .githooks/pre-push · scripts/ci_sim.py · tests/unit/test_ci_sim_batch_binding.py | 本会话（W1366） | .githooks/pre-push · scripts/ci_sim.py · tests/unit/test_ci_sim_batch_binding.py |
| W1367 | 第 43 门禁抗抖动与诊断明细 + release 批次号截断修复 | —（待回填） | —（待回填） | **在途** | 主会话 2026-11-29 | scripts/check_chart_values.js · scripts/verify_delivery.py · .github/workflows/release.yml · tests/unit/test_w1367_gate_resilience.py | 本会话（W1367） | scripts/check_chart_values.js · scripts/verify_delivery.py · .github/workflows/release.yml · tests/unit/test_w1367_gate_resilience.py | site/data/relationships.html · site/data/pilgrim-team-dynamic-network.html · site/data/narratology-12d-network.html · site/data/narratology-16d-network.html · site/en/relationships.html · site/en/pilgrim-team-dynamic-network.html · site/en/narratology-12d-network.html · site/en/narratology-16d-network.html · scripts/check_dark_heatmap_ramps.py · tests/unit/test_dark_heatmap_ramps.py |
| W1368 | 对抗审查 A–G 派发清偿 + 备件批 1 落地（路径形态机检 / 生成器产物顺序断言 / 一次性产物审计） | 57d2c0a74 | W1368 | **已收官**（57d2c0a74·对抗审查已派发·A 组 9 项修复） | 主会话 2026-11-30（W1368） | scripts/check_path_form.py · scripts/check_refresh_order.py · scripts/audit_oneoff.py · tests/unit/test_check_path_form.py · tests/unit/test_check_refresh_order.py |
| W1369 | 备件批 2 落地（坑表指纹抽取 / 入口脚本映射）+ 两份单测 | 24e8292da | W1369 | **已收官**（24e8292da） | 主会话 2026-12-01（W1369） | scripts/extract_fingerprints.py · scripts/build_entry_map.py · tests/unit/test_extract_fingerprints.py · tests/unit/test_build_entry_map.py |
