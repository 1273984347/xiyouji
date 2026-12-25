#!/usr/bin/env python3
"""Validate the normalized xiyouji content package (content/)."""
import collections
import json
import pathlib
import re
import sys

import yaml
from jsonschema import Draft202012Validator

CONTENT = pathlib.Path(sys.argv[1]).resolve()
errors, warnings = [], []
ids = {}
link_stats = collections.Counter()

md_files = sorted(p for p in CONTENT.rglob("*.md") if p.name != "README.md")
for p in md_files:
    text = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{p}: missing frontmatter")
        continue
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        errors.append(f"{p}: bad YAML {e}")
        continue
    for field in ("id", "type", "title", "slug", "category",
                  "original_path", "word_count"):
        if fm.get(field) in (None, ""):
            errors.append(f"{p}: missing {field}")
    if fm["id"] in ids:
        errors.append(f"duplicate id {fm['id']}: {ids[fm['id']]} / {p}")
    ids[fm["id"]] = p
    if fm["slug"] != fm["id"] or p.stem != fm["id"]:
        errors.append(f"{p}: slug/filename/id mismatch")
    if fm["type"] == "source":
        anchors = [int(a) for a in re.findall(r"<!-- p(\d{3}) -->", text)]
        if anchors != list(range(1, len(anchors) + 1)):
            errors.append(f"{p}: paragraph anchors not sequential")
        if fm.get("paragraph_count") != len(anchors):
            errors.append(f"{p}: paragraph_count mismatch")
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith(("http", "mailto:", "#")):
            continue
        path_part = target.split("#")[0]
        if not path_part.endswith(".md"):
            link_stats["non_md"] += 1
            continue
        if (p.parent / path_part).resolve().exists():
            link_stats["resolved"] += 1
        else:
            link_stats["broken"] += 1

index = json.loads((CONTENT / "index.json").read_text(encoding="utf-8"))
index_ids = [e["id"] for e in index["entries"]]
if len(index_ids) != len(set(index_ids)):
    errors.append("index.json: duplicate ids")
for e in index["entries"]:
    if e["path"] and not (CONTENT / e["path"]).exists():
        errors.append(f"index.json: missing file {e['path']}")
md_ids = set(ids)
index_md_ids = {e["id"] for e in index["entries"] if e["type"] != "dataset"}
if md_ids != index_md_ids:
    errors.append(f"index/md id mismatch: {md_ids ^ index_md_ids}")

catalog = json.loads((CONTENT / "dataset/catalog.json").read_text(encoding="utf-8"))
schema_checked = 0
for entry in catalog["datasets"]:
    if entry["status"] != "included":
        continue
    data = json.loads((CONTENT / entry["path"]).read_text(encoding="utf-8"))
    schema = json.loads((CONTENT / entry["schema"]).read_text(encoding="utf-8"))
    errs = list(Draft202012Validator(schema).iter_errors(data))
    if errs:
        errors.append(f"{entry['id']}: schema errors {[e.message for e in errs[:3]]}")
    else:
        schema_checked += 1

chapters = sorted(int(i.split("-")[1]) for i in ids if i.startswith("chapter-"))
sources = sorted(int(i.split("-")[1]) for i in ids if i.startswith("source-"))
if chapters != list(range(1, 101)):
    errors.append("chapter ids not 1-100")
if sources != list(range(1, 101)):
    errors.append("source ids not 1-100")

result = {
    "md_files": len(md_files),
    "unique_ids": len(ids),
    "counts_by_type": dict(collections.Counter(
        e["type"] for e in index["entries"])),
    "output_links": dict(link_stats),
    "dataset_schema_validated": schema_checked,
    "errors": errors,
    "warnings": warnings,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
sys.exit(1 if errors else 0)
