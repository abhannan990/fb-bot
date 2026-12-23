// Rich or Broke reel 14: Walt Disney, bankrupt at 21, who lost his hit cartoon and drew a mouse on the train home, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/disney (copied in by tools/sync.sh).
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
  Promise.all(['boy', 'old', 'lib'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ boy: a[0], old: a[1], lib: a[2] })),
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
const HEAD = (x, w, t, sub) => { x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 46px Serif'; x.fillText(t, w / 2, 110); x.font = '600 24px Mono'; x.fillText(sub, w / 2, 152); x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 184, w - 160, 3); x.fillStyle = '#2a2219'; };
const ROWS = (x, w, rows, y0 = 290, dy = 110) => rows.forEach(([a, v], i) => { x.textAlign = 'left'; x.font = '700 30px Mono'; x.fillText(a, 80, y0 + i * dy); x.textAlign = 'right'; x.font = '600 38px Serif'; x.fillText(v, w - 80, y0 + i * dy); });
// bankruptcy notice of the first studio
const BANK = paper(900, 940, (x, w, h) => { HEAD(x, w, 'LAUGH-O-GRAM FILMS', 'KANSAS CITY \u00b7 1923');
  ROWS(x, w, [['CARTOONS', 'made'], ['MONEY', 'gone'], ['PRESIDENT', 'Walter E. Disney'], ['AGE', '21']], 300, 120, 940); ILL(x, w, h); }, '#ece2c8');
// train ticket west
const TICK = paper(900, 700, (x, w, h) => { HEAD(x, w, 'RAILWAY TICKET', 'ONE WAY \u00b7 1923');
  x.textAlign = 'center'; x.font = '700 48px Serif'; x.fillText('KANSAS CITY', w / 2, 300); x.font = '600 40px Serif'; x.fillText('\u2193', w / 2, 360); x.font = '700 48px Serif'; x.fillText('LOS ANGELES', w / 2, 430);
  x.font = '600 30px Mono'; x.fillText('cash in pocket:  $40', w / 2, 540); x.setLineDash([10, 10]); x.strokeStyle = '#2a2219'; x.lineWidth = 3; x.strokeRect(60, 230, w - 120, 360); x.setLineDash([]); ILL(x, w, h); }, '#efe6cf');
// a film can label (no character art)
const CAN = paper(900, 900, (x, w, h) => { HEAD(x, w, 'FILM CAN LABEL', 'SILENT CARTOON \u00b7 1927');
  x.strokeStyle = '#2a2219'; x.lineWidth = 6; x.beginPath(); x.arc(w / 2, 520, 250, 0, 7); x.stroke(); x.lineWidth = 3; x.beginPath(); x.arc(w / 2, 520, 220, 0, 7); x.stroke();
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; x.beginPath(); x.arc(w / 2 + 140 * Math.cos(a), 520 + 140 * Math.sin(a), 42, 0, 7); x.stroke(); }
  x.fillStyle = '#ece2c8'; x.fillRect(150, 470, w - 300, 100); x.fillStyle = '#2a2219'; x.strokeRect(150, 470, w - 300, 100); x.textAlign = 'center'; x.font = '700 34px Serif'; x.fillText('OSWALD THE', w / 2, 512); x.fillText('LUCKY RABBIT', w / 2, 552); ILL(x, w, h); }, '#ece2c8');
// the contract
const DEAL = paper(900, 940, (x, w, h) => { HEAD(x, w, 'CARTOON CONTRACT', 'NEW YORK \u00b7 1928');
  ROWS(x, w, [['CHARACTER', 'Oswald'], ['OWNER', 'the producer'], ['ANIMATORS', 'hired away'], ['DISNEY', 'left with nothing']], 300, 120, 940); ILL(x, w, h); }, '#efe6cf');
// who owns it
const OWN = paper(900, 800, (x, w, h) => { HEAD(x, w, 'WHO OWNS OSWALD?', '1928');
  ROWS(x, w, [['THE PRODUCER', 'yes'], ['WALT DISNEY', 'no']], 330, 150, 800); ILL(x, w, h); }, '#ece2c8');
