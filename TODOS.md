# TODOS.md — 待办清单（实时更新 · 完成即删）

> 轨标：任务清单（运维面）
> **维护契约**：① 本文件只列**未完成**项——每完成一项先跑该行的「判据」，再**从本文件删除**，结论写入 CHANGELOG（批次面）与 HANDOVER（状态面）；② 新增项必须带**判据**（可执行、可复算），无判据不进表；③ 「进行中」同时最多 1 项，跨会话接手先读本文件与 [HANDOVER.md](HANDOVER.md)。
> 录入规则细则见 [docs/00-导读/文档规范.md](docs/00-导读/文档规范.md)；批次流程见 [docs/10-方法论沉淀/批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md)。
> 最后更新：2026-12-02（W1396 在途批登记：进行中新增 Validation Harness phase-1·待办新增 T7 pre-commit P0 独立批次）

## 一、进行中

- **W1396 · Validation Harness phase-1（doc-sync 单门禁适配器）**：在途·**6 项红灯已修复，待提交**。已完成占号 / 预检 / 认领行 / 脚本与单测 / 台账行归档 / spec（46 行）/ 级联落段 / stats（2115）/ 两口径探针与渲染复核重跑 / 精确暂存；`release_prep` PASS、`ci_sim --push-gate --fast` 8/8、`verify_delivery --scope full` 核心全绿、`pre_push_gate` 四步 PASS（pytest 2111 passed / 4 skipped）。**剩余**：`safe_commit --expect-spec`（**不 push**）+ 台账 hash/状态回填。**判据**：提交成功且 `git status` 干净、台账 W1396 行状态翻已收官。续做见 HANDOVER「在途批 W1396」。

## 一之二、挂起交付（下一批首笔提交带走）

> 用户 2026-11-27 裁决：不单独占一次推送，并入**下一批 W 批次的首笔提交**。

（无——C1/C2 两件已于 W1334 首笔（`8eafa3c1c`）交付并经 W1338 复盘批核验判据满足后删除）

## 二、待办

| # | 方向 | 事项 | 判据（怎么算做完） |
|---|---|---|---|
| T1 | A5 内容提质 | 文化篇继续提质：明代社会史（市井 / 科举 / 海禁 / 卫所）、版本演变补遗 | `check_citations.py --file` 命中 100% + `check_glossary.py` 新违规 0 + 元信息块 v2 通过 |
| T2 | A3 人物分析深化 | 明代历史原型对照（王阳明 vs 唐僧心学 等）· 女性人物专题（铁扇公主 / 白骨精 / 玉面狐狸）· 取经五众心理画像补遗 | 每篇引文核验通过；**不突破「停止模板化扩容」**（A3 冻结 215 篇，只深化不新增） |
| T3 | A4 按需补缺 | 长期被引用但缺失的主题专题（逐条登记引用缺口后补） | 引用缺口清单归零；不批量扩容 |
| T4 | E9 治理移植 | GateKeeper / 绿洲 / 大赛三仓治理经验反向移植（W 编号对账口径复用） | 移植清单逐条落地且在本仓可跑（门禁或脚本实跑绿） |
| T5 | S2 分享发布 | 12 篇 A2 随笔 + 15 篇 A4 专题 → 博客 / 公众号 / 知乎（**外发动作需用户拍板**） | 用户裁决后逐篇发布并回填链接 |
| T6 | S4 学术投稿 | 基于 `docs/04-文化与历史背景/` + 学术论文索引 50 条撰写投稿 | 用户裁决后成稿并通过引文硬验证 |
| T7 | 工程治理·P0 | pre-commit 失效独立批次：`core.hooksPath=.githooks` 使 `.git/hooks/pre-commit`（gitleaks + verify `--scope auto` + guardrails）被旁路；把 pre-commit 版本化进 `.githooks/` 并转调统一验证入口（单一钩子目录·不改门禁语义） | 另占 W 号；`git hook run pre-commit` 返回 0 且实际执行到 verify_delivery；不混入 W1396 |

## 三、使用方式（一分钟）

```bash
# 接手：先看进行中与待办判据
Get-Content TODOS.md -TotalCount 40

# 做完一项：跑该行判据 → 从本文件删除该行 → 更新「最后更新」行 → 结论写 CHANGELOG/HANDOVER
```
