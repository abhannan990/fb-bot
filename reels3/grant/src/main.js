// Rich or Broke reel 18 (24 Dec 2026): Ulysses S. Grant's last book. MIXED LOOK (engine from reels3/goodyear): dark documentary backbone (public-domain photos, duotone)
// + drawn comic panels for what no photo shows (the empty safe). 2D canvas 720x1280 logical, DPR from render.mjs.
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
const NAMES = ['face_doc', 'face_comic', 'porch_doc', 'steps_doc', 'wife_doc', 'paper_doc'];
const [SH, TL, IM] = await Promise.all([json('src/shots.json'), json('src/timeline.json'),
  Promise.all(NAMES.map(n => img(`assets/p_${n}.jpg`))).then(a => Object.fromEntries(NAMES.map((n, i) => [n, a[i]])))]);
for (const f of ['20px Head', '900 20px Sans', '700 20px Sans', '700 20px Mono', '600 20px Serif']) await document.fonts.load(f);
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur, ws: b.start, we: b.start + b.dur }));
// "SWINDLE!" stays on screen for a moment after the voice
for (const [i, d] of [[1, 0.4]]) { B[i].e += d; B[i].d += d; B[i + 1].s += d; B[i + 1].d -= d; }
const DUR = B[B.length - 1].e; window.DURATION = DUR;
// time of a spoken word in beat b (voice timeline), else a fraction of the beat
const WT = (w, b, f) => { const l = TL && TL.lines; if (!l) return b.d * f; for (const L of l) { if (L.start < b.ws - 0.05 || L.start >= b.we) continue; const ws = L.text.split(/\s+/); const i = ws.findIndex(x => x.toLowerCase().replace(/[^a-z0-9-]/g, '') === w); if (i >= 0) return L.start + (L.end - L.start) * i / ws.length - b.s; } return b.d * f; };

// ---------- static layers ----------
const GRAIN = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); const id = x.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();
const DOTS = (() => { const c = document.createElement('canvas'); c.width = 22; c.height = 22; const x = c.getContext('2d'); x.fillStyle = '#f7f0dc'; x.fillRect(0, 0, 22, 22); x.fillStyle = '#e4d7b4'; x.beginPath(); x.arc(11, 11, 6.2, 0, 7); x.fill(); return c; })();

// ---------- drawn comic art (illustrations) ----------
const art = f => { const c = document.createElement('canvas'); c.width = 760; c.height = 620; const x = c.getContext('2d'); x.lineJoin = x.lineCap = 'round'; f(x); x.lineWidth = 9; x.strokeStyle = INK; x.strokeRect(4, 4, 752, 612); return c; };
// the bank's safe: coins drop in through the top (c 0..1), the door swings open on "swindle" (o 0..1): nothing inside but a cobweb and an IOU
function safeScene(x, c, o, t) { x.fillStyle = '#2f6f73'; x.fillRect(0, 0, 760, 620); x.fillStyle = '#3a7f83'; for (let i = 0; i < 10; i++) x.fillRect(i * 80, 0, 8, 520); x.fillStyle = '#6a4526'; x.fillRect(0, 520, 760, 100);
  x.strokeStyle = INK; x.lineWidth = 8; x.beginPath(); x.moveTo(0, 520); x.lineTo(760, 520); x.stroke();
  x.fillStyle = '#f3e6c0'; x.fillRect(170, 26, 420, 74); x.strokeRect(170, 26, 420, 74); x.fillStyle = INK; x.font = '46px Head'; x.textAlign = 'center'; x.fillText('GRANT & WARD', 380, 80);
  x.fillStyle = '#4a525c'; x.fillRect(205, 190, 350, 330); x.strokeRect(205, 190, 350, 330); x.fillRect(225, 520, 50, 30); x.strokeRect(225, 520, 50, 30); x.fillRect(485, 520, 50, 30); x.strokeRect(485, 520, 50, 30);
  x.fillStyle = '#14171b'; x.fillRect(240, 225, 280, 260); x.strokeRect(240, 225, 280, 260);
  if (o > 0) { x.strokeStyle = '#cfd6dc'; x.lineWidth = 3; for (let i = 0; i < 5; i++) { const a = i / 4 * Math.PI / 2; x.beginPath(); x.moveTo(246, 231); x.lineTo(246 + Math.cos(a) * 105, 231 + Math.sin(a) * 105); x.stroke(); } for (const r of [40, 70, 98]) { x.beginPath(); x.arc(246, 231, r, 0, Math.PI / 2); x.stroke(); }
    x.save(); x.translate(400, 436); x.rotate(-0.12); x.fillStyle = '#f3e6c0'; x.fillRect(-62, -36, 124, 72); x.strokeStyle = INK; x.lineWidth = 5; x.strokeRect(-62, -36, 124, 72); x.fillStyle = INK; x.font = '44px Head'; x.fillText('I.O.U.', 0, 16); x.restore(); }
  const w = 280 * Math.cos(o * 1.9), X0 = 240; x.strokeStyle = INK; x.lineWidth = 8; x.fillStyle = o > 0.55 ? '#59626d' : '#6b7682'; const sk = Math.sin(o * 1.9) * 34; x.beginPath(); x.moveTo(X0, 225); x.lineTo(X0 + w, 225 - sk); x.lineTo(X0 + w, 485 + sk); x.lineTo(X0, 485); x.closePath(); x.fill(); x.stroke();
  if (o < 0.5) { const f = Math.cos(o * 1.9), cx = X0 + 150 * f; x.save(); x.translate(cx, 355); x.scale(f, 1); x.fillStyle = '#d9b45a'; x.beginPath(); x.arc(0, 0, 52, 0, 7); x.fill(); x.stroke(); x.rotate(t * 1.5); for (let i = 0; i < 4; i++) { x.rotate(Math.PI / 2); x.beginPath(); x.moveTo(0, 0); x.lineTo(74, 0); x.stroke(); } x.restore(); }
  for (let i = 0; i < 9; i++) { const k = clamp(c * 1.9 - i * 0.1); if (k <= 0 || k >= 1) continue; const cx = 380 + Math.sin(i * 2.4) * 60 * (1 - k), cy = lerp(100, 186, k * k); x.fillStyle = '#ffc928'; x.lineWidth = 5; x.beginPath(); x.ellipse(cx, cy, 26, 26 * Math.abs(Math.cos(t * 9 + i)) + 5, 0, 0, 7); x.fill(); x.stroke(); }
  x.textAlign = 'left'; }