// sketchbook on the train: a plain pencil mouse doodle (generic, not a brand drawing)
const SKETCH = paper(900, 940, (x, w, h) => { HEAD(x, w, 'SKETCHBOOK', 'TRAIN HOME \u00b7 1928');
  x.strokeStyle = '#3a3a3a'; x.lineWidth = 3; x.beginPath(); x.ellipse(w / 2, 560, 150, 110, 0, 0, 7); x.stroke(); x.beginPath(); x.moveTo(w / 2 + 140, 540); x.quadraticCurveTo(w / 2 + 250, 560, w / 2 + 150, 600); x.stroke();
  x.beginPath(); x.ellipse(w / 2 - 70, 430, 55, 70, -0.3, 0, 7); x.stroke(); x.beginPath(); x.arc(w / 2 + 90, 540, 9, 0, 7); x.fill(); x.beginPath(); x.moveTo(w / 2 - 150, 600); x.bezierCurveTo(w / 2 - 260, 680, w / 2 - 200, 760, w / 2 - 300, 780); x.stroke();
  for (let i = 0; i < 5; i++) { x.globalAlpha = 0.25; x.beginPath(); x.ellipse(w / 2 + (i - 2) * 6, 560 + i * 4, 150 + i * 4, 110 - i * 3, 0.05 * i, 0, 7); x.stroke(); } x.globalAlpha = 1;
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = 'italic 600 34px Serif'; x.fillText('a new character: a mouse', w / 2, 850); ILL(x, w, h); }, '#f2ecd8');
// later that year
const PREM = paper(900, 860, (x, w, h) => { HEAD(x, w, 'NOW SHOWING', 'NEW YORK \u00b7 NOVEMBER 1928');
  x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('STEAMBOAT WILLIE', w / 2, 330); x.font = '600 32px Serif'; x.fillText('a cartoon with sound', w / 2, 400); x.font = '700 40px Mono'; x.fillText('starring', w / 2, 520); x.font = '700 54px Serif'; x.fillText('MICKEY MOUSE', w / 2, 600); ILL(x, w, h); }, '#efe6cf');

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('bank', BANK, 0, 0, 520, -0.02, 'paper');
put('tick', TICK, 1000, 0, 500, 0.02, 'paper');
put('can', CAN, 2000, 0, 500, -0.02, 'paper');
put('deal', DEAL, 3000, 0, 520, 0.02, 'paper');
put('own', OWN, 4000, 0, 500, -0.02, 'paper');
put('sketch', SKETCH, 5000, 0, 520, 0.02, 'paper');
put('prem', PREM, 6000, 0, 500, -0.02, 'paper');
const ORDER = Object.keys(O);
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
const RR = (i, y0 = 290, dy = 110, H0 = 900) => (y0 + i * dy + 12) / H0;
// 0 HOOK: the bankrupt studio, AGE 21
S[0] = { cam: (k, b) => keyed([[0, C('bank', 0.5, 0.38, 1.12, 0.02)], [1.8, C('bank', 0.5, 0.42, 1.06, 0)], [b.d, C('bank', 0.5, 0.44, 1.02, -0.01)]], k),
  draw(x, k, b) { hookText(x, 1, 'BANKRUPT AT 21', 'THEN HE DREW A MOUSE'); const tb = WT('bankrupt', b, 0.7); underline(x, 'bank', RR(1, 300, 120, 940), 0.08, 0.92, seg(k, tb - 0.4, tb)); underline(x, 'bank', RR(3, 300, 120, 940), 0.08, 0.92, seg(k, tb, tb + 0.4)); } };
