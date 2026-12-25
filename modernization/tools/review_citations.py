#!/usr/bin/env python3
"""Review paraphrase/not_found citations from citation-verification.json.

Classifies each of the 671 needs-review candidates into:
  A extraction false positive (not a citation: reproduced source text,
    chapter title/couplet, meta/editorial text, modern commentary,
    hypothetical speech, creative/gaiden dialogue, actually-exact quote
    mis-graded because it spans source paragraphs)
  B reasonable paraphrase not presented as original wording
  C paraphrase presented as a quotation (attributed to a chapter /
    claimed as original / blockquote in a quote section) -> suggestion
    only, never auto-rewritten
  D genuine misquote close to a specific source passage -> minimal
    auto-fix only when evidence is conclusive, else suggestion
  E other classic / modern work / game / legal text etc.
  F uncertain, needs human judgement

Default dry-run: writes citation-review.json only.
--write additionally:
  * annotates citation-verification.json citations with review fields
    (original grade preserved),
  * applies conclusive D minimal fixes inside the quote fragment only,
  * recomputes document verification_status (A/B/E and fixed D resolved;
    C / unfixed D / F keep needs_review) and writes frontmatter + index,
  * saves pre-review-manifest.json once (rollback record; not overwritten
    on re-runs so idempotency keeps the original snapshot).
Idempotent: re-running produces identical review data and changed=0.

Hybrid mode (--apply-hybrid, user-approved 2026-12-25) handles the 261
class-C paraphrase-as-quotation items only (D-unfixed/F untouched):
  * core-evidence subset (strict criteria in hybrid_core()) -> replace
    with a verbatim original sentence + paragraph anchor;
  * the rest -> de-quote into an explicitly labelled paraphrase
    (**据第N回概括：** ... / inline ...（据第N回概括）), keeping the
    author's summary wording and the blockquote layout.
--apply-hybrid alone is a dry-run (writes citation-hybrid.json plan);
add --write to apply. Idempotent after applying.

DF mode (--apply-df) handles the 35 unfixed D + 3 F items with
item-by-item decisions in DF_DECISIONS; dry-run unless --write.
"""
import argparse, collections, difflib, hashlib, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from align_citations import normalize, load_docs, load_sources, segments, Matcher

CN_NUM = {"零":0,"一":1,"二":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10,"百":100}
def cn_to_int(s):
    s = s.strip()
    if s.isdigit(): return int(s)
    if s == "百": return 100
    total, cur = 0, 0
    for ch in s:
        v = CN_NUM.get(ch)
        if v is None: return None
        if v == 10:
            cur = (cur or 1) * 10; total += cur; cur = 0
        elif v == 100:
            total = (total + cur or 1) * 100; cur = 0
        else: cur = v
    return total + cur

META_PAT = re.compile(r"以下为第|本文延伸|本专题|本篇|核验状态|关联说明|生成来源|理论框架|一张表|导航[:：]|返回导读|数据指标|主题类别|范围界定|开篇引文")
MODERN_WORDS = ("手机","身份证","心理学","资本主义","殖民","女性主义","后殖民","认知暴力","叙事学","话语权",
  "系统论","信息论","数据化","指标","理论框架","读者","作者","吴承恩用","这句话","意味着","本质上",
  "现代","当代","社会学","哲学","经济学","管理学","博弈论","存在主义","结构主义","解构","符号学",
  "精神分析","创伤","身份认同","主体性","他者","规训","权力结构","意识形态","消费","市场","公司",
  "上班","下班","工资","老板","员工","会议","项目","流程","KPI","用户","产品","互联网","游戏")
OTHER_WORK_PAT = re.compile(r"《(?!西游记》)[^》]{2,20}》")
OTHER_HINTS = ("黑神话","游戏开场","游戏里","游戏中","电影","电视剧","鲁迅","胡适","王阳明","朱熹","程颐",
  "论语","道德经","庄子","孟子","诗经","红楼梦","水浒","三国演义","金瓶梅","聊斋","史记","汉书","周易",
  "心经","金刚经","华严经","法华经","楞严经","坛经","传习录","大慈恩寺","法师传","西域记","续西游记",
  "后西游记","封神演义","山海经","淮南子","抱朴子","神仙传","列仙传","佛经云","经云","古人云","俗话说",
  "谚语","常言道","斯皮瓦克","阿甘本","韦伯","莫莱蒂","弗洛伊德","拉康","福柯","德里达","巴赫金",
  "法律","法条","唐律","大明律","杖一百","皆斩","AI 心经","重写《心经》","深度学习")
CLAIM_BEFORE = re.compile(r"((原著|原文|原书|书中|小说中|文中)[里中]?(写道|写得|写|反复出现|明确说|只用了一句|有一句话|提及)|原文引文)[^。]{0,24}$")
ATTR_AFTER = re.compile(r"——\s*第\s*([0-9一二三四五六七八九十百]{1,4})\s*回")
NEGATION_BEFORE = re.compile(r"(从来不是说|不是说|并非说|没有说|不曾说|如果[^。]{0,20}说|假如|想象|所谓|好比说|换句话说)\s*$")
FICTION_MARK = re.compile(r"文学演绎|原创虚构|再创作|不构成原著|个人创作")
VARIANT_CH9 = ("陈光蕊","殷温娇","殷开山","江流儿","刘洪","法明长老")

def locate(body, text):
    for cand in (text, text.strip(' "\'“”「」'), text[:40], text[:24], text[:16]):
        if len(cand) >= 8:
            i = body.find(cand)
            if i >= 0: return i
    return -1

def section_of(body, pos):
    cur = ""
    for m in re.finditer(r"^#{1,4}\s+(.+)$", body, re.M):
        if m.start() <= pos: cur = m.group(1).strip()
        else: break
    return cur

def norm_index_map(raw):
    """map normalized-char index -> raw index, mirroring normalize() roughly.
    Phrase-map replacements make exact mapping impossible in rare cases;
    callers verify by re-normalizing the extracted raw window."""
    idx, out = [], []
    for i, ch in enumerate(raw):
        n = normalize(ch)
        if n:
            out.append(n); idx.append(i)
    return "".join(out), idx

