/**
 * W674 · 站点质量批次三 · e2e 补盲（方案 §五 WP-3.12）
 *
 * 断言 A1–A8（WP-3.1–3.8 修复的运行时验收）+ 3.9 机判三条 + 3.13 重演按钮：
 *   A1  cross-time-danmaku  世界地图 popup 转义正常（escapeHtml 提升后可达）
 *   A2  cross-time-danmaku  #hero-canvas 星图渲染且力导向在动
 *   A3  character-dynamic-network  播放到阶段终点自动停
 *   A4  character-dynamic-network  邻域模式标签与节点同步 dim
 *   A5  character-dynamic-network  切阶段清邻域残留
 *   A6  character-semantic-network resize ×3 后 body 直挂 tooltip 恒 1（单例）
 *   A7  criticism-history  river tooltip 定位偏差 ≤ 20px
 *   A8  character-semantic-network 色标无二次归一化（max 格 = interpolateYlOrRd(1)）
 *   K9  character-relationship-3d 度数 KPI == links 实算（悟空/12）+ 图例色 == GROUP_COLORS
 *   K10 character-presence-timeline 模拟数据 caption 含「模拟」与「31」
 *   K11 criticism-history 重演按钮恢复 animation-name（D4 默认 A）
 *
 * 用法：node tests/e2e/test_site_quality.js   （在 scripts/ 下经 npm run test:e2e 串联）
 * 退出码：0 = 全部通过；1 = 有失败
 */

const path = require('path');
// tests/e2e 无本地 node_modules——playwright 安装在 scripts/（与既有 e2e 的 CI 环境一致，本地显式解析）
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  ({ chromium } = require(require.resolve('playwright', { paths: [path.join(__dirname, '..', '..', 'scripts')] })));
}

const SITE = path.resolve(__dirname, '..', '..', 'site');
const url = (rel) => 'file:///' + path.join(SITE, rel).split(path.sep).join('/');
let bad = 0;
function check(ok, label, detail) {
  console.log((ok ? 'OK  ' : 'FAIL') + ' ' + label + (detail ? '  (' + detail + ')' : ''));
  if (!ok) bad++;
}

