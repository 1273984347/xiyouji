#!/usr/bin/env python3
"""构建《西游记》取经路线站点数据 journey-route.json。

站点序列为人工策展（依据逐回解读回目/摘要与 chapters-metadata 地点信号），
脚本负责：盘点地点信号、校验站点-回目证据、输出站点 JSON 与统计。
地理口径：真实地名给大致现代对应与经纬度（coord_type=real_approx）；
虚构/半虚构地点只给西行走廊示意坐标（coord_type=schematic），不编造经纬度。
"""
import json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')

# name, aliases, (ch_start, ch_end), event, characters, place_type, coord_type,
# modern_correspondence, (lon, lat) or None, schematic (x, y), segment
STATIONS = [
 ("长安（大唐）", ["长安","大唐"], (12,13), "唐僧领旨出发，唐太宗送行", ["唐僧","唐太宗","观音"], "real", "real_approx", "西安一带", (108.94,34.34), (96,62), "outbound"),
 ("双叉岭", ["双叉岭"], (13,13), "首难陷虎穴，太白金星相救，刘伯钦留僧", ["唐僧","刘伯钦","太白金星"], "fictional", "schematic", None, None, (93,58), "outbound"),
 ("两界山（五行山）", ["两界山","五行山"], (14,14), "揭帖放出孙悟空，收为大徒弟", ["唐僧","孙悟空"], "fictional", "schematic", None, None, (90,63), "outbound"),
 ("鹰愁涧（蛇盘山）", ["鹰愁涧","蛇盘山"], (15,15), "小白龙化白龙马，取经团队添脚力", ["唐僧","孙悟空","白龙马","观音"], "fictional", "schematic", None, None, (87,57), "outbound"),
 ("观音禅院·黑风山", ["观音院","黑风山"], (16,17), "袈裟被盗，观音收服黑熊精守山", ["唐僧","孙悟空","黑熊精","观音"], "fictional", "schematic", None, None, (84,62), "outbound"),
 ("高老庄·云栈洞", ["高老庄","云栈洞"], (18,19), "降伏猪八戒，收为二徒弟", ["唐僧","孙悟空","猪八戒"], "fictional", "schematic", None, None, (81,56), "outbound"),
 ("浮屠山", ["浮屠山"], (19,19), "乌巢禅师传授《心经》", ["唐僧","孙悟空","猪八戒"], "fictional", "schematic", None, None, (79,60), "outbound"),
 ("黄风岭", ["黄风岭"], (20,21), "黄风怪三昧神风，灵吉菩萨定风", ["唐僧","孙悟空","猪八戒","黄风怪"], "fictional", "schematic", None, None, (76,55), "outbound"),
 ("流沙河", ["流沙河"], (22,22), "收沙悟净为三徒弟，团队齐备", ["唐僧","孙悟空","猪八戒","沙僧"], "semi_fictional", "schematic", "或与西北流沙河道意象相关，无确指", None, (73,60), "outbound"),
 ("莫家庄（四圣试禅心）", ["四圣","莫家庄"], (23,23), "黎山老母与菩萨化身试禅心，八戒受戒", ["唐僧","孙悟空","猪八戒","沙僧"], "fictional", "schematic", None, None, (71,54), "outbound"),
 ("五庄观（万寿山）", ["五庄观","万寿山"], (24,26), "偷吃人参果、推倒果树，观音甘泉活树", ["唐僧","孙悟空","镇元大仙","观音"], "fictional", "schematic", None, None, (68,59), "outbound"),
 ("白虎岭", ["白虎岭","白骨"], (27,27), "三打白骨精，唐僧逐走悟空", ["唐僧","孙悟空","白骨精"], "fictional", "schematic", None, None, (65,53), "outbound"),
 ("宝象国·黑松林（碗子山）", ["黑松林","黄袍怪","宝象"], (28,31), "黄袍怪擒唐僧，八戒激将请回悟空", ["唐僧","孙悟空","猪八戒","黄袍怪"], "fictional", "schematic", None, None, (62,58), "outbound"),
 ("平顶山·莲花洞", ["平顶山","莲花洞"], (32,35), "金角银角五件法宝，悟空智夺葫芦", ["唐僧","孙悟空","金角银角"], "fictional", "schematic", None, None, (59,52), "outbound"),
 ("乌鸡国·宝林寺", ["乌鸡国","宝林寺"], (36,39), "井中冤魂诉冤，救活乌鸡国王", ["唐僧","孙悟空","乌鸡国王"], "fictional", "schematic", None, None, (56,57), "outbound"),
 ("号山·火云洞", ["号山","火云洞","红孩儿"], (40,42), "红孩儿三昧真火，观音收为善财童子", ["唐僧","孙悟空","红孩儿","观音"], "fictional", "schematic", None, None, (53,51), "outbound"),
 ("黑水河", ["黑水河"], (43,43), "鼍龙擒唐僧，西海龙王收服外甥", ["唐僧","孙悟空","沙僧"], "fictional", "schematic", None, None, (51,55), "outbound"),
 ("车迟国", ["车迟国"], (44,46), "斗法三仙，虎鹿羊力大仙败亡", ["唐僧","孙悟空","车迟国王"], "fictional", "schematic", None, None, (48,50), "outbound"),
 ("通天河·陈家庄", ["通天河","陈家庄"], (47,49), "灵感大王吃童男女，观音鱼篮收服", ["唐僧","孙悟空","灵感大王","观音"], "semi_fictional", "schematic", "或借真实大河意象，无确指", None, (45,55), "outbound"),
 ("金兜洞（金山）", ["金兜","独角兕"], (50,52), "独角兕大王金刚琢收尽兵器，老君收青牛", ["唐僧","孙悟空","独角兕大王","太上老君"], "fictional", "schematic", None, None, (42,49), "outbound"),
 ("西梁女国·子母河", ["西梁女国","子母河","毒敌山"], (53,55), "误饮子母河水，女王招亲，蝎子精被降", ["唐僧","孙悟空","猪八戒","西梁女王"], "fictional", "schematic", None, None, (39,54), "outbound"),
 ("真假美猴王（途中）", ["真假","六耳"], (56,58), "诛草寇再逐悟空，六耳猕猴搅乱乾坤", ["唐僧","孙悟空","六耳猕猴","如来"], "fictional", "schematic", None, None, (36,48), "outbound"),
 ("火焰山·翠云山", ["火焰山","芭蕉洞","积雷山"], (59,61), "三调芭蕉扇，灭火通行", ["唐僧","孙悟空","铁扇公主","牛魔王"], "real", "real_approx", "吐鲁番火焰山一带（借真实地名）", (89.18,42.95), (33,53), "outbound"),
 ("祭赛国·金光寺", ["祭赛国","金光寺","碧波潭"], (62,63), "扫塔寻宝，九头虫盗舍利被降", ["唐僧","孙悟空","九头虫"], "fictional", "schematic", None, None, (30,47), "outbound"),
 ("荆棘岭·木仙庵", ["荆棘岭","木仙庵"], (64,64), "树精谈诗论道，八戒开路", ["唐僧","孙悟空","猪八戒"], "fictional", "schematic", None, None, (28,51), "outbound"),
 ("小雷音寺", ["小雷音寺"], (65,66), "黄眉假佛设局，弥勒亲降收服", ["唐僧","孙悟空","黄眉大王","弥勒"], "fictional", "schematic", None, None, (25,46), "outbound"),
 ("驼罗庄·七绝山", ["驼罗庄","七绝山"], (67,67), "稀柿衕臭气阻路，降伏红鳞大蟒", ["唐僧","孙悟空","猪八戒"], "fictional", "schematic", None, None, (23,50), "outbound"),
 ("朱紫国·麒麟山", ["朱紫国","麒麟山"], (68,71), "悬丝诊脉，赛太岁掳走金圣宫", ["唐僧","孙悟空","朱紫国王","赛太岁"], "fictional", "schematic", None, None, (20,45), "outbound"),
 ("盘丝洞·黄花观", ["盘丝洞","黄花观","濯垢泉"], (72,73), "蜘蛛精与百眼魔君，毗蓝婆收蜈蚣", ["唐僧","孙悟空","猪八戒","蜘蛛精"], "fictional", "schematic", None, None, (18,49), "outbound"),
 ("狮驼岭·狮驼国", ["狮驼岭","狮驼国"], (74,77), "青狮白象大鹏，全书最险一战", ["唐僧","孙悟空","大鹏"], "fictional", "schematic", None, None, (15,44), "outbound"),
 ("比丘国", ["比丘国"], (78,79), "国丈献小儿心肝，寿星收白鹿", ["唐僧","孙悟空","比丘国王"], "fictional", "schematic", None, None, (13,48), "outbound"),
 ("陷空山·无底洞", ["无底洞","陷空山","黑松林"], (80,83), "地涌夫人求配偶，李天王父子收鼠精", ["唐僧","孙悟空","地涌夫人"], "fictional", "schematic", None, None, (11,43), "outbound"),
 ("灭法国", ["灭法国"], (84,84), "国王杀僧万人，悟空剃度君臣", ["唐僧","孙悟空","灭法国王"], "fictional", "schematic", None, None, (9,47), "outbound"),
 ("隐雾山·连环洞", ["隐雾山","连环洞"], (85,86), "南山大王雾里擒僧", ["唐僧","孙悟空","猪八戒"], "fictional", "schematic", None, None, (8,42), "outbound"),
 ("凤仙郡", ["凤仙郡"], (87,87), "郡侯冒天止雨，劝善施霖", ["唐僧","孙悟空","玉帝"], "fictional", "schematic", None, None, (7,45), "outbound"),
 ("玉华州·豹头山", ["玉华州","豹头山"], (88,90), "收徒授艺，黄狮精盗兵器，九灵元圣", ["唐僧","孙悟空","黄狮精","九灵元圣"], "fictional", "schematic", None, None, (6,41), "outbound"),
 ("金平府·青龙山", ["金平府","青龙山","玄英洞"], (91,92), "元夜观灯，犀牛精假佛吃油", ["唐僧","孙悟空","辟寒大王"], "fictional", "schematic", None, None, (5,44), "outbound"),
 ("天竺国", ["天竺国","布金"], (93,95), "玉兔假公主招亲，太阴星君收玉兔", ["唐僧","孙悟空","玉兔","嫦娥"], "semi_fictional", "schematic", "天竺为古印度泛称，国都为虚构", None, (4,40), "outbound"),
 ("铜台府·寇家庄", ["铜台府","寇员外"], (96,97), "寇员外斋僧圆满，遭劫后还魂", ["唐僧","孙悟空","寇员外"], "fictional", "schematic", None, None, (3.5,43), "outbound"),
 ("灵山·雷音寺（凌云渡）", ["灵山","雷音寺","凌云渡"], (98,98), "脱胎凌云渡，见如来取真经", ["唐僧","孙悟空","如来","观音"], "semi_fictional", "schematic", "或以印度灵鹫山为原型说法，属传说地理", None, (2.5,38), "outbound"),
 ("回程·通天河落水", ["通天河","九九"], (99,99), "老鼋问寿落水，九九八十一难数完", ["唐僧","孙悟空","沙僧"], "semi_fictional", "schematic", "回程同 outbound 通天河意象", None, (45,38), "return"),
 ("长安归来·五圣成真", ["长安","五圣"], (100,100), "径回东土，唐太宗迎经，五圣成真", ["唐僧","孙悟空","猪八戒","沙僧","唐太宗"], "real", "real_approx", "西安一带", (108.94,34.34), (96,44), "return"),
]

