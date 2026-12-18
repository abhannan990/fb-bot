// node render.mjs SHOT OUTDIR SECONDS [fps=30] [stills=t1,t2]  -> OUTDIR/f0001.png ...
import { chromium } from 'playwright'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const types = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => { const p = path.resolve(ROOT, '.' + path.posix.normalize('/' + decodeURIComponent(req.url.split('?')[0])));
  if (!p.startsWith(ROOT)) { res.writeHead(403); res.end(); return; } fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); }); }).listen(0, '127.0.0.1');
await new Promise(ok => server.once('listening', ok)); const port = server.address().port;
const [shot, out, secs, fps = '30', stills] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: process.env.CH || undefined, executablePath: process.env.CHROME || undefined, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } }); page.on('pageerror', e => console.log('[pageerror]', e.message)); page.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${port}/index.html?shot=${shot}`); await page.waitForFunction(() => window.ready); await page.evaluate(() => document.fonts.ready);
const ts = stills ? stills.split(',').map(Number) : Array.from({ length: Math.round(+secs * +fps) }, (_, i) => i / +fps);
for (let i = 0; i < ts.length; i++) { await page.evaluate(t => window.renderAt(t), ts[i]); await page.screenshot({ path: path.join(out, `f${String(i + 1).padStart(4, '0')}.png`) }); }
await browser.close(); server.close();
