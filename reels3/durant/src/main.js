// Rich or Broke reel 8: Billy Durant founded General Motors and ended up running a bowling alley, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/durant (copied in by tools/sync.sh).
const W = 720, H = 1280, DPR = window.devicePixelRatio || 1;
const cv = document.getElementById('c'); cv.width = W * DPR; cv.height = H * DPR;
const g = cv.getContext('2d');
const SIG = '#ff5a1f', INK = '#15171a', TABLE = [244, 247, 250];

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
// keys: [[t, {x,y,z,r}], ...] -> smooth, monotone between keys (smoothstep per span, no overshoot)
function keyed(keys, t) {
  if (t <= keys[0][0]) return { ...keys[0][1] };
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, a] = keys[i], [t1, b] = keys[i + 1];
    if (t <= t1) { const k = ss((t - t0) / (t1 - t0)); const o = {}; for (const n in a) o[n] = lerp(a[n], b[n] ?? a[n], k); return o; }
  }
  return { ...keys[keys.length - 1][1] };
}
const img = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });
const json = src => fetch(src).then(r => r.ok ? r.json() : null).catch(() => null);
const money = n => '$' + Math.round(n).toLocaleString('en-US');

// ---------- load ----------
const [SH, TL, NE, A] = await Promise.all([
  json('src/shots.json'), json('src/timeline.json'), null,
  Promise.all(['durant', 'carriage'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ durant: a[0], carriage: a[1] })),
]);
await document.fonts.load('600 20px Mono'); await document.fonts.load('700 20px Mono'); await document.fonts.load('700 20px Sans');
await document.fonts.load('900 20px Sans'); await document.fonts.load('600 20px Serif'); await document.fonts.load('20px Head');
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur }));
const DUR = B[B.length - 1].e;
window.DURATION = DUR;

