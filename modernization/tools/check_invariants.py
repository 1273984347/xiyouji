#!/usr/bin/env python3
"""Check xiyouji modernization invariants (stdlib only, read-only).

Reads the registry (invariants.json) and verifies every machine-checkable
invariant against the content package + stats JSONs. Each check reports how
many objects it examined; examined == 0 is a failure (anti vacuously-true).

Layouts auto-detected from --root:
  local : <root>/content + <root>/*.json            (xiyouji-normalized/)
  repo  : <root>/modernization/content + .../stats  (repository root)
  repo2 : <root>/content + <root>/stats             (modernization/ itself)

Exit code: 0 = no failures (known-gaps reported but tolerated),
           1 = at least one failure (or known-gap present with --strict).
"""
import argparse
import collections
import hashlib
import json
import os
import pathlib
import re
import sys

ALLOWED_VERIFICATION = {"verified", "verified_with_variants", "no_citations"}


# ---------------------------------------------------------------- layout ---
def detect_layout(root):
    root = pathlib.Path(root).resolve()
    candidates = [
        ("repo", root / "modernization" / "content", root / "modernization" / "stats"),
        ("repo-modernization-dir", root / "content", root / "stats"),
        ("local", root / "content", root),
        ("content-dir", root, root.parent),
    ]
    for name, content, stats in candidates:
        if not (content / "index.json").exists():
            continue
        if name == "repo-modernization-dir" and not stats.is_dir():
            continue  # 本地布局也有 content/，靠 stats/ 是否存在区分
        return name, content, stats
    return "unknown", root / "content", root


def find_file(stats_dir, root, basename):
    for d in (stats_dir, root, root / "modernization" / "stats",
              root / "modernization"):
        p = pathlib.Path(d) / basename
        if p.exists():
            return p
    return None


def load_registry(root, stats_dir, explicit):
    paths = []
    if explicit:
        paths.append(pathlib.Path(explicit))
    paths += [root / "invariants.json", stats_dir / "invariants.json",
              root / "modernization" / "invariants.json",
              root / "modernization" / "stats" / "invariants.json",
              pathlib.Path(__file__).resolve().parent.parent / "invariants.json"]
    for p in paths:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8")), str(p)
    return {"invariants": []}, None


# ------------------------------------------------------------- md parsing ---
def parse_md(path):
    text = path.read_text(encoding="utf-8", errors="ignore")
    fm = ""
    # 分隔符必须整行锚定：字段值里出现的 ---（如旧 summary 泄漏的
    # 'is_primary: false ... ---'）不能截断 frontmatter（2026-12-25 INV-13 事故）
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if m:
        fm = m.group(1)

    def field(name):
        m = re.search(rf"^{name}:\s*(\S+)\s*$", fm, re.M)
        return m.group(1).strip("'\"") if m else None

    def summary_field():
        m = re.search(r"^summary:\s*(.+?)\s*$", fm, re.M)
        return m.group(1).strip("'\"") if m else None

    return {"path": path, "text": text, "fm": fm,
            "id": field("id"), "type": field("type"), "slug": field("slug"),
            "verification_status": field("verification_status"),
            "paragraph_count": field("paragraph_count"),
            "summary": summary_field()}


class Ctx:
    def __init__(self, root):
        self.root = pathlib.Path(root).resolve()
        self.layout, self.content, self.stats = detect_layout(root)
        self.md_files = []
        self.docs = []          # parsed md docs (excl. README.md)
        self.by_id = {}
        if self.content.exists():
            self.md_files = sorted(
                p for p in self.content.rglob("*.md") if p.name != "README.md")
            self.docs = [parse_md(p) for p in self.md_files]
            for d in self.docs:
                if d["id"]:
                    self.by_id.setdefault(d["id"], []).append(d)
        self._json_cache = {}

    def load_json(self, path):
        if path is None:
            return None
        key = str(path)
        if key not in self._json_cache:
            self._json_cache[key] = json.loads(
                pathlib.Path(path).read_text(encoding="utf-8"))
        return self._json_cache[key]

    def stats_json(self, basename):
        return self.load_json(find_file(self.stats, self.root, basename))

    @property
    def index(self):
        p = self.content / "index.json"
        return self.load_json(p) if p.exists() else None

    def source_anchor_counts(self):
        counts = {}
        for d in self.docs:
            if d["type"] == "source" and d["id"]:
                counts[d["id"]] = len(re.findall(r"<!-- p\d{3} -->", d["text"]))
        return counts


def result(inv, status, examined, details, failures=None):
    return {"id": inv["id"], "statement": inv["statement"],
            "severity": inv.get("severity", "error"), "status": status,
            "examined": examined, "details": details,
            "failures": (failures or [])[:20]}


def verdict(inv, examined, failures, details):
    if examined == 0:
        failures = failures + ["examined=0: 检查没有 examined 任何对象，"
                               "视为失败（防 vacuously true 假校验）"]
    return result(inv, "fail" if failures else "pass", examined, details, failures)


# ----------------------------------------------------------------- checks ---
def check_doc_id_unique(ctx, inv):
    failures, seen = [], {}
    for d in ctx.docs:
        if not d["id"]:
            failures.append(f"{d['path'].name}: missing id")
            continue
        if d["id"] in seen:
            failures.append(f"duplicate id {d['id']}: "
                            f"{seen[d['id']].name} / {d['path'].name}")
        seen[d["id"]] = d["path"]
        if d["slug"] and d["slug"] != d["id"]:
            failures.append(f"{d['id']}: slug {d['slug']} != id")
        if d["path"].stem != d["id"]:
            failures.append(f"{d['id']}: filename {d['path'].name} != id")
    return verdict(inv, len(ctx.docs), failures,
                   f"{len(ctx.docs)} 篇文档，{len(seen)} 个唯一 id")


