#!/usr/bin/env python3
"""Build the entity aggregation layer for the xiyouji normalized content package.

Non-destructive & idempotent:
- Original 215 character entries keep ID/path/body; only frontmatter fields are
  added/updated (entity_id, variant_type, is_primary, in_search_index, facet,
  and type/category re-labels for non-character entries).
- Collection files (056/126/135/092) are kept, marked variant_type=collection
  and in_search_index=false; their unique segments are extracted as new
  entries character-216..241 with derived_from pointing at the collection.
- Writes content/entities.json, updates content/index.json and content/README.md.
- First run records a pre-aggregation manifest (file list + sha256) for rollback
  comparison; later runs never overwrite that manifest.
"""
import collections
import hashlib
import json
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
CHARS = CONTENT / "characters"
MANIFEST = ROOT / "pre-aggregation-manifest.json"
STATS = ROOT / "aggregation-stats.json"

# ---------------------------------------------------------------- groups (43)
# (entity_id, name, aliases, entity_type, [primary nums],
#  [(num, variant_type, facet_or_None), ...])
GROUPS = [
    ("tangseng", "唐僧", ["玄奘", "金蝉子", "唐三藏"], "character", [28],
     [(27, "deep_dive", None), (28, "primary", None), (29, "academic", None),
      (107, "deep_dive", "玄奘"), (108, "gaiden", "玄奘"),
      (119, "comparison", None), (186, "gaiden", "金蝉子")]),
    ("sunwukong", "孙悟空", ["悟空", "齐天大圣", "行者", "美猴王"], "character", [61],
     [(60, "deep_dive", None), (61, "primary", None), (62, "gaiden", None),
      (63, "academic", None), (69, "deep_dive", "悟空"),
      (81, "comparison", None), (91, "comparison", None)]),
    ("kuimulang", "奎木狼", ["黄袍怪"], "character", [209],
     [(47, "deep_dive", None), (48, "gaiden", None), (49, "gaiden", None),
      (208, "deep_dive", "黄袍怪"), (209, "primary", "黄袍怪"),
      (210, "archive", "黄袍怪")]),
    ("niumowang", "牛魔王", ["平天大圣"], "character", [100],
     [(2, "comparison", None), (98, "deep_dive", None), (99, "archive", None),
      (100, "primary", None), (101, "academic", None)]),
    ("yudi", "玉帝", ["玉皇大帝"], "character", [112],
     [(67, "comparison", None), (112, "primary", None), (113, "academic", None),
      (114, "deep_dive", "玉皇大帝"), (115, "gaiden", "玉皇大帝")]),
    ("bailongma", "白龙马", ["小白龙", "玉龙三太子"], "character", [128],
     [(126, "collection", None), (127, "archive", None), (128, "primary", None),
      (129, "gaiden", None), (130, "academic", None)]),
    ("zhizhujing", "蜘蛛精", ["蜘蛛精七姐妹"], "group", [158],
     [(157, "deep_dive", None), (158, "primary", None), (159, "collection", None),
      (160, "academic", None), (161, "gaiden", None)]),
    ("guanyin", "观音", ["观音菩萨", "鱼篮观音"], "character", [167],
     [(167, "primary", None), (168, "gaiden", None),
      (169, "deep_dive", "观音菩萨"), (170, "academic", "观音菩萨"),
      (206, "gaiden", "鱼篮观音")]),
    ("jinjiao-yinjiao", "金角银角", ["金角大王", "银角大王"], "group", [187, 195],
     [(187, "primary", "金角大王"), (188, "deep_dive", None),
      (189, "gaiden", None), (190, "academic", None),
      (195, "primary", "银角大王")]),
    ("erlangshen", "二郎神", ["杨戬", "二郎真君"], "character", [10],
     [(9, "deep_dive", None), (10, "primary", None), (11, "archive", None),
      (12, "academic", None)]),
    ("taishang-laojun", "太上老君", ["老君"], "character", [41],
     [(40, "deep_dive", None), (41, "primary", None), (42, "gaiden", None),
      (43, "academic", None)]),
    ("shaseng", "沙僧", ["沙和尚", "卷帘大将"], "character", [86],
     [(85, "deep_dive", None), (86, "primary", None), (87, "gaiden", None),
      (88, "academic", None)]),
    ("baigujing", "白骨精", ["白骨夫人"], "character", [122],
     [(121, "deep_dive", None), (122, "primary", None), (123, "gaiden", None),
      (124, "academic", None)]),
    ("honghaier", "红孩儿", ["圣婴大王"], "character", [138],
     [(137, "deep_dive", None), (138, "primary", None), (139, "gaiden", None),
      (140, "academic", None)]),
    ("puti-zushi", "菩提祖师", ["须菩提"], "character", [151],
     [(150, "deep_dive", None), (151, "primary", None), (152, "gaiden", None),
      (153, "academic", None)]),
    ("tieshan-gongzhu", "铁扇公主", ["罗刹女"], "character", [192],
     [(143, "gaiden", "罗刹女"), (191, "deep_dive", None),
      (192, "primary", None), (193, "academic", None)]),
    ("liuer-mihou", "六耳猕猴", [], "character", [16],
     [(15, "deep_dive", None), (16, "primary", None), (17, "academic", None)]),
    ("nezha", "哪吒", ["哪吒三太子"], "character", [24],
     [(24, "primary", None), (25, "gaiden", None), (26, "academic", None)]),
    ("nverguo-guwang", "女儿国国王", ["西梁女王"], "character", [51],
     [(50, "deep_dive", None), (51, "primary", None), (52, "academic", None)]),
    ("rulai", "如来", ["如来佛祖", "释迦牟尼"], "character", [54],
     [(54, "primary", None), (55, "deep_dive", "如来佛祖"),
      (56, "collection", "如来佛祖")]),
    ("linggan-dawang", "灵感大王", [], "character", [95],
     [(94, "deep_dive", None), (95, "primary", None), (96, "gaiden", None)]),
    ("zhubajie", "猪八戒", ["天蓬元帅", "猪刚鬣"], "character", [105],
     [(104, "deep_dive", None), (105, "primary", None), (106, "academic", None)]),
    ("yutu-jing", "玉兔精", ["玉兔"], "character", [110],
     [(109, "deep_dive", None), (110, "primary", None), (111, "academic", None)]),
    ("baiyan-mojun", "百眼魔君", ["多目怪"], "character", [131],
     [(36, "deep_dive", "多目怪"), (131, "primary", None), (132, "gaiden", None)]),
    ("laoshu-jing", "老鼠精", ["地涌夫人"], "character", [146],
     [(145, "deep_dive", None), (146, "primary", None), (147, "academic", None)]),
    ("xiezi-jing", "蝎子精", [], "character", [163],
     [(162, "deep_dive", None), (163, "primary", None), (164, "academic", None)]),
    ("jinsheng-gong-niangniang", "金圣宫娘娘", [], "character", [183],
     [(181, "deep_dive", None), (182, "gaiden", None), (183, "primary", None)]),
    ("gaocuilan", "高翠兰", [], "character", [205],
     [(203, "deep_dive", None), (204, "gaiden", None), (205, "primary", None)]),
    ("jiutou-chong", "九头虫", ["九头驸马"], "character", [5],
     [(5, "primary", None), (6, "gaiden", "九头驸马")]),
    ("dapeng-jinchi-diao", "大鹏金翅雕", ["金翅大鹏"], "character", [37],
     [(37, "primary", None), (38, "gaiden", None)]),
    ("taibai-jinxing", "太白金星", [], "character", [46],
     [(45, "deep_dive", None), (46, "primary", None)]),
    ("xiaoyao", "小妖", ["被借来的道具"], "group", [66],
     [(66, "primary", None), (166, "archive", None)]),
    ("angri-xingguan", "昴日星官", [], "character", [78],
     [(78, "primary", None), (79, "gaiden", None)]),
    ("dujiaosi-dawang", "独角兕大王", ["青牛精"], "character", [102],
     [(102, "primary", None), (200, "deep_dive", "青牛精")]),
    ("wangmu-niangniang", "王母娘娘", [], "character", [117],
     [(117, "primary", None), (118, "academic", None)]),
    ("baihuaxiu", "百花羞", [], "character", [134],
     [(133, "archive", None), (134, "primary", None)]),
    ("xiabing", "虾兵", [], "character", [155],
     [(155, "primary", None), (156, "archive", None)]),
    ("saitaisui", "赛太岁", [], "character", [173],
     [(172, "deep_dive", None), (173, "primary", None)]),
    ("chechi-sanguoshi", "车迟国三国师", ["虎力大仙", "鹿力大仙", "羊力大仙"], "group", [174],
     [(174, "primary", None), (175, "gaiden", None)]),
    ("jiaye", "迦叶", ["阿傩", "阿傩·迦叶"], "character", [198],
     [(178, "gaiden", None), (198, "primary", None)]),
    ("zhenyuan-daxian", "镇元大仙", ["镇元子"], "character", [197],
     [(196, "deep_dive", None), (197, "primary", None)]),
    ("huangfeng-guai", "黄风怪", [], "character", [211],
     [(211, "primary", None), (212, "gaiden", None)]),
    ("heixiong-jing", "黑熊精", [], "character", [215],
     [(214, "deep_dive", None), (215, "primary", None)]),
]

