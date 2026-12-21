// Usage:
//   node render.mjs stills 0.5,3,7.2 out_dir      -> PNG stills
//   node render.mjs video out.mp4 [fps] [from] [to] -> frames piped to ffmpeg (no audio)
import { chromium } from 'playwright';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url)); // decodes %20 etc., so paths with spaces work
const types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.m4a': 'audio/mp4', '.json': 'application/json', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  let p;
  try { p = path.resolve(ROOT, '.' + path.posix.normalize('/' + decodeURIComponent(req.url.split('?')[0]))); } catch { res.writeHead(400); res.end(); return; }
  // only serve files inside the engine folder
  if (p.includes('\0') || (p !== ROOT && !p.startsWith(ROOT + path.sep))) { res.writeHead(403); res.end(); return; }
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); });
}).listen(0, '127.0.0.1'); // loopback only: the render server never needs to be reachable from the network
if (!server.listening) await new Promise((ok, fail) => { server.once('listening', ok); server.once('error', fail); });
const port = server.address().port;

// GL=swiftshader forces software WebGL (slow, but works on machines without a usable GPU)
const GL = process.env.GL === 'swiftshader' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--enable-gpu'];
// On Windows use the installed Chrome, falling back to Playwright's Chromium when it isn't there.
// ANIM_BROWSER=msedge / chrome / bundled picks one (not BROWSER: many Linux shells already set that to e.g. firefox).
const BR = process.env.ANIM_BROWSER || (process.platform === 'win32' ? 'chrome' : 'bundled');
const launch = br => chromium.launch({ ...(br === 'bundled' ? {} : { channel: br }), args: [...GL, '--ignore-gpu-blocklist'] });
const browser = await launch(BR).catch(e => {
  if (process.env.ANIM_BROWSER || BR === 'bundled') throw e;
  console.log(`[render] could not start ${BR}; using Playwright's Chromium`);
  return launch('bundled');
});
const WW = 1280, HH = 720;
const page = await browser.newPage({ viewport: { width: WW, height: HH }, deviceScaleFactor: +(process.env.DPR || 1) });
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text()); });
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/${process.env.PAGE || 'index.html'}?render=1${process.env.WIDE ? '&wide=1' : ''}${process.env.LONG ? '&long=1' : ''}${process.env.Q || ""}`);
await page.waitForFunction(() => window.renderAt && window.ready);
if (process.env.LAYER === 'base') await page.addStyleTag({ content: '#cap,#lab,#gfx{display:none !important}' });
if (process.env.LAYER === 'text') await page.addStyleTag({ content: 'canvas,#hud{visibility:hidden !important} html,body,#stage{background:transparent !important}' });
await page.evaluate(() => window.ready);
const shot = () => page.screenshot({ clip: { x: 0, y: 0, width: WW, height: HH }, type: 'png', omitBackground: process.env.LAYER === 'text' });

const [mode, a, b, c, d, e] = process.argv.slice(2);
if (mode === 'clipmark') {   // node render.mjs clipmark t out.png -> still with red dots on the clip points
  await page.evaluate(() => { window.__mark = 1; }); const t = Number(a); await page.evaluate(t => window.clipAt(t), t); await page.evaluate(t => window.renderAt(t), t); fs.writeFileSync(b, await shot());
} else if (mode === 'clip') {   // node render.mjs clip "from:to,from:to" [step=0.25] [out.json] -> clipping test, one line per time with hits
  const step = Number(b || 0.25), out = [];
  for (const r of a.split(',')) { const [f0, f1] = r.split(':').map(Number); for (let t = f0 + 0.02; t < f1; t += step) { const res = await page.evaluate(t => window.clipAt(t), t); out.push(res); if (res.hits.length) console.log('CLIP', t.toFixed(2), JSON.stringify(res.hits)); } }
  const bad = out.filter(r => r.hits.some(h => h.depth_mm >= 3));
  console.log(`CLIPSUMMARY samples ${out.length} with_clipping ${bad.length}`); if (c) fs.writeFileSync(c, JSON.stringify(out));
} else if (mode === 'marks') {   // node render.mjs marks fps out.json -> projected crew stations per frame
  const fps = Number(a), dur = await page.evaluate(() => window.DURATION), o = [];
  for (let n = 0; n <= Math.ceil(dur * fps); n++) o.push(await page.evaluate(t => window.marks(t), n / fps));
  fs.writeFileSync(b, JSON.stringify(o));
} else if (mode === 'jpgs') {   // node render.mjs jpgs out_dir fps [from] [to] -> out_dir/f_00000.jpg (canvas JPEG, full device size)
  fs.mkdirSync(a, { recursive: true }); const fps = Number(b), dur = await page.evaluate(() => window.DURATION);
  const n0 = Math.round(Number(c || 0) * fps), n1 = Math.round(Number(d || dur) * fps); const T0 = Date.now();
  for (let n = n0; n < n1; n++) { const u = await page.evaluate(t => { window.renderAt(t); return document.querySelector('canvas').toDataURL('image/jpeg', 0.93); }, n / fps);
    fs.writeFileSync(path.join(a, `f_${String(n).padStart(5, '0')}.jpg`), Buffer.from(u.split(',')[1], 'base64')); if (n % 24 === 0) console.log('3d', n, ((Date.now() - T0) / (n - n0 + 1)).toFixed(0), 'ms/f'); }
} else if (mode === 'stills') {
  fs.mkdirSync(b, { recursive: true });
  for (const t of a.split(',').map(Number)) {
    const t0 = Date.now();
    await page.evaluate(t => window.renderAt(t), t);
    fs.writeFileSync(path.join(b, `t_${t.toFixed(2)}.png`), await shot());
    console.log('still', t, Date.now() - t0, 'ms');
  }
} else if (mode === 'frames') {          // node render.mjs frames out_dir fps from to -> f_<globalframe>.png
  fs.mkdirSync(a, { recursive: true });
  const fps = Number(b), n0 = Math.round(Number(c) * fps), n1 = Math.round(Number(d) * fps);
  for (let n = n0; n < n1; n++) { await page.evaluate(t => window.renderAt(t), n / fps); fs.writeFileSync(path.join(a, `f_${String(n).padStart(5, '0')}.png`), await shot()); }
} else if (mode === 'vranges') {     // node render.mjs vranges out_dir fps "i:from:to,i:from:to" -> out_dir/seg_<i>.mp4 (one browser session)
  fs.mkdirSync(a, { recursive: true }); const fps = Number(b);
  for (const spec of c.split(',')) {
    const [i, f0, f1] = spec.split(':'); const n0 = Math.round(Number(f0) * fps), n1 = Math.round(Number(f1) * fps); const out = path.join(a, `seg_${String(i).padStart(3, '0')}.mp4`);
    if (fs.existsSync(out) && fs.statSync(out).size > 1000) continue;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out + '.tmp.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
    const T0 = Date.now();
    for (let n = n0; n < n1; n++) { await page.evaluate(t => window.renderAt(t), n / fps); const buf = await shot(); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.renameSync(out + '.tmp.mp4', out);
    console.log(`seg ${i} ${n1 - n0} frames ${((Date.now() - T0) / Math.max(1, n1 - n0)).toFixed(0)} ms/frame`);
  }
} else {
  const fps = Number(b || 30), dur = await page.evaluate(() => window.DURATION);
  const from = Number(c || 0), to = Math.min(Number(d || dur), dur);
  const n0 = Math.round(from * fps), n1 = Math.floor(to * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', a], { stdio: ['pipe', 'inherit', 'inherit'] });
  const T0 = Date.now();
  for (let n = n0; n < n1; n++) {
    await page.evaluate(t => window.renderAt(t), n / fps);
    const buf = await shot();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (n % 30 === 0) console.log(`frame ${n}/${n1} ${((Date.now() - T0) / (n - n0 + 1)).toFixed(0)} ms/frame`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
}
await browser.close();
server.close();
