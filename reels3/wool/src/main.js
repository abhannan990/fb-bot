// Rich or Broke reel 16 (23 Dec 2026): Frank W. Woolworth. FIRST MIXED LOOK (person: "all 3 mix in one video"):
// DARK DOCUMENTARY backbone (real photos, duotone grade, huge Anton numbers, yellow tags) + COMIC PANELS for the dramatic turn
// (store opens -> FAILED). The 3D insert (reels3/woolactor) did not meet the bar in tests, so this reel has none. 2D canvas 720x1280 logical, DPR from render.mjs.
const W = 720, H = 1280, DPR = window.devicePixelRatio || 1;
const cv = document.getElementById('c'); cv.width = W * DPR; cv.height = H * DPR;
const g = cv.getContext('2d');
const YEL = '#ffc928', RED = '#ff4b3a', INK = '#141210', BG = '#0d0f12';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eout = x => 1 - Math.pow(1 - clamp(x), 3);
const back = x => { x = clamp(x); const c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const img = src => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });
const json = src => fetch(src).then(r => r.ok ? r.json() : null).catch(() => null);
const money = n => '$' + Math.round(n).toLocaleString('en-US');
const NAMES = ['frank_doc', 'frank_comic', 'store_doc', 'store_comic', 'bldg_doc', 'bldg_comic'];
const [SH, TL, IM] = await Promise.all([json('src/shots.json'), json('src/timeline.json'),
  Promise.all(NAMES.map(n => img(`assets/p_${n}.jpg`))).then(a => Object.fromEntries(NAMES.map((n, i) => [n, a[i]])))]);
for (const f of ['20px Head', '900 20px Sans', '700 20px Sans', '700 20px Mono', '600 20px Serif']) await document.fonts.load(f);
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur, ws: b.start, we: b.start + b.dur }));
// picture holds FAILED! 0.9 s into the next line (J-cut), so the comic turn is not gone in a blink
B[3].e += 0.9; B[3].d += 0.9; B[4].s += 0.9; B[4].d -= 0.9;
const DUR = B[B.length - 1].e; window.DURATION = DUR;
// time of a spoken word in beat b (voice timeline), else a fraction of the beat
const WT = (w, b, f) => { const l = TL && TL.lines; if (!l) return b.d * f; for (const L of l) { if (L.start < b.ws - 0.05 || L.start >= b.we) continue; const ws = L.text.split(/\s+/); const i = ws.findIndex(x => x.toLowerCase().replace(/[^a-z0-9-]/g, '') === w); if (i >= 0) return L.start + (L.end - L.start) * i / ws.length - b.s; } return b.d * f; };

// ---------- static layers ----------
const GRAIN = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); const id = x.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();
const DOTS = (() => { const c = document.createElement('canvas'); c.width = 22; c.height = 22; const x = c.getContext('2d'); x.fillStyle = '#f7f0dc'; x.fillRect(0, 0, 22, 22); x.fillStyle = '#e4d7b4'; x.beginPath(); x.arc(11, 11, 6.2, 0, 7); x.fill(); return c; })();

