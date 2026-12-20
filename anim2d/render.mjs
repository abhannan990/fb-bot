// node render.mjs <scene> <out.mp4> [fps] [from] [to]  -> frames piped to ffmpeg; or: node render.mjs <scene> stills t1,t2 outdir
import { chromium } from 'playwright'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
const ROOT = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(ok => srv.listen(0, ok)); const port = srv.address().port;
const [scene, out, a, b, c] = process.argv.slice(2);
const br = await chromium.launch({ channel: process.env.ANIM_BROWSER || undefined, args: ['--disable-web-security'] });
const S = JSON.parse(fs.readFileSync(path.join(ROOT, 'scenes', scene + '.json')));
const page = await br.newPage({ viewport: { width: S.w || 1920, height: S.h || 1080 } });
page.on('console', m => console.log('[page]', m.text())); page.on('pageerror', e => console.log('[err]', e.message));
await page.goto(`http://127.0.0.1:${port}/index.html?render=1&scene=${scene}`); await page.waitForFunction(() => window.READY, null, { timeout: 120000 });
const grab = () => page.locator('#c').screenshot({ type: 'png' });
if (out === 'stills') { fs.mkdirSync(b, { recursive: true }); for (const t of a.split(',').map(Number)) { await page.evaluate(t => window.renderAt(t), t); fs.writeFileSync(path.join(b, `t_${t.toFixed(2)}.png`), await grab()); } }
else { const fps = +(a || 30), t0 = +(b || 0), t1 = +(c || S.dur);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let n = Math.round(t0 * fps); n < Math.round(t1 * fps); n++) { await page.evaluate(t => window.renderAt(t), n / fps); ff.stdin.write(await grab()); }
  ff.stdin.end(); await new Promise(ok => ff.on('close', ok)); }
await br.close(); srv.close();
