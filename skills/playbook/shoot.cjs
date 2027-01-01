/**
 * Expo の Web 版（dist）を開いて画面を撮り、エラーを数える。
 * 使い方：node shoot.cjs [--dist dist] [--out shots] [--routes /,/settings] [--seed seed.json]
 * --routes を省くと、src/app の画面ファイルから道すじを作る（[id] の画面は飛ばして知らせる）
 * 問題があれば終了コード 1
 */
const fs = require('fs');
const http = require('http');
const path = require('path');
const { chromium } = require('playwright');

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i < 0 ? def : process.argv[i + 1]; };
const DIST = path.resolve(arg('dist', 'dist'));
const OUT = path.resolve(arg('out', 'shots'));
const SEED = arg('seed') ? JSON.parse(fs.readFileSync(arg('seed'), 'utf8')) : {};
const SETS = [['dark384', 384, 'dark'], ['light320', 320, 'light']];
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.wasm': 'application/wasm', '.mp4': 'video/mp4' };
const BAD_TEXT = /undefined|\bNaN\b|Invalid Date|\[object Object\]|Unmatched Route/;

function routesFromFiles() {
  const root = ['src/app', 'app'].find((d) => fs.existsSync(d));
  if (!root) throw new Error('src/app が無い。--routes で画面を渡す');
  const routes = [], skipped = [];
  const walk = (dir, base) => {
    for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
      if (f.isDirectory()) { walk(path.join(dir, f.name), /^\(.*\)$/.test(f.name) ? base : `${base}/${f.name}`); continue; }
      if (!/\.(tsx|jsx)$/.test(f.name) || /^[_+]/.test(f.name)) continue;
      const name = f.name.replace(/(\.web|\.native|\.ios|\.android)?\.\w+$/, '');
      const r = name === 'index' ? base || '/' : `${base}/${name}`;
      (r.includes('[') ? skipped : routes).push(r);
    }
  };
  walk(root, '');
  if (skipped.length) console.log(`飛ばした画面（--routes で実際の id を渡す）：${skipped.join(' ')}`);
  return [...new Set(routes)];
}

function serve() {
  const server = http.createServer((req, res) => {
    const p = path.join(DIST, decodeURIComponent(req.url.split('?')[0]));
    const candidates = [p, p + '.html', path.join(p, 'index.html')];
    let file = p.startsWith(DIST) && candidates.find((f) => fs.existsSync(f) && fs.statSync(f).isFile());
    if (!file && path.extname(p)) { res.writeHead(404); res.end(); return; }
    file = file || path.join(DIST, 'index.html');
    res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

(async () => {
  if (!fs.existsSync(path.join(DIST, 'index.html'))) throw new Error(`${DIST} に index.html が無い。先に npx expo export --platform web`);
  const routes = arg('routes') ? arg('routes').split(',') : routesFromFiles();
  fs.mkdirSync(OUT, { recursive: true });
  const server = await serve();
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch();
  let bad = 0;
  for (const [tag, width, colorScheme] of SETS) {
    const ctx = await browser.newContext({ viewport: { width, height: 832 }, locale: 'ja-JP', timezoneId: 'Asia/Tokyo', colorScheme });
    await ctx.addInitScript((seed) => { for (const [k, v] of Object.entries(seed)) if (localStorage.getItem(k) === null) localStorage.setItem(k, v); }, SEED);
    const shots = [];
    for (const route of routes) {
      const page = await ctx.newPage();
      const problems = [];
      page.on('pageerror', (e) => problems.push('落ちた：' + e.message));
      page.on('console', (m) => { if (m.type() === 'error') problems.push('エラー：' + m.text().slice(0, 200)); });
      page.on('response', (r) => { if (r.status() === 404) problems.push('無いファイル：' + r.url().replace(base, '')); });
      await page.goto(base + route);
      await page.waitForTimeout(1000);
      const text = await page.evaluate(() => document.body.innerText);
      const hit = text.match(BAD_TEXT);
      if (hit) problems.push('おかしな文字：' + hit[0]);
      if (!text.trim()) problems.push('画面に文字が 1 つも無い');
      const file = path.join(OUT, `${tag}-${route.replace(/\W+/g, '_').replace(/^_|_$/g, '') || 'home'}.png`);
      await page.screenshot({ path: file });
      shots.push([route, file]);
      if (problems.length) { bad++; console.log(`NG ${tag} ${route}\n  ${[...new Set(problems)].join('\n  ')}`); }
      await page.close();
    }
    const sheet = await browser.newPage({ viewport: { width: 1200, height: 800 } });
    const cells = shots.map(([r, f]) => `<figure><img src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"><figcaption>${r}</figcaption></figure>`).join('');
    await sheet.setContent(`<style>body{margin:8px;background:#999;display:flex;flex-wrap:wrap;gap:8px;font:14px sans-serif}figure{margin:0}img{width:${width === 320 ? 224 : 228}px;display:block}</style>${cells}`);
    await sheet.screenshot({ path: path.join(OUT, `sheet-${tag}.png`), fullPage: true });
    await ctx.close();
  }
  await browser.close();
  server.close();
  console.log(`${routes.length} 画面 × ${SETS.length} 通り：問題のある画面 ${bad}。一覧の画像 ${path.join(OUT, 'sheet-*.png')} を目で見る`);
  process.exit(bad ? 1 : 0);
})().catch((e) => { console.error(e.message); process.exit(2); });
