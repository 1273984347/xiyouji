#!/usr/bin/env python3
"""check_contract.py — 统一数据契约门禁（W1548 · Taste-Skill 重设计数据层）

判据（W1548 立 A1-A11+共享语义·W1556 增 A12 与 A10 升阻断）：
  A1 覆盖        45/45 源数据集完成契约化
  A2 零无类型    无「未定型」残留（auxiliary 是显式标记·不计入无类型）
  A3 枚举零丢失  E-01~E-07 与 W-1~W-4 在源 ↔ 契约双向可查（含示例级对拍）
  A4 量纲合法    档位权重对拍 W-1~W-4；连续权重按声明量纲区间；未声明量纲 ⇒ 未验证·不可放行
  A5 派生根唯一  全仓无 dataset/derived/；派生只读包仅 modernization/content/
  A6 冻结期望集  期望集 ↔ 映射表 ↔ 产物三方逐条对拍（路径 → 契约型 + 条数）
  A7 源漂移      产物 source_sha == 源当前内容哈希（源改未重跑即红）
  A8 id 唯一     (source_path, id) 主键唯一
  A9 块覆盖      源每个记录块都被期望集登记（无静默缺口）
  A10 端点完整性 relation 端点零悬挂（**阻断级**·W1556 由 WARN 升级）
  A11 映射表/aux 映射表与冻结集一致 + auxiliary 内容与源等值 + 不臆造
  A12 拓扑登记表 contract_topology.json 与冻结期望集耦合对拍（W1556·T11）

用法：
  py -3 scripts/check_contract.py --gate        # 门禁模式：退出码 0/1 + 汇总行
  py -3 scripts/check_contract.py --self-test    # 负样本自证（注入坏数据 ⇒ 必红）
  py -3 scripts/check_contract.py --help
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "modernization" / "tools"
sys.path.insert(0, str(TOOLS))

import contract_schema as S  # noqa: E402
from contract import source_content_sha256  # noqa: E402

DATASET_DIR = ROOT / "dataset"
CONTRACT_DIR = ROOT / "modernization" / "content" / "contract"
#: 判据读取的契约产物目录（self-test 时指向副本·默认正式目录）
CONTRACT_DIR_OVERRIDE = None
MAP_PATH = TOOLS / "contract_map.json"
EXPECT_PATH = TOOLS / "contract_expectations.json"
#: 拓扑核定登记表（W1556·T11）：关系端点拓扑裁定正本（A12 对拍 + A10 阻断依据）
TOPOLOGY_PATH = TOOLS / "contract_topology.json"
CODING_DOC = ROOT / "dataset" / "CODING.md"
MARKER = "---- 契约门禁："

EXPECTED_TOTAL = 45


def _load(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _contract_dir():
    """判据读取的契约产物目录（self-test 可指向副本）。"""
    return CONTRACT_DIR_OVERRIDE or CONTRACT_DIR


def _source_files():
    files = sorted(DATASET_DIR.glob("*.json")) + sorted((DATASET_DIR / "entities").glob("*.json"))
    return [p for p in files if p.name != "CODING.md"]


def check_a1_covered():
    """A1：45/45 源数据集有契约产物。"""
    fails = []
    srcs = _source_files()
    if len(srcs) != EXPECTED_TOTAL:
        fails.append("源数据集数 %d ≠ 期望 %d" % (len(srcs), EXPECTED_TOTAL))
    n = 0
    for p in srcs:
        cp = _contract_dir() / p.name
        if not cp.exists():
            fails.append("契约产物缺失：%s" % p.name)
            continue
        n += 1
    return n, fails


def _a2_check_record_required(fname, ctype, rec, fails):
    """A2 产物侧：按型校验必填字段（不以 null 占位冒充必填）。"""
    if rec.get("id") is None:
        fails.append("%s: %s 记录缺 id（id_source=%s）" % (fname, ctype, rec.get("id_source")))
    if ctype == "entity" and not rec.get("name"):
        fails.append("%s: entity 记录缺 name（id=%s）" % (fname, rec.get("id")))
    if ctype == "relation":
        if rec.get("source") is None or rec.get("target") is None:
            fails.append("%s: relation 记录缺 source/target（id=%s）" % (fname, rec.get("id")))
        t = rec.get("type")
        if t is not None and t not in S.RELATION_TYPES and not rec.get("type_freeform"):
            fails.append("%s: relation 的 type 非枚举值且未标自由词（id=%s）" % (fname, rec.get("id")))
    if ctype == "event":
        if "chapter" not in rec:
            fails.append("%s: event 记录缺 chapter 字段（id=%s）" % (fname, rec.get("id")))
        elif rec.get("chapter") is None and not rec.get("chapter_scope"):
            fails.append("%s: event 记录 chapter=null 但缺明确 chapter_scope（id=%s）"
                         % (fname, rec.get("id")))
    if ctype == "metric":
        if not rec.get("name"):
            fails.append("%s: metric 记录缺 name（id=%s）" % (fname, rec.get("id")))
        if rec.get("values") is None:
            fails.append("%s: metric 记录缺 values（id=%s）" % (fname, rec.get("id")))
        elif not rec.get("values_source"):
            fails.append("%s: metric 的 values 无来源标记（id=%s）" % (fname, rec.get("id")))
        if rec.get("unit") is None and rec.get("unit_status") != "unknown":
            fails.append("%s: metric unit 缺失但 status 非法（id=%s）" % (fname, rec.get("id")))


def _a2_check_mapping(entries, fails):
    """A2 映射表侧：每个数据集与每条记录都须有契约型。"""
    for e in entries:
        if e["contract_type"] not in S.CONTRACT_TYPES:
            fails.append("%s: 无契约型（contract_type=%s）" % (e["file"], e["contract_type"]))
        for r in e.get("records", []):
            if r["type"] not in S.CONTRACT_TYPES and r["type"] != S.AUXILIARY:
                fails.append("%s: 记录 %s 未定型（%s）" % (e["file"], r["path"], r["type"]))


def check_a2_no_untyped():
    """A2：零未定型残留（映射表 + 产物双查）。"""
    fails = []
    mapping = _load(MAP_PATH)
    _a2_check_mapping(mapping["datasets"], fails)
    n = len(mapping["datasets"])
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for ctype in S.CONTRACT_TYPES:
            for rec in obj.get(ctype) or []:
                _a2_check_record_required(p.name, ctype, rec, fails)
    return n, fails


def _source_coded_relations():
    """源数据集里的编码关系边计数：(source, target, rule) → 条数。"""
    import collections
    counter = collections.Counter()

    def walk(obj):
        if isinstance(obj, dict):
            rule = obj.get("rule")
            if (isinstance(rule, str) and rule in S.RELATION_TYPES
                    and "source" in obj and "target" in obj):
                counter[(str(obj.get("source")), str(obj.get("target")), rule)] += 1
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    for p in _source_files():
        try:
            walk(_load(p))
        except Exception:
            continue
    return counter


def _contract_coded_relations():
    """契约产物里的编码关系边计数：(source, target, type) → 条数。"""
    import collections
    counter = collections.Counter()
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for rec in obj.get("relation") or []:
            t = rec.get("type")
            if t in S.RELATION_TYPES:
                counter[(str(rec.get("source")), str(rec.get("target")), t)] += 1
    return counter


def _collect_enums(obj, types, bands):
    """递归收集源里的关系类型编号（E-xx）与权重档编号（W-x）。"""
    if isinstance(obj, dict):
        rule = obj.get("rule")
        if isinstance(rule, str) and re.match(r"^E-\d\d$", rule):
            types.add(rule)
        wb = obj.get("weight_basis")
        if isinstance(wb, str) and re.match(r"^W-\d$", wb):
            bands.add(wb)
        for v in obj.values():
            _collect_enums(v, types, bands)
    elif isinstance(obj, list):
        for v in obj:
            _collect_enums(v, types, bands)


def _a3_check_source_domain(fails):
    """A3a：源里出现的 E-xx / W-x 须都在枚举值域内。"""
    src_types = set()
    src_bands = set()
    for p in _source_files():
        try:
            obj = _load(p)
        except Exception:
            continue
        _collect_enums(obj, src_types, src_bands)
    for t in sorted(src_types):
        if t not in S.RELATION_TYPES:
            fails.append("源出现非枚举关系类型 %s（枚举值域 %s）" % (t, ",".join(S.RELATION_TYPES)))
    for b in sorted(src_bands):
        if b not in S.WEIGHT_BANDS:
            fails.append("源出现非枚举权重档 %s（枚举值域 %s）" % (b, ",".join(S.WEIGHT_BANDS)))
    return len(src_types) + len(src_bands)


def _a3_check_coding_doc(fails):
    """A3b：枚举值域须逐字见于 CODING.md 正本。"""
    doc = CODING_DOC.read_text(encoding="utf-8")
    for t in S.RELATION_TYPES:
        if t not in doc:
            fails.append("枚举 %s 在 CODING.md 正本中不存在（逐字对拍失败）" % t)
        label = S.RELATION_TYPE_LABELS[t]
        if label not in doc:
            fails.append("枚举 %s 的中文标签「%s」不在 CODING.md" % (t, label))
    for b in S.WEIGHT_BANDS:
        if b not in doc:
            fails.append("权重档 %s 在 CODING.md 正本中不存在" % b)
    return len(S.RELATION_TYPES) + len(S.WEIGHT_BANDS)


def _a3_check_coded_edges(fails):
    """A3c：源里的每条编码关系边，契约产物须同样存在且 E 枚举一致。"""
    src_rel = _source_coded_relations()
    cp_rel = _contract_coded_relations()
    for key, cnt in sorted(src_rel.items()):
        got = cp_rel.get(key)
        if got is None:
            fails.append("编码关系边在契约产物中丢失：%s（源 %d 条）" % (key[2], cnt))
        elif got != cnt:
            fails.append("编码关系边数量不一致：%s 源 %d 条 vs 契约 %d 条" % (key[2], cnt, got))
    return len(src_rel)


def _a3_check_product_types(fails):
    """A3d：契约产物侧的编码关系 type 必属 E 枚举（freeform 除外）。"""
    n = 0
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for rec in obj.get("relation") or []:
            kind = rec.get("relation_type_kind")
            n += 1
            if kind in ("coded", "label") and rec.get("type") not in S.RELATION_TYPES:
                fails.append("%s: 编码关系 type 非枚举值 %s" % (p.name, rec.get("type")))
    return n


def check_a3_enums():
    """A3：枚举零丢失（含示例级对拍·源 ↔ 契约双向）。"""
    fails = []
    n = _a3_check_source_domain(fails)
    n += _a3_check_coding_doc(fails)
    n += _a3_check_coded_edges(fails)
    n += _a3_check_product_types(fails)
    return n, fails


def _iter_product_records(ctypes):
    """逐产物逐型逐记录迭代 → (文件名, 型, 记录)。"""
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for ctype in ctypes:
            for rec in obj.get(ctype) or []:
                yield p.name, ctype, rec


def _a4_check_one_weight(fname, rec, fails):
    """A4 单条记录的权重校验（档位对拍 / 连续按区间 / fail-closed）。"""
    wk = rec.get("weight_kind")
    if wk is None:
        # fail-closed（盲审 B1 根修）：weight/weight_band 任一存在而 weight_kind 缺失
        # ⇒ 整条量纲校验会被跳过 ⇒ 判红（防静默抹除权重语义）
        if any(rec.get(k) is not None for k in ("weight", "weight_band")):
            fails.append("%s: 权重字段存在但 weight_kind 缺失（量纲校验被跳过·fail-closed）" % fname)
        return 0
    wv = rec.get("weight")
    if wk == "band":
        if rec.get("weight_band") is None:
            fails.append("%s: 档位权重不落 W-1~W-4（值 %s）" % (fname, wv))
            return 1
        band = S.WEIGHT_BANDS.get(rec.get("weight_band"))
        if band is None or wv is None or abs(float(wv) - band) > 1e-9:
            fails.append("%s: 档位权重事实不符（weight=%s vs %s=%s）"
                         % (fname, wv, rec.get("weight_band"), band))
        return 1
    if rec.get("weight_scale_status") == "unknown":
        fails.append("%s: 连续权重未声明量纲·未验证不可放行（值 %s）" % (fname, wv))
    elif rec.get("weight_invalid") is not None:
        fails.append("%s: 权重 %s 越界量纲 %s"
                     % (fname, rec.get("weight_invalid"), rec.get("weight_scale")))
    return 1


def check_a4_scales():
    """A4：量纲合法（档位对拍 / 连续按区间 / 未声明 ⇒ 未验证不可放行）。"""
    fails = []
    n = 0
    for fname, _ctype, rec in _iter_product_records(("relation", "entity", "event", "metric")):
        n += _a4_check_one_weight(fname, rec, fails)
    return n, fails


def check_a5_single_root():
    """A5：派生根唯一（全仓无 dataset/derived/）。"""
    fails = []
    n = 0
    bad = ROOT / "dataset" / "derived"
    n += 1
    if bad.exists():
        fails.append("存在第二派生根：dataset/derived/（派生只读包应唯一为 modernization/content/）")
    n += 1
    if not _contract_dir().exists():
        fails.append("契约层缺失：modernization/content/contract/")
    return n, fails


def check_chapter_rules():
    """共享语义：回目 1–100·禁 0 哨兵；null 须有 chapter_scope。"""
    fails = []
    n = 0
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for ctype in ("event", "relation", "entity"):
            for rec in obj.get(ctype) or []:
                if "chapter" not in rec:
                    continue
                n += 1
                v = rec.get("chapter")
                if rec.get("chapter_invalid") is not None:
                    fails.append("%s: 回目非法 %s（禁 0 哨兵·限 1–100）" % (p.name, rec.get("chapter_invalid")))
                elif v is None and not rec.get("chapter_scope"):
                    fails.append("%s: chapter=null 缺 chapter_scope" % p.name)
    return n, fails


def _check_one_evidence(fname, ctype, rec, fails):
    """单条记录的 evidence / unit 合法性。"""
    ev = rec.get("evidence")
    if ev is not None and ev not in S.EVIDENCE_LEVELS:
        fails.append("%s: evidence 非枚举值 %s" % (fname, ev))
    if ev is None and rec.get("evidence_status") not in (None, "unknown"):
        fails.append("%s: evidence_status 非法 %s" % (fname, rec.get("evidence_status")))
    if ctype == "metric" and rec.get("unit") is None and rec.get("unit_status") != "unknown":
        fails.append("%s: metric unit 缺失但 status 非法 %s" % (fname, rec.get("unit_status")))


def check_evidence_unit():
    """共享语义：evidence 值须在枚举内或为 null+status；unit 不得臆造。"""
    fails = []
    n = 0
    for fname, ctype, rec in _iter_product_records(S.CONTRACT_TYPES):
        n += 1
        _check_one_evidence(fname, ctype, rec, fails)
    return n, fails


def _a6_check_mapping_vs_expectations(exp_map, fails):
    """A6b：映射表须与冻结期望集逐条一致。"""
    n = 0
    if not MAP_PATH.exists():
        fails.append("映射表缺失：%s" % MAP_PATH)
        return n
    mapping = _load(MAP_PATH)
    for e in mapping["datasets"]:
        v = exp_map.get(e["file"])
        if v is None:
            fails.append("映射表多出期望集未含的文件：%s" % e["file"])
            continue
        exp_recs = {r["path"]: (r["type"], r["count"]) for r in v["records"]}
        for r in e["records"]:
            n += 1
            got = exp_recs.get(r["path"])
            if got is None:
                fails.append("映射表 %s::%s 不在期望集中" % (e["file"], r["path"]))
            elif got[0] != r["type"] or got[1] != r["count"]:
                fails.append("映射表 %s::%s 与期望集不一致（%s/%s vs %s/%s）"
                            % (e["file"], r["path"], r["type"], r["count"], got[0], got[1]))
    return n


def _a6_product_counts(obj):
    """产物实际：source_path → {型: 条数}。"""
    got = {}
    for ctype in S.CONTRACT_TYPES:
        for rec in obj.get(ctype) or []:
            sp = rec.get("source_path") or ""
            bucket = got.setdefault(sp, {})
            bucket[ctype] = bucket.get(ctype, 0) + 1
    return got


def _a6_check_one_path(fname, path, got, fails):
    """A6c：单路径的实际桶类型与条数须与期望一致。"""
    per_type = got.get(path) or {}
    actual_type = None
    actual_count = 0
    for ctype, c in per_type.items():
        if c:
            actual_type = ctype
            actual_count = c
            break
    return actual_type, actual_count


def _a6_check_products(exp_map, fails):
    """A6c/A6d：产物须与期望集逐条一致（类型+数量）**且**产物多出的路径也判红。"""
    n = 0
    for f, v in exp_map.items():
        cp = _contract_dir() / pathlib.Path(f).name
        if not cp.exists():
            continue
        fname = pathlib.Path(f).name
        got = _a6_product_counts(_load(cp))
        for r in v["records"]:
            if r["type"] == S.AUXILIARY:
                continue
            n += 1
            actual_type, actual_count = _a6_check_one_path(fname, r["path"], got, fails)
            if actual_type != r["type"]:
                fails.append("产物 %s::%s 实际桶类型 %s ≠ 期望 %s"
                            % (fname, r["path"], actual_type, r["type"]))
            elif actual_count != r["count"]:
                fails.append("产物 %s::%s 数量 %d ≠ 期望 %d"
                            % (fname, r["path"], actual_count, r["count"]))
        exp_paths = {r["path"] for r in v["records"]}
        for sp in sorted(got.keys()):
            n += 1
            if sp not in exp_paths:
                fails.append("产物 %s 含期望集未登记的记录路径「%s」" % (fname, sp))
    return n


def check_a6_expectations():
    """A6：按**独立冻结期望集**逐条对拍（路径 → 契约型 + 条数）。

    防同口径假绿：期望集由人工核定（contract_expectations.json），**不依赖**
    contract_schema.detect_record_type；映射表与产物均须与之一致。
    """
    fails = []
    exp_map = _load(EXPECT_PATH)["datasets"]
    n = 0
    if len(exp_map) != EXPECTED_TOTAL:
        fails.append("期望集覆盖 %d 份 ≠ %d" % (len(exp_map), EXPECTED_TOTAL))
    n += _a6_check_mapping_vs_expectations(exp_map, fails)
    n += _a6_check_products(exp_map, fails)
    return n, fails


def check_a7_source_drift():
    """A7 源漂移：契约产物的 source_sha 须等于源文件当前内容哈希。

    （盲审 F7 根修：S5 原本只挂在 modernization/tools/check_content_sync.py，
    该脚本**未进 verify_delivery 交付门禁链** ⇒「源改未重跑即报 drift」在交付链内不生效。
    本判据把同一能力放进契约门禁（第 86 槽）⇒ 交付链内即生效。）
    """
    fails = []
    n = 0
    for p in _source_files():
        n += 1
        cp = _contract_dir() / p.name
        if not cp.exists():
            continue
        meta = (_load(cp).get("meta") or {})
        want = source_content_sha256(p.read_bytes())
        if meta.get("source_sha") != want:
            fails.append("%s: 契约产物 source_sha 与源不一致（源已改·须重跑 contract.py）" % p.name)
    return n, fails


def check_a8_id_unique():
    """A8 id 唯一性：同一 (记录路径, id) 不得重复（盲审 F6：420 条重复 id）。

    口径说明：id 的唯一范围是**记录路径内**——同一实体出现在多个记录数组
    （如 cave-estate 的 caves / by_region / top_luxury / by_owner_rank）是**正常的
    多视图复用**，不构成重复。主键 = (source_path, id)。
    """
    fails = []
    n = 0
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for ctype in S.CONTRACT_TYPES:
            seen = {}
            for rec in obj.get(ctype) or []:
                n += 1
                rid = rec.get("id")
                if rid is None:
                    continue
                key = (rec.get("source_path") or "", rid)
                seen[key] = seen.get(key, 0) + 1
            for (sp, rid), c in seen.items():
                if c > 1:
                    fails.append("%s: %s 的 id「%s」在路径「%s」内重复 %d 次（主键须唯一）"
                                % (p.name, ctype, rid, sp, c))
    return n, fails


def check_a9_source_coverage():
    """A9 源记录块覆盖：源中每个「记录块」都须被期望集路径覆盖。

    （盲审 F3 根修：原判据只保证**文件级**覆盖（45/45），源内某些记录块
     如 phases.* 的记录本体、by_cause 聚合块等未被任何路径覆盖 ⇒ 缺口不可见不可测。
     本判据对源逐块枚举：块 = 顶层/嵌套的 dict（含 list 型子值）或 list[dict]。
     每个块要么被期望集登记（契约四型或 auxiliary），要么显式声明为「非记录块」。)
    """
    fails = []
    n = 0
    exp = _load(EXPECT_PATH)["datasets"]
    for f, v in exp.items():
        src = ROOT / f
        if not src.exists():
            continue
        obj = _load(src)
        covered = {r["path"] for r in v["records"]}
        for path, _ctype, _cnt in _source_blocks(obj):
            n += 1
            if path not in covered:
                fails.append("源记录块「%s::%s」未被期望集覆盖（契约层存在静默缺口）" % (f, path))
    return n, fails


def _source_blocks(obj, prefix="", depth=0, out=None):
    """枚举源里的记录块：dict（含 list 子值）或 list[dict] ⇒ 路径。"""
    if out is None:
        out = []
    if depth > 3:
        return out
    if isinstance(obj, dict):
        # **容器块**（含 list 型子值的 dict）本身不是记录块——其子数组才是
        # （如 network {nodes,links} ⇒ 记录块是 network.nodes / network.links）
        # 但 **dict 形态的记录**（无 list 子值·如 phases.forming {name,range,feature}
        # 与 detective.investigator）**是记录块**——盲审 F3 指出这类此前不在覆盖口径内。
        if prefix and not any(isinstance(v, list) for v in obj.values()):
            out.append((prefix, None, 1))
        for k, v in obj.items():
            if k in ("meta", "_schema"):
                continue
            _source_blocks(v, (prefix + "." + k).lstrip("."), depth + 1, out)
    elif isinstance(obj, list):
        if obj and isinstance(obj[0], dict):
            out.append((prefix, None, len(obj)))
        elif obj:
            out.append((prefix, None, len(obj)))
    return out


def check_a10_endpoint_refs():
    """A10 关系端点引用完整性（**阻断级**·W1556 T11/L-31 升级）。

    判据：relation 记录的每个端点须解析到节点——字符串端点 entity 桶 →
    登记表 node_pool 本地池兜底；整数端点按登记表 index_basis（position/id）
    与 cross_file 跨文件声明解析。解析失败即 FAIL（零悬挂常设纪律：
    新增含网络数据集入仓须先在 contract_topology.json 登记拓扑·用户
    2026-12-28 拍板）。

    历史：W1548 盲审实测 460/1476 悬挂 → 归一层 368/1476（WARN 覆盖率口径）；
    W1556 拓扑核定（本地池/序号基准/跨文件声明 + 5 份 sankey 转级 auxiliary）
    后清零（总数见汇总行·sankey 转级后 relation 端点分母相应缩小）。
    """
    total = 0
    fails = []
    for p in sorted(_contract_dir().glob("*.json")):
        obj = _load(p)
        for rec in obj.get("relation") or []:
            for side in ("source", "target"):
                if rec.get(side) is None:
                    continue
                total += 1
                if rec.get(side + "_unresolved"):
                    fails.append("%s: relation 端点悬挂（id=%s·%s=%s）"
                                 % (p.name, rec.get("id"), side, rec.get(side)))
    return total, fails


def _topo_registry_violations(topo, exp):
    """拓扑登记表 ↔ 冻结期望集一致性（纯函数·可单测负例）。

    T1 登记数据集键须在期望集内；
    T2 arrays 键须为该数据集 relation 型路径（登记跟随定型）；
    T3 登记数据集的每个 relation 型路径都须有 arrays 条目（逐数据集全覆盖）；
    T4 viz_rulings 路径须已在期望集定型为 auxiliary（裁定已落地·否则登记与
       冻结集脱钩——转级须两处同步改，单改一处即红）；
    T5 node_pool.pool_path / cross_file 目标数组须为期望集登记路径；
    T6 index_basis 枚举 {position, id}。
    """
    fails = []
    datasets = topo.get("datasets") or {}
    n = 0
    for f, cfg in sorted(datasets.items()):
        n += 1
        v = exp.get(f)
        if v is None:
            fails.append("T1 登记数据集不在期望集：%s" % f)
            continue
        rel_paths = {r["path"] for r in v["records"] if r["type"] == "relation"}
        exp_paths = {r["path"] for r in v["records"]}
        arrays = cfg.get("arrays") or {}
        for ap, acfg in sorted(arrays.items()):
            n += 1
            if ap not in rel_paths:
                fails.append("T2 %s::%s 非 relation 型路径（登记须跟随期望集定型）" % (f, ap))
            if (acfg.get("index_basis") or "position") not in ("position", "id"):
                fails.append("T6 %s::%s index_basis 非法：%s" % (f, ap, acfg.get("index_basis")))
            for pool in acfg.get("node_pool") or []:
                pp = pool.get("pool_path")
                n += 1
                if pp not in exp_paths:
                    fails.append("T5 %s::%s node_pool 路径未登记：%s" % (f, ap, pp))
            ref = acfg.get("cross_file")
            if ref is not None:
                n += 1
                tgt = exp.get(ref.get("dataset") or "")
                tgt_paths = {r["path"] for r in (tgt or {}).get("records", [])}
                if tgt is None or ref.get("array") not in tgt_paths:
                    fails.append("T5 %s::%s cross_file 目标未登记：%s::%s"
                                 % (f, ap, ref.get("dataset"), ref.get("array")))
        for ap in sorted(rel_paths - set(arrays)):
            fails.append("T3 %s relation 路径未登记拓扑：%s" % (f, ap))
        for rv in cfg.get("viz_rulings") or []:
            n += 1
            rp = rv.get("path")
            rtype = next((r["type"] for r in v["records"] if r["path"] == rp), None)
            if rtype != "auxiliary":
                fails.append("T4 %s::%s 裁定 %s 未落地（期望集定型=%s·须同步转级）"
                             % (f, rp, rv.get("ruling"), rtype))
    return n, fails


def check_a12_topology_registry():
    """A12 拓扑核定登记表一致性（W1556·T11 新增）。

    登记表（contract_topology.json）是关系端点拓扑的**裁定正本**：逐数据集
    声明节点池/序号基准/跨文件引用/可视化转级裁定。本判据把登记表与冻结
    期望集的耦合机械化（T1-T6·见 _topo_registry_violations）——转级裁定
    单改登记表或单改期望集都会红，防两处漂移。
    """
    fails = []
    if not TOPOLOGY_PATH.exists():
        # 登记表可选：全仓 relation 数组都走通用解析时合法；但任何数据集一旦
        # 出现悬挂，A10 必红——零悬挂纪律下登记表事实上必在。
        return 0, fails
    topo = _load(TOPOLOGY_PATH)
    exp = _load(EXPECT_PATH)["datasets"]
    n, fs = _topo_registry_violations(topo, exp)
    fails.extend(fs)
    return n, fails


def _a11_check_map_consistency(fails):
    """A11①：映射表须与冻结期望集一致（由 gen_contract_map.py --check 判定）。"""
    import subprocess
    gen = TOOLS / "gen_contract_map.py"
    if not gen.exists():
        fails.append("映射表生成器缺失：modernization/tools/gen_contract_map.py")
        return 0
    r = subprocess.run([sys.executable, str(gen), "--check"],
                       capture_output=True, text=True, cwd=str(ROOT), timeout=120)
    if r.returncode != 0:
        fails.append("映射表与冻结期望集不一致（跑 modernization/tools/gen_contract_map.py 重建）")
    return 1


def _resolve_src_value(obj, path):
    """按点号路径取源内**原值**（dict 保持 dict·不包成 list）。"""
    arr = obj
    for part in path.split("."):
        if isinstance(arr, dict) and part in arr:
            arr = arr[part]
        else:
            return None
    return arr


def _resolve_src_array(obj, path):
    """按点号路径取源内数组；取不到返回 None。"""
    arr = obj
    for part in path.split("."):
        if isinstance(arr, dict) and part in arr:
            arr = arr[part]
        else:
            return None
    if isinstance(arr, list):
        return arr
    if isinstance(arr, dict):
        return [arr]  # 单对象形态（盲审 B4）
    return None


def _a11_check_aux_content(fname, obj, prod, v, fails):
    """A11②：auxiliary 内容须与源数组等值（不只是路径/条数）。"""
    n = 0
    aux_meta = {a["path"]: a for a in (prod.get("meta") or {}).get("auxiliary") or []}
    for r in v["records"]:
        if r["type"] != S.AUXILIARY:
            continue
        arr = _resolve_src_value(obj, r["path"])
        if arr is None:
            continue
        n += 1
        got = aux_meta.get(r["path"])
        if got is None:
            fails.append("产物 %s 缺 auxiliary 块「%s」" % (fname, r["path"]))
            continue
        content = got.get("content")
        if content is None:
            fails.append("产物 %s 的 auxiliary 块「%s」未保留内容" % (fname, r["path"]))
        elif json.dumps(content, ensure_ascii=False, sort_keys=True) != json.dumps(arr, ensure_ascii=False, sort_keys=True):
            fails.append("产物 %s 的 auxiliary 块「%s」内容与源不等值" % (fname, r["path"]))
    return n


def _a11_check_no_fabrication(fname, obj, prod, v, fails):
    """A11③：不得臆造/篡改——unit、values、name、evidence 须与源一致。"""
    n = 0
    src_recs = {}
    for m in v["records"]:
        if m["type"] == S.AUXILIARY:
            continue
        arr = _resolve_src_array(obj, m["path"])
        if arr is not None:
            src_recs[m["path"]] = arr
    for ctype in S.CONTRACT_TYPES:
        for rec in (prod.get(ctype) or []):
            sp = rec.get("source_path")
            si = rec.get("source_index")
            arr = src_recs.get(sp)
            if not arr or si is None or si >= len(arr):
                continue
            s0 = arr[si]
            if not isinstance(s0, dict):
                continue
            n += 1
            _a11_check_one_fabrication(fname, ctype, rec, sp, si, s0, fails)
    return n


def _a11_check_one_fabrication(fname, ctype, rec, sp, si, s0, fails):
    """单条记录的源值对拍（unit / values / name / evidence）。"""
    if ctype == "metric":
        su = s0.get("unit")
        pu = rec.get("unit")
        if (su if su not in (None, "") else None) != pu:
            fails.append("产物 %s metric 记录（%s#%s）的 unit「%s」与源不一致（源=%s）·不得臆造"
                         % (fname, sp, si, pu, su))
        vsrc = rec.get("values_source")
        if vsrc and vsrc in s0 and s0.get(vsrc) != rec.get("values"):
            fails.append("产物 %s metric 记录（%s#%s）的 values「%s」与源 %s 不一致（源=%s）·不得篡改"
                         % (fname, sp, si, rec.get("values"), vsrc, s0.get(vsrc)))
    if ctype == "entity":
        nsrc = rec.get("name_source")
        if nsrc and nsrc in s0 and s0.get(nsrc) != rec.get("name"):
            fails.append("产物 %s entity 记录（%s#%s）的 name「%s」与源 %s 不一致（源=%s）·不得篡改"
                         % (fname, sp, si, rec.get("name"), nsrc, s0.get(nsrc)))
    se = s0.get("evidence")
    pe = rec.get("evidence")
    if (se if se in S.EVIDENCE_LEVELS else None) != pe:
        fails.append("产物 %s %s 记录（%s#%s）的 evidence「%s」与源不一致（源=%s）·不得臆造"
                     % (fname, ctype, sp, si, pe, se))


def check_a11_map_and_aux_content():
    """A11 映射表与 auxiliary 内容一致性。

    ① **映射表须与冻结期望集一致**（由 gen_contract_map.py --check 判定）
       ——否则映射表可脱离冻结集漂移 ⇒ 与判定逻辑脱钩（盲审要求）。
    ② **auxiliary 内容须与源数组等值**（不只是路径/条数）
       ——否则 auxiliary 内容被删改仍会绿灯（盲审要求）。
    ③ **不得臆造/篡改**：unit、values、name、evidence 须与源一致。
    """
    fails = []
    n = _a11_check_map_consistency(fails)
    exp = _load(EXPECT_PATH)["datasets"]
    for f, v in exp.items():
        src = ROOT / f
        if not src.exists():
            continue
        cp2 = _contract_dir() / pathlib.Path(f).name
        if not cp2.exists():
            continue
        obj = _load(src)
        prod = _load(cp2)
        fname = pathlib.Path(f).name
        n += _a11_check_aux_content(fname, obj, prod, v, fails)
        n += _a11_check_no_fabrication(fname, obj, prod, v, fails)
    return n, fails


CHECKS = (
    ("A1 覆盖", check_a1_covered),
    ("A11 映射表与aux内容", check_a11_map_and_aux_content),
    ("A10 端点引用完整性", check_a10_endpoint_refs),
    ("A12 拓扑登记表一致性", check_a12_topology_registry),
    ("A9 源记录块覆盖", check_a9_source_coverage),
    ("A6 冻结期望集对拍", check_a6_expectations),
    ("A7 源漂移", check_a7_source_drift),
    ("A8 id 唯一", check_a8_id_unique),
    ("A2 零无类型", check_a2_no_untyped),
    ("A3 枚举零丢失", check_a3_enums),
    ("A4 量纲合法", check_a4_scales),
    ("A5 派生根唯一", check_a5_single_root),
    ("共享语义·回目", check_chapter_rules),
    ("共享语义·evidence/unit", check_evidence_unit),
)


def run_all():
    """跑全部判据 → (汇总行, 失败列表)。"""
    fails = []
    total = 0
    parts = []
    for name, fn in CHECKS:
        n, fs = fn()
        total += n
        fails.extend("%s: %s" % (name, f) for f in fs)
        parts.append("%s %d" % (name, n))
    line = "%s%d 项判据 · 抽样 %d · %s" % (MARKER, len(CHECKS), total, "OK" if not fails else "FAIL %d" % len(fails))
    return line, fails


def _write_product(target, name, obj):
    """写回产物副本。"""
    (target / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                               encoding="utf-8")


def _inject_weight(target):
    """越界 weight（连续权重越出声明量纲）。"""
    p = target / "character-relationship-3d.json"
    if not p.exists():
        return
    o = _load(p)
    for rec in o.get("relation") or []:
        rec["weight_kind"] = "continuous"
        rec["weight_scale"] = "0-1"
        rec["weight"] = 99.0
        rec["weight_invalid"] = 99.0
        rec.pop("weight_band", None)
        break
    _write_product(target, p.name, o)


def _inject_enum(target):
    """非法 relation 枚举（E-99）。"""
    for nm in ("character-relationship-3d.json", "edge-wukong-tangseng.json"):
        p = target / nm
        if not p.exists():
            continue
        o = _load(p)
        rels = o.get("relation") or []
        if rels:
            rels[0]["type"] = "E-99"
            rels[0]["type_freeform"] = False
            rels[0]["relation_type_kind"] = "label"
            _write_product(target, nm, o)
            return


def _inject_chapter(target):
    """chapter=0 哨兵。"""
    for nm in ("81-hardships.json", "timeline.json"):
        p = target / nm
        if not p.exists():
            continue
        o = _load(p)
        evs = o.get("event") or []
        if evs:
            evs[0]["chapter"] = 0
            evs[0]["chapter_invalid"] = 0
            _write_product(target, nm, o)
            return


def _inject_missing_id(target):
    """entity 缺 id（必填缺失）。"""
    p = target / "characters.json"
    if not p.exists():
        return
    o = _load(p)
    ents = o.get("entity") or []
    if ents:
        ents[0]["id"] = None
        _write_product(target, p.name, o)


def _inject_missing_unit(target):
    """metric 缺 unit 且未标 unit_status。"""
    for nm in ("heaven-power-network.json", "monster-hierarchy-network.json"):
        p = target / nm
        if not p.exists():
            continue
        o = _load(p)
        ms = o.get("metric") or []
        if ms:
            ms[0]["unit"] = None
            ms[0].pop("unit_status", None)
            _write_product(target, nm, o)
            return


def _inject_extra(target):
    """产物多出一条期望集未登记的记录路径（A6 反向对拍）。"""
    p = target / "characters.json"
    if not p.exists():
        return
    o = _load(p)
    ents = o.get("entity") or []
    if ents:
        bad = dict(ents[0])
        bad["source_path"] = "not_in_expectations"
        bad["id"] = "ghost-record"
        ents.append(bad)
        _write_product(target, p.name, o)


def _inject_band_fact(target):
    """weight 值与自述档位事实不符。"""
    p = target / "character-relationship-3d.json"
    if not p.exists():
        return
    o = _load(p)
    for rec in o.get("relation") or []:
        if rec.get("weight_band"):
            rec["weight"] = 0.75
            rec.pop("weight_invalid", None)
            break
    _write_product(target, p.name, o)


def _inject_no_kind(target):
    """删 weight_kind ⇒ 量纲校验被跳过（fail-closed 判据）。"""
    p = target / "character-relationship-3d.json"
    if not p.exists():
        return
    o = _load(p)
    for rec in o.get("relation") or []:
        if rec.get("weight_kind"):
            rec.pop("weight_kind", None)
            break
    _write_product(target, p.name, o)


def _inject_values(target):
    """篡改 metric values。"""
    p = target / "narratology-12d-network.json"
    if not p.exists():
        return
    o = _load(p)
    for rec in o.get("metric") or []:
        if rec.get("values") is not None:
            rec["values"] = 999
            break
    _write_product(target, p.name, o)


def _inject_endpoint(target):
    """relation 端点悬挂（A10 阻断判据·W1556 升级后必红）。"""
    p = target / "character-relationship-3d.json"
    if not p.exists():
        return
    o = _load(p)
    for rec in o.get("relation") or []:
        rec["target_unresolved"] = True
        break
    _write_product(target, p.name, o)


#: 坏数据类别 → 注入函数（每类一个函数·分派表）
INJECTORS = {
    "weight": _inject_weight,
    "enum": _inject_enum,
    "chapter": _inject_chapter,
    "id": _inject_missing_id,
    "unit": _inject_missing_unit,
    "extra": _inject_extra,
    "bandfact": _inject_band_fact,
    "nokind": _inject_no_kind,
    "values": _inject_values,
    "endpoints": _inject_endpoint,
}


def _inject_bad_records(target: pathlib.Path, kind: str):
    """在产物副本中注入指定类别的坏记录（分派到每类一个注入函数）。"""
    fn = INJECTORS.get(kind)
    if fn is None:
        raise ValueError("未知坏数据类别：%s" % kind)
    fn(target)


def _run_against(contract_dir: pathlib.Path):
    """在指定产物目录上跑全部判据 → (汇总行, 失败列表)。"""
    global CONTRACT_DIR_OVERRIDE
    prev = CONTRACT_DIR_OVERRIDE
    CONTRACT_DIR_OVERRIDE = contract_dir
    try:
        return run_all()
    finally:
        CONTRACT_DIR_OVERRIDE = prev


def _self_test():
    """负样本自证：**在真实产物副本上注入坏记录** ⇒ 对应判据必红。

    不只测辅助函数——须证明整条 `--gate` 链路对坏数据返回非零（缺一即判脚本无效）。
    副本写入临时目录，原产物不动。
    """
    import shutil
    import tempfile
    results = []

    # 负例 1：越界 weight（连续权重越出声明量纲）
    ok = not S.in_weight_scale(99.0, "0-1")
    results.append(("越界 weight 必红", ok))

    # 负例 2：非法 relation 枚举
    ok = "E-99" not in S.RELATION_TYPES and "E-09" not in S.RELATION_TYPES
    results.append(("非法 relation 枚举必红", ok))

    # 负例 3：chapter=0 哨兵
    ok = not S.chapter_ok(0) and S.chapter_ok(1) and S.chapter_ok(100)
    results.append(("chapter=0 哨兵必红", ok))

    # 负例 4：档位权重不落 W-1~W-4
    ok = S.relation_band(0.5) is None and S.relation_band(1.0) == "W-1"
    results.append(("非档位权重必红", ok))

    # 负例 5：回目字符串越界
    ok = not S.chapter_ok(0) and not S.chapter_ok(101)
    results.append(("回目越界必红", ok))

    # 负例 6：拓扑登记表裁定与期望集脱钩（A12·W1556）
    ok = bool(_topo_registry_violations(
        {"datasets": {"dataset/x.json": {"arrays": {}, "viz_rulings": [
            {"path": "a.sankey", "ruling": "auxiliary"}]}}},
        {"dataset/x.json": {"records": [{"path": "a.sankey", "type": "relation"}]}}))
    results.append(("登记表裁定未落地必红", ok))

    # ---- 端到端：真实产物副本注入坏记录 ⇒ --gate 必须非零 ----
    tmpdir = pathlib.Path(tempfile.mkdtemp(prefix="contract_selftest_"))
    try:
        for kind in ("weight", "enum", "chapter", "id", "unit", "extra", "bandfact",
                     "nokind", "values", "endpoints"):
            backup = pathlib.Path(tmpdir / ("c_" + kind))
            shutil.copytree(CONTRACT_DIR, backup)
            try:
                _inject_bad_records(backup, kind)
                line, fails = _run_against(backup)
                ok = bool(fails)
                results.append(("真实产物副本注入[%s] ⇒ gate 非零" % kind, ok))
                print("  注入 %-8s ⇒ FAIL %d 条（示例：%s）" % (kind, len(fails), fails[0] if fails else "-"))
            finally:
                shutil.rmtree(backup, ignore_errors=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    print("== 契约门禁负样本自证 ==")
    allok = True
    for name, ok in results:
        print("  %s %s" % ("OK  " if ok else "FAIL", name))
        allok = allok and ok
    print("== 自证结论：%s ==" % ("全部可判红·脚本有效" if allok else "存在不可判红项·脚本无效"))
    return 0 if allok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", action="store_true", help="门禁模式：退出码 0/1 + 汇总行")
    ap.add_argument("--self-test", action="store_true", help="负样本自证")
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()

    line, fails = run_all()
    for f in fails:
        print("FAIL  %s" % f)
    print(line)
    if args.gate:
        return 0 if not fails else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