# ------------------------------------------------------------- singletons (71)
# num: (entity_id, name, entity_type, aliases)
SINGLETONS = {
    1: ("wansheng-gongzhu", "万圣公主", "character", []),
    3: ("wuchao-chanshi", "乌巢禅师", "character", []),
    4: ("wujiguo-guwang", "乌鸡国国王", "character", []),
    7: ("jiuling-yuansheng", "九灵元圣", "character", []),
    8: ("ershiba-xiu", "二十八宿", "group", []),
    13: ("renwu-fenlei-zengbu", "人物分类增补", "system", []),
    14: ("renwu-puxi", "人物谱系", "system", ["人物谱系表"]),
    18: ("liuboqin", "刘伯钦", "character", []),
    19: ("nanji-xianweng", "南极仙翁", "character", []),
    20: ("ouerjie", "卵二姐", "character", []),
    21: ("qujing-wuzhong", "取经五众", "group", ["取经团队"]),
    22: ("qujing-tuandui", "取经团队动力学", "group", ["取经团队"]),
    23: ("bian-zhexue", "变的哲学", "topic", ["七十二变"]),
    30: ("husong-dui", "护送队", "group", ["四值功曹", "五方揭谛", "六丁六甲"]),
    31: ("sida-tianwang", "四大天王", "group", []),
    32: ("sihai-longwang", "四海龙王", "group", []),
    33: ("guoshiwang-pusa", "国师王菩萨", "character", []),
    34: ("tudigong", "土地公", "character", []),
    35: ("difu-tixi", "地府体系", "system", []),
    39: ("tianting-tixi", "天庭体系", "system", ["天庭"]),
    44: ("taizong-lishimin", "太宗李世民", "character", ["唐太宗"]),
    53: ("ruyi-zhenxian", "如意真仙", "character", []),
    57: ("yaoguai-qunti-xingtai", "妖怪群体组织形态", "system", []),
    58: ("yaoguai-puxi", "妖怪谱系", "system", []),
    59: ("change", "嫦娥", "character", []),
    64: ("baoxiangguo-wanghou", "宝象国国王后", "character", []),
    65: ("baoxiangguo-guwang", "宝象国国王", "character", []),
    68: ("milefo", "弥勒佛", "character", []),
    70: ("tuota-litianwang", "托塔李天王", "character", ["李靖"]),
    71: ("saotaren", "扫塔人", "character", []),
    72: ("jieyin-fozu", "接引佛祖", "character", []),
    73: ("tuiyun-tongzi", "推云童子", "character", []),
    74: ("aoguang", "敖广", "character", ["东海龙王"]),
    75: ("wenshu-puxian", "文殊与普贤", "group", ["文殊菩萨", "普贤菩萨"]),
    76: ("rizhi-gongcao", "日值功曹", "character", []),
    77: ("mingdai-yuanxing-duizhao", "明代历史原型对照", "topic", []),
    80: ("youlai-youqu", "有来有去", "character", []),
    82: ("xingxian", "杏仙", "character", []),
    83: ("ciyao-renwu-wangluo", "次要人物关系网络", "system", []),
    84: ("yinwenjiao", "殷温娇", "character", []),
    89: ("niqiu", "泥鳅", "character", []),
    90: ("jinghe-longwang", "泾河龙王", "character", []),
    92: ("huoyanshan-tudi", "火焰山土地", "character", []),
    93: ("lingji-pusa", "灵吉菩萨", "character", []),
    97: ("randeng-gufo", "燃灯古佛", "character", []),
    103: ("shituoling-sanmo", "狮驼岭三魔", "group", ["青狮", "白象", "大鹏"]),
    116: ("yumian-huli", "玉面狐狸", "character", []),
    120: ("baixiangjing", "白象精", "character", []),
    125: ("bailujing", "白鹿精", "character", []),
    135: ("jinguer", "紧箍儿", "artifact", ["紧箍"]),
    136: ("zijinling", "紫金铃", "artifact", []),
    141: ("hongmangjing", "红蟒精", "character", []),
    142: ("geigudu-zhangzhe", "给孤独长者", "character", []),
    144: ("laoyuan", "老鼋", "character", []),
    148: ("bajiaoshan", "芭蕉扇", "artifact", []),
    149: ("jingjiling", "荆棘岭", "place", []),
    154: ("huxianfeng", "虎先锋", "character", []),
    165: ("yuanshoucheng", "袁守诚", "character", []),
    171: ("guiju", "规矩", "topic", []),
    176: ("pihan-pishu-pichen", "辟寒辟暑辟尘", "group", []),
    177: ("bianyuan-shenqi", "边缘神祇", "group", []),
    179: ("tongbi-yuanhou", "通臂猿猴", "character", []),
    180: ("jingangzhuo", "金刚琢", "artifact", []),
    184: ("jinchi-zhanglao", "金池长老", "character", []),
    185: ("jingubang", "金箍棒", "artifact", []),
    194: ("tongtaifu", "铜台府", "place", []),
    199: ("chenguanbao", "陈关保", "character", []),
    201: ("qingshijing", "青狮精", "character", []),
    202: ("tuoluozhuang", "驼罗庄", "place", []),
    207: ("huangmei-laofo", "黄眉老佛", "character", ["黄眉大王"]),
    213: ("lishan-laomu", "黎山老母", "character", []),
}