// ---------- drawn comic art (illustrations) ----------
function shopArt(open = 1) { const c = document.createElement('canvas'); c.width = 760; c.height = 620; const x = c.getContext('2d');
  x.fillStyle = '#8fb6d8'; x.fillRect(0, 0, 760, 620);                                   // sky
  x.fillStyle = '#b5523a'; x.fillRect(40, 60, 680, 560);                                  // brick front
  x.strokeStyle = 'rgba(20,18,16,.35)'; x.lineWidth = 2; for (let y = 80; y < 620; y += 22) { x.beginPath(); x.moveTo(40, y); x.lineTo(720, y); x.stroke(); for (let k = 0; k < 14; k++) { const xx = 40 + k * 50 + ((y / 22) % 2) * 25; x.beginPath(); x.moveTo(xx, y); x.lineTo(xx, y + 22); x.stroke(); } }
  x.fillStyle = '#1f3a2a'; x.fillRect(60, 110, 640, 120); x.strokeStyle = INK; x.lineWidth = 7; x.strokeRect(60, 110, 640, 120);       // sign board
  x.fillStyle = '#ffe03a'; x.textAlign = 'center'; x.font = '44px Head'; x.fillText("WOOLWORTH'S GREAT", 380, 162); x.font = '54px Head'; x.fillText('FIVE CENT STORE', 380, 216);
  for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#f2efe6' : '#c8281e'; x.beginPath(); x.moveTo(60 + i * 80, 250); x.lineTo(140 + i * 80, 250); x.lineTo(150 + i * 80, 320); x.lineTo(50 + i * 80, 320); x.closePath(); x.fill(); x.stroke(); }   // awning
  x.fillStyle = open ? '#f6d77a' : '#3a4048'; x.fillRect(80, 340, 250, 240); x.fillRect(430, 340, 250, 240); x.fillStyle = open ? '#6a3a1a' : '#1a1c20'; x.fillRect(335, 340, 90, 260);   // windows + door
  x.lineWidth = 7; x.strokeRect(80, 340, 250, 240); x.strokeRect(430, 340, 250, 240); x.strokeRect(335, 340, 90, 260);
  if (open) { const cols = ['#c8281e', '#2a5a9a', '#e8e0c8', '#3a7a4a', '#d8a030']; for (let i = 0; i < 12; i++) { x.fillStyle = cols[i % 5]; x.fillRect(100 + (i % 6) * 36, 520 - Math.floor(i / 6) * 50, 26, 40); x.strokeRect(100 + (i % 6) * 36, 520 - Math.floor(i / 6) * 50, 26, 40); }
    x.fillStyle = '#fff'; x.fillRect(470, 380, 170, 90); x.strokeRect(470, 380, 170, 90); x.fillStyle = INK; x.font = '34px Head'; x.fillText('NOTHING', 555, 418); x.fillText('OVER 5\u00a2', 555, 456); }
  else { x.save(); x.translate(380, 450); x.rotate(-0.25); x.fillStyle = '#fff'; x.fillRect(-170, -45, 340, 90); x.strokeRect(-170, -45, 340, 90); x.fillStyle = '#c8281e'; x.font = '62px Head'; x.fillText('CLOSED', 0, 22); x.restore();
    x.strokeStyle = 'rgba(20,18,16,.8)'; x.lineWidth = 5; [[90, 350, 320, 570], [440, 570, 670, 350]].forEach(([a, b, cc, d]) => { x.beginPath(); x.moveTo(a, b); x.lineTo(cc, d); x.stroke(); }); }
  x.lineWidth = 9; x.strokeStyle = INK; x.strokeRect(40, 60, 680, 560); return c; }
