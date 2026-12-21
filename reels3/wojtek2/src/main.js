// Military FB (Asma 6): Wojtek the soldier bear, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/wojtek (copied in by tools/sync.sh).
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
  Promise.all(['bear', 'iran', 'cassino', 'wrestle', 'scotland'].map(n => img(`assets/p_${n}.jpg`)))
    .then(a => ({ bear: a[0], iran: a[1], cassino: a[2], wrestle: a[3], scotland: a[4] })),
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
// map card: Scotland to Iran, Natural Earth (public domain); the company's route is drawn on top live
const MAPB = { x0: -11, x1: 55, y0: 25, y1: 59 };
const MW = 1400, MH = Math.round(MW * (MAPB.y1 - MAPB.y0) / ((MAPB.x1 - MAPB.x0) * Math.cos(42 * Math.PI / 180)));
const mxy = (lon, lat) => [(lon - MAPB.x0) / (MAPB.x1 - MAPB.x0) * MW, (MAPB.y1 - lat) / (MAPB.y1 - MAPB.y0) * MH];
const MAP = paper(MW, MH, (x, w, h) => {
  x.fillStyle = '#c9d6dc'; x.fillRect(0, 0, w, h);               // sea
  for (const st of NE || []) for (const r of st.rings) {
    x.beginPath(); r.forEach(([lo, la], i) => { const [a, b] = mxy(lo, la); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath();
    x.fillStyle = '#efe7d6'; x.fill(); x.strokeStyle = 'rgba(40,40,40,.4)'; x.lineWidth = 1.6; x.stroke();
  }
  x.font = '600 30px Mono'; x.fillStyle = 'rgba(30,30,30,.55)'; x.textAlign = 'center';
  for (const [n, lo, la] of [['IRAN', 53, 31.5], ['IRAQ', 43.2, 32.2], ['EGYPT', 29, 27], ['ITALY', 13.5, 44.2], ['BRITAIN', -1.8, 52.6], ['TURKEY', 35, 39]]) { const [a, b] = mxy(lo, la); x.fillText(n, a, b); }
  x.strokeStyle = 'rgba(20,20,20,.6)'; x.lineWidth = 6; x.strokeRect(3, 3, w - 6, h - 6);
});
const WR = [0.53, 0.47], IRANP = [0.62, 0.68], SC = [0.36, 0.53];   // where the bear is in each photo (u, v)   // where the bear is in each photo (u, v)
const PIN = { hamadan: mxy(48.5, 34.8), egypt: mxy(29.9, 31.2), cassino: mxy(13.8, 41.49), edinburgh: mxy(-3.19, 55.95) };
// the company's road: Iran -> Iraq -> Palestine -> Egypt -> Italy (1944) -> Scotland (1946); ROUTE_AT[i] = share of the line at stop i
const ROUTE = [[48.5, 34.8], [44.4, 33.3], [38, 32.6], [34.5, 31.4], [29.9, 31.2], [23, 34.6], [17.6, 38.6], [15.2, 40.6], [13.8, 41.49], [9, 39], [1, 37.2], [-6, 36.3], [-10, 42], [-9.5, 50], [-5, 54.6], [-3.19, 55.95]].map(([a, b]) => mxy(a, b));
const RL = [0]; for (let i = 1; i < ROUTE.length; i++) RL.push(RL[i - 1] + Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]));
const RS = i => RL[i] / RL[RL.length - 1];   // share of the whole line at stop i (4 = Egypt, 8 = Cassino, 15 = Edinburgh)
// enlistment card (an illustration in the style of a 1940s army form, not a real document)
const QW = 1100, QH = 760;
const QCARD = paper(QW, QH, (x, w, h) => {
  x.fillStyle = '#2a2622'; x.textAlign = 'left';
  x.font = '700 40px Mono'; x.fillText('POLISH ARMY  \u00b7  2nd CORPS', 70, 100);
  x.fillStyle = 'rgba(40,36,30,.35)'; x.fillRect(70, 124, w - 140, 4); x.fillStyle = '#2a2622';
  const rows = [['NAME', 'WOJTEK'], ['RANK', 'PRIVATE'], ['UNIT', '22nd ARTILLERY SUPPLY COY'], ['FROM', 'IRAN, 1942']];
  rows.forEach(([a, b], i) => { x.font = '600 32px Mono'; x.fillStyle = 'rgba(40,36,30,.6)'; x.fillText(a, 70, 220 + i * 110);
    x.font = '700 50px Mono'; x.fillStyle = '#1d1a17'; x.fillText(b, 250, 222 + i * 110);
    x.fillStyle = 'rgba(40,36,30,.25)'; x.fillRect(250, 240 + i * 110, w - 320, 2); });
  x.font = '600 24px Mono'; x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 70, h - 40);
});

