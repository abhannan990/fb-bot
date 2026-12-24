// Rich or Broke reel 17 (24 Dec 2026): Charles Goodyear. MIXED LOOK (engine from reels3/wool): dark documentary backbone (public-domain photos, duotone)
// + drawn comic panels for what no photo shows (the melting boot, the hot stove). 2D canvas 720x1280 logical, DPR from render.mjs.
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
const NAMES = ['man_doc', 'man_comic', 'paint_doc', 'plant_doc'];
const [SH, TL, IM] = await Promise.all([json('src/shots.json'), json('src/timeline.json'),
  Promise.all(NAMES.map(n => img(`assets/p_${n}.jpg`))).then(a => Object.fromEntries(NAMES.map((n, i) => [n, a[i]])))]);
for (const f of ['20px Head', '900 20px Sans', '700 20px Sans', '700 20px Mono', '600 20px Serif']) await document.fonts.load(f);
const B = SH.beats.map(b => ({ s: b.start, d: b.dur, e: b.start + b.dur, ws: b.start, we: b.start + b.dur }));
// the punch lines "$5" and "DIDN'T MELT!" stay on screen for a moment after the voice (J-cut)
for (const [i, d] of [[3, 0.35], [4, 0.45]]) { B[i].e += d; B[i].d += d; B[i + 1].s += d; B[i + 1].d -= d; }
const DUR = B[B.length - 1].e; window.DURATION = DUR;
// time of a spoken word in beat b (voice timeline), else a fraction of the beat
const WT = (w, b, f) => { const l = TL && TL.lines; if (!l) return b.d * f; for (const L of l) { if (L.start < b.ws - 0.05 || L.start >= b.we) continue; const ws = L.text.split(/\s+/); const i = ws.findIndex(x => x.toLowerCase().replace(/[^a-z0-9-]/g, '') === w); if (i >= 0) return L.start + (L.end - L.start) * i / ws.length - b.s; } return b.d * f; };

// ---------- static layers ----------
const GRAIN = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); const id = x.createImageData(256, 256);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; })();
const DOTS = (() => { const c = document.createElement('canvas'); c.width = 22; c.height = 22; const x = c.getContext('2d'); x.fillStyle = '#f7f0dc'; x.fillRect(0, 0, 22, 22); x.fillStyle = '#e4d7b4'; x.beginPath(); x.arc(11, 11, 6.2, 0, 7); x.fill(); return c; })();

// ---------- drawn comic art (illustrations) ----------
const art = f => { const c = document.createElement('canvas'); c.width = 760; c.height = 620; const x = c.getContext('2d'); x.lineJoin = x.lineCap = 'round'; f(x); x.lineWidth = 9; x.strokeStyle = INK; x.strokeRect(4, 4, 752, 612); return c; };
// a rubber boot in the sun; m = 0 firm .. 1 melted into sticky gum
function bootScene(x, m, t) { x.fillStyle = '#ffd36a'; x.fillRect(0, 0, 760, 620); x.fillStyle = '#ffe9a8'; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283 + t * 0.15; x.beginPath(); x.moveTo(620, 120); x.arc(620, 120, 900, a, a + 0.26); x.closePath(); x.fill(); }
  x.fillStyle = '#ff7a2a'; x.strokeStyle = INK; x.lineWidth = 7; x.beginPath(); x.arc(620, 120, 70, 0, 7); x.fill(); x.stroke();
  x.fillStyle = '#a8743a'; x.fillRect(0, 500, 760, 120); x.beginPath(); x.moveTo(0, 500); x.lineTo(760, 500); x.stroke();
  x.save(); x.translate(-90, 0); const sag = m * 150, w = m * 60, B0 = 520; x.fillStyle = '#3a3430'; x.lineWidth = 8;
  if (m > 0.02) { x.beginPath(); x.ellipse(340, B0 + 6, 170 + 170 * m, 16 + 34 * m, 0, 0, 7); x.fill(); x.stroke(); }
  x.beginPath(); x.moveTo(210 - w * 0.4, 150 + sag); x.bezierCurveTo(205 - w, 280 + sag * 0.7, 200 - w, 400, 190 - w, B0); x.lineTo(520 + w, B0); x.bezierCurveTo(540 + w, 440 + sag * 0.3, 470 + w * 0.5, 400 + sag * 0.35, 385 + w * 0.4, 385 + sag * 0.35); x.bezierCurveTo(365 + w * 0.3, 300 + sag * 0.6, 370 + w * 0.2, 230 + sag, 365 + w * 0.4, 150 + sag); x.closePath(); x.fill(); x.stroke();
  x.fillStyle = '#5a524c'; x.beginPath(); x.ellipse(288, 150 + sag, 78 + w * 0.4, 20, 0, 0, 7); x.fill(); x.stroke();
  x.strokeStyle = '#8a8078'; x.lineWidth = 9; x.beginPath(); x.moveTo(238 - w * 0.5, 215 + sag * 0.9); x.quadraticCurveTo(228 - w * 0.7, 330 + sag * 0.5, 225 - w * 0.7, 430 + sag * 0.2); x.stroke();
  x.strokeStyle = INK; x.lineWidth = 6; x.fillStyle = '#3a3430'; for (let i = 0; i < 5; i++) { const xx = 225 + i * 62, len = clamp(m * 1.6 - i * 0.12) * (40 + 18 * Math.sin(i * 2.3)); if (len > 4) { x.beginPath(); x.moveTo(xx - 12, 400 + sag * 0.3); x.lineTo(xx - 8, 400 + sag * 0.3 + len); x.arc(xx, 400 + sag * 0.3 + len, 9, 3.14, 0, true); x.lineTo(xx + 12, 400 + sag * 0.3); x.fill(); } } x.restore(); }
