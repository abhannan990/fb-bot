// "Why Your Fingers Wrinkle in Water" (What If). Facts: Smithsonian 2015, Nature 2013, Scientific American: wrinkling starts after ~5 min,
// sympathetic nerves narrow the fingertip blood vessels (pad shrinks, skin folds); fingers with cut nerves don't wrinkle (1930s+);
// grip "rain tread" idea (Changizi 2011; Kareklas 2013) is debated -> "may". BRIGHT look: sunny mint kitchen + island sink,
// giant macro fingertip that wrinkles live (aqua bath bubbles), glowing X-ray hand with red vessels + yellow nerves, wet-road tyre tread.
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
for (const n of ['wooden_bookshelf_worn', 'ceramic_vase_03', 'wooden_bowl_01'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/pr_wash', 'kimodo/pr_look', 'kimodo/pr_grab', 'kimodo/kn_look', 'kimodo/explain', 'kimodo/ck_drink', '13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_mom'], okClips);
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
// ---- kitchen dressing: back counter + upper cabinets (left of the window), island with a steel sink in front of the window ----
const ISL = V(0.9, 0, -0.62);            // island centre (top at 0.92)
const TOPY = 0.92;
const cabM = std(0xf6f3ec, { roughness: 0.45 }), topM = new THREE.MeshPhysicalMaterial({ color: 0x40464f, roughness: 0.25, clearcoat: 0.6 });
const steel = new THREE.MeshPhysicalMaterial({ color: 0xd2d8de, metalness: 0.95, roughness: 0.22 });
{ const c = new THREE.Mesh(new RoundedBoxGeometry(1.75, 0.88, 0.6, 3, 0.02), cabM); c.position.set(-1.05, 0.44, ROOM.z0 + 0.3); c.castShadow = c.receiveShadow = true; scene.add(c);
  const tp = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.04, 0.64), topM); tp.position.set(-1.05, 0.9, ROOM.z0 + 0.32); tp.receiveShadow = true; scene.add(tp);
  const up = new THREE.Mesh(new RoundedBoxGeometry(1.75, 0.7, 0.34, 3, 0.02), cabM); up.position.set(-1.05, 1.95, ROOM.z0 + 0.17); up.castShadow = true; scene.add(up);
  for (let i = 0; i < 3; i++) { const h = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.015, 0.02), steel); h.position.set(-1.6 + i * 0.55, 0.78, ROOM.z0 + 0.61); scene.add(h);
    const h2 = h.clone(); h2.position.set(-1.6 + i * 0.55, 1.66, ROOM.z0 + 0.35); scene.add(h2); }
  // tiles splash
  const [tc, tt] = canvas(256, 256); tt.fillStyle = '#ffffff'; tt.fillRect(0, 0, 256, 256); tt.strokeStyle = '#cfe3dc'; tt.lineWidth = 6; for (let i = 0; i <= 256; i += 64) { tt.beginPath(); tt.moveTo(i, 0); tt.lineTo(i, 256); tt.stroke(); tt.beginPath(); tt.moveTo(0, i); tt.lineTo(256, i); tt.stroke(); }
  const tl = tx(tc); tl.wrapS = tl.wrapT = THREE.RepeatWrapping; tl.repeat.set(7, 2);
  const sp = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 0.68), new THREE.MeshStandardMaterial({ map: tl, roughness: 0.3 })); sp.position.set(-1.05, 1.26, ROOM.z0 + 0.005); scene.add(sp);
  scene.add(prop('ceramic_vase_03', [-1.6, 0.92, ROOM.z0 + 0.3], 0, 1));
  scene.add(prop('wooden_bowl_01', [-0.6, 0.92, ROOM.z0 + 0.3], 0, 1.2)); }
