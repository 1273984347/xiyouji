#!/usr/bin/env node
/**
 * check_chart_values.js — 第 43 门禁 · 可视化数据断言（W753 新建）
 *
 * ## 为什么需要这道门禁（W753 取证）
 *
 * 站点有 87 个 D3/Three 可视化页（site/data/*.html，不含模板壳 _shell.html），但 W753 前
 * **数据正确性零自动化断言**：
 *   - scripts/check_chart_data.py（第 24 门禁）只做静态文本自洽；
 *   - tests/unit/test_d3_data_processors.py 是「用 Python 重写 D3 逻辑」的模拟测试，
 *     **并不验证页面真实渲染结果**；
 *   - 截图审查只看布局与可见性。
 * 后果：数据装载族缺陷只能靠人工大审查发现——W676 批次正是被人发现后才修的。
 *
 * 本门禁建立「页面真实渲染结果 ↔ 页面数据源」的一致性断言：用 Playwright 以 file:// 直开
 * 每页（站点设计口径，禁起 http 服务），真实渲染后取回「渲染层可数元素 + 页面数据源形态 +
 * KPI 文本」，逐页跑 V1–V5 判据，并把存量缺口冻结成基线，只拦新增/恶化。
 *
 * ## 判据（每条：为什么是数据正确性而非布局）
 *
 * - V1 无 pageerror：未捕获异常 = 数据装载/解析失败的第一信号。
 * - V2 图表容器非空：图表容器内图元数 > 0（或 2D canvas 有绘制像素 / Three 场景有子对象）。
 * - V3 数据量级自洽：数据源数组长度 L 与渲染图元数 S 之比 S/L ≥ 阈值。
 * - V4 KPI 可复算：页面 [data-value]/.kpi-value 数字必须能由页面数据源复算得到。
 * - V5 数据源四要素在位：复用第 28 门禁 C1-C4 口径，缺失只计覆盖缺口（不 FAIL）。
 *
 * ## fail-closed（W631 / W650 教训）
 *
 * 任何页面探针异常 / 超时 / 未产出结果 → 该页 probe_error，PROBE 与 V1–V5 全部记 FAIL。
 * 汇总行恒为 `---- 第 43 门禁 可视化数据断言：N FAIL ----` 形态且为最后一行输出。
 *
 * ## 用法
 *
 *   node scripts/check_chart_values.js --self-test          # 注入式自检（无浏览器）
 *   node scripts/check_chart_values.js --survey --limit 8   # 小样普查
 *   node scripts/check_chart_values.js --report             # 全量 + 写报告 + 分布
 *   node scripts/check_chart_values.js --generate-baseline  # 冻结存量缺口
 *   node scripts/check_chart_values.js --gate               # 门禁：基线外违规 = FAIL
 *   node scripts/check_chart_values.js                      # 同 --gate（缺省 fail-closed）
 *   node scripts/check_chart_values.js --pages bar-chart.html,tag-cloud.html
 *   node scripts/check_chart_values.js --judge payload.json # 纯判据入口（pytest 注入用）
 */
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const {
  PROJECT_ROOT,
  relativeToRoot,
  listHtmlFilesFlat,
  stripScriptComments,
  gateSummaryLine,
  runWorkerPool,
} = require('./lib/gate_common');
const {
  launchHeadlessBrowser,
  createOfflinePage,
  gotoFileUrl,
} = require('./lib/playwright_gate_utils');

const ROOT = PROJECT_ROOT;
const SITE_DATA = path.join(ROOT, 'site', 'data');
const SITE_EN = path.join(ROOT, 'site', 'en');
const BASELINE = path.join(ROOT, 'scripts', 'output', 'chart-values-baseline.txt');
// W1265 批一（判据补盲 1-1）：EN 面独立基线文件——分面冻结·分面拒通过。
const BASELINE_EN = path.join(ROOT, 'scripts', 'output', 'chart-values-baseline-en.txt');
const DEFAULT_REPORT = path.join(ROOT, 'scripts', 'output', 'chart-values-report.json');
const SKIP_STEMS = new Set(['_shell', '_template']);
const ITEMS = ['V1', 'V2', 'V3', 'V4', 'V5', 'PROBE'];
const CRITERIA = ['V1', 'V2', 'V3', 'V4', 'V5'];
const GATE_NAME = '第 43 门禁 可视化数据断言';

