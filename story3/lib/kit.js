// Shared building blocks for story3 scenes: materials, lights, rooms, props, 3D text, labels,
// a cartoon character with face + poses, particles, easing and camera helpers.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export { THREE, RoundedBoxGeometry, mergeGeometries };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
export { V3 };

// ------------------------------------------------------------------ maths
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const easeOut = x => 1 - Math.pow(1 - clamp(x), 3);
export const easeIn = x => Math.pow(clamp(x), 3);
export const easeIO = x => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const back = x => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
export const elastic = x => { x = clamp(x); return x === 0 || x === 1 ? x : Math.pow(2, -9 * x) * Math.sin((x * 10 - 0.75) * 2.094) + 1; };
export const pulse = (t, at, len) => clamp(1 - Math.abs(t - at) / len);
export function rng(seed = 1) {           // deterministic: every frame of every part renders the same world
  let a = seed >>> 0;
  return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
// keyframed path through [t, [x,y,z]] pairs with eased segments
export function track(keys, t, ease = easeIO) {
  if (t <= keys[0][0]) return V3(...keys[0][1]);
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const [t0, a] = keys[i - 1], [t1, b] = keys[i], k = ease((t - t0) / (t1 - t0));
    return V3(lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k));
  }
  return V3(...keys[keys.length - 1][1]);
}
// hand-held feel + impact shake; call after placing the camera
export function shake(camera, t, amp = 0.01, hit = 0) {
  const n = (f, p) => Math.sin(t * f + p) * 0.6 + Math.sin(t * f * 2.3 + p * 1.7) * 0.4;
  const a = amp + hit;
  camera.position.x += n(1.7, 0.3) * a; camera.position.y += n(2.1, 1.1) * a;
  camera.rotation.z += n(1.3, 2.2) * a * 0.6;
}

// ------------------------------------------------------------------ materials + textures
export const std = (color, rough = 0.5, metal = 0, extra = {}) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra });
export const gold = () => new THREE.MeshPhysicalMaterial({ color: '#f0b23c', roughness: 0.2, metalness: 1,
  clearcoat: 0.3, clearcoatRoughness: 0.2, emissive: '#2a1500', emissiveIntensity: 0.1 });
export const steel = (c = '#a9b2bc', r = 0.32) => std(c, r, 0.9);

function canvas(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4;
  return tx;
}
export function noiseTex(base = '#7d7b77', spread = 26, seed = 3, w = 256) {
  const r = rng(seed);
  const tx = canvas(w, w, (g) => {
    g.fillStyle = base; g.fillRect(0, 0, w, w);
    for (let i = 0; i < w * 6; i++) {
      const v = (r() - 0.5) * spread, s = 1 + r() * 5;
      g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${v > 0 ? 255 : 0},${Math.abs(v) / 255})`;
      g.fillRect(r() * w, r() * w, s, s);
    }
  });
  tx.wrapS = tx.wrapT = THREE.RepeatWrapping; return tx;
}
export function concrete(color = '#8a8680', rep = 4, seed = 3) {
  const t = noiseTex(color, 40, seed); t.repeat.set(rep, rep);
  return std('#ffffff', 0.85, 0, { map: t });
}
export function tiles(color = '#6c6f74', line = '#4a4c50', rep = 8) {
  const t = canvas(256, 256, (g, w) => { g.fillStyle = color; g.fillRect(0, 0, w, w);
    g.strokeStyle = line; g.lineWidth = 6; g.strokeRect(0, 0, w, w); });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep);
  return std('#ffffff', 0.55, 0.05, { map: t });
}
// flat label: text on a rounded tag, as a plane (Anton is loaded by the engine)
export function label(text, { h = 0.3, color = '#ffffff', bg = null, pad = 0.25, font = 'Anton', stroke = 0, emissive = 0 } = {}) {
  const px = 160, ctx0 = document.createElement('canvas').getContext('2d');
  ctx0.font = `${px}px ${font}`; const tw = ctx0.measureText(text).width;
  const W = Math.ceil(tw + px * pad * 2), H = Math.ceil(px * 1.35);
  const tx = canvas(W, H, (g) => {
    if (bg) { g.fillStyle = bg; const r = H * 0.22; g.beginPath(); g.roundRect(0, 0, W, H, r); g.fill(); }
    g.font = `${px}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    if (stroke) { g.lineWidth = stroke; g.strokeStyle = '#000'; g.strokeText(text, W / 2, H * 0.54); }
    g.fillStyle = color; g.fillText(text, W / 2, H * 0.54);
  });
  const m = new THREE.MeshStandardMaterial({ map: tx, transparent: !bg, roughness: 0.6,
    emissive: emissive ? '#ffffff' : '#000000', emissiveMap: emissive ? tx : null, emissiveIntensity: emissive });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(h * W / H, h), m);
  return mesh;
}
let FONT = null;
export async function loadFont() {
  if (!FONT) FONT = new FontLoader().parse(await (await fetch('/story3/assets/anton.typeface.json')).json());
  return FONT;
}
export function text3d(text, { size = 0.5, depth = 0.12, mat = null, bevel = true } = {}) {
  const g = new TextGeometry(text, { font: FONT, size, depth, curveSegments: 6, bevelEnabled: bevel,
    bevelThickness: size * 0.04, bevelSize: size * 0.025, bevelSegments: 3 });
  g.computeBoundingBox(); const b = g.boundingBox;
  g.translate(-(b.max.x + b.min.x) / 2, -(b.max.y + b.min.y) / 2, -depth / 2);
  const m = new THREE.Mesh(g, mat || std('#fff1d6', 0.4)); m.castShadow = true; return m;
}

