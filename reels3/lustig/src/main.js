// Rich or Broke reel 3: Victor Lustig sold the Eiffel Tower, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/lustig (copied in by tools/sync.sh).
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
  Promise.all(['tower', 'terrasse', 'lustig'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ tower: a[0], terrasse: a[1], lustig: a[2] })),
]);
await document.fonts.load('600 20px Mono'); await document.fonts.load('700 20px Mono'); await document.fonts.load('700 20px Sans');
await document.fonts.load('900 20px Sans'); await document.fonts.load('600 20px Serif'); await document.fonts.load('20px Head');
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur }));
const DUR = B[B.length - 1].e;
window.DURATION = DUR;

// ---------- procedural paper objects (drawn once; illustrations, marked as such) ----------
function paper(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = '#efe7d6'; x.fillRect(0, 0, w, h);
  const id = x.getImageData(0, 0, w, h), d = id.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 10; d[i] += n; d[i + 1] += n; d[i + 2] += n * 0.8; }
  x.putImageData(id, 0, 0); draw(x, w, h); return c;
}
function lines(x, X, Y, w, n, gap = 30, a = 0.22) { x.fillStyle = `rgba(40,36,30,${a})`; for (let i = 0; i < n; i++) x.fillRect(X, Y + i * gap, w * (i % 5 === 4 ? 0.6 : 0.97 - (i * 37 % 9) / 60), 11); }
// map: France to Austria (Natural Earth, public domain)
const MAPB = { x0: -5, x1: 19, y0: 42, y1: 52.5 };
const MW = 1400, MH = Math.round(MW * (MAPB.y1 - MAPB.y0) / ((MAPB.x1 - MAPB.x0) * Math.cos(47 * Math.PI / 180)));
const mxy = (lon, lat) => [(lon - MAPB.x0) / (MAPB.x1 - MAPB.x0) * MW, (MAPB.y1 - lat) / (MAPB.y1 - MAPB.y0) * MH];
const MAP = paper(MW, MH, (x, w, h) => {
  x.fillStyle = '#c9d6dc'; x.fillRect(0, 0, w, h);
  for (const st of NE || []) for (const r of st.rings) {
    x.beginPath(); r.forEach(([lo, la], i) => { const [a, b] = mxy(lo, la); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath();
    x.fillStyle = '#efe7d6'; x.fill(); x.strokeStyle = 'rgba(40,40,40,.4)'; x.lineWidth = 1.6; x.stroke();
  }
  x.font = '600 34px Mono'; x.fillStyle = 'rgba(30,30,30,.5)'; x.textAlign = 'center';
  for (const [n, lo, la] of [['FRANCE', 2.4, 46.4], ['GERMANY', 10.2, 50.6], ['ITALY', 11.6, 44.2], ['SWITZ.', 8.0, 46.9]]) { const [a, b] = mxy(lo, la); x.fillText(n, a, b); }
  x.strokeStyle = 'rgba(20,20,20,.6)'; x.lineWidth = 6; x.strokeRect(3, 3, w - 6, h - 6);
});
const PIN = { paris: mxy(2.35, 48.86), vienna: mxy(16.37, 48.21) };
// the road Paris -> Vienna (a gentle arc)
const ROUTE = [], BACK = []; for (let i = 0; i <= 24; i++) { const u = i / 24; const lo = lerp(2.35, 16.37, u), la = lerp(48.86, 48.21, u); ROUTE.push(mxy(lo, la + Math.sin(Math.PI * u) * 1.1)); BACK.push(mxy(16.37 - (lo - 2.35), lerp(48.21, 48.86, u) - Math.sin(Math.PI * u) * 1.2)); }
// newspaper clipping (illustration)
const NW = 1000, NH = 1240;
const NEWS = paper(NW, NH, (x, w, h) => {
  x.fillStyle = '#1d1a17'; x.textAlign = 'center'; x.font = '700 80px Serif'; x.fillText('NOUVELLES DE PARIS', w / 2, 120);
  x.fillStyle = 'rgba(40,36,30,.6)'; x.fillRect(50, 150, w - 100, 5); x.font = '600 30px Mono'; x.fillText('PARIS  \u00b7  1925', w / 2, 200); x.fillRect(50, 222, w - 100, 2);
  x.fillStyle = '#1d1a17'; x.font = '700 70px Serif'; x.fillText('THE EIFFEL TOWER', w / 2, 320); x.fillText('NEEDS COSTLY', w / 2, 400); x.fillText('REPAIRS', w / 2, 480);
  lines(x, 60, 560, 420, 18); lines(x, 520, 560, 420, 18);
  x.textAlign = 'left'; x.font = '600 24px Mono'; x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 60, h - 40);
});
// forged letter (illustration)
const LW = 1000, LH = 1300;
const LETTER = paper(LW, LH, (x, w, h) => {
  x.fillStyle = '#1d1a17'; x.textAlign = 'center'; x.font = '700 44px Serif'; x.fillText('R\u00c9PUBLIQUE FRAN\u00c7AISE', w / 2, 110);
  x.font = '600 34px Serif'; x.fillText('Minist\u00e8re des Postes et T\u00e9l\u00e9graphes', w / 2, 170); x.fillStyle = 'rgba(40,36,30,.6)'; x.fillRect(80, 200, w - 160, 3);
  x.textAlign = 'left'; x.fillStyle = '#1d1a17'; x.font = '700 40px Mono'; x.fillText('CONFIDENTIAL', 80, 290);
  x.font = '600 34px Mono'; x.fillText('Sale of the Eiffel Tower', 80, 370); x.fillText('for scrap metal.', 80, 418);
  lines(x, 80, 480, w - 160, 9, 34);
  x.font = '600 34px Mono'; x.fillText('Meeting: a grand hotel, Paris', 80, 840);
  lines(x, 80, 890, w - 160, 4, 34);
  x.font = 'italic 600 54px Serif'; x.fillText('V. Lustig', 560, 1130); x.fillStyle = 'rgba(40,36,30,.5)'; x.fillRect(540, 1150, 360, 2);
  x.font = '600 24px Mono'; x.fillText('Deputy Director-General', 560, 1185);
  x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 80, h - 40);
});

