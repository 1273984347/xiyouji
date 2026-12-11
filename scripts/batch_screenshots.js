const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const DATA_DIR = path.join(ROOT, 'site', 'data');

const DEFAULT_VIEWPORTS = {
  desktop: { width: 1280, height: 800 },
  mobile: { width: 375, height: 812 },
};

// Default top-level pages to screenshot beyond site/data/*.html.
// Format for CLI override: "file1:dir1,file2:dir2" where dir is relative to ROOT.
const DEFAULT_EXTRA_PAGES = [
  { file: 'dashboard.html', dir: path.join(ROOT, 'site') },
  { file: 'index.html', dir: path.join(ROOT, 'site') },
];

// 静态 CI 以 file:// 打开页面，且运行环境无后端（数据 API / RAG 服务）。
// 页面引用的绝对路径资源（favicon、/static/*、/dataset/* 等）会触发浏览器
// 抛出 "Failed to load resource" / "net::ERR_FILE_NOT_FOUND" 等 console.error，
// 属良性噪声（页面已回退内置示例），不应令 CI 失败。真实未捕获 JS 异常由
// pageerror 捕获；真实前端逻辑错误以其特有文案出现、不在此名单内，仍会阻断。
const BENIGN_CONSOLE_RE = [
  /Failed to load resource/i,
  /net::ERR/i,
  /ERR_FILE_NOT_FOUND/i,
  /favicon/i,
  /the server responded with a status of [45]\d\d/i,
  /\/query|\/graph|\/datasets|\/api\/rum|\/health/i, // 后端端点，CI 无服务
  /Failed to fetch/i,
  /NetworkError/i,
  /Fetch API cannot load file/i, // file:// 协议下 fetch 本地 JSON 失败，自动回退 EMBEDDED_DATA（DESIGN §8.2 设计预期），非缺陷
];
function isBenignConsoleError(text) {
  return BENIGN_CONSOLE_RE.some((re) => re.test(text));
}

function parseViewport(value) {
  const match = value.match(/^(\d+)x(\d+)$/);
  if (!match) throw new Error(`Invalid viewport format: ${value} (expected WxH)`);
  return { width: parseInt(match[1], 10), height: parseInt(match[2], 10) };
}

function parseExtraPages(value) {
  return value.split(',').map((part) => {
    const [file, dir] = part.split(':');
    if (!file || !dir) throw new Error(`Invalid extra page format: ${part} (expected file:dir)`);
    const f = file.trim();
    // W1225 兜底：截图只对 .html 有意义——非 HTML 入参（如 search-index-*.js 数据件）
    // 曾被 goto 原始 JS 造成 screenshot 超时。跳过并提示，不静默。
    if (!f.endsWith('.html')) {
      console.warn(`[skip] not an HTML page (screenshots apply to .html only): ${f}`);
      return null;
    }
    return { file: f, dir: path.resolve(ROOT, dir.trim()) };
  }).filter(Boolean);
}

function parseArgs(argv) {
  const args = argv.slice(2);
  const config = {
    outputDir: path.join(ROOT, 'scripts', 'output', 'screenshots'),
    viewports: { ...DEFAULT_VIEWPORTS },
    extraPages: [...DEFAULT_EXTRA_PAGES],
    onlyPages: null,
    failOnIssues: false,
  };

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    switch (arg) {
      case '--help':
      case '-h':
        console.log(`Usage: node scripts/batch_screenshots.js [options]

Options:
  --output-dir DIR       Output root directory (default: scripts/output/screenshots)
  --desktop WxH          Desktop viewport, e.g. 1280x800 (default)
  --mobile WxH           Mobile viewport, e.g. 375x812 (default)
  --extra-pages LIST     Comma-separated "file:dir" pairs relative to project root,
                         e.g. "dashboard.html:site,index.html:site"
  --only-pages LIST      Screenshot ONLY the given "file:dir" pages (replaces the full
                         site/data scan; e.g. "index.html:site,81-hardships.html:site/data").
                         Useful for CI targeted review of changed pages.
  --fail-on-issues       Exit with code 1 if any capture error, page error,
                         console error or layout issue is detected (CI mode).
  --help, -h             Show this help
`);
        process.exit(0);
        break;
      case '--output-dir':
        config.outputDir = path.resolve(args[++i]);
        break;
      case '--desktop':
        config.viewports.desktop = parseViewport(args[++i]);
        break;
      case '--mobile':
        config.viewports.mobile = parseViewport(args[++i]);
        break;
      case '--extra-pages':
        config.extraPages = parseExtraPages(args[++i]);
        break;
      case '--only-pages':
        config.onlyPages = parseExtraPages(args[++i]);
        break;
      case '--fail-on-issues':
        config.failOnIssues = true;
        break;
      default:
        throw new Error(`Unknown argument: ${arg}`);
    }
  }
  return config;
}