const SC = document.createElement('canvas'); SC.width = 760; SC.height = 620; const sx = SC.getContext('2d');
const scene = f => { sx.setTransform(1, 0, 0, 1, 0, 0); sx.globalAlpha = 1; sx.lineJoin = sx.lineCap = 'round'; f(sx); return SC; };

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
function stamp(x, s, k, X, Y, rot = -0.12, size = 58, col = RED, fill = '') { if (k <= 0) return; x.save(); x.globalAlpha = clamp(k * 2) * 0.95; x.translate(X, Y); x.rotate(rot); const sc = lerp(1.4, 1, eout(k)); x.scale(sc, sc);
  x.font = `${size}px Head`; const sw = x.measureText(s).width + 50, sh = size * 1.45; x.strokeStyle = col; x.lineWidth = 7; if (fill) { x.fillStyle = fill; x.fillRect(-sw / 2, -sh / 2, sw, sh); } x.strokeRect(-sw / 2, -sh / 2, sw, sh); x.fillStyle = col; x.textAlign = 'center'; x.fillText(s, 0, size * 0.36); x.restore(); }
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
const base = x => { x.fillStyle = BG; x.fillRect(0, 0, W, H); };
const topFade = (x, y, h) => { const gr = x.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, BG); gr.addColorStop(1, 'rgba(13,15,18,0)'); x.fillStyle = gr; x.fillRect(0, y, W, h); };
const botFade = (x, y, h) => { const gr = x.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, 'rgba(13,15,18,0)'); gr.addColorStop(1, BG); x.fillStyle = gr; x.fillRect(0, y, W, h); };
const zoom = (x, a, b, k) => { const z = lerp(a, b, ss(k)); x.translate(W / 2, 420); x.scale(z, z); x.translate(-W / 2, -420); };
// 0 HOOK (documentary): the president's portrait, fast pull-out; the paradox in words from frame 1
S[0] = (x, k, b) => { base(x); const tm = WT('down', b, 0.7); if (k < tm) photo(x, IM.face_doc, 0, 300, W, 780, lerp(1.7, 1.2, eout(k / 1.1)) - 0.08 * ss(k / b.d), 0.5, 0.28); else photo(x, IM.face_doc, 0, 300, W, 780, lerp(1.85, 2.0, (k - tm) / (b.d - tm)), 0.52, 0.25); vignette(x, 0.7); topFade(x, 295, 150); botFade(x, 900, 180);
  tag(x, 'ULYSSES S. GRANT \u00b7 18TH PRESIDENT', 46, 72, 1); headline(x, [['He had $80 left.', '#fff'], ['His last book', YEL], ['earned $450,000.', YEL]], 116, 68, 1);
  stamp(x, 'DOWN TO $80', seg(k, tm + 0.35, tm + 0.6), W / 2 - 20, 780, -0.05, 72, YEL, 'rgba(13,15,18,.88)'); };
