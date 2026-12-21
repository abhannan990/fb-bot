// Rich or Broke: Hetty Green, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/hetty (copied in by tools/sync.sh).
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
  json('src/shots.json'), json('src/timeline.json'), json('assets/ne.json'),
  Promise.all(['hetty1897', 'hetty1905', 'wallst1907', 'hoboken', 'sylvia'].map(n => img(`assets/p_${n}.jpg`)))
    .then(a => ({ hetty1897: a[0], hetty1905: a[1], wallst1907: a[2], hoboken: a[3], sylvia: a[4] })),
]);
await document.fonts.load('600 20px Mono'); await document.fonts.load('700 20px Mono'); await document.fonts.load('700 20px Sans');
await document.fonts.load('900 20px Sans'); await document.fonts.load('600 20px Serif'); await document.fonts.load('20px Head');
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur }));
const DUR = B[B.length - 1].e;
window.DURATION = DUR;

// ---------- procedural paper objects (drawn once) ----------
function paper(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = '#efe7d6'; x.fillRect(0, 0, w, h);
  const id = x.getImageData(0, 0, w, h), d = id.data;        // paper fibre noise
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 10; d[i] += n; d[i + 1] += n; d[i + 2] += n * 0.8; }
  x.putImageData(id, 0, 0); draw(x, w, h); return c;
}
// map card: NE United States, Natural Earth (public domain)
const MAPB = { x0: -75.6, x1: -69.6, y0: 39.6, y1: 43.3 };
const MW = 1400, MH = Math.round(MW * (MAPB.y1 - MAPB.y0) / ((MAPB.x1 - MAPB.x0) * Math.cos(41.5 * Math.PI / 180)));
const mxy = (lon, lat) => [(lon - MAPB.x0) / (MAPB.x1 - MAPB.x0) * MW, (MAPB.y1 - lat) / (MAPB.y1 - MAPB.y0) * MH];
const MAP = paper(MW, MH, (x, w, h) => {
  x.fillStyle = '#c9d6dc'; x.fillRect(0, 0, w, h);               // sea
  for (const st of NE || []) for (const r of st.rings) {
    x.beginPath(); r.forEach(([lo, la], i) => { const [a, b] = mxy(lo, la); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath();
    x.fillStyle = '#efe7d6'; x.fill(); x.strokeStyle = 'rgba(40,40,40,.45)'; x.lineWidth = 2; x.stroke();
  }
  x.font = '600 30px Mono'; x.fillStyle = 'rgba(30,30,30,.55)'; x.textAlign = 'center';
  for (const [n, lo, la] of [['MASSACHUSETTS', -72.0, 42.45], ['NEW YORK', -74.8, 42.7], ['CONNECTICUT', -72.75, 41.65], ['NEW JERSEY', -74.65, 40.2], ['ATLANTIC OCEAN', -71.2, 40.3]]) { const [a, b] = mxy(lo, la); x.fillText(n, a, b); }
  x.strokeStyle = 'rgba(20,20,20,.6)'; x.lineWidth = 6; x.strokeRect(3, 3, w - 6, h - 6);
});
const PIN = { bedford: mxy(-70.93, 41.64), nyc: mxy(-73.99, 40.72), hoboken: mxy(-74.03, 40.745) };
// quote card (her own words, as quoted in Wallach 2012 / Wikipedia)
const QW = 1100, QH = 700;
const QUOTE = ['"I buy when things are low', 'and nobody wants them.', 'I keep them until they go up', 'and people are crazy to get them."'];
const QCARD = paper(QW, QH, (x, w, h) => {
  x.fillStyle = '#2a2622'; x.font = '600 58px Serif'; x.textAlign = 'left';
  QUOTE.forEach((l, i) => x.fillText(l, 80, 170 + i * 105));
  x.font = '600 34px Mono'; x.fillStyle = 'rgba(40,36,30,.7)'; x.fillText('HETTY GREEN', 80, 640);
});

// ---------- the table: objects in world units (1 unit = 1 px at zoom 1) ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') {
  if (!im) im = paper(600, 760, (c, w2, h2) => { c.fillStyle = '#999'; c.font = '600 40px Mono'; c.fillText('[ ' + name + ' ]', 60, h2 / 2); });
  O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind };
}
put('hetty1897', A.hetty1897, 0, 0, 520, -0.03);
put('map', MAP, 700, -40, 640, 0.02, 'paper');
put('hoboken', A.hoboken, 1420, 420, 500, -0.04);
put('quote', QCARD, 700, 560, 560, -0.02, 'paper');
put('wallst', A.wallst1907, 20, 760, 600, 0.03);
put('hetty1905', A.hetty1905, 1450, 1060, 430, 0.04);
put('sylvia', A.sylvia, 820, 1120, 420, -0.03);
const ORDER = ['hetty1897', 'map', 'hoboken', 'quote', 'wallst', 'hetty1905', 'sylvia'];
// point inside an object (u,v in 0..1 of its picture) -> world
function at(name, u, v) { const o = O[name], c = Math.cos(o.rot), s = Math.sin(o.rot); const dx = (u - 0.5) * o.w, dy = (v - 0.5) * o.h; return [o.x + dx * c - dy * s, o.y + dx * s + dy * c]; }
const mapAt = (p) => at('map', p[0] / MW, p[1] / MH);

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
  const pat = x.createPattern(DIFF, 'repeat'); x.fillStyle = pat; x.fillRect(-3000, -3000, 8000, 8000);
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
  x.font = '700 34px Mono'; const tw = x.measureText(text).width; const wipe = eout((k - 0.15) * 2.5);
  let tx = sx - tw / 2 + side; tx = clamp(tx, 30, W - 30 - tw - 28);
  const ty = up < 0 ? ey - 58 : ey + 6;
  plate(x, tx - 14, ty, (tw + 28) * wipe, 54, wipe ? 1 : 0);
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
  for (const p of phr) { const n = Math.ceil(p.length / 4); let j = 0;
    for (let c = 0; c < n; c++) { const take = Math.ceil((p.length - j) / (n - c)); CAPS.push({ s: l.start + i * per, e: l.start + (i + take) * per, t: p.slice(j, j + take).join(' ') }); i += take; j += take; } }
}
for (let i = 0; i < CAPS.length; i++) CAPS[i].e = Math.max(CAPS[i].e, Math.min(CAPS[i].s + 0.9, CAPS[i + 1] ? CAPS[i + 1].s : DUR));
function caption(x, t) {
  const c = CAPS.find(c => t >= c.s && t < c.e); if (!c) return;
  const f = textFit(x, c.t, W - 120, 54, '900 $px Sans'); const tw = x.measureText(c.t).width, Y = 850;
  plate(x, (W - tw) / 2 - 24, Y - f - 4, tw + 48, f + 34); x.fillStyle = SIG; x.fillRect((W - tw) / 2 - 24, Y + 27, tw + 48, 3);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.fillText(c.t, W / 2, Y + 10);
}