const island = new THREE.Group(); island.position.copy(ISL); scene.add(island);
{ const b = new THREE.Mesh(new RoundedBoxGeometry(1.3, TOPY - 0.04, 0.7, 3, 0.02), std(0x2f6f8f, { roughness: 0.5 })); b.position.y = (TOPY - 0.04) / 2; b.castShadow = b.receiveShadow = true; island.add(b);
  // top with a hole for the sink: 4 slabs around a 0.5 x 0.36 opening
  for (const [w, d, x, z] of [[1.36, 0.17, 0, 0.2925], [1.36, 0.17, 0, -0.2925], [0.43, 0.42, 0.465, 0], [0.43, 0.42, -0.465, 0]]) { const s = new THREE.Mesh(new THREE.BoxGeometry(w, 0.04, d), topM); s.position.set(x, TOPY - 0.02, z); s.receiveShadow = true; island.add(s); }
  const inner = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.24, 0.42), new THREE.MeshPhysicalMaterial({ color: 0xb6c0ca, metalness: 0.9, roughness: 0.3, side: THREE.BackSide })); inner.position.y = TOPY - 0.12; island.add(inner);
  const tap = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.014, 12, 32, Math.PI), steel); tap.position.set(0.3, TOPY + 0.2, 0); tap.rotation.y = Math.PI / 2; island.add(tap);
  const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.02, 0.2, 16), steel); tb.position.set(0.3, TOPY + 0.1, 0.1); island.add(tb);
  island.add(prop('wooden_bowl_01', [0.45, TOPY, 0.05], 0, 1)); }
