# AGENTS.md — 《详解西游记》极简根指令（2026-12-26 合并后收尾）

项目：一份结构化内容源（modernization/content）+ 旧站 site/（GitHub Pages 直部署）+ 带原文引用的 AI 导读 + 薄 MCP。规模双口径：docs/01–06 顶层排除 README 为 632<!--stats:a1_a6_docs--> 篇（stats 口径）；递归含子目录与 README 为 638<!--doc-sync:exempt--> 篇。现役状态以 `python scripts/agent_start.py` 实读为准，不信字面量。
旧版全文与判据正本归档于 docs/agent/archive-criteria/（消融 27 次证据：极简与完整文本无可测差异；防线靠机器检查，不靠散文必载）。

1. **验收实证**：声明≠落地。声称完成前跑检查给真实输出；任何写操作或提交前先跑 `python scripts/verify_delivery.py`（退出码非 0 即阻断），红时查 docs/agent/archive-criteria/gates.md 对应槽；modernization 改动另跑不变量检查（modernization/stats/invariants.json），红了修根因不加豁免，豁免/白名单/基线新增须作者批准。
2. **内容诚实**：引文须可定位；转述不冒充引文；异本标注不删内容；无对校证据不改底本；变体聚合不合并；作者观点不代写。双轨引文格式：docs/01–06 用文档规范 §4.8 `> 原文引文（第N回）：“…”`（check_citations.py 核验）；modernization/content 用段落锚点 `原文（第N回，source-0NN#pNNN）：`（不变量核验）。两轨互不混用。
3. **双轨组织**：旧轨 docs/01–06 + site/ 走 W 批次与元信息块 v2（台账占号、CHANGELOG+HANDOVER 同步）；新轨 modernization/ 走 PR 与 frontmatter schema（id/type/verification_status/source_refs），不套 W 批次与元信息块。改哪轨守哪轨，跨轨改动两边检查都跑。
4. **授权边界**：合并/发布/外发/删除类批次等作者拍板；禁主动创建 automation；GPU 重负载先获批；生成物不入库（.gitignore 白名单 + CI 体积门禁，单文件 2MiB/PR 总增量 10MiB，豁免标签 size-gate-exempt 须批准）。
5. **禁用品牌**：项目一切 AI 功能不使用 CodeBuddy/WorkBuddy 及其残留，不得引入、恢复或仿建该品牌工具链。
6. **不可逆脚本自锁**：w286_merge_yuanwen_shendu.py 已退役为自锁墓碑（运行即拒绝，防 SD 编号错位）；同类一次性批量脚本交付时必须自带防重跑锁。
7. **旧站契约**：site/ 部署形态 HTTP 优先 + 离线快照（W1547 裁定）；新页零外域依赖（唯一例外见 scripts/generate_csp.py 定义），主路径相对取数、EMBEDDED 回退为离线快照义务；改内联脚本重跑 generate_csp.py；动效守 DESIGN.md §5。site/ 是 Pages 部署源，未定新站方向前不删。
8. **双协议**：代码 MIT + 文本 CC BY-NC 4.0（非商用），拆分 LICENSE / LICENSE-CONTENT.md。
9. **修根不修面**：修实例必修根，禁补丁加补丁；先取证再假设；教训落仓，同类失败第二次出现必须转成检查/不变量，而不是再写一条散文。
10. **续接可见**：进行中任务开工即写 HANDOVER.md §一在途状态，收官即清；后续任务登记 TODOS.md。文档是唯一断点，禁只存会话记忆。

## 路由（何时读什么）

| 文件 | 何时读 |
|---|---|
| docs/agent/archive-criteria/gates.md | 门禁红时查对应槽（索引壳 docs/agent/gates.md） |
| pitfalls.md | 门禁红/同类二犯/批量改动前：449<!--stats:pitfalls_total--> 条坑位判据，六主题正本在 docs/agent/archive-criteria/pitfalls-topics/：CSS / 视觉渲染（91<!--stats:pitfalls_css-->）·JS / CSP / 运行时（14<!--stats:pitfalls_js-->）·git / 提交 / 并发（46<!--stats:pitfalls_git-->）·级联 / CHANGELOG（33<!--stats:pitfalls_cascade-->）·数据 / 内容可信度（29<!--stats:pitfalls_data-->）·流程 / 协作 / 取证（236<!--stats:pitfalls_flow-->） |
| docs/agent/MAINTAINING.md | 改 AGENTS/pitfalls/gates 等治理文件前必读维护契约全文 |
| HANDOVER.md / TODOS.md | 接手查阻塞与在途 / 后续任务登记 |
| STRUCTURE.md / README.md | 目录架构 / 项目全貌 |
| docs/00-导读/文档规范.md | 元信息块 v2、引文 §4.8、禁改清单 |
| modernization/README.md | 内容源、工具与不变量总览 |

## 常用命令

```bash
python scripts/reserve_w.py && python scripts/preflight_check.py --touches "<清单>" --self W#
python scripts/verify_delivery.py --scope docs   # 或 --scope full
python modernization/tools/check_invariants.py
python scripts/safe_commit.py -m "..." --expect-spec scripts/output/_w####_spec.json
git config core.hooksPath .githooks   # 克隆后一次性启用双闸门
```

*本文件由极简根指令于 2026-12-26 合并后收尾落地，旧全文见 docs/agent/archive-criteria/AGENTS-2026-12-26-pre-minimal.md。*
