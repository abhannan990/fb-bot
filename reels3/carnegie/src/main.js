// Rich or Broke reel 11: Andrew Carnegie, the $1.20-a-week bobbin boy who gave almost all of his fortune away, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/carnegie (copied in by tools/sync.sh).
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
// his pay: a drawn mill pay slip (illustration)
const MILL = paper(900, 900, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 48px Serif'; x.fillText('ANCHOR COTTON MILLS', w / 2, 110); x.font = '600 24px Mono'; x.fillText('ALLEGHENY, PENNSYLVANIA \u00b7 1848', w / 2, 152);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 184, w - 160, 3); x.fillStyle = '#2a2219'; x.textAlign = 'left'; x.font = '600 38px Serif';
  [['Job', 'Bobbin boy'], ['Hours', '12 a day'], ['Days', '6 a week'], ['Pay', '$1.20 a week']].forEach(([a, v], i) => {
    x.textAlign = 'left'; x.font = '700 32px Mono'; x.fillText(a.toUpperCase(), 90, 300 + i * 120); x.textAlign = 'right'; x.font = '600 40px Serif'; x.fillText(v, w - 90, 300 + i * 120); });
  ILL(x, w, h);
}, '#ece2c8');
// the books he could not buy: a drawn notice of Colonel Anderson's library (illustration)
const BOOKS = paper(900, 900, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 46px Serif'; x.fillText('NOTICE', w / 2, 110); x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 140, w - 160, 3);
  x.fillStyle = '#2a2219'; x.font = '600 40px Serif'; ['Colonel Anderson\u2019s', 'library of 400 books', 'is open to', 'WORKING BOYS', 'every Saturday.'].forEach((l, i) => x.fillText(l, w / 2, 250 + i * 92));
  x.font = '600 26px Mono'; x.fillText('ALLEGHENY \u00b7 1850s', w / 2, 760); ILL(x, w, h);
}, '#efe6cf');
// the 1901 sale (drawn agreement)
const SALE = paper(900, 980, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 48px Serif'; x.fillText('BILL OF SALE', w / 2, 116); x.font = '600 24px Mono'; x.fillText('NEW YORK \u00b7 1901', w / 2, 158);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 190, w - 160, 3); x.fillStyle = '#2a2219'; x.font = '600 38px Serif';
  ['CARNEGIE STEEL', 'sold to', 'J. P. MORGAN', 'for'].forEach((l, i) => x.fillText(l, w / 2, 290 + i * 84)); x.font = '700 54px Mono'; x.fillText('$303,450,000', w / 2, 680);
  x.strokeStyle = '#2a2219'; x.lineWidth = 2; x.beginPath(); x.moveTo(140, 820); x.bezierCurveTo(220, 770, 300, 860, 380, 800); x.stroke(); x.beginPath(); x.moveTo(520, 820); x.bezierCurveTo(600, 780, 680, 850, 760, 805); x.stroke();
  ILL(x, w, h);
}, '#ece2c8');
// his own words (drawn page, real quote, The Gospel of Wealth 1889)
const GOSPEL = paper(900, 900, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 46px Serif'; x.fillText('THE GOSPEL OF WEALTH', w / 2, 110); x.font = '600 24px Mono'; x.fillText('ANDREW CARNEGIE \u00b7 1889', w / 2, 152);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 184, w - 160, 3); x.fillStyle = 'rgba(30,26,20,.3)'; for (let r = 0; r < 4; r++) x.fillRect(110, 240 + r * 34, 680 - (r % 3) * 60, 10);
  x.fillStyle = '#2a2219'; x.font = 'italic 600 48px Serif'; ['\u201cThe man who', 'dies thus rich', 'dies disgraced.\u201d'].forEach((l, i) => x.fillText(l, w / 2, 470 + i * 78));
  x.fillStyle = 'rgba(30,26,20,.3)'; for (let r = 0; r < 3; r++) x.fillRect(110, 720 + r * 34, 680 - (r % 2) * 90, 10); ILL(x, w, h);
}, '#e9e2cf');
// a cotton-mill bobbin (illustration): what the boy changed all day
const BOBBIN = paper(700, 860, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 44px Serif'; x.fillText('THE BOBBIN', w / 2, 100); x.font = '600 24px Mono'; x.fillText('COTTON MILL \u00b7 1848', w / 2, 144);
  const cx = w / 2; x.fillStyle = '#b08a5a'; x.strokeStyle = '#2a2219'; x.lineWidth = 4;
  x.beginPath(); x.ellipse(cx, 230, 150, 34, 0, 0, 7); x.fill(); x.stroke(); x.beginPath(); x.ellipse(cx, 690, 150, 34, 0, 0, 7); x.fill(); x.stroke();
  x.fillStyle = '#efe9dc'; x.fillRect(cx - 110, 240, 220, 440); x.strokeRect(cx - 110, 240, 220, 440);
  x.strokeStyle = 'rgba(60,50,40,.55)'; x.lineWidth = 2; for (let y = 252; y < 676; y += 9) { x.beginPath(); x.moveTo(cx - 108, y); x.lineTo(cx + 108, y + 5); x.stroke(); }
  x.strokeStyle = '#2a2219'; x.lineWidth = 3; x.beginPath(); x.moveTo(cx + 110, 300); x.bezierCurveTo(cx + 200, 320, cx + 230, 420, cx + 300, 400); x.stroke();
  x.fillStyle = '#2a2219'; x.font = '600 28px Serif'; x.fillText('12 hours a day', w / 2, 790); ILL(x, w, h);
}, '#ece2c8');
// where the money went (drawn ledger, real gifts)
const GIFTS = paper(900, 980, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 48px Serif'; x.fillText('WHERE IT WENT', w / 2, 116); x.font = '600 24px Mono'; x.fillText('ANDREW CARNEGIE \u00b7 1835-1919', w / 2, 158);
  x.fillStyle = 'rgba(40,36,30,.4)'; x.fillRect(80, 190, w - 160, 3); x.fillStyle = '#2a2219';
  [['Free libraries', '~3,000'], ['Carnegie Hall', '1891'], ['A science school', '1900'], ['Teachers\u2019 pensions', '1905'], ['A fund for peace', '1910']].forEach(([a, v], i) => {
    x.textAlign = 'left'; x.font = '600 38px Serif'; x.fillText('\u2014  ' + a, 80, 290 + i * 120); x.textAlign = 'right'; x.font = '700 34px Mono'; x.fillText(v, w - 80, 290 + i * 120); });
  ILL(x, w, h);
}, '#efe6cf');
// a Carnegie library front (illustration): "FREE TO THE PEOPLE"
const LIBD = paper(1000, 760, (x, w, h) => {
  x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 46px Serif'; x.fillText('PUBLIC LIBRARY', w / 2, 96); x.font = '600 24px Mono'; x.fillText('GIFT OF ANDREW CARNEGIE', w / 2, 136);
  x.strokeStyle = '#2a2219'; x.lineWidth = 4; x.fillStyle = '#e4d8bc';
  x.beginPath(); x.moveTo(250, 300); x.lineTo(500, 190); x.lineTo(750, 300); x.closePath(); x.fill(); x.stroke();
  x.fillRect(250, 300, 500, 40); x.strokeRect(250, 300, 500, 40); x.fillStyle = '#2a2219'; x.font = '700 30px Serif'; x.fillText('FREE TO THE PEOPLE', w / 2, 330);
  x.fillStyle = '#e4d8bc'; for (let c = 0; c < 4; c++) { x.fillRect(285 + c * 130, 340, 44, 260); x.strokeRect(285 + c * 130, 340, 44, 260); }
  x.fillRect(120, 380, 130, 220); x.strokeRect(120, 380, 130, 220); x.fillRect(750, 380, 130, 220); x.strokeRect(750, 380, 130, 220);
  x.lineWidth = 2; for (const X of [150, 780]) for (let r = 0; r < 2; r++) x.strokeRect(X, 410 + r * 90, 70, 60);
  x.fillStyle = '#5a4a36'; x.fillRect(470, 470, 60, 130); x.fillStyle = '#d6c9aa'; for (let st = 0; st < 4; st++) { x.fillRect(220 - st * 20, 600 + st * 16, 560 + st * 40, 16); x.strokeRect(220 - st * 20, 600 + st * 16, 560 + st * 40, 16); }
  ILL(x, w, h);
}, '#ece2c8');
const BOYP = BOBBIN;


// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('mill', MILL, 0, 0, 520, -0.02, 'paper');
if (A.boy) put('boy', A.boy, 1000, 0, 460, 0.03); else put('boy', BOYP, 1000, 0, 460, 0.03, 'paper');
put('books', BOOKS, 2000, 0, 520, -0.02, 'paper');
put('sale', SALE, 3000, 0, 500, 0.02, 'paper');
if (A.old) put('old', A.old, 4000, 0, 480, -0.02); else put('old', GIFTS, 4000, 0, 490, -0.02, 'paper');
if (A.lib) put('lib', A.lib, 5000, 0, 640, 0.02); else put('lib', LIBD, 5000, 0, 600, 0.02, 'paper');
put('gospel', GOSPEL, 6000, 0, 520, -0.02, 'paper');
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
const MR = i => (300 + i * 120 + 12) / 900;
function tally(x, Y, label, v, k) { if (k <= 0) return; const a = eout(k * 3); x.save(); x.globalAlpha = a; x.textAlign = 'center';
  const val = Math.round(v).toLocaleString('en-US'); x.font = '700 30px Mono'; const w = 600, X = (W - w) / 2, y = Y + (1 - a) * 30;
  plate(x, X, y, w, 180); x.fillStyle = SIG; x.fillRect(X, y, 8, 180); x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText(label, W / 2, y + 46);
  x.fillStyle = '#fff'; x.font = '700 96px Mono'; x.fillText(val, W / 2, y + 140); x.restore(); }
