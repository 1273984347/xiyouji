# xiyouji AI 导读索引重建排序漂移诊断

- 日期：2026-12-25
- 范围：本地诊断，未推送、未动 PR #190/#191，未重跑留出 test20，未改内容包正文。
- 现象：索引重建（16,678 → 16,682 块）后 dev20 Hit@1 0.833（15/18）→ 0.722（13/18），Recall@5 仍 1.0；old36 Hit@1 0.812 不变。

## 结论先行

**不是构建 bug，是核验先验的预期后果。** 引文阶段（索引初建之后）把 236 篇 `needs_review` 文档升级为 verified / verified_with_variants / no_citations，排序代码对核验状态有乘数先验（needs_review ×0.96、verified_with_variants ×1.03、verified ×1.06）。重建索引把新状态带进来，相关文档整体涨分 7–10%，2 道原本险胜的 dev 题被翻转。处置：接受新基线，新增 INV-21 回归门槛，不为追回 2 题去调排序参数（那是对 dev 的过拟合）。

## 翻转的 2 题

| 题 | 期望 | 旧 Top1（旧索引） | 现 Top1 | 现期望文档分数 | 分差 |
|---|---|---|---|---|---|
| 沙僧在流沙河为什么要吃取经人 | character-086（沙僧主条目）/ 第22回 | character-086（275.69） | character-088 沙僧深化专题（277.40） | character-086 = 275.71 | 1.69（0.6%） |
| 黑水河的鼍龙是谁的外甥 | 第43回（chapter-043） | chapter-043（281.05） | deep-reading-039（303.51） | chapter-043 = 301.60 | 1.91（0.6%） |

两题都是险胜翻转，期望文档仍在第 2 位，Recall@5 不受影响。注意沙僧题期望文档分数几乎没动（275.69 → 275.71），是对手涨分越过它；黑水河题两边都涨约 20 分，对手涨得更多。

## 根因证据（对照实验）

状态变迁（stage1 核验时 → 现在）：character-086 一直是 no_citations（先验 ×1.0，不变）；character-088 needs_review → verified_with_variants（×0.96 → ×1.03，+7.3%）；chapter-043 needs_review → verified_with_variants（+7.3%）；deep-reading-039 needs_review → verified（×0.96 → ×1.06，+10.4%）。全包 236 篇 needs_review 中 105 篇转 verified_with_variants、94 篇转 verified、37 篇转 no_citations。

四个对照实验逐一排除其他解释：

1. **旧状态反事实**：现索引不变，只把 6,538 个块的 verification_status 还原为 stage1 值，dev20 立刻回到 **15/18**，两题 Top1 与分数几乎精确复原（character-086 275.71、chapter-043 281.10，对旧记录 275.69 / 281.05）。这是决定性证据：漂移 100% 由核验先验状态变化解释，文本/IDF 变化贡献可忽略。
2. **构建确定性**：同输入重建两次，逻辑内容（除 built_at）SHA-256 完全一致。构建无随机性。
3. **summary/链接修复无影响**：在临时副本还原 pre-frontmatter-fix-backup（4 篇）+ pre-link-fix-backup（97 篇）后重建，块数仍 16,682，dev20 仍 13/18，两题分数与现索引逐位相同。原因：索引 meta 用 index.json 的 summary（本来就是正文摘要），clean_md 只保留链接标签、去链接不改词。仅 guide-004 有 2 个块因行长变化发生分块边界平移，与翻转无关。
4. **拒答否决层无影响**：否决层只在 answer() 里改 answerable 判定，不进 search()；实测开关否决层，dev20+old36 共 56 题 ranked 列表逐题相同。

## 块数 +4 的来源

用 pre-hybrid / pre-df 备份覆盖 103 个文件重建，块数精确回到 **16,678**。+4 来自引文编辑（转述换原文原句、加「据第N回概括」等使正文变长）跨过分块阈值：topic-060、topic-142、topic-144、topic-196 各 +1 块。与 summary/链接修复无关。

## 是 bug 还是漂移

正常漂移，且方向有语义：核验先验的设计意图就是让已核验文档排前面；引文工作完成后更多文档「转正」，排序随之变化是预期行为。两题新 Top1（沙僧深化专题、深读 SD039）也都是相关文档，不是垃圾结果。真正的教训是流程性的：**排序参数是在旧状态分布上调的，内容状态大批变更后指标基线必须重测**——这次靠拒答工作顺带发现，今后应由回归门槛自动抓。

不建议为追回这 2 题调权重：分差仅 0.6%，任何针对性调整（主条目加权、deep_reading 降权）都是对 18 道 dev 题的过拟合，且可能伤 old36 与未见问题。若将来做排序稳健化，应先扩 dev 集再谈。

## 处置（已实施）

1. **INV-14 口径诚实化**：statement 明确标注 test20 的 0.944 是旧索引（16,678 块）历史结果，现索引不重跑 test（留出纪律），现索引回归由 INV-21 守。
2. **新增 INV-21 回归门槛**：新建 `guide-ranking-regression.json` 记录现索引基线（dev20 Recall@5 1.0 / Hit@1 0.722，old36 Recall@5 1.0 / Hit@1 0.812，含翻转题明细）；`check_invariants.py` 新增 `check_guide_ranking_regression`，注册表登记门槛。内容/索引变更后须重跑 dev+old 并更新结果文件，指标跌破基线 CI 即红。变异抽查：把 dev Hit@1 改成 0.5，检查器报 FAIL；恢复 PASS。
3. 不变量汇总更新为 **17 pass / 0 fail / 1 known-gap（INV-20 旧站链接）/ 3 manual**（共 21 条）。

## 验证数字

- 现索引实跑：dev20 Recall@5 1.0、Hit@1 0.722、拒答 1.0；old36 Recall@5 1.0、Hit@1 0.812、拒答 1.0，failures 均空。
- 拒答专项 dev 指标不变（拒答率 0.958、对照 1.0，见拒答报告；本次未改排序与否决层）。
- check_invariants.py 全绿（17 pass / 1 known-gap）；validate.py exit=0。
- 临时实验文件已清理，内容包正文未被触碰（对照实验全在 /tmp 副本）。