// 1 Hollywood with $40
S[1] = { cam: (k, b) => keyed([[0, C('bank', 0.5, 0.44, 1.02, -0.01)], [0.45, C('tick', 0.5, 0.42, 1.0, 0.02)], [b.d, C('tick', 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.4, 0.7) * (1 - seg(k, 2.4, 2.6)), 'Walt Disney', 'CARTOONIST \u00b7 BORN 1901'); const tf = WT('forty', b, 0.5); underline(x, 'tick', 552 / 700, 0.25, 0.75, seg(k, tf, tf + 0.5)); } };
// 2 a hit: Oswald
S[2] = { cam: (k, b) => keyed([[0, C('tick', 0.5, 0.46, 1.08, 0.02)], [0.45, C('can', 0.5, 0.5, 1.02, -0.02)], [b.d, C('can', 0.5, 0.56, 1.12, -0.02)]], k),
  draw(x, k, b) { const th = WT('hit', b, 0.3); stamp(x, 'A HIT', seg(k, th, th + 0.3), W / 2, 270, -0.07, 60); } };
// 3 1928: the producer took Oswald and the animators
S[3] = { cam: (k, b) => keyed([[0, C('can', 0.5, 0.56, 1.12, -0.02)], [0.45, C('deal', 0.5, 0.42, 1.0, 0.02)], [b.d, C('deal', 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { const tt = WT('took', b, 0.5), ta = WT('animators', b, 0.8); underline(x, 'deal', RR(1, 300, 120, 940), 0.08, 0.92, seg(k, tt, tt + 0.4)); underline(x, 'deal', RR(2, 300, 120, 940), 0.08, 0.92, seg(k, ta - 0.2, ta + 0.2)); stamp(x, 'TAKEN', seg(k, tt, tt + 0.3), W / 2, 270, -0.07, 60); } };
// 4 Disney did not own his own cartoon
S[4] = { cam: (k, b) => keyed([[0, C('deal', 0.5, 0.46, 1.08, 0.02)], [0.45, C('own', 0.5, 0.42, 1.04, -0.02)], [b.d, C('own', 0.5, 0.46, 1.12, -0.02)]], k),
  draw(x, k, b) { const to = WT('own', b, 0.6); underline(x, 'own', RR(1, 330, 150, 800), 0.08, 0.92, seg(k, to - 0.3, to + 0.2)); } };
// 5 on the train home, a new character: a mouse
S[5] = { cam: (k, b) => keyed([[0, C('own', 0.5, 0.46, 1.12, -0.02)], [0.45, C('sketch', 0.5, 0.5, 1.0, 0.02)], [b.d, C('sketch', 0.5, 0.56, 1.1, 0.02)]], k),
  draw(x, k, b) { const tm = WT('mouse', b, 0.85); underline(x, 'sketch', 862 / 940, 0.2, 0.8, seg(k, tm - 0.2, tm + 0.3)); } };
// 6 later that year: Mickey Mouse; glide back to the bankrupt studio and hold
S[6] = { cam: (k, b) => keyed([[0, C('sketch', 0.5, 0.56, 1.1, 0.02)], [0.45, C('prem', 0.5, 0.44, 1.02, -0.02)], [4.1, C('prem', 0.5, 0.48, 1.1, -0.02)], [4.9, C('bank', 0.5, 0.34, 1.0, -0.01)], [b.d, C('bank', 0.5, 0.32, 1.06, -0.01)]], k),
  draw(x, k, b) { const tm = WT('mickey', b, 0.8); underline(x, 'prem', 612 / 860, 0.15, 0.85, seg(k, tm - 0.1, tm + 0.4));
    const e = seg(k, 4.7, 5.1); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, 'BANKRUPT AT 21', W - 120, 46, '$px Head'); x.fillText('BANKRUPT AT 21', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'LOST HIS RABBIT. DREW A MOUSE.', W - 120, 46, '$px Head'); x.fillText('LOST HIS RABBIT. DREW A MOUSE.', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('WALT DISNEY \u00b7 1901-1966', W / 2, 286); x.restore(); } };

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
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.1; g.translate(-(Math.round(t * 571) % 256), -(Math.round(t * 389) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();  // grain in device pixels = real 1080 detail
  // fade from/to nothing only at the very end
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