const LIB = O.lib ? 'lib' : 'old';
// 0 HOOK: the mill pay slip, $1.20 a week
S[0] = { cam: (k, b) => keyed([[0, C('mill', 0.5, 0.38, 1.12, 0.02)], [1.8, C('mill', 0.5, 0.4, 1.15, 0)], [b.d, C('mill', 0.5, 0.42, 1.08, -0.01)]], k),
  draw(x, k, b) { hookText(x, 1, 'HE MADE $1.20 A WEEK', 'THEN GAVE IT ALL AWAY'); const tp = WT('dollar', b, 0.7); underline(x, 'mill', MR(3), 0.08, 0.92, seg(k, tp - 0.2, tp + 0.4)); stamp(x, '$1.20 A WEEK', seg(k, tp, tp + 0.3), W / 2, 680, -0.08, 54); } };
// 1 Andrew Carnegie had no money for books
S[1] = { cam: (k, b) => keyed([[0, C('mill', 0.5, 0.42, 1.08, -0.01)], [0.45, C('boy', 0.5, 0.42, 1.1, 0.03)], [b.d, C('boy', 0.5, 0.38, 1.2, 0.03)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.4, 0.7) * (1 - seg(k, 2.2, 2.4)), 'Andrew Carnegie', 'BOBBIN BOY \u00b7 AGE 12'); const tm = WT('money', b, 0.6); stamp(x, 'NO BOOKS', seg(k, tm, tm + 0.3), W / 2, 660, -0.07, 60); } };
// 2 a rich man let working boys borrow his books every Saturday
S[2] = { cam: (k, b) => keyed([[0, C('boy', 0.5, 0.38, 1.2, 0.03)], [0.45, C('books', 0.5, 0.42, 1.02, -0.02)], [b.d, C('books', 0.5, 0.46, 1.1, -0.02)]], k),
  draw(x, k, b) { const tw = WT('working', b, 0.5), ts = WT('saturday', b, 0.85); underline(x, 'books', (250 + 3 * 92 + 12) / 900, 0.25, 0.75, seg(k, tw, tw + 0.5)); underline(x, 'books', (250 + 4 * 92 + 12) / 900, 0.27, 0.73, seg(k, ts - 0.2, ts + 0.3)); } };