def check_chapters_sources(ctx, inv):
    failures = []
    for prefix, typ in (("chapter", "chapter"), ("source", "source")):
        nums = sorted(int(d["id"].split("-")[1]) for d in ctx.docs
                      if d["type"] == typ and d["id"]
                      and re.fullmatch(rf"{prefix}-\d+", d["id"]))
        if nums != list(range(1, 101)):
            missing = sorted(set(range(1, 101)) - set(nums))
            failures.append(f"{typ}: {len(nums)} 篇，缺号 {missing[:10]}")
    examined = sum(1 for d in ctx.docs if d["type"] in ("chapter", "source"))
    return verdict(inv, examined, failures, "chapter/source 各应 100 篇、1-100 齐全")


def check_source_anchors(ctx, inv):
    failures, total = [], 0
    sources = [d for d in ctx.docs if d["type"] == "source"]
    for d in sources:
        anchors = [int(a) for a in re.findall(r"<!-- p(\d{3}) -->", d["text"])]
        total += len(anchors)
        if anchors != list(range(1, len(anchors) + 1)):
            failures.append(f"{d['id']}: 锚点不连续（{len(anchors)} 个）")
        if d["paragraph_count"] is not None and \
                int(d["paragraph_count"]) != len(anchors):
            failures.append(f"{d['id']}: paragraph_count="
                            f"{d['paragraph_count']} != 实际 {len(anchors)}")
    return verdict(inv, total, failures,
                   f"{len(sources)} 回原文共 {total} 个段落锚点")


def check_index_consistency(ctx, inv):
    index = ctx.index
    if index is None:
        return verdict(inv, 0, ["index.json 不存在"], "")
    entries = index.get("entries", [])
    failures = []
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)):
        dup = [i for i, c in collections.Counter(ids).items() if c > 1]
        failures.append(f"index 重复 id: {dup[:10]}")
    for e in entries:
        if e.get("path") and not (ctx.content / e["path"]).exists():
            failures.append(f"index path 不存在: {e['id']} -> {e['path']}")
    md_ids = {d["id"] for d in ctx.docs if d["id"]}
    index_md_ids = {e["id"] for e in entries if e.get("type") != "dataset"}
    if md_ids != index_md_ids:
        failures.append(f"index 与文档 id 集合不一致: "
                        f"差集 {sorted(md_ids ^ index_md_ids)[:10]}")
    actual = dict(collections.Counter(e.get("type") for e in entries))
    if index.get("counts") != actual:
        failures.append(f"index counts {index.get('counts')} != 实际 {actual}")
    return verdict(inv, len(entries), failures,
                   f"index {len(entries)} 条，类型计数 {actual}")


def check_entities_coverage(ctx, inv):
    p = ctx.content / "entities.json"
    if not p.exists():
        return verdict(inv, 0, ["entities.json 不存在"], "")
    data = ctx.load_json(p)
    entities = data.get("entities", [])
    failures = []
    if data.get("entity_count") != len(entities):
        failures.append(f"entity_count={data.get('entity_count')} != {len(entities)}")
    entry_ids = [e["entry_id"] for en in entities for e in en.get("entries", [])]
    if data.get("entry_count") != len(entry_ids):
        failures.append(f"entry_count={data.get('entry_count')} != {len(entry_ids)}")
    dup = [i for i, c in collections.Counter(entry_ids).items() if c > 1]
    if dup:
        failures.append(f"条目重复归属: {dup[:10]}")
    index_ids = {e["id"] for e in (ctx.index or {}).get("entries", [])}
    missing = [i for i in entry_ids if index_ids and i not in index_ids]
    if missing:
        failures.append(f"entry_id 不在 index: {missing[:10]}")
    for en in entities:
        own = {e["entry_id"] for e in en.get("entries", [])}
        for prim in en.get("primary_entry") or []:
            if prim not in own:
                failures.append(f"{en.get('entity_id')}: primary {prim} 不属于该实体")
    return verdict(inv, len(entry_ids), failures,
                   f"{len(entities)} 实体覆盖 {len(entry_ids)} 条目")


def check_source_refs(ctx, inv):
    counts = ctx.source_anchor_counts()
    failures, examined, para_refs = [], 0, 0
    for d in ctx.docs:
        for anchor in re.findall(r"^\s+anchor:\s*(\S+)", d["fm"], re.M):
            examined += 1
            m = re.fullmatch(r"source-(\d{3})", anchor)
            if not m or not (1 <= int(m.group(1)) <= 100):
                failures.append(f"{d['id']}: 非法回级锚点 {anchor}")
        for ref in re.findall(r"alignment_anchor:\s*(\S+)", d["fm"]):
            examined += 1
            para_refs += 1
            m = re.fullmatch(r"(source-\d{3})#p(\d{3})", ref)
            if not m:
                failures.append(f"{d['id']}: 非法段落锚点 {ref}")
            elif m.group(1) not in counts:
                failures.append(f"{d['id']}: {ref} 的原文不存在")
            elif int(m.group(2)) > counts[m.group(1)]:
                failures.append(f"{d['id']}: {ref} 超出该回段落数 "
                                f"{counts[m.group(1)]}")
        for lst in re.findall(r"aligned_paragraphs:\s*\[([0-9, ]*)\]", d["fm"]):
            nums = [int(x) for x in lst.split(",") if x.strip()]
            examined += len(nums)
            # aligned_paragraphs 属于同一 source_refs 块的 anchor 回目；
            # 这里只做全局上界检查（不超过任一回最大段落数且 >=1），
            # 精确回目由 alignment_anchor 检查覆盖。
            max_para = max(counts.values()) if counts else 0
            for n in nums:
                if n < 1 or n > max_para:
                    failures.append(f"{d['id']}: aligned_paragraph {n} 越界")
    return verdict(inv, examined, failures,
                   f"回级+段落级引用共 examined {examined}，"
                   f"其中段落级 alignment_anchor {para_refs} 条")


