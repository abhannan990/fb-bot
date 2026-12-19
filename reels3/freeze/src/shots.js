// "Why Ice Cream Stabs Your Brain" (What If). Facts: 2012 Experimental Biology study (Serrador et al., Harvard Medical School; ScienceDaily 22 Apr 2012):
// 13 adults sipped ice water against the upper palate; brain freeze = sudden widening of the anterior cerebral artery + rush of blood; pain stops when it narrows.
// Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP (reels3/lib/anatomy/head.*).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { loadCast, makeReal } from './realperson.js';
import { BEATS, CAPS, WORD } from './timing.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const range = (t, a, d) => clamp((t - a) / d);
const L3 = (a, b, t) => a.clone().lerp(b, t);
const back = t => { t = clamp(t); const s = 1.7; return 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2); };   // overshoot then settle
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [];

const gl = new GLTFLoader();
const PH = {};
for (const n of ['painted_wooden_bench', 'street_lamp_01', 'desk_lamp_arm_01', 'binder_notebook'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/ck_bite', 'kimodo/fb_headrub', 'kimodo/ck_drink', 'kimodo/ck_relief', 'kimodo/pp_eat'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_teen', 'real_mom'], okClips);
const clipOr = (...c) => c.find(x => HAVE[x]) || '56_07';
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = (n, rep, o = {}) => new THREE.MeshStandardMaterial({ map: tex(`./assets/ph/tex/${n}/Diffuse.jpg`, rep, true), normalMap: tex(`./assets/ph/tex/${n}/nor_gl.jpg`, rep),
  roughnessMap: tex(`./assets/ph/tex/${n}/Rough.jpg`, rep), ...o });
const prop = (n, pos, ry = 0, s = 1) => { const o = PH[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tx = (c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });

const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0xdfeef5);
const skyDome = (grp, top, mid, bot) => { const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(0.5, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false, fog: false })); grp.add(m); return m; };


// ======================= 1. sunny park with an ice-cream cart =======================
const park = new THREE.Group(); scene.add(park);
skyDome(park, '#2f86e8', '#8cc8f5', '#eaf6ff');
{ const gr = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), pbr('leafy_grass', 12, { color: 0xbfe08a })); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; park.add(gr);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 30), pbr('grey_stone_path', 3, { color: 0xf0e8dc })); path.rotation.x = -Math.PI / 2; path.position.set(0, 0.004, 0); path.receiveShadow = true; park.add(path);
  // ice cream cart: pink box, white stripes, striped umbrella
  const cart = new THREE.Group(); cart.position.set(-1.25, 0, -1.3); cart.rotation.y = 0.35; park.add(cart);
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.3, 0.8, 0.7, 4, 0.06), std(0xff8fb8, { roughness: 0.45 })); body.position.y = 0.62; cart.add(body);
  const [c, x] = canvas(512, 256); x.fillStyle = '#ff8fb8'; x.fillRect(0, 0, 512, 256); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `900 92px ${FONT}`; x.fillText('ICE CREAM', 256, 160);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.55), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.5 })); sign.position.set(0, 0.62, 0.352); cart.add(sign);
  for (const sx of [-0.5, 0.5]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.04, 12, 28), std(0x333333)); w.position.set(sx, 0.18, 0.37); cart.add(w); }
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.4, 10), std(0xdddddd, { metalness: 0.6 })); pole.position.set(0, 1.7, 0); cart.add(pole);
  const [uc, ux] = canvas(512, 64); for (let i = 0; i < 8; i++) { ux.fillStyle = i % 2 ? '#ffffff' : '#ff4f7a'; ux.fillRect(i * 64, 0, 64, 64); }
  const umb = new THREE.Mesh(new THREE.ConeGeometry(0.95, 0.4, 16, 1, true), new THREE.MeshStandardMaterial({ map: tx(uc), side: THREE.DoubleSide, roughness: 0.6 })); umb.position.set(0, 2.45, 0); umb.castShadow = true; cart.add(umb);
  for (const [k, col] of [[-0.35, 0xffd1e0], [0, 0xbff2d8], [0.35, 0xfff1b0]]) { const tub = new THREE.Mesh(new THREE.SphereGeometry(0.11, 20, 14), std(col, { roughness: 0.7 })); tub.position.set(k, 1.04, 0); tub.scale.y = 0.6; cart.add(tub); }
  cart.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  park.add(prop('painted_wooden_bench', [1.6, 0, -1.4], -0.3, 1.0), prop('street_lamp_01', [2.6, 0, -2.4], 0, 1.0));
  for (let i = 0; i < 8; i++) { const tr = new THREE.Group(); tr.position.set(-5 + i * 1.5, 0, -4.2 - (i % 2) * 0.8); park.add(tr); const tk = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.15, 2, 12), std(0x6a4a30)); tk.position.y = 1; tr.add(tk);
    for (let k = 0; k < 14; k++) { const l = new THREE.Mesh(new THREE.IcosahedronGeometry(0.32 + (k % 3) * 0.06, 1), std([0x4caf50, 0x6cc04a, 0x3d9a40, 0x8ad05a][(i + k) % 4], { roughness: 0.8 })); l.position.set(Math.sin(k * 2.4) * 0.55, 1.8 + (k % 4) * 0.28, Math.cos(k * 2.4) * 0.55); l.rotation.set(k, k * 2, 0); l.castShadow = true; tr.add(l); } }
  const s = new THREE.DirectionalLight(0xfff4e0, 3.0); s.position.set(3, 6, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); park.add(s, s.target);
  park.add(new THREE.HemisphereLight(0xeaf6ff, 0x7a9a5a, 1.6)); }