const sinkWater = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 } }, transparent: true, depthWrite: false,
  vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform float uT; varying vec2 vU; void main(){ vec2 p=vU*vec2(5.,4.2);
    float w = sin(p.x*3.1+uT*3.)*sin(p.y*2.7-uT*2.3)+sin((p.x+p.y)*4.3+uT*4.)*0.5;
    vec3 c = mix(vec3(0.55,0.8,0.9), vec3(0.97,1.0,1.0), smoothstep(0.5,1.4,w)); gl_FragColor = vec4(c, 0.72);
    #include <colorspace_fragment>
  }` });
const wat = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.42), sinkWater); wat.rotation.x = -Math.PI / 2; wat.position.y = TOPY - 0.07; wat.userData.noClip = true; island.add(wat);
const foamG = new THREE.Group(); island.add(foamG);
{ let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; const fm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, transparent: true, opacity: 0.92, clearcoat: 1 });
  for (let i = 0; i < 90; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.008 + r() * 0.016, 12, 8), fm); b.position.set((r() - 0.5) * 0.46, TOPY - 0.066, (r() - 0.5) * 0.38); b.scale.y = 0.7; b.userData.noClip = true; foamG.add(b); } }
const glass = (() => { const g = new THREE.Group(); const m = new THREE.MeshPhysicalMaterial({ color: 0xe6f6ff, roughness: 0.05, transmission: 0.6, transparent: true, opacity: 0.55, clearcoat: 1, side: THREE.DoubleSide });
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.03, 0.12, 32, 1, true), m); c.position.y = 0.06; g.add(c); const bt = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.008, 32), m); bt.position.y = 0.004; g.add(bt);
  g.traverse(o => { o.userData.noClip = true; }); scene.add(g); return g; })();

// ======================= macro world: the giant fingertip (aqua bath, bubbles), far right =======================
const MO = V(40, 0, 0);
const mw = new THREE.Group(); mw.position.copy(MO); scene.add(mw);
{ const [c, x] = canvas(512, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#7fe0f0'); g.addColorStop(0.5, '#2fb4d8'); g.addColorStop(1, '#127fb0'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 60; i++) { x.fillStyle = `rgba(255,255,255,${0.05 + (i % 5) * 0.02})`; x.beginPath(); x.arc((i * 97) % 512, (i * 211) % 1024, 6 + (i % 7) * 4, 0, 7); x.fill(); }
  mw.add(new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
mw.add(new THREE.HemisphereLight(0xeafcff, 0x3a8fb0, 1.6));
{ const k = new THREE.DirectionalLight(0xfff4ea, 2.6); k.position.set(2, 3, 4); mw.add(k); const r = new THREE.DirectionalLight(0xbff4ff, 2.2); r.position.set(-3, 1, -2); mw.add(r); const f = new THREE.DirectionalLight(0xfff0e6, 1.4); f.position.set(-1, 1.5, 5); mw.add(f); }
const skinTex = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#f2b9a2'; x.fillRect(0, 0, 512, 512); let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 5000; i++) { x.fillStyle = `rgba(${190 + r() * 50},${110 + r() * 40},${100 + r() * 30},${0.05 + r() * 0.06})`; x.fillRect(r() * 512, r() * 512, 1 + r() * 3, 1 + r() * 3); }
  x.strokeStyle = 'rgba(150,80,70,0.10)'; x.lineWidth = 2; for (let i = 0; i < 60; i++) { x.beginPath(); x.ellipse(256, 300, 30 + i * 7, 20 + i * 6, 0, 0, 7); x.stroke(); }   // fingerprint whorl
  const t = tx(c); return t; })();
function fingertip(seed = 1) {   // capsule finger along +y, pad facing +z; wrinkle(k) carves folds on the pad side
  const geo = new THREE.CapsuleGeometry(0.5, 2.6, 48, 200); const P = geo.attributes.position, N0 = geo.attributes.normal.array.slice(), P0 = P.array.slice();
  const m = new THREE.MeshPhysicalMaterial({ map: skinTex, color: 0xffe2d6, roughness: 0.42, clearcoat: 0.5, clearcoatRoughness: 0.25, sheen: 0.6, sheenColor: new THREE.Color(0xffd6c8) });
  const ms = new THREE.Mesh(geo, m); const g = new THREE.Group(); g.add(ms);
  const nail = new THREE.Mesh(new THREE.SphereGeometry(0.42, 40, 20), new THREE.MeshPhysicalMaterial({ color: 0xffd0c8, emissive: 0x5a2a24, emissiveIntensity: 0.25, roughness: 0.12, clearcoat: 1 })); nail.scale.set(0.9, 1.2, 0.22); nail.position.set(0, 1.35, -0.4); g.add(nail);
  const drops = []; { let s = seed * 31; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; const dm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0, transmission: 0.9, transparent: true, opacity: 0.5, clearcoat: 1, ior: 1.33 });
    for (let i = 0; i < 26; i++) { const a = (r() - 0.5) * 2.2, y = -0.4 + r() * 2.1; const d = new THREE.Mesh(new THREE.SphereGeometry(0.03 + r() * 0.05, 16, 12), dm); d.scale.z = 0.5; const rr = y > 1.3 ? Math.sqrt(Math.max(0, 0.25 - (y - 1.3) ** 2)) : 0.5;
      d.position.set(Math.sin(a) * (rr + 0.01), y, Math.cos(a) * (rr + 0.01)); d.lookAt(d.position.clone().multiplyScalar(2)); g.add(d); drops.push(d); } }
  g.userData.wrinkle = (k, wob = 0) => { for (let i = 0; i < P.count; i++) { const x = P0[i * 3], y = P0[i * 3 + 1], z = P0[i * 3 + 2];
      const pad = clamp((z + 0.25) / 0.45) * clamp((y - 0.05) / 0.5) * (1 - clamp((y - 1.62) / 0.22));
      const u = Math.atan2(x, z) * 0.5, w = Math.sin(34 * u + 3.6 * Math.sin(2.6 * y + seed) + 2.2 * Math.sin(7.3 * u - 3.1 * y) + 1.2 * Math.sin(13 * y + 5 * u)) + 0.3 * Math.sin(57 * u + 11 * y + seed * 2);
      const grooveDepth = 0.045 * k * pad * Math.pow(clamp((w + 0.1) / 1.1), 2.0);   // folds
      const shrink = 1 - 0.035 * k * pad;                                              // the pad shrinks
      const d = -grooveDepth; P.array[i * 3] = x * shrink + N0[i * 3] * d; P.array[i * 3 + 1] = y + N0[i * 3 + 1] * d; P.array[i * 3 + 2] = z * shrink + N0[i * 3 + 2] * d; }
    P.needsUpdate = true; geo.computeVertexNormals(); m.color.setRGB(1, 0.886 - 0.06 * k, 0.84 - 0.05 * k); };
  g.userData.drops = drops; g.userData.wrinkle(0); g.rotation.set(-0.12, 0, -0.18); g.position.y = -0.6; return g; }
const FT = fingertip(1); mw.add(FT);
const FT2 = fingertip(2); FT2.position.x = 1.4; FT2.rotation.z = 0.18; mw.add(FT2);
const bubbles = (() => { const N = 140, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3), d = []; let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) d.push([(r() - 0.5) * 6, r() * 6, (r() - 0.5) * 4 - 1, 0.3 + r() * 0.6]); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); x.strokeStyle = 'rgba(255,255,255,0.9)'; x.lineWidth = 4; x.beginPath(); x.arc(32, 32, 26, 0, 7); x.stroke(); x.fillStyle = 'rgba(255,255,255,0.25)'; x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(22, 22, 6, 0, 7); x.fill();
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.12, map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false })); mw.add(m);
  return { set(t) { for (let i = 0; i < N; i++) { const [x0, y0, z0, sp] = d[i]; p[i * 3] = x0 + Math.sin(t + i) * 0.1; p[i * 3 + 1] = ((y0 + t * sp) % 6) - 2.5; p[i * 3 + 2] = z0; } g.attributes.position.needsUpdate = true; } }; })();
// "water molecules" that would soak in (for the NOT WATER beat)
const mols = (() => { const g = new THREE.Group(); mw.add(g); const m = new THREE.MeshPhysicalMaterial({ color: 0x6fd0ff, emissive: 0x2a9fe0, emissiveIntensity: 0.4, roughness: 0.2, clearcoat: 1 }), h = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.2 });
  const L = []; for (let i = 0; i < 14; i++) { const o = new THREE.Group(); o.add(new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), m)); for (const s of [1, -1]) { const hh = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 8), h); hh.position.set(s * 0.06, 0.04, 0); o.add(hh); } g.add(o); L.push([o, (i / 14) * Math.PI * 2, 0.9 + (i % 3) * 0.25, -0.4 + (i % 5) * 0.35]); }
  return { g, set(k, t) { for (const [o, a, r, y] of L) { const rr = lerp(r, 0.62, k); o.position.set(Math.sin(a + t * 0.6) * rr, y, Math.cos(a + t * 0.6) * rr); o.rotation.set(t * 2 + a, t + a, 0); } } }; })();

// X-ray extras: red blood vessels + yellow nerves along every finger (on the bone groups), squeeze(k), nerve pulse, cut finger
const vesM = new THREE.MeshStandardMaterial({ color: 0xff3a4a, emissive: 0xff2030, emissiveIntensity: 0.9, roughness: 0.4 });
const nerM = new THREE.MeshBasicMaterial({ color: 0xffe14a, transparent: true, opacity: 0.9, toneMapped: false });
const VES = [], NER = [];
for (const H of [HL]) H.traverse(o => { if (o.isMesh && o.material === boneM && o.geometry.type === 'CapsuleGeometry' && o.parent && o.parent.parent && o.parent !== H) {
  const len = o.geometry.parameters.height ?? o.geometry.parameters.length, r = o.geometry.parameters.radius; const seg = o.parent;
  const v = capsule(V(r * 1.6, 0, 0.01), V(r * 1.6, len, 0.01), r * 0.42, vesM); seg.add(v); VES.push(v);
  const n = capsule(V(-r * 1.7, 0, 0.012), V(-r * 1.7, len, 0.012), r * 0.22, nerM.clone()); seg.add(n); NER.push(n); } });
// palm/wrist trunk lines
const trunkV = capsule(V(0.03, -0.75, 0.02), V(0.03, -0.12, 0.02), 0.012, vesM); HL.add(trunkV); VES.push(trunkV);
const trunkN = capsule(V(-0.02, -0.75, 0.022), V(-0.02, -0.12, 0.022), 0.008, nerM.clone()); HL.add(trunkN); NER.push(trunkN);
function vessels(sq) { for (const v of VES) v.scale.set(1 - 0.65 * sq, 1, 1 - 0.65 * sq); vesM.emissiveIntensity = 0.9 - 0.4 * sq; }
function nerves(t, on, cutFinger = -1) { NER.forEach((n, i) => { const ph = ((t * 2.2 - (n.getWorldPosition(V()).y - XO.y) * 1.2) % 1 + 1) % 1; n.material.opacity = on * (0.35 + 0.65 * Math.exp(-ph * 6)); n.visible = on > 0; }); }
const cutMark = (() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.012), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false })); m.rotation.z = 0.7; xr.add(m); const m2 = m.clone(); m2.rotation.z = -0.7; xr.add(m2); return { set(on, at) { m.visible = m2.visible = on; if (at) { m.position.copy(at); m2.position.copy(at); } } }; })();

// ======================= tyre world: wet road, chunky tread spraying water (far back) =======================
const SO = V(0, 0, -40);
const road = new THREE.Group(); road.position.copy(SO); scene.add(road);
{ const r = new THREE.Mesh(new THREE.PlaneGeometry(14, 30), pbr('asphalt_02', 10, { roughness: 0.18, color: 0x6a6e74 })); r.rotation.x = -Math.PI / 2; r.receiveShadow = true; road.add(r);
  for (let i = -6; i <= 6; i++) { const ln = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 1.2), new THREE.MeshStandardMaterial({ color: 0xf4f1e0, roughness: 0.4 })); ln.rotation.x = -Math.PI / 2; ln.position.set(-1.2, 0.002, i * 2.2); road.add(ln); }
  const sky = new THREE.Mesh(new THREE.SphereGeometry(28, 32, 16), new THREE.MeshBasicMaterial({ color: 0xa9d4ee, side: THREE.BackSide })); road.add(sky);
  const s = new THREE.DirectionalLight(0xffffff, 2.8); s.position.set(3, 6, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); road.add(s, s.target);
  road.add(new THREE.HemisphereLight(0xdff0ff, 0x505860, 1.5)); }
const TY = (() => { const g = new THREE.Group(); road.add(g); const R = 0.36, W = 0.26; const rub = std(0x45484f, { roughness: 0.5 });
  const core = new THREE.Mesh(new THREE.CylinderGeometry(R - 0.03, R - 0.03, W, 64), rub); core.rotation.z = Math.PI / 2; g.add(core);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.6, R * 0.6, W + 0.01, 48), new THREE.MeshPhysicalMaterial({ color: 0xc7ccd3, metalness: 1, roughness: 0.25 })); hub.rotation.z = Math.PI / 2; g.add(hub);
  for (let i = 0; i < 5; i++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(W + 0.02, 0.05, R * 0.5), new THREE.MeshPhysicalMaterial({ color: 0x8a9099, metalness: 0.8, roughness: 0.3 })); sp.rotation.x = i / 5 * Math.PI * 2; g.add(sp); }
  const n = 36; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; for (const side of [-1, 1]) { const b = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.04, 0.05, 2, 0.01), rub); const off = side * 0.065 + (i % 2 ? 0.015 : -0.015) * side;
      b.position.set(off, Math.cos(a) * (R - 0.01), Math.sin(a) * (R - 0.01)); b.rotation.x = a; b.rotation.y = side * 0.35; g.add(b); } }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.position.y = R + 0.02; return g; })();
const spray = (() => { const N = 500, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3), d = []; let s = 13; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) d.push([r(), (r() - 0.5) * 2, r()]); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.04, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.85, depthWrite: false, color: 0xe8f6ff })); road.add(m);
  return { set(t, at) { for (let i = 0; i < N; i++) { const [a, sx, v] = d[i]; const k = (a + t * 1.6) % 1; p[i * 3] = at.x + sx * (0.14 + k * 0.5); p[i * 3 + 1] = 0.02 + Math.sin(k * Math.PI) * (0.15 + v * 0.25); p[i * 3 + 2] = at.z - k * (0.6 + v * 0.8); } g.attributes.position.needsUpdate = true; } }; })();
const puddle = (() => { const m = new THREE.Mesh(new THREE.CircleGeometry(1, 48), new THREE.MeshPhysicalMaterial({ color: 0x9fc7e0, roughness: 0.02, metalness: 0.2, clearcoat: 1, transparent: true, opacity: 0.55 })); m.rotation.x = -Math.PI / 2; m.scale.set(1.4, 3, 1); m.position.set(0, 0.004, -1); road.add(m); return m; })();

// ======================= people =======================
const MOM = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(MOM.root);
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, w = 'room') { MOM.root.visible = false; xr.visible = w === 'xr'; mw.visible = w === 'mac'; road.visible = w === 'road';
  sun.visible = hemi.visible = fill.visible = dust.visible = w === 'room'; faceKey.intensity = 0; dust.rotation.y = t * 0.01; sinkWater.uniforms.uT.value = t;
  foamG.children.forEach((b, i) => { b.position.y = TOPY - 0.066 + Math.sin(t * 2 + i) * 0.003; }); glass.visible = false; FT2.visible = false; mols.g.visible = false; FT.userData.drops.forEach(d => { if (d.userData.y0 != null) d.position.y = d.userData.y0; }); cutMark.set(false); bubbles.set(t); }
function fwd(P) { const f = P.mouthPos().sub(P.headPos()); f.y = 0; return f.normalize(); }
function faceCam(P, t, d, side = 0.3, fov = 28, look = 0, up = 0) { const hp = P.headPos(), f = fwd(P), sv = V(-f.z, 0, f.x);
  shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(V(0, up, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.02);
  faceKey.position.copy(hp).addScaledVector(f, 0.7).addScaledVector(sv, 0.3).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO), look.clone().add(XO), fov, roll);
const mCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(MO), look.clone().add(MO), fov, roll);
const rCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(SO), look.clone().add(SO), fov, roll);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DO FINGERS<br>WRINKLE?</div>`;
const MOMSPOT = ISL.clone().add(V(0, 0, -0.5));   // behind the island, facing the camera (+z), window behind her
const rodClock = (t0, t1, t) => { const s = Math.round(lerp(t0, t1, t)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };

// ======================= shots =======================
const FN = [
  // 0 HOOK: frame 1 = giant wet fingertip wrinkling up live (orbit) + yellow question; then mum lifts her hands from the sink and stares at them
  (t, T) => { const H = Math.min(1.3, T.dur * 0.55);
    if (t < H) { base(t, 'mac'); FT.userData.wrinkle(smooth(range(t, 0.05, H * 0.8))); const a = 1.2 - 1.3 * smooth(t / H);
      mCam(V(Math.sin(a) * 3.6, 1.3 + 0.2 * t, Math.cos(a) * 3.6).add(hand(t, 3)), V(0.15, 0.75, 0), 34, 0.04 - 0.05 * t); return { exposure: 1.05, bloom: 0.35, gfx: Q(t) }; }
    base(t); place(MOM, t, MOMSPOT, 0, clipOr('kimodo/pr_look', 'kimodo/kn_look'), 0.6 + (t - H) * 0.0, 1.0); MOM.setFace({ brow: 0.45, wide: 0.4, blink: blinkAt(t), look: [0, -0.25] });
    const hp = MOM.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4;
    shotCam(L3(hp.clone().add(V(0.4, -0.05, 1.45)), hp.clone().add(V(0.3, -0.05, 1.2)), smooth(range(t, H, T.dur - H))).add(hand(t)), hp.clone().add(V(0, -0.22, 0)), 36, 0.02);
    return { exposure: 1.0, gfx: Q(t) }; },
  // 1 not the skin soaking up water: molecules swirl at a smooth fingertip and bounce off; NOT WATER stamp
  (t, T) => { base(t, 'mac'); FT.userData.wrinkle(0); mols.g.visible = true; mols.set(0.5 + 0.5 * Math.sin(t * 3), t); mols.g.position.y = 0.5;
    const a = -0.2 + 0.25 * smooth(t / T.dur); mCam(V(Math.sin(a) * 4.0, 1.1, Math.cos(a) * 4.0).add(hand(t, 3)), V(0.1, 0.6, 0), 36, 0);
    return { exposure: 1.05, bloom: 0.3, gfx: t > T.dur * 0.45 ? gfxBox(chip('NOT SOAKING', '#ff4d4d', '#fff', 72 * pop(t, T.dur * 0.45)), 12) : gfxBox(chip('WATER IN?', '#fff', '#1d4fa0', 66), 12) }; },
  // 2 it's your NERVES: X-ray hand, yellow nerve pulses race from the wrist to the fingertips
  (t, T) => { base(t, 'xr'); xrWorld(t, { curlL: 0.05 }); HR.visible = false; HL.position.set(0, -0.1, 0); vessels(0); nerves(t, 1);
    xrCam(L3(V(0.15, -0.05, 2.0), V(0.05, 0.0, 1.6), smooth(t / T.dur)).add(hand(t, 2)), V(0, -0.05, 0), 36, -0.03);
    return { exposure: 1.05, bloom: 0.8, gfx: gfxBox(chip('NERVES', '#ffe14a', '#111', 90 * pop(t, 0.1)), 10) }; },
  // 3 after five minutes the brain squeezes the fingertip blood vessels: stopwatch 0:00 -> 5:00, red vessels narrow (punch in to one finger)
  (t, T) => { base(t, 'xr'); xrWorld(t, { curlL: 0.05 }); HR.visible = false; HL.position.set(0, -0.1, 0); const sq = smooth(range(t, T.dur * 0.35, T.dur * 0.5)); vessels(sq); nerves(t, 0.6);
    const tip = V(0.0, 0.18, 0); const k = smooth(t / T.dur);
    xrCam(L3(V(0.0, 0.1, 1.6), V(0.0, 0.2, 0.8), k).add(hand(t, 2)), L3(V(0, 0.05, 0), tip, k), 36, 0.0);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip(rodClock(0, 300, smooth(range(t, 0, T.dur * 0.4))), '#111', '#ffd23f', 96) + (sq > 0.2 ? '<br><br>' + chip('VESSELS SQUEEZE', '#ff3a4a', '#fff', 56) : ''), 10) }; },
  // 4 the pad shrinks underneath, so the skin on top folds: macro, folds carve in, low side angle
  (t, T) => { base(t, 'mac'); const k = smooth(range(t, 0.1, T.dur * 0.7)); FT.userData.wrinkle(k); const a = 0.9 - 0.5 * smooth(t / T.dur);
    mCam(V(Math.sin(a) * 2.6, 0.9 + 0.3 * smooth(t / T.dur), Math.cos(a) * 2.6).add(hand(t, 3)), V(0.12, 0.8, 0), 34, 0.05);
    return { exposure: 1.05, bloom: 0.3, gfx: k > 0.4 ? gfxBox(chip('SKIN FOLDS', '#ffd23f', '#111', 76 * pop(t, T.dur * 0.3)), 12) : '' }; },
  // 5 cut nerve -> never wrinkles: two fingertips, left wrinkled, right smooth; then X-ray with the nerve cut (red X)
  (t, T) => { const H = T.dur * 0.55;
    if (t < H) { base(t, 'mac'); FT.userData.wrinkle(1); FT2.visible = true; FT2.userData.wrinkle(0); FT.position.x = 0;
      mCam(L3(V(0.7, 1.2, 5.4), V(0.7, 1.15, 4.9), smooth(t / H)).add(hand(t, 3)), V(0.7, 0.55, 0), 36, 0);
      return { exposure: 1.05, bloom: 0.3, gfx: gfxBox(chip('NERVE OK', '#1eaa50', '#fff', 52) + '&nbsp;&nbsp;' + chip('NERVE CUT', '#ff3a4a', '#fff', 52), 12) }; }
    base(t, 'xr'); xrWorld(t, { curlL: 0.05 }); HR.visible = false; HL.position.set(0, -0.1, 0); vessels(0); nerves(t, 1);
    const at = V(-0.035, 0.05, 0.03); cutMark.set(true, at); const finger = NER.filter(n => n.getWorldPosition(V()).x - XO.x > 0.0); finger.forEach(n => { n.material.opacity = 0.12; });
    xrCam(L3(V(0.1, 0.1, 1.2), V(0.05, 0.12, 0.95), smooth(range(t, H, T.dur - H))).add(hand(t, 2)), V(0.02, 0.1, 0), 36, 0);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('NO WRINKLES', '#ff3a4a', '#fff', 70 * pop(t, H)), 12) }; },
  // 6 like tyre treads, better grip on wet things: tyre rolls through a puddle spraying water from the grooves; then mum grips a wet glass
  (t, T) => { const H = T.dur * 0.55;
    if (t < H) { base(t, 'road'); const z = lerp(1.5, -2.5, t / H); TY.position.z = z; TY.rotation.x = -(z / 0.36); spray.set(t, V(0, 0, z));
      rCam(V(1.3 - 0.2 * t, 0.55, z + 1.9).add(hand(t, 3)), V(0, 0.3, z - 0.2), 38, 0.04); return { exposure: 1.05, bloom: 0.3, gfx: gfxBox(chip('TYRE TREADS', '#ffd23f', '#111', 70 * pop(t, 0.1)), 12) }; }
    base(t, 'mac'); FT.userData.wrinkle(1); const k = range(t, H, T.dur - H);
    FT.userData.drops.forEach((d, i) => { d.userData.y0 ??= d.position.y; d.position.y = d.userData.y0 - ((k * 1.4 + i * 0.13) % 1.4); });
    const a = -0.5 + 0.4 * smooth(k); mCam(V(Math.sin(a) * 2.4, 1.2, Math.cos(a) * 2.4).add(hand(t, 3)), V(0.1, 0.85, 0), 34, -0.03);
    return { exposure: 1.05, bloom: 0.3, gfx: gfxBox(chip('BETTER GRIP?', '#ffd23f', '#111', 70 * pop(t, H)), 12) }; },
  // 7 END: so next time you're in the bath, ask...: hands up out of the sink, she looks at her fingertips (loops to the giant fingertip)
  (t, T) => { base(t); place(MOM, t, MOMSPOT, 0, clipOr('kimodo/pr_look', 'kimodo/kn_look'), 0.2 + t * 0.0, 1.0); MOM.setFace({ brow: 0.3, smile: 0.2, blink: blinkAt(t + 1), look: [0, -0.2] });
    const hp = MOM.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; const k = smooth(t / T.dur);
    shotCam(L3(hp.clone().add(V(-0.35, -0.05, 1.5)), hp.clone().add(V(-0.25, -0.05, 1.2)), k).add(hand(t)), hp.clone().add(V(0, -0.22, 0)), 36, 0.02); return { exposure: 1.0 }; },
];
const CUTS = { 0: [1.3], 3: [1.6, 3.2], 4: [1.6], 5: [1.6], 6: [1.76], 7: [1.4] };
const PUNCH = { 3: [[1.6, 0.85]], 4: [[1.6, 0.8]], 7: [[1.4, 0.8]], 2: [[0.8, 0.82]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { MOM, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
