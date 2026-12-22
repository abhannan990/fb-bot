// Rich or Broke reel 7: J.P. Morgan locks the bankers in his library, Panic of 1907, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/morgan (copied in by tools/sync.sh).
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
  Promise.all(['morgan', 'bears'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ morgan: a[0], bears: a[1] })),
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
// the pledge (illustration of an agreement, not the real document)
const PW = 900, PH = 1150;
const SIGS = [];
const PLEDGE = paper(PW, PH, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 52px Serif'; x.fillText('AGREEMENT', w / 2, 130);
  x.font = '600 28px Mono'; x.fillText('NEW YORK  \u00b7  NOVEMBER 1907', w / 2, 180); x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(90, 210, w - 180, 3);
  x.fillStyle = '#2a2219'; x.font = '600 34px Serif'; ['We, the undersigned trust', 'companies, agree to lend', 'to save the weaker banks:'].forEach((l, i) => x.fillText(l, w / 2, 290 + i * 50));
  x.font = '700 92px Serif'; x.fillText('$25,000,000', w / 2, 520);
  x.fillStyle = 'rgba(40,36,30,.35)'; for (let i = 0; i < 6; i++) { const yy = 640 + i * 70; x.fillRect(110, yy, w - 220, 2); SIGS.push(yy); }
  x.textAlign = 'left'; x.font = '600 22px Mono'; x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 90, h - 50);
}, '#ece2c8');
// floor plan of the library (drawn illustration): rooms + the one front door
const LW = 900, LH = 1000;
const PLAN = paper(LW, LH, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText("MORGAN'S LIBRARY", w / 2, 100);
  x.font = '600 26px Mono'; x.fillText('NEW YORK  \u00b7  2 NOVEMBER 1907', w / 2, 146);
  x.strokeStyle = '#2a2219'; x.lineWidth = 8; x.strokeRect(90, 230, w - 180, 600);
  x.lineWidth = 4; x.beginPath(); x.moveTo(330, 230); x.lineTo(330, 830); x.moveTo(570, 230); x.lineTo(570, 830); x.stroke();
  x.font = '600 24px Mono'; x.fillStyle = 'rgba(40,36,30,.7)'; x.fillText('WEST ROOM', 210, 270); x.fillText('ROTUNDA', 450, 270); x.fillText('EAST ROOM', 690, 270);
  x.fillStyle = '#ece2c8'; x.fillRect(410, 822, 80, 16); x.fillStyle = '#2a2219'; x.font = '700 26px Mono'; x.fillText('FRONT DOOR', w / 2, 890);
  x.textAlign = 'left'; x.font = '600 22px Mono'; x.fillStyle = 'rgba(40,36,30,.45)'; x.fillText('ILLUSTRATION', 90, h - 40);
}, '#ece2c8');
// a big brass door key (drawn)
const KEY = (() => { const c = document.createElement('canvas'); c.width = 900; c.height = 360; const x = c.getContext('2d');
  const gr = x.createLinearGradient(0, 120, 0, 240); gr.addColorStop(0, '#f0d27a'); gr.addColorStop(0.5, '#b8862e'); gr.addColorStop(1, '#6e4c16');
  x.fillStyle = gr; x.strokeStyle = '#4a3210'; x.lineWidth = 6;
  x.beginPath(); x.arc(170, 180, 120, 0, Math.PI * 2); x.arc(170, 180, 62, 0, Math.PI * 2, true); x.fill('evenodd'); x.stroke();
  x.beginPath(); x.roundRect(280, 158, 520, 44, 18); x.fill(); x.stroke();
  x.beginPath(); x.moveTo(690, 200); x.lineTo(690, 290); x.lineTo(735, 290); x.lineTo(735, 250); x.lineTo(770, 250); x.lineTo(770, 290); x.lineTo(805, 290); x.lineTo(805, 200); x.closePath(); x.fill(); x.stroke();
  return c; })();

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('crowd', A.bears, 0, 0, 660, -0.02);
put('morgan', A.morgan, 1000, 0, 480, 0.03);
put('lib', PLAN, 2000, 0, 600, -0.02, 'paper');
put('pledge', PLEDGE, 3000, 0, 520, 0.03, 'paper');
const ORDER = ['crowd', 'morgan', 'lib', 'pledge'];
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
// about 120 bankers fill the rooms as dots
const DOTS = (() => { let q = 99; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; return Array.from({ length: 120 }, () => [0.13 + r() * 0.74, 0.3 + r() * 0.5]); })();
function bankers(x, k, red = 0) { const n = Math.floor(120 * eout(clamp(k / 1.6))); for (let i = 0; i < n; i++) { const [u, v] = DOTS[i]; const [sx, sy] = w2s(at('lib', u, v));
  x.fillStyle = red ? '#c8281e' : '#1d2a5a'; x.beginPath(); x.arc(sx, sy, 6.5 * CAM.z, 0, Math.PI * 2); x.fill(); } }