const SHOP_OPEN = shopArt(1), SHOP_SHUT = shopArt(0);
// the five-cent table (comic illustration): goods in rows, a sign, a counter edge
const TABLE = (() => { const c = document.createElement('canvas'); c.width = 760; c.height = 620; const x = c.getContext('2d');
  x.fillStyle = '#e9d9b0'; x.fillRect(0, 0, 760, 620); x.fillStyle = '#c9b48a'; for (let i = 0; i < 12; i++) x.fillRect(0, i * 52, 760, 3);       // shop wall boards
  x.fillStyle = '#7a4a2a'; x.beginPath(); x.moveTo(20, 330); x.lineTo(740, 330); x.lineTo(760, 620); x.lineTo(0, 620); x.closePath(); x.fill(); x.lineWidth = 8; x.strokeStyle = INK; x.stroke();   // table top in perspective
  const items = [['cup', '#b8b4aa'], ['spool', '#a8743a'], ['comb', '#2a2a2a'], ['cup', '#c8281e'], ['box', '#2a5a9a'], ['spool', '#e8e0c8'], ['cup', '#3a7a4a'], ['box', '#d8a030'], ['comb', '#8a3a2a'], ['cup', '#b8b4aa'], ['box', '#c8281e'], ['spool', '#2a5a9a']];
  items.forEach(([k, col], i) => { const r = Math.floor(i / 6), cx = 90 + (i % 6) * 118 + r * 30, cy = 400 + r * 110; x.fillStyle = col; x.strokeStyle = INK; x.lineWidth = 5;
    if (k === 'cup') { x.beginPath(); x.moveTo(cx - 34, cy - 50); x.lineTo(cx + 34, cy - 50); x.lineTo(cx + 26, cy + 20); x.lineTo(cx - 26, cy + 20); x.closePath(); x.fill(); x.stroke(); x.beginPath(); x.arc(cx + 40, cy - 16, 16, -1.3, 1.3); x.stroke(); }
    else if (k === 'spool') { x.fillRect(cx - 22, cy - 46, 44, 66); x.strokeRect(cx - 22, cy - 46, 44, 66); x.fillStyle = '#d8b880'; x.fillRect(cx - 32, cy - 54, 64, 12); x.fillRect(cx - 32, cy + 16, 64, 12); x.strokeRect(cx - 32, cy - 54, 64, 12); x.strokeRect(cx - 32, cy + 16, 64, 12); }
    else if (k === 'comb') { x.fillRect(cx - 44, cy - 10, 88, 16); x.strokeRect(cx - 44, cy - 10, 88, 16); for (let t = 0; t < 10; t++) { x.beginPath(); x.moveTo(cx - 40 + t * 9, cy + 6); x.lineTo(cx - 40 + t * 9, cy + 26); x.stroke(); } }
    else { x.fillRect(cx - 40, cy - 30, 80, 50); x.strokeRect(cx - 40, cy - 30, 80, 50); x.beginPath(); x.moveTo(cx - 40, cy - 30); x.lineTo(cx - 28, cy - 42); x.lineTo(cx + 52, cy - 42); x.lineTo(cx + 40, cy - 30); x.closePath(); x.fill(); x.stroke(); } });
  x.save(); x.translate(380, 190); x.rotate(-0.03); x.fillStyle = '#fff8e6'; x.fillRect(-250, -90, 500, 180); x.lineWidth = 8; x.strokeStyle = INK; x.strokeRect(-250, -90, 500, 180); x.fillStyle = '#c8281e'; x.textAlign = 'center';
  x.font = '64px Head'; x.fillText('ANY ARTICLE', 0, -10); x.font = '78px Head'; x.fillText('5 CENTS', 0, 70); x.restore();
  x.lineWidth = 9; x.strokeStyle = INK; x.strokeRect(4, 4, 752, 612); return c; })();

// ---------- drawing kit ----------
// photo fills a box (cover), with zoom z around focus (fx, fy in 0..1)
function photo(x, im, X, Y, w, h, z = 1, fx = 0.5, fy = 0.4, a = 1) {
  if (!im || a <= 0) return; x.save(); x.globalAlpha *= a; x.beginPath(); x.rect(X, Y, w, h); x.clip();
  const s = Math.max(w / im.width, h / im.height) * z, dw = im.width * s, dh = im.height * s;
  const ox = clamp(X + w / 2 - dw * fx, X + w - dw, X), oy = clamp(Y + h / 2 - dh * fy, Y + h - dh, Y); x.drawImage(im, ox, oy, dw, dh); x.restore(); }
function vignette(x, a = 0.85) { const v = x.createRadialGradient(W / 2, H * 0.38, 220, W / 2, H * 0.38, 900); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); x.fillStyle = v; x.fillRect(0, 0, W, H); }
function fitFont(x, s, maxW, size, font) { let f = size; x.font = font.replace('$', f); while (x.measureText(s).width > maxW && f > 16) { f -= 2; x.font = font.replace('$', f); } return f; }
// big headline lines: [[text, colour], ...] stacked from Y, slide up + fade in at k
function headline(x, lines, Y, size, k, X = 46) { if (k <= 0) return; let y = Y; x.save(); x.textAlign = 'left';
  lines.forEach(([s, c], i) => { const kk = eout(clamp(k * 2.2 - i * 0.35)); if (kk <= 0) { y += size * 1.02; return; } const f = fitFont(x, s.toUpperCase(), W - X - 100, size, '$px Head');
    x.globalAlpha = kk; x.fillStyle = c; x.shadowColor = 'rgba(0,0,0,.75)'; x.shadowBlur = 24; x.shadowOffsetY = 4; x.fillText(s.toUpperCase(), X, y + f + (1 - kk) * 26); y += f * 1.04; });
  x.restore(); }
