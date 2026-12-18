/* deploy_smoke.js — 部署态冒烟：本地起静态服务后抽页断言无 4xx/5xx、无 pageerror。
 *
 * **W1472 重建**（血缘：`archive/scripts/batches/misc/_deploy_smoke.js`·W563/A-3 原件已随 W735
 * 归档）。坑表 data-trust L19 的纪律是「凡改数据装载层 / fetch 链路的批次，收尾必跑部署冒烟」——
 * 原件归档后该纪律**无现役承接**（W1471 全量锚点核验发现），本脚本补回。
 *
 * **相比原件的三处改进**：
 *   ① **自动起服务**——原件要求先手工 `python -m http.server 8000 --directory site`，忘了就全红；
 *      本版用 Node 内置 http 起临时端口（零依赖·用完即关），不再依赖 py 在 PATH。
 *   ② **可指范围**——`--pages a.html,b.html` 只抽改动页（收尾链时间纪律：只跑受影响面）。
 *   ③ **外部基址**——`--base http://…` 直接打已部署站点（原件只能打本地）。
 *
 * 用法：
 *   node scripts/deploy_smoke.js                        # 内置服务 + 默认抽样页
 *   node scripts/deploy_smoke.js --pages data/x.html    # 只抽指定页
 *   node scripts/deploy_smoke.js --base https://…/      # 打外部站点
 * 退出码 0 = 全通过；1 = 有页失败；2 = 环境问题（无 playwright / 服务起不来）。
 */
const fs = require('fs');
const http = require('http');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const SITE = path.join(ROOT, 'site');

// 默认抽样面：覆盖「数据装载 / fetch 链路」六类代表页（与原件一致，均为现役页）
const DEFAULT_PAGES = [
  'data/chapter-stats.html',
  'data/81-hardships.html',
  'data/character-appearance.html',
  'data/journey-geo-semiotics.html',
  'en/social-media.html',
  'data/relationships.html',
];

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.jsonl': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
};

function parseArgs(argv) {
  const out = { pages: null, base: null };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--pages' && argv[i + 1]) out.pages = argv[++i].split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--base' && argv[i + 1]) out.base = argv[++i];
  }
  return out;
}

// Chromium 禁止导航到的端口（net::ERR_UNSAFE_PORT）——系统临时端口偶尔命中
// （W1506 实证：本机临时端口落到 5061 ⇒ page.goto 报 net::ERR_UNSAFE_PORT）。
// 来源：Chromium net/base/port_util.cc kRestrictedPorts。
const UNSAFE_PORTS = new Set([
  1, 7, 9, 11, 13, 15, 17, 19, 20, 21, 22, 23, 25, 37, 42, 43, 53, 69, 77, 79, 87, 95,
  101, 102, 103, 104, 109, 110, 111, 113, 115, 117, 119, 123, 135, 137, 139, 143, 161,
  179, 389, 427, 465, 512, 513, 514, 515, 526, 530, 531, 532, 540, 548, 554, 556, 563,
  587, 601, 636, 989, 990, 993, 995, 1719, 1720, 1723, 2049, 3659, 4045, 5060, 5061,
  6000, 6566, 6665, 6666, 6667, 6668, 6669, 6697, 10080,
]);

/** 起 Node 内置静态服务（监听 127.0.0.1 随机端口）·返回 { server, base }。 */
function startStaticServer(docRoot) {
  const makeServer = () => http.createServer((req, res) => {
    const rel = decodeURIComponent((req.url || '/').split('?')[0]).replace(/^\/+/, '');
    const file = path.join(docRoot, rel);
    // 目录穿越防护
    if (!file.startsWith(docRoot)) {
      res.writeHead(403).end('forbidden');
      return;
    }
    fs.stat(file, (err, st) => {
      if (err || !st.isFile()) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('not found');
        return;
      }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
  });
  return new Promise((resolve, reject) => {
    let tries = 0;
    const listen = () => {
      const server = makeServer();
      server.on('error', reject);
      server.listen(0, '127.0.0.1', () => {
        const { port } = server.address();
        if (UNSAFE_PORTS.has(port) && tries < 8) {
          // 临时端口撞 Chromium 禁用端口：关掉重听，不把环境端口问题报成页面失败
          tries += 1;
          server.close(() => listen());
          return;
        }
        resolve({ server, base: `http://127.0.0.1:${port}/` });
      });
    };
    listen();
  });
}

function loadChromium() {
  try {
    return require('playwright').chromium;
  } catch {
    return require(path.join(__dirname, 'node_modules', 'playwright')).chromium;
  }
}

(async () => {
  const args = parseArgs(process.argv.slice(2));
  const pages = args.pages && args.pages.length ? args.pages : DEFAULT_PAGES;

  let chromium;
  try {
    chromium = loadChromium();
  } catch (e) {
    console.error('[deploy_smoke] playwright 不可用（环境问题·非页面缺陷）：' + e.message);
    process.exit(2);
  }

  let server = null;
  let base = args.base;
  if (!base) {
    if (!fs.existsSync(SITE)) {
      console.error('[deploy_smoke] site/ 不存在（环境问题）');
      process.exit(2);
    }
    try {
      const started = await startStaticServer(SITE);
      server = started.server;
      base = started.base;
    } catch (e) {
      console.error('[deploy_smoke] 内置静态服务起不来：' + e.message);
      process.exit(2);
    }
  }
  if (!base.endsWith('/')) base += '/';

  const browser = await chromium.launch();
  let fail = 0;
  try {
    for (const p of pages) {
      const page = await browser.newPage();
      const bad = [];
      page.on('response', (r) => {
        if (r.status() >= 400) bad.push(r.status() + ' ' + r.url());
      });
      page.on('pageerror', (e) => bad.push('pageerror ' + e.message));
      try {
        await page.goto(base + p, { waitUntil: 'networkidle', timeout: 30000 });
        await page.waitForTimeout(800); // 给懒加载 / 首屏渲染余量
      } catch (e) {
        bad.push('goto ' + e.message.split('\n')[0]);
      }
      const ok = bad.length === 0;
      console.log((ok ? 'OK  ' : 'FAIL') + ' ' + p + (ok ? '' : '  -> ' + bad.slice(0, 4).join(' | ')));
      if (!ok) fail++;
      await page.close();
    }
  } finally {
    await browser.close();
    if (server) server.close();
  }
  process.exit(fail ? 1 : 0);
})();
