// Rich or Broke reel 4: Rockefeller handed out dimes, archive light-table look (2D canvas, 720x1280 logical, DPR from render.mjs).
// Real public-domain photos lie on a backlit table; a loupe lands on each one; readings and labels pin to them.
// renderAt(t) draws one frame; shots.json + timeline.json come from witness/dimes (copied in by tools/sync.sh).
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
  Promise.all(['old', 'king', 'desk', 'oil', 'fef'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ old: a[0], king: a[1], desk: a[2], oil: a[3], fef: a[4] })),
]);
await document.fonts.load('600 20px Mono'); await document.fonts.load('700 20px Mono'); await document.fonts.load('700 20px Sans');
await document.fonts.load('900 20px Sans'); await document.fonts.load('600 20px Serif'); await document.fonts.load('20px Head');
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur }));
const DUR = B[B.length - 1].e;
window.DURATION = DUR;

// ---------- the table: one row, 1000 apart ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') { O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind }; }
put('old', A.old, 0, 0, 520, -0.03);
put('king', A.king, 1000, 0, 470, 0.03);
put('desk', A.desk, 2000, 0, 560, -0.02);
put('fef', A.fef, 3000, 0, 600, 0.025);
put('oil', A.oil, 4000, 0, 660, -0.02);
const ORDER = ['old', 'king', 'desk', 'fef', 'oil'];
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
// a coin in screen space: spin = angle (radians), face shows the value (an illustration, not a real coin design)
function coin(x, X, Y, r, spin, label, metal = 'silver', a = 1) {
  if (a <= 0) return; const sx = Math.cos(spin), w = Math.max(0.06, Math.abs(sx));
  x.save(); x.globalAlpha = a; x.translate(X, Y);
  x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 18; x.shadowOffsetY = 8;
  x.scale(w, 1); const gr = x.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r);
  const c0 = metal === 'silver' ? ['#ffffff', '#c9ccd1', '#8d929a'] : ['#f4f0e6', '#b9b4a6', '#7d786c'];
  gr.addColorStop(0, c0[0]); gr.addColorStop(0.6, c0[1]); gr.addColorStop(1, c0[2]);
  x.beginPath(); x.arc(0, 0, r, 0, 7); x.fillStyle = gr; x.fill(); x.shadowColor = 'transparent';
  x.lineWidth = r * 0.08; x.strokeStyle = 'rgba(80,84,90,.7)'; x.setLineDash([3, 3]); x.beginPath(); x.arc(0, 0, r * 0.94, 0, 7); x.stroke(); x.setLineDash([]);
  x.beginPath(); x.arc(0, 0, r * 0.8, 0, 7); x.lineWidth = 2; x.strokeStyle = 'rgba(60,64,70,.5)'; x.stroke();
  if (w > 0.35) { x.fillStyle = 'rgba(40,44,50,.85)'; x.textAlign = 'center'; x.font = `${Math.round(r * 0.42)}px Head`; x.fillText(label[0], 0, r * 0.05); x.font = `700 ${Math.round(r * 0.2)}px Mono`; x.fillText(label[1], 0, r * 0.42); }
  x.restore();
}
const DIME = ['ONE', 'DIME'], NICKEL = ['FIVE', 'CENTS'];
// 0 HOOK: the old man in his straw hat; a dime flips up into frame
S[0] = { cam: (k, b) => keyed([[0, { ...pt(at('old', 0.48, 0.4)), z: 1.5, r: 0.04 }], [1.8, { ...pt(at('old', 0.5, 0.45)), z: 1.24, r: 0 }], [b.d, { ...pt(at('old', 0.5, 0.47)), z: 1.18, r: -0.01 }]], k),
  draw(x, k, b) {
    const f = eout(seg(k, 0.15, 1.1)); coin(x, W - 170, lerp(1000, 640, f) - Math.sin(Math.PI * f) * 120, 80, (1 - f) * 14, DIME, 'silver', clamp(k * 6));
    hookText(x, 1, 'THE RICHEST MAN IN AMERICA', 'GAVE OUT DIMES');
  } };
// 1 OIL: the 1901 cartoon of the oil king, name card
S[1] = { cam: (k, b) => keyed([[0, { ...pt(at('old', 0.5, 0.47)), z: 1.18, r: -0.01 }], [0.55, { ...pt(at('king', 0.5, 0.55)), z: 1.05, r: 0.03 }], [b.d, { ...pt(at('king', 0.5, 0.62)), z: 1.14, r: 0.03 }]], k),
  draw(x, k, b) {
    nameCard(x, seg(k, 0.5, 0.85), 'John D. Rockefeller', 'OIL \u00b7 1839 \u2013 1937');
    pinLabel(x, at('king', 0.5, 0.94), 'STANDARD OIL', seg(k, 1.3, 1.9), -1, 120);
  } };