// a pot-bellied stove; the lump falls on the top (k = fall 0..1), then sits there, charred at the edge but whole; f = glow
function stoveScene(x, k, f, t) { x.fillStyle = '#6a4a78'; x.fillRect(0, 0, 760, 620); x.fillStyle = '#7a5888'; for (let i = 0; i < 10; i++) x.fillRect(i * 80, 0, 6, 520); x.fillStyle = '#5a3a24'; x.fillRect(0, 520, 760, 100);
  x.strokeStyle = INK; x.lineWidth = 8; x.beginPath(); x.moveTo(0, 520); x.lineTo(760, 520); x.stroke();
  x.fillStyle = '#4a4e56'; x.fillRect(500, 0, 70, 300); x.strokeRect(500, -10, 70, 310);                                   // chimney pipe
  x.fillStyle = '#33363c'; x.beginPath(); x.moveTo(230, 300); x.bezierCurveTo(150, 380, 170, 480, 250, 530); x.lineTo(510, 530); x.bezierCurveTo(590, 480, 610, 380, 530, 300); x.closePath(); x.fill(); x.stroke();
  x.fillRect(255, 530, 34, 50); x.strokeRect(255, 530, 34, 50); x.fillRect(470, 530, 34, 50); x.strokeRect(470, 530, 34, 50);
  const gl = 0.75 + 0.25 * Math.sin(t * 13) * Math.sin(t * 7.1); x.fillStyle = `rgba(255,${Math.round(110 + 50 * gl)},30,1)`; x.fillRect(310, 385, 140, 90); x.strokeRect(310, 385, 140, 90); x.lineWidth = 6; for (let i = 1; i < 4; i++) { x.beginPath(); x.moveTo(310 + i * 35, 385); x.lineTo(310 + i * 35, 475); x.stroke(); }
  x.lineWidth = 8; x.fillStyle = `rgb(${Math.round(150 + 80 * gl)},60,40)`; x.beginPath(); x.ellipse(380, 298, 190, 28, 0, 0, 7); x.fill(); x.stroke();   // red-hot top
  const y = lerp(-60, 268, k * k), sq = k >= 1 ? 0.85 : 1.1; x.fillStyle = '#8a6a3a'; x.beginPath(); x.ellipse(350, y, 74, 34 * sq, 0, 0, 7); x.fill(); x.stroke();
  if (f > 0) { x.globalAlpha = f; x.fillStyle = '#2a2420'; x.beginPath(); x.ellipse(350, y + 14, 70, 18, 0, 0, 3.14); x.fill(); x.globalAlpha = 1; x.strokeStyle = '#fff6d0'; x.lineWidth = 7; for (let i = 0; i < 4; i++) { const px = 280 + i * 46, r = (t * 0.9 + i * 0.27) % 1; x.globalAlpha = f * (1 - r); x.beginPath(); x.moveTo(px, 225 - r * 90); x.bezierCurveTo(px + 20, 205 - r * 90, px - 20, 185 - r * 90, px, 160 - r * 90); x.stroke(); } x.globalAlpha = 1; } }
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
// 0 HOOK (documentary): the 1850s portrait, fast push-out; the paradox in words from frame 1; stamp on "debt"
S[0] = (x, k, b) => { base(x); const tm = WT('man', b, 0.45); if (k < tm) photo(x, IM.man_doc, 0, 290, W, 790, lerp(1.6, 1.14, eout(k / 1.1)) - 0.06 * ss(k / b.d), 0.5, 0.36); else photo(x, IM.man_doc, 0, 290, W, 790, lerp(1.75, 1.95, (k - tm) / (b.d - tm)), 0.5, 0.33); vignette(x, 0.75); topFade(x, 285, 170); botFade(x, 900, 180);
  tag(x, 'CHARLES GOODYEAR \u00b7 1800-1860', 46, 72, 1); headline(x, [['His name is on', '#fff'], ['millions of tires.', '#fff'], ['He died broke.', YEL]], 116, 68, 1);
  const td = WT('two', b, 0.7); stamp(x, '$200,000 IN DEBT', seg(k, td - 0.05, td + 0.2), W / 2 - 20, 760, -0.05, 62, YEL, 'rgba(13,15,18,.88)'); };