class Reviewer:
    def __init__(self, content):
        self.docs = load_docs(content)
        self.by_id = {d["fm"]["id"]: d for d in self.docs}
        self.sources = load_sources(self.docs)
        self.matcher = Matcher(self.sources)
        self.para = {(ch, p["para"]): p for ch, ps in self.sources.items() for p in ps}
        # concatenated chapter text for cross-paragraph exact check + anchor map
        self.chap_norm, self.chap_spans = {}, {}
        for ch, ps in self.sources.items():
            parts, spans, off = [], [], 0
            for p in ps:
                parts.append(p["norm"]); spans.append((off, off + len(p["norm"]), p["para"]))
                off += len(p["norm"])
            self.chap_norm[ch] = "".join(parts); self.chap_spans[ch] = spans
        self.couplets = []
        for d in self.docs:
            if d["fm"]["type"] in ("chapter", "source") and d["fm"].get("couplet"):
                n = normalize(str(d["fm"]["couplet"]))
                if len(n) >= 8: self.couplets.append(n)

    def exact_concat(self, norm):
        if len(norm) < 8: return None
        for ch in sorted(self.chap_norm):
            i = self.chap_norm[ch].find(norm)
            if i >= 0:
                para = next(p for a, b, p in self.chap_spans[ch] if a <= i < b)
                return ch, para
        return None

    def seg_coverage(self, norm, text):
        covered = [False] * len(norm); longest = 0
        for s in set(segments(norm, text)):
            if self.matcher.exact(s):
                longest = max(longest, len(s))
                st = 0
                while True:
                    i = norm.find(s, st)
                    if i < 0: break
                    for j in range(i, i + len(s)): covered[j] = True
                    st = i + 1
        return (sum(covered) / max(len(norm), 1), longest / max(len(norm), 1))

    def best_window(self, norm, hint_chapter=None):
        """Best source window by difflib ratio; returns dict or None."""
        cand = collections.Counter()
        from align_citations import grams
        for g in grams(norm, 6):
            for key in self.matcher.gram6.get(g, ()): cand[key] += 1
        if hint_chapter:
            for key in list(cand):
                if key[0] == hint_chapter: cand[key] += 3
        best = None
        for (ch, para), _ in cand.most_common(40):
            pnorm = self.para[(ch, para)]["norm"]
            sm = difflib.SequenceMatcher(None, norm, pnorm, autojunk=False)
            blocks = [b for b in sm.get_matching_blocks() if b.size >= 4]
            if not blocks: continue
            first, last = blocks[0], blocks[-1]
            a = max(0, first.b - first.a)
            b = min(len(pnorm), last.b + last.size + (len(norm) - (last.a + last.size)))
            window = pnorm[a:b]
            ratio = difflib.SequenceMatcher(None, norm, window, autojunk=False).ratio()
            if best is None or ratio > best["ratio"]:
                best = {"chapter": ch, "paragraph": para,
                        "anchor": f"source-{ch:03d}#p{para:03d}",
                        "window_norm": window, "ratio": round(ratio, 3),
                        "para_raw": self.para[(ch, para)]["raw"]}
        return best

    def correct_raw(self, best):
        """Raw source text for the matched normalized window, verified."""
        raw = best["para_raw"]
        mapped, idx = norm_index_map(raw)
        i = mapped.find(best["window_norm"][:24])
        if i < 0: return None
        j = i + len(best["window_norm"])
        if j > len(idx): return None
        raw_win = raw[idx[i]: idx[j - 1] + 1]
        if normalize(raw_win) != best["window_norm"]:
            return None
        return re.sub(r"\s+", "", raw_win).strip(" ，。；：、")

    def classify(self, c):
        doc = self.by_id[c["doc_id"]]; fm, body = doc["fm"], doc["body"]
        text = c["text"]
        pos = locate(body, text)
        sec = section_of(body, pos) if pos >= 0 else ""
        before = body[max(0, pos - 320):pos] if pos >= 0 else ""
        after = body[pos + len(text):pos + len(text) + 320] if pos >= 0 else ""
        ctx = (before[-160:] + "【引文】" + after[:160]).replace("\n", " ")
        norm = normalize(re.split(r"——", text)[0])
        segcov, longest = self.seg_coverage(norm, text)
        exact = self.exact_concat(norm)
        title_match = any(norm and len(norm) >= 8 and (norm in cp or cp in norm) for cp in self.couplets)
        attr_m = ATTR_AFTER.search(after[:200]) or ATTR_AFTER.search(before[-200:])
        claimed = cn_to_int(attr_m.group(1)) if attr_m else c.get("claimed_chapter")
        claim_before = bool(CLAIM_BEFORE.search(before[-90:]))
        quote_section = any(h in sec for h in ("开篇引文", "范围界定", "名句赏析", "原文引文"))
        presented = bool(attr_m or claim_before or quote_section
                         or (c["kind"] == "blockquote" and re.search(r"(道|答|说|叫道|笑道|问道)[^。]{0,6}[:：][\s>\"“]*$", before[-40:]))
                         or re.search(r"第[0-9一二三四五六七八九十百]+回\s*line\s*\d+[^。]{0,30}[:：]?[\s>\"“]*$", before[-80:]))
        fiction_doc = (fm.get("track") == "个人创作" or "外传" in str(fm.get("title", ""))
                       or c.get("fiction_section"))
        marker = body.rfind("文学演绎", 0, pos) if pos >= 0 else -1
        fiction_ctx = (marker >= 0 and "原文全文" not in sec and "名句赏析" not in sec
                       and not claim_before and not attr_m)
        other_ctx = [h for h in OTHER_HINTS if h in before[-60:] + sec]
        other_work = [m.group(0) for m in OTHER_WORK_PAT.finditer(before[-60:] + sec)]
        modern = [w for w in MODERN_WORDS if w in text]
        best = self.best_window(norm, claimed)
        ratio = best["ratio"] if best else 0.0
        ev = {"section": sec, "claimed_chapter": claimed, "presented_as_original": presented,
              "seg_coverage": round(segcov, 3), "longest_exact_ratio": round(longest, 3),
              "best_ratio": ratio, "context": ctx[:420]}
        if best: ev["best_anchor"] = best["anchor"]

        def done(cls, subtype, reason, suggestion=None, fix=None):
            r = {**{k: c[k] for k in ("doc_id","doc_type","path","kind","text","fiction_section")},
                 "original_grade": c["grade"], "original_score": c["score"],
                 "original_anchor": c["match_anchor"], "review_class": cls,
                 "subtype": subtype, "reason": reason, "evidence": ev}
            if suggestion: r["suggestion"] = suggestion
            if fix: r["auto_fix"] = fix
            return r

        # --- A: reproduced source text / actually exact / title / meta
        if "原文全文" in sec:
            return done("A", "reproduced_source_section",
                        "位于逐回文档「原文全文」复现段，非引文引用，抽取误报")
        if exact:
            ev["exact_anchor"] = f"source-{exact[0]:03d}#p{exact[1]:03d}"
            return done("A", "actually_exact_cross_paragraph",
                        f"规范化后与原文逐字一致（跨段，锚点 {ev['exact_anchor']}），原分级为跨段误判")
        if title_match and len(norm) <= 40:
            return done("A", "chapter_title_couplet", "与回目题联一致，标题而非正文引文")
        if META_PAT.search(text) or text.startswith(("以下为", "本文", "本专题")):
            return done("A", "meta_editorial", "编辑/元数据话语被误抽为引文")
        if len(norm) <= 22 and not re.search(r"[。！？；]", text) and segcov == 0 and not presented:
            return done("A", "term_emphasis", "短语/术语强调被引号误抽，非引文")
        if re.search(r"第[0-9一二三四五六七八九十百]+回", text) and segcov == 0 and c["kind"] == "blockquote" and len(norm) > 30:
            return done("A", "chapter_title_list", "回目标题罗列被误抽为引文")
        if re.search(r"凡诈为|杖一百|皆斩|唐律|大明律", text):
            return done("E", "legal_text", "引文为古代法条，非西游记原文")
        if re.match(r"注疏[:：]|参考文献|竺洪波|张培恒", text) or re.search(r"源出佛教经典|数字人文研究", text):
            return done("E", "scholarly_reference", "学术注疏/书目条目，非西游记原文引文")
        # --- E: other works (strong contextual evidence, low XYJ similarity)
        if (other_ctx or other_work) and segcov < 0.45 and not presented:
            return done("E", "other_source_context",
                        f"语境指向其他典籍/现代作品：{','.join((other_ctx+other_work)[:3])}")
        if "重写" in sec or "AI 心经" in sec:
            return done("E", "rewritten_classic", "小节为经典重写，非西游记原文")
        # --- F: chapter-9 variant appendix material not in source package
        if any(w in text for w in VARIANT_CH9) and segcov < 0.3:
            return done("F", "variant_edition_chapter9",
                        "疑为第九回异本/附录（陈光蕊故事）文本，本内容包原文未收，需人工决定按异本引用还是改标注")
        # --- A: fiction / gaiden dialogue, hypothetical, modern commentary
        if (fiction_doc or fiction_ctx) and not presented:
            return done("A", "creative_dialogue",
                        "个人创作/外传/文学演绎段落对白，未冒充原文，抽取误报")
        if NEGATION_BEFORE.search(before[-60:]):
            return done("A", "hypothetical_speech", "否定/假设语境中的拟想话语，非引文")
        if modern and not presented and segcov < 0.35:
            return done("A", "modern_commentary",
                        f"现代评论话语（含{','.join(modern[:3])}）被引号误抽")
        if c["doc_type"] == "deep_reading" and not presented and segcov < 0.35:
            return done("A", "deep_reading_creative_dialogue",
                        "深读再创作叙事对白，未标注为原文")
        # --- D / C: presented as quotation
        if presented or c["kind"] == "blockquote":
            close = (segcov >= 0.45 and ratio >= 0.55) or ratio >= 0.8 or (segcov >= 0.3 and ratio >= 0.68) or (len(norm) <= 20 and ratio >= 0.75)
            if close and best:
                correct = self.correct_raw(best)
                fix = None
                # conclusive minimal fix: short, near-identical, unique in doc
                dist = levenshtein(norm, best["window_norm"])
                if (correct and 8 <= len(norm) <= 80
                        and ratio >= 0.85 and dist <= max(6, len(norm) * 0.15)
                        and "……" not in text and "..." not in text
                        and body.count(text) == 1 and "\n" not in correct
                        and normalize(correct) != norm):
                    fix = {"before": text, "after": correct, "anchor": best["anchor"],
                           "ratio": ratio, "norm_edit_span": dist}
                sug = (f"换原文原句（{best['anchor']}）：「{correct}」" if correct
                       else f"对照原文 {best['anchor']} 逐字校正，或去引号改为转述")
                return done("D", "misquote_close_to_source",
                            f"以引文形态呈现且与原文 {best['anchor']} 高度接近（覆盖{segcov:.2f}/相似{ratio:.2f}），字词有误",
                            suggestion=sug, fix=fix)
            if presented:
                sug = (f"二选一：(1) 去引号/去回目归属，改为转述；(2) 换原文原句"
                       + (f"（最近匹配 {best['anchor']}）" if best else "（未找到对应原文段落）"))
                return done("C", "paraphrase_as_quotation",
                            "带回目归属或原文宣称，但措辞与原文不符，属转述冒充引文",
                            suggestion=sug)
            # blockquote without attribution and not close: summary or commentary
            if modern or re.search(r"不是|而是|意味着|本质|结构|权力|叙事|恰恰说明|问题不在|告诉你|劫数，也|没有人问|一本书|仍觉未尽|改了.{0,4}名字", text):
                return done("A", "blockquote_commentary", "引用块内为评论话语，非原文引文")
            return done("B", "blockquote_summary_no_attribution",
                        "引用块为情节概括转述，未标注回目/原文，可接受")
        # --- no presentation claim
        if segcov >= 0.5 or ratio >= 0.68:
            # close to source but in retelling voice: wording drift in dialogue
            if claim_before:
                return done("D", "misquote_close_to_source",
                            f"宣称原文且接近 {best['anchor'] if best else ''}，字词有误",
                            suggestion="换原文原句或去引号转述")
            return done("B", "retelling_close_wording",
                        "叙事转述中对白措辞接近原文但未宣称逐字引用，可接受")
        if segcov >= 0.3 or ratio >= 0.5:
            return done("F", "ambiguous_medium_similarity",
                        f"与原文部分对应（覆盖{segcov:.2f}/相似{ratio:.2f}）但无明确归属标注，无法判定转述还是误引")
        if modern:
            return done("A", "modern_commentary", f"现代评论话语（含{','.join(modern[:3])}）")
        # plot retelling in own voice, no claim
        return done("B", "plot_retelling_no_claim",
                    "情节转述/概括，未标注为原文引文，可接受")

def levenshtein(a, b):
    if abs(len(a) - len(b)) > 40: return 999
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def doc_status(grades):
    gs = [g for g in grades if g != "other_source"]
    if not gs: return "no_citations"
    if any(g in ("paraphrase", "not_found") for g in gs): return "needs_review"
    if any(g == "near" for g in gs): return "verified_with_variants"
    return "verified"

# ------------------------------------------------------------------ hybrid
def _clean_quote(t):
    t = re.split(r"——|—{2,}", t)[0]
    t = re.sub(r"[（(]line\s*\d+[^）)]*[）)]", "", t)
    t = re.sub(r"[（(]第\s*\d+\s*回[）)]\s*$", "", t.strip())
    return t.strip(' \t">')

def _blockquote_groups(body):
    lines = body.split("\n"); out = []; i = 0
    while i < len(lines):
        if re.match(r"^>\s?", lines[i]):
            j = i
            while j < len(lines) and re.match(r"^>\s?", lines[j]):
                j += 1
            content = [re.sub(r"^>\s?", "", lines[k]) for k in range(i, j)]
            joined = "".join(c.strip() for c in content if c.strip())
            out.append({"start_line": i, "end_line": j - 1,
                        "raw_lines": lines[i:j], "content": content,
                        "joined": joined})
            i = j
        else:
            i += 1
    return out