// ------------------------------------------------------------------ world
export function skyDome(scene, top = '#13203d', bottom = '#5c3d24', r = 120) {
  const sky = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(top) }, bot: { value: new THREE.Color(bottom) } },
    vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'uniform vec3 top, bot; varying vec3 p; void main(){ gl_FragColor = vec4(mix(bot, top, smoothstep(-0.25, 0.6, p.y)), 1.); }',
  }));
  sky.renderOrder = -1; scene.add(sky); return sky;
}
export function keyLight(scene, { color = '#fff0d8', energy = 3, pos = [4, 9, 6], size = 8, map = 2048 } = {}) {
  const l = new THREE.DirectionalLight(color, energy); l.position.set(...pos); l.castShadow = true;
  Object.assign(l.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 0.5, far: 60 });
  l.shadow.mapSize.set(map, map); l.shadow.bias = -0.0003; l.shadow.normalBias = 0.02; l.shadow.radius = 3;
  scene.add(l); scene.add(l.target); return l;
}
export function rimLight(scene, color = '#7fb0ff', energy = 2, pos = [-6, 5, -6]) {
  const l = new THREE.DirectionalLight(color, energy); l.position.set(...pos); scene.add(l); return l;
}
export function hemi(scene, sky = '#9bb8ff', ground = '#3a2a1a', k = 0.45) {
  const l = new THREE.HemisphereLight(sky, ground, k); scene.add(l); return l;
}
// a vault room: concrete walls, tiled floor, glowing ceiling strips, warm pools of light
export function vaultRoom(scene, { w = 16, d = 24, h = 5.5, z = 0, lights = true } = {}) {
  const g = new THREE.Group(); g.position.z = z;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(w, d), tiles('#44474c', '#2f3134', w / 1.2));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.add(floor);
  const wallM = concrete('#5c5852', 3, 7);
  for (const [px, ry, len] of [[-w / 2, Math.PI / 2, d], [w / 2, -Math.PI / 2, d]]) {
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(len, h), wallM); wall.position.set(px, h / 2, 0); wall.rotation.y = ry;
    wall.receiveShadow = true; g.add(wall);
  }
  const back = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); back.position.set(0, h / 2, -d / 2); g.add(back);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(w, d), std('#3b3a38', 0.9)); ceil.rotation.x = Math.PI / 2; ceil.position.y = h; g.add(ceil);
  const strip = new THREE.MeshStandardMaterial({ color: '#fff3dc', emissive: '#ffe9c4', emissiveIntensity: 1.6 });
  for (let zz = -d / 2 + 2; zz < d / 2; zz += 4) for (const xx of [-w / 4, w / 4]) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.05, 2.2), strip); s.position.set(xx, h - 0.03, zz); g.add(s);
    if (lights && Math.abs(zz) < (lights === true ? 5 : lights)) { const p = new THREE.PointLight('#ffd29a', 3.5, 8, 1.8); p.position.set(xx, h - 0.4, zz); g.add(p); }
  }
  scene.add(g); return g;
}