def check_citation_status(ctx, inv):
    entries = (ctx.index or {}).get("entries", [])
    scoped = [e for e in entries
              if e.get("type") not in ("source", "dataset")]
    failures = []
    statuses = collections.Counter(e.get("verification_status") for e in scoped)
    if statuses.get("needs_review"):
        bad = [e["id"] for e in scoped
               if e.get("verification_status") == "needs_review"]
        failures.append(f"needs_review={len(bad)}（应为 0）: {bad[:10]}")
    unknown = set(statuses) - ALLOWED_VERIFICATION
    if unknown:
        failures.append(f"未知 verification_status: {unknown}")
    total = sum(statuses.get(s, 0) for s in ALLOWED_VERIFICATION)
    if total != len(scoped):
        failures.append(f"状态计数和 {total} != 应核验文档 {len(scoped)}")
    return verdict(inv, len(scoped), failures,
                   f"状态计数 {dict(statuses)}")


def check_citation_grades(ctx, inv):
    path = find_file(ctx.stats, ctx.root, "citation-verification.json")
    if path is None:
        # 仓库布局下逐条数据拆为 summary+part{1,2,3}，合并 citations 数组
        spath = find_file(ctx.stats, ctx.root,
                          "citation-verification-summary.json")
        if spath is None:
            return result(inv, "skipped", 0,
                          "未找到 citation-verification.json 或 "
                          "citation-verification-summary.json，跳过而非假装通过")
        data = ctx.load_json(spath)
        citations = []
        for part in data.get("citations_parts", []):
            ppath = find_file(ctx.stats, ctx.root, part)
            if ppath is None:
                return verdict(inv, 0, [f"拆分文件缺失: {part}"], "")
            citations.extend(ctx.load_json(ppath).get("citations", []))
    else:
        data = ctx.load_json(path)
        citations = data.get("citations", [])
    by_grade = data.get("by_grade", {})
    failures = []
    if sum(by_grade.values()) != len(citations):
        failures.append(f"by_grade 和 {sum(by_grade.values())} != "
                        f"citations {len(citations)}")
    candidates = (data.get("stage1") or {}).get("candidates")
    if candidates is not None and candidates != len(citations):
        failures.append(f"stage1.candidates {candidates} != {len(citations)}")
    return verdict(inv, len(citations), failures,
                   f"by_grade {by_grade}")


def check_graph_edges(ctx, inv):
    data = ctx.stats_json("character-graph.json")
    if data is None:
        return verdict(inv, 0, ["character-graph.json 不存在"], "")
    nodes = {n["id"] for n in data.get("nodes", [])}
    edges = data.get("edges", [])
    failures = []
    layers = collections.Counter(e.get("layer") for e in edges)
    for e in edges:
        if e.get("layer") == "explicit" and not e.get("evidence"):
            failures.append(f"explicit 边无证据: {e.get('source')}->{e.get('target')}")
        if e.get("layer") == "cooccurrence" and e.get("relation") != "共现":
            failures.append(f"cooccurrence 边未标共现: "
                            f"{e.get('source')}->{e.get('target')} "
                            f"relation={e.get('relation')}")
        if e.get("layer") not in ("explicit", "cooccurrence"):
            failures.append(f"未知 layer: {e.get('layer')}")
        for end in ("source", "target"):
            if e.get(end) not in nodes:
                failures.append(f"边端点不在节点集: {e.get(end)}")
    stats = data.get("stats", {})
    if stats.get("explicit_edges") != layers.get("explicit"):
        failures.append("stats.explicit_edges 与实际不一致")
    if stats.get("cooccurrence_edges") != layers.get("cooccurrence"):
        failures.append("stats.cooccurrence_edges 与实际不一致")
    if stats.get("nodes") != len(nodes):
        failures.append("stats.nodes 与实际不一致")
    return verdict(inv, len(edges), failures,
                   f"{len(nodes)} 节点，边分层 {dict(layers)}")


def check_route(ctx, inv):
    data = ctx.stats_json("journey-route.json")
    if data is None:
        return verdict(inv, 0, ["journey-route.json 不存在"], "")
    stations = data.get("stations", [])
    failures = []
    orders = [s.get("order") for s in stations]
    if orders != list(range(1, len(stations) + 1)):
        failures.append(f"站点 order 不连续: {orders[:50]}")
    covered = set()
    for s in stations:
        ch = s.get("chapters") or {}
        covered.update(range(ch.get("start", 0), ch.get("end", -1) + 1))
        if s.get("place_type") == "fictional" and \
                s.get("coord_type") == "real_approx":
            failures.append(f"虚构站 {s.get('name')} 标了真实坐标")
    missing = sorted(set(range(12, 101)) - covered)
    if missing:
        failures.append(f"路线未覆盖回目: {missing}")
    stats = data.get("stats", {})
    if stats.get("stations") != len(stations):
        failures.append("stats.stations 与实际不一致")
    return verdict(inv, len(stations), failures,
                   f"{len(stations)} 站，覆盖回目 {min(covered) if covered else '-'}"
                   f"-{max(covered) if covered else '-'} 共 {len(covered)} 回")


