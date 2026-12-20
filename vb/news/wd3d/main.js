// War Daddy 3D sets. window.setShot(spec) then window.renderAt(t) (t = seconds inside the shot).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';

const Q = new URLSearchParams(location.search);
const W = +(Q.get('w') || 1920), H = +(Q.get('h') || 1080);
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(40, W / H, 0.02, 600);
const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.addPass(new RenderPass(scene, cam));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.6, 0.5, 0.85); composer.addPass(bloom);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, vig: { value: 0.35 }, tint: { value: new THREE.Vector3(1, 1, 1) }, lift: { value: 0.0 }, fade: { value: 0 } },
  vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `uniform sampler2D tDiffuse;uniform float vig,lift,fade;uniform vec3 tint;varying vec2 vUv;
  void main(){vec4 c=texture2D(tDiffuse,vUv);vec2 d=vUv-.5;float v=1.-vig*smoothstep(.25,.85,length(d*vec2(1.25,1.)));
  vec3 col=c.rgb*tint*v+lift;gl_FragColor=vec4(mix(col,vec3(0.),fade),1.);}` });
composer.addPass(grade); composer.addPass(new OutputPass());

// ---------- helpers ----------
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const R = (a, b) => a + (b - a) * rnd();
const std = (c, r = .7, m = 0, x = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, ...x });
const emi = (c, k = 1) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: c, emissiveIntensity: k });
const basic = c => new THREE.MeshBasicMaterial({ color: c });
function mesh(g, m, x = 0, y = 0, z = 0, par) { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); if (par) par.add(o); return o; }
const box = (w, h, d, m, x, y, z, par) => mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z, par);
const rbox = (w, h, d, r, m, x, y, z, par) => mesh(new RoundedBoxGeometry(w, h, d, 3, r), m, x, y, z, par);
const cyl = (r1, r2, h, m, x, y, z, par, n = 32) => mesh(new THREE.CylinderGeometry(r1, r2, h, n), m, x, y, z, par);
function ctex(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); } t.userData.g = g; return t; }
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : 0.5 - 0.5 * Math.cos(Math.PI * x);
const lerp = (a, b, k) => a + (b - a) * k;
const V = a => new THREE.Vector3(a[0], a[1], a[2]);
function plight(c, k, d, x, y, z, par, shadow) { const l = new THREE.PointLight(c, k, d, 2); l.position.set(x, y, z); if (shadow) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.002; } par.add(l); return l; }
function skyDome(top, mid, bot, par, stars = 0) {
  const t = ctex(16, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(.48, mid); gr.addColorStop(.56, bot); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const m = new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false, depthWrite: false });
  const s = mesh(new THREE.SphereGeometry(300, 32, 16), m, 0, 0, 0, par); s.renderOrder = -1; return s;
}
// bricks
function brickTex(base = [120, 58, 42], rep = [1, 1], soot = 0.3) {
  return ctex(512, 512, (g, w, h) => {
    g.fillStyle = '#6d665d'; g.fillRect(0, 0, w, h); const bh = 512 / 16, bw = 512 / 4;
    for (let r = 0; r < 16; r++) for (let c = -1; c < 5; c++) {
      const v = R(-22, 22), k = 1 - soot * rnd(); const x = c * bw + (r % 2) * bw / 2;
      g.fillStyle = `rgb(${(base[0] + v) * k | 0},${(base[1] + v * .6) * k | 0},${(base[2] + v * .5) * k | 0})`; g.fillRect(x + 3, r * bh + 3, bw - 6, bh - 6);
      g.fillStyle = 'rgba(0,0,0,0.08)'; for (let i = 0; i < 6; i++) g.fillRect(x + R(4, bw - 8), r * bh + R(4, bh - 6), R(2, 8), 2);
    }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(0,0,0,0.15)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }, rep);
}
function noiseTex(c1, c2, rep = [1, 1], n = 4000, sz = 3) { return ctex(512, 512, (g, w, h) => { g.fillStyle = c1; g.fillRect(0, 0, w, h); for (let i = 0; i < n; i++) { g.fillStyle = c2; g.globalAlpha = R(.05, .35); g.fillRect(R(0, w), R(0, h), R(1, sz), R(1, sz)); } g.globalAlpha = 1; }, rep); }
// envelope with handwritten address
function envTex(lines = ['Embassy of the', 'Russian Federation', 'London'], stamp = 'uk') {
  return ctex(1024, 512, (g, w, h) => {
    g.fillStyle = '#efe6d2'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(120,100,70,${R(0, .07)})`; g.fillRect(R(0, w), R(0, h), 2, 2); }
    // stamp
    g.fillStyle = '#fff'; g.fillRect(w - 170, 30, 130, 150); g.fillStyle = stamp === 'uk' ? '#7d1830' : '#2a4f8a'; g.fillRect(w - 160, 40, 110, 130);
    g.fillStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.ellipse(w - 105, 95, 26, 34, 0, 0, 7); g.fill(); g.fillRect(w - 128, 128, 46, 26);
    g.strokeStyle = 'rgba(30,30,30,.55)'; g.lineWidth = 4; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(w - 330, 60 + i * 18); g.bezierCurveTo(w - 290, 45 + i * 18, w - 250, 75 + i * 18, w - 200, 60 + i * 18); g.stroke(); }
    g.fillStyle = '#1d2440'; g.font = '64px Hand'; lines.forEach((l, i) => g.fillText(l, 230, 250 + i * 74));
  });
}
function letterTex() {
  return ctex(768, 1024, (g, w, h) => {
    g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(80,110,160,.25)'; g.lineWidth = 2;
    for (let y = 120; y < h - 40; y += 44) { g.beginPath(); g.moveTo(40, y); g.lineTo(w - 40, y); g.stroke(); }
    g.strokeStyle = 'rgba(20,28,60,.85)'; g.lineWidth = 3.2; // illegible handwriting (we don't know the words)
    for (let y = 108; y < h - 120; y += 44) { let x = 70 + (y === 108 ? 0 : R(0, 10)); const end = w - R(60, 160); g.beginPath(); g.moveTo(x, y);
      while (x < end) { const s = R(8, 18); g.quadraticCurveTo(x + s / 2, y - R(6, 20), x + s, y - R(0, 6)); x += s; if (rnd() < .12) { x += R(10, 16); g.moveTo(x, y); } } g.stroke(); }
  });
}
// silhouette person (distant only)
function figure(par, x, z, opt = {}) {
  const gp = new THREE.Group(); const m = std(opt.col || 0x0b0c10, .9); const s = opt.s || 1;
  rbox(.42 * s, .78 * s, .26 * s, .1, m, 0, 1.18 * s, 0, gp); // coat torso
  cyl(.2 * s, .26 * s, .32 * s, m, 0, .66 * s, 0, gp, 12); // coat skirt
  mesh(new THREE.SphereGeometry(.12 * s, 16, 12), m, 0, 1.7 * s, 0, gp);
  if (opt.hat) { cyl(.17 * s, .17 * s, .02 * s, m, 0, 1.79 * s, 0, gp); cyl(.1 * s, .11 * s, .1 * s, m, 0, 1.84 * s, 0, gp); }
  const legL = box(.13 * s, .62 * s, .14 * s, m, -.1 * s, .31 * s, 0, gp), legR = box(.13 * s, .62 * s, .14 * s, m, .1 * s, .31 * s, 0, gp);
  const armL = box(.1 * s, .62 * s, .12 * s, m, -.27 * s, 1.18 * s, 0, gp), armR = box(.1 * s, .62 * s, .12 * s, m, .27 * s, 1.18 * s, 0, gp);
  gp.position.set(x, opt.y || 0, z); gp.rotation.y = opt.ry || 0; par.add(gp);
  gp.userData.walk = t => { const a = Math.sin(t * 5.5) * .35; legL.rotation.x = a; legR.rotation.x = -a; armL.rotation.x = -a * .6; armR.rotation.x = a * .6; };
  return gp;
}
function rain(par, n = 2200, box = [30, 14, 40], col = 0x9fb4d0, op = .35) {
  const g = new THREE.BufferGeometry(); const p = new Float32Array(n * 6); const base = [];
  for (let i = 0; i < n; i++) base.push([R(-box[0] / 2, box[0] / 2), R(0, box[1]), R(-box[2] / 2, box[2] / 2), R(.8, 1.2)]);
  g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: op })); par.add(l);
  l.userData.up = (t, c) => { for (let i = 0; i < n; i++) { const b = base[i]; let y = (b[1] - t * 9 * b[3]) % box[1]; if (y < 0) y += box[1];
    const x = b[0] + c.x, z = b[2] + c.z; p.set([x, y, z, x - .03, y + .35, z], i * 6); } g.attributes.position.needsUpdate = true; };
  return l;
}
function flagTex(kind) {
  return ctex(600, 400, (g, w, h) => {
    if (kind === 'nato') { g.fillStyle = '#0b2a5b'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 6; g.beginPath(); g.arc(w / 2, h / 2, 95, 0, 7); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 - Math.PI / 2, r = i % 2 ? 28 : 140; g.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } g.fill();
      g.lineWidth = 5; [[0, -1], [0, 1], [1, 0], [-1, 0]].forEach(([dx, dy]) => { g.beginPath(); g.moveTo(w / 2 + dx * 150, h / 2 + dy * 150); g.lineTo(w / 2 + dx * 190, h / 2 + dy * 190); g.stroke(); }); }
    else if (kind === 'uk') { g.fillStyle = '#0d2c6c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 70; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke();
      g.strokeStyle = '#c8102e'; g.lineWidth = 22; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke();
      g.fillStyle = '#fff'; g.fillRect(w / 2 - 55, 0, 110, h); g.fillRect(0, h / 2 - 55, w, 110); g.fillStyle = '#c8102e'; g.fillRect(w / 2 - 33, 0, 66, h); g.fillRect(0, h / 2 - 33, w, 66); }
    else if (kind === 'us') { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#fff' : '#b22234'; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = '#3c3b6e'; g.fillRect(0, 0, w * .4, h * 7 / 13); g.fillStyle = '#fff'; for (let r = 0; r < 9; r++) for (let c = 0; c < (r % 2 ? 5 : 6); c++) { g.beginPath(); g.arc(18 + c * 40 + (r % 2) * 20, 14 + r * 23, 5, 0, 7); g.fill(); } }
  });
}
function flag(par, kind, x, y, z, s = 1) {
  cyl(.04, .05, 9 * s, std(0xcfd2d6, .3, .8), x, y + 4.5 * s, z, par, 12);
  const g = new THREE.PlaneGeometry(2.1 * s, 1.4 * s, 24, 8); g.translate(1.05 * s, 0, 0); const p = g.attributes.position; const b = p.array.slice();
  const m = mesh(g, new THREE.MeshStandardMaterial({ map: flagTex(kind), side: THREE.DoubleSide, roughness: .8 }), x, y + 8.2 * s, z, par);
  m.userData.up = t => { for (let i = 0; i < p.count; i++) { const u = b[i * 3] / (2.1 * s); p.setZ(i, Math.sin(u * 5 - t * 4 + b[i * 3 + 1]) * .18 * u * s); p.setY(i, b[i * 3 + 1] - u * u * .15 * s); } p.needsUpdate = true; g.computeVertexNormals(); };
  return m;
}
const ups = []; // per-set update fns registered at build

// ---------- SETS ----------
const SETS = {};

// ================= WAR DADDY sets (appended after the spy3d helpers) =================
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const gl = new GLTFLoader();
gl.register(parser => ({ name: 'KHR_materials_pbrSpecularGlossiness',
  extendMaterialParams(mi, params) { const ext = (parser.json.materials[mi].extensions || {}).KHR_materials_pbrSpecularGlossiness; if (!ext) return null;
    const P = []; if (ext.diffuseFactor) { params.color = new THREE.Color().fromArray(ext.diffuseFactor); params.opacity = ext.diffuseFactor[3]; }
    if (ext.diffuseTexture) P.push(parser.assignTexture(params, 'map', ext.diffuseTexture, THREE.SRGBColorSpace));
    params.roughness = 1 - (ext.glossinessFactor ?? 0.5) * 0.6; params.metalness = 0.15; return Promise.all(P); } }));
const SHERMAN = (await gl.loadAsync('./assets/m4_sherman.glb')).scene; SHERMAN.updateMatrixWorld(true);
// Sherman: 5.84 m hull, gun to +x, sits on y=0, centred. name = text painted on the hull side ('' = none)
function sherman(par, x, z, ry = 0, name = 'IN THE MOOD', opt = {}) {
  const wrap = new THREE.Group(), tilt = new THREE.Group(), inner = new THREE.Group(); const o = SHERMAN.clone(true);
  inner.add(o); tilt.add(inner); wrap.add(tilt); inner.rotation.y = Math.PI / 2; wrap.updateMatrixWorld(true);
  let b = new THREE.Box3().setFromObject(inner); const s = b.getSize(new THREE.Vector3()); inner.scale.setScalar(5.84 / Math.max(s.x, s.z)); wrap.updateMatrixWorld(true);
  b = new THREE.Box3().setFromObject(inner); const c = b.getCenter(new THREE.Vector3()); inner.position.set(-c.x, -b.min.y, -c.z); wrap.updateMatrixWorld(true);
  b = new THREE.Box3().setFromObject(inner); const sz = b.getSize(new THREE.Vector3());
  o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.material = m.material.clone(); if (opt.dirt) m.material.color?.multiplyScalar(opt.dirt); } });
  if (name) { const t = ctex(1024, 160, (g, w, h) => { g.fillStyle = '#f1ede0'; g.font = 'bold 120px Osw'; g.textAlign = 'center'; g.fillText(name, w / 2, 128); });
    const mat = new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: .9, polygonOffset: true, polygonOffsetFactor: -4 });
    for (const sd of [1, -1]) { const p = mesh(new THREE.PlaneGeometry(2.3, .36), mat, -.2, opt.nameY ?? 1.32, sd * (sz.z / 2 + .015), tilt); p.rotation.y = sd > 0 ? 0 : Math.PI; p.userData.decal = 1; }
    wrap.userData.nameMat = mat; }
  wrap.position.set(x, 0, z); wrap.rotation.y = ry; par.add(wrap); wrap.userData.size = sz; wrap.userData.tilt = tilt; return wrap;
}
// soldier silhouette with M1 helmet (distant / backlit only)
function soldier(par, x, z, opt = {}) {
  const f = figure(par, x, z, { col: opt.col ?? 0x2c2b22, ry: opt.ry, s: opt.s, y: opt.y });
  const s = opt.s || 1; const hm = std(opt.col ?? 0x3a3a2a, .8);
  const h = mesh(new THREE.SphereGeometry(.16 * s, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), hm, 0, 1.74 * s, 0, f); h.scale.set(1.08, .85, 1.12);
  cyl(.19 * s, .19 * s, .015 * s, hm, 0, 1.74 * s, 0, f, 20); return f;
}
function smokeTex() { return ctex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62); gr.addColorStop(0, 'rgba(255,255,255,.9)'); gr.addColorStop(.5, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }); }
const SMK = smokeTex();
// deterministic smoke column: returns up(t, on)
function smoke(par, x, y, z, o = {}) {
  const n = o.n || 36, life = o.life || 7, rise = o.rise || 1.6, col = new THREE.Color(o.col ?? 0x3b3833), sp = [];
  for (let i = 0; i < n; i++) { const m = new THREE.SpriteMaterial({ map: SMK, color: col, transparent: true, depthWrite: false, opacity: 0 }); const s = new THREE.Sprite(m); par.add(s); sp.push([s, R(-1, 1), R(-1, 1), R(.7, 1.3)]); }
  return (t, on = 1) => { sp.forEach(([s, a, b, k], i) => { const age = ((t + i * life / n) % life) / life; const r = (o.size || 1.2) * (0.4 + age * 2.2) * k;
    s.position.set(x + a * .4 + age * (o.wind ?? 1.5) * life * .3, y + age * rise * life, z + b * .4 + age * (o.windz ?? 0)); s.scale.set(r, r, 1); s.material.opacity = on * (o.op ?? .55) * Math.sin(Math.PI * Math.min(1, age * 1.3)) * (1 - age * .5); s.visible = on > 0; }); };
}
// flash/explosion at time te: returns up(t)
function blast(par, x, y, z, o = {}) {
  const ball = mesh(new THREE.SphereGeometry(1, 20, 14), new THREE.MeshBasicMaterial({ color: o.col ?? 0xffb050, transparent: true, depthWrite: false, toneMapped: false }), x, y, z, par);
  const l = plight(o.col ?? 0xffa040, 0, o.dist ?? 40, x, y + .5, z, par); const spr = [];
  for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SMK, color: 0x2b2824, transparent: true, depthWrite: false, opacity: 0 })); par.add(s); spr.push([s, R(-1, 1), R(.2, 1), R(-1, 1)]); }
  return (t, te) => { const a = te == null ? -1 : t - te; const on = a >= 0 && a < .5; const k = on ? a / .5 : 0; ball.visible = on; ball.scale.setScalar((o.r ?? 1.2) * (.3 + k * 1.4)); ball.material.opacity = 1 - k;
    l.intensity = a >= 0 && a < .7 ? (o.k ?? 900) * (1 - a / .7) : 0;
    spr.forEach(([s, dx, dy, dz]) => { const v = a >= 0 && a < 6; s.visible = v; if (!v) return; const q = Math.min(1, a / 6); const r = (o.r ?? 1.2) * (1 + q * 3.5); s.position.set(x + dx * r * .6, y + dy * r * .9 + q * 2, z + dz * r * .6); s.scale.set(r, r, 1); s.material.opacity = .7 * (1 - q); }); };
}
function heightTex(c1, c2, rep, n = 9000) { return noiseTex(c1, c2, rep, n, 5); }
// sky with sun glow
function sky(par, top, mid, bot, sunDir, sunCol) {
  const t = ctex(1024, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(.47, mid); gr.addColorStop(.52, bot); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (sunDir != null) { const sx = sunDir * w, sy = h * .43; const r = g.createRadialGradient(sx, sy, 2, sx, sy, 260); r.addColorStop(0, sunCol); r.addColorStop(1, 'rgba(255,200,140,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${R(.02, .07)})`; g.beginPath(); g.ellipse(R(0, w), R(h * .15, h * .45), R(60, 200), R(8, 22), 0, 0, 7); g.fill(); } });
  const m = new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false, depthWrite: false }); const s = mesh(new THREE.SphereGeometry(400, 48, 24), m, 0, 0, 0, par); s.renderOrder = -1; return s;
}
const N2 = (x, z) => Math.sin(x * .11 + z * .07) * .6 + Math.sin(x * .031 - z * .05 + 1.3) * 1.2 + Math.sin(x * .27 + z * .19) * .15;
function terrain(par, hf, tex, size = 400, seg = 260) {
  const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, hf(p.getX(i), p.getZ(i))); g.computeVertexNormals();
  const m = mesh(g, std(0xffffff, .97, 0, { map: tex }), 0, 0, 0, par); m.receiveShadow = true; return m;
}
// leaf blobs (instanced): hedges + tree crowns
function blobs(par, pts, cols, r = [.6, 1.4]) {
  let geo = new THREE.IcosahedronGeometry(1, 3); const pa = geo.attributes.position; for (let i = 0; i < pa.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(pa, i); v.multiplyScalar(1 + Math.sin(v.x * 7) * .08 + Math.cos(v.y * 9 + v.z * 5) * .08); pa.setXYZ(i, v.x, v.y, v.z); } geo.deleteAttribute('normal'); geo.deleteAttribute('uv'); geo = mergeVertices(geo); geo.computeVertexNormals();
  const im = new THREE.InstancedMesh(geo, std(0xffffff, .95), pts.length); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
  pts.forEach((p, i) => { const s = p[3] ?? R(r[0], r[1]); M.compose(new THREE.Vector3(p[0], p[1], p[2]), q.setFromEuler(new THREE.Euler(R(0, 3), R(0, 3), 0)), new THREE.Vector3(s, s * R(.75, 1), s)); im.setMatrixAt(i, M); im.setColorAt(i, c.set(cols[(rnd() * cols.length) | 0]).multiplyScalar(R(.8, 1.15))); });
  im.castShadow = true; im.receiveShadow = true; par.add(im); return im;
}
function tree(pts, crowns, x, y, z, h = 9, s = 1) { pts.push([x, y, z, h]); for (let i = 0; i < 7; i++) crowns.push([x + R(-1.8, 1.8) * s, y + h * R(.7, 1.05), z + R(-1.8, 1.8) * s, R(1.3, 2.3) * s]); }
function trunks(par, pts, col = 0x3a2e22) { const bark = noiseTex('#3a3026', '#1a140f', [1, 4], 2000, 4); pts.forEach(([x, y, z, h]) => { const t = cyl(.15, .3, h, std(0xffffff, .95, 0, { map: bark }), x, y + h / 2, z, par, 8); t.castShadow = true; }); }
function house(par, x, z, ry, o = {}) {
  const g = new THREE.Group(); g.position.set(x, o.y || 0, z); g.rotation.y = ry; par.add(g); const w = o.w || 7, d = o.d || 6, h = o.h || 5;
  const stone = noiseTex(o.wall || '#b8ab92', '#6d6352', [w / 3, h / 3], 5000, 6);
  const wall = box(w, h, d, std(0xffffff, .95, 0, { map: stone }), 0, h / 2, 0, g); wall.castShadow = wall.receiveShadow = true;
  const sh = new THREE.Shape(); sh.moveTo(-d / 2 - .3, 0); sh.lineTo(d / 2 + .3, 0); sh.lineTo(0, d * .45); sh.closePath();
  const rg = new THREE.ExtrudeGeometry(sh, { depth: w + .4, bevelEnabled: false }); rg.translate(0, 0, -(w + .4) / 2); const roof = mesh(rg, std(o.roof ?? 0x6b3a2a, .85), 0, h, 0, g); roof.rotation.y = Math.PI / 2; roof.castShadow = true;
  if (o.ruin) { roof.scale.set(1, .6, .55); roof.position.x = -w * .2; }
  for (let i = 0; i < 3; i++) for (const yy of [1.4, 3.6]) { box(.9, 1.1, .1, std(0x14161a, .3), -w / 2 + 1.4 + i * (w - 2.8) / 2, yy, d / 2 + .02, g); box(1.1, .12, .2, std(0xd8d0bc, .8), -w / 2 + 1.4 + i * (w - 2.8) / 2, yy - .6, d / 2 + .05, g); }
  box(1.1, 2.1, .1, std(0x3b2a1c, .7), w / 2 - 1.2, 1.05, d / 2 + .02, g); return g;
}
function jeep(par, x, z, ry = 0) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; par.add(g); const od = std(0x4b4d34, .75, .1), dk = std(0x1a1a16, .8);
  rbox(3.2, .55, 1.5, .06, od, 0, .85, 0, g); rbox(1.2, .35, 1.3, .05, od, 1.05, 1.22, 0, g); // body + hood
  const star = ctex(256, 256, (c) => { c.fillStyle = '#4b4d34'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#e8e4d4'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 40 : 100; c.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } c.fill(); });
  const st = mesh(new THREE.PlaneGeometry(.9, .9), new THREE.MeshStandardMaterial({ map: star, roughness: .8 }), 1.05, 1.405, 0, g); st.rotation.x = -Math.PI / 2; st.rotation.z = -Math.PI / 2;
  const ws = new THREE.Group(); ws.position.set(.4, 1.12, 0); g.add(ws); box(.05, .55, 1.4, std(0x2c2e22, .5), 0, .3, 0, ws); ws.rotation.z = -.15;
  box(.08, .1, 1.4, dk, 1.62, .75, 0, g); // grille bar
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const w = cyl(.38, .38, .28, dk, sx * 1.05, .38, sz * .78, g, 20); w.rotation.x = Math.PI / 2; }
  rbox(.5, .45, .5, .05, std(0x3a3628, .9), -.1, 1.3, .35, g); rbox(.5, .45, .5, .05, std(0x3a3628, .9), -.1, 1.3, -.35, g); // seats
  cyl(.2, .2, .05, dk, .35, 1.35, .35, g, 16).rotation.z = 1.1; // wheel
  g.traverse(m => { if (m.isMesh) { m.castShadow = true; } }); g.userData.seat = new THREE.Vector3(-.1, 1.55, -.35); return g;
}
function p38(par) {
  const g = new THREE.Group(); par.add(g); const m = std(0x55573f, .55, .3), dk = std(0x222, .4, .5);
  rbox(1.6, .9, .9, .3, m, .3, 0, 0, g); // nacelle
  mesh(new THREE.SphereGeometry(.45, 16, 12), new THREE.MeshStandardMaterial({ color: 0x8aa0b0, roughness: .1, metalness: .6 }), .3, .4, 0, g);
  box(1.8, .12, 15.8, m, 0, 0, 0, g); // wing
  const props = [];
  for (const z of [-2.2, 2.2]) { const b = cyl(.42, .3, 9.5, m, -2.5, 0, z, g, 16); b.rotation.z = Math.PI / 2; mesh(new THREE.SphereGeometry(.42, 16, 12), m, 2.2, 0, z, g);
    box(1.4, 1.5, .1, m, -6.6, .55, z, g); const pr = new THREE.Group(); pr.position.set(2.62, 0, z); g.add(pr); box(.05, 3.4, .22, dk, 0, 0, 0, pr); box(.05, .22, 3.4, dk, 0, 0, 0, pr); props.push(pr);
    const disc = mesh(new THREE.CircleGeometry(1.7, 32), new THREE.MeshBasicMaterial({ color: 0x222222, transparent: true, opacity: .18, side: THREE.DoubleSide, depthWrite: false }), 2.64, 0, z, g); disc.rotation.y = Math.PI / 2; }
  box(.9, .1, 5.2, m, -6.8, .3, 0, g); // tailplane
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData.props = props; return g;
}
// railway line along z at x0
function rails(par, x0, y, z0, z1) { const sl = std(0x3a2c1e, .9), st = std(0x5a5650, .4, .7); for (let z = z0; z < z1; z += .65) box(2.6, .14, .24, sl, x0, y + .07, z, par); for (const dx of [-.72, .72]) box(.08, .14, z1 - z0, st, x0 + dx, y + .2, (z0 + z1) / 2, par); }

