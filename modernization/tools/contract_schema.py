#!/usr/bin/env python3
"""contract_schema.py — 统一数据契约 schema（W1548 · Taste-Skill 重设计数据层）

四型契约（entity / relation / event / metric）+ 共享语义（chapter / evidence /
provenance / weight）的**单一事实源**：枚举值域、量纲区间、必填字段表、判定规则。

枚举值域**逐字**升格自 `dataset/CODING.md`（E-01~E-07 关系规则 / W-1~W-4 权重档 /
0-1|0-10|0-100 量纲），**不重造**平行词表。

复合数据集支持（W1548 根修 · 偏离 W1546 计划 §2.3）：
W1546 计划按「顶层含某键 ⇒ 该数据集为单一型」判定，但实测 45 份数据集中多数是
**复合型**——同一份 JSON 内并存网络 / 桑基 / 雷达 / 时间线等多种记录数组。
故采用**记录级定型**：一个数据集可声明多个型；数据集级 `contract_type` 取 primary 型。

权重三类语义（W1548 根修 · 防误判与假绿）：
- `band`       编码关系的人工档位评分，须对拍 WEIGHT_BANDS（依 rule / weight_basis 识别）
- `continuous` network/sankey 的连续边权，按声明量纲区间校验；**源未声明量纲时
              记 weight_scale_status="unknown"**，校验器判为「未验证·不可放行」
              ——不静默跳过（否则无声明的连续权重会被当作通过）

缺失字段处理（防伪造数据凑覆盖）：
源记录常缺 `evidence` / `unit`。契约**保留字段但值置 null**，并用
`evidence_status` / `unit_status` = "unknown" 标记（承接既有 `_schema` 的
`<field>_status` 两态：none / unknown）——**不得默认成「文本事实」或臆造单位**；
有有效值时不生成 *_status 字段本身。

用法：本文件为纯库（供 import），无 CLI。
"""
from __future__ import annotations

import pathlib
import re

# --------------------------------------------------------------------------
# 一、四型
# --------------------------------------------------------------------------

CONTRACT_TYPES = ("entity", "relation", "event", "metric")

#: 记录数组键名 → 型（登记式判定；键名未登记时由字段形状兜底判定）
RECORD_TYPE_RULES = (
    ("nodes", "entity"),
    ("entities", "entity"),
    ("roles", "entity"),
    ("characters", "entity"),
    ("kings", "entity"),
    ("victims", "entity"),
    ("monsterFemale", "entity"),
    ("narratology", "entity"),
    ("intertextuality", "entity"),
    ("sixSenses", "entity"),
    ("caves", "entity"),
    ("hardships", "event"),
    ("sounds", "event"),
    ("links", "relation"),
    ("edges", "relation"),
    ("relations", "relation"),
    ("events", "event"),
    ("timeline", "event"),
    ("phases", "event"),
    ("versions", "event"),
    ("variants", "event"),
    ("turning_points", "event"),
    ("values", "metric"),
    ("series", "metric"),
    ("metrics", "metric"),
    ("indicators", "metric"),
    ("dimensions", "metric"),
    ("by_cause", "metric"),
    ("by_ending", "metric"),
    ("by_difficulty", "metric"),
    ("by_region", "metric"),
    ("by_owner_rank", "metric"),
)

#: entity 名字字段别名（实测源里名字键不统一）
ENTITY_NAME_KEYS = (
    "name",
    "celebrity_name",
    "speaker",
    "full_title",
    "title",
    "fullTitle",
    "label",
    "artifact_name",
    "character",
    "type_name",
)
ENTITY_REQUIRED = ("name",)

#: relation 型字段判据
RELATION_REQUIRED = ("source", "target")

