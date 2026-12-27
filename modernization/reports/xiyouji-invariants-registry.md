# xiyouji 不变量注册表 + CI 入口（本地实现报告）

- 日期：2026-12-25
- 范围：只做本地文件，未推送、未开 PR、未合并、未改内容包正文，未动 PR #190/#191。
- 思路来源：土豆姐（@poteto）「find all implicit invariants, formally prove them or find counterexamples」+「每个 bug 变检查」；`examined=0` 视为失败防 vacuously true 假校验。

## 交付物

| 文件 | 说明 |
|---|---|
| `~/workspace/xiyouji-normalized/invariants.json` | 机器可读注册表，23 条不变量（id/statement/severity/origin/enforcement/status/params） |
| `~/workspace/xiyouji-normalized/tools/check_invariants.py` | 仅标准库、只读检查器；`--root` 路径可配置，`--json` 输出，`--strict` 让 known-gap 也失败；退出码 0/1 |
| `~/workspace/goals/xiyouji/files/modernization-invariants.yml` | GitHub Actions workflow 草案（见下方接入说明） |
| 本报告 | 清单、实跑数字、变异测试、已知缺口、下一步 |

检查器自动探测三种布局：本地（`content/` + 根目录 `*.json`）、仓库根（`modernization/content` + `modernization/stats`）、`modernization/` 本身（`content/` + `stats/`）。注册表从 `--root`、`stats/`、`modernization/` 等位置自动查找，基线参数（断链上限等）由注册表驱动，不是写死在代码里。

## 注册表清单与实跑结果（2026-12-25 本地实跑，exit=0）

汇总（INV-20 根因清偿 + INV-23 哈希钉加入后）：**pass 20 / fail 0 / known-gap 0 / skipped 0 / manual 3**。`--strict` 退出码为 0（known-gap 已清零）。

| ID | 不变量（摘要） | 状态 | examined | 实跑结果 |
|---|---|---|---|---|
| INV-01 | 文档 id 全唯一且与 slug/文件名一致 | enforced | 878 | 878 篇、878 个唯一 id |
| INV-02 | 逐回解读与原文各 100、回目 1–100 齐全 | enforced | 200 | 齐全无缺号 |
| INV-03 | 原文段落锚点连续且与 paragraph_count 一致 | enforced | 3,220 | 100 回共 3,220 锚点 |
| INV-04 | index.json 与内容包一致（id 唯一/path 存在/集合相等/counts 一致） | enforced | 922 | 922 条一致 |
| INV-05 | 实体覆盖无遗漏无重复归属、primary 属于该实体 | enforced | 241 | 129 实体覆盖 241 条目 |
| INV-06 | source_refs 锚点真实存在（回级+段落级+aligned 列表） | enforced | 9,000 | 段落级 alignment_anchor 644 条全在范围内 |
| INV-07 | 引文 needs_review=0，状态计数自洽（778） | enforced | 778 | verified 225 / variants 131 / no_citations 422 |
| INV-08 | citation-verification 五档计数和 = 15,891 | enforced | 15,891 | exact 10,405 等五档自洽（注：该文件 doc_status 是 stage1 快照，最终状态以 INV-07 为准） |
| INV-09 | 图谱边：显式必有证据、共现必标推断、端点合法、stats 一致 | enforced | 738 | explicit 107 / cooccurrence 631 |
| INV-10 | 路线覆盖 12–100 回无缺口、虚构站不标真实坐标 | enforced | 42 | 42 站覆盖 89 回 |
| INV-11 | 44 数据集+schema 存在可解析、顶层键与 catalog 一致 | enforced | 44 | 全通过（schema 全校验仍由 validate.py 负责） |
| INV-12 | 内部 .md 链接断链 = 0 | enforced | 3,841 | 断链 0（原 147 已清零，见下） |
| INV-20 | 内容包站内相对链接可达（棘轮 ≤0） | enforced | 1,142 | 1,142 条经 `link_relocation.py` 派生重定位清零 + 15 条移出归档链接去链接保文字，全仓 36,709 链接 0 broken |
| INV-13 | frontmatter 与 index 的 verification_status 一致 | enforced | 878 | 全一致（原 4 篇不一致已修复，见下） |
| INV-19 | summary 非空且无 frontmatter 残片泄漏 | enforced | 878 | 全通过（INV-13 事故回归检查） |
| INV-14 | 导读留出 test20（旧索引历史结果）Recall@5≥0.95、Hit@1≥0.90 | enforced | 20 | 1.0 / 0.944（现索引不重跑 test，见漂移报告） |
| INV-21 | 现索引 dev20+old36 排序回归基线 | enforced | 50 | dev Hit@1 0.722 / old Hit@1 0.812，Recall@5 均 1.0 |
| INV-22 | graph 节点与 entities 实体镜像（名称/类型/别名/主条目/条目数） | enforced | 129 | 129 对完全镜像（消融任务②漏同步 graph 的回归检查，2026-12-25 下午补） |
| INV-23 | 原文段落 SHA-256 哈希钉与清单逐段一致（防段落文本漂移） | enforced | 3,220 | 3,220 段漂移 0（2026-12-26 补，清单 stats/anchor-hashes.json） |
| INV-15 | 导读拒答：test 无答案拒答率 ≥0.95 且对照 ≥0.9 | enforced | 24 | 拒答 23/24=0.958、对照 12/12=1.0（专项评测，见拒答报告） |
| INV-16 | 异本标注/讹字无证据不改底本 | manual | — | 学术判断，人工维护 |
| INV-17 | 变体聚合不合并、观点不由 AI 重写 | manual | — | 人工维护 |
| INV-18 | 导读索引/PNG 可由工具重建 | manual | — | 38MB 索引不适合每次 CI 重建，定期手动验证 |