// ---------- procedural paper objects (illustrations, marked as such) ----------
function paper(w, h, draw, base = '#efe7d6') {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = base; x.fillRect(0, 0, w, h);
  const id = x.getImageData(0, 0, w, h), d = id.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 10; d[i] += n; d[i + 1] += n; d[i + 2] += n * 0.8; }
  x.putImageData(id, 0, 0); draw(x, w, h); return c;
}
const ILL = (x, w, h) => { x.textAlign = 'left'; x.font = '600 22px Mono'; x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 60, h - 36); };
// carriage company card: $2,000 start, a drawn road cart
const LEDGER = paper(900, 1000, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('FLINT ROAD CART CO.', w / 2, 110);
  x.font = '600 26px Mono'; x.fillText('FLINT, MICHIGAN  \u00b7  1886', w / 2, 158); x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 190, w - 160, 3);
  x.strokeStyle = '#2a2219'; x.lineWidth = 7; x.lineCap = 'round';
  x.translate(0, 120); x.beginPath(); x.arc(450, 560, 150, 0, 7); x.stroke(); x.lineWidth = 3; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; x.beginPath(); x.moveTo(450, 560); x.lineTo(450 + Math.cos(a) * 150, 560 + Math.sin(a) * 150); x.stroke(); }
  x.lineWidth = 8; x.beginPath(); x.moveTo(300, 420); x.lineTo(760, 470); x.moveTo(330, 400); x.lineTo(520, 400); x.lineTo(540, 440); x.stroke();
  x.beginPath(); x.moveTo(360, 330); x.lineTo(470, 330); x.lineTo(470, 400); x.stroke(); x.translate(0, -120);
  x.fillStyle = '#2a2219'; x.font = '600 30px Serif'; x.fillText('Started with', w / 2, 250); x.font = '700 80px Serif'; x.fillText('$2,000', w / 2, 335); ILL(x, w, h);
}, '#ece2c8');
// General Motors incorporation paper (drawn, not the real document)
const GM = paper(900, 1100, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 46px Serif'; x.fillText('CERTIFICATE OF', w / 2, 140); x.font = '700 64px Serif'; x.fillText('INCORPORATION', w / 2, 220);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 260, w - 160, 3); x.fillStyle = '#2a2219'; x.font = '600 34px Serif';
  ['The undersigned hereby form', 'a company to be known as'].forEach((l, i) => x.fillText(l, w / 2, 350 + i * 52));
  x.font = '700 76px Serif'; x.fillText('GENERAL MOTORS', w / 2, 560); x.font = '600 34px Serif'; x.fillText('16 September 1908', w / 2, 640);
  x.fillStyle = 'rgba(40,36,30,.35)'; x.fillRect(150, 820, 600, 2); x.font = '600 24px Mono'; x.fillStyle = 'rgba(40,36,30,.6)'; x.fillText('W. C. DURANT', w / 2, 860);
  x.strokeStyle = 'rgba(150,30,20,.55)'; x.lineWidth = 6; x.beginPath(); x.arc(720, 900, 80, 0, 7); x.stroke(); x.beginPath(); x.arc(720, 900, 64, 0, 7); x.stroke(); ILL(x, w, h);
}, '#efe6cf');
// GM share price, 1920: falling line drawn on top (shape only, illustration)
const CHART = paper(900, 900, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 48px Serif'; x.fillText('GENERAL MOTORS STOCK', w / 2, 100); x.font = '600 26px Mono'; x.fillText('1920', w / 2, 146);
  x.strokeStyle = 'rgba(40,36,30,.25)'; x.lineWidth = 2; for (let i = 0; i < 6; i++) { x.beginPath(); x.moveTo(90, 220 + i * 100); x.lineTo(w - 70, 220 + i * 100); x.stroke(); }
  x.strokeStyle = '#2a2219'; x.lineWidth = 4; x.beginPath(); x.moveTo(90, 200); x.lineTo(90, 730); x.lineTo(w - 70, 730); x.stroke();
  x.font = '600 22px Mono'; x.fillStyle = 'rgba(40,36,30,.7)'; ['JAN', 'MAR', 'MAY', 'JUL', 'SEP', 'NOV'].forEach((m, i) => x.fillText(m, 140 + i * 130, 770)); ILL(x, w, h);
}, '#ece2c8');
const LINE = (() => { let q = 7; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; return Array.from({ length: 40 }, (_, i) => [0.12 + i / 39 * 0.78, 0.26 + (i / 39) ** 1.3 * 0.5 + (r() - 0.5) * 0.04]); })();
// the bowling alley sign (drawn)
const SIGN = paper(900, 700, (x, w, h) => {
  x.fillStyle = '#1e2a3a'; x.fillRect(40, 40, w - 80, h - 140); x.strokeStyle = '#d9b45a'; x.lineWidth = 10; x.strokeRect(60, 60, w - 120, h - 180);
  x.fillStyle = '#f2e6c4'; x.textAlign = 'center'; x.font = '700 40px Mono'; x.fillText('NORTH FLINT', w / 2, 170); x.fillText('RECREATION', w / 2, 222);
  x.fillStyle = '#ff6a3a'; x.font = '110px Head'; x.fillText('BOWLING', w / 2, 360);
  for (let i = 0; i < 5; i++) { const px = 270 + i * 90, py = 470; x.fillStyle = '#f7f2e6'; x.beginPath(); x.ellipse(px, py, 22, 52, 0, 0, 7); x.fill(); x.beginPath(); x.arc(px, py - 62, 16, 0, 7); x.fill(); x.fillStyle = '#c8281e'; x.fillRect(px - 17, py - 40, 34, 7); }
  x.fillStyle = '#2a2219'; x.font = '600 26px Mono'; x.fillText('FLINT, MICHIGAN  \u00b7  1940', w / 2, h - 50); x.textAlign = 'left'; x.font = '600 22px Mono'; x.fillStyle = 'rgba(40,36,30,.5)'; x.fillText('ILLUSTRATION', w - 230, h - 14);
}, '#ece2c8');

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('durant', A.durant, 0, 0, 500, 0.03);
put('ledger', A.carriage || LEDGER, 1000, 0, A.carriage ? 640 : 560, -0.02, A.carriage ? 'photo' : 'paper');
put('gm', GM, 2000, 0, 540, 0.02, 'paper');
put('chart', CHART, 3000, 0, 600, -0.02, 'paper');
put('sign', SIGN, 4000, 0, 560, 0.02, 'paper');
const ORDER = ['durant', 'ledger', 'gm', 'chart', 'sign'];
function at(name, u, v) { const o = O[name], c = Math.cos(o.rot), s = Math.sin(o.rot); const dx = (u - 0.5) * o.w, dy = (v - 0.5) * o.h; return [o.x + dx * c - dy * s, o.y + dx * s + dy * c]; }

