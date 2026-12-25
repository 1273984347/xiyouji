#!/usr/bin/env python3
"""绘制取经路线地图主图与回目进度条图（示意底图，非精确地图）。"""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, FancyArrowPatch, Circle
import matplotlib.font_manager as fm
import numpy as np

for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
          '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc']:
    if os.path.exists(f):
        fm.fontManager.addfont(f)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
plt.rcParams['axes.unicode_minus'] = False

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'figures')
data = json.load(open(os.path.join(ROOT, 'stats', 'journey-route.json'), encoding='utf-8'))
stations = data['stations']
outb = [s for s in stations if s['segment'] == 'outbound']
ret = [s for s in stations if s['segment'] == 'return']

PAPER = '#f3ead3'; INK = '#2b2118'; RED = '#b03a2e'; GOLD = '#9a7b2d'
TEAL = '#2e6f6a'; SAND = '#e6d3a3'; MTN = '#b8a888'

def draw_map():
    fig = plt.figure(figsize=(24, 14), dpi=100)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.02, 0.04, 0.70, 0.88]); ax.set_facecolor('#efe3c2')
    ax.set_xlim(-4, 104); ax.set_ylim(24, 82); ax.axis('off')
    # 示意地形：北部山带、西部沙漠、河流
    rng = np.random.default_rng(7)
    for x in np.linspace(-2, 102, 46):
        y = 74 + rng.uniform(-1.5, 1.5); h = rng.uniform(2.5, 5)
        ax.add_patch(Polygon([[x-1.6, y], [x, y+h], [x+1.6, y]], closed=True,
                             facecolor=MTN, edgecolor='none', alpha=0.55))
    ax.text(50, 80.5, '祁连山—天山一线（示意）', ha='center', fontsize=13, color='#7a6a4d')
    desert = Polygon([[-4,24],[38,24],[34,40],[20,46],[2,44],[-4,38]], closed=True,
                     facecolor=SAND, edgecolor='none', alpha=0.8)
    ax.add_patch(desert)
    ax.text(14, 29, '大漠·戈壁（示意）', fontsize=13, color='#8a6d2f', rotation=6)
    for (xs, ys, lab) in [([100,92,86,80],[66,60,64,58],'黄河意象'),
                          ([52,46,44,40],[66,58,50,42],'大河意象'),
                          ([18,12,8,3],[62,56,50,44],'西域河川意象')]:
        t = np.linspace(0, 1, 100)
        x = np.interp(t, np.linspace(0,1,len(xs)), xs); y = np.interp(t, np.linspace(0,1,len(ys)), ys)
        ax.plot(x, y + np.sin(t*9)*0.7, color='#7fa8b8', lw=3, alpha=0.65, solid_capstyle='round')
        ax.text(xs[0], ys[0]+1.6, lab, fontsize=11, color='#4d7282')
    ax.text(97, 72, '东土大唐', fontsize=15, color=INK, ha='center', weight='bold')
    ax.text(4, 70, '西天', fontsize=15, color=INK, ha='center', weight='bold')
    # 历史走廊参照（小字）
    for name, x, y in [('凉州·武威', 84, 69), ('玉门关', 62, 69), ('敦煌', 56, 63)]:
        ax.plot(x, y, marker='s', ms=5, color='#8a7a5a')
        ax.text(x, y+1.3, name+'（参照）', fontsize=10.5, ha='center', color='#8a7a5a')
    # 路线
    xs = [s['schematic']['x'] for s in outb]
    _raw = np.array([s['schematic']['y'] for s in outb], dtype=float)
    _k = np.array([0.25,0.5,0.25]); _sm = np.convolve(np.pad(_raw,1,mode='edge'),_k,mode='valid')
    ys = list(52 + (_sm-52)*0.55 + np.linspace(6,-9,len(outb)))
    ax.plot(xs, ys, color=RED, lw=2.6, alpha=0.85, zorder=3)
    # 回程虚线（灵山 -> 通天河落水 -> 长安）
    rx = [outb[-1]['schematic']['x']] + [s['schematic']['x'] for s in ret]
    ry = [ys[-1]] + [s['schematic']['y'] for s in ret]
    ax.plot(rx, ry, color=TEAL, lw=2.2, ls=(0,(5,3)), alpha=0.9, zorder=3)
    ax.annotate('', xy=(94, 45.5), xytext=(88, 42.5),
                arrowprops=dict(arrowstyle='->', color=TEAL, lw=2))
    ax.text(66, 34.5, '回程（第99-100回，腾云归东土）', fontsize=12.5, color=TEAL, ha='center')
    key = {'长安（大唐）','两界山（五行山）','流沙河','火焰山·翠云山','通天河·陈家庄',
           '狮驼岭·狮驼国','天竺国','灵山·雷音寺（凌云渡）','五庄观（万寿山）','西梁女国·子母河'}
    _ymap = {s['order']: y for s, y in zip(outb, ys)}
    for s in stations:
        x = s['schematic']['x']; y = _ymap.get(s['order'], s['schematic']['y'])
        real = s['coord_type'] == 'real_approx'
        ax.scatter([x], [y], s=210 if s['name'] in key else 150,
                   marker='D' if real else 'o',
                   color=GOLD if real else RED, edgecolors='white', linewidths=1.2, zorder=5)
        ax.text(x, y, str(s['order']), fontsize=8.5, color='white', ha='center', va='center',
                weight='bold', zorder=6)
        if s['name'] in key:
            short = s['name'].split('（')[0].split('·')[0]
            dy = 3.4 if s['order'] % 2 else -4.2
            if s['name'].startswith('天竺'): dy = 4.6
            if s['name'].startswith('灵山'): dy = -5.2
            ax.text(x, y+dy, f"{short}\n{s['chapters']['label']}", fontsize=11.5, ha='center',
                    color=INK, weight='bold',
                    bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#d8c9a3', alpha=0.88), zorder=7)
    fig.text(0.02, 0.965, '西游记 · 取经路线地图（示意）', fontsize=27, weight='bold', color=INK)
    fig.text(0.02, 0.932, '42 站 · 第12–100回 · 菱形=真实地名大致对应，圆点=虚构/半虚构示意位置 · 底图为西行走廊示意，非精确地图',
             fontsize=13.5, color='#6a5a44')
    # 右侧编号图例
    lx = fig.add_axes([0.725, 0.04, 0.265, 0.88]); lx.axis('off'); lx.set_xlim(0,10); lx.set_ylim(0,100)
    lx.text(0, 99, '站点编号（站名 · 回目）', fontsize=15, weight='bold', color=INK, va='top')
    half = (len(stations)+1)//2
    for col, group in enumerate([stations[:half], stations[half:]]):
        for i, s in enumerate(group):
            y = 95.5 - i*4.35
            lx.text(col*5.05, y, f"{s['order']}. {s['name']}", fontsize=10.3, color=INK, va='top')
            lx.text(col*5.05, y-1.9, f"    {s['chapters']['label']}", fontsize=9.3, color='#7a6a58', va='top')
    fig.savefig(os.path.join(OUT, 'xiyouji-journey-map.png'), facecolor=PAPER, bbox_inches='tight')
    plt.close(fig)

def draw_timeline():
    fig, ax = plt.subplots(figsize=(24, 9), dpi=100)
    fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
    rows = 6
    for s in stations:
        a, b = s['chapters']['start'], s['chapters']['end']
        row = (s['order']-1) % rows
        color = TEAL if s['segment'] == 'return' else (GOLD if s['coord_type']=='real_approx' else RED)
        ax.barh(row, max(b-a+1, 1.2), left=a-0.5, height=0.5, color=color, alpha=0.88,
                edgecolor='white')
        ax.text((a+b)/2, row, str(s['order']), fontsize=9.5, ha='center', va='center', color='white', weight='bold')
    for ch, lab in [(13,'出发'),(22,'团队齐备'),(27,'三打白骨精'),(49,'通天河'),(61,'火焰山灭'),
                    (77,'狮驼岭险'),(98,'取真经'),(100,'五圣成真')]:
        ax.axvline(ch, color='#b8a888', lw=1, ls='--', alpha=0.8)
        ax.text(ch, rows-0.15+(0.45 if ch in (27,61,100) else 0), lab, fontsize=11, ha='center', color='#6a5a44')
    ax.set_xlim(8, 102); ax.set_ylim(-0.8, rows+0.4)
    ax.set_xlabel('回目（第1–100回；路线站点覆盖第12–100回）', fontsize=13)
    ax.set_yticks([])
    ax.set_xticks(range(10, 101, 10))
    for sp in ['top','right','left']:
        ax.spines[sp].set_visible(False)
    ax.set_title('取经路线 · 回目进度（条内编号对应地图站点）', fontsize=22, weight='bold', color=INK, loc='left')
    fig.text(0.01, 0.02, '红=虚构/半虚构站点 · 金=真实地名大致对应 · 青=回程 · 站点区间按逐回解读回目范围',
             fontsize=12, color='#6a5a44')
    fig.savefig(os.path.join(OUT, 'xiyouji-journey-timeline.png'), facecolor=PAPER, bbox_inches='tight')
    plt.close(fig)

if __name__ == '__main__':
    draw_map(); draw_timeline(); print('done')
