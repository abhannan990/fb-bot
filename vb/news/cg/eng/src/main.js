// Military long video, archive look (16:9, 1280x720 logical, DPR 1.5 = 1920x1080).
// Real 1945 photos on a backlit archive table, moving maps, a drawn street sketch, animated numbers,
// and one studio 3D cut-away of the machine (pre-rendered frames in s3d/, crew stations in s3d/marks.json).
// renderAt(t) draws one frame (async: it may load the 3D frame for t). Timing comes from src/tl.json (voice).
const W = 1280, H = 720, DPR = window.devicePixelRatio || 1;
const cv = document.getElementById('c'); cv.width = W * DPR; cv.height = H * DPR;
const g = cv.getContext('2d');
const SIG = '#ff5a1f', CYAN = '#5fe3ff';

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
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

// ---------- load ----------
const [TL, NE, MK, A] = await Promise.all([
  json('src/tl.json'), json('assets/ne.json'), json('s3d/marks.json'),
  Promise.all(['dom', 'street', 'city', 'pershing'].map(n => img(`assets/p_${n}.jpg`))).then(a => ({ dom: a[0], street: a[1], city: a[2], pershing: a[3] })),
]);
for (const f of ['600 20px Mono', '700 20px Mono', '700 20px Sans', '900 20px Sans', '600 20px Serif', '20px Head', '20px Type']) await document.fonts.load(f);
const B = TL.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur }));
const DUR = B[B.length - 1].e; window.DURATION = DUR;
const S3D = TL.s3d || { fps: 24, dur: 8 };

// ---------- paper objects (drawn once) ----------
function paper(w, h, draw, base = '#efe7d6') {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = base; x.fillRect(0, 0, w, h);
  const id = x.getImageData(0, 0, w, h), d = id.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - 0.5) * 10; d[i] += n; d[i + 1] += n; d[i + 2] += n * 0.8; }
  x.putImageData(id, 0, 0); draw(x, w, h); return c;
}
// Europe map card (Natural Earth, public domain): Germany shaded, Cologne pinned live
const MAPB = { x0: -5, x1: 21, y0: 44.5, y1: 56.5 };
const MW = 1500, MH = Math.round(MW * (MAPB.y1 - MAPB.y0) / ((MAPB.x1 - MAPB.x0) * Math.cos(50.5 * Math.PI / 180)));
const mxy = (lon, lat) => [(lon - MAPB.x0) / (MAPB.x1 - MAPB.x0) * MW, (MAPB.y1 - lat) / (MAPB.y1 - MAPB.y0) * MH];
const MAP = paper(MW, MH, (x, w, h) => {
  x.fillStyle = '#c4d2d8'; x.fillRect(0, 0, w, h);
  for (const st of NE || []) for (const r of st.rings) {
    x.beginPath(); r.forEach(([lo, la], i) => { const [a, b] = mxy(lo, la); i ? x.lineTo(a, b) : x.moveTo(a, b); }); x.closePath();
    x.fillStyle = st.name === 'Germany' ? '#ddd0b4' : '#efe7d6'; x.fill(); x.strokeStyle = 'rgba(40,40,40,.45)'; x.lineWidth = 1.8; x.stroke();
  }
  x.font = '600 34px Mono'; x.fillStyle = 'rgba(30,30,30,.55)'; x.textAlign = 'center';
  for (const [n, lo, la] of [['GERMANY', 10.6, 51.6], ['FRANCE', 2.6, 47.0], ['BELGIUM', 4.2, 50.35], ['NETH.', 5.6, 52.6], ['BRITAIN', -1.8, 52.6], ['POLAND', 18.8, 52.3], ['DENMARK', 9.3, 56.1]]) { const [a, b] = mxy(lo, la); x.fillText(n, a, b); }
  x.strokeStyle = 'rgba(20,20,20,.6)'; x.lineWidth = 6; x.strokeRect(3, 3, w - 6, h - 6);
});
const COLOGNE = mxy(6.96, 50.94);
// street sketch (illustration, not to scale): cathedral, square, the two tanks, the cameraman's window
const PW = 1500, PH = 1000;
const PLAN = paper(PW, PH, (x, w, h) => {
  x.fillStyle = '#e9e0cc'; x.fillRect(0, 0, w, h);
  // city blocks (hatched ruins)
  const blocks = [[40, 40, 230, 440], [380, 40, 380, 420], [40, 620, 230, 340], [380, 640, 330, 320], [860, 640, 600, 320]];
  for (const [bx, by, bw, bh] of blocks) {
    x.fillStyle = '#cfc4ad'; x.fillRect(bx, by, bw, bh); x.save(); x.beginPath(); x.rect(bx, by, bw, bh); x.clip();
    x.strokeStyle = 'rgba(60,50,40,.22)'; x.lineWidth = 2; for (let i = -bh; i < bw; i += 18) { x.beginPath(); x.moveTo(bx + i, by + bh); x.lineTo(bx + i + bh, by); x.stroke(); } x.restore();
    x.strokeStyle = 'rgba(40,34,28,.7)'; x.lineWidth = 3; x.strokeRect(bx, by, bw, bh);
  }
  // cathedral footprint: nave + transept + choir apse + two west towers
  x.save(); x.fillStyle = '#b9ab90'; x.strokeStyle = '#2a241d'; x.lineWidth = 4;
  x.beginPath(); x.rect(980, 180, 380, 170); x.rect(1120, 110, 110, 310); x.rect(880, 160, 120, 90); x.rect(880, 280, 120, 90); x.fill(); x.stroke();
  x.beginPath(); x.arc(1360, 265, 85, -Math.PI / 2, Math.PI / 2); x.fill(); x.stroke();
  x.fillStyle = '#2a241d'; x.font = '700 40px Mono'; x.textAlign = 'center'; x.fillText('CATHEDRAL', 1160, 280); x.restore();
  x.font = '600 26px Mono'; x.fillStyle = 'rgba(40,34,28,.55)'; x.textAlign = 'left'; x.fillText('SKETCH, NOT TO SCALE', 60, h - 24);
  x.strokeStyle = 'rgba(20,20,20,.6)'; x.lineWidth = 6; x.strokeRect(3, 3, w - 6, h - 6);
});
// key points on the sketch (plan pixels)
const PL = { panther: [820, 545], corner: [325, 545], enter: [325, 990], stop: [470, 545], cam: [560, 455] };
// crew roster card (illustration in the style of a 1945 typed list, names from the US Army / Bronze Star records)
const RW = 1100, RH = 1240;
const ROSTER = paper(RW, RH, (x, w, h) => {
  x.fillStyle = '#26221d'; x.textAlign = 'left';
  x.font = '44px Type'; x.fillText('3rd ARMORED DIVISION', 80, 130);
  x.font = '34px Type'; x.fillStyle = 'rgba(38,34,29,.75)'; x.fillText('32nd Armored Regt.  \u00b7  E Company', 80, 185);
  x.fillStyle = 'rgba(38,34,29,.35)'; x.fillRect(80, 215, w - 160, 4);
  x.fillStyle = '#26221d'; x.font = '78px Type'; x.fillText('M26 \u201cEAGLE 7\u201d', 80, 330);
  const rows = [['COMMANDER', 'Bob Earley'], ['GUNNER', 'Clarence Smoyer'], ['LOADER', 'John DeRiggi'], ['DRIVER', 'William McVey'], ['BOW GUNNER', 'Homer Davis']];
  rows.forEach(([a, b], i) => { const y = 470 + i * 140; x.font = '32px Type'; x.fillStyle = 'rgba(38,34,29,.6)'; x.fillText(a, 80, y);
    x.font = '54px Type'; x.fillStyle = '#1d1a17'; x.fillText(b, 430, y + 4); x.fillStyle = 'rgba(38,34,29,.22)'; x.fillRect(430, y + 24, w - 510, 2); });
  x.font = '26px Type'; x.fillStyle = 'rgba(38,34,29,.45)'; x.fillText('ILLUSTRATION', 80, h - 50);
});
const ROW_GUNNER = (470 + 140 + 4) / RH;

