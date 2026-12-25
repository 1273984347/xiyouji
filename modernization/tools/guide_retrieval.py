#!/usr/bin/env python3
"""xiyouji AI 导读检索原型：本地字符 n-gram BM25 + 实体/图谱扩展 + 抽取式回答包。
不调用外部 LLM API。区分原文证据/解读观点/个人创作，无足够证据时拒答。
用法: --build 构建索引 | "问题" 查询 | --json | --eval 评测
"""
import argparse, collections, gzip, json, math, os, pathlib, re, time
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
INDEX_PATH = ROOT / "guide-index.json.gz"
EVAL_PATH = ROOT / "guide-eval.json"
EVAL_SET_PATH = ROOT / "guide-eval-set.json"
HOLDOUT_PATH = ROOT / "guide-eval-holdout.json"

def _disabled(feature):
    return feature in {x.strip() for x in os.environ.get("GUIDE_DISABLE_FEATURES", "").split(",") if x.strip()}


_PUNCT = re.compile(r"[\s，。、；：？！·…—\-「」『』《》〈〉【】()（）\[\]{}<>\"'“”‘’`~!@#$%^&*+=|\\/]+")
_MD = re.compile(r"\[([^\]]+)\]\([^)]*\)|<!--.*?-->|^#{1,6}\s*|^\s*>\s?|\*\*|__|`", re.M | re.S)

def clean_md(text):
    return _MD.sub(lambda m: m.group(1) or "", text).strip()

def norm(text):
    return _PUNCT.sub("", (text or "").lower())

def ngrams(text):
    t = norm(text)
    toks = []
    for n in (2, 3):
        toks += [t[i:i + n] for i in range(len(t) - n + 1)]
    return toks

def query_terms(q):
    t = norm(q)
    for w in ["为什么", "怎么", "什么", "哪里", "哪个", "哪些", "如何", "是否", "是不是", "有没有", "请问", "一下", "的时候", "关系"]:
        t = t.replace(w, " ")
    return [x for x in re.split(r"\s+", t) if len(x) >= 2]

def parse_doc(path):
    raw = path.read_text(encoding="utf-8", errors="ignore")
    fm, body = {}, raw
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end > 0:
            try:
                fm = yaml.safe_load(raw[3:end]) or {}
            except Exception:
                fm = {}
            body = raw[end + 4:]
    return fm, body

def chunk_body(doc_id, body, is_source):
    chunks = []
    if is_source:
        parts = re.split(r"<!--\s*(p\d+)\s*-->", body)
        for i in range(1, len(parts) - 1, 2):
            anchor = parts[i]
            text = re.sub(r"\s+", "", clean_md(parts[i + 1]))
            if len(text) < 8:
                continue
            for j in range(0, len(text), 900):
                chunks.append(("", f"{doc_id}#{anchor}", text[j:j + 900]))
        return chunks
    heading, buf = "", []
    def flush():
        text = re.sub(r"\n{2,}", "\n", clean_md("\n".join(buf))).strip()
        if len(norm(text)) < 20:
            return
        cur = ""
        for para in text.split("\n"):
            if len(cur) + len(para) > 800 and cur:
                chunks.append((heading, None, cur))
                cur = para
            else:
                cur = (cur + "\n" + para) if cur else para
        if len(norm(cur)) >= 20:
            chunks.append((heading, None, cur))
    for line in body.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush()
            buf = []
            if len(m.group(1)) >= 2:
                heading = m.group(2).strip()
            continue
        if any(k in line for k in ['生成来源','生成模型','生成日期','数据指标','轨标：','核验状态：']):
            continue
        buf.append(line)
        if sum(len(x) for x in buf) > 1600:
            flush()
            buf = []
    flush()
    return chunks

def build_index():
    entries = json.loads((CONTENT / "index.json").read_text(encoding="utf-8"))["entries"]
    chunks, stats, skipped = [], collections.Counter(), 0
    for e in entries:
        if e.get("in_search_index") is False:
            skipped += 1
            continue
        path = CONTENT / e["path"]
        if not path.exists():
            continue
        if path.suffix == ".md":
            fm, body = parse_doc(path)
            raw_chunks = chunk_body(e["id"], body, e["type"] == "source")
            source_refs = fm.get("source_refs") or []
        else:
            source_refs = []
            raw_chunks = [("", None, e.get("summary") or e["title"])]
        personal = e.get("variant_type") == "gaiden" or e.get("track") == "个人创作"
        for ci, (heading, anchor, text) in enumerate(raw_chunks):
            meta = " ".join([e["title"]] * 2 + [heading] + ([e["summary"]] if e.get("summary") and ci == 0 else []) + (e.get("characters") or []) + (e.get("places") or []))
            toks = ngrams(meta + " " + text)
            if not toks:
                continue
            chunks.append({
                "chunk_id": f"{e['id']}#{ci}", "doc_id": e["id"], "title": e["title"],
                "type": e["type"], "heading": heading, "anchor": anchor,
                "chapter_no": e.get("chapter_no"), "chapter_refs": e.get("chapter_refs") or [],
                "entity_id": e.get("entity_id"), "variant_type": e.get("variant_type"),
                "is_primary": bool(e.get("is_primary")), "personal_creation": personal,
                "verification_status": e.get("verification_status"),
                "characters": e.get("characters") or [], "places": e.get("places") or [],
                "source_refs": source_refs if ci == 0 else [],
                "text": text[:1200], "tf": dict(collections.Counter(toks)), "len": len(toks),
            })
            stats[e["type"]] += 1
    df = collections.Counter()
    for c in chunks:
        for t in c["tf"]:
            df[t] += 1
    for c in chunks:
        c["tf"] = {t: f for t, f in c["tf"].items() if len(t) == 2 or df[t] >= 3}
        c["len"] = sum(c["tf"].values())
    df = {t: d for t, d in df.items() if len(t) == 2 or d >= 3}
    index = {
        "version": 1, "built_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "chunk_count": len(chunks), "doc_count": len({c["doc_id"] for c in chunks}),
        "skipped_in_search_false": skipped, "chunks_by_type": dict(stats),
        "avg_len": sum(c["len"] for c in chunks) / max(len(chunks), 1),
        "df": dict(df), "chunks": chunks,
    }
    with gzip.open(INDEX_PATH, "wt", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    return index

def load_index(rebuild=False):
    if rebuild or not INDEX_PATH.exists():
        return build_index()
    with gzip.open(INDEX_PATH, "rt", encoding="utf-8") as f:
        return json.load(f)

_CN_NUM = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10, "百": 100}

