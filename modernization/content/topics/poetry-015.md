---
id: poetry-015
type: topic
title: 逐回诗词索引（一）：第 1-20 回韵文分布
slug: poetry-015
category: 诗词歌赋
chapter_no: null
summary: A6 现有十三篇的组织维度是专题：词牌（西江月/临江仙/满庭芳/水调歌头）、景物诗、人物赋、回目对联、意象谱系。这套维度回答的是「某类韵文怎么读」，不回答「我读到第 26 回，这一回的诗词在哪、有多密」。
tags:
- 诗词歌赋
- 教学讲解
- 诗词歌赋
characters:
- 观音
places: []
chapter_refs:
- 1
- 2
- 3
- 4
- 5
- 6
- 7
- 8
- 9
- 10
- 11
- 12
- 13
- 14
- 15
- 16
- 17
- 18
- 19
- 20
- 21
- 22
- 23
- 24
- 25
- 26
- 27
- 28
- 29
- 30
- 31
- 32
- 33
- 34
- 35
- 36
- 37
- 38
- 39
- 40
source_refs:
- chapter_no: 1
  anchor: source-001
  paragraph: null
- chapter_no: 2
  anchor: source-002
  paragraph: null
- chapter_no: 3
  anchor: source-003
  paragraph: 23
  alignment_anchor: source-003#p023
  alignment_confidence: high
  alignment_method: exact
  aligned_paragraphs: [23]
- chapter_no: 4
  anchor: source-004
  paragraph: null
- chapter_no: 5
  anchor: source-005
  paragraph: null
- chapter_no: 6
  anchor: source-006
  paragraph: null
- chapter_no: 7
  anchor: source-007
  paragraph: null
- chapter_no: 8
  anchor: source-008
  paragraph: null
- chapter_no: 9
  anchor: source-009
  paragraph: null
- chapter_no: 10
  anchor: source-010
  paragraph: null
- chapter_no: 11
  anchor: source-011
  paragraph: null
- chapter_no: 12
  anchor: source-012
  paragraph: null
- chapter_no: 13
  anchor: source-013
  paragraph: null
- chapter_no: 14
  anchor: source-014
  paragraph: null
- chapter_no: 15
  anchor: source-015
  paragraph: null
- chapter_no: 16
  anchor: source-016
  paragraph: null
- chapter_no: 17
  anchor: source-017
  paragraph: null
- chapter_no: 18
  anchor: source-018
  paragraph: null
- chapter_no: 19
  anchor: source-019
  paragraph: null
- chapter_no: 20
  anchor: source-020
  paragraph: null
- chapter_no: 21
  anchor: source-021
  paragraph: null
- chapter_no: 22
  anchor: source-022
  paragraph: null
- chapter_no: 23
  anchor: source-023
  paragraph: null
- chapter_no: 24
  anchor: source-024
  paragraph: null
- chapter_no: 25
  anchor: source-025
  paragraph: null
- chapter_no: 26
  anchor: source-026
  paragraph: null
- chapter_no: 27
  anchor: source-027
  paragraph: null
- chapter_no: 28
  anchor: source-028
  paragraph: null
- chapter_no: 29
  anchor: source-029
  paragraph: null
- chapter_no: 30
  anchor: source-030
  paragraph: null
- chapter_no: 31
  anchor: source-031
  paragraph: null
- chapter_no: 32
  anchor: source-032
  paragraph: null
- chapter_no: 33
  anchor: source-033
  paragraph: null
- chapter_no: 34
  anchor: source-034
  paragraph: null
- chapter_no: 35
  anchor: source-035
  paragraph: null
- chapter_no: 36
  anchor: source-036
  paragraph: null
- chapter_no: 37
  anchor: source-037
  paragraph: null
- chapter_no: 38
  anchor: source-038
  paragraph: null
- chapter_no: 39
  anchor: source-039
  paragraph: null
- chapter_no: 40
  anchor: source-040
  paragraph: null
related:
- poetry-006
- poetry-016
- poetry-012
- poetry-008
verification_status: needs_review
verification_status_prev: 未核验
original_path: docs/05-诗词歌赋/逐回诗词索引-第001-020回.md
word_count: 2501
updated: null
category_detail: 诗词歌赋
track: 教学讲解
provenance: 人工撰写
---

# 逐回诗词索引（一）：第 1-20 回韵文分布

> 轨标：教学讲解
> 主题类别：诗词歌赋
> 数据来源：`source/原文/分回/第001-020回.md`（按 §二 口径机器识别）
> 生成来源：人工撰写
> 生成模型：不适用
> 生成日期：2026-11-15
> 核验状态：未核验

> W1238·A6 逐回诗词索引第 1 批（第 1-20 回）——补 A6 的结构性缺口：现有十三篇均为跨章专题，
> 读者读到具体一回时没有入口。本批先交付「密度索引」（每回韵文句数/段数/占比/词牌），
> 逐条体裁与功能判断需人工判读，分后续批次交付（§五）。

---

## 一、为什么先做「密度」而不是「全目」

A6 现有十三篇的组织维度是**专题**：词牌（西江月/临江仙/满庭芳/水调歌头）、景物诗、人物赋、回目对联、意象谱系。这套维度回答的是「某类韵文怎么读」，不回答「我读到第 26 回，这一回的诗词在哪、有多密」。

做全目（每首诗的体裁、位置、功能）需要逐条人工判读——二十回约有两百多处韵文，判体裁要区分诗/词/偈/颂/赞/赋/骈句，判功能要读上下文。这一层必须人做，不能靠正则冒充。所以第 1 批先交付**机器可复现的密度层**：它足以回答「哪几回诗词密集、值得到原文回看」，也给后续逐条明细提供排序依据（先做密度高的回）。

