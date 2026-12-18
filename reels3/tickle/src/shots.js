// "Why You Can't Tickle Yourself" (What If). Facts: UCL 2016 (Prof Sarah-Jayne Blakemore), Scientific American; Blakemore, Wolpert & Frith:
// the cerebellum predicts the touch from your own movement and damps it; robot studies: a small delay between your move and the robot's
// touch makes it tickle (longer delay = more tickly). BRIGHT look: sunny mint living room (sofa), glowing brain world, white robot lab.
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
for (const n of ['wooden_bookshelf_worn', 'ceramic_vase_03', 'Sofa_01', 'modern_arm_chair_01'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/tk_self', 'kimodo/tk_laugh', 'kimodo/tk_robot', 'kimodo/tk_tickler', 'kimodo/explain', 'kimodo/br_shrug', 'kimodo/pp_ask', '13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_teen', 'real_dad'], okClips);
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

// ======================= 1. the study (bright, sunny, mint walls) =======================
const ROOM = { x0: -2.0, x1: 2.0, z0: -1.8, z1: 2.0, h: 2.7 };
const wallM = std(0xbfe3d4, { roughness: 0.92 });
{
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.8), pbr('oak_veneer_01', 3, { roughness: 0.45, color: 0xd8b48a })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0.1); fl.receiveShadow = true; scene.add(fl);
  const wall = (w, h, pos, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); return m; };
  // back wall with a large window (x 0.2 .. 1.6, y 0.85 .. 2.25)
  wall(2.2, ROOM.h, [-0.9, ROOM.h / 2, ROOM.z0], 0); wall(0.4, ROOM.h, [1.8, ROOM.h / 2, ROOM.z0], 0); wall(1.4, 0.85, [0.9, 0.425, ROOM.z0], 0); wall(1.4, 0.45, [0.9, 2.475, ROOM.z0], 0);
  wall(3.8, ROOM.h, [ROOM.x0, ROOM.h / 2, 0.1], Math.PI / 2); wall(3.8, ROOM.h, [ROOM.x1, ROOM.h / 2, 0.1], -Math.PI / 2); wall(4, ROOM.h, [0, ROOM.h / 2, ROOM.z1], Math.PI);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.8), std(0xf4f4ef, { roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, ROOM.h, 0.1); scene.add(ce);
  // wainscot panel (white) along the walls
  const wm = std(0xf3f1ea, { roughness: 0.5 });
  for (const [w, x, z, ry] of [[4, 0, ROOM.z0 + 0.012, 0], [3.8, ROOM.x0 + 0.012, 0.1, Math.PI / 2], [3.8, ROOM.x1 - 0.012, 0.1, -Math.PI / 2], [4, 0, ROOM.z1 - 0.012, Math.PI]]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.85, 0.02), wm); m.position.set(x, 0.425, z); m.rotation.y = ry; m.receiveShadow = true; scene.add(m);
    const r = new THREE.Mesh(new THREE.BoxGeometry(w, 0.04, 0.04), wm); r.position.set(x, 0.86, z); r.rotation.y = ry; scene.add(r); }
  // sunny garden outside the window
  const [c, x] = canvas(1024, 768); const g = x.createLinearGradient(0, 0, 0, 768); g.addColorStop(0, '#5aa8ec'); g.addColorStop(0.55, '#a9d6f7'); g.addColorStop(0.62, '#e8f4ff'); g.addColorStop(0.63, '#6aa84f'); g.addColorStop(1, '#3f7f35'); x.fillStyle = g; x.fillRect(0, 0, 1024, 768);
  let s = 3; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 9; i++) { const cx = rnd() * 1024, cy = 80 + rnd() * 200; x.fillStyle = 'rgba(255,255,255,0.9)'; for (let k = 0; k < 6; k++) { x.beginPath(); x.arc(cx + k * 26, cy + Math.sin(k) * 10, 30 + rnd() * 18, 0, 7); x.fill(); } }
  for (let i = 0; i < 12; i++) { const tx0 = rnd() * 1024, th = 140 + rnd() * 170; x.fillStyle = '#5a3d25'; x.fillRect(tx0 - 6, 480 - th * 0.35, 12, th * 0.35); x.fillStyle = ['#2f7a35', '#3f8f3a', '#4c9a40'][i % 3]; x.beginPath(); x.arc(tx0, 480 - th * 0.45, 55 + rnd() * 40, 0, 7); x.fill(); }
  const city = new THREE.Mesh(new THREE.PlaneGeometry(5, 3.6), new THREE.MeshBasicMaterial({ map: tx(c) })); city.position.set(0.9, 1.5, ROOM.z0 - 1.8); scene.add(city);
  const fm = std(0xffffff, { roughness: 0.35 });
  for (const [w, h, px, py] of [[1.46, 0.06, 0.9, 0.85], [1.46, 0.06, 0.9, 2.25], [0.06, 1.46, 0.2, 1.55], [0.06, 1.46, 1.6, 1.55], [0.035, 1.4, 0.9, 1.55], [1.4, 0.035, 0.9, 1.55]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), fm); m.position.set(px, py, ROOM.z0); scene.add(m); }
  const sill = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.04, 0.22), fm); sill.position.set(0.9, 0.85, ROOM.z0 + 0.08); scene.add(sill);
  // plant on the sill
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.055, 0.12, 24), std(0xc86a3c)); pot.position.set(0.45, 0.93, ROOM.z0 + 0.1); scene.add(pot);
  for (let i = 0; i < 9; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), std(0x3f9a45, { roughness: 0.5 })); lf.scale.set(0.5, 1.6, 0.3); lf.position.set(0.45 + Math.sin(i * 2.4) * 0.05, 1.07 + (i % 3) * 0.03, ROOM.z0 + 0.1 + Math.cos(i * 2.4) * 0.05); lf.rotation.set(Math.cos(i * 2.4) * 0.6, 0, -Math.sin(i * 2.4) * 0.6); scene.add(lf); }
}
// sun + sky light: a bright warm day
const sun = new THREE.DirectionalLight(0xfff0d6, 3.2); sun.position.set(2.2, 4.0, -4.5); sun.target.position.set(-0.6, 0.6, 0.6); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 14 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xeaf6ff, 0xd8c6a8, 1.3); scene.add(hemi);
const fill = new THREE.PointLight(0xfff2e0, 1.4, 7, 1.4); fill.position.set(0.4, 2.3, 1.2); scene.add(fill);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
const dust = (() => { const N = 400, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3); let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) { p[i * 3] = -1.6 + r() * 3.2; p[i * 3 + 1] = 0.2 + r() * 2.2; p[i * 3 + 2] = -1.6 + r() * 3.2; } g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.01, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.6, depthWrite: false, color: 0xfff1d0 })); scene.add(m); return m; })();
// ======================= 2. X-ray world (glowing 3D hand skeletons on a blue field), far below =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#3f8fe0'); g.addColorStop(0.5, '#1d5cb0'); g.addColorStop(1, '#0d2f6e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(160,210,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  const bg = new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })); xr.add(bg); }
xr.add(new THREE.HemisphereLight(0xcfe6ff, 0x203050, 2.2));
{ const d = new THREE.DirectionalLight(0xffffff, 2.2); d.position.set(1, 2, 3); xr.add(d); }
const boneM = new THREE.MeshStandardMaterial({ color: 0xf2f8ff, emissive: 0x9cc8ff, emissiveIntensity: 0.55, roughness: 0.35 });
const skinM = new THREE.MeshBasicMaterial({ color: 0x9fd6ff, transparent: true, opacity: 0.06, blending: THREE.AdditiveBlending, depthWrite: false });
function capsule(a, b, r, m) { const len = a.distanceTo(b); const ms = new THREE.Mesh(new THREE.CapsuleGeometry(r, Math.max(0.001, len), 6, 16), m); ms.position.copy(a).lerp(b, 0.5); ms.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); return ms; }
// one hand skeleton (palm facing the camera, fingers up); returns knuckle joints for highlights + a curl(k) to make a fist
function xHand(mirror) {
  const g = new THREE.Group(), sx = mirror ? -1 : 1, joints = [], fingers = [];
  g.add(capsule(V(-0.05 * sx, -0.75, 0), V(-0.045 * sx, -0.22, 0), 0.034, boneM), capsule(V(0.05 * sx, -0.75, 0), V(0.045 * sx, -0.22, 0), 0.028, boneM));
  for (let i = 0; i < 8; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.026, 16, 12), boneM); c.position.set((-0.06 + (i % 4) * 0.04) * sx, -0.17 + Math.floor(i / 4) * 0.045, 0); g.add(c); }
  g.add(capsule(V(-0.03, -0.45, 0), V(0.03, -0.45, 0), 0.16, skinM));
  const F = [[-0.085, -0.55, [0.12, 0.09, 0.07]], [-0.06, -0.1, [0.2, 0.11, 0.07, 0.05]], [-0.02, -0.02, [0.21, 0.125, 0.078, 0.055]], [0.02, 0.06, [0.2, 0.115, 0.074, 0.05]], [0.058, 0.17, [0.18, 0.09, 0.058, 0.045]]];
  F.forEach(([bx, ang, L], fi) => { const fg = new THREE.Group(); fg.position.set(bx * sx, fi === 0 ? -0.15 : -0.1, fi === 0 ? 0.03 : 0); g.add(fg); let parent = fg, rad = fi === 0 ? 0.02 : 0.016; const segs = [];
    L.forEach((len, k) => { const seg = new THREE.Group(); parent.add(seg); if (k === 0) seg.rotation.z = -ang * sx; seg.position.y = k === 0 ? 0 : L[k - 1];
      seg.add(capsule(V(0, 0, 0), V(0, len, 0), rad * (1 - k * 0.12), boneM)); seg.add(capsule(V(0, -0.01, 0), V(0, len, 0), rad * 2.4, skinM));
      if (k === 1) { const j = new THREE.Mesh(new THREE.SphereGeometry(rad * 1.5, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff7a2a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); seg.add(j); joints.push(j); }
      segs.push(seg); parent = seg; }); fingers.push(segs); });
  g.userData.curl = (k, push = 0) => fingers.forEach((segs, fi) => segs.forEach((s, j) => { s.rotation.x = j === 0 ? 0 : (fi === 0 ? 0.3 : 1.25) * k * (j === 1 ? 1 : 0.85) - (j === 1 ? push : 0); }));
  g.userData.joints = joints; return g; }