function tag(x, s, X, Y, k, bg = YEL, fg = BG) { if (k <= 0) return; x.save(); x.font = '700 21px Mono'; const w = x.measureText(s).width + 26; const ww = w * eout(k * 1.6);
  x.fillStyle = bg; x.fillRect(X, Y, ww, 38); x.beginPath(); x.rect(X, Y, ww, 38); x.clip(); x.fillStyle = fg; x.fillText(s, X + 13, Y + 26); x.restore(); }
// newspaper-style clipping card
function clip(x, X, Y, w, h, rot, k, draw) { if (k <= 0) return; const a = back(k); x.save(); x.translate(X + w / 2, Y + h / 2 + (1 - eout(k)) * 60); x.rotate(rot); x.scale(lerp(1.25, 1, eout(k)), lerp(1.25, 1, eout(k))); x.globalAlpha = clamp(k * 3);
  x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 30; x.shadowOffsetY = 14; x.fillStyle = '#efe8d6'; x.fillRect(-w / 2, -h / 2, w, h); x.shadowColor = 'transparent'; draw(x, -w / 2, -h / 2, w, h); x.restore(); }
function bigNum(x, s, X, Y, size, col, k) { if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 3); x.textAlign = 'left'; const f = fitFont(x, s, W - X - 100, size, '$px Head');
  x.fillStyle = col; x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = 30; x.fillText(s, X, Y + (1 - eout(k)) * 30); x.restore(); }
function stamp(x, s, k, X, Y, rot = -0.12, size = 58, col = RED) { if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2) * 0.95; x.translate(X, Y); x.rotate(rot); const sc = lerp(1.4, 1, eout(k)); x.scale(sc, sc);
  x.font = `${size}px Head`; const sw = x.measureText(s).width + 50, sh = size * 1.45; x.strokeStyle = col; x.lineWidth = 7; x.strokeRect(-sw / 2, -sh / 2, sw, sh); x.fillStyle = col; x.textAlign = 'center'; x.fillText(s, 0, size * 0.36); x.restore(); }
// comic kit
function comicBg(x) { x.fillStyle = x.createPattern(DOTS, 'repeat'); x.fillRect(0, 0, W, H); }
function panel(x, im, X, Y, w, h, rot, k, z = 1.05, fx = 0.5, fy = 0.4, fill) { if (k <= 0) return; const kk = back(k); x.save(); x.translate(X + w / 2, Y + h / 2); x.rotate(rot); x.scale(lerp(0.6, 1, kk), lerp(0.6, 1, kk)); x.globalAlpha = clamp(k * 4);
  x.fillStyle = INK; x.fillRect(-w / 2 + 9, -h / 2 + 9, w, h); x.fillStyle = fill || '#222'; x.fillRect(-w / 2, -h / 2, w, h); if (im) photo(x, im, -w / 2, -h / 2, w, h, z, fx, fy);
  x.lineWidth = 7; x.strokeStyle = INK; x.strokeRect(-w / 2, -h / 2, w, h); x.restore(); }
function box(x, lines, X, Y, size, k, rot = -0.02, bg = '#ffe03a') { if (k <= 0) return; x.save(); x.translate(X, Y); x.rotate(rot); x.globalAlpha = clamp(k * 4); const sc = lerp(1.3, 1, eout(k)); x.scale(sc, sc);
  x.font = `${size}px Head`; const w = Math.max(...lines.map(l => x.measureText(l.toUpperCase()).width)) + 30, h = lines.length * size * 1.08 + 20;
  x.fillStyle = INK; x.fillRect(5, 5, w, h); x.fillStyle = bg; x.fillRect(0, 0, w, h); x.lineWidth = 4; x.strokeStyle = INK; x.strokeRect(0, 0, w, h);
  x.fillStyle = INK; lines.forEach((l, i) => x.fillText(l.toUpperCase(), 15, 10 + size * (i + 0.92) * 1.08)); x.restore(); }
function burst(x, s, X, Y, R, k, bg = RED, fg = '#fff', size = 80) { if (k <= 0) return; x.save(); x.translate(X, Y); x.rotate(-0.08 + Math.sin(k * 20) * 0.02 * (1 - clamp(k))); const sc = back(k); x.scale(sc, sc);
  x.beginPath(); for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, r = i % 2 ? R * 0.62 : R * (0.95 + 0.08 * Math.sin(i * 3.1)); x.lineTo(Math.cos(a) * r * 1.15, Math.sin(a) * r * 0.9); } x.closePath();
  x.fillStyle = INK; x.save(); x.translate(6, 6); x.fill(); x.restore(); x.fillStyle = bg; x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke();
  x.font = `${size}px Head`; x.textAlign = 'center'; x.lineWidth = 9; x.strokeStyle = INK; x.strokeText(s, 0, size * 0.36); x.fillStyle = fg; x.fillText(s, 0, size * 0.36); x.restore(); }