// ice-cream cone (waffle cone + strawberry + mint scoops), held in the kid's right hand
function makeCone(sc = 1) { const g = new THREE.Group();
  const [c, x] = canvas(256, 256); x.fillStyle = '#d99a4e'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#a8692a'; x.lineWidth = 6; for (let i = -256; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + 256, 256); x.stroke(); x.beginPath(); x.moveTo(i + 256, 0); x.lineTo(i, 256); x.stroke(); }
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.032, 0.11, 24, 1, true), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.8, side: THREE.DoubleSide })); cone.rotation.x = Math.PI; cone.position.y = 0.055; g.add(cone);
  const scoop = (col, y, r) => { const geo = new THREE.SphereGeometry(r, 28, 18), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); const n = 1 + 0.06 * Math.sin(v.x * 140 + v.z * 90) * Math.sin(v.y * 120); p.setXYZ(i, v.x * n, v.y * n * (v.y < 0 ? 0.75 : 1), v.z * n); } geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.55, clearcoat: 0.3, sheen: 0.4 })); m.position.y = y; g.add(m); return m; };
  scoop(0xffa6c4, 0.118, 0.036); scoop(0xaef0cf, 0.165, 0.031);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; } }); g.scale.setScalar(sc); scene.add(g); return g; }
const CONE = makeCone(1.0);

// ======================= 2. X-ray head world (real skull + brain, BodyParts3D) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#5a7cff'); g.addColorStop(0.5, '#2f3fb8'); g.addColorStop(1, '#141a5e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(200,220,255,0.16)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); const r = new THREE.DirectionalLight(0xc0e0ff, 1.2); r.position.set(-2, 1, -2); xr.add(r); }

