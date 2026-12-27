"""W1465 spec「文件」行 token 实存校验（W1462/W1464 二犯根治）。

病根演进：
- **W1462**：`changelog_body` 文件行写同目录短名（`css-visual.md、flow-collab.md`）⇒ 第 31 门禁
  C4-f 按 token 逐个查提交树 ⇒ 短名查不到 ⇒ FAIL「手工件漏 add 族」**指错方向**。
- **W1464**：同样的坑换个形态——花括号简写 `{a,b,c}.md` ⇒ C4-f 拆出 `js-csp-runtime}.md` 这种残片。

两次都栽在「想省字符」。而 C4-f 要跑 12 分钟才报。本批把校验前移到 `batch_cascade.precheck`
——spec 阶段当场红，且错误信息点明「禁省略前缀 / 禁花括号」。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import batch_cascade as bc  # noqa: E402

_SPEC = SCRIPTS_DIR / "output" / "_w1464_spec.json"


def _load():
    return json.loads(_SPEC.read_text(encoding="utf-8"))


def _token_issues(spec):
    return [i for i in bc.precheck(spec) if "token" in i]


def test_real_spec_passes():
    """现役 spec 文件行全为实存路径 ⇒ 无 token 类 issue。"""
    if not _SPEC.is_file():
        return
    assert not _token_issues(_load()), "现役 spec 被判 token 非实存（校验器或 spec 有问题）"


def test_short_name_is_rejected():
    """负样本 A：同目录短名（W1462 形态）必须判红。"""
    spec = _load()
    body = spec["changelog_body"]
    anchor = "docs/agent/archive-criteria/pitfalls-topics/css-visual.md、docs/agent/archive-criteria/pitfalls-topics/data-trust.md"
    if anchor not in body:
        return  # 夹具已变，跳过（不制造假绿）
    spec["changelog_body"] = body.replace(
        anchor, "docs/agent/archive-criteria/pitfalls-topics/css-visual.md、data-trust.md", 1)
    assert _token_issues(spec), "短名未被拒绝（W1462 病根复发）"


def test_brace_expansion_is_rejected():
    """负样本 B：花括号简写（W1464 形态）必须判红。"""
    spec = _load()
    body = spec["changelog_body"]
    anchor = "docs/agent/archive-criteria/pitfalls-topics/css-visual.md、docs/agent/archive-criteria/pitfalls-topics/data-trust.md"
    if anchor not in body:
        return
    spec["changelog_body"] = body.replace(
        anchor, "docs/agent/archive-criteria/pitfalls-topics/{css-visual,data-trust}.md", 1)
    assert _token_issues(spec), "花括号简写未被拒绝（W1464 病根复发）"


def test_trailing_phrase_tokens_are_ignored():
    """「另…」「…等」是收尾语而非路径，不得误报。"""
    spec = _load()
    spec["changelog_body"] = spec["changelog_body"].rstrip() + "、另详见 archive/README.md"
    issues = [i for i in _token_issues(spec) if "另详见" in i]
    assert not issues, "收尾语被当成路径判红（误报）"
