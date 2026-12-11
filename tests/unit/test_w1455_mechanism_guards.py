"""W1455 流程协作面（二）：#28 / #29 / #30 / #36 四条机制面判据。

都是「机制生效性」类——不是某个文件对不对，而是**机制在当前环境真的在起作用**：

- **#28**（E-83）取号口径：台账最大号只认**表格行首**，不吃描述里预写的未来批号。
- **#29**（E-128）占号位置：预约表必须落在**仓内 + 跨克隆共享面**，否则隔离 clone 撞号。
- **#30**（E-140）级联幂等：`batch_cascade` 对已落段必须幂等，不得推出错误新段号。
- **#36**（E-312）钩子生效：`core.hooksPath` 必须在每个克隆显式配置，否则机器约束退化为纪律。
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

import reserve_w as rw  # noqa: E402

# ---------------- #28：取号口径只认行首 ----------------

def test_ledger_max_ignores_inline_future_numbers():
    """#28：描述里写的「下一批 = W9999」不得被计入最大号（E-83 病根）。

    病根：全文 `W(\\d{3,4})` 把台账正文里预写的未来批号一起算进去 ⇒ 取号跳过被提到的号。
    """
    sample = "| W1454 | 描述里写了下一批 = W9999 |\n- 正文提及 W8888\n| W1455 | 正常行 |\n"
    got = rw.W_RE.findall(sample)
    assert got == ["1454", "1455"], "取号口径吃进了描述里的批号：%s" % got
    assert "8888" not in got and "9999" not in got


def test_ledger_max_on_real_ledger_matches_row_count():
    """#28 附带：真实台账的最大号必须等于最后一行行首号（不被任何正文干扰）。"""
    text = (ROOT / "docs" / "00-导读" / "W批次编号对账表.md").read_text(encoding="utf-8")
    rows = [int(m) for m in rw.W_RE.findall(text)]
    assert rows, "台账未解析出行首批号"
    assert rw.ledger_max() == max(rows), "ledger_max 与行首最大号不一致"


# ---------------- #29：占号必须在主仓 + 跨克隆共享 ----------------

def test_reserve_root_is_repo_root():
    """#29 前半：预约表基准路径必须由脚本位置推出，且等于 git 仓根。"""
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    top = r.stdout.strip().replace("\\", "/")
    assert top, "git rev-parse 失败"
    assert Path(rw.ROOT).resolve() == Path(top).resolve(), \
        "reserve_w 的 ROOT 不是仓根（占号会落到别处）"


def test_reserve_writes_cross_clone_shared_surface():
    """#29 后半（W1121）：预约须同时落**用户级共享表**，否则隔离 clone 各占各的号 ⇒ 撞号。"""
    src = (SCRIPTS_DIR / "reserve_w.py").read_text(encoding="utf-8")
    assert "W1121" in src, "跨克隆共享面的实现标记丢失（E-128 回归锁）"
    # 用户级共享表路径必须出现（写入侧）
    assert re.search(r"(home|USERPROFILE|expanduser).{0,80}reservation", src, re.I), \
        "未发现用户级共享表写入逻辑（隔离 clone 必撞号）"


# ---------------- #30：级联幂等（已落段不得重推新号） ----------------

def test_batch_cascade_has_idempotent_guard():
    """#30：`batch_cascade.py` 必须有「段已存在 ⇒ 幂等跳过」的守卫（W1122/W1144）。"""
    src = (SCRIPTS_DIR / "batch_cascade.py").read_text(encoding="utf-8")
    assert "W1122" in src, "幂等守卫的实现标记丢失（E-140 回归锁）"
    # 守卫形态：先判已落段（cl_has / exists / 一致）再决定写
    assert re.search(r"(cl_has|seg_exists|already|幂等)", src), "未发现幂等判定"


def test_batch_cascade_dry_run_does_not_advance_number():
    """#30 动态：对**已落段**的 spec 干跑，不得推出错误的新段号。

    病根（W1113）：已落段后重跑会按「CHANGELOG 现役段 + 1 + 缺口数」推出错误新段号
    并断言失败。**正确行为有两条**：① 幂等退出 0；② 拒绝重复插入（内容不一致时）。
    两者都合格——判据是「不出现『段号应为』这类错误推断」。
    """
    spec = ROOT / "scripts" / "output" / "_w1454_spec.json"
    if not spec.is_file():
        pytest.skip("缺 W1454 spec 夹具")
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "batch_cascade.py"),
                        "--spec", str(spec)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=str(ROOT), timeout=180)
    out = r.stdout + r.stderr
    assert "段号应为" not in out, "推出了错误的新段号（E-140 病根复发）：%s" % out[-300:]
    ok = r.returncode == 0 or ("已存在" in out) or ("幂等" in out)
    assert ok, "既非幂等也非显式拒绝：%s" % out[-300:]


# ---------------- #36：core.hooksPath 生效性 ----------------

def test_hooks_path_configured_and_files_present():
    """#36：仓内版本化钩子 ≠ 已生效——`core.hooksPath` 是**仓库本地配置**，每个克隆须一次性配置。

    未配置时 skip（CI / 新克隆）：这是**环境前提**而非仓库缺陷，用 skip 而非 fail，
    避免 CI 永远红；但本地一旦配置了就必须指向 `.githooks` 且钩子文件在位。
    """
    r = subprocess.run(["git", "-C", str(ROOT), "config", "--get", "core.hooksPath"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    val = r.stdout.strip()
    if not val:
        pytest.skip("core.hooksPath 未配置（CI/新克隆）——克隆后须一次性 git config core.hooksPath .githooks")
    assert val.replace("\\", "/").rstrip("/") == ".githooks", \
        "core.hooksPath 指向 %r 而非 .githooks（仓内钩子未生效）" % val
    for name in ("pre-commit", "pre-push"):
        assert (ROOT / ".githooks" / name).is_file(), ".githooks/%s 缺失" % name