// -------- FIELD: one countryside world, kinds base (Aachen camp) / hedge (Normandy) / road (French village + poplar column) / ravine (Stolberg)
SETS.field = (o) => {
  seed = 101 + (o.kind || 'base').length; const g = new THREE.Group(); const kind = o.kind || 'base', tod = o.tod || 'grey';
  const P = { grey: ['#5d6a78', '#a8b0b6', '#c2bcae', .5, 0xfff0dc, 2.3, 0x8a9290], day: ['#3f6fa6', '#a9c6e0', '#dfe6e0', .45, 0xfff1d8, 2.4, 0x9fb0c0], dusk: ['#2a2f45', '#c07a55', '#e8b080', .62, 0xffb070, 1.6, 0x6a5a60] }[tod];
  sky(g, P[0], P[1], P[2], P[3], tod === 'dusk' ? 'rgba(255,190,120,.95)' : 'rgba(255,250,230,.6)');
  const autumn = kind === 'ravine' || kind === 'base';
  const grass = autumn ? ['#6e6a44', '#4e4a30'] : ['#5f7a36', '#3e5424'];
  const hf = (x, z) => { let h = N2(x, z) * .5; const road = Math.exp(-(z * z) / 18); h *= 1 - road * .9;
    if (kind === 'ravine') { const d = Math.abs(x - 34); h -= 6.5 * Math.max(0, 1 - Math.pow(d / 9, 2)); }
    if (kind === 'hedge') { for (const zz of [-5.2, 5.2]) h += 1.3 * Math.exp(-((z - zz) ** 2) / 1.2); }
    if (o.crater) { const cx = o.crater[0], cz = o.crater[1], r = Math.hypot(x - cx, z - cz); h -= 1.6 * Math.max(0, 1 - (r / 3.2) ** 2); h += .4 * Math.exp(-((r - 3.4) ** 2) / .6); }
    return h; };
  const gt = ctex(1024, 1024, (c, w, h) => { c.fillStyle = grass[0]; c.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) { c.fillStyle = [grass[1], '#7a7048', '#585a38', '#8a8258'][(rnd() * 4) | 0]; c.globalAlpha = R(.1, .5); c.fillRect(R(0, w), R(0, h), R(1, 3), R(2, 7)); } c.globalAlpha = 1; }, [60, 60]);
  terrain(g, hf, gt);
  // dirt road along x (z ~ 0) with ruts
  const rt = ctex(1024, 256, (c, w, h) => { c.fillStyle = '#6b5a44'; c.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { c.fillStyle = ['#4e4132', '#7d6a52', '#3d3328'][(rnd() * 3) | 0]; c.globalAlpha = R(.1, .6); c.fillRect(R(0, w), R(0, h), R(1, 4), R(1, 3)); } c.globalAlpha = .5; c.fillStyle = '#3a2f24'; c.fillRect(0, 70, w, 22); c.fillRect(0, 164, w, 22); c.globalAlpha = 1; }, [30, 1]);
  const rg = new THREE.PlaneGeometry(300, 6.5, 300, 6); rg.rotateX(-Math.PI / 2); const rp = rg.attributes.position; for (let i = 0; i < rp.count; i++) rp.setY(i, hf(rp.getX(i), rp.getZ(i)) + .04); rg.computeVertexNormals();
  const road = mesh(rg, std(0xffffff, .95, 0, { map: rt }), 0, 0, 0, g); road.receiveShadow = true; road.visible = kind !== 'ravine' || true;
  const tp = [], cr = []; const leaf = autumn ? ['#7a5a26', '#8a6a2a', '#5a4a24', '#6e5e30', '#4a4a26'] : ['#3d5a22', '#4a6a2a', '#2e4a1c', '#55722e'];
  const sun = new THREE.DirectionalLight(P[4], P[5]); sun.position.set(tod === 'dusk' ? -60 : -30, tod === 'dusk' ? 18 : 50, tod === 'grey' ? 30 : -40); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, far: 200 }); sun.shadow.bias = -.0005; g.add(sun, sun.target);
  g.add(new THREE.HemisphereLight(P[0] === '#3f6fa6' ? 0xbcd4f0 : 0xc0c4c8, 0x4a4030, tod === 'dusk' ? 1.0 : tod === 'grey' ? 1.6 : 1.1));
  const S = { g, fog: new THREE.FogExp2(P[6], kind === 'hedge' ? .012 : .009), exp: tod === 'dusk' ? 1.2 : tod === 'grey' ? 1.25 : 1.05, bloom: .35, tanks: [], fx: [] };
  if (kind === 'hedge') { // sunken lane walled by hedgerows (bocage)
    const pts = []; for (const zz of [-5.6, 5.6]) for (let x = -80; x < 80; x += .9) { pts.push([x + R(-.3, .3), hf(x, zz) + R(.6, 1.6), zz + R(-.6, .6), R(1, 1.7)]); if (rnd() < .5) pts.push([x, hf(x, zz) + R(2, 3.2), zz + R(-.5, .5), R(.8, 1.3)]); }
    for (let i = 0; i < 40; i++) { const x = R(-80, 80), z = (rnd() < .5 ? -1 : 1) * R(5, 6.5); tree(tp, cr, x, hf(x, z), z, R(7, 11)); }
    for (let k = 0; k < 6; k++) for (let x = -80; x < 80; x += 1.2) { const zz = (k % 2 ? 1 : -1) * (25 + k * 12); pts.push([x, hf(x, zz) + R(.8, 1.6), zz + R(-.6, .6), R(1, 1.6)]); }
    blobs(g, pts, leaf, [1, 1.6]); }
  if (kind === 'road' || kind === 'base') { for (let x = -150; x < 150; x += 9) for (const zz of [-6, 6]) if (kind === 'road' || rnd() < .25) tree(tp, cr, x + R(-1, 1), hf(x, zz), zz, kind === 'road' ? R(13, 17) : R(8, 11), kind === 'road' ? .7 : 1);
    for (let i = 0; i < 60; i++) { const x = R(-150, 150), z = (rnd() < .5 ? -1 : 1) * R(30, 120); tree(tp, cr, x, hf(x, z), z, R(8, 12)); } }
  if (kind === 'road' && o.village) { for (let i = 0; i < 7; i++) { const x = -20 + i * 10, side = i % 2 ? 1 : -1; house(g, x, side * 12, side > 0 ? Math.PI : 0, { ruin: i === 3, y: hf(x, side * 12) - .2 }); } }
  if (kind === 'base') { house(g, -18, -16, .3, { ruin: true, w: 8, y: hf(-18, -16) - .3 }); house(g, 26, 20, 2.6, { w: 6, y: hf(26, 20) - .3 });
    for (let i = 0; i < 6; i++) { const t = new THREE.Group(); t.position.set(-30 + i * 4.2, hf(-30 + i * 4.2, -24), -24); g.add(t); const tent = mesh(new THREE.ConeGeometry(2, 2.2, 4), std(0x5a5a3e, .95), 0, 1.1, 0, t); tent.rotation.y = Math.PI / 4; tent.scale.z = 1.6; tent.castShadow = true; } }
  if (kind === 'ravine') { // ravine across the road at x=34, rail track in the bottom, hidden guns in the trees on the right (+z)
    rails(g, 34, hf(34, 0) - .05, -120, 120); road.scale.x = .5; road.position.x = -75;
    for (let i = 0; i < 160; i++) { const x = R(-20, 90), z = R(22, 60); if (Math.abs(x - 34) < 7) continue; tree(tp, cr, x, hf(x, z), z, R(9, 14)); }
    for (let i = 0; i < 60; i++) { const x = R(-80, 30), z = -R(25, 70); tree(tp, cr, x, hf(x, z), z, R(9, 13)); }
    for (let i = 0; i < 40; i++) { const x = R(40, 120), z = R(-60, 20); tree(tp, cr, x, hf(x, z), z, R(9, 13)); }
    const gunXZ = [[12, 24], [20, 27], [27, 25]]; S.guns = gunXZ.map(([x, z]) => blast(g, x, hf(x, z) + 1.4, z, { r: .7, k: 120, col: 0xffd070 }));
    house(g, -40, 18, 1.2, { ruin: true, y: hf(-40, 18) - .3 }); }
  trunks(g, tp); blobs(g, cr, leaf, [1.3, 2.3]);
  // Shermans
  const names = o.names || ['IN THE MOOD'];
  (o.tanks || [[0, 0, 0]]).forEach((tk, i) => { const t = sherman(g, tk[0], tk[1], tk[2] || 0, names[i] ?? '', { dirt: .85 }); t.position.y = hf(tk[0], tk[1]); t.userData.x0 = tk[0]; S.tanks.push(t); });
  if (o.jeep) { S.jeep = jeep(g, o.jeep[0], o.jeep[1], o.jeep[2] || 0); S.jeep.position.y = hf(o.jeep[0], o.jeep[1]); S.jeep.userData.x0 = o.jeep[0]; }
  if (o.p38) S.p38 = p38(g);
  if (o.cmdr) { const c = soldier(S.tanks[0].userData.tilt, o.cmdr[0], o.cmdr[1], { s: .95, ry: Math.PI / 2 }); c.position.y = o.cmdr[2]; c.children.slice(3, 5).forEach(m => m.visible = false); S.cmdr = c; }
  if (o.teeth) { const cm = std(0xb8b4aa, .95); for (let r = 0; r < 4; r++) for (let z = -60; z < 60; z += 2.2) { const x = o.teeth + r * 2.2, y = hf(x, z + r * 1.1); const p = mesh(new THREE.ConeGeometry(.8, 1.3, 4), cm, x, y + .55, z + r * 1.1, g); p.rotation.y = Math.PI / 4; p.castShadow = p.receiveShadow = true; } }
  if (o.crew) { S.crew = []; for (let i = 0; i < o.crew; i++) S.crew.push(soldier(g, 0, 0, { col: 0x2e2c22 })); }
  if (o.men) { S.men = []; o.men.forEach(m => { const s = soldier(g, m[0], m[1], { ry: m[2] || 0 }); s.position.y = hf(m[0], m[1]); S.men.push(s); }); }
  if (o.helmet) { const hm = std(0x4a4b34, .6, .1); const h = mesh(new THREE.SphereGeometry(.17, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), hm, 0, 0, 0, g); h.scale.set(1.08, .9, 1.15); const b = cyl(.2, .2, .012, hm, 0, 0, 0, h, 24); S.helm = h; }
  S.smokes = (o.smokes || []).map(sm => smoke(g, sm[0], hf(sm[0], sm[1]) + 1, sm[1], { size: sm[2] || 2, rise: .9, life: 9, n: 40, op: .5, wind: 1.2 }));
  S.blasts = (o.blasts || []).map(b => blast(g, b[0], hf(b[0], b[1]) + (b[2] ?? 1.5), b[1], { r: b[3] || 1.4 }));
  S.dustG = new THREE.Group(); g.add(S.dustG); S.dust = smoke(S.dustG, 0, 0, 0, { col: 0x6a5e4a, size: 1.4, rise: .3, life: 3, n: 20, op: .2, wind: -1 });
  S.hf = hf; S.up = (t, s) => upField(S, t, s); return S;
};
function upField(S, t, s) {
  const hf = S.hf;
  S.tanks.forEach((tk, i) => { const v = (s.speed ?? 0) * (s.speeds ? s.speeds[i] : 1); let x = tk.userData.x0 + v * t;
    if (s.back && i === 0) { const k = ease(Math.min(1, Math.max(0, (t - s.back[0]) / (s.back[1] - s.back[0])))); x -= k * (s.backD ?? 4); }
    tk.position.x = x; tk.position.y = hf(x, tk.position.z) - (s.tipY && i === 0 ? s.tipY * ease(Math.min(1, Math.max(0, (t - s.tip[0]) / (s.tip[1] - s.tip[0])))) : 0);
    const til = tk.userData.tilt; til.rotation.z = Math.sin(t * 7 + i) * (v ? .006 : 0) + (hf(x + 2, tk.position.z) - hf(x - 2, tk.position.z)) * -.25 * 0;
    if (s.tip && i === 0) { const k = ease(Math.min(1, Math.max(0, (t - s.tip[0]) / (s.tip[1] - s.tip[0])))); til.rotation.x = k * 1.35; til.position.y = k * .6; til.position.z = k * -.4; til.rotation.z = -k * .25; }
    if (s.shudder && i === 0) for (const h of s.shudder) { const a = t - h; if (a > 0 && a < .6) { til.position.x = Math.sin(a * 60) * .05 * (1 - a / .6); til.rotation.z += Math.sin(a * 45) * .02 * (1 - a / .6); } }
    if (tk.userData.nameMat) tk.userData.nameMat.opacity = s.paint ? Math.min(1, Math.max(0, (t - s.paint[0]) / (s.paint[1] - s.paint[0]))) : 1; tk.visible = !(s.hide && s.hide.includes(i)); });
  if (S.jeep) { const j = S.jeep; let x = j.userData.x0; if (s.jeepIn) { const k = Math.min(1, Math.max(0, (t) / s.jeepIn[1])); x = lerp(s.jeepIn[0], j.userData.x0, 1 - (1 - k) ** 2); }
    j.position.x = x; j.position.y = hf(x, j.position.z); j.rotation.z = s.jeepIn && t < s.jeepIn[1] ? Math.sin(t * 9) * .01 : 0; }
  if (S.helm && S.jeep) { S.helm.position.copy(S.jeep.localToWorld(S.jeep.userData.seat.clone())).sub(S.g.position); }
  if (S.crew) { const tk = S.tanks[0]; S.crew.forEach((c, i) => { // bail out: from hatch to ground, run to -z side
      const st = (s.bail ?? -99) + i * .35; const a = t - st; const top = new THREE.Vector3(tk.position.x + (i - 2) * .5, tk.position.y + 2.6, tk.position.z);
      if (a < 0) { c.visible = s.bail == null && s.crewLine ? true : false; }
      if (s.crewLine) { c.visible = true; c.position.set(tk.position.x - 2 + i * 1.1, hf(tk.position.x, tk.position.z + 3), tk.position.z + 3.2); c.rotation.y = 0; c.userData.walk(0); return; }
      if (a >= 0) { c.visible = true; const k = Math.min(1, a / .7); const run = Math.max(0, a - .7);
        c.position.set(top.x - run * .5, lerp(top.y, hf(top.x, top.z - 2.5), k) + Math.sin(k * Math.PI) * .6, top.z - k * 2.5 - run * 1.3); c.position.y = Math.max(c.position.y, hf(c.position.x, c.position.z)); c.rotation.y = Math.PI; c.userData.walk(a * 1.6); } }); }
  if (S.men) S.men.forEach((m, i) => { const sp = s.menWalk ? s.menWalk[i] ?? 0 : 0; if (sp) { m.userData.x0 ??= m.position.x; m.userData.z0 ??= m.position.z; const d = sp * t; m.position.x = m.userData.x0 + Math.sin(m.rotation.y) * d; m.position.z = m.userData.z0 + Math.cos(m.rotation.y) * d; m.position.y = hf(m.position.x, m.position.z); m.userData.walk(t + i); } });
  if (S.p38 && s.p38) { const [t0, t1] = s.p38; const k = (t - t0) / (t1 - t0); const a = V(s.p38a || [-160, 40, -40]), b = V(s.p38b || [160, 10, 30]); const p = a.clone().lerp(b, k); p.y -= Math.sin(Math.PI * Math.min(1, Math.max(0, k))) * (s.dive ?? 10);
    S.p38.position.copy(p); S.p38.lookAt(b); S.p38.rotateY(-Math.PI / 2); S.p38.rotateX(Math.sin(t * .7) * .15); S.p38.visible = k > -.2 && k < 1.2; S.p38.userData.props.forEach(pr => pr.rotation.x = t * 60); }
  (S.smokes || []).forEach(f => f(t, 1));
  (S.blasts || []).forEach((f, i) => f(t, s.bl ? s.bl[i] : null));
  if (S.guns) S.guns.forEach((f, i) => f(t, s.guns ? s.guns[i] : null));
  const tk = S.tanks[0]; if (tk && (s.speed || s.back)) { S.dust(t, 1); S.dustG.position.set(tk.position.x - 3.2 * Math.cos(tk.rotation.y), tk.position.y, tk.position.z + 3.2 * Math.sin(tk.rotation.y)); } else S.dust(t, 0);
  if (tk) { const sm = S.dust; } // dust follows nothing (kept simple)
  if (tk) { tk.userData.hitFx ??= blast(tk.userData.tilt, 1.3, 2.1, 0, { r: .8, k: 300, col: 0xffe0a0 }); let at = null; for (const h of (s.hit || [])) if (t >= h) at = h; tk.userData.hitFx(t, at); }
}

