# xiyouji 人物变体聚合层执行报告

- 日期：2026-12-25
- 范围：本地规范化内容包 `~/workspace/xiyouji-normalized/content/`，未修改 GitHub。
- 依据：《xiyouji 人物变体聚合分析报告》全部推荐（用户已批准）。
- 工具：`~/workspace/xiyouji-normalized/tools/aggregate.py`（幂等，可重复运行）。

## 执行摘要

聚合层已建成并校验全绿。215 篇原人物条目全部归入实体，ID、路径、正文不变；
合集文件独有段落抽出 26 篇新条目（character-216…241），合集本体保留并
退出 AI 检索索引。最终 **129 个实体、241 条条目**，每条恰属一个实体，
无遗漏、无重复归属。

## 实体统计

| entity_type | 实体数 |
|---|---:|
| character 人物 | 83 |
| group 群体 | 14 |
| artifact 器物 | 14 |
| system 体系 | 7 |
| place 地点 | 7 |
| topic 主题 | 4 |
| **合计** | **129** |

构成：43 个多版本组 + 71 个单篇实体 + 15 个合集抽出新建实体
（通关文牒、西游记里的吃、沙僧的念珠/扁担、白龙马的马蹄铁、南天门、
五行山、紧箍咒、紫金钵盂、九环锡杖、斜月三星洞、八卦炉、
托塔李天王的塔、月宫、蟠桃园的土地）。

## 变体计数（241 条）

| variant_type | 数量 | 说明 |
|---|---:|---|
| primary | 130 | 主条目（129 实体，金角银角双主条目） |
| deep_dive | 36 | 方向二深化 |
| gaiden | 32 | 外传（个人创作） |
| academic | 23 | 深化专题 |
| archive | 7 | 同题落选稿，不入检索 |
| collection | 5 | 合集容器，不入检索 |
| comparison | 5 | 对照专题 |
| facet | 3 | 身份面抽出条目（玄奘的脚/天蓬元帅/卷帘大将） |

身份面另以 `facet` 字段标注在原有条目上：唐僧实体下玄奘（107/108/234）、
金蝉子（186）；观音下观音菩萨（169/170）、鱼篮观音（206）；铁扇公主下
罗刹女（143）；奎木狼下黄袍怪（208/209/210）；百眼魔君下多目怪（036）；
独角兕下青牛精（200）；九头虫下九头驸马（006）；玉帝下玉皇大帝（114/115）；
如来下如来佛祖（055/216）；金角银角下金角大王/银角大王（187/195）。

主条目标准按批准方案执行：正传优先，无正传用深化专题
（金圣宫 183、高翠兰 205、玉面狐狸 116），外传永不作主条目——
例外仅限无正传组与单篇实体（百花羞 134、虾兵 155、迦叶 198、
小妖 066、车迟国三国师 174、黄风怪 211 及各单篇外传）。

存档变体（archive，保留原文、不入检索）7 篇：
character-011 二郎神外传、099 牛魔王 B 稿、127 白龙马 B 稿、
133 百花羞方向二、156 虾兵 B 稿、166 被借来的道具、210 黄袍怪外传。

`in_search_index`：true 229 条 / false 12 条
（7 archive + 5 collection：056/092/126/135/159）。

## 合集处理明细（非破坏性拆分）

合集本体全部保留、标 `variant_type=collection`、`in_search_index=false`，
子篇目登记在 `entities.json` 对应条目的 `contains` 字段；
独有段落抽为新条目并以 `derived_from` 标注来源。

- **character-056《如来佛祖：布局者的成本核算》**：本体如来篇抽为
  character-216（deep_dive，2,351 字）；其余 13 个子篇目
  （牛魔王 099、青牛精 200、六耳猕猴 015、灵感大王 094、狮驼岭三魔 103、
  辟寒辟暑辟尘 176、白鹿精 125、孙悟空 060、猪八戒 104、沙僧 085、
  白龙马 126、观音菩萨 169、太上老君 040）均有独立条目，登记为重复收录，
  不再抽出。
- **character-126《白龙马》**：抽出白龙马本体 character-217、
  《通关文牒》character-218（新建器物实体主条目）、
  《西游记里的吃》character-219（新建主题实体）；尾部《“变”的哲学》
  与独立条目 character-023 重复，登记不抽。
- **character-135《紧箍儿的内侧》**：实为 21 段器物/地点/人物传记合集，
  全部抽出为 character-221…241。其中紧箍儿的内侧（221）为紧箍儿实体
  主条目、紧箍儿（238）为其外传变体；金箍棒的棒纹（225）挂金箍棒实体；
  通关文牒（231）挂通关文牒实体；虎先锋（233）挂虎先锋实体；
  玄奘的脚（234）/天蓬元帅（235）/卷帘大将（236）以 facet 挂
  唐僧/猪八戒/沙僧实体；其余 13 段各建新实体（见上）。