// 1 STICKY GUM (comic): the boot melts in the sun
S[1] = (x, k, b) => { comicBg(x); x.save(); zoom(x, 1, 1.08, k / b.d); const ts = WT('summer', b, 0.45), tg = WT('sticky', b, 0.8);
  panel(x, scene(c => bootScene(c, ss(seg(k, ts - 0.1, tg + 0.5)), k)), 40, 160, 640, 520, -0.02, seg(k, 0, 0.25), 1.0, 0.5, 0.5);
  if (IM.man_comic) panel(x, IM.man_comic, 490, 590, 190, 225, 0.05, seg(k, 0.25, 0.5), 1.1, 0.5, 0.3);
  box(x, ['Obsessed with', 'rubber'], 58, 96, 42, seg(k, 0.1, 0.35)); x.restore(); burst(x, 'STICKY!', 250, 690, 150, seg(k, tg - 0.1, tg + 0.2), RED, '#fff', 70); };
// 2 JAIL (documentary): bars drop over the portrait, stamp
S[2] = (x, k, b) => { base(x); photo(x, IM.man_doc, 0, 170, W, 900, lerp(1.25, 1.42, ss(k / b.d)), 0.5, 0.32); vignette(x, 0.85); topFade(x, 165, 120); botFade(x, 900, 170);
  const tj = WT('jailed', b, 0.2), d = eout(seg(k, tj - 0.25, tj + 0.1)); x.save(); x.beginPath(); x.rect(0, 170, W, 900); x.clip(); x.shadowColor = 'rgba(0,0,0,.7)'; x.shadowBlur = 18; x.shadowOffsetX = 8;
  for (let i = 0; i < 6; i++) { const X = 40 + i * 122, gr = x.createLinearGradient(X, 0, X + 30, 0); gr.addColorStop(0, '#14171b'); gr.addColorStop(0.35, '#6b737c'); gr.addColorStop(1, '#0d0f12'); x.fillStyle = gr; x.fillRect(X, 170 - (1 - d) * 920, 30, 900); } x.restore();
  headline(x, [['Jailed', '#fff'], ['for his debts.', YEL]], 70, 66, seg(k, tj - 0.1, tj + 0.4));
  const tc = WT('experimenting', b, 0.7); clip(x, 330, 590, 330, 150, 0.05, seg(k, tc - 0.1, tc + 0.25), (x, X, Y) => { x.fillStyle = '#1d1a15'; x.font = '700 18px Mono'; x.fillText('IN HIS CELL', X + 20, Y + 36); x.font = 'italic 600 38px Serif'; x.fillText('more rubber', X + 20, Y + 88); x.fillText('experiments', X + 20, Y + 128); }); };
// 3 THE SCHOOLBOOKS (documentary): a stack of books, price tag $5
S[3] = (x, k, b) => { base(x); photo(x, IM.paint_doc, 0, 150, W, 930, lerp(1.5, 1.62, ss(k / b.d)), 0.55, 0.12, 0.32); vignette(x, 0.9);
  headline(x, [["He sold his children's", '#fff'], ['schoolbooks.', YEL]], 90, 62, seg(k, 0, 0.45));
  const cols = [['#7a2e24', 'READER'], ['#2c4a5e', 'ARITHMETIC'], ['#5e5a2c', 'SPELLER'], ['#4a2c4e', 'GEOGRAPHY']], tb = WT('sold', b, 0.3), t5 = WT('five', b, 0.75), gone = eout(seg(k, t5 - 0.05, t5 + 0.6));
  cols.forEach(([c, s], i) => { const kk = seg(k, tb - 0.3 + i * 0.13, tb + i * 0.13), y = 690 - i * 72 - (1 - eout(kk)) * 200, X = 110 + [0, 16, -10, 12][i]; if (kk <= 0) return; x.save(); x.globalAlpha = clamp(kk * 3); x.translate(X, y); x.rotate([0, 0.01, -0.015, 0.02][i]);
    x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 20; x.shadowOffsetY = 10; x.fillStyle = '#e9dfc6'; x.fillRect(8, 6, 452, 58); x.shadowColor = 'transparent'; x.fillStyle = c; x.fillRect(0, 0, 440, 68); x.fillStyle = '#d9b45a'; x.fillRect(24, 0, 7, 68); x.fillRect(406, 0, 7, 68); x.font = '600 34px Serif'; x.textAlign = 'center'; x.fillText(s, 218, 46); x.restore(); });
  stamp(x, 'SOLD: $5', seg(k, t5 - 0.05, t5 + 0.2), W / 2 - 40, 600, -0.08, 100, YEL, 'rgba(13,15,18,.92)'); };