// -------- TOWN: Odem, south Texas, 1930s (flat plain, water tower, windmill)
SETS.town = (o) => {
  seed = 211; const g = new THREE.Group(); sky(g, '#3a5a8a', '#e8a66a', '#f2c48a', .3, 'rgba(255,210,150,1)');
  const gt = noiseTex('#a8946a', '#6e5e40', [80, 80], 16000, 4); const ground = mesh(new THREE.PlaneGeometry(800, 800), std(0xffffff, .98, 0, { map: gt }), 0, 0, 0, g); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
  const road = mesh(new THREE.PlaneGeometry(400, 7), std(0x9a8360, .98), 0, .02, 0, g); road.rotation.x = -Math.PI / 2; road.receiveShadow = true;
  const wood = noiseTex('#cfc2a4', '#8a7a5a', [2, 2], 3000, 3);
  for (let i = 0; i < 9; i++) { const side = i % 2 ? 1 : -1, x = -40 + i * 11; const hs = new THREE.Group(); hs.position.set(x, 0, side * 11); hs.rotation.y = side > 0 ? Math.PI : 0; g.add(hs);
    const b = box(7, 3.2, 6, std(0xffffff, .9, 0, { map: wood }), 0, 1.6, 0, hs); b.castShadow = true; const sh = new THREE.Shape(); sh.moveTo(-3.4, 0); sh.lineTo(3.4, 0); sh.lineTo(0, 2); sh.closePath();
    const r = mesh(new THREE.ExtrudeGeometry(sh, { depth: 7.4, bevelEnabled: false }), std(0x6a5a4a, .8), 0, 3.2, -3.7, hs); r.geometry.translate(0, 0, 0); r.rotation.y = 0; r.castShadow = true; r.position.z = -3.7; r.rotation.y = 0;
    box(7.4, .15, 2, std(0x8a7a5a, .8), 0, 2.6, 3.8, hs); for (const px of [-3.3, 3.3]) box(.15, 2.6, .15, std(0xcfc2a4), px, 1.3, 4.6, hs);
    box(1, 1.1, .1, emi(0xffb060, rnd() < .5 ? .8 : 0), -1.8, 1.7, 3.02, hs); box(1, 2.1, .1, std(0x5a3a22), 1.5, 1.05, 3.02, hs); }
  // water tower with ODEM
  const wt = new THREE.Group(); wt.position.set(14, 0, -26); g.add(wt); const met = std(0xb8bcc0, .5, .6);
  for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const l = cyl(.18, .18, 16, met, a * 2.4, 8, b * 2.4, wt, 8); l.rotation.z = a * -.06; l.rotation.x = b * .06; }
  const tankT = ctex(1024, 256, (c, w, h) => { c.fillStyle = '#c9ccce'; c.fillRect(0, 0, w, h); c.fillStyle = '#20324a'; c.font = 'bold 150px Osw'; c.textAlign = 'center'; c.fillText('ODEM', w / 2 - 256, 190); c.fillText('ODEM', w / 2 + 256, 190); });
  const tk = cyl(3.6, 3.6, 4.4, new THREE.MeshStandardMaterial({ map: tankT, roughness: .5, metalness: .4 }), 0, 18, 0, wt, 48); tk.rotation.y = -Math.PI / 2 - .5; tk.castShadow = true; mesh(new THREE.ConeGeometry(3.9, 1.6, 48), met, 0, 21, 0, wt);
  // windmill
  const wm = new THREE.Group(); wm.position.set(-22, 0, -18); g.add(wm); for (const a of [-1, 1]) for (const b of [-1, 1]) { const l = cyl(.06, .06, 11, std(0x7a6a52), a * .9, 5.5, b * .9, wm, 6); l.rotation.z = a * -.08; l.rotation.x = b * .08; }
  const rot = new THREE.Group(); rot.position.set(0, 11.2, .4); wm.add(rot); for (let i = 0; i < 16; i++) { const bl = box(.25, 1.6, .03, std(0xd8d4c8, .7), 0, 1.2, 0, null); const p = new THREE.Group(); p.add(bl); p.rotation.z = i * Math.PI / 8; rot.add(p); }
  for (let i = 0; i < 14; i++) { const p = cyl(.09, .11, 8, std(0x4a3a2a), -60 + i * 10, 4, -6, g, 6); box(1.6, .1, .1, std(0x4a3a2a), -60 + i * 10, 7.6, -6, g); }
  const sun = new THREE.DirectionalLight(0xffc890, 2.2); sun.position.set(-60, 14, -40); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, far: 200 }); g.add(sun);
  g.add(new THREE.HemisphereLight(0xa8b8e0, 0x6a5040, .9));
  const kid = figure(g, 2, 4, { col: 0x1a1612, s: .75, ry: Math.PI / 2 }); const kid2 = figure(g, 2, 5, { col: 0x1a1612, s: .75, ry: Math.PI / 2 });
  return { g, fog: new THREE.FogExp2(0xd8a878, .006), exp: 1.0, bloom: .45, up(t, s) { rot.rotation.z = t * 1.4; kid.visible = kid2.visible = !!s.twins; if (s.twins) { kid.position.x = 2 + t * 1.1; kid2.position.x = 2.2 + t * 1.1; kid.userData.walk(t); kid2.userData.walk(t + .3); } } };
};