const HL = xHand(false), HR = xHand(true); HL.position.set(-0.32, -0.12, 0); HR.position.set(0.32, -0.12, 0); xr.add(HL, HR);
// crack burst at a joint: bright bubble + ring
const burst = (() => { const g = new THREE.Group(); xr.add(g);
  const b = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); g.add(b);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48), new THREE.MeshBasicMaterial({ color: 0xffc070, transparent: true, opacity: 0, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); g.add(ring);
  return { g, set(at, k) { g.position.copy(at); const e = clamp(k); b.scale.setScalar(0.005 + 0.03 * Math.sin(Math.min(1, e * 3) * Math.PI / 2)); b.material.opacity = k > 0 && k < 1 ? (1 - e) * 0.95 : 0; ring.scale.setScalar(0.01 + e * 0.12); ring.material.opacity = k > 0 && k < 1 ? (1 - e) : 0; } }; })();
function xrWorld(t, o = {}) {   // hands state for the X-ray shots
  xr.visible = true; HL.visible = HR.visible = true; HL.userData.curl(o.curlL ?? 0.1, o.pushL || 0); HR.userData.curl(o.curlR ?? 0.1); HR.scale.setScalar(1); HL.scale.setScalar(1);
  HL.userData.joints.forEach(j => j.material.opacity = o.hotL || 0); HR.userData.joints.forEach(j => { j.material.opacity = o.coldR || 0; j.material.color.set(0x7fb2ff); });
  if (o.burst != null) { const j = HL.userData.joints[2]; burst.set(j.getWorldPosition(V()).sub(XO), o.burst); } else burst.set(V(), -1); }
