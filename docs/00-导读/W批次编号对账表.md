# W 批次编号对账表（并发会话对账唯一依据 · W648 起回填·W663 起强制）

> **表头规则（四句）**：① 并发会话动工前先在本表登记认领 W#，**不另起编号**；② **不改他方行**——只追加或更新本会话认领的行；③ 争议以 git 历史为唯一事实源判定并回写；④ **touches 冲突声明（W739 起）**：认领时在 touches 列登记本批计划**手工修改**的共享文件（级联面由 batch_cascade 单写路径 + safe_commit pathspec 互斥保护·不列；对账表追加认领行属 append 安全操作·不列；但改本表表头/规则/历史行等**结构性**修改必须列）；动工前跑 `python scripts/preflight_check.py --touches <逗号分隔清单>` 与在途批次 touches 取交集——非空即拒绝并行（等对方收官）；历史行 touches 留空（空集不参与判定）。
> **与 CHANGELOG 的关系**：CHANGELOG 版段仍是批次内容登记的权威（四件套），本表只管**并发认领与对账**（W#↔commit 对照、递延状态可见化），两层不互相替代。
> **取号规则**：下一自由号 = 本表 max(W#)+1（CHANGELOG 维护契约④「Grep 现役段 max+1」在版段递延时可能滞后于已认领号——以本表为准，W659/W660 撞号险情即此产生）。
> **生成来源**：人工撰写（Agent 起草）。**生成模型**：GLM（本地 Agent 会话 2026-10-05）。**生成日期**：2026-10-05。**核验状态**：已核验（各行 hash 经 `git log` 实证回查，取证 HEAD = e5853c7）。

> **【停用块·W737 碑化】原「现势：下一自由号」快照块**最后维护于 W720（值 W721·已严重陈旧），曾致 W736 preflight「双现势源冲突」修复（parse_ledger 改为表格 max+1 权威 + 末条 bullet 交叉核验）。该块自 W737 起停止维护并碑化——**取号唯一依据 = 本表 max(W#)+1**；人类读者勿再引用本块取值。

| W# | 主题 | 关联 commit | CHANGELOG 版段 | 状态 | 认领会话 | touches | 附注（本会话） | 文件清单 |
|----|------|------------|---------------|------|---------|---------|


- **W894**：已让给并行 **W895 批**（BL-33 收敛批·`58608c28` 先落地）——本会话的「门禁实算口径改造」批按**「先落地者保留」**让号，改用 **W896** 继续（台账主表 W896 行·CHANGELOG 顶段 W896）。让号依据：W895 的 CHANGELOG 段与六面版本行已先落入 HEAD（`85fd8266` 收官回填），本会话若沿用 W894 将造成版段倒序破坏与号序冲突。


## 递延批豁免登记（D2 裁决：对账表登记即可过 doc-sync 提交-版段对账）

- **W1130 / W1131 / W1132 / W1133**：统筹会话分配的并发在途批（治理收尾 / 口径补登 / 范围兜底 / 动效守卫）——本批 W1134 落段时按号序由各批自行回写，本号登记为**版段递延豁免**（登记即豁免·不占号）。

- **W875**：设计迁移 B11——版段递延登记豁免（顶段 W874·spec 入库，待补段批按号序回写 W875）。 ~~已由 W876 收尾批回写（_w876_backfill_w875.py 单段补数）~~

- **W877**：计划方案未落地项核查批——~~版段递延登记豁免（已由 W883 补段批按号序回写 W877-W882 六段）~~（CHANGELOG 顶段停在 W874·W875/W876 两批在递延链上·`batch_cascade` 断言「批次号应为 W875」不成立；spec 已入库 `scripts/output/_w0877_spec.json`，待补段批按号序回写 W875 至 W877 三段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。

- **W873**：设计迁移 B10——版段递延登记豁免（顶段 W864·W865-W872 亦递延·spec 入库，待补段批按号序回写 W865-W873 九段）。 ~~已由 W874 补段批回写~~

- **W872**：设计迁移 B9——版段递延登记豁免（顶段 W864·W865-W871 亦递延·spec 入库，待补段批按号序回写 W865-W872）。 ~~已由 W874 补段批回写~~

- **W871**：设计迁移 B8——版段递延登记豁免（顶段 W864·W865-W870 亦递延·spec 入库，待补段批按号序回写 W865-W871）。 ~~已由 W874 补段批回写~~

- **W870**：设计迁移 B7——版段递延登记豁免（顶段 W864·W865-W869 亦递延·spec 入库，待补段批按号序回写 W865-W870）。 ~~已由 W874 补段批回写~~

- **W869**：设计迁移 B6——版段递延登记豁免（顶段 W864·W865-W868 亦递延·spec 入库，待补段批按号序回写 W865-W869）。 ~~已由 W874 补段批回写~~

- **W868**：设计迁移 B5——版段递延登记豁免（顶段 W864·W865-W867 亦递延·spec 入库，待补段批按号序回写 W865-W868）。 ~~已由 W874 补段批回写~~

- **W867**：设计迁移 B4 妖怪与神力 10 页——**版段递延登记豁免**（CHANGELOG 顶段 W864·W865/W866 亦在递延链上·batch_cascade 断言「批次号应为 W865」不成立；spec 已入库 `scripts/output/_w0867_spec.json`，待补段批按号序回写 W865-W867 三段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。 ~~已由 W874 补段批回写~~

- **W866**：设计迁移 B3 人物主线 9 页——**版段递延登记豁免**（CHANGELOG 顶段 W864·W865 亦为递延批「不落段·spec 已入库供 backfill_changelog.py 按号序补段」·batch_cascade 断言「批次号应为 W865」不成立；按 W852-W862 先例递延，spec 已入库 `scripts/output/_w0866_spec.json`，待补段批按号序回写 W865 与 W866 两段及双索引）。doc-sync 对本号凭本行登记豁免照常有效。 ~~已由 W874 补段批回写~~

- **W862**：设计迁移 B1 根页与入口 8 页——**版段递延登记豁免**（CHANGELOG 顶段 W851·W852 至 W861 十批的版段均在递延链上·batch_cascade 断言「批次号应为 W852」不成立；按 W833-W840 先例递延，spec 已入库 `scripts/output/_w0862_spec.json`，待补段批按号序一并回写 W852 至 W862 各段与双索引）。~~**已由 W863 补段批回写完毕**~~（CHANGELOG 149→160 段·顶段推进到 W862·本豁免条目转历史记录）。doc-sync 对本号凭本行登记豁免照常有效。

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





| W1412 | 审计欠账复核与 MCP 真装：十项欠账复核全清偿确认 + fastmcp 钉版改 4.x 真挂载自测 + workbuddy 本地残留删除 | 5af5ba30d | W1412 | **已收官**（5af5ba30d·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1412） | mcp-server/pyproject.toml · mcp-server/xiyouji_mcp.py · mcp-server/README.md · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/_w1412_spec.json |
| W1413 | 全站设计一致性体检：设计维度 × 既有判据覆盖矩阵 + 无判据盲区全量实测 + 抽样视觉审查 | 20e2aceee | W1413 | **已收官**（20e2aceee·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | TODOS.md · HANDOVER.md · CHANGELOG.md · docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1413）·三问：①两处 spec 缺登与报告登记面均在批内闭环，无跳过 ②四条自证伪初判入报告 §五，探针误判判据同批自修 ③决策与四档路线见报告与 CHANGELOG | docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md · scripts/_w1413_dim_probe.py · scripts/output/_w1413_spec.json · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/11-方案报告/README.md |
| W1414 | A 档·设计契约文档订正：圆角值对齐令牌 + 排版阶梯死令牌标注 + 断点准入档三层化 | c54e3fe29 | W1414 | **已收官**（c54e3fe29·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | DESIGN.md · docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1414）·三问：①两处机制性失败均在批内闭环（第42槽判 W1413 批内脚本滞留 scripts/根 ⇒ 归位 archive/scripts/batches/w14xx/ 并改根解析为上溯；变异副本与「文件移动类批次」混合态 ⇒ 提交后重跑 mutation 转绿）②防复发：归位由第42槽 C4 机判（已有判据），移动类批次「先提交再跑 mutation」已写入本行备查③决策与残留见 CHANGELOG W1414 段与体检报告 §四 修订块、§六 B 档 | DESIGN.md · docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md · archive/scripts/batches/w14xx/ · docs/11-方案报告/README.md |
| W1415 | B 档·圆角与断点收敛 + 第 35 槽判据补洞：新增 --radius-xl 8px 并零视觉映射 345 处、断点近似档归并、2 处失效声明根治 | 4b14f1ea7 | W1415 | **已收官**（4b14f1ea7·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/tokens.css · DESIGN.md · docs/00-导读/design.md · scripts/check_css_decl_separators.py · docs/agent/gates.md · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1415）·三问：①三处链路问题均在批内闭环（台账 61 段超窗→archive 步；登记面八进制乱码→改 `status -z` 取数；文件行路径写错→rebuild_section 重建段）②防复发：第 35 槽新通道入 self-test 正负样本（6/6），令牌可达性守卫入变换器；自查回退自含页误改，避免「var 未定义⇒圆角归零」类静默失效③决策与残留见 CHANGELOG W1415 段与体检报告 §四 D5/D6、§六 B 档落地状态 | site/tokens.css · DESIGN.md · docs/00-导读/design.md · scripts/check_css_decl_separators.py · docs/agent/gates.md · archive/scripts/batches/w14xx/_w1415_radius_bp.py · site 侧 720 页 |
| W1416 | 残留 40 处裸圆角逐页定档（按元素语义·41 处含自含页 404）+ 50% 与 0 形态豁免报批材料 R-1 | aeec2206a | W1416 | **已收官**（aeec2206a·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site 侧 41 处所在页 · site/404.html · 体检报告（D5 定档表 + 报批项 R-1）· TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1416）·三问：①批内闭环（spec 三批次补登：级联件/朱砂缓存/RSS；两次 SIGTERM 后重跑续接）②防复发：定档表按元素语义+clamp 位移写进码头注释，脚本幂等复跑 0 处；自含页用「补令牌」而非「留豁免」③决策与待裁见 CHANGELOG W1416 段与体检报告 §四 D5（定档表）、§六 R-1（报批项） | site 侧 41 处所在页 · site/404.html · 体检报告 · TODOS/HANDOVER/CHANGELOG/台账 |
| W1417 | R-1 落地：第 12 槽扩 border-radius 裸值判据（允许 var/50%/0 三形态·形态豁免已批准） | 06477a5af | W1417 | **已收官**（06477a5af·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | scripts/check_token_coverage.py · docs/agent/gates.md · 体检报告（§六 R-1 落地状态）· TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1417）·三问：①批内闭环（单测解包失配→同步 3 处并补 3 例判据；stats 漂移 1 键→重跑 stats；spec 四轮补登）②防复发：判据自带 --self-test 6 例 + 3 例 pytest 锁定度量口径（var 多值 0 分量不计入豁免数）；度量按声明计数与报批数同口径，避免「批准数与实测数对不上」③决策见 CHANGELOG W1417 段与体检报告 §六 R-1 落地状态（含「不新开槽」理由） | scripts/check_token_coverage.py · docs/agent/gates.md · tests/unit/test_w1276_token_scope.py · 体检报告 |
| W1418 | D4 第一步：间距密集区补 5 档（值命名 --sp-6/10/14/16/18·不重排序号）+ DESIGN §4A.9 | b29b8769c | W1418 | **已收官**（b29b8769c·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/tokens.css · DESIGN.md · docs/00-导读/design.md · scripts/output/design-tokens.json · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1418）·三问：①批内闭环（spec 两轮补登 26 件 + 残留 2 件；收官链一次通过）②防复发：值命名命名空间的选择理由写进 tokens.css 注释与 §4A.9，避免后人误重排序号；「8pt 栅格」旧注释一并订正为两段式步进，防继续误导③决策见 CHANGELOG W1418 段与 DESIGN §4A.9（含 reader 生成器登记为后续步骤） | site/tokens.css · DESIGN.md · docs/00-导读/design.md · site 侧 638 页重灌 |
| W1419 | D4 第二步：reader 生成器间距令牌化（26 个分量零视觉映射·9 类版式特值登记保留） | 6a3b2478d | W1419 | **已收官**（6a3b2478d·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | scripts/build_reader.py · DESIGN.md §4A.9 · 体检报告 D4 · site/reader 636 页 · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1419）·三问：①批内闭环（spec 两轮补登 + 漂移件重暂存；四连跑一次通过）②防复发：reader 口径写进 STYLE 段首四行（新增禁裸 px / 特值须登记并写理由），下一个人改模板会先看到；版式特值的保留依据（正文 17px×1.9≈32px 垂直韵律）也写在同一处③决策见 CHANGELOG W1419 段、DESIGN §4A.9、体检报告 D4 落地块 | scripts/build_reader.py · DESIGN.md · site/reader 636 页 |
| W1420 | Security 依赖漏洞修复：filelock 4.2.10 → 4.3.3（哈希清单同步·全量审计 0 漏洞） | f932c2a31 | W1420 | **已收官**（f932c2a31·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | scripts/requirements-hashed.txt · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1420）·三问：①批内闭环（spec 三轮补登；定点审计+哈希下载+全量审计三连实测）②防复发：块前写明 CVE 族与「钉版清单是时间敏感资产」结论，靠 CI pip-audit 兜而非靠人记（W412/W890/W1420 同型三次）③决策见 CHANGELOG W1420 段；未动直依赖清单与 SECURITY-AUDIT 档 | scripts/requirements-hashed.txt |
| W1421 | Security 收尾：dompurify 升 3.5.1 + 品牌守卫改「存量基线·零新增」12 条基线 + 守卫上提进 pre-commit | c684f7d7c | W1421 | **已收官**（c684f7d7c·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | xiyouji-agent-web/package.json · package-lock.json · scripts/check_no_brand_refs.py · scripts/output/_brand_refs_baseline.json · .githooks/pre-commit · docs/agent/gates.md · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1421）·三问：①批内闭环（自测写明文被守卫自判红→改运行时派生；spec 两轮补登）②防复发：守卫上提进 pre-commit（根因是只在 CI 跑）；基线按行指纹而非文件白名单，自测专设一例守「未登记命中必须留在新增面」③决策见 CHANGELOG W1421 段与 gates.md §4.2（含存量基线说明与退出条件） | xiyouji-agent-web/package.json · package-lock.json · scripts/check_no_brand_refs.py · _brand_refs_baseline.json · .githooks/pre-commit |
| W1422 | D4 第三步：手写页裸间距归并（再补 8 档·5700+ 处同值替换·残留三分类登记） | 918a8e0c8 | W1422 | **已收官**（918a8e0c8·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/tokens.css · site 侧 238 页 · site/404.html · DESIGN.md §4A.9 · 体检报告 D4 · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1422）·三问：①批内闭环（口径订正 5,390→8,073；FUNC 误伤 var 混写→收窄；自含页 2 处缺定义→补令牌；spec 两轮补登；探针步两次被环境中断→改后台跑）②防复发：可达性检法从「有任一 space 定义」收紧到「逐令牌定义存在」（W1419 假绿教训）；脚本幂等可复跑验证③决策见 CHANGELOG W1422 段、DESIGN §4A.9、体检报告 D4 第三步落地块；D4 增量判据未立待报批 | site/tokens.css · site 侧 238 页 · site/404.html · DESIGN §4A.9 |
| W1423 | D4 判据落地：第 12 槽扩间距裸值判据（允许值现读 tokens.css·五类形态豁免）+ 补 6 档孤值 | 81ab424d6 | W1423 | **已收官**（81ab424d6·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | scripts/check_token_coverage.py · tests/unit/test_w1276_token_scope.py · site/tokens.css · DESIGN.md · docs/agent/gates.md · 体检报告 · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1423）·三问：①批内闭环（判据误传整页 HTML→改按块调用；自测负样本误用令牌值→换 17px；ruff E702 四处→拆分语句；spec 三轮补登）②防复发：判据允许值现读 tokens.css（加档自动生效，杜绝判据与令牌脱钩）；自测 10 例 + pytest 3 例锁口径③决策见 CHANGELOG W1423 段、DESIGN §4A.9、报告 R-2（含 1,841→17 的口径更正留痕） | scripts/check_token_coverage.py · tests/unit/test_w1276_token_scope.py · site/tokens.css · docs/agent/gates.md |
| W1424 | 暗色门禁：4 个 EN 独有图表页补入基线（168→172）+ 基线外零缺陷页列名可见性 + charts 面口径钉死 | bada682c7 | W1424 | **已收官**（bada682c7·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | scripts/output/render-state-audit-baseline.jsonl · scripts/check_dark_state_gate.js · scripts/_render_scope.js · .github/workflows/screenshot-review.yml · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1424）·三问：①批内闭环（spec 两轮补登；基线行取 CI 实测不手填）②防复发：可见性 NOTE 让「未纳入断言的范围」永远出现在输出里；面口径写入三处正本防再按语言推断；我两处过头/错误的初判（「没人管」「中英不对称」）均在 CHANGELOG 留痕更正③决策见 CHANGELOG W1424 段与 _render_scope.js 段首注释 | render-state-audit-baseline.jsonl · check_dark_state_gate.js · _render_scope.js · screenshot-review.yml |
| W1425 | 暗色基线历史遗漏登记：遗留总账 L-21 + 附录 A 明细（4 个 EN 独有图表页） | 474aab284 | W1425 | **已收官**（474aab284·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | docs/00-导读/遗留总账.md · scripts/output/entry-map.json · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1425）·三问：①批内闭环（spec 两轮补登；入口索引漂移顺带修）②防复发：附录里写明常驻复核口径（NOTE 未冻结页）与再犯防线（新增页未入基线会列名、带缺陷即红）；并留痕「假否定」型误判（文件不存在 ≠ 内容不含）③决策见 CHANGELOG W1425 段与 遗留总账 附录 A | docs/00-导读/遗留总账.md（L-21 + 附录 A） |
| W1426 | 交接三层单一职责：文档规范 §3 补角色两行 + §3.1 四条硬规则 + 三处互指 + 总账措辞矫正 + preflight 双向判据 | 4de187152 | W1426 | **已收官**（4de187152·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | docs/00-导读/文档规范.md · docs/00-导读/遗留总账.md · TODOS.md · HANDOVER.md · scripts/preflight_check.py · CHANGELOG.md · docs/00-导读/W批次编号对账表.md · scripts/output/file-index.md | 本会话（W1426）·三问：①批内闭环（判据把已清偿行误算未闭合→改按章节判；自家判据抓到我写假 L 号→改写法+补规则；台账超窗→按工具归档不手删）②防复发：§3.1 四条硬规则 + preflight 双向判据（悬空/沉底），反证两例均红；三处文件头互指防再混淆③决策见 CHANGELOG W1426 段与 文档规范 §3.1 | docs/00-导读/文档规范.md · docs/00-导读/遗留总账.md · scripts/preflight_check.py |
| W1427 | 交接三层判据人机双轨（§3.1.1 判据表 + 六条命令）+ 台账版段 42 行回填与占位判据 | dbab605e9 | W1427 | **已收官**（dbab605e9·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | docs/00-导读/文档规范.md · docs/00-导读/遗留总账.md · docs/00-导读/W批次编号对账表.md · scripts/preflight_check.py · CHANGELOG.md · scripts/output/file-index.md | 本会话（W1427）·三问：①批内闭环（判据传参崩溃→自读原文 fail-closed；品牌守卫拦自身合法编辑→改计数制；E-199 函数消失→指纹转为「定位」职责而非死代码；台账行多写一格→修正）②防复发：§3.1.1 六条命令可粘贴自核；台账版段占位判据；品牌基线按文件计数（合法编辑不误判）③决策见 CHANGELOG W1427 段与 文档规范 §3.1.1 | docs/00-导读/文档规范.md · docs/00-导读/W批次编号对账表.md · scripts/preflight_check.py · scripts/check_no_brand_refs.py |
| W1428 | 批次命名 v2 规范 P0：4 位小写 w + 按族位置固定 + 增量判据脚本（只报不拦） | 9ced4f9fa | W1428 | **已收官**（9ced4f9fa·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1428） | docs/00-导读/文档规范.md · docs/00-导读/项目说明.md · TODOS.md · HANDOVER.md · CHANGELOG.md · scripts/check_batch_naming.py · tests/unit/test_w1428_batch_naming.py |
| W1429 | 批次命名 v2 P1 迁移：tests 族 3 件补 4 位零填充（test_w266 / test_w851 两件） | ca074e55a | W1429 | **已收官**（ca074e55a·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1429） | tests/e2e/test_w0266_e2e_extended.js · tests/unit/test_w0851_j1_name_audit.py · tests/unit/test_w0851_visual_regression_probe.py · .github/workflows/ci.yml · .github/workflows/README.md · scripts/check_batch_naming.py · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1430 | 批次命名 v2 P2 迁移：docs 19 + assets 4 + site 1 统一 w 前缀并去日期 | 13ef9c2e6 | W1430 | **已收官**（13ef9c2e6·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1430） | docs/11-方案报告 · assets/design · assets/promo/plate-set · site/static/images · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1431 | 批次命名 v2 P3 迁移：产物层 175 件零填充 + 级联清单生成器改 _w####_cascade_files | 44c9a3198 | W1431 | **已收官**（44c9a3198·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1431） | scripts/batch_cascade.py · scripts/chain_sync.py · scripts/utils/gate_common.py · scripts/check_icon_fields.py · scripts/j1_name_audit.py · scripts/scan_targets.py · scripts/stats.py · scripts/patch_ratio.py · scripts/README.md · docs/00-导读/文档规范.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1432 | 依赖漏洞处理与推送后自动巡检：两 npm 面 14→0 + dependency-audit 工作流 | 88a70c7f2 | W1432 | **已收官**（88a70c7f2·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1432） | scripts/check_dep_vulns.py · tests/unit/test_w1432_dep_vulns.py · .github/workflows/dependency-audit.yml · .github/workflows/README.md · docs/10-方法论沉淀/批次交付流水线.md · xiyouji-desktop/package.json · scripts/lighthouse/package.json · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1433 | 依赖告警陈旧快照处置：filelock 30 条（清单复核注释 + 审计补面） | a3c0662e4 | W1433 | **已收官**（a3c0662e4·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | — | 本会话（W1433） | scripts/requirements-hashed.txt · scripts/check_dep_vulns.py · tests/unit/test_w1432_dep_vulns.py · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1434 | 第 43 槽 CI 红根修：label-contrast 同步脚本 O(n²) 强制布局阻塞 DCL（图形描述符按 svg 缓存） | 6f33377b1 | W1434 | **已收官**（6f33377b1·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/static/js/label-contrast.js | 本会话（W1434） | site/static/js/label-contrast.js · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1435 | 3D 页 TBT 稳定化：character-relationship-3d 初始化长任务分片（Lighthouse 三次中位 1378.5/1197.5/970.5ms vs 预算 900ms） | 7a0e37dbb | W1435 | **已收官**（7a0e37dbb·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/data/character-relationship-3d.html | 本会话（W1435） | site/data/character-relationship-3d.html · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1436 | 3D 页性能判据加固与 CI 时间效率优化：节点/边上限判据 + 首帧 mark 报告 + CI 提速 | 0e1d4c388 | W1436 | **已收官**（0e1d4c388·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/data/character-relationship-3d.html · .github/workflows/ci.yml · .github/workflows/perf.yml | 本会话（W1436） | site/data/character-relationship-3d.html · tests/unit/test_w1435_rel3d_chunking.py · tests/unit/test_w1436_rel3d_scale_cap.py · .github/workflows · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1437 | 小批验证静态 JS scope 收窄：仅改 label-contrast 注释，实测 Screenshot Review 定向与墙钟 | d4926f5ee | W1437 | **已收官**（d4926f5ee·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | site/static/js/label-contrast.js | 本会话（W1437） | site/static/js/label-contrast.js · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1438 | A2b 力导向判据去抖动：sim.tick×20 比较节点坐标（不依赖 rAF/墙钟） | 79e6ae646 | W1438 | **已收官**（79e6ae646·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | tests/e2e/test_site_quality.js | 本会话（W1438） | tests/e2e/test_site_quality.js · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1439 | Code scanning 告警清理：4 条 path-injection 根修 + 14 条有据处置 | dd6a43e54 | W1439 | **已收官**（dd6a43e54·git 反填·共 1 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | xiyouji-agent-web/server/engine/tools.ts | 本会话（W1439） | xiyouji-agent-web/server/engine/tools.ts · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1440 | path-injection 守卫收敛：合取守卫改单条件 startsWith + 归一复用同一根（4 条告警复核归零） | ff592809d | W1440 | **已收官**（ff592809d·git 反填·共 3 笔·P-43-01） | ROGSTRIX@xiyouji-9b5369 | xiyouji-agent-web/server/engine/tools.ts | 本会话（W1440） | xiyouji-agent-web/server/engine/tools.ts · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1441 | 项目口径量化对比报告入库 + 项目说明写入 4 项口径保留（不写零豁免全绿） | 9e167ab9f | W1441 | **已收官**（9e167ab9f·git 反填·共 1 笔·P-43-01·对抗审查已派发） | 本会话（W1441） | — | 本会话（W1441） | docs/11-方案报告/治理与核查/w1441-项目口径量化对比报告.md · docs/00-导读/项目说明.md · docs/00-导读/遗留总账.md |
| W1442 | P1 安全批 agent-web tools.ts Windows 保护路径 ADS/尾点绕过根修 | da62d64db | W1442 | **已收官**（da62d64db·git 反填·共 1 笔·P-43-01） | 本会话（W1442） | xiyouji-agent-web/server/engine/tools.ts · xiyouji-agent-web/server/engine/tools.test.ts | 本会话（W1442） | xiyouji-agent-web/server/engine/tools.ts · xiyouji-agent-web/server/engine/tools.test.ts · docs/00-导读/遗留总账.md |
| W1443 | P2 三项清偿：铁律数声明与判据根修 / 台账幽灵文件 / stats-index 表格断裂 | 0a21fd276 | W1443 | **已收官**（0a21fd276·git 反填·共 1 笔·P-43-01） | 本会话（W1443） | AGENTS.md · CLAUDE.md · scripts/check_claude_md.py · scripts/stats.py | 本会话（W1443） | AGENTS.md · CLAUDE.md · scripts/check_claude_md.py · docs/00-导读/W批次编号对账表.md · scripts/stats.py · scripts/output/stats-index.md · docs/00-导读/遗留总账.md |
| W1444 | 台账文件清单实存性判据（L-23 残余根修） | 792d62832 | W1444 | **已收官**（792d62832·git 反填·共 1 笔·P-43-01） | 本会话（W1444） | scripts/check_governance_docs.py | 本会话（W1444） | scripts/check_governance_docs.py · docs/00-导读/W批次编号对账表.md |
| W1445 | 极限目标提示词改写模板落盘 + 坑表 434 条二犯分层诊断 | 0c6e6f404 | W1445 | **已收官**（0c6e6f404·git 反填·共 1 笔·P-43-01） | 本会话（W1445） | docs/10-方法论沉淀/极限目标提示词改写模板.md | 本会话（W1445） | docs/10-方法论沉淀/极限目标提示词改写模板.md · docs/10-方法论沉淀/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1446 | CSP 增量判据应动面语义提取（第 56 槽触发面收窄） | 49640472c | W1446 | **已收官**（49640472c·git 反填·共 1 笔·P-43-01） | 本会话（W1446） | scripts/check_csp_drift.py | 本会话（W1446） | scripts/check_csp_drift.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1447 | 收官状态自动翻转（E-311① 落地·每批恒 1 笔） | 8788ffb630546c1c2ddfebbafb87d44ece1eee56 | W1447 | **已收官**（8788ffb63·git 反填·共 1 笔·P-43-01） | 本会话（W1447） | scripts/batch_closeout.py | 本会话（W1447） | scripts/batch_closeout.py · tests/unit/test_w1447_closestatus.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1448 | 链内产物自动登记（判据从人工清单换成步骤副作用） | 4bc55938450cc6509df11121b08d32e6e951ff8b | W1448 | **已收官**（git 反填） | 本会话（W1448） | scripts/chain_sync.py | 本会话（W1448） | scripts/chain_sync.py · scripts/batch_closeout.py · tests/unit/test_w1448_chain_autoreg.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1449 | backfill 清占位标记 + SSH 通道入 §八 + touches 入口归一 | 350eb5031c4d9633b973493be3f2d6cb27b3f17c | W1449 | **已收官**（git 反填） | 本会话（W1449） | scripts/preflight_check.py | 本会话（W1449） | scripts/preflight_check.py · scripts/ledger_backfill.py · tests/unit/test_preflight_touches.py · tests/unit/test_w1449_backfill_marker.py · docs/agent/MAINTAINING.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1450 | 清单命名根修 + touches 通配与无斜杠目录补漏 + 历史行订正 | 967837dcbe0cc3472020988f65e8d20bbc915fb9 | W1450 | **已收官**（git 反填） | 本会话（W1450） | scripts/batch_closeout.py | 本会话（W1450） | scripts/batch_closeout.py · scripts/preflight_check.py · tests/unit/test_preflight_touches.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1451 | git/并发面收尾：登记面归一 + 分派逻辑可测化 + Backlog 对账 | be54d7433311c92e481525e799eb625c399e01f1 | W1451 | **已收官**（git 反填·Backlog 对账已执行） | 本会话（W1451） | scripts/preflight_check.py | 本会话（W1451） | scripts/preflight_check.py · tests/unit/test_preflight_touches.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1452 | 级联面收尾（一）：各步产物面预注册表搭建 | 2cf695e223321357dc802e10316147f43573b778 | W1452 | **已收官**（git 反填） | 本会话（W1452） | scripts/batch_closeout.py | 本会话（W1452） | scripts/batch_closeout.py · scripts/output/closeout_step_artifacts.json · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1453 | 级联 6 条全部落地（#11–#16：版本坑 / 落盘∩add / 行尾 / 登记面 / 注释特征串 / 开批预约） | bd0ea5d868e4d6b37514a868603fdb0c87b51d64 | W1453 | **已收官**（git 反填） | 本会话（W1453） | scripts/batch_closeout.py | 本会话（W1453） | scripts/preflight_check.py · scripts/batch_closeout.py · scripts/bump_version.py · tests/unit/test_w1453_cascade_guards.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1454 | 流程协作面（一）：#20–#25 六条存量守卫 | 799bc1e280d8ed8f21284448637637b58735046b | W1454 | **已收官**（git 反填） | 本会话（W1454） | tests/unit/test_w1454_process_guards.py | 本会话（W1454） | tests/unit/test_w1454_process_guards.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1455 | 流程协作面（二）：取号口径根修 + 占号位置 + 级联幂等 + 钩子生效 | 295dbeb83bac3b03c66b03718cfda6e325e7acd4 | W1455 | **已收官**（git 反填） | 本会话（W1455） | scripts/reserve_w.py | 本会话（W1455） | scripts/reserve_w.py · tests/unit/test_w1455_mechanism_guards.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1456 | 流程协作面（三）：七条收尾（改动集含已提交 + 六条守卫） | d58c3a3f771b65cc4bd3b42d24e87966ac9d3663 | W1456 | **已收官**（git 反填） | 本会话（W1456） | scripts/guardrails/check_changed.sh | 本会话（W1456） | scripts/guardrails/check_changed.sh · tests/unit/test_w1456_process_guards3.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1457 | B 类收尾：数据可信度 3 + CSS 视觉 4 + JS CSP 5（10 组判据） | faf445ce711848e70f4b4c8fbda6924402c458cd | W1457 | **已收官**（git 反填） | 本会话（W1457） | tests/unit/test_w1457_remaining_guards.py | 本会话（W1457） | tests/unit/test_w1457_remaining_guards.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1458 | 方案：A 类核验 + 形态字段 + C 类可判据挑选 | 53ee6aa92a3f18a0fe2597a0acbbb669f3a133f3 | W1458 | **已收官**（git 反填） | 本会话（W1458） | docs/11-方案报告/治理与核查/w1458-方案-A类核验与形态字段.md | 本会话（W1458） | docs/11-方案报告/治理与核查/w1458-方案-A类核验与形态字段.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1459 | A 类 41 条守卫核验（只核验不补测） | 5fdbc19c012f51fe90818237c5ea3b6acf94af80 | W1459 | **已收官**（git 反填） | 本会话（W1459） | docs/11-方案报告/治理与核查/w1459-A类守卫核验表.md | 本会话（W1459） | docs/11-方案报告/治理与核查/w1459-A类守卫核验表.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1460 | A 类补测：13 项处置 + 幽灵补齐 + 3 条判据化 | 04d0f889eaa341915b54591ed2c7df722f80e6ef | W1460 | **已收官**（git 反填） | 本会话（W1460） | tests/unit/test_w1460_a_class_backfill.py | 本会话（W1460） | scripts/batch_screenshots.js · tests/unit/test_w1460_a_class_backfill.py · docs/11-方案报告/治理与核查/w1460-A类补测处置表.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1461 | L48 条目订正 + L23 两处判据化（jscheck 步入推送链） | f0d6c0335b9038972946fd4c0a04f8534d517432 | W1461 | **已收官**（git 反填） | 本会话（W1461） | scripts/pre_push_gate.py | 本会话（W1461） | scripts/pre_push_gate.py · docs/agent/pitfalls-topics/flow-collab.md · tests/unit/test_w1461_pitfall_backfill.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1462 | 形态字段回填：8 处锚点与降级写进坑表 | eb261b64cd20d58103dc05b3a3d6d95d7d6ea9c0 | W1462 | **已收官**（git 反填） | 本会话（W1462） | docs/agent/pitfalls-topics/flow-collab.md | 本会话（W1462） | docs/agent/pitfalls-topics/css-visual.md · docs/agent/pitfalls-topics/flow-collab.md · docs/agent/pitfalls-topics/git-concurrency.md · tests/unit/test_w1462_forms_backfilled.py · scripts/output/_w1462_backfill_forms.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1463 | C 类去重与落地：30 条 → 27 重合 / 1 判据化 / 2 不做 | 49644c7a1f7f57e1048ae00d6a246598d192cadc | W1463 | **已收官**（git 反填） | 本会话（W1463） | tests/unit/test_w1463_c_class_dedup.py | 本会话（W1463） | tests/unit/test_w1463_c_class_dedup.py · docs/agent/pitfalls-topics/cascade-changelog.md · docs/11-方案报告/治理与核查/w1463-C类去重与落地.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1464 | C 类 27 条重合项回填形态字段 | 86ee6145e9bdae81448192798f85c51b402874ed | W1464 | **已收官**（git 反填） | 本会话（W1464） | docs/agent/pitfalls-topics/flow-collab.md | 本会话（W1464） | docs/agent/pitfalls-topics/cascade-changelog.md · docs/agent/pitfalls-topics/css-visual.md · docs/agent/pitfalls-topics/data-trust.md · docs/agent/pitfalls-topics/flow-collab.md · docs/agent/pitfalls-topics/git-concurrency.md · docs/agent/pitfalls-topics/js-csp-runtime.md · tests/unit/test_w1464_c_class_backfill.py · scripts/output/_w1464_backfill_c_class.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1465 | spec 文件行 token 实存校验（前移到 cascade precheck） | bd690f4af82c9e1d6527f44aeaffeea880dc6159 | W1465 | **已收官**（git 反填） | 本会话（W1465） | scripts/batch_cascade.py | 本会话（W1465） | scripts/batch_cascade.py · tests/unit/test_w1465_spec_file_tokens.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1466 | E-201 根治：CJK 路径 git 取数面补 quotepath（T0 五次复发） | b7337e5791e7db485d2c497a83eda5ba7bc8492e | W1466 | **已收官**（git 反填） | 本会话（W1466） | scripts/ci_sim.py | 本会话（W1466） | scripts/batch_cascade.py · scripts/check_lfs_text_purity.py · scripts/check_public_repo_secrets.py · scripts/ci_sim.py · tests/unit/test_w1466_git_quotepath.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1467 | 回退 W1466 宽口径 + 两处文档脱敏 | b4f291ea621ab104e563659457c49d7eb7b57410 | W1467 | **已收官**（git 反填） | 本会话（W1467） | scripts/check_public_repo_secrets.py | 本会话（W1467） | scripts/check_public_repo_secrets.py · docs/11-方案报告/审查与评审/全量对抗审查报告-2026-10-16.md · docs/11-方案报告/审查与评审/方法论审查报告-2026-11-25.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1468 | 中文路径盲区补齐 + E-201 闭环（扫描覆盖率判据） | d9e326cd895c1fbc7c0caa7ef94b261ef90abd5d | W1468 | **已收官**（git 反填） | 本会话（W1468） | tests/unit/test_w1468_scan_coverage.py | 本会话（W1468） | docs/agent/pitfalls-topics/flow-collab.md · tests/unit/test_w1468_scan_coverage.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1469 | 取证枚举四陷阱判据化（①③④可判·②无机器判据） | b9f8c55f58f15f199e7760d269968a7e785319ad | W1469 | **已收官**（git 反填） | 本会话（W1469） | tests/unit/test_w1469_forensics_traps.py | 本会话（W1469） | docs/agent/pitfalls-topics/flow-collab.md · tests/unit/test_w1469_forensics_traps.py · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1470 | 坑表锚点抽查（38 条清单）+ 四陷阱处理说明 | 082468ef719828e2055f1823514345f117a7aba5 | W1470 | **已收官**（git 反填） | 本会话（W1470） | docs/11-方案报告/治理与核查/w1470-坑表锚点抽查清单.md | 本会话（W1470） | docs/11-方案报告/治理与核查/w1470-坑表锚点抽查清单.md · docs/11-方案报告/治理与核查/w1469-四陷阱处理说明.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1471 | 坑表锚点全量核验（435 条·4 真失效） | — | W1471 | **已收官**（hash 待下批反填） | 本会话（W1471） | docs/11-方案报告/治理与核查/w1471-坑表锚点全量核验.md | 本会话（W1471） | docs/11-方案报告/治理与核查/w1471-坑表锚点全量核验.md · docs/agent/pitfalls-topics/cascade-changelog.md · docs/agent/pitfalls-topics/data-trust.md · docs/agent/pitfalls-topics/js-csp-runtime.md · docs/agent/pitfalls-topics/flow-collab.md · docs/11-方案报告/README.md · docs/00-导读/W批次编号对账表.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