// ======================= 3. lab 2012 (white room, monitor graph) =======================
const LO = V(40, 0, 0);
const lab = new THREE.Group(); lab.position.copy(LO); scene.add(lab);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), pbr('laminate_floor_02', 4, { color: 0xe8e2da })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; lab.add(fl);
  const wm = std(0xdfe9f2, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.4], 0], [[-2.2, 1.6, 0], Math.PI / 2], [[2.2, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; lab.add(m); }
  const desk = new THREE.Mesh(new RoundedBoxGeometry(1.6, 0.05, 0.7, 2, 0.01), std(0xf7f7f7, { roughness: 0.4 })); desk.position.set(0.55, 0.75, -0.75); lab.add(desk);
  for (const [x, z] of [[-0.2, -1.05], [1.3, -1.05], [-0.2, -0.45], [1.3, -0.45]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.75, 8), std(0x9aa4ae, { metalness: 0.6 })); l.position.set(x, 0.375, z); lab.add(l); }
  lab.add(prop('desk_lamp_arm_01', [1.15, 0.775, -0.9], -0.6, 1.0), prop('binder_notebook', [-0.05, 0.775, -0.7], 0.3, 1.0));
  const s = new THREE.DirectionalLight(0xffffff, 2.2); s.position.set(2, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); lab.add(s, s.target);
  lab.add(new THREE.HemisphereLight(0xf4f8ff, 0x8a8070, 1.6)); }
// monitor with a live blood-flow graph
const MON = (() => { const g = new THREE.Group(); g.position.set(0.75, 0.775, -0.95); lab.add(g);
  const st = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.22, 0.05), std(0x333a44)); st.position.y = 0.11; g.add(st);
  const fr = new THREE.Mesh(new RoundedBoxGeometry(0.66, 0.42, 0.03, 2, 0.01), std(0x22262c)); fr.position.y = 0.43; g.add(fr);
  const [c, x] = canvas(640, 400); const t = tx(c); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.38), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.set(0, 0.43, 0.016); g.add(scr);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { g, set(k) { x.fillStyle = '#071a2a'; x.fillRect(0, 0, 640, 400); x.strokeStyle = 'rgba(120,200,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 640; i += 40) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 400); x.stroke(); } for (let i = 0; i < 400; i += 40) { x.beginPath(); x.moveTo(0, i); x.lineTo(640, i); x.stroke(); }
    x.fillStyle = '#9fe4ff'; x.font = `800 34px ${FONT}`; x.fillText('BRAIN BLOOD FLOW', 24, 48);
    x.strokeStyle = '#ff4060'; x.lineWidth = 8; x.lineJoin = 'round'; x.beginPath(); const n = Math.floor(clamp(k) * 60);
    for (let i = 0; i <= n; i++) { const u = i / 60; const y = 320 - (u > 0.45 ? 190 * smooth((u - 0.45) / 0.2) : 0) + 10 * Math.sin(i * 1.7); if (i === 0) x.moveTo(30, y); else x.lineTo(30 + u * 580, y); } x.stroke();
    if (n > 30) { x.fillStyle = '#ff4060'; x.font = `900 60px ${FONT}`; x.fillText('▲ RUSH', 40, 200); } t.needsUpdate = true; } }; })();
// glass of ice water (held in the scientist's right hand)
const GLASS = (() => { const g = new THREE.Group(); const gl_ = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.03, 0.11, 24, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false })); gl_.position.y = 0.055; g.add(gl_);
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.029, 0.08, 24), new THREE.MeshStandardMaterial({ color: 0x9fdcff, transparent: true, opacity: 0.55, roughness: 0.1 })); w.position.y = 0.042; g.add(w);
  for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new RoundedBoxGeometry(0.02, 0.02, 0.02, 2, 0.004), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.1, transparent: true, opacity: 0.8 })); c.position.set(Math.sin(i * 2) * 0.012, 0.075 + i * 0.004, Math.cos(i * 2) * 0.012); c.rotation.set(i, i * 2, 0); g.add(c); }
  scene.add(g); return g; })();

