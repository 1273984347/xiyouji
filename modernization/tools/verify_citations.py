#!/usr/bin/env python3
"""Citation verification pipeline for normalized xiyouji content.

Stage1 extract candidate quotes; Stage2 compare vs source text grading
exact/near/paraphrase/not_found/other_source; Stage3 (--write) write back
document verification_status. Dry-run by default.
"""
import argparse, collections, difflib, hashlib, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from align_citations import normalize, load_docs, load_sources, extract_quotes, segments, Matcher, grams
import yaml

OTHER_HINTS = ("《论语》","《道德经》","《庄子》","《孟子》","《诗经》","《红楼梦》","《水浒","《三国","《金瓶梅》",
 "《聊斋","《史记》","《汉书》","《周易》","《易经》","《心经》","《金刚经》","《华严","《法华","《楞严",
 "《坛经》","《传习录》","鲁迅","胡适","王阳明","朱熹","程颐","老子曰","孔子曰","孟子曰","庄子曰",
 "佛经云","经云","偈曰","古人云","俗话说","谚语","现代","心理学","哲学家","学者","研究者","译者")
FICTION_HINTS = ("文学演绎","原创虚构","再创作","不构成原著")
ORIG_HINTS = ("原文","原著","书中写道","书中说","文中写道","回目","诗曰","词曰","赋曰","有诗为证","有词为证")

def context(body, pos, span=120):
    return body[max(0,pos-span):pos+span].replace("\n"," ")

META_RE=re.compile(r"W\d{2,}|git |Batch|line\s*\d|理论框架|关联说明|来源：|基于.+素材|深化专题（|溯源|回填|扩容|主题类别|生成来源|核验状态|数据指标|导航：|关联：|框架|核心命题|本类收录|本专题|\*\*")
def clean_quote(t):
    t=re.split(r"——|—{2,}",t)[0]
    t=re.sub(r"[（(]line\s*\d+[^）)]*[）)]","",t)
    t=re.sub(r"[（(]第\s*\d+\s*回[）)]\s*$","",t.strip())
    return t.strip(" \t\">")
def extract_all(docs):
    from align_citations import LABELED_RE, META_HINTS
    cands=[]
    for d in docs:
        fm=d["fm"]
        if fm["type"]=="source": continue
        body=d["body"]; raw=[]
        for m in LABELED_RE.finditer(body):
            raw.append({"text":m.group(2).strip(),"kind":"labeled","claimed":int(m.group(1)),"pos":m.start()})
        for pat,kind in ((r"“([^”]{4,2000})”","curly"),(r"「([^」]{4,2000})」","corner")):
            for m in re.finditer(pat,body):
                raw.append({"text":m.group(1).strip(),"kind":kind,"claimed":None,"pos":m.start()})
        # joined consecutive blockquote lines
        lines=body.split("\n"); pos=0; buf=[]; bufpos=0
        def flush():
            if buf:
                line="".join(buf).strip()
                if len(line)>=10 and not META_RE.search(line) and not any(h in line for h in META_HINTS) \
                   and "原文引文" not in line and not line.startswith(("#","-","|","[")):
                    raw.append({"text":line,"kind":"blockquote","claimed":None,"pos":bufpos})
            buf.clear()
        for ln in lines:
            m=re.match(r"^>\s?(.*)$",ln)
            if m and m.group(1).strip() and not m.group(1).strip().startswith(">"):
                if not buf: bufpos=pos
                buf.append(m.group(1).strip())
            else: flush()
            pos+=len(ln)+1
        flush()
        seen=set()
        for q in sorted(raw,key=lambda x:(x["kind"]!="labeled",x["pos"])):
            q["text"]=clean_quote(q["text"]); n=normalize(q["text"])
            if len(n)<6 or n in seen: continue
            seen.add(n); q["norm"]=n
            ctx=context(body,q["pos"]); pre=body[max(0,q["pos"]-800):q["pos"]]
            lh=pre.rfind("\n#")
            fiction=any(h in pre[lh:] for h in FICTION_HINTS) if lh>=0 else any(h in pre for h in FICTION_HINTS)
            cands.append({"doc_id":fm["id"],"doc_type":fm["type"],
                "path":str(d["path"].relative_to(d["path"].parents[1])),"kind":q["kind"],
                "claimed_chapter":q.get("claimed"),"text":q["text"],"norm":n,"context":ctx,
                "fiction_section":bool(fiction)})
    return cands

