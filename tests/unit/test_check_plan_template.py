"""test_check_plan_template.py — 第 48 门禁「计划方案合规」单测（纯逻辑面）

包住 scripts/check_plan_template.py 的判据自证：5 例纯逻辑（新增合规 / 新增缺项必红 /
存量缺项不误判 / 新增缺项必红 / 补齐恢复必绿）。git 端到端 2 例（会在 计划方案/ 内造
临时文件）由脚本 `--self-test` 单独跑，不进 pytest——避免 CI 里往仓内写文件。
"""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(ROOT, "scripts", "check_plan_template.py")

spec = importlib.util.spec_from_file_location("check_plan_template", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_pure_logic_self_test_all_pass():
    """纯逻辑 5 例必须全过（判红方向、存量豁免方向、恢复方向三向都锁死）。"""
    assert mod.self_test(include_git=False) == 0


def test_good_sample_is_compliant():
    """合规样本的「不符合项集合」必须为空（判据表本身没把合规样本判红）。"""
    judged = mod.R.judge(mod.GOOD, "执行前计划-TXX.md")
    assert mod.R.fail_set(judged) == set()


def test_bad_sample_has_missing_items():
    """缺项样本必须被判出整项缺失（§5.7/§5.9/附录）。"""
    judged = mod.R.judge(mod.BAD, "执行前计划-TXX.md")
    assert "C22" in mod.R.fail_set(judged)
    assert "C03" in mod.R.fail_set(judged)


def test_gate_marker_is_declared():
    """门禁槽汇总行必须与 verify_delivery 的 marker 完全一致（防挂载后汇总行对不上）。"""
    verify = open(os.path.join(ROOT, "scripts", "verify_delivery.py"), encoding="utf-8").read()
    assert mod.MARKER in verify
    assert 'section="计划方案合规"' in verify
    assert 'script="check_plan_template.py"' in verify


# ---- W1407：判据侧两处修正的机器判据（存量债清偿批）----

def test_c28_accepts_equivalent_wording():
    """§12 风险与偏差记录：认「偏差留档 / 风险与备选 / 风险与回退」等等价写法。"""
    for head in ("## 三、偏差留档", "## 3.6 风险与备选", "## 八、风险与回退"):
        text = "# 报告\n\n## 一、执行摘要\n\n正文。\n\n%s\n\n| 项 | 说明 |\n|---|---|\n| a | b |\n" % head
        judged = mod.R.judge(text, "T99-任务计划执行与经验沉淀报告-2099-01-01.md")
        assert judged["criteria"]["C28"]["verdict"] == "符合", head


def test_section12_absent_scopes_record_criteria_but_keeps_sentinel():
    """未声明 §12 交付物章：记录类判 N/A，但 C28 哨兵判「不符合」——缺口不被 N/A 吞掉。"""
    text = "# 报告\n\n## 一、执行摘要\n\n正文。\n\n## 二、执行记录\n\n记录。\n"
    crit = mod.R.judge(text, "T98-任务计划执行与经验沉淀报告-2099-01-01.md")["criteria"]
    for cid in ("C24", "C25", "C26", "C29", "C31"):
        assert crit[cid]["verdict"] == "N/A", cid
    assert crit["C28"]["verdict"] == "不符合"


def test_section12_present_keeps_record_criteria_judged():
    """声明了 §12 章 ⇒ 记录类判据照常判缺（不得因收窄而整体放行）。"""
    text = "# 报告\n\n## 一、执行摘要\n\n正文。\n\n## 八、风险与偏差记录\n\n记录。\n"
    crit = mod.R.judge(text, "T97-任务计划执行与经验沉淀报告-2099-01-01.md")["criteria"]
    assert crit["C28"]["verdict"] == "符合"
    assert crit["C24"]["verdict"] in ("不符合", "部分符合")
