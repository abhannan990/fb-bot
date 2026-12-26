// Rich or Broke reel 33 (26 Dec 2026): Ida and Isidor Straus on the Titanic. Look: THE RISING WATER.
// Real photos fill the screen. Real-looking sea water stands in front of them and climbs from scene to scene; the picture tilts like the deck, the water stays level. A wave washes one photo away and leaves the next.
const W = 720, H = 1280, DPR = window.devicePixelRatio || 1;
const cv = document.getElementById('c'); cv.width = W * DPR; cv.height = H * DPR; const g = cv.getContext('2d');
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ss = x => { x = clamp(x); return x * x * (3 - 2 * x); }, eout = x => 1 - Math.pow(1 - clamp(x), 3), lerp = (a, b, k) => a + (b - a) * k, seg = (t, a, b) => clamp((t - a) / (b - a));
const img = s => new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = s; }), json = s => fetch(s).then(r => r.json());
const NM = ['couple','ship','boat','sink'];
const [SH, TL, ...IMS] = await Promise.all([json('src/shots.json'), json('src/timeline.json'), ...NM.map(n => img('assets/' + n + '.jpg'))]); const IM = Object.fromEntries(NM.map((n, i) => [n, IMS[i]]));
await document.fonts.load('900 52px Sans', 'A$4'); await document.fonts.load('600 90px Play', 'A$4');
const B = SH.beats.map(b => b.start), D = SH.beats.map(b => b.dur), END = B.at(-1) + D.at(-1); window.DURATION = END;
const val = w => Array.isArray(w) ? w : Object.values(w), cl = s => s.toLowerCase().replace(/[^a-z0-9-]/g, '');
const T = (i, w, f = 0.3, n = 0) => { const k = (TL.lines[i].words || []).filter(x => cl(val(x)[0]).replace(/s$/, '') === w.replace(/s$/, ''))[n]; return k ? val(k)[1] : B[i] + D[i] * f; };
const rnd = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
const CREAM = '#f4efe4', GOLD = '#f3c566', ICE = '#a9dcf2';
const mk = () => { const c = document.createElement('canvas'); c.width = W * DPR; c.height = H * DPR; return c; };
const cA = mk(), x = cA.getContext('2d');
// a photo fills the frame; the point (fx, fy) of the photo lands on (360, cy); r = tilt
function photo(n, z, fx, fy, cy = 520, r = 0, a = 1) { const im = IM[n]; if (!im || a <= 0) return; const c = Math.abs(Math.cos(r)), q = Math.abs(Math.sin(r)), nw = W * c + H * q, nh = H * c + W * q, s = Math.max(nw / im.width, nh / im.height) * z, w = im.width * s, h = im.height * s;
  x.save(); x.globalAlpha *= a; x.translate(360, 640); x.rotate(r); const X = clamp(-fx * w, nw / 2 - w, -nw / 2), Y = clamp(cy - 640 - fy * h, nh / 2 - h, -nh / 2); x.drawImage(im, X, Y, w, h); x.restore(); }
