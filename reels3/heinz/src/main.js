// Rich or Broke reel 15: Henry J. Heinz, bankrupt and arrested at 31, who kept a Debt of Honor list, paid his share back and made ketchup, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/heinz (copied in by tools/sync.sh).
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
// bankruptcy notice of the first firm
const BANK = paper(900, 940, (x, w, h) => { HEAD(x, w, 'HEINZ & NOBLE', 'PITTSBURGH \u00b7 DECEMBER 1875');
  ROWS(x, w, [['OWED', '$170,000'], ['ASSETS', '$110,000'], ['PARTNER', 'Henry J. Heinz'], ['AGE', '31']], 300, 120); ILL(x, w, h); }, '#ece2c8');
// the mortgage
const MORT = paper(900, 800, (x, w, h) => { HEAD(x, w, 'MORTGAGE', 'PLEDGED FOR THE FIRM \u00b7 1875');
  ROWS(x, w, [['HIS HOUSE', 'pledged'], ['BRICKYARD', 'pledged']], 330, 150); x.textAlign = 'left'; x.font = 'italic 600 30px Serif'; x.fillText("(his father's)", 80, 530); ILL(x, w, h); }, '#efe6cf');
// local paper (generic, no real masthead)
const NEWS = paper(900, 940, (x, w, h) => { x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 50px Serif'; x.fillText('THE EVENING NEWS', w / 2, 100);
  x.font = '600 22px Mono'; x.fillText('PITTSBURGH \u00b7 1875', w / 2, 140); x.fillRect(60, 160, w - 120, 4); x.fillRect(60, 170, w - 120, 1.5);
  x.font = '700 58px Serif'; x.fillText('MERCHANT', w / 2, 270); x.fillText('ARRESTED', w / 2, 336);
  x.font = 'italic 600 30px Serif'; x.fillText('accused of hiding goods', w / 2, 410); x.fillText('from his creditors', w / 2, 450);
  x.fillStyle = 'rgba(42,34,25,.35)'; for (let c = 0; c < 2; c++) for (let i = 0; i < 9; i++) x.fillRect(80 + c * 390, 520 + i * 36, 350 - (i % 3) * 30, 12);
  ILL(x, w, h); }, '#e9e4d6');
// the Debt of Honor list (scribbled names, no real creditors named)
function scrib(x, X, Y, len, seed) { x.beginPath(); x.moveTo(X, Y); let r = seed; for (let i = 0; i < len; i += 9) { r = (r * 9301 + 49297) % 233280; x.lineTo(X + i, Y - 10 + 20 * (r / 233280)); } x.stroke(); }
const LIST = paper(900, 940, (x, w, h) => { HEAD(x, w, 'DEBT OF HONOR', 'HIS OWN LIST \u00b7 1876');
  x.strokeStyle = 'rgba(40,36,30,.35)'; x.lineWidth = 2; for (let i = 0; i < 7; i++) { x.beginPath(); x.moveTo(70, 300 + i * 80); x.lineTo(w - 70, 300 + i * 80); x.stroke(); }
  x.strokeStyle = '#2a2219'; x.lineWidth = 3; for (let i = 0; i < 7; i++) { scrib(x, 90, 280 + i * 80, 300 + (i % 3) * 60, 17 + i * 7); x.font = '600 30px Mono'; x.textAlign = 'right'; x.fillStyle = '#2a2219'; x.fillText('$ owed', w - 90, 290 + i * 80); }
  ILL(x, w, h); }, '#f2ecd8');
// repaid
const PAID = paper(900, 860, (x, w, h) => { HEAD(x, w, 'RECEIPT', 'PAID FROM HIS OWN SALARY');
  ROWS(x, w, [['HIS SHARE', 'paid'], ['INTEREST', 'paid'], ['DONE BY', '1879']], 330, 130); ILL(x, w, h); }, '#efe6cf');