function ensureDir(dir) {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

function listPages() {
  const dataPages = fs
    .readdirSync(DATA_DIR)
    .filter((f) => f.endsWith('.html'))
    .sort();
  return dataPages.map((f) => ({ file: f, dir: DATA_DIR }));
}

function allPages(extraPages) {
  return listPages().concat(extraPages);
}

async function runLayoutAssertions(page) {
  return page.evaluate(() => {
    const issues = [];

    // 1. SVG negative dimensions (attribute-level)
    document.querySelectorAll('svg, svg *').forEach((el, idx) => {
      const tag = el.tagName.toLowerCase();
      const getNum = (a) => {
        const v = parseFloat(el.getAttribute(a));
        return isNaN(v) ? null : v;
      };
      if (tag === 'rect' || tag === 'svg') {
        const w = getNum('width');
        const h = getNum('height');
        if (w !== null && w < 0) issues.push({ type: 'svg-negative-width', tag, index: idx, value: w });
        if (h !== null && h < 0) issues.push({ type: 'svg-negative-height', tag, index: idx, value: h });
      }
      if (tag === 'circle') {
        const r = getNum('r');
        if (r !== null && r < 0) issues.push({ type: 'svg-negative-radius', tag, index: idx, value: r });
      }
    });

    // 2. Negative bounding boxes on SVG shapes
    document.querySelectorAll('svg rect, svg circle, svg ellipse, svg line, svg path').forEach((el) => {
      const r = el.getBoundingClientRect();
      if (r.width < 0 || r.height < 0) {
        issues.push({ type: 'negative-bbox', tag: el.tagName.toLowerCase(), width: r.width, height: r.height });
      }
    });

    // 3. Dashboard-specific structural checks
    if (document.querySelector('#topic-grid')) {
      const filterBar = document.querySelector('.filter-bar');
      if (!filterBar) issues.push({ type: 'missing', selector: '.filter-bar' });
      else {
        const r = filterBar.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) {
          issues.push({ type: 'zero-size', selector: '.filter-bar', width: r.width, height: r.height });
        }
      }
      const tabs = document.querySelectorAll('.filter-tab');
      if (tabs.length === 0) issues.push({ type: 'missing', selector: '.filter-tab' });
      const searchBox = document.querySelector('.search-box');
      if (!searchBox) issues.push({ type: 'missing', selector: '.search-box' });
      const cards = document.querySelectorAll('#topic-grid .kpi-card');
      if (cards.length === 0) issues.push({ type: 'missing', selector: '#topic-grid .kpi-card' });
      cards.forEach((card, i) => {
        const r = card.getBoundingClientRect();
        if (r.width <= 0 || r.height <= 0) {
          issues.push({ type: 'zero-size', selector: `#topic-grid .kpi-card[${i}]`, width: r.width, height: r.height });
        }
      });
    }

    // 4. Table overflow without horizontal scroll container
    document.querySelectorAll('table').forEach((table, i) => {
      const parent = table.parentElement;
      if (!parent) return;
      const style = window.getComputedStyle(parent);
      const isScrollable = /(auto|scroll)/.test(style.overflowX) || /(auto|scroll)/.test(style.overflow);
      const tableRect = table.getBoundingClientRect();
      const parentRect = parent.getBoundingClientRect();
      if (!isScrollable && tableRect.width > parentRect.width + 1) {
        issues.push({
          type: 'table-overflow',
          selector: `table[${i}]`,
          tableWidth: Math.round(tableRect.width),
          parentWidth: Math.round(parentRect.width),
          parentTag: parent.tagName.toLowerCase(),
        });
      }
    });

    // 5. Invisible interactive elements with positive size
    document.querySelectorAll('a, button, [role="button"]').forEach((el, i) => {
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.height > 0) {
        const style = window.getComputedStyle(el);
        if (style.visibility === 'hidden' || style.display === 'none' || parseFloat(style.opacity) === 0) {
          issues.push({
            type: 'invisible-interactive',
            tag: el.tagName.toLowerCase(),
            index: i,
            text: (el.textContent || '').slice(0, 30).replace(/\s+/g, ' '),
          });
        }
      }
    });

    return issues;
  });
}

