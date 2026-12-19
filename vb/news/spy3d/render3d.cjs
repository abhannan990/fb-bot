// node render3d.cjs stills specs.json outdir [w h]   -> one PNG per spec at t (spec.still ?? dur/2)
// node render3d.cjs clips specs.json outdir fps [i0 i1] -> outdir/<id>.mp4 (1920x1080)
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path'); const { spawn } = require('child_process');
const ROOT = __dirname; const types = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };
(async () => {
  const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT)) { r.writeHead(403); return r.end(); } fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, '127.0.0.1');
  await new Promise(r => srv.once('listening', r)); const port = srv.address().port;
  const [mode, specf, out, a, b, c] = process.argv.slice(2); const specs = JSON.parse(fs.readFileSync(specf)); fs.mkdirSync(out, { recursive: true });
  const w = mode === 'stills' ? +(a || 960) : 1920, h = mode === 'stills' ? +(b || 540) : 1080;
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await br.newPage({ viewport: { width: w, height: h } });
  pg.on('pageerror', e => console.log('[pageerror]', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/index.html?w=${w}&h=${h}`); await pg.waitForFunction(() => window.ready); await pg.evaluate(() => document.fonts.ready);
  const shoot = () => pg.screenshot({ type: 'png', clip: { x: 0, y: 0, width: w, height: h } });
  if (mode === 'stills') {
    for (const s of specs) { const t0 = Date.now(); await pg.evaluate(s => window.setShot(s), s); const t = s.still ?? (s.dur || 4) / 2; await pg.evaluate(t => window.renderAt(t), t); fs.writeFileSync(path.join(out, s.id + '.png'), await shoot()); console.log('still', s.id, Date.now() - t0, 'ms'); }
  } else {
    const fps = +(a || 30), i0 = +(b || 0), i1 = +(c || specs.length);
    for (const s of specs.slice(i0, i1)) { const f = path.join(out, s.id + '.mp4'); if (fs.existsSync(f)) continue; const T0 = Date.now();
      await pg.evaluate(s => window.setShot(s), s); const n = Math.round((s.dur || 4) * fps);
      const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', f + '.tmp.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let k = 0; k < n; k++) { await pg.evaluate(t => window.renderAt(t), k / fps); const buf = await shoot(); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
      ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.renameSync(f + '.tmp.mp4', f); console.log('clip', s.id, n, 'frames', ((Date.now() - T0) / n).toFixed(0), 'ms/f'); }
  }
  await br.close(); srv.close();
})();