def check_datasets(ctx, inv):
    p = ctx.content / "dataset" / "catalog.json"
    if not p.exists():
        return verdict(inv, 0, ["dataset/catalog.json 不存在"], "")
    catalog = ctx.load_json(p)
    included = [d for d in catalog.get("datasets", [])
                if d.get("status") == "included"]
    failures = []
    for entry in included:
        for key in ("path", "schema"):
            if not (ctx.content / entry[key]).exists():
                failures.append(f"{entry['id']}: {key} 不存在 {entry[key]}")
        if failures:
            continue
        try:
            data = ctx.load_json(ctx.content / entry["path"])
            ctx.load_json(ctx.content / entry["schema"])
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            failures.append(f"{entry['id']}: JSON 解析失败 {e}")
            continue
        recorded = entry.get("top_level_keys")
        if recorded is not None and isinstance(data, dict) and \
                sorted(data.keys()) != sorted(recorded):
            failures.append(f"{entry['id']}: 顶层键与 catalog 不一致")
    return verdict(inv, len(included), failures,
                   f"included 数据集 {len(included)} 个（schema 全校验见 validate.py）")


def check_internal_links(ctx, inv):
    baseline = (inv.get("params") or {}).get("max_broken_links", 0)
    examined, broken = 0, []
    for d in ctx.docs:
        for target in re.findall(r"\]\(([^)\s]+)\)", d["text"]):
            if target.startswith(("http", "mailto:", "#")):
                continue
            path_part = target.split("#")[0]
            if not path_part.endswith(".md"):
                continue
            examined += 1
            dest = pathlib.Path(os.path.normpath(d["path"].parent / path_part))
            if not dest.exists():
                broken.append(f"{d['id']}: {target}")
    if examined == 0:
        return verdict(inv, 0, [], "")
    if len(broken) > baseline:
        return result(inv, "fail", examined,
                      f"断链 {len(broken)} > 基线 {baseline}（棘轮）", broken)
    if broken:
        return result(inv, "known-gap", examined,
                      f"断链 {len(broken)}（基线 {baseline}，历史遗留待清零）",
                      broken)
    return result(inv, "pass", examined, "断链 0")


def check_status_agreement(ctx, inv):
    baseline = (inv.get("params") or {}).get("max_mismatches", 0)
    index_by_id = {e["id"]: e for e in (ctx.index or {}).get("entries", [])}
    mismatches = []
    for d in ctx.docs:
        entry = index_by_id.get(d["id"])
        if entry is None:
            continue
        fm_status = d["verification_status"]
        if fm_status == "null":
            fm_status = None
        if fm_status != entry.get("verification_status"):
            mismatches.append(f"{d['id']}: frontmatter={fm_status} "
                              f"index={entry.get('verification_status')}")
    if len(ctx.docs) == 0:
        return verdict(inv, 0, [], "")
    if len(mismatches) > baseline:
        return result(inv, "fail", len(ctx.docs),
                      f"不一致 {len(mismatches)} > 基线 {baseline}（棘轮）",
                      mismatches)
    if mismatches:
        return result(inv, "known-gap", len(ctx.docs),
                      f"不一致 {len(mismatches)}（基线 {baseline}）", mismatches)
    return result(inv, "pass", len(ctx.docs), "frontmatter 与 index 状态全一致")


def _guide_test20(ctx):
    data = ctx.stats_json("guide-eval-v2.json")
    return (data or {}).get("test20_final") or {}


def check_guide_ranking(ctx, inv):
    params = inv.get("params") or {}
    t = _guide_test20(ctx)
    if not t:
        return verdict(inv, 0, ["guide-eval-v2.json 缺 test20_final"], "")
    failures = []
    if t.get("recall_at_5", 0) < params.get("min_recall_at_5", 0.95):
        failures.append(f"Recall@5 {t.get('recall_at_5')} < 门槛")
    if t.get("hit_at_1", 0) < params.get("min_hit_at_1", 0.9):
        failures.append(f"Hit@1 {t.get('hit_at_1')} < 门槛")
    return verdict(inv, t.get("questions", 0), failures,
                   f"test20 Recall@5={t.get('recall_at_5')} "
                   f"Hit@1={t.get('hit_at_1')}")


def check_guide_ranking_regression(ctx, inv):
    # 现索引 dev20+old36 回归基线（2026-12-25 漂移诊断后建立）。
    # test20 按留出纪律不重跑，INV-14 只存档旧索引历史结果。
    params = inv.get("params") or {}
    data = ctx.stats_json("guide-ranking-regression.json")
    if not data:
        return verdict(inv, 0, ["缺 guide-ranking-regression.json"], "")
    failures, examined = [], 0
    for key, label in (("dev20", "dev"), ("old36", "old")):
        m = data.get(key) or {}
        examined += m.get("answerable", 0)
        if m.get("recall_at_5", 0) < params.get(f"min_{label}_recall_at_5", 0):
            failures.append(f"{key} Recall@5 {m.get('recall_at_5')} < 门槛")
        if m.get("hit_at_1", 0) < params.get(f"min_{label}_hit_at_1", 0):
            failures.append(f"{key} Hit@1 {m.get('hit_at_1')} < 门槛")
    dev, old = data.get("dev20") or {}, data.get("old36") or {}
    return verdict(inv, examined, failures,
                   f"dev20 Recall@5={dev.get('recall_at_5')} Hit@1={dev.get('hit_at_1')}；"
                   f"old36 Recall@5={old.get('recall_at_5')} Hit@1={old.get('hit_at_1')}"
                   f"（索引 {data.get('index_chunk_count')} 块）")