// ---------- static layers ----------
const GRAIN = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); const id = x.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();
const DIFF = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 128; const x = c.getContext('2d'); const id = x.createImageData(128, 128);
  for (let i = 0; i < id.data.length; i += 4) { const v = 236 + Math.random() * 12; id.data[i] = v - 3; id.data[i + 1] = v; id.data[i + 2] = v + 4; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();

// ---------- camera ----------
const FX = W / 2, FY = 560;                    // focus point on screen (subject in top 60%)
let CAM = { x: 0, y: 0, z: 1, r: 0 };
function w2s([x, y], cam = CAM, fx = FX, fy = FY) {
  const dx = (x - cam.x) * cam.z, dy = (y - cam.y) * cam.z, c = Math.cos(cam.r), s = Math.sin(cam.r);
  return [fx + dx * c - dy * s, fy + dx * s + dy * c];
}
function applyCam(x, cam, fx = FX, fy = FY) { x.translate(fx, fy); x.rotate(cam.r); x.scale(cam.z, cam.z); x.translate(-cam.x, -cam.y); }

// draw the table + all objects for a camera (used for the main view and inside the loupe)
function drawWorld(x, cam, fx, fy, hl) {
  x.save(); applyCam(x, cam, fx, fy);
  const pat = x.createPattern(DIFF, 'repeat'); x.fillStyle = pat; x.fillRect(-4000, -4000, 14000, 10000);
  for (const n of ORDER) {
    const o = O[n]; x.save(); x.translate(o.x, o.y); x.rotate(o.rot);
    // backlit glow at the edge, then a soft contact shadow, then the print with its white border
    x.shadowColor = 'rgba(0,0,0,.28)'; x.shadowBlur = 26; x.shadowOffsetY = 8;
    const bw = o.kind === 'photo' ? 14 : 0;
    x.fillStyle = o.kind === 'photo' ? '#f6f3ec' : '#efe7d6'; x.fillRect(-o.w / 2 - bw, -o.h / 2 - bw, o.w + 2 * bw, o.h + 2 * bw);
    x.shadowColor = 'transparent';
    x.drawImage(o.im, -o.w / 2, -o.h / 2, o.w, o.h);
    if (hl && hl.name === n) hl.fn(x, o);
    x.restore();
  }
  x.restore();
}

// ---------- overlay pieces ----------
function plate(x, X, Y, w, h, a = 1) { x.save(); x.globalAlpha *= a; x.fillStyle = 'rgba(14,15,17,.82)'; x.beginPath(); x.roundRect(X, Y, w, h, 10); x.fill(); x.restore(); }
function textFit(x, s, maxW, size, font) { let f = size; x.font = font.replace('$', f); while (x.measureText(s).width > maxW && f > 18) { f -= 2; x.font = font.replace('$', f); } return f; }
// label pinned to a world point: anchor dot + ring, vertical leader, mono text
function pinLabel(x, p, text, k, up = -1, len = 120, side = 0) {
  if (k <= 0) return; const [sx, sy] = w2s(p); const ey = sy + up * len * eout(k * 1.6);
  x.save(); x.strokeStyle = SIG; x.fillStyle = SIG; x.lineWidth = 3;
  x.beginPath(); x.arc(sx, sy, 7, 0, 7); x.fill(); x.beginPath(); x.arc(sx, sy, 15 + 4 * Math.sin(k * 9), 0, 7); x.stroke();
  x.beginPath(); x.moveTo(sx, sy + up * 16); x.lineTo(sx, ey); x.stroke();
  x.font = '700 34px Mono'; const tw = x.measureText(text).width; const wipe = clamp(eout(clamp((k - 0.3) * 3.0)));
  let tx = sx - tw / 2 + side; tx = clamp(tx, 40, W - 110 - tw - 14);   // right edge stays left of the Reels button column
  const ty = up < 0 ? ey - 58 : ey + 6;
  if (wipe > 0.03) plate(x, tx - 14, ty, (tw + 28) * wipe, 54);
  x.save(); x.beginPath(); x.rect(tx - 14, ty, (tw + 28) * wipe, 54); x.clip(); x.fillStyle = '#fff'; x.fillText(text, tx, ty + 39); x.restore();
  x.restore();
}
// reading card: small label, big number, source line
function reading(x, Y, label, value, source, k) {
  if (k <= 0) return; const a = eout(k * 3); x.save(); x.globalAlpha = a;
  x.font = '700 30px Mono'; const lw = x.measureText(label).width;
  const vf = textFit(x, value, 600, 92, '700 $px Mono'); const vw = x.measureText(value).width;
  x.font = '600 24px Mono'; const sw = x.measureText(source).width;
  const w = Math.max(lw, vw, sw) + 60, X = (W - w) / 2, y = Y + (1 - a) * 30;
  plate(x, X, y, w, 210); x.fillStyle = SIG; x.fillRect(X, y, 8, 210);
  x.textAlign = 'center'; x.fillStyle = 'rgba(255,255,255,.75)'; x.font = '700 30px Mono'; x.fillText(label, W / 2, y + 46);
  x.fillStyle = '#fff'; x.font = `700 ${vf}px Mono`; x.fillText(value, W / 2, y + 140);
  x.fillStyle = 'rgba(255,255,255,.55)'; x.font = '600 24px Mono'; x.fillText(source, W / 2, y + 190);
  x.restore();
}
// loupe: magnified world inside a ring, landing with ease-out + scale 1.35 -> 1 and a soft shadow
function loupe(x, wp, R, mag, k, hl) {
  if (k <= 0) return; const land = eout(k), sc = lerp(1.35, 1, land), r = R * sc;
  const [sx, sy] = w2s(wp);
  x.save(); x.globalAlpha = clamp(k * 2.5);
  x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 40 * sc; x.shadowOffsetY = 18 * sc;
  x.beginPath(); x.arc(sx, sy, r + 16, 0, 7); x.fillStyle = 'rgba(180,200,210,.25)'; x.fill(); x.shadowColor = 'transparent';
  x.save(); x.beginPath(); x.arc(sx, sy, r, 0, 7); x.clip();
  const cam = { x: wp[0], y: wp[1], z: CAM.z * mag, r: CAM.r };
  drawWorld(x, cam, sx, sy, hl);
  const gl = x.createRadialGradient(sx - r * 0.3, sy - r * 0.4, r * 0.1, sx, sy, r);   // glass sheen + rim darkening
  gl.addColorStop(0, 'rgba(255,255,255,.10)'); gl.addColorStop(0.75, 'rgba(255,255,255,0)'); gl.addColorStop(1, 'rgba(0,0,0,.28)');
  x.fillStyle = gl; x.fillRect(sx - r, sy - r, 2 * r, 2 * r); x.restore();
  x.lineWidth = 14; x.strokeStyle = '#121314'; x.beginPath(); x.arc(sx, sy, r + 7, 0, 7); x.stroke();
  x.lineWidth = 2.5; x.strokeStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.arc(sx, sy, r + 12, Math.PI * 1.05, Math.PI * 1.65); x.stroke();
  x.restore();
}
// spoken captions: dark plate, 3 px signal edge, chunks of <= 4 words timed by the voice timeline
const CAPS = [];
for (const l of (TL && TL.lines) || []) {
  const words = l.text.split(/\s+/), per = (l.end - l.start) / words.length; let i = 0;
  // phrases end at punctuation; long phrases split evenly into chunks of <= 4 words
  const phr = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.,:;!?]$/.test(w)) { phr.push(cur); cur = []; } } if (cur.length) phr.push(cur);
  for (const p of phr) { const n = Math.ceil(p.length / 3); let j = 0;
    for (let c = 0; c < n; c++) { const take = Math.ceil((p.length - j) / (n - c)); CAPS.push({ s: l.start + i * per, e: l.start + (i + take) * per, t: p.slice(j, j + take).join(' ') }); i += take; j += take; } }
}
for (let i = 0; i < CAPS.length; i++) CAPS[i].e = Math.max(CAPS[i].e, Math.min(CAPS[i].s + 0.9, CAPS[i + 1] ? CAPS[i + 1].s : DUR));
function caption(x, t) {
  const c = CAPS.find(c => t >= c.s && t < c.e); if (!c) return;
  const f = textFit(x, c.t, W - 250, 54, '900 $px Sans'); /* narrow: clear of the Reels button column */ const tw = x.measureText(c.t).width, Y = 850;
  plate(x, (W - tw) / 2 - 24, Y - f - 4, tw + 48, f + 34); x.fillStyle = SIG; x.fillRect((W - tw) / 2 - 24, Y + 27, tw + 48, 3);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.fillText(c.t, W / 2, Y + 10);
}