// ---------- shots ----------
const S = [];
// 0 HOOK: on the 1897 portrait, loupe lands on the black dress; payoff text readable on mute from frame 1
S[0] = { cam: (k, b) => keyed([[0, { ...pt(at('hetty1897', 0.5, 0.56)), z: 1.62, r: 0.06 }], [0.7, { ...pt(at('hetty1897', 0.5, 0.52)), z: 1.32, r: 0.03 }], [b.d, { ...pt(at('hetty1897', 0.5, 0.62)), z: 1.38, r: 0.0 }]], k),
  draw(x, k, b) {
    pinLabel(x, at('hetty1897', 0.62, 0.8), 'ONE BLACK DRESS', seg(k, 0.25, 1.1), -1, 120);
    hookText(x, 1);
  } };
// 1 MAP: glide to the map, pin New Bedford, name card
S[1] = { cam: (k, b) => keyed([[0, { ...pt(at('hetty1897', 0.6, 0.5)), z: 1.2, r: 0.02 }], [0.55, { ...pt(mapAt([PIN.bedford[0] - 380, PIN.bedford[1]])), z: 0.95, r: -0.01 }], [b.d, { ...pt(mapAt([PIN.bedford[0] - 330, PIN.bedford[1]])), z: 1.0, r: -0.01 }]], k),
  draw(x, k) {
    pinLabel(x, mapAt(PIN.bedford), 'NEW BEDFORD, MASS.', seg(k, 0.5, 1.3), -1, 110, -120);
    nameCard(x, seg(k, 0.35, 0.8));
  } };
