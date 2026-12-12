"""W1464 C 类 27 条重合项回填形态字段。

依据 W1463 去重表：30 条候选里 27 条与 B 类判据重合（同一坑的第二种表述），
本批给这 27 条补 `⇒ **形态**：<锚点>（W####）`，让「已守卫」不再是自述。
排除：① `batch_cascade` CRLF（触发面已消失·不做）② `if` return 死代码（形态难判·不做）
     ③ 隐式属性（W1463 已落地判据，不重复回填）。
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = "docs/agent/pitfalls-topics"

# (文件, 行号, 关键词, 形态字段)
TARGETS = [
    ("cascade-changelog", 34, "机械剥离 CSS 注释",
     "形态：`check_capacity_budget.INLINED_MARKER_RE` 按 `<!-- INLINED CSS … -->` 标记配对识别，"
     "不依赖注释文本（W1453·`test_inlined_marker_survives_comment_strip`）"),
    ("cascade-changelog", 39, "并行会话撞",
     "形态：`preflight_check.reservation_issues` + `read_reservations`（TTL 24h），"
     "表缺失时判「不可判」而非 FAIL（W1456）"),
    ("css-visual", 49, "括号/引号平衡",
     "形态：`scripts/check_structure.py`（`test_css_structure_guard_wired` 断言它被执行面调用·W1457）"),
    ("css-visual", 56, "inline_css",
     "形态：`scripts/inline_css.py` + tokens 副本新鲜度判据（`test_tokens_css_copy_freshness_guarded`·W1457）"),
    ("css-visual", 107, "J2 视觉回归",
     "形态：`chart_render_probe.py` 的属性集是逐条 `computed(sel, prop)` 调用，"
     "判据断言「不含 SVG stroke/fill」这句局限注释在场（W1457 实测形态）"),
    ("css-visual", 129, "公共层原件",
     "形态：与上方「机械剥离 CSS 注释」同源——`INLINED_MARKER_RE` 标记配对（W1457 CSS #4）"),
    ("data-trust", 16, "验收数字",
     "形态：`test_changelog_numbers_are_measured_this_batch` 对照 `stats.json` 实算（W1457；"
     "划段口径 W1463 修正为「只取第一个 `### ` 段」）"),
    ("data-trust", 17, "_cite_probe",
     "形态：`scripts/_cite_probe.py` + `test_citation_probe_exists_and_used`（W1457）"),
    ("flow-collab", 32, "新增门禁脚本必须同批接线",
     "形态：第 42 槽 `check_script_coverage.py`（W751 挂载·四面〔测试/门禁/CI/编排〕任一引用即算被保护）"),
    ("flow-collab", 47, "共享机制必须写入仓库内文件",
     "形态：`test_shared_mechanisms_are_tracked`（`reserve_w` / `gate_common` / `chain_sync` / "
     "`batch_closeout` 四件必须在 git 索引·W1454）"),
    ("flow-collab", 60, "跨批通用判据脚本必须留在",
     "形态：`test_script_root_resolution_matches_location`（子目录脚本不得按顶层层数 "
     "`dirname(dirname(__file__))` 解析 ROOT·W1454）"),
    ("flow-collab", 83, "取值优先级",
     "形态：`ledger_backfill --self-test` 的「正例C（`--from-git` + 显式 `--hash` 必须生效）」，"
     "`test_backfill_explicit_override_regression` 跑通（W1454）"),
    ("flow-collab", 130, "合成密钥",
     "形态：`test_no_high_entropy_secret_in_test_fixtures`（扫 tests/ 32 位以上高熵串，"
     "排除 sha/hash 样例语境·W1456）"),
    ("flow-collab", 138, "冒号陷阱",
     "形态：`test_workflow_yaml_parses`（PyYAML `safe_load` 全部 `.github/workflows/*.yml`·W1456）"),
    ("flow-collab", 159, "台账最大号",
     "形态：`reserve_w.W_RE` 改为只认表格行首 `^\\|\\s*W(\\d{3,4})\\s*\\|`，"
     "描述里预写的未来批号不再顶号（W1455 根修）"),
    ("flow-collab", 177, "占号",
     "形态：`test_reserve_root_is_repo_root` + `test_reserve_writes_cross_clone_shared_surface`"
     "（ROOT == 仓根 + 跨克隆共享面 W1121·W1455）"),
    ("flow-collab", 229, "大小写不敏感",
     "形态：`check_motion_guard.SCRIPT_RE` 用逐字符 `[sS][cC][rR][iI][pP][tT]` 而非 `re.I`，"
     "且不放松 `\\bsrc=` 负向断言（`test_html_block_regex_is_case_insensitive`·W1456）"),
    ("flow-collab", 241, "重指向判据",
     "形态：`test_no_goatcounter_guard_relocated_not_deleted`（守卫文件在、含重指向沿革、"
     "且接在 `ci.yml` 调用面·W1456）"),
    ("flow-collab", 257, "扫描面必须宽于",
     "形态：`test_shell_install_guard_covers_whole_repo`（扫全仓 `*.sh` 而非只扫 workflow·W1456）"),
    ("flow-collab", 284, "回到基线重跑",
     "形态：`test_baseline_rerun_discipline_documented`（E-233 纪律须在坑表/方法论可 grep·W1456）"),
    ("flow-collab", 310, "改动集",
     "形态：`check_changed.sh` 补 `git diff --name-only HEAD~1 HEAD` + "
     "`test_changed_set_includes_committed_files`（E-323 根修·W1456）"),
    ("git-concurrency", 29, "脚本三档归位",
     "形态：第 42 门禁 C4（`check_script_coverage.py`）——历史批 `_w*.py|js` 仍在 `scripts/` 根即判红"),
    ("git-concurrency", 32, "touches",
     "形态：`preflight_check` 的 touches 声明与交集拒绝（W1449–W1451 补 53 例负样本，含登记面归一与分派抽函数）"),
    ("js-csp-runtime", 12, "generate_csp",
     "形态：`generate_csp.py --check` 零漂移（`test_csp_hash_zero_drift`·W1457 同族合并 #5/#7/#9）"),
    ("js-csp-runtime", 16, "isort",
     "形态：ML 脚本 import 块标 `# noqa: I001`（`test_ml_script_import_order_marked`·W1457）"),
    ("js-csp-runtime", 21, "第三次复发",
     "形态：同 `test_csp_hash_zero_drift`（W1457 把 #5/#7/#9 三条同族合并为一组直接跑 `--check`）"),
    ("js-csp-runtime", 31, "CSP 哈希失配",
     "形态：同上——收官链 `_step_csp` 跑写路径、`_step_cspcheck` 跑检查（`test_csp_write_path_is_used_in_closeout`·W1457）"),
]


def main():
    changed, skipped, mismatch = 0, 0, []
    for fname, ln, key, form in TARGETS:
        path = "%s/%s.md" % (ROOT, fname)
        lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
        idx = ln - 1
        if idx >= len(lines):
            mismatch.append("%s:%d 越界" % (fname, ln))
            continue
        line = lines[idx]
        if key not in line:
            mismatch.append("%s:%d 关键词 %r 不匹配" % (fname, ln, key))
            continue
        if "⇒ **形态**" in line:
            skipped += 1
            continue
        lines[idx] = line.rstrip("\n") + " ⇒ **" + form + "**（W1464 回填）。\n"
        open(path, "w", encoding="utf-8", newline="\n").write("".join(lines))
        changed += 1
    print("---- 回填 %d 处 · 跳过 %d · 不匹配 %d ----" % (changed, skipped, len(mismatch)))
    for m in mismatch:
        print("  MISMATCH " + m)


if __name__ == "__main__":
    main()