// ---------- shots ----------
const S = [];
function pt(p) { return { x: p[0], y: p[1] }; }
// rubber stamp at a screen point, slams in (scale 1.3 -> 1)
function stamp(x, s, k, X, Y, rot = -0.12, size = 64) {
  if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2) * 0.92; x.translate(X, Y); x.rotate(rot); const sc = lerp(1.3, 1, eout(k)); x.scale(sc, sc);
  x.font = `${size}px Head`; const sw = x.measureText(s).width + 50, sh = size * 1.45; x.strokeStyle = SIG; x.lineWidth = 7; x.strokeRect(-sw / 2, -sh / 2, sw, sh);
  x.fillStyle = SIG; x.textAlign = 'center'; x.fillText(s, 0, size * 0.36); x.restore();
}
function underline(x, name, v, u0, u1, k) {
  if (k <= 0) return; const a = w2s(at(name, u0, v)), b = w2s(at(name, lerp(u0, u1, eout(k)), v));
  x.save(); x.strokeStyle = SIG; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); x.restore();
}
function hookText(x, a, l1, l2) {
  if (a <= 0) return; x.save(); x.globalAlpha = a; x.textAlign = 'center';
  plate(x, 22, 96, W - 44, 182); const f1 = textFit(x, l1, W - 80, 56, '$px Head'); x.fillStyle = '#fff'; x.fillText(l1, W / 2, 96 + 22 + f1);
  x.fillStyle = SIG; textFit(x, l2, W - 80, 84, '$px Head'); x.fillText(l2, W / 2, 96 + 160); x.restore();
}
function nameCard(x, k, name, sub) {
  if (k <= 0) return; const a = eout(k), dy = (1 - a) * 20; x.save(); x.globalAlpha = a; x.textAlign = 'center';
  plate(x, 70, 120 - dy, W - 140, 150); x.fillStyle = SIG; x.fillRect(70, 266 - dy, W - 140, 4);
  x.fillStyle = '#fff'; x.font = '600 64px Serif'; x.fillText(name, W / 2, 200 - dy);
  x.font = '700 30px Mono'; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText(sub, W / 2, 248 - dy); x.restore();
}
// big counting number card
function counter(x, Y, label, v, k, red = 0) { if (k <= 0) return; const a = eout(k * 3); x.save(); x.globalAlpha = a; x.textAlign = 'center';
  const val = money(v); const f = textFit(x, val, 560, 96, '700 $px Mono'); x.font = '700 30px Mono'; const w = Math.max(x.measureText(label).width + 60, 600), X = (W - w) / 2, y = Y + (1 - a) * 30;
  plate(x, X, y, w, 180); x.fillStyle = red ? '#c8281e' : SIG; x.fillRect(X, y, 8, 180); x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText(label, W / 2, y + 46);
  x.fillStyle = red ? '#ff6a5a' : '#fff'; x.font = `700 ${f}px Mono`; x.fillText(val, W / 2, y + 140); x.restore(); }