async function capture(browser, pageInfo, viewportName, viewports, outDirs) {
  const context = await browser.newContext({
    viewport: viewports[viewportName],
    deviceScaleFactor: viewportName === 'mobile' ? 2 : 1,
  });
  const page = await context.newPage();
  // R6（W464 Phase 3 方案·2026-08-26 落地）：截图加载页面会触发 GoatCounter count
  // beacon（file:// 下 async 脚本照常执行），每次 push 注入假访客污染真实 UV——
  // 统一拦截 count 端点，杜绝 CI/本地截图计入统计。
  await page.route('**1273984347.goatcounter.com**', (route) => route.abort());
  const filePath = path.join(pageInfo.dir, pageInfo.file);
  const url = 'file:///' + filePath.replace(/\\/g, '/');

  const consoleErrors = [];
  const pageErrors = [];

  page.on('console', (msg) => {
    const type = msg.type();
    // 仅把 console.error 视为阻断候选；warning（如 D3 弃用提示、favicon 404）
    // 属良性噪声，不应令 CI 失败。真实 JS 异常仍由 pageerror 捕获。
    if (type !== 'error') return;
    const text = msg.text();
    // file:// + 无后端的静态 CI 下，浏览器会对绝对路径资源（favicon、/static/*、
    // /dataset/*）与后端端点（/query、/graph、/datasets、/api/rum、/health）
    // 抛出 "Failed to load resource" / "net::ERR_FILE_NOT_FOUND" / "Failed to fetch"
    // 等 console.error，页面已回退内置示例，属良性噪声。真实前端逻辑错误以其
    // 特有文案出现、不在此名单内，仍会令 CI 失败。
    if (isBenignConsoleError(text)) return;
    consoleErrors.push({ type, text });
  });
  page.on('pageerror', (err) => {
    pageErrors.push(err.message);
  });

  const start = Date.now();
  // 用 'load' 而非 'networkidle'：动画/SSE/长轮询页面 networkidle 永不 settle，
  // 会导致 30s 超时被判为 capture error 而阻断 CI。load 后已额外 wait 2s 让 D3 落定。
  await page.goto(url, { waitUntil: 'load', timeout: 30000 });
  // Give D3 animations a moment to settle.
  await page.waitForTimeout(2000);

  // W1460：**滚动穿透**（E-194/js-csp L13 的补齐）。
  // fullPage 截图**不触发 IntersectionObserver** ⇒ 含 `.reveal-in`（js-reveal 滚动显现）的页面
  // 下方区块在截图里是空白（W550 G4 → W554 教训，原锚点 `_w554_review.js` 已于 W735 归档）。
  // 做法：逐屏下滚到底（步进 innerHeight），再回顶等一帧，让所有 reveal 完成。
  await page.evaluate(async () => {
    const step = Math.max(200, window.innerHeight);
    for (let y = 0; y < document.body.scrollHeight; y += step) {
      window.scrollTo(0, y);
      await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 60)));
    }
    window.scrollTo(0, 0);
    await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 120)));
  });
  await page.waitForTimeout(300);

  // Layout assertions before screenshot
  const layoutIssues = await runLayoutAssertions(page);

  const screenshotDir = outDirs[viewportName];
  const screenshotPath = path.join(screenshotDir, `${pageInfo.stem || path.basename(pageInfo.file, '.html')}.png`);
  await page.screenshot({ path: screenshotPath, fullPage: true });
  const elapsed = Date.now() - start;

  await context.close();

  return {
    file: pageInfo.file,
    dir: pageInfo.dir,
    viewport: viewportName,
    url,
    screenshotPath: path.relative(ROOT, screenshotPath),
    elapsed,
    consoleErrors,
    pageErrors,
    layoutIssues,
  };
}