// 2 DIMES TO ADULTS, NICKELS TO CHILDREN
S[2] = { cam: (k, b) => keyed([[0, { ...pt(at('king', 0.5, 0.62)), z: 1.14, r: 0.03 }], [0.6, { ...pt(at('desk', 0.5, 0.3)), z: 0.98, r: -0.02 }], [b.d, { ...pt(at('desk', 0.5, 0.28)), z: 1.04, r: -0.02 }]], k),
  draw(x, k, b) {
    const a = eout(seg(k, 1.6, 1.9)); if (a <= 0) return;
    x.save(); x.globalAlpha = a; plate(x, 60, 110, W - 120, 300); x.restore();
    coin(x, 170, 195, 58, Math.max(0, 1 - seg(k, 1.7, 2.4)) * 12, DIME, 'silver', a);
    x.save(); x.globalAlpha = a; x.fillStyle = '#fff'; x.textAlign = 'left'; x.font = '50px Head'; x.fillText('ADULTS GOT A DIME', 250, 214); x.restore();
    const n = eout(seg(k, 3.1, 3.4)); coin(x, 170, 330, 50, Math.max(0, 1 - seg(k, 3.2, 3.9)) * 12, NICKEL, 'nickel', n);
    x.save(); x.globalAlpha = n; x.fillStyle = SIG; x.textAlign = 'left'; x.font = '50px Head'; x.fillText('CHILDREN A NICKEL', 250, 349); x.restore();
  } };
// 3 FIRESTONE got a dime too
S[3] = { cam: (k, b) => keyed([[0, { ...pt(at('desk', 0.5, 0.28)), z: 1.04, r: -0.02 }], [0.6, { ...pt(at('fef', 0.62, 0.45)), z: 1.05, r: 0.025 }], [b.d, { ...pt(at('fef', 0.75, 0.42)), z: 1.25, r: 0.025 }]], k),
  draw(x, k, b) {
    pinLabel(x, at('fef', 0.86, 0.08), 'HARVEY FIRESTONE', seg(k, 2.6, 3.2), -1, 120, -60);
    reading(x, 130, 'A DIME FOR THE', 'TIRE KING', 'Firestone was a millionaire too', seg(k, 0.8, 1.1) * (1 - seg(k, 2.3, 2.5)));
    const f = eout(seg(k, 3.0, 3.8)); if (k > 2.9) coin(x, lerp(W / 2, W - 200, f), lerp(1050, 660, f) - Math.sin(Math.PI * f) * 100, 62, (1 - f) * 12, DIME, 'silver', 1);
  } };
// 4 $530 MILLION given away: over his refinery
S[4] = { cam: (k, b) => keyed([[0, { ...pt(at('fef', 0.75, 0.42)), z: 1.25, r: 0.025 }], [0.6, { ...pt(at('oil', 0.5, 0.5)), z: 1.0, r: -0.02 }], [b.d, { ...pt(at('oil', 0.52, 0.48)), z: 1.12, r: -0.02 }]], k),
  draw(x, k, b) {
    reading(x, 130, 'HE GAVE AWAY ABOUT', money(530e6 * eout(seg(k, 0.9, 3.6))), 'to universities, medicine and churches', seg(k, 0.8, 1.0));
  } };
// 5 PAYOFF: back to the first photo, a dime spins down and lands
S[5] = { cam: (k, b) => keyed([[0, { ...pt(at('oil', 0.52, 0.48)), z: 1.12, r: -0.02 }], [0.6, { ...pt(at('old', 0.5, 0.45)), z: 1.18, r: 0 }], [b.d, { ...pt(at('old', 0.5, 0.42)), z: 1.32, r: 0 }]], k),
  draw(x, k, b) {
    const f = eout(seg(k, 0.4, 1.6)); coin(x, W / 2 + 190, lerp(-100, 640, f), 86, (1 - f) * 14, DIME, 'silver', 1);
    const e = seg(k, 1.75, 2.15);   // after the last spoken word
    if (e > 0) { x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 40, 790, W - 80, 120); x.fillStyle = SIG; x.fillRect(40, 906, W - 80, 4);
      x.fillStyle = '#fff'; textFit(x, '$530 MILLION GIVEN', W - 120, 50, '$px Head'); x.fillText('$530 MILLION GIVEN', W / 2, 842);
      x.fillStyle = SIG; textFit(x, 'REMEMBERED FOR A DIME', W - 120, 50, '$px Head'); x.fillText('REMEMBERED FOR A DIME', W / 2, 894); x.restore(); }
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
