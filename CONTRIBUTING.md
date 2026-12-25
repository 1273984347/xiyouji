# 贡献指南

> 本项目采用 AI 代理协作模式产出内容。本文档定义主代理与 subagent 的协作流程与验证标准。
> 命名规范与目录定位详见 [docs/00-导读/项目说明.md](docs/00-导读/项目说明.md)。

---

## 协作三段式

### 一、主代理派发

主代理明确以下要素后派发任务：

- 目标目录（docs/00-09 子目录之一）
- W### ID（对应 CHANGELOG 变更编号）
- 写作风格（大众普及 / 学术研究 / 教学讲解 / 个人创作，四选一）
- 引用文档模板与命名规范

### 二、subagent 产出

subagent 基于文档骨架模板填充内容：

- 文档骨架：以目标目录下已建篇目的实际结构为准（docs/01 逐回六段式+原文全文 / docs/02 人物六段式 / docs/03 主题七段式等）；历史模板（article-template 等）已归馆 archive/docs/templates/（采用率 0%·勿直接套用）；现行结构约定见 [文档规范](docs/00-导读/文档规范.md) §12
- 完成后按交接清单自检：[文档规范 §12](docs/00-导读/文档规范.md)（10 项<!--doc-sync:exempt-->）
- 自检通过后提交交付声明

### 三、主代理验证

主代理按验证清单执行 spot-check 复核：

- 验证清单：[文档规范 §12](docs/00-导读/文档规范.md)（10 项<!--doc-sync:exempt-->）
- 6/6 通过后接收交付；任一项失败退回 subagent 修复；失败 ≥ 3 项<!--doc-sync:exempt-->主代理直接 fallback

---

## 三件套同步要求

每篇新文档交付后，以下三件套必须同步更新（subagent 负责前两项，主代理统一复核第三项）：

| 索引 | 文件 | 方向 | 维护方 |
|:---|:---|:---|:---|
| 正向时间线 | [CHANGELOG.md](CHANGELOG.md) | W### ID → 文件列表 | subagent 追加 W### 段 |
| 反向文件索引 | scripts/output/file-index.md（file-index 已于 W1521 退役·反向检索用 git log） | 文件 → W### ID 列表 | subagent 添加文件条目 |
| 目录索引 | [docs/INDEX.md](docs/INDEX.md) | 目录 → 文件列表 | 执行 `python scripts/docs_index.py` 自动生成 |

W### ID 是双索引的锚点：CHANGELOG 按 W### 顺序记录变更，file-index 按文件记录被哪些 W### 修改过。

**W### 认领对账（W663 起）**：W### 编号动工前必须先在 [W批次编号对账表](docs/00-导读/W批次编号对账表.md) 登记认领（唯一对账依据·防并发撞号·登记即豁免 doc-sync 提交-版段对账）；「Grep 现役段 max+1」在版段递延时可能滞后于已认领号，以对账表为准。

---

## 命名规范

- `docs/` 子目录下用 `主题.md` 或 `YYYY-MM-DD-主题.md`
- 逐回解读用 `第NNN回-标题.md`
- 文件名关联本次 W### ID

各子目录具体命名约定见对应目录下的 README.md。完整规范见 [docs/00-导读/项目说明.md「如何参与」](docs/00-导读/项目说明.md)。

---

## 关联文档

- [CLAUDE.md](CLAUDE.md)：AI 速查层（宿主自动加载·W664）
- [README.md](README.md)：项目说明
- [STRUCTURE.md](STRUCTURE.md)：目录结构
- [CHANGELOG.md](CHANGELOG.md)：变更日志（正向时间线）
- scripts/output/file-index.md（file-index 已于 W1521 退役·反向检索用 git log）：反向文件索引
- [docs/00-导读/项目说明.md](docs/00-导读/项目说明.md)：项目说明与协作流程

---

## 仓库体积约定（瘦身批0）

生成物不入库：`scripts/output/` 采用白名单制（默认忽略，仅基线/allowlist/预算类例外，见 `.gitignore` 末节登记）；过程截图与源字体不再新增入库。CI 体积门禁（`.github/workflows/size-gate.yml`）检查每个 PR：单文件新增/修改后超过 2 MiB、PR 总增量超过 10 MiB、或命中生成物路径黑名单时拦截。确需入库的大文件请走 Git LFS，或为 PR 添加 `size-gate-exempt` 标签并在说明中写明理由。存量文件不追溯，其去留按仓库瘦身方案分批处理。