// ======================= people =======================
const KID = makeReal({ who: 'real_teen', idle: [0.3, 0.35] }); scene.add(KID.root);
const SCI = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(SCI.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fc8ff);
KID.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xffc23a); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
// lab coat look for the scientist: plain white clothes
SCI.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xf4f6f8); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }
// cone held up by IK: k = 0 hand at the chest, 1 scoop 3 cm from the lips; cone axis points at the mouth
function coneHold(P, t, k) { P.root.updateMatrixWorld(true); const q = P.root.quaternion; const fwd = V(0, 0, 1).applyQuaternion(q), side = V(1, 0, 0).applyQuaternion(q); const m = P.mouthPos();
  const tgt = m.clone().addScaledVector(fwd, lerp(0.26, 0.15, k)).addScaledVector(side, -0.04).add(V(0, lerp(-0.22, -0.1, k), 0)).add(hand(t, 1.5));
  P.reach('r', tgt); { const hb = P.B.RightHand; hb.rotateX(+(QS.get('hx') || 0)); hb.rotateY(+(QS.get('hy') || 0)); hb.rotateZ(+(QS.get('hz') || 0)); const fb = P.B.RightFingerBase; if (fb) { fb.rotateX(+(QS.get('fx') || 0)); fb.rotateZ(+(QS.get('fz') || 0)); } const f1 = P.B.RightHandFinger1; if (f1) f1.rotateZ(+(QS.get('tz') || 0)); }
  P.root.updateMatrixWorld(true); const hp = P.B.RightHand.getWorldPosition(V());
  const tip = m.clone().addScaledVector(fwd, 0.045 + 0.03 * (1 - k)); const ax = tip.clone().sub(hp).normalize().lerp(V(0, 1, 0), 0.35).normalize(); const L = tip.distanceTo(hp);
  CONE.visible = true; if (QS.has('cx')) { const hb = P.B.RightHand; hb.updateMatrixWorld(true); const ws = hb.getWorldScale(V()).x; const o = V(+(QS.get('cx')), +(QS.get('cy')), +(QS.get('cz'))).multiplyScalar(1 / ws); CONE.position.copy(hb.localToWorld(o)); const hq = hb.getWorldQuaternion(new THREE.Quaternion()); CONE.quaternion.copy(hq).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(+(QS.get('rx') || 0), 0, +(QS.get('rz') || 0)))); CONE.scale.setScalar(1); return; }
  CONE.scale.setScalar(Math.min(1, (L - 0.04) / 0.2)); CONE.position.copy(hp).addScaledVector(ax, 0.035); CONE.quaternion.setFromUnitVectors(V(0, 1, 0), ax); }
// skull + brain from the BodyParts3D pack (mm, X = body left, Y = back(+)/front(-), Z = up)
const HP = await (await fetch('./assets/anat/head.json')).json(); const HB = new Float32Array(await (await fetch('./assets/anat/head.bin')).arrayBuffer());
const HEAD = new THREE.Group(); AX.root.add(HEAD);
const AXH = (() => { AX.root.position.set(0, 0, 0); AX.root.quaternion.identity(); AX.setPose({ clip: '56_07', from: 0.3, speed: 0 }); AX.root.updateMatrixWorld(true); return AX.headPos().y + 0.1; })();
const SC = 0.001 * AXH / 1.70;
const C0 = V(0, -95, 1540);
const toL = (X, Y, Z) => V(X * SC, (Z - C0.z) * SC, -(Y - C0.y) * SC);
const boneHM = new THREE.MeshStandardMaterial({ color: 0xf6fbff, emissive: 0x9cd8ff, emissiveIntensity: 0.15, roughness: 0.4, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide });
const brainM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.4, depthWrite: false });
const frontM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.4, depthWrite: false });
const GRP = {};
for (const g of ['skull', 'brain', 'frontal']) { const ps = HP.parts.filter(p => p.group === g); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, g === 'skull' ? boneHM : g === 'frontal' ? frontM : brainM); m.renderOrder = g === 'skull' ? 7 : 4; m.userData.noClip = true; HEAD.add(m); GRP[g] = m; }
// anterior cerebral artery (simplified path): carotid up from the neck, forward over the palate, arching up the front of the brain and back on top
const ART_PTS = [[10, -105, 1420], [12, -112, 1480], [8, -128, 1515], [3, -148, 1535], [2, -165, 1560], [2, -166, 1592], [2, -148, 1612], [2, -110, 1620], [2, -70, 1612]].map(p => toL(...p));
const ART_C = new THREE.CatmullRomCurve3(ART_PTS);
const artM = new THREE.MeshStandardMaterial({ color: 0xff2a3a, emissive: 0xff1020, emissiveIntensity: 0.6, roughness: 0.35 });
const ARTG = new THREE.TubeGeometry(ART_C, 160, 0.0019, 14, false); const ART = new THREE.Mesh(ARTG, artM); ART.renderOrder = 6; ART.userData.noClip = true; HEAD.add(ART);
// swelling: push every tube vertex out from the curve centre in the shader
const ART_U = { uSwell: { value: 0 }, uFlow: { value: 0 } };
artM.onBeforeCompile = sh => { sh.uniforms.uSwell = ART_U.uSwell; sh.vertexShader = 'uniform float uSwell;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += objectNormal * 0.0019 * uSwell;'); };
// blood cells rushing along the artery toward the front of the brain
const CELLS = (() => { const g = new THREE.Group(); HEAD.add(g); const cs = []; const m = new THREE.MeshStandardMaterial({ color: 0xff3048, emissive: 0xff2030, emissiveIntensity: 0.9, roughness: 0.3 });
  for (let i = 0; i < 26; i++) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.0016, 0.0009, 8, 16), m); c.userData.noClip = true; c.renderOrder = 6; g.add(c); cs.push(c); }
  return { set(k, t) { g.visible = k > 0; cs.forEach((c, i) => { const u = ((i / cs.length) + t * 0.45 * (0.5 + k)) % 1; c.position.copy(ART_C.getPointAt(u)).add(V(Math.sin(i * 3) * 0.002, Math.cos(i * 5) * 0.002, 0)); c.rotation.set(t * 3 + i, i, t * 2); c.scale.setScalar(0.8 + k * 0.8); }); } }; })();