// ---------- the table ----------
const O = {};
function put(name, im, x, y, w, rot = 0, kind = 'photo') {
  if (!im) im = paper(600, 760, (c, w2, h2) => { c.fillStyle = '#999'; c.font = '600 40px Mono'; c.fillText('[ ' + name + ' ]', 60, h2 / 2); });
  O[name] = { im, x, y, w, h: w * im.height / im.width, rot, kind };
}
put('dom', A.dom, 0, 0, 470, -0.025);
put('map', MAP, 1150, 0, 860, 0.015, 'paper');
put('city', A.city, 2300, 0, 820, 0.02);
put('pershing', A.pershing, 3450, 0, 820, -0.02);
put('roster', ROSTER, 4550, 0, 470, 0.02, 'paper');
put('street', A.street, 5600, 0, 700, -0.02);
put('plan', PLAN, 6800, 0, 900, 0.0, 'paper');
const ORDER = ['dom', 'map', 'city', 'pershing', 'roster', 'street', 'plan'];
function at(name, u, v) { const o = O[name], c = Math.cos(o.rot), s = Math.sin(o.rot); const dx = (u - 0.5) * o.w, dy = (v - 0.5) * o.h; return [o.x + dx * c - dy * s, o.y + dx * s + dy * c]; }
const mapAt = p => at('map', p[0] / MW, p[1] / MH);
const planAt = p => at('plan', p[0] / PW, p[1] / PH);
const pt = p => ({ x: p[0], y: p[1] });