// falling share price drawn over the chart paper
function fall(x, k) { const n = Math.floor(LINE.length * clamp(k)); if (n < 2) return; x.save(); x.strokeStyle = '#c8281e'; x.lineWidth = 7; x.lineJoin = 'round'; x.beginPath();
  for (let i = 0; i < n; i++) { const [u, v] = LINE[i]; const [sx, sy] = w2s(at('chart', u, v)); i ? x.lineTo(sx, sy) : x.moveTo(sx, sy); } x.stroke();
  const [ex, ey] = w2s(at('chart', LINE[n - 1][0], LINE[n - 1][1])); x.fillStyle = '#c8281e'; x.beginPath(); x.arc(ex, ey, 10, 0, 7); x.fill(); x.restore(); }
const C = (n, u, v, z, r) => ({ ...pt(at(n, u, v)), z, r });
// time of a spoken word inside beat b (from the voice timeline), else a fraction of the beat
const WT = (w, b, f) => { const l = TL && TL.lines; if (!l) return b.d * f; for (const L of l) { if (L.start < b.s - 0.05 || L.start >= b.e) continue; const ws = L.text.split(/\s+/); const i = ws.findIndex(x => x.toLowerCase().replace(/[^a-z0-9-]/g, '') === w); if (i >= 0) return L.start + (L.end - L.start) * i / ws.length - b.s; } return b.d * f; };
// 0 HOOK: Durant's portrait; BOWLING ALLEY stamp slams on the word
S[0] = { cam: (k, b) => keyed([[0, C('durant', 0.5, 0.42, 1.5, 0.04)], [1.6, C('durant', 0.5, 0.4, 1.2, 0.01)], [b.d, C('durant', 0.5, 0.4, 1.14, 0)]], k),
  draw(x, k, b) { hookText(x, 1, 'HE FOUNDED GENERAL MOTORS', 'THEN THIS'); const tb = WT('bowling', b, 0.7); stamp(x, 'BOWLING ALLEY', seg(k, tb, tb + 0.3), W / 2, 735, -0.1, 64); } };
