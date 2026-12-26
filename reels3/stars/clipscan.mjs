// Clipping scan for reels3 three.js engines (16 Dec, after "ribbon is inside the skin").
// Finds props, straps, ribbons and scarves that pass INSIDE a person's skin, shot by shot.
//
// usage (from the engine dir, e.g. reels3/strap; copy it in so 'playwright' resolves from the engine's node_modules):
//   cp ../../tools/clipscan.mjs . && CLIP_OUT=../../story4/post/check/<reel>.clip.json GL=swiftshader node clipscan.mjs [step_s=0.25] [from] [to]
// ~2 s per sample on 4 CPUs. Mark an intended overlap (x-ray overlay, helmet shell over the scalp) with mesh.userData.noClip = true.
// prints one line per bad moment and writes clipscan.json; exit 1 if anything clips.
//
// How: the engine's main.js must expose the live scene + camera:
//   window.__scene = () => renderPass.scene; window.__cam = () => renderPass.camera;
// (tools/clarity_patch.py adds that line). At each time t the page renders the frame, then for every visible mesh
// that is NOT part of a person (person meshes = skinned MakeHuman parts), samples up to 400 vertices in view and
// finds the nearest vertex of the POSED skin (".body" skinned mesh, morphs + bones via getVertexPosition). A prop
// vertex within 2.5 cm of the skin that lies more than 1.5 mm behind the skin surface (against the vertex normal)
// is inside the body. Meshes with userData.noClip = true are skipped (e.g. intended x-ray overlays).
import { chromium } from 'playwright';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const types = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2', '.mjs': 'text/javascript' };
const server = http.createServer((req, res) => {
  let p;
  try { p = path.resolve(ROOT, '.' + path.posix.normalize('/' + decodeURIComponent(req.url.split('?')[0]))); } catch { res.writeHead(400); res.end(); return; }
  if (p.includes('\0') || (p !== ROOT && !p.startsWith(ROOT + path.sep))) { res.writeHead(403); res.end(); return; }
  fs.readFile(p, (e, d) => { if (e) { res.writeHead(404); res.end(); return; } res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); res.end(d); });
}).listen(0, '127.0.0.1');
await new Promise(ok => server.listening ? ok() : server.once('listening', ok));
const GL = process.env.GL === 'swiftshader' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--enable-gpu'];
const browser = await chromium.launch({ ...(process.env.ANIM_BROWSER ? { channel: process.env.ANIM_BROWSER } : {}),  args: [...GL, '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?render=1`);
await page.waitForFunction(() => window.renderAt && window.ready);
await page.evaluate(() => window.ready);
const hasHooks = await page.evaluate(() => typeof window.__scene === 'function' && typeof window.__cam === 'function');
if (!hasHooks) { console.log('main.js does not expose window.__scene/__cam: run python3 tools/clarity_patch.py on this engine first'); process.exit(2); }

await page.addScriptTag({ type: 'module', content: `
import * as THREE from 'three';
const v = new THREE.Vector3(), ndc = new THREE.Vector3();
const PERSON = /\\.(body|ears|lips)$|eyebrow|eyelash|teeth|tongue|eye|casualsuit|sportsuit|elegantsuit|sweater|suit|dress|short0|long0|bob0|ponytail|braid|afro|shoes|jeans|shirt|pants|high-poly/i;
const cache = new Map();
function posedSkin(s) {               // posed (morphs + bones) world positions + vertex normals of one skin mesh
  const g = s.geometry, pos = g.attributes.position, n = pos.count, P = new Float32Array(n * 3), N = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { s.getVertexPosition(i, v); v.applyMatrix4(s.matrixWorld); P[i*3] = v.x; P[i*3+1] = v.y; P[i*3+2] = v.z; }
  const idx = g.index ? g.index.array : null, tri = idx ? idx.length : n;
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let k = 0; k < tri; k += 3) {
    const i0 = idx ? idx[k] : k, i1 = idx ? idx[k+1] : k+1, i2 = idx ? idx[k+2] : k+2;
    a.fromArray(P, i0*3); b.fromArray(P, i1*3); c.fromArray(P, i2*3);
    c.sub(b); b.sub(a); b.cross(c);                       // area-weighted face normal
    for (const i of [i0, i1, i2]) { N[i*3] += b.x; N[i*3+1] += b.y; N[i*3+2] += b.z; }
  }
  const H = new Map(), C = 0.03;                           // 3 cm hash grid
  for (let i = 0; i < n; i++) {
    const key = Math.floor(P[i*3]/C) + ',' + Math.floor(P[i*3+1]/C) + ',' + Math.floor(P[i*3+2]/C);
    let l = H.get(key); if (!l) H.set(key, l = []); l.push(i);
  }
  return { P, N, H, C };
}
window.__clipCheck = () => {
  const scene = window.__scene(), cam = window.__cam(); scene.updateMatrixWorld(true);
  const skins = [], props = [], eyeSet = new Set();
  // realperson.js eyes: eye groups + lid-shadow shells hang on the Head bone (H.userData.eyes / .shells); they sit in the sockets by design
  scene.traverse(o => { for (const g of [...(o.userData.eyes || []), ...(o.userData.shells || [])]) g.traverse(c => eyeSet.add(c)); });
  scene.traverse(o => {
    if (!o.isMesh || !o.visible) return;
    for (let p = o; p; p = p.parent) if (p.visible === false) return;
    const mn = (o.material && o.material.name) || '';
    if (o.isSkinnedMesh && /\.body$/.test(mn)) skins.push(o);
    else if (!o.isSkinnedMesh && !PERSON.test(o.name + ' ' + mn) && !o.userData.noClip && !eyeSet.has(o) && !o.isInstancedMesh && o.geometry && o.geometry.attributes.position) props.push(o);
  });
  if (!skins.length) return [];
  const sk = skins.map(s => ({ s, box: new THREE.Box3().setFromObject(s).expandByScalar(0.03), data: null }));
  const out = [], q = new THREE.Vector3(), nn = new THREE.Vector3();
  for (const m of props) {
    const mb = new THREE.Box3().setFromObject(m);
    const gt = m.geometry.type;
    if (/Sphere|Icosahedron/.test(gt) && mb.getSize(new THREE.Vector3()).length() < 0.045) continue;   // eyeballs/pupils sit inside the lids by design
    const near = sk.filter(x => x.box.intersectsBox(mb)); if (!near.length) continue;
    const pos = m.geometry.attributes.position, n = pos.count, step = Math.max(1, Math.floor(n / 1500));
    let bad = 0, tested = 0, depth = 0;
    for (let i = 0; i < n; i += step) {
      q.fromBufferAttribute(pos, i).applyMatrix4(m.matrixWorld);
      ndc.copy(q).project(cam); if (Math.abs(ndc.x) > 1 || Math.abs(ndc.y) > 1 || ndc.z > 1) continue;
      tested++;
      for (const x of near) {
        const S = x.data || (x.data = posedSkin(x.s)), C = S.C;
        const cx = Math.floor(q.x/C), cy = Math.floor(q.y/C), cz = Math.floor(q.z/C);
        let best = -1, bd = 1e9;
        for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) for (let dz = -1; dz <= 1; dz++) {
          const l = S.H.get((cx+dx) + ',' + (cy+dy) + ',' + (cz+dz)); if (!l) continue;
          for (const j of l) { const ex = q.x - S.P[j*3], ey = q.y - S.P[j*3+1], ez = q.z - S.P[j*3+2], dd = ex*ex + ey*ey + ez*ez; if (dd < bd) { bd = dd; best = j; } }
        }
        if (best < 0 || bd > 0.025 * 0.025) continue;          // only within 2.5 cm of the skin
        nn.fromArray(S.N, best*3).normalize();
        const into = (q.x - S.P[best*3]) * nn.x + (q.y - S.P[best*3+1]) * nn.y + (q.z - S.P[best*3+2]) * nn.z;
        if (into < -0.0015) { bad++; depth = Math.max(depth, -into); break; }   // more than 1.5 mm under the skin
      }
    }
    if (bad >= 3 && bad / Math.max(1, tested) > 0.01) out.push({ mesh: [m.name, m.material && m.material.name, m.parent && m.parent.name, m.geometry.type].join('|'), bad, tested, depth_mm: +(depth * 1000).toFixed(1) });
  }
  return out;
};` });
await page.waitForFunction(() => window.__clipCheck);

const step = Number(process.argv[2] || 0.25), dur = await page.evaluate(() => window.DURATION);
const from = Number(process.argv[3] || 0), to = Math.min(Number(process.argv[4] || dur), dur);
const report = [];
for (let t = from; t < to; t += step) {
  const r = await page.evaluate(t => { window.renderAt(t); return window.__clipCheck(); }, t);
  if (r.length) { report.push({ t: +t.toFixed(2), clips: r }); console.log(`CLIP t=${t.toFixed(2)}s`, r.map(x => `${x.mesh}: ${x.bad}/${x.tested} pts inside skin`).join('; ')); }
}
const outp = process.env.CLIP_OUT || 'clipscan.json';
fs.writeFileSync(outp, JSON.stringify({ tool: 'clipscan', step, from, to, moments: report }, null, 1));
console.log(report.length ? `FAIL ${report.length} moments with props inside skin (${outp})` : 'PASS no clipping found');
await browser.close(); server.close();
process.exit(report.length ? 1 : 0);