// ---- living room dressing: sofa + armchair + rug + lamp ----
scene.add(prop('Sofa_01', [-0.9, 0, -1.25], 0, 1));
scene.add(prop('modern_arm_chair_01', [-1.4, 0, 0.6], Math.PI / 2, 1));
scene.add(prop('wooden_bookshelf_worn', [1.75, 0, 0.7], -Math.PI / 2, 1));
scene.add(prop('ceramic_vase_03', [0.45, 0.87, ROOM.z0 + 0.1], 0, 1));
{ const [c, x] = canvas(512, 512); x.fillStyle = '#e9b44c'; x.fillRect(0, 0, 512, 512); x.strokeStyle = '#c0392b'; x.lineWidth = 22; x.strokeRect(30, 30, 452, 452); x.strokeStyle = '#2f6f8f'; x.lineWidth = 12; x.strokeRect(70, 70, 372, 372);
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.5), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.95 })); rug.rotation.x = -Math.PI / 2; rug.position.set(0.1, 0.004, 0.0); rug.receiveShadow = true; scene.add(rug); }

// ======================= brain world (glass head, glowing brain, cerebellum), far right =======================
const BO = V(40, 0, 0);
const bw = new THREE.Group(); bw.position.copy(BO); scene.add(bw);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 720); g.addColorStop(0, '#8f7cf0'); g.addColorStop(0.5, '#5a46c8'); g.addColorStop(1, '#2a1f78'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 90; i++) { x.fillStyle = `rgba(255,255,255,${0.04 + (i % 5) * 0.02})`; x.beginPath(); x.arc((i * 131) % 512, (i * 271) % 1024, 2 + (i % 4), 0, 7); x.fill(); }
  bw.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