def check_guide_refusal(ctx, inv):
    params = inv.get("params") or {}
    # 优先读拒答专项评测结果；缺失时回退旧 guide-eval-v2 test20（向后兼容）
    data = ctx.stats_json("guide-refusal-results.json")
    if data and data.get("final_test"):
        ft = data["final_test"]
        ref, ctl = ft["unanswerable_refusal"], ft["control_answer"]
        acc, n = ref["rate"], ref["n"]
        details = (f"test 无答案拒答率 {acc}（n={n}），"
                   f"对照正确回答率 {ctl['rate']}（n={ctl['n']}）")
        failures = ft.get("failures", [])
        if n == 0:
            return verdict(inv, 0, [], details)
        if acc < params.get("min_refusal_accuracy", 0.95) or \
                ctl["rate"] < params.get("min_control_accuracy", 0.9) or \
                n < params.get("min_refusal_n", 20):
            return result(inv, "fail", n, details + "；低于门槛", failures)
        return result(inv, "pass", n, details, failures)
    t = _guide_test20(ctx)
    if not t:
        return verdict(inv, 0, ["缺 guide-refusal-results.json 与 guide-eval-v2.json"], "")
    acc, n = t.get("refusal_accuracy", 0), t.get("refusal_n", 0)
    details = f"旧口径拒答准确率 {acc}（n={n}，无专项评测结果文件）"
    if n == 0:
        return verdict(inv, 0, [], details)
    return result(inv, "known-gap", n, details, t.get("failures", []))


def check_summary_sanity(ctx, inv):
    # 2026-12-25 事故回归：4 篇抽取条目的 summary 泄漏了 frontmatter 残片
    # （'is_primary: false in_search_index: false ---'），且 --- 截断了旧解析器
    failures = []
    for d in ctx.docs:
        s = d.get("summary")
        if not s:
            failures.append(f"{d['id']}: summary 缺失或为空")
        elif "is_primary" in s or "in_search_index" in s or "---" in s:
            failures.append(f"{d['id']}: summary 含 frontmatter 残片: {s[:60]}")
    return verdict(inv, len(ctx.docs), failures,
                   f"{len(ctx.docs)} 篇 summary 均非空且无残片泄漏")


def check_site_links(ctx, inv):
    # 非 .md 相对链接（旧站 site/*.html 可视化页）：内容包内不存在，
    # 去留取决于新站方向（替代旧站后应改指新站路由或去链接），先棘轮防新增
    baseline = (inv.get("params") or {}).get("max_broken_site_links", 0)
    examined, broken = 0, []
    for d in ctx.docs:
        for target in re.findall(r"\]\(([^)\s]+)\)", d["text"]):
            if target.startswith(("http", "mailto:", "#")):
                continue
            path_part = target.split("#")[0]
            if not path_part or path_part.endswith(".md"):
                continue
            examined += 1
            dest = pathlib.Path(os.path.normpath(d["path"].parent / path_part))
            if not dest.exists():
                broken.append(f"{d['id']}: {target}")
    if examined == 0:
        return verdict(inv, 0, [], "")
    if len(broken) > baseline:
        return result(inv, "fail", examined,
                      f"旧站链接断链 {len(broken)} > 基线 {baseline}（棘轮）",
                      broken)
    if broken:
        return result(inv, "known-gap", examined,
                      f"旧站链接断链 {len(broken)}（基线 {baseline}，"
                      "待新站方向定后改指或去链接）", broken)
    return result(inv, "pass", examined, "旧站链接断链 0")


def check_graph_entities_mirror(ctx, inv):
    # 2026-12-25 消融任务②微差回归：登记别名时有人漏同步 character-graph。
    # entities 是实体真相源，graph 节点是其镜像；用检查替代文本提醒。
    graph = ctx.stats_json("character-graph.json")
    if graph is None:
        return verdict(inv, 0, ["character-graph.json 不存在"], "")
    entities_path = ctx.content / "entities.json"
    if not entities_path.exists():
        return verdict(inv, 0, ["content/entities.json 不存在"], "")
    entities = ctx.load_json(entities_path).get("entities", [])
    nodes = graph.get("nodes", [])
    failures = []
    ent_by_id = {}
    for e in entities:
        if e.get("entity_id") in ent_by_id:
            failures.append(f"entities 重复 entity_id: {e.get('entity_id')}")
        ent_by_id[e.get("entity_id")] = e
    node_by_id = {}
    for n in nodes:
        if n.get("id") in node_by_id:
            failures.append(f"graph 重复节点 id: {n.get('id')}")
        node_by_id[n.get("id")] = n
    for eid in sorted(set(ent_by_id) - set(node_by_id)):
        failures.append(f"实体未同步到 graph 节点: {eid}")
    for nid in sorted(set(node_by_id) - set(ent_by_id)):
        failures.append(f"graph 节点无对应实体: {nid}")
    for eid in sorted(set(ent_by_id) & set(node_by_id)):
        e, n = ent_by_id[eid], node_by_id[eid]
        pairs = (("name", e.get("name"), n.get("name")),
                 ("type", e.get("entity_type"), n.get("type")),
                 ("aliases", sorted(e.get("aliases") or []),
                  sorted(n.get("aliases") or [])),
                 ("primary_entry", sorted(e.get("primary_entry") or []),
                  sorted(n.get("primary_entry") or [])),
                 ("entry_count", len(e.get("entries") or []),
                  n.get("entry_count")))
        for field, expected, actual in pairs:
            if expected != actual:
                failures.append(
                    f"{eid} {field} 镜像不一致: entities={expected} "
                    f"graph={actual}")
    return verdict(inv, len(entities), failures,
                   f"{len(entities)} 实体与 {len(nodes)} graph 节点"
                   "名称/类型/别名/主条目/条目数镜像一致")


# ------------------------------------------------------- anchor hash pins ---
ANCHOR_HASH_NORMALIZATION = (
    "段落文本 = 相邻 <!-- pNNN --> 锚点注释之间的正文（末段至文件尾）；"
    "去 frontmatter 与标题（标题在首锚点之前，不入段）；"
    "CRLF/CR 统一为 LF；每行去尾随空白；首尾空行去除；"
    "内部空行与行内空白保留。SHA-256 对规范化文本的 UTF-8 字节计算。"
)