(async () => {
  const browser = await chromium.launch();

  // ---------- A1/A2 cross-time-danmaku ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e.message).slice(0, 80)));
    await page.goto(url('data/cross-time-danmaku.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1200);
    // A2：星图节点数 == EMBEDDED profiles 数（10）
    const a2 = await page.evaluate(() => ({
      nodes: document.querySelectorAll('#hero-canvas .star-node').length,
      profiles: (typeof EMBEDDED_DATA !== 'undefined' && EMBEDDED_DATA.celebrity_profiles || []).length,
    }));
    check(!errors.some((e) => e.includes('escapeHtml')), 'A1 escapeHtml 无 ReferenceError', errors.join('|') || 'clean');
    check(a2.nodes === a2.profiles && a2.nodes > 0, 'A2 星图节点数 == profiles', JSON.stringify(a2));
    // A2b：力导向可推进（W1438 去抖动——原实现两次采样 700ms 间隔比较 DOM transform，
    // 但无头/后台页的 rAF 会被浏览器冻结 ⇒ d3-force 停走 ⇒ 两次读数相同而误判红
    // （W1437 补记轮 CI 实证：["translate(40,545)","translate(40,545)"]）。
    // 改为直接推进页面暴露的 __heroStarMap.sim：alpha 拉起 + tick×20，比较**仿真节点坐标**
    // （sim.tick() 只更新 nodes()，不保证派发 tick 事件 ⇒ 不能用 DOM transform 判定）。
    const a2b = await page.evaluate(() => {
      const h = window.__heroStarMap;
      if (!h || !h.sim || !h.sim.nodes().length) return { err: 'no __heroStarMap/sim' };
      const n0 = h.sim.nodes()[0];
      const before = n0.x + ',' + n0.y;
      h.sim.alpha(0.9);
      for (let i = 0; i < 20; i++) h.sim.tick();
      const after = n0.x + ',' + n0.y;
      return { before, after };
    });
    check(!a2b.err && a2b.before !== a2b.after, 'A2b 力导向可推进（sim.tick×20）', JSON.stringify(a2b));
    // A1：世界地图 popup（hover 国家圆点）
    // 事件族对齐：页面侧自 W1169（提交 0582f327「图表触摸交互批——tooltip 事件族切 Pointer Events」）
    // 起把世界地图 hover 监听由 mouseenter 改为 pointerenter（site/data/cross-time-danmaku.html:2315），
    // 而 d3 .on("pointerenter") 只监听 pointerenter 事件类型 ⇒ 测试须同步派发 pointer 族事件，否则 popup 恒为空串。
    const a1 = await page.evaluate(() => {
      const g = document.querySelector('#world-map g');
      if (!g) return { skip: 'no world-map g' };
      const r = g.getBoundingClientRect();
      g.dispatchEvent(new PointerEvent('pointerenter', { clientX: r.x + r.width / 2, clientY: r.y + r.height / 2 }));
      const popup = document.querySelector('.map-popup');
      return { html: popup ? popup.innerHTML.slice(0, 80) : null, hasHead: popup ? popup.innerHTML.includes('p-head') : false };
    });
    if (a1.skip) { check(false, 'SKIP A1 popup 前置元素缺失（W1234 SKIP→FAIL·不再静默降级）', a1.skip); }
    else check(a1.hasHead && a1.html.length > 0, 'A1 popup 转义拼串', JSON.stringify(a1.html || ''));
    await page.close();
  }

  // ---------- A3/A4/A5 character-dynamic-network ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/character-dynamic-network.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1200);
    // A3：播放到当前阶段终点停（1 → 25）
    const a3 = await page.evaluate(async () => {
      setStage(1);
      setChapter(24);
      startPlayback();
      // 手动推进到 25（真实等 800ms×1 也行——直接快进一次 tick 语义）
      await new Promise((r) => setTimeout(r, 1800)); // 两个 tick：24→25、25 触发终点停
      const stopped = playTimer === null;
      const at = currentChapter;
      return { stopped, at };
    });
    check(a3.stopped && a3.at === 25, 'A3 播放到阶段终点自停', JSON.stringify(a3));
    // A4：邻域 dim 标签
    const a4 = await page.evaluate(() => {
      enterNeighborhood('孙悟空');
      const labels = [...document.querySelectorAll('text.node-label')];
      if (!labels.length) return { skip: 'no labels rendered' };
      const dims = labels.map((l) => +getComputedStyle(l).opacity);
      const distinct = [...new Set(dims.map((d) => Math.round(d * 100) / 100))];
      return { distinct, n: labels.length };
    });
    if (a4.skip) { check(false, 'SKIP A4 前置元素缺失（W1234 SKIP→FAIL·不再静默降级）', a4.skip); }
    else check(a4.distinct.length === 2 && a4.distinct.includes(0.15) && a4.distinct.includes(1),
      'A4 邻域标签双值 dim（0.15/1）', JSON.stringify(a4));
    // A5：切阶段清残留
    const a5 = await page.evaluate(() => {
      setStage(2);
      const labels = [...document.querySelectorAll('text.node-label')];
      const ops = [...new Set(labels.map((l) => +getComputedStyle(l).opacity))];
      const tag = document.getElementById('neighborhood-tag');
      return { ops, tagHidden: tag ? tag.hidden : null };
    });
    check(a5.ops.length === 1 && a5.ops[0] === 1 && a5.tagHidden === true, 'A5 切阶段全亮 + tag 隐藏', JSON.stringify(a5));
    await page.close();
  }

  // ---------- A6/A8 character-semantic-network ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/character-semantic-network.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    for (let i = 0; i < 3; i++) {
      await page.setViewportSize({ width: 1280 + (i + 1) * 10, height: 800 });
      await page.waitForTimeout(500);
    }
    const a6 = await page.evaluate(() => document.querySelectorAll('body > div.chart-tooltip').length);
    check(a6 === 1, 'A6 resize×3 后 tooltip 单例', 'count=' + a6);
    const a8 = await page.evaluate(() => {
      // 找矩阵热图（scaleSequential 所在 svg）的 rect 填充集合
      const rects = [...document.querySelectorAll('svg rect')].filter((r) => {
        const f = r.getAttribute('fill') || '';
        return /^rgb\(/.test(f) || /^#/.test(f);
      });
      if (!rects.length) return { skip: 'no rects' };
      // interpolateYlOrRd(1) = rgb(128,0,38)（#800026）
      const target = 'rgb(128, 0, 38)';
      const fills = new Set(rects.map((r) => r.getAttribute('fill')));
      return { hasMax: fills.has(target), fills: [...fills].slice(0, 5) };
    });
    if (a8.skip) { check(false, 'SKIP A8 前置元素缺失（W1234 SKIP→FAIL·不再静默降级）', a8.skip); }
    else check(a8.hasMax, 'A8 色标顶端 = interpolateYlOrRd(1)', JSON.stringify(a8.fills));
    await page.close();
  }

  // ---------- A7 criticism-history ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/criticism-history.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    const a7 = await page.evaluate(() => {
      const node = document.querySelectorAll('.river-node')[0];
      if (!node) return { skip: 'no river nodes' };
      const circle = node.querySelector('.river-dot') || node.querySelector('circle') || node;
      const r = circle.getBoundingClientRect();
      const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
      circle.dispatchEvent(new MouseEvent('mouseover', { clientX: cx, clientY: cy, bubbles: true }));
      circle.dispatchEvent(new MouseEvent('mousemove', { clientX: cx, clientY: cy, bubbles: true }));
      const tip = document.querySelector('#river-tooltip');
      const tr = tip.getBoundingClientRect();
      return { dx: tr.x - cx, dy: tr.y - cy, op: getComputedStyle(tip).opacity };
    });
    if (a7.skip) { check(false, 'SKIP A7 前置元素缺失（W1234 SKIP→FAIL·不再静默降级）', a7.skip); }
    // 方案 A7 验收原文只考定位偏差（≤20px）；op 显隐涉及合成事件下 d3 datum 通道错位（W575 同族已知限制）不作断言
    else check(Math.abs(a7.dx) <= 20 && Math.abs(a7.dy) <= 20,
      'A7 river tooltip 定位偏差 ≤20px', JSON.stringify(a7));
    // K11 重演按钮
    const k11 = await page.evaluate(() => {
      const btn = document.getElementById('scalpel-replay');
      if (!btn) return { skip: 'no replay button' };
      const w = document.querySelector('.scalpel-word');
      w.style.animation = 'none';
      btn.click();
      return { name: getComputedStyle(w).animationName };
    });
    if (k11.skip) { check(false, 'SKIP K11 前置元素缺失（W1234 SKIP→FAIL·不再静默降级）', k11.skip); }
    else check(k11.name === 'wordFloat', 'K11 重演恢复 animation-name', JSON.stringify(k11));
    await page.close();
  }

  // ---------- K9 character-relationship-3d ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/character-relationship-3d.html'), { waitUntil: 'load' });
    await page.waitForTimeout(2000);
    const k9 = await page.evaluate(() => {
      const cards = [...document.querySelectorAll('.kpi-card')];
      const deg = cards.find((c) => c.textContent.includes('DEGREE'));
      // 3D 图在 file:// 下走 EMBEDDED；WebGL 不可用时图例 swatch 仍在静态 DOM
      const swatches = [...document.querySelectorAll('.legend-swatch')].map((s) => s.style.background);
      return { degText: deg ? deg.textContent.replace(/\s+/g, ' ').trim() : null, swatches,
        kpiCards: document.querySelectorAll('.kpi-card').length, kpiRow: !!document.getElementById('kpiRow') };
    });
    check(!!k9.degText && k9.degText.includes('悟空') && k9.degText.includes('12'),
      'K9 度数 KPI == 实算（悟空 12）', (k9.degText || 'missing') + ' cards=' + k9.kpiCards + ' row=' + k9.kpiRow);
    check(k9.swatches.length === 5 && k9.swatches.includes('rgb(230, 126, 34)') && k9.swatches.includes('rgb(90, 122, 58)') && k9.swatches.includes('rgb(122, 82, 48)'),
      'K9 图例色 == GROUP_COLORS', JSON.stringify(k9.swatches));
    await page.close();
  }

  // ---------- K10 character-presence-timeline ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/character-presence-timeline.html'), { waitUntil: 'load' });
    await page.waitForTimeout(800);
    const k10 = await page.evaluate(() => document.body.textContent.includes('模拟') && document.body.textContent.includes('31 个抽样'));
    check(k10, 'K10 模拟数据如实标注（含「模拟」与「31 个抽样」）', String(k10));
    await page.close();
  }


  // ---------- W676 monster 族：数据不被污染 + resize 重入计数恒定 ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/monster-ecology-network.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1200);
    const eco = await page.evaluate(() => ({
      pureLinks: EMBEDDED_DATA.network.links.every((l) => typeof l.source === 'string' && typeof l.target === 'string'),
      hasSankey: typeof d3.sankey === 'function',
      sankeyRects: document.querySelectorAll('#sankey-svg rect').length
    }));
    check(eco.pureLinks, 'W676 ecology EMBEDDED links 未被 forceLink 原地污染', JSON.stringify(eco));
    check(eco.hasSankey && eco.sankeyRects === 5, 'W676 ecology 桑基改 d3.sankey 且 5 节点在位', JSON.stringify(eco));
    await page.close();
  }
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/monster-victims-network.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    const c1 = await page.evaluate(() => ({
      cards: document.querySelectorAll('#victims-grid > div').length,
      nodes: document.querySelectorAll('#chart-force circle').length
    }));
    await page.setViewportSize({ width: 960, height: 720 });
    await page.waitForTimeout(600);
    await page.setViewportSize({ width: 1100, height: 760 });
    await page.waitForTimeout(900);
    const c2 = await page.evaluate(() => ({
      cards: document.querySelectorAll('#victims-grid > div').length,
      nodes: document.querySelectorAll('#chart-force circle').length
    }));
    check(c1.cards > 0 && c1.cards === c2.cards && c1.nodes === c2.nodes,
      'W676 victims 连续 2 次 resize 后卡片/节点数恒定', JSON.stringify({ c1, c2 }));
    await page.close();
  }
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/monster-female-network.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    const r1 = await page.evaluate(() => document.querySelectorAll('#summary-table-wrap tbody tr').length);
    await page.setViewportSize({ width: 960, height: 720 });
    await page.waitForTimeout(600);
    await page.setViewportSize({ width: 1100, height: 760 });
    await page.waitForTimeout(900);
    const r2 = await page.evaluate(() => document.querySelectorAll('#summary-table-wrap tbody tr').length);
    check(r1 > 0 && r1 === r2, 'W676 female 连续 2 次 resize 后汇总表行数恒定', r1 + ' vs ' + r2);
    await page.close();
  }
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    await page.goto(url('data/monster-background.html'), { waitUntil: 'load' });
    await page.waitForTimeout(1200);
    const bg = await page.evaluate(() => ({
      kpi: document.querySelectorAll('#kpi-row > .kpi-card').length,
      tips: document.querySelectorAll('#tooltip').length,
      cases: document.querySelectorAll('#case-grid > div').length
    }));
    check(bg.kpi === 4 && bg.tips === 1, 'W676 background KPI 恰 4 卡 + tooltip 单例', JSON.stringify(bg));
    await page.close();
  }

  // ---------- S1 站内搜索页（W807 索引刷新后功能面） ----------
  {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e.message).slice(0, 80)));
    await page.goto(url('data/search.html'), { waitUntil: 'load' });
    await page.waitForTimeout(800);
    await page.fill('#q', '孙悟空');
    await page.click('#go');
    await page.waitForTimeout(1200);
    const s1 = await page.evaluate(() => {
      const box = document.getElementById('results');
      const txt = (box && box.innerText) || '';
      return {
        rows: document.querySelectorAll('#results tbody tr').length,
        summary: (txt.split('\n')[0] || '').trim()
      };
    });
    check(s1.rows > 0 && errors.length === 0,
      'S1 搜索页离线检索有结果且无脚本错误', JSON.stringify({ ...s1, errors: errors.slice(0, 2) }));
    // S1b：W807 刷新的回归防线——《协议边界速查》为刷新后新增入库的文档，
    // 刷新前索引无此条目 → 标题单元格精确命中断言在刷新前必然失败
    //（doc 条目 61→111 是本批的实质增量；用「标题单元格全等」而非「文本包含」——
    //   kw 子串弱匹配会让「边界」等词条也命中，文本包含断言不具区分力）
    await page.fill('#q', '协议边界速查');
    await page.click('#go');
    await page.waitForTimeout(1200);
    const s2 = await page.evaluate(() => {
      const rows = Array.from(document.querySelectorAll('#results tbody tr'));
      const titles = rows.map((tr) => {
        const td = tr.querySelectorAll('td');
        return td.length > 1 ? (td[1].textContent || '').trim() : '';
      });
      return { rows: rows.length, exactHit: titles.indexOf('协议边界速查') >= 0 };
    });
    check(s2.exactHit,
      'S1b 刷新后新增文档《协议边界速查》可被检索到（标题精确命中）', JSON.stringify(s2));
    await page.close();
  }

  await browser.close();
  console.log(bad === 0 ? 'W674-E2E-PASS' : 'W674-E2E-FAIL: ' + bad + ' 项');
  process.exitCode = bad === 0 ? 0 : 1;
})().catch((e) => { console.error(e); process.exit(1); });
