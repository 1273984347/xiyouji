#!/usr/bin/env python3
"""contract.py — 统一数据契约化工具（W1548 · Taste-Skill 重设计数据层）

读 `dataset/`（唯一编辑源·**只读**）→ 按 `contract_map.json` 的记录级定型
归一 → 写 `modernization/content/contract/`（派生只读包·禁手改）。

落点说明（W1548 根修 · 偏离 W1546 计划 §1.1 的理由）：
W1546 计划写「产物落 `modernization/content/dataset/`」，但该目录已被 W1538 的
`check_content_sync.py` S4 判据占用——S4 要求 `content/dataset/<name>.json` 与源
`dataset/<name>.json` **内容全等**。契约产物带 `meta` 三元组与按型归一记录，
写进去必然破坏 S4 等价判据。故契约产物落 `modernization/content/contract/`
（与 dataset 镜像并列的新层），派生根仍唯一 = `modernization/content/`。

记录级定型（W1548 根修 · 偏离 W1546 计划 §2.3 的理由）：
计划按「顶层含某键 ⇒ 该数据集为单一型」判定，但实测多数数据集是**复合型**
（同一 JSON 内并存 network/sankey/radar/timeline 多种记录数组）。故改为
**记录级定型**：一个数据集可含多型记录，`contract_type` 取 primary 型。

用法：
    python modernization/tools/contract.py --detect            # 探测记录级定型（写 stdout·不落盘）
    python modernization/tools/contract.py --apply              # 写契约产物到 content/contract/
    python modernization/tools/contract.py --check              # 校验现有产物与源是否一致（不写）
    python modernization/tools/contract.py --help
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from datetime import UTC, datetime

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parent
REPO = MOD.parent
sys.path.insert(0, str(HERE))

import contract_schema as S  # noqa: E402

DATASET_DIR = REPO / "dataset"
CONTRACT_DIR = MOD / "content" / "contract"
MAP_PATH = HERE / "contract_map.json"
EXPECT_PATH = HERE / "contract_expectations.json"
#: 拓扑核定登记表（W1556·T11）：关系端点节点池/序号基准/跨文件引用/转级裁定的裁定正本
TOPOLOGY_PATH = HERE / "contract_topology.json"

#: 判定时跳过的元信息键（非记录数组）
META_KEYS = ("meta", "_schema", "deprecated", "deprecation_note", "replacement_page")


def source_content_sha256(raw: bytes) -> str:
    """源内容规范哈希：CRLF 归一为 LF 后取 SHA-256（与 git text=auto 文本规范化同口径）。

    根修：直接对 read_bytes() 原始磁盘字节取哈希时，Windows 工作树历史检出残留的 CRLF
    与 Linux CI 的 LF 会得到不同哈希（git 因规范化判工作树 clean），造成同一 commit
    在本地 A7 假红、在 CI 全绿。写入与校验三处（build_contract / check_content_sync /
    check_contract A7）必须共用本函数，保证哈希语义唯一来源。
    """
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def _load_json(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _load_topology():
    """拓扑核定登记表（W1556·T11）：缺失视为空表——未登记数据集走通用解析
    （entity 桶 + 数组序号表），已登记数据集按裁定执行；判据面一致性由
    check_contract.py A12 机械化。"""
    if not TOPOLOGY_PATH.exists():
        return {}
    return _load_json(TOPOLOGY_PATH)


def source_datasets():
    """源数据集清单：`dataset/*.json` + `dataset/entities/*.json`（45 份口径）。"""
    files = sorted(DATASET_DIR.glob("*.json")) + sorted((DATASET_DIR / "entities").glob("*.json"))
    return [p for p in files if p.name != "CODING.md"]


def _is_single_record(obj):
    """该 dict 自身是否像「一条记录」（而非容器）。

    判据：同时含 source+target（关系形）或含名字键（实体形）。
    用于识别「单个对象即一条记录」的源形态（如 edge-wukong-tangseng.edge）。
    """
    if not isinstance(obj, dict):
        return False
    keys = set(obj.keys())
    # 关系形：含 source+target（edge-wukong 的 edge·非数组）
    if "source" in keys and "target" in keys:
        return True
    # 实体形：含名字键**且无 list 型子值**（否则它是容器·须继续下钻）
    if keys & set(S.ENTITY_NAME_KEYS):
        return not any(isinstance(v, list) for v in obj.values())
    return False


def _walk_records(obj, prefix, out, depth=0):
    """递归收集记录数组：路径 → (型|None, 条数)。"""
    if depth > 3:
        return
    if isinstance(obj, dict):
        # **单个对象即一条记录**（如 edge-wukong-tangseng.edge·非数组）
        # ——W1548 盲审 F2 根修：原实现放在 dict 分支之后的 elif，属**不可达死代码**
        #    （前一支已捕获全部 dict）⇒ 探测器看不见单对象记录·按 detect 重生成映射表
        #    会静默丢失该记录而门禁仍绿。判定须在「继续下钻」之前完成：
        #    该 dict 自身像一条记录（source+target 或名字键）时记一条，且**不再下钻**。
        if prefix and _is_single_record(obj):
            ctype = S.detect_record_type(obj) or S.record_type_by_key(prefix.split(".")[-1])
            out.append((prefix, ctype, 1))
            # **不 return**：该 dict 自身是一条记录·但其内部仍可能有子记录数组
            # （如 edge.chapters / phases.*.key_events）⇒ 继续下钻
        for k, v in obj.items():
            if k in META_KEYS:
                continue
            _walk_records(v, (prefix + "." + k).lstrip("."), out, depth + 1)
    elif isinstance(obj, list):
        if obj and isinstance(obj[0], dict):
            ctype = S.detect_record_type(obj[0]) or S.record_type_by_key(prefix.split(".")[-1])
            out.append((prefix, ctype, len(obj)))
        else:
            out.append((prefix, None, len(obj)))


def _basis_text(ctype, obj, path):
    """写明判定所依据的源字段名（可复算）。"""
    parts = path.split(".")
    arr = obj
    for p in parts:
        if not isinstance(arr, dict) or p not in arr:
            break
        arr = arr[p]
    if not isinstance(arr, list) or not arr:
        return "记录数组为空"
    first = arr[0]
    if ctype == "relation":
        keys = [k for k in ("source", "target") if k in first]
        return "边含 " + " + ".join(keys)
    if ctype == "event":
        cf = S.chapter_field_name(first)
        ak = sorted(set(first) & set(S.EVENT_ACTOR_KEYS))
        return "条目含回目字段 " + str(cf) + (" + 参与者 " + ",".join(ak) if ak else "")
    if ctype == "entity":
        nm = [k for k in S.ENTITY_NAME_KEYS if k in first]
        return "条目含名字字段 " + (",".join(nm) if nm else "name")
    if ctype == "metric":
        uk = [k for k in ("unit", "method", "scale") if k in first]
        return "统计数组" + (" · 元信息 " + ",".join(uk) if uk else "")
    return "字段形状判定"


def _weight_scale_of(obj):
    """源声明的量纲（`_schema.weight_scale`），无则 None。"""
    if isinstance(obj, dict):
        sch = obj.get("_schema")
        if isinstance(sch, dict):
            return sch.get("weight_scale")
    return None


def detect_dataset(path: pathlib.Path):
    """探测单份数据集的记录级定型 → 映射条目草稿。"""
    obj = _load_json(path)
    records = []
    if isinstance(obj, dict):
        found = []
        _walk_records(obj, "", found)
        for p, ctype, n in found:
            if ctype is None:
                records.append({
                    "path": p,
                    "type": S.AUXILIARY,
                    "count": n,
                    "basis": "记录数组不含契约四型字段形状（名字键 / source+target / 回目号）·原样保留不归一",
                })
            else:
                records.append({
                    "path": p,
                    "type": ctype,
                    "count": n,
                    "basis": _basis_text(ctype, obj, p),
                })
    types = {r["type"] for r in records} - {S.AUXILIARY}
    primary = S.primary_type(types)
    rel = path.relative_to(REPO).as_posix()
    return {
        "file": rel,
        "contract_type": primary or S.AUXILIARY,
        "weight_scale": _weight_scale_of(obj),
        "records": records,
    }


def detect_all():
    """探测全部源数据集 → 映射表草稿。"""
    return [detect_dataset(p) for p in source_datasets()]


def _first_scalar(rec, keys):
    """按键序取首个非空标量值 → (key, value) 或 (None, None)。"""
    for key in keys:
        v = rec.get(key)
        if v not in (None, "") and not isinstance(v, (list, dict)):
            return key, v
    return None, None


def _derive_id_relation(rec):
    """关系 id：source|target 复合。"""
    src = rec.get("source")
    dst = rec.get("target")
    if src is not None and dst is not None:
        return "%s->%s" % (src, dst), "derived:source|target"
    return None, "missing"


def _derive_id_event(rec):
    """事件 id：自带标识 → 参与方+回目 → 回目+标题 → 回目+其他标量 → 序号锚 → 通用兜底。"""
    tk, tv = _first_scalar(rec, ("name", "n", "title", "full_title", "fullTitle"))
    if tk is not None:
        return "%s=%s" % (tk, tv), "derived:" + tk
    cf = S.chapter_field_name(rec)
    cv = rec.get(cf) if cf is not None else None
    ak, av = _first_scalar(rec, ("scholar", "critic", "commentator", "speaker", "role", "faction", "actor"))
    if ak is not None:
        if cv is not None:
            return "%s=%s|%s=%s" % (ak, av, cf, cv), "derived:%s|%s" % (ak, cf)
        return "%s=%s" % (ak, av), "derived:" + ak
    if cv is not None:
        label = rec.get("full_title") or rec.get("title") or rec.get("fullTitle") or ""
        if label:
            return "ch%s:%s" % (cv, label), "derived:chapter"
        ok, ov = _first_scalar(rec, ("monster", "owner", "event", "action", "desc", "summary",
                                     "hardship", "deity", "victim", "kind", "label"))
        if ok is not None:
            return "ch%s:%s=%s" % (cv, ok, ov), "derived:chapter|%s" % ok
        return "ch%s" % cv, "derived:chapter"
    for pk in S.EVENT_ID_PRIMARY_KEYS:
        pv = rec.get(pk)
        if pv in (None, "") or isinstance(pv, (list, dict)):
            continue
        tk2, tv2 = _first_scalar(rec, S.EVENT_TEXT_KEYS)
        if tk2 is not None:
            return "%s=%s|%s=%s" % (pk, pv, tk2, tv2), "derived:%s|%s" % (pk, tk2)
        return "%s=%s" % (pk, pv), "derived:%s" % pk
    key, val = _first_scalar(rec, sorted(rec.keys()))
    if key is not None:
        return "%s=%s" % (key, val), "derived:" + key
    return None, "missing"


def _derive_id_metric(rec):
    """metric id：主名 → 主名+维度 → 首个标量。"""
    dim_key, dim_val = _first_scalar(rec, ("group", "dimension", "origin", "fate", "realm",
                                          "stage", "type", "method", "category", "key"))
    for key in S.METRIC_NAME_KEYS:
        v = rec.get(key)
        if v not in (None, "") and not isinstance(v, (list, dict)):
            if dim_key is not None and dim_key != key:
                return "%s=%s|%s=%s" % (key, v, dim_key, dim_val), "derived:%s|%s" % (key, dim_key)
            return str(v), "derived:" + key
    if dim_key is not None:
        return str(dim_val), "derived:" + dim_key
    key, val = _first_scalar(rec, sorted(rec.keys()))
    if key is not None:
        return str(val), "derived:" + key
    return None, "missing"


def _derive_id_entity(rec):
    """entity id：源 id 类字段 → 名字键 → 首个标量。"""
    key, val = _first_scalar(rec, S.ENTITY_NAME_KEYS)
    if key is not None:
        return str(val), "derived:" + key
    key, val = _first_scalar(rec, sorted(rec.keys()))
    if key is not None:
        return str(val), "derived:" + key
    return None, "missing"


def _derive_id(ctype, rec):
    """派生确定性 id（不臆造·可复算）。

    顺序：源已有 id 类字段 → 类型相关复合键 → 仍无则 (None, "missing")，
    由校验器判红（**不以 null 占位冒充必填**）。
    """
    for key in S.ID_DERIVE_ORDER.get(ctype, ()):
        v = rec.get(key)
        if v not in (None, "") and not isinstance(v, (list, dict)):
            return str(v), "source:" + key
    if ctype == "relation":
        return _derive_id_relation(rec)
    if ctype == "event":
        return _derive_id_event(rec)
    if ctype == "metric":
        return _derive_id_metric(rec)
    if ctype == "entity":
        return _derive_id_entity(rec)
    return None, "missing"


def _derive_name(rec):
    """规范 name 字段：entity 用名字别名（celebrity_name/speaker/full_title…）派生。

    源的网络节点常把 id 当名字用（如 `{"id":"修行心性","type":"dim"}`·无独立 name 键）
    ⇒ 此时**用 id 确定性派生 name**（非臆造：id 本身即该节点的名字），记 name_source="derived:id"。
    """
    for key in S.ENTITY_NAME_KEYS:
        v = rec.get(key)
        if v not in (None, "") and not isinstance(v, (list, dict)):
            return v, key
    v = rec.get("id")
    if v not in (None, "") and not isinstance(v, (list, dict)):
        return str(v), "derived:id"
    return None, None


def _derive_metric_fields(rec, out):
    """metric 型：规范 name / unit / values（不臆造单位·缺失置 null + status）。"""
    name = None
    name_key = None
    for key in S.METRIC_NAME_KEYS:
        v = rec.get(key)
        if v not in (None, "") and not isinstance(v, (list, dict)):
            name, name_key = v, key
            break
    if name is None:
        # 兜底：按键名排序取首个非空标量（确定性·可复算）
        for key in sorted(rec.keys()):
            v = rec.get(key)
            if v not in (None, "") and not isinstance(v, (list, dict)):
                name, name_key = v, key
                break
    out["name"] = name
    if name_key:
        out["name_source"] = name_key
    vals = None
    vals_key = None
    for key in S.METRIC_VALUES_KEYS:
        if key in rec:
            vals = rec[key]
            vals_key = key
            break
    if vals is None:
        # 无 values 类字段 ⇒ 从**首个标量字段**确定性派生（按键名排序·记录来源）
        for key in sorted(rec.keys()):
            v = rec.get(key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                vals = v
                vals_key = key
                break
    out["values"] = vals
    if vals_key:
        out["values_source"] = vals_key
    u = rec.get("unit")
    out["unit"] = u if u not in (None, "") else None
    if u in (None, ""):
        out["unit_status"] = "unknown"


def _build_endpoint_index(obj):
    """建「父路径 → {数组序号: 节点 id}」映射（关系端点引用完整性用）。

    源的网络/桑基边可能用**数组序号**指端点（source=0,target=3），
    而节点 id 用**名字**（"传习录"）⇒ 端点无实体可解析（盲审实测 460/1476 悬挂）。
    本映射把序号解析为该节点数组对应位置的真实 id。
    键 = 节点数组的父路径（如 "sankey"）；值 = {序号: 节点 id}。
    """
    index = {}

    def add(parent, nodes):
        if not isinstance(nodes, list):
            return
        m = {}
        for i, nd in enumerate(nodes):
            if isinstance(nd, dict):
                nid = nd.get("id") or nd.get("name") or nd.get("label")
                if nid is not None and not isinstance(nid, (list, dict)):
                    m[i] = nid
        if m:
            index.setdefault(parent, {}).update(m)

    def walk(o, prefix):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in META_KEYS:
                    continue
                p = (prefix + "." + k).lstrip(".")
                if k in ("nodes", "entities") and isinstance(v, list):
                    parent = p.rsplit(".", 1)[0] if "." in p else ""
                    add(parent, v)
                walk(v, p)
        elif isinstance(o, list):
            for it in o:
                if isinstance(it, dict):
                    walk(it, prefix)

    walk(obj, "")
    return index


def _apply_evidence(rec, out):
    """evidence：源有且在枚举内 ⇒ 原值；否则置 null + status（不默认「文本事实」）。"""
    ev = rec.get("evidence")
    if ev in S.EVIDENCE_LEVELS:
        out["evidence"] = ev
        return
    if ev is not None:
        out["evidence_invalid"] = ev
    out["evidence"] = None
    out["evidence_status"] = "unknown"


def _apply_provenance(rec, out, ctx):
    """provenance：补齐四必填子字段。"""
    prov = dict(rec.get("provenance") or {})
    prov.setdefault("source", ctx["source"])
    prov.setdefault("batch", ctx["batch"])
    prov.setdefault("rule_version", ctx["rule_version"])
    prov.setdefault("boundary_note", ctx["boundary_note"])
    out["provenance"] = prov


def _apply_chapter(rec, out, ctype):
    """chapter：整数 1–100；字符串「第N回」归一；非回目标记 ⇒ null + 明确 scope。"""
    cf = S.chapter_field_name(rec)
    if cf is None:
        if ctype == "event":
            out["chapter"] = None
            out["chapter_scope"] = rec.get("chapter_scope") or S.chapter_scope_of(rec)
        return
    v = rec.get(cf)
    num = S.chapter_number(v)
    if num is not None and not isinstance(v, int):
        out["chapter_raw"] = v
        out["chapter"] = num
    else:
        out["chapter"] = v
    if out["chapter"] is not None and not S.chapter_ok(out["chapter"]):
        marker = str(out["chapter"]).strip()
        if marker in S.NON_CHAPTER_MARKERS:
            out["chapter_raw"] = marker
            out["chapter"] = None
            out["chapter_scope"] = rec.get("chapter_scope") or S.NON_CHAPTER_MARKERS[marker]
        else:
            out["chapter_invalid"] = out["chapter"]
    if out["chapter"] is None and not out.get("chapter_scope"):
        out["chapter_scope"] = rec.get("chapter_scope") or S.chapter_scope_of(rec)


def _apply_relation_type(rec, out):
    """relation 的 type：归一为 E-01~E-07；自由词标 type_freeform；无类型边合法。"""
    kind, value, src_field = S.relation_type_normalize(rec)
    out["relation_type_kind"] = kind
    out["relation_type_source"] = src_field
    if kind in ("coded", "label"):
        out["type"] = value
        out["type_freeform"] = False
    elif kind == "freeform":
        out["type"] = value
        out["type_freeform"] = True
    else:
        out["type"] = None
        out["type_freeform"] = False
        out["type_missing"] = True


def _build_endpoint_id_index(obj):
    """建「父路径 → {节点声明 id 值: 节点名}」映射（登记表 index_basis="id" 用）。

    W1556 根修（R-C 序号基准错位）：character-relationship-3d 节点 id 为 1 基整数
    （1..22），边端点引用**声明 id**而非数组序号——position 表（0..21）查不到
    id=22 ⇒ 2 端点悬挂。本表按节点声明的 id 值建键，与 position 表并存；
    仅登记表声明 index_basis="id" 的关系数组消费它（与 position 表同一 walk 口径：
    只收 nodes/entities 数组）。
    """
    index = {}

    def add(parent, nodes):
        if not isinstance(nodes, list):
            return
        m = {}
        for nd in nodes:
            if isinstance(nd, dict):
                nid = nd.get("id")
                if nid is None or isinstance(nid, (list, dict, bool)):
                    continue
                name = nd.get("name") or nd.get("label")
                m[nid] = name if name is not None else str(nid)
        if m:
            index.setdefault(parent, {}).update(m)

    def walk(o, prefix):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in META_KEYS:
                    continue
                p = (prefix + "." + k).lstrip(".")
                if k in ("nodes", "entities") and isinstance(v, list):
                    parent = p.rsplit(".", 1)[0] if "." in p else ""
                    add(parent, v)
                walk(v, p)
        elif isinstance(o, list):
            for it in o:
                if isinstance(it, dict):
                    walk(it, prefix)

    walk(obj, "")
    return index


def _build_topo_pool(obj, arr_cfg):
    """登记表 node_pool → 端点值集合（字符串端点本地二级解析用·W1556 R-A）。

    池值来自**登记表声明的节点数组与字段**（不整表扫全源）：字符串端点先对
    entity 桶（全局语义不变），未中再对本地池，仍未中才标悬挂（A10 阻断）。
    """
    vals = set()
    for pool in arr_cfg.get("node_pool") or []:
        arr = _resolve_path(obj, pool.get("pool_path") or "")
        if not isinstance(arr, list):
            continue
        fields = pool.get("fields") or ("id", "name")
        for nd in arr:
            if not isinstance(nd, dict):
                continue
            for f in fields:
                v = nd.get(f)
                if v is None or isinstance(v, (list, dict, bool)):
                    continue
                vals.add(v if isinstance(v, (int, float, str)) else str(v))
    return vals


def _build_cross_file_pool(ref):
    """跨文件节点池：{声明键值: 节点名}（W1556 R-D·edge-wukong-tangseng）。

    本档案无节点数组、端点为另一数据集节点表声明 id 的引用；池键 = 目标数组
    节点的 key 字段值，池值 = 目标节点名（端点解析出可读 id）。
    """
    path = REPO / (ref.get("dataset") or "")
    if not path.exists():
        return {}
    arr = _resolve_path(_load_json(path), ref.get("array") or "")
    if not isinstance(arr, list):
        return {}
    key = ref.get("key") or "id"
    pool = {}
    for nd in arr:
        if not isinstance(nd, dict):
            continue
        kv = nd.get(key)
        if kv is None or isinstance(kv, (list, dict, bool)):
            continue
        name = nd.get("name") or nd.get("label")
        pool[kv] = name if name is not None else str(kv)
    return pool


def _apply_endpoints(rec, out, ctx):
    """关系端点引用完整性（W1556 T11 重构·解析序逐级兜底·全部机器可复算）：

    1. 整数端点：登记表 index_basis 裁定用 position 表（数组序号·默认）或
       id 表（节点声明 id 值）；未中再对跨文件池（cross_file 声明）。
    2. 字符串端点：entity 桶 id（全局语义·不变）→ 登记表 node_pool 本地池
       → 否则标未解析（A10 升阻断后即判红）。
    """
    arr_path = ctx.get("record_path") or ""
    parent = ctx.get("record_parent") or ""
    topo_arr = ((ctx.get("topology") or {}).get("arrays") or {}).get(arr_path) or {}
    basis = topo_arr.get("index_basis") or "position"
    pos_maps = ctx.get("endpoint_index") or {}
    id_maps = ctx.get("endpoint_id_index") or {}
    ent_ids = ctx.get("entity_ids") or set()
    pool = (ctx.get("topo_pools") or {}).get(arr_path) or set()
    xpool = (ctx.get("cross_file_pools") or {}).get(arr_path) or {}
    for side in ("source", "target"):
        raw = rec.get(side)
        if raw is None or isinstance(raw, bool):
            continue
        if isinstance(raw, int):
            m = (id_maps if basis == "id" else pos_maps).get(parent) or {}
            if raw in m:
                out[side + "_id"] = m[raw]
                out[side + "_resolved_by"] = "index" if basis != "id" else "index_id"
                continue
            if raw in xpool:
                out[side + "_id"] = xpool[raw]
                out[side + "_resolved_by"] = "cross_file"
                continue
            out[side + "_unresolved"] = True
        elif isinstance(raw, str):
            if raw in ent_ids:
                out[side + "_id"] = raw
                out[side + "_resolved_by"] = "entity"
            elif raw in pool:
                out[side + "_id"] = raw
                out[side + "_resolved_by"] = "pool"
            else:
                out[side + "_unresolved"] = True
        else:
            out[side + "_unresolved"] = True


def _apply_weight(rec, out, ctx):
    """weight：band（对拍 W-1~W-4）/ continuous（按声明量纲区间）。"""
    wk = S.weight_kind(rec)
    if wk is None:
        return
    wv, wsrc = S.resolve_weight(rec)
    out["weight_kind"] = wk
    out["weight"] = wv
    if wsrc:
        out["weight_source"] = wsrc
    if wk == "band":
        band = S.relation_band(wv)
        out["weight_band"] = band
        if band is None:
            out["weight_invalid"] = wv
        return
    scale = ctx["weight_scale"]
    out["weight_scale"] = scale
    if not scale:
        out["weight_scale_status"] = "unknown"
    elif not S.in_weight_scale(wv, scale):
        out["weight_invalid"] = wv


def _normalize_record(ctype, rec, ctx):
    """按型归一单条记录：补齐契约必填字段；缺失项置 null + status，不臆造。

    语义要点（W1548 根修·防伪造数据凑覆盖）：
    - `id`：由源字段或类型相关复合键**确定性派生**；派生不出记 id_source="missing"，
      由校验器判红（不以 null 占位冒充必填）
    - `evidence`：源有且在枚举内 ⇒ 原值；否则置 null + evidence_status="unknown"
      （**不默认成「文本事实」**；有有效值时不生成 *_status 字段）
    - `unit`（metric 型）：源有 ⇒ 原值；源无 ⇒ null + unit_status="unknown"（不臆造单位）
    - `chapter`：整数 1–100；null 时补 chapter_scope（禁 0 哨兵）
    - `type`（relation）：由 rule/type 归一为 E-01~E-07；自由词关系标 type_freeform
    - `weight`：band（对拍 W-1~W-4）或 continuous（按声明量纲区间）
    """
    out = dict(rec)
    rid, id_src = _derive_id(ctype, rec)
    out["id"] = rid
    out["id_source"] = id_src
    if ctype == "entity":
        nm, nm_key = _derive_name(rec)
        out["name"] = nm
        if nm_key:
            out["name_source"] = nm_key
    if ctype == "metric":
        _derive_metric_fields(rec, out)
    _apply_evidence(rec, out)
    _apply_provenance(rec, out, ctx)
    _apply_chapter(rec, out, ctype)
    if ctype == "relation":
        _apply_endpoints(rec, out, ctx)
        _apply_relation_type(rec, out)
    _apply_weight(rec, out, ctx)
    return out


def _collect_entity_ids(obj, entry):
    """扫实体记录取 id 集合（关系端点按字符串解析时对照）。"""
    ids = set()
    for m in entry.get("records", []):
        if m["type"] != "entity":
            continue
        arr = obj
        for part in m["path"].split("."):
            if isinstance(arr, dict) and part in arr:
                arr = arr[part]
            else:
                arr = None
                break
        if not isinstance(arr, list):
            continue
        for r in arr:
            if isinstance(r, dict):
                nid = r.get("id") or r.get("name")
                if nid is not None and not isinstance(nid, (list, dict)):
                    ids.add(str(nid))
    return ids


def _resolve_path(obj, path):
    """按点号路径取源内值；取不到返回 None。"""
    arr = obj
    for part in path.split("."):
        if isinstance(arr, dict) and part in arr:
            arr = arr[part]
        else:
            return None
    return arr


def _normalize_block(buckets, seen_ids, ctype, arr, path, ctx):
    """归一一个记录数组 → 写入 buckets；id 冲突时以 source_index 确定性兜底。"""
    for idx, rec in enumerate(arr):
        if not isinstance(rec, dict):
            continue
        ctx["record_parent"] = path.rsplit(".", 1)[0] if "." in path else ""
        ctx["record_path"] = path
        norm = _normalize_record(ctype, rec, ctx)
        norm["source_path"] = path
        norm["source_index"] = idx
        base = norm.get("id")
        if base is not None:
            key = (path, base)
            if key in seen_ids:
                norm["id"] = "%s#%d" % (base, idx)
                norm["id_disambiguated"] = True
            seen_ids.add((path, norm.get("id")))
        buckets[ctype].append(norm)


def build_contract(src_path: pathlib.Path, entry, batch):
    """源数据集 → 契约产物对象。"""
    raw_bytes = src_path.read_bytes()
    obj = _load_json(src_path)
    topo = (_load_topology().get("datasets") or {}).get(
        entry.get("file", src_path.relative_to(REPO).as_posix())) or {}
    ctx = {
        "source": entry.get("file", src_path.relative_to(REPO).as_posix()),
        "batch": batch,
        "rule_version": "CODING.md v0.1.0 (E-01~E-07 / W-1~W-4)",
        "boundary_note": "契约归一由 modernization/tools/contract.py 生成·禁手改；源为唯一编辑源",
        "weight_scale": entry.get("weight_scale"),
        "chapter_scope": entry.get("chapter_scope", "non_chapter_timeline"),
        "endpoint_index": _build_endpoint_index(obj),
        "endpoint_id_index": _build_endpoint_id_index(obj),
        "record_parent": "",
        "record_path": "",
        "entity_ids": set(),
        "topology": topo,
        "topo_pools": {},
        "cross_file_pools": {},
    }
    ctx["entity_ids"] = _collect_entity_ids(obj, entry)
    for arr_path, arr_cfg in (topo.get("arrays") or {}).items():
        ctx["topo_pools"][arr_path] = _build_topo_pool(obj, arr_cfg)
        if arr_cfg.get("cross_file"):
            ctx["cross_file_pools"][arr_path] = _build_cross_file_pool(arr_cfg["cross_file"])
    buckets = {"entity": [], "relation": [], "event": [], "metric": []}
    aux = []
    seen_ids = set()
    for rec_meta in entry.get("records", []):
        path = rec_meta["path"]
        raw = _resolve_path(obj, path)
        if raw is None:
            continue
        ctype = rec_meta["type"]
        if ctype == S.AUXILIARY:
            # auxiliary 内容真实保留（源原值·dict 型分组块不包成 list）
            aux.append({"path": path,
                        "count": len(raw) if hasattr(raw, "__len__") else 1,
                        "basis": rec_meta.get("basis", ""),
                        "content": raw})
            continue
        arr = raw if isinstance(raw, list) else [raw]
        _normalize_block(buckets, seen_ids, ctype, arr, path, ctx)
    return {
        "meta": {
            "generator": "modernization/tools/contract.py",
            "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "source_sha": source_content_sha256(raw_bytes),
            "contract_type": entry.get("contract_type", S.AUXILIARY),
            "weight_scale": entry.get("weight_scale"),
            "original_path": ctx["source"],
            "schema_version": S.schema_version(),
            "record_counts": {k: len(v) for k, v in buckets.items()},
            "auxiliary": aux,
            "auxiliary_total": sum(a["count"] for a in aux),
            "path_types": {r["path"]: {"type": r["type"], "count": r["count"]}
                           for r in entry.get("records", []) if r["type"] != S.AUXILIARY},
        },
        "entity": buckets["entity"],
        "relation": buckets["relation"],
        "event": buckets["event"],
        "metric": buckets["metric"],
    }


def _authoritative_entries():
    """权威条目表 = **冻结期望集**（人工审核冻结）优先；映射表由它派生。"""
    exp = _load_json(EXPECT_PATH)
    entries = {}
    for f, v in exp["datasets"].items():
        entries[f] = {"file": f, "contract_type": v["contract_type"],
                      "records": v["records"], "weight_scale": v.get("weight_scale")}
    return entries


def apply_contracts(batch):
    """写契约产物（派生只读包）——条目表取冻结期望集。"""
    entries = _authoritative_entries()
    written = []
    CONTRACT_DIR.mkdir(parents=True, exist_ok=True)
    for src in source_datasets():
        rel = src.relative_to(REPO).as_posix()
        entry = entries.get(rel)
        if entry is None:
            print("SKIP 无映射条目：%s" % rel)
            continue
        out = build_contract(src, entry, batch)
        (CONTRACT_DIR / src.name).write_text(
            json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(src.name)
    print("写入契约产物 %d 件 → %s" % (len(written), CONTRACT_DIR))
    return written


def check_contracts():
    """校验现有契约产物与源一致（不写盘）——条目表取冻结期望集。"""
    entries = _authoritative_entries()
    fails = []
    n = 0
    for src in source_datasets():
        rel = src.relative_to(REPO).as_posix()
        cp = CONTRACT_DIR / src.name
        if not cp.exists():
            fails.append("%s: 契约产物缺失" % src.name)
            continue
        n += 1
        cur = _load_json(cp)
        want = build_contract(src, entries.get(rel, {}), "check")
        if cur["meta"]["source_sha"] != want["meta"]["source_sha"]:
            fails.append("%s: source_sha 不一致（源已改·须重跑 contract.py）" % src.name)
        if cur["meta"]["contract_type"] != want["meta"]["contract_type"]:
            fails.append("%s: contract_type 不一致" % src.name)
    return n, fails


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--detect", action="store_true", help="探测记录级定型并输出映射表草稿（不落盘）")
    ap.add_argument("--apply", action="store_true", help="写契约产物到 content/contract/")
    ap.add_argument("--check", action="store_true", help="校验现有产物与源一致（不写盘）")
    ap.add_argument("--batch", default="", help="批次号（写入 provenance.batch）")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args(argv)

    if args.detect:
        entries = detect_all()
        if args.json:
            print(json.dumps({"datasets": entries}, ensure_ascii=False, indent=2))
        else:
            for e in entries:
                types = sorted({r["type"] for r in e["records"]})
                print("%s\t%s\t%s" % (e["file"], e["contract_type"], ",".join(types)))
        return 0

    if args.apply:
        apply_contracts(args.batch or "unknown")
        return 0

    if args.check:
        n, fails = check_contracts()
        for f in fails:
            print("FAIL  %s" % f)
        print("---- 契约产物校验：%d 件 · %s ----" % (n, "OK" if not fails else "FAIL %d" % len(fails)))
        return 0 if not fails else 1

    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