// 2 HOBOKEN: map zooms to New York, dashed hop across the Hudson, then the loupe on the Hoboken photo
S[2] = { cam: (k, b) => keyed([[0, { ...pt(mapAt([PIN.bedford[0] - 330, PIN.bedford[1]])), z: 1.0, r: -0.01 }], [1.0, { ...pt(mapAt(PIN.nyc)), z: 2.4, r: 0 }], [b.d * 0.55, { ...pt(mapAt(PIN.nyc)), z: 2.6, r: 0 }], [b.d * 0.55 + 0.6, { ...pt(at('hoboken', 0.5, 0.5)), z: 1.25, r: 0.04 }], [b.d, { ...pt(at('hoboken', 0.5, 0.48)), z: 1.32, r: 0.04 }]], k),
  draw(x, k, b) {
    const m = b.d * 0.55;
    if (k < m + 0.3) {
      const a = w2s(mapAt(PIN.nyc)), h = w2s(mapAt(PIN.hoboken)), p = seg(k, 0.9, 1.6);
      x.save(); x.strokeStyle = SIG; x.lineWidth = 8; x.setLineDash([16, 10]); x.beginPath(); x.moveTo(a[0], a[1]);
      x.quadraticCurveTo((a[0] + h[0]) / 2, Math.min(a[1], h[1]) - 120, lerp(a[0], h[0], p), lerp(a[1], h[1], p) - 120 * 4 * p * (1 - p) * 0); x.stroke(); x.restore();
      pinLabel(x, mapAt(PIN.nyc), 'NEW YORK', seg(k, 0.6, 1.4), 1, 90, 60);
      pinLabel(x, mapAt(PIN.hoboken), 'HOBOKEN, N.J.', seg(k, 1.2, 2.0), -1, 150, -60);
    }
    if (k > m + 0.5) { loupe(x, at('hoboken', 0.5, 0.55), 130, 2.0, seg(k, m + 0.5, m + 0.95)); }
    reading(x, 130, 'WHY HOBOKEN?', 'AVOID N.Y. TAX', 'to dodge New York property tax', seg(k, m + 0.7, m + 1.0));
  } };
// 3 HER RULE: quote card, the key line lights up and gets underlined
S[3] = { cam: (k, b) => keyed([[0, { ...pt(at('quote', 0.5, 0.45)), z: 1.0, r: 0.0 }], [0.6, { ...pt(at('quote', 0.5, 0.42)), z: 1.18, r: 0.02 }], [b.d, { ...pt(at('quote', 0.5, 0.42)), z: 1.24, r: 0.02 }]], k),
  draw(x, k) {
    const u = seg(k, 0.7, 1.3), v = seg(k, 2.0, 2.6);
    underline(x, 'quote', 170 / QH, 0.07, 0.78, u); underline(x, 'quote', 275 / QH, 0.07, 0.62, u);
    underline(x, 'quote', 380 / QH, 0.07, 0.82, v * 0.5); 
    pinLabel(x, at('quote', 0.92, 0.1), 'HER SECRET', seg(k, 0.3, 1.0), -1, 70, -70);
    reading(x, 980, 'KEEP', 'CASH READY', 'so she could buy in a panic', seg(k, 2.0, 2.3));
  } };