// 4 THE HOT STOVE (comic, the turn): the lump falls, sizzles, does not melt
S[4] = (x, k, b) => { comicBg(x); x.save(); zoom(x, 1, 1.12, k / b.d); const tl = WT('landed', b, 0.55), tn = WT('not', b, 0.9), fall = seg(k, tl - 0.35, tl);
  if (k > tl && k < tl + 0.25) x.translate(Math.sin(k * 90) * 6 * (1 - (k - tl) / 0.25), Math.cos(k * 70) * 5 * (1 - (k - tl) / 0.25));
  panel(x, scene(c => stoveScene(c, fall, seg(k, tl, tl + 0.5), k)), 40, 160, 640, 520, 0.015, seg(k, 0, 0.25), 1.0, 0.5, 0.5);
  box(x, ['1839'], 58, 100, 56, seg(k, 0.1, 0.35)); x.restore();
  if (k < tn - 0.15) burst(x, 'TSSS!', 540, 700, 110, seg(k, tl, tl + 0.2), YEL, RED, 60); else burst(x, "DIDN'T MELT!", W / 2 - 30, 665, 185, seg(k, tn - 0.15, tn + 0.1), RED, '#fff', 74); };
// 5 THE PATENT (documentary): painted portrait, patent card, COPIED stamps
S[5] = (x, k, b) => { base(x); const tw = WT('spent', b, 0.5); photo(x, IM.paint_doc, 0, 150, W, 930, k < tw ? lerp(1.1, 1.2, k / tw) : lerp(1.6, 1.72, (k - tw) / (b.d - tw)), k < tw ? 0.5 : 0.56, k < tw ? 0.2 : 0.17); vignette(x, 0.85); topFade(x, 145, 130); botFade(x, 900, 180);
  headline(x, [['He cracked it.', YEL]], 90, 72, seg(k, 0.05, 0.5)); tag(x, 'U.S. PATENT 3,633 \u00b7 1844', 46, 186, seg(k, 0.4, 0.8));
  const tc = WT('fighting', b, 0.65); [[190, 560, -0.12], [500, 660, 0.08], [250, 760, 0.03]].forEach(([X, Y, r], i) => stamp(x, 'COPIED', seg(k, tc + i * 0.28, tc + i * 0.28 + 0.2), X, Y, r, 66, RED)); };
// 6 BORROWED NAME (documentary): the Akron plant, 38 years later; back to the portrait and hold
S[6] = (x, k, b) => { base(x); const gb = seg(k, b.d - 2.2, b.d - 1.7), t8 = WT('thirty', b, 0.3);
  photo(x, IM.plant_doc, 0, 190, W, 800, 1.05, lerp(0.35, 0.62, ss(k / b.d)), 0.5, 1 - gb); for (const [a, c] of [[0, 170], [W, W - 170]]) { const v = x.createLinearGradient(a, 0, c, 0); v.addColorStop(0, 'rgba(10,11,13,.96)'); v.addColorStop(.3, 'rgba(10,11,13,.8)'); v.addColorStop(1, 'rgba(10,11,13,0)'); x.fillStyle = v; x.fillRect(Math.min(a, c), 0, 170, 1090); } vignette(x, 0.7); topFade(x, 185, 130); botFade(x, 860, 140);
  if (gb < 1) { x.save(); x.globalAlpha = 1 - gb; tag(x, 'GOODYEAR TIRE & RUBBER \u00b7 FOUNDED 1898', 46, 96, seg(k, 0, 0.4)); bigNum(x, Math.round(38 * eout(seg(k, t8, t8 + 0.7))) + ' YEARS', 46, 660, 140, YEL, seg(k, t8 - 0.1, t8 + 0.2)); tag(x, 'AFTER HE DIED', 50, 686, seg(k, t8 + 0.3, t8 + 0.6), RED, '#fff'); x.restore(); }
  if (gb > 0) { photo(x, IM.man_doc, 0, 290, W, 790, 1.06, 0.5, 0.36, gb); vignette(x, 0.75 * gb); topFade(x, 285, 170); botFade(x, 900, 180); headline(x, [['They only', '#fff'], ['borrowed his name.', YEL]], 116, 68, seg(k, b.d - 1.95, b.d - 1.5)); tag(x, 'CHARLES GOODYEAR \u00b7 1800-1860', 46, 72, seg(k, b.d - 1.8, b.d - 1.5)); } };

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