// ---------- the table: one row, 1000 apart; the map hangs above ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('tower', A.tower, 0, 0, 560, -0.02);
put('lustig', A.lustig, 1000, 0, 400, 0.04);
put('news', NEWS, 2000, 0, 560, -0.03, 'paper');
put('letter', LETTER, 3000, 0, 560, 0.025, 'paper');
put('terrasse', A.terrasse, 4000, 0, 640, -0.02);
put('map', MAP, 2000, -1300, 760, 0.02, 'paper');
const ORDER = ['tower', 'lustig', 'news', 'letter', 'terrasse', 'map'];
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
function pt(p) { return { x: p[0], y: p[1] }; }
// route on the map from share a to b (dashed, signal colour); rev = Vienna -> Paris
function route(x, a, b, rev = false) {
  if (b <= a) return; const R = rev ? BACK : ROUTE, n = R.length - 1;
  x.save(); x.strokeStyle = SIG; x.lineWidth = 7; x.setLineDash([14, 9]); x.lineCap = 'round'; x.beginPath();
  for (let i = 0; i <= 60; i++) { const u = lerp(a, b, i / 60) * n, j = Math.min(n - 1, Math.floor(u)), f = u - j;
    const p = w2s(mapAt([lerp(R[j][0], R[j + 1][0], f), lerp(R[j][1], R[j + 1][1], f)])); i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]); }
  x.stroke(); x.restore();
}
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
const TW = [0.5, 0.42];   // the tower's waist in the photo
// 0 HOOK: the tower, SOLD slams on it; then the man
S[0] = { cam: (k, b) => keyed([[0, { ...pt(at('tower', 0.5, 0.46)), z: 1.5, r: 0.04 }], [1.6, { ...pt(at('tower', 0.5, 0.48)), z: 1.22, r: 0.0 }], [2.3, { ...pt(at('lustig', 0.5, 0.42)), z: 1.18, r: 0.03 }], [b.d, { ...pt(at('lustig', 0.5, 0.4)), z: 1.26, r: 0.03 }]], k),
  draw(x, k, b) {
    if (k < 2.0) stamp(x, 'SOLD', seg(k, 0.25, 0.55), W / 2 + 10, 640, -0.16, 110);
    hookText(x, 1 - seg(k, 2.1, 2.35), 'THIS MAN SOLD', 'THE EIFFEL TOWER');
    nameCard(x, seg(k, 2.35, 2.7), 'Victor Lustig', 'CON MAN \u00b7 1890 \u2013 1947');
  } };
// 1 PARIS 1925: map pin, then the newspaper
S[1] = { cam: (k, b) => keyed([[0, { ...pt(mapAt([PIN.paris[0] + 160, PIN.paris[1]])), z: 1.0, r: 0 }], [1.7, { ...pt(mapAt([PIN.paris[0] + 120, PIN.paris[1] - 20])), z: 1.15, r: 0 }], [2.4, { ...pt(at('news', 0.5, 0.3)), z: 1.2, r: -0.02 }], [b.d, { ...pt(at('news', 0.5, 0.33)), z: 1.3, r: -0.02 }]], k),
  draw(x, k, b) {
    if (k < 2.1) pinLabel(x, mapAt(PIN.paris), 'PARIS, 1925', seg(k, 0.3, 0.9), -1, 110);
    underline(x, 'news', 0.405, 0.2, 0.8, seg(k, 3.2, 3.9));
  } };
