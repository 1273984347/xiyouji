"""W1454 流程/协作面判据（#20–#25）——存量守卫 + 防回退断言。

六条都是「已经做对了、怕以后做错」的形态，所以落成守卫而非新机制：

- **#20** 假证据检测：门禁引用的产物文件必须实存（登记了却不存在的产物 = 假证据）。
- **#21** 渲染探针 fail-closed：探针不可执行时必须中止链，不得静默 return 0。
- **#22** 护栏覆盖默认路径：`scripts/guardrails/` 不得把关键检查藏在 `--force` 分支里。
- **#23** 共享机制必须 git tracked：私有路径（tmpe/ 等不入库件）不得承载共享机制。
- **#24** E-05：跨批通用判据脚本的 ROOT 解析层数必须与其位置匹配。
- **#25** E-122：取值优先级与「是否产生变更」不得耦合在同一个 `is None`（显式值被吞）。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


# ---------------- #20：门禁引用的产物必须实存 ----------------

def test_gate_referenced_artifacts_exist():
    """#20：`verify_delivery.py` 里以字面量引用的 `scripts/output/*.json|md` 必须实存。

    「假证据」= 门禁/报告声称读了某产物，而该文件根本不在库 ⇒ 判据读空、结论无据。
    """
    src = (SCRIPTS_DIR / "verify_delivery.py").read_text(encoding="utf-8")
    refs = set(re.findall(r"scripts/output/[\w\-./]+\.(?:json|md)", src))
    # 只检查出现在断言/校验语境的（排除注释里提到的历史路径）
    missing = [r for r in sorted(refs) if not (ROOT / r).exists()
               and r not in src.split("# W")[0]]
    assert not missing, "门禁引用了不存在的产物（假证据）：%s" % missing[:5]


# ---------------- #21：探针 fail-closed ----------------

def test_refresh_artifacts_fails_closed():
    """#21：四步探针（graphic / body / 渲染两态）任一失败必须 `return False` 中止链。

    病根形态：采集器不可用（缺 node / 缺 playwright）时静默 `return 0` ⇒ 链绿但产物陈旧
    ⇒ 下一轮第 80/82 槽新鲜度判红，归因指向「产物过期」而非「采集没跑」。
    """
    src = (SCRIPTS_DIR / "batch_closeout.py").read_text(encoding="utf-8")
    start = src.index("def _run_refresh_artifacts")
    end = src.index("\ndef ", start + 10)
    body = src[start:end]
    assert "for name, cmd in steps:" in body, "探针步骤循环结构变了（判据需同步）"
    assert body.count("return False") >= 2, "探针失败未 fail-closed（缺少中止分支）"
    assert "except Exception" in body, "采集异常未显式留痕"


# ---------------- #22：护栏覆盖默认路径 ----------------

def test_guardrails_not_force_only():
    """#22：guardrails 的关键检查不得只在 `--force` 分支生效（默认路径必须被覆盖）。"""
    bad = []
    for p in (ROOT / "scripts" / "guardrails").rglob("*"):
        if p.suffix not in (".sh", ".py") or not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"if\s+\[\[\s*.*force.*\]\]\s*;\s*then", text):
            bad.append("%s: %s" % (p.name, m.group(0)[:40]))
    assert not bad, "护栏存在 force 专属分支（默认路径未覆盖）：%s" % bad[:3]


# ---------------- #23：共享机制必须 git tracked ----------------

def test_shared_mechanisms_are_tracked():
    """#23：跨会话共享机制（取号 / 台账解析 / 链后补位）必须在 git 索引里。

    私有路径（`tmpe/`、`~/.cache`）不随 clone 走 ⇒ 依赖它的机制在新克隆里直接失效，
    且本地看不到（因为本机有那个文件）。
    """
    shared = ["scripts/reserve_w.py", "scripts/utils/gate_common.py",
              "scripts/chain_sync.py", "scripts/batch_closeout.py"]
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--"] + shared,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tracked = {ln.strip() for ln in r.stdout.splitlines() if ln.strip()}
    missing = [s for s in shared if s not in tracked]
    assert not missing, "共享机制未入库（新克隆即失效）：%s" % missing


# ---------------- #24：E-05 ROOT 解析层数 ----------------

def test_script_root_resolution_matches_location():
    """#24：脚本的 ROOT 解析层数必须与其所在目录匹配。

    病根（E-05）：通用判据脚本被放进 `scripts/<子目录>/` 后仍按「上两级 = 仓根」解析
    ⇒ ROOT 指到 `scripts/` ⇒ 所有路径判据静默错位（找不到文件就当作「无问题」）。
    判据：`scripts/` 顶层用 `dirname(dirname(__file__))`；`scripts/<子>/` 用 `parents[2]`
    或 `dirname×3`。
    """
    top = list((SCRIPTS_DIR).glob("check_*.py"))
    sub = list((SCRIPTS_DIR / "guardrails").glob("check_*.py"))
    assert top, "scripts/ 顶层无 check 脚本（E-05 要求跨批通用判据在顶层）"
    bad = []
    for p in sub:
        text = p.read_text(encoding="utf-8", errors="replace")
        if "dirname(os.path.dirname(os.path.abspath(__file__)))" in text.replace(" ", ""):
            bad.append(p.name)
    assert not bad, "子目录脚本按顶层层数解析 ROOT：%s" % bad


# ---------------- #25：E-122 显式值不得被 is None 吞掉 ----------------

def test_backfill_explicit_override_regression():
    """#25：`ledger_backfill` 的「自动取值」与「是否变更」必须分离——显式 `--hash`
    覆盖 `--from-git` 的自动值时必须真生效（W1042 修的正例C）。

    病根（E-122）：同一个 `if args.hash is None:` 同时决定「取自动值」与「记一次变更」
    ⇒ 显式给了值反而既不取自动、也不记变更 ⇒ 静默无操作。
    """
    src = (SCRIPTS_DIR / "ledger_backfill.py").read_text(encoding="utf-8")
    assert "正例C" in src, "self-test 缺少「显式值覆盖自动值」的正例（E-122 回归锁丢失）"
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "ledger_backfill.py"), "--self-test"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    assert r.returncode == 0, "ledger_backfill --self-test 失败：%s" % (r.stdout + r.stderr)[-300:]
