# Simon Willison 方法论，及对 xiyouji 的可借鉴之处

- 日期：2026-12-26
- 说明：以一手来源为主（simonwillison.net 博客与 Agentic Engineering Patterns 指南、llm/Datasette 文档）；二手汇总只作线索并标注。英文短句为原帖短引，长文只做摘要；标「xiyouji 改编版」的是本文结合项目现状写的版本，不是他的原话。
- 来源：[Agentic Engineering Patterns 指南](https://simonwillison.net/guides/agentic-engineering-patterns/)（2026-02-23 起连载，活文档）、[Vibe engineering](https://simonwillison.net/2025/Oct/7/vibe-engineering/)、[The lethal trifecta](https://simonwillison.net/2025/jun/16/the-lethal-trifecta/)、[Datasette 小数据演讲](https://simonwillison.net/2021/Jul/22/small-data/)、[llm 日志文档](https://llm.datasette.io/en/stable/logging.html)（官方文档）、[evals 标签页](https://simonwillison.net/tags/evals/)、[context-engineering 标签页](https://simonwillison.net/tags/context-engineering/)。

## 一句话心法

**写代码已经便宜，写好代码没有；把省下的成本花在测试、理解和囤积可复用解法上，并对产出保持可审计的负责。**

土豆姐逼的是目标上限，Simon 测的是质量下限。两人验收观一致：声称完成不算数，跑出来、测出来、能解释才算数。

## 核心方法（8 条）

### 1. Writing code is cheap now（代码便宜，好代码不便宜）

指南第一章。几百行干净带测试的代码过去要一整天，工程习惯全建在「编码时间贵」上；agent 把打字成本打到近零，旧直觉全部失效。好代码的定义他列了九条：能跑、**我们知道它能跑**、解决对的问题、错误处理可预测、简单最小、有测试保护、文档与现状一致、为未来变更留余地、以及无障碍/安全/可维护等「ilities」。新习惯：直觉说「不值得花时间」时，先异步发一个 prompt，十分钟后看结果，最坏只是浪费 token。

### 2. Hoard things you know how to do（囤积你会做的事）

博客、TIL、一千多个 GitHub 仓库、tools.simonwillison.net 的单文件 HTML 工具，全是「我证明过能做的事」的收藏。关键不是收藏本身，是**重组**：新任务 = 两个已有可运行示例的组合（他的 OCR 工具 = Tesseract.js 示例 + PDF.js 示例，一次 prompt 成功）。agent 时代囤积更值钱：技巧只需搞懂一次，写成带可运行代码的笔记，agent 以后自己来查、自己克隆到 /tmp 参考。

### 3. AI should help us produce better code（用 AI 提高质量，不是降质换速）

降质交付是选择，不是必然。技术债大多是「简单但耗时」的修复（API 改名、去重、拆大文件），正适合异步 agent 在分支里慢慢啃，人只看 PR：好就合、差一点就再 prompt、烂就扔。质量改进成本低到可以对小毛病零容忍。选型也不用吵：探索性原型加压测，多个方案并行试。结尾借 Every 的 compound engineering：每个项目结束做复盘，把学到的写回指令和工具链，小改进复利。

### 4. Anti-patterns（反模式：别把未审代码甩给协作者）

目前指南只写了一条，但很硬：**不要提交你自己没审过的 PR**。几百行 agent 代码没验证就发出去，是把活转嫁给 reviewer——他们自己也能 prompt。好 PR：能跑且你确信、小到可审、带背景说明、PR 描述也审过（agent 写的描述很像回事）。附证据：手动测试记录、实现选择注释、截图视频。

### 5. Red/green TDD + First run the tests（两个四词 prompt）

「Use red/green TDD」：先写测试、确认它红、再实现到绿。防 agent 两大通病：写不能跑的代码、写没人要的功能。跳过红阶段的风险是测试本来就过、根本没测到新实现。「First run the tests」：新会话接手旧项目先跑测试，一举三得——agent 学会怎么跑、从测试规模感知项目复杂度、进入测试心态。两者都是把模型已内化的工程纪律用四个词唤醒。

### 6. Agentic manual testing + Showboat（让 agent 手动测，并展示过程）

测试全绿不等于能用（启动就崩、UI 缺元素）。让 agent 用 python -c、curl 探索 API、Playwright/Rodney 驱动真浏览器截图自查；发现问题用 red/green TDD 修，顺手沉淀成永久测试。他自研 Showboat 记过程：note 写说明、exec 记录命令和真实输出、image 贴截图。exec 是关键——防 agent 把「希望发生的事」写进文档冒充证据。

### 7. Linear walkthroughs + Interactive explanations（偿还认知债）

vibe coding 产出能跑但人不懂的代码，是认知债。解法：让新 agent 实例逐文件线性讲解，代码片段必须用 sed/grep/cat 拉取、不许凭记忆复述（防幻觉）。他 40 分钟 vibe 出的 SwiftUI 应用，靠 walkthrough 反而学会了 SwiftUI 结构。算法类理解不够时，让 agent 做交互动画解释，成本已近零。

### 8. Subagents 与上下文管理

子代理的本质价值是**保根上下文**：新鲜窗口做探索/测试/调试，只回摘要。并行和专家分工是次要收益，别拆几十个专家——根 agent 自己能干，缺的只是 token。上下文工程上他认同 Drew Breunig 的四种腐烂（poisoning/distraction/confusion/clash）和「context is not free」：每个 token 都在影响行为，大窗口不是邋遢的借口。

## 划线标准：vibe coding vs agentic engineering

他的定义很干净：vibe coding 是 Karpathy 原义——prompt 驱动、不关心代码怎么工作、看起来能跑就接受，适合原型和玩具。agentic engineering（他先叫 vibe engineering，后改名）是专业者用 agent 加速、同时对产出**自豪且确信地负责**：能审、能测、能解释、能维护。划线不在「AI 写了多少」，在「人是否还担责」。他还指出 LLM 奖励既有好习惯：自动化测试、先规划、好文档、版本控制、CI、code review 文化，缺哪样 agent 就在哪样上翻车。

## 实验方法：transcript、llm、失败也报

- **公开 transcript**：指南和博客大量链接完整会话记录，读者可复查 prompt 和过程，不是只报结论。
- **llm CLI**：他自研的统一模型接口，默认把每次 prompt 和 response 记进本地 SQLite，可 SQL 查询、可搜索、可导出。prompt 在他手里是可版本化、可复现的工程产物，不是聊天记录。
- **TIL 文化**：小发现当天写成短笔记，博客、TIL、工具站三层沉淀，正是第 2 条囤积的日常形态。
- **失败也报**：实验帖带翻车记录；evals 上他直言这是 AI 工程最难的问题、谁声称有标准答案谁可忽略，他自己做到第三版工具（smevals）才觉得对。

## Datasette / SQLite / 单文件哲学

Datasette 源于数据新闻：把 SQLite 文件变成可浏览、可筛选、每行有 URL、可导出 JSON/CSV 的只读网站。底层主张：**small data**（装得进手机的数据）用 SQLite 就够，单文件、无服务器、只读发布便宜且安全（只读模式下 SQL 注入从漏洞变成交互方式）。baked data 模式：不常变的数据把只读库和应用一起部署，更新就是重建再部署。tools 站的单文件 HTML 工具同理：无构建、可复制粘贴、解决一个具体问题。

对 xiyouji 的启示很直接：852 文档 + 44 数据集 + 实体/图谱/路线，完全是 small data。内容包现在是 Markdown+JSON 散文件，缺一个「可浏览、可查询、每条有稳定 URL」的数据层视图——这正是 Datasette 式页面，或把内容包编译成单个 SQLite 随站发布（baked data），阅读站和 MCP 都从它读。

## evals、prompt injection、context 的代表主张

- **evals**：最难的工程问题；小评测集、任务/配置/运行/评分分离（smevals 的词汇：eval、task、config、run、grader、check），评分与运行解耦，同一批 run 可换 grader 重评。
- **prompt injection / lethal trifecta**：他 2022 年造了 prompt injection 一词。致命三件套 = 私有数据访问 + 不可信内容暴露 + 对外通信能力，三者齐全必被攻破，防御是拆掉任意一条腿（最易拆的是外发通道）；能进你上下文的 token 就等于控制你的 agent，YOLO agent 必须沙箱。
- **context engineering**：比 prompt engineering 更准的词——核心技能是给任务备齐「恰好够」的上下文；上下文不是免费的，腐烂四型要靠隔离、裁剪、卸载（plan.md 这类文件）治理。

## 与土豆姐对照

| 维度 | 土豆姐 @poteto | Simon Willison |
|---|---|---|
| 目标设定 | 妄想型，拉高上限逼结构解 | 代码便宜了就多试，异步 prompt 探路 |
| 验收 | be empirical，机器判定 | red/green、手动测、Showboat 展示过程 |
| 文本态度 | 散文是负债，消融不过就删 | 文档是资产，囤积可运行示例供 agent 查 |
| 并行 | 海量并行 PR、过夜合约 | 多 agent 并行但强调审 PR、别甩未审代码 |
| 写作 | writing is thinking，不让 AI 代写 | 博客观点必须自己写，LLM 只校对 |
| 失败观 | 失败转检查，不写新散文 | 失败公开记录，transcript 可复查 |
| 风险观 | 授权边界靠合约预答 | lethal trifecta，结构上拆腿 |

最大相同：验收实证、写作不外包。最大不同：文本观——土豆姐删散文，Simon 囤笔记。调和点其实清楚：**给 agent 的指令散文要删，给未来的自己的可运行示例要囤**；xiyouji 的账本是前者，内容包和工具是后者。

## 对 xiyouji 与其他项目的映射

### 已经在做的

不变量注册表+CI（他的测试纪律）、拒答/排序评测集（evals 小集+留出纪律）、消融盲评、极简 AGENTS（上下文不免费）、子代理保根上下文、PR 不擅自合并（不甩未审代码的变体）。

### 可新增（按性价比）

1. **Linear walkthrough 接手新站/旧站**：重启阅读站前，让 agent 对 site/ 和内容包各做一份 Showboat 式线性讲解，片段用 grep 拉取。旧站是典型认知债，先还债再决定形态。成本半天，收益是新站选型有据。
2. **Datasette 式数据浏览页**：把实体/图谱边/路线站/引文核验结果编译成单个 SQLite，做只读可筛选页面（或 Datasette Lite 纯前端版）。既是读者功能，也是你自己的数据质检界面；baked data 与内容包单源不冲突，构建时生成、不入库。
3. **red/green 用在导读与工具改动**：以后改 guide_retrieval.py 先加失败评测题再修（拒答那次其实已是这个顺序，固化成规矩）；新工具先写检查再实现。
4. **transcript 式决策日志**：重大阶段保留 prompt+产物+验证输出的 Showboat 文档进 reports/，替代散文复盘。消融报告已接近，差的是命令输出原文。
5. **囤积重组清单**：把你 12 个仓库的可运行示例做索引（哪个仓库证明了什么），派活时让 agent 先查囤积再动手。poteto_methods 技能可加一节。
6. **lethal trifecta 自查**：给 GateKeeper/agent 治理仓库加一张三件套检查表，凡 agent 同时握私有数据+读外部内容+能外发，必须拆一条腿或沙箱。

### 不要盲抄

- **一千个仓库式囤积**：他的囤积靠二十年博客习惯；你照抄数量只会再造账本。囤索引和可运行示例，不囤过程记录。
- **多 agent 并行铺量**：他自己也警告未审 PR；你的审批点（合并/删除/外发）保留。
- **单文件 HTML 工具泛滥**：tools 站适合小工具，xiyouji 阅读站是长期产品，别用一次性页面替代架构。
- **把 evals 工具化过度**：smevals 是第三版才对；你的评测 JSON+检查器已够用，先用好再说。

## 可直接复制的 xiyouji 改编版提示词

接手陌生代码（linear walkthrough）：

```text
对这个仓库做 linear walkthrough：逐个关键文件讲解它做什么、和谁配合。
代码片段必须用 grep/sed/cat 拉取原文，不许凭记忆复述。
用 Showboat 形式记录：说明、命令、真实输出分开写。
最后列出你没搞懂的地方，不要猜。
```

改导读/工具（red/green）：

```text
Use red/green TDD：先把这个失败案例写成评测题/测试，跑给我看它红，
再改实现到绿。调参只看 dev，test 只跑一次。
报告改动前后的指标，不要只报好看的那个。
```

新会话接手项目（first run the tests）：

```text
First run the tests：先找到这个项目的检查入口并全量跑一遍，
报告通过/失败/跳过数和唯一 known-gap。跑完再谈改动。
```

数据浏览页（Datasette 式）：

```text
把内容包的实体、图谱边、路线站、引文核验编译成单个只读 SQLite，
做一个可筛选、每行有稳定 URL、可导出 JSON/CSV 的浏览页。
数据构建时生成、不入库；页面不写回数据。prove empirically：
给我三个真实查询的截图或输出。
```

安全自查（lethal trifecta）：

```text
审计这个 agent 的能力组合：它能访问私有数据吗？会读不可信内容吗？
能对外通信吗？三者齐全就指出拆哪条腿最便宜，并给出拆法。
不要用 prompt 嘱咐代替结构隔离。
```

囤积重组：

```text
先查我已有仓库和笔记里有没有证明过这件事的可运行示例，
有就组合它们做新功能，没有再从零写。
做完把新技巧写成带可运行代码的短笔记存回囤积。
```

## 建议的下一步

1. 新站重启前先做 site/ + 内容包的 linear walkthrough（半天，选型前置）。
2. Datasette 式数据浏览页做一个可点原型，和新站原型一起用真实查询任务实测。
3. lethal trifecta 检查表加进 poteto_methods 技能或 GateKeeper 仓库。

三件都不需要先合并之外的额外授权；涉及删改仓库治理文件时，需你单独拍板。