// the new family firm
const FAM = paper(900, 940, (x, w, h) => { HEAD(x, w, 'F. & J. HEINZ', 'PITTSBURGH \u00b7 FEBRUARY 1876');
  ROWS(x, w, [['STARTED BY', 'his brother'], ['AND', 'his cousin'], ['MONEY', '$3,000'], ['MANAGER', 'Henry']], 300, 120); ILL(x, w, h); }, '#ece2c8');
// a plain ketchup bottle (generic, no brand label art)
const KET = paper(900, 940, (x, w, h) => { HEAD(x, w, 'NEW PRODUCT', 'F. & J. HEINZ \u00b7 1876');
  const cx = w / 2; x.strokeStyle = '#2a2219'; x.lineWidth = 6; x.fillStyle = 'rgba(170,40,30,.85)';
  x.beginPath(); x.moveTo(cx - 34, 240); x.lineTo(cx + 34, 240); x.lineTo(cx + 34, 330); x.quadraticCurveTo(cx + 120, 380, cx + 120, 470); x.lineTo(cx + 120, 820); x.quadraticCurveTo(cx + 120, 850, cx + 90, 850);
  x.lineTo(cx - 90, 850); x.quadraticCurveTo(cx - 120, 850, cx - 120, 820); x.lineTo(cx - 120, 470); x.quadraticCurveTo(cx - 120, 380, cx - 34, 330); x.closePath(); x.fill(); x.stroke();
  x.fillStyle = '#2a2219'; x.fillRect(cx - 42, 216, 84, 34);
  x.fillStyle = '#efe6cf'; x.fillRect(cx - 108, 540, 216, 190); x.strokeRect(cx - 108, 540, 216, 190); x.fillStyle = '#2a2219'; x.textAlign = 'center'; x.font = '700 40px Serif'; x.fillText('TOMATO', cx, 620); x.fillText('KETCHUP', cx, 672);
  ILL(x, w, h); }, '#f2ecd8');

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('bank', BANK, 0, 0, 520, -0.02, 'paper');
put('mort', MORT, 1000, 0, 500, 0.02, 'paper');
put('news', NEWS, 2000, 0, 520, -0.02, 'paper');
put('list', LIST, 3000, 0, 520, 0.02, 'paper');
put('paid', PAID, 4000, 0, 500, -0.02, 'paper');
put('fam', FAM, 5000, 0, 520, 0.02, 'paper');
put('ket', KET, 6000, 0, 500, -0.02, 'paper');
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
// 0 HOOK: the bankrupt firm, AGE 31
S[0] = { cam: (k, b) => keyed([[0, C('bank', 0.5, 0.38, 1.12, 0.02)], [1.8, C('bank', 0.5, 0.42, 1.06, 0)], [b.d, C('bank', 0.5, 0.44, 1.02, -0.01)]], k),
  draw(x, k, b) { hookText(x, 1, 'BANKRUPT AT 31', 'THEN CAME KETCHUP'); const tb = WT('bankrupt', b, 0.7); underline(x, 'bank', RR(0, 300, 120, 940), 0.08, 0.92, seg(k, tb - 0.4, tb)); underline(x, 'bank', RR(3, 300, 120, 940), 0.08, 0.92, seg(k, tb + 0.3, tb + 0.7)); } };
// 1 the mortgage on his father's brickyard
S[1] = { cam: (k, b) => keyed([[0, C('bank', 0.5, 0.44, 1.02, -0.01)], [0.45, C('mort', 0.5, 0.42, 1.0, 0.02)], [b.d, C('mort', 0.5, 0.48, 1.08, 0.02)]], k),
  draw(x, k, b) { nameCard(x, seg(k, 0.4, 0.7) * (1 - seg(k, 2.2, 2.4)), 'Henry J. Heinz', 'PICKLE MAKER \u00b7 BORN 1844'); const tf = WT('brickyard', b, 0.8); underline(x, 'mort', RR(1, 330, 150, 800), 0.08, 0.92, seg(k, tf - 0.3, tf + 0.2)); } };
