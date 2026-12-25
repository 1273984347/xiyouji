#!/usr/bin/env python3
"""Draw overview + core PNGs from character-graph.json (matplotlib only)."""
import json, math, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTDIR = ROOT / "figures"
for f in font_manager.findSystemFonts():
    if "NotoSansCJK" in f or "NotoSerifCJK" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

g = json.loads((ROOT / "stats" / "character-graph.json").read_text(encoding="utf-8"))
nodes = {n["id"]: n for n in g["nodes"]}
COLORS = {"character": "#b03a2e", "artifact": "#9a7b2d", "group": "#40619e",
          "system": "#5a7d5a", "place": "#7d5a8c", "topic": "#888888"}
LABELS = {"character": "人物", "artifact": "器物", "group": "群体",
          "system": "体系", "place": "地点", "topic": "专题"}

def layout(ids, edges, seed=42, iters=600):
    rng = np.random.default_rng(seed)
    idx = {v: i for i, v in enumerate(ids)}
    pos = rng.normal(0, 1, (len(ids), 2))
    # seed core nodes near centre by degree
    deg = np.array([nodes[v]["degree"] for v in ids], float)
    pos *= (1.6 - 0.9 * deg / max(deg.max(), 1))[:, None]
    E = [(idx[e["source"]], idx[e["target"]],
          3.0 if e["layer"] == "explicit" else min(e["weight"], 12) * 0.35)
         for e in edges if e["source"] in idx and e["target"] in idx]
    n = len(ids)
    for it in range(iters):
        temp = 0.12 * (1 - it / iters) + 0.005
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.sqrt((delta ** 2).sum(-1)) + 1e-6
        np.fill_diagonal(dist, 1e9)
        rep = (delta / dist[:, :, None] ** 2 * 0.45).sum(1)
        force = rep.copy()
        for a, b, w in E:
            d = pos[b] - pos[a]
            dl = math.hypot(*d) + 1e-6
            f = d / dl * (dl - 0.30) * 0.05 * min(w, 3)
            force[a] += f; force[b] -= f
        force -= pos * 0.012
        step = np.clip(force, -temp, temp)
        pos += step
    connected = {ids[a] for a, b, w in E} | {ids[b] for a, b, w in E}
    core = [v for v in ids if v in connected]
    if core:
        cpos = np.array([pos[idx[v]] for v in core])
        pos -= cpos.mean(0)
        scale = np.abs(cpos - cpos.mean(0)).max() or 1
        pos = pos / scale * 0.88
    out = {v: pos[idx[v]] for v in ids}
    iso = [v for v in ids if v not in connected]
    for i, v in enumerate(iso):
        ang = 2 * math.pi * i / max(len(iso), 1)
        out[v] = np.array([1.02 * math.cos(ang), 1.02 * math.sin(ang)])
    return out

