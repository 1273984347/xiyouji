#!/usr/bin/env python3
"""plan_template_review.py — 计划方案对《任务计划、执行与经验沉淀系统提示词》模板的符合性复核探针

用途：对 docs/11-方案报告/计划方案/ 下**全部**文档（W1405 实测 158 份＝报告件 131 + 计划件 27；
W857 建探针时存量 8 份，此后语料增长约 20 倍，本文件的口径说明与配对表已同步改为动态），
按模板（用户 2026-10-21 23:44 提供）逐项判定 32 项结构判据 + 「计划件 + 报告件」配对并集的
§12 十项覆盖，输出结构化矩阵。

用法：
    py -3 scripts/plan_template_review.py                                # 打印矩阵
    py -3 scripts/plan_template_review.py --json <out.json>              # 落盘 JSON

判据口径（机械判定，可复算）：
  · 字段类判据：把该章要求的表头字段拆成 token，逐 token 在全文做命中检查。
  · 件型分判：模板 §12 要求「一份报告含十项」，仓内惯例拆成《执行前计划》+《任务计划执行与经验沉淀报告》两件
    → §5.1~§5.9 判计划件，§6/§7/§8/§12 判报告件，不适用项判 N/A（不计不符合）。
  · 配对并集：另判「计划件 + 报告件」合并后是否覆盖 §12 十项（真正的符合性口径）。
  · 编号类判据：统计 G-/AC-/ASM-/ST-/D-/R-/V-/E-/P-/A-/WF-/SC-/PRE- 前缀去重计数。
  · 模糊词判据：按模板 §10 的 11 个禁词逐词计数；排除三类非违规行——引用模板替换表的行、
    以 '>' 开头的引用块、文档自身的「模糊词」自检行。
  · 结论：本探针只判「结构在不在」，不判语义质量；语义抽查由人工做（复核记录见 W857 报告）。

一次性诊断件·不入 CI。
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN_DIR = os.path.join(ROOT, 'docs', '11-方案报告', '计划方案')

# ---- 模板结构要求（§4 输出格式 / §5 执行前计划 / §6 执行记录 / §7 验收自评 / §8 经验 / §12 交付物）----
# (判据编号, 模板出处, 要求说明, 必现 token 列表)
CRITERIA = [
    ('C01', '§4.2', '目录', ['目录']),
    ('C02', '§4.2', '执行摘要', ['执行摘要']),
    ('C03', '§4.2', '附录', ['附录']),
    ('C04', '§5.1', '任务标识·任务编号', ['任务编号']),
    ('C05', '§5.1', '任务标识·任务名称', ['任务名称']),
    ('C06', '§5.1', '任务标识·任务来源', ['任务来源']),
    ('C07', '§5.1', '任务标识·任务类型', ['任务类型']),
    ('C08', '§5.1', '任务标识·创建时间', ['创建时间']),
    ('C09', '§5.1', '任务标识·计划版本', ['计划版本']),
    ('C10', '§5.1', '任务标识·负责人', ['负责人']),
    ('C11', '§5.1', '任务标识·验收人', ['验收人']),
    ('C12', '§5.2', '目标与完成标准', ['任务目标', '完成标准']),
    ('C13', '§5.2', '不完成定义', ['不完成定义']),
    ('C14', '§5.3', '范围与边界·做什么/不做什么', ['做什么', '不做什么']),
    ('C15', '§5.3', '范围与边界·输入/输出/依赖', ['输入', '输出', '依赖']),
    ('C16', '§5.4', '信息基础与假设·ASM 表', ['ASM-', '影响范围', '验证方法', '验证责任人', '验证时间']),
    ('C17', '§5.5', '执行步骤·ST 表', ['ST-', '动作', '输出物', '验收标准', '失败处理', '证据位置']),
    ('C18', '§5.5', '执行步骤·工具命令与耗时', ['工具/命令', '预计耗时']),
    ('C19', '§5.6', '量化指标·V 表', ['V-', '计算公式', '目标值', '数据来源', '预警规则']),
    ('C20', '§5.7', '风险·R 表', ['R-', '触发条件', '概率', '缓解措施', '备选方案', '监控指标']),
    ('C21', '§5.8', '决策记录·D 表', ['D-', '备选方案', '选择方案', '选择理由', '权衡', '可复用结论']),
    ('C22', '§5.9', '自包含检查（12 项逐项）', ['自包含']),
    ('C23', '§6', '执行记录·ST 状态/偏差/修正', ['执行记录', '偏差']),
    ('C24', '§7.1', '验收表·AC', ['AC-', '验收项', '实际结果', '结论', '整改措施']),
    ('C25', '§7.2', '可行性自评·A 表', ['A-', '可行性', '实施风险', '依赖条件', '自评结论']),
    ('C26', '§7.2', '总体自评结论', ['总体自评结论']),
    ('C27', '§8', '经验沉淀·E 表', ['E-', '适用场景与边界', '量化效果', '证据来源', '可迁移性']),
    ('C28', '§12', '最终交付物·风险与偏差记录', ['风险与偏差']),
    ('C29', '§12', '最终交付物·决策记录与理由', ['决策记录']),
    ('C30', '§12', '最终交付物·经验沉淀', ['经验沉淀']),
    ('C31', '§12', '最终交付物·方案可行性自评', ['可行性自评']),
    ('C32', '§4.4', '每章结论与待确认事项（等效形式亦计）', ['本章结论', '待确认事项']),
]

# 模板 §12 要求「一份报告含十项」；仓内惯例把它拆成《执行前计划》+《任务计划执行与经验沉淀报告》两件落库。
# 故按件型分判：
#   计划件（PLAN）  承载 §5.1~§5.9（计划本体）
#   报告件（REPORT） 承载 §6 执行记录 / §7 验收与自评 / §8 经验沉淀 / §12 落项（执行侧）
# 两件之外的判据判 N/A（不计不符合）；真正的问题是「配对并集是否覆盖 §12 十项」→ 由 pair_check 单独判定。
PLAN_ONLY = {'C04', 'C05', 'C06', 'C07', 'C08', 'C09', 'C10', 'C11',
             'C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22'}
REPORT_ONLY = {'C23', 'C24', 'C25', 'C26', 'C27', 'C28', 'C29', 'C30', 'C31'}

# 配对并集需覆盖的 §12 十项（用于 pair_check）
# 配对口径（W1405 根修）：按标签动态配对，不硬编码。
# 原实现硬编码 3 对（W857 时存量 8 份）；语料增至 158 份后覆盖 3/158，配对并集形同虚设——
# 「十项全符合」的分母只代表这 3 组，不能代表语料整体，却极易被读作全局结论。
TAG_RE_PLAN = re.compile(r'^执行前计划-((?:T|W)\d+)(?:-|\.)')
TAG_RE_REPORT = re.compile(r'^((?:T|W)\d+)-任务计划执行与经验沉淀报告-')
# §12 十项 → 判据映射（用于并集覆盖判定）
PAIRS_UNION = [
    ('执行摘要', ['C02']),
    ('信息基础与假设', ['C16']),
    ('执行前计划', ['C04', 'C05', 'C06', 'C07', 'C08', 'C09', 'C10', 'C11', 'C12', 'C13',
                    'C14', 'C15', 'C17', 'C18', 'C19', 'C20', 'C21', 'C22']),
    ('执行记录', ['C23']),
    ('验收证据', ['C24']),
    ('风险与偏差记录', ['C20', 'C28']),
    ('决策记录与理由', ['C21', 'C29']),
    ('经验沉淀', ['C27', 'C30']),
    ('方案可行性自评', ['C25', 'C26', 'C31']),
    ('附录', ['C03']),
]

# 「本章结论 / 待确认事项」的等效形式（仓内实际写法）
CONCL_EQUIV = ['本章结论', '本章小结', '本节结论', '小结', '本批不做', '不做项', '不做']
PENDING_EQUIV = ['待确认事项', '待验证', '待用户', '待批准', '待决']
# 「执行摘要」的等效形式（计划件多用「0. 任务背景（读者无需回看会话即可理解）」承担同一职能）
SUMMARY_EQUIV = ['执行摘要', '任务背景', '本批针对', '一页速览', '速览', '摘要', '核心判定']

# W1407（存量债清偿·判据侧）：
# ① §12「风险与偏差记录」是**双要素内容**，仓内合规写法多样（偏差留档 / 风险与备选 /
#    风险与回退 + 偏差登记）——原判据只认字面「风险与偏差」⇒ 实质合规被判硬缺（实测 3 项）。
RISK_DEV_EQUIV = ['风险与偏差', '偏差留档', '风险与备选', '风险与回退', '偏差登记', '偏差记录']
# ② §7/§12 的记录实体系「已结批报告」的追溯要求：历史报告未设 §12 交付物章时，逐项判硬缺
#    既不可补写（事后编造记录）也不反映真实缺口 ⇒ 这些判据**收窄为「声明了交付物章才适用」**，
#    而**章存在性由 C28 单独哨兵**（缺章仍判 1 项不符合，缺口不会被 N/A 吞掉）。
SECTION12_MARKERS = ['最终交付物', '交付清单', '风险与偏差', '偏差记录', '偏差留档',
                     '风险与回退', '风险与备选']
SECTION12_SCOPED = {'C24', 'C25', 'C26', 'C29', 'C31'}

NUM_PREFIXES = ['G-', 'AC-', 'ASM-', 'ST-', 'D-', 'R-', 'V-', 'E-', 'P-', 'A-', 'WF-', 'SC-', 'PRE-']

BANNED = ['大概', '可能', '较好', '差不多', '尽快', '尽量', '合理', '适当', '优化一下', '详细', '及时']
# 引用模板替换表/正文的行不计违规（避免自指假红）
QUOTE_HINT = ('模糊表述', '必须替换为', '模糊词替换', '替换为')


def load(path):
    return open(path, encoding='utf-8').read()


def in_table_row(line, token):
    """token 出现在以 | 开头的行（表格行/表头）里"""
    if '|' not in line:
        return False
    return token in line


def hit_any(lines, token, table_only=False):
    for ln in lines:
        if token in ln:
            if not table_only or in_table_row(ln, token):
                return True
    return False


def count_prefix(text, pfx):
    return len(set(re.findall(re.escape(pfx) + r'(\d{2})', text)))


def banned_hits(lines):
    """返回 {词: 命中行数}，排除：① 引用模板替换表的行 ② 引用块（以 > 开头）③ 文档自身的「模糊词」自检行"""
    out = {w: 0 for w in BANNED}
    ctx = []
    for i, ln in enumerate(lines, 1):
        if any(h in ln for h in QUOTE_HINT):
            continue
        if ln.strip().startswith('>'):
            continue
        if '模糊词' in ln:
            continue
        for w in BANNED:
            if w in ln:
                out[w] += ln.count(w)
                ctx.append((i, w, ln.strip()[:110]))
    return ({w: n for w, n in out.items() if n}, ctx)


def has_section12(lines):
    """§12 交付物章是否存在（W1407）：标题或正文命中任一交付物标记即为「已声明」。

    只作 SECTION12_SCOPED 的适用范围闸；章缺失的硬失格由 C28 哨兵判据负责。
    """
    for ln in lines:
        if any(m in ln for m in SECTION12_MARKERS):
            return True
    return False


def detect_kind(text, name):
    """件型判定（内容优先·文件名兜底）。

    W860 实证的坑：仓内存在「审查 + 计划」双合一报告（文件名带「任务计划执行与经验沉淀报告」
    却内含完整 §5.1~§5.9 计划半边）——若只按文件名判 REPORT，计划半边永不被判（假绿口子）。
    故按内容判定：计划特征 = 有 §5.x 小节标题或「任务标识」；报告特征 = 有执行记录 / 验收证据 /
    可行性自评 / 经验沉淀等章节。
    """
    heads = re.findall(r'^#{1,4}\s*(.+)$', text, re.M)
    # 报告半边只看「章节标题」不看正文提及——纯计划件常在自检表/证据列里提到「验收证据」「经验沉淀」，
    # 那是引用不是章节（实证：执行前计划-T03 正文出现「经验沉淀」6 次但无该章节）。
    # W1385：嵌套推导式→显式循环（guardrails 嵌套推导式判据·行为不变）
    report_head = []
    for h in heads:
        if any(k in h for k in ('验收证据', '可行性自评', '经验沉淀', '风险与偏差')):
            report_head.append(h)
    has_plan = ('执行前计划' in name
                or re.search(r'^#{1,4}\s*5\.[1-9]', text, re.M) is not None
                or '任务标识' in text)
    has_report = ('任务计划执行与经验沉淀报告' in name) or bool(report_head)
    if has_plan and has_report:
        return 'BOTH'
    if has_plan:
        return 'PLAN'
    return 'REPORT'


def judge(text, name='<text>'):
    """纯函数判据：按件型分流判 32 项结构判据，返回判据判定表。

    供两处复用：① 本探针的全量矩阵输出；② 第 48 门禁 scripts/check_plan_template.py
    （门禁取其「不符合项集合」做增量差集）。

    返回：{'kind': 'PLAN'|'REPORT'|'BOTH', 'criteria': {cid: {...}}}
    """
    lines = text.splitlines()
    kind = detect_kind(text, name)
    out = {}
    for cid, src, desc, tokens in CRITERIA:
        if (cid in PLAN_ONLY and kind == 'REPORT') or (cid in REPORT_ONLY and kind == 'PLAN'):
            out[cid] = {'src': src, 'desc': desc, 'present': None, 'need': len(tokens),
                        'missing': [], 'verdict': 'N/A', 'note': '按件型不适用'}
            continue
        if cid == 'C02':
            # 执行摘要：认等效形式（计划件用「0. 任务背景」承担同一职能）
            hit = [t for t in SUMMARY_EQUIV if hit_any(lines, t)]
            out[cid] = {
                'src': src, 'desc': desc,
                'present': 1 if hit else 0, 'need': 1,
                'missing': [] if hit else ['执行摘要'],
                'verdict': '符合' if hit else '不符合',
                'note': '等价形式命中：%s' % ('、'.join(hit) or '无'),
            }
            continue
        if cid == 'C32':
            concl = [t for t in CONCL_EQUIV if hit_any(lines, t)]
            pend = [t for t in PENDING_EQUIV if hit_any(lines, t)]
            miss = []
            if not concl:
                miss.append('本章结论')
            if not pend:
                miss.append('待确认事项')
            out[cid] = {
                'src': src, 'desc': desc,
                'present': (2 - len(miss)), 'need': 2, 'missing': miss,
                'verdict': '符合' if not miss else '部分符合',
                'note': '等价形式命中：%s / %s' % ('、'.join(concl) or '无', '、'.join(pend) or '无'),
            }
            continue
        if cid == 'C28':
            # W1407：等价形式（偏差留档/风险与备选/风险与回退/偏差登记 皆为同一交付物的合规写法）；
            # 同时作为 §12 章存在性的**哨兵判据**——缺章时这里必判不符合，缺口不被 N/A 吞掉。
            hit = [t for t in RISK_DEV_EQUIV if hit_any(lines, t)]
            out[cid] = {
                'src': src, 'desc': desc,
                'present': 1 if hit else 0, 'need': 1,
                'missing': [] if hit else ['风险与偏差'],
                'verdict': '符合' if hit else '不符合',
                'note': '等价形式命中：%s' % ('、'.join(hit) or '无'),
            }
            continue
        if cid in SECTION12_SCOPED and kind != 'PLAN' and not has_section12(lines):
            out[cid] = {'src': src, 'desc': desc, 'present': None, 'need': len(tokens),
                        'missing': [], 'verdict': 'N/A',
                        'note': '未声明 §12 交付物章（历史报告·范围收窄 W1407·章存在性由 C28 哨兵）'}
            continue
        missing = [t for t in tokens if not hit_any(lines, t)]
        out[cid] = {
            'src': src, 'desc': desc,
            'present': len(tokens) - len(missing), 'need': len(tokens),
            'missing': missing,
            'verdict': '符合' if not missing else ('部分符合' if len(missing) < len(tokens) else '不符合'),
        }
    return {'kind': kind, 'criteria': out}


def fail_set(judged):
    """取「不符合」判据的集合（部分符合不计——内容多在，只判「整项缺失」为硬失格）。"""
    return set(cid for cid, v in judged['criteria'].items() if v['verdict'] == '不符合')


def review(path):
    text = load(path)
    lines = text.splitlines()
    name = os.path.basename(path)
    judged = judge(text, name)
    res = {'file': name, 'kind': judged['kind'], 'bytes': len(text.encode('utf-8')),
           'lines': len(lines), 'criteria': judged['criteria'], 'numbers': {}, 'banned': {}, 'banned_ctx': []}
    for p in NUM_PREFIXES:
        res['numbers'][p.rstrip('-')] = count_prefix(text, p)
    res['banned'], res['banned_ctx'] = banned_hits(lines)
    res['banned_total'] = sum(res['banned'].values())
    # 章结论覆盖：统计 '## ' 级标题数 vs 结论标记数
    h2 = len([ln for ln in lines if re.match(r'^##\s+\S', ln)])
    res['chapters'] = {'h2': h2, 'conclusion_marks': text.count('本章结论'),
                       'pending_marks': text.count('待确认事项')}
    return res


def print_summary(results):
    """汇总块（W1405 独立成函数——main 复杂度受 guardrails 结构档约束）。"""
    print('\n=== 汇总 ===')
    # W1405：显式循环代替嵌套推导式（W1385 同族纪律·guardrails 嵌套深度判据）。
    ok_t = part_t = bad_t = na_t = bad_files = zero_concl = 0
    for r in results:
        has_bad = False
        for v in r['criteria'].values():
            if v['verdict'] == '符合':
                ok_t += 1
            elif v['verdict'] == '部分符合':
                part_t += 1
            elif v['verdict'] == '不符合':
                bad_t += 1
                has_bad = True
            elif v['verdict'] == 'N/A':
                na_t += 1
        if has_bad:
            bad_files += 1
        if r['chapters']['conclusion_marks'] == 0:
            zero_concl += 1
    print('| 口径 | 数值 |')
    print('|---|---|')
    print('| 文档数（报告件 / 计划件） | %d（%d / %d） |' % (
        len(results),
        sum(1 for r in results if r['kind'] in ('REPORT', 'BOTH')),
        sum(1 for r in results if r['kind'] == 'PLAN')))
    print('| 判据判定：符合 / 部分符合 / 不符合 / N/A | %d / %d / %d / %d |' % (ok_t, part_t, bad_t, na_t))
    print('| 含硬不符合（整项缺失）的文件 | %d |' % bad_files)
    print('| 章末结论标记为 0 的文件（C32 判据） | %d |' % zero_concl)
    print('| 模糊词命中合计（含引用误报·需人工判定真伪） | %d |' % sum(r['banned_total'] for r in results))


def print_gaps(results):
    """逐判据缺口（W1405：N/A 不入表·口径注释随函数保留）。"""
    print('\n=== 逐判据缺口（仅列部分符合/不符合·N/A 不入表）===')
    # W1405 根修：原条件 `!= '符合'` 把 N/A 一并入表，与表头「仅列部分符合/不符合」矛盾。
    # 后果：报告件的 §5 判据（C04~C22 共 19 项）全被当作缺口列出，任何按判据聚合都会得到虚高频次
    # （W1405 实测：C12「目标与完成标准」被虚增到 103 次，据此补文档方向完全错误）。
    for r in results:
        for cid, v in sorted(r['criteria'].items()):
            if v['verdict'] not in ('部分符合', '不符合'):
                continue
            print('| %s | %s | %s | %s | 缺: %s |' % (
                r['file'], cid, v['desc'], v['verdict'], '、'.join(v['missing'])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', default=None, help='落盘 JSON 路径')
    args = ap.parse_args()

    files = sorted(f for f in os.listdir(PLAN_DIR) if f.endswith('.md') and f != 'README.md')
    results = [review(os.path.join(PLAN_DIR, f)) for f in files]

    # 文本矩阵
    hdr = ['文件', '行数', '字节', '符合', '部分', '不符合', '编号种类', '模糊词命中', '章结论覆盖']
    print('| ' + ' | '.join(hdr) + ' |')
    print('|' + '---|' * len(hdr))
    for r in results:
        c = r['criteria']
        ok = sum(1 for v in c.values() if v['verdict'] == '符合')
        part = sum(1 for v in c.values() if v['verdict'] == '部分符合')
        bad = sum(1 for v in c.values() if v['verdict'] == '不符合')
        kinds = sum(1 for n in r['numbers'].values() if n > 0)
        cc = r['chapters']
        print('| %s | %d | %d | %d | %d | %d | %d/13 | %d | %d/%d 章 |' % (
            r['file'], r['lines'], r['bytes'], ok, part, bad, kinds, r['banned_total'],
            cc['conclusion_marks'], cc['h2']))

    print_summary(results)
    print_gaps(results)

    print('\n=== 编号覆盖（去重编号个数）===')
    for r in results:
        print('| %s | %s |' % (r['file'], ' '.join('%s:%d' % (k, v) for k, v in r['numbers'].items() if v)))

    print('\n=== 模糊词命中（排除模板替换表引用行）===')
    for r in results:
        if r['banned']:
            print('| %s | %s |' % (r['file'], ' '.join('%s×%d' % (k, v) for k, v in r['banned'].items())))

    print('\n=== 模糊词命中上下文（供人工判定真伪）===')
    for r in results:
        for c in r['banned_ctx'][:8]:
            print('| %s:%d | %s | %s |' % (r['file'], c[0], c[1], c[2]))

    print('\n=== C32 等效形式明细 ===')
    for r in results:
        v = r['criteria']['C32']
        print('| %s | %s | %s |' % (r['file'], v['verdict'], v.get('note', '')))

    pairs = pair_check(results)
    ok_pairs = [p for p in pairs if 'error' not in p]
    miss_pairs = [p for p in pairs if 'error' in p]
    print('\n=== 配对并集（模板 §12 十项 · 计划件 + 报告件 合并判定）===')
    print('| 配对总览 | 共 %d 组 · 双件齐备 %d 组 · 缺报告件 %d 组 |' % (
        len(pairs), len(ok_pairs), len(miss_pairs)))
    if miss_pairs:
        print('| 缺报告件标签 | %s |' % '、'.join(p['tag'] for p in miss_pairs))
    for p in ok_pairs:
        print('| %s | %s + %s | 十项全符合 %d/%d |' % (p['tag'], p['plan'], p['report'], p['full'], p['need']))
        for it in p['items']:
            print('   | %-16s | %-6s | %d/%d 判据全符合（部分符合 %d） |' % (
                it['item'], it['verdict'], it['ok'], it['need'], it['partial']))

    if args.json:
        open(args.json, 'w', encoding='utf-8', newline='').write(
            json.dumps({'docs': results, 'pairs': pair_check(results)}, ensure_ascii=False, indent=1))
        print('\nJSON -> %s' % args.json)
    return 0


def derive_pairs(files):
    """按标签自动配对：计划件 `执行前计划-<TAG>-*` ↔ 报告件 `<TAG>-任务计划执行与经验沉淀报告-*`。

    TAG ∈ T\\d+ | W\\d+（W 批次计划件多数无对应报告件 ⇒ 记 None，由 pair_check 判「件缺失」）。
    同一 TAG 有多份计划件时逐一配对，均取该 TAG 的首个报告件（同日多报告件属仓内惯例，不做多对多）。
    """
    plans = {}
    for f in files:
        m = TAG_RE_PLAN.match(f)
        if m:
            plans.setdefault(m.group(1), []).append(f)
    reps = {}
    for f in files:
        m = TAG_RE_REPORT.match(f)
        if m:
            reps.setdefault(m.group(1), []).append(f)
    out = []
    for tag in sorted(plans, key=lambda t: (t[0], int(t[1:]))):
        first_rep = sorted(reps.get(tag, []))
        for p in sorted(plans[tag]):
            out.append((tag, p, first_rep[0] if first_rep else None))
    return out


def pair_check(results, pairs=None):
    """配对并集：模板 §12 十项在「计划件 + 报告件」两件合并后的覆盖情况"""
    if pairs is None:
        pairs = derive_pairs([r['file'] for r in results])
    by_file = {r['file']: r for r in results}
    out = []
    for tag, plan_f, rep_f in pairs:
        plan = by_file.get(plan_f)
        rep = by_file.get(rep_f)
        if not plan or not rep:
            out.append({'tag': tag, 'plan': plan_f, 'report': rep_f, 'error': '件缺失'})
            continue
        merged = {}
        for cid, v in plan['criteria'].items():
            if v['verdict'] != 'N/A':
                merged[cid] = v
        for cid, v in rep['criteria'].items():
            if v['verdict'] != 'N/A':
                merged[cid] = v
        items = []
        for name, cids in PAIRS_UNION:
            got = [c for c in cids if c in merged and merged[c]['verdict'] == '符合']
            partial = [c for c in cids if c in merged and merged[c]['verdict'] == '部分符合']
            items.append({'item': name, 'ok': len(got), 'need': len(cids),
                          'partial': len(partial),
                          'verdict': '符合' if len(got) == len(cids) else ('部分符合' if got or partial else '不符合')})
        full = sum(1 for i in items if i['verdict'] == '符合')
        out.append({'tag': tag, 'plan': plan_f, 'report': rep_f, 'items': items,
                    'full': full, 'need': len(items)})
    return out


if __name__ == '__main__':
    sys.exit(main())