def parse_chapter(q):
    m = re.search(r"第\s*(\d{1,3})\s*回", q) or re.search(r"\b(\d{1,3})\s*回", q)
    if m:
        n = int(m.group(1))
        return n if 1 <= n <= 100 else None
    m = re.search(r"第([零一二三四五六七八九十百]{1,4})回", q)
    if not m:
        return None
    total, cur = 0, 0
    for ch in m.group(1):
        v = _CN_NUM[ch]
        if v == 100:
            total += (cur or 1) * 100
            cur = 0
        elif v == 10:
            total += (cur or 1) * 10
            cur = 0
        else:
            cur = v
    n = total + cur
    return n if 1 <= n <= 100 else None

def excerpt(text, q, width=300):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= width:
        return text
    terms = [t for t in query_terms(q) if t in text]
    pos = min((text.find(t) for t in terms), default=0)
    start = max(0, pos - 60)
    return ("…" if start else "") + text[start:start + width] + "…"

class Guide:
    def __init__(self, index):
        self.idx = index
        self.chunks = index["chunks"]
        self.df = index["df"]
        self.N = len(self.chunks)
        self.avg_len = index["avg_len"]
        self.entities = json.loads((CONTENT / "entities.json").read_text(encoding="utf-8"))["entities"]
        self.graph = json.loads((ROOT / "character-graph.json").read_text(encoding="utf-8"))
        self.route = json.loads((ROOT / "journey-route.json").read_text(encoding="utf-8"))
        self.alias_map = {}
        for ent in self.entities:
            for name in [ent["name"]] + (ent.get("aliases") or []):
                if len(name) >= 2:
                    self.alias_map.setdefault(name, ent)
        extra = {"悟空": "孙悟空", "行者": "孙悟空", "大圣": "孙悟空", "猴王": "孙悟空",
            "八戒": "猪八戒", "呆子": "猪八戒", "沙和尚": "沙僧", "悟净": "沙僧",
            "三藏": "唐僧", "玄奘": "唐僧", "金蝉子": "唐僧", "菩萨": "观音",
            "罗刹女": "铁扇公主", "黄袍怪": "奎木狼", "多目怪": "百眼魔君",
            "青牛精": "独角兕大王", "九头驸马": "九头虫"}
        by_name = {e["name"]: e for e in self.entities}
        for alias, canon in extra.items():
            if canon in by_name and alias not in self.alias_map:
                self.alias_map[alias] = by_name[canon]
        self.node_name = {n["id"]: n["name"] for n in self.graph["nodes"]}
        self.adj = collections.defaultdict(list)
        for edge in self.graph["edges"]:
            self.adj[edge["source"]].append((edge["target"], edge))
            self.adj[edge["target"]].append((edge["source"], edge))

    def recognize(self, q):
        found, used = [], []
        for name in sorted(self.alias_map, key=len, reverse=True):
            if name in q and not any(name in u or u in name for u in used):
                ent = self.alias_map[name]
                if ent["entity_id"] not in [f["entity_id"] for f in found]:
                    found.append({"matched": name, "entity_id": ent["entity_id"],
                        "name": ent["name"], "entity_type": ent["entity_type"],
                        "aliases": ent.get("aliases") or [],
                        "primary_entry": ent.get("primary_entry")})
                    used.append(name)
        stations = []
        for st in self.route["stations"]:
            names = [st["name"].split("（")[0]] + (st.get("aliases") or [])
            if any(n and len(n) >= 2 and n in q for n in names):
                stations.append(st)
        return found, stations, parse_chapter(q)

    def neighbors(self, entity_ids, limit=8):
        out = []
        for eid in entity_ids:
            edges = sorted(self.adj.get(eid, []), key=lambda x: (x[1]["layer"] != "explicit", -x[1].get("weight", 0)))
            for target, edge in edges[:limit]:
                out.append({"from": self.node_name.get(eid, eid),
                    "to": self.node_name.get(target, target),
                    "relation": edge.get("relation"), "layer": edge["layer"],
                    "weight": edge.get("weight")})
        seen, uniq = set(), []
        for o in out:
            k = (o["from"], o["to"], o["relation"])
            if k not in seen:
                seen.add(k)
                uniq.append(o)
        return uniq

    # ---------- ranking v2 ----------
    MAIN_TEAM = {"孙悟空", "唐僧", "猪八戒", "观音"}
    SYNONYMS = {"赶走": "逐 贬书 逐回 赶回 恨逐", "被赶": "逐 贬书 逐回", "不借": "拒绝 不肯借 三调", "借扇": "芭蕉扇 三调", "吃唐僧肉": "长生不老 长寿", "长生": "长生不老 寿", "被压": "五行山 五百年", "收服": "降伏 收为徒弟", "打死": "打杀 一棒", "变成": "变化 变做", "逃走": "逃 遁走", "偷": "窃 盗", "救": "救出 解救", "成佛": "正果 斗战胜佛 封", "被封": "封 斗战胜佛 正果", "取经": "西天 取经", "关系": "师徒 夫妻 亲属", "多少难": "八十一难 九九八十一难", "变成马": "化马 锯角 退鳞 纵火 明珠", "真实身份": "前世 金蝉子 身世", "父母": "父亲 母亲 之子", "法宝": "宝贝 葫芦 净瓶 幌金绳", "成亲": "成婚 招亲 嫁娶 夫君", "邀请": "请 赴会 名单 请帖", "装进去": "装 吸入 唤名 应声", "下狱": "囚禁 关押 入狱", "强娶": "逼亲 强占 占了 娶亲", "不能喝": "喝了 怀孕 落胎 子母河", "假公主": "假冒公主 玉兔 假合真形", "病了": "忧思 惊恐 三年", "外甥": "舅父 舅舅 外甥", "下凡": "下界 思凡 贬下", "被贬": "贬下凡间 调戏 嫦娥", "背景": "来历 身世 下凡 坐骑", "作用": "护送 救难 点化 安排", "多少年": "五百年 年", "下场": "打死 降伏 收服", "抓唐僧": "捉唐僧 拿唐僧 吃唐僧肉", "杀一万": "杀僧 灭法 愿心 一万", "想嫁": "嫁 招亲 成亲 夫君", "夫君": "夫妻 成亲 嫁", "大闹天宫": "八卦炉 五行山 天宫 捉怪", "下场": "打死 降伏 收服 斗死"}

    def _intent(self, q):
        return {
            "event": any(w in q for w in ["为什么", "怎么", "如何", "发生", "经过", "结果", "下场", "遇到了什么", "怎么办", "被谁", "谁偷", "谁帮"]),
            "person": any(w in q for w in ["是谁", "什么人", "身份", "父母", "关系", "背景", "作用", "原来是", "外甥", "儿子", "女儿", "师父", "徒弟", "夫妻"]),
            "relation": any(w in q for w in ["关系", "父母", "夫妻", "师徒", "外甥", "儿子", "女儿", "是谁的", "谁的"]),
            "lookup_chapter": any(w in q for w in ["第几回", "哪一回", "在第几"]),
            "quantity": any(w in q for w in ["多少", "多久", "几回", "几年", "几难"]),
            "artifact": any(w in q for w in ["法宝", "宝贝", "葫芦", "扇子", "金刚琢", "人种袋", "紧箍咒", "金箍棒"]),
            "theme": any(w in q for w in ["作用", "意义", "象征", "指什么", "为什么重要", "主题"]),
        }

    def search(self, q, topk=60):
        entities, stations, chapter = self.recognize(q)
        intent = self._intent(q)
        weighted = collections.Counter()
        for t in ngrams(q):
            weighted[t] += 1.0
        syn_phrases = []
        for k, v in self.SYNONYMS.items():
            if k in q:
                syn_phrases += v.split()
                for t in ngrams(v):
                    weighted[t] += 0.7
        for ent in entities:
            for name in [ent["name"]] + ent["aliases"]:
                for t in ngrams(name):
                    weighted[t] += 0.8
        neigh = self.neighbors([e["entity_id"] for e in entities], limit=6)
        for nb in neigh:
            if nb["layer"] == "explicit":
                for t in ngrams(nb["to"]):
                    weighted[t] += 0.25
        for st in stations:
            for t in ngrams(st["name"] + st.get("event", "")):
                weighted[t] += 0.4
        ent_names = {e["name"] for e in entities} | {e["matched"] for e in entities}
        specific = [e for e in entities if e["name"] not in self.MAIN_TEAM]
        specific_names = {e["name"] for e in specific} | {e["matched"] for e in specific}
        specific_primary = {pid for e in specific for pid in (e.get("primary_entry") or [])}
        main_primary = {pid for e in entities if e["name"] in self.MAIN_TEAM for pid in (e.get("primary_entry") or [])}
        station_chapters = set()
        for st in stations:
            station_chapters.update(range(st["chapters"]["start"], st["chapters"]["end"] + 1))
        station_starts = {st["chapters"]["start"] for st in stations}
        want_source = any(w in q for w in ["原文", "原著", "出自"])
        gaiden_ok = "外传" in q
        # query content signals for title/coverage features
        content_terms = [t for t in query_terms(q) if len(t) >= 2]
        q_bigrams = {norm(q)[i:i+2] for i in range(len(norm(q)) - 1)}
        event_terms = [t for t in content_terms if not any(t in n or n in t for n in ent_names)]
        k1, b = 1.5, 0.75
        base = []
        for c in self.chunks:
            score, tf = 0.0, c["tf"]
            for t, w in weighted.items():
                f = tf.get(t)
                if not f:
                    continue
                df = self.df.get(t, 0)
                idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
                score += w * idf * f * (k1 + 1) / (f + k1 * (1 - b + b * c["len"] / self.avg_len))
            if score > 0:
                base.append((score, c))
        base.sort(key=lambda x: -x[0])
        scored = []
        for score, c in base[:700]:
            title_n, heading_n, text_n = norm(c["title"]), norm(c["heading"]), norm(c["text"])
            breadth = len(c["chapter_refs"] or [])
            # --- entity / specificity ---
            if not _disabled("specificity"):
                if specific_names & set(c["characters"]):
                    score *= 1.18
                elif ent_names & set(c["characters"]):
                    score *= 1.08
                if any(n in c["title"] for n in specific_names):
                    score *= 1.30
                elif any(n in c["title"] for n in ent_names):
                    score *= 1.08 if (intent["event"] and specific) else 1.18
                if c["doc_id"] in specific_primary:
                    score *= 1.50 if (intent["person"] or intent["relation"] or intent["artifact"]) else 1.22
                if c["doc_id"] in main_primary and intent["event"] and (specific or stations):
                    score *= 0.80
                # broad generic docs (whole-book character/topic) vs focused docs
                if intent["event"] and c["type"] in ("character", "topic", "essay") and breadth > 50:
                    score *= 0.82
                elif intent["event"] and c["type"] in ("character", "topic", "essay") and breadth > 20:
                    score *= 0.93
                if c["is_primary"]:
                    score *= 1.20 if (intent["person"] and not intent["event"]) else 1.08
            else:
                if ent_names & set(c["characters"]):
                    score *= 1.15
                if any(n in c["title"] for n in ent_names):
                    score *= 1.2
                if c["is_primary"]:
                    score *= 1.15
            # --- title / heading hits ---
            if not _disabled("title_heading"):
                if q_bigrams:
                    tb = {title_n[i:i+2] for i in range(len(title_n) - 1)}
                    hb = {heading_n[i:i+2] for i in range(len(heading_n) - 1)}
                    score *= 1 + 0.35 * len(q_bigrams & tb) / len(q_bigrams)
                    score *= 1 + 0.20 * len(q_bigrams & hb) / len(q_bigrams)
                exact = sum(1 for t in content_terms + syn_phrases if len(t) >= 2 and norm(t) in title_n)
                score *= 1 + min(exact, 3) * 0.12
            # --- chunk coverage + entity/event co-occurrence ---
            if not _disabled("coverage"):
                if q_bigrams:
                    cov = len(q_bigrams & set(c["tf"])) / len(q_bigrams)
                    score *= 1 + 0.45 * cov
                has_ent = any(norm(n) in text_n or norm(n) in title_n for n in ent_names) if ent_names else False
                has_event = any(norm(t) in text_n or norm(t) in title_n for t in event_terms + syn_phrases) if (event_terms or syn_phrases) else False
                if has_ent and has_event:
                    score *= 1.18
            # --- chapter / station ---
            if chapter and (c["chapter_no"] == chapter or chapter in c["chapter_refs"]):
                score *= 1.6
            if station_chapters and (c["chapter_no"] in station_chapters or station_chapters & set(c["chapter_refs"])):
                score *= 1.35
            if intent["lookup_chapter"] and c["chapter_no"] in station_starts and c["type"] == "chapter":
                score *= 1.45
            # --- type & verification priors (v2: softened) ---
            if not _disabled("priors"):
                if c["personal_creation"] and not gaiden_ok:
                    score *= 0.72
                vs = c["verification_status"]
                if vs == "verified":
                    score *= 1.06
                elif vs == "verified_with_variants":
                    score *= 1.03
                elif vs == "needs_review":
                    score *= 0.96
                if want_source and c["type"] == "source":
                    score *= 1.3
                if intent["lookup_chapter"] and not want_source:
                    if c["type"] == "chapter":
                        score *= 1.35
                    elif c["type"] == "source":
                        score *= 0.85
                if intent["person"] and c["type"] in ("character", "group", "artifact"):
                    score *= 1.12
                if intent["artifact"] and c["type"] == "artifact":
                    score *= 1.25
                if c["type"] == "chapter":
                    score *= 1.45 if intent["event"] else 1.08
                elif c["type"] == "deep_reading":
                    score *= 1.02 if intent["event"] else 1.10
                elif c["type"] in ("topic", "essay") and intent["event"] and not any(norm(t) in title_n for t in content_terms):
                    score *= 0.85
                if c.get("variant_type") in ("academic", "deep_dive") and intent["event"] and not intent["theme"]:
                    score *= 0.90
            else:
                if c["personal_creation"] and not gaiden_ok:
                    score *= 0.72
                vs = c["verification_status"]
                if vs == "verified":
                    score *= 1.12
                elif vs == "verified_with_variants":
                    score *= 1.06
                elif vs == "needs_review":
                    score *= 0.88
                if want_source and c["type"] == "source":
                    score *= 1.3
                if c["type"] == "chapter":
                    score *= 1.3 if intent["event"] else 1.08
                if c["type"] == "deep_reading":
                    score *= 1.15
            scored.append((score, c))
        scored.sort(key=lambda x: -x[0])
        return scored[:topk], entities, stations, chapter, neigh

    def _coverage(self, q, entities, docs):
        top_text = norm(" ".join(c["title"] + c["text"] for _, cs in docs[:5] for _, c in cs[:2]))
        qnorm = norm(q)
        for w in ["为什么", "怎么", "什么", "哪里", "哪个", "哪些", "如何", "是否", "是不是", "有没有", "请问", "一下", "的时候", "西游记", "的", "了", "是", "在", "有", "谁"]:
            qnorm = qnorm.replace(w, "")
        for e in entities:
            qnorm = qnorm.replace(norm(e["matched"]), "").replace(norm(e["name"]), "")
        qbigrams = [qnorm[i:i+2] for i in range(len(qnorm) - 1)]
        if not qbigrams:
            return 1.0
        # synonym bigrams count as covered alternatives
        syn_bigrams = set()
        for k, v in self.SYNONYMS.items():
            if k in q:
                for phrase in v.split():
                    p = norm(phrase)
                    syn_bigrams.update(p[i:i+2] for i in range(len(p) - 1))
        syn_covered = any(t in top_text for t in syn_bigrams)
        # IDF-weighted: uncovered rare content words hurt more than common ones
        total = covered_w = 0.0
        for t in qbigrams:
            df = self.df.get(t, 0)
            idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5)) if df else 6.0
            total += idf
            if t in top_text:
                covered_w += idf
        cov = covered_w / total if total else 1.0
        if syn_covered:
            cov = min(1.0, cov + 0.25)
        return cov


    # ---------- refusal vetoes (2026-12-25, dev-tuned) ----------
    # 基线误判模式：实体信号捷径绕过覆盖率（问抖音账号 cov=0 仍答）、
    # 词在包内分别出现就凑满覆盖（假前提）。否决层只做「证据不存在则拒」，
    # 不改排序；每条否决都要求在 top 证据里找不到对应证据才触发。
    MODERN_TERMS = ["身份证", "手机", "微信", "抖音", "直播", "带货", "银行卡",
        "密码", "车牌", "高铁", "电子邮箱", "互联网", "汽车", "小区", "二维码",
        "扫码", "外卖", "快递", "飞机票", "火车票"]
    CROSS_WORK_TERMS = ["林黛玉", "贾宝玉", "姜子牙", "武松", "诸葛亮", "白娘子",
        "梁山伯", "祝英台", "红楼梦", "水浒传", "三国演义", "封神演义", "雷峰塔",
        "西门庆", "潘金莲", "刘备", "关羽", "张飞", "曹操"]
    AUTHOR_ATTR_TERMS = ["妻子", "儿子", "女儿", "稿费", "食物", "小区", "手机",
        "每天写", "进士", "见过面", "墓地", "收入", "工资"]
    KINSHIP_TERMS = ["儿子", "女儿", "妻子", "丈夫", "妹妹", "弟弟", "姐姐",
        "哥哥", "母亲", "父亲", "皇后", "王后", "父母"]
    STRONG_ACTIONS = ["杀了", "娶了", "打倒了", "吃掉了", "送给了", "嫁给了",
        "偷走了", "烧了", "砸了"]

    def _refusal_veto(self, q, entities, scored):
        texts = [c["title"] + " " + c["text"] for _, c in scored[:80]]
        joined = "\n".join(texts)
        ent_names = [e["matched"] for e in entities] + [e["name"] for e in entities]
        # 1) 现代事物：问的是现代标识/服务，包内不可能有据
        for t in self.MODERN_TERMS:
            if t in q:
                return f"现代事物「{t}」不在内容包证据范围内"
        # 2) 跨作品人物/作品名（包内实体除外，如哪吒本身在包内）
        for t in self.CROSS_WORK_TERMS:
            if t in q and t not in ent_names:
                return f"跨作品对象「{t}」不在内容包证据范围内"
        # 3) 作者生平细节：包内只有作者归属/版本信息，无生活细节
        if "吴承恩" in q and any(t in q for t in self.AUTHOR_ATTR_TERMS):
            return "作者生平细节不在内容包证据范围内"
        # 4) 亲属关系：问 X 的亲属，证据里须有「X…的亲属」近距离共现
        for kin in self.KINSHIP_TERMS:
            if f"的{kin}" in q or f"{kin}是谁" in q or f"{kin}叫什么" in q:
                # 证据须是名字+所有格/存在式近距离共现（红孩儿有父母），
                # 对话里「你的儿子胡说」之类不算；全索引查（top 证据可能漏检）
                found = False
                for name in set(ent_names):
                    pat = re.escape(name) + r".{0,8}(?:的|有|其)" + kin
                    for c in self.chunks:
                        for mm in re.finditer(pat, c["text"]):
                            if any(x + kin in mm.group(0) for x in ("你的", "他的", "我的")):
                                continue
                            found = True
                            break
                        if found:
                            break
                    if found:
                        break
                if not found:
                    return f"证据中无该人物的「{kin}」记载"
        # 5) 年龄/生日：须有数字+岁或生日记载
        if any(t in q for t in ["多少岁", "今年多大", "生日是哪", "哪天生日"]):
            if not re.search(r"[零一二三四五六七八九十百千\d]+岁", joined) and "生日" not in joined:
                return "证据中无年龄/生日记载"
        # 6) 精确数量：问多少步/斤/针/件/几个，证据须有数字+该单位
        m = re.search(r"多少(步|斤|针|件|根|两)|几个|几点几分|具体时辰", q)
        if m:
            unit = m.group(1) or ("个" if "几个" in q else None)
            if unit is None:
                return "证据中无所问的精确数量记载"
            # 数字+单位须与所问对象共现（别处出现的「几步/几件」不算证据）
            obj = q[m.end():].strip("？?。 ")
            ctx_words = [obj[:3]] if obj else []
            ctx_words += [w for w in ["一共", "总共", "师徒", "取经"] if w in q]
            pat = r"[零一二三四五六七八九十百千万\d]+" + unit
            found = False
            for mm in re.finditer(pat, joined):
                window = joined[max(0, mm.start() - 30):mm.end() + 30]
                if not ctx_words or any(w and w in window for w in ctx_words):
                    found = True
                    break
            if not found:
                return "证据中无所问的精确数量记载"
        # 7) 假前提强动作：X 为什么<强动作>Y，证据句须含 X+动作+对象共现
        for act in self.STRONG_ACTIONS:
            if act in q and "为什么" in q:
                stem = act[:-1]  # 杀/娶/打倒…
                subj = q.split("为什么")[0]
                obj = q.split(act, 1)[1].strip("？?。 ")
                names = [n for n in set(ent_names) if n in subj] or [subj[-3:]]
                obj_key = obj[:4]
                found = any(
                    re.search(re.escape(n) + r".{0,25}" + stem + r".{0,15}" + re.escape(obj_key[:2]), t)
                    for n in names for t in texts)
                if not found:
                    return f"证据中无「{subj}{act}{obj}」这一事件，前提可能不成立"
        # 8) 被动颠倒：X 为什么被 Y 压/打/杀…，证据须有被动语序共现
        m = re.search(r"为什么被(.{2,6}?)(压|打|杀|抓|吃)", q)
        if m:
            agent, verb = m.group(1), m.group(2)
            if not re.search(r"被" + re.escape(agent[:3]) + r".{0,10}" + verb, joined):
                return "证据中无该被动事件，前提可能颠倒"
        # 9) 留下成亲/主动赠送类假前提
        if "留在" in q and "成亲" in q and not re.search(r"留.{0,10}成亲|成亲.{0,10}留", joined):
            return "证据中无留下成亲的记载，前提可能不成立"
        if "主动把" in q and "送给" in q:
            obj = q.split("主动把", 1)[1].split("送给")[0]
            if not re.search(re.escape(obj[:3]) + r".{0,15}(送给|赠)", joined):
                return "证据中无主动赠送的记载，前提可能不成立"
        return None

    def answer(self, q):
        scored, entities, stations, chapter, neigh = self.search(q, topk=300)
        intent = self._intent(q)
        doc_best = {}
        for score, c in scored:
            doc_best.setdefault(c["doc_id"], []).append((score, c))
        docs = []
        for doc_id, cs in doc_best.items():
            cs = sorted(cs, key=lambda x: -x[0])
            docs.append((cs[0][0] + 0.15 * sum(s for s, _ in cs[1:3]), cs))
        docs.sort(key=lambda x: -x[0])
        terms = query_terms(q)
        coverage = self._coverage(q, entities, docs)
        top_score = docs[0][0] if docs else 0
        specific = [e for e in entities if e["name"] not in self.MAIN_TEAM]
        specific_primary = {pid for e in specific for pid in (e.get("primary_entry") or [])}
        top_ids = [cs[0][1]["doc_id"] for _, cs in docs[:3]]
        station_chs = {r for st in stations for r in range(st["chapters"]["start"], st["chapters"]["end"] + 1)}
        signal = bool(
            (specific_primary & set(top_ids) and top_score >= 120)
            or (station_chs and docs and docs[0][1][0][1]["chapter_no"] in station_chs and top_score >= 100)
            or (chapter and docs and docs[0][1][0][1]["chapter_no"] == chapter and top_score >= 100)
            or (entities and docs and any(e["name"] in docs[0][1][0][1]["title"] for e in entities) and coverage >= 0.2 and top_score >= 180)
        )
        veto = self._refusal_veto(q, entities, scored)
        answerable = bool(docs) and not veto and (signal or (coverage >= 0.34 and top_score >= 50) or (coverage >= 0.55 and top_score >= 35) or (entities and coverage >= 0.2 and top_score >= 200) or not terms)
        interp, seen_docs = [], set()
        for total, cs in docs:
            c = cs[0][1]
            if c["type"] == "source" or c["doc_id"] in seen_docs or len(interp) >= 5:
                continue
            seen_docs.add(c["doc_id"])
            interp.append({"doc_id": c["doc_id"], "title": c["title"], "type": c["type"],
                "heading": c["heading"], "score": round(total, 2),
                "label": "个人创作（外传）" if c["personal_creation"] else "解读观点",
                "verification_status": c["verification_status"],
                "excerpt": excerpt(c["text"], q)})
        # ---- source evidence reranking (v2) ----
        chunk_by_anchor = {c["anchor"]: c for c in self.chunks if c["anchor"]}
        pool = {}
        for score, c in scored:
            if c["type"] == "source" and c["anchor"]:
                if c["anchor"] not in pool or score > pool[c["anchor"]][0]:
                    pool[c["anchor"]] = (score, c, "检索命中")
        # source-only candidates: interpretation chunks can crowd source out of top300
        if not _disabled("evidence"):
            wq = collections.Counter()
            for t in ngrams(q):
                wq[t] += 1.0
            for k, v in self.SYNONYMS.items():
                if k in q:
                    for t in ngrams(v):
                        wq[t] += 0.7
            for e in entities:
                for name in [e["name"]] + e["aliases"]:
                    for t in ngrams(name):
                        wq[t] += 0.8
            src_cands = []
            for c in self.chunks:
                if c["type"] != "source" or not c["anchor"]:
                    continue
                sc = 0.0
                for t, w in wq.items():
                    f = c["tf"].get(t)
                    if f:
                        df = self.df.get(t, 0)
                        idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
                        sc += w * idf * f * 2.5 / (f + 1.5 * (0.25 + 0.75 * c["len"] / self.avg_len))
                if sc > 0:
                    src_cands.append((sc, c))
            src_cands.sort(key=lambda x: -x[0])
            for sc, c in src_cands[:80]:
                if c["anchor"] not in pool:
                    pool[c["anchor"]] = (sc * 1.2, c, "原文单独检索")
        for rank, (total, cs) in enumerate(docs[:8]):
            for ref in cs[0][1].get("source_refs") or []:
                paras = ref.get("aligned_paragraphs") or ([ref["paragraph"]] if ref.get("paragraph") else [])
                for p in paras[:3]:
                    anchor = f"source-{ref['chapter_no']:03d}#p{p:03d}"
                    if anchor in chunk_by_anchor and anchor not in pool:
                        pool[anchor] = (0.0, chunk_by_anchor[anchor], f"对齐引用（{cs[0][1]['doc_id']}）")
                    elif anchor in pool and pool[anchor][2] == "检索命中":
                        pool[anchor] = (pool[anchor][0], pool[anchor][1], f"检索命中+对齐引用（{cs[0][1]['doc_id']}）")
        top_chapters = []
        for rank, (total, cs) in enumerate(docs[:5]):
            c = cs[0][1]
            rw = [1.0, 0.85, 0.7, 0.55, 0.45][rank]
            if c["chapter_no"]:
                top_chapters.append((c["chapter_no"], rw))
            refs = c["chapter_refs"] or []
            if 0 < len(refs) <= 8:
                top_chapters += [(r, 0.6 * rw) for r in refs]
            elif 8 < len(refs) <= 20:
                top_chapters += [(r, 0.3 * rw) for r in refs]
        station_chapters = {r for st in stations for r in range(st["chapters"]["start"], st["chapters"]["end"] + 1)}
        ent_names = {e["name"] for e in entities} | {e["matched"] for e in entities}
        content_terms = [t for t in query_terms(q) if len(t) >= 2]
        syn_phrases = [p for k, v in self.SYNONYMS.items() if k in q for p in v.split()]
        max_src = max([s for s, _, _ in pool.values()] + [1.0])
        ev_scored = []
        for anchor, (bscore, c, via) in pool.items():
            text_n = norm(c["text"])
            if "单字解释" in c["text"][:20]:
                continue
            s = 20.0 * (bscore / max_src) if bscore else 0.0
            if not _disabled("evidence"):
                same = max([w for ch, w in top_chapters if ch == c["chapter_no"]] + [0])
                s += 55 * same
                if chapter and c["chapter_no"] == chapter:
                    s += 40
                if c["chapter_no"] in station_chapters:
                    s += 15
                if "对齐引用" in via:
                    s += 25
                s += min(sum(6 for n in ent_names if norm(n) in text_n), 24)
                s += min(sum(8 for t in content_terms + syn_phrases if len(t) >= 2 and norm(t) in text_n), 30)
                if intent["event"] and top_chapters and same == 0 and c["chapter_no"] not in station_chapters and c["chapter_no"] != chapter:
                    s -= 15
                if len(c["text"]) < 30:
                    s -= 20
            ev_scored.append((s, anchor, c, via))
        ev_scored.sort(key=lambda x: -x[0])
        source_ev = [{"anchor": anchor, "title": c["title"], "chapter_no": c["chapter_no"],
            "score": round(s, 2), "via": via, "excerpt": c["text"][:260]}
            for s, anchor, c, via in ev_scored[:6]]
        conf = "high" if answerable and coverage >= 0.6 and source_ev else "medium" if answerable else "insufficient"
        return {
            "question": q, "answerable": answerable, "confidence": conf,
            "coverage": round(coverage, 3), "top_score": round(top_score, 2),
            "recognized_entities": entities,
            "recognized_stations": [{"order": s["order"], "name": s["name"],
                "chapters": s["chapters"], "event": s["event"],
                "place_type": s["place_type"]} for s in stations],
            "recognized_chapter": chapter,
            "interpretation": interp if answerable else [],
            "source_evidence": source_ev if answerable else [],
            "relations": [n for n in neigh if n["layer"] == "explicit"][:8] if answerable else [],
            "refusal_reason": veto,
            "note": None if answerable else (f"拒答：{veto}。" if veto else "内容包中未找到足够证据回答该问题，不做推测。"),
            "_ranked_doc_ids": [cs[0][1]["doc_id"] for _, cs in docs[:10]],
        }