# Non-character re-labels: num -> (type, category). File & ID unchanged.
RELABEL = {}
for _n in (13, 14, 35, 39, 57, 58, 83):
    RELABEL[_n] = ("system", "体系专题")
for _n in (8, 21, 22, 30, 31, 32, 66, 75, 103, 176, 177):
    RELABEL[_n] = ("group", "群体专题")
for _n in (23, 77, 171):
    RELABEL[_n] = ("topic", "主题专题")
for _n in (135, 136, 148, 180, 185):
    RELABEL[_n] = ("artifact", "器物传记")
for _n in (149, 194, 202):
    RELABEL[_n] = ("place", "地点")

RELATED_ENTITIES = {
    "zijinling": ["saitaisui"], "bajiaoshan": ["tieshan-gongzhu"],
    "jingangzhuo": ["taishang-laojun", "dujiaosi-dawang"],
    "jingubang": ["sunwukong"], "jinguer": ["sunwukong", "tangseng"],
    "tongguan-wendie": ["tangseng"], "shaseng-nianzhu": ["shaseng"],
    "shaseng-biandan": ["shaseng"], "bailongma-titie": ["bailongma"],
    "zijin-boyu": ["tangseng"], "jiuhuan-xizhang": ["tangseng"],
    "bagualu": ["taishang-laojun"], "tuota-tianwang-ta": ["tuota-litianwang", "nezha"],
    "jingjiling": ["xingxian"], "huoyanshan-tudi": ["tieshan-gongzhu"],
}

