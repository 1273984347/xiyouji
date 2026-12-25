#!/usr/bin/env python3
"""Build xiyouji character/entity graph from normalized content package.

Layers:
- explicit: dataset relation links, artifact related_entities, and
  high-precision textual relation patterns with evidence sentences.
- cooccurrence: same-chapter / same-document character co-occurrence
  (inferred signal only, never presented as a real relation).
Outputs character-graph.json next to the content package.
"""
import collections, itertools, json, math, pathlib, random, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "stats" / "character-graph.json"

MANUAL_ALIASES = {
    "八戒": "猪八戒", "悟净": "沙僧", "三藏": "唐僧", "唐玄奘": "唐僧",
    "观世音": "观音", "观世音菩萨": "观音", "佛祖": "如来",
    "青牛": "独角兕大王", "大鹏": "大鹏金翅雕", "金翅大鹏雕": "大鹏金翅雕",
    "托塔天王": "托塔李天王", "李天王": "托塔李天王",
    "太宗": "太宗李世民", "李世民": "太宗李世民",
    "白龙": "白龙马", "龙马": "白龙马",
    "黄袍": "奎木狼", "百花": "百花羞",
    "圣婴": "红孩儿", "黄眉": "黄眉老佛", "黄眉怪": "黄眉老佛",
    "镇元子": "镇元大仙", "地仙之祖": "镇元大仙",
    "灵吉": "灵吉菩萨", "文殊": "文殊与普贤", "普贤": "文殊与普贤",
    "灵感": "灵感大王", "赛太岁": "赛太岁",
}

REL_NORM = [
    (r"师徒|师父|师傅|徒弟|拜师|收徒", "师徒"),
    (r"师兄|师弟|师兄弟", "师兄弟"),
    (r"夫妻|妻子|丈夫|夫人|驸马|嫁|娶", "夫妻"),
    (r"父子|母子|父女|母女|父亲|母亲|女儿|儿子|亲属|兄妹|姐弟", "亲属"),
    (r"结拜|义兄|义弟|盟友|结盟", "盟友/结拜"),
    (r"主仆|主人|仆人|侍从|丫鬟|侍女", "主仆"),
    (r"君臣|部下|手下|统领|上司|下属|奉旨|听调", "君臣/上下级"),
    (r"坐骑", "坐骑"),
    (r"化身|转世|前世|身份", "化身/身份面"),
    (r"法宝|兵器|归属|持有|主人", "法宝归属"),
    (r"敌对|仇敌|交战|大战|打败|降伏|收服|擒拿|对战", "敌对/降伏"),
    (r"同门", "同门"),
    (r"朝会|同僚", "同僚"),
    (r"prey|捕食", "捕食"),
    (r"compete|竞争|宿敌|击杀|反叛", "敌对/降伏"),
    (r"symbiosis|共生", "共生"),
    (r"统属|从属|调兵|降旨|册封|指派|招安|庇护", "君臣/上下级"),
    (r"血缘|兄弟", "亲属"),
    (r"联盟", "盟友/结拜"),
    (r"骑乘", "坐骑"),
    (r"授经", "师徒"),
    (r"权威|冲突|合作|coop|vs|互动|并行|跨界|领导|主战|持戒", "团队互动"),
]

def norm_rel(raw):
    raw = str(raw or "")
    for pat, name in REL_NORM:
        if re.search(pat, raw):
            return name
    return raw.strip() or "相关"

def load_json(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))

