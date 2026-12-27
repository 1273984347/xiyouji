# 契约层实施计划（Taste-Skill 重设计 · 子系统一）

> 批次：W1546（契约层）· 日期：2026-12-26 · 状态：待施工
> 上游规格：`docs/superpowers/specs/2026-12-26-taste-skill-product-redesign-design.md`（W1545 入库）
> 本计划只覆盖规格 §3（数据层）与 §6.1（数据层验收）。设计层（§4.1）与页面层（§4.2–4.5）另立计划。

> **⚠ 计划形态声明（按用户 2026-11-10 口径「计划要薄」）**：本计划**不含逐字实现代码**，只给
> ① 契约签名 ② 验收判据 ③ 对照基准 ④ 易错点。实现由实施者读源自写。
> 前序已验证的教训已前置为架构决策（见 §6），不靠评审逐轮逼。

---

## 一、目标与边界

### 1.1 本批交付什么

把 45 份散装 JSON 收敛为**统一契约四型**，落进**既有派生只读包**（`modernization/content/`），
并给出机器可校验的契约判据。产出：

| 产物 | 路径 | 职责 |
|------|------|------|
| 契约 schema | `modernization/tools/contract_schema.py` | 四型 + 共享语义的**单一事实源**（枚举值域 + 量纲 + 字段必填表） |
| 契约化工具 | `modernization/tools/contract.py` | 读 `dataset/` → 写 `modernization/content/contract/` 契约化产物（只读包·禁手改）·**W1548 根修落点**：原定 `content/dataset/` 已被 W1538 的 S4 判据占用（要求与源同名 JSON 内容全等），契约产物带 meta 三元组与按型归一记录写进去必破坏 S4 ⇒ 改落 `content/contract/`（与 dataset 镜像并列的新层·派生根仍唯一） |
| 契约校验器 | `scripts/check_contract.py` | 门禁：产物符合契约 + 枚举零丢失 + 量纲合法 |
| 漂移校验扩展 | `modernization/tools/check_content_sync.py` | 新增 S5 契约项（派生层契约产物 ↔ 源数据集对拍） |

### 1.2 明确不做（本批边界）

- ❌ 不建 `dataset/derived/`（派生根唯一 = `modernization/content/`）
- ❌ 不改 `dataset/` 原始 JSON（唯一编辑源·人工编码·禁由工具改写）
- ❌ 不碰 `site/` 任何页面与令牌（设计层另批）
- ❌ 不写 page spec / 生成器（页面层另批）
- ❌ 不重造 E-01~E-07 / W-1~W-4（**原样升格**为契约枚举）

---

## 二、契约签名（实施者照此实现·字段与取值不得改动）

### 2.1 四型

```python
# modernization/tools/contract_schema.py
CONTRACT_TYPES = ("entity", "relation", "event", "metric")

# 关系类型枚举——原样升格自 dataset/CODING.md §3（E-01~E-07）
RELATION_TYPES = (
    "E-01",  # 师徒
    "E-02",  # 亲缘
    "E-03",  # 从属/授职
    "E-04",  # 敌对/冲突
    "E-05",  # 合作/互助
    "E-06",  # 索取/授予
    "E-07",  # 同僚/并列
)

# 权重档——原样升格自 dataset/CODING.md §4（W-1~W-4）
WEIGHT_BANDS = {
    "W-1": 1.0,  # 核心关系
    "W-2": 0.8,  # 多次互动
    "W-3": 0.6,  # 单次事件或间接
    "W-4": 0.4,  # 间接推断或弱关联
}

EVIDENCE_LEVELS = ("文本事实", "解读假设")
WEIGHT_SCALES = ("0-1", "0-10", "0-100")
```

### 2.2 共享语义（跨四型通用）

| 字段 | 规则 | 判据形式 |
|------|------|---------|
| `chapter` / `回目` | 整数 1–100 或 `null`；`null` 须同时给 `chapter_scope`；**禁 0 作哨兵** | 断言 |
| `evidence` | 取值 ∈ `EVIDENCE_LEVELS` | 枚举 |
| `provenance` | 对象，含 `source` / `batch` / `rule_version` / `boundary_note` | 必填字段 |
| `weight` + `weight_scale` | 值须落在声明量纲内（`0-1` → [0,1]；`0-10` → [0,10]；`0-100` → [0,100]） | 数值区间 |
| `type`（relation） | ∈ `RELATION_TYPES` | 枚举 |
| `weight`（relation） | 值须等于某 `WEIGHT_BANDS` 档位值 | 档位对拍 |