// ------------------------------------------------------------------ props
let BAR = null;
export function barGeo() {      // trapezoid gold bar, ~ real 400 oz proportions, 0.36 long
  if (BAR) return BAR;
  const s = new THREE.Shape(); const bw = 0.095, tw = 0.075, h = 0.05;
  s.moveTo(-bw, 0); s.lineTo(bw, 0); s.lineTo(tw, h); s.lineTo(-tw, h); s.lineTo(-bw, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.3, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.008, bevelSegments: 2, steps: 1 });
  g.translate(0, 0.008, -0.15); g.rotateY(Math.PI / 2); g.computeVertexNormals();
  BAR = g; return g;
}
// pallet of bars: [nx along x, nz along z, layers], criss-cross like a real stack
export function barStack(n = [3, 4, 5], mat = null) {
  const [nx, nz, nl] = n, geo = barGeo(), list = [], m4 = new THREE.Matrix4();
  for (let l = 0; l < nl; l++) for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
    const odd = l % 2 === 1;
    const x = odd ? (j - (nz - 1) / 2) * 0.2 * (nx * 0.34 / (nz * 0.2)) * 0.98 : (i - (nx - 1) / 2) * 0.34;
    const z = odd ? (i - (nx - 1) / 2) * 0.34 * (nz * 0.2 / (nx * 0.34)) : (j - (nz - 1) / 2) * 0.2;
    m4.makeRotationY(odd ? Math.PI / 2 : 0).setPosition(x, l * 0.07, z); list.push(m4.clone());
  }
  const im = new THREE.InstancedMesh(geo, mat || gold(), list.length);
  list.forEach((m, k) => im.setMatrixAt(k, m)); im.castShadow = im.receiveShadow = true; return im;
}
// wire-mesh panel (one textured plane with alpha) — cheap, reads as a real cage
let MESH_TX = null;
export function meshPanel(w, h, color = '#69717a') {
  if (!MESH_TX) {
    MESH_TX = canvas(128, 128, (g, s) => { g.clearRect(0, 0, s, s); g.strokeStyle = '#fff'; g.lineWidth = 6;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(s, s); g.moveTo(s, 0); g.lineTo(0, s); g.stroke(); g.strokeRect(0, 0, s, s); });
    MESH_TX.wrapS = MESH_TX.wrapT = THREE.RepeatWrapping; MESH_TX.colorSpace = THREE.NoColorSpace;
  }
  const t = MESH_TX.clone(); t.needsUpdate = true; t.repeat.set(w / 0.22, h / 0.22);
  const m = new THREE.MeshStandardMaterial({ color, metalness: 0.85, roughness: 0.35, alphaMap: t, alphaTest: 0.5, side: THREE.DoubleSide });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.castShadow = true; return p;
}
// a numbered gold compartment: frame, mesh sides + door, stacks inside, lock set on the door
export function cage({ w = 2.2, d = 1.6, h = 2.4, num = null, fill = 2, door = true, color = '#69717a', seed = 1 } = {}) {
  const g = new THREE.Group(), fm = steel('#8e979f', 0.4), r = rng(seed);
  const post = new THREE.BoxGeometry(0.06, h, 0.06);
  for (const [x, z] of [[-w / 2, -d / 2], [w / 2, -d / 2], [-w / 2, d / 2], [w / 2, d / 2]]) {
    const p = new THREE.Mesh(post, fm); p.position.set(x, h / 2, z); p.castShadow = true; g.add(p);
  }
  for (const y of [0.03, h]) for (const [x, z, ww, dd] of [[0, -d / 2, w, 0.05], [0, d / 2, w, 0.05], [-w / 2, 0, 0.05, d], [w / 2, 0, 0.05, d]]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(ww, 0.05, dd), fm); b.position.set(x, y, z); g.add(b);
  }
  const back = meshPanel(w, h, color); back.position.set(0, h / 2, -d / 2); g.add(back);
  for (const s of [-1, 1]) { const p = meshPanel(d, h, color); p.rotation.y = Math.PI / 2; p.position.set(s * w / 2, h / 2, 0); g.add(p); }
  const doorG = new THREE.Group(); doorG.position.set(-w / 2, 0, d / 2); g.add(doorG);
  if (door) { const dp = meshPanel(w, h, color); dp.position.set(w / 2, h / 2, 0); doorG.add(dp); }
  const stacks = [];
  for (let i = 0; i < fill; i++) {
    const s = barStack([3, 3, 3 + Math.floor(r() * 4)]);
    s.position.set((i - (fill - 1) / 2) * (w / fill), 0.06, -0.1 + (r() - 0.5) * 0.2); s.rotation.y = (r() - 0.5) * 0.1;
    const pal = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.06, 0.75), std('#6d4b2d', 0.8)); pal.position.y = -0.03; s.add(pal);
    g.add(s); stacks.push(s);
  }
  let tag = null;
  if (num !== null) { tag = label(String(num), { h: 0.32, color: '#111', bg: '#f2d27a' }); tag.position.set(0, h - 0.3, d / 2 + 0.03); g.add(tag); }
  const locks = lockSet(); locks.position.set(w - 0.25, 1.15, 0.03); doorG.add(locks);
  g.userData = { door: doorG, stacks, tag, locks }; return g;
}
export function padlock() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.14, 0.06, 3, 0.02), std('#c9a23a', 0.3, 0.9)); g.add(body);
  const sh = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.013, 8, 24, Math.PI), steel()); sh.position.y = 0.07; g.add(sh);
  g.userData.shackle = sh; return g;
}
export function dial() {
  const g = new THREE.Group();
  const d = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.065, 0.03, 32), std('#202326', 0.3, 0.6)); d.rotation.x = Math.PI / 2; g.add(d);
  const k = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.05, 0.01), std('#f4f4f4', 0.4)); k.position.set(0, 0.03, 0.02); g.add(k);
  g.userData.knob = d; return g;
}
export function seal() {
  const s = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.02, 24), std('#b3261e', 0.45)); s.rotation.x = Math.PI / 2; return s;
}
export function lockSet() {
  const g = new THREE.Group(), p = padlock(), d1 = dial(), d2 = dial(), s = seal();
  p.position.set(0, 0.25, 0.04); d1.position.set(0, 0.03, 0.03); d2.position.set(0, -0.15, 0.03); s.position.set(0, -0.32, 0.03);
  g.add(p, d1, d2, s); g.userData = { parts: [p, d1, d2, s] }; return g;
}
export function cart() {
  const g = new THREE.Group(), m = steel('#5d6670', 0.45);
  const bed = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.06, 0.6, 2, 0.02), m); bed.position.y = 0.32; g.add(bed);
  for (const [x, z] of [[-0.42, -0.24], [0.42, -0.24], [-0.42, 0.24], [0.42, 0.24]]) {
    const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 20), std('#1d1f22', 0.7)); wh.rotation.x = Math.PI / 2;
    wh.position.set(x, 0.1, z); g.add(wh);
  }
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.02, 8, 24, Math.PI), m); handle.rotation.y = Math.PI / 2;
  handle.position.set(-0.5, 0.62, 0); handle.rotation.z = 0; g.add(handle);
  const leg = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.32, 0.03), m);
  for (const z of [-0.28, 0.28]) { const l = leg.clone(); l.position.set(-0.5, 0.48, z); g.add(l); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}