// 视图载体意图（静态签名·用于把「本来就没有图表的结构页」判 na 而非假红）
const VIEW_INTENT_CHART =
  /d3\.(select|json|scale|arc|pie|line|area|treemap|sankey|force)|createElementNS\(\s*['"]http:\/\/www\.w3\.org\/2000\/svg|append\(\s*['"](svg|canvas|rect|circle|path|g)['"]|getContext\(\s*['"]|new\s+THREE\.|scaleLinear|scaleBand/;
const VIEW_INTENT_TABLE = /makeFilterableTable|vt-table|DatasetView|<table/;
const VIEW_INTENT_INPUT = /<input[^>]+type=["'](?:search|text)["']|contenteditable/;

// ---------------- 阈值（口径集中在此·报告里随实测分布一起打印） ----------------
const TH = {
  chartMinW: 160,
  chartMinH: 120,
  v2MinShapes: 1,
  v2MinDomItems: 4,
  v3MinDataN: 4,
  v3Ratio: 0.5,
  v4NearMissPct: 0.02,
  v3WorsenFactor: 0.5,
  stableStepMs: 200,
  stableRounds: 3,
  maxStableMs: 3000,
  pageTimeoutMs: 40000, // W1367：25000→40000（CI 瞬时慢页余量·判定强度不变·真失败仍红）
  navTimeoutMs: 20000,
  selectorTimeoutMs: 6000,
};

const nowMs = () => Date.now();
const readText = (p) => fs.readFileSync(p, 'utf8');

function listPages(scope = 'all') {
  // W1265 批一（1-1）：扫描面扩到 site/en（138 页）——原实现只扫 site/data（90 页）
  // ⇒ EN 图表页**零渲染断言**（审查报告 P2-2：本批 P0-1/P1-3 两项 EN 缺陷正落此盲区）。
  const out = [];
  if (scope === 'zh' || scope === 'all') {
    out.push(
      ...listHtmlFilesFlat(SITE_DATA)
        .filter((f) => !SKIP_STEMS.has(path.basename(f, '.html')))
        .map((f) => 'site/data/' + f)
    );
  }
  if (scope === 'en' || scope === 'all') {
    out.push(
      ...listHtmlFilesFlat(SITE_EN)
        .filter((f) => !SKIP_STEMS.has(path.basename(f, '.html')))
        .map((f) => 'site/en/' + f)
    );
  }
  return out;
}

/** scope → 该面所需的基线文件列表（fail-closed：缺任一文件即拒绝通过）。 */
function baselineFilesFor(scope, cfg) {
  if (cfg && cfg.baseline) {
    return String(cfg.baseline)
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => (path.isAbsolute(s) ? s : path.resolve(ROOT, s)));
  }
  if (scope === 'zh') return [BASELINE];
  if (scope === 'en') return [BASELINE_EN];
  return [BASELINE, BASELINE_EN];
}

/**
 * 族签名（运行时候选优先·静态签名兜底；仅用于报告分组与 V3 适用性判定）。
 * 运行时候选优先的原因：标签云页的 EMBEDDED_DATA 里含全站页名（heatmap/network 等词），
 * 纯文本词命中会把族判错（W753 普查实测）。
 */
function classifyFamily(html, probe) {
  const js = stripScriptComments(html);
  const chart = (probe && probe.chart) || {};
  const shapes = chart.shapes || 0;
  const rectRatio = chart.rectRatio || 0;
  const painted = chart.canvasPainted || 0;
  const domItems = chart.domItems || 0;
  const name = String((probe && probe.page) || '').toLowerCase();

  if (/THREE\./.test(html)) return '3d';
  if (/forceSimulation|d3\.force|linkCanvas|nodePos/.test(js)) return 'network';
  if (/d3\.sankey|sankey/i.test(js)) return 'sankey';
  if (/d3\.treemap|treemap/i.test(js)) return 'treemap';
  if (/d3\.chord|chord/i.test(js)) return 'chord';
  if (/d3\.arc\s*\(|d3\.pie\s*\(/.test(js)) return 'pie';
  if (painted > 0 && shapes === 0 && domItems < 8) return 'canvas2d';
  if (shapes >= 30 && rectRatio >= 0.6) return /heatmap/.test(name) ? 'heatmap' : 'bar';
  if (shapes > 0 && (chart.circle || 0) >= shapes * 0.5) return 'scatter';
  if (shapes > 0 && (chart.path || 0) > 0) return /area/.test(name) || /d3\.area\s*\(/.test(js) ? 'area' : 'line';
  if (shapes > 0 && rectRatio >= 0.6) return /heatmap/.test(name) ? 'heatmap' : 'bar';
  if (domItems >= 8 && shapes === 0) return 'dom';
  if (/d3\.line\s*\(|\.line\(/.test(js)) return 'line';
  if (/scaleBand|append\(\s*['"]rect/.test(js)) return 'bar';
  if (/heatmap/.test(name)) return 'heatmap';
  if (shapes > 0) return 'bars-other';
  if ((chart.canvas || 0) > 0) return 'canvas2d';
  return 'other';
}

// ---------------- 浏览器侧探针（自包含·禁引用外部变量） ----------------
/**
 * 页面内探针。必须完全自包含：Playwright 会将本函数 toString() 后注入页面执行，
 * 因此所有辅助函数必须在本函数体内定义，不得引用 Node 侧变量。
 */
function probeInPage(cfg) {
  const PRIMITIVES = ['rect', 'circle', 'path', 'line', 'polygon', 'polyline', 'ellipse'];

  function countPathPoints(d) {
    if (!d || typeof d !== 'string') return 0;
    const nums = d.match(/-?\d*\.?\d+(?:e[-+]?\d+)?/gi) || [];
    return Math.floor(nums.length / 2);
  }

  /** 遍历 svg/canvas，统计图元、path 点数、canvas 实际绘制像素。 */
  function analyzeChartContainers() {
    const allEls = [...document.querySelectorAll('svg,canvas')];
    const mix = Object.fromEntries(PRIMITIVES.map((p) => [p, 0]));
    let totalShapes = 0;
    let maxPathPoints = 0;
    let pathPointsTotal = 0;
    const kept = [];

    for (const el of allEls) {
      let rect;
      try { rect = el.getBoundingClientRect(); } catch { rect = { width: 0, height: 0 }; }
      const w = Math.round(rect.width);
      const h = Math.round(rect.height);
      const tag = el.tagName.toLowerCase();
      const rec = { tag, w, h, shapes: 0, painted: null, kind: '' };

      if (tag === 'svg') {
        for (const p of PRIMITIVES) {
          const n = el.querySelectorAll(p).length;
          rec.shapes += n;
          mix[p] += n;
        }
        for (const pathEl of el.querySelectorAll('path')) {
          const pts = countPathPoints(pathEl.getAttribute('d'));
          pathPointsTotal += pts;
          if (pts > maxPathPoints) maxPathPoints = pts;
        }
        totalShapes += rec.shapes;
      } else {
        try {
          rec.kind = 'canvas';
          const ctx = el.getContext && el.getContext('2d');
          if (ctx && el.width > 0 && el.height > 0) {
            rec.kind = '2d';
            const data = ctx.getImageData(0, 0, el.width, el.height).data;
            let painted = 0;
            for (let i = 3; i < data.length; i += 16) if (data[i] > 0) painted++;
            rec.painted = painted;
          } else if (el.width > 0 && el.height > 0) {
            rec.kind = 'webgl-or-blank';
          }
        } catch {
          rec.kind = 'canvas-error';
        }
      }

      if (rec.shapes > 0 || rec.painted > 0 || (w >= cfg.chartMinW && h >= cfg.chartMinH)) {
        kept.push(rec);
      }
    }

    const chartContainers = kept.filter((c) => c.w >= cfg.chartMinW && c.h >= cfg.chartMinH);
    return {
      svg: allEls.filter((e) => e.tagName.toLowerCase() === 'svg').length,
      canvas: allEls.filter((e) => e.tagName.toLowerCase() === 'canvas').length,
      containers: chartContainers.length,
      allContainers: kept.length,
      shapes: chartContainers.reduce((a, c) => a + c.shapes, 0),
      shapesAll: totalShapes,
      pathPoints: maxPathPoints,
      pathPointsTotal,
      canvasPainted: chartContainers.reduce((a, c) => a + (c.painted || 0), 0),
      webglCanvases: chartContainers.filter((c) => c.kind === 'webgl-or-blank').length,
      rectRatio: totalShapes ? mix.rect / totalShapes : 0,
      rect: mix.rect,
      circle: mix.circle,
      path: mix.path,
      line: mix.line,
      detail: chartContainers.slice(0, 12),
      skipped: kept.filter((c) => c.w < cfg.chartMinW || c.h < cfg.chartMinH).slice(0, 8),
    };
  }

  /** 表格族行数（数据集浏览页在 file:// 下渲染表格而非图元）。 */
  function countTableRows() {
    let tables = 0;
    let tableRows = 0;
    try {
      for (const t of document.querySelectorAll('table')) {
        if (t.closest('.vt-table, .chart-tooltip')) continue;
        const rows = t.querySelectorAll('tbody tr').length || t.querySelectorAll('tr').length - 1;
        if (rows > 0) { tables++; tableRows += rows; }
      }
    } catch {}
    return { tables, tableRows };
  }

  /** DOM 数据项族（D3 data join 产出 div/span 而非 svg 的页面·如标签云 .tag-item）。 */
  function countRepeatedDomItems() {
    let domItems = 0;
    let domItemsWhere = '';
    const domTop = [];
    try {
      const groups = new Map();
      for (const el of document.querySelectorAll('body *')) {
        if (el.closest('nav,header,footer,select,script,style,.site-footer,.topnav,.chart-tooltip')) continue;
        const parent = el.parentElement;
        if (!parent) continue;
        const key = parent.tagName + '>' + el.tagName + '.' + String(el.className || '').trim().split(/\s+/).slice(0, 2).join('.');
        groups.set(key, (groups.get(key) || 0) + 1);
      }
      for (const [key, n] of groups) {
        if (n > domItems) { domItems = n; domItemsWhere = key; }
        if (n >= 4) domTop.push(key + '×' + n);
      }
    } catch {}
    return { domItems, domItemsWhere, domTop: domTop.slice(0, 10) };
  }

  /** Three.js 场景（WebGL 页的可数代理·取不到则 null）。 */
  function readThreeScene() {
    try {
      if (typeof THREE === 'undefined') return null;
      const t = {};
      try { if (typeof scene !== 'undefined' && scene && scene.children) t.sceneChildren = scene.children.length; } catch {}
      try { if (typeof renderer !== 'undefined' && renderer && renderer.info) t.triangles = renderer.info.render.triangles; } catch {}
      try { if (typeof nodes !== 'undefined' && nodes && nodes.length) t.nodes = nodes.length; } catch {}
      return t;
    } catch {
      return null;
    }
  }

  /** KPI / 计数型文本数字。 */
  function readKpiNumbers() {
    const KPI_SELECTOR =
      '[data-value],.kpi-value,.kpi-card .value,.kpi .value,.kpi-card .kpi-value,.kpi-card .num,.kpi .num,.kpi-row .num,.metric-value,.stat-value,.count-up,[data-counter],[id^="total"],[id*="-total"],[id*="Total"],[id*="kpiTotal"]';
    const parseNums = (s) => (s.match(/-?\d[\d,]*(?:\.\d+)?/g) || []).filter((x) => x.replace(/[^\d]/g, '').length);
    const kpi = [];
    try {
      for (const el of document.querySelectorAll(KPI_SELECTOR)) {
        if (el.closest('script,style')) continue;
        const raw = (el.getAttribute('data-value') || el.textContent || '').trim();
        if (!raw) continue;
        for (const m of parseNums(raw)) {
          kpi.push({
            text: m,
            raw: raw.slice(0, 40),
            src: el.className || el.id || el.tagName.toLowerCase(),
            num: Number(m.replace(/,/g, '')),
          });
        }
        if (kpi.length > 300) break;
      }
    } catch {}
    return kpi;
  }

  /** 全文数字（报告用·不参与判据）。 */
  function countTextNumbers() {
    try {
      const body = document.body ? document.body.innerText || '' : '';
      return (body.match(/-?\d[\d,]*(?:\.\d+)?/g) || []).length;
    } catch {
      return 0;
    }
  }

  const chart = analyzeChartContainers();
  const table = countTableRows();
  const dom = countRepeatedDomItems();
  const three = readThreeScene();
  const kpi = readKpiNumbers();
  const textNumCount = countTextNumbers();

  return {
    chart: { ...chart, ...table, ...dom },
    three,
    kpi,
    textNumCount,
    // 数据源摘要由 Node 侧 collectEmbeddedData 填充
    dataSource: { kind: 'none', name: '', maxArrayLen: 0, arrays: [], scalars: [] },
    hasDataSourceAnchor: !!document.querySelector('#dataSource'),
    readyState: document.readyState,
    // W1436：3D 页首帧埋点（仅观测·进报告不参与判定；无埋点页为 null）
    rel3dPerf: window.__rel3dPerf || null,
  };
}

// ---------------- 浏览器侧：DOM 稳定等待 ----------------
/**
 * DOM 稳定判定：图元数 + KPI 文本一起做签名。
 * W753 教训：只数元素会漏掉 count-up 数字动画（元素数不变而文本在变）——V4 会采到中途值
 * （实测 chapter-stats 采到 96/100），故签名必须含 KPI 文本。
 */
/**
 * 稳定性判定的纯函数内核（W1554 采样饥饿假红根修·可脱离浏览器单测）。
 *
 * 两条判稳通道：
 *  ① 常规通道（与原语义逐字一致）：连续 stableRounds 个非空相同签名 ⇒ stable:true；
 *  ② 观测跨度通道（仅 final=true 预算耗尽时启用）——解决「IPC 慢导致样本数 < stableRounds」假红：
 *     当采样预算内只完成 samples 次 evaluate（如 CI 并发高峰每次 evaluate 阻塞数秒，
 *     samples=2 < stableRounds=3），只要 **同时满足** 以下硬条件即证明 DOM 在整整一个
 *     maxStableMs 观测跨度内未变化，而非「不稳定」：
 *       - 有效样本 ≥2 次；
 *       - nullCount === 0（全程 0 次 evaluate 抛错/失败，不拿异常换放行）；
 *       - 相邻有效样本签名零差异 mismatches === 0（DOM 从未被观测到变化）；
 *       - 首尾有效样本真实间隔 span >= maxStableMs（确已观测满预算时长）。
 *     反之：有任何 DOM 变化、任何 evaluate 报错、有效样本不足 2 或观测跨度不足预算 ⇒ 一律 stable:false。
 * @param {Array<{t:number, sig:string|null, elements?:number}>} trace 采样轨迹（t 为相对首跑毫秒）
 * @param {object} th 阈值（含 stableRounds / maxStableMs）
 * @param {boolean} final 是否已到达预算终点（预算未到时不启用跨度兜底）
 */
function decideStability(trace, th, final) {
  const opts = Object.assign({}, TH, th || {});
  const samples = trace.length;
  let nullCount = 0;
  let lastSig = null;
  let run = 0;
  let firstT = null;
  let lastT = null;
  let validCount = 0;

  for (const row of trace) {
    if (row.sig === null || row.sig === undefined) {
      nullCount++;
      run = 0;
      lastSig = null;
      continue;
    }
    validCount++;
    if (firstT === null) firstT = row.t;
    lastT = row.t;
    if (lastSig !== null && row.sig === lastSig) {
      run++;
    } else {
      run = 1;
    }
    if (run >= opts.stableRounds) {
      return { stable: true, reason: 'consecutive', samples, ms: row.t, span: row.t - firstT, elements: row.elements };
    }
    lastSig = row.sig;
  }

  const span = firstT === null ? 0 : lastT - firstT;
  if (!final) return { stable: false, pending: true, reason: 'collecting', samples, ms: span, span };

  if (validCount >= 2 && nullCount === 0 && run === validCount && span >= opts.maxStableMs) {
    return { stable: true, reason: 'steady-span-starved', samples, ms: lastT, span, elements: trace[trace.length - 1].elements };
  }
  const reason = nullCount > 0 ? 'evaluate-error' : (validCount < 2 ? 'few-valid-samples' : (run !== validCount ? 'dom-changed' : 'span-below-budget'));
  return { stable: false, reason, samples, ms: span, span, elements: -1 };
}

async function waitStable(page) {
  const t0 = nowMs();
  const trace = [];
  // 预算起点保持 W1393 口径（首个成功样本完成时刻），evaluate 恒抛时用总起跑防无界
  let budgetStartRel = 0;
  let sawValid = false;
  for (;;) {
    let sig = null;
    let elements = -1;
    try {
      const r = await page.evaluate(() => {
        const n = document.querySelectorAll('svg,canvas,rect,circle,path,line,polygon,polyline,ellipse,text').length;
        return { n, sig: String(n) };
      });
      sig = r.sig;
      elements = r.n;
      if (!sawValid) {
        budgetStartRel = nowMs() - t0;
        sawValid = true;
      }
    } catch {
      sig = null;
    }
    trace.push({ t: nowMs() - t0, sig, elements });
    const cur = decideStability(trace, TH, false);
    if (cur.stable) return Object.assign(cur, { ms: nowMs() - t0 });
    if (nowMs() - t0 - budgetStartRel >= TH.maxStableMs) break;
    await page.waitForTimeout(TH.stableStepMs);
  }
  const out = decideStability(trace, TH, true);
  out.ms = nowMs() - t0;
  return out;
}

// ---------------- 静态 JSON 目标发现 ----------------
function staticJsonTargets(relPath) {
  const abs = path.join(ROOT, relPath);
  const html = readText(abs);
  const out = [];
  const re = /(?:fetch|d3\.json|loadJson|fetchJSON|load_json)\s*\(\s*['"]([^'"]+\.json)['"]/g;
  let m;
  while ((m = re.exec(html))) {
    const raw = m[1];
    const base = path.dirname(abs);
    const cands = [
      path.join(base, raw),
      path.join(ROOT, 'site', raw.replace(/^\/?site\//, '')),
      path.join(SITE_DATA, raw),
      path.join(SITE_DATA, 'json', path.basename(raw)),
    ];
    for (const c of cands) {
      if (fs.existsSync(c) && fs.statSync(c).isFile()) {
        out.push(relativeToRoot(c));
        break;
      }
    }
  }
  return [...new Set(out)];
}

// ---------------- 单页探针 ----------------
/**
 * W1367：探针错误是否属「瞬态可重试」。
 *
 * 只认**超时类**（probe-timeout / timeout）：CI 上偶发慢页会被单页硬超时打断，
 * 经 fail-closed 语义放大成整槽红（历史实证：第 43 门禁偶发 6 页 probe_error 判红）。
 * 真缺陷（pageerror / console-error）**不重试**——重试只为吸收瞬时抖动，不掩盖真问题。
 */
function isTransientProbeError(msg) {
  return /probe-timeout|timeout/i.test(String(msg || ''));
}

async function probePage(browser, relPath, cfg) {
  const abs = path.join(ROOT, relPath);
  const timing = { start: nowMs() };
  const html = readText(abs);
  const consoleErrors = [];
  const { context, page, pageErrors } = await createOfflinePage(browser);
  page.on('console', (m) => {
    if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 300));
  });

  let payload = null;
  let probeError = null;
  let readiness = 'none';
  let stability = null;
  try {
    const work = (async () => {
      // W1432：导航只等 DOM 就绪，不等 load 事件——file:// 图表页的 load 可能被预加载字体/图片
      // 拖住（CI 实证：character-appearance 中英两页连续两轮 20s 超时，而本地 4.7s 0 FAIL）。
      // 数据就绪仍由下方 waitForSelector + waitStable + V2 断言保证，判据强度不降。
      await gotoFileUrl(page, abs, 'domcontentloaded', TH.navTimeoutMs);
      try {
        await page.waitForSelector('svg,canvas', { timeout: TH.selectorTimeoutMs, state: 'attached' });
        readiness = 'chart-node';
      } catch {
        readiness = 'no-chart-node';
      }
      if (readiness === 'no-chart-node') {
        try {
          await page.waitForSelector('#dataSource', { timeout: 2000, state: 'attached' });
          readiness = 'dataSource-only';
        } catch {}
      }
      stability = await waitStable(page);
      payload = await page.evaluate(probeInPage, { chartMinW: TH.chartMinW, chartMinH: TH.chartMinH });
      payload.dataSource = await collectEmbeddedData(page, html);
    })();
    let timer;
    const timeout = new Promise((_, rej) => {
      timer = setTimeout(() => rej(new Error('probe-timeout ' + TH.pageTimeoutMs + 'ms')), TH.pageTimeoutMs);
    });
    try {
      await Promise.race([work, timeout]);
    } finally {
      clearTimeout(timer);
    }
  } catch (e) {
    probeError = String((e && e.message) || e).slice(0, 200);
  }
  try { await context.close(); } catch {}
  timing.ms = nowMs() - timing.start;

  const probe = {
    page: relPath,
    family: 'unknown',
    dataSource: (payload && payload.dataSource) || { kind: 'none', maxArrayLen: 0, arrays: [], scalars: [] },
    chart: (payload && payload.chart) || {},
    three: payload ? payload.three : null,
    kpi: (payload && payload.kpi) || [],
    textNumCount: (payload && payload.textNumCount) || 0,
    hasDataSourceAnchor: !!(payload && payload.hasDataSourceAnchor),
    rel3dPerf: (payload && payload.rel3dPerf) || null,   // W1436：首帧埋点（仅报告）
    stability,
    readiness,
    viewIntent: {
      chart: VIEW_INTENT_CHART.test(html),
      table: VIEW_INTENT_TABLE.test(html),
      interactive: VIEW_INTENT_INPUT.test(html),
    },
    pageErrors,
    consoleErrors,
    jsonTargets: staticJsonTargets(relPath),
    probeError,
    timing,
  };
  probe.family = classifyFamily(html, probe);

  // 回退：内嵌取不到时读 fetch 目标 JSON（file:// 下 fetch 必然失败·Node 侧直读磁盘）
  if ((!probe.dataSource || probe.dataSource.kind === 'none') && probe.jsonTargets.length) {
    for (const t of probe.jsonTargets) {
      try {
        const j = JSON.parse(readText(path.join(ROOT, t)));
        probe.dataSource = Object.assign({ kind: 'json', name: t }, summarizeData(j));
        probe.dataSourceFallback = t;
        break;
      } catch {}
    }
  }
  return probe;
}

/** 内嵌数据汇总（在页面 context 存活期间调用）。 */
async function collectEmbeddedData(page, html) {
  const names = discoverDataNames(html);
  const merged = { kind: 'none', name: '', names: [], maxArrayLen: 0, arrays: [], scalars: [] };
  // W1054 G-03 清偿①：并行 workers 下页面主脚本可能尚未执行完（typeof 变量 = undefined），
  // 原实现单次求值失败即静默 continue ⇒ 假 no-data-source（单页跑同页为 ok/small-data 实证）。
  // 修复：轮询重试（至多 4 次 · 间隔 150ms）直至至少一个数据名求值成功或耗尽。
  const maxAttempts = names.length ? 4 : 0;
  let gotAny = false;
  for (let attempt = 0; attempt <= maxAttempts && !gotAny; attempt++) {
    if (attempt > 0) await page.waitForTimeout(150);
    for (const name of names) {
      if (merged.names.includes(name)) continue;
      let sum = null;
      try {
        sum = await page.evaluate(dataExpr(name));
      } catch {
        sum = null;
      }
      if (!sum || (!(sum.arrays || []).length && !(sum.scalars || []).length)) continue;
      merged.names.push(name);
      gotAny = true;
      merged.maxArrayLen = Math.max(merged.maxArrayLen, sum.maxArrayLen || 0);
      for (const a of sum.arrays || []) merged.arrays.push({ path: name + ':' + a.path, len: a.len });
      for (const sc of sum.scalars || []) merged.scalars.push({ expr: name + ':' + sc.expr, value: sc.value });
      if (merged.arrays.length > 120) break;
    }
    // W1055 清偿②：静态字面量兜底——块作用域声明全局求值不可达（W1054 定位的 11 页根因），
    // 从 html 直接切字面量在 Node 侧求值（与 page.evaluate 路径互备）。
    for (const name of names) {
      if (merged.names.includes(name)) continue;
      const lit = extractLiteralSource(html, name);
      if (!lit) continue;
      let v = null;
      try {
        v = new Function('return(' + lit + ')')();
      } catch {
        v = null;
      }
      const sum = v ? summarizeData(v) : null;
      if (!sum || (!(sum.arrays || []).length && !(sum.scalars || []).length)) continue;
      merged.names.push(name);
      gotAny = true;
      merged.maxArrayLen = Math.max(merged.maxArrayLen, sum.maxArrayLen || 0);
      for (const a of sum.arrays || []) merged.arrays.push({ path: 'static:' + name + ':' + a.path, len: a.len });
      for (const sc of sum.scalars || []) merged.scalars.push({ expr: 'static:' + name + ':' + sc.expr, value: sc.value });
      if (merged.arrays.length > 120) break;
    }
  }
  if (merged.names.length) {
    merged.kind = 'embedded';
    merged.name = merged.names.join('+');
    merged.arrays = merged.arrays.slice(0, 80);
    merged.scalars = merged.scalars.slice(0, 500);
  }
  return merged;
}

/** Node 侧数据摘要（同一份实现既用于内嵌变量表达式求值，也用于 fetch 目标 JSON 回退）。 */
function summarizeData(v) {
  const arrays = [];
  const scalars = [];
  let maxArrayLen = 0;
  let visited = 0;
  const isObj = (x) => x && typeof x === 'object';

  function walk(node, p, depth) {
    if (visited > 200000 || depth > 4 || !isObj(node)) return;
    visited++;
    if (Array.isArray(node)) {
      arrays.push({ path: p, len: node.length });
      if (node.length > maxArrayLen) maxArrayLen = node.length;
      scalars.push({ expr: p + '.length', value: node.length });
      const objs = node.filter((x) => isObj(x) && !Array.isArray(x)).slice(0, 400);
      if (objs.length >= 2) {
        const numKeys = new Set();
        const strKeys = new Set();
        for (const o of objs.slice(0, 80)) {
          for (const k of Object.keys(o)) {
            if (typeof o[k] === 'number' && isFinite(o[k])) numKeys.add(k);
            else if (typeof o[k] === 'string') strKeys.add(k);
          }
        }
        for (const k of numKeys) {
          const vals = objs.map((o) => o[k]).filter((x) => typeof x === 'number' && isFinite(x));
          if (!vals.length) continue;
          const sum = vals.reduce((a, b) => a + b, 0);
          scalars.push({ expr: p + '.sum(' + k + ')', value: Number(sum.toFixed(4)) });
          scalars.push({ expr: p + '.max(' + k + ')', value: Number(Math.max.apply(null, vals).toFixed(4)) });
          scalars.push({ expr: p + '.min(' + k + ')', value: Number(Math.min.apply(null, vals).toFixed(4)) });
          scalars.push({ expr: p + '.mean(' + k + ')', value: Number((sum / vals.length).toFixed(4)) });
          scalars.push({ expr: p + '.count(' + k + ')', value: vals.length });
        }
        for (const k of strKeys) {
          const set = new Set();
          for (const o of objs) if (typeof o[k] === 'string') set.add(o[k]);
          if (set.size) scalars.push({ expr: p + '.uniq(' + k + ')', value: set.size });
        }
      }
      for (let i = 0; i < Math.min(node.length, 40); i++) {
        if (isObj(node[i]) && !Array.isArray(node[i])) walk(node[i], p + '[' + i + ']', depth + 1);
      }
    } else {
      for (const k of Object.keys(node).slice(0, 60)) {
        const child = node[k];
        if (isObj(child)) walk(child, p === '$' ? '$.' + k : p + '.' + k, depth + 1);
        else if (typeof child === 'number' && isFinite(child)) scalars.push({ expr: p + '.' + k, value: child });
      }
    }
  }
  try { walk(v, '$', 0); } catch {}
  return { maxArrayLen, arrays: arrays.slice(0, 60), scalars: scalars.slice(0, 400) };
}

// ---------------- 内嵌数据变量发现 ----------------
// 口径：顶层 `const/var/let <前缀名> = {` 或 `= [` 的声明；前缀表来自全站普查实测。
const DATA_NAME_RE =
  /(?:^|\n)[ \t]*(?:const|var|let)[ \t]+((?:EMBEDDED|MOCK|FALLBACK|DATA|SERIES|CHART|STATIONS|NODES|EDGES|LOCATIONS|EVENTS|TIMELINE|nodes|edges|links|cols|lines)[A-Za-z0-9_$]*)[ \t]*=[ \t]*([\[{])/g;

function discoverDataNames(html) {
  const names = [];
  let m;
  DATA_NAME_RE.lastIndex = 0;
  while ((m = DATA_NAME_RE.exec(html))) {
    if (!names.includes(m[1])) names.push(m[1]);
  }
  return names
    .sort((a, b) => (b.startsWith('EMBEDDED') ? 1 : 0) - (a.startsWith('EMBEDDED') ? 1 : 0))
    .slice(0, 30);
}

// W1055 G-03 清偿②：静态字面量提取——块作用域声明的统一兜底。
// 从 html 切出 `(const|var|let) NAME = {…|[…];` 完整字面量（平衡扫描：跳过
// '…'/"…"/`…` 字符串（含 \\ 转义）与 // /* */ 注释），depth 归零即终点。
function extractLiteralSource(html, name) {
  const decl = new RegExp('(?:^|\\n)[ \\t]*(?:const|var|let)[ \\t]+' +
    // W1066：完整转义 name（含反斜杠本身）——原式只转义 `$`
    //   （`name.replace(/[$]/g, '\\$&')`）⇒ name 内若含 `\`，正则里会被当作
    //   转义序列起点 ⇒ 匹配语义错（CodeQL「does not escape backslash characters
    //   in the input」告警·同时是真缺陷）。标准做法：先转义反斜杠再转义 $。
    name.replace(/\\/g, '\\\\').replace(/[$]/g, '\\$&') + '[ \\t]*=[ \\t]*([\\[{])');
  const m = decl.exec(html);
  if (!m) return null;
  let i = m.index + m[0].length - 1;  // 指向首个 { 或 [
  const open = m[1];
  const close = open === '{' ? '}' : ']';
  let depth = 0, inS = null, esc = false, inLineC = false, inBlockC = false;
  for (; i < html.length; i++) {
    const ch = html[i], nxt = html[i + 1];
    if (inLineC) { if (ch === '\n') inLineC = false; continue; }
    if (inBlockC) { if (ch === '*' && nxt === '/') { inBlockC = false; i++; } continue; }
    if (inS) {
      if (esc) { esc = false; continue; }
      if (ch === '\\') { esc = true; continue; }
      if (inS === '`' && ch === '$' && nxt === '{') { /* 模板插值按普通字符·字面量数据页罕见 */ }
      if (ch === inS) inS = null;
      continue;
    }
    if (ch === '/' && nxt === '/') { inLineC = true; i++; continue; }
    if (ch === '/' && nxt === '*') { inBlockC = true; i++; continue; }
    if (ch === '\'' || ch === '"' || ch === '`') { inS = ch; continue; }
    if (ch === open || ch === '{' || ch === '[') { depth++; continue; }
    if (ch === close || ch === '}' || ch === ']') {
      depth--;
      if (depth === 0) return html.slice(m.index + m[0].length - 1, i + 1);
    }
  }
  return null;
}

function dataExpr(name) {
  const src = summarizeData.toString();
  return (
    '(() => { try { const v = (typeof ' +
    name +
    ' !== "undefined") ? ' +
    name +
    ' : null; if (!v || typeof v !== "object") return null; return (' +
    src +
    ')(v); } catch (e) { return null; } })()'
  );
}

// ---------------- 纯判据（--judge / --self-test / pytest 注入面） ----------------

/**
 * 数字相等判定：容忍千分位 / 百分号 / 万 / 前后缀与展示层四舍五入。
 * W753 修正：比例↔百分数互认只在量级说得通时启用（旧实现让 0.6157 与「99」假匹配）。
 */
function numEq(cand, domNum, domText) {
  if (!isFinite(cand) || !isFinite(domNum)) return false;
  const t = String(domText || '');
  const dec = (((t.match(/\.(\d+)/) || [, ''])[1]) || '').length;
  const scales = [1];
  if (/%/.test(t)) scales.push(0.01);
  if (/万/.test(t)) scales.push(10000);
  if (/千/.test(t)) scales.push(1000);
  if (cand > 0 && cand <= 1 && domNum >= 1) scales.push(0.01);
  if (cand >= 1 && cand <= 100 && domNum > 0 && domNum <= 1) scales.push(100);
  for (const s of scales) {
    const target = domNum * s;
    const tol =
      s === 1
        ? Math.max(1e-9, Math.abs(target) * 1e-6 + (dec > 0 ? Math.pow(10, -dec) / 2 : 0.5))
        : Math.max(1e-9, Math.abs(target) * 0.005);
    if (Math.abs(cand - target) <= tol) return true;
  }
  return false;
}

/** 判据结果构造器。 */
function makeVerdict(status, reason, measured) {
  return { status, reason, measured: measured == null ? '-' : String(measured) };
}

/** V1：无 pageerror。W1155（深度审计 #12）：consoleErrors 同入判据——
 *  原实现只看 pageErrors ⇒ console 层报错（数据装载失败等）可组合 V3 na 成全绿。
 *  白名单排除 file:// 字体 CORS 良性噪声（Chrome 对 file:// 源的字体跨域告警·
 *  88/88 页均有·环境伪影非页面缺陷）。 */
const BENIGN_CONSOLE_RES = [
  /Access to (?:font|image) .* blocked by CORS policy.*protocol schemes/i, // file:// 字体跨域告警
  /^Failed to load resource:/, // 离线探针按设计断网 ⇒ 资源加载失败（EMBEDDED 兜底）必现
  /^Fetch API cannot load file:/, // 同上：file:// 协议 fetch 不受支持（离线形态环境伪影）
];
function judgeV1(probe) {
  const errors = probe.pageErrors || [];
  const consoleErrors = (probe.consoleErrors || []).filter((t) => !BENIGN_CONSOLE_RES.some((rx) => rx.test(t)));
  if (errors.length) {
    return makeVerdict('fail', 'pageerror', `n=${errors.length} ${errors[0]}`);
  }
  if (consoleErrors.length) {
    return makeVerdict('fail', 'console-error', `n=${consoleErrors.length} ${consoleErrors[0]}`);
  }
  return makeVerdict('ok', 'no-pageerror', 'n=0');
}

/** V2：视图非空（图元 / 2D 画布像素 / Three 场景对象 / 表格行 / DOM 数据项）。 */
function judgeV2(probe, th) {
  const chart = probe.chart || {};
  const shapes = chart.shapes || 0;
  const painted = chart.canvasPainted || 0;
  const webgl = chart.webglCanvases || 0;
  const rows = chart.tableRows || 0;
  const domItems = chart.domItems || 0;
  const three = probe.three || null;
  const threeObjs = three && typeof three.sceneChildren === 'number' ? three.sceneChildren : null;
  const measured = `shapes=${shapes} rows=${rows} domItems=${domItems} painted=${painted} containers=${chart.containers || 0}`;

  if (shapes >= th.v2MinShapes || painted > 0 || (threeObjs !== null && threeObjs > 0)) {
    return makeVerdict('ok', 'view-nonempty', measured + ` scene=${threeObjs === null ? '-' : threeObjs}`);
  }
  if (rows > 0) return makeVerdict('ok', 'table-nonempty', measured);
  if (domItems >= th.v2MinDomItems) return makeVerdict('ok', 'dom-items-nonempty', measured + ` where=${chart.domItemsWhere || '-'}`);
  if (webgl > 0) return makeVerdict('ok', 'webgl-canvas-sized-degraded', measured + ` webgl=${webgl}`);
  if (threeObjs === 0) return makeVerdict('fail', 'empty-3d-scene', measured);

  const vi = probe.viewIntent || {};
  if (!vi.chart && !vi.table) return makeVerdict('na', 'no-view-intent', measured);
  if (vi.interactive && (probe.dataSource || {}).kind === 'none') return makeVerdict('na', 'interactive-input-page', measured);
  return makeVerdict('fail', 'empty-view', measured);
}

/** V3：数据量级自洽（依赖 V2 结果）。 */
function judgeV3(probe, th, v2Verdict) {
  const ds = probe.dataSource || { kind: 'none', arrays: [], scalars: [] };
  const chart = probe.chart || {};
  const shapes = chart.shapes || 0;
  const domItems = chart.domItems || 0;
  const pathPts = chart.pathPoints || 0;
  const three = probe.three || null;
  const threeObjs = three && typeof three.sceneChildren === 'number' ? three.sceneChildren : null;
  const arrays = (ds.arrays || []).filter((a) => a && a.len >= 2);
  const eff = Math.max(shapes, domItems, probe.family === '3d' && threeObjs !== null ? threeObjs : 0);

  let best = { path: '-', len: 0, r: 0 };
  for (const a of arrays) {
    const r = Math.max(eff / a.len, pathPts / a.len);
    if (r > best.r) best = { path: a.path, len: a.len, r };
  }
  const metricBase = `N=${ds.maxArrayLen || 0} best=${best.path} L=${best.len} shapes=${eff} pathPts=${pathPts} domItems=${domItems}`;

  if (v2Verdict.status !== 'ok') return makeVerdict('na', 'no-rendered-view', metricBase);
  if (ds.kind === 'none' || !arrays.length) return makeVerdict('na', 'no-data-source', metricBase);
  if (probe.family === '3d' && threeObjs === null && shapes === 0) return makeVerdict('na', '3d-family-uncountable', metricBase);
  if (probe.family === 'canvas2d' && shapes === 0 && domItems < th.v2MinDomItems) return makeVerdict('na', 'canvas-family-uncountable', metricBase);
  if ((ds.maxArrayLen || 0) < th.v3MinDataN) return makeVerdict('na', 'small-data', metricBase);

  const measured = `N=${ds.maxArrayLen} best=${best.path}:${best.len} r=${best.r.toFixed(2)} shapes=${eff} pathPts=${pathPts} domItems=${domItems}`;
  return best.r >= th.v3Ratio
    ? makeVerdict('ok', 'magnitude-consistent', measured)
    : makeVerdict('fail', 'data-element-mismatch', measured);
}

/** 在标量中查找与 KPI 匹配的可复算项。 */
function findKpiMatch(kpi, scalars) {
  for (const scalar of scalars) {
    for (const k of kpi) {
      if (numEq(scalar.value, k.num, k.raw + ' ' + k.text)) {
        return { expr: scalar.expr, value: scalar.value, dom: k.text };
      }
    }
  }
  return null;
}

/** 查找近失配（与计数型标量差 < nearMissPct 但不相等）。 */
function findNearMiss(kpi, countScalars, nearMissPct) {
  for (const scalar of countScalars) {
    for (const k of kpi) {
      const delta = Math.abs(scalar.value - k.num);
      if (delta > 0 && delta / Math.max(scalar.value, 1) <= nearMissPct && delta >= 1) {
        return { expr: scalar.expr, value: scalar.value, dom: k.text };
      }
    }
  }
  return null;
}

/** V4：KPI 可复算。 */
function judgeV4(probe, th) {
  const kpi = probe.kpi || [];
  const ds = probe.dataSource || { kind: 'none', arrays: [], scalars: [] };
  const scalars = ds.scalars || [];
  if (!kpi.length) return makeVerdict('na', 'no-kpi', 'kpi=0');
  if (ds.kind === 'none') return makeVerdict('na', 'no-data-source', `kpi=${kpi.length}`);
  if (!scalars.length) return makeVerdict('na', 'no-scalar-derivable', `kpi=${kpi.length} scalars=0`);

  const match = findKpiMatch(kpi, scalars);
  if (match) {
    return makeVerdict('ok', 'kpi-recomputable', `kpi=${kpi.length} matched=${match.expr}=${match.value} ↔ ${match.dom}`);
  }

  const countScalars = scalars.filter(
    (c) => /\.length$|\.count\(|\.uniq\(/.test(c.expr) && isFinite(c.value) && c.value >= 20
  );
  const near = findNearMiss(kpi, countScalars, th.v4NearMissPct);
  if (near) {
    return makeVerdict(
      'fail',
      'kpi-near-miss',
      `kpi=${kpi.length} data=${near.expr}=${near.value} dom=${near.dom}（差 <${(th.v4NearMissPct * 100).toFixed(0)}% 但不相等）`
    );
  }

  return makeVerdict(
    'na',
    'kpi-unmatched',
    `kpi=${kpi.length} scalars=${scalars.length} countScalars=${countScalars.length} sample=${kpi.slice(0, 4).map((k) => k.text).join(',')}`
  );
}

/** V5：数据源四要素（第 28 门禁口径·缺失计缺口不 FAIL）。 */
function judgeV5(probe) {
  const cit = probe.citability;
  if (!cit) return makeVerdict('na', 'citability-unavailable', '-');
  const missing = ['C1', 'C2', 'C3', 'C4'].filter((c) => cit[c] && cit[c].status === 'missing');
  const measured = ['C1', 'C2', 'C3', 'C4'].map((c) => c + '=' + ((cit[c] && cit[c].status) || '?')).join(' ');
  return missing.length
    ? makeVerdict('na', 'gap:' + missing.join(','), measured)
    : makeVerdict('ok', 'source-four-elements', measured);
}

/**
 * 判据纯函数：输入探针 payload，输出 {V1..V5,PROBE} 判定。
 * 每条判据附「为什么这是数据正确性」的理由码（reason）。
 */
function judgeProbe(probe, thresholds) {
  const th = Object.assign({}, TH, thresholds || {});
  const verdicts = {};

  if (probe.probeError) {
    const fail = makeVerdict('fail', 'probe-error', probe.probeError);
    verdicts.PROBE = fail;
    for (const item of CRITERIA) verdicts[item] = fail;
    // W1367：透传 probeRetried（重试后仍失败 ⇒ 汇总行标注「重试后仍失败」）
    return { page: probe.page, family: probe.family || 'unknown', verdicts, probeRetried: probe.probeRetried };
  }

  const stability = probe.stability || {};
  // W1155（深度审计 #12）：stability.stable === false（DOM 未收敛）原实现只改 reason
  // 仍判 ok ⇒ 不稳定页按**中途值**比对。改 fail（超时未收敛=证据不可信）。
  verdicts.PROBE = makeVerdict(
    stability.stable === false ? 'fail' : 'ok',
    stability.stable === false ? 'dom-unstable' : 'probe-ok',
    `ms=${(probe.timing && probe.timing.ms) || 0} stable=${stability.stable !== false} samples=${stability.samples || 0}`
  );
  verdicts.V1 = judgeV1(probe);
  verdicts.V2 = judgeV2(probe, th);
  verdicts.V3 = judgeV3(probe, th, verdicts.V2);
  verdicts.V4 = judgeV4(probe, th);
  verdicts.V5 = judgeV5(probe);

  return { page: probe.page, family: probe.family || 'unknown', verdicts };
}

/** 基线比较（纯函数）：返回 {rows, newFail, frozen, tighten, exit}。 */
function compareBaseline(judged, baseMap, thresholds) {
  const th = Object.assign({}, TH, thresholds || {});
  const rows = [];
  for (const j of judged) {
    for (const item of ITEMS) {
      const cur = j.verdicts[item] || { status: 'fail', reason: 'missing-verdict', measured: '-' };
      const key = j.page + '|' + item;
      const prev = baseMap[key] || null;
      let kind = 'ok';
      if (cur.status === 'fail') {
        if (!prev) kind = 'new';
        else if (prev.status === 'fail') kind = 'frozen';
        else kind = 'regress';
      } else if (cur.status === 'ok' && prev && prev.status !== 'ok') {
        kind = 'tighten';
      } else if (cur.status === 'na' && prev && prev.status === 'fail') {
        kind = 'tighten';
      }
      // 恶化：冻结缺口图元数跌破基线 50%（防「已坏页面继续坏下去」静默）
      if (kind === 'frozen' && (item === 'V2' || item === 'V3')) {
        const a = Number((prev.measured.match(/shapes=(\d+)/) || [])[1]);
        const b = Number((cur.measured.match(/shapes=(\d+)/) || [])[1]);
        if (isFinite(a) && isFinite(b) && a >= 4 && b < a * th.v3WorsenFactor) kind = 'worsen';
      }
      rows.push({
        page: j.page,
        item,
        kind,
        prev: prev ? prev.status + ':' + prev.reason : '-',
        cur: cur.status + ':' + cur.reason,
        measured: cur.measured,
      });
    }
  }
  const newFail = rows.filter((r) => r.kind === 'new' || r.kind === 'regress' || r.kind === 'worsen');
  const frozen = rows.filter((r) => r.kind === 'frozen');
  const tighten = rows.filter((r) => r.kind === 'tighten');
  return { rows, newFail, frozen, tighten, exit: newFail.length ? 1 : 0 };
}

// ---------------- 基线 ----------------
function parseBaseline(raw) {
  const map = {};
  const problems = [];
  for (const line of String(raw || '').split(/\r?\n/)) {
    const s = line.trim();
    if (!s || s.startsWith('#')) continue;
    const bits = s.split('|');
    if (bits.length < 4) {
      problems.push('列数 < 4: ' + s.slice(0, 80));
      continue;
    }
    const [page, item, measured, statusField] = bits;
    if (!ITEMS.includes(item)) {
      problems.push('未知判据: ' + item);
      continue;
    }
    const key = page + '|' + item;
    if (map[key]) problems.push('重复行: ' + key);
    const m = statusField.match(/^(ok|fail|na)(?::(.*))?$/);
    if (!m) {
      problems.push('状态非法: ' + statusField);
      continue;
    }
    map[key] = { page, item, measured, status: m[1], reason: m[2] || '' };
  }
  return { map, problems };
}

function baselineLines(judged, snapshot, census) {
  const lines = [
    '# 第 43 门禁 · 可视化数据断言基线（W753 建立·存量缺口冻结）',
    `# 生成：${snapshot} · 页数 ${judged.length} · 每页 ${ITEMS.length} 项 = ${judged.length * ITEMS.length} 行`,
    '# 生成命令：node scripts/check_chart_values.js --generate-baseline',
    '# 格式：page|item|measured|status    status ∈ ok | fail:<reason> | na:<reason>（na = 判据对该页不适用/缺覆盖，计入缺口报告）',
    '# 语义：违规集合单调不增——本文件内 fail 为冻结存量（WARN 冻结·不算 FAIL）；',
    '#       基线外新增/回归 = FAIL 阻断；冻结项图元数跌破基线 50% = 恶化 FAIL；',
    '#       fail→ok 或 fail→na = 可收紧（提示删/改行）；基线文件缺失 = 拒绝通过（fail-closed）。',
    '# 判据口径：V1 无 pageerror / V2 图表容器非空 / V3 数据量级自洽 / V4 KPI 可复算 / V5 数据源四要素（第 28 门禁口径·缺口）',
    `# 阈值：v3MinDataN=${TH.v3MinDataN} v3Ratio=${TH.v3Ratio} chartMin=${TH.chartMinW}x${TH.chartMinH} worsenFactor=${TH.v3WorsenFactor}`,
    `# 普查分布：${census}`,
  ];
  for (const j of judged.slice().sort((a, b) => a.page.localeCompare(b.page))) {
    for (const item of ITEMS) {
      const cur = j.verdicts[item] || { status: 'fail', reason: 'missing-verdict', measured: '-' };
      const status = cur.status === 'ok' ? 'ok' : cur.status + ':' + cur.reason;
      lines.push([j.page, item, cur.measured, status].join('|'));
    }
  }
  return lines;
}

// ---------------- 第 28 门禁口径复用（V5） ----------------
// W1014：resolvePython 提取到 scripts/lib/py_launch.js（同一判据禁两处实现·与
// batch_screenshots.js 共用候选表）；此处只调用不重写。
const { resolvePython } = require('./lib/py_launch');

function loadCitability() {
  const py = resolvePython();
  if (!py) return { detail: null, why: 'python-not-found' };
  const tmp = path.join(os.tmpdir(), 'w753-citability-' + process.pid + '.json');
  try {
    execFileSync(py.cmd, py.args.concat([path.join(__dirname, 'check_citability.py'), '--json', tmp]), {
      cwd: ROOT,
      stdio: 'pipe',
      timeout: 120000,
    });
    const j = JSON.parse(readText(tmp));
    fs.unlinkSync(tmp);
    return { detail: j.detail || {}, why: 'ok' };
  } catch (e) {
    try {
      if (fs.existsSync(tmp)) fs.unlinkSync(tmp);
    } catch {}
    return { detail: null, why: 'citability-run-failed: ' + String((e && e.message) || e).slice(0, 120) };
  }
}

function attachCitability(probes, cit) {
  if (!cit || !cit.detail) return cit && cit.why ? cit : { why: 'citability-unavailable' };
  for (const p of probes) {
    const d = cit.detail[p.page];
    if (!d) continue;
    p.citability = d.items;
  }
  return { why: 'ok' };
}

// ---------------- 运行（浏览器） ----------------
async function runProbes(pages, cfg) {
  const browser = await launchHeadlessBrowser();
  const t0 = nowMs();
  let completed = 0;
  const probes = await runWorkerPool(pages, cfg.workers, async (relPath) => {
    let p;
    try {
      p = await probePage(browser, relPath, cfg);
      if (p && p.probeError && isTransientProbeError(p.probeError)) {
        // W1367 抗抖动：瞬态超时**整页重试一次**（判定强度不降级——重试仍失败照记 probe_error）
        let p2 = null;
        try {
          p2 = await probePage(browser, relPath, cfg);
        } catch (e2) {
          p2 = { probeError: String((e2 && e2.message) || e2).slice(0, 200) };
        }
        p.probeRetried = 1;
        if (p2 && !p2.probeError) {
          p2.probeRetried = 1;
          p = p2;
        } else if (p2 && p2.probeError) {
          p.probeError = p2.probeError;
        }
      }
    } catch (e) {
      p = {
        page: relPath,
        probeError: String((e && e.message) || e).slice(0, 200),
        pageErrors: [],
        consoleErrors: [],
        kpi: [],
        chart: {},
        dataSource: { kind: 'none', arrays: [], scalars: [] },
        family: 'unknown',
        stability: {},
      };
    }
    completed++;
    if (cfg.verbose) {
      console.log(
        `  ${completed}/${pages.length} ${p.page} ${p.family} ` +
          `shapes=${(p.chart && p.chart.shapes) || 0} N=${(p.dataSource && p.dataSource.maxArrayLen) || 0}` +
          `${p.probeError ? ' PROBE_ERROR' : ''}`
      );
    }
    return p;
  });
  await browser.close();
  return { probes, elapsed: (nowMs() - t0) / 1000 };
}

function percentile(sorted, p) {
  if (!sorted.length) return null;
  const i = Math.min(sorted.length - 1, Math.max(0, Math.round((p / 100) * (sorted.length - 1))));
  return sorted[i];
}

function calibration(probes) {
  const fams = {};
  const ratios = [];
  let withData = 0;
  let shapesPositive = 0;
  for (const p of probes) {
    fams[p.family] = (fams[p.family] || 0) + 1;
    if (p.dataSource && p.dataSource.maxArrayLen >= TH.v3MinDataN) withData++;
    const shapes = (p.chart && p.chart.shapes) || 0;
    if (shapes > 0) shapesPositive++;
    const arrays = ((p.dataSource && p.dataSource.arrays) || []).filter((a) => a.len >= 2);
    const eff = Math.max(shapes, (p.chart && p.chart.domItems) || 0);
    let best = 0;
    for (const a of arrays) {
      best = Math.max(best, eff / a.len, ((p.chart && p.chart.pathPoints) || 0) / a.len);
    }
    if (arrays.length && p.dataSource.maxArrayLen >= TH.v3MinDataN) ratios.push(Number(best.toFixed(3)));
  }
  const sorted = ratios.slice().sort((a, b) => a - b);
  return {
    families: fams,
    pages_with_data: withData,
    pages_shapes_positive: shapesPositive,
    ratio_n: sorted.length,
    ratio_percentiles: {
      p00: percentile(sorted, 0),
      p05: percentile(sorted, 5),
      p10: percentile(sorted, 10),
      p25: percentile(sorted, 25),
      p50: percentile(sorted, 50),
      p90: percentile(sorted, 90),
    },
    ratio_values: sorted,
  };
}

function countBy(arr, key) {
  const out = {};
  for (const x of arr) out[x[key]] = (out[x[key]] || 0) + 1;
  return out;
}

function coverageGaps(judged) {
  const gaps = [];
  for (const j of judged) {
    for (const item of CRITERIA) {
      const cur = j.verdicts[item];
      if (cur.status === 'na') gaps.push({ page: j.page, item, reason: cur.reason, measured: cur.measured });
    }
  }
  return gaps;
}

function printSummary(judged, cmp, cfg, elapsed, mode, probes) {
  const tally = {};
  for (const item of ITEMS) tally[item] = { ok: 0, fail: 0, na: 0 };
  for (const j of judged) for (const item of ITEMS) tally[item][j.verdicts[item].status]++;
  const probeErr = judged.filter((j) => j.verdicts.PROBE.status === 'fail');
  let nFail =
    mode === 'gate'
      ? cmp.newFail.length
      : judged.filter((j) => CRITERIA.some((c) => j.verdicts[c].status === 'fail')).length;

  console.log(
    `扫描 ${judged.length} 页 · 基线外 FAIL ${cmp ? cmp.newFail.length : '-'} · 冻结存量 ${cmp ? cmp.frozen.length : '-'} · ` +
      `可收紧 ${cmp ? cmp.tighten.length : '-'} · probe_error ${probeErr.length} 页 · ${elapsed.toFixed(1)}s · workers=${cfg.workers || ''}`
  );
  console.log('判据分布：' + ITEMS.map((i) => `${i} ok=${tally[i].ok}/fail=${tally[i].fail}/na=${tally[i].na}`).join(' · '));
  // W1436：3D 页首帧埋点回读（仅报告·不参与判定）——让 TBT 这类机器相关指标在门禁报告里留读数
  const perfRows = (probes || [])
    .filter((p) => p.rel3dPerf)
    .map((p) => `${p.page}（nodes=${p.rel3dPerf.nodes} links=${p.rel3dPerf.links} init=${p.rel3dPerf.initMs}ms firstFrame=${p.rel3dPerf.firstFrameMs}ms）`);
  if (perfRows.length) console.log('3D 首帧埋点：' + perfRows.join(' · '));
  // W1053 G-03 → W1054 清偿：na 影子报数分层——「结构性不适用」（页面形态决定·no-view-intent/
  // no-rendered-view/no-kpi/small-data）不计入收紧口径；「真覆盖缺口」（数据在场但判据抓不到·
  // no-data-source/kpi-unmatched/interactive-input-page）才是收紧对象（方案阈值 2 页 FAIL）。
  // W1055 清偿终审定谳（逐页取证·character-sentiment-arc 双跑）：kpi-unmatched 页的 KPI 为
  // 上游统计值/静态文案（3521 引语数 vs 页面 10 回聚合摘要——数据链不含全量），静态复算判据
  // 对「上游聚合型 KPI」不适用 ⇒ 结构性；真缺陷形态 = kpi-near-miss（FAIL 态·差 <5% 但不等）另有判定。
  const STRUCTURAL_NA = new Set(['no-view-intent', 'no-rendered-view', 'no-kpi', 'small-data', 'kpi-unmatched']);
  // W1055 清偿第二轮：运行时构建数据 / fetch 型 / 运行时测量 KPI 的页面，静态框架内不可复算
  // ⇒ 结构性不适用（逐页取证实证：cols=[] 运行时填充、FALLBACK=picker 配置、KPI=count-up/
  // 渲染耗时测量）——判定 = 相关 na 理由 且 页面无可提取字面量 或 字面量求值后无有效数据。
  const RUNTIME_BOUND = new Set(['no-data-source', 'kpi-unmatched']);
  const noLiteral = new Set(judged.filter((j) => {
    const v3 = j.verdicts.V3, v4 = j.verdicts.V4;
    if (!RUNTIME_BOUND.has(v3.reason) && !RUNTIME_BOUND.has(v4.reason)) return false;
    let html = '';
    try { html = fs.readFileSync(path.join(ROOT, j.page), 'utf-8'); } catch { return true; }
    const names = discoverDataNames(html);
    const usable = names.some((n) => {
      const lit = extractLiteralSource(html, n);
      if (!lit) return false;
      try {
        const v = new Function('return(' + lit + ')')();
        if (!v || typeof v !== 'object') return false;
        // 有效数据 = 对象记录数组（图元数据源）——色表/标签等纯短字符串数组（图例色表
        // colors=['#…']·运行时空容器 cols=[]）不算（W1055 逐页取证的误命中形态）
        const isRecArr = (x) => Array.isArray(x) && x.length >= 2 &&
          x.some((e) => e && typeof e === 'object');
        const pools = Array.isArray(v) ? [v] : Object.values(v);
        return pools.some(isRecArr);
      } catch { return false; }
    });
    return !usable;
  }).map((j) => j.page));
  for (const item of ['V3', 'V4']) {
    const nas = judged.filter((j) => j.verdicts[item].status === 'na');
    if (!nas.length) continue;
    const byReason = countBy(nas.map((j) => ({ reason: j.verdicts[item].reason })), 'reason');
    const gap = nas.filter((j) => !STRUCTURAL_NA.has(j.verdicts[item].reason) &&
      !noLiteral.has(j.page));
    const structural = nas.length - gap.length;
    console.log(`影子报数 ${item} na=${nas.length}（结构性 ${structural} · 缺口 ${gap.length}）：` +
      Object.entries(byReason).map(([k, v]) => `${k}=${v}`).join(' '));
    if (gap.length) {
      console.log('  缺口页：' + gap.map((j) => j.page).slice(0, 20).join(', '));
      // W1055 收紧升格（W1046 方案 G-03）：真覆盖缺口 >0 即 FAIL（结构性不适用不拦）——
      // 影子第 1/2 批（W1053/W1054）报数背书后本轮清偿归零，升格即绿。
      nFail += gap.length;
    }
  }
  for (const r of (cmp ? cmp.newFail : []).slice(0, 40)) {
    console.log(`FAIL ${r.page} :: ${r.item} ${r.cur} (${r.kind}) ${r.measured}`);
  }
  if (probeErr.length) {
    // W1367：失败页名与「重试后仍失败」标记同列一行（verify 第 43 槽回显 stdout 末 6 行⇒ 可被 CI 日志取到）
    const names = probeErr.map((j) => j.page + (j.probeRetried ? '(重试后仍失败)' : ''));
    const shown = names.slice(0, 30);
    console.log('probe_error 页：' + shown.join(', ') + (names.length > shown.length ? ` …共 ${names.length} 页` : ''));
  }
  console.log(gateSummaryLine(GATE_NAME, nFail));
  return nFail; // W1155（深度审计 #12）：把含覆盖缺口的总 FAIL 数交回 main 供退出码判定
}

// ---------------- 自检（注入式·无浏览器） ----------------
function makeProbe(o) {
  const base = {
    page: 'site/data/_selftest.html',
    family: 'bar',
    probeError: null,
    dataSource: {
      kind: 'embedded',
      name: 'EMBEDDED_DATA',
      maxArrayLen: 100,
      arrays: [{ path: '$', len: 100 }],
      scalars: [{ expr: '$.length', value: 100 }],
    },
    chart: { svg: 1, canvas: 0, containers: 1, shapes: 100, pathPoints: 0, canvasPainted: 0, webglCanvases: 0 },
    three: null,
    kpi: [{ text: '100', raw: '100', src: 'kpi-value', num: 100 }],
    stability: { stable: true, samples: 3, ms: 400 },
    viewIntent: { chart: true, table: false },
    pageErrors: [],
    consoleErrors: [],
    citability: { C1: { status: 'ok' }, C2: { status: 'ok' }, C3: { status: 'ok' }, C4: { status: 'ok' } },
    timing: { ms: 800 },
  };
  return Object.assign(base, o || {});
}

function buildSelfTestCases() {
  const emptyChart = { svg: 1, canvas: 0, containers: 1, shapes: 0, pathPoints: 0, canvasPainted: 0, webglCanvases: 0 };
  return [
    { name: 'T1 干净页放行（四判据全 ok）', probes: [makeProbe()], baseline: [], expectNoFail: true },
    { name: 'T2 空图必红（V2 图表零图元）', probes: [makeProbe({ chart: emptyChart })], baseline: [], expectFail: ['V2'] },
    {
      name: 'T3 错值必红（V4 KPI 与可复算计数差 1% 而不等 = 近失配）',
      probes: [
        makeProbe({
          dataSource: {
            kind: 'embedded',
            name: 'EMBEDDED_DATA',
            maxArrayLen: 100,
            arrays: [{ path: '$', len: 100 }],
            scalars: [{ expr: '$.length', value: 100 }],
          },
          kpi: [{ text: '99', raw: '99', src: 'kpi-value', num: 99 }],
        }),
      ],
      baseline: [],
      expectFail: ['V4'],
    },
    { name: 'T4 探针异常必红（probe-error → PROBE + V1-V5）', probes: [makeProbe({ probeError: 'probe-timeout 25000ms' })], baseline: [], expectFail: ['PROBE', 'V1', 'V3'] },
    {
      name: 'T5 基线内不红（冻结缺口不算 FAIL）',
      probes: [makeProbe({ chart: emptyChart })],
      baseline: [
        'site/data/_selftest.html|V2|shapes=0 painted=0 containers=1|fail:empty-chart',
        'site/data/_selftest.html|V3|N=100 best=$:100 r=0.00 shapes=0 pathPts=0|fail:data-element-mismatch',
      ],
      expectExit: 0,
    },
    { name: 'T6 基线外新增必红（同页同判据不在基线内）', probes: [makeProbe({ chart: emptyChart })], baseline: [], expectExit: 1 },
    {
      name: 'T7 量级错配必红（V3 数据 100 而图元 3）',
      probes: [
        makeProbe({
          chart: { svg: 1, canvas: 0, containers: 1, shapes: 3, pathPoints: 0, canvasPainted: 0, webglCanvases: 0 },
          kpi: [{ text: '100', raw: '100', src: 'kpi-value', num: 100 }],
        }),
      ],
      baseline: [],
      expectFail: ['V3'],
    },
    {
      name: 'T8 V5 缺口记 na（第 28 门禁口径缺失非 FAIL）',
      probes: [makeProbe({ citability: { C1: { status: 'ok' }, C2: { status: 'missing' }, C3: { status: 'ok' }, C4: { status: 'missing' } } })],
      baseline: [],
      expectNa: ['V5'],
      expectExit: 0,
    },
    {
      name: 'T9 数据源缺失记 na 而非假绿（V3/V4 覆盖缺口）',
      probes: [makeProbe({ dataSource: { kind: 'none', maxArrayLen: 0, arrays: [], scalars: [] } })],
      baseline: [],
      expectNa: ['V3', 'V4'],
      expectExit: 0,
    },
    {
      name: 'T10 冻结项恶化必红（图元数跌破基线 50%）',
      probes: [makeProbe({ chart: { svg: 1, canvas: 0, containers: 1, shapes: 1, pathPoints: 0, canvasPainted: 0, webglCanvases: 0 } })],
      baseline: ['site/data/_selftest.html|V3|N=100 best=$:100 r=0.01 shapes=20 pathPts=0|fail:data-element-mismatch'],
      expectExit: 1,
    },
    {
      name: 'T11 无视图意图页记 na（结构页/搜索页不假红）',
      probes: [
        makeProbe({
          chart: { svg: 0, canvas: 0, containers: 0, shapes: 0, pathPoints: 0, canvasPainted: 0, webglCanvases: 0, tableRows: 0, domItems: 0 },
          viewIntent: { chart: false, table: false },
          dataSource: { kind: 'none', maxArrayLen: 0, arrays: [], scalars: [] },
        }),
      ],
      baseline: [],
      expectNa: ['V2', 'V3'],
      expectExit: 0,
    },
    {
      name: 'T12 KPI 完全无法复算记 na + 缺口（不假绿也不假红）',
      probes: [makeProbe({ kpi: [{ text: '777777', raw: '777777', src: 'kpi-value', num: 777777 }] })],
      baseline: [],
      expectNa: ['V4'],
      expectExit: 0,
    },
    {
      // W1367：瞬态判定锁——超时类可重试，真缺陷（pageerror/console-error）不重试
      name: 'T13 瞬态判定：仅超时类可重试（真缺陷不重试）',
      probes: [makeProbe()],
      baseline: [],
      expectNoFail: true,
      expectTransient: [
        ['probe-timeout 40000ms', true],
        ['Timeout 25000ms exceeded', true],
        ['pageerror: TypeError: x is not a function', false],
        ['console-error: boom', false],
      ],
    },
  ];
}

function runSelfTest() {
  const cases = buildSelfTestCases();
  let pass = 0;
  for (const c of cases) {
    const judged = c.probes.map((p) => judgeProbe(p, null));
    const { map, problems } = parseBaseline((c.baseline || []).join('\n'));
    const cmp = compareBaseline(judged, map, null);
    let ok = true;
    const detail = [];
    if (problems.length) {
      ok = false;
      detail.push('基线解析问题: ' + problems.join(';'));
    }
    for (const it of c.expectFail || []) {
      const cur = judged[0].verdicts[it];
      if (!cur || cur.status !== 'fail') {
        ok = false;
        detail.push(`${it} 期望 fail 实为 ${cur ? cur.status : 'missing'}`);
      }
    }
    for (const it of c.expectNa || []) {
      const cur = judged[0].verdicts[it];
      if (!cur || cur.status !== 'na') {
        ok = false;
        detail.push(`${it} 期望 na 实为 ${cur ? cur.status : 'missing'}`);
      }
    }
    if (c.expectNoFail) {
      const bad = CRITERIA.filter((it) => judged[0].verdicts[it].status !== 'ok');
      if (bad.length || judged[0].verdicts.PROBE.status !== 'ok') {
        ok = false;
        detail.push('期望全 ok 实为 ' + bad.concat(judged[0].verdicts.PROBE.status !== 'ok' ? ['PROBE'] : []).join(','));
      }
    }
    // W1367：瞬态判定断言（超时类 ⇒ 可重试；真缺陷 ⇒ 不重试）
    for (const [msg, want] of c.expectTransient || []) {
      const got = isTransientProbeError(msg);
      if (got !== want) {
        ok = false;
        detail.push(`瞬态判定(${msg}) 期望 ${want} 实为 ${got}`);
      }
    }
    if (c.expectExit !== undefined && cmp.exit !== c.expectExit) {
      ok = false;
      detail.push(`期望 exit ${c.expectExit} 实为 ${cmp.exit}（newFail=${cmp.newFail.length} frozen=${cmp.frozen.length}）`);
    }
    if (ok) pass++;
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${c.name}${detail.length ? ' :: ' + detail.join(' | ') : ''}`);
  }
  // T14（W1436）：报告投影必须保留 rel3dPerf——防「已写入报告」再次变成假话
  const proj = projectPage(
    { family: 'three', verdicts: { PROBE: { status: 'ok' }, V1: { status: 'ok' }, V2: { status: 'ok' }, V3: { status: 'ok' }, V4: { status: 'ok' }, V5: { status: 'ok' } } },
    { rel3dPerf: { nodes: 22, links: 32, initMs: 72, firstFrameMs: 131 } }
  );
  const t14ok = !!(proj.rel3dPerf && proj.rel3dPerf.nodes === 22 && proj.rel3dPerf.firstFrameMs === 131);
  if (t14ok) pass++;
  console.log(`${t14ok ? 'PASS' : 'FAIL'}  T14 报告投影保留 rel3dPerf`);
  // W1554：decideStability 采样饥饿根修的纯函数自检（正样本真过、反样本真判不稳）
  const stabilityCases = [
    { name: 'S1 常规连续 3 次同签名放行', trace: [{ t: 0, sig: '10' }, { t: 200, sig: '10' }, { t: 400, sig: '10' }], want: true, reason: 'consecutive' },
    { name: 'S2 慢 IPC 2 样本但首尾观测满 3s 且零差异放行', trace: [{ t: 0, sig: '42' }, { t: 3350, sig: '42' }], want: true, reason: 'steady-span-starved' },
    { name: 'S3 观测跨度不足预算（2s < 3s）仍判不稳', trace: [{ t: 0, sig: '42' }, { t: 2000, sig: '42' }], want: false, reason: 'span-below-budget' },
    { name: 'S4 相邻样本 DOM 签名变化仍判不稳', trace: [{ t: 0, sig: '10' }, { t: 3100, sig: '15' }], want: false, reason: 'dom-changed' },
    { name: 'S5 采样过程含 evaluate 失败(null)仍判不稳', trace: [{ t: 0, sig: '10' }, { t: 1500, sig: null }, { t: 3100, sig: '10' }], want: false, reason: 'evaluate-error' },
    { name: 'S6 全程仅 1 个有效样本仍判不稳', trace: [{ t: 0, sig: '10' }, { t: 3200, sig: null }], want: false, reason: 'evaluate-error' },
  ];
  let stPass = 0;
  for (const sc of stabilityCases) {
    const got = decideStability(sc.trace, TH, true);
    const ok = got.stable === sc.want && got.reason === sc.reason;
    if (ok) stPass++;
    console.log(`${ok ? 'PASS' : 'FAIL'}  ${sc.name}${ok ? '' : ` :: got ${JSON.stringify(got)}`}`);
  }
  const total = cases.length + 1 + stabilityCases.length;
  console.log(`---- chart-values self-test：${pass + stPass}/${total} 通过 ----`);
  return pass + stPass === total ? 0 : 1;
}

// ---------------- CLI ----------------
function parseArgs(argv) {
  // 缺省 = gate（fail-closed）：verify_delivery 第 43 槽以 `node check_chart_values.js` 直调，
  // 若缺省走 report（恒 exit 0）将成为「wrapper 假绿」——W753 挂载时实测该槽未带 --gate。
  // W1410：默认 workers 5→8（本地实测 58.9s→46.7s·-21%）。该门禁的耗时主体是每页
  // 「goto → 等 SVG → 等稳定 → 求值」的**等待**而非纯 CPU ⇒ 并发收益在 5 之后仍然线性，
  // 2/3/5/8 四档实测 116.9s / 87.0s / 58.9s / 46.7s。判定强度零变化（同一批断言、同一基线）。
  const cfg = { mode: 'gate', workers: 8, limit: 0, pages: null, json: DEFAULT_REPORT, verbose: false, noCitability: false, scope: 'all' };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--gate') cfg.mode = 'gate';
    else if (a === '--report') cfg.mode = 'report';
    else if (a === '--survey') cfg.mode = 'survey';
    else if (a === '--generate-baseline') cfg.mode = 'generate-baseline';
    else if (a === '--self-test') cfg.mode = 'self-test';
    else if (a === '--judge') cfg.mode = 'judge';
    else if (a === '--verbose') cfg.verbose = true;
    else if (a === '--no-citability') cfg.noCitability = true;
    else if (a === '--limit') cfg.limit = parseInt(argv[++i], 10) || 0;
    else if (a === '--workers') cfg.workers = Math.max(1, Math.min(8, parseInt(argv[++i], 10) || 5));
    else if (a === '--json') {
      cfg.json = argv[++i];
      cfg.jsonExplicit = true;
    } else if (a === '--pages') cfg.pages = String(argv[++i] || '').split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--baseline') cfg.baseline = argv[++i];
    else if (a === '--scope' && argv[i + 1] && ['zh', 'en', 'all'].includes(argv[i + 1])) {
      cfg.scope = argv[++i];
    }
    else if (a === '--judge-file' || a === '--payload') cfg.payload = argv[++i];
    else if (!a.startsWith('--') && cfg.mode === 'judge') cfg.payload = a;
    else if (a === '--help' || a === '-h') cfg.help = true;
  }
  return cfg;
}

function resolvePages(cfg) {
  const all = listPages(cfg.scope);
  if (!cfg.pages) return cfg.limit ? all.slice(0, cfg.limit) : all;
  const want = new Set(
    cfg.pages.map((s) => s.replace(/^site\/(data|en)\//, '').replace(/\.html$/, ''))
  );
  return all.filter((p) => want.has(path.basename(p, '.html')) || cfg.pages.includes(p));
}

function writeJson(p, obj) {
  fs.mkdirSync(path.dirname(p), { recursive: true });
  fs.writeFileSync(p, JSON.stringify(obj, null, 1), 'utf8');
}

/** 基线文件位置（--baseline 可覆盖·测试与并行批次用；默认 scripts/output/chart-values-baseline.txt）。 */
function baselinePath(cfg) {
  return cfg && cfg.baseline ? path.resolve(ROOT, cfg.baseline) : BASELINE;
}

/**
 * W1265（1-1）：分面基线前置校验（fail-closed）。
 * ① 每份基线文件必须存在且可解析；② 扫描面内的每一页都必须在基线里有行
 *    ——缺行 = 该面**尚未建立基线**（例如 EN 面基线没生成）⇒ 拒绝通过而不是跳过。
 * @returns {{ok: true, map: object, problems: string[]} | {ok: false, exitCode: number}}
 */
function validateGateBaselines(files, pages, cfg) {
  const map = {};
  const problems = [];
  for (const f of files) {
    if (!fs.existsSync(f)) {
      console.log(`FAIL 基线缺失：${relativeToRoot(f)} — refuse to pass（先跑 --generate-baseline）`);
      console.log(gateSummaryLine(GATE_NAME, 1));
      return { ok: false, exitCode: 1 };
    }
    const parsed = parseBaseline(readText(f));
    if (parsed.problems.length) {
      for (const s of parsed.problems.slice(0, 10)) console.log('FAIL 基线不可解析：' + s);
      console.log(gateSummaryLine(GATE_NAME, parsed.problems.length));
      return { ok: false, exitCode: 1 };
    }
    Object.assign(map, parsed.map);
  }
  // 覆盖面校验（仅全量扫描时适用：--pages/--limit 的抽样面不在基线里属正常）
  if (cfg && !cfg.pages && !cfg.limit) {
    const covered = new Set(Object.keys(map).map((k) => k.split('|')[0]));
    const missing = pages.filter((p) => !covered.has(p));
    if (missing.length) {
      console.log(
        `FAIL 基线未覆盖 ${missing.length} 页（${missing.slice(0, 5).join(', ')} …）— refuse to pass` +
          `（该扫描面基线缺失·不得静默跳过）`
      );
      console.log(gateSummaryLine(GATE_NAME, 1));
      return { ok: false, exitCode: 1 };
    }
  }
  return { ok: true, map, problems };
}

/**
 * 门禁模式前置校验：基线必须存在且可解析（fail-closed，不浪费一次全量探针）。
 * @returns {{ok: true, map: object, problems: string[]} | {ok: false, exitCode: number}}
 */
function validateGateBaseline(baselineFile) {
  if (!fs.existsSync(baselineFile)) {
    console.log(`FAIL 基线缺失：${relativeToRoot(baselineFile)} — refuse to pass（先跑 --generate-baseline）`);
    console.log(gateSummaryLine(GATE_NAME, 1));
    return { ok: false, exitCode: 1 };
  }
  const parsed = parseBaseline(readText(baselineFile));
  if (parsed.problems.length) {
    for (const s of parsed.problems.slice(0, 10)) console.log('FAIL 基线不可解析：' + s);
    console.log(gateSummaryLine(GATE_NAME, parsed.problems.length));
    return { ok: false, exitCode: 1 };
  }
  return { ok: true, map: parsed.map, problems: [] };
}

/** --judge 模式：从 payload 读取探针，运行纯判据并输出 JSON。 */
function runJudgeMode(cfg) {
  const raw = cfg.payload === '-' ? fs.readFileSync(0, 'utf8') : readText(cfg.payload);
  const payload = JSON.parse(raw);
  const judged = (payload.probes || []).map((p) => judgeProbe(p, payload.thresholds));
  const { map, problems } = parseBaseline(payload.baseline || '');
  const cmp = compareBaseline(judged, map, payload.thresholds);
  console.log(
    JSON.stringify(
      { problems, results: judged, gate: { newFail: cmp.newFail, frozen: cmp.frozen, tighten: cmp.tighten, exit: cmp.exit } },
      null,
      1
    )
  );
  return 0;
}

/** 构建报告对象（report/survey/gate 共用）。 */
function buildReport(cfg, judged, probes, cal, citInfo, baselineFile, cmp, gaps, elapsed, baselineProblems) {
  const report = {
    generated_at: new Date().toISOString(),
    gate: GATE_NAME,
    command:
      'node scripts/check_chart_values.js ' +
      (cfg.mode === 'gate' ? '--gate' : cfg.mode === 'survey' ? '--survey' : '--report'),
    site_pages_total: listPages(cfg.scope).length,
    pages_scanned: judged.length,
    workers: cfg.workers,
    elapsed_s: Number(elapsed.toFixed(1)),
    thresholds: TH,
    calibration: {
      families: cal.families,
      pages_with_data: cal.pages_with_data,
      pages_shapes_positive: cal.pages_shapes_positive,
      ratio_n: cal.ratio_n,
      ratio_percentiles: cal.ratio_percentiles,
    },
    citability: citInfo,
    baseline: { path: relativeToRoot(baselineFile), present: fs.existsSync(baselineFile), problems: baselineProblems },
    gate_detail: cmp
      ? { new_fail: cmp.newFail.slice(0, 200), frozen: cmp.frozen.slice(0, 200), tighten: cmp.tighten.slice(0, 200) }
      : null,
    summary: {
      pages: judged.length,
      probe_error: judged.filter((j) => j.verdicts.PROBE.status === 'fail').length,
      new_fail: cmp ? cmp.newFail.length : 0,
      frozen: cmp ? cmp.frozen.length : 0,
      tighten: cmp ? cmp.tighten.length : 0,
      criteria_tally: ITEMS.reduce((acc, i) => {
        acc[i] = { ok: 0, fail: 0, na: 0 };
        for (const j of judged) acc[i][j.verdicts[i].status]++;
        return acc;
      }, {}),
      coverage_gaps: countBy(gaps, 'item'),
    },
    coverage_gaps: gaps,
    pages: {},
  };
  for (const j of judged) {
    const p = probes.find((x) => x.page === j.page) || {};
    report.pages[j.page] = projectPage(j, p);
  }
  return report;
}

/** 单页报告投影（W1436 抽出：字段白名单可被自测锁定，防「声明已落盘」变成假话）。 */
function projectPage(j, p) {
  return {
      family: j.family,
      verdicts: j.verdicts,
      dataSource: {
        kind: p.dataSource && p.dataSource.kind,
        name: p.dataSource && p.dataSource.name,
        maxArrayLen: p.dataSource && p.dataSource.maxArrayLen,
        arrays: ((p.dataSource && p.dataSource.arrays) || []).slice(0, 30),
        scalars: ((p.dataSource && p.dataSource.scalars) || []).slice(0, 40),
      },
      viewIntent: p.viewIntent,
      chart: p.chart
        ? {
            svg: p.chart.svg,
            canvas: p.chart.canvas,
            containers: p.chart.containers,
            shapes: p.chart.shapes,
            shapesAll: p.chart.shapesAll,
            pathPoints: p.chart.pathPoints,
            canvasPainted: p.chart.canvasPainted,
            webglCanvases: p.chart.webglCanvases,
            tables: p.chart.tables,
            tableRows: p.chart.tableRows,
            domItems: p.chart.domItems,
            domItemsWhere: p.chart.domItemsWhere,
            rect: p.chart.rect,
            circle: p.chart.circle,
            path: p.chart.path,
            line: p.chart.line,
            rectRatio: p.chart.rectRatio,
          }
        : null,
      three: p.three || null,
      kpi: (p.kpi || []).slice(0, 20),
      pageErrors: p.pageErrors || [],
      consoleErrors: (p.consoleErrors || []).slice(0, 5),
      stability: p.stability || null,
      readiness: p.readiness || null,
      timing_ms: (p.timing && p.timing.ms) || 0,
      jsonTargets: p.jsonTargets || [],
      // W1436：3D 首帧埋点落盘（无埋点页为 null；报告是长期观察读数的载体）
      rel3dPerf: p.rel3dPerf || null,
    };
}

function printSurvey(judged, report, cal, gaps) {
  for (const j of judged) {
    const p = report.pages[j.page];
    const ds = p.dataSource || {};
    console.log(
      `${j.page} | ${j.family} | N=${ds.maxArrayLen || 0} ${ds.kind || 'none'} | ` +
        `shapes=${(p.chart && p.chart.shapes) || 0} (all=${(p.chart && p.chart.shapesAll) || 0}) ` +
        `pathPts=${(p.chart && p.chart.pathPoints) || 0} painted=${(p.chart && p.chart.canvasPainted) || 0} ` +
        `containers=${(p.chart && p.chart.containers) || 0} rows=${(p.chart && p.chart.tableRows) || 0} ` +
        `domItems=${(p.chart && p.chart.domItems) || 0} | kpi=${(p.kpi || []).length} | ` +
        `${CRITERIA.map((c) => c + '=' + j.verdicts[c].status).join(' ')}` +
        `${p.pageErrors.length ? ' | PE:' + p.pageErrors[0].slice(0, 60) : ''}`
    );
  }
  console.log('V3 比例（best-fit S/L）分布：' + JSON.stringify(cal.ratio_percentiles) + `  n=${cal.ratio_n}`);
  console.log('族分布：' + JSON.stringify(cal.families));
  console.log('覆盖缺口（na）按判据：' + JSON.stringify(countBy(gaps, 'item')));
}

function printReportOutput(cfg, cal, cmp, baselineFile, baselineMissing, baselineProblems) {
  console.log(`报告已写出：${relativeToRoot(cfg.json)} · 族分布 ${JSON.stringify(cal.families)}`);
  console.log(
    `V3 比例分位：p05=${cal.ratio_percentiles.p05} p10=${cal.ratio_percentiles.p10} ` +
      `p25=${cal.ratio_percentiles.p25} p50=${cal.ratio_percentiles.p50} · n=${cal.ratio_n}`
  );
  for (const l of (cmp ? cmp.tighten : []).slice(0, 20)) {
    console.log(`TIGHTEN 可收紧基线行：${l.page} :: ${l.item}（基线 ${l.prev}）`);
  }
  if (baselineMissing) {
    console.log(`WARN 基线缺失：${relativeToRoot(baselineFile)}（--gate 会拒绝通过·先跑 --generate-baseline）`);
  }
  if (baselineProblems.length) {
    console.log('WARN 基线格式问题：' + baselineProblems.slice(0, 5).join('; '));
  }
}

// ---------------- 主流程 ----------------
async function main() {
  const cfg = parseArgs(process.argv.slice(2));
  if (cfg.help) {
    console.log(readText(__filename).split('\n').filter((l) => l.startsWith(' *   ') || l.startsWith(' * ##')).join('\n'));
    return 0;
  }
  if (cfg.mode === 'self-test') return runSelfTest();
  if (cfg.mode === 'judge') return runJudgeMode(cfg);

  const pages = resolvePages(cfg);
  if (!pages.length) {
    console.log('FAIL 未扫到页面（site/data 与 site/en 下均无匹配页·fail-closed）');
    console.log(gateSummaryLine(GATE_NAME, 1));
    return 1;
  }

  // W1265（1-1）：分面基线——zh 面用 chart-values-baseline.txt·en 面用 chart-values-baseline-en.txt；
  // scope=all 时两份都必须在场且都必须覆盖本扫描面（缺失 = 拒绝通过·不得静默跳过 EN 面）。
  const baselineFiles = baselineFilesFor(cfg.scope, cfg);
  const baselineFile = baselineFiles.join(',');

  // 门禁模式：前置验证基线（fail-closed）
  let baseMap = {};
  let baselineProblems = [];
  let baselineMissing = false;
  if (cfg.mode === 'gate') {
    const check = validateGateBaselines(baselineFiles, pages, cfg);
    if (!check.ok) return check.exitCode;
    baseMap = check.map;
    baselineProblems = check.problems;
  } else if (cfg.mode === 'report' || cfg.mode === 'survey') {
    for (const f of baselineFiles) {
      if (!fs.existsSync(f)) {
        baselineMissing = true;
        continue;
      }
      const parsed = parseBaseline(readText(f));
      baseMap = Object.assign(baseMap, parsed.map);
      baselineProblems = baselineProblems.concat(parsed.problems);
    }
  }

  let cit = { why: 'skipped' };
  if (!cfg.noCitability) {
    cit = loadCitability();
    if (cit.why !== 'ok') {
      console.log(`WARN V5（第 28 门禁口径）不可用：${cit.why}（该判据全页记 na 并计入覆盖缺口）`);
    }
  }

  const { probes, elapsed } = await runProbes(pages, cfg);
  const citInfo = attachCitability(probes, cit);
  const judged = probes.map((p) => judgeProbe(p, null));
  const cal = calibration(probes);
  const cmp = cfg.mode === 'generate-baseline' ? null : compareBaseline(judged, baseMap, null);

  const census =
    `族分布 ${JSON.stringify(cal.families)} · 有数据页 ${cal.pages_with_data}/${probes.length} · ` +
    `V3 比例分位 p05=${cal.ratio_percentiles.p05} p25=${cal.ratio_percentiles.p25} p50=${cal.ratio_percentiles.p50}`;
  const gaps = coverageGaps(judged);

  if (cfg.mode === 'generate-baseline') {
    // W1265（1-1）：分面写基线——zh 面写 chart-values-baseline.txt·en 面写 chart-values-baseline-en.txt
    const byScope = { zh: [], en: [] };
    for (const j of judged) byScope[j.page.startsWith('site/en/') ? 'en' : 'zh'].push(j);
    const written = [];
    for (const [face, file] of [
      ['zh', baselineFilesFor('zh', cfg)[0]],
      ['en', baselineFilesFor('en', cfg)[0]],
    ]) {
      if (!byScope[face].length) continue;
      const lines = baselineLines(byScope[face], new Date().toISOString().slice(0, 10), census);
      fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, lines.join('\n') + '\n', 'utf8');
      written.push(relativeToRoot(file) + '（' + byScope[face].length + ' 页）');
    }
    console.log('基线已生成：' + written.join(' + '));
    const frozenN = judged.reduce(
      (a, j) => a + ITEMS.filter((i) => j.verdicts[i].status === 'fail').length,
      0
    );
    console.log(
      `共 ${judged.length} 页 · ${judged.length * ITEMS.length} 行 · 冻结缺口 ${frozenN} 项 · ${census}`
    );
    console.log('判据缺口（na）：' + JSON.stringify(countBy(gaps, 'item')));
    console.log(gateSummaryLine(GATE_NAME, frozenN));
    return 0;
  }

  const report = buildReport(cfg, judged, probes, cal, citInfo, baselineFile, cmp, gaps, elapsed, baselineProblems);

  if (cfg.mode === 'survey') {
    if (cfg.jsonExplicit) writeJson(cfg.json, report);
    printSurvey(judged, report, cal, gaps);
  } else if (cfg.mode === 'report' || cfg.jsonExplicit) {
    writeJson(cfg.json, report);
    printReportOutput(cfg, cal, cmp, baselineFile, baselineMissing, baselineProblems);
  }

  const nFailTotal = printSummary(judged, cmp, cfg, elapsed, cfg.mode, probes);
  if (cfg.mode === 'gate') {
    // W1155（深度审计 #12）：覆盖缺口 nFail 在 cmp.exit 计算之后累加 ⇒ 缺口不进退出码
    // （汇总行红·gate 绿）。改按最终 nFail（newFail+gap）判退出。
    return nFailTotal > 0 ? 1 : 0;
  }
  return 0;
}

if (require.main === module) {
  main()
    .then((code) => {
      process.exitCode = code || 0;
    })
    .catch((e) => {
      console.error('check_chart_values crashed: ' + ((e && e.stack) || e));
      console.log(gateSummaryLine(GATE_NAME, 1));
      process.exitCode = 1;
    });
}

module.exports = {
  judgeProbe,
  compareBaseline,
  parseBaseline,
  numEq,
  TH,
  ITEMS,
  CRITERIA,
  summarizeData,
  classifyFamily,
  discoverDataNames,
  decideStability,
  waitStable,
};
