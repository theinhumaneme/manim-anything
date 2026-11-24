// Serve public/ with the real headers from static/_headers ("/*" block) and load a page in
// headless Chrome: reports CSP violations, broken images, and saves light/dark screenshots.
// Usage: [SITE_PUBLIC=<built dir>] node scripts/check-page.mjs /blog/patterns/state-pattern/ out-prefix
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
import puppeteer from 'puppeteer';
const [route = '/', prefix = 'page'] = process.argv.slice(2);
const root = path.resolve(process.env.SITE_PUBLIC || 'public'); // SITE_PUBLIC: per-job build dir for parallel work
const headers = {}; let inAll = false;
for (const line of fs.readFileSync('static/_headers', 'utf8').split('\n')) {
  if (/^\S/.test(line)) inAll = line.trim() === '/*';
  else if (inAll && line.includes(':')) { const i = line.indexOf(':'); headers[line.slice(0, i).trim()] = line.slice(i + 1).trim(); }
}
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.mp4': 'video/mp4', '.json': 'application/json', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html');
  if (!fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { ...headers, 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(0);
const url = `http://localhost:${server.address().port}${route}`;
const browser = await puppeteer.launch({ headless: 'shell' });
const problems = [];
for (const mode of ['light', 'dark']) {
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900 });
  page.on('console', (m) => { if (/Content Security Policy|Refused/i.test(m.text())) problems.push(`[${mode}] ${m.text()}`); });
  await page.evaluateOnNewDocument((m) => localStorage.setItem('theme', m), mode);
  await page.goto(url, { waitUntil: 'networkidle0' });
  await page.evaluate((m) => document.documentElement.setAttribute('data-bs-theme', m), mode);
  await page.evaluate(async () => { for (const img of document.querySelectorAll('img')) { img.loading = 'eager'; } window.scrollTo(0, document.body.scrollHeight); await new Promise(r => setTimeout(r, 800)); window.scrollTo(0, 0); });
  await new Promise((r) => setTimeout(r, 500));
  const broken = await page.evaluate(() => [...document.querySelectorAll('figure.mermaid-diagram img')]
    .filter((i) => getComputedStyle(i).display !== 'none' && !(i.complete && i.naturalWidth > 0)).map((i) => i.src));
  const shown = await page.evaluate(() => [...document.querySelectorAll('figure.mermaid-diagram img')].filter((i) => getComputedStyle(i).display !== 'none').length);
  broken.forEach((b) => problems.push(`[${mode}] broken image ${b}`));
  console.log(`${mode}: ${shown} diagrams visible, ${broken.length} broken`);
  await page.screenshot({ path: `${prefix}-${mode}.png`, fullPage: true });
  await page.close();
}
await browser.close(); server.close();
console.log(problems.length ? problems.join('\n') : 'no CSP violations');