def _extract_original(rev, text, best):
    """Verbatim sentence window from the best-matching source paragraph.

    Expands the matched window to sentence boundaries, trims stray quote
    marks and incomplete trailing dialogue. Returns (sentence, ratio,
    segment_coverage) or None. The sentence is verified to be a verbatim
    substring of the whitespace-stripped source paragraph."""
    if not best:
        return None
    raw = re.sub(r"\s+", "", best["para_raw"])
    mapped, idx = norm_index_map(raw)
    wn = best["window_norm"]
    i = mapped.find(wn[:24])
    if i < 0:
        return None
    j = i + len(wn)
    a, b = idx[i], idx[min(j - 1, len(idx) - 1)] + 1
    left = max(raw.rfind(p, 0, a) for p in "。！？；") + 1
    rights = [raw.find(p, b) for p in "。！？；"]
    rights = [x for x in rights if x >= 0]
    right = min(rights) + 1 if rights else b
    s = raw[left:right]
    if len(s) > 170:
        left2 = max(raw.rfind(p, 0, a) for p in "。！？；，：") + 1
        s = raw[left2:right]
    s = s.strip().lstrip("”’」")
    # unbalanced dialogue quotes (speech spans sentences): drop the
    # unmatched quote marks only; wording stays verbatim
    while s.count("“") > s.count("”"):
        i = s.rfind("“"); s = s[:i] + s[i + 1:]
    while s.count("”") > s.count("“"):
        i = s.find("”"); s = s[:i] + s[i + 1:]
    # trim incomplete trailing clause (paragraph ends mid-sentence)
    if s and s[-1] not in "。！？；”":
        k = max(s.rfind(p) for p in "。！？；")
        if k >= 20:
            s = s[:k + 1]
    if not s or normalize(s) not in normalize(raw):
        return None
    norm = normalize(re.split(r"——", text)[0])
    # trim leading sentences/clauses that add context but dilute the match
    def _ratio(x):
        return difflib.SequenceMatcher(None, norm, normalize(x)).ratio()
    base_ratio = _ratio(s)
    starts = [m.end() for m in re.finditer(r"[。！？；]", s)]
    starts += [m.start() for m in re.finditer(
        r"(?<=[。！？；，])[^，。！？；]{0,12}?(?:道|云|曰)[:：]", s)]
    for st in sorted(set(starts)):
        cand = s[st:].lstrip("”’」")
        if re.match(r"^(道|云|曰)[:：]|^.{1,2}[，、]", cand):
            continue
        if "”" in cand and ("“" not in cand or
                            cand.find("”") < cand.find("“")):
            continue
        if len(cand) >= 25 and _ratio(cand) >= base_ratio - 0.02:
            s = cand; base_ratio = _ratio(s)
    ratio = _ratio(s)
    # clause-level exact coverage of the paraphrase inside the original
    from align_citations import segments as _segments
    clauses = [c for c in _segments(norm, text)[1:] if len(c) >= 6]
    snorm = normalize(s)
    cov = (sum(len(c) for c in clauses if c in snorm) /
           max(sum(len(c) for c in clauses), 1)) if clauses else 0.0
    longest = difflib.SequenceMatcher(None, norm, snorm).find_longest_match(
        0, len(norm), 0, len(snorm)).size
    cov = max(cov, longest / max(len(norm), 1))
    return s, round(ratio, 3), round(cov, 3)

def hybrid_core(rev, r):
    """Strict core-evidence screen. Returns replacement dict or None.

    All must hold (宁缺毋滥):
      * core signal: 名句赏析/开篇引文 section, verse/inscription, or a
        short (<=70 chars) key dialogue/description with attribution;
      * strong correspondence: best_ratio>=0.52 or seg_coverage>=0.35;
      * chapter agreement: best-match chapter == claimed chapter or the
        document's own chapter (no claim allowed only if ratio>=0.6);
      * paraphrase <=140 chars, replacement 20-140 chars, single source
        paragraph, verbatim, sentence ratio>=0.45 (short 名句赏析
        dialogue >=0.30), clause coverage>=0.30;
      * at most one ellipsis (multi-scene syntheses stay paraphrase)."""
    ev = r["evidence"]; sec = ev.get("section") or ""
    ratio, seg = ev.get("best_ratio", 0), ev.get("seg_coverage", 0)
    core_signal = (any(k in sec for k in ("名句赏析", "开篇引文", "导言",
                                          "引言", "案例", "范围界定"))
                   or any(k in r["text"] + sec for k in ("石碣", "偈", "诗云", "词曰"))
                   or len(r["text"]) <= 70)
    if not core_signal or len(r["text"]) > 140:
        return None
    if not (ratio >= 0.52 or seg >= 0.35):
        return None
    if len(re.findall(r"…+|\.{3,}", r["text"])) > 1:
        return None
    doc = rev.by_id[r["doc_id"]]
    claim = ev.get("claimed_chapter") or doc["fm"].get("chapter_no")
    if not claim:
        ctx = ev.get("context", "").split("【引文】")[0]
        ms = re.findall(r"第\s*(\d{1,3})\s*回\s*line", ctx)
        if ms:
            claim = int(ms[-1])
    norm = normalize(re.split(r"——", r["text"])[0])
    best = rev.best_window(norm, ev.get("claimed_chapter"))
    if not best:
        return None
    if claim and best["chapter"] != claim:
        return None
    if not claim and ratio < 0.6:
        return None
    ext = _extract_original(rev, r["text"], best)
    if not ext:
        return None
    sentence, sratio, cov = ext
    min_ratio = 0.30 if ("名句赏析" in sec and len(r["text"]) <= 30) else 0.45
    if not (20 <= len(sentence) <= 140 and sratio >= min_ratio and cov >= 0.30):
        return None
    if ("……" in r["text"] or "..." in r["text"]) and cov < 0.33:
        return None  # ellipsis synthesis not covered by one original sentence
    return {"replacement": sentence, "anchor": best["anchor"],
            "chapter": best["chapter"], "sentence_ratio": sratio,
            "clause_coverage": cov, "best_ratio": ratio, "seg_coverage": seg}

ATTR_TAIL = re.compile(
    r"——\s*第\s*([0-9一二三四五六七八九十百]{1,4})\s*回"
    r"(?:\s*至\s*第\s*([0-9一二三四五六七八九十百]{1,4})\s*回)?"
    r"(?:\s*line\s*[0-9\-]+)?")

def _label_chapter(rev, r, group_joined=""):
    ev = r["evidence"]
    if ev.get("claimed_chapter"):
        return ev["claimed_chapter"]
    m = ATTR_TAIL.search(group_joined)
    if m:
        return cn_to_int(m.group(1))
    if ev.get("best_anchor") and ev.get("best_ratio", 0) >= 0.5:
        return int(ev["best_anchor"][7:10])
    doc = rev.by_id[r["doc_id"]]
    if doc["fm"].get("chapter_no"):
        return doc["fm"]["chapter_no"]
    if ev.get("best_anchor") and ev.get("best_ratio", 0) >= 0.4:
        return int(ev["best_anchor"][7:10])
    return None

def _transform_blockquote(r, group, treatment, core, chapter):
    """Return new raw lines for one blockquote occurrence."""
    content = [c for c in group["content"]]
    joined = group["joined"]
    # attribution comment suffix (after ·) preserved
    comment = ""
    m = ATTR_TAIL.search(joined)
    if m:
        tail = joined[m.end():]
        if tail.startswith("·"):
            comment = tail[1:].strip()
    if treatment == "replace_original":
        head = (f"> **原文（第{core['chapter']}回，{core['anchor']}）：**"
                f"{core['replacement']}")
        lines = [head]
        if comment:
            lines.append(">")
            lines.append(f"> （第{core['chapter']}回，{core['anchor']}）·{comment}")
        return lines
    # chapter range from attribution, e.g. 第74回至第77回
    range_lab = None
    mrange = ATTR_TAIL.search(joined)
    if mrange and mrange.group(2):
        range_lab = (f"据第{cn_to_int(mrange.group(1))}-"
                     f"{cn_to_int(mrange.group(2))}回概括")
    label = (f"**{range_lab}：**" if range_lab else
             f"**据第{chapter}回概括：**" if chapter else "**情节概括：**")
    paren_lab = (f"（{range_lab}）" if range_lab else
                 f"（据第{chapter}回概括）" if chapter else "（情节概括）")
    new_content = []
    first_done = False
    outer_wrapped = False
    for c in content:
        if not c.strip():
            new_content.append(c); continue
        line = c.strip()
        # attribution-only line
        if re.match(r"^——\s*第", line):
            mm = ATTR_TAIL.match(line)
            suffix = line[mm.end():] if mm else ""
            new_content.append(paren_lab + suffix)
            continue
        # inline attribution tail on the quote line
        mm = ATTR_TAIL.search(line)
        if mm:
            suffix = line[mm.end():]
            line = line[:mm.start()].rstrip() + paren_lab + suffix
        if not first_done:
            line = line.lstrip()
            if line[:1] in ('"', "“", "「"):
                line = line[1:]; outer_wrapped = True
            line = label + line
            first_done = True
        new_content.append(line)
    # strip trailing outer quote on the last quote-bearing line
    for k in range(len(new_content) - 1, -1, -1):
        line = new_content[k]
        if not line.strip() or line.startswith("（据") or line.startswith("（情节"):
            continue
        # quote char just before an attribution label, or at end
        line2 = re.sub(r'["”」](?=（据第[0-9\-]+回概括）|（情节概括）)', "", line)
        if line2 == line and outer_wrapped and \
                line.rstrip()[-1:] in ('"', "”", "」"):
            line2 = line.rstrip()[:-1]
        new_content[k] = line2
        break
    return [("> " + c if c.strip() else ">") for c in new_content]

