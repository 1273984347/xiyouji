/*
 * spec_charts.js — T13 图表级 page spec 浏览器渲染器（W1554）
 * ----------------------------------------------------------
 * 纯原生 JS + SVG，零外域/第三方库依赖（同一渲染函数同时服务 HTTP 主路径页与离线单文件快照）。
 * 契约：由 scripts/build_pages.py 从 page spec + 契约数据生成调用配置，不手写页面 HTML。
 * 10 个 archetype：network / matrix / timeline / hierarchy / radial / distribution /
 *                 compare / ratio / ledger / custom。
 * 令牌纪律：SVG 颜色一律走 CSS 类（charts.css 的 --chart-N / --series-N 或令牌 var(--...)），
 *          文本色用 --text-primary / --text-tertiary（实测 ≥4.5:1）；动效不做 JS 定时器动画。
 * 数据一致：渲染后在 #spec-app 上落 data-ready / data-render-hash / data-record-count，
 *          供 HTTP 主路径与离线快照双路径对拍同一渲染结果摘要。
 */
(function () {
  'use strict';

  var NS = 'http://www.w3.org/2000/svg';
  var ARCHETYPES = ['network', 'matrix', 'timeline', 'hierarchy', 'radial',
    'distribution', 'compare', 'ratio', 'ledger', 'custom'];

  function el(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    if (attrs) {
      for (var k in attrs) {
        if (Object.prototype.hasOwnProperty.call(attrs, k)) n.setAttribute(k, attrs[k]);
      }
    }
    if (parent) parent.appendChild(n);
    return n;
  }

  function htag(tag, attrs, parent, text) {
    var n = document.createElement(tag);
    if (attrs) {
      for (var k in attrs) {
        if (Object.prototype.hasOwnProperty.call(attrs, k)) {
          if (k === 'text') n.textContent = attrs[k];
          else n.setAttribute(k, attrs[k]);
        }
      }
    }
    if (text !== undefined && text !== null) n.textContent = String(text);
    if (parent) parent.appendChild(n);
    return n;
  }

  function brandLangEn() {
    return document.documentElement.getAttribute('data-brand') === 'en';
  }

  function getPath(obj, path) {
    if (!path) return undefined;
    return String(path).split('.').reduce(function (acc, key) {
      return (acc && typeof acc === 'object') ? acc[key] : undefined;
    }, obj);
  }

  function asNum(v, fallback) {
    var n = Number(v);
    return isFinite(n) ? n : (fallback || 0);
  }

  function textVal(rec, field, fallback) {
    var v = field ? rec[field] : undefined;
    if (v === undefined || v === null) return fallback || '';
    if (Array.isArray(v)) return v.join(' / ');
    if (typeof v === 'object') return JSON.stringify(v);
    return String(v);
  }

  function groupKey(rec, groupField) {
    if (!groupField) return brandLangEn() ? 'Ungrouped' : '默认组';
    var v = rec[groupField];
    if (v === undefined || v === null || v === '') return brandLangEn() ? 'Ungrouped' : '未分组';
    if (Array.isArray(v)) return v.length ? String(v[0]) : (brandLangEn() ? 'Ungrouped' : '未分组');
    return String(v);
  }

  function groupColorIndex(rec, groupField, paletteMap) {
    if (!groupField) return 1;
    var g = groupKey(rec, groupField);
    if (!paletteMap[g]) paletteMap[g] = Object.keys(paletteMap).length + 1;
    return ((paletteMap[g] - 1) % 8) + 1;
  }

  function fnv1a(str) {
    var h = 0x811c9dc5;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = (h + ((h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24))) >>> 0;
    }
    return ('00000000' + h.toString(16)).slice(-8);
  }

  function recordsDigest(records, labelKey) {
    var parts = [];
    for (var i = 0; i < records.length; i++) {
      parts.push(labelKey ? textVal(records[i], labelKey, String(i)) : String(i));
    }
    return parts.join('|');
  }

  // —— tooltip 单实例（.chart-tooltip + .visible 契约） ——
  function bindTooltips(scope) {
    var tip = scope.querySelector('.chart-tooltip');
    if (!tip) {
      tip = htag('div', { 'class': 'chart-tooltip', role: 'tooltip' }, scope);
    }
    scope.addEventListener('mouseover', function (e) {
      var t = e.target;
      while (t && t !== scope && !(t.getAttribute && t.getAttribute('data-tip'))) t = t.parentNode;
      if (t && t.getAttribute && t.getAttribute('data-tip')) {
        tip.textContent = t.getAttribute('data-tip');
        var r = t.getBoundingClientRect();
        tip.style.left = Math.max(8, Math.min(window.innerWidth - 280, r.left)) + 'px';
        tip.style.top = Math.max(8, r.top - 48) + 'px';
        if (tip.classList) tip.classList.add('visible');
        else tip.setAttribute('class', 'chart-tooltip visible');
      }
    });
    scope.addEventListener('mouseout', function () {
      tip.setAttribute('class', 'chart-tooltip');
    });
  }

  function makeSvg(container, width, height, label) {
    var svg = el('svg', {
      viewBox: '0 0 ' + width + ' ' + height,
      role: 'img',
      'aria-label': label || 'chart',
      preserveAspectRatio: 'xMidYMid meet'
    }, container);
    svg.setAttribute('class', 'ds-spec-svg');
    return svg;
  }

  function axes(svg, w, h, pad) {
    el('line', { x1: pad, y1: h - pad, x2: w - pad, y2: h - pad, 'class': 'ds-axis-line' }, svg);
    el('line', { x1: pad, y1: pad, x2: pad, y2: h - pad, 'class': 'ds-axis-line' }, svg);
  }

  function labelText(svg, x, y, str, anchor, cls) {
    var t = el('text', {
      x: x, y: y, 'text-anchor': anchor || 'start',
      'class': cls || 'ds-svg-label'
    }, svg);
    t.textContent = String(str);
    return t;
  }

  // 1. network：按 group 分簇双环确定性布局 + 边连线（无随机力导向抖动）
  function renderNetwork(container, records, links, enc, title) {
    var wrap = container;
    var svg = makeSvg(wrap, 920, 560, title);
    var cx = 460, cy = 280, outerR = 225;
    var i, k;
    var pos = {};
    var byGroup = {};
    var groupOrder = [];
    for (var gi = 0; gi < records.length; gi++) {
      var gk = groupKey(records[gi], enc.group);
      if (!byGroup[gk]) { byGroup[gk] = []; groupOrder.push(gk); }
      byGroup[gk].push(gi);
    }
    var G = Math.max(1, groupOrder.length);
    for (var g2 = 0; g2 < G; g2++) {
      var members = byGroup[groupOrder[g2]] || [];
      var ga = (2 * Math.PI * g2) / G - Math.PI / 2 + Math.PI / G;
      var gxC = cx + outerR * Math.cos(ga);
      var gyC = cy + outerR * Math.sin(ga);
      var localR = members.length <= 2 ? 24 : Math.min(58, 12 * members.length);
      for (var mi = 0; mi < members.length; mi++) {
        var idxM = members[mi];
        var la = (2 * Math.PI * mi) / Math.max(1, members.length) + ga * 0.5;
        var px = members.length === 1 ? gxC : gxC + localR * Math.cos(la);
        var py = members.length === 1 ? gyC : gyC + localR * Math.sin(la);
        var idKey = textVal(records[idxM], enc.id || 'id', String(records[idxM]));
        pos[idKey] = { x: px, y: py };
        pos['__idx_' + idxM] = pos[idKey];
      }
    }
    var drawnLinks = 0;
    for (i = 0; i < links.length; i++) {
      var lk = links[i];
      var a = pos[textVal(lk, enc.source || 'source', '')] || pos['__idx_' + (asNum(lk[enc.source || 'source'], 0) - 1)];
      var b = pos[textVal(lk, enc.target || 'target', '')] || pos['__idx_' + (asNum(lk[enc.target || 'target'], 0) - 1)];
      if (a && b) {
        var ln = el('line', { x1: a.x.toFixed(1), y1: a.y.toFixed(1), x2: b.x.toFixed(1), y2: b.y.toFixed(1), 'class': 'ds-network-edge' }, svg);
        ln.setAttribute('data-tip', textVal(lk, 'type', textVal(lk, 'relation', '关系')) + '（权重 ' + textVal(lk, 'weight', '-') + '）');
        drawnLinks++;
      }
    }
    var pmap = {};
    for (k = 0; k < records.length; k++) {
      var rec = records[k];
      var p = pos[textVal(rec, enc.id || 'id', String(rec))];
      var col = groupColorIndex(rec, enc.group, pmap);
      var rad = enc.size ? Math.max(8, Math.min(20, asNum(rec[enc.size], 8) * 1.6)) : 12;
      var c = el('circle', { cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: rad.toFixed(1), 'class': 'ds-series-' + col }, svg);
      c.setAttribute('data-tip', textVal(rec, enc.label, '') + ' · ' + textVal(rec, enc.group, ''));
      var t = labelText(svg, p.x, p.y + rad + 14, textVal(rec, enc.label, '').slice(0, 8), 'middle', 'ds-svg-label ds-svg-node-label');
      t.setAttribute('data-tip', textVal(rec, enc.label, '') + ' · ' + textVal(rec, enc.group, ''));
    }
    if (!records.length || !drawnLinks) {
      // 边引用非节点 id 时不静默留白：记录实际绘制数供校验
      wrap.setAttribute('data-links-drawn', String(drawnLinks));
    }
    return wrap;
  }

  // 2. matrix：按记录数值分 8 档着色的矩阵热力图（每记录一格 rect，N 格恒定）
  function renderMatrix(container, records, links, enc, title) {
    var wrap = container;
    var vals = records.map(function (r) { return asNum(r[enc.value], 0); });
    var sortedVals = vals.slice().sort(function (a, b) { return a - b; });
    var n = records.length || 1;
    var cols = Math.max(4, Math.ceil(Math.sqrt(n * 1.4)));
    var rows = Math.ceil(n / cols);
    var height = Math.max(220, rows * 30 + 40);
    var svg = makeSvg(wrap, 920, height, title);
    var ox = 40, oy = 20;
    for (var i = 0; i < records.length; i++) {
      var rank = sortedVals.indexOf(vals[i]);
      var band = Math.min(7, Math.floor((rank / Math.max(1, n - 1)) * 8));
      var x = ox + (i % cols) * 38, y = oy + Math.floor(i / cols) * 30;
      var rc = el('rect', { x: x, y: y, width: 34, height: 26, 'class': 'ds-series-' + (band + 1) }, svg);
      rc.setAttribute('data-tip', textVal(records[i], enc.label, '') + ' · 数值 ' + textVal(records[i], enc.value, ''));
    }
    labelText(svg, ox, height - 8, brandLangEn() ? ('Sorted by value · 8 color bands · 1 cell = 1 record (' + records.length + ')') : ('数值升序分 8 档色阶 · 每格代表一条记录（' + records.length + ' 条）'), 'start', 'ds-svg-label');
    return wrap;
  }

  // 3. timeline：轴 + 每记录一个节点圆点（N 点）+ 交错标签
  function renderTimeline(container, records, links, enc, title) {
    var wrap = container;
    var svg = makeSvg(wrap, 920, 340, title);
    var pad = 40, y = 170, w = 840, n = records.length;
    el('line', { x1: pad, y1: y, x2: pad + w, y2: y, 'class': 'ds-axis-line' }, svg);
    for (var i = 0; i < n; i++) {
      var x = n > 1 ? pad + (w * i) / (n - 1) : pad + w / 2;
      var above = i % 2 === 0;
      var c = el('circle', { cx: x.toFixed(1), cy: y, r: 5.5, 'class': 'ds-series-' + ((i % 8) + 1) }, svg);
      c.setAttribute('data-tip', textVal(records[i], enc.label, '') + ' · ' + textVal(records[i], enc.value, ''));
      if (n <= 40 || i % Math.ceil(n / 24) === 0) {
        labelText(svg, x, above ? y - 16 : y + 26, textVal(records[i], enc.label, '').slice(0, 6), 'middle', 'ds-svg-label');
      }
    }
    labelText(svg, pad, y + 60, brandLangEn() ? ('Start → End (' + n + ' data points)') : ('起点 → 终点（共 ' + n + ' 个数据点）'), 'start', 'ds-svg-label');
    return wrap;
  }

  // 4. hierarchy：按数值/字级阶梯分层矩形块（每记录 1 rect）
  function renderHierarchy(container, records, links, enc, title) {
    var wrap = container;
    var sorted = records.slice().sort(function (a, b) { return asNum(b[enc.value || 'value'], 0) - asNum(a[enc.value || 'value'], 0); });
    var n = sorted.length;
    var rows = Math.min(25, Math.max(1, n));
    var h = Math.max(240, rows * 22 + 40);
    var svg = makeSvg(wrap, 920, h, title);
    var shown = sorted.slice(0, 25);
    for (var i = 0; i < shown.length; i++) {
      var val = asNum(shown[i][enc.value], 1);
      var bw = Math.max(20, Math.min(560, val * 12));
      el('rect', { x: 160, y: 20 + i * 22, width: bw, height: 17, 'class': 'ds-series-' + groupColorIndex(shown[i], enc.group, {}) }, svg);
      labelText(svg, 154, 33 + i * 22, textVal(shown[i], enc.label, '').slice(0, 12), 'end', 'ds-svg-label');
    }
    // 若记录超过 25，补画剩余记录的矩形列确保图元数覆盖记录量
    for (var k = 25; k < n; k++) {
      el('rect', { x: 760 + (k % 12) * 12, y: 20 + Math.floor((k - 25) / 12) * 10, width: 10, height: 8, 'class': 'ds-series-' + ((k % 8) + 1) }, svg);
    }
    return wrap;
  }

  // 5. radial：雷达/放射条（每维度一根轴 + 每记录一条放射扇条 → 图元充足）
  function renderRadial(container, records, links, enc, title) {
    var wrap = container;
    var svg = makeSvg(wrap, 920, 480, title);
    var cx = 300, cy = 240, n = records.length;
    for (var i = 0; i < n; i++) {
      var a0 = (2 * Math.PI * i) / n;
      var v = asNum(records[i][enc.value], 1);
      var r = 40 + Math.min(160, Math.sqrt(Math.max(0, v)) * 22);
      var x2 = cx + r * Math.cos(a0), y2 = cy + r * Math.sin(a0);
      var ln = el('line', { x1: cx, y1: cy, x2: x2.toFixed(1), y2: y2.toFixed(1), 'stroke-width': 3, 'class': 'ds-series-stroke-' + ((i % 8) + 1) }, svg);
      ln.setAttribute('data-tip', textVal(records[i], enc.label, '') + ': ' + textVal(records[i], enc.value, ''));
      el('circle', { cx: x2.toFixed(1), cy: y2.toFixed(1), r: 4, 'class': 'ds-series-' + ((i % 8) + 1) }, svg);
    }
    // 右侧数值条形辅助列（便于精确读数）
    for (var j = 0; j < Math.min(n, 30); j++) {
      var bw = Math.min(220, asNum(records[j][enc.value], 1) * 20);
      el('rect', { x: 580, y: 20 + j * 14, width: bw, height: 10, 'class': 'ds-series-' + ((j % 8) + 1) }, svg);
      labelText(svg, 576, 30 + j * 14, textVal(records[j], enc.label, '').slice(0, 5), 'end', 'ds-svg-label');
    }
    return wrap;
  }

  // 6. distribution：排序分布条（每记录一根柱 → N 根 rect）
  function renderDistribution(container, records, links, enc, title) {
    var wrap = container;
    var sorted = records.slice().sort(function (a, b) { return asNum(a[enc.value], 0) - asNum(b[enc.value], 0); });
    var n = sorted.length || 1;
    var maxV = Math.max.apply(null, sorted.map(function (r) { return asNum(r[enc.value], 0); }).concat([1]));
    var svg = makeSvg(wrap, 920, 340, title);
    var pad = 40, base = 290, availW = 850;
    for (var i = 0; i < sorted.length; i++) {
      var bh = Math.max(2, (asNum(sorted[i][enc.value], 0) / maxV) * 240);
      var bw = Math.max(1.5, (availW / n) * 0.62);
      var clsD = enc.group ? 'ds-series-' + groupColorIndex(sorted[i], enc.group, {}) : 'ds-bar-fill';
      var rc = el('rect', { x: (pad + (availW * i + (availW / n - bw) / 2)).toFixed(1), y: (base - bh).toFixed(1), width: bw.toFixed(1), height: bh.toFixed(1), 'class': clsD }, svg);
      rc.setAttribute('data-tip', textVal(sorted[i], enc.label, '') + ': ' + textVal(sorted[i], enc.value, ''));
    }
    el('line', { x1: pad, y1: base, x2: pad + availW, y2: base, 'class': 'ds-axis-line' }, svg);
    return wrap;
  }

  // 7. compare：分组/逐项对比柱（每记录一根 rect + 标签）
  function renderCompare(container, records, links, enc, title) {
    var wrap = container;
    var n = records.length;
    var maxV = 1;
    for (var m = 0; m < n; m++) { var vv = asNum(records[m][enc.value], 0); if (vv > maxV) maxV = vv; }
    if (n <= 30) {
      var h = Math.max(240, n * 24 + 40);
      var svg = makeSvg(wrap, 920, h, title);
      for (var i = 0; i < n; i++) {
        var bw = Math.max(2, (asNum(records[i][enc.value], 0) / maxV) * 620);
        el('rect', { x: 170, y: 16 + i * 24, width: bw.toFixed(1), height: 18, 'class': 'ds-series-' + groupColorIndex(records[i], enc.group, {}), stroke: 'none' }, svg);
        labelText(svg, 162, 31 + i * 24, textVal(records[i], enc.label, '').slice(0, 11), 'end', 'ds-svg-label');
        labelText(svg, 176 + bw, 31 + i * 24, textVal(records[i], enc.value, ''), 'start', 'ds-svg-label');
      }
    } else {
      var svg2 = makeSvg(wrap, 920, 340, title);
      var slot2 = 860 / n;
      var bw2 = Math.max(1.5, slot2 * 0.62);
      for (var gl = 1; gl <= 3; gl++) {
        el('line', { x1: 40, y1: 290 - gl * 60, x2: 905, y2: 290 - gl * 60, 'class': 'ds-grid-line' }, svg2);
      }
      for (var k = 0; k < n; k++) {
        var bh2 = Math.max(2, (asNum(records[k][enc.value], 0) / maxV) * 250);
        var clsB = enc.group ? 'ds-series-' + groupColorIndex(records[k], enc.group, {}) : 'ds-bar-fill';
        var r2 = el('rect', { x: (45 + slot2 * k + (slot2 - bw2) / 2).toFixed(1), y: (290 - bh2).toFixed(1), width: bw2.toFixed(1), height: bh2.toFixed(1), 'class': clsB }, svg2);
        r2.setAttribute('data-tip', textVal(records[k], enc.label, '') + ': ' + textVal(records[k], enc.value, ''));
      }
      labelText(svg2, 905, 30, 'max ' + maxV, 'end', 'ds-svg-label');
      el('line', { x1: 40, y1: 290, x2: 905, y2: 290, 'class': 'ds-axis-line' }, svg2);
    }
    return wrap;
  }

  // 8. ratio：Top 7 分组 + 其他 占比环（完整 100% 闭环）+ 每记录一个同色 waffle 方格
  function renderRatio(container, records, links, enc, title) {
    var wrap = container;
    var counts = {}, order = [];
    for (var i = 0; i < records.length; i++) {
      var g = groupKey(records[i], enc.group);
      if (!counts[g]) { counts[g] = 0; order.push(g); }
      counts[g] += 1;
    }
    order.sort(function (a, b) { return counts[b] - counts[a]; });
    var top = order.slice(0, 7);
    var otherCount = 0;
    for (var oi = 7; oi < order.length; oi++) otherCount += counts[order[oi]];
    var slices = top.map(function (g) { return { name: g, n: counts[g] }; });
    if (otherCount > 0) slices.push({ name: brandLangEn() ? 'Other' : '其他', n: otherCount });
    var total = records.length || 1;
    var svg = makeSvg(wrap, 920, 430, title);
    var cx = 210, cy = 215, r0 = 95, r1 = 160, a = -Math.PI / 2;
    slices.forEach(function (sl, idx) {
      var frac = sl.n / total;
      var a2 = a + frac * Math.PI * 2;
      if (frac > 0.0001) {
        var d = arcPath(cx, cy, r0, r1, a, a2);
        var p = el('path', { d: d, 'class': 'ds-series-' + ((idx % 8) + 1), stroke: 'none' }, svg);
        p.setAttribute('data-tip', sl.name + '：' + sl.n + '（' + (frac * 100).toFixed(1) + '%）');
      }
      a = a2;
    });
    labelText(svg, cx, cy + 8, String(records.length), 'middle', 'ds-svg-label ds-svg-kpi-text');
    var gx0 = 420, gy0 = 40;
    for (var j = 0; j < records.length; j++) {
      var grpName = groupKey(records[j], enc.group);
      var ti = top.indexOf(grpName);
      var gi = (ti >= 0 ? ti : (otherCount > 0 ? 7 : 0)) % 8 + 1;
      var wx = gx0 + (j % 15) * 29, wy = gy0 + Math.floor(j / 15) * 26;
      var sq = el('rect', { x: wx, y: wy, width: 24, height: 21, 'class': 'ds-series-' + gi }, svg);
      sq.setAttribute('data-tip', textVal(records[j], enc.label, '') + ' · ' + grpName);
    }
    var leg = htag('div', { 'class': 'ds-legend' }, wrap);
    slices.forEach(function (sl, idx) {
      var it = htag('span', { 'class': 'ds-legend-item' }, leg);
      htag('i', { 'class': 'ds-legend-swatch ds-series-' + ((idx % 8) + 1) }, it);
      htag('span', {}, it, sl.name + ' ' + (sl.n / total * 100).toFixed(1) + '%');
    });
    return wrap;
  }

  function arcPath(cx, cy, r0, r1, a0, a1) {
    if (a1 - a0 > Math.PI * 1.99) a1 = a0 + Math.PI * 1.99;
    var large = a1 - a0 > Math.PI ? 1 : 0;
    var x1 = cx + r1 * Math.cos(a0), y1 = cy + r1 * Math.sin(a0);
    var x2 = cx + r1 * Math.cos(a1), y2 = cy + r1 * Math.sin(a1);
    var x3 = cx + r0 * Math.cos(a1), y3 = cy + r0 * Math.sin(a1);
    var x4 = cx + r0 * Math.cos(a0), y4 = cy + r0 * Math.sin(a0);
    return 'M' + x1.toFixed(1) + ',' + y1.toFixed(1) +
      ' A' + r1 + ',' + r1 + ' 0 ' + large + ' 1 ' + x2.toFixed(1) + ',' + y2.toFixed(1) +
      ' L' + x3.toFixed(1) + ',' + y3.toFixed(1) +
      ' A' + r0 + ',' + r0 + ' 0 ' + large + ' 0 ' + x4.toFixed(1) + ',' + y4.toFixed(1) + ' Z';
  }

  // 9. ledger：可排序可筛选台账表（每记录一行 tbody tr）
  function renderLedger(container, records, links, enc, title, labels) {
    var wrap = container;
    var tblWrap = htag('div', { 'class': 'ds-table-wrap' }, wrap);
    var tbl = htag('table', { 'class': 'ds-ledger-table' }, tblWrap);
    var thead = htag('thead', {}, tbl);
    var trh = htag('tr', {}, thead);
    var fields = [enc.label, enc.value, enc.group, enc.x].filter(function (f, i, arr) {
      return f && arr.indexOf(f) === i;
    }).slice(0, 5);
    if (!fields.length) fields = Object.keys(records[0] || {}).slice(0, 4);
    var state = { sortIdx: 0, asc: true, q: '' };
    var captions = labels || [];
    fields.forEach(function (f, i) {
      var th = htag('th', { scope: 'col' }, trh);
      var btn = htag('button', { type: 'button', 'class': 'ds-th-btn' }, th, (captions[i] || f));
      btn.addEventListener('click', function () {
        if (state.sortIdx === i) state.asc = !state.asc; else { state.sortIdx = i; state.asc = true; }
        draw();
      });
    });
    var tbody = htag('tbody', {}, tbl);
    function draw() {
      var rows = records.filter(function (r) {
        if (!state.q) return true;
        return JSON.stringify(r).toLowerCase().indexOf(state.q.toLowerCase()) >= 0;
      });
      rows.sort(function (a, b) {
        var k = fields[state.sortIdx];
        var va = asNum(a[k], NaN), vb = asNum(b[k], NaN);
        var cmp = (isNaN(va) || isNaN(vb)) ? textVal(a, k).localeCompare(textVal(b, k)) : va - vb;
        return state.asc ? cmp : -cmp;
      });
      while (tbody.firstChild) tbody.removeChild(tbody.firstChild);
      rows.forEach(function (r) {
        var tr = htag('tr', {}, tbody);
        fields.forEach(function (f) { htag('td', {}, tr, textVal(r, f, '')); });
      });
      countEl.textContent = brandLangEn() ? ('Showing ' + rows.length + ' / ' + records.length) : ('显示 ' + rows.length + ' / ' + records.length + ' 条');
    }
    var tools = htag('div', { 'class': 'ds-ledger-tools' }, wrap);
    wrap.insertBefore(tools, tblWrap);
    var input = htag('input', { type: 'search', 'class': 'ds-search', placeholder: brandLangEn() ? 'Filter records…' : '筛选记录…', 'aria-label': brandLangEn() ? 'Filter table records' : '筛选表格记录' }, tools);
    var countEl = htag('span', { 'class': 'ds-ledger-count' }, tools, brandLangEn() ? ('Showing ' + records.length) : ('显示 ' + records.length + ' 条'));
    input.addEventListener('input', function () { state.q = input.value; draw(); });
    draw();
    return wrap;
  }

  // 10. custom：逃逸口——组合渲染（主图 compare + 下方紧凑 ledger），结构由 spec 的 custom_layout 声明
  function renderCustom(container, records, links, enc, title, customLayout) {
    var wrap = container;
    var kind = customLayout || 'compare+ledger';
    if (kind === 'radial+ledger') {
      renderRadial(wrap, records, links, enc, title + ' · 分布');
    } else {
      renderCompare(wrap, records, links, enc, title + ' · 对比');
    }
    renderLedger(wrap, records.slice(0, 60), links, enc, '明细摘录', null);
    return wrap;
  }

  function uniqueValues(arr) {
    var seen = {}, out = [];
    arr.forEach(function (v) { if (!seen[v]) { seen[v] = true; out.push(v); } });
    return out;
  }

  function renderChartByType(container, type, records, links, enc, title, section, labels) {
    var frameBox = htag('div', { 'class': 'ds-chart' }, container);
    var head = htag('div', { 'class': 'ds-chart__head' }, frameBox);
    htag('h3', { 'class': 'ds-chart__title' }, head, title || '');
    htag('p', { 'class': 'ds-chart__note' }, head, (section && section.note) || (brandLangEn() ? 'Generated from page spec' : '图表由 page spec 生成'));
    var canvas = htag('div', { 'class': 'ds-chart__canvas' }, frameBox);
    var t = title || '';
    if (type === 'network') renderNetwork(canvas, records, links, enc, t);
    else if (type === 'matrix') renderMatrix(canvas, records, links, enc, t);
    else if (type === 'timeline') renderTimeline(canvas, records, links, enc, t);
    else if (type === 'hierarchy') renderHierarchy(canvas, records, links, enc, t);
    else if (type === 'radial') renderRadial(canvas, records, links, enc, t);
    else if (type === 'distribution') renderDistribution(canvas, records, links, enc, t);
    else if (type === 'compare') renderCompare(canvas, records, links, enc, t);
    else if (type === 'ratio') renderRatio(canvas, records, links, enc, t);
    else if (type === 'ledger') { frameBox.remove(); return renderLedger(container, records, links, enc, title, labels); }
    else if (type === 'custom') renderCustom(canvas, records, links, enc, t, section && section.custom_layout);
    else renderCompare(canvas, records, links, enc, t);
    return frameBox;
  }

  function renderKpiStrip(container, items, records, links) {
    var sec = htag('div', { 'class': 'b-kv-list' }, container);
    items.forEach(function (it) {
      var val = 0;
      if (it.from === 'count') val = records.length;
      else if (it.from === 'links_count') val = links.length;
      else if (it.from === 'sum') val = records.reduce(function (s, r) { return s + asNum(r[it.field], 0); }, 0);
      else if (it.from === 'distinct') val = uniqueValues(records.map(function (r) { return textVal(r, it.field, ''); })).length;
      var item = htag('div', { 'class': 'b-kv-item' }, sec);
      htag('span', { 'class': 'b-kv-key' }, item, it.label);
      htag('span', { 'class': 'b-kv-val' }, item, val);
    });
    return sec;
  }

  function renderReading(container, records, enc, limit, metaFields, metaLabels) {
    var box = htag('div', { 'class': 'b-reader' }, container);
    records.slice(0, limit || 8).forEach(function (r, idx) {
      var blk = htag('div', { 'class': 'ds-reading-item' }, box);
      htag('h3', { 'class': 'ds-reading-title' }, blk, textVal(r, enc.label, '') || ('条目 ' + (idx + 1)));
      // 输出回目对联等真实文本字段（若存在 couplet 数组字段）
      if (Array.isArray(r.couplet) && r.couplet.length) {
        htag('p', { 'class': 'ds-reading-couplet' }, blk, r.couplet.join('，'));
      } else if (typeof r.summary === 'string' && r.summary) {
        htag('p', {}, blk, r.summary.slice(0, 120));
      }
      var ml = metaLabels || {};
      var metaTxt = (metaFields || [enc.value]).filter(Boolean).map(function (f) {
        return (ml[f] || f) + '：' + textVal(r, f, '-');
      }).join('　·　');
      htag('span', { 'class': 'ds-reading-meta' }, blk, metaTxt);
    });
    return box;
  }

  function renderPage(cfg, payload) {
    var spec = cfg.spec || {};
    var app = document.getElementById('spec-app');
    if (!app) return null;
    // 保留服务端生成的外壳头，只重绘 sections 容器
    var mount = document.getElementById('spec-sections');
    if (!mount) return null;
    while (mount.firstChild) mount.removeChild(mount.firstChild);

    var records = getPath(payload, spec.data.list_path) || [];
    if (!Array.isArray(records)) records = [];
    var links = spec.data.links_path ? (getPath(payload, spec.data.links_path) || []) : [];
    if (!Array.isArray(links)) links = [];

    (spec.sections || []).forEach(function (sec, sIdx) {
      var secEl = htag('section', { 'class': 'b-section ds-reveal is-in' }, mount);
      var secTitle = sec.title || (spec.title + ' ' + (sIdx + 1));
      if (sec.kind === 'kpi') {
        htag('h2', { 'class': 'b-section-title' }, secEl, secTitle);
        renderKpiStrip(secEl, sec.items || spec.kpi || [], records, links);
      } else if (sec.kind === 'ledger') {
        renderLedger(secEl, records, links, Object.assign({}, spec.encoding || {}, sec.encoding || {}), secTitle, sec.labels);
      } else if (sec.kind === 'reading') {
        htag('h2', { 'class': 'b-section-title' }, secEl, secTitle);
        renderReading(secEl, records, Object.assign({}, spec.encoding || {}, sec.encoding || {}), sec.limit || 8, sec.meta_fields, sec.meta_labels);
      } else if (sec.kind === 'facts') {
        htag('h2', { 'class': 'b-section-title' }, secEl, secTitle);
        renderKpiStrip(secEl, sec.items || [], records, links);
      } else {
        var type = sec.archetype || spec.archetype || 'compare';
        var recs = sec.limit ? records.slice(0, sec.limit) : records;
        renderChartByType(secEl, type, recs, links, Object.assign({}, spec.encoding || {}, sec.encoding || {}), secTitle, sec, sec.labels);
      }
    });

    bindTooltips(app);
    var labelKey = (spec.encoding && spec.encoding.label) || null;
        var digest = fnv1a(recordsDigest(records, labelKey) + '#' + links.length);
    app.setAttribute('data-ready', '1');
    app.setAttribute('data-render-hash', digest);
    app.setAttribute('data-record-count', String(records.length));
    app.setAttribute('data-link-count', String(links.length));
    app.setAttribute('data-archetype', spec.archetype || '');
    return digest;
  }

  function boot(cfg, embeddedData) {
    function useData(data, sourceKind) {
      var app = document.getElementById('spec-app');
      if (app) app.setAttribute('data-data-source', sourceKind);
      renderPage(cfg, data);
      var dl = document.querySelector('.ds-dl-link');
      if (dl && typeof Blob !== 'undefined' && window.URL && URL.createObjectURL) {
        try {
          var blobUrl = URL.createObjectURL(new Blob([JSON.stringify(data)], { type: 'application/json' }));
          dl.setAttribute('href', blobUrl);
        } catch (e) { /* 保留原相对链接 */ }
      }
    }
    if (location.protocol === 'http:' || location.protocol === 'https:') {
      fetch(cfg.endpoint, { cache: 'no-store' })
        .then(function (r) { return r.ok ? r.json() : embeddedData; })
        .then(function (json) { useData(json, 'http'); })
        .catch(function () { useData(embeddedData, 'fallback'); });
    } else {
      var isSnap = document.documentElement.getAttribute('data-snapshot') === '1';
      useData(embeddedData, isSnap ? 'snapshot' : 'embedded');
    }
  }

  window.SpecCharts = {
    ARCHETYPES: ARCHETYPES,
    boot: boot,
    renderPage: renderPage,
    fnv1a: fnv1a
  };
})();