bw.add(new THREE.HemisphereLight(0xf0eaff, 0x40306a, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.2); d.position.set(2, 3, 4); bw.add(d); const r = new THREE.DirectionalLight(0xc0b0ff, 1.8); r.position.set(-3, 1, -3); bw.add(r); }
const BR = (() => { const g = new THREE.Group(); bw.add(g);
  const head = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), new THREE.MeshPhysicalMaterial({ color: 0xbfe8ff, roughness: 0.1, transparent: true, opacity: 0.16, depthWrite: false, clearcoat: 1, side: THREE.DoubleSide }));
  head.scale.set(0.82, 1.0, 0.98); head.position.y = 0.05; g.add(head); head.userData.noClip = true;
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.4, 0.9, 32, 1, true), head.material); neck.position.set(0, -1.05, -0.1); neck.visible = false;
  const brM = new THREE.MeshPhysicalMaterial({ color: 0xff9ab8, emissive: 0xff5a8a, emissiveIntensity: 0.35, roughness: 0.4, clearcoat: 0.8 });
  for (const s of [-1, 1]) { const geo = new THREE.SphereGeometry(0.4, 96, 64), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); const w = Math.sin(v.y * 34 + 6 * Math.sin(v.z * 9)) * Math.sin(v.z * 30 + 5 * Math.sin(v.y * 11)) + 0.5 * Math.sin((v.x + v.z) * 60 + v.y * 20); const n = 1 + 0.028 * w; p.setXYZ(i, v.x * n * 0.52, v.y * n * 0.82, v.z * n * 1.3); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, brM); m.position.set(s * 0.215, 0.18, 0.02); g.add(m); }
  const ceM = new THREE.MeshPhysicalMaterial({ color: 0xffd35a, emissive: 0xffb020, emissiveIntensity: 0.2, roughness: 0.4, clearcoat: 0.8 });
  const cg = new THREE.Group(); cg.position.set(0, -0.12, -0.36); g.add(cg);
  for (const s of [-1, 1]) { const geo = new THREE.SphereGeometry(0.2, 64, 40), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); const n = 1 + 0.06 * Math.sin(v.y * 140); p.setXYZ(i, v.x * n * 1.1, v.y * n * 0.7, v.z * n); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, ceM); m.position.x = s * 0.13; cg.add(m); }
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.26, 24), brM); stem.position.set(0, -0.2, -0.12); stem.rotation.x = 0.3; g.add(stem);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.015, 8, 64), new THREE.MeshBasicMaterial({ color: 0xffe14a, transparent: true, opacity: 0, toneMapped: false })); bw.add(ring);
  return { g, set(brainK, ceK, t) { brM.emissiveIntensity = 0.25 + 0.6 * brainK; ceM.emissiveIntensity = 0.2 + 1.6 * ceK; const ph = (t * 1.5) % 1; ring.scale.setScalar(0.5 + ph * 1.2); ring.material.opacity = ceK * (1 - ph); g.updateMatrixWorld(true); ring.position.copy(cg.getWorldPosition(V()).sub(BO)); ring.lookAt(CAM.position); } }; })();

// ======================= robot lab (white, clean), far back =======================
const LO = V(0, 0, -40);
const lab = new THREE.Group(); lab.position.copy(LO); scene.add(lab);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshPhysicalMaterial({ color: 0xeef2f6, roughness: 0.25, clearcoat: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; lab.add(fl);
  const wm = std(0xf7f9fb, { roughness: 0.9 }); for (const [w, pos, ry] of [[10, [0, 1.6, -2.2], 0], [10, [-2.6, 1.6, 0], Math.PI / 2], [10, [2.6, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; lab.add(m); }
  for (let i = -1; i <= 1; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.12), new THREE.MeshBasicMaterial({ color: 0xffffff })); p.rotation.x = Math.PI / 2; p.position.set(i * 1.4, 3.15, -0.5); lab.add(p); }
  const stripe = new THREE.Mesh(new THREE.PlaneGeometry(10, 0.25), std(0x2f9fd8, { roughness: 0.5 })); stripe.position.set(0, 1.2, -2.19); lab.add(stripe);
  const s = new THREE.DirectionalLight(0xffffff, 2.2); s.position.set(1.5, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); lab.add(s, s.target);
  lab.add(new THREE.HemisphereLight(0xffffff, 0xc8d0d8, 1.8)); }
const TABLE = V(0.55, 0, 0.05), TTOP = 0.78;
{ const top = new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.04, 0.6, 2, 0.01), std(0xdfe5ea, { roughness: 0.35 })); top.position.set(TABLE.x, TTOP - 0.02, TABLE.z); top.castShadow = top.receiveShadow = true; lab.add(top);
  for (const [x, z] of [[-0.36, -0.26], [0.36, -0.26], [-0.36, 0.26], [0.36, 0.26]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, TTOP - 0.04, 12), std(0x8a949e, { metalness: 0.6 })); l.position.set(TABLE.x + x, (TTOP - 0.04) / 2, TABLE.z + z); lab.add(l); } }