// spoken captions (<= 3 words, cut at punctuation), white with black outline, low in the safe zone
const CAPS = [];
for (const l of (TL && TL.lines) || []) { const words = l.text.split(/\s+/), per = (l.end - l.start) / words.length; let i = 0; const phr = []; let cur = [];
  for (const w of words) { cur.push(w); if (/[.,:;!?]$/.test(w)) { phr.push(cur); cur = []; } } if (cur.length) phr.push(cur);
  for (const p of phr) { const n = Math.ceil(p.length / 3); let j = 0; for (let c = 0; c < n; c++) { const take = Math.ceil((p.length - j) / (n - c)); CAPS.push({ s: l.start + i * per, e: l.start + (i + take) * per, t: p.slice(j, j + take).join(' ') }); i += take; j += take; } } }
for (let i = 0; i < CAPS.length; i++) CAPS[i].e = Math.max(CAPS[i].e, Math.min(CAPS[i].s + 0.9, CAPS[i + 1] ? CAPS[i + 1].s : DUR));
function caption(x, t) { const c = CAPS.find(c => t >= c.s && t < c.e); if (!c) return; x.save(); const f = fitFont(x, c.t, W - 250, 52, '900 $px Sans'); x.textAlign = 'center';
  x.lineWidth = 10; x.strokeStyle = '#000'; x.lineJoin = 'round'; x.strokeText(c.t, W / 2, 880); x.fillStyle = '#fff'; x.fillText(c.t, W / 2, 880); x.restore(); }

// ---------- shots: draw(x, k, b) with k = time inside the beat ----------
const S = [];
// 0 HOOK (documentary): young-ish Woolworth portrait, dark grade; WORKED FOR FREE / PAID CASH FOR A SKYSCRAPER; tag; clipping "PAY $0"
S[0] = (x, k, b) => { x.fillStyle = BG; x.fillRect(0, 0, W, H);
  photo(x, IM.frank_doc, 0, 300, W, 760, lerp(1.45, 1.12, eout(k / 1.1)) - 0.08 * ss(k / b.d), 0.5, lerp(0.42, 0.3, eout(k / 1.1))); vignette(x, 0.8);
  const gr = x.createLinearGradient(0, 260, 0, 470); gr.addColorStop(0, BG); gr.addColorStop(1, 'rgba(13,15,18,0)'); x.fillStyle = gr; x.fillRect(0, 260, W, 210);
  tag(x, 'WATERTOWN, NY \u00b7 1873', 46, 82, 1);
  headline(x, [['He worked for free.', '#fff'], ['Then he paid cash', YEL], ['for a skyscraper.', YEL]], 126, 66, 1);
  const tf = WT('free', b, 0.45); clip(x, 70, 640, 300, 150, -0.05, seg(k, tf - 0.15, tf + 0.2), (x, X, Y, w, h) => { x.fillStyle = '#1d1a15'; x.font = '700 18px Mono'; x.fillText('HIS PAY', X + 20, Y + 34);
    x.font = '700 64px Serif'; x.fillText('$0', X + 20, Y + 104); x.font = '600 18px Mono'; x.fillText('for 3 months', X + 120, Y + 100); }); };
// 1 TOO GREEN (documentary): push in on the portrait, the boss's verdict as a clipping
S[1] = (x, k, b) => { x.fillStyle = BG; x.fillRect(0, 0, W, H);
  photo(x, IM.frank_doc, 0, 160, W, 900, lerp(1.25, 1.4, ss(k / b.d)), 0.5, 0.28); vignette(x, 0.85);
  tag(x, 'FRANK W. WOOLWORTH', 46, 90, seg(k, 0.05, 0.4)); tag(x, 'PHOTO: LATER IN LIFE', 46, 134, seg(k, 0.2, 0.5), 'rgba(0,0,0,.6)', '#ddd');
  const tg = WT('green', b, 0.6); clip(x, 330, 600, 320, 170, 0.05, seg(k, tg - 0.25, tg + 0.1), (x, X, Y, w, h) => { x.fillStyle = '#1d1a15'; x.font = '700 18px Mono'; x.fillText("THE BOSS'S VERDICT", X + 20, Y + 36);
    x.font = 'italic 600 44px Serif'; x.fillText('"too green"', X + 20, Y + 96); x.font = 'italic 600 30px Serif'; x.fillText('to sell', X + 20, Y + 140); }); };