### 2.3 类型判定（源 → 契约型的映射规则）

> **⚠ W1548 根修·两处偏离（本批实施时按修订后执行·理由留痕）**：
>
> **偏离 1 —— 记录级定型（取代「一数据集一类型」）**：本节原按「顶层含某键 ⇒ 该数据集为单一型」判定，
> 但**实测 45 份数据集中多数是复合型**——同一份 JSON 内并存 network/sankey/radar/timeline 多种记录数组
> （如 `monster-ecology-network.json` 同时含 network+sankey+radar+timeline）。按单型判定会把 40+ 份判红
> （与本节末行「判型失败判红·禁猜测」直接冲突）。故改为**记录级定型**：一个数据集可声明多个型，
> 每型对应一个记录数组；数据集级 `contract_type` 取 **primary 型**（relation > event > entity > metric），
> 仅用于满足覆盖口径，**不代表该数据集只含该型**。
>
> **偏离 2 —— 独立冻结期望集（新增·防同口径假绿）**：原计划只产出 `contract_map.json` 映射表，
> 但映射表由 `detect_record_type` 生成、校验器也用同一判定 ⇒ **二者一致只能证明同口径**（假绿）。
> 故新增 **`contract_expectations.json`**：人工审核冻结的「文件/记录路径 → 契约型 + 条数」静态快照。
> **形成方式（如实记录·W1548 订正）**：先由探测器（`--detect`·字段形状判定）产出初稿，再**逐条人工审核修订**
> （形成期人工修订：复合型数据集改记录级定型、补录单对象记录 `edge-wukong.edge` 等；
> **修订条数不作确切计数**——逐条可复算性由 A9 源记录块覆盖 + A11 内容与源等值机械兜底），最后冻结为静态文件——
> **不由 detect 运行时判定**；`contract_map.json` 由它派生，checker 据它逐条对拍**类型与数量**。
> **W1548 落实的补充判据**（盲审驱动）：A6 **双向**对拍（产物侧多出的路径也判红）· A7 源漂移
> （把 S5 能力并入契约门禁第 86 槽·使其真正进交付链）· A8 id 唯一（主键 = 记录路径 + id）
> · A9 源记录块覆盖（源内每个叶子记录块须被期望集登记⇒缺口可见可测）· auxiliary **内容真实保留**
> （不再只留计数）· 探测器单对象记录支持（`_is_single_record`·原先为不可达死代码⇒按 detect 重生成会丢记录）。
>
> **配套语义修正（防伪造数据凑覆盖）**：
> - 权重三类语义：`band`（编码关系档位·对拍 W-1~W-4）/ `continuous`（连续边权·按声明量纲区间）/
>   **未声明量纲 ⇒ `weight_scale_status="unknown"` ⇒ 判「未验证·不可放行」**（不静默跳过）
> - 权重字段解析顺序：`weight` → `edge_weight` → `event_weight` → `score`（既有 `_schema` 约定）
> - 关系 type 三形态：`coded`（由 `rule` 取 E-01~E-07）/ `label`（type 直接是编号）/ `freeform`（自由词·不入枚举值域）
>   ——**合法无类型边**（既无 type 也无 relation）判合法，不要求枚举值
> - `evidence`/`unit` 源缺 ⇒ **值置 null + `*_status="unknown"`**；**不默认成「文本事实」、不臆造单位**；
>   有有效值时**不生成** `*_status` 字段（不发明 `present` 平行语义）
> - `chapter` 三形态：整数 1–100 / 字符串「第 N 回」（归一为整数并保留 `chapter_raw`）/ 非回目标记
>   （如「前传」⇒ `chapter=null` + `chapter_scope="prequel"`）；**禁 0 哨兵**
>
> 实施者按此规则给 45 份数据集定类型，**每份数据集的类型判定须可复现**（写进产物的 `meta.contract_type`）：

| 源形态特征（实测判据） | 契约型 |
|----------------------|--------|
| 顶层有 `nodes`/`entities` 且带 `name`+(`chapters`|`faction`) | `entity` |
| 顶层有 `links`/`edges`/`relations` 且边含 `source`+`target` | `relation` |
| 顶层有 `events`/`timeline` 且条目含 `chapter`+(`actors`|`participants`) | `event` |
| 顶层为标量序列（`values`/`series`/`metrics`）且含单位或统计量元信息 | `metric` |
| **以上皆不匹配** | ❌ 判红——**禁止猜测**，须人工定类型并记入映射表 |