const ROBO = (() => { const g = new THREE.Group(); g.position.set(TABLE.x - 0.22, TTOP, TABLE.z - 0.2); lab.add(g);
  const or = new THREE.MeshPhysicalMaterial({ color: 0xf4f6f8, roughness: 0.3, clearcoat: 0.8 }), dk = std(0x2f8fd8, { roughness: 0.4 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.06, 32), dk); base.position.y = 0.03; g.add(base);
  const yaw = new THREE.Group(); yaw.position.y = 0.06; g.add(yaw);
  const sh = new THREE.Group(); sh.position.y = 0.05; yaw.add(sh); const j0 = new THREE.Mesh(new THREE.SphereGeometry(0.045, 24, 16), dk); j0.name = 'roboShoulder'; sh.add(j0);
  const L1 = 0.22, L2 = 0.2; const a1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, L1, 8, 16), or); a1.position.y = L1 / 2; sh.add(a1);
  const el = new THREE.Group(); el.position.y = L1; sh.add(el); { const e = new THREE.Mesh(new THREE.SphereGeometry(0.038, 24, 16), dk); e.name = 'roboElbow'; el.add(e); }
  const a2 = new THREE.Mesh(new THREE.CapsuleGeometry(0.024, L2, 8, 16), or); a2.position.y = L2 / 2; el.add(a2);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.022, 24, 16), std(0xfff4d6, { roughness: 1 })); tip.position.y = L2 + 0.02; tip.name = 'roboTip'; el.add(tip);
  const feather = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.13, 12), std(0xff5aa8, { roughness: 1 })); feather.position.y = L2 + 0.06; el.add(feather);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  // 2-link IK in the arm's vertical plane: aim the tip at a world target
  return { g, tip, aim(target) { const lp = g.worldToLocal(target.clone()); lp.y -= 0.11; yaw.rotation.y = Math.atan2(lp.x, lp.z); const d = Math.hypot(lp.x, lp.z), h = lp.y; const D = Math.min(L1 + L2 + 0.02 - 0.001, Math.hypot(d, h));
    const c2 = (D * D - L1 * L1 - (L2 + 0.02) ** 2) / (2 * L1 * (L2 + 0.02)); const q2 = Math.acos(clamp(c2, -1, 1)); const q1 = Math.atan2(d, h) - Math.atan2((L2 + 0.02) * Math.sin(q2), L1 + (L2 + 0.02) * Math.cos(q2));
    sh.rotation.x = q1; el.rotation.x = q2; } }; })();
const handle = (() => { const g = new THREE.Group(); const m = new THREE.MeshPhysicalMaterial({ color: 0x2b2f36, roughness: 0.4, clearcoat: 0.5 }); const st = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.12, 16), m); st.position.y = 0.06; g.add(st);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.024, 16, 12), std(0xff3a3a, { roughness: 0.3 })); knob.position.y = 0.13; knob.name = 'handleKnob'; g.add(knob); const b = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.03, 0.1, 2, 0.008), m); b.position.y = 0.015; g.add(b);
  g.position.set(TABLE.x + 0.22, TTOP, TABLE.z + 0.15); lab.add(g); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; })();

// X-ray extras: touch ripples at the fingertip + nerve signal (dimmed by the prediction)
const ripple = (() => { const g = new THREE.Group(); xr.add(g); const rs = []; for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48), new THREE.MeshBasicMaterial({ color: 0xffe14a, transparent: true, opacity: 0, side: THREE.DoubleSide, toneMapped: false, depthWrite: false })); g.add(r); rs.push(r); }
  return { set(at, t, k) { g.position.copy(at); rs.forEach((r, i) => { const ph = (t * 1.6 + i / 3) % 1; r.scale.setScalar(0.01 + ph * 0.12); r.material.opacity = k * (1 - ph); }); } }; })();