#: event 型字段判据
EVENT_REQUIRED = ("chapter",)
#: 事件描述键（与「实体属性键」相对·区分「事件条目」与「实体档案」）
EVENT_DESCRIPTION_KEYS = (
    "cause", "ending", "difficulty", "summary", "quote", "quotes", "sentiment",
    "hardship", "action", "desc", "description", "argument", "position", "axis",
    "would_do", "event", "rationale",
)
#: 实体属性键（实体档案的属性·有这些键的记录不是事件条目）
ENTITY_ATTRIBUTE_KEYS = (
    "owner", "owner_rank", "region", "location", "environment", "furnishings",
    "treasures", "faction", "role", "rank", "importance", "aliases",
    "lon", "lat", "line", "school", "alias", "streams", "isHardship",
    "perpetrator", "bystander", "rescuer", "fate", "wound", "tag", "target",
    "en", "subtitle", "couplet", "word_count", "main_characters", "locations",
)
#: 档案时间键（人物生卒年等·不是事件的时间锚）
PROFILE_TIME_KEYS = ("era", "school", "birth", "death")
#: 时间锚（年代时间轴类事件·无回目但有年份）
CHRONOLOGY_KEYS = ("year", "年份", "date", "年代", "era", "period")
EVENT_ACTOR_KEYS = ("actors", "participants", "people", "figures")

#: 回目号字段别名（实测：多数用 chapter，章节元数据用 num）
CHAPTER_NUM_KEYS = ("chapter", "num", "chapter_no", "chapter_num", "回目")
#: 回目区间键（事件覆盖多回时用·edge events 的 chapter_start/chapter_end）
CHAPTER_SPAN_KEYS = ("chapter_start", "chapter_end")

# --------------------------------------------------------------------------
# 二、枚举（逐字升格自 dataset/CODING.md §3/§4 —— 不重造）
# --------------------------------------------------------------------------

#: 关系类型枚举 E-01~E-07（dataset/CODING.md §3）
RELATION_TYPES = (
    "E-01",  # 师徒
    "E-02",  # 亲缘
    "E-03",  # 从属/授职
    "E-04",  # 敌对/冲突
    "E-05",  # 合作/互助
    "E-06",  # 索取/授予
    "E-07",  # 同僚/并列
)

#: 关系类型中文标签（CODING.md §3 表格第二列逐字·供反向对拍）
RELATION_TYPE_LABELS = {
    "E-01": "师徒",
    "E-02": "亲缘",
    "E-03": "从属/授职",
    "E-04": "敌对/冲突",
    "E-05": "合作/互助",
    "E-06": "索取/授予",
    "E-07": "同僚/并列",
}

#: 权重档 W-1~W-4（dataset/CODING.md §4）
WEIGHT_BANDS = {
    "W-1": 1.0,  # 核心关系
    "W-2": 0.8,  # 多次互动
    "W-3": 0.6,  # 单次事件或间接
    "W-4": 0.4,  # 间接推断或弱关联
}

#: 权重档中文说明（CODING.md §4 表格第三列）
WEIGHT_BAND_LABELS = {
    "W-1": "核心关系",
    "W-2": "多次互动",
    "W-3": "单次事件或间接关系",
    "W-4": "间接推断或弱关联",
}

#: 证据级别（dataset/CODING.md §2.2）
EVIDENCE_LEVELS = ("文本事实", "解读假设")

#: 量纲（既有 _schema.weight_scale 约定·CODING.md §2.4）
WEIGHT_SCALES = ("0-1", "0-10", "0-100")

#: 量纲 → (下界, 上界) 闭区间
WEIGHT_SCALE_RANGES = {
    "0-1": (0.0, 1.0),
    "0-10": (0.0, 10.0),
    "0-100": (0.0, 100.0),
}

#: 回目合法区间（整数 1–100；禁 0 作哨兵——既有 _schema 约定）
CHAPTER_MIN = 1
CHAPTER_MAX = 100

#: 状态取值（承接既有 _schema 约定：<field>_status / field_status）
#:   none    —— 确无该项
#:   unknown —— 待补（契约要求该字段，源缺失或为空）
#: 仅两值——不新增平行语义；有有效值时不生成 *_status 字段本身。
STATUS_VALUES = ("none", "unknown")

#: 权重语义三类
WEIGHT_KINDS = ("band", "continuous", "undeclared")

#: 判定记录为档位权重的字段证据（CODING.md §2.3 links 的 rule / weight_basis）
WEIGHT_BAND_EVIDENCE_FIELDS = ("rule", "weight_basis", "weight_basis_label")

#: 契约要求但源常缺、且不得臆造的字段 → 值置 null + 状态字段标记
NULLABLE_WITH_STATUS = ("evidence", "unit")