function door(x, k) { if (k <= 0) return; const [sx, sy] = w2s(at('lib', 0.5, 0.83)); x.save(); x.globalAlpha = eout(clamp(k / 0.3)); x.strokeStyle = SIG; x.lineWidth = 7;
  x.beginPath(); x.arc(sx, sy, 46 * CAM.z, 0, Math.PI * 2); x.stroke(); x.beginPath(); x.moveTo(sx - 28 * CAM.z, sy - 28 * CAM.z); x.lineTo(sx + 28 * CAM.z, sy + 28 * CAM.z); x.stroke(); x.restore(); }
// the key: slides in, turns, drops into a pocket outline
function keyShot(x, k) { if (k <= 0) return; const a = eout(clamp(k / 0.4)), turn = ss(seg(k, 0.3, 0.7)), drop = ss(seg(k, 0.85, 1.35));
  x.save(); x.translate(W / 2 + (1 - a) * 300, 470 + drop * 170); x.rotate(-0.25 + turn * 1.57 * 0.5 + drop * 0.6); x.scale(0.62 * (1 - drop * 0.35), 0.62 * (1 - drop * 0.35)); x.globalAlpha = a * (1 - drop * 0.9);
  x.shadowColor = 'rgba(0,0,0,.45)'; x.shadowBlur = 30; x.shadowOffsetY = 14; x.drawImage(KEY, -450, -180); x.restore();
  if (drop > 0) { x.save(); x.globalAlpha = drop; x.strokeStyle = '#fff'; x.lineWidth = 6; x.setLineDash([16, 12]); x.beginPath(); x.roundRect(W / 2 - 150, 560, 300, 200, 30); x.stroke(); x.setLineDash([]);
    x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = '700 30px Mono'; x.fillText("MORGAN'S POCKET", W / 2, 795); x.restore(); } }
// signatures appear one by one on the pledge
// unnamed scribbled signatures (illustration: no real names)
const SCR = Array.from({ length: 6 }, (_, i) => { let s = 17 + i * 31; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; return Array.from({ length: 14 }, (_, j) => [j / 13, (r() - 0.5) * (j % 2 ? 1 : 0.6)]); });
function signs(x, k) { for (let i = 0; i < 6; i++) { const p = seg(k, i * 0.22, i * 0.22 + 0.35); if (p <= 0) continue;
  const [sx, sy] = w2s(at('pledge', 0.5, (SIGS[i] - 14) / PH)); const L = 230 * CAM.z, A2 = 26 * CAM.z, off = (i % 2 ? 50 : -50) * CAM.z;
  x.save(); x.strokeStyle = '#1d2a5a'; x.lineWidth = 3.2; x.lineCap = 'round'; x.beginPath(); const pts = SCR[i], n = Math.max(2, Math.ceil(pts.length * p));
  for (let j = 0; j < n; j++) { const [u, v] = pts[j]; const X = sx + off - L / 2 + u * L, Y = sy + v * A2; j ? x.quadraticCurveTo(X - L / 26, Y - A2 * 0.8 * (j % 2 ? 1 : -1), X, Y) : x.moveTo(X, Y); }
  x.stroke(); x.restore(); } }
