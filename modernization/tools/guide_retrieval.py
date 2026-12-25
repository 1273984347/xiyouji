#!/usr/bin/env python3
"""xiyouji AI 导读检索原型：本地字符 n-gram BM25 + 实体/图谱扩展 + 抽取式回答包。
不调用外部 LLM API。区分原文证据/解读观点/个人创作，无足够证据时拒答。
用法: --build 构建索引 | "问题" 查询 | --json | --eval 评测
"""
import argparse, collections, gzip, json, math, pathlib, re, time
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
INDEX_PATH = ROOT / "stats" / "guide-index.json.gz"
EVAL_PATH = ROOT / "stats" / "guide-eval.json"
EVAL_SET_PATH = ROOT / "stats" / "guide-eval-set.json"

_PUNCT = re.compile(r"[\s，。、；：？！·…—\-「」『』《》〈〉【】()（）\[\]{}<>\"'“”‘’`~!@#$%^&*+=|\\/]+")
_MD = re.compile(r"\[([^\]]+)\]\([^)]*\)|<!--.*?-->|^#{1,6}\s*|^\s*>\s?|\*\*|__|`", re.M)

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
		self.graph = json.loads((ROOT / "stats" / "character-graph.json").read_text(encoding="utf-8"))
		self.route = json.loads((ROOT / "stats" / "journey-route.json").read_text(encoding="utf-8"))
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

	def search(self, q, topk=60):
		entities, stations, chapter = self.recognize(q)
		weighted = collections.Counter()
		for t in ngrams(q):
			weighted[t] += 1.0
		synonyms = {"赶走": "逐 贬书 逐回 赶回 恨逐", "被赶": "逐 贬书 逐回", "不借": "拒绝 不肯借 三调", "借扇": "芭蕉扇 三调", "吃唐僧肉": "长生不老 长寿", "长生": "长生不老 寿", "被压": "五行山 五百年", "收服": "降伏 收为徒弟", "打死": "打杀 一棒", "变成": "变化 变做", "逃走": "逃 遁走", "偷": "窃 盗", "救": "救出 解救", "成佛": "正果 斗战胜佛 封", "取经": "西天 取经", "关系": "师徒 夫妻 亲属", "多少难": "八十一难 九九八十一难", "变成马": "化马 锯角 退鳞 纵火 明珠", "真实身份": "前世 金蝉子 身世", "父母": "父亲 母亲 之子", "法宝": "宝贝 葫芦 净瓶 幌金绳"}
		for k, v in synonyms.items():
			if k in q:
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
		station_chapters = set()
		for st in stations:
			station_chapters.update(range(st["chapters"]["start"], st["chapters"]["end"] + 1))
		want_source = any(w in q for w in ["原文", "原著", "出自", "哪一回", "第几回"])
		want_person = any(w in q for w in ["谁", "关系", "师父", "徒弟", "夫妻", "父子", "母子"])
		gaiden_ok = "外传" in q
		k1, b = 1.5, 0.75
		scored = []
		for c in self.chunks:
			score, tf = 0.0, c["tf"]
			for t, w in weighted.items():
				f = tf.get(t)
				if not f:
					continue
				df = self.df.get(t, 0)
				idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
				score += w * idf * f * (k1 + 1) / (f + k1 * (1 - b + b * c["len"] / self.avg_len))
			if score <= 0:
				continue
			if ent_names & set(c["characters"]):
				score *= 1.15
			if any(n in c["title"] for n in ent_names):
				score *= 1.2
			if chapter and (c["chapter_no"] == chapter or chapter in c["chapter_refs"]):
				score *= 1.6
			if station_chapters and (c["chapter_no"] in station_chapters or station_chapters & set(c["chapter_refs"])):
				score *= 1.35
			if c["is_primary"]:
				score *= 1.15
			if c["doc_id"] in {pid for e in entities for pid in (e.get("primary_entry") or [])} and (want_person or any(w in q for w in ["身份", "是谁", "父母", "关系"])):
				score *= 1.6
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
			if want_person and c["type"] in ("character", "group"):
				score *= 1.15
			if c["type"] == "chapter":
				score *= 1.3 if any(w in q for w in ["为什么", "怎么", "如何", "发生", "经过", "结果"]) else 1.08
			if c["type"] == "deep_reading":
				score *= 1.15
			scored.append((score, c))
		scored.sort(key=lambda x: -x[0])
		return scored[:topk], entities, stations, chapter, neigh

	def answer(self, q):
		scored, entities, stations, chapter, neigh = self.search(q)
		doc_best = {}
		for score, c in scored:
			doc_best.setdefault(c["doc_id"], []).append((score, c))
		docs = []
		for doc_id, cs in doc_best.items():
			cs = sorted(cs, key=lambda x: -x[0])
			docs.append((cs[0][0] + 0.15 * sum(s for s, _ in cs[1:3]), cs))
		docs.sort(key=lambda x: -x[0])
		terms = query_terms(q)
		top_text = norm(" ".join(c["title"] + c["text"] for _, cs in docs[:5] for _, c in cs[:2]))
		qnorm = norm(q)
		for w in ["为什么", "怎么", "什么", "哪里", "哪个", "哪些", "如何", "是否", "是不是", "有没有", "请问", "一下", "的时候", "西游记", "的", "了", "是", "在", "有", "谁"]:
			qnorm = qnorm.replace(w, "")
		for e in entities:
			qnorm = qnorm.replace(norm(e["matched"]), "").replace(norm(e["name"]), "")
		qbigrams = [qnorm[i:i+2] for i in range(len(qnorm)-1)]
		covered = [t for t in qbigrams if t in top_text]
		coverage = len(covered) / len(qbigrams) if qbigrams else 1.0
		top_score = docs[0][0] if docs else 0
		answerable = bool(docs) and ((coverage >= 0.34 and top_score >= 50) or (coverage >= 0.2 and top_score >= 60) or (entities and top_score >= 200) or not terms)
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
		source_ev, seen_anchor = [], set()
		for score, c in scored:
			if c["type"] == "source" and c["anchor"] not in seen_anchor and len(source_ev) < 4:
				seen_anchor.add(c["anchor"])
				source_ev.append({"anchor": c["anchor"], "title": c["title"],
					"chapter_no": c["chapter_no"], "score": round(score, 2),
					"via": "检索命中", "excerpt": c["text"][:260]})
		if len(source_ev) < 4:
			src_scored, *_ = self.search(q, topk=200)
			for score, c in src_scored:
				if c["type"] == "source" and c["anchor"] not in seen_anchor and len(source_ev) < 2:
					seen_anchor.add(c["anchor"])
					source_ev.append({"anchor": c["anchor"], "title": c["title"], "chapter_no": c["chapter_no"], "score": round(score, 2), "via": "原文单独检索", "excerpt": c["text"][:260]})
		chunk_by_anchor = {c["anchor"]: c for c in self.chunks if c["anchor"]}
		for total, cs in docs[:5]:
			for ref in cs[0][1].get("source_refs") or []:
				paras = ref.get("aligned_paragraphs") or ([ref["paragraph"]] if ref.get("paragraph") else [])
				for p in paras[:2]:
					anchor = f"source-{ref['chapter_no']:03d}#p{p:03d}"
					if anchor in seen_anchor or anchor not in chunk_by_anchor or len(source_ev) >= 6:
						continue
					seen_anchor.add(anchor)
					sc = chunk_by_anchor[anchor]
					source_ev.append({"anchor": anchor, "title": sc["title"],
						"chapter_no": sc["chapter_no"], "score": None,
						"via": f"对齐引用（{cs[0][1]['doc_id']}）",
						"excerpt": sc["text"][:260]})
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
			"note": None if answerable else "内容包中未找到足够证据回答该问题，不做推测。",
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

def run_eval(guide):
	eval_set = json.loads(EVAL_SET_PATH.read_text(encoding="utf-8"))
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
	EVAL_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
	return out

def main():
	ap = argparse.ArgumentParser(description="xiyouji AI 导读检索原型")
	ap.add_argument("question", nargs="?", help="要查询的问题")
	ap.add_argument("--build", action="store_true", help="重建索引")
	ap.add_argument("--eval", action="store_true", help="运行评测集")
	ap.add_argument("--json", action="store_true", help="JSON 输出")
	args = ap.parse_args()
	index = load_index(rebuild=args.build)
	if args.build:
		print(json.dumps({k: index[k] for k in ("chunk_count", "doc_count", "skipped_in_search_false", "chunks_by_type")}, ensure_ascii=False, indent=2))
		if not args.question and not args.eval:
			return
	guide = Guide(index)
	if args.eval:
		print(json.dumps(run_eval(guide)["summary"], ensure_ascii=False, indent=2))
		return
	if not args.question:
		ap.print_help()
		return
	ans = guide.answer(args.question)
	ans.pop("_ranked_doc_ids", None)
	print(json.dumps(ans, ensure_ascii=False, indent=2) if args.json else render_text(ans))

if __name__ == "__main__":
	main()
