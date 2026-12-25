# lint_links_rs — 站内链接校验 Rust 等价试点（W1533 / T142）

> 定位：`scripts/lint_links.py`（575 行纯标准库）的零外部 crate Rust 等价实现，用于验证分层渐进 Rust 化的收益与语义等价性。**双轨接入已落地（W1533 接入专项）**：`Makefile links` 与 `scripts/ci_sim.py`「全仓链接」已切到本入口，`scripts/lint_links.py` 保留为全功能正本（`--external`/`--all`/`--fix` 仍由 Python 提供），零功能损失。

## 1. 覆盖范围与边界

| 项 | 状态 |
|---|---|
| 默认站内校验（`--dir` / `--internal` / `--exclude` / `--root`） | 已等价实现，输出逐行一致 |
| `--external` / `--all` / `--fix` | 显式 fail-closed 拒绝（退出码 2），不静默跳过 |
| 外部 crate | 0（`Cargo.toml` 无 `[dependencies]` 条目） |
| 编译产物默认缓存 | `tmpe/rust-target`（gitignore），可用 `--path` 覆盖 |

## 2. 构建入口（完整可粘贴）

```bash
python scripts/lint_links_rs/build.py
python scripts/lint_links_rs/build.py --path D:/xiyouji/tmpe/rust-target
python scripts/lint_links_rs/build.py --check
```

`build.py` 自动定位 `cargo`（先查 PATH，再查 `~/.cargo/bin`），设置 `CARGO_TARGET_DIR`、调用 `cargo build --release --manifest-path scripts/lint_links_rs/Cargo.toml`，并校验产物存在；`--check` 在构建后对 `--dir site` 跑 Python/Rust 双轨逐行对拍，0 差异才返回 0。

首次安装 Rust 工具链（需用户批准）：

```bash
winget install --id Rustlang.Rustup -e --accept-source-agreements --accept-package-agreements
rustc --version
cargo --version
```

若安装器退出码非零，先核对 `C:\Users\<USER>\.cargo\bin` 是否已落盘且用户 PATH 是否含该目录（PRE-03）；当前 Git Bash 会话可显式执行 `export PATH="/c/Users/<USER>/.cargo/bin:$PATH"`。

## 3. 运行与对拍

```bash
tmpe/rust-target/release/lint_links_rs.exe --dir site
python archive/scripts/batches/w15xx/_w1533_dual_check.py --limit 20 --step 36 --path scripts/output/_w1533_dual_check.json
```

20 个历史提交集 × site/docs = 40 组逐行 0 差异、退出码全等；当前 HEAD `--dir site` 25,383 行逐字节一致。墙钟中位数 23.741s → 5.367s（4.42×，−77.4%）。

## 4. 双轨接入形态与边界（W1533 接入专项）

| 入口 | 现役命令 | 说明 |
|---|---|---|
| `make links` | `python scripts/lint_links_rs/build.py --run --dir .` | 构建（缓存命中约 0.2s）+ Rust 全仓站内校验（32,621 链接 0 broken） |
| `make rust-check` | `python scripts/lint_links_rs/build.py --check --check-dir .` | 全仓 Python/Rust 双轨逐行等价对拍（32,628 行 0 差异） |
| `scripts/ci_sim.py`「全仓链接」 | `{py} scripts/lint_links_rs/build.py --run --dir .` | CI 侧预演与 pre_push_gate 同步切换；依赖 runner 预装 rustc/cargo，缺失即 fail-closed 报错，不静默回退 Python |
| `python scripts/lint_links.py --external` / `--all` / `--fix` | Python 全功能正本 | 外链探测与自动修复仍由 Python 提供，零功能损失 |

**为什么双轨接入而非全功能替换**：零外部 crate 约束下实现 TLS/HTTP 客户端不现实，引入 crate 又破坏供应链与零外域约束；而 `make links` 与 `ci_sim` 均只调用站内只读模式，切换这两处即可获得 4.42× 收益且零功能损失。`scripts/lint_links.py` 与 `tests/unit/test_lint_links_refactor.py` 契约锁原样保留。

**未提交期间的 ci_sim 行为**：`ci_sim.py` 在 HEAD 干净检出上建临时 worktree；W1533 未提交时 HEAD 不含 `scripts/lint_links_rs/`，故「全仓链接」按 fail-closed 报 `can't open file ...build.py`（预期红，非缺陷）。提交 W1533 后该检出即包含 Rust 试点，需复跑 `python scripts/ci_sim.py` 确认归绿。

详细实测、五处跨平台语义根因修复与复算命令见 `docs/11-方案报告/调研与数据复盘/Rust试点性能实测与语义修复复盘-2026-12-25.md`。