// 1 THE SWINDLE (comic, the turn): money goes in, the door swings open, nothing there
S[1] = (x, k, b) => { comicBg(x); x.save(); zoom(x, 1, 1.1, k / b.d); const ts = WT('swindle', b, 0.85), o = ss(seg(k, ts - 0.35, ts + 0.1));
  if (k > ts && k < ts + 0.25) x.translate(Math.sin(k * 90) * 6 * (1 - (k - ts) / 0.25), 0);
  panel(x, scene(c => safeScene(c, seg(k, 0.4, 2.4), o, k)), 40, 170, 640, 520, 0.012, seg(k, 0, 0.25), 1.0, 0.5, 0.5);
  if (IM.face_comic) panel(x, IM.face_comic, 480, 590, 190, 225, 0.05, seg(k, 0.25, 0.5), 1.15, 0.5, 0.2);
  box(x, ['His money went', 'to a banker'], 58, 84, 42, seg(k, 0.1, 0.35)); x.restore(); burst(x, 'SWINDLE!', 235, 672, 150, seg(k, ts, ts + 0.2), RED, '#fff', 66); };
// 2 THE ILLNESS (documentary): 1885, Grant in a blanket on the porch steps
S[2] = (x, k, b) => { base(x); photo(x, IM.steps_doc, 0, 190, W, 880, lerp(2.05, 2.35, ss(k / b.d)), 0.375, 0.34); vignette(x, 0.8); topFade(x, 185, 130); botFade(x, 880, 190);
  const tc = WT('throat', b, 0.5), tn = WT('could', b, 0.75); headline(x, [['Then:', '#fff'], ['throat cancer.', YEL]], 60, 72, seg(k, tc - 0.15, tc + 0.3)); if (k < tc - 0.15) tag(x, 'MOUNT McGREGOR, NEW YORK \u00b7 1885', 46, 120, seg(k, 0, 0.35));
  stamp(x, 'NO CURE', seg(k, tn - 0.1, tn + 0.1), W / 2 - 150, 775, -0.07, 80, RED, 'rgba(13,15,18,.9)'); };
// 3 THE FAMILY (documentary): the same photo opens out to everyone; then the pen starts writing
S[3] = (x, k, b) => { base(x); const tp = WT('picked', b, 0.7); photo(x, IM.steps_doc, 0, 190, W, 880, lerp(1.75, 1.0, eout(k / 1.6)), lerp(0.375, 0.42, k / b.d), 0.45); vignette(x, 0.75); topFade(x, 185, 130); botFade(x, 880, 190);
  headline(x, [['His family: left with', '#fff'], ['almost nothing.', YEL]], 66, 64, seg(k, 0.1, 0.6)); tag(x, 'HIS REAL FAMILY, 1885', 46, 214, seg(k, 0.5, 0.9));
  clip(x, 70, 560, 560, 230, -0.03, seg(k, tp - 0.25, tp + 0.05), (x, X, Y, w) => { x.fillStyle = '#1d1a15'; const sz = 64; x.font = `italic 600 ${sz}px Serif`; const L = ['Personal Memoirs', 'of U. S. Grant'], q = seg(k, tp, tp + 1.0) * 2; let nx = X + 36, ny = Y + 90;
    L.forEach((l, i) => { const r = clamp(q - i), lw = x.measureText(l).width; x.save(); x.beginPath(); x.rect(X + 30, Y + 30 + i * 84, lw * r + 6, 86); x.clip(); x.fillText(l, X + 36, Y + 92 + i * 84); x.restore(); if (r > 0) { nx = X + 36 + lw * r; ny = Y + 88 + i * 84 + Math.sin(k * 40) * 5; } });
    x.save(); x.translate(nx, ny); x.rotate(0.62); x.fillStyle = '#2a2622'; x.beginPath(); x.moveTo(0, 0); x.lineTo(-9, -36); x.lineTo(9, -36); x.closePath(); x.fill(); x.fillStyle = '#7a3a24'; x.fillRect(-8, -190, 16, 156); x.fillStyle = '#d9b45a'; x.fillRect(-10, -46, 20, 12); x.restore(); }); };
