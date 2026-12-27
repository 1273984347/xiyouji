#!/usr/bin/env python3
"""W1538 同步校验：唯一内容源（docs/dataset/source）↔ 派生只读包（modernization/content）一致性。

检查项：
  S1 source-exists   index.json 每条 original_path（去 # 片段）指向的源文件存在
  S2 backwrite       citation-df/citation-hybrid 的 occurrences 旧片段不应残留在源文件中
  S3 status-sync     content frontmatter verification_status 映射 == 源文档「核验状态：」行
  S4 dataset-parity  content/dataset 纳入件与源 dataset 同名 JSON 等价

退出码：0 全绿 / 1 有 drift。
用法：python modernization/tools/check_content_sync.py [--json]
"""
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MOD = HERE.parent
REPO = MOD.parent
CONTENT = MOD / "content"
STATS = MOD / "stats"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from contract import source_content_sha256  # noqa: E402

STATUS_MAP = {
    "verified": "引文已核验",
    "verified_with_variants": "引文已核验",
    "no_citations": "未核验",  # 源「核验状态」只允许元信息块 v2 三值枚举
}
STATUS_RE = re.compile(r"^(?:>\s*)?核验状态[:：]\s*(.+?)\s*$", re.M)


def _load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def _src_rel(entry):
    return (entry.get("original_path") or "").split("#")[0]


def check_s1(entries):
    fails = []
    n = 0
    for e in entries:
        rel = _src_rel(e)
        if not rel:
            continue
        n += 1
        if not (REPO / rel).exists():
            fails.append("%s: 源文件缺失 %s" % (e.get("id"), rel))
    return n, fails


def check_s2(entries):
    by_id = {e.get("id"): e for e in entries if e.get("id")}
    fails = []
    n = 0
    for fname in ("citation-df.json", "citation-hybrid.json"):
        p = STATS / fname
        if not p.exists():
            continue
        for it in _load(p).get("items", []):
            e = by_id.get(it.get("doc_id"))
            if not e:
                continue
            rel = _src_rel(e)
            sp = REPO / rel
            if not sp.exists():
                continue
            src = sp.read_text(encoding="utf-8")
            for oc in it.get("occurrences") or []:
                old, new = oc.get("old_fragment"), oc.get("new_fragment")
                if not old or not new:
                    continue
                n += 1
                if old in src and new not in src:
                    fails.append("%s: 旧片段未回写（%s）" % (it.get("doc_id"), old[:40]))
    return n, fails


def check_s3(entries):
    """S3 核验状态一致：按源文件分组——多条目组（人物合集拆分）状态歧义记 known-gap；
    源无「核验状态：」行记 known-gap（不回写插入·避免破坏源格式）；唯一对应且不等 → fail。"""
    groups = {}
    for e in entries:
        if e.get("path", "").endswith(".md"):
            groups.setdefault(_src_rel(e), []).append(e)
    fails = []
    n = 0
    known = 0
    for rel, es in sorted(groups.items()):
        if len(es) > 1:
            known += 1
            continue
        e = es[0]
        st = e.get("verification_status")
        if not st:
            continue
        sp = REPO / rel
        if not sp.exists():
            continue
        want = STATUS_MAP.get(st)
        if not want:
            continue
        n += 1
        m = STATUS_RE.search(sp.read_text(encoding="utf-8"))
        if not m:
            known += 1
            continue
        if m.group(1) != want:
            fails.append("%s: 源核验状态=%r 期望=%r" % (e.get("id"), m.group(1), want))
    return n, fails, known


def check_s4():
    cat_p = CONTENT / "dataset" / "catalog.json"
    fails = []
    n = 0
    if not cat_p.exists():
        return 0, ["catalog.json 缺失"]
    for it in _load(cat_p).get("datasets", []):
        if it.get("status") != "included":
            continue
        cp = CONTENT / it["path"]
        sp = REPO / it["path"]
        if not cp.exists() or not sp.exists():
            fails.append("数据集缺失: %s / %s" % (cp, sp))
            continue
        n += 1
        if _load(cp) != _load(sp):
            fails.append("数据集内容漂移: %s" % pathlib.Path(it["path"]).name)
    return n, fails


def check_s5():
    """S5 contract-parity：派生层契约产物 ↔ 源数据集 对拍。

    判据：
      · 源数据集文件集 == 契约产物文件集
      · 每个契约产物的 source_sha == 源文件当前内容哈希（源改未重跑 ⇒ drift）
      · 契约产物的 contract_type == 冻结期望集的定型
    """
    fails = []
    n = 0
    src_dir = REPO / "dataset"
    contract_dir = MOD / "content" / "contract"
    exp_path = MOD / "tools" / "contract_expectations.json"
    if not contract_dir.exists():
        return 0, ["契约层缺失：modernization/content/contract/"]
    if not exp_path.exists():
        return 0, ["冻结期望集缺失：modernization/tools/contract_expectations.json"]
    exp = json.loads(exp_path.read_text(encoding="utf-8"))["datasets"]
    src_files = sorted(src_dir.glob("*.json")) + sorted((src_dir / "entities").glob("*.json"))
    src_names = {p.name for p in src_files}
    contract_names = {p.name for p in contract_dir.glob("*.json")}
    n += 1
    if src_names != contract_names:
        only_src = sorted(src_names - contract_names)
        only_cp = sorted(contract_names - src_names)
        fails.append("契约产物文件集与源不一致（源缺 %s / 产物多 %s）" % (only_src, only_cp))
    for p in src_files:
        n += 1
        cp = contract_dir / p.name
        if not cp.exists():
            fails.append("契约产物缺失：%s" % p.name)
            continue
        meta = json.loads(cp.read_text(encoding="utf-8")).get("meta") or {}
        want_sha = source_content_sha256(p.read_bytes())
        if meta.get("source_sha") != want_sha:
            fails.append("契约产物 source_sha 与源不一致（源已改·须重跑 contract.py）：%s" % p.name)
        rel = p.relative_to(REPO).as_posix()
        e = exp.get(rel)
        if e is None:
            fails.append("冻结期望集缺该数据集：%s" % rel)
        elif meta.get("contract_type") != e.get("contract_type"):
            fails.append("契约型与冻结期望集不一致：%s（%s vs %s）"
                        % (p.name, meta.get("contract_type"), e.get("contract_type")))
    return n, fails


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    entries = _load(CONTENT / "index.json").get("entries", [])
    res = {}
    s1 = check_s1(entries)
    s2 = check_s2(entries)
    s3 = check_s3(entries)
    s4 = check_s4()
    s5 = check_s5()
    for name, n, fails, known in (
        ("S1-source-exists", s1[0], s1[1], 0),
        ("S2-backwrite", s2[0], s2[1], 0),
        ("S3-status-sync", s3[0], s3[1], s3[2]),
        ("S4-dataset-parity", s4[0], s4[1], 0),
        ("S5-contract-parity", s5[0], s5[1], 0),
    ):
        res[name] = {"examined": n, "failures": fails, "known_gap": known,
                     "ok": not fails and n > 0}
    total_fail = sum(len(v["failures"]) for v in res.values())
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for name, v in res.items():
            print("[%s] %s examined=%d failures=%d known_gap=%d"
                  % ("PASS" if v["ok"] else "FAIL", name, v["examined"],
                     len(v["failures"]), v["known_gap"]))
            for f in v["failures"][:10]:
                print("   -", f)
        print("summary: %s" % ("PASS" if total_fail == 0 else "DRIFT %d" % total_fail))
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