def main():
    entities = load_json(CONTENT / "entities.json")["entities"]
    index = load_json(CONTENT / "index.json")["entries"]
    by_id = {e["entity_id"]: e for e in entities}
    name_to_id = {}
    for e in entities:
        for n in [e["name"]] + e.get("aliases", []):
            name_to_id.setdefault(n, e["entity_id"])
    for alias, name in MANUAL_ALIASES.items():
        if name in name_to_id:
            name_to_id.setdefault(alias, name_to_id[name])
    # longest names first for mention scanning
    names_sorted = sorted(name_to_id, key=len, reverse=True)

    def resolve(name):
        if not name:
            return None
        name = str(name).strip()
        if name in by_id:
            return name
        if name in name_to_id:
            return name_to_id[name]
        # strip common suffixes from frontmatter mentions
        for suf in ("外传", "深化专题", "专题", "分析"):
            if name.endswith(suf) and name[: -len(suf)] in name_to_id:
                return name_to_id[name[: -len(suf)]]
        return None

    # ---------- nodes ----------
    chapter_appear = collections.defaultdict(set)
    doc_mentions = collections.Counter()
    for doc in index:
        ids = {resolve(c) for c in doc.get("characters", [])}
        ids.discard(None)
        for i in ids:
            doc_mentions[i] += 1
            if doc["type"] == "chapter" and doc.get("chapter_no"):
                chapter_appear[i].add(doc["chapter_no"])
    nodes = []
    for e in entities:
        nodes.append({
            "id": e["entity_id"], "name": e["name"], "type": e["entity_type"],
            "aliases": e.get("aliases", []),
            "entry_count": len(e.get("entries", [])),
            "primary_entry": e.get("primary_entry", []),
            "chapter_appearances": sorted(chapter_appear.get(e["entity_id"], [])),
            "chapter_count": len(chapter_appear.get(e["entity_id"], [])),
            "doc_mentions": doc_mentions.get(e["entity_id"], 0),
        })

    explicit = {}   # (a,b,relation) -> edge dict (a<b for undirected storage, direction kept in fields)
    signal_stats = collections.Counter()

    def add_explicit(a, b, relation, source, evidence, confidence, chapters=None, directed=False):
        if not a or not b or a == b:
            return
        key = (a, b, relation) if directed else (*sorted([a, b]), relation)
        e = explicit.get(key)
        if e is None:
            e = {"source": key[0], "target": key[1], "relation": relation,
                 "layer": "explicit", "directed": directed,
                 "confidence": confidence, "weight": 0, "evidence": [], "chapters": []}
            explicit[key] = e
        e["weight"] += 1
        e["confidence"] = max(e["confidence"], confidence)
        if chapters:
            e["chapters"] = sorted(set(e["chapters"]) | set(chapters))
        if evidence and len(e["evidence"]) < 3:
            ev = {"source": source, "text": evidence[:240]}
            if ev not in e["evidence"]:
                e["evidence"].append(ev)
        signal_stats[source.split(":")[0]] += 1

    # ---------- signal 1: core relationship dataset ----------
    ds = CONTENT / "dataset"
    core = load_json(ds / "character-relationship-3d.json")
    idmap = {n["id"]: resolve(n["name"]) for n in core["nodes"]}
    for link in core["links"]:
        add_explicit(idmap.get(link["source"]), idmap.get(link["target"]),
                     norm_rel(link.get("relation") or link.get("type")),
                     "dataset:character-relationship-3d",
                     link.get("summary") or link.get("rationale") or "",
                     0.95, chapters=link.get("chapters"))

    # ---------- signal 2: other network datasets (both endpoints must resolve) ----------
    generic_files = ["heaven-power-network.json", "monster-ecology-network.json",
                     "monster-hierarchy-network.json", "monster-female-network.json",
                     "monster-victims-network.json", "pilgrim-team-dynamic-network.json",
                     "underworld-power-network.json", "theological-intervention-network.json"]
    for fname in generic_files:
        p = ds / fname
        if not p.exists():
            continue
        d = load_json(p)
        net = d.get("network") or {}
        node_names = {}
        for n in net.get("nodes", []):
            if isinstance(n, dict):
                node_names[n.get("id")] = n.get("name") or n.get("id")
        for link in net.get("links", []):
            if not isinstance(link, dict):
                continue
            a = resolve(node_names.get(link.get("source"), link.get("source")))
            b = resolve(node_names.get(link.get("target"), link.get("target")))
            if a and b:
                rel = norm_rel(link.get("type") or link.get("label") or "相关")
                add_explicit(a, b, rel, f"dataset:{fname}",
                             f"{by_id[a]['name']} 与 {by_id[b]['name']}：{link.get('type') or link.get('label') or rel}",
                             0.8)

    # ---------- signal 3: artifact related_entities ----------
    for e in entities:
        for other in e.get("related_entities", []):
            rel = "法宝归属" if e["entity_type"] == "artifact" else "相关"
            add_explicit(e["entity_id"], other, rel, "entities:related_entities",
                         f"{e['name']} 与 {by_id[other]['name']} 在实体层互链", 0.9)

    # ---------- signal 4: high-precision textual patterns ----------
    # Build name alternation (only names >=2 chars, skip generic short ones)
    usable = [n for n in names_sorted if len(n) >= 2 and n not in ("规矩", "泥鳅")]
    name_alt = "|".join(re.escape(n) for n in usable)
    REL_WORDS = {
        "妻子": "夫妻", "丈夫": "夫妻", "夫人": "夫妻", "驸马": "夫妻",
        "父亲": "亲属", "母亲": "亲属", "女儿": "亲属", "儿子": "亲属",
        "师父": "师徒", "师傅": "师徒", "徒弟": "师徒",
        "师兄": "师兄弟", "师弟": "师兄弟",
        "坐骑": "坐骑", "主人": "主仆", "部下": "君臣/上下级", "手下": "君臣/上下级",
    }
    rel_alt = "|".join(REL_WORDS)
    patterns = [
        # A是B的妻子/师父...
        (re.compile(rf"(?P<a>{name_alt})(?:是|乃|为)(?P<b>{name_alt})的(?P<r>{rel_alt})"), "a_is_b_rel"),
        # A的妻子是B / A的师父B
        (re.compile(rf"(?P<a>{name_alt})的(?P<r>{rel_alt})(?:是|为)(?P<b>{name_alt})"), "a_rel_is_b"),
        # A与B是夫妻/师徒/结拜兄弟
        (re.compile(rf"(?P<a>{name_alt})(?:与|和)(?P<b>{name_alt})(?:是|为)(?P<r>夫妻|师徒|师兄弟|结拜兄弟|同门)"), "pair_rel"),
        # A拜B为师 / B收A为徒
        (re.compile(rf"(?P<a>{name_alt})拜(?P<b>{name_alt})为师"), "shitu"),
        (re.compile(rf"(?P<b>{name_alt})收(?P<a>{name_alt})为徒"), "shitu"),
        # A嫁给B / A娶了B
        (re.compile(rf"(?P<a>{name_alt})(?:嫁给|嫁与)(?P<b>{name_alt})"), "fuqi"),
        (re.compile(rf"(?<!要)(?<!想)(?P<a>{name_alt})娶了(?P<b>{name_alt})"), "fuqi"),
    ]
    text_docs = 0
    for doc in index:
        if doc["type"] not in ("character", "chapter", "deep_reading", "topic"):
            continue
        p = CONTENT / doc["path"]
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        # strip frontmatter
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) == 3:
                text = parts[2]
        text_docs += 1
        for pat, kind in patterns:
            for m in pat.finditer(text):
                a, b = resolve(m.group("a")), resolve(m.group("b"))
                if not a or not b or a == b:
                    continue
                if kind == "shitu":
                    rel = "师徒"
                elif kind == "fuqi":
                    rel = "夫妻"
                elif kind == "pair_rel":
                    rel = {"结拜兄弟": "盟友/结拜"}.get(m.group("r"), m.group("r"))
                else:
                    rel = REL_WORDS[m.group("r")]
                    if rel == "主仆" and "artifact" in (by_id[a]["entity_type"], by_id[b]["entity_type"]):
                        rel = "法宝归属"
                s = max(0, m.start() - 30)
                snippet = re.sub(r"\s+", " ", text[s:m.end() + 30]).strip()
                add_explicit(a, b, rel, f"text:{doc['id']}", snippet, 0.85)

        # pronoun patterns in character entries: 她的丈夫是X / 他的父亲是X
        main_id = doc.get("entity_id")
        if main_id in by_id:
            for m in re.finditer(rf"[她他]的(?P<r>{rel_alt})(?:是|为)(?P<b>{name_alt})", text):
                b = resolve(m.group("b"))
                if b and b != main_id:
                    s0 = max(0, m.start() - 30)
                    add_explicit(main_id, b, REL_WORDS[m.group("r")],
                                 f"text:{doc['id']}",
                                 re.sub(r"\s+", " ", text[s0:m.end() + 30]).strip(), 0.8)
    # ---------- co-occurrence layer ----------
    co = {}
    def add_co(ids, doc, layer_key):
        for a, b in itertools.combinations(sorted(ids), 2):
            key = (a, b)
            e = co.setdefault(key, {"source": a, "target": b, "relation": "共现",
                                    "layer": "cooccurrence", "directed": False,
                                    "confidence": None, "weight": 0,
                                    "chapter_weight": 0, "doc_weight": 0,
                                    "evidence": [], "chapters": []})
            e[layer_key] += 1
            e["weight"] += 1
            if doc["type"] == "chapter" and doc.get("chapter_no"):
                if doc["chapter_no"] not in e["chapters"]:
                    e["chapters"].append(doc["chapter_no"])
            if len(e["evidence"]) < 3:
                e["evidence"].append({"source": f"cooccurrence:{doc['id']}",
                                      "text": doc["title"][:80]})
    for doc in index:
        ids = {resolve(c) for c in doc.get("characters", [])}
        ids |= {resolve(c) for c in doc.get("places", [])}
        if doc.get("entity_id") in by_id:
            ids.add(doc["entity_id"])
        ids.discard(None)
        if len(ids) < 2:
            continue
        if doc["type"] == "chapter":
            add_co(ids, doc, "chapter_weight")
        elif doc["type"] in ("character", "topic", "deep_reading", "essay"):
            add_co(ids, doc, "doc_weight")
    for e in co.values():
        e["chapters"] = sorted(e["chapters"])

    edges = list(explicit.values()) + list(co.values())

    # ---------- analysis on combined weighted graph ----------
    adj = collections.defaultdict(dict)
    for e in edges:
        w = 3.0 if e["layer"] == "explicit" else min(e["weight"], 10) * 0.5
        a, b = e["source"], e["target"]
        adj[a][b] = adj[a].get(b, 0) + w
        adj[b][a] = adj[b].get(a, 0) + w
    degree = {n["id"]: len(adj.get(n["id"], {})) for n in nodes}
    wdegree = {n["id"]: round(sum(adj.get(n["id"], {}).values()), 2) for n in nodes}

    # Brandes betweenness (unweighted, explicit + co-occurrence weight>=2)
    badj = collections.defaultdict(set)
    for e in edges:
        if e["layer"] == "explicit" or e["weight"] >= 2:
            badj[e["source"]].add(e["target"]); badj[e["target"]].add(e["source"])
    betw = collections.Counter()
    for s in badj:
        stack, pred = [], {v: [] for v in badj}
        sigma = dict.fromkeys(badj, 0); sigma[s] = 1
        dist = dict.fromkeys(badj, -1); dist[s] = 0
        q = collections.deque([s])
        while q:
            v = q.popleft(); stack.append(v)
            for w in badj[v]:
                if dist[w] < 0:
                    q.append(w); dist[w] = dist[v] + 1
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]; pred[w].append(v)
        delta = dict.fromkeys(badj, 0.0)
        while stack:
            w = stack.pop()
            for v in pred[w]:
                delta[v] += sigma[v] / sigma[w] * (1 + delta[w])
            if w != s:
                betw[w] += delta[w]
    for n in nodes:
        n["degree"] = degree[n["id"]]
        n["weighted_degree"] = wdegree[n["id"]]
        n["betweenness"] = round(betw.get(n["id"], 0) / 2, 2)

    # greedy modularity communities on explicit + strong co-occurrence (weight>=4)
    cadj = collections.defaultdict(dict)
    for e in edges:
        if e["layer"] == "explicit":
            w = 3.0
        elif e["weight"] >= 4:
            w = min(e["weight"], 12) * 0.4
        else:
            continue
        a, b = e["source"], e["target"]
        cadj[a][b] = cadj[a].get(b, 0) + w
        cadj[b][a] = cadj[b].get(a, 0) + w
    m2 = sum(sum(v.values()) for v in cadj.values())
    comm_of = {n["id"]: n["id"] for n in nodes}
    members = {n["id"]: {n["id"]} for n in nodes}
    def comm_weight(c):
        return sum(sum(cadj[v].values()) for v in members[c])
    improved = True
    while improved:
        improved = False
        for v in sorted(cadj, key=lambda x: -sum(cadj[x].values())):
            cur = comm_of[v]
            kv = sum(cadj[v].values())
            best_gain, best_c = 0.0, cur
            cand = collections.Counter()
            for nb, w in cadj[v].items():
                cand[comm_of[nb]] += w
            for c, kin in cand.items():
                if c == cur:
                    continue
                gain = kin - comm_weight(c) * kv / m2 if m2 else 0
                # compare against staying: subtract current-community attraction
                gain -= cand.get(cur, 0) - (comm_weight(cur) - kv) * kv / m2 if m2 else 0
                if gain > best_gain + 1e-9:
                    best_gain, best_c = gain, c
            if best_c != cur:
                members[cur].discard(v); members[best_c].add(v)
                comm_of[v] = best_c; improved = True
    comm = collections.defaultdict(list)
    for v, l in comm_of.items():
        comm[l].append(v)
    communities = []
    for i, (l, mem) in enumerate(sorted(comm.items(), key=lambda kv: -len(kv[1]))):
        members_sorted = sorted(mem, key=lambda v: -wdegree[v])
        communities.append({"community_id": i, "size": len(mem),
                            "members": members_sorted,
                            "top_members": [by_id[m]["name"] for m in members_sorted[:8]]})
        for mm in mem:
            next(n for n in nodes if n["id"] == mm)["community"] = i

    rel_dist = collections.Counter(e["relation"] for e in explicit.values())
    stats = {
        "nodes": len(nodes),
        "node_types": dict(collections.Counter(n["type"] for n in nodes)),
        "explicit_edges": len(explicit),
        "cooccurrence_edges": len(co),
        "explicit_relation_distribution": dict(rel_dist.most_common()),
        "signal_source_hits": dict(signal_stats),
        "text_docs_scanned": text_docs,
        "isolated_nodes": [n["name"] for n in nodes if n["degree"] == 0],
        "weak_nodes_degree_le_2": [n["name"] for n in nodes if 0 < n["degree"] <= 2],
        "top_degree": [(by_id[k]["name"], v) for k, v in
                       sorted(degree.items(), key=lambda kv: -kv[1])[:15]],
        "top_betweenness": [(by_id[k]["name"], round(v / 2, 1)) for k, v in
                            betw.most_common(15)],
        "communities": communities,
    }
    out = {"name": "xiyouji-character-graph", "version": 1,
           "note": "explicit=有证据关系; cooccurrence=共现推断信号,非真实关系",
           "stats": stats, "nodes": nodes, "edges": edges}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "communities"},
                     ensure_ascii=False, indent=1))
    print("communities:", [(c["size"], c["top_members"]) for c in communities])

if __name__ == "__main__":
    main()
