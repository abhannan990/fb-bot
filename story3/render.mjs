// node story3/render.mjs --scene probe --seconds 3 --fps 30 --w 1080 --h 1920 --out /tmp/f
// Serves story3/ on localhost, drives engine.js in headless Chromium, writes f_0000.jpg...
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const scene = arg('scene', 'probe'), fps = +arg('fps', 30), secs = +arg('seconds', 3);
const w = +arg('w', 1080), h = +arg('h', 1920), out = arg('out', '/tmp/story3');
const start = +arg('start', 0), opts = JSON.parse(arg('opts', '{}'));
const gpu = arg('gl', 'swiftshader');   // swiftshader | egl | default
fs.mkdirSync(out, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
                '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const server = http.createServer((req, res) => {
  const p = path.join(here, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(here) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const flags = ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-webgl'];
if (gpu === 'swiftshader') flags.push('--use-angle=swiftshader', '--enable-unsafe-swiftshader');
if (gpu === 'egl') flags.push('--use-gl=angle', '--use-angle=gl-egl');
const browser = await chromium.launch({ args: flags });
const page = await browser.newPage({ viewport: { width: w, height: h } });
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => console.log('[page error]', e.message));
await page.goto(`http://127.0.0.1:${port}/page.html`);
await page.waitForFunction(() => typeof window.setup === 'function');
const t0 = Date.now();
const info = await page.evaluate(([s, w, h, o]) => window.setup(s, w, h, o), [scene, w, h, opts]);
console.log('setup', ((Date.now() - t0) / 1000).toFixed(1), 's', JSON.stringify(info));

const n = Math.round(secs * fps), times = [];
for (let i = 0; i < n; i++) {
  const a = Date.now();
  const url = await page.evaluate(t => window.frame(t), start + i / fps);
  fs.writeFileSync(path.join(out, `f_${String(i).padStart(4, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
  times.push((Date.now() - a) / 1000);
}
const avg = times.slice(1).reduce((a, b) => a + b, 0) / Math.max(1, times.length - 1);
console.log(JSON.stringify({ scene, w, h, frames: n, first_s: times[0], avg_s: +avg.toFixed(3),
                             fps_rendered: +(1 / avg).toFixed(2), gpu: info.gpu }));
fs.writeFileSync(path.join(out, 'speed.json'), JSON.stringify({ scene, w, h, frames: n, avg_s: avg, gpu: info.gpu }));
await browser.close(); server.close();