def render_text(ans):
    lines = [f"问题：{ans['question']}",
        f"可回答：{ans['answerable']}（置信 {ans['confidence']}，实词覆盖 {ans['coverage']}）"]
    if ans["recognized_entities"]:
        lines.append("识别实体：" + "、".join(
            f"{e['matched']}→{e['name']}" if e["matched"] != e["name"] else e["name"]
            for e in ans["recognized_entities"]))
    if ans["recognized_stations"]:
        lines.append("识别站点：" + "、".join(
            f"#{s['order']} {s['name']}（{s['chapters']['label']}）" for s in ans["recognized_stations"]))
    if not ans["answerable"]:
        lines.append(ans["note"])
        return "\n".join(lines)
    lines.append("\n【解读观点】")
    for it in ans["interpretation"]:
        lines.append(f"- [{it['label']}] {it['title']}（{it['doc_id']}，核验:{it['verification_status']}）\n  {it['excerpt']}")
    lines.append("\n【原文证据】")
    for ev in ans["source_evidence"]:
        lines.append(f"- {ev['anchor']}《{ev['title']}》（{ev['via']}）\n  {ev['excerpt']}")
    if ans["relations"]:
        lines.append("\n【人物关系（显式边）】")
        for r in ans["relations"]:
            lines.append(f"- {r['from']} —{r['relation']}→ {r['to']}")
    return "\n".join(lines)