// ---------- the table: objects in world units (1 unit = 1 px at zoom 1) ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') {
  if (!im) im = paper(600, 760, (c, w2, h2) => { c.fillStyle = '#999'; c.font = '600 40px Mono'; c.fillText('[ ' + name + ' ]', 60, h2 / 2); });
  O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind };
}
// one row, 1000 apart, so nothing else sits under the subject (the Reels caption/buttons zone stays clear); the map hangs above
put('wrestle', A.wrestle, 0, 0, 640, -0.03);
put('iran', A.iran, 1000, 0, 420, 0.05);
put('quote', QCARD, 2000, 0, 560, -0.02, 'paper');
put('cassino', A.cassino, 3000, 0, 600, 0.03);
put('scotland', A.scotland, 4000, 0, 520, -0.03);
put('bear', A.bear, 5000, 0, 540, 0.02);
put('map', MAP, 2500, -1300, 720, 0.02, 'paper');
const ORDER = ['wrestle', 'iran', 'quote', 'cassino', 'scotland', 'bear', 'map'];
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
// route drawn on the map from share a to share b (screen space, dashed, signal colour)
function route(x, a, b) {
  if (b <= a) return; const T = RL[RL.length - 1]; x.save(); x.strokeStyle = SIG; x.lineWidth = 7; x.setLineDash([14, 9]); x.lineCap = 'round'; x.beginPath();
  let first = true;
  for (let i = 0; i < ROUTE.length - 1; i++) {
    const s0 = RL[i] / T, s1 = RL[i + 1] / T; if (s1 < a || s0 > b) continue;
    const u0 = clamp((a - s0) / (s1 - s0)), u1 = clamp((b - s0) / (s1 - s0));
    const p0 = w2s(mapAt([lerp(ROUTE[i][0], ROUTE[i + 1][0], u0), lerp(ROUTE[i][1], ROUTE[i + 1][1], u0)]));
    const p1 = w2s(mapAt([lerp(ROUTE[i][0], ROUTE[i + 1][0], u1), lerp(ROUTE[i][1], ROUTE[i + 1][1], u1)]));
    if (first) { x.moveTo(p0[0], p0[1]); first = false; } x.lineTo(p1[0], p1[1]);
  }
  x.stroke(); x.restore();
}
const MC = PIN.cassino;
// 0 HOOK: the wrestling photo; the joke readable on mute from frame 1
S[0] = { cam: (k, b) => keyed([[0, { ...pt(at('wrestle', 0.62, 0.5)), z: 1.75, r: 0.05 }], [0.7, { ...pt(at('wrestle', 0.6, 0.46)), z: 1.4, r: 0.02 }], [b.d, { ...pt(at('wrestle', 0.58, 0.48)), z: 1.3, r: 0.0 }]], k),
  draw(x, k, b) {
    pinLabel(x, at('wrestle', WR[0], WR[1]), 'THE SOLDIER', seg(k, 1.4, 2.1), -1, 120, 20);
    hookText(x, 1);
  } };
// 1 HE WAS A BEAR: map pin Iran 1942 + name card, then the cub on his chain
S[1] = { cam: (k, b) => { const m = b.d * 0.62; return keyed([[0, { ...pt(at('wrestle', 0.58, 0.48)), z: 1.3, r: 0 }], [1.2, { ...pt(at('wrestle', WR[0], WR[1] + 0.05)), z: 1.85, r: 0.03 }], [1.9, { ...pt(mapAt([PIN.hamadan[0] - 120, PIN.hamadan[1] - 40])), z: 1.25, r: -0.01 }], [m, { ...pt(mapAt([PIN.hamadan[0] - 100, PIN.hamadan[1] - 40])), z: 1.3, r: -0.01 }], [m + 0.6, { ...pt(at('iran', 0.5, 0.5)), z: 1.3, r: 0.05 }], [b.d, { ...pt(at('iran', 0.5, 0.48)), z: 1.36, r: 0.05 }]], k); },
  draw(x, k, b) {
    const m = b.d * 0.62;
    if (k < 1.7) pinLabel(x, at('wrestle', WR[0], WR[1]), 'A BEAR', seg(k, 0.4, 1.0), -1, 110, 20);
    if (k > 1.8 && k < m + 0.4) pinLabel(x, mapAt(PIN.hamadan), 'IRAN, 1942', seg(k, 2.0, 2.6), -1, 110, -60);
    nameCard(x, seg(k, 1.9, 2.3) * (1 - seg(k, m - 0.2, m + 0.1)));
    if (k > m + 0.4) pinLabel(x, at('iran', IRANP[0], IRANP[1]), 'A BEAR CUB', seg(k, m + 0.5, m + 1.0), -1, 90);
  } };