# ------------------------------------------------------- collection extracts
# (new_num, source_num, start_line, end_line_exclusive, title, entity_id,
#  entity_name_or_None_if_existing, entity_type, variant_type, facet)
# Line numbers are 1-based in the source file as normalized (frontmatter incl.).
EXTRACTS = [
    (216, 56, 184, 253, "如来佛祖：布局者的成本核算", "rulai", None, "character", "deep_dive", "如来佛祖"),
    (217, 126, 60, 145, "白龙马：被遗忘的第五人", "bailongma", None, "character", "deep_dive", None),
    (218, 126, 145, 256, "通关文牒：被越界、被烧焦、被留白的旅程档案", "tongguan-wendie", "通关文牒", "artifact", "primary", None),
    (219, 126, 256, 319, "西游记里的吃：蟠桃、金丹、人参果与唐僧肉的长生资源体系", "chi-ziyuan-tixi", "西游记里的吃", "topic", "primary", None),
    (220, 92, 32, 102, "火焰山土地：那场火不是我放的，但我守了一辈子", "huoyanshan-tudi", None, "character", "primary", None),
]
_SEG135 = [
    ("紧箍儿的内侧", "jinguer", None, "artifact", "primary", None),
    ("沙僧的念珠", "shaseng-nianzhu", "沙僧的念珠", "artifact", "primary", None),
    ("沙僧的扁担", "shaseng-biandan", "沙僧的扁担", "artifact", "primary", None),
    ("白龙马的马蹄铁", "bailongma-titie", "白龙马的马蹄铁", "artifact", "primary", None),
    ("金箍棒的棒纹", "jingubang", None, "artifact", "gaiden", None),
    ("南天门", "nantianmen", "南天门", "place", "primary", None),
    ("五行山", "wuxingshan", "五行山", "place", "primary", None),
    ("紧箍咒", "jinguzhou", "紧箍咒", "artifact", "primary", None),
    ("紫金钵盂", "zijin-boyu", "紫金钵盂", "artifact", "primary", None),
    ("九环锡杖", "jiuhuan-xizhang", "九环锡杖", "artifact", "primary", None),
    ("通关文牒", "tongguan-wendie", None, "artifact", "gaiden", None),
    ("斜月三星洞", "xieyue-sanxingdong", "斜月三星洞", "place", "primary", None),
    ("虎先锋", "huxianfeng", None, "character", "gaiden", None),
    ("玄奘的脚", "tangseng", None, "character", "facet", "玄奘"),
    ("天蓬元帅", "zhubajie", None, "character", "facet", "天蓬元帅"),
    ("卷帘大将", "shaseng", None, "character", "facet", "卷帘大将"),
    ("八卦炉", "bagualu", "八卦炉", "artifact", "primary", None),
    ("紧箍儿", "jinguer", None, "artifact", "gaiden", None),
    ("托塔李天王的塔", "tuota-tianwang-ta", "托塔李天王的塔", "artifact", "primary", None),
    ("月宫", "yuegong", "月宫", "place", "primary", None),
    ("蟠桃园的土地", "pantaoyuan-tudi", "蟠桃园的土地", "character", "primary", None),
]
_STARTS135 = [48, 164, 331, 458, 597, 742, 921, 1090, 1217, 1364, 1463, 1618,
              1671, 1712, 1787, 1880, 1951, 1984, 2065, 2132, 2215, 2268]