// ---------- static layers ----------
const GRAIN = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); const id = x.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();
const DIFF = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 128; const x = c.getContext('2d'); const id = x.createImageData(128, 128);
  for (let i = 0; i < id.data.length; i += 4) { const v = 228 + Math.random() * 12; id.data[i] = v; id.data[i + 1] = v - 2; id.data[i + 2] = v - 6; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();

// ---------- camera ----------
const FX = W / 2, FY = 330;
let CAM = { x: 0, y: 0, z: 1, r: 0 };
function w2s([x, y], cam = CAM, fx = FX, fy = FY) {
  const dx = (x - cam.x) * cam.z, dy = (y - cam.y) * cam.z, c = Math.cos(cam.r), s = Math.sin(cam.r);
  return [fx + dx * c - dy * s, fy + dx * s + dy * c];
}
function applyCam(x, cam, fx = FX, fy = FY) { x.translate(fx, fy); x.rotate(cam.r); x.scale(cam.z, cam.z); x.translate(-cam.x, -cam.y); }
function drawWorld(x, cam, fx, fy) {
  x.save(); applyCam(x, cam, fx, fy);
  x.fillStyle = x.createPattern(DIFF, 'repeat'); x.fillRect(-6000, -6000, 20000, 12000);
  for (const n of ORDER) {
    const o = O[n]; x.save(); x.translate(o.x, o.y); x.rotate(o.rot);
    x.shadowColor = 'rgba(0,0,0,.3)'; x.shadowBlur = 26; x.shadowOffsetY = 8;
    const bw = o.kind === 'photo' ? 14 : 0;
    x.fillStyle = o.kind === 'photo' ? '#f6f3ec' : '#efe7d6'; x.fillRect(-o.w / 2 - bw, -o.h / 2 - bw, o.w + 2 * bw, o.h + 2 * bw);
    x.shadowColor = 'transparent'; x.drawImage(o.im, -o.w / 2, -o.h / 2, o.w, o.h); x.restore();
  }
  x.restore();
}

// ---------- overlay pieces ----------
function plate(x, X, Y, w, h, a = 1) { x.save(); x.globalAlpha *= a; x.fillStyle = 'rgba(14,15,17,.84)'; x.beginPath(); x.roundRect(X, Y, w, h, 8); x.fill(); x.restore(); }
function textFit(x, s, maxW, size, font) { let f = size; x.font = font.replace('$', f); while (x.measureText(s).width > maxW && f > 14) { f -= 2; x.font = font.replace('$', f); } return f; }
function pinLabel(x, p, text, k, up = -1, len = 90, side = 0, col = SIG, scr = false) {
  if (k <= 0) return; const [sx, sy] = scr ? p : w2s(p); const ey = sy + up * len * eout(k * 1.6);
  x.save(); x.strokeStyle = col; x.fillStyle = col; x.lineWidth = 2.5;
  x.beginPath(); x.arc(sx, sy, 5.5, 0, 7); x.fill(); x.beginPath(); x.arc(sx, sy, 12 + 3 * Math.sin(k * 9), 0, 7); x.stroke();
  x.beginPath(); x.moveTo(sx, sy + up * 13); x.lineTo(sx, ey); x.stroke();
  x.font = '700 24px Mono'; const tw = x.measureText(text).width; const wipe = eout(clamp((k - 0.3) * 3.0));
  let tx = clamp(sx - tw / 2 + side, 30, W - 30 - tw - 10); const ty = up < 0 ? ey - 40 : ey + 4;
  if (wipe > 0.03) plate(x, tx - 10, ty, (tw + 20) * wipe, 38);
  x.save(); x.beginPath(); x.rect(tx - 10, ty, (tw + 20) * wipe, 38); x.clip(); x.fillStyle = '#fff'; x.fillText(text, tx, ty + 27); x.restore();
  x.restore();
}
function reading(x, X, Y, label, value, source, k, w0 = 0) {
  if (k <= 0) return; const a = eout(k * 3); x.save(); x.globalAlpha = a;
  x.font = '700 20px Mono'; const lw = x.measureText(label).width; const vf = textFit(x, value, 460, 64, '700 $px Mono'); const vw = x.measureText(value).width;
  x.font = '600 17px Mono'; const sw = x.measureText(source).width;
  const w = Math.max(lw, vw, sw, w0) + 50, y = Y + (1 - a) * 20;
  plate(x, X, y, w, 150); x.fillStyle = SIG; x.fillRect(X, y, 6, 150);
  x.textAlign = 'left'; x.fillStyle = 'rgba(255,255,255,.75)'; x.font = '700 20px Mono'; x.fillText(label, X + 28, y + 36);
  x.fillStyle = '#fff'; x.font = `700 ${vf}px Mono`; x.fillText(value, X + 28, y + 100);
  x.fillStyle = 'rgba(255,255,255,.55)'; x.font = '600 17px Mono'; x.fillText(source, X + 28, y + 132);
  x.restore(); return w;
}
function loupe(x, wp, R, mag, k) {
  if (k <= 0) return; const land = eout(k), sc = lerp(1.35, 1, land), r = R * sc; const [sx, sy] = w2s(wp);
  x.save(); x.globalAlpha = clamp(k * 2.5); x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 30 * sc; x.shadowOffsetY = 12 * sc;
  x.beginPath(); x.arc(sx, sy, r + 12, 0, 7); x.fillStyle = 'rgba(180,200,210,.25)'; x.fill(); x.shadowColor = 'transparent';
  x.save(); x.beginPath(); x.arc(sx, sy, r, 0, 7); x.clip(); drawWorld(x, { x: wp[0], y: wp[1], z: CAM.z * mag, r: CAM.r }, sx, sy);
  const gl = x.createRadialGradient(sx - r * 0.3, sy - r * 0.4, r * 0.1, sx, sy, r); gl.addColorStop(0, 'rgba(255,255,255,.10)'); gl.addColorStop(0.75, 'rgba(255,255,255,0)'); gl.addColorStop(1, 'rgba(0,0,0,.28)');
  x.fillStyle = gl; x.fillRect(sx - r, sy - r, 2 * r, 2 * r); x.restore();
  x.lineWidth = 10; x.strokeStyle = '#121314'; x.beginPath(); x.arc(sx, sy, r + 5, 0, 7); x.stroke();
  x.lineWidth = 2; x.strokeStyle = 'rgba(255,255,255,.55)'; x.beginPath(); x.arc(sx, sy, r + 9, Math.PI * 1.05, Math.PI * 1.65); x.stroke(); x.restore();
}
function stamp(x, s, X, Y, k, col = SIG, size = 48) {
  if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2); x.translate(X, Y); x.rotate(-0.1); const z = lerp(1.3, 1, eout(k)); x.scale(z, z);
  x.font = `${size}px Head`; const sw = x.measureText(s).width + 40; x.strokeStyle = col; x.lineWidth = 5; x.strokeRect(-sw / 2, -size * 0.75, sw, size * 1.45);
  x.fillStyle = col; x.textAlign = 'center'; x.fillText(s, 0, size * 0.38); x.restore();
}
function typeText(x, s, X, Y, k, size = 34, col = '#fff', align = 'left') {   // typewriter reveal
  const n = Math.floor(clamp(k) * s.length + 0.001); if (n <= 0) return; x.save(); x.font = `${size}px Type`; x.textAlign = align; x.fillStyle = col; x.fillText(s.slice(0, n), X, Y); x.restore();
}
// captions: <= 3 words, timed by the voice lines
const CAPS = [];
for (const l of TL.lines || []) {
  const words = l.text.split(/\s+/), per = (l.end - l.start) / words.length; let i = 0; const phr = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.,:;!?]$/.test(w)) { phr.push(cur); cur = []; } } if (cur.length) phr.push(cur);
  for (const p of phr) { const n = Math.ceil(p.length / 3); let j = 0;
    for (let c = 0; c < n; c++) { const take = Math.ceil((p.length - j) / (n - c)); CAPS.push({ s: l.start + i * per, e: l.start + (i + take) * per, t: p.slice(j, j + take).join(' ') }); i += take; j += take; } }
}
for (let i = 0; i < CAPS.length; i++) CAPS[i].e = Math.max(CAPS[i].e, Math.min(CAPS[i].s + 0.8, CAPS[i + 1] ? CAPS[i + 1].s : DUR));
const NUMS = { 'nineteen forty-five.': '1945.', 'M twenty-six': 'M26', 'twenty-six': '26', 'twenty-one-year-old': '21-year-old', 'twenty': '20', 'Seven.': '7.', 'Seven,': '7,', 'Seven': '7' };
function caption(x, t) {
  const c = CAPS.find(c => t >= c.s && t < c.e); if (!c) return; let s = c.t; for (const k in NUMS) s = s.replace(k, NUMS[k]);
  const f = textFit(x, s, W - 300, 36, '900 $px Sans'); const tw = x.measureText(s).width, Y = 660;
  plate(x, (W - tw) / 2 - 18, Y - f - 2, tw + 36, f + 22); x.fillStyle = SIG; x.fillRect((W - tw) / 2 - 18, Y + 18, tw + 36, 3);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.fillText(s, W / 2, Y + 4); x.textAlign = 'left';
}
// a photo filling the frame with a slow push (Ken Burns on archive prints, dark edges)
function fullPhoto(x, im, a, k, u = 0.5, v = 0.5, z0 = 1.0, z1 = 1.1, dx = 0) {
  if (a <= 0) return; const z = Math.max(W / im.width, H / im.height) * lerp(z0, z1, k);
  const w = im.width * z, h = im.height * z; let X = W / 2 - u * w + lerp(0, dx, k), Y = H / 2 - v * h;
  X = clamp(X, W - w, 0); Y = clamp(Y, H - h, 0);
  x.save(); x.globalAlpha = a; x.fillStyle = '#0c0d0e'; x.fillRect(0, 0, W, H); x.drawImage(im, X, Y, w, h);
  const vg = x.createRadialGradient(W / 2, H / 2, 260, W / 2, H / 2, 760); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.6)'); x.fillStyle = vg; x.fillRect(0, 0, W, H);
  x.restore(); return { X, Y, z };
}
// film-strip frame (sprockets) for "caught on film"
function filmFrame(x, a) {
  if (a <= 0) return; x.save(); x.globalAlpha = a; x.fillStyle = '#0b0b0b'; x.fillRect(0, 0, W, 54); x.fillRect(0, H - 54, W, 54);
  x.fillStyle = '#d8d2c4'; for (let i = 0; i < 26; i++) { x.beginPath(); x.roundRect(14 + i * 50, 16, 26, 22, 4); x.fill(); x.beginPath(); x.roundRect(14 + i * 50, H - 38, 26, 22, 4); x.fill(); }
  x.restore();
}
// viewfinder overlay (the cameraman's view)
function viewfinder(x, a, t) {
  if (a <= 0) return; x.save(); x.globalAlpha = a; x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 3; const m = 70, L = 50;
  for (const [cx, cy, sx, sy] of [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m - 40, 1, -1], [W - m, H - m - 40, -1, -1]]) { x.beginPath(); x.moveTo(cx, cy + sy * L); x.lineTo(cx, cy); x.lineTo(cx + sx * L, cy); x.stroke(); }
  x.beginPath(); x.moveTo(W / 2 - 18, H / 2 - 20); x.lineTo(W / 2 + 18, H / 2 - 20); x.moveTo(W / 2, H / 2 - 38); x.lineTo(W / 2, H / 2 - 2); x.stroke();
  if (Math.floor(t * 2) % 2 === 0) { x.fillStyle = '#ff3b30'; x.beginPath(); x.arc(m + 18, m + 30, 9, 0, 7); x.fill(); }
  x.font = '700 22px Mono'; x.fillStyle = '#fff'; x.fillText('REC', m + 36, m + 38);
  const fr = Math.floor(t * 24); x.textAlign = 'right'; x.fillText(`35mm  ${String(Math.floor(fr / 24 / 60)).padStart(2, '0')}:${String(Math.floor(fr / 24) % 60).padStart(2, '0')}:${String(fr % 24).padStart(2, '0')}`, W - m - 10, m + 38);
  x.restore();
}
// top-down tank icon on the sketch (screen space)
function tankIcon(x, p, head, turret, kind, a = 1, scale = 1) {
  if (a <= 0) return; const [sx, sy] = w2s(planAt(p)); const z = CAM.z * scale * 1.3;
  x.save(); x.globalAlpha = a; x.translate(sx, sy); x.rotate(head + CAM.r); x.scale(z, z);
  x.shadowColor = 'rgba(0,0,0,.35)'; x.shadowBlur = 10; x.shadowOffsetY = 4;
  x.fillStyle = kind === 'de' ? '#3b3a36' : '#4f5a35'; x.fillRect(-46, -27, 92, 54); x.shadowColor = 'transparent';
  x.fillStyle = kind === 'de' ? '#24231f' : '#343d22'; x.fillRect(-46, -27, 92, 10); x.fillRect(-46, 17, 92, 10);
  x.rotate(turret); x.fillStyle = kind === 'de' ? '#53514a' : '#6a7547'; x.beginPath(); x.arc(-4, 0, 20, 0, 7); x.fill();
  x.fillRect(10, -4, 62, 8);
  x.rotate(-turret); x.fillStyle = '#fff'; x.font = '700 15px Mono'; x.textAlign = 'center';
  if (kind === 'de') { x.fillRect(-30, -4, 18, 8); x.fillRect(-25, -9, 8, 18); } else { star(x, -30, 0, 9); }
  x.restore();
}
function star(x, cx, cy, r) { x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.42 : r; x.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } x.closePath(); x.fill(); }
// dog tags: n tags, `dark` of them go dark after k
function dogTags(x, X, Y, n, dark, k, label) {
  if (k <= 0) return; x.save(); const a = eout(k * 2.5); x.globalAlpha = a; plate(x, X - 24, Y - 58, n * 64 + 36, 160);
  x.font = '700 20px Mono'; x.fillStyle = 'rgba(255,255,255,.8)'; x.fillText(label, X, Y - 26);
  for (let i = 0; i < n; i++) { const off = i < dark ? clamp((k - 0.35 - i * 0.12) * 3) : 0; const cx = X + i * 64;
    x.fillStyle = off > 0 ? `rgb(${lerp(205, 70, off)},${lerp(208, 40, off)},${lerp(212, 36, off)})` : '#cfd3d8'; x.beginPath(); x.roundRect(cx, Y, 44, 66, 14); x.fill();
    x.fillStyle = 'rgba(0,0,0,.35)'; x.beginPath(); x.arc(cx + 22, Y + 12, 4, 0, 7); x.fill(); x.fillRect(cx + 9, Y + 28, 26, 3); x.fillRect(cx + 9, Y + 38, 20, 3); x.fillRect(cx + 9, Y + 48, 24, 3); }
  x.restore();
}