const sig = (() => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.02, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false, transparent: true })); xr.add(m); return m; })();

// ======================= people =======================
const KID = makeReal({ who: 'real_teen', idle: [0.3, 0.35] }); scene.add(KID.root);
const DAD = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(DAD.root);
KID.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x5d6b7c); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
// self-tickle: both hands on his own ribs (IK on top of a calm idle), fingers wiggling
function selfTickle(P, t, amp = 1) { P.root.updateMatrixWorld(true); const c = P.B.Spine1.getWorldPosition(V()); const q = P.root.quaternion; const lf = V(1, 0, 0).applyQuaternion(q), fw = V(0, 0, 1).applyQuaternion(q);
  for (const [sd, s] of [['l', 1], ['r', -1]]) { const w = 0.025 * amp * Math.sin(t * 22 + s); const tg = c.clone().addScaledVector(lf, s * 0.19).addScaledVector(fw, 0.13).add(V(0, -0.07 + w, 0)); P.reach(sd, tg); { const hb = P.B[sd === 'l' ? 'LeftHand' : 'RightHand']; const wz = 0.3 * amp * Math.sin(t * 22 + s * 1.5); if (sd === 'r') { hb.rotateY(1.3); hb.rotateZ(wz); } else hb.rotateZ(-1.2 + wz); } P.root.updateMatrixWorld(true); if (QS.get('dbg')) console.warn('IK', sd, tg.toArray().map(x => x.toFixed(2)), P.B[sd === 'l' ? 'LeftHand' : 'RightHand'].getWorldPosition(V()).toArray().map(x => x.toFixed(2)), P.B.Head.getWorldPosition(V()).toArray().map(x => x.toFixed(2))); } }
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, w = 'room') { KID.root.visible = DAD.root.visible = false; xr.visible = w === 'xr'; bw.visible = w === 'brain'; lab.visible = w === 'lab';
  sun.visible = hemi.visible = fill.visible = dust.visible = w === 'room'; faceKey.intensity = 0; dust.rotation.y = t * 0.01; sig.visible = false; ripple.set(V(), 0, 0); }
function fwd(P) { const f = P.mouthPos().sub(P.headPos()); f.y = 0; return f.normalize(); }
function faceCam(P, t, d, side = 0.3, fov = 28, look = 0, up = 0) { const hp = P.headPos(), f = fwd(P), sv = V(-f.z, 0, f.x);
  shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(V(0, up, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.02);
  faceKey.position.copy(hp).addScaledVector(f, 0.7).addScaledVector(sv, 0.3).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO), look.clone().add(XO), fov, roll);
const bCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(BO), look.clone().add(BO), fov, roll);
const lCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(LO), look.clone().add(LO), fov, roll);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const meter = (k, label) => `<div style="margin:18px auto 0;width:420px;height:46px;border-radius:23px;background:rgba(0,0,0,.55);border:4px solid #fff;overflow:hidden"><div style="height:100%;width:${Math.round(100 * k)}%;background:linear-gradient(90deg,#ffd23f,#ff4d4d)"></div></div><div style="font:900 40px Montserrat,Cap,sans-serif;color:#fff;-webkit-text-stroke:4px #000;paint-order:stroke fill;margin-top:8px">${label}</div>`;
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 60px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY CAN'T YOU<br>TICKLE YOURSELF?</div>`;
const KSPOT = V(0.4, 0, -0.35);
// lab pose: he stands at the table, right hand on the handle, left palm flat under the robot's feather (delay = how far the robot lags)
function labKid(t, delay) { place(KID, t, LO.clone().add(V(TABLE.x - 0.02, 0, TABLE.z + 0.5)), Math.PI, '56_07', 0.4, 0.35);
  const mv = Math.sin(t * 3) * 0.04; handle.rotation.z = -mv * 4; const palm = LO.clone().add(V(TABLE.x - 0.16, TTOP + 0.035, TABLE.z + 0.18));
  KID.reach('l', palm.clone().add(V(0, 0, 0.05))); KID.reach('r', LO.clone().add(V(TABLE.x + 0.22 + mv, TTOP + 0.15, TABLE.z + 0.2)));
  ROBO.aim(palm.clone().add(V(Math.sin((t - delay) * 3) * 0.04, 0.13 + 0.012 * Math.abs(Math.sin((t - delay) * 9)), 0))); }

