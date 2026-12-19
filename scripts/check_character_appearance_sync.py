"""check_character_appearance_sync.py — 人物出场统计双源同步校验（S-24 家族化·W1518·第 85 门禁）。

模板：check_chapter_stats_sync.py（W699）。
原理：character_appearance.py 为确定性词频统计（无随机/无 jieba）——重跑生成器得
当前真值，与 site/data/character-appearance.html 的 EMBEDDED_DATA（JSON 直嵌）全量比对。
gitignored 的 scripts/output/data/character_appearance.json 不作为比对基准（CI 无此文件），
以「重跑产物」为真值使校验器在 CI 可复现。

  python scripts/check_character_appearance_sync.py             # 校验（exit 1=漂移）
  python scripts/check_character_appearance_sync.py --self-test # 负样本自检
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "scripts" / "B_人物" / "character_appearance.py"
HTML = ROOT / "site" / "data" / "character-appearance.html"
MARKER = "---- 第 85 门禁 人物出场双源同步："


def fresh_output():
    """重跑生成器得当前真值（确定性）。"""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        tmp = Path(f.name)
    try:
        r = subprocess.run(
            [sys.executable, str(GEN), "--output", str(tmp)],
            capture_output=True, text=True, timeout=300, cwd=str(ROOT / "scripts"),
        )
        if r.returncode != 0:
            raise RuntimeError(
                "character_appearance.py 重跑失败：" + (r.stderr or r.stdout)[-300:]
            )
        return json.loads(tmp.read_text(encoding="utf-8"))
    finally:
        tmp.unlink(missing_ok=True)


def page_embedded():
    """抽取页面 EMBEDDED_DATA（const 声明后首个平衡大括号块·纯 JSON 直嵌）。"""
    text = HTML.read_text(encoding="utf-8")
    m = re.search(r"const\s+EMBEDDED_DATA\s*=\s*", text)
    assert m, "页面未找到 EMBEDDED_DATA 声明"
    start = text.index("{", m.end())
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start : i + 1])
    raise AssertionError("EMBEDDED_DATA 块未闭合")


def diff_keys(fresh, page):
    """顶层键逐项对拍 → 漂移问题列表（纯函数·供自测）。"""
    issues = []
    for k, v in fresh.items():
        if k not in page:
            issues.append("页面缺键 %s" % k)
        elif page[k] != v:
            issues.append("键 %s 漂移" % k)
    for k in page:
        if k not in fresh:
            issues.append("页面多键 %s" % k)
    return issues


def self_test():
    fresh = {
        "total_chapters": 100,
        "characters": [{"name": "孙悟空", "appearances": 100}],
        "matrix": {"孙悟空": [1]},
    }
    page_ok = json.loads(json.dumps(fresh))
    assert diff_keys(fresh, page_ok) == [], "正样本误报"
    drift = dict(fresh, total_chapters=99)
    assert diff_keys(fresh, drift), "标量漂移负样本未捕获"
    drift2 = dict(fresh, characters=[{"name": "唐僧", "appearances": 99}])
    assert diff_keys(fresh, drift2), "列表漂移负样本未捕获"
    print("SELF-TEST PASS：正样本零误报 + 标量/列表两负样本全捕获")
    return 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    fresh = fresh_output()
    page = page_embedded()
    issues = diff_keys(fresh, page)
    if issues:
        print("FAIL character_appearance 双源漂移 %d 项（以重跑产物为真值）：" % len(issues))
        for s in issues[:10]:
            print("  -", s)
        print("处置：重灌页面 EMBEDDED_DATA 并重跑 generate_csp")
        print("%s漂移 %d 项 ----" % (MARKER, len(issues)))
        return 1
    n = len(page.get("characters", []))
    print("OK character_appearance 双源一致（重跑产物 == 页面 EMBEDDED·%d 人物全量比对）" % n)
    print("%s重跑真值 == EMBEDDED · %d 人物全量 · 漂移 0 ----" % (MARKER, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
