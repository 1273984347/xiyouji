### W1404（2026-12-03）：补位接链与脚注订正批

**本批要点**（W1404 补位接链与脚注订正批）：

> **来源**：W1403 收官后两件遗留——① `AGENTS` W1403 脚注写「二千一百四十一 passed」而实测 collected 2148（落后一代）；② `chain_sync` 仍靠手工调用。用户令「现在做」。
> - **接链**：`batch_closeout` 新增 **`sync` 步**（`cspcheck` 之后、`gate` 之前）——补登记级联清单、补暂存已登记产物、越界脏件 fail-closed；与步表单源锁（`STEPS` / `STEP_RUNNERS` 集合断言）同步登记，`--resume-from sync` 可单独续跑。位置理由：verify 的 C4-f 判「已登记但未暂存」，故必须在 gate 之前。
> - **空 spec 语义**：无 `--spec`（手工提交场景）时该步跳过（非阻断），与 cascade/rebuild 一致；行为锁 2 例随步序更新（`csp/cspcheck` 仍是末端**改文件**步，`sync/gate` 为只读末两步）。
> - **脚注订正**：`AGENTS` W1403 条改为「二千一百四十四 passed（4 skipped）」（collected 2148 − skipped 4）。
> - **判据**：`test_w1102_batch_closeout.py` 14 passed（步序断言更新）；`ruff check scripts/` 全绿；`verify --scope full` 核心全绿；`pytest tests` 二千一百四十四 passed（4 skipped）。
> - **状态**：已落地（认领登记 W1404·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、.githooks/pre-push、.github/workflows/README.md、.pre-commit-config.yaml、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md、docs/00-导读/项目说明.md、docs/10-方法论沉淀/批次交付流水线.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent-guardrails/merge-patch.md、docs/agent-guardrails/README.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、HANDOVER.md、pitfalls.md、pytest.ini、README.md、scripts/agent_validate.py、scripts/batch_closeout.py、scripts/chain_sync.py、scripts/check_pitfalls_split.py、scripts/check_script_coverage.py、scripts/ENTRY-MAP.md、scripts/gen_tools_inventory.py、scripts/INDEX.md、scripts/install_hooks.sh、scripts/mutation_lab.py、scripts/output/_cascade_files_W1399.txt、scripts/output/_cascade_files_W1400.txt、scripts/output/_cascade_files_W1401.txt、scripts/output/_cascade_files_W1402.txt、scripts/output/_cascade_files_W1403.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1404_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/INDEX.md、scripts/output/mutation-specs.json、scripts/output/README.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/README.md、scripts/tracked_files.py、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、STRUCTURE.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_chain_sync.py、tests/unit/test_hook_wiring.py、tests/unit/test_mutation_specs.py、tests/unit/test_pitfalls_split.py、tests/unit/test_tracked_files.py、tests/unit/test_w1102_batch_closeout.py、tests/unit/test_w1114_version_surface.py、tests/unit/test_w1124_closeout_rebuild.py、tests/unit/test_w1383_mutation_step.py

### W1403（2026-12-03）：收官链补位机械化批

**本批要点**（W1403 收官链补位机械化批）：

> **来源**：W1400–W1402 三批连续在同一处红——`batch_closeout` 的 `add` 步排在 `refresh/stats/versions/refreshartifacts` 之前，链后产物（朱砂缓存 / rss / tools-inventory / SVG 探针报告）与级联清单 `_cascade_files_W####.txt` 必然「已登记但未暂存」，每次都要人工补 row、补 CHANGELOG 文件行、再 `git add`。用户令「两件手工的事先机械化，先出个自动化脚本」。
> - **新工具** `scripts/chain_sync.py`：① **补登记**——级联清单存在而 spec.file_index_rows / CHANGELOG 文件行缺它即补（幂等）；② **补暂存**——spec 已登记且确实脏的件 `git add`；③ **越界 fail-closed**——脏了但不在登记面内的件一律列出并退出 1（禁自动 add，真·代提风险必须让人看见）。`--apply` 才落盘/暂存，缺省干跑。
> - **接线**：`scripts/README.md` 场景速查加行；`批次交付流水线` 第 6 步补「链后产物补位」条（含三批实证与调用式）。
> - **判据**：`tests/unit/test_chain_sync.py` 6 passed（清单缺口识别 / 补 row 与文件行 / 幂等 / 稳定件与越界件分流 / spec 自身不算越界 / 无清单不误报）；`ruff check scripts/` 全绿；`verify --scope full` 核心全绿；`pytest tests` 二千一百四十一 passed（4 skipped）。
> - **连带根修（mutation 副本同步）**：变异台副本基线是 HEAD，而本批新增件已 `git add` ⇒ 副本缺该件、登记型文档（INDEX/README）却被同步成「含该行」的现势版 ⇒ 负对照 MUT-020 报「清单有·树无」误判红。修：`_sync_untracked_from_main` 同步面扩为 `ls-files --others` ∪ `diff --cached --diff-filter=A`；二分实证 [MUT-013+MUT-020] 复现、修后 38/38 全过。
> - **状态**：已落地（认领登记 W1403·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、.githooks/pre-push、.github/workflows/README.md、.pre-commit-config.yaml、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md、docs/00-导读/项目说明.md、docs/10-方法论沉淀/批次交付流水线.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent-guardrails/merge-patch.md、docs/agent-guardrails/README.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、HANDOVER.md、pitfalls.md、pytest.ini、README.md、scripts/agent_validate.py、scripts/chain_sync.py、scripts/check_pitfalls_split.py、scripts/check_script_coverage.py、scripts/gen_tools_inventory.py、scripts/install_hooks.sh、scripts/mutation_lab.py、scripts/output/_cascade_files_W1399.txt、scripts/output/_cascade_files_W1400.txt、scripts/output/_cascade_files_W1401.txt、scripts/output/_cascade_files_W1402.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1403_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/INDEX.md、scripts/output/mutation-specs.json、scripts/output/README.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/README.md、scripts/tracked_files.py、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、STRUCTURE.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_chain_sync.py、tests/unit/test_hook_wiring.py、tests/unit/test_mutation_specs.py、tests/unit/test_pitfalls_split.py、tests/unit/test_tracked_files.py、scripts/ENTRY-MAP.md、scripts/INDEX.md

### W1402（2026-12-03）：降级路径坑位补录批

**本批要点**（W1402 降级路径坑位补录批）：

> **来源**：W1401 实测暴露「docstring 承诺的降级路径从未实现」——`tracked_files` 在 git 取数失败时静默返回空集，导致工具清单写出「共 0 件」、160 个用例连坐；用户令「下批补成 E-328，文档降级路径也一起进坑表」。范围限于坑表补录，不改工具行为。
> - **E-328（流程域）**：文档 / docstring 里承诺的降级路径**必须与实现同测**——只写不测等于没有；实跑会退化成**静默归零**（空集既骗过人又骗过门禁）。纪律四条：① 降级路径要有 monkeypatch 触发失败面的用例，断言降级后的取值形态（不只测正常路径）；② 降级产物必须**可区分**（非空 / 带标记 / 抛错三选一），空集永不作默认；③ 生成器对「取数与磁盘规模严重不符」要 fail-closed；④ 出现「大批用例同时失败、单跑全绿」先查共享取数面是否瞬时返空，别归因环境抖动。
> - **同族排查（轻量）**：扫 `scripts/*.py` 的「回退 / 降级 / fallback」承诺——`agent_start`（W1104 四类显式告警）、`check_action_refs`（CI 模式降级 WARN）、`batch_closeout --resume-from`（未知步名拒绝降级成全跑）均为**承诺与实现同源**；唯一失配项即 W1401 已修。
> - **计数**：坑位 433→**434**（流程 228→229），stats 标记面跟随；`check_pitfalls_split` C1–C7 全 PASS（C4 本体 289 / 反查表 289·零遗漏零多余零重复）。
> - **状态**：已落地（认领登记 W1402·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、.githooks/pre-push、.github/workflows/README.md、.pre-commit-config.yaml、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent-guardrails/merge-patch.md、docs/agent-guardrails/README.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、HANDOVER.md、pitfalls.md、pytest.ini、README.md、scripts/agent_validate.py、scripts/check_pitfalls_split.py、scripts/check_script_coverage.py、scripts/gen_tools_inventory.py、scripts/install_hooks.sh、scripts/mutation_lab.py、scripts/output/_cascade_files_W1399.txt、scripts/output/_cascade_files_W1400.txt、scripts/output/_cascade_files_W1401.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1402_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/INDEX.md、scripts/output/mutation-specs.json、scripts/output/README.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/tracked_files.py、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、STRUCTURE.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_hook_wiring.py、tests/unit/test_mutation_specs.py、tests/unit/test_pitfalls_split.py、tests/unit/test_tracked_files.py、scripts/output/_cascade_files_W1402.txt

### W1401（2026-12-03）：推送链路坑位补录批

**本批要点**（W1401 推送链路坑位补录批）：

> **来源**：W1400 首次推送连撞两道拦截（LFS 锁校验 502 / 代理 CONNECT 502），并顺带暴露「周期触发器载体错位」；用户令「开 W1401，把这两条都落进坑表；手动跑一遍 CSP 和 Unit Tests」。范围限于坑表补录与台账 token 订正，不改工具行为。
> - **E-326（git 域）**：「推不上去」先分辨网络层还是仓库层——① LFS `locks/verify` **502 属误伤**（远端的 locking API 与「对象是否上传成功」无关）⇒ `-c "lfs.<url>.locksverify=false"` 关锁校验、保留上传成败判定；② `CONNECT tunnel failed 502` 只需对代理链路做**三路鉴别**（curl 直连 / curl 走代理 / `gh api`），全绿而 git 失败 ⇒ `git -c http.proxy= -c https.proxy= push` 直连一次即成。两者都禁 `--no-verify` 兜底。
> - **E-327（流程域）**：周期触发器的「已执行」**只认台账状态列 token**——W1400 已把「Backlog 对账已执行」写进 HANDOVER 注记，但 `check_backlog_review` 扫的是台账行状态列 ⇒ 下一批仍报「距上次 W1373 已 27 批」；本批把 token 补进 W1400 行状态列，触发器归零（距上次 W1400 / 0 批）。
> - **计数**：坑位 431→**433**（git 41→42、流程 227→228），stats 标记面 32 处跟随；`check_pitfalls_split` C1–C7 全 PASS（C4 本体 288 条 / 反查表 288 条·零遗漏零多余零重复）。
> - **手动验证（用户指定）**：`generate_csp.py --check` → **874 页 / 916 内联哈希 / 漂移 0**；`pytest tests` → **2133 passed / 1 failed → 0 failed**（失败项为 `test_check_search_index_fresh`，属批中产物陈旧：文档一改搜索索引即过期；`_gen_search_index.py` 重建后 5 passed，全量复跑 2134 passed / 4 skipped）。
> - **连带根修（本批实测暴露）**：收官链 pytest 一度 160 失败，根因是 `tracked_files.tracked_files()` 在 git 取数失败时**静默折成空集**（docstring 承诺的「回退磁盘扫描」从未实现）⇒ `gen_tools_inventory` 写出「共 0 件」清单 ⇒ 依赖该清单的用例连坐。修：① `_disk_fallback` 真实现（跳过 .git/node_modules 等）；② `gen_tools_inventory.regen` 加 fail-closed——取数 0 件而磁盘有工具即 `SystemExit`，禁写空清单；③ 回归锁 1 例（monkeypatch git 失败 ⇒ 降级仍非空）。重跑后清单 251 件、`--check` 零差异、全量 pytest 2135 passed / 4 skipped。
> - **状态**：已落地（认领登记 W1401·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、.githooks/pre-push、.github/workflows/README.md、.pre-commit-config.yaml、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent-guardrails/merge-patch.md、docs/agent-guardrails/README.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、HANDOVER.md、pitfalls.md、pytest.ini、README.md、scripts/agent_validate.py、scripts/check_pitfalls_split.py、scripts/check_script_coverage.py、scripts/install_hooks.sh、scripts/mutation_lab.py、scripts/output/_cascade_files_W1399.txt、scripts/output/_cascade_files_W1400.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1401_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/INDEX.md、scripts/output/mutation-specs.json、scripts/output/README.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、STRUCTURE.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_hook_wiring.py、tests/unit/test_mutation_specs.py、tests/unit/test_pitfalls_split.py、scripts/tracked_files.py、scripts/gen_tools_inventory.py、tests/unit/test_tracked_files.py、scripts/output/_cascade_files_W1401.txt

### W1400（2026-12-03）：对抗审查与 Backlog 对账批

**本批要点**（W1400 对抗审查与 Backlog 对账批）：

> **来源**：W1399 收官后 preflight 两条周期触发器同时点名（对抗审查距上次 W1368 已 31 批 / Backlog 对账距上次 W1373 已 26 批），用户令「合并处理 ▸ 顺带做 MUT-014 自校准」。
> - **对抗审查（模板派发 subagent·只读不改）**：盘查 W1396–W1399 四批声明。判定 **无 P0**；P1 两处、P2 五处、P3 四处。审查期工作树被本批在途写入 10 件，其 `verify full` 的 1 FAIL 完整归因于本批未提交残留，非 W1399 缺陷。
> - **P1-1 钩子可执行位与 LFS（根修）**：`.githooks/pre-push` 在 Git 索引里是 `100644`（Windows 掩盖了工作树的 `-rwxr-xr-x`）⇒ POSIX/CI fresh clone 上 git 忽略该钩子、W1287「推前必跑」静默失效；且 `core.hooksPath` 会旁路 `.git/hooks/pre-push`（git-lfs 写入的上传钩子）⇒ LFS 对象漏传。修：`git update-index --chmod=+x`（索引转 100755）+ 钩子内显式 `git lfs pre-push "$@"`（无 git-lfs 则跳过）+ `test_hook_wiring.py` 新增索引模式与 LFS 链双断言。
> - **P1-2「单一权威目录」未真收敛**：`.pre-commit-config.yaml` 双门禁说明与等价注释、`docs/agent-guardrails/README.md`、`merge-patch.md`、`scripts/check_script_coverage.py` 仍指 `.git/hooks/pre-commit` ⇒ 照文档执行 `pre-commit install` 会写到被旁路的目录、框架钩子静默不跑；覆盖率判据读本机态导致本地/CI 语料分叉。修：四处统一改指 `.githooks/pre-commit`（覆盖率语料改读版本化钩子·实测第 42 槽仍 0 FAIL）。
> - **P2（5 项全部当批结清·登记 L-16~L-20）**：① 反查表 CSS 分组整块重复 + C4 集合判定看不见（仅 NOTE）⇒ 删重复块（独有 E-291 并入）、C4 增「组内重复」「组头声明数 ≠ 实列数」双硬判据、六组声明数按实列重算（60/6/19/17/12/172）、负样本 2 例；② MUT-014 计数字面量 ⇒ `{{stats:KEY}}` 自校准 Token（见下）；③ HANDOVER 三块在途表述陈旧（实为已推送）⇒ 合并为一行实况；④ 台账表头 7 列 vs 行 9 格 ⇒ 表头补齐；⑤ `install_hooks.sh` 缺钩子时凭空生成「漏主门禁」的 fail-open 钩子 + `-d "$TARGET/.git"` 卡死 worktree ⇒ 改 `exit 3` 拒生成、判据改 `-e`。
> - **MUT-014 根修（P2-2）**：`mutation_lab.py` 新增 `{{stats:KEY}}` / `{{stats:KEY-N}}` Token 解析（`stats.json` 摊平取值·未知名或非整数 fail-closed·replace_text/delete_line/create_file 三路径同解析）；规格改 Token 后零硬编码数字 ⇒ 今后每增一条坑位无需手改。实跑 `--only MUT-014` → `ok / turned_red=true / marker=C5b:`；回归锁 1 例。
> - **P3 甄别（4 项·不改）**：① `agent_validate.last_json_line` 只吃「末尾/整体」JSON，后置 NOTE 会 InfraError（现两判据无后置输出·潜在限制）；② `.git/hooks/pre-commit` 本机残留含绝对路径（被 hooksPath 旁路·属本机态不入库）；③ 历史件写小写 `scripts/output/index.md`（Windows 不报·Linux 重放会失效·存量）；④ W1399「stats 标记面 23 处」为 `stats.py` 自身输出计数、非复算口径。**P3-2 顺手订正**：`--self-test` help 由 T1-T8 改为 T1-T14（实测 14/14）。
> - **声明与实况不符（审查单列·已逐条处置）**：「三处钩子位置收敛」实为仅 pre-commit 收敛（pre-push 100644 且缺 LFS）⇒ P1-1 修；「单一权威目录」的文档/配置/覆盖率判据仍指旧目录 ⇒ P1-2 修；「verify full 0 FAIL」在 HEAD 成立、审查期因本批在途而 1 FAIL（可完整归因）；「C1–C7 全 PASS」属实但 C4 掩盖反查表 59 处重复 ⇒ P2-1 修；「MUT-014 同步 431/430」spec 属实而 gates.md 描述仍 429→428 ⇒ 已订正。
> - **Backlog 对账（W1021 触发器 26 批点名）**：未决待办 **0 条**；台账在窗行状态列全为已收官（登记滞后 0）；计数链三源一致（gates 84 槽 = stats 84 = verify 90 段自洽锁）；坑表写窗余量 131,129 B；形态锚 W1048 留存。台账超窗（61 行 > 60）由 `archive_ledger_rows.py --apply` 迁出 W1340/W1341 两行。
> - **判据**：`verify_delivery --scope full` 核心全绿（见验证栏）；`pytest tests` 2134 passed / 4 skipped（collected 2138）；`check_pitfalls_split` C1–C7 0 FAIL 且反查表 286 条/去重 286（零重复）；`test_hook_wiring` 7 passed、`test_pitfalls_split` 17 passed、`test_mutation_specs` 10 passed；`ruff check scripts/` 全绿。
> - **LFS 链路二次修正（首次真推实证）**：GitHub 的 LFS **locking API** 间歇 502（`locks/verify` Bad Gateway），而本仓不用文件锁 ⇒ 锁校验一挂就把整次推送拦死（与「对象是否上传成功」无关，属误伤）。按 GitHub 官方提示关掉锁校验（`-c lfs.<url>.locksverify=false`），只保留对象上传的成败判定。
> - **状态**：已落地（认领登记 W1400·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、.githooks/pre-push、.github/workflows/README.md、.pre-commit-config.yaml、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/W批次编号对账表-ARCHIVE.md、CHANGELOG.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent-guardrails/merge-patch.md、docs/agent-guardrails/README.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、HANDOVER.md、pitfalls.md、pytest.ini、README.md、scripts/agent_validate.py、scripts/check_pitfalls_split.py、scripts/check_script_coverage.py、scripts/install_hooks.sh、scripts/mutation_lab.py、scripts/output/_cascade_files_W1399.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1399_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/INDEX.md、scripts/output/mutation-specs.json、scripts/output/README.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、STRUCTURE.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_hook_wiring.py、tests/unit/test_mutation_specs.py、tests/unit/test_pitfalls_split.py、scripts/output/_w1400_spec.json、scripts/output/_cascade_files_W1400.txt

### W1399（2026-12-03）：CI 观测面坑位补录批

**本批要点**（W1399 CI 观测面坑位补录批）：

> **来源**：W1397 / W1398 推送后复核 CI 时暴露两处观测面失真，用户令「把这条坑补进 pitfalls.md；查下 Delivery Gate 耗时涨了多少，逐批看有没有累积」。范围限定坑表补录与取证结论入库，不改门禁 / 脚本 / CI 语义。
> - **补录**：坑表新增 `E-325`（流程 / 协作 / 取证主题）——① `gh run list --commit` 与 `actions/runs?head_sha` 的索引延迟会伪装成「CI 未触发」（实测约 50 分钟返回空而 check-runs 已 30 项全绿）⇒ 复核以 `commits/<sha>/check-runs` 为准，run 记录由 check-run 的 `details_url` 反查；② job 聚合时长会把依赖安装波动读成判据变慢，归因必须下钻 step 级。
> - **取证（Delivery Gate 近 19 批实算）**：成功批 11m01s–16m17s、中位 14m53s；W1397 11m01s 处下限、W1398 15m05s 处中位 ⇒ **无逐批累积**。W1398 的 +4m04s 全在 deps install 步（35s→3m55s），SVG 探针 6m57s→7m25s，`Run verify_delivery.py` 本体 2m35s→2m36s。
> - **计数**：坑位 430→431（流程主题 226→227），stats 标记面 23 处跟随；`check_pitfalls_split.py` C1–C7 全 PASS（C4 本体 286 条 / 反查表零遗漏零多余）。
> - **连带**：`scripts/output/mutation-specs.json` 的 MUT-014 把坑位计数字面量（430）钉进 find 片段，计数一变更即 `find_not_matched` ⇒ 本批同步为 431/430；该规格每增一条坑位即需同步一次，属已知维护税（自校准改造列入候选，未在本批动）。
> - **状态**：已落地（认领登记 W1399·待提交）。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls.md、pitfalls.md、pytest.ini、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1399.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1399_spec.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/_w1266_allrender.json、scripts/output/chart-legend-render-audit.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/tools-inventory.md、tests/unit/INDEX.md、tests/unit/README.md、.github/workflows/README.md、archive/docs/workflows-readme-history.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、scripts/mutation_lab.py

### W1398（2026-12-03）：Validation Harness phase-2 a11y 单门禁接入批

**本批要点**（W1398 Validation Harness phase-2 a11y 单门禁接入批）：