// ---------- 3D studio frames ----------
const F3 = new Map();
async function frame3d(k) {
  const n = clamp(Math.round(k * S3D.fps), 0, Math.round(S3D.dur * S3D.fps) - 1);
  if (!F3.has(n)) { F3.clear(); F3.set(n, await img(`s3d/f_${String(n).padStart(5, '0')}.jpg`)); }
  return { im: F3.get(n), n };
}

// ---------- shots (k = seconds into the beat, b.d = beat length) ----------
const S = [];
// 0 COLD OPEN: the burning Panther in front of the cathedral, date typed; then out to the map and the Cologne pin
S[0] = { full: true, async draw(x, k, b) {
    const m = Math.max(2.4, b.d - 1.6);
    if (k < m + 0.5) {
      fullPhoto(x, A.dom, 1, k / (m + 0.5), 0.46, 0.38, 1.05, 1.22); { const gr = x.createLinearGradient(0, 0, 0, 220); gr.addColorStop(0, 'rgba(0,0,0,.7)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, W, 220); }
      const ty = 92; typeText(x, 'K\u00d6LN, GERMANY', 70, ty, seg(k, 0.15, 0.9), 40, '#fff');
      typeText(x, '6 MARCH 1945', 70, ty + 50, seg(k, 0.8, 1.5), 40, SIG);
    }
    if (k > m) {
      const a = seg(k, m, m + 0.5); const sv = CAM; x.save(); x.globalAlpha = a;
      CAM = keyed([[0, { ...pt(mapAt([COLOGNE[0] + 40, COLOGNE[1] + 30])), z: 0.6, r: 0.01 }], [1.6, { ...pt(mapAt([COLOGNE[0] + 60, COLOGNE[1] + 20])), z: 1.7, r: 0 }]], k - m);
      drawWorld(x, CAM, FX, FY); x.restore();
      pinLabel(x, mapAt(COLOGNE), 'COLOGNE', seg(k, m + 0.5, m + 1.1), -1, 80, 0); CAM = sv; S[0].camOut = true;
    }
  } };
// 1 THE PANTHER WAITS: the city in ruins, loupe on the cathedral, then the sketch with the Panther pulsing at the square
S[1] = { cam: (k, b) => { const m = b.d * 0.5; return k < m + 0.3 ? keyed([[0, { ...pt(at('city', 0.5, 0.5)), z: 0.86, r: 0.0 }], [m, { ...pt(at('city', 0.2, 0.36)), z: 1.45, r: -0.02 }]], k)
    : keyed([[m + 0.3, { ...pt(planAt([PL.panther[0] - 90, PL.panther[1] - 60])), z: 0.95, r: 0 }], [b.d, { ...pt(planAt([PL.panther[0] - 30, PL.panther[1] - 30])), z: 1.2, r: 0 }]], k); },
  draw(x, k, b) { const m = b.d * 0.5;
    if (k < m + 0.4) { loupe(x, at('city', 0.145, 0.36), 120, 1.6, seg(k, 0.5, 1.2) * (1 - seg(k, m, m + 0.3))); pinLabel(x, at('city', 0.145, 0.36), 'THE CATHEDRAL', seg(k, 1.2, 1.8) * (1 - seg(k, m, m + 0.3)), 1, 150, 0); }
    if (k > m + 0.3) { const pa = seg(k, m + 0.6, m + 1.0); tankIcon(x, PL.panther, -Math.PI / 2, 0, 'de', pa);
      const [sx, sy] = w2s(planAt(PL.panther)); x.save(); x.strokeStyle = SIG; x.lineWidth = 3; for (let i = 0; i < 2; i++) { const ph = ((k * 0.8 + i * 0.5) % 1); x.globalAlpha = pa * (1 - ph); x.beginPath(); x.arc(sx, sy, 60 + ph * 70 * CAM.z, 0, 7); x.stroke(); } x.restore();
      pinLabel(x, planAt([PL.panther[0], PL.panther[1] - 70]), 'GERMAN PANTHER', seg(k, m + 1.0, m + 1.6), -1, 70, 0); }
  } };
// 2 THE SHERMAN: studio cut-away, crew stations, 3 of 5 dog tags go dark
S[2] = { full: true, async draw(x, k, b) {
    const kk = clamp(k * S3D.dur / Math.max(b.d, S3D.dur) * 1.0, 0, S3D.dur - 0.05); const { im, n } = await frame3d(kk);
    if (im) x.drawImage(im, 0, 0, W, H); else { x.fillStyle = '#000'; x.fillRect(0, 0, W, H); }
    x.save(); x.font = '20px Head'; x.restore();
    typeText(x, 'M4 SHERMAN', 60, 80, seg(k, 0.2, 0.7), 40, '#fff'); typeText(x, '3rd ARMORED DIVISION', 60, 118, seg(k, 0.6, 1.2), 24, 'rgba(255,255,255,.7)');
    const mk = MK && MK[Math.min(n, MK.length - 1)];
    if (mk) mk.forEach((m, i) => { const a = seg(kk, (S3D.xr1 || 3.4) + 0.3 + i * 0.15, (S3D.xr1 || 3.4) + 0.8 + i * 0.15);
      if (a > 0) { const L = [[1, 70, 0], [1, 70, 0], [-1, 60, -110], [1, 95, 90], [-1, 45, 40]][i]; pinLabel(x, [m.x * W, m.y * H], m.n, a, L[0], L[1], L[2], CYAN, true); } });
    dogTags(x, W - 400, 520, 5, 3, seg(k, b.d - 2.6, b.d - 0.6), '5 MEN INSIDE');
  } };
// 3 PERSHING: the 1945 photo, label, then 20 tank icons: one of only twenty
S[3] = { cam: (k, b) => keyed([[0, { ...pt(at('pershing', 0.5, 0.5)), z: 1.18, r: -0.01 }], [b.d, { ...pt(at('pershing', 0.46, 0.55)), z: 1.32, r: -0.02 }]], k),
  draw(x, k, b) { const g0 = Math.max(1.8, b.d * 0.52); pinLabel(x, at('pershing', 0.47, 0.36), 'M26 PERSHING', seg(k, 0.9, 1.5) * (1 - seg(k, g0 - 0.3, g0)), -1, 80, 0);
    const a = seg(k, g0, g0 + 0.4); if (a <= 0) return;
    x.save(); x.globalAlpha = eout(a); plate(x, 60, 40, 640, 170); x.fillStyle = SIG; x.fillRect(60, 40, 6, 170);
    x.fillStyle = '#fff'; x.font = '700 24px Mono'; x.fillText('IN ALL OF EUROPE, MARCH 1945', 90, 78);
    for (let i = 0; i < 20; i++) { const p = clamp((k - g0 - 0.2) * 14 - i), cx = 92 + (i % 10) * 47, cy = 100 + Math.floor(i / 10) * 50; if (p <= 0) continue;
      x.globalAlpha = eout(a) * eout(p); x.fillStyle = i === 6 && k > g0 + 2.0 ? SIG : '#cfd3d8'; x.fillRect(cx, cy + 8, 36, 18); x.beginPath(); x.arc(cx + 16, cy + 8, 9, 0, 7); x.fill(); x.fillRect(cx + 20, cy + 5, 22, 4); }
    x.globalAlpha = eout(a); x.font = '64px Head'; x.fillStyle = '#fff'; x.textAlign = 'right'; x.fillText(String(Math.min(20, Math.floor(clamp((k - g0 - 0.2) * 14 / 20) * 20))), 680, 180); x.restore();
  } };
// 4 EAGLE 7 CREW: typed roster, the gunner underlined, age stamp
S[4] = { cam: (k, b) => keyed([[0, { ...pt(at('roster', 0.5, 0.3)), z: 1.05, r: 0.02 }], [1.4, { ...pt(at('roster', 0.5, 0.36)), z: 1.08, r: 0.02 }], [b.d, { ...pt(at('roster', 0.55, ROW_GUNNER)), z: 1.45, r: 0.02 }]], k),
  draw(x, k, b) { const u = seg(k, b.d * 0.45, b.d * 0.45 + 0.5); if (u > 0) { const p0 = w2s(at('roster', 0.39, ROW_GUNNER + 0.012)), p1 = w2s(at('roster', lerp(0.39, 0.86, eout(u)), ROW_GUNNER + 0.012));
      x.save(); x.strokeStyle = SIG; x.lineWidth = 5; x.lineCap = 'round'; x.beginPath(); x.moveTo(...p0); x.lineTo(...p1); x.stroke(); x.restore(); }
    const [sx, sy] = w2s(at('roster', 0.95, ROW_GUNNER - 0.01)); stamp(x, 'AGE 21', Math.min(sx + 40, W - 150), sy, seg(k, b.d - 1.6, b.d - 1.3), SIG, 46);
  } };
// 5 THE CAMERAMAN: through his viewfinder onto the street photo, then the window on the sketch with a view cone
S[5] = { full: true, draw(x, k, b) { const m = b.d * 0.55;
    if (k < m + 0.5) { fullPhoto(x, A.street, 1, k / (m + 0.5), 0.5, 0.42, 1.12, 1.2, -30); viewfinder(x, seg(k, 0.1, 0.5), k);
      { const a = eout(seg(k, 0.8, 1.3)); if (a > 0) { x.save(); x.globalAlpha = a; x.font = '700 26px Mono'; const s2 = 'SGT. JIM BATES \u00b7 ARMY CAMERAMAN', tw = x.measureText(s2).width; plate(x, (W - tw) / 2 - 16, 96, tw + 32, 44); x.fillStyle = SIG; x.fillRect((W - tw) / 2 - 16, 137, tw + 32, 3); x.fillStyle = '#fff'; x.fillText(s2, (W - tw) / 2, 127); x.restore(); } } }
    if (k > m) { const a = seg(k, m, m + 0.5); const sv = CAM; CAM = keyed([[0, { ...pt(planAt([560, 520])), z: 0.95, r: 0 }], [b.d - m, { ...pt(planAt([580, 520])), z: 1.02, r: 0 }]], k - m);
      x.save(); x.globalAlpha = a; drawWorld(x, CAM, FX, FY); tankIcon(x, PL.panther, -Math.PI / 2, 0, 'de', 1); cone(x, PL.cam, PL.panther, seg(k, m + 0.3, m + 0.9)); x.restore();
      pinLabel(x, planAt(PL.cam), 'CAMERA', seg(k, m + 0.5, m + 1.0), -1, 60, 0); CAM = sv; }
  } };
function cone(x, from, to, k) { if (k <= 0) return; const [ax, ay] = w2s(planAt(from)), [bx, by] = w2s(planAt(to)); const ang = Math.atan2(by - ay, bx - ax), L = Math.hypot(bx - ax, by - ay) * 1.15 * eout(k);
  x.save(); const gr = x.createLinearGradient(ax, ay, ax + Math.cos(ang) * L, ay + Math.sin(ang) * L); gr.addColorStop(0, 'rgba(255,90,31,.45)'); gr.addColorStop(1, 'rgba(255,90,31,0)');
  x.fillStyle = gr; x.beginPath(); x.moveTo(ax, ay); x.arc(ax, ay, L, ang - 0.22, ang + 0.22); x.closePath(); x.fill();
  x.fillStyle = '#15171a'; x.fillRect(ax - 14, ay - 10, 28, 20); x.beginPath(); x.arc(ax + 16, ay, 7, 0, 7); x.fill(); x.restore(); }
// Pershing position along its route at share s (enter -> corner -> stop)
function pershAt(s) { const a = PL.enter, c = PL.corner, d = PL.stop, l1 = Math.hypot(c[0] - a[0], c[1] - a[1]), l2 = Math.hypot(d[0] - c[0], d[1] - c[1]), L = l1 + l2, u = s * L;
  if (u < l1 - 60) return { p: [a[0], a[1] + (c[1] - a[1]) * u / l1], h: -Math.PI / 2 };
  if (u < l1 + 60) { const q = (u - (l1 - 60)) / 120; const h = lerp(-Math.PI / 2, 0, ss(q)); const p = u < l1 ? [a[0], a[1] + (c[1] - a[1]) * u / l1] : [c[0] + (d[0] - c[0]) * (u - l1) / l2, c[1]]; return { p, h }; }
  return { p: [c[0] + (d[0] - c[0]) * (u - l1) / l2, c[1]], h: 0 }; }
// 6 HOLDS FIRE: the Pershing turns the corner; the Panther's turret turns, stops
S[6] = { cam: (k, b) => keyed([[0, { ...pt(planAt([560, 640])), z: 0.9, r: 0 }], [b.d, { ...pt(planAt([590, 590])), z: 1.0, r: 0 }]], k),
  draw(x, k, b) { const mv = pershAt(ss(seg(k, 0.0, b.d * 0.62))); tankIcon(x, mv.p, mv.h, 0, 'us', 1);
    const tr = lerp(0, -Math.PI / 2 + 0.25, ss(seg(k, b.d * 0.35, b.d * 0.6))); tankIcon(x, PL.panther, -Math.PI / 2, -tr, 'de', 1);
    tankIcon(x, PL.panther, -Math.PI / 2, -tr, 'de', 0); pinLabel(x, planAt([mv.p[0], mv.p[1] + 40]), 'EAGLE 7', seg(k, 0.3, 0.9), 1, 50, 0, '#6b7a3a');
    const [sx, sy] = w2s(planAt(PL.panther)); pinLabel(x, planAt([PL.panther[0], PL.panther[1] - 60]), '"ONE OF OURS?"', seg(k, b.d * 0.5, b.d * 0.5 + 0.6), -1, 60, 30);
    stamp(x, 'HOLDS FIRE', Math.min(sx + 40, W - 200), sy + 140, seg(k, b.d - 1.5, b.d - 1.2), SIG, 50);
  } };
// 7 THREE SHOTS: tracers from Eagle 7 into the Panther's side, counter 1-2-3, flashes; smoke after the third
const SHOT_T = [0.304, 0.8, 0.915];   // 43.40 s (after 'does not.'), 45.55, 46.05 (after 'three times')   // share of the beat
S[7] = { cam: (k, b) => keyed([[0, { ...pt(planAt([600, 560])), z: 1.0, r: 0 }], [b.d, { ...pt(planAt([640, 550])), z: 1.22, r: 0 }]], k),
  draw(x, k, b) { tankIcon(x, PL.stop, 0, 0, 'us', 1); tankIcon(x, PL.panther, -Math.PI / 2, Math.PI / 2 - 0.25, 'de', 1);
    const [ax, ay] = w2s(planAt([PL.stop[0] + 72, PL.stop[1]])); let shots = 0;
    SHOT_T.forEach((s, i) => { const t0 = s * b.d, q = (k - t0) / 0.18; if (k >= t0) shots = i + 1; if (q < 0) return;
      const tgt = planAt([PL.panther[0] - 26 + i * 14, PL.panther[1] - 18 + i * 18]); const [bx, by] = w2s(tgt);
      if (q < 1) { const hx = lerp(ax, bx, q), hy = lerp(ay, by, q); x.save(); x.strokeStyle = '#ffd27a'; x.lineWidth = 4; x.shadowColor = '#ffb347'; x.shadowBlur = 16; x.beginPath(); x.moveTo(lerp(ax, bx, Math.max(0, q - 0.35)), lerp(ay, by, Math.max(0, q - 0.35))); x.lineTo(hx, hy); x.stroke(); x.restore(); }
      const f = (k - t0 - 0.18) / 0.5; if (f > 0 && f < 1) { x.save(); x.globalAlpha = 1 - f; const r = 20 + 60 * eout(f); const gr = x.createRadialGradient(bx, by, 0, bx, by, r); gr.addColorStop(0, '#fff6d0'); gr.addColorStop(0.4, '#ffb347'); gr.addColorStop(1, 'rgba(255,90,31,0)'); x.fillStyle = gr; x.beginPath(); x.arc(bx, by, r, 0, 7); x.fill(); x.restore(); }
      if (k > t0 + 0.18) { x.save(); x.fillStyle = SIG; x.beginPath(); x.arc(bx, by, 6, 0, 7); x.fill(); x.restore(); }
      const mf = (k - t0) / 0.12; if (mf > 0 && mf < 1) { x.save(); x.globalAlpha = 1 - mf; x.fillStyle = '#fff2c0'; x.beginPath(); x.arc(ax, ay, 18 + 20 * mf, 0, 7); x.fill(); x.restore(); }
      x.save(); x.globalAlpha = clamp((k - t0) * 5); x.fillStyle = SIG; x.font = '120px Head'; x.textAlign = 'center'; x.restore(); });
    const smk = seg(k, SHOT_T[1] * b.d + 0.2, b.d); if (smk > 0) { const [px, py] = w2s(planAt(PL.panther)); for (let i = 0; i < 9; i++) { const ph = (k * 0.35 + i / 9) % 1; x.save(); x.globalAlpha = smk * 0.45 * (1 - ph); x.fillStyle = '#2b2a28'; x.beginPath(); x.arc(px + Math.sin(i * 2.1) * 20 + ph * 40, py - ph * 120, 24 + ph * 50, 0, 7); x.fill(); x.restore(); } }
    if (shots) { x.save(); x.textAlign = 'center'; plate(x, W - 250, 90, 180, 170); x.fillStyle = 'rgba(255,255,255,.75)'; x.font = '700 20px Mono'; x.fillText('SHOTS', W - 160, 124); x.fillStyle = SIG; x.font = '110px Head'; x.fillText(String(shots), W - 160, 240); x.restore(); }
  } };
// 8 ON FILM: the burning Panther photo in a film strip, then back out over the whole table and the title card
S[8] = { full: true, draw(x, k, b) { const m = Math.min(b.d * 0.55, 3.4);
    if (k < m + 0.6) { fullPhoto(x, A.dom, 1, k / (m + 0.6), 0.42, 0.45, 1.0, 1.1); filmFrame(x, seg(k, 0.0, 0.4)); pinLabel(x, [W * 0.36, H * 0.47], 'THE PANTHER, MINUTES LATER', seg(k, 0.6, 1.2), -1, 120, 0, SIG, true); }
    if (k > m) { const a = seg(k, m, m + 0.6); const sv = CAM;
      CAM = keyed([[0, { ...pt(at('dom', 0.5, 0.5)), z: 0.9, r: -0.01 }], [b.d - m, { x: 3400, y: 120, z: 0.165, r: 0 }]], k - m);
      x.save(); x.globalAlpha = a; drawWorld(x, CAM, FX, FY); x.restore(); CAM = sv;
      const e = seg(k, b.d - 3.0, b.d - 2.3); if (e > 0) { x.save(); x.globalAlpha = eout(e); x.textAlign = 'center'; plate(x, 250, 220, W - 500, 220); x.fillStyle = SIG; x.fillRect(250, 436, W - 500, 4);
        x.fillStyle = '#fff'; x.font = '92px Head'; x.fillText('EAGLE 7', W / 2, 330); x.fillStyle = 'rgba(255,255,255,.85)'; x.font = '34px Type'; x.fillText('the duel at the cathedral', W / 2, 395); x.restore(); } }
  } };

// ---------- frame ----------
function beatAt(t) { for (let i = 0; i < B.length; i++) if (t < B[i].e) return i; return B.length - 1; }
window.renderAt = async (t) => {
  const i = beatAt(t), b = B[i], k = t - b.s, sh = S[i] || S[0];
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.textAlign = 'left'; g.globalAlpha = 1;
  if (sh.full) { g.fillStyle = '#000'; g.fillRect(0, 0, W, H); await sh.draw(g, k, b); }
  else { CAM = sh.cam(k, b); drawWorld(g, CAM, FX, FY);
    const vg = g.createRadialGradient(W / 2, FY, 260, W / 2, FY, 860); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(20,18,14,.42)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    sh.draw(g, k, b); }
  // short flash-cut between beats (camera shutter feel)
  const into = t - b.s; if (i > 0 && into < 0.08) { g.fillStyle = `rgba(255,250,240,${0.35 * (1 - into / 0.08)})`; g.fillRect(0, 0, W, H); }
  caption(g, t);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.2; g.globalCompositeOperation = 'overlay'; const ox = Math.round(t * 977) % 256, oy = Math.round(t * 613) % 256;
  g.translate(-ox, -oy); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();
  if (t > DUR - 0.8) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.8, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.ready = true;
