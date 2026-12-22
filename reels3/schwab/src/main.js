// Rich or Broke reel 10: Charles M. Schwab, the steel king who lived in a 75-room mansion and died in debt, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/schwab (copied in by tools/sync.sh).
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
  Promise.all(['schwab', 'house'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ schwab: a[0], house: a[1] })),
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
// the mansion when no photo is found: a drawn elevation of a chateau filling a city block (illustration)
const HOUSE = paper(1000, 830, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('RIVERSIDE', w / 2, 96); x.font = '600 24px Mono'; x.fillText('RIVERSIDE DRIVE \u00b7 NEW YORK \u00b7 75 ROOMS', w / 2, 138);
  x.strokeStyle = '#2a2219'; x.lineWidth = 4; x.fillStyle = '#e4d8bc'; x.fillRect(120, 400, 760, 300); x.strokeRect(120, 400, 760, 300);
  x.beginPath(); x.moveTo(100, 400); x.lineTo(240, 320); x.lineTo(760, 320); x.lineTo(900, 400); x.closePath(); x.fill(); x.stroke();
  x.fillRect(440, 240, 120, 160); x.strokeRect(440, 240, 120, 160); x.beginPath(); x.moveTo(430, 240); x.lineTo(500, 180); x.lineTo(570, 240); x.closePath(); x.fill(); x.stroke();
  x.lineWidth = 2; for (let r = 0; r < 3; r++) for (let c = 0; c < 11; c++) { if (r === 2 && c === 5) continue; x.strokeRect(150 + c * 66, 422 + r * 90, 34, 56); }
  x.strokeRect(470, 600, 60, 100); x.fillStyle = '#2a2219'; x.font = '600 26px Serif'; x.fillText('A whole city block', w / 2, 760); ILL(x, w, h);
}, '#ece2c8');
// his career card: stake driver -> president of Carnegie Steel at 35 -> Bethlehem Steel
const CAREER = paper(900, 980, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('CHARLES M. SCHWAB', w / 2, 116); x.font = '600 24px Mono'; x.fillText('STEEL  \u00b7  1862-1939', w / 2, 160);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 192, w - 160, 3); x.fillStyle = '#2a2219'; x.textAlign = 'left';
  [['', 'Stake driver, Edgar Thomson Works'], ['1897', 'President, Carnegie Steel (age 35)'], ['1901', 'First president, U.S. Steel'], ['1904', 'Bethlehem Steel']].forEach(([y, l], i) => {
    x.font = '700 34px Mono'; x.fillText(y, 90, 300 + i * 150); x.font = '600 36px Serif'; x.fillText(l, 230, 300 + i * 150); });
  ILL(x, w, h);
}, '#efe6cf');
// what he spent it on (drawn list)
const SPEND = paper(900, 900, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('WHERE IT WENT', w / 2, 116);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 150, w - 160, 3); x.fillStyle = '#2a2219'; x.textAlign = 'left'; x.font = '600 38px Serif';
  [['75-room house', '$7,000,000'], ['Private rail car', '$100,000'], ['Monte Carlo', 'gambling']].forEach(([a, v], i) => {
    x.textAlign = 'left'; x.fillText('\u2014  ' + a, 90, 260 + i * 120); x.textAlign = 'right'; x.font = '700 34px Mono'; x.fillText(v, w - 80, 260 + i * 120); x.font = '600 38px Serif'; });
  ILL(x, w, h);
}, '#ece2c8');
// the 1929 crash: a drawn newspaper front page
const PAPER29 = paper(900, 1000, (x, w, h) => {
  x.fillStyle = '#1e1a14'; x.textAlign = 'center'; x.font = '700 40px Serif'; x.fillText('THE DAILY NEWS', w / 2, 90); x.fillRect(60, 110, w - 120, 4); x.fillRect(60, 120, w - 120, 2);
  x.font = '600 22px Mono'; x.fillText('NEW YORK, OCTOBER 29, 1929', w / 2, 152);
  x.font = '900 96px Serif'; x.fillText('STOCKS', w / 2, 280); x.fillText('CRASH', w / 2, 380); x.font = '600 34px Serif'; x.fillText('Billions wiped out in a day', w / 2, 450);
  x.fillStyle = 'rgba(30,26,20,.35)'; for (let c = 0; c < 3; c++) for (let r = 0; r < 12; r++) x.fillRect(80 + c * 260, 510 + r * 30, 220 - (r % 4) * 18, 10);
  ILL(x, w, h);
}, '#e9e2cf');

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
if (A.house) put('house', A.house, 0, 0, 700, -0.02); else put('house', HOUSE, 0, 0, 700, -0.02, 'paper');
put('schwab', A.schwab, 1000, 0, 480, 0.03);
put('career', CAREER, 2000, 0, 560, -0.02, 'paper');
put('spend', SPEND, 3000, 0, 580, 0.02, 'paper');
put('crash', PAPER29, 4000, 0, 560, -0.02, 'paper');
const ORDER = ['house', 'schwab', 'career', 'spend', 'crash'];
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
const C = (n, u, v, z, r) => ({ ...pt(at(n, u, v)), z, r });
// time of a spoken word inside beat b (from the voice timeline), else a fraction of the beat
const WT = (w, b, f) => { const l = TL && TL.lines; if (!l) return b.d * f; for (const L of l) { if (L.start < b.s - 0.05 || L.start >= b.e) continue; const ws = L.text.split(/\s+/); const i = ws.findIndex(x => x.toLowerCase().replace(/[^a-z0-9-]/g, '') === w); if (i >= 0) return L.start + (L.end - L.start) * i / ws.length - b.s; } return b.d * f; };
const CR = i => (300 + i * 150 + 12) / 980, SP = i => (260 + i * 120 + 12) / 900;
// 0 HOOK: the 75-room mansion; he died $300,000 in debt
S[0] = { cam: (k, b) => keyed([[0, C('house', 0.5, 0.3, 1.45, 0.03)], [1.8, C('house', 0.5, 0.32, 1.2, 0)], [b.d, C('house', 0.52, 0.34, 1.12, -0.01)]], k),
  draw(x, k, b) { hookText(x, 1, '75 ROOMS', 'DIED IN DEBT'); const ts = WT('died', b, 0.6); stamp(x, '$300,000 IN DEBT', seg(k, ts, ts + 0.3), W / 2, 640, -0.08, 50); } };