// ------------------------------------------------------------------ particles
export function sparks(scene, { n = 140, color = '#ffd27a', size = 0.04, origin = [0, 1, 0], speed = 3, up = 2.5, g = 6, seed = 5 } = {}) {
  const r = rng(seed), pos = new Float32Array(n * 3), vel = [];
  for (let i = 0; i < n; i++) vel.push([(r() - 0.5) * speed, up * (0.5 + r()), (r() - 0.5) * speed]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color, size, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false; scene.add(pts);
  return (t, life = 1.4) => {     // t = seconds since burst (negative = hidden)
    mat.opacity = t < 0 ? 0 : clamp(1 - t / life);
    const s = Math.max(0, t);
    for (let i = 0; i < n; i++) { const v = vel[i];
      pos[i * 3] = origin[0] + v[0] * s; pos[i * 3 + 1] = origin[1] + v[1] * s - g * 0.5 * s * s; pos[i * 3 + 2] = origin[2] + v[2] * s; }
    geo.attributes.position.needsUpdate = true;
  };
}
// floating dust motes catching the light
export function dust(scene, { n = 300, box = [8, 4, 8], center = [0, 2, 0], seed = 9, size = 0.018, color = '#ffe7b8' } = {}) {
  const r = rng(seed), base = [], pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) base.push([center[0] + (r() - 0.5) * box[0], center[1] + (r() - 0.5) * box[1], center[2] + (r() - 0.5) * box[2], r() * 6.28]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false }));
  pts.frustumCulled = false; scene.add(pts);
  return (t) => { for (let i = 0; i < n; i++) { const b = base[i];
      pos[i * 3] = b[0] + Math.sin(t * 0.3 + b[3]) * 0.15; pos[i * 3 + 1] = b[1] + Math.sin(t * 0.21 + b[3] * 2) * 0.12; pos[i * 3 + 2] = b[2] + Math.cos(t * 0.25 + b[3]) * 0.15; }
    geo.attributes.position.needsUpdate = true; };
}
// expanding ring on the floor (impact / emphasis)
export function ripple(scene, at = [0, 0.02, 0], color = '#ffd27a') {
  const m = new THREE.MeshBasicMaterial({ color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 64), m); ring.rotation.x = -Math.PI / 2; ring.position.set(...at); scene.add(ring);
  return (t, life = 0.8, size = 3) => { const k = clamp(t / life); ring.visible = t >= 0 && t < life;
    ring.scale.setScalar(0.1 + size * easeOut(k)); m.opacity = 1 - k; };
}