for _i, (_title, _eid, _ename, _etype, _vt, _facet) in enumerate(_SEG135):
    EXTRACTS.append((221 + _i, 135, _STARTS135[_i], _STARTS135[_i + 1],
                     _title, _eid, _ename, _etype, _vt, _facet))

# Collection contains-registry: collection num -> [(title, entry_num_or_None, relation)]
COLLECTION_CONTAINS = {
    56: [("如来佛祖：布局者的成本核算（本体）", 216, "extracted-unique"),
         ("牛魔王：另一个版本的悟空", 99, "duplicate-of-independent"),
         ("青牛精：金刚琢套住的，到底是谁？", 200, "duplicate-of-independent"),
         ("六耳猕猴：打自己", 15, "duplicate-of-independent"),
         ("灵感大王：当勒索被制度化以后", 94, "duplicate-of-independent"),
         ("狮驼岭三魔：罪责的蒸发", 103, "duplicate-of-independent"),
         ("辟寒、辟暑、辟尘：当抢劫变成了惯例", 176, "duplicate-of-independent"),
         ("白鹿精：一千一百一十一个心洞", 125, "duplicate-of-independent"),
         ("孙悟空：从石头到石头", 60, "duplicate-of-independent"),
         ("猪八戒：那个随时准备散伙的人", 104, "duplicate-of-independent"),
         ("沙僧：从不惹事的人", 85, "duplicate-of-independent"),
         ("白龙马：被遗忘的第五人", 126, "duplicate-of-independent"),
         ("观音菩萨：取经工程的全项目复盘", 169, "duplicate-of-independent"),
         ("太上老君：兜率宫的炼丹人", 40, "duplicate-of-independent")],
    126: [("白龙马：被遗忘的第五人", 217, "extracted-unique"),
          ("通关文牒：被越界、被烧焦、被留白的旅程档案", 218, "extracted-unique"),
          ("西游记里的吃", 219, "extracted-unique"),
          ("“变”的哲学：七十二变的能力边界", 23, "duplicate-of-independent")],
    92: [("火焰山土地：那场火不是我放的，但我守了一辈子", 220, "extracted-unique"),
         ("菩提祖师·外传：方寸山的空教室（附录两遍）", 152, "duplicate-of-independent-x2")],
    135: [(t, 221 + i, "extracted-unique") for i, (t, *_r) in enumerate(_SEG135)],
    159: [],
}
# Originals re-marked as collections (159 already in group table as collection).
EXTRA_COLLECTIONS = {92, 135}  # singleton whose file is a collection container