// 2 THE FIVE-CENT TABLE (comic): panels slam in, burst 5c!, box A HIT
S[2] = (x, k, b) => { comicBg(x); x.save(); const zz = lerp(1, 1.12, ss(k / b.d)); x.translate(W / 2, 420); x.scale(zz, zz); x.translate(-W / 2, -420);
  panel(x, TABLE, 40, 150, 640, 520, -0.02, seg(k, 0, 0.25), 1.0, 0.5, 0.5);
  box(x, ['Then the shop tried', 'a five-cent table...'], 52, 100, 36, seg(k, 0.1, 0.35));
  const tc = WT('cents', b, 0.5); burst(x, '5\u00a2', 520, 640, 120, seg(k, tc - 0.1, tc + 0.25), YEL, RED, 96);
  x.restore(); const th = WT('was', b, 0.85); box(x, ['A hit!'], 80, 700, 84, seg(k, th - 0.15, th + 0.1), 0.03); };
// 3 HIS OWN STORE -> FAILED (comic, the dramatic turn): panel opens, then cracks grey + FAILED burst
S[3] = (x, k, b) => { comicBg(x); x.save(); const zz = lerp(1, 1.1, ss(k / b.d)); x.translate(W / 2, 420); x.scale(zz, zz); x.translate(-W / 2, -420);
  const tf = WT('failed', b, 0.9), fail = seg(k, tf - 0.1, tf + 0.15);
  panel(x, fail > 0.5 ? SHOP_SHUT : SHOP_OPEN, 40, 160, 640, 520, -0.02, seg(k, 0, 0.25), 1.0, 0.5, 0.5);
  if (IM.frank_comic) panel(x, IM.frank_comic, 470, 520, 210, 260, 0.05, seg(k, 0.2, 0.45), 1.15, 0.5, 0.3);
  box(x, ['His own', 'five-cent store'], 60, 96, 40, seg(k, 0.1, 0.35));
  if (fail > 0) { x.save(); x.globalAlpha = fail * 0.55; x.fillStyle = '#000'; x.fillRect(0, 0, W, H); x.restore(); }
  burst(x, 'FAILED!', W / 2, 680, 170, fail, RED, '#fff', 84);
  x.restore(); box(x, ['Within months'], 380, 100, 44, seg(k, tf + 0.2, tf + 0.45), 0.03, '#fff'); };
// 4 LANCASTER, $128 on day one (documentary): store photo, number counts up
S[4] = (x, k, b) => { x.fillStyle = BG; x.fillRect(0, 0, W, H);
  if (IM.store_doc) { photo(x, IM.store_doc, 0, 150, W, 760, lerp(1.05, 1.15, ss(k / b.d)), 0.5, 0.5); vignette(x, 0.75); }
  else { x.save(); x.globalAlpha = 0.35; photo(x, SHOP_OPEN, 0, 200, W, 600, lerp(1.1, 1.2, ss(k / b.d)), 0.5, 0.45); x.restore(); vignette(x, 0.9); }
  tag(x, 'LANCASTER, PA \u00b7 JUNE 1879', 46, 96, seg(k, 0, 0.35));
  headline(x, [['He tried again.', '#fff']], 140, 60, seg(k, 0.05, 0.5));
  const td = WT('first', b, 0.5), t8 = WT('dollars', b, 0.95); const kc = seg(k, td, t8);
  bigNum(x, money(128 * eout(kc)), 46, 700, 170, YEL, seg(k, td - 0.1, td + 0.2)); tag(x, 'SOLD ON DAY ONE', 50, 724, seg(k, td + 0.2, td + 0.5), RED, '#fff'); };