// ------------------------------------------------------------------ cartoon character
// Big head, mitten hands, face with brows/eyes/lids/mouth. Pose by setting joint angles each frame.
export function character({ skin = '#e9b48c', shirt = '#2f5fd0', pants = '#262b36', hair = '#2b1d14', hat = null, tie = null, scale = 1 } = {}) {
  const S = std(skin, 0.55), SH = std(shirt, 0.75), P = std(pants, 0.8), shoe = std('#1b1b1d', 0.45),
    H = std(hair, 0.75), dark = std('#141414', 0.3), white = std('#ffffff', 0.2);
  const root = new THREE.Group(); root.scale.setScalar(scale);
  const hips = new THREE.Group(); hips.position.y = 0.92; root.add(hips);
  const spine = new THREE.Group(); hips.add(spine);
  const prof = [[0, -0.06], [0.19, -0.05], [0.235, 0.05], [0.25, 0.25], [0.255, 0.45], [0.22, 0.56], [0.12, 0.62], [0, 0.63]].map(p => new THREE.Vector2(p[0], p[1]));
  const torso = new THREE.Mesh(new THREE.LatheGeometry(prof, 36), SH); torso.scale.z = 0.72; spine.add(torso);
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.06, 32), dark); belt.scale.z = 0.74; belt.position.y = -0.02; spine.add(belt);
  if (tie) { const tm = std(tie, 0.5); const tt = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.3, 4), tm); tt.rotation.x = Math.PI;
    tt.position.set(0, 0.42, 0.185); tt.rotation.y = Math.PI / 4; tt.scale.z = 0.3; spine.add(tt); }
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.1, 16), S); neck.position.y = 0.64; spine.add(neck);
  const head = new THREE.Group(); head.position.y = 0.68; spine.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.27, 48, 32), S); skull.scale.set(1, 1.04, 0.96); skull.position.y = 0.26; head.add(skull);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.055, 16, 12), S); e.scale.x = 0.5; e.position.set(0.265 * s, 0.25, 0); head.add(e); }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.045, 20, 14), S); nose.scale.set(1, 0.9, 1.1); nose.position.set(0, 0.23, 0.26); head.add(nose);
  if (hat === 'cap') {
    const capM = std(shirt === '#2f5fd0' ? '#223f8f' : shirt, 0.6);
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.285, 40, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), capM); cap.position.y = 0.29; head.add(cap);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.025, 32, 1, false, -Math.PI / 2, Math.PI), capM);
    brim.position.set(0, 0.42, 0.2); brim.rotation.x = 0.12; head.add(brim);
    const badge = new THREE.Mesh(new THREE.CircleGeometry(0.04, 20), std('#f2c94c', 0.3, 0.8)); badge.position.set(0, 0.47, 0.245); badge.rotation.x = -0.45; head.add(badge);
  } else if (hat !== 'none') {
    const hr = new THREE.Mesh(new THREE.SphereGeometry(0.285, 40, 16, 0, Math.PI * 2, 0, Math.PI * 0.38), H); hr.position.set(0, 0.28, -0.02); hr.rotation.x = -0.25; head.add(hr);
  }
  const face = { eyes: [], pupils: [], lids: [], brows: [] };
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(0.095 * s, 0.31, 0.215); head.add(eg);
    const ew = new THREE.Mesh(new THREE.SphereGeometry(0.068, 24, 16), white); ew.scale.z = 0.55; eg.add(ew);
    const pu = new THREE.Mesh(new THREE.SphereGeometry(0.033, 16, 12), dark); pu.position.z = 0.03; eg.add(pu);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), new THREE.MeshBasicMaterial({ color: '#fff' })); hl.position.set(0.012, 0.012, 0.03); pu.add(hl);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.072, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), S); lid.scale.z = 0.6; eg.add(lid);
    const br = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.024, 0.025, 2, 0.01), H); br.position.set(0.095 * s, 0.42, 0.23); head.add(br);
    face.eyes.push(eg); face.pupils.push(pu); face.lids.push(lid); face.brows.push(br);
  }
  const mouth = new THREE.Group(); mouth.position.set(0, 0.13, 0.245); mouth.rotation.x = -0.25; head.add(mouth);
  const inner = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 12), std('#4a0f12', 0.6)); inner.scale.z = 0.35; mouth.add(inner);
  const teeth = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.016, 0.01), white); teeth.position.set(0, 0.025, 0.02); inner.add(teeth);
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.011, 8, 20, Math.PI), dark); smile.rotation.z = Math.PI; mouth.add(smile);

  const limb = (r, len, mat) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 14), mat); m.position.y = -len / 2 - r * 0.3; return m; };
  const arms = [], legs = [], parts = { torso, skull, upper: [], fore: [], cuffs: [], mouth, nose };
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.29 * s, 0.5, 0); spine.add(sh);
    const ua = limb(0.065, 0.24, SH); sh.add(ua); parts.upper.push(ua);
    const el = new THREE.Group(); el.position.y = -0.33; sh.add(el);
    const fa = limb(0.058, 0.2, SH); el.add(fa); parts.fore.push(fa);
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.062, 0.062, 0.03, 16), SH); cuff.position.y = -0.27; el.add(cuff); parts.cuffs.push(cuff);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.072, 20, 14), S); hand.scale.set(0.9, 1.1, 0.75); hand.position.y = -0.34; el.add(hand);
    const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.04, 4, 8), S); thumb.position.set(-0.05 * s, -0.31, 0.04); thumb.rotation.z = 0.6 * s; el.add(thumb);
    arms.push({ sh, el, hand });
    const hp = new THREE.Group(); hp.position.set(0.115 * s, 0, 0); hips.add(hp);
    hp.add(limb(0.085, 0.28, P));
    const kn = new THREE.Group(); kn.position.y = -0.44; hp.add(kn);
    kn.add(limb(0.075, 0.28, P));
    const sho = new THREE.Mesh(new RoundedBoxGeometry(0.15, 0.09, 0.27, 3, 0.035), shoe); sho.position.set(0, -0.43, 0.05); kn.add(sho);
    legs.push({ hp, kn });
  }
  root.traverse(o => { if (o.isMesh) o.castShadow = true; });

  const c = { root, hips, spine, head, arms, legs, face, parts, mouth: { inner, smile, teeth } };
  // ---- pose controls (call every frame; each one sets the joints it owns)
  c.rest = () => {
    arms.forEach(({ sh, el }, i) => { const s = i ? 1 : -1; sh.rotation.set(0.05, 0, 0.12 * s); el.rotation.set(-0.25, 0, 0); });
    legs.forEach(({ hp, kn }) => { hp.rotation.set(0, 0, 0); kn.rotation.set(0, 0, 0); });
    spine.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0); hips.position.y = 0.92;
  };
  // arm: side = 0 left / 1 right; raise = outward (rad), fwd = forward swing (rad), bend = elbow (rad)
  c.arm = (side, raise, fwd, bend = 0.3, twist = 0) => { const s = side ? 1 : -1, a = arms[side];
    a.sh.rotation.set(-fwd, twist * s, raise * s); a.el.rotation.set(-bend, 0, 0); };
  c.breathe = (t) => { spine.scale.y = 1 + 0.012 * Math.sin(t * 2.4); spine.rotation.x = 0.015 * Math.sin(t * 1.2); };
  c.blink = (t, period = 2.9, phase = 0) => { const k = ((t + phase) % period) < 0.12 ? 1 : 0; c.lids(k); };
  c.lids = (k) => face.lids.forEach(l => { l.rotation.x = lerp(-1.75, -0.05, clamp(k)); });   // 0 open .. 1 shut
  c.look = (x, y) => face.pupils.forEach(p => { p.position.x = x * 0.03; p.position.y = y * 0.03; });
  c.brows = (up = 0, tilt = 0) => face.brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = 0.42 + up * 0.035; b.rotation.z = -tilt * s * 0.45; });
  c.say = (open = 0, smileK = 0.6) => {
    inner.visible = open > 0.04; inner.scale.set(1.15 - open * 0.25, Math.max(0.05, open) * 1.1, 0.35);
    teeth.visible = open > 0.3; smile.visible = open < 0.35; smile.scale.set(1, smileK * (1 - open), 1);
    if (smileK < 0) { smile.rotation.z = 0; smile.position.y = -0.04; smile.scale.y = -smileK * (1 - open); } else { smile.rotation.z = Math.PI; smile.position.y = 0; }
  };
  c.talk = (t, on = 1, smileK = 0.5) => {     // syllable-like mouth flaps
    const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)); c.say(on * (0.15 + 0.85 * v), smileK);
    head.rotation.x = 0.04 * Math.sin(t * 5.1) * on; head.rotation.z += 0.03 * Math.sin(t * 3.3) * on;
  };
  c.walk = (t, speed = 1, amp = 1) => {       // in-place walk cycle; move root yourself
    const p = t * 7 * speed;
    legs.forEach(({ hp, kn }, i) => { const ph = p + i * Math.PI; hp.rotation.x = Math.sin(ph) * 0.5 * amp; kn.rotation.x = Math.max(0, -Math.sin(ph + 0.9)) * 0.9 * amp; });
    arms.forEach(({ sh, el }, i) => { const s = i ? 1 : -1; sh.rotation.set(Math.sin(p + i * Math.PI) * 0.45 * amp, 0, 0.12 * s); el.rotation.x = -0.35; });
    hips.position.y = 0.92 + Math.abs(Math.cos(p)) * 0.03 * amp; spine.rotation.y = Math.sin(p) * 0.08 * amp;
  };
  c.rest(); c.say(0, 0.6); c.lids(0);
  return c;
}