// 2 PRIVATE: "no pets" stamp, the form, the rank
S[2] = { cam: (k, b) => keyed([[0, { ...pt(at('iran', 0.4, 0.6)), z: 1.2, r: 0.04 }], [0.55, { ...pt(at('quote', 0.5, 0.48)), z: 1.05, r: -0.02 }], [b.d, { ...pt(at('quote', 0.5, 0.46)), z: 1.14, r: -0.02 }]], k),
  draw(x, k, b) {
    stamp(x, 'NO PETS', seg(k, 0.4, 0.7) * (1 - seg(k, 1.6, 1.9)));
    underline(x, 'quote', 352 / QH, 0.22, 0.55, seg(k, 2.0, 2.5));
    reading(x, 130, 'SIGNED UP AS A', 'PRIVATE', '22nd Artillery Supply Company', seg(k, 2.0, 2.3));
  } };
// 3 MONTE CASSINO: route Egypt -> Italy, then the battlefield photo
S[3] = { cam: (k, b) => keyed([[0, { ...pt(mapAt([900, 560])), z: 0.95, r: 0 }], [1.2, { ...pt(mapAt([MC[0] + 60, MC[1] + 40])), z: 1.2, r: 0 }], [1.7, { ...pt(at('cassino', 0.5, 0.42)), z: 1.05, r: -0.03 }], [b.d, { ...pt(at('cassino', 0.48, 0.4)), z: 1.14, r: -0.03 }]], k),
  draw(x, k, b) {
    if (k < 1.6) { route(x, 0, lerp(RS(4) * 0.6, RS(8), ss(seg(k, 0.1, 1.1)))); pinLabel(x, mapAt(MC), 'MONTE CASSINO, 1944', seg(k, 0.7, 1.3), -1, 110, 40); }
    if (k > 1.9) reading(x, 130, 'ONE CRATE OF SHELLS', '45 KG', 'about 100 lb', seg(k, 2.0, 2.3));
  } };
// 4 BROKEN UP: route to Edinburgh, then the post-war photo (music turns to piano here)
S[4] = { cam: (k, b) => keyed([[0, { ...pt(mapAt([720, 470])), z: 0.9, r: 0 }], [0.4, { ...pt(mapAt([720, 460])), z: 0.95, r: 0 }], [1.7, { ...pt(mapAt([720, 460])), z: 0.98, r: 0 }], [2.3, { ...pt(at('scotland', 0.5, 0.5)), z: 0.92, r: -0.03 }], [b.d, { ...pt(at('scotland', 0.48, 0.47)), z: 0.96, r: -0.03 }]], k),
  draw(x, k, b) {
    if (k < 2.2) { route(x, 0, lerp(RS(8), 1, ss(seg(k, 0.3, 1.4)))); pinLabel(x, mapAt(PIN.edinburgh), 'EDINBURGH ZOO', seg(k, 1.1, 1.7), 1, 80, 60); }
  } };
// 5 PAYOFF: slow push on his face while the old soldiers call him; then back to his soldier friend, hold
S[5] = { cam: (k, b) => keyed([[0, { ...pt(at('scotland', 0.48, 0.47)), z: 0.96, r: -0.03 }], [b.d - 3.4, { ...pt(at('scotland', SC[0], SC[1])), z: 1.45, r: -0.03 }], [b.d - 2.6, { ...pt(at('bear', 0.55, 0.47)), z: 1.12, r: 0.02 }], [b.d, { ...pt(at('bear', 0.55, 0.45)), z: 1.18, r: 0.02 }]], k),
  draw(x, k, b) {
    const e = seg(k, b.d - 2.3, b.d - 1.7);
    if (e > 0) { x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 790, W - 80, 120); x.fillStyle = SIG; x.fillRect(40, 906, W - 80, 4);
      x.fillStyle = '#fff'; textFit(x, 'CORPORAL WOJTEK', W - 120, 50, '$px Head'); x.fillText('CORPORAL WOJTEK', W / 2, 842);
      x.fillStyle = SIG; textFit(x, '1942 \u2013 1963', W - 120, 50, '$px Head'); x.fillText('1942 \u2013 1963', W / 2, 894); x.restore(); }
  } };