def run_eval(guide, eval_path=None, split=None, out_path=None):
    eval_set = json.loads((eval_path or EVAL_SET_PATH).read_text(encoding="utf-8"))
    if split:
        eval_set = {**eval_set, "questions": [q for q in eval_set["questions"] if q.get("split") == split]}
    results = []
    hits5 = hits1 = answerable_n = refuse_ok = refuse_n = 0
    for item in eval_set["questions"]:
        ans = guide.answer(item["question"])
        ranked = ans.pop("_ranked_doc_ids")
        expected = item.get("expected_doc_ids") or []
        exp_chapters = item.get("expected_chapters") or []
        def doc_hit(doc_id):
            if doc_id in expected:
                return True
            m = re.match(r"(?:chapter|source)-(\d+)", doc_id)
            return bool(m and int(m.group(1)) in exp_chapters)
        if item.get("answerable", True):
            answerable_n += 1
            hit5 = any(doc_hit(d) for d in ranked[:5])
            hit1 = bool(ranked and doc_hit(ranked[0]))
            hits5 += hit5
            hits1 += hit1
            ok = hit5 and ans["answerable"]
        else:
            refuse_n += 1
            hit5 = hit1 = False
            ok = not ans["answerable"]
            refuse_ok += ok
        results.append({**item, "ranked_top5": ranked[:5], "hit_at_5": hit5,
            "hit_at_1": hit1, "system_answerable": ans["answerable"],
            "confidence": ans["confidence"], "coverage": ans["coverage"],
            "top_score": ans["top_score"], "pass": ok})
    summary = {
        "questions": len(results), "answerable_questions": answerable_n,
        "recall_at_5": round(hits5 / answerable_n, 3) if answerable_n else None,
        "hit_at_1_rate": round(hits1 / answerable_n, 3) if answerable_n else None,
        "refusal_questions": refuse_n,
        "refusal_accuracy": round(refuse_ok / refuse_n, 3) if refuse_n else None,
        "failures": [r["question"] for r in results if not r["pass"]],
    }
    out = {"summary": summary, "results": results}
    (out_path or EVAL_PATH).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out

def main():
    ap = argparse.ArgumentParser(description="xiyouji AI 导读检索原型")
    ap.add_argument("question", nargs="?", help="要查询的问题")
    ap.add_argument("--build", action="store_true", help="重建索引")
    ap.add_argument("--eval", action="store_true", help="运行评测集")
    ap.add_argument("--eval-set", help="评测集JSON路径（默认旧36题）")
    ap.add_argument("--split", choices=["dev", "test"], help="留出集划分")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()
    index = load_index(rebuild=args.build)
    if args.build:
        print(json.dumps({k: index[k] for k in ("chunk_count", "doc_count", "skipped_in_search_false", "chunks_by_type")}, ensure_ascii=False, indent=2))
        if not args.question and not args.eval:
            return
    guide = Guide(index)
    if args.eval:
        ep = pathlib.Path(args.eval_set) if args.eval_set else None
        print(json.dumps(run_eval(guide, ep, args.split)["summary"], ensure_ascii=False, indent=2))
        return
    if not args.question:
        ap.print_help()
        return
    ans = guide.answer(args.question)
    ans.pop("_ranked_doc_ids", None)
    print(json.dumps(ans, ensure_ascii=False, indent=2) if args.json else render_text(ans))

if __name__ == "__main__":
    main()