// -------- GYM: 1940s boxing gym
SETS.gym = (o) => {
  seed = 301; const g = new THREE.Group();
  const fl = ctex(512, 512, (c, w, h) => { for (let i = 0; i < 16; i++) { c.fillStyle = `hsl(28,${R(35, 45)}%,${R(28, 38)}%)`; c.fillRect(0, i * 32, w, 31); } for (let i = 0; i < 3000; i++) { c.fillStyle = 'rgba(0,0,0,.1)'; c.fillRect(R(0, w), R(0, h), R(2, 30), 1); } }, [6, 6]);
  const floor = box(30, .1, 24, std(0xffffff, .6, 0, { map: fl }), 0, -.05, 0, g); floor.receiveShadow = true;
  const wallT = brickTex([128, 70, 50], [8, 3], .4); const wm = std(0xffffff, .9, 0, { map: wallT });
  box(30, 9, .4, wm, 0, 4.5, -12, g); box(.4, 9, 24, wm, -15, 4.5, 0, g); box(.4, 9, 24, wm, 15, 4.5, 0, g); box(30, .3, 24, std(0x2a2420, .9), 0, 9, 0, g);
  // windows on left wall with light shafts
  for (const z of [-6, 0, 6]) { box(.2, 3, 2.2, emi(0xfff0d0, .9), -14.8, 5.5, z, g);
    const sh = mesh(new THREE.BoxGeometry(18, 2.6, 2), new THREE.MeshBasicMaterial({ color: 0xffe8c0, transparent: true, opacity: .06, blending: THREE.AdditiveBlending, depthWrite: false }), -6, 3.2, z, g); sh.rotation.z = -.42; }
  const sun = new THREE.DirectionalLight(0xffe2b0, 2.6); sun.position.set(-30, 16, 2); sun.target.position.set(0, 0, 0); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 12, bottom: -12 }); g.add(sun, sun.target);
  g.add(new THREE.HemisphereLight(0xe8d8c0, 0x3a2a1a, .5));
  // ring
  const ring = new THREE.Group(); ring.position.set(3, 0, -2); g.add(ring); box(7, 1, 7, std(0x2a2a2a, .9), 0, .5, 0, ring); box(6.6, .08, 6.6, std(0xd8d0bc, .9), 0, 1.04, 0, ring);
  for (const [a, b, c] of [[1, 1, 0x8a1a1a], [1, -1, 0xdcd4c4], [-1, 1, 0xdcd4c4], [-1, -1, 0x1a2a6a]]) { cyl(.09, .09, 1.6, std(c, .5), a * 3.2, 1.8, b * 3.2, ring, 10); }
  for (let k = 0; k < 3; k++) { const y = 1.5 + k * .4; for (const s of [1, -1]) { box(6.4, .05, .05, std(0xe8e0d0, .5), 0, y, s * 3.2, ring); box(.05, .05, 6.4, std(0xe8e0d0, .5), s * 3.2, y, 0, ring); } }
  // heavy bag
  const bag = new THREE.Group(); bag.position.set(-6, 4.4, 3); g.add(bag); cyl(.01, .01, 2, std(0x222), 0, -1, 0, bag, 4); const bb = cyl(.32, .32, 1.3, std(0x5a2a1a, .5), 0, -2.6, 0, bag, 24); bb.castShadow = true;
  // poster
  const post = ctex(512, 768, (c, w, h) => { c.fillStyle = '#efe2c4'; c.fillRect(0, 0, w, h); c.fillStyle = '#8a1a1a'; c.fillRect(0, 0, w, 140); c.fillStyle = '#efe2c4'; c.font = 'bold 84px Osw'; c.textAlign = 'center'; c.fillText('GOLDEN', w / 2, 70 + 20); c.fillStyle = '#1a1a1a'; c.font = 'bold 100px Osw'; c.fillText('GLOVES', w / 2, 250);
    c.font = 'bold 64px Osw'; c.fillStyle = '#8a1a1a'; c.fillText('CHICAGO', w / 2, 400); c.fillStyle = '#1a1a1a'; c.font = '52px Osw'; c.fillText('FEBRUARY 1942', w / 2, 480); c.beginPath(); c.arc(w / 2, 620, 90, 0, 7); c.fillStyle = '#8a1a1a'; c.fill(); });
  const pm = mesh(new THREE.PlaneGeometry(1.8, 2.7), new THREE.MeshStandardMaterial({ map: post, roughness: .8 }), 6, 3.4, -11.78, g);
  const ad = ctex(768, 512, (c, w, h) => { c.fillStyle = '#e8dcc0'; c.fillRect(0, 0, w, h); c.fillStyle = '#26301e'; c.font = 'bold 70px Osw'; c.textAlign = 'center'; c.fillText('U.S. ARMY', w / 2, 110); c.font = 'bold 56px Osw'; c.fillText('ARMORED FORCE', w / 2, 200); c.font = '40px Osw'; c.fillText('JOIN THE TANK CORPS', w / 2, 300); });
  mesh(new THREE.PlaneGeometry(2.4, 1.6), new THREE.MeshStandardMaterial({ map: ad, roughness: .8 }), 10, 3.4, -11.78, g);
  plight(0xffd8a0, 30, 14, 3, 7, -2, g, true);
  // gloves on a bench
  box(3, .1, .6, std(0x5a3a22, .6), -8, .8, -9, g); for (const x of [-8.6, -7.9]) { const gl = mesh(new THREE.SphereGeometry(.18, 16, 12), std(0x8a1414, .35), x, .98, -9, g); gl.scale.set(1.3, 1, 1); }
  const boxer = figure(g, -6.9, 3, { col: 0x15110e, ry: Math.PI / 2 });
  // dust motes
  const motes = []; for (let i = 0; i < 160; i++) { const m = mesh(new THREE.SphereGeometry(.012, 4, 3), new THREE.MeshBasicMaterial({ color: 0xfff2d0, transparent: true, opacity: .6 }), R(-12, 4), R(.5, 6), R(-8, 8), g); motes.push([m, R(0, 6)]); }
  return { g, fog: new THREE.FogExp2(0x2a2018, .02), exp: 1.0, bloom: .5, up(t, s) { const pu = s.punch ? Math.abs(Math.sin(t * 3.2)) : 0; bag.rotation.z = Math.sin(t * 3.2) * .12 * (s.punch ? 1 : .2); boxer.visible = s.boxer !== false; const k = boxer.children; boxer.children[5].rotation.x = -1.4 * pu - .3; boxer.children[6].rotation.x = -1.4 * (1 - pu) - .3; motes.forEach(([m, p]) => { m.position.y += Math.sin(t * .5 + p) * .0008; }); } };
};