function pt(p) { return { x: p[0], y: p[1] }; }
function underline(x, name, v, u0, u1, k) {
  if (k <= 0) return; const a = w2s(at(name, u0, v + 0.03)), b = w2s(at(name, lerp(u0, u1, eout(k)), v + 0.03));
  x.save(); x.strokeStyle = SIG; x.lineWidth = 6; x.lineCap = 'round'; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke(); x.restore();
}
function hookText(x, a) {
  x.save(); x.globalAlpha = a; x.textAlign = 'center';
  const f1 = textFit(x, 'THIS SOLDIER LOVED BEER', W - 70, 52, '$px Head');
  plate(x, 22, 96, W - 44, 182); x.fillStyle = '#fff'; x.fillText('THIS SOLDIER LOVED BEER', W / 2, 96 + 22 + f1);
  x.fillStyle = SIG; textFit(x, 'AND WRESTLED HIS FRIENDS', W - 80, 84, '$px Head'); x.fillText('AND WRESTLED HIS FRIENDS', W / 2, 96 + 160);
  x.restore();
}
function nameCard(x, k) {
  if (k <= 0) return; const a = eout(k); x.save(); x.globalAlpha = a; x.textAlign = 'center';
  plate(x, 70, 120 - (1 - a) * 20, W - 140, 150); x.fillStyle = SIG; x.fillRect(70, 266 - (1 - a) * 20, W - 140, 4);
  x.fillStyle = '#fff'; x.font = '600 64px Serif'; x.fillText('Wojtek', W / 2, 200 - (1 - a) * 20);
  x.font = '700 30px Mono'; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText('THE SOLDIER BEAR \u00b7 1942 \u2013 1963', W / 2, 248 - (1 - a) * 20); x.restore();
}
function stamp(x, s, k) {
  if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2); x.translate(W - 230, 360); x.rotate(-0.12); x.scale(lerp(1.25, 1, eout(k)), lerp(1.25, 1, eout(k)));
  x.font = '64px Head'; const sw = x.measureText(s).width + 50; x.strokeStyle = SIG; x.lineWidth = 6; x.strokeRect(-sw / 2, -46, sw, 92); x.fillStyle = SIG; x.textAlign = 'center'; x.fillText(s, 0, 24); x.restore();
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
  if (k <= 0) return; const n = Math.floor(eout(k) * 64 + 0.001), cols = 8, cell = 54, X0 = (W - cols * cell) / 2 + 4, Y0 = 330;
  x.save(); x.globalAlpha = clamp(k * 4); plate(x, X0 - 30, Y0 - 150, cols * cell + 52, 8 * cell + 190); x.restore();
  x.save(); x.globalAlpha = clamp(k * 4); x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = '64px Head'; x.fillText(String(n) + ' GIFTS', W / 2, Y0 - 70);
  x.font = '700 24px Mono'; x.fillStyle = 'rgba(255,255,255,.7)'; x.fillText('COLLEGES \u00b7 CHURCHES \u00b7 HOSPITALS', W / 2, Y0 - 28);
  for (let i = 0; i < 64; i++) {
    const r = Math.floor(i / cols), c = i % cols, tx = X0 + c * cell, ty = Y0 + r * cell, p = clamp(eout(k) * 64 - i);
    if (p <= 0) continue; const fx = lerp(W / 2 + (c - 3.5) * 60, tx, eout(p)), fy = lerp(H + 60, ty, eout(p));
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
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.22; g.globalCompositeOperation = 'overlay'; const ox = Math.round(t * 977) % 256, oy = Math.round(t * 613) % 256;   // whole pixels: a fractional offset blurs the grain
  g.translate(-ox, -oy); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();
  // fine print grain (normal blend, device pixels): old scans keep real 1080 detail
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.055; g.translate(-(Math.round(t * 571) % 256), -(Math.round(t * 389) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();  // grain in device pixels = real 1080 detail
  // fade from/to nothing only at the very end
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