// the roof of the mouth (hard palate) as a glowing plate: ice blue when cold, warm orange when the tongue warms it
const PAL_C = toL(0, -152, 1488);
const palM = new THREE.MeshBasicMaterial({ color: 0x9fe8ff, transparent: true, opacity: 0, toneMapped: false, depthWrite: false, side: THREE.DoubleSide });
const PALATE = new THREE.Mesh(new THREE.CircleGeometry(1, 40), palM); PALATE.scale.set(0.024, 0.03, 1); PALATE.rotation.x = -Math.PI / 2; PALATE.position.copy(PAL_C); PALATE.renderOrder = 8; PALATE.userData.noClip = true; HEAD.add(PALATE);
// frost crystals bursting under the palate
const FROST = (() => { const g = new THREE.Group(); HEAD.add(g); const cs = []; const m = new THREE.MeshBasicMaterial({ color: 0xe8fbff, toneMapped: false, transparent: true });
  for (let i = 0; i < 22; i++) { const c = new THREE.Mesh(new THREE.OctahedronGeometry(0.0022 + (i % 3) * 0.0012), m); c.userData.noClip = true; c.renderOrder = 9; g.add(c); cs.push(c); }
  return { set(k, t) { g.visible = k > 0; m.opacity = clamp(k); cs.forEach((c, i) => { const a = i * 2.4, r = 0.006 + ((i * 7) % 11) / 11 * 0.016 * k; c.position.copy(PAL_C).add(V(Math.cos(a) * r, -0.004 - ((i * 5) % 7) * 0.0015 + 0.002 * Math.sin(t * 6 + i), Math.sin(a) * r * 1.2)); c.rotation.set(t * 2 + i, i, t); }); } }; })();
