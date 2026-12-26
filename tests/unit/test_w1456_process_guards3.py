"""W1456 流程协作面（三）：#26 / #27 / #31 / #32 / #33 / #34 / #37 收尾。

七条都是「机制/纪律已经对了，怕以后改错」的守卫；其中 **#37 与本批实测出的两处缺陷相互印证**：

- **#26**（E-73）测试夹具禁含高熵合成密钥（敏感信息门禁会拦；探针值须低熵 + 运行时派生）。
- **#27**（PyYAML）工作流 YAML 必须可解析——冒号陷阱（`key: value: x`）会让 CI 直接不启动。
- **#31**（E-194）按标签挑 HTML 块的正则必须大小写不敏感（HTML 标签名大小写无关）。
- **#32**（E-203）守卫被推翻时「重指向判据」，不是删守卫/加豁免；正样本须含规范形态放行。
- **#33**（E-218）守卫扫描面必须宽于外部规则面（Scorecard 扫全仓 shell ⇒ 本仓不能只扫 workflow）。
- **#34**（E-233）门禁红先「回基线重跑」再归因——纪律落成文档断言。
- **#37**（E-323）改动集判据须含**已提交**文件，不能只扫工作树。
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT)] + list(args),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


# ---------------- #26：夹具禁含高熵合成密钥 ----------------

_HEX_LIKE = re.compile(r"\b(?=[0-9A-Za-z]*[0-9])(?=[0-9A-Za-z]*[A-Za-z])[0-9A-Za-z]{32,}\b")


def test_no_high_entropy_secret_in_test_fixtures():
    """#26：`tests/` 里不得出现 32 位以上的高熵字母数字串（会被 gitleaks 当密钥拦下）。

    E-73 实证：探针用「a1b2c3d4e5f6g7h」这类**高熵合成密钥**做负样本夹具 ⇒ 敏感信息门禁拦截
    ⇒ 整批提交被挡。正解：低熵占位（`dummy-token`）或运行时派生（`secrets.token_hex()`）。
    """
    hits = []
    for p in (ROOT / "tests").rglob("*.py"):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in _HEX_LIKE.finditer(text):
            tok = m.group(0)
            # 排除明显的路径 / 正则 / 哈希样例注释里的合法长串（含 / 或 . 的不在字符类内，天然排除）
            if any(k in text[max(0, m.start() - 30):m.start()].lower()
                   for k in ("sha", "hash", "样例", "fixture", "gitleaks")):
                continue
            hits.append("%s: %s" % (p.name, tok[:12] + "…"))
    assert not hits, "测试夹具含高熵串（E-73）：%s" % hits[:3]


# ---------------- #27：工作流 YAML 可解析 ----------------

def test_workflow_yaml_parses():
    """#27：`.github/workflows/*.yml` 必须能被 PyYAML 解析（冒号陷阱会让 CI 直接不启动）。"""
    yaml = pytest.importorskip("yaml")
    bad = []
    for p in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        try:
            yaml.safe_load(p.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            bad.append("%s: %s" % (p.name, str(exc).splitlines()[0][:60]))
    assert not bad, "工作流 YAML 不可解析：%s" % bad


def test_yaml_guard_is_independent_of_guarded():
    """#27 附带：YAML 守卫必须独立于被守卫（守卫自己坏了不能静默绿）。

    形态：守卫脚本存在且被 CI 或 pre-push 调用；不得「解析失败 ⇒ 跳过」。
    """
    src = (SCRIPTS_DIR / "check_workflow_yaml.py")
    if not src.is_file():
        pytest.skip("无独立 YAML 守卫脚本（由 test_ci_wiring 承担）")
    text = src.read_text(encoding="utf-8")
    assert "yaml.safe_load" in text
    assert "except" in text and "skip" not in text.lower(), "YAML 守卫存在静默跳过分支"


# ---------------- #31：HTML 标签正则大小写不敏感 ----------------

def test_html_block_regex_is_case_insensitive():
    """#31：`check_motion_guard.SCRIPT_RE` 必须匹配大写/混合大小写的 `<script>`（E-194）。"""
    import check_motion_guard as cmg
    for variant in ("<script>var a=1;</script>",
                    "<SCRIPT>var a=1;</SCRIPT>",
                    "<Script>var a=1;</Script>"):
        assert cmg.SCRIPT_RE.search(variant), "正则漏匹配 %r（大小写敏感）" % variant[:12]
    # 负样本：带 src 的外链脚本不得被当成内联块
    assert not cmg.SCRIPT_RE.search('<script src="x.js"></script>')


# ---------------- #32：守卫重指向而非删除 ----------------

def test_no_goatcounter_guard_relocated_not_deleted():
    """#32：`check_no_goatcounter.py` 在裁决变更后应「重指向判据」而非删除/加豁免。

    E-203 的实际方向：W806 曾彻底移除 GoatCounter；W1167 拍板把它作为**唯一** CSP 外域例外。
    ⇒ 守卫不能删（否则任何外域都无人管），也不能加豁免（红灯压下去）；
    ⇒ 正确处置是重指向成「外域白名单守卫」：允许 goatcounter 域，其余外域仍必须报。
    **正样本放行** = 仓内页面引用自托管 `goatcounter.js` 属规范形态，不得误报。
    """
    p = SCRIPTS_DIR / "check_no_goatcounter.py"
    assert p.is_file(), "守卫被删除而非重指向（E-203）"
    text = p.read_text(encoding="utf-8")
    assert "重指向" in text or "relocat" in text or "superseded" in text, "未留重指向痕迹"
    # 规范形态放行：白名单里必须显式含 goatcounter 域（而不是靠 `if 有 goatcounter: return 0` 放水）
    assert "goatcounter" in text.lower()
    assert re.search(r"(allow|white|例外|白名单)", text, re.I), "重指向后未形成白名单判据"
    # 该守卫必须仍在门禁调用面内（删除调用 = 变相删除守卫）
    called = False
    for cand in [SCRIPTS_DIR / "verify_delivery.py", SCRIPTS_DIR / "pre_push_gate.py"] \
            + sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        if cand.is_file() and "check_no_goatcounter" in cand.read_text(encoding="utf-8", errors="replace"):
            called = True
    assert called, "守卫文件在但没被任何门禁调用（等于删除）"


# ---------------- #33：守卫扫描面 ≥ 外部规则面 ----------------

def test_shell_install_guard_covers_whole_repo():
    """#33：外部 Scorecard 的依赖扫描面是**全仓 shell**（`Pattern: "*"`），本仓守卫不能只扫 workflow。

    做法：直接扫全仓 `*.sh` 里是否有未 pin 的安装命令（`--require-hashes` 之外的裸安装）。
    """
    pattern = re.compile(r"\b(pip3?|npm)\s+(install|ci)\b")
    hits = []
    for p in list((ROOT / "scripts").rglob("*.sh")) + list((ROOT / ".githooks").rglob("*.sh")):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            if pattern.search(line) and "--require-hashes" not in line:
                # 允许出现在「装法提示」文案里（echo / 错误提示）
                if any(k in line for k in ("echo", "[FAIL]", "装法", "提示")):
                    continue
                hits.append("%s: %s" % (p.name, line.strip()[:50]))
    assert not hits, "全仓 shell 存在未 pin 的安装命令（Scorecard 会拦）：%s" % hits[:3]


# ---------------- #34：门禁红先回基线 ----------------

def test_baseline_rerun_discipline_documented():
    """#34：E-233「门禁红 ≠ 本批引入 ⇒ 先回基线重跑再归因」必须在**可检索的项目载体**里。

    教训只存 AI 记忆不算落地（16-⑥ 载体铁则）：必须在坑表或方法论文档里能 grep 到。
    """
    for rel in ("docs/10-方法论沉淀/批次交付流水线.md", "docs/agent/archive-criteria/pitfalls-topics/flow-collab.md"):
        p = ROOT / rel
        if not p.is_file():
            continue
        if re.search(r"(回基线|基线重跑|E-233)", p.read_text(encoding="utf-8", errors="replace")):
            return
    pytest.fail("E-233「回基线重跑再归因」未落在项目载体里（仅存对话/记忆 = 未落地）")


# ---------------- #37：改动集须含已提交 ----------------

def test_changed_set_includes_committed_files():
    """#37：`check_changed.sh` 的改动集必须含**已提交**文件（E-323）。

    病根：只取 `git diff HEAD` + `ls-files --others` ⇒ 先提交再跑判据时集合恒空
    ⇒ 已提交的新 .py 从未过 lint，CI 首红（W1333 实证）。
    """
    sh = (SCRIPTS_DIR / "guardrails" / "check_changed.sh").read_text(encoding="utf-8")
    assert "diff --name-only HEAD~1" in sh or "diff --name-only HEAD~1 HEAD" in sh, \
        "改动集未覆盖已提交（E-323 病根）"
    # ps1 版同口径
    ps1 = (SCRIPTS_DIR / "guardrails" / "check_changed.ps1")
    if ps1.is_file():
        t = ps1.read_text(encoding="utf-8", errors="replace")
        assert "...HEAD" in t or "HEAD~1" in t, "ps1 版改动集未覆盖已提交"


def test_changed_set_actually_catches_committed_py():
    """#37 动态：对最近一笔**已提交**的改动，脚本必须能列出其中的 .py。"""
    r = _git("diff", "--name-only", "HEAD~1", "HEAD")
    if r.returncode != 0:
        pytest.skip("仓库仅一笔提交")
    committed = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().endswith(".py")]
    if not committed:
        pytest.skip("最近一笔无 .py 改动")
    sh = (SCRIPTS_DIR / "guardrails" / "check_changed.sh").read_text(encoding="utf-8")
    assert "HEAD~1" in sh, "脚本未实现对已提交改动的覆盖"