def normalize_paragraph(raw):
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in raw.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def source_paragraph_hashes(ctx):
    """{source-0NN#pNNN: sha256hex}，重复锚点记入 failures 由调用方处理。"""
    hashes, duplicates = {}, []
    for d in ctx.docs:
        if d["type"] != "source" or not d["id"]:
            continue
        parts = re.split(r"<!-- p(\d{3}) -->", d["text"])
        # parts: [首锚点前, 编号, 段落, 编号, 段落, ...]
        for i in range(1, len(parts) - 1, 2):
            key = f"{d['id']}#p{parts[i]}"
            digest = hashlib.sha256(
                normalize_paragraph(parts[i + 1]).encode("utf-8")).hexdigest()
            if key in hashes:
                duplicates.append(key)
            hashes[key] = digest
    return hashes, duplicates


def build_anchor_hash_manifest(ctx):
    hashes, duplicates = source_paragraph_hashes(ctx)
    if duplicates:
        raise ValueError(f"重复段落锚点: {duplicates[:10]}")
    return {
        "schema": "anchor-hashes/v1",
        "generated_by": "tools/check_invariants.py --write-anchor-hashes",
        "normalization": ANCHOR_HASH_NORMALIZATION,
        "paragraph_count": len(hashes),
        "hashes": dict(sorted(hashes.items())),
    }


def check_anchor_hashes(ctx, inv):
    # INV-23: 原文段落哈希钉。锚点存在/连续（INV-03）抓不住
    # 「段落文本被改而锚点仍在」的漂移；逐段 SHA-256 清单给底本上锁，
    # 原文修订必须同步重生成清单并在 PR 说明理由。
    path = find_file(ctx.stats, ctx.root, "anchor-hashes.json")
    if path is None:
        return verdict(inv, 0, ["anchor-hashes.json 不存在（清单缺失）"], "")
    manifest = ctx.load_json(path)
    pinned = manifest.get("hashes") or {}
    if not pinned:
        return verdict(inv, 0, ["anchor-hashes.json 清单为空"], "")
    failures = []
    if manifest.get("paragraph_count") != len(pinned):
        failures.append(
            f"清单 paragraph_count={manifest.get('paragraph_count')} "
            f"!= hashes 条数 {len(pinned)}")
    actual, duplicates = source_paragraph_hashes(ctx)
    for key in duplicates:
        failures.append(f"重复段落锚点: {key}")
    for key in sorted(set(pinned) - set(actual)):
        failures.append(f"清单有而原文无（段落删除/改号）: {key}")
    for key in sorted(set(actual) - set(pinned)):
        failures.append(f"原文有而清单无（段落新增未钉）: {key}")
    drift = [k for k in sorted(set(pinned) & set(actual))
             if pinned[k] != actual[k]]
    for key in drift:
        failures.append(f"段落哈希漂移: {key} 清单={pinned[key][:12]}… "
                        f"实际={actual[key][:12]}…")
    return verdict(inv, len(actual), failures,
                   f"{len(actual)} 段原文与哈希清单逐段比对"
                   f"（清单 {len(pinned)} 条，漂移 {len(drift)}）")


def _events_layer_load(ctx):
    """事件面五件装载（缺失返回 None·锚点两表一并取）。"""
    ev_dir = ctx.content / "events"
    if not (ev_dir / "events.jsonl").exists():
        return None
    tools_dir = str(pathlib.Path(__file__).resolve().parent)
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    import event_replay as er
    events = er.load_events(ev_dir)
    schema = er.load_json(ev_dir, "schema-v0.json")
    manifest = er.load_json(ev_dir, "manifest.json")
    closing = er.load_json(ev_dir, "closing_manifest.json")
    actual, _dup = source_paragraph_hashes(ctx)
    pinned_path = find_file(ctx.stats, ctx.root, "anchor-hashes.json")
    pinned = (ctx.load_json(pinned_path).get("hashes") or {}) \
        if pinned_path else {}
    return {"er": er, "events": events, "schema": schema,
            "manifest": manifest, "closing": closing,
            "actual": actual, "pinned": pinned}


def _events_check_anchors(events, actual, pinned, failures):
    """E1 锚点存在/同章/有序/哈希未漂移 + evidence_level 合法。"""
    valid_levels = {"source_direct", "interpretation", "creation"}
    for ev in events:
        ev_id = ev.get("event_id", "?")
        ch = ev.get("chapter")
        a_s, a_e = ev.get("anchor_start"), ev.get("anchor_end")
        prefix = f"source-{ch:03d}#"
        if not (isinstance(ch, int) and isinstance(a_s, str)
                and a_s.startswith(prefix)):
            failures.append(f"E1 {ev_id}: chapter 与锚点不同章（{a_s}）")
            continue
        if a_e is None or not a_e.startswith(prefix):
            failures.append(f"E1 {ev_id}: anchor_end 缺失或不同章（{a_e}）")
            continue
        try:
            if int(a_s.rsplit("#p", 1)[1]) > int(a_e.rsplit("#p", 1)[1]):
                failures.append(f"E1 {ev_id}: anchor_start > anchor_end")
                continue
        except (ValueError, IndexError):
            failures.append(f"E1 {ev_id}: 锚点形态非法（{a_s}..{a_e}）")
            continue
        for key in (a_s, a_e):
            if key not in actual:
                failures.append(f"E1 {ev_id}: 锚点原文不存在 {key}")
            elif key not in pinned:
                failures.append(f"E1 {ev_id}: 锚点未钉哈希 {key}")
            elif pinned[key] != actual[key]:
                failures.append(f"E1 {ev_id}: 段落哈希漂移 {key}")
        if ev.get("evidence_level") not in valid_levels:
            failures.append(f"E1 {ev_id}: evidence_level 非法"
                            f"（{ev.get('evidence_level')}）")