// 4 PANIC OF 1907: loupe on the Wall Street crowd, then into the photograph, then the $1.1M reading counts up
S[4] = { cam: (k, b) => keyed([[0, { ...pt(at('quote', 0.4, 0.6)), z: 1.1, r: 0.02 }], [0.6, { ...pt(at('wallst', 0.5, 0.5)), z: 1.05, r: -0.03 }], [b.d, { ...pt(at('wallst', 0.52, 0.5)), z: 1.15, r: -0.03 }]], k),
  draw(x, k, b) {
    const land = seg(k, 0.6, 1.05), grow = ss(seg(k, 1.4, 2.4));
    if (grow < 1) loupe(x, at('wallst', 0.5, 0.6), lerp(140, 900, grow), lerp(2.0, 1.15, grow), land);
    if (grow > 0) intoPhoto(x, 'wallst', grow, seg(k, 1.4, b.d));
    pinLabel(x, at('wallst', 0.5, 0.2), 'WALL STREET, 1907', seg(k, 0.9, 1.6) * (1 - seg(k, 2.2, 2.5)), -1, 60);
    if (k > 2.4) { const c = seg(k, 3.3, 4.6); reading(x, 960, 'LOAN TO NEW YORK CITY', money(eout(c) * 1100000), 'Panic of 1907', seg(k, 3.3, 3.6)); }
    stamp(x, 'PANIC', seg(k, 0.6, 0.9) * (1 - seg(k, 2.4, 2.7)));
  } };
// 5 FORTUNE: the 1905 portrait, $100,000,000+ counts up
S[5] = { cam: (k, b) => keyed([[0, { ...pt(at('wallst', 0.6, 0.5)), z: 1.1, r: -0.02 }], [0.5, { ...pt(at('hetty1905', 0.5, 0.42)), z: 1.25, r: 0.04 }], [b.d, { ...pt(at('hetty1905', 0.5, 0.4)), z: 1.32, r: 0.04 }]], k),
  draw(x, k) {
    pinLabel(x, at('hetty1905', 0.5, 0.06), 'DIED 1916', seg(k, 0.4, 1.0), -1, 50);
    reading(x, 930, 'FORTUNE AT DEATH', money(eout(seg(k, 0.6, 2.0)) * 100000000) + '+', 'estimates: $100-200 million', seg(k, 0.5, 0.8));
  } };
// 6 TWIST: her daughter Sylvia, then the table becomes the index: 64 gifts
S[6] = { cam: (k, b) => keyed([[0, { ...pt(at('hetty1905', 0.3, 0.6)), z: 1.2, r: 0.03 }], [0.5, { ...pt(at('sylvia', 0.5, 0.45)), z: 1.2, r: -0.03 }], [1.9, { ...pt(at('sylvia', 0.5, 0.42)), z: 1.28, r: -0.03 }], [2.6, { x: 860, y: 600, z: 0.36, r: 0 }], [b.d, { x: 860, y: 600, z: 0.34, r: 0 }]], k),
  draw(x, k, b) {
    pinLabel(x, at('sylvia', 0.5, 0.06), 'HER DAUGHTER SYLVIA', seg(k, 0.5, 1.2) * (1 - seg(k, 1.9, 2.2)), -1, 50);
    gifts(x, seg(k, 2.3, Math.max(3.4, b.d - 1.1)));
    const e = seg(k, b.d - 2.0, b.d - 1.4);   // closing call-back line under the index
    if (e > 0) { x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 1000, W - 80, 120); x.fillStyle = SIG; x.fillRect(40, 1116, W - 80, 4);
      x.fillStyle = '#fff'; textFit(x, 'FROM ONE BLACK DRESS', W - 120, 50, '$px Head'); x.fillText('FROM ONE BLACK DRESS', W / 2, 1052);
      x.fillStyle = SIG; textFit(x, 'TO 64 GIFTS', W - 120, 50, '$px Head'); x.fillText('TO 64 GIFTS', W / 2, 1104); x.restore(); }
  } };