#: 非契约数组的显式标记（保留原样，不进四型）
AUXILIARY = "auxiliary"

#: 自由词关系（非编码关系）——不属 E-01~E-07 枚举值域
RELATION_TYPE_FREEFORM = "freeform"

#: 关系 type 的三种来源形态（实测·抽样自多份网络数据集）
#:   coded     —— 带 rule/weight_basis 的编码关系（type 字段存中文标签）
#:   label     —— type 本身就是 E-01~E-07 编号
#:   freeform  —— 自由词关系（如「执取」「de-localization」）
RELATION_TYPE_KINDS = ("coded", "label", "freeform")

# --------------------------------------------------------------------------
# 三、必填字段表（共享语义 + 四型专有）
# --------------------------------------------------------------------------

#: 共享语义必填字段（跨型通用）
SHARED_REQUIRED = ("evidence", "provenance")

#: provenance 对象必填子字段
PROVENANCE_REQUIRED = ("source", "batch", "rule_version", "boundary_note")

#: id 派生优先级（确定性·不臆造·可复算）
ID_DERIVE_ORDER = {
    "entity": ("id", "node_id", "key", "slug"),
    "relation": ("id", "edge_id"),
    "event": ("id", "event_id"),
    "metric": ("id", "metric_id"),
}

#: event 的 id 派生主键（源里的序号/时间锚·实测）
EVENT_ID_PRIMARY_KEYS = ("order", "编号", "年份", "year", "date", "time", "stage", "seq", "index")

#: event 的文本键（用于与主键复合出唯一 id）
EVENT_TEXT_KEYS = ("desc", "summary", "text", "文本", "king", "character", "name", "title", "event", "action", "专题", "维度", "事件")

#: metric 的 name 派生键（实测：分组统计用 type/realm/method 等）
METRIC_NAME_KEYS = ("name", "label", "metric", "dimension", "indicator",
                    "type", "realm", "method", "key", "category", "byType", "byRealm")

#: metric 的 values 派生键（优先序即优先级）
METRIC_VALUES_KEYS = ("values", "series", "value", "score", "ratio", "count", "avgPower", "avg")

#: 四型各自的**无条件必填**字段
#: （W1548 盲审 F4 根修：原 TYPE_REQUIRED 把 relation 的 type/weight 与 metric 的 unit
#:   列为无条件必填，但源数据现实是——网络边多为**合法无类型边**（无 type）与
#:   **连续权重**（非档位），metric 多数无单位 ⇒ 与实际口径矛盾。拆为两级：
#:   无条件必填 + 条件必填（附触发条件），判据与本表逐条对应。）
TYPE_REQUIRED = {
    "entity": ("id", "name"),
    "relation": ("id", "source", "target"),
    "event": ("id", "chapter"),
    "metric": ("id", "name", "values"),
}

#: 条件必填：字段 ⇒ 触发条件说明（存在该字段时其值须合法）
TYPE_REQUIRED_IF = {
    "entity": (),
    "relation": (
        ("type", "type 存在时须 ∈ E-01~E-07 或标 freeform（合法无类型边允许 type 缺失）"),
        ("weight", "weight 存在时须按 weight_kind 校验（band 对拍档位 / continuous 按量纲）"),
    ),
    "event": (
        ("chapter_scope", "chapter 为 null 时须给出明确 scope（禁 unspecified）"),
    ),
    "metric": (
        ("unit", "unit 缺失时须为 null 且带 unit_status='unknown'（不臆造单位）"),
    ),
}

#: 四型规范输出键
TYPE_OUTPUT_KEY = {
    "entity": "entity",
    "relation": "relation",
    "event": "event",
    "metric": "metric",
}

#: 含 weight 的字段别名（既有 _schema 约定所覆盖的字段名）
#: **解析顺序即优先级**：weight → edge_weight → event_weight → score
METRIC_WEIGHT_ALIASES = ("weight", "edge_weight", "event_weight", "score")

#: relation 型 weight 字段别名（与上同序）
RELATION_WEIGHT_ALIASES = ("weight", "edge_weight", "event_weight", "score")