def _events_check_foreign_keys(ctx, events, schema, manifest, failures):
    """E2 entity_id 可解析（entities ∪ 占位实体）+ artifact 外键 + 棘轮。"""
    placeholders = set((schema.get("placeholder_entities") or {}).keys())
    entities = {e["entity_id"]: e
                for e in (ctx.load_json(ctx.content / "entities.json")
                          .get("entities") or [])}
    artifact_ids = {k for k, v in entities.items()
                    if v.get("entity_type") == "artifact"}
    refs = set()
    for ev in events:
        refs.update(ev.get("actors") or [])
        for f in ("from_entity", "to_entity", "entity", "artifact"):
            if ev.get(f):
                refs.add(ev[f])
    unresolved = sorted(r for r in refs
                        if r not in entities and r not in placeholders)
    for r in unresolved:
        failures.append(f"E2 entity_id 不可解析: {r}")
    for ev in events:
        if ev.get("type") == "custody" and ev.get("artifact") \
                and ev["artifact"] not in artifact_ids:
            failures.append(f"E2 {ev.get('event_id')}: artifact 非法宝实体 "
                            f"{ev['artifact']}")
    ratchet = manifest.get("ratchet_state") or {}
    if len(unresolved) > ratchet.get("unresolved_name_max", 0):
        failures.append(f"E2 unresolved_name 棘轮破：{len(unresolved)} > "
                        f"{ratchet.get('unresolved_name_max')}")


def _events_check_custody_chain(er, ae, schema, failures):
    """E3 custody 链：重放推导前态==声明前态 + acquire 起链/链连续/use 语义。"""
    try:
        er.replay(ae, schema)
    except er.Conflict as c:
        failures.append(f"E3 重放冲突：{c}")
    by_art = {}
    for ev in ae:
        if ev.get("type") == "custody":
            by_art.setdefault(ev["artifact"], []).append(ev)
    for art, evs in sorted(by_art.items()):
        if evs[0].get("mode") != "acquire":
            failures.append(f"E3 {art}: 链首笔须 acquire（现 {evs[0].get('mode')}）")
        for prev, cur in zip(evs, evs[1:], strict=False):
            if cur.get("mode") == "acquire":
                failures.append(f"E3 {art}: 重复 acquire（{cur.get('event_id')}）")
            if cur.get("mode") in er.CUSTODY_CHAIN_MODES \
                    and prev.get("to_entity") != cur.get("from_entity"):
                failures.append(
                    f"E3 {art}: 链断裂 {prev.get('event_id')} to="
                    f"{prev.get('to_entity')} → {cur.get('event_id')} from="
                    f"{cur.get('from_entity')}")
            if cur.get("mode") == er.CUSTODY_USE \
                    and cur.get("from_entity") != cur.get("to_entity"):
                failures.append(f"E3 {art}: use 必须 from==to（{cur.get('event_id')}）")
    return by_art


def _events_check_trials(ae, schema, failures):
    """E4 trial 序号 1..k 连续/不重名/≤81 + scheme 与 schema 一致。"""
    trials = sorted((e for e in ae if e.get("type") == "trial"),
                    key=lambda e: e["trial"]["no"])
    scheme = (schema.get("trial_scheme") or {}).get("version")
    seen_names = {}
    prev_no = 0
    for e in trials:
        t = e["trial"]
        if t["no"] != prev_no + 1:
            failures.append(f"E4 trial 序号不连续：{prev_no} → {t['no']}")
        prev_no = t["no"]
        if t["no"] > 81:
            failures.append(f"E4 trial 序号超 81：{t['no']}")
        if t["name"] in seen_names:
            failures.append(f"E4 trial 重名：{t['name']}"
                            f"（{seen_names[t['name']]} 与 {e.get('event_id')}）")
        seen_names[t["name"]] = e.get("event_id")
        if t.get("scheme") != scheme:
            failures.append(f"E4 trial scheme 不一致：{t.get('scheme')} ≠ {scheme}")
    return trials


def _events_check_closing(er, ae, schema, closing, actual, pinned, by_art,
                          failures):
    """E5 合卷清单来自 closing_manifest（锚点可验）且与重放终态一致。"""
    closing_n = len(closing.get("artifacts") or [])
    if not closing_n:
        failures.append("E5 合卷清单为空")
        return closing_n
    cutoff = closing.get("cutoff_chapter") or max(
        (e["chapter"] for e in ae), default=0)
    st = None
    try:
        st, _ = er.replay(ae, schema, upto_chapter=cutoff)
    except er.Conflict:
        pass  # 账面冲突已在 E3 报；终态比对跳过（检查器不得自身崩）
    for entry in closing.get("artifacts", []):
        art = entry.get("artifact")
        key = entry.get("evidence_anchor")
        if key and (key not in actual or pinned.get(key) != actual.get(key)):
            failures.append(f"E5 {art}: 合卷证据锚点不可验 {key}")
        if art not in by_art:
            failures.append(f"E5 {art}: 清单宝物不在账（先补事件再合卷）")
        elif st is not None and \
                st["holders"].get(art) != entry.get("expected_holder"):
            failures.append(
                f"E5 {art}: 合卷不符 断言={entry.get('expected_holder')} "
                f"重放={st['holders'].get(art)}")
    return closing_n