const C = (n, u, v, z, r) => ({ ...pt(at(n, u, v)), z, r });
// 0 HOOK: the crowd on Wall Street, 1907
S[0] = { cam: (k, b) => keyed([[0, C('crowd', 0.5, 0.5, 1.5, 0.04)], [1.8, C('crowd', 0.5, 0.5, 1.22, 0)], [b.d, C('crowd', 0.52, 0.52, 1.14, -0.01)]], k),
  draw(x, k, b) { hookText(x, 1, 'HE LOCKED 120 BANKERS', 'IN A ROOM'); stamp(x, '1907', seg(k, 0.9, 1.2), W - 150, 330, -0.12, 70); } };
// 1 everyone turned to one banker
S[1] = { cam: (k, b) => keyed([[0, C('crowd', 0.52, 0.52, 1.14, -0.01)], [0.6, C('morgan', 0.5, 0.4, 1.12, 0.03)], [b.d, C('morgan', 0.5, 0.36, 1.26, 0.03)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.6, 0.9), 'J.P. Morgan', 'BANKER \u00b7 AGE 70'); } };
// 2 the library at night: about 120 bankers
S[2] = { cam: (k, b) => keyed([[0, C('morgan', 0.5, 0.36, 1.26, 0.03)], [0.6, C('lib', 0.5, 0.52, 1.02, -0.02)], [b.d, C('lib', 0.5, 0.55, 1.1, -0.02)]], k),
  draw(x, k, b) { bankers(x, k - 0.6); reading(x, 130, 'CALLED TO HIS LIBRARY', 'ABOUT 120 BANKERS', 'night of 2 November 1907', seg(k, 1.4, 1.7)); } };
// 3 the door locked, key into his pocket
S[3] = { cam: (k, b) => keyed([[0, C('lib', 0.5, 0.55, 1.1, -0.02)], [b.d, C('lib', 0.5, 0.62, 1.22, -0.02)]], k),
  draw(x, k, b) { bankers(x, 9); door(x, k - 0.2); x.save(); x.fillStyle = `rgba(8,10,14,${0.5 * ss(seg(k, 0.5, 1.0))})`; x.fillRect(0, 0, W, H); x.restore(); stamp(x, 'LOCKED', seg(k, 0.4, 0.7), W / 2, 330, -0.1, 96); keyShot(x, k - 0.7); } };
// 4 nobody leaves until $25 million
S[4] = { cam: (k, b) => keyed([[0, C('lib', 0.5, 0.62, 1.22, -0.02)], [0.6, C('pledge', 0.5, 0.42, 1.08, 0.03)], [b.d, C('pledge', 0.5, 0.4, 1.18, 0.03)]], k),
  draw(x, k, b) { underline(x, 'pledge', 520 / PH + 0.01, 0.18, 0.82, seg(k, 1.4, 2.0)); stamp(x, 'NOBODY LEAVES', seg(k, 0.5, 0.8) * (1 - seg(k, 2.4, 2.6)), W / 2, 260, -0.08, 62); } };
// 5 just after 4 a.m., they signed
S[5] = { cam: (k, b) => keyed([[0, C('pledge', 0.5, 0.4, 1.18, 0.03)], [0.4, C('pledge', 0.5, 0.66, 1.15, 0.03)], [b.d, C('pledge', 0.5, 0.68, 1.22, 0.03)]], k),
  draw(x, k, b) { signs(x, k - 0.4); stamp(x, '4 A.M.', seg(k, 0.1, 0.4), W - 150, 150, 0.1, 72); } };
// 6 payoff: back to Morgan; 1913 Federal Reserve; hold
S[6] = { cam: (k, b) => keyed([[0, C('pledge', 0.5, 0.68, 1.22, 0.03)], [0.6, C('morgan', 0.5, 0.38, 1.16, 0.03)], [b.d, C('morgan', 0.5, 0.34, 1.34, 0.03)]], k),
  draw(x, k, b) { const e = seg(k, 1.3, 1.7); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, '1913: THE FEDERAL RESERVE', W - 120, 52, '$px Head'); x.fillText('1913: THE FEDERAL RESERVE', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'SO NO ONE MAN HAD TO', W - 120, 52, '$px Head'); x.fillText('SO NO ONE MAN HAD TO', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('MORGAN DIED IN MARCH 1913', W / 2, 286); x.restore(); } };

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
