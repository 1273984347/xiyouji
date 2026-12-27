#!/usr/bin/env python3
"""Normalize xiyouji core content into a clean content package.

Static read-only transform of the local shallow clone. Does not run any
code from the source repository. See content/README.md for the spec.
"""
import collections
import hashlib
import json
import pathlib
import re
import sys

import yaml
from link_relocation import relocate_target

REPO = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()          # .../content
STATS_PATH = pathlib.Path(sys.argv[3]).resolve()   # stats json

# section dir -> (output subdir, type, id prefix, category label)
SECTIONS = [
    ("docs/01-全书逐回解读", "chapters", "chapter", "chapter", "逐回解读"),
    ("docs/02-人物深度分析", "characters", "character", "character", "人物分析"),
    ("docs/03-主题与情节专题", "topics", "topic", "topic", "主题专题"),
    ("docs/04-文化与历史背景", "topics", "topic", "culture", "文化背景"),
    ("docs/05-诗词歌赋", "topics", "topic", "poetry", "诗词歌赋"),
    ("docs/06-个人随笔", "topics", "essay", "essay", "个人随笔"),
    ("docs/07-学以致用", "topics", "topic", "applied", "学以致用"),
    ("docs/08-提升认知", "topics", "topic", "cognition", "提升认知"),
    ("docs/09-精神塑造", "topics", "topic", "spirit", "精神塑造"),
]
# reader-facing guide files from docs/00 (process docs excluded, see report)
GUIDE_FILES = ["阅读指南.md", "术语表.md", "缘起总纲-取经是训练.md", "项目说明.md"]
REFERENCE_DIR = "source/引用与网络解读"
SKIP_NAMES = {"README.md", "INDEX.md", ".gitkeep"}

LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
CHAPTER_META_RE = re.compile(r"<!--\s*chapter-meta:\s*(\{.*?\})\s*-->", re.S)
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.M)


def read_text(p):
    raw = p.read_bytes()
    try:
        return raw.decode("utf-8"), False
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), True


def first_heading(text):
    m = H1_RE.search(text)
    return m.group(1).strip() if m else None


def blockquote_field(text, names):
    for name in names:
        m = re.search(rf"^>?\s*{re.escape(name)}[：:]\s*(.+?)\s*$", text, re.M)
        if m:
            return m.group(1).strip()
    return None