// -------- HOSP: 1940s army hospital ward
SETS.hosp = (o) => {
  seed = 401; const g = new THREE.Group();
  const fl = ctex(512, 512, (c, w, h) => { for (let i = 0; i < 8; i++) for (let k = 0; k < 8; k++) { c.fillStyle = (i + k) % 2 ? '#c8c2b2' : '#a8a292'; c.fillRect(i * 64, k * 64, 64, 64); } }, [10, 6]);
  const f = box(40, .1, 14, std(0xffffff, .35, 0, { map: fl }), 0, -.05, 0, g); f.receiveShadow = true;
  const wm = std(0x8f9a84, .9); box(40, 5, .3, wm, 0, 2.5, -7, g); box(40, 5, .3, wm, 0, 2.5, 7, g); box(40, .3, 14, std(0xe8e4d8, .9), 0, 5, 0, g); box(.3, 5, 14, wm, -20, 2.5, 0, g); box(.3, 5, 14, wm, 20, 2.5, 0, g);
  for (let x = -16; x <= 16; x += 6) { box(2.4, 2.4, .1, emi(0xeef4ff, 1.0), x, 2.7, 6.84, g); box(2.6, .1, .2, std(0x8a8a80), x, 2.7, 6.8, g); box(.1, 2.6, .2, std(0x8a8a80), x, 2.7, 6.8, g); }
  const sun = new THREE.DirectionalLight(0xfff0d8, 1.8); sun.position.set(-6, 8, 20); sun.target.position.set(0, 0, -3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -22, right: 22, top: 10, bottom: -10 }); g.add(sun, sun.target);
  g.add(new THREE.HemisphereLight(0xeef0f4, 0x6a6458, .9));
  const iron = std(0xe8e8e0, .4, .5), sheet = std(0xf2f0ea, .9), blank = std(0x5a5e48, .9);
  const beds = []; for (let x = -16; x <= 16; x += 4) for (const side of [-1, 1]) { const b = new THREE.Group(); b.position.set(x, 0, side * 4.6); b.rotation.y = side > 0 ? Math.PI : 0; g.add(b);
    for (const [a, h] of [[-1, 1.1], [1, .8]]) { box(1, .05, .05, iron, 0, h, a * 1.05, b); box(.05, h, .05, iron, -.48, h / 2, a * 1.05, b); box(.05, h, .05, iron, .48, h / 2, a * 1.05, b); }
    rbox(.92, .18, 2, .05, sheet, 0, .6, 0, b).castShadow = true; rbox(.94, .08, 1.3, .03, blank, 0, .72, .3, b); rbox(.5, .12, .3, .05, sheet, 0, .74, -.8, b); beds.push(b); }
  // the one bed (front left) with a man: blanket shape, crutches beside
  const man = new THREE.Group(); man.position.set(-4, 0, -4.6); g.add(man); rbox(.5, .25, 1.4, .1, blank, -.05, .85, .25, man); mesh(new THREE.SphereGeometry(.13, 16, 12), std(0x2a2420, .8), 0, .86, -.75, man);
  const cr = new THREE.Group(); cr.position.set(-3.3, 0, -5.4); cr.rotation.z = .12; g.add(cr); for (const dz of [0, .12]) { cyl(.02, .02, 1.3, std(0x9a7a4a, .5), 0, .65, dz, cr, 8); box(.04, .04, .22, std(0x2a2a2a), 0, 1.32, dz, cr); }
  const cal = ctex(512, 640, () => { }); const calM = mesh(new THREE.PlaneGeometry(.8, 1), new THREE.MeshStandardMaterial({ map: cal, roughness: .8 }), -4, 2.2, -6.83, g);
  const MON = ['OCT 1944', 'DEC 1944', 'MAR 1945', 'JUN 1945', 'SEP 1945', 'JAN 1946', 'APR 1946', 'JUL 1946'];
  const walker = figure(g, -12, -1.2, { col: 0x1a1a18, ry: Math.PI / 2 }); const crw = cyl(.02, .02, 1.3, std(0x9a7a4a, .5), .32, .65, 0, walker, 6); crw.rotation.z = .08;
  return { g, fog: new THREE.FogExp2(0xb8b4a8, .03), exp: .7, bloom: .45, up(t, s) {
    const c = cal.userData.g; const i = s.cal ? Math.min(MON.length - 1, Math.floor(t * (s.cal || 1))) : 0; c.fillStyle = '#f4f0e4'; c.fillRect(0, 0, 512, 640); c.fillStyle = '#7a1a1a'; c.fillRect(0, 0, 512, 140); c.fillStyle = '#fff'; c.font = 'bold 80px Osw'; c.textAlign = 'center'; c.fillText(MON[i], 256, 100);
    c.fillStyle = '#333'; c.font = '34px Mono'; for (let r = 0; r < 5; r++) for (let k = 0; k < 7; k++) { const d = r * 7 + k + 1; if (d <= 30) c.fillText(String(d), 50 + k * 68, 210 + r * 90); } cal.needsUpdate = true;
    man.visible = s.walk ? false : true; walker.visible = !!s.walk; if (s.walk) { walker.position.x = -12 + t * .55; walker.userData.walk(t * .45); } } };
};

