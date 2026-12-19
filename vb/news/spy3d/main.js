// Spy-by-post 3D sets. window.setShot(spec) then window.renderAt(t) (t = seconds inside the shot).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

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
function terraceHouse(par, x, z, face, o = {}) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = face; par.add(g);
  const w = o.w || 5, h = o.h || 7.2;
  box(w, h, 7, std(0xffffff, .92, 0, { map: brickTex(o.brick || [118, 56, 40], [w / 2.2, h / 2.2]) }), 0, h / 2, -3.5, g);
  const roof = box(w + .2, .25, 4.6, std(0x22252a, .6), 0, h + 1.1, -2.2, g); roof.rotation.x = -.55;
  box(.8, 1.6, .7, std(0xffffff, .9, 0, { map: brickTex([100, 50, 38], [1, 1]) }), w / 2 - .6, h + 1.8, -3.2, g);
  const doorCol = o.door || [0x1d3b2a, 0x5a1414, 0x14243f, 0x222222][(rnd() * 4) | 0];
  box(1.0, 2.1, .12, std(doorCol, .4), -w / 2 + 1.1, 1.05 + .15, .02, g); box(1.2, .12, .3, std(0xd9d6cc, .8), -w / 2 + 1.1, 2.35, .05, g);
  const win = (wx, wy, lit) => { box(1.3, 1.6, .1, std(0xe8e6df, .6), wx, wy, .03, g);
    const glass = lit ? emi(new THREE.Color(o.warm || 0xffb36b), R(.5, 1.3)) : std(0x0b0f16, .08, .2); box(1.1, 1.4, .1, glass, wx, wy, .06, g);
    box(.05, 1.4, .12, std(0xe8e6df, .6), wx, wy, .08, g); box(1.1, .05, .12, std(0xe8e6df, .6), wx, wy + .1, .08, g); box(1.5, .1, .25, std(0xcfcac0, .8), wx, wy - .85, .1, g); };
  win(w / 2 - 1.3, 1.7, rnd() < (o.litK ?? .45)); win(-w / 2 + 1.3, 4.6, rnd() < (o.litK ?? .45)); win(w / 2 - 1.3, 4.6, rnd() < (o.litK ?? .45));
  return g;
}
function streetLamp(par, x, z, on = 1, side = 1) {
  const m = std(0x1b1e22, .5, .6); cyl(.07, .1, 6, m, x, 3, z, par, 12); box(.08, .08, 1.0, m, x, 5.95, z - side * .45, par);
  const head = box(.5, .12, .25, emi(0xffa64a, on ? 3.5 : .1), x, 5.88, z - side * .9, par);
  return on ? plight(0xff9a3c, 14 * on, 22, x, 5.6, z - side * .9, par) : null;
}
function postBox(par, x, z, ry = 0) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; par.add(g);
  const red = new THREE.MeshPhysicalMaterial({ color: 0xb0101a, roughness: .32, clearcoat: .8, clearcoatRoughness: .25 });
  cyl(.3, .3, .12, std(0x111111, .6), 0, .21, 0, g); cyl(.26, .27, 1.3, red, 0, .9, 0, g, 48);
  cyl(.3, .3, .1, red, 0, 1.58, 0, g, 48); const d = mesh(new THREE.SphereGeometry(.29, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), red, 0, 1.62, 0, g); d.scale.y = .45;
  cyl(.27, .27, .05, red, 0, 1.36, 0, g, 48);
  box(.26, .035, .05, std(0x050505, .9), 0, 1.25, .25, g); // slot
  box(.24, .02, .08, red, 0, 1.28, .26, g); // slot lip
  box(.2, .16, .02, std(0xe9e5d8, .6), 0, .98, .265, g); // collection plate
  box(.16, .015, .021, std(0x333333), 0, 1.0, .267, g); box(.12, .015, .021, std(0x333333), 0, .96, .267, g);
  const door = box(.36, .5, .03, red, 0, .68, .255, g);
  return g;
}
function wetRoad(par, len = 120, w = 9) {
  const t = noiseTex('#16181c', '#2c3036', [6, 40], 9000, 4);
  const road = mesh(new THREE.PlaneGeometry(w, len), std(0xffffff, .18, .1, { map: t }), 0, 0, 0, par); road.rotation.x = -Math.PI / 2; road.receiveShadow = true;
  // puddles: glossy patches
  for (let i = 0; i < 14; i++) { const p = mesh(new THREE.CircleGeometry(R(.6, 1.6), 24), std(0x0b0c0e, .02, .3), R(-w / 2 + 1, w / 2 - 1), .005, R(-len / 2, len / 2), par); p.rotation.x = -Math.PI / 2; p.scale.x = R(1, 2.2); }
  for (const s of [-1, 1]) { const pv = box(3.2, .15, len, std(0xffffff, .35, 0, { map: noiseTex('#3a3b3d', '#55565a', [2, 40], 6000, 3) }), s * (w / 2 + 1.6), .075, 0, par); pv.receiveShadow = true;
    box(.2, .17, len, std(0x6b6c6e, .5), s * (w / 2 + .1), .085, 0, par);
    for (let z = -len / 2; z < len / 2; z += 3) box(.02, .003, 3.1, std(0x26272a, .9), s * (w / 2 + 1.6) + (z % 2 ? .4 : -.4), .152, z, par); }
  // lane line
  for (let z = -len / 2; z < len / 2; z += 6) box(.12, .006, 3, std(0xbfbfb2, .5), 0, .004, z, par);
}
SETS.street = (o) => {
  seed = o.seed || 11; const g = new THREE.Group(); const dawn = !!o.dawn;
  skyDome(dawn ? '#3d5677' : '#05070d', dawn ? '#8c9db4' : '#101827', dawn ? '#c9b8a8' : '#1a2233', g);
  wetRoad(g);
  for (let i = -10; i <= 10; i++) { terraceHouse(g, -9.3, i * 5.2, Math.PI / 2, { litK: dawn ? .2 : .45 }); terraceHouse(g, 9.3, i * 5.2 + 2, -Math.PI / 2, { litK: dawn ? .2 : .45 }); }
  const lamps = []; for (let z = -50; z <= 50; z += 14) { lamps.push(streetLamp(g, 5.9, z, dawn ? .25 : 1, 1)); }
  postBox(g, 6.2, 3.0, -Math.PI / 2 + .0);
  plight(0x8fb0ff, dawn ? 0 : 3, 30, -2, 9, 4, g);
  const hemi = new THREE.HemisphereLight(dawn ? 0x9fb3cf : 0x30405e, dawn ? 0x3a3530 : 0x0a0a0c, dawn ? 1.3 : .55); g.add(hemi);
  const key = plight(0xffb070, 6, 9, 4.6, 2.6, 2.4, g, true);
  const env = mesh(new THREE.BoxGeometry(.24, .005, .12), new THREE.MeshStandardMaterial({ map: envTex(), roughness: .8 }), 0, 0, 0, g); env.visible = false; env.castShadow = true;
  const rn = rain(g, dawn ? 600 : 2600, [30, 14, 40], dawn ? 0xc8d2e0 : 0x9fb4d0, dawn ? .18 : .32);
  const walker = figure(g, 7.1, 8, { hat: true, ry: Math.PI });
  // police
  const cars = [], blues = [];
  if (o.police) {
    const batt = ctex(512, 128, (c, w, h) => { for (let i = 0; i < 16; i++) for (let r = 0; r < 2; r++) { c.fillStyle = (i + r) % 2 ? '#1636a8' : '#e6e600'; c.fillRect(i * 32, r * 64, 32, 64); } });
    const mk = (x, z, ry) => { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = ry; g.add(c);
      rbox(1.9, .8, 4.6, .15, std(0xeeeeee, .3, .2), 0, .65, 0, c); rbox(1.7, .6, 2.4, .2, std(0x111821, .1, .4), 0, 1.25, -.2, c);
      box(1.92, .3, 4.3, new THREE.MeshStandardMaterial({ map: batt, roughness: .4 }), 0, .7, 0, c);
      for (const [wx, wz] of [[-.85, 1.4], [.85, 1.4], [-.85, -1.4], [.85, -1.4]]) { const wh = cyl(.36, .36, .25, std(0x0a0a0a, .8), wx, .36, wz, c, 20); wh.rotation.z = Math.PI / 2; }
      const bA = box(.5, .1, .25, emi(0x2a5bff, 4), -.35, 1.62, -.2, c), bB = box(.5, .1, .25, emi(0x2a5bff, 4), .35, 1.62, -.2, c);
      const lA = plight(0x3060ff, 0, 18, -.6, 2.0, -.2, c), lB = plight(0x3060ff, 0, 18, .6, 2.0, -.2, c); blues.push([bA, bB, lA, lB]);
      box(1.6, .12, .05, emi(0xfff3d0, 3), 0, .7, 2.31, c); cars.push(c); };
    mk(2.2, 6, .15); mk(-1.8, -1, -.25);
    figure(g, 7.0, 6.5, { s: 1, ry: -Math.PI / 2 }); figure(g, 7.5, 7.4, { s: 1, ry: -Math.PI / 2 - .3 }); figure(g, 6.2, 4.6, { s: 1, ry: -Math.PI / 2 + .4, hat: true });
  }
  return { g, fog: new THREE.FogExp2(dawn ? 0x8a97a8 : 0x0c111b, dawn ? .022 : .035), exp: dawn ? .9 : 1.15, bloom: dawn ? .45 : .8,
    up(t, s) { rn.userData.up(t, cam.position); walker.visible = !!s.walker; if (s.walker) { walker.position.z = 8 - t * 1.1 * (s.walkDir || 1); walker.rotation.y = (s.walkDir || 1) > 0 ? Math.PI : 0; walker.userData.walk(t); }
      if (s.post) { env.visible = true; const k = Math.min(1, Math.max(0, (t - (s.post[0])) / (s.post[1] - s.post[0]))); const e = ease(k);
        // envelope travels toward slot (post box at x 6.2 z 3, slot faces -x after rotation)
        env.position.set(lerp(5.5, 6.02, e), 1.25 + (1 - e) * .02, 3.0); env.rotation.set(0, -Math.PI / 2, .08 * (1 - e)); env.scale.setScalar(1); if (k >= 1) env.visible = false; }
      else env.visible = false;
      blues.forEach(([a, b, la, lb], i) => { const f = Math.floor(t * 6 + i * 3) % 4; const on1 = f === 0 || f === 2 ? 1 : 0, on2 = f === 1 || f === 3 ? 1 : 0;
        a.material.emissiveIntensity = on1 * 6; b.material.emissiveIntensity = on2 * 6; la.intensity = on1 * 40; lb.intensity = on2 * 40; }); }
  };
};
// sorting office
SETS.sorting = (o) => {
  seed = 21; const g = new THREE.Group();
  box(60, .1, 60, std(0xffffff, .6, 0, { map: noiseTex('#4a4d50', '#5f6266', [10, 10], 8000, 3) }), 0, -.05, 0, g).receiveShadow = true;
  box(60, 12, .3, std(0x3a4048, .9), 0, 6, -12, g); box(.3, 12, 60, std(0x3a4048, .9), -14, 6, 0, g);
  for (let x = -12; x <= 12; x += 6) { box(.8, .1, 30, emi(0xdfe9ff, 2.2), x, 7.5, 0, g); }
  for (let x = -12; x <= 12; x += 6) plight(0xdbe6ff, 40, 26, x, 6, 0, g, x === 0);
  // conveyor along x
  const belt = box(40, .1, 1.1, std(0x3a3d42, .7), 0, 1.0, 0, g); box(40, .3, .08, std(0x8a8f96, .3, .8), 0, 1.05, .6, g); box(40, .3, .08, std(0x8a8f96, .3, .8), 0, 1.05, -.6, g);
  for (let x = -20; x < 20; x += 2) { box(.08, 1, .08, std(0x6b7078, .4, .7), x, .5, .55, g); box(.08, 1, .08, std(0x6b7078, .4, .7), x, .5, -.55, g); }
  // pigeon-hole racks
  const rackT = ctex(512, 512, (c, w, h) => { c.fillStyle = '#a99a7c'; c.fillRect(0, 0, w, h); for (let r = 0; r < 8; r++) for (let k = 0; k < 8; k++) { c.fillStyle = '#2a261f'; c.fillRect(k * 64 + 4, r * 64 + 4, 56, 56); if (rnd() < .6) { c.fillStyle = '#e8e0cc'; c.fillRect(k * 64 + 8, r * 64 + 30, 48, 26); } } });
  for (let x = -12; x <= 12; x += 4.2) box(4, 3, .6, std(0xffffff, .8, 0, { map: rackT }), x, 1.5, -4, g);
  const envs = []; const tA = envTex(['Mr J. Hughes', '14 Church Lane', 'Leeds'], 'uk'), tB = envTex(['Mrs P. Ward', '3 Mill Road', 'Bristol']), tC = envTex(['A. Khan', '22 Park View', 'Cardiff']);
  for (let i = 0; i < 46; i++) { const e = box(.24, .006, .12, new THREE.MeshStandardMaterial({ map: [tA, tB, tC][i % 3], roughness: .85 }), 0, 1.06, 0, g); e.userData.o = R(-20, 20); e.userData.z = R(-.35, .35); e.userData.r = R(-.5, .5); envs.push(e); }
  const hero = box(.24, .006, .12, new THREE.MeshStandardMaterial({ map: envTex(), roughness: .85 }), 0, 1.062, 0, g);
  g.add(new THREE.HemisphereLight(0xb0c4dd, 0x303030, 1.6));
  return { g, fog: new THREE.FogExp2(0x1c232c, .02), exp: 1.6, bloom: .45,
    up(t, s) { const sp = s.speed ?? .6; envs.forEach(e => { let x = ((e.userData.o + t * sp + 20) % 40) - 20; e.position.set(x, 1.06, e.userData.z); e.rotation.y = e.userData.r; });
      hero.position.set((s.heroX ?? 0) + t * sp * (s.heroMove ?? 1), 1.062, 0); hero.rotation.y = .08;
      if (s.lift) { const k = ease((t - s.lift[0]) / (s.lift[1] - s.lift[0])); hero.position.y = 1.062 + k * .5; hero.rotation.x = -k * 1.2; } }
  };
};
// NATO base at dusk
SETS.base = (o) => {
  seed = 31; const g = new THREE.Group();
  skyDome('#14203a', '#4a4f6e', '#d88a5a', g);
  const grass = mesh(new THREE.PlaneGeometry(400, 400), std(0xffffff, .95, 0, { map: noiseTex('#243120', '#36452c', [60, 60], 9000, 3) }), 0, 0, 0, g); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true;
  const road = mesh(new THREE.PlaneGeometry(8, 200), std(0x2b2d31, .5), 0, .01, 0, g); road.rotation.x = -Math.PI / 2;
  for (let z = -100; z < 100; z += 6) box(.15, .006, 2.5, std(0xd6d6cc), 0, .02, z, g);
  // fence with wire mesh
  const wire = ctex(256, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.strokeStyle = 'rgba(190,195,200,.9)'; c.lineWidth = 3; for (let i = -h; i < w + h; i += 24) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + h, h); c.stroke(); c.beginPath(); c.moveTo(i, h); c.lineTo(i + h, 0); c.stroke(); } }, [30, 1]);
  const wm = new THREE.MeshStandardMaterial({ map: wire, transparent: true, alphaTest: .3, side: THREE.DoubleSide, metalness: .6, roughness: .4 });
  for (const s of [-1, 1]) { const f = mesh(new THREE.PlaneGeometry(60, 2.6), wm, s * 34, 1.3, 0, g); for (let x = 4; x < 64; x += 3) cyl(.04, .04, 2.8, std(0x6c7075, .4, .7), s * x, 1.4, 0, g, 8); }
  // gate: hut + barrier
  rbox(2.4, 2.6, 2.4, .05, std(0xe8e6e0, .7), 5.8, 1.3, 2.5, g); box(2.0, .9, .05, emi(0xfff0cc, 1.4), 5.8, 1.6, 1.29, g); box(2.8, .2, 2.8, std(0x2a2d32, .6), 5.8, 2.7, 2.5, g);
  const barT = ctex(512, 32, (c, w, h) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#fff' : '#c41a1a'; c.fillRect(i * 64, 0, 64, h); } });
  const arm = box(7, .14, .14, new THREE.MeshStandardMaterial({ map: barT }), 1, 1.05, 1.4, g); box(.4, 1.1, .4, std(0x30343a), 4.6, .55, 1.4, g);
  // sign
  const signT = ctex(1024, 300, (c, w, h) => { c.fillStyle = '#0f2a4a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 120px Osw'; c.textAlign = 'center'; c.fillText('IMJIN BARRACKS', w / 2, 170); c.font = '54px Osw'; c.fillStyle = '#c9d4e6'; c.fillText('GLOUCESTER', w / 2, 250); });
  box(4.6, 1.35, .12, new THREE.MeshStandardMaterial({ map: signT, roughness: .5, emissive: 0xffffff, emissiveMap: signT, emissiveIntensity: .25 }), -6, 1.7, 3.5, g);
  cyl(.06, .06, 1.1, std(0x222222), -7.8, .55, 3.5, g, 8); cyl(.06, .06, 1.1, std(0x222222), -4.2, .55, 3.5, g, 8);
  // HQ building
  const hq = new THREE.Group(); hq.position.set(0, 0, -45); g.add(hq);
  box(70, 12, 14, std(0xffffff, .9, 0, { map: brickTex([140, 104, 78], [18, 3], .15) }), 0, 6, 0, hq);
  for (let x = -32; x <= 32; x += 3.2) for (const y of [3, 7, 10.2]) { const lit = rnd() < .5; box(1.9, 1.8, .1, lit ? emi(0xffd9a0, R(.6, 1.4)) : std(0x0e141c, .1, .3), x, y, 7.03, hq); }
  box(8, 4, 1, std(0xd8d6cf, .7), 0, 2, 7.4, hq); for (const x of [-24, -8, 8, 24]) plight(0xffc890, 30, 16, x, 1.0, 10, hq);
  const flags = [flag(g, 'nato', -4, 0, -30, 1), flag(g, 'uk', 0, 0, -30, 1), flag(g, 'us', 4, 0, -30, 1)];
  for (let z = -20; z < 40; z += 16) { streetLamp(g, 5, z, 1, -1); }
  const sun = new THREE.DirectionalLight(0xffb27a, 1.6); sun.position.set(-40, 12, -80); g.add(sun);
  g.add(new THREE.HemisphereLight(0x6e7ca8, 0x2a2418, .8));
  for (let i = 0; i < 40; i++) { const tr = new THREE.Group(); tr.position.set(R(-120, 120), 0, R(-140, -70)); g.add(tr); const s = R(.8, 1.6); cyl(.25 * s, .35 * s, 4 * s, std(0x2a2118), 0, 2 * s, 0, tr, 8); mesh(new THREE.SphereGeometry(3 * s, 12, 8), std(0x1b2616, .95), 0, 5.5 * s, 0, tr); }
  return { g, fog: new THREE.Fog(0x6a6680, 40, 240), exp: 1.0, bloom: .5,
    up(t, s) { flags.forEach(f => f.userData.up(t)); arm.rotation.z = s.armUp ? ease(t / 2) * 1.2 : 0; } };
};
// desk room (MI5 / false flag / package)
SETS.desk = (o) => {
  seed = 41; const g = new THREE.Group();
  box(12, .1, 12, std(0x2a2622, .8), 0, -.05, 0, g); box(12, 6, .2, std(0x23272c, .9), 0, 3, -2.2, g); box(.2, 6, 12, std(0x23272c, .9), -3, 3, 0, g);
  const wood = ctex(1024, 512, (c, w, h) => { c.fillStyle = '#4a2e1c'; c.fillRect(0, 0, w, h); for (let i = 0; i < 160; i++) { c.strokeStyle = `rgba(${R(20, 40)},${R(10, 20)},5,${R(.15, .5)})`; c.lineWidth = R(1, 4); c.beginPath(); const y = R(0, h); c.moveTo(0, y); c.bezierCurveTo(w / 3, y + R(-14, 14), 2 * w / 3, y + R(-14, 14), w, y + R(-10, 10)); c.stroke(); } });
  const desk = box(2.6, .07, 1.3, std(0xffffff, .45, 0, { map: wood }), 0, .76, 0, g); desk.receiveShadow = true; desk.castShadow = true;
  for (const [x, z] of [[-1.2, .55], [1.2, .55], [-1.2, -.55], [1.2, -.55]]) box(.07, .76, .07, std(0x2a1a10, .6), x, .38, z, g);
  // window with blinds (streetlight stripes)
  const blindT = ctex(64, 512, (c, w, h) => { for (let i = 0; i < 32; i++) { c.fillStyle = i % 2 ? '#0d1016' : '#6d86b0'; c.fillRect(0, i * 16, w, 16); } });
  box(1.8, 2.0, .05, new THREE.MeshBasicMaterial({ map: blindT, color: 0x8aa0c8 }), .6, 2.3, -2.08, g);
  // lamp
  const brass = std(0xb08a4a, .3, .9); cyl(.12, .14, .03, brass, -.9, .81, -.3, g); cyl(.012, .012, .35, brass, -.9, .99, -.3, g);
  const shade = cyl(.06, .16, .12, new THREE.MeshPhysicalMaterial({ color: o.red ? 0x8a1010 : 0x0f5a2c, roughness: .2, clearcoat: 1, side: THREE.DoubleSide }), -.9, 1.18, -.22, g, 32, true); shade.rotation.x = -.5; shade.material.side = THREE.DoubleSide;
  
  const lamp = new THREE.SpotLight(0xffd7a0, 3.5, 5, .9, .6, 2); lamp.position.set(-.9, 1.15, -.2); lamp.target.position.set(-.1, .78, .15); lamp.castShadow = true; lamp.shadow.mapSize.set(1024, 1024); lamp.shadow.bias = -.0005; g.add(lamp, lamp.target);
  plight(0x7f96c8, 1.5, 8, .6, 2.4, -1.4, g);
  g.add(new THREE.HemisphereLight(0x45506a, 0x120d08, .25));
  // props
  const envM = new THREE.MeshStandardMaterial({ map: envTex(), roughness: .85 });
  const env = rbox(.24, .006, .12, .002, envM, .05, .797, .2, g); env.castShadow = true; env.rotation.y = .25;
  const letter = mesh(new THREE.PlaneGeometry(.21, .28), new THREE.MeshStandardMaterial({ map: letterTex(), roughness: .9 }), -.2, .796, .05, g); letter.rotation.x = -Math.PI / 2; letter.rotation.z = -.12; letter.receiveShadow = true;
  const folder = box(.24, .02, .32, std(0x8b6b3a, .8), .65, .8, -.1, g); folder.rotation.y = -.2;
  const stampT = ctex(512, 160, (c, w, h) => { c.clearRect(0, 0, w, h); c.strokeStyle = '#b01818'; c.lineWidth = 10; c.strokeRect(10, 10, w - 20, h - 20); c.fillStyle = '#b01818'; c.font = 'bold 96px Osw'; c.textAlign = 'center'; c.fillText('SECRET', w / 2, 120); });
  const stamp = mesh(new THREE.PlaneGeometry(.16, .05), new THREE.MeshBasicMaterial({ map: stampT, transparent: true }), .66, .812, -.06, g); stamp.rotation.x = -Math.PI / 2; stamp.rotation.z = .2;
  // phone (false flag)
  const phoneT = ctex(360, 760, (c, w, h) => { c.fillStyle = '#0b0d12'; c.fillRect(0, 0, w, h); });
  const phone = rbox(.075, .008, .155, .006, std(0x0a0a0a, .3, .5), .45, .8, .3, g); phone.rotation.y = -.3;
  const scr = mesh(new THREE.PlaneGeometry(.068, .146), new THREE.MeshBasicMaterial({ map: phoneT, toneMapped: false }), .45, .8045, .3, g); scr.rotation.x = -Math.PI / 2; scr.rotation.z = -.3;
  // package (Toebbe)
  const pkg = rbox(.34, .14, .26, .01, std(0xa87d4f, .9), .1, .85, -.25, g); pkg.visible = false; pkg.castShadow = true;
  const sd = rbox(.024, .002, .032, .001, std(0x1d3b8a, .4, .3), .3, .8, .35, g); sd.visible = false;
  const ash = cyl(.07, .05, .03, std(0x333, .5, .6), 1.0, .8, .35, g);
  return { g, fog: null, exp: 1.0, bloom: .35,
    up(t, s) { pkg.visible = !!s.pkg; sd.visible = !!s.pkg; env.visible = !s.pkg; letter.visible = !s.pkg; stamp.visible = !s.pkg;
      const gctx = phoneT.userData.g; gctx.fillStyle = '#0b0d12'; gctx.fillRect(0, 0, 360, 760);
      if (s.phone) { const k = t - (s.phone[0] || 0); if (k > 0) { gctx.fillStyle = '#1b2330'; gctx.fillRect(0, 0, 360, 760); gctx.fillStyle = '#9aa6b8'; gctx.font = '26px Mono'; gctx.fillText('UNKNOWN NUMBER', 70, 80);
        const msgs = s.msgs || ['Hello, friend.', 'We received your letter.', 'Let us talk.']; msgs.forEach((m, i) => { if (k > .6 + i * 1.1) { gctx.fillStyle = '#e8edf5'; gctx.beginPath(); gctx.roundRect(24, 140 + i * 110, 300, 82, 22); gctx.fill(); gctx.fillStyle = '#111'; gctx.font = '30px Mono'; gctx.fillText(m, 44, 192 + i * 110); } }); } }
      phoneT.needsUpdate = true; scr.material.color.setScalar(s.phone && t > (s.phone[0] || 0) ? 1 : 0); }
  };
};
// Berlin embassy security kiosk (CCTV) + tram stop
SETS.kiosk = (o) => {
  seed = 51; const g = new THREE.Group();
  box(8, .1, 8, std(0x2b2d30, .8), 0, -.05, 0, g); box(8, 4, .2, std(0x3b4148, .9), 0, 2, -1.2, g);
  box(2.4, .06, .8, std(0x5b5f66, .5, .3), 0, .9, -.6, g); box(2.4, .9, .1, std(0x3a3e44, .7), 0, .45, -.25, g);
  const mons = []; const camT = [];
  for (let i = 0; i < 4; i++) { const t = ctex(480, 270, () => { }); camT.push(t); const x = (i % 2 - .5) * .62, y = 1.25 + Math.floor(i / 2) * .4;
    rbox(.58, .36, .12, .01, std(0x141414, .5), x, y, -.95, g); const sc = mesh(new THREE.PlaneGeometry(.52, .3), new THREE.MeshBasicMaterial({ map: t, toneMapped: false }), x, y, -.885, g); mons.push(sc); }
  // tiny camera pointed at screens
  const cg = new THREE.Group(); cg.position.set(.15, .96, -.25); g.add(cg); rbox(.06, .04, .035, .006, std(0x2a2c30, .35, .5), 0, 0, 0, cg); plight(0xaecbff, .3, .6, .1, .15, .15, cg);
  const lens = cyl(.012, .012, .02, std(0x050505, .1, .8), 0, 0, -.025, cg, 16); lens.rotation.x = Math.PI / 2; const led = mesh(new THREE.SphereGeometry(.003, 8, 6), emi(0xff2020, 8), .022, .012, -.018, cg); cg.rotation.y = .05;
  plight(0x9fc2ff, 2.5, 4, 0, 1.4, -.5, g); g.add(new THREE.HemisphereLight(0x5a6e96, 0x181818, .8)); plight(0xffcf9a, 3, 5, 1.6, 2.6, .8, g);
  // tram stop (outside, far side)
  const ts = new THREE.Group(); ts.position.set(0, 0, -40); g.add(ts);
  return { g, fog: null, exp: 1.0, bloom: .7,
    up(t, s) { camT.forEach((tx, i) => { const c = tx.userData.g; c.fillStyle = '#4a4f55'; c.fillRect(0, 0, 480, 270); c.fillStyle = '#6a6f76'; c.fillRect(0, 170, 480, 100);
        c.fillStyle = '#3a3e43'; c.fillRect(60 + i * 30, 40, 70, 130); c.fillRect(300 - i * 20, 30, 90, 140);
        if (i === (s.who ?? 1)) { const x = 80 + ((t * 40) % 300); c.fillStyle = '#1e2124'; c.beginPath(); c.arc(x, 105, 11, 0, 7); c.fill(); c.fillRect(x - 13, 117, 26, 52); }
        for (let k = 0; k < 900; k++) { c.fillStyle = `rgba(255,255,255,${R(0, .12)})`; c.fillRect(R(0, 480), R(0, 270), 2, 1); }
        c.fillStyle = '#e8e8e8'; c.font = '20px Mono'; c.fillText('CAM ' + (i + 1), 12, 24); if (((t * 2) | 0) % 2 === 0) { c.fillStyle = '#e03030'; c.beginPath(); c.arc(462, 18, 6, 0, 7); c.fill(); }
        tx.needsUpdate = true; }); led.material.emissiveIntensity = s.rec ? (((t * 2) | 0) % 2 ? 2 : 10) : 0; }
  };
};
SETS.tram = (o) => {
  seed = 61; const g = new THREE.Group(); skyDome('#04060c', '#0c1424', '#141c2c', g);
  const gr = mesh(new THREE.PlaneGeometry(200, 200), std(0xffffff, .3, .1, { map: noiseTex('#17191d', '#2a2d32', [40, 40], 9000, 3) }), 0, 0, 0, g); gr.rotation.x = -Math.PI / 2;
  for (const x of [-1.6, -.1, 1.6, 3.1]) box(.08, .03, 200, std(0x9aa0a8, .2, 1), x, .015, 0, g);
  // shelter
  const sh = new THREE.Group(); sh.position.set(-5, 0, 0); g.add(sh); const glass = new THREE.MeshPhysicalMaterial({ color: 0x9fb0c0, roughness: .05, transmission: 0, transparent: true, opacity: .18 });
  box(4, 2.4, .04, glass, 0, 1.4, -.8, sh); box(.04, 2.4, 1.6, glass, -2, 1.4, 0, sh); box(4.3, .1, 1.9, std(0x2b2f35, .5, .6), 0, 2.65, 0, sh); box(3.9, .06, .3, emi(0xe8f0ff, 1.1), 0, 2.58, 0, sh);
  plight(0xdde8ff, 4, 7, 0, 2.3, 0, sh, true); for (const x of [-1.95, 1.95]) box(.06, 2.6, .06, std(0x2b2f35, .5, .6), x, 1.3, .9, sh);
  const ad = ctex(256, 512, (c, w, h) => { const gg = c.createLinearGradient(0, 0, 0, h); gg.addColorStop(0, '#f2c14e'); gg.addColorStop(1, '#d1495b'); c.fillStyle = gg; c.fillRect(0, 0, w, h); });
  box(1.1, 1.9, .06, emi(0xffffff, 1.2), 1.4, 1.3, -.78, sh).material = new THREE.MeshBasicMaterial({ map: ad, toneMapped: false });
  const tramSign = ctex(512, 128, (c, w, h) => { c.fillStyle = '#0f3d2a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 80px Osw'; c.fillText('H', 30, 95); c.font = '50px Osw'; c.fillText('Haltestelle', 120, 88); });
  box(.8, .2, .04, new THREE.MeshBasicMaterial({ map: tramSign }), -1.4, 2.9, .9, sh);
  const irina = figure(sh, -.6, .1, { s: .96, ry: .4, col: 0x101014 }); const smith = figure(g, -1.0, 3, { s: 1.04, ry: Math.PI + .7 });
  // tram
  const tram = new THREE.Group(); g.add(tram); const yel = std(0xf2c21a, .35, .2);
  rbox(2.5, 3.1, 28, .3, yel, 0, 1.75, 0, tram); box(2.52, 1.0, 26, emi(0xfff2d8, 1.6), 0, 2.3, 0, tram); box(2.54, .2, 28, std(0x222222, .6), 0, .35, 0, tram);
  box(2.0, .3, .1, emi(0xffffff, 6), 0, 1.0, 14.05, tram);
  plight(0x9fb6ff, 6, 50, 10, 10, 10, g); g.add(new THREE.HemisphereLight(0x3a4e78, 0x0a0a0a, 1.2));
  for (let i = 0; i < 6; i++) streetLamp(g, 7, -40 + i * 16, 1, -1);
  for (let i = 0; i < 14; i++) { const b = box(R(8, 14), R(12, 26), 10, std(0x1a1d24, .9), R(-60, -14), 0, -20 + i * 12 - 60, g); b.position.y = b.geometry.parameters.height / 2;
    for (let k = 0; k < 18; k++) box(1, 1.2, .1, rnd() < .4 ? emi(0xffcf8a, 1) : std(0x0a0c10), b.position.x + R(-3, 3), R(2, b.geometry.parameters.height - 1), b.position.z + 5.05, g); }
  return { g, fog: new THREE.FogExp2(0x0b111c, .025), exp: 1.1, bloom: .8,
    up(t, s) { tram.position.set(.75, 0, s.tram ? lerp(-80, 0, ease(Math.min(1, t / (s.tram)))) : -400); irina.visible = s.irina !== false; } };
};
// woods (dead drop)
SETS.woods = (o) => {
  seed = 71; const g = new THREE.Group(); skyDome('#1d2433', '#4b4f5e', '#7c6a5c', g);
  const leaf = ctex(1024, 1024, (c, w, h) => { c.fillStyle = '#2b2216'; c.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { c.fillStyle = ['#6a3f1c', '#8a5a26', '#4a3a1e', '#7a4a20', '#3c2f1a'][(rnd() * 5) | 0]; c.save(); c.translate(R(0, w), R(0, h)); c.rotate(R(0, 6)); c.beginPath(); c.ellipse(0, 0, R(5, 12), R(3, 6), 0, 0, 7); c.fill(); c.restore(); } }, [60, 60]);
  const gr = mesh(new THREE.PlaneGeometry(200, 200), std(0xffffff, .95, 0, { map: leaf }), 0, 0, 0, g); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true;
  const bark = noiseTex('#3a3026', '#1a140f', [1, 4], 3000, 4);
  for (let i = 0; i < 160; i++) { let x = R(-50, 50), z = R(-60, 30); if (Math.abs(x) < 2.5 && z > -3 && z < 3) continue; const s = R(.7, 1.4); const tr = cyl(.14 * s, .22 * s, 14, std(0xffffff, .95, 0, { map: bark }), x, 7, z, g, 10); tr.castShadow = true; }
  const log = cyl(.28, .32, 4, std(0xffffff, .95, 0, { map: bark }), -.4, .26, -.3, g, 16); log.rotation.z = Math.PI / 2; log.rotation.y = .3; log.castShadow = true; log.receiveShadow = true;
  for (let i = 0; i < 18; i++) { const r = mesh(new THREE.DodecahedronGeometry(R(.1, .4), 0), std(0x55524c, .9), R(-4, 4), 0, R(-4, 4), g); r.scale.y = .6; }
  // sandwich: two triangular half-slices
  const sw = new THREE.Group(); sw.position.set(.35, .03, .35); sw.rotation.y = .5; g.add(sw);
  const triShape = new THREE.Shape(); triShape.moveTo(-.06, -.06); triShape.lineTo(.06, -.06); triShape.lineTo(-.06, .06); triShape.closePath();
  const tg = new THREE.ExtrudeGeometry(triShape, { depth: .012, bevelEnabled: true, bevelSize: .004, bevelThickness: .004, bevelSegments: 2 }); tg.rotateX(-Math.PI / 2);
  const crust = std(0xa8692e, .85), crumb = std(0xe8cf98, .95); mesh(tg, crust, 0, 0, 0, sw); mesh(tg, crumb, .002, .0, .002, sw).scale.set(.94, 1.06, .94); mesh(tg, std(0x8a4a1a, .55), .001, .016, .001, sw).scale.set(.95, .45, .95); mesh(tg, crust, 0, .022, 0, sw); mesh(tg, crumb, .002, .022, .002, sw).scale.set(.94, 1.06, .94);
  const plastic = null && mesh(new THREE.BoxGeometry(.15, .05, .15), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .1, transparent: true, opacity: .22 }), 0, .015, 0, sw);
  const sd = rbox(.024, .002, .032, .001, std(0x1d3b8a, .35, .3), .045, .02, -.035, sw); sd.rotation.y = .7;
  const sdLab = mesh(new THREE.PlaneGeometry(.022, .03), new THREE.MeshBasicMaterial({ map: ctex(64, 96, (c) => { c.fillStyle = '#2a50c0'; c.fillRect(0, 0, 64, 96); c.fillStyle = '#fff'; c.font = 'bold 22px Osw'; c.fillText('SD', 18, 50); }) }), 0, 0, 0, sd); sdLab.rotation.x = -Math.PI / 2; sdLab.position.y = .0012;
  // gum packet + bandaid
  const gumT = ctex(256, 128, (c, w, h) => { c.fillStyle = '#2e9e5b'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.fillRect(0, 50, w, 28); c.fillStyle = '#2e9e5b'; c.font = 'bold 26px Osw'; c.fillText('MINT GUM', 60, 74); });
  const gum = rbox(.08, .012, .03, .003, new THREE.MeshStandardMaterial({ map: gumT, roughness: .5 }), -.9, .03, .6, g); gum.rotation.y = -.4;
  const baT = ctex(256, 128, (c, w, h) => { c.fillStyle = '#f2ece0'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8202a'; c.fillRect(0, 0, w, 22); c.fillRect(0, h - 22, w, 22); c.fillStyle = '#c8202a'; c.font = 'bold 30px Osw'; c.fillText('BANDAGE', 64, 76); });
  const ba = rbox(.09, .004, .035, .002, new THREE.MeshStandardMaterial({ map: baT, roughness: .7 }), -.5, .03, .95, g); ba.rotation.y = .9;
  // flashlights (agents waiting)
  const beams = []; for (const [x, z, ry] of [[-6, -8, .5], [5, -10, -.4], [8, 4, -1.7]]) { const f = figure(g, x, z, { ry, s: 1 }); const sp = new THREE.SpotLight(0xf0f4ff, 0, 30, .22, .4, 1.5); sp.position.set(x, 1.3, z); sp.target.position.set(.3, 0, .3); g.add(sp, sp.target);
    const cone = mesh(new THREE.ConeGeometry(1.4, 9, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xcfe0ff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }), 0, 0, 0, g);
    cone.position.copy(new THREE.Vector3(x, 1.3, z).lerp(new THREE.Vector3(.3, 0, .3), .45)); cone.lookAt(.3, 0, .3); cone.rotateX(-Math.PI / 2); beams.push([sp, cone, f]); }
  const sun = new THREE.DirectionalLight(0xffc49a, .7); sun.position.set(-20, 8, -30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); g.add(sun);
  g.add(new THREE.HemisphereLight(0x8090b8, 0x3a2c1e, 1.4)); plight(0xc8d4ff, 3, 4, 1.2, 1.2, 1.4, g);
  return { g, fog: new THREE.FogExp2(0x4a4c56, .05), exp: 1.0, bloom: .5,
    up(t, s) { gum.visible = !!s.gum; ba.visible = !!s.gum; beams.forEach(([sp, cone, f], i) => { const on = s.agents ? Math.min(1, Math.max(0, (t - (s.agents[0] || 0) - i * .4) * 2)) : 0; sp.intensity = on * 60; cone.visible = false; f.visible = !!s.agents || (i === 0 && !!s.watch); }); } };
};
// Denver train station hall
SETS.station = (o) => {
  seed = 81; const g = new THREE.Group();
  const marble = ctex(512, 512, (c, w, h) => { c.fillStyle = '#c9b89a'; c.fillRect(0, 0, w, h); for (let i = 0; i < 64; i++) for (let k = 0; k < 64; k++) if ((i + k) % 2) { c.fillStyle = 'rgba(60,40,20,.18)'; c.fillRect(i * 8, k * 8, 8, 8); } }, [12, 12]);
  const fl = box(60, .1, 40, std(0xffffff, .25, 0, { map: marble }), 0, -.05, 0, g); fl.receiveShadow = true;
  const wallM = std(0xd8c7a8, .8);
  box(60, 22, .5, wallM, 0, 11, -14, g); box(60, 22, .5, wallM, 0, 11, 14, g); box(.5, 22, 28, wallM, -24, 11, 0, g); box(.5, 22, 28, wallM, 24, 11, 0, g);
  box(60, .5, 28, std(0x9c8a6a, .8), 0, 22, 0, g);
  // arched windows (daylight)
  for (const x of [-16, 0, 16]) { box(9, 12, .2, emi(0xeaf2ff, .9), x, 12, -13.7, g); const arch = mesh(new THREE.CircleGeometry(4.5, 32, 0, Math.PI), emi(0xeaf2ff, .9), x, 18, -13.68, g);
    for (let k = -3; k <= 3; k++) box(.12, 12, .25, std(0x3a3226, .6), x + k * 1.3, 12, -13.6, g); for (let y = 7; y < 18; y += 2) box(9, .12, .25, std(0x3a3226, .6), x, y, -13.6, g);
    const sp = new THREE.SpotLight(0xfff1dc, 90, 60, .5, .6, 1.2); sp.position.set(x, 16, -12); sp.target.position.set(x * .5, 0, 4); sp.castShadow = x === 0; if (sp.castShadow) sp.shadow.mapSize.set(2048, 2048); g.add(sp, sp.target); }
  // chandeliers
  for (const x of [-12, 0, 12]) { cyl(.02, .02, 6, std(0x222), x, 19, 2, g, 6); const ch = mesh(new THREE.TorusGeometry(1.2, .06, 8, 32), std(0x6b5530, .4, .8), x, 16, 2, g); ch.rotation.x = Math.PI / 2;
    for (let k = 0; k < 8; k++) mesh(new THREE.SphereGeometry(.12, 10, 8), emi(0xffd9a0, 4), x + Math.cos(k * .785) * 1.2, 16.15, 2 + Math.sin(k * .785) * 1.2, g); plight(0xffd29a, 30, 18, x, 15, 2, g); }
  // benches rows
  const bw = std(0x5a3518, .5);
  for (let r = -2; r <= 2; r++) for (const x of [-9, 9]) { const b = new THREE.Group(); b.position.set(x, 0, r * 3.2); g.add(b); box(12, .08, .7, bw, 0, .48, 0, b); box(12, .9, .08, bw, 0, .95, -.35, b); for (const lx of [-5.5, 0, 5.5]) box(.1, .48, .6, std(0x2a1a0e), lx, .24, 0, b); }
  // the lone man with laptop
  const man = figure(g, 6, 3.05, { ry: 0, col: 0x0a0b0e }); man.scale.y = .78; man.position.y = 0; // seated-ish read
  const lap = new THREE.Group(); lap.position.set(6, .64, 3.5); g.add(lap);
  rbox(.34, .015, .24, .004, std(0x3a3d42, .3, .7), 0, 0, 0, lap); const scrT = ctex(640, 400, () => { });
  const lid = new THREE.Group(); lid.position.set(0, 0, -.12); lap.add(lid); lid.rotation.x = -.25; rbox(.34, .23, .01, .004, std(0x3a3d42, .3, .7), 0, .115, 0, lid);
  const scr = mesh(new THREE.PlaneGeometry(.31, .2), new THREE.MeshBasicMaterial({ map: scrT, toneMapped: false }), 0, .115, .006, lid);
  plight(0x9ec8ff, 1.5, 2, 6, .85, 3.6, g);
  // clock
  const clk = ctex(512, 512, (c, w, h) => { c.fillStyle = '#f3ecdc'; c.beginPath(); c.arc(256, 256, 240, 0, 7); c.fill(); c.strokeStyle = '#2a2a2a'; c.lineWidth = 14; c.stroke(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; c.fillStyle = '#222'; c.fillRect(256 + Math.cos(a) * 200 - 6, 256 + Math.sin(a) * 200 - 6, 12, 12); } });
  const clock = mesh(new THREE.CircleGeometry(1.4, 48), new THREE.MeshStandardMaterial({ map: clk, roughness: .5 }), 0, 14, -13.6, g);
  const hh = box(.08, .8, .02, std(0x111), 0, 14, -13.5, g), mm = box(.05, 1.15, .02, std(0x111), 0, 14, -13.49, g); hh.geometry.translate(0, .4, 0); mm.geometry.translate(0, .55, 0);
  const walkers = []; for (let i = 0; i < 7; i++) walkers.push(figure(g, R(-20, 20), R(-11, -6), { ry: rnd() < .5 ? Math.PI / 2 : -Math.PI / 2, col: 0x1a1612, hat: rnd() < .3 }));
  const brd = ctex(1024, 256, (c, w, h) => { c.fillStyle = '#0d0f12'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2b733'; c.font = 'bold 64px Osw'; c.fillText('DEPARTURES', 40, 80); c.font = '40px Mono'; ['10:15  WINTER PARK', '11:02  AIRPORT', '11:40  BOULDER'].forEach((l, i) => c.fillText(l, 40, 140 + i * 42)); });
  box(8, 2, .1, new THREE.MeshBasicMaterial({ map: brd, toneMapped: false }), 14, 6, -13.5, g);
  for (const x of [-20, -8, 8, 20]) cyl(.6, .7, 22, std(0xcbb89a, .7), x, 11, -12.6, g, 24);
  g.add(new THREE.HemisphereLight(0xfff0dc, 0x3a2a1a, .6));
  return { g, fog: new THREE.FogExp2(0x8a7a62, .004), exp: .85, bloom: .4,
    up(t, s) { const c = scrT.userData.g; c.fillStyle = '#e9edf2'; c.fillRect(0, 0, 640, 400); c.fillStyle = '#2b3442'; c.fillRect(0, 0, 640, 46); c.fillStyle = '#fff'; c.font = '24px Mono'; c.fillText('secure transfer', 20, 31);
      const k = s.upload ? Math.min(1, Math.max(0, (t - s.upload[0]) / (s.upload[1] - s.upload[0]))) : 0; const files = ['file_01', 'file_02', 'file_03', 'file_04', 'letter_ru'];
      files.forEach((f, i) => { const fk = Math.min(1, Math.max(0, k * 5 - i)); c.fillStyle = '#333'; c.font = '24px Mono'; c.fillText(f, 30, 100 + i * 56); c.fillStyle = '#cfd5dd'; c.fillRect(220, 82 + i * 56, 380, 22); c.fillStyle = fk >= 1 ? '#2e8b57' : '#3a6fd8'; c.fillRect(220, 82 + i * 56, 380 * fk, 22); });
      if (s.letter) { c.fillStyle = '#fbf8ef'; c.fillRect(0, 46, 640, 354); c.fillStyle = '#111'; c.font = 'bold 58px Mono'; c.fillText('Мои друзья!', 40, 150); c.fillStyle = '#9aa'; for (let i = 0; i < 4; i++) c.fillRect(40, 200 + i * 40, R(380, 560), 14); }
      scrT.needsUpdate = true; mm.rotation.z = -t * .1 - 1; hh.rotation.z = -t * .01 - 2.4; man.visible = s.man !== false; walkers.forEach((w, i) => { const d = w.rotation.y > 0 ? 1 : -1; w.userData.x0 ??= w.position.x; w.position.x = ((w.userData.x0 + d * t * 1.2 + 90) % 60) - 30; w.userData.walk(t + i); }); }
  };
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
  const c = shot.cam, d = shot.dur || 4; const k = ease(Math.min(1, Math.max(0, t / d)) * .92 + .04) ; const kl = (shot.linear ? Math.min(1, t / d) : k);
  const p = V(c.p0).lerp(V(c.p1 || c.p0), kl), l = V(c.l0).lerp(V(c.l1 || c.l0), kl);
  const sh = shot.shake ?? .004; p.x += Math.sin(t * 1.3) * sh + Math.sin(t * 3.1) * sh * .4; p.y += Math.sin(t * 1.7 + 1) * sh; l.x += Math.sin(t * .9 + 2) * sh * 2;
  cam.position.copy(p); cam.lookAt(l); cam.fov = lerp(c.f0 || 40, c.f1 || c.f0 || 40, kl); cam.updateProjectionMatrix();
  cur.up(t + (shot.t0 || 0), shot.o || {}); grade.uniforms.fade.value = 0;
  composer.render();
  return true;
};
await Promise.all(['40px Osw','bold 40px Osw','40px Hand','20px Mono'].map(f => document.fonts.load(f)));
window.ready = true;