def cid(num):
    return f"character-{num:03d}"


def genre_of(original_path, variant_type):
    name = original_path.rsplit("/", 1)[-1]
    if "对照专题" in name:
        return "comparison"
    if "合集" in name:
        return "collection"
    if "深化专题" in name or name.endswith("深化.md"):
        return "academic"
    if "方向二" in name:
        return "deep_dive"
    if "外传" in name or "器物传记" in name:
        return "gaiden"
    if variant_type in ("deep_dive", "gaiden", "academic", "comparison", "collection"):
        return variant_type
    return "zhengchuan"


def parse_md(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    fm = yaml.safe_load(m.group(1)) if m else {}
    body = text[m.end():] if m else text
    return fm, body


def write_md(path, fm, body):
    dumped = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=100000)
    path.write_text(f"---\n{dumped}---\n{body}", encoding="utf-8")


def manifest():
    if MANIFEST.exists():
        return "exists (kept)"
    files = []
    for p in sorted(CONTENT.rglob("*")):
        if p.is_file():
            data = p.read_bytes()
            files.append({"path": str(p.relative_to(CONTENT)),
                          "size": len(data),
                          "sha256": hashlib.sha256(data).hexdigest()})
    MANIFEST.write_text(json.dumps(
        {"note": "pre-aggregation state of content/; rollback = restore these files",
         "file_count": len(files),
         "total_size": sum(f["size"] for f in files),
         "files": files}, ensure_ascii=False, indent=2), encoding="utf-8")
    return f"created ({len(files)} files)"