// -------- KNOX: Fort Knox. kind 'shop' (tank workshop, 1948), 'hall' (ceremony), 'out' (training hall outside)
SETS.knox = (o) => {
  seed = 501; const g = new THREE.Group(); const kind = o.kind || 'hall'; const S = { g, exp: 1, bloom: .45 };
  if (kind === 'out') { sky(g, '#4a78b0', '#b8d0e8', '#dfe6e8', .6, 'rgba(255,250,230,.7)'); const gr = mesh(new THREE.PlaneGeometry(600, 600), std(0xffffff, .95, 0, { map: noiseTex('#5e7a38', '#3e5626', [60, 60], 14000, 3) }), 0, 0, 0, g); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true;
    const bt = brickTex([140, 72, 52], [10, 3], .15); const b = box(40, 9, 14, std(0xffffff, .9, 0, { map: bt }), 0, 4.5, -18, g); b.castShadow = true; b.receiveShadow = true;
    for (let i = 0; i < 9; i++) for (const y of [2.5, 6.4]) box(2, 2.2, .1, std(0x1a2028, .2, .3), -16 + i * 4, y, -10.94, g);
    box(6, 4, .5, std(0xe8e4d8, .7), 0, 2, -10.8, g); box(3, 3, .2, std(0x2a2a28, .4), 0, 1.5, -10.5, g);
    const pt = mesh(new THREE.PlaneGeometry(600, 7), std(0x9a9890, .9), 0, .02, 4, g); pt.rotation.x = -Math.PI / 2; pt.receiveShadow = true;
    S.flag = flag(g, 'us', 10, 0, -2, 1.1); const sh = sherman(g, -10, -2, .5, '', {});
    const sun = new THREE.DirectionalLight(0xfff2d8, 2.6); sun.position.set(-30, 40, 30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, far: 200 }); g.add(sun);
    g.add(new THREE.HemisphereLight(0xc8dcf0, 0x4a5a30, 1.1)); S.fog = new THREE.FogExp2(0xc8d4dc, .006);
    S.men = []; for (let i = 0; i < 8; i++) S.men.push(soldier(g, -14 + i * 1.6, 5, { ry: Math.PI / 2 }));
    S.up = (t, s) => { S.flag.userData.up(t); S.men.forEach((m, i) => { m.position.x = -20 + i * 1.6 + t * 1.2; m.userData.walk(t + i * .1); }); };
  } else if (kind === 'hall') {
    const fl = box(40, .1, 30, std(0x6a4a2a, .45), 0, -.05, 0, g); fl.receiveShadow = true; const wm = std(0xd8ccb0, .85);
    box(40, 12, .3, wm, 0, 6, -12, g); box(.3, 12, 30, wm, -20, 6, 0, g); box(.3, 12, 30, wm, 20, 6, 0, g); box(40, .3, 30, std(0xcfc4a8, .9), 0, 12, 0, g);
    const stage = box(16, 1, 5, std(0x4a2e18, .5), 0, .5, -9.4, g); stage.receiveShadow = true; box(1, 1.3, .7, std(0x5a3a20, .4), 0, 1.65, -8.6, g);
    S.flags = [-6, -3, 3, 6].map((x, i) => { const pole = cyl(.03, .03, 3.6, std(0xd8c070, .3, .8), x, 2.8, -10.8, g, 8); const fm = mesh(new THREE.PlaneGeometry(1.4, .95, 12, 6), new THREE.MeshStandardMaterial({ map: flagTex(i % 2 ? 'us' : 'us'), side: THREE.DoubleSide, roughness: .8 }), x + .72, 4, -10.8, g); return fm; });
    const ban = ctex(1024, 200, (c, w, h) => { c.fillStyle = '#1a2a4a'; c.fillRect(0, 0, w, h); c.fillStyle = '#e8d8a0'; c.font = 'bold 100px Osw'; c.textAlign = 'center'; c.fillText('FORT KNOX, KENTUCKY', w / 2, 140); });
    mesh(new THREE.PlaneGeometry(10, 1.95), new THREE.MeshStandardMaterial({ map: ban, roughness: .8 }), 0, 8.4, -11.8, g);
    for (let r = 0; r < 8; r++) for (let c = -6; c <= 6; c++) { if (c === 0) continue; const ch = new THREE.Group(); ch.position.set(c * 1.2, 0, -3 + r * 1.4); g.add(ch); box(.5, .05, .5, std(0x3a2a1a), 0, .5, 0, ch); box(.5, .5, .05, std(0x3a2a1a), 0, .75, .25, ch);
      if (rnd() < .8) { const m = figure(ch, 0, .05, { col: 0x26271c, s: .9 }); m.scale.y = .72; m.rotation.y = Math.PI; } }
    for (const x of [-10, 0, 10]) { plight(0xffe2b0, 40, 22, x, 10, -4, g, x === 0); mesh(new THREE.SphereGeometry(.35, 16, 12), emi(0xfff0d0, 3), x, 11.4, -4, g); }
    const spot = new THREE.SpotLight(0xfff0d8, 220, 30, .35, .5, 1.2); spot.position.set(0, 10, 2); spot.target.position.set(0, 1.5, -8.6); spot.castShadow = true; g.add(spot, spot.target);
    S.hero = figure(g, -1.4, -8.2, { col: 0x1a1a16 }); S.hero.position.y = 1; const crs = cyl(.02, .02, 1.3, std(0x9a7a4a, .5), .32, .65, 0, S.hero, 6);
    g.add(new THREE.HemisphereLight(0xfff0d8, 0x3a2a1a, .6)); S.fog = new THREE.FogExp2(0x3a3024, .012);
    S.up = (t, s) => { S.flags.forEach((f, i) => { f.rotation.y = Math.sin(t * .8 + i) * .08; }); S.hero.visible = s.hero !== false; };
  } else { // shop
    const fl = box(40, .1, 30, std(0x6a6a64, .7), 0, -.05, 0, g); fl.receiveShadow = true; const wm = std(0x8a8270, .85);
    box(40, 14, .3, wm, 0, 7, -14, g); box(.3, 14, 30, wm, -20, 7, 0, g); for (let x = -16; x <= 16; x += 4) box(3, 6, .1, emi(0xdfe8f0, 1.1), x, 9, -13.8, g);
    const sh = sherman(g, 0, -3, .25, '', {}); const sh2 = sherman(g, -12, -7, .1, '', {});
    box(4, 1, 1, std(0x4a3a2a, .6), 7, .5, 2, g); 
    const lamp = plight(0xffe0b0, 25, 12, 3, 4, 0, g, true); const sun = new THREE.DirectionalLight(0xdfe8f0, 1.4); sun.position.set(0, 20, -30); sun.castShadow = true; Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20 }); sun.shadow.mapSize.set(2048, 2048); g.add(sun);
    g.add(new THREE.HemisphereLight(0xdfe4ea, 0x3a3428, .9)); S.fog = new THREE.FogExp2(0x5a5850, .02);
    S.men = [soldier(g, 3.4, -.5, { ry: -1.2 }), soldier(g, 4.2, .6, { ry: -1.8 }), soldier(g, 2.6, .8, { ry: -2.4 }), soldier(g, -2.5, 1.4, { ry: 2.8 })]; const teach = figure(g, 4.6, -1.6, { col: 0x1a1a16, ry: -1.9 });
    const sparks = smoke(g, 2.2, 1.1, -2.2, { col: 0xffb050, size: .12, rise: .4, life: 1, n: 20, op: .9 });
    S.up = (t, s) => { sparks(t, 1); teach.children[5].rotation.x = -1 + Math.sin(t * 1.5) * .3; };
  }
  return S;
};