- **character-092《火焰山土地》/152 疑一稿多投已定性**：092 文件尾部
  整段附录 character-152《菩提祖师·外传》**两遍**。处置：092 独有部分
  抽为 character-220 并作火焰山土地实体主条目；092 本体标 collection
  不入检索；152 保留原位（菩提祖师实体外传）。两条均在 entities.json
  中以 `duplicate_suspect` 字段记录此事。
- **character-159《蜘蛛精七姐妹合集专题》**：标 collection 不入检索；
  其与 160 深化专题视角不同，未做段落拆分（遗留，见下）。

## 非人物改标清单（29 篇，只改 type/category，文件与 ID 不变）

- **system 体系专题（7）**：013 人物分类增补、014 人物谱系、035 地府体系、
  039 天庭体系、057 妖怪群体组织形态、058 妖怪谱系、083 次要人物关系网络。
- **group 群体专题（11）**：008 二十八宿、021 取经五众、022 取经团队动力学、
  030 护送队、031 四大天王、032 四海龙王、066 小妖、075 文殊与普贤、
  103 狮驼岭三魔、176 辟寒辟暑辟尘、177 边缘神祇。
- **topic 主题专题（3）**：023 变的哲学、077 明代历史原型对照、171 规矩。
- **artifact 器物传记（5）**：135 紧箍儿、136 紫金铃、148 芭蕉扇、
  180 金刚琢、185 金箍棒。
- **place 地点（3）**：149 荆棘岭、194 铜台府、202 驼罗庄。

器物实体另以 `related_entities` 互链主人（如紫金铃→赛太岁、
芭蕉扇→铁扇公主、金刚琢→太上老君/独角兕大王、金箍棒→孙悟空、
紧箍儿→孙悟空/唐僧、通关文牒→唐僧等）。

## 产物与字段

- `content/entities.json`：129 实体，每实体含 entity_id（英文 slug）、
  name、aliases、entity_type、primary_entry（数组，双人实体两条）、
  entries[]（entry_id/title/variant_type/genre/is_primary/in_search_index，
  适用时含 facet/derived_from/contains/duplicate_suspect）。
- `characters/*.md` frontmatter 回写：entity_id、variant_type、is_primary、
  in_search_index（及 facet/derived_from）；其余字段与正文不变。
  外传条目缺 track 时补 `track: 个人创作`。
- `content/index.json`（version 2，922 条）：新增 26 条抽出条目；
  人物相关条目同步 entity_id/variant_type/is_primary/in_search_index/
  facet/derived_from/track，type/category 与改标一致。
- `content/README.md`：新增「实体聚合层」章节说明用法与检索规则。
- 统计与校验留档：`aggregation-stats.json`、`aggregation-validation.json`。

## 校验结果

- 聚合专项校验零错误：129 实体 / 241 条目全唯一；原 215 篇无遗漏；
  主条目每实体恰 1 条（金角银角 2 条）；frontmatter 全可解析且与
  entities.json/index.json 三方一致；archive/collection 全部
  in_search_index=false。
- 原内容包校验 `tools/validate.py` 全绿：878 个 Markdown、ID 全唯一、
  dataset schema 44/44 通过；内部链接 resolved 3,764 / broken 147，
  与聚合前一致（147 条为指向被排除过程文档的已知链接），无新增断链。
- 幂等：`aggregate.py` 连跑两次输出一致，聚合前清单不被覆盖。

## 回滚方式

聚合前状态清单在 `~/workspace/xiyouji-normalized/pre-aggregation-manifest.json`
（943 个文件的文件名/大小/SHA-256）。回滚：按清单恢复 content/ 下文件、
删除新增的 `content/entities.json` 与 character-216…241，并将
index.json/README.md 恢复到清单校验和对应版本。聚合未触碰 GitHub 与原仓库。

## 遗留问题

1. character-159 蜘蛛精合集未做段落级拆分核查（已退出检索索引，不影响召回）。
2. character-013 人物分类增补内含地藏王、王灵官等未独立成篇的小传，
   本次未拆出（报告列为待拆来源，需人工确认后再抽）。
3. 抽出条目的 characters/places 字段为空（未做实体提取），
   summary 为首段截断；新阅读站建索引时可统一补提取。
4. 人物篇核验状态 96% 未核验的问题未变；AI 导读引用时须透传
   verification_status，外传/facet 必须标注个人创作。
5. 对照专题（002/067/081/091/119）按报告挂载在主涉人物实体下，
   未做双向挂载（如 002 同时涉及严嵩，严嵩无独立实体）。