> **来源**：W1396 / W1397 闭环后用户令「按 W1398 开批，只做注册表加单测」。范围严格限定 Harness 扩面，不改 CI / 钩子 / 门禁语义。
> - **实现**：`agent_validate.py` 注册表新增 `a11y`（第 14 槽，`a11y_audit.py --dir site --format json --quiet`，与 verify_delivery 同实参）；新增 `a11y_result` 归一函数——按第 14 槽语义复算 P0+P1 与全规则 P1 锁，脚本 rc 只覆盖 P0 时不冒充绿。
> - **机器通道**：`last_json_line` 支持 doc-sync 单行 JSON 与 a11y `indent=2` 多行 JSON（顶层行首 `{` 定位，避免 12430 行候选 O(n²) 拼接）；a11y 非阻断项按规则聚合为一条 note，不逐条淹没 Agent。
> - **判据**：自测 14/14；`test_agent_validate.py` 28 passed（新增 9 例覆盖注册形态 / summary.E2-2 缺失 fail-closed / P1 阻断 / P2 非阻断 / summary-P1 补记录 / 未知规则 fallback / run_gate 分派 / 多行 JSON）；真跑 `--gate a11y --json` verdict=PASS / count=0 / 非阻断聚合 1 条。
> - **只读契约**：默认不写盘、`--out` 才落盘、`--list` / `--self-test` 恒不写盘，均保持不变。
> - **状态**：已落地（认领登记 W1398·待提交）。
> - **文件**：.github/workflows/README.md、AGENTS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、CITATION.cff、README.md、STRUCTURE.md、docs/00-导读/项目说明.md、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/README.md、scripts/agent_validate.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1398.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1398_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/file-index.md、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/entry-map.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_agent_validate.py

### W1397（2026-12-02）：pre-commit 失效 P0 根修批

**本批要点**（W1397 pre-commit 失效 P0 根修批）：

> **来源**：W1396 审计发现 `core.hooksPath=.githooks` 但仓库 `.githooks/` 只有 pre-push ⇒ `.git/hooks/pre-commit` 被旁路，`git hook run pre-commit` rc=1，gates.md「pre-commit 强制」为假机制（E-312）。用户 2026-12-02 令「下一批先修 pre-commit P0，别等现在；重新派发对抗审查」。
> - **根修**：三处钩子位置收敛为仓库 `.githooks/` 单一权威目录——新增版本化 `.githooks/pre-commit`（gitleaks + `verify_delivery --scope auto` + 提交前三问 + 残留提示 + agent-guardrails 全链，去机器绝对路径），`install_hooks.sh` 目标从 `.git/hooks/` 改为 `.githooks/` 并在 hooksPath 未设时显式告警。
> - **连带根因**：`install_hooks.sh` 原用 `awk -v bf=<mktemp 路径>`；Windows 返回反斜杠路径被 awk 当转义（`\U/\A/\L/\T`）⇒ guardrails 块被清空。改用 `ENVIRON` 传值，安装两次零差异幂等。
> - **机器判据**：新增 `tests/unit/test_hook_wiring.py`（6 例）钉住单一目录、全链内容、可移植性、安装目标与 hooksPath 告警；`test_agent_validate.py` 补 4 例对抗审查修复。
> - **对抗审查结果**：重派 subagent 报 2 个真实归因缺陷（反斜杠嵌套路径误判为根文件、只有行号却标 none）与 4 项契约风险；已全部修复——路径归一、precision 诚实化、JSON 通道校验 issues/notes、runner 异常转 InfraError、`--out` 失败转 ERROR envelope、T7 改 Z99。自测 14/14、相关单测 25 passed。
> - **判据**：`git hook run pre-commit` 返回 0 且实跑 verify_delivery（首跑红 3 项系在途 spec 未登记，收官后复跑）；`verify_delivery --scope full` 核心 0 FAIL、`pre_push_gate` 全绿。
> - **状态**：已落地（认领登记 W1397·待提交）。
> - **文件**：.github/workflows/README.md、.githooks/pre-commit、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、TODOS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/MAINTAINING.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/agent_validate.py、scripts/install_hooks.sh、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1397.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1397_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/output/_w1266_allrender.json、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_agent_validate.py、tests/unit/test_hook_wiring.py

### W1396（2026-12-02）：Validation Harness phase-1 单门禁适配器批

**本批要点**（W1396 Validation Harness phase-1 单门禁适配器批）：

> **来源**：用户 2026-12-02 令「往 Lv.3 Harness 驾驭工程走，本轮只做最小一步」。上轮审计确认：84 槽交付门禁均可调用，但缺「统一入口 / 机器可读结果 / 失败到处置映射」三件契约；最强的一道提交门禁当前因 `core.hooksPath` 与钩子目录冲突而旁路（另立独立批次，不混入本批）。
> - **实现**：新增 `scripts/agent_validate.py`（phase-1 单门禁适配器，注册表当前只有 doc-sync）——调用 `check_doc_sync.py --check --json`，把 issues 转为 `{check, slot, file, line, precision, message, fix_hint, anchor}`；位置提取不到即 null 不猜；未知 code（C9 / C5d / C4-b 变体）走通用 fallback 或族归一，不抛 KeyError；机器通道失效即 exit 2，绝不静默绿。
> - **只读契约**：`--json` 只写 stdout，默认零写盘；仅显式 `--out` 落盘（原子写）；`--list` / `--self-test` 恒不写盘，`--no-out` 与默认等价。
> - **定位**：聚合器原型，不是门禁；退出码镜像底层（0 绿 / 1 红 / 2 基础设施缺失）。不改判定、不改 CI、不改钩子、不 commit、不 push。
> - **判据**：`--self-test` 10/10（含混合流取末行 JSON、C8 行号取第二、未知 code fallback、处置命令路径不误归因）；本文件单测 15 passed。`--gate doc-sync --json | python -m json.tool` 合法；显式 `--out tmpe/harness_last.json` 后工作树零新增产物。
> - **登记**：第 42 槽由测试面覆盖；第 45 槽 `scripts/INDEX.md` 与入口索引 `scripts/ENTRY-MAP.md` + `scripts/output/entry-map.json` 已重生成；`scripts/README.md` / `AGENTS.md` 为发现面（非门禁强制）。
> - **状态**：已落地（认领登记 W1396·待提交）。
> - **文件**：.github/workflows/README.md、AGENTS.md、archive/docs/workflows-readme-history.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/rss.xml、site/dukou-engine.html、site/index.html、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、TODOS.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/INDEX.md、scripts/README.md、scripts/agent_validate.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1396.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1396_spec.json、scripts/output/_w1266_allrender.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/tools-inventory.md、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_agent_validate.py

### W1395（2026-12-02）：判定口径订正与数据源恢复方案批

**本批要点**（W1395 判定口径订正与数据源恢复方案批）：

> **来源**：W1392-W1394 依赖债收尾后复算判定，实证两件事——① `fetch_gate_stats.py` 实跑 **HTTP 404**（GoatCounter 站点已不存在），W981「数据链恢复」是 2026-10-27 的时点状态，现已失效；② 冻结条款末句把「继续分发」写成「30 日 UV≥30」，而 `judge_gate` 的分发线是 30 日 ≥200 / 7 日 ≥100 ⇒ **同一条款可推出相反结论**（78 分按原文像已解冻，按脚本是中间态）。用户 2026-12-02 裁决「先订正口径、落判定记录，并把数据源恢复那批一起规划」。
> - **口径订正**：`HANDOVER.md` 冻结条款末句改为**与脚本同源的三档表述**（分发 = 7 日 ≥100 或 30 日 ≥200；中间态 = 其余；归档 = 30 日 <30），并在条款内写明原文错在「把脱离归档线当成解冻线」，附本次复算取证。
> - **判定记录**：`读者数据复盘.md` 追加「判定记录（2026-12-02·以快照复算）」——输入 5/78、输出**中间态**，并显式标注**输入非新测**、取数链 404 证据、以及本条不可用作「当前读者量」。
> - **现状订正**：`访问统计方案.md` §一 增 W1395 复核注——W981 的「已恢复」标注为时点状态，当前全站无任何跨访客来源。
> - **恢复方案（规划件）**：`docs/superpowers/plans/2026-12-02-reader-data-source-recovery.md`——硬约束 6 条（静态站 / 零 PII / 可离线复算 / 与守卫兼容 / 近零成本 / 不破坏交付链）、候选矩阵 5 项、**推荐 Cloudflare Worker + KV 自建端点**（唯一同时满足「可导出快照 + 30 日可复算 + 零成本」）、6 步实施、5 条可复算判据、3 项需用户裁决（选型 / 账号凭据 / 是否接受页面出现一次外域请求——即是否推翻 W806「零外域」裁决）、4 条风险与降级。
> - **判据（全绿）**：本批纯文档面——`check_doc_sync` 0 FAIL、`check_plan_template` 0 新增不合规（方案件放 `docs/superpowers/plans/` 不进 11-方案报告/计划方案 的 32 项模板口径）、`judge_gate` 复算输出与记录一致（中间态）。
> - **验证（全绿）**：pytest 2095 passed（tests 全树·4 skipped）；级联/门禁面照常。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：.github/workflows/README.md、.github/workflows/ci.yml、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/11-方案报告/调研与数据复盘/访问统计方案.md、docs/11-方案报告/调研与数据复盘/读者数据复盘.md、docs/superpowers/plans/2026-12-02-reader-data-source-recovery.md、docs/superpowers/plans/INDEX.md、docs/superpowers/plans/README.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1395.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1395_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1392_dep_security.py、xiyouji-agent-web/package-lock.json、xiyouji-agent-web/package.json、xiyouji-desktop/package-lock.json、xiyouji-desktop/package.json

### W1394（2026-12-02）：tar 跨 major 升版批

**本批要点**（W1394 tar 跨 major 升版批）：

> **来源**：W1393 收官后 dependabot 余 2 条 high —— `tar 7.5.22`（`xiyouji-desktop` 与 `xiyouji-agent-web`，均 dev 依赖）。查证 GHSA-25mm-r35j-6hgm 的 **唯一补丁版本 = 8.0.0（跨 major）**，7.5.23/24 均不算修复；用户裁决「都做了」。
> - **修法**：两树 `package.json` 的 `overrides` 各加 `"tar": "^8.0.4"`（不是直接依赖——tar 是 `app-builder-lib` / `node-gyp` / `cmake-js` 的传递依赖，ranges 均 `^7.5.x`，只有 override 能拉过 major）；用 **CI 同版本 npm 10** 重装生成锁。
> - **兼容性证据（这是跨 major 的唯一风险面）**：desktop `npm test` 33/33；agent-web `test:server` 163 pass / 4 skipped 且 `npm run build` 成功；**desktop `npm run pack:dir` 打包成功**（`dist/win-unpacked/取经录.exe` 246MB·electron-builder 26.15.3 解包链未受 tar 8 影响）。
> - **判据（全绿）**：两树 `npm audit` = 0、`npm ci`（npm 10）通过；`tests/unit/test_w1392_dep_security.py` 的受影响区间锁**扩到四树**并纳入 `tar >=7.5.22 <8.0.0`（回退即红），区间判定自证补 7.5.24 必中 / 8.0.4 必不中两例。
> - **环境附记**：本机 electron 下载首跑因 TLS 中间证书失败（`unable to verify the first certificate`），以 `NODE_OPTIONS=--use-system-ca` 重跑通过——属本机 CA 链问题，与依赖改动无关，不入仓。
> - **验证（全绿）**：pytest 2095 passed（tests 全树·4 skipped）；级联/门禁面照常。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：.github/workflows/README.md、.github/workflows/ci.yml、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1394.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1394_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1392_dep_security.py、xiyouji-agent-web/package-lock.json、xiyouji-agent-web/package.json、xiyouji-desktop/package-lock.json、xiyouji-desktop/package.json

### W1393（2026-12-02）：CI 债 forward-fix 批

**本批要点**（W1393 CI 债 forward-fix 批）：

> **来源**：W1392（依赖债清偿）推送后 CI 三红——① Security 阻断 agent-web 生产依赖 ws（新公告 `>=8.0.0 <8.23.0`，W1392 时公告库尚未收录）；② Lighthouse CI 的 `npm ci` 报「Missing: proxy-agent@8.0.3 from lock file」；③ Site Smoke 的 `playwright install --with-deps` 在 apt 阶段 exit 100。三红逐条定性后两件在我方、一件在外部镜像。
> - **① ws 升版**：`xiyouji-agent-web` 锁 `ws 8.21.3→8.23.1`（新公告：pong 无界内存耗尽；该树为**生产依赖**故 Security 硬阻断）。验证 `npm run test:server` **163 pass / 4 skipped**。
> - **② lighthouse 锁按 CI 版本重生成**：根因是**版本错配**——本地 npm 11 的 `audit fix` 把 npm 10（CI 的 node 22 自带）仍需要的条目当 `extraneous` 裁掉 ⇒ npm 10 判锁与 package.json 不同步。改用 `npx npm@10 install --package-lock-only` 重生成（+214 行恢复必需条目），npm 10 与 npm 11 双版本 `npm ci` 均通过、`audit` 均 0。
> - **③ 运行镜像固定**：`ubuntu-latest` 于 2026-12-02 轮转到 Ubuntu 26.04，apt 已无 `fonts-unifont` / `xfonts-cyrillic` / `fonts-wqy-zenhei` 等包 ⇒ `playwright install-deps` 必失败（exit 100）。凡用 `--with-deps` 的四个作业（pages-smoke / verify-delivery / e2e-interaction / agent-web-build）`runs-on` 固定 **ubuntu-24.04**，不再随 latest 漂移。
> - **④ 第 43 门禁稳定性采样根修（verify 复跑时暴露）**：`character-appearance.html` 间歇红（`dom-unstable`·samples=1·ms≈6s），根因是该页首帧重同步渲染使单次 `page.evaluate` 阻塞约 6 秒，**一次采样即耗尽 3000ms 预算** ⇒ 判「DOM 不稳定」；同页连跑三次 OK/OK/FAIL 证明判据不可复现。修法 = 采样预算改从**首个成功样本**起算（总起跑仍兜底防 evaluate 恒抛），稳定性要求本身不变（连续 stableRounds 次同签名）⇒ 不放宽判据，只不把「主线程被占用」误算成「DOM 在变」。
> - **判据（全绿）**：三处 `npm ci`（npm 10 与 npm 11 双版本）通过；三处 `npm audit` = 0；agent-web 163 pass；`ci.yml` YAML 可解析且 12 作业镜像声明符合预期。
> - **验证（全绿）**：pytest 2095 passed（tests 全树·4 skipped）；级联/门禁面照常。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：.github/workflows/README.md、.github/workflows/ci.yml、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/check_chart_values.js、scripts/lighthouse/package-lock.json、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1393.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1393_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/chart-values-report.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md、xiyouji-agent-web/package-lock.json

### W1392（2026-12-02）：构建期依赖安全债清偿批

**本批要点**（W1392 构建期依赖安全债清偿批）：

> **来源**：W1391 推送上屏时 GitHub 报 default branch 依赖告警（2 critical / 1 moderate），本地 `npm audit` 复核为 3 处 `package-lock.json` 共 7 条（含 dependabot 未列的 minimatch 与 ws）；用户 2026-12-02 裁决「单开治理批，先跑 npm audit fix」。
> - **修法**：三处逐树 `npm audit fix --ignore-scripts`，**不用 `--force`**——全部修复皆在 semver 兼容区间内（非破坏性），且跳过 postinstall 的 playwright 浏览器下载（浏览器已缓存，避免无谓 150MB 拉取）。
> - **版本变更**：cross-spawn 7.0.6→7.1.2（Windows 批处理命令注入 GHSA）；minimatch 11.0.5→11.0.10（ReDoS/内存耗尽，三树同升）；glob 14.0.4→14.0.7（braceExpandMax 缺失）；ws 升至 8.23.1（pong 无界 DoS）；lighthouse 锁文件另清 14 条 `extraneous` 陈旧条目（npm 裁剪，非包丢失）。
> - **判据（全绿）**：三树 `npm audit` 均 **0 vulnerabilities**（修前 scripts 2 / desktop 2 / lighthouse 3）；`npm ci --dry-run` 三树通过（锁文件可被 CI 复现安装）；playwright 实启浏览器 OK、eslint v10.11.0、lhci 0.16.0、desktop `npm test` **33/33 pass**。
> - **范围控制**：只动三处 lockfile，`package.json` 零改动（既有 `overrides.minimatch ^11.0.5` 已容纳 11.0.10）；运行时面零依赖变更（全部为构建期工具链）。
> - **验证（全绿）**：pytest 2095 passed（tests 全树·4 skipped·2099 collected → 本批新增 3 例）；级联/门禁面照常。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/lighthouse/package-lock.json、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1392.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1392_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/package-lock.json、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1392_dep_security.py、xiyouji-desktop/package-lock.json

### W1391（2026-12-02）：工具链判据化批与复盘触发器双址根修

**本批要点**（W1391 工具链判据化批·复盘 S-01/S-02 落地 + lfs fail-closed 清偿）：

> **来源**：W1390 复盘报告待办 ①②（lfs 修复随内容批、S-01/S-02 随工具批）；用户 2026-12-02 裁决「先跑工具批」⇒ 内容扩容仍冻结，先清工具债。
> - **lfs fail-closed 清偿（E-145 同族最后站点）**：`check_lfs_text_purity._git_bytes` 原 `check=False` 且不核 rc ⇒ git 本体故障（rc=129）时返回空 bytes ⇒ `index_entries` 空表 ⇒ 判据「0 违例」**假 PASS**（判据自己瞎了仍亮绿）。改为 rc≠0 抛 RuntimeError，由 `run_gate` 既有 RuntimeError 分支判红 rc=2；`index_entries` 不包 try/except（异常直达顶层）。两道机器锁：真仓非空不变量 + rc=129 语义锁（断言 rc=2 而非 0）。正常仓路径逐字节不变（实跑 0 FAIL / 6667 文本文件·self-test 全过）。
> - **S-01 收官链断点续跑**：`batch_closeout` 的 STEPS 从「文档声明」升为**唯一执行源**——每条目配薄包装执行器（体内引用模块级名·调用时解析 ⇒ 单测 monkeypatch 语义不变），`main()` 按表逐条执行；新增 `--resume-from <步名>` 按表序切片，未知步名报错不降级为全跑，与 `--dry-run` 互斥。同时把两段**从未入表**的执行（台账反填 L-03、探针刷新 L-01）显式登记为 `backfill` / `refreshartifacts` ⇒ 表 18 段升 20 段，表与实现由单测双相等锁定。动机：W1389 实证 spawn 瞬断 exit 127 ×3 后只能整链重跑。
> - **S-02 必刷面判据化**：refresh 5 件 + stats 纪元面 3 件落为 `REQUIRED_REFRESH_SURFACES`，cascade 每次运行打印 `[SPEC-WARN] 必刷面 N/8`（缺行逐件点名·WARN 不阻断，真伪由第 31 门禁终裁）。来源：W1386/W1387/W1389 三次「写 spec 时忘几行」被门禁拦回。
> - **复盘触发器目录面双址（开工即撞·顺手根修）**：preflight 报「距上篇复盘 4 天」而 W1390 刚交复盘——根因是 W1390 把系列现役家并入 `archive/docs/复盘报告/`，`REVIEW_DIR` 仍指旧址 ⇒ 目录面看不到 2026-12-01 篇 ⇒ 每批误报，2× 阈值（6 天/60 批/160 提交·W1164 硬拦）时会造成**假阻塞**。改 `REVIEW_DIRS` 双址取最新；另补信号 D（段标题含「复盘报告」）修 W1390 登记面漏认。触发器状态：4 天/31 批/104 提交 → 0 天/0 批/3 提交。
> - **验证（全绿）**：pytest 2092 passed（tests 全树·4 skipped·2082 collected → 本批新增 15 例）；lfs 门禁实跑 rc=0；两件自测（lfs self-test / 触发器 self-test）全过。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/10-方法论沉淀/批次交付流水线.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/superpowers/plans/2026-12-02-lfs-text-purity-failclosed-fix.md、pytest.ini、scripts/batch_cascade.py、scripts/batch_closeout.py、scripts/check_lfs_text_purity.py、scripts/check_review_trigger.py、scripts/gen_tools_inventory.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1391.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1391_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1391_tool_batch.py

### W1390（2026-12-02）：复盘报告与 lfs 修复方案文档批

**本批要点**（W1390 复盘与方案文档批）：

> - **新增①复盘系列 12 月篇**：《工作复盘与优化分析报告-2026-12-01》（archive/docs/复盘报告/·前篇 2026-10-06）——规范结构（执行摘要/一至九/附录 AB）覆盖 W1385-W1389 五批收官周期：CI 红不叠红四张互掩逐层清偿、入口索引两机确定性三连根因链、经验复用 6 项（干净检出复刻取证法/CI 红定性三步/stats 纪元面对账/未推送修复窗/fail-open 双查/隔离推送）、待办 4 项。
> - **新增②lfs 修复方案**：《2026-12-02-lfs-text-purity-failclosed-fix.md》（docs/superpowers/plans/）——git -z 全仓扫描（8 处顺序全对·rc 处理逐站核验）唯一真同族遗留：check_lfs_text_purity `_git_bytes` check=False 无 rc 核⇒门禁假 PASS（潜伏形态）；fail-closed 修法 + 2 道机器锁，随下个内容批落地 ~15 行。
> - **登记**：两目录 INDEX/README 经 gen_folder_docs 拾取（先 add 再 refresh——未跟踪件不可见老坑按正道处置）；stats 刷新；sitemap/搜索索引随 docs 新增 2 页重生成。
> - **勘误注记**：W1389 段计数写作 2074，实为 2077（2081 collected − 4 skipped·3 例确定性锁测试入账滞后于认证跑）——历史段按铁律 8 不改，此注记为凭；本批实测 pytest 2077 passed（tests 全树·4 skipped·2081 collected）。
> - **验证**：第 31 门禁 0 FAIL / 第 45 门禁 0 FAIL / 229 目录；pytest 2077 passed（tests 全树·4 skipped·2081 collected）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、archive/docs/复盘报告/INDEX.md、archive/docs/复盘报告/README.md、archive/docs/复盘报告/工作复盘与优化分析报告-2026-12-01.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、pitfalls.md、docs/superpowers/plans/2026-12-02-lfs-text-purity-failclosed-fix.md、docs/superpowers/plans/INDEX.md、docs/superpowers/plans/README.md、scripts/ENTRY-MAP.md、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1390.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1390_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md

### W1389（2026-12-01）：入口索引 git 参数顺序与跟踪面口径终修

**本批要点**（W1389 入口索引 git 参数顺序终修·CI 收官第三笔）：