> 45 份数据集的类型映射表落 `modernization/tools/contract_map.json`（新增·机器可读·纳入仓），
> 避免「判定逻辑藏在人脑」。

---

## 三、验收判据（可复算·逐条机械）

### 3.1 契约覆盖

| # | 判据 | 命令/口径 |
|---|------|----------|
| A1 | 45/45 数据集完成契约化 | `python scripts/check_contract.py --gate` 输出 `contracted=45/45` |
| A2 | **零「无类型」残留** | A1 同源统计；无类型数须为 0 |
| A3 | 枚举零丢失 | `RELATION_TYPES` 7 值与 `WEIGHT_BANDS` 4 档在源 ↔ 契约双向可查；缺一即红 |
| A4 | 量纲合法 | 每个带 `weight` 的对象，其值 ∈ 声明量纲区间；越界即红（须列文件名 + 字段 + 值） |
| A5 | 派生根唯一 | 全仓 `dataset/derived/` **不存在**；派生只读包仅 `modernization/content/` |

### 3.2 源不可变（防工具改写真源）

| # | 判据 | 口径 |
|---|------|------|
| B1 | 源零改动 | `git diff --stat -- dataset/` 为空（本批内不得改 `dataset/`） |
| B2 | 派生层禁手改 | `modernization/content/` 内契约产物由 `contract.py` 生成·含 `generator`/`generated_at`/`source_sha` 三元组 |

### 3.3 漂移与幂等

| # | 判据 | 命令 |
|---|------|------|
| C1 | S5 契约漂移项 | `python modernization/tools/check_content_sync.py` → S1–S4 全 PASS **且** S5 新 PASS |
| C2 | 幂等 | `contract.py` 连跑两次，产物内容哈希不变（除 `generated_at`） |
| C3 | 单源可重建 | 从 `dataset/` 删掉契约产物后重跑 `contract.py` → 完全复原（哈希对拍） |

### 3.4 门禁接入

| # | 判据 | 口径 |
|---|------|------|
| D1 | `check_contract.py` 挂载 `verify_delivery.py` | 新增槽位·跑 `verify_delivery.py --scope full` 该槽输出 OK 行 |
| D2 | 负样本自证 | `check_contract.py --self-test`：注入越界 weight / 非法 enum / chapter=0 三类坏数据 → 必红 |
| D3 | 计划方案合规槽 | `check_plan_template.py` 0 FAIL |

---

## 四、对照基准（实施者据此判断「做对了」）

| 对照项 | 基准 | 取证方式 |
|--------|------|---------|
| 编码规则不丢 | `dataset/CODING.md` 的 E-01~E-07 判定示例 + W-1~W-4 评分示例 | 逐条对拍源 ↔ 契约枚举；**示例级**（不只值域） |
| 共享语义沿用 | 既有 `_schema` 约定（`weight_scale` / `chapter` 禁 0 / `<field>_status` 三态） | 契约 schema 须覆盖既有约定，不得发明平行语义 |
| 派生范式一致 | `modernization/content/` 既有派生件形态（`index.json` + 内容包 + `original_path` 可回溯） | 契约产物须保留 `original_path` 回溯字段 |
| 工具风格一致 | `modernization/tools/` 既有十二脚本风格（标准库 + `--help` + dry-run 默认 + `--apply` 写盘开关） | 新工具形态对齐；dry-run 默认不写盘 |
| 门禁风格一致 | 既有 `scripts/check_*.py` 形态（退出码 0/1 + 汇总行 + `--self-test`） | 同上 |

---

## 五、易错点（前置为架构决策·不靠评审逼）

| # | 易错点 | 架构决策（已前置·实施者照做） |
|---|--------|------------------------------|
| E1 | **派生根双开**：新建 `dataset/derived/` 与 `modernization/content/` 并存 | 契约产物**只写** `modernization/content/dataset/`；`dataset/derived/` 禁建（B2/C1 机械拦截） |
| E2 | **源被工具改写**：`contract.py` 顺手回写 `dataset/` | `contract.py` 对 `dataset/` **只读**；回写须人工改源后重跑（B1 拦截） |
| E3 | **枚举重造**：重新发明关系类型词表，丢掉 E-01~E-07 语义 | 枚举值域**逐字**取 `CODING.md`；A3 双向对拍（值域 + 示例） |
| E4 | **无类型兜底**：无法判型的数据集塞进 `metric` 兜底 | 判型失败**判红**（§2.3 末行），不进兜底桶 |
| E5 | **契约漂移**：契约化改了语义但派生层与源不再对拍 | S5 契约项 + C3 单源可重建（删产物重跑须复原） |
| E6 | **只做值域不做语义**：枚举值域对上了但判定示例丢了 | A3 判据含**示例级**对拍（§四对照表第一行） |
| E7 | **口径不同源**：派生层计数与 README 旧值不一致（实测已见漂移 44→89 JSON） | 一切计数**实读**，禁引文档旧值（数据层规格 §2.2 已立此纪律） |
| E8 | **新增门禁槽位只改代码不声明**：`verify_delivery.py` 挂槽但漏 `VERIFY_SECTIONS` / `gates.md` / 文档规范段数 → 「门禁段自洽锁」与治理契约判红 | 新槽位**四件同批落**：代码挂槽 + `VERIFY_SECTIONS` + `gates.md` 条目 + 文档规范段数（Task 3 已列为独立步骤） |