function pt(p) { return { x: p[0], y: p[1] }; }
function underline(x, name, v, u0, u1, k) {
  if (k <= 0) return; const a = w2s(at(name, u0, v + 0.03)), b = w2s(at(name, lerp(u0, u1, eout(k)), v + 0.03));
  x.save(); x.strokeStyle = SIG; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); x.restore();
}
function hookText(x, a) {
  x.save(); x.globalAlpha = a; x.textAlign = 'center';
  const f1 = textFit(x, 'THE RICHEST WOMAN IN AMERICA', W - 70, 52, '$px Head');
  plate(x, 22, 96, W - 44, 182); x.fillStyle = '#fff'; x.fillText('THE RICHEST WOMAN IN AMERICA', W / 2, 96 + 22 + f1);
  x.fillStyle = SIG; textFit(x, 'LIVED LIKE THIS', W - 80, 84, '$px Head'); x.fillText('LIVED LIKE THIS', W / 2, 96 + 160);
  x.restore();
}
function nameCard(x, k) {
  if (k <= 0) return; const a = eout(k); x.save(); x.globalAlpha = a; x.textAlign = 'center';
  plate(x, 70, 120 - (1 - a) * 20, W - 140, 150); x.fillStyle = SIG; x.fillRect(70, 266 - (1 - a) * 20, W - 140, 4);
  x.fillStyle = '#fff'; x.font = '600 64px Serif'; x.fillText('Hetty Green', W / 2, 200 - (1 - a) * 20);
  x.font = '700 30px Mono'; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText('1834 \u2013 1916', W / 2, 248 - (1 - a) * 20); x.restore();
}
function stamp(x, s, k) {
  if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2); x.translate(W - 160, 360); x.rotate(-0.16); x.scale(lerp(1.6, 1, eout(k)), lerp(1.6, 1, eout(k)));
  x.strokeStyle = SIG; x.lineWidth = 6; x.strokeRect(-125, -46, 250, 92); x.fillStyle = SIG; x.font = '64px Head'; x.textAlign = 'center'; x.fillText(s, 0, 24); x.restore();
}
// the photograph fills the frame with a slow push (no fake parallax on people)
function intoPhoto(x, name, a, k) {
  const o = O[name]; const z = Math.max(W / o.w, H / o.h) * lerp(1.0, 1.12, k);
  x.save(); x.globalAlpha = a; x.fillStyle = '#0c0d0e'; x.fillRect(0, 0, W, H);
  const w = o.w * z, h = o.h * z; x.drawImage(o.im, W / 2 - w / 2 - lerp(0, 30, k), H / 2 - h / 2, w, h);
  const vg = x.createRadialGradient(W / 2, FY, 200, W / 2, FY, 800); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)'); x.fillStyle = vg; x.fillRect(0, 0, W, H);
  x.restore();
}
// 64 gift tags fly into one index, counter lands on 64
function gifts(x, k) {
  if (k <= 0) return; const n = Math.floor(eout(k) * 64 + 0.001), cols = 8, cell = 62, X0 = (W - cols * cell) / 2 + 4, Y0 = 330;
  x.save(); x.globalAlpha = clamp(k * 4); plate(x, X0 - 30, Y0 - 150, cols * cell + 52, 8 * cell + 190); x.restore();
  x.save(); x.globalAlpha = clamp(k * 4); x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = '64px Head'; x.fillText(String(n) + ' GIFTS', W / 2, Y0 - 70);
  x.font = '700 24px Mono'; x.fillStyle = 'rgba(255,255,255,.7)'; x.fillText('COLLEGES \u00b7 CHURCHES \u00b7 HOSPITALS', W / 2, Y0 - 28);
  for (let i = 0; i < 64; i++) {
    const r = Math.floor(i / cols), c = i % cols, tx = X0 + c * cell, ty = Y0 + r * cell, p = clamp(eout(k) * 64 - i);
    if (p <= 0) continue; const fx = lerp(W / 2 + (c - 3.5) * 140, tx, eout(p)), fy = lerp(H + 60, ty, eout(p));
    x.fillStyle = i % 3 === 0 ? SIG : i % 3 === 1 ? '#f2ede2' : '#c9d6dc'; x.fillRect(fx, fy, cell - 10, cell - 10);
  }
  x.restore();
}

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
  g.save(); g.globalAlpha = 0.045; g.globalCompositeOperation = 'overlay'; const ox = (t * 977) % 256, oy = (t * 613) % 256;
  g.translate(-ox, -oy); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W + 256, H + 256); g.restore();
  // fade from/to nothing only at the very end
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