def best_fuzzy(matcher, norm, chapters=None):
    # candidate paras via 4-gram index built on fly from gram6 keys is costly;
    # use matcher.fuzzy over claimed/all chapters but cap: if chapters None use
    # exact-segment candidate chapters first, else all (100 ch, paras ~6k) ok per quote? too slow.
    # Instead score via 6-gram candidate paras.
    cand=collections.Counter()
    for g in grams(norm,6):
        for key in matcher.gram6.get(g,()): cand[key]+=1
    if chapters:
        cand=collections.Counter({k:v for k,v in cand.items() if k[0] in chapters})
    qg=grams(norm,4)
    scored=[]
    for (ch,para),_ in cand.most_common(60):
        pg=grams(matcher.para_norm[(ch,para)]["norm"],4)
        if qg and pg:
            scored.append((len(qg&pg)/len(qg), ch, para))
    scored.sort(reverse=True)
    return scored[:3]

def grade(c, matcher):
    norm=c["norm"]; text=c["text"]
    segs=segments(norm,text)
    # exact full
    hits=matcher.exact(norm) if len(norm)>=6 else []
    seg_hits={}
    for s in segs:
        for h in matcher.exact(s): seg_hits.setdefault(h,[]).append(s)
    # coverage: longest exact segment / norm; segments exact in same para
    best_cov=0; best_para=None
    for h,ss in seg_hits.items():
        covered=[False]*len(norm)
        for seg in set(ss):
            start=0
            while True:
                i=norm.find(seg,start)
                if i<0: break
                for j in range(i,i+len(seg)): covered[j]=True
                start=i+1
        cov=sum(covered)/max(len(norm),1)
        if cov>best_cov: best_cov,best_para=cov,h
    # global coverage: segments exact anywhere (quote spanning paragraphs)
    covered=[False]*len(norm); seg_chapters=set()
    for h,ss in seg_hits.items():
        seg_chapters.add(h[0])
        for seg in set(ss):
            start=0
            while True:
                i=norm.find(seg,start)
                if i<0: break
                for j in range(i,i+len(seg)): covered[j]=True
                start=i+1
    global_cov=sum(covered)/max(len(norm),1)
    fuzzy=[] if hits else best_fuzzy(matcher,norm,[c["claimed_chapter"]] if c["claimed_chapter"] else None)
    fscore=fuzzy[0][0] if fuzzy else 0
    fpara=(fuzzy[0][1],fuzzy[0][2]) if fuzzy else None
    ctx=c["context"]
    other_hint=any(h in ctx for h in OTHER_HINTS)
    orig_hint=c["kind"]=="labeled" or any(h in ctx for h in ORIG_HINTS)
    # decide
    if hits:
        g,para,score="exact",hits[0],1.0
    elif global_cov>=0.95 and best_para:
        g,para,score="exact",best_para,round(global_cov,3)
    elif max(best_cov,global_cov)>=0.78 and best_para:
        g,para,score="near",best_para,round(max(best_cov,global_cov),3)
    elif fscore>=0.78 and fpara:
        g,para,score="near",fpara,round(fscore,3)
    elif fscore>=0.45 and fpara:
        g,para,score="paraphrase",fpara,round(fscore,3)
    elif best_cov>=0.45 and best_para:
        g,para,score="paraphrase",best_para,round(best_cov,3)
    elif c["fiction_section"] or other_hint:
        g,para,score="other_source",None,round(max(fscore,best_cov),3)
    elif (orig_hint or c["kind"]=="blockquote") and len(norm)>=12 and sum(1 for ch in text if '\u4e00'<=ch<='\u9fff')/max(len(text),1)>0.6:
        g,para,score="not_found",fpara,round(max(fscore,best_cov),3)
    else:
        # unmarked short quote with no match: likely term/emphasis/modern, not a source citation
        g,para,score="other_source",None,round(max(fscore,best_cov),3)
    # near difference type
    diff=None
    if g=="near" and para:
        src=matcher.para_norm[para]["norm"]
        i=src.find(norm[:12]) if len(norm)>=12 else -1
        snippet=src[max(0,i-5):i+len(norm)+10] if i>=0 else src[:len(norm)+20]
        ratio=difflib.SequenceMatcher(None,norm,snippet).ratio()
        if "…" in text or "..." in text: diff="ellipsis_omission"
        elif ratio>0.92: diff="variant_or_punct"
        elif len(norm)>len(snippet): diff="quote_longer_than_para"
        else: diff="word_substitution"
    return {**{k:c[k] for k in ("doc_id","doc_type","path","kind","claimed_chapter","text","fiction_section")},
            "grade":g,"score":score,
            "match_chapter":para[0] if para else None,"match_paragraph":para[1] if para else None,
            "match_anchor":f"source-{para[0]:03d}#p{para[1]:03d}" if para else None,
            "diff_type":diff,"other_hint":other_hint,"orig_hint":bool(orig_hint)}