// 4 TEN THOUSAND WORDS (documentary): Grant at his desk, pages pile up, the counter runs
S[4] = (x, k, b) => { base(x); photo(x, IM.paper_doc, 0, 170, W, 895, lerp(1.35, 1.6, ss(k / b.d)), 0.5, 0.43); vignette(x, 0.85); topFade(x, 165, 130); botFade(x, 880, 190); const t0 = WT('ten', b, 0.6);
  headline(x, [['He wrote through', '#fff'], ['terrible pain.', YEL]], 66, 68, seg(k, 0.1, 0.6));
  for (let i = 0; i < 9; i++) { const kk = eout(seg(k, t0 - 0.6 + i * 0.13, t0 - 0.35 + i * 0.13)); if (kk <= 0) continue; x.save(); x.globalAlpha = clamp(kk * 3); x.translate(360 + Math.sin(i * 2.1) * 34 + (1 - kk) * 420, 775 - i * 8); x.rotate(Math.sin(i * 3.3) * 0.1); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 16; x.shadowOffsetY = 6; x.fillStyle = '#efe8d6'; x.fillRect(-250, -120, 500, 240); x.shadowColor = 'transparent'; x.strokeStyle = 'rgba(40,34,28,.35)'; x.lineWidth = 3; for (let j = 0; j < 7; j++) { x.beginPath(); for (let q = 0; q <= 44; q++) { const px = -220 + q * 10, py = -90 + j * 30 + Math.sin(q * 1.9 + j * 5 + i) * 4; q ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); } x.restore(); }
  stamp(x, Math.round(10000 * eout(seg(k, t0, t0 + 0.8))).toLocaleString('en-US') + ' WORDS', seg(k, t0 - 0.05, t0 + 0.15), W / 2, 690, -0.03, 88, YEL, 'rgba(13,15,18,.92)'); tag(x, 'UP TO, IN ONE DAY', 226, 775, seg(k, t0 + 0.6, t0 + 0.9), RED, '#fff'); };
// 5 THE LAST PHOTOGRAPH (documentary): four days before he died, quiet push-in
S[5] = (x, k, b) => { base(x); const t7 = WT('seven', b, 0.55); photo(x, IM.porch_doc, 0, 190, W, 880, lerp(1.0, 1.42, ss(k / b.d)), 0.7, 0.34); vignette(x, 0.75); topFade(x, 185, 130); botFade(x, 880, 190);
  headline(x, [['He finished the book.', '#fff'], ...(k > t7 - 0.1 ? [['7 days later, he died.', YEL]] : [])], 66, 64, k > t7 - 0.1 ? 0.62 + seg(k, t7 - 0.1, t7 + 0.4) * 0.38 : seg(k, 0, 0.4)); tag(x, 'HIS LAST PHOTO \u00b7 JULY 1885', 46, 214, seg(k, 0.3, 0.7)); };
// 6 THE PAYOFF (documentary): Grant with his wife; copies, then the money; back to the portrait and hold
S[6] = (x, k, b) => { base(x); const gb = seg(k, b.d - 2.0, b.d - 1.5), t3 = WT('three', b, 0.15), tw = WT('wife', b, 0.45), tf = WT('four', b, 0.6);
  photo(x, IM.wife_doc, 0, 190, W, 880, lerp(1.0, 1.35, ss(k / b.d)), k < tw ? 0.4 : lerp(0.4, 0.8, ss((k - tw) / 1.2)), 0.6, 1 - gb); vignette(x, 0.8); topFade(x, 185, 130); botFade(x, 880, 190);
  if (gb < 1) { x.save(); x.globalAlpha = 1 - gb; if (k < tw - 0.1) { tag(x, 'SOLD', 46, 86, seg(k, 0, 0.3), RED, '#fff'); bigNum(x, Math.round(300000 * eout(seg(k, t3, t3 + 0.8))).toLocaleString('en-US') + '+', 46, 262, 130, '#fff', seg(k, t3 - 0.1, t3 + 0.2)); } else { tag(x, 'PAID TO HIS WIFE, JULIA', 46, 86, seg(k, tw - 0.1, tw + 0.2)); bigNum(x, money(450000 * eout(seg(k, tf, tf + 1.0))), 46, 262, 150, YEL, seg(k, tf - 0.1, tf + 0.2)); } x.restore(); }
  if (gb > 0) { photo(x, IM.face_doc, 0, 300, W, 780, 1.16, 0.5, 0.28, gb); vignette(x, 0.7 * gb); topFade(x, 295, 150); botFade(x, 900, 180); x.save(); x.globalAlpha = gb; x.fillStyle = BG; x.fillRect(0, 0, W, 296); x.restore(); headline(x, [['His last book', '#fff'], ['saved his family.', YEL]], 116, 72, seg(k, b.d - 1.75, b.d - 1.3)); tag(x, 'ULYSSES S. GRANT \u00b7 1822-1885', 46, 72, seg(k, b.d - 1.6, b.d - 1.3)); } };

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
