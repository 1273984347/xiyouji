# Makefile — 《西游记》项目统一编排入口
#
# 用法:
#   make help        查看全部目标
#   make <target>    执行指定目标
#
# 约定:
#   - 解释器：目标内 `python`/`pytest` 为可移植形态（AGENTS §4.3·CI/Unix 通用）；本机
#     PowerShell 侧 `python` 是应用执行存根（调用即 exit 9009），本机跑请改 `py -3` 前缀
#     直调对应脚本；现代 Linux 常只有 `python3` 无 `python`——本 Makefile 面向 Unix/WSL/CI。
#   - 跨平台命令：test/clean/lint 目标使用 Python 子shell 替代 bash 语法
#   - 任一命令失败即整体退出（makefile 默认行为）
#   - 目标注释 `## ` 由 help 目标自动解析

.PHONY: help analyze analyze-list analyze-only screenshots slice audit lint links rust-build rust-check test ci clean release data-validate docs-index validate-en ledger cross-line lfs-text-purity gate

gate: ## W1215：推送前一命令真全量（guardrails→verify full→pytest→ci_sim）
	python scripts/pre_push_gate.py

help: ## 显示所有目标
	@python -c "import re; lines=open('Makefile',encoding='utf-8').read().splitlines(); print('\n用法:\n  make <target>\n\n目标:'); [print(f'  {m.group(1):<15} {m.group(2)}') for l in lines for m in [re.match(r'^([a-zA-Z_-]+):.*?##\s*(.*)', l)] if m]; print('')"

analyze: ## 运行 A-AH 34 类分析脚本（自动发现，批量调度）
	@echo "==> analyze: 批量运行 A-AH 34 类分析脚本"
	python scripts/run_all.py
	@echo "==> analyze 完成"

analyze-list: ## 列出会运行的脚本（dry-run）
	@python scripts/run_all.py --dry-run

analyze-only: ## 仅跑指定类别，如 make analyze-only ONLY=A,B,F
	@python scripts/run_all.py --only $(ONLY)

screenshots: ## Playwright 双视口截图（desktop + mobile）
	@echo "==> screenshots: Playwright 双视口截图"
	cd scripts && npm run screenshots
	@echo "==> screenshots 完成"

slice: ## 800px 切片（Pillow）
	@echo "==> slice: 800px 切片"
	python scripts/slice_screenshots.py --output-dir scripts/output/screenshots
	@echo "==> slice 完成"

audit: ## 表格无容器扫描 + JS 语法检查 + SVG 负宽度检查（dry-run）
	@echo "==> audit: 表格无容器 / JS 语法 / SVG 负宽度"
	python scripts/detect_unwrapped_tables.py
	node scripts/check_js_syntax.js
	python archive/scripts/fix_svg_negative_widths.py --dry-run
	@echo "==> audit 完成"

lint: ## ruff + eslint（如配置存在）— 跨平台兼容
	@echo "==> lint: ruff + eslint"
	@python -c "import shutil,sys,subprocess; rc=0; exec('''for t in ['ruff','eslint']:\n p=shutil.which(t)\n if p:\n  args=[t]+(['check','scripts/','tests/','mcp-server/'] if t=='ruff' else ['.'])\n  r=subprocess.run(args)\n  rc=rc or r.returncode\n else:\n  print(f'  [skip] {t} 未安装')\n'''); sys.exit(rc)"
	@echo "==> lint 完成"

lfs-text-purity: ## LFS 文本纯净性门禁（索引 blob 口径·文本文件不得被 LFS 托管）
	@echo "==> lfs-text-purity: 检查被跟踪的文本文件是否被 LFS 托管"
	python scripts/check_lfs_text_purity.py --gate
	@echo "==> lfs-text-purity 完成"

links: ## 链接校验（Rust 等价实现·4.42×；外链探测/自动修复请用 python scripts/lint_links.py --external/--fix）
	@echo "==> links: 全仓库链接校验（Rust 等价入口·排除第三方包/模板）"
	python scripts/lint_links_rs/build.py --run --dir .
	@echo "==> links 完成"

rust-build: ## 构建 lint_links_rs 零依赖 Rust 二进制（默认缓存 tmpe/rust-target）
	python scripts/lint_links_rs/build.py

rust-check: ## 构建并对全仓 --dir . 做 Python/Rust 双轨逐行等价对拍
	python scripts/lint_links_rs/build.py --check --check-dir .