def hybrid_plan(rev, review, ver):
    items = [r for r in review["items"] if r["review_class"] == "C"]
    by_doc = collections.defaultdict(list)
    for r in items:
        by_doc[r["doc_id"]].append(r)
    planned = []
    doc_new_body = {}
    for doc_id, doc_items in by_doc.items():
        doc = rev.by_id[doc_id]; body = doc["body"]
        lines = body.split("\n")
        groups = _blockquote_groups(body)
        group_owner = {}   # (start,end) -> item index in planned
        item_records = []
        for r in doc_items:
            core = hybrid_core(rev, r)
            treatment = "replace_original" if core else "dequote_paraphrase"
            if r["doc_id"] == "poetry-019":
                treatment = "dequote_author_phrase"; core = None
            rec = {"doc_id": doc_id, "kind": r["kind"], "text": r["text"],
                   "original_grade": r["original_grade"],
                   "review_class": "C", "treatment": treatment,
                   "occurrences": []}
            if core:
                rec.update({"anchor": core["anchor"], "chapter": core["chapter"],
                            "replacement": core["replacement"],
                            "sentence_ratio": core["sentence_ratio"],
                            "clause_coverage": core["clause_coverage"]})
            item_records.append((r, rec, core))
        # blockquote occurrences: exact-clean groups (+1 fuzzy fallback)
        for r, rec, core in item_records:
            if r["kind"] != "blockquote":
                continue
            matched = [g for g in groups if _clean_quote(g["joined"]) == r["text"]]
            if not matched:
                cand = [(difflib.SequenceMatcher(
                    None, normalize(_clean_quote(g["joined"])),
                    normalize(r["text"])).ratio(), g) for g in groups]
                cand.sort(key=lambda x: -x[0])
                if cand and cand[0][0] >= 0.85:
                    matched = [cand[0][1]]
            for g in matched:
                key = (g["start_line"], g["end_line"])
                if key in group_owner:
                    continue
                group_owner[key] = rec
                chapter = (core["chapter"] if core
                           else _label_chapter(rev, r, g["joined"]))
                new_lines = _transform_blockquote(
                    r, g, rec["treatment"], core, chapter)
                rec["occurrences"].append({
                    "form": "blockquote", "start_line": g["start_line"],
                    "old_fragment": "\n".join(g["raw_lines"]),
                    "new_fragment": "\n".join(new_lines),
                    "_new_lines": new_lines, "_end_line": g["end_line"]})
        # inline occurrences (curly/corner), incl. inside blockquote lines
        inline_edits = []  # (pos, old, new, rec)
        for r, rec, core in item_records:
            if r["kind"] == "blockquote":
                continue
            q = {"curly": ("“", "”"), "corner": ("「", "」")}[r["kind"]]
            old = q[0] + r["text"] + q[1]
            chapter = (core["chapter"] if core else _label_chapter(rev, r))
            if rec["treatment"] == "replace_original":
                new = (f"“{core['replacement']}”"
                       f"（第{core['chapter']}回，{core['anchor']}）")
                # inside a blockquote line, label it as original text
                pos = body.find(old)
                line_start = body.rfind("\n", 0, pos) + 1
                if body[line_start:line_start + 1] == ">":
                    new = (f"**原文（第{core['chapter']}回，{core['anchor']}）：**"
                           f"{core['replacement']}")
            elif rec["treatment"] == "dequote_author_phrase":
                new = r["text"]
            else:
                lab = f"（据第{chapter}回概括）" if chapter else "（情节概括）"
                new = r["text"] + lab
            start = 0
            while True:
                pos = body.find(old, start)
                if pos < 0:
                    break
                inline_edits.append((pos, old, new, rec))
                rec["occurrences"].append({
                    "form": "inline", "old_fragment": old,
                    "new_fragment": new})
                start = pos + len(old)
        # apply edits to a copy of the body (line edits first, then inline
        # string edits on the result; inline olds are unique quoted spans)
        new_lines = list(lines)
        for (start_line, end_line), rec in sorted(
                group_owner.items(), key=lambda kv: -kv[0][0]):
            occ = next(o for o in rec["occurrences"]
                       if o["form"] == "blockquote"
                       and o["start_line"] == start_line)
            new_lines[start_line:end_line + 1] = occ["_new_lines"]
        new_body = "\n".join(new_lines)
        for pos, old, new, rec in inline_edits:
            if old in new_body:
                new_body = new_body.replace(old, new, 1)
        doc_new_body[doc_id] = new_body
        planned.extend(rec for _, rec, _ in item_records)
    for rec in planned:
        for occ in rec["occurrences"]:
            occ.pop("_new_lines", None); occ.pop("_end_line", None)
    # document statuses: C resolved; unfixed D / F still block
    review_by_key = {(r["doc_id"], r["kind"], r["text"]): r
                     for r in review["items"]}
    treat_by_key = {(r["doc_id"], r["kind"], r["text"]): r["treatment"]
                    for r in planned}
    resolved = {}
    for c in ver["citations"]:
        key = (c["doc_id"], c["kind"], c["text"])
        r = review_by_key.get(key)
        if r is None:
            resolved.setdefault(c["doc_id"], []).append(c["grade"])
        elif r["review_class"] in ("A", "B", "E"):
            resolved.setdefault(c["doc_id"], []).append("other_source")
        elif r["review_class"] == "D" and r.get("auto_fix"):
            resolved.setdefault(c["doc_id"], []).append("exact")
        elif r["review_class"] == "C":
            resolved.setdefault(c["doc_id"], []).append(
                "exact" if treat_by_key.get(key) == "replace_original"
                else "other_source")
        else:
            resolved.setdefault(c["doc_id"], []).append(c["grade"])
    before = review["new_doc_statuses"]
    after = {doc_id: doc_status(resolved.get(doc_id, []))
             for doc_id in before}
    return planned, doc_new_body, before, after

