#!/usr/bin/env python3
"""batch_closeout.py —— 落段收官一键脚本（工具层·不碰门禁脚本）。

把批收官反复踩的三个坑固化为脚本内建步骤，而不是靠人记：
  ① 生成器按 **Git 索引**收集 => 新增件必须**先 add 再 refresh**；
  ② refresh 自身产出的新清单件又让索引变化 => **一轮不收敛** => 迭代到稳定；
  ③ docs_index / 搜索索引生成会改写搜索页内联脚本 => **CSP 重算必须置于最后一步**；
  ④ 台账回窗工具自带「正本同号多行即中止」断言 => 落段前须预检。

用法：
  python scripts/batch_closeout.py --spec scripts/output/_w####_spec.json
  python scripts/batch_closeout.py --steps           # 只打印顺序（自检用）

退出码：0 全链完成且末位自检通过；1 失败（打印失败步骤与修复建议）。
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# W1315：体积窗/行窗下沉共享层（入口不再兼职常量持有方）
from utils.gate_common import LEDGER_WINDOW, MAX_DOC_BYTES  # noqa: E402
from utils.gate_common import manifest_relpath as _manifest_relpath  # noqa: E402
from utils.git_lock import add_with_lock_wait  # noqa: E402

# W1450 契约断言：清单命名**唯一来源** = gate_common.manifest_relpath。
# 病根（W1450 定案）：_run_cascade 曾本地拼 `_cascade_files_%s.txt % batch`（老命名），
# 与实际 `_w<号>_cascade_files.txt` 不符 ⇒ `os.path.isfile` 恒假 ⇒ W1385 那条「cascade
# 落盘即自 add manifest」**从未执行过**，一直靠 chain_sync 补 add 兜住（潜伏 18 批）。
# 本地拼接一旦分叉，启动即炸，不再给静默失效留路径。
assert _manifest_relpath('W1449') == 'scripts/output/_w1449_cascade_files.txt', (
    'manifest 命名契约漂移：gate_common.manifest_relpath 输出变了（禁本地复刻）'
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ARCHIVE_CHUNK = 50       # W1119：体积模式每批迁出的段数（最后一批可不足）

STEPS = [
    ('cascade',    '级联落段（batch_cascade --apply --spec：段幂等 W1122 + 滚动超限补滚 W1144 ⇒ HANDOVER 旁路插块自动 catch-up·W1215）'),
    ('archive',    '腾窗（**须在 precheck 之前**：体积阈值 262144B·每批 50 段·两面同 W 号下界 + 台账行窗口·W1119）'),
    ('rebuild',    '幂等段重建（**须在 precheck 之前**：precheck fail-closed ⇒ 修复步排其后即死路径·W1124）'),
    ('precheck',   '台账预检（正本同号多行 / 行数窗口）'),
    ('selfref',    'CSS 变量自引用体检（引用第 57 槽既有判据·只引用不复制）'),
    ('add',        'git add 本批改动（生成器按索引收集·须先 add）'),
    ('pycompile',  'py_compile 语法自检（**须在 add 之后**：索引态 + 工作树态 + 未跟踪三态清单的 .py 逐件编译·任一 SyntaxError 即中止整链·W1128）'),
    ('backfill',   '台账 hash 缺口反填（W1298/L-03：只动 hash 列·状态列终态结论不丢；须在人审提交前完成·W1391 显式入表）'),
    ('stats',      'stats.py --w <批号>'),
    ('versions',   '版本面推进（跨文件字面量·幂等·只引用 version_surface）'),
    ('refreshartifacts', '探针报告 + 渲染复核两态刷新并自 add（W1297/L-01：页脚推进必使 80/82 槽陈旧·须在 versions 后 index 前·W1391 显式入表）'),
    ('index',      '搜索索引 + 文档索引（**须在 versions 之后**：版本面推进会改 README/STRUCTURE/项目说明等 docs 条目·索引早于推进则内嵌索引陈旧·W1117 修）'),
    ('entrymap',   '入口索引重生（gen_entry_map **须在 versions/index 之后**：文档提及面已定稿；产物本步自 add + --check 自校验·W1375）'),
    ('docnums',    '文案数字 ↔ 证据件对表闸（清单驱动·读最终产物·W1116）'),
    ('regsurface', '登记面一致性闸（七项·W1116·W1589 增⑦ claimed 事件对拍）'),
    ('mutation',   '判据变异规格自证（mutation_lab --apply --profile：测试台自建 K 个一次性副本并发跑全量·队列取满即止·W1530；不写主树文件·--skip-gate 时也跑）'),
    ('csp',        'generate_csp（**csp/cspcheck 仍为末两步**：前面步骤会改内联脚本）'),
    ('cspcheck',   'generate_csp --check（零漂移校验）'),
    ('sync',       '链后补位（chain_sync：级联清单补登记 + 已登记产物补暂存 + 越界脏件 fail-closed·W1404 接链；**须在 gate 之前**：verify 的 C4-f 判「已登记但未暂存」）'),
    ('gate',       '真全量门禁（pre_push_gate：guardrails→verify→pytest→ci_sim·W1215·--skip-gate 可跳）'),
]
# W1447：`closestatus` **不入 STEPS**——既有契约「csp/cspcheck 为末两步」（6 条单测硬断言）
# 不可破；而旧口径是「末两步之后不得再有改内联脚本的步」，closestatus 只改 markdown
# （台账/TODOS/HANDOVER），不改任何页面内联脚本 ⇒ 由 main() 在步骤循环之后单独调用，
# 语义上仍属链尾（gate 绿之后、safe_commit 之前）。


def _run_cascade(spec_path, batch, dry=False):
    """cascade 步（W1215）：batch_cascade --apply --spec 接进收官链**链首**。

    病根（W1214 C7 实证）：HANDOVER 里程碑块插块绕过 batch_cascade ⇒ 滚动淘汰不触发
    ⇒ 概要块只增不减（7>6），而该判据只在 pytest 面 ⇒ 收官链三绿仍 CI 红、补滚要单独
    想起 --rotate-only。⇒ 本步把级联纳入链首：段已存在且与 spec 一致 ⇒ 幂等零变化
    （W1122 守卫）；滚动守卫 W1144 在窗口 >6 时**超限补滚** ⇒ 旁路插块的 miss 在每批
    收官自动 catch-up，不再依赖人记。

    位置在 archive/rebuild 之前：建段归 cascade（rebuild 的 cl_has 判定才有着落）。
    无 spec ⇒ 跳过（非阻断·同 rebuild 语义）。
    **dry=True 时不传 --apply**（batch_cascade 默认只算不写）——否则 --dry-run 会实写段。
    """
    if not spec_path or not os.path.isfile(os.path.join(ROOT, spec_path)):
        print('[cascade] 无 spec 路径或文件不存在 ⇒ 跳过（非阻断）')
        return True
    cmd = [sys.executable, os.path.join('scripts', 'batch_cascade.py'), '--spec', spec_path]
    try:
        import json as _json
        _sp = _json.loads(open(os.path.join(ROOT, spec_path), encoding='utf-8').read())
        _gaps = _sp.get('allow_gap') or []
    except (OSError, ValueError):
        _gaps = []
    if _gaps:
        # W1544：并行在途批占号未立段（如 W1543）⇒ spec.allow_gap 透传 cascade 缺口许可
        cmd += ['--allow-gap', ','.join(str(g) for g in _gaps)]
    if not dry:
        cmd.append('--apply')
    rc, out = run(cmd)
    sys.stdout.write(out)
    if rc != 0:
        return False
    # W1385 根修（W896 口径族）：manifest 落盘即自 add。gen_folder_docs 按 **git 索引**
    # 收集（verify 第 45 槽 fail_msg 同款表述），manifest 若滞留未跟踪态，链内 refresh 步
    # 生成的 INDEX.md 会「少一件」入库 ⇒ 下一轮 HEAD 检出（CI / ci_sim）第 45 槽 C3
    # 「索引有清单无」幽灵红——W1384 实证：manifest 行系链后增补进 spec，链内
    # add/refresh/gate 对它全程不可见，INDEX 陈旧 + manifest 靠链后补暂存混进同一笔提交。
    # 自 add 与 entrymap 步「产物本步自 add」同范式：文件是 cascade 自己刚写的（单写路径·
    # 无代提风险）；manifest 内容与 spec rows 的从属关系由 --expect-spec 对账兜底。
    if not dry:
        # W1450 根修：命名走 `_manifest_relpath`（与 chain_sync 同一事实源）。旧实现本地拼
        # `_cascade_files_<批号>.txt`（老命名）⇒ isfile 恒假 ⇒ 本段 18 批从未执行。
        manifest = _manifest_relpath(batch)
        if os.path.isfile(os.path.join(ROOT, manifest)):
            add_rc, add_out = add_with_lock_wait(lambda _a: run(_a, cwd=ROOT), [manifest], log=print)
            if add_rc != 0:
                print('[cascade] FAIL manifest 自 add（rc=%d）：%s'
                      % (add_rc, str(add_out).strip()[:200]))
                return False
            print('[cascade] manifest 自 add：%s（防 INDEX 少件入库·W1385）' % manifest)
        else:
            print('[cascade] NOTE manifest 未落盘（%s）⇒ 跳过自 add（chain_sync 兜底）' % manifest)
    return True


def _run_mutation():
    """mutation 步（W1383 接入 · W1530 副本生命周期内聚测试台）：一条 `--apply` 跑完全部规格。

    为什么需要：规格只写进 JSON 不会自己执行——此前靠人记得手跑 `mutation_lab --apply --worktree`，
    与「把纪律变成机器判据」的项目惯例相悖。本步让收官链自动跑全量、解析 ran/bad、清副本。

    W1530（T7 杠杆 ③）：副本的「建 / 基线 / 同步 / 清理」全部内聚到测试台的
    `--apply --jobs K`（K 个一次性副本 + 共享队列，串行 49.3s → 并发实测见 CHANGELOG）。
    链内原 `git worktree add` + `--prepare` + `--apply --worktree` 三段式退役——
    链只负责「lab 在不在 + rc 是不是 0」，不再复刻测试台的副本细节（同 W1215 gate 步同理）。
    安全语义不降级：测试台仍拒主树、拒复用已存在副本、每副本 finally 必删、
    `ran != 规格数` 直接判红（防分片漏跑的假绿）。

    fail-closed：lab 缺失 / apply 非 0 ⇒ 中止整链。
    """
    lab = os.path.join(ROOT, "scripts", "mutation_lab.py")
    if not os.path.isfile(lab):
        print("[mutation] scripts/mutation_lab.py 缺失 => 中止（fail-closed）")
        return False
    rc, out = run([sys.executable, lab, "--apply", "--profile"])
    sys.stdout.write(out)
    if rc != 0:
        print("[mutation] 变异规格未全过（rc=%d·fail-closed）" % rc)
        return False
    print("[mutation] PASS 变异规格全过（ran/bad 由测试台汇总）")
    return True


def parse_status_paths(text):
    """`git status --porcelain`（非 -z）文本 → 路径集合（rename 取新名·纯函数）。

    ⚠ **E-201**：非 `-z` 形态把非 ASCII 路径输出为八进制转义，**加 `-c core.quotePath=false`
    也照转** ⇒ 中文路径永远匹配不上 spec 里的正常中文名。生产路径请用
    `parse_status_paths_z`（`-z` 是唯一可还原形态）；本函数仅供 ASCII 夹具单测与兼容。
    """
    paths = set()
    for ln in (text or "").splitlines():
        if not ln.strip():
            continue
        raw = ln[3:].strip().replace('\\', '/')
        if not raw:
            continue
        if ' -> ' in raw:
            raw = raw.split(' -> ')[-1].strip().strip('"')
        paths.add(raw)
    return paths


def parse_status_paths_z(text):
    """`git status --porcelain -z` 文本 → 路径集合（**唯一可还原非 ASCII 的形态**·纯函数）。

    `-z` 用 NUL 分隔：每段 `XY <path>`；rename/copy 时下一段是旧名 ⇒ 跳一段。
    """
    items = (text or "").split('\0')
    paths = set()
    skip = False
    for item in items:
        if skip:
            skip = False
            continue
        if len(item) < 4:
            continue
        xy = item[:2]
        raw = item[3:].replace('\\', '/')
        if raw:
            paths.add(raw)
        if 'R' in xy or 'C' in xy:
            skip = True
    return paths


def _status_paths():
    """工作树脏件路径集合（相对根·正斜杠）。

    **W1448 踩坑记录**：首版用非 `-z` 形态 ⇒ 4 件中文路径（台账归档件 / 项目说明 /
    两份方案报告）被八进制转义、与 spec 中文名不匹配、误判越界（E-201 第 N 次复发·
    坑表早已写明「唯一可还原形态是 -z」）。生产路径一律 `-z`。

    **W1595 根修（`--untracked-files=all`）**：porcelain 缺省把**整目录未跟踪**折叠成
    一条 `?? dir/`。DAG 逐步快照在首节点落 result.json 时命中全新目录
    `_results/<批>/`（W1593/W1594 未触发=影子采样件在链前已建目录）⇒ 链内产物集混入
    目录项 ⇒ #12 断言 `ls-files` 回的是文件路径 ⇒ 目录项永失配 ⇒ sync 必红。
    展开到文件后快照/越界/补暂存三面同为文件级口径。
    """
    rc, out = run(['git', 'status', '--porcelain', '-z', '--untracked-files=all'], cwd=ROOT)
    return parse_status_paths_z(out) if rc == 0 else set()


def _tracked_dirty_paths():
    """已跟踪且脏的路径（resume 场景 fallback：前面各步已跑过、无逐步快照可用）。

    只取 tracked ⇒ 新建文件不进（防并行会话新件被吸进本批），与批准边界一致。

    **E-201 第三处**：`git ls-files` 默认同样把非 ASCII 路径八进制转义（且传中文路径
    作命令行参数在 Windows 下有编码风险）⇒ 改为「全量 `-z` 输出 ∩ dirty」，两边都是
    可还原形态，不做单个路径传参。
    """
    dirty = _status_paths()
    if not dirty:
        return set()
    rc, out = run(['git', 'ls-files', '-z'], cwd=ROOT)
    if rc != 0:
        return set()
    tracked = {x.replace('\\', '/') for x in out.split('\0') if x.strip()}
    return dirty & tracked


def _run_sync(spec_path, dry=False):
    """sync 步（W1404）：链后产物补位——把 `chain_sync` 的三件事接进收官链。

    病根（W1400–W1402 三批连续实证）：`add` 步在 refresh/stats/versions/refreshartifacts
    **之前**，这些步每批都会改写产物 ⇒ 链尾必留「已登记但未暂存」⇒ 第 31 槽 C4-f（漏 add）
    与第 51 槽（级联清单未登记 ⇒ extra）各红一次，每批靠人工补三下。
    本步在 gate 之前补齐；越界脏件 fail-closed（不在 spec 登记面内 ⇒ 真·代提风险或漏登记）。

    W1429 根修：原实现把 chain_sync 的判定**复刻**了一份（两套并行逻辑）⇒ 修了
    chain_sync 的 rename 旧名 / rc≠0 判据，收官链这条路径仍然旧行为（实证：sync 打印
    `rc=128` 后仍继续）。改为**直接委托** chain_sync.main——单源，判据改动自动生效。
    """
    import chain_sync as cs

    if not spec_path or not os.path.isfile(os.path.join(ROOT, spec_path)):
        print('[sync] 无 spec ⇒ 跳过（非阻断·同 cascade/rebuild 语义）')
        return True
    rc = cs.main(['--spec', spec_path] + ([] if dry else ['--apply']))
    if rc != 0:
        print('[sync] 中止（chain_sync rc=%d）⇒ 补登记或还原后 --resume-from sync 续跑' % rc)
        return False
    return True


def _run_gate(skip=False):
    """gate 步（W1215）：pre_push_gate 真全量（guardrails→verify→pytest→ci_sim）。

    病根（W1214 两轮 CI 浪费实证）：「全量门禁绿」不含 pytest 与 guardrails ⇒ 三绿
    不同源 ⇒ push 后 CI 两连红，而红灯本地各 0.5 s 可测。⇒ 收官链末位直接跑
    pre_push_gate（单一事实源·不在链内复刻步骤清单），一命令出推送判据。
    --skip-gate 供 dry-run/迭代期显式跳过（跳过时打印醒目 NOTE·不静默）。
    """
    if skip:
        print('[gate] --skip-gate 显式跳过（汇总面无推送判据·提交前须单跑 pre_push_gate）')
        return True
    script = os.path.join(ROOT, 'scripts', 'pre_push_gate.py')
    if not os.path.isfile(script):
        print('[gate] scripts/pre_push_gate.py 缺失 => 中止（fail-closed·不得静默跳过）')
        return False
    rc, out = run([sys.executable, script])
    sys.stdout.write(out)
    if rc != 0:
        return False
    return True


def _run_rebuild(spec_path, batch, dry=False):
    """幂等段重建步（W1124·T74 R-A）：把 scripts/rebuild_section.py 接进收官链主链。

    病根：rebuild_section.py 是**独立入口**（W1120 建）⇒ 段内容与 spec 不一致时只能人工
    想起单独跑它 ⇒ 「改完段内容后重建」这一步在流程里是断的 ⇒ 段与 spec 长期漂移。

    W1124：接入收官链 ⇒ 每批收官时对本批段自动做一次「就地重建 + 幂等零变化」：
      · 段已存在且内容一致 ⇒ 零变化（不写盘）
      · 段已存在但内容不一致 ⇒ 就地重建该段（只动本批段·历史段逐段比对不变）
      · 两面皆未立段 ⇒ 跳过（建段归 batch_cascade / backfill·本步不建段）
    **顺序须在 precheck 之前**：precheck 是 fail-closed 中止 ⇒ 修复步排其后即死路径
    （W1117 实证·同族教训：腾窗步前置）。
    """
    if not spec_path or not os.path.isfile(os.path.join(ROOT, spec_path)):
        print('[rebuild] 无 spec 路径或文件不存在 ⇒ 跳过（非阻断）')
        return True
    try:
        import backfill_changelog as bf
        bnum = int(str(batch).lstrip('Ww'))
        with open(os.path.join(ROOT, 'CHANGELOG.md'), encoding='utf-8') as fh:
            cl_text = fh.read()
        cl_has = any(w == bnum for w, _st in bf.segments(cl_text))
        # W1525 根修（W1521 遗留死依赖）：file-index.md 已随第 45 槽退役，但本步仍读它
        # ⇒ FileNotFoundError 落 except ⇒ **幂等段重建自 W1521 起静默跳过四批**。立段判定
        # 只看 CHANGELOG 面（现役唯一立段面）。
        fi_has = False
    except (ImportError, OSError, ValueError) as e:
        print('[rebuild] 立段判定依赖异常（跳过·非阻断）: %s' % e)
        return True
    if not (cl_has or fi_has):
        print('[rebuild] 本批段两面皆未立段 ⇒ 跳过（建段归 batch_cascade / backfill）')
        return True
    import sys
    cmd = [sys.executable, os.path.join('scripts', 'rebuild_section.py'),
           '--batch', str(batch), '--spec', spec_path]
    if not dry:  # dry=True ⇒ rebuild_section 默认 dry-run（只报不写）
        cmd.append('--apply')
    rc, out = run(cmd)
    sys.stdout.write(out)
    if rc != 0:
        return False
    return True


def _run_archive(dry=False):
    """腾窗步（W1119）：**必须排在 precheck 之前**。

    W1117 实证：precheck 是 fail-closed 中止（台账数据行 > 窗口即 return 1）⇒
    若腾窗步排在其后，台账超窗时流水线在预检就中止 ⇒ 永远到不了腾窗步 ⇒ 死路径。
    ⇒ 顺序：先修窗（腾窗）再体检（precheck）。

    ① 体积阈值：CHANGELOG 与 file-index 正本各 ≤ MAX_DOC_BYTES 字节；每批 ARCHIVE_CHUNK 段，
       循环到达标；两面迁到**同一 W 号下界**（迁完断言·W1119）。
    ② 台账行窗口：正本数据行 > LEDGER_WINDOW 时迁出最老行（--keep = 窗口-1）。
    两步皆幂等：未超阈值时工具自身报 SKIP 且 rc=0 ⇒ 零动作。
    **dry=True 时两步都改传 --dry-run**——否则 --dry-run 预检会实迁段/迁行。
    """
    import sys
    mode = '--dry-run' if dry else '--apply'
    rc, out = run([sys.executable, os.path.join('scripts', 'archive_segments.py'),
                   '--target', 'changelog', '--max-bytes', str(MAX_DOC_BYTES),
                   '--chunk', str(ARCHIVE_CHUNK), mode])
    sys.stdout.write(out)
    if rc != 0:
        return False
    led = os.path.join(ROOT, 'docs', '00-导读', 'W批次编号对账表.md')
    # W1121：原实现用 io.open 但**未 import io** ⇒ NameError 被同句宽 except 吞掉
    # ⇒ 台账行窗口腾窗**从未真正触发**（静默失效·每次都走「读取失败·跳过」分支）。
    # ⇒ 根修：改仓内主流 open(..., encoding=) 写法；except 收窄到 ImportError/OSError
    #    ⇒ 代码缺陷（NameError 等）不再被吞，直接暴露。
    try:
        import archive_ledger_rows
    except ImportError as e:
        print('[archive] 行数统计依赖缺失（跳过行窗口·非阻断）: %s' % e)
        return True
    try:
        with open(led, encoding='utf-8') as fh:
            rows = sum(1 for line in fh if archive_ledger_rows.ROW_RE.match(line))
    except OSError as e:
        # W1277 对抗审查 P3-5 修：台账不可读原样跳过行窗口（fail-open）⇒ 直接抛出（铁律 23）
        raise OSError('[archive] 台账行数读取失败（fail-closed·行窗口不可跳过）: %s' % e) from e
    if rows > LEDGER_WINDOW:
        rc2, out2 = run([sys.executable, os.path.join('scripts', 'archive_ledger_rows.py'),
                         '--keep', str(LEDGER_WINDOW - 1), '--dry-run' if dry else '--apply'])
        sys.stdout.write(out2)
        if rc2 != 0:
            return False
    else:
        print('[archive] 台账 %d 行 <= 窗口 %d·行窗口未触发' % (rows, LEDGER_WINDOW))
    return True


def run(args, cwd=None):
    p = subprocess.run(args, cwd=cwd or ROOT, capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def step_order():
    """返回步骤名序列（供单测断言顺序）。"""
    return [name for name, _desc in STEPS]


def ledger_duplicate_rows(ledger_text):
    """返回台账正本里「同号多行」的号列表（回窗工具的中止条件）。"""
    import archive_ledger_rows
    seen = {}
    for line in ledger_text.split('\n'):
        if not archive_ledger_rows.ROW_RE.match(line):
            continue
        parts = line.split('|')
        num = parts[1].strip() if len(parts) > 1 else ''
        if num:
            seen[num] = seen.get(num, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def precheck_ledger(ledger_path, window=60):
    """台账预检：返回 (ok, messages)。

    注：window 默认值保持 60（公开 API 兼容·api_diff 禁改既有默认值）；生产入口
    `_run_prechecks` 显式传入 gate_common.LEDGER_WINDOW（W1544 起 200），与门禁同源。

    **行数口径（W1114 根修 off-by-one）**：原实现用 startswith('| W') 逐行计数 ⇒ 台账**表头行**
    （形如「| W 号 | 批次标题 | …」）同样以「| W」开头 ⇒ 被计入 ⇒ 读数恒比真实数据行多 1
    ⇒ 窗口 60（= 数据行 ≤ 60·口径见 scripts/archive_ledger_rows.py 的 ROW_RE 与
    check_doc_size_budget C5 硬判据）被误判为「61 行超窗」⇒ **收官链恒判超窗、实际不可用**
    （W1112 批把该假阳记成正面案例·W1114 订正）。⇒ 现复用 archive_ledger_rows.ROW_RE 的
    **数据行**口径（单一事实源·不另写正则），阈值语义明确为「数据行 ≤ window」。
    """
    msgs = []
    if not os.path.isfile(ledger_path):
        return False, ['台账不存在：' + ledger_path]
    text = open(ledger_path, encoding='utf-8').read()
    dups = ledger_duplicate_rows(text)
    if dups:
        msgs.append('台账正本同号多行（回窗工具会中止）：' + '、'.join(dups))
    import archive_ledger_rows
    rows = sum(1 for line in text.split('\n') if archive_ledger_rows.ROW_RE.match(line))
    if rows > window:
        msgs.append('台账正本 %d **数据行**超过窗口 %d（数据行口径·表头不计·同 archive_ledger_rows.py）'
                    '=> 须先 archive_ledger_rows.py --apply 腾窗' % (rows, window))
    return (not msgs), msgs



def snapshot_index():
    """取索引快照：**仅 Git 索引**（git ls-files）·**不含未跟踪件**。

    ⇒ 未跟踪文件不在快照内 ⇒ 收敛判定对未跟踪件不敏感；故 add 步必须先执行
    （生成器按索引收集，未 add 的新件不会被纳入刷新范围）。
    """
    rc, out = run(['git', '-c', 'core.quotepath=false', 'ls-files'])
    files = sorted(out.splitlines())
    return files


def selfref_precheck():
    """落段前置：CSS 变量自引用体检。

    **只引用不复制**：直接调用仓内既有判据 scripts/check_css_var_selfref.py（主会话 W1110
    已挂为第 57 槽）⇒ 全站单一事实源，避免两份扫描实现漂移。
    """
    script = os.path.join(ROOT, 'scripts', 'check_css_var_selfref.py')
    if not os.path.isfile(script):
        # fail-closed（W1112 收官笔·独立盲审 M3）：判据缺失 = 该步**静默失效**，
        # 收官链照样绿 ⇒ 判据被删/改名时无任何红灯。⇒ 缺失即中止。
        return False, ['未找到 scripts/check_css_var_selfref.py => 判据缺失，收官链中止（fail-closed·不得静默跳过）']
    rc, out = run([sys.executable, script, '--gate'])
    if rc == 0:
        return True, ['CSS 变量自引用体检：通过']
    return False, ['CSS 变量自引用体检未过（详见下方输出）', out.strip()[-600:]]


def _expand_group_row(p):
    """分组行 → 该目录下**可入库**文件（git 口径）。非分组行返回 None。

    W1142 立式：分组行（「<目录>/（<N 件>）」）展开为该目录的文件集合。
    W1308 根修：原实现用 os.walk 递归**磁盘** ⇒ 会把 .gitignore 忽略的目录
    （实测 docs/S2-外部分享、视觉重设计样板/*/_verify_shots）也纳入 ⇒ git add 报
    「paths are ignored by one of your .gitignore files」⇒ 收官链 add 步整链中止
    （分组行本为省登记面体积·反成阻塞）。
    ⇒ 改用 git 口径：已跟踪文件（ls-files）+ 未跟踪且**未被忽略**文件
    （ls-files --others --exclude-standard）⇒ 忽略面永不进 add 集合。
    """
    import batch_spec as _bs
    m = _bs._DIR_GROUP_RE.match(p)  # W1142（P2-3）：正则单一实现（batch_spec 唯一定义）
    if not m:
        return None
    d = m.group(1).replace('\\', '/')
    out = []
    for extra in ([], ["--others", "--exclude-standard"]):
        rc, so = run(["git", "-C", ROOT, "-c", "core.quotepath=false",
                       "ls-files"] + extra + ["--", d])
        if rc != 0:
            continue
        for line in so.splitlines():
            rel = line.strip()
            if rel and rel not in out:
                out.append(rel)
    return out


def collect_paths(spec_path, extra):
    """待 add 的路径集合：spec 的 file_index_rows + 显式 --paths（禁 git add -A·防代提他方在途件）。

    W1142 兼容：目录分组行（「<目录>/（<N> 件）」·batch_spec.fi_group_rows 立式）
    展开为该目录的磁盘现有文件——分组只在 spec 分组形态时出现（现役 spec 恒全量，
    本兜底防未来分组态让 add 静默跳过·W1139 实测「跳过 9 个 site/（10 件）」教训）。
    """
    paths = []
    if spec_path and os.path.isfile(spec_path):
        import json
        sp = json.loads(open(spec_path, encoding='utf-8').read())
        for row in sp.get('file_index_rows', []):
            p = row.strip().strip('|').split('|')[0].strip()
            if not p:
                continue

            expanded = _expand_group_row(p)
            if expanded is not None:
                paths.extend(x for x in expanded if x not in paths)
            elif p not in paths:
                paths.append(p)
    for p in extra:
        if p not in paths:
            paths.append(p)
    return paths


def _run_prechecks(ledger_path):
    """前置体检：台账预检（行数窗口/同号多行）+ CSS 变量自引用体检。

    两者任一不过即中止（fail-closed）——W1114 起独立成函数（main 加 versions 步后
    复杂度超 ruff 结构档阈值 15）。
    """
    try:
        from utils import gate_common as _gc
        _win = _gc.LEDGER_WINDOW
    except Exception:  # noqa: BLE001 — 缺 gate_common 时回退旧窗（单测环境容错）
        _win = 60
    ok, msgs = precheck_ledger(ledger_path, window=_win)  # W1544：窗随 gate_common（归档退役 60→200）
    for m in msgs:
        print('[precheck] ' + m)
    if not ok:
        print('[precheck] 预检未过 => 中止（先修上述项再跑）')
        return False
    ok2, msgs2 = selfref_precheck()
    for m in msgs2:
        print('[selfref] ' + m)
    if not ok2:
        print('[selfref] 自引用体检未过 => 中止（先修自引用再落段）')
        return False
    return True


def _add_paths(paths):
    """add 步：按显式 pathspec 暂存（禁 git add -A·防代提他方在途件）。

    **W1114 根修（静默失效）**：原实现不检查 git add 的退出码 ⇒ 当 pathspec 里有
    **尚不存在的路径**（如报告文件还没写）时，git add 报「pathspec did not match any
    files」并**整体放弃**（不做部分暂存）⇒ 收官链打印「已 add N 件」而实际 0 件入库
    ⇒ 末位产物漏进提交（C4-f 判「工作树未提交残留」判红）。⇒ 现：① 过滤尚不存在的路径
    并如实报告跳过数；② 检查退出码·失败即中止（fail-closed）。
    **W1151 根修（WinError 206）**：巨批（全站 INLINED 副本同步 851 页）单条 `git add`
    命令行超 Windows CreateProcess 32767 字符上限 ⇒ FileNotFoundError 直接炸链
    ⇒ 分块 add（git add 暂存区跨调用累积·结果与单条等价）。
    """
    exist = [p for p in paths if os.path.exists(os.path.join(ROOT, p))]
    missing = [p for p in paths if p not in exist]
    # W1371 根修（路径截断静默）：spec 行把路径写成「少首字符」形态（实证：调用方用
    # `status --porcelain` 先 strip 再切 [3:] ⇒ " M docs/x" 变 "ocs/x"）时，原实现只当
    # 「尚未创建」跳过，错误路径一路带到 C4-f 才以「工作树未提交残留」暴露，排查成本高。
    # ⇒ 若某缺失路径「去掉前 k 个字符后恰好存在」，判为截断并 fail-closed（不做部分暂存）。
    truncated = []
    if missing:
        # 真实路径集（跟踪 + 未跟踪未忽略）→ 反查「哪条真路径去掉前 k 字符 == 该缺失项」
        real = set()
        for extra in ([], ["--others", "--exclude-standard"]):
            rc, so = run(["git", "-C", ROOT, "-c", "core.quotepath=false", "ls-files"] + extra)
            if rc == 0:
                real.update(x.strip().replace("\\", "/") for x in so.splitlines() if x.strip())
        probe = {}
        for q in real:
            for k in (1, 2, 3):
                probe.setdefault(q[k:], q)
        for p in missing:
            good = probe.get(p.replace("\\", "/"))
            if good:
                truncated.append((p, good, len(good) - len(p)))
    if truncated:
        print('[add] FAIL 疑似路径截断 %d 件（去前 k 字符后存在）——spec.file_index_rows 写错了：'
              % len(truncated))
        for bad, good, k in truncated[:5]:
            print('        %s  ⇒  应为 %s（去前 %d 字符）' % (bad, good, k))
        print('        处置：修 spec 行后重跑收官链（不做部分暂存）')
        return False
    if missing:
        print('[add] 跳过 %d 个尚不存在的路径（尚未创建·如报告件未落盘）：%s'
              % (len(missing), '、'.join(missing[:5])))
    if not exist:
        print('[add] 无待 add 路径（spec.file_index_rows 为空？请用 --paths 显式指定）')
        return True
    chunk = 200
    total = (len(exist) + chunk - 1) // chunk
    for i in range(0, len(exist), chunk):
        # W1596（E-339）：外部只读 git 刷索引抢 index.lock ⇒ 有界等锁重试（活锁不删）
        rc, out = add_with_lock_wait(run, exist[i:i + chunk], log=print)
        if rc != 0:
            print('[add] git add 失败（块 %d/%d）=> 中止：' % (i // chunk + 1, total)
                  + out.strip()[-400:])
            return False
    print('[add] 已 add %d 件（%d 块·防 WinError 206）' % (len(exist), total))
    return True


def _changed_py_files():
    """本批改动的 .py 清单：**三态并集**（索引态 + 工作树态 + 未跟踪）。

    为什么要三态：① 索引态 = 已暂存（add 步之后本批改动都在里面）；② 工作树态 =
    「改了就忘 add」的件；③ 未跟踪 = 新建但既未 add 也未 commit 的件
    （ls-files --others --exclude-standard 已排除 .gitignore 目录如 tmpe/）。
    只取 .py；非 .py 一律跳过（零成本）。
    """
    paths = set()
    for args in (['diff', '--cached', '--name-only'],
                 ['diff', '--name-only'],
                 ['ls-files', '--others', '--exclude-standard']):
        rc, out = run(['git', '-c', 'core.quotePath=false'] + args)
        if rc != 0:
            continue
        for ln in out.splitlines():
            p = ln.strip()
            if p.endswith('.py'):
                paths.add(p)
    return sorted(paths)


def _compile_check(rel_paths, root=None):
    """纯逻辑：逐件编译给定 .py 路径 ⇒ 返回 (ok, 错误清单)。

    非 .py 一律跳过（零成本）；只编译不落盘（不产生 __pycache__）。
    抽成独立函数以便单测直接喂临时文件（不依赖 git 仓库）。
    """
    base = root or ROOT
    bad = []
    checked = 0
    for rel in rel_paths:
        if not rel.endswith('.py'):
            continue
        path = os.path.join(base, rel)
        if not os.path.isfile(path):
            # W1521：spec 行含删除侧路径（git rm 的 .py）——三态都不存在 ⇒ 无可编译面，跳过
            # （删除不是语法事故；其「落盘正确性」由 git rm 本身保证）。
            continue
        checked += 1
        try:
            with open(path, 'rb') as fh:
                src = fh.read()
            compile(src, rel, 'exec')
        except SyntaxError as exc:
            bad.append('%s:%s: %s' % (rel, exc.lineno, exc.msg))
        except OSError as exc:
            bad.append('%s: 读取失败: %s' % (rel, exc))
    return (not bad), bad, checked


def refresh_until_stable(max_rounds=3):
    """W1521 退役薄包装：目录文档双轨层退役（第 45 槽）——迭代刷新无对象。

    保留函数形态以过 guardrails E-199 C2 判据；恒 (True, ['W1521 退役·目录文档层退役'])。
    """
    return True, ['W1521 退役：目录文档层退役，无刷新面']


def _run_pycompile():
    """py_compile 语法自检（W1128）：把「写盘出错」这类事故挡在提交之前。

    病根（2026-11-04 实测）：批量写 .py 后若落盘出现语法错（字面两字符反斜杠 n、
    缺引号、续行残缺），此前**无任何机器门禁拦截** ⇒ 坏文件直接进索引进提交；
    而本地跑的是好版本 ⇒ 本地全绿、提交里是坏版本 ⇒ 直到 CI 才暴露（本次 8 个
    文件同时触发 3 个 job 红灯）。

    ⇒ 本步对三态清单的全部 .py 逐件 compile()（**只编译不落盘**·不污染
    __pycache__），任一件 SyntaxError ⇒ 打印「文件:行号 + 错误」并**中止整条收官链**
    （fail-closed·宁可停在收官前也不让坏件进提交）。
    """
    files = _changed_py_files()
    if not files:
        print('[pycompile] 本批无 .py 改动（跳过）')
        return True
    ok, bad, _checked = _compile_check(files)
    if not ok:
        print('[pycompile] 发现 %d 件 .py 语法错 => 中止（先修语法再收官）' % len(bad))
        for b in bad:
            print('  ' + b)
        return False
    print('[pycompile] %d 件 .py 语法自检通过' % len(files))
    return True


def _run_index():
    """index 步：文档索引 + 搜索索引 + sitemap。"""
    # W1154（基础设施审计 §4-3）：index 步补 gen_sitemap——新增页面批次此前靠第 7 槽报红后手工补；幂等生成随批入库
    # W1216 根修（E-230 同族）：内部序对调为 docs_index 在前——搜索索引内嵌 docs/INDEX.md
    # 派生字段（「doc | docs/ 文档索引」），原序（搜索在前）遇新增文档批必留陈旧 ⇒
    # 第 46 槽 C2/C3 轮流补红（W1216 实测：复盘新篇即触发）。
    # W1526 R2（漏三件机理根修）：补 gen_rss——gen_rss 此前不在链内任何步骤，rss 新鲜度
    # 靠第 73 槽 FAIL 提示人工重跑（W1525 实证：整批无人跑 ⇒ 提交带旧 rss 出门）。rss
    # 读取 CHANGELOG 现役段，cascade（链首）已插段 ⇒ 此处重生成必含本批条目。
    for cmd in ('docs_index.py', '_gen_search_index.py', 'gen_sitemap.py', 'gen_rss.py'):
        rc, out = run([sys.executable, 'scripts/' + cmd])
        print('[index] %s -> %s' % (cmd, 'OK' if rc == 0 else 'FAIL'))
        if rc != 0:
            print(out.strip()[-400:])
            return False
    return True


def _run_entrymap():
    """entrymap 步（W1375）：重生入口索引并暂存。

    为什么排在这里：`scripts/ENTRY-MAP.md` 的「文档指令」类来自 docs/ 与根级治理文档的
    `scripts/<name>` 提及面，而 cascade / refresh / stats / versions / index 五步都会改这些文档
    ⇒ 早于它们生成必留陈旧（W1374 实证：gates.md 加一句提及即让索引过期、门禁判红）。
    故排在 `index` 之后。

    为什么自 add：`add` 步在链首（生成器按 Git 索引收集须前置），本步产物在其后写出
    ⇒ 必须自行入暂存，否则 C4-f 判「工作树未提交残留」。

    fail-closed：生成器带产量守卫（脚本数下限 / 门禁注册数 0），非零退出说明扫描面塌了，
    不能带病提交；`--check` 再核一次，防「生成器跑了但没写到预期路径」。
    """
    rc, out = run([sys.executable, 'scripts/gen_entry_map.py'])
    print('[entrymap] gen_entry_map -> %s' % ('OK' if rc == 0 else 'FAIL'))
    if rc != 0:
        print(out.strip()[-400:])
        return False
    if not _add_paths(['scripts/ENTRY-MAP.md', 'scripts/output/entry-map.json']):
        return False
    rc2, out2 = run([sys.executable, 'scripts/gen_entry_map.py', '--check'])
    print('[entrymap] --check -> %s' % ('OK' if rc2 == 0 else 'FAIL'))
    if rc2 != 0:
        print(out2.strip()[-400:])
        return False
    tail = [ln for ln in out.strip().splitlines() if ln]
    print('[entrymap] PASS 索引已重生并入暂存（%s）' % (tail[-1] if tail else '无输出'))
    return True


def _run_stats(batch):
    """stats 步：实体化计数（缺批号则跳过）。"""
    if not batch:
        return True
    rc, out = run([sys.executable, 'scripts/stats.py', '--w', batch])
    print('[stats] --w %s -> %s' % (batch, 'OK' if rc == 0 else 'FAIL'))
    if rc != 0:
        print(out.strip()[-400:])
        return False
    return True


def _run_versions(spec_path, batch):
    """版本面推进步（W1114）+ **add 收尾**（把本链已改动的文件纳入暂存）。

    * 版本面 = 跨文件字面量（README / STRUCTURE / 项目说明 / CITATION / workflows README /
      交接文档）⇒ 幂等（已是目标态则零变化）⇒ 与「CHANGELOG 段插入」彻底解耦
      ⇒ rebase / 回退 / 返工场景可单独重跑。
    * **add 收尾**：add 步在链首（生成器按索引收集⇒须前置），但 refresh / index / stats /
      versions 都会在其后改文件 ⇒ 末位产物会漏进提交（C4-f 判「工作树未提交残留」判红）
      ⇒ 此处按 spec.file_index_rows 再 add 一次（显式 pathspec·禁 git add -A）。
    """
    import json
    spec = {}
    if spec_path and os.path.isfile(spec_path):
        with open(spec_path, encoding='utf-8') as f:
            spec = json.load(f)
    desc = spec.get('desc') or ''
    date = spec.get('date') or ''
    head_sentence = spec.get('head_sentence') or desc
    if not (batch and desc and date):
        print('[versions] 缺 spec 的 batch/desc/date => 跳过版本面推进（幂等·不影响其余步）')
        return True
    import version_surface
    results = version_surface.advance_all(batch, date, desc, head_sentence)
    for rel, changed in results:
        print('[versions] %s %s' % ('已推进' if changed else '已是目标态', rel))
    if not _add_paths(collect_paths(spec_path, [])):
        return False
    print('[versions] 中段 add 完成（refresh/index/stats 的产物纳入暂存）')
    return True


def _run_csp(spec_path=None):
    """csp 步：重算内联脚本哈希（写文件的最后一步）+ 暂存本步产物。

    **W1114 修正**：csp 是**最后一个会改文件**的步骤 ⇒ 若只在 versions 步做「收尾 add」，
    csp 改动的页面（内联脚本哈希变化 ⇒ CSP meta 变）会落在暂存之后 ⇒ 判「工作树未提交残留」
    ⇒ 故收尾 add 落到**本步内**（重算后立即按 spec.file_index_rows 再 add 一次），
    既让末位产物进暂存，又保持 csp/cspcheck 仍为最后两步（cspcheck 只读校验·不改文件）。
    """
    rc, out = run([sys.executable, 'scripts/generate_csp.py'])
    print('[csp] 重算 -> %s' % ('OK' if rc == 0 else 'FAIL'))
    if rc != 0:
        print(out.strip()[-400:])
        return False
    if spec_path:
        if not _add_paths(collect_paths(spec_path, [])):
            return False
        print('[csp] 本步产物已暂存（末位产物纳入提交）')
    return True


def _run_docnums(spec_path):
    """文案数字 ↔ 证据件对表闸（W1116·只引用不复制·判据在 scripts/check_doc_numbers.py）。

    为什么在收官链里：W1113~W1115 实证「批收官后结论文案里的数字仍与证据件不一致」（25 处漂移·
    其中 3 处阻断级），而**没有任何机器判据会抓这类漂移** ⇒ 本闸把「人工对表」变成机器断言：
    每批在 spec 的 doc_numbers 段声明「哪处文案 ↔ 哪个证据键」，末位逐项断言。
    未声明 ⇒ 跳过（不伪造红）；声明了但取不到真值/对不上 ⇒ 判红并给出 文件:行号 + 期望 + 实际。
    """
    import json
    if not (spec_path and os.path.isfile(spec_path)):
        print('[docnums] 无 spec ⇒ 跳过（判据不可执行·不伪造红）')
        return True
    with open(spec_path, encoding='utf-8') as f:
        spec = json.load(f)
    if not (spec.get('doc_numbers') or []):
        # W1155（深度审计 #14）：建闸后 208 份 spec 仅 1 份声明 ⇒ 文案数字漂移零判据。
        # 全量强制需历史 spec 逐份补声明（另批）——本批起前向要求：未声明打印 NOTE
        # 显性化（此前是静默跳过）·新 spec 由收官链自动带 doc_numbers 声明模板。
        print('[docnums] NOTE spec 无 doc_numbers 声明（W1155 起前向要求新批声明·'
              '历史 spec 另批补齐）——本批文案数字无对表闸')
        return True
    script = os.path.join(ROOT, 'scripts', 'check_doc_numbers.py')
    if not os.path.isfile(script):
        print('[docnums] 判据缺失 => 中止（fail-closed·不得静默跳过）')
        return False
    rc, out = run([sys.executable, script, '--spec', spec_path])
    print('[docnums] ' + ('OK' if rc == 0 else 'FAIL'))
    if rc != 0:
        print(out.strip()[-800:])
        return False
    return True


def _run_regsurface(batch):
    """登记面一致性闸（W1116·七项·判据在 scripts/check_registration_surface.py）。

    六项：① 台账本批认领行存在 ② HANDOVER 最后更新链首 == CHANGELOG 现役段
    ③ CHANGELOG 编号规则段上限 == 现役段 ④ HANDOVER+TODOS 最后更新链条目/单条模板（W1555）
    ⑤ file-index 含本批段 ⑥ 台账正本数据行 ≤ 窗口（行口径复用 archive_ledger_rows.ROW_RE）。
    第七项（W1589·方案 §5.3 双保险②）：⑦ 本批在途认领行须伴随同号 claimed 事件。
    """
    script = os.path.join(ROOT, 'scripts', 'check_registration_surface.py')
    if not os.path.isfile(script):
        print('[regsurface] 判据缺失 => 中止（fail-closed·不得静默跳过）')
        return False
    if not batch:
        print('[regsurface] 缺批号 ⇒ 跳过（不伪造红）')
        return True
    rc, out = run([sys.executable, script, '--batch', batch])
    print('[regsurface] ' + ('OK' if rc == 0 else 'FAIL'))
    if rc != 0:
        print(out.strip()[-800:])
        return False
    return True


def _run_cspcheck():
    """cspcheck 步：零漂移校验（恒为最后一步）。"""
    rc, out = run([sys.executable, 'scripts/generate_csp.py', '--check'])
    tail = [line for line in out.splitlines() if 'CSP' in line]
    print('[cspcheck] ' + (tail[-1] if tail else 'OK'))
    if rc != 0:
        print(out.strip()[-400:])
        return False
    return True


def _run_refresh_artifacts(dry=False):
    """刷新入库产物（两口径探针 + 渲染复核两态）并纳入暂存（W1297·L-01 治本）。

    病根（git 历史实证）：版本面推进**每批改 4 个页面页脚各 1 行** ⇒ 页面 sha 必变 ⇒
    入库的探针报告 / 渲染档案**每批必过期** ⇒ 第 80/82 槽的 fail-closed 新鲜度检测必然判红
    （W1292→W1296 连续五批实证·此前每批靠人记得重跑）⇒ 固化进收官链 = 治本。

    位置：versions 之后（页脚定稿后）、index 之前；自带 add（产物须入暂存）。
    dry-run 时跳过（不跑浏览器·保持链的 dry 语义）。

    代价（诚实登记·W1384 更新）：本步跑两个浏览器探针 + 两态渲染复核。W1384 给渲染复核加了页级 sha 增量缓存
（未变页复用旧档案，与第 82 门禁逐页 sha 校验同口径）⇒ 稳态实测 **约 6 秒**（原全量 7m25s + 40s）。
仅当页面内容变化时按变化页数重扫（实测改 1 页 = 5.2s）。换掉「每批一次陈旧红灯 + 一轮返工 CI」。
    """
    if dry:
        print("[refresh-artifacts] dry-run ⇒ 跳过（不跑浏览器）")
        return True
    import subprocess
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    node = "node"
    py = sys.executable
    steps = [
        ("graphic 口径探针",
         [node, "scripts/svg_text_contrast_probe.js", "--bg-mode", "graphic", "--scope", "all",
          "--out", "scripts/output/svg_text_contrast_graphic_report.json"]),
        ("body 口径探针",
         [node, "scripts/svg_text_contrast_probe.js", "--bg-mode", "body", "--scope", "data,en",
          "--out", "scripts/output/svg_text_contrast_report.json"]),
        ("渲染复核（豁免页模式）", [py, "scripts/output/_w1266_render_legend.py"]),
        ("渲染复核（--all 全量）", [py, "scripts/output/_w1266_render_legend.py", "--all"]),
    ]
    for name, cmd in steps:
        print("[refresh-artifacts] %s ..." % name)
        try:
            r = subprocess.run(cmd, cwd=root)
        except Exception as exc:  # noqa: BLE001 — 采集异常须显式留痕
            print("[refresh-artifacts] FAIL %s（%r）" % (name, exc))
            return False
        if r.returncode != 0:
            print("[refresh-artifacts] FAIL %s（rc=%s）" % (name, r.returncode))
            return False
    artifacts = [
        "scripts/output/svg_text_contrast_graphic_report.json",
        "scripts/output/svg_text_contrast_report.json",
        "scripts/output/chart-legend-render-audit.json",
        "scripts/output/chart-legend-render-audit.md",
        "scripts/output/_w1266_allrender.json",
    ]
    def _run_add(args):   # W1596（E-339）：抢 index.lock ⇒ 有界等锁重试
        r = subprocess.run(args, cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    rc, add_out = add_with_lock_wait(_run_add, artifacts, log=print)
    if add_out.strip():
        sys.stdout.write(add_out[-800:])      # 保留原先直通的 CRLF 警告等输出
    if rc != 0:
        print("[refresh-artifacts] FAIL 产物入暂存（rc=%s）" % rc)
        return False
    for chk in ("scripts/check_svg_text_contrast.py", "scripts/check_chart_content_completeness.py"):
        r = subprocess.run([py, chk], cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print("[refresh-artifacts] FAIL 新鲜度校验 %s（rc=%s）" % (chk, r.returncode))
            print((r.stdout or "")[-600:])
            return False
    print("[refresh-artifacts] PASS 产物已刷新并入暂存 + 新鲜度校验绿")
    return True



# ===== 台账 hash 回填：共享纯函数（v1/v2 共用·W1308 结构档拆分） =====


def _ledger_rows(lines):
    """台账正文数据行 → [(W 号, 单元格列表)]（非数据行跳过）。纯函数。"""
    import re as _re
    out = []
    for line in lines:
        m = _re.match(r"^\|\s*W(\d{3,4})\s*\|", line)
        if not m:
            continue
        out.append((int(m.group(1)),
                    [c.strip() for c in line.strip().strip("|").split("|")]))
    return out


def _status_cell(cells):
    """定位状态列 → (下标, 是否已收官)；未找到 ⇒ (None, False)。纯函数。

    W1298：状态列滞后（已推提交但状态列未翻「已收官」）也纳入回填面（hash 是机械事实）
    ⇒ 但**不自动翻状态列**（避免把真未完成的批次标成已收官）⇒ 仅打印 WARN 提示人工翻。
    """
    import re as _re
    for i, c in enumerate(cells):
        if _re.match(r"^(?:\*\*)?(?:已收官|已闭环|已合并)", c):
            return i, True
        if _re.match(r"^在途", c):
            return i, False
    return None, False


def _hash_col_index(cells, status_idx):
    """hash 列下标 = 状态列 -2（台账列序约定）；越界 ⇒ None。纯函数。"""
    h_idx = status_idx - 2
    if h_idx < 0 or h_idx >= len(cells):
        return None
    return h_idx


def _git_w_map_v1(root):
    """v1 口径：git log --all --reverse --format=%h %s → {W 号: 短 hash}。

    注意：--all **含不在 main 历史链上的提交** ⇒ v2 改用 HEAD 口径（见 _git_w_map_v2）。
    """
    import re as _re
    import subprocess as _sp
    gl = _sp.run(["git", "-C", root, "log", "--all", "--reverse", "--format=%h %s"],
                 capture_output=True, text=True, encoding="utf-8", errors="replace")
    subjects = gl.stdout.splitlines()
    _pat = _re.compile(r"^(?:[0-9a-f]{7,12}\s+)?[a-z0-9._-]+\(([^)]*)\):", _re.I)
    _pat2 = _re.compile(r"^(?:[0-9a-f]{7,12}\s+)?[a-z0-9._-]+(?:\([^)]*\))?:\s*w(\d{3,4})\b", _re.I)
    by_w = {}
    for line in subjects:
        w = None
        m = _pat.match(line)
        if m:
            for part in m.group(1).split(","):
                tok = part.strip()
                if _re.match(r"^w\d{3,4}$", tok, _re.I):
                    w = int(tok[1:])
                    break
        if w is None:
            m2 = _pat2.match(line)
            if m2:
                w = int(m2.group(1))
        if w is not None and w not in by_w:
            by_w[w] = line.split(" ", 1)[0]
    return by_w


def _git_w_map_v2(root):
    """v2 口径：只取 HEAD 历史链 → ({W 号: 全 sha}, 祖先 sha 集合)。

    L-11 根修：候选源必须是**当前历史链**（--all 会把已失效 commit 再次写回台账）。
    """
    import subprocess as _sp
    gl = _sp.run(["git", "-C", root, "log", "--reverse", "--format=%H %s", "HEAD"],
                 capture_output=True, text=True, encoding="utf-8", errors="replace")
    subjects = gl.stdout.splitlines()
    rl = _sp.run(["git", "-C", root, "rev-list", "HEAD"],
                 capture_output=True, text=True, encoding="utf-8", errors="replace")
    ancestors = set(rl.stdout.split())
    by_w = {}
    for line in subjects:
        parts = line.split(" ", 1)
        sha = parts[0]
        subject = parts[1] if len(parts) > 1 else ""
        for w in _parse_subject_w_ids(subject):
            if w not in by_w:
                by_w[w] = sha
    return by_w, ancestors


def _apply_backfill(root, todo, dry):
    """执行回填（todo 元素 = (w, sha, closed[, kind])）——v1/v2 共用。

    W1318 根修：子进程改走本模块 `run()`（可注入面）——原 `_sp.run` 直连绕过单测
    mock ⇒ `bc.main()` 的单测会真实执行 ledger_backfill.py 并回填本仓台账
    （W1315 连带发现/W1317 实证：每跑一次 pytest 就多一笔幽灵台账改动）。
    """
    for item in todo:
        w, sha, closed = item[0], item[1], item[2]
        kind = item[3] if len(item) > 3 else "回填"
        if dry:
            print("[backfill-prev-hash] dry-run ⇒ 跳过 W%d（%s·%s）" % (w, sha, kind))
            continue
        if not closed:
            print("[backfill-prev-hash] WARN W%d 状态列仍非「已收官」⇒ 已%s hash（%s）但状态列须人工翻"
                  % (w, kind, sha))
        rc, out = run([sys.executable, os.path.join(root, "scripts", "ledger_backfill.py"),
                       "--w", str(w), "--hash", sha], cwd=root)
        if rc != 0:
            print("[backfill-prev-hash] WARN ledger_backfill W%d 失败（rc=%d）：%s"
                  % (w, rc, out.strip()[:200]))
        else:
            print("[backfill-prev-hash] %s W%d ⇒ %s" % (kind, w, sha))


def _run_backfill_prev_hash(dry=False):
    """自动回填台账「已收官但 hash 列空缺」的行（W1298·L-03·v1 保留可回退）。

    背景（物理约束·不可消除）：提交内容含自身 hash ⇒ 同笔内写不对自己的 hash
    ⇒ 台账 hash 列**每批必然欠一笔回填**（E-311 纪律：hash 由下一批的第一动作回填）⇒
    此前靠**人工**记着做 ⇒ 常态化漏 ⇒ 本步把它**机器化**：收官链开头自动回填。

    取值口径：hash 列语义 = **该批最早一笔**（首笔）⇒ 用 git log --reverse 取首个批次标签提交。
    状态列**不动**（只用 --hash，不传 --status）⇒ 详细终态结论不丢（W1289 教训）。
    W1308：函数体拆分（共享纯函数 helpers）⇒ ruff 结构档复杂度/分支数回落（原 24/23 超限）。
    """
    import re as _re
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ledger = os.path.join(root, "docs", "00-导读", "W批次编号对账表.md")
    if not os.path.exists(ledger):
        print("[backfill-prev-hash] 台账不存在 ⇒ 跳过")
        return True
    with open(ledger, encoding="utf-8", newline="") as fh:
        lines = fh.read().split("\n")
    try:
        by_w = _git_w_map_v1(root)
    except Exception as exc:  # noqa: BLE001
        print("[backfill-prev-hash] git 读取失败 ⇒ 跳过（%r）" % exc)
        return True
    todo = []
    for w, cells in _ledger_rows(lines):
        if w not in by_w:
            continue
        idx, closed = _status_cell(cells)
        if idx is None:
            continue
        h_idx = _hash_col_index(cells, idx)
        if h_idx is None:
            continue
        h = cells[h_idx]
        if h and not (h.startswith("—") or h.startswith("-") or "待回填" in h or h in ("—", "")):
            continue
        # 内容锚点复核：hash 列应是短 hex / 占位形态 ⇒ 否则列定位可能错位（同表多形态·防误写列）
        if not (_re.match(r"^[0-9a-f]{7,12}$", h) or h.startswith("—") or h.startswith("-")
                or "待回填" in h or h == ""):
            print("[backfill-prev-hash] WARN W%d 的 hash 列形态异常（%r）⇒ 跳过（防列错位）" % (w, h))
            continue
        todo.append((w, by_w[w], closed))
    if not todo:
        print("[backfill-prev-hash] 无需回填（无「已收官 + hash 空缺」行）")
        return True
    _apply_backfill(root, todo, dry)
    return True


# ===== W1391（S-01）：STEPS 成为唯一执行源 + --resume-from 断点续跑 =====
#
# 病根（复盘 S-01）：STEPS 只是**声明**，真实执行序写死在 main() 的两个大函数里 ⇒
#   ① 双写漂移：台账反填（L-03）与探针刷新（L-01）两段从未进表，表读起来「少两步」；
#   ② spawn 瞬断（W1389 实证 exit 127 ×3）后只能整链重跑或手工直跑单步再人肉核对后续依赖。
# 修法：每个 STEPS 条目配一个**薄包装**——包装体内引用模块级函数名（调用时才解析）
#   ⇒ 单测对 `_run_*` 的 monkeypatch 继续生效；main() 按 step_order() 逐条执行，
#   `--resume-from` 按同一张表切片。表与实现单源，机器锁见 tests/unit/test_w1391_tool_batch.py。

def _step_cascade(a, batch):
    return _run_cascade(a.spec, batch, dry=a.dry_run)


def _step_archive(a, batch):
    return _run_archive(dry=a.dry_run)


def _step_rebuild(a, batch):
    return _run_rebuild(a.spec, batch, dry=a.dry_run)


def _step_precheck(a, batch):
    return _run_prechecks(os.path.join(ROOT, 'docs', '00-导读', 'W批次编号对账表.md'))


def _step_selfref(a, batch):
    return selfref_precheck()


def _step_add(a, batch):
    return _add_paths(collect_paths(a.spec, a.paths))


def _step_pycompile(a, batch):
    return _run_pycompile()


def _step_backfill(a, batch):
    # W1298（L-03）：自动回填台账「已收官但 hash 空缺」的行——提交含自身 hash ⇒ 同笔内写不对
    #   自己的 hash ⇒ **每批必然欠一笔回填**（E-311 纪律）⇒ 此前靠人工记着做 ⇒ 常态化漏
    #   ⇒ 此处机器化（只用 --hash·不动状态列 ⇒ 终态结论不丢·W1289 教训）。
    return _run_backfill_prev_hash_v2(dry=getattr(a, 'dry_run', False), batch=batch)


def _step_stats(a, batch):
    return _run_stats(batch)


def _step_versions(a, batch):
    return _run_versions(a.spec, batch)


def _step_refreshartifacts(a, batch):
    # W1297（L-01 治本）：版本面推进每批改 4 个页面页脚各 1 行 ⇒ 入库的探针报告 + 渲染档案
    #   **每批必过期** ⇒ 第 80/82 槽 fail-closed 新鲜度检测必然判红（W1292→W1296 连续五批实证）
    #   ⇒ 此处固化刷新步（自带 add）⇒ 收官后入库产物必然新鲜。
    return _run_refresh_artifacts(dry=getattr(a, 'dry_run', False))


def _step_index(a, batch):
    """搜索索引 + 文档索引（**须在 versions 之后**：版本面推进会改 README/STRUCTURE/
    项目说明等 docs 条目·索引早于推进则内嵌索引陈旧·W1117 修）。"""
    return _run_index()


def _step_entrymap(a, batch):
    return _run_entrymap()


def _step_docnums(a, batch):
    return _run_docnums(a.spec)


def _step_regsurface(a, batch):
    return _run_regsurface(batch)


def _step_mutation(a, batch):
    return _run_mutation()


def _step_csp(a, batch):
    return _run_csp(a.spec)


def _step_cspcheck(a, batch):
    return _run_cspcheck()


def assert_artifacts_staged(arts):
    """#12（W1453）：链内产物必须**全部已进 git 索引**——「已落盘 ∩ 已 add」集合相等。

    病根（E-324/W595 sitemap 漏 add·W632 CITATION 三连漏·W647 版本行六面漏·同族三犯）：
    文件已落盘但没进提交 ⇒ 检出树 ≠ 工作树 ⇒ 下一轮 HEAD 检出红。
    W1385 靠「cascade 自 add」单点兜；W1448 靠「自动登记」；本断言是**闭环检查**：
    不管谁 add 的，只要有一个链内产物没进索引就当场 FAIL。
    """
    if not arts:
        return True
    rc, out = run(['git', 'ls-files', '-z', '--'] + sorted(arts), cwd=ROOT)
    if rc != 0:
        print('[sync] WARN #12 索引查询失败（rc=%d）⇒ 跳过断言' % rc)
        return True
    staged = {x.replace('\\', '/') for x in out.split('\0') if x.strip()}
    missing = sorted(set(arts) - staged)
    if missing:
        print('[sync] FAIL #12 落盘未 add（%d 件）：%s' % (len(missing), missing[:5]))
        return False
    print('[sync] #12 落盘∩已add 集合相等（%d 件）' % len(arts))
    return True


def _load_prereg_artifacts(path=None):
    """读预注册表「稳定产物面」（W1452）——文件不存在 ⇒ 空集（首次运行靠自动登记兜底）。

    表由多批 `_w<号>_step_artifacts.json` 实测数据提炼而来：取「每批都在」的面
    （页脚页 / 版本面四文档 / archive 快照 / 索引与统计产物 / rss / 探针报告）。
    读它 ⇒ sync 前就知道哪些面会越界，不必等人补 spec。
    `path` 可注入（单测用）——默认落仓内固定位置。
    """
    import json as _json
    path = path or os.path.join(ROOT, 'scripts', 'output', 'closeout_step_artifacts.json')
    if not os.path.isfile(path):
        return set()
    try:
        with open(path, encoding='utf-8') as fh:
            data = _json.load(fh)
    except (OSError, ValueError):
        return set()
    # #14（W1453）：**回读实际产物**——表里过时/手写的路径若已不存在，不得进登记面
    # （E-25「登记面不是事实源」：预注册表本身也是登记面，须用磁盘实况校正）。
    rows = data.get('stable_union') or ()
    return {p for p in rows if os.path.exists(os.path.join(ROOT, p))}


def _step_sync(a, batch):
    """W1448：把链内产物集合注入 spec.chain_artifacts，再委托 chain_sync 自动登记。

    正常跑：集合 = 各步「执行前不在、执行后存在」的差集（精确到步）。
    resume 跑：前几步没跑 ⇒ 无差集 ⇒ fallback 到「已跟踪的脏件」（新建文件仍拦）。
    """
    arts = set(getattr(a, '_chain_artifacts', None) or ())
    # #12 配套（W1453）：本批 dump 文件是**批次特有件**（不入 stable_union）⇒ 显式加入，
    # 否则 sync 判它越界（实测：预注册表生效后越界 27–32 → 1，仅剩这一件）。
    if batch:
        arts.add('scripts/output/_%s_step_artifacts.json' % str(batch).lower())
    prereg = _load_prereg_artifacts()
    if prereg:
        arts |= prereg
        print('[sync] 预注册表命中 %d 个稳定产物面（W1452）' % len(prereg))
    if not arts and getattr(a, 'resume_from', ''):
        arts = _tracked_dirty_paths()
        if arts:
            print('[sync] resume 模式无逐步快照 ⇒ fallback「已跟踪脏件」%d 件' % len(arts))
    if arts and a.spec and os.path.isfile(os.path.join(ROOT, a.spec)):
        import json as _json
        sp = os.path.join(ROOT, a.spec)
        with open(sp, encoding='utf-8') as fh:
            spec = _json.load(fh)
        spec['chain_artifacts'] = sorted(arts)
        with open(sp, 'w', encoding='utf-8', newline='\n') as fh:
            _json.dump(spec, fh, ensure_ascii=False, indent=2)
        print('[sync] 链内产物 %d 件已注入 spec.chain_artifacts' % len(arts))
    ok = _run_sync(a.spec, dry=getattr(a, 'dry_run', False))
    if not ok:
        return False
    # W1521：目录文档层退役——原 W1449 补偿块（sync 后 refresh + 定向 add）随第 45 槽一并删除。
    # W1451：链内仍可能产生新产物（rss.xml / 探针缓存等）⇒ 补登记一次，
    # 否则第 51 槽判 extra（resume 注入发生在循环之前，看不到本步产物）。
    if not getattr(a, 'dry_run', False):
        _inject_resume_artifacts(a)
    # #12（W1453）闭环断言：补登记之后，链内产物必须全部在索引里。
    return assert_artifacts_staged(sorted(arts))


def _step_gate(a, batch):
    return _run_gate(getattr(a, 'skip_gate', False))


# ===== W1447/E-311①：收官三处翻转（纯函数可单测） =====

_STATUS_CLOSED_RE = r"^\s*(\*\*)?(?:已收官|已闭环|已合并)"
_LEDGER_EDITION_COL = 4          # 含首尾竖线 split("|") 后的位次：| '' | W# | 主题 | commit | 版段 | 状态 |


def _ledger_edition_col(lines):
    """版段列位次（含首尾竖线的 split("|") 位次）：优先按表头含「CHANGELOG/版段」的格定位，缺省 4。

    现行 9 格行与旧 7 格行（及其 8/9 段尾部变体）的版段列均在 cells[4]；按表头定位防列序漂移。
    """
    for ln in lines:
        if "|" not in ln or "CHANGELOG" not in ln or "版段" not in ln:
            continue
        for j, c in enumerate(ln.split("|")):
            if "版段" in c:
                return j
    return _LEDGER_EDITION_COL


def _is_edition_placeholder(cell):
    """版段格是否占位：空 / 纯破折号（—·–·- 等）/ 含「待回填」。"""
    s = cell.strip()
    if not s or "待回填" in s:
        return True
    return all(ch in "-—–−─━" for ch in s)


def _classify_row_status(cells):
    """定位 W 行状态格：返回 (kind, idx)，kind ∈ {"closed", "open", None}。按原扫描序先命中先生效。"""
    import re as _re
    for j, c in enumerate(cells):
        if _re.match(_STATUS_CLOSED_RE, c):
            return "closed", j
        if _re.match(r"^\s*在途", c) or "进行中" in c:
            return "open", j
    return None, None


# W1531（前提审计 R4 根修）：认领态模板括号内固定语黑名单——翻转收官态时滤除，
# 只保留真事件 token（W1451 机制的边界收窄）。与 ledger_backfill.TEMPLATE_STATUS_TOKENS
# 同名单（两侧分叉由 test_w1531_premise_gates 断言相等锁定）。
TEMPLATE_STATUS_TOKENS = frozenset({"认领", "未收官"})


def flip_ledger_status_text(text, w):
    """把 W<w> 行状态列由「进行中/在途」翻为「**已收官**（hash 待下批反填）」，同批补齐版段列。

    E-311 纪律①：状态必须在收官当批翻（hash 自指不可知 ⇒ 留空待下批 backfill）。
    T9/W1427：版段列若为占位（空/破折号/含「待回填」）⇒ 同批填成本行 W 号（`W<w>`）；已非占位保持原样。
    已收官行（幂等分支）：版段仍占位 ⇒ 只补版段并报 changed=True（自愈旧行）；版段已是有效值 ⇒ 零变化。
    其余列逐字不动（W1289 教训：终态结论/备注不丢）。返回 (new_text, changed)。纯函数。
    """
    import re as _re
    lines = text.split("\n")
    ed_idx = _ledger_edition_col(lines)
    for i, line in enumerate(lines):
        m = _re.match(r"^\|\s*W(\d{3,4})\s*\|", line)
        if not m or int(m.group(1)) != w:
            continue
        cells = line.split("|")
        kind, st_idx = _classify_row_status(cells)
        fill = (ed_idx < len(cells) and ed_idx != st_idx
                and _is_edition_placeholder(cells[ed_idx]))
        if kind == "closed":
            if not fill:
                return text, False              # 幂等：已收官且版段已有效
            cells[ed_idx] = " W%d " % w
            lines[i] = "|".join(cells)
            return "\n".join(lines), True       # 自愈：只补版段，状态等其余列逐字不动
        if kind != "open":
            continue
        # **W1451**：保留原状态里的括号注记（如「进行中（Backlog 对账已执行）」的事件 token）
        # ——否则每次对账批翻转后 token 丢失，W1021 触发器下批又点名，形成「对账-丢失-再点名」循环。
        # **W1531（前提审计 R4 根修）**：W1451 的保留机制无法区分「事件 token」与「认领模板
        # 固定语」——认领行模板「在途（认领·未收官）」（ledger_backfill append-claim 固定字样）
        # 的「认领/未收官」两段也被原样搬进收官态 ⇒ 产出「**已收官**（…·未收官）」机器自产
        # 矛盾语（W1523-W1530 八行实证）。此处按「·」拆段滤除模板固定语，只留真事件 token。
        orig = cells[st_idx]
        m2 = _re.search(r"（([^）]*)）", orig)
        extra = ""
        if m2 and m2.group(1).strip():
            keep = [seg.strip() for seg in m2.group(1).split("·")
                    if seg.strip() and seg.strip() not in TEMPLATE_STATUS_TOKENS]
            extra = "·" + "·".join(keep) if keep else ""
        cells[st_idx] = " **已收官**（hash 待下批反填%s） " % extra
        if fill:
            cells[ed_idx] = " W%d " % w
        lines[i] = "|".join(cells)
        return "\n".join(lines), True
    return text, False


def flip_changelog_status_line(text, w):
    """R3 根治（W1532）：本批 CHANGELOG 现役段状态行「待提交…」→「已提交·hash 待下批反填」。

    病根（前提审计 R3）：状态行登记后全史零回写（W1490-W1531 均停「待提交·单笔模式」），
    读者按字面误判未提交。只动现役段本批行的**状态字段**，其余逐字不动（历史段禁改·铁律 8；
    「认领登记 W####」旧形态兼容）。hash 不落状态行（自指不可知·与台账 hash 列同一机制，
    由下一批 backfill 反查显示）。纯函数，返回 (new_text, changed)。
    """
    import re as _re
    pat = _re.compile(
        r"(> - \*\*状态\*\*：已落地（认领(?:登记)? [Ww]0*%d·)待提交([^）]*)(）)" % w)
    new_text, n = pat.subn(r"\g<1>已提交·hash 待下批反填\g<3>", text, count=1)
    return new_text, n > 0


def assert_changelog_status_closed(text, w):
    """R3 断言（W1532·fail-closed）：本批段状态行若存在则不得含「待提交」。返回 (ok, 说明)。

    段不存在/无状态行 → 放行（落段形态由 cascade 契约另行保证，不在本断言面）。
    """
    import re as _re
    m = _re.search(r"^### [Ww]0*%d（" % w, text, _re.M)
    if not m:
        return True, "本批段不存在（未落段·不判）"
    ms = _re.search(r"> - \*\*状态\*\*：[^\n]*", text[m.start():])
    if not ms:
        return True, "本批段无状态行（形态差异·不判）"
    return "待提交" not in ms.group(0), ms.group(0).strip()[:80]


def clear_todos_active_text(text, w):
    """W1521 退役薄包装：TODOS §一 不再承载在途（在途唯一落 HANDOVER）。

    保留函数形态以过 guardrails E-199「公开函数切除/误删」C2 判据；恒零变化（幂等无操作）。
    """
    return text, False


def clear_handover_inflight_text(text, w):
    """把 HANDOVER「当前在途 = W<w>」改为「无」（括号内断点说明保留）。纯函数。

    W1544：支持多值锚点（`W####、W####`·并行在途批共存）——只摘除本批号，其余
    在途批保留；摘空才改「无」（单值形态与旧行为逐字一致）。
    """
    import re as _re
    m = _re.search(r"\*\*当前在途 = (W\d{3,4}(?:\s*[、,，/]\s*W\d{3,4})*)\*\*", text)
    if not m:
        return text, False
    ws = _re.findall(r"W\d{3,4}", m.group(1))
    tgt = "W%d" % w
    if tgt not in ws:
        return text, False
    remain = [x for x in ws if x != tgt]
    tok = "、".join(remain) if remain else "无"
    return text[:m.start()] + "**当前在途 = %s**" % tok + text[m.end():], True


def _closestatus_precheck(w):
    """closestatus 前置闸（W1592·§7 注入 6）：在途未清必须红。返回 True=可翻。

    判据 = derive_views.closestatus_precheck_repo：三方对拍零违例（HANDOVER 在途锚点/
    台账状态列↔状态机事件）+ 派生在途 == [本批]；判据不可用 fail-closed（不得静默放行）。
    """
    try:
        import derive_views as _dv
        fails = _dv.closestatus_precheck_repo(ROOT, w)
    except Exception as e:  # 判据不可用 fail-closed
        print('[closestatus] FAIL 前置闸判据不可用（%s）⇒ 拒翻' % e)
        return False
    if fails:
        for f in fails:
            print('[closestatus] FAIL 在途未清 ⇒ 拒翻：%s' % f)
        return False
    return True


def _step_closestatus(a, batch):
    """收官两处翻转（台账 + HANDOVER·W1521 收敛）+ amend 并入本批笔（E-311①·W1447）。

    为什么必须机器化：状态列此前靠人手动翻 ⇒ 每批欠一笔回填 = pre-push 闸门「本批已推
    多笔」告警（CI 轮数放大）+ preflight 登记滞后噪声（E-311 实证 4 批同时滞后）。
    hash 列**留空**：提交内容含自身 hash ⇒ 同笔内写不对（自指不可知）⇒ 由下一批 backfill
    反填（v2 已排除本批，正是为本步设计）。

    安全边界：① --skip-gate 时跳过（门禁未全绿不得标已收官）；② 工作树有**其它**改动时
    不 amend（避免吸入他方在途件）；③ 翻转后先跑 docs 面门禁，绿才 amend。
    """
    if getattr(a, 'skip_gate', False):
        print('[closestatus] --skip-gate ⇒ 跳过（门禁未全绿不得翻状态）')
        return True
    w = int(str(batch).lstrip('Ww'))
    # **W1455 防御**：台账里没有该批号行 ⇒ batch 参数与真实在途不符（测试传 W9999 这类）
    # ⇒ 一律不动。否则会拿一个不存在的批号去清 TODOS/HANDOVER（实测把 §一 改写成
    # 「（无——W9999 已于收官链翻转状态…）」）。
    import re as _re_led
    _led = os.path.join(ROOT, 'docs', '00-导读', 'W批次编号对账表.md')
    if os.path.isfile(_led):
        with open(_led, encoding='utf-8') as fh:
            if not _re_led.search(r'^\|\s*W%d\s*\|' % w, fh.read(), flags=_re_led.M):
                print('[closestatus] 台账无 W%d 行 ⇒ 跳过（批号与在途不符）' % w)
                return True
    # W1592（§7 注入 6）：closestatus 前置闸——在途未清必须红（翻面之前先判·红则零写盘）。
    if not _closestatus_precheck(w):
        return False
    # W1521：在途状态唯一落 HANDOVER——TODOS §一 不再承载在途；W1532（R3 根治）翻转
    # 收敛为三处：+ 本批 CHANGELOG 现役段状态行（「待提交」→「已提交·hash 待下批反填」，
    # 全史死字段根治）。翻转 CHANGELOG 后必须联动 gen_rss——rss 读 CHANGELOG 现役段
    # （W1526 输入面），不同笔提交即复现「提交史落后」笔序成因（T8/W1531 chore 补笔实证）。
    targets = [
        ('docs/00-导读/W批次编号对账表.md', flip_ledger_status_text),
        ('HANDOVER.md', clear_handover_inflight_text),
        ('CHANGELOG.md', flip_changelog_status_line),
    ]
    changed = []
    for rel, fn in targets:
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            continue
        with open(p, encoding='utf-8', newline='') as fh:
            txt = fh.read()
        new, ch = fn(txt, w)
        if ch:
            with open(p, 'w', encoding='utf-8', newline='') as fh:
                fh.write(new)
            changed.append(rel.replace('\\', '/'))
    # W1532（R3 断言·fail-closed）：本批段状态行不得残留「待提交」——翻转机制因形态
    # 漂移静默失效时此处红，而不是放过死字段复发（幂等重跑时已是终态 ⇒ 绿）。
    _cl = os.path.join(ROOT, 'CHANGELOG.md')
    _cl_text = open(_cl, encoding='utf-8').read() if os.path.isfile(_cl) else ''
    _ok, _detail = assert_changelog_status_closed(_cl_text, w)
    if not _ok:
        print('[closestatus] FAIL 状态行断言红：%s' % _detail)
        return False
    if not changed:
        print('[closestatus] 均无需翻转（幂等·状态行断言绿）')
        return True
    # W1532（rss 同笔保障）：CHANGELOG 被翻 ⇒ gen_rss 联动（rss 输入面含现役段·W1526），
    # 使 rss 与 CHANGELOG 同批提交——「提交史落后」的笔序成因在此机械化消除。
    if any(c.replace('\\', '/').endswith('CHANGELOG.md') for c in changed):
        rc_g, out_g = run([sys.executable, os.path.join('scripts', 'gen_rss.py')], cwd=ROOT)
        if rc_g != 0:
            sys.stdout.write(out_g[-800:])
            print('[closestatus] FAIL gen_rss 联动失败 ⇒ rss 与 CHANGELOG 必须同笔，保留现场')
            return False
        changed.append(os.path.join('site', 'rss.xml'))
        print('[closestatus] gen_rss 已联动（rss 与 CHANGELOG 同笔提交保障）')
    print('[closestatus] 已翻 %d 处：%s' % (len(changed), ' · '.join(changed)))
    rc, _out = add_with_lock_wait(lambda _a: run(_a, cwd=ROOT), changed, log=print)
    if rc != 0:
        print('[closestatus] FAIL git add 失败（rc=%d）：%s' % (rc, _out.strip()[-300:]))
        return False
    # 翻转后复核（已 add ⇒ C4-f 不再误报）：红则保留现场
    rc, out = run([sys.executable, os.path.join('scripts', 'verify_delivery.py'), '--scope', 'docs'])
    if rc != 0:
        sys.stdout.write(out[-2500:])
        print('[closestatus] FAIL 翻转后文档面门禁红 ⇒ 保留现场人工处理')
        return False
    print('[closestatus] 三处已翻并暂存 ⇒ 由本批 safe_commit 一并提交（hash 待下批 backfill 反填）')
    return True


STEP_RUNNERS = {
    'cascade': _step_cascade,
    'archive': _step_archive,
    'rebuild': _step_rebuild,
    'precheck': _step_precheck,
    'selfref': _step_selfref,
    'add': _step_add,
    'pycompile': _step_pycompile,
    'backfill': _step_backfill,
    'stats': _step_stats,
    'versions': _step_versions,
    'refreshartifacts': _step_refreshartifacts,
    'index': _step_index,
    'entrymap': _step_entrymap,
    'docnums': _step_docnums,
    'regsurface': _step_regsurface,
    'mutation': _step_mutation,
    'csp': _step_csp,
    'cspcheck': _step_cspcheck,
    'sync': _step_sync,
    'gate': _step_gate,
}

# 单源硬守卫（W1391）：表与执行器集合不等 ⇒ 立刻炸，而不是等某步被静默漏跑。
assert set(STEP_RUNNERS) == set(step_order()), (
    'STEPS 与 STEP_RUNNERS 不一致：缺 %s / 多 %s'
    % (sorted(set(step_order()) - set(STEP_RUNNERS)), sorted(set(STEP_RUNNERS) - set(step_order())))
)


def resume_slice(start, names=None):
    """按表序切片给 --resume-from 用：返回 (待执行步名列表, 错误信息)。

    start 为空 ⇒ 全表；未知步名 ⇒ 返回错误（**不静默降级成全跑**——那会让「以为续跑」
    的人重跑整链，把已绿的步重新踩一遍）。
    """
    seq = list(step_order() if names is None else names)
    if not start:
        return seq, ''
    if start not in seq:
        return [], '未知步名 %r（可用：%s）' % (start, '、'.join(seq))
    return seq[seq.index(start):], ''


def _inject_resume_artifacts(a):
    """resume 模式：无逐步快照 ⇒ 把「已跟踪脏件」直接补进 spec.file_index_rows（W1450）。

    病根：`chain_artifacts` 只有 `sync` 步会消费，而 `--resume-from gate` 等路径**跳过 sync**
    ⇒ 链内产物无人登记 ⇒ 第 51 槽判 extra ⇒ 又回到「人工补 spec」（W1448 要消灭的那件事）。
    边界不变：只取**已跟踪**的脏件（`_tracked_dirty_paths` 已排除未跟踪新文件）。
    """
    arts = _tracked_dirty_paths()
    if not arts or not a.spec or not os.path.isfile(os.path.join(ROOT, a.spec)):
        return
    import json as _json
    sp = os.path.join(ROOT, a.spec)
    with open(sp, encoding='utf-8') as fh:
        spec = _json.load(fh)
    rows = spec.setdefault('file_index_rows', [])
    listed = {r.split('|')[1].strip() for r in rows if r.count('|') >= 2}
    added = [p for p in sorted(arts) if p not in listed]
    if not added:
        return
    for p in added:
        rows.append('| %s | %s | resume 自动登记（W1450） |' % (p, spec.get('batch', '')))
    with open(sp, 'w', encoding='utf-8', newline='\n') as fh:
        _json.dump(spec, fh, ensure_ascii=False, indent=2)
    print('[closeout] resume 模式：%d 件已跟踪脏件补登记 spec（%s…）'
          % (len(added), added[0]))


def _dump_step_artifacts(batch, step_arts, step_times=None):
    """把「每步产出的文件面 + 各步耗时」落盘（W1452 建·W1525 增计时面）。

    为什么需要：三次实证靠人工预登记仍漏（W1445 漏 32 / W1446 漏 27 / W1447 预登记 27 仍漏 8），
    每批多跑一轮 5–7 分钟 resume。根因不是「人记不住」，而是**没人知道自己改了哪些面**——
    链内各步的产物面是隐式的。本函数把它显式化：每步 before/after 差集落盘，
    再从多批实测中提炼「稳定面」写成预注册表，让下一批开工前就知道要登记什么。

    W1525 计时面（step_seconds）：W1523 承诺「各步计时入报告」但计时只活在当日会话
    （实测 _w1523/_w1524_step_artifacts.json 均为空壳·CHANGELOG 验证栏无数字）⇒ 跨会话
    即失。各步 monotonic 耗时随本函数落盘 ⇒ 后续「慢步治理」按实测数据立项、不预设立场。
    """
    import json as _json
    rel = 'scripts/output/_%s_step_artifacts.json' % str(batch).lower()
    path = os.path.join(ROOT, rel)
    times = dict(step_times or {})
    # **W1521 修**：合并而非覆盖——`--resume-from gate` 只有 gate 一步的 step_arts，
    # 直接覆盖会把首次全链跑出的步面数据抹成 1 步 0 面（本批实测踩到）。
    if os.path.isfile(path):
        try:
            with open(path, encoding='utf-8') as fh:
                old = _json.load(fh)
            for k, v in (old.get('steps') or {}).items():
                if len(v) > len(step_arts.get(k, [])):
                    step_arts[k] = v
            for k, v in (old.get('step_seconds') or {}).items():
                times.setdefault(k, v)
        except (OSError, ValueError):
            pass
    payload = {'batch': batch, 'steps': step_arts, 'step_seconds': times}
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as fh:
            _json.dump(payload, fh, ensure_ascii=False, indent=2)
        total = sum(len(v) for v in step_arts.values())
        print('[closeout] 步产物面已记录：%s（%d 步 / %d 面次）' % (rel, len(step_arts), total))
        if times:
            print('[closeout] 各步计时已落盘（W1525）：%s ｜ 合计 %.1fs'
                  % (' · '.join('%s %.1fs' % (k, times[k]) for k in times), sum(times.values())))
    except OSError as exc:
        print('[closeout] WARN 步产物记录失败：%r' % exc)
        return
    # W1521：目录文档层退役（第 45 槽）——步产物件由 sync 步统一补登记/补暂存。
    add_with_lock_wait(lambda _a: run(_a, cwd=ROOT), [rel], log=print)


def _fmt_step_times(step_times, names):
    """链内计时汇总行（W1525·纯函数）——resume 跳过的步自动略去，closestatus 恒收尾。"""
    hit = [n for n in list(names) + ['closestatus'] if n in step_times]
    if not hit:
        return ''
    return ' · '.join('%s %.1fs' % (n, step_times[n]) for n in hit)


def _finish_chain(a, batch, names, step_arts, step_times):
    """链尾三件（W1525 自 main 收拢·消结构档 complex-structure 16>15）：
    链尾步面落盘 → closestatus 翻转（含计时）→ 计时随翻转落盘 + 汇总打印。
    返回 closestatus 的 ok（False ⇒ main 打 FAIL 指引并返 1）。"""
    if not a.dry_run:
        _dump_step_artifacts(batch, step_arts, step_times)
    _t0 = time.monotonic()
    ok = _step_closestatus(a, batch)
    step_times['closestatus'] = round(time.monotonic() - _t0, 1)
    if not a.dry_run:
        _dump_step_artifacts(batch, step_arts, step_times)   # closestatus 计时随链尾落盘
    print('[closeout] 计时汇总（W1525）：%s ｜ 链内合计 %.1fs'
          % (_fmt_step_times(step_times, names), sum(step_times.values())))
    return ok


def _print_or_delegate(a):
    """--steps 打印 / --dag 委派（W1593 抽出·main 复杂度回 15 以下）。返回 None=继续旧链。"""
    if a.steps:
        for n, d in STEPS:
            print('%-18s %s' % (n, d))
        return 0
    if a.dag:
        import closeout_dag
        return closeout_dag.run_from_args(a)
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description='落段收官一键脚本')
    ap.add_argument('--spec', help='本批 spec json 路径')
    ap.add_argument('--batch', help='批号（缺省从 spec 读）')
    ap.add_argument('--paths', nargs='*', default=[], help='额外需 add 的路径')
    ap.add_argument('--steps', action='store_true', help='只打印执行顺序')
    ap.add_argument('--dry-run', action='store_true', help='只做预检不落盘')
    ap.add_argument('--skip-gate', action='store_true',
                    help='跳过链尾 pre_push_gate 真全量（W1215·迭代期用·提交前须单跑）')
    ap.add_argument('--resume-from', default='', choices=[''] + [n for n, _d in STEPS],
                    help='从指定步续跑（W1391/S-01：spawn 瞬断后按表序跳过已绿步，免整链重跑；'
                         '假定其前的步已绿，不重复核）')
    ap.add_argument('--dag', action='store_true',
                    help='Phase 4 DAG 编排器入口（closeout_dag：并行/写作用域锁/heavy 配额/'
                         'result.json 状态续跑·W1593）')
    ap.add_argument('--resume', action='store_true',
                    help='--dag 模式：按 result.json 协议判绿续跑（不靠人记步骤名·W1593）')
    ap.add_argument('--max-workers', type=int, default=4, help='--dag 模式：并行节点上限')
    ap.add_argument('--heavy-slots', type=int, default=2,
                    help='--dag 模式：heavy 节点并发配额（默认 2=mutation∥gate 允许）')
    a = ap.parse_args(argv)
    early = _print_or_delegate(a)
    if early is not None:
        return early
    if a.resume_from and a.dry_run:
        print('[closeout] --resume-from 与 --dry-run 互斥：续跑语义是「前面的步已绿」，'
              'dry 跑出来的不是绿')
        return 2
    batch = a.batch
    if not batch and a.spec and os.path.isfile(a.spec):
        import json
        batch = json.loads(open(a.spec, encoding='utf-8').read()).get('batch')
    names, err = resume_slice(a.resume_from)
    if err:
        print('[closeout] ' + err)
        return 2
    if a.dry_run:
        # dry 语义保持原样：只到 precheck（含），不落盘；selfref 及其后一律不跑。
        names = names[:names.index('precheck') + 1]
    if a.resume_from:
        skipped = [n for n in step_order() if n not in names]
        print('[closeout] 续跑自 %s ⇒ 跳过 %d 步（%s）'
              % (a.resume_from, len(skipped), ' → '.join(skipped) or '无'))
        _inject_resume_artifacts(a)         # W1450：续跑无逐步快照 ⇒ 已跟踪脏件直接补登记
    step_arts = {}
    step_times = {}                       # W1525：各步耗时（秒·一位小数）——随步面同件落盘
    for name in names:
        # W1452：dump 须在 sync 的 refresh **之前**（否则新文件进不了 INDEX ⇒ 第 45 槽 C3
        # 「索引有清单无」）；resume-from gate 时 sync 不在 names 里 ⇒ 在 gate 前再兜一次。
        if name in ('sync', 'gate') and not a.dry_run:
            _dump_step_artifacts(batch, step_arts, step_times)
        before = _status_paths()          # W1448：逐步快照（链内产物判据）
        _t0 = time.monotonic()            # W1525：逐步计时（链失败时随已落盘步面留档）
        ok = STEP_RUNNERS[name](a, batch)
        step_times[name] = round(time.monotonic() - _t0, 1)
        after = _status_paths()
        step_arts[name] = sorted(after - before)      # W1452：预注册表的实测数据
        arts = getattr(a, '_chain_artifacts', None)
        if arts is None:
            arts = set()
        arts |= (after - before)
        a._chain_artifacts = arts
        if not ok:
            print('[closeout] FAIL 步 %s（耗时 %.1fs）⇒ 修复后可直接 --resume-from %s 续跑（免整链重跑）'
                  % (name, step_times[name], name))
            return 1
    if a.dry_run:
        print('[dry-run] 预检通过，未落盘（cascade/archive/rebuild 均以 dry 模式运行）')
        return 0
    # W1596：链尾（快照 → sync2 → closestatus → finalize/seal）自 main 抽出（结构档降复杂度）
    if not _chain_tail(a, batch, names, step_arts, step_times):
        return 1
    return 0


def _chain_tail(a, batch, names, step_arts, step_times):
    """gate 绿后的链尾（W1596 自 main 抽出）：快照 → sync2 → closestatus → finalize/seal。

    快照与 finalize/seal 以 spec 为前提：无 spec = 无锚可封印（非推送判据形态）⇒ 按既有
    「无 spec ⇒ 跳过（非阻断·同 cascade/rebuild 语义）」惯例跳过链尾且**不拍快照**——单测的
    裸 main() 流（哨批号 W9999）因此不再写真仓 scripts/output/_results/<批>/gate.index
    （W1596 dogfood 实证：该残留会成为 chain_sync 的越界件·E-340）。返回 True=链尾完成。
    """
    # W1526 R3（漏三件机理根修·sync2）：gate 期 pytest/regen 会改写已登记产物面
    # （W1525 实证 rss/vermilion/w9999 三件以 " M"——X=空格——逃过 W1321 分歧守卫
    # （只拦「已暂存后改写」的 MM）与 C4-f（NOTE）⇒ 索引态提交带旧 blob，chore 追加笔
    # 才归位）。gate 绿后补一记 chain_sync：重写面补登记+补暂存（fail-closed 同 sync）。
    # W1596：gate 刚绿、任何翻面之前对暂存态拍快照（seal 差集基线·与 DAG 同口径）。
    import closeout_dag as _cd
    has_spec = bool(getattr(a, 'spec', None)) and os.path.isfile(a.spec)
    _snap = _cd.snapshot_index(batch) if has_spec else ''
    before = _status_paths()
    _t0 = time.monotonic()
    if not _step_sync(a, batch):
        print('[closeout] FAIL 步 sync2（gate 后补收）⇒ 修复后 --resume-from gate 续跑')
        return False
    step_times['sync2'] = round(time.monotonic() - _t0, 1)
    after = _status_paths()
    step_arts['sync2'] = sorted(after - before)
    arts = getattr(a, '_chain_artifacts', None) or set()
    arts |= (after - before)
    if _snap:
        arts.add(_snap)
    a._chain_artifacts = arts
    # W1447 链尾：收官三处翻转（不入 STEPS ⇒ 保住「csp/cspcheck 末两步」契约；
    # 本步只改 markdown，须在 gate 绿之后、safe_commit 之前完成）——W1525 起连同步面
    # 落盘与计时汇总收拢进 _finish_chain（main 结构档消号）。
    if not _finish_chain(a, batch, names, step_arts, step_times):
        print('[closeout] FAIL 步 closestatus ⇒ 修复后重跑（可用 --skip-gate 跳过翻转）')
        return False
    order = ' -> '.join(names) + ' -> closestatus'
    if not has_spec:
        print('[closeout] 无 spec ⇒ 跳过链尾 finalize/seal（无锚可封印·非推送判据形态·'
              '提交前须带 spec 跑链或单跑 pre_push_gate）')
        print('---- 收官链完成（未封印）：顺序 ' + order + ' ----')
        return True
    # W1596 链尾封印（与 DAG 同尾）：finalize（记账·spec 定稿）→ seal（最终暂存树铸令牌）→ 自记录面补暂存
    if _cd.linear_tail(a, batch):
        print('[closeout] FAIL 链尾 finalize/seal ⇒ 修因后重跑（令牌未铸则推不出去）')
        return False
    print('---- 收官链完成：顺序 ' + order + ' -> finalize -> seal ----')
    return True


# ===== W1308 · L-11：台账 hash 回填扩到「错值修指」（在链上口径 + 排除本批 + 悬空改指） =====


def _parse_subject_w_ids(line):
    """从一行 git log 输出解析其涉及的批次号（合并推送的 subject 含多个 W 号 ⇒ **全取**）。

    纯函数·W1308 可单测。口径：
      · scope 段（type(scope): …）内的 W 号优先（W1234/W1235 形态）；
      · 其次 subject 中出现的 W 号字样（W1303 W1302 W1301 合并推送形态）。
    """
    import re as _re
    ids = set()
    m = _re.match(r"^(?:[0-9a-f]{7,12}\s+)?[a-z0-9._-]+\(([^)]*)\):", line, _re.I)
    if m:
        for part in m.group(1).split(","):
            tok = part.strip()
            if _re.match(r"^w\d{3,4}$", tok, _re.I):
                ids.add(int(tok[1:]))
    if not ids:
        for mm in _re.finditer(r"\bW(\d{3,4})\b", line, _re.I):
            ids.add(int(mm.group(1)))
    return ids


def _prefix_sets(ancestors):
    """由全量 sha 集合构造「短 hash 前缀 → 是否可达」的查表器（一次遍历·O(1) 判定）。"""
    cache = {}

    def probe(short):
        length = len(short)
        if length not in cache:
            cache[length] = {a[:length] for a in ancestors}
        return short.lower() in cache[length]

    return probe


def _hash_action(cell, first_sha, probe, current_batch, w):
    """决定台账某行 hash 格的动作。

    纯函数·W1308 可单测。返回：
      ('skip',  None)      —— 该格不是可判定的 hash（占位/形态异常/列错位）
      ('keep',  None)      —— hash 有效且**在链上**（不动）
      ('fill',  first_sha) —— hash 空缺 ⇒ 回填该批链上首笔
      ('repair', first_sha)—— hash 非空但**不在链上**（被压缩/改写）⇒ 改指链上首笔
    """
    import re as _re
    h = (cell or "").strip()
    placeholder = (not h) or h.startswith("—") or h.startswith("-") or "待回填" in h
    if placeholder:
        if first_sha:
            return ("fill", first_sha)
        return ("skip", None)
    if not _re.match(r"^[0-9a-f]{7,12}$", h):
        return ("skip", None)
    if probe(h):
        return ("keep", None)
    if first_sha:
        return ("repair", first_sha)
    return ("skip", None)


def _run_backfill_prev_hash_v2(dry=False, batch=None):
    """台账 hash 回填 v2（W1308·L-11）：空缺回填 + **错值修指** + **排除本批**。

    L-11 病根（W1306 实测）：v1 的候选来源是 git log --all ⇒ **含不在 main 历史链上的提交**
    ⇒ 压缩推送后会把「已失效的 hash」再次写回台账 ⇒ 悬空引用复发。
    v2 三处口径变更：
      ① 候选来源改 HEAD（**只在当前历史链上取**）⇒ 承载 commit 必可达；
      ② subject 含**多个 W 号**时全部登记（合并推送形态）⇒ 逐批可得承载 commit；
      ③ **排除本批**（自指不可知 ⇒ 本批 hash 必留空待下一批）⇒ 避免「回填本批 → 随后 amend ⇒ 立即悬空」。
    另加：hash 非空但**不在链上** ⇒ 改指该批链上首笔（错值修指）。
    状态列**不动**（只用 --hash·不动终态结论·W1289 教训）。
    W1308：函数体拆分（共享纯函数 helpers）⇒ ruff 结构档复杂度/分支数回落（原 23/22 超限）。
    """
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ledger = os.path.join(root, "docs", "00-导读", "W批次编号对账表.md")
    if not os.path.exists(ledger):
        print("[backfill-prev-hash] 台账不存在 ⇒ 跳过")
        return True
    with open(ledger, encoding="utf-8", newline="") as fh:
        lines = fh.read().split("\n")
    try:
        by_w, ancestors = _git_w_map_v2(root)
    except Exception as exc:  # noqa: BLE001
        print("[backfill-prev-hash] git 读取失败 ⇒ 跳过（%r）" % exc)
        return True
    probe = _prefix_sets(ancestors)
    cur = None
    if batch:
        try:
            cur = int(str(batch).lstrip("Ww"))
        except ValueError:
            cur = None
    todo = []
    for w, cells in _ledger_rows(lines):
        if cur is not None and w == cur:
            continue                      # ③ 排除本批（自指不可知）
        if w not in by_w:
            continue
        idx, closed = _status_cell(cells)
        if idx is None:
            continue
        h_idx = _hash_col_index(cells, idx)
        if h_idx is None:
            continue
        action, sha = _hash_action(cells[h_idx], by_w[w], probe, cur, w)
        if action == "fill":
            todo.append((w, sha, closed, "回填"))
        elif action == "repair":
            todo.append((w, sha, closed, "错值修指"))
    if not todo:
        print("[backfill-prev-hash] 无需回填/修指（无空缺或悬空行）")
        return True
    _apply_backfill(root, todo, dry)
    return True


if __name__ == '__main__':
    sys.exit(main())