data-validate: ## JSON 数据完整性校验（output/data/ 131 个文件）
	@echo "==> data-validate: JSON 结构完整性"
	@# W726 修复：output/data/*.json 系 .gitignore 可重建产物，fresh clone 未跑 make analyze 时
	@# 目录为空 → data_validate.py「未找到任何 .json 文件」rc=1，make ci 第 5 步必挂。
	@# 空目录=数据未生成（非数据损坏）→ 提示先行 make analyze 并以 0 跳过，不弱化校验语义。
	@python -c "from pathlib import Path; import sys; d=Path('scripts/output/data'); sys.exit(0 if any(d.glob('*.json')) else print('  [skip] output/data 为空——请先运行 make analyze 生成数据'))"
	python scripts/data_validate.py --quiet
	@echo "==> data-validate 完成"

validate-en: ## 英文站 CJK 校验（script CJK=0 + chrome 白名单·138 页）
	@echo "==> validate-en: 英文站校验"
	python scripts/validate_en.py --all
	@echo "==> validate-en 完成"

docs-index: ## 生成/更新 docs/INDEX.md（321 篇文档索引）
	@echo "==> docs-index: 生成文档索引"
	python scripts/docs_index.py
	@echo "==> docs-index 完成"

dukou-footer: ## dukou 页脚链生成 + 第 80/82 槽探针重跑（W1336·页面一改报告即陈旧）
	@echo "==> dukou-footer: 页脚链生成"
	python scripts/gen_version_footer.py --apply
	@echo "==> dukou-footer: 重跑第 80 槽探针（body + graphic）"
	node scripts/svg_text_contrast_probe.js
	node scripts/svg_text_contrast_probe.js --bg-mode graphic --out scripts/output/svg_text_contrast_graphic_report.json
	@echo "==> dukou-footer: 重跑第 82 槽渲染档案"
	python scripts/output/_w1266_render_legend.py
	@echo "==> dukou-footer 完成"

archive-manifest: ## 归档分卷清单对拍（--check·W1335）
	@echo "==> archive-manifest: 清单与磁盘对拍"
	python scripts/gen_archive_manifest.py --check
	@echo "==> archive-manifest 完成"

test: ## pytest（python -m pytest tests/）— 跨平台兼容
	@echo "==> test: pytest"
	@python -c "from pathlib import Path; import subprocess, sys; sys.exit(subprocess.run([sys.executable, '-m', 'pytest', 'tests/', '-q']).returncode if Path('tests').is_dir() else (print('  [skip] tests/ 目录不存在'), 0)[1])"
	@echo "==> test 完成"

ci: ## CI 本地预跑 = lint + test + audit + links + data-validate + docs-index + validate-en + cross-line
	@echo "==> ci: lint + test + audit + links + data + docs + validate-en + cross-line"
	$(MAKE) lint
	$(MAKE) test
	$(MAKE) audit
	$(MAKE) links
	$(MAKE) data-validate
	$(MAKE) docs-index
	$(MAKE) validate-en
	$(MAKE) ledger
	$(MAKE) cross-line
	@echo "==> ci 完成"

ledger: ## 共享面串行化机制自测（台账回填独占 + 收官回填体检 + 三判据可证伪性·W933）
	@echo "==> ledger: 台账工具自测 + 三判据可证伪性验证"
	python scripts/ledger_backfill.py --self-test
	python scripts/ledger_close_check.py --self-test
	python scripts/ledger_mutation_test.py
	@echo "==> ledger 完成"

cross-line: ## 跨行改写门禁（改写面正则不得跨行吞内容·W1014）
	@echo "==> cross-line: 改写面正则跨行吞并扫描（高危必须 0 处）"
	python scripts/check_cross_line_rewrite.py --gate
	@echo "==> cross-line 完成"

release: ## 版本发布前体检（doc-sync + git 状态 + pytest + checklist）
	@echo "==> release: 版本发布前体检"
	python scripts/release.py
	@echo "==> release 完成"

clean: ## 清理 screenshots 过期产物（切片 / 诊断报告 / pyc 缓存）— 跨平台兼容
	@echo "==> clean: 清理过期产物"
	@python -c "import shutil,os; from pathlib import Path; root=Path('.'); shutil.rmtree(root/'scripts/output/screenshots/slices/desktop', ignore_errors=True); shutil.rmtree(root/'scripts/output/screenshots/slices/mobile', ignore_errors=True); [p.unlink(missing_ok=True) for p in [root/'scripts/output/screenshots/overflow-diagnosis.json', root/'scripts/output/screenshots/overflow-diagnosis.md']]; [shutil.rmtree(p, ignore_errors=True) for p in root.rglob('__pycache__')]; [f.unlink() for f in root.rglob('*.pyc')]"
	@echo "==> clean 完成"