def draw(ids, edges, path, title, subtitle, label_min_degree=0,
         edge_labels=False, figsize=(16, 12), dpi=170, layout_edges=None):
    pos = layout(ids, layout_edges or edges)
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor("#f6f0e1"); ax.set_facecolor("#f6f0e1")
    for e in edges:
        if e["source"] not in pos or e["target"] not in pos:
            continue
        a, b = pos[e["source"]], pos[e["target"]]
        if e["layer"] == "explicit":
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#b03a2e", alpha=0.55,
                    lw=1.1 + min(e["weight"], 6) * 0.25, zorder=1)
            if edge_labels:
                mx, my = (a + b) / 2
                ax.text(mx, my, e["relation"], fontsize=8.5, color="#7a2a20",
                        ha="center", va="center", zorder=4,
                        bbox=dict(boxstyle="round,pad=0.15", fc="#f6f0e1",
                                  ec="none", alpha=0.85))
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#8a7a63", alpha=0.16,
                    lw=0.5 + min(e["weight"], 15) * 0.07, zorder=0)
    for v in ids:
        n = nodes[v]
        size = 90 + n["degree"] * 16
        ax.scatter([pos[v][0]], [pos[v][1]], s=size, c=COLORS[n["type"]],
                   edgecolors="#fffaf0", linewidths=1.2, zorder=3)
        if n["degree"] >= label_min_degree:
            fs = 13 if n["degree"] >= 30 else 10.5
            ax.text(pos[v][0], pos[v][1] + 0.035, n["name"], fontsize=fs,
                    ha="center", va="bottom", zorder=5, color="#2b2118",
                    fontweight="bold" if n["degree"] >= 30 else "normal")
    fig.suptitle(title, fontsize=24, fontweight="bold", color="#2b2118", y=0.975)
    fig.text(0.5, 0.93, subtitle, ha="center", fontsize=12.5, color="#7a6a58")
    handles = [plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
                          markersize=11, label=LABELS[t])
               for t, c in COLORS.items()]
    handles += [plt.Line2D([0], [0], color="#b03a2e", lw=2, label="显式关系（有证据）"),
                plt.Line2D([0], [0], color="#8a7a63", lw=1.5, alpha=0.5,
                           label="共现（推断信号）")]
    ax.legend(handles=handles, loc="lower left", fontsize=11, framealpha=0.92)
    ax.set_xlim(-1.22, 1.22); ax.set_ylim(-1.18, 1.18); ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, top=0.89, bottom=0.03)
    fig.savefig(path, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(path)

# overview: all nodes, explicit + co-occurrence weight>=3
all_ids = [n["id"] for n in g["nodes"]]
ov_edges = [e for e in g["edges"]
            if e["layer"] == "explicit" or e["weight"] >= 3]
draw(all_ids, ov_edges, OUTDIR / "xiyouji-graph-overview.png",
     "西游记实体关系图谱 · 全图概览",
     f"129 实体 · 显式关系 {g['stats']['explicit_edges']} 条 · 共现边 {g['stats']['cooccurrence_edges']} 条（图中显示权重≥3）· 节点大小=连接度 · 仅标注核心节点",
     label_min_degree=39, layout_edges=g['edges'])

core_names = ["唐僧", "孙悟空", "猪八戒", "沙僧", "白龙马", "观音", "如来",
              "玉帝", "太上老君", "菩提祖师", "牛魔王", "铁扇公主", "红孩儿",
              "哪吒", "二郎神", "托塔李天王", "太白金星", "六耳猕猴",
              "白骨精", "赛太岁", "灵感大王", "金角银角", "独角兕大王", "紧箍儿"]
name_to_id = {n["name"]: n["id"] for n in g["nodes"]}
core_ids = [name_to_id[n] for n in core_names]
core_set = set(core_ids)
core_edges = [e for e in g["edges"]
              if e["source"] in core_set and e["target"] in core_set
              and (e["layer"] == "explicit" or e["weight"] >= 8)]
draw(core_ids, core_edges, OUTDIR / "xiyouji-graph-core.png",
     "取经团队及强关系邻居 · 核心子图",
     "红线=显式关系（标注类型） · 灰线=强共现（权重≥8）",
     label_min_degree=0, edge_labels=True, figsize=(15, 11.5))

# --- overview v2: community-sector layout (overwrites overview PNG) ---
def draw_overview():
    comms = g["stats"]["communities"]
    big = [c for c in comms if c["size"] >= 2]
    singles = [c["members"][0] for c in comms if c["size"] == 1]
    pos = {}
    # big communities in sectors, centre distance by size
    for i, c in enumerate(big):
        ang = 2 * math.pi * i / len(big) + 0.4
        R = 0.52 if c["size"] >= 6 else 0.78
        cx, cy = R * math.cos(ang), R * math.sin(ang)
        mem = c["members"]
        for j, v in enumerate(mem):
            if j == 0:
                pos[v] = np.array([cx, cy])
            else:
                r = 0.10 + 0.055 * math.sqrt(j)
                a = j * 2.39996
                pos[v] = np.array([cx + r * math.cos(a), cy + r * math.sin(a)])
    for i, v in enumerate(singles):
        ang = 2 * math.pi * i / max(len(singles), 1)
        pos[v] = np.array([1.08 * math.cos(ang), 1.08 * math.sin(ang)])
    fig, ax = plt.subplots(figsize=(16, 12), dpi=170)
    fig.patch.set_facecolor("#f6f0e1"); ax.set_facecolor("#f6f0e1")
    for e in ov_edges:
        a, b = pos[e["source"]], pos[e["target"]]
        if e["layer"] == "explicit":
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#b03a2e", alpha=0.4,
                    lw=0.9, zorder=1)
        else:
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#8a7a63", alpha=0.13,
                    lw=0.6, zorder=0)
    for v, p in pos.items():
        n = nodes[v]
        ax.scatter([p[0]], [p[1]], s=70 + n["degree"] * 13,
                   c=COLORS[n["type"]], edgecolors="#fffaf0",
                   linewidths=1.1, zorder=3)
        if n["degree"] >= 34:
            ax.text(p[0], p[1] + 0.032, n["name"], fontsize=12,
                    ha="center", va="bottom", zorder=5, color="#2b2118",
                    fontweight="bold")
    fig.suptitle("西游记实体关系图谱 · 全图概览", fontsize=24,
                 fontweight="bold", color="#2b2118", y=0.975)
    fig.text(0.5, 0.93,
             f"129 实体 · 显式关系 {g['stats']['explicit_edges']} 条 · 共现边 {g['stats']['cooccurrence_edges']} 条（图中显示权重≥3）· 按社群分区布局 · 外圈为孤立/弱连接实体",
             ha="center", fontsize=12.5, color="#7a6a58")
    handles = [plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
                          markersize=11, label=LABELS[t])
               for t, c in COLORS.items()]
    handles += [plt.Line2D([0], [0], color="#b03a2e", lw=2, label="显式关系（有证据）"),
                plt.Line2D([0], [0], color="#8a7a63", lw=1.5, alpha=0.5,
                           label="共现（推断信号）")]
    ax.legend(handles=handles, loc="lower left", fontsize=11, framealpha=0.92)
    ax.set_xlim(-1.25, 1.25); ax.set_ylim(-1.2, 1.2); ax.axis("off")
    fig.subplots_adjust(left=0.03, right=0.97, top=0.89, bottom=0.03)
    fig.savefig(OUTDIR / "xiyouji-graph-overview.png",
                facecolor=fig.get_facecolor())
    print("overview v2 done")

draw_overview()