// ======================= shots =======================
const FN = [
  // 0 HOOK: frame 1 = he tickles his own ribs, deadpan; fast push-in + tickle meter stuck at 0
  (t, T) => { base(t); place(KID, t, KSPOT, 0, '56_07', 0.3, 0.35); selfTickle(KID, t); KID.setFace({ brow: -0.2, blink: blinkAt(t + 0.8), look: [0, 0] });
    const hp = KID.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3; const k = 1 - Math.exp(-t * 3);
    shotCam(L3(hp.clone().add(V(0.25, -0.25, 2.3)), hp.clone().add(V(0.12, -0.2, 1.45)), k).add(hand(t, 2)), hp.clone().add(V(0, -0.26, 0)), 38, 0.04 * (1 - k));
    return { exposure: 1.0, gfx: Q(t) + gfxBox(meter(0.04 + 0.02 * Math.sin(t * 20), 'TICKLE: 0%'), 15.5) }; },
  // 1 your brain is cheating: glass head spins in, the brain lights up
  (t, T) => { base(t, 'brain'); BR.set(0.6 + 0.4 * Math.sin(t * 8), 0.2, t); BR.g.rotation.y = 1.4 * Math.exp(-t * 3) + Math.PI / 2 - 0.35;
    bCam(L3(V(0.3, 0.3, 4.2), V(0.2, 0.2, 3.3), smooth(t / T.dur)).add(hand(t, 3)), V(0, 0.05, 0), 36, 0.04);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('CHEATING!', '#ff4d4d', '#fff', 90 * pop(t, 0.15)), 12) }; },
  // 2 the cerebellum (back) predicts every move: orbit to the back, the cerebellum glows + pulses
  (t, T) => { base(t, 'brain'); const k = smooth(t / T.dur); BR.set(0.25, smooth(range(t, 0.4, 0.8)), t); BR.g.rotation.y = lerp(Math.PI / 2 + 0.2, Math.PI / 2 + 0.7, k);
    bCam(V(0.2, 0.0 + 0.1 * k, 4.6).add(hand(t, 3)), V(-0.14, -0.08, 0), 34, 0.02);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('CEREBELLUM', '#ffd23f', '#111', 70 * pop(t, 0.4)) + (t > T.dur * 0.55 ? '<br><br>' + chip('PREDICTS YOUR MOVES', '#fff', '#3a2a9a', 48 * pop(t, T.dur * 0.55)) : ''), 10) }; },
  // 3 it knows when your touch lands and turns the feeling down: X-ray hand, touch ripples at a fingertip, signal to the wrist fades, meter drops
  (t, T) => { base(t, 'xr'); xrWorld(t, { curlL: 0.1 }); HR.visible = false; HL.position.set(0, -0.1, 0);
    const j = HL.userData.joints[2].getWorldPosition(V()).sub(XO).add(V(0, 0.12, 0.03)); const down = smooth(range(t, T.dur * 0.35, T.dur * 0.45)); ripple.set(j, t, 1);
    sig.visible = true; const ph = (t * 1.4) % 1; sig.position.copy(L3(j, V(0, -0.75, 0.03), ph)); sig.material.opacity = 1 - 0.85 * down; sig.scale.setScalar(1 - 0.6 * down);
    xrCam(L3(V(0.1, 0.05, 1.7), V(0.05, 0.1, 1.35), smooth(t / T.dur)).add(hand(t, 2)), V(0, 0.0, 0), 36, -0.02);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(meter(1 - 0.8 * down, down > 0.5 ? 'FEELING: TURNED DOWN' : 'FEELING: 100%'), 8) }; },
  // 4 someone else's fingers? no warning: dad grabs his ribs from the side, he cracks up (front camera, both faces)
  (t, T) => { base(t); place(KID, t, KSPOT, 0.0, clipOr('kimodo/tk_laugh', 'kimodo/pp_ask'), 0.3 + t * 0.1, 1.0); const on = smooth(range(t, T.dur * 0.25, 0.3)); KID.setFace({ smile: 0.2 + 0.7 * on, jaw: 0.5 * on, brow: 0.4, blink: t % 0.9 < 0.1 ? 1 : 0, look: [-0.3 * (1 - on), 0] });
    place(DAD, t, KSPOT.clone().add(V(-0.5, 0, -0.08)), Math.PI / 2, '56_07', 0.5, 0.35); DAD.setFace({ smile: 0.8, blink: blinkAt(t) });
    { KID.root.updateMatrixWorld(true); const c = KID.B.Spine1.getWorldPosition(V()); const w = 0.025 * Math.sin(t * 20); const tgt = (dx, dz, dy) => c.clone().add(V(dx, dy + w, dz));
      const hr = DAD.handPos ? null : null; DAD.reach('r', L3(DAD.B.RightHand.getWorldPosition(V()), tgt(-0.2, 0.06, -0.08), on)); DAD.reach('l', L3(DAD.B.LeftHand.getWorldPosition(V()), tgt(-0.05, 0.2, -0.14), on)); }
    const hp = KID.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.5;
    shotCam(L3(KSPOT.clone().add(V(0.1, 1.3, 2.4)), KSPOT.clone().add(V(0.05, 1.3, 2.0)), smooth(t / T.dur)).add(hand(t, 2)), KSPOT.clone().add(V(-0.08, 1.12, 0)), 40, 0.03);
    return { exposure: 1.0, gfx: gfxBox(t < T.dur * 0.3 ? chip('NO WARNING', '#fff', '#1d4fa0', 66) : chip('FULL TICKLE!', '#ff4d4d', '#fff', 84 * pop(t, T.dur * 0.3)), 9) + gfxBox(meter(t < T.dur * 0.3 ? 0.3 : 1, ''), 16) }; },
  // 5 scientists built a tickle robot you control: he moves the handle with one hand, the robot's feather tickles his other palm
  (t, T) => { base(t, 'lab'); labKid(t, 0); KID.setFace({ brow: 0.2, blink: blinkAt(t), look: [0, -0.4] });
    if (t < 1.8) lCam(L3(V(TABLE.x + 0.7, 1.45, TABLE.z - 1.75), V(TABLE.x + 0.55, 1.42, TABLE.z - 1.45), smooth(t / 1.8)).add(hand(t, 2)), V(TABLE.x - 0.05, 1.02, TABLE.z + 0.2), 40, 0.02);
    else lCam(L3(V(TABLE.x - 1.6, 1.5, TABLE.z - 1.0), V(TABLE.x - 1.4, 1.46, TABLE.z - 0.82), smooth(range(t, 1.8, T.dur - 1.8))).add(hand(t, 1)), V(TABLE.x - 0.05, 1.12, TABLE.z + 0.3), 36, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('TICKLE ROBOT', '#ffd23f', '#111', 80 * pop(t, 0.1)), 9) }; },
  // 6 add a tiny delay and suddenly it tickles: the robot lags behind his hand, he bursts out laughing
  (t, T) => { base(t, 'lab'); labKid(t, 0.3); const on = smooth(range(t, 0.6, 0.4)); KID.setFace({ smile: on, jaw: (0.35 + 0.25 * Math.abs(Math.sin(t * 9))) * on, brow: 0.5, blink: blinkAt(t), look: [0, -0.2] });
    const hp = KID.headPos(); faceKey.position.copy(hp).add(V(0.4, 0.3, -0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4;
    lCam(L3(V(TABLE.x + 0.45, 1.36, TABLE.z - 1.0), V(TABLE.x + 0.35, 1.36, TABLE.z - 0.8), smooth(t / T.dur)).add(hand(t, 2)), V(TABLE.x - 0.06, 1.28, TABLE.z + 0.5), 40, 0.02);
    return { exposure: 1.0, gfx: gfxBox(t < 0.6 ? chip('+ TINY DELAY', '#fff', '#1d4fa0', 64) : chip('IT TICKLES!', '#ff4d4d', '#fff', 84 * pop(t, 0.6)), 8) }; },
  // 7 END: so next time someone asks you...: back home he tries again, shrugs (loops to the question)
  (t, T) => { base(t); place(KID, t, KSPOT, 0, '56_07', 1.2, 0.35); selfTickle(KID, t, 1 - smooth(range(t, T.dur * 0.6, 0.4))); KID.setFace({ smile: 0.35 * smooth(range(t, T.dur * 0.5, 0.4)), brow: 0.3, blink: blinkAt(t + 1), look: [0, 0] });
    const hp = KID.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3; const k = smooth(t / T.dur);
    shotCam(L3(hp.clone().add(V(-0.2, -0.2, 1.9)), hp.clone().add(V(-0.1, -0.15, 1.5)), k).add(hand(t, 2)), hp.clone().add(V(0, -0.3, 0)), 38, 0.02); return { exposure: 1.0 }; },
];
const CUTS = {};
const PUNCH = { 2: [[1.6, 0.8]], 3: [[1.5, 0.82], [3.3, 0.82]], 4: [[1.5, 0.82]], 6: [[1.4, 0.85]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { KID, DAD, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
