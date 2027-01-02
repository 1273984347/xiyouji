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

- **W286**：非批次主张登记——PR #194 解冲突提交主题首个 W 形态 token 为退役脚本名 `w286_merge_yuanwen_shendu.py` 的自锁墓碑引用（历史批次号作脚本名前缀），非新批次认领；按 D2 登记豁免 doc-sync C4 提交-版段对账，不占号、不落版段。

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





| W1483 | Harness 队列③：归因合格判定批（28 场景回放·D1-D6 后复测）+ CSP adapter 扩面（若判定合格） | d0a24a36a | W1483 | **已收官**（d0a24a36a·git 反填·共 1 笔·P-43-01） | 本会话（W1483） | — | 本会话（W1483） | — |
| W1484 | Lv.4-1 双Agent手动接力：三 schema（findings/handoff/verification）+ 协议校验器 + 真实任务 T7 跑通（审查→修复→复验） | 989d2d2e6 | W1484 | **已收官**（989d2d2e6·git 反填·共 1 笔·P-43-01） | 本会话（W1484） | — | 本会话（W1484） | scripts/a11y_audit.py · tests/unit/test_a11y_audit.py · docs/agent/agent-relay-protocol.md · scripts/agent_protocol.py |
| W1485 | Lv.4-2 协同协议化：agent_relay 调度器（选角色/传契约/记录状态）+ 任务记忆与项目记忆分区 + 换实现实测（scripted verifier 换 Agent） | 1ee3e49aa | W1485 | **已收官**（1ee3e49aa·git 反填·共 1 笔·P-43-01） | 本会话（W1485） | — | 本会话（W1485） | docs/agent/agent-relay-protocol.md · scripts/agent_relay.py |
| W1486 | T10 清偿：_extract_css_rules 嵌套 at-rule 解析（@media 断点内低对比规则不漏检）+ @media 必红单测 + 全站 a11y 误报核验 | 83d28e7e9 | W1486 | **已收官**（83d28e7e9·git 反填·共 1 笔·P-43-01） | 本会话（W1486） | — | 本会话（W1486） | scripts/a11y_audit.py · tests/unit/test_a11y_audit.py |
| W1487 | 依赖安全修复：落地 chore/dep-audit-49890800583 的 lockfile 变更（agent-web vite critical→0 / desktop semver 7.8.6） | 9591dc745 | W1487 | **已收官**（9591dc745·git 反填·共 1 笔·P-43-01） | 本会话（W1487） | — | 本会话（W1487） | xiyouji-agent-web/package-lock.json · xiyouji-desktop/package-lock.json |
| W1488 | Lv.4-3 小规模集群与治理：第四角色沉淀（sediment.v1）+ 审批缝隙（Governor approve）+ 冲突仲裁（govern）+ 成本上限 + 多批 run list | ad1a5da20 | W1488 | **已收官**（ad1a5da20·git 反填·共 1 笔·P-43-01） | 本会话（W1488） | — | 本会话（W1488） | scripts/agent_relay.py · scripts/agent_protocol.py · docs/agent/agent-relay-protocol.md |
| W1489 | Lv.5-1 窄场景自修正候选回路：内部链接断链观察→诊断→候选 patch→验证→审批缝隙（只写 run 目录·不自动写正文/数据） | 578e5987d | W1489 | **已收官**（578e5987d·git 反填·共 1 笔·P-43-01） | 本会话（W1489） | — | 本会话（W1489） | scripts/selfheal_loop.py · tests/unit/test_selfheal_loop.py · docs/agent/agent-relay-protocol.md |
| W1490 | Lv.5-1 落地 W1489 候选（06-文献 4 断链应用）+ 窄场景扩面（02-大纲与规划 3 断链实测候选） | 7541762ad | W1490 | **已收官**（7541762ad·git 反填·共 1 笔·P-43-01） | 本会话（W1490） | — | 本会话（W1490） | scripts/selfheal_loop.py |
| W1491 | Lv.5-1 落地 02-大纲与规划 3 行候选（approve+apply 3→0）+ S4 本地独立 Git 仓纳管确认（无 remote·公开仓零暴露）+ 推送 W1490 复核 CI | 72dae7dff | W1491 | **已收官**（72dae7dff·git 反填·共 1 笔·P-43-01） | 本会话（W1491） | — | 本会话（W1491） | docs/agent/agent-relay-protocol.md |
| W1492 | CI 红根修：治理门禁台账路径判据去磁盘兜底（local-only 目录不再本地绿 CI 红）+ 降级本地改登实存 tracked 路径 + W1490/W1491 文件清单改正 | e3a7fc350 | W1492 | **已收官**（e3a7fc350·git 反填·共 1 笔·P-43-01） | 本会话（W1492） | — | 本会话（W1492） | scripts/check_governance_docs.py · tests/unit/test_check_governance_docs.py · docs/00-导读/W批次编号对账表.md |
| W1493 | 停 Lv.5-1 扩面（允许根冻结 + 冻结守卫单测）+ Lv.5-2 受控扩面闭环设计草案（三待决问题推荐/最小实施包/拍板清单）+ T8 清偿（W1482 现役段 L-25 失真表述订正） | d93f3ca65 | W1493 | **已收官**（d93f3ca65·git 反填·共 1 笔·P-43-01） | 本会话（W1493） | — | 本会话（W1493） | docs/agent/agent-relay-protocol.md · tests/unit/test_selfheal_loop.py · CHANGELOG.md · scripts/selfheal_loop.py |
| W1494 | Lv.5-2 最小包实施：治理黑名单最小权限 + manifest 多候选审批（逐文件双 sha）+ apply 后校验/回滚 revert + 停线指标 stats（10 候选≥2 误报停线）；D2 双轨细则写入协议 §10.7 待拍板 | e3a2f2924 | W1494 | **已收官**（e3a2f2924·git 反填·共 1 笔·P-43-01） | 本会话（W1494） | — | 本会话（W1494） | scripts/selfheal_loop.py · tests/unit/test_selfheal_loop.py · docs/agent/agent-relay-protocol.md |
| W1495 | Lv.5-2 D2 双轨落地：git check-ignore 自动定轨（report/manifest/verify/approve 标注+verify 防篡改）+ 混轨拒绝 + B 轨 apply --track local 二次确认 + 单测 19→23 | 34bec61b3 | W1495 | **已收官**（34bec61b3·git 反填·共 1 笔·P-43-01） | 本会话（W1495） | — | 本会话（W1495） | scripts/selfheal_loop.py · tests/unit/test_selfheal_loop.py · docs/agent/agent-relay-protocol.md |
| W1496 | Backlog 对账（W1451 后 44 批触发·W1476-W1495 超 25 批 WARN）修复 W1473 滞留行 + 锚点漂移诊断预扫（允许根 32 断锚·27 唯一候选·5 人工）+ T1 场景建议（市井首做） | 49c010124 | W1496 | **已收官**（49c010124·git 反填·共 1 笔·P-43-01·Backlog 对账已执行） | 本会话（W1496） | — | 本会话（W1496） | HANDOVER.md · docs/agent/agent-relay-protocol.md · docs/00-导读/W批次编号对账表.md |
| W1497 | T12 批准落地：锚点漂移诊断类（同文件 #fragment 高置信唯一）+ 实时候选 32 断锚中处理 27 高置信 + 5 人工留白 | 47b0d94aa | W1497 | **已收官**（47b0d94aa·git 反填·共 1 笔·P-43-01） | 本会话（W1497） | — | 本会话（W1497） | scripts/selfheal_loop.py · tests/unit/test_selfheal_loop.py · docs/agent/agent-relay-protocol.md |
| W1498 | T1 市井单文档提质：明代市井百态对照专题扩写（新增引文/市井信息层/女性边缘/史料限度 + 专题互链） | 42da0d4cd | W1498 | **已收官**（42da0d4cd·git 反填·共 1 笔·P-43-01） | 本会话（W1498） | — | 本会话（W1498） | docs/04-文化与历史背景/明代市井百态对照专题.md |
| W1499 | T1 版本演变补遗外证补强：新增五条外证分级表 + 学术索引链接（V02/V03/A01/A02/A04/A10/T10）+ 限度声明 | 3a638c398 | W1499 | **已收官**（3a638c398·git 反填·共 1 笔·P-43-01） | 本会话（W1499） | — | 本会话（W1499） | docs/04-文化与历史背景/版本演变补遗-平话层.md |
| W1500 | T12 人工 5 处锚点收口：TOC 锚点/目录文字与标题对齐 4 处 + T137 补真实附录（第 48 门禁 C03 根修） + 协议 §11.4 回填（docs/11-方案报告 断锚 5→0） | c1a353587 | W1500 | **已收官**（c1a353587·git 反填·共 1 笔·P-43-01） | 本会话（W1500） | — | 本会话（W1500） | docs/agent/agent-relay-protocol.md |
| W1501 | T1 海禁单文档提质：明代海禁政策对照专题补精确引文/四家史料互补盲区/史料出处与限度/索引落链/术语与元信息 + 互链；卫所按同标准排下一批 | a7062584d | W1501 | **已收官**（a7062584d·git 反填·共 1 笔·P-43-01） | 本会话（W1501） | — | 本会话（W1501） | docs/04-文化与历史背景/明代海禁政策对照专题.md |
| W1502 | T1 卫所单文档提质：明代卫所制度对照专题补精确引文/四家视角盲区/军情信息层/卫所边缘人群/史料限度/术语表/互链/元信息 + 海禁引文复核记录 | 77a8cabb0 | W1502 | **已收官**（77a8cabb0·git 反填·共 1 笔·P-43-01） | 本会话（W1502） | — | 本会话（W1502） | docs/04-文化与历史背景/明代卫所制度对照专题.md |
| W1503 | T1 科举轻整理（元信息v2/术语规范词孙悟空/史料限度）+ T1 销号 | 53d9dd2fe | W1503 | **已收官**（53d9dd2fe·git 反填·共 1 笔·P-43-01） | 本会话（W1503） | — | 本会话（W1503） | docs/04-文化与历史背景/明代科举制度对照专题.md · TODOS.md · HANDOVER.md |
| W1504 | pitfalls 补 2 条坑（reader 全量重建抹 CSP / 生成物 RSS 未暂存 C4-f·W1503 实证） | 4cb48d849 | W1504 | **已收官**（4cb48d849·git 反填·共 1 笔·P-43-01） | 本会话（W1504） | — | 本会话（W1504） | pitfalls.md · docs/agent/archive-criteria/pitfalls-topics/git-concurrency.md · docs/agent/archive-criteria/pitfalls-topics/flow-collab.md · TODOS.md · HANDOVER.md |
| W1505 | T3 引用缺口清单：双轴扫描工具与取证报告（链接口径与结构化实体口径甄别） | 477ddcdcd | W1505 | **已收官**（477ddcdcd·git 反填·共 1 笔·P-43-01） | 本会话（W1505） | — | 本会话（W1505） | TODOS.md · HANDOVER.md · docs/11-方案报告/计划方案 |
| W1506 | T3 销号：TODOS 删除 T3 行（引用缺口清单归零判据满足），结论落 HANDOVER/CHANGELOG | b36d48d69 | W1506 | **已收官**（b36d48d69·git 反填·共 1 笔·P-43-01） | 本会话（W1506） | — | 本会话（W1506） | TODOS.md · HANDOVER.md |
| W1507 | T2 销号：删除 TODOS §二 T2 行（已完成·W1473 查证），结论落 HANDOVER/CHANGELOG | b0a385d62 | W1507 | **已收官**（b0a385d62·git 反填·共 1 笔·P-43-01） | 本会话（W1507） | — | 本会话（W1507） | TODOS.md · HANDOVER.md |
| W1508 | Lv.4-2 字面对齐小批：trace_id 可选字段 + blocked 语义映射 + max_tokens/max_minutes 预算（只列改动面与判据，待用户确认后施工） | de8772efe | W1508 | **已收官**（de8772efe·git 反填·共 1 笔·P-43-01） | 本会话（W1508） | — | 本会话（W1508） | scripts/agent_protocol/*.schema.json · scripts/agent_relay.py · docs/agent/agent-relay-protocol.md · TODOS.md · HANDOVER.md |
| W1509 | 存量代码体检首批：ESLint 配置修复（ignores/ecmaVersion/globals）+ tests 3 条 ruff 清偿与 CI ruff 检查面扩到 tests/mcp-server | ab8c1516f | W1509 | **已收官**（ab8c1516f·git 反填·共 1 笔·P-43-01） | 本会话（W1509） | — | 本会话（W1509） | eslint.config.mjs · .github/workflows/ci.yml · Makefile · tests/unit/test_archive_segments_plan_scope.py · tests/unit/test_w1116_selfcheck_gates.py · tests/unit/test_w1333_a1_crossref.py |
| W1510 | agent-web 权限桥单测 + useChat 行为测试 + 死代码清理（errors 两个死类与未引用 PermissionDialog 组件） | a2ada615c | W1510 | **已收官**（a2ada615c·git 反填·共 1 笔·P-43-01） | 本会话（W1510） | — | 本会话（W1510） | xiyouji-agent-web/server/permissions.ts · xiyouji-agent-web/server/errors.ts · xiyouji-agent-web/package.json · xiyouji-agent-web/server/permissions.test.ts · xiyouji-agent-web/src/hooks/useChat.test.tsx |
| W1511 | 存量小批：inject 脚本公共注入器与 freeze_gate 基线读取去重 + 桌面端 paths/logger 纯函数单测 | 25d177172 | W1511 | **已收官**（25d177172·git 反填·共 1 笔·P-43-01） | 本会话（W1511） | — | 本会话（W1511） | scripts/inject_rum.py · scripts/inject_visit_log.py · scripts/lib/freeze_gate.py · scripts/check_chart_degrade.py · scripts/check_en_data_source.py · scripts/check_fallback_fidelity.py |
| W1512 | 存量收尾批：搜索语料载荷拆分至 text-search-corpus.js + tests 辅助函数去重 + 桌面端 semver 7.8.6 安全覆盖（Dependabot #113） | f5c19a85f | W1512 | **已收官**（f5c19a85f·git 反填·共 1 笔·P-43-01） | 本会话（W1512） | — | 本会话（W1512） | site/static/js/text-search-app.js · site/static/js/text-search-corpus.js · site/data/text-search.html · site/en/text-search.html · scripts/sync_search_corpus.py · scripts/check_capacity_budget.py · xiyouji-desktop/package.json · xiyouji-desktop/package-lock.json |
| W1513 | W1513 对抗审查（W1480 后 32 批触发）+ TODOS 删除 T4 治理移植待办 | 6474def9d | W1513 | **已收官**（6474def9d·git 反填·共 1 笔·对抗审查已派发） | 本会话（W1513） | — | 本会话（W1513） | TODOS.md · HANDOVER.md · docs/00-导读/W批次编号对账表.md |
| W1514 | 对抗审查模板迭代机械化：动态上下文生成（--emit-prompt）+ 模板校准戳门禁（20 WARN/40 FAIL）+ 模板占位符与契约回写 + 单测 | 341b57652 | W1514 | **已收官**（341b57652·git 反填·共 2 笔·P-43-01） | 本会话（W1514） | — | 本会话（W1514） | scripts/check_audit_trigger.py · scripts/preflight_check.py · tests/unit/test_audit_trigger.py · docs/agent/adversarial-audit-prompt.md · TODOS.md · HANDOVER.md · docs/00-导读/W批次编号对账表.md |
| W1515 | 第 161 篇工作复盘与优化分析报告（覆盖 W1481-W1514·34 批·T1/T2 触发）：队列清偿与 Lv.4-5 治理 + 内容提质与引用销号 + 存量体检 4 批 + 模板迭代机械化 | 05865fe51 | W1515 | **已收官**（05865fe51·git 反填·共 1 笔·P-43-01） | 本会话（W1515） | — | 本会话（W1515） | TODOS.md · HANDOVER.md · docs/00-导读/W批次编号对账表.md · scripts/output/_w1515_spec.json |
| W1516 | 角色模板同族机械化：closeout/reconcile/text-audit 三模板接校准戳与动态上下文生成 --emit-role-prompt + 多模板校准门禁 + 单测 | 22ee13ac1 | W1516 | **已收官**（22ee13ac1·git 反填·共 1 笔·P-43-01） | 本会话（W1516） | — | 本会话（W1516） | scripts/check_audit_trigger.py · tests/unit/test_audit_trigger.py · docs/agent/closeout-agent-prompt.md · docs/agent/reconcile-agent-prompt.md · docs/agent/text-audit-agent-prompt.md · TODOS.md · HANDOVER.md · docs/00-导读/W批次编号对账表.md |
| W1517 | 周期运维到期机械化：新增 check_periodic_ops.py 解析周期清单到期日 + preflight 逾期 WARN/超期硬拦 + HANDOVER PG 演练阻塞登记 + 单测 | b195d1378 | W1517 | **已收官**（b195d1378·git 反填·共 1 笔·P-43-01） | 本会话（W1517） | — | 本会话（W1517） | scripts/check_periodic_ops.py · tests/unit/test_check_periodic_ops.py · scripts/preflight_check.py · docs/agent/periodic-ops-checklist.md · HANDOVER.md · TODOS.md · docs/00-导读/W批次编号对账表.md |
| W1518 | 归档健康清理 + 人物出场双源判据：CHANGELOG-ARCHIVE 二级分卷 + archive README 段目录组行 + 第 85 槽 check_character_appearance_sync | 6f3c45203 | W1518 | **已收官**（6f3c45203·git 反填·共 1 笔·P-43-01） | 本会话（W1518） | — | 本会话（W1518） | scripts/check_character_appearance_sync.py · tests/unit/test_check_character_appearance_sync.py · scripts/verify_delivery.py · docs/agent/gates.md · docs/00-导读/文档规范.md |
| W1519 | 脚本去重第二批：三份 CLI 骨架接 cli_main + 仓库根查找/台账读取/内容文件枚举/guardrails 文件扫描收敛共享实现 | 894a79b49 | W1519 | **已收官**（894a79b49·git 反填·共 1 笔·P-43-01） | 本会话（W1519） | — | 本会话（W1519） | scripts/utils/gate_common.py · scripts/check_csp_drift.py · scripts/check_css_var_selfref.py · scripts/check_powershell_parse.py · scripts/mutation_lab.py · scripts/risk_precheck.py · scripts/guardrails/file_scan.py · scripts/guardrails/check_nested_comprehension.py · scripts/guardrails/once_call.py · scripts/check_audit_trigger.py · scripts/check_backlog_review.py · scripts/check_frontmatter.py · scripts/check_glossary.py · tests/unit/test_w1519_script_dedup.py |
| W1520 | 治理精简第一批：RULES 退役迁档 + AGENTS 退役铁律删除 + 零引用模板与孤儿脚本归档 + relay-runs 出库 + CI 工作流收编与依赖门禁归一 | 10ca1140b | W1520 | **已收官**（10ca1140b·git 反填·共 1 笔·P-43-01） | 本会话（W1520） | — | 本会话（W1520） | AGENTS.md,docs/agent/gates.md,docs/agent/MAINTAINING.md,docs/00-导读/文档规范.md,scripts/verify_delivery.py,scripts/check_repo_layout.py,scripts/check_claude_md.py,scripts/selfheal_loop.py,scripts/check_no_brand_refs.py,.github/workflows/README.md,.github/workflows/perf.yml,.github/workflows/dependency-review.yml,.github/workflows/ci.yml,.github/workflows/security.yml,.github/workflows/ci-sim.yml |
| W1521 | 治理精简第二批：目录文档双轨退役（gen_folder_docs 与第 45 槽）+ 必刷面清零 + 级联 10→4 面（辅助 4 版本行与旁文档与 file-index 退役）+ 六文档同步收敛核心 2 | 6b10b80ee | W1521 | **已收官**（6b10b80ee·git 反填·共 1 笔·P-43-01） | 本会话（W1521） | — | 本会话（W1521） | AGENTS.md,docs/agent/gates.md,docs/agent/MAINTAINING.md,docs/00-导读/文档规范.md,scripts/verify_delivery.py,scripts/batch_cascade.py,scripts/batch_closeout.py,scripts/check_governance_docs.py,scripts/preflight_check.py,scripts/check_doc_sync.py,scripts/check_index_health.py,scripts/rebuild_section.py,scripts/bump_version.py,scripts/archive_segments.py,scripts/check_repo_layout.py,.github/workflows/README.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md |
| W1522 | 治理精简第三批：gates.md 表格化叙事迁档 + 同族门禁深并（顶段解析单源化 + 存在性四查收敛 + 槽数对账两向化 + CSP 分档） | 0eff6e5d1 | W1522 | **已收官**（0eff6e5d1·git 反填·共 1 笔·P-43-01） | 本会话（W1522） | — | 本会话（W1522） | docs/agent/gates.md,scripts/verify_delivery.py,scripts/ci_sim.py,scripts/check_doc_sync.py,scripts/check_governance_docs.py,scripts/utils/gate_common.py,scripts/check_claude_md.py,docs/agent/MAINTAINING.md,AGENTS.md,docs/00-导读/文档规范.md |
| W1523 | 批次机械减负：台账 hash 列退役物理反填改为 git 反查显示 + spec.file_index_rows 从 git diff 自动生成（batch_cascade --autodraft） | 5bd36f333e863fb05cbaa0e85f388207d73e9abf | W1523 | **已收官**（git 反填） | 本会话（W1523） | — | 本会话（W1523） | scripts/batch_closeout.py,scripts/preflight_check.py,scripts/release_prep.py,scripts/batch_cascade.py,scripts/ledger_backfill.py,scripts/utils/gate_common.py,docs/10-方法论沉淀/批次交付流水线.md,docs/00-导读/文档规范.md,docs/agent/gates.md,AGENTS.md |
| W1524 | 批次机械减负续：C4-f 降级 NOTE（推前闸门干净断言+51 槽+autodraft 三层覆盖）+ CHANGELOG 文件行收敛关键手工件 | 474e099e1ffaffc21fede4fd708fd8ce8891a964 | W1524 | **已收官**（git 反填） | 本会话（W1524） | — | 本会话（W1524） | scripts/check_doc_sync.py,docs/agent/gates.md,docs/00-导读/文档规范.md,AGENTS.md |
| W1525 | 批次机械减负三：认领前自动腾窗 + 收官链计时落盘 + HANDOVER 零段指针化 + W1524 叙事回写 | 1de0aedc48ade4d81a3ff567a96034c2bf9f82d8 | W1525 | **已收官**（git 反填） | 主会话（W1525） | — | 本会话（W1525） | scripts/ledger_backfill.py,scripts/archive_ledger_rows.py,scripts/batch_closeout.py,tests/unit/test_w1525_ledger_slide.py,tests/unit/test_w1525_closeout_timing.py,tests/unit/test_w1391_tool_batch.py,tests/unit/test_w1114_version_surface.py,HANDOVER.md,CHANGELOG.md,scripts/output/_w1524_spec.json,docs/00-导读/W批次编号对账表.md |
| W1526 | 慢步治理：漏三件机理根因 + verify 并行化 + pytest xdist + mutation 分桶 + 缓存模式推广 | 180f05cefd13d7d55ab094bb4812617c70f06e88 | W1526 | **已收官**（git 反填） | 主会话（W1526） | — | 本会话（W1526） | TODOS.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,scripts/verify_delivery.py,scripts/pre_push_gate.py,scripts/batch_closeout.py,scripts/mutation_lab.py |
| W1527 | 安全小批：Pillow CVE ignore-with-expiry + agent-web parse5 --force 升级实测 | f7c92c8557fc69218c7e8fdaf034f36d926cc4b8 | W1527 | **已收官**（git 反填） | 主会话（W1527） | — | 本会话（W1527） | .github/workflows/ci.yml,xiyouji-agent-web/package-lock.json,TODOS.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md |
| W1528 | 第 162 期复盘批：T1 复盘报告（W1515-W1527）+ T4 豁免簿盘点 + Backlog 对账 | 622bfb46f35b9e4faeee372d706d0702f807ed95 | W1528 | **已收官**（git 反填·Backlog 对账已执行） | 主会话（W1528） | — | 本会话（W1528） | TODOS.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,docs/11-方案报告 |
| W1529 | PG 恢复演练落地：backup.sh -X stream 根修 + 演练通过 + 周期清单回填 | 83362a3aeed2390cafe45132fd3ea6cb8dc7d6bc | W1529 | **已收官**（git 反填） | 主会话（W1529） | — | 本会话（W1529） | xiyouji-agent-web/deploy/pg/bin/backup.sh,xiyouji-agent-web/deploy/pg/README.md,docs/agent/periodic-ops-checklist.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md |
| W1530 | T7 余量：①verify 段间并行（编排器普查+改造）+ ③mutation 重设计（per-spec 副本/分桶） | 9a86cb2dcfa12eb17cafbd4dcfc4941c119e5482 | W1530 | **已收官**（git 反填） | 主会话（W1530） | — | 本会话（W1530） | scripts/verify_delivery.py,scripts/mutation_lab.py,scripts/batch_closeout.py,tests/unit,HANDOVER.md,docs/00-导读/W批次编号对账表.md |
| W1531 | 前提审计清偿：T9 三条裸前提机判化（①pre-push 树指纹闸+FAST_GATES 补第73槽 ②preflight ahead 检 ③closestatus 模板字样根修+存量8行清洗）+ T10 三处文档订正（HANDOVER agent-web 前提注/AGENTS 步序/gates 页数） | 601221bf1ca354a117e6afa018a27301fc818f1b | W1531 | **已收官**（git 反填） | 本会话（W1531） | — | 本会话（W1531） | scripts/preflight_check.py,scripts/pre_push_gate.py,scripts/batch_closeout.py,scripts/ci_sim.py,.githooks/pre-push,AGENTS.md,HANDOVER.md,docs/agent/gates.md,TODOS.md,tests/unit,CHANGELOG.md |
| W1532 | 两观察项根治：R3 CHANGELOG 状态行死字段（closestatus 翻本批状态行+联动 gen_rss+check_doc_sync 顶段终态对拍+W1530 现役段订正）+ 第 73 槽口径消歧（输出注+gates 口径句） | 29c2467f48fa9013f6e5df24d565632c1e070bac | W1532 | **已收官**（git 反填） | 本会话（W1532） | — | 本会话（W1532） | scripts/batch_closeout.py,scripts/check_doc_sync.py,scripts/check_reader_rss_fresh.py,scripts/ledger_backfill.py,docs/agent/gates.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,site/rss.xml,TODOS.md,HANDOVER.md,tests/unit |
| W1533 | Rust 分层渐进改造·阶段 0 剖析证伪 Go 51.7% + 阶段 1 前置取证 P-01 阻塞 | e4a38d6ff | W1533 | **已收官**（e4a38d6ff·git 反填·共 3 笔·P-43-01） | 本会话（W1533） | — | 本会话（W1533） | — |
| W1534 | Dependabot 9 项按 dependency-audit.yml 口径处理：安全修复与残余跨 major 面登记 | 5a8bda83384ba63b19e8f7306df83dd8d456ff18 | W1534 | **已收官**（git 反填） | 本会话（W1534） | — | 本会话（W1534） | — |
| W1535 | 四份模板统一复核并刷新校准戳至 W1534（治理精简/单笔收官/归档全卷/安全依赖/Rust 双轨检查项回写） | c068369c84326b5dd763b376f3dd4c9bbc779fc8 | W1535 | **已收官**（git 反填） | 本会话（W1535） | — | 本会话（W1535） | docs/agent/adversarial-audit-prompt.md · docs/agent/closeout-agent-prompt.md · docs/agent/reconcile-agent-prompt.md · docs/agent/text-audit-agent-prompt.md |
| W1536 | W1536 对抗审查（W1513 后 22 批触发）+ 审查发现修复：P1 断链修复 + P2 五项根修 + 模板校准 W1536 | cc02670715e088061769c4c5d37c257645d2a56c | W1536 | **已收官**（git 反填·对抗审查已派发） | 本会话（W1536） | — | 本会话（W1536） | scripts/backfill_changelog.py · scripts/batch_closeout.py · scripts/batch_cascade.py · scripts/archive_segments.py · scripts/gen_archive_manifest.py · scripts/mutation_lab.py · docs/agent/adversarial-audit-prompt.md · docs/agent/periodic-ops-checklist.md · AGENTS.md · tests/unit/test_w1536_audit_fixes.py |
| W1537 | 三份角色模板校准戳同步 W1536（清偿最近审查批 W1536 > 校准戳 W1534 告警） | a3a1d275b185f59559cf3d44127871fa37ae43f8 | W1537 | **已收官**（git 反填） | 本会话（W1537） | — | 本会话（W1537） | docs/agent/closeout-agent-prompt.md · docs/agent/reconcile-agent-prompt.md · docs/agent/text-audit-agent-prompt.md · scripts/archive_segments.py · tests/unit/test_w1537_archive_unreleased_tail.py |
| W1538 | 唯一内容源与同步策略：原 docs/dataset/source 为唯一编辑源 + modernization/content 派生只读 + 引文修正回写源 + 漂移校验 | 3b406a2aab8992780a573d02405a271b60c0b694 | W1538 | **已收官**（git 反填） | 本会话（W1538） | — | 本会话（W1538） | modernization/CONTENT-SOURCE.md · modernization/tools/backwrite_source.py · modernization/tools/check_content_sync.py · modernization/tools/check_invariants.py · modernization/stats/invariants.json · modernization/README.md |
| W1539 | A 级瘦身批 1：scripts/output 无引用快照删除（先重算引用清单、保留被引用与动态产物） | 251dcdda9e8f7649e0d03eb4abe3fdc28bb754e6 | W1539 | **已收官**（git 反填） | 本会话（W1539） | — | 本会话（W1539） | scripts/output/ 无引用快照删除 · scripts/output/_w1539_refscan 临时脚本（删除） |
| W1540 | A 级瘦身批 2：源字体 + 截图 PNG 移出（git rm）并改写文档链接 | 07c4de80e64e1e1ea708519a53a8567f98c4f51b | W1540 | **已收官**（git 反填） | 本会话（W1540） | — | 本会话（W1540） | assets/fonts/ 源字体 · docs/11-方案报告 PNG · assets/design PNG · 链接改写 |
| W1541 | A 级瘦身收尾：scripts/output 剩余无引用历史快照 + NotoSansSC woff2 移出（24.03 MiB） | 2b840cfeb6061f7b917d921c193e8d55f5bb74a1 | W1541 | **已收官**（git 反填） | 本会话（W1541） | — | 本会话（W1541） | scripts/output/ 剩余无引用快照 · assets/fonts/source/NotoSansSC-*.woff2 · docs/00-导读/文档规范.md · assets/fonts/font-subset-guide.md |
| W1542 | B 级瘦身批 1：docs/11-方案报告 本体整体删除（8.59 MiB / 389 文件）并改写引用链接 | bd574a080fc545be72445abb4f3506c6f614c5be | W1542 | **已收官**（git 反填） | 本会话（W1542） | — | 本会话（W1542） | docs/11-方案报告/ 整体删除 · 外部引用改写 |
| W1543 | **已让号·号序倒挂**——本批（taste-skill 重设计规格落盘）原取号 W1543，但 W1544 已先落地 ⇒ 按「先落地者保留」让号，改用 **W1545** 继续；W1543 号未产生任何提交，不留空批 | — | — | **已让号**（号序倒挂·未产生提交·续作 W1545） | 本会话（W1543→W1545） | — | 本会话（W1545） | — |
| W1544 | B 级瘦身批 2：archive/ 整体删除（57.47 MiB / 1742 文件）+ 归档机制退役（滚动归档/腾窗/健康/manifest 对账） | bad7a6b981075579d1bff419b7e6644589eadb4f | W1544 | **已收官**（git 反填） | 本会话（W1544） | — | 本会话（W1544） | archive_segments/archive_ledger_rows/backfill/check_archive_health/gen_archive_manifest · 文档规范/AGENTS |
| W1545 | Taste-Skill 产品化重设计规格落盘：契约先行（统一契约四型 + 派生层单一落点 + 图表映射）+ 双品牌（zh catalogue / en switchboard）+ 模板化迁移（图表级 page spec + 10 archetype + build_pages 生成器） | 77dd15360 | W1545 | **已收官**（77dd15360·git 反填·共 1 笔·P-43-01） | 本会话（W1545） | — | 本会话（W1545） | docs/superpowers/specs/2026-12-26-taste-skill-product-redesign-design.md |
| W1546 | 契约层实施计划落盘（薄计划·契约/验收/对照/易错点 + 5 任务）+ 本批四条复发型教训入坑表正本（E-334~E-337·计数链 440→444） | 2f9819393 | W1546 | **已收官**（2f9819393·git 反填·共 1 笔·P-43-01） | 本会话（W1546） | — | 本会话（W1546） | docs/superpowers/plans/2026-12-26-contract-layer-implementation.md · docs/agent/archive-criteria/pitfalls-topics/{data-trust,cascade-changelog,flow-collab}.md |
| W1547 | 部署形态修订批：用户裁定「A：HTTP 优先 + 离线快照」⇒ 规格据裁定改写（§2.3 硬约束/§3.1 层次表+发布镜像层/§3.3 交付形态+部署映射/§4.2 spec asset 标识/§4.4 收尾链 1b·1c/§5.1 节奏/§5.3 门禁/§6 验收/§7 风险/§8 待裁定/§9 留痕）+ 补齐原缺 §6 验收与 §7 风险两节 + 治理口径同步（AGENTS 铁律 5 改题·README file:// 表述订正）+ 探针档案重采（SVG body/graphic 双口径 + 图例渲染复核） | c3d3dde32fb5ef2f26fb42dfa8721ab2ca8cf611 | W1547 | **已收官**（git 反填） | 本会话（W1547） | — | 本会话（W1547） | docs/superpowers/specs/2026-12-26-taste-skill-product-redesign-design.md · AGENTS.md · README.md · scripts/output/{svg_text_contrast,svg_text_contrast_graphic,chart-legend-render-audit}.json |
| W1548 | 契约层施工（按 W1546 实施计划 Task 1-5）：统一契约四型 schema + 45 份数据集记录级定型（偏离计划单型判定·W1548 根修）+ 契约化工具 + 契约门禁第 86 槽（13 项判据 + 9 类负样本自证）+ S5 契约漂移项 | 487f0278d | W1548 | **已收官**（487f0278d·git 反填·共 1 笔·P-43-01） | 本会话（W1548） | — | 本会话（W1548） | modernization/tools/contract_schema.py · modernization/tools/contract.py · modernization/tools/contract_map.json · modernization/tools/contract_expectations.json · modernization/tools/check_content_sync.py · modernization/content/contract/（45 件）· scripts/check_contract.py · scripts/verify_delivery.py · tests/unit/test_contract_schema.py · tests/unit/test_contract_tool.py · tests/unit/test_check_contract.py · docs/agent/gates.md · docs/00-导读/文档规范.md · docs/00-导读/统计口径说明.md · docs/superpowers/plans/2026-12-26-contract-layer-implementation.md |
| W1549 | Taste-Skill 重设计后续待办登记（T12 双品牌令牌 / T13 page spec + 生成器 + 四样板 / T14 发布镜像与快照门禁） | 560d80b29 | W1549 | **已收官**（560d80b29·git 反填·共 1 笔·P-43-01） | 本会话（W1549） | — | 本会话（W1549） | TODOS.md |
| W1550 | 待办登记批：T12 事项按用户要求改为明确行动指令（请按规格开始设计层施工——落地双品牌令牌 + charts.css + 弃用清单 + 运行全量门禁验证）·判据补第 ⑦ 项全量门禁实跑（--no-replay 核心全部通过）·**本批只登记待办·不施工** | 45f9ee879 | W1550 | **已收官**（45f9ee879·git 反填·共 2 笔·P-43-01） | 本会话（W1550） | — | 本会话（W1550） | TODOS.md |
| W1551 | INV-20 根因清偿：派生链接重定位契约 + 15 条归档断链清理·全仓 0 broken | ec980dcc0386746daa6b092b4a05455d478fe9af | W1551 | **已收官**（git 反填） | 本会话（W1551） | — | 本会话（W1551） | — |
| W1552 | once_call 薄包装内联 M1+M2+M4：删 3 个单调用点函数净减 13 行·145→142 | 5f1d651a494e62f2c9771f71dd499388a312b88b | W1552 | **已收官**（git 反填） | 本会话（W1552） | — | 本会话（W1552） | — |
| W1553 | T12 设计层双品牌令牌：tokens.css 升 [data-brand] 双分支（zh catalogue / en switchboard）+ charts.css 图表语法层 + 组件层 + 弃用清单迁移期显式登记 + 七项判据与全量门禁验证 | e40ee08a1c3c2a48b2165fd5bf065e955d0ff545 | W1553 | **已收官**（git 反填） | 本会话（W1553） | — | 本会话（W1553） | site/tokens.css · site/charts.css · site/brand-components.css · site/static/fonts/PublicSans-Latin.woff2 · assets/fonts/OFL-PublicSans.txt · scripts/guardrails/deprecated-style-exemptions.json · scripts/check_dual_brand_tokens.py · tests/unit/test_dual_brand_tokens.py · scripts/batch_cascade.py · DESIGN.md · docs/00-导读/design.md · TODOS.md · HANDOVER.md · CHANGELOG.md |
| W1554 | T13 页面层图表级 page spec + 10 archetype + build_pages 生成器 + S1–S4 四样板（含 HTTP 主路径与离线快照双产物）+ 第 43 槽 waitStable 采样饥饿根修 | 14ba6bc83 | W1554 | **已收官**（14ba6bc83·git 反填·共 2 笔·P-43-01） | 本会话（W1554） | — | 本会话（W1554） | site/samples/spec-home.html · site/samples/spec-chapter-reader.html · site/samples/spec-workbench.html · site/samples/spec-character-network.html · site/static/js/spec_charts.js · site/charts.css · site/brand-components.css · scripts/build_pages.py · scripts/check_page_spec.py · scripts/check_chart_values.js · scripts/stats.py · modernization/page-specs/build-manifest.json · modernization/page-specs/archetype-coverage.json · tests/unit/test_page_spec_t13.py · tests/unit/test_w1554_chart_stability.py · tests/unit/test_w1554_stats_sweep.py · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/W批次编号对账表.md |
| W1555 | 交接链判据单源化与总账/TODOS 对账（L-31/L-32 未清偿登记·L-21 重号订正 L-33·HANDOVER 指针行去履历） | 0fa86feb7 | W1555 | **已收官**（0fa86feb7·git 反填·共 4 笔·P-43-01） | 本会话（W1555） | — | 本会话（W1555） | scripts/utils/update_chain.py · scripts/check_doc_size_budget.py · scripts/check_registration_surface.py · scripts/batch_cascade.py · scripts/preflight_check.py · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/文档规范.md · docs/00-导读/遗留总账.md · tests/unit/test_update_chain.py · tests/unit/test_doc_size_budget.py · tests/unit/test_w1116_selfcheck_gates.py · tests/unit/test_agents_tail_anchor.py |
| W1556 | T11 契约层拓扑核定（清偿 L-31）：contract_topology.json 登记表 + contract.py 端点二级解析（本地池/id 基准/跨文件）+ 5 份 sankey 转 auxiliary + A10 升阻断 0/1156 + A12 登记表一致性判据 + 自证 endpoints 注入类 | 474764c6a55598252fe05c6bdf5cab42525869ae | W1556 | **已收官**（待提交·git 反填） | 本会话（W1556） | — | 本会话（W1556） | modernization/tools/contract_topology.json · modernization/tools/contract.py · modernization/tools/contract_expectations.json · modernization/tools/contract_map.json · modernization/content/contract · scripts/check_contract.py · scripts/verify_delivery.py · tests/unit/test_check_contract.py · TODOS.md · HANDOVER.md · CHANGELOG.md · docs/00-导读/遗留总账.md · docs/00-导读/W批次编号对账表.md · docs/11-方案报告/设计与架构方案/W1556-T11契约层拓扑核定方案.md |
| W1557 | T14 发布镜像与快照门禁（清偿 L-32 ①②）：第 87/88 槽双门禁 + gates 正本 88 槽 | 0f61735e371e869b9d37d243e0ef2d41b29ecc63 | W1557 | **已收官**（git 反填） | 本会话（W1557） | — | 本会话（W1557） | — |
| W1558 | T15 backlog 对账批：HANDOVER §二/§四 登记面逐条 git/测试实况复核（§四 0 未决·E9 陈旧订正·计数链一致·状态列 token 清零触发器） | 14a391af22071a7a93d587b909d145a62c80e3e1 | W1558 | **已收官**（git 反填·Backlog 对账已执行） | 本会话（W1558） | — | 本会话（W1558） | — |
| W1559 | T14 ③ 收口：Pages live 抽验 9 URL 全 200 零 404（L-32 仅余 ④） | eb0a7da3cfe6890da13fba35203480f9a0101305 | W1559 | **已收官**（git 反填） | 本会话（W1559） | — | 本会话（W1559） | — |
| W1560 | 全项目盲点审计与处置方案落盘 | dbd8ede7a6fc2a34ee08e6b9458b9c9d4e5363ac | W1560 | **已收官**（git 反填） | zcode-2026-12-28-blindsaudit | — | 本会话（W1560） | — |
| W1561 | 盲点审计补扫与私有仓普查落盘 | 92416a31222af27b6787e98ecbd83f4648ecf9f1 | W1561 | **已收官**（git 反填） | zcode-2026-12-28-blindsaudit | — | 本会话（W1561） | — |
| W1562 | T16治理口径小批（盲点批1） | c0639c4cb22329011408953f3c3db4e43f9fe205 | W1562 | **已收官**（git 反填） | zcode-2026-12-28-t16 | — | 本会话（W1562） | — |
| W1563 | T17隐私与统计口径批（盲点批2） | 29281b6395933f19ded451f1ea1c0073873039b7 | W1563 | **已收官**（git 反填） | zcode-2026-12-28-t17 | — | 本会话（W1563） | — |
| W1564 | T19钉扎与CI一致性小批（盲点批4） | 9d4d128dcf2ac5e2e64b1df4385c3903fbcbf00b | W1564 | **已收官**（git 反填） | zcode-2026-12-28-t19 | — | 本会话（W1564） | — |
| W1565 | T20桌面签名批零成本半（盲点批5） | b3310063d57cba6f401f634183a6a285231ff815 | W1565 | **已收官**（git 反填） | zcode-2026-12-28-t20 | — | 本会话（W1565） | — |
| W1566 | T21私有仓治理可见性与对账批 | 66e9fd639a05274a52b6ee8a80e383ec45776e5e | W1566 | **已收官**（git 反填） | zcode-2026-12-28-t21 | — | 本会话（W1566） | — |
| W1567 | T22权威面死指针清理批 | 596cb5d9316368a539c47b798d2057e21d2ec0cb | W1567 | **已收官**（git 反填） | zcode-2026-12-29-t22 | — | 本会话（W1567） | — |
| W1568 | 第163期复盘批（硬拦清偿） | 74cdbfacaa92bc4c9d45e3f0e58cae2e4036ae5c | W1568 | **已收官**（git 反填） | zcode-2026-12-29-review163 | — | 本会话（W1568） | — |
| W1569 | T18备份与拨测基建批（已批·方案a） | 99063cd1e2867ba11dfac4881df0643b126e8077 | W1569 | **已收官**（git 反填） | zcode-2026-12-29-t18 | — | 本会话（W1569） | — |
| W1570 | T14④ Electron侧断言（L-32④清偿） | eacfb3a77ceebab381a9836b91313460ff1a9650 | W1570 | **已收官**（git 反填） | zcode-2026-12-29-t14d | — | 本会话（W1570） | — |
| W1571 | T23存量体积清理批+T21③升轨菜单产出 | 36629af75b0bad290477e56fae7cbfaa3dc8c604 | W1571 | **已收官**（git 反填） | zcode-2026-12-29-t23 | — | 本会话（W1571） | — |
| W1572 | T21③升轨执行批（A+B+C1+C2） | b3cb8fee8077bb3e76ee9f93b69a000a855345ab | W1572 | **已收官**（git 反填） | zcode-2026-12-29-t21c | — | 本会话（W1572） | — |
| W1573 | 第89槽md散文路径抽扫挂槽批 | e7880e4aa2f13a0a4c6068a1e5ed9feb9c7d9b77 | W1573 | **已收官**（git 反填） | zcode-2026-12-29-g89 | — | 本会话（W1573） | — |
| W1574 | 对抗审查专项批（37批区间·硬拦前清偿） | —（待回填） | —（待回填） | 已让号·无提交（改用 W1576 重放·对抗审查批·让号留痕） | zcode-2026-12-29-adv37 | — | 本会话（W1574） | — |
| W1575 | L-35清偿批（Muse graph 补件 88 实体升轨） | 6d2980f7559310779a91cafc11bad805dc3e6234 | W1575 | **已收官**（git 反填） | zcode-2026-12-29-l35 | — | 本会话（W1575） | — |
| W1576 | 对抗审查专项批（W1574 让号重放） | ed8892f2c71f24ad04b747025685dbbbb4d55e6d | W1576 | 已收官（git 反填·对抗审查已派发·报告已落盘） | zcode-2026-12-29-adv37 | — | 本会话（W1576） | — |
| W1577 | 第89槽CI红修复批（扫描器大小写敏感升级+17处字面修复） | ec52fc24e3c926d30bf9dbc8aebb69c582d392d3 | W1577 | **已收官**（git 反填） | zcode-2026-12-29-ci89 | — | 本会话（W1577） | — |
| W1578 | L-36 翻闭合与 89 槽 check-ignore 豁免口径 | 55bc7a3cd8a990aeede1a6928642da57ec372b6d | W1578 | **已收官**（git 反填） | zcode-2026-12-29-l36 | — | 本会话（W1578） | — |
| W1579 | 第89槽 CI 红二发修复批（brand 本地专属豁免） | 6f475ae0e0e21d4f2310109f73024a5dd233e47b | W1579 | **已收官**（git 反填） | zcode-2026-12-29-ci89b | — | 本会话（W1579） | — |
| W1580 | T25 W1544 退役面注记 sweep（L-38 清偿） | 1b37723622080eb719de638502eaf2a2a45c2fff | W1580 | **已收官**（git 反填） | zcode-2026-12-29-t25 | — | 本会话（W1580） | — |
| W1581 | preflight 三项机检升格（头行禁·+spec文件名断言+认领行升格） | 64d3d094c03f8f961a2b536ef800bc380b60f445 | W1581 | **已收官**（git 反填） | zcode-2026-12-29-gates | — | 本会话（W1581） | — |
| W1582 | 事件层评审裁决与报告修订批（用户五点修正+现势订正+三点拍板落档） | 98dd5d7cf9aae3bc2abc1263621207cf22d58548 | W1582 | **已收官**（git 反填） | zcode | — | 本会话（W1582） | docs/11-方案报告/审查与评审/rust-xiyouji-comparison.md,TODOS.md |
| W1583 | 事件层v0spike批（schema样例20条重放器INV24五硬检查查询试演） | 22412eb4e15811545ba9f55380776ae7ac632e30 | W1583 | **已收官**（git 反填） | zcode | — | 本会话（W1583） | modernization/content/events,modernization/tools/event_replay.py,modernization/tools/check_invariants.py,modernization/stats/invariants.json,tests/unit/test_w1583_event_layer_v0.py,TODOS.md,HANDOVER.md |
| W1584 | 批次流水线重构Phase0基线冻结批（映射表正本锁定黄金样本等价清单终版） | e6e6ad36ad629fc36501188ebbdbd9f59da4a669 | W1584 | **已收官**（git 反填） | zcode | — | 本会话（W1584） | docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线重构-Phase0-基线冻结记录.md,TODOS.md,HANDOVER.md |
| W1585 | 批次流水线重构Phase1协议先行批（resultjson协议状态机影子编排器） | b709e2c98341c02b7fbcc3f9ce503ba544dae4e1 | W1585 | **已收官**（git 反填） | zcode | — | 本会话（W1585） | scripts/batch_events.py,scripts/batch_result.py,scripts/batch_shadow.py,scripts/batch_closeout.py,tests/unit/test_w1585_batch_state_machine.py,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md |
| W1586 | T28C类因果线索口径与30条试点批（顺带影子2/2采满Phase1出口） | aaf966b3230d7049d231cf1d8167da25d46a3704 | W1586 | **已收官**（git 反填） | zcode | — | 本会话（W1586） | modernization/content/events/events.jsonl,modernization/content/events/manifest.json,docs/11-方案报告/设计与架构方案/2026-12-30-C类因果线索口径v0与试点记录.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md,scripts/output/_batch_events.jsonl,scripts/output/_results |
| W1587 | T28后半程批量第一批口径升v1难簿因果线全量锚定 | 3f9f5d28e85c1a36bd7644ae15a969cce26e6224 | W1587 | **已收官**（git 反填） | zcode | — | 本会话（W1587） | modernization/content/events/events.jsonl,modernization/content/events/manifest.json,docs/11-方案报告/设计与架构方案/2026-12-30-C类因果线索口径v0与试点记录.md,TODOS.md,HANDOVER.md |
| W1588 | T28后半程收尾批余量六线入账与诚实规模收官 | 80899c759635a26aa8ed7740a4bbbc9e1bedd142 | W1588 | **已收官**（git 反填） | zcode | — | 本会话（W1588） | modernization/content/events/events.jsonl,modernization/content/events/manifest.json,TODOS.md,HANDOVER.md |
| W1589 | Phase2原子事务批tx_reserve锁互斥与绕行双保险 | cc587ba26247bf4b8a099fe6c3e9a633350f2529 | W1589 | **已收官**（git 反填） | zcode | — | 本会话（W1589） | scripts/tx_reserve.py,scripts/batch_events.py,scripts/reserve_w.py,scripts/ledger_backfill.py,scripts/release_prep.py,scripts/preflight_check.py,scripts/check_registration_surface.py,scripts/batch_closeout.py,scripts/utils/gate_common.py,tests/unit/test_w1589_tx_reserve.py,TODOS.md,HANDOVER.md,docs/10-方法论沉淀/批次交付流水线.md |
| W1590 | W1590 Phase3派生视图批 | 155882684e2b367e94e43e48d9f1eb75d3b43c81 | W1590 | **已收官**（git 反填） | zcode | — | 本会话（W1590） | scripts/derive_views.py,scripts/preflight_check.py,scripts/tx_reserve.py,scripts/batch_events.py,scripts/output/_batch_events.jsonl,tests/unit/test_w1590_derive_views.py,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md |
| W1591 | W1591 T32最后更新链写入器批 | 5d583b8235153342aca5128c5c1ed34d19ff0408 | W1591 | **已收官**（git 反填） | zcode | — | 本会话（W1591） | scripts/utils/update_chain.py,scripts/write_todos_chain.py,scripts/batch_cascade.py,scripts/backfill_changelog.py,tests/unit/test_w1591_update_chain_writer.py,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md |
| W1592 | W1592 closestatus前置闸批 | 8798062842c101f9c12c72ecd4dd345d131640f9 | W1592 | **已收官**（git 反填） | zcode | — | 本会话（W1592） | scripts/derive_views.py,scripts/batch_closeout.py,tests/unit/test_w1592_closestatus_precheck.py,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,docs/10-方法论沉淀/批次交付流水线.md,TODOS.md,HANDOVER.md |
| W1593 | W1593 Phase4收官链DAG化批 | 91b7e892abc6fc8611d1b18fa9d2498944373669 | W1593 | **已收官**（git 反填） | zcode | — | 本会话（W1593） | scripts/closeout_dag.py,scripts/batch_closeout.py,scripts/ci_sim.py,tests/unit/test_w1593_closeout_dag.py,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md |
| W1594 | W1594 Phase5门禁令牌与退役线批 | 8b48e13fb185c271b44bdccba4933bb5fcd62d9c | W1594 | **已收官**（git 反填） | zcode | — | 本会话（W1594） | scripts/pre_push_gate.py,scripts/check_gate_fingerprint.py,scripts/gate_registry.py,scripts/closeout_dag.py,tests/unit/test_w1594_gate_token.py,tests/unit/test_w1593_closeout_dag.py,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md |
| W1595 | gate令牌收据根修与RSS陈旧修复批 | 2177d30fe290dbc95c3afa5f7028decfc3868955 | W1595 | **已收官**（git 反填） | tx | — | 本会话（W1595） | scripts/pre_push_gate.py,scripts/check_gate_fingerprint.py,scripts/gate_registry.py,tests/unit/test_w1595_gate_receipt.py,tests/unit/test_w1594_gate_token.py,tests/unit/test_w1531_premise_gates.py,site/rss.xml,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,docs/agent/archive-criteria/pitfalls-topics/flow-collab.md,TODOS.md,HANDOVER.md,scripts/output/_w1595_spec.json |
| W1596 | 收官链seal节点与令牌锚最终树批 | 7d56c5882 | W1596 | **已收官**（7d56c5882·git 反填·共 2 笔·P-43-01） | tx | — | 本会话（W1596） | scripts/closeout_dag.py,scripts/batch_closeout.py,scripts/check_gate_fingerprint.py,scripts/pre_push_gate.py,scripts/gate_registry.py,tests/unit/test_w1596_seal.py,tests/unit/test_w1593_closeout_dag.py,tests/unit/test_w1594_gate_token.py,tests/unit/test_w1595_gate_receipt.py,docs/10-方法论沉淀/批次交付流水线.md,docs/11-方案报告/设计与架构方案/2026-12-30-批次流水线状态机重构方案.md,TODOS.md,HANDOVER.md,scripts/output/_w1596_spec.json,scripts/output/_push_approval_20270101.txt |
| W1597 | W1596 台账hash与pushed事件反填批 | c1db8946d | W1597 | **已收官**（c1db8946d·git 反填·共 2 笔·P-43-01） | tx | — | 本会话（W1597） | docs/00-导读/W批次编号对账表.md,scripts/output/_batch_events.jsonl,scripts/output/_push_approval_20270102.txt,scripts/output/_w1597_spec.json,HANDOVER.md |
| W1598 | T34 依赖高危修复批 | aca62f5c1 | W1598 | **已收官**（aca62f5c1·git 反填·共 2 笔·P-43-01） | tx | — | 本会话（W1598） | scripts/package-lock.json,scripts/lighthouse/package-lock.json,xiyouji-agent-web/package-lock.json,xiyouji-desktop/package-lock.json,docs/00-导读/W批次编号对账表.md,scripts/output/_batch_events.jsonl,HANDOVER.md,scripts/output/_w1598_spec.json,scripts/output/_push_approval_20270102_w1597.txt |
| W1599 | 治理周期批：对抗审查派发与Backlog对账 | —（待回填） | W1599 | **已收官**（hash 待下批反填·对抗审查已派发·Backlog 对账已执行） | tx | — | 本会话（W1599） | docs/00-导读/W批次编号对账表.md,scripts/output/_batch_events.jsonl,HANDOVER.md,TODOS.md,docs/agent/adversarial-audit-prompt.md,docs/agent/closeout-agent-prompt.md,docs/agent/reconcile-agent-prompt.md,docs/agent/text-audit-agent-prompt.md,scripts/output/_w1599_spec.json |