---

## 六、任务清单（每项独立可测·可单独交付）

> 任务粒度：一个任务 = 一个独立可验收产物。评审可否决其一而放行其余。

### Task 1：契约 schema + 类型映射表

**产出**：`modernization/tools/contract_schema.py`（§2.1–2.2 全部常量与字段表）+ `modernization/tools/contract_map.json`（45 份数据集 → 契约型）

- [ ] 写 `contract_schema.py`：四型常量、关系枚举、权重档、证据级别、量纲、共享语义必填表
- [ ] 写 `contract_map.json`：逐数据集定型；每条含 `file` / `contract_type` / `basis`（判定依据·引源字段名）
- [ ] 写 `tests/unit/test_contract_schema.py`：断言 7 关系枚举值与 `CODING.md` 逐字一致、4 权重档值一致、`chapter=0` 被拒
- [ ] 跑 `py -3 -m pytest tests/unit/test_contract_schema.py -q` → PASS
- [ ] 提交（显式 pathspec）

### Task 2：契约化工具 `contract.py`

**产出**：`modernization/tools/contract.py`（读 `dataset/` → 写 `modernization/content/dataset/` 契约产物）

- [ ] 写只读加载层：从 `dataset/` 读 45 份（不写）
- [ ] 写四型归一：按 `contract_map.json` 分派 + 按 `contract_schema.py` 填必填字段 + 补 `provenance`
- [ ] 写产物元信息：`generator` / `generated_at` / `source_sha`（源文件内容哈希）
- [ ] 写 CLI：`--help` + dry-run 默认 + `--apply` 写盘开关（对齐既有十二脚本形态）
- [ ] 写 `tests/unit/test_contract_tool.py`：断言 dry-run 不写盘、`.apply` 后产物含三元组、**对 `dataset/` 只读**（跑完 `git diff -- dataset/` 为空）
- [ ] 跑 `py -3 -m pytest tests/unit/test_contract_tool.py -q` → PASS

### Task 3：契约校验器 `check_contract.py`（含负样本自证）

**产出**：`scripts/check_contract.py`（A1–A5 + D2 负样本）
- **同步修改**：`scripts/verify_delivery.py`（挂槽 + `VERIFY_SECTIONS`）· `docs/agent/gates.md`（槽位条目）· `docs/00-导读/文档规范.md`（现役段数）· `docs/00-导读/统计口径说明.md`（若含段数）

- [ ] 写正判据：A1 覆盖 45/45、A2 无类型残留、A3 枚举零丢失（含示例级）、A4 量纲合法
- [ ] 写负样本自证 `--self-test`：注入越界 weight / 非法 enum / chapter=0 → 三例必红（**缺一即判该脚本无效**）
- [ ] 写 `--gate` 模式：退出码 0/1 + 汇总行（对齐 `check_plan_template.py` 形态）
- [ ] 写 `tests/unit/test_check_contract.py`：断言自证三例真红、正常产物真绿
- [ ] 挂载 `scripts/verify_delivery.py` 新增槽位（跑全量 verify 该槽输出 OK 行）
- [ ] **同步声明面（四处·缺一即「门禁段自洽锁」或治理契约判红）**：
  1. `scripts/verify_delivery.py` 的 `VERIFY_SECTIONS` 名单加新段名（段自洽锁按此对拍）
  2. `docs/agent/gates.md` 加槽位条目（85 → 86·标题与编号同步）
  3. `docs/00-导读/文档规范.md` 的「现役 88 段」→ **现役 89 段**（范围词汇定义段）
  4. `docs/00-导读/统计口径说明.md` 若含门禁段数·同步（preflight N2 核对 verify full 段数与声明一致）
  - 机械判据：`python scripts/verify_delivery.py --scope full` 输出「门禁段自洽锁：实跑 N 段 == 声明 N 段」且 `python scripts/preflight_check.py` 的 N2/N3 零 FAIL