// tongue (soft pink) rises to press the palate in the fix shot
const TONGUE = (() => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), new THREE.MeshStandardMaterial({ color: 0xff8aa0, emissive: 0xff5070, emissiveIntensity: 0.35, roughness: 0.5 })); m.scale.set(0.017, 0.007, 0.026); m.userData.noClip = true; m.renderOrder = 8; HEAD.add(m); return m; })();
function xHead(t, o = {}) { place(AX, t, XO.clone(), 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  const cold = o.cold || 0, warm = o.warm || 0; palM.opacity = Math.max(cold, warm); palM.color.set(warm > cold ? 0xffa040 : 0x9fe8ff); FROST.set(cold * (1 - warm), t);
  ART.visible = (o.art ?? 0) > 0; ARTG.setDrawRange(0, Math.floor(ARTG.index.count * clamp(o.art ?? 0) / 3) * 3); ART_U.uSwell.value = (o.swell || 0) * (1 + 0.15 * Math.sin(t * 14));
  artM.emissiveIntensity = 0.6 + (o.swell || 0) * 0.8; CELLS.set(o.flow || 0, t);
  frontM.emissive.set(o.pain ? 0xff1010 : 0xff6a90); frontM.color.set(o.pain ? 0xff3030 : 0xffb0c4); frontM.emissiveIntensity = 0.3 + (o.pain || 0) * (1.8 + 0.8 * Math.sin(t * 18)); frontM.opacity = 0.4 + (o.pain || 0) * 0.45;
  TONGUE.visible = (o.tongue ?? -1) >= 0; TONGUE.position.copy(PAL_C).add(V(0, -0.016 + 0.009 * clamp(o.tongue || 0), 0.004)); }
const hW = (v) => HEAD.localToWorld(v.clone());

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'park') { KID.root.visible = SCI.root.visible = AX.root.visible = false; CONE.visible = GLASS.visible = false; park.visible = w === 'park'; xr.visible = w === 'xr'; lab.visible = w === 'lab'; faceKey.intensity = 0; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DOES ICE<br>CREAM HURT?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
const KSPOT = V(0.1, 0, 0.2);
const BITE = +(QS.get('bite') || 1.6);   // ck_bite clip time where the cone reaches the mouth
function kidBite(t, k) { place(KID, t, KSPOT, 0, '56_07', 0.5, 0.35); coneHold(KID, t, k); }
// first-person bite: the cone flies at the lens like you are lifting it to your mouth (no hand on screen)
const POVC = V(0.6, 1.45, 1.6);
function povBite(t, k) { CONE.visible = true; CONE.scale.setScalar(1); const d = lerp(0.45, 0.24, k); CONE.position.copy(POVC).add(V(0.01 * Math.sin(t * 3), -0.13 - 0.04 * (1 - k) + 0.03 * k, -d)); CONE.rotation.set(0.5 + 0.25 * k, 0.4 + t * 0.6, 0.05);
  shotCam(POVC.clone().add(hand(t, 3)), POVC.clone().add(V(-0.02, -0.06, -1)), 40, 0.04 * Math.sin(t * 2)); }
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }

// ======================= shots =======================
const FN = [
  // 0 HOOK: X-ray head, the palate flashes ice blue, the artery balloons and the front of the brain flashes red (frame 1), yellow question
  (t, T) => { base(t, 'xr'); xHead(t, { cold: 1, art: 1, swell: 0.6 + 0.6 * smooth(t / T.dur), flow: 1, pain: 0.6 + 0.4 * smooth(range(t, 0.3, 1.0)) }); const k = 1 - Math.exp(-t * 2.2);
    xCam(L3(V(0.85, 0.02, 0.55), V(0.5, 0.0, 0.32), k).add(hand(t, 2)), V(0, 0.0, 0.0), 38, 0.06 * (1 - k));
    return { exposure: 1.05, bloom: 0.6, gfx: Q(t) }; },
  // 1 the cold hits the roof of your mouth: kid bites the cone in the park -> X-ray: the palate freezes
  (t, T) => { const cut = T.dur * 0.5;
    if (t < cut) { base(t); povBite(t, smooth(t / cut));
      return { exposure: 1.0, gfx: gfxBox(chip('BIG BITE', '#ff8fb8', '#fff', 64 * pop(t, 0.05)), 9) }; }
    const u = t - cut; base(t, 'xr'); xHead(t, { cold: smooth(u / 0.5), art: 0 });
    xCam(L3(V(0.42, -0.12, 0.36), V(0.34, -0.1, 0.3), smooth(u / (T.dur - cut))).add(hand(t, 2)), V(0, -0.05, 0.03), 34, 0.02);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('ROOF OF YOUR MOUTH', '#7fd8ff', '#062a44', 54 * pop(u, 0.05)), 9) }; },
  // 2 right above it, an artery feeds the front of your brain: the artery draws itself from the neck to the front of the brain
  (t, T) => { base(t, 'xr'); const k = smooth(range(t, 0.1, T.dur * 0.75)); xHead(t, { cold: 0.7, art: k, flow: k > 0.95 ? 0.3 : 0 });
    xCam(L3(V(0.55, 0.05, 0.12), V(0.45, 0.04, 0.1), smooth(t / T.dur)).add(hand(t, 2)), V(0, 0.01, 0.0), 36, -0.02);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('ARTERY', '#ff3048', '#fff', 70 * pop(t, 0.1)), 9) }; },
  // 3 it swells fast and floods your brain with warm blood: the tube balloons, blood cells rush to the front
  (t, T) => { base(t, 'xr'); const k = smooth(range(t, 0.1, 0.8)); xHead(t, { cold: 0.6, art: 1, swell: 1.4 * k, flow: 0.4 + k });
    if (t < T.dur * 0.5) xCam(L3(V(0.45, 0.1, 0.3), V(0.38, 0.09, 0.25), smooth(t / (T.dur * 0.5))).add(hand(t, 3)), V(0, 0.03, 0.0), 36, 0.03);
    else xCam(L3(V(-0.3, 0.22, 0.45), V(-0.24, 0.18, 0.38), smooth(range(t, T.dur * 0.5, T.dur * 0.5))).add(hand(t, 2)), V(0, 0.04, 0.0), 36, -0.03);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(t < T.dur * 0.5 ? chip('SWELLS!', '#ff3048', '#fff', 80 * pop(t, 0.1)) : chip('BLOOD RUSH', '#ffd23f', '#111', 66 * pop(t, T.dur * 0.5)), 9) }; },
  // 4 that sudden pressure is the stab you feel: kid rubs his forehead, wincing -> X-ray: the front of the brain flashes red
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t); place(KID, t, KSPOT, 0, clipOr('kimodo/fb_headrub'), 1.3 + t * 0.3, 1.0); KID.setFace({ brow: -1, worry: 0.6, jaw: 0.2, blink: 0.85, look: [0, 0] }); const hp = key(KID, V(0.5, 0.3, 0.6));
      shotCam(L3(hp.clone().add(V(0.5, -0.1, 0.95)), hp.clone().add(V(0.4, -0.09, 0.78)), smooth(t / cut)).add(hand(t, 4)), hp.clone().add(V(0, -0.14, 0)), 38, 0.04);
      return { exposure: 1.0, gfx: gfxBox(chip('OUCH!', '#ff3048', '#fff', 96 * pop(t, 0.05)), 8) }; }
    const u = t - cut; base(t, 'xr'); xHead(t, { cold: 0.5, art: 1, swell: 1.4, flow: 1.2, pain: 1 });
    xCam(L3(V(0.2, 0.12, 0.6), V(0.16, 0.1, 0.5), smooth(u / (T.dur - cut))).add(hand(t, 4)), V(0, 0.05, 0.02), 36, -0.03);
    return { exposure: 1.05, bloom: 0.8, gfx: gfxBox(chip('PRESSURE = PAIN', '#ff3048', '#fff', 60 * pop(u, 0.05)), 9) }; },
  // 5 in 2012 scientists watched this happen with ice water: lab, a volunteer gulps ice water, the blood-flow graph shoots up
  (t, T) => { const cut = T.dur * 0.55; base(t, 'lab');
    place(SCI, t, W2(V(0.15, 0, -0.3), LO), 0.25, '56_07', 0.6, 0.35); GLASS.visible = true; GLASS.position.copy(W2(V(0.35, 0.775, -0.62), LO)); GLASS.rotation.set(0, 0, 0);
    SCI.setFace({ blink: blinkAt(t + 0.5), brow: 0.3 + 0.4 * smooth(range(t, 0.6, 0.6)), wide: 0.4 * smooth(range(t, 0.6, 0.6)), look: [0.2, 0] }); MON.set(t / T.dur);
    if (t < cut) { const hp = key(SCI, V(0.5, 0.3, 0.6)); shotCam(L3(W2(V(0.3, 1.5, 1.55), LO), W2(V(0.33, 1.47, 1.3), LO), smooth(t / cut)).add(hand(t, 2)), W2(V(0.42, 1.12, -0.6), LO), 44, 0.02);
      return { exposure: 1.0, gfx: gfxBox(chip('2012', '#fff', '#111', 72 * pop(t, 0.05)) + ' ' + chip('13 PEOPLE', '#ffd23f', '#111', 60 * pop(t, 0.5)), 8) }; }
    const u = t - cut; shotCam(L3(W2(V(0.76, 1.22, 0.95), LO), W2(V(0.75, 1.21, 0.75), LO), smooth(u / (T.dur - cut))).add(hand(t, 2)), W2(V(0.75, 1.2, -0.95), LO), 40, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('BLOOD FLOW ▲', '#ff3048', '#fff', 64 * pop(u, 0.05)), 9) }; },
  // 6 the fix: press your warm tongue to the roof of your mouth -> X-ray: tongue rises, palate turns warm, artery shrinks -> kid smiles
  (t, T) => { const cut = T.dur * 0.68;
    if (t < cut) { base(t, 'xr'); const k = smooth(range(t, 0.15, 0.7)); const w = smooth(range(t, 0.6, 0.8)); xHead(t, { cold: 1 - w, warm: w, art: 1, swell: 1.4 * (1 - w), flow: 1 - 0.7 * w, tongue: k });
      xCam(L3(V(0.42, -0.1, 0.3), V(0.35, -0.09, 0.25), smooth(t / cut)).add(hand(t, 2)), V(0, -0.05, 0.03), 34, 0.02);
      return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(t < 0.9 ? chip('THE FIX', '#2fbf5a', '#fff', 70 * pop(t, 0.05)) : chip('TONGUE UP = WARM', '#ff9a2a', '#fff', 56 * pop(t, 0.9)), 9) }; }
    const u = t - cut; base(t); place(KID, t, KSPOT, 0, '56_07', 0.5, 0.35); KID.setFace({ smile: 0.8, blink: blinkAt(u + 1), look: [0, 0] }); const hp = key(KID, V(0.5, 0.3, 0.6));
    shotCam(L3(hp.clone().add(V(0.4, -0.08, 0.7)), hp.clone().add(V(0.32, -0.07, 0.56)), smooth(u / (T.dur - cut))).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), 36, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('PAIN GONE', '#2fbf5a', '#fff', 70 * pop(u, 0.05)), 9) }; },
  // 7 then go ahead, take another bite... (loops into the hook): kid lifts the cone for another big bite, punch in on the cone
  (t, T) => { base(t); povBite(t, smooth(t / T.dur)); return { exposure: 1.0, gfx: gfxBox(chip('ONE MORE BITE...', '#ff8fb8', '#fff', 58 * pop(t, 0.05)), 9) }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.6, 0.85]], 2: [[1.5, 0.88]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } if (QS.has('hcam')) { const h = KID.B.RightHand.getWorldPosition(V()); shotCam(h.clone().add(V(+(QS.get('hcam')), 0.05, 0.4)), h, 40); } else if (QS.has('wide')) { const h = KID.headPos(); shotCam(h.clone().add(V(+(QS.get('wide')), -0.4, 1.6)), h.clone().add(V(0, -0.35, 0)), 40); } return r; } }; } }));
window.__dbg = { KID, SCI, AX, CAM, scene, THREE, HAVE, HEAD };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