> **来源**：W1388 修 docs 跟踪面口径后本地绿、CI 仍 1 FAIL——干净检出复刻锁定真根因：doc_refs 的 git 调用  写在  **之前** ⇒ git 当顶层未知选项 rc=129 ⇒ fail-open 回磁盘口径 ⇒ 本机未跟踪面（S4×93 条）混进提交映射。
> - **终修**：参数顺序归位（ls-files -z 顺序归位）+ 三道机器锁（tests/unit/test_w1388_entry_map_determinism.py）：① doc_refs 输出 ⊆ git 跟踪面（两机不变量·真仓实跑）；② 参数顺序源锁（禁回退）；③ 失败语义锁（tracked=None 仅限非 git 环境的 hermetic 回退）。
> - **W1388 台账回填（E-311 首动作）**：状态→**已收官**（69ba35e89·git 反填）。
> - **验证**：重生成映射 **S4 条目 93→0**·本地 --check 0 FAIL / 249 脚本·不变量测试 3/3·test_gen_entry_map 4/4·ruff 全改动面 0 违规·pytest 2074 passed（tests 全树·4 skipped）。
> - **文件**：CHANGELOG.md、HANDOVER.md、README.md、STRUCTURE.md、AGENTS.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、pitfalls.md、pytest.ini、.github/workflows/README.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、scripts/ENTRY-MAP.md、scripts/gen_entry_map.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1389.txt、scripts/output/_w1389_spec.json、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1388_entry_map_determinism.py

### W1388（2026-12-01）：入口索引 docs 扫描跟踪面口径

**本批要点**（W1388 入口索引 docs 扫描跟踪面口径·CI 收官第二笔）：

> **来源**：W1387 修钩子行后 CI 入口索引仍余 1 FAIL——JSON 侧残留本机未跟踪文档条目（docs/S4-学术投稿/·个人面·git ls-files = 0）。
> - **根因**：gen_entry_map.doc_refs 的 docs 扫描走**磁盘 glob**——本机个人文档（永不入库）被计入提交的映射 ⇒ CI 干净检出重算少一批条目 ⇒ 判失配。与根修①同族（机器态不得进映射）。
> - **根修**：docs 扫描以 **git ls-files 跟踪面**为唯一事实源（真仓库恒走跟踪口径；非 git 环境——单测假根——回退磁盘口径保持 hermetic，真仓库 preflight 五检前置 git 必在）。
> - **W1387 台账回填（E-311 首动作）**：状态→**已收官**（4f707dd2e·git 反填）。
> - **验证**：pytest 2074 passed（tests 全树·4 skipped）·本地 --check 0 FAIL / 249 脚本·test_gen_entry_map 4/4·干净检出复刻待 CI 终判。
> - **文件**：CHANGELOG.md、HANDOVER.md、README.md、STRUCTURE.md、AGENTS.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、pitfalls.md、.github/workflows/README.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、scripts/ENTRY-MAP.md、scripts/gen_entry_map.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1388.txt、scripts/output/_w1388_spec.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/_w1266_allrender.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md

### W1387（2026-12-01）：入口索引钩子扫描确定性根修

**本批要点**（W1387 入口索引钩子扫描确定性根修·CI 收官笔）：