// 2 falsely accused, arrested, in the papers
S[2] = { cam: (k, b) => keyed([[0, C('mort', 0.5, 0.48, 1.08, 0.02)], [0.45, C('news', 0.5, 0.4, 1.0, -0.02)], [b.d, C('news', 0.5, 0.44, 1.08, -0.02)]], k),
  draw(x, k, b) { const ta = WT('arrested', b, 0.5); underline(x, 'news', 350 / 940, 0.2, 0.8, seg(k, ta - 0.2, ta + 0.3)); stamp(x, 'FALSE CHARGE', seg(k, WT('falsely', b, 0.3), WT('falsely', b, 0.3) + 0.3), W / 2, 270, -0.06, 46); } };
// 3 the Debt of Honor list
S[3] = { cam: (k, b) => keyed([[0, C('news', 0.5, 0.44, 1.08, -0.02)], [0.45, C('list', 0.5, 0.4, 1.0, 0.02)], [b.d, C('list', 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { const tw = WT('wrote', b, 0.3), th = WT('honor', b, 0.85); for (let i = 0; i < 4; i++) underline(x, 'list', (300 + i * 80) / 940, 0.1, 0.6, seg(k, tw + i * 0.25, tw + i * 0.25 + 0.3)); underline(x, 'list', 170 / 940, 0.2, 0.8, seg(k, th - 0.3, th + 0.1)); } };
// 4 paid back his share, with interest
S[4] = { cam: (k, b) => keyed([[0, C('list', 0.5, 0.46, 1.08, 0.02)], [0.45, C('paid', 0.5, 0.42, 1.02, -0.02)], [b.d, C('paid', 0.5, 0.46, 1.1, -0.02)]], k),
  draw(x, k, b) { const tp = WT('paid', b, 0.5), ti = WT('interest', b, 0.85); underline(x, 'paid', RR(0, 330, 130, 860), 0.08, 0.92, seg(k, tp - 0.1, tp + 0.3)); underline(x, 'paid', RR(1, 330, 130, 860), 0.08, 0.92, seg(k, ti - 0.3, ti + 0.1)); stamp(x, 'PAID', seg(k, tp, tp + 0.3), W / 2, 270, -0.08, 60); } };
// 5 the new family company
S[5] = { cam: (k, b) => keyed([[0, C('paid', 0.5, 0.46, 1.1, -0.02)], [0.45, C('fam', 0.5, 0.42, 1.0, 0.02)], [b.d, C('fam', 0.5, 0.46, 1.08, 0.02)]], k),
  draw(x, k, b) { const tf = WT('family', b, 0.4), tn = WT('product', b, 0.85); underline(x, 'fam', RR(3, 300, 120, 940), 0.08, 0.92, seg(k, tn - 0.4, tn)); } };
// 6 tomato ketchup; glide back to the bankrupt firm and hold
S[6] = { cam: (k, b) => keyed([[0, C('fam', 0.5, 0.46, 1.08, 0.02)], [0.45, C('ket', 0.5, 0.5, 1.0, -0.02)], [3.0, C('ket', 0.5, 0.56, 1.1, -0.02)], [3.8, C('bank', 0.5, 0.34, 1.0, -0.01)], [b.d, C('bank', 0.5, 0.32, 1.06, -0.01)]], k),
  draw(x, k, b) { const tk = WT('ketchup', b, 0.2); underline(x, 'ket', 708 / 940, 0.35, 0.65, seg(k, tk - 0.1, tk + 0.4));
    const e = seg(k, 3.6, 4.0); if (e <= 0) return;
    x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 110, W - 80, 200); x.fillStyle = SIG; x.fillRect(40, 306, W - 80, 4);
    x.fillStyle = '#fff'; textFit(x, 'BANKRUPT AT 31', W - 120, 46, '$px Head'); x.fillText('BANKRUPT AT 31', W / 2, 180);
    x.fillStyle = SIG; textFit(x, 'PAID HIS SHARE. MADE KETCHUP.', W - 120, 46, '$px Head'); x.fillText('PAID HIS SHARE. MADE KETCHUP.', W / 2, 244);
    x.fillStyle = 'rgba(255,255,255,.7)'; x.font = '600 24px Mono'; x.fillText('HENRY J. HEINZ \u00b7 1844-1919', W / 2, 286); x.restore(); } };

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