## 二、口径（三条规则 + 两处已知偏差）

对每回原文先去空白，再按句识别：

1. **长度与分节**：句长 ≥16 字，按「，；、」切分后段数 ≥2；
2. **节奏一致性**：段长众数 ≥4 且覆盖率 ≥70%，首末段长度差 ≤1（对偶与律句的节奏特征）；
3. **排除对白**：含引号或「道：」的句子一律不取（对白内的韵文与叙述句混排时，宁缺勿滥）。

段合并：相邻候选句间隔 <40 字视为同一段（一首多句、上下阕）。

已知偏差，读表时须记住：

- **只判「是否韵文」，不判体裁**。诗、词、偈、赋在规则面前一视同仁；词牌靠文中出现的词牌名单独统计。
- **会漏收四言骈赋**。「但见那」「怎见得」引出的四言短句因段长 <4 被规则 2 排除（如「翠藓堆蓝，白云浮玉」），所以本表低估写景赋的比重。
- **会误收排比式叙述**。如第 3 回「一则不动众劳师，二则收仙有道」句式整齐但不是诗。

因此本表是**密度索引，不是诗词全目**；任何「某回有几首诗」的结论都不能由本表直接得出。

## 三、逐回分布（第 1-20 回）

| 回 | 回目（上联） | 韵文句 | 韵文段 | 占正文 | 词牌 |
|---|---|---|---|---|---|
| 第1回 | 灵根育孕源流出 | 39 | 16 | 9.4% | 满庭芳 |
| 第2回 | 悟彻菩提真妙理 | 19 | 11 | 4.4% | — |
| 第3回 | 四海千山皆拱伏 | 14 | 9 | 3.9% | — |
| 第4回 | 官封弼马心何足 | 29 | 12 | 9.4% | — |
| 第5回 | 乱蟠桃大圣偷丹 | 35 | 13 | 10.1% | — |
| 第6回 | 观音赴会问原因 | 27 | 10 | 7.5% | — |
| 第7回 | 八卦炉中逃大圣 | 54 | 15 | 17.1% | — |
| 第8回 | 我佛造经传极乐 | 35 | 12 | 9.3% | — |
| 第9回 | 袁守诚妙算无私曲 | 61 | 22 | 17.3% | 临江仙/天仙子/蝶恋花/西江月/鹧鸪天 |
| 第10回 | 二将军宫门镇鬼 | 32 | 15 | 8.8% | — |
| 第11回 | 还受生唐王遵善果 | 25 | 11 | 6.8% | — |
| 第12回 | 玄奘秉诚建大会 | 44 | 14 | 12.3% | — |
| 第13回 | 陷虎穴金星解厄 | 20 | 11 | 5.3% | — |
| 第14回 | 心猿归正 | 15 | 8 | 3.3% | — |
| 第15回 | 蛇盘山诸神暗佑 | 19 | 10 | 4.7% | — |
| 第16回 | 观音院僧谋宝贝 | 22 | 12 | 5.1% | — |
| 第17回 | 孙行者大闹黑风山 | 67 | 16 | 13.1% | — |
| 第18回 | 观音院唐僧脱难 | 18 | 7 | 5.7% | — |
| 第19回 | 云栈洞悟空收八戒 | 68 | 11 | 16.4% | — |
| 第20回 | 黄风岭唐僧有难 | 30 | 11 | 7.6% | — |
| 合计 | 二十回 | 673 | 246 | — | — |

## 四、表里读出来的四件事

**一、韵文密度是分层的，不是均匀的。** 第 7 回（17.1%）、第 9 回（17.3%）、第 19 回（16.4%）、第 17 回（13.1%）构成四个高点；第 14 回（3.3%）、第 3 回（3.9%）、第 2 回（4.4%）是低谷。高点全在「战斗与异境」段落（八卦炉、黑风山、云栈洞、渔樵问答），低谷全在「对白推进」段落（求道、收徒、点兵）。这印证了章回体的一条老规矩：**韵文承担场面，散文承担情节**。

**二、词牌在前二十回只出现两次。** 第 1 回一首满庭芳，第 9 回五调并存（临江仙/天仙子/蝶恋花/西江月/鹧鸪天）——渔樵问答一段是全书词牌密度最高处之一，正对应 A6 现有的四个词牌专题。这也说明：**词牌专题的语料重心不在前二十回**，追词牌要往后走。

**三、回前引诗的体例第一回就成立。** 第 1 回开篇即七言长诗（占比 9.4%，十六段），此后每回起手多半有定调韵文——这是「回前诗」体例的实证起点，可与 [回目对联分析专题](poetry-006.md) 对读。

**四、最低的一回恰好是「心猿归正」。** 第 14 回 3.3%，收孙悟空一段几乎全靠对白与动作，韵文只在收束处出现。**情节最紧的一回，韵文最少**——这与第一点互为反面证据，说明密度不是「写得好不好」的指标，而是「这一段靠什么推进」的指标。

## 五、后续批次

- **第二批（第 21-40 回）**：同口径出表，可与本表拼接成前四十回密度曲线。
- **逐条明细表**（体裁/位置/功能/首句）：需人工判读，按二十回一批。优先级建议：先做词牌与偈颂两类（可机器辅助定位，判读成本低），再做「但见那」写景赋一类（规则 2 漏收，须人工补）。

## 六、关联

- [第二批：第 21-40 回](poetry-016.md)
- [A6 目录](README.md)
- [西游诗词意象谱系专题](poetry-012.md)
- [西游与临江仙词牌赏析专题](poetry-008.md)
- [回目对联分析专题](poetry-006.md)
- 双索引：[CHANGELOG](../../CHANGELOG.md) · file-index（file-index 已于 W1521 退役·反向检索用 git log）