// -------- MAPTABLE: paper map (Normandy -> Aachen) on an HQ table, route grows, toy tank marker
SETS.maptable = (o) => {
  seed = 601; const g = new THREE.Group(); const img = new Image(); img.src = './assets/map.png';
  const mt = ctex(2048, 1536, () => { }); const tbl = box(4.4, .08, 3.4, std(0x4a3018, .6), 0, .76, 0, g); tbl.receiveShadow = true;
  const paper = mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshStandardMaterial({ map: mt, roughness: .9 }), 0, .801, 0, g); paper.rotation.x = -Math.PI / 2; paper.receiveShadow = true;
  const fl = box(12, .1, 12, std(0x2a2018, .9), 0, -.05, 0, g); box(12, 6, .2, std(0x3a3028, .9), 0, 3, -4, g);
  const lamp = new THREE.SpotLight(0xffd8a0, 7, 8, .7, .6, 1.4); lamp.position.set(.3, 2.6, .4); lamp.target.position.set(0, .8, 0); lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); g.add(lamp, lamp.target);
  cyl(.02, .02, 1.4, std(0x222), .3, 3.3, .4, g, 6); const shade = mesh(new THREE.ConeGeometry(.3, .25, 24, 1, true), std(0x2a3a2a, .5, .3, { side: THREE.DoubleSide }), .3, 2.65, .4, g);
  g.add(new THREE.HemisphereLight(0x8090a0, 0x2a2018, .35));
  const tk = new THREE.Group(); g.add(tk); rbox(.12, .045, .07, .01, std(0x4b4d34, .6, .2), 0, .03, 0, tk); rbox(.06, .03, .05, .01, std(0x4b4d34, .6, .2), -.01, .065, 0, tk); cyl(.006, .006, .08, std(0x333), .04, .066, 0, tk, 6).rotation.z = Math.PI / 2;
  // a few props: helmet, pencil, compass
  const hm = mesh(new THREE.SphereGeometry(.17, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(0x4a4b34, .6), 1.6, .8, 1.1, g); hm.scale.set(1.08, .9, 1.15);
  const pen = cyl(.008, .008, .3, std(0xd8a020, .5), -1.2, .82, 1.0, g, 8); pen.rotation.z = Math.PI / 2; pen.rotation.y = .4;
  const R0 = (window.__route || []); // route points in map px, filled after image load via o.route
  return { g, fog: null, exp: 1, bloom: .4, up(t, s) {
    const c = mt.userData.g; if (img.complete && img.naturalWidth) c.drawImage(img, 0, 0, 2048, 1536); else { c.fillStyle = '#d8ccb0'; c.fillRect(0, 0, 2048, 1536); }
    const pts = s.route || []; const k = s.grow ? Math.min(1, Math.max(0, (t - s.grow[0]) / (s.grow[1] - s.grow[0]))) : 1;
    const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
    let rem = k * tot; c.strokeStyle = '#a01818'; c.lineWidth = 14; c.lineCap = c.lineJoin = 'round'; c.setLineDash([34, 18]); c.beginPath(); if (pts.length) c.moveTo(pts[0][0], pts[0][1]); let end = pts[0] || [0, 0];
    for (let i = 1; i < pts.length && rem > 0; i++) { const f = Math.min(1, rem / L[i - 1]); end = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)]; c.lineTo(end[0], end[1]); rem -= L[i - 1]; } c.stroke(); c.setLineDash([]);
    (s.marks || []).forEach(([x, y, lab, at]) => { if (at != null && t < at) return; c.fillStyle = '#a01818'; c.beginPath(); c.arc(x, y, 16, 0, 7); c.fill(); c.font = 'bold 54px Osw'; c.fillStyle = '#1a1a1a'; c.textAlign = 'left'; c.fillText(lab, x + 28, y + 18); });
    mt.needsUpdate = true; tk.position.set((end[0] / 2048 - .5) * 4, .8, (end[1] / 1536 - .5) * 3); tk.visible = !!pts.length;
    if (pts.length > 1) { const a = pts[Math.max(0, pts.length - 2)], b = pts[pts.length - 1]; tk.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]); } } };
};