def main():
    print("manifest:", manifest())

    # ---- build entity assignment for original 215
    assign = {}   # num -> dict(entity_id, variant_type, is_primary, facet)
    entities = {}  # entity_id -> dict
    for eid, name, aliases, etype, primaries, entries in GROUPS:
        entities[eid] = {"entity_id": eid, "name": name, "aliases": aliases,
                         "entity_type": etype,
                         "primary_entry": [cid(p) for p in primaries],
                         "entries": []}
        for num, vt, facet in entries:
            assign[num] = {"entity_id": eid, "variant_type": vt,
                           "is_primary": num in primaries, "facet": facet}
    for num, (eid, name, etype, aliases) in SINGLETONS.items():
        vt = "collection" if num in EXTRA_COLLECTIONS else "primary"
        # primary_entry filled later (092's primary is the extract 220)
        entities[eid] = {"entity_id": eid, "name": name, "aliases": aliases,
                         "entity_type": etype,
                         "primary_entry": [cid(num)], "entries": []}
        assign[num] = {"entity_id": eid, "variant_type": vt,
                       "is_primary": num not in EXTRA_COLLECTIONS, "facet": None}
    assert len(assign) == 215, len(assign)
    assert set(assign) == set(range(1, 216))

    # ---- extracts: create files + assignments
    extract_meta = {}
    for (num, src, start, end, title, eid, ename, etype, vt, facet) in EXTRACTS:
        src_lines = (CHARS / f"{cid(src)}.md").read_text(encoding="utf-8").splitlines()
        segment = "\n".join(src_lines[start - 1:end - 1]).strip() + "\n"
        if not segment.startswith("# "):
            segment = f"# {title}\n\n{segment}"
        src_fm, _ = parse_md(CHARS / f"{cid(src)}.md")
        paras = [p.strip() for p in re.split(r"\n\s*\n", segment)
                 if p.strip() and not p.strip().startswith(("#", ">", "---", "**延伸"))]
        summary = re.sub(r"\s+", " ", paras[0])[:180] if paras else None
        chapter_refs = sorted({int(x) for x in re.findall(r"第(\d{1,3})回", segment)
                               if 1 <= int(x) <= 100})
        category = {"artifact": "器物传记", "place": "地点", "topic": "主题专题",
                    "character": "人物分析"}.get(etype, "人物分析")
        fm = {
            "id": cid(num), "type": etype, "title": title, "slug": cid(num),
            "category": category, "chapter_no": None, "summary": summary,
            "tags": [category, "个人创作"],
            "characters": [], "places": [],
            "chapter_refs": chapter_refs,
            "source_refs": [{"chapter_no": c, "anchor": f"source-{c:03d}",
                             "paragraph": None} for c in chapter_refs],
            "related": [cid(src)],
            "verification_status": src_fm.get("verification_status"),
            "original_path": f"{src_fm.get('original_path')}#segment-{title}",
            "word_count": len(re.sub(r"\s", "", segment)),
            "updated": None, "track": "个人创作",
            "entity_id": eid, "variant_type": vt,
            "is_primary": vt == "primary", "in_search_index": True,
            "derived_from": cid(src),
        }
        if facet:
            fm["facet"] = facet
        write_md(CHARS / f"{cid(num)}.md", fm, "\n" + segment)
        if eid not in entities:
            entities[eid] = {"entity_id": eid, "name": ename, "aliases": [],
                             "entity_type": etype, "primary_entry": [], "entries": []}
        assign[num] = {"entity_id": eid, "variant_type": vt,
                       "is_primary": vt == "primary", "facet": facet,
                       "derived_from": cid(src)}
        extract_meta[num] = {"title": title, "type": etype, "category": category,
                             "summary": summary, "chapter_refs": chapter_refs,
                             "original_path": fm["original_path"]}
    # 092 primary is its extract
    entities["huoyanshan-tudi"]["primary_entry"] = [cid(220)]

    # ---- frontmatter rewrite for originals + build entity entries
    index = json.loads((CONTENT / "index.json").read_text(encoding="utf-8"))
    index_by_id = {e["id"]: e for e in index["entries"]}

    for num in sorted(assign):
        a = assign[num]
        path = CHARS / f"{cid(num)}.md"
        fm, body = parse_md(path)
        in_search = a["variant_type"] not in ("archive", "collection")
        if num <= 215:
            if num in RELABEL:
                fm["type"], fm["category"] = RELABEL[num]
            fm["entity_id"] = a["entity_id"]
            fm["variant_type"] = a["variant_type"]
            fm["is_primary"] = a["is_primary"]
            fm["in_search_index"] = in_search
            if a["facet"]:
                fm["facet"] = a["facet"]
            elif "facet" in fm:
                del fm["facet"]
            genre = genre_of(fm.get("original_path", ""), a["variant_type"])
            if genre == "gaiden" and not fm.get("track"):
                fm["track"] = "个人创作"
                if "个人创作" not in (fm.get("tags") or []):
                    fm["tags"] = (fm.get("tags") or []) + ["个人创作"]
            write_md(path, fm, body)
        else:
            genre = "deep_dive" if num in (216, 217) else "gaiden"
        entry = {"entry_id": cid(num), "title": fm["title"],
                 "variant_type": a["variant_type"], "genre": genre,
                 "is_primary": a["is_primary"], "in_search_index": in_search}
        if a["facet"]:
            entry["facet"] = a["facet"]
        if a.get("derived_from"):
            entry["derived_from"] = a["derived_from"]
        if num in COLLECTION_CONTAINS:
            entry["contains"] = [
                {"title": t, "entry_id": cid(n) if n else None, "relation": r}
                for t, n, r in COLLECTION_CONTAINS[num]]
        if num in (92, 152):
            entry["duplicate_suspect"] = (
                "092 文件尾部整段附录 152 两遍；已抽出 092 独有部分为 "
                "character-220，092 标 collection 不入检索，152 保留原位")
        entities[a["entity_id"]]["entries"].append(entry)

        # index.json sync
        if cid(num) in index_by_id:
            ie = index_by_id[cid(num)]
        else:
            meta = extract_meta[num]
            ie = {"id": cid(num), "type": meta["type"], "title": meta["title"],
                  "path": f"characters/{cid(num)}.md", "category": meta["category"],
                  "chapter_no": None, "summary": meta["summary"],
                  "characters": [], "places": [],
                  "chapter_refs": meta["chapter_refs"],
                  "related": [a["derived_from"]],
                  "original_path": meta["original_path"]}
            index["entries"].append(ie)
            index_by_id[cid(num)] = ie
        ie["type"] = fm["type"]
        ie["category"] = fm["category"]
        ie["entity_id"] = a["entity_id"]
        ie["variant_type"] = a["variant_type"]
        ie["is_primary"] = a["is_primary"]
        ie["in_search_index"] = in_search
        if a["facet"]:
            ie["facet"] = a["facet"]
        if a.get("derived_from"):
            ie["derived_from"] = a["derived_from"]
        if fm.get("track"):
            ie["track"] = fm["track"]

    # primary_entry lists for extract-created entities + related links
    for eid, ent in entities.items():
        prim = [e["entry_id"] for e in ent["entries"] if e["is_primary"]]
        ent["primary_entry"] = prim
        if eid in RELATED_ENTITIES:
            ent["related_entities"] = RELATED_ENTITIES[eid]
        ent["entries"].sort(key=lambda e: (not e["is_primary"], e["entry_id"]))

    ent_list = sorted(entities.values(), key=lambda e: e["entity_id"])
    (CONTENT / "entities.json").write_text(json.dumps(
        {"name": "xiyouji-entities", "version": 1,
         "note": "实体聚合层：条目原文/ID/路径不变，实体只做聚合与导航。"
                 "variant_type: primary/deep_dive/gaiden/academic/comparison/"
                 "facet/archive/collection；archive 与 collection 不入 AI 检索索引。",
         "entity_count": len(ent_list),
         "entry_count": sum(len(e["entries"]) for e in ent_list),
         "entities": ent_list}, ensure_ascii=False, indent=2), encoding="utf-8")

    index["counts"] = dict(collections.Counter(e["type"] for e in index["entries"]))
    index["version"] = 2
    (CONTENT / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- README section (idempotent)
    readme = CONTENT / "README.md"
    text = readme.read_text(encoding="utf-8")
    marker = "## 实体聚合层（entities.json）"
    if marker not in text:
        text += f"""
{marker}

人物变体聚合（2026-12-25 执行，方案见审计/变体分析报告）：215 篇人物条目
按同名+别名聚合为实体，原文、ID、路径全部不变；合集文件
（character-056/126/135/092）独有段落抽出为 character-216…241 新条目
（frontmatter `derived_from` 标注来源），合集本体保留。

- `entities.json`：实体层。每实体含 `entity_id`（英文 slug）、`name`、
  `aliases`、`entity_type`（character/group/artifact/place/system/topic）、
  `primary_entry`（双人实体为两条）、`entries[]`（entry_id / variant_type /
  genre / is_primary / facet / in_search_index，合集条目另含 `contains`
  子篇目登记）。
- `variant_type`：`primary` 正传主条目 / `deep_dive` 方向二 / `gaiden` 外传 /
  `academic` 深化专题 / `comparison` 对照 / `facet` 身份面（如玄奘、金蝉子
  之于唐僧）/ `archive` 同题落选稿 / `collection` 合集容器。
  `archive` 与 `collection` 的 `in_search_index=false`，AI 导读检索应排除；
  外传（gaiden/facet）为个人创作，引用时须标注，不得当作原著事实。
- 主条目标准：正传优先，无正传用深化专题，外传永不作主条目
  （单篇实体与百花羞/虾兵/迦叶等无正传组除外），金角银角双主条目。
- 非人物条目已改标 type/category（artifact/group/system/place/topic），
  文件仍在 `characters/`，ID 不变。
- 阅读站以实体为路由、变体作页签；旧 character-XXX 路由保留并跳转到
  实体页对应页签。`index.json` 条目同步含 entity_id/variant_type/
  is_primary/in_search_index 字段。
- 重新生成：`python3 ../tools/aggregate.py`（幂等；聚合前清单在
  `../pre-aggregation-manifest.json`）。
"""
        readme.write_text(text, encoding="utf-8")

    stats = {
        "entities": len(ent_list),
        "entities_by_type": dict(collections.Counter(e["entity_type"] for e in ent_list)),
        "entries_covered": sum(len(e["entries"]) for e in ent_list),
        "original_entries": 215,
        "extracted_entries": len(EXTRACTS),
        "variant_counts": dict(collections.Counter(
            e["variant_type"] for ent in ent_list for e in ent["entries"])),
        "in_search_true": sum(1 for ent in ent_list for e in ent["entries"]
                              if e["in_search_index"]),
        "in_search_false": sum(1 for ent in ent_list for e in ent["entries"]
                               if not e["in_search_index"]),
        "primary_entries": sum(1 for ent in ent_list for e in ent["entries"]
                               if e["is_primary"]),
        "dual_primary_entities": [e["entity_id"] for e in ent_list
                                  if len(e["primary_entry"]) > 1],
        "no_primary_entities": [e["entity_id"] for e in ent_list
                                if not e["primary_entry"]],
        "relabeled": {cid(n): RELABEL[n] for n in sorted(RELABEL)},
        "index_entries": len(index["entries"]),
        "index_counts": index["counts"],
    }
    STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