SIDE_SCENES = [
 {"name":"花果山·水帘洞","chapters":[1,2,27,28,57,58],"note":"悟空故乡/被逐归处，支线场景不入主线"},
 {"name":"天庭（灵霄宝殿/兜率宫/南天门）","chapters":[4,5,6,7,51,52],"note":"大闹天宫与搬救兵场景"},
 {"name":"南海普陀山","chapters":[8,15,42,49],"note":"观音道场，救难支线"},
 {"name":"地府","chapters":[3,10,11],"note":"悟空勾生死簿、太宗游地府"},
 {"name":"灵台方寸山·斜月三星洞","chapters":[1,2],"note":"悟空学艺处，前传支线"},
]

# 历史玄奘西行走廊参照点（非小说站点，仅作地理参照）
CORRIDOR_REFERENCE = [
 {"name":"凉州（武威）","lon":102.63,"lat":37.93,"note":"玄奘西行经河西走廊参照"},
 {"name":"玉门关","lon":93.86,"lat":40.35,"note":"出关参照"},
 {"name":"敦煌","lon":94.66,"lat":40.14,"note":"河西走廊西端参照"},
 {"name":"火焰山（吐鲁番）","lon":89.18,"lat":42.95,"note":"小说借真实地名"},
]

def parse_fm(path):
    t=open(path,encoding='utf-8').read()
    fm=t.split('---')[1] if t.startswith('---') else ''
    def scalar(k):
        m=re.search(rf'^{k}:\s*(.*)$',fm,re.M); return m.group(1).strip() if m else ''
    def lst(k):
        m=re.search(rf'^{k}:\n((?:- .*\n)+)',fm,re.M)
        return [x[2:].strip() for x in m.group(1).strip().splitlines()] if m else []
    return scalar('title'), scalar('summary'), lst('places'), lst('characters')

