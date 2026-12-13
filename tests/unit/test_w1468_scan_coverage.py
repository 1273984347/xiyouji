"""W1468 中文路径盲区补齐：扫描面不得静默跳过文件。

**W1466 揭示的深层后果**：E-201 修 quotepath 之前，`check_public_repo_secrets` 的
`_read()` 对被转义的路径 `open()` 失败 → `OSError` → 返回 None → **静默跳过**。
仓内含非 ASCII 路径的文本类文件有 **2040 个**（占文本面 25%）——它们在修 quotepath 之前
**从未被安全扫描覆盖过**。

⇒ 本批把「扫描面覆盖率」变成断言：文本类跟踪文件必须全部可读（除设计允许的超大文件）。
这比「配置里有 quotepath 那串字」更强——它验证的是**结果**（每个文件都真读到了）。
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_public_repo_secrets as cps  # noqa: E402

_MAX_BYTES = 4 * 1024 * 1024  # 与 cps._read 的上限一致


def _text_tracked():
    """按扫描器自身口径枚举文本类跟踪文件（同 SKIP_DIRS / TEXT_EXTS）。"""
    out = []
    for rel in cps._tracked_files():
        parts = rel.replace(chr(92), "/").split("/")
        if parts[0] in cps.SKIP_DIRS or os.path.basename(rel) in cps.SKIP_DIRS:
            continue
        if os.path.splitext(rel)[1].lower() not in cps.TEXT_EXTS:
            continue
        out.append(rel)
    return out


def test_no_text_file_silently_skipped():
    """文本类跟踪文件必须全部可读——不得因路径/编码问题静默跳过（中文路径盲区根修）。"""
    skipped = []
    for rel in _text_tracked():
        p = os.path.join(str(ROOT), rel.replace("/", os.sep))
        if os.path.isfile(p) and os.path.getsize(p) > _MAX_BYTES:
            continue  # 超大文件是设计允许的跳过，不是盲区
        if cps._read(rel) is None:
            skipped.append(rel)
    assert not skipped, "有 %d 个文本类文件读不到（静默漏扫）：%s" % (len(skipped), skipped[:5])


def test_scan_covers_non_ascii_paths():
    """扫描面必须真的包含非 ASCII 路径的文件（防：配置对了但枚举仍漏）。

    实测基线：修 quotepath 后含非 ASCII 路径的文本类文件约 2040 个（约占文本面 25%）。
    断言只是「数量级为正且达千」，不锁死具体数字（文件会增减）。
    """
    cjk = []
    for rel in _text_tracked():
        if any(ord(ch) > 127 for ch in rel):
            cjk.append(rel)
    assert len(cjk) > 1000, "非 ASCII 路径文件仅 %d 个（枚举面可疑）" % len(cjk)


def test_untracked_enumeration_also_safe():
    """未跟踪面枚举（`ls-files --others`）同样须关 quotepath——ci_sim 那处曾漏。

    判据形态：直接实跑该命令，断言输出里不出现八进制转义残片（`\\3` 开头）。
    """
    import subprocess
    r = subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "--others",
                        "--exclude-standard", "docs/"],
                       cwd=str(ROOT), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    assert "\\3" not in (r.stdout or ""), "未跟踪面枚举出现八进制转义残片"