> **来源**：W1386 推送后 CI 唯一红 = Delivery Gate 入口索引 2 FAIL——提交的 ENTRY-MAP 钩子行含本机态引用（历次推送被 Unit Tests/Code Quality 红掩盖·今日清偿后才显形）。
> - **根因**：build_entry_map.collect_entries 钩子扫描「回退本机 .git/hooks」——本机手写 pre-commit（W424 现役钩子）引用 verify_delivery.py ⇒ 本地生成的映射被机器态污染；CI 干净检出无该本机态 ⇒ 重算少一条 ⇒ 2 FAIL。
> - **根修**：钩子扫描只读**已跟踪的 .githooks/**（确定性来源·干净检出本就随检出携带）；本机钩子态由 .githooks/ 承载（W1288 迁仓内·git config core.hooksPath 启用·E-312）。回退分支不存在任何 .githooks 覆盖不了的入口。
> - **验证**：干净检出 worktree 内重算映射与提交态一致（复刻 CI 判定路径）；本地 --check 0 FAIL / 249 脚本；test_gen_entry_map 全过；pytest 2074 passed（tests 全树·4 skipped）。
> - **W1386 台账回填（E-311 首动作）**：状态→**已收官**（6d28e4503·git 反填）。
> - **文件**：CHANGELOG.md、HANDOVER.md、README.md、STRUCTURE.md、AGENTS.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、pitfalls.md、.github/workflows/README.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、scripts/ENTRY-MAP.md、scripts/build_entry_map.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1387.txt、scripts/output/_w1387_spec.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md

### W1386（2026-12-01）：CI 债清偿 forward-fix

**本批要点**（W1386 CI 债清偿 forward-fix·用户三项裁决落地）：

> **来源**：W1385 推送后 CI 定性三笔存量债，用户裁决：verify_delivery E402 import 上移（铁律 8 例外·批准）+ 品牌声明性豁免扩登记（批准）+ npm audit fix（批准）。
> - **Code Quality（ruff scripts/ 全仓·自建置以来首次清零）**：① verify_delivery 三行 import（urllib.request/typing/doc_areas）上移顶部 import 块——E402 ×3 系 W1370 S-2 推送时带上的存量（import 于模块加载时执行与位置无关·语义零变化·铁律 8 例外经用户批准）；② build_entry_map/risk_precheck I001（--fix 导入排序）；③ check_refresh_order/check_path_form E741（l→ln/loc 改名）。
> - **Security 品牌字面量 40 处清零**：① 8 处「backlog 报告指针」（CHANGELOG 历史段×3 / gates.md×2 / _w1378·_w1379 spec / mutation-specs）——判据新增 `_HISTORICAL_POINTER_PATTERNS` **零改动豁免**（字面量来自路径本身、改动即破坏指针精度·CHANGELOG 历史段禁改铁律 8；收敛到 backlog 报告指针一种形态·不放宽任意工作区路径）；② 32 处迁移期历史留痕行（pending/checks 时代的 docstring 用法行与测试功能常量 PENDING_REL 等）——行级 brand-ban 标记（W1062 既有机制·值必须保留字面量的功能行不改值）。判据自检 63/63。
> - **Security npm audit**：xiyouji-agent-web react-router / react-router-dom 2 high（registry 新告警·与提交无关·fixAvailable=True）→ `npm audit fix` 升级（package-lock 15/11 行·生产树 found 0 vulnerabilities），test:server **163 passed / 0 fail**（dev 依赖被 --omit=dev 安装态剪除致本地 tsx 缺失，npm install 补全后复跑即绿——与升级无关）。
> - **W1385 台账回填（E-311 首动作）**：状态→**已收官**（e533516f3·git 反填）。
> - **验证**：pytest 2074 passed（tests 全树·4 skipped）·ruff scripts/ **0 违规**（自建置首次）·品牌 **0 命中** rc=0（自检 63/63）·嵌套推导式 0 处·mutation 38/38·agent-web 163/0。
> - **文件**：CHANGELOG.md、HANDOVER.md、README.md、STRUCTURE.md、AGENTS.md、CITATION.cff、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/pitfalls.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、.github/workflows/README.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、pitfalls.md、scripts/audit_oneoff.py、scripts/build_entry_map.py、scripts/check_no_brand_refs.py、scripts/check_path_form.py、scripts/check_refresh_order.py、scripts/extract_fingerprints.py、scripts/mutation_lab.py、scripts/risk_precheck.py、scripts/verify_delivery.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1386.txt、scripts/output/_w1386_spec.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_audit_oneoff.py、tests/unit/test_build_entry_map.py、tests/unit/test_check_path_form.py、tests/unit/test_check_refresh_order.py、tests/unit/test_extract_fingerprints.py、tests/unit/test_mutation_lab.py、tests/unit/test_risk_precheck.py、xiyouji-agent-web/package-lock.json

### W1385（2026-12-01）：ci_sim 探针缓存注入

**本批要点**（W1385 ci_sim 探针缓存注入 + main CI pytest 债清偿批）：

> **来源**：用户批准「ci_sim 缓存注入值得做」并按 W1384 同款流程开批。排查发现 ci_sim 临时 worktree 天然空缓存（W1301 探针缓存是 gitignore 本地件）⇒ 每次全量采集（graphic scope-all 最重）。
> - **注入（纯加速·零语义改动）**：worktree 建好后把主树 `_svg_probe_cache_{graphic,body}.json` 拷入 worktree `scripts/output/`——W1301 缓存键 = 页 sha + 探针 sha + 口径元数据，任一不匹配探针自动回落全采（fail-closed 在探针自身）⇒ 注入只可能加速、不可能改变判定；缓存件不入库、不进干净断言（`ls-files --others --exclude-standard` 排除 gitignore 件）。实跑 `--ci-steps` 全链：注入打印、两口径探针、还原产物、干净断言全过。
> - **根修（cascade manifest 自 add）**：排查揪出 HEAD 既有第 45 槽 C3 幽灵红——W1384 的级联 manifest 系链后补 spec 行、链后补暂存混进提交，链内 add/refresh/gate 对它全程不可见（gen_folder_docs 按 git 索引收集·W896 口径镜像面）⇒ INDEX.md 少一件入库、HEAD/CI 恒红。修 = `_run_cascade` 在 `--apply` 成功后立即自 add manifest（与 entrymap「产物本步自 add」同范式·E-324）；首版 `'_cascade_files_W%s'` 双 W 拼接被单测当场抓出。本批 INDEX.md 顺带治愈。
> - **清偿 main CI pytest 既有红（11 项·required check「Unit Tests (pytest)」failure 在案）**：① test_verify_failclosed ×8——W1370 S-2 改 `ctx.run` 显式入口后测试夹具 `_Ctx` 未跟（期望 FAIL 的用例「碰巧绿」、期望 OK/WARN 的全红），补同形 run（动态查找 subprocess.run 保 monkeypatch 缝合面）；② test_check_public_repo_secrets——test_check_path_form 样本把完整本机路径字面量写进测试源码被自家扫描器判 local_path（同文件 L58 既有拆写防自伤范式漏照做），照范式修；③ test_w1141 + test_check_placeholder_hash_carrier——W1376 往 gates.md 变异台节写的 7 条建议项用 `N. **` 编号形态混进注册表计数正则（84 真槽+7 建议项=91≠H1 84），改无序形态归纯计数面，顺手修同节字面 `\n\n` 粘连缺陷（第 7 条被塞进第 8 条行内）；④ 文档规范「现役 89 段」→90（verify 实数·N2 同源）。
> - **清偿 guardrails 既有红（E-323 未推送集口径实证）**：mutation_lab.py `cmd_apply` 自 W1372 落地即超结构档上限（complexity 35>15·「先提交再跑判据」致从未被扫），拆分五 helper（目标面同步/单变异应用/门禁执行/单规格编排/还原）归位 + I001/E741 清偿；guardrails 嵌套推导式判据全 scripts 面 8 处存量（motion_ban/color_delta_guard/_w1266_render_legend/plan_template_review/rag×4——均未推送批引入）改写为显式循环（行为不变·各自 self-test/单测对拍）；_w1266_render_legend UP009/B023 顺手清偿。
> - **连带同步**：E-324 入坑表（三处：索引壳反查行 + flow-collab 条目 + 归档叙事）；MUT-014 锚点随 pitfalls_total 429→430 同步（活计数标记的规格锚由守卫测试逼同步·机制按设计工作）；搜索索引与 rss 重生成（HEAD 的 rss 领衔还停在 W1367·顺带治愈）；stats 刷新（pytest_collected 2068→2077·pitfalls 429→430）。
> - **未做（诚实登记）**：RAG page_router 指纹失效机制按裁决随下次动 RAG 批次搭车；scripts/ 面存量 ruff 违规余 6 处（build_entry_map I001、risk_precheck I001、check_refresh_order E741——均非本批文件；verify_delivery E402 ×3 在铁律 8 禁改清单）登记待专项批。
> - **测试**：新增 `tests/unit/test_w1385_ci_sim_cache_injection.py` 10 例（探针缓存注入 4 + cascade manifest 自 add 5 + 变异台目标面同步 1）。
> - **验证**：pytest 2074 passed（tests 全树·pre_push_gate 同面·4 skipped）；ci_sim `--ci-steps` 21 项全 PASS（注入生效 + 干净断言绿）；ruff 改动面 0 违规。
> - **文件**：.agent/skills/puti-shouye/SKILL.md、AGENTS.md、CITATION.cff、CHANGELOG.md、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/pitfalls-detail-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/文档规范.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、pitfalls.md、pytest.ini、scripts/batch_closeout.py、scripts/check_motion_ban.py、scripts/ci_sim.py、scripts/color_delta_guard.py、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1385.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1266_render_legend.py、scripts/output/_w1385_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/plan_template_review.py、scripts/rag/eval/eval_retrieval.py、scripts/rag/page_router.py、site/data/cross-time-danmaku.html、site/data/search-index-docs.js、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/rss.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_check_path_form.py、tests/unit/test_verify_failclosed.py、tests/unit/test_w1385_ci_sim_cache_injection.py

### W1384（2026-12-01）：渲染复核增量缓存

**本批要点**（W1384 收官链效率优化批）：

> **来源**：用户指令「优化一下效率」。先逐段实测定位瓶颈，不凭印象优化。
> - **实测剖析（全链 12m14s）**：`_w1266_render_legend.py --all` **7m25s（占 62%）** · 豁免页模式 40s · mutation 步 95s（刚加） · 两 SVG 探针 <1s（已缓存） · prepare 4.5s · 其余约 2m。**瓶颈是渲染全量重扫，不是新加的 mutation 步**。
> - **根因**：脚本每次对全部含图页重跑浏览器（每页 `wait_for_timeout(2000)` + 导航，180 页），尽管产物里**已存每页 sha**、且第 82 门禁逐页校验「档案 sha == 页面实况 sha」。典型的「有缓存数据、无缓存逻辑」。
> - **根修（页级增量缓存）**：读旧档案 `{page: rec}` → 逐页算 sha（LF 归一，与门禁同口径）→ 命中复用旧 rec、变化页才重扫 → 按当前 targets 输出（删除页自然消失）。两个模式都加。
> - **实测效果**：`--all` **7m25s → 3.8s**（缓存全命中），豁免页 40s → 1.3s；改 1 页后重扫 1 页 = 5.2s。全链预计 **12m14s → 约 4m45s（省 62%）**。第 82 门禁仍 0 FAIL。
> - **fail-open 防护**：旧档案缺判定字段（pageVerdict/verdict/basis/legendItems/visibleLegend/seriesEvidence/consoleErrors/static/svgKinds 任一）⇒ 丢弃该条、回落重扫。防「缓存命中但门禁读到空值」。
> - **未优化项（诚实登记）**：`check_chart_values` 48s 无缓存但已并行 5 workers，加缓存要改生产判据本体、风险收益不成比例，不动；mutation 步 95s 以保真优先，不动。
> - **测试**：新增 `tests/unit/test_w1384_render_cache.py` 4 例（sha LF 归一 / 旧档案缺失损坏 fail-open 到空 / 主循环按 pending 分流 / 门禁 sha 校验未削弱）+ `test_chart_render_probe.py` 共 13 passed。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/batch_closeout.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1384.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1266_render_legend.py、scripts/output/_w1384_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/chart-legend-render-audit.md、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1384_render_cache.py。

### W1383（2026-12-01）：变异测试台接入收官链

**本批要点**（W1383 变异规格自动执行批）：

> **来源**：用户指令「把变异测试台接入收官链」——此前 38 条规格只写在 JSON 里、靠人记得手跑，本批让收官链每批自动执行。
> - **新增 `mutation` 步**（位置：`regsurface` 之后、`csp` 之前）：自建 `../xiyouji-mut-check` worktree → 调 `mutation_lab --prepare` 建基线 → `--apply` 跑全量 → `finally` 清理副本。不破坏 `order[-3:-1]==['csp','cspcheck']` 顺序锁；不写主树文件；`--skip-gate` 时不跳过（本链功能步骤）。
> - **职责边界（治本，非绕过）**：收官链有「禁用 `git add -A`」的源码级锁（防代提他方件），而副本是独立临时仓库、全量暂存无代提风险。把副本基线准备内聚到测试台的 `--prepare` 子命令，收官链只管建副本与清理——而不是在收官链里绕过锁。
> - **测试台两处加固**：① `--prepare` 子命令（refresh + 全量暂存 + 基线提交）；② **`ran=0` 判失败**（rc=2）——此前规格全被跳过（gate_missing/target_missing）时 `bad=0`、rc=0，空跑冒充全过，与 `expect_marker` 同族的假绿。
> - **真跑抓到单测掩盖的 bug**：`cmd_prepare` 初版写 `rc, out = subprocess.run(...)`（CompletedProcess 不可解包）——fake_run 的单测全绿，端到端真跑立即 TypeError。修复后真跑 `ran=38 bad=0`、副本自清理；CLI 冒烟 `--prepare` 通过。新增源码级锁 `test_prepare_has_no_completedprocess_unpack` 防复发。
> - **成本（如实登记）**：约 **95 秒/批**（建副本 14s + 全量规格 71s + 清理），收官链总时长从约 10 分钟增至约 11.5 分钟，换掉「人记得手跑否则规格腐烂」。
> - **验证**：`_run_mutation()` 端到端真跑 `ran=38 bad=0`；46 例收官链测试无回归（含既有顺序锁）；变异相关 17 passed；gates.md 订正过期段落（json_copies/public_layer_coverage 的旧阻断陈述）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/batch_closeout.py、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1383.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1383_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/sitemap.xml、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1383_mutation_step.py。

### W1382（2026-12-01）：公共层覆盖率棘轮规格

**本批要点**（W1382 棘轮规格收官批）：

> **来源**：用户确认「值得」——覆盖最后一个历史 FAIL 频次 >0 的门禁 `check_public_layer_coverage`（第 76 槽）。
> - **新增 2 条规格**：MUT-037（新建页塞 40 个全新私有 class ⇒ `棘轮破`·实测 12.0%→11.6%）· MUT-038 负对照（只带 5 个 ⇒ 保持绿）。规格 36→38，覆盖率 27.4%→**28.3%**（32/113）。
> - **上一批判断错了（关键）**：我原判「棘轮下限 11.8% 必须批量改页几十页才破线，成本高风险大」——**错**。根因是覆盖率 = 公共类数 / 全部使用类数（117/972），**加新 class 只增分母不增分子** ⇒ 单页塞 21 个即破线，40 个留足余量（11.6%）。批量改页的判断来自把「加载面棘轮 0.8%」与「类覆盖率棘轮 11.8%」混为一谈——前者确需 228 页，后者只需一个页面。
> - **历史高频门禁全覆盖**：CHANGELOG 现行 + 5 份归档中 FAIL 频次 >0 的门禁已全部有规格。剩余 81 个频次全为 0（历史从未以 FAIL 出现），清单见 `.workbuddy/reports/mutation-backlog-2026-12-01.md`，按「改到哪块补哪条」增量处理，不再专门刷。
> - **两条原阻断解除**：`check_json_copies` 按注册实参 `--closure-only` 验闭合性（W1381）、`check_public_layer_coverage` 单页破棘轮（本批）——gates.md 已同步。
> - **验证**：38 条全量 `ran=38 bad=0`；pytest 12 passed。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1382.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1382_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/test_mutation_specs.py。

### W1381（2026-12-01）：页面引用闭合变异规格

**本批要点**（W1381 页面引用闭合规格批）：

> **来源**：用户指令「先做 json_copies，public_layer_coverage 留最后」。
> - **新增 2 条规格**：MUT-035（新建页 fetch 未部署 JSON ⇒ `基线外新增 1 条`）· MUT-036 负对照（fetch 已部署 JSON 保持绿）。规格 34→36，覆盖率 26.5%→**27.4%**（31/113）。历史 FAIL 频次>0 的未覆盖门禁只剩 1 个（`public_layer_coverage`·棘轮下限）。
> - **关键判断：对齐注册实参，不验错判据**。此前记「json_copies 需带 135 件真值原件进副本」——**判断错了**。真相：verify 注册的是 `--closure-only`（只判闭合性、跳过对账），该模式在主库与副本基线均绿，**不需要搬运任何文件**。不带该参数跑全量会给 158 条「内容漂移」FAIL，但那是 CRLF/LF 行尾差异（原件 `\r\n`、副本 `\n`，内容相同），且非门禁实际调用面。
> - **一条新的纪律写进文档**：`同一脚本的不同模式可能是完全不同的门禁面` —— 规格必须对齐 verify 注册的 `args`，否则验的是另一套判据。新增 `test_closure_gate_spec_uses_registered_args` 锁：从 verify_delivery 实读注册实参，与规格 args 对拍，注册面变了测试即红。
> - **验证**：两条单跑通过；36 条全量 `ran=36 bad=0`；pytest 11 passed。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1381.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1381_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/test_mutation_specs.py。

### W1380（2026-12-01）：浏览器门禁变异规格

**本批要点**（W1380 浏览器门禁变异规格批）：

> **来源**：用户指令「都做」的收尾——明确要求覆盖两个此前受环境限制的 playwright 门禁（`check_chart_values` / `check_vermilion_solid`）。
> - **根因定位（上一批判断错了）**：此前记为「需 playwright，副本无 node_modules」并把 `NODE_PATH` 指向 `/d/xiyouji/node_modules`——**路径指错**。真相：playwright 装在**主库** `scripts/node_modules/`（被 gitignore 排除），Node 从脚本所在目录向上查找 `node_modules`，故主库能跑、worktree 副本不能。
> - **测试台两项新能力**（`scripts/mutation_lab.py`）：① `node_deps: true` —— 从主库拷 playwright 两包（playwright + playwright-core，19MB）进副本 `scripts/node_modules/`，幂等（已存在跳过），不做则「缺依赖崩溃」会被误记「判红成功」。② `timeout` —— 门禁执行超时秒数（默认 300，浏览器全扫可调大，MUT-034 用 900s）。
> - **新增 2 条规格**：MUT-033 朱砂实底（新建页放 4 块 >400px² 实底 ⇒ `非豁免 4 处`）· MUT-034 可视化数据断言（新建页不在基线内 ⇒ `基线未覆盖 1 页`·fail-closed 拒通过）。规格 32→34，覆盖率 24.8%→**26.5%**（30/113）。
> - **双副本验证**：迭代副本 2 条单跑通过；另建**全新 worktree**（初始无 playwright，`ls` 确认）单跑两条仍通过且跑后依赖自动就位——证明 `node_deps` 自证闭环，非依赖人工预置。34 条全量回归 `ran=34 bad=0`。
> - **防腐烂**：`tests/unit/test_mutation_specs.py` 补 2 例（node_deps/timeout 能力锁 + 两条浏览器规格须声明 node_deps 与 marker），连同既有共 **10 passed**。
> - **MUT-034 的口径说明**：注入触发的是「基线未覆盖」的 fail-closed 拒通过，而非 V2 空图判据——这是门禁设计里明确的规则（新页不在基线不得静默跳过），与 MUT-022 可引用性基线外违规同族，不是退而求其次。
> - **剩余**：83 个未覆盖门禁，其中历史 FAIL 频次>0 的只剩 2 个（`check_json_copies` 需带 135 件真值原件、`check_public_layer_coverage` 是棘轮下限单点注入改不动），其余 81 个频次为 0。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1380.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1380_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/test_mutation_specs.py。

### W1379（2026-12-01）：变异规格补至 32 条

**本批要点**（W1379 变异规格补至 32 条批）：

> **来源**：用户指令「都做」——补频次 1 的 7 条 + 给测试台加副本内提交能力以覆盖 `plan_template`。实际补 8 条，且**副本内提交能力最终未引入**（实测不需要，见下）。
> - **覆盖 17.7% → 24.8%**（20→28/113），规格 **32 条（28 判红 + 4 负对照）**。`--apply` 实测 **ran=32 bad=0**。历史 FAIL 频次 > 0 的门禁**全部覆盖完毕**（剩 85 个全是频次 0，即历史 CHANGELOG 从未以 FAIL 出现）。
> - **新增 8 条**：MUT-025 移动视口（删 `.site-footer nav` 的 flex-wrap ⇒ `违规 1`）· 026 产物服务地址（塞 localhost ⇒ `回环/内网地址硬编码`）· 027 仓库布局（根目录建未声明文件 ⇒ `未声明文件`）· 028 治理契约（启动 Prompt 第 3 步改第 9 步）· 029 回退块保真（`EMBEDDED_DATA` 改 `EMBEDDED_MOCK` ⇒ `变量名含 MOCK`）· 030 计划方案合规（0 字节计划件 ⇒ `0 字节`）· 031 元信息块（新正文缺四行血缘 ⇒ `缺 '> 生成来源：' 行`）· 032 设计令牌对账（`--ink` 定义改名 ⇒ `问题 2`）。
> - **关键判断：省掉一层机制**。原以为 `plan_template` 需「副本内提交」才能验（它判 `merge-base..HEAD` 新增计划），实测其**目录卫生判据**（0 字节 / 非 .md 扩展名）直接扫目录 ⇒ `create_file` 造 0 字节件即判红（MUT-030）。同类 `check_frontmatter` 走基线清单而非 git diff（MUT-031）。⇒ 未引入提交能力，避免造用不上的代码。
> - **两处环境边界（如实记录）**：`check_json_copies` 需连同 `scripts/output/data`（135 件真值原件）带入副本——补入后基线转绿；`check_public_layer_coverage` 是棘轮下限（11.8%），单点注入改不动到阈值以下——这两条不硬配假规格。
> - **一处踩坑**：补入 data 原件后未重刷目录文档 ⇒ 负对照 MUT-020 从绿转红（`C3 文件清单漂移`）。重刷并提交基线后恢复。教训：副本改文件集后必须 `gen_folder_docs --refresh` 再提交基线。
> - **清单刷新**：`.workbuddy/reports/mutation-backlog-2026-12-01.md` 现为 85 条（频次全 0），含逐条阻断原因。
> - **验证**：`--apply` ran=32 bad=0；覆盖率 24.8%；`pytest test_mutation_specs` 通过。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/gates.md、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1379.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1379_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html。

### W1378（2026-12-01）：测试台造索引态与规格增补

**本批要点**（W1378 测试台能力扩展 + 规格增补批）：

> **来源**：用户三项指令——① 让副本能造索引态（解锁「提交范围」判据）② 继续补 可引用性 / 计划方案合规 / 可视化数据 ③ 输出未验证 93 门禁的频次清单。
> - **测试台两项新能力**（`scripts/mutation_lab.py`）：① `"stage": true` —— 把注入后的文件 `git add` 进副本索引，收尾 `git reset` 还原，供读索引的判据使用；② `create_file` 变异类型 —— 新建文件（验证「新增文件」类判据），收尾删除。
> - **新增 4 条规格**：MUT-021 提交范围（索引塞入任何 spec 都不含的新文件 ⇒ `代提风险`）· MUT-022 可引用性（新建无锚点可视化页 ⇒ `基线外违规`）· MUT-023 提交范围**负对照**（暂存在 spec 内的文件应保持绿）· MUT-024 图表内容完备度（新建含图页但图元无 tooltip ⇒ `无 tooltip 可查细节`）。
> - **覆盖率 15.0% → 17.7%**（20/113），规格 24 条（20 判红 + 4 负对照），`--apply` 实测 **ran=24 bad=0**。
> - **两处实测踩坑（均已修）**：① `create_file` 分支被前置的「目标文件必须存在」检查挡死 ⇒ 先改存在性判定（`type != create_file` 才校验）；② `check_commit_scope` 有「按文件集反查 spec」兜底 ⇒ 暂存既有文件不判红，必须造**任何 spec 都不包含**的新文件才验得到判据。
> - **计划方案合规 / 可视化数据 的边界（如实记录）**：`check_plan_template` 只判 `merge-base..HEAD` 的新增计划 ⇒ 需「在副本里提交」能力，本批不做；`check_chart_values` 需 playwright（副本无 node_modules）⇒ 不可跑；改用可静态运行的 `check_chart_content_completeness`（第 82 槽）代表「可视化数据」面。
> - **未验证清单**：93 个门禁按历史 FAIL 频次排序（口径=CHANGELOG 现行+5 份归档 16747 行，同行含段名且含 FAIL/判红），含逐条阻断原因，落 `.workbuddy/reports/mutation-backlog-2026-12-01.md`（不入 docs，避免与批次门禁耦合）。
> - **验证**：`pytest tests/unit/test_mutation_specs.py + test_mutation_lab.py` 8 passed（新增 stage/create_file 能力锁与 create_file 残留断言）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1378.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1378_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/test_mutation_specs.py。

### W1377（2026-12-01）：变异规格按频次增补

**本批要点**（W1377 变异规格按 FAIL 频次增补批）：

> **来源**：用户指令「按频次补一批规格」。先按 CHANGELOG（现行 + 5 份归档，16747 行）统计「FAIL 行中提及门禁段名」的频次，再按频次从高到低挑可执行的门禁，不按字母序。
> - **频次实测（top）**：搜索索引 21 · 目录文档 15 · 文档口径 7 · 提交范围 6 · 可引用性 5 · 可视化数据 5 · 计划方案合规 5 · 坑表编号 4 · 索引健康 3 · 脚本覆盖/降级声明/朱砂实底/内联语法/设计令牌/元信息块 各 2。
> - **新增 8 条**：目录文档（45·频次 15）· 文档口径（31·7）· 索引健康（17·3）· 脚本覆盖（42·2）· 降级声明（30·2）· 数据集清单（63）· 内联残留 · 目录文档负对照。全部在 worktree 实跑核验，**17 条判红 + 3 条负对照**。
> - **覆盖率 8.8% → 15.0%**（17/113）；其余 96 个门禁仍是未验证的 oracle，已在 gates.md 如实标注。
> - **副本方法换了（关键经验）**：瘦拷贝（只拷文本件，27 秒）只能覆盖约 10 个门禁——目录文档/文档口径/脚本覆盖 等基线直接红（缺图片与 `scripts/output` 派生件）。改用 **`git worktree add --detach`**（实测 20 秒 / 979MB，完整检出 + 独立 git），高频门禁才跑得起来；建好后须跑一次 `gen_folder_docs --refresh` 并提交基线。
> - **测试台补 `args` 支持**（W1377）：报告型门禁（如 `check_folder_docs --gate`）不带参时 rc 恒 0，规格会「通过」却没验判据——这类假通过比没规格更危险。
> - **排除项（如实记录）**：`check_vermilion_solid` / `check_chart_values` 依赖 playwright，副本无 `node_modules` ⇒ 无法在此环境配规格；`check_commit_scope` 判据读暂存区，测试台不建索引 ⇒ 暂不覆盖。
> - **验证**：`mutation_lab --apply --worktree ../xiyouji-mut` ⇒ **ran=20 bad=0**（含前 12 条在同一 worktree 的复跑）；`pytest test_mutation_specs + test_mutation_lab` 7 passed。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/gates.md、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1377.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1377_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html。

### W1376（2026-12-01）：变异测试规格补齐

**本批要点**（W1376 变异测试规格补齐批）：

> **来源**：S-4 收尾后遗留项——变异测试台只有 2 条未核实的示例规格（`_status: unverified`），`--coverage` 的 1.8% 不可当真实覆盖率。本批把规格补到 **12 条（10 判红 + 2 负对照）**，全部实跑核验。
> - **覆盖率由 1.8% 升到 8.8%**：113 个门禁中 10 个已有「注入缺陷必转红」的证明；其余 103 个仍是未验证的 oracle（文档已如实标注）。
> - **两处假阳性根修**（不修则「虚假通过」）：① `.js` 门禁原用 `sys.executable` 启动 ⇒ Python 解析 JS 必然 SyntaxError、退出码非零 ⇒ 被记成「门禁判红」；改为按扩展名选 `node`。② 新增 `expect_marker` 字段：判红还必须由**判据自己**打出预期字样，否则「脚本崩了 / 参数错」都会被算成「抓到缺陷」。
> - **两条负对照（MUT-011/012）不可省**：一条插无关 CSS 注释、一条新增合法坑表条目（全新 E-401），门禁必须保持绿——否则「永远红的门禁」也能通过全部 FAIL 规格。
> - **十处注入（均已实测转红）**：坑表重号（54）· 删 @AGENTS.md 指针（32）· 未定义 CSS 变量（34）· 同行声明缺分号（35）· 内联脚本语法错（内联语法段）· 双引号翻倍腐蚀（腐蚀插件段）· chapter 内嵌统计减一（40）· 搜索索引标题篡改（46）· 破坏 gates.md 第 84 条编号形态（41）· 残缀选择器（36）。
> - **关键前置（写进文档与规格 `_precondition`）**：副本必须是**独立 git 仓库且有一次基线提交**——`check_pitfall_id_unique` 用 git 差分识别「新增条目」，无基线时重号只能降级为 NOTE（本批实测：先是 0 FAIL，建基线后立刻转红）。瘦拷贝实测 6345 文件 / 199MB / 27 秒。
> - **防腐烂**：新增 `tests/unit/test_mutation_specs.py` 4 例——schema 与 id 唯一、每条 `script/target/find` 必须仍在仓库里（改判据文本即测红，逼同步更新）、负对照至少 2 条、测试台两处根修的存在性锁。
> - **双副本验证**：迭代副本 12/12 ok；另建**全新副本**（含独立基线）复跑仍 12/12 ok（`ran=12 bad=0`），排除「只在被改过的副本上成立」。
> - **文档**：`docs/agent/gates.md` 新增「判据变异测试台（X-3）」节（可直接粘贴的建副本命令 + 12 条规格表 + 覆盖率口径）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、docs/agent/gates.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1376.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1376_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_mutation_specs.py。

### W1375（2026-12-01）：收官链新增 entrymap 步

**本批要点**（W1375 收官链 entrymap 步批）：

> **来源**：W1374 把「入口索引过期」挂成门禁后，代价是每批可能多一步手跑重生（文档提及面一动就过期）。用户裁决按方案 1 治本：**把重生塞进收官链**。
> - **新增步骤 `entrymap`**（位置：`index` 之后、`docnums` 之前）：跑 `gen_entry_map.py` → 把 `scripts/ENTRY-MAP.md` 与 `scripts/output/entry-map.json` 入暂存 → 再跑 `--check` 自校验。三步任一失败即中止整链（fail-closed，不带病提交）。
> - **为什么排在这个位次**：索引的「文档指令」类取自 docs/ 与根级治理文档里的 `scripts/<name>` 提及面，而 cascade / refresh / stats / versions / index 五步都会改这些文档 ⇒ 早于它们生成必留陈旧（W1374 实证：gates.md 加一句提及就让门禁判红）。排在 `index` 之后 = 提及面已定稿。
> - **为什么步骤内自 add**：`add` 步在链首（生成器按 Git 索引收集须前置），本步产物在其后写出 ⇒ 不自行入暂存必触发 C4-f「工作树未提交残留」。
> - **顺序锁**：既有断言全部保持——`versions == stats+1`、`cascade/archive` 居首、`csp/cspcheck` 末两个改文件步、`gate` 居尾。
> - **测试**：新增 `tests/unit/test_w1375_entrymap_step.py` 4 例（声明序 index<entrymap<docnums / 行为锁两次调用且第二次带 --check / 生成器非零退出即 False 且不再 check / 两产物都进 pathspec）；连同 `test_w1102`/`test_w1114`/`test_w1124` 共 **42 passed** 无回归。
> - **自证**：本批收官链自身就跑过这一步（日志出现 `[entrymap] gen_entry_map -> OK` / `[entrymap] --check -> OK`），即本批提交内的索引是由新步骤生成并暂存的，不是手跑。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/batch_closeout.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1375.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1375_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_w1375_entrymap_step.py。

### W1374（2026-12-01）：入口索引挂载为门禁

**本批要点**（W1374 入口索引挂门禁批）：

> **来源**：用户指令「把 --check 挂进第 45 槽旁」。S-4 方案 B 的索引此前只能手动跑，本批把「索引过期」变成红灯。
> - **挂载形态**：新增 **无编号** 严格段「入口索引」（`gen_entry_map.py --check`，执行位紧跟第 45 槽「目录文档」）。**不编号的理由**：给 39 个既有槽顺延重编号要改 CHANGELOG 与全部文档引用，风险远大于收益；本仓本就有 18 个无编号 Gate 段，`gate_count` 仍取「第 N 槽/门禁」max=84 不变（计数链零churn）。
> - **三处同源改动**（缺一律启动期断言炸）：`EXPECTED_SECTION_NAMES` 插「入口索引」、`_STRICT_GATES` 插同名 Gate、`SCOPE_DOCS_SECTIONS` 登记（docs 档同跑·约 1s，不占 full-only）。
> - **防假绿**：`--check` 成功/失败都补汇总行 `---- 入口索引门禁：N FAIL / N 脚本 ----`，严格段以该行为 marker（缺行=未真正执行即 FAIL）；退出码语义 0 一致 / 1 过期 / 2 产量守卫。
> - **实测（本条最有说服力）**：挂载后首跑即**红**——因为 `verify_delivery.py` 的 fail 文案里写了 `python scripts/gen_entry_map.py`，该引用让 `gen_entry_map.py` 的入口来源从「单测覆盖」变成「脚本互调」，索引数据随之过期。重生成后转绿：**249 脚本 · 门禁 77（+1，生成器自身已被门禁调用）· 单测 42**。即门禁上线即自证有效，不是空转。
> - **文档**：`docs/agent/gates.md` 第 45 条追加「相邻无编号段」小节（触发场景 / 为何不编号 / 修法 / 防假绿 / 单测）。
> - **验证**：`pytest tests/unit/test_gen_entry_map.py` 4 passed（新增两条汇总行断言）；`--scope docs` 该段 `0 FAIL / 249 脚本`。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/agent/gates.md、scripts/ENTRY-MAP.md、scripts/gen_entry_map.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1374.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1374_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/verify_delivery.py、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/test_gen_entry_map.py。

### W1373（2026-12-01）：S-4 入口索引生成与 Backlog 对账

**本批要点**（W1373 S-4 方案 B 落地 + Backlog 对账清偿批）：

> **来源**：S-4 前置重估（W1372 后续）判定物理分层（方案 A）不值得——344 处引用、漏一处不报错；改为**逻辑分层**：生成入口分类索引。同批清偿 W1021 触发器点名的 Backlog 对账（52 批 ≥ 25）。
> - **新增 `scripts/gen_entry_map.py`**：七类入口（挂门禁 / CI / 钩子 / Makefile / 脚本互调 / 单测覆盖 / 文档指令 / 无入口）按优先级各归一类，产出 `scripts/ENTRY-MAP.md`（人读）+ `scripts/output/entry-map.json`（机读）。实测 **249 脚本：门禁 76 · CI 27 · 钩子 0 · Makefile 12 · 脚本互调 58 · 单测 43 · 文档 4 · 无入口 29**。
> - **三处口径防错**（每处都是先做错再抓出来的）：① 只按门禁/CI/钩子/文档归类时 73 个脚本落「无入口」，其中大量 `check_*.py` 实为**被其他脚本调起的子检查** ⇒ 补「脚本互调」类；② 裸文件名匹配会把「注释里提一句」算成调用 ⇒ 加 `STRONG_CTX` 强弱分流（行内需含 `scripts/`/`import`/`subprocess`/`Popen`/`runpy`/`exec(`），弱引用只进 JSON 的 `weak_refs`；③ 单测多用 `import x as y`（无 `.py` 字样）⇒ 补 import 形态解析。
> - **`build_entry_map.py` 两处改造**：抽 `collect_entries(root)` 供生成器复用（扫描口径单一事实源）；**ROOT 由固定 3 层改向上搜索** —— 落地 `scripts/` 后原实现把 ROOT 指到盘根，缺省运行实测「入口数 0、扫盘根下的 .github」，与 W1372 修的 `mutation_lab` 同族（跨位置复用禁写死层数）。
> - **Backlog 对账（52 批点名·清偿）**：未决待办 0 条；登记滞后 3 行清偿（W1366/W1367 反填；**W1320 行原残 11 格** ⇒ 状态列被挤到第 8 格 ⇒ 触发器 in-flight 判定与 `ledger_backfill` 列定位双失能，整行重写为规范 7 格）；计数链现势核对全一致（pitfalls 429=实算 429 / gate_count 84 槽 vs verify 89 段双口径各自成立 / a4 209 / a3 215）；方向清单陈旧项 1 条订正（V4 竖版图表专项已于 W1331 落地，原文「尚未立项」过期）。
> - **验证**：`tests/unit/test_gen_entry_map.py` 4 例（优先级链含 Makefile tab 行 / 强弱分流不洗白 / 确定性 + `--check` 判过期 / 两道守卫 fail-closed）；`--check` 幂等通过；第 42 槽 0 FAIL；第 45 槽刷新后 0 FAIL（scripts/INDEX.md 260 件）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/ENTRY-MAP.md、scripts/INDEX.md、scripts/build_entry_map.py、scripts/gen_entry_map.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1373.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1373_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/entry-map.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_gen_entry_map.py。

### W1372（2026-12-01）：备件批 3：变异测试台与风险预判落地

**本批要点**（W1372 备件批 3 落地批）：

> **来源**：备件包批 3——把「判据变异测试台」与「提交前风险预判」两件只读工具落到仓库，并补齐第 42 槽测试面。
> - **变异测试台（A-6）**：`--apply` 在副本注入缺陷 → 跑门禁 → 无论成败 `finally` 还原原文件；主工作树与其祖先一律拒绝；`target` 越界拒绝。规格文件改为入库路径 `scripts/output/mutation-specs.json`（当前 2 条示例，标注 `_status: unverified`，`covered` 不可当真实覆盖率）。
> - **落地时抓到一处真缺陷**：`ROOT` 原用固定层数推导，备件包内是 3 层、落到 `scripts/` 是 1 层 ⇒ 落地后 `--coverage` 报 `gates=0`。改为向上搜索 `pytest.ini`/`.git` 定位仓库根，两个位置均得 `gates=113`。
> - **风险预判（C-1）**：规则表驱动（RK-1…RK-6），按路径形态提示「大概率踩哪几个槽 + 建议先跑哪条判据」；**只提示不阻断**（缺省退出码恒 0，`--strict` 才有 HIGH 时返回 1）；RK-1b 按 docs 正文计数形态升 HIGH；RK-5 为成对规则（docs 改动同时带 CHANGELOG 则不命中）。
> - **测试**：新增 `test_mutation_lab.py`（3 例：仓库根解析 / 主树拒绝 / 注入后还原）与 `test_risk_precheck.py`（4 例：RK-3 命中不阻断 / strict 返回 1 / RK-5 成对抑制 / JSON 结构），合计 7 例通过。
> - **第 42 槽**：两工具均由测试面覆盖，0 FAIL（未新增豁免行）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/INDEX.md、scripts/mutation_lab.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1372.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1372_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/mutation-specs.json、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/risk_precheck.py、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_mutation_lab.py、tests/unit/test_risk_precheck.py。

### W1371（2026-12-01）：收官链 add 步路径截断守卫

**本批要点**（W1371 收官链 add 步路径截断守卫批）：

> **来源**：W1370 收官时 `[add]` 报「跳过 3 个尚不存在的路径：ocs/…、cripts/…」，追查确认**不是** `batch_closeout` 的缺陷——`collect_paths` 解析 spec 行正确（实测 33 项零截断），截断来自调用方脚本「先 strip 再去 [3:]」（` M path` → `M path` → 切掉 `path` 首字符）。本批修的是**暴露面**：错误路径原本被当「尚未创建」静默跳过，一路带到第 45/31 槽才以「工作树未提交残留」显现。
> - **改法**：`_add_paths` 对缺失项做反查——用 `git ls-files`（含未跟踪未忽略）建「去前 k 字符」索引，若某缺失路径恰好等于某真实路径去掉前 k 字符（k≤3），判为截断并 **fail-closed**（不做部分暂存），同时打印「错误值 ⇒ 应为值」。
> - **验证（三向）**：`cripts/verify_delivery.py` ⇒ rc=False 且提示「应为 scripts/verify_delivery.py（去前 1 字符）」；真实路径 ⇒ rc=True 正常 add；真·未落盘报告件 ⇒ 仍按原设计跳过且 rc=True（不误伤 W1114 口径）。
> - **未改**：`collect_paths` 的解析逻辑与 W1114 的「不存在则跳过」语义保持不变，只在疑似截断时升级为阻断。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、scripts/batch_closeout.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1371.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1371_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html。

### W1370（2026-12-01）：去猴补丁：显式 ctx.run 与段数去硬编码

**本批要点**（W1370 去除 subprocess 全局猴补丁批）：

> **来源**：备件包 S-2；S-1 经复核发现前提不成立（段自洽锁已做成员双向断言），降级为「段数去硬编码」并随本批完成。
> - **改造**：`subprocess.run = self._scoped_run` 全局猴补丁删除，改为 `_RAW_RUN` 常量 + `ctx.run()` 显式入口；4 个执行点（简单段/严格段/docs 链接/a11y）改走 `ctx.run`，3 处 module 级 git 助手显式走 `_RAW_RUN`。
> - **顺带消除时序陷阱**：原注释记录的「补丁装早了会让 auto 档退化为 docs 子集」不再存在——助手显式走真实调用。
> - **S-1 前提订正**：模块头原写「65 段」实为 89 段；且 `_check_section_lock` 早已对「缺段/多段」双向判红 ⇒ 单注册表重构的收益远低于估算（2 天），改为段数运行时实读、不在文档写死。
> - **验证（三档对照）**：`--scope docs` 改前改后逐行一致（132 OK · 51 段 · 0 差异）；`--scope auto` 退出 0；`--scope full --no-replay` **89/89 段 · OK 95→96 · FAIL 1→0**，唯一差异是另一处独立修复（第 45 槽目录文档）由红转绿。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1370.txt、scripts/output/_vermilion_solid_cache.json、scripts/output/_w1266_allrender.json、scripts/output/_w1370_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、scripts/verify_delivery.py、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、site/sitemap.xml。

### W1369（2026-12-01）：备件批 2 落地：坑表指纹抽取与入口脚本映射

**本批要点**（W1369 备件批 2 落地批）：

> **来源**：备件包批 2——把只读分析工具落到仓库，并补第 42 槽测试面（不走豁免，避开 --save-baseline 被历史未分类脚本阻断的问题）。
> - **A-3 坑表指纹抽取**：多源自动发现（root pitfalls.md + docs/agent/pitfalls-topics/*.md，空源自动跳过），实测 **429 条 / 288 带 E-NN**（141 条无号、68 条无修法段）；产量下限守卫 --min-entries 300，低于即退出码 2 且不写产物。
> - **A-4 入口脚本映射**：识别「解释器 + scripts/路径」强引用与同现路径弱引用，实测 **12 入口 / 55 脚本**；钩子入口优先在版 .githooks 并写 hook-source 元条目；守卫 --min-entries 6 / --min-scripts 30。
> - **测试面**：新增 test_extract_fingerprints.py（2 例：解析计数与编号抽取 / 产量守卫 fail-closed）与 test_build_entry_map.py（3 例：workflow 强引用 / .githooks 优先于 .git/hooks / 脚本数守卫），**5 passed**。
> - **第 42 槽**：两工具均由测试面覆盖，0 FAIL；未新增豁免行、未重建 baseline。
> - **验证**：pytest 5 passed；check_script_coverage 0 FAIL；两工具落地后正样本条目数与源码实测一致。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/INDEX.md、scripts/build_entry_map.py、scripts/extract_fingerprints.py、scripts/output/INDEX.md、scripts/output/README.md、scripts/output/_cascade_files_W1369.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1369_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_build_entry_map.py、tests/unit/test_extract_fingerprints.py。

### W1368（2026-11-30）：对抗审查清偿 + 备件批 1 落地

**本批要点**（W1368 对抗审查清偿 + 备件批 1 落地批）：

> **来源**：AIOps 备件批 1 落地前项目五检被 W1164 硬拦（对抗审查距 W1327 已 40 批 ≥ 20×2）⇒ 按 docs/agent/adversarial-audit-prompt.md 派发 A–G 全仓只读审查，得 P1×1/P2×8/P3×10；本批先修完 A 组 9 项再落地批 1。
> - **A 组 9 项全修（逐项实测）**：① P1 mutation_lab --apply 原只判 isdir ⇒ 传 `.` 即接受主工作树且改写无还原；改 realpath 三重拒绝 + 写前备份 finally 还原；修此条另抓 2 缺陷（门禁路径与 cwd 重复拼接致 Python exit 2 被误记判红成假 ok、_inside 对盘根 D:// 比较恒假）。② 测试根定位由 parents[3] 改向上搜索，定位失败抛错而非 skip（原迁 tests/unit 后 7 条全 skip 仍显示绿）。③ 测试补 scripts/<name> 字面量锚点满足第 42 槽兼容分支。④ check_refresh_order 补 git 返回码分支 + XY 语义（MM 判违规）。⑤ audit_oneoff 空集不再 return 0 绕过守卫。⑥ apply_batch 改三阶段（预检→复制→暂存），冲突批次零复制。⑦ preflight C1 比集合、C7 改 json 解析预约表。⑧ build_entry_map 优先在版 .githooks。⑨ check_path_form 排除表按目录名逐段判断（--scan archive 806→0）。
> - **落地三工具**：check_path_form.py（502 文件 0 违规；扫描面守卫 ≥300 防「没扫到」伪装「零违规」）、check_refresh_order.py（未暂存/MM 判违规，git 失败不再当无改动）、audit_oneoff.py（1043 文件 → 190 无引用；空集走守卫）。统一契约：低于阈值 ⇒ 退出码 2 + 不落盘 + 逐项诊断。
> - **自伤修复**：检查器把自己的 docstring 示例判 P1；P3 Set-Content 规则对 .py 天然误报（该串在非 ps 文件里只能是字符串）⇒ 收窄到 .ps1/.psm1，--scan scripts tests 由 3 违规降为 0。
> - **第 42 槽**：A-1/A-2 走测试面（4+3 例），A-5 补 test_audit_oneoff.py（2 例）⇒ 0 FAIL；未走豁免（--save-baseline 因 3 个历史脚本未分类而拒绝重建）。
> - **验证**：pytest 三份单测 9 passed；check_script_coverage 0 FAIL；台账体积窗触发后按门禁指引执行 archive_ledger_rows.py --apply（迁出 W1308-W1309，正本 59 行）。
> - **文件**：.github/workflows/README.md、AGENTS.md、CHANGELOG.md、CITATION.cff、HANDOVER.md、README.md、STRUCTURE.md、archive/docs/AGENTS-ARCHIVE.md、archive/docs/CHANGELOG-ARCHIVE.md、archive/docs/W批次编号对账表-ARCHIVE.md、archive/docs/archive-log.jsonl、archive/docs/file-index-ARCHIVE.md、archive/docs/workflows-readme-history.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/项目说明.md、docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md、pytest.ini、scripts/INDEX.md、scripts/audit_oneoff.py、scripts/check_path_form.py、scripts/check_refresh_order.py、scripts/output/_cascade_files_W1368.txt、scripts/output/_w1266_allrender.json、scripts/output/_w1368_spec.json、scripts/output/chart-legend-render-audit.json、scripts/output/file-index.md、scripts/output/stats-changelog.json、scripts/output/stats-index.md、scripts/output/stats.json、scripts/output/svg_text_contrast_graphic_report.json、scripts/output/svg_text_contrast_report.json、scripts/output/tools-inventory.md、site/data/cross-time-danmaku.html、site/data/tag-cloud.html、site/dukou-engine.html、site/index.html、tests/unit/INDEX.md、tests/unit/README.md、tests/unit/test_audit_oneoff.py、tests/unit/test_check_path_form.py、tests/unit/test_check_refresh_order.py。

### W1367（2026-11-29）：第 43 门禁抗抖动与诊断明细 + release 批次号截断修复

**本批要点**（W1367 第 43 门禁抗抖动与诊断明细 + release 批次号截断修复批）：

> - **触发事件**：W1366 推送后 CI 首跑「第 43 门禁 可视化数据断言：6 FAIL」判红，**重跑即绿**；本地同提交态实跑 0 FAIL（228 页 · probe_error 0 页）⇒ 判定为 CI 端偶发 flaky，而非代码缺陷。
> - **根因（三处）**：① 第 43 门禁 **fail-closed**——任何页面探针异常/超时即整页记 FAIL，叠加单页硬超时 25s ⇒ CI 上偶发慢页被放大成整槽红（6 页 probe_error）；② `verify_delivery.py` 的标准 tail 只回显 **stdout 末 1 行** ⇒ 失败页面名不进 CI 日志，每次 flaky 只能靠重跑定位；③ `.github/workflows/release.yml` 的批次号提取用 `grep -oE 'W[0-9]{3}'` ⇒ 把 `W1366` 截成 **W136**，每次发布的「本版内容批次」都写错。
> - **修法（三处对齐）**：① `check_chart_values.js` 新增纯函数 `isTransientProbeError`（**只认超时类**，真缺陷不重试）⇒ 超时**整页重试一次**；单页超时 25s→40s；重试标记经 `judgeProbe` 透传到汇总行（标注「重试后仍失败」）。② `verify_delivery.py` 把 `fail_tail` 参数化推广为 **stdoutN**（`stdout4` 向后兼容），第 43 槽设 `stdout6` ⇒ 失败回显带出 probe_error 页与 FAIL 明细行。③ release 提取正则改 `W[0-9]{3,4}`（兼容三/四位数）。
> - **判定强度不降级（注入式负向证明）**：把单页超时临时压到 1ms 实跑 ⇒ 3 页全部标「(重试后仍失败)」，汇总仍 **18 FAIL / exit 1** ⇒ 重试只吸收瞬时抖动，真失败照红。
> - **守卫**：新增 `tests/unit/test_w1367_gate_resilience.py` **6 项单测**——脚本内建自检全绿（含新增「T13 瞬态判定」）· 第 43 槽 fail_tail=stdout6 · stdoutN 回显带出明细行 · stdout4 旧口径不变 · release 正则兼容 3/4 位且从真实 CHANGELOG 首段抽到完整四位数 · 重试路径与瞬态判定函数在位。
> - **过程实测踩坑**：守卫单测首跑 1 红 5 绿——自写的 `_code_lines` 漏了 `f.read()`（把文件对象当字符串用）⇒ 修正后 6 绿。
> - **验证**：`node scripts/check_chart_values.js --self-test` **13/13 通过** · release 提取实跑得 **W1366**（修前 W136）· 注入漂移下「重试发生 + 判定不降级」双证 · verify 43 槽失败回显带出页面名。
> - **文件**：`scripts/check_chart_values.js`、`scripts/verify_delivery.py`、`.github/workflows/release.yml`、`tests/unit/test_w1367_gate_resilience.py`、`docs/00-导读/W批次编号对账表.md`（W1367 认领行）、`scripts/output/_w1367_spec.json`。


### W1366（2026-11-29）：pre-push hook 批次号提取与「本批已推笔数」判据绑定修复

**本批要点**（W1366 pre-push hook 批次号提取与「本批已推笔数」判据绑定修复批）：

> - **根因（三层·可复算取证）**：① `.githooks/pre-push` 用 `grep -oE "W[0-9]{4}"` 提取批次号，**只认大写 W**，而仓内提交标题的批次号主体是**小写** `w####`（`fix(w1365): …`）⇒ 提取恒为空；② `_batch_pushed_count` 的匹配是 `batch in ln`（**大小写敏感子串**）⇒ 即便显式传大写 `W1363` 也只误匹配到 1 笔（该批实际 6 笔）；③ batch 为空时短路 ⇒ n=0 ⇒ 判据**恒静默恒绿**（声明≠落地·铁律 E1）。
> - **取证（改前·可复算）**：`W1363`→n=1（不告警·阈值 n≥2）；`w1363`→n=6（告警）；`''`→n=0（静默 PASS）。Git Bash 实跑：旧写法在真实 HEAD 标题 `fix(w1365): …` 上提取为空，新写法得 `W1365`。
> - **修法（三处对齐）**：① hook 提取改 `grep -oiE "w[0-9]{4}" | tr "[:lower:]" "[:upper:]"`（大小写不敏感 + 规范大写）；② `ci_sim.py` 抽纯函数 `_extract_batch` 与 `_count_batch_subjects`（匹配改大小写不敏感），`_batch_pushed_count` 支持**注入标题列表**（单测不依赖会滚动的 `git log -n 40` 窗口）；③ 批次号解析不出时**判红**（fail closed·不静默当 0），batch 传空时用 HEAD 标题兜底提取、显式值优先。
> - **守卫（教训转机器判据）**：新增 `tests/unit/test_ci_sim_batch_binding.py` **10 项单测**——提取四形态、匹配大小写不敏感、空 batch 判红、HEAD 兜底提取、注入式计数，以及「hook 提取命令必须带 `-i`」的**可执行行**断言。
> - **过程实测踩坑**：守卫断言若做**全文匹配**，注释里为教学保留的旧写法会被误判为残留 ⇒ 断言只认**可执行行**（既有口径）——首轮单测因此 1 红 9 绿，修正后 10 绿。
> - **验证**：改后 `W1363`→n=6（触发告警）、`w1363`→n=6、空 batch→兜底 `W1365` n=3；Git Bash 四种 subject 实跑通过；`pre_push_gate.py` 真全量绿。
> - **文件**：`.githooks/pre-push`、`scripts/ci_sim.py`、`tests/unit/test_ci_sim_batch_binding.py`、`docs/00-导读/W批次编号对账表.md`（W1366 认领行 + 收官回填）、`scripts/output/_w1366_spec.json`。


### W1365（2026-11-28）：热力图暗色态色阶不可见修复（10 页·ZH/EN 各 5）

**本批要点**（W1365 热力图暗色态色阶不可见修复批）：

> - **根因（CI 实证）**：暗色门禁（`check_dark_state_gate.js`）判「深底上相对亮度 **Y<0.16** 的填充图形为 invisible」。命中 8 页 × 10 处，全部是**热力图色阶的深端**——YlOrRd 深红端 rgb(163,1,38) 的 Y=0.076、Blues 深端 rgb(9,69,137) 的 Y=0.062，在暗底 rgb(26,23,20) 上不可见。**与本批无关的存量页另有 10 页**（未进 charts 面或未渲染）。
> - **修法（对齐仓内 W993 既有范式）**：暗色态换**中明度同族色阶**——贝尔宾/凝聚度热力图用暖纸色阶 `['#eac4ae','#ddaa90','#d09274','#c07a5c']`、叙事学 12d/16d 用蓝阶 `['#b3d4e8','#8fbfdd','#6ba3c9','#4a83ad']`。两条色阶保持**「浅=低分、深=高分」方向**，故页面文案「颜色越深=越高」不必改。
> - **数值证明（离线，256 步采样）**：暖纸色阶 minY=0.259、灰字最差对比 5.37；蓝阶 minY=0.207、灰字最差对比 4.46 —— 均过门禁阈值（Y≥0.16）与 WCAG 1.4.11（≥3:1）。**端点不约束相对亮度**，故按 d3.interpolateRgbBasis 的分段线性 RGB 插值逐点采样，不只看端点。
> - **连带修（根因不是色阶本身）**：ZH 两页的格内数值色原用 `var(--ink)`，而暗色态 `--ink: var(--text-primary)` 已**反转为浅色** ⇒ 高亮格子用浅字压浅底 ⇒ 改为暗色态固定深墨 #1a1410；EN 两页本就硬编码深墨 #23201A ⇒ 天然达标，不动。
> - **守卫落地（教训转机器判据）**：新增 `scripts/check_dark_heatmap_ramps.py`——离线复算第 80 槽判据，全仓扫 `d3.scaleSequential` 调用点并逐点判定（暗色分支存在性 + 色阶 256 步 minY + 格内灰字对比）；配套 `tests/unit/test_dark_heatmap_ramps.py` **14 项单测**（含 2 项**负样本自检**：无暗色分支的色阶必须被标隐患、暗色分支但深端过暗必须判不达标 ⇒ 守卫不得恒绿）+ 16 页存量豁免清单（登记不计红，后续分批收敛）。
> - **过程实测踩坑（已固化为单测）**：批量替换时把替换模板里的 \1 当八进制转义 ⇒ 写入 **U+0001 控制字符** ⇒ 内联脚本语法错误。修法：**改完先跑 `node --check` 抽块语法校验 + 控制字符扫描**，再进收官链（本次 8/8 页语法 PASS、控制字符 0 残留）。
> - **验证**：`verify_delivery.py --scope full` 核心全绿 · `pre_push_gate.py` pytest **1977 + 14 = 1991 passed** · **本地无 playwright ⇒ 暗色态渲染级验证以 CI Screenshot Review 为准**；本地证明是色阶数学与语法级。
> - **文件**：10 个页面（site/data|en × relationships / pilgrim-team-dynamic-network / pilgrim-team-psychology-arc / narratology-12d-network / narratology-16d-network）、`scripts/check_dark_heatmap_ramps.py`、`scripts/output/dark-heatmap-exemptions.txt`、`tests/unit/test_dark_heatmap_ramps.py`、`scripts/output/_w1365_spec.json`。


### W1364（2026-11-28）：宣纸淡彩插画族 48 张成套（4 画幅 × 12 题材）

**本批要点**（W1364 宣纸淡彩插画族 48 张成套批）：

> - **产出**：`assets/promo/ink-set/` 新增 **48 张宣纸淡彩插画**——12 个题材（火焰山 / 五行山 / 女儿国 / 白骨精 / 山中行旅 / 云海仙山 / 风铃 / 数据河流 / 分节 / 春景 / 夏景 / 秋景）各出四画幅：Hero 16:9（5472×3072）、题图 3:4（1760×2368）、方图 1:1（2048×2048）、分享图 19:10（1408×736）；另附 4 张每族目视拼版预览与 1 张风格锚点样例。
> - **画风契约**：宣纸底（真实纸纹）+ 焦墨退为淡灰的湿笔晕染 + 矿物色点染（石青/石绿/赭石三选一）+ **全图仅一枚朱砂点** + 大留白 + **零印章零文字**；与仓内另三族画风与画幅均不同，**不可混排**。
> - **量化验收**：机械探针实测 **焦墨（亮度<60）像素占比 ≤0.69%**（最浓的一张为 hero-03 屋檐墨线 1.35%，属建筑线条而非块面）、**文字安全区留白 ≤2.92%**（hero 左 1/3 / og 左 40% / plate 下 1/3 / card 四边 12% 环带）、**朱砂单点 ≤0.35%**（唯一例外 og-09-fenjie 为 1.03%——该题材本身以「一根朱砂带标记峰值」为设计）；四族拼版逐张目检，主体可辨且同档。
> - **迭代收敛**：v1 文字风格块 ⇒ 朱砂多点多色、留白被侵占、主体跑位（整批作废）；v2 加「朱砂单点 + 稀疏构图 + 留白硬规则」⇒ 朱砂单点达成但主体偏左；v3 换「右置构图」锚点 + 位置规则前置 ⇒ 位置与留白达标；v4 加「体量坐底 + 去噪点」⇒ hero-11 / og-06 违规且风格漂移，回退；**v5 定稿 = 换淡墨锚点 + 墨色压淡硬约束**（焦墨占比 5.98%→0.33%，降 18×）；全量 48 张后逐张复核再返工 8 张（焦墨超标 4 / 多色灯笼 2 / 留白不足 1 / 朱砂成簇 1）⇒ 48/48 达标。
> - **两条教训**（已写入族 README「迭代收敛记录」）：① **风格锚点会连带迁移构图**，不只是画风——锚点须与目标版式同构图，否则成套一致性被带偏；② **量化判据全绿 ≠ 风格成立**——一致性指标证明不了「好看、主体可辨、能用」，那部分只能靠目视，故本批把「逐张目检」列为硬步骤而非可选项。
> - **目录文档**：因该族初始被 `.git/info/exclude` 本地忽略，目录文档工具的「在管目录」（索引口径 W894）不认它 ⇒ 5 份 INDEX.md 手工按工具产物格式补齐；解除忽略并暂存后已重跑 `gen_folder_docs.py --refresh`，族内 10 份目录文档与 `assets/promo/INDEX.md` 均由工具生成，工具产物与手工稿一致（幂等）。
> - **状态**：**未上线**——暂存 `assets/promo/`，站内 `site/static/images/` 现无本族文件；接入需复制 + 按族规登记 alt 文本与容器类名，属另批工作；另本族无 webp 轻量版（模型直出 jpg），转码不在本批范围。
> - **文件**：`assets/promo/ink-set/`（48 张 + 4 预览 + 1 锚点 + 族 README + 5 份目录文档）、`assets/promo/INDEX.md`、`docs/00-导读/W批次编号对账表.md`（认领行）、`scripts/output/_w1364_spec.json`。


### W1363（2026-11-28）：推送笔数判据放宽为连续批次积压批

**本批要点**（W1363 推送笔数判据放宽为连续批次积压批）：

> - **问题**：推前闸门的「未推送提交数 ≤ 1」在正常节奏下成本为零（一批 1–2 笔），但 origin/main 停在 W1340 时本地已积压 **45 笔 / 22 批**——逐笔推需 45 轮 CI ≈ 60 分钟，被拦下的原因与判据原意（同一批的修复笔不得拆成多轮）无关。
> - **改法（判据本体）**：[ci_sim.py](scripts/ci_sim.py) 的 `_unpushed_commits` 由「计数 ≤ 1」改为双模式——单笔直通；多笔时校验 **①每笔可解析 W 号 ②W 号按 `--reverse` 时间序单调不减（禁回插旧批）③每个 W 号在 CHANGELOG 有独立段**，三条全过判为「连续批次积压」并输出笔数与批次数（实测：45 笔 / 22 批 / W1341→W1362 全部有段）。
> - **为什么不是 squash**：45 个批次的 hash 已写入台账与 CHANGELOG 段，squash 会让 45 处 hash 记录失真，而台账对账与第 31 门禁 C4 依赖 hash 反查——用速度换 45 处修正成本，不划算。积压模式既省 44 轮 CI，又保住每批可追溯。
> - **同步面**：[README.md](README.md) 闸门内容第 ① 条、[批次交付流水线.md](docs/10-方法论沉淀/批次交付流水线.md) 第 6 步（新增「W1363 放宽（积压模式）」段与实证数字）与 §九之二铁律 21 承载索引行、`ci_sim.py --push-gate` 帮助文本。
> - **判据不放水**：三种负样本仍判红——某笔缺 W 号 · W 号非单调（回插旧批）· 某批缺 CHANGELOG 段。
> - **验证（全绿）**：`check_doc_sync.py --check` 0 FAIL · `verify_delivery.py --scope full` exit 0 · `pre_push_gate.py` 5/5 步绿 · pytest 1977 passed。
> - **状态**：已落地并推送（本次为积压推送首轮：45 笔 + 本批 2 笔）。
> - **文件**：`scripts/ci_sim.py`（后端判据）、`README.md`、`docs/10-方法论沉淀/批次交付流水线.md`、`scripts/output/tools-inventory.md`（产物刷新）、`scripts/output/_w1363_spec.json`。


### W1362（2026-11-28）：面积族重叠阈值收紧为二层批

**本批要点**（W1362 面积族重叠阈值收紧为二层批）：

> - **宪法条文变更（用户批准后施工）**：[DESIGN.md](DESIGN.md) §4B 面积行「禁用条件」由「多序列**半透明重叠** >3 层禁用（透明度不可辨）」改为「**>2 层禁用**」，行内直接写实测依据：「α≥0.25 时第 3 层相邻色带 CIEDE2000 已 <10·W1361 合成实验」。
> - **实测注扩充**：原注 ② 改题为「面积『多序列重叠』」（不再把旧阈值写进标题），新增 **⑤ 阈值由 3 收紧为 2**——完整记录三档 alpha 的 ΔE 序列（0.15：6.01→2.20 第 2 层跌破；0.25：10.61→4.23、0.35：15.64→6.92 均第 3 层跌破）、实测可辨上限约 2 层、以及**代理指标限制**：ΔE00 为常视计算（未做 Machado 色盲矩阵）、未计入图例与直接标注的补偿 ⇒ 实验只证明「3 偏宽」，不证明「2 最优」；附复算命令。
> - **下游同步**：分类清单升至 **V1.2**（口径表头与形态表改为「>2 层」、结论 2 由「应改·须批准」改为「已改·W1362 施工」、勘误行标注已施工）；复盘报告 §五 判据缺口表的规则引用同步为「重叠 >2 层（W1362 由 3 收紧）」。
> - **为什么不顺手立判据**：26 页实测 overlay 序列数**全为 1**，任何「overlay 序列 >2 判红」的判据在当前站内恒不触发；且序列数的静态复算不可靠（同 `d3.stack` 在不同族产出形态不同，W1361 已实证）。按 R6/R10 同口径——**条文先行、判据等首批真实违规页**。
> - **验证（全绿）**：`check_chart_data.py --spec-check` 表体行 10 · 空单元格 0 · `--self-test` PASS · 全站 239 页 0 FAIL · `verify_delivery.py --scope full` exit 0。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`DESIGN.md`（§4B 面积行 + 实测注 ②/⑤）、`docs/11-方案报告/审查与评审/面积族形态分类清单-2026-11-28.md`（V1.1→V1.2）、`docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-11-28.md`（缺口表引用）、`scripts/output/_w1362_spec.json`。


### W1361（2026-11-28）：面积族阈值实测与堆叠形态订正批

**本批要点**（W1361 面积族阈值实测与堆叠形态订正批）：

> - **阈值实测（回答「>3 层站不站得住」）**：以 `DESIGN §2.1b` 的 8 槽序列色与底色 `#F5F0E4` 为输入，取站内实测的 `fill-opacity` 三档（0.15 / 0.25 / 0.35）做自底向上 alpha 合成，相邻可见色带算 **CIEDE2000**，门槛取站内既有的 **ΔE ≥ 10**。结果：**α=0.15 时第 2 层即跌破（ΔE 6.01→2.20）；α=0.25 / 0.35 时第 3 层跌破（10.61→4.23 / 15.64→6.92）**。⇒ **「>3 层」偏宽松而非偏严，实测可辨上限约 2 层**；若立判据应按「>2 层」并说明代理指标限制（常视 ΔE，未做色盲矩阵）。
> - **形态勘误（V1.0 → V1.1）**：V1.0 把 12 页含 `d3.stack(` 的页面统记为「面积堆叠」。本批逐页查**产物去向**——`dialogue-sentiment` / `hardship-heatmap` / `linguistics` / `poetry-rhythm-analysis` / `text-evolution` 均为 `append('rect')` + `y(d[1])` + `height=y(d[0])-y(d[1])` 的**柱形堆叠**（10 页含中英镜像），只有 `four-dimensional-research-network` 是 `d3.area` + `y0/y1` 的面积堆叠（2 页）。根因：只查 `d3.stack(` **存在**、未查**去向**——E-A1「先分形态」的第二次踩坑。
> - **扩展分类**：`bar-stack` 单列形态（10 页，归柱形族，不受面积族本条约束）；瀑布图 12 个候选页经上下文核验**全部为「水帘洞瀑布」景点描写或数据字段**（material-archaeology / cave-estate / visual-art / search 等），**站内瀑布图 0 页**，无需登记形态位。
> - **结论与建议**：0 页触发 overlay-multi ⇒ 仍**不立 R10**；但 §4B 的「>3 层」应改「>2 层」——这是唯一建议动宪法章节的一处，**须用户批准后另批施工**，本批不改 `DESIGN.md`。
> - **验证（全绿）**：`verify_delivery.py --scope full` exit 0 · `check_chart_data.py` 239 页 0 FAIL · `check_chart_degrade.py` 237 页 0 违规。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`docs/11-方案报告/审查与评审/面积族形态分类清单-2026-11-28.md`（V1.0→V1.1）、`docs/11-方案报告/README.md`（第 157 行描述同步）、`scripts/output/_w1361_spec.json`。


### W1360（2026-11-28）：面积族形态分类清单批

**本批要点**（W1360 面积族形态分类清单批）：

> - **背景**：W1359 复盘 P1 要求「立 R10 前先出 overlay／stack 形态分类清单」——本批落地该清单，回答 DESIGN §4B 面积行「多序列重叠 >3 层禁用」**到底管到谁**。
> - **分类口径（E-A1 形态先行）**：`d3.stack(` 存在 ⇒ **stack**（分段不重叠·不受约束）；无 stack 且仅 1 条面积路径 ⇒ **overlay-single**（不受约束）；无 stack 且 ≥2 条带 `fill-opacity<1` 的面积路径 ⇒ **overlay-multi**（受约束）。
> - **结果**：26 页（13 组中英镜像）＝ **stack 12**（dialogue-sentiment / four-dimensional / hardship-heatmap / linguistics / poetry-rhythm-analysis / text-evolution）+ **overlay-single 14**（character-sentiment-arc / cognitive-psychology / ecology / guanyin-six-roles / karma / narrative-rhythm-curve / visual-art）+ **overlay-multi 0**。
> - **结论**：**0 页触发 ⇒ 不立 R10**——与 W1355 对 R6 的决策同口径（无违规对象时新增红线只增维护面与误判风险）；§4B 的形态分辨口径保留不动，它就是未来判据的前置条件。若将来首次出现 overlay-multi 实际页，唯一可靠判据形态是声明位 `<!-- chart-area-meta: form=stack|overlay series=N -->`，本清单的 26 页形态基线可直接用于生成该声明位。
> - **证据三重**：静态签名扫描 → 逐页 `d3.area(` 前后代码行摘录 → 渲染态半透明面积路径计数（7 页抽样：6 页为 1 条，karma 页第 2 个 svg 的 6 条属其它图）。
> - **验证（全绿）**：`verify_delivery.py --scope full` exit 0 · `check_chart_data.py` 239 页 0 FAIL · `check_chart_degrade.py` 237 页 0 违规 · 搜索索引与生成器一致。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`docs/11-方案报告/审查与评审/面积族形态分类清单-2026-11-28.md`（新增）、`docs/11-方案报告/README.md`（一节登记 + 件数 28→29）、`scripts/output/_w1360_spec.json`。


### W1359（2026-11-28）：区间复盘批（W1353-W1358 六批）

**本批要点**（W1359 区间复盘批）：

> - **区间**：W1353–W1358 六批、六笔提交（4 笔内容 + 2 笔回填）。产出结构：18 个插件子技能 → A/B/C 三批 → 全部落地；判据净增 **3 条**（R7 口径 / R8 等分盘措辞 / R9 地图口径）+ **2 处扩面**（R5 辖区至 EN、第 30 门禁族↔降级耦合）。
> - **五条结论反转**（本区间最重要的产出）：① 雷达族不在 §4B —— 已由 W1342 闭合；② `character-relationship-3d` 的 z 自 W1343 起为 `depthOf`；③ `journey-geo-3d` 为 x=lon / z=lat / y=heightOf；④ `karma-reincarnation` 10 类实为等分索引盘（真缺陷是文案自称占比）；⑤ `four-dimensional` 4 层实为 `d3.stack` 真堆叠。②③ 推翻 W1341 P2 前提，④⑤ 推翻**本 Agent 自己在 W1354 写下的判定**——均由下一批自查改正。
> - **六条可复用结论**：E-A1 判据前先分形态 · E-A2 算不稳的量不写进声明位 · E-A3 新判据首轮必跑全站并用首轮红反推判据宽度 · E-A4 声明位判据最窄有效形态是「拦假声明」· E-A5 判据扩面即自动暴露镜像站缺口 · E-A6 页面数据在全局词法环境（`const` 不是 `window` 属性）。
> - **未闭合 4 项**：弧形类别数/面积层数仍无机器判据（R10 待立，须先分形态）· `chart-force-meta` 无计数字段（口径不稳）· 数据表回退覆盖 8/11 有图页 · 第 43 槽全量跑偶发假红两次。
> - **登记面**：[docs/11-方案报告/README.md](docs/11-方案报告/README.md) 五节补第 158 行并按磁盘实算由 22 件同步为 23 件。
> - **验证（全绿）**：`verify_delivery.py --scope full` exit 0 · `check_chart_data.py` 239 页 0 FAIL · `check_chart_degrade.py` 237 页 0 违规 · 搜索索引 1001 条与生成器一致。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-11-28.md`（新增）、`docs/11-方案报告/README.md`（五节登记 + 件数）、`scripts/output/_w1359_spec.json`。


### W1358（2026-11-28）：三族声明位与窄屏降级耦合判据批

**本批要点**（W1358 三族声明位与窄屏降级耦合判据批）：

> - **三族声明位齐备**：38 个力导向页补 `<!-- chart-force-meta: family=force -->`；地图族 6 页（`chart-map-meta`）与 3D 族 3 页（`chart-3d-meta`）已在 W1357 齐备 ⇒ **力导向 / 地图 / 3D 三类图元现在都有页级声明位**，与 `chart-degrade`、`chart-radar-meta` 同一形态。
> - **判据（第 30 门禁扩面）**：[check_chart_degrade.py](scripts/check_chart_degrade.py) 增「**族 ↔ 降级档耦合**」——凡力导向（`d3.forceSimulation` 或声明位）/ 地图（`d3.geo*` 或声明位）/ 3D（`THREE.` 或声明位）页面，`chart-degrade` **不得为 `n/a`**（n/a＝「本页无需降级」，对这三族即**假声明**）；`stacked` / `scroll-x` / `simplified` 均为真降级方案，放行。自测由 9 例扩至 **13 例**（含力导向 n/a 必红、地图 stacked 放行、3D n/a 必红、非族页面 n/a 放行）。
> - **判据口径的一次自我收敛**：首版把地图族限定为 `simplified|scroll-x`，首轮扫出 `journey-route` 的 `stacked` —— 复核后判定 `stacked`（地图与文字上下堆叠）对该页是**合法降级**，故判据收敛为「只拦 n/a」而不限定字面量。**判据宁窄勿假**：能零误报拦住的只有「n/a」这一种真缺口。
> - **力导向声明位不写节点数（铁律 15）**：本批先按静态形状扫描写了 38 页 `nodes=N edges=M`，随后交叉复核发现**同一页出现三个互斥值**（`heaven-power` 静态 27 / 渲染 27 / 另一次静态 23，而页面 `source:` 对象实为 41）——静态解析受多数组与正则字面量干扰、渲染态受可筛选视图影响（`character-dynamic-network` 静态 35 / 渲染 14）。⇒ **改写为不写数字的族标记**，把「数字字段」留到口径稳定后再补，不做迎合判据的假数据。
> - **验证（全绿）**：`check_chart_degrade.py --self-test` 13/13 · 全站 **237 页 0 违规** · `check_chart_data.py` 239 页 0 FAIL · `--spec-check` 表体行 10 空格 0 · `verify_delivery.py --scope full` exit 0。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`scripts/check_chart_degrade.py`（族↔降级耦合 + 自测 5 例）、`DESIGN.md`（§4B 三族声明位注）、`site/data/` 19 页与 `site/en/` 19 页（chart-force-meta）、`scripts/output/_w1358_spec.json`。


### W1357（2026-11-28）：地图族口径声明与三维语义取证批

**本批要点**（W1357 地图族口径声明与三维语义取证批）：

> - **C-1 投影归属（5 页 + EN 镜像）**：实读取证——`journey-map-interactive` 含 `d3.geoMercator` + `projection()` ⇒ **geo**；`journey-geo-semiotics` / `journey-route` / `customs-pass-route` / `journey-spacetime` 无 geo 签名 ⇒ **schematic（自绘示意底图）**。五页在数据源块后补机器声明与读者可见「地图口径」一句，并写明**底图与路径全部自绘、无外部瓦片服务**（file:// 零外域）。EN 镜像 `site/en/journey-map-interactive.html` 同批补英文 Map caliber 行——R9 上线即由门禁抓出该 EN 漏网（W1352 同族）。
> - **R9 判据**：[check_chart_data.py](scripts/check_chart_data.py) 新增地图族口径判据——① 含 `d3.geo*` 的页面必须声明 `chart-map-meta`；② 已声明者形态须合法（`projection=geo|schematic` 且 `basemap=self`）；③ 全站任何页面出现外部瓦片/地图服务域（openstreetmap / mapbox / 高德 / arcgis / cesium）即 FAIL；自测 14→16 例。
> - **C-2 受控出口落档**：[DESIGN.md](DESIGN.md) §4B 力导向实测注补「若未来出现 >200 节点，出口为 Canvas 2D + 分页/聚合（先例 `perf-canvas-rendering`），不得砍数据；不预立判据」——与 W1355「不立 R6」互补：条文留出口，判据等首批实际出现再定。
> - **C-3 三维语义订正（W1341 P2 前提证伪）**：① `character-relationship-3d` 的 z 自 **W1343** 起改为 `depthOf(groupIdx)`（原 `clusterRadius * sin(angle)` 确不承载数据）⇒ 现 z 承载**分组深度**；② `journey-geo-3d` 为 `x = lon` / `z = lat` / `y = heightOf(node)` ⇒ 平面是地理底、高度轴承载数据。**两页都不是「深度装饰」**，P2 的处置前提不成立；真实缺口是**语义未对读者声明** ⇒ 各补 `<!-- chart-3d-meta: … -->`（该页无数据源块，故只落 head 机器声明；`journey-geo-3d` 另补可见口径行）。
> - **验证（全绿）**：`check_chart_data.py --self-test` 16 例 PASS · 全站 239 页 0 FAIL · `--spec-check` 表体行 10 空格 0 · `verify_delivery.py --scope full` exit 0。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`DESIGN.md`（§4B 力导向注补 Canvas 出口）、`scripts/check_chart_data.py`（R9 + 自测 2 例）、`site/data/` 5 个地图页与 2 个 3D 页、`site/en/journey-map-interactive.html`、`scripts/output/_w1357_spec.json`。


### W1356（2026-11-28）：图表无障碍键盘路径与数据表回退批

**本批要点**（W1356 图表无障碍键盘路径与数据表回退批）：

> - **B-1 键盘可达路径**：[chart-a11y.js](site/static/js/chart-a11y.js) 为每个已标注图表绑 keydown——`ArrowLeft/ArrowUp` 与 `ArrowRight/ArrowDown` 在页内 a11y 图表间**循环聚焦**，`Enter`/空格打开本页数据表并把焦点移到 `summary`，`Esc` 关闭并焦点回图；`:focus-visible` 描边用 `--accent-primary` 令牌。W701 既有行为（tabindex/role/aria-label/aria-describedby/摘要块/i18n）逐字未改。
> - **B-2 数据表回退**：运行时生成 `<details class="chart-a11y-data">`——从 `window.__lastData` 或 `EMBEDDED_DATA` 深度 ≤3 搜索首个「对象数组」，表头取首行标量键（≤6 列）、正文 ≤50 行，`figcaption` 明写**数据路径**（如 `EMBEDDED_DATA.timeline`）与截断说明；插入位置优先 `#dataSource` 之前，缺该块则落 `body` 末尾。
> - **取值陷阱（本批实测）**：页面多以 `const EMBEDDED_DATA = {...}` 在经典脚本顶层声明——那是**全局词法环境绑定，不是 window 属性**，故 `window.EMBEDDED_DATA` 恒 `undefined`（首版探针数据表覆盖 1/5 页即此因）；改为裸标识符 + `typeof` 守卫后覆盖升至 8/11。此坑已写入模块注释。
> - **零页面改动**：外部本地脚本（CSP `script-src 'self'` 放行）⇒ 无内联哈希、无页面 sha 变化、无需重跑 CSP 与渲染探针；`node --check` 通过、12 页 Playwright 抽样 0 JS 错误。
> - **覆盖率与边界**：键盘巡图 5/5 页 `moved`（含 EN 镜像）；数据表覆盖 **8/11** 个有图页——未覆盖两页为 `character-dynamic-network`（数据在裸 `const NODES` 绑定，非对象属性）与 `hardship-difficulty-heatmap`（无可达对象数组），`poetry-density` 无图表故不适用。**不做伪造**：宁可无表也不把无关数组当作该图数据。
> - **B-3 视觉回归口径订正**：本批**无静态页面改动**（DOM 全部运行时注入）⇒ 全站 computed-style 对拍预期零差异，未另建矩阵基线；表块为新增节点，若日后建基线应把 `.chart-a11y-data` 排除在差异判据外。
> - **验证（全绿）**：`node --check` 过 · 12 页抽样 0 错误 · `verify_delivery.py --scope full` exit 0。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`site/static/js/chart-a11y.js`（键盘路径 + 数据表 + 取值陷阱注释）、`scripts/output/_w1356_spec.json`。


### W1355（2026-11-28）：雷达族口径英文补齐与等分盘措辞整改批

**本批要点**（W1355 雷达族口径英文补齐与等分盘措辞整改批）：

> - **口径英文补齐（EN 27 页）**：`site/en/` 27 个雷达页在 `<!-- chart-radar-meta -->` 后各补一段 `<p>Caliber: axis values are read from the dataset described in this page's data-source note (not from the chart itself); chart scale N axes × M series.</p>`——EN 页 data-source note 有 annotated / embedded snapshot / 派生自原文三种自述形态，故只声明「取自数据源自述的数据集」不复制中文页的「可复算」主张（EN 侧无 run_all 自述）。
> - **R7 扩面**：[check_chart_data.py](scripts/check_chart_data.py) 的 R7 标记扩为「口径：」或「Caliber:」，**辖区由 site/data 扩至 site/data + site/en**（与 R5 一致）——W1354 登记的「EN 辖区留白」本批清零。
> - **R8 新判据**：**等分索引盘 × 占比措辞错配**——`d3.pie()...value(1)` 的等分只承载排布语义，若同页以「占比 N%」形式主张占比即 FAIL（否定式「非占比 / 不代表占比」不命中）；自测由 12 例扩至 14 例。
> - **A-4 两条误判订正（自我修正 · W1341 §八 同族纪律）**：① `karma-reincarnation` 的 10 类与 `chart-design` 的 12 类同为 `d3.pie().value(1)` **等分索引盘**（每类恰 1 例）⇒ 不适用「类别 ≤8」；真实缺陷是**文案**以「占比 10%」描述等分排布 ⇒ 本批订正该页 4 处文案（chart-title / chart-caption / 段注释 / 圆心文字）。② `four-dimensional-research-network` 的 `timeline-svg` 用 `d3.stack()` + `stackOffsetNone` ⇒ **真堆叠**（分段互不重叠），不适用「多序列重叠 >3 层」（该条禁用理由是半透明重叠不可辨）。
> - **判定口径入档**：[DESIGN.md](DESIGN.md) §4B 弧形行与面积行各补一句形态分辨（等分盘／占比构成；stack 堆叠／overlay 重叠），并在实测注里写明「未先分形态、直接按页级计数判红」是本批两条误判的共同根因。
> - **R6 决策落档**：力导向「>200」判定须渲染态且现役 0 页超限（22 页最大 35 节点）⇒ **不立 R6 门禁**——无超限页时新增恒不触发的红线只增维护面与误判风险，阈值余量已在 §4B 注留证。
> - **验证（全绿）**：`check_chart_data.py --self-test` 14 例 PASS · 全站 239 页 0 FAIL · `--spec-check` 表体行 10 空格 0 · `verify_delivery.py --scope full` exit 0 · CSP 重算 1 页（karma 内联脚本改动）。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`DESIGN.md`（§4B 弧形/面积两行 + 三条注订正）、`scripts/check_chart_data.py`（R8 + R7 扩面 + 自测 2 例）、`site/data/karma-reincarnation.html`（文案 4 处）、`site/en/` 27 个雷达页（Caliber 行）、`scripts/output/_w1355_spec.json`。


### W1354（2026-11-28）：雷达族口径行补齐与族规模实测取证批

**本批要点**（W1354 雷达族口径行补齐与族规模实测取证批）：

> - **A-3 口径行（23 页）**：雷达族页面此前全族未声明「评分从哪来」——W1341 P1 实证 `six-senses-narratology-network` 单图 4 轴中 3 轴取值恒等却无处说明口径。本批按 `#dataSource` 区块既有自述（run_all.py 由 dataset 同名 JSON 生成·快照 2026-10-04）为 23 页补 `口径：` 行，轴/系列数取页内 `chart-radar-meta` 机器声明（与 R5 同源），不引入任何新数据表。
> - **A-3 判据**：[check_chart_data.py](scripts/check_chart_data.py) 新增 **R7 雷达族口径判据**（存在性判据·基线豁免与 R5 同名单·**辖区限 site/data**）+ 两个自测例（无口径必红·有口径放行），自测由 10 例扩至 12 例。EN 侧 27 个雷达镜像页需英文等价行，属 i18n 面，**显式登记为辖区留白**而非默认跳过（W1350 扩面教训同源）。
> - **A-1 取证回收**：[DESIGN.md](DESIGN.md) §4B 力导向行补「分层+力混合」形态与实测注——22 页逐页实测节点最多 35 / 边最多 131，**0 页触及 >200**（余量 5.7 倍）⇒ 该禁用条件为前瞻性条款，**不设基线冻结文件**；并写明判定须渲染态（静态数组解析 3/22 页失效、且会因注释与正则里的方括号高估：relationships 静态 40/383 vs 实测 23/131）。
> - **A-4 取证回收（两条存量违规）**：渲染态实测 21 个弧形页 + 13 个面积页——① **karma-reincarnation `chart-karma-pie` 10 类**超「类别 ≤8」（每类恰 1 例·文案自称占比）；② **four-dimensional-research-network `timeline-svg` 四维堆叠 = 4 层**超「多序列 >3 层」。两条均**只登记不整改**——根因是 R1–R7 都不查类别数/层数（判据缺口），补判据须用户批准后另批。
> - **口径提醒入档**：以 path 弧线命令计类别、以闭合填充路径计层，会把桑基/雷达多段路径误并入面积桶（karma 桑基被计 10 层）⇒ 复算须按 svg id 区分，禁以页级合计下结论。
> - **验证（全绿）**：`check_chart_data.py --self-test` 12 例 PASS · 全站 239 页 0 FAIL · `--spec-check` 表体行 10 空格 0 · `verify_delivery.py --scope full` exit 0。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`DESIGN.md`（§4B 力导向行两列 + 两条实测注）、`scripts/check_chart_data.py`（R7 + 自测 2 例）、`site/data/` 17 页（口径行插入）、`docs/00-导读/W批次编号对账表.md`（认领行 + 归档迁出 2 行）、`scripts/output/_w1354_spec.json`。


### W1353（2026-11-28）：可视化插件三批（A/B/C）执行前计划落库批

**本批要点**（W1353 可视化插件三批（A/B/C）执行前计划落库批）：

> - **来源（T1）**：用户令「先把批 A 批 B 批 C 的方案写出来」——先对齐方案再动工，禁边做边改方向。
> - **产出**：[执行前计划-T141-可视化插件三批落地方案.md](docs/11-方案报告/计划方案/执行前计划-T141-可视化插件三批落地方案.md)——把 `trae-remote-official:build-web-data-visualization` 的 18 个子技能按项目实况收敛为三批：**批 A 判据与口径**（力导向规模 R6、布局形态登记、27 页评分口径行、W1341 四项未验证面清偿）、**批 B 无障碍与测试**（图表键盘路径、数据表 fallback、视觉回归基线）、**批 C 地图族与高密度渲染**（5 页编码治理、>200 节点 Canvas 出口、3D 两页裁决）。
> - **已闭合面显式排除**：W1342 已落 §4B 雷达族入表（`EXPECT_SPEC_ROWS` 9→10）+ R4 族注册 + R5 雷达规模 + `scripts/output/radar-family-baseline.txt` 27 页基线，W1350 已把 R5 辖区扩至 `site/en/`——三批均不得重做。
> - **需用户批准 4 项**（铁律 16-⑦）：新门禁 R6 / 新基线 `force-family-baseline.txt` / 27 页雷达批量补口径行 / 放宽 §4B 力导向「>200 禁用」为受控 Canvas 出口。
> - **登记面订正**：`docs/11-方案报告/README.md` §六 补登记行并同步件数——按 W1285 裁决口径（件数＝目录磁盘实算·编号列另成体系）由 150 订正为 **158**，其中前 7 件为存量登记缺口，本批不补（不越权改他方历史登记）。
> - **验证（全绿）**：`check_doc_sync` 与 `verify_delivery --scope docs` 实跑 exit 0；`site/` 零改动；批号经 `reserve_w.py` 预约取得。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：`docs/11-方案报告/计划方案/执行前计划-T141-可视化插件三批落地方案.md`（新增）、`docs/11-方案报告/README.md`（§六 登记 + 件数订正）、`docs/00-导读/W批次编号对账表.md`（认领行）、`scripts/output/_w1353_spec.json`（本批 spec）。


### W1352（2026-11-28）：H1 单例判据全站化：EN 两页去重 + 判据扩至 site 全量

> **来源**：用户 2026-11-28「执行吧」→ 选定「H1 判据全站化」——把 W1349 的「每页恰 1 个 `<h1>`」从 `site/data` 扩到 `site/**`（含 `site/en`、`site/reader`、站根页）。
> - **先取证再补漏**：全站 873 页（排除模板壳 `site/_template.html` 与 `site/data/_shell.html`）逐页剥注释后计数——872 页恰 1 个、**2 页双 h1**、**1 页 0 个**。
> - **补漏（2 页）**：`site/en/character-semantic-network.html` 与 `site/en/theological-intervention-network.html` 各含 hero 与正文 `<header>` 两份同句 `<h1>`——与 W1349 修掉的两张中文页是**同一镜像缺陷**，W1349 只覆盖 `site/data` 故漏网。修法同前：删正文那份，hero 标题保留为唯一 h1（副标题、元信息行、tagline 均留存）。
> - **0-h1 那页不改页面（判据侧吸收）**：`site/reader/themes/index.html` 是 `build_reader.py` 生成的**重定向存根**（`<meta http-equiv="refresh">` 跳 themes-hub），无正文。按「内容页才判标题」的既有口径，判据对重定向存根豁免——与第 62 槽 `check_reader_integrity` C3 完全同口径（该槽同时内置 `REDIRECT_RE` 豁免）。这样既不逼生成器给跳转壳加标题，也不让判定口径在两条门禁间分叉。
> - **判据全站化**：`tests/unit/test_page_h1_unique.py` 扫描面由 `site/data/*.html` 改为 `site/**/*.html`，排除两模板壳、豁免重定向存根、先剥 HTML 注释再计数（防 W1348 那类「模板注释里写 `<h1>`」的假红），断言每页恰 1 个非空 `<h1>`；两例现过。
> - **验证**：全站复扫 873 页 → `h1>1` **0 页**、`h1=0` 仅剩存根 1 页（豁免）；`pytest tests/unit/test_page_h1_unique.py` 2 passed；`check_reader_integrity` 636 页 0 FAIL；`validate_en` 两页 OK；`verify_delivery --scope full` 与提交后 `pre_push_gate` 见收官记录。
> - **边界**：豁免面仅「重定向存根」一类且与第 62 槽同判据，未新增其它白名单；若后续出现新的跳转壳页，自动落入同一豁免，无需改判据。
> - **文件**：见 file-index W1352 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1351（2026-11-28）：EN 人物画像四页补五轴雷达（静态预渲染）+ 文案指向图

> **来源**：用户 2026-11-28「按方案 ① 修复那 4 个页面的文案；按方案 ② 给那 4 个页面补上雷达图」。两方案本是替代关系（①去掉 radar 指涉 / ②让指涉成真），本批按「②补图 + ①改文案指向图」合流——只做①会把读者引向一张永不存在图，只做②则句子仍是「radar reads」式无图指涉。
> - **补图（方案②·静态预渲染）**：四个英文人物页（bajie / tangseng / shaseng / bailongma）各在 Psychology Profile 段后插入一个 `.chart-block`，内含**预渲染 SVG**（4 圈网格 + 5 轴 + 5 轴标 + 数据多边形 + 5 个顶点 + 5 个数值），每个顶点带原生 `<title>`（如「Fear: 8 / 10」）；`id="chart-radar"` + `<!-- chart-radar-meta: axes=5 series=1 -->`（W1350 起 R5 辖区含 EN）。另有 `.legend` 一行注明「Five-dimension profile, score 0–10 · one entity」。
> - **第一版走错并已回退（过程记录）**：初版写成共享渲染器 `site/static/js/psych-radar.js`（外部 JS 按 data-* 契约绘制）。第 82 槽（图表内容完备度）C3 判红——该判据只认**页内静态 `<title>`** 或**页内联脚本**绑定的 tooltip，外部 js 渲染的图在门禁眼里是空壳（静态 SVG 无图元）。⇒ 改为静态预渲染并删除该 js：既过判据，也换来 file:// 无脚本可读、零 JS 依赖。教训：**图表内容类判据读的是页面静态文本，不是运行期 DOM**。
> - **补齐第 82 槽四项（新图表页必须自证内容完备）**：C1 来源注补 `dataset/pilgrim-team-psychology-arc.json` 路径（原注只有数据集代号）；C2 每页新增一段 `class="takeaway"` 结论（如八戒「team's warmth rather than its brake」）；C3 由顶点静态 `<title>` 满足；C4/C5 由 `.legend` 单系列图例行满足（**不登记豁免**，不靠白名单放过）。修后第 82 槽：违例 32 = 存量基线 32 · 基线外新增 0 · OK。
> - **数据不出新值**：五维分值逐条取自 `dataset/pilgrim-team-psychology-arc.json` 的 `radar` 数组——八戒 8/4/6/4/5、唐僧 7/8/3/8/9、沙僧 4/7/2/6/9、白龙马 3/8/4/7/8，与四页原文所列数值逐项一致。
> - **改文案（方案①）**：四页「His five-axis radar reads …」「His five-axis profile is …」统一改为「The radar below plots his five-axis profile…」，让句子指向页内真实存在的图；并删去八戒页与数据矛盾的「He is not especially afraid」（该页 Fear=8 属高值，原句与自身数据相反，属本次一并纠正的存量错误）。
> - **降级声明**：四页原 `<!-- chart-degrade: n/a -->`（按无图页声明）改为 `simplified`；第 30 槽 `--scope en` 实测 138 页 · 违例 0。
> - **验证**：第 82 槽 0 FAIL（修前 14 条新增）；`check_chart_data` 239 页 FAIL 0（并已用负样本证明四页进 R5 视野）；`check_chart_degrade --scope en` 0 违例；`validate_en` 四页 OK（零中日韩字符）；`check_js_syntax` 873 文件通过；`verify_delivery --scope full` 与提交后 `pre_push_gate` 见收官记录。
> - **边界（如实）**：本仓无 Playwright 运行期档案，四页未做浏览器截图实测；图为静态 SVG，数值直接标在顶点旁并以 `<title>` 提供悬停细节，`chart-a11y.js` 仍在页内承载读屏替代。
> - **文件**：见 file-index W1351 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1350（2026-11-28）：EN 雷达族收口：27 页对齐 ZH 形态 + R5 判据扩面至 EN

> **来源**：用户 2026-11-28「继续处理剩余的 21 页雷达族图表」——中文站 21 页欠账已在 W1343-W1346 清零（基线 0），实测后确认真正的同类剩余面在英文站：`site/en/` 27 页仍带雷达签名且**全部无规模声明、单图系列 4–17**。
> - **改前取证（不采信自述）**：脚本对拍 EN 27 页 × ZH 同名页，得三档形态——22 页 ZH 已是「单选实体雷达 + 均值降序点图」、4 页 ZH 已改热力矩阵（narratology-12d/16d、relationships、pilgrim-team-dynamic）、1 页 ZH 为 3 轴 × 3 系列合规（ming-political）。
> - **改造结果（27 页全部对齐 ZH 形态）**：22 页改单选实体雷达 + 均值降序点图（下拉/点图联动、图注英文化、沿用各页既有 reduced-motion 守卫）；4 页改「行×列热力矩阵」（单色顺序色阶 + 色阶图例 + 格内数值按底色亮度切墨/白·雷达函数与 `chart-radar` 标识清零）；ming 与 theological 维持 ≤3 系列只补声明。合计雷达签名页 27→23（4 页出族），23 页声明实测 axes ≤8、series ≤3。
> - **判据扩面（W1350·用户批准）**：`check_chart_data.py` 新增 `r5_scope_pages()`——R5 雷达规模辖区由 `site/data` 扩到 `site/data + site/en`（R4 族注册仍限 `site/data`，选型章登记对象是中文数据图表页）；`DESIGN.md` §4B 雷达族下补辖区注，脚本头 R5 说明同步；`test_check_chart_data.py` 增 1 例锁辖区（data/en 在内、根页在外）。扩面后全量实跑 239 页 · FAIL 0。
> - **顺带修正（代理按实现取证后自述）**：mbti-evolution 点图排序键改「四对极差均值」（八维每对互补和为 10，直接取均值恒 5.0，无信息）；monster-ecology 英文导语「15 demons」与数据（12 条）不符，改 12。
> - **硬约束遵守**：EN 页零新增中日韩字符（`validate_en` 138 页全 OK）；未改 `<title>`/`<meta>` 与数据数值；`EMBEDDED` 回退块保留；无外域资源；动效 ≤600ms。
> - **验证**：`check_chart_data` 239 页 · FAIL 0；`check_js_syntax` 873 文件通过；`generate_csp.py --check` 874 页 / 916 哈希 · 0 漂移；`validate_en --all` 138 OK；`pytest tests/unit/test_check_chart_data.py` 8 passed；`verify_delivery --scope full` 与提交后 `pre_push_gate` 见收官记录。
> - **边界**：EN 页无本仓 Playwright 运行期档案（代理侧用 headless 副本抽查了下拉/点图联动与 tooltip，未入库）；EN 站其余非雷达页（约 111 页）不在本批。
> - **文件**：见 file-index W1350 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1349（2026-11-28）：页面 H1 唯一性：两页删正文重复标题 + 全站单例判据

> **来源**：用户 2026-11-28「先修复那两个 h1 重复问题」——W1347 已披露、W1348 登记为遗留的存量缺陷。
> - **缺陷**：`character-semantic-network.html` 与 `theological-intervention-network.html` 的正文 `<header>` 各复制了一份 hero 的 `<h1>`（同句）。后果有两层：读屏与抓取会把标题念/收两次；W1347 批量改标题时必须两处同步改，漏一处的形态是静默的「标题与正文不一致」。
> - **修法**：删正文 `<header>` 里的 `<h1>`，hero 的 `<h1>` 保留为页面唯一标题；副标题 / 元信息行 / 面包屑原样保留（这两页的 header 块仍承载版本与方向注记，不做整块删除）。CSS 里既有的 `header h1` 规则不动（对站点 header 无影响，属可留的死规则，另批清理）。
> - **判据落地（教训转机器判据）**：新增 `tests/unit/test_page_h1_unique.py`——扫描 `site/data/*.html`（排除模板壳），每页**恰好 1 个** `<h1>` 且非空；**先剥 HTML 注释再数**（模板注释里写着 `<h1>`/`<title>` 字样，不剥会假红，W1348 实证）。两例现过。
> - **验证**：两页 `<h1>` 计数 grep 实测各 1；`pytest tests/unit/test_page_h1_unique.py` 2 passed；`verify_delivery --scope full` 与提交后 `pre_push_gate` 结果见收官记录。
> - **边界**：只处理 `site/data/` 中文可视化页；`site/en/` 镜像页与 `site/reader/**` 未纳入本判据（reader 侧已有 `check_reader_integrity` 的双 H1 判据），如需全站化另批扩面。
> - **文件**：见 file-index W1349 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1348（2026-11-28）：对抗审查 P0 修复：页脚标签去注释污染 + title 消费者收口

> **来源**：W1347 派出的对抗式审查判定**不通过**——6 个页面的页脚「同类可视化推荐」链接文字变成模板注释残句（如「、.hero 内标题 / 副标题 / tagline 3. 在 EMBEDDED_DATA…」），用户可见面已污染。
> - **根因（同一错误修了一半）**：W1347 把页脚标签源从 h1 改为 `<title>`，但 `scripts/w1327_related_links.py::_page_title` 用 `<title>(.*?)</title>` 直接扫原文、**未屏蔽注释**。`poetry-density.html` 与 `glossary.html` 顶部模板注释里写着「2. 修改 `<title>`、.hero 内标题…」，正则跨行吃到注释尾部 ⇒ 引用这两页的 6 条链接被写坏。W1347 的临时批处理脚本已用「注释掩码」修过同一形态，**却只修了临时脚本、没修生产生成器**——这是本批最该记的教训：同根因多载体，修一处等于没修。
> - **修法**：新增 `_title_from_html()`——先 `re.sub` 剥 `<!--…-->` 再取 `<title>`；标签含 `、 < > & "` 或超 28 字判非法，依次回退 h1、文件名，绝不把残句写进页面。`_page_title` 改为其薄封装。
> - **判据补洞（假绿根因）**：`--check` 原来只核对 href 数量/自页/分组，**不看链接文字** ⇒ 垃圾标签照样 `CHECK PASS`，W1347 还把它当验收证据写进了 CHANGELOG。现新增「链接文本 == 本组标签源」（看板类别取卡片 `.label`·文件名族取页面专题名）比对：修复前精确报出 6 条，`--apply` 实际改动 6 页，再跑 `CHECK PASS 问题 0 条`。
> - **title 消费者收口（同族未收口项）**：`site/static/js/recent.js`（最近浏览）按 ` · ` 切标题、`site/static/js/chart-a11y.js`（图表 aria-label）按 `· | —` 切，标题改「专题名：结论」后会带出结论句 ⇒ 两处补 `：` 切分，标签回到专题名。
> - **行尾契约**：`scripts/gen_sitemap.py` 的 `write_text` 缺 `newline="\n"` ⇒ 每次重跑工作树留 CRLF（`git ls-files --eol` = `i/lf w/crlf`）⇒ 显式 LF 后重生成，现为 `i/lf w/lf`。
> - **判据去自指**：`tests/unit/test_check_chart_data.py` 的基线期望原由 `ccd.load_baseline()` 给出（加载器坏 ⇒ 期望也变 0，自己比自己）⇒ 改为直接数基线文件非注释行；`tests/unit/test_w1327_related_links.py` 新增 3 例（注释内 `<title>` 不被误取 / 「：结论」段剥离 / 垃圾标签回退 h1）。
> - **审查订正（如实回写）**：① W1347 段写的「check_chart_data 嵌套推导式根修」实为 guardrails 风格档判据（`next(...)` 在 Python 3 合法，非语法缺陷），属等价重构；② W1347「8 个工具页不动」指标题不动，`tag-cloud.html` 的页脚版本行由级联维护属正常。
> - **遗留未修**：`character-semantic-network.html` 与 `theological-intervention-network.html` 各含 2 个 `<h1>`（现为同一结论句，页内重复），属页面结构改造，另批处理。
> - **验证**：`w1327_related_links.py --check` PASS（修复前 6 条·修复后 0 条）；两测 19 passed；两个对比度探针（body / graphic）各 0 处违例；图例渲染档案刷新；`verify_delivery --scope full` 与提交后 `pre_push_gate` 结果见收官记录。
> - **文件**：见 file-index W1348 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1347（2026-11-28）：P3 标题结论化：分析页改专题名加结论双段式

> **来源**：用户 2026-11-28「P3 的标题主题化」→ 追问格式后裁决「专题名：结论（推荐）」+「全量改完」。W1341 报告 §七.1：90 页 `<title>` 全是主题名（如「语言风格雷达图」），读者需读完图才知道要点。
> - **格式裁决（含一条实测理由）**：`<title>` = `og:title` = 「专题名：结论 · 详解西游记」；`<h1>` = 结论句。主题词必须留在 `<title>` 里——`scripts/_gen_search_index.py` 用 `<title>` 经 jieba 切词写入搜索索引 `kw`（前端 +4 加权），结论前置会把「雷达图 / 关系图谱」等图型词挤出标题 ⇒ 站内搜这类词搜不到该页。故取「主题在前、结论在后」，结论通过 `<h1>` 与首屏直接送到读者眼前。
> - **结论规则**：≤18 字（去空格计）· 必须是判断而非主题名 · 优先量化（排名/占比/极差/首最）· 数字须出自本页正文或图注 · 不加句末标点 · 不重复图型词。
> - **范围**：82 个分析页改三处（`<title>` / `og:title` / `<h1>`）。8 个工具与参考页（全站搜索 / 原著全文检索 / 数据浏览器 / 知识图谱探索器 / 全站标签云 / 术语表 / 八十一难可交互视图 / 人物关系可交互视图）**保留原样**——它们是功能入口，没有可陈述的结论，硬造结论即为失真。
> - **作业方式**：代理分 5 组逐页读 tagline / KPI / 图注 / 洞察块提炼结论，回传 `{file, topic, conclusion, basis}`（basis = 支撑结论的页面原文，便于复核）；主会话用一次性脚本做 4 道机器校验后统一写盘：① ≤18 字 ② 全局唯一 ③ 专题名须命中现标题 ④ 结论里的数字 token 至少一个在该页出现过。
> - **事故与根修（本批最该记的一条）**：首轮替换用 `<title>(.*?)</title>` 直接匹配，在 `poetry-density.html` 命中**顶部模板注释**里的 `<title>` 字样（注释里写着「2. 修改 <title>、.hero 内标题…」），跨 22 行吃掉注释后半与 `<html>/<head>/<meta charset>/CSP/viewport` 整段 head 结构。发现方式=`git diff --numstat` 出现 3/25 的异常行数（其余页一律 3/3）。处置：`git checkout --` 回滚该页，把替换改成**注释掩码 + 位移替换**（`<!--…-->` 逐字符掩为空格后定位 span，再按偏移改原文），复跑后该页收敛为 3/3。教训：批量改 head 的正则必须先屏蔽注释，且批量写盘后必须看增删行数的分布，不能只看「改了几页」。
> - **级联根修**：`<h1>` 换成结论句后，页脚「同类可视化推荐」的链接名会跟着变成句子（`scripts/w1327_related_links.py::_page_title` 原取 h1 首段）。导航标签不该是结论句 ⇒ 该函数改为**优先取 `<title>` 的专题名**（剥「 · 详解西游记」后缀与「：结论」段），h1 仅作兜底；重放后 39 页标签回到专题名，`--check` 0 失败。
> - **搜索索引**：`python scripts/_gen_search_index.py` 重生成（docs 999 / zh 100 / en 138，与门禁实算一致）。
> - **验证**：`verify_delivery.py --scope full` 核心全部通过（第 46 槽索引新鲜度、第 80 槽对比度、第 82 槽内容完备度均绿）；两个对比度探针（body / graphic 两口径）各 0 处违例；`_w1266_render_legend.py` 图例渲染档案刷新；`w1327_related_links.py --check` PASS；机器校验 82 页全过，另人工逐页核对 8 页 basis 原文（81-hardships / cave-estate / monster-background / narrative-rhythm-curve / philosophy / four-dimensional / wukong-tangseng-benchmark / dialogue-sentiment）与结论一致。
> - **偏差与边界（如实）**：① `character-semantic-network` 与 `theological-intervention-network` 两页 HTML 内**各有两个 `<h1>`**（hero 与正文 header 各一），本批同步改为同一结论句，重复 h1 的既有结构缺陷未动；② `tag-cloud.html` 的条目 `title/desc` 未同步——导航标签按设计保持专题名，不随结论漂移；③ `site/en/` 138 页标题不在本批（EN 站另排）；④ 结论属编辑判断，机器只保证了长度/唯一/数字回查，语义是否成立建议人工再过一遍。
> - **文件**：见 file-index W1347 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1346（2026-11-28）：Belbin 双页改热力矩阵 + P2 两页 3D 深度语义收口

> **来源**：用户 2026-11-28「处理 P2 的 3D 图表」（与 W1345 遗留的两页 9 轴雷达一并收口）。
> - **雷达族清零（基线 2 → 0）**：`relationships` 与 `pilgrim-team-dynamic-network` 的 9 轴 Belbin 雷达 → **行=角色、列=成员的热力矩阵**（单色顺序色阶·格内数值按底色亮度翻转·色阶条图例·`.chart-tooltip` 悬停）；`id`/函数名一并改 `heatmap`，残留雷达签名实测 **0** ⇒ R5 判据下不再有存量豁免页。
> - **P2-1 character-relationship-3d 深度改为数据维度**：原 z 由聚类环几何推导（装饰性），改 **z =（阵营层级 group 0-4 − 2）× 45**（取经团最近 −90 · 龙族最远 +90，层间距 45），层内成环；并把 `velocity.z` 置零、每帧写回 z，避免力导向把深度语义抹平；相机改 3/4 视角（theta −0.85 / phi 1.22）+ fog 200→560，使五层分面可辨；页内加读法说明。`group` 的选取依据：22 节点均有 `group` 与 `GROUP_NAMES`（5 阵营），而 `importance` 已被球半径占用、`source_chapters` 是代表性引证非全量出场。
> - **P2-2 journey-geo-3d 高度改为时间维度**：原 y 取程序化地形噪声（无数据含义），改 **高度 = 回目序号**（`chapterIndex()` 正则取首回目数·12 回 → 6 · 98 回 → 40），长安最低、灵山最高；地形保留为底景；`orbitTarget.y` 与 `VIEW_INITIAL.ty` 同步（否则复位会跳），相机 phi 1.02 + fog 220→420。
> - **验证**：`check_chart_data` 239 页 · **基线 0** · FAIL 0；`check_js_syntax` 873 通过；CSP 注入后 `--check` 0 漂移；对比度探针两口径见收官记录；代理侧另用 headless 浏览器对四页截图实测（热力矩阵 9×5 / 5×9 与色阶条正常、3D z 分层实值 g0→−90…g4→+90、路线由低到高）。
> - **边界**：`site/en/relationships|pilgrim-team-dynamic-network|character-relationship-3d` 为英文镜像，不在本批范围，需另排 EN 批；两页 3D 仍无本仓 Playwright 运行期档案（代理用临时 headless 副本取证后已清理）。
> - **文件**：见 file-index W1346 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1345（2026-11-28）：雷达族 A 组 16 页降级 + C 组 3 页取证（基线 21 → 2）

> **来源**：用户 2026-11-28「继续处理剩余的 21 页雷达族图表」——W1341 报告 §九第 2 档的剩余面。
> - **A 组 16 页改造**（单选实体雷达 + 均值降序点图，各页 axes 实读 4–8、series 一律 1）：heaven-power(12 系列) / monster-sociology(10) / linguistics(8) / social-media(8) / risk-project(8) / language-style-radar(7) / intertextuality(7) / six-senses(7) / guanyin(6) / cognitive-psychology(5) / four-dimensional-research(5) / mbti-evolution(5·阶段切换) / pilgrim-team-psychology(5) / character-sentiment-arc(4) / monster-victims(4) / four-heavenly-kings(4)。
> - **C 组取证后分流**（先取证再处置）：monster-ecology（5 轴 × **12** 系列）改造，顺带订正图注「15 代表妖怪」→ 数据实为 12；theological-intervention（5 × 3）与 ming-political（3 × 3）**本就合规**，只补 `chart-radar-meta` 声明、渲染零改动——基线此前把合规页一并冻结属口径粗。
> - **归一化基准根修（本批最重要的把关）**：单选化会让「按传入数组取 max」的归一化退化成「每维最大值=自身」⇒ 多边形恒满格。six-senses 由子代理自查发现并改为全量基准；**intertextuality 同型缺陷由主会话复核发现**（panel 把筛选后的 1 条传给 renderRadar，后者按它取 max），改为模块级 `radarMaxes` 取自全量。其余 17 页扫过 `d3.max` 用法，无此形态。
> - **偏差与发现（如实登记）**：① social-media 八轴取值恒 0/1 ⇒ 轴均值恒 0.5、点图不可排序，改用页面既有的 `workplace_fit` 并在点图上方明示排序键；② monster-sociology 的 `json/mount_deserters.json` 缺 `harm_severity`/`owner_influence` 两字段（http 模式该两轴 undefined），属改造前既存数据漂移，本批未修；③ `site/en/mbti-evolution.html` 英文镜像仍为 5 人叠加（EN 站不在 R5 辖区，留后续 EN 批）；④ 基线注释把 four-dimensional 记为「4 轴 × 5 系列」，实读为 5 轴 × 4 系列。
> - **验证**：`check_chart_data.py` 239 页 · 基线 **2** 页 · **FAIL 0**；`check_js_syntax.js` 873 文件通过；`generate_csp.py` 17 页注入后 `--check` 0 漂移；对比度探针两口径（body / graphic）均 **0 处违例**；`verify_delivery --scope full` 见本批收官记录。
> - **过程记录（第三次撞同一判据）**：辅助三文档的批次行写了「16 页 / 3 页」，被第 31 槽 C5c 判为裸聚合数字（W1342 写「27 页」、W1345 写「16 页 / 3 页」都是同一形态）⇒ 改为不带数字的「多页 / 取证分流」，数字交给 `radar-family-baseline.txt` 与 CHANGELOG 段承载。**规律**：批次行只写结论词，不写会随清理漂移的计数。
> - **边界**：无浏览器运行期取证（仓库无 node_modules/Playwright），19 页的下拉/点图联动建议巡检手点；relationships 与 pilgrim-team-dynamic 两页 **9 轴 > 8**（Belbin），属图型改造，留 W1346 热力矩阵。
> - **文件**：见 file-index W1345 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1344（2026-11-28）：narratology 12/16 轴雷达改热力矩阵 + 三简单页脚前插

> **来源**：用户 2026-11-28「做」——W1343 遗留项（W1341 报告 §九第 2 档最后两页 + 页脚链滞后）。
> - **双页图型改造**：narratology-12d（12 轴）/ narratology-16d（16 轴）→ **行=维度、列=4 指标的热力矩阵**（`scaleBand` 双轴 + `d3.interpolateBlues` 单色顺序色阶 + 色阶条图例 + 行标挂全名 `<title>`）。数值字色按底色相对亮度自动切墨/白，抽样对比度 5.82–17.91:1。数据零改动，原「雷达面积越大…」解释句改为「颜色越深表示得分越高」。
> - **族签名迁移（关键）**：`svg id="chart-radar"` → `chart-heatmap`、`renderRadar` → `renderHeatmap`，全页残留计数 0 —— 否则 R5 仍按 `id="*radar"` 认作雷达族，改造等于没改。两页同步从基线删行（23 → **21** 页）。
> - **页脚链收口**：`site/index.html` / `cross-time-danmaku` / `tag-cloud` 三简单页脚前插 W1344（复用 `batch_cascade._foot_upsert` 单一写入逻辑，不自建第二套插链实现），`dukou-engine.html` 由 `gen_version_footer.py --apply` 同批升到 W1344 —— 四页脚链头自此一致。
> - **验证**：`check_chart_data` 239 页 · 基线 21 · **FAIL 0**；`check_js_syntax` 873 文件通过；`generate_csp` 注入 2 页后 `--check` **0 漂移**；`check_structure` 2047 style 块平衡；第 80/82 槽探针重跑后 `verify_delivery --scope full` 见本批收官记录。
> - **过程记录（对比度探针抓出的真缺陷·三态收敛）**：首轮对比度探针（graphic 底色口径）报 **12 处 < 3:1 · 1 页**（narratology-16d 暗色态单元格数字继承页面 `--ink-soft`，根因是渲染用 `.attr('fill')` 表现属性、被样式表规则盖掉）⇒ 改 `.style('fill')` 内联样式后降到 **2 处**（仍是暗色态最高值格：暗色把蓝色阶整体提亮，浅色字对白底亮蓝仅 2.95）⇒ 最终给数值加**固定白底浅衬片**（20×14·opacity .86）+ 字色恒墨，两口径均 **0 处违例**。教训：热力矩阵的数值字色不能靠"按亮色阶算一次"决定，暗色态会整体改色阶。
> - **边界（如实）**：本批仍无浏览器运行期取证（仓库无 node_modules/Playwright）；热力矩阵的行列标签在 320px 窄屏下的换行表现建议巡检时看一眼（`chart-degrade: scroll-x` 已声明）。
> - **文件**：见 file-index W1344 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1343（2026-11-28）：雷达 P0 四页改造（单选实体雷达 + 全量排序点图）

> **来源**：用户 2026-11-28「继续」——W1341 报告 §九第 2 档，先做系列过载四页（P0）。
> - **改造对象**：monster-female-network（4 轴 × **17**）/ underworld-power-network（5 × **16**）/ monster-capability-radar（5 × **15**）/ monster-hierarchy-network（5 × **14**）——雷达改为**只绘 1 个实体**，全量对比移入下方**均值降序点图**，下拉选择与点图点击双向联动。
> - **合规声明**：四页各加 `<!-- chart-radar-meta: axes=N series=1 -->`，并各自从基线删行 ⇒ 重新受 R5 约束且通过（基线 27 → **23** 页）。
> - **附带修正（改造引入的语义失效，一并根修）**：① 单系列时原「按类型聚合的可点击图例」会一点就把唯一多边形隐藏 ⇒ 降级为静态类型标注（多系列路径原样不动）；② monster-capability-radar 的 4 处 `renderRadar()` 调用（多边形点击 / 图例点击 / 切换按钮 / renderAll）统一改为「切换选中实体」，消除「选中实体与雷达所绘实体不一致」。
> - **验证**：`check_chart_data.py` 239 页 · 基线豁免 23 · **FAIL 0**；`check_js_syntax.js` 873 文件通过；`generate_csp.py` 注入 2 页后 `--check` **0 漂移**（874 页/916 哈希）；`check_structure.py` 2047 style 块括号平衡。
> - **过程记录（判据与工具档位不一致·待后续统一）**：第 74 槽 C1 判「CHANGELOG 65 段 > 窗口 64」时，`archive_segments.py` 默认走体积档判「体积未超阈值·无段可迁」⇒ **段判红而工具拒绝迁移**。本批以 `--keep 60` 显式走段数档解除（迁出 5 段）。根因是 W1340 把工具默认档切到体积档、门禁仍按段判红的遗留不一致；建议后续让工具在段数超窗时自动降档，而不是要求人工记得 `--keep`。
> - **边界（如实）**：本批无浏览器运行期取证（仓库无 node_modules/Playwright），下拉与点图联动建议巡检时手点一次确认；narratology-12d（12 轴）/ narratology-16d（16 轴）两页属**结构改造**（§4B 禁用条件：维度 >8 改热力矩阵），留 W1344，本次未动。
> - **文件**：见 file-index W1343 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1342（2026-11-28）：雷达族入 §4B 选型表 + 族注册判据（W1341 审查的判据侧收口）

> **来源**：用户 2026-11-28 指令「都做」——批准 W1341 报告 §九第 1 档（判据侧三项）并补齐 3 项辅助文档 WARN。
> - **§4B 第 10 族（雷达图）**：`DESIGN.md` §4B 增行——数据形态「多实体 × 多维度同构评分（维度 ≤8·单图实体 ≤3）」/ 图型「雷达图（自绘 polygon + 径向刻度）」/ 禁用条件四款（维度 >8 改热力矩阵 · 单图系列 >3 改「单选实体雷达 + 全量排序点图」 · 多数轴取值齐平禁用 · 无精确比较需求改点图/表）/ 代表页 language-style-radar.html / degrade: simplified。章首「9 族 45 格」→「10 族 50 格」。
> - **spec-check 常量同源**：行数硬编码 9 → `EXPECT_SPEC_ROWS = 10`；改表不同批改常量即 FAIL（报错信息带常量值，避免「改了表门禁假绿」）。
> - **R4 族注册判据（新）**：site/data 实际渲染的族必须已在 §4B 章内注册——表外族一页在用即 FAIL（W1341 实证：雷达族 27 页在用而表内无此族）。签名取 id/function 级；**刻意不复用 R3 词表**：把「雷达」并入 R3 会把「页脚链到 *-radar.html」的纯提及判成措辞×实现错配（W1341 实测 6 页此形态）。
> - **R5 雷达规模判据（新）**：基线外页面须声明 `<!-- chart-radar-meta: axes=N series=M -->` 且 axes ≤8、series ≤3；基线 `scripts/output/radar-family-baseline.txt` 冻结存量 27 页（逐页标注轴×系列与超标等级·删一行 = 该页重新受判据约束）。
> - **验证**：`check_chart_data.py` 现网 239 页 · 基线豁免 27 · FAIL 0 页；`--spec-check` 10 行 0 空格；`--self-test` 10 例 PASS（新增 R4/R5 四例：表外族检出 / 已注册放行 / 缺规模声明检出 / 超限与基线豁免）；新增 `tests/unit/test_check_chart_data.py` 7 例全过（含「改表不改常量必红」与「基线 27 条且路径存在」锁）；ruff 0 违规。
> - **辅助文档补齐**：README / STRUCTURE / 项目说明 当前批次行 → W1342（`bump_version.py` 已于 W711 停用，改为按各文件现行形态手工同步）。
> - **过程记录（如实）**：首轮 `--scope full` 3 项 FAIL 均属「本批改动的跟随面」——① 第 31 槽 C5c 裸聚合数字 4 处（辅助三文档新写的「存量 27 页」被判裸数字）⇒ 改为不带数字、指向基线文件（数字随清理会漂，本就不宜写死）；② 第 31 槽 C5d stats 漂移 ⇒ `stats.py --w W1342` 刷新（pytest_collected 1968→1975 等 18 处标记面跟随）；③ 第 45 槽目录清单漂移（`_w1341/_w1342` 新件未入 Git 索引即 refresh 必漏·W896 口径）⇒ 先 `git add` 再 `gen_folder_docs --refresh`；④ 站内搜索索引内容漂移 ⇒ 重跑 `_gen_search_index.py`。另 pytest 3 例（`test_cascade_handover_rotate`）暴露手工滚动缺陷：W1341 批把指针留成「W1335 及更早」而窗口最老块是 W1336 ⇒ 本批按 W713 归位为「W1337 及更早」（= 当前 min 块），教训是**手滚概要块必须把指针同步到 min 块，或直接用 `batch_cascade` 滚动**（判据已有，本次是绕开判据所致）。
> - **边界（如实）**：本批只立判据与基线，**未改任何页面**——存量 27 页的雷达过载仍在其位，改造属 W1341 报告 §九第 2 档（另批）；3 个简单页脚（index / cross-time-danmaku / tag-cloud）仍停在 W1340 链头，由下次级联批统一前插。
> - **文件**：见 file-index W1342 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1341（2026-11-28）：图表选型审查报告落盘（雷达族选型裸区）

> **来源**：用户指令「先把体检结果落成文档存档」（前序为 `build-web-data-visualization` 插件能力评估 → 「图表选型体检」选项 → 90 页只读扫描）。
> - **审查定位**：审查对象由「画得对不对」换成「**选得对不对**」——编码层选型，与 W1259 全站可视化图表审查（渲染/数据/门禁覆盖）互补不重叠。
> - **P0（判据缺口）**：`DESIGN.md` §4B 九族选型表的机判把表体行数硬编码为 9（`scripts/check_chart_data.py:154`），而**雷达族 27 页在用却不在表内** ⇒ 无数据形态约束 / 无禁用条件 / 无窄屏降级 / 零机器判据。页面自证：[six-senses-narratology-network.html](site/data/six-senses-narratology-network.html) 正文写「雷达图四条轴里只有引用度一条拉开差距，其余三条完全齐平」。
> - **P1（规模失效）**：系列过载 12 页 ≥7 系列（4 页 ≥14：monster-female 17 / underworld 16 / monster-capability 15 / monster-hierarchy 14）；轴数超限 2 页（narratology-16d 16 轴 / narratology-12d 12 轴）。
> - **P2（3D 无数据深度）**：`character-relationship-3d.html` 的 z 由 `groupIdx` 聚类环几何推导（L1442-L1470）；`journey-geo-3d.html` 自述「本页提供立体纵深感」（L301）。
> - **P3（编辑层）**：标题全为主题名而非结论；主题多页同构（取经路线 5 / 妖怪 7 / 叙事学 4）；实验图表页（chart-design 三装置）判为刻意保留。
> - **自我修正 4 项**（探针初判被逐页取证推翻）：截断基线轴（实为气泡半径/箱线/散点域）· 37 页缺 tooltip（命名变体假阴性，实测仅 8 页无交互且均为文本/检索页）· 力导向掩盖层级（实为 `forceX/forceY` 分层锚定）· 12 等分饼图（实为 `.value(1)` 表盘布局）。教训：族/功能探针须做命名变体枚举，禁单一命名命中即下结论。
> - **已达标面**：0/90 页命中彩虹/涡轮色阶 · 90/90 页 EMBEDDED 回退 · 87 页 a11y / 84 页 audit 注入 · 双轴 3 页 5 图全部有右轴标注（不列整改）。
> - **验证**：4 个临时只读探针实跑（族签名/域值/轴×系列/悬停实现）+ 逐页代码取证；报告落 `docs/11-方案报告/审查与评审/图表选型审查报告-2026-11-28.md`（10 章 + 2 附录）；`docs/11-方案报告/README.md` 篇数 27→28 + 编号 156 登记；`verify_delivery.py --scope docs` **退出 0**（核心 FAIL 0 · 辅助 WARN 5：页脚版本滞后 1 + 辅助文档里程碑 token 3 + 存量缺内嵌回退 7 页冻结项）；`generate_csp.py --check` 874 页 0 漂移（本批未改内联脚本）；站内搜索索引 docs 998→999 已重跑生成器刷新。
> - **边界（如实）**：只审 ZH `site/data/` 90 页；`site/en/` 82 图表面、饼图类别数、面积图系列数、浏览器渲染实测均未取证（报告 §十）；探针会话临时脚本未入库，固化为第 1 档建议。
> - **文件**：见 file-index W1341 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

# 更新日志

📖 阅读契约（W707）**：查表型——判断「当前版本/最近批次」时只读**顶段 1 个版本段**；查历史段用 grep（`grep -A 30 "### vX"`）；完整通读非预期用法（历史细节在 archive/docs/CHANGELOG-ARCHIVE*.md·grep 单段查勿打开通读）。
本项目所有重要变更均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/)。

## [Unreleased]

> **W### 编号规则**：每个版本段标注唯一 W### ID（W001-W1404），v0.8 内部细分 W008.1-W008.7（B0-B7）。每个 W 附四件套字段（来源/文件/验证/状态）。反向索引见 [scripts/output/file-index.md](scripts/output/file-index.md)（给定文件查改几次）。
>
> **v/W 双键口径（W706）**：时间点查询以 W 号为准（单调键）；v 号在 W659-W667 合并段/并行批次区间不单调（v2.3.262〔W661〕列于 v2.3.261〔W666〕后）；v 号形态演化（阶段标签化·方案 D）经盘点 docs/superpowers/plans/2026-10-11-version-space-inventory.md 后另批实施。
>
> **方案 D 形态切换（W711 生效）**：自 W711 段起，CHANGELOG 段标题去 v 号（新形态 `### W###（日期）：标题`）；W001-W1000 段保留 `### vX.Y.Z（日期）：W###` 历史形态不改写；v 号降格为阶段标签（v2.3·无 patch）；CITATION.cff version 改批次号形态（"W###"·CFF free string）；file-index 历史条目保留 v 引用、新增条目 W only。
>
> **历史版本归档**：v0.1 - v2.3.17（W001-W1000）已迁移至 [archive/docs/CHANGELOG-ARCHIVE-tier2.md](archive/docs/CHANGELOG-ARCHIVE-tier2.md)（W513 二级归档）；W422 再归档 v2.3.18-v2.3.31（W400-W416）段；W511 归档 v2.3.32-v2.3.82（W417-W464）段 + v2.3.83（W484）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)。W681 归档 v2.3.84-v2.3.249（W485-W649）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)。W736 再归档 v2.3.250-v2.3.293（W650-W699）段至 [CHANGELOG-ARCHIVE.md](archive/docs/CHANGELOG-ARCHIVE.md)（源文件超 50KB/500 行阈值）。本文件正本按 110 段窗滚动（W960 窗口制·正本最老段随批推进·早期形态：W650-W710 段用历史 vX.Y.Z 形态·W711+ 段用批次键 W### 形态）。
>
> **全站页数口径**（W459 建·W702 实跑刷新，各门禁分母不同）：HTML 共 875<!--stats:html_total--> 页（site/data 91<!--stats:site_data_html--> + site/en 138<!--stats:site_en_html--> + site 根 10<!--stats:site_root_html--> + site/reader 636<!--stats:site_reader_html-->）；CSP 覆盖 874<!--stats:csp_covered--> 页（排除 `_template.html`）；check_js_syntax/check_structure 扫 873<!--stats:scan_files--> 文件（再排除 `_shell.html`）；check_seo_head 扫 873<!--stats:seo_scanned--> 页（site 全树减两个模板壳）；inline_css 同步 638<!--stats:inline_css_pages--> 页（site 全树含 INLINED 标记页）；「可视化页 90<!--stats:visualization_pages-->」= site/data 88 减 `_shell.html`。
>
> **维护契约**：① 已发布版本段（历史）只增不删、禁改；② 新版本段插入/重排只用脚本 + 结构断言（锚点唯一性 + 版段 order 校验），勿手工 Edit 大段；③ 每段保持四件套（来源/文件/验证/状态），建议单段 ≤ 25 行（超长拆「执行/验证/范围纪律」分条）；④ 新批编号先 Grep 现役段取 max+1 再写（防撞号）；并发期动工前在 [W批次编号对账表](docs/00-导读/W批次编号对账表.md) 登记认领（W663 起·版段递延时以对账表为准）。