#: 非回目标记（合法·非 0 哨兵）——归一为 chapter=null + 明确 scope
NON_CHAPTER_MARKERS = {
    "前传": "prequel",
    "序章": "prequel",
    "后传": "postquel",
    "附录": "appendix",
}

#: 回目范围字段（edge 事件用 chapters / chapter_start / chapter_end）
CHAPTER_RANGE_KEYS = ("chapters", "chapter_start", "chapter_end")

# --------------------------------------------------------------------------
# 四、判定与校验函数（纯函数·供工具与门禁共用）
# --------------------------------------------------------------------------

_CHAPTER_RE = re.compile(r"^(?:chapter|回目)$")
_NUM_IN_TEXT_RE = re.compile(r"(\d{1,3})")


def weight_scale_range(scale):
    """量纲 → (lo, hi)；未知量纲返回 None。"""
    return WEIGHT_SCALE_RANGES.get(scale)


def in_weight_scale(value, scale):
    """值是否落在声明量纲区间内；未知量纲判 False（fail-closed）。"""
    rng = weight_scale_range(scale)
    if rng is None:
        return False
    lo, hi = rng
    try:
        v = float(value)
    except (TypeError, ValueError):
        return False
    return lo <= v <= hi


def relation_band(value):
    """权重值 → 档位号（W-1~W-4）；无匹配返回 None（浮点按 1e-9 容差）。"""
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    for band, band_value in WEIGHT_BANDS.items():
        if abs(v - band_value) <= 1e-9:
            return band
    return None


def weight_kind(obj):
    """判定记录的权重语义：band（档位）/ continuous（连续量）/ None（无权重字段）。

    依据：编码关系带 rule / weight_basis（CODING.md §2.3）⇒ 档位；
    network/sankey 边权为连续量 ⇒ 按声明量纲区间校验，不要求落档。
    """
    if not isinstance(obj, dict):
        return None
    if any(k in obj for k in WEIGHT_BAND_EVIDENCE_FIELDS):
        return "band"
    if any(k in obj for k in RELATION_WEIGHT_ALIASES):
        return "continuous"
    return None


def resolve_weight(obj):
    """取记录的权重值 → (value, source_field)。

    顺序：weight → edge_weight → event_weight → score（既有 _schema 约定所覆盖的
    字段名·CODING.md §2.4）。**不臆造**：都无则返回 (None, None)。
    """
    if not isinstance(obj, dict):
        return None, None
    for key in METRIC_WEIGHT_ALIASES:
        if key in obj:
            v = obj.get(key)
            if v is not None:
                return v, key
    return None, None


def chapter_scope_of(obj):
    """无回目时的明确 scope（由源字段证据推导·不臆造）。

    - 源含 chapters / chapter_start / chapter_end ⇒ "chapter_range"（事件覆盖多回）
    - 源含 年份 / year / date ⇒ "chronology"（年代时间轴）
    - 源含 前传等标记 ⇒ "prequel" / "postquel" / "appendix"
    - 皆无 ⇒ "non_chapter_timeline"
    """
    if not isinstance(obj, dict):
        return "non_chapter_timeline"
    for key in CHAPTER_RANGE_KEYS:
        if key in obj:
            return "chapter_range"
    for key in ("年份", "year", "date", "年代"):
        if key in obj:
            return "chronology"
    for marker, scope in NON_CHAPTER_MARKERS.items():
        for v in obj.values():
            if isinstance(v, str) and v.strip() == marker:
                return scope
    return "non_chapter_timeline"


def missing_status(obj, field):
    """源记录缺该字段时的状态值（承接既有 _schema 两态约定）。

    - 字段不存在 ⇒ unknown（契约要求该字段，待补）
    - 字段存在但值为空（None/空串/空列表）⇒ unknown
    - 有有效值 ⇒ 返回 None（**不生成 *_status 字段本身**，不发明 present 语义）
    """
    if not isinstance(obj, dict):
        return "unknown"
    if field not in obj:
        return "unknown"
    v = obj.get(field)
    if v is None or (isinstance(v, (str, list, dict)) and not v):
        return "unknown"
    return None