def hybrid_main(a):
    content = pathlib.Path(a.content)
    ver_path = pathlib.Path(a.verification)
    review_path = pathlib.Path(a.out)
    hybrid_path = pathlib.Path(a.hybrid_out)
    ver = json.loads(ver_path.read_text(encoding="utf-8"))
    review = json.loads(review_path.read_text(encoding="utf-8"))
    rev = Reviewer(content)
    # idempotency: already applied and markers present -> no-op report
    if hybrid_path.exists():
        try:
            prev = json.loads(hybrid_path.read_text(encoding="utf-8"))
        except Exception:
            prev = None
        if prev and prev.get("applied"):
            missing = []
            for rec in prev["items"]:
                body = rev.by_id[rec["doc_id"]]["body"]
                for occ in rec["occurrences"]:
                    probe = occ["new_fragment"].split("\n")[0][:60]
                    if probe and probe not in body:
                        missing.append(rec["doc_id"])
            if not missing:
                if prev.get("changed_docs"):
                    prev["applied_changed_docs"] = prev["changed_docs"]
                prev["changed_docs"] = 0
                prev["already_applied"] = len(prev["items"])
                hybrid_path.write_text(json.dumps(prev, ensure_ascii=False,
                                                  indent=1), encoding="utf-8")
                print("hybrid already applied; changed=0 items",
                      len(prev["items"]))
                return
    planned, doc_new_body, before, after = hybrid_plan(rev, review, ver)
    by_treat = collections.Counter(r["treatment"] for r in planned)
    occ_count = sum(len(r["occurrences"]) for r in planned)
    no_occ = [r["doc_id"] for r in planned if not r["occurrences"]]
    transitions = collections.Counter(
        f"{before[k]} -> {after[k]}" for k in before if before[k] != after[k])
    out = {"generated_by": "tools/review_citations.py --apply-hybrid",
           "applied": False,
           "criteria": "core: 名句赏析/开篇引文/韵文石碣/短关键对白 + "
                       "best_ratio>=0.52或seg>=0.35 + 回目一致 + 原句20-140字"
                       "逐字单段 + 句相似>=0.45(短名句>=0.30) + 条款覆盖>=0.30"
                       " + 至多一处省略号; 其余去引号改概括标注",
           "total_c": len(planned), "by_treatment": dict(by_treat),
           "occurrences": occ_count, "items_without_occurrence": no_occ,
           "doc_status_before": dict(collections.Counter(before.values())),
           "doc_status_after": dict(collections.Counter(after.values())),
           "doc_transitions": dict(transitions),
           "new_doc_statuses": after, "items": planned}
    hybrid_path.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    print("hybrid plan", len(planned), dict(by_treat),
          "occurrences", occ_count, "no_occurrence", no_occ)
    print("doc_status before", out["doc_status_before"],
          "after", out["doc_status_after"], dict(transitions))
    if not a.write:
        print("dry-run only; add --write to apply")
        return
    # ---- apply ----
    manifest_path = hybrid_path.parent / "pre-hybrid-manifest.json"
    backup_dir = hybrid_path.parent / "pre-hybrid-backup"
    changed_docs = []
    if not manifest_path.exists():
        manifest = []
        for doc_id in sorted(doc_new_body):
            d = rev.by_id[doc_id]
            rel = str(d["path"].relative_to(content))
            manifest.append({"id": doc_id, "path": rel,
                             "sha256": hashlib.sha256(
                                 d["raw"].encode()).hexdigest(),
                             "verification_status":
                                 d["fm"].get("verification_status")})
            dest = backup_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(d["raw"], encoding="utf-8")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False,
                                            indent=1), encoding="utf-8")
        print("pre-hybrid manifest+backup saved", len(manifest))
    for doc_id, new_body in doc_new_body.items():
        d = rev.by_id[doc_id]
        text = "---\n" + d["fm_text"] + "\n---\n" + new_body
        new_status = after[doc_id]
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        fm_text = m.group(1)
        if re.search(r"^verification_status:", fm_text, re.M):
            fm_text = re.sub(r"^verification_status:\s*.*$",
                             f"verification_status: {new_status}",
                             fm_text, flags=re.M)
        else:
            fm_text += f"\nverification_status: {new_status}"
        text = "---\n" + fm_text + "\n---\n" + text[m.end():]
        if text != d["raw"]:
            d["path"].write_text(text, encoding="utf-8")
            changed_docs.append(doc_id)
    # status-only updates for docs not in doc_new_body (none expected)
    for d in rev.docs:
        if d["fm"]["type"] == "source" or d["fm"]["id"] in doc_new_body:
            continue
        if after.get(d["fm"]["id"]) != d["fm"].get("verification_status"):
            text = d["raw"]
            text = re.sub(r"^verification_status:\s*.*$",
                          f"verification_status: {after[d['fm']['id']]}",
                          text, count=1, flags=re.M)
            if text != d["raw"]:
                d["path"].write_text(text, encoding="utf-8")
                changed_docs.append(d["fm"]["id"])
    idx_path = content / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    idx_changed = 0
    for it in idx.get("entries", []):
        if it.get("id") in after and \
                it.get("verification_status") != after[it["id"]]:
            it["verification_status"] = after[it["id"]]; idx_changed += 1
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    # annotate verification + review data (preserve grade/review_class)
    treat = {(r["doc_id"], r["kind"], r["text"]): r for r in planned}
    ann = 0
    for c in ver["citations"]:
        rec = treat.get((c["doc_id"], c["kind"], c["text"]))
        if rec:
            fields = {"hybrid_treatment": rec["treatment"],
                      "hybrid_resolved": True}
            if rec.get("anchor"):
                fields["hybrid_anchor"] = rec["anchor"]
            if any(c.get(k) != v for k, v in fields.items()):
                c.update(fields); ann += 1
    ver_path.write_text(json.dumps(ver, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    for r in review["items"]:
        rec = treat.get((r["doc_id"], r["kind"], r["text"]))
        if rec and r["review_class"] == "C":
            r["hybrid_treatment"] = rec["treatment"]
            r["hybrid_resolved"] = True
            if rec.get("anchor"):
                r["hybrid_anchor"] = rec["anchor"]
                r["hybrid_replacement"] = rec["replacement"]
    review_path.write_text(json.dumps(review, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    out["applied"] = True
    out["changed_docs"] = len(changed_docs)
    out["changed_doc_ids"] = sorted(changed_docs)
    out["index_changed"] = idx_changed
    hybrid_path.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    print(f"hybrid applied: docs_changed={len(changed_docs)} "
          f"index_changed={idx_changed} annotated={ann}")

# ------------------------------------------------------------------ DF mode
# D-unfixed (35) + F variant-edition (3), user-approved 2026-12-25.
# Decisions were made item-by-item against the source package: conclusive
# misquotes are minimally corrected to verbatim original wording (ellipsis
# joins only verbatim segments, each verified as a normalized substring of
# the source chapter); syntheses with no single original counterpart are
# de-quoted into labelled paraphrase (hybrid rule); F items keep their text
# but are explicitly labelled as variant-edition (通行本第九回) quotations
# not present in this package's base text, category other_source/variant_text.
DF_DECISIONS = [
 # doc_id, text, treatment, replacement, chapter, anchors, reason
 ("chapter-024", "把袖袍一展，把四僧连马一袖子笼住。", "fix_original",
  "在云端里把袍袖迎风轻轻的一展，刷地前来，把四僧连马一袖子笼住。", 25,
  ["source-025#p022"], "袖袍/袍袖倒置且漏「迎风轻轻的一展，刷地前来」，对应段明确"),
 ("deep-reading-024", "把袖袍一展，把四僧连马一袖子笼住。", "fix_original",
  "在云端里把袍袖迎风轻轻的一展，刷地前来，把四僧连马一袖子笼住。", 25,
  ["source-025#p022"], "同 chapter-024，袖袍/袍袖倒置且漏字"),
 ("chapter-047", "那老者道：「此处属车迟国元会县所管，唤做陈家庄。」", "fix_original",
  "老者道：“……此处属车迟国元会县所管，唤做陈家庄。”", 47,
  ["source-047#p019"], "原文为「老者道」且中间隔有数句，以省略号标明节引"),
 ("chapter-074", "我这座山，叫做八百里狮驼岭。中间有座狮驼洞。那洞里有两个魔王、三个魔王、还有四个魔王，五千小妖、一万小妖、四万七八千小妖，专在那里吃人。",
  "dequote_paraphrase", None, 74, ["source-074#p010", "source-074#p011"],
  "数字递进（两个/三个/四个魔王等）为作者综合两处对话的概括，原文无此句，去引号转述"),
 ("chapter-078", "（第七十九回）那国丈在殿上见了道：「这是个多心的和尚！」", "fix_original",
  "（第七十九回）国丈在殿上见了道：“这是个多心的和尚！”", 79,
  ["source-079#p001"], "原文无「那」字"),
 ("character-029", "佛祖道：'圣僧，汝前世是我二徒，名唤金蝉子。因为汝不听说法，轻慢大教，故贬汝真灵，转生东土。'",
  "fix_original",
  "如来道：“圣僧，汝前世原是我之二徒，名唤金蝉子。因为汝不听说法，轻慢我之大教，故贬汝之真灵，转生东土。”",
  100, ["source-100#p022"], "漏「原/之/我之」等字，佛祖/如来称谓与原文不符；同文两处一并修正"),
 ("character-039", "太白金星俯伏奏道：'臣启陛下，可念生化之慈恩，降一道招安圣旨，宣他上来，授他一个大小官职，拘束此间。'",
  "fix_original",
  "太白长庚星，俯首启奏道：“……臣启陛下，可念生化之慈恩，降一道招安圣旨，把他宣来上届，授他一个大小官职，与他籍名在箓，拘束此间……”",
  3, ["source-003#p023"], "「宣他上来」为改写且漏「与他籍名在箓」；「上届」为底本用字，保留（见讹字调查）"),
 ("character-063", "佛祖道：'孙悟空，汝因大闹天宫，吾以甚深法力，压在五行山下，今灾期满，归依佛法。保护唐僧西天取经，加升大职正果，汝为斗战胜佛。'",
  "fix_original",
  "如来道：“……孙悟空，汝因大闹天宫，吾以甚深法力，压在五行山下，幸天灾满足，归于释教，且喜汝隐恶扬善，在途中炼魔降怪有功，全终全始，加升大职正果，汝为斗战胜佛。”",
  100, ["source-100#p022"], "「今灾期满，归依佛法。保护唐僧西天取经」为概括改写；同文两处一并修正"),
 ("character-106", "老者道：'初来时，是一条黑胖汉，后来就变做一个长嘴大耳朵的呆子，脑后又有一溜鬃毛，身体粗糙怕人，头脸就象个猪的模样。食肠却又甚大：喜得还吃斋素，若再吃荤，不出一年，就把我这庄上吃空了。'",
  "fix_original",
  "高老道：“初来时，是一条黑胖汉，后来就变做一个长嘴大耳朵的呆子，脑后又有一溜鬃毛，身体粗糙怕人，头脸就象个猪的模样。食肠却又甚大：一顿要吃三五斗米饭，早间点心，也得百十个烧饼才彀。喜得还吃斋素，若再吃荤酒，便是老拙这些家业田产之类，不上半年，就吃个罄净！”",
  18, ["source-018#p008"], "漏食量数句，末句「不出一年…吃空了」为改写，原文「不上半年，就吃个罄净」"),
 ("character-126", "吃他一块肉，长生不老。", "fix_original",
  "有人吃他一块肉，长寿长生。", 27, ["source-027#p007"],
  "原文作「长寿长生」，「长生不老」为后世习语替换"),
 ("character-219", "吃他一块肉，长生不老。", "fix_original",
  "有人吃他一块肉，长寿长生。", 27, ["source-027#p007"],
  "同 character-126，原文作「长寿长生」"),
 ("character-130", "菩萨问曰：'你这厮是何龙种，在此处犯罪？'那龙道：'我是西海龙王敖闰之子。因我纵火烧了殿上明珠，我父王表奏天庭，告了忤逆。天庭上犯了死罪。'",
  "fix_original",
  "菩萨近前问曰：“你是何龙，在此受罪？”那龙道：“我是西海龙王敖闰之子。因纵火烧了殿上明珠，我父王表奏天庭，告了忤逆。玉帝把我吊在空中。打了三百，不日遭诛。望菩萨搭救搭救。”",
  8, ["source-008#p038"], "问句与末句均为改写（何龙种/犯罪/天庭上犯了死罪），换原文全段"),
 ("poetry-003", "一派白虹起，千寻雪浪飞。海风吹不断，江月照还依。冷气分青嶂，余流润翠微。",
  "fix_original",
  "一派白虹起，千寻雪浪飞；海风吹不断，江月照还依。冷气分青嶂，馀流润翠微；",
  1, ["source-001#p011", "source-001#p012"], "标点与「余/馀」字与底本不符，跨 p011–p012 两段"),
 ("poetry-005", "身穿金甲亮堂堂，头戴金冠光映映。手举金箍如意棒，傲天一声地裂开。",
  "fix_original",
  "身穿金甲亮堂堂，头戴金冠光映映。\n> 手举金箍棒一根，足踏云鞋皆相称。",
  4, ["source-004#p015"], "后一联「金箍如意棒，傲天一声地裂开」底本无此句，原文作「金箍棒一根，足踏云鞋皆相称」"),
 ("topic-004", "那老君到兜率宫，将大圣解去绳索，放了穿琵琶骨的器，推进八卦炉中。命看炉的道人、扇火的童子，将火扇起锻炼。原来那炉是乾、坎、艮、震、巽、离、坤、兑八卦。他便钻在'巽宫'位下。巽乃风也，有风则无火，只是烟搅得眼熏红了，弄做个老病眼，唤作'火眼金睛'。",
  "fix_original",
  "那老君到兜率宫，将大圣解去绳索，放了穿琵琶骨之器，推入八卦炉中，命看炉的道人，架火的童子，将火煽起煅炼。原来那炉是乾、坎、艮、震、巽、离、坤、兑八卦。他即将身钻在“巽宫”位下。巽乃风也，有风则无火。只是风搅得烟来，把一双眼熏红了，弄做个老害眼病，故唤作“火眼金睛”。",
  7, ["source-007#p004"], "多处字词记错（的器/推进/扇火/锻炼/老病眼等），对应段明确"),
 ("topic-010", "佛祖翻掌一扑，把这猴王推出西天门外，如来的五指化作金、木、水、火、土五座联山，唤名'五行山'，把他轻轻压住。……那大圣饥时，与他铁丸子吃；渴时，与他溶化的铜汁饮。",
  "fix_original",
  "佛祖翻掌一扑，把这猴王推出西天门外，将五指化作金、木、水、火、土五座联山，唤名“五行山”，轻轻的把他压住。……但他饥时，与他铁丸子吃；渴时，与他溶化的铜汁饮。",
  7, ["source-007#p024", "source-007#p049"], "省略号前后两段均有字词出入（如来的/把他轻轻/那大圣），逐段校正"),
 ("topic-010", "真个光阴迅速，不觉七七四十九日，老君的火候俱全，忽一日，开炉取丹。那大圣双手捂着眼，正自搓揉流涕，只听得炉头响亮，睁睛看见光明，他就忍不住将身一纵，跳出丹炉……那大圣两只火眼金睛，只是不住的流泪。",
  "dequote_paraphrase", None, 7, ["source-007#p005"],
  "前段接近原文但多字记错，末句「两只火眼金睛，只是不住的流泪」底本无此句，属综合概括，去引号转述"),
 ("topic-195", "真个光阴迅速，不觉七七四十九日，老君的火候俱全，忽一日，开炉取丹。那大圣双手捂着眼，正自搓揉流涕，只听得炉头响亮，睁睛看见光明，他就忍不住将身一纵，跳出丹炉，唿喇的一声，蹬倒八卦炉，往外就走。……那大圣两只火眼金睛，只是不住的流泪。",
  "dequote_paraphrase", None, 7, ["source-007#p005"],
  "同 topic-010：末句底本无此句，属综合概括，去引号转述"),
 ("topic-061", "那妖精巧语花言，入心似水，那些和尚都被他哄动。……妖精道：'趁如今星光月皎，也是有缘千里来相会，我和你到后园中交欢配鸾俦去也。'",
  "dequote_paraphrase", None, 81, ["source-081#p024"],
  "前半「巧语花言，入心似水，那些和尚都被他哄动」底本无此句，后半为原文对白，整段属概括，去引号转述"),
]
# the five identical topic-0xx「劝化度人」items
for _doc in ("topic-027", "topic-035", "topic-042", "topic-047", "topic-050"):
    DF_DECISIONS.append((_doc, '佛祖道："我今有三藏真经，可以劝化度人。', "fix_original",
        "如来讲罢，对众言回：“……我今有三藏真经，可以劝人为善。”", 8,
        ["source-008#p014"], "原文作「劝人为善」，「劝化度人」为改写"))
DF_DECISIONS += [
 ("topic-044", "孙悟空……汝为斗战胜佛。", "fix_original",
  "孙悟空，汝因大闹天宫，吾以甚深法力，压在五行山下，幸天灾满足，归于释教，且喜汝隐恶扬善，在途中炼魔降怪有功，全终全始，加升大职正果，汝为斗战胜佛。",
  100, ["source-100#p022"], "省略号节引两端虽为原文子串，展开为完整原句以免误读"),
 ("topic-062", "夭夭灼灼，颗颗株株。夭夭灼灼花盈树，颗颗株株果压枝。果压枝头垂锦弹，花盈树上簇胭脂。时开时结千年熟，无夏无冬万载迟……后面设一处，种的尽数大熟，九千年一熟，人吃了与天地齐寿，日月同庚。",
  "fix_original",
  "夭夭灼灼，颗颗株株。夭夭灼灼花盈树，颗颗株株果压枝。果压枝头垂锦弹，花盈树上簇胭脂。时开时结千年熟，无夏无冬万载迟。……后面一千二百株，紫纹缃核，九千年一熟，人吃了与天地齐寿，日月同庚。",
  5, ["source-005#p004", "source-005#p005"],
  "前段为原文诗，后段「后面设一处，种的尽数大熟」为改写，换 p005 原文段"),
 ("topic-064", "夭夭灼灼，颗颗株株。夭夭灼灼花盈树，颗颗株株果压枝。果压枝头垂锦弹，花盈树上簇胭脂。时开时结千年熟，无夏无冬万载迟……后面设一处，种的尽数大熟，九千年一熟，人吃了与天地齐寿，日月同庚。",
  "fix_original",
  "夭夭灼灼，颗颗株株。夭夭灼灼花盈树，颗颗株株果压枝。果压枝头垂锦弹，花盈树上簇胭脂。时开时结千年熟，无夏无冬万载迟。……后面一千二百株，紫纹缃核，九千年一熟，人吃了与天地齐寿，日月同庚。",
  5, ["source-005#p004", "source-005#p005"], "同 topic-062"),
 ("topic-064", "那大圣双手捂着眼，正自搓揉流涕，只听得炉头响亮，睁睛看见光明，他就忍不住将身一纵，跳出丹炉，唿喇的一声，蹬倒八卦炉，往外就走。",
  "fix_original",
  "那大圣双手侮着眼，正自搓揉流涕，只听得炉头声响。猛睁眼看见光明，他就忍不住，将身一纵，跳出丹炉，忽喇的一声，蹬倒八卦炉，往外就走。",
  7, ["source-007#p005"], "捂/侮、响亮/声响、睁睛/猛睁眼、唿喇/忽喇等字词记错（底本作「侮着眼」）"),
 ("topic-064", "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿……那八戒见他生得俊俏，呆子就动了凡心，忍不住胡言乱语。",
  "fix_original",
  "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿……那八戒见他生得俊俏，呆子就动了凡心，忍不住胡言乱语。",
  27, ["source-027#p008", "source-027#p010"],
  "省略号前后均为原文逐字段（p008/p010），仅补锚点标注"),
 ("topic-064", "土地道：'大圣，这桃园非凡，乃是王母娘娘的蟠桃园。园中树有三千六百株……前面一千二百株，花微果小，三千年一熟，人吃了成仙了道，体健身轻。中间一千二百株，层花甘实，六千年一熟，人吃了霞举飞升，长生不老。后面一千二百株，紫纹缃核，九千年一熟，人吃了与天地齐寿，日月同庚。'",
  "fix_original",
  "土地道：“有三千六百株：前面一千二百株，花微果小，三千年一熟，人吃了成仙了道，体健身轻。中间一千二百株，层花甘实，六千年一熟，人吃了霞举飞升，长生不老。后面一千二百株，紫纹缃核，九千年一熟，人吃了与天地齐寿，日月同庚。”",
  5, ["source-005#p005"], "前置「大圣，这桃园非凡…园中树有」为改写，删去并换原文"),
 ("topic-064", "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿，说不尽那眉清目秀，齿白唇红……那八戒见他生得俊俏，呆子就动了凡心，忍不住胡言乱语。",
  "fix_original",
  "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿，说不尽那眉清目秀，齿白唇红……那八戒见他生得俊俏，呆子就动了凡心，忍不住胡言乱语。",
  27, ["source-027#p008", "source-027#p010"],
  "省略号前后均为原文逐字段（p008/p010），仅补锚点标注"),
 ("topic-079", "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿，说不尽那眉清目秀，齿白唇红……那八戒见他生得俊俏，呆子就动了凡心。",
  "fix_original",
  "好妖精，停下阴风，在那山凹里，摇身一变，变做个月貌花容的女儿，说不尽那眉清目秀，齿白唇红……那八戒见他生得俊俏，呆子就动了凡心。",
  27, ["source-027#p008", "source-027#p010"],
  "省略号前后均为原文逐字段（p008/p010），仅补锚点标注"),
 ("topic-101", "盖闻天地之数，有十二万九千六百岁为一元。将一元分为十二会，乃子、丑、寅、卯、辰、巳、午、未、申、酉、戌、亥之十二支也。每会该一万八百岁。……感盘古开辟，三皇治世，五帝定伦，世界之间，遂分为四大部洲。",
  "fix_original",
  "盖闻天地之数，有十二万九千六百岁为一元。将一元分为十二会，乃子、丑、寅、卯、辰、巳、午、未、申、酉、戌、亥之十二支也。每会该一万八百岁。……感盘古开辟，三皇治世，五帝定伦，世界之间，遂分为四大部洲。",
  1, ["source-001#p006", "source-001#p007"],
  "省略号前后均为原文逐字段（p006/p007），仅补锚点标注"),
 ("topic-144", "如来对众言回：'我有法一藏，论天大论；有经一藏，谈天大论；有龙经一藏，度地大论……我待要送上东土，颇耐那生愚蠢，毁谤真言，不识我法门之要，怠慢瑜迦之正宗。……怎么得一个有法力的，去东土寻一个善信，教他苦历千山，询经万水，求取真经？'",
  "fix_original",
  "如来回：“我有法一藏，谈天；论一藏，说地；经一藏，度鬼……我待要送上东土，叵耐那方众生愚蠢，毁谤真言，不识我法门之要旨，怠慢了瑜迦之正宗。怎么得一个有法力的，去东土寻一个善信，教他苦历千山，远经万水，到我处求取真经……”",
  8, ["source-008#p015"], "三藏名目与多处字词（颇耐/询经等）记错，逐段校正"),
 ("topic-146", "那大圣到丹房，拣空处坐下，偷吃仙丹。一时间丹满酒醒，又自己忖度道：'不好不好！这场祸比天还大。'",
  "fix_original",
  "这大圣直至丹房里面……他就把那葫芦都倾出来，就都吃了，如吃炒豆相似。一时间丹满酒醒，又自己揣度道：“不好！不好！这场祸，比天还大……”",
  5, ["source-005#p015", "source-005#p016"],
  "前句为概括改写、忖度/揣度记错，且归属误标第七回（实为第五回偷丹），一并校正归属"),
]
# F: variant-edition chapter 9 (陈光蕊 story), base text ch.9 is 袁守诚/泾河龙王
for _text in (
  "那法明长老急急向前，救起此子，见其骨格不凡，相貌清奇，问其根源，乃丞相殷开山之女、状元陈光蕊之妻所生，乳名江流儿。",
  "那刘洪把船撑到江心，打死了陈光蕊，推在水里。殷小姐见他打死丈夫，亦欲将身赴水，刘洪一把抱住道：'你若从我，万事皆休；如若不从，一刀两段！'",
  "那法明长老急急向前，救起此子，见其骨格不凡，相貌清奇。"):
    DF_DECISIONS.append(("character-029", _text, "variant_label", None, 9, [],
        "陈光蕊/江流儿故事为通行本第九回异本内容，本内容包底本第九回为「袁守诚妙算无私曲 老龙王拙计犯天条」，未收此文；保留引文并明确标注异本"))

def _df_verify(rev, chapter, replacement):
    """Each ellipsis-separated segment must be a normalized substring of
    the source chapter (verbatim check)."""
    chap = rev.chap_norm[chapter]
    bad = []
    for seg in re.split(r"…+", replacement):
        seg = re.sub(r"^（第[^）]+回）", "", seg.strip())
        n = normalize(seg)
        if len(n) >= 4 and n not in chap:
            bad.append(seg)
    return bad

def df_plan(rev, review, ver, hybrid):
    dec = {(d[0], d[1]): d for d in DF_DECISIONS}
    targets = [r for r in review["items"]
               if (r["review_class"] == "D" and not r.get("auto_fix"))
               or r["review_class"] == "F"]
    assert len(targets) == 38, len(targets)
    planned, doc_new_body = [], {}
    by_doc = collections.defaultdict(list)
    for r in targets:
        by_doc[r["doc_id"]].append(r)
    for doc_id, doc_items in by_doc.items():
        doc = rev.by_id[doc_id]
        lines = doc["body"].split("\n")
        line_edits, insertions = {}, collections.defaultdict(list)
        def edit_line(idx, new):
            if idx in line_edits and line_edits[idx] != new:
                raise ValueError(f"conflicting edits {doc_id} line {idx}")
            line_edits[idx] = new
        for r in doc_items:
            d = dec.get((doc_id, r["text"]))
            if d is None:
                raise ValueError(f"no DF decision for {doc_id}: {r['text'][:40]}")
            _, _, treatment, replacement, chapter, anchors, reason = d
            rec = {"doc_id": doc_id, "kind": r["kind"], "text": r["text"],
                   "review_class": r["review_class"],
                   "original_grade": r["original_grade"],
                   "treatment": treatment, "chapter": chapter,
                   "anchors": anchors, "reason": reason, "occurrences": []}
            if replacement:
                rec["replacement"] = replacement
                bad = _df_verify(rev, chapter, replacement)
                rec["verbatim_segments_ok"] = not bad
                if bad:
                    raise ValueError(f"non-verbatim segment {doc_id}: {bad}")
            anchor_lab = "、".join(anchors)
            # locate occurrence lines (boundary-checked so a text that is a
            # substring of a longer quote does not match the longer line)
            occ_lines = []
            if doc_id == "poetry-005":
                for i in range(len(lines) - 1):
                    if lines[i].strip() == "> 身穿金甲亮堂堂，头戴金冠光映映。" and \
                       lines[i + 1].strip() == "> 手举金箍如意棒，傲天一声地裂开。":
                        occ_lines.append(i)
            else:
                for i, line in enumerate(lines):
                    start = 0
                    while True:
                        pos = line.find(r["text"], start)
                        if pos < 0:
                            break
                        before = line[pos - 1] if pos > 0 else ""
                        after = line[pos + len(r["text"]):pos + len(r["text"]) + 1]
                        if before in ('>', '"', "“", "「", " ", "") and \
                           after in ('"', "”", "」", "—", " ", ""):
                            occ_lines.append(i); break
                        start = pos + 1
            if not occ_lines:
                raise ValueError(f"occurrence not found {doc_id}: {r['text'][:40]}")
            for i in occ_lines:
                old_lines = lines[i:i + 2] if doc_id == "poetry-005" else [lines[i]]
                line = lines[i]
                if treatment == "fix_original" and r["kind"] in ("curly", "corner"):
                    q = ("“", "”") if r["kind"] == "curly" else ("「", "」")
                    new = line.replace(q[0] + r["text"] + q[1],
                                       q[0] + replacement + q[1] +
                                       f"（第{chapter}回，{anchor_lab}）", 1)
                    edit_line(i, new); new_lines = [new]
                elif treatment == "fix_original" and doc_id == "poetry-005":
                    new_lines = ["> " + replacement.split("\n")[0],
                                 replacement.split("\n")[1],
                                 f"> （第{chapter}回，{anchor_lab}）"]
                    edit_line(i, new_lines[0]); edit_line(i + 1, new_lines[1])
                    insertions[i + 1].append(new_lines[2])
                elif treatment == "fix_original":
                    new = line.replace(r["text"], replacement, 1)
                    new = re.sub(r'”"$', "”", new)  # stray outer quote
                    if "——" in new:
                        if doc_id == "topic-146":
                            new = new.replace("—— 第七回", "—— 第五回")
                        new = new.rstrip() + f"（{anchor_lab}）"
                        edit_line(i, new); new_lines = [new]
                    else:
                        # attribution on a following blockquote line?
                        attr_idx = None
                        for j in range(i + 1, min(i + 4, len(lines))):
                            if re.match(r"^>\s*——", lines[j]):
                                attr_idx = j; break
                            if lines[j].strip() and not lines[j].startswith(">"):
                                break
                        edit_line(i, new); new_lines = [new]
                        if attr_idx is not None:
                            aline = line_edits.get(attr_idx, lines[attr_idx])
                            if doc_id == "topic-146":
                                aline = aline.replace("—— 第七回", "—— 第五回")
                            edit_line(attr_idx,
                                      aline.rstrip() + f"（{anchor_lab}）")
                            new_lines = [new, line_edits[attr_idx]]
                            old_lines = [lines[i], lines[attr_idx]]
                        else:
                            lab = f"> （第{chapter}回，{anchor_lab}）"
                            insertions[i].append(lab); new_lines = [new, lab]
                elif treatment == "dequote_paraphrase":
                    new = line.replace('"' + r["text"] + '"',
                                       f"**据第{chapter}回概括：**" + r["text"], 1)
                    if "——" in new:
                        new = re.sub(r"——\s*第[0-9一二三四五六七八九十百]+回",
                                     f"（据第{chapter}回概括）", new, count=1)
                        edit_line(i, new); new_lines = [new]
                    else:
                        edit_line(i, new); new_lines = [new]
                        for j in range(i + 1, min(i + 4, len(lines))):
                            if re.match(r"^>\s*——", lines[j]):
                                aline = re.sub(
                                    r"——\s*第[0-9一二三四五六七八九十百]+回",
                                    f"（据第{chapter}回概括）", lines[j], count=1)
                                edit_line(j, aline)
                                new_lines = [new, aline]
                                old_lines = [lines[i], lines[j]]
                                break
                            if lines[j].strip() and not lines[j].startswith(">"):
                                break
                elif treatment == "variant_label":
                    new = re.sub(r"——\s*第九回",
                                 "——异本（通行本第九回）引文，本内容包底本未收",
                                 line, count=1)
                    if new == line:
                        raise ValueError(f"F attribution not found {doc_id}")
                    edit_line(i, new); new_lines = [new]
                else:
                    raise ValueError(treatment)
                rec["occurrences"].append({
                    "old_fragment": "\n".join(old_lines),
                    "new_fragment": "\n".join(new_lines)})
            planned.append(rec)
        new_lines = []
        for i, line in enumerate(lines):
            new_lines.append(line_edits.get(i, line))
            new_lines.extend(insertions.get(i, []))
        doc_new_body[doc_id] = "\n".join(new_lines)
    # statuses: A/B/E other, D-auto exact, C hybrid, D/F per DF treatment
    review_by_key = {(r["doc_id"], r["kind"], r["text"]): r
                     for r in review["items"]}
    treat_c = {(r["doc_id"], r["kind"], r["text"]): r["treatment"]
               for r in hybrid["items"]}
    treat_df = {(r["doc_id"], r["kind"], r["text"]): r["treatment"]
                for r in planned}
    resolved = {}
    for c in ver["citations"]:
        key = (c["doc_id"], c["kind"], c["text"])
        r = review_by_key.get(key)
        if r is None:
            g = c["grade"]
        elif r["review_class"] in ("A", "B", "E"):
            g = "other_source"
        elif r["review_class"] == "D" and r.get("auto_fix"):
            g = "exact"
        elif r["review_class"] == "C":
            g = "exact" if treat_c.get(key) == "replace_original" else "other_source"
        elif key in treat_df:
            g = "exact" if treat_df[key] == "fix_original" else "other_source"
        else:
            g = c["grade"]
        resolved.setdefault(c["doc_id"], []).append(g)
    before = hybrid["new_doc_statuses"]
    after = {doc_id: doc_status(resolved.get(doc_id, [])) for doc_id in before}
    return planned, doc_new_body, before, after

def df_main(a):
    content = pathlib.Path(a.content)
    ver_path, review_path = pathlib.Path(a.verification), pathlib.Path(a.out)
    hybrid_path, df_path = pathlib.Path(a.hybrid_out), pathlib.Path(a.df_out)
    ver = json.loads(ver_path.read_text(encoding="utf-8"))
    review = json.loads(review_path.read_text(encoding="utf-8"))
    hybrid = json.loads(hybrid_path.read_text(encoding="utf-8"))
    rev = Reviewer(content)
    if df_path.exists():
        try:
            prev = json.loads(df_path.read_text(encoding="utf-8"))
        except Exception:
            prev = None
        if prev and prev.get("applied"):
            missing = []
            for rec in prev["items"]:
                body = rev.by_id[rec["doc_id"]]["body"]
                for occ in rec["occurrences"]:
                    probe = occ["new_fragment"].split("\n")[0][:70]
                    if probe and probe not in body:
                        missing.append(rec["doc_id"])
            if not missing:
                if prev.get("changed_docs"):
                    prev["applied_changed_docs"] = prev["changed_docs"]
                prev["changed_docs"] = 0
                prev["already_applied"] = len(prev["items"])
                df_path.write_text(json.dumps(prev, ensure_ascii=False,
                                              indent=1), encoding="utf-8")
                print("df already applied; changed=0 items", len(prev["items"]))
                return
    planned, doc_new_body, before, after = df_plan(rev, review, ver, hybrid)
    by_treat = collections.Counter(r["treatment"] for r in planned)
    occ = sum(len(r["occurrences"]) for r in planned)
    transitions = collections.Counter(
        f"{before[k]} -> {after[k]}" for k in before if before[k] != after[k])
    out = {"generated_by": "tools/review_citations.py --apply-df",
           "applied": False, "total_df": len(planned),
           "by_treatment": dict(by_treat), "occurrences": occ,
           "doc_status_before": dict(collections.Counter(before.values())),
           "doc_status_after": dict(collections.Counter(after.values())),
           "doc_transitions": dict(transitions),
           "new_doc_statuses": after, "items": planned}
    df_path.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print("df plan", len(planned), dict(by_treat), "occurrences", occ)
    print("doc_status before", out["doc_status_before"],
          "after", out["doc_status_after"], dict(transitions))
    if not a.write:
        print("dry-run only; add --write to apply")
        return
    manifest_path = df_path.parent / "pre-df-manifest.json"
    backup_dir = df_path.parent / "pre-df-backup"
    if not manifest_path.exists():
        manifest = []
        for doc_id in sorted(doc_new_body):
            d = rev.by_id[doc_id]
            rel = str(d["path"].relative_to(content))
            manifest.append({"id": doc_id, "path": rel,
                             "sha256": hashlib.sha256(
                                 d["raw"].encode()).hexdigest(),
                             "verification_status":
                                 d["fm"].get("verification_status")})
            dest = backup_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(d["raw"], encoding="utf-8")
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False,
                                            indent=1), encoding="utf-8")
        print("pre-df manifest+backup saved", len(manifest))
    changed_docs = []
    for doc_id, new_body in doc_new_body.items():
        d = rev.by_id[doc_id]
        text = "---\n" + d["fm_text"] + "\n---\n" + new_body
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        fm_text = re.sub(r"^verification_status:\s*.*$",
                         f"verification_status: {after[doc_id]}",
                         m.group(1), flags=re.M)
        text = "---\n" + fm_text + "\n---\n" + text[m.end():]
        if text != d["raw"]:
            d["path"].write_text(text, encoding="utf-8")
            changed_docs.append(doc_id)
    for d in rev.docs:
        if d["fm"]["type"] == "source" or d["fm"]["id"] in doc_new_body:
            continue
        if after.get(d["fm"]["id"]) != d["fm"].get("verification_status"):
            text = re.sub(r"^verification_status:\s*.*$",
                          f"verification_status: {after[d['fm']['id']]}",
                          d["raw"], count=1, flags=re.M)
            if text != d["raw"]:
                d["path"].write_text(text, encoding="utf-8")
                changed_docs.append(d["fm"]["id"])
    idx_path = content / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    idx_changed = 0
    for it in idx.get("entries", []):
        if it.get("id") in after and \
                it.get("verification_status") != after[it["id"]]:
            it["verification_status"] = after[it["id"]]; idx_changed += 1
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    treat = {(r["doc_id"], r["kind"], r["text"]): r for r in planned}
    ann = 0
    for c in ver["citations"]:
        rec = treat.get((c["doc_id"], c["kind"], c["text"]))
        if rec:
            fields = {"df_treatment": rec["treatment"], "df_resolved": True,
                      "review_resolved": True}
            if rec["anchors"]:
                fields["df_anchors"] = rec["anchors"]
            if rec["treatment"] == "variant_label":
                fields["df_category"] = "other_source/variant_text"
            if any(c.get(k) != v for k, v in fields.items()):
                c.update(fields); ann += 1
    ver_path.write_text(json.dumps(ver, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    for r in review["items"]:
        rec = treat.get((r["doc_id"], r["kind"], r["text"]))
        if rec and r["review_class"] in ("D", "F"):
            r["df_treatment"] = rec["treatment"]; r["df_resolved"] = True
            if rec["anchors"]:
                r["df_anchors"] = rec["anchors"]
            if rec.get("replacement"):
                r["df_replacement"] = rec["replacement"]
            if rec["treatment"] == "variant_label":
                r["df_category"] = "other_source/variant_text"
    review_path.write_text(json.dumps(review, ensure_ascii=False, indent=1),
                           encoding="utf-8")
    out["applied"] = True
    out["changed_docs"] = len(changed_docs)
    out["changed_doc_ids"] = sorted(changed_docs)
    out["index_changed"] = idx_changed
    df_path.write_text(json.dumps(out, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print(f"df applied: docs_changed={len(changed_docs)} "
          f"index_changed={idx_changed} annotated={ann}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--reclassify", action="store_true",
                    help="ignore previous citation-review.json and reclassify from scratch")
    ap.add_argument("--content", default=str(pathlib.Path(__file__).parent.parent / "content"))
    ap.add_argument("--verification", default=str(pathlib.Path(__file__).parent.parent / "stats" / "citation-verification.json"))
    ap.add_argument("--out", default=str(pathlib.Path(__file__).parent.parent / "stats" / "citation-review.json"))
    ap.add_argument("--apply-hybrid", action="store_true",
                    help="hybrid C-class handling (dry-run unless --write)")
    ap.add_argument("--hybrid-out", default=str(pathlib.Path(__file__).parent.parent / "stats" / "citation-hybrid.json"))
    ap.add_argument("--apply-df", action="store_true",
                    help="D-unfixed/F handling (dry-run unless --write)")
    ap.add_argument("--df-out", default=str(pathlib.Path(__file__).parent.parent / "stats" / "citation-df.json"))
    a = ap.parse_args()
    if a.apply_hybrid:
        hybrid_main(a)
        return
    if a.apply_df:
        df_main(a)
        return
    content = pathlib.Path(a.content); ver_path = pathlib.Path(a.verification); out_path = pathlib.Path(a.out)
    ver = json.loads(ver_path.read_text(encoding="utf-8"))
    rev = Reviewer(content)
    targets = [c for c in ver["citations"] if c["grade"] in ("paraphrase", "not_found")]
    # Idempotency: once a review has been written back (verification data
    # annotated), reuse its classifications instead of reclassifying text
    # that auto-fixes have already changed. Use --reclassify to redo.
    prev = {}
    if not a.reclassify and out_path.exists():
        try:
            prev = {(r["doc_id"], r["kind"], r["text"]): r
                    for r in json.loads(out_path.read_text(encoding="utf-8"))["items"]}
        except Exception:
            prev = {}
    results = []
    for c in targets:
        old = prev.get((c["doc_id"], c["kind"], c["text"]))
        if old and c.get("review_class") == old["review_class"]:
            r = dict(old)
            if r.get("auto_fix"):
                body = rev.by_id[r["doc_id"]]["body"]
                if body.count(r["auto_fix"]["before"]) == 0 and r["auto_fix"]["after"] in body:
                    r["auto_fix"] = {**r["auto_fix"], "already_applied": True}
            results.append(r)
        else:
            results.append(rev.classify(c))
    # already-applied D fixes: original text gone, corrected present
    for r in results:
        if r.get("auto_fix"):
            body = rev.by_id[r["doc_id"]]["body"]
            if body.count(r["auto_fix"]["before"]) == 0 and r["auto_fix"]["after"] in body:
                r["auto_fix"]["already_applied"] = True
    by_class = collections.Counter(r["review_class"] for r in results)
    by_sub = collections.Counter(f"{r['review_class']}:{r['subtype']}" for r in results)
    # resolved grades for status recomputation
    key = lambda r: (r["doc_id"], r["kind"], r["text"])
    review_by_key = {key(r): r for r in results}
    resolved = {}
    for c in ver["citations"]:
        r = review_by_key.get((c["doc_id"], c["kind"], c["text"]))
        if r is None:
            resolved.setdefault(c["doc_id"], []).append(c["grade"])
        elif r["review_class"] in ("A", "B", "E"):
            resolved.setdefault(c["doc_id"], []).append("other_source")
        elif r["review_class"] == "D" and r.get("auto_fix"):
            resolved.setdefault(c["doc_id"], []).append("exact")
        else:
            resolved.setdefault(c["doc_id"], []).append(c["grade"])  # C/D-unfixed/F block
    old_statuses = ver["doc_statuses"]
    new_statuses = {}
    for doc_id, old in old_statuses.items():
        new_statuses[doc_id] = doc_status(resolved.get(doc_id, []))
    transitions = collections.Counter(
        f"{old_statuses[k]} -> {new_statuses[k]}" for k in old_statuses
        if old_statuses[k] != new_statuses[k])
    out = {"generated_by": "tools/review_citations.py",
           "total_reviewed": len(results),
           "by_class": dict(sorted(by_class.items())),
           "by_subtype": dict(sorted(by_sub.items())),
           "auto_fix_count": sum(1 for r in results if r.get("auto_fix")),
           "doc_status_before": dict(collections.Counter(old_statuses.values())),
           "doc_status_after": dict(collections.Counter(new_statuses.values())),
           "doc_transitions": dict(transitions),
           "new_doc_statuses": new_statuses,
           "items": results}
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("reviewed", len(results), "by_class", dict(sorted(by_class.items())),
          "auto_fix", out["auto_fix_count"])
    print("doc_status before", out["doc_status_before"], "after", out["doc_status_after"])
    print("transitions", dict(transitions))
    if a.write:
        write_back(rev, ver, ver_path, results, new_statuses, content, out_path)

def write_back(rev, ver, ver_path, results, new_statuses, content, out_path):
    manifest_path = out_path.parent / "pre-review-manifest.json"
    if not manifest_path.exists():
        manifest = [{"id": d["fm"]["id"], "path": str(d["path"].relative_to(content)),
                     "sha256": hashlib.sha256(d["raw"].encode()).hexdigest(),
                     "verification_status": d["fm"].get("verification_status")}
                    for d in rev.docs if d["fm"]["type"] != "source"]
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        print("manifest saved", len(manifest))
    # annotate verification data (preserve original grade)
    by_key = {(r["doc_id"], r["kind"], r["text"]): r for r in results}
    ann = 0
    for c in ver["citations"]:
        r = by_key.get((c["doc_id"], c["kind"], c["text"]))
        if r:
            new_fields = {"review_class": r["review_class"], "review_subtype": r["subtype"],
                          "review_resolved": r["review_class"] in ("A", "B", "E")
                                             or bool(r.get("auto_fix"))}
            if any(c.get(k) != v for k, v in new_fields.items()):
                c.update(new_fields); ann += 1
    ver_path.write_text(json.dumps(ver, ensure_ascii=False, indent=1), encoding="utf-8")
    # apply D fixes + status write-back per doc
    fixes_by_doc = collections.defaultdict(list)
    for r in results:
        if r.get("auto_fix") and not r["auto_fix"].get("already_applied"):
            fixes_by_doc[r["doc_id"]].append(r["auto_fix"])
    changed = fixed = 0
    for d in rev.docs:
        if d["fm"]["type"] == "source": continue
        text = d["raw"]
        for fx in fixes_by_doc.get(d["fm"]["id"], []):
            if text.count(fx["before"]) == 1:
                text = text.replace(fx["before"], fx["after"], 1); fixed += 1
        new = new_statuses[d["fm"]["id"]]
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        fm_text = m.group(1)
        if re.search(r"^verification_status:", fm_text, re.M):
            new_fm = re.sub(r"^verification_status:\s*.*$",
                            f"verification_status: {new}", fm_text, flags=re.M)
        else:
            new_fm = fm_text + f"\nverification_status: {new}"
        text = "---\n" + new_fm + "\n---\n" + text[m.end():]
        if text != d["raw"]:
            d["path"].write_text(text, encoding="utf-8"); changed += 1
    idx_path = content / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    idx_changed = 0
    for it in idx.get("entries", []):
        if it.get("id") in new_statuses and it.get("verification_status") != new_statuses[it["id"]]:
            it["verification_status"] = new_statuses[it["id"]]; idx_changed += 1
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"write: annotated={ann} fixes_applied={fixed} docs_changed={changed} index_changed={idx_changed}")

if __name__ == "__main__":
    main()