def main():
    chapters={}
    places_cov=0; all_places=collections.Counter()
    for i in range(1,101):
        title,summary,places,chars=parse_fm(os.path.join(CONTENT,'chapters',f'chapter-{i:03d}.md'))
        chapters[i]={'title':title,'summary':summary,'places':places,'characters':chars}
        if places: places_cov+=1
        all_places.update(places)
    meta=json.load(open(os.path.join(CONTENT,'dataset','chapters-metadata.json'),encoding='utf-8'))['chapters']
    meta_loc={c['num']:c.get('locations',[]) for c in meta}
    journey=json.load(open(os.path.join(CONTENT,'dataset','journey-map-interactive.json'),encoding='utf-8'))
    entities=json.load(open(os.path.join(CONTENT,'entities.json'),encoding='utf-8'))
    ents=entities if isinstance(entities,list) else entities.get('entities',[])
    place_ents=[e['name'] for e in ents if e.get('entity_type')=='place']

    stations=[]
    for idx,(name,aliases,(a,b),event,chars,ptype,ctype,modern,lonlat,xy,seg) in enumerate(STATIONS,1):
        evidence=[]; matched=[]
        for ch in range(a,b+1):
            evidence.append(f'chapter-{ch:03d}')
            hay=chapters[ch]['title']+chapters[ch]['summary']+' '.join(chapters[ch]['places'])+' '.join(meta_loc.get(ch,[]))
            if any(al in hay for al in aliases): matched.append(ch)
        stations.append({
            'order':idx,'name':name,'aliases':aliases,
            'chapters':{'start':a,'end':b,'label':f'第{a}回' if a==b else f'第{a}-{b}回'},
            'event':event,'characters':chars,
            'place_type':ptype,'coord_type':ctype,
            'modern_correspondence':modern,
            'lon':lonlat[0] if lonlat else None,'lat':lonlat[1] if lonlat else None,
            'schematic':{'x':xy[0],'y':xy[1]},
            'segment':seg,'evidence_doc_ids':evidence,
            'evidence_keyword_match_chapters':matched,
        })
    covered=sorted({c for s in stations for c in range(s['chapters']['start'],s['chapters']['end']+1)})
    stats={
        'stations':len(stations),
        'outbound':sum(1 for s in stations if s['segment']=='outbound'),
        'return':sum(1 for s in stations if s['segment']=='return'),
        'place_type_counts':dict(collections.Counter(s['place_type'] for s in stations)),
        'coord_type_counts':dict(collections.Counter(s['coord_type'] for s in stations)),
        'chapter_coverage':{'covered_chapters':covered,'count':len(covered),
            'range':[min(covered),max(covered)],
            'uncovered_in_12_100':[c for c in range(12,101) if c not in covered]},
        'evidence_match_stations':sum(1 for s in stations if s['evidence_keyword_match_chapters']),
        'signal_inventory':{
            'chapter_places_field_coverage':f'{places_cov}/100',
            'unique_places_in_frontmatter':len(all_places),
            'top_places':all_places.most_common(15),
            'place_entities':place_ents,
            'dataset_journey_map_nodes':len(journey.get('nodes',[])),
            'dataset_chapters_metadata_locations':sum(1 for c in meta if c.get('locations')),
        },
    }
    out={'meta':{'title':'西游记取经路线站点','version':1,
                 'note':'站点为人工策展+脚本校验；schematic坐标为西行走廊示意位置，非精确地理；real_approx为大致现代对应。',
                 'chapter_span':'第12-100回（出发至归来）'},
         'stations':stations,'side_scenes':SIDE_SCENES,
         'corridor_reference':CORRIDOR_REFERENCE,'stats':stats}
    with open(os.path.join(ROOT,'stats','journey-route.json'),'w',encoding='utf-8') as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    print(json.dumps(stats,ensure_ascii=False,indent=1))
    bad=[s['name'] for s in stations if not s['evidence_keyword_match_chapters']]
    print('NO_KEYWORD_MATCH:',bad)

if __name__=='__main__':
    main()