def chapter_number(value):
    """回目值 → 整数；不可解析返回 None。

    源里回目有两种形态：整数（1–100）与字符串「第 N 回」
    （material-archaeology.representative_caves 形态）。两者都归一为整数。
    """
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        m = _NUM_IN_TEXT_RE.search(value)
        if m:
            return int(m.group(1))
    return None


def chapter_ok(value):
    """回目合法性：整数 1–100；None 合法（须另给 chapter_scope）；0 哨兵非法。"""
    if value is None:
        return True
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return CHAPTER_MIN <= value <= CHAPTER_MAX
    n = chapter_number(value)
    if n is None:
        return False
    return CHAPTER_MIN <= n <= CHAPTER_MAX


def chapter_field_name(obj):
    """取对象里的回目字段名（chapter / num / chapter_no / 回目），无则 None。"""
    if not isinstance(obj, dict):
        return None
    for key in obj:
        if _CHAPTER_RE.match(key):
            return key
    for key in CHAPTER_NUM_KEYS:
        if key in obj:
            return key
    return None


def detect_record_type(obj):
    """按字段形状判定单条记录的型；判不出返回 None（禁猜测·计划 E4）。

    判定顺序（形状证据强者优先）：
      relation：有 source+target
      event：有回目号 + (参与者|描述|标题…)
      entity：有名字键
      metric：统计条目（有 value / values / count / ratio / score）
    """
    if not isinstance(obj, dict):
        return None
    keys = set(obj.keys())
    if all(k in keys for k in RELATION_REQUIRED):
        return "relation"
    # event：含回目/时间锚 + 事件描述键（且不含实体属性键主导）
    has_chapter = chapter_field_name(obj) is not None or any(k in keys for k in CHAPTER_SPAN_KEYS)
    has_chrono = any(k in keys for k in CHRONOLOGY_KEYS) and not (keys & set(PROFILE_TIME_KEYS))
    has_desc = bool(keys & set(EVENT_DESCRIPTION_KEYS)) or bool(keys & set(EVENT_ACTOR_KEYS))
    entity_attr = bool(keys & set(ENTITY_ATTRIBUTE_KEYS))
    has_name = any(k in keys for k in ENTITY_NAME_KEYS)
    # 实体档案（有名字键 + 档案属性键）⇒ entity，优先于 event
    if has_name and entity_attr:
        return "entity"
    if (has_chapter or has_chrono) and has_desc and not entity_attr:
        return "event"
    if has_name:
        return "entity"
    if keys & {"value", "values", "count", "ratio", "score"}:
        return "metric"
    return None


def record_type_by_key(key):
    """记录数组键名 → 型；未登记返回 None。"""
    for name, ctype in RECORD_TYPE_RULES:
        if name == key:
            return ctype
    return None


def relation_type_normalize(obj):
    """把源记录的 type 归一为契约的 type 字段。

    返回 (kind, value, source_field)：
      - kind="coded"    value="E-01"（由 rule 字段取）+ source_field="rule"
      - kind="label"    value="E-01"（源 type 直接是编号）
      - kind="freeform" value=原值（自由词，不入枚举值域）
    无 type 也无 rule ⇒ (None, None, None)
    """
    if not isinstance(obj, dict):
        return None, None, None
    rule = obj.get("rule")
    if isinstance(rule, str) and rule in RELATION_TYPES:
        return "coded", rule, "rule"
    t = obj.get("type")
    if isinstance(t, str) and t in RELATION_TYPES:
        return "label", t, "type"
    if t is not None:
        return "freeform", t, "type"
    rel = obj.get("relation")
    if rel is not None:
        return "freeform", rel, "relation"
    return None, None, None


def primary_type(record_types):
    """记录级定型集合 → 数据集级 primary 型。

    优先级：relation > event > entity > metric
    （relation 证据最强：边结构含 source/target 与编码规则；metric 最弱）。
    """
    order = ("relation", "event", "entity", "metric")
    for t in order:
        if t in record_types:
            return t
    return None


def schema_version():
    """契约 schema 版本（规则变更时递增）。"""
    return "1.0.0"


def coding_doc_path():
    """枚举正本路径（仓内相对）。"""
    return "dataset/CODING.md"


def coding_doc_root():
    """仓根定位（供测试对拍 CODING.md 原文）。"""
    return pathlib.Path(__file__).resolve().parent.parent.parent