- [ ] 跑 `py -3 -m pytest tests/unit/test_check_contract.py -q` + `python scripts/verify_delivery.py --scope full` → 全绿

### Task 4：漂移校验扩展 S5

**产出**：`modernization/tools/check_content_sync.py` 新增 S5 契约项

- [ ] 实现 S5：派生层契约产物 ↔ `dataset/` 源数据集对拍（文件名集 + 关键字段 + 契约型一致）
- [ ] 负样本：改源不重跑 → S5 必报 drift（退出码 1）
- [ ] 接进既有同步管线顺序（`contract.py` 置于 `review_citations.py` 之后、`validate.py` 之前）
- [ ] 跑 `python modernization/tools/check_content_sync.py` → S1–S5 全 PASS
- [ ] 提交

### Task 5：收官（门禁 + 级联 + 台账 + CHANGELOG + HANDOVER）

- [ ] 跑 `python scripts/batch_closeout.py --spec scripts/output/_w1546_spec.json`（**该脚本无 `--apply` 参数·默认即落盘**；仅预演时加 `--dry-run`；含 `refreshartifacts` 探针刷新）
- [ ] 跑 `python scripts/verify_delivery.py --scope full` → **核心全部通过**
- [ ] 跑 `py -3 -m pytest tests/unit -q` → 全绿
- [ ] 更新台账 W1546 行（**状态保持「进行中」·本批随提交落地**）+ CHANGELOG W1546 段 + HANDOVER 在途登记
  - **禁止在提交前写「已收官」或自身提交 hash**（此刻尚未产生该 hash）；台账状态与 hash 留到**下一批反填**（W1298/L-03 backfill 步）
  - **禁止只改台账状态而不清 HANDOVER 在途**：`check_governance_docs.py` 的 `resume_visibility_issues()` 做双向对拍——台账改「已收官」而 HANDOVER 仍写「当前在途 = W1546」会判红「收官须同批清回无」⇒ 二选一：① 台账保持「进行中」随本提交落地（**本批采用此路**）② 台账改「已收官」**且** HANDOVER 在途同步清为「无」
- [ ] `python scripts/safe_commit.py -m "..." --expect-spec scripts/output/_w1546_spec.json` 提交

---

## 七、收官判据（复算口径）

- `python scripts/check_contract.py --gate` → `contracted=45/45`·无类型残留 0·枚举零丢失·量纲 0 越界
- `python modernization/tools/check_content_sync.py` → S1–S5 全 PASS
- `git diff --stat -- dataset/` → 空（源零改动）
- `dataset/derived/` → 不存在（派生根唯一）
- `python scripts/verify_delivery.py --scope full` → 核心全部通过
- `python scripts/verify_delivery.py --scope full` → 核心全部通过（含「门禁段自洽锁：实跑 89 段 == 声明 89 段」）
- `python scripts/preflight_check.py` → N2/N3 零 FAIL（段数声明与实跑一致）
- `py -3 -m pytest tests/unit -q` → 全绿

---

## 八、后续衔接（本批不做·下一批入口）

| 下一子系统 | 入口条件 | 批次 |
|-----------|---------|------|
| 设计层（双品牌令牌 + `charts.css` + 弃用清单） | 本批契约层全绿·`check_contract.py` 可用 | W1547+ |
| 页面层（page spec + 10 archetype + `build_pages.py`） | 设计层令牌就位·契约产物可被生成器消费 | W1547+ |
| 样板 S1–S4 → 90 页批量迁移 | 页面层生成器产出可渲染页 | W1547+ |
| en 站 / Electron / 旧令牌退役 | 90 页迁移完成 | 待定 |

> 迁移期两套令牌并存须**显式登记豁免**（禁静默放宽门禁）——设计层批次开工时必须先落登记。

---

## 关联文档

- 上游规格：`docs/superpowers/specs/2026-12-26-taste-skill-product-redesign-design.md`（W1545）
- 编码手册正本：`dataset/CODING.md`（E-01~E-07 / W-1~W-4）
- 派生层决策：`modernization/CONTENT-SOURCE.md`（W1538）
- 门禁：`docs/agent/gates.md` · 坑表：`docs/agent/archive-criteria/pitfalls-topics/`（六主题）