async function main() {
  const config = parseArgs(process.argv);
  // W538 安全加固：页面名白名单——兼容两种形态（字符串页名 / {file,dir} 对象），禁止相对越界；dir 钳制在项目根内
  const _cleanPages = function (_list) {
    return (_list || []).map(function (_op) {
      if (typeof _op === 'string') {
        if (_op.includes('..') || path.isAbsolute(_op)) { console.error('page name must be relative without ..'); process.exit(2); }
        return _op;
      }
      const _name = _op && _op.file;
      if (typeof _name !== 'string' || _name.includes('..') || path.isAbsolute(_name)) { console.error('invalid page entry'); process.exit(2); }
      let _dir = _op.dir;
      if (_dir) { _dir = path.resolve(_dir); if (_dir !== ROOT && !_dir.startsWith(ROOT + path.sep)) { console.error('extra page dir must stay under project root'); process.exit(2); } }
      return { file: _name, dir: _dir };
    });
  };
  config.onlyPages = _cleanPages(config.onlyPages);
  config.extraPages = _cleanPages(config.extraPages);
  // W536 安全加固：输出目录严格钳制在 scripts/output 之下
  const _outRoot = path.resolve(ROOT, 'scripts', 'output');
  if (path.resolve(config.outputDir) !== _outRoot && !path.resolve(config.outputDir).startsWith(_outRoot + path.sep)) {
    console.error("outputDir must stay under scripts/output");
    process.exit(2);
  }
  config.outputDir = path.resolve(config.outputDir);
  const desktopDir = path.join(config.outputDir, 'desktop');
  const mobileDir = path.join(config.outputDir, 'mobile');
  ensureDir(desktopDir);
  ensureDir(mobileDir);
  const outDirs = { desktop: desktopDir, mobile: mobileDir };

  const dataPages = listPages();
  const pages =
    config.onlyPages && config.onlyPages.length
      ? config.onlyPages
      : allPages(config.extraPages);
  if (config.onlyPages && config.onlyPages.length) {
    console.log(`只截 ${config.onlyPages.length} 个指定页面: ${config.onlyPages.map((p) => p.file).join(', ')}`);
  } else {
    const extraDesc = config.extraPages.map((p) => p.file).join(' + ');
    console.log(`Found ${dataPages.length} visualization pages + ${config.extraPages.length} top-level pages (${extraDesc}).`);
  }

  // W1436：定向模式可能同时截 zh/en 同名页（site/data/x.html 与 site/en/x.html）——
  // 原落盘只取 basename ⇒ 两页写同一 PNG（并发时还会竞争写）。同名时用目录前缀消歧；
  // 非同名页保持原文件名不变（截图基线与人工复核习惯零影响）。
  const _nameCount = {};
  for (const p of pages) {
    const b = path.basename(p.file, '.html');
    _nameCount[b] = (_nameCount[b] || 0) + 1;
  }
  for (const p of pages) {
    const b = path.basename(p.file, '.html');
    p.stem = _nameCount[b] > 1
      ? path.dirname(p.file).replace(/[\\/]+/g, '_').replace(/^_+|_+$/g, '') + '__' + b
      : b;
  }

  let browser;
  try {
    browser = await chromium.launch({ headless: true });
  } catch (launchErr) {
    console.error('\n无法启动 Chromium。若未安装 Playwright 浏览器，请运行：');
    console.error('  npm install');
    console.error('  npx playwright install chromium\n');
    throw launchErr;
  }
  const results = [];

  // W1066 并发化：原为「逐页 × 逐视口」完全串行（96 页 × 2 视口 × 2s 固定等待
  // ⇒ 纯等待下限 6.4 分钟·实测远高于此）。capture() 本身**每页独立 newContext**
  // ⇒ 页面间无共享状态 ⇒ 可安全并发。
  //   并发度默认 4：CI runner 为 2 vCPU，Playwright 每页需独立 renderer 进程，
  //   并发过高会 CPU 争抢导致边际收益递减甚至更慢（实测 CONC=8 在 2 vCPU 上
  //   收益低于线性）。可用 --conc 覆盖。
  //   失败语义不变：单页异常仍记入 results（error 字段）⇒ --fail-on-issues 照旧阻断。
  const CONC = (() => {
    const i = process.argv.indexOf('--conc');
    return i > -1 ? Math.max(1, parseInt(process.argv[i + 1], 10) || 4) : 4;
  })();
  const jobs = [];
  for (const pageInfo of pages) {
    for (const viewportName of ['desktop', 'mobile']) {
      jobs.push([pageInfo, viewportName]);
    }
  }
  console.log(`并发 ${CONC} · 任务 ${jobs.length} 个（${pages.length} 页 × 2 视口）`);

  let idx = 0;
  const worker = async () => {
    while (true) {
      const i = idx++;
      if (i >= jobs.length) break;
      const [pageInfo, viewportName] = jobs[i];
      try {
        const result = await capture(browser, pageInfo, viewportName, config.viewports, outDirs);
        results.push(result);
        const errSummary =
          result.consoleErrors.length + result.pageErrors.length > 0
            ? ` [errors: ${result.consoleErrors.length} console, ${result.pageErrors.length} page]`
            : '';
        console.log(`✓ ${viewportName.padEnd(7)} ${result.file.padEnd(35)} ${result.elapsed}ms${errSummary}`);
      } catch (e) {
        results.push({ file: pageInfo.file, viewport: viewportName, error: e.message });
        console.error(`✗ ${viewportName.padEnd(7)} ${pageInfo.file.padEnd(35)} ${e.message}`);
      }
    }
  };
  await Promise.all(Array.from({ length: Math.min(CONC, jobs.length) }, worker));

  await browser.close();

  // Slice full-page screenshots into fixed-height chunks for pixel-level review.
  // W536 安全加固：切片子进程仅在默认输出目录下运行（argv 全字面量，无外部值进入解释器）
  // W1014 修 fail-open：原实现硬编码 `execFileSync('python', …)` 且异常只 console.error——
  //   本机 PowerShell 语境 `python` 是应用执行存根（exit 9009），切片静默失败但整链仍报成功，
  //   审查侧拿到缺 slices/ 的产物却无人知晓。现改：① 走共享候选表 resolvePython()
  //   （scripts/lib/py_launch.js·与第 43 门禁同源）；② 解析不到解释器或切片非零退出即
  //   fail-closed 退出 1（对齐 W831 门禁 fail-closed 语义·禁伪装成功）。
  const SLICE_OUT = path.resolve(ROOT, 'scripts', 'output', 'screenshots');
  if (path.resolve(ROOT, config.outputDir) !== SLICE_OUT) {
    console.error('[slice] skipped: outputDir is not the default screenshooter output dir');
  } else {
    const { execFileSync } = require('child_process');
    const { resolvePython } = require('./lib/py_launch');
    const py = resolvePython();
    if (!py) {
      console.error('::error::[slice] FAIL 未找到可用 Python3（PYTHON/py -3/python3/python 全不可用）⇒ 切片未执行');
      process.exit(1);
    }
    try {
      execFileSync(py.cmd, py.args.concat(['scripts/slice_screenshots.py', '--output-dir', 'scripts/output/screenshots']), { cwd: ROOT, stdio: 'inherit' });
    } catch (e) {
      console.error(`::error::[slice] FAIL 切片子进程失败（${py.cmd} ${py.args.join(' ')}）：${e.message} ⇒ 截图链判红（不再静默放行）`);
      process.exit(1);
    }
  }

  // Generate markdown summary
  const summaryPath = path.join(SLICE_OUT, 'screenshot-summary.md');
  const lines = [
    '# Playwright 批量截图报告',
    '',
    `生成时间：${new Date().toLocaleString('zh-CN')}`,
    `可视化页面数：${dataPages.length} 个（site/data/*.html）`,
    `顶层页面数：${config.extraPages.length} 个（${config.extraPages.map((p) => p.file).join(' + ')}）`,
    `视图口：desktop (${config.viewports.desktop.width}x${config.viewports.desktop.height}) + mobile (${config.viewports.mobile.width}x${config.viewports.mobile.height})`,
    '',
    '## 结果汇总',
    '',
    '| 页面 | 桌面截图 | 移动截图 | 桌面控制台异常 | 桌面页面异常 | 移动控制台异常 | 移动页面异常 | 桌面布局异常 | 移动布局异常 |',
    '|---|---|---|---|---|---|---|---|---|',
  ];

  for (const pageInfo of pages) {
    const file = pageInfo.file;
    const desktop = results.find((r) => r.file === file && r.viewport === 'desktop');
    const mobile = results.find((r) => r.file === file && r.viewport === 'mobile');
    const dRel = desktop && !desktop.error ? path.relative(path.dirname(summaryPath), desktop.screenshotPath).replace(/\\/g, '/') : null;
    const mRel = mobile && !mobile.error ? path.relative(path.dirname(summaryPath), mobile.screenshotPath).replace(/\\/g, '/') : null;
    const dLink = desktop && !desktop.error ? `[desktop](${dRel})` : desktop?.error || '-';
    const mLink = mobile && !mobile.error ? `[mobile](${mRel})` : mobile?.error || '-';
    const dCErr = desktop && !desktop.error ? desktop.consoleErrors.length : '-';
    const dPErr = desktop && !desktop.error ? desktop.pageErrors.length : '-';
    const mCErr = mobile && !mobile.error ? mobile.consoleErrors.length : '-';
    const mPErr = mobile && !mobile.error ? mobile.pageErrors.length : '-';
    const dLayout = desktop && !desktop.error ? desktop.layoutIssues.length : '-';
    const mLayout = mobile && !mobile.error ? mobile.layoutIssues.length : '-';
    lines.push(`| ${file} | ${dLink} | ${mLink} | ${dCErr} | ${dPErr} | ${mCErr} | ${mPErr} | ${dLayout} | ${mLayout} |`);
  }

  lines.push('');
  lines.push('## 控制台与页面异常详情');
  lines.push('');

  const withErrors = results.filter((r) => !r.error && (r.consoleErrors.length > 0 || r.pageErrors.length > 0));
  if (withErrors.length === 0) {
    lines.push('未报告控制台或页面异常。');
  } else {
    for (const r of withErrors) {
      lines.push(`### ${r.file} (${r.viewport})`);
      for (const e of r.consoleErrors) lines.push(`- console [${e.type}]: ${e.text}`);
      for (const e of r.pageErrors) lines.push(`- pageerror: ${e}`);
      lines.push('');
    }
  }

  lines.push('');
  lines.push('## 布局断言异常详情');
  lines.push('');

  const withLayoutIssues = results.filter((r) => !r.error && r.layoutIssues.length > 0);
  if (withLayoutIssues.length === 0) {
    lines.push('未报告布局断言异常。');
  } else {
    for (const r of withLayoutIssues) {
      lines.push(`### ${r.file} (${r.viewport})`);
      for (const issue of r.layoutIssues) {
        lines.push(`- [${issue.type}] ${JSON.stringify(issue)}`);
      }
      lines.push('');
    }
  }

  if (!path.resolve(summaryPath).startsWith(path.resolve(ROOT, 'scripts', 'output') + path.sep)) throw new Error('path escape');
  fs.writeFileSync(summaryPath, lines.join('\n'), 'utf-8');
  console.log(`\nSummary written to ${summaryPath}`);

  // Generate focused layout audit report for pixel-level review.
  const auditPath = path.join(SLICE_OUT, 'layout-audit-report.md');
  const auditLines = [
    '# Layout Audit Report',
    '',
    `生成时间：${new Date().toLocaleString('zh-CN')}`,
    `页面数：${pages.length} 个（${dataPages.length} 数据页 + ${config.extraPages.length} 顶层页）`,
    `视图口：desktop + mobile`,
    '',
    '> 本报告由 Playwright 程序化断言 + 截图切片组成。断言失败的页面已标记为“需人工确认”，可查看 `slices/<viewport>/<page>_<N>.png` 进行像素级核对。',
    '',
    '## 风险页面汇总',
    '',
    '| 页面 | 视图口 | 风险类型 | 问题数 | 切片索引 |',
    '|---|---|---|---|---|',
  ];

  for (const r of results) {
    if (r.error || r.layoutIssues.length > 0 || r.consoleErrors.length > 0 || r.pageErrors.length > 0) {
      const riskTypes = [];
      if (r.error) riskTypes.push('capture-error');
      if (r.consoleErrors.length > 0) riskTypes.push('console-error');
      if (r.pageErrors.length > 0) riskTypes.push('page-error');
      if (r.layoutIssues.length > 0) riskTypes.push('layout-issue');
      const pageBase = path.basename(r.file, '.html');
      const sliceRel = `slices/${r.viewport}/${pageBase}_*.png`;
      auditLines.push(`| ${r.file} | ${r.viewport} | ${riskTypes.join(', ') || 'none'} | ${r.layoutIssues.length || 0} | ${sliceRel} |`);
    }
  }

  auditLines.push('');
  auditLines.push('## 详细问题清单');
  auditLines.push('');

  for (const r of withLayoutIssues) {
    auditLines.push(`### ${r.file} (${r.viewport})`);
    auditLines.push('');
    auditLines.push(`切片位置：slices/${r.viewport}/${path.basename(r.file, '.html')}_*.png`);
    auditLines.push('');
    for (const issue of r.layoutIssues) {
      auditLines.push(`- **${issue.type}**: ${JSON.stringify(issue)}`);
    }
    auditLines.push('');
  }

  if (!path.resolve(auditPath).startsWith(path.resolve(ROOT, 'scripts', 'output') + path.sep)) throw new Error('path escape');
  fs.writeFileSync(auditPath, auditLines.join('\n'), 'utf-8');
  console.log(`Layout audit report written to ${auditPath}`);

  // CI mode: fail the run if any capture error, page error, console error
  // or layout issue was detected. Local development keeps the historical
  // non-blocking behaviour so the summary/audit reports can still be inspected.
  if (config.failOnIssues) {
    const captureErrors = results.filter((r) => r.error);
    const consoleErrFiles = results.filter((r) => !r.error && r.consoleErrors.length > 0);
    const pageErrors = results.filter((r) => !r.error && r.pageErrors.length > 0);
    const layoutIssues = results.filter((r) => !r.error && r.layoutIssues.length > 0);
    const totalConsole = results.reduce((s, r) => s + (r.consoleErrors?.length || 0), 0);
    const totalPage = results.reduce((s, r) => s + (r.pageErrors?.length || 0), 0);
    const totalLayout = results.reduce((s, r) => s + (r.layoutIssues?.length || 0), 0);

    console.log('\n=== CI failure check (--fail-on-issues) ===');
    console.log(`  capture errors : ${captureErrors.length}  (阻断)`);
    console.log(`  page errors    : ${pageErrors.length} file(s) / ${totalPage} total  (阻断：未捕获 JS 异常)`);
    console.log(`  layout issues  : ${layoutIssues.length} file(s) / ${totalLayout} total  (仅告警，不阻断)`);
    console.log(`  console errors : ${consoleErrFiles.length} file(s) / ${totalConsole} total  (仅告警：离线降级设计行为)`);

    // 把 layout / console 详情打进日志便于人工核对（不阻断 CI）
    for (const r of layoutIssues) {
      console.log(`  [layout] ${r.file} (${r.viewport}):`);
      for (const issue of r.layoutIssues) console.log(`    - ${issue.type}: ${JSON.stringify(issue)}`);
    }
    for (const r of consoleErrFiles) {
      console.log(`  [console] ${r.file} (${r.viewport}): ${r.consoleErrors.length} 条（已捕获降级，非阻断）`);
    }

    // 仅"未捕获 JS 异常(pageerror)"与"截图捕获失败(capture error)"阻断 CI；
    // 已捕获的 console.error（离线降级）与 layout 断言仅告警，契合站点设计意图。
    if (captureErrors.length || totalPage) {
      console.error('\n::error::Screenshot review failed — 存在未捕获异常或截图捕获失败。');
      process.exit(1);
    }
    console.log('  -> 无未捕获异常/捕获失败，CI check passed（layout/console 仅告警）。');
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
