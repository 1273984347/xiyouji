#!/usr/bin/env python3
"""check_content_publish.py — 第 87 门禁：发布镜像闭合与同哈希（W1557 · T14/L-32 · D8）

判据（W1547 规格 §3.1/§3.3 · D8 发布映射闭合）：
  P1 覆盖      modernization/content/dataset/*.json 每件都在 site/content/dataset/ 有镜像
               （Pages 只发布 site/，漏复制 ⇒ 线上 404）
  P2 同哈希    每对（权威根 · 镜像）SHA-256 逐字节一致——镜像 = 构建期**原样字节复制**
               （build_pages.py 步 [1/9] 产出），禁任何改写
  P3 零多杂    镜像面不得有权威根之外的文件（防权威根改名/收缩后的陈旧孤儿与
               「第二个各自演化的派生根」回潮·规格 D3 镜像受控面）

用法：
  py -3 scripts/check_content_publish.py --gate        # 门禁模式：退出码 0/1 + 汇总行
  py -3 scripts/check_content_publish.py --self-test   # 负样本自证（篡改副本 ⇒ 必红）
  py -3 scripts/check_content_publish.py --help
"""
from __future__ import annotations

import argparse
import hashlib
import pathlib
import shutil
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUTH_DIR = ROOT / "modernization" / "content" / "dataset"
MIRROR_DIR = ROOT / "site" / "content" / "dataset"
MARKER = "---- 第 87 门禁 发布镜像："

#: self-test 副本注入用（默认正式目录）
AUTH_DIR_OVERRIDE = None
MIRROR_DIR_OVERRIDE = None


def _dirs():
    return AUTH_DIR_OVERRIDE or AUTH_DIR, MIRROR_DIR_OVERRIDE or MIRROR_DIR


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_checks() -> tuple[int, list[str]]:
    """跑 P1/P2/P3 三判据 → (抽查件数, 失败列表)。"""
    auth_dir, mirror_dir = _dirs()
    fails: list[str] = []
    n = 0
    if not auth_dir.is_dir():
        return 0, ["权威根缺失：%s" % auth_dir]
    if not mirror_dir.is_dir():
        return 0, ["发布镜像缺失：%s（跑 scripts/build_pages.py 重建镜像）" % mirror_dir]
    auth = {p.name: p for p in sorted(auth_dir.glob("*.json"))}
    mirror = {p.name: p for p in sorted(mirror_dir.glob("*.json"))}
    for name, ap in auth.items():
        n += 1
        mp = mirror.get(name)
        if mp is None:
            fails.append("P1 镜像缺件：%s（权威根有·site/content/dataset/ 无——跑 build_pages 重建）" % name)
            continue
        if _sha256(ap) != _sha256(mp):
            fails.append("P2 镜像哈希不一致：%s（镜像须为权威根的原样字节复制·重跑 build_pages）" % name)
    for name in sorted(set(mirror) - set(auth)):
        n += 1
        fails.append("P3 镜像多杂件：%s（不在权威根——陈旧孤儿·删出镜像面并查 build-manifest 口径）" % name)
    return n, fails


def _self_test() -> int:
    """负样本自证：真实镜像副本上注入 P1/P2/P3 三类坏态 ⇒ 对应判据必红。"""
    global AUTH_DIR_OVERRIDE, MIRROR_DIR_OVERRIDE
    results = []
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="publish_selftest_"))
    try:
        cases = {
            "P1 缺件": lambda a, m: (m / sorted(x.name for x in m.glob("*.json"))[0]).unlink(),
            "P2 篡改": lambda a, m: (m / sorted(x.name for x in m.glob("*.json"))[0]).write_text(
                "{}\n", encoding="utf-8"),
            "P3 多杂": lambda a, m: (m / "ghost-extra.json").write_text("{}\n", encoding="utf-8"),
        }
        for label, inject in cases.items():
            a = tmp / ("a_" + label[:2])
            m = tmp / ("m_" + label[:2])
            shutil.copytree(AUTH_DIR, a)
            shutil.copytree(MIRROR_DIR, m)
            inject(a, m)
            AUTH_DIR_OVERRIDE = a
            MIRROR_DIR_OVERRIDE = m
            try:
                _, fails = run_checks()
                ok = bool(fails)
                results.append((label, ok, fails[0] if fails else "-"))
            finally:
                AUTH_DIR_OVERRIDE = None
                MIRROR_DIR_OVERRIDE = None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("== 发布镜像门禁负样本自证 ==")
    allok = True
    for label, ok, sample in results:
        print("  %s %s（%s）" % ("OK  " if ok else "FAIL", label, sample))
        allok = allok and ok
    print("== 自证结论：%s ==" % ("全部可判红·脚本有效" if allok else "存在不可判红项·脚本无效"))
    return 0 if allok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", action="store_true", help="门禁模式：退出码 0/1 + 汇总行")
    ap.add_argument("--self-test", action="store_true", help="负样本自证")
    args = ap.parse_args(argv)

    if args.self_test:
        return _self_test()

    n, fails = run_checks()
    for f in fails:
        print("FAIL  %s" % f)
    n_auth = len(list(AUTH_DIR.glob("*.json"))) if AUTH_DIR.is_dir() else 0
    print("%s%d 件镜像对拍 · 抽查 %d · %s"
          % (MARKER, n_auth, n, "OK" if not fails else "FAIL %d" % len(fails)))
    if args.gate:
        return 0 if not fails else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