def doc_status(grades):
    gs=[g for g in grades if g!="other_source"]
    if not gs: return "no_citations"
    if any(g in ("paraphrase","not_found") for g in gs): return "needs_review"
    if any(g=="near" for g in gs): return "verified_with_variants"
    return "verified"

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--write",action="store_true")
    ap.add_argument("--content",default=str(pathlib.Path(__file__).parent.parent/"content"))
    ap.add_argument("--out",default=str(pathlib.Path(__file__).parent.parent/"citation-verification.json"))
    a=ap.parse_args(); content=pathlib.Path(a.content)
    docs=load_docs(content); sources=load_sources(docs); matcher=Matcher(sources)
    cands=extract_all(docs)
    stage1={"docs_scanned":len([d for d in docs if d["fm"]["type"]!="source"]),
            "candidates":len(cands),
            "by_kind":dict(collections.Counter(c["kind"] for c in cands)),
            "by_doc_type":dict(collections.Counter(c["doc_type"] for c in cands)),
            "fiction_section":sum(c["fiction_section"] for c in cands)}
    pathlib.Path(a.out).with_name("citation-extraction-stats.json").write_text(
        json.dumps(stage1,ensure_ascii=False,indent=1),encoding="utf-8")
    print("stage1",json.dumps(stage1,ensure_ascii=False))
    results=[grade(c,matcher) for c in cands]
    by_grade=collections.Counter(r["grade"] for r in results)
    by_doc=collections.defaultdict(list)
    for r in results: by_doc[r["doc_id"]].append(r["grade"])
    statuses={}
    for d in docs:
        if d["fm"]["type"]=="source": continue
        statuses[d["fm"]["id"]]=doc_status(by_doc.get(d["fm"]["id"],[]))
    out={"generated_by":"tools/verify_citations.py","stage1":stage1,
         "by_grade":dict(by_grade),
         "by_kind_grade":{k:dict(collections.Counter(r["grade"] for r in results if r["kind"]==k)) for k in set(r["kind"] for r in results)},
         "doc_status_counts":dict(collections.Counter(statuses.values())),
         "near_diff_types":dict(collections.Counter(r["diff_type"] for r in results if r["grade"]=="near")),
         "doc_statuses":statuses,"citations":results}
    pathlib.Path(a.out).write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
    print("stage2 by_grade",dict(by_grade),"doc_status",dict(collections.Counter(statuses.values())),
          "near_diff",out["near_diff_types"])
    if a.write:
        write_back(docs,statuses,content,pathlib.Path(a.out))

def write_back(docs,statuses,content,out_path):
    manifest=[]
    for d in docs:
        if d["fm"]["type"]=="source": continue
        manifest.append({"id":d["fm"]["id"],"path":str(d["path"].relative_to(content)),
                         "sha256":hashlib.sha256(d["raw"].encode()).hexdigest(),
                         "verification_status_prev":d["fm"].get("verification_status")})
    (out_path.parent/"pre-verification-manifest.json").write_text(
        json.dumps(manifest,ensure_ascii=False,indent=1),encoding="utf-8")
    changed=0
    for d in docs:
        if d["fm"]["type"]=="source": continue
        new=statuses[d["fm"]["id"]]
        fm_text=d["fm_text"]
        if re.search(r"^verification_status_prev:",fm_text,re.M):
            prev=re.search(r"^verification_status_prev:\s*(.*)$",fm_text,re.M).group(1)
            new_fm=re.sub(r"^verification_status:\s*.*$",f"verification_status: {new}",fm_text,flags=re.M)
        else:
            prev=d["fm"].get("verification_status")
            prev_s="null" if prev is None else str(prev)
            if re.search(r"^verification_status:",fm_text,re.M):
                new_fm=re.sub(r"^verification_status:\s*.*$",
                    f"verification_status: {new}\nverification_status_prev: {prev_s}",fm_text,flags=re.M)
            else:
                new_fm=fm_text+f"\nverification_status: {new}\nverification_status_prev: {prev_s}"
        text="---\n"+new_fm+"\n---\n"+d["body"]
        if text!=d["raw"]:
            d["path"].write_text(text,encoding="utf-8"); changed+=1
    idx_path=content/"index.json"; idx=json.loads(idx_path.read_text(encoding="utf-8"))
    items=idx.get("entries",idx.get("items",[])) if isinstance(idx,dict) else idx
    for it in items:
        if it.get("id") in statuses:
            it["verification_status_prev"]=it.get("verification_status_prev",it.get("verification_status"))
            it["verification_status"]=statuses[it["id"]]
    idx_path.write_text(json.dumps(idx,ensure_ascii=False,indent=1),encoding="utf-8")
    print("stage3 wrote docs changed",changed,"index items",len(items))

if __name__=="__main__": main()