def _events_check_manifest(events, manifest, failures):
    """manifest 一致性与棘轮（修正走新事件+supersedes，不静默改账）。"""
    if manifest.get("event_count") != len(events):
        failures.append(f"manifest event_count={manifest.get('event_count')} "
                        f"≠ 实际 {len(events)}（跑 --manifest-refresh）")
    ratchet = manifest.get("ratchet_state") or {}
    nr = sum(1 for e in events if e.get("status") == "needs_review")
    if nr != manifest.get("needs_review_count"):
        failures.append(f"manifest needs_review_count 漂移"
                        f"（{manifest.get('needs_review_count')} ≠ {nr}）")
    if nr > ratchet.get("needs_review_max", 0):
        failures.append(f"E2 needs_review 棘轮破：{nr} > "
                        f"{ratchet.get('needs_review_max')}")
    if not manifest.get("enabled"):
        failures.append("manifest enabled=false（防 vacuous 语义要求 enabled）")
    event_ids = {x.get("event_id") for x in events}
    for ev in events:
        if ev.get("supersedes") and ev.get("supersedes") not in event_ids:
            failures.append(f"{ev.get('event_id')}: supersedes 指向不存在事件")


def check_events_layer(ctx, inv):
    # INV-24: 事件层五硬检查（W1583 spike·裁决见 rust-xiyouji-comparison §6.4）。
    # ①事件锚点存在/同章/start<=end/哈希未漂移 ②entity_id 可解析+artifact 外键+
    # unresolved 棘轮 ③custody 链连续（重放推导前态==事件声明前态；acquire 起链）
    # ④trial 序号连续不重名不超 81+scheme 一致 ⑤合卷清单来自 closing_manifest
    # （不硬编码件数）且证据锚点可验。ratchet：needs_review/unresolved 只减不增。
    data = _events_layer_load(ctx)
    if data is None:
        return verdict(inv, 0, ["events 层文件缺失（content/events/events.jsonl）"], "")
    er = data["er"]
    events = data["events"]
    schema = data["schema"]
    manifest = data["manifest"]
    failures = []
    ae = er.mainline_events(er.active_events(events))
    _events_check_anchors(events, data["actual"], data["pinned"], failures)
    _events_check_foreign_keys(ctx, events, schema, manifest, failures)
    by_art = _events_check_custody_chain(er, ae, schema, failures)
    trials = _events_check_trials(ae, schema, failures)
    closing_n = _events_check_closing(er, ae, schema, data["closing"],
                                      data["actual"], data["pinned"], by_art,
                                      failures)
    _events_check_manifest(events, manifest, failures)
    custody_n = sum(1 for e in events if e.get("type") == "custody")
    examined = len(events)
    return verdict(inv, examined, failures,
                   f"事件 {examined} 笔（active 主线 {len(ae)}·custody {custody_n}"
                   f"·trial {len(trials)}·合卷 {closing_n} 件）五硬检查"
                   f"（E1 锚点/E2 外键/E3 链/E4 难簿/E5 合卷）+棘轮复算")


CHECKS = {name: fn for name, fn in list(globals().items())
          if name.startswith("check_") and callable(fn)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(
        pathlib.Path(__file__).resolve().parent.parent),
        help="本地 xiyouji-normalized/ 或仓库根或 modernization/ 目录")
    ap.add_argument("--registry", default=None, help="invariants.json 路径")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--strict", action="store_true",
                    help="known-gap 也视为失败（退出码 1）")
    ap.add_argument("--write-anchor-hashes", nargs="?", const="",
                    default=None, metavar="PATH",
                    help="生成/更新段落哈希清单（默认写 stats 目录或本地根的 "
                         "anchor-hashes.json）后退出；原文修订时用，"
                         "须在 PR 说明修订理由")
    args = ap.parse_args(argv)

    ctx = Ctx(args.root)
    if args.write_anchor_hashes is not None:
        manifest = build_anchor_hash_manifest(ctx)
        if args.write_anchor_hashes:
            out = pathlib.Path(args.write_anchor_hashes)
        elif ctx.layout in ("repo", "repo-modernization-dir"):
            out = ctx.stats / "anchor-hashes.json"
        else:
            out = ctx.root / "anchor-hashes.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(manifest, ensure_ascii=False, indent=1,
                                  sort_keys=False) + "\n", encoding="utf-8")
        print(f"wrote {out}: {manifest['paragraph_count']} 段哈希")
        return 0
    registry, registry_path = load_registry(ctx.root, ctx.stats, args.registry)
    results = []
    for inv in registry.get("invariants", []):
        enforcement = inv.get("enforcement") or {}
        if enforcement.get("type") == "manual":
            results.append(result(inv, "manual", None,
                                  "不可机器判定，人工维护"))
            continue
        fn = CHECKS.get(enforcement.get("function", ""))
        if fn is None:
            results.append(result(
                inv, "fail", 0,
                f"注册表声明的检查函数不存在: {enforcement.get('function')}"))
            continue
        try:
            results.append(fn(ctx, inv))
        except Exception as e:  # 检查器自身出错也必须显式失败
            results.append(result(inv, "fail", 0,
                                  f"检查器异常: {type(e).__name__}: {e}"))

    summary = collections.Counter(r["status"] for r in results)
    failed = summary.get("fail", 0) > 0 or \
        (args.strict and summary.get("known-gap", 0) > 0)
    payload = {"root": str(ctx.root), "layout": ctx.layout,
               "content": str(ctx.content), "stats": str(ctx.stats),
               "registry": registry_path,
               "summary": {k: summary.get(k, 0) for k in
                           ("pass", "fail", "known-gap", "skipped", "manual")},
               "results": results}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"layout={ctx.layout} content={ctx.content} stats={ctx.stats}")
        for r in results:
            mark = {"pass": "PASS", "fail": "FAIL", "known-gap": "GAP ",
                    "skipped": "SKIP", "manual": "MAN "}[r["status"]]
            print(f"[{mark}] {r['id']} examined={r['examined']} {r['details']}")
            for f in r["failures"]:
                print(f"       - {f}")
        print("summary:", payload["summary"])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