// ---------- the water ----------
const gc = mk(), gl = gc.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
const VS = `#version 300 es
in vec2 p; out vec2 u; void main(){ u = p * .5 + .5; gl_Position = vec4(p, 0., 1.); }`, FS = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D m; uniform float t, lv, tb, wm, sh; // level y, turbulence, warm light, sharpen
float R2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float N(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(R2(i), R2(i + vec2(1, 0)), f.x), mix(R2(i + vec2(0, 1)), R2(i + vec2(1, 1)), f.x), f.y); }
float F(vec2 p){ return N(p) * .55 + N(p * 2.1 + 7.) * .3 + N(p * 4.3 + 3.) * .15; }
vec3 pic(vec2 S){ vec2 T = clamp(S / vec2(720., 1280.), .001, .999), e = .9 / vec2(720., 1280.); vec3 c = texture(m, T).rgb; vec3 b = .25 * (texture(m, T + vec2(e.x, 0.)).rgb + texture(m, T - vec2(e.x, 0.)).rgb + texture(m, T + vec2(0., e.y)).rgb + texture(m, T - vec2(0., e.y)).rgb); return clamp(c + (c - b) * sh, 0., 1.); }
vec3 grade(vec3 c, vec2 S){ float l = dot(c, vec3(.3, .59, .11)); l = mix(l, smoothstep(.0, .95, l), .55); vec3 cold = mix(vec3(.018, .035, .075), mix(vec3(.30, .40, .52), vec3(.97, .95, .90), smoothstep(.35, 1., l)), pow(l, .95)); vec3 warm = mix(vec3(.05, .025, .02), vec3(1.05, .90, .66), pow(l, .95)); return mix(cold, warm, wm); }
float wave(float X, float A){ return A * (9. * sin(X * .0105 + t * 2.1) + 5. * sin(X * .023 - t * 3.0 + 1.) + 2.4 * sin(X * .051 + t * 4.3)); }
float caus(vec2 p){ float a = 0.; vec2 q = p; for (int i = 0; i < 3; i++) { q += vec2(sin(q.y * 1.3 + t * .9 + float(i)), cos(q.x * 1.4 - t * .8)) * .55; a += 1. / (.12 + abs(sin(q.x) * cos(q.y)) * 5.); q *= 1.35; } return pow(clamp(a / 14., 0., 1.), 1.7); }
void main(){ vec2 S = vec2(u.x * 720., (1. - u.y) * 1280.); float A = 1. + 2.2 * tb; float y0 = lv + wave(S.x, A) + tb * 46. * (N(vec2(S.x * .012, t * 5.)) - .5) * 2.; float d = S.y - y0;
  // the surface seen a little from above: a bright band behind the front edge
  float band = 34. + 26. * tb, y1 = y0 - band - 6. * sin(S.x * .009 - t * 1.3);
  vec3 dry = grade(pic(S), S); vec3 c = dry;
  if (S.y > y1) { // surface sheet + under water
    float k = clamp((S.y - y1) / band, 0., 1.); vec2 q = vec2(S.x * .018 + .6 * sin(t * .7), (S.y - y1) * .10 / (.35 + k) - t * .9); float rip = N(q * vec2(1., 2.6)) - .5; vec3 ref = grade(pic(vec2(S.x + rip * 60., y1 - (S.y - y1) * 2.6 - rip * 40.)), S);
    vec3 surf = mix(ref * vec3(.55, .78, .92) + vec3(.02, .07, .11), vec3(.75, .92, .98), smoothstep(.22, .42, rip) * .75);
    c = mix(dry, surf, .92 * smoothstep(0., .10, k));
    c += vec3(.5, .66, .72) * exp(-pow((S.y - y1) / 1.8, 2.)) * .55;
  }
  if (d > 0.) {
    float dp = clamp(d / 900., 0., 1.); vec2 w = vec2(F(vec2(S.x * .006, S.y * .010 - t * .7)) - .5, F(vec2(S.x * .009 + 5., S.y * .007 + t * .55)) - .5); vec2 off = w * (34. + 70. * tb) * smoothstep(0., 60., d) + vec2(0., -10.);
    vec3 a = vec3(grade(pic(S + off * 1.05), S).r, grade(pic(S + off), S).g, grade(pic(S + off * .94), S).b); float l = dot(a, vec3(.3, .59, .11));
    vec3 tint = mix(vec3(.42, .82, .92), vec3(.10, .34, .56), pow(dp, .7)); vec3 fog = mix(vec3(.05, .26, .34), vec3(.008, .05, .11), pow(dp, .6)); c = a * tint * 1.12; c = mix(c, fog, .20 + .34 * dp);
    float ca = caus(S * .0125 + w * 1.5); c += vec3(.55, .95, 1.) * ca * (.34 - .20 * dp) * (.35 + 1.3 * l);
    float ray = pow(N(vec2((S.x + d * .35) * .011 + t * .10, t * .25)), 3.); c += vec3(.30, .62, .70) * ray * exp(-d / 420.) * .55;
    for (int i = 0; i < 26; i++) { float fi = float(i), sp = 90. + 160. * R2(vec2(fi, 3.)), ph = fract(t * sp / 1400. + R2(vec2(fi, 9.))); vec2 b = vec2(R2(vec2(fi, 1.)) * 720. + 16. * sin(t * 3. + fi), 1320. - ph * 1400.); float r = 2.5 + 6. * R2(vec2(fi, 5.)) * (1. + tb); float q = length(S - b) / r; c += vec3(.75, .95, 1.) * (smoothstep(1.15, .95, q) * smoothstep(.55, .98, q) * .55 + smoothstep(.45, .1, length(S - b + r * .35) / r) * .5); }
    if (tb > .05) { vec2 q = S + w * 160.; float f = F(vec2(q.x * .020, q.y * .0075 + t * 3.2)); float f2 = F(vec2(q.x * .11, q.y * .05 + t * 14.)); float br = smoothstep(.40, .80, f * .72 + f2 * .34); c = mix(c, mix(vec3(.20, .52, .62), vec3(.88, .97, .99), br), clamp(tb * (.25 + br), 0., 1.) * .8); }
    float edge = exp(-d / 7.); c += vec3(.62, .86, .92) * edge * .75; c *= 1. - .35 * exp(-pow((d - 16.) / 8., 2.));
  }
  float foam = smoothstep(.56, .72, N(vec2(S.x * .05 - t * .6, S.y * .16)) ) * exp(-pow(d / (8. + 30. * tb), 2.)); c = mix(c, vec3(.93, .98, 1.), foam * (.55 + .4 * tb));
  // wet glass: the wave leaves drops that run down
  vec2 e = (S - vec2(360., 600.)) / vec2(560., 900.); c *= 1. - .55 * smoothstep(.45, 1.35, dot(e, e) * 1.25);
  c += (R2(S * .7 + fract(t) * 91.) - .5) * .045; o = vec4(clamp(c, 0., 1.), 1.); }`;
const sh = (k, s) => { const q = gl.createShader(k); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); return q; };
const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const lp = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(lp); gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);
gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
const U = n => gl.getUniformLocation(pr, n), uf = Object.fromEntries(['t', 'lv', 'tb', 'wm', 'sh'].map(n => [n, U(n)])); gl.viewport(0, 0, W * DPR, H * DPR);
// ---------- titles: bare serif type, above the water ----------
function title(lines, Y, k, a = 1) { if (k <= 0 || a <= 0) return; g.save(); g.textAlign = 'center'; let y = Y; lines.forEach(([s, sz, c], i) => { const q = clamp(k * 1.7 - i * 0.35); let f = sz; g.font = `600 ${f}px Play`; while (g.measureText(s).width > 590) g.font = `600 ${--f}px Play`; y += f; const e = eout(q); g.save(); g.translate(360, y + (1 - e) * 26); g.globalAlpha = a * ss(q); g.lineJoin = 'round'; g.shadowColor = 'rgba(0,6,16,.95)'; g.shadowBlur = 26 * DPR; g.lineWidth = 8; g.strokeStyle = 'rgba(2,10,22,.8)'; g.strokeText(s, 0, 0); g.shadowBlur = 0; g.fillStyle = c || CREAM; g.fillText(s, 0, 0); g.restore(); y += f * 0.14; }); g.restore(); }
const tLeft = T(0, 'left'), tStay0 = T(0, 'stayed'), tRich = T(1, 'rich'), tHus = T(1, 'husband'), tMacy = T(1, 'owner'), tDown = T(2, 'down'), tBoat = T(2, 'lifeboats'), tNot = T(2, 'not'), tAs = T(3, 'lived', 0.5, 1) - 0.42, tDie = T(3, 'die'), tTog = T(3, 'together'), tCoat = T(4, 'coat'), tMaid = T(4, 'maid'), tDeck = T(5, 'deck'), tArm = T(5, 'arm'), tLived = T(6, 'lived'), tBack = T(6, 'back'), tKeep = T(6, 'keep'), tStore = T(7, 'biggest'), tChose = T(7, 'chose');
// how high the sea stands in each scene: it climbs through the whole story and covers everything at the end
const LEVEL = [900, 1010, 960, 860, 800, 700, 1000, 760];
const LV = (i, t) => { const l = LEVEL[i] - 26 * seg(t, B[i], B[i] + D[i]) + 10 * Math.sin(t * 0.9); return i === 7 ? lerp(l, 200, ss(seg(t, tChose + 0.25, END - 0.2))) : l; };
const cut = (t, a) => ss(seg(t, a - 0.12, a + 0.12)); const sway = t => Math.sin(t * 0.8) * 0.006;
const S = [
  (t, v, q) => { photo('couple', lerp(1.0, 1.10, q), 0.48, 0.38, 505, -0.015 + sway(t)); return 0.12; },
  (t, v, q) => { photo('couple', 1.85 + 0.10 * q, 0.61, 0.45, 560, sway(t)); const a = cut(t, tHus); if (a) photo('couple', 1.95 + 0.10 * q, 0.34, 0.31, 540, sway(t), a); return 0.55; },
  (t, v, q) => { photo('ship', 1.0 + 0.10 * q, 0.70, 0.52, 620, 0.01 + sway(t)); const c = cut(t, T(2, 'went') - 0.05); if (c) photo('sink', 1.02 + 0.10 * q, 0.62, 0.42, 560, 0.02 + sway(t), c); const a = cut(t, tBoat - 0.15); if (a) photo('boat', 1.0 + 0.08 * q, 0.42, 0.5, 580, 0.02 + sway(t), a); const b = cut(t, T(2, 'would') - 0.1); if (b) photo('couple', 2.1 + 0.12 * q, 0.61, 0.45, 570, 0.03 + sway(t), b); return 0; },
  (t, v, q) => { photo('couple', lerp(1.05, 1.42, ss(q)), 0.48, 0.38, lerp(520, 560, q), 0.045 + sway(t)); return 0.25; },
  (t, v, q) => { photo('couple', lerp(1.5, 1.68, q), 0.60, 0.58, 670, 0.055 + sway(t)); const a = cut(t, tMaid + 0.35); if (a) photo('boat', 1.55 + 0.10 * q, 0.30, 0.45, 580, 0.03 + sway(t), a); return 0; },
  (t, v, q) => { photo('sink', 1.75 + 0.25 * q, 0.60, 0.30, 500, 0.06 + sway(t)); return 0; },
  (t, v, q) => { photo('boat', 1.95 - 0.35 * q, 0.62, 0.5, 560, sway(t)); return 0.3; },
  (t, v, q) => { photo('couple', 1.65 + 0.06 * q, 0.34, 0.33, 540, sway(t)); const a = cut(t, tChose - 0.15); if (a) photo('couple', 1.0 + 0.03 * (t - tChose), 0.48, 0.38, 505, sway(t), a); return lerp(0.5, 0.25, a); },
];
const TI = [
  t => { title([['She could leave', 84], ['the Titanic.', 84]], 44, 1.6 * seg(t, -0.5, 0.15), 1 - seg(t, tStay0 - 0.45, tStay0 - 0.25)); title([['She stayed.', 128, GOLD]], 62, seg(t, tStay0 - 0.25, tStay0 + 0.1) * 1.6); },
  t => { title([['Ida Straus', 104]], 62, seg(t, B[1] + 0.2, B[1] + 0.55) * 1.6, 1 - seg(t, tHus - 0.2, tHus)); title([['Isidor Straus', 104]], 62, seg(t, tHus, tHus + 0.3) * 1.6, 1 - seg(t, tMacy - 0.1, tMacy + 0.1)); title([['Owner of Macy\u2019s', 96, GOLD]], 66, seg(t, tMacy + 0.1, tMacy + 0.45) * 1.6); },
  t => { title([['15 April 1912', 96]], 66, seg(t, B[2] + 0.25, B[2] + 0.55) * 1.6, 1 - seg(t, tBoat - 0.35, tBoat - 0.15)); title([['Women first.', 112]], 64, seg(t, tBoat - 0.1, tBoat + 0.25) * 1.6, 1 - seg(t, tNot - 0.45, tNot - 0.25)); title([['Ida said no.', 122, GOLD]], 60, seg(t, tNot - 0.2, tNot + 0.1) * 1.6); },
  t => { title([['A survivor remembered:', 58]], 78, seg(t, B[3] + 0.3, B[3] + 0.7) * 1.6, 1 - seg(t, tAs - 0.3, tAs - 0.1)); title([['\u201cAs we have lived,', 72], ['so we will die.', 72]], 40, seg(t, tAs - 0.05, tAs + 0.9) * 1.6, 1 - seg(t, tTog - 0.18, tTog - 0.05)); title([['Together.\u201d', 138, GOLD]], 54, seg(t, tTog - 0.05, tTog + 0.2) * 1.6); },
  t => { title([['Her fur coat', 100]], 62, seg(t, tCoat - 0.35, tCoat) * 1.6, 1 - seg(t, tMaid + 0.2, tMaid + 0.35)); title([['Her maid gets', 78], ['into a lifeboat', 78]], 46, seg(t, tMaid + 0.35, tMaid + 0.75) * 1.6); },
  t => title([['Arm in arm', 124, GOLD]], 60, seg(t, tDeck - 0.1, tDeck + 0.25) * 1.6),
  t => { title([['The maid lived.', 100]], 64, seg(t, tLived - 0.3, tLived + 0.05) * 1.6, 1 - seg(t, tBack - 1.05, tBack - 0.9)); const f = T(6, 'family') - 0.1; title([['The coat?', 100]], 64, seg(t, tBack - 0.9, tBack - 0.55) * 1.6, 1 - seg(t, f - 0.12, f)); title([['\u201cKeep it.\u201d', 134, GOLD]], 56, seg(t, f, f + 0.25) * 1.6); },
  t => { title([['One of the biggest', 76], ['stores in the world', 76]], 46, seg(t, tStore - 0.25, tStore + 0.15) * 1.6, 1 - seg(t, tChose - 0.3, tChose - 0.15)); title([['She chose him.', 120, GOLD]], 60, seg(t, tChose - 0.1, tChose + 0.2) * 1.6); },
];
// captions: up to 3 words, exact word times
const CAPS = []; for (const l of TL.lines) { const tk = l.text.split(/\s+/), tm = l.words.map(w => val(w)[1]); let cur = []; const out = () => { if (cur.length) CAPS.push({ s: tm[cur[0]] ?? l.start, t: cur.map(i => tk[i]).join(' ') }); cur = []; }; tk.forEach((w, i) => { cur.push(i); if (cur.length === 3 || /[.,!?]$/.test(w) || (cur.length === 2 && tk.slice(cur[0], i + 1).join(' ').length > 13)) out(); }); out(); }
CAPS.forEach((c, i) => { const n = CAPS[i + 1]; c.e = n ? Math.min(n.s, c.s + 2.2) : c.s + 1.2; });
function caption(t) { const c = CAPS.find(c => t >= c.s - 0.04 && t < c.e - 0.04); if (!c) return; g.save(); g.lineJoin = 'round'; let f = 54; g.font = `900 ${f}px Sans`; while (g.measureText(c.t).width > 480) g.font = `900 ${--f}px Sans`; g.textAlign = 'center'; g.lineWidth = 11; g.strokeStyle = '#020a14'; g.strokeText(c.t, 360, 940); g.fillStyle = '#fff'; g.fillText(c.t, 360, 940); g.restore(); }
// a wave between scenes: it comes up over the picture before the cut and falls back after it
const UP = 0.34, DN = 0.62;
function sea(t) { let i = Math.max(0, B.findLastIndex(b => t >= b)), l = LV(i, t), tb = 0; if (i < B.length - 1) { const k = ss(seg(t, B[i + 1] - UP, B[i + 1])); if (k > 0) { l = lerp(l, -190, k); tb = k; } } if (i > 0) { const k = 1 - eout(seg(t, B[i], B[i] + DN)); if (k > 0) { l = lerp(l, -190, k); tb = Math.max(tb, k); } } else { const k = 1 - eout(seg(t, -0.12, 1.0)); l = lerp(l, 250, k); tb = Math.max(tb, k * 0.55); } return [i, l, tb]; }
window.renderAt = t => { const [i, l, tb] = sea(t); x.setTransform(DPR, 0, 0, DPR, 0, 0); x.globalAlpha = 1; x.fillStyle = '#0a1420'; x.fillRect(0, 0, W, H); const wm = S[i](t, t - B[i], (t - B[i]) / D[i]) ?? 0;
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cA); gl.uniform1f(uf.t, t + 20); gl.uniform1f(uf.lv, l); gl.uniform1f(uf.tb, tb); gl.uniform1f(uf.wm, wm); gl.uniform1f(uf.sh, 1.1); gl.drawArrays(gl.TRIANGLES, 0, 3);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.drawImage(gc, 0, 0); g.setTransform(DPR, 0, 0, DPR, 0, 0);
  const gr = g.createLinearGradient(0, 0, 0, 440); gr.addColorStop(0, 'rgba(2,8,18,.72)'); gr.addColorStop(1, 'rgba(2,8,18,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, 440); TI[i](t); caption(t);
  if (t > END - 0.5) { g.fillStyle = `rgba(2,8,16,${0.75 * seg(t, END - 0.5, END)})`; g.fillRect(0, 0, W, H); } };
window.clipAt = () => {}; window.ready = true;