// ---------- shot control ----------
const built = {}; let cur = null, shot = null;
function getSet(name, o) { const key = name + JSON.stringify(o.build || {}); if (!built[key]) { const s = SETS[name]({ ...(o.build || {}) }); s.g.visible = false; scene.add(s.g); built[key] = s; } return built[key]; }
window.setShot = (spec) => {
  shot = spec; const s = getSet(spec.set, spec); if (cur && cur !== s) cur.g.visible = false; cur = s; s.g.visible = true;
  scene.fog = s.fog; scene.background = new THREE.Color(0x000000);
  renderer.toneMappingExposure = (spec.exp ?? s.exp); bloom.strength = spec.bloom ?? s.bloom; bloom.threshold = spec.thr ?? .85;
  grade.uniforms.vig.value = spec.vig ?? .45; const tn = spec.tint || [1, 1, 1]; grade.uniforms.tint.value.set(tn[0], tn[1], tn[2]);
  return true;
};
window.renderAt = (t) => {
  cur.up(t + (shot.t0 || 0), shot.o || {});
  const c = shot.cam, d = shot.dur || 4; const k = ease(Math.min(1, Math.max(0, t / d)) * .92 + .04) ; const kl = (shot.linear ? Math.min(1, t / d) : k);
  const p = V(c.p0).lerp(V(c.p1 || c.p0), kl), l = V(c.l0).lerp(V(c.l1 || c.l0), kl);
  const sh = shot.shake ?? .004; p.x += Math.sin(t * 1.3) * sh + Math.sin(t * 3.1) * sh * .4; p.y += Math.sin(t * 1.7 + 1) * sh; l.x += Math.sin(t * .9 + 2) * sh * 2;
  if (shot.rel && cur.tanks) { const tk = cur.tanks[0]; const dx = tk.position.x - tk.userData.x0; p.x += dx; l.x += dx; }
  if (shot.follow && cur.p38) l.copy(cur.p38.position);
  cam.position.copy(p); cam.lookAt(l); cam.fov = lerp(c.f0 || 40, c.f1 || c.f0 || 40, kl); cam.updateProjectionMatrix();
  grade.uniforms.fade.value = 0;
  composer.render();
  return true;
};
await Promise.all(['40px Osw','bold 40px Osw','40px Hand','20px Mono'].map(f => document.fonts.load(f)));
window.ready = true;