// 1 Charles Schwab, the steel king, started driving stakes
S[1] = { cam: (k, b) => keyed([[0, C('house', 0.52, 0.34, 1.12, -0.01)], [0.6, C('schwab', 0.5, 0.42, 1.1, 0.03)], [b.d, C('schwab', 0.5, 0.38, 1.22, 0.03)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.4, 0.7) * (1 - seg(k, 1.6, 1.8)), 'Charles M. Schwab', 'THE STEEL KING \u00b7 1862-1939'); const ts = WT('stakes', b, 0.75); stamp(x, 'STAKE DRIVER', seg(k, ts, ts + 0.3), W / 2, 700, -0.07, 54); } };
// 2 career card: Carnegie Steel at 35, then Bethlehem Steel
S[2] = { cam: (k, b) => keyed([[0, C('schwab', 0.5, 0.38, 1.22, 0.03)], [0.6, C('career', 0.5, 0.42, 1.02, -0.02)], [b.d, C('career', 0.5, 0.46, 1.1, -0.02)]], k),
  draw(x, k, b) { const t1 = WT('thirty-five', b, 0.25), t2 = WT('bethlehem', b, 0.8); underline(x, 'career', CR(1), 0.12, 0.9, seg(k, t1, t1 + 0.6)); underline(x, 'career', CR(3), 0.12, 0.62, seg(k, t2, t2 + 0.5)); } };
// 3 his fortune: up to $40 million
S[3] = { cam: (k, b) => keyed([[0, C('career', 0.5, 0.46, 1.1, -0.02)], [0.6, C('schwab', 0.5, 0.36, 1.2, 0.03)], [b.d, C('schwab', 0.5, 0.33, 1.34, 0.03)]], k),
  draw(x, k, b) { const tf = WT('forty', b, 0.6); counter(x, 120, 'HIS FORTUNE', lerp(0, 40000000, ss(seg(k, tf - 0.3, tf + 0.8))), seg(k, tf - 0.5, tf - 0.2)); } };
// 4 and he spent it: the list
S[4] = { cam: (k, b) => keyed([[0, C('schwab', 0.5, 0.33, 1.34, 0.03)], [0.6, C('spend', 0.5, 0.4, 1.02, 0.02)], [b.d, C('spend', 0.5, 0.44, 1.1, 0.02)]], k),
  draw(x, k, b) { const tt = WT('train', b, 0.55), tm = WT('monte', b, 0.8), tsp = WT('spent', b, 0.2); underline(x, 'spend', SP(1), 0.1, 0.92, seg(k, tt, tt + 0.5)); underline(x, 'spend', SP(2), 0.1, 0.92, seg(k, tm, tm + 0.5));
    stamp(x, 'SPENT', seg(k, tsp, tsp + 0.3), W / 2, 760, -0.1, 70); } };
// 5 the 1929 crash took the rest; he died in debt
S[5] = { cam: (k, b) => keyed([[0, C('spend', 0.5, 0.44, 1.1, 0.02)], [0.6, C('crash', 0.5, 0.36, 1.0, -0.02)], [b.d, C('crash', 0.5, 0.38, 1.08, -0.02)]], k),
  draw(x, k, b) { const td = WT('died', b, 0.75); counter(x, 110, 'DEBT WHEN HE DIED', lerp(0, 300000, ss(seg(k, td - 0.2, td + 0.8))), seg(k, td - 0.4, td - 0.1), 1); } };
// 6 payoff: nobody wanted the mansion, not even the mayor; torn down. End card calls back to the hook; hold
S[6] = { cam: (k, b) => keyed([[0, C('crash', 0.5, 0.38, 1.08, -0.02)], [0.6, C('house', 0.5, 0.44, 1.05, 0.02)], [b.d, C('house', 0.5, 0.4, 1.12, 0.02)]], k),
  draw(x, k, b) { const tn = WT('nobody', b, 0.1), tmy = WT('mayor', b, 0.5), tdn = WT('torn', b, 0.85);
    stamp(x, 'NO BUYERS', seg(k, tn + 0.3, tn + 0.6), W / 2, 400, -0.08, 56); stamp(x, 'MAYOR SAID NO', seg(k, tmy, tmy + 0.3), W / 2, 515, 0.06, 50);
    x.save(); x.fillStyle = `rgba(8,10,14,${0.3 * ss(seg(k, tdn, tdn + 0.8))})`; x.fillRect(0, 0, W, H); x.restore(); stamp(x, 'TORN DOWN', seg(k, tdn, tdn + 0.3), W / 2, 630, -0.05, 64);
    const e = seg(k, tdn + 0.6, tdn + 1.0); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, '75 ROOMS', W - 120, 52, '$px Head'); x.fillText('75 ROOMS', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'DIED IN DEBT', W - 120, 52, '$px Head'); x.fillText('DIED IN DEBT', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('CHARLES M. SCHWAB \u00b7 1862-1939', W / 2, 286); x.restore(); } };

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
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.085; g.translate(-(Math.round(t * 571) % 256), -(Math.round(t * 389) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();  // grain in device pixels = real 1080 detail
  // fade from/to nothing only at the very end
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