// 1 $2,000 -> the biggest carriage company in America
S[1] = { cam: (k, b) => keyed([[0, C('durant', 0.5, 0.4, 1.14, 0)], [0.6, C('ledger', 0.5, 0.42, 1.05, -0.02)], [b.d, C('ledger', 0.5, 0.42, 1.14, -0.02)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.3, 0.6) * (1 - seg(k, 1.6, 1.9)), 'Billy Durant', 'FLINT, MICHIGAN'); const tb = WT('biggest', b, 0.6);
    counter(x, 130, 'CARRIAGE COMPANY', k < tb ? 2000 : lerp(2000, 2000000, ss(seg(k, tb, tb + 1.0))), seg(k, 1.9, 2.2)); } };
// 2 1908: General Motors
S[2] = { cam: (k, b) => keyed([[0, C('ledger', 0.5, 0.42, 1.14, -0.02)], [0.6, C('gm', 0.5, 0.45, 1.02, 0.02)], [b.d, C('gm', 0.5, 0.48, 1.12, 0.02)]], k),
  draw(x, k, b) { const tn = WT('nineteen', b, 0.4); stamp(x, '1908', seg(k, tn, tn + 0.3), W - 150, 150, 0.1, 72); } };
// 3 worth about $90 million
S[3] = { cam: (k, b) => keyed([[0, C('gm', 0.5, 0.48, 1.12, 0.02)], [0.6, C('durant', 0.5, 0.36, 1.2, 0.03)], [b.d, C('durant', 0.5, 0.34, 1.3, 0.03)]], k),
  draw(x, k, b) { counter(x, 120, 'WORTH ABOUT', lerp(0, 90000000, ss(seg(k, 0.6, 1.8))), seg(k, 0.5, 0.8)); } };
