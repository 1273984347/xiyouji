#!/usr/bin/env python3
"""Align source_refs in the normalized xiyouji content package to paragraph anchors.

Layered, evidence-based alignment:
  high   - exact quote fragment (normalized) found in a source paragraph
  medium - short exact fragment, or strong fuzzy (4-gram containment) match
  low    - weaker fuzzy / mention-context candidate; reported, never written back

Usage:
  python3 align_citations.py [--write] [--content DIR] [--out FILE]

Default is dry-run: writes citation-alignment.json + stats, touches no content.
--write additionally rewrites frontmatter source_refs (high/medium only) and
index.json, after saving a backup manifest next to the output file.
Idempotent: re-running recomputes from body text; existing alignment fields
in frontmatter are ignored as evidence and overwritten with the same values.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import sys

import yaml

# ---------------------------------------------------------------- normalize
VARIANT_MAP = str.maketrans({
    "麽": "么", "麼": "么", "裏": "里", "裡": "里", "衆": "众", "逕": "径",
    "拏": "拿", "呌": "叫", "靣": "面", "牀": "床", "迴": "回", "帳": "账",
    "賬": "账", "巖": "岩", "峯": "峰", "羣": "群", "並": "并", "卻": "却",
    "這": "这", "個": "个", "們": "们", "來": "来", "時": "时", "說": "说",
    "道": "道", "師": "师", "孫": "孙", "豬": "猪", "龍": "龙", "馬": "马",
    "觀": "观", "靈": "灵", "寶": "宝", "經": "经", "佛": "佛", "聖": "圣",
    "賢": "贤", "妖": "妖", "魔": "魔", "麽": "么", "着": "着", "著": "着",
    "甚": "甚", "怎": "怎", "麽": "么", "麽": "么",
})
# phrase-level variants common in the source text vs modern quoting
PHRASE_MAP = [
    ("甚么", "什么"), ("那里", "哪里"), ("那裏", "哪里"), ("怎的", "怎么"),
    ("恁的", "这么"), ("恁么", "这么"), ("这等", "这样"), ("那等", "那样"),
    ("却才", "刚才"), ("方才", "刚才"), ("登时", "顿时"), ("霎时", "顿时"),
]
KEEP = re.compile(r"[0-9a-z\u4e00-\u9fff]")


def normalize(text: str) -> str:
    t = text.translate(VARIANT_MAP).lower()
    for a, b in PHRASE_MAP:
        t = t.replace(a, b)
    return "".join(ch for ch in t if KEEP.match(ch))


def grams(s: str, n: int):
    return {s[i:i + n] for i in range(len(s) - n + 1)} if len(s) >= n else set()


# ------------------------------------------------------------------- parsing
FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)


def load_docs(content: pathlib.Path):
    docs = []
    for p in sorted(content.rglob("*.md")):
        if p.name == "README.md":
            continue
        text = p.read_text(encoding="utf-8")
        m = FM_RE.match(text)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1))
        docs.append({"path": p, "fm": fm, "body": text[m.end():],
                     "raw": text, "fm_text": m.group(1)})
    return docs


def load_sources(docs):
    """chapter_no -> list of {para, raw, norm}"""
    sources = {}
    for d in docs:
        if d["fm"]["type"] != "source":
            continue
        ch = d["fm"]["chapter_no"]
        parts = re.split(r"<!-- p(\d{3}) -->", d["body"])
        paras = []
        for i in range(1, len(parts), 2):
            raw = parts[i + 1].strip()
            # last paragraph of many source files is a "单字解释" character
            # glossary appendix, not novel text; exclude from matching
            if raw.startswith("单字解释"):
                continue
            paras.append({"para": int(parts[i]), "raw": raw,
                          "norm": normalize(raw)})
        sources[ch] = paras
    return sources


# ------------------------------------------------------------- quote mining
META_HINTS = ("生成来源", "生成模型", "生成日期", "核验状态", "数据指标",
              "导航：", "关联：", "关联分析", "文学演绎", "主题类别",
              "版本：", "关联回目", "返回导读", "站点首页")
LABELED_RE = re.compile(r"原文引文（第\s*(\d{1,3})\s*回）[：:]\s*[“「](.+?)[”」]?\s*$", re.M)


def extract_quotes(body: str):
    """Return list of {text, kind, claimed_chapter|None, pos}."""
    quotes = []
    for m in LABELED_RE.finditer(body):
        quotes.append({"text": m.group(2).strip(), "kind": "labeled",
                       "claimed": int(m.group(1)), "pos": m.start()})
    for pat, kind in ((r"“([^”]{4,400})”", "curly"), (r"「([^」]{4,400})」", "corner")):
        for m in re.finditer(pat, body):
            quotes.append({"text": m.group(1).strip(), "kind": kind,
                           "claimed": None, "pos": m.start()})
    for m in re.finditer(r"^>\s?(.{10,300})$", body, re.M):
        line = m.group(1).strip()
        if any(h in line for h in META_HINTS) or "原文引文" in line:
            continue
        if line.startswith(("#", "-", "|", "[")):
            continue
        quotes.append({"text": line, "kind": "blockquote",
                       "claimed": None, "pos": m.start()})
    # dedupe by normalized text, keep earliest / labeled priority
    seen, out = {}, []
    for q in sorted(quotes, key=lambda x: (x["kind"] != "labeled", x["pos"])):
        n = normalize(q["text"])
        if len(n) < 6:
            continue
        if n in seen:
            continue
        seen[n] = q
        q["norm"] = n
        out.append(q)
    return sorted(out, key=lambda x: x["pos"])


def segments(norm_quote: str, raw_quote: str):
    """Split a quote into matchable segments (ellipsis / clause boundaries)."""
    segs = []
    raw_quote = re.split(r"——|—{2,}", raw_quote)[0]
    for part in re.split(r"…+|\.{3,}|……", raw_quote):
        for clause in re.split(r"[。；？！，：、]", part):
            n = normalize(clause)
            if len(n) >= 6:
                segs.append(n)
    if len(norm_quote) >= 8:
        segs.insert(0, norm_quote)
    # dedupe keep order
    return list(dict.fromkeys(segs))


# ------------------------------------------------------------------ matching
class Matcher:
    def __init__(self, sources):
        self.sources = sources
        self.gram6 = collections.defaultdict(list)   # gram -> [(ch, para)]
        self.para_norm = {}
        for ch, paras in sources.items():
            for p in paras:
                self.para_norm[(ch, p["para"])] = p
                for g in grams(p["norm"], 6):
                    self.gram6[g].append((ch, p["para"]))

    def exact(self, segment: str):
        """All (ch, para) whose normalized paragraph contains segment."""
        if len(segment) < 6:
            return []
        cand = collections.Counter()
        for g in grams(segment, 6):
            for key in self.gram6.get(g, ()):  # candidate paragraphs
                cand[key] += 1
        hits = []
        for (ch, para), _ in cand.most_common(40):
            if segment in self.para_norm[(ch, para)]["norm"]:
                hits.append((ch, para))
        return hits

    def fuzzy(self, norm_quote: str, chapters):
        """Best 4-gram containment paragraph within given chapters."""
        qg = grams(norm_quote, 4)
        if not qg:
            return []
        scored = []
        for ch in chapters:
            for p in self.sources.get(ch, []):
                pg = grams(p["norm"], 4)
                if not pg:
                    continue
                score = len(qg & pg) / len(qg)
                if score >= 0.5:
                    scored.append((score, ch, p["para"]))
        scored.sort(reverse=True)
        return scored[:5]


def align_doc(doc, matcher):
    """Return per-chapter evidence + quote-level records + labeled checks."""
    fm, body = doc["fm"], doc["body"]
    refs = [r["chapter_no"] for r in (fm.get("source_refs") or [])]
    ref_set = set(refs)
    quotes = extract_quotes(body)
    evidence = collections.defaultdict(list)   # ch -> [ev]
    quote_records, labeled_checks = [], []

    for q in quotes:
        segs = segments(q["norm"], q["text"])
        best = None  # (seg_len, ch, para, ambiguous)
        all_hits = collections.Counter()
        for seg in segs:
            hits = matcher.exact(seg)
            for h in hits:
                all_hits[h] = max(all_hits[h], len(seg))
            if hits and (best is None or len(seg) > best[0]):
                # prefer hit in a referenced / claimed chapter
                pref = [h for h in hits if h[0] == q["claimed"] or h[0] in ref_set]
                chosen = (pref or hits)[0]
                best = (len(seg), chosen[0], chosen[1], len(hits))
        rec = {"quote": q["text"][:160], "kind": q["kind"],
               "claimed_chapter": q["claimed"], "norm_len": len(q["norm"])}
        if best and best[0] >= 6:
            seg_len, ch, para, nhits = best
            rec.update(match="exact", chapter=ch, paragraph=para,
                       segment_len=seg_len, hit_paragraphs=nhits)
            # evidence for every referenced chapter this quote hits
            for (hch, hpara), hlen in all_hits.items():
                if hch in ref_set and hlen >= 6:
                    evidence[hch].append({
                        "paragraph": hpara, "method": "exact",
                        "segment_len": hlen, "quote": q["text"][:160],
                        "kind": q["kind"], "pos": q["pos"],
                        "ambiguous": nhits > 3})
        else:
            # fuzzy within claimed / referenced chapters
            chapters = [q["claimed"]] if q["claimed"] else sorted(ref_set)
            scored = matcher.fuzzy(normalize(re.split(r"——", q["text"])[0]), [c for c in chapters if c]) \
                if len(q["norm"]) >= 15 else []
            if scored:
                score, ch, para = scored[0]
                second = scored[1][0] if len(scored) > 1 else 0.0
                rec.update(match="fuzzy", chapter=ch, paragraph=para,
                           score=round(score, 3), margin=round(score - second, 3))
                if ch in ref_set and score >= 0.6:
                    evidence[ch].append({
                        "paragraph": para, "method": "fuzzy",
                        "score": round(score, 3), "margin": round(score - second, 3),
                        "segment_len": len(q["norm"]), "quote": q["text"][:160],
                        "kind": q["kind"], "pos": q["pos"], "ambiguous": False})
            else:
                rec.update(match="none")
        quote_records.append(rec)
        if q["kind"] == "labeled":
            labeled_checks.append(rec)
    return refs, evidence, quote_records, labeled_checks


def classify(ev_list):
    """Confidence for one (doc, chapter) from its evidence list."""
    if not ev_list:
        return None, None, []
    exact = [e for e in ev_list if e["method"] == "exact"]
    fuzzy = [e for e in ev_list if e["method"] == "fuzzy"]
    # paragraph weight: sum of segment lengths (cap per quote), count
    weight = collections.Counter()
    for e in ev_list:
        w = min(e["segment_len"], 60)
        if e["method"] == "fuzzy":
            w *= e.get("score", 0)
        weight[e["paragraph"]] += w
    ranked = [p for p, _ in weight.most_common()]
    primary = ranked[0]
    p_exact = [e for e in exact if e["paragraph"] == primary]
    p_fuzzy = [e for e in fuzzy if e["paragraph"] == primary]
    if any(e["segment_len"] >= 12 for e in p_exact) or (
            len(p_exact) >= 2 and any(e["segment_len"] >= 9 for e in p_exact)):
        conf, method = "high", "exact"
    elif any(e["segment_len"] >= 9 and not e.get("ambiguous")
             for e in p_exact) or any(
            e["kind"] == "labeled" and e["segment_len"] >= 6
            for e in p_exact):
        conf, method = "medium", "exact-short"
    elif p_exact:
        conf, method = "low", "exact-weak"
    elif p_fuzzy and max(e["score"] for e in p_fuzzy) >= 0.85 and \
            max(e["margin"] for e in p_fuzzy) >= 0.08:
        conf, method = "medium", "fuzzy"
    elif p_fuzzy:
        conf, method = "low", "fuzzy"
    else:
        conf, method = "low", "weak"
    return conf, method, ranked


def semantic_candidate(doc, chapter, matcher):
    """Low-confidence candidate from mention context keyword overlap."""
    body = doc["body"]
    ctx = []
    for m in re.finditer(rf"第\s*{chapter}\s*回", body):
        ctx.append(body[max(0, m.start() - 60):m.start() + 120])
    if not ctx:
        return None
    ctx_norm = normalize(" ".join(ctx))
    # drop the mention itself and generic words
    ctx_grams = grams(ctx_norm, 2)
    best = []
    for p in matcher.sources.get(chapter, []):
        pg = grams(p["norm"], 2)
        if not pg or not ctx_grams:
            continue
        best.append((len(ctx_grams & pg) / len(ctx_grams), p["para"]))
    best.sort(reverse=True)
    if best and best[0][0] >= 0.18:
        return {"paragraph": best[0][1], "score": round(best[0][0], 3),
                "candidates": [{"paragraph": p, "score": round(s, 3)}
                               for s, p in best[:3]]}
    return None


# ------------------------------------------------------------------ writeback
def rewrite_frontmatter(doc, aligned):
    """Surgically replace source_refs block; aligned: ch -> dict."""
    fm_text = doc["fm_text"]
    lines = fm_text.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("source_refs:"):
            if line.strip() == "source_refs: []":
                out.append(line); i += 1; continue
            out.append("source_refs:")
            i += 1
            # consume existing entries
            entries = []
            while i < len(lines) and (lines[i].startswith("- ") or
                                      lines[i].startswith("  ")):
                if lines[i].startswith("- chapter_no:"):
                    entries.append(int(lines[i].split(":")[1]))
                i += 1
            for ch in entries:
                out.append(f"- chapter_no: {ch}")
                out.append(f"  anchor: source-{ch:03d}")
                a = aligned.get(ch)
                if a and a["confidence"] in ("high", "medium"):
                    out.append(f"  paragraph: {a['paragraph']}")
                    out.append(f"  alignment_anchor: source-{ch:03d}#p{a['paragraph']:03d}")
                    out.append(f"  alignment_confidence: {a['confidence']}")
                    out.append(f"  alignment_method: {a['method']}")
                    paras = ", ".join(str(p) for p in a["paragraphs"][:20])
                    out.append(f"  aligned_paragraphs: [{paras}]")
                else:
                    out.append("  paragraph: null")
            continue
        out.append(line); i += 1
    new_fm = "\n".join(out)
    return doc["raw"].replace(f"---\n{fm_text}\n---", f"---\n{new_fm}\n---", 1)


# ----------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content", default=str(
        pathlib.Path(__file__).resolve().parent.parent / "content"))
    ap.add_argument("--out", default=str(
        pathlib.Path(__file__).resolve().parent.parent / "citation-alignment.json"))
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    content = pathlib.Path(args.content).resolve()
    out_path = pathlib.Path(args.out).resolve()

    docs = load_docs(content)
    sources = load_sources(docs)
    matcher = Matcher(sources)

    results, stats = [], collections.Counter()
    by_type = collections.defaultdict(collections.Counter)
    labeled_all, misquotes, cross = [], [], []
    doc_aligned = {}   # doc id -> {ch: aligned dict}

    for doc in docs:
        fm = doc["fm"]
        if fm["type"] == "source":
            continue
        refs, evidence, qrecs, labeled = align_doc(doc, matcher)
        labeled_all.extend({**r, "doc_id": fm["id"]} for r in labeled)
        for r in labeled:
            if r["match"] == "none" or (
                    r.get("chapter") not in (None, r["claimed_chapter"])):
                misquotes.append({**r, "doc_id": fm["id"]})
        for r in qrecs:
            if r["match"] == "exact" and r.get("segment_len", 0) >= 15 \
                    and refs and r["chapter"] not in refs:
                cross.append({**r, "doc_id": fm["id"], "doc_refs": refs[:10]})
        aligned = {}
        for ch in refs:
            stats["refs_total"] += 1
            by_type[fm["type"]]["total"] += 1
            ev = evidence.get(ch, [])
            conf, method, ranked = classify(ev)
            entry = {"doc_id": fm["id"], "type": fm["type"],
                     "chapter_no": ch, "anchor": f"source-{ch:03d}"}
            if conf:
                primary = ranked[0]
                para_raw = matcher.para_norm[(ch, primary)]["raw"]
                best_ev = max((e for e in ev if e["paragraph"] == primary),
                              key=lambda e: e["segment_len"])
                entry.update(paragraph=primary,
                             alignment_anchor=f"source-{ch:03d}#p{primary:03d}",
                             paragraphs=ranked[:20], confidence=conf,
                             method=method, evidence_count=len(ev),
                             evidence_quote=best_ev["quote"],
                             source_excerpt=re.sub(r"\s+", "", para_raw)[:160])
                if conf in ("high", "medium"):
                    aligned[ch] = entry
                stats[f"conf_{conf}"] += 1
                by_type[fm["type"]][conf] += 1
            else:
                sem = semantic_candidate(doc, ch, matcher)
                entry.update(paragraph=None, confidence="none",
                             method="semantic-candidate" if sem else "no-evidence",
                             semantic_candidate=sem)
                stats["conf_none"] += 1
                by_type[fm["type"]]["none"] += 1
            results.append(entry)
        doc_aligned[fm["id"]] = aligned

    payload = {
        "generated_by": "tools/align_citations.py",
        "stats": dict(stats),
        "by_type": {k: dict(v) for k, v in sorted(by_type.items())},
        "labeled_quotes_total": len(labeled_all),
        "labeled_misquotes": misquotes,
        "cross_chapter_exact_quotes": cross[:200],
        "alignments": results,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(json.dumps({"stats": dict(stats),
                      "by_type": payload["by_type"],
                      "labeled_total": len(labeled_all),
                      "labeled_misquotes": len(misquotes),
                      "cross_exact": len(cross)}, ensure_ascii=False, indent=1))

    if not args.write:
        print("dry-run: no content files modified")
        return

    # backup manifest then write frontmatter + index
    manifest = []
    changed = []
    for doc in docs:
        aligned = doc_aligned.get(doc["fm"]["id"], {})
        if not aligned:
            continue
        new_raw = rewrite_frontmatter(doc, aligned)
        if new_raw != doc["raw"]:
            manifest.append({
                "path": str(doc["path"].relative_to(content)),
                "sha256_before": hashlib.sha256(
                    doc["raw"].encode()).hexdigest()})
            doc["path"].write_text(new_raw, encoding="utf-8")
            changed.append(doc["fm"]["id"])
    backup = out_path.parent / "pre-alignment-manifest.json"
    if backup.exists():
        print(f"keeping existing backup manifest {backup}")
    else:
        backup.write_text(json.dumps(
        {"files": manifest,
         "note": "sha256 of files before citation alignment writeback; "
                 "re-running align_citations.py without --write does not "
                 "modify content; restore from git/PR staging if needed"},
        ensure_ascii=False, indent=1), encoding="utf-8")

    index_path = content / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8"))
    for e in index["entries"]:
        aligned = doc_aligned.get(e["id"], {})
        if aligned:
            e["aligned_source_refs"] = [
                {"chapter_no": ch, "paragraph": a["paragraph"],
                 "anchor": a["alignment_anchor"],
                 "confidence": a["confidence"]}
                for ch, a in sorted(aligned.items())]
        elif "aligned_source_refs" in e:
            del e["aligned_source_refs"]
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    print(f"wrote frontmatter for {len(changed)} docs; manifest {backup}")


if __name__ == "__main__":
    main()
