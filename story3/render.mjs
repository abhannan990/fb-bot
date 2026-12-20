// three.js reel renderer: drives story3/engine.js in headless Chromium (software GL works; no GPU needed).
//   one scene:   node story3/render.mjs --scene probe --seconds 3 --fps 30 --w 1080 --h 1920 --out /tmp/f
//   a reel part: node story3/render.mjs --timeline tl.json --part 0 --parts 4 --out /tmp/frames   (b00_0000.jpg ...)
//   test frames: node story3/render.mjs --timeline tl.json --only 0,3@1.5 --out /tmp/t              (test_00.jpg ...)
// Frames of a reel are dealt round-robin across parts, so every machine gets the same amount of work.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.dirname(here);
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const w = +arg('w', 720), h = +arg('h', 1280), out = arg('out', '/tmp/story3'), timeline = arg('timeline');
const fps = +arg('fps', timeline ? 24 : 30), part = +arg('part', 0), parts = +arg('parts', 1), only = arg('only');
const opts = JSON.parse(arg('opts', '{}'));
fs.mkdirSync(out, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary',
                '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.otf': 'font/otf', '.hdr': 'application/octet-stream' };
const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-webgl',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: w, height: h } });
let failed = false;
page.on('console', m => { if (!/GL Driver|GPU stall/.test(m.text())) console.log('[page]', m.text()); });
page.on('pageerror', e => { failed = true; console.log('[page error]', e.message); });
await page.goto(`http://127.0.0.1:${server.address().port}/story3/page.html`);
await page.waitForFunction(() => typeof window.setup === 'function');
const info = await page.evaluate(([w, h]) => window.setup(w, h), [w, h]);
console.log('renderer', info.gpu);

const save = async (t, file) => {
  const url = await page.evaluate(t => window.frame(t), t);
  fs.writeFileSync(path.join(out, file), Buffer.from(url.split(',')[1], 'base64'));
};
const load = (name, dur) => page.evaluate(([n, d, o]) => window.load(n, d, o), [name, dur, opts]);
const stats = [];

if (!timeline) {
  const scene = arg('scene', 'probe'), secs = +arg('seconds', 3), n = Math.round(secs * fps);
  await load(scene, secs);
  for (let i = 0; i < n; i++) { const a = Date.now(); await save(i / fps, `f_${String(i).padStart(4, '0')}.jpg`); stats.push((Date.now() - a) / 1000); }
} else {
  const tl = JSON.parse(fs.readFileSync(timeline, 'utf8'));
  const sceneOf = b => (b.s3 && b.s3.scene) || 'probe';
  if (only) {
    const [list, at] = only.split('@');
    for (const i of list.split(',').map(Number)) { const b = tl.beats[i]; await load(sceneOf(b), b.dur);
      const t = Math.min(+at, b.dur - 0.01); await save(t, `test_${String(i).padStart(2, '0')}.jpg`); console.log('test', i, sceneOf(b), t); }
  } else {
    let g = 0;
    for (const b of tl.beats) {
      if (b.a && b.a.scene) continue;      // a Blender hero shot (story/look_a.py renders it)
      const n = Math.max(1, Math.ceil(b.dur * fps)), mine = [];
      for (let f = 0; f < n; f++) if ((g + f) % parts === part) mine.push(f);
      g += n;
      const todo = mine.filter(f => !fs.existsSync(path.join(out, `b${String(b.i).padStart(2, '0')}_${String(f).padStart(4, '0')}.jpg`)));
      if (!todo.length) continue;
      await load(sceneOf(b), b.dur);
      const a = Date.now();
      for (const f of todo) await save(f / fps, `b${String(b.i).padStart(2, '0')}_${String(f).padStart(4, '0')}.jpg`);
      const each = (Date.now() - a) / 1000 / todo.length; stats.push(each);
      console.log(`beat ${b.i} ${sceneOf(b)}: ${todo.length} frames, ${each.toFixed(2)} s each`);
    }
  }
}
if (stats.length) {
  const avg = stats.slice(stats.length > 1 && !timeline ? 1 : 0).reduce((a, b) => a + b, 0) / Math.max(1, stats.length - (stats.length > 1 && !timeline ? 1 : 0));
  console.log(JSON.stringify({ w, h, avg_s: +avg.toFixed(3), gpu: info.gpu }));
  fs.writeFileSync(path.join(out, 'speed.json'), JSON.stringify({ w, h, avg_s: avg, gpu: info.gpu }));
}
await browser.close(); server.close();
if (failed) process.exit(1);