// 2 FORGED LETTERS + hotel
S[2] = { cam: (k, b) => keyed([[0, { ...pt(at('news', 0.5, 0.35)), z: 1.3, r: -0.02 }], [0.6, { ...pt(at('letter', 0.5, 0.28)), z: 1.25, r: 0.02 }], [2.4, { ...pt(at('letter', 0.5, 0.32)), z: 1.32, r: 0.02 }], [3.0, { ...pt(at('letter', 0.45, 0.66)), z: 1.32, r: 0.02 }], [b.d, { ...pt(at('letter', 0.45, 0.66)), z: 1.38, r: 0.02 }]], k),
  draw(x, k, b) {
    if (k < 2.6) stamp(x, 'FAKE', seg(k, 0.9, 1.2), W - 200, 330, -0.14, 72);
    underline(x, 'letter', 0.66, 0.08, 0.72, seg(k, 3.1, 3.7));
    if (k > 3.0) pinLabel(x, at('letter', 0.6, 0.655), 'SCRAP DEALERS', seg(k, 3.3, 3.9), -1, 150);
  } };
// 3 SECRET SALE, FOR SCRAP: back to the tower
S[3] = { cam: (k, b) => keyed([[0, { ...pt(at('letter', 0.45, 0.4)), z: 1.3, r: 0.02 }], [0.7, { ...pt(at('tower', 0.5, 0.5)), z: 1.08, r: -0.01 }], [b.d, { ...pt(at('tower', 0.5, 0.48)), z: 1.16, r: -0.01 }]], k),
  draw(x, k, b) {
    stamp(x, 'FOR SCRAP', seg(k, 2.2, 2.5), W / 2, 700, -0.1, 80);
    if (k > 0.8) reading(x, 130, 'THE TOWER IS', '7,300 TONNES', 'of iron', seg(k, 0.9, 1.2));
  } };
// 4 PAID + BRIBE, then fled to Austria
S[4] = { cam: (k, b) => keyed([[0, { ...pt(at('letter', 0.55, 0.85)), z: 1.35, r: 0.02 }], [2.0, { ...pt(at('letter', 0.6, 0.86)), z: 1.42, r: 0.02 }], [2.6, { ...pt(mapAt([(PIN.paris[0] + PIN.vienna[0]) / 2, PIN.paris[1] - 40])), z: 0.9, r: 0 }], [b.d, { ...pt(mapAt([(PIN.paris[0] + PIN.vienna[0]) / 2, PIN.paris[1] - 40])), z: 0.92, r: 0 }]], k),
  draw(x, k, b) {
    if (k < 2.3) reading(x, 130, 'ONE DEALER PAID', '70,000 FRANCS', '+ A BRIBE', seg(k, 0.2, 0.5) * (1 - seg(k, 2.1, 2.3)));
    if (k > 2.4) { route(x, 0, ss(seg(k, 2.6, 3.8))); pinLabel(x, mapAt(PIN.vienna), 'AUSTRIA', seg(k, 3.4, 3.9), -1, 110); }
  } };
// 5 TOO ASHAMED; then back to Paris to do it again
S[5] = { cam: (k, b) => keyed([[0, { ...pt(mapAt([(PIN.paris[0] + PIN.vienna[0]) / 2, PIN.paris[1] - 40])), z: 0.92, r: 0 }], [b.d, { ...pt(mapAt([(PIN.paris[0] + PIN.vienna[0]) / 2, PIN.paris[1] - 30])), z: 0.97, r: 0 }]], k),
  draw(x, k, b) {
    route(x, 0, 1);
    if (k < 2.5) stamp(x, 'NO POLICE', seg(k, 0.6, 0.9), W / 2, 330, -0.1, 76);
    if (k > 2.4) route(x, 0, ss(seg(k, 2.5, 3.6)), true);
    if (k > 3.4) stamp(x, 'AGAIN', seg(k, 3.6, 3.9), W / 2, 330, -0.1, 90);
    pinLabel(x, mapAt(PIN.paris), 'PARIS', seg(k, 2.6, 3.1), -1, 110, -40);
  } };
// 6 ALCATRAZ; the tower still stands (callback to the first frame)
S[6] = { cam: (k, b) => keyed([[0, { ...pt(at('lustig', 0.5, 0.42)), z: 1.2, r: 0.03 }], [1.5, { ...pt(at('lustig', 0.5, 0.4)), z: 1.3, r: 0.03 }], [2.2, { ...pt(at('tower', 0.5, 0.48)), z: 1.22, r: 0 }], [b.d, { ...pt(at('tower', 0.5, 0.46)), z: 1.36, r: 0 }]], k),
  draw(x, k, b) {
    if (k < 1.9) { stamp(x, 'ALCATRAZ', seg(k, 0.15, 0.45), W / 2, 640, -0.1, 80); nameCard(x, seg(k, 0.2, 0.5) * (1 - seg(k, 1.7, 1.9)), 'Alcatraz', 'PRISON \u00b7 FROM 1935'); }
    const e = seg(k, 3.35, 3.75);   // after the last spoken caption (no overlap)
    if (e > 0) { x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 790, W - 80, 120); x.fillStyle = SIG; x.fillRect(40, 906, W - 80, 4);
      x.fillStyle = '#fff'; textFit(x, 'THE TOWER', W - 120, 50, '$px Head'); x.fillText('THE TOWER', W / 2, 842);
      x.fillStyle = SIG; textFit(x, 'IS STILL STANDING', W - 120, 50, '$px Head'); x.fillText('IS STILL STANDING', W / 2, 894); x.restore(); }
  } };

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