交叉验证：现有 `tools/validate.py`（只读，已先读源码确认）实跑 exit=0，其 link 统计 resolved 3,764 / broken 147 与 INV-12 完全吻合，dataset_schema_validated=44 与 INV-11 一致。

## 变异测试（临时副本，测完已清理，未动原内容包）

在 `/tmp` 副本上逐个破坏、逐个恢复，每次都证明检查器报错且恢复后回到 exit=0：

| 变异 | 期望失败的不变量 | 结果 |
|---|---|---|
| chapter-002 的 id 改成 chapter-001（重复 ID） | INV-01 | exit=1，INV-01=fail，恢复后 exit=0 |
| alignment_anchor 改为 `source-001#p999`（不存在的段落） | INV-06 | exit=1，INV-06=fail，恢复后 exit=0 |
| index 一条 verification_status 改为 needs_review | INV-07 | exit=1，INV-07=fail，恢复后 exit=0 |
| 一条 explicit 图谱边 evidence 清空 | INV-09 | exit=1，INV-09=fail，恢复后 exit=0 |
| 路线删一站并重排 order（制造覆盖缺口） | INV-10 | exit=1，INV-10=fail，恢复后 exit=0 |
| graph 节点删一个已有别名（模拟登记别名漏同步 graph） | INV-22 | exit=1，报 aoguang aliases 镜像不一致 |
| 原文段改一字 / 删一段 / 加一段 / 空清单 | INV-23 | 均 exit=1 并报具体锚点（source-001#p002 漂移等），恢复后 exit=0 |
| 空目录作 --root（vacuous 防护） | 全部机器检查 | exit=1（examined=0 判失败；测试中发现 INV-13 曾漏网，已修复） |
| 模拟仓库布局（modernization/content+stats，符号链接） | 布局探测 | layout=repo，12 pass / 3 known-gap / 3 manual，与本地一致 |

## 已知缺口（诚实清单）

1. ~~**INV-12 断链 147**~~ **已清零（2026-12-25）**：77 条导航链接（返回本辑/板块索引/原文分回）改指内容包 `../README.md`；70 条包外治理引用（CHANGELOG 49、文档规范 7、方法论/方案报告等）去链接保留文字，内容包自包含。97 个文件受影响，原文件备份 `pre-link-fix-backup/`，清单 `link-fix-manifest.json`。validate.py resolved=3,841、broken 字段消失。**新发现 INV-20**：另有 1,142 条指向旧站 `site/*.html` 可视化页的链接在内容包布局下断链（站点首页 234 条等），旧站去留未定，记 known-gap 棘轮，未擅自去链接。
2. ~~**INV-13 状态不一致 4 篇**~~ **已修复（2026-12-25）**：根因并非字段缺失——4 篇的 verification_status 都在 frontmatter 里；真因是 summary 泄漏了 frontmatter 残片（`is_primary: false in_search_index: false ---`），其中的 `---` 截断了检查器旧解析器。修复三件：4 篇 summary 恢复为 index 中的正文摘要（原文件备份在 `pre-frontmatter-fix-backup/`，diff 仅 summary 一行）；解析器改为整行锚定分隔符；新增 INV-19 回归检查。变异验证：把残片 summary 写回，INV-19 报错、INV-13 仍通过（解析器已免疫），恢复后 14 pass。INV-13 基线归零转 enforced。
3. ~~**INV-15 拒答 0.5、样本仅 2**~~ **已修复（2026-12-25）**：扩充专项集（无答案 48+对照 24，seed=20261225），dev 调参加拒答否决层，test 只跑一次拒答 0.958、对照 1.0，转 enforced。详见 `xiyouji-guide-refusal-eval.md`。
4. **INV-08 仓库布局适配**：PR 里 citation-verification 数据拆为 summary+part，文件名与本地不同则该条在 CI 报告 `skipped`（不假装通过）；接入时确认实际文件名后可补映射。
5. **INV-14/21 只查记录结果**：CI 不重跑导读检索（索引 38MB 未入仓）。INV-14 是旧索引 test20 历史存档；INV-21 是现索引 dev20+old36 回归基线（2026-12-25 漂移诊断后建立，见 xiyouji-guide-ranking-drift.md），内容/索引变更后须重跑 dev+old 更新 guide-ranking-regression.json。
6. 数据集 schema 全校验仍依赖 `validate.py` 的第三方包，未并入本检查器（标准库约束）；CI 里可另加一步 pip 安装后跑它，或维持现状。

## 接入 PR/CI 还差哪一步

1. 把 `check_invariants.py` 追加到 PR #190 的 `modernization/tools/`、`invariants.json` 放到 `modernization/stats/`（或 `modernization/`）——这一步是普通文件追加，等作者决定合并节奏时一起做，本次未推送。
2. 把 `modernization-invariants.yml` 放到仓库 `.github/workflows/`——**Muse 的 GitHub App 无 Workflows 写权限，需作者手动添加**（和 PR #191 体积门禁同一方式）；workflow 已含 `set -o pipefail`，检查失败会真正让 job 变红，并上传 JSON 结果为 artifact。
3. 首次 CI 跑通后，可考虑把该 check 设为分支保护必需检查（与 #190 blocked 的必需检查清单一并确认）。
4. INV-20 已于 2026-12-27 根治并归零（status=enforced，基线 0）：根因是 `normalize.py` 仅重定位 `.md` 链接、非 `.md` 与内容包外 `.md` 原样照搬，派生目录层级变化后指向不存在的 `modernization/site/*`；修法为 `link_relocation.py` 统一重定位契约 + `relocate_content_links.py` 原位迁移（保留后续引文核验/聚合加工结果），15 条指向 W1542/W1544 已移出归档的链接按 INV-12 去链接保文字。