// 3 fifty years later: sold his steel company for $300 million
S[3] = { cam: (k, b) => keyed([[0, C('books', 0.5, 0.46, 1.1, -0.02)], [0.45, C('sale', 0.5, 0.42, 1.0, 0.02)], [b.d, C('sale', 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { const tf = WT('three', b, 0.65); underline(x, 'sale', (680 + 12) / 980, 0.2, 0.8, seg(k, tf + 0.6, tf + 1.1)); counter(x, 110, 'SOLD FOR', lerp(0, 300000000, ss(seg(k, tf - 0.3, tf + 0.9))), seg(k, tf - 0.5, tf - 0.2)); } };
// 4 then he gave almost all of it away
S[4] = { cam: (k, b) => keyed([[0, C('sale', 0.5, 0.46, 1.08, 0.02)], [0.45, C('old', 0.5, 0.42, 1.1, -0.02)], [b.d, C('old', 0.5, 0.38, 1.22, -0.02)]], k),
  draw(x, k, b) { const tg = WT('gave', b, 0.4); counter(x, 110, 'GIVEN AWAY', lerp(0, 350000000, ss(seg(k, tg - 0.1, tg + 1.0))), seg(k, tg - 0.3, tg)); stamp(x, 'ALMOST ALL OF IT', seg(k, tg + 0.5, tg + 0.8), W / 2, 640, -0.07, 50); } };
// 5 about 3,000 free libraries, for poor boys like him
S[5] = { cam: (k, b) => keyed([[0, C('old', 0.5, 0.38, 1.22, -0.02)], [0.45, C(LIB, 0.5, 0.42, 1.0, 0.02)], [b.d, C(LIB, 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { const tt = WT('thousand', b, 0.4), tp = WT('poor', b, 0.8); tally(x, 110, 'FREE LIBRARIES', lerp(0, 3000, ss(seg(k, tt - 0.4, tt + 0.7))), seg(k, tt - 0.6, tt - 0.3));
    if (A.lib) pinLabel(x, at('lib', 0.5, 0.55), 'A CARNEGIE LIBRARY', seg(k, 0.7, 1.6), 1, 90); else underline(x, 'lib', 346 / 760, 0.32, 0.68, seg(k, 0.8, 1.4)); stamp(x, 'FOR POOR BOYS', seg(k, tp - 0.3, tp), W / 2, 640, -0.06, 50); } };
// 6 payoff: his own words; then glide back to the pay slip (callback) and hold
S[6] = { cam: (k, b) => keyed([[0, C(LIB, 0.5, 0.46, 1.08, 0.02)], [0.45, C('gospel', 0.5, 0.44, 1.0, -0.02)], [1.9, C('gospel', 0.5, 0.5, 1.12, -0.02)], [2.8, C('mill', 0.5, 0.34, 1.0, -0.01)], [b.d, C('mill', 0.5, 0.32, 1.06, -0.01)]], k),
  draw(x, k, b) { const td = WT('disgraced', b, 0.8); underline(x, 'gospel', (470 + 2 * 78 + 14) / 900, 0.22, 0.78, seg(k, td - 0.3, td + 0.3));
    const e = seg(k, 2.6, 3.0); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, '$1.20 A WEEK', W - 120, 52, '$px Head'); x.fillText('$1.20 A WEEK', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'GAVE AWAY $350 MILLION', W - 120, 52, '$px Head'); x.fillText('GAVE AWAY $350 MILLION', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('ANDREW CARNEGIE \u00b7 1835-1919', W / 2, 286); x.restore(); } };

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