def clean_md(s):
    s = LINK_RE.sub(r"\2", s)
    s = re.sub(r"[*_`#>]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def extract_summary(text, is_chapter):
    body = text
    if is_chapter:
        m = re.search(r"^##\s*剧情梗概\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
        if m:
            body = m.group(1)
    for block in re.split(r"\n\s*\n", body):
        b = block.strip()
        if not b or b.startswith(("#", ">", "|", "-", "*", "```", "<!--")):
            continue
        if re.match(r"^\d+[.、]", b):
            continue
        s = clean_md(b)
        if len(s) >= 20:
            return (s[:180] + "…") if len(s) > 180 else s
    return None


def chapter_refs(text):
    refs = set()
    for a, b in re.findall(r"第\s*(\d{1,3})\s*[-–—~]\s*(\d{1,3})\s*回", text):
        a, b = int(a), int(b)
        if 1 <= a <= b <= 100 and b - a <= 100:
            refs.update(range(a, b + 1))
    for n in re.findall(r"第\s*(\d{1,3})\s*回", text):
        n = int(n)
        if 1 <= n <= 100:
            refs.add(n)
    return sorted(refs)


def mentions(text, names, min_count=3, cap=12):
    scored = []
    for name in names:
        c = text.count(name)
        if c >= min_count:
            scored.append((-c, name))
    return [n for _, n in sorted(scored)][:cap]


# ---------- collect ----------
docs = []          # dicts with src path + assignment
excluded = collections.Counter()

def collect(src_dir, out_sub, typ, prefix, category, only=None):
    d = REPO / src_dir
    files = sorted([p for p in d.rglob("*.md")], key=lambda p: p.name)
    n = 0
    for p in files:
        if p.name in SKIP_NAMES:
            excluded[f"{src_dir}/{p.name}"] += 1
            continue
        if only is not None and p.name not in only:
            excluded[f"{src_dir} (process doc)"] += 1
            continue
        n += 1
        if typ == "chapter":
            m = re.search(r"第(\d{3})回", p.name)
            num = int(m.group(1)) if m else n
            doc_id = f"chapter-{num:03d}"
        else:
            doc_id = f"{prefix}-{n:03d}"
        docs.append(dict(src=p, out_sub=out_sub, type=typ, prefix=prefix,
                         category=category, id=doc_id, seq=n))

for args in SECTIONS:
    collect(*args)
collect("docs/00-导读", "topics", "guide", "guide", "导读", only=set(GUIDE_FILES))
collect(REFERENCE_DIR, "topics", "reference", "reference", "引用与网络解读")

# source texts
source_docs = []
for p in sorted((REPO / "source/原文/分回").glob("第*.md")):
    num = int(re.search(r"第(\d{3})回", p.name).group(1))
    source_docs.append(dict(src=p, type="source", id=f"source-{num:03d}",
                            chapter_no=num, category="原文"))
for p in sorted((REPO / "source/原文/shendu").glob("SD*.md")):
    num = int(re.search(r"SD(\d{3})", p.name).group(1))
    source_docs.append(dict(src=p, type="deep_reading", id=f"deep-reading-{num:03d}",
                            chapter_no=None, category="深读"))

all_docs = docs + source_docs
for d in all_docs:
    sub = d.get("out_sub", "source")
    d["out_rel"] = f"{sub}/{d['id']}.md"
    d["original_path"] = str(d["src"].relative_to(REPO))

path_map = {str(d["src"].resolve()): d for d in all_docs}

# entities for mention extraction
def entity_names(rel):
    data = json.loads((REPO / rel).read_text(encoding="utf-8"))
    return [e["name"] for e in data.get("entities", []) if e.get("name")]

CHAR_NAMES = entity_names("dataset/entities/characters.json")
LOC_NAMES = entity_names("dataset/entities/locations.json")
chapters_meta = {c["num"]: c for c in
                 json.loads((REPO / "dataset/chapters-metadata.json")
                            .read_text(encoding="utf-8"))["chapters"]}

stats = dict(
    field_present=collections.Counter(), field_total=collections.Counter(),
    links=collections.Counter(), broken_link_examples=[],
    verification=collections.Counter(), track=collections.Counter(),
    issues=[], encoding_errors=0, missing_h1=[], small_files=[],
)
hashes = collections.defaultdict(list)
titles = collections.defaultdict(list)
index_entries = []

FIELDS = ["id", "type", "title", "slug", "category", "chapter_no", "summary",
          "tags", "characters", "places", "chapter_refs", "source_refs",
          "related", "verification_status", "original_path", "word_count",
          "updated"]

def rewrite_links(text, doc):
    related = []
    def repl(m):
        bang, label, target = m.groups()
        if target.startswith(("http://", "https://", "mailto:")):
            stats["links"]["external"] += 1
            return m.group(0)
        if target.startswith("#"):
            stats["links"]["anchor"] += 1
            return m.group(0)
        path_part, _, frag = target.partition("#")
        if not path_part.endswith(".md"):
            kind = "site_html" if "/site/" in path_part or path_part.startswith("../../site/") else "non_md"
            stats["links"][kind] += 1
            new_target, ok = relocate_target(target, doc["src"], doc["out_rel"], REPO, OUT)
            return f"{bang}[{label}]({new_target})" if ok else m.group(0)
        resolved = (doc["src"].parent / path_part).resolve()
        hit = path_map.get(str(resolved))
        if hit is None:
            # 目标存在于源仓库但不属于内容包（如 CHANGELOG.md / scripts/*.py）：
            # 与上方非 .md 链接同一根因，按输出目录重定位，禁止原样保留。
            new_target, ok = relocate_target(target, doc["src"], doc["out_rel"], REPO, OUT)
            if ok:
                stats["links"]["resolved"] += 1
                return f"{bang}[{label}]({new_target})"
            stats["links"]["broken_excluded" if resolved.exists() else "broken_missing"] += 1
            if len(stats["broken_link_examples"]) < 40:
                stats["broken_link_examples"].append(
                    {"from": doc["original_path"], "target": target})
            return m.group(0)
        stats["links"]["resolved"] += 1
        if hit["id"] != doc["id"] and hit["id"] not in related:
            related.append(hit["id"])
        # relative path from this doc's output dir to target output path
        src_dir = pathlib.PurePosixPath(doc["out_rel"]).parent
        tgt = pathlib.PurePosixPath(hit["out_rel"])
        rel = tgt.name if src_dir == tgt.parent else f"../{hit['out_rel']}"
        if frag:
            rel += f"#{frag}"
        return f"{bang}[{label}]({rel})"
    return LINK_RE.sub(repl, text), related


def add_paragraph_anchors(text):
    """Insert <!-- pNNN --> before each paragraph block (source texts)."""
    blocks = re.split(r"(\n\s*\n)", text.strip())
    out, count = [], 0
    for block in blocks:
        if re.fullmatch(r"\n\s*\n", block) or not block.strip():
            out.append(block)
            continue
        if block.lstrip().startswith("#"):
            out.append(block)
            continue
        count += 1
        out.append(f"<!-- p{count:03d} -->\n{block}")
    return "".join(out), count


for doc in all_docs:
    text, enc_err = read_text(doc["src"])
    if enc_err:
        stats["encoding_errors"] += 1
        stats["issues"].append({"severity": "high", "kind": "encoding",
                                 "path": doc["original_path"]})
    title = first_heading(text)
    if not title:
        stats["missing_h1"].append(doc["original_path"])
        title = doc["src"].stem
    titles[title].append(doc["id"])
    body_hash = hashlib.sha256(
        re.sub(r"\s+", "", text).encode()).hexdigest()
    hashes[body_hash].append(doc["id"])
    if len(text) < 500:
        stats["small_files"].append(
            {"id": doc["id"], "chars": len(text), "path": doc["original_path"]})

    meta = {}
    m = CHAPTER_META_RE.search(text)
    if m:
        try:
            meta = json.loads(m.group(1))
        except json.JSONDecodeError:
            stats["issues"].append({"severity": "medium",
                                     "kind": "chapter-meta unparsable",
                                     "path": doc["original_path"]})
    is_chapter = doc["type"] == "chapter"
    chapter_no = doc.get("chapter_no")
    if is_chapter:
        chapter_no = meta.get("num") or int(doc["id"].split("-")[1])
    if doc["type"] == "deep_reading":
        mm = re.search(r"推测对应原著回号:\s*第(\d+)回", text)
        chapter_no = int(mm.group(1)) if mm else None

    track = blockquote_field(text, ["轨标"])
    category_detail = blockquote_field(text, ["人物类别", "主题类别"])
    verification = blockquote_field(text, ["核验状态"])
    if verification:
        stats["verification"][verification] += 1
    if track:
        stats["track"][track] += 1

    refs = chapter_refs(text)
    if is_chapter:
        characters = meta.get("main_characters") or mentions(text, CHAR_NAMES)
        places = meta.get("locations") or mentions(text, LOC_NAMES)
    elif doc["type"] == "character":
        self_name = doc["src"].stem
        characters = [self_name] + [c for c in mentions(text, CHAR_NAMES)
                                    if c != self_name][:11]
        places = mentions(text, LOC_NAMES)
    else:
        characters = mentions(text, CHAR_NAMES)
        places = mentions(text, LOC_NAMES)

    if doc["type"] in ("chapter", "deep_reading") and chapter_no:
        source_refs = [{"chapter_no": chapter_no,
                        "anchor": f"source-{chapter_no:03d}",
                        "paragraph": None}]
    elif refs and doc["type"] not in ("source",):
        source_refs = [{"chapter_no": r, "anchor": f"source-{r:03d}",
                        "paragraph": None} for r in refs]
    else:
        source_refs = []

    tags = [doc["category"]]
    if track:
        tags.append(track)
    if category_detail:
        tags += [t.strip() for t in re.split(r"[·/、]", category_detail)
                 if t.strip()]

    body = CHAPTER_META_RE.sub("", text).strip() + "\n"
    paragraph_count = None
    if doc["type"] == "source":
        body, paragraph_count = add_paragraph_anchors(body)
        body += "\n"
    body, related = rewrite_links(body, doc)

    fm = {
        "id": doc["id"],
        "type": doc["type"],
        "title": title,
        "slug": doc["id"],
        "category": doc["category"],
        "chapter_no": chapter_no,
        "summary": None if doc["type"] == "source" else extract_summary(text, is_chapter),
        "tags": tags,
        "characters": characters,
        "places": places,
        "chapter_refs": refs,
        "source_refs": source_refs,
        "related": related,
        "verification_status": verification,
        "original_path": doc["original_path"],
        "word_count": len(re.sub(r"\s", "", text)),
        "updated": None,
    }
    if category_detail:
        fm["category_detail"] = category_detail
    if track:
        fm["track"] = track
    provenance = blockquote_field(text, ["生成来源", "出处"])
    if provenance:
        fm["provenance"] = provenance
    if is_chapter and chapter_no in chapters_meta:
        cm = chapters_meta[chapter_no]
        fm["couplet"] = cm.get("couplet")
    if paragraph_count is not None:
        fm["paragraph_count"] = paragraph_count

    for f in FIELDS:
        stats["field_total"][f] += 1
        v = fm.get(f)
        if v not in (None, "", []):
            stats["field_present"][f] += 1

    out_path = OUT / doc["out_rel"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(fm, allow_unicode=True, sort_keys=False,
                             width=1000)
    out_path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")

    index_entries.append({
        "id": doc["id"], "type": doc["type"], "title": title,
        "path": doc["out_rel"], "category": doc["category"],
        "chapter_no": chapter_no, "summary": fm["summary"],
        "characters": characters, "places": places,
        "chapter_refs": refs, "related": related,
        "original_path": doc["original_path"],
    })

# ---------- dataset ----------
def infer_schema(value, depth=0):
    if isinstance(value, dict):
        return {"type": "object",
                "properties": {k: infer_schema(v, depth + 1)
                               for k, v in list(value.items())[:50]},
                "required": sorted(value.keys())}
    if isinstance(value, list):
        if not value or depth >= 4:
            return {"type": "array", "items": {}}
        merged = infer_schema(value[0], depth + 1)
        for item in value[1:]:
            merged = merge_schema(merged, infer_schema(item, depth + 1))
        return {"type": "array", "items": merged}
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if value is None:
        return {"type": "null"}
    return {"type": "string"}

def merge_schema(a, b):
    if a == b:
        return a
    if not a:
        return b
    if not b:
        return a
    ta, tb = a.get("type"), b.get("type")
    if ta == "object" and tb == "object":
        props = {}
        for k in set(a["properties"]) | set(b["properties"]):
            if k in a["properties"] and k in b["properties"]:
                props[k] = merge_schema(a["properties"][k], b["properties"][k])
            else:
                props[k] = a["properties"].get(k) or b["properties"][k]
        return {"type": "object", "properties": props,
                "required": sorted(set(a["required"]) & set(b["required"]))}
    if ta == "array" and tb == "array":
        return {"type": "array",
                "items": merge_schema(a.get("items", {}), b.get("items", {}))}
    types = set()
    for t in (ta, tb):
        types.update(t if isinstance(t, list) else [t])
    if "number" in types:
        types.discard("integer")
    types.discard(None)
    if not types:
        return {}
    return {"type": sorted(types)[0] if len(types) == 1 else sorted(types)}

dataset_entries = []
ds_out = OUT / "dataset"
(ds_out / "_schemas").mkdir(parents=True, exist_ok=True)
for p in sorted((REPO / "dataset").rglob("*.json")):
    rel = p.relative_to(REPO / "dataset")
    slug = str(rel.with_suffix("")).replace("/", "-")
    if p.name == "text-search.json":
        dataset_entries.append({
            "id": f"dataset-{slug}", "type": "dataset", "title": slug,
            "path": None, "status": "excluded-generated",
            "note": "搜索索引生成产物，构建时再生，不进内容包",
            "original_path": str(p.relative_to(REPO)),
            "size_bytes": p.stat().st_size})
        continue
    data = json.loads(p.read_text(encoding="utf-8"))
    dest = ds_out / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "title": slug, **infer_schema(data)}
    schema_path = ds_out / "_schemas" / f"{slug}.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text(
        json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    title = None
    if isinstance(data, dict):
        title = data.get("title") or (data.get("meta") or {}).get("title")
    entry = {"id": f"dataset-{slug}", "type": "dataset",
             "title": title or slug, "path": f"dataset/{rel}",
             "schema": f"dataset/_schemas/{slug}.schema.json",
             "status": "included",
             "deprecated": bool(isinstance(data, dict)
                                and data.get("deprecated")),
             "top_level_keys": sorted(data.keys())
             if isinstance(data, dict) else None,
             "original_path": str(p.relative_to(REPO)),
             "size_bytes": dest.stat().st_size}
    dataset_entries.append(entry)
    index_entries.append({k: entry[k] for k in
                          ("id", "type", "title", "path", "original_path")})

(ds_out / "catalog.json").write_text(
    json.dumps({"datasets": dataset_entries}, ensure_ascii=False, indent=2)
    + "\n", encoding="utf-8")

# ---------- index + stats ----------
index = {
    "name": "xiyouji-content",
    "version": 1,
    "generated_from": "1273984347/xiyouji (local shallow clone, read-only)",
    "counts": dict(collections.Counter(e["type"] for e in index_entries)),
    "entries": sorted(index_entries, key=lambda e: e["id"]),
}
(OUT / "index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

dup_titles = {t: ids for t, ids in titles.items() if len(ids) > 1}
dup_bodies = [ids for ids in hashes.values() if len(ids) > 1]
out_files = [p for p in OUT.rglob("*") if p.is_file()]
stats_out = {
    "counts_by_type": dict(collections.Counter(d["type"] for d in all_docs)),
    "total_docs": len(all_docs),
    "dataset_included": sum(1 for e in dataset_entries
                            if e["status"] == "included"),
    "dataset_excluded": [e["id"] for e in dataset_entries
                         if e["status"] != "included"],
    "output_files": len(out_files),
    "output_bytes": sum(p.stat().st_size for p in out_files),
    "field_coverage": {f: {"present": stats["field_present"][f],
                           "total": stats["field_total"][f]}
                       for f in FIELDS},
    "links": dict(stats["links"]),
    "broken_link_examples": stats["broken_link_examples"],
    "verification": dict(stats["verification"]),
    "track": dict(stats["track"]),
    "encoding_errors": stats["encoding_errors"],
    "missing_h1": stats["missing_h1"],
    "small_files": stats["small_files"],
    "duplicate_titles": dup_titles,
    "duplicate_bodies": dup_bodies,
    "excluded": dict(excluded),
    "issues": stats["issues"],
    "chapter_numbers": sorted(d.get("chapter_no") or
                              int(d["id"].split("-")[1])
                              for d in docs if d["type"] == "chapter"),
    "source_chapter_numbers": sorted(d["chapter_no"] for d in source_docs
                                     if d["type"] == "source"),
}
STATS_PATH.write_text(json.dumps(stats_out, ensure_ascii=False, indent=2),
                      encoding="utf-8")
print(json.dumps({k: stats_out[k] for k in
                  ("counts_by_type", "total_docs", "output_files",
                   "output_bytes", "links")}, ensure_ascii=False))
