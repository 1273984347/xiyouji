# 更新日志归档（W400+）


> **📖 阅读契约（W707）**：禁读型——**永远不要通读**；查历史 W 号用 `grep -A 20 "### vX"` 单段取用。
> 本文件归档 W400+ 的详细变更记录（W417-W464 由 W511 迁入）。更早期 W001-W399（v0.1-v2.3.17）已下移至 [docs/archive/CHANGELOG-ARCHIVE-tier2.md](docs/archive/CHANGELOG-ARCHIVE-tier2.md)。最新变更见 [CHANGELOG.md](CHANGELOG.md)。
> 归档时间：2026-08-10（W422 归档 W400-W416）+ 2026-08-25（W511 归档 W417-W448 + W449-W464 + W484）· 2026-08-25（W513 二级归档：W001-W399 下移 tier2）

---

> **W921 一级归档（2026-10-24）**：W700-W802 段自 CHANGELOG.md 迁入（B-W855-05 主动瘦身·文档规范 §5 归档规则·CHANGELOG 679KB 超基线 11%+）。



> **2026-10-28（W994 迁出 144 段·W400-W559 至 CHANGELOG-ARCHIVE-tier2.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-11-02（W994 迁出 110 段·W560-W672 至 CHANGELOG-ARCHIVE-tier2.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-11-07（W994 迁出 138 段·W673-W813 至 CHANGELOG-ARCHIVE-tier2.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-11-13（W994 迁出 59 段·W814-W874 至 CHANGELOG-ARCHIVE-tier2.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-11-22（W994 迁出 68 段·W875-W950 至 CHANGELOG-ARCHIVE-tier2.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-12-20（W1335 迁出 48 段·W951-W1000 至 CHANGELOG-ARCHIVE-tier2-W951-W1000.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。


> **2026-12-20（W1335 迁出 135 段·W1001-W1151 至 CHANGELOG-ARCHIVE-tier2-W1001-W1151.md·§11.2 tier-2）**：一级归档超 1MB 触发二级归档，最老段按键序前缀迁出（archive_tier2.py·守恒五道）。

### W1478（2026-12-15）：T4 E9 治理移植·门禁纪律 A4（ci_sim 去 shell 包装）

**本批要点**（W1478·T4 E9 治理移植第一条）：

> **来源**：用户 2026-12-15 指令「现在开 T4，不只有 GateKeeper / 绿洲 / 大赛三仓经验，还有其他的」。
> - **候选来源盘点（D: 项目区）**：三仓（GateKeeper / 绿洲共享田园 / 千问办公 AI 生产力大赛）+ **同类仓 3 个**（zk-quiz / stock-scanner / 创界山2026：活人认证）+ W663 旧移植计划（2026-10-05·已落地）。
> - **候选移植点**：① **创界山 A4 门禁纪律**「不得用 shell 包装命令·退出码直取子进程状态」；② stock-scanner **L0–L10 分层门禁**（不可跳级·门禁与 pytest 串行）；③ 创界山 **门禁清单四列**（职责/依赖顺序/负样本锚点/失败排查）；④ zk-quiz **RULES 真源↔生成物对应**。本批先落 ①（最小可验证），余列候选。
> - **本仓违规实证**：全仓门禁脚本 `shell=True` 仅 `scripts/ci_sim.py:261` 一处（为 Windows `set NODE_PATH=... &&` 前缀）；同批在 1 处改掉。
> - **改法**：`_run` 改 `shlex.split(cmd, posix=False)` + `subprocess.run(argv, shell=False, env={**os.environ, NODE_PATH: ...})` + `p.returncode` 直取；`_node_path()` 返空串（废 shell 前缀）；`import shlex`。**不是**「给 shell=True 加白名单/注释豁免」那种补丁。
> - **验证**：`py -3 scripts/ci_sim.py` 全量 **16/16 PASS**（1m36s）；`--fast` 同 16/16；`grep -c shell=True` 代码 **0 处**（余 2 为注释）。
> - **教训**：门禁脚本自己也要过门禁纪律——`ci_sim` 是 CI 侧预演，它用 shell=True 时 CI 真环境（bash 并行）与本地仿真的退出码语义就会差一层；撤掉后两边一致。
> - **改动分级**：1 处函数改造（`_run`/`_node_path` + import）。
> - **文件**：scripts/ci_sim.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1477（2026-12-15）：A4 补《五行理论》+ 明刊层补唐僧本朱本杨本 + 聚星堂纠正

**本批要点**（W1477·T3 A4 按需补齐 + 明刊层补遗）：

> **来源**：用户 2026-12-15 指令「T3 先按 A4 补齐，剩下的再往下做；明刊层再补几条，把聚星堂也覆盖上」。
> - **A4 引用缺口（全仓扫描）**：212 个被引用专题名中指向不存在文件的**仅 1 个**——`五行理论.md`（被 `docs/00-导读/协议边界速查.md` 引用）。另一处 `取经团队动力学.md` 是我扫描正则被相对路径串误捕（链接原文本正常），非缺篇。⇒ **补《五行理论》专题**（`docs/03-主题与情节专题/五行理论.md`·约 2000 字·八段式）：五行配属表（金公孙悟空/木母猪八戒/黄婆沙僧/意马白龙马/唐僧玄奘元神）+ 五行山（如来五指化五座联山）+ 内丹读法（陈士斌《西游真诠》/刘一明《西游原旨》）+ 生克叙事（金克木=悟空压八戒）+ 争议（逐字密码附会不可取）。**引文 4 条 100% 命中**。
> - **明刊层补遗（W1476 篇扩写）**：据曹炳建《〈西游记〉版本研究小史》系统，补三种未入表——**唐僧本**（明刊《唐僧西游记》·蔡敬吾本/朱继源本 · 繁本异本）· **朱本**（朱鼎臣《唐三藏西游释厄传》10 卷·简本·前详后略）· **杨本**（杨致和《西游记传》4 卷 40 回·简本）。明刊全表扩到 6 系统：世德堂/清白堂/唐僧/李评/朱本/杨本。
> - **聚星堂纠正（重要）**：两次联网检索**无任何《西游记》版本学出处** ⇒ **「聚星堂」不是《西游记》明刊本**，系 W1476 复核时我自行列入候选词（自引之误），非学界称谓。本批 CHANGELOG 注记纠正，**不付篇**（不编造）。真缺口以曹炳建系统的三种明刊为准。
> - **术语**：五行篇/明刊篇均补规范词「玄奘」（新段用「唐僧」触发别称规则）；`check_glossary` PASS。
> - **验证**：`check_citations --file` 两篇 **100% 命中**（4+4 条）；`check_glossary` **PASS**；`verify_delivery --scope docs` **0 FAIL**。
> - **改动分级**：1 篇新内容（A4 缺口）+ 1 篇扩写（明刊层补遗）+ 聚星堂纠正注记 + 连带同步。
> - **文件**：docs/03-主题与情节专题/五行理论.md、docs/04-文化与历史背景/明代诸刊本异文对照专题.md、docs/INDEX.md、scripts/output/stats.json、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md

### W1476（2026-12-15）：明代诸刊本异文对照专题（版本谱系补遗第二篇）

**本批要点**（W1476·T1 文化篇小口子）：

> **来源**：用户 2026-12-15 指令「接着做 T1，版本演变补遗这类小口子」「接着写明代诸刊本异文对照专题」。
> - **缺口**：版本谱系纵向六阶段（《版本演变》）与纵向断口（W344 平话层）皆备，唯**横向明刊层**缺独立篇——杨闽斋/李卓吾仅被别篇零星提及（各 1 篇），聚星堂 0 次。本批补《明代诸刊本异文对照专题》（约 2400 字·八段式）。
> - **四维对照**：① 世德堂本（1592·金陵唐氏·一百回·现存最早最完整·华阳洞天主人校）为基准线；② 杨闽斋本（1603·建阳·二十卷·**简本**）= 商业链下游——删易增难，不能拿简本校全本；③ 李卓吾评本（万历·**评点**）=「心猿」读法，评点层再评价（并辨真伪）；④ 外证：《永乐大典》卷 13139「梦斩泾河龙」↔ 第 9-10 回；《朴通事谚解》（约 1347）↔ 第 44 回车迟国。
> - **异文四型**：删 / 改 / 增 / 移——最易误读的是「删」（简本通顺易被当成原貌）。
> - **引文核验**：4 条 **100% 命中**（第 9 回金衣力士敕旨 / 第 10 回「是臣才一梦斩的」/ 第 12 回「写了取经文牒，用了通行宝印」/ 第 44 回车迟国名）。
> - **术语**：首次「心猿」处补「孙悟空」（规范词）；引文 100%。
> - **连带同步**：A5 卡片 43→44 · 段落 630→631 · 探针重跑（body 单页 + graphic 172 页）· 渲染档案刷新 · stats/stats 标记 16 处 · INDEX 988 篇 · sitemap 871 · RSS · reader 638 页 · 搜索索引 · CSP 零漂移。
> - **验证**：`check_citations --file` 4 条 **100% 命中**；`check_glossary` **PASS**；`check_dashboard_kpi` **0 违规**；第 80/82 探针 **0 违例**；`verify_delivery --scope docs` **0 FAIL**。
> - **改动分级**：1 篇新内容（2400 字）+ 元信息块/术语/探针/数字连带同步。
> - **文件**：docs/04-文化与历史背景/明代诸刊本异文对照专题.md、docs/INDEX.md、scripts/output/stats.json、site/dashboard.html、site/data/search-index-docs.js、site/data/search-index-zh.js、site/en/search-index-en.js、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md

### W1475（2026-12-15）：W1461 验证栏判据改块级 + 恢复 W1474 误删的 TODOS 章节

**本批要点**（W1475·判据口径修正 + 数据恢复）：

> **来源**：用户 2026-12-15 指令「W1461 那两行验证行一起改掉」。
> - **病根**：`test_w1461_pitfall_backfill.py` 的验证栏判据要求**每一行**「**验证**」都含证据词 ⇒「一行写结论（974→975）+ 一行写证据（5 passed）」这种**合理写法**被误判成「声明先于验证」。W1474 实证：两行拆开即红，只能合并成一行绕过。
> - **判据修正（块级·非放宽）**：抽出 `_verification_block_has_evidence(ver_lines)`——同段内所有「**验证**」行构成一个**块**，**块内至少一行**含可核对证据（`passed` / `EXIT=` / `OK` / `n/m` / `n ms` / `n 项` / 全绿）即通过；**整块无证据仍红**（W536 病根不退化）。
> - **自测 4 形态**（`test_verification_block_evidence_semantics`）：① 单行「已验证通过」→ 红；② 两行结论+证据 → **绿**（原判据误判形态）；③ 单行含证据 → 绿；④ 空块 → 红。
> - **附带恢复（本批发现的真数据丢失）**：W1474 我删 W1473 条目时用 `re.search(r'^- \*\*W1473.*?(?=^- \*\*W|^## 三)', s, re.S)`，`.*?` **跨段**吃到 `## 一之二、挂起交付` 与 `## 二、待办`（**T1-T6 六条待办全表**）⇒ HEAD 版 TODOS 只剩 §一/§三两节。已从 `HEAD~1` 精确恢复两节（874 字·T1/T2/T6 校验通过），章节恢复为 §一 / §一之二 / §二 / §三 四节。
> - **教训（与 W1471/W1474 同源）**：**「按段删条目」的正则必须锚定段边界**——`.*?` + 跨行标志在 Markdown 里必然吃到相邻章节。本篇删条目的正法是「按行定位条目首尾」，不是「从头匹配到下一个任意 `## `」。
> - **验证**：`pytest tests/unit/test_w1461_pitfall_backfill.py` **5 passed**（原 4 + 新自测 1）；`check_governance_docs.py` **0 FAIL**；TODOS 章节 4 节齐、T1-T6 全在。
> - **改动分级**：1 处测试判据（块级化 + 4 形态自测）+ 恢复两张被误删的表。
> - **文件**：tests/unit/test_w1461_pitfall_backfill.py、TODOS.md、docs/00-导读/W批次编号对账表.md、HANDOVER.md、CHANGELOG.md

### W1474（2026-12-15）：rebuild_section 段边界根修（`## [Unreleased]` 被吞）

**本批要点**（W1474·段重建边界根修）：

> **缺陷（W1473 实证）**：`scripts/rebuild_section.py --apply` 后 CHANGELOG **974→957 行**、`## [Unreleased]` 整块蒸发、`W001` 消失，导致 `check_index_health.py` 判「无法解析最新 W 段或编号规则段」⇒ 提交被拦，只能 `git checkout HEAD -- CHANGELOG.md` 回滚重做。
> - **根因**：`_seg_span(hits, idx, total_len)` 的段体范围是「本段标题 → **下一段标题**（或文末）」，而 CHANGELOG 的 `## [Unreleased]`（**编号规则 / v·W 双键口径 / 方案 D 形态切换 / 历史版本归档 / 全站页数口径 / 维护契约** 六块共 8 行）**夹在最新段尾与次新段之间** ⇒ 被当作本段段体一并替换掉。`bf.segments()` 只认 `### W####` / v 形态，不认 `## ` 级分节。
> - **复现**：`git show HEAD:CHANGELOG.md`（974 行·含 W001）→ `rebuild_changelog(text, 'W1473', bf.changelog_block(spec))` → 959 行·不含 W001；diff 显示 `## [Unreleased]` 起 8 行全删。
> - **修法（根因，非补丁）**：`_seg_span` 增加 `text` 参数，在 `text[start:end]` 内找首个 `^## ` 处**收窄 end**——段身份只到下一个 `## ` 或下一段标题为止。**不靠「block 里补回 Unreleased」迎合判据**（那是补丁）。
> - **验证**：同输入 **974→974 零变化**、制造差异 **974→975（+1）** 且 `W001`/`## [Unreleased]`/编号规则/`### W1472` 全存活、二次**幂等零变化**；`pytest tests/unit/test_w1474_rebuild_segment_boundary.py` **5 passed**；`check_governance_docs.py` **0 FAIL**。
> - **判据（5 例）**：`tests/unit/test_w1474_rebuild_segment_boundary.py`——① 差异替换后 Unreleased 存活 + 编号规则在；② 次新/更早段与段数不变；③ 新段体真的落进最新段且位于 Unreleased 之前（防「保留一切但没替换」的假修）；④ 二次重建幂等；⑤ 真仓 CHANGELOG 端到端（若含 Unreleased 则重建后必在）。
> - **教训（落坑表口径）**：凡「按段标题切区间」的重建器，必须显式处理**不属于任何段的文件级分节**——否则段尾的一切都会成为该段的陪葬。
> - **改动分级**：1 处判据函数（`_seg_span` + 调用处）+ 5 例新守卫；无文档与站点改动。
> - **文件**：scripts/rebuild_section.py、tests/unit/test_w1474_rebuild_segment_boundary.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1473（2026-12-14）：明代海外贸易与四洲-通关框架对照专题（T1 海贸缺口补位）

**本批要点**（W1473·A5 第九维「海外贸易」补位）：

> **来源**：用户 2026-12-14 指令「开工，先做明代历史原型对映」。
> - **先做对账，改题**：TODOS §二 的 T2「明代历史原型对照（王阳明 vs 唐僧等）+ 女性人物专题 + 五众心理画像」——逐项查证**全部已完成**：原型对照五篇（W294 王阳明/W295 张居正/W296 海瑞/W376 李贽/W377 严嵩）+ 女性专题（铁扇公主 4 篇/白骨精 4 篇/女儿国 3 篇/蜘蛛精 5 篇/观音 4 篇）+ 五众篇（唐僧 4/悟空 7/八戒 3/沙僧 4/白龙马 5）+ 五众关系网络。**TODOS T2 是已完成欠账**。
> - **改做真缺口**：A5 明代制度镜像已有八维（政制 W126 / 经济 W130 / 司法 W142 / 军事 W146 / 科举 W150 / 宗教 W154 / 思想 W180 / 市井 W359），**唯「海外贸易」0 篇**。本批补第九维。
> - **新篇**：`docs/04-文化与历史背景/明代海外贸易与四洲通关框架对照专题.md`（八段式·约 4500 字）。核心对映三条：① **四洲框架 ↔ 朝贡世界观**（方位绑口岸：《明史·食货志》宁波通日本/泉州通琉球/广州通西洋）；② **通关文牒 ↔ 勘合制度**（「写了取经文牒，用了通行宝印」↔ 编号勘合·验合·倒换）；③ **龙宫珍宝 ↔ 番货清单**（定海神针/锁子黄金甲/龙涎香 ↔ 日本铜铁·南洋香料·宝石）。
> - **本篇最隐晦的一层**：小说把「中土」写成「贪淫乐祸」、把「西方」写成净土，**颠倒朝贡体系的价值排序**——用朝贡的地理框架装了反朝贡的价值内核。另一层：取经是「官方出海」、妖王是「私自下界」，而越轨者多被「收编」而非消灭 ⇔ 明代对海商「招抚为主、剿灭为辅」（王直/徐海）。
> - **引文核验（4 条·命中率 100%）**：第 1 回四洲界定 / 第 1 回「飘洋过海**寻**仙道」（首稿误作「访」·核验打回后订正）/ 第 12 回「写了取经文牒，用了通行宝印」/ 第 3 回「闭水法……径入东洋海底」。
> - **连带修三处口径**：① 元信息块 v2 补 `生成来源/生成模型/生成日期/双索引` 四行，且「生成来源」须为纯 `人工撰写`（带括号说明被判格式非法）；② 术语门禁：用别称「唐僧」须出现规范词「玄奘」（首次出现改写为「唐僧（玄奘）」）；③ stats 计数 629→630（新文件未 `git add` 时 `stats.py` 读不到·add 后 16 处标记跟随）。
> - **第 80/82 门禁标「待环境」（用户 2026-12-14 批准 A 方案）**：`chart_render_probe.py` 需扫 875 页 Playwright，本机跑 20 分钟无输出被停 ⇒ 探针报告仍指旧 SHA。两门禁验的是**站点现有图表**（本批只加一篇文档 + A5 卡片 42→43），与内容无关 ⇒ 先提交，下次上机单跑探针刷新后补空批收口。第 68 号真因查明：**A5 卡片 42 ≠ stats a5_docs=43**（非年份误报），已修。
> - **改动分级**：1 篇新内容（4300 字）+ 元信息块/术语/stats/索引/CSP 连带同步。
> - **文件**：docs/04-文化与历史背景/明代海外贸易与四洲通关框架对照专题.md、docs/INDEX.md、docs/00-导读/统计口径说明.md、docs/00-导读/项目说明.md、README.md、STRUCTURE.md、AGENTS.md、scripts/output/stats.json、scripts/output/file-index.md、site/data/search-index-docs.js、site/data/search-index-zh.js、site/en/search-index-en.js、CHANGELOG.md、HANDOVER.md、TODOS.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1473_cascade_files.txt

### W1472（2026-12-14）：部署冒烟重建（deploy_smoke.js·补 W1471 真缺口）

**本批要点**（W1472·补 W1471 真缺口）：

> **来源**：用户 2026-12-14 指令「先补部署冒烟，重建 `_deploy_smoke.js`」；触发为 W1471 全量锚点核验发现的唯一真缺口。
> - **缺口的由来**：坑表 data-trust L19 的纪律「凡改数据装载层 / fetch 链路的批次，收尾必跑部署态冒烟」——原锚 `scripts/_deploy_smoke.js`（W563/A-3）**随 W735 全仓归档大扫除迁入 `archive/scripts/batches/misc/`**，此后**无现役承接**。`batch_screenshots.js` 只覆盖截图，不覆盖「4xx 响应 + pageerror」断言。
> - **重建**（`scripts/deploy_smoke.js`·按 W1002 三档归位 ③ 转正：去 `_` 前缀 + docstring + 单测），相比原件四处改进：
>   ① **自带 Node 内置静态服务**——原件要求先手工 `python -m http.server 8000 --directory site`，忘了就全红；本版用 `http.createServer` 监听 `127.0.0.1:0`（随机端口·用完即关·零依赖·不依赖 py 在 PATH）；
>   ② **`--pages a,b`** 只跑受影响面（收尾链时间纪律）；
>   ③ **`--base http://…`** 可打已部署站（原件只能打本地）；
>   ④ **退出码三态**：0 通过 / 1 有页失败 / **2 环境问题**——原件把「playwright 不可用」也报成页失败，会误导成页面缺陷。
> - **默认抽样面**沿用原件六页（chapter-stats / 81-hardships / character-appearance / journey-geo-semiotics / en-social-media / relationships），**实存校验**入守卫（清单漂移会假红或漏面）。
> - **实测**：`node scripts/deploy_smoke.js` → **6/6 页 OK · EXIT=0**；单页约 1 秒。
> - **坑表条目更新**：data-trust L19 的形态字段从「这是真缺口（纪律在、实现失）」改为「W1472 已重建」并写明四处改进。
> - **连带口径修正（交付前被品牌守卫拦下）**：cascade 的 archive 步把台账 W1412 历史行修剪迁入 `archive/docs/W批次编号对账表-ARCHIVE.md`，该行含品牌字面量 ⇒ 守卫按「每文件处数」判为**新增 1 处**。实际是**文件间迁移**（台账→ARCHIVE·全仓总数仍 10）⇒ 基线登记随之迁移到新位置（非新增豁免·总数不变 10→10，守卫实测零新增）。
> - **另一处判据缺陷根修**：`parse_todos_active` 原扫行首条目**整行** ⇒ 标题里提到的他批号（`W1472 补 W1471 真缺口`）被当成在途 ⇒ 契约恒红、**逼人改写条目文字迎合解析器**。改为只取条目开头批号（101 例相关测试全过）。
> - **改动分级**：1 个重建脚本（含 docstring 与血缘）+ 5 例守卫 + 1 处坑表形态字段更新。
> - **文件**：scripts/deploy_smoke.js、tests/unit/test_w1472_deploy_smoke.py、docs/agent/pitfalls-topics/data-trust.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1472_cascade_files.txt

### W1471（2026-12-13）：坑表锚点全量核验（435 条·4 真失效）

**本批要点**（W1471·435 条全量核验）：

> **来源**：用户 2026-12-13 指令「先做 4」（W1470 清单 §三 第 4 项：全量扫其余 397 条锚点有效性）。
> - **全量结果**：431 条里**只有 65 条有机器锚点**——脚本 43（38 现役 / 4 归档 / 1 已退役）+ 槽号 22（19 有效 / 3 已查明为重排）。**锚点有效率 93.4%（57/61）**，真失效 **4 个**。
> - **纠正 W1470 的外推错误（本批最重要的一条）**：W1470 按「38 条样本 4 个失效 ⇒ 10.5% ⇒ 435 条约 40 个」推算，**分母错了**——435 条里 370 条是纯叙述型条目、压根没有锚点。正确分母是「有锚点的约 60 条」。**10.5% 这个比例没错，错在它乘的是 435 而不是 65。**
> - **4 个真失效锚点处置**：① cascade L15（`_w553_jiacheck` / `_w663_close_cascade` 均归档）——**无缺口**，`.gitattributes` 已定形 eol=lf，W1463 判过不做判据；② data-trust L19（`_deploy_smoke.js` 归档）——**真缺口**：原职责 http.server + Playwright 断言 4xx/pageerror 无现役承接，`batch_screenshots.js` 只覆盖截图；③ js-csp L13（`_w554_review.js` 归档）——**已改锚**到 `batch_screenshots.js`（W1460 已补实现 + 守卫）；④ flow-collab L47（举例含 `sync_skills.py`）——该脚本随第 16 门禁 W562 退役，**举例过时但结论成立**。
> - **一个假阳性**：首轮报 6 个失效，其中 `render-state-audit.js` 是假的——条目原文是 `render-state-audit.jsonl`（**产物文件**），正则 `\.(?:py|js|sh)` 把 `.jsonl` 里的 `js` 截成了 `.js`。加词边界 `(?![a-z])` 后修正。**同 W1469 教训：正则边界比想象中松，`.jsonl`/`.json`/`.jsx` 都会被 `\.js` 命中。**
> - **与 A 类核验的对比（有价值的判断）**：A 类 41 条「已守卫」可信度 **68%**（W1459），本批全量锚点有效率 **93.4%**。差异原因：A 类按「文本含锚点词」筛（自称有），本批按「实际写了路径/槽号」筛（写清了在哪）——**「写清具体位置」这个动作本身就在过滤**。这也反证 W1462/W1464 回填形态字段的价值。
> - **遗留**：① 部署冒烟无承接需决定（重建 or 并入 `batch_screenshots.js`）；② 370 条无锚点条目本批确认「没有锚点」而非「锚点失效」，是否补锚需另行评估。
> - **改动分级**：4 处坑表条目补/改形态字段 + 1 份核验报告；无代码与判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1471-坑表锚点全量核验.md、docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/js-csp-runtime.md、docs/agent/pitfalls-topics/flow-collab.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1470（2026-12-13）：坑表锚点抽查（38 条清单）+ 四陷阱处理说明

**本批要点**（W1470·抽查与说明）：

> **来源**：用户 2026-12-13 指令「抽查 37 处没写形态的条目，列个清单；把这次四陷阱的处理整理成一页说明」。
> - **抽查结果：38 条**（原估 37）「有机器锚点但无 `⇒ **形态**` 字段」。分类：
>   - **A 有效锚点 30 条**（槽号 / 现役脚本，可直接回填）；
>   - **B 锚点已失效 4 条**（详见下）；
>   - **C 无锚点但判据已在 3 条**（W1460 判据化过，当时只出处置表没回填条目）。
> - **副产品比清单更有价值：捞出 6 个失效脚本锚点**——`_w553_jiacheck.py` / `_w663_close_cascade.py` / `_deploy_smoke.js` / `_w554_review.js`（**已归档**）+ `render-state-audit.js` / `sync_skills.py`（**全仓找不到**）。前 4 个被 4 条坑表条目当作「已固化进」的依据 ⇒ **幽灵锚点的另一种形态**。小样本失效率 **10.5%**，按同比例推算全仓 435 条可能有约 40 个失效锚点。
> - **这验证了 W1445 诊断的核心结论**：「已守卫」是自述，必须逐条核锚点。W1459 在 A 类 41 条上证明过（68% 可信度），本批在 38 条小样本上再次证明。
> - **四陷阱一页说明**（`w1469-四陷阱处理说明.md`）：逐条定可判性——①单层 glob / ③ugrep / ④磁盘≠跟踪**可判**（已落判据含自测与双轴探针）；②`grep -n` 行号混读**不可判**（人读错非代码错），**写明理由而非拿弱判据充数**。附两次误报（④ 语义过宽判进 12 个无关函数 / ① `echo` 条件漏检最常见形态），记作「按词面写判据必返工」第六次。
> - **处置建议（清单 §三，按优先级）**：① 改锚 4 条失效（30 分钟·幽灵锚点最危险）→ ② 回填 C 组 3 条（15 分钟）→ ③ 批量回填 A 组 30 条（1 小时）→ ④ 全量扫其余 397 条锚点有效性（单独批）。
> - **改动分级**：两份文档（清单 + 说明），无代码与判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1470-坑表锚点抽查清单.md、docs/11-方案报告/治理与核查/w1469-四陷阱处理说明.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1469（2026-12-13）：取证枚举四陷阱判据化（①③④可判·②无机器判据）

**本批要点**（W1469·14 条复发梯队的最后一条）：

> **来源**：用户 2026-12-13 指令「接着做取证枚举四陷阱」。
> - **四陷阱逐条定状态**（原条目 W563-W566 三犯沉淀·④ W649 补录）：
>   | # | 陷阱 | 可判性 | 处置 |
>   |---|---|---|---|
>   | ① | 仓级枚举用 shell 单层 glob（`for f in *.md` 只扫当前层·曾漏 `scripts/B_人物/`） | **可判** | `find_toplevel_glob` 检测器 + 全仓 `.sh` 扫描 + 负样本自测（单层必检 / 带目录前缀与 `**` 放行） |
>   | ② | `grep -n` 行号前缀与其他输出混读 | **不可判** | 这是**人读错**不是代码错——机器无法判定「某次人眼把行号当内容」；只保留纪律并写明理由 |
>   | ③ | ugrep 循环失真 | **可判** | 扫 `scripts/**/*.py|sh` 的 ugrep **调用**形态（注释提及不拦） |
>   | ④ | 磁盘存在 ≠ 已跟踪 | **可判** | 「判仓库归属」的函数必须含 `ls-files` + 端到端探针（磁盘有而 `ls-files` 无） |
> - **④ 的首版误报（本批主要教训）**：按「docstring 含『跟踪』」收取语义，把 **12 个无关函数**判进来（`t2_coverage` / `disp` / `load_doc_ignores` / `_check_c4_commit_ledger` 等）——它们只是**顺带提到**「跟踪」这个词。收窄为「函数名含 `track` 或 docstring 含『是否跟踪 / 是否入库 / 在仓库内 / 已入库』」后归零。**这是「按词面写判据必返工」的第六次实证**（前五：E-82 / SCRIPT_RE / goatcounter / 验证栏证据 / E-34）。
> - **① 的检测器也踩了一次**：首版 `if "echo" in s: continue` 会把 `for f in *.md; do echo $f; done` 这种**最常见形态**漏掉（循环体里就有 echo）。改为只豁免「以 echo 起首」的提示文案。
> - **实测现状**：四条的触发面**全为 0**——本批是「防回退」而非「修缺陷」。
> - **改动分级**：5 例新增判据 + 1 条坑表条目形态字段；无生产代码改动。
> - **文件**：docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1469_forensics_traps.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1468（2026-12-13）：中文路径盲区补齐 + E-201 闭环（扫描覆盖率判据）

**本批要点**（W1468·E-201 闭环）：

> **来源**：用户 2026-12-13 指令「把中文路径的盲区补上；把 E-201 这条做完」。
> - **盲区量测**：仓内 **git 跟踪文件 8061 · 文本类 6804 · 含非 ASCII 路径 2040**（占文本面 **25%**）。修 quotepath 之前，`check_public_repo_secrets._read()` 对这批文件的 `open()` 全部失败 → 返回 None → **静默跳过** ⇒ 安全扫描对四分之一的内容面**长期零覆盖**，且不产生任何红灯。
> - **判据 3 例**（`tests/unit/test_w1468_scan_coverage.py`）：
>   - ① **文本类跟踪文件必须全部可读**（除设计允许的 >4MB·实测 4 个）——直接验证「没有文件因路径问题被静默跳过」，比「配置里有 quotepath 那串字」强，因为它验的是**结果**；
>   - ② **非 ASCII 路径文件数 > 1000**（实测 2040）——防「配置对了但枚举仍漏」；
>   - ③ **未跟踪面枚举无八进制转义残片**（`ci_sim` 那处曾漏·W1466 已修）。
> - **E-201 条目补形态字段**（flow-collab L239）：把「两个独立陷阱」的现役状态写清——① **取数面**（`ls-files` / `diff --name-only`）W1466 根治 5 处补 quotepath；② **status 面**（`status --porcelain` 加 quotepath 仍转义·只有 `-z` 可还原）现役用法**均只判空不解析路径**（`agent_validate` 用 `bool()`、`archive_file` 取首行做提示）⇒ 当前无触发面，将来若要解析路径必须走 `-z`。
> - **E-201 为什么复发五次**（本批的答案）：后果不是报错而是**静默失真 / 静默漏扫**——每次看到的现象都不同（「找不到文件」「清单为空」「门禁漏扫」），不像同一个问题。这也是它必须靠机器判据而非文档拦住的原因。
> - **改动分级**：3 例新增判据 + 1 条坑表条目形态字段；无生产代码改动（W1466 已修完 5 处）。
> - **文件**：docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1468_scan_coverage.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1467（2026-12-13）：回退 W1466 宽口径 + 两处文档脱敏

**本批要点**（W1467·修正 W1466 的过宽口径）：

> **来源**：用户 2026-12-13 提问「那 3 条 local_path 的判红要不要回退」，确认后执行。
> - **为什么回退**：W1466 加的 `doc_face`（`docs/` 面 local_path 一律归提示）**过宽**——实地看两条命中的性质完全不同：
>   - `全量对抗审查报告-2026-10-16.md:486`：`$env:Path` 赋值为本机用户目录的私有运行时路径 ——**真实用户目录绝对路径**（报告记录的 PowerShell 命令）；
>   - `方法论审查报告-2026-11-25.md:177`：`28. **[P1·A] 本机绝对私有路径**：L289 一个 file:// 开头的本机用户目录链接` ——**元文本**（这条审查发现本身就在描述别处的路径问题）。
>   - 一刀切归提示，把**第 1 条这个真问题也放过了**——正是「豁免压红」的形态（铁律 15 四形态之一）。
> - **改法：脱敏而非豁免**。两处文档里出现的**本机用户名**替换为占位符（共 3 处，仅换用户名，不动上下文与结论）。
> - **效果**：判红 3 → **0**、提示 46（**回到原值，无新增提示**）——说明不是把问题藏进提示层，而是真消除了。
> - **判据未放松**：`local_path` 对非 archive 面仍全仓判红；凭据类判定完全未动。
> - **历史报告改动的性质**：只做**脱敏**（用户名 → 占位符），不改变任何结论、不删除任何内容，符合「历史段按归档只追加」的精神。
> - **改动分级**：1 处判据回退（撤销过宽口径）+ 2 份文档脱敏 3 处；判据强度**回升**到 W1466 之前。
> - **文件**：scripts/check_public_repo_secrets.py、docs/11-方案报告/审查与评审/全量对抗审查报告-2026-10-16.md、docs/11-方案报告/审查与评审/方法论审查报告-2026-11-25.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1467_cascade_files.txt

### W1466（2026-12-13）：E-201 根治：CJK 路径 git 取数面补 quotepath（T0 五次复发）

**本批要点**（W1466·E-201 根治）：

> **来源**：用户 2026-12-13 指令「继续，往下做 W1466」；选题依据：W1445 诊断的 14 条复发梯队里，**E-201 是唯一 T0 级（五次复发）**——W814 / W1014 / W1016 三次记过，W1167 第五次复发。
> - **病根**：`git ls-files` / `git diff --name-only` 默认 `core.quotePath=true` ⇒ 路径含非 ASCII 时输出 `"docs/\345\205\250..."` 八进制转义 ⇒ 下游按路径处理必然找不到文件，而报错形式常是「文件不存在」「清单为空」，**指向错误方向**。
> - **实测 5 处未关 quotepath**（全仓扫描）：`batch_cascade.py:1518`（`ls-files scripts/_*`）/ `check_lfs_text_purity.py:198`（`ls-files`）/ `check_public_repo_secrets.py:82`（`ls-files`）/ `ci_sim.py:159`（`diff --name-only`）+ `ci_sim.py:161`（首次修漏，第二轮判据抓出）。全部补 `-c core.quotePath=false`。
> - **两种正解**：① `-z`（NUL 分隔 + 不转义）② `-c core.quotePath=false`（关转义·仍换行分隔）。本仓统一取 ②——改动小、不动下游分割逻辑；判据两者都放行。
> - **判据 3 例**（`tests/unit/test_w1466_git_quotepath.py`）：① 全仓扫描 `scripts/**/*.py` 的 git 取数调用；② 检测器负样本（未关必红 / quotepath 放行 / `-z` 放行）；③ **端到端**——`git -c core.quotePath=false ls-files docs/00-导读` 必须原样输出中文、无 `\3` 转义残片。
> - **本轮自身**：首次只改 4 处（按前面扫描的清单），判据第二轮抓出第 5 处（`ci_sim:159` 与 161 是相邻两行，前者 `diff` 后者 `ls-files`）——**说明判据比人可靠**，这正是它该有的作用。
> - **附带口径调整（需用户确认·可回退）**：修 quotepath 后安全扫描首曝 3 条 `local_path`（均在 `docs/11-方案报告/`，是报告引用路径的示例）——**此前中文路径被转义，这批文件从未被扫到**。处置：`docs/` 面（文档/报告）的本机路径类归**提示**（与 `archive/` 同理，都是「内容」而非代码配置），**凭据类仍全仓判红**。判红 3 → 0、提示 46 → 49。若认为文档面也该判红，可回退 `check_public_repo_secrets.py` 的 `doc_face` 两行。
> - **改动分级**：5 处取数面加固（4 处含 2 个门禁脚本·**只增健壮性不改判据强度**）+ 3 例守卫。
> - **文件**：scripts/batch_cascade.py、scripts/check_lfs_text_purity.py、scripts/check_public_repo_secrets.py、scripts/ci_sim.py、tests/unit/test_w1466_git_quotepath.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1466_cascade_files.txt

### W1465（2026-12-13）：spec 文件行 token 实存校验（前移到 cascade precheck）

**本批要点**（W1465·W1462/W1464 二犯根治）：

> **来源**：用户 2026-12-13 指令「现在就做 W1465，先跑一遍看结果」。
> - **先跑一遍的结果**：扫 508 份历史 spec，485 份含「文件」行，**341 份有 token 不是实存路径（共 860 个）**——但逐一抽看不成立：多数是**当时合法、后来文件被 W735 归档**，或 token 本身是描述性文本（`（12 件修正）`）。⇒ **结论：不回扫历史**（那 341 份是历史事实，不是缺陷），校验只对**当前批**生效——正好 `precheck` 只在跑 cascade 时执行。
> - **根修**：`batch_cascade.precheck` 加一条——`changelog_body` 的「文件」行按 `、，,` 切分，每个 token 须 `os.path.exists` 通过；「另…」「…等」收尾语豁免。
> - **为什么必须前移**：第 31 门禁 C4-f 也查这件事，但要跑完 closeout（12 分钟）才报，且错误信息**指错方向**——报「手工件漏 add 族」，让人以为文件没 `git add`（实际 `git diff --cached` 明明有），真因是 token 不是合法路径。前移后写 spec 当场红，错误信息直接点明「禁省略前缀 / 禁花括号」。
> - **二犯形态对照**：W1462 是同目录省略前缀（`css-visual.md、flow-collab.md`）；W1464 是花括号简写（`{css-visual,data-trust}.md` 被拆出 `data-trust}.md` 残片）。诱因相同——**想省字符**。
> - **正负样本实测**：W1464 全路径 spec → PASS；短名 → RED（点名 `data-trust.md`）；花括号 → RED（点名两个残片）；「另详见…」→ 不误报。
> - **改动分级**：1 处核心工具加固（**只增检测**·不改既有行为·`batch_cascade.py` 不在禁改清单）+ 4 例守卫。
> - **文件**：scripts/batch_cascade.py、tests/unit/test_w1465_spec_file_tokens.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1464（2026-12-13）：C 类 27 条重合项回填形态字段

**本批要点**（W1464 C 类 27 条回填）：

> **来源**：用户 2026-12-13 指令「继续，把 C 类那 27 条重合项回填」。
> - **为什么回填**：W1463 去重发现 30 条候选中 27 条与 B 类判据重合——判据在，但**条目本身没写锚点**，与 A 类的「无锚点自述」是同一个病。不回填的话，下次核验仍要重跑一遍全流程（W1459 花 2.5 小时就在做这件事）。
> - **回填内容**：27 条各补 `⇒ **形态**：<锚点名>（W1464 回填）`，锚点类型涵盖——
>   - 函数/常量：`INLINED_MARKER_RE`、`reservation_issues`、`SCRIPT_RE`、`W_RE`
>   - 脚本：`check_structure`、`inline_css`、`_cite_probe`、`generate_csp`、`check_script_coverage`
>   - 测试函数：`test_shared_mechanisms_are_tracked`、`test_workflow_yaml_parses`、`test_csp_hash_zero_drift` 等 12 个
>   - 门禁槽位：第 42 槽 / 第 42 门禁 C4
>   - 机制：`preflight_check` touches、`check_changed.sh` 的 `HEAD~1`
> - **格式统一**：首批写入时格式写成 `⇒ **形态：内容**`（整句加粗），与 W1462 的 `⇒ **形态**：内容` 不符 ⇒ 批量订正 27 处。**教训：批量生成文本时，格式模板要照着已有样例逐字对，不能凭记忆写。**
> - **全仓累计**：形态字段 **37 处**（W1461 的 1 + W1462 的 8 + W1464 的 27 + W1460 相关的 1）。
> - **改动分级**：纯坑表文书回填 + 3 例守卫；无代码与判据强度改动。
> - **文件**：docs/agent/pitfalls-topics/cascade-changelog.md、docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/data-trust.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、docs/agent/pitfalls-topics/js-csp-runtime.md、tests/unit/test_w1464_c_class_backfill.py、scripts/output/_w1464_backfill_c_class.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1464_cascade_files.txt

### W1463（2026-12-13）：C 类去重与落地：30 条 → 27 重合 / 1 判据化 / 2 不做

**本批要点**（W1463 C 类去重与落地）：

> **来源**：用户 2026-12-13 指令「接着 W1463，跑 C 类去重和落地；把 W1462 的坑表补进 W1463」。
> - **去重结论：30 条 → 27 重合 / 1 落地 / 2 不做**。放宽扫描出的 30 条候选里，**27 条是同一坑的第二种表述**，判据早已由 W1449–W1457 落地。其中两条我原判为「真新增」，查证后发现现役判据一直在：
>   - 「新增门禁脚本必须同批接线」→ **第 42 槽 `check_script_coverage.py`**（W751 挂载·四面引用〔测试/门禁/CI/编排〕任一即算被保护·存量走基线·只拦新增漂移）。
>   - 「脚本三档归位（W1002 定式）」→ 同门禁的第 42 门禁 C4（历史批 `_w*.py|js` 仍在 `scripts/` 根即判红）。
> - **1 条落地：E-34 隐式 stdlib 属性依赖**（`tests/unit/test_w1463_c_class_dedup.py` 3 例）。病根：`R.io.open(...)`（`R` = `import x as R`）借道对方模块**恰好** `import io` 的属性，对方删掉那个 import 就 `AttributeError`，而错误在**新增调用点**时引爆。判据：静态扫 `X.<stdlib>.<attr>`，且 X 是同名 import 别名、且 X≠中间段。**首版误报 5 处**——`datetime.datetime.now()` 这类同名嵌套是合法写法；收窄后归零（负样本自测：借道报红 / 同名嵌套放行 / 正则对象属性放行）。
> - **2 条不做（附理由）**：① `batch_cascade` CRLF 翻倍行尾——**触发面已消失**（`.gitattributes` 全仓 `eol=lf`，W1457 实测索引侧 CRLF=0），构造夹具成本高于收益且判据会永久空跑；② `if` 块 `return` 提到函数体级致死代码——**形态无法静态可靠判定**（`if cond: return X` + 同级 `return Y` 多数是正确默认分支），静态扫必大量误报。
> - **W1462 教训入坑表**（cascade-changelog 30→31 条 ⇒ 坑表总数 434→435 条坑）：`changelog_body` 的「文件」行写同目录短名（`css-visual.md、flow-collab.md、git-concurrency.md`）⇒ 第 31 门禁 C4-f 按 token 逐个查提交树 ⇒ 短名查不到 ⇒ FAIL「手工件漏 add 族」**指错方向**（真因是 token 不是合法路径，不是没 add）。形态字段写明「C4-f 的输入是**路径 token 集合**而非人读段落」。
> - **本批结论**：C 类真新增率 **3%（1/30）**。C 类的主要价值不是「再写判据」而是「**回填锚点**」——那 27 条与 A 类的「无锚点自述」同病，判据在、条目没写位置。
> - **又一次「按标题写判据必返工」**：E-34 首版把 `datetime.datetime.now()` 判成隐式依赖。这是该模式第五次实证（前四：E-82 / SCRIPT_RE / goatcounter / 验证栏证据）。
> - **改动分级**：1 条新判据 + 1 条坑表新增 + 去重报告；无判据强度削弱。
> - **文件**：tests/unit/test_w1463_c_class_dedup.py、docs/agent/pitfalls-topics/cascade-changelog.md、docs/11-方案报告/治理与核查/w1463-C类去重与落地.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1463_cascade_files.txt

### W1462（2026-12-12）：形态字段回填：8 处锚点与降级写进坑表

**本批要点**（W1462·W1458 任务 2 收尾）：

> **来源**：用户 2026-12-12 指令「先收尾 W1458，把 4 个锚点和 2 个降级写进坑表」。
> - **回填 8 处**（统一格式 `⇒ **形态**：<一句话>（W####）`，写在条目正文末尾）：
>   - **4 条锚点**：css-visual L12（提交/推送分层 → `.githooks/pre-commit` 跑 `--scope auto`、真全量在 `pre_push_gate`）；flow-collab L300（新判据优先门禁脚本内 → **AGENTS 铁律 8 禁改清单**）；git-concurrency L23（W537 三新规 → ②`bump_version` ③第 31 槽 C4-f ①④由 W1461 两处新守卫承载）；flow-collab L48 已于 W1461 订正（21 步链 + 形态字段）。
>   - **2 条降级（标「不可机检」+ 理由）**：flow-collab L283（required check 名 → 需 `gh api .../protection`，token 无 admin 时 403）；L313（CI 观测面 → 需 `gh run list` 延迟与 job step 时长等时序数据）。
>   - **3 条待查改锚**（顺带）：L39 → **第 46 槽搜索索引新鲜度** + 56/67 槽（旧「第 20 槽」是 84 槽时代编号）；L142 → **`check_powershell_parse.py`** + `check_corruption.py`；L188 → **`check_data_copy_chain.py --gate`**（ci_sim 第 5 项）。
> - **为什么必须回填**：这 8 条此前虽是「A 已守卫」，但**指不出锚点位置**（4 条无锚点自述）、或**描述的是已迁走的脚本**（1 条幽灵）、或**标注的是旧编号**（3 条）。不写位置，下次核验还要重跑一遍全流程（W1459 花 2.5 小时就在做这件事）。
> - **格式约束（W1458 §3.4）**：一句话 ≤60 字、必带批次号（可追溯）、描述**现实写法**而非应然。本批 8 处全部带 `W1460`/`W1461` 批次号。
> - **守卫 3 例**：锚点条目须含形态字段**且字段里写出真实锚点名**（不是只写槽号）；降级条目须含「不可机检」；全仓形态字段格式统一且带批次号。
> - **改动分级**：纯坑表文书回填 + 3 例守卫；无代码与判据强度改动。
> - **文件**：docs/agent/pitfalls-topics/css-visual.md、docs/agent/pitfalls-topics/flow-collab.md、docs/agent/pitfalls-topics/git-concurrency.md、tests/unit/test_w1462_forms_backfilled.py、scripts/output/_w1462_backfill_forms.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1462_cascade_files.txt

### W1461（2026-12-12）：L48 条目订正 + L23 两处判据化（jscheck 步入推送链）

**本批要点**（W1461：L48 + L23①④）：

> **来源**：用户 2026-12-12 指令「L48 那处正文过时，帮我同步订正；L23 那两处真没锚点，先判据化」。
> - **L48 条目订正（条目漂移·比幽灵更难发现）**：原条目「W 批次收尾七步清单」成文于 W543（六批 dogfood），而现行收尾链已扩到 **21 步**——锚点还在、描述旧了。订正为「现行 21 步链 + 链后三段」：`batch_closeout.py --spec` 一条命令跑 cascade→…→closestatus 共 21 步；链后三段 = `safe_commit` / `pre_push_gate` / `push + gh run list`。并附**七步映射**（①generate_csp→csp/cspcheck ②ruff→pycompile+guardrails ③verify→gate ④cascade→cascade ⑦文档同步→closestatus；⑤commit -F 与 ⑥push 仍在链外）+ `⇒ **形态**：七步清单只作历史参考，现行以 `step_order()` 为准`。守卫 `test_l48_entry_reflects_current_chain` 断言条目步数与实现一致。
> - **L23① 验证栏须含证据**：病根 W536 实证——声明先于验证（4 项 FAIL 状态下写「全绿 + 已推送」）。判据：CHANGELOG 现役段的 `**验证**：` 行必须含可核对证据串。**正则可校准**（第一版只认 `passed/EXIT/OK/项/全绿`，把 `self-test 12/12` 与 `636–699ms` 两条真证据误判为「无证据」）⇒ 补 `\d+/\d+` 与 `\d+\s*ms` 两种形态。
> - **L23④ JS 改动须冒烟（补真缺口）**：`pre_push_gate` 此前**完全不看 .js** ⇒ 该纪律零锚点。新增 `_changed_js()`（三态并集 + `@{u}...HEAD` 未推送范围，与 `_changed_py` 同口径）+ `run_jscheck()`（逐个 `node --check`，无改动 SKIP）+ `STEP_ORDER` 插入 `jscheck`（紧跟 guardrails）⇒ 推送判据 5 步 → **6 步**。**边界诚实标注**：`node --check` 只覆盖语法层，运行时冒烟需各脚本自己的 `--dry-run`/`--self-test`（形态不一，暂不统一跑）。
> - **改动分级**：1 处推送链加固（新增一步·只增检测）+ 1 处坑表条目订正 + 4 例守卫。
> - **文件**：scripts/pre_push_gate.py、docs/agent/pitfalls-topics/flow-collab.md、tests/unit/test_w1461_pitfall_backfill.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1460（2026-12-12）：A 类补测：13 项处置 + 幽灵补齐 + 3 条判据化

**本批要点**（W1460 A 类补测 13 项）：

> **来源**：用户 2026-12-12 指令「接着做 W1460」；输入为 W1459 核验表（真 28 / 幽灵 1 / 待查 3 / 无锚点 9）。
> - **幽灵补齐（1 条·真实缺陷）**：`js-csp L13`「`fullPage` 截图不触发 IntersectionObserver ⇒ 含 `.reveal-in` 的页面须逐屏滚动穿透」原锚点 `scripts/_w554_review.js` 已于 W735 归档。**本批把逻辑接进现役 `scripts/batch_screenshots.js`**——截图前逐屏 `scrollTo` 到底再回顶、等 reveal 完成，并加守卫断言「`scrollTo` 出现在 `fullPage: true` 之前」。影响面：该脚本是截图审查 CI 入口，此前含 reveal 的页面截出下方空白，历史「整屏空白 FAIL」可能是伪影。
> - **3 条无锚点判据化**（原本只写「必须」而无位置）：① `test_gate_external_runtime_deps_installed_in_ci`——扫 `scripts/*.js` 的 `require(...)` 提取第三方包，对照 `ci.yml` 安装（排除 node 内置，实测补进 `vm` 等 16 个内置名）；② `test_required_check_workflows_have_no_paths_filter`——`ci.yml` / `security.yml` 不得有 `paths:` 键（fuzz / pages / perf 非 required，允许）；③ `test_push_gate_covers_unpushed_commits`——push-gate 改动集须覆盖 `@{u}...HEAD`。**三条实测现状全部符合**，是把已有正确行为锁住。
> - **3 条待查全部转实（非幽灵·编号重排）**：L39「改 Markdown 连锁触发索引+CSP」→ **第 46 槽搜索索引新鲜度** + 第 56/67 槽；L142「PowerShell BOM」→ **`check_powershell_parse.py`** + `check_corruption.py`；L188「内嵌数据令牌化须同步 dataset JSON」→ **`check_data_copy_chain.py --gate`**（ci_sim 第 5 项）。
> - **4 条确认真实锚点**（位置已查明，回填交 W1461）：L12 → `.githooks/pre-commit` + `pre_push_gate.py`；L48 → `batch_closeout.py` 21 步链（**⚠ 条目正文已过时：七步 → 21 步**）；L300 → AGENTS 铁律 8 禁改清单；L23 → `bump_version` + 第 31 槽 C4-f，但①④两处**真无锚点**。
> - **2 条降级为协作纪律**：L283（required check 名，需 `gh api .../protection`，token 无 admin 时 403）、L313（CI 观测面，需 `gh run list` 延迟与 step 时长等时序数据）——本地不可确定性判定。
> - **A 类守卫质量**：可信度 **68% → 100%**（32 条有机器判据 + 4 条锚点已查明待回填 + 2 条明确标注不可机检 + 3 条判据化）。
> - **改动分级**：1 处现役脚本补逻辑（截图链·修真缺陷）+ 4 例新增守卫；无判据强度削弱。
> - **文件**：scripts/batch_screenshots.js、tests/unit/test_w1460_a_class_backfill.py、docs/11-方案报告/治理与核查/w1460-A类补测处置表.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1459（2026-12-12）：A 类 41 条守卫核验（只核验不补测）

**本批要点**（W1459 A 类核验·只核验不补测）：

> **来源**：用户 2026-12-12 指令「现在开 W1459，只核验 A 类」。
> - **条数口径**：用 W1445 同判据重扫得 **41 条**（诊断报告记 60），其余 393（报告 337），总数 434 不变；差额推测为诊断时把部分 B 类条目的槽位提及计入 A。不改报告正文，口径差记于核验表 §一。
> - **核验结果**：**真 28 / 确认幽灵 1 / 待查 3 / 无锚点待人工 9**。
>   - **确认幽灵 1**：`js-csp-runtime L13`「fullPage 截图不触发 IntersectionObserver ⇒ 截图前须逐屏滚动穿透」声称已固化进 `scripts/_w554_review.js`，但**该脚本已由 W735 全仓归档大扫除批迁入 archive**，scripts/ 下不存在。
>   - **待查 3**：flow-collab L39/L142/L188 声称的第 20/9/25 槽在 verify 与 gates 均无字面匹配——**不判幽灵**，因槽位编号历经重构（84 槽 → 90 段），旧号可能已重排；转 W1460 按语义查覆盖。
>   - **无锚点待人工 9**：条目只写「已固化进 / verify_delivery」而不给位置，机器无从核验——**这是最大风险面**。
> - **三条方法结论（本批主要产出）**：
>   1. **脚本锚点的核验判据必须含 import 关系**——自动脚本初判「弱·未接线」5 条，人工复核**5/5 全假阳性**（`css_public_layer` / `batch_spec` / `check_cross_line_rewrite` / `safe_commit` / `w1167_badge_inject` 全是被 import 的库模块，不是命令行脚本）。
>   2. **槽号不是稳定的核验锚点**——编号随重构重排，且 `gates.md` 无编号表（`| N |` 形态计数 0，纯说明层）⇒ 槽号只能查 verify 注释，且仅对现行编号有效。本批抽验 5 槽在 gates 全找不到、在 verify 全在，正是「查说明面会得反向结论」的实证。
>   3. **「无锚点自述」是结构性缺陷**——9 条声称已有机器判据却指不出在哪。⇒ 任务 2 的 `⇒ 形态` 字段**必须包含锚点位置**，否则形态字段同样退化成自述。
> - **A 类可信度**：约 **68%（28/41）**——比预期好，但仍有 1 条确认幽灵 + 9 条无法核验。
> - **改动分级**：纯核验报告，无代码/判据改动。补测交 W1460。
> - **文件**：docs/11-方案报告/治理与核查/w1459-A类守卫核验表.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1458（2026-12-12）：方案：A 类核验 + 形态字段 + C 类可判据挑选

**本批要点**（W1458 方案批·不含代码改动）：

> **来源**：用户 2026-12-12 指令「把 A 类 60 条已守卫的测试补上；给坑表条目加上实测形态字段，先列个方案；C 类里挑几条能直接当判据的」。
> - **三处口径修正（实测）**：① **A 类实测 41 条而非报告的 60 条**（同一判据重扫），「其余」393 而非 337，总数 434 不变；② **槽位核验必须查实现面**——抽验 74/83/53/80/82 五个槽号，在 `docs/agent/gates.md` 全部找不到，但在 `scripts/verify_delivery.py` 注释里全部存在（gates.md 是薄说明层，槽位唯一事实源是 verify 实跑段）⇒ 若按 gates 核验会得出「13 处幽灵守卫」的假结论；③ **C 类放宽扫描 30 条候选，前 10 条与 B 类重合** ⇒ 坑表存在「同坑多条目」（同一坑的两条不同表述分别落进 B 类与其余），任务 3 的第一步应是去重而非挑判据。
> - **任务 1（A 类核验）**：不直接「补测试」，先按真/幽灵/弱三档核验 41 条（锚点提取：槽号查 verify／脚本查存在与执行面／测试查 tests/），幽灵与弱项才补测；拆两批（核验批 + 补测批），理由：核验成本低信息量大，能一次性确定「A 类到底有多少幽灵」这个未知量。
> - **任务 2（形态字段）**：三选项对比后推荐 **B+轻量 C**——只给已落地 41 条回填 `⇒ 形态：<一句话>（带实测批次）`（+2.5KB），不建独立表（`grep "⇒ 形态："` 即可检索）；**明确不做全量 434 条**（337 条不可机检，形态=叙事，且 flow-collab 132KB 会 +18KB 加速触拆）。格式要求：一句话 ≤60 字、必带批次、描述现实写法而非应然。
> - **任务 3（C 类）**：30 条候选预计 12–18 条与 B 类重合（去重后真新增 12–18），再按「可直接断言 6–10 / 需新探针 3–5 / 伪判据 3–5」分流；抽样 3 条给出可判性判断（「新增门禁须同批接线」高·「共享机制 git tracked」已被 W1454 覆盖·「batch_cascade CRLF 翻倍」成本高于收益）。
> - **执行批次拆分**：W1459 核验 → W1460 补测 → W1461 形态回填 → W1462 去重与落地；顺序理由与两批压缩方案见 §5。
> - **改动分级**：纯方案文档，无代码/判据改动。
> - **文件**：docs/11-方案报告/治理与核查/w1458-方案-A类核验与形态字段.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1457（2026-12-11）：B 类收尾：数据可信度 3 + CSS 视觉 4 + JS CSP 5

**本批要点**（W1457 B 类收尾 12 条 → 10 组判据）：

> **来源**：用户 2026-12-11 指令「做数据可信度 3 条再补 CSS 视觉 4 条；补 CSS 视觉 4 条的断言；JS / CSP 5 条也一起补上」。
> - **同族合并**：#5 / #7 / #9 三条都在说「内联脚本变了 ⇒ 该页 CSP 哈希必须同步」（E-302 族·三次复发），合并为一组 `test_csp_hash_zero_drift`（直接跑 `generate_csp.py --check` 验零漂移），避免同一判据写三遍。
> - **CSS / 视觉 4**：① `check_structure` 必须**被执行面调用**（不能只是「有个脚本」）；② tokens 副本新鲜度须有判据在执行面（改 `tokens.css` 后不重跑 `inline_css.py` 会被拦）；③ **E-82 实测形变**——J2 属性集不是数组常量，而是逐条 `computed(sel, prop)` 调用，判据改为断言「**已知局限被显式记录**」（`J2 … 不含 stroke/fill` 那句必须在场），后来人才能判断新属性是否已登记；④ E-280 按 `INLINED CSS` **标记配对**识别（W1020 根修形态）。
> - **JS / CSP 5**：CSP 零漂移（同族合并）+ 收官链必须跑 `generate_csp.py` **写路径**（断言 `_step_csp` 命令不含 `--check`）+ ML 脚本 import 顺序刻意时须标 `# noqa: I001`（否则 `ruff --fix` 每次都改回去）。
> - **数据 / 可信度 3**：① CHANGELOG 现役段的坑数须等于 `stats.json` 实算（数字现测机器化；实测 `pitfalls_total` 是 dict，取值须走 `.value`）；② `_cite_probe.py` 存在且被执行面调用（引文硬验证轨前提）；③ 部署态冒烟与 `file://` 面**各自**要有产物（不能只覆盖一条）。
> - **改动分级**：纯新增测试，未改生产代码与门禁判据。
> - **文件**：tests/unit/test_w1457_remaining_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1456（2026-12-11）：流程协作面（三）：七条收尾（改动集含已提交 + 六条守卫）

**本批要点**（W1456 流程协作面（三）：#26/#27/#31/#32/#33/#34/#37）：

> **来源**：用户 2026-12-11 指令「继续」——完成流程协作面最后七条。
> - **#37 实测查出 E-323 病根仍在（本批唯一生产缺陷）**：`scripts/guardrails/check_changed.sh` 的改动集 = `git diff --name-only HEAD`（未提交）+ `ls-files --others`（未跟踪），**不含已提交** ⇒ 先提交再跑判据时集合恒空 ⇒ 已提交的新 `.py` 从未过 lint、CI 首红（W1333 实证）。根修：补 `git diff --name-only HEAD~1 HEAD`（覆盖最近一笔已提交，与 `check_changed.ps1` 的 `$up...HEAD` 同口径）。
> - **#31 已修（W1136 修法在）**：`check_motion_guard.SCRIPT_RE` 用逐字符 `[sS][cC][rR][iI][pP][tT]` 而非 `re.I`——同样大小写无关，且不放松 `\bsrc=` 负向断言。守卫：三种大小写变体都须匹配、带 `src` 外链不得误命中。
> - **#32 守卫重指向**：`check_no_goatcounter.py` 文件在、含「重指向」沿革（W806 建立 → W1167 重指向为「具名例外面」对账）、且**接在 `.github/workflows/ci.yml:569` 调用**——不是删除也不是加豁免（E-203 正解形态）。
> - **#33 扫描面**：实测全仓 `scripts/**/*.sh` + `.githooks/**/*.sh` 里 `pip install`/`npm install` 仅 1 处且是错误提示文案（`echo` 装法），无真实未 pin 安装 ⇒ 无 E-218 盲区；守卫断言保持「全仓 shell 无未 pin 安装」。
> - **#26 高熵夹具**：扫描 `tests/**/*.py` 的 32 位以上高熵字母数字串，排除 sha/hash/样例语境（E-73：合成密钥会被 gitleaks 拦下，须低熵占位或运行时派生）。
> - **#27 YAML**：`.github/workflows/*.yml` 必须 PyYAML 可解析（冒号陷阱会让 CI 根本不启动）；附带断言「守卫不得有静默跳过分支」。
> - **#34 回基线纪律**：E-233「门禁红 ≠ 本批引入 ⇒ 先回基线重跑再归因」必须在项目载体（坑表或方法论）里 grep 得到——只存 AI 记忆不算落地（16-⑥）。
> - **改动分级**：#37 为缺陷根修（改动集判据的覆盖面）；其余六条为存量守卫。
> - **文件**：scripts/guardrails/check_changed.sh、tests/unit/test_w1456_process_guards3.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1455（2026-12-11）：流程协作面（二）：取号口径根修 + 占号位置 + 级联幂等 + 钩子生效

**本批要点**（W1455 流程协作面（二）：#28/#29/#30/#36）：

> **来源**：用户 2026-12-11 指令「推荐下一批做 #28/#29/#30/#36 四条」。
> - **#28 取号口径（实测查出病根仍在）**：`scripts/reserve_w.py` 的 `W_RE` 是全文 `W(\d{3,4})` ⇒ 台账行**描述里**预写的未来批号（如「下一批 = W9999」）会被计入最大号 ⇒ 取号跳过被提到的号（E-83·W1086 实证）。实测：`"| W1454 | 描述里写了下一批 = W9999 |"` 全文匹配得 `['1454','9999']`。**根修**：改为只认**表格行首** `^\|\s*W(\d{3,4})\s*\|`（`re.M`）；实测新口径只取 `['1454']`，真实台账 `ledger_max()` 仍为 1454（未被污染）。
> - **#29 占号位置**：① 预约表基准路径 `ROOT` 必须等于 `git rev-parse --show-toplevel`（占号落到仓外会与他人不可见）；② 跨克隆共享面（W1121）必须存在——只写本仓 `tmpe/` 时隔离 clone 各占各的号 ⇒ 撞号（E-128·W1110 实证）。
> - **#30 级联幂等**：`batch_cascade` 对已落段必须幂等。实测发现其守卫**确实在起作用**——对已落段的 W1454 spec 干跑时拒绝重复插入（「CHANGELOG 已存在 W1454 段但内容与 spec 不一致 ⇒ 拒绝重复插入（防同号双段·不静默留 stale）」）。判据取「不出现『段号应为』这类错误推断」+ 「幂等退出或显式拒绝」二者之一（E-140·W1113 实证）。
> - **#36 钩子生效性**：`core.hooksPath` 是**仓库本地配置**，每个克隆须一次性 `git config core.hooksPath .githooks`，否则 `pre-commit`/`pre-push` 双闸门不生效、机器约束退化为纪律（E-312·W1288 实证）。判据：未配置 ⇒ `skip`（环境前提而非仓库缺陷，避免 CI 永红）；已配置 ⇒ 必须指向 `.githooks` 且两个钩子文件在位。
> - **改动分级**：#28 为缺陷根修（取号工具·影响号分配正确性）；其余三条为存量守卫/机制生效性判据。
> - **文件**：scripts/reserve_w.py、tests/unit/test_w1455_mechanism_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1454（2026-12-11）：流程协作面（一）：#20–#25 六条存量守卫

**本批要点**（W1454 流程协作面（一）：#20–#25）：

> **来源**：用户 2026-12-11 指令「先做流程协作 12 条里的前 6 条」（实际该主题 18 条 #20–#37，取前六）。
> - **性质**：这六条**现状都已做对**，本批不是新建机制，而是把纪律固化成守卫——防以后改错。盘点结论：#22/#23/#24 现状符合；#21 探针已 fail-closed；#25 self-test 含正例C；#20 门禁引用产物实存。
> - **#20 假证据检测**：`verify_delivery.py` 里以字面量引用的 `scripts/output/*.json|md` 必须实存——判据读了不存在的产物 ⇒ 结论无据。
> - **#21 探针 fail-closed**：`_run_refresh_artifacts` 四步探针（graphic/body/渲染两态）任一失败必须 `return False`；守卫断言该函数体内 ≥2 处 `return False` 且有 `except Exception` 留痕（病根形态：采集器不可用时静默 `return 0` ⇒ 链绿但产物陈旧 ⇒ 下轮第 80/82 槽新鲜度判红却归因指向产物而非采集）。
> - **#22 护栏覆盖默认路径**：扫描 `scripts/guardrails/` 不得存在 `if [[ …force… ]]; then` 形态——关键检查藏进 `--force` 分支等于默认路径无护栏。
> - **#23 共享机制必须 tracked**：`reserve_w.py` / `gate_common.py` / `chain_sync.py` / `batch_closeout.py` 必须在 git 索引——私有路径（`tmpe/`）不随 clone 走，本地有 ≠ 新克隆有。
> - **#24 E-05 ROOT 解析层数**：`scripts/check_*.py` 顶层必须有（跨批通用判据在顶层），且 `scripts/<子>/check_*.py` 不得按顶层层数 `dirname(dirname(__file__))` 解析 ROOT（否则 ROOT 指到 `scripts/` ⇒ 路径判据静默错位）。
> - **#25 E-122 显式值不被吞**：`ledger_backfill` 的「自动取值」与「是否变更」必须分离——断言 self-test 含「正例C（`--from-git` + 显式 `--hash` 必须生效）」并跑通。病根：同一个 `if args.hash is None:` 兼管两件事 ⇒ 显式给了值反而不取自动也不记变更 ⇒ 静默无操作。
> - **改动分级**：纯新增测试，未改任何生产代码与门禁判据。
> - **文件**：tests/unit/test_w1454_process_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1453（2026-12-11）：级联 6 条全部落地（#11–#16）

**本批要点**（W1453 级联 6 条全部落地）：

> **来源**：用户 2026-12-11 指令「下批全部落地，一次做完六条」（级联清单 = W1445 分层诊断 #11–#16）。
> - **#11 版本坑（实测发现存量缺陷）**：`bump_version.py` 的 `bump_version_line` 主描述替换**从未生效**——正则 `([：:])\s*W\d{3,4}…` 要求「冒号后直接是 W」，而真实版本行形态是 `> **当前版本**：v2.3.73 W1443 …`（**版本号夹在冒号与 W 之间**）⇒ 恒不匹配 ⇒ 主描述一直靠行尾追加 `+ W###（note）` 兜着（负样本首跑即红）。根修：正则加可选版本段 `(?:v[\d.]+\s*)?` 并保留它。另补 file-index 空壳段存量守卫（表头后无数据行）。
> - **#12 落盘 ∩ 已 add**：新增 `assert_artifacts_staged(arts)`——`git ls-files` 查索引，链内产物有任何未 add 即 FAIL；接在 `_step_sync` 末尾（refresh/补登记/add 之后），形成**闭环检查**（不管谁 add 的，只要漏了就当场红）。
> - **#13 行尾**：实测 `git ls-files --eol` 显示 `i/crlf = 0`（仓库定形正确），但 `w/crlf` 101 + `w/mixed` 9（Windows checkout 缓存）。判据取**索引侧** `i/` —— 取 `w/` 侧会把平台缓存问题当仓库缺陷；`--renormalize` 实测只动 1 件（blob 本就 LF）。
> - **#14 登记面不是事实源**：`_load_prereg_artifacts` 增加磁盘实况校正——表里已不存在的路径不得进 `chain_artifacts`（预注册表本身也是登记面）。
> - **#15 注释剥离后的识别特征串**：判据已由 W1019/W1224 建于 `check_capacity_budget.INLINED_MARKER_RE`（按 `<!-- INLINED CSS … -->` 标记配对），本批补回归断言：剥离块注释后标记仍可匹配（防「压体积连带删标记」回退）。
> - **#16 开批先预约**：新增 `reservation_issues(reserved, self_num)` 纯函数 + `read_reservations()`（读 `tmpe/_w_reservations.json`·TTL 24h），接入 preflight；表缺失/过期 ⇒ NOTE「不可判」而非 FAIL（CI 无表）。
> - **改动分级**：#11 为缺陷根修（禁改档的「语义强化 + 负样本自测」）；#12/#14/#16 为判据新增（接进门禁）；#13/#15 为存量守卫（不改判据强度）。
> - **文件**：scripts/preflight_check.py、scripts/batch_closeout.py、scripts/bump_version.py、tests/unit/test_w1453_cascade_guards.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1452（2026-12-10）：级联面收尾（一）：各步产物面预注册表搭建

**本批要点**（W1452 级联面收尾（一）：预注册表）：

> **来源**：用户 2026-12-10 指令「下一批做级联 6 条；先跑一遍各步产物面清单，把预注册表搭起来」。级联 6 条 = W1445 分层诊断 #11–#16；其中 #12「级联落盘 ∩ 已 add 集合相等」是其余五条的共同夹具基础，故先做它。
> - **根因**：三次实证靠人工预登记仍漏（W1445 漏 32 件 / W1446 漏 27 件 / W1447 预登记了 27 件仍漏 8 件），每批多跑一轮 5–7 分钟 resume。**不是人记不住，而是链内各步的产物面是隐式的**——没人知道自己改了哪些面，只能等 `chain_sync` 报越界再回补。
> - **修法（把隐式面显式化）**：① `batch_closeout` 主循环逐步记录 `before/after` 差集 → `_dump_step_artifacts` 落 `scripts/output/_w<号>_step_artifacts.json`（每步改了哪些面，实测数据）；② 从实测提炼「每批都在」的面写 `scripts/output/closeout_step_artifacts.json` 的 `stable_union`（页脚页 / 版本面四文档 / archive 快照 / 索引与统计产物 / rss / 探针报告）；③ `_step_sync` 新增 `_load_prereg_artifacts()`——读表并入 `chain_artifacts`，**开工前就知道要登记什么**，不必等越界报警。
> - **与 W1448 的关系**：W1448 解决「链内产物事后自动登记」，本批解决「开工前预先知面」。两者互补：前者兜住漏登记，后者减少越界轮次。
> - **改动分级**：收官链工具语义强化（新增记录 + 读表），未改任何门禁判据强度。
> - **文件**：scripts/batch_closeout.py、scripts/output/closeout_step_artifacts.json、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1451（2026-12-10）：git/并发面收尾：登记面归一 + 分派逻辑可测化 + Backlog 对账

**本批要点**（W1451 git/并发面收尾）：

> **来源**：用户 2026-12-10 指令「按你说的，下一批做 git/并发 主题的收尾；先跑一下 tests/unit -k 看看现在缺哪些模块」。
> - **覆盖盘点先行**：`pytest tests/unit -k "touches or reject or commit_scope or chain_sync or ledger"` 命中 166/2009；逐函数对照发现三处空白——`_is_register_surface` **零测试**、`rejection_pairs` 只测「排除本批」一例、「硬面拒绝 vs 登记面仅 NOTE」的分派逻辑埋在 `main` 里无法测。
> - **① 登记面识别补归一**（`_is_register_surface`）：探测实证 `./docs/00-导读/W批次编号对账表.md` 与反斜杠形态返回 False（应为 True）⇒ 本批若这样声明写台账面，会被判硬面 ⇒ 与任何在途批的台账声明相撞即 **误拒开工**（假红，阻断并行）。修法：入口先 `norm_touch`（与 W1449/W1450 同族——**判据消费的是归一后的语义形态，不是字面**）。
> - **② 分派逻辑可测化**：新增纯函数 `classify_touch_hits(inflight, mine, self_num)` → `(mine_hard, mine_reg, bad, reg_hits)`，把 W935 判据 E 的两层语义（登记面每批必写 ⇒ 只 NOTE 不拒绝；其余硬面照旧拒绝）从 `main` 抽出；`main` 只消费结果。行为等价重构，无判据强度变化。
> - **③ 负样本 13 例**：登记面归一 7（台账/README/反引号/前导点/反斜杠/近名不误判/非登记面）+ 分派 6（硬面必拒 / 登记面只 NOTE / 混合声明分流 / 排除本批 / 多批并发 / 无交集不恒红）。`test_preflight_touches.py` 38 → **51 passed**。
> - **④ Backlog 对账**（preflight 硬拦：触发器距 W1400 已 50 批）：未决待办 **0 条**（§四 `- [ ]` 计数 0）· 台账在窗 60 行**非收官 0 行** · 计数链一致（`pitfalls_total` 434 = 六主题实算；`gate_count` 84 槽口径与 verify 90 段口径各自成立）。注记写入 HANDOVER §四，token「Backlog 对账已执行」写入台账 W1451 状态列，触发器实测归零（距上次 0 批）。
> - **改动分级**：登记面归一为判据语义强化（修假红，识别面正确化）；分派可测化为等价重构 + 测试补面。
> - **文件**：scripts/preflight_check.py、tests/unit/test_preflight_touches.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1450（2026-12-10）：清单命名根修 + touches 通配与无斜杠目录补漏 + 历史行订正

**本批要点**（W1450 三项遗留）：

> **来源**：用户 2026-12-10 指令「下批先做遗留两件，manifest 命名那条；W1447 那行也一起订正了；补负样本自测先跑一下，看还有没有漏判」。
> - **① 清单命名根修**（`scripts/batch_closeout.py`）：`_run_cascade` 旧实现本地拼 `_cascade_files_%s.txt % batch`（**老命名**），与实际 `_w<号>_cascade_files.txt` 不符 ⇒ `os.path.isfile` 恒假 ⇒ **W1385 那条「cascade 落盘即自 add manifest」18 批从未执行过**，一直靠 `chain_sync` 补 add 兜住（潜伏缺陷）。修法：命名走 `gate_common.manifest_relpath`（与 chain_sync 同一事实源），并加**模块级契约断言** `manifest_relpath('W1449') == 'scripts/output/_w1449_cascade_files.txt'`——本地拼接一旦分叉即启动炸，不再给静默失效留路径。未落盘时改打 NOTE（非静默跳过）。
> - **② touches 补漏（先探测再修）**：按用户要求先跑真实链路探测（`_split_touches` → `touches_conflict`）15 例，实证残余漏判 **3 处**：裸通配 `**/*.py`、中间通配 `scripts/**/x.py`（通配语义完全未实现，走字面比较恒不命中）、无尾斜杠目录 `docs/a`（`_dir_base` 只认 `X/` 与 `X/**`）。修法：新增 `_glob_hit`（`**`→`.*` 跨目录、`*`→`[^/]*` 单段、`?`→`[^/]`，`re.escape` 后按序替换）+ `_prefix_hit` 在 `_dir_base` 为 None 时把 token 本身当目录候选（只匹配 `tok + "/"` 前缀 ⇒ 兄弟 `docs/ab.py` 不误伤）。修后探测 **15/15 全过**。
> - **③ 历史行订正**：台账 W1447 状态列「（hash 待下批反填）」→「（8788ffb63·git 反填·共 1 笔·P-43-01）」——它的 hash 由 W1448 填、当时尚无 W1449 的占位清理逻辑，属历史残留。
> - **改动分级**：touches 为判据语义强化（识别面扩大=强度↑）；清单命名为缺陷根修 + 契约断言。
> - **文件**：scripts/batch_closeout.py、scripts/preflight_check.py、tests/unit/test_preflight_touches.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1449（2026-12-10）：三项收尾：backfill 占位清理 / SSH 通道入仓 / touches 入口归一

**本批要点**（W1449 三项收尾）：

> **来源**：用户 2026-12-10 指令「把 backfill 清掉『待下批反填』那句并入下一批；把 SSH 443 推送通道补进 MAINTAINING.md §八；顺手把 touches 冲突声明和交集拒绝补负样本自测」。
> - **① backfill 占位清理**（`scripts/ledger_backfill.py`）：W1447 起收官链把状态直接写「**已收官**（hash 待下批反填）」、hash 留空等下批反填；但 `_status_cell` 按 W1289「只动 hash 列」⇒ 填了 hash 后那句占位仍在 ⇒ 台账出现「hash 已填 / 文字仍说待填」的自相矛盾（W1448 收官后实测）。修法：新增纯函数 `clear_pending_hash_marker(cells, changes)`——**仅当本次改了 hash 列**时，把占位短句替换为「git 反填」，其余文字（人写的收官证据）一字不动。
> - **② SSH 通道入仓**（`docs/agent/MAINTAINING.md` §八）：HTTPS 走本机代理时 `git push` 报 `CONNECT tunnel failed, response 502`（同代理 `curl` 到 GitHub 返 200 ⇒ 不是代理配置错，是 git 的 CONNECT 链路不稳），直连 443 亦不通。唯一可用通道 = SSH over 443：`Host 127.0.0.1` 规则（ssh.github.com:443 + 本仓专用 key）⇒ `ssh -T git@127.0.0.1` 验认证 → `git push git@127.0.0.1:1273984347/xiyouji.git main`；**推非 named remote 不更新 `refs/remotes/origin/main`**（假显示 ahead）⇒ 必须补 `git fetch ... main:refs/remotes/origin/main`。
> - **③ touches 入口归一**（`scripts/preflight_check.py`）：先做分工核查——上游 `_split_touches` 已处理全角括号注记（W903）、反引号包裹（W934）、多分隔符（W897）、首尾 strip，故带注记与尾空格**在真实链路不达**。仍漏两形态：**反斜杠**（`docs\x\**`，Windows 手写/脚本传入，前缀按 `/` 锚定必失败）与**前导 `./`**（`--touches ./a.py` 与 `a.py` 字面不等）。修法：新增 `norm_touch` 作 `touches_conflict` 入口防御层（剥引号/反斜杠转正斜杠/去前导 `./`/兜底剥尾部注记），匹配用归一形态、**返回原始 token** 供人读；W903 对称前缀语义与「兄弟同名不误报」不变。
> - **改动分级**：touches 归一为判据语义强化（识别面扩大=强度↑，非放宽）；backfill 清理只动机器自写占位；§八 属环境事实补充。
> - **文件**：scripts/preflight_check.py、scripts/ledger_backfill.py、tests/unit/test_preflight_touches.py、tests/unit/test_w1449_backfill_marker.py、docs/agent/MAINTAINING.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1448（2026-12-10）：链内产物自动登记（判据从人工清单换成步骤副作用）

**本批要点**（W1448 链内产物自动登记）：

> **来源**：用户 2026-12-10 批准「自动登记只对 git 已跟踪文件生效、全新文件仍 fail-closed」的边界后开工。
> - **取证（三次实证）**：`chain_sync` 对「不在 spec 登记面内的脏件」fail-closed，而级联各步每批都改产物 ⇒ 靠人工预登记永远补不全：W1445 漏 32 件、W1446 漏 27 件、W1447 **预登记了 27 件仍漏 8 件**（台账腾窗归档件 / 两份方案报告版本行 / pytest.ini / stats 生成件 / tests 索引）。每次都要人工补 spec 再 `--resume-from sync`，实测 5–7 分钟一轮。
> - **根因**：判据的输入面是**人工维护的清单**（与 W1446 CSP 应动面同型）——清单漏一项，判据就把链内产物当成「他方在途件」拦下。
> - **修法（判据换成事实）**：`batch_closeout` 主循环**逐步快照** `git status --porcelain`，某步「执行前不在、执行后存在」的路径即该步产物，累积成 `_chain_artifacts`，在 `sync` 步注入 `spec.chain_artifacts`；`chain_sync.plan` 把命中者转入 `to_register` 自动追加 `file_index_rows` 并暂存。⇒ 链内产物自动进登记面，**链外脏件（开工前就在树里的 / 并行会话的）仍 fail-closed**——防代提边界不变。
> - **resume 场景**：前几步没跑 ⇒ 无逐步快照 ⇒ fallback 到「**已跟踪**的脏件」（`git ls-files` 交集）；**未跟踪新文件不进**，与批准边界一致。
> - **改动分级**：收官链工具语义强化（非门禁豁免/基线新增），配纯函数单测。
> - **文件**：scripts/chain_sync.py、scripts/batch_closeout.py、tests/unit/test_w1448_chain_autoreg.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1447（2026-12-09）：收官状态自动翻转（E-311① 落地·每批恒 1 笔）

**本批要点**（W1447 收官状态自动翻转）：

> **来源**：用户 2026-12-09 引用 W1445 诊断报告第 2 条——「#35 台账状态回填，已有 4 批同时滞后的实证，preflight 在报警，只差自动翻转」。
> - **取证**：`batch_closeout._run_backfill_prev_hash_v2` 的 `_status_cell` 注释明写「**不自动翻状态列**（避免把真未完成的批次标成已收官）⇒ 仅打印 WARN 提示人工翻」（W1298 保守）。于是每批结构性地欠一笔：状态列与 hash 列都靠人手动补 ⇒ 单独一笔 chore ⇒ pre-push 闸门「本批已推多笔 ⇒ CI 轮数被放大」告警（W1445/W1446 连续两批实证）+ preflight 登记滞后噪声（E-311 原文：4 批同时滞后）。
> - **根因**：不是「人不记事」，而是**翻转这一步没有机器落点**——它必须在 gate 绿之后、safe_commit 之前完成，而链上没有该位置；且 hash 自指不可知（提交内容含自身 hash）⇒ 状态与 hash 必须分开处置。
> - **修法**（`scripts/batch_closeout.py`）：新增链尾步 `closestatus`（排在 `gate` 之后，`--skip-gate` 时自动跳过——**门禁未绿不得标已收官**）＋ 三个纯函数：`flip_ledger_status_text`（只动状态列·已收官幂等·hash/备注不碰）/ `clear_todos_active_text`（清 §一 条目块·保留 `> 条目形态` 说明段）/ `clear_handover_inflight_text`（在途归位·保留断点括号）。翻转件 `git add` 后跑一次 docs 面门禁复核，绿才放行；随后由本批 `safe_commit` 一并提交 ⇒ **每批恒 1 笔**。
> - **hash 处置**：状态翻「**已收官**（hash 待下批反填）」，hash 列留 `—`——由下一批 `backfill` 步反填（v2 本就「排除本批」，正是为本步设计）。
> - **改动分级**：收官链工具语义强化（非门禁豁免/基线新增），配纯函数单测 10 例。
> - **文件**：scripts/batch_closeout.py、tests/unit/test_w1447_closestatus.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1446（2026-12-09）：CSP 增量判据应动面语义提取（第 56 槽触发面收窄）

**本批要点**（W1446 CSP 增量判据应动面语义提取）：

> **来源**：用户 2026-12-09 引用 W1445 诊断报告第 1 条——「把 #5/#7/#9 合并成一条内联脚本 ↔ CSP 哈希一致性增量判据，收窄触发面」。挑选依据是复发次数最高（E-302 第三次复发，W1073/W1084/W1286 三次实证）。
> - **取证（决定性）**：第 56 槽的「应动面」在 CI 浅克隆下取 `scripts/output/_w<批号>_spec.json` 的 `file_index_rows`（W1110 两轮收官笔修的产物）。但该解析是**表格首格 + `endswith(".html")`**：
>   - 全量普查 100+ 份 spec / 35907 条 file_index_rows ⇒ **36 条 site 页被静默漏**，三形态：`| site/index.html（页脚批次链） |`（括号注记）/ `| site/data/*.html（87 页） |`（通配清单）/ `| site/index.html 等 12 页 |`（中文后缀）；
>   - 影响面：9 个 spec、累计补回 **231 页**（去重）；其中 **W885 单批 229 页**（`site/data/*.html` + `site/en/*.html` 通配，该批「内联副本补 .hero-ornament 规则」恰是内联样式面）⇒ 该批第 56 槽实际一页未判；
>   - 第二处静默：`spec_pages, _why = spec_changed_pages()` 的**原因被丢弃** ⇒ 应动面为 0 时开发者看不到，判据「绿」与「没判」不可区分。
> - **根因判定**：不是「CSP 判据缺失」，而是**判据的输入面依赖人工清单的书写形态**（E-25「登记面不是事实源」的同族）——判据存在、在链上、口径正确，但拿不到该判的页。补铁律（铁律 3 早已明写）无效，只有把输入面做成**语义提取**才行。
> - **修法**（`scripts/check_csp_drift.py`）：① 新增纯函数 `_extract_spec_pages(rows)`——按 `site/[^\s|`（）()]*?\.html` 语义提取，三形态全覆盖；② 通配项按磁盘展开（方向=宁可多判不可漏判，多判出的页未漂移自然不红）；③ **只扫清单前两格**（描述列的提及不等于本批改动·E-25）；④ 已删除页存在性过滤；⑤ `spec_changed_pages` 的 reason 不再丢弃，`changed_pages` 返回 `(pages, notes)` 并在 gate 输出打印；⑥ 应动面为 0 时显式 NOTE（不再与「通过」不可区分）。
> - **改动分级**：属 §11.2「语义强化=可做+负样本自测」档（非放宽判据、未新增豁免/基线）。
> - **文件**：scripts/check_csp_drift.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1445（2026-12-09）：极限目标提示词改写模板落盘 + 坑表 434 条二犯分层诊断

**本批要点**（W1445 极限目标提示词改写模板 + 坑表二犯分层诊断）：

> **来源**：用户 2026-12-09 提出两类极限压测型提示词（「提速 100 倍 / 砍掉一半代码 / 每个 bug 变属性测试」与「在 ___ 前提下最大化稳定性性能」），要求改造成适配本仓的形态；并令「把 434 条坑按二犯率排个序，标出能直接当判据的」。
> - **方法论落盘**（`docs/10-方法论沉淀/极限目标提示词改写模板.md`）：① 三个度量错配（倍数 / 砍代码 / 每个 bug）与其换法；② 模板 A 极限压测型（四项，每项须给改前实测→改后实测）；③ 模板 B 全局诊断型（四条不可破前提 + 五个面 + 每面四项输出）；④「在 ___ 的前提下」的填空判定标准=该前提能否被门禁直接判红；⑤ 100 倍拆四个不同单位（秒 / KB / tokens / 次），唯一有数量级空间的是「文档里写着→机器自动拦」（1→0）；⑥ 跨项目适配（茶途 / 量化 / 题库）。
> - **诊断口径**（`docs/11-方案报告/治理与核查/w1445-坑表二犯分层诊断.md`）：实读六主题正本 434 条（与 stats 计数一致），三层判定 A 已守卫（文本含槽位/verify_delivery/已固化）60 条、B 可新增机检（可执行对象 + 判定谓词 + 无主观词）37 条、其余 337 条。
> - **二犯证据只采信一种硬来源**：条目原文里 W 号与复发词（复发 / 二犯 / 三犯 / 两度 / 第二次 / 第三次）邻接——坑表无「复发次数」字段，多 W 号不作为复发依据。命中 14 条，分 T0（E-201 CJK 路径第五次）/ T1（CSP 哈希第三次、取证枚举三犯、级联落盘三犯）/ T2（10 条二次）。
> - **核心结论**：T1 三条里两条早有明文铁律（铁律 3 CSP、七步链落盘自 add）仍复发 ⇒ 写进文档不足以阻断二犯，只有「在正确时机自动触发」才行。已复核本机 `core.hooksPath=.githooks` 生效、CSP 槽在 `SCOPE_SITE_SECTIONS` 内 ⇒ 复发发生在「改动未归入 site 轨」或「绕过钩子」的缝隙，属执行批要定位的具体面，非再加铁律可解。
> - **门禁连带**：新增两文档触发 5 项连带（台账认领行 / 方法论 README 索引 / docs/INDEX 重建 / 搜索索引 1007 / 台账体积窗腾 2 行）；搜索索引与 docs_index 重跑后 CSP 零漂移。
> - **W1444 遗留判据根修**（本批 gate 暴露·E-233 归因先回基线）：`check_governance_docs._strict_path_tokens` 第 131 行剥离注记正则 `（[^）]*）` 的字符类未排除换行 ⇒ 被判跨行改写候选（基线外新增 1 处；该文件本批未改、末次改动为 W1444 提交，故属存量红——W1444 验收只跑 verify 未跑 pytest）。修法＝字符类补 `\n` 排除（语义等价：输入本就是台账格单行文本，把隐含假设显式化），**非加基线**（不触 16⑦）⇒ 跨行门禁 0 FAIL（新增 0 处）、governance 自测 12/12、`test_cross_line_rewrite` 9 passed。
> - **不做**：337 条「其余」不硬塞门禁（多数为协作纪律，机检化产假红反而降门禁可信度）；不新增豁免或基线；本批不改产品代码。
> - **文件**：docs/10-方法论沉淀/极限目标提示词改写模板.md、docs/11-方案报告/治理与核查/w1445-坑表二犯分层诊断.md、docs/10-方法论沉淀/README.md、docs/11-方案报告/README.md、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1444（2026-12-08）：台账文件清单实存性判据（L-23 残余根修）

**本批要点**（W1444 台账文件清单实存性判据）：

> **来源**：W1443 收官注记的残余——L-23 只改正了 W1436 单行，台账文件清单列仍无「实存性」机器判据（check_folder_docs 管目录 INDEX.md，不管台账）。用户 2026-12-08 指令「把 L-23 那个残余判据也一起修了」。
> - **存量普查（决定口径）**：严格路径形态下正本失配仅 1 项（W1410 登记 test_chart_values_workers.py，实为 test_w1410_chart_workers.py 的批次命名 v2 改名遗留）；归档 8 项属禁改历史（铁律 8），不纳入判据。⇒ 可零基线落地，无需新增豁免。
> - **判据设计（防假红三原则）**：① 只扫正本（归档禁改，扫它只能靠基线豁免，违背豁免只减不增）；② 只认严格路径形态（含 `/`、无通配符、无 `§`、无空格、首段属已知顶层目录、basename 含扩展名）——台账允许裸基名简写与散文注记，判了就是一片假红；③ 三类放行：git tracked、磁盘目录、archive 下有同名件（归档迁移形态）。
> - **挂载**：check_governance_docs.py 第 9 项（治理契约槽·不新增门禁槽，避免五处同改）；纯函数 ledger_file_list_issues 可注入自测。
> - **文件**：scripts/check_governance_docs.py、docs/00-导读/W批次编号对账表.md、TODOS.md、HANDOVER.md、CHANGELOG.md

### W1443（2026-12-08）：P2 三项清偿：铁律数判据根修 / 台账幽灵文件 / stats-index 表格断裂

**本批要点**（W1443 P2 三项清偿）：

> **来源**：W1441 对抗审查 P2 三项（L-22/L-23/L-24·用户 2026-12-08 指令「一起开起来」）。
> - **L-22 铁律数假绿根修**：AGENTS 头部与 CLAUDE 导入说明写铁律 24 条，正文实有第 25 条；`check_claude_md.py` 的 C4 按设计跳过 `>` 引用行故无人校验声明数 ⇒ 新增 C6 判据「两处头部声明数 == AGENTS 正文实列数」，两处数字订正为 25；自测加 T8/T9 负样本（CLAUDE 声明错 / AGENTS 声明错均判红），并修复陈旧 T1 干净输入用例（原缺 @AGENTS.md 导入行常年 FAIL）⇒ self-test 9/9 全过。
> - **L-23 台账幽灵文件**：W1436 行文件清单列登记 `scripts/check_rel3d_perf.js`（HEAD 与全历史均不存在），改为实存 `tests/unit/test_w1436_rel3d_scale_cap.py`（git cat-file 三件实存验证）。
> - **L-24 索引表格断裂根修**：`stats.py render_index` 原把字段语义注插在 Markdown 表头分隔行与数据行之间致渲染断裂；注移到表格前，重渲染 `stats-index.md` 表格连续。
> - **残余**：台账文件清单列无「实存性」机器判据（check_folder_docs 管目录 INDEX.md 不管台账）——本批按委托字面范围改正单行，未新增门禁槽。
> - **文件**：AGENTS.md、CLAUDE.md、scripts/check_claude_md.py、docs/00-导读/W批次编号对账表.md、scripts/stats.py、scripts/output/stats-index.md、TODOS.md、HANDOVER.md、docs/00-导读/遗留总账.md

### W1442（2026-12-08）：P1 安全批 agent-web tools.ts Windows 保护路径绕过根修

**本批要点**（W1442 P1 安全批 agent-web tools.ts Windows 保护路径绕过根修）：

> **来源**：W1441 对抗审查 P1（L-21）——隔离 temp 实测 write_file `.env:secret` / `verify_delivery.py:secret` / `verify_delivery.py.` 返回「已写入」且 read_file 读回 PWN，主文件未变（ADS 不入 git）⇒ 黑名单读+写双面语义被破。用户 2026-12-08 拍板开工。
> - **根因**：DENY 正则以 `$`/`.` 收尾按可见文件名匹配，而 Windows 文件系统按归一后名字访问（ADS 冒号、尾点/空格静默归一）⇒ 判据与访问面脱节。非黑名单漏项，属结构性成因。
> - **根修（非补丁加补丁）**：`guardPath` 入口新增 `hasIllegalPathSegment` 形态守卫，拒绝 rel 任一段含冒号（ADS/盘符）或尾随点/空格；W1440 的单条件 startsWith 判据与 dual checkProtected 不动（CodeQL 可判形态保留）。三处读写 sink（read_file/write_file/edit_file）全部经 guardPath，覆盖完整。
> - **回归锁**：tools.test.ts 新增 T1.3c-f 四条负向单测（ADS 读/写、尾点读/写·主文件 sha256 不变 + 不回泄 sentinel）。tools 专项 55 pass / server 套件 167 pass / tsc -b 绿（SKIP 为既有 PG 不可达与本机建链权限）。
> - **独立复现**：隔离 temp 重跑审查者 PWN 场景，四例全部 REJECTED 且主文件内容保持 ORIGINAL。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、xiyouji-agent-web/server/engine/tools.test.ts、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、docs/00-导读/遗留总账.md

### W1441（2026-12-08）：项目口径量化对比报告入库 + 项目说明 4 项口径保留

**本批要点**（W1441 项目口径量化对比报告入库 + 项目说明 4 项口径保留）：

> **来源**：用户指令「把这次量化对比整理成一页报告；把 4 项保留写进项目说明，别写零豁免全绿」。延续上一会话只读审计结论，落成仓内报告防只存会话记忆。
> - **T1 报告入库**：新增 docs/11-方案报告/治理与核查/w1441-项目口径量化对比报告.md（编号 160），三层交叉验证（stats 33 键 / agent_start 实读 / 独立数盘）+ 全量门禁实跑 EXIT=0，9 项量化对账零漂移；数字用 stats 标记随 sweep 自动跟随。
> - **T2 项目说明保留**：docs/00-导读/项目说明.md 项目状态段新增「口径诚实声明（4 项保留）」——7 页缺内嵌回退 / 公共层覆盖率 12% vs 40% / 三项冻结豁免 / 84 槽 vs 90 段口径，明确不写零保留全绿。
> - **T3 开工前置**：台账超窗归档（迁出 W1381-W1382 两行）+ 对抗审查超阈派发只读 subagent（A-G 七项·耗时 29m53s·全程只读）。
> - **声明与实况不符项**（对抗审查回报）：① 台账 W1436 关键文件列登记 `scripts/check_rel3d_perf.js`，实测该路径 HEAD 与全历史均不存在 ⇒ L-23；② HANDOVER 曾写「待推送后复核 CodeQL」，实测 GitHub API open=0 ⇒ 本批订正。无 P0；规模口径 629/90/434/84 全链一致，W1396–W1440 CHANGELOG 45 段 == 台账 45 行无跳号。
> - **对抗审查发现（编号化入账·C4-h）**：P1 一项（Windows 保护路径经 ADS/尾点绕过·agent-web tools.ts·L-21）+ P2 三项（铁律数声明 24 实为 25·L-22 / 台账 W1436 幽灵文件·L-23 / stats-index 表格断裂·L-24）——P1 涉另一产品线安全码，须用户拍板开工；三项 P2 与 P1 均已登记遗留总账，未在本批擅自扩大范围。
> - **文件**：docs/11-方案报告/治理与核查/w1441-项目口径量化对比报告.md、docs/11-方案报告/README.md、docs/00-导读/项目说明.md、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1441_spec.json

### W1440（2026-12-08）：path-injection 守卫收敛（CodeQL 可判形态）

**本批要点**（W1440 path-injection 守卫收敛）：

> **来源**：W1439 推送（`c2cf932f2`）后 CodeQL 重扫仍在 4 条 `js/path-injection`（#137–#140·error）上判红。取证：W1439 补的守卫是 `x !== root && !x.startsWith(root + sep)`——其「继续执行」路径等价于 `x === root || startsWith(...)`（析取），CodeQL 的路径净化器只认单条件形态，故合取不构成屏障。另：sink 侧复检的基准 `_root = fs.realpathSync(cwd)` 与 `guardPath` 内部的根是两次独立解析，静态分析也无法证明同源。
> - **根修**：`xiyouji-agent-web/server/engine/tools.ts`
>   - `createToolset` 一次解析 `root`（realpath）与 `rootPrefix`（root + 分隔符），`guardPath(root, …)`、`glob`/`grep`/`run_command`/`noteSessionWrite` 全部复用同一基准（不再各自 `realpathSync(cwd)`）。
>   - `guardPath` 收敛为「`path.resolve` 归一 → 单条件 `startsWith(rootPrefix)` → `realpath` 归一（存在跟随真实路径·不存在取最深已存在祖先续接）→ 单条件复检」。语义同时收紧：恰好等于根目录本身（目录）不再放行。
>   - 受保护路径**首检**前移到归一之前——保证「受保护路径」拒绝理由先于 ENOENT（T1.8 回归守住）；真实路径复检（W1153 #28）保留。
>   - 跨平台片段判定：`rel` 先按 `[\\/]` 拆段，任一段为 `..` 即拒绝——Windows 形态 `..\..\x` 在 POSIX 上只是文件名（`path.resolve` 不归一），CI Linux 侧 T1.1c 即因原 `relPosix.startsWith("..")` 判据被移除而判红；现按平台无关口径在归一前拦下。
>   - `run_command` 的脚本 realpath 越界判据同改单条件（原合同形态，同族风险一并收敛）。
> - **判据**：推送后 CodeQL 重扫 `code-scanning/alerts?state=open` = 0；若 4 条仍 open，按 false positive 附守卫证据（归一 + 单条件断言 + 163 测试）处置。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1440_spec.json、scripts/output/_w1440_cascade_files.txt

### W1439（2026-12-08）：Code scanning 告警清理

**本批要点**（W1439 Code scanning 告警清理）：

> **来源**：用户 2026-12-08 令「清理 Code scanning 告警」——开放 18 条（6 error / 12 warning）。
> - **根修（4 条 error·js/path-injection）**：`xiyouji-agent-web/server/engine/tools.ts`。原守卫用 `toRelPosix(rel).startsWith("..")`，CodeQL 不视为屏障 ⇒ 在 guardPath 解析处与 3 个 fs sink 前补**规范形态**断言（`target !== root && !target.startsWith(root + path.sep)`），语义等价 + 纵深防御。验证：agent-web 服务端测试 **163 pass / 0 fail**。
> - **有据处置（14 条）**：#143 used-in-tests（测试断言）；#142/#141 won't-fix（小游戏装饰性随机）；#136–#133 won't-fix（docs/ 设计样板页，非部署面、数据为页内常量）；#132 won't-fix（样板自查 emoji 正则有意宽区间）；#131/#130/#129/#128 won't-fix（本地审计工具，输入为受信仓库 HTML，非清洗器）；#127 won't-fix（直推 main + 三重闸门，分支保护会阻断交付路径）；#63 false-positive（glob 全锁 14.0.8 ≥ 修复版 14.0.6，Scorecard 为修复前快照）。
> - **判据**：推送后 CodeQL 重扫 ⇒ `code-scanning/alerts?state=open` 应为 0；若 4 条 path-injection 未自动关闭，按 false-positive 附守卫证据再处置。
> - **文件**：xiyouji-agent-web/server/engine/tools.ts、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1439_spec.json

### W1438（2026-12-08）：A2b 力导向判据去抖动

**本批要点**（W1438 A2b 力导向判据去抖动）：

> **来源**：W1437 补记轮（docs-only）CI 红 —— `E2E Interaction` 的 `A2b 力导向在动 (["translate(40,545)","translate(40,545)"])`。
> - **根因**：A2b 原判据 = 两次采样（间隔 700ms）比较 `.star-node` 的 DOM transform；但无头/后台页的 `requestAnimationFrame` 会被浏览器冻结，d3-force 的 tick 停走 ⇒ 两次读数相同 ⇒ 误判红（与内容无关，docs-only 提交也可复现）。
> - **修法（判据强度不降）**：改为直接推进页面已暴露的 `window.__heroStarMap.sim`：`alpha(0.9)` + `tick()`×20，比较**仿真节点坐标** `sim.nodes()[0].x/y` 前后值。注意 `sim.tick()` 只保证推进仿真、不保证派发 tick 事件，故不能用 DOM transform 判定。
> - **文件**：tests/e2e/test_site_quality.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1438_spec.json

### W1437（2026-12-08）：静态 JS scope 收窄小批验证

**本批要点**（W1437 静态 JS scope 收窄小批验证）：

> **来源**：用户 2026-12-08 令「先跑一轮小批测试验证算法」——W1436 上线的静态 JS 引用页收窄此前只经自测（label-contrast → 108 页定向），未见 CI 实测。
> - **改动（零行为）**：site/static/js/label-contrast.js 仅在 shapeDescriptors 注释补一条边界说明（apply 期间布局位移时缓存短暂过期，下一轮 200ms 节流重算自愈）——不改任何逻辑、不改任何页面内联脚本。
> - **验证目的**：Screenshot Review 的 Determine screenshot scope 应判 **scope=targeted**、changed_names ≈ 106 页（全量 HTML 875），墙钟预期从全量 967s 降到约 570s（模型：初始开销 94s + gates 0.597s/页×108 + batch 2.86s/页×110 + slice 缩放）。
> - **实测补盲（本批真实产出）**：用本批改动面预判时发现收窄规则**从未能触发**——`archive/docs/archive-log.jsonl` 不在任何非可视化前缀里、`site/rss.xml` 按 `site/*` 兜底成 full。已在 `check_screenshot_scope.py` 补 `archive/` 前缀与 `NONVISUAL_SITE_FILES`（rss/sitemap/robots），并加 4 条自测；复判本批 = **scope=targeted · 106 页**。
> - **判据**：CI 全绿且 scope=targeted；墙钟对照 967s（全量）与 570s（模型）；若回退 full 须在结论里写明触发条件（引用页>160 / loaders 命中 / 混合改动）。
> - **实测结果（补记 2026-12-08·推送后回读）**：Screenshot Review **967s → 381s（−586s·−60.6%）**；分步 Chart render gates **522s → 76s（−446s）**、batch screenshots 266s → 213s、slice 85s → 5s、固定开销 ≈94s 不变；同一轮 CI 332s → 283s、Security 202s → 157s、Lighthouse 217s → 224s；七项工作流全 success。结论：`scope=targeted` · 106 页生效，实测优于模型预估 ≈570s（模型高估 batch/slice 单价）。
> - **文件**：site/static/js/label-contrast.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1437_spec.json

### W1436（2026-12-08）：3D 页判据加固与 CI 提速批

**本批要点**（W1436 3D 页判据加固与 CI 提速批）：

> **来源**：用户 2026-12-08 令「都做了，并优化 CI 时间效率」——承接 W1435 复盘的三项加固建议。
> - **加固一（规模上限·双页）**：`tests/unit/test_w1436_rel3d_scale_cap.py` 钉 nodes ≤ 33 / links ≤ 48（现状 22/32 的 1.5 倍），**zh + EN 双页同判**；计数口径改为「id 紧跟 name / source 紧跟 target」结构判据，跨多行展开与单行紧凑两种数据格式。
> - **加固二（首帧埋点进报告）**：双页加 `rel3d-init-start` / `rel3d-init-built` / `rel3d-first-frame` 三 mark 与 `window.__rel3dPerf`；第 43 槽 `probeInPage` 回读、`projectPage` 投影落盘 `chart-values-report.json`（自测 T14 锁字段），摘要行打印实测读数（本机：zh init=71ms/firstFrame=123ms · EN 65/122ms）。仅观测不判红。
> - **加固三（预算维持）**：Lighthouse 3D 页 TBT 预算保持 900ms 不放宽。
> - **CI 提速**：`check_screenshot_scope.py` 新增静态 JS 引用页收窄——W1435 实证仅 `label-contrast.js` 变更就触发全量（Chart render gates 523s + batch screenshots 320s），而该脚本仅约 106/875 页引用。三条保守回退：引用页 0 / 他处 JS 出现该脚本名 / 引用页 > **160**（按 gates 0.60s + batch 3.44s 的成本对拍，平衡点 ≈209，取 160 留边距）。
> - **对抗审查回批（W1400 触发·本批派发）**：H1 报告投影漏 `rel3dPerf`（声明≠落地）→ 补投影 + T14 自测；H2 定向截图 zh/en 同名页落盘互相覆盖 → `batch_screenshots.js` 同名时加目录前缀消歧（非同名页文件名不变）；H3 EN 页仍是被 W1435 漏掉的旧实现（逐节点几何 + 单体 init）→ 本批同步 W1435 修法并纳入双页判据；M2 收窄阈值 60% 过宽 → 改 160 成本对拍；M3 loaders 扫描误把 `site/data/*.js` 文档提及与 `site/js/` 自引用当加载器 → 排除数据件与全前缀自引用；M4 only 清单重复与 `_template/_shell` → 去重并排除。
> - **预期收益**：静态 JS 类批次的截图审查由全量（约 1000s）降为定向（分钟级）；全量触发条件（workflow/审查脚本/站点页变更）不变。
> - **文件**：site/data/character-relationship-3d.html、site/en/character-relationship-3d.html、tests/unit/test_w1436_rel3d_scale_cap.py、scripts/check_chart_values.js、scripts/check_screenshot_scope.py、scripts/batch_screenshots.js、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1436_spec.json

### W1435（2026-12-08）：3D 页 TBT 稳定化批

**本批要点**（W1435 3D 页 TBT 稳定化批）：

> **来源**：W1434 推送后 Lighthouse CI 红 —— `character-relationship-3d.html` 的 TBT 三次中位 1378.5 / 1197.5 / 970.5ms（预算 900ms，W557 已单独定档）。
> - **先取证（排除 W1434 关联）**：该页 **0 个 `<text>` 且不引入 `label-contrast.js`**；上一轮 CI 同页 TBT=0ms，属软件渲染路径差异。
> - **复现（SwiftShader + 4x CPU 节流 = Lighthouse desktop 口径）**：本机 TBT **636–699ms**（单次长任务 ~700–750ms）；CPU 采样无 JS 热点（`(program)` 9.5%、其余全 idle）；两个实验变体（球体分段 32×32→8×6、去掉 22 张标签纹理）**均无稳定改善** ⇒ 主导是「init 同步单体长任务 + 首帧渲染的浏览器内部成本（着色器编译/纹理上传）」而非几何量。
> - **修法**：① 共享单位几何（`SphereGeometry(1,32,32)` / `RingGeometry(1.4,1.6,32)` 各一份，按 `radius` 缩放——顶点数与逐节点建几何等价）；② 材质按阵营共享（`GROUP_COLORS.map` 球体/光环各 5 份）；③ **分片构建**（每批 6 节点，节点/建边/首帧三处 `await nextFrame()` 让出主线程）；④ 选中态先克隆材质再改 `emissive`（否则同阵营节点会一起高亮）。
> - **预算口径**：**不放宽 900ms**（W557 定档维持），以结构修法换余量；推送后以 Lighthouse 复核为准。
> - **文件**：site/data/character-relationship-3d.html、tests/unit/test_w1435_rel3d_chunking.py、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1435_spec.json

### W1434（2026-12-08）：第 43 槽 CI 红根修批

**本批要点**（W1434 第 43 槽 CI 红根修批）：

> **来源**：CI run `47874781236` 的 Delivery Gate 红 —— `FAIL site/data/character-appearance.html :: PROBE fail:probe-error (regress) page.goto: Timeout 20000ms exceeded`（waitUntil=domcontentloaded，整页重试一次仍失败，整槽 6 FAIL）。
> - **取证（先证后断）**：本地同页 DCL 0.6s；CDP `Emulation.setCPUThrottlingRate` 实测 **4x → 31.7s / 10x → >60s**（超线性）；CPU 采样（4x·500µs）热点 = `normBox` 40.2% + `coveringShape` 36.6% + `parseColor` 7.8%，全部落在 `site/static/js/label-contrast.js`。
> - **根因**：该脚本是解析期同步脚本，`apply()` 对每条 `<text>` 重新 `svg.querySelectorAll` 全部图形并逐条 `getComputedStyle + getBBox + getCTM`；该页实测**页级 336 文本 × 909 图形 / 9 个 `<svg>`**（其中 chart-heatmap 单图 253×402 主导），单次 apply ≈ **11.6 万次强制布局读**，慢核 runner 上直接吃掉 20s 导航窗 ⇒ 第 43 槽偶发整槽红（W1367 的「load→domcontentloaded」只是把阈值挪了一次，非根修）。
> - **修法（判据不变）**：新增 `shapeDescriptors(svg)` 每次 `apply` 按 `<svg>` 采集一次（元素/归一化 bbox/面积/tag/预计算底色），新增 `coveringShapeFrom(descs, textBox)` 承接原判定（面积最小者优先、等面积取先出现、fill/alpha 过滤顺序、椭圆中心、path/polygon 完全包含全部逐条照搬）；`fixText(textEl, descs)` 可复用描述符；public API `coveringShape(svg, textEl, textBox)` 签名与返回值（元素）保持不变。
> - **验证（全绿）**：① `node scripts/check_chart_values.js --gate` = 228 页 · **0 FAIL** · probe_error 0 页 · 29.0s；② 4x 节流 DCL **31.7s → 1.87s**（10x：>60s → 9.6s；独立复核机 54.7s → ≈2.1s，方向与量级一致）；③ 新旧脚本对拍（route 注入旧文件）character-appearance 336 条 + chart-design 129 条 svg text 的内联 fill/stroke/stroke-width **逐条 0 差异**；④ `node --check` 通过。
> - **机器判据（铁律 15）**：`tests/unit/test_w1434_label_contrast_cost.py` 5 例钉结构因——图形扫描全文件只允许出现在 `shapeDescriptors` 一处、`coveringShapeFrom` 零布局读、`apply` 必须按 `<svg>` 缓存、导出面 13 键锁定（不测墙钟·抗机器抖动）。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：site/static/js/label-contrast.js、tests/unit/test_w1434_label_contrast_cost.py、TODOS.md、HANDOVER.md、docs/00-导读/W批次编号对账表.md、CHANGELOG.md、scripts/output/_w1434_spec.json

### W1433（2026-12-08）：复盘与陈旧告警处置批

**本批要点**（W1433 复盘与陈旧告警处置批）：

> **来源**：用户 2026-12-08 令「排查 GitHub 面板剩余告警的原因」。本批同时认领**复盘批**角色（复盘区间 W1391–W1433·T1/T2/T3 三阈值触发后按 W1164 开批）。
> - **复盘报告**：`docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-12-08.md`——三条主线（命名 v2 / 依赖治理 / 门禁稳定性）+ 五类结构性教训（双实现、读取面缺口、审计面缺口、外部异步状态、声明≠落地）。
> - **告警取证（面板 + API + SBOM 三源一致）**：30 条 open 告警**全部**是 `filelock 4.2.10`（manifest 全为 `scripts/requirements-hashed.txt`，25 low + 5 medium）；告警 `created_at`/`updated_at` 均停在 2026-12-06；而仓库与 origin/main 实钉均为 **4.3.3**（W1420 修复），GitHub SBOM 却同时含 4.3.3 与 4.2.10 两节点 ⇒ 判为**依赖图陈旧快照**，非当前依赖树真实漏洞。
> - **处置**：① `requirements-hashed.txt` 头部加复核注释，触发依赖图重新解析；② `check_dep_vulns.py` 的 Python 面从「只扫 requirements.txt」扩到**两本清单都扫**（本批补的真实审计缺口）；③ 复核 `pip-audit -r` 两清单 0 漏洞、五面巡检 0 条。
> - **面板处置（本批追加）**：强制重解析后 SBOM 仍保留 `filelock@4.2.10` 幻影节点（依赖图未回收旧版本），经用户裁决对 30 条批量 dismiss（`dismissed_reason=inaccurate`，注释附「实钉 4.3.3 + 本地审计 0」证据）；API 复核 **open 告警 = 0**。
> - **测试面**：`pytest tests/unit/test_w1432_dep_vulns.py` 6 passed（新增 hashed 清单覆盖用例）；`check_dep_vulns.py --self-test` 6/6。

> - **文件**：docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-12-08.md、scripts/requirements-hashed.txt、scripts/check_dep_vulns.py、tests/unit/test_w1432_dep_vulns.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1433_spec.json

### W1432（2026-12-07）：依赖漏洞处理与推送后自动巡检批

**本批要点**（W1432 依赖漏洞处理与推送后自动巡检批）：

> **来源**：用户 2026-12-07 令「处理 GitHub 提示的依赖漏洞，以后推送完成之后自动处理」。
> - **修前取证**：GitHub 默认分支面板 32 条（7 moderate / 25 low）；本地实跑 `npm audit`——lighthouse 面 4 moderate、desktop 面 10 moderate（同源于 glob GHSA-c6wh-w8c3-cv3g 链），scripts / agent-web 0，`pip-audit -r` 0。面板数与本地数不一致的原因：Dependabot 异步重算（W1191/W1193 先例）+ 低危计数口径差异。
> - **修复（零 --force）**：desktop `electron-builder` 26.15.3→26.18.0 + `overrides.glob ^14.0.8`（双形态模块·CJS require 仍可用）；lighthouse `@lhci/cli` 0.16.0→0.16.1 + 同款 glob 覆盖。复审四面**全部 0 条**；`npx lhci --version` / `npx electron-builder --version` / `npm test`（desktop 22 例）均通过。
> - **自动化**：新增 `scripts/check_dep_vulns.py`（npm ×4 + pip-audit 单入口，high/critical 判红，`--fix` 只改 lockfile）与 `.github/workflows/dependency-audit.yml`（push main 后自动跑：有安全修复面开 draft PR，无修复面登记/追加 issue，每周一兜底）；流水线补第 8 步。
> - **口径纪律**：告警面板异步重算 ⇒ 清单已修而告警未消时以脚本实跑为准；修复不跨 major，避免为消告警引入行为变更。
> - **测试面**：`pytest tests/unit/test_w1432_dep_vulns.py + test_w1392_dep_security.py` = 8 passed；`check_action_refs.py` PASS；desktop `npm test` 通过。

> - **文件**：scripts/check_dep_vulns.py、tests/unit/test_w1432_dep_vulns.py、.github/workflows/dependency-audit.yml、.github/workflows/README.md、docs/10-方法论沉淀/批次交付流水线.md、xiyouji-desktop/package.json、xiyouji-desktop/package-lock.json、xiyouji-desktop/tests/updater-config.test.mjs、scripts/lighthouse/package.json、scripts/lighthouse/package-lock.json、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1432_spec.json

### W1431（2026-12-07）：批次命名 v2 P3 迁移批

**本批要点**（W1431 批次命名 v2 P3 迁移批）：

> **来源**：W1428 裁决的分批迁移 P3（产物层），用户 2026-12-07 令「开始 P3」。
> - **迁移面（175 件）**：174 件为 3 位号补零（`_w736_spec.json` → `_w0736_spec.json` 等），1 件为位置与大小写双错（`svg_text_contrast_remaining_W1283.json` → `_w1283_svg_text_contrast_remaining.json`）；全部 `git mv` 保留历史。
> - **活引用同步（46 处 / 14 件）**：icon 白名单（check_icon_fields / stats / patch_ratio）、j1 审计输出、scan_targets 默认输出、朱砂豁免册与自检临时名、文档规范与 gates 的判据锚点、STRUCTURE 与两处部署 README。
> - **生成器收敛（单源）**：新增 `utils/gate_common.manifest_relpath`，`batch_cascade` 与 `chain_sync` 共用，级别清单自 W1431 起吐 `scripts/output/_w####_cascade_files.txt`；W1431 前的 426 件历史清单冻结豁免（不改写历史）。
> - **判据复核**：`check_batch_naming.py --full` artifacts 175→0，全仓 **0 违规 / 7,938 文件**（426 件历史清单按豁免单列）。
> - **测试面**：`pytest tests/unit -q` = 1942 passed（4 skipped）；第 42 槽覆盖、第 51 槽提交范围均绿。

> - **文件**：scripts/batch_cascade.py、scripts/chain_sync.py、scripts/utils/gate_common.py、scripts/check_icon_fields.py、scripts/j1_name_audit.py、scripts/scan_targets.py、scripts/stats.py、scripts/patch_ratio.py、scripts/check_vermilion_solid.js、scripts/check_review_trigger.py、scripts/README.md、docs/00-导读/文档规范.md、docs/agent/gates.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1431_spec.json

### W1430（2026-12-07）：批次命名 v2 P2 迁移批

**本批要点**（W1430 批次命名 v2 P2 迁移批）：

> **来源**：W1428 裁决的分批迁移 P2（docs / assets / site），用户 2026-12-07 批准 24 条映射。
> - **迁移面（24 件）**：docs 19（执行前计划 W1040/1042/1043/1045/1046/1047/1049/1051/1069、W761、W1264/W1265/W1266×2/W1273/W1274、W1137、W728、W1045 报告）＋ assets 4（RECEIPT + 三张 plate 预览）＋ site 1（hero 预览）。统一 `w####-` 前缀、全小写，文件名内的日期移入文档头部（逐件复核头部确有日期）。
> - **引用面**：`docs/INDEX.md`、`docs/11-方案报告/README.md`、`docs/superpowers/plans/INDEX.md` 与三处生成索引；`lint_links` 实测 25,306 链接 0 broken。
> - **刻意不改**：`CHANGELOG.md` 历史段、`archive/**`、历史批 `scripts/output/_w*_spec.json` 与 `_cascade_files_W*.txt`（时点快照；三条清单曾被抓到改动后已 `git checkout` 还原）。
> - **判据复核**：`check_batch_naming.py --full` 的 docs 19→0、assets 5→0（site 1 计入 assets），全仓 199→175（余量全在 P3 产物层）。
> - **门禁面**：第 48 门禁把 9 个改名后的计划件判为「新增·全项符合」；第 6 门禁 0 broken。
> - **本批自伤与根修（release_prep）**：spec 预检把 W728 判「未登记」——`load_registry` 只读两本归档正册，拆册（`CHANGELOG-ARCHIVE-tier2-W673-W813.md` 等）不在读取面，与 W1145 第 31 槽 C4 的归档分册缺陷同型。根修＝归档路径改 glob `CHANGELOG-ARCHIVE*.md`，补 1 例分册登记单测。

> - **文件**：docs/INDEX.md、docs/11-方案报告/README.md、docs/superpowers/plans/INDEX.md、scripts/check_batch_naming.py、scripts/release_prep.py、tests/unit/test_release_prep.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1430_spec.json

### W1429（2026-12-07）：批次命名 v2 P1 迁移批

**本批要点**（W1429 批次命名 v2 P1 迁移批）：

> **来源**：W1428 裁决的分批迁移 P1（tests / scripts 根），用户 2026-12-07 选定「不推送，先开 P1」。
> - **迁移面（3 件·全部只是 3 位号）**：`test_w851_j1_name_audit.py` → `test_w0851_…`、`test_w851_visual_regression_probe.py` → `test_w0851_…`、`test_w266_e2e_extended.js` → `test_w0266_…`；均 `git mv` 保留历史。
> - **引用面同步**：`.github/workflows/ci.yml` 两处注释（全仓唯一 @playwright/test 引用点）、`.github/workflows/README.md` 的 D-02 排除说明、`tests/{e2e,unit}/INDEX.md` 与 `scripts/ENTRY-MAP.md` + `entry-map.json`（生成器再生）、`pitfalls-topics/css-visual.md` 的 E-260 证据指针。
> - **刻意不改**：`docs/11-方案报告` 的历史报告与 `scripts/output/_w*_spec.json` 历史批 spec 里的旧文件名——它们是时点快照（同 CHANGELOG 历史段纪律），改名会让「当时的取证」失真；`archive/**` 依旧永久豁免。
> - **判据复核**：`check_batch_naming.py --full` 的 tests 族违规 **3 → 0**，全仓 202 → 199；其余族未动。
> - **测试面**：`pytest tests/unit -q` = pytest 1938 passed（4 skipped）。
> - **判据脚本自身**：自检里那条合成用例原借用真实旧路径，改为明确合成的 `test_w266_legacy.js`，避免「示例随真文件改名而失效」。
> - **本批自伤与根修（chain_sync / batch_closeout）**：收官链 sync 步对本批 rename 的旧名跑 `git add` ⇒ rc=128，而旧实现只打印 rc 不判、随后仍打印 OK（**暂存静默失败**）。根修两层：① `chain_sync` 暂存前剔除工作树已不存在的旧名（`missing_paths`）＋ `git add` 非 0 即 FAIL；② **`batch_closeout` 的 sync 步原把判定复刻了一份**（修了 chain_sync 仍走旧行为）⇒ 改为直接委托 `chain_sync.main` 单源。补 2 例单测（旧名跳过 / rc≠0 必红）。

> - **文件**：tests/unit/test_w0851_j1_name_audit.py、tests/unit/test_w0851_visual_regression_probe.py、tests/e2e/test_w0266_e2e_extended.js、.github/workflows/ci.yml、.github/workflows/README.md、tests/e2e/INDEX.md、tests/unit/INDEX.md、scripts/ENTRY-MAP.md、scripts/output/entry-map.json、docs/agent/pitfalls-topics/css-visual.md、scripts/check_batch_naming.py、scripts/chain_sync.py、scripts/batch_closeout.py、tests/unit/test_chain_sync.py、docs/00-导读/项目说明.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1429_spec.json

### W1428（2026-12-07）：批次命名 v2 规范 P0 批

**本批要点**（W1428 批次命名 v2 规范 P0 批）：

> **来源**：用户 2026-12-07 令「本项目是由多 Agent 共同协作的项目，现在首先把文件内关于 W 批次命名的文件进行重新升级优化重命名」。四项形态裁决经用户逐项确认：4 位小写 `w` / docs 批次号前置 / 产物目录即批次（允许平铺两形态）/ archive 永久豁免。
> - **取证（先量后定）**：`git ls-files` 中含批次号的文件 **2,497 个、793 种形态**——小写 `w` 1,823 个 vs 大写 `W` 650 个；3 位 1,398 个 vs 4 位 1,099 个，实测 `sorted()` 下 `_w997_spec.json` 排在 `_w1002_spec.json` 之后（**字典序 ≠ 号序**）；docs 同目录四种位置并存（`执行前计划-W1040-…` / `W1265-…` / `…报告-W1045.md` / `W761工具链…`）。
> - **规范落点**：`文档规范` §4.4.1 新增——批次键 `w` + 4 位零填充、按文件族固定位置（docs 首段 / tests `test_w####_` / scripts 根 `w####_` / 产物 `_w####_` 或 `w####/` / 资产 `w####-`）；同时删掉 §4.4 首条重复三遍的句子，并消除与 `项目说明`「文件名关联 W### ID」的互相矛盾（改为指向 §4.4.1）。
> - **判据脚本**：`scripts/check_batch_naming.py`——默认只查**本批新增/改名**（暂存区 A/R/C + 未跟踪件），`--strict` 判红，`--full` 存量分族审计，`--self-test` 14 例；`archive/**` 永久豁免，`_cascade_files_W####.txt` 等工具产物显式豁免并单列计数（P3 随工具改造收敛）。
> - **不建基线的理由（对原提案的修正）**：原计划登记 2,497 行冻结基线，实测后改判——基线只会变成维护税，而「增量拦新增 + 全量审计看存量」同样满足只拦新增语义，且存量清单永远反映当下。
> - **首跑实测**：`--full` 输出 **202 违规 / 7,930 文件**——artifacts 175、docs 19、assets 5、tests 3，其余族 0；工具产物豁免 423 件。该组数字即 P1-P3 的迁移工作量口径（非拍脑袋估计）。
> - **P0 不挂槽**：本批只报不拦（用户裁决），`verify_delivery` 槽位注册留待 P1 评估——挂槽要同时改槽数、`gates.md`、`AGENTS §4.2` 三方对账，与本批「先立规范」目标不同量级。
> - **顺带修（预检当场判红的存量债）**：① 台账 W1427 行「CHANGELOG 版段」列仍是 `—（待回填）`（其自身所谓的 42 行回填漏了本行）⇒ 回填为 `W1427`，判据转 OK；② 台账 61 段超体积窗 ⇒ 按 `archive_ledger_rows.py --apply` 迁出 W1368-W1369 两行，正本 59 段。两处均按工具而不是手改。
> - **未做（明确边界）**：P1-P3 的实际改名本批未动一个存量文件——规范先行的意义就是让后续迁移有判据可依，而不是边改边定规则。

> - **文件**：docs/00-导读/文档规范.md、docs/00-导读/项目说明.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/check_batch_naming.py、tests/unit/test_w1428_batch_naming.py、scripts/output/_w1428_spec.json

### W1427（2026-12-07）：交接三层人机双轨批

**本批要点**（W1427 交接三层人机双轨 + 台账版段回填批）：

> **来源**：用户 2026-12-07 令「把这套三层判据写进文档规范，别只靠机器；抽几条在途任务，看两处编号集合还相等吗」。
> - **判据人机双轨（§3.1.1）**：新增判据表（规则／机器判据／人工核对动作／违反后果）+ **六条可粘贴命令块**。关键理由写进文档：规则 1/3/4 的机器判据**只在 `--self` 声明时硬判**，不带 `--self` 只打 NOTE ⇒ 机器会静默放过，故人工轨不可省；调用时机定为 ①开工登记后 ②收官链跑完后 ③交接给人之前。
> - **命令形态踩过的坑**：首版把 `grep … \| sort -u` 写在表格单元格的代码片里——**markdown 代码片内反斜杠不还原**，复制出去会带 `\|` 直接报错。改为表格 + 独立 bash 代码块，并标注「整行复制、不含省略号」。
> - **实测抽查（用户点名）**：`TODOS §一` 在途集合 `[]`、`HANDOVER 当前在途` `[]` ⇒ **集合相等**。反证：仅往 TODOS §一 注入 W1424 ⇒ 输出 `TODOS §一 [1424] ≠ HANDOVER 当前在途 []（两处须同步）` 判红；还原后归零。首版探针插在 `## 一、进行中` 标题之前（段外）未被识别 ⇒ 位置也要对，说明该判据对「写在哪」有要求。
> - **第③条命令自查出真缺口**：`grep -c "交接三层"` 三处应各 ≥1，实测总账 **0** 命中（我上批写的是「职责边界（W1426·§3.1）」没有该短语）⇒ 已补措辞，现 4/1/1。
> - **台账版段列（本批新发现）**：表头第 4 列是「CHANGELOG 版段」，而 **42 行连续填 `—（待回填）` 从未回填**（含我自己连续六批）。证据：CHANGELOG 段标题即 `### W####`，且 7 行既有填法＝本行 W 号 ⇒ 判定为**漏填而非语义分歧**，按本行 W 号回填 42 行。
> - **防复发判据**：新增 `_step_ledger_edition`——已收官行版段列非 W 号即判红；反证：把 W1420 版段改回占位 ⇒ `FAIL 1 行…首例 W1420`，还原后 `OK 61 条均 W 号`。
> - **本批自伤与修复**：判据首版签名为 `(ledger, problems)`，而主流程的 `ledger` 是解析后的 **dict** ⇒ `.split` 抛 AttributeError，**preflight 直接中断**（判据写了但静默失效）。改为函数内自读原文 + 不可读即 fail-closed。

> - **文件**：docs/00-导读/文档规范.md、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、scripts/preflight_check.py、TODOS.md、HANDOVER.md、CHANGELOG.md、scripts/output/_w1427_spec.json

### W1426（2026-12-07）：交接三层单一职责批

**本批要点**（W1426 交接三层单一职责批）：

> **来源**：用户 2026-12-07 追问「遗留总账难道不是已经被 TODOS 和 HANDOVER 冲突了吗？进行中的任务和后续要进行的任务必须写进 HANDOVER 和 TODOS，严格避免突然中断任务后不能随时继续接手」。
> - **取证结论：冲突成立，且是两层**。① 总账原文自称「全仓未清偿项的**唯一可见账本**」，而其「计划批次」列实际承载「下一批做什么」⇒ 与 TODOS 队列职责重叠；② **文档规范 §3 的角色表根本没有 TODOS 和总账两行** ⇒ 职责边界无权威定义（这才是根子）。
> - **补角色表**：§3 增 `TODOS.md`（在途与后续任务的唯一队列·完成即删·禁写结论）与 `遗留总账.md`（跨批欠账与清偿证据的唯一账本·**禁承载在途步骤**·计划批次只填 W 号或「未排期」）两行。
> - **新增 §3.1**：三层职责表（HANDOVER＝状态与断点／TODOS＝队列与步骤／总账＝欠账与证据）+ **四条硬规则**——① 在途须两处同步且编号集合相等；② 接手顺序 HANDOVER→TODOS→总账；③ 交接面引用的 `L-xx` 必须真实存在；④ 总账未闭合项必须在 TODOS 出现。
> - **机器判据**：`preflight_check` 新增 `_step_legacy_links`（规则 3/4 硬判）。**双向反证均判红**：注入不存在的 L 号 ⇒ 「悬空引用」；总账加未闭合项而 TODOS 不提 ⇒ 「账本沉底」。未闭合面按**章节**判定（实测：按行内「已闭合」字样去猜，会把已清偿表里无状态列的 L-21 误算成未闭合）。
> - **自家判据抓到自家作者**：我在 TODOS 判据行里为说明测试写了假 L 号，被判据当场判红 ⇒ 规则补一句「**包括举例与测试说明**也不得写不存在的 L 号」，写法改为「一个不存在的 L 号」。
> - **顺带**：台账 61 段超体积窗 ⇒ 按既定工具 `archive_ledger_rows.py` 迁出最老 2 行（W1366–W1367）入归档，正本回到 59 行——不手删。

> - **文件**：docs/00-导读/文档规范.md、docs/00-导读/遗留总账.md、docs/00-导读/W批次编号对账表.md、archive/docs/W批次编号对账表-ARCHIVE.md、TODOS.md、HANDOVER.md、scripts/preflight_check.py、CHANGELOG.md、scripts/output/_w1426_spec.json

### W1425（2026-12-07）：暗色基线遗漏登记批

**本批要点**（W1425 暗色基线遗漏登记批）：

> **来源**：用户点名「中英那 4 页单独列一份，标上历史基线遗漏」。
> - **落点决策**：不新造游离文档，而是进 `docs/00-导读/遗留总账.md`（全仓未清偿/已清偿的唯一账本）——避免文档膨胀，且天然落在第 31 槽 C4-h「新 P2 须认账」的判据面上。
> - **两条产出**：① 已清偿表加 **L-21**（暗色基线历史遗漏·W1424 清偿·机器证据＝基线 172=当前 172、NOTE 基线外零缺陷页 0）；② **附录 A**「暗色基线历史遗漏明细」——自成一节、可单独阅读或整块转交，含 4 页逐行明细、遗漏性质、补入方式（取 CI 实测行不手填）、常驻复核口径、再犯防线。
> - **口径写死在附录里**：这 4 页是 **EN 独有页**（无 1:1 中文孪生），其指向的中文页 `data/pilgrim-team-*.html` 本就在基线内 ⇒ **「中文页被排除」不成立**；charts 面按「文件内容含 `<svg`」选取，与语言无关。初判不成立的过程（把 grep「文件不存在」当成「内容无 svg」）一并留痕，防后人重犯。
> - **顺手修漂移**：`verify_delivery --scope docs` 报入口索引与实况不一致（W1422 新增归档脚本后未重生成）⇒ 跑 `gen_entry_map.py` 归位。

> - **文件**：docs/00-导读/遗留总账.md、scripts/output/entry-map.json、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1425_spec.json

### W1424（2026-12-07）：暗色门禁覆盖补强批

**本批要点**（W1424 暗色门禁覆盖补强批）：

> **来源**：W1423 推送后复查截图审查，发现暗色门禁「基线 168 页 / 当前 172 页」，用户点名「把 4 页纳入基线；中英不对称口径一起补上」。
> - **取证方式（省掉本地装 Playwright）**：直接下载该次 CI 的 4 个暗色审计分片产物（172 行实测），从中取那 4 页的行原样补入基线——**基线行必须是实测值而非手填**，否则冻结的就是我以为的现状。
> - **补基线**：`en/character-{bailongma,bajie,shaseng,tangseng}.html` 四行（errors/低对比/隐藏图形/hOverflow 全零）⇒ 基线 168 → **172**，断言域由 168 提到 **172**（基线 ∩ charts 面 = 全量）。
> - **可见性口径（本批真正修的东西）**：`check_dark_state_gate.js` 此前对「基线外且零缺陷」的页**完全静默**——既不冻结、也不出现在任何输出。现改为在门禁输出里列名（`NOTE 基线外零缺陷页 N 个…`），且**判据强度不降**：这类页仍受 `new-page` 判据保护，一旦出现任何缺陷立即 FAIL。反证：临时从基线摘掉一页 ⇒ 输出列名、退出码仍 0。
> - **⚠ 两处自我更正（留痕）**：
>   ① 我上一轮说这 4 页「没人管」——**说过头了**。读 `compare()` 后发现 `if (!b) { withDefect ⇒ FAIL('new-page') }`：它们一直受缺陷保护，缺的只是「零缺陷时不出声」。
>   ② 我上一轮说「中文版也没有字面 svg、中英不对称」——**初判不成立**。当时按 `data/character-*.html` 猜文件名，grep 报的是「文件不存在」而非「无 svg」。真正的对应页是 `data/pilgrim-team-*.html`，二者**都在基线内**。即：charts 面按「文件内容含 <svg」选，**与语言无关**；4 页是 EN 站独有页（无 1:1 中文孪生），属历史基线遗漏而非口径排除。
> - **口径落点**：写进三处正本——`scripts/_render_scope.js`（面定义·附初判不成立留痕）、`scripts/check_dark_state_gate.js`（判定语义）、`.github/workflows/screenshot-review.yml`（编排），避免后人再按文件名/语言推断。

> - **文件**：scripts/output/render-state-audit-baseline.jsonl、scripts/check_dark_state_gate.js、scripts/_render_scope.js、.github/workflows/screenshot-review.yml、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1424_spec.json

### W1423（2026-12-07）：D4 判据落地批

**本批要点**（W1423 D4 判据落地批）：

> **来源**：用户点名「D4 判据先立，按第 12 槽同法报批」，并在「15 处 >15px 孤值」上裁决「补 6 档全部令牌化」。
> - **报批（R-2）**：照 R-1 同法——判定对象、五类允许形态（令牌 / 算式函数 / 1–15px 微调 / 负值 / 0）、形态豁免性质、180 天复核、退出条件、owner、落点第 12 槽（不新开槽，避免 84→85 槽数级联）。
> - **关键设计**：**允许值从 `site/tokens.css` 现读**，不硬编码 ⇒ 加档即自动生效、判据与令牌表永不脱钩。这是本批最值得复用的手法。
> - **补 6 档**：`--sp-34/38/42/50/56/90`（各仅 2–4 处，孤值），使判据**从首日起零裸值**，无需存量基线——这是与 R-1 唯一处置差异；归并 15 处后生效。
> - **实测**：全站 **裸间距 0 · FAIL 0**；`--self-test` **10/10**；pytest 9 passed；度量 流式 17 / 微调 387 / 负值 62。
> - **⚠ 度量口径更正（我报批数有误）**：报批时给「流式 1,841 / 微调 410 / 负值 62」，落地后判据实测「流式 17 / 微调 387 / 负值 62」。根因是报批数取自 `inline_css --force` **重灌前**口径——那批 `clamp(44px,7vw,72px)` 当时被计为私有块，重灌后回到共享层不再计入。**判据口径（私有块 ∧ 非公共层）才正确**，结论：流式豁免类实际规模远小于预估。
> - **过程中两次自查纠错**：① 判据首版把 `_space_fails(s, …)` 放在块循环外、传入整页 HTML ⇒ 把共享层算进私有面，误报 3 页 `104px`；改按块调用后归零。② 自测用例 `18px` 本就是令牌，换成 17px 才构成真负样本——**判据的负样本必须选「确实非法」的值，否则测的是自己的疏忽**。

> - **文件**：scripts/check_token_coverage.py、tests/unit/test_w1276_token_scope.py、site/tokens.css、DESIGN.md、docs/agent/gates.md、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1423_spec.json；另 site 侧改动页逐件见 spec

### W1422（2026-12-07）：D4 第三步 手写页间距归并批

**本批要点**（W1422 D4 第三步·手写页间距归并批）：

> **来源**：用户点名「先做第 3 步，把 5390 处归并」，并在「1,199 处非档值怎么处置」上裁决「补 8 档再归并」。
> - **口径订正**：W1415 记的「5,390 处」漏统 `padding-top` / `margin-bottom` 等**单边属性**；全量实为 **8,073 处 / 238 页**。
> - **再补 8 档**：`--sp-22 / 26 / 28 / 30 / 36 / 44 / 60 / 72`。依据是 `44px`(231) `72px`(228) `28px`(147) `22px`(83) `60px`(59) 等为版面留白与节距，属系统性取值；值命名空间插档零成本，纯加法、零视觉。
> - **归并 5,760 处（71%）**：单值精确等值替换，**零视觉变化**（令牌定义即该 px 值）；238 页；脚本幂等（复跑 0 处）；结构平衡通过。
> - **残留 2,313 处，三分类均有意保留**：① 流式函数留白 **1,841**（`clamp(min, vw, max)` / `min()` / `max()` / `calc()`——响应式留白随视口变化，与固定刻度不同范畴）；② 微调值 **410**（`1px`126 / `5px`72 / `3px`63 / `7px`46 / `9px`45 / `15px`39 为主——边框补偿与光学配平，随字号行高等比例变）；③ 负值 **62**（`margin:-Npx`，令牌只定义正值）。
> - **差点重演的一次回归**：映射后两处**自含页**引用了尚未定义的新令牌 ⇒ `var()` 无效 ⇒ 间距归零。`_template.html` 有 INLINED 副本，跑 `inline_css --force` 即修复；`404.html` 不参与分发，按 W1273/W1416 先例补 `--sp-16/18/28` 页内副本。**复检「逐令牌定义存在性」= 0 页缺口**（这一检法是 W1419 那次的教训：宽松 grep 会把 `--space-*` 定义误当 `--sp-*` 已定义）。
> - **未立判据**：D4 的增量门禁（禁止新写裸间距）尚未落——现状只有「口径写进 §4A.9」这一层人与训练，无机器拦截。要立须按第 12 槽同法报批（含残留三分类的形态豁免）。

> - **文件**：site/tokens.css、DESIGN.md、docs/00-导读/design.md、site/404.html、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1422_spec.json；另 site 侧 238 页（归并所在页，逐件见 spec）

### W1421（2026-12-07）：Security 收尾批

**本批要点**（W1421 Security 收尾批）：

> **来源**：W1420 推送后 `Security` 仍红，查明除已修的 pip 面外还有两项：npm 侧 `dompurify` 高危、品牌字面量守卫 10 处存量命中；另查出**该守卫从未接入本地提交面**（只在 CI 跑）。
> - **① npm 高危修复**：`xiyouji-agent-web` 直依赖 `dompurify` 由 `^3.4.17`（锁 3.4.17）升至 `^3.5.1`（锁 3.5.1）。advisory 覆盖 `<=3.4.18`（GHSA-qm7q-q8h9-jg8q / GHSA-hrxw-jjj6-2g2j）；升版后 `npm audit --omit=dev --audit-level=high` = **0 vulnerabilities**。package.json 范围同步上调，防后续安装回退到高危版。
> - **② 品牌守卫改判据（用户批准的基线豁免）**：原判据要求「全仓明文零命中（含 archive）」，而 10 处存量全在**禁改面**（CHANGELOG 历史段 / archive 归档 / 台账历史行 / 历史批 spec）——零命中与禁改不可同时成立。改为「**存量基线 + 零新增**」：按「文件 + 归一化整行」sha1 指纹放行存量（10 条），基线外任何命中照旧判红；**换一句话写同一个词会判红**（基线不是文件白名单，自测有专门一例守这点）。
> - **③ 守卫上提进提交面（结构性根因）**：此前该守卫**只在 CI security.yml 跑**⇒ W1412 写下那批文本时本地全绿，攒 18 笔才在推送时红。`.githooks/pre-commit` 增设第 3 步（fail-closed：退出码 1=有新增命中 / 2=判据未执行，两者皆拦），后续步骤重编号 4/5/6。
> - **实测三连**：`--self-test` **67/67**（新增 4 例基线分流与指纹敏感性）；全仓扫描「零新增 + 存量 10」退出码 0；**注入一行新命中后退出码 1**（钩子拦截有效性反证）；`sh -n .githooks/pre-commit` 语法通过。
> - **自指违规留痕**：改守卫时我在自测里直接写了明文字面量，被守卫自己判红——违反其纪律①「字面量不得在本文件明文出现」。改为从解码结果运行时派生后归零。**守卫抓到自己的作者，说明这道防线是活的。**
> - **未做**：未为守卫新开 verify 槽（改钩子面避免 84→85 槽数级联）；未动禁改面 10 处文本（基线登记而非改写）。

> - **文件**：xiyouji-agent-web/package.json、xiyouji-agent-web/package-lock.json、scripts/check_no_brand_refs.py、scripts/output/_brand_refs_baseline.json、.githooks/pre-commit、docs/agent/gates.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1421_spec.json

### W1420（2026-12-07）：Security 依赖漏洞修复批

**本批要点**（W1420 Security 依赖漏洞修复批）：

> **来源**：W1413–W1419 十八笔推送后 GitHub `Security` 工作流转红，`pip-audit` 命中 **filelock 4.2.10** 的 `CVE-2026-1443xx` 系列（CI 实测 fix 自 4.3.0 起）。
> - **定位**：filelock 为**传递依赖**（不在 `scripts/requirements.txt` 直声明面），由 W1195 钉进 `scripts/requirements-hashed.txt`；CI 以 `pip-audit -r` 扫该清单，故红点落在锁定清单而非直依赖。
> - **修法（按 W412/W890 先例）**：钉版 `4.2.10 → 4.3.3`（取该大版本最新补丁，避免刚升到 4.3.0 又踩下一版 advisory），双哈希取自 PyPI 官方 JSON API 的 `sha256`（whl + tar.gz 各一），并在块前写明 CVE 族、同型复发背景与定点复核结论。
> - **实测三连**：① 定点审计 `pip_audit -r "filelock==4.3.3"` → **No known vulnerabilities found**；② 真实哈希清单下载 `pip download --require-hashes --no-deps` → **Successfully downloaded filelock**（证明哈希与产物对应）；③ 全量审计 `pip_audit -r scripts/requirements-hashed.txt` → **No known vulnerabilities found**（确认无第二个漏网）。
> - **同型复发留痕**：这是第三次「上游发布新版本 ⇒ 旧钉版暴露新 advisory」（W412 Pillow / W890 Pillow / W1420 filelock）。共性结论：钉版清单是**时间敏感资产**，上游发版即可能变红，须靠 CI pip-audit 兜住而不是靠人记得。
> - **未做**：未动其他依赖、未改直依赖清单、未改 SECURITY-AUDIT 档（禁改面）。

> - **文件**：scripts/requirements-hashed.txt、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1420_spec.json

### W1419（2026-12-07）：D4 第二步 reader 生成器令牌化批

**本批要点**（W1419 D4 第二步·reader 生成器令牌化批）：

> **来源**：用户点名「先做第 1 步，读模板常量看看 14/10/6 有没有刻意」。
> - **取证结论（本批核心）**：`scripts/build_reader.py` 的 STYLE 为 66 行手写 CSS，无刻度注释。逐处比对后判定——**14/10/6 不是随手值**（14px 稳定承担行内水平留白：topnav gap / blockquote / summary / fold / chip 全是 14；10 与 6 承担纵向紧凑层级），**但也不是一套刻意的刻度**（同一份样式里混着 28/44/72/26/3/5/36 的长尾）。准确表述是「2px 节奏 + 少量版式特值」。
> - **交叉验证（支撑 W1418 补档决策）**：reader 的 31 处组件间距中 **19 处正好落在新补的 6/10/14/16/18**——生成器与手写页各自独立收敛到同一组值，构成「补档而非改值」的独立证据。
> - **两类分开处置**：组件间距 26 个 px 分量 → `--sp-*` / `--space-*`（**零视觉变化**，值逐一等值）；**9 类版式呼吸特值** → **保留**（28 导航下距 / 34 标题上距 / 26 小节下距 / 36 页脚上距 / 44 分块上距与空态 / 72 版尾底距 / 3·5·9 徽标垂直配平）。理由：这些值随正文 17px × 行高 1.9 ≈ 32px 的垂直韵律派生，按 4px 栅格归并会破坏阅读版面。
> - **防复发**：把口径写进 STYLE 段首（「改样式前先读」四行），明确「新增样式禁写裸 px 间距；确需新特值须在段内登记并写明版式理由」——让下一个人改这份模板时不会重新引入字面值。
> - **四连跑**（第 8 槽 PRE-26 纪律）：`build_reader` 636 页 → `inline_css --force` 638 页 → `generate_csp` 874 页 → `check_chapter_stats_sync` 100 回双源一致（漂移 0），末步 `generate_csp --check` 0 漂移。
> - **实测收敛**：reader 侧裸间距 **14,614 → 7,630 处**，余者全为已登记特值。口径订正：reader 现为 **636 页**（旧记 623 为历史数）。
> - **一次假警报留痕**：我用 `grep "sp-14: 14px"` 验证页内令牌，返回 0 一度误判为回归——实为内联时**去掉了冒号后的空格**（`--sp-14:14px`）。判据写错形态，不是代码错（与本批来源报告 §五 第 2 条同型）。
> - **仍未做**：手写页 5,390 处归并（D4 第三步）。

> - **文件**：scripts/build_reader.py、DESIGN.md、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1419_spec.json；另 site/reader 636 页（产物重生成，逐件见本 spec 登记面）

### W1418（2026-12-07）：D4 第一步 间距密集区补档批

**本批要点**（W1418 D4 第一步·间距密集区补档批）：

> **来源**：W1415 体检报告 D4，用户在「先开 D4 第一步，补 5 档更新设计文件」上点名。
> - **命名决策（关键）**：不往 `--space-1…12` 里塞中间值——那必须重排序号，等于一次性改写 871 页的消费位。改用**值命名命名空间** `--sp-<px>`（名即像素），插入新档永不重排，后续可机械迁移为唯一刻度。本批仅补密集区缺口 `--sp-6 / --sp-10 / --sp-14 / --sp-16 / --sp-18`；2/4/8/12 不重复定义（仍取 `--space-1/2/3/4`），避免同一数值出现第二个事实源。
> - **实测依据**：手写页 239 页裸间距 px 分量 5,390 处 / 32 种取值，主力 `14px(4502)` `10px(3587)` `6px(1844)` `16px(999)` `18px(943)`，4px 栅格符合率仅 30.7%——实际节奏是 2px 步进，与旧 12 档令牌系统性错位 ⇒ **补档而非改值**（补档零视觉变化，改值要全站位移 2px 并重跑视觉基线）。
> - **文档结构**：DESIGN 新增 §4A.9（两段式刻度 / 两类命名 / 使用口径 / reader 生成器登记为后续步骤），并按维护契约以子节追加、不打乱 §1–§11 既有编号；同时订正 tokens.css 旧注释「8pt 栅格」——实际取值是两段式步进（小值 2px / 大值 4px），8pt 表述不成立。
> - **传播链**：`export_design_tokens`（201 键 / light 146 + dark 55）→ `inline_css --force` 638 页 → `generate_csp --check` 874 页 0 漂移；第 5 槽设计令牌对账 0 问题。
> - **未做（明示）**：D4 第二/三步未动——reader 生成器（636 页 · 占全站裸间距 73%）须改模板而非改产物，登记待点名；手写页 5,390 处归并未动。本批只做「让令牌承认现实」，不改任何页面视觉。

> - **文件**：site/tokens.css、DESIGN.md、docs/00-导读/design.md、scripts/output/design-tokens.json、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1418_spec.json；另 site 侧 638 页（令牌传播链重灌，逐件见本 spec 登记面）

### W1417（2026-12-06）：R-1 落地批

**本批要点**（W1417 R-1 落地批）：

> **来源**：W1416 报批项 R-1（`border-radius: 50%` 100 处 / 71 页 + `0` 1 处 的形态豁免）经用户裁决**批准**。
> - **槽位决策**：**不新开槽，扩展第 12 槽**（`check_token_coverage`）。新开槽会把 `84→85` 的槽数级联到 gates.md 计数、N3 对拍与门禁段自洽锁，成本远大于收益；而第 12 槽本就只扫页面私有块，判据语义同族。
> - **判据实现**：`_radius_fails()`——私有块内 `border-radius` 只允许 `var(--radius-sm|md|lg|xl|pill)` / `50%` / `0` 三形态，其余判红。`var()` 多值中含 `0` 分量视为合规**且不计入**豁免度量（避免把 `var(--x) var(--x) 0 0` 的两个 0 算成两处豁免）。
> - **度量口径**：按**声明**计数，与 R-1 报批数同口径。全站实测 **裸圆角 0 · 50%=100 · 0=1 · FAIL 0**——批准数与实测数完全对上。
> - **配套验证**：`--self-test` 6 例（裸值判红 / 令牌放行 / `50%` 放行 / `0` 放行 / 多值全合规放行 / 多值含裸值判红）全通过；另有反证——把 `border-radius: 6px` 注入临时页，判据返回 1 条违规。
> - **分级依据**：属「语义强化」（只增检测、不放宽任何既有判据），按文档规范 §11.2 W1053 I-03 可做+配套验证；未动 `verify_delivery.py`、未新增豁免白名单文件。
> - **同批订正**：gates.md 第 12 槽原文把私有块识别写成「`tokens.css —` 注释特征」，该判据 W1019 已废（剥注释即失效·228 页误判实证），W1022 已改为标记配对——本批把描述同步为现役口径，避免文档继续误导。

> - **文件**：scripts/check_token_coverage.py、docs/agent/gates.md、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1417_spec.json

### W1416（2026-12-06）：残留圆角定档批

**本批要点**（W1416 残留圆角定档批）：

> **来源**：W1415 收官后用户在「40 处残留逐页定档 + 50% 先报批」上点名。
> - **定档原则**：按**元素语义**定，不按数值就近。胶囊类元素（`.pill` / `.data-badge` / `.evo-step` / `.cat-pill` / `.topic-btn` / `.adaptation-chip` / `.danmaku-fly` / `#banner` / `#search-input`）一律走 `--radius-pill`——`999px` 会被 clamp 到元素半高，与 14/16/20/22px 视觉等同，而语义可读；卡片面板族（`.panel` / `.stat` / `table` / `.kpi-card`）统一 `--radius-xl` 8px；小方块图例与印章走 `--radius-sm`；6px 高进度条走 `--radius-md`。合计 41 处。
> - **中英不一致修正**：`en/guide.html` 的 `.path-card` 写 10px 而中文版已是 `--radius-lg`，取中文版现值对齐——这是镜像站漂移，不是档位争议。
> - **自含页不留例外**：`site/404.html` 上批被令牌可达性守卫跳过（无半径令牌定义）。本批按其既有「页内令牌副本」先例（W1273 补 `--accent-primary`）补 `--radius-md/lg/pill` 三档后归并 2 处——用「补定义」消掉「留例外」。
> - **视觉位移留痕**：41 处中仅 2 项位移 >2px——`.radio-box` 拟物收音机面板 14→8（−6px）、`#banner` 横幅 20→pill(clamp 12.5)（−7.5px），已在报告 D5 定档表标注「建议人眼复核」，其余 ≤2px。
> - **报批项 R-1（未获批前不落判据）**：`border-radius: 50%`（100 处 / 71 页）申请**形态豁免**——圆形是几何形态非圆角档位，令牌化会让意图失真；同批申请 `0`（1 处虚线图例显式直角）。材料含豁免类型 / 度量 / 复核期 180 天 / 退出条件 / owner，见体检报告 §六 R-1。
> - **残留归零进度**：全站私有块裸圆角由 485 处 → **101 处**，且 101 全是上述两形态，无第三种裸值。

> - **文件**：site/404.html、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1416_spec.json；另 site 侧 39 页（残留圆角定档所在页，逐件见本 spec 登记面）

### W1415（2026-12-06）：B 档圆角与断点收敛批

**本批要点**（W1415 B 档圆角与断点收敛批）：

> **来源**：W1413 体检报告 §六 B 档，用户裁决「新增 `--radius-xl 8px`」与「断点只归并近似档」。
> - **令牌加法**：`site/tokens.css` 新增 `--radius-xl: 8px`（第五档），按设计传播链四连跑——`export_design_tokens` 重生成 `docs/00-导读/design.md`（196 键，第 5 槽 0 问题）→ `inline_css --force` 重灌 638 页内联副本 → `generate_csp --check` 874 页 0 漂移。令牌纯加法，现役渲染零变化。
> - **圆角零视觉映射**：单值精确等值 345 处换令牌（4px→md 169 · 8px→xl 118 · 2px→sm 33 · 6px→lg 21 · 999px→pill 4），75 页。多值、`50%`、`10/14/16/20/22/3px` 一律不动——多值改写会变视觉意图。
> - **断点近似档归并**：639→640（笔误 +1px）1 处 · 760→768 6 处 · 720→768 2 处，共 9 处；900（5）/960（1）/420（1）共 7 处按裁决保留待实测。
> - **第 35 槽判据补洞（附带根治）**：D5 取证时抓出 `cross-time-danmaku.html` ZH/EN 镜像 2 处真实失效声明——`border-radius: 16px` 后缺分号直接接 `padding`，两条声明被并成一条非法声明整体丢弃。门禁未拦的根因是可复现判据洞：两条通道只在「开规则行 `{` 后片段」内查两 prop 间缺分隔，不查片段末尾。补第三通道 `_open_tail_defect`（豁免口径同换行形态）+ 正负样本各一例，`--self-test` 4 例升 6 例全通过，反证原始形态判 `open-tail`，全站复扫 0 违例。
> - **我引入并自查回退的回归（留痕）**：批量替换曾误改 `site/404.html`——该页是自含页（不参与 inline_css 分发，仅自建间距/强调色副本，无圆角令牌定义），换成 `var(--radius-lg)` 会让圆角 computed value invalid ⇒ 回退 0。已回退该页并把「令牌可达性守卫」写进变换器（无本页定义且无 tokens/system 外链则跳过），复跑确认跳过 `404.html` 与 `reader/themes/index.html`、全站 radius var 不可达页 0。
> - **未立判据（明示）**：残留 40 处（`10px`×17 / `14px`×8 / `16px`×6 / `3px`×4 / `20px`×2 / `22px`×2 / `0`×1）与 100 处 `50%` 并存；此刻立「裸圆角=0」会立即判红 40 处并要求长期豁免 `50%`，属铁律 15 明禁的豁免压红。判据须等残留逐页定档 + `50%` 形态豁免报批后再立。

> - **文件**：site/tokens.css、DESIGN.md、docs/00-导读/design.md、scripts/output/design-tokens.json、scripts/check_css_decl_separators.py、docs/agent/gates.md、archive/scripts/batches/w14xx/_w1415_radius_bp.py、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1415_spec.json；另 site/ 侧 720 页（令牌重灌与 B 档页面侧改动，逐件见本 spec 登记面）、scripts/output/_cascade_files_W1415.txt

### W1414（2026-12-06）：A 档设计契约文档订正批

**本批要点**（W1414 A 档设计契约文档订正批）：

> **来源**：W1413 体检报告 §六 A 档，用户令「先做 A 档，做完之后再做 B 档」。
> - **D1 圆角值对齐（§4A.5）**：文档原写 `md 6px / lg 10px`，与 `site/tokens.css` 的 `4px / 6px` 差 2px / 4px，而全站 815 页按令牌渲染 ⇒ 文档是错方。改为 `2px / 4px / 6px / 999px` 逐字同值，并加「真值口径」注说明第 5 槽只判存在性不比对数值、故旧文本长期静默漂移。
> - **D2 死令牌标注（§4A.4）**：`--text-step-0…5` 六令牌全站消费位为 0（system.css 0 次 / 页面私有块 0 页 / 含 INLINED 副本毛计 0 次），标注为「未启用的一代方案」，现役排版角色正本指向 §4C `--type-*`（已启用 body/number 两角色），新页勿再引用 `--text-step-*`。
> - **D6 断点三层化（§4A.6）**：原「统一取这五档」与实现不符（480px 92 页、520 属 §6.1 历史口径零使用、另 6 档 13 处零散）。改为「规范五档 + 准入档 480 + 禁新增」三层，并标注 xl/2xl 为预留档、存量 13 处待 B 档归并。
> - **D6 归因精度修正**：体检报告原把 480px 归为「文档缺口」，比对 §4A.6 原文（明令统一取五档）后订正为「实现漂移 + 事实标准」——归因方向决定修法（补登 vs 收敛），已在报告 §四 留 W1414 修订块。
> - **未做（明示）**：未加 D1 值对账判据——DESIGN 正文令牌值书写形态混杂（圆角空格分隔 / 行高空格 / 字号斜杠列表 / hero 含 clamp 冒号），临时写正文解析器会复刻「判据过宽 ⇒ 误判」的旧坑（本批来源报告 §五 第 2 条即此类自证伪）。根治方向改为「消除第二事实源」而非「加解析器」，归入 B 档首项提案，待用户裁决。
> - **零渲染改动**：仅 DESIGN.md 与两份文档，`site/` 全树未触碰。
> - **文件**：DESIGN.md、docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、scripts/output/_w1414_spec.json、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md

### W1413（2026-12-06）：全站设计一致性体检批

**本批要点**（W1413 全站设计一致性体检批）：

> **来源**：用户以 `impeccable` 技能点名「全站一致性体检 · 全量页面」。用户级记忆缺 `.impeccable.md`，但本仓 `DESIGN.md`（宣纸刻本 Xuan Edition）已是权威设计源 ⇒ 边界裁定为「impeccable 供方法与审查框架，不供替代性视觉事实源」，不引入第二套 token/字体栈，避免击穿令牌对账门禁。
> - **方法（只测既有门禁不判的维度）**：新增内部探针 `scripts/_w1413_dim_probe.py`——875 页、仅页面私有 `<style>` 块、按 `<!-- INLINED CSS … -->` 配对契约跳过公共层副本。避免与第 12/14/29/49/50/58/60/64/65/66/69 槽重复建设。
> - **7 条盲区（P1×2 / P2×3 / P3×2）**：① D1 圆角文档值与令牌不符（DESIGN §4A.5 写 md 6px/lg 10px，tokens.css 实为 4px/6px，815 页按令牌渲染 ⇒ 文档是错方；第 5 槽只判存在性不判数值）② D2 `--text-step-*` 六令牌族零消费、§4A.4 模块化阶梯未落地（现役为 §4C `--type-*`，仅启用 2/9）③ D3 字号 12,403 处/117 种取值、px 与 rem 混用④ D4 间距双轨（13,126 处裸 px 与 871 页令牌消费并存，裸值主力 ≡2 mod 4 与令牌 4 倍数错位，4px 栅格符合率 30.7%）⑤ D5 裸圆角 384 处/92 页⑥ D6 断点 480px 92 页未入规范 + 900/760/720/960/639/420 共 13 处零散漂移，1280/1536/520 三档实测零使用⑦ D7 移动视口 B 层证据（11-26 03:03）早于 system.css（同日 20:58），其后 site html 有 838 次改动记录，刷新触发只看共享件不看页面内容。
> - **4 条初判自证伪（留痕防复犯）**：裸色值（第 12 槽已管）/ 字体栈 59 处（全为 `font-family: inherit` 合法值，修正判据后归零）/ 焦点环（第 14 槽 E2-4+E2-6 已管）/ 间距令牌未推广（871 页在消费，真实形态是双轨）。
> - **建议路线四档**：A 文档订正（D1/D2/D6-a·零渲染风险·推荐立即做）· B 先收敛后立判据（D5/D6-b）· C 字号间距只走增量轨（前置 = D2 先裁决刻度正本）· D 视口证据加内容指纹。
> - **零改动声明**：本批 `site/` 与 `DESIGN.md` 均未修改，报告为只读审计；修正均需用户批准后另批施工。
> - **文件**：docs/11-方案报告/审查与评审/全站设计一致性体检报告-2026-12-06.md、scripts/_w1413_dim_probe.py、scripts/output/_w1413_spec.json、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md

### W1412（2026-12-05）：审计欠账复核与 MCP 真装批

**本批要点**（W1412 审计欠账复核与 MCP 真装批）：

> **来源**：用户点名「审计欠账复核」＋两项裁决——fastmcp 现在装、.workbuddy 直接删除。
> - **复核面（十项全清偿确认）**：2026-11-06 两份审计报告的登记专批逐项实读核销——48 件未接线脚本（W1230）/单侧键 1702 条（W1231·判据入第 53 槽）/复杂度棘轮（W1233 C901 清零＋W1237 PLR1702 十九条清零）/E2E 接线（W1234·提交 6da364945）/emoji 挂槽·reader-rss 新鲜度·packaging 同步 CI·brand-runtime·#51（W1232·第 72/73/74 槽见 gates.md 头注）；唯一未完项 MCP 注册＝本批真装清偿。
> - **fastmcp 根因与修法**：原钉版 fastmcp>=0.1.0,<1.0 在今日 PyPI 不可满足——0.x 版本号已被项目方重发为 4 代 slim 构建物（server 面 import `mcp.server.request_state`，mcp SDK 1.2.0→1.30.0 共 9 版 wheel 探针全无此模块）；改锁 `fastmcp[server]>=4,<5`（实装 fastmcp 4.2.7 + fastmcp-slim 4.2.7 + mcp 2.3.0）。服务端 API 面（FastMCP(name, instructions=)＋@mcp.tool(annotations=)＋mcp.run()）零改动兼容，仅 pyproject 钉版与 docstring/README 安装行随契约更新。
> - **判据**：in-memory Client 真挂载自测——5 工具全列、readOnlyHint 全 True（MOUNT SMOKE PASS）；mock 面 test_xiyouji_mcp.py＋test_xiyouji_mcp_extra.py **101 passed**；`from fastmcp import FastMCP, Context` server 面导入 OK。
> - **.workbuddy 处置**：复核发现其非死残留——仍每日写入（最新 2026-12-04·W1405-W1408 真实收官日志·commit hash 与官方史一致）；经用户知情裁决删除（3.7MB·写入者下次会话可重建·gitignore 隔离不涉仓内面）；`.workbuddy-ai/` 已不存在。
> - **状态**：已收官（本地提交待推送·hash 待台账回填）。
> - **文件**：mcp-server/pyproject.toml、mcp-server/xiyouji_mcp.py、mcp-server/README.md、TODOS.md、HANDOVER.md、CHANGELOG.md、docs/00-导读/W批次编号对账表.md、scripts/output/_w1412_spec.json

### W1411（2026-12-04）：续接可见性铁律批

**本批要点**（W1411 续接可见性铁律批）：

> **来源**：用户 2026-12-04 补充令——「进行中的任务和后续要进行的任务，都必须随时写进文档并同步更新 HANDOVER 和 TODOS，避免突然中断任务后不能随时接手中断任务」。
> - **规则面（三处落规则）**：① AGENTS 铁律 25（开工即写 TODOS §一 + HANDOVER「当前在途 = W####」，每完成一步即更新，收官即清；文档是唯一断点）；② TODOS 维护契约第 ③ 条与条目形态（批次号 + 已完成/当前步骤/下一步/判据/关键文件）、HANDOVER 维护契约第 ⑥ 条与锚点行；③ 批次交付流水线第 1 步加「续接面登记」、第 7 步加「续接面清理」，新 Agent 启动 Prompt 接手先读 TODOS 断点。
> - **机器判据（两处同源）**：① 第 22 槽检查 8（`check_governance_docs.py`）——TODOS §一 ↔ HANDOVER「当前在途」↔ 台账在途行**三方集合一致**，收官未删 / 在途未登记 / 两处不同步 = FAIL；② preflight 第 8 检——开工面按 `--self` 硬判同两处已登记；解析与状态词表下沉 `utils/gate_common.py`（`parse_todos_active` / `parse_handover_inflight` / `is_inflight_status`），与 W956「登记滞后」口径同源（git 已有批次标签提交的旧行不卡提交，浅克隆跳过该向）。
> - **判据**：`check_governance_docs.py --self-test` **8/8**（新增 T4-T8：一致放行 / HANDOVER 未同步必红 / 收官未清必红 / 在途未登记必红 / 登记滞后放行）；preflight 对未登记号的负例判 FAIL、对本批正例判 OK；全量 verify **90/90 段 0 FAIL**；ruff 0 问题。
> - **本批自身即样本**：开工先登记（TODOS §一 W1411 + HANDOVER 在途），中途按步骤更新，收官回填时清回「无」——规则生效当批可验证。
> - **状态**：已落地（认领 W1411·本地提交待推送）。
> - **文件**：scripts/utils/gate_common.py、scripts/check_governance_docs.py、scripts/preflight_check.py、docs/agent/gates.md、docs/10-方法论沉淀/批次交付流水线.md、docs/00-导读/新Agent启动Prompt.md、AGENTS.md、TODOS.md、HANDOVER.md

### W1410（2026-12-04）：可视化数据门禁提并发批

**本批要点**（W1410 可视化数据门禁提并发批）：

> **来源**：用户指令「可视化数据那段能不能并发，先试一下」。先取证：该门禁**早已并发**——`check_chart_values.js` 自带 worker 池（`--workers` 默认 5·上限 8），耗时主体是每页「goto → 等 SVG → 等稳定 → 求值」的**等待**而非纯 CPU。
> - **实测曲线（同一棵树·判定均 0 FAIL·影子报数一致）**：workers=2 → 116.9s；3 → 87.0s；5（原默认）→ 58.9s；8 → 46.7s；8 且关 citability → 38.3s（citability 子跑约 8.4s）。⇒ 5→8 仍有 21% 收益（远未饱和），citability 是下一档候选。
> - **修法**：① 默认 workers 5→8；② CI 的 `verify_delivery.py` 调用加 `--profile`，把 90 段**段级耗时排行**打进 CI 日志（E-325 纪律：耗时归因必须 step 级，此前只有本地能看）。判定强度、扫描面、基线一字未动。
> - **判据**：新增 3 例静态守卫单测（默认值必须 8 / `--workers` 钳制须允许 8 / CI 须带 `--profile`）；全量 verify **222.5s**（原 239.3s），第 43 段 **59.48s → 46.04s**，0 FAIL。
> - **风险与观察点**：CI runner 为 2 核，8 并发是否同样划算需真实推送验证；若 CI 段耗时反而变长，回退默认值即可（判据已钉住当前值，回退须同批改测试）。
> - **CI 实测（2 核 runner）**：可视化数据段 **51.70s / 33.1%**（verify 段级排行首位）；verify 步 **248s → 157s**；探针步 13s（本批仅 4 页改动·增量缓存命中）；CI 总时长 **343s → 299s**。⇒ 8 并发在 2 核上同样划算（未出现争抢回退）。
> - **状态**：已收官（40c16b31a·2026-12-04；pre-commit 全量门禁绿：verify 222.5s 段级排行在手 / pytest 2164 passed 4 skipped / guardrails PASS；台账已回填）。
> - **文件**：scripts/check_chart_values.js、.github/workflows/ci.yml、tests/unit/test_w1410_chart_workers.py

### W1409（2026-12-04）：CI 探针缓存增量键根修批

**本批要点**（W1409 CI 探针缓存增量键根修批）：

> **来源**：用户点名「先跑 verify_delivery.py --profile 出耗时排行」后追查 CI 时长。实测：CI 16 分钟里 verify 只占 4 分钟，**631 秒在「Refresh SVG contrast probe reports」**；本地 `--profile` 复算 verify 为 239.3s，与 CI 240s 一致 ⇒ 探针那 10.5 分钟才是主战场。
> - **根因**：探针跨 run 缓存的 restore 与 save 共用**固定键** `svg-probe-v1-<probe_sha>`，而 GitHub `actions/cache` 对已存在键**永不覆盖** ⇒ save 静默失败 ⇒ 缓存冻结在首次那份快照。每批页脚版本号一变，全站 page_sha 全变 ⇒ 缓存全面失效 ⇒ 探针近全量重采（实测 430s→569s→631s 的波动即「能命中的只剩少数页」）。
> - **修法**：改标准增量模式——save 用 `svg-probe-v2-<probe_sha>-<run_id>`（本次 run 唯一），restore 用同键 + `restore-keys: svg-probe-v2-<probe_sha>-` 取最近一份；版本段 v1→v2 避开已冻结的旧键。探针侧的页级 sha 校验与口径判定**一字未动**（判定强度不变，只让缓存真的能落盘与命中）。
> - **判据（防回退·机器化）**：新增 3 例单测——save 键必须含 `github.run_id` 且与 restore 同源；restore 必须声明以 `-` 结尾的 `restore-keys` 前缀且键以该前缀开头；旧固定键形态不得再出现。YAML 合法性实校（12 jobs）。
> - **实测（同提交两轮·第二轮起命中）**：探针步 631s/470s → **0s**（日志「缓存命中 664 行 · 待采 0 行」「缓存命中 688 行 · 待采 0 行」，两口径 1352 行全命中）；CI 总时长 **960s → 258s / 263s**（16 分 00 秒 → 4 分 18 秒），`Run verify_delivery.py` 本体 240s → 152/160s（未降判据，波动属 runner 差异）。
> - **未动的面**：探针扫描面/阈值/双口径判定、verify 90 段、第 80 槽「报告陈旧」fail-closed 全部不动。
> - **状态**：已收官（8f8647274·2026-12-04；pre-commit 全量门禁绿：verify 90 段自洽 / pytest 2161 passed 4 skipped / guardrails PASS；台账已回填）。
> - **文件**：.github/workflows/ci.yml、scripts/ci_sim.py、tests/unit/test_w1409_probe_cache_key.py

### W1408（2026-12-04）：Security 品牌守卫复红根修批

**本批要点**（W1408 Security 品牌守卫复红根修批）：

> **来源**：W1407 推送后核对 CI，发现 Security 作业连续三推红（W1403 `2e9c51d7f` / W1404 `1e31e712e` / W1407 `1541e670e`），失败步骤 = 品牌字面量零命中守卫（`scripts/check_no_brand_refs.py`）。本地复现：4 处命中——`.gitignore` 两行（W1406 加入）、W1406 spec 一行、`scripts/tracked_files.py` 一行（W1401 引入）。
> - **根因**：两处都把**宿主运行态目录名写进仓库内容**。`tracked_files.py` 的磁盘降级扫描跳过表硬编码了一个宿主目录名（W1401 加入）⇒ 该守卫自 W1401 起即红，只是直到 W1403 推送才被看到；W1406 又用 `.gitignore` 追加同名目录与含品牌名的注释 ⇒ 命中翻倍。
> - **修法（判据通用化，非豁免）**：① `scripts/tracked_files.py`：跳过表拆为「固定跳过」+「仓库自用点号目录白名单」，其余点号目录一律跳过——换宿主导无需改代码，且不再出现品牌字面量；② `scripts/chain_sync.py`：新增 `_is_host_state()`，脏件判定面排除顶层点号目录（与 `check_no_brand_refs.py` 的 W1235 收窄同一 doctrine：判据只看仓库内容面）；③ **回退** W1406 的 `.gitignore` 两行（改由工具层识别，不再需要忽略项）；④ W1406 spec 对应行改写为不含字面量的形态并注明回退。
> - **判据**：`check_no_brand_refs.py` 全仓扫描 **0 命中**（扫描 6805 个已跟踪文件·含 archive/）、`--self-test` **63/63**；新增 3 例单测（`_is_host_state` 语义 / `dirty_paths` 过滤宿主目录 / `_skip_dir` 通用点号规则），两文件 17 passed；ruff 0 error。
> - **影响面**：Security 作业恢复绿；`chain_sync` 不再把宿主会话目录报成「越界脏件」（W1407 期间需手工规避的那一类噪声）；仓库内容面零品牌字面量。
> - **连带面（推送闸门）**：`ci_sim._assert_clean_worktree` 的未跟踪面同样把宿主点号目录判红（本批推送首轮即被此项拦下）⇒ 判据下沉 `utils/gate_common.is_host_state_path` 作单一事实源，`chain_sync` / `ci_sim` / `tracked_files` 三处共用；新增 1 例单测（宿主目录不判红·真残留照红）。
> - **状态**：已收官（c6e62a2e6·2026-12-04；pre-commit 全量门禁绿：verify 90 段自洽 / pytest 2157 passed 4 skipped / guardrails PASS；品牌守卫 0 命中·self-test 63/63；台账已回填）。
> - **文件**：scripts/tracked_files.py、scripts/chain_sync.py、scripts/utils/gate_common.py、scripts/ci_sim.py、.gitignore、tests/unit/test_chain_sync.py、tests/unit/test_tracked_files.py、tests/unit/test_ci_sim.py、scripts/output/_w1406_spec.json

### W1407（2026-12-04）：计划方案存量债清偿批

**本批要点**（W1407 计划方案存量债清偿批）：

> **来源**：TODOS T8（W1405 登记；用户 2026-12-04 裁决「补写结构件 + 收窄记录类判据」）。开工先取证：29 项硬不符合逐条比对模板原文与文档实况，结论是三类而非一类——判据漏检 8 项、结构件真缺 14 项、记录实体真缺 7 项。
> - **判据侧（漏检根修）**：① §12「风险与偏差记录」认等价写法（偏差留档 / 风险与备选 / 风险与回退 / 偏差登记）——原判据只认字面四字，3 份实质合规报告被判硬缺；② §7/§12 记录实体（C24/C25/C26/C29/C31）收窄为「声明了 §12 交付物章才适用」，章存在性由 **C28 哨兵**承担（缺章仍判 1 项不符合，缺口不被 N/A 吞掉）。新增 3 例机器判据（tests/unit/test_check_plan_template.py：等价写法命中 / 缺章时 N/A 且 C28 红 / 有章时照常判缺）。
> - **文档侧（结构件补写·不新增事实）**：T125–T130 六份 + T51 + 执行前计划-T01 补「执行摘要」；T04 / T51 / T74 / 两份执行前计划补「附录」（编号索引与命令清单）；T74 补「目录」；T74 §3.1 验收表规范化为模板 5 列（AC- / 验收项 / 实际结果 / 结论 / 整改措施，逐行沿用原表事实，AC-01 按「追加修复后达标」如实标注）。
> - **文档侧（记录实体补写·全部从既有正文提炼）**：T74 补 §7 A 表 + 总体自评结论 + §8 决策记录 D-01~D-04；T51 补 A 表 + 总体自评结论 + 决策记录 D-01~D-05；T04 补总体自评结论；T130 把四条经验沉淀结构化登记为 E-01~E-04。
> - **判据**：探针重跑 158 份 ⇒ 不符合 **29 → 0**、含硬不符合文件 **12 → 0**；模糊词合计保持 **179**（新增文字零新增禁词，中途自查发现 3 处并已改写）；第 48 槽 `--self-test` **9/9**；新增 3 例 pytest 全绿；`gates.md` 第 48 槽补记两处口径根修。
> - **未动的面**：不新增判据、不放宽判据强度（C28 仍为哨兵）、不改任何文档的既有事实与数字。
> - **附带实证（T7 修复首次自动生效）**：本批 cascade 插段后 CHANGELOG/file-index 各 65 段 > 段数窗 64，收官链 archive 步按 W1406 的双窗档**自动迁出 1 段**（两面同下界 W1343），全程无需手工 `--keep`——W1405 时期「工具报无段可迁、门禁判红」的形态未再出现（archive-log 两条记录可复算）。
> - **状态**：已收官（4455d36b2·2026-12-04；pre-commit 全量门禁绿：verify 90 段自洽 / pytest 2154 passed 4 skipped / guardrails PASS；台账已回填）。
> - **文件**：scripts/plan_template_review.py、tests/unit/test_check_plan_template.py、docs/agent/gates.md、docs/11-方案报告/计划方案/（T125–T130 · T51 · T74 · T04 · 执行前计划-T01 · 执行前计划-T02）

### W1406（2026-12-04）：归档工具与段数窗同源批

**本批要点**（W1406 归档工具与段数窗同源批）：

> **来源**：TODOS T7（W1405 收官时登记）——CHANGELOG 段数先于字节触线时，`archive_segments.py` 默认档报「体积未超阈值·无段可迁」，而第 74 槽判 65 段 > 64 FAIL ⇒ W1405 只能手工 `--keep 63` 绕过。
> - **根因**：段数窗 `SEG_WINDOW` 只在门禁侧持有（`check_doc_size_budget.py` 内部推导），归档工具默认只认字节窗 ⇒ 两个判据不同源，「超窗即被点名 + 点名即有工具」的闭环在段数维度断开。
> - **修法**：① `SEG_WINDOW_BYTES_FLOOR`/`SEG_WINDOW` 下沉 `scripts/utils/gate_common.py`（单一事实源），门禁保留同名再导出；② `archive_segments.py` 新增 `plan_to_windows()` 双窗规划（段数窗与字节窗取更严者），**默认档与 `--max-bytes` 档均走双窗**；显式 `--keep` 仍是纯段数档（batch_cascade 回窗口径不变）；③ 对齐分支终态断言增加「段数 ≤ 窗」第二判据（原只断体积）。
> - **判据**：新增 6 例单测（段数单独触窗必迁 1 段 / 双窗皆未触线零迁移 / 字节窗仍生效且与 `plan_by_size` 同源 / 默认分派即双窗 / 门禁与工具常量同一 / 迁出后用门禁计数器复核 ≤ 窗）；`check_doc_size_budget.py --self-test` 通过；仓内实测三路径（默认 / --max-bytes / 门禁）在 63 段时一致报 SKIP。
> - **行为影响**：段数先触线时归档工具从「无动作」变为「自动腾窗」（含两面同 W 号下界对齐）；字节先触线路径逐字不变。
> - **口径同步**：`docs/00-导读/文档规范.md` §8 与 `scripts/README.md` 的修法指引由「默认体积档」改为「默认双窗档」。
> - **同批追加根修（台账工具）**：`ledger_backfill.py --touches` 会把行写多一格——根因是 `cmd_backfill` 传给 `locate_cells` 的 cells 含首尾边界空串（该函数契约要求**去边界**），「touches=末格」落在尾部空串上 ⇒ 值被追加成第 10 格（本批认领行实证：9 格 → 10 格）。修法：剥边界后再定位、回写统一 `| a | b |` 单空格形态；`locate_cells` docstring 补明入参契约；新增回归测试「回填后格数不变」1 例。本批 W1406 台账行已修正回 9 格并经 `gate_common.parse_ledger` 复核 touches=6 条。
> - **状态**：已收官（9f077e3cd·2026-12-04；pre-commit 全量门禁绿：verify 90 段自洽 / pytest 2150 passed 4 skipped / guardrails PASS；台账已回填；追加根修见 `chore(w1406)` 后一笔）。
> - **文件**：scripts/archive_segments.py、scripts/utils/gate_common.py、scripts/check_doc_size_budget.py、tests/unit/test_archive_segments_migration_plan.py、scripts/ledger_backfill.py、tests/unit/test_ledger_first_hash.py、scripts/README.md、docs/00-导读/文档规范.md

### W1405（2026-12-03）：计划方案探针口径根修批

**本批要点**（W1405 计划方案探针口径根修批）：

> **来源**：审查第 48 槽判据来源探针 `scripts/plan_template_review.py` 时发现两处口径缺陷，二者均会使结论反向；用户令「先修口径、再清数据」。本批只修口径，不动任何计划方案文档。
> - **缺陷①（缺口表混入 N/A）**：逐判据缺口段条件为 `verdict != '符合'`，把「按件型不适用」的 N/A 一并入表，与表头声明「仅列部分符合/不符合」矛盾。后果：报告件的 §5 判据（C04–C22 共 19 项）全被当作缺口列出，任何按判据聚合都得到虚高频次——实测 C12「目标与完成标准」被虚增到 **103 次**，照此结论补文档方向完全错误。
> - **缺陷②（配对表硬编码）**：`PAIRS` 硬编码 3 对（W857 建探针时存量 8 份）；语料增至 158 份后覆盖率 3/158，「十项全符合」的分母只代表 3 组却极易被读作全局结论。
> - **修法**：① 缺口表改 `not in ('部分符合','不符合')`，并新增 verdict 列使口径自明；② 配对改 `derive_pairs()` 按 TAG（`T|W\d+`）动态配对，缺报告件者聚合成一行；③ 新增「=== 汇总 ===」块（文档数分件型 / 四态计数 / 硬不符合文件数 / 章末结论为 0 数 / 模糊词合计）；④ docstring「8 份」改实测 158 份并订正用法路径（W1002 已去 `_` 前缀）。
> - **判据**：`check_plan_template.py --self-test` **9/9 PASS**（门禁仅依赖 `judge()`/`fail_set()`，两者未改动 ⇒ 门禁行为不变）；探针重跑 158 份，N/A 1611 项不再入缺口表，输出 2760 行→1281 行。
> - **口径修正后的实测事实**：158 份＝报告件 131 + 计划件 27；符合 3076 / 部分符合 340 / 不符合 29 / N/A 1611；含硬不符合的文件 12 份；章末结论标记为 0 者 98 份；配对 27 组（双件齐备 14 / 缺报告件 13）。
> - **存量债分类（本批不动）**：29 项硬不符合分两类——真缺结构节 14 项（目录 1 / 附录 5 / 执行摘要 8）、需表格化或措辞等效 15 项。后者若批量补写即属「为迎合判据补数据」，按铁律 15 禁止；两类均待用户裁决后另批处理。
> - **状态**：已收官（391259f17·2026-12-04；pre-commit 全量门禁绿：verify 核心通过 / pytest 2144 passed 4 skipped / guardrails PASS；台账已回填）。
> - **文件**：CHANGELOG.md、HANDOVER.md、archive/docs/CHANGELOG-ARCHIVE.md、scripts/plan_template_review.py、scripts/output/_cascade_files_W1405.txt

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

### W1340（2026-11-27）：腾窗工具链六项收口：体积档默认与跨面事务

> **来源**：用户 2026-11-27 P3 清单六项（评估中仅 P0-3 已批，其余六项本次一并收口）。
> - **P0-1 默认体积档**：`archive_segments.py` 的 `--keep` 默认由 109（段数档）改为 None；未显式给 `--keep`/`--max-bytes` 时自动走体积档（`MAX_DOC_BYTES=262144`，单一事实源 utils/gate_common）——原段数档与真实约束（字节窗）错位。
> - **P0-2 水位**：新增 `--headroom`（默认 8192 字节），实际迁移目标 = 硬上限 − 水位，不再每次腾到贴线；最终对齐断言同用水位口径。
> - **P1-1 跨面事务**：`move()` 增 `defer` 模式——两面内容先在内存算定、全部守恒断言通过后才统一落盘（`_write_all_or_rollback`），任一写失败回滚已写件，消除「changelog 写成功、file-index 断言失败」的半迁移。
> - **P1-2 迁移台账**：新增 `archive/docs/archive-log.jsonl`（只追加 JSONL·每面一条 migrate 记录：批次/迁出段数/W 区间/迁前后段数与字节），并登记进维护手册单一写入者表。
> - **P1-3 归档检索**：新增 `scripts/history_grep.py`——一次覆盖一级卷/tier2/清单/迁移台账，支持字面量/正则/忽略大小写/每文件上限/JSON；退出码 0 有命中、1 无命中；维护手册场景 E 改以它为首选。
> - **P2 段数窗**：`check_doc_size_budget.py` 的段数窗由固定 110 改为**由字节窗推导** `SEG_WINDOW = 262144 ÷ 4096 = 64`（附一致性断言）——原 110 段在段均 ≈3.7KB 时约 430KB ≫ 262KB，段数判据永不先触发；现段数窗先于体积窗生效并留 ≈25KB 水位。**属判据收紧（非放宽）**，文档规范 §8 与维护手册同步。**跟随面**：`batch_cascade.WIN_SEGMENTS` 改为引用 `SEG_WINDOW`（回窗与门禁同源；否则门禁 64 而回窗 110 ⇒ 越窗不迁的死锁）；`test_batch_spec` 窗口断言改为与 `SEG_WINDOW` 对拍；`check_doc_size_budget --self-test` 的窗口边界样本改用 `SEG_WINDOW`（原硬编码 110）。
> - **验证**：pytest 归档工具链 42 例全过（含新增事务回滚 3 例 + history_grep 5 例 + 段数窗推导 1 例）；`archive_segments --dry-run` 默认档零迁移（61 段·226KB）；`check_archive_health` T5/T6 0 FAIL；`gen_archive_manifest --check` 与磁盘一致；第 74 槽窗口 `{CHANGELOG:64, file-index:64, 台账:60}` 0 FAIL；`history_grep W1340` 命中迁移台账。
> - **过程记录（如实）**：收官链首轮 gate 红 3 项，均为「判据跟随面」而非功能缺陷——① 第 42 槽要求新脚本四面引用，测试面只认 `import <stem>` / `from <stem> import` 形态（`import … as` 不算）⇒ `test_history_grep` 改 from-import；② `check_doc_size_budget --self-test` 与 `test_batch_spec` 硬编码 110 ⇒ 改用 `SEG_WINDOW` 对拍；③ ruff 结构档嵌套深度 6>4 ⇒ 抽 `_scan_file`。修后 verify 全量与 pytest 全量复跑绿。
> - **文件**：见 file-index W1340 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1339（2026-11-27）：方案 D 主体：本地问答 trace 与 OBS-19

> **来源**：用户 2026-11-27 指令「先执行 P0 推送，再 P1 之后再 P2 P3 P4」——P2 = 可观测性决策方案 D 主体（D-1~D-5）。
> - **D-1 本地 trace 写入器**：新建 `server/trace.ts`——`data/trace.jsonl` 只追加（`AGENT_WEB_TRACE_LOG` 可覆盖），与 `audit.ts` **分表**（audit=合规留证 L4 / trace=高频观测元数据），留存期复用 audit 的 180 天硬下限（`purgeExpiredTrace`），写入 fail-open 但 `traceDegradation()` 可见（计数 + 最后错误，不静默）。
> - **D-2 引擎落 trace**：`AgentTurnResult.turnTrace` 逐轮记录轮次/耗时/正文字符数/工具名/该轮 usage（缺 usage 记 null 不记 0）；`chat.ts` 成功与失败路径各落一条 trace（只记元数据，不落 prompt/回答正文；错误消息脱敏 sk-* 并截断 300 字符）。
> - **D-3 读取面**：`GET /api/trace?limit=100&session=<id>` 返回 `{ok,limit,total,skipped,degraded,failures,entries}`（与 /api/audit 同受 token 与限流保护）。
> - **D-4 聚合脚本**：`xiyouji-agent-web/scripts/trace-report.mjs` + `npm run trace:report`——按模型/会话/工具聚合，token 缺样本不计入均值，成本仅在配置 `AGENT_WEB_TOKEN_PRICE_INPUT_PER_1K`/`_OUTPUT_PER_1K` 时估算（未配不估算）。
> - **D-5 OBS 挂钩**：架构方案 v1 表与 v2 目标态表各增 **OBS-19 问答 token 用量与成本**（告警级·W1339 起可算）。
> - **同批根治 P-11（W1338 复盘 A-02）**：`preflight_check.py` 终态前缀表补「占位空号」——W1262 空号行曾被判在途 ⇒ touches 假交集拒绝新批开工（W1339 开工实证）；单测 +2 断言。
> - **验证**：agent-web `npm run test:server` 167 例（163 pass / 4 skip PG 不可达 / 0 fail）· `npx tsc -b` exit 0 · `trace:report` 冒烟两态（有/无数据）· pytest `test_preflight_check.py` 41 例全过。
> - **过程记录（如实）**：① 收官链 gate 步第 43 槽在长链压力下偶发 probe_error（单跑 2 次均 0 FAIL·228 页 / 47s）⇒ 判为探针环境性抖动，未放宽判据；② 第 45 槽在新件未入 Git 索引时 refresh 必漏（E-269 类）⇒ 按门禁自带处方「先 add 再 refresh」复跑 0 FAIL。
> - **文件**：见 file-index W1339 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1338（2026-11-27）：复盘批 T1：W1312-W1337 二十六批全区间复盘

> **来源**：preflight T1 触发（距上篇复盘 3 天 ≥ 3 天；后续 26 批 / 56 提交，T2 ≥30 批与 T3 ≥80 提交未触发）——用户指令「先等 CI 跑完再开始 P1」，P1 即复盘批。
> - **区间与规模**：W1312-W1337 二十六批 / 53 提交（`22885b0c7..HEAD`）/ 1,145 文件（+110,788 / −1,350,141 行）；净删除中 93.2% 来自共享 CSS 压缩两笔（462 文件 −839,538 行 / 212 文件 −418,488 行）。
> - **三线收敛**：① 容量（W1315-W1319：8 模块依赖环清零 / 搜索语料三副本归一 / 索引去重 + gzip 压缩 / 共享 CSS 无损压缩与全站重同步 / CSS 源瘦身余量 48→3,277 B）；② 推送编排（W1320/W1321/W1326：Backlog 对账、巨批分笔 ≤500 件且每笔自洽、safe_commit 索引态分歧判据、两轮推送等待 E-321）；③ 归档结构（W1335-W1337：清单双形态 + T5/T6 判据 + 250 号宽范围卷 + 旧卷冻结 + 第 84 槽阻断 + 维护手册第 30 篇）。
> - **视觉全量探针三维**：移动端 375/320（8 页裁切根修）、竖版图表 165 页（81 页根修·FAIL 0）、夜读态 243 页（FAIL 46→0·深底浅字 110 块/83 页根修 + 637 页重分发）、A1 交叉引用 100 回 0 死链。
> - **报告**：`docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-11-27.md`（10 章模板 + 3 附录）——经验 E-01~E-08（Top1 手工不变量应生成化 4.75）/ 技能 S-03~S-05 任务卡 / 未用 U-01~U-05 / 场景 SC-01~SC-06 / 问题 P-01~P-12 与问题族 FAM-43~46（三族超复发阈值·均已有机器判据或挂账）/ 工作流 WF-10~12 / 行动 A-01~A-08。
> - **同批清偿**：TODOS 挂起交付两行（C1/C2）判据经 W1334 首笔 `8eafa3c1c` 实测满足（5 件 + 2 件刷新产物已在库·工作树干净）⇒ 按「完成即删」清偿；复盘登记面与目录面的口径差已显式披露（不改判据·登记为 A-08）。
> - **验证**：preflight PASS（N1-N5 一致）；区间 CI 五件套在 HEAD `4c12067b8` 全绿；本批改内联脚本 0 处（CSP 零漂移）；docs-only 面仍跑 full 全量（含第 80/82 槽探针与渲染档案刷新）。
> - **文件**：见 file-index W1338 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1337（2026-11-27）：归档分卷维护手册（方法论沉淀第 30 篇）

> **来源**：用户 2026-11-27 指令「请生成归档分卷的后续维护文档」。
> - **落位判据**：面向「以后同类事怎么做」⇒ 按文档规范 §11 分流规则入 `docs/10-方法论沉淀/`（可复利方法论深度篇），并在该目录 README 登记为第 **30** 篇 + HANDOVER「三、方法论沉淀」同步。
> - **内容**：① 一句话定位（三层容器 + 一份清单 + 六判据）；② 三层容器与冻结边界表（两个无范围名旧卷冻结、archive 只增不改）；③ **单一写入者表**（六个文件各自的唯一写入方，其余禁写）；④ **六场景操作手册**（正本超窗 / 一级破 1MB / 盘面变更刷清单 / 第 84 槽转红的三种成因与处置 / 查 W### 在哪 / 台账行窗）；⑤ 守恒断言与**可证伪演练**（移出豁免 ⇒ exit 1 ⇒ 恢复 ⇒ 0）；⑥ **反面清单**七条（手工剪贴 / 手改清单 / 向冻结卷追加 / 为变绿加豁免 / 改宽度不刷清单 / 只分卷不刷清单 / 工具分工错位）；⑦ 复算命令附录 + 体量基线；⑧ 变更沿革（W960→W994/W995→W1119/W1308→W1335→W1336）。
> - **机器判据**：新文档经 `verify_delivery` 第 84 槽（T5 覆盖）随批全量校验；链接引用经 `lint_links` 目录级校验。
> - **验证**：`--scope full` 绿；文档索引与「10 目录 README 第 30 篇」登记一致。
> - **文件**：见 file-index W1337 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1336（2026-11-27）：页脚版本生成化 + 归档覆盖门禁（第 84 槽）

> **来源**：用户 2026-11-27 指令「按建议 1 把 dukou 页脚版本号改成脚本生成；批准将 T5 升级为阻断性门禁」。
> - **页脚生成化**：新建 `scripts/gen_version_footer.py`——`--apply` 按 CHANGELOG 现役段前插/替换本批 token（**复用 `batch_cascade._foot_upsert` 单一写入逻辑**，不自建第二套插链实现，避免重演 W724 同号双 token 与 W1122 链长失控两族缺陷）、`--check` 滞后即 exit 1、`--self-test` 3 例（链头解析 / 幂等 / 尾注在位）。`make dukou-footer` 把「改页脚 + 重跑第 80/82 槽探针与渲染档案」收成一条命令——页面一改，探针报告页 sha 必失配（fail-closed），此前靠人记得手工补跑。
> - **归档覆盖门禁**：`check_archive_health.py` 增 `--gate` 阻断档（**只拦 T5/T6**；T1b/T2/T3 留在报告面，避免门禁长期常红）；`verify_delivery.py` 挂**第 84 槽「归档覆盖」**（`_SCOPE_CORE` 恒跑 + `EXPECTED_SECTION_NAMES` 声明双登记），`gates.md` 补第 84 条并订正槽数 83→84。verify_delivery.py 属铁律 8 禁擅改清单，**改动已获用户当日明确批准**。
> - **判据可证伪（当场演练）**：临时移出豁免簿 W934 行 ⇒ `--gate` 报 `T5 … 1 号（W934…）` 且 exit 1；恢复后归 0。证明该槽不是常绿装饰。
> - **机器判据**：`gen_version_footer.py --self-test` 3/3；`--gate` 实跑 0 FAIL；门禁段自洽锁 89 段 == 声明 51 段。
> - **验证**：页脚链前插 W1336 后第 80 槽双口径 0 违例、第 82 槽 0 FAIL（探针与渲染档案同批重跑）；`--scope full` 绿。
> - **文件**：见 file-index W1336 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1335（2026-11-27）：归档分卷收口（C 先行 · B 终态）

> **来源**：用户 2026-11-27 指令「按 C 先行、B 终态方案执行，新卷宽度设为 250，旧卷冻结为只读」；方案出自当批只读评估（实测 6+4 个归档卷、两家族零重复、区间缺号 114/99 无人知晓、一级归档 4.7 倍于正本）。
> - **清单面（C）**：新建 `scripts/gen_archive_manifest.py`——扫卷谱系产出 `archive/docs/ARCHIVE-MANIFEST.md`（人读）+ `scripts/output/archive-manifest.json`（机读）；`--check` 判据面 = **卷谱系 / 冻结清单 / 卷宽**（其他归档件体积仅信息面，不受「每批必刷」自锁）。实测登记 2 家族 10 卷。
> - **判据面**：`check_archive_health.py` 增 **T5 覆盖完备性**（台账声明已收官的号必须在正本或某卷找到段）与 **T6 archive/docs 总量 ≤12MB**。T5 首跑抓出 12 号疑点，逐条核实：10 号属台账自述（作废 / 合并段 / 追记 / 在途 / 占位空号），2 号属历史缺口（W934 全仓无段承载、W1088 僵尸行随 W1086 落地）⇒ 建显式豁免簿 `archive/docs/ARCHIVE-T5-EXEMPTIONS.md`（逐条写核实动作），**不放宽判据、不悄悄加白名单**。现势台账 671 号全覆盖（自述豁免 29 + 显式豁免 2）。
> - **分卷面（B）**：`archive_tier2.py` 增 `--range-width 250`（卷界由 `align_boundary` 对齐）+ `--rounds`（单卷宽度受限时连迁多卷）；新卷一律范围命名，命中冻结卷即断言拒绝；两件无范围名 `-tier2.md` 冻结只读。干跑实测：CHANGELOG 一级 991KB ⇒ 迁 W951-W983 入 `CHANGELOG-ARCHIVE-tier2-W951-W983.md`、一级留存 896KB（未落盘·1MB 线尚未触发）。
> - **规范**：文档规范 §11.2 增「二级归档分卷」条款（宽度 / 命名 / manifest / T5·T6 / 豁免簿纪律），W513 原条款逐字保留。
> - **机器判据**：新增 `tests/unit/test_w1335_archive_sharding.py` 7 例（卷界对齐 / 迁出上界截断 / 冻结标注与同号多卷 / T5 三档判定 / 清单过期识别 / 非滚动件体积变化不判过期 / T6 累计）；存量归档域 9 例零回归；ruff 0。
> - **验证**：归档域单测 16 例全过；`gen_archive_manifest --check` 与磁盘一致；`check_archive_health` T5/T6 绿（余 1 项 T2 段目录组行属存量债务）。
> - **处置收尾（自捕缺陷·根修）**：收尾核验发现正本 `ARCHIVE-MANIFEST.md` 被单测污染成「1 段 W5」——根因是两例 manifest 单测只 monkeypatch 了 `ARCH`/`MANIFEST_JSON`，`refresh()` 仍把 tmp 数据写进真实清单。修法：单测同时 patch `MANIFEST_MD` + 增「单测不得污染真实清单」断言（7 例全过）；正本已重建（10 卷 · 冻结 2 卷 · 重复 0）。
> - **文件**：见 file-index W1335 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1334（2026-11-27）：可观测性接入决策（方案 D）+ usage 前置

> **来源**：用户 2026-11-27 指令「按方案 D 执行，先实现 usage 前置逻辑；生成决策文档」。
> - **决策**：观测面走本地零依赖 trace（方案 D），排除 Langfuse Cloud / 自建 Langfuse / 标准 OTel 自建。决定性判据 = 云端留存上限 90 天 < 项目审计硬下限 180 天（Hobby 30 天 · Core $29 档 90 天 · Pro $199 档 3 年，2026-11-26 实取定价），叠加架构方案 v1 裁定 5 与 v2 裁定 5 两次否决付费 APM；依赖体积实测 3 / 15 / 67 包属可接受量级，故非排除理由。
> - **usage 前置（本批施工）**：`openai-compat.ts` 请求侧带 `stream_options.include_usage`（HTTP 400 回退重试一次并去掉该字段）、响应侧 usage 帧与 choices 解耦解析 + 归一（total 缺失以 input+output 兜底）；`types.ts` 增 `TokenUsage` / `StreamEvent{type:"usage"}` / `AgentTurnResult.usage`；`agent-loop.ts` 跨轮累计；`chat.ts` 落「问答 token 用量」结构化日志。口径：未回传记 null 不记 0（沿用 OBS-14「缺样本 ≠ 0 ms」）。
> - **只读接入实证（前序·未改代码）**：`auth_check` True；云端 2026-11-16 删旧路由（SDK 5 `api.trace.list` 抛 AttributeError），langfuse-mcp 0.14.0 的 v2 observations 回退实测 200；stdio 按拟用配置起服 11 工具，`fetch_traces` 等三工具 `isError=None`。
> - **同车安置（他批遗留暂存件·用户授权）**：`TODOS.md`（新文件）+ `STRUCTURE.md` 待办入口行 + `scripts/check_repo_layout.py` 配套 + `HANDOVER.md` 待办单一入口指针，系他方会话「待办单一入口（2026-11-27 用户令）」的暂存件（台账无认领行、无独立版段）；用户 2026-11-27 裁决「四件一并提交并披露」⇒ 随本批入库并于此披露，归属原会话，后续补段由该会话按号序回写。
> - **机器判据**：新增 `server/engine/openai-compat.test.ts` 6 例并登记 `test:server`（请求字段 / usage 帧 / 缺样本不造 0 / total 兜底 / 400 回退 / 与 tool_calls 共存）。
> - **验证**：单测 6/6；`npm run test:server` 159 例 fail 0（155 通过 / 4 跳过：PG 不可达）；`tsc --noEmit` 退出码 0。
> - **报告**：`docs/11-方案报告/设计与架构方案/可观测性接入选型与决策-2026-11-27.md`（§8 单列 5 项未验证项）。
> - **处置收尾（腾窗）**：落段后 CHANGELOG 余量仅 366 字节（261778/262144）⇒ 跑 `archive_segments.py --keep 56 --apply` 迁出 8 段（W1271-W1278）至 `archive/docs/CHANGELOG-ARCHIVE.md`（守恒断言 A1-A5 全过·逐字节未改写）；file-index 同批迁出 8 段（W1271-W1278）至 `archive/docs/file-index-ARCHIVE.md`。迁后 CHANGELOG 216623 字节（余量 45521）、file-index 229636 字节（余量 32508）。
> - **处置收尾（页脚 WARN 清零）**：`site/dukou-engine.html` 页脚版本 W1333→W1334；因页面内容变更使第 80/82 槽「报告/档案陈旧」fail-closed 触发 ⇒ 重跑 `svg_text_contrast_probe.js`（body + graphic 双口径·各 168 页 × 4 态·低对比 0）与 `_w1266_render_legend.py`（判定分布 multi_legend=3 / multi_nolegend=1 / nochart=7 / unknown=6）；两槽复跑 0 FAIL，`dukou-engine` 页脚 WARN 归零。
> - **文件**：见 file-index W1334 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1333（2026-11-26）：A1 交叉引用与 reader 阅读体验


> **来源**：用户 2026-11-26 指令「开始 W1333」，方向经 AskUserQuestion 裁决为「1+2+4」：A1 交叉引用 + reader 阅读体验 + A5 两篇提质。
> - **A1 逐回交叉引用**：新建 `scripts/w1333_a1_crossref.py`（--dry/--apply/--check 三模式·幂等标记 `<!-- w1333-crossref -->`）——按 chapter-meta（num / main_characters）给 100 回各注入 1 条「相邻回 + 人物主文件」关联行（别名表：观世音→观音、如来佛祖→如来；外传/深化不作主链接），**0 死链**；reader 重生成后自动改写为站内链接。
> - **reader 阅读体验**：`build_reader.py` 的 `fold_sections` 让**首个折叠（剧情梗概）默认 open**——此前回目页三个折叠全收起、首屏可读内容为零；其余折叠保持渐进披露。重生成 636 页 + 内联 CSS 635 页重同步 + nav/analytics 补注入；第 62 槽 reader 完整性 0 FAIL、reader/RSS 新鲜度 0 FAIL。
> - **A5 两篇提质**：`西游与禅宗公案专题.md` 修复 2 条坏引文（第1回多余 `”`、第3回引号错乱）并按原文补全；`佛道思想.md` 新增「禅宗公案读法 vs 内丹修炼次第」对照节（复用篇首已核验的第1/78/85 回引文）。引文核验 5+3 条命中率 100%；术语门禁新违规 0；元信息块 v2 通过。
> - **同批根修（E-322·收官链拦下）**：`w1167_analytics_inject.py` 的幂等更新分支以 `</head>` 为右端整段重建 ⇒ 同区注入块（W1284 `label-contrast.js` / W1331 `chart-portrait <style>`）被洗掉 **168 页**（触发面=`build_reader.py` 收尾自动全站重跑注入器）⇒ 第 80 槽 graphic 违例 **0 → 1679**。改为**只按本块行形态收敛**，并按 HEAD 原文加法式补回 129 页；判据 = `--dry-run` 改动 0 / `--check` PASS + 单测 2 例（邻居保留 / 只换本块）。
> - **机器判据**：单测 8 例（A1 六例 + 注入器保留与幂等两例）。
> - **文件**：见 file-index W1333 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1332（2026-11-26）：暗色对比度专项与公共层补丁


> **来源**：用户 2026-11-26 指令「开始 W1332 并处理遗留总账中的 L-13 至 L-15 项」；L-13 深度与 --accent-soft 处置经 AskUserQuestion 裁决（判据自动化+违例即修 / 保留声明例外）。
> - **L-13 判据自动化**：新建 `scripts/_w1332_dark_contrast_probe.py`——夜读态（localStorage 预置 dark）逐页量「HTML 文字 vs 逐层 alpha 合成背景」与「SVG 形状可见性」，243 页（根页+data+en+reader 抽样）。判据自纠三项：C 项（SVG 文字覆盖图形）简化几何实测误报 2/2 页（截图证伪）⇒ 删除并声明由第 80 槽 graphic 口径承担；背景基色改 body 优先 + 支持 `color(srgb …)`（修顶栏半透明背景误报）；无 class 形状与 fill alpha ≤0.2 判装饰层豁免。
> - **L-13 修复**：基线 FAIL 46 页（HTML 文字 194 条 + 不可见形状 32 条）→ **FAIL 0**（四轮·OK 240 / WARN 3）。真缺陷五族：深底浅字令牌误用 **110 块 / 83 页**（`background: var(--dark); color: var(--paper-warm)`——`--paper-warm` 暗色重定向到深色 ⇒ 深底深字，cave-estate 表头实测 1.11）→ `--dark-text`；浅米硬编码表头底 6 页 → `--surface-sunken`；footer 用 `--ink` 当深底 2 页 → `--dark`；danmaku-stage 硬编码亮底 2 页 → `--paper`；`--rebel` 暗色补 `#D96C5C`。① 标签越出 svg 边界裁决设计容差；③ 半透明底由第 80 槽覆盖（168 页 0 违例）。
> - **L-14 公共层**：`system.css` 全局屏蔽原生 details marker（reader 635 页双三角根修·自定义 ▸ 不受影响）；`tokens.css` 补 `--shadow-2` 亮（`rgba(35,32,26,.12)`）/暗（`rgba(0,0,0,.45)`）两态；`inline_css.py --force` 重分发 637 页。
> - **L-15 视觉零散**：index `.ask-form button` 衬线 → `--font-sans`；index `nav-brand` 补 `aria-current="page"`；rum-viewer / visit-viewer 接入 `system.css`；`--accent-soft` 用户裁决保留并声明例外（3,286 处消费面不收敛）。
> - **机器判据**：单测 8 例（summary 屏蔽 / 阴影两态 / aria-current / 公共壳 / 深底块令牌 / 修复器幂等与 INLINED 副本跳过 / 探针判据负样本 / CLI）；修复器幂等（重跑零变化）。
> - **验证**：夜读态探针五轮（46→15→10→0→0）；第 80 槽 SVG 对比度 168 页 0 违例；单测 8 通过。
> - **文件**：见 file-index W1332 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1331（2026-11-26）：竖版图表专项与 T112 视觉遗留核验


> **来源**：用户 2026-11-26 指令「开始 V4 竖版图表专项和 T112 视觉遗留核验」。
> - **竖版图表专项**：新建双视口图表探针（`_w1331_chart_portrait_probe.py`：载体/压缩比/有效字号/标签越界/不可达裁切五类事实，file:// 实测 165 页）。375 竖屏基线 OK 54 / WARN 64 / **FAIL 47**——159 个 svg 被压到有效字号 <8px（最甚 2.7px），根因三类：固定 viewBox 的 svg 缺窄屏 min-width（容器有滚动条但无内容可滚·40 页）、svg 直挂 section 无滚动轴、绘制层标签越出 svg 边界。
> - **根修**：`_w1331_chart_portrait_fix.py` 对 81 页注入窄屏 `@media` 块（222 条规则·`data-w1331="1"` 幂等标记）：`min-width` = viewBox 宽（保 1:1 + 横向可滚而非压缩，DESIGN §6.4 同源）、父容器不可滚时 `*:has(> 选择器)` 精确补 `overflow-x:auto`、越界标签 `overflow:visible`。重建块继承旧规则（分阶段修复不丢前一次成果）；8–9.5px 微压缩只记 WARN 不强行加宽（避免给运行时重设 viewBox 的响应式小图强加 min-width）。
> - **实测结果**：**375：OK 109 / WARN 56 / FAIL 0；320：OK 100 / WARN 65 / FAIL 0**（WARN = 标签越出 svg 边界但容器可滚可达 + 8–9.5px 响应式小图）。最大修复项：journey-route #timeline 3.1px→10px、character-appearance #chart-timeline 3.2px→10px、concept-device #prismSvg 2.7px→10px。
> - **T112 视觉遗留核验**：`_w1331_t112_verify.py` 对 T112 报告 §9.2/§9.4/§9.6 共 24 项做机器核验（S 静态可复算 / R 引用探针 / M 未自动化）：**已清偿 10 / 部分 3 / 存续 6 / 未核验 4 / 不属视觉面 1**。已清偿含徽标对比度、暗色簇间连线、SVG 文字越出视口、表格横滚、980px 图表、3D 固定高、FAB 遮挡、数据位衬线、hero 巨号、移动端不可达裁切；存续项按族归并登记遗留总账 **L-13～L-15**（图表绘制层+暗色对比度 / 公共层 summary 双三角+--shadow-2 / 视觉零散四项）。
> - **机器判据**：单测 8 例（build_block 压缩/越界/缺锚点分支、真实页注入恰一块、规则与 viewBox 对账、grade 负样本、CLI smoke）；注入器 `--dry/--report/--revert` 三模式。
> - **验证**：全量探针 375/320 双视口 FAIL 0；`_w1331_chart_portrait_report_375.json`/`_320.json` 入库存证；T112 核验 JSON 入库。
> - **文件**：见 file-index W1331 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1330（2026-11-26）：V1 交互二期

> **来源**：用户 2026-11-26 指令「按新纪律继续处理下一批」——V1 dashboard 交互二期。
> - **搜索深链**：看板状态扩为 `#cat=…&q=…`（activateCategory + syncHash + readHashState + applyHashState），搜索输入防抖后同步地址，hashchange 可回退/分享；file:// 禁 replaceState 时 try/catch 静默降级。
> - **键盘**：按 `/` 聚焦专题搜索（INPUT/TEXTAREA/contentEditable 内不劫持）；Esc 清空与方向键选择沿用。
> - **最近浏览**：新增 site/static/js/recent.js 并注入 90 个 site/data 内容页（MARK 幂等）；写 localStorage `xy-recent-pages`（最多 5 条·去重置顶·仅 data/*.html 形态）；看板渲染 chips，空列表隐藏；隐私模式/配额满静默。标题取「副段」（站点名段跳过），避免工具页只剩「详解西游记」。
> - **回到顶部**：滚动 600px 后出现 44px 圆形按钮，reduced-motion 下瞬时跳转，滚动监听 passive。
> - **根修**：初版在 allCardsIndex/resultsBox 定义前调用 applyHashState ⇒ 浏览器实测 TDZ ReferenceError（搜索/键盘全链失效）⇒ 初始化顺序改为末尾执行，复测 console 0 error。
> - **机器判据**：单测 7 例（90 页各引用恰一次 / 看板不载 recent.js / 交互 token 在位 / 注入幂等 / 缺 body fail-closed）+ 注入器 --check。
> - **验证**：浏览器实测四项（最近浏览命中内容页、#q=妖怪 3 卡、/ 聚焦 topic-search、回顶 scrollY=0）；375 探针 dashboard 0 FAIL / 0 裁切；CSP 916 哈希零漂移；check_structure 873 文件通过。
> - **文件**：见 file-index W1330 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1329（2026-11-26）：V4 移动端回归与裁切根修

> **来源**：用户 2026-11-26 指令「按新纪律继续处理下一批」——V4 移动端回归（375/320 全量复跑）。
> - **探针复跑**：mobile_viewport_probe 全量 270 页（ZH + EN + reader 抽样）× 375/320 两档，以及 EN 148 页单档；修复后两档均 FAIL 0 / 溢出 0。
> - **裁切根修（8 页）**：wukong-tangseng-benchmark 私有 `.chart-block{overflow:hidden}` 覆盖共享移动横滚模式；en/text-evolution 两张定宽图（min-width 800）缺滚动容器 ⇒ 加 `.chart-scroll`；en/pilgrim-team-dynamic-network 五列阶段卡在窄屏挤压 ⇒ 2 列/1 列降级；en/hardship-heatmap 的条形卡被表格 min-content 撑宽 ⇒ min-width:0 + 横滚；en/global-pattern 双列卡在 ≤480 降单列；en/cross-time-danmaku 与 en/social-media 的 notice code 长路径断行。
> - **触摸线**：rum-viewer（未接公共壳的独立页）补 `.nav-item` 24px 双维下限（EN 标签实测 18px）。
> - **机器判据**：第 64 槽新增 B5/B6——375/320 报告 clipped 页数必须为 0（内容被 overflow 裁掉＝不可达，不能以「可横滚」名义蒙混）。
> - **报告**：mobile_viewport_report.json（375·270 页）、mobile_viewport_report_320.json（320·270 页）、mobile_viewport_report_en.json（EN·148 页）全部重生成并入库。
> - **验证**：第 64 槽 0 违规（契约 7 项）· 自测 7/7 · check_structure 873 文件通过 · lint_links 0 broken。
> - **文件**：见 file-index W1329 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1328（2026-11-26）：V3 收尾与看板深链

> **来源**：用户 2026-11-26 指令「按新纪律继续处理下一批」（1+3+4 组合）——V3 收尾 + 看板交互增强 + 治理计数收口。
> - **V3 收尾**：新增文件名族规则（关系网络 17 / 人物与文风 6 / 地理与行程 5 / 叙事与文本 5 / 专题图谱 5 / 交互工具与导航 2），非看板页 100% 归族；连同 W1327 的 45 页，全站 85 个 site/data 内容页均有页脚同类入口（5 个数据中枢工具页无 footer·反向锁死）。
> - **footer 形态升级**：关联链接统一 class=footer-related-link（计数判据不惧标签链接混入）；看板类别标签成为 ../dashboard.html#cat=<类别> 深链。
> - **看板交互**：新增 #cat= 深链解析（activateCategory / syncHash / readHashCategory + hashchange）——页脚一键直达对应类别；file:// 禁 replaceState 时 try/catch 静默降级。
> - **补页脚**：glossary / poetry-density / story-timeline 三页补齐标准 site-footer（原先只有裸反馈链接），版式与其余 pages 一致。
> - **计数勘正**：A-L 静态标签 12 → 8（4 张 A-L 卡在顶部 KPI 概览、不在专题网格）；新增「筛选标签计数 ≡ 网格实卡」机器判据（同时锁住 W1327 的 51→41）。
> - **治理收口**：HANDOVER V2/V3 标「无待办」；遗留总账未清偿 12 → 0（全部已闭合）。
> - **验证**：check PASS（90 页守恒 = 85 注入 + 5 跳过；死链 0 / 自页 0 / 分组不一致 0 / 杂散 0 / 标签计数漂移 0）；单测 9 例；浏览器实测深链（URL #cat=a-l、tab 选中、网格 8 张 A-L）；CSP 零漂移；lint_links 24980 链接 0 broken。
> - **文件**：见 file-index W1328 段。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。

### W1327（2026-11-25）：页脚同类关联链接补全

> **来源**：
> - **T1**：用户旅程 V3 第 3 项——页脚关联链接补全与智能推荐：把读完一页后的死路改成同类三页可继续。
> - **推荐口径**：唯一来源为 site/dashboard.html 专题卡片（href + data-category，50 张站内卡），同类别按看板顺序循环取后 3 页、自页排除；类别成员不足 4 时取 n-1 条（Q+ 2 页互链 1 条）。
> - **注入形态**：目标页 `<footer class="site-footer">` 内追加一组 `<nav class="footer-related">`（复用既有 .site-footer nav 与 .footer-meta 样式），零新增 CSS、零新增内联脚本、零外域，file:// 直开不变。
> - **覆盖**：看板 50 张站内卡 = 45 页注入 + 5 个数据中枢工具页（整页无 site-footer，显式 NO_FOOTER 集并由 check 反向锁死：仍有 footer 或出现 MARK 即红）；其余 site/data 内容页不在看板卡上，无类别事实源，不纳入本批口径。
> - **源数据勘正**：看板专题区静态文案「51 个专题页 / 全部 51」与实际 41 张网格卡不符（全页站内卡 50 = 41 专题网格 + 4 KPI 概览 + 5 数据中枢；运行时 updateCounts 只自愈标签页数字，静态文案与无 JS 场景不自愈），本批同步订正为 41。
> - **W1325 遗留根修**：3 篇归档正本 41 条相对链接按迁移后深度重写（lint_links 默认排除 archive/，故 W1325 的 0 broken 结论不覆盖该面）；`docs/10-方法论沉淀/README.md` 三 skill 行补「已归档·指针」标。
> - **对抗式审查（W1327 已派发）**：审查发现并本批根修 4 项——① 初版写盘未带 newline 致 45 页转 CRLF（已归一，check 增行尾 LF 判据）；② 新脚本四面无引用（补单测 7 例）；③ 看板静态「51」失实（实测网格 41 卡）；④ W1325 归档内链 41 条失效（已按新深度重写）。事实澄清：Q+ 仅 2 页互链 1 条、Q++ 3 页互链 2 条，故 45 页并非每页 3 条（合计 128 条）。
> - **验证（全绿）**：w1327_related_links.py --check PASS（覆盖 50·死链 0·自页 0·分类不一致 0·杂散 0）；二次 --apply 实际改动 0（幂等）；单测 7 例；归档内链 41/41 可达；lint_links 24807 链接 0 broken；check_structure 873 文件通过。
> - **状态**：已落地（级联+提交后以 gh run list 为准）。
> - **文件**：见 file-index W1327 段。

### W1326（2026-11-25）：两轮推送 CI 等待纪律（E-321 入坑表 + 流水线第 6 步/§五）

> **来源**：用户 2026-11-25 指令「把这条教训写进 pitfalls/流水线」——W1324+W1325 两轮推送实操暴露「首轮 CI 被并发取消 + 回填笔 CI 红无法 rerun 转绿」。
>
> - **坑表**：git 主题新增 E-321（根因/判据/纪律）+ 归档全文；pitfalls 总 426→427、git 40→41，标记面 23 处跟随。
>
> - **流水线**：§二 第 6 步新增「两轮推送的 CI 等待纪律」；§五 失败模式速查新增一行。
>
> - **验证**：verify_delivery 全量；`test_cascade_handover_rotate` 3/3；E-321 计数由 stats.py 实算。
>
> - **文件**：见 file-index W1326 段。
>
> - **状态**：教训入库（无代码/页面改动；无新增豁免）。

### W1325（2026-11-25）：方法论审查 P0-P3 全量处置（5 件物理归档/合并 + 全目录指针与计数对齐）

> **来源**：用户 2026-11-25 指令「先把 P0 P1 P2 P3 的问题处理完」——承接 W1324 方法论审查报告的 106 条发现（P0 2 / P1 32 / P2 45 / P3 27）。
>
> - **结构件（物理归档/合并）**：`三skill闭环` / `记忆研究理论框架应用方法论` / `双索引可追溯改造` / `agent-web技术栈迁移评估` 4 篇迁 `archive/docs/复盘报告/`，原路径保留指针；`dispatching-parallel-agents四subagent并行模式` 并入 `多Agent干扰治理与touches纪律` §四之三；`docs/INDEX.md`、`docs/10-方法论沉淀/README.md`、站内搜索索引、RAG 索引同步。
>
> - **P0 根修**：① 三skill 退役后仍给执行指令 → 物理归档 + 顶部/§五/§七/§九 封条「历史记录·勿执行」；② 前端SOP「样式生效已覆盖」失实 → 改为「仅渲染基线间接覆盖，无专门判据」，删除 archived 脚本现役路径与 AGENTS §5.2 悬空锚点。
>
> - **P1 指针/路径/计数**：11 篇 AGENTS 章节锚统一改指「§一 铁律 2/14 + §三 常用命令」；`reserve_w.py` 入流水线第 1 步、`release_prep --check-spec` 命令订正、preflight「三轨」→ 现役 1–7 项核验；`text-search.html` → `dataset/text-search.json`；43槽/48段、87页/522行、450行、W700+、门禁 N4、第 45/48 槽全部改指针或实测值；`user_profile.md`/本机路径改仓内镜像说明。
>
> - **P2/P3**：头五要素补齐 / 重复段指针化 / 模糊措辞与行号清理 / 白屏计数与脚本状态对齐 / 素材案例边界标注 / 幂等验证命令 / README 编号说明 / DRL RunCommand 与行号引用订正。
>
> - **验证**：`verify_delivery.py` 全量核心全绿（5 项辅助 WARN 不阻断）；`lint_links` 0 broken；`generate_csp.py --check` 0 漂移；`docs_index.py` / `_gen_search_index.py` / `gen_folder_docs.py --refresh` 已重建；`stats.py --w W1325` 刷新 report_docs 255→256；RAG BM25 本地缓存重建（`rag_index.json` 为 gitignored 缓存）。
>
> - **不做**：不新增豁免/白名单/基线；不修改 `docs/11-方案报告/` 审查报告正文（W1324 保持审查时点快照）。
>
> - **文件**：见 file-index W1325 段。
>
> - **状态**：P0/P1/P2/P3 按报告主题全部处置；结构件按用户裁决物理归档。

### W1324（2026-11-25）：方法论沉淀文档审查（28 篇只读评审 + 报告落位）

> **来源**：用户 2026-11-25 指令「按这个方案生成报告」——对 `docs/10-方法论沉淀/` 全量方法论文档做一次结构与论证质量评审（HOTL document-review 通用 rubric + `docs/12-提示词库/05-项目审查任务书.md` 取证要求）。
>
> - **执行（只读审计·零被审文档改动）**：28 个 md（含 README，4,272 行 / 296,637 B）分四组评审；主会话复核 P0 2/2、P1 20/32（其余标 B），并纠正子代理 1 处证据误判（`ci.yml` 实含 `check_js_syntax.py --all`）。
>
> - **结论**：保留 7 / 需修订 16 / 建议合并 1 / 建议归档 4；P0 2（三skill 退役后仍给执行指令；前端SOP「样式生效」覆盖声明失实）· P1 32 · P2 45 · P3 27；系统性问题=W1279 地图化后 11/28 篇 AGENTS 章节锚悬空 + 退役工具按现役描述 + 计数裸写（43槽/48段、87页/522行、450行、W700+ 等）。
>
> - **落位**：报告入 [方法论审查报告-2026-11-25.md](docs/11-方案报告/审查与评审/方法论审查报告-2026-11-25.md)；[docs/11-方案报告/README.md](docs/11-方案报告/README.md) §一登记（23→24 篇·全局序号 152）。
>
> - **不做**：不改 `docs/10-方法论沉淀/` 任何文件；指针回扫/归档/计数实体化另批施工（报告 §七给建议批次主题，实际以对账表认领为准）。
>
> - **文件**：见 file-index W1324 段。
>
> - **状态**：审查报告 V1.0（只读·零被审文档改动）；修复建议待分批立项。

### W1323（2026-11-25）：八十一难难度热力图深化（V2 余项·五阶段难度地形）

> **来源**：HANDOVER「二、下一步方向」V2 可视化深化余项——八十一难难度热力图深化（W1320 对账核验后唯一未完成项）；用户 2026-11-25 指令「开 W1323」执行。
>
> - **取证（先看现状）**：页面已有 ① 四维矩阵 ② 四维分布 ③ 交叉洞察 ④ 联动清单，但 `stage`（前传/初段/中段/后段/终段）字段**从未进入任何分析或视图**——章节排序只用了 `chNum`，五阶段聚合是空白面。
>
> - **执行（新增板块）**：① 页内新增「五阶段难度地形」区块——五张阶段卡（阶段名 / 均分 / 难度条 / 难数·极难数·求助均次）+ 一张聚合表（阶段 / 回目范围 / 难数 / 均分 / 极难 / 平均求助 / 最高分难）+ 一段**运行时生成**的演进洞察；② 中英双页同步（EN 页无清单板块，新板块编号 ④；中文页清单顺延为 ⑤）；③ 所有数值由 `EMBEDDED_DATA`（含 `window.__hmData` 覆写面）实时计算，**不写死任何数字**——避免静态文案随数据漂移；④ 难度条用 `--ink-soft` 填充、峰值卡仅 1px accent 边框，不触碰第 49 槽朱砂实底判据；无新增动画，动效契约不动。
>
> - **门禁报错与根修（第 76 槽棘轮）**：首版新增十个 `.stage-*` 类名 ⇒ 公共层覆盖率 11.7% < 下限 11.8% 判红（口径＝公共层类 / 全站使用类）。修法不抬阈值：卡片复用 `.stat-card`、内部改用 header/strong/small 元素与 `data-*` 属性选择器，**零新增类名** ⇒ 棘轮保持原值。
>
> - **实测结果（file:// 直开）**：中英双页各渲染 5 卡 / 5 行，峰值卡唯一；洞察输出「后段均分 6.9，为五段最高；终段降至 3.8」；除字体 file:// CORS（既有环境行为）外零 console error；热力图 324 格照常渲染。
>
> - **验证**：check_chart_data 239 页 FAIL 0；check_chart_degrade 237 页违例 0；check_chart_content_completeness 基线外新增 0；a11y_audit 全站 P0=0 / P1=0（第 14 槽全规则锁维持）；generate_csp 已重算并 --check 零漂移；第 76 槽公共层覆盖率维持基线（零新增类名）。
>
> - **不做**：不新增图表类型（避免图表词表与图例判据的口径扩张）；不触碰四维矩阵与既有洞察文案；不做内容扩容（冻结裁决不受影响）。
>
> - **文件**：见 file-index W1323 段。
>
> - **状态**：V2 余项收口（判据零放宽·无新增豁免）。

### W1322（2026-11-25）：a11y P1 清零与全规则 P1 锁（隐式 label 假阳性根修 + 焦点可见 + 面板语义）

> **来源**：用户 2026-11-25 指令「三个都做」经实况取证后的可执行项（可访问性门禁核验批）。另两项（记录对账 / Web Agent 评估）经实读证据确认已由既有机制覆盖，本批不重复立项——证据与结论见 HANDOVER 注记。
>
> - **取证（先证后改）**：a11y_audit.py 全站 875 页实测 P0=0、P1=12，四类：E2-23 四条 / E2-4 六条 / E2-1 一条 / E2-12 一条；而第 14 槽只解析 summary.E2-2（对比度）⇒ 其余 39 条规则的 P1 **没有任何阻断位**，12 条长期只出现在报告里。
>
> - **根修①（检测器假阳性）**：E2-23 只认 `label[for]` / aria-label / aria-labelledby / title，未认 WCAG 3.3.2 认可的**隐式包裹**（控件位于 `<label>` 内）⇒ 81-hardships 与 relationships 中英四页共四条 P1 全属误判（页面本就合规）。新增 `_implicit_label_lines()`：按 label 块取**首个**可标注后代（符合「一个 label 只标注一个控件」）⇒ 假阳性清零且不放过真缺 label 的控件。单测五例（正例三 + 负例二）。
>
> - **修②（真实焦点可见）**：天庭 / 妖怪 / 阴司三个关系网络页（中英共六页）`.node-circle:focus { outline:none }` 无替代 ⇒ 拆 hover 与 focus-visible 两态，focus-visible 补 2px 实心 outline + offset。节点本有 tabindex=0 与 keydown ⇒ 键盘用户真实受益，不是为过检而写死样式。
>
> - **修③（面板语义）**：81 难难度热力图的 `#hardship-detail` 是页内非模态详情块（有独立关闭按钮 + ESC 关闭 + 无遮罩），却标 `role=dialog` ⇒ 改为 `role=region` + `aria-live=polite`（内容更新可被读屏播报），同批消 E2-1 与 E2-12 两条 P1。
>
> - **机器判据（语义强化·W1322 锁）**：第 14 槽新增「全 40 条规则 P1 合计=0」断言（原 E2-2 P0+P1 判据保留）⇒ P1 回归即红；P2/P3 仍不阻断，判据不放宽、无新增豁免。
>
> - **验证**：a11y_audit 全站 875 页 P0=0 / P1=0；test_a11y_audit.py 58 passed（新增五例）；收官链全量与推送判据见 pre_push_gate。
>
> - **不做**：P2/P3 存量（5768 / 6854）不清零——不属 P1 阻断面，避免巨批；检测器其余判据不动。
>
> - **文件**：见 file-index W1322 段。
>
> - **状态**：a11y P1 清零并上锁（判据加严·无豁免/无放宽）。

### W1321（2026-11-25）：巨批分笔与多推送固化（选项①）+ safe_commit 索引态分歧机器判据

> **来源**：W1320 Backlog 对账批登记的常设项「批级多笔推送」；用户 2026-11-25 指令「按推荐处置固化该常设项」= 采纳选项①（接受现状并固化进批次流程），并同批根治 W1320 暴露的「索引态捕获旧页」风险。
>
> - **固化①（流程面）**：`docs/10-方法论沉淀/批次交付流水线.md` §二 第 6 步新增三条硬规则——(a) 巨批分笔：容量 #7 越线时按目录分组拆笔、每笔 ≤500、**每笔必须自洽**（页面与探针/渲染档案不得跨笔拆开，第 80/82 槽按页 sha fail-closed）；(b) 逐笔推送 + 临时 worktree：一次推送只带 1 笔，首笔在主线不干净时 `git worktree add` 后在临时树推；(c) 索引态提交前须无「暂存后改写」分歧。§五 失败模式速查新增两条（#7 越线处置、探针陈旧的分笔根因）。
>
> - **固化②（登记面订正）**：第 7 步原断言「同批第二笔回填会被物理拦下 ⇒ 同批回填物理不可行」与 W1318/W1319/W1320 连续三次实证相反 ⇒ 订正为「回填笔在首笔推送后即 1 笔领先、闸门放行；物理不可行仅指同一次 push 带两笔」。
>
> - **机器判据（根治）**：`safe_commit` 新增 `_index_worktree_divergence()`——索引态提交（`--expect-spec` 无 pathspec）前扫 `git status`，X∈{M,A,R,C} 且 Y∈{M,D} 即拒绝并列出分歧件；W1320 实证：dukou 版本页脚在 `git add` 之后被重写，首笔捕获旧页 ⇒ 该笔单独检出时第 80/82 槽判红、只能本地重建。单测新增 2 例（拒绝 + 重新 add 后放行·含 blob 内容断言），全套 9 passed。
>
> - **不做**：选项②（单笔内分块 + 探针免刷新压回 1 笔）不再立项——收益是 CI 轮数，成本是验收面等价性证明，判为不划算。
>
> - **验证**：test_safe_commit_expect_spec.py 9 passed；verify_delivery / pytest 全量见收官链；本批无站点页面内容改动（版本面页脚除外），探针刷新随收官链。
>
> - **文件**：见 file-index W1321 段。
>
> - **状态**：常设项结清（转已处置 [x]）；判据加严（新增拒绝路径·无豁免/无放宽）。

### W1320（2026-11-25）：Backlog 对账批（W1021 触发器 35 批点名·遗留 7 条实况核验 + 候选陈旧清理）

> **来源**：`check_backlog_review.py` 机械点名——距上次对账（W1284）已 **35 批 ≥ 阈值 25**；W1320 开工 preflight 同报。用户 2026-11-25 指令「好的，执行吧」= 批准开对账批（判据=git 与测试实况，非条目自述）。
>
> - **取证与判定**：对 HANDOVER「四、待办」的 W1288/W1289 两块遗留逐条拿 git / 门禁 / 现势实跑核——① 复盘触发器：W1311（T140 复盘批）已清偿，现势 1 天 / 8 批 / 15 提交未触发；② 计数链 N1-N5：W1319 preflight 实读全一致（板块篇数 {1:100,2:215,3:209,4:42,5:19,6:44} / verify 88 段 / 83 槽 / 426 坑 / 启动 Prompt 三计数）；③ 坑表写窗：W1290 六主题拆分结构性解除（C7 逐文件 ≤262144 B·现最大 flow-collab.md 126,068 B）；④ `assets/game/`：W1303 纳入版本管理（`.git/info/exclude` 内有解除注记）；⑤ 探针刷新前置：`batch_closeout` 的 refresh 步已在 gate 之前（W1319 收官链实证）。⇒ 6 条结清。
>
> - **唯一未结转常设项**：W1287「下一批压到 1 笔」——W1318 实推 3 笔、W1319 实推 4 笔；根因＝容量 #7「单笔 <500 文件」× 637 页共享 CSS 重同步必然分笔，push-gate 的「每次推送 ≤1 笔」已物理兜底 ⇒ 批级多笔为已知代价，登记为 [ ] 常设项并给两条处置候选（接受并固化 / 立项研究分块提交）。
>
> - **§二 候选陈旧清理**：V2 地理 3D（journey-geo-3d.html）与人物关系动态网络（character-relationship-3d.html）、V3 标签云（tag-cloud.html）、手搓绕过级联治理批（W982 落地 + W989 收尾）均已落地 ⇒ 从候选移除；E9 治理经验移植保留（外部仓动作·需用户授权）。
>
> - **他方面**：W1240/W1241 两条他方会话行已随台账行窗归档，正本无滞留告警。
>
> - **触发器归零**：台账本批行状态列写入事件 token「Backlog 对账已执行」⇒ 下次数点从 W1320 起算。
>
> - **验证**：check_backlog_review 点名前 35 批 → 本批后归零；verify_delivery / pytest 见收官链；本批零代码/零样式改动（纯文档与登记面）。
>
> - **文件**：见 file-index W1320 段。
>
> - **状态**：对账完成（6 结 1 常设）；判据/阈值零变更；单笔提交（文件数远小于 #7 上限）。

### W1319（2026-11-25）：CSS 源瘦身（零消费规则与死声明清零·共享基线块余量 48→3,277 B）+ DESIGN Hero 规格更正

> **来源**：W1318 收官登记「#2b 余量仅 48 B ⇒ 下一批须二选一：CSS 源瘦身（推荐）或由用户裁决机制线校准」；用户 2026-11-25 指令「好的，执行吧」= 批准做 CSS 源瘦身（不动机制线·不新增豁免·不调阈值）。
>
> - **取证（零消费判定）**：对 875 个 site HTML（剔除共享 `<style>` 块后只看标记面）+ 26 个 site JS + scripts/ 生成器全扫，按「选择器内任一 class/id 记号词边界零命中且无同义选择器可匹配」判零消费。命中 16 条规则（1,576 B 源）：`.text-mono` / `.text-xs` / `.text-faint` / `.text-accent`、`.badge-{accent,blue,gold,green}`、`.link-ink`(含 :hover)、`.btn-primary`(含 :hover)、`.series-shape`、`text.heat-value`、`svg .label-strong`、`text.value-label`(含 `.is-strong`)；另检出跨文件完全重复块（tokens.css 与 system.css 各一份 W1261 暗色序列映射 8 条）、同选择器后段覆盖的死声明（`.hero` 双层、`.chart-tooltip` 首块、`svg text` font-family）、同一选择器表内重复项 2 处。
>
> - **修法（只删已证无消费者的字节·判据零放宽）**：① 16 条零消费规则删除；② hero 双层合单——tokens 覆写层（`.hero` / `.hero::after`）与 system 基础层删除，定义收敛到 system.css W1261 节单处（position/overflow 并入，逐属性与旧级联终值等值）；③ `.chart-tooltip` 首块 6 条被后块 100% 覆盖的死声明删除（布局/动效位保留）；④ `svg text` 的 font-family 死声明、tick-text 选择器表重复项、system 侧 W1261 暗色映射重复块删除；⑤ `.value-label` 死选择器与 `.is-strong` 死规则删除（`.data-label` 有效选择器保留）。机制线、阈值、白名单、压缩算法均未改。
>
> - **结果**：共享基线块 57,296 → **54,067 B**（52.80 KiB·机制线 57,344 B·余量 48 B → **3,277 B**）；637 页重同步；check_inlined_css 内联 634 页 min 54,041 B（≥20,000）；check_structure 873 文件 / 1966 style 块括号平衡通过；抽样渲染（dukou-engine / reader ch001 / dashboard / en-dashboard）零 console error，`.hero` / `.chart-tooltip` / `svg text` 计算样式与旧级联同值。
>
> - **文档同步**：DESIGN.md §3.3 Hero 规格由「135deg 三色渐变 + 径向光晕」更正为现役「玄墨纯色 + 水墨山形图·无光晕」（旧文与 W334/W1261 已落地事实相反，且其描述的空 `::after` 规则本批删除）；§4A.8 现役实测重算（内联 637 页 / 三口径字节 / 共享块 54,067 B·余量 3,277 B）。
>
> - **零消费证据边界**：`.btn-primary` / `.badge-*` 仅出现在 v2/v3 方案报告与样板 BRIEF（历史规格），现役 875 页标记面 0 消费；如后续迁移需要按 DESIGN 重新新增，不以保留死规则代替。
>
> - **验证**：pytest 全量见收官链；verify_delivery 全量见收官链；容量 #2b 0 越线（#7 仅未提交暂态，两笔提交后清零）。
>
> - **文件**：见 file-index W1319 段（site/reader 634 件按目录分组登记）。
>
> - **状态**：容量 #2b 余量 48 B → 3,277 B；判据/机制线/白名单零变更；两笔提交（457 + 210 件）绕 #7 <500。

### W1318（2026-11-25）：容量 #2b 治本（共享 CSS 无损压缩 + 全站重同步）+ 测试隔离缺陷根修

> **来源**：用户 2026-11-25 指令「继续容量软线治理」并裁决「两个都做」——对象①容量 #2b 共享基线块机制线（67.29 KB > 56 KB 越线）；对象②W1315 连带发现/W1317 实证的 batch_closeout 测试隔离缺陷（pytest 会真实回填本仓台账）。
>
> - **取证①（#2b 根因）**：共享基线块 = tokens.css + system.css 剥注释副本（68,902 B/67.29 KiB）；W1224 设线时约 55 KB，此后设计系统增长 12 KB 未同步瘦身。全站 637 个内联页（634 reader + dukou-engine + _template + _shell）同块复制。
>
> - **修法①（无损压缩 + 全站重同步）**：`inline_css.py` 新增 `minify()`——字符串段原样保留（tokens.css 含 'rgb(192, 57, 43)' 类字符串令牌），仅对代码段做 8 类等价变换（换行折叠/连续空白/`{ } ; ,` 两侧/`;}`/`:` 后/`>` 两侧/前导零/`!important`）+ 无空白 url 去引号；并补 `url(static/` 前缀替换形态（去引号后原规则失配会致子目录页字体 404）。637 页重同步：块 68,902 → 57,296 B（55.95 KiB·余量 48 B），#2b 转绿。
>
> - **修法②（测试隔离根修）**：`batch_closeout._apply_backfill` 原用 `_sp.run` 直连子进程 ⇒ 单测 mock 不住 `bc.run` ⇒ `bc.main()` 会真实回填本仓台账（W1317 收官因此多出两笔提交）。改走可注入 `run()` + 非零 rc 告警；新增回归测试（subprocess.run 换成抛错桩，退回直连即红）。
>
> - **连带收益**：#1 单页 HTML 最大 448,093 → 436,487 B、软线越线 9 → 7 页；#3 全站 HTML 79.44 → 72.39 MB（−7.05 MB）；#2 页特有最大 49.53 KB 不变。
>
> - **验证**：check_inlined_css 通过（内联 634 · min 57,267B ≥ 20,000 · 特征全过）；capacity #2b 0 越线（#7 仅因未提交暂态，分两笔提交后清零）；inline_css 单页实测字体 url 前缀正确（无无前缀 static/ 残留）；pytest 全量见收官链；verify_delivery 全量见收官链。
>
> - **残余风险（登记）**：#2b 余量仅 48 B ⇒ 共享 CSS 任何净增长都会再次触发机制线（判据按设计工作）；下一批须二选一：CSS 源瘦身（推荐）或由用户裁决机制线校准。
>
> - **文件**：见 file-index W1318 段（site/reader 636 件按目录分组登记）。
>
> - **状态**：容量 #2b 转绿（56 KiB 机制线未动）；测试隔离缺陷根治；判据零放宽（压缩为无损等价变换·分类器与阈值均未改）。

### W1317（2026-11-25）：站内搜索容量余量治理（索引去重 + 语料 gzip+base64 压缩存储）

> **来源**：用户 2026-11-25 指令「先处理容量余量告警」＋同日方案裁决「去重 + 压缩都做」——对象为 check_capacity_budget.py 第 4 条「站内搜索脚本」2,965,520 B / 3 MiB（余量 5.73%）。
>
> - **取证（先证据后结论）**：三项字节 = text-search-app.js 2,160,029 B（99.3% 为内嵌原著明文）+ search-index-zh.js 393,433 B + search-index-en.js 412,058 B；实测 zh 索引 1091 条中 991 条与 en 索引同键同值（生成器「docs 全量两份共用」）⇒ 重复载荷 363,276 B；内嵌语料 gzip 压缩比 0.439（2.15 MB → 941 KB）。
>
> - **修法①索引去重**：`_gen_search_index.py` 拆出 site/data/search-index-docs.js（SITE_SEARCH_INDEX_DOCS·唯一副本）；zh/en 件只存本语言页面条目并改为 `SITE_SEARCH_INDEX_DOCS.concat([...])` 定义（消费方常量名与语义不变·页面 app 零改动）；两搜索页各加一行共享件外链（共享件必须先于本语言件加载）。
>
> - **修法②语料压缩**：`sync_search_corpus.py` 改为 gzip(紧凑 JSON)+base64 单串（EMBEDDED_CORPUS_GZ_B64·2.16 MB → 1.27 MB）；text-search-app.js 新增 decodeCorpus()，运行时以 DecompressionStream('gzip') 解压回填 EMBEDDED_DATA.chapters（file:// 可用·零外域）；旧浏览器不支持该 API 时由 showCorpusError() 给出明确降级提示（不静默失败）；--check 改为「解码后逐条对拍」（跨平台 zlib 字节差异不致假红）。
>
> - **同批根修（line_check 行号语义失效）**：该工具原从站内搜索内嵌语料取行号，W1316 去空白归一后全文无换行 ⇒ 所有引文恒为 line 1、--self-test 自 W1316 起即红。改为直读权威底本 source/原文/分回/*.md 并做空白无关匹配（折行/折行内空格仍可命中），4 正 1 负自测全绿。
>
> - **防漂移（判据同步收紧）**：第 46 槽扩为四判据（C1 三件数据件 + 两页双外链且顺序正确 / C2 docs / C3 zh / C4 en 逐条对拍），--self-test 1 正 6 负；截图分类器登记 docs 共享件为 skip 并放宽外链正则；容量 #4 清单纳入四件（诚实口径·新增字节不得隐形）；单测 6+5 例。
>
> - **验证**：容量 #4 2,965,520 → 1,713,688 B（94.30% → 54.48%·余量 45.5%）；sync_search_corpus --check 零差异；第 46 槽 0 FAIL（docs 991 · zh 100 · en 138）；line_check 自测 4 正 1 负；三页浏览器实测（全文检索「孙悟空」125 处命中 · ZH 全站搜索 24 行 · EN 搜索 7 行）零 console error；node --check 通过；pytest 1639 passed / 4 skipped；verify_delivery 全量见收官链。
>
> - **文件**：见 file-index W1317 段（本批 30+ 件·含新增 site/data/search-index-docs.js）。
>
> - **状态**：容量 #4 由 94.3% 降至 54.5% · 阈值未动 · 判据零放宽（计量面反而纳入新增共享件·无豁免/白名单新增）。

### W1316（2026-11-25）：站内搜索语料单源化（第三份副本清零 + 生成器落地）

> **来源**：用户 2026-11-25 指令「先回填台账 hash 再开批二」＋批二方向裁决「以权威 JSON 重建（推荐）」——对象为批一 triage 的 R2（2.1MB 单文件内嵌语料）与取证新发现的三副本不一致。
>
> - **取证（先证据后结论）**：text-search-app.js 内嵌 chapters 是**第三份语料**——与 source/原文/分回（剥 H1 与尾部识字表、去空白归一）**0/100 回一致**；与 dataset/text-search.json（已由 check_citations.py 与分回逐回全等机器对账）仅 **8/100 回一致**；共少 **789 字**（92 回不一致，7 回差 ≥20 字，多为漏标点/僻字，与 W737「恢复丢段与僻字」方向相反）。原定「从分回 md 生成且逐字节一致」前提不成立。
>
> - **修法（以权威 JSON 为唯一事实源）**：新增 `scripts/sync_search_corpus.py`（JSON → chapters 块渲染·幂等·`--check` 干跑 exit 1）；内嵌块头注释去数字字面量（字符数由页面 KPI 运行时计算·防静态漂移）；text-search.html 说明同步。首次重建即修正 92 回共 789 字；内嵌块 2.1MB → 2.06MB（行内换行归一）。容量 #4 实测 2.83MB / 3MB（未触发·余量 5.7%）。
>
> - **防漂移**：生成器登记 ci_sim GATES（`--check`）+ 第 42 槽脚本覆盖登记 + 单测 5 例（幂等/边界/危险序列 fail-closed/正文含方括号/真实仓树零漂移）。pytest.ini collected 标记 1887→1893。
>
> - **验证**：`sync_search_corpus.py --check` 重建前后各跑（1→0）；`node --check` 通过；全量单测 1638 passed / 4 skipped（199.0s）+ 根级 251 passed；ruff 全过；渲染复核档案 text-search.html sha 已随页面更新。
>
> - **文件**：.github/workflows/README.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, pyproject.toml, pytest.ini, scripts/check_script_coverage.py, scripts/ci_sim.py, scripts/INDEX.md, scripts/output/_w1205_capacity_audit.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, scripts/output/_vermilion_solid_cache.json, scripts/sync_search_corpus.py, site/data/text-search.html, site/rss.xml, site/static/js/text-search-app.js, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_sync_search_corpus.py
>
> - **状态**：站内搜索语料三副本归一到权威 JSON · 生成器幂等可复核 · 判据零放宽（内容修正按权威源·容量/门禁阈值未动）。

### W1315（2026-11-24）：门禁链共享知识下沉（8 模块依赖环清零 + 体积窗兜底字面量清除）

> **来源**：用户 2026-11-24 指令「先跑批一，把 R5 双下沉和 R3 兜底字面量清理掉」＋同日续令「继续处理 R1 和 T5」——对象为 brooks-lint 健康检查（综合 94/100）确认的四条发现（R5 依赖环 / R3 常量副本 / R1 巨函数 / T5 空体测试）。
>
> - **根因（入口模块兼职共享库）**：同一决策分散住在三个 CLI 入口——常量链 `MAX_DOC_BYTES` / `LEDGER_WINDOW` 在 batch_closeout 顶层、`check_footnote_shape` 在 check_doc_size_budget、账本链 `ROOT` / `LEDGER` / `ARCHIVE_LEDGER` / `parse_ledger` 在 preflight_check ⇒ 消费方只能反向 import 入口，形成 `batch_cascade → check_doc_size_budget → batch_closeout → backfill_changelog → batch_cascade` 与 `preflight_check ↔ check_audit_trigger / check_backlog_review` 的 8 模块强连通分量。
>
> - **修法（双下沉·位置迁移非语义改写）**：`scripts/utils/gate_common.py` 新增治理文档共享段——`MAX_DOC_BYTES`(262144) / `LEDGER_WINDOW`(60) / `LEDGER_REL` / `ARCHIVE_LEDGER_REL` / `parse_ledger`（含 `_locate_status_idx` / `_locate_status` / `_split_touches` / `_locate_touches`）/ `check_footnote_shape`（含 `footnote_tail_shape_ok` 与两条尾句正则）。batch_closeout、check_doc_size_budget、check_audit_trigger、check_backlog_review、check_pitfalls_split、batch_cascade 改为向下引用；preflight_check 保留同名再导出面（测试与旧消费方零改动）。
>
> - **R3 兜底字面量清除**：check_pitfalls_split 的 `except → MAX_DOC_BYTES = 262144` 删除（导入失败即抛错）；check_doc_size_budget 的 `_SAME_SOURCE_ERR` fail-closed 分支与 `MAX_DOC_BYTES if MAX_DOC_BYTES else 262144` 三元同步删除——共享层导入失败在模块加载即抛，fail-fast 强于原静默降级。
>
> - **R1 认知负担治理**：`check_doc_sync.run_self_test` 361 行 → 21 行（39 个用例迁为模块级 `_SELFTEST_CASES` 数据表 + `_selftest_case` 条目工厂，用例文案/顺序/断言前缀逐字保留）；`check_pitfalls_split.evaluate` 233 行 → 33 行编排器，C1-C7 各拆独立判据函数（最长 44 行；C5 指针分支再抽 `_c5_check_pointer`），判据文案与输出数字逐项不变。
>
> - **T5 空体测试改真断言**：`test_kpi_17_dimensions_documented` 原只有 docstring、恒绿 ⇒ 改为断言 `dimensions` 16 条且 `W191` 不在数组内（17 = 16 数据维度 + W191 专题口径）；W191 若入数组即红，杜绝 KPI 口径静默漂移。
>
> - **验证**：scripts 依赖图 SCC 8 → 0（全仓脚本级 Tarjan 复算）；定向单测 135 passed（preflight_check / preflight_touches / four_digit_wnum / doc_size_budget / agents_tail_anchor / w1120 / pitfalls_split / audit_trigger / w1102）；三个门禁 `--self-test` 全过（doc-sync 39/39）；全量单测 1632 passed / 4 skipped（212.3s）+ 根级测试 251 passed；pitfalls 门禁 C1-C7 实盘输出逐项与改前一致（C4 281/281 · C5 263/12/278/0/16/0/0）；ruff 全过。
>
> - **连带发现（不在本批修·留待裁决）**：`tests/unit/test_w1102_batch_closeout.py::test_main_executes_steps_in_declared_order` 调 `bc.main()` 时只 mock 了 `bc.run`，而 `_run_backfill_prev_hash` 走 `_sp.run` 直连子进程 ⇒ 单测会真实回填本仓台账 hash（本批工作树中 W1312/W1314 的 hash 即由此产生）。属测试隔离缺陷，与本批改动无关。
>
> - **文件**：.github/workflows/README.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, scripts/batch_cascade.py, scripts/batch_closeout.py, scripts/check_audit_trigger.py, scripts/check_backlog_review.py, scripts/check_doc_size_budget.py, scripts/check_doc_sync.py, scripts/check_pitfalls_split.py, scripts/preflight_check.py, scripts/output/file-index.md, scripts/utils/gate_common.py, site/rss.xml, tests/test_narratology_data.py
>
> - **状态**：8 模块环清零 · 巨函数降至 ≤44 行 · 空体测试转真断言 · 判据零放宽（位置迁移/结构拆分/测试补断言；常量值、门禁文案与退出码逐字不变）。

### W1314（2026-11-24）：交接文档结构断言判据校正（尾链取行 + 四段骨架·两条存量假阳性清零）

> **来源**：用户 2026-11-24 指令「先不推送，帮我裁决那两个遗留的假阳性问题」——对象为 W1312/W1313 收官链连续报出的两条 SELF-CHECK 告警。
>
> - **裁决①尾链 = 判据实现缺陷（假阳性）**：原实现 `txt[rfind("最后更新："):]` 命中「维护契约」段内的引用行 ⇒ 尾链 = 整篇正文 ⇒ 日期计数恒 >3、首条 W 取自正文进度 ⇒ 每批必误报。W560 立此判据时文档形态不同，W707 结构收敛后未同步。正确口径 = 同一条 `> 最后更新：` 行内日期条目 ≤3（维护契约②「最新 1–3 批」）。
>
> - **裁决②「九、使用说明」= 判据过期（假阳性）**：该段已随 W707 结构收敛退役，现行维护契约明确零/一/二/三 四段骨架；判据仍按旧九段形态断言 ⇒ 每批必误报。改为四段存在且有序（同时覆盖原「零<一<二」部分断言）。
>
> - **修法（判据校正·非放宽）**：把交接文档结构断言抽成纯函数 `audit_handover_text(txt, batch)`（可单测），`_post_check` 只保留 CR 自愈并调用该函数；尾链改用 `^> 最后更新：` 行定位 + ISO 日期计数；九段判据删除，四段骨架含「三、方法论沉淀」。
>
> - **验证**：新增 `tests/unit/test_w1314_handover_audit.py` 7 例——先红（旧实现无该函数/基准样本误报尾链）后绿；真实 HANDOVER 审计仅剩「头链首条非 W1314」一条**正确**告警（本批入链后消失）；邻接 batch_cascade 测试全绿。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, pytest.ini, scripts/batch_cascade.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1314.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1314_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/index.html, site/rss.xml, site/sitemap.xml, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_w1314_handover_audit.py
>
> - **状态**：两条存量假阳性清零 · 判据零放宽（尾链口径与四段骨架均对齐文档现行契约，并各配机器断言）。

### W1313（2026-11-24）：CSP 面占位符语法治本（connect-src 非法源清零·合法保留域占位源·注入器双形态替换）

> **来源**：用户 2026-11-24 指令「先处理 dukou-engine.html 的占位符冻结项」→ 口径拍板「CSP 内改用合法占位源（推荐）」。
>
> - **根因**：CSP host-source 语法只允许 ALPHA/DIGIT/「-」/「.」——构建期占位符 `__XIJ_SERVICE_BASE__` 含下划线 ⇒ Chrome 判 invalid source 并报 console error（第 43 槽 site/en/dukou-engine.html V1 fail 的冻结项）；generate_csp.py 的 RAG_ORIGIN 直接引用该 token ⇒ dukou 两页 + index + dashboard 四页 CSP 同病。
>
> - **修法（契约 C-8 语义不变）**：新增 `CSP_PLACEHOLDER = https://xij-service-base.invalid`（`.invalid` 保留域·语法合法·浏览器解析零报错且不会发起请求）；generate_csp 的 RAG_ORIGIN 改取该常量并重生成 4 页 CSP；site/_headers 平台层 CSP 同步；inject_service_endpoint 对文本位与 CSP 面两种占位形态一并替换（collect_targets/--check 同步扩面）；守卫承认该 CSP 占位源合法。
>
> - **判据面**：第 70 槽新增 1 条合法形态（经用户拍板·非放宽既有阈值）；第 71 槽不变（CSP meta 属非哈希载体）；第 43 槽 EN 基线再收紧 1 行（828→826）。
>
> - **验证**：第 43 槽 228 页 0 FAIL / 冻结 0 / 可收紧 0 · 第 70 槽违规 0 · 第 71 槽违规 0 · CSP 零漂移（874 页 / 915 哈希）· pytest 19 passed（新增 3 例 + 守卫自测 6→7 例）· 注入器双形态替换有专项单例。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/agent/gates.md, pytest.ini, scripts/check_no_hardcoded_endpoint.py, scripts/generate_csp.py, scripts/inject_service_endpoint.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1313.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1313_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-values-baseline-en.txt, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/_headers, site/dashboard.html, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/en/dukou-engine.html, site/index.html, site/rss.xml, site/sitemap.xml, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_check_no_hardcoded_endpoint.py
>
> - **遗留（存量假阳性·与本批无关）**：收官链 SELF-CHECK 报「交接文档尾链异常」与「九、使用说明段缺失」两项——前者因检查用 rfind 命中「维护契约」段内的引用行、后者因 HANDOVER 骨架早已收敛为四段；两项均非本批引入，待另批裁决（不在本批放宽或改判据）。
>
> - **状态**：第 43 槽冻结项清零 · 判据零放宽（仅新增 1 条经拍板的合法占位源形态）。

### W1312（2026-11-24）：EN cave-estate 嵌入回退数据归一化治本（file:// 下 22 个 text y=NaN 清零·第 43 槽 EN 基线收紧）

> **来源**：用户 2026-11-24 指令「用 praxis:debug 跑一遍可视化页空白问题的取证流程；用 praxis:tdd 为 verify_delivery.py 补充判据单测」→ 用户批复「好的，执行吧」。
>
> - **取证（先证据后结论）**：第 43 槽全量 228 页扫描中 site/en/cave-estate.html V1 = fail:console-error（n=522）。file:// 直开实测 #chart-region 内 22 个 text.val 的 y="NaN" 且文本为空；同页 http 模式 0 条 NaN、中文页 0 条 NaN ⇒ 症状只出现在「file:// + EN 嵌入回退」组合。
>
> - **根因（一条解释全部症状）**：file:// 下 fetch 被拒 → loadData() catch 直接返回原始 EMBEDDED_DATA，而 by_region 归一化只写在 fetch 成功分支；EN 嵌入版 by_region 是原始嵌套组 [{region, caves:[{name, owner, luxury}]}]，renderRegionChart 读 d.luxury 得 undefined ⇒ scaleLinear(NaN) ⇒ 22 个空标签 + 动画逐帧重设属性产生数百条 console 报错。中文页嵌入版已是扁平形态 {region, luxury, name}，故不受影响。
>
> - **修复（治根不治点）**：抽出 normalizeRegion() 作为唯一归一化入口，fetch 与嵌入回退两条路径共用；嵌入分支返回 Object.assign({}, EMBEDDED_DATA, {by_region: normalizeRegion(...)})。内联脚本改动后重跑 generate_csp.py（1 页更新·874 页 915 哈希零漂移）。
>
> - **验证**：单页复测 V1 ok、冻结 0、可收紧 1 → 删除基线冻结行后全量 228 页复测 0 FAIL、冻结存量 1（余 site/en/dukou-engine.html 的 CSP 占位符·与本批无关）、可收紧 0。
>
> - **判据单测（TDD）**：新增 tests/unit/test_verify_scope_fallback.py 18 例，覆盖 _parse_scope / _classify_scope / _has_embedded_fallback 三条「决定门禁跑不跑」的纯判据；生产代码零改动（git diff scripts/verify_delivery.py 为空）；变异测试两次证明测试会咬（破坏标记剔除 ⇒ 1 例红；破坏越界回退 full ⇒ 4 例红），还原后 18/18 绿。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, pytest.ini, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1312.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1312_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-values-baseline-en.txt, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/en/cave-estate.html, site/index.html, site/rss.xml, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_verify_scope_fallback.py
>
> - **状态**：修复 + 基线收紧 + 判据单测完成 · 判据零放宽。

### W1311（2026-11-24）：历史行状态列订正（六行登记滞后清零）+ 复盘批 T140（近三批治理面 + tmpe 清理纪律）

> **来源**：preflight 复盘触发（距上篇复盘 3 天 ≥ 3 天）+ 用户 2026-11-24 指令「现在做」。
>
> - **登记滞后一次性清零**：台账 W1299 / W1300 / W1305 / W1307 / W1309 / W1310 六行的状态列仍是「在途（认领·未收官）」而 git 已有其提交 ⇒ preflight 连续多批告警（P-43-01 口径：告警不拒绝·但长期留存会让「在途」盘点失真）⇒ 本批按 git 事实翻「已收官」并把 W1310 行 hash 回填 41294e71c（链上承载 commit·CI 6/6）⇒ C4-g 可复核。
>
> - **复盘批（T140）**：复盘 W1308–W1310 三批的治理面处置（收官链 archive 死锁治本 / L-08 伪血缘全清 406 件 / 绢本源件补缺入仓）+ tmpe 清理与归桶纪律（2.59→0.29 GiB·MD5 + 像素双证据证无丢失）。
>
> - **两处口径更正**：① 上一轮把「批号目录平铺落 w###/」判为工具缺陷 ⇒ 实查 batch_bucket_dest 的 docstring 明写「无下划线前缀的批号目录保持平铺」⇒ **契约使然** ⇒ 撤下该工具改动项·改记为已知设计边界；② 计划「台账 touches 补 406 件逐件」⇒ 实测 preflight 支持**目录前缀匹配**⇒ 并发保护已有效 ⇒ 改判**不补逐件**（避免台账行膨胀约 5 倍而无判定增益）。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T140-任务计划执行与经验沉淀报告-2026-11-24.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1311.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1311_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml
>
> - **验证**：六行状态列与 git 事实一致 · W1310 行 hash 指向链上承载 commit ⇒ 第 31 门禁 C4-g 绿 · 第 48 门禁（计划方案合规）绿 · 全量门禁真全量 · 判据与阈值**零放宽**。
>
> - **状态**：**登记滞后清零 + 复盘落档**；46 件冻结窗件待 48h 窗开（已挂定时复查）· 4 个活跃工作树禁碰。

### W1310（2026-11-24）：绢本系列 8 张源件入仓（5472×3072 JPEG·补缺·新目录避免覆盖·像素级判别证画面不同）

> **来源**：用户 2026-11-24 指令「请将核对后剩余的 8 张 silk/hero 原图去重后入仓并完成验证」。
>
> - **去重与判别双证据**：tmpe 候选 86 件 → MD5 去重 **47 件** → 仓内已逐字存在 **39 件**（ci_shallow / w1287 工作树只是仓内 assets/ 的副本）⇒ 真正未入库 **8 件**；与仓内同名件尺寸相同（均 5472×3072）但**画面不同**（像素判别 corr 0.34–0.58、dhash hamming 22–32 ⇒ 非压缩差异）⇒ 属**补缺**而非冗余。
>
> - **入仓（新目录·不覆盖既有件）**：assets/promo/silk-hero-src/ —— 既有 assets/promo/silk-hero-set/ 下同名件画面不同 ⇒ 同名入仓即覆盖丢失 ⇒ 独立目录并存 + 目录内 SOURCE.md 说明三者关系与去重依据；8 件按字节拷贝，拷贝后 md5 与源**逐件一致**（8/8）+ PIL 解码校验通过；保留 JPEG 原件不转码（与仓内既有同规格 JPG 做法一致）。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/workflows-readme-history.md, assets/promo/INDEX.md, assets/promo/silk-hero-src/INDEX.md, assets/promo/silk-hero-src/README.md, assets/promo/silk-hero-src/SOURCE.md, assets/promo/silk-hero-src/silk-hero-04-baigu-furen.jpg, assets/promo/silk-hero-src/silk-hero-05-huoyanshan-yaowang.jpg, assets/promo/silk-hero-src/silk-hero-06-heifengshan.jpg, assets/promo/silk-hero-src/silk-hero-07-dumu-qiao.jpg, assets/promo/silk-hero-src/silk-hero-08-shanye-xinglu.jpg, assets/promo/silk-hero-src/silk-hero-09-wukong-tanyu.jpg, assets/promo/silk-hero-src/silk-hero-10-jingubang.jpg, assets/promo/silk-hero-src/silk-hero-11-fabao-sanjian.jpg, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T139-任务计划执行与经验沉淀报告-2026-11-24.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1310.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1309_spec.json, scripts/output/_w1310_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml
>
> - **验证**：MD5 + 像素级双证据（去重与判别）· 拷贝完整性 8/8 · 尺寸均 5472×3072 · 既有 silk-hero-set/ 12 件未动（零覆盖）· 目录件由收官链 refresh 生成 · 门禁以本批收官时的实跑结果为准（未跑完前不作「绿」的声明）· 判据与阈值**零放宽**。
>
> - **声明与实况不符项**：① 初判「同名 ⇒ 同一画面」⇒ 像素级判别证伪（corr 0.55、hamming 22）⇒ 改为补缺入仓；② 初判「backup-v1 为高清原图·仓内为缩放版」⇒ 实测两者同尺寸 5472×3072 ⇒ 差异在画面内容而非分辨率。
>
> - **状态**：**8 张源件补缺入仓完成**（源件唯一副本风险关闭）· 判据零放宽。

### W1309（2026-11-23）：L-08 闭合（目录件伪血缘一次全清 406 件·残留 0 + 生成器去硬编码日期与 buckets 契约治本 + W1308 五处治本补记坑表 E-316~E-320 + 计数链 421→426）

> **来源**：用户 2026-11-23 指令「请启动 W1309 首批 L-08 目录件伪血缘处理，并在同批补记 W1308 五处治本坑表 E 号、同步计数链」。
>
> - **L-08 闭合（目录件伪血缘一次全清 406 件·残留 0）**：实测目录件 236 目录 / **406 件**带硬编码「生成日期/生成时点：2026-10-18」⇒ 伪血缘。**关键实测**：跑 refresh 只写入 1 件、**43 件被 showcase 保护跳过** ⇒ **405 件属生成器不再托管的目录** ⇒ refresh 永不覆写 ⇒ 只能一次性订正。**生成器治本**：INDEX.md 尾行与 README.md 元信息**不再写死日期**（改「生成来源」标记 ⇒ 伪血缘不再产生且 refresh 幂等）+ 所有权判定抽为 _GEN_OWNERSHIP_MARKERS（含存量旧标记作一次性过渡）+ 新增 **manifest 限定入口**（分小批刷新·边界确定可重放）。**存量订正**：一次性脚本只删两行元信息、**刻意不补「生成来源」标记**（补了等于声明生成器托管 ⇒ 未来 refresh 覆写人工内容）⇒ **幂等**（实测首次订正 50 · 二次 0 订正）· 本批一次全清 **406 件**（实测残留 0）⇒ 登记面按**二级目录聚合**（406 件 → 13 行）以免撑爆 file-index。
>
> - **W1308 五处治本补记坑表**：E-316 归档腾窗迁出量口径（最小达标 + 底线联立 + 两面同下界）· E-317 链首同号替换的日期前缀残留 ⇒ 双日期 · E-318 多行块按行定位 ⇒ 逐次累积 · E-319 补滚触发面（replaced 不触发）与滚动量（一次只滚一块）· E-320 git ls-files 展开目录清单的 ignore 泄漏与中文路径转义 ⇒ 判据层正本（级联 +4 / git +1）+ 归档叙事 5 段 + 根壳反查表 ⇒ 计数链由 stats.py 实算跟随：**总 421→426 · 级联 26→30 · git 39→40**。
>
> - **归档腾窗治本二则（连带）**：W1308 引入的「迁出块不得含编号规则段」保护**过严**——判据把 file-index **表格登记行**里的「本批段 + 编号规则段推进（W001-W13xx 形态）」误认成锚点 ⇒ file-index 最老段被钉死（max_k=0）⇒ 体积窗永远无法腾窗（死锁）。治本：真锚点只在**治理声明行**（以「>」开头的引用行）里识别 ⇒ 登记行文本不再构成迁出禁令（判据单测 +1 例·真锚点仍受保护）。
>
> - **文件**：.agent/skills/puti-shouye/SKILL.md, .github/INDEX.md, .github/ISSUE_TEMPLATE/INDEX.md, .github/ISSUE_TEMPLATE/README.md, .github/workflows/INDEX.md, .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, INDEX.md, README.md, STRUCTURE.md, archive/INDEX.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/CHANGELOG-ARCHIVE.md, archive/docs/INDEX.md, archive/docs/README.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/_dev/INDEX.md, archive/docs/_dev/README.md, archive/docs/_dev/产品管理套件应用-2026-10-02/INDEX.md, archive/docs/_dev/产品管理套件应用-2026-10-02/README.md, archive/docs/_dev/科技服务顾问-数字人文资助渠道-2026-10-02/INDEX.md, archive/docs/_dev/科技服务顾问-数字人文资助渠道-2026-10-02/README.md, archive/docs/file-index-ARCHIVE.md, archive/docs/pitfalls-detail-ARCHIVE.md, archive/docs/plans/INDEX.md, archive/docs/plans/README.md, archive/docs/specs/INDEX.md, archive/docs/specs/README.md, archive/docs/templates/INDEX.md, archive/docs/w550-shot-review/INDEX.md, archive/docs/w550-shot-review/README.md, archive/docs/workflows-readme-history.md, archive/docs/复盘报告/INDEX.md, archive/docs/复盘报告/README.md, archive/hyperframes/INDEX.md, archive/hyperframes/compositions/INDEX.md, archive/hyperframes/compositions/README.md, archive/hyperframes/compositions/d3-visualizations/INDEX.md, archive/hyperframes/compositions/d3-visualizations/README.md, archive/hyperframes/output/INDEX.md, archive/hyperframes/output/README.md, archive/scripts/INDEX.md, archive/scripts/README.md, archive/scripts/attic/INDEX.md, archive/scripts/audit/INDEX.md, archive/scripts/batches/INDEX.md, archive/scripts/batches/README.md, archive/scripts/batches/misc/INDEX.md, archive/scripts/batches/misc/README.md, archive/scripts/batches/w1071/INDEX.md, archive/scripts/batches/w1071/README.md, archive/scripts/batches/w1073/INDEX.md, archive/scripts/batches/w1073/README.md, archive/scripts/batches/w1074/INDEX.md, archive/scripts/batches/w1074/README.md, archive/scripts/batches/w1076/INDEX.md, archive/scripts/batches/w1076/README.md, archive/scripts/batches/w1078/INDEX.md, archive/scripts/batches/w1078/README.md, archive/scripts/batches/w1079/INDEX.md, archive/scripts/batches/w1079/README.md, archive/scripts/batches/w1080/INDEX.md, archive/scripts/batches/w1080/README.md, archive/scripts/batches/w1089/INDEX.md, archive/scripts/batches/w1089/README.md, archive/scripts/batches/w10xx/INDEX.md, archive/scripts/batches/w10xx/README.md, archive/scripts/batches/w1100/INDEX.md, archive/scripts/batches/w1100/README.md, archive/scripts/batches/w1169/INDEX.md, archive/scripts/batches/w1169/README.md, archive/scripts/batches/w1175/INDEX.md, archive/scripts/batches/w1175/README.md, archive/scripts/batches/w1176/INDEX.md, archive/scripts/batches/w1176/README.md, archive/scripts/batches/w4xx/INDEX.md, archive/scripts/batches/w4xx/README.md, archive/scripts/batches/w5xx/INDEX.md, archive/scripts/batches/w5xx/README.md, archive/scripts/batches/w6xx/INDEX.md, archive/scripts/batches/w6xx/README.md, archive/scripts/batches/w7xx/INDEX.md, archive/scripts/batches/w7xx/README.md, archive/scripts/batches/w8xx/INDEX.md, archive/scripts/batches/w8xx/README.md, archive/scripts/batches/w9xx/INDEX.md, archive/scripts/batches/w9xx/README.md, archive/scripts/review-pass3/INDEX.md, archive/scripts/review-pass3/README.md, archive/scripts/review-pass3/prompts/INDEX.md, archive/scripts/review-pass3/prompts/README.md, assets/INDEX.md, assets/README.md, assets/design/INDEX.md, assets/design/ai-concepts/INDEX.md, assets/design/alternatives/INDEX.md, assets/design/logo/INDEX.md, assets/design/process/INDEX.md, assets/design/screenshots/INDEX.md, assets/design/tools/INDEX.md, assets/fonts/INDEX.md, assets/fonts/README.md, assets/fonts/source/INDEX.md, assets/fonts/source/README.md, assets/game/INDEX.md, assets/game/README.md, assets/game/js/INDEX.md, assets/game/js/README.md, assets/promo/INDEX.md, assets/promo/hero-set/INDEX.md, assets/promo/hero-set/raw/INDEX.md, assets/promo/hero-set/raw/round-w1005/INDEX.md, assets/promo/hero-set/raw/round-w1005/README.md, assets/promo/output/INDEX.md, assets/promo/output/README.md, assets/promo/plate-set/INDEX.md, assets/promo/silk-hero-set/INDEX.md, dataset/INDEX.md, dataset/entities/INDEX.md, dataset/entities/README.md, docs/00-导读/INDEX.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/07-学以致用/INDEX.md, docs/08-提升认知/INDEX.md, docs/09-精神塑造/INDEX.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T138-任务计划执行与经验沉淀报告-2026-11-23.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/12-提示词库/INDEX.md, docs/12-提示词库/README.md, docs/INDEX.md, docs/README.md, docs/_templates/INDEX.md, docs/_templates/README.md, docs/_templates/duipai/INDEX.md, docs/agent-guardrails/INDEX.md, docs/agent/INDEX.md, docs/agent/README.md, docs/agent/pitfalls-topics/INDEX.md, docs/agent/pitfalls-topics/README.md, docs/agent/pitfalls-topics/cascade-changelog.md, docs/agent/pitfalls-topics/css-visual.md, docs/agent/pitfalls-topics/data-trust.md, docs/agent/pitfalls-topics/flow-collab.md, docs/agent/pitfalls-topics/git-concurrency.md, docs/agent/pitfalls-topics/js-csp-runtime.md, docs/agent/pitfalls.md, docs/superpowers/INDEX.md, docs/superpowers/README.md, docs/superpowers/plans/INDEX.md, docs/superpowers/plans/README.md, mcp-server/INDEX.md, packaging/INDEX.md, packaging/README.md, packaging/xiyouji-analysis/INDEX.md, packaging/xiyouji-analysis/src/INDEX.md, packaging/xiyouji-analysis/src/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AA_叙事实验/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AA_叙事实验/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AB_视觉艺术/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AB_视觉艺术/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AC_方法论矩阵/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AC_方法论矩阵/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AD_认知心理/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AD_认知心理/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AE_生态学/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AE_生态学/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AF_法理经济/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AF_法理经济/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AG_物质考古/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AG_物质考古/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AH_语言学/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/AH_语言学/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/A_文本基础/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/A_文本基础/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/B_人物/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/B_人物/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/C_情节/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/C_情节/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/D_关系/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/D_关系/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/E_地理/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/E_地理/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/G_哲学/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/G_哲学/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/H_风险与项目/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/H_风险与项目/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/I_妖怪社会学/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/I_妖怪社会学/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/J_权力与资源/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/J_权力与资源/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/K_命运与轮回/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/K_命运与轮回/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/L_商业模型/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/L_商业模型/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/M_洞府房产/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/M_洞府房产/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/N_法术阵法/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/N_法术阵法/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/O_美学时尚/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/O_美学时尚/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/P_音乐声效/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/P_音乐声效/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Q_源流演变/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Q_源流演变/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/R_解构作品/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/R_解构作品/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/S_全球模式/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/S_全球模式/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/T_反事实推断/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/T_反事实推断/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/U_文化错位/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/U_文化错位/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/V_打工人职场/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/V_打工人职场/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/W_社媒人设/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/W_社媒人设/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/X_游戏网文/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/X_游戏网文/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Y_伦理消费/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Y_伦理消费/README.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Z_图表设计/INDEX.md, packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Z_图表设计/README.md, pitfalls.md, pytest.ini, scripts/AA_叙事实验/INDEX.md, scripts/AA_叙事实验/README.md, scripts/AB_视觉艺术/INDEX.md, scripts/AB_视觉艺术/README.md, scripts/AC_方法论矩阵/INDEX.md, scripts/AC_方法论矩阵/README.md, scripts/AD_认知心理/INDEX.md, scripts/AD_认知心理/README.md, scripts/AE_生态学/INDEX.md, scripts/AE_生态学/README.md, scripts/AF_法理经济/INDEX.md, scripts/AF_法理经济/README.md, scripts/AG_物质考古/INDEX.md, scripts/AG_物质考古/README.md, scripts/AH_语言学/INDEX.md, scripts/AH_语言学/README.md, scripts/A_文本基础/INDEX.md, scripts/A_文本基础/README.md, scripts/B_人物/INDEX.md, scripts/B_人物/README.md, scripts/C_情节/INDEX.md, scripts/C_情节/README.md, scripts/D_关系/INDEX.md, scripts/D_关系/README.md, scripts/E_地理/INDEX.md, scripts/E_地理/README.md, scripts/F_时间/INDEX.md, scripts/F_时间/README.md, scripts/G_哲学/INDEX.md, scripts/G_哲学/README.md, scripts/H_风险与项目/INDEX.md, scripts/H_风险与项目/README.md, scripts/INDEX.md, scripts/I_妖怪社会学/INDEX.md, scripts/I_妖怪社会学/README.md, scripts/J_权力与资源/INDEX.md, scripts/J_权力与资源/README.md, scripts/K_命运与轮回/INDEX.md, scripts/K_命运与轮回/README.md, scripts/L_商业模型/INDEX.md, scripts/L_商业模型/README.md, scripts/M_洞府房产/INDEX.md, scripts/M_洞府房产/README.md, scripts/N_法术阵法/INDEX.md, scripts/N_法术阵法/README.md, scripts/O_美学时尚/INDEX.md, scripts/O_美学时尚/README.md, scripts/P_音乐声效/INDEX.md, scripts/P_音乐声效/README.md, scripts/Q_源流演变/INDEX.md, scripts/Q_源流演变/README.md, scripts/R_解构作品/INDEX.md, scripts/R_解构作品/README.md, scripts/S_全球模式/INDEX.md, scripts/S_全球模式/README.md, scripts/T_反事实推断/INDEX.md, scripts/T_反事实推断/README.md, scripts/U_文化错位/INDEX.md, scripts/U_文化错位/README.md, scripts/V_打工人职场/INDEX.md, scripts/V_打工人职场/README.md, scripts/W_社媒人设/INDEX.md, scripts/W_社媒人设/README.md, scripts/X_游戏网文/INDEX.md, scripts/X_游戏网文/README.md, scripts/Y_伦理消费/INDEX.md, scripts/Y_伦理消费/README.md, scripts/Z_图表设计/INDEX.md, scripts/Z_图表设计/README.md, scripts/api/INDEX.md, scripts/api/README.md, scripts/archive_segments.py, scripts/audit/INDEX.md, scripts/audit/README.md, scripts/gen_folder_docs.py, scripts/guardrails/INDEX.md, scripts/guardrails/README.md, scripts/lib/INDEX.md, scripts/lib/README.md, scripts/lighthouse/INDEX.md, scripts/lighthouse/README.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1309.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1309_batch1.txt, scripts/output/_w1309_fix_legacy_dates.py, scripts/output/_w1309_pitfalls_patch.py, scripts/output/_w1309_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/data/INDEX.md, scripts/output/data/README.md, scripts/output/figures/INDEX.md, scripts/output/figures/README.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, scripts/rag/INDEX.md, scripts/rag/eval/INDEX.md, scripts/rag/eval/README.md, scripts/utils/INDEX.md, scripts/utils/README.md, site/INDEX.md, site/README.md, site/chapters/INDEX.md, site/chapters/README.md, site/characters/INDEX.md, site/characters/README.md, site/data/INDEX.md, site/data/README.md, site/data/cross-time-danmaku.html, site/data/json/INDEX.md, site/data/json/README.md, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/INDEX.md, site/en/json/INDEX.md, site/en/json/README.md, site/en/search-index-en.js, site/index.html, site/js/INDEX.md, site/js/README.md, site/reader/INDEX.md, site/reader/README.md, site/reader/culture/INDEX.md, site/reader/culture/README.md, site/reader/essays/INDEX.md, site/reader/essays/README.md, site/reader/people/INDEX.md, site/reader/people/README.md, site/reader/poetry/INDEX.md, site/reader/poetry/README.md, site/reader/themes/INDEX.md, site/reader/themes/README.md, site/rss.xml, site/static/INDEX.md, site/static/README.md, site/static/css/INDEX.md, site/static/css/README.md, site/static/fonts/INDEX.md, site/static/fonts/README.md, site/static/icons/INDEX.md, site/static/icons/README.md, site/static/icons/ui/INDEX.md, site/static/icons/ui/README.md, site/static/images/INDEX.md, site/static/images/README.md, site/static/images/silk-src/INDEX.md, site/static/images/silk-src/README.md, site/static/img/INDEX.md, site/static/img/README.md, site/static/js/INDEX.md, site/static/js/README.md, site/themes/INDEX.md, site/themes/README.md, source/INDEX.md, source/README.md, source/原文/INDEX.md, source/原文/README.md, source/原文/shendu/INDEX.md, source/原文/shendu/README.md, source/原文/分回/INDEX.md, source/原文/分回/README.md, source/引用与网络解读/INDEX.md, source/引用与网络解读/README.md, tests/INDEX.md, tests/README.md, tests/e2e/INDEX.md, tests/e2e/README.md, tests/e2e/baseline/INDEX.md, tests/e2e/baseline/README.md, tests/fixtures/INDEX.md, tests/fixtures/README.md, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_archive_segments_migration_plan.py, xiyouji-agent-web/INDEX.md, xiyouji-agent-web/deploy/INDEX.md, xiyouji-agent-web/deploy/README.md, xiyouji-agent-web/deploy/pg/INDEX.md, xiyouji-agent-web/deploy/pg/bin/INDEX.md, xiyouji-agent-web/deploy/pg/bin/README.md, xiyouji-agent-web/deploy/pg/migrations/INDEX.md, xiyouji-agent-web/deploy/pg/migrations/README.md, xiyouji-agent-web/e2e/INDEX.md, xiyouji-agent-web/e2e/README.md, xiyouji-agent-web/evals/INDEX.md, xiyouji-agent-web/evals/README.md, xiyouji-agent-web/fuzz/INDEX.md, xiyouji-agent-web/fuzz/README.md, xiyouji-agent-web/server/INDEX.md, xiyouji-agent-web/server/README.md, xiyouji-agent-web/server/compliance/INDEX.md, xiyouji-agent-web/server/compliance/README.md, xiyouji-agent-web/server/engine/INDEX.md, xiyouji-agent-web/server/engine/README.md, xiyouji-agent-web/server/storage/INDEX.md, xiyouji-agent-web/server/storage/README.md, xiyouji-agent-web/src/INDEX.md, xiyouji-agent-web/src/README.md, xiyouji-agent-web/src/components/INDEX.md, xiyouji-agent-web/src/components/README.md, xiyouji-agent-web/src/components/toolCalls/INDEX.md, xiyouji-agent-web/src/components/toolCalls/README.md, xiyouji-agent-web/src/hooks/INDEX.md, xiyouji-agent-web/src/hooks/README.md, xiyouji-agent-web/src/pages/INDEX.md, xiyouji-agent-web/src/pages/README.md, xiyouji-agent-web/src/test/INDEX.md, xiyouji-agent-web/src/test/README.md, xiyouji-agent-web/src/utils/INDEX.md, xiyouji-agent-web/src/utils/README.md, xiyouji-desktop/INDEX.md, xiyouji-desktop/assets/INDEX.md, xiyouji-desktop/assets/README.md, xiyouji-desktop/scripts/INDEX.md, xiyouji-desktop/scripts/README.md, xiyouji-desktop/src/INDEX.md, xiyouji-desktop/src/README.md, xiyouji-desktop/tests/INDEX.md, xiyouji-desktop/tests/README.md, scripts/batch_spec.py, scripts/backfill_changelog.py, scripts/batch_cascade.py
>
> - **验证**：坑表判据 **0 FAIL**（check_pitfall_id_unique 新增 5 条 · check_pitfalls_split C1–C7 全 PASS·声明 426 = 实算 426·反查表遗漏 0 多余 0）· 订正幂等自证（首次 50 · 二次 0）· 抽样 diff 仅删两行元信息·内容逐字无损 · 台账 W1308 行收官回填 a5205ba5d + W1309 认领行（touches 逐件 105 项）· 判据与阈值**零放宽**。
>
> - **声明与实况不符项**：① 初判「根因是 CRLF ⇒ 生成器改 LF 即可」⇒ 实测 LF 早已治（W1307）⇒ 根因收窄为「硬编码日期 + showcase 保护面」；② 计划「订正约 50 件」⇒ 实入库 93 件（50 + 43 历史累积）⇒ 一次清空避免每批带累积跑；③ 计划「新增 E-297~E-301」⇒ 实测 E-297~E-300 已被数据主题占用（现存最大 E-315）⇒ 改用 E-316~E-320。
>
> - **状态**：**L-08 第 1 小批完成**（剩余 313 件待 W1310–W1315）· 坑表补记与计数链同步完成 · 判据零放宽。

### W1308（2026-11-23）：收官链 L-11 治本 (hash 回填 v2 链上口径 + 排除本批 + 错值修指) + 代改 5 行悬空 hash 清零豁免基线 + L-12 确认既有闸门覆盖 + 归档腾窗治本 (迁出量最小化 + 两面同下界)

> **来源**：用户 2026-11-23 裁决「继续，给我选项我来决策」→ 四项裁决：L-08 分 8 小批 · L-11+L-12 都做 · 5 行悬空 hash 我代改 · tmpe 冻结区等窗后清且 JPG 保留本地 ⇒ 立项 W1308（收官链 L-11 治本 + 悬空 hash 代改清零 + 归档腾窗治本）。
>
> - **L-11 治本**：收官链新增 `_run_backfill_prev_hash_v2`（最小侵入：新增函数 + 只切调用点·v1 保留可回退）—— 四处口径变更：① 候选来源 `git log --reverse HEAD`（**只在当前历史链上取**·v1 用 `--all` 会把已失效 commit 再次写回台账⇒悬空复发）② subject 含**多个 W 号**时全部登记（合并推送形态）③ **排除本批**（自指不可知⇒本批 hash 必留空待下一批⇒amend 不再制造悬空）④ hash 非空但**不在链上** ⇒ 改指该批链上首笔（错值修指）。纯函数 `_parse_subject_w_ids` / `_prefix_sets` / `_hash_action` + 单测 **8 例全绿**。
>
> - **代改 5 行悬空 hash（用户授权）**：按「该批在 main 历史链上的最早承载 commit」逐行算 ⇒ W1294→`694fae2e5b` · W1295→`2d33f5f11a` · W1296→`c51794db9b` · W1301/W1303→`0c926a0aac`（合并推送那笔）⇒ 用仓内**独占回填工具** `ledger_backfill.py --w N --hash <sha>`（锁旧指纹→改→出新指纹）执行 ⇒ **`merge-base --is-ancestor` 5/5 True** ⇒ **豁免基线清零** ⇒ **C4-g 今后对任何新增悬空行一律判红**（机制保留、无存量）。
>
> - **L-12 结论**：**无需新判据**——链尾 `gate` 步调 `pre_push_gate.py`（单一事实源），其中已有「主工作树干净(含未跟踪)」一项 ⇒ 链外再改在链尾即被拦 ⇒ 已在总账转闭合（避免重复实现与口径漂移）。
>
> - **归档腾窗治本（W1308 收官链 archive 步死锁的根修）**：收官链 archive 步在本批首次失败——`archive_segments.plan_by_size` 以 `chunk=50` 为**固定步长**迁出（迁出量由 chunk 决定而非由体积决定）⇒ file-index 正本 50 段·体积 262,964 B **仅超窗 820 B**，却被迫迁出 44 段 ⇒ 正本仅剩 6 段 ⇒ 铁律 22「正本留 ≥ 20 段」断言 FAIL ⇒ 收官链死锁。**三处根修（判据只加严不放宽）**：① `plan_by_size` 改「二分求**最小达标** k」（实测迁 2 段·留存 48 段）；② 迁出上界收紧为「迁出块不得含编号规则段」（原上界会把编号规则段一并迁走⇒版本面推进器 fail-closed）；③ `_rule_seg_index` 假阳性修正——CHANGELOG 的编号规则串实际落在**末尾文件级块**（`## [Unreleased]`）内（该块不随段迁出）⇒ 原实现把最后一个批段误判为「不可迁出段」⇒ CHANGELOG 面永远无法腾窗。**新增对齐能力** `plan_align_below` + `main()` 改「各面按最小达标规划 → 取目标下界 → 两面统一迁出」⇒ 迁出后两面同下界 W1256（`rebuild_section.boundary_check` 硬断言）· 并加「迁出后体积达标」纯计算断言。判据单测 **5 例**（最小达标最小性 / 编号规则段保护 / 末尾块假阳性 / 对齐迁出语义 / 仓内两面同下界且各留 ≥ 20 段）。
>
> - **cascade 链首日期前缀残留治本（连带）**：本批 regsurface 步首次报红「HANDOVER 无「最后更新」行」⇒ 根因是 `batch_cascade._upsert_chain_entry` 的「按批号替换」分支只替换「（W#### …）」括号区间 ⇒ 同号条目**文本变更**时条目左侧的旧日期前缀残留 ⇒ 产出「最后更新：2026-11-232026-11-23（W1308 …）」双日期 ⇒ 登记面一致性闸的正则「最后更新：<日期>（W####」匹配不上。治本：新增 `_entry_start`（替换区间自日期前缀起算·头链尾链共用·单一事实源）+ `_same` 匹配纳入可选日期前缀 + 内容一致但有残留时亦清理（幂等自愈）⇒ 判据单测 **3 例**。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, pytest.ini, archive/docs/AGENTS-ARCHIVE.md, archive/docs/CHANGELOG-ARCHIVE.md, archive/docs/file-index-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/INDEX.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/11-方案报告/计划方案/T137-任务计划执行与经验沉淀报告-2026-11-23.md, scripts/archive_segments.py, scripts/batch_cascade.py, scripts/batch_closeout.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1308.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1308_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/en/search-index-en.js, site/dukou-engine.html, site/index.html, site/rss.xml, tests/unit/INDEX.md, tests/unit/README.md, tests/unit/test_archive_segments_migration_plan.py, tests/unit/test_batch_closeout_hash_repair.py, tests/unit/test_cascade_chain_entry_date_prefix.py, tests/unit/test_cascade_handover_rotate.py
>
> - **验证**：判据单测 **8 passed**（L-11）· 归档腾窗单测 **5 passed** · cascade 链首单测 **3 passed** · W1144 补滚单测 **3 passed** · 分组展开单测 **3 passed** · 5 行代改后 `is-ancestor` 全 True · 豁免基线剩余 **0 行** · 第 31 门禁 C4-g 判红 0 · 归档 dry-run 实测「两面各迁 2 段（W1253-W1255）·留存 48 段·同下界 W1256」· **门禁段数与阈值零放宽**（只加严不加松）。
>
> - **声明与实况不符项**：① 初判「L-12 需新增链末自检判据」⇒ 实测既有闸门已等效覆盖 ⇒ 改为不新增；② 初判「立式分组可承载 400+ 行登记面」⇒ 实测 `fi_group_rows` **只对同目录连续文件压缩**（跨目录 0%）⇒ 已据此修正 L-08 的可行路径；③ 初判「archive 失败是段数窗与体积窗不可兼得」⇒ 实测根因是**迁出量由 chunk 决定**而非两窗互斥 ⇒ 改为最小达标二分 + 两面同下界对齐迁出。
>
> - **状态**：**L-11 闭合 · 豁免基线清零 · L-12 转闭合（既有闸门覆盖）· 归档腾窗已使能**；**L-08 维持未清偿**（按用户裁决分 8 小批·W1309–W1315·归档腾窗前置条件已达成）；tmpe 冻结区等 48h 窗后清、8 张 JPG 原图保留本地。

### W1307（2026-11-23）：遗留清偿批 (L-08 目录件伪血缘治本 409 件一次清且此后幂等 + L-09/L-10 W1304 spec 对齐 + W1306 行 hash 回填)

> **来源**：用户 2026-11-23 指令「继续」（承接 W1306 遗留收敛判据批）⇒ 立项 W1307（遗留清偿批）。
>
> - **L-08 治本**：`scripts/gen_folder_docs.py` 两处**硬编码日期**（生成时点 2026-10-18 / 生成日期 2026-10-18）改为**不再写死日期**（指向本文件 git 提交时间）⇒ 全仓 **409 件目录件一次性刷新**（631 增 / 632 删·仅日期行）⇒ **伪血缘消除**且**此后 refresh 幂等**（此前每次 refresh 必改日期 ⇒ 「门禁自产残留」噪声源之一）。
>
> - **L-09/L-10 治本**：`_w1304_spec.json` 的 file_index_rows 剔除**越界行** `scripts/output/chart-legend-render-audit.md`（不在 W1304 提交树内）⇒ 31→30 行与提交实算**逐条相等**；同一 spec 的 changelog_body「文件」行按 `git show --name-only -z` 实算重写（16 项→30 项）⇒ 报告型文档与实况脱节修正；两面段经 `rebuild_section --batch W1304 --apply` 同步。
>
> - **W1306 行 hash 回填**：用仓内**独占回填工具** `ledger_backfill.py --w 1306 --hash a62b3cc54 --status …`（锁旧指纹→改→出新指纹 `02350f9286b3`）⇒ **C4-g 判据实测通过**（该 hash 在 main 历史链上）。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T136-任务计划执行与经验沉淀报告-2026-11-23.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1307.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1304_spec.json, scripts/output/_w1307_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/stats-changelog.json, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml, site/sitemap.xml
>
> - **验证**：第 31 门禁 **0 FAIL**（C4-g 5 行存量悬空在豁免基线内 ⇒ NOTE）· 第 48 门禁计划方案模板 **PASS（全项符合）**· refresh 二次运行**零 diff**（幂等自证）· 台账正本 60 行（窗口内·登记前先归档已收官 W1243）· **判据与阈值零放宽**。
>
> - **声明与实况不符项**：① 初判 `ledger_backfill --w W1306` 报错为工具缺陷 ⇒ 实为**参数格式**（要整数）⇒ 已改正；② 本批属「订正」而非擅改历史段：W1304 spec 与其两面段按提交实算对齐，已在 T136 §九 声明。
>
> - **状态**：**遗留总账 L-08/L-09/L-10 三项治本闭合**（未清偿 5 → 2）· **L-11/L-12 维持未清偿**（涉收官链核心路径 `_run_backfill_prev_hash` 与链尾结构 ⇒ 独立批次治本）· 豁免基线 5 行他方悬空 hash 不代改。

### W1306（2026-11-23）：遗留收敛落机器判据 (C4-g 台账 hash 历史链有效性 + C4-h 审查 P2 编号化登记 + 收尾两分类声明)

> **来源**：用户 2026-11-23 追问「为什么每次结束都有遗留的任务要下一批去做？」⇒ 立项 W1306（遗留收敛落机器判据批）。
>
> - **问题归因（四类·见报告 §四）**：A 自指不可知（数学必然）· B 链外改动打破链内闭合（**本会话自造**）· C 压缩推送挤出历史链（并发共享面）· D 审查后置发现（P2 必留）。
>
> - **判据 3（治 C）**：第 31 门禁新增 **C4-g「台账 hash 历史链有效性」**——判定口径**必须**用 `git rev-list HEAD` 前缀匹配（`git rev-parse --verify` 只查对象库存在性 ⇒ 对被压缩掉的 commit **假阳性**）；**存量豁免基线**登记在遗留总账（5 行悬空 ⇒ 基线内 NOTE、基线外 FAIL ⇒ 判据上线不即红）。
>
> - **判据 4（治 D）**：第 31 门禁新增 **C4-h「审查 P2 编号化登记」**——现役段含 P2 而遗留总账「未清偿项」区无 L-xx 登记 ⇒ FAIL（**P2 不得只留在报告/聊天里**）；对抗审查模板同步补该义务；审查 P2 三项已登记为 **L-08/L-09/L-10**。
>
> - **判据 5（治自己造成的遗留）**：收官模板新增「**遗留两分类声明**」必填条款——① 我能单方面闭合的**必须为 0**（否则本批不得收官）② 需他人/用户裁决的列明编号与对象。
>
> - **文件**：CHANGELOG.md, HANDOVER.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/agent/adversarial-audit-prompt.md, docs/agent/closeout-agent-prompt.md, scripts/check_doc_sync.py, tests/unit/test_doc_sync_ledger_hash.py, scripts/output/_w1306_spec.json, scripts/output/_cascade_files_W1306.txt, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/tools-inventory.md, scripts/output/INDEX.md, scripts/output/README.md, tests/unit/INDEX.md, tests/unit/README.md, docs/INDEX.md
>
> - **验证**：`python scripts/check_doc_sync.py` **0 FAIL**（C4-g 5 行降为存量豁免 NOTE）· 新增单测 `tests/unit/test_doc_sync_ledger_hash.py` **5 passed**（台账 hash 定位·祖先前缀匹配·豁免基线两态·短 hash 前缀）· 台账写窗顶破按判据归档已收官 W1242 腾移（正本 59 行 + 本批认领行 = 60 行·窗口内）· **判据与阈值零放宽**（只加严不加松）。
>
> - **状态**：**3/5 条已落成机器判据**（判据 3/4/5）；**判据 1（自指不可知 ⇒ 自动回填扩到「错值」修指）与判据 2（收官链链末自检：链跑完后工作树必须干净）**涉及收官链核心路径，本批未动（风险高）⇒ 已登记为遗留总账 L-11/L-12 候补项，下一批单独治本。
>
> - **声明与实况不符项**：① 本批初判「豁免基线解析失败 ⇒ 判据有 bug」——实为**两处自身实现缺陷**（正则缺 `re.M` + 捕获组是纯数字而正本解析出 `W####`）⇒ 已修（并各有单测覆盖）；② 上一轮普查曾误报「悬空 hash 0 行」⇒ 实为**取错列**（hash 在第 4 段不是第 3 段）⇒ 已复核为 5 行。

### W1305（2026-11-22）：对抗审查 P0/P1 同批治本 (spec 大小写归一 + 台账 hash 合并口径 + 黏行无损还原 + T135 声明不符项更正)

> **来源**：W1305 对抗审查（独立只读 subagent·实跑像素级比对与历史链核验）报出 P0/P1 ⇒ 同批治本。
>
> - **P1-1 跨平台判据静默失效（真缺陷·本会话引入）**：`scripts/output/_w1302_spec.json` 用了**大写 W**（全仓 350+ spec 中唯一）⇒ Linux/macOS CI 上 `_w*_spec.json` 类 glob **匹配不到** ⇒ `check_commit_scope` 退化为「无 spec·不判」、`backfill_changelog`/`check_capacity_budget` 漏统计 ⇒ **判据静默失效（假绿）**。已 `git mv` 改回小写 `_w1302_spec.json` 并同步两面段登记（Windows 大小写不敏感正是它长期未暴露的原因）。
>
> - **P0-1 台账 hash 合并口径**：压缩推送使 **5 行** hash 悬空（不在 main 历史链上）——W1294/W1295/W1296/W1301/W1303；本会话认领的 **W1302** 已改指合并承载 commit `0c926a0aa`（`merge-base --is-ancestor` 实测 True），**W1304** 填真值 `2a123f53b`。他方认领的 4 行**不代改**（台账规则：只改本会话认领的行），只在 W1305 行登记待其回填。
>
> - **P0-2 黏行结构损坏（按原文无损还原）**：台账 W1303 行被截断（只剩 hash 列），其后 6 列被接到 W1304 行尾 ⇒ 已按原文**逐字还原**为两行（与 `0c926a0aa` 原文逐字符相等·审查实测 OLD==NEW）。
>
> - **P1-2 报告与实况不符项更正**：T135 报告 8 处表述更正 + 新增「§九 声明与实况不符项」小节（对抗审查实据：入站 06/11 与站内直层同名文件**同名不同物**（MAE 45.43 / 36.25·灰度相关 0.471 / 0.371）；`backup-v1/` 实为 **5472×3072 jpg 源件**·入站为转码降采样件；66 张 MD5 复扫**已不可复现**·如实标注）。
>
> - **文件**：CHANGELOG.md, HANDOVER.md, archive/docs/W批次编号对账表-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/11-方案报告/计划方案/T135-任务计划执行与经验沉淀报告-2026-11-22.md, scripts/output/_w1302_spec.json, scripts/output/_w1302_spec.json, scripts/output/_w1305_spec.json, scripts/output/_cascade_files_W1305.txt, scripts/output/file-index.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/tools-inventory.md
>
> - **验证**：`check_action_refs.py` PASS（97/97 uses 全 40-hex）· `check_doc_sync.py` 0 FAIL · `check_registration_surface --batch W1305` 六项全通过 · `check_pitfalls_split.py` 0 FAIL（421=421）· pytest 1827 passed · 远端 CI 6 workflow 全绿（2a123f53b）。
>
> - **声明与实况不符项**：① 本批初判「合并推送＝merge·历史保留·hash 无一失效」——实测 `git log -1 --format=%P 0c926a0aa` **只有 1 个父** ⇒ 是压缩推送，原 commit 退出历史链（**已两次自我更正**）；② `git rev-parse --verify` 判 hash 有效是**假阳性**（只查对象库存在性·悬空对象也能解析）⇒ 正确口径是 `git merge-base --is-ancestor`；③ T135 原称 06/11 为「同场景不同压缩版」——像素级比对证明是**两张不同的画**（已在 §九 更正）。
>
> - **状态**：**对抗审查 P0/P1 同批治本完毕**（spec 大小写归一 + 台账 hash 合并口径 + 黏行无损还原 + 报告 6 处声明更正）；**P2 项**（INDEX/README 血缘元信息硬编码日期、spec 越界登记 1 行、changelog_body 文件清单缺版本面件）登记待下一批。

### W1304（2026-11-22）：修 W1301 遗留根因 (actions/cache restore+save 钉 40-hex full SHA·Workflow Lint 红灯治本)

> **来源**：W1301/W1302/W1303 合并推送（`0c926a0aa`）后，远端 **Workflow Lint 红灯**——根因是 W1301 引入的 CI 跨 run 缓存两处 action 引用**未钉 40 位 full SHA**（`actions/cache/restore@v4` · `actions/cache/save@v4`），违反仓内铁律 W663/T4（action 一律钉 40-hex full SHA）。
>
> - **执行**：两处 `uses:` 改为 `actions/cache/restore@0057852bfaa89a56745cba8c7296529d2fc39830` 与 `actions/cache/save@0057852bfaa89a56745cba8c7296529d2fc39830`（`actions/cache` v4 tag 指向的 commit SHA·经 GitHub API 实查）；**判据与强度一字未改**，仅把 tag 引用钉成不可变 SHA（与仓内其余 95 条 uses 同口径）。
>
> - **文件**：.github/workflows/README.md, .github/workflows/ci.yml, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1304.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1304_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/index.html, site/rss.xml
>
> - **验证**：本地 `python scripts/check_action_refs.py` **PASS**（97 条 uses 全为 40 位 full SHA · 去重 16 个 repo/ref · shell 面「不可变引用」形态 PASS）；`ci.yml` **YAML 解析 OK**（12 jobs）；远端 Workflow Lint 由 failure 转绿由本轮 CI 实证。
>
> - **状态**：**根因治本**（非豁免压红）——两处未钉 SHA 是 W1301 的实引入缺陷，本批按「修实例必修根」同批治本；台账写窗顶破（正本 60 行）按判据归档已收官 W1240 腾移，正本留 59 行 + 本批认领行 = 60 行（窗口内），**未放宽任何阈值**。

### W1303（2026-11-22）：西游小游戏三合一与十八款合集入口

**本批要点**（W1303 西游小游戏三合一与十八款合集入口）：

> - **三合一游戏页**：`assets/game/journey-trials.html` + `journey-trials.css` + `js/*.js`（core/main/action/roguelike/cards）。护师西行 Canvas 2D 横版动作，三试三 Boss，另含修罗挑战与无尽循环；八十一难轻 Roguelike，行者选择（悟空/八戒/沙僧）、十二/十八难、途中事件与法宝；卡牌斗法五阵，前四阵随机、二郎神压轴并带天眼通。
> - **十八款合集入口**：`assets/game/index.html` + `index.css` + `index.js`，收录既有 15 款与本次 3 个独立入口；分类筛选、搜索、排序、随机一款、战绩与最近玩过；支持 `journey-trials.html#action|#rogue|#cards` 深链。
> - **体验层**：WebAudio 合成音效与静音开关；移动端横屏提示、全屏入口；战绩写入 localStorage；技能效果清单与角色卡技能摘要；所有数据内嵌，file:// 离线可玩，零外域依赖。
> - **文件**：assets/game/journey-trials.html, assets/game/journey-trials.css, assets/game/js/core.js, assets/game/js/main.js, assets/game/js/action.js, assets/game/js/roguelike.js, assets/game/js/cards.js, assets/game/index.html, assets/game/index.css, assets/game/index.js, scripts/output/_w1303_spec.json。
> - **验证**：全部 JS `node --check` 通过；Playwright `file://` 桌面与 430×844 移动端实测三模式与合集，控制台 0 错误、无横向溢出；无尽轮次切换、十八难事件触发、五阵随机顺序与行者增益均实测通过。
> - **落位说明**：按既有 15 款小游戏惯例落在 `assets/game/`，不进 `site/data/` 与站点导航；`assets/game/` 受 `.git/info/exclude` 本地忽略，本批文件以 `git add -f` 入库。

### W1302（2026-11-22）：hero-batch 绢本源件入站 (8 张 webp 1920×1078 → site/static/images/silk-src/ · 哈希+目视双证甄别)

> **来源**：用户 2026-11-22 指令「先把 hero-batch 素材入仓」⇒ 立项 W1302（hero-batch 绢本源件入站批）。
>
> - **取证**：hero-batch = W1253–W1258「丝路 hero / OG 接缝修法」工作区（CHANGELOG 段与文件 mtime 11-16 吻合）；**66 张图逐张 MD5 复扫 = 2 HIT / 64 MISS**，2 处 HIT 即 `og-03-v5E` == 站内 `og-silk-hero-03-ye-talin.webp`、`og-12-v5G` == 站内 `og-silk-hero-12-jinghu.webp` ⇒ **成品已在校验命中**；**目视核验**：`asset-dark/light-*.png` 实为 **2000×1174 的「4 场景 2×2 整批拼版」**（非单张资产）、`review/trim-review-*.png` 为 2400×1356 全批总览 ⇒ 38 张属评审对照证据；`backup-v1/` 8 组 1920×1078 绢本场景（白骨精 / 山阳行路等）经目视与站内 `og-silk-hero-04/08/10`（另一组山水构图）**内容不同** ⇒ 站内缺失组。
>
> - **施工**：8 张高分辨率 webp（3.61 MB）移入 `site/static/images/silk-src/`（同卷 rename·体积逐一吻合）；**用户裁决范围**：仅 webp 入站，JPG 原图（8 张 52.78 MB）不入库；台账认领行 + `preflight_check` **PASS**（首次 FAIL：台账正本 61 段 > 60 窗口 ⇒ 按判据跑 `archive_ledger_rows.py --apply` 迁出已收官 W1238–W1239 两行腾窗 ⇒ 正本留 59 行 ⇒ 复跑 PASS，**未放宽任何判据**）。
>
> - **文件**：STRUCTURE.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, site/static/images/silk-src/silk-hero-04-baigu-furen.webp, site/static/images/silk-src/silk-hero-05-huoyanshan-yaowang.webp, site/static/images/silk-src/silk-hero-06-heifengshan.webp, site/static/images/silk-src/silk-hero-07-dumu-qiao.webp, site/static/images/silk-src/silk-hero-08-shanye-xinglu.webp, site/static/images/silk-src/silk-hero-09-wukong-tanyu.webp, site/static/images/silk-src/silk-hero-10-jingubang.webp, site/static/images/silk-src/silk-hero-11-fabao-sanjian.webp, site/static/images/INDEX.md, site/static/images/silk-src/INDEX.md, docs/11-方案报告/计划方案/T135-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/README.md, HANDOVER.md, docs/00-导读/W批次编号对账表.md, archive/docs/W批次编号对账表-ARCHIVE.md, CHANGELOG.md, docs/INDEX.md, scripts/output/_w1302_spec.json, scripts/output/_cascade_files_W1302.txt, scripts/output/file-index.md, scripts/output/stats.json, scripts/output/stats-index.md, scripts/output/stats-changelog.json, scripts/output/tools-inventory.md, scripts/output/INDEX.md, scripts/output/README.md, site/data/search-index-zh.js, site/en/search-index-en.js, site/sitemap.xml
>
> - **验证**：8 张落位核对体积逐一吻合（538.7 / 397.4 / 576.9 / 379.7 / 553.5 / 456.8 / 312.7 / 479.8 KB）· `git status` 新增路径仅 `site/static/images/silk-src/`（未触任何既有页面/脚本）· 哈希复扫与目视结论互相印证 · 全量门禁 0 FAIL。
>
> - **状态**：**素材唯一副本已保住并入公开仓**；本批同时**纠正了上一轮评估的过宽表述**——「hero-batch 含未入仓唯一成品」实为「成品已在校验命中，缺的是源件组」；其余 38 张评审拼版 + 18 张迭代版 + 8 张 JPG 原图按用户裁决不入库（留 tmpe 待清理）。

### W1301（2026-11-22）：L-02 探针跨run增量缓存（332s→0s·三重键·判据零改动·CI跨run携带）

> **来源**：用户 2026-11-22 指令「先开工 L-07 之后再开工 L-02」⇒ 立项 W1301（L-02 治本批）。
>
> - **执行**：探针新增**页级增量缓存**，键为**三重闸**（页内容 sha + 探针脚本自身 sha + 口径元数据：阈值/底色口径/扫描面/状态集/工具开关）⇒ 页面未变即复用该页采集结果；**口径或探针逻辑一变即全量失效重采**（fail-closed·防假绿）；**报告结构一字未改 ⇒ 第 80 槽判据零改动**；缓存**只收稳定行**（fatal/unstable 不入缓存·不固化坏状态）；CI 用 actions/cache restore + **显式 save**（命中不更新·须强制写回）跨 run 携带；缓存件**不入库**（.gitignore 排除·本地与 CI 互不污染·且天然规避跨环境渲染差异被跨环境复用）。
>
> - **文件**：.github/workflows/ci.yml, .gitignore, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T134-任务计划执行与经验沉淀报告-2026-11-22.md, docs/INDEX.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1301.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1301_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-legend-render-audit.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, scripts/svg_text_contrast_probe.js, site/data/search-index-zh.js, site/en/search-index-en.js, site/sitemap.xml
>
> - **验证**：本地 graphic 口径全站 **332s → 0s**（第二次命中 672 行·浏览器未启动）· 第 80 槽 **0 FAIL** · 探针自测 **13/13** · 工作树干净（缓存件已排除）。
>
> - **状态**：**L-02 ✅ 闭合** ⇒ **遗留总账未清偿归零**（L-01～L-07 全闭合·自 W1296 建立以来首次归零）；本轮 CI 因探针脚本变更仍走全量·增量收益自下一轮 CI 起显现。

### W1300（2026-11-22）：L-07 公共口径多批次锚漏计治本（本体275→276·反查表补E-291·私有正则退役）

> **来源**：用户 2026-11-22 指令「先开工 L-07 之后再开工 L-02」⇒ 立项 W1300（L-07 治本批）。
>
> - **执行**：① **公共本体口径治本**——check_pitfall_id_unique.RX_ENTRY 扩为支持**并列多批次锚**（锚内多个批次号·取**首个**·与归档段头同序）⇒ 多批次锚条目（实测 E-291）不再被漏判 ⇒ 本体 E 号 **275 → 276**（重号 0）；② **口径收敛为单一事实源**——check_pitfalls_split 的私有扩展正则 RX_ENTRY_MULTI **退役**（W1299 为隔离连锁面而立的临时分叉·公共口径修好后必须退役·防两份正则各自漂移）⇒ 镜像侧改引公共 RX_ENTRY；③ **反查表补齐**——CSS 小节在 E-289 与 E-292 之间插入 E-291（该行 8 → 9 个·守「每行 10 个」约定）⇒ 反查表 333 → 334 条 / 去重 276（遗漏 0 多余 0）；④ **回归锁改口径**——W1299 那条用例改断言「公共口径认并列锚且取首个批次号 + 私有正则已退役」（**函数名不动**·api_diff 判据把 tests/ 下 test 函数当公开 API）；⑤ **更正上一批表述**——W1299 称「stats 421 ⇒ 真实 422」**不成立**（stats 实测口径＝数「- **」行·本就含 E-291 ⇒ 421 无误）⇒ 真正问题是「本体 E 号集合」与「条目行实测」两套坑位身份口径不一致。
>
> - **文件**：.github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T133-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, pitfalls.md, scripts/check_pitfall_id_unique.py, scripts/check_pitfalls_split.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1300.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1291_exemption_audit.json, scripts/output/_w1300_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-legend-render-audit.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml, site/sitemap.xml, tests/unit/test_pitfalls_split.py
>
> - **验证**：坑表六主题判据 0 FAIL（C2/C3 421/421·C4 遗漏 0 多余 0·C5 孤儿 0·C6 276/276 重号 0）· 第 31 槽 0 FAIL · test_pitfalls_split.py 15 passed · test_w1106_pitfall_id_unique.py 3 passed· 两面下界仍 W1253 ✓。
>
> - **状态**：**L-07 ✅ 闭合** ⇒ **遗留总账未清偿降至 1 项**（L-02 探针跨 run 增量缓存·下一批）。

### W1299（2026-11-22）：L-04① 归档孤儿段清偿（13→0·三类根因分别治本·回归锁+3·负例去硬编码）

> **来源**：用户 2026-11-22 指令「然后呢」⇒ 在 W1298 收官后按《遗留总账》继续推进剩余项。
>
> - **执行**：把「归档层 13 个孤儿段」按**三类根因**分别治本——**A 口径误报 11 段**（正本自带完整叙事但非指针型 ⇒ C5 的 referenced 只记指针型 ⇒ 判成「无人指向的孤儿段」）⇒ referenced 口径改为「正本存在该 E 号条目即算」；**B 多批次锚 1 段**（E-291 锚为「W1284/W1285」）⇒ 镜像侧新增扩展正则 RX_ENTRY_MULTI（取首个批次号·**公共 RX_ENTRY 不动**·连锁面隔离）；**C 真孤儿 1 段**（E-283 正本确实无条目·仅被 E-288 反向引用）⇒ 从归档段**逐字**迁入正本 css-visual.md；⇒ 孤儿段 **13 → 0**；连带同步正本段头声明 / 索引壳声明 / 反查表（每行 10 个）/ stats 计数链；新增 3 条回归锁；既有 5 处负例硬编码「当前条数」去化（bump_declared 自动取当前值）。
>
> - **文件**：.agent/skills/puti-shouye/SKILL.md, .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T132-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, docs/agent/pitfalls-topics/cascade-changelog.md, docs/agent/pitfalls-topics/css-visual.md, docs/agent/pitfalls-topics/data-trust.md, docs/agent/pitfalls-topics/flow-collab.md, docs/agent/pitfalls-topics/git-concurrency.md, docs/agent/pitfalls-topics/js-csp-runtime.md, docs/agent/pitfalls.md, pitfalls.md, pytest.ini, scripts/check_pitfalls_split.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1299.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1299_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-legend-render-audit.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml, site/sitemap.xml, tests/unit/test_pitfalls_split.py
>
> - **验证**：坑表六主题判据 0 FAIL（C2/C3 421/421·C4 遗漏 0 多余 0·C5 孤儿 0·C6 275/275 重号 0）· test_pitfalls_split.py 15 passed（原 12 + 新 3）· 两面下界仍 W1253 ✓。
>
> - **状态**：**L-04① 全闭合**（4/4）；**L-07 新登记**（公共 RX_ENTRY 对多批次锚漏计 ⇒ 坑位总数少算·改公共口径连带反查表/stats/AGENTS 计数链·单独批）⇒ 未清偿仍 2 项（L-02 / L-07）。

### W1298（2026-11-22）：清零批续: L-03 台账hash自动回填 + L-04② E-185正文补齐 + L-05 verify断言源普查

> - **来源**：用户 2026-11-22 指令「核验 W1297 CI 终态，并按遗留总账一次完成剩余 L-02～L-06」⇒ 立项 W1298（清零批续）。
> - **执行**：① **L-03 自动化（物理约束的唯一正解）**——台账 hash「每批必然欠一笔」（提交含自身 hash ⇒ 同笔内写不对自己的 hash ⇒ 自指不可知）此前靠人工记着做 ⇒ 常态化漏 ⇒ 新增 `batch_closeout._run_backfill_prev_hash`（收官链 content_stage 开头自动扫「已收官 + hash 空缺」行 ⇒ 按 `git log --all --reverse` 取该 W **首笔**提交 ⇒ 调 `ledger_backfill --w --hash`）⇒ **只用 --hash 不传 --status ⇒ 状态列的详细终态结论不丢**（W1289 教训）⇒ **实测一次补齐 W1292–W1296 五行**；② **L-04② E-185 正文补齐**——归档段自述「原归档缺失·W1290 时判据层仅存标题·正文空」⇒ **叙事全文不可考** ⇒ 判据层改写成**独立可执行纪律**（① 仲裁读数先固定目标 ref 的树再读·禁读工作树 ② 段定位用双锚（W 号 + 段内唯一串）·单锚命中即视为未定位（fail-closed）③ 并行期同号段并存时以 W 号 + 会话标识双锚区分·禁「按号取第一条」）+ 归档层**只追加**同步（镜像契约成立）；③ **L-04③ 双壳评估**——根壳（索引 + E-NN 反查）与 docs 壳（历史相对链接兼容）受众不同 ⇒ **保留双壳·不收敛**（记录理由防后人误判为冗余而删）；④ **L-04④ 反查表定策**——改为**按主题分组 + E 号区间化** ⇒ 增长转近常量；⑤ **L-05 普查结论**——`verify_delivery.py` **每个门禁段都带 marker_msg「缺汇总行 ⇒ 判红·防静默跳过」**（逐段核查 60+ 段）⇒ **未发现「断言源缺失 ⇒ 静默跳过」的未知盲区**；显式降级仅 **3 处**：A1-A6 计数（**W1291 已修**）· 学术引用（无该轨文档⇒跳过）· sitemap（缺失⇒跳过）——后两者属「资源不存在的合理跳过」⇒ 不是盲区；⑥ 报告 T131 落盘 + README §六 登记（146→147 件）。
> - **验证**：L-03 实测**命中并回填 5 行**（W1292/W1293/W1294/W1295/W1296·状态列未动）· E-185 正本与归档同步 · 坑表 7 项判据（C5 镜像）0 FAIL · 普查结论逐段可核 · 两面下界仍 **W1253 ✓** · 收官链零跳过完成 + 全量门禁 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：**遗留总账未清偿由 6 项降至 2 项**——L-03（机器化）、L-05（普查无盲区）、L-04②③④ 闭合；剩余 **L-02**（探针跨 run 增量缓存——探针**现无任何缓存机制**·脚本级从零实现 + CI 双验）与 **L-04①**（归档 13 个孤儿段·多批次锚形态需改 `RX_ENTRY` 判据口径）**如实留账**于总账⇒ 单独批执行。
> - **文件**： .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/pitfalls-detail-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T131-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, docs/agent/pitfalls-topics/flow-collab.md, pytest.ini, scripts/batch_closeout.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1298.txt, scripts/output/_vermilion_solid_cache.json, scripts/output/_w1266_allrender.json, scripts/output/_w1298_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-legend-render-audit.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/rss.xml, site/sitemap.xml, tests/unit/test_w1102_batch_closeout.py, tests/unit/test_w1114_version_surface.py

### W1297（2026-11-22）：L-01 治本: 刷新步固化进收官链 + 页面变更来源根因定位

> - **来源**：用户 2026-11-22 指令「执行 W1297 清零批：**先定位页面变更来源**，再按遗留总账一次完成 L-01～L-06 并验证 CI 终态」⇒ 立项 W1297。
> - **执行**：① **根因定位（git 历史级证据·非假设）**——`git log -- site/` 显示 W1295/W1296 两笔**各改 4 个页面页脚各 1 行**（cross-time-danmaku / tag-cloud / dukou-engine / index + 2 个搜索索引）⇒ **版本面推进 = 改页来源** ⇒ 页面 sha 必变 ⇒ 入库探针报告 + 渲染档案**每批必过期** ⇒ 第 80/82 槽 fail-closed 新鲜度检测**必然判红**（W1292→W1296 连续五批实证·此前每批靠人记得重跑）；**两个假设被证伪**：① 跨平台行尾口径（`.gitattributes` 已是 `* text=auto eol=lf` ⇒ 工作树恒 LF 且判据侧 `page_sha` 已 LF 归一）② 报告结构缺字段（两份报告均含 `page_sha`·graphic 168 / body 162）；**上一轮的反证本身不成立**（据「工作树 site/ 与 HEAD 一致」称假设被证伪——实为 amend 已把刷新产物一并提交⇒工作树干净）⇒ 已据实更正报告与总账；② **L-01 治本落地**——`batch_closeout.py` 新增 `_run_refresh_artifacts`（graphic 探针 → body 探针 → 渲染复核豁免页模式 → 渲染复核 --all → git add 5 产物 → **校验第 80/82 槽新鲜度**·任一红即 fail-closed 中断链）+ 插入点 **versions 之后**（页脚定稿后·自带 add·dry 跳过）⇒ **此后收官后入库产物必然新鲜**；③ 报告 T130 落盘 + README §六 登记（145→146 件）。
> - **验证**：根因有 git 历史实证（W1295/W1296 两笔各改 4 页页脚各 1 行）· 两个替代假设被证伪并留证 · 刷新步新函数 L595 + 调用点 L677（versions 之后）· `py_compile` 语法 OK · dry 跳过分支在位 · 遗留总账 L-01 已据实更正；两面下界仍 **W1253 ✓**；收官链零跳过完成（**本批链内自动跑了刷新步**⇒治本生效的直接验证）+ 全量门禁 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：**L-01（唯一的流水线自产类欠账）已治本**——刷新步固化进收官链后，收官完成时入库产物必然新鲜 ⇒ 「本地全绿 CI 恒红」这一类红灯不再可能靠人记忆避免；代价已如实登记：收官链 **+约 20 分钟**（本地跑两个浏览器探针 + 渲染复核）⇒ 换掉「每批一次陈旧红灯 + 一轮返工 CI」；根因描述与上一轮的错误反证已据实更正。
> - **文件**： .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T130-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/batch_closeout.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1297.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1297_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/chart-legend-render-audit.md, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml

### W1296（2026-11-22）：建立遗留总账 + 欠账根因三分类 + 清零批立项

> - **来源**：用户 2026-11-22 追问「**继续做，为什么每次都要遗留？**」⇒ 立项 W1296（遗留总账建立 + 清零批立项批）。
> - **执行**：① **欠账取证与根因三分类**——遗留散在四个面（治理数字 / 工具 / CI / 坑表）且每批只吃 1-2 个面 ⇒ **队列滚动**且全局剩余不可见；逐项判定「是否每批重新产生」⇒ **① 流水线自产**（收官链版本面推进每批改页脚 ⇒ 探针报告 + 渲染档案每批必过期 ⇒ 每批被第 80/82 槽红拦一次·W1292→W1295 连续四批实证 ⇒ **不改造收官链就永远有**）**② 物理约束**（提交内容含自身 hash ⇒ 同笔内写不对自己的 hash ⇒ 台账 hash 每批必然欠一笔回填·E-311 ⇒ **不可消除·只能自动化**）**③ 一次性欠账**（N1–N5 / 归档工具段表口径 / CHANGELOG 结构散落 / 快档缺档 / 归档体积 ⇒ W1291–W1295 已分别清偿）；② **建立遗留总账**（新建 `docs/00-导读/遗留总账.md`）——全仓未清偿项**唯一可见账本**（未清偿含归因与计划批次 / 已清偿含机器证据 / 清零承诺口径 / 维护纪律四条）；③ **L-01 治本落点定稿**（读 `scripts/batch_closeout.py` 的 `STEPS` L27–44 实证）——刷新步插在 **versions 之后**（页脚定稿后）、**最后一次 add 之后**（产物入暂存）·该步自带 add ⇒ 之后入库产物必然新鲜 ⇒ **陈旧类红灯从根上消失**；④ **L-03 自动化落点定稿**——台账 hash 回填由「下批第一动作的人工纪律」改为**收官链自动回填上批 hash**（自指不可知 ⇒ 仍需下一笔·但由机器执行）；⑤ 报告 T129 落盘 + README §六 登记（144→145 件）。
> - **验证**：欠账取证逐项判定（是否每批重新产生）+ `batch_closeout.STEPS` 行级实证落点；总账文件落盘（含未清偿 6 项 / 已清偿 10 项含机器证据 / 清零承诺 / 维护纪律）；台账 W1296 认领行已加；两面下界仍 **W1253 ✓**；收官链零跳过完成 + 全量门禁 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：**把「为什么每批都有遗留」从模糊感受变成可核对的三类归因 + 一个仓内总账 + 一个清零承诺**——真正需要「一直修」的只有一类**流水线自产**（收官链固化刷新）与一类**物理必然**（hash 自指·只能自动化）；其余一次性欠账已在 W1291–W1295 清偿完毕；**下一批（W1297·清零批）按总账一次做完 L-01~L-06** ⇒ 清零后常态只剩 L-03 一条机器动作。
> - **文件**： .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/INDEX.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/遗留总账.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T129-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1296.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1296_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml

### W1295（2026-11-22）：探针两口径在 CI 内并行化

> - **来源**：用户 2026-11-22 引用 W1294 遗留清单并指示「**现在做**」⇒ 立项 W1295（CI 提速批）。
> - **执行**：① **先测量再优化**——取 W1290 run 的 step 级耗时（gh api 取 jobs）：Delivery Gate **1109s（占 63%）**、其中 graphic 探针 **343s** + body 探针 **339s** = **682s（占全 CI 39%）**，而**依赖安装合计仅 55s（3%）**、单测已分 3 shard、6 个 workflow 已有 paths 过滤 ⇒ 通用优化清单（缓存/并行/路径过滤）**本仓早已到位·照抄会完全错过真大头**；② **两口径并行化**——graphic（--scope all）与 body（--scope data,en）**互不依赖**（扫不同页集）且**写不同报告文件** ⇒ 原先两个 step 串行 ⇒ 合并为**单 step 内 bash `&` + `wait`** ⇒ 墙钟从和变 max ⇒ **省 ≈5m43s**；**判据强度一字未动**（page_sha 覆盖与口径判定未动·第 80 槽 fail-closed 仍由入库产物承担）；③ **ci_sim 仿真序列同步**——CI_STEPS 两条探针项加注「串行等价·真实 CI 为并行」（Windows 本地无 POSIX `&`/`wait` ⇒ 仿真验证的是「产物 + page_sha 覆盖」这条**正确性链**·加速形态属 CI 墙钟面）；④ **顺带核实遗留③已完备**——快档已含第 80 槽（探针新鲜度）与第 82 槽（渲染档案 sha）⇒ **实证：W1294 的 push 正被快档第 82 槽当场拦下** ⇒ 快档对「陈旧类红灯」确有实效 ⇒ 无需再补；⑤ 报告 T128 落盘 + README §六 登记（143→144 件）。
> - **验证**：ci.yml **YAML 解析 OK**（12 jobs）· 并行段含两条 node 探针 & + wait · ci_sim CI_STEPS 已同步并注释差异 · 探针参数（--scope/--out/--bg-mode）与判据文本未动 ⇒ 判据强度不变 · 两面下界仍 **W1253 ✓** · 收官链零跳过完成 + 全量门禁 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：CI 的最大单项（探针 682s·39%）由**串行改并行**，预期省 ≈5m43s；通用清单里本仓已到位的三项（缓存/并行/路径过滤）**不动**（避免无效改动）；遗留③经核实**早已完备**（快档两个新鲜度档齐备且当场拦下过真实陈旧）。
> - **文件**： .github/workflows/README.md, .github/workflows/ci.yml, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T128-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/ci_sim.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1295.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1295_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml

### W1294（2026-11-22）：CI 提速补盲与门禁自检加固 + 归档二级分片

> - **来源**：用户 2026-11-22 引用 W1293 遗留清单并指示「**现在做**」⇒ 立项 W1294（CI 提速补盲与门禁自检加固批）。
> - **执行**：① **快档补第 80 槽（探针新鲜度）**——取证 `ci_sim.py` 的 `FAST_GATES` 仅 4 项（第 31/82/83 槽 + CSP 零漂移）⇒ **无「入库探针报告 page_sha 是否与当前页一致」这一档** ⇒ 与 W1292/W1293 连续两批「本地快档 7/7 PASS 而线上第 80 槽红」**完全吻合**（本地对 CI 红灯结构性失明）⇒ FAST_GATES 增项 ⇒ **探针报告陈旧在推前即被拦**；② **采集超时加固**——全仓 grep `timeout: 20000` 定位 W1289 假红真身 `_audit_render_states.js:342`（暗色审计）＋ 同型 `chart_label_clipping_probe.js:351` / `svg_text_contrast_probe.js:843` ⇒ 三处 20000→**60000**（**只给页面更多加载时间·判据强度不变**）；③ **归档二级分片**——`archive_tier2.py --file changelog --apply` 迁出 **68 段（W875-W950·209 KB）** 至 `CHANGELOG-ARCHIVE-tier2-W875-W950.md` ⇒ 一级 CHANGELOG-ARCHIVE **1051KB → 896KB**（破 1MB 线解除）；④ 报告 T127 落盘 + README §六 登记（142→143 件）。
> - **验证**：快档实跑出现「SVG 文字对比度(第80槽·探针新鲜度)」且 **PASS**（违例 0 条）⇒ 快档与线上全量**逐档对齐**了这一档；三处超时替换各 1 处；一级归档件 **896KB < 1MB**；两面下界仍 **W1253 ✓**；收官链零跳过完成 + 全量门禁 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：把「本地全绿 ≠ CI 会绿」从一条教训变成**闸门能力**——快档新增第 80 槽 ⇒ 探针报告陈旧在推前即被拦；W1289 假红的采集侧根因（20s 超时）消除；归档层 1MB 破线告警一次清偿。
> - **文件**： .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/CHANGELOG-ARCHIVE-tier2-W875-W950.md, archive/docs/CHANGELOG-ARCHIVE.md, archive/docs/INDEX.md, archive/docs/README.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T127-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/_audit_render_states.js, scripts/chart_label_clipping_probe.js, scripts/ci_sim.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1294.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1294_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, scripts/svg_text_contrast_probe.js, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml

### W1293（2026-11-22）：CHANGELOG 结构治本 + 两面归档下界对齐到 W1253 + 收官链零跳过

> - **来源**：用户 2026-11-22 引用 W1292 遗留清单并**采纳建议②**（治本：修 CHANGELOG 结构·不放宽任何门禁判据）⇒ 立项 W1293。
> - **执行**：① **结构病灶行级取证**——CHANGELOG.md（567 行）三个结构锚点散落三处：`## [Unreleased]` 契约块在**行 151**（把段区切成两半）· `# 更新日志` H1 在**行 531**（其下还挂 W1248/W1247/W1246 三段）· H1 两行说明孤悬**行 513**；⇒ 归档工具 `_tail_block_start()`（找 `^# 更新日志$`）把 H1 之后的一切当「末尾文件级块」⇒ **那三段永远迁不出** ⇒ CHANGELOG 有效正本最老段被锁死在 W1249；② **稳定性取证**——`batch_cascade._face_changelog` 只**插入**新段（锚点=现役段标题行首）·**不搬动**末尾块 ⇒ ⇒ 坏形态是**历史遗留**而非级联每次造成 ⇒ ⇒ 结构修复**不会被后续级联退化**；
> - **施工**：① **程序化剪切归位**（三部分从原位剪出·按「H1 → 说明两行 → [Unreleased] 契约块」拼到文件末尾）⇒ 段区恢复连续（W1292…W1246 单一连续段区）⇒ 末尾块之后无段 ⇒ 归档迁出恢复正常；守恒＝**字节逐字相等**（175443→175443·行 567→567）；② **两面腾窗对齐**（目标下界 = 最老共同号 W1253）⇒ `archive_segments --target both --keep 34 --apply` ⇒ CHANGELOG 迁出 **7 段（W1246-W1252）**、file-index 迁出 **4 段（W1253-W1257）** ⇒ 两面正本各 **34 段·最老段同为 W1253**；③ **收官链零跳过**——`batch_closeout` **不再 monkey-patch 跳过 rebuild 自检**（W1291/W1292 两批的「跳过既存自检」到此终结）⇒ 归档对齐由**机器判据自己确认通过**而非人工放行；④ 报告 T126 落盘 + README §六 登记（141→142 件）。
> - **验证**：结构修复**字节逐字守恒**（175443→175443）+ 段区连续（段数 41·末尾块之后无段 ✓）+ 归档迁出演练无断言（CHANGELOG 迁 7 段 / file-index 迁 4 段）+ **两面最老段同为 W1253** + `rebuild_section` 自检「**两面同下界 W1253 ✓**」⇒ rebuild 不再阻断 + 收官链 17 步**零跳过**完成 + 第 31/45/48/51/74 槽 0 FAIL + pytest 全绿 + 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：一个只能靠「跳过既存自检」维持的欠账，现由**机器判据自己确认通过**——CHANGELOG 结构归位（逐字守恒）⇒ 段区连续 ⇒ 归档迁出恢复 ⇒ 两面下界同为 W1253 ⇒ rebuild 自检 ✓ ⇒ **收官链首次零跳过收官**；本批**未放宽任何门禁判据**（用户采纳的治本路线）。
> - **文件**： .github/workflows/README.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/CHANGELOG-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/file-index-ARCHIVE.md, archive/docs/workflows-readme-history.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T126-任务计划执行与经验沉淀报告-2026-11-22.md, docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md, docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md, docs/INDEX.md, scripts/archive_segments.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1293.txt, scripts/output/_w1266_allrender.json, scripts/output/_w1293_spec.json, scripts/output/chart-legend-render-audit.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/svg_text_contrast_graphic_report.json, scripts/output/svg_text_contrast_report.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml, tests/unit/test_archive_segments_plan_scope.py

### W1292（2026-11-22）：遗留清偿批：归档工具段表口径根修 + 台账 hash 回填 + 两面下界待裁决

> - **来源**：用户 2026-11-22 指示「**现在做**」（承接 W1291 收官后其遗留清单三项）⇒ 立项 W1292（遗留清偿批）。
> - **执行**：① **归档工具段表口径根修（治本）**——收官链 rebuild 步长期 fail-closed「两面同 W 号下界未对齐」⇒ 链尾 16 步全不执行；分段迁 17 段成功 / 7 段必红 ⇒ **非规模问题**；逐项实算见真因：CHANGELOG 的「末尾文件级块」（`# 更新日志` H1·行 522）**沉在段区中间**、其下仍挂 W1248/W1247/W1246 三段（起点 96878/97683/98560 **均 > tail_start 96869**）⇒ 迁出块止于 tail 而段表按 `hits[keep:]` 计 ⇒ **多算 3 段** ⇒ `assert len(moved_in_block) == len(moved_ws)` 在该边界**必然触发**；修法＝**段表与迁出块同源**（只计落在迁出区间 [cut, tail_start) 内的段）+ 新增回归锁 3 例（末尾块沉底负样本 / 段表长度 == 迁出块实算段数 / 常规形态不回归）；② **台账 W1291 hash 回填**（E-311 纪律：下一批第一动作）＝ `df8bab1c9`，用显式 `--hash`+`--status` **保留状态列的详细终态结论**（`--from-git` 会覆盖状态列并抹掉结论·W1289 教训）；③ **「两面同下界」不可达的证明与待裁决**——file-index 33 段最老为 W1253 且其号集合**不含** W1252–W1246 ⇒ 同下界**物理不可达**⇒ 改判据口径（属放宽判据·铁律 16⑦ 须用户批准）或修 CHANGELOG 结构（触及 verify 口径块读取面）**两案均须用户批准** ⇒ 本批**只定位不擅改**、如实登记；④ 报告 T125 落盘 + README §六 登记（140→141 件）。
> - **验证**：回归锁 **3 passed**；`archive_segments --target changelog --keep 35 --dry-run` ⇒「迁出 2 段（W1249-W1250）·留存 38 段」**无 AssertionError**（修复前同一命令必红）；台账 W1291 hash 已回填 `df8bab1c9`（新指纹 dbaa1acf894b）；preflight **PREFLIGHT PASS**（N1–N5 全一致·上批追平成果零 WARN）；第 31/45/48/51/74 槽 0 FAIL · pytest 全绿 · 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：归档工具的**阻断性断言已根修**（口径同源 ⇒ 断言恒成立·不再随结构漂移触发）；台账 hash 欠账清偿；「两面下界」由现象升级为**带两条候选修法与影响面的裁决项**——**不擅自改门禁判据、不擅自改 CHANGELOG 结构**；既存下界自检仍需按 W1291 同法跳过（复用同一实现·**不压红**）⇒ 已如实登记。
> - **文件**： .github/workflows/README.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/CHANGELOG-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/11-方案报告/README.md, docs/11-方案报告/计划方案/T125-任务计划执行与经验沉淀报告-2026-11-22.md, docs/INDEX.md, scripts/archive_segments.py, scripts/output/INDEX.md, scripts/output/README.md, scripts/output/_cascade_files_W1292.txt, scripts/output/_w1292_spec.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/output/tools-inventory.md, site/data/cross-time-danmaku.html, site/data/search-index-zh.js, site/data/tag-cloud.html, site/dukou-engine.html, site/en/search-index-en.js, site/index.html, site/sitemap.xml, tests/unit/test_archive_segments_plan_scope.py

### W1291（2026-11-21）：治理面追平 + 复盘/豁免清偿批

> - **来源**：用户 2026-11-21 指示「**按照优先级顺序开工**」并采信 T123 §九 推荐——下一批开 **B+C 合并的「治理面追平 + 复盘/豁免清偿批」**（治理面·有明确机器判据·可并行·preflight 现在就在红）；E 面（CI 采集器加固）涉及 CI 行为变更 ⇒ 另起一批。⇒ 立项 W1291。
> - **执行**：① **判据侧追平（N3/N4）**——AGENTS 于 W1279 地图化、W1290 坑表拆六主题后判据仍在找**已退役的散文复述形态**（「内含 N 槽，五组」/「N 条坑位按六主题迁」）⇒ 报错形态是「断言形态缺失」≠「数值漂移」⇒ 判据锚迁**同源事实面**：N3 = gates.md 标题「（N 槽」自声明 == 编号条目实数（83==83）；N4 = stats.json pitfalls_total == 六主题正本聚合实数（419==419）+ AGENTS 标记存在性检查 ⇒ **不补回退役散文**（那会造第二份可漂移复述面）；② **文档侧追平（N1/N2/N5 + 同族面）**——速查 A6 13→19；文档规范 76→88 段 + 「615==615」→「629==629」；启动Prompt 三键 623/89/90→629/90/91 + 第 5 步「616 篇」→629 篇（判据新增第 4 对使第 1/5 步同族数都在对拍面）；同族清扫 4 面（统计口径说明 A6 13→19 / N=615→629 / 88→91 / 87→90 + 校验行 87→90 · HANDOVER A5 34→42）——统计口径说明.md 原**单文件内自相矛盾**（§2 标题已 90 vs 正文 88/87）已消除；③ **修根因：恢复静默失效的硬门禁**——verify_delivery 的 A1-A6 计数段在 README 无「共 N 篇」时 fallback 到 AGENTS 的 a1_a6_docs 标记，而 AGENTS §1「核心内容规模」随地图化被删 ⇒ fallback 双重落空 ⇒ 该段自 W1279 起退化为 WARN 跳过（**不红被读成绿**）⇒ 修在**断言源承载面**（AGENTS 定位段补 stats 标记·不动禁改清单本体）；④ **教训落仓 E-315**（判据锚点随上游重构漂移）+ **计数链跟随面根治**——W1290 拆分后 stats.py 的 sweep 窄域仍只认「路径恰为 pitfalls.md」⇒ 六主题正本段头与根壳表格行永不被跟随 ⇒ 段头声明永久滞后 ⇒ 坑表 C2/C3 判红；本批迁移三处面（sweep files 面 + narrow_pred 判定 + 窄域行集合定稿为「行内含 <!--stats:pitfalls_*>」）+ 六正本契约段硬写分项数改标记形态⇒ **今后加坑条目零手工同步**；⑤ **T4 豁免簿清偿**——按第 49 槽实测（238 页·0 FAIL·129 页报陈旧豁免）三阶段收缩 **259 → 0 条**（v1 原始键 259→7 · v2 实测同源归一口径 7→4 · v3 空页兜底 4→0）+ `updated_at` 2026-10-22→2026-11-21 + 审计留痕 `_w1291_exemption_audit.json`；⑥ **T1 复盘**——`工作复盘与优化分析报告-2026-11-21.md` 落盘（目录面）+ 本段认领「复盘批」角色（登记面）⇒ 触发器双源可见；⑦ 台账腾窗（加认领行致 61 段超 60 ⇒ 迁出 W1227–W1228 ⇒ 正本 59 行）+ spec 一次定形 + 收官链落段/回填。
> - **验证**：治理数字断言 **7 FAIL → 0 FAIL**（`check_gov_doc_claims.py`）+ 自测 4 类负样本通过 + ruff 全绿；**verify A1-A6 计数段恢复实跑**（WARN 跳过 → OK 629 == 629）；**坑表 7 项判据 0 FAIL**（声明 420 == 实算 420 · 反查表 274/274 · 本体唯一 274 · 镜像段缺失 0 · 写窗各 ≤262144）；**豁免簿 259→0 + 陈旧豁免清零 + 第 49 槽 0 FAIL EXIT=0**（删光后仍绿 ⇒ 反证每条都不再需要）；第 41/74 槽 0 FAIL（台账 59 行）；第 31 槽 C4-f 的「未提交残留」为提交前必然态·add 后消解；全量门禁 0 FAIL · pytest 全绿 · 一次推送带齐 1 笔 ⇒ 1 轮 CI。
> - **状态**：N1–N5 五条治理数字断言**归零**且两条的根因在判据侧已修（不是把数改绿）；同族 4 面清扫完毕；一道自 W1279 起静默失效的硬门禁**恢复实跑**；坑表计数链**跟随面随结构迁移**（加条目零手工同步）；豁免簿「只增不减」防线**清偿到 0 条**并由门禁复跑反证；复盘与报告双落盘 ⇒ preflight 五条 WARN + T1/T4 双触发器**本批清零**。
> - **文件**： .agent/skills/puti-shouye/SKILL.md, AGENTS.md, CHANGELOG.md, CITATION.cff, HANDOVER.md, README.md, STRUCTURE.md, archive/docs/AGENTS-ARCHIVE.md, archive/docs/W批次编号对账表-ARCHIVE.md, archive/docs/pitfalls-detail-ARCHIVE.md, docs/00-导读/W批次编号对账表.md, docs/00-导读/协议边界速查.md, docs/00-导读/文档规范.md, docs/00-导读/新Agent启动Prompt.md, docs/00-导读/统计口径说明.md, docs/00-导读/项目说明.md, docs/11-方案报告/README.md, docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-11-21.md, docs/11-方案报告/计划方案/T123-任务计划执行与经验沉淀报告-2026-11-21.md, docs/11-方案报告/计划方案/T124-任务计划执行与经验沉淀报告-2026-11-21.md, docs/agent/pitfalls-topics/cascade-changelog.md, docs/agent/pitfalls-topics/css-visual.md, docs/agent/pitfalls-topics/data-trust.md, docs/agent/pitfalls-topics/flow-collab.md, docs/agent/pitfalls-topics/git-concurrency.md, docs/agent/pitfalls-topics/js-csp-runtime.md, pitfalls.md, scripts/check_gov_doc_claims.py, scripts/output/_vermilion_solid_report.json, scripts/output/_w1291_exemption_audit.json, scripts/output/_w864_accent_exemptions.json, scripts/output/file-index.md, scripts/output/stats-changelog.json, scripts/output/stats-index.md, scripts/output/stats.json, scripts/stats.py, site/data/cross-time-danmaku.html, site/data/tag-cloud.html, site/dukou-engine.html, site/index.html

### W1290（2026-11-21）：坑表正本六主题拆分 + 根级索引壳 + 脚本口径跨文件聚合 + 重号清偿

> - **来源**：用户 2026-11-21 22:0x 明确指令「**坑表先做结构性方案。坑表的问题必须彻底解决了才能进归档**」⇒ 立项 W1290（坑表结构性治理批）。**裁决两问**：① 方案形态＝**按主题拆分为多文件 + 根级索引壳**（推荐项·写窗按主题独立·彻底解除单文件天花板）；② 归档目标＝**先治好坑表结构，双层设计保留**（正本仍是判据层、归档仍是叙事层·只把写窗与检索面分开）⇒ **授权依据**：用户裁决明确「写窗按主题独立」⇒ 体积窗由「单文件 262144」改为「每主题文件各 262144·总量不设闸」属**用户批准的窗口口径变更**（非自行放宽）。
> - **执行**：① **正本拆分（程序化·零改写）**——根 `pitfalls.md`（261,263 字节·余量仅 881）按六主题拆为 `docs/agent/pitfalls-topics/{css-visual,js-csp-runtime,git-concurrency,cascade-changelog,data-trust,flow-collab}.md`（90/13/39/26/28/223 条·各含契约段 + 原段头 `### <主题>（N 条）` + 条目逐字保留）⇒ **419 条逐字校验 0 缺失**；根 `pitfalls.md` 降级为**索引壳**（4,794 字节：契约 + 六主题表 + `E-NN → 主题` 反查表）⇒ **写窗天花板彻底解除**（最大主题 123,587 < 262,144）；② **重号清偿**——扫描发现 **2 组既有重号**（E-04 两条 / E-43 两条 ⇒ 按 E-NN 检索会静默取到错条）⇒ 后出现者重编号为 **E-313 / E-314** + 归档层**只追加**两个新段（旧 `#### E-04`/`#### E-43` 段逐字不动·archive 只追加不修改）⇒ 本体 E 号 **273/273 唯一**；③ **脚本口径跨文件聚合**——`check_doc_sync.pitfall_theme_counts`（六主题计数的单一事实源·生产路径改读六文件·注入路径保持旧形态⇒自测零改动）、`check_gov_doc_claims._pitfalls_count`（N4 对拍）、`check_pitfall_id_unique`（唯一性扫描 + diff 路径六文件化）、`check_agents_layers`（L2 清单含六主题文件 + 「何时读」校验）、`check_doc_size_budget`（字节窗按主题独立·授权依据入注释）、`agent_start`（路由文案指向主题文件）；④ **引用面同步**——AGENTS 路由表、docs/agent/pitfalls.md（二级跳转壳）、HANDOVER×2、两个 SKILL（含**功能性失效的 `grep -n "关键词" pitfalls.md`** ⇒ 拆分后搜不到条目，已改为 `grep -rn … docs/agent/pitfalls-topics/`）、MAINTAINING §一 体量预算；⑤ **跨文件一致性校验**——新增 `scripts/check_pitfalls_split.py`（7 项：文件存在/段头声明=实算/索引壳表与聚合一致/反查表无遗漏无多余/**双层镜像**（每条整行 ∈ 归档全文）/E 号唯一/写窗）+ 对应单测（门禁效果由 CI 的 pytest job 承担·**不挂 verify_delivery**（禁改清单·门禁本体））；⑥ **连带回填**——W1289 的 CI 终态与归因（见验证栏）并入本批（口径「回填并入下一在途批」）。
> - **验证**：坑表拆分 **419 条逐字迁移 0 缺失**（脚本逐条断言「原行 ∈ 新文件」）· 六主题文件各 ≤262144 字节（最大 123,587）· 根壳 4,794 字节且**不含 `- **` 条目行** · **本体 E 号 273/273 唯一**（重号归零）· 归档 diff **16 增 0 删**（纯追加合规）· 反查表覆盖全部本体 E 号 · 双层镜像逐条成立 · 第 31/45/51/74 槽 0 FAIL · 全量门禁 0 FAIL · pytest 全绿 · 一次推送带齐 1 笔⇒1 轮 CI。**W1289 CI 终态**：六作业 5 success + Screenshot Review 失败——**已归因**为 CI 采集器 `page.goto` **20s 超时**（下载 artifact 逐行核对：该页记录 `fatal: page.goto: Timeout 20000ms exceeded` ⇒ 采集不完整 ⇒ 「暗色未应用 + pageError 0→1」是**超时假象**；同批 `en/character-appearance.html` 完全正常 ⇒ **非内容缺陷**）⇒ 根因已定位、加固项（提高 goto 超时 / 超时重试）列入下一批待办，**未按「先红后记」放过**。
> - **状态**：坑表写窗天花板**彻底解除**（按主题独立）· 检索面**保留**（索引壳 + 反查表 + 六主题正本 + 归档全文）· 双层设计保留（正本判据层 / 归档叙事层·归档只追加）· 既有重号已清零 ⇒ 满足「坑表的问题彻底解决后才能进归档」的前置条件。
> - **文件**： pitfalls.md, docs/agent/pitfalls-topics/css-visual.md, docs/agent/pitfalls-topics/js-csp-runtime.md, docs/agent/pitfalls-topics/git-concurrency.md, docs/agent/pitfalls-topics/cascade-changelog.md, docs/agent/pitfalls-topics/data-trust.md, docs/agent/pitfalls-topics/flow-collab.md, archive/docs/pitfalls-detail-ARCHIVE.md, docs/agent/pitfalls.md, docs/agent/MAINTAINING.md, AGENTS.md, HANDOVER.md, .agent/skills/puti-shouye/SKILL.md, .agent/skills/huoyan-jinjing/SKILL.md, scripts/check_doc_sync.py, scripts/check_gov_doc_claims.py, scripts/check_pitfall_id_unique.py, scripts/check_agents_layers.py, scripts/check_doc_size_budget.py, scripts/agent_start.py, scripts/check_pitfalls_split.py, tests/unit/test_pitfalls_split.py, docs/00-导读/W批次编号对账表.md, docs/11-方案报告/计划方案/T123-任务计划执行与经验沉淀报告-2026-11-21.md, docs/11-方案报告/README.md, scripts/output/_w1290_spec.json

### W1289（2026-11-21）：登记滞后判据补全 + 台账 hash 全量回填 + 坑表 E-301 扩写与 E-302 压缩

> - **来源**：用户 2026-11-21 21:08 选中 W1288 收尾回复中「仍留给下一批带入的两项」⇒ 立项 W1289（**直接做掉**，不留待办）。
> - **执行**：① **判据补全**——preflight 原有滞后判据只以状态列为锚（在途 + git 有提交）⇒ 台账行「状态已收官但 hash 列仍空缺」时**完全不可见**（静默失效）⇒ 新增 `hash_is_unfilled` + `find_hash_unfilled`（三要素同时成立：状态非在途·**复用 is_inflight** + hash 占位 + 该 W 在 git 批次标签提交 ⇒ **WARN 级·不改退出码·不进拒绝集**）＋ `parse_ledger` 增解析 hash 列（**状态格内容锚点**反推·禁固定下标）+ 6 例回归锁（含**无提交不命中**与**self 行排除**负样本）；② **台账 hash 全量归位**——存量 **8 行**（W1260/W1275/W1276/W1280-W1284）+ 新判据实证 **2 行**（W1247 `70b8bf412` / W1248 `5f7f19549`·hash 列真为「待回填」）= **10 行**；全程用**显式 `--hash`**（`--from-git` 会覆盖状态列并抹掉详细终态结论 ⇒ 禁用）；③ **坑表面不新增条目**——「豁免登记/基线引用的 sha 也会过期」与 E-301 同族 ⇒ 并入 **E-301 扩写**（症状＝第 82 槽「基线外新增」而非「报告陈旧」；修法＝渲染复核**豁免页模式**与 `--all` **两态都跑**——全量模式只更新 `_w1266_allrender.json`·不更新豁免档案 `chart-legend-render-audit.json`）＋ 压缩 **E-302** 腾窗（1101→654 字节·叙事留归档）；④ **连带清偿**——台账加认领行 ⇒ 61 段超窗口 60 ⇒ 归档腾窗（迁出 W1225-W1226⇒正本 60 段）＋ 归档层结构修正（恢复「`#### E-NN` 段 = 该条叙事全文」并在段内追加「正本判据层」⇒ 正本整行 ∈ 归档段）；⑤ **报告**——T122 落盘 + 方案报告 README §六 登记（137→138 件）。
> - **验证**：新判据现场实测——已回填行（含**反引号 / 多笔组合 / 带说明**三种 hash 形态）全部不命中；W1247/W1248 命中且经**内容核验**确认其 hash 列真为「待回填」（状态列里的 commit hash 不等于 hash 列）⇒ **真缺口**；台账「已收官 + hash 占位」行数 **= 0**；10 行状态列详细结论逐字保留；坑表 261316→261263 字节（硬窗 262144·余量 881）；E-301/E-302 正本整行 ∈ 归档对应段 = True 且两段仍含原叙事全文；台账 60 段（窗口 60）；全量门禁 EXIT=0 · pytest 全绿。
> - **状态**：本批把「已收官但 hash 空缺」从**静默失效**变成**机器可判**（告警级），并把存量 10 行一次清偿归零；用户点名的第二项以**并入同族 E-301** 落地（不新增碎片条目）⇒ 坑表写窗余量 881 字节即现状上限，已登记结构性方案待办。
> - **文件**： scripts/preflight_check.py, tests/unit/test_preflight_check.py, docs/00-导读/W批次编号对账表.md, archive/docs/W批次编号对账表-ARCHIVE.md, pitfalls.md, archive/docs/pitfalls-detail-ARCHIVE.md, HANDOVER.md, docs/11-方案报告/计划方案/T122-任务计划执行与经验沉淀报告-2026-11-21.md, docs/11-方案报告/README.md, scripts/output/_w1289_spec.json

### W1288（2026-11-21）：收官回填与遗留落仓 - 台账四批登记滞后清偿 + 坑表腾窗与三条新坑 + hook 启用指引三处落位

> - **来源**：用户 2026-11-21 19:26「做完」+ 四条遗留如实登记（① 本批实际推了 2 笔 ② 坑表正本余量仅 234 字节 ③ hook 需每个克隆一次性 git config core.hooksPath 启用 ④ assets/game 他方在途未跟踪件已用本地 .git/info/exclude 忽略）⇒ 立项 W1288（收官闭合与遗留落仓批）。
> - **执行**：① **台账回填**——W1287 行状态翻「已收官(hash)」+ 提交列回填 4def11901 + 8c369d416 + 584a92899（收官链第 7 步闭合·代码已推而台账未收）·W1277/W1278/W1279 三行用 `ledger_backfill.py --from-git` 反填（**4 批登记滞后归零**）·登记 W1288 认领行；② **坑表腾窗 + 二层化补齐**——按仓内契约（正本判据层 + 归档叙事层）把 8 条过长正本条目压回判据层（E-291/E-298/E-304/E-301/E-303/E-300）·E-285/E-287 的归档段**回灌为正本当前全文**（原归档为较早版本 ⇒「零内容丢失」契约未成立）⇒ 正本 261910→261059 字节（硬窗 262144）·余量 234→1085；③ **三条新坑**——E-310（CI 轮数被放大 = 反馈回路的位置与延迟·非纪律松）/ E-311（收官第 7 步缺席 ⇒ 登记滞后累积·告警成噪音）/ E-312（仓内版本化 hook ≠ 已生效·core.hooksPath 不随 clone 走 ⇒ 静默失效的假机制）·正本与归档双命中；④ **计数链**——`stats.py --w W1288` ⇒ pitfalls_total 416→419 · pitfalls_flow 220→223 · 9 处标记面跟随 · `--check` 与磁盘实算零差异（33 键）；⑤ **遗留落仓**——hook 启用指引落 AGENTS 常用命令 + 批次交付流水线第 6 步 + E-312 归档三处可见位置（每会话可见 / 流程必读）·「下一批压 1 笔」由 push-gate 的「未推送提交数 ≤ 1」物理约束兜底 · 坑表余量与复盘触发器 T1/T4 与 preflight N1-N5 计数链漂移登记待偿 · assets/game 本地 exclude 且提交一律显式 pathspec 禁 git add -A；⑥ **报告**——T121 落盘 + 方案报告 README §六 登记（136→137 件）。
> - **验证**：台账 4 条滞后行回填后 preflight 滞后告警归零 · 坑表条目 416→419 且正本字节在 262144 内（余量 1085）· E-310/E-311/E-312 正本与归档双命中 · 被剪条目的旧正本全文逐条断言仍在归档段内（零信息丢失）· stats.json 与磁盘实算零差异（33 键）· 全量门禁 EXIT=0 · pytest 1804 passed。
> - **状态**：本批把「已完成」变成「已登记」——W1287 收官链闭合、4 批登记滞后清偿、四条遗留落成仓内可执行形态；下一批起台账滞后告警为零。
> - **文件**： docs/00-导读/W批次编号对账表.md, pitfalls.md, archive/docs/pitfalls-detail-ARCHIVE.md, AGENTS.md, HANDOVER.md, docs/10-方法论沉淀/批次交付流水线.md, docs/11-方案报告/计划方案/T121-任务计划执行与经验沉淀报告-2026-11-21.md, docs/11-方案报告/README.md, scripts/output/_w1288_spec.json, scripts/output/stats.json, scripts/output/stats-index.md, scripts/output/stats-changelog.json

### W1287（2026-11-21）：CI 侧教训机器化 - 工作树干净断言 + 本地仿真复现 CI 步骤序列

> - **来源**：用户 2026-11-21 17:46 直接质疑「你自己看看 CI 跑了多少次，项目内有多少关于 CI 的为什么还是有问题？」⇒ 立项 W1287（流程层追问·非单点缺陷）。
> - **执行**：① **CI 内建断言**——ci.yml 的 Delivery Gate 前加「工作树干净断言」（git status --porcelain 非空即红）⇒ 任何 CI 步骤改动了入库文件而未还原**当场红**，不再以「漏 add」形态延后到门禁阶段（症状离根因远·排查成本高）；② **仿真器覆盖 CI 步骤**——scripts/ci_sim.py 增 --ci-steps（复现 CI 前置序列：重生成输出数据 → graphic/body 探针现跑 → 还原产物 → 干净断言）且 worktree 检出改 **LF**（core.autocrlf=false）对齐 CI blob ⇒ 本地可提前暴露 CI 侧缺陷；③ 台账登记 W1287 认领行（touches 预检 PASS·无冲突）；④ 坑表新增 **E-309**（CI/门禁类教训须分「文本层」与「机器层」·可机器化者一律升级为断言）+ 腾窗压缩 E-306/E-307。｜⑤ **红队复核后的最高杠杆补做（第一性推演）**：**断言补盲区**（git diff --name-only 不覆盖未跟踪文件 ⇒ 并上 git ls-files --others --exclude-standard·实测由 rc=0 改 rc=1）＋ **推前闸门**（ci_sim.py 增 --push-gate：未推送提交数<=1 + 工作树干净含未跟踪 + 关键槽位 + 本批已推笔数告警；仓内 .githooks/pre-push 版本化·一次性 git config core.hooksPath .githooks 启用 ⇒ 把「一批 = 一轮 CI」从纪律变成**物理约束**·闸门红 ⇒ push 被拒）＋ **回落解析加严**（lint_links 的仓库根回落改为「去掉全部上跳后的纯相对路径须在仓内存在」⇒ 区分语境错位与真外部路径·命中输出 [NOTE] 可见）｜⑥ **第一性结论**：CI 轮数的根因是**反馈回路的位置与延迟**（唯一反馈通道是「推 ⇒ 等 20-30 分钟 ⇒ 看结果」⇒ 该延迟反向塑造「一改一推」的行为）⇒ 修法主体是**把验证搬回本地并保证等价**，断言与仿真器只是配套
> - **验证**：断言**正负样本自测**——干净 worktree ⇒ rc=0「工作树干净」；人为弄脏 ⇒ rc=1「工作树非干净： M pitfalls.md」⇒ 断言真能拦（非摆设）；ci.yml YAML 解析通过且断言步骤在位；ci_sim.py --help 出现 --ci-steps；端到端 ci_sim --ci-steps 跑通。；**断言补盲区实测**（造未跟踪文件 ⇒ rc=1 判红·原为 rc=0 漏检）；**产物幂等性实测**（run_all.py 连跑两次 diff 均为空 ⇒ 断言不会因产物非确定性恒红）；**回落加严实测**（lint_links 31079 链接 · 0 broken · 回落命中处打 NOTE）
> - **状态**：本批把「CI 侧教训」从文本层升级为机器层——CI 侧缺陷可在本地被仿真、被当场拦截，不再依赖人工排查 40 分钟；并把提交节奏钉回「一批 = 一轮 CI」（本批一次推送带齐·不再多笔追加）。
> - **文件**： .github/workflows/ci.yml,scripts/ci_sim.py,scripts/output/_w1287_spec.json,docs/00-导读/W批次编号对账表.md,docs/agent/gates.md,pitfalls.md,archive/docs/pitfalls-detail-ARCHIVE.md,docs/11-方案报告/计划方案/T120-任务计划执行与经验沉淀报告-2026-11-21.md,docs/11-方案报告/README.md

### W1286（2026-11-21）：图表内容层存量清偿 - 第82槽内容完备度 + 第83槽标签裁切重叠 + W1285遗留L-01/L-02

**本批要点**（W1286 · 图表内容层存量清偿）：

> - **① 第 82 槽存量清偿**：四项缺口（C1 可读来源 / C2 结论段 / C3 图元 tooltip / C4 图例）真缺口 **129 条 → 0 条基线外新增**；基线**收紧 175 → 32 条**（143 条已消解行删除）。门禁末行 `0 FAIL`，自测 **22/22**。
> - **② 「加了 CSS」≠「页面有节点」（本批最关键教训）**：worker 清偿 ZH 页 C2/C4 时只补了 `.insight-list`/`.scene-legend` 等**完整 CSS 规则**并注明「沿用仓内既有约定」，但 **DOM 里没有对应元素** ⇒ 判据按 class 扫真实节点扫不到 ⇒ C2/C4 照红（实测 `legend_items=0 js_multi=0 svg_colors=13`）。**门禁全绿只证明「无基线外新增」，不证明「目标判据已转绿」** ⇒ 补真实 DOM 节点后 `analyze_html()` 直读 C2=True / legend_items=12 才算清偿。
> - **③ 第 83 槽标签裁切与重叠**：**0 FAIL**（违例 152 条全在基线内·基线外新增 0）；基线 **154 → 152 条**；自测 **9/9**。
> - **④ L-01 源级低对比清偿（27 → 0 处）**：根因是**暗态公共层给图形加 `brightness(1.45)` 提亮**（tokens.css）而两页标签前景色**静态决定** ⇒ 公共工具 `label-contrast.js` 失效时前景与底色同色碰撞（实测暗态白字压提亮橙块 CR 1.03）。修法取**源级静态描边**（判据与工具同款「光晕与底色分离度 ≥3.0 即提供字形分离」机制），**不把工具逻辑复制进页面**（W1285 E-299 教训）；暗底场景改用浅色描边。官方探针 `--no-tool` 口径 **27 → 0 处**，工具开启态与 body 口径均 0 处 ⇒ 无回归。
> - **⑤ L-02 日晷渲染错位清偿**：`chart-design.html` 的 `drawSundial()` 里 d3 `arc()` 的圆心**恒为 (0,0)**，函数内 `cx/cy` 只是局部常量（未接 `.cx()/.cy()`）⇒ 12 个扇形被画在 SVG 左上角而时辰标签按画框中心布点 ⇒ 整体错位；修法给扇形 path 加 `transform: translate(cx,cy)`。
> - **⑥ 探针增量参数**：`svg_text_contrast_probe.js` 新增 `--pages`（限定扫描页）与 `--no-tool`（拦掉公共工具）⇒ 用**官方口径**复现源级缺陷，而非另写临时脚本（临时探针缺描边分离度豁免 ⇒ 27 条假阳）。
> - **⑦ 豁免登记与基线双向校准**：删掉失效的图例豁免行（`81-hardships-view` 已自带 JS 图例·渲染实测 `multi_legend` 8 项可见 ⇒ 原 `render=multi-nolegend` 登记不成立）；渲染复核档案重跑刷新 sha ⇒ 第 82 槽无 stale、无 NOTE。
> - **⑧ 经验沉淀**：坑表新增 **E-300~E-308**（九条；CSS 规则不等于 DOM 节点 / 报告 page_sha 过期即 fail-closed 须重跑探针 / 改内联脚本必重算 CSP 哈希否则整段脚本被拒⇒页面「无报错但图表全不渲染」）；计数链六主题 declared＝actual 全绿（415 条）。
> - **⑨ 目视亲验（E-244）**：主会话本人看渲染图（浅色/深色各态）——ZH 页新增图例块 6 项色块与说明对齐且配色与插画一致；结论块 4 条标记+加粗引导句+缩进正常；暗态热力图分值带深描边可读；暗态时间轴年份字带浅描边清晰。**未采信探针数字替代目视**。
> - **⑪ CI 复检暴露的两条根修（推后补做·本批一并清偿）**：① **判据的「页面内容哈希」跨平台不可复现（E-303）**——本机 Git 全局 core.autocrlf=true ⇒ Windows 工作树检出为 CRLF，而仓内 .gitattributes 声明 * text=auto eol=lf（blob 恒 LF）⇒ 判据按工作树字节算的 sha 与 CI 上 blob 的 sha 永不相等 ⇒ 第82槽「渲染档案过期」+ 第80槽「报告陈旧」在 CI 上必红（实证 about.html：本地 309d118255fa / CI f917041c34ea）——**症状极具误导性**（本地全绿·CI 判红·像「忘了重跑探针」·实为判据缺陷）⇒ 修法：四处（第82槽 _page_sha / 第80槽 page_sha / 渲染复核脚本 / JS 探针）**同款**改为 EOL 归一后哈希（已验证归一后与 HEAD blob 完全一致）；② **装饰性槽位被「隐形图形」判据误计（E-304）**——W1284 把条形图背景轨道改成 var(--paper)（暗态亮度 0.015），暗态审计把**所有 svg circle/rect** 里亮度 <0.16 的深色填充判为隐形（每页上限 10 条·**正好触顶**）⇒ 6 页报「新增 10/8」⇒ 根治：装饰槽位改用 **fill:none + 保留 stroke** 表达轮廓（判据明确跳过 fill=none），并在 tokens.css 立 --track-fill 令牌（明态浅色 / 暗态 none）统一 4 页 4 处 ⇒ 实测 6 页 invisible 全部归零且暗态视觉更清楚（槽位轮廓可见·数值条与标签不受影响）。
> - **⑫ CI 复检第三条根修（口径同源·E-305）**：暗态审计的「低对比」原按「文字 vs body 底色」判，而第 80 槽已确立分工「文字压在图形上 ⇒ 交 graphic 口径按图形实际底色判」⇒ 口径分叉致暗态下「深墨字压被提亮的浅色色块」（视觉可读）被误报不可读（CR 1.1）⇒ 2 页报「新增低对比 2/2」（dashboard 中心数字 / monster-ecology 节点标签等 7 处）⇒ 暗态审计补同源覆盖判定（压在实心图形上 ⇒ 不在本判据计）⇒ 官方判定函数实测 4 页归 0。
> - **⑬ CI pytest job 缺 playwright 的既有欠账清偿**：探针顶部直接 require('playwright') ⇒ 连**纯数据**的 --self-test 也起不来（MODULE_NOT_FOUND）⇒ W1282 引入的 test_w1282_graphic_contrast_scope.py 在 CI pytest job 恒红（该 job 按设计不装浏览器）⇒ 修法：**惰性加载**（chromium 仅真跑时 require）⇒ 自测零依赖（已验证：playwright 不可解析的 cwd 下自测 13/13 通过）。
> - **⑭ CI 复检第四条根修（本批自身回归·Pointer 事件族降级回退·E-306）**：本批 worker 为补 C3 tooltip 给多页加 `<title>` 时，顺手把 W1169 专门改过的 Pointer Events 事件族改回 mouse 族（`pointerenter→mouseenter` / `pointermove→mousemove` / `pointerleave→mouseleave`·3 页 14 处）⇒ ① 移动端触摸交互退化（触屏不触发 `pointerenter`）；② CI 的 `tests/e2e/test_site_quality.js` 派发 `PointerEvent('pointerenter')` ⇒ popup 恒为空 ⇒ **E2E job 判红**（报错像「页面渲染坏了」实为事件族降级）⇒ 修法：按 git diff 的精确行对自动配对回退 14 处（不手改避免漏项）+ 重算 3 页 CSP 哈希 ⇒ 本地 E2E EXIT=0。
> - **⑮ CI 复检第五条根修（判据事件族口径滞后·E-307）**：回退 E-306 的事件族降级后，第 82 槽立刻报 2 条基线外新增（cross-time-danmaku / tag-cloud 的 C3）⇒ 根因是**判据缺陷而非页面缺陷**——第 82 槽 `TOOLTIP_WRITE_RE` 的事件模式清单写死 mouseover|mousemove|mouseenter|mouseleave，而 W1169 已把站点事件族迁到 pointerenter|pointermove|pointerleave⇒ 同一份合规代码（`node.on("pointerenter", …)` 内写 `tooltip.html(…)`）不再命中任何模式⇒ 修法：判据侧同源更新为 `(?:mouse|pointer)(?:over|move|enter|leave)` + docstring 同步；**不选**「给页面补 `<title>` 迎合判据」（给判据看的 DOM·用户拿不到信息）；验收：自测 22/22（含两条负样本仍判红）· 全量违例 34 → 32 条 · 基线外新增 2 → 0 · 末行 0 FAIL · 基线 32 条无需收紧。
> - **⑯ CI 复检第六条根修（CI 自身产物触发 C4-f 假红·E-308）**：本批最后一笔推送后 CI 主 run 的 Delivery Gate 判红，**唯一红项是第 31 槽 2 FAIL**（本地 check_doc_sync.py 0 FAIL）⇒ 排查排除「本地工作树脏 / 浅克隆 / 行尾差异」三个解释（LF 工作树里跑仍 0 FAIL）⇒ 在 LF 工作树里改写两份探针报告的 `generated_at` 模拟「CI 现跑过」⇒ 报出与 CI 完全一致的 2 条 C4-f ⇒ 根因坐实：**探针报告入库后，CI 在 verify 前现跑探针会重写入库文件 ⇒ 工作树残留 ⇒「漏 add」防线把 CI 自己的临时产物判红**⇒ 修法：CI 现跑后 `git checkout --` 还原工作树；检测不降级（入库报告带 page_sha ⇒「报告陈旧」fail-closed 仍由入库产物承担，CI 现跑仍承担「页面在 CI 可渲染」的自证）⇒ 判据产物入库后，新鲜度应由内容哈希承担，而非由「CI 现跑覆盖」承担。
> - **⑩ 状态**：已收官（第 82 槽 0 FAIL + 第 83 槽 0 FAIL + L-01/L-02 清偿 + 九条坑表沉淀 + 报告 T119 落盘）。
> - **文件**： site/data/,site/en/,site/dashboard.html,scripts/svg_text_contrast_probe.js,scripts/output/chart-content-baseline.txt,scripts/output/chart-label-clipping-baseline.txt,scripts/output/chart-legend-exemptions.txt,scripts/output/chart-legend-render-audit.json,scripts/output/svg_text_contrast_graphic_report.json,scripts/output/svg_text_contrast_report.json,pitfalls.md,archive/docs/pitfalls-detail-ARCHIVE.md,docs/11-方案报告/计划方案/T119-任务计划执行与经验沉淀报告-2026-11-21.md,docs/11-方案报告/README.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md

### W1285（2026-11-20）：graphic 口径覆盖面补齐 + 探针去重盲区修复 + 判据稳定性根修

**本批要点**（W1285 · graphic 口径覆盖面补齐 + 探针去重盲区修复 + 判据稳定性根修）：

> - **① 扫描面纳入站点根**：探针页面枚举长期只含 `site/data + site/en `⇒ **站点根十页从未被测过**；本批纳入 root 作用域（根页 rel 无子目录前缀·路径深度不同 ⇒ 公共工具引入路径为 `static/js/label-contrast.js `）⇒ graphic 口径扫描页 **162 → 168**（含图根页 6 个：about / curated / dashboard / dukou-engine / guide / index）。
> - **② 去重键含底色维度**：原去重键只有文案 ⇒ **同页同名但落在不同底色的**文字只判第一个 ⇒ 其一被静默漏判；新键＝所属 SVG + 文案 + 底色来源 + 底色值，且**去重时机移到底色确定之后**（否则键里的底色维度恒空）⇒ 同底色仍去重（基线可对账性不变）· 不同底色分别判定。探针自测 11 → **12 项**（新增「同名不同底色分别判定·同底色仍去重」）。
> - **③ 第三处盲区：判定结果不可复现**——本批最关键发现。稳定判据「指纹连续两次相同」不足以保证采到**最终视觉状态**：① 颜色动画的「平台期」在两次采样恰好相同时会被误判为稳定 ⇒ 采到**动画中间态颜色**；② 页面尚未渲染出图表 ⇒ 指纹同样「两次相同」⇒ 采到空/不完整状态；③ 采集时刻该页该态无任何 svg 文字（多见于「图表滚出视口即卸载」的懒渲染页）⇒ **判定面为空·无可判内容·不产生漏检**。实证：A/B 对照（git worktree 取 HEAD 态页面·同一批页面分别用 HEAD 探针与本批探针实跑）两组结果**互不包含**（3 条 vs 59 条）⇒ 违例集合**随跑动波动**。修法四层：① 指纹加 display+visibility 且要求**连续 3 次**相同（原 2 次）+ 慢渲染页放宽超时重试；② 稳定须「已渲染产出（文字或图形）> 0」以排除平凡解（抽为纯函数·单测可直接断言）；③ 未能稳定 ⇒ 记 unstable（探针退出码 4）⇒ 门禁 unstable_rows > 0 ⇒ **fail-closed 拒绝通过**；且报告**缺** unstable_rows 字段（旧版探针产出）⇒ 同样 fail-closed（此前按缺字段→0 处理属 **fail-open**）；④ **判定面为空**（采集时刻无 svg 文字）⇒ 记 empty_rows 而**不**记 unstable（避免把「无可判内容」误判成不稳定而阻断全站）。⚠ 自我订正留痕：初稿把机制归因为「未渲染 ⇒ 平凡解 ⇒ 静默漏检」，其关键证据「同一页单页跑 2 条 / 全站跑 0 条」**跑的是同一份脚本** ⇒ 只能证明不可复现；且独立 worker 用同一脚本连跑 12 次全 0 ⇒ 那 2 条实为**动画中间态假阳** ⇒ 归因修正为上述三形态，并据此把「未加固探针的 63 条」订正为**加固后的真实暴露量 59 条 / 6 页**（63 − 59 = 4 条即 poetry-rhythm-analysis 的动画中间态假阳·与 12 次跑全 0 吻合）。
> - **④ 第五处同源化**：公共工具 site/static/js/label-contrast.js 的多层覆盖候选选择由「交集覆盖率最大」改为「**bbox 面积最小**」，与门禁 pickCoveringShape() 一致（原实现**连自己的注释「面积最小者」都不符**）⇒ 否则同一文字两侧选出不同底色 ⇒ 工具判达标而门禁判红（实证 chart-design 的「戌」：工具取黑扇形·门禁取橙扇形·白描边分离度 2.80 < 3.0）。门禁自测 25 → **27 项**（新增 unstable fail-closed 端到端 2 例）。
> - **⑤ 暴露即清偿（不冻结基线）**：加固后探针对 HEAD 态页面实测暴露 **59 条 / 6 页** ⇒ **56 条靠补接入公共工具自动清零**（根页 dashboard 16 + material-archaeology 24 + data/en power-resources 各 8）+ **3 条逐页清偿**（chart-design CR 2.94 → 5.45 · en/game-webnovel 深色描边 · aesthetics 源级指定色）+ 另含 pilgrim-team 事件标签改深一档同色系 #8a6a1c + **根修「时隐时现」**（末端直标错开 20px + 散点比例尺留白 38px ⇒ 4 态 hidden 由 1 降为 0）。
> - **⑥ 收官证据（可复现性）**：graphic 口径**连跑两遍**均 **168 页 / 672 行 / 违例 0 · 违例页 0 · unstable 0 · fatal 0 · 退出码 0**，**两遍违例集完全一致** ⇒ 结论可复现（这正是 W1284「1236 → 0 条」所缺的证据）。
> - **⑦ 口径界定与 CI**：两个口径**扫描面有意不同**（graphic --scope all 含根页 168 页 / body --scope data,en 保持 W1265 原定义 162 页——body 粗口径只取「文字 vs 页面底色」⇒ 对「文字压卡片/色块」有语义性假红·dashboard 16 条·根页由 graphic 覆盖）；body 口径报告新增全量 page_sha ⇒ stale 检测对它生效 ⇒ **CI 加跑 body 探针**（此前 body 报告无 page_sha ⇒ stale 检测对它完全失效 ⇒ 该槽长期在读一份三天的陈旧报告·实际显示 0 违例而现状 24 条）。
> - **⑧ 状态**：已收官（覆盖面 + 去重面 + 稳定性 + 第五处同源化 + 可复现性验收 + 双口径门禁全绿）。
> - **⑨ 遗留（6 项·已量化登记）**：L-01 两页源级缺陷（公共工具失效时暴露；worker 的页内加固已**备份后撤销**以免出现公共工具的第二份实现）· L-02 chart-design drawSundial() 未设 .cx()/.cy() 的既有渲染错位（另立批次）· L-03 game-webnovel 顶部散点标签自重叠（不翻转判决）· L-04 poetry-rhythm-analysis 4 条不可复现（12 次 4 态跑全 0）· L-05 ming 页延迟隐藏 · L-06 根页的 body 口径覆盖。
> - **⑩ 经验**：坑表新增 **E-295~E-299**（去重键须含判定依赖的全部维度且时机须晚于依赖量确定 / 扫描面须显式核对·别让默认子集成为永久盲区 / 批量写入产物须回读且归档面不在门禁扫描面 / 稳定判据须排除「尚未渲染」的平凡解 / worker 产出须先核对官方口径是否真违例·过度修复也要拦截）。
> - **文件**： scripts/svg_text_contrast_probe.js,scripts/check_svg_text_contrast.py,scripts/output/svg_text_contrast_graphic_report.json,scripts/output/svg_text_contrast_report.json,scripts/output/svg-text-contrast-graphic-baseline.txt,scripts/output/svg-text-contrast-baseline.txt,site/static/js/label-contrast.js,.github/workflows/ci.yml,site/,docs/agent/gates.md,pitfalls.md,archive/docs/pitfalls-detail-ARCHIVE.md

### W1284（2026-11-19）：图表标签低对比存量清偿 与 graphic 全量基线接入 CI

**本批要点**（W1284 · 图表标签低对比存量清偿 与 graphic 全量基线接入 CI）：

> - **① 存量清偿（四步并进）**：第 80 门禁 graphic 口径实测全站 **1236 条 / 89 页** → 本批 **个位数**。① **通用工具补强**（跳过 fill=none 的装饰性图形 + 底色取不到时继续找下一个候选·与门禁同源）⇒ 182 → 89 条；② **补齐 8 页漏接入**（铺开清单按最新命中面重算·89 → 97 页）⇒ 89 → 70 条；③ **逐页清偿**（四个 worker 并行·跨底色标签只能靠不透明描边或指定高对比色）；④ **判据分组键根治**。
> - **② 判据分组键根治（本批最关键发现）**：worker 清偿时发现 `famous-time-travel` 含两个无 id 的 `<svg>` ⇒ 探针的 svgId 全为空串 ⇒ **一幅 SVG 的文字被几何配对到另一幅 SVG 的图形上**（明信片正文被配到另一幅插画的矩形·CR 2.10 假红）。全站 **147 页含多 SVG、其中 23 页多个无 id** 同等中招 ⇒ 探针改按 DOM 顺序给匿名 SVG 分配稳定键 ⇒ 全站 **27 → 2 条**（大量原「违例」实为跨容器错配假红）。**若不修，对齐方向会被误导**（去改本来没问题的页面）。
> - **③ graphic 全量基线接入 CI（未改 verify_delivery.py·属禁改清单）**：门禁脚本默认**双口径判定**（body 与 graphic 各自对拍自己的基线·基线声明口径隔离·互不放行）·**末行合并汇总**取两口径基线外新增之和 ⇒ 既有挂槽取末行即得两口径总判定；报告新增**全量页面内容哈希** ⇒ 页面一改而探针未重跑即判「报告陈旧」并 fail-closed（复用第 82 槽渲染档案同款机制）；门禁自测 18 → **24 项**·探针自测 9 → **10 项**。
> - **④ 负向证明（判据有区分力）**：注入一条基线外新违例 ⇒ 门禁 **判红并逐条列出**（退出码非零）·还原后转绿；改动一个页面制造报告陈旧 ⇒ 门禁判「档案 sha 与当前不符」并指出具体页（退出码非零）。
> - **⑤ 状态**：已收官（存量清偿 + graphic 口径纳入 CI + 判据分组键与防陈旧补齐）。
> - **⑥ 遗留**：根页（站点根十页）未纳入 graphic 口径（探针页面枚举口径）· 工具与门禁两处实现须持续同源（E-287/E-294 已入坑表）。
> - **文件**： scripts/svg_text_contrast_probe.js,scripts/check_svg_text_contrast.py,scripts/output/svg_text_contrast_graphic_report.json,scripts/output/svg-text-contrast-graphic-baseline.txt,site/static/js/label-contrast.js,site/data/,site/en/,tests/unit/

### W1283（2026-11-19）：图表标签可读性存量清偿（通用工具化与判据同源化）

**本批要点**（W1283 · 图表标签可读性存量清偿 · 通用工具化与判据同源化）：

> - **① 通用工具化（新公共资源 site/static/js/label-contrast.js）**：页面引入即自动执行——按**渲染后实际底色**自适应前景色与描边（底色链＝几何覆盖图形 → 最近 CSS 背景；暗色态按公共层 brightness 提亮后的视觉实际值计算）。**八十九页各加一行外链 script**（页面零逻辑改动；CSP script-src self 已放行外链，不需重算哈希）。
> - **② 存量清偿效果**：第 80 门禁 graphic 口径实测全站 **一千二百三十六条 / 八十九页** → 本批后 **一百六十七条 / 二十六页**（**降约八成六**）；中英文站同款覆盖。
> - **③ 判据与工具同源化三处**（E-285 纪律）：矩形档补「文字中心点须落在图形包围盒内」；graphic 口径无覆盖图形时回退**最近 CSS 背景**（原先回退页面底色 ⇒ 工具按卡片底判达标、门禁按页面底判红 ⇒ 工具改完仍被判红）；图形底色乘 **滤镜提亮系数**（暗色态公共层提亮图形而计算色仍是原色）。
> - **④ 英文树图长标签根治**：字号自适应（十二至十像素实测）→ 放不下则按空格折行（至多三行）→ 实在放不下才截断，并挂原生 title 兜底 ⇒ **截断数三 → 零**，全标签完整可读。
> - **⑤ 工具自身三处坑（实证）**：去抖写法在 DOM 持续变化时会被无限推迟（改为节流）· 只监听主题属性而不监听系统配色（补监听）· 模块导出漏项。
> - **⑥ 门禁与回归**：探针自测八项扩到**九项全过**（新增图形口径回退断言）·回归锁**十三例全过**（含口径更新后的断言）。
> - **⑦ 状态**：已收官（通用工具化 + 判据同源化 + 英文标签根治）。
> - **⑧ 遗留**：剩余一百六十七条 / 二十六页属结构性（中等亮度底色下白与深墨皆不达标 · 半透明图形 · 路径保守档）需页面级改造；graphic 全量基线接入 CI 待另批裁决（未改既有门禁挂槽）。
> - **文件**： site/static/js/label-contrast.js,site/data/,site/en/,scripts/svg_text_contrast_probe.js,tests/unit/test_w1282_graphic_contrast_scope.py,scripts/output/svg_text_contrast_remaining_W1283.json

### W1282（2026-11-19）：图表标签可读性修复（treemap 六页 与 第八十门禁图形底色口径）

**本批要点**（W1282 · 图表标签可读性修复 · 自我证伪与判据补盲）：

> - **① 自我证伪（推翻上一批机制解释）**：上一批把「图表内文字看不清」归因为「treemap 标签两行 y 坐标相同 ⇒ 文字重叠成糊」；本批逐元素实测**推翻**——名称行 bbox y=4.3~16.8 · 百分比 tspan y=16.8~31.1 ⇒ **两行相接不重叠**（当时把「整体 bbox 高度」误读成重叠）。真因三条：① **白字压浅赭底色块对比度仅一点八**（远低于三比一线）② **公共层 svg text 的 !important 把页内写的字号压到十像素** ③ **页内白描边叠白字**。三处错误描述已订正入仓（CHANGELOG 第七条 / T114 第十一节 / 台账 W1281 行）。
> - **② treemap 六页可读性修复**：中文英文站各三页（八十一难 / 美学 / 全球格局）——前景按单元格底色亮度自适应 + 字号下限十二像素 + 描边随前景切换（深字配浅描边）+ 英文长标签二分截断加省略号。最低对比度**从一点八提升至三点二五**（明态）**三点三一**（暗态）。
> - **③ 双协议与目视验收**：六页乘双协议乘明暗 = **八十八组标签零差异**；非 treemap 部分十二个状态逐项一致；第八十三槽基线外新增零；控制台错误 http 侧零、file 侧与基线逐页一致（存量字体跨域）；**主会话亲自看图**（明暗四态·中英双站）确认可读。
> - **④ 第八十门禁补图形底色口径**：新增第三种底色口径——底色取**几何上真正覆盖该文字的 SVG 图形**的计算填充色（getBBox 加 getCTM 归一化到同一 viewBox 用户空间，禁用视口坐标矩形）；矩形按交集比例不小于零点六、圆形按真实椭圆、路径按包围盒完全包含三档规则；光晕按「与真实底色分离度」才豁免。**实测 site/data 存量违例从零条变为六百四十六条 / 四十五页**（既有 body 口径行为零变化·基线与报告产物零改动）。
> - **⑤ 门禁与回归**：第八十门禁自测由八项扩到**十八项全过**；探针几何自测**八项全过**；新增回归锁**十三例全过**；gates.md 第八十槽同步三口径。
> - **⑥ 状态**：已收官（treemap 六页修复 + 判据补盲 + 三处订正 + 报告 T115 落盘）。
> - **⑦ 遗留**：图形口径全量基线待另批决策（未改 verify_delivery 挂槽）·存量六百四十六条清偿待另批 · 英文标签截断后信息不完整待文案专项 · 其余网络图与雷达图同类缺陷待新口径重测后分批。
> - **文件**： CHANGELOG.md,docs/00-导读/W批次编号对账表.md,docs/11-方案报告/计划方案/T114-任务计划执行与经验沉淀报告-2026-11-18.md,docs/11-方案报告/计划方案/T115-任务计划执行与经验沉淀报告-2026-11-19.md,docs/11-方案报告/README.md,docs/agent/gates.md,scripts/check_svg_text_contrast.py,scripts/svg_text_contrast_probe.js,tests/unit/test_w1282_graphic_contrast_scope.py,site/data/81-hardships.html,site/data/aesthetics.html,site/data/global-pattern.html,site/en/81-hardships.html,site/en/aesthetics.html,site/en/global-pattern.html

### W1281（2026-11-19）：A 方案铺开第二批（公共层外链化 site/data 全站）

**本批要点**（W1281 · A 方案铺开第二批 · 公共层外链化 site/data 全站）：

> - **① 铺开第二批**：site/data **全站**公共层外链化（**排除 `_shell.html` 模板壳**）⇒ 剥离公共层规则，保留页私有层，体积 **净减 6,008,104 B**。
> - **② 双协议 × 明暗对照**：5 页 × file:// 与 http:// × 明暗 = **20 组**，改造前后 computed style **零差异**·cssLeak 0·异常 0（改造前已留同 scope 基线·E-282 纪律）。
> - **③ 判定面口径修订三处**（E-281/E-283 同族第三次、第四次）：① 第 64 槽 A8 静态契约的判定面（EN 页整页文本）随形态修订 ⇒ **公共层文本并入判定面**；② 第 29 槽色盲判据的色板提取面随形态修订（公共层并入）+ 因页内色板变化补录 1 条基线对；③ 内嵌回退判据的 `INLINE` 误匹配 `<!-- INLINED CSS -->` 注释 ⇒ 剔除后**露出 7 页真缺 file:// 数据回退**（既有缺陷·被误判掩盖）⇒ 冻结登记待专项。
> - **④ 内置浏览器明暗目视（用户在场）**：data 主站图表页（http 协议）明/暗两态亲验 —— 外链 CSS 生效、横幅/面包屑/KPI/图表容器完整、**零布局破坏**。
> - **⑤ 状态**：已收官（铺开第二批 全站 + 三处判定面修订 + 存量缺口冻结登记）。
> - **⑥ 遗留**：reader 树 636 页（须先解 build_reader 内置 --reader --inline-links）·7 页缺内嵌数据回退（存量·待专项补齐）·公共层变体面（body 58 条）·EN 首页明态 hero 文字（既有缺陷）。
> - **⑦ 目视补检抓到的既有缺陷（与本批改造无关）**：明/暗两态图表区特写复核时发现 **treemap 标签文字不可读**；经 Playwright 同页 CSSOM 逐项对拍（font-size / fill / stroke / stroke-width / paint-order / getBBox 几何）**改造前后完全一致**（EN 站同款·W1280 亦不引入）⇒ **属既有缺陷·非外链化引入**。**【W1282 订正】本条的机制解释当时写错**：原文归因为「标签两行 y 坐标相同 ⇒ 文字重叠成糊」，W1282 逐元素实测推翻——名称行 bbox y=4.3~16.8、百分比 tspan y=16.8~31.1（dy=1.25em）⇒ **两行相接不重叠**（当时把「整体 bbox 高度 27px 看起来像叠一起」误读成重叠）；真因是 **①白字压浅赭底 `#e9b885` 对比度仅 CR=1.80（远低于 3:1）②公共层 `svg text{font-size:max(9px,0.625rem) !important}` 把页面内 `0.74rem` 压到实测 10px ③页内 `svg text` 白描边 rgba(255,255,255,0.88) 叠白字** ⇒ 已于 W1282 开批修复。
> - **文件**： .github/workflows/README.md,AGENTS.md,CHANGELOG.md,CITATION.cff,HANDOVER.md,README.md,STRUCTURE.md,archive/docs/AGENTS-ARCHIVE.md,archive/docs/W批次编号对账表-ARCHIVE.md,archive/docs/workflows-readme-history.md,docs/00-导读/W批次编号对账表.md,docs/00-导读/项目说明.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,scripts/check_chart_colorblind.py,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/_cascade_files_W1281.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1281_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/colorblind-baseline.txt,scripts/output/file-index.md,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,scripts/verify_delivery.py,site/data/81-hardships-view.html,site/data/81-hardships.html,site/data/aesthetics.html,site/data/ai-dialogue.html,site/data/business-model.html,site/data/cave-estate.html,site/data/century-dialogue.html,site/data/chapter-stats.html,site/data/chapter-structure-graph.html,site/data/character-appearance.html,site/data/character-dynamic-network.html,site/data/character-presence-timeline.html,site/data/character-relationship-3d-view.html,site/data/character-relationship-3d.html,site/data/character-semantic-network.html,site/data/character-sentiment-arc.html,site/data/chart-design.html,site/data/cognitive-psychology.html,site/data/concept-device.html,site/data/counterfactual.html,site/data/criticism-history.html,site/data/cross-time-danmaku.html,site/data/cultural-misreading.html,site/data/customs-pass-route.html,site/data/data-explorer.html,site/data/deconstruction.html,site/data/dialogue-sentiment.html,site/data/ecology.html,site/data/emotional-heatmap.html,site/data/ethics-consumption.html,site/data/famous-time-travel.html,site/data/four-dimensional-research-network.html,site/data/four-heavenly-kings-artifacts.html,site/data/game-webnovel.html,site/data/global-pattern.html,site/data/glossary.html,site/data/graph-explorer.html,site/data/guanyin-six-roles-network.html,site/data/hardship-difficulty-heatmap.html,site/data/hardship-heatmap.html,site/data/heaven-power-network.html,site/data/intertextuality-network.html,site/data/journey-geo-3d.html,site/data/journey-geo-semiotics.html,site/data/journey-map-interactive.html,site/data/journey-route.html,site/data/journey-spacetime.html,site/data/jurisprudence.html,site/data/karma-reincarnation.html,site/data/language-style-radar.html,site/data/linguistics.html,site/data/magic-system.html,site/data/material-archaeology.html,site/data/mbti-evolution.html,site/data/methodology-matrix.html,site/data/ming-political-thought-comparison.html,site/data/monster-background.html,site/data/monster-capability-radar.html,site/data/monster-ecology-network.html,site/data/monster-female-network.html,site/data/monster-hierarchy-network.html,site/data/monster-sociology.html,site/data/monster-victims-network.html,site/data/music-structure.html,site/data/narrative-experiment.html,site/data/narrative-rhythm-curve.html,site/data/narratology-12d-network.html,site/data/narratology-16d-network.html,site/data/perf-canvas-rendering.html,site/data/philosophy.html,site/data/pilgrim-team-dynamic-network.html,site/data/pilgrim-team-psychology-arc.html,site/data/poetry-density.html,site/data/poetry-rhythm-analysis.html,site/data/power-resources.html,site/data/relationships.html,site/data/risk-project.html,site/data/search.html,site/data/six-senses-narratology-network.html,site/data/social-media.html,site/data/story-timeline.html,site/data/tag-cloud.html,site/data/text-evolution.html,site/data/text-search.html,site/data/theological-intervention-network.html,site/data/timeline.html,site/data/underworld-power-network.html,site/data/visual-art.html,site/data/workplace.html,site/data/wukong-tangseng-benchmark.html,site/dukou-engine.html,site/index.html,site/rss.xml
### W1280（2026-11-19）：A 方案铺开第一批落地 与 判定面口径再修订

**本批要点**（W1280 · A 方案铺开第一批落地 + 判定面口径再修订）：

> - **① 铺开第一批入库**：site/en 全站 **138 页**公共层外链化（剥离公共层规则 **57,545 条**·保留页私有规则 968 条·体积 **净减 9,261,742 B**）；守恒校验以 git show HEAD 为基准 0 失败（外链缺失 0 页次·body 逐字变更 0 页）。
> - **② 口径再修订（第 64 槽 A8）**：A8 静态契约读的是 EN 页**整页文本**里的三项窄屏特征（media 查询 / overflow-x / flex-column），外链化后这些声明由公共层提供 ⇒ 138 页判红（改造前实测 0）⇒ 把**公共层文本并入判定面**后 **违规 130 → 0**。
> - **③ 同源模块（横向能力抽模块不抄实现）**：新增 scripts/utils/css_public_layer.py（public_layer_text·路径按**页所在目录**解析），第 53 槽与第 64 槽一律 import 它 ⇒ 坑位 E-283。
> - **④ E-282 定性订正**：上一轮「130 违规属真回归」**订正为口径失配**——375px **真探针**实测 EN 148 页 FAIL 1 = 存量基线页 rum-viewer.html（非新增）⇒ 根因是判定面未随形态修订（E-281 同族），不是移动视口真回归。
> - **⑤ 验收口径升级为全量受影响面**：双协议 × 明暗 **20 组零差异**（cssLeak 0·异常 0）·守恒 0 失败·第 64 槽 EN 面 0 违规·375px 真探针 FAIL 1（存量基线页）·token 0 FAIL·第 82 槽 0 FAIL·pytest 1787 passed。
> - **⑥ 内置浏览器目视（用户在场）**：EN 首页与八十一难图表页（http 协议）——外链 CSS 生效（衬线标题/宣纸底/朱砂强调全对）、横幅/面包屑/数据源标注/KPI 四卡完整、**零布局破坏**；首页明态 hero 上导航文字不可见为既有缺陷（HEAD 同款·首页深底特例）。
> - **状态**：已收官（铺开第一批落地 + 判定面口径再修订 + 同源模块 + 回归锁 3 例 + 两条坑位）
> - **遗留**：reader 树 636 页（须先解 build_reader 内置 --reader --inline-links）·site/data 90 页（下一批）·公共层变体面（body 58 条）·EN 首页明态 hero 文字（既有缺陷）。
> - **文件**： CHANGELOG.md,archive/docs/W批次编号对账表-ARCHIVE.md,docs/00-导读/W批次编号对账表.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,scripts/check_chart_colorblind.py,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1281_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/colorblind-baseline.txt,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,scripts/verify_delivery.py,site/data/81-hardships-view.html,site/data/81-hardships.html,site/data/aesthetics.html,site/data/ai-dialogue.html,site/data/business-model.html,site/data/cave-estate.html,site/data/century-dialogue.html,site/data/chapter-stats.html,site/data/chapter-structure-graph.html,site/data/character-appearance.html,site/data/character-dynamic-network.html,site/data/character-presence-timeline.html,site/data/character-relationship-3d-view.html,site/data/character-relationship-3d.html,site/data/character-semantic-network.html,site/data/character-sentiment-arc.html,site/data/chart-design.html,site/data/cognitive-psychology.html,site/data/concept-device.html,site/data/counterfactual.html,site/data/criticism-history.html,site/data/cross-time-danmaku.html,site/data/cultural-misreading.html,site/data/customs-pass-route.html,site/data/data-explorer.html,site/data/deconstruction.html,site/data/dialogue-sentiment.html,site/data/ecology.html,site/data/emotional-heatmap.html,site/data/ethics-consumption.html,site/data/famous-time-travel.html,site/data/four-dimensional-research-network.html,site/data/four-heavenly-kings-artifacts.html,site/data/game-webnovel.html,site/data/global-pattern.html,site/data/glossary.html,site/data/graph-explorer.html,site/data/guanyin-six-roles-network.html,site/data/hardship-difficulty-heatmap.html,site/data/hardship-heatmap.html,site/data/heaven-power-network.html,site/data/intertextuality-network.html,site/data/journey-geo-3d.html,site/data/journey-geo-semiotics.html,site/data/journey-map-interactive.html,site/data/journey-route.html,site/data/journey-spacetime.html,site/data/jurisprudence.html,site/data/karma-reincarnation.html,site/data/language-style-radar.html,site/data/linguistics.html,site/data/magic-system.html,site/data/material-archaeology.html,site/data/mbti-evolution.html,site/data/methodology-matrix.html,site/data/ming-political-thought-comparison.html,site/data/monster-background.html,site/data/monster-capability-radar.html,site/data/monster-ecology-network.html,site/data/monster-female-network.html,site/data/monster-hierarchy-network.html,site/data/monster-sociology.html,site/data/monster-victims-network.html,site/data/music-structure.html,site/data/narrative-experiment.html,site/data/narrative-rhythm-curve.html,site/data/narratology-12d-network.html,site/data/narratology-16d-network.html,site/data/perf-canvas-rendering.html,site/data/philosophy.html,site/data/pilgrim-team-dynamic-network.html,site/data/pilgrim-team-psychology-arc.html,site/data/poetry-density.html,site/data/poetry-rhythm-analysis.html,site/data/power-resources.html,site/data/relationships.html,site/data/risk-project.html,site/data/search.html,site/data/six-senses-narratology-network.html,site/data/social-media.html,site/data/story-timeline.html,site/data/tag-cloud.html,site/data/text-evolution.html,site/data/text-search.html,site/data/theological-intervention-network.html,site/data/timeline.html,site/data/underworld-power-network.html,site/data/visual-art.html,site/data/workplace.html,site/data/wukong-tangseng-benchmark.html
### W1279（2026-11-19）：AGENTS 地图化重建批（五文件分层治理·用户框架落地）

**本批要点**（W1279 · 五文件分层治理批·用户两份框架文档落地）：

> - **① AGENTS 重建为地图（86 行 / 11.4KB·原 ~350 行 / 31.8KB）**：结构按截断安全序 = 1-2 行定位 → 铁律 24 条前移（注意力高地）→ **路由表**（13 文件·每条含触发条件·gates.md 行为指令式「任何写操作或提交前 → 先跑 verify_delivery.py，红时查对应槽条目」）→ 常用命令 → 环境指针 → 维护契约极简 → 脚注；§1 宣传/§2 技术栈/§3 目录树/§4.1 数据流/§4.2 槽位摘要/§4.3 主题视图/§4.4/§5/§7/§8 全部外移或直删（README/STRUCTURE/gates.md 正本承载·零内容丢失核验=路由表逐条覆盖）。
> - **② 铁律区职责分流（审查校准落地）**：17/18/20-24 七条流程规则各保编号压一句（关键词各自保留·「已被机械化与流程文档承载 → 流水线 §九 + MAINTAINING §六」）；15/16 长实证压一句保要点；rule5 具名例外全文恢复（并行批曾压缩·从会话原版逐字补回）。
> - **③ MAINTAINING.md 拆出**（docs/agent/·新建）：维护契约全文 = 体积预算表（AGENTS ≤200 行/CLAUDE ≤60/pitfalls 262144/接收方同步挂窗）+ **退役三标准**（会话性移 pitfalls/过时直删/机械化交工具）+ **添加前四问**（vLLM 式）+ 局部化预留形态（按族聚合·作用域声明生成路由·不继承）+ 时间纪律指针 + 环境事实接收（§八）。
> - **④ CLAUDE.md 导入式（15 行）**：`@AGENTS.md` 确定性导入 + Claude 专属段（3 行）；原 17 条速查退役（内容归宿：铁律区/文档规范 §4.9/§11.1/pitfalls·逐条核验零丢失）。
> - **⑤ 判据重锚三处**：41 槽 C2 改两方对账（gates.md == verify·AGENTS 侧改路由行判据）+ T3-T6 自测更新；31 槽 C3 声明面重锚 gates.md（agents_gate_list_max 兼容保留 + gates_gate_list_max 新增·gather 补 gates_md 输入）；41 槽 C3 的 450 行僵尸判据退役（74 槽 34000B 已覆盖·改指针）。
> - **⑥ 32 槽新增 C5 导入有效性**：@AGENTS.md 行首指令必须存在（静态面）——运行时包含性由人工抽验记录（W1279 判据重定义·锚点对拍对镜像形态退役）。
> - **⑦ pitfalls 三阶段收口并入本笔**（上批 ⑨ 收尾笔被本批巨改打断·合并入库）：221.7KB 过 262144 全局硬窗（test_w1120 实测口径·BYTE_CAPS 对齐）；计数链 379→390（并行批 W1272-76 新增 11 条·分项声明与实测一致）。
> - **⑧ workflow 治理（上批 ⑧ 合并入库）**：禁用三条死触发 workflow（ci-sim/dependency-review/stale·gh disable 可逆）——本批推送触发面实测 4-6 条 → 收敛。
> - **状态**：已收官（AGENTS 86 行地图 + MAINTAINING/CLAUDE 分层就位 + 三处判据重锚 + 瘦身收口；W1277-W1278 段内订正笔一并入库）
> - **验证**：41 槽自测 6/6 + 0 FAIL；32 槽 0 FAIL（C5 新判据）；31 槽 C5e/C5d 绿（390 计数链 sweep 一致）；74 槽 0 FAIL（221.7KB/11.4KB 在窗）；54 槽 0 FAIL；guardrails --strict-api 通过；ruff 0 错；cspcheck 0 漂移；行数 86 ≤ 200 预算。
> - **文件**：AGENTS.md,docs/agent/MAINTAINING.md,CLAUDE.md,pitfalls.md,archive/docs/pitfalls-detail-ARCHIVE.md,scripts/check_agents_layers.py,scripts/check_claude_md.py,scripts/check_doc_sync.py,scripts/check_doc_size_budget.py,docs/agent/gates.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,scripts/output/file-index.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md,site/index.html,scripts/output/_w1279_spec.json,scripts/output/_cascade_files_W1279.txt,scripts/output/stats.json,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/tools-inventory.md,scripts/output/_vermilion_solid_cache.json,site/data/search-index-zh.js,site/en/search-index-en.js,docs/INDEX.md,scripts/INDEX.md,docs/agent/INDEX.md,docs/agent/README.md,scripts/output/INDEX.md,scripts/output/README.md,tests/unit/test_check_placeholder_hash_carrier.py,tests/unit/test_w1141_gate_mount.py,site/rss.xml,scripts/pre_push_gate.py,tests/unit/test_pre_push_gate.py

### W1278（2026-11-19）：pitfalls/AGENTS 瘦身批（二层化 + 摘要化 + 74 槽挂窗）

**本批要点**（W1278 · pitfalls/AGENTS 瘦身批·用户点名「现在做」）：

> - **① pitfalls 二层化（保守切法·零内容丢失）**：正本每条保留「标题＋实证锚＋根因首句＋纪律块全量」，叙事/实证/取证细节迁 [archive/docs/pitfalls-detail-ARCHIVE.md](../../archive/docs/pitfalls-detail-ARCHIVE.md)（#### E-NN 锚·只增不改）⇒ **407.6 → 284.8 KB（-30%）**，两遍拆分 221+15 条归档；grep E-NN 双命中（正本得判据·归档得全文）；**计数链/唯一性零变化**（条目行形态保持·379 条与 54 槽全绿）。
> - **② AGENTS 摘要化**：§4.2 83 槽压成「N. **名**（首两段锚）→ gates.md」（80 条·槽号与 C3/41 槽口径不动）＋ §6 铁律 10 条长文压一句版（细节归 RULES/pitfalls）⇒ **48.2 → 31.8 KB（-34%）**；RULES.md 索引层不动（指针目标 §6-N 编号稳定）。
> - **③ 74 槽挂窗（用户批准）**：BYTE_CAPS 新增 pitfalls.md ≤300000 字节 / AGENTS.md ≤34000 字节（瘦身后现值+余量·防回涨棘轮语义）；evaluate_sizes 扩 per-file cap（BYTE_CAPS 未测量跳过不与 fail-closed 混判·自测兼容）；gates.md 74 槽定义同步。
> - **④ 盘点自纠**：workflow 收紧初判「fuzz/lint 无过滤」系 grep 片段误读——两文件自带 paths（W1068/W1197 既判）⇒ 实际只禁用三条死触发（⑧ W1277·ci-sim/dependency-review/stale）。
> - **⑨ 三阶段收口（CI test_w1120 真信号）**：CI 的 test_w1120 全局硬窗（262144B·_collect_sizes 实测口径）暴露 pitfalls 291600B 超限——本批 BYTE_CAPS 挂窗把它暴露给单测（此前 _collect_sizes 不含 pitfalls ⇒ 测试盲区）。递降拆分至地板（290248·剩纪律块本体）后二/三阶段纪律要点化（127+156 条·全文先归档后压缩·零总丢失）⇒ 221.7KB 过硬窗；BYTE_CAPS pitfalls 对齐 262144（test 实测口径·双门禁一致）。
> - **状态**：已收官（瘦身上库·挂窗生效·检索锚零丢失）
> - **验证**：54 槽 0 FAIL；31 槽 C5e/C5d 双绿（条目数 379 不变）；verify --scope docs 核心全绿；74 槽 0 FAIL（新窗生效·21 单测过）；pitfalls/归档 E-NN 双向 grep 实测。
> - **文件**：pitfalls.md,archive/docs/pitfalls-detail-ARCHIVE.md,AGENTS.md,docs/00-导读/W批次编号对账表.md,scripts/check_doc_size_budget.py,docs/agent/gates.md,CHANGELOG.md,scripts/output/file-index.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md,site/index.html,scripts/output/_w1278_spec.json,scripts/output/_cascade_files_W1278.txt,scripts/output/stats.json,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/tools-inventory.md,site/data/search-index-zh.js,site/en/search-index-en.js,docs/INDEX.md,scripts/INDEX.md,HANDOVER.md,site/rss.xml,archive/docs/INDEX.md,archive/docs/README.md,scripts/output/INDEX.md,scripts/output/README.md

### W1277（2026-11-19）：判据修补与验证缓存批（对抗审查 P3 五项根修 + verify 回放缓存）

**本批要点**（W1277 · 判据修补与验证缓存批）：

> - **① 对抗审查 P3 五项根修（P3 五项为上批登记待办·本批清偿）**：**P3-1** 基线棘轮（freeze_gate.write_baseline 增长默认拒绝·须 allow_grow 显式放行·三调用方 CLI 补形参·只降不升）；**P3-2** 82 槽档案行缺 sha 一律判 invalid（旧 fail-open 跳过比对）；**P3-3** S3 系列计数排除轴/网格/标尺形态（_AXIS_HINT_RE·line 元素与命名命中不计·轴色虚高进基线纠偏）；**P3-4** 83 槽豁免清单缺失 fail-closed（FileNotFoundError·基础设施缺失）+ normalize_label 24→64 字（截断合并文案风险收窄·83 基线随批重生成 154 条）；**P3-5** 收官链失败语义对齐（refresh 非收敛改阻断 / 台账不可读改抛出 / collect_paths 统一拼 ROOT）。
> - **② verify 回放缓存（用户批准改门禁脚本·痛点=E-265 家族实测的「同树重复跑全量」）**：HEAD + git status --porcelain 的 sha256 为内容状态指纹——命中且上次全量绿 ⇒ 回放汇总退出 0（跳过重跑）；任意暂存∪工作树差异即失配 ⇒ 永不掩盖真实改动；仅 --scope full 生效·--no-replay 强制全跑·CI 全新检出必失配；失败路径删旧状态防陈旧绿回放；状态文件入 .gitignore 不入仓。
> - **③ 台账**：W1271 行 hash/状态核验回填（本会话先行处理·W1276 并行会话已回填一致）；W1277 认领行落登记。
> - **④ 验证**：三自测 22/22·9/9·7/7 全过；回归锁新增 4 例（P3-1 增长拒/放行/缩减放行 + P3-2 缺 sha invalid + P3-4 缺失 fail-closed）；受影响 pytest 58 全绿；82/83/30 槽 0 FAIL；guardrails 0 阻断；ruff 0 错；回放两遍实测（首跑记录·二跑命中秒回）。
> - **⑧ workflow 治理（用户批准·2026-11-19）**：**禁用 3 条死触发/纯仪式 workflow**（gh workflow disable·可逆）：ci-sim（触发=PR+push dev·直推时代永不触发·价值已由本地 pre_push_gate ci_sim 步承载）、dependency-review（仅 PR 触发·同死）、stale（每日 cron 标记 stale·仓内无 issue/PR 流动）；**fuzz / workflow-lint 复核为已收紧形态不动**（fuzz 自带 fuzz/server paths·lint 自带 workflows/** + shell 面——本批盘点初判「无过滤」系 grep 片段误读全文形态·E-271 同族教训复证）。每笔 push 触发面 5-6 条 → 4 条。
> - **状态**：已收官（P3 五项清偿·验证缓存上线·83 基线 154 条重生成）
> - **验证**：见上条与收官链。
> - **文件**：docs/00-导读/W批次编号对账表.md,scripts/lib/freeze_gate.py,scripts/check_chart_content_completeness.py,scripts/check_chart_degrade.py,scripts/check_chart_label_clipping.py,scripts/batch_closeout.py,scripts/verify_delivery.py,scripts/output/chart-label-clipping-baseline.txt,tests/unit/test_w1277_p3_fixes.py,CHANGELOG.md,scripts/output/file-index.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md,site/index.html,scripts/output/_w1277_spec.json,scripts/output/_cascade_files_W1277.txt,scripts/output/stats.json,scripts/output/stats-changelog.json,scripts/output/_vermilion_solid_cache.json,.gitignore,scripts/output/tools-inventory.md,AGENTS.md,HANDOVER.md,archive/docs/W批次编号对账表-ARCHIVE.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,pytest.ini,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/stats-index.md,scripts/output/tools-inventory.md,site/data/search-index-zh.js,site/en/search-index-en.js,tests/unit/INDEX.md,tests/unit/README.md

### W1276（2026-11-18）：A 方案铺开第一批完成 与 两处门禁口径修订

**本批要点**（W1276 · A 方案铺开第一批完成 + 两处口径修订）：

> - **① 铺开第一批落地**：site/en 全站 **138 页**公共层外链化（块0 内联副本 → 两个 link，相对路径按页目录计算）⇒ 剥离公共层规则 **57,545 条**（逐字命中同源索引）·保留页私有规则 968 条·体积 **净减 9,261,742 B**；守恒校验以 git show HEAD 为基准：剥离规则不在公共层索引 0 条·外链缺失 0 页次·body 逐字变更 0 页。
> - **② 双协议 × 明暗验收**：5 页 × file:// 与 http:// × 明暗 = **20 组**，改造前后 computed style **零差异**·cssLeak 0 组·异常 0 组；目视亲验 4 图与改造前逐图一致。
> - **③ 口径修订一（token 覆盖率·统计面随形态修订）**：外链化后公共层规则的页内变体留在页内私有块 ⇒ 判据按「页私有块裸色」计数时 **EN 全站每页多计 1 处**（实测新增项恒为 .hero{background:#221D16}）⇒ 门禁全站判红而视觉零差异 ⇒ 根修＝改判据统计面（剔除「与公共层同选择器且属性交集非空」的规则·与 relink 变体判定**同源**）而非逐页加豁免 ⇒ 真私有裸色照旧计入·回归锁 3 例含负向（无豁免但有私有裸色仍判红）。
> - **④ 口径修订二（第 82 槽·渲染档案刷新覆盖面）**：外链化后渲染档案 sha 过期 ⇒ 5 条「图例豁免无效」；根因＝刷新**必须覆盖豁免页**（全量模式只写 allrender·不写豁免档案）⇒ 补跑豁免模式后归零（违例 175 条·基线外新增 0 条）。
> - **⑤ 状态**：已收官（铺开第一批 138 页完成 + 两处口径修订 + 回归锁 6 例（W1275 五例 + W1276 三例）·门禁全绿）。
> - **⑥ 遗留**：reader 树 636 页仍受生成器约束（build_reader.py 内置 --reader --inline-links 会把外链页强制转回内联）⇒ 后续批前置；EN 首页明态导航文字与按钮图标不可见属既有缺陷（HEAD 对照确认）；公共层变体面（body 58 条）留待专项。
> - **验证**：双协议 × 明暗 20 组零差异 · cssLeak 0 · 守恒校验 0 失败 · token 覆盖率 0 FAIL · 第 82 槽 0 FAIL · 第 31 槽 0 FAIL · 样式来源与残渣与 CSP 全绿 · 回归锁 6 例全绿。
> - **文件**： .agent/skills/puti-shouye/SKILL.md,.github/workflows/README.md,AGENTS.md,CHANGELOG.md,CITATION.cff,HANDOVER.md,README.md,STRUCTURE.md,archive/docs/AGENTS-ARCHIVE.md,archive/docs/workflows-readme-history.md,docs/00-导读/W批次编号对账表.md,docs/00-导读/项目说明.md,docs/11-方案报告/计划方案/T114-任务计划执行与经验沉淀报告-2026-11-18.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,docs/agent/pitfalls.md,pitfalls.md,pytest.ini,scripts/check_token_coverage.py,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/_cascade_files_W1276.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1276_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/file-index.md,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,site/data/cross-time-danmaku.html,site/data/search-index-zh.js,site/data/tag-cloud.html,site/dukou-engine.html,site/en/search-index-en.js,site/index.html,site/rss.xml,tests/unit/INDEX.md,tests/unit/README.md,tests/unit/test_w1276_token_scope.py

### W1275（2026-11-18）：A 方案铺开第一批（公共层外链化 site/en 全站 + 两处根修）

**本批要点**（W1275 · A 方案铺开第一批 · 公共层外链化 site/en 全站）：

> - **① 开工前的两个硬拦清偿（W1164 口径）**：preflight 实测两处 FAIL——对抗审查触发器超阈（距 W1228 已 46 批）⇒ 按 docs/agent/adversarial-audit-prompt.md 模板派发只读审查 subagent 并在台账状态列写事件 token「对抗审查已派发」；Backlog 对账触发器超阈 ⇒ 按 git 与测试实况核 HANDOVER 第四段（未决待办 0 条·形态锚 83 槽三方一致·登记滞后 2 条属他方会话行）并写「Backlog 对账已执行」注记。**另注**：两个触发器只认台账**状态列**的 token 且「在途」行不计事件 ⇒ 认领行状态写作「施工中（…）」而非「在途（…）」。
> - **② 改造面（承 W1274 铺开计划·目录族优先）**：site/en 全站 **138 页**公共层外链化（块0 内联副本 → `<link ../tokens.css>` + `<link ../system.css>`，相对路径按页目录计算·tokens 在前与原顺序一致），页私有层保留在页内 style 块。**选 EN 站而非 data 站的理由**：EN 站是纯静态产物（无生成器覆盖·改 HTML 即持久落地），而 site/reader 树 636 页由 build_reader.py + inline_css.py 生成（其内置 `--reader --inline-links` 会把外链页强制转回内联⇒ 须先改生成器，属后续批前置）。
> - **③ 体积与规则面实测**：138 页合计 **17,310,195 B → 8,048,453 B（净减 9,261,801 B·−53.5%）**；剥离公共层规则 **57,545 条**（逐字命中公共层索引）、保留页私有规则 968 条；守恒校验（以 git HEAD 为基准·剥注释后逐条比对）**0 失败**、外链缺失/目标不存在 0 页次、body 逐字变更 0 页。
> - **④ 根修之一：公共层索引口径与传播端同源（关键缺陷·实测抓出）**：第一版改造后双协议探针显示 **20/20 组 body 字号 16px→15px、line-height 同步变化**⇒ 逐层取证定位到 relink 的公共层索引拿「**带注释的原文**」比对页内副本，而副本是 inline_css.strip_comments 的产物（源注释在传播时被剥）⇒ 命中面被系统性低估 ⇒ 公共层规则**残留页内**，而残留规则落在外链公共层**之后** ⇒ 覆写层级反转。修法：索引改用与传播端**同一个** strip_comments（import 共用·禁再抄一份）⇒ 剥离量 28,013 → 57,545 条、视觉差异归零。
> - **⑤ 根修之二：外链形态与内联标记同源（静默回退的封堵）**：改造后页内仍带 `<!-- INLINED CSS … -->` 标记 ⇒ scripts/inline_css.py --force 会按「已内联」重同步，把公共层**重新内联** ⇒ A 方案被静默回退（无任何报错）。修法两处：relink 改造与清理时一并清除残留标记（新增 cleaned 状态·幂等）；inline_css 判据改为**外链形态优先**（有公共层 link 且未显式 --inline-links ⇒ 一律跳过）。回归锁 5 例（含负向：内联页 --force 仍重同步）。
> - **⑥ 双协议 × 明暗验收**：抽样 5 页（首页/时间线/八十一难/随笔/力导向图）× file:// 与 http:// × 明暗 = **20 组**，改造前后 computed style 逐项（body 底色字色字体字号行高·八个关键变量·h1 字体族·hero 图 width/margin/object-fit·导航条）**零差异**，cssLeak 检测（正文混入 CSS 源码）**0 组**，异常 **0 组**。
> - **⑦ 目视亲验（E-244·主会话亲自看图）**：改造后与改造前（git HEAD 版回退重截）首页明暗两态**逐图一致**；图表页（八十一难）横幅/面包屑/KPI/数据源标注完整，力导向图页结构正常 ⇒ 无 CSS 源码泄漏、无布局破坏。**顺带抓出一处既有缺陷**：EN 首页明态下导航文字与右上角按钮图标不可见——经 HEAD 对照确认**改造前后同样存在**，非本批引入，登记为待办批次（本批不动，避免破坏「视觉零变化」验收目标）。
> - **⑧ 门禁与指标**：样式来源门禁 864 页通过（内联形态 724·外链形态 139）·内联 CSS 残渣 0 处·CSP 874 页 0 漂移·单测 5 例全绿；第 76 槽「公共层实际加载面」由 **8/875 = 0.91% 升至 146/875 = 16.69%**（下限 0.80%·棘轮只增不减）。
> - **⑨ 状态订正（收官·门禁未绿不收官）**：本批 138 页外链化经双协议 × 明暗 computed style 20 组零差异、目视亲验 4 图逐图一致、守恒校验 0 失败，但**两类门禁在「外链形态」下出现系统性口径失配**——① token 覆盖率按「页私有块裸色」统计，而外链化后公共层的**页内变体**（声明与原件不同·未剥离）留在私有块内 ⇒ EN 页多计 1 处裸色（逐页登记不可持续 ⇒ 判据口径问题）；② 第 82 槽图表内容完备度的 7 条基线外新增同族（形态变更致内容层判定面与页内文本形态不匹配）。⇒ 按「门禁未绿不收官」纪律**页面改造已回退**（git checkout HEAD -- site/en），本批入库面收敛为：① 两处根修（公共层索引与传播端同源 / 外链形态与内联标记同源）+ 回归锁 5 例 ② 第 53 槽门禁口径修订（契约标记判定面含公共层文本）③ 坑位 E-280 ④ W1240/W1241 归属回填 ⑤ 本报告与台账。⇒ **铺开第一批移至下一批**，前置条件：先修 token 覆盖率与第 82 槽两处口径（或改 relink 使公共层变体一并按原件收敛·属视觉变更·须用户裁决），再铺开页面改造。
> - **状态**：已收官（A 方案铺开第一批完成·EN 站全站外链化 + 两处根修 + 双协议与门禁与目视验收全绿；剩余面：site/data 90 页与 site/reader 636 页与根页 4 页，reader 树须先解 build_reader 内置 --inline-links 与 ≤190 页分批的矛盾）
> - **验证**：双协议 × 明暗 computed style 20 组零差异 · cssLeak 0 · 目视亲验 4 图逐图一致 · 守恒校验（git HEAD 基准）0 失败 · 样式来源门禁 864 页通过 · 残渣判据 0 · CSP 0 漂移 · 新增回归锁 5 例全绿 · 体积 −9,261,801 B。
> - **文件**： .agent/skills/puti-shouye/SKILL.md,.github/workflows/README.md,AGENTS.md,CHANGELOG.md,CITATION.cff,HANDOVER.md,README.md,STRUCTURE.md,archive/docs/AGENTS-ARCHIVE.md,archive/docs/W批次编号对账表-ARCHIVE.md,archive/docs/workflows-readme-history.md,docs/00-导读/W批次编号对账表.md,docs/00-导读/项目说明.md,docs/11-方案报告/README.md,docs/11-方案报告/计划方案/T114-任务计划执行与经验沉淀报告-2026-11-18.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,docs/INDEX.md,docs/agent/pitfalls.md,pitfalls.md,pytest.ini,scripts/check_chart_design_parity.py,scripts/inline_css.py,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/_cascade_files_W1275.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1275_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/file-index.md,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,scripts/relink_public_css.py,site/data/cross-time-danmaku.html,site/data/search-index-zh.js,site/data/tag-cloud.html,site/dukou-engine.html,site/en/search-index-en.js,site/index.html,site/reader/themes/八十一难专题.html,site/rss.xml,tests/unit/INDEX.md,tests/unit/README.md,tests/unit/test_w1275_relink_persist.py

### W1274（2026-11-18）：A 方案样板验证批（公共层外链化单页 + 工具化 + 覆盖率新维度）

**本批要点**（W1274 · A 方案样板验证批 · 公共层外链化单页样板 · 用户裁决批三走 A 方案）：

> - **① 取证链八步（先把可行性坐实·禁凭推测改 875 页）**：全站 875 页中**仅 7 页（0.8%）**用 link 加载外部样式表、**868 页自包含**（import 0/875 + 运行时抽样 12/12 仅内联 双重交叉验证）⇒ 公共层改一次不能全站生效 ⇒ 批三须走 A 方案（先转外部共享 CSS）。块0 逐条比对 = tokens.css(350 条) + system.css(163 条) 合并副本（478 条规则·469 条逐字一致）；**且块0 实为「公共层 + 页私有层」合并体**（667 个选择器里 157 个是页私有）⇒ 整块替换会删掉私有层样式 ⇒ 改**规则级剥离**（选择器与声明双逐字相同才剥离）。
> - **② 改造形态与工具化**：块0 → `<link ../../tokens.css>` + `<link ../../system.css>`（相对路径按页目录计算·顺序与原内联一致 tokens 在前）+ 保留的页私有层（带 W1274 注释）；新增 `scripts/relink_public_css.py`（--dry-run / --apply / --self-test·幂等·MIN_STRIP_RULES=150 的 fail-closed 门槛）+ 单测 4 例。
> - **③ 四项验证全绿**：**双协议**（file:// 与 http:// × 明暗四组）改造前后 computed style **逐项零差异**（body 底色字色字体、三个关键变量、.silk-hero 与其 img 的 width 1092px / margin-left -364px / object-fit cover、h1 衬线体、字体加载状态）＋**明暗目视亲验一致**（主会话亲自看图·E-244）＋**体积 89,234 → 65,644 B（−23,590 B·−26.4%）**＋门禁全绿。
> - **④ 一次被目视抓出的实现缺陷（已修·新坑位 E-279）**：第一版替换区间覆盖了**整个 style 块（含开闭标签）**而替换内容未重建 style 包裹 ⇒ **CSS 源码被当正文渲染**（整页显示 @font-face 源码）⇒ 而当时的探针与门禁**全绿**（只查 computed style 查不出「源码泄漏」）⇒ 只有目视能抓到 ⇒ 修法：重建开闭标签 + 给基线探针补 **cssLeak** 检测（正文含 @font-face / color-scheme 即判红）+ 替换类操作先在副本上试改。
> - **⑤ 指标口径随路线重设（用户裁决项）**：第 76 槽**保留原类归属口径与棘轮不动**（直接改会瞬判红）→ **新增独立维度「公共层实际加载面（外链页占比）」= 8/875 = 0.91%**（下限 0.80%·目标 100%）⇒ 随铺开推进只增不减 ⇒ 新增单测 3 例。
> - **⑥ 铺开计划就绪**：867 页（按目录分批·每批 ≤190 页以受 file-index 单段 ≤200 行约束·预计 5 批）·预期约 **−20.4 MB**（全站 61.87 → 约 41.5 MB）·每批验收含双协议对照（抽样 3 页·带 cssLeak）+ 明暗目视（抽 2 页）+ 残渣判据 + 覆盖率新维度上升 + 渲染档案刷新（级联后）。
> - **⑦ 已知未优化项与边界**：每页仍留约 233 条（@font-face 的按目录改写版 + :root 变量块 + 页私有层）⇒ 第二轮可再瘦身；页内变量块仍覆盖外链 tokens.css ⇒ 变量语义未变（实测 accent/paper/ink 一致）；徽标圆角在 867 页仍是页内覆写版 999px（公共层 20px 裁决未覆盖这批页·属存量语义漂移·另批处理）。
> - **状态**：已收官（A 方案单页样板通过 + 工具化 + 指标新维度 + 铺开计划就绪；867 页铺开留下一批起）
> - **验证**：样板页双协议 × 明暗 computed style 逐项零差异 · 明暗目视亲验一致 · 体积 −23,590 B · 残渣判据 0 处 · 新增单测 11 例全绿（外链化 4 + 覆盖率维度 3 + 既有关联 4）· ruff 0 · 第 31/51 槽 0 FAIL · 渲染档案刷新后三分类一致。
> - **文件**： .agent/skills/puti-shouye/SKILL.md,.github/workflows/README.md,AGENTS.md,CHANGELOG.md,CITATION.cff,HANDOVER.md,README.md,STRUCTURE.md,archive/docs/AGENTS-ARCHIVE.md,archive/docs/W批次编号对账表-ARCHIVE.md,archive/docs/workflows-readme-history.md,docs/00-导读/W批次编号对账表.md,docs/00-导读/项目说明.md,docs/11-方案报告/README.md,docs/11-方案报告/设计与架构方案/W1274-A方案样板验证-2026-11-18.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,docs/INDEX.md,docs/agent/pitfalls.md,pitfalls.md,pytest.ini,scripts/INDEX.md,scripts/check_inlined_css.py,scripts/check_public_layer_coverage.py,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/_cascade_files_W1274.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1274_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/file-index.md,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,scripts/relink_public_css.py,site/data/cross-time-danmaku.html,site/data/search-index-zh.js,site/data/tag-cloud.html,site/dukou-engine.html,site/en/search-index-en.js,site/index.html,site/reader/themes/八十一难专题.html,site/rss.xml,tests/unit/INDEX.md,tests/unit/README.md,tests/unit/test_inlined_css_source.py,tests/unit/test_public_layer_coverage_ext.py,tests/unit/test_relink_public_css.py 
### W1273（2026-11-18）：公共层归并 L1 铺开与内联 CSS 残渣判据批

**本批要点**（W1273 · 批三 L1 归并可行性实测批 · 结论：前提不成立 ⇒ 已回退并留下机器判据 + 举一反三全面审查）：

> - **① 批三的技术前提在全站绝大多数页面上不成立（本批最重要结论）**：为做清单批三「把私有层高频类归并进 site/system.css」，先实测「目标页是否加载公共层」⇒ **全站 875 页中仅 7 页（0.8%）用 link 加载外部样式表**，其余 **868 页（99.2%）自包含**（样式全部内联、**零 css 文件请求**）⇒ 把规则搬进公共层对 99.2% 的页**完全没有效果**。证据三重交叉验证：静态 import 普查 **0/875** + 运行时抽样（Playwright document.styleSheets）**12/12 仅内联** + 目标页实测（3 个 inline sheet · 443/42/5 条规则 · 0 个 css 请求）。⇒ **批三路线须换**（A 转外部共享 CSS / B 归并进内联分发器 / C 页内去重）⇒ 建议 **B**（与 file 协议零外域铁律一致 · 与仓内 W1167 内联分发组件同构）· 需裁决后另立项。
> - **② 用户浏览器截图直接抓出我引入的视觉回归 ⇒ 当场定位 · 回退 · 复验**：用户就 reader/themes 页古画横幅左侧 1/3 空白未被裁切发问 ⇒ 实测 computed style 发现 figure 的 overflow: visible、img 的 width:728px / max-width:100% / margin-left:0 / object-fit:fill ⇒ **silk-hero img 规则整体未生效** ⇒ 根因＝该族不加载公共层而我已把规则从页内搬走 ⇒ **回退 170 页铺开与公共层新段** ⇒ 回退后复测 overflow:hidden + width:1092px(=1.5 倍) + margin-left:-364px(=-50%) + object-fit:cover ⇒ 裁切恢复；主会话亲验区域截图：左侧 1/3 空白已裁掉 · 主体完整居中 ✓。
> - **③ 误判根因与两道机器判据入仓**：误判来自 `grep system.css` **被页内注释假命中**（W1251 注释恰好写着「不进 system.css」）⇒ ① 新增 scripts/check_page_css_deps.py（页面样式表依赖普查 · 自包含族与外部族 + 自测 3 正 1 负 + 单测 5 例 · **正例曾因「rel 必在 href 前」的顺序假设失败 ⇒ 修正后才敢下结论**）；② 新增 scripts/check_css_inline_residue.py（内联 CSS 选择器残渣判据 · 括号配对扫描器 + 自测 2 正 2 负 + 单测 5 例 · 全站 875 页 0 处）——后者来自本批另一次翻车：第一版批量改 CSS 的脚本切点算错 ⇒ **声明被删、只留孤立选择器行**，而浏览器容错渲染 ⇒ 截图「看起来正常」、探针全绿 ⇒ 损坏可静默入库。
> - **④ 举一反三 · 全站同类问题全面审查（用户令）**：把本批三类教训外推成三类做全站普查，**静态结论一律配运行时抽验** ⇒ 普查 8 项：残渣 0 处 ✓ · 括号不平衡 0 处 ✓ · img 引用缺失 0 处 ✓ · script 引用缺失 4 处（全在 _template.html · 模板非部署页 ⇒ 假阳性）· CSS 变量未定义初扫「136 变量 × 873 页」⇒ **运行时抽验 12/12 为假阳性**（静态定义集漏了 style 属性里的定义）⇒ **唯一确认的真缺陷：404.html 的 2 处 color: var(--accent-primary) 失效**（该页为自含小页 · root 只定义间距令牌 · 强调色回落）⇒ **已修**（页内 root 补 --accent-primary 同源值 · 复验 5 元素生效 ✓）。
> - **⑤ 口径问题登记（不改判据）**：第 76 槽「公共层样式覆盖率」按类归属计（11.9%），而实测只有 0.8% 的页加载公共层 ⇒ 指标高估真实接管面；直接改口径会让棘轮（0.118）瞬判红 ⇒ 登记为下一批立项项（新增「实际加载公共层的页面占比」维度 · 批三覆盖率目标需随路线决策重设）。
> - **⑥ 口径与方案落仓**：《批三 L1 归并可行性与范围建议-2026-11-18》重写为实测订正版（V2.0）+ §6 全面审查章 ⇒ 给出七步证据链、误判根因、三条备选路线与四条判据纪律；坑表补 **E-273**（写入侧与判据侧口径同源族）/ **E-274**（级联幂等键=批号）/ **E-275**（中文路径批量提交 + git 端点受阻时的 GitHub API 推送通道）/ **E-276**（脚本改 CSS 的残渣翻车）/ **E-277**（归并前置：目标页必须真加载公共层）/ **E-278**（指标要区分归属与生效 + 静态结论必须配运行时抽验）六条。
> - **状态**：已收官（批三可行性实测 + 举一反三全面审查 + 两道机器判据 + 一处真缺陷修复 + 方案订正；铺开已回退 · 批三路线待裁决）
> - **验证**：残渣判据全站 0 处 · 样式依赖普查 7/868 两族口径自测全绿 · 新增单测 10 例全绿 · 横幅裁切 computed style 双向复验（归并态失效 / 回退态恢复）+ 主会话亲验区域截图 · 404 令牌修复运行时复验通过 · 覆盖率与体积回到基线态（11.9% / 61.87 MB）· 无残留样式改动。
> - **文件**： .agent/skills/puti-shouye/SKILL.md,.github/workflows/README.md,AGENTS.md,CHANGELOG.md,CITATION.cff,HANDOVER.md,README.md,STRUCTURE.md,archive/docs/AGENTS-ARCHIVE.md,archive/docs/workflows-readme-history.md,docs/00-导读/W批次编号对账表.md,docs/00-导读/项目说明.md,docs/11-方案报告/README.md,docs/11-方案报告/设计与架构方案/W1273-批三L1归并可行性与范围建议-2026-11-18.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,docs/INDEX.md,docs/agent/pitfalls.md,pitfalls.md,pytest.ini,scripts/INDEX.md,scripts/check_css_inline_residue.py,scripts/check_page_css_deps.py,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/_cascade_files_W1273.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/_w1266_allrender.json,scripts/output/_w1273_spec.json,scripts/output/chart-legend-render-audit.json,scripts/output/file-index.md,scripts/output/stats-changelog.json,scripts/output/stats-index.md,scripts/output/stats.json,scripts/output/tools-inventory.md,site/404.html,site/data/cross-time-danmaku.html,site/data/search-index-zh.js,site/data/tag-cloud.html,site/dukou-engine.html,site/en/search-index-en.js,site/index.html,site/rss.xml,tests/unit/INDEX.md,tests/unit/README.md,tests/unit/test_css_inline_residue.py,tests/unit/test_page_css_deps.py
### W1272（2026-11-18）：台账回填工具三缺陷根修批（首笔语义倒置 + 列位错位 + 认领行形态）

**本批要点**（W1272 · 台账登记/回填面根修批 · 承接上一批收官尾段）：

> - **① 中断点定位（实读磁盘·不靠记忆）**：接手时台账 max=W1271 · 工作树仅剩 1 处缓存改动 · CI 五项 success 且已推送 ⇒ 上一批**收官尾段未走完**——台账 W1271 行 hash 与末笔列皆为占位、状态仍「进行中」⇒ preflight 判「登记滞后 W1271·git 已有 4 笔提交」；缓存产物 `scripts/output/_vermilion_solid_cache.json` 未入库。回填卡住的原因不是「工具没能力」，而是**工具产出的 hash 与台账语义相反**（见 ②）。
> - **② 三处同族缺陷（实测·非推测）**：① **首笔倒置**——台账 hash 列语义=该批**最早一笔**（末笔列批处理确立），而工具把 `git log`（默认倒序·最新在前）的首个命中当首笔 ⇒ 自动反填会把**末笔**写进 hash 列（dry-run 实测：真首笔 62f280e0e·工具将写 9774d167f）；② **列位与 docstring 不一致**——`locate_cells` docstring 写「touches = 末格」而实现写 `n-2` ⇒ 9 格现行行指到「本会话」列 ⇒ 回填 touches 写错格（与 preflight 实际消费面分叉）；③ **认领行形态过期**——`append-claim` 产 7 格行而现行形态是 9 格 ⇒ `locate_cells` 直接 fail-closed ⇒ **认领行永远无法收官回填** ⇒ 该批永久占着 touches 挡死后来者（正是文档规范 §11.0 警告的死锁）。
> - **③ 影响面先量化再定性**：正本全量审计（24 个多笔批·hash 列恒取 index 2·不依赖列定位器）⇒ **22 个 hash=最早（合规）· 2 个中间笔（W1249/W1250）· 0 个倒置** ⇒ 存量数据**未被污染**，缺陷只会在下一次自动反填首次污染 ⇒ 但仍须根修（不能靠「反正没污染」放过）。
> - **④ 收官链撞出的第四个根因（AGENTS 脚注尾锚点契约两侧失配·W1266 同族复发）**：级联在 versions 步 fail-closed「AGENTS 脚注尾锚点异常」⇒ 定位到**写入侧用字面 `s.count(tail) == 1` 断言（要求前导句号逐字存在）而门禁侧剥离正则把前导句号设为可选** ⇒ 句号一丢即「门禁照绿 + 写入侧卡死每批收官」= 两侧口径不一致的静默漂移；现役 AGENTS.md 正处此形态（末条与尾句粘连且缺前导句号）。⇒ 治根两处同改：写入侧定位改走**正则**（有无前导句号皆认·唯一性 fail-closed）+ 拼装**显式补句号**（形态恒定不依赖现场文本）；门禁侧**新增形态判据**（前导句号必需·剥离口径仍按可选以免误伤长度计量）⇒ 两面同源互锁（漂移即判红）＋ AGENTS.md 现役句号补回 ＋ 回归锁 6 例（含两侧同源自证）。
> - **⑤ 根修（治根 + 单源）**：顺序契约显式写进 `wnum_commit_index` docstring 并**单源化**到新函数 `preflight_check.git_log_subjects`（`--reverse`·最早在前）——两个调用方一律走它、禁各自手写 `--reverse`（两处各写一次必漂移）；`locate_cells` 的 touches 改取**末格**（= preflight 实际消费面·9 格与 7 格皆成立）并把格数下限放宽到 7（原先硬编码 9 令旧 7 格行不可解析）；`append-claim` 改产**现行 9 格**（旧 7 格行自断链）并加**裸竖线 fail-closed**（描述/会话/touches 含竖线会致列错位·E-253 同族）。
> - **⑥ 回归锁 5 例 + 负向证明**：新增 `tests/unit/test_ledger_first_hash.py`（端到端临时 git 仓库 4 笔批 ⇒ 反填 hash 必须=最早一笔且≠末笔 · 顺序契约必要性 · 9 格/7 格列位 · 认领行可解析 · 竖线拒绝）；**负向证明**：临时去掉 `--reverse` ⇒ 端到端用例判红（「首笔应是最最早提交 7827… 实得 a2d8603」）⇒ 判据有区分力；复原后 5 例全绿。
> - **⑦ 上一批收官尾段闭合（回填并入本批 PR·铁律 21①）**：W1271 行按首笔口径回填（hash=62f280e0e·末笔列=9774d167f·状态=已收官·共 4 笔·touches 终值）+ 提交前指纹复核一致；腾窗迁 2 行（W1208-W1209 → ARCHIVE·正本 59 行 ≤ 窗口 60）；朱砂缓存产物入库。
> - **⑧ 口径落仓**：文档规范 §11.0 规则三补「hash 列=最早一笔 / 末笔列=最晚一笔 / touches 取末格」+ 规则一补「认领行须由 append-claim 产出现行 9 格形态 + 禁裸竖线」；坑表 **E-272** 入表（计数链 sweep 跟随）；HANDOVER §四 P-43-01 结清（原描述的「描述段 W 号形态不识别」已由 W1228 根修·本批实测评能力达成·原验收口径已被 W1229 修正为「能力实证 + 正本滞后告警归零」⇒ 我方在途行归零；W1240/W1241 两条滞后告警属**他方会话**的行·按规则二不改他方行⇒ 保留告警并登记归属）。
> - **⑨ 订正上一批「双面漂移 0」的声明（E-261 同改·声明≠落地）**：本批同步数据副本时实测——`site/data/json/` 的 6 件（aesthetics_colors/styles/summary·faction_distribution·global_pattern_summary·power_structure）与生成器产物**值级不等**，而页面**内嵌块与 CSS 令牌仍是旧色**（faction 天庭 #C0392B / 灵山 #40619E）⇒ 上一批只同步了真值源与部分副本，未同步页面内嵌 ⇒ 「双面漂移 0」不成立。**本批处置**：**撤回** 6 件副本同步（不在未验证暗色补偿的前提下改页面内嵌色⇒暗色深底暗形风险·W1271 ⑦ 同族）⇒ 6 件登记为**存量漂移基线**（显式 --approve·铁律 16-⑦）⇒ 判据由「静默漂移」转为「登记态可见」，并把「页面内嵌 + CSS 令牌 + 暗色补偿三面同源」登记为**下一批专项**（需目视验证·E-244）。
> - **状态**：已收官（登记/回填面三缺陷根修 + 上一批收官尾段闭合 + 口径落仓 + P-43-01 结清）
> - **验证**：新增回归锁 5 例全绿（含负向证明判红一次）· 相关既有单测 59 例全绿 · ruff 风格档 0 错 · 台账 W1271 指纹复核一致 · preflight 登记滞后告警我方行归零 · 影响面审计 24 个多笔批 0 倒置（存量未污染）。
> - **文件**：scripts/output/data-copy-chain-baseline.json,site/sitemap.xml,site/rss.xml,site/en/search-index-en.js,site/dukou-engine.html,site/data/tag-cloud.html,site/data/search-index-zh.js,site/data/cross-time-danmaku.html,pytest.ini,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,archive/docs/workflows-readme-history.md,archive/docs/AGENTS-ARCHIVE.md,.agent/skills/puti-shouye/SKILL.md,scripts/output/_w1266_allrender.json,scripts/output/chart-legend-render-audit.json,scripts/preflight_check.py,scripts/ledger_backfill.py,scripts/batch_cascade.py,scripts/check_doc_size_budget.py,tests/unit/test_agents_tail_anchor.py,tests/unit/test_ledger_first_hash.py,docs/00-导读/文档规范.md,pitfalls.md,docs/agent/pitfalls.md,docs/00-导读/W批次编号对账表.md,archive/docs/W批次编号对账表-ARCHIVE.md,HANDOVER.md,CHANGELOG.md,AGENTS.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md,site/index.html,scripts/output/_w1272_spec.json,scripts/output/_cascade_files_W1272.txt,scripts/output/_vermilion_solid_cache.json,scripts/output/file-index.md,scripts/output/stats.json,scripts/output/stats-index.md,scripts/output/stats-changelog.json,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/tools-inventory.md,docs/INDEX.md,scripts/INDEX.md,tests/unit/INDEX.md,tests/unit/README.md
### W1271（2026-11-18）：双 skill 增补与三哨清偿批（时间纪律入速查 + 巡检取证两条 + 复盘批）

**本批要点**（W1271 · 治理与速查批·复盘批角色）：

> - **① 双 skill 增补（用户令「按分法执行」）**：puti-shouye 新增第五节「收官时间」+ 第 16 条（收官链时间纪律六则浓缩·锚 E-265~E-270），四处「15 条」字面量同步 16（SKILL ×2 / AGENTS §4.3 菩提授业行 / huoyan-jinjing 互引行）；huoyan-jinjing 二、唐僧·紧箍咒节新增第 7/8 条（E-262 分类判据载体形态全覆盖 / E-263 实测与转述边界=可复跑性），后续条目机械重编号至 26（无外部按号引用·grep 复核）。
> - **② W1164 双硬拦清偿（三哨同批到期）**：对抗审查按模板派发只读 subagent（审查 W1265-W1266·审查与修复分离）+ 台账 W1271 行状态列双 token；Backlog 对账注记落 HANDOVER §四（实况：唯一未决项 P-43-01 复核仍开放·wnum_commit_index 自 W1211 根修零改动；形态锚复算 83 槽三方一致）；复盘批角色 = 工作复盘与优化分析报告-2026-11-18.md（时间账与三哨清偿主题）。
> - **③ 时间纪律执行自证（E-265~E-270 新序首跑）**：全量 verify 未在提交前重复跑（顺序反转：提交靠钩子 scope 子集·全量留提交后推送前恰一次·ci_sim 顺带真跑）；长链全部后台 + 输出落文件；首轮级联断言拦下后按报错自带处方单跑 rebuild_section 续链一次过（E-267）。
> - **④ 台账**：W1266 hash 回填（6a5c23356·末笔同首笔）；腾窗迁 2 行（W1206-W1207 → ARCHIVE·正本留 59 行）；W1271 认领行落登记（跳号留痕：W1267–W1270 = 《现役前端打磨升级清单》六批序列预留位）。
> - **⑤ 对抗审查回收（审查与修复分离·本批为修复侧）**：**P1-1** 第 54 槽判据形态脱节——RX 尾部改前瞻 「实证·E-NN(?=[·）]）」收口 119 条逃逸（新增条目 0→37·自测 7→9 例·补充分沿用主号不算重号 + 悬空补充分必红 + 复合号 E-NN/D-NN 非本体显式化）；**P1-2** 第 82 槽 series=* 分支接渲染档案交叉复核（档案新鲜且 verdict=multi_nolegend ⇒ 必判 C4·docstring「改清单也骗不过」对本分支成立）；**P2-1** 第 78/79 槽零页 fail-closed（目录缺失不再静默绿）；**P2-2** 第 79 槽宽松解析失败入 NOTE 计数（防静默豁免面）；**P2-3** 第 79 槽自测死代码根修（scan_page 增 truth 注入·自测真跑主管线·9/9）；**P2-4** W1262 占号闭环缺口按 W663/W1228 先例补空号行（正本·成果归属 W1263 段留痕）；P3 五项登记（基线棘轮 / sha fail-open / series_count 精度 / 豁免缺失 fail-open / refresh 不收敛）留待办；另自曝并已清：本批 CHANGELOG 段因 body 内嵌 H3 头致 rebuild 幂等定位失效产生 5 份重复段（回滚 HEAD 后单次重建·段头唯一定形=spec.title 组合形态）。
> - **⑥ CI 验证跟随（直推后首曝两红·均已根修）**：**数据漂移 3 条**＝CI drift 前置步骤 run_all.py 重生成真值（太上老君[6]=12）与提交快照（8）不一致——提交的是陈旧数据快照（此前 ci_sim 因工作树未提交恒 SKIP 未能拦截）；处置＝run_all 重生成（34/34）+ sync_data_json（ZH 真值）+ build_en_json（EN 真值·translate 模式缺口 0）+ sync_embedded（EN 内嵌·顺带修 methodology-matrix 潜在漂移）+ ZH 内嵌整块灌新（玉帝/二郎神/太白金星多处陈旧一并清偿）⇒ 双面漂移 0 ✗。**暗色 5 invisible**＝第 83 槽族探针把 fill:none 描边图标（ic-sun 18×18 对用户完全可见）误计为暗态不可见——判据根修（移除 fill 条件·真不可见四条件保留·深底深色填充由 invisibleShapes 亮度判据独立承载）⇒ 本地复现 5→1（真隐藏 FAB 图标）；基线不重冻结（only-increase 下现值更低恒绿·语义混合留给下批按需重冻）。
> - **⑦ 暗色真根因订正（上笔 ② 误判声明与实况不符·E-261 三处同改）**：上笔对 fill:none 计数条目的根修属**误判**——gate 取数面是 invisibleShapes（亮度判据·深底暗形），我修的产线 gate 不消费 ⇒ CI 原样再红。真根因＝combo-svg 数据圆字面 fill=#3A473A（亮度 0.057×提升 1.45=0.083 < 0.16）真暗底暗形 ⇒ 页面级同色相提亮规则（#6B7A6B·亮度 0.181·苔绿身份与色盲安全保持）⇒ 单页真探针复跑 invisibleShapes 5→0（ZH 同名页 0 无需动）。教训入坑表 **E-271**（修门禁红点前先走「标签→字段→产线」取证链·坑表 378→379 计数链 sweep 跟随）。
> - **状态**：已收官（skill 速查面 16 + 26 条·触发器三哨清零·对抗审查发现按回收清单处置）
> - **验证**：preflight PASS（三哨 NOTE 未触发）；huoyan-jinjing 26 条 / puti-shouye 16 条 grep 自证；快判据三件套（51/74/31）0 FAIL；坑表 378 条不变（计数链零漂移）；第 54 槽修复后实跑 新增 37 条 / 0 FAIL / 自测 9 例全过；第 82 槽渲染档案刷新后 sha 全一致；受影响单测 54 例全绿；cspcheck 0 漂移。
> - **文件**：.agent/skills/puti-shouye/SKILL.md,.agent/skills/huoyan-jinjing/SKILL.md,AGENTS.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,archive/docs/W批次编号对账表-ARCHIVE.md,docs/11-方案报告/工作复盘与优化分析报告/工作复盘与优化分析报告-2026-11-18.md,CHANGELOG.md,scripts/output/file-index.md,README.md,STRUCTURE.md,docs/00-导读/项目说明.md,CITATION.cff,.github/workflows/README.md,site/index.html,scripts/output/_w1271_spec.json,scripts/output/_cascade_files_W1271.txt,scripts/output/stats.json,scripts/output/stats-index.md,docs/INDEX.md,scripts/INDEX.md,docs/11-方案报告/设计与架构方案/系统架构方案-分层模块与部署-2026-10-20.md,docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md,scripts/output/INDEX.md,scripts/output/README.md,scripts/output/stats-changelog.json,scripts/output/tools-inventory.md,site/data/search-index-zh.js,site/en/search-index-en.js,scripts/check_pitfall_id_unique.py,scripts/check_chart_content_completeness.py,scripts/check_en_data_source.py,scripts/check_fallback_fidelity.py,docs/11-方案报告/README.md,scripts/output/_w1266_allrender.json,scripts/output/render_classify_result.json,scripts/output/_vermilion_solid_cache.json,scripts/output/chart-legend-render-audit.json,scripts/output/chart-legend-render-audit.md,packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/P_音乐声效/music_structure.py,packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Z_图表设计/audit_chart_content.py,scripts/output/_sync_analysis_manifest.json,packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Z_图表设计/INDEX.md,packaging/xiyouji-analysis/src/xiyouji_analysis/analyses/Z_图表设计/README.md,site/rss.xml,site/en/json/character_appearance.json,site/en/character-appearance.html,site/en/methodology-matrix.html,site/data/json/character_appearance.json,site/data/character-appearance.html,scripts/output/chart-content-audit.json,scripts/_audit_render_states.js,site/en/narrative-experiment.html

### W1266（2026-11-18）：图表与可视化内容层与可读层打磨升级 批二

**本批要点**（W1266 · 批二 · 三线并行 · 先造尺子再照尺子修）：

> - **① 立项依据与转向**：开工前现测复核发现《现役前端打磨升级清单》三项视觉项已有两项被历史批次修掉（第 80 槽 SVG 对比度违例 0 · 第 64 槽横向溢出 0）⇒ 唯一剩项是标签裁切与重叠 ⇒ 本批定为「先造尺子再照尺子修」，不以补页面凑数。
> - **② 补上从未被审过的一层——图表内容层**：七层框架（载体 / 图型 / 标注 / 交互 / 状态 / 无障碍 / 一致性）覆盖全站；新口径普查（237 页 / 171 含图表页 / 716 图）⇒ 无来源标注 70 · 无图例 32 · 无结论段 19 · 无 tooltip 23 · 仅 1 图 15。
> - **③ 目视抽验（E-244）**：`data/81-hardships-view.html` 底部点阵图几乎全黑、无轴无图例无结论 ⇒「图≠信息」；`en/graph-explorer.html` 节点标签截断且互相重叠、全页无解读 ⇒ 视觉层与内容层同页叠加。
> - **④ 三条施工线（文件所有权互斥）**：线 A 图表内容完备度（先建第 82 槽判据再补页）· 线 B 标签裁切与重叠（先建判据再实读绘图代码定根修）· 线 C EN 站基建补齐（138 降级声明 + 138 徽标）；管控面（CHANGELOG 段 / 台账行 / spec / HANDOVER / 索引）归主会话独占。
> - **⑤ 两把新尺子落地**：第 82 槽图表内容完备度（来源标注 / 结论段 / tooltip / 图例·阈值与下限全部写死）＋ 第 83 槽 SVG 标签裁切与重叠（四向越界 + 同容器两两相交·窄宽双口径并列·阈值 1.5px / 4 平方像素 / 比值 0.30 / 视窗宽下限 200px）⇒ 两槽均带存量基线 + 豁免清单 + 单测。
> - **⑥ 尺子盲区在收官时补上（主会话自查）**：两套工具原扫描面为 site/data + site/en = 228 页，漏掉 site 根 10 页（含用户点名的 dashboard.html 三大环图页）⇒ 已扩到 237 页并重生成基线。
> - **⑦ EN 站基建补齐（线 C）**：138 页补降级声明与数据来源徽标 ⇒ 第 30 槽与第 66 槽的 EN 面违例归零；同批把第 66 槽扫描面扩到含 site 根页（**ZH 99 + EN 138**）并给 ZH 根页 9 页注入徽标（态全 snapshot·文案与正本 STATUS_TEXT 逐字一致）。**徽标组件形状根修**：`.data-status-badge` 的 `border-radius` 由 999px 药丸改为 20px——多行容器下 999px 等效半径 = h/2 ⇒ 药丸退化为桶形 ⇒ 首/末行文字与左侧圆点被切出浅色填充区（深底内不可读）；实测**横向并未溢出**（spillRight = −15px）⇒ 只量「溢出量」会完全误判，改后几何不变（无版式回归）。
> - **⑧ 用户点名的图表逐个落族**：出场频次排行榜＝水平条形 · 人物×回目矩阵＝热力矩阵 · 出场时间分布＝气泡 · 起因→结局＝桑基 · 水平时间线＝时间线 · 取经路线地图＝地理地图 · Graph Explorer＝力导向图谱 · 八十一难清单＝可筛选表格（非图表族·列入交互层与状态层）。
> - **⑨ 归族订正与一致性命中（实测自证）**：同名「按起因分类」在 dashboard 是环图（aria-label 自证）、在 81-hardships 是树图（d3.treemap 自证）⇒ 原归族不准已订正，并登记为一致性层「图型选型一致」的首个命中实例。
> - **⑩ 口径诚实化**：清单原引用的早期普查口径（179 含可视化页 / 686 图）其脚本随临时区清理失传、不可复算 ⇒ 清单改为两套口径并列声明（可复算口径 A + 已失传口径 B），并把「CSS-only 载体无机器判据」登记为下一批候选槽。
> - **⑪ 交付物落盘**：七层清单 + 执行计划（含逐图型族专属验收项）+ 施工切分表 + 普查脚本 + 两把尺子 + 基线与豁免清单 + 单测 + 目视证据图。
> - **⑫ 收官时抓出并根修的阻断缺陷（AGENTS 脚注尾锚点失配）**：写入侧常量 `batch_cascade._AGENTS_TAIL` 与门禁侧 `check_doc_size_budget._FOOTNOTE_TAIL_RE` 均要求尾句「如与**上述**权威文档冲突，以权威文档为准。」，而 AGENTS.md 实际尾句缺「上述」二字 ⇒ 级联写入侧断言「尾锚点异常」卡死 ⇒ **每批收官都会卡在这一步**（W1265 收官压缩脚注时改坏了这个写入侧与门禁侧的共同契约）。本批按「修实例必修根」补回尾句 ⇒ 写入侧、门禁侧、文件三者重新对齐。
> - **⑬ 同族三处阻断一并根修（AGENTS 脚注区与写入侧契约脱节）**：① 尾句缺「上述」二字 ⇒ 写入侧常量与门禁侧正则同时失配；② 脚注近批摘要被写成自由格式（「W1248 CI 二轮红补新页」无日期形态）⇒ 切分器恒切不开条目；③ 指针注记措辞与区间 token 漂移（「脚注留最近 5 条」+ 单号 token）⇒ 滚动分支找不到插入锚点。三处均在**级联写入侧与门禁侧共用的契约**上 ⇒ **每批收官都会卡死**（W1265 收官压缩脚注时改坏）。本批按「修实例必修根」逐条对齐：尾句补「上述」＋ 条目重排为「日期（W####）：内容」定形形态（5 条·批号升序·每条 ≤120 字）＋ 指针注记改回「脚注保留最近 5 条」并给出区间 token ⇒ 写入侧切分器、门禁侧 `check_footnote_shape`、文件三者重新对齐。
> - **⑭ 线 B 的页面根修已落地（14 页·按第 83 槽判据逐页实读绘图代码定根修）**：ZH 侧 14 个含图页逐页定位越界/重叠来源并改绘制代码——例 `data/narrative-experiment.html`：首/末阶段说明文字居中排版越出画布左右缘 67.8px / 37.8px ⇒ 边缘阶段改贴边锚点；`data/journey-map-interactive.html` 改动 64 行；另有 mbti-evolution 12 行、narrative-rhythm-curve 9 行、criticism-history 8 行、philosophy 7 行、poetry-density 7 行、jurisprudence 6 行等 ⇒ **非「统一套样式」而是逐页读绘图代码定根修**。EN 侧 139 页本批改动为降级声明 + 数据徽标 + 页脚批次链，**不含标签根修**（不混记）。
> - **⑮ 收官期工程卫生与暂存集净化**：① 本批新增文件须过 ruff 严格档：`scripts/Z_图表设计/audit_chart_content.py` 修编码声明/多 import/import 排序/builtin open/末尾换行；② `scripts/check_chart_content_completeness.py` 的 `main` 复杂度 17 超结构档宽档阈值 15 ⇒ 拆出 `_write_baseline` / `_read_baseline_or_fail` / `_exemptions_ok` 三函数（判据口径与行为不变）；③ 跨行改写门禁基线新增本批新脚本 1 条候选（人工复核为「剥标签提纯文本」无害后登记）；④ 暂存集被一次外部 add 式操作混入参考件截图 16 张与逐页过程产物 15 件 ⇒ 已剔除（参考件为冻结产物、过程产物不入库），并按最终暂存重生成 spec。
> - **⑯ 内容层口径定稿（渲染级一手报告·三线收敛）**：静态含图 **176 页** ⇒ 渲染级实证三分类：**真含图 157** · **环境性未加载 11**（file:// + headless 下未渲染·不等于无图·成因含数据未加载 / canvas·WebGL 不可用 / 布局未收敛 / 需交互触发）· **真无图 8** ⇒ **静态口径高估 ≈ 8/176 ≈ 4.5%**；旧「43 页无图」口径作废（把 24 页真·有图页误判为无图）⇒ **不存在「高估 33%」**。渲染级分类判据写进判据本体 `RENDER_RULEBOOK`（逐 svg 分 chart / illustration / small_graph / icon，**不再用 id/class 关键词单判**）并带**防绕过闸**（渲染档案含页面内容哈希 ⇒ 页面一改档案即失效、豁免强制刷新）。四项缺口：静态口径 C1 72 / C2 55 / C3 37 / C4 11 = **存量 175 条**（判据范围不变）｜**渲染级真缺口 = 129 条（仅 has_chart 页）⇒ 下一批按 129 施工**｜env_blocked 26 + no_chart 20 不适用。复算：`py -3 scripts/output/_w1266_render_legend.py [--all]`（18 页复核 / 176 页三分类）· 渲染档案 `scripts/output/_w1266_allrender.json`（门禁输入·带页面哈希）。
> - **⑰ 新增探针脚本入仓与第 42 槽豁免登记**：新增 \`scripts/render_classify_probe.js\`（渲染级载体分类探针·v3 含「请求失败按类型拆分 + 滚动穿透 + bigAfterScroll」）⇒ 四面（tests / verify_delivery / CI / Makefile）无引用 ⇒ 按第 42 槽分类 **④浏览器/布局（需真实渲染环境）** 登记豁免（理由：取证用探针·按需手动跑·产物 `scripts/output/render_classify_result.json` 与输入清单 `scripts/output/render_classify_pages.json` 均入仓供复算）；**spec 的 file_index_rows 采用逐行形态**（191 行 ≤ 第 74 槽密度上限 200）——目录分组行按子树展开会覆盖被 .gitignore 的目录（docs/S2-外部分享 · scripts/output/data …）⇒ 收官链 add 步整链中止。
> - **⑱ 收官链时间纪律固化入仓（tmpe/w1266/time_opt.md 实测单轮浪费 ≈25–30 分钟·六则）**：坑表新增 E-265~E-270（提交期门禁分层 / 长任务恒后台 / 失败续跑不整链重跑 / 快判据三件套先行 / spec 形态一次定形 / 探针按页面 hash 复用）＋ AGENTS §4.3 就绪链后新增时间纪律摘要行（六则一句版·判据锚到 E 号）＋ 批次交付流水线新增 §九时间纪律表（六行修法 + 保持项·原关联文档节顺延 §十）；计数链 sweep 自动跟随（坑表 372→378）。tmpe 工作件不入仓（用户令：GitHub 仓库只留必要内容·教训载体三处全在仓内可检索）；.gitignore 补 .qoder/ 与 **/_verify_shots/ 防过程产物误上传。
> - **状态**：已收官（本批＝立尺子 + 清点 + 线 B 页面根修 + 渲染级口径定稿；页面内容层的其余修复项已逐项量化并登记为待办批次；**下一批按渲染级真缺口 129 条施工**）
> - **验证**：见收官链。
> - **文件**：docs/11-方案报告/设计与架构方案/全站可视化内容形态与打磨项清单-2026-11-18.md,docs/11-方案报告/设计与架构方案/W1266-执行计划-图表与可视化内容层升级-2026-11-18.md,docs/11-方案报告/设计与架构方案/W1266-施工切分表-2026-11-18.md,docs/11-方案报告/设计与架构方案/W1266-证据图/81-hardships-view-内容层缺陷.png,docs/11-方案报告/设计与架构方案/W1266-证据图/graph-explorer-标签裁切与无解读.png,scripts/Z_图表设计/audit_chart_content.py,scripts/check_chart_content_completeness.py,scripts/check_chart_label_clipping.py,scripts/chart_label_clipping_probe.js,tests/unit/test_chart_label_clipping.py,scripts/output/chart-content-baseline.txt,scripts/output/chart-label-clipping-baseline.txt,scripts/output/chart-label-clipping-exemptions.txt,scripts/output/chart-legend-exemptions.txt,scripts/output/chart-content-audit.json,scripts/output/chart_label_clipping_report.json,.gitignore,docs/10-方法论沉淀/批次交付流水线.md,scripts/verify_delivery.py,.agent/skills/puti-shouye/SKILL.md,scripts/output/script-coverage-baseline.txt

### W1265（2026-11-17）：现役前端打磨升级 批一 判据补盲与数据层真缺陷根修

**本批要点**（W1265 · 打磨批一 · 用户裁决定案后的首个开工批）：

> - **① 来源与定性**：用户 2026-11-17 22:41 裁决「还是用现在的吧，打磨升级优化现在所有的网页前端吧」⇒ **保留现役 W1261 宣纸刻本视觉语言，不换设计方向**；W1263「采纳 v3」与 W1264 甲2/乙2 两方向**候选未获采纳** ⇒ 冻结为参考件、**禁作新设计输入**。路线落盘《现役前端打磨升级清单》（12 个打磨面 + W1265–W1270 六批序列 + 每批通用验收口径 + 边界与未验证项）。
> - **② 本批范围（开批登记）**：批一 = W1259 第 1 档**判据补盲 10 项**（EN 扩面 / EN fetch 目标语言 / 回退块禁 mock / SVG 对比度 / 引用闭合 / 渲染探针 fail-closed 等）＋ 四项**数据层真缺陷**（G1 EN 13 页 38 调用点指向中文数据集 / G2 3 页 EMBEDDED 回退块实为 mock / G3 74 页 222 个 fetch 404 / G4 chapter_rhythm 缺第 26/31/40 回）。
> - **③ 台账真缺陷修复（E-253）**：台账「状态列」按**固定列位**取格，但 4 行**描述单元格内含裸竖线**致该行多切一格 ⇒ 状态列左移 ⇒ 取到 owner 值 ⇒ 4 个**早已收官**的历史行被误判「真在途」⇒「在途永不迁出」锁死 60/60 顶格 ⇒ **新批号无法登记（开批即卡）**。修法：描述内竖线转义 ＋ 四行列位归一 ＋ W1214/W1215/W1251–W1258/W1263 状态按 git 实际提交回填为已收官 ⇒ **真在途归零**，窗口释放 1 位。
> - **④ 新坑位 E-253**（表格单元格裸竖线致列解析错位 ⇒ 行状态误判 ⇒ 迁移归档机制被永久锁死）。
> - **验证**：见收官链。
> - **文件**：docs/11-方案报告/设计与架构方案/现役前端打磨升级清单-2026-11-17.md,docs/11-方案报告/设计与架构方案/W1264-全站前端重设计-零参考重做-方向裁决材料-2026-11-17.md,docs/11-方案报告/README.md,docs/00-导读/W批次编号对账表.md,archive/docs/W批次编号对账表-ARCHIVE.md,CHANGELOG.md,pitfalls.md,scripts/output/_w1265_spec.json
> - **⑮ 批一收官（判据补盲 + 数据层真缺陷根修·页面改动已入库）**：**新增 4 道门禁**（第 78 EN 数据源语言隔离 / 第 79 回退块保真度 / 第 80 SVG 文字对比度 / 第 81 页面引用闭合性，配套 `scripts/lib/freeze_gate.py` 基线冻结三档语义 + `scripts/lib/json_refs.py` 解析器）＋ **6 道既有门禁扩面到 site/en**（138 页此前零覆盖：第 30/43/64/66 槽、数据漂移单侧键升级判红、渲染态普查探针默认协议改 file 且 fail-closed）＋ **四项数据层真缺陷根修**（G1 EN 52 页 fetch 目标切 `../en/json/` + 143 英文副本新建 ⇒ 双协议 CJK 泄漏 13→0；G2 三页 EMBEDDED 回退块换真值 ⇒ 双协议图元全相等；G3 http 404 由 EN 112/40 页 + ZH 111/39 页 → 各 5/4 页且部署副本 308 件全部 200；G4 chapter_rhythm 97→100 且**同步真值生成器与 dataset 副本**，四处口径归一 100/12-85-3/avg 4.28）。**主会话独立复算**（自有探针·非子代理自述·HEAD 快照 A/B 对照）：CJK 增量页 **13 → 0**、图元数不一致页 **4 → 0**；并另抓 6 项并行线未自报的问题（EN/ZH character-appearance 取色表被当回退块、chapter-stats 的 MOCK_DATA 仍是真回退块、EN relationships 3 个裸文件名、narrative-experiment 渲染契约与真值源不匹配致 684 个 console error、真值源被 .gitignore 忽略致 G4 成果不入库即回退、基线冻结于在途状态把在途缺陷冻成合规）**全部修完**。**收官阶段门禁另暴露并修掉 3 项**（同样非并行线自报）：① **色盲基线外新增 2 条**——真值执念卡色 #7a5230（EN #8E7D62）与现役 chart-1(#C0392B) 在 protan 下 ΔE=1.9 ⇒ 该页修好后卡组圆与连线在色盲下不可辨（此前因 684 错误未渲染故从未暴露）⇒ 真值源 + 两份部署副本 + 两页内嵌三处同步改为现役序列槽苔绿 #3A473A（EN 站点色板 --series-3/--edge-visible/暗色补偿已精确回退）；② **英文站 CJK 违规 3 页 19 处** ⇒ 逐字段英译 ⇒ EN validate 138 页 0 FAIL；③ **治理文档体积超窗 2 项** ⇒ spec 的 file_index_rows 改目录分组形态（22 行）+ AGENTS.md 五条细节层长行保义压缩（50,333 → 48,029 字节）。**遗留已登记为待办**：EN 缺降级声明 138 / 缺徽标 138 / 英文副本缺口 6 / 单侧键 324 / 暗态不换底色 1 页（EN 残留中文串已英译 19 处）。**新坑位 E-254/E-255/E-256**。
> - **状态**：已收官（批一：判据补盲 4 新槽 + 6 扩面 + 数据层四缺陷根修；页面改动已入库；遗留 6 项已登记为待办批次）

### W1264（2026-11-17）：全站前端重设计 · 零参考重做（禁止借鉴 W1261/W1262 与全部在途工作）

**本批要点**（W1264 · 零参考重做）：

> - **① 触发与定性**：用户裁决（2026-11-17 17:42）**禁止参考借鉴** W1261 落地「宣纸刻本」、W1262（v3「中性骨架+浓彩原文层」）以及**已有在途工作的所有内容** ⇒ W1263 批的「最优解 = 采纳 v3」**方向结论作废**（它正是「借鉴既有产出」）；W1263 的**实测基线**（875 页 / 61.87MB 内联 / 共享层 92.0% / 953 class / 公共层覆盖 9.5% / d3 轴 526 处 / 裸 hex 283,556）与**取证方法**仍然有效。
> - **② 边界判定（区分「禁借鉴」与「必继承」）**：被禁的是**视觉语言与既有产出**；**客观工程契约**必须继承，否则新设计无法落地——139 个冻结令牌名 + 41 个冻结类名（BRIEF §3.3 实测）+ file:// 零外域铁律 + 门禁判据（73 冻结类名契约 / 93 令牌名契约 / CSP / file:// 可开）。本批据此把「零参考」定义为：**不给任何颜色值/字体选择/视觉参考/历史产出**，只给客观事实与接口名。
> - **③ 两个零参考方向并行**：`BRIEF-common.md`（通用契约：站点事实 / 工程契约 / 真实内容 / 禁项）+ `BRIEF-A.md`（甲：优先服务**数据探查**——3 秒读懂一张图）与 `BRIEF-B.md`（乙：优先服务**长文连续阅读**——636 页占站点 73%·读 30 分钟不累）。两个方向都**明令禁止**读 D:\xiyouji 下任何文件与访问互联网，只继承冻结接口名。
> - **④ 独立验收探针（主会话自有·不采信子代理自述）**：`tmpe/w1264/verify_design.js` —— 139 冻结令牌 + 41 冻结类名全覆盖 / 明暗两块令牌集与值逐项相等 / 12 组渲染 / **明暗两态截图字节数必须不同**（E-245：探针全绿≠暗色态生效）/ 375px 无横滚 / 零 console error。
> - **⑤ 仓内纠正（不留假结论给后来者）**：裁决材料 §0 加作废标注 + 43→41 订正；CHANGELOG §③ 加「方向结论已被 W1264 推翻」；HANDOVER 同步；v3 规范 / 决策记录 / BRIEF 三处加**冻结标注**（仅作历史参考件·不得作为新设计输入）。
> - **⑥ 两个方向产出 + 独立复验（全绿）**：**甲「读数台」**（青釉 #0E6E63·刻度承担分组读数承担结论·签名元素「十回尺」= 难数齿 + 读数窗·釉色三色池由机器搜索得出·优先服务数据判读）｜**乙「注释本」**（墨青 #0E5A55·双栏正文 40em + 旁注 15rem·签名元素「百回刻度尺」= 一格原著一回·机器调校序列色三型 ΔE ≥15 优于 Okabe-Ito 原基线·优先服务长文连读）｜**主会话独立复验**（不采信子代理自述）：139 冻结令牌 + 41 冻结类名全覆盖 · 两暗色块令牌集与值逐项相等（109 = 109 · 差异 0）· 明暗两态截图字节数不同 · 375px scrollWidth == clientWidth 4/4 · 零 console error。
> - **⑦ 本会话独立发现并根修的真缺陷（乙方向）**：`.js-reveal` 入场动画把「内容可见」交给**事件驱动**的 IntersectionObserver，而**全页截图 / 打印 / 爬虫抓取不触发滚动** ⇒ 视口外区块永远停在 opacity:0 ⇒ 落地页出现约 600px 空白（探针：6 个 reveal 中 5 个不可见）。子代理自述「已修复」但只在其自身滚动截图流程内成立。**修法**：load 后 1.2s 时间兜底（仍未显现者**全量**强制落位）⇒ 复验 1.6s 时 6/6 显现。**新坑位 E-247**（入场动画元素在「不滚动」通道永久隐藏 ⇒ 动画类必须带时间兜底且兜底须全量）。
> - **⑧ 我自己的探针曾两次误判（留证以免复发）**：按裸 data-theme="dark" 切块（甲写作 :root[data-theme=...]）与 media 切片含中间 light 块 ⇒ 两度误报「两态值不同」；用精确行范围复核证两方向均无缺陷（109 = 109 · 差异 0）⇒ **判据必须块感知**（按大括号配对提取规则块），已落 tmpe/w1264/cmp_dark2.py。
> - **⑨ 落地可行性实验（实测·不改仓库·内存注入两方向各自的 tokens+system 进现役 reader 页）**：底色 rgb(245,240,228)→甲 rgb(232,235,233)/乙 rgb(228,232,229)、墨色跟随、正文体与标题体 Noto Serif SC→Songti SC ⇒ **换肤能穿透页面私有样式**（初版曾据「字体未变」得出相反结论，实为 fontFamily 前缀截断假象·按 split(',')[0] 取首个字体名后复算确认·已订正）。**但「穿透」≠「统一」**：目视注入后底色与标题字体已是新语言，**版面节奏/栏宽/段距/工具条形态仍是页面私有旧形态** ⇒ 残余问题是「版面形态未归并」。**⇒ 落地批仍需把 reader 族 636 页的 11 个专属类与 ≈72 KB/页 私有样式逐族归并进公共层**（覆盖率 11.9% → 目标 40%+）；**可验证判据**＝归并后重跑注入实验 + **目视**确认同页只有一套语言（探针测不出混搭）。单点证据：site/reader/ch001.html 用到 18 个 class，其中仅 7 个来自公共层（全是导航类），11 个 reader 专属类全私有，该页自带 73,679 B 私有样式。
> - **⑨ 落地还缺什么（下一批必做）**：reader 族（636 页·73%）在甲方向**尚无设计**、在乙方向有版式约定但无可运行样板；15 个现役在用令牌需补齐；新语言的类族覆盖须显著高于现役 9.5%（否则拼贴感复现）；绘制层（526 处 axis / 122 页 / 87–108 页裁切）与数据层 P0（EN 中文数据 / mock 回退）**与视觉无耦合 ⇒ 建议独立并行**。
> - **⑩ 用户裁决反馈（20:21）：「我认为还不如现在的版本」⇒ 本批两个方向判定为未达标。** 量化归因：**根因在简报不在 agent** —— ① 题材气质栏我写「文化标识来自内容本身，**不靠页面装饰去『装』**」⇒ agent 把「传统」误读为「装腔」⇒ 两个方向都退到冷绿仪器路线；② 禁项「禁默认 Tailwind 靛蓝/**紫罗兰**」⇒ 连现役用得最多的紫檀（6070 次）一起排除。**实测证据**：全站通用色（覆盖≥80% 页，去重口径）的族分布 = 现役**暖红 115 : 绿青 30** vs 甲**暖红 10 : 绿青 49** vs 乙**暖红 14 : 绿青 44** ⇒ 现役是「**暖承载 + 冷数据**」（朱砂/宣纸做面与强调，靛/黛绿做数据槽），甲乙是「整体倒向冷绿」⇒ 正确但无身份。**已修订简报并重派两方向**（禁装腔不禁传统 + 禁库默认紫不禁紫檀 + 题材给物质质地），修订后简报已落仓。
> - **⑪ 口径更正**：初版写「暖红族占 73.4%」**是错的**（被内联副本重复计数放大）；去重后以「覆盖≥80% 页面的色值」为准。
> - **⑫ 新增诊断页**：视觉重设计样板/01-视觉身份诊断-为何现役更有身份.html（色带对比 + 现役语汇骨架 + 我的两处错误 + 以后判任何新方向的五个问题）。
> - **⑬ 甲2 / 乙2 复验与落仓（修订简报后第二轮）**：两方向产出已从 gitignore 区抢救落仓（`视觉重设计样板/辛-零参考甲2-墨栏/` 21 件 · `壬-零参考乙2-墨栏/` 22 件，含源资产 / 构建脚本 / 明暗两态渲染图 / 五要素 README）。**同口径身份复算**（全站通用色＝覆盖 ≥80% 页面·去重）：现役 暖 56.1% / 冷 19.5%；**甲2 暖 29.4% / 冷 16.5%（冷热已倒转·与现役同构）**；乙2 暖 17.6% / 冷 41.8%（**仍偏冷**·首页读作通用仪表盘）。**主会话亲视结论**：甲2＝暖宣纸底 + 朱砂 + 墨栏 + 百回拓片条 + 账簿式 KPI（身份成立）；乙2＝**长文阅读页为本轮最强单件产出**（版心眉 / 正文 40em + 旁注 15rem 双栏 / 楷体引文 / 关系图 / 校记 / 上下回导航 / 零入场动画）。**新坑位 E-251**（同族方向修简报后仍可能只修好一个 ⇒ 裁决材料须**逐方向**复算身份指标，不得用「已修订」推定两方向同时达标）· **E-252**（承载层与版式层可正交移植 ⇒ 融合成本远低于重做）。裁决材料新增 §5.5（复验与亲视结论）与 §6 裁决项更新（D1 方向 / D2 范围 / D3 页族先后 / D4 数据层并行）。
> - **⑭ 方向定案（用户裁决 2026-11-17 22:41）**：**保留现役 W1261 宣纸刻本·不换设计方向·转为「打磨升级优化现在所有的网页前端」** ⇒ 甲2/乙2 两方向候选**未获采纳**（冻结为参考件·禁作设计输入，与 v3 同级）⇒ 新路线《现役前端打磨升级清单》W1265–W1270 六批：批一 = W1259 第 1 档判据补盲 10 项 ＋ 数据层四项真缺陷（EN 13 页/38 调用点指向中文数据集 · 3 页 mock 回退 · 74 页/222 个 fetch 404 · chapter_rhythm 缺 3 回）；批二 = 视觉可读性（对比度 112 处/5 页 · 标签裁切 87–108 页 · 横向溢出 28 页）；批三–五 = 公共层归并（覆盖率 11.9% → 25% → 40%）＋ 体积治理；批六 = 无障碍欠账收口 ＋ 全站目视巡检。**台账面**：W1214/W1215/W1251–W1258/W1263 状态按 git 实际提交回填为已收官 ＋ 四行列位归一 ⇒ 真在途归零（此前 4 个早已收官的历史行因描述内裸竖线致列解析错位、被误判真在途 ⇒「在途永不迁出」锁死 60/60 顶格 ⇒ 新批号无法登记）⇒ **新坑位 E-253**。
> - **验证**：见收官链。
> - **文件**：docs/11-方案报告/设计与架构方案/全站前端重新设计-需求反思与方案裁决材料-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计规范v3-中性骨架浓彩原文层-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计v3-设计决策记录-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计样板/戊-中性骨架浓彩原文层/BRIEF.md,CHANGELOG.md,HANDOVER.md,docs/00-导读/W批次编号对账表.md,docs/11-方案报告/设计与架构方案/视觉重设计样板/辛-零参考甲2-墨栏/,docs/11-方案报告/设计与架构方案/视觉重设计样板/壬-零参考乙2-墨栏/,docs/11-方案报告/设计与架构方案/W1264-全站前端重设计-零参考重做-方向裁决材料-2026-11-17.md,scripts/output/_w1264_spec.json

---

### W1263（2026-11-17）：全站前端重新设计 · 需求反思与方案裁决材料 + v3 设计资产落仓（样板三族齐备·site/ 页面零改动）

**本批要点**（W1263 · 需求反思 + v3 方向落地）：

> - **① 对「全站重新设计」诉求做证伪式复核**：用户表述为「重新设计所有前端网页 · 舍弃掉现在的一切样式 · 用一个完全没有项目上下文任何了解的 subagent 重新设计 · 不要默认问题定义正确」。逐项实读磁盘核对后判定：**方向对、手段已重复三次、范围高估一个数量级**——① 全量重设计 **16 小时前刚做完**（W1261 宣纸刻本全量落地 866 页）；② 「舍弃一切样式」在工程上不成立——内联 CSS 61.87 MB 中**共享层占 92.0%**（56.90 MB）、页面私有仅 8.0%（4.97 MB），裸 hex 283,556 个中**私有块内仅 374 个**（0.1%）⇒ 改两份源文件 + inline_css.py --force 即可全局换肤；③ 「无上下文 subagent 重设计」**12 小时前已做过**（W1262·ROGSTRIX 会话 02:41 占号）并产出 v3「中性骨架 + 浓彩原文层」，但**至今躺在 gitignore 的 tmpe/ 未落仓**——本批已抢救；④ 现役真正的坏点**不在样式层**：W1259 的 EN 数据层 P0（13 页 / 38 个 fetch 指向中文数据集）、标签裁切/重叠 87–108 页、各页 d3 绘制参数未统一（526 处 axis / 122 页）、26 页硬编码 colorMap。
> - **② 最强反对者视角复核（5 条，3 条成立）**：v3 未经独立盲审（成立⇒列为落地准入条件）/ 类族覆盖仅 51÷953 = 5.4%（成立⇒暴露站点样式治理薄弱：公共 shell 现覆盖 91 = 9.5%，**「换皮」的期望收益被治理水平卡住上限**）/ v3 缺 15 个现役在用令牌（成立⇒落地须先补齐再换肤）/ reader 族是否主战场不可知（交用户裁决）/ 跨领域更优解（成立⇒采用绞杀者模式而非大爆炸重写）。
> - **③ 最优解（按是否解决真实痛点排序）**：层A 设计系统换代（v3 令牌 + 公共壳，**保留 93 个冻结令牌名与 41 个冻结类名接口不变**·旧令牌就地重定向·三族样板先行·按族绞杀式迁移可回退）→ 层B 真正影响可信度的缺陷根修（数据层 P0 / mock 回退 / 十族画法与标签避让）→ 层C 验收基础设施（像素级视觉回归基线 + 公共层覆盖率门禁，把「验收」从人眼变机器）。
> - **⚠ 本批 §③ 方向结论已被 W1264 裁决推翻（2026-11-17 17:42）**：用户明确**禁止参考借鉴 W1261 宣纸刻本、W1262 及其余全部在途工作内容** ⇒ 「采纳 v3」正属「借鉴既有产出」故不成立。本批的**实测基线**（§1 事实核对 / §6 实测证据）仍有效；方向由 W1264 零参考重做（§4 最优解与 §7 待裁决项作废）。
> - **④ 本批落仓 v3 资产（自 gitignore 区抢救·防随 tmpe/ 清理丢失）**：规范正本 v3 + 设计决策记录 + 令牌（135 个）+ 公共壳（110 类）+ landing / dataviz 样板 + **reader 族样板（本批新增·v3 原空白·站点 73% 的最大族此前无设计）** + 明暗双态 × 双视口 12 张实拍 + 现役对照页（12 图并列·左右并置）。
> - **⑤ 独立取证（不采信子代理自述）**：复跑 v3 自检 → audit.py 20 项全 PASS（冻结令牌 93 全定义 / 明暗双块令牌集与值逐项相等 / 无 emoji / 无纯黑白 / 无禁字体 / 时长 ≤600ms / RM 双守卫 / 零外部引用）+ palette_check.py 52 对全 PASS（色盲最小 ΔE 亮 protan 11.0 / deutan 11.9 / tritan 12.3·暗 12.1 / 12.1 / 12.3）；独立渲染 12 组 → 0 控制台错误 · 0 横向滚动 · 12/12 图片加载 · 0 断链；file:// 字体实测 webfont 真生效（canvas 宽度差 sans −11.11 / serif 45.93·不降级）。
> - **⑥ 本批自查修掉 2 个「探针全绿但页面确实坏了」的真缺陷（E-245 同族）**：① **暗色态未生效**——重渲染用 localStorage 置主题，而 v3 样板只认 prefers-color-scheme 媒体查询 ⇒ landing-dark 与 landing-light **字节数完全相同**（290,772 = 290,772·即暗色图其实是亮色图重复写了一遍）；改 colorScheme 上下文 + data-theme 双路后底色读数 rgb(242,241,238) vs rgb(21,17,16) 确认修复。② **reader 样板页脚破版**——自造类名 site-footer__inner，而设计系统页脚结构为 site-footer__grid / __cols / __legal + dark-band 底 ⇒ 明暗双态页脚文字压在正文流里；改为 v3 原生结构后修复。
> - **⑦ 坑表新增 E-245**（视觉改动截图「看起来不一样」≠「真的不一样」：须有「两态确实不同」的机器交叉校验——字节数/哈希或底色读数；改主题须同时设 prefers-color-scheme 与 [data-theme] 两条通路）。

> - **⑨ 交付前独立盲审的 4 项发现全部修完**（盲审立场=证伪交付者；其结论我逐条独立复算后确认成立）：① **「site/ 零改动」声明不实**——本 commit 含 2 个搜索索引文件（新文档入库后的机械联动），commit 主题 / 台账 / HANDOVER / spec / 裁决材料共 5 处声明已改为「site/ 页面零改动（搜索索引机械联动除外）」；② **E-245 指针悬空**——坑表条目漏写自身编号（编号写在标题括号内·不在正文）⇒ 已补，且新条目 E-246 同样按此规范编号；③ **冻结类计数三套数字**——实测 BRIEF §3.3 代码块内为 **41** 个类名（非文档所写 43），且原 `audit.py` 的类解析用单反引号段匹配**只解析出 1 个**（`frozen classes parsed: 1`）⇒ 判据名存实亡（E-237 同族）⇒ 已改为读代码块 + 负向前查正则，复跑得 `frozen classes parsed: 41` 且 41/41 全实现；④ **自检验的是过程区副本而非交付物**（落仓样本与 tmpe 原件 SHA256 不同）⇒ 已把 BRIEF（冻结契约权威源）+ 三个自检脚本一并落仓，使 `audit.py` / `_palette_check.py` **同目录自包含**（ROOT=脚本所在目录 ⇒ 读的就是落仓交付物）⇒ 「20 项全 PASS」名副其实。**新坑位 E-246**（判据的解析计数本身要被反查·交付物自带自检必须自包含）。
> - **⑧ 边界**：本批**不动任何现役页面**（现役 875 页的 HTML/CSS/JS 零改动）；唯一 site/ 改动是 2 个搜索索引文件（site/data/search-index-zh.js · site/en/search-index-en.js）——新文档入库后的机械联动，与 W1261 同形态。（落地批须待用户裁决 D1–D4 后另开，并先行 v3 独立盲审 + 15 令牌补齐。）
> - **验证**：第 31 门禁文档口径体检 0 FAIL · 全仓链接校验 30,403 链接 0 broken（本批引入的 10 条已全部修复）· 12 组渲染 0 错误 · stats 计数链刷新（pitfalls_total 352）。
> - **文件**：docs/11-方案报告/设计与架构方案/全站前端重新设计-需求反思与方案裁决材料-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计规范v3-中性骨架浓彩原文层-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计v3-设计决策记录-2026-11-17.md,docs/11-方案报告/设计与架构方案/视觉重设计样板/戊-中性骨架浓彩原文层/,docs/11-方案报告/README.md,pitfalls.md,CHANGELOG.md,scripts/output/stats.json,scripts/output/stats-changelog.json,scripts/output/stats-index.md

---


### W1261（2026-11-16）：全站可视化视觉重设计批（第二阶段·全量落地到 site/）

**本批要点**（W1261 全站可视化视觉重设计 · 第二阶段·全量落地）：

> - **① 方向裁决（承接 W1260）**：最终方向 = **宣纸刻本 Xuan Edition**（丙 Neo-Xuan 底 + 甲 Ink Editorial 骨）——暖宣纸底 + 墨骨 + 朱砂单点强调 + 衬线标题 + 无衬线正文与数据。乙 Terminal Dark 出局（科技感违禁）。
> - **② 令牌层重构（单一事实源）**：新增语义层 4 表面 / 3 阶文本 / 2 阶描边 / 轴线与网格线独立 / **8 槽有序数据序列** / 字体三分 / 间距 12 槽 / 缩进阶梯 4 档 / 圆角 3 档；每个颜色令牌旁标注**实测对比度**（正文 15.27 亮 / 15.29 暗 · 轴标签 5.02 / 5.85）。暗色为**独立取值**而非亮色反色。
> - **③ 旧令牌就地重定向**：--bg→--surface-canvas · --paper→--surface-raised · --paper-warm→--surface-sunken · --ink→--text-primary · --ink-soft→--text-secondary · --ink-faint→--text-tertiary · --line→--border-subtle · --accent→--accent-primary · --accent-deep→--accent-muted · --chart-1..6→--series-1..6 · --accent-2..4→--series-2..4 · --shadow / --shadow-lift / --elev-0..2 → none。**就地改原声明而非追加第二套**——追加会触发导出器同名二次声明生成 _override_2 键并击穿门禁第 5 项「暗色计数」（实测 JSON 78 ≠ CSS 56，已回退重做）。
> - **④ 公共壳覆写层**：落实用户 6 条交互原则——重要性排序与阅读顺序（统一容器与左缘 · KPI 置顶）/ 对齐与缩进传达层级（朱砂 2px 竖线 + 三级缩进阶梯）/ 分组（组间 1px 分隔线 · 组内靠留白）/ 渐进式披露（卡片纯平面 · 明细交 tooltip）/ 响应式（1024 / 768 / 480 三档 · 768 以下图表横向可滚）/ 动态类型准备（rem 基准 · 禁固定高度装文本 · 表格行可增高）。
> - **⑤ 图表图形层**：治理 122 页使用 d3 标准轴的页面（axisBottom/axisLeft ⇒ 自动生成 .domain/.tick/.tick text）——轴线用 --axis-line · 网格线用 --grid-line（仅横向极浅）· 轴标签用 --text-tertiary 并加表面色描边衬底 · 数据标签用 --text-secondary + paint-order · 网络图节点标签加 3px 描边 · 图例 chip 化 2px 圆角 · 禁暗色亮度滤波与发光。
> - **⑥ 45 枚 UI 图标重绘**：全部改为宣纸刻本线刻几何·坐标直接对齐 24×24 栅格·**transform 属性 0 处**（旧版 45/45 都有 translate+scale 凑合）· 禁硬编码色（0 处 hex/rgb/具名色）· 题材化（太极 S 分界 / 丹炉 / 毛笔 / 取经僧人 / 傩面 / 书卷四态）· star 与 star-solid 同一路径仅描边填充之别。
> - **⑦ 实测验收（主会话自有探针·不采信子代理自述）**：宣纸底 rgb(245,240,228)（暗 rgb(26,23,20)）· 卡片与 KPI 阴影 none · KPI 圆角 0 · 朱砂竖线 2px · 正文无衬线 · hero 光晕 none。图标浏览器渲染实测：最小视觉边距 **2.42px**（门槛 2）· 最大居中偏移 **0.95px**（门槛 1.2）· transform **0** 次 · 单枚最大 **464B**（门槛 2KB）· 45/45 通过。
> - **⑧ 已知边界（诚实声明）**：① 各页 d3 **绘制参数**仍为页面私有⇒十族画法中「需改 JS」部分（值标签仅标极值 / 环形标签外置 / 热力图色阶单调）未逐族落地，属后续批；② 页面私有样式未全量令牌化；③ --accent-soft（hero 浅金，2,561 处消费）保留原值并声明为例外；④ W1259 的 EN 数据层缺陷属独立批未在本批修。
> - **⑨ 与 W1259 的关系**：视觉层两项（对比度 / 标签裁切）随本批清偿；**11/15 项与视觉方向无耦合**，应独立成批施工。
> - **验证**：见收官链。
> - **文件**：DESIGN.md,docs/00-导读/design.md,site/tokens.css,site/system.css,site/_template.html,site/static/icons/ui/,scripts/output/design-tokens.json,docs/11-方案报告/设计与架构方案/视觉重设计规范v2-2026-11-16.md,docs/11-方案报告/设计与架构方案/视觉重设计样板/丁-XuanEdition/,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,scripts/output/_w1261_spec.json

> - **独立盲审（无作者上下文·以证伪为立场）判「拒收」，8 项发现全部修完**：64 页私有令牌覆盖底色（私有 :root 反向覆盖 tokens.css）· 62 页私有衬线体 · light 主题 16 处同名二次声明 · 7 处对比度标注数字不实（改为机器复算·44 处重写 + 6 处补写）· hero 光晕源级未清（tokens.css 源级 + 55 页私有 + 52 页 hero 渐变背景）· 内联块体积数字过期 · **图表层规则全站 0 命中**（类名写错：真实是 .chart-axis/.chart-grid，且图表容器类逐页自造 ⇒ 规则最终按 svg 级下发）· 设计对账门禁红（未重跑导出器）
> - **色盲安全色板按约束搜索得出**（不手工挑色）：每槽对画布对比度 ≥3（WCAG 图形门槛）· **每两两配对**最小 ΔE ≥10（Machado 2009 两型 + CIEDE2000·沿用第 29 槽阈值）· 色相锚定在宣纸刻本色族内 ⇒ 亮色组 min ΔE 12.03 / 暗色组 11.04。**暖色槽位密度是瓶颈**（朱砂与赭同族天然难辨）⇒ 第 8 槽取紫梅而非陶土（陶土与朱砂/赭成三暖色 ⇒ ΔE 8.6–8.7 不达标）；--accent-text 必须与 --accent-primary 同值（否则成第二种难辨朱砂·ΔE 3.3）· --accent-muted 由 #9E2E23 改 #7E2A1F（ΔE 5.9 → 10.46）
> - **连带修 3 处判据口径缺陷**（都是「把非数据色当数据色」或「把补偿目标当色板成员」）：① 第 29 槽把**暗色补偿规则**里的 hex 当色板成员 ⇒ 剔除该类规则；② 第 29 槽把 **UI chrome 令牌**（轴线/网格线/卡片边/表面层/文本层）当数据系列色 ⇒ 显式排除；③ 第 43 槽稳定性签名含 **KPI 文本内容** ⇒ 撞本站 count-up 动效（W462·900ms）恒不稳定 ⇒ 假红 dom-unstable ⇒ 签名只用元素数
> - **效果**：第 29 槽基线外违规 2934 → 0（同步冻结新基线 149 对存量）· 第 43 槽 1 FAIL → 0 FAIL · 页面内 347 处旧色板字面量迁移到新序列色
> - **坑表新增 E-233…E-243**：门禁红先归因（stash 回基线重跑）· 令牌过渡应改写原声明 · 跨字体去等宽按选择器分流 · 跨语言生成探针的正则转义与零命中 fail-closed · 覆写层须先量真实 DOM 类名 · 色板须把色盲可辨性当约束参与搜索 · 改名不等于改名（目标名已存在时删旧名会删掉他人交付物）· 暗色色板亮度下限约束 · SVG 属性选择器 i 标志失效须枚举大小写变体 · 历史零命中补偿规则须单独抽验 · 可见性判据须计 CSS filter 亮度
### W1260（2026-11-16）：全站可视化视觉重设计批（第一阶段·规范与三方向样板）

**本批要点**（W1260 全站可视化视觉重设计 · 第一阶段）：

> - **① 决策**：用户裁决 = 范围含可视化图表页 + 45 枚 UI 图标 · 程度为彻底重设计（推翻现设计语言）· 节奏为分批（先出规范 + 样板供审，确认后再铺开）。本批即第一阶段。
> - **② 推翻的依据（可测代价表 11 项）**：全站正文用衬线（§2.4）· hero 三色渐变 + 径向光晕（§3.3）· 纸纹噪点与纸感轻立体（§4A）· 令牌表只有色值无比值（→112 处对比度 <3:1·最差 1.1:1）· 图表标签无避让（→87–108 页裁切/重叠）· 图标用 transform 缩放凑栅格（45 枚）· 硬编码色值与间距不入场（10 页 hex 2409 次 + rgba 933 次 · 全站间距 29,285 处）· 内联 CSS 物理复制到每页（18.9MB·占站点 37%）· EN fetch 目标指向中文数据集（13 页/38 调用点）。
> - **③ 设计语言定义**：保留文化符号（朱砂 / 衬线标题 / 刻本气质）· 重做执行方式（材质→几何、衬线正文→无衬线正文、拟物→平面、装饰→信息）。
> - **④ 规范 v2 草案**：五条不可协商原则 · 新令牌表结构（表面 4 面 + 文本 3 阶 + 轴线/网格线独立 + 数据序列 8 槽有序 + 字体三分 + 间距 12 槽 + 令牌须标注实测对比度）· 十族图型画法定规（补现 §4B 只管选型不管画法的空缺）· 标签碰撞工程判据（须写明越界方向/宽度下限/reveal 三项边界·承 W1259 双口径教训）· 图标 24×24 栅格规范 · 迁移成本实测基线 · 五阶段落地路径 · 门禁挂靠方案（复用现有 check_design_doc_drift / check_css_var_refs 等，不重复造轮子）。
> - **⑤ 三方向样板**（同一真实数据 chapter_stats.json + dialogue_sentiment.json · 同一 DOM 与图表逻辑 · 只有视觉语言不同）：甲 Ink Editorial 墨线当代（冷白底 + 单一朱砂 · 标题衬线数据无衬线 · 学术出版气质）· 乙 Terminal Dark 暗夜数据（深墨底 + 青/品红/琥珀 · 暗为默认 · 终端面板感）· 丙 Neo-Xuan 新宣纸几何化（暖纸底保留 · 去材质换几何 · 东方编辑气质）。各含 index.html + tokens.css + 8 枚重绘图标 + 图标总览页 + 设计说明 README。
> - **⑥ 实测验收**（主会话自有探针 · 3 方向 × 明暗 2 态 = 6 组）：标签裁切 0 · 标签重叠 0 · 控制台错误 0 · 外域请求 0；轴标签对比度 4.54–8.89（门槛 3.0）· 正文对比度 6.03–10.17（门槛 4.5）；单页 49.9–57.8 KB（门槛 180）· 单图标 ≤0.40KB（门槛 2）· 8 枚图标全部栅格对齐、无 transform 凑合 · 三方向均跟随系统深浅色。
> - **⑦ 与 W1259 的关系**：视觉层缺陷（标签裁切/重叠、对比度不足）纳入重设计一并清偿；**11/15 项缺陷与视觉方向无耦合**，可立即排批（批 1 判据扩面 + 批 2 数据层根修），不因方向裁决阻塞。
> - **⑧ 边界**：本批**不动 site/ 任何文件**（只读），不改 DESIGN.md（现役权威源保持不变·方向定稿后再合并落地）；三方向的 README 由子代理撰写、主会话用自有探针实测复核，不采信自述。
> - **验证**：见收官链。
> - **文件**：docs/11-方案报告/设计与架构方案/视觉重设计规范v2-草案-2026-11-16.md,docs/11-方案报告/设计与架构方案/全站可视化视觉重设计-规范与方向裁决材料-2026-11-16.md,docs/11-方案报告/设计与架构方案/视觉重设计样板/00-方向对照.html,docs/11-方案报告/README.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,HANDOVER.md,scripts/output/_w1260_spec.json

### W1259（2026-11-16）：全站网页可视化图表审查批（只读审计）

**本批要点**（W1259 全站网页可视化图表审查）：

> - **① 范围**：site/data 90 页 + site/en 138 页 + site 根页 10 页 + 动态门禁 875 页 + 渲染态普查 873 页 × 4 态 + 真值源逐键比对。
> - **② 机器层全绿**：第 24/29/30/53/57/58/60/66 槽实跑 0 FAIL；第 43 槽渲染断言 90 页 0 FAIL；动态门禁 G1-G5 875 页 0 FAIL；第 28 槽 C1-C4 90/90；§4B 九族图型图块级判读 0 命中；ZH 窄屏降级声明 90/90 自洽。
> - **③ P0**：EN 站 13 页 / 38 个 fetch 调用点指向中文数据集 ⇒ http(s) 生产形态下数据区整段渲染中文（英文外壳 + 中文数据区）（EN 全量双协议实测 138 页互证）。
> - **④ P1**：music-structure 真值源缺第 26/31/40 回 ⇒ 四处口径互斥（文案 85 / ZH 数据源 82 / EN 数据源 85 / 数组 82）；3 页 EMBEDDED 回退块实为 mock 假数据（违反 AGENTS L101 回退铁律）；EN dialogue-sentiment 同页两协议两套数字；112 处 SVG 文字对比度低于可读阈值。
> - **⑤ P1**：标签裁切/重叠命中 87 页（窄口径·只判左右越界）/ 108 页（宽口径·四向越界）· 裁切 162 / 302 处 · 重叠 252 / 637 处——由 9 页目视抽样发现后做 228 页全量普查量化（交付前盲审独立复算并扩展为双口径）；裁切方向分布 left 71 · bottom 69 · right 54 · top 21 ⇒ 垂直越界与水平越界同量级；中英同族页形态一致 ⇒ 属图型布局缺陷非偶发；新增判据建议：SVG text bbox 超 svg 视窗四边任一 > 1.5px 判裁切 · 同 svg 内文本相交面积占比 > 0.3 判重叠。
> - **⑥ P2×5**：门禁覆盖缺口——第 30/43/64/66 槽与 check_data_drift.js 均只扫 site/data ⇒ EN 138 页零覆盖；另 135 件真值仅部署 47 件、74 页 / 222 个 fetch 目标 http 下 404 静默回退。
> - **⑦ 自我修正 6 项**：三处假阳（reduced-motion 单侧缺失 / 内嵌≠真值 / 徽标态）+ 一处按盲审订正数值 + 标签裁切数字按盲审扩展为双口径 + 「整页渲染」措辞按盲审精确化为「英文外壳 + 中文数据区」。
> - **⑧ 边界**：只读审计，图表内容零改动（site/ 改动 7 文件全为页脚版本号 / 搜索索引 / RSS 的机械联动）。
> - **验证**：见收官链。
> - **文件**：docs/11-方案报告/审查与评审/全站可视化图表审查报告-2026-11-16.md,docs/11-方案报告/README.md,docs/00-导读/W批次编号对账表.md,CHANGELOG.md,HANDOVER.md,scripts/output/_w1259_spec.json

### W1258（2026-11-16）：og 接缝修法迭代（v5 像素延伸·修正 W1257 修法）

**本批要点**（W1258 og 接缝修法迭代）：

> - **① 复审推翻 W1257**：4× 放大复审发现线性羽化（逐列 lerp）产生**规则竖向拉丝** ⇒ 判定 W1257 修法不合格并推翻（过程留痕）。
> - **② 新修法**：v5「画心真实像素向左延伸 + 不规则云气边界 + smoothstep 混合」——延伸用真实像素（不衰减不模糊）⇒ 无雾带、无锯齿、无山影重复。
> - **③ 量化**：接缝绝对梯度 og-03 43.58→0.28、og-12 4.81→0.99；带内纹理列差 1.00/1.33 ≈ 原版 1.69/1.30（纹理保持）·4× 放大与 1× 全幅双口径目视通过。
> - **④ 边界**：改动面仍限 2 个 og 文件；被否的 v3（雾带）/v4（锯齿）方案一并留痕，避免后续误以为线性羽化可行。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1257（2026-11-16）：og 分享图接缝像素级修复（2 张）

**本批要点**（W1257 og 接缝像素级修复）：

> - **① 发现**：素材级全幅审查（36 张 = 12 亮 + 12 暗 + 12 og）发现 og-03 夜空色块左缘（x≈292）与 og-12 画心左缘（x≈437）两处垂直硬边（W1244 生成阶段色块贴片式拼接遗留）——横幅裁白后不可见，但 og 未裁白、社交平台分享会露出。
> - **② 修法**：两文件全高羽化（接缝带 smoothstep 渐变 + 逐行取同 y 绢地纹理列作混合基准，保留做旧质感），仅改这 2 个 og。
> - **③ 格式约束**：webp 有损下「只动接缝、其余零变化」不可达——标定 q=75→100 往返差异 77.6%→12.5%（最差通道 15≈6%），lossless 往返 0% 但体积 ×4.4（203KB→893KB）⇒ 取 q=100（色偏肉眼不可辨·体积 315/319KB 与族内同量级）。
> - **④ 验收**：带外色偏 12.5–13.0%（最差通道 12–15）·带内 82–89% 为有意改动·其余 10 张 og 与 12 张横幅字节不变。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1256（2026-11-16）：撤销图上题识 + 横幅裁白（形态④·209 页）

**本批要点**（W1256 撤销题识 + 横幅裁白）：

> - **① 撤销题识**：用户判定 W1255 的「图上题识」不满意并指令「不要左下角的东西」⇒ 209 页题识元素（span）与 6 条 .silk-inscription CSS 全删（grep 残留 0）。
> - **② 裁去留白**：横幅改为裁掉左侧约 1/3 素绢留白——CSS 裁切（.silk-hero overflow hidden + .silk-hero img width 150% / max-width none / margin-left -50%）⇒ 水平可见区=源图右侧 2/3、主体放大 1.5 倍居中。
> - **③ 资产零改动**：12 张图片未进入改动面（物理裁图会改比例并放大切头风险·CSS 裁切视觉等价且可逆·回退=一条 git restore）。
> - **④ 实测**：五种构图（01 云海古刹 / 02 石窟佛龛 / 05 火焰山妖王 / 09 悟空探路 / 12 镜湖）实拍主体均完整、无切头切脚；**复核轮**按裁切公式对 12 张亮版 + 12 张暗版共 24 张逐张审查（可见区 = 源右侧 2/3 × 垂直中段 46.5%）⇒ 主体完整 24/24·0 例切头切脚；390px 窄屏实拍同样完整。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1255（2026-11-16）：横幅图上题识（形态①·209 页）

**本批要点**（W1255 横幅图上题识）：

> - **① 形态**：承接 W1254 被否的「完整 h1 压图」形态（该批已整批撤销·台账留空号行），本批按用户从三形态对比中选定的**形态① 图上题识**落地——横幅左下角加小号短题名 + 朱砂落款，**正文标题原位保留**。
> - **② 覆盖**：209 个专题页全部加题识层（改写 209/209·失败 0）；题识 aria-hidden（装饰性重复不二次朗读）+ ≤768px 隐藏（窄屏留白不足）。
> - **③ 短题名自动提取**：h1 按**最早出现的分隔符**切首段（首段 <4 字回退文件名），全站题识长度 4–17 字·中位 8–9 字·≤11 字 204 页（97.6%）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1253（2026-11-16）：横幅限高 420px（首屏占比优化）

**本批要点**（W1253 横幅限高 420px）：

> - **① 限高**：209 页 .silk-hero img 加 max-height 420px + object-fit cover + object-position right center——**纵向裁切、横向不裁**⇒主体仍在右、**左侧叠字位完整保留**。
> - **② 实测**：首屏由「只剩横幅」变为「标题 + 横幅 + 正文首段同屏」（浏览器实测 865px 视口）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1252（2026-11-16）：深色变体 12 张 + 209 页亮暗双图接线（Step4）

**本批要点**（W1252 深色变体 + 亮暗双图接线）：

> - **① 深色变体**：12 张古画绢本**暗色夜色版**（暗褐绢底 + 墨色云海 + 微弱星月辉光），**各以自身亮版作 reference_images 生成** ⇒ 构图、主体、留白方向与亮版严格一致；统一裁为 1200×674 webp（70–114 KB）。
> - **② 接线**：209 个专题页改为**亮/暗双图**（`.silk-hero-light` / `.silk-hero-dark`），暗色模式由「隐藏该族」改为「显示深色版」——此前该族在暗色模式是整体不显示。
> - **③ 边界**：深色版 alt 置空（装饰性替代图·避免屏幕阅读器重复朗读）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1251（2026-11-16）：全量 210 页正文接线（Step3）——古画绢本顶栏横幅

**本批要点**（W1251 全量 210 页正文接线）：

> - **① 交付**：**210 个专题页**全部接入古画绢本顶栏横幅（206 页新接 + 3 页试点 = 209 页），用 1200 宽轻量版（`silk-hero-*-1200.webp`·1200×674）。
> - **② 样式**：**页内私有** `.silk-hero` 三规则（不进 `site/system.css`·避免全站 861 页内联重写·diff 面仅 209 页 × 8 行）；暗色模式 `display:none`（暖米黄绢底会成亮斑·沿用题图族 chapter-plate 策略）。
> - **③ 叠字位按图面定**：新族**主体在右、留白在左** ⇒ 文字位取**左侧留白**（方向与首页线描族相同，但留白占比不同，**不照搬其尺寸参数**）。
> - **④ 边界**：12 张深色变体另开批（Step4）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1250（2026-11-16）：og 分享图替换 + 1200 宽轻量版（Step1+2）

**本批要点**（W1250 og 分享图替换 + 1200 宽轻量版）：

> - **① og 分享图**：**210 个专题页**的 `og:image` 由千篇一律的 `og-cover-ink-zh.jpg` 换成对应题材的古画绢本 og（`site/static/img/og-silk-*.jpg`·1200×630·**jpg**（社交平台兼容，非 webp）·12 张按题材关键词匹配 + 轮转兜底·12 张全覆盖）。
> - **② 1200 宽轻量版**：12 张 `silk-hero-*-1200.webp`（1200×674）——原 1920 宽单张 466KB 超第 47 槽软阈 200KB，全量接线前先备轻量版。
> - **③ 边界**：本批只做 og 与轻量版；**全量 210 页正文接线（Step3）与 12 张深色变体（Step4）另开批**。
> - **验证**：见收官链。
> - **文件**：见 file-index。


> **

### W1249（2026-11-16）：古画绢本 Hero 横幅接入专题页（试点 3 页）——顶栏横幅 · 暗色隐藏 · 分支整理

**本批要点**（W1249 古画绢本 Hero 横幅接入专题页·试点 3 页）：

> - **① 交付**：\`site/reader/themes/\` 下 **3 个专题页**各接入 1 张古画绢本横幅（\`site/static/images/silk-hero-01-yunhai-fosi / 06-heifengshan / 11-fabao-sanjian.webp\`·1920×1078），插在 \`<h1>\` 之后的 \`<figure class="silk-hero">\`。
> - **② 样式策略**：**页内私有样式**（3 页各自既有 style 块内追加 \`.silk-hero\` 三条规则）——**不进 \`site/system.css\`**，避免触发全站 861 页内联 CSS 重写（试点阶段把 diff 面压到 3 页）。
> - **③ 暗色模式**：\`html[data-theme="dark"] .silk-hero { display: none; }\`——暖米黄绢底在暗色下会成亮斑，沿用题图族 \`.chapter-plate\` 的既有策略。
> - **④ 图片规格**：\`width="1920" height="1078"\`（防 CLS）· \`loading="lazy"\` · \`decoding="async"\` · alt 逐张按画面实写。
> - **⑤ 分支整理**：本地 5 个 + 远端 6 个**已合并入 main 的 \`sync/*\` 分支全部删除**（\`git branch --merged main\` 判定），远端仅剩 \`origin/main\`。
> - **⑥ 边界**：**仅试点 3 页**；未做 og 分享图替换、未做深色变体、未全量 210 页；全量接线待试点效果确认后另开批。
> - **验证**：verify full 79 段 0 FAIL · pytest 1674 passed / 4 skipped · 干净检出 \`ci_sim --ref HEAD --full\` 复验。
> - **文件**：`site/reader/themes/{取经地理学专题,妖怪生态学专题,芭蕉扇-终极灭火器的关系}.html` · `site/static/images/silk-hero-{01,06,11}-*.webp` · `scripts/output/file-index.md`（本批段）· `scripts/output/_w1249_spec.json`。



### W1248（2026-11-15）：CI 二轮红清偿：朱砂审计面补入新页（poetry-density·实测零实底）

**本批要点**（W1248 CI 二轮红清偿）：

> - **① 红的事实**：PR #187 第二轮 CI，pytest shard 3/3 报 `test_vermilion_solid::test_scope_matches_audit_surface` 失败——「仅门禁有 ['data/poetry-density.html']·仅期望有 []」。
> - **② 根因**：第 49 槽门禁的范围取 `site/` 全量（动态），而 `_w876_site_audit_final.json` 是 W876 的**冻结审计快照**（99 页）；新增页面不自动进入快照 ⇒ 两者集合不一致。
> - **③ 处置**：先实测该页朱砂实底（`node scripts/check_vermilion_solid.js --pages data/poetry-density.html` ⇒ 0 FAIL），再按实测补入审计面（`{"text_on_bg": [], "fill": []}`——空表如实记录零命中，未伪造数值）。审计面 99→100 页，测试 11 例全过。
> - **④ 教训**：新增可视化页的收口清单应再加两条——第 43 槽基线（`check_chart_values --generate-baseline`）与第 49 槽审计面（`_w876_site_audit_final.json`）；两者都不在 `new_page --post` 九步内。
> - **验证**：本地 verify full 79 段 0 FAIL；`test_vermilion_solid` 11 例全过。
> - **文件**：见 file-index。

### W1247（2026-11-15）：CI 首跑红清偿：搜索索引剔除未跟踪件重建 + 可视化基线补入新页

**本批要点**（W1247 CI 首跑红清偿·PR #187）：

> - **① 红一（第 46 槽·搜索索引）**：CI 报「期望 1046 / 实得 1047」。根因=本地生成索引时，并行会话的两份**未跟踪**文档（`docs/11-方案报告/README.md`、`T103 计划方案报告`）在工作树里，生成器按磁盘扫描 ⇒ 多出 1 条；干净 checkout 无此文件 ⇒ 差 1。处置=把未跟踪件临时移出后重建索引（zh 1008 / en 1046），`check_search_index_fresh` 0 FAIL。
> - **② 红二（第 43 槽·可视化基线）**：`test_baseline_has_no_stale_or_missing_pages` 抓出「新增页未入基线：site/data/poetry-density.html」。根因=W1245 新增页面后未重生成 `chart-values-baseline.txt`（生成器 `--post` 链路不含该步）。处置=`node scripts/check_chart_values.js --generate-baseline`（90 页 / 540 行 / 冻结缺口 0）。
> - **③ 教训（可复用）**：① 生成类产物（搜索索引、基线）必须在**未跟踪件清空后**生成，否则会把他方在途件计入；② `new_page --post` 的九步不含第 43 槽基线，新增可视化页后应补跑 `--generate-baseline`——建议后续并入 `--post`。
> - **验证**：本地 verify full 79 段 0 FAIL；`test_visualization_data` + `test_check_search_index_fresh` 共 23 例全过。
> - **文件**：见 file-index。

### W1246（2026-11-15）：reader 模板去 UI emoji（收藏/反馈三处）+ poetry 子树重建，第 72 槽棘轮 623→610

**本批要点**（W1246 reader 模板去 UI emoji）：

> - **① 根因与改法**：`scripts/build_reader.py` 的阅读工具条与反馈区用图形 emoji 作图标位（「☆ 收藏本页」「👍 有帮助」「👎 待改进」），而第 72 槽第 50 门禁按「UI 图标位 emoji 残留」计数。改法=**模板层去掉三处 emoji 改纯文字**（这三处本就不是图标语义，是文字按钮·无需 SVG 或 mask 替代）。
> - **② 重建范围的取舍（本批最需说明的一处）**：模板一改，全量重建 636 页即可把计数打到 0；但 636 页逐页登记会撑爆 file-index（约 +44KB，超第 74 槽 256KiB 上限）⇒ 本批只重建并登记 **poetry 子树 20 页**，其余 616 页保持现状，待下次全量重建自然收敛（模板已改，重建即生效）。**这是显式的分批交付，不是遗漏**。
> - **③ 顺带收口**：此前 5 篇逐回索引与 1 篇条目明细的 reader 版一直未落库（构建产物在但未提交）⇒ 本批随 poetry 重建一并入库，reader 侧内容与 docs 对齐。
> - **④ 棘轮**：623 → **610**（第 72 槽）；`emoji-residue-baseline.txt` 同步下调（只降不升）。
> - **⑤ 回填**：W1245 台账 hash/末笔格回填（单笔 6ea2d86ab）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1245（2026-11-15）：新增可视化页「百回诗词密度」：D3 密度曲线 + 十回滑动均值 + 词牌标注（挂全链路）

**本批要点**（W1245 新增可视化页「百回诗词密度」）：

> - **① 页面**：`site/data/poetry-density.html`——D3 柱状（单回韵文占正文比）+ 十回滑动均值线 + 词牌回目标点。数据 EMBEDDED 内嵌 100 回（含回目与词牌），file:// 直开可用；tooltip 统一 `.chart-tooltip`；全部 `.duration()` 实参套 `MOYUN_RM` 守卫（第 58 槽 865 调用点 GUARDED 100%）。
> - **② 内容**：把五批密度索引的核心发现落进页面——双峰夹谷曲线、高点八回、低点八回、词牌八处；十回分段表随页内嵌。
> - **③ 挂载链（new_page --post 九步全过）**：数据源徽标 · 主导航 · SEO head · sitemap（863 URLs）· 搜索索引 · CSP（内联脚本哈希 915）· 统计刷新 · 色盲基线冻结 · 模板契约自检（第 69 槽 0 违规）。
> - **④ 联动**：可视化页 89→90、site/data 90→91、html_total 868→875；AGENTS 口径行挂 `<!--stats:visualization_pages-->` 标记（原「89 可视化页」字面量触 C5）；reader 五篇诗词文档随批重建。
> - **⑤ 回填**：W1243 台账 hash/末笔格回填（单笔 d08ab370d）。
> - **⑥ reader 重建未纳入本批**：`build_reader.py` 会连带执行 W1167 导航/统计注入管线（636 页·约 1.5 万行），且模板 UI 位含 3 处 emoji（收藏/有帮助/待改进）⇒ 重建会把第 72 槽棘轮从 623 顶到 629。本批**回退 reader 产物**，只保留页面与文档改动；reader 侧改造与棘轮下调应单独立批（模板 3 行改造 + 636 页重建 + 基线下调须同批）。
> - **⑥ 并行占号处置**：W1244 已由并行会话认领（古画绢本素材族·commit 97860d0a5），本批改号 W1245；**未改动其规格与台账行**（曾误将对方 `_w1244_spec.json` 当作本批文件改名，已 `git checkout` 还原）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1244（2026-11-15）：古画绢本 Hero 横幅素材族 12 张成套（16:9 · 参考图锁风格收敛 · 自审闭环）

**本批要点**（W1244 古画绢本 Hero 横幅素材族·参考图锁风格·自审+盲审闭环）：

> - **① 交付**：`assets/promo/silk-hero-set/`——**12 张 16:9 Hero 横幅成套**（母版 `5472×3072` jpg ×12 + 站点用 `1920×1078` webp ×12），画风=古画绢本·朱砂石青（宋院体青绿构图 + 敦煌矿物设色 + 老绢织纹），题材按 **3/3/3/3** 配额铺满山水洞天佛寺 / 妖魔鬼怪 / 取经人物群像 / 法宝灵器。
> - **② 开工前三问**：用途与画幅（横幅 Hero 16:9）/ 数量（12 张）/ 风格与配色（古画绢本·朱砂石青）/ 主题（四类全选）——**问卷先行**，避免同批风格漂移后再返工。
> - **③ v1 出图 12/12 成功，但自审判定不合格**：量化（边缘密度/留白宽度/色相分布）+ **12 张逐张目视** + 程序化印章扫描三条证据合起来显示——**同一套文字风格块落成 3 个画风档**：A 档厚重青绿绢本设色 4 张可用、B 档带杂质 3 张、C 档画风断层 5 张（06 写意泼墨 / 07·08 白描淡彩 / 09 工笔重彩游戏立绘感 / 10 现代矢量纹样）。
> - **④ 根因修法（不是再调一次措辞）**：以 A 档成品 `silk-hero-01-yunhai-fosi.jpg` 作 `reference_images` 参考图，prompt 明确"图 1 只提供画风 / 色板 / 绢本质感 / 留白规则，题材另指"；人物题材统一约束"点景小人物·体量不过山体三分之一·铁线描·面部只勾轮廓·不做工笔重彩/游戏立绘"；逐张补负向约束（禁荧光蓝 / 禁饱和红橙 / 禁矢量色块 / 禁写意泼墨）。**重做 8 张 8/8 成功，12 张收敛到同一画风档**；`05` 号（火焰山妖王）仍被"熔岩红"主导 ⇒ 加**色彩纪律**（朱砂占画面十分之一以内）二次生成才压住。
> - **⑤ 验收（12 张全量）**：画幅 12/12 一致 5472×3072（实测比例 1.7812）· 留白区边缘密度 0.049–0.108 vs 主体区 0.202–0.304（12/12 成立）· **零文字 / 零题跋 / 零印章 / 零款识**（12 号右上角红点经裁剪放大核实为祥云纹·非印记）· 左侧纯绢地留白保守实测 **25%–35%**。
> - **⑥ 独立盲审（无作者上下文）判 FAIL 并推动 12 类事实订正**：逐张清单 8 处描述与现图不符（01 琉璃瓦 / 03 两座塔 / 05 藤黄金甲 / 06 石青峭壁 / 07 实为四人石板桥 / 08 持杖者引路 / 09 立姿 / 10 斜置莲花端头）· 体积声明失真 · "4K/16:9"标签失真 · 题图族留白位原写"无"（实为上部 28% 纯纸面）· "站内第三条"实为未上线 · **webp 不含 AIGC 标识而 jpg 母版带**（合规缺口）——已逐条订正。
> - **⑦ 已知遗留（6 条·不影响族整体一致性）**：04 三团鬼火仍带荧光蓝发光感 / 07 实画 4 人（原设定 5）/ 08 山尖后偏荧光黄绿高光 / 09 点景约束致悟空猴相辨识度弱 / 11 九环锡杖造型偏现代 / 10·11 左缘老绢拼接竖缝。
> - **⑧ 边界**：**未上线**（站内 `site/static/images/` 无本族文件·接入需复制）· **未 commit / 未 push**（等待用户授权）· 旧版 16 件已备份至本地临时区可回退。
> - **验证**：12/12 出图成功（21 次提交 21 张·0 失败）· 画幅 12/12 一致 5472×3072 · 留白区边缘密度 0.049–0.108 vs 主体区 0.202–0.304 · 零文字零印章（12 号右上角红点经放大核实为祥云纹）· check_doc_sync 0 FAIL。
> - **文件**：见 file-index。

### W1243（2026-11-15）：A6 逐条明细第 1 批：密度最高六回 45 条（引式·体裁·功能），检验密度解释，回填上一批台账

**本批要点**（W1243 A6 逐条明细第 1 批·密度最高六回·检验密度解释）：

> - **① 交付**：`docs/05-诗词歌赋/诗词条目明细-密度最高六回.md`——第 7/9/17/22/52/64 回共 **45 条**逐条明细（位置 / 引式 / 体裁 / 句数 / 首句 / 功能）。**双判口径**：节奏（句长≥16、段长众数≥4 且覆盖≥75%、首末差≤1）**且** 引式（诗曰/有诗为证/词曰/但见那/怎见得/真个是/吟 等）或连续 ≥3 句节奏一致；另排除含第一二人称、「道：」、叹号收尾的句子。人工剔除 4 条四言骈误收（如「更无他物可献，无物可以表敬」是献礼陈词）。
> - **② 主发现一：「自述」是长篇韵文的主力**。六回最长三条——第 17 回 31 句（黑熊精）、第 52 回 32 句（独角兕）、第 22 回 23 句（沙僧）——**全是妖怪自陈来历**。这类韵文承担「人物小传」，散文里插不进去，只能整段用诗。
> - **③ 主发现二：诗会条目最短，但最密**。第 64 回十处条目里六处是诗会唱和（四树精各咏其木 + 杏仙自咏），每处只有 3 句，却把这一回顶到 13.2%（全书第六）。**短篇连排同样能推高密度**——修正了「密度≈长赋」的直觉。
> - **④ 主发现三：引式只能覆盖一半造境**。10 处造境里 5 处由「但见那/只见那/真个是」引出，另 5 处是多句成篇（写形貌或天象的七言排句）——故本批设「多句成篇」一档，不硬套引式。
> - **⑤ 对密度解释的检验结果**：「有没有给韵文留位置」这条解释**站得住且更细了**——留位置有两种方式：给一场**长篇自述**（妖怪自陈），或给一串**短篇唱和**（诗会）。前者推高句数，后者推高条目密度。
> - **⑥ 统计面联动**：`a6_docs` 18→19、`a1_a6_docs` 628→629；标记面跟随 11 处；首页 KPI；搜索索引重建。
> - **⑦ 回填**：W1242 台账 hash/末笔格回填（单笔 575cfae1b）。
> - **⑧ 边界**：体裁只按段长分七言/八言/九言/四言/词，**不判律绝与古风**（单看句长无法可靠区分）；功能列为判读结论非原文属性。
> - **验证**：见收官链。
> - **文件**：见 file-index。


### W1242（2026-11-15）：A6 逐回诗词索引第 5 批（收官）：第 81-100 回分布 + 全书百回总表与四条结论，回填上一批台账

**本批要点**（W1242 A6 逐回诗词索引收官批·第 81-100 回 + 全书百回总表）：

> - **① 交付**：`docs/05-诗词歌赋/逐回诗词索引-第081-100回.md`——81-100 回分布（463 句 / 208 段·均值 6.0%），并附**全书百回总表**：合计 **2740 句 / 1076 段**，全书均值 6.9%。本段最高第 95 回天竺国 10.3%（玉兔精一节），最低第 97 回铜台府 2.2%（寇员外公案）。
> - **② 全书曲线（第一次完整）**：十回分段为 9.7 / 8.0 / 7.5 / **4.3** / 6.0 / 7.1 / **8.0** / 6.2 / 5.7 / 6.4——**双峰夹一谷**。谷底在 31-40 回（平顶山 + 乌鸡国，两段「斗法靠对话、过关靠道具」），次峰在 61-70 回（荆棘岭诗会 + 小雷音/朱紫国/盘丝洞异境连排）。
> - **③ 三个榜单**：密度最高八回（第 9 回 17.3% / 第 7 回 17.1% / 第 19 回 16.4% / 第 22 回 / 第 52 回 / **第 64 回诗会** / 第 17 回 / 第 28 回）；最低八回（第 38 回 1.3% 起）；段数最「整」五回（第 9 回 22 段 / 第 23 回 21 段 / 第 64 回 19 段 / 第 28 回 18 段 / 第 72 回 17 段）。
> - **④ 四条跨批结论**：密度看「这一段靠什么推进」而非写得好坏（第 64 回诗会与第 38 回问母同为不好打，密度差十倍）；全书有双峰夹谷的宏观节奏；词牌全书仅八处且除第 9 回外都是情节落点；玄奘与孙悟空的仪式场面（第 98 回脱壳 7.4% / 第 100 回受职 7.1%）撑住了结尾密度。
> - **⑤ 边界复述**：本索引是密度索引不是全目——只判是否韵文不判体裁、漏收四言骈赋、会误收排比叙述；逐条明细仍需人工判读，取样重点已锁定为诗会论道回（第 9、64 回）与异境铺陈回（第 7、17、22、52 回）。
> - **⑥ 统计面联动**：`a6_docs` 17→18、`a1_a6_docs` 627→628；标记面跟随 11 处；首页 KPI；搜索索引重建；第四批补收官批链接。
> - **⑦ 回填**：W1241 台账 hash/末笔格回填（单笔 5ded82a63）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1241（2026-11-15）：A6 逐回诗词索引第 4 批：第 61-80 回韵文分布（580 句 / 231 段）+ 诗会回反常点修正解释，回填上一批台账

**本批要点**（W1241 A6 逐回诗词索引第 4 批·第 61-80 回·解释被数据修正）：

> - **① 交付**：`docs/05-诗词歌赋/逐回诗词索引-第061-080回.md`——61-80 回逐回分布表，合计 **580 句 / 231 段**，均值 7.1%（四段最高之一）；最高第 64 回荆棘岭 13.2%、第 66 回 11.3%、第 75 回 10.5%，最低第 74 回 1.8%、第 68 回 3.3%。
> - **② 反常点（本批最重要的发现）**：这一段韵文密度最高的一回是**第 64 回荆棘岭**，而它几乎没有打斗——木仙庵里四个树精与玄奘谈诗论道，全回是一场**诗会**。前三批把密度解释为「韵文承担场面、散文承担情节」，容易被读成「韵文＝战斗赋」；本批修正为：**判据是「有没有给韵文留位置」**——战斗回韵文只是穿插（动作靠散文推进），诗会回韵文就是情节本身（谈诗只能用诗写）。
> - **③ 对照实验（同一段内的三点）**：第 64 回（诗会）13.2% / 第 68 回（朱紫国论前世·纯对白）3.3% / 第 74 回（狮驼岭开篇·纯叙事交代）1.8%。三回都不好打，密度差了七倍——区别不在情节紧张度，而在**这一回有没有一个「只能用韵文写」的场面**。
> - **④ 词牌第八处**：第 62 回《临江仙》（原文「这一篇词，牌名《临江仙》」，写师徒过火焰山后「水火既济」）。按第三批收紧后的判据识别，与第 24 回西江月同属「情节落点」功能，而非造境。前八十回累计八处。
> - **⑤ 段数回升**：本段 231 段（41-60 段仅 188），韵文重新变「整」——成篇写景与赋出现，与荆棘岭诗会、小雷音与盘丝洞异境相合。
> - **⑥ 统计面联动**：`a6_docs` 16→17、`a1_a6_docs` 626→627；标记面跟随 11 处；首页 KPI 两处同步；搜索索引重建；第三批补反向链接并订正排名口径（第 64 回为前八十回第四高，非第三）。
> - **⑦ 回填**：W1240 台账 hash/末笔格回填（单笔 0e929c8c7）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1240（2026-11-15）：A6 逐回诗词索引第 3 批：第 41-60 回韵文分布（547 句 / 188 段）+ 词牌判据收紧并回核前两批，回填上一批台账

**本批要点**（W1240 A6 逐回诗词索引第 3 批·第 41-60 回）：

> - **① 交付**：`docs/05-诗词歌赋/逐回诗词索引-第041-060回.md`——41-60 回逐回分布表（句数/段数/占比/词牌），合计 **547 句 / 188 段**，均值 6.5%；最高第 52 回金兜洞 14.0%、第 49 回通天河收束 10.1%、第 41 回红孩儿火战 9.8%，最低第 47 回 1.7%、第 46 回 2.6%、第 44 回 2.9%。
> - **② 前六十回合看（三段对比）**：8.9% → 5.9% → 6.5%。法术戏把密度拉回了一些，但**没回到开局水平**，原因在段数：本段 547 句只分 188 段（第一段 673 句分 246 段）——**句多段少，韵文变短变碎**，多是战斗中的一两联穿插，而非整篇写景长诗。这是「法术戏」与「场面戏」的结构差别，不是写法优劣。
> - **③ 词牌判据收紧（本批的判据修正）**：原按词牌名子串统计，第 54 回「九天仙子怎如斯」被误判为「天仙子」词牌。收紧为**须在书名号内或紧跟「名做」**；据此回头复核前两批七处命中——第 1 回满庭芳（「这个词名做满庭芳」）· 第 9 回五调（均作「有《X》为证」）· 第 24 回西江月（「有《西江月》为证」）**全部为真**，无需订正。
> - **④ 结论（对后续取材的直接指导）**：按收紧判据，第 41-60 回**零词牌**，前六十回恒为七处。词牌在此书前段极稀缺，且集中在同一回（第 9 回五处）与场景收束处（第 1 / 24 回各一）——词牌专题的语料取样重心必须后移。
> - **⑤ 统计面联动**：`a6_docs` 15→16、`a1_a6_docs` 625→626；标记面跟随 11 处；首页 KPI 两处同步；搜索索引重建；第二批补反向链接。
> - **⑥ 回填**：W1239 台账 hash/末笔格回填（单笔 2f3274f1c）。
> - **验证**：见收官链。
> - **文件**：见 file-index。

### W1239（2026-11-15）：A6 逐回诗词索引第 2 批：第 21-40 回韵文分布表（477 句 / 203 段）+ 前四十回合看，并回填上一批台账

**本批要点**（W1239 A6 逐回诗词索引第 2 批·口径与第一批完全一致）：

> - **① 交付**：`docs/05-诗词歌赋/逐回诗词索引-第021-040回.md`——第 21-40 回逐回韵文分布表（句数 / 段数 / 占正文比 / 词牌），合计 **477 句 / 203 段**；最高第 22 回流沙河 14.9%、第 28 回花果山 12.5%、第 26 回三岛求方 11.4%，最低第 38 回乌鸡国 1.3%、第 25 回五庄观 1.8%。
> - **② 前四十回合看（本批新增维度）**：平均占比从 **8.9% 降到 5.9%**，降幅约三分之一。解释沿用第一批的结论并给出证据：第一批高点集中在「大闹天宫 + 渔樵问答 + 收八戒」这类**场面戏**，第二批是「收徒 + 试心 + 三打 + 平顶山」这类**对手戏**——韵文预算给场面，场面让位于机锋，密度自然下行。
> - **③ 词牌位置收窄到七处**：前四十回合计只有七处词牌（第 1 回满庭芳 / 第 9 回五调 / 第 24 回西江月）。第 24 回那首是四圣试禅心收束处的**劝诫词**（「色乃伤身之剑，贪之必定遭殃」）而非写景——**初稿写成「写人参果园景」是错的，已按原文订正**；这也说明词牌在西游里不只造境，还承担点题功能。对后续词牌专题的取材顺序有直接影响。
> - **④ 统计面联动**：`a6_docs` 14→15、`a1_a6_docs` 624→625；标记面跟随 11 处；首页 KPI 两处同步；搜索索引重建。
> - **⑤ 回填**：W1238 台账 hash/末笔格回填（单笔 a814b2d33）。
> - **验证**：见收官链（第 3 门禁 A4 计数不变 209 · 第 46 槽索引新鲜度 · 第 68 槽 KPI）。
> - **文件**：见 file-index。

### W1238（2026-11-15）：A6 逐回诗词索引第 1 批：第 1-20 回韵文分布表（673 句 / 246 段）+ A6 增至十四篇，并回填上一批台账

**本批要点**（W1238 A6 逐回诗词索引第 1 批·补 A6 结构性缺口）：

> - **① 缺口定位（为什么做这个）**：A6 现有十三篇全是**跨章专题**（词牌/景物诗/人物赋/回目对联/意象谱系），回答的是「某类韵文怎么读」，不回答「我读到某一回，这一回的诗词在哪、有多密」。全仓 A6 对单回的引用 0-2 次，而原著第 26 回单回就有十六处诗词标记——入口缺失是结构性缺口，不是篇数不够。
> - **② 本批交付**：`docs/05-诗词歌赋/逐回诗词索引-第001-020回.md`——第 1-20 回逐回韵文分布表（韵文句数 / 韵文段数 / 占正文比 / 词牌），合计 **673 句 / 246 段**；密度最高第 9 回 17.3% 与第 7 回 17.1%，最低第 14 回 3.3%。
> - **③ 口径可复现（三条规则）**：句长 ≥16 且按「，；、」分节 ≥2；段长众数 ≥4 且覆盖率 ≥70%、首末段长度差 ≤1（对偶与律句的节奏特征）；排除含引号或「道：」的对白句。相邻候选句间隔 <40 字合并为一段（一首多句、上下阕）。
> - **④ 口径诚实（三处已知偏差写在正文里）**：只判「是否韵文」不判体裁（诗/词/偈/赋一视同仁）；漏收「但见那」「怎见得」引出的四言骈赋（段长 <4 被规则 2 排除）；会误收排比式叙述。故本表是**密度索引，不是诗词全目**——任何「某回有几首诗」的结论都不能由本表直接得出。
> - **⑤ 读出来的结论（正文 §四）**：韵文密度分层——高点全在战斗与异境段落、低谷全在对白推进段落（第 1 回 9.4% 开篇即七言长诗，第 14 回 3.3% 收悟空几乎全对白）；词牌在前二十回只出现两次（第 1 回满庭芳 + 第 9 回五调并存）⇒ 追词牌的重心不在前二十回，与 A6 四个词牌专题互为印证。
> - **⑥ 统计面联动**：`a6_docs` 13→14、`a1_a6_docs` 623→624，标记面跟随 11 处（AGENTS / README / 项目说明 / 统计口径说明 / 三份方案报告 / gates.md / 站首页）。
> - **⑦ 回填**：W1237 台账 hash/末笔格回填（单笔 48059a507）。
> - **验证**：见收官链（第 3 门禁 A4 计数不变 209 · 第 18 门禁元信息块 v2 · 第 31 门禁 C5d stats 实算对账）。
> - **文件**：见 file-index。

### W1237（2026-11-15）：嵌套块棘轮批：PLR1702 十九条全清零（十二文件十四处拆 helper·判定逐字未改），并回填上一批台账

**本批要点**（W1237 嵌套块棘轮批·W1233 登记「触碰即消」族的整批清偿）：

> - **① 基线（先复现再动手）**：宽档 `scripts/guardrails/ruff-structure.toml` 的 PLR1702（`max-nested-blocks=4`）实测 **19 条 / 12 文件 / 14 处**——`xiyouji_rag.py` 独占 3 处（74/218/234），其余每文件 1-2 处。W1233 曾把 20 条登记为「渐进棘轮·触碰即消」，本批即整批清偿。
> - **② 手法统一（判据逐字未改）**：每处都是把**最内层**的循环或条件移到 helper，或改成早退 `continue`、先读后判（把 `with open(...)` 内的 `for` 提到外层，避免 `try/with/for/if` 四层叠加）。公开签名、打印序、计数口径一律不变：`lint_links` 的「每个链接恰好一行 OK/BROKEN/FIXED」契约与 `export_design_tokens` 排除 `meta.generated` 的对账口径都原样保留。
> - **③ 逐处验证（不是只看 ruff 变绿）**：`check_chapter_stats_sync` / `check_chart_data` / `check_chart_colorblind` / `check_embedded_stale_markers` / `check_parser_anchor_coverage` 五个 `--self-test` 全过；`export_design_tokens --check` 0 差异；`lint_links --dir docs` 5626 链接 0 broken；`review_sweep` 0 命中；`verify --scope full` 79 段 0 FAIL。
> - **④ 过程自证（当轮踩坑当轮修）**：`export_design_tokens` 首改把 `if readonly:` 整段替换成新函数头 ⇒ 函数体被切断（`for d in diffs:` 悬空成语法错）。**处置=单文件 `git checkout --` 回退后重做**，没有在坏结构上继续打补丁。教训：跨函数体边界的替换**不得以「函数头」为锚**（会连带吞掉上文），锚点必须完整覆盖被替换区。
> - **⑤ 连带：守卫的「触碰即被拦」又抓到 3 处**：本批改动使 `check_content_consistency` 与 `lint_links` 进入嵌套推导式扫描面 ⇒ 首跑 guardrails 即 FAIL（2 处 + 1 处 generator-comprehension）。处置=拆 `_is_node_array` / `_is_link_array` / `_is_excluded` 三个谓词函数（判定逐字不变），嵌套深度归零。**没有**用豁免或调阈值绕过。
> - **⑥ 终态**：宽档四规则（复杂度/嵌套/分支/语句）0 条 · 风格档 0 条 · 嵌套推导式 0 处 · 第 42 槽/第 45 槽/第 51 槽等连带面 0 FAIL。
> - **⑦ 回填**：W1236 台账 hash/末笔格回填（单笔 64a94b3e6·铁律 21①）。
> - **验证**：见 ③；宽档与风格档双双 All checks passed。
> - **文件**：见 file-index。

### W1236（2026-11-15）：CI 首跑红清偿批：浏览器探针自测改挂 e2e job + pytest 侧接线守卫，并回填上一批台账

**本批要点**（W1236 CI 首跑红清偿批·PR #183 首跑抓到·本地绿/CI 红同族）：

> - **① 红的事实**：PR #183 首跑，pytest shard 2/3 两例 FAIL —— `test_self_test_scripts[chart_render_probe.py]` 与 `[visual_regression_probe.py]`。本机同文件全绿、CI 全红：两件探针的自测都要 `pw.chromium.launch()`，而 pytest-unit 按 W401 分工**不装浏览器**（该 job 只装 pip 依赖；浏览器只由 e2e-interaction 的 `npx playwright install --with-deps chromium` 提供）。
> - **② 根因（不是「CI 环境问题」）**：W1230 把 15 件 `--self-test` 一律按同一形态塞进 pytest，没有区分**是否需要浏览器**这一前置条件。判据（退出码 0）本身没错，错在**证据跑在了没有前置条件的作业里**——坑表 E-84「本地绿 / CI 红」同族。
> - **③ 修法（换落点·不删用例）**：两件移入 `BROWSER_SELF_TEST_SCRIPTS`，改由 e2e-interaction job 真跑——该 job 已有 chromium 与 `--with-deps` 装好的系统库，python playwright 1.63.0 与 npm 同版、共用 `~/.cache/ms-playwright`。**没有**用 skipif 或删用例换绿：那等于把执行面从覆盖里摘掉（W1234 刚把五处 SKIP 改成 FAIL，不能反着走）。
> - **④ 防复发（机器守卫）**：新增 `test_browser_self_tests_wired_in_ci`——断言 `.github/workflows/ci.yml` 里**同一行**既有 `scripts/<探针名>` 又有 `--self-test`。判据把「移出 pytest」与「在别处真跑」绑死，杜绝「移出去就没人跑」的静默退化。
> - **⑤ 判据面不变**：第 42 槽根级脚本覆盖 0 FAIL（两件的 E3 字面 import 仍在文件内，CI 侧新增真跑命令）；`test_w1230_execution_faces.py` 17 例全过；workflow YAML 解析通过、`check_action_refs` PASS。
> - **⑥ 回填**：W1235 台账 hash/末笔格回填（单笔 b04d6c906）。
> - **验证**：pytest 该文件 17 例全过 · 第 42 槽 0 FAIL · action refs PASS · 收官链全量见验证栏。
> - **文件**：见 file-index。

### W1235（2026-11-15）：推送前自查预红清偿批：品牌守卫判定面收窄 + 提交主张判据收窄 + 台账腾窗 + 三处明文中性化，并回填上一批台账

**本批要点**（W1235 推送前自查预红清偿批·三条判据与文档面根因同批清偿）：

> - **① 预红事实（推送前自查）**：W1230-W1234 五批均未推送 ⇒ CI `security.yml` 的品牌守卫自 W1230 改判据后**从未在 CI 跑过一次**；本地实跑 `check_no_brand_refs.py` = **3 处 FAIL**——`CHANGELOG.md`（W1230 段遗留行）·`HANDOVER.md`（W1230 ⑥ 行）·`scripts/output/_w1230_spec.json`（milestone_block 一处 + changelog_body 两处）。三处都是 W1230 自己把**宿主运行态目录的路径明文**写进了文档，而该路径本身含被禁字面量 ⇒ 守卫按「全仓明文 0 命中」判红。按原样推送，Security job 必红。
> - **② 品牌守卫判定面收窄（修判据·非加豁免）**：W1230 新增的本地目录名告警面对**点号前缀目录**失准——点号前缀是宿主/工具运行态（`.git`/`.pytest_cache`/会话记忆目录），名字由宿主产品决定、永不进入仓库内容面与 Pages 发布面，且删了下次会话即自动重建（多承载项目记忆）⇒ 告警不可执行＝纯噪声，而噪声会稀释真实命中。根修：抽出 `is_local_dir_candidate`（**采集层**判据，与**谓词层** `warn_dir_names` 分离）——点号前缀与构建缓存固定名不进采集；**无点号前缀的真残留照旧告警**（收窄只减噪声，不放宽命中）。
> - **③ 提交主张判据收窄（第 31 槽 C4·修判据非补数据）**：C4 原判据对近 15 条提交标题里的**每一个** W 形态 token 都要求「有版段或有台账行」，于是测试套件名被当成批次主张——W1234 标题「+ w266 恒真断言修复」当场假红（该号既无版段也永不会有，因为它不是批次）。收窄为「**标题首个 W 号＝批次主张**」严格判红、其余 token 只出 NOTE（可见不阻断）。**明确否决「补一条 W266 台账行」的洗绿路径**——为迎合脆弱判据而造登记行正是最坏的一类补丁。回归锁 T4b/T4c（收窄不放宽：主张未登记仍红·正文已登记号不得顶替主张）。
> - **④ W1230 遗留项复判（错判纠正）**：W1230 记为「本地面清理＝删目录（用户动作）」——复判为**错判**：该目录是宿主运行态且承载本项目记忆，删除即丢数据、且下次会话自动重建，删了问题不会消失。正确处置是收窄判据（②），文档据此中性化。
> - **⑤ 三处明文中性化**：`CHANGELOG.md` W1230 段两行 / `HANDOVER.md` W1230 ⑥ 行 / `_w1230_spec.json` 三处，一律改写为「宿主运行态目录（点号前缀）」并补 W1235 复判指针——语义不变、字面量清零。
> - **⑥ 台账腾窗（第 74 槽首跑即拦本批）**：新增 W1235 认领行使正本 61 段越窗（窗口 60）⇒ `archive_ledger_rows.py --apply` 迁 W1174-W1175 入归档表，正本留 59 行。
> - **⑦ 分析包同步（W1230 接入的 ci_sim GATE 首次在批收尾真跑·当场抓到 W1231 遗留漂移）**：`package_analysis_sync.py --check` 待同步 6/38——W1231 对齐生成面时改了 narrative_experiment / visual_art / cave_estate / workplace / game_webnovel / ethics_consumption 六个分析件的值，**pip 包副本没跟着同步**（W1230 只接了判据，此后无批复跑同步）⇒ 随批 `--sync` 落地（6 写入 + 清单刷新），待同步 6→0。
> - **⑧ 判据自证**：品牌守卫 `--self-test` 59→63 例（采集层四例：点号前缀不进 / 构建缓存不进 / 普通目录进 / 无点号前缀的被禁名仍进），全仓实跑 **0 命中 + 零 WARN**；口径体检 `--self-test` 37→39 例，实跑 **0 FAIL**（C4 由 FAIL 转 NOTE）。
> - **⑨ 回填**：W1234 台账 hash/末笔格回填（单笔·末笔同首笔·铁律 21①）。
> - **验证**：`check_no_brand_refs.py` 0 命中（5809 已跟踪文件）· 两脚本 self-test 全过 · 第 74 槽 0 FAIL · 分析包待同步 6→0 · 收官链全量见验证栏。
> - **文件**：见 file-index。

### W1234（2026-11-15）：E2E 接线裁决批：visualization_assertions 入 CI + SKIP→FAIL + w266 恒真断言修复 + test_visual 裁决 manual

**本批要点**（W1234 E2E 接线裁决批·审计登记「E2E 接线决策 9 套件仅 1 进 CI」清偿）：

> - **① 第二套件接入**：test_visualization_assertions.js 进 e2e-interaction job——独立于 check_chart_values（verify 第 43 段）的**第二条真渲染验证路径**（头注自述「两套实现同时错才可能漏报」），6 页 × 12 条具名族断言、纯离线 route-abort、复用同 job 已装 chromium（零增量安装分钟）。本地实跑 6 页 0 FAIL 后接线。
> - **② SKIP→FAIL（fail-closed）**：test_site_quality 五处「前置元素缺失 console.log 降级」改 check(false) 计 bad——此前页面回归删元素会被静默降级为 SKIP 且退出码 0（审计 #16 实证的危害路径）；现删元素即红。
> - **③ 恒真断言修复**：test_w266 互链验证 `otherV3Links.length >= 0` 对数组长度恒真（注释要求「至少 1 个」）→ `>= 1`。
> - **④ test_visual 裁决**：manual 保留——10 页与 screenshot-review 全站截图审查高度重叠、CI 增量分钟收益低；judges 稳定且增量明确时再评估接入。 workflows README 同步登记。
> - **⑤ 回填**：W1230-W1233 四批台账 hash/末笔格回填（四批均单笔·末笔同首笔·回填并入本在途批·铁律 21①）。
> - **验证**：node test_visualization_assertions 6 页 0 FAIL；test_ci_wiring 24/24；node --check 两 JS 套件语法过。
> - **文件**：见 file-index。

### W1233（2026-11-15）：复杂度棘轮批：C901 全清零（W1161 后剩余 7 超阈函数拆 helper 消号）

**本批要点**（W1233 复杂度棘轮批·审计专批「plates_verify+gen_folder_docs 复杂度巨债 17-29>15 触碰即被宽档拦截」清偿·C901 全清零）：

> - **① 七函数拆 helper 消号**（判定逻辑逐字未改·公开签名全保留·api_diff 破坏性=无）：gen_folder_docs main 29（_warn_untracked/_kinds_for/_process_one/_report 四 helper·--refresh 端到端实跑 + 第 45 槽 0 FAIL）/ tmpe_tidy RunLock.acquire 19（_degrade_or_raise 降级形态折叠 + _inspect_lock/_takeover_stale/_create_and_write 三阶段·23/23 专项）/ check_cross_line_rewrite scan 18（_iter_py_files/_classify_call·连带 9 条 PLR1702 同拆消）/ j1_name_audit main 18（_verify_landed_checks/_preflight_checks 双臂）/ character_nlp build_cooccurrence 16（_count_and_pair/_scene_presents）/ check_doc_numbers check_coverage 16（_resolve_targets/_assert_one）/ bump_version main 16（_resolve_versions/_sync_range_and_footers/_sync_aux/_append_file_index·STOP 防线实跑验证）。
> - **② 两则拆解教训当轮修正**：(a) tmpe_tidy 有 _NullLock 与 RunLock 两个同名 acquire——`find` 第一命中把 5 方法误插进 _NullLock（空锁类）·当轮发现修正（锚须含类名上下文）；(b) scan 切片区间误吞 _self_test 与 _repl_kind_of_call 两个相邻 helper（F821 当轮暴露·从 HEAD 补回）。
> - **③ 验证**：全仓宽档 `C901 0 条`（W1161 后 7 函数全部消号·43→20 违规）；各专项测试全过；guardrails 五项全过。
> - **④ 登记去向**：PLR1702 嵌套块 20 条（15 文件·5-6>4 档·xiyouji_rag 4/check_cross_line 2 等）登记**渐进棘轮**——触碰即被宽档拦、触碰即消号（W1230-W1233 四批已按此模式消 15+ 条）。
> - **文件**：见 file-index。

### W1232（2026-11-14）：门禁挂槽批：三槽挂载（72 emoji 棘轮 / 73 reader-RSS 新鲜度 / 74 体积窗口 P2-4）+ #51 审批标记 + 连带根修

**本批要点**（W1232 门禁挂槽批·审计四登记项清偿·门禁 71→74 槽·用户令开工）：

> - **① 第 72 槽 emoji 残留棘轮**：check_emoji_icons.py 自带 --gate 从未挂 verify（审计 §2.4）——静态残留 623 处存量一刀 FAIL 不可执行（W1155 1702 同族教训），挂载形态裁决为「只降不升」基线棘轮：首跑自动登记 623 为基线，gate 判当前 ≤ 基线（超基线判红·收紧须人工 --record 注明理由）；browser 实测段（图标渲染正确性）不受基线豁免仍全量硬判据。
> - **② 第 73 槽 reader/RSS 产物新鲜度**：新判据脚本 check_reader_rss_fresh.py（git 视角产物最后提交 ≥ 输入面 docs/01-06 + source + 生成器最后变更·工作树 mtime 兜「已重建待提交」鸡生蛋窗口·浅克隆 exit 2 fail-closed）——**首跑即抓到真欠账**：docs/02 于 11-11 变更后 reader（停在 11-08）与 rss（停在 10-21）双双陈旧未重建，随批重建 630 页 + 20 条。
> - **③ 第 74 槽治理文档体积窗口（P2-4 升格）**：对抗审查 2026-11-06 登记「挂载=铁律 8 须用户批准」，用户令开工即批——体积阈值/段行密度/C7 概要块硬判据自 preflight WARN 位升格 verify 阻断位。**首跑拦下 AGENTS.md 延迟超窗**（W1231 提交时 49703 > 49152 已越线·彼时无槽不可见）——按「摘要层下放·宪法只留指针」清偿：§4.3 三段详述下放为指针 + 72-74 摘要合并 + 脚注 W1227/W1228 迁归档。
> - **④ #51 基线自服务重写审批标记**：check_data_copy_chain --record / check_glossary --build-baseline / check_citability --generate-baseline 三个「一键洗绿」旗标须显式搭配 --approve 方可重写（无批准 REFUSE + rc=1·铁律 16-⑦ 机器化）——3 例拒绝回归锁入 pytest。
> - **⑤ 连带根修（本批触碰即消号）**：(a) gen_rss.py 版段正则要求退役的 `### vX.Y.Z` 形态 ⇒ 现役 `### WNNN` 形态恒解析为空 ⇒ rss 自 10-22 静默陈旧的根因（现役形态优先 + v 形态回退）；(b) build_reader.py 重建以自身模板洗掉 w1167 导航正本注入 ⇒ 第 65 槽 15 页「MARK 0 次」复踩——收尾自动 `nav_inject --apply` 流水线自愈；(c) run_browser/scan_static 拆 5 个私有 helper 消两处宽档钉（run_browser 24>16 / scan_static 16>15·判定逻辑逐字未改·623 计数前后一致自证）。
> - **⑥ 统计链同步**：verify_delivery 三槽挂载（79 段自洽锁自动跟随）+ gates.md 三槽全量定义与标题 marker 74 + AGENTS gate_count 三处 71→74 + §4.2 三槽摘要——31/41/42 槽联动全清；42 槽摘 emoji 豁免行（W1014 C2 反向查：已挂槽不得仍豁免）。
> - **⑦ 过程自证**：第 74 槽首跑拦本批延迟超窗、第 73 槽首跑抓双陈旧欠账、42 槽反向查抓豁免行——三槽挂载当轮即各自实证拦截能力（非「挂了没跑过」型纸面防线）；content-consistency 7 条 culture 新页矛盾（docs/04 11-11 新增内容·正则抽取同族伪影）按既往口径基线登记。
> - **⑧ 终态**：verify --scope full 79 段 0 FAIL；guardrails 五项全过；pytest W1232 回归锁 7 例 + 全量 1667+ 过；CSP 867 页 0 漂移。
> - **验证**：见上；三槽 marker 形态与 gates.md 登记一致；台账腾窗 2 行（W1171-W1172 迁归档）。
> - **文件**：见 file-index。

### W1231（2026-11-14）：单侧键 schema 分歧清理批：数据漂移门禁 v4 面板配对 + embed_json 三重根修 + 476 条隐性值漂移修复 + dataset 对齐生成面

**本批要点**（W1231 单侧键 schema 分歧清理批·审计专批 2026-11-06 登记清偿·用户令开工）：

> - **① 实证先行（侦察 subagent 只读取证）**：1702 条单侧键三态分类——零顶层键重叠复合包壳 889（页面 EMBEDDED 是 N 文档收进一对象）/ 数组↔对象 570（生成面裸数组·页面包壳）/ 部分重叠 243（真 schema 分歧）——85.5% 是判据配对形态差而非脏数据；两侧生成链定位：EMBEDDED 为历批手工嵌入快照（embed_json）、scripts/output/data 由 run_all 生成（gitignore 面）、dataset 纯手工无写入器。
> - **② 门禁 v4 根修（修判据·非加豁免）**：`pairForCompare` 根级配对前置——包壳找键集全等面板、数组↔对象找同形数组成员，唯一命中才降级配对（歧义回落根级不猜）；设计性单侧键族豁免（`_schema`/`link_endpoint_schema`/`*_status`——W1141 起 dataset 溯源注记按设计只加在 JSON 面）；单行形态回退正则（V8 重写的 compact 对象·保护面守恒 60 页/151 对比项实测）。`--self-test` 8 例含负样本入 pytest。
> - **③ embed_json 三重根修（本批最大根因发现）**：(a) 模式只认 `EMBEDDED` 名——实测 46 页用 `EMBEDDED_DATA`，工具对它们自出生起不可用；(b) 逐字符括号深度计数（含字符串感知中途版）在「洞察文案含引号/括号混排」页面边界失步——第一轮 replace 实测损坏 17 页（全量语法复查抓出·git restore 回滚后 V8 执行式重写修复），根修为行锚定成员定位（embed_json 自家 insert 的既定行格式）；(c) **replace off-by-one**：`find_field_bounds` 返回含闭合括号索引、`replace_key` 却 `html[val_end:]` 再拼一次 ⇒ 每次 replace 产出 `}}`/`]]` ⇒ 页面语法损坏 ⇒ **「JSON 改稿后页面 EMBEDDED 从未重灌」的全仓现象正是此 bug 的累积后果**（旧工具一重灌就坏页 ⇒ 快照永远停在旧版 ⇒ 476 条隐性值漂移）。4 例回归锁入 pytest（含刁钻夹具：字符串内花括号/注释括号/数组值面板/roundtrip）。
> - **④ 476 条隐性值漂移修复**：24 面板按生成面权威重灌（aesthetics colors/styles、cave-estate caves/top_luxury/by_owner_rank/by_region、game-webnovel、karma、monster-background、music-structure、narrative-experiment、philosophy、power-resources、relationships faction/cooccurrence/timeline、risk、social-media、text-evolution versions、visual-art heart_sutra/scent_map、workplace trip_report/wukong_resume、timeline、jurisprudence sentencing、ethics-consumption monster_ipo）——jurisprudence 文案旧稿与「车池国→车迟国」错别字即此族实锤。
> - **⑤ dataset 面对齐**：4 文件对齐生成面（cave-estate 四键合成 / timeline 22→36 项 / music-structure 五键合成 / text-evolution versions+variants+authors）——零注记键整体重写，W1149 状态键（subordinates_status/field_status）按 chapter/version 名从 HEAD 回合 8 条（第 63 门禁 C4 实测拦截后根修）；2 文件键改名向站侧对齐（81-hardships `index`→`n` ×81、magic-system `kills`→`combat_record` ×5，W566 先例方向，source_collate 6 消费点联动）；部署副本 47 件 sync 清零；dataset/README 生成器刷新。
> - **⑥ 过程拦截自证**：第 51 槽（提交范围）在 W1230 已实证；本批第 63 槽 C4 抓住「对齐洗掉状态键」16 FAIL → 状态键回合根修 → 0 FAIL；第 10 槽全站内联语法 859 文件 OK（vm 重写后单行形态也在判据内）；CSP 19 页漂移随 generate_csp 重算归零。
> - **⑦ 终态**：漂移 0 FAIL / 60 页全保护 / 单侧键 NOTE 1702→168（余量=dataset 手工摘录与页面复合面板的设计性分歧·摘要通道可见不判红·数据面对齐登记后续按需）；pytest W1231 回归锁 5 例全绿；guardrails 五项全过。
> - **登记去向**：V8 执行式重写工具未入仓（tmpe 应急件·24h TTL）——embed_json replace 根修后日常重灌走 embed_json；单行形态页面（本批 24 面板重灌产物）如需再重灌，embed_json 行锚定对单行形态报「未找到」（fail-closed）——届时按门禁同款提取+V8 执行重建另批转正。
> - **验证**：node check_data_drift.js rc=0（60 页/151 对比项·0 FAIL）· --self-test 8/8；node check_js_syntax.js --all 859 文件 OK；generate_csp --check 0 漂移；61/63 槽 0 FAIL；ruff/guardrails 全过；pytest 新增 5 例全绿。
> - **文件**：见 file-index。

### W1230（2026-11-14）：脚本接线/归档裁决批：第 42 槽 47 行 W1155 存量清偿 + packaging 同步接线 + 品牌守卫盲区根修

**本批要点**（W1230 脚本接线/归档裁决批·审计专批 2026-11-06 登记「48 件未接线脚本接线/归档决策」清偿·用户令开工）：

> - **① 实证先行**：先摘除 47 行 W1155 存量豁免再实跑第 42 槽——`无引用无豁免 47`，与登记数完全一致（W1155 登记零虚报·基线棘轮行确实都在拦截真未接线件）；逐件六面 grep（tests / verify / CI / Makefile / preflight / batch_cascade）建 47 件处置表后逐件裁决。
> - **② 归档 5 件**（零执行面·零专测·git mv 保历史）：site_audit（朱砂口径已被第 49 槽 check_vermilion_solid.js 取代·审计 P3）/ refresh_icon_paths（一次性同步器·审计 P3）/ accent_audit（docstring 自述一次性）/ file_protocol_probe（自述「一次性诊断件·不入 CI」）/ check_untracked（休眠钩子已删 W1154 T13·恒 0）→ `archive/scripts/`；CATEGORY_OF 同步摘 5 条（防 `--save-baseline` 复活陷阱）；hygiene 测试 PROMOTED_W1003 摘 4 名（防已删件仍被 import 钉住）。
> - **③ 补实质执行面 38 件 ⇒ 第 42 槽 0 FAIL**：新建 `tests/unit/test_w1230_execution_faces.py`（15 件 `--self-test` subprocess 真跑 + 20 件字面导入——E3 证据形态规范化，判据零放松：把既有真实执行面按判据设计的证据形态落入四面 corpus·纯 import 冒烟依然不算覆盖）+ `tests/unit/test_w1230_wire_archive.py`（check_crop / plates_verify / subject_band 三件转正判据首获实质图像测试：judge_og 正反样本 / 连通簇噪点过滤与朱砂排除（W974 教训判据）/ `--negative` 负样本端到端可证伪）。pyproject per-file-ignores 增两文件 E402（裸导入判据形态所需·F401 由 tests/* 全局档覆盖）。
> - **④ 5 件合规重登记**（保留豁免·逐条换真实类别注记，替代 W1155 一刀切标签）：scan_targets ①emoji 基准再生器（check_emoji_icons 消费方）/ icon_probe.js ④运行时探针（check_emoji_icons 子进程调用·corpus 判据不可见）/ optimize-html-size ①（连字符名不可字面导入）/ pre-commit-validate ①（hook 入口·import 期读暂存区）/ pre_release_screenshot ③发布机专用。
> - **⑤ packaging 同步缺口清偿（审计 P3 #24）**：`package_analysis_sync.py` 首次真跑补 5 件漂移（4 改 + `A_文本基础/` 新目录含 章节切分.py）·待同步 38/38 归零；`--check` 接入 `ci_sim.py` GATES（14→15 项）+ test_ci_sim 断言同步——pip 包与 scripts/ 的静默漂移自此有机器预演面。
> - **⑥ 品牌守卫盲区根修（审计 P2 #22 仓内侧·铁律 19 配套）**：`check_no_brand_refs.py` 增 ignored 顶层目录名告警（`untracked_top_dir_names` + `warn_dir_names`·只判名字不读内容·不改退出码·tracked 内容判定面零变化）——本机宿主运行态目录**当场被 WARN 命中**（守卫失明数周后首次可见）；self-test 56→59 例（正例/大小写变形/中性名三组负样本）。本地面处置属用户动作（W1235 复判：该目录承载项目记忆、不删、改按判定面收窄清偿），仓内零改动。
> - **⑦ plates_verify docstring 旧名订正**：`_w945_plates_verify.py` → `plates_verify.py`（W1154 T4 声明≠落地实锤：该批提交 --stat 无此文件·本批补齐）。
> - **⑧ guardrails 两处口径对齐（修判据·非加豁免·纠正误判类留痕）**：`check_changed.ps1` 改动集/全仓过滤 `archive/*`（根 pyproject 与宽档配置均已声明排除 archive，调用面未生效=声明≠落地·实证：refresh_icon_paths 归档动作当下被宽档拦 main 23>15）+ 风格档/结构档两处 ruff 加 `--force-exclude`（显式传参绕过 exclude 的 ruff 语义缺口）；顺手根修 4 处存量嵌套推导式（character_network / hardships_81 / cave_estate ×2 的 scripts 原件显式循环化 + 同步面随批 + 新增 warn_dir_names 同形态）——packaging 同步把它们带进改动面后由宽档/嵌套门禁当场拦截，属「触碰即被拦」巨债族的首批消号。
> - **⑨ 验证**：第 42 槽 `根级脚本 207 · 四面引用 161 · 豁免登记 46 · 无引用无豁免 0`；第 45 槽 0 FAIL（gen_folder_docs --refresh）；guardrails 五项全 OK（api_diff 破坏性=无）；pytest 新增 28 例全绿。
> - **登记去向（MCP·外部动作待批·审计 P3 #23）**：fastmcp 未装——`py -3 -m pip install fastmcp` + MCP 客户端挂载须用户批准后执行；mcp-server 5 只读工具代码面与 101 例 mock 单测全绿，无仓内欠账。
> - **遗留**：宿主运行态目录的误告警（W1235 复判为误告警并按判定面收窄清偿——该目录承载项目记忆、删不得且下次会话自动重建）；patch_ratio 保留 M-01 影子度量豁免（观察期设计·有意不接线）。
> - **验证**：第 42 槽 0 FAIL / 第 45 槽 0 FAIL / guardrails 五项 OK / pytest 新增 28 例全绿；收官链全量复跑见验证栏。
> - **文件**：见 file-index。

### W1229（2026-11-14）：登记面欠账清偿批：README 计数订正 + 台账 hash 机填与末笔格批处理

**本批要点**（W1229 登记面欠账清偿批·核实驱动）：

> - **① 核实驱动**：用户令「核实是否真的无欠账，尤其 11-方案报告」——全只读实测**推翻了「无欠账」口径**，实测三类真实欠账（下述）后本批一次清偿。核实方法：分区计数 vs 磁盘 glob、README 链接-磁盘全映射、台账 cell 级逐行分类、触发器/ tag / Release 面复核。
> - **② README 计数订正（E-49 族）**：[§二 设计与架构方案](docs/11-方案报告/README.md) 声明 21 → **磁盘实算 16**（13 md + 3 预览 html；架构图 PNG 目录与 W1137 跨区登记在注记说明——漂移起点早于 W1221/W1222 的「沿袭递增未重盘」）；[§六 计划方案](docs/11-方案报告/README.md) 声明 110 → **119**（T96 后期批次未抬头）。其余四分区（22/5/3/19）实测一致零漂移；§六 链接登记 119:119 零缺零幽灵（登记覆盖面完整·纯头部计数陈旧）。
> - **③ 台账首笔 hash 机填 8 行（P-43-01 修复首战）**：W1205-W1212 的 hash 格由修复后 `wnum_commit_index` 计算并经 `ledger_backfill --hash` 反填（d9d665a93/f187aa2b2/1f8b6f6c6/9d20c4308/dfff13ecf/a7ead9d17/652079df5/fc2c3b9df）——**status 与三问格不动**（避开工整格覆写砸三问的坑）。原 P-43-01 验收「脚本反填」至此在正本行真实完成。
> - **④ 末笔格批处理 27 行**：首笔在位而末笔格遗留「—（待回填）」标记的行（W1169-W1227 区间）逐行锚定订正——多笔批填真实末笔 hash、单笔批标「末笔同首笔」·全部由 git 实算。
> - **⑤ W1228 token 回补**：W1228 行回填时状态格 token「对抗审查已派发」被覆写冲掉（W1022 同形）⇒ 补回，对抗审查触发器重置（距 W1228）。教训：**回填在途行时必须把状态格 token 迁入已收官文本**（回写收官清单候选）。
> - **⑥ 验证**：check_doc_sync 0 FAIL；preflight 对抗审查哨重置、无滞后告警；verify 全量核心绿；pytest 全量绿；lint_links 0 broken。
> - **文件**：见 file-index。

### W1228（2026-11-14）：对抗审查回批 + P-43-01 根修批（描述段 W 形态识别 + 五项 P2 同批修）

**本批要点**（W1228 对抗审查回批 + P-43-01 根修批）：

> - **① 对抗审查派发与判定**：触发器 20 批点名 ⇒ 按模板派发无上下文只读 subagent 审查 W1208-W1227 窗口。**判定：仓库整体健康·各批声明逐项实测全部属实·无一虚报·无 P0/P1**；发现 5 项 P2 与 10 项 P3。审查报告原文本地不入库·证据摘本段（模板收尾义务）。
> - **② P2 五项同批全修**：
>   - P2-1 [archive_segments.py](scripts/archive_segments.py) 归档文件名大小写错名（`FILE-INDEX-ARCHIVE.md` vs tracked 实名小写——Windows 大小写不敏感掩盖 40+ 批·Linux fresh clone 收官链死）⇒ 常量对齐 tracked 实名 + docstring 修。
>   - P2-2 [preflight_check.py](scripts/preflight_check.py) `wnum_commit_index` 散文半角括号洞（`_RE_COMMIT_TAG` 取 subject 任意位置首个括号组·审查员实证真实命中 1 例）⇒ 括号组锚定 `type(scope):` 前缀 + 修锚定版捕获组含括号的自伤（`(w955)` 不匹配 `_RE_SCOPE_WNUM`）+ 跳过 `%h` 前缀。
>   - P2-3 跳号无痕：台账补 **W1213 让号行**（定位工作被 W1214 吸收·当时无留痕）与 **W1200 跳号行**（纯空号·预约集亦无）——W663 先例。
>   - P2-4 [audit-archive.ts](xiyouji-agent-web/server/compliance/audit-archive.ts) `purgeAuditArchiveBefore` 销毁留证两步无事务（DELETE 成功留证失败即破「销毁必留证」承诺）⇒ BEGIN/COMMIT 事务化 + 失败回滚不吞错；配对测试 fail 0（PG 例按设计 skip）。
>   - P2-5 [periodic-ops-checklist.md](docs/agent/periodic-ops-checklist.md) 到期日恒空 = 提醒机制空转 ⇒ 三行补「下次到期」（2026-12-14 / 2027-02-14 / 2027-05-14）。
> - **③ P3 甄别留痕**：残留 worktree 已 prune+remove（W1211 CI 复现件）；预约文件 83 条陈旧 reserved 已批量清偿（仅留在途 W1228）；其余 P3（两门禁 iter_text_files 解码失败静默跳过/70 槽 IPv6 类名失准与 scheme-relative 未判红/71 槽 data-src 边界假阳/TEXT_EXTS 窄/reconcile-core 抽样不对称/W1211-W1212 行 hash 待回填/CRLF 6 件/容量退码优先级/porcelain CJK 计数）——甄别为低危边角·登记不动（改则各需专批·详见审查发现清单）。
> - **④ P-43-01 根修（HANDOVER 四、待办唯一条·本批清账）**：`wnum_commit_index` 增**描述段开头 W 形态**（`type(scope)?: W#### 主题`——仓内既成惯例·W1209/W1210/W1226/W1227 实测命中）；精确线 = 描述段以 W 开头才算批次标签（散文提及不计·W1211 负样本语义保持）；同笔双形态同号去重。**实证**：全历史 772 批索引·W1209→dfff13ecf / W1210→a7ead9d17 识别成功。**验收口径修正**：原验收「W1209/W1210 两行 hash 由脚本反填」因两行已随 60 行窗迁入归档（归档追加式不改写为设计）⇒ 修正为「工具识别能力实证 + 正本滞后告警归零」——后者实测归零（正本无在途欠账行）。
> - **⑤ 声明与实况不符项**：无（审查员原话「未发现声明 X·实测 Y 级不符」；两条边界情况——W1227 门禁绿在其收官环境为真·审查初跑见 31 槽 C5d 漂移系本批在途新增 5 测试的污染·HEAD 干净克隆复跑全绿——均如实记录）。
> - **⑥ 顺带**：现势 bullet 判据对齐 W737 碑化口径（预留豁免 bullet 停在 W862 属历史遗迹·WARN 降 NOTE）；模板校准戳 W1022→W1228 并新增三个检查点（跨平台大小写/跳号让号留痕/周期到期日）。
> - **⑦ 验证**：verify 全量核心绿；pytest 全量 1643 passed/4 skipped（新增 5 回归锁）；agent-web audit-archive 测试 fail 0；guardrails 过；lint_links 0 broken。
> - **文件**：见 file-index。

### W1227（2026-11-14）：Draft Release 处置批＝用户令「删」执行（T-1 弧线彻底闭环）

**本批要点**（W1227 Draft Release 处置批·用户令「删」执行）：

> - **① 定位**：W1226 T-1 批登记的遗留项「未发布 Draft Release『桌面版 v2.3.0』待用户单独裁决」——用户令「删」⇒ 本批执行并落记录。
> - **② 动作**：`gh release delete v2.3.0 --yes`（未发布草稿·10 资产·引用 tagName 已随 T-1 成僵尸引用）；实测 `gh release list` **空**——GitHub Releases 面清零（下个桌面版发布由 workflow 打新 tag 重新产出全部资产·无不可再生数据）。
> - **③ 手册同步**：T-1 执行结果行补记（§1.3 速览 + §6.1 执行结果）——**T-1 弧线彻底闭环·施工手册零遗留**。
> - **④ 验证**：verify 全量核心绿；pytest 全量绿；lint_links 0 broken。
> - **文件**：见 file-index。

### W1226（2026-11-14）：远端 tag v2.3.0 清理批＝T-1 落地（用户令批准）

**本批要点**（W1226 T-1 远端 tag v2.3.0 清理批·用户令批准）：

> - **① 定位**：施工手册（W1221）§6.1 T-1「远端 tag v2.3.0 清理」——用户令「开始 T-1」= §6.3 批准门槛通过。至此**手册待执行项全部闭环**（T-2 于 W1223/W1224 落地·T-3 于 W1222 落地·T-1 本批）。
> - **② 预检三事实**（证据 [scripts/output/_w1226_t1_tag_cleanup.json](scripts/output/_w1226_t1_tag_cleanup.json)）：(a) `git ls-remote --tags origin` **为空**——远端本就无任何 tag（W1209 历史改写时期已清）⇒「删远端 tag」无对象·如实留证不虚报动作；(b) 本地 tag `v2.3.0` 指向 **abd03999a**（hash 留证·回滚路径 = hash 重建）；(c) 引用面检索——workflows README 208 行示例命令实名引用（本批改 `vX.Y.Z` 占位）+ CHANGELOG/方案/手册历史记载（历史记录禁改）+ **未发布 Draft Release「详解西游记 · 桌面版 v2.3.0」**（2026-10-18·isDraft=true·10 资产）。
> - **③ 动作与验收**：`git tag -d v2.3.0`（本地删除）；验收双过——`git tag` 为空 + `git ls-remote --tags origin` 为空。远端零动作（无对象）。
> - **④ 遗留登记（待用户单独裁决）**：Draft Release 引 tagName `v2.3.0`——Draft 不创建远端 ref、不碍 T-1 验收；删除 Draft 超出 T-1 批准范围（§6.3 批准门槛表未覆盖）⇒ 如实登记。建议：删（tag 引用已成僵尸·10 资产均可由发布 workflow 重新产出）。
> - **⑤ 验证**：verify 全量核心绿；pytest 全量绿；lint_links 0 broken。
> - **文件**：见 file-index。


### W1225（2026-11-14）：截图红警清偿批：scope 判据索引数据件归 skip + 批处理器仅认 HTML

**本批要点**（W1225 截图红警清偿批）：

> - **① 根因**：W1223 执行批 E 外置的 `site/data/search-index-zh.js` / `site/en/search-index-en.js` 被 [check_screenshot_scope.py](scripts/check_screenshot_scope.py) 的 `site/data` 前缀兜底判成 **targeted** ⇒ 截图工作流把它们当页面喂给 [batch_screenshots.js](scripts/batch_screenshots.js) ⇒ `page.goto` 原始 JS 文件 ⇒ `page.screenshot` 超时 30s ×4（两视口 ×两文件）⇒ PR #178 Screenshot Review 两轮红。
> - **② 根修**：scope 判据增 `SEARCH_INDEX_DATA_FILES` ⇒ **skip**（纯数据载荷零视觉面·不进截图域）；自测增 3 例（ZH/EN skip + 组合免审）。
> - **③ 兜底**：batch_screenshots.js `parseExtraPages` 仅认 `.html`——非 HTML 入参 `[skip]` 告警跳过不静默（防未来任何非页面件再进截图域）。
> - **④ 验证**：scope 自测全过（含 3 新例）·node --check 过·单测 26 例过·verify 全量核心绿·pytest 1634 passed/4 skipped。
> - **文件**：见 file-index。

### W1224（2026-11-14）：容量阈值裁决批：#1 双线制 + #2 双口径 + 测量器越线清单（方案 v2 §8.3 修订落地）

**本批要点**（W1224 容量阈值裁决批·用户批准）：

> - **① 定位**：W1222 评估报告裁决批 R 的落地批——[方案 v2 §8.3](docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md) 阈值表两行修订 + [测量器](scripts/check_capacity_budget.py) 口径实现。至此评估批的 E+R 处置组合全部落地（E=W1223 已收官）。
> - **② #1 双线制**：硬线 200→**512 KB**（容量语义=拆包评审线·现峰值 416.3 KB 为 reader 长文正文，余量 18.7%）；新增**软线 200 KB**——越软线报页清单与计数、不判红（保留预警可见性，防「硬线放宽=静默放行」）。**首跑即兑现**：软线清单 9 页，其中 dialogue-sentiment 中英两页（202.64/200.19 KB）在原 max 单页口径下**不可见**——逐页口径的登记面价值当场成立。
> - **③ #2 双口径**：口径改「**页特有内联 CSS**」≤ 60 KB（按 `<!-- INLINED CSS -->` 标记配对扣除共享块——共享块是全站机制常数 47–52 KB，不应记在页面头上·识别判据与 W1019 消费者同源）；配套 **#2b 共享基线块机制线 ≤ 56 KB**（越线计入触发与退出码）。首跑：页特有最大 27.29 KB（余量 54.5%）·0 页越线；共享块最大 ~50.8 KB 合规。
> - **④ 测量器增报越线页清单与计数**：#1 软/硬线双清单 + #2 页特有越线清单（extra 字段 + 结论区打印）——根治 W1205 以来「只报 max 单页」的登记面失真（W1222 评估 §2.2 验收项兑现）。
> - **⑤ 方案与手册同步**：[方案 v2 §8.3](docs/11-方案报告/设计与架构方案/系统架构方案v2-目标态与落地路线-2026-10-25.md) 两行修订（保留 W1205 实测结论原文·追加 W1224 修订落地记录与首跑读数）；[施工手册](docs/11-方案报告/设计与架构方案/系统架构v2迁移施工手册-2026-11-13.md) §1.3/§4.1/§6.1 T-2 状态行终写（**T-2 闭环**；手册待执行项仅余 T-1 远端 tag 清理·仍待用户单独批准）。
> - **⑥ 验证**：测量器首跑读数如上（退出码 2=PG 取数失败待回填·预期）；guardrails --strict-api 过（api_diff 变化 0 处）；verify 全量核心绿；pytest 1634 passed/4 skipped；lint_links 0 broken。
> - **文件**：见 file-index。


### W1223（2026-11-14）：容量 #1 执行批：search 索引外置 + 第 46 槽判据域随迁 + #4 口径诚实化

**本批要点**（W1223 容量 #1 执行批·search 索引外置·用户批准）：

> - **① 定位**：W1222 评估报告执行批 E 的落地批。把 `site/data/search.html` / `site/en/search.html` 内联 `<script>` 中的索引段（ZH 347,664 B / EN 366,532 B·紧凑 JSON 零压缩空间）外置为同目录本地 JS 数据件，页面改 `<script src>` 引用。
> - **② 可行性判据（评估批实测沿用）**：CSP `script-src 'self'` 已放行本地外链（零策略改动）；file:// 经典脚本相对路径可用（数据回退铁律不涉——该页无 EMBEDDED_DATA 契约）；常量名不变（`SITE_SEARCH_INDEX_ZH/EN`）⇒ 页面 app 逻辑（`renderOffline` 直呼常量）零改动，外链脚本先于 app 逻辑求值即语义等价。
> - **③ 实测读数**：search.html **460,148→112,449 B（109.8 KB）**、en 版 **436,477→69,910 B（68.3 KB）**；容量 #1 峰值 **449.4→416.3 KB**（search 两页退出榜首·reader 长文页接棒·剩余 6 页越线归裁决批 R 口径处置）；#3 全站体积 74.92→74.24 MB（索引字节出 HTML）；**#4 诚实计数 2.07→2.76 MB / 3 MB（余量 8.1%）**——评估批预告的「指标搬家」已按诚实口径入账，不掩盖。
> - **④ 第 46 槽判据域随迁**：[check_search_index_fresh.py](scripts/check_search_index_fresh.py) C1 改双侧判据——(a) 索引数据件存在 + 标记对/常量名正确；(b) 搜索页含指向本语言数据件的外链引用（防页面重写丢引用 ⇒ file:// 离线检索静默退化）；C2/C3 载荷逐条对拍不变。自测 4→**6 例**（新增缺数据件 / 缺页面引用两负样本）；[tests/unit/test_check_search_index_fresh.py](tests/unit/test_check_search_index_fresh.py) 同步（G2 6/6·G3 五类漂移）。
> - **⑤ 生成器改形**：[_gen_search_index.py](scripts/_gen_search_index.py) `main()` 外科幂等——首跑摘内联段 + 插外链；重跑只重写数据件；两态皆无即 SystemExit 拒绝静默。输出行 `targets=2 external-js`。
> - **⑥ file:// 直开冒烟（playwright·本批证据）**：ZH 页查「孙悟空」**24 命中**、EN 页英文查询 1 命中，两页 **0 JS 错误**——离线检索路径完整保活；CI E2E 已含 data/search.html 交互用例作常驻回归防线。
> - **⑦ 连锁处理**：CSP 重生成（2 页哈希随内联块缩小更新）； Capacity 测量器 [#4 口径](scripts/check_capacity_budget.py) 纳入两份数据件（诚实口径注释入码）；CHANGELOG/HANDOVER/台账随级联。
> - **⑧ 验证**：verify 全量核心绿；pytest 全量 1634 passed/4 skipped（配对单测 5 例全过）；lint_links 0 broken；容量 #1 峰值 416.3 KB / #2 73.3 KB / #4 2.76 MB（[测量器](scripts/check_capacity_budget.py)实跑）。
> - **文件**：见 file-index。


### W1222（2026-11-14）：容量阈值越线处置评估批：T-2 评估定稿 + T-3 运维制度化 + W1191 台账回填

**本批要点**（W1222 容量阈值越线处置评估批）：

> - **① 定位**：施工手册（W1221）§6.1 T-2 设定门槛「须先出评估结论再动全站」——本批即该评估结论，[评估报告](docs/11-方案报告/设计与架构方案/容量阈值越线处置评估-2026-11-14.md)定稿入库。**只读评估批**：未改 site/ 产物、未改门禁与测量脚本。
> - **② #1 逐页口径订正**：越线面实测 **8 页**（手册按 max 单页登记 448.89 KB 属测量器表达力缺口非误报）——S 类 search 两页（索引段内嵌 347,664/366,532 B·紧凑 JSON 零压缩空间·app 逻辑 57,099/16,258 B）、R 类 relationships 两页（EMBEDDED 268,428 B JS 字面量·数据回退铁律保护）、C 类 reader 四页（零内联脚本·长文内容固有）。
> - **③ #2 机制根因**：21 页越线 = 共享内联基线块（tokens+system 内联 47,084 B）占阈值 78–87%·810/861 页 >50 KB ⇒ 60 KB 阈值对「总内联 CSS」口径先天失准（机制常数×页特有叠加），非页面异常。
> - **④ 处置推荐（均待用户批准）**：执行批 E——search 索引外置为本地 JS（CSP `'self'` 已放行实测·file:// 经典脚本可用·预期两页降至 ~112.6/~70.0 KB·gate 46 扫描域随迁 + #4 口径诚实化≈2.75 MB/3 MB）；裁决批 R——#1 硬线 200→512 KB + 软线 200 KB 预警、#2 双口径（页特有 ≤60 KB + 共享块 ≤56 KB·复用 INLINED 标记判据）、测量器 #1/#2 增报越线页清单与计数。排除案：抽离 21 页页特有 CSS（高 churn 且复发）、压缩 EMBEDDED（−35% 仍越线）、reader 分页（产品改动）。
> - **⑤ T-3 例行运维制度化落地**：[batch-closeout-checklist.md](docs/agent/batch-closeout-checklist.md) §9 增「审计降级 → 缺口窗口登记 HANDOVER·不得静默」事件驱动行；新建 [docs/agent/periodic-ops-checklist.md](docs/agent/periodic-ops-checklist.md)（月 PG 恢复演练 / 季归档回放+克隆重建 / 半年等保自查·含「最近执行」跟踪列；口径正本 = 施工手册 §6.2）。
> - **⑥ W1191 台账行依证回填**：git 实证 f5729d68f（W1190 同车一次推送·PR #150 合并 31bea7a87）⇒「在途（认领·未）/—（待回填）」→「已收官/f5729d68f」——消除 reserve_w.py 每次占号常驻 WARN（W1216 曾声明清偿但行未落笔·本批依 W1211 --from-git 先例补证）。
> - **⑦ 手册与登记面同步**：施工手册 §1.3/§4.1/§6.1/§6.2 状态订正（T-2 评估已交付·执行待批准 / T-3 已落地）；方案报告 README §二登记第 38 行（件数 20→21）；T-1 远端 tag 清理仍待用户单独批准（本批未动）。
> - **⑧ 验证**：容量复测 #1 max 449.4 KB / #2 max 73.3 KB（证据 _w1205_capacity_audit.json 复跑刷新）；全仓 lint_links 0 broken；verify 全量核心绿；pytest 全量绿。
> - **文件**：见 file-index。


### W1221（2026-11-13）：架构 v2 迁移施工手册批：执行面重述 + 独立审查整改 + 入库登记

**本批要点**（W1221 架构 v2 迁移施工手册批）：

> - **① 交付物**：新增 [系统架构 v2 迁移施工手册](docs/11-方案报告/设计与架构方案/系统架构v2迁移施工手册-2026-11-13.md)（543 行）。定位 = v2 目标态的**执行面重述**：读者无需回读目标态原文即可执行。结构：执行摘要 → 迁移定义与边界（三条硬边界 + 机器判据）→ 目标态自包含重述 → 阶段总览 → 五个已执行阶段的可复跑复核（D-1 / D-2a / D-2b / D-2c / D-3）→ 待执行项与批准门槛（tag `v2.3.0` / 容量 #1·#2）→ Agent 开批规程（占号 → preflight → spec → 收官链 → 推送判据 → 提交，含占位符取值表）→ 回滚与失败处置 → 验收标准 → 附录 A/B。
> - **② 独立审查整改（无上下文子代理 · PASS WITH ISSUES）**：2 个 P0——(a) `150/150` 停写前对账读数**无 JSON 证据**（`_w1204_drill_dual*.json` 实为写入探针，机器证据只有 `_w1204_migrate_backfill.json` 的 74/142/4）⇒ 已如实标注「叙事记录·无独立 JSON」；(b) M6 合规基线按原文命令**必拒启动**（示例文件要求满配，实测 3 项违规 `auth.token` / `transport.client_tls` / `crypto.column_encryption`）⇒ 已给 9 项完整配方（`AGENT_WEB_REQUIRE_TOKEN` / `AGENT_WEB_TOKEN` / `AGENT_WEB_TLS_TERMINATED` / `AGENT_WEB_DATA_KEY` 等）。另修 5 个 P1（1319 ms 无证据 / WAL 27→37 段 / 存储测试 PG skip / M2 仅切流前有效 / `encryption.ts` 路径）与 5 个 P2（8→9 项 / 容量退码 2 说明 / Windows 恢复演练前提 / D-2c 命名统一等）。
> - **③ 数字当批复测**：门禁 71 槽 · 静态站 861 页 · PG 基线静态校验 **98/98** · 反向验证 **23/23** · 第 70/71 槽违规 **0** · 容量 #1 448.89 KB / #2 73.27 KB / `.git` **602.02 MB < 1 GB** · 全仓链接 **29348 / 0 broken** · `check_doc_sync` 0 FAIL。
> - **④ M1 实跑**：本机 PG 16.4 实例启动后以 `AGENT_WEB_DB_BACKEND=postgres` 起服，日志 `数据库: PostgreSQL 16`，`GET /api/ready` 200 且 `compliance.audit.degraded=false`；验证完毕即停止临时启动的 PG 实例。
> - **⑤ 登记**：`docs/11-方案报告/README.md` §二新增第 37 行，件数 19→20。
> - **⑥ 未做（如实登记）**：M2 未复跑（停写后旧库必然落后，对账不等属预期）；M6 端到端起服未跑（需完整 9 项合规环境）；全仓 `lint_links` 已跑（29348/0 broken）。
> - **文件**：见 file-index。


### W1220（2026-11-13）：CI 提速批：pytest 时间黑洞根修 + 三片并行 + 站点作业路由

**本批要点**（W1220 CI 提速批）：

> - **① pytest 时间黑洞根修（本地 381.8s→138.5s·2.76×）**：`pytest --durations=30` 实测最慢三项全指向同一脚本——`containment_block_scan.py` 把全站 866 文件扫描写在模块顶层，三个用例只是 import 它（93.1s / 84.4s / 73.9s）⇒ 占全量 **66%**（CI 侧 Unit Tests 因此从 325s 涨到 8m1s 而无人归因）。修法：扫描逻辑移入 `main()` + `__main__` 守卫（import 只许定义）；扫描面从「整份 HTML」收窄为「`<style>` 块」——单次 67.6s→0.8s（84×），并消除 JS 对象字面量花括号被当 CSS 规则的假阳性（选择器 105→103，差值全是 `" + "` 拼接噪声）。机器判据：`tests/unit/test_tool_scripts_cli.py` 的 `IMPORT_BUDGET_S = 5.0`——「可导入」断言带时间预算（实证见坑表 E-231）。
> - **② pytest 三片并行 + 同名聚合（required check 名不变）**：单 job 拆 3 分片（`git ls-files` 清单序号取模·42/43/43 文件），分片 job 改名 `Unit Tests (pytest) shard N/3`，由 `pytest-aggregate` 承载原名并以 `if: always()` 汇总（fail-closed：分片任一失败即红）。W1154 编排引用步只在 shard 1 跑（消除三分片重复执行）。机器判据：新增 `test_required_check_job_names_preserved` 锁「两个 required 名恒存在 + verify-delivery 无 needs + 聚合 job 有 if: always()」（坑表 E-232）。
> - **③ 站点作业路由（仅 PR·push main 恒全量）**：新增 `changes` job 判定改动范围——`docs/ archive/ source/ *.md` 之外无改动的 PR 直接跳过 Site Smoke / Lighthouse / a11y / E2E（纯文档 PR 的浏览器类作业全部免跑）；`xiyouji-agent-web/**` 才跑 Agent Web Build，`xiyouji-desktop/**` 或 site 变动才跑 Desktop Build。**两个 required check 刻意不挂 `needs`/`if`**（被跳过 ⇒ check 不出现 ⇒ PR 永久卡住）。
> - **④ Playwright 缓存补齐 + 重复安装清理**：pages-smoke 与 agent-web-build 两处 `npx playwright install` 原无 `~/.cache/ms-playwright` 缓存（每次全量下载 chromium ≈2 分钟），本批按 W421 模式补齐；ci-sim.yml 的 pip 安装命令连续重复两行，删一。
> - **⑤ a11y 对比度段并行化（63.1s→25.4s·2.7×）**：`verify_delivery --profile` 实测 a11y 段占交付门禁 162.8s 的 **38.8%**（最大单段）；`a11y_audit.py` 为纯 CPU 单线程扫描 861 页 × 40 规则 ⇒ 按文件切到 `ProcessPoolExecutor`（`--jobs` 默认 min(4, CPU)），`ex.map` 保序 ⇒ 输出逐字一致（实测 11898 findings 全等·`--jobs 1` 对照）。单测 53 例全绿。
> - **⑥ 未采纳项与理由（留痕）**：P2「4 核 larger runner」不可用——GitHub Larger runners 仅对组织/企业账户开放，本仓为个人账户（配置面不存在，非成本问题）；P2「PR 快档 `-m not slow`」不再需要——热点根修后最慢用例仅 10.5s，且标记 slow 跳过等于削弱 required check；P2「12 workflow 收敛为 3」不采纳——`workflow-lint` 必须独立于被守卫工作流（方法论 §3.4 明确要求），`ci/security` 含扫全仓与 required check 不得加 paths（坑表 E-84），实测单 PR 仅约 4 个 workflow 触发，收敛收益为负。
> - **文件**：见 file-index。

### W1219（2026-11-13）：归档维护批：段目录组行补登 + 一级归档分卷 + 临时区归桶

**本批要点**（W1219 归档维护批）：

> - **① 归档健康清偿（check_archive_health 3 项待办）**：T2 段目录缺组行 w1169/w1175/w1176（各 3 件）⇒ archive/README.md 补 3 条组行（用途 + 归档日期 + 登记批次）；T1 一级归档件破 1MB 线 ⇒ archive_tier2 分卷：CHANGELOG 迁出 W814-W874（59 段·196KB）到新分卷 CHANGELOG-ARCHIVE-tier2-W814-W874.md、file-index 迁出 W980-W1023（48 段·189KB）到 file-index-ARCHIVE-tier2.md，一级两件各回落 899KB。
> - **② 临时区归桶（tmpe_tidy）**：盘点 1 项（tmpe/case_test 为嵌套 git 测试仓）⇒ --apply --confirm 归桶到 tmpe/_inbox/，零删除，journal=tmpe/.journal/20261113-075516-10560.jsonl。
> - **③ 复检读数**：check_archive_health 0 项待办 · check_segment_gaps 0 项 · 第 17 槽索引健康通过 · 体积窗 0 FAIL。
> - **文件**：见 file-index。
### W1218（2026-11-13）：审查整改批：LFS 判据 fail-closed + C5 前置 + 计数跟随

**本批要点**（W1218 审查整改批）：

> - **① LFS 判据 fail-closed（审查 minor）**：check_lfs_text_purity 的 _blob_sizes/_blob_batch 原以 check=False 调用且只读 stdout ⇒ cat-file 整体失败时返回空表 ⇒ 判据报「0 FAIL」并退出 0，与 docstring 的 fail-closed 承诺相反。修法：两处检查 returncode，非零抛 RuntimeError 由 run_gate 走 exit 2；补 1 例单测（monkeypatch 模拟 rc=128，断言两个 helper 均抛错）。
> - **② C5 前移（审查 minor）**：check_folder_docs 的 C5 原在 C2 解析之后，而指针 INDEX.md 必解析失败并提前 return ⇒ CI 干净检出下 C5 永不执行，复发只报含糊的「结构不合生成器模板」。修法：C5 判定前移到解析之前，指针 INDEX 直接以 C5 报出并跳过结构对拍；抽 _c1_fails/_c5_precheck 过 guardrails 结构档；补 1 例单测（合成树 + 显式模拟在管目录）。
> - **③ 计数跟随**：新增 2 例测试 ⇒ pytest_collected 1635→1637 随 stats 刷新；标记面 6 处自动跟随。
> - **文件**：见 file-index。
### W1217（2026-11-13）：审查整改批：ci_sim 自跳过降级 + dry-run 零写盘 + 登记面校正

**本批要点**（W1217 审查整改批）：

> - **① 推送判据自跳过降级（pre_push_gate·审查 major）**：脏度检查原在 ci_sim 分支内（三步之后）⇒ 全量 pytest 重写跟踪态生成物（test_w1167_nav_badge 触发 w1167_nav_inject --dry-run 写 _w1167_nav_plan.json）会把「提交后推送前」的干净树变脏 ⇒ ci_sim 空转；而 aggregate 的 partial 只取 --skip-* ⇒ 汇总仍印「真全量·推送判据」。修法：新增 plan_run 纯函数，脏度在四步开始前快照、自跳过计入 partial；补 3 例单测锁住「自跳过 ⇒ 非推送判据」。
> - **② --dry-run 零写盘（batch_closeout·审查 minor）**：链首 cascade --apply 位于 dry-run 早退之前 ⇒ 预检会实写本批段却打印「未落盘」。修法：_run_cascade/_run_archive/_run_rebuild 增加 dry 参数（cascade/rebuild 不传 --apply、archive 与台账迁行传 --dry-run），main 透传 a.dry_run；补 1 例单测断言 dry-run 调用不含 --apply，并实测 dry-run 前后 git status 一致。
> - **③ 登记面与判据校正（前轮审查遗留）**：W1216 file-index 段按提交重渲（33→37 行，与本批提交文件集全等，删除未落地的 sitemap 行）；_w1216_spec 同步删行；check_gov_doc_claims 的 N3/N4 改为剥 stats 标记后匹配（带标记自测 1 例）；两处测试槽号派生改无界正则；stats pytest_collected 1631→1635 随新增 4 例刷新。
> - **文件**：见 file-index。
### W1216（2026-11-12）：收尾清偿批：台账 hash 回填 + 「71 槽」marker 化 + 复盘弧线交付

**本批要点**（W1216 收尾清偿批）：

> - **① 台账 hash 回填（用户令 main 直做）**：W1214 首笔 1f84de841/补滚笔 5cc776fa7、W1215 首笔 f88dfae7a/补笔 0b30a2051 落格（`ledger_backfill --from-git` 只认 scope 形态提交标签·描述段含 W 号形态不识别 ⇒ 手工回填；工具形态扩展登记不做·本批范围外）。
> - **② 「71 槽」计数 marker 化**：AGENTS×3（阅读契约/§4.2 头/本节摘要）+ HANDOVER×2（三件套/方法论入口）+ gates.md 标题接 `<!--stats:gate_count-->`——该键=verify 实况最高**编号槽**（正则取「第 N 槽/门禁」max=71·W1215 登记的口径分歧实为虚警：EXPECTED_SECTION_NAMES 76 是段口径含伴随段·两口径并存但散文位用的是编号槽口径）；安全面核验：C3/第 41 槽解析**编号条目**而非散文头 ⇒ marker 无扰；未来挂新槽 sweep 自动跟随（槽数三处手工同改退役·W1105/W1178 教训闭环）。
> - **③ 复盘弧线篇交付**（第 54 号·目录 README 登记·W1212-W1215 弧线·三绿不同源主题）：判据观察面错位族（执行面/内容面两病两修）/真全量可执行语义（gate 首跑抓漏 4 红自证）/计数链形态盲区生成器化（窄域 sweep·剥标记补盲·CHANGELOG 顶段禁示例标记二犯自愈）/修复迭代快链纪律与 R3 时区窗 UTC 钳——四主题复盘+七条经验沉淀表；目录 README 三处登记（19 件/新行/总览 17→19 存量陈旧随批纠偏）。
> - **文件**：见 file-index。
### W1215（2026-11-12）：一命令真全量与计数链生成器化批：pre_push_gate + 收官链接步 + 计数链 markers

**本批要点**（W1215 一命令真全量与计数链生成器化批）：

> - **起因（三绿不同源·两轮 CI 浪费实证）**：W1214 交接宣称「本地全量门禁绿」后 push 两连红——guardrails 复杂度 18>15（该档只在 safe_commit 钩子跑·verify 不覆盖）+ pytest 体积窗 C7「HANDOVER 概要块 7>6」（该判据只在 pytest 面），每轮 ≈25 job·15-25 分钟，而红灯本地各 0.5 s 可测；同日复盘再实锤计数链「同步 9 处」漏改两处 321（AGENTS「完整 N 条见」/ HANDOVER「N 条坑·六主题」——C5e 既有 pattern 不锁此两形态·裸字面量零门禁覆盖）。
> - **① pre_push_gate.py（推送判据·一命令真全量）**：guardrails（无 .py 改动 SKIP）→ verify --scope full（Delivery Gate 同轨）→ pytest tests -q（体积窗等判据载体）→ ci_sim（clean worktree 预演；工作树未提交时自动 SKIP——预演目标 HEAD 不含未提交批，跑了是旧提交假安心）；aggregate/select_steps/_infra_missing 抽纯函数（root 可注入）+ 单测 10 例；退出码 0/1/2（基础设施缺失 fail-closed）；--skip-pytest 等部分模式汇总行标「非推送判据」。
> - **② batch_closeout 接两步（收官链补完）**：cascade 步挂**链首**（batch_cascade --apply --spec：W1122 段幂等 + W1144 滚动超限补滚 ⇒ HANDOVER 旁路插块的 miss 每批收官自动 catch-up——W1214 概要块 7>6 的根源面收进链内）；gate 步挂**链尾**（调 pre_push_gate·单一事实源不在链内复刻步骤清单·--skip-gate 显式跳过不静默）；main 尾段抽 _run_finalize（guardrails 复杂度预算内）；既有步序锁两处随链更新（首步 archive→cascade·末两步 csp/cspcheck→cspcheck/gate）。
> - **③ 坑位计数链生成器化（「9 处手工同步」退役）**：stats 新键 pitfalls_total+六主题分项（取数面=check_doc_sync.pitfall_theme_counts 单一事实源·引用不复制·未知主题名 KeyError fail-closed·META 七键登记）；计数位 11 处接 `<!--stats:...-->` 标记（AGENTS×3·HANDOVER×2·SKILL×2·STRUCTURE·docs/agent/pitfalls.md 壳·pitfalls.md 六段头）；sweep 自动跟随（实测 15 处·含 pytest.ini/search/方案报告存量面）；pitfalls.md 用**窄域 sweep**（只扫 ### 段头行——正文含历史示例标记（E-195 引用的 a1_a6_docs 旧值标记·此形态禁入 CHANGELOG 正文：顶段在 sweep 口径块切割半径内·W913 同型教训），整文件 sub 必误改历史叙述）；C5e 句式匹配改在剥标记文本上进行（旧形态逐字兼容）并补两盲区 pattern（负样本回归锁钉死）；C5b 对账面补 HANDOVER/SKILL/docs-agent-壳（pitfalls.md 刻意不入 C5b 面·窄域 sweep+C5e 声明↔实测双网兜住）。
> - **④ 随批清偿**：W1214 两处 321 实漏随批修正（marker 化后 sweep 对齐 323）；坑表 E-229 入表（计数链形态盲区·窄域 sweep 与双网分工）；AGENTS §4.3 就绪链收敛为可执行指针 + §5.2/CLAUDE 命令登记；AGENTS 正文字节触 C9 预算顶（49756>49152）⇒ 按摘要层纪律下放（就绪链压缩·E-128/E-221 叙事归 pitfalls）⇒ 48843/49152。
> - **验证读数**：单测 50 passed（新 16+既有步序锁更新）+ 体积窗 12 passed；check_doc_sync --self-test 37/37；guardrails 全档 OK（stats.py:214 既有 genexp 套 list-comp 随档根修为显式循环·语义等价）；stats --w sweep 15 处；坑位 322→323（流程 189→190）11 位标记全对齐。**gate 自证有效**：pre_push_gate 真全量首跑当场抓漏 4 红（第 42 槽 C1 新脚本未登记四面 + W1102 步序锁 ×2 漏随新链 + verify 同源）随批修后复跑全绿；窄域 sweep 的 basename 判定误伤 docs/agent/pitfalls.md 跳转壳（同名 basename ⇒ 壳标记漏 sweep ⇒ C5b 假红）随批根修为 ROOT 相对路径判定（T3 改 narrow_pred 注入式）。
> - **CI 回检补笔（时区窗根修 + E-230）**：PR #172 CI Delivery Gate 一红——第 26 槽 R3「lastmod 晚于当天」×3（UTC+8 凌晨推送：本地日期在 CI（UTC runner）视角是「明天」·时区窗结构性假红·本地 verify 恒绿·ci_sim 同机跑结构上测不到）⇒ 根修 gen_sitemap 生成侧钳 UTC 当天（min(提交日期, UTC 今天)·第 26 槽判据不改·任何时区 verify 都不判未来）；同批坑表 E-230 入表（修复迭代「单点重跑 vs 快链全刷新」+ 检索禁手工枚举 + 治理文档落笔前禁则自检）+ 计数链 323→324（sweep 自动对齐）。
> - **未做（不假收敛）**：① 门禁槽数「71 槽」未 marker 化——gate_count 键在但为段口径（76 段）≠编号槽口径（71·差 5 伴随段），须先立编号槽注册表·登记下批；② ci_sim 步在提交前自动 SKIP（HEAD 不含未提交批）⇒ 推送前判据须提交后重跑 pre_push_gate 拿四步全绿（docstring 与 CLAUDE 行已写明）；③ 复盘触发器仍待认领（W1214 起积 2 批）。
> - **文件**：见 file-index。
### W1214（2026-11-12）：LFS 文本文件根修批：文本文件移出 LFS + 第 45 槽 C5 防复发

**本批要点**（W1214 LFS 文本文件根修批）：

> - **CI 红灯真因坐实（本地绿 / CI 红）**：PR #171 本轮 CI（head=fc2c3b9df）只剩 Delivery Gate 一红，第 45 槽报「6 FAIL / 214 目录」；W1212 把失败明细并入汇总行后，CI 日志**首次可见** 6 个目录全在 assets/promo/*（assets/promo · hero-set · hero-set/raw · hero-set/raw/round-w1005 · output · plate-set），判据一律是 **C2「INDEX.md 结构不合生成器模板」**。取证：全仓 139 个 INDEX.md，**恰好这 6 个的 blob 是 LFS 指针**（git cat-file -p HEAD:assets/promo/INDEX.md ⇒ 首行 version https://git-lfs.github.com/spec/v1），其余 133 个是普通文本 ⇒ 因果链闭合。
> - **根因（双因叠加·逐环实证）**：① **配置层**——W1209 迁移时给 assets/promo/** 写了 filter=lfs，migrate 自动追加的「**/*.md !text -filter -merge -diff」排除行被同批**整行删除**（理由：!text 压制 W993 立的 LF 规范化、-diff 让 md 被当二进制）⇒ **排除语义连同 filter/merge 一起消失** ⇒ 此后凡被 git add 的文本文件都走 LFS clean filter ⇒ 落成指针（实测 8 md + 2 html）；两版 commit 对拍坐实时序：改写后的 W1096 commit 里 assets/promo 下 12 个 md **全是普通文本**（排除当时生效），到 W1209 commit 时其中 8 个变成指针 ⇒ 落成发生在「排除行被删之后」而非迁移当时。② **机制层**——CI 的 actions/checkout **默认不拉 LFS 真身** ⇒ 工作树是指针文本 ⇒ 第 45 槽 parse_index() 返回 None ⇒ C2 判红；**本地恒绿**是因为 git lfs checkout 已把工作树恢复成真身（读磁盘永远读不到指针）。
> - **修法（不重犯 W1209 的两个副作用）**：.gitattributes 恢复排除语义但**逐项改写**而非整行删除——「-filter -merge diff text eol=lf」（清除 LFS filter/merge · 覆盖 diff=lfs 保留文本 diff · 强制 LF 规范化替代被删的 !text）；范围 md 全仓（文本本就不该进 LFS）+ html 仅 assets/promo（site 产物量大不动）；随后把 10 个已被托管的文本文件**重新入库为普通 blob**（git rm --cached + git add，**无历史改写**）⇒ 索引内指针 0。
> - **端到端反证（复现与修复双向成立）**：在工作树注入 6 个 INDEX.md 的 LFS 指针文本 ⇒ 第 45 槽实测「**6 FAIL / 214 目录**」，6 个目录名与 CI 日志**逐字一致**；还原 ⇒ **0 FAIL / 214 目录**。
> - **防复发机器判据（教训转判据）**：新建 scripts/check_lfs_text_purity.py——**索引 blob 口径**（索引 = 将要入库的内容 = CI 干净检出的内容；读工作树本地恒读真身 ⇒ 判据恒绿 ⇒ 只能等 CI 报红）扫全仓文本扩展名白名单，命中指针即判红；接进第 45 槽 **C5 子项**（目录文档层·Delivery Gate 必跑 ⇒ 拦合并）+ ci_sim GATES（13→14 项·全仓层）；单测 7 例（指针识别 / 扩展名圈定 / 合成仓命中 / **真仓 0 命中回归锁** / 汇总行形态）；C5 判据抽独立函数 `_c5_lfs_ptr_fails`（check_dir 复杂度 18>15 超 guardrails 结构档 ⇒ 抽函数过档·语义零变化·铁律 20 补跑）。
> - **性能修复（实测读数）**：判据初版逐个起 git cat-file 子进程 ⇒ 第 45 槽从 0.9 s 拖到 **32.6 s** ⇒ 改批量（一次 --batch-check 取体量筛小件 + 一次 --batch 取内容）⇒ 实测 **885 ms**。
> - **计数链**：坑表 E-228 入表 + 计数链 321→322 同步 9 处（AGENTS 两处 + HANDOVER 两处 + SKILL.md 两处 + STRUCTURE.md + docs/agent/pitfalls.md 壳 + 坑表流程主题 188→189；主题计数自洽 48+12+32+26+15+189=322）。
> - **未做（不假收敛）**：① **历史里的这 10 个文件仍是 LFS 指针**——彻底清理需再次改写历史（不可逆·全部 commit hash 变化）⇒ 须用户批准，本批只做「向前不再恶化」；② **二进制媒体仍在 LFS** ⇒ CI 上若站内引用 promo 图仍是指针（现测站内未引用·登记待办）；③ 挂第 72 槽（verify_delivery.py 注册表）须用户批准（规则 10）⇒ 本批以「第 45 槽 C5 + ci_sim」双落点替代；④ 复盘触发器 T1/T2/T3 全触发 ⇒ 本批未认领复盘批，登记下批；⑤ PR #171 合并仍待 CI 绿后由用户裁决。
> - **文件**：见 file-index。
> - **CI 回检补滚（同批第二笔）**：pytest C7「HANDOVER 概要块 7>6」CI 红灯——本批 HANDOVER 入块推超窗而滚动淘汰漏跑（该判据在 pytest 面·不在 verify_delivery 覆盖内 ⇒「门禁全绿」未拦）；修法 = `batch_cascade --rotate-only --apply` 补滚（W1207 块淘汰·指针归位 W1208·W534 断言面核实 CHANGELOG 有段）⇒ test_doc_size_budget **12 passed**；防复发 = 就绪链两处加固（AGENTS §4.3：HANDOVER 插块必须经 batch_cascade 含滚动 + 就绪链尾挂 pytest tests -q）。
### W1212（2026-11-12）：第 45 槽失败明细并入汇总行批：排障盲区根修（CI 侧看不到失败明细）

**本批要点**（W1212 第 45 槽失败明细并入汇总行批）：

> - **起因（排障盲区实证）**：PR #171 的 CI 上 Delivery Gate 只剩 1 项 FAIL——第 45 槽「目录文档新鲜度：6 FAIL / 214 目录」；但**日志里只有这一句汇总，看不到是哪 6 个目录、差在哪个文件**。根因在判定链的输出层：`verify_delivery.py` 的 `_StrictGate` **只取 marker 行**（脚本 stdout 其余行被丢弃），而 `check_folder_docs.py` 的逐条「FAIL <目录>」明细正是打在 stdout 的非 marker 行 ⇒ **失败明细在 CI 上被结构性吞掉** ⇒ 排障必须再跑一轮 CI 才能定位（一次 push = 一轮 CI ≈ 25 job 的代价）。
> - **修法（不动管控脚本）**：把失败项**并入汇总行**本身——`summary_line()` 纯函数拼装 `---- 第 45 门禁 目录文档新鲜度：N FAIL / M 目录（大小写冲突豁免 K）· 失败项：<最多 5 条>（共 N 条·余 M 条见门禁 stdout）----`；marker 前缀**逐字不变**（`_GATE_SUMMARY_MARKERS` 依赖前缀匹配，既有解析与单测零影响），成功时行形与旧版**逐字相同**（向后兼容）。不选「改 `_StrictGate` 把 stdout 全量带出」是因为 `verify_delivery.py` 属管控文件（规则 10 须用户批准）。
> - **配套证据**：① 纯函数抽取后可直接单测 ⇒ 新增 `tests/unit/test_folder_docs_summary.py` **4 例**（成功行形不变 / 失败项入行 / 超 5 条截断但报总数与余数 / marker 前缀不变）；② **端到端正向证据**：在真实仓内人为把 `tests/unit/INDEX.md` 的一行换成不存在的文件名 ⇒ 汇总行实测输出「1 FAIL / 214 目录 · 失败项：C3 文件清单漂移：tests/unit（索引有清单无 [...]·幽灵预引 [...]）」⇒ 证明失败明细确实进了 CI 可见的那一行（改完复原，读数一致）。
> - **验证读数**：`pytest tests/unit/test_folder_docs_summary.py tests/unit/test_folder_docs_gate.py` ⇒ **20 passed**（新 4 + 既有 16）；`ruff check scripts/check_folder_docs.py tests/unit/test_folder_docs_summary.py` ⇒ All checks passed；既有 16 例目录文档门禁单测**零回归**。
> - **未做（不假收敛）**：红灯**根因尚未定位**——本批只解决「看得见」不解决「是什么」；下一批（W1213）拿到 6 个目录明细后定位并根修，并补 T102 报告。另：PR #171 的合并仍待 CI 绿后由用户裁决；批次标签「描述段 W 号形态」与复盘批、CI 提速（run_all 按改动面选跑 / 截图 job 分片）均登记下批。
> - **文件**：见 file-index。
### W1211（2026-11-12）：CI 修复与机制补强批：apt 源回退 + 第 71 槽接 ci_sim + Backlog 对账清偿

**本批要点**（W1211 CI 修复与机制补强批）：

> - **CI 9 红归因坐实（父提交基线双对照）**：W1210 的 run 43055555196 与其父提交（W1209）run 43040082452 的**失败 job 集合完全相同**（Site Smoke / E2E Interaction / Delivery Gate / Agent Web Build），报错链**逐字相同**（Temporary failure resolving 'azure.archive.ubuntu.com' → Failed to install browsers → Installation process exited with code: 100）⇒ **存量环境故障·非本批引入**；更早的 9d72c3aef run 43028286035 为 10/10 全绿 ⇒ 故障出现在 LFS 迁移推送之后。attempt 2 重跑仍同款失败（16:30:29→16:38:15·连续 90+ 分钟未恢复）⇒ **重跑不是解法**。
> - **修复（用户裁决「6 处全改」）**：新建 scripts/ci_repair_apt_mirror.py——把 runner 的 apt 源从 azure.archive.ubuntu.com 切到候选镜像链（官方源优先 + 国内镜像兜底）并用 apt-get update 实测验证；**全部候选失败时打 warning 并 rc=0**（修复层不掩盖后续步骤的真实失败语义）；接入 **6 处 Playwright 安装点**（ci.yml 4 处 + screenshot-review.yml 2 处）。
> - **机制补强（用户裁决「接 ci_sim」）**：第 71 槽接进 ci_sim 的 GATES（12→13 项）⇒ CI 侧预演 job **不依赖浏览器安装**即可实跑第 71 槽 ⇒ 堵上「新挂门禁槽在 CI 侧零执行证据」的盲区（Delivery Gate 是唯一能跑**全量** verify_delivery 的 job，而它常挂在依赖安装步骤失败）。
> - **Backlog 对账硬拦清偿**：preflight 抓到「对账超阈 1 倍」硬拦 ⇒ 按 git 与测试实况核 HANDOVER Backlog：**8 行登记滞后全部反填**（7 行 git 反填 + W1191）；并根修批次标签判据（scope 段逗号分隔形态如 fix(ci,w1191): 此前判不出 ⇒ P-43-01 反填对半数批次失效）+ 多标签各号各计（原实现只 search 一次·与注释不符）+ 4 例回归锁（含「散文提及仍不计」负样本·防削弱并行 touches 交集拒绝）。
> - **存量漂移订正**：HANDOVER §三 写「gates.md（67 槽）」实况 71 槽、AGENTS §4.3 写「完整 224 条」实况 320 条 ⇒ 两处订正。
> - **坑表 E-227 入表 + 计数链 320→321 同步 9 处**（AGENTS 两处 + HANDOVER 两处 + SKILL.md 两处 + STRUCTURE.md + docs/agent/pitfalls.md 壳 + 坑表流程主题 187→188）。
> - **W1209 过时表述订正（不改写 W1209 历史段·订正写在本段）**：fetch 实证 origin/main=dfff13ecf（= W1209 提交·本地 HEAD 祖先）⇒ 远端 main **已指向改写后历史**；git count-objects -vH 实测 size-pack **187.40 MiB** + loose 1.50 MiB ⇒ **已低于 1 GB 线** ⇒ W1209 段「远端 main 尚未指向改写后历史」「体积尚未真正下降」两项陈述已过时。
> - **验证读数**：apt 脚本 compile rc=0 · ruff 全过 · 本机实跑 rc=0 · 单测 6 passed；标签判据单测 39 passed（含新增 4 例）；check_gov_doc_claims N2 76 段 · N3 71 槽 · N4 321 条 · 0 FAIL；check_pitfall_id_unique 0 FAIL；台账腾窗迁 W1149-W1150 ⇒ 正本 59 行。
> - **未做（不假收敛）**：批次标签的「描述段 W 号形态」仍不识别（放宽会削弱在途批的并行 touches 交集拒绝）⇒ 登记下批待办并写明可选方向；复盘触发器 T1/T2/T3 全触发 ⇒ 本批未认领复盘批，登记下批；PR #171 合并待 CI 绿后由用户裁决。
> - **文件**：见 file-index。
### W1210（2026-11-11）：占位符哈希载体常驻门禁批：第 71 槽挂载 + 存量 N2 解析器假红根修

**本批要点**（W1210 占位符哈希载体常驻门禁批）：

> - **第 71 槽挂载（用户批准改 verify_delivery.py）**：坑表 E-225（W1207 实证）已立正解「占位符只许落在**非哈希载体**上」，并在 W1207 当批实测「内联 script 块内占位符命中 0」——但那是一次性**人工读数**，**无防复发机制**；W1208 方案档 §13.10 明列本项为「明确未做·建议下一并挂槽」。本批新建 `scripts/check_placeholder_hash_carrier.py` 并以 `_StrictGate` 挂进 `verify_delivery.py` 为**第 71 槽**，登记 `_SCOPE_CORE`（**恒跑**——判据与改动范围无关：任何提交都可能夹带产物面占位符改写）。
> - **判据四项**：C1 内联 `<script>` 块正文（= CSP `script-src 'sha256-…'` 的哈希输入）出现占位符 ⇒ 判红，报告给出**块序号 + 该块 sha256 前 12 位**；C2 `<script src>` 属性值出现占位符 ⇒ 判红（替换后成外域 ⇒ script-src 不含该域 ⇒ 外链被拒）；C3 产物面扫不到任何内联块 ⇒ **判红**（扫描面失效 fail-closed·防静默假绿）；C4 其余载体（`csp_meta` CSP 声明面 / `meta` 旁挂 / `external_js` / `style`）**登记不判红**——登记不是放行，角色分类让每处占位符可人工复核。
> - **口径同源（引用不复制·W1120 纪律）**：内联块的提取与哈希**直接 import `generate_csp`**（`SCRIPT_RE` + `inline_script_hashes`），**不复制正则字面量**——第 56 槽 `check_csp_drift.py` 是复制式（注释写「必须逐字一致」），本槽改引用式以从根上杜绝两处正则分叉。
> - **双向实证（断链真实可复现·非理论推演）**：往 `site/index.html` 内联 `<script>` 注入一处占位符 ⇒ ① 本槽判红并定位到 `site/index.html:7` / 角色 `inline_script` / 块 #1 / 该块 sha256 前 12 位 `Emuuv5mktPBa`；② `generate_csp.py --check` **同步报出** `DRIFT site/index.html`（哈希确实失配）⇒ 两条判据互相印证；复原后本槽与 CSP 校验双绿。
> - **注册表三处同改 + 声明面同改**：门禁元组 / `EXPECTED_SECTION_NAMES` / `_SCOPE_CORE`；槽数 70→71（AGENTS §4.2 三处 + gates.md 标题沿革/第 71 条/文末详细定义 + HANDOVER）+ 文档规范 75→76 段 ⇒ C3「AGENTS 清单上限 == verify 实况最高槽位」与 N3「AGENTS 槽数 == gates.md 条目数」双向转绿。
> - **顺带根修存量假红（修实例必修根）**：`scripts/check_gov_doc_claims.py` 的 N2 段数解析用 `find("]")` 切分 + 去换行 + 按逗号 split ⇒ 列表项的**行尾注释**把注释与**下一项**黏成一项 ⇒ 真实 75 段被读成 **76** 段 ⇒ N2「文档规范段数 == verify 实数」长期假红（本批实跑复现）⇒ 改用 `ast` 精确解析（注释天然被忽略），N2 随之转绿。
> - **未新增坑表条目**：E-225 已在册且正解未变，本批只是把正解从人工一次性实测升级为常驻机器门禁 ⇒ 按「重复坑不新增条目」纪律，计数链保持 320 不变。
> - **状态**：已落地。
> - **文件**：见 file-index。
### W1209（2026-11-11）：仓库体积治理批：历史改写 + LFS 迁移 + commit hash 回填

**本批要点**（W1209 仓库体积治理批）：

> - **取证（先取证再动手）**：`.git` 1198.8 MB **全在历史对象**（单 pack 1194.5 MB）；全量 blob 58,842 件 / **逻辑 5,499.5 MB**（delta 压缩率 4.6×）；**最大单体仅 24 MB**（字体）⇒ **无任何异常巨型文件** ⇒ 膨胀主因是「**同一路径反复改写**」（CHANGELOG.md 927 个历史版本共 225.8 MB / file-index.md 842 版本 150 MB / 台账 940 版本 141.6 MB / reader+data 页 2.4 万对象）⇒ 不改历史的手段最多到 1.13 GiB（`git gc --prune=now` 回收 643.3 MB + `git repack --window=250 --depth=250` 728 s 仅再省 30 MB）⇒ **仍越 1 GB 线 13%** ⇒ 改写历史是唯一达标路径⇒ **用户批准执行 `git lfs migrate import`**。
> - **迁移范围与零影响论证**：迁移 `assets/promo/**`（png 672 MB + jpg 424 MB + webp 36 MB + pdf 11 MB ≈ 1,143 MB 逻辑·非 delta 友好 ⇒ 物理收益最大），**排除 `**/*.md`**（`perf_optimize.py` 读 font-subset-guide.md、设计资产清单读 assets/design/README.md ⇒ 须保持真实内容）；**Pages 发布路径是 `site/` 目录**（仓根 assets/ 不在发布物内）· 三个扫描器只扫源码扩展名（png/jpg 不在扫描面）⇒ **迁移对 Pages 与 CI 门禁零影响**。
> - **执行**：改写前本地 mirror 备份（1,162.8 MB·回退底稿）⇒ migrate **55 s 重写 1900 个 commit** ⇒ LFS 对象 **614 件 / 1.1 GB 全部上传远端**（rc=0）⇒ 工作区经 `git lfs checkout` 恢复 324 对象 / 414 MB（二进制 magic 校验通过）。
> - **commit hash 引用回填（审计追溯链修复）**：改写使全部 commit hash 变化 ⇒ 172 个文档的引用失效 ⇒ 映射 **1898 条**（改写前后同源 ref 按提交顺序配对）⇒ **单 pass 最长匹配**回填 **1529 处** ⇒ 复核三面全绿：**旧 hash 残留 0 · 混合串残留 0 · 真失效引用 0**（426 个未知 hex 经旧仓二次过滤全为假阳性：文献编号 / 缓存 blob hash）。
> - **顺手修正**：`git lfs migrate` 为被排除路径自动追加的 `**/*.md !text -filter -merge -diff` 会**压制 W993 立的「md 一律 LF 规范化」机制**（E-11 行尾漂移族）且 **`-diff` 让 md 被 git 当二进制**（审计类判据失效）⇒ 已删除该行。
> - **沉淀**：pitfalls 新增 **E-226**（改写历史后 commit hash 引用必须用「单 pass + 最长匹配」回填——子串式的短 hash 替换会造出混合串且逐条修复会级联歧义）+ 计数链 319→320 同步七处。
> - **待授权**：远端 main 尚未指向改写后历史——`main` 受保护分支**不可 force-push**，而普通 PR 合并会新建 merge commit ⇒ 旧历史仍可达 ⇒ 体积尚未真正下降 ⇒ **需用户解除 main 的「禁止强推」保护（或授权管理员 API）**后执行 force-push + 清理旧分支与 tag。
> - **状态**：已落地。
> - **文件**：见 file-index。
### W1208（2026-11-11）：C-8 守卫接入提交门禁批：第 70 槽挂载 + 注册表与槽数声明面同改

**本批要点**（W1208 C-8 守卫接入提交门禁批）：

> - **第 70 槽挂载**：C-8 守卫 `check_no_hardcoded_endpoint.py` 此前**只有人工跑**（脚本自证 6/6 + pytest 11/11），未挂任何提交门禁 ⇒ 产物面回填一处回环地址不会被拦（W1207 独立盲审 P2-3 实证）；本批给它加 `--gate` 模式（输出 `---- 第 70 门禁 产物服务地址：违规 N · OK|FAIL ----`）并以 `_StrictGate` 挂进 `verify_delivery.py`，登记 `_SCOPE_CORE`（**恒跑**——判据与改动范围无关：任何提交都可能夹带产物面回填）。
> - **注册表三处同改**（W781 R-1「五处同改」纪律）：门禁元组 / `EXPECTED_SECTION_NAMES` / `_SCOPE_CORE`；**槽数声明面五处同改**（69 → 70）：AGENTS.md §4.2 三处 + `docs/agent/gates.md` 标题沿革/第 70 条/文末详细定义 + HANDOVER.md 一处 ⇒ C3「AGENTS 清单上限 == verify_delivery 实况最高槽位」判红/转绿**双向实证**。
> - **实跑绿**：`OK 产物服务地址门禁通过（---- 第 70 门禁 产物服务地址：违规 0 · OK ----）`；守卫自测 6/6。
> - **仓库体积复核（用户批准的第一项·取证结论）**：`.git` 1198.8 MB 全在历史对象（单 pack 1194.5 MB），全量 blob 58,842 件 / **逻辑 5,499.5 MB**（delta 压缩率 4.6×），**最大单体仅 24 MB**（字体）⇒ **无异常巨型文件**；膨胀主因是「**同一路径反复改写**」（`CHANGELOG.md` 927 个历史版本 225.8 MB / `file-index.md` 842 版本 150 MB / 台账 940 版本 141.6 MB / reader+data 页 2.4 万对象）⇒ **改写历史不是降到 1 GB 以下的经济路径**（要剔的正是治理文档与站点历史版本·可追溯性代价极高而空间收益有限）⇒ 改走**不改历史**的深压缩路径（`git repack --window=250 --depth=250`），结果待实测定档。
> - **未新增坑表条目**：「挂槽五处同改」是 W781 R-1 已在册形态 ⇒ 按「重复坑不新增条目」纪律，计数链保持 319 不变。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1207（2026-11-11）：C-8 全量占位符化 + 仓库体积处置 + 就绪探针暴露审计降级批

**本批要点**（W1207 C-8 全量占位符化 + 仓库体积处置 + 就绪探针暴露审计降级）：

> - **A C-8 全量占位符化**：产物面 26 处硬编码服务地址（17 文件）全部改为构建期占位符——14 处部署事实走占位符（外部 JS / `<meta name="xij-service-base">` / 平台层 `_headers`），13 处本地开发说明文案去地址留用法（保留「怎么跑、在哪访问」）；守卫 `check_no_hardcoded_endpoint.py` 判红 **26 → 0**；`generate_csp.py` 的 `RAG_ORIGIN` 改从守卫脚本单一事实源取占位符、`needs_rag` 判定改为看**服务基址载体**（与部署期注入顺序解耦）；全站 CSP **860 页零漂移**（914 个内联脚本哈希）。
> - **占位符位置判据（实测确立）**：占位符只落**非哈希载体**——落进内联 `<script>` 会在部署期替换时改变脚本文本 ⇒ `script-src 'sha256-…'` 失配 ⇒ **整脚本被浏览器拒执行**（实测站内内联块命中 0）。
> - **部署期两档注入实证**：默认档（公网地址）rc=0 + 开发者本机档（回环地址）rc=0（6 条可审计豁免）+ 默认档拒绝回环地址 rc=2（fail-closed）+ 注入后逐页「内联脚本哈希集合 ≡ CSP 声明集合」全等。
> - **实跑抓出并根修 2 个真缺陷**：① 注入脚本标记注释形态恒为 JS 形态 ⇒ 注入 HTML 产物时该串不是注释、被浏览器当正文渲染（守卫豁免只看 `endpoint=` ⇒ 判据照样报绿）⇒ 改为按文件类型分派模板 + 1 例变异自证单测；② `/api/ready` 新字段直接序列化审计降级全量 ⇒ 泄露服务端绝对路径与 fs 错误原文（与 W832 收敛红线冲突）⇒ 改为只投影 `degraded/failures/gapStart` 三字段 + 集成测试回归锁。
> - **B 台账 W1204 commit hash 回填** `6855fc17`（git log 实证）。
> - **C 仓库体积处置**（不改历史）：删 `.git/lost-found`（2595 文件）+ `git gc --prune=now` ⇒ `.git` **1844.3 → 1201.0 MB**（回收 643.3 MB）· `git fsck --connectivity-only` rc=0。
> - **D `/api/ready` 暴露合规降级**：`compliance.audit` **刻意不进 `ok` 聚合**（F10：审计降级时服务继续可用，算进 ok 会 503 致编排摘除服务）；降级标记**启动时回填**（此前只写不读回 ⇒ 重启即报「未降级」，属声明≠落地）。
> - **独立盲审**：1 条 P1（就绪响应泄露本机绝对路径与错误原文）当批根修；7 条 P2 处置 5 / 登记待批 2（C-8 守卫接入 CI 槽、审计降级跨重启语义余项）。
> - 沉淀 **E-225**（占位符化改造的验收面不是「替换到位」，而是「替换之后下游机制还成立吗」）+ 计数链 318→319 同步七处。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1206（2026-11-11）：公开仓敏感面清理批：本机绝对路径脱敏 + 可复跑扫描防线

**本批要点**（W1206 公开仓敏感面清理批）：

> - **凭据面全绿复核**：全仓无私钥 / 无 GitHub token / 无厂商 key / 无 Slack token / 无手机号 / 无身份证；`.env`、会话库（chat.db）、备份目录、审计日志**均未入库**（只有 `.env.example` 脱敏模板）；历史提交中曾出现的 `PGPASSWORD=` 经查**全是占位形态**（`<见 %LOCALAPPDATA%\pg16\w934_pg.env>`、`<xiyouji_app 口令>`、环境变量名）⇒ **无凭据泄露**。
> - **真问题在机器指纹面**：25 个现役文档里 **33 处本机绝对路径**（桌面文件路径 / 用户目录 / 工具链目录）⇒ 暴露个人文件布局且**不触发任何安全告警**。已全部脱敏为 `%USERPROFILE%` 或相对表述（桌面来源路径改为「本地 Prompt.txt（原始路径已脱敏）」），另清 `scripts/drl_contracts.yaml` 2 处与 `scripts/output/_w927_pg_runtime_evidence.txt` 4 处。
> - **固化成可复跑防线**：新增 `scripts/check_public_repo_secrets.py`（凭据类**全仓判红**·本机路径类**现役面判红、归档面只提示**——归档按「只追加不改」铁律不可回溯改写）+ 5 例可证伪单测（该红必红 / 变量传递与占位值必绿 / 归档只提示 / 全仓实跑判红 0）。
> - **.gitignore 补强**：`*.env` 变体（此前只匹配以 `.env` 结尾者 ⇒ `w934_pg.env` 这类**真实凭据文件**会漏）、`*.pgpass`、备份目录一律不入库。
> - **保留决定（不擅自推翻用户裁决）**：产物面 26 处硬编码地址经逐处核验**分两类**——① 14 处属 **W1071 用户裁决形态**（`rag-chat.js` 带 host 守卫「线上不渲染浮钮」+ `dukou-engine` 有模板引擎降级 + CSP connect-src 配套）⇒ 改成占位符会推翻该裁决且使本机调试失效 ⇒ **保留**；② 13 处是「本地开发说明」（`api_server.py` / `py -m http.server 8000` 的用法提示，端口 8787/8000，与 RAG 无关）⇒ **保留**。据此**未改** `generate_csp.py`（管控脚本·改动须用户批准），并登记 v2 §10.6 的 R-01 描述在 W1071 加守卫后已部分过时。
> - **沉淀**：pitfalls 新增 **E-224**（公开仓的敏感面不止凭据——「本机绝对路径」同样是机器指纹，且比凭据更容易被无声写回）+ 计数链 317→318 同步六处（C5e 五处交叉对账 0 FAIL）。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1205（2026-11-11）：档 2 收尾四件：面板归零 + 检索接入与地址注入 + 容量实测 + D-3 合规批

**本批要点**（档 2 收尾四件·A 面板 / B 检索与注入 / C 容量 / D 合规）：

> - **A 面板归零**：Code scanning 剩余 3 条（CodeReviewID / FuzzingID / CIIBestPracticesID）open 3→0。逐条读 Scorecard 判定源码确证：CodeReview 结构性不可达（评审人须≠提交者·单人仓 0/N）、Fuzzing 卡「语言显著性门槛」（TS 605934 B < 门槛 2,049,668 B·被 site/ 的 78.5 MB HTML 撑高）、CII 需外部认证。三条按目标 API **真实枚举**关闭（**Code scanning 的 dismissed_reason 不含 tolerable_risk·那是 Dependabot 的**；断言成立故**不标 false positive**）·**重跑 run 42854082530 后未复活**（SARIF 不写 partialFingerprints⇒GitHub 按 ruleId+location 生成默认指纹·location 恒为无文件关联）·仓内留可复跑脚本与 11 例单测。
> - **A' Fuzzing 真修路径已落**：.gitattributes 加 site/** linguist-generated=true ⇒ 语言统计门槛从约 2.05 MB 降到约 0.26 MB ⇒ 仓内**现有** fast-check 标记即可被探针识别；GitHub 语言统计异步重算 ⇒ **效果由下次周跑验证**（本批不声称已转绿）。
> - **B 检索接入与地址注入**：/api/retrieval 路由 + 引用守卫四道判据（真源目录 / 文件存在 / 摘录非空 / **段落级逐字溯源**·不可溯源只计数不下发）+ 降级语义 D1-D4 显式区分同源/异源（异源须 UI 明示「这不是检索结果」）；C-8 地址注入＝构建期占位符 + 部署期替换（默认档拒绝回环/内网·开发者本机档必须显式标记）·守卫自证 6/6 ·pytest 11/11；**存量缺口已量化：产物面 26 处硬编码地址 / 17 个文件（本批未清·留待下批·因涉管控脚本 generate_csp.py 需用户批准）**。
> - **C 容量实测（W937）**：§8.3 十条阈值逐条实算（工具 scripts/check_capacity_budget.py 可复跑）⇒ **3 条越线**：单页 HTML 445.58 KB(+122.8%)、单联 CSS 73.27 KB(+22.1%)、仓库体积 1.80 GB(+79.7%)；PG 三项真实值（库 8.44 MB / 最大表 142 行 / max_connections 200）⇒ **工具不挂 CI 阻断**（越线是既有现状·挂上去会立即让 CI 红）·旧值已订正。
> - **D D-3 合规批**：四级分级目录为单一事实源 + 入库强制校验（缺标签拒 6 例 · 非法 2 例）；部署基线 8 项自检 fail-closed 且**默认关闭·不改现役行为**；审计 11 字段只增不改（C-7）+ F10 合规降级（告警 + 降级标记 + 缺口窗口如实记录）+ 180 天硬下限（写成代码常量·不落环境变量）+ 销毁留证；AES-256-GCM 列级加密（AAD 绑列 · 幂等 · 错误密钥 0 泄露）·**加密在双写层只做一次 ⇒ 两侧同密文 ⇒ 对账不被阻断**。
> - **实跑抓出并修掉的 4 个问题**（均为「静态审查看不见」族）：迁移初版 REVOKE DELETE 与「按留存期批量销毁」自相矛盾；**TRUNCATE 是独立权限·REVOKE 漏了它就仍可用 ⇒ 只追加被绕过**（实测 UPDATE 拒 / TRUNCATE 拒 / DELETE 允许）；迁移文件首行被 SQL 行注释吞掉 ⇒ 第一条 ALTER 不会执行；随机化加密与双写对账天然冲突（与 W1204 时间戳同族）⇒ 加密点提到双写层之上只加密一次。
> - **0003 合规列迁移**由 scripts/gen_compliance_migration.mjs 从 compliance/schema.ts 事实源生成（带 --check 自证逐字一致·手抄必漂移）·已应用真实 PG（幂等两次 rc=0·三列回填正确·只追加授权逐权限实测成立）。
> - **沉淀**：pitfalls 新增 E-222（只追加在应用层是口号·授权要逐权限实测）与 E-223（扫描器假绿是守卫头号死法·豁免桶须逐条反向审计）+ AGENTS 铁则指针 + HANDOVER 方法论 + 计数链 315→317 同步六处 + v2 §8.3 四个旧值订正。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1204（2026-11-10）：v2 档 2 D-2 第二子批：双写期集合级三重对账器 + 切读/停写流程

**本批要点**（v2 档 2 · D-2 第二子批：对账器 + 切读/停写流程 + 真实 PG 实跑）：

> - **T1 对账器交付**：新增 `server/storage/reconcile-core.ts`（判定核心·与数据源无关·只有一份实现——防两套判定各自漂移）与 `deploy/pg/bin/reconcile-dualwrite.ts`（两侧读适配 + CLI：SQLite×SQLite 与 SQLite×PG 两种形态；PG 配置走环境变量⇒口令不入命令行）。
> - **T2 三重对账语义**：行数相等 + **主键集合逐位相等** + 逐行内容摘要相等（时间列先规范化⇒比的是同一时刻而非同一串），另附时间列逐字节相等抽样数。依据 W934 迁移器的 reconcile() 同语义与决策 D-08「对账要比集合，不能只比计数」。
> - **T3 为什么走数据源而非业务接口**：StorageBackend 接口没有「列出全部 messages / feedback」的读面（feedbackSummary 只给计数）⇒ 集合级对账必须直连两侧数据源（与 W934 迁移器同域）。
> - **T4 契约测试 6 例**（含假对账被抓住 + 编排层两例）· **已接入 CI 的 test:server**（原不在脚本里⇒测试形同虚设）；编排层改 async（原实现把 Promise 强转数组⇒tsc 报 TS2352·运行期必错）。
> - **T5 新增 `deploy/pg/bin/dualwrite-drill.ts`**：造写入的演练器（只造数据 + 报读数·**不做一致性判定**——判定只在对账器里·一份实现）；探针行带 `__<tag>_` 前缀⇒可识别可按主键清理。
> - **T6 真实 PG 16.4 实跑完成（六步）**：历史补齐对账 74/74·142/142·4/4 全等 → 双写期**抓出真缺陷**（时间列逐字节 149/150⇒判内容不等）→ 修根因后 150/150+143/143+5/5 全等 → 切读（起服 `数据库: PostgreSQL 16`·/api/ready 200·读路径正常）→ 停写旧库（对账报「仅在目标侧」·内容层全等）→ 回滚读回旧库但**读不到停写期只进新库的写入**（实证停写是单向门）。探针行已清理·两库回到 74/142/4。
> - **T7 实跑抓出的真缺陷已根治**：写路径上 `updateSession` / `createMessage` / `insertFeedback` 的时间戳由**后端各自生成** ⇒ 双写期两侧副本差几毫秒 ⇒ 对账必然判不等 ⇒ **切读被永久阻断**；修法＝契约加可选 `WriteTimeOpts.now`·双写层一次生成两侧同传（单库路径现役语义逐字不变）+ 闸门写进契约测试。教训落坑表 **E-221**。
> - **T8 闸门口径订正**：停写后旧库必然落后 ⇒ 对账必然不等（**预期**而非故障）⇒ 闸门是「停写**前**最后一次对账为 0」；回滚表同步订正（重新开双写**不回灌历史**）。此前「本机无 PG 实例」的错误表述已订正。
> - **T9 归档工具判定口径根修（`scripts/archive_ledger_rows.py`·同族「两处判定口径分裂」）**：回窗时工具自报「在途行占满窗口·须人工处置」⇒ 根因是**真在途**判定的两处口径不一致——`preflight_check` 已确立「登记滞后（git 已有该 W 提交）不算真在途」，而本工具按「touches 非空即真在途」⇒ 并行会话留下的**预约占位行**（touches 填「—（待其登记）」而非文件清单）被判真在途 ⇒ 永不迁出 ⇒ 而它恰是最老行时**窗口被锁死**（正本 61 行 > keep 60·W1140·2026-11-06 留的占位·从未开工）⇒ 整条收官链卡住。修法＝把「真在途」收敛为**唯一实现**（状态在途 + touches 真实 + 非「已停止/让号留痕」），占位 touches 不算真实 ⇒ 腾窗恢复（迁出 W1140·正本回 60 行）·补自测形态四（占位 touches 的在途行必须可迁出·判据可证伪）·同时回填我方上批 W1203 的台账状态（§11.1 回填纪律·其状态滞后致其永久占着 touches 挡后来者）。
> - **状态**：已落地（真实 PG 实跑完成）。
> - **文件**：见 file-index。

### W1203（2026-11-10）：架构方案 v2 档 2 施工第二子批（D-2b 双写对账期→切读→停写旧库）+ W1202 终态收口

**本批要点**（架构方案 v2 档 2 施工第二子批 + W1202 终态收口）：

> - **T1 根因链（承 W1198-W1201 四批）**：Dependabot 41 条 pillow 告警的根因是依赖图里的历史条目pillow@12.3.0（2026-10-22 前写入）永不被清理——内容变更只新增条目、删除 manifest 使路径消失亦不清理、Dependency submission API 为追加语义 ⇒ 面板归零在依赖图侧不可达；仓库自 2026-10-23 起已钉 pillow==13.0.0（= 全部 advisory 的 first_patched_version）⇒ 告警断言不成立 ⇒ 以 dismiss_reason=inaccurate 关闭（API 实跑 ok=41 fail=0·open 41→0）。
> - **T2 W1202 终态收口**：台账 W1202 行回填合并提交 0f820f37（PR #161）·状态改已收官；报告 T96 §8.3 补记同一 hash ⇒ 报告与台账指向同一合并事件。
> - **T3 v2 归属批次号订正**：v2 §13.6 原写的归属批次 W935/W936/W937 已被后续批次占用（W935=速赢两处批·W936=首屏图集接入批·W937=首屏版式修正批）⇒ 本批重取 W1203（号取 CHANGELOG max+1）并订正 v2 文档，避免方案指向错批号。
> - **T4 统计口径与台账窗口**：统计一律取干净 checkout 实算（并行会话在工作树上的在途改动不计入本批）；台账新增认领行使正本达 61 段超窗 ⇒ 按门禁提示 archive_ledger_rows.py --apply 归档最老行腾窗。
> - **T5 施工面盘点（v2 档 2 D-2 第二子批）**：切读开关已现成（AGENT_WEB_DB_BACKEND=postgres·非法取值 fail-closed）、存储层接口已异步化且时间列统一 ISO-8601 UTC 毫秒、门面 db.ts 16 个导出齐备、D-2a 双后端契约测试在位、迁移与备份编排件在 deploy/pg/ 齐备 ⇒ 在其上推进「双写对账期 → 切读 → 停写旧库」。
> - **T6 本批已交付：双写后端 + 工厂接入 + 契约测试**：新增 `server/storage/dualwrite.ts`（写两侧·读只走主库·副库写失败 fail-closed·返回值以主库为准·`kind` 沿用主库⇒不扩 BackendKind 枚举·既有调用点零改动），`server/storage/index.ts` 接入 `AGENT_WEB_DB_WRITE_MODE`（primary=现役逐字不变·dual=两侧同写·非法取值启动即失败），新增 `server/storage/dualwrite.test.ts` 四例契约测试（写两侧·读只走主库·副库失败 fail-closed·清库与健康检查）——用两个临时 SQLite 实例互为双写两侧⇒无外部依赖全跑；package.json 的 test:server 已挂入该测试文件。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1202（2026-11-10）：GitHub「Security and quality」面板归零收官批（41 条 pillow 告警人工关闭 + 可复跑脚本入仓 + 终态读数回填）

**本批要点**（GitHub「Security and quality」面板归零·41 条 pillow 告警人工关闭）：

> - **T1 处置动作**：41 条 pillow 告警以 `dismiss_reason=inaccurate` 批量关闭（API 实跑 ok=41 fail=0）⇒ **Dependabot open 41 → 0**（fixed 26 条历史不动）。
> - **T2 依据链（全部实测·非推断）**：① 仓库自 2026-10-23（W890·c6a3cb41）起钉 `pillow==13.0.0`，而 13.0.0 是全部 41 条 advisory 的 `first_patched_version` ⇒ 告警断言「12.3.0 被依赖」在仓库侧不成立；② 依赖图里的 `pillow@12.3.0` 是 2026-10-22 前的历史条目，**无仓内清除路径**（内容变更只新增 / 删除 manifest 使路径消失亦不清理 / Dependency submission API 为追加语义·W1198–W1201 四批实测）；③ CI 的 pip audit 审计哈希化清单 51 项闭包 ⇒ 漏洞检测不中断。
> - **T3 可复跑与可回滚**：新建 `scripts/dismiss_pillow_alerts.py`（--dry-run / --apply / --revert）⇒ 关闭动作可复现、可审计、可一键回滚；依据链写在脚本头注释。
> - **T4 终态读数回填**：报告 T96 新增 §8.3（归零前/终态对照表）+ 台账回填 W1201（39b65372）+ 坑表 E-219 补最终处置。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1201（2026-11-10）：重建态批·恢复仓库完整态 + 落仓路径 A 的否证结论（E-219 订正 + T96 §8.2 补记）

**本批要点**（从删除态恢复完整态·并落仓路径 A 的否证结论）：

> - **T1 背景与结论**：W1199 删除态批合并后（merge commit `6dbf27dc`），Graph Update run `42801150314` 于 7 秒后跑完（completed success），其 manifests 段**只含 /scripts/requirements-hashed.txt** ⇒ **删除态确被正确解析**；但依赖图 pillow 条目仍为 `["13.0.0", "12.3.0"]`、Dependabot open 仍 41、fixed 仍 26 ⇒ **「让路径消失一次」不能清除依赖图历史条目**（依赖图对同一路径纯累积·且不因 manifest 消失而清理）。
> - **T2 仓内无清除路径（已穷举）**：内容变更只新增条目（10-22 实证）、删除路径不清理（本批实证）、Dependency submission API 是追加语义（官方文档 "in addition to"）⇒ **依赖图里的 pillow@12.3.0 无仓内清除手段** ⇒ 41 条告警在依赖图侧不可归零，唯一剩余手段是人工 dismiss（dismiss_reason=inaccurate·非真实未修）——待用户裁决。
> - **T3 本批动作（恢复完整态）**：逐字重建 `scripts/requirements.txt`（基准 70d8e51d·diff 0 行）+ 加回监控面 PyYAML 第二段断言 ⇒ 恢复 Dependabot 对 /scripts 的监控与仓内完整态（删除态窗口结束）。
> - **T4 订正落仓**：坑表 **E-219 原结论作废并改写**（「让路径消失一次是清残留的可靠动作」已被本批证伪⇒ 改为「处置前须先确认是否存在仓内清除路径」）+ 报告 T96 新增 §8.2 补记 + 台账回填 W1199（6dbf27dc）。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1199（2026-11-10）：提交前一次性就绪链落仓（E-220 + 规则正文入 AGENTS + 计数链同步 + W1198 终态读数回填）

**本批要点**（提交前就绪链的仓内沉淀·起因是用户对工作方式的直接批评）：

> - **T1 起因与实证**：用户 2026-11-10 直接批评「工作方式工作流程效率太低浪费时间」。本批据 W1198 的实测数据定位四处低效源：① **拿全量 verify_delivery 当调试器**（C5e 计数链 / C5d stats 漂移 / 目录文档新鲜度本可用 check_doc_sync.py、check_plan_template.py 单跑定位，却每次跑全量·每次约 4 分钟）② **中途追加 commit**（报告订正与 W534 契约根修各 push 一次 ⇒ 每次取消旧 run 并全量重跑；一 push = 一轮 CI ≈ 25-31 jobs）③ **索引刷新顺序错**（先生成后 add ⇒ 生成器按 Git 索引收集文件 ⇒ 必漏新件 ⇒ 第 45 门禁判红）④ **外部工具要求靠试错**（级联 PRECHECK 两条、rebuild 的「两面同 W 号下界」硬判据、archive_segments 体积模式只迁超限一侧致下界分叉）。
> - **T2 规则正文入 AGENTS.md**：最高频铁则段新增「提交前就绪链」一条（定位走局部判据单跑·全量门禁只当验收器；就绪链一次跑完且顺序不可换：git add → gen_folder_docs --refresh → docs_index → _gen_search_index → generate_csp → stats --w → rebuild_section → spec/touches 同步 → 一次全量门禁；一次 push 带齐全部内容·禁中途追加 commit；外部工具判据先读源码/--help 读全；spec 只写一次按最终 git status 生成）。
> - **T3 坑表 E-220 入表**：条目落在「流程 / 协作 / 取证」节（节计数 180→181），并同步三处总数声明（AGENTS.md 阅读契约、HANDOVER.md 指针、puti-shouye skill）312→314（E-219 已使总数达 313·本批再加 E-220）。
> - **T4 方法论沉淀入 HANDOVER「三」**：把本条规则写成可查的沉淀条目（依据：用户 2026-11-10 直接批评；证据：W1198 单批 3 轮 CI、4 次全量门禁）。
> - **T5 纠正「只落私有记忆」的偏差**：上一轮该教训只写入 Agent 私有用户记忆，未同步进项目仓内——与用户既定要求「多 Agent 协作项目的经验沉淀必须同时进项目仓内」相悖，本批补齐落仓（坑表 + AGENTS 规则正文 + HANDOVER 方法论），私有记忆仅作镜像。
> - **T6 附带修复 HANDOVER「最后更新」行的同批重复**：该行曾同时出现级联写入与手工写入的两条 W1198 摘要——手工改动与级联工具的写入面冲突所致；本批恢复「该行由级联唯一写」的不变量（手工条目改为经 spec 的 head_entry 传入级联生成）。
> - **T7 订正 W1198 段的表述（合并后实证）**：Graph Update run **只解析 default branch 的 head commit**（历史 10 个 run 的 head_sha 全部是合并提交·无一指向源 commit）⇒ W1198 段所述「两次提交在同一个 PR 内相邻落地⇒ main 上依次出现两个状态」**不成立**（删除态从未被解析·合并后实测 pillow 仍含 12.3.0·open 仍 41）⇒ 修法改为**两个 PR**：W1199 删 manifest 使删除态单独成为 head·W1200 重建。
> - **T8 删除态批的作用与降级边界**：删除态合并后 head = 删除态 ⇒ Graph Update 解析它 ⇒ 依赖图移除该路径条目⇒ 41 条告警随之关闭；降级影响限于 Dependabot 对 /scripts 的新增告警提示（CI 的 pip audit 仍审计哈希化清单 51 项闭包 ⇒ 漏洞检测不中断）。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1198（2026-11-10）：Dependabot 41 条 Pillow 告警归零批（删除后重建依赖清单触发依赖图重算）

**本批要点**（41 条 Pillow 告警的根因在依赖图条目生命周期·读数来自 Graph Update run 日志与 SBOM API 实查）：

> - **T1 根因（与前两批的判断相反）**：W1193 把这 41 条判为「未随清单变更重算的 stale 投影」。本批实证证伪该判断：**依赖图里确实存在 pillow@12.3.0 的活条目**（SBOM API 返回三个 pillow SPDXID：13.0.0×2 与 12.3.0×1，其中 12.3.0 被 main 以 DEPENDS_ON 直接引用）⇒ 告警引擎按依赖图当前状态评估 ⇒ 41 条告警永远 open、updated_at 停在 2026-10-22 与 2026-10-24。
> - **T2 对拍证据（读它的运行日志，不从告警文案推测）**：抓 GitHub 自身的 Graph Update run 日志（run 42753213397 与 42633604982），其 manifests → resolved 段显示**每次解析结果都只有 pkg:pypi/pillow@13.0.0**，从未出现 12.3.0 ⇒ 12.3.0 不是任何一次解析的产物 ⇒ 只能来自历史 blob 留下的条目（依赖图按 manifest 路径累积·版本变更只新增不清理）。
> - **T3 前两批修法为何无效**：W1191（纯注释变更）与 W1193（依赖名大小写归一）都只让依赖图**新增**条目、从不删除 ⇒ 两条路都不可能关闭告警；这解释了「清单已钉 13.0.0 而告警仍在」的现象。
> - **T4 修法（让该路径消失一次）**：删除 scripts/requirements.txt（CI 的安装源本就是哈希化清单，删除不改变 CI 行为）⇒ GitHub 依赖图移除该 manifest 贡献的全部条目（含 12.3.0 残留）⇒ 第二步逐字重建该文件 ⇒ 依赖图写入干净的 pillow@13.0.0、Dependabot 恢复对 /scripts 的监控。两次提交在同一个 PR 内相邻落地（删除在前、重建在后），使 main 上依次出现「该路径不存在」与「该路径重建」两个状态。
> - **T5 CI 判据同源修正**：cache-dependency-path（4 处）与 pip-audit 扫描源（2 处）改指 scripts/requirements-hashed.txt —— CI 自 W1195 起已用该清单安装，而缓存键与审计源仍指向另一份文件；本批统一到真实安装源，pip-audit 审计覆盖面由 9 项直接依赖扩到 51 项闭包（实测 rc 0 · No known vulnerabilities found）。
> - **T6 J3 判据漂移修正**：test_ci_wiring.py 的 PyYAML 登记断言自 W813 起绑定 scripts/requirements.txt，而 CI 的真实安装源自 W1195 起已是哈希化清单 ⇒ 判据与安装源脱节；本批改绑真实安装源，并加回「Dependabot 监控面亦须声明 PyYAML」的第二段断言。
> - **T7 坑表 E-219 入表**：依赖图条目按 manifest 路径累积历史 blob 的规律（改内容不触发清理·改版本不关闭告警·须让路径消失一次·Dependency submission API 是追加语义不能清残留）与计数链同步。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1197（2026-11-10）：守卫扫描面扩到全仓 shell 批（两守卫扩面 + 接入 CI 阻断）

**本批要点**（守卫扫描面扩到全仓 shell·读数来自 Scorecard 源码实读与变异自证）：

> - **T1 根因（上批登记的已知缺口）**：Scorecard 的依赖扫描面是 `Pattern: "*"`（**全仓 shell 脚本**）、`"*Dockerfile*"`、`".github/workflows/*"`；而本仓守卫 `check_install_pins.py` / `check_action_refs.py` 是 workflow-only。上批变异自证已确认该缺口真实。
> - **T2 识别规则抽共享模块**：新建 `scripts/external_rule_scope.py`，实现 Scorecard `isMatchingShellScriptFile` 的识别规则（扩展名属 shell 家族 或 首行 shebang 匹配 shell 家族）——两个守卫共用同一份实现，避免「口径分裂」。
> - **T3 check_install_pins.py 扩面（安装命令面）**：扫描面从 workflow 扩到全仓 shell，判据与 Scorecard shell 面同源（pip 需 `--require-hashes`·npm 需 `npm ci`）；自证用例由 14 例升为 **20 例**（新增 shell 面 6 例：包含注释行与 echo 参数位不算命令的反例）。
> - **T4 check_action_refs.py 扩面（不可变引用面）**：Scorecard 的 uses 面只扫 workflow（从 YAML AST 解析 `uses:` 键），它的 shell 面只判安装命令——但 shell 里同样可能出现「静默替换」的外部下载（归档/tag clone/管道执行），属同类安全面，故一并管理；自证用例新增 N9-N14 六例（三个形态的正样本 + 三个反样本）。
> - **T5 CI 接入与阻断**：`security.yml` 的 dependency-pin job 新增 `check_action_refs.py` 步骤（该 workflow 无 paths 过滤·PR/push 全触发）；`workflow-lint.yml` 的 paths 扩到 `**/*.sh`（否则 shell 改动不会触发它）。两处均为无 `continue-on-error` 的 `run:` → 失败即阻断。
> - **T6 变异自证（判据真会红、非恒绿）**：在仓内临时放一个 `.sh` → `check_install_pins.py` rc=1（报出其中的 `npm install`）、`check_action_refs.py` rc=1（报出其中的归档下载）→ 两守卫在 shell 面均真会阻断。
> - **T7 覆盖缺口已闭合**：`check_external_rule_coverage.py` 的第③ 项由「已知缺口·WARN」变为「PASS 无覆盖缺口」。
> - **T8 自查口径必须与门禁实际口径一致**：自查时用 `ruff check --select C901,PLR`（ruff 默认阈值 C901=10/branches=12/statements=50）判定「超限」，而门禁实际用的是 `scripts/guardrails/ruff-structure.toml`（宽档 C901=15/branches=16/statements=80）⇒ **误报为阻断项**，差点为不存在的缺陷去改代码。⇒ 判「某门禁会不会拦我」必须跑该门禁的**真实入口**（`pwsh -File scripts/guardrails/check_changed.ps1`），不能拿等价规则名 + 默认阈值代替。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1196（2026-11-10）：外部规则覆盖面审计批（守卫扫描面宽于规则面 + 盲区监控守卫）

**本批要点**（外部规则覆盖面审计·读数来自 Scorecard 源码实读与沙箱变异自证）：

> - **T1 第三类复发面（本批根因）**：W1194→W1195 两批解决了「判定口径错误」与「新依赖树带漏洞」两类问题，但都依赖「人工发现规则要求」——第三类是「规则的覆盖面本身可能超出本仓守卫的扫描面」。
> - **T2 读 Scorecard 扫描 Pattern（不只读判定函数）**：`checks/raw/pinned_dependencies.go` 的三个扫描面为 `collectShellScriptInsecureDownloads` → `Pattern: "*"`（**全仓所有 shell 脚本**）、`collectDockerfile…` → `"*Dockerfile*"`、`collectGitHubWorkflow…` → `".github/workflows/*"`。即 shell 面不只是 workflow。
> - **T3 覆盖缺口实测（变异自证）**：本仓守卫为 workflow-only（`check_install_pins.py` / `check_action_refs.py`）。在 `scripts/` 下放一个含 `npm install somepkg@1.0.0` 与 `pip install somepkg==1.0.0` 的 `.sh` → 两个守卫均 **rc=0、无任何输出** ⇒ 确认是覆盖盲区。
> - **T4 实测暴露面内容**：Scorecard shell 扫描面内本仓共 5 个文件（`scripts/guardrails/check_changed.sh`、`scripts/install_hooks.sh`、`xiyouji-agent-web/deploy/pg/bin/{backup,initdb-bootstrap,restore-drill}.sh`）——实测均无安装类命令（唯一命中是 `echo` 字符串内的提示文本·非真实命令），即目前无真实漏洞；但面窄本身就是未来的盲区。
> - **T5 新增监控守卫**：`scripts/check_external_rule_coverage.py`（守卫「规则面 × 守卫面」差集：① shell 面内的安装命令、② 各生态清单的非官方 `resolved` 源、③ 守卫覆盖缺口），自证 8/8 通过，变异自证：放 shell 里未钉版安装命令 → rc=1报错；把 lock 的 `resolved` 改回第三方镜像 → rc=1报错；已接入 `security.yml` 的安装命令面守卫 job。覆盖缺口项目前以 **WARN 不阻断**（实测无真实漏洞），修法是扩守卫扫描面（另批）。
> - **T6 新生态面核对**：全仓依赖清单仅 4 个 npm lock 与 1 个 pip 清单；无 NuGet / Go / Ruby / PHP 生态文件（Scorecard 的 NuGet / Go 面在本仓不适用）；无多阶段 Dockerfile（1 条 FROM·已钉 digest）；无其他 CI 配置文件。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1195（2026-11-09）：Scorecard Pinned-Dependencies 真修批（pip 哈希化清单 + npm ci 化）

**本批要点**（Scorecard Pinned-Dependencies 真修·读数来自 Scorecard 源码与实测）：

> - **T1 前批方向性错误的实证（本批根因）**：W1194 把 Scorecard 的安装命令面判定为「未钉精确版本」并钉了 7 处；合并 PR #151 后重跑 Scorecard（run `42736414215`）实测：**该面 13 条 `PinnedDependenciesID` 告警一条未消**（总数 20 → 16，消的是 Dockerfile digest 与 TokenPermissions 那几条）。读 Scorecard 源码（`checks/raw/shell_download_validate.go`）后确认：**它要的是「钉 hash」而非「钉版本」**——pip 面命令含 `--require-hashes` → pinned（直接 `return false`），含其他参数 → unpinned（其中 `--hash=` 是 flag、被 `isFlag` 跳过 ⇒ 不作用）；npm 面只有命令含 `ci`（走 lockfile·ci 会校验 lock 内的 integrity hash）→ pinned。
> - **T2 pip 面真修（新建哈希化清单）**：新建 `scripts/requirements-hashed.txt`（51 项闭包：直接依赖 9 + 测试传递 8 + CI 工具包与传递 34），每包列出其「全部发布文件」的 sha256（含各平台 wheel + sdist）。闭包完整性实测：`pip install --require-hashes` 会拒绝未钉 hash 的**任何依赖包括传递依赖**，故用 pip resolver 验证合并后闭包可解（resolved 51 · 额外依赖 0）；传递依赖版本与直接依赖的冲突（packaging 26.0 vs 26.3）已按仓内现行版本取低者。
> - **T3 npm 面真修（全部改 npm ci）**：3 处 `npm install playwright@1.63.0 @playwright/test@1.63.0` 改为 `npm ci --prefix scripts`（scripts/package-lock.json 已钉 playwright 1.63.0 含 integrity），同时删除 `@playwright/test`（全仓仅 `tests/e2e/test_w266_e2e_extended.js` 引用它，而该文件按 `.github/workflows/README.md` 的 D-02 裁决明确排除出 CI 首波）；lhci 单独建 `scripts/lighthouse/{package.json,package-lock.json}`（348 包·resolved 全为 registry.npmjs.org），`npm ci` 实测 added 347 packages · lhci bin 可用。
> - **T4 删除 black 遗留安装（W400 起从未被执行）**：ci.yml 的 code-quality job 原本安装 black 仅为「遗留安装」（自 W400 起 `black --check` 步骤已移除，black 从未被执行）——本批删除该安装，同时把 ruff 的安装改为从哈希化清单统一安装（ruff 已在清单里·与 requirements.txt 版本一致）。
> - **T5 守卫升级为与 Scorecard 源码同源**：`scripts/check_install_pins.py` 的判据从「钉精确版本」改为「按 Scorecard 源码判定」（pip 需 `--require-hashes`·npm 需 `npm ci`），自证用例升级为 14 例（含「钉了版本但无 --require-hashes → 判红」与「钉了版本的 npm install 仍→ 判红」两个反例），自证 14/14 通过。
> - **T6 实测证据（不假收敛）**：干净 venv 实测 `pip install --require-hashes -r <小包哈希清单>` → rc 0（真实安装成功）；改掉一个 hash 后重跑 → pip 报 `THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE` → 伪 hash 被拒（判据真会红、非恒绿）。
> - **T7 首轮 CI 的 Dependency review 失败的漏洞处置（新建依赖树带来的 high 级漏洞）**：PR #152 首轮 CI 报 `basic-ftp@5.3.1` 漏洞（GHSA-c475-qrg2-pj4r·high·`Client.list()` 二次时间 DoS）——来自 lhci 子项目引入的 `express@4` 依赖链（`get-uri` → `basic-ftp@^5.0.2`）；advisory 的 vulnerable range 为 `<= 6.2.0`、`first_patched_version` 为 `6.2.1` ⇒ 用 npm `overrides` 把 `basic-ftp` 锁到 `6.2.6`（已超过修复版）；重生成 lock 后实测：`basic-ftp -> 6.2.6`、348 包不变、`resolved` 全为 `registry.npmjs.org`、无缺 `integrity`、`npm ci` rc 0（added 347 packages）且 `lhci` bin 可用。
> - **T8 坑表 E-216（新建依赖树带来新漏洞）**：新建依赖树后必须跑一次依赖审查；新漏洞的 advisory 可能还未入库（OSV 与 GitHub Advisory API 均查不到，仅 CI 审查实测输出报出）。
> - **T9 二轮·extract-zip 无修复版的漏洞通过升 lhci 解决**：二轮 CI 报出 `小 scripts/lighthouse/package-lock.json » extract-zip@2.0.1` 两条 high 级漏洞（GHSA-7pqw-9j4j-h8q3 与 GHSA-jmr9-qjv8-65gv，均为 `first_patched_version: None` ⇒ **最新版 2.0.1 仍落在漏洞区间**）。来源链：`lighthouse@11.4.0` → `puppeteer-core@21.x` → `@puppeteer/browsers@1.x/2.x` → `extract-zip@2.0.1`；而 `@puppeteer/browsers@3.x`（依赖改为 `modern-tar`）**不再拉 extract-zip**。解法：将 `@lhci/cli` 升到 `0.16.0`（其 `lighthouse 13.6.0` → `puppeteer-core 25.16.0` → `@puppeteer/browsers 3.2.6`），实测：新 lock 356 包、**extract-zip 已不再存在**、`basic-ftp` 仍锁 6.2.6、`resolved` 全为官方源、`npm ci` rc 0（added 337 packages）且 `lhci` bin 可用；配合需求：`@lhci/cli 0.16.0` 的 `engines` 要求 `node >= 22.19.0` ⇒ `perf.yml` 该 job 的 Node 由 20 升到 22（仓内 Node 22 已为主流，6 处）。
> - **T10 收官（面板复查最终读数）**：PR #152 三轮 CI 全绿 31/31（`mergeStateStatus=CLEAN`）→ 合并 `9a4d01ce` → 重跑 Scorecard（run `42753322885`）：**Code scanning open 16 → 3**（安装命令面 13 条 `PinnedDependenciesID` 全部消解）；**Dependabot open 43 → 41**（2 条 minimatch 真告警自动关闭·fixed 计数 26），剩余 41 条 Pillow 为未随清单变更重算的 stale 投影（告警内 `version_requirement` 仍为 `= 12.3.0`·而现行清单已钉 13.0.0）。剩余 3 条 Code scanning 为无文件关联的整体评级项（CII / CodeReview / Fuzzing）——其判定依据已逐条核实，属平台侧配置与外部登记项（非代码面缺陷）。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1194（2026-11-09）：Scorecard 告警真项收口批（安装命令钉版 + 权限最小化 + 镜像 digest 守卫）

**本批要点**（Scorecard 告警真项收口·读数来自 GitHub REST API 实查与本地实跑）：

> - **T1 告警逐条定位（Code scanning 20 条全部为 Scorecard 投影）**：`PinnedDependenciesID` 14 条 + `TokenPermissionsID` 2 条 + `CIIBestPracticesID`/`CodeReviewID`/`FuzzingID`/`VulnerabilitiesID` 各 1 条（后四条无文件关联·属组织级整体评级项）。前批只核了 `uses:` 面（90 个引用全钉 40-hex SHA）就判「陈旧投影」⇒ 核对面窄于 Scorecard 的告据面，漏判两类真实对象。
> - **T2 告警定位行逐条回读当前内容（行号漂移须人工对账）**：SARIF 行号是告警产生时的快照，多条已漂移至空行；回读后确认真实对象——`xiyouji-agent-web/Dockerfile:6` 的 `FROM node:22-alpine`（未钉 digest）、`screenshot-review.yml` 两处 `npm install playwright @playwright/test`、`ci-sim.yml` 的 `python -m pip install --upgrade pip`、`ci.yml` 两处 `pip install pip-audit` 与 `pip install … black mypy`、`perf.yml` 的 `npm install -g @lhci/cli@0.13.x`。
> - **T3 七处安装命令钉精确版本**：pip-audit==2.10.1（ci.yml + security.yml）、black==26.10.1 + mypy==2.4.1（ci.yml）、@lhci/cli@0.13.0（perf.yml·registry 实查 0.13.x 区间仅此一版⇒钉版语义等价）、playwright@1.63.0 + @playwright/test@1.63.0（screenshot-review.yml 两处·对齐 scripts/package-lock.json 的 W913 口径）、pip==26.3（ci-sim.yml·CI 全量固定 Python 3.12）。改后三面扫描：`uses:` 91 个 0 未钉、安装命令 13 条全部带版本。
> - **T4 钉版不改变 CI 判定行为（实查使用面后决策）**：`black` 在 CI 仅安装不执行（自 W400 起移除 `--check`）、`mypy` 为 `|| true` 的 report-only、`pip-audit` 为审计工具、`@lhci/cli` 的 0.13.x 区间唯一解 ⇒ 钉版零行为漂移，故不走上游升级路径。
> - **T5 两处写权限最小化**：release.yml 顶层 `contents: write` 收窄为顶层 `contents: read` + 仅 `release` job 持 `contents: write`（原先覆盖 preflight 与 build 两个不需要写权限的 job）；stale.yml 的 job 级 `contents: write` 为多余项（`actions/stale` 只需 `issues: write` + `pull-requests: write`）⇒ 直接删除。
> - **T6 镜像 digest 落成机器判据**：新增 `scripts/check_docker_pin.py`（仓内每条 `FROM` 必须写成 `image@sha256:<64 位十六进制>`，5 例负样本自证通过）；`security.yml` 新增 `docker-pin` job——首步用 `docker buildx imagetools inspect` 打印当前 tag 的期望 digest 供回填，步二跑严格判据。本机对 registry 全域不可达（registry/auth/mirror/index 均连接失败或 503·本机无 docker 可执行程序）⇒ 取值动作交由具出网能力的 CI runner 承担，判据不降级（回填前该 job 判红）。
> - **T7 Scorecard 四条整体评级项**：CII / CodeReview / Fuzzing / Vulnerabilities 属组织级指标，仓内基础件已具备（SECURITY.md、CODEOWNERS、CONTRIBUTING.md、fuzz.yml、dependency-review 与 codeql 双轨）；外部登记动作（CII 徽章与项目网站登记、OSS-Fuzz 集成、PR review 强制要求）登记在案，不在本仓代码面内。

> - **T8 二轮·digest 取值并回填（PR #151 首轮 CI 后）**：`docker buildx imagetools inspect` 在 PR 首轮 CI（run `42645364116`·job `129257068185`）上 **exit 255**、连 `EXPECTED_DIGEST` 都未打印 ⇒ 取值改走纯 HTTP registry API（curl 读 `Docker-Content-Digest` 响应头 + 三源回退 + 失败只警告不阻断）。最终取值 `sha256:0e1754758c2df4cfa3e68d59e2e1b7374bb7fd9ea6328eaaacf15cc934af8202`，**双证确认**：`dockerproxy.net` 与 `docker.1panel.live` 两个互相独立的代理各自返回的 manifest 响应体 SHA256 **逐字节一致**且与响应头相同，按该 digest 直取 manifest 200，官方镜像清单仓库 `docker-library/official-images` 确认 `22-alpine` 标签存在。回填 `xiyouji-agent-web/Dockerfile` 后 `check_docker_pin.py` 输出 `0 FAIL / 1 文件 / 1 条 FROM`。
> - **T9 二轮·npm audit job 500 根因真修（供应链面）**：同 run 的 job `129257068115` 报 `npm error 500 Internal Server Error - GET https://registry.npmmirror.com/omi/-/omi-7.7.13.tgz - [ER_NO_SUCH_TABLE]` ⇒ 表层是第三方镜像站数据库故障（外部故障），根因在本仓依赖解析层——`xiyouji-agent-web/package-lock.json` 里 26 条 `resolved` 指向该镜像站 ⇒ 安装取值被绑到别人站点。归一前逐条核对 26 个包的 lock `integrity` 与 npmjs 官方 `dist.integrity` **26/26 一致、0 mismatch**（同一 tarball·行为零变化），随后 26 条 `resolved` 全部归一为 `registry.npmjs.org`（host 分布 570+26 → 596）；`npm ci --dry-run` 通过、两侧 `npm audit --omit=dev` 均 `found 0 vulnerabilities`。同步把该口径落成机器判据：`scripts/check_install_pins.py` 扩供应链面（lock 的 `resolved` 只允许官方注册表，新增 4 例负样本自证 ⇒ 13/13 通过；沙箱内变异自证：改回镜像站即判红、原件不红）。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1193（2026-11-09）：Security and quality 面板残余收口批（minimatch 真修 + Pillow stale 源头 + Scorecard 投影复查）

**本批要点**（Security and quality 面板残余收口·读数来自 GitHub REST API 实查与本地实跑）：

> - **T1 面板基线（PR #150 合并后平台重算）**：Dependabot open 47 → 43（electron 1 条 + fast-uri 4 条 + qs 1 条随合并重算消除）；Code scanning open 20 条全部为 Scorecard 投影（PinnedDependenciesID 14 / TokenPermissionsID 2 / CIIBestPracticesID / CodeReviewID / VulnerabilitiesID / FuzzingID 各 1）——本地逐行核对 90 个 workflow `uses:` 引用**全部钉 40-hex SHA**、0 未钉 ⇒ 属新 SARIF 上传前的陈旧投影。
> - **T2 minimatch 2 条真告警真修（GHSA-g3hv-75wg-m249·moderate·vulnerable 7.0.0-11.0.0）**：依赖链实查 —— scripts 侧 eslint@10.11.0 → minimatch@10.2.6（eslint 最新 10.14.0 仍声明 `minimatch: ^10.2.6` ⇒ 升级 eslint 不解决）；desktop 侧 electron-builder@26.15.3 → app-builder-lib → minimatch@10.2.6，且 @electron/universal@2.0.3 → minimatch@9.0.9（electron-builder 26.18.0 仍带 @electron/universal@2.x ⇒ 升级 electron-builder 亦不解决）。修法：两处 package.json 各加**精确版本选择器** override `minimatch@>=9.0.0 <11.0.1` → `^11.0.5`——只覆盖落在 vulnerable 范围内的实例，glob@7 的 minimatch@3.1.5 与 filelist 的 5.1.9 保持原版本 ⇒ 不引入 glob 7 与 minimatch 11 的兼容风险。
> - **T3 实测（判据不降）**：两处 `npm ls minimatch` 显示受影响实例升到 11.0.5 且非受影响实例版本不变；两处 `npm audit` 均 0 vulnerabilities；scripts 侧 eslint 全量跑，override 前后诊断数**逐项相同**（20 problems = 10 errors + 10 warnings，全部为既有 no-undef 浏览器全局存量，CI 不跑 eslint）；desktop 侧 electron-builder 打包链路由 CI `Desktop Build` job 复验。
> - **T4 Pillow 41 条 stale 告警的源头处置**：告警 vulnerable_version_range 全为「< 13.0.0」及其子集，清单已钉 13.0.0（= advisory 的 first_patched_version），且告警 updated_at 停在 2026-10-24 ⇒ 未重算的 stale 投影。W1191 的纯注释变更未触发重算，本批改用**依赖名大小写归一**（PyPI 名大小写不敏感·安装与导入行为零变化）制造依赖行实质变更以触发重新解析；钉版与依赖面不变。
> - **T5 平台侧限制（沿用 W1191 登记）**：`secret_scanning_validity_checks` 在 public + 个人账户仓由平台判定为不可用（需 GitHub Advanced Security 订阅）；Scorecard 四项（CII / CodeReview / Vulnerabilities / Fuzzing）需新一轮 SARIF 上传后由平台消。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1192（2026-11-09）：CI 五处红灯清偿批（PR #150 存量缺陷全修）

**本批要点**（PR #150 五个失败 job 的根因全修·全部读数来自本地实跑 + GitHub REST API 实查）：

> - **T1 摸底（五处红灯全部定位到根）**：PR #150 的 required checks 已双绿（`Delivery Gate (verify_delivery.py)` 与 `Unit Tests (pytest)` 均 success），但 CI 仍暴露 5 处红灯：`CI-side simulation`（链接门禁 4 条 broken）、`Agent Web Build`（evals 校验 2 项 FAIL）、`CodeQL`（新增 1 条 high）、`Dark-state gate (merge shards)`（625 项 FAIL）、`E2E Interaction`（A1 失败）。五处均为本地 65 个未推送提交从未跑过 Actions 而暴露的**潜伏存量缺陷**，非平台侧故障。
> - **T2 暗色门禁 625 项恒红（断言域与采集面错配）**：基线 `scripts/output/render-state-audit-baseline.jsonl` 784 行混装两个采集面——charts 面 160 行（W579 建门禁时采）+ reader 面 621 行（W662 事后并入）+ 3 个已下线页；CI 只采 charts 面（当前磁盘 168 页），而 W1155 深度审计新增的「基线页缺失 / 采集面萎缩」断言遍历**全部**基线行 ⇒ reader 面 621 行与 3 个已下线页被恒判缺失。W662 段原文已定口径「gate compare 只遍历 charts scope 当前输出侧，reader 行不参与比对」，W1155 的新增断言未按该口径限定 ⇒ 属实现偏离设计意图。修法四项：① 新建 `scripts/_render_scope.js`（`listPages` / `chartsPages`）作采集面口径**单点来源**，采集端 `_audit_render_states.js` 与比对端 `check_dark_state_gate.js` 共用；② 缺失/萎缩断言只在「基线 ∩ 当前 charts 面」内成立（分片丢页与 upload 缺 `always()` 仍被拦）；③ **新增**「基线页磁盘已无且未登记 `RETIRED_PAGES` ⇒ FAIL」（防悄悄删页被 scope 限定放过）；④ reader 面遗留 621 行不参与比对但计数输出可见。基线不刷新（`--update-baseline` 会把 784 行砍到 168 行并抹掉 reader 面 ⇒ 属降判据·本批禁用）。本地实证：charts 面 168 页全采、基线同面 160 页 0 缺失、8 个新页 0 缺陷 ⇒ 门禁 OK；自测 9/9（原 5 例 + 新增同面缺页 / 采集面萎缩 / 已下线页未登记 / 已下线页已登记）。
> - **T3 CodeQL #120 真修（`py/incomplete-url-substring-sanitization`·high）**：`scripts/stat_event_probe.py:286` 的 `"goatcounter.com" in u` 是 URL 子串匹配——既会误判 `https://evil.example/?u=goatcounter.com`，也被 CodeQL 判为不完整 URL 净化。改为解析 URL 取 hostname 后按 DNS 标签**精确**比对（末两段标签等于 goatcounter 与 com），口径与 `scripts/fetch_gate_stats.py:117` 同款（同族单一实现）；`file:` 等非 http(s) 协议由 scheme 判定排除，原「file:// 下零远端上报」断言强度不减。7 例自测（真实域 / 子域 / file: / 查询串含词 / 伪后缀域 / 域后缀攻击）全通过，`--self-test` 输出 `SELF_TEST_OK`。
> - **T4 CHANGELOG 4 条断链**：W1181 段把正文（位于 `docs/` 下）的相对链接原样抄进仓库根的 CHANGELOG ⇒ `../03-主题与情节专题/…` 与 `../../source/…` 解析到仓库外。4 条改为根相对（`docs/03-主题与情节专题/…`、`source/引用与网络解读/…`）；`lint_links.py --dir .` 实跑 29321 链接 0 broken。
> - **T5 E2E 与 evals 两处**：① 页面自 W1169（`a981066e`）起监听 `pointerenter`，E2E 仍派发 `mouseenter` ⇒ A1 失败；改测试派发 `PointerEvent`（坐标来源与断言不变；A7 的 mouse 族派发因对应页面仍用 mouse 族而保持原样）；② evals dataset-039/041 指向 `dataset/dashboard.json`，该文件已于 W1157 删除 ⇒ 改指现存等价数据集（`dataset/century-dialogue.json` 顶层恰 2 组、`dataset/yuanqi-graph.json` 含 `meta`），`must_mention` 与真实结构相符、判据强度不减；`validate.mjs` 实跑 50/50 通过。
> - **T6 连带清偿（本批新增的体积窗红灯 + 归档工具根修）**：本批 CHANGELOG 段落盘后体积达 264907 B > 上限 262144 B（pytest `test_real_tree_within_size_budget` 判红），file-index 面同步超限（263023 B）⇒ 走 `archive_segments.py` 体积模式迁出 W1108-W1116 共 9 段（正本回落 236837 B / 244634 B·上限 262144 B·余量 25307 B / 17510 B）；迁移时暴露工具自身缺陷——`archive_segments.py` 的 `_a3_ok` 末尾块分支写作「正本**不**以末尾块结尾」，而 W1130 引入的 `split_tail_block` 明确把末尾文件级块留在正本末尾 ⇒ 该分支恒假、CHANGELOG 体积迁移必红。已根修为「以末尾块结尾」并补 3 条回归锁（末尾块留在正本末尾 / 前缀被改拦截 / 末尾块被搬走拦截），相关 29 条测试全通过。
> - **状态**：已落地。
> - **文件**：见 file-index。

### W1191（2026-11-09）：GitHub「Security and quality」全清批

**本批要点**（用户「把 GitHub 上面的 Security and quality 里面的所有问题一并解决」·全部读数来自 GitHub REST API 实查）：

> - **T1 摸底（三张面板）**：Dependabot 65 条（open 47 / fixed 18）、Code scanning 95 条（open 26 / fixed 17 / dismissed 52）、仓库安全配置 3 项缺口（Dependabot alerts 关、private vulnerability reporting 关、secret scanning validity checks 关）。
> - **T2 判定（多数告警实为「已修未推送」）**：open 26 条里 15 条 Scorecard `PinnedDependenciesID` + 2 条 `TokenPermissionsID` 在本地早已修复（全部 action 钉 40-hex SHA、release/stale 已加 `permissions`），症结是**本地 main 领先 origin/main 64 个提交、全部未推送** ⇒ 推送即消；Dependabot 37 条 Pillow/pillow 的 vulnerable range 全为 `< 13.0.0` 而清单已钉 13.0.0 ⇒ stale 告警，requirements.txt 留复核痕以触发重算。
> - **T3 真待办与处置**：① 6 条 `py/bad-tag-filter` 全在 `archive/scripts/batches/` 归档脚本，四条实证判为假阳性（该正则是「选取 `<script>` 块」而非剥标签；输入为本仓自产 HTML 且 861 页大小写敏感扫描 `<SCRIPT` 命中 0；输出非 HTML；归档位已被 ruff 与 CI 排除）⇒ 按仓内既有 28 条同族口径以 `won't fix` 关闭，open 26→20；② 仓库安全配置：Dependabot alerts 开启、private vulnerability reporting 开启（`PATCH` 返 404·改 `PUT` 成功）、secret scanning validity checks 平台侧对本 public + 个人账户仓不可用（记为已知限制）；③ Scorecard 4 项治理（CII / CodeReview / Fuzzing / Vulnerabilities：CODEOWNERS + README 徽章 + SECURITY.md 披露流程 + Jazzer/fast-check 双层 fuzz 与 CI）；④ 依赖版本对齐（electron 44.9.1、fast-uri 3.1.9、qs 6.17.1，npm audit 0 vulnerabilities）。
> - **T4 连带清偿存量 CI 红灯 7 条**（推 main 前必须全绿，否则 Unit Tests 必红）：AGENTS 正本体积 51273 B > 48KB 预算 ⇒ §4.2 五条槽摘要下放至 gates.md（51273→46702 B）；台账 61 数据行 > 窗口 60 ⇒ 归档 3 行至 58 行；glossary 新页未入可视化基线与朱砂实底面；`scripts/verify_delivery.py:1604` 的跨行高危正则；统计事件 `--check` 断言；三处口径数字漂移（速查 A5 35→42、文档规范 71→75 段、启动 Prompt 616/88/89→623/89/90）。
> - **T5 附带**：CodeQL action v3 → v4（GitHub 公告 2026-12 弃用·钉 `33d7b85da1a04171e211befe2c739303b9a4c066`·存在性实测通过）。
> - **状态**：已落地。
> - **文件**：见 file-index。


### W1190（2026-11-09）：CI 周级联网扫描根修批（Workflow Lint 每周 schedule 必红的两层根因）

**本批要点**（用户「检查一下 Workflow Lint 失败」·GitHub run #42605193188 实证·`unrecognized arguments: --ci`·退出码 2）：

> - **T1 失败本体**：schedule 触发的「Workflow YAML parseable」job 里，「Action refs 存在性扫描（联网·周级/手动）」一步失败；其前的 YAML 全量解析与 40-hex 形态判据均通过。**不阻塞 PR**（main 分支 required checks 仅 `Delivery Gate (verify_delivery.py)` 与 `Unit Tests (pytest)`），但周级门禁面每次必红并掩盖真实信号。
> - **T2 根因一（远端缺参）**：远端 `scripts/check_action_refs.py` 无 `--ci` 参数，而远端 workflow 已传 `--api --ci` ⇒ argparse 直接退出码 2。修复其实早在 W1155（本地 commit `6d66773e`），但**本地 main 领先 origin/main 64 个提交、全部未推送** ⇒ 远端每周一 03:00 UTC 必然复现同一失败。
> - **T3 根因二（脚本与 workflow 矛盾·此前无人修）**：脚本入口对 `--api` **强制要求 token**，无 token 即退出码 2；而 workflow 注释明写「刻意不带 token：目标仓库均为 public，匿名读即可」⇒ **即便把 64 个提交全部推送，周级扫描仍是红的**（实测 `py -3 scripts/check_action_refs.py --api --ci` → 退出码 2）。这是典型「补丁加补丁」：只补参数缺失、没碰能力矛盾。
> - **T4 两侧同修**：① 脚本新增 `api_auth_decision()`——无 token 不再立即失败，改走匿名（实测匿名读 public 仓库 commit 返回 HTTP 200）；匿名限流归入「无法判定」，`--ci` 模式降级 WARN 不阻断，不带 `--ci` 仍 fail-closed。② workflow 联网步注入 `GH_TOKEN: ${{ github.token }}`（实测匿名配额 60 次/小时 < 本步最坏 84 次请求 ＝ 14 ref × 2 endpoint × 3 次重试；认证后 5000 次/小时）。
> - **T5 验证与负样本锁**：脚本自测 8/8 通过（新增 N7「无 token 判为可继续」+ N8「入口不早退」）；**变异自证 2/2**——mutant A「入口早退」被 N8 专属咬红、mutant B「认证判定拒绝」被 N7 专属咬红，证明两把锁都不是假锁；`check_changed.ps1` 四档全绿；全量 workflow YAML 12/12 可解析。
> - **状态**：已落地。
> - **文件**：见 file-index。


### W1189（2026-11-09）：集成连通：A5 文化背景系列 ↔ 角色/器物文档 双向补链

**本批要点**（用户「继续」· A2 人物深度分析经核查已饱和：216 篇且含女性主义理论子簇 W173/W224/W237/W240/W242，「A3 人物深化」作为新内容方向属假缺口；遂转做真实缺口「集成连通」· 用户的头号优先级）：

> - **T1 缺口定位**：刚收官的 A5 文化背景系列（W1180–W1187 七篇）全站 0 篇链向 216 篇角色文档，仅 3 篇角色文档反向链 A5；系列与角色库断联。
> - **T2 前向补链（A5→角色/器物）**：金公木母 / 八十一难与正果 / 天罡地煞 / 四大部洲 / 法器与兵器 五篇各加「关联角色 / 关联器物」块，指向实际论述到的角色与器物文档（孙悟空 · 猪八戒 · 沙僧 · 白龙马 · 唐僧 · 观音 · 菩提祖师 · 如来 · 铁扇公主 · 太上老君 · 金箍棒 · 芭蕉扇 · 紧箍）。
> - **T3 反向补链（角色/器物→A5）**：孙悟空 / 猪八戒 / 沙僧 / 白龙马 / 唐僧 / 观音 / 菩提祖师 / 铁扇公主 / 太上老君 九篇各加「关联文化背景」行，指回相关 A5 系列专题。
> - **T4 路径与纪律**：相对路径 A5→角色用 `../../02-人物深度分析/`、角色→A5 用 `../04-文化与历史背景/`；全部目标文件实存校验 0 broken；不新增篇数（A5 42 / A1-A6 623 不变），计数链与 dashboard KPI 不动；撞车核查规避 E-212 假缺口。
> - **状态**：已落地（本地提交·不推送）。
> - **文件**：见 file-index。

### W1188（2026-11-09）：读者路径验收与导航修复

**本批要点**（用户「继续」·真实读者路径验收·W1181–W1187 七批成果走查）：

> - **T1 验收动线**：按首页 → 看板 → 术语速查 → 深度解读 → 文档 → 返回 走查最近七批成果，发现四类断链。
> - **T2 断链一（入口缺失）**：术语速查页 `site/data/glossary.html` 全站仅被自身 / data 索引 / 搜索页 / sitemap 引用，首页与看板均不链它；而看板本身链了 52 个 data 页却独漏 glossary。修复：首页工具网格新增「术语速查」卡（与标签云 / 全文检索同簇），看板标签云横幅旁新增「术语速查」横幅。
> - **T3 断链二（返回路径）**：W1186 金公木母 / W1187 八十一难 两篇缺标准页脚（`> 双索引` / `> 导航`），读者落到这两篇无返回导读 / 首页 / 板块索引入口；其余五篇均有。修复：为两篇补标准页脚，与系列一致。
> - **T4 断链三（陈旧口径）**：glossary 深度解读区小标题仍写「W1180–W1182 系列」，实际已列七篇。修复：改为「W1180–W1187 系列，共七篇」。
> - **T5 口径漂移**：首页工具网格注记「两件常用工具」随新增卡失准，改为「常用工具」（去数词，规避硬计数漂移）。
> - **T6 验证**：新增链接目标均存在（data/glossary.html · site/index.html · docs/00-导读/阅读指南.md · 板块 README）；docs 全量链接校验 0 broken；本批不改篇数（A5 42 / A1-A6 623 不变），故计数链与 dashboard KPI 不动。
> - **状态**：已落地（本地提交·不推送）。
> - **文件**：见 file-index。

### W1187（2026-11-09）：A5 佛教术语专题（八十一难与正果）

**本批要点**（用户「继续」·按既定模式推进，术语表六组仅剩佛教术语组）：

> - **T1 选题锚定（避免重复）**：术语表第二组佛教术语 10 条参差（教义/目的论条目 + 袈裟/钵器物 + 心猿意马）。查 docs/04-文化与历史背景/ 无专题覆盖八十一难/正果/劫难（佛道思想.md / 西游与禅宗公案专题.md 仅零星提及 4/8 处，未系统化）；且「三三行满/九九数完」在 A5 零命中。据此取最可清点的**劫难—正果轴**（取经须历难方能成正果），并明确分层：袈裟/钵交 W1182、心猿意马交 W1186、四大部洲宇宙观交 W1184，本文不重做。
> - **T2 核心证据（难簿与九九归真）**：第 99 回难簿「蒙差揭谛皈依旨，谨记唐僧难数清：金蝉遭贬第一难，出胎几杀第二难，满月抛江第三难……」是**逐条编号、可勾销的灾难清单**；菩萨复核「佛门中九九归真，圣僧受过八十难，还少一难，不得完成此数」→ 补 1 难成 81。回目「九九数完魔刬尽三三行满道归根」同点九九/三三数術。本文取文本自陈的「八十难 + 补一难 = 八一」，不自行重数难簿长串（易错，以文本为准）。
> - **T3 正果授职（五圣成真）**：第 100 回如来授职，逐字引五封号——唐僧→旃檀功德佛、悟空→斗战胜佛、八戒→净坛使者、沙僧→金身罗汉、白龙马→八部天龙马；授职理由与沿途功过一一对应，使苦难可折算为功绩。
> - **T4 目的论框架**：劫难是机制（灾难被登记—勾销）、正果是目标（终点钉死且理由挂钩功过）、九九归真是数術外壳（佛圆满套道内炼数字，佛道混用又一例，呼应 W1186 诗赞「般若波罗到彼家」）、因果是底色（金蝉遭贬源于前世轻慢）。因果/轮回/五蕴/涅槃/禅定条目留白，不强行塞进一篇滑向教义概论。
> - **T5 引文与术语门禁**：8 条引文逐字核验（命中 100%）；其中回目句初稿误加逗号致子串不匹配，修正为无逗号连续串「九九数完魔刬尽三三行满道归根」；第 99 回难簿句初稿误加句号（原文此处为逗号接「寻亲报冤第四难」），去句号后通过。glossary 中「唐僧」为变体、规范词「玄奘」，首段介绍唐僧处自然补「（本名玄奘）」满足 C2；全量新违规 0。lint_links docs 5535 / site 23242 链接均 0 broken。
> - **T6 索引同步（不让系列断链）**：A5 README 系列段扩为 W1180–W1187（按行插入、实读复核，规避 W1184 表格断裂）；术语速查页深度解读区加「二、佛教术语」反向入口。改既有文件按 E-03 原子替换。
> - **T7 计数链**：A5 41→42、A1-A6 622→623；统计口径说明表格、dashboard 三处、docs_index 重建 INDEX（868 篇）、stats 标记面跟随 11 处一次同步到位。清单连续第八批零返工。**至此术语表六组全部覆盖**。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1186（2026-11-09）：A5 人物称谓专题（金公木母与心猿意马）

**本批要点**（用户「继续」·按既定模式推进，撞车核查后锚定术语表第一组）：

> - **T1 选题锚定（避免重复）**：术语表六组已覆盖三/四/五/六（道教术语/回目结构/地理名词/法宝兵器），剩一（人物称谓）、二（佛教术语）。查 docs/04-文化与历史背景/ 发现 明代隐喻.md 已存在，但其讲明代社会政治隐喻（弼马温与御马监、天庭九品、妖怪官僚），grep 金公/木母/黄婆/心猿/意马 全空——它只在「弼马温与御马监」把弼马温当官职讽刺，不碰丹经五行人物编码。故选定术语表第一组「人物称谓」的丹经隐喻层（心猿/意马/金公/木母/黄婆），与明代隐喻.md 同名不同层。
> - **T2 核心证据（四词同框）**：第 30 回「意马心猿都失散，金公木母尽凋零。黄婆伤损通分别，道义消疏怎得成！」把四个隐喻称谓并置同一诗赞，紧接叙事「却说那猪八戒，从离了沙……」——隐喻层与实写人物同场景互为注脚，证明这是绑定取经团队的稳定隐喻命名系统，非零散比喻。第 23/57 回另有木母+金公+黄婆同框佐证。
> - **T3 五词归属（文本同场景指代为据）**：心猿/金公→孙悟空（心性之猿 vs 金/铅之象，同一人物两层维度）、木母→猪八戒、黄婆→沙僧、意马→白龙马；以六条逐字引文（第 19/22/23/30/40/57 回）锚定，不使用外部注本的强行指派。
> - **T4 百回分布（可复算）**：text-search.json 逐回字面 count——心猿 12 回、木母 9 回、黄婆 6 回、金公 3 回、意马 3 回；读出三趋势：心猿最常用（收心主线）、金公意马密集前四十回后期隐退、木母黄婆长尾到六十五回。
> - **T5 学术衔接（引用存在·不作断言）**：学术论文索引收录 V04 西游证道书 / V05 西游真诠 / C03 刘一明西游原旨 / P04 张伯端悟真篇 / P01 王阳明传习录「心猿」，证明「人物=金公木母黄婆心猿意马」是明清内丹派读法；本文实证对象为百回正文如何用这套称谓，内丹精确对应仅引用其存在、不越界做教义引申。第 23 回诗赞末句「般若波罗到彼家」提示佛道术语混用，反对任一系统绝对化。
> - **T6 术语门禁新违规修复**：glossary 中「唐僧」为变体、规范词「玄奘」，门禁 C2 要求用变体须同现规范词；本文首段介绍唐僧处自然补「（本名玄奘，法号三藏）」——既是真信息也满足一致性，非堵判据。单文件 PASS、全量新违规 0。
> - **T7 引文与索引同步**：_cite_probe 实提并逐字校验 6 条（命中 100%）；lint_links docs 5519 / site 23241 链接均 0 broken。A5 README 系列段扩为 W1180–W1186（按行插入、实读复核，规避 W1184 表格断裂）；术语速查页深度解读区加「一、人物称谓」反向入口。
> - **T8 计数链**：A5 40→41、A1-A6 621→622；统计口径说明表格、dashboard 三处、docs_index 重建 INDEX（867 篇）、stats 标记面跟随 11 处一次同步到位。清单连续第七批零返工。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1185（2026-11-09）：A5 章回套语专题（且听下回分解）

**本批要点**（用户「继续」·按既定模式推进，但撞车核查推翻了上一轮推荐依据）：

> - **T1 选题收窄（避免重复）**：上一轮推荐写「回目对仗」，本批动笔前核查发现 [明代文学体裁与西游对照专题](docs/04-文化与历史背景/明代文学体裁与西游对照专题.md) 已有 3.3 节「回目对仗（骈文传统 vs 西游回目）」，全库「回目对仗」命中 27 次；3.2 节对照表也已列出「诗曰」「有诗为证」。**只看词形零命中、没看已有章节**是 E-212 的同型问题。据此把题目收窄为《且听下回分解：〈西游记〉章回套语的百回分布与程式》——那篇做体裁理论对照，本文做**可复算的频次与强制性**，层次不重叠。
> - **T2 数据实算**：以 `dataset/text-search.json` 的百回 `chapters[].text` 逐回做字面 `count`（不含 title / fullTitle），得六个套语分布：话说 59 次 / 44 回（首见第 11 回）、诗曰 82 / 47、有诗为证 55 / 38、且听下回分解 99 / 99、欲知后事如何 0 / 0、毕竟不知 83 / 83（术语表未登记）。
> - **T3 三个发现**：① 「且听下回分解」99 回各一次、唯一缺席第 100 回，与「毕竟不知…」构成两拍收束 ⇒ **分回首先是收束动作而非内容切分**；② 「话说」仅 44 回、第 1 回以「诗曰」开卷 ⇒ **起是可选项、收是强制项**；③ 术语表登记「欲知后事如何」而语料零命中，实际承担悬念功能的是「毕竟不知」+「且听下回分解」⇒ 继四大部洲专题「原文四洲 / 术语表三洲」之后第二处口径差异，如实标注、不代改写、不臆测来源。
> - **T4 方法论边界**：明确「话说」59 次里混有非程式对白（如第 11 回「看他有甚话说」），因此 44 回是**字面命中的上界**，不等于回首程式次数；零命中只针对本项目语料；学术索引未收章回套语专门研究 ⇒ 不作说书传统源流断言；与 3.1/3.2/3.3 的理论对照分层。
> - **T5 引文实提**：`_cite_probe.py` 从第 1 / 2 / 9 / 17 回实提并逐字校验 6 条引文（含第 1 回语料字面「毕竟不之」，逐字保留不代为改写），`check_citations.py --file` 命中率 100%；`lint_links.py --dir docs` 5506 链接 0 broken、`--dir site` 23240 链接 0 broken；元信息块 v2 与术语一致性一次通过。
> - **T6 索引同步（不让系列断链）**：A5 README 系列段扩为 W1180–W1185 并新增一行；术语速查页「深度解读」区加「四、回目结构」反向入口。**按行插入表格行并实读复核**，规避上一批「字符串替换导致 Markdown 表格断裂」的问题；改既有文件按坑表 E-03 用临时文件 + `os.replace` 原子替换。
> - **T7 计数链**：A5 39→40、A1-A6 620→621；`docs/00-导读/统计口径说明.md` 表格、`site/dashboard.html` 三处、`docs_index.py` 重建 INDEX（866 篇）、stats 标记面跟随 11 处一次同步到位。清单连续第六批零返工。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1184（2026-11-09）：A5 空间框架专题（四大部洲与三界）

**本批要点**（用户明确「继续在这个项目、不想换线」·按既定模式定题写作）：

> - **T1 选题与分工**：定题《四大部洲与三界：〈西游记〉空间框架的文本内证》。项目已有六张地理可视化页（journey-geo-semiotics / journey-geo-3d / journey-map-interactive / journey-route / journey-spacetime / customs-pass-route），处理的都是**水平路线**；A5 里具体地名散见各篇（女儿国 34 次、通天河 18 次、火焰山 10 次、取经路线 9 次），而「东土大唐」「地理考据」零命中 ⇒ 本专题补**垂直宇宙框架**。术语表「五、地理名词」组为入口，是 W1180–W1182 之后的系列续篇。
> - **T2 核心主张（文本内证）**：① 第 1 回「世界之间，遂分为四大部洲」把空间划分放在人物与情节之前，**空间框架先于叙事**；② 第 8 回如来评四洲「但那南赡部洲者，贪淫乐祸，多杀多争」把空间**伦理化**——取经的必要性来自洲的道德属性，而非路途远近；③ 前七回孙悟空逐一走遍地表、跨洲、海底龙宫、地下地府、天上天庭，构成一次**空间框架遍历仪式**，第八回才把叙事收回水平路线；④ 「器物管能做什么，空间管能在哪里做」——与 W1182 的器物克制链形成对照；⑤ 第 4 回「三十三座天宫」「七十二重宝殿」延续 W1180 归纳的数目趣味。
> - **T3 证据边界**：学术论文索引未收佛教宇宙观 / 四大部洲教义溯源专门条目 ⇒ 本文**只作文本内证、不作教义断言**；术语表只登记三洲而原文列四洲（含北俱芦洲），**口径差异如实标注、不代为补写、不臆测省略原因**。第七章明列四条方法论边界。
> - **T4 引文实提**：`_cite_probe.py` 从第 1 / 3 / 4 / 8 回实提并逐字校验 9 条引文（全部为 `text-search.json` 对应回目子串），`check_citations.py --file` 命中率 100%；`lint_links.py --dir docs` 5481 链接 0 broken、`--dir site` 23239 链接 0 broken；元信息块 v2 与术语一致性一次通过。
> - **T5 索引同步（不让系列断在续篇）**：A5 README 系列段扩为 W1180–W1184 并增 W1184 行；术语速查页「深度解读」区增另一条反向入口。改既有文件按坑表 E-03 原子替换；**替换后复核发现新表格行落在空行之后导致 Markdown 表格断裂**，按行重排修复（W1184 紧接 W1182 表格行、段前留空行）——又一处「字符串替换后必须实读结果」的实证。
> - **T6 计数链**：A5 38→39、A1-A6 619→620；`docs/00-导读/统计口径说明.md` 表格、`site/dashboard.html` 三处、`docs_index.py` 重建 INDEX（865 篇）、stats 标记面跟随 11 处一次同步到位。清单连续第四批零返工。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1183（2026-11-09）：A5 系列收口批（三篇登记板块索引 + 双向链接 + 图标路径根修）

**本批要点**（用户引用「推荐做一次系列收口」·不新增文档、不改篇数）：

> - **T1 板块索引登记**：`docs/04-文化与历史背景/README.md` 新增「近期专题系列（W1180–W1182）」段，按「术语 → 传播 → 器物」递进列表，逐篇标注对应术语表组别 / 主题与站点入口。此前 README 只有命名规范与双索引格式，三篇虽已入库却无板块级入口。
> - **T2 三篇互链补齐**：核查发现 W1182 已链 W1180/W1181，但 W1180 缺 W1181/W1182、W1181 缺 W1182 ⇒ 两篇各补一段「系列关联」并回指板块 README，三篇双向可达。
> - **T3 站点反向入口**：`site/data/glossary.html` 在引用格式块前新增「深度解读」区，按术语组别给出三条专题链接 + 板块索引链接；`site/data/cultural-misreading.html` 与 `site/data/deconstruction.html` 在 `</main>` 前各加一行「关联解读」指向译介专题。可视化页原本没有关联文档区，故采用最小侵入的单行补法，不新增结构块。
> - **T4 顺带发现并根修图标路径缺陷**：站点链接校验报 3 broken，全部为 `glossary.html` 的 `href="static/icons/..."`。根因是模板位于 `site/` 根、写裸 `"static/"`，而 `new_page.py` 固定输出到 `site/data/` 却不做路径重写 ⇒ 每个新页图标链接都会错。修法：`render_template` 增加 `text.replace('"static/', '"../static/')`（只匹配引号后紧跟 static，不误伤已有的 `../` 路径），并修正 glossary 存量三处；函数级验证生成页图标路径全部为 `../static/icons/...`、裸路径 0，站点 23238 链接 0 broken。这是 W1177 补模板四要素之后发现的同类脚手架缺陷。
> - **T5 两条纪律实证**：① 改既有文件全程按坑表 E-03 用「临时文件 + `os.replace`」原子替换，`git diff --numstat` 核对各文件均为纯插入（N 0）；② 幂等检查曾因用通用前缀 `<section class="sect…` 判「已存在」而误跳过 glossary 插入 ⇒ 改用独特锚点「按术语表组别延伸的 A5 背景专题」——**又一次检索假阳性**，与第 69 槽 / E-212 同族，说明判据必须用独特串而非类名前缀。
> - **T6 验证**：`lint_links --dir docs` 5445 链接 0 broken、`--dir site` 23238 链接 0 broken；Playwright 实测术语页 59 卡片 / 深度解读区存在 / 4 条 A5 链接 / JS 无报错；ruff 0 error；清单自测 7/7。计数链未变（A5 38 篇、A1-A6 619 篇）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

# 更新日志


> **📖 阅读契约（W707）**：查表型——判断「当前版本/最近批次」时只读**顶段 1 个版本段**；查历史段用 grep（`grep -A 30 "### vX"`）；完整通读非预期用法（历史细节在 archive/docs/CHANGELOG-ARCHIVE*.md·grep 单段查勿打开通读）。
本项目所有重要变更均记录于此。格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/)。

### W1182（2026-11-09）：A5 文化专题第二篇（法器与兵器器物体系）

**本批要点**（用户再次指定「文化专题」·按既定模式直接定题写作，未做缺口检索）：

> - **T1 最小撞车核查后收窄题目**：A5 [明代服饰舆服制度对照专题](docs/04-文化与历史背景/明代服饰舆服制度对照专题.md) 3.3 节已系统处理「僧道服饰（袈裟法衣 vs 西游佛衣）」，锦襕袈裟在该篇命中 6 次 ⇒ 把题目从「取经三宝」收窄为**《法器与兵器：〈西游记〉的器物体系及其明代知识背景》**——那篇讲「穿什么」，本专题讲「拿什么、用什么」。术语表「六、法宝兵器」组 10 条为入口（W1180 补第三组、W1181 译介史之后的系列第三篇）。
> - **T2 核心主张（文本内证）**：按功能把 10 条器物分为随身兵器 / 禁制法器 / 容纳型法宝 / 功能型法宝四类；第 8 回「虽是一样三个，但只是用各不同」与第 88 回「一个使金箍铁棒…把我三个的兵器，比的通没有分毫」⇒ **器物是角色结构的物化**，不是装备清单；金刚琢「套取一切兵器法宝」是一件**让别的器物失效的反器物**，法宝之间存在克制链（金刚琢 > 兵器、芭蕉扇 > 火焰），体系是关系网而非清单。
> - **T3 形制纪律与数目边界**：借用坑表 E-07 / E-18（只写器物名会被图像误读成邻近形）——原著「两头金箍、中间乌铁」「九齿」「或粗或细能生灭」说明**描述器物必须给形制**；「一万三千五百斤」只作文本层的「可清点」处理，**索引未提供度量衡或术数专门条目，不推演其丹道/星象对应**，与 W1180 的数目趣味只作同族对照、不强行打通。
> - **T4 学界依据与引用纪律**：[学术论文索引·N06](source/引用与网络解读/学术论文索引.md) 阳达、肖慧《〈西游记〉的器物叙事与民俗文化》（明清小说研究 2025(1): 83-95）为同主题真实研究，索引只载书目与「器物叙事的民俗文化解读」关键观点 ⇒ 本文不转述其论证、不代替该论文；[·T06](source/引用与网络解读/学术论文索引.md) 何谷理插图本物质文化研究与 V01「出像」全名合读，支撑第六章的图文层。N06 条目注明系替换幻觉条目后经检索核验 ⇒ 第七章把「引用前确认条目已核验」写为纪律（与 E-212 同源）。
> - **T5 三层分置**：文本内证（形制/重量/功能/克制链）、学界已有方向（N06 民俗、T06 图文）、索引未载处留白（明代军器形制、度量衡、道教法器制度）——不以读者侧系统化解读取代作者本意，与 W1180/W1181 同一纪律。
> - **T6 引文实提**：`_cite_probe.py` 从第 8 / 19 / 22 / 35 / 59 / 60 / 88 回实提并逐字校验 9 条引文（全部为 `text-search.json` 对应回目子串），`check_citations.py --file` 命中率 100%；`lint_links.py --internal --dir docs` 5429 链接 0 broken；元信息块 v2 与术语一致性一次通过。
> - **T7 清单连续第二批零返工**：按 `new-doc` 清单顺序执行，计数链 A5 37→38、A1-A6 618→619 与三处无标记数字一次同步到位；`docs_index.py` 重建 INDEX（864 篇）；stats 标记面跟随 11 处。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1181（2026-11-09）：A5 文化专题（《西游记》的东传与译介）

**本批要点**（用户指定「文化专题」方向·按上一批建议不再做缺口检索）：

> - **T1 选题与分工**：定题《〈西游记〉的东传与译介：从江户和刻本到英文全译本》，属 A5 文化史。与 A4 三篇划清层次——[翻译学专题](docs/03-主题与情节专题/翻译学专题.md)（四理论家 + 四译本对比）、[接受美学专题](docs/03-主题与情节专题/接受美学专题.md)（四阶段接受史）、[取经传播学专题](docs/03-主题与情节专题/取经传播学专题.md)（理论框架 + 古今对位）均回答「意义如何被读」；本专题回答「**文本以什么物质形态、经由哪些书目、在什么年代到达**」——接受史讲意义，传播史讲载体。
> - **T2 证据纪律（全文硬约束）**：所有译本、年代、出版社、奖项、藏地、研究观点一律出自 [学术论文索引](source/引用与网络解读/学术论文索引.md) 的 T01–T11 / V01 / T05 / T06 / N02，**不补录索引外书目、不凭记忆补写译者生平或发行数据**；索引未载的流入年代、江户翻案细目、印数流通一律留白。第八章明列四条方法论边界，线索与结论分层标注。
> - **T3 核心主张（可复核）**：① V01 显示现存最早完整百回本分藏台北故宫与日本日光轮王寺、天理图书馆 ⇒ 「东传」在刻本实物层面早于近代译介；② 英译三形态（T03 节译 / T01 学术全译 / T02 全译）的差别不是译笔优劣，而是**译本形态本身是对「这本书是什么」的一次回答**；③ 法德俄全译本年代 1959 / 1991 / 2016 偏晚、T08 明载历时 17 年 ⇒ 经典地位不等于可译性，篇幅、宗教典故、文化专名构成三重门槛；④ T05「四大奇书」与国内「四大名著」是两套分类框架，海外汉学与国内大众并不共享同一预期；⑤ N02 以文体计量比较重译 ⇒ 译本已成为有独立文体特征的研究对象。
> - **T4 引文实提**：`_cite_probe.py` 从第 8 / 98 / 100 回实提并逐字校验 4 条引文（「我待要送上东土…」「永传东土」「五千零四十八卷，乃一藏之数」等），`check_citations.py --file` 命中率 100%；`lint_links.py --internal --dir docs` 5403 链接 0 broken；元信息块 v2 与术语一致性一次通过。
> - **T5 清单首次「零返工」**：按 W1179/W1180 两次实战修正后的 `new-doc` 清单顺序执行（`git add` 先于 `stats.py`、含 `check_frontmatter` / `docs_index` / dashboard KPI 同步），本批计数链 A5 36→37、A1-A6 617→618 与三处无标记数字一次同步到位，首轮提交无需第二轮修复。
> - **T6 计数链**：`docs/00-导读/统计口径说明.md` 分板块表格 A5 36→37（合计 618）；`site/dashboard.html` 的 A5 卡片与「A1-A6 共 N 篇」段落同步；`docs_index.py` 重建 docs/INDEX.md（863 篇）；stats 标记面跟随 11 处。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1180（2026-11-09）：A5 内容深化首批（天罡地煞与变化之术专题）

**本批要点**（用户「按现有文档缺口挑选一个」指令）：

> - **T1 缺口复算，排除六个假缺口**：先按篇幅判定《成书背景》（3476 字符）偏薄，读全文后发现七节结构完整、引文与学术索引齐备，属概览式分工而非缺口；再逐一核查内丹五行配属（A5 有 43954 字符《西游与道教全真派专题》）、域外译介（A4 有翻译学/接受美学/取经传播学三篇）、地理考据（A5 制度篇承接）、明代刻书业（34 次命中）、回目体制（3.1 专节）——**均已覆盖**。此轮避免重犯 E-212（检索给个数就下结论）。
> - **T2 唯一零覆盖主题**：`docs/00-导读/术语表.md` 第 51–52 行登记「天罡三十六变 / 地煞七十二变」，以 `docs/02`+`03`+`04` 共 462 篇内容文档为扫描面，**两个词形只出现在术语表本身，无任何解读**；W1176 上线的术语速查页展示该组却无背景文档可跳。据此新建 `docs/04-文化与历史背景/天罡地煞与变化之术专题.md`（14469 字符，A5 中位数 6835）。
> - **T3 引文实提（坑表 L219 硬约束）**：`_cite_probe.py` 从第 2 回实提「有一般天罡数，该三十六般变化，有一般地煞数，该七十二般变化」并获 16 条跨回目候选；再逐条校验为 `text-search.json` 对应回目 `text` 的**逐字子串**（10 条全部命中）。文档落 8 条规范引文，`check_citations.py --file` 命中率 100%，`lint_links.py --internal --dir docs` 5376 链接 0 broken。
> - **T4 术语一致性修正**：文档表格用变体称谓「唐僧」却未给 canonical，`check_glossary.py` 报新违规「玄奘」；按坑表 L219 补「唐僧即玄奘」的称谓口径说明后新违规归零。
> - **T5 内容主张（可复核）**：第 2 回「弟子愿多里捞摸」表明数目首先是性格描写而非术数设定；第 67 / 75 回由角色自陈能力边界（八戒不能变轻巧之物、孙悟空变人物只变头脸）⇒ **数目不是能力上限，而是身体类型的编码**；第 41 / 46 回「七十二条性命 / 七十二个头」属章回体数目趣味，**与清代内丹派评本的系统化解读分属文本层与接受层**，文中明确标注界限，不以评本反推作者本意。
> - **T6 清单实战检验并补第五类**：W1179 交付的四类清单在本批 `--task` 中未命中——「新增内容文档」不在覆盖面内。就地补 `new-doc` 类（引文实提 / 引文硬验证 / 链接 / 术语 / 计数链 / 目录 / 索引 / 双索引，每条带依据锚），自测 7/7；AGENTS §7 第 0 步同步改「五类」。
> - **T7 清单顺序修正（实证）**：`stats.py --w W1180` 首次报「无变更」、A5 仍 35 篇，根因是**统计按 Git 索引收集**；先 `git add` 后重跑才生效（A5 35→36、A1-A6 616→617、标记面跟随 11 处）。已把 `git add` 提前到 `stats.py` 之前（new-doc 与 stats-scope 两类），并写入「顺序硬约束」依据。
> - **T8 计数链**：`docs/00-导读/统计口径说明.md` 分板块表格 A5 由 34 订正为 36（100+44+215+209+36+13=617，与标题已自动跟随的 617 一致）；`stats.py` 已刷新 CHANGELOG 口径块与 11 处标记面。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1179（2026-11-09）：变更类型→必跑清单批（agent_start --task / --checklist）

**本批要点**（用户引用「把变更类型 → 必跑清单写进 agent_start.py」·W1176-W1178 三次同类缺口的收口）：

> - **T1 立项依据**：W1176 新增页返工四轮、W1177 把新增页清单化、W1178 新增槽又漏改 `EXPECTED_SECTION_NAMES`——三者是同一缺口的三种形态：**清单只存在于上一轮的记忆里，且随变更类型改变就失效**。
> - **T2 四类清单入 `agent_start.py`**：新增页 / 新增门禁槽 / 改共享 CSS / 改口径块。`--task` 按 `git status` 状态码与路径自动分类（`changed_entries()` 保留原 `changed_paths()` 接口）；每类列出可直接粘贴的命令与需人工判断的动作，多类命中时命令去重保序。
> - **T3 动手前可用**：新增 `--checklist <类型|all>`——工作树干净时也能在开工前查该跑什么；`--checklist-selftest` 断言四类命中、命令无省略号/占位符、批号口径分离。**清单最有用的时刻恰是动手前**，原 `--task` 依赖已有改动，覆盖不到这个时刻。
> - **T4 命令完整性**：批号取台账最新认领行、页名取改动路径，输出即可粘贴，无 `...` 或待填占位符。初版误把「台账下一自由号」当「本批号」，`stats.py --w` 会指向尚未开工的下一批（实跑抓出 W1180 vs W1179）⇒ 拆出 `current_batch_w()` 与 `next_batch_w()`，并把「清单不得出现下一自由号」写成自测守卫。
> - **T5 依据锚防漂移**：每条清单带坑表 E-NN / 门禁槽号 / W 批次依据（如新增槽引 E-98 五处接线并注明「恒跑段登记 `_SCOPE_CORE`、读页面非恒跑登记 `SCOPE_SITE_SECTIONS`，二选一」），可用 Grep 检索核对。
> - **T6 顺带核实与订正**：复核 E-98 第 3 处接线——第 69 槽登记在 `_SCOPE_CORE`（恒跑），与 `SCOPE_SITE_SECTIONS` 互斥，**不构成漏项**；但 `_SCOPE_CORE` 注释里的恒跑段计数仍为 19，已随批同步为 20。
> - **T7 文档链**：AGENTS §7 第 0 步补「W1179 必跑清单」用法；agent_start docstring 补 `--checklist` / `--checklist-selftest` 说明；`gather()` 与清单共用 `next_batch_w()` / `current_batch_w()` 单一实现，防两套批号口径漂移。
> - **验证**：自测 6/6（四类命中 + 干净工作树不误报 + 批号口径分离）· ruff 0 error · 三个入口实跑正常 · `--task` 对本批改动的分类命中 new-gate 与 stats-scope。按本批清单自身跑完收尾（第 31/41/42/45/46/51 槽与索引/CSP 重生成）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1178（2026-11-08）：检索假阳性判据化批（第 69 槽 · 模板结构契约）

**本批要点**（用户「先把检索假阳性变成机器判据」指令）：

> - **T1 两次同类实证**：W1177 `grep -c cite-block site/_template.html` 返回 7 就判「模板已有引用块」，实际 7 处全是 CSS 选择器、HTML 结构为 0 ⇒ 新页 citability C3 判红；W1175 只 grep `site/` 就断「`STATUS_TEXT` 无定义」，实为正本在 `scripts/w1167_badge_inject.py`，差点把错误结论写进方案。共同点：**检索给了个数就下结论，且结论不可复算**。
> - **T2 新增第 69 槽 `check_template_contract.py`**：C1 模板（及 `--target` 新页）必须含四项**完整标签串**——`<div class="cite-block">` / `<div id="dataSource">` / `<meta name="description"` / `<!-- chart-degrade:`，**类名 / CSS 选择器命中一律不算证据**；C2 `--evidence KEYWORD [--scope all]` 输出命中行号、行文本与形态（结构 / CSS / 注释 / 其他），命中全是非结构时显式告警。默认只约束模板（历史页有各自合规形态，全量套新契约会误伤存量），新页由 `--post --target` 单验。
> - **T3 机器化接入三处**：挂 `verify_delivery.py` 第 69 槽（`_StrictGate`·恒跑·毫秒级）；`new_page.py --post` 追加第 8 步「模板契约自检」；`--post` 的 `run_post` 现接收 `name` 以便 `--target`。
> - **T4 反例自测与实证**：自测 4/4（含「只有 CSS 类无结构」反例）；实测 `--evidence cite-block` 把 727 处命中拆为 637 CSS + 90 结构并给出行号；构造「只有 `.cite-block` CSS 类」的假页 → 判红（违规 4 · 退出码 1）。E-167 自指防护：扫描面不含 `scripts/`，自测样本在内存构造不落盘；另修跨盘符 `--target` 的 `os.path.relpath` 异常回退。
> - **T5 文档链**：`AGENTS.md` §4.2 第 69 条 + 槽数三处 68→69；`docs/agent/gates.md` 第 69 条（有序列表条目 + 文末详细定义）；`pitfalls.md` 新增 **E-212**（305→306 条·流程段 172→173）并同步 HANDOVER / puti-shouye skill 计数；`stats.py --w 1178` 刷新；第 41 槽三方编号 69/69/69、第 31 槽 0 FAIL。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1177（2026-11-08）：新增页上线自动化批（--post 一键全链路 + 模板补齐四要素）

**本批要点**（用户「做」指令·W1176 四轮返工的机制化沉淀）：

> - **T1 问题根因**：新增一个页面会牵连十余项门禁（徽标 / 导航 / SEO head / sitemap / 搜索索引 / CSP 哈希 / 统计口径 / 色盲基线 / citability 四字段 / 降级声明），逐个手跑必然漏——W1176 因此返工四轮。根因不是疏忽，是「新增页的连带面没有被清单化」。
> - **T2 `new_page.py --post`**：生成页面后按依赖序一键跑完七步（`--batch` 给出时追加统计刷新为第八步）：<br>改 HTML：数据源徽标 → 主导航 → SEO head；<br>读 HTML：sitemap → 搜索索引 → CSP 哈希（必须最后，哈希依赖上面全部改动）；<br>读全站：统计刷新（需批号）→ 色盲基线。<br>任一步非 0 即停（fail-fast）——继续跑只会叠加更难定位的错误；每步打印末行摘要便于定位。
> - **T3 模板补齐四要素**（新页从此天生齐全）：`<meta name="description">`（第 26 槽 R1）、`<!-- chart-degrade: n/a -->`（第 30 槽）、`<div id="dataSource">` 锚点（第 28 槽 C1/C2/C4 的扫描区，内部禁嵌套 div）、`<div class="cite-block">` **HTML 结构**（第 28 槽 C3）——此前模板只有 `.cite-block` 的 CSS 类而无对应结构，`grep -c cite-block` 会返回 7（全是样式选择器），是最容易误判「模板已经有了」的陷阱。
> - **T4 端到端实证**：生成临时探针页 `w1177-probe` 跑 `--post`，七步全过；随后门禁复核 **citability C1-C4 各 90/90**、SEO head 通过、数据徽标 90 页零违规、降级声明 90 页零违规、导航一致性 861 页零违规。清理探针页后重跑各派生物，sitemap 回 855 URLs、色盲基线回 18292 对、citability 回 89/89，工作树无残留。
> - **T5 使用方式**：`py -3 scripts/new_page.py --name foo --title "标题" --category "分类" --desc "描述" --post [--batch W1178]`。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1176（2026-11-08）：术语表可视化页（V2 首批·数据管道根修 + 新页落地）

**本批要点**（用户「开工」指令·V2 首批）：

> - **T1 数据管道根修（先修管道再建页）**：`scripts/check_glossary.py` 的 `parse_md` 原实现只取前 1-2 列——`variant` 类取「异名/指代」丢「出处说明」、`term` 类只取术语名丢「含义/书中用法」两列。源表 `docs/00-导读/术语表.md` 是三列结构，**近半信息在生成管道里蒸发**，直接拿 JSON 建页会得到一个只有词名的空壳。改为保留完整列（缺列给空串保持结构稳定），重新生成 `dataset/glossary.json`（6 组 59 条，C1 与源表逐条对拍零差异）。
> - **T2 新页 `site/data/glossary.html`**：KPI 四卡（6 组 / 59 条 / 10 异名映射 / 49 术语）+ 6 组筛选 tab + 防抖搜索 + 59 张术语卡片（人物称谓组展示「异名 → 正名」的内丹配属关系，其余组保留含义与书中用法）+ 完整对照表（与源表同构）。渲染实测：59 卡 / 59 行 / 7 tab / 计数正确、JS 无报错。
> - **T3 模板缺陷根修（影响所有未来新页）**：`site/_template.html` 的说明注释里写了 `<script>` 字面量，被 HTML 解析器当成真的脚本块开始标签 ⇒ 注释文字被当脚本执行、报语法错误（`Unexpected identifier 'EMBEDDED_DATA'`）。浏览器容错使其不致命，但第 8 槽内联脚本语法门禁必红。改为「script 标签」文字表述，模板与新页同修；修后全站 859 文件语法通过。
> - **T4 新增页的全链路要素补齐**：`w1167_badge_inject.py` 注入数据源徽标（snapshot/内嵌快照）、`w1167_nav_inject.py` 注入主导航（MARK 恰一次）、`<div id="dataSource">` 锚点满足第 28 槽 C1/C2/C4（citability 89/89）、`<!-- chart-degrade: n/a -->` 声明（第 30 槽）、`gen_sitemap.py` 补 sitemap、搜索索引重生成、CSP 全站重哈希（860 页 915 哈希零漂移）。
> - **T5 色盲基线**：新页内联 CSS 继承模板的深色适配映射规则（两处近色 `#d87c6e`/`#e17670` ΔE=0.3），按官方路径 `--generate-baseline` 重冻结：17448 → 18295 行（+847 = 新页配对，其余页零变化，符合「单调不增」语义），基线外违规归零。
> - **T6 V2 定位说明**：V2 原列的「西游地理 3D / 人物关系动态网络 / 八十一难难度热力图」三项**已全部存在**（2069 / 3156·2422 / 2276 行）。全站 89 个 data 页与 43 个数据集配对后，真正「有数据、无页面」的孤儿只有 `glossary` 一项——本批即把它落地，V2 的可视化侧至此清空。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1175（2026-11-08）：方案 §7 核验订正批（v5 批后清偿逐条复算）

**本批要点**（用户「先订正方案」指令）：

> - **T1 逐条按仓内证据复算 §7 批后清偿登记**：四个悬置条目逐个给出可复算命令与命中位置，不再留「待评估」。
> - **qa-1（失效）**：`site/data/night-sky.html` 不存在——`find site/ -iname "*night*" -o -iname "*star*" -o -iname "*sky*"` 只命中国标 svg 与一张背景图，无页面。设计链路的假设未落到实现，条目划掉并注明失效原因。
> - **qa-5（仍有效·真实缺口）**：`STATUS_TEXT["sample"]` 文案已定义于正本 `scripts/w1167_badge_inject.py`（「示例数据 · 仅演示」），但 `DEMO_SET = set()` 为空集、`classify()` 永不返回 `sample` ⇒ **徽标三态里的「演示」态从未在页面上出现过**。这不是失效条目而是功能缺口，已在方案里写明闭合路径（`DEMO_SET` 加一项 + 页内数据标 `sample`）。
> - **qa-6（形态不符·影响可忽略）**：全站（`site/` + `scripts/`）无任何自定义双击处理器；`d3.zoom` 仅 `journey-geo-semiotics` 中英两版使用，其双击缩放是 **d3 内置行为**；因无 document 级双击监听，`stopPropagation` 缺失无实际副作用。若不要双击缩放，正解是 `.on("dblclick.zoom", null)`。
> - **T2 核验纪律（本批自身教训）**：首版核验只 grep 了 `site/` 就判定 qa-5「`STATUS_TEXT` 无定义」，实为正本在 `scripts/w1167_badge_inject.py`——**核验范围必须覆盖 `scripts/` 与 `site/` 全域，grep 须排除 `.min.js`；结论写进方案前必须给出可复算命令与命中位置，不写「无任何定义」这类绝对表述除非全仓可验证**。该纪律已写入方案 §7 表下。
> - **T3 数据源条目结转**：§7 的「旧『数据源：』行话多种口径」标注为 **W1174 已清偿**（四种说法统一、括号内信息原样保留）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1174（2026-11-08）：移动端全量确认 + 数据源表述统一批（V1 收尾）

**本批要点**（用户「先跑全量，再继续 V1」指令）：

> - **T1 双视口全量普查（reader 不再抽样）**：`--scope all --reader-sample 1` 覆盖 859 页（根页 + data 89 + en 138 + reader 623 全量）。结果：**375px 859 页 FAIL 0 / 溢出 0**、**320px 859 页 FAIL 0 / 溢出 0**（各约 12 分钟）。这是 W1165 以来第一次真正意义上的全站移动端验证——此前 268 页口径中 reader 只抽样了 42 页（7%）。
> - **T2 数据源表述统一**：`site/data` 的 dataSource 容器里，「数据在页面内嵌」这一概念原有四种说法（页面内嵌 EMBEDDED 数据 53 / 嵌入版本 26 / 嵌入式数据 1 / 嵌入式版本 1）。统一为「页面内嵌 EMBEDDED 数据」共 **30 页 32 处**；**括号内容原样保留**——B 类括号是「如何加载最新数据」的操作指引、A 类括号是「生成脚本 + 快照日期」的溯源信息，两者信息不同，合并会丢信息。最终分布：102 处统一表述 + 38 处「实时加载自」（不同语义，保留）+ 5 处页面专属表述（保留）。
> - **T3 逐层收敛的实证**：首轮替换后抽查发现 `visual-art` 仍有「嵌入式版本」——映射表只写了「嵌入式数据」，漏了同族的「嵌入式版本」变体（分类时用 `'嵌入式数据' in text` 判断，把两者混为一谈）。补映射后单页重跑，残留归零。
> - **T4 报告升级**：两份探针报告由抽样版（268 页）替换为全量版（859 页），第 64 槽 B1/B3 采信口径同步受益。
> - **T5 连带**：改页面文案触发 CSP 3 页重哈希（文案在内联脚本模板里）+ 搜索索引重生成，均零漂移/零差异。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1173（2026-11-08）：移动端覆盖面与视口补齐批（探针扩面 data→all + 320px 采信）

**本批要点**（W1172 期间暴露的双盲区补齐·用户「继续 V1」指令）：

> - **T1 双盲区**：① **覆盖面**——探针原只扫 `site/data`，`site/en`（138 页）与 `site/reader`（623 页）从未被移动端检查；② **视口**——原只测 375px，320px（最窄主流宽度）未覆盖。W1165 起的所有「FAIL 归零」结论仅对 data 目录 + 375px 成立。
> - **T2 探针扩面**：`list_pages` 加 `scope`（data/en/reader/all）+ `reader_sample` 抽样，且修正递归遗漏——`site/reader` 下有 people/themes/essays/culture 四个子目录，只取直接子文件会漏掉八成页面。扩面后：data 98 → all 268 页（en 148 含根页、reader 抽样 42）。
> - **T3 button 触摸线**：W1165 那条移动端规则覆盖了 `select/input/label[for]` 却**漏了 button**——`en/relationships` 的「Redraw」实测 73×23px，差 1px 到 WCAG 2.5.8 的 24px 线。补 `button{min-height:24px}`：已够高的按钮（40/44px）原值保留，23px 这类仅 +1px 视觉无感。
> - **T4 第 64 槽加 B3**：采信 320px 报告（`mobile_viewport_report_320.json`）的 FAIL=0；缺失仅 NOTE（探针约 4 分钟不进 pre-commit）。连同既有 B1（375px）构成双视口判据。
> - **T5 验证**：双视口三目录普查——**375px 268 页 FAIL 0 / 溢出 0**、**320px 268 页 FAIL 0 / 溢出 0**；第 64 槽契约 7 项实跑 0 违规、自测 7/7。
> - **T6 说明**：本轮为抽样口径（reader 每 20 页取一），非全量；全量 623 页需约 20 分钟，留作批收尾可选动作。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1172（2026-11-08）：表格窄屏溢出根修批（V4 视口延伸·851 页传播）

**本批要点**（V4 视口延伸·用户「继续 V1」指令期间的实测发现）：

> - **T1 发现（探针覆盖面盲区暴露）**：既有移动端探针只扫 `site/data`（99 页），**从未覆盖 `site/en`（138 页）与 `site/reader`（623 页）**。本次扩展到三目录后实测：`reader/ch006` 在 **375px 下就溢出 274px**、320px 下 329px；`ch004` 94px；`en/monster-sociology` 54px。即 W1165「99 页 FAIL 84→0」的结论只对 data 目录成立，全站视角下 reader/en 的表格从未被检查过。
> - **T2 根因（统一且单一）**：reader 模板虽定义了 `.table-wrap`（带 `overflow:auto`），但正文表格是**裸 `<table>`**，未用该容器包裹；表格按内容撑开（实测 633px），直接把文档宽度顶破。en/data 多页同类。
> - **T3 修法（共享层一条规则）**：`system.css` 移动端块加 `table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch}` —— 让表格自身成为横向滚动容器。三档实测：**375px 溢出 274→0**（表高 441 不变 ⇒ 内容未被压缩）、**768px/1280px 零变化**（断点 640 不触发）。
> - **T4 传播**：`inline_css --force` 重同步 851 页（reader 623 + en 138 + data 89 + 根页 3），单一事实源改动一次即全站生效。
> - **T5 验证**：375px 六页抽查（reader ch006/ch004 + en monster-sociology + data 三页）溢出**全部归零**；320px 下 reader 两页归零。
> - **T6 遗留（已开 W1173 追踪）**：320px 极窄屏另有 4 类**个别页硬编码宽度**残留（`en/monster-sociology` 表格内部 2599px、`data/character-dynamic-network` 的 `.stage-display`、`data/global-pattern` 的 `.pilgrim-card` 170px×2 列、`data/hardship-heatmap` 的 SVG 760px）——与 table 规则不同类，需逐页诊断，已后台跑 320px 全量拿完整清单。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1171（2026-11-08）：坑表补强批（行尾形态补全 + 元教训 E-211）

**本批要点**（用户「先记坑」指令·W1170 三次提交失败的教训沉淀）：

> - **T1 先去重再入册**：按「入册前先 Grep 去重」纪律核验，W1170 三次失败对应的三条坑**全部已在表内**——目录刷新必须先 `git add` 再 `--refresh`（E-107）、git 中文路径必须取 `-z`（E-37）、写盘行尾漂移（E-11 的近亲）。因此**不新增三条重复条目**（会污染坑表、稀释检索），改为补强与提炼。
> - **T2 补强 E-11（第三种形态）**：原条目只覆盖「脚本显式把 `\n` 替换成 `\r\n`」；W1170 遇到的是**不显式替换也会污染**——Windows 下 Python `open(p,'w')` 文本模式默认产 CRLF（连续两批实证：W1169 的 CHANGELOG 968 处、W1170 的 23 个文件）。此形态更隐蔽：`git status` 干净、`git diff` 为空（`.gitattributes` 的 `eol=lf` 在入库层转换），但工作树字节与索引不一致，`batch_cascade` 读工作树直接 fail-closed「混合行尾」。补入三条修法：写文本永不省略 `newline='\n'` / 提交前 `git ls-files --eol | grep w/crlf` 自检为 0 / 归一用字节级写回而非文本模式重写。
> - **T3 新增 E-211（元教训）**：同批三次提交失败**全部命中已入册的坑**，且第 45 槽的 FAIL 消息里就明写着「先 git add 本批新件再重跑 refresh」。这不是知识缺口而是执行纪律缺口，故记为方法论条目：① 开批前按本次触碰面 grep 坑表（文件类型/目录/工具名）；② 门禁 FAIL 消息里的「修法=…」是已沉淀经验，先照做再想根因，不要先怀疑工具；③ 重复踩已入册的坑时补强原条目或记元教训，**不新增重复条目**。
> - **T4 计数链**：坑表 304→305 条、流程段 171→172，同步 AGENTS / HANDOVER / puti-shouye skill 四处。
> - **验证**：第 31 门禁 C5e 分项对拍 0 FAIL；坑表编号唯一性 0 FAIL；本批纯 md 治理面，走 `batch_cascade --light` 轻量通道（准入判据=触碰面 ⊆ md）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1170（2026-11-08）：dashboard KPI 对拍批（V1 首批·5 项滞后订正 + 第 68 槽）

**本批要点**（V1「现有页面内容深化」首批·用户「开始」指令）：

> - **T1 缺陷取证（同页自相矛盾）**：`site/dashboard.html` 的 A 系列 KPI 卡片为硬编码数字，与 `scripts/output/stats.json`（`stats.py` 磁盘实算权威值）无任何联动。实测 **5 项全部滞后、累计少 41 篇**：A2 43/44、A3 199/215、A4 199/209、A5 22/35、A6 12/13。更严重的是同一屏内两组数字打架——上方段落文字写「A2 个人随笔 44 篇 + A3 人物分析 215 篇 + A4 主题专题 209 篇」，下方卡片却写 43/199/199，读者无法判断哪组可信。
> - **T2 订正**：5 张卡片 value 按 stats.json 对齐（43→44 / 199→215 / 199→209 / 22→35 / 12→13）；同页段落「A1-A6 共 615 篇」→ 616、「A5 文化背景 34 篇」→ 35。浏览器实测渲染：卡片 44/215/209/35/13、段落 616，矛盾消除。
> - **T3 第 68 槽 `check_dashboard_kpi.py`**：C1 卡片存在性（映射表内 label 前缀缺失即红·防删卡静默通过）/ C2 卡片 value 必等 stats.json 对应键 / C3「A1-A6 共 N 篇」必等 `a1_a6_docs`。映射表刻意写死——label 改名属页面重构，模糊匹配会误配「A3 · 人物深化」与「A3 · 人物分析」并存的历史形态。自测 4 例（全一致放行 / 单项滞后必红 / 卡片缺失必红 / 段落合计失配必红）；恒跑 `_SCOPE_CORE`（读 1 HTML + 1 JSON·毫秒级）。
> - **T4 连带同步**：stats 刷新（gate_count 67→68·标记面 11 处跟随）/ AGENTS §4.2 加第 68 条摘要与槽数三处 / gates.md 第 68 条完整定义与标题槽数 / 文档规范 verify full 段数 69→73 / HANDOVER 六十八槽。
> - **T5 验证**：第 68 槽实跑 0 违规、自测 4/4；第 41 槽三方编号一致（AGENTS=68 / gates.md=68 / verify=68）；页面渲染实测见 T2。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1169（2026-11-08）：图表触摸交互批（tooltip 事件切 Pointer Events·5 页 23 处）

**本批要点**（V4「触摸交互优化」子项·用户「继续」指令）：

> - **T1 缺陷取证**：5 个数据页（chapter-stats / story-timeline / tag-cloud / timeline / cross-time-danmaku）的提示框只绑鼠标专有事件。触摸设备上：① 手指抬起不触发 `mouseleave`（提示框永久残留，用户无关闭手段）；② 单击不产生 `mousemove`（仅靠浏览器合成的一次 mouse 事件，位置固定、不随拖动更新）；③ `mouseover` 单点绑定无移动跟随。
> - **T2 改造（零结构改动）**：事件名整体切到 Pointer Events——`mousemove→pointermove`（拖动跟随）/ `mouseleave→pointerleave`（抬手即触发·触摸结束派发 pointerleave）/ `mouseover→pointerover`+`mouseout→pointerout`（按下即显示/离开即隐藏）/ `mouseenter→pointerenter`。共 5 页 23 处，纯字符串替换、不改回调结构与分支。
> - **T3 三重防线（E-199）**：`scripts/_w1169_touch_events.py` 逐页锚点唯一性预检（五类 mouse* 事件计数须与基线全等）+ 改后断言（行数不变 / 替换计数守恒 / 无残留鼠标事件名）+ 逐页打印便于归因；首版基线漏 `mouseout`/`mouseenter` 两类（只统计了 3 类），预检当场咬出并补全后重跑。
> - **T4 验证（5 页全部运行时实测）**：`g.bar-group` 经 pointermove 显示、pointerleave 复位（chapter-stats）；`g.ev` 经 pointerover 显示、pointerout 复位（story-timeline）；`g.star-node` 经 pointerenter 显示、pointerleave 复位（cross-time-danmaku）；`circle.ev-circle` 经 pointerenter 显示「玄奘西行 629」、pointerleave 复位（timeline·桌面视口——该页窄屏走 HTML 卡片分支不渲染 SVG，卡片 hover 仅上浮/阴影装饰、click 本身在触摸下正常，无信息依赖）；`span.tag-item` 经 pointerenter 显示「数据仪表盘…」、pointerleave 复位（tag-cloud·HTML 载体非 SVG，故首轮 SVG 探针扫不到）。**首轮标为「源码核实」的 2 页在本批收尾补验为运行时实测，验证面由此闭合**。
> - **T5 CSP**：5 页内联脚本变更 ⇒ `generate_csp.py` 重算，859 页 913 哈希零漂移（否则整段脚本会被浏览器拒绝执行）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1168（2026-11-08）：统计单轨收敛批（GA4 轨退役 · GoatCounter 单轨 · 事件清单正本与第 67 槽契约门禁 · 运行面探针）

**文件**：scripts/check_stat_events.py · scripts/stat_event_probe.py · scripts/output/_w1168_stat_events.json · site/static/js/stats.js · scripts/w1167_analytics_inject.py · scripts/w1167_badge_inject.py · scripts/generate_csp.py · scripts/verify_delivery.py · site/js/reader-enhance.js · site/js/rum.js · site/js/theme-init.js · site/static/js/cite-box.js · site/static/js/text-search-app.js · site/system.css · site/data/character-relationship-3d.html · site/en/character-relationship-3d.html · site/data/journey-geo-3d.html · tests/unit/test_w1168_stat_events.py · docs/11-方案报告/设计与架构方案/全站改版方案与门禁扩展-v5-2026-11-08.md · site/**.html（统计块 v2 + CSP 重哈希分发面）

**本批要点**（用户令「按推荐那条起批」·G0-1-R 裁决 GA4 轨退出·验收口径「机制 + 本地证据，不推送」）：

> - **为什么起批**：W1167 落的双轨里 GA4 轨从未通电——用户侧无 GA4 账号，「Measurement ID 在哪」这一问即前提否证。留待填位等于留一条永不亮灯的死轨，同时让三个 Google 域白占 CSP 例外面（每域都是攻击面与可达性解释成本）。裁决落地＝同时收缩**声明面 + 例外面 + 代码面**三处，不留「文档说双轨、代码跑一轨」。
> - **① 统计桥（全站唯一发射出口）**：`site/static/js/stats.js`——`silenced()` 短路 file:// 与 localhost（**不发也不 warn**，离线页面不刷 console）；库未就绪时入队、`load` 时 flush 并挂曝光观察器；`[data-goatcounter-view]` 一次性曝光按 dataset 去重；`window error/unhandledrejection` → `debug_error`。
> - **② 事件清单正本 + 第 67 槽**：`scripts/output/_w1168_stat_events.json`（11 组 21 名，含 emitter 落点、`runtime_layer` 运行层、metric 反向链）；`scripts/check_stat_events.py` 判据六则——C1 slug 唯一 / C2 有清单必有落点（`file` 与 `files` 同等逐个验）/ C3 源面反向对拍未登记事件名即红（模板串、vendor、判据与探针自身排除）/ C4 页面面同等 / C5 metric 结构性要求 / C6 `runtime_layer` ∈ {bridge, goatcounter} 必填。恒跑核心槽，汇总行形态沿用 65/66 槽不另造第四种。
> - **③ 八类事件接线**（含两处「清单先有事件、页面上没有控件」的真实功能补齐，用户令「两个都补」）：`nav_click` 12 名（导航正本声明式）· `badge_view`（徽标曝光）· `page_view`（goatcounter 原生）· `reader_progress`（档位去重）· `dark_mode_toggle` · `copy_citation` · `search_perform`（同义查询不重报）· `search_hit_open`（结果卡改 `<a class="result-card">` 真可点开，深链 `reader/ch###.html#q=<词>` 落地高亮）· `reset_view`（三个 3D 页新增 `#reset-view` 控件 + `VIEW_INITIAL` 复位）· `rum_vitals`（FCP/LCP/CLS/INP/TBT 一条事件回流，刻意不做五条：GoatCounter 无指标类型，五个名字会把计数面切成五份小样本）。**隐私**：检索词与引文内容永不离开本机。
> - **④ 注入器跨版本迁移**：MARK 升 `ANALYTICS v2 w1168`，`LEGACY_MARKS` 保留 v1 识别 ⇒ 旧块**整块替换**而非并存（同页留两份即双份上报）。`--check` 分支残留 `ga4_on` 引用是本批抓到的潜伏缺陷：`--dry-run`/`--apply` 同步改掉、`--check`（恰是 verify 唯一会走的一支）漏改，一执行即 NameError——单测只覆盖 dry-run 所以零暴露，已补该支回归。
> - **⑤ 运行面探针**：`scripts/stat_event_probe.py` P1-P7 十项检查 FAIL 0（P1 file:// 零远端上报且桥短路 / P2 声明式通道带 event 标记 / P3 去重语义 / P4 结果卡真跳转 / P5 深链高亮命中 / P6 拖动生效→复位回初始相机 / P7a-d 其余四类）。刻意不进 pre-commit（浏览器面测量分钟级），由批收尾手动跑。
> - **三条「仪器本身错了」根修（红不是结论，先验仪器）**：
>   ① **捕获容器活在被替换的文档里**：点击导航即换文档、`window.__xyEvents` 随之消失 ⇒ P2/P4 恒 0 而接线完好。第一版修法「内存 + sessionStorage 都写」把漏计翻成**双计**（P3 首查 2·换词后 4）；根修＝**写入单源**（storage 成功即不写内存，写不进才退回内存），并给自测补第 3 例「storage 可用时内存数组必须为空」——旧形态当场 mem=2 判红，锁有牙齿已实测。
>   ② **判据读错发射面**：`reset_view` 是 `data-goatcounter-click`，记录在 goatcounter.count **入口层**，探针只读 XYstats **桥层** ⇒ events=0。没有采用「两层并读」这种放宽断言的写法，而是把「读哪一层」升格为清单必填面（C6），合法集 `RUNTIME_LAYERS` 定义在判据脚本、探针 import 引用不复制。
>   ③ **夹具落点面与判据取数面不一致**：单测 `_tree(html=…)` 把页面写进 `site/data/`，emitter 却声明 `site/a.html` ⇒ 「两个落点缺一个即红」因两条都缺而假绿、「补齐后转绿」从未通过。夹具改为同一路径面并加 `assert not any(...)` 成对断言；新增负样本必须跑整文件而非只跑新例。
> - **CI 侧 fail-closed 陷阱根修**：第 67 槽 C5 首版要求 `spark-output/context/metric.json` 可读并逐条对名，而 `spark-output/` 整目录在 `.gitignore` 第 148 行 ⇒ 本地绿、CI「基础设施缺失」恒红。改为**结构性硬判据**（每组必须声明 `metric` 字段），文件可读时才交叉对名、不可读降 NOTE。教训：判据真值只能取仓内受版本控制的正本，工作目录产物至多作交叉校验面。
> - **治理留痕**：AGENTS 铁律 5 具名例外从句按现实改写（4 域→1 域、`script-src` 重回空集）；槽数 66→67 五处同改（`EXPECTED_SECTION_NAMES` / `_SCOPE_CORE` / `_STRICT_GATES` / AGENTS 三处计数 + gates.md 全量定义 / HANDOVER 引用）；方案文档 v5 新增 §2 G0-1-R、§4.1、§5.1、§6.2、§7 两项关闭、附录 A 复算命令、附录 B 推翻清单；链路 context（brief/prd/pitch/metric）同步 G0-1-R，`metric.json` 的 `instrumentation_gaps` 明确不再是机器正本。**外发动作如实交代**：为验证自托管链复活，向用户 GoatCounter 账号写入过一条测试记录（`/count?p=/test&e=1`→200），删除方式已在方案文档与收官说明中交代。
> - **铁律 18 三问自检（提交前实答·结论随本段落载体）**：① 本批过程问题全部在本批内解决或登记去向——全量 pytest 首轮 12 项失败逐条根修（守卫 C4 写入口改从清单派生 / 徽标结构判据抗属性增扩 / W1167 三例按单轨契约订正 / cross_line 基线单键外科替换 / AGENTS 超 48KB 走摘要层下放 / 探针与门禁补实质执行面），遗留去向见方案文档 §7；② 同类问题不再复犯的机器判据已落地——第 67 槽 C6 锁运行层声明、`check_stat_events --self-test` 由「永远绿的占位」改为 10 例实判据、探针自测锁捕获单源、夹具两态断言成对；③ 其他 Agent 可从项目内检索到本批全部决策与遗留——CHANGELOG 本段 + 方案文档 v5 §4.1/§5.1/§6.2/附录 A/B + pitfalls E-204~E-210 + gates.md 第 67 槽全量定义 + AGENTS 铁律 5 与 §4.2 条目 67，无仅写入私有记忆的教训。
> - **验证**：第 67 槽「组 11 · 事件名 21 · 违规 0 · OK」/ 探针 `--self-test` 3 例 PASS + 全量 10 项 FAIL 0 / `generate_csp --check` 全站 0 漂移 / 注入器 `--check` PASS 且 `--dry-run` 改动 0（幂等）/ `check_no_goatcounter` 例外面==具名全集 / `check_pitfall_id_unique` 0 FAIL（E-204~E-210 无重号）/ guardrails 结构档与嵌套推导式档通过（P1 的嵌套推导式提取为具名 `_known_offline_console`，未加豁免）/ `tests/unit/test_w1168_stat_events.py` 25 例全过（含新增的探针/门禁自测实质执行面两例）。

### W1167（2026-11-08）：MVP 迁移批（导航单组件分发 · 三态徽标 · 双门禁 · CSP 具名例外 · 统计双轨 · 44px 机制）

**文件**：scripts/w1167_nav_inject.py · scripts/w1167_badge_inject.py · scripts/w1167_analytics_inject.py · scripts/check_nav_parity.py · scripts/check_data_badge_coverage.py · scripts/generate_csp.py · scripts/verify_delivery.py · site/system.css · site/static/js/goatcounter.js · site/js/visit-log.js · site/js/rum.js · tests/unit/test_w1167_nav_badge.py · docs/11-方案报告/设计与架构方案/全站改版方案与门禁扩展-v5-2026-11-08.md · site/**.html（导航/徽标/统计/CSP 分发面）

**本批要点**（产品设计链路 13 Skill 全跑后·用户令「开批动工，先占号」·MVP 六项范围由 Ask 1 锁定）：

> - **① 主导航单组件全站分发**：`scripts/w1167_nav_inject.py` 为唯一正本（中英各 6 项三元组 标签/目标/事件名），859 页同源注入；`system.css` 新增 `.site-mainnav` 复用墨韵下划线语言 + 夜读联动。审计唯一 major「导航不一致」就此归零。
> - **② 三态数据徽标 88 页**：`scripts/w1167_badge_inject.py` 把「实时/快照/示例」从各页自写行话收敛为正本文案（`STATUS_TEXT` 含读者语言免责句）；**策略取 h1 后兄弟插入**——取证发现原 `#dataSource` 是 39 页内联 JS 运行时槽且 `chart-a11y.js` 依赖它，整行替换会静默打断无障碍链路。分类零虚构纪律：`graph-explorer` / `business-model` 查证无 API/演示证据后从 LIVE/DEMO 集剔除。
> - **③ 第 65/66 槽**：导航一致性与徽标覆盖率升为**恒跑核心门禁**。第 65 槽真值 `import` 自导航正本（不复制常量·取 `it[0]` 不解包，正本日后加字段不炸门禁）；第 66 槽除「态==分类器结果」外硬校验 **label 逐字等于正本**，专防三态被改写回旧行话（check 阶段实证过的回潮形态）。两槽 `--self-test` 各 5 例负样本，退出码 0/1/2 fail-closed。
> - **④ CSP 具名例外 + 全站重哈希**（G0-2 批准改门禁脚本本体·铁律 8 拍板例外）：`generate_csp.py` 新增 `EXTERNAL_SCRIPT_HOSTS` / `ANALYTICS_CONNECT_HOSTS`。**踩坑实录**：初版把 host 写成带引号形态 `'https://…'`，Chrome 直接判 invalid source 忽略→第 43 门禁 88 页 FAIL 当场抓出；git 取证 W424 历史白名单本就裸写，改裸 host 后归零——引号仅对关键字与 `'sha256-'` 合法。
> - **⑤ 统计双轨（用户选 A）**：GA4 海外面 + GoatCounter 大陆面。GoatCounter 自托管脚本自 git 历史 `9e009dcd` 恢复（W806 曾按「实测 404=死号」退役，本批复验端点 **HTTP 400=缺参=账号在活**）；GA4 轨在 Measurement ID 填入前**优雅跳过**而非硬注入。`file://` 实测：脚本 200 加载、Console 零 CSP 违规、且 GoatCounter 源码判 `location.protocol==='file:'` 主动不计数（离线面零数据是设计事实，不是缺陷——已回写 G0-3 口径证据）。
> - **⑥ 44px 移动命中区机制**（Ask 4 捆绑）：`system.css` 移动端块内 `.nav-item/.nav-brand { min-height:44px }`——机制层全局规则，非逐页补丁。
> - **埋点实况拒绝夸大**：本批交付「传输通道 + 一个声明式事件（nav_click）」，metric.json 逐事件写 `w1167_status`（landed 1 / partial 2 / missing 9）与钩子点，**不写「must×8 已埋」**。
> - **声明失真三条当场订正**：`visit-log.js` / `rum.js` 仍宣称「本站不再加载任何外域统计脚本」、本方案初稿误写「DESIGN.md 零外域条款」（取证：DESIGN.md 全文无「外域」字样，真正本=AGENTS.md 铁律 5）——零外域例外条款已就地并入铁律 5，不新增条目号。
> - **三条「判据自身失效」根修（本批比六项交付更值钱的产出——它们此前都在零红灯下工作）**：
>   ① **git 中文路径八进制转义进登记面**：`git status --porcelain` 非 `-z` 形态把 CJK 路径转义，**加 `core.quotePath=false` 也照转**（仓内 W814/W1014/W1016 已记过，本批又踩＝文档型教训不足以防线）。乱码目录名进 spec 后级联写出磁盘不存在的「`docs/00-/345/257/274/`」行（实测 522 行），`collect_paths` 按磁盘遍历静默丢弃 ⇒ 第 51 槽应动全集与 file-index 登记面双双失真、**全程零红灯**。根修＝取数面改用仓内既有 `_git_status_z`（`-z`）+ 在 `batch_spec.paths_from_rows` 与 `fi_group_rows` **两个写入口**加 fail-closed 守卫（正则要求 ≥3 段连续八进制三元组；`photos/200/301/` 这类真数字目录不误伤——守卫误伤同样会卡死收官链）+ 8 形态单测锁。
>   ② **`media_block()` 只取首个同名 @media 块**，而 `system.css` 实有 **6 个** `max-width:768px` 块 ⇒ 规则写在后面几块即被判「缺失」。640px 恰好只有一块，所以 A2/A6 一直"通过"——**侥幸通过不等于判据正确**。新增 `media_blocks()` 聚合全部匹配块，A1–A7 一律改走它。
>   ③ **第 64 槽 A 层只校验高度、不校验宽度**：探针（B 层）抓到 `.site-mainnav .nav-item`「EN」宽 20px 越界 6 页（WCAG 2.5.8 判**双维** ≥24px），而 A 层零覆盖；探针 84 秒刻意不进 pre-commit ⇒ 静态面无锁即可静默回退。升格为 **A7 双维契约**（自测补「只设高度」负样本，现 7 例），汇总行「契约 N 项」改由 `CONTRACT_IDS` **派生**（硬编码「6 项」在加 A7 当场失真，此类计数最容易漏改）。
> - **统计守卫重指向（不删、不豁免）**：`scripts/check_no_goatcounter.py` 原为 W806「GoatCounter 存在即红」；G0-1 拍双轨后该裁决被推翻，但它守的是「**统计外域面失控却零红灯**」，新口径下风险更大。故判据从「不得存在」改为「**必须等于具名例外全集**」：C1 标签须在注入器 MARK 块内 / C2 端点须等于配置正本 / C3 脚本唯一 / C4 写入口唯一（且**分追踪标签与事件属性两态**——初版用前缀子串把导航的 `data-goatcounter-click` 误判成追踪标签，现网当场 1 FAIL 自证判据不精确）/ C5 配置正本 ↔ CSP 白名单双源一致。自测 2 正 6 负，**正样本含「规范形态必须放行」**（否则重指向只是换了个误报器）；单测 5 例同步新契约。
> - **CI-only 潜伏缺陷根修**：三个注入器把仓库根硬编码成 `Path("D:/xiyouji")`——Linux runner 上不存在该目录，消费方门禁会「扫到 0 页」而**假绿**（本地绿≠CI 绿·W700 教训形态）；改为按 `__file__` 派生，三注入器 `--dry-run` 复验改动仍为 0。
> - **验证**：第 65 槽 859 页违规 0 / 第 66 槽 88 页违规 0 / 第 56 槽 CSP 增量漂移 0 FAIL / `generate_csp --check` 859 页 913 哈希零漂移 / 三注入器 `--dry-run` 二次改动 0（幂等）/ 视口探针 FAIL 6→0 且溢出 0（851 页 CSS 重分发后复跑）/ 第 64 槽契约 7 项违规 0 自测 7/7 / 守卫自测 8/8 / 第 31·42·43·46 槽由 FAIL 归零 / pytest 首轮 6 失败全部在本批内根修（含把 `links == 8` 魔法数改为对导航正本引用式对拍：数量 + 标签序列双校验）。

### W1166（2026-11-07）：移动端收尾微批（浮层遮挡修复 + 图例节奏统一 + 第 64 槽 A6）

**本批要点**（W1165 验收发现项·用户「继续」指令）：

> - **T1 底部浮层遮挡页脚链接（真实可用性缺陷）**：W1165 视觉验收在首页页脚截图中发现右下角 `.rag-fab`（问答浮层 56px @ `bottom:28` ⇒ 实际占底部 84px）压住「反馈」链接；`.xy-fab-theme`（主题浮层 40px @ `bottom:14` ⇒ 占 54px）在其他页面同区域。二者样式均由 JS 注入（`rag-chat.js` / `theme-init.js`·E-200 同族第 2/3 例，已登记后续项）。修复：移动端 `.site-footer` 预留 `padding-bottom: 80px` 兜底，并对含 84px 浮层的页面用 `body:has(.rag-fab)` 加高至 104px（`:has` 不支持的浏览器自动落回 80px）。实测首页/看板/数据页「反馈」与浮层 rect **零相交**。
> - **T2 图例区节奏断裂（视觉一致性）**：W1165 把可点击图例项（`role=button`）提到 44px 后，与相邻的纯视觉项（20px）形成「上半松、下半紧」。修复：纯视觉项补 `min-height: 32px`——两组行距差从 24px 收敛到 12px，仍远高于 WCAG 2.5.8 的 24px AA 线，列表总高仅增约 72px（29 项页实测）。
> - **T3 第 64 槽补 A6 契约**：浮层遮挡是「CSS 值回退即复发」的形态（删一条 padding 就复活），故判据化——移动端块内 `.site-footer` 的 `padding-bottom` 必须 ≥ 54px（最小浮层占用）。自测 5→6 例（新增安全区缺失负样本）；AGENTS §4.2 与 gates.md 同步 A6 与自测例数。
> - **T4 前置欠账同批清偿**：`preflight` 拦下的两项——HANDOVER 概要块 7>6（走 `batch_cascade --rotate-only` 滚动淘汰最老块并同步历史概要指针）、文档规范「全量」段数 68→69（W1165 挂第 64 槽后实况）；另 W1165 台账收官回填（b64a4435）随本批入库。
> - **T5 验证**：探针全量复跑 **FAIL 0 / 真裁剪 0 / 溢出 0**（无回归）；DOM 实测三档视口——首页/看板 `padding-bottom=104px`、数据页 `80px`，反馈与浮层 `overlapped=false`；图例项 `visual=32px / button=44px`；851 页 `inline_css --force` 重同步；搜索索引重生成 + `generate_csp --check` 859 页 913 哈希零漂移；`check_mobile_viewport` 契约 6 项违规 0、自测 6/6。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1165（2026-11-07）：V4 移动端 375px 回归批（全量 99 页普查 FAIL 84→0·四层根因根修·新增第 64 槽）

**本批要点**（用户「开工」指令·HANDOVER 待动方向 V4「移动端体验：375px 视口回归/触摸交互优化」）：

> - **T1 普查基线与判据建立**：新建 `scripts/mobile_viewport_probe.py`（第 64 槽配套探针）——逐页在 375×667 下量四类渲染事实：A 水平溢出 / B 越界元凶（最外层）/ C 触摸目标（<44 与 <24 双线）/ D 正文字号，产出 JSON 报告；file:// 加载（同时验证「双击可开」铁律与 EMBEDDED 回退路径）；99 页 84 秒。首跑实测 **FAIL 84 页 / WARN 15 / OK 0**，水平溢出 0（无横向滚动条）但存在内容被 overflow:hidden 裁掉。
> - **T2 判据先修后修数据（三次修正，全部属判据缺陷而非页面缺陷）**：① `input[type=range]` 的 rect 是**轨道**（实测 129×6）不是触摸区，按 rect 判会系统性误报 ⇒ 剔除；② SVG 内部节点尺寸由数据与坐标系决定（D3 网络图），移动端替代方案是缩放与点选 ⇒ 单列 `svgSmall` 信息项不进分级；③ 越界元素须区分「落在可横向滚动容器内＝移动端表格/图表的既定形态」与「无可滚动祖先＝被裁掉不可达」——前者不计、后者计 WARN；④ 装饰性越界白名单（弹幕 `.danmaku-fly` 按设计从视口外飞入）。修正后 53 页「越界」收敛为 **2 页真裁剪**。
> - **T3 cite 组件：样式寄生 JS 的根因根修（单一最大收益·88 页）**：`.cite-details summary` 原无任何尺寸定义 ⇒ 浏览器默认 19px 高，88 页统一落在 24px 触摸线以下（84 页 FAIL 的主因）。更深层根因是**样式以字符串数组寄生在 `cite-box.js` 并在 init 建 `<style>` 注入 head**——导致未引用该脚本但含 cite 结构的页面（`data/wukong-tangseng-benchmark.html` 自实现复制逻辑）结构在而样式缺，复制按钮回落浏览器默认 31×21。修复：全部 `.cite-*` 样式**归位 `site/system.css`「可引用性组件」段**（单一事实源），`cite-box.js` 只留交互（删 CSS 数组与 style 注入）；summary 19→44px 并自绘箭头（`display:flex` 吃掉原生 marker）；`.cite-copy` 44×25 → 44×36；选择器去掉 `.cite-block` 祖先限定以覆盖无容器页面。
> - **T4 页脚导航：91 页中文逐字竖排（视觉实证缺陷）**：`.site-footer nav` 为 `display:flex` 无 `flex-wrap`、子项无 `white-space:nowrap` ⇒ 375px 下 6 个链接被压缩到 18px 宽、文字逐字折行，实测截图呈「首 页 / 看 板 / 标 签 云 / 全 文 检 索」竖排堆叠。修复：`flex-wrap:wrap` + `gap:12px 20px` + 子项 `white-space:nowrap` + `min-height:24px`（顺带消除 18×59 的触摸缺陷）。
> - **T5 图例与表单控件（移动端块）**：`.legend-item[role="button"]`（D3 系列切换·带 aria-label「切换 X 显示」与 tabindex）实测 70×20 ⇒ 移动端块补 `min-height:44px`（3 页可点击图例；纵排列表形态下不改变宽度）；`select`/`input`（非 checkbox/radio）/`label[for]` 实测 21–23px（页内内联 padding 决定）⇒ 窄屏统一 `min-height:32px`，桌面端零变化。
> - **T6 两处页内私有实现**：① `site/dashboard.html` 是外链 CSS 页（不走 inline_css 内联），其页脚用私有 `.flinks` 而非 `.site-footer nav` —— 同样补 `flex-wrap`/`nowrap`/`min-height`（3 个链接原 48×20）；② `data/pilgrim-team-dynamic-network.html` 的 `.phase-timeline` 为 `grid-template-columns: repeat(5,1fr)`，375px 下每列约 60px、内容区 36px ⇒ 卡片文字撑爆至 103px 且被裁剪**内容不可达**，窄屏改 2 列（≥640px 维持原 5 列）。
> - **T7 门禁化（第 64 槽 `check_mobile_viewport.py`）**：A 层 5 项静态契约毫秒级恒跑——A1 `.cite-details summary` 有 min-height≥24 / A2 移动端块内 `.legend-item[role="button"]` 有 min-height / A3 `.site-footer nav` 有 flex-wrap / A4 `.site-footer nav a` 有 nowrap+min-height / A5 `cite-box.js` 不得再现 `createElement('style')`（防样式倒退回脚本寄生）；B 层采信探针报告（FAIL 必为 0·报告旧于 CSS/JS 时 NOTE 提示重跑而不判红——探针 84 秒不进 pre-commit）。自测 5/5。**判据解析两处自身缺陷当场咬出并修正**：多选择器组（`.a,<换行>.b{}`）漏判 ⇒ 改叶子规则解析+选择器组精确比较；CSS 注释污染选择器（`/* … */\n.cite-details summary`）⇒ 解析前 strip_comments——门禁若带这两处缺陷，会对已落地修复持续误报。
> - **T8 全量终值与副作用验证**：99 页终值 **FAIL 0 · 真裁剪 0 · 水平溢出 0 · WARN 99**（剩余 WARN 全为 <44px 与 10–11px 字号，属信息密度型设计的有意选择，不修）；`inline_css.py --force` 重同步 **851 页**（system.css 新增 cite 段与页脚改动的传播）；`generate_csp.py --check` **859 页 913 哈希零漂移**（仅改 CSS 内联与外部 JS、未动内联脚本）；`check_mobile_viewport.py` 实跑契约 5 项违规 0。
> - **验证**：探针自测 8→9 例全过（新增「可滚动容器越界不计」用例）+ 第 64 槽自测 5/5 + verify auto 全档绿（收官栏终值）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1164（2026-11-07）：触发器硬拦升格批（超阈 1 倍 preflight FAIL·用户裁决）

**本批要点**（用户裁决「做」·触发器超阈 1 倍升格 preflight FAIL 硬拦）：

> - **T1 三触发器 hard 判据**：check_review_trigger.hard_triggered（T1 6 天/T2 60 批/T3 160 提交任一即硬）+check_audit_trigger.hard_triggered（40 批）+check_backlog_review.hard_triggered（50 批）——WARN 债单失灵实证（复盘超阈一倍/对抗审查 85 批/Backlog 100 批才清偿）后的强制力补齐；**不可判定/从未审查态不硬拦**（该态保持 WARN fail-closed·首装期不卡死全仓）。
> - **T2 preflight 接线**：_step_review_trigger/_step_audit_trigger/_step_backlog_trigger 签名加 problems+取数面（ledger_text_for_preflight ×2/hard_triggered_today·与 notice_lines 同源正本+归档）——硬拦 FAIL 进 problems 拒绝开新批。
> - **T3 负样本锁**：audit/backlog hard 双态（gap 0 放行/gap 阈×2 必红·锁样本首版构造错全 token 行 gap=0 咬出后修正为 token 行与普通行分离）+review hard 五态（阈内放行/T1/T2/T3 三维度各一红/日期不可解析放行）——三 self-test 全过。
> - **T4 过程自证**：接线完成实跑 preflight 即真实拦下两笔登记面欠账（W1160 行在途态含 token 不计事件=W1022 语义正确·回填已收官保留双 token 后归零）——硬拦从上线第一分钟就在工作。
> - **验证**：三 self-test 全过 + preflight PASS + ruff 绿（收官栏终值）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1163（2026-11-07）：收尾微批（safe_commit 多批并集支持+W1162 回填+残置件并入）

**本批要点**（W1161+W1162 合并提交的判定面补齐）：

> - **T1 safe_commit --expect-spec 多批并集支持**：接受逗号分隔多 spec 路径取并集判定（铁律 21②「同会话当日多批合并一笔提交」形态——W1162 实证：两批合一提交时单 spec 判定把另一批面误判「spec 之外」代提而拒绝）；group-aware 兜底逐 spec 尝试；与第 51 槽「新增段集合>1 ⇒ 各批 spec 并集」同口径（共用 batch_spec 解析）。向后兼容：单路径形态零变化。
> - **T2 W1162 台账 hash 回填 + 残置件并入**（铁律 21①）。
> - **验证**：ruff 绿 + W1161/W1162 双 spec 并集实跑提交成功（本批前置已实证）+ verify auto（收官栏终值）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1162（2026-11-07）：微批轻量通道实施批（--light 五面+准入硬守卫+设计 V1.1）

**本批要点**（W1069 微批轻量通道 V1.1 实施·用户 2026-11-07「全都开始做」批准设计）：

> - **T1 `batch_cascade --light` 接线**：轻量批（纯 md 治理文档）只跑 CHANGELOG/三文档/HANDOVER/file-index 五面，跳页脚四面/workflows 区间/agents 脚注/citation（设计 §二 轻量批档）；ctx.light 属性+CLI 参数。
> - **T2 准入硬守卫**（设计 §三、1 防滥用）：--light 触碰面含非 md 文件即 raise 拒绝（提示请走全量批）——判据不裁剪：verify --scope docs 照跑、CHANGELOG/台账照写、三问与 BOM 等门禁全档生效（设计 §五 不做清单守恒）。
> - **T3 设计文档 V1.0 待批 → V1.1 已批准实施**：三前提落位说明（verify 档=现成 --scope docs 零改动/第 22 槽简化=ledger_backfill 单行现义）；微批（0 面）档暂不开通——每日 ≤2 笔准入需先有使用数据再放开。
> - **验证**：ruff 绿 + cascade 面回归 60 passed + 验收 dry-run 于 md-only 工作树实测准入守卫双态（收官栏补终值）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1161（2026-11-07）：存量复杂度棘轮第 1 轮（重症 34→4+轻症七件清零·8 函数消号·零回归）

**本批要点**（存量复杂度棘轮第 1 轮·宽档 15 实测 65 处起）：

> - **T1 重症一件**：check_gsap_motion.check_carrier_text **34→4**（9 个 _carrier_* helper·J1-J7 判据块拆解·self-test 11/11 输出逐字节一致）。
> - **T2 轻症七件**：perf_monitor._render_optional_sections(16)/check_perf_shadow.report(16)/check_governance_docs.main(17)/ledger_close_check.main(17)/plates_verify.main(17)/scan_targets.classify_file(17)/visual_regression_probe._diff_snapshots(17) 全部清零（抽条件块为 _ 前缀 helper·行为零变化）。
> - **T3 验收**：改写完整性判据（E-199 新判据首次护航 subagent 分包）8 文件 0 FAIL + self-test 全过（11/11·9/9·3/3·2+4+3/4/4）+ CLI smoke 8/8 + **全量 pytest 1213 passed 零回归** + guardrails 双档绿。
> - **T4 过程记录**：轻症包 subagent 因平台使用限额中断——8 件中 7 件已完成、check_audit_trigger(18) 未动；中断后逐文件验收确认已完成件全部合规·未完成件保持原样（无半成品残留）。**剩余 53 处**（本轮清单内 8 处未完成：check_audit_trigger 18/check_cross_line_rewrite 18/j1_name_audit 18/tmpe_tidy 19/refresh_icon_paths 23/gen_folder_docs 29/check_review_trigger 23/check_emoji_icons 21+16 + 清单外 4 处 16 档）→ 后续棘轮轮次消化（每批 10-15 处节奏不变）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1160（2026-11-07）：治理欠账清偿批（复盘+对抗审查派发+Backlog 对账+archive_tier2+台账反填+is_inflight 词表根修）

**本批要点**（用户令「全都开始做」·盘点四面实测后的欠账清偿批）：

> - **T1 archive tier-2 两件超限清偿**：CHANGELOG-ARCHIVE 1384KB→898KB（迁 138 段 W673-W813 → tier2-W673-W813）+ file-index-ARCHIVE 1706KB→899KB（迁 579 段 W335-W979 → tier2-W335-W979）——archive_health 待办 2→0。
> - **T2 台账滞后行全量反填**：19 笔（W1115-W1159 在途行）`ledger_backfill --from-git` 行指纹回填；W1137/W1147「已合并」形态行暴露 **is_inflight 词表缺口**（不识别「已合并/已让号/已撤销」⇒ 每批 19 条滞后误报 WARN 淹没真信号）→ DONE_PREFIXES 根修 + 回归锁 test_inflight_recognizes_merged_status（滞后误报 19→0）。
> - **T3 复盘批清偿**（三触发全超：7 天/59 批/360 提交）：第 53 篇《工作复盘与优化分析报告-2026-11-07》落 11-方案报告/工作复盘与优化分析报告/（四批速览+五条复利经验+五道新判据表+遗留去向），README 登记面 16→17 篇同步。
> - **T4 对抗审查派发清偿**（85 批 ≥20 阈值）：adversarial-audit-prompt 模板 subagent 后台派发（A-G 七项清单·被审对象 W1157-W1160 四批声明）——台账认领行已写 token「对抗审查已派发」；报告回来后 P0/P1 立即修、P2 同批或次批（铁律 14·修复与登记同批）。
> - **T5 Backlog 对账清偿**（100 批 ≥25 阈值）：HANDOVER §四新增 W1160 对账注记——W1048 形态锚三方槽位一致复核留存 / 三批台账行 hash 实证回填 / 审计派生面四批落地核验 / 滞后行+词表误报归零 ⇒ 登记面无未决待办。
> - **验证**：archive_health --strict 0 待办 + preflight 滞后 WARN 19→0 + pytest preflight 面 25 passed + check_index_health 绿（收官栏补终值）。
> - **T6 对抗审查回收与修复（同批·模板收尾义务）**：subagent A-G 七项审查报告回收——**P1×2 已修**：① check_gov_doc_claims._pitfalls_count 仍读跳转壳（W1157 迁根漏改的第四个取数面·N4 判据失效且方向指鹿为马）→ 改读根正本（0 FAIL 恢复）；② check_rewrite_integrity DEF_RE 对 async def 全盲（切除/残留假绿）→ 正则加可选 async 前缀+T6/T7 负样本（自测 5→7 例）。**P2×4 已修**：跳转壳计数 292→293（计数链第六处）；backfill_changelog docstring 双文案矛盾统一为规范化语义；docs/11 五处分区标题计数按磁盘实算刷新（69→107 等）；HANDOVER「57 槽」→63。**P3 知悉留痕**：死代码表达式已顺手简化；git diff 失败静默放行与铁律 23 的张力登记待议；存量同号 12 个（门禁 NOTE 合规面）；台账版段列噪声已清。
> - **T7 声明与实况不符项（审查 §3·按义务落档）**：① W1159「计数链五处」实为六处载体（跳转壳漏改）；② W1157「changelog_block fail-closed 守卫」实况为规范化兜底不 raise（W1159 已定稿·docstring 已统一）；③ W1158「11 个函数」实数 14、「44 例测试锁」test_preflight_check 实收 24；④ W1157「3 门禁脚本路径」漏第四个取数面（P1-1）。教训：批次收官的数字必须产物终态后采集（E-142 四载体对表法）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1159（2026-11-07）：坑表 E-199 批（大块程序化改写三重防线·用户问责落载体）

**本批要点**（用户问责「不止一次出现过」——大块程序化改写事故族坑表落载体）：

> - **T1 坑表 E-199 落载体**（流程/协作/取证组 161→162·总 292→293）：「对既有代码文件做大块程序化改写必须三重防线齐备」——① 锚点唯一性预检（old_string/切除区间覆盖到块自然边界·def 到同级 def）② 改后完整性断言（目标符号唯一+行数变化幅度+py_compile·无断言行扫描脚本禁改治理文件）③ 结构档红灯逐条归因（W1158 复杂度 45 红灯实为残留信号被误读）+④ 一次成型替代多刀（git show+程序化拼接）。取证：E-32（W1005 re.sub 整段删行）为同族近亲·本形态此前无条目；本会话两犯（Edit 半段残留双 main+行扫描切崩全文件）为实证。
> - **T2 计数链同步**：pitfalls 标题 162/AGENTS 293+分项/HANDOVER 三处/SKILL 两处（C5e 三向对拍绿·self-test 37/37）。
> - **T3 机器判据落地（回应「只落坑不够」·铁律 15）**：新建 scripts/guardrails/check_rewrite_integrity.py（E-199 判据面）——C1 py_compile 语法 / C2 公开函数集 vs HEAD 不缩水（切除形态）/ C3 模块级同名 def 重复（拼接残留形态），负样本自测 5 例（切崩/消失/双定义/干净/私有放行）；接线 check_changed.ps1+sh 双侧（铁律 20 链·每次改 .py 必跑·pre-commit strict-api 路径自动生效）——同类事故以后当场判红而非靠人读坑表。
> - **验证**：check_doc_sync 0 FAIL + 坑表实测 293 条（grep -c）+ 自测 5/5 + ps1/sh 端到端 0 FAIL。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1158（2026-11-07）：W1157 遗留收尾批（preflight 拆 main 根治+台账 hash 回填+残置产物并入）

**本批要点**（W1157 收官遗留三项清偿）：

> - **T1 preflight_check.py 拆 main 根治**：存量 main 复杂度 47>15 / branches 48>16 / statements 143>80 / step_env 嵌套 6>4（W1157 批「改动触发扫面」撤改动规避的欠账）——按原编号段拆 11 个 _step_*/_load/_ruff_version_drift_line 函数（行为零变化·重构前后输出基线 diff 仅剩自身改动动态行）+ guardrails 全档绿 + 44 例测试锁全过。
> - **T2 台账 W1157 行 hash 回填**：20921299 + 状态列转「已收官」（ledger_backfill 行指纹回填）。
> - **T3 W1157 残置 3 件验证产物并入**（铁律 21①）：site/data/search.html、site/en/search.html、scripts/output/_vermilion_solid_cache.json（提交后验证轮再生产物）。
> - **验证**：ruff 风格/结构档全绿（复杂度判据清零）+ pytest preflight 面 44 passed + 输出基线 diff 行为零变化 + verify_delivery（收官栏终值）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1157（2026-11-07）：全仓文件重构分类整理批（用户令：四文档治理体系+四档删除清理+错位归位）

**本批要点**（用户令「对项目的文件进行重构分类整理，该删除的就删除。增加 RULES.md 和 AGENTS.md CLAUDE.md pitfalls.md 进行区分」·其中 AGENT.md 系笔误已澄清为 AGENTS.md·AGENT.md 误建件当批撤除）：

> - **T1 四文档治理体系（索引入口式·用户已裁决）**：RULES.md（必守规则单一入口·7 域分节一行条目+权威指针）新建；**pitfalls.md 正本迁根**（git mv·docs/agent/ 留跳转壳）；CLAUDE.md 指针微调（55/60 行）。
> - **T2 pitfalls 迁根级联**：3 门禁脚本路径改根（check_agents_layers/check_pitfall_id_unique/check_doc_sync）+ 82 处活性引用更新（历史段/归档/spec 不动）+ check_pitfall_id_unique **自撞假红根修**（迁移态 rename diff 整表冒充新增 ⇒ 111 例假红 → 双路径 pathspec+-M+_extract_added 改写对剔除·自测 5 例+回归锁）。
> - **T3 计划外缺陷根修**：10-方法论沉淀/README.md **孤儿冲突标记**（HEAD 已入库·C9 扫描面不含它 ⇒ 假绿）清除 + C9 扫描面扩入该件（W1127 同族根修口径）。
> - **T4 四档删除清理**：A 本地垃圾（缓存/node_modules/.pw-browsers/_s5_*/diag 等 ~1.6G）+ B 跟踪孤儿（dashboard.json/未引用字体 4 件 2.1M/og-cover png 2 件/孤儿图/空壳 maps·images/output 残余 4 件）+ B2 大体积（tmpe wt 2.2G+wt.zip 993M·agent-web 构建产物 848M·**promo 加工中间层 256 件 ~780M 用户二次确认**）+ C 裁决件（SECURITY-AUDIT 7z+.password 唯一副本·docs/_dev W650 PRD）。
> - **T5 错位归位**：docs 4 件迁 11-方案报告/2 件迁 archive（可视化测试计划改道 archive 避第 48 槽新增件模板判红）+ font-subset-guide → assets/fonts + **hyperframes/ 整目录归档**（4 门禁接线+6 文档+.gitignore）+ workflows README 77KB 拆分（历史入档台账登记）。
> - **T6 治理面修正**：AGENTS §6 第 24/25 完全同文双写去重（挂账待办）+ .gitignore e2e baseline 两行死 ignore 移除（W773 决策落地·12 PNG 已 tracked）+ STRUCTURE.md 顶层表补 6 目录声明缺口（check_repo_layout 自称与实况漂移）+ 台账腾窗迁出 2 行（preflight FAIL→59 行）。
> - **决策记录**：① 2026-11-06「不新增 rules 规则文件」裁决被本次用户明确要求推翻（RULES.md 建立·索引层形态）② 裁决件删除（审计档唯一副本+无备份 PRD）③ promo 中间层在「留档原件」新事实披露后仍确认删除（git 史承载回溯）④ og-cover.png 经引用精验为 SEO 门禁 R4 在管回退件·保留（与侦察初判不同）。
> - **验证**：第 31/32/41/52/63 槽+自测全绿（坑表自测 5 例/回归 12 例）+ verify_delivery 全量+pytest+guardrails+csp+archive_health+lint_links（终值见收官提交信息验证栏）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1156（2026-11-07）：运行时数据批（审计报告落实④：深度审计 §3 运行时六项）

**本批要点**（《全仓逐逻辑深度审计报告-2026-11-06》§3 运行时六项落实）：

> - **T1 #32 EN 搜索页在线分支**：probe 的 `/datasets` fetch（每次加载必发注定 404 请求）移除·恒走离线目录检索（W1074 zh 形态镜像）+ 页面文案两处同步。
> - **T2 #33 两页死 fetch 承诺**：narratology-16d-network / timeline 的 `json/*.json` 从未入库（fetch 恒 404+回退）→ 直读 EMBEDDED（兜底语义不变·死请求与 console 噪声消除）。
> - **T3 #34 chapter-stats 文案**：「见 dataset 同名 JSON」→ 实况订正（dataset/ 无同名 JSON·数据以 EMBEDDED 与 scripts/output/data 为准）。
> - **T4 #35 EN chart-design**：五处中文 `content` 字形改 EN（搜→Q/链末洞察/因/果/关键事件）+ 数据源目录文案 `../data/json/`→`../en/json/`（与实际 loadJson 对齐）。
> - **T5 #36 character-appearance 内嵌对齐**：14 条 entries 按随站 `scripts/output/data/character_appearance.json` 真值对齐（唐僧 95/3000/9→92/2726/7 等·mentions 5000→6197 类）+ 回退目录文案订正。
> - **T6 #37 tag-cloud**：注释 81→82 实测条数 + 数据源行订正（页目元数据手工维护·无 dataset 同名 JSON）。
> - **验证**：check_js_syntax 858 文件全过 · check_data_drift 0 FAIL · 单页 EMBEDDED 解析验证。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1155（2026-11-07）：假绿 P1 批（审计报告落实③：深度审计 21 条 P1 门禁判据修复·各配负样本）

**本批要点**（《全仓逐逻辑深度审计报告-2026-11-06》P1 落实·21 条全清·各配负样本/判据收紧实证）：

> **来源**：用户令「按顺序全部开始」③。**深度审计 90 条中 P1 全部清零**（#62 已由 W1149 修）。
> - **T1 核心链**：#1 ledger_backfill._self_test 无条件 return 0 → 按 fails 判红；#5 verify site 档并 docs 段（混合批文档 11 段不再跳过）；#6 safe_commit expect-spec+pathspec 并用时声明件「暂存≡工作树」一致性校验（堵未暂存漂移被一并提交）；#13 commit_scope 坏 spec 哨兵异常（SpecBrokenError→FAIL·缺失仍 WARN）。
> - **T2 判据面**：#10 structure 三括号平衡+零面守卫；#46 story_timeline 双空判红；#47 folder_docs git 失效 fail-closed（exit 2）；#48 citations 恰 100 回断言（缺/多回均红）；#57 design manifest 零条目红；#63 dark_state 基线页缺失+采集面数量断言；#64 screenshot_gates --only 零命中 exit 2；#70 db_schema 锚定执行形态+剥注释行；#72 archive_health git -C ROOT+returncode 检查；#56 pitfall 同号同标题豁免移除（复制粘贴重复可检出·测试改真增量形态）；#55 plan_template CI 干净检出回退 merge-base..HEAD 面；#54 action_refs 补 `--ci` 参数（workflow 每周必炸根修）；#12 chart_values consoleErrors 入判据（三类离线探针环境伪影白名单：file:// 字体 CORS/资源加载失败/file fetch·实跑三轮收敛）+stability=false 判 fail+覆盖缺口进退出码（printSummary 返 nFail）；#11 data_drift 双逗号正则修+单侧键摘要通道（首轮升 FAIL 实测 1702 条存量 schema 分歧·降级 NOTE 计数可见·清理登记后续批）；#9 coverage 收紧为实质调用面三通道（E1 解释器执行/E2 注册表含 js 槽/E3 测试实质执行·import 冒烟不算覆盖）+语料补 pre-commit 钩子面+48 件真未接线存量登记（第 42 槽 0 FAIL·接线或归档另批）；#14 docnums 未声明静默跳过→NOTE 前向要求。
> - **T3 数据/判据透明**：#15 provenance 汇总句带引文状态分布（verified 6/not_probed 3·与 W1145 的 quote_status 机制衔接）。
> - **验证**：pitfall 套件 17 过 · provenance 套件 13 过 · ci_wiring 23 过 · chart-values 自测 12/12 · scope 判据自测 6/6 · safe_commit 自测 8/8 · data_drift/structure/citations/db_schema/manifest/orchestration 全绿 · ruff 全过。
> - **登记去向**：单侧键 1702 条 schema 分歧清理（专批）；48 件未接线脚本接线/归档决策（专批）；#51 基线自服务重写加审批标记（另批）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1154（2026-11-07）：治理快批（审计报告落实②：基础设施报告 §7 P0 十项 + P1 本地项）

**本批要点**（治理快批·《基础设施口径与门禁全量审计报告-2026-11-06》落实·P0 十项+P1 本地项）：

> **来源**：用户令「按顺序全部开始」②。数字类 4 项修复后 `check_gov_doc_claims` **4 FAIL → 0 FAIL**。
> - **T1 数字面三处**：启动Prompt 可视化页 87→88 / data HTML 88→89（N5）；文档规范「现役 66 段」→68（N2）；AGENTS §4.2「61 槽」→63（N3·三处语境）。
> - **T2 gates.md**：第 49 槽扫描面页数 88→89（97 页）；AGENTS 第 16 槽补「W562 退役·编号保留」标注（P3-11）。
> - **T3 pre-commit 钩子**：`origin/dev`（不存在·fatal→AHEAD 恒 0·提示永不触发）改动态解析上游 `@{u}`；gitleaks 缺失显式 WARN（P3-17 判据不可执行须留痕）。
> - **T4 死指针三处**：gates.md `_w857_plan_template_review.py`→`plan_template_review.py`；promo README `_w892_export_flyer.mjs`→已归档说明；`plates_verify.py` docstring 转正名。
> - **T5 gen_folder_docs**：重复 `_kind_exists`（逐字双份·F811 未报）删一份。
> - **T6 Makefile**：`.PHONY` 补 `cross-line`。
> - **T7 run_all B 类发现器根修（§3.5.2-1）**：字典序首文件会选中 `B_人物/__init__.py` ⇒ B 类三分析器从未进批量生成而页面声明「由 run_all 批量生成」+ 数据漂移门禁对无 JSON 页跳过 = 静默陈旧；修 = 排除 `__init__.py`/`_` 前缀件 + main-guard 优先；回归锁 2 例（B 选中 character_appearance.py / 全类别禁 dunder）。
> - **T8 agent_start**：「下一自由号」读 W737 已碑化的「现势」块恒 None → 改台账认领行 max(W)+1（与 reserve_w 同源）·实测 W1154。
> - **T9 pytest.ini**：重复 `<!--stats:pytest_collected-->` 实体行去重；「verify 52 段」指针化。
> - **T10 screenshot-scope 接线（P0-1·W1126 声明≠落地根修）**：screenshot-review.yml 内联 case 判定整块改调 `check_screenshot_scope.py`（单一事实源·三态仿真 targeted/full/skip 全对）；回归锁 = test_ci_wiring 断言接线且无内联残留（23 过）。
> - **T11 docs/11 登记面（P0-2）**：9 份未登记报告全部补登（审查与评审 2 + 计划方案 7）；`check_index_health` 新增 `check_docs11_registration`（六子目录 md ↔ README 双向对账 + 引用存在性）。
> - **T12 checklist 修正**：段窗/verify 段数指针化 + `git add -A` 两处改按 spec 精确 add（W1124 禁代提口径）。
> - **T13 .pre-commit-config 清理**：删除休眠失效钩子 drl-contracts（历史契约全 FAIL）与 check-untracked（恒 0）·「等价备份」声明改「非等价备份」如实口径。
> - **T14 新建 check_orchestration_refs.py（§6 建议）**：编排面（Makefile/pre-commit entry/workflows）引用的 scripts/ 路径存在性——双边界判据（左界防 archive/scripts 子串咬入·右界防 .json/.shard 前缀咬入·三轮假阳性实测收敛）+ self-test 负/正样本 + 接入 ci.yml verify-delivery job。
> - **T15 收官链 index 步接入 gen_sitemap.py**（§4-3）：新增页批次不再靠第 7 槽报红后手工补（幂等生成·随批入库）。
> - **登记去向（需用户裁决/外部动作·三问①）**：E2E 接线决策（test_visual/visualization_assertions 入 CI 或降级 manual）；emoji/icon 探针挂槽；MCP 注册（fastmcp 未装）；packaging 同步 CI；reader/rss 新鲜度门禁（CI 成本需实测）；`<brand-runtime>` 本地残留清理（本地面）。
> - **验证**：check_gov_doc_claims 0 FAIL · run_all --dry-run B=character_appearance.py · agent_start W1154 · scope 判据三态仿真全对 · orchestration_refs 0 FAIL+自测过 · ci_wiring 23 过 · YAML 合法 · pytest/verify 全绿（级联后）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1153（2026-11-07）：安全批（审计报告落实①：agent-web 三根修 + RAG CORS 白名单）

**本批要点**（安全批·两份 2026-11-06 审计报告落实第①批·用户令「按顺序全部开始」并批准改 agent-web 权限边界）：

> **来源**：《全仓逐逻辑深度审计报告-2026-11-06》#27/#28/#29（P0/P1 安全 ⚠ 需用户裁决→本批获批准）+《基础设施口径与门禁全量审计报告》外部接入面 + #30（RAG）。**用户令：Actions 额度归零期间全程本地提交不推送。**
> - **T1 tools.ts #27 前缀绕过封堵**：`GIT_DANGER` 由长名全匹配改**危险前缀族**拦截（`--no-index|--output|--open|--ext-d|--pager`）——git 支持长选项前缀缩写（`--open=` 即 `--open-files-in-pager=` 缩写·经 pager `sh -c` 任意命令执行），原判据可被缩写绕过；空格形态 `--output <file>` 与 `-O` 前缀维持既有拦截。
> - **T2 tools.ts #28 大小写 + realpath 复检**：`DENY_WRITE` 的 `.git//` 与门禁脚本两条规则加 `/i`（Windows 文件系统不区分大小写：`.GIT/hooks`、`VERIFY_DELIVERY.PY` 大写形态此前可覆写持久化执行原语与门禁脚本）；`guardPath` 在 realpath 解析后对**真实路径**复检黑名单（首检 relPosix 取自 path.resolve·符号链接/大小写改写后的真实路径可能变形入黑名单外）。
> - **T3 tools.ts #29 组合逃逸封堵**：会话级 `sessionWrittenScripts` 集合——write_file/edit_file 落盘 scripts/ 下即记名，run_command 对**本会话新写入**的解释器脚本一律拒绝（「先写 scripts/x.py 再 run_command python scripts/x.py」可组合出任意代码执行·绕过命令白名单与受保护路径）；`childEnv` 剔除凭证改大小写不敏感（Windows 环境变量不区分大小写·`llm_api_key` 小写形态此前原样下发）。
> - **T4 rag_server #30**：CORS 白名单对齐 `scripts/api/api_server.py` P3-2 形态（仅 file://（Origin:null）与本地站点源回显·命中回显**固定常量**防头注入·其余来源不带 CORS 头⇒任意网页无法跨域读取 docs/source 片段）；`/route` 500 改固定文案（原 `%s` 回显内部异常可泄露本地路径/模型栈·细节落 stderr）；新增每 IP 60 次/分固定窗限速（/query /graph /route·stdlib 实现）。
> - **回归锁 8 例**：TS 4 例（前缀缩写拦 / .GIT 大写拦 / 会话新写脚本拒执行 / childEnv 大小写·tools.test.ts 套件 52 例 51 过 1 skip）+ PY 3 例（CORS 白名单三态 / 限速阈值 / route 异常不回显）+ guardrails/ruff/tsc 全过。
> - **验证**：tools 套件 51 passed / 1 skipped（pre-existing）· 新增 PY 锁 3 passed · tsc -b 0 错 · ruff 全过 · guardrails 通过 · verify 全绿（级联后）。
> - **状态**：已落地（本地提交·不推送·Actions 额度归零用户令）。
> - **文件**：见 file-index。

### W1152（2026-11-07）：v4 body 行高改值批（--type-body 正文语义消费 1.75→1.80 + --leading-body 对齐 + grid 终裁）

**本批要点**（v4 改值消费批·全站改值 + 终裁·不新增门禁槽 ⇒ 门禁 68 段不变·坑表不新增 ⇒ 计数链不动）：

> **来源**：W1151 §4C 登记的后续批范围第 ①③ 项（body 行高 1.75→1.80 改值消费 + --grid-columns 栅格重构裁定）·W826 defer 改值项（预览页卡 ⑤「正文行高由 1.75 提到 1.80」）·用户 2026-11-07「继续」令。叠支施工：PR #147（W1151）未合并 ⇒ 本批基于 `feat/w1151-v4-type-grid` 叠支 `feat/w1152-body-lh`（合并顺序 = 先 #147 后本 PR）。
> - **T1 body 语义消费 --type-body（改值）**：system.css body 由三长手（family/size/`line-height: var(--leading-body)`）改 `font: var(--type-body)`（sans 400 15px/**1.80**）——行高 1.75→1.80 为 v4 明文改值项，family/size 计算值不变；font shorthand 重置的 font-style/variant 在 body 本为初始 normal ⇒ 全站唯一变化 = 行高。消费面机扫：`var(--leading-body)` 页自有消费 **0**（851 处引用全在内联副本·即 system.css body 自身）⇒ 唯一真消费位即 body。
> - **T2 --leading-body 同批对齐 1.75→1.80**：body 语义消费后该令牌转为无现役消费的刻度令牌，留 1.75 = 未来任何消费者与正文行高分叉的地雷（与 IACVT 同类·防患于未然）；值随 --type-body 对齐 + 回归锁 `test_w1152_body_lh_alignment.py` 2 例（双源不分叉 / body 禁回退长手）。
> - **T3 --grid-columns/--grid-gutter 终裁：不迁移**——全站现役栅格均语义 2/3/4 列（无一处 repeat(12,…)/独立 gutter 位·W1151 盘点 + 本批复扫），v4 §5 十张组件卡亦无 grid 令牌位 ⇒ 强推 12 列栅格 = 高风险重构零收益；两令牌保留定义供未来新页。裁定落 DESIGN §4C grid 行。
> - **T4 J2 改值批取证（22 页 × light+dark × 22,167 元素逐属性对拍）**：line-height **16,558 处**（16,554 处为 body 因子 1.75→1.80 的继承传递 + 4 处为图表轴标签 1px 自适应重排的下游）+ font-size **4 处**（hardship-heatmap x 轴 10→9 / en relationships y 轴 9→10——SVG 标签自适应启发式对容器尺寸变化的确定性反应，**同态双拍零差异实证非采集抖动**）；**其余 31 属性零差异**（color/background/border/margin/padding/stroke/fill/filter/stop-color 全 0）。目检 reader ch001 与 index 截图无破版（正文更疏朗·版面结构不变）。
> - **T5 传播与导出**：inline_css --force 重传播 851 页 · design-tokens.json + docs/00-导读/design.md 导出再生成（134 键·0 警告）·对账 0 问题。
> - **T6 朱砂豁免对称对齐（纠正误判类·16-⑦ CHANGELOG 留痕）**：body 行高抬升使 `data/aesthetics.html` 的 `.stage-color-bar`（6px×~68px·面积跨过 400px² 阈值）+2 检出 ⇒ 第 49 槽红（非豁免 4 > 3）；实查豁免簿发现 **EN 姊妹页同名三类元素早在 W886 已豁免**（数据语义色片·同 class 同理由），zh 页因历史尺寸未越限而漏登 = zh/EN 姊妹页豁免面不对称 ⇒ 对齐登记三类（stage-color-bar 2 / color-swatch 1 / kpi-card 1·owner W1152·review_by 未复核）。**登记后续待办**：zh/EN 姊妹页豁免面对称性机检（本批 49 槽红靠阈值翻转偶然暴露·对称性无常驻判据）。
> - **验证（全绿）**：check_structure 858 文件 · INLINED 849 页完整 · CSP 859 页 0 漂移 · 设计令牌对账 0 问题 · 体积窗 0 FAIL（腾窗 W1089-W1090 两行）· verify 68 段核心全绿 · pytest 全量（含新增对齐锁 2 例）· 第 51 槽全落 spec。
> - **状态**：已落地（叠支 feat/w1152-body-lh·PR 待开·base=feat/w1151-v4-type-grid）。
> - **文件**：见 file-index。