// 5 THE TALLEST BUILDING (documentary): the 1913 photo, tilt up, 792 FT
S[5] = (x, k, b) => { x.fillStyle = BG; x.fillRect(0, 0, W, H);
  photo(x, IM.bldg_doc, 0, 0, W, 1000, 1.15, 0.5, lerp(0.75, 0.3, ss(k / b.d))); vignette(x, 0.7);
  const g2 = x.createLinearGradient(0, 700, 0, 1000); g2.addColorStop(0, 'rgba(13,15,18,0)'); g2.addColorStop(1, BG); x.fillStyle = g2; x.fillRect(0, 700, W, 300);
  tag(x, 'NEW YORK \u00b7 1913', 46, 96, seg(k, 0, 0.35));
  const tt = WT('tallest', b, 0.5); bigNum(x, '792 FT', 46, 640, 140, YEL, seg(k, tt - 0.2, tt + 0.1)); tag(x, 'TALLEST BUILDING IN THE WORLD', 50, 664, seg(k, tt + 0.1, tt + 0.4), RED, '#fff'); };
// 6 PAID IN CASH (documentary): counter to $13,500,000, PAID IN CASH stamp, then back to the hook portrait and hold
S[6] = (x, k, b) => { x.fillStyle = BG; x.fillRect(0, 0, W, H);
  const gb = seg(k, b.d - 2.3, b.d - 1.7);
  photo(x, IM.bldg_doc, 0, 0, W, 1000, 1.2, 0.5, 0.3, 0.45 * (1 - gb)); vignette(x, 0.8);
  const tm = WT('thirteen', b, 0.3), tc = WT('cash', b, 0.9); const kc = seg(k, tm, tm + 1.2);
  if (gb < 1) { x.save(); x.globalAlpha = 1 - gb; bigNum(x, money(13500000 * eout(kc)), 40, 560, 104, YEL, seg(k, tm - 0.1, tm + 0.2)); tag(x, 'THE WHOLE BUILDING', 46, 584, seg(k, tm + 0.3, tm + 0.6), RED, '#fff');
    stamp(x, 'PAID IN CASH', seg(k, tc - 0.05, tc + 0.25), W / 2 - 40, 330, -0.1, 70, YEL); x.restore(); }
  if (gb > 0) { photo(x, IM.frank_doc, 0, 300, W, 760, 1.04, 0.5, 0.3, gb); vignette(x, 0.8 * gb);
    headline(x, [['Worked for free.', '#fff'], ['Paid cash for', YEL], ['the tallest tower.', YEL]], 110, 62, seg(k, b.d - 2.0, b.d - 1.5));
    tag(x, 'FRANK W. WOOLWORTH \u00b7 1852-1919', 46, 66, seg(k, b.d - 1.8, b.d - 1.4)); } };

// ---------- frame ----------
function beatAt(t) { for (let i = 0; i < B.length; i++) if (t < B[i].e) return i; return B.length - 1; }
window.renderAt = (t) => {
  const i = beatAt(t), b = B[i], k = t - b.s;
  g.setTransform(DPR, 0, 0, DPR, 0, 0); g.textAlign = 'left'; g.globalAlpha = 1;
  // whip between looks: the first 0.18 s of a beat slides in from the right with a white flash
  const wk = i > 0 ? seg(k, 0, 0.18) : 1;
  if (wk < 1) { g.save(); g.translate((1 - eout(wk)) * W * 0.25, 0); S[i](g, k, b); g.restore(); g.fillStyle = `rgba(255,255,255,${(1 - wk) * 0.35})`; g.fillRect(0, 0, W, H); }
  else S[i](g, k, b);
  caption(g, t);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.12; g.globalCompositeOperation = 'overlay'; g.translate(-(Math.round(t * 977) % 256), -(Math.round(t * 613) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 0.07; g.translate(-(Math.round(t * 571) % 256), -(Math.round(t * 389) % 256)); g.fillStyle = g.createPattern(GRAIN, 'repeat'); g.fillRect(0, 0, W * DPR + 256, H * DPR + 256); g.restore();
  if (t > DUR - 0.7) { g.fillStyle = `rgba(0,0,0,${seg(t, DUR - 0.7, DUR)})`; g.fillRect(0, 0, W, H); }
};
window.clipAt = () => {};
window.ready = true;
