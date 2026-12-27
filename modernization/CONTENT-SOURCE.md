# 内容源唯一性与同步策略（W1538 决策·2026-12-26）

> 状态：生效。决策人：用户（2026-12-26 拍板）；落地：W1538 批。
> 上游报告：[现代化总报告](reports/xiyouji-modernization-summary.md) 决策 #6（内容源唯一化）、
> [仓库瘦身方案](reports/xiyouji-repo-slimming-plan.md)。

## 决策

1. **唯一内容源 = 原目录**：`docs/00–09`（读者向内容）+ `dataset/` + `source/` 是唯一编辑源与唯一真相。
   所有内容编辑一律改这里。
2. **`modernization/content/` = 派生只读包**：由同步管线从源单向生成，**禁止手改**；
   新阅读站 / AI 导读 / MCP 消费它，旧站与 88 段门禁继续消费原目录（双轨并存期）。
3. **反向切换（content 为唯一源）** 需先改造 `build_reader` / 站点构建 / 门禁读路径（见总报告路线图批 4），
   待新站形态定稿后再评估，不在本决策范围。

## 同步策略（单向：源 → content）

编辑只在源；改完跑重生成管线，顺序固定：

```bash
python modernization/tools/normalize.py . modernization/content modernization/stats/normalization.json
python modernization/tools/aggregate.py
python modernization/tools/align_citations.py
python modernization/tools/verify_citations.py --write
python modernization/tools/review_citations.py --apply-hybrid
python modernization/tools/review_citations.py --apply-df
python modernization/tools/validate.py modernization/content
python modernization/tools/check_content_sync.py
python modernization/tools/check_invariants.py --root . --write-anchor-hashes  # 仅原文段落确有修订时，PR 说明逐段理由
python modernization/tools/check_invariants.py --root .
```

（各工具具体参数以 `--help` 为准；`review_citations.py` 的 `--apply-*` 为回写开关，默认 dry-run。）

## 漂移校验（机器判据）

`python modernization/tools/check_content_sync.py`（只读·退出码 0 绿 / 1 drift）：

| 项 | 判据 |
|---|---|
| S1 source-exists | `index.json` 每条 `original_path`（去 `#` 片段）指向的源文件存在 |
| S2 backwrite | citation-df/hybrid 的 occurrences 旧片段不得残留源文件中（旧在且新不在 = 未回写） |
| S3 status-sync | content frontmatter `verification_status` 映射 == 源文档 `核验状态：` 行（唯一对应文件） |
| S4 dataset-parity | content/dataset 纳入件与源 `dataset/` 同名 JSON 等价 |

当前实测：S1 922 / S2 310 / S3 748（known-gap 124）/ S4 44，全 PASS。

## W1538 一次性回写（已完成）

content 侧 12-25 会话做过的引文修正与核验状态此前只落在 `modernization/content/`（当时「只新增、未改现有文件」），
本次按本决策回写源一次：

- 工具：`modernization/tools/backwrite_source.py`（默认 dry-run，`--apply` 写盘）
- 报告：`modernization/stats/backwrite-source-report.json`
- 结果：引文修正 291 处命中回写（`citation-hybrid` 269 + `citation-df` 22）、19 处旧快照片段未命中（记录在报告 `misses`，源中已是新文本，无需再改）；核验状态行回写覆盖唯一对应源文件。
- 多条目组（同一源文件被拆成多条人物变体，如合集拆分）状态歧义，跳过状态行回写，记 known-gap（124）。

## 已知边界（诚实口径）

- S3 known-gap 124 = 多条目组 + 源文档无「核验状态：」行（不回写插入，避免破坏源格式）。
- 19 处 miss 为 review 时的旧片段快照，源中已是新文本；如需逐条复核见报告 `misses`。
- 双源并存期：源改动后必须重跑管线；若只改 content 不改源，`check_content_sync.py` 的 S2/S3/S4 会报 drift。
- 建议后续批把 `check_content_sync.py` 接入 CI（modernization-invariants.yml 或独立 workflow），本批未改 workflow。

## 原文段落哈希钉（INV-23，2026-12-26）

`modernization/stats/anchor-hashes.json` 逐段钉 3,220 段原文（source-0NN#pNNN）规范化文本的 SHA-256，由不变量 CI 逐段比对。原文修订必须走：改源 `source/` → 重跑同步管线 → `--write-anchor-hashes` 更新清单 → PR 说明逐段修订理由。只改 content 不改源、或改原文不更新清单，CI 都会红并报具体锚点。