// 4 1920: the stock falls, he borrows to hold it up, $90 million gone
S[4] = { cam: (k, b) => keyed([[0, C('durant', 0.5, 0.34, 1.3, 0.03)], [0.6, C('chart', 0.5, 0.48, 1.0, -0.02)], [b.d, C('chart', 0.52, 0.56, 1.1, -0.02)]], k),
  draw(x, k, b) { fall(x, seg(k, 0.6, b.d - 1.2)); const tg = WT('gone', b, 0.92), tbr = WT('borrowed', b, 0.4), ts = WT('six', b, 0.7);
    stamp(x, 'BORROWED', seg(k, tbr, tbr + 0.3) * (1 - seg(k, ts - 0.4, ts - 0.2)), W / 2, 600, -0.08, 60);
    counter(x, 110, "DURANT'S FORTUNE", lerp(90000000, 0, ss(seg(k, ts, tg))), seg(k, ts - 0.3, ts), 1); stamp(x, 'GONE', seg(k, tg, tg + 0.3), W / 2, 420, -0.12, 96); } };
// 5 age 78: a bowling alley in Flint
S[5] = { cam: (k, b) => keyed([[0, C('chart', 0.52, 0.56, 1.1, -0.02)], [0.6, C('sign', 0.5, 0.45, 1.0, 0.02)], [b.d, C('sign', 0.5, 0.45, 1.1, 0.02)]], k),
  draw(x, k, b) { reading(x, 110, 'FLINT, MICHIGAN \u00b7 1940', 'AGE 78', 'he opened a bowling alley', seg(k, 0.5, 0.8)); } };
// 6 payoff: back to the founder's face; he died almost broke; hold
S[6] = { cam: (k, b) => keyed([[0, C('sign', 0.5, 0.45, 1.1, 0.02)], [0.6, C('durant', 0.5, 0.4, 1.16, 0.03)], [b.d, C('durant', 0.5, 0.36, 1.32, 0.03)]], k),
  draw(x, k, b) { const e = seg(k, 1.0, 1.4); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, 'FOUNDED GENERAL MOTORS', W - 120, 52, '$px Head'); x.fillText('FOUNDED GENERAL MOTORS', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'DIED ALMOST BROKE', W - 120, 52, '$px Head'); x.fillText('DIED ALMOST BROKE', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('WILLIAM C. DURANT \u00b7 1861-1947', W / 2, 286); x.restore(); } };

// ---------- frame ----------
function beatAt(t) { for (let i = 0; i < B.length; i++) if (t < B[i].e) return i; return B.length - 1; }
window.renderAt = (t) => {
  const i = beatAt(t), b = B[i], k = t - b.s, sh = S[i] || S[0];
  CAM = sh.cam(k, b);
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.textAlign = 'left';
  // table light: near-white, falls off to the edges
  drawWorld(g, CAM, FX, FY);
  const vg = g.createRadialGradient(W / 2, FY, 300, W / 2, FY, 980); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(20,24,30,.38)');
  g.fillStyle = vg; g.fillRect(0, 0, W, H);
  sh.draw(g, k, b);
  caption(g, t);
  // fine moving grain
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.22; g.globalCompositeOperation = 'overlay'; const ox = Math.round(t * 977) % 256, oy = Math.round(t * 613) % 256;   // whole pixels: a fractional offset blurs the grain
  g.translate(-ox, -oy); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();
  // fine print grain (normal blend, device pixels): old scans keep real 1080 detail
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.055; g.translate(-(Math.round(t * 571) % 256), -(Math.round(t * 389) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();  // grain in device pixels = real 1080 detail
  // fade from/to nothing only at the very end
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
