// "He Cracked Only ONE Hand for 60 Years" (What If): Dr Donald Unger, 2009 Ig Nobel Medicine; 2015 cine-MRI (Univ. of Alberta).
// BRIGHT daytime look: mint doctor's study with a big sunny window + X-ray lightbox, glowing X-ray hands on a blue field,
// a giant joint macro (bubble forms), white MRI room, Ig Nobel stage. Real MakeHuman cast, mocap only.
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
for (const n of ['WoodenChair_01', 'WoodenTable_01', 'wooden_bookshelf_worn', 'desk_lamp_arm_01', 'binder_notebook', 'ceramic_vase_03', 'modern_arm_chair_01', 'stationery_supplies'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/kn_crack', 'kimodo/kn_look', 'kimodo/kn_proud', 'kimodo/kn_wag', 'kimodo/explain', 'kimodo/coin_look', 'kimodo/pp_ask', '13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_grandpa', 'real_mom', 'real_teen'], okClips);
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
  // framed diplomas on the right wall
  for (const [i, zz] of [[0, -0.6], [1, 0.05]]) { const [dc, dx] = canvas(400, 300); dx.fillStyle = '#fbf6e8'; dx.fillRect(0, 0, 400, 300); dx.fillStyle = '#2b3a55'; dx.textAlign = 'center'; dx.font = `700 34px Georgia, serif`; dx.fillText(i ? 'Medical Board' : 'Doctor of Medicine', 200, 90); dx.font = `400 24px Georgia, serif`; dx.fillText('Donald L. Unger', 200, 150); dx.fillStyle = '#c0392b'; dx.beginPath(); dx.arc(200, 225, 30, 0, 7); dx.fill();
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.36, 0.03), std(0x3a2a1e, { roughness: 0.4 })); fr.position.set(ROOM.x1 - 0.02, 1.65, zz); fr.rotation.y = -Math.PI / 2; scene.add(fr);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.3), new THREE.MeshStandardMaterial({ map: tx(dc), roughness: 0.7 })); p.position.set(ROOM.x1 - 0.04, 1.65, zz); p.rotation.y = -Math.PI / 2; scene.add(p); }
}
const desk = prop('WoodenTable_01', [1.35, 0, 0.9], Math.PI / 2, 1); desk.scale.y = 1.36; scene.add(desk);
const deskTop = new THREE.Box3().setFromObject(desk).max.y;
scene.add(prop('wooden_bookshelf_worn', [-1.7, 0, 1.2], Math.PI / 2, 1));
scene.add(prop('modern_arm_chair_01', [-0.6, 0, 1.35], Math.PI * 0.85, 1));
scene.add(prop('stationery_supplies', [1.35, deskTop, 0.75], 0.3, 1));
scene.add(prop('binder_notebook', [1.3, deskTop, 1.1], -0.4, 1));
// X-ray lightbox on the left wall: two hand films (LEFT cracked / RIGHT never)
function drawHand(x, cx, cy, sc, mirror, o = {}) {   // 2D X-ray hand (white bones on black film)
  x.save(); x.translate(cx, cy); x.scale(mirror ? -sc : sc, sc); x.lineCap = 'round';
  const bone = (ax, ay, bx, by, w) => { x.lineWidth = w; x.strokeStyle = o.col || 'rgba(235,245,255,0.92)'; x.beginPath(); x.moveTo(ax, ay); x.lineTo(bx, by); x.stroke();
    x.fillStyle = o.col || 'rgba(255,255,255,0.95)'; for (const [px, py] of [[ax, ay], [bx, by]]) { x.beginPath(); x.arc(px, py, w * 0.62, 0, 7); x.fill(); } };
  x.fillStyle = 'rgba(120,150,190,0.22)'; x.beginPath(); x.ellipse(0, -60, 150, 230, 0, 0, 7); x.fill();
  bone(-35, 260, -30, 80, 30); bone(35, 260, 30, 80, 26);                     // radius, ulna
  for (let i = 0; i < 8; i++) { x.fillStyle = 'rgba(240,248,255,0.9)'; x.beginPath(); x.arc(-45 + (i % 4) * 30, 45 - Math.floor(i / 4) * 28, 15, 0, 7); x.fill(); }
  const F = [[-80, -0.75, [90, 55, 45]], [-48, -0.12, [140, 75, 45, 30]], [-14, -0.02, [150, 85, 50, 32]], [20, 0.08, [140, 80, 48, 30]], [52, 0.2, [120, 60, 38, 26]]];
  F.forEach(([bx, ang, L], fi) => { let px = bx * 0.5, py = 10, a = -Math.PI / 2 + ang; const w0 = fi === 0 ? 22 : 18;
    L.forEach((len, k) => { const nx = px + Math.cos(a) * len, ny = py + Math.sin(a) * len; bone(px, py, nx, ny, w0 - k * 3);
      if (k === (fi === 0 ? 1 : 1) && o.joints) { x.fillStyle = o.joints; x.beginPath(); x.arc(px, py, 11, 0, 7); x.fill(); }
      px = nx; py = ny; a += (fi === 0 ? 0.25 : 0.03); }); });
  x.restore(); }
const lightbox = (() => { const [c, x] = canvas(1400, 900); const t = tx(c);
  const g = new THREE.Group(); g.position.set(ROOM.x0 + 0.04, 1.55, -0.35); g.rotation.y = Math.PI / 2; scene.add(g);
  const fr = new THREE.Mesh(new RoundedBoxGeometry(1.28, 0.84, 0.06, 3, 0.02), std(0xe8ecef, { roughness: 0.35, metalness: 0.2 })); g.add(fr);
  const sm = new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.77), sm); scr.position.z = 0.032; g.add(scr);
  const L = new THREE.PointLight(0xdff0ff, 1.2, 3, 2); L.position.set(0, 0, 0.5); g.add(L);
  function set(on = 1, checks = 0) { x.fillStyle = '#eaf6ff'; x.fillRect(0, 0, 1400, 900);
    for (const [i, fx] of [[0, 360], [1, 1040]]) { x.fillStyle = '#0b1220'; x.fillRect(fx - 300, 60, 600, 780); drawHand(x, fx, 520, 1.25, i === 1, {});
      x.fillStyle = '#ffffff'; x.font = `800 44px ${FONT}`; x.textAlign = 'center'; x.fillText(i ? 'RIGHT' : 'LEFT', fx, 120);
      if (checks > 0) { const k = clamp(checks * 2 - i), sc = 1.6 - 0.6 * back(k); if (k > 0) { x.save(); x.translate(fx, 640); x.scale(sc, sc); x.globalAlpha = Math.min(1, k * 2); x.fillStyle = 'rgba(30,170,80,0.92)'; x.beginPath(); x.arc(0, 0, 110, 0, 7); x.fill();
        x.strokeStyle = '#fff'; x.lineWidth = 26; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(-50, 0); x.lineTo(-12, 40); x.lineTo(55, -42); x.stroke(); x.restore(); } } }
    sm.color.setScalar(on); t.needsUpdate = true; }
  set(); return { g, set, scr }; })();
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

// ======================= 3. giant joint macro (the bubble), far right =======================
const JO = V(40, 0, 0);
const jw = new THREE.Group(); jw.position.copy(JO); scene.add(jw);
{ const [c, x] = canvas(512, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#2a79cf'); g.addColorStop(1, '#123f86'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  const bg = new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })); jw.add(bg);
  jw.add(new THREE.HemisphereLight(0xdff0ff, 0x304060, 0.9)); const d = new THREE.DirectionalLight(0xffffff, 1.6); d.position.set(2, 3, 4); jw.add(d); }
const jBone = new THREE.MeshPhysicalMaterial({ color: 0xd9c4a0, roughness: 0.75, clearcoat: 0.15 });
const jCart = new THREE.MeshPhysicalMaterial({ color: 0xcfe7f5, roughness: 0.2, clearcoat: 1, transmission: 0, opacity: 0.95, transparent: true });
const lowerB = new THREE.Group(); jw.add(lowerB);
lowerB.add(capsule(V(0, -2.2, 0), V(0, -0.35, 0), 0.32, jBone)); { const h = new THREE.Mesh(new THREE.SphereGeometry(0.52, 40, 24), jBone); h.scale.set(1, 0.7, 0.9); h.position.y = -0.3; lowerB.add(h);
  const ca = new THREE.Mesh(new THREE.SphereGeometry(0.54, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2.6), jCart); ca.scale.set(1, 0.7, 0.92); ca.position.y = -0.3; lowerB.add(ca); }
const upperB = new THREE.Group(); jw.add(upperB);
upperB.add(capsule(V(0, 0.35, 0), V(0, 2.1, 0), 0.28, jBone)); { const h = new THREE.Mesh(new THREE.SphereGeometry(0.46, 40, 24), jBone); h.scale.set(1, 0.55, 0.9); h.position.y = 0.42; upperB.add(h);
  const ca = new THREE.Mesh(new THREE.SphereGeometry(0.47, 40, 24, 0, Math.PI * 2, Math.PI / 1.6, Math.PI - Math.PI / 1.6), jCart); ca.scale.set(1, 0.55, 0.9); ca.position.y = 0.42; upperB.add(ca); }
const fluid = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 1, 48, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xffe28a, transparent: true, opacity: 0.32, roughness: 0.1, side: THREE.DoubleSide, depthWrite: false })); jw.add(fluid);
const capsuleM = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.7, 1, 48, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xf6b0a0, transparent: true, opacity: 0.25, roughness: 0.4, side: THREE.DoubleSide, depthWrite: false })); jw.add(capsuleM);
const bubble = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.02, metalness: 0, clearcoat: 1, transparent: true, opacity: 0.85, emissive: 0x8fd0ff, emissiveIntensity: 0.6 })); jw.add(bubble);
const ring2 = new THREE.Mesh(new THREE.TorusGeometry(1, 0.02, 8, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, toneMapped: false })); ring2.rotation.x = Math.PI / 2; jw.add(ring2);
const pullArrow = (() => { const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false });
  for (const s of [1, -1]) { const a = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.3, 24), m); a.position.y = s * 0.15; a.rotation.z = s > 0 ? 0 : Math.PI; const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.4, 12), m); sh.position.y = -s * 0.15; const gg = new THREE.Group(); gg.add(a, sh); gg.userData.s = s; g.add(gg); }
  g.position.x = 1.05; jw.add(g); return g; })();
function joint(gap, bub, ringK = -1) {   // gap 0.08 .. 0.5, bub = bubble radius
  const lowY = -0.3 + 0.36 * 0.7, upY = lowY + gap;
  lowerB.position.y = 0; upperB.position.y = upY - 0.17 + 0.02; fluid.position.y = (lowY + upY) / 2; fluid.scale.set(1, Math.max(0.05, upY - lowY + 0.2), 1); capsuleM.position.y = fluid.position.y; capsuleM.scale.set(1, upY - lowY + 0.9, 1);
  bubble.position.set(0.05, (lowY + upY) / 2, 0.1); bubble.scale.setScalar(Math.max(0.0001, bub)); bubble.visible = bub > 0.001;
  ring2.position.copy(bubble.position); ring2.scale.setScalar(0.2 + Math.max(0, ringK) * 1.6); ring2.material.opacity = ringK >= 0 && ringK < 1 ? (1 - ringK) : 0;
  pullArrow.children.forEach(g => g.position.y = (g.userData.s > 0 ? upY + 0.55 : lowY - 0.55)); }

// ======================= 4. MRI room (white, clean, bright), far left =======================
const MO = V(-40, 0, 0);
const mri = new THREE.Group(); mri.position.copy(MO); scene.add(mri);
{ const wm = std(0x8fb4c8, { roughness: 0.8 }); const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), std(0x5d6b78, { roughness: 0.35 })); fl.rotation.x = -Math.PI / 2; mri.add(fl);
  for (const [w, pos, ry] of [[8, [0, 1.5, -3], 0], [8, [-3, 1.5, 0], Math.PI / 2], [8, [3, 1.5, 0], -Math.PI / 2], [8, [0, 1.5, 3], Math.PI]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 3), wm); m.position.set(...pos); m.rotation.y = ry; mri.add(m); }
  const stripe = new THREE.Mesh(new THREE.PlaneGeometry(6, 0.12), std(0x2aa6c8)); stripe.position.set(0, 1.1, -2.99); mri.add(stripe);
  mri.add(new THREE.HemisphereLight(0xffffff, 0x8090a0, 1.1)); const p = new THREE.PointLight(0xffffff, 2.2, 9, 1.2); p.position.set(1.5, 2.6, 1.5); mri.add(p); const ds = new THREE.DirectionalLight(0xfff4e8, 1.4); ds.position.set(3, 4, 3); ds.target.position.set(0, 1, -1.4); mri.add(ds, ds.target);
  for (let i = -1; i <= 1; i++) { const pan = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.5), new THREE.MeshBasicMaterial({ color: 0xffffff })); pan.rotation.x = Math.PI / 2; pan.position.set(i * 1.3, 2.99, 0); mri.add(pan); } }
const scanner = (() => { const g = new THREE.Group(); g.position.set(0, 0, -1.4); mri.add(g);
  const body = new THREE.Mesh(new RoundedBoxGeometry(2.3, 2.2, 1.3, 6, 0.25), std(0xeef2f5, { roughness: 0.3 })); body.position.y = 1.1; g.add(body);
  const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 1.32, 48, 1, true), std(0x56626c, { side: THREE.DoubleSide })); bore.rotation.x = Math.PI / 2; bore.position.y = 1.05; g.add(bore);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.06, 16, 64), std(0x2aa6c8, { roughness: 0.3 })); lip.position.set(0, 1.05, 0.66); g.add(lip);
  const blk = new THREE.Mesh(new THREE.CircleGeometry(0.36, 48), new THREE.MeshBasicMaterial({ color: 0x1a2a35 })); blk.position.set(0, 1.05, 0.2); g.add(blk);
  const bed = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.12, 2.0, 3, 0.04), std(0xe9eef1, { roughness: 0.4 })); bed.position.set(0, 0.78, 1.3); g.add(bed);
  const leg = new THREE.Mesh(new RoundedBoxGeometry(0.4, 0.72, 1.4, 3, 0.05), std(0xcfd8de)); leg.position.set(0, 0.36, 1.3); g.add(leg);
  const lg = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.12), new THREE.MeshBasicMaterial({ color: 0x2aa6c8 })); lg.position.set(0, 1.95, 0.651); g.add(lg);
  return g; })();
// tube + cable that pulls the finger (the 2015 rig), on the bed's front edge
const rig = (() => { const g = new THREE.Group(); g.position.set(0, 0.92, -0.3); mri.add(g);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.22, 24), new THREE.MeshPhysicalMaterial({ color: 0xcfefff, transparent: true, opacity: 0.55, roughness: 0.05 })); tube.rotation.x = Math.PI / 2; g.add(tube);
  const cab = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1.2, 8), std(0x333a40, { metalness: 0.6 })); cab.rotation.x = Math.PI / 2; cab.position.z = -0.7; g.add(cab);
  return g; })();
// monitor showing the cine-MRI of a finger joint (grey bones, bright fluid, a dark cavity appears)
const monitor = (() => { const [c, x] = canvas(900, 1200); const t = tx(c); const g = new THREE.Group(); g.position.set(1.55, 1.45, -0.2); g.rotation.y = -0.65; mri.add(g);
  const fr = new THREE.Mesh(new RoundedBoxGeometry(0.7, 0.92, 0.05, 3, 0.02), std(0x1c2228, { roughness: 0.4 })); g.add(fr);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.64, 0.86), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.z = 0.027; g.add(scr);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.0, 12), std(0x9aa4ac, { metalness: 0.6 })); arm.position.y = -0.95; g.add(arm);
  function set(k, time) { x.fillStyle = '#050608'; x.fillRect(0, 0, 900, 1200); x.fillStyle = '#7fd3ff'; x.font = `700 40px ${FONT}`; x.textAlign = 'left'; x.fillText('CINE MRI · FINGER', 40, 70); x.textAlign = 'right'; x.fillText(time, 860, 70);
    const gap = 30 + k * 70, cy = 640; const grd = (x0, y0, r) => { const gg = x.createRadialGradient(x0, y0, 10, x0, y0, r); gg.addColorStop(0, '#d8d8d8'); gg.addColorStop(1, '#6a6a6a'); return gg; };
    x.fillStyle = 'rgba(160,160,160,0.25)'; x.fillRect(280, 140, 340, 1000);
    x.fillStyle = grd(450, cy + gap / 2 + 250, 300); x.beginPath(); x.roundRect(345, cy + gap / 2, 210, 520, 90); x.fill();
    x.fillStyle = grd(450, cy - gap / 2 - 250, 300); x.beginPath(); x.roundRect(355, cy - gap / 2 - 500, 190, 500, 80); x.fill();
    x.fillStyle = '#f4f4f4'; x.globalAlpha = 0.9; x.beginPath(); x.ellipse(450, cy, 110, gap / 2 + 8, 0, 0, 7); x.fill(); x.globalAlpha = 1;
    if (k > 0.55) { const r = 26 + (k - 0.55) / 0.45 * 44; x.fillStyle = '#000'; x.beginPath(); x.ellipse(450, cy, r * 1.3, Math.min(r, gap / 2 + 4), 0, 0, 7); x.fill(); x.strokeStyle = '#ffd23f'; x.lineWidth = 6; x.beginPath(); x.arc(450, cy, r * 1.3 + 30, 0, 7); x.stroke(); }
    x.fillStyle = '#ffd23f'; x.font = `800 46px ${FONT}`; x.textAlign = 'center'; x.fillText(k > 0.55 ? 'CAVITY FORMS' : 'PULLING...', 450, 1150); t.needsUpdate = true; }
  set(0, '0.00 s'); return { g, set }; })();

// ======================= 5. Ig Nobel stage, far back =======================
const SO = V(0, 0, -40);
const stage = new THREE.Group(); stage.position.copy(SO); scene.add(stage);
{ const cm = new THREE.MeshStandardMaterial({ color: 0x8a1a2a, roughness: 0.8, side: THREE.DoubleSide });
  const geo = new THREE.PlaneGeometry(9, 5, 160, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 9) * 0.08); geo.computeVertexNormals();
  const cur = new THREE.Mesh(geo, cm); cur.position.set(0, 2.5, -2.2); stage.add(cur);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 6), pbr('oak_veneer_01', 4, { color: 0x9a6a40, roughness: 0.35 })); fl.rotation.x = -Math.PI / 2; fl.position.z = 0.5; stage.add(fl);
  const [c, x] = canvas(1600, 360); x.fillStyle = '#f6efe0'; x.fillRect(0, 0, 1600, 360); x.fillStyle = '#1d2c55'; x.textAlign = 'center'; x.font = `900 120px ${FONT}`; x.fillText('IG NOBEL PRIZE', 800, 160); x.font = `700 64px ${FONT}`; x.fillStyle = '#b02a1a'; x.fillText('MEDICINE · 2009', 800, 270);
  const ban = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.72), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.7 })); ban.position.set(0, 2.75, -2.1); stage.add(ban);
  stage.add(new THREE.HemisphereLight(0xffe8d0, 0x402020, 1.5));
  const spot = new THREE.SpotLight(0xfff0d8, 60, 14, 0.42, 0.5, 1.4); spot.position.set(0.6, 6, 3.5); spot.target.position.set(0, 1.2, -0.3); spot.castShadow = true; stage.add(spot, spot.target);
  const f2 = new THREE.PointLight(0xffd7b0, 3, 7, 1.4); f2.position.set(-1.2, 2.2, 2.0); stage.add(f2);
  const lec = new THREE.Mesh(new RoundedBoxGeometry(0.62, 1.05, 0.45, 3, 0.03), pbr('oak_veneer_01', 1, { color: 0x7a4e2e, roughness: 0.4 })); lec.position.set(0.0, 0.525, 0.4); lec.rotation.x = 0; stage.add(lec);
  // trophy on the lectern
  const gold = new THREE.MeshStandardMaterial({ color: 0xffc642, metalness: 1, roughness: 0.22 });
  const cup = new THREE.Mesh(new THREE.LatheGeometry([V(0, 0), V(0.07, 0), V(0.07, 0.02), V(0.02, 0.04), V(0.02, 0.12), V(0.09, 0.2), V(0.1, 0.3), V(0.0, 0.3)].map(v => new THREE.Vector2(v.x, v.y)), 40), gold);
  cup.position.set(-0.18, 1.05, 0.45); stage.add(cup); }

// ======================= people =======================
const DOC = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(DOC.root);
const MOM = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(MOM.root);
const KID = makeReal({ who: 'real_teen', idle: [0.3, 0.35] }); scene.add(KID.root);
KID.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x3f6fa8); o.material.roughness = 0.95; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, w = 'room') { DOC.root.visible = MOM.root.visible = KID.root.visible = false; xr.visible = w === 'xr'; jw.visible = w === 'joint'; mri.visible = w === 'mri'; stage.visible = w === 'stage';
  sun.visible = hemi.visible = fill.visible = dust.visible = w === 'room'; faceKey.intensity = 0; dust.rotation.y = t * 0.01; lightbox.set(1, 0); }
function fwd(P) { const f = P.mouthPos().sub(P.headPos()); f.y = 0; return f.normalize(); }
function faceCam(P, t, d, side = 0.3, fov = 28, look = 0, up = 0) { const hp = P.headPos(), f = fwd(P), sv = V(-f.z, 0, f.x);
  shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(V(0, up, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.02);
  faceKey.position.copy(hp).addScaledVector(f, 0.7).addScaledVector(sv, 0.3).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const DOCSPOT = V(-0.9, 0, -0.35);   // in front of the lightbox, facing +x (toward the room / camera)
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO), look.clone().add(XO), fov, roll);
const jCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(JO), look.clone().add(JO), fov, roll);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;

// ======================= shots =======================
const FN0 = [
  // 0 HOOK: CRACK! a joint bursts on a glowing X-ray hand (1st second), then mum wags her finger at young Donald
  (t, T) => { base(t, t < 1.15 ? 'xr' : 'room');
    if (t < 1.15) { xrWorld(t, { curlL: 0.15 + 0.5 * smooth(t / 0.4), pushL: 0.35 * smooth(range(t, 0.25, 0.15)), hotL: t > 0.38 ? 1 - range(t, 0.38, 0.7) : 0, burst: range(t, 0.36, 0.5) });
      HR.visible = false; xrCam(L3(V(-0.25, 0.1, 1.9), V(-0.3, 0.12, 1.55), smooth(t / 1.15)).add(hand(t, 3)), V(-0.32, 0.08, 0), 34, 0.05 - 0.05 * t);
      return { exposure: 1.05, bloom: 0.7, flash: t > 0.36 && t < 0.46 ? [255, 255, 255, 0.55] : null, gfx: t > 0.38 ? gfxBox(chip('CRACK!', '#ff5a2a', '#fff', 92 * (1 + 0.25 * Math.exp(-(t - 0.38) * 10))), 22) : '' }; }
    place(MOM, t, V(-0.2, 0, -0.6), 0.55, clipOr('kimodo/kn_wag', 'kimodo/explain'), 0.3, 0.9); MOM.setFace({ brow: -0.35, worry: 0.1, blink: blinkAt(t), look: [0.1, -0.15] });
    place(KID, t, V(0.35, 0, 0.35), Math.PI + 0.55, '56_07', 0.5, 0.5); KID.setFace({ blink: blinkAt(t + 1) });
    const hp = MOM.headPos(); faceKey.position.copy(hp).add(V(0.6, 0.3, 0.8)); faceKey.target.position.copy(hp); faceKey.intensity = 1.4;
    if (t > 2.65) { place(KID, t, V(0.35, 0, 0.35), Math.PI + 0.55, clipOr('kimodo/kn_crack'), 0.2 + (t - 2.65) * 0.0, 1.0); KID.setFace({ smile: 0.25, brow: 0.15, blink: blinkAt(t + 1), look: [0.2, 0] });
      const d = 0.9 - 0.15 * smooth(range(t, 2.65, T.dur - 2.65)); faceCam(KID, t, d, 0.3, 34, -0.18, 0.02); return { exposure: 1.0 }; }
    const k = smooth(range(t, 1.15, 2.65 - 1.15)); shotCam(L3(V(0.9, 1.5, 0.15), V(0.75, 1.48, 0.0), k).add(hand(t)), hp.clone().add(V(0, -0.25, 0)), 36, 0.02);
    return { exposure: 1.0 }; },
  // 1 so he cracked only ONE hand: Dr Unger (old) by the lightbox cracks his knuckles
  (t, T) => { base(t); place(DOC, t, DOCSPOT, Math.PI / 2 - 0.35, clipOr('kimodo/kn_crack', 'kimodo/explain'), 0.4, 0.9); DOC.setFace({ smile: 0.2, blink: blinkAt(t), look: [0, -0.2] });
    const hp = DOC.headPos(); faceKey.position.copy(hp).add(V(0.8, 0.2, 0.3)); faceKey.target.position.copy(hp); faceKey.intensity = 1.2;
    shotCam(L3(V(0.75, 1.5, 0.5), V(0.55, 1.48, 0.32), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(-0.05, -0.2, 0)), 26, 0.0); return { exposure: 1.0 }; },
  // 2 the LEFT one, at least twice a day: X-ray, left knuckles flash twice
  (t, T) => { base(t, 'xr'); const c1 = t % 1.0; xrWorld(t, { curlL: 0.15 + 0.55 * smooth(c1 / 0.35) * (1 - smooth((c1 - 0.6) / 0.3)), pushL: 0.3 * smooth(range(c1, 0.25, 0.12)), hotL: c1 > 0.32 ? 1 - range(c1, 0.32, 0.6) : 0, burst: range(c1, 0.32, 0.45), coldR: 0.0 });
    xrCam(L3(V(-0.2, 0.0, 2.1), V(-0.3, 0.0, 1.85), smooth(t / T.dur)).add(hand(t, 2)), V(-0.32, -0.02, 0), 36, 0);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('LEFT HAND') + '<br><br>' + chip('2× A DAY', '#fff', '#1d4fa0', 56), 12) }; },
  // 3 the RIGHT hand? never. sixty years: right hand cold blue, the year counter runs
  (t, T) => { base(t, 'xr'); xrWorld(t, { curlL: 0.1, curlR: 0.1, coldR: 0.9, hotL: 0.5 + 0.5 * Math.sin(t * 6) });
    xrCam(L3(V(0.25, 0.0, 2.1), V(0.32, 0.0, 1.85), smooth(t / T.dur)).add(hand(t, 2)), V(0.32, -0.02, 0), 36, -0.03);
    const yr = Math.round(lerp(1945, 2005, smooth(range(t, 0.5, T.dur - 0.7))));
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('RIGHT: NEVER', '#ff4d4d', '#fff') + '<br><br>' + chip(String(yr), '#fff', '#111', 80), 10) }; },
  // 4 over 36,000 cracks: counter + both hands, a ripple of joint flashes on the left
  (t, T) => { base(t, 'xr'); const n = Math.round(36500 * smooth(range(t, 0.1, T.dur - 0.5)) ** 0.7); const fl = (t * 7) % 1;
    xrWorld(t, { curlL: 0.1 + 0.4 * (fl < 0.4 ? smooth(fl / 0.4) : 1 - smooth((fl - 0.4) / 0.6)), hotL: fl < 0.5 ? 1 - fl * 2 : 0, coldR: 0.6 });
    xrCam(L3(V(0, -0.1, 3.1), V(0, -0.1, 2.8), smooth(t / T.dur)).add(hand(t, 3)), V(0, -0.12, 0), 40, 0.0);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip(n.toLocaleString('en-US') + '+', '#ffd23f', '#111', 110) + `<div style="font:900 48px Montserrat,Cap,sans-serif;color:#fff;text-shadow:0 4px 12px #000;margin-top:16px">CRACKS</div>`, 12) }; },
  // 5 then he compared both hands: he studies them in front of the lightbox
  (t, T) => { base(t); place(DOC, t, DOCSPOT.clone().add(V(0.25, 0, 0.15)), Math.PI / 2 + 0.2, clipOr('kimodo/explain'), 0.3, 0.9); DOC.setFace({ brow: 0.25, blink: blinkAt(t), look: [0, -0.1] });
    const hp = DOC.headPos(); faceKey.position.copy(hp).add(V(0.7, 0.25, 0.3)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3;
    shotCam(L3(V(0.55, 1.55, -0.05), V(0.35, 1.52, -0.15), smooth(t / T.dur)).add(hand(t)), V(-1.4, 1.42, -0.35), 36, 0.0); return { exposure: 1.0 }; },
  // 6 no arthritis, in either hand: lightbox close-up, two green checks stamp in
  (t, T) => { base(t); lightbox.set(1, range(t, 0.25, 1.0));
    shotCam(L3(V(0.45, 1.5, -0.35), V(0.15, 1.52, -0.35), smooth(t / T.dur)).add(hand(t)), V(-2.0, 1.45, -0.35), 50, 0.0);
    return { exposure: 1.0, bloom: 0.5, gfx: t > 0.9 ? gfxBox(chip('NO ARTHRITIS', '#1eaa50', '#fff', 70 * (1 + 0.2 * Math.exp(-(t - 0.9) * 9))), 12) : '' }; },
  // 7 Dr Donald Unger won an Ig Nobel Prize for it: the stage, spotlight, trophy
  (t, T) => { base(t, 'stage'); place(DOC, t, SO.clone().add(V(0.15, 0, -0.05)), 0.0, clipOr('kimodo/kn_proud', 'kimodo/explain'), 0.3, 0.9); DOC.setFace({ smile: 0.55, blink: blinkAt(t), look: [0, 0] });
    const hp = DOC.headPos(); faceKey.position.copy(hp).add(V(0.4, 0.4, 1.0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.6;
    const k = smooth(t / T.dur); shotCam(L3(SO.clone().add(V(0.0, 1.6, 3.3)), SO.clone().add(V(0.05, 1.62, 2.6)), k).add(hand(t)), SO.clone().add(V(0.05, 1.85, -0.5)), 40, 0.0);
    return { exposure: 1.0, bloom: 0.6 }; },
  // 8 so what IS the crack? filmed inside an MRI: push into the scanner, the cine-MRI on the monitor
  (t, T) => { base(t, 'mri'); const h = T.dur * 0.5;
    place(MOM, t, MO.clone().add(V(1.05, 0, 0.75)), -0.3, clipOr('kimodo/explain'), 0.5, 0.8); MOM.setFace({ brow: 0.2, blink: blinkAt(t), look: [0.2, 0] });
    if (t < h) { const k = smooth(t / h); shotCam(L3(MO.clone().add(V(1.3, 1.55, 2.9)), MO.clone().add(V(0.9, 1.45, 2.2)), k).add(hand(t)), MO.clone().add(V(0, 1.05, -1.2)), 42, 0.03); monitor.set(0, '0.00 s'); return { exposure: 1.0 }; }
    const k = range(t, h, T.dur - h); monitor.set(k * 0.5, (k * 0.15).toFixed(2) + ' s');
    MOM.root.visible = false; shotCam(L3(MO.clone().add(V(0.67, 1.45, 0.96)), MO.clone().add(V(0.73, 1.45, 0.875)), smooth(k)).add(hand(t)), MO.clone().add(V(1.55, 1.45, -0.2)), 42, 0.0); return { exposure: 1.0 }; },
  // 9 as the joint is pulled apart, a gas bubble forms in the fluid: the giant joint macro
  (t, T) => { base(t, 'joint'); const k = range(t, 0.2, T.dur * 0.55), b = range(t, T.dur * 0.55, 0.35);
    joint(0.1 + 0.18 * smooth(k) + 0.06 * back(b), 0.26 * back(b), b > 0 ? range(t, T.dur * 0.55, 0.6) : -1);
    pullArrow.visible = t < 1.56; const ang = t < 1.56 ? 0.55 - 0.3 * smooth(t / T.dur) : -0.35 - 0.25 * smooth(t / T.dur); jCam(V(Math.sin(ang) * 4.6, 0.4, Math.cos(ang) * 4.6).add(hand(t, 4)), V(0, -0.1, 0), 34, 0);
    return { exposure: 1.05, bloom: 0.5, flash: b > 0 && b < 0.15 ? [255, 255, 255, 0.35] : null,
      gfx: b > 0 ? gfxBox(chip('GAS BUBBLE', '#fff', '#1d4fa0', 66), 12) : gfxBox(chip('JOINT FLUID', '#ffd23f', '#111', 60), 12) }; },
  // 10 in under a third of a second: replay with a stopwatch (slow motion)
  (t, T) => { base(t, 'joint'); pullArrow.visible = false; const k = range(t, 0.1, T.dur - 0.4); joint(0.1 + 0.24 * smooth(k), 0.26 * back(range(k, 0.6, 0.4)), k > 0.6 ? (k - 0.6) / 0.4 : -1);
    jCam(V(0.5, 0.3 + 0.1 * k, 3.4 - 0.4 * k).add(hand(t, 3)), V(0, -0.05, 0), 34, 0.04);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip((0.31 * k).toFixed(2) + ' s', '#111', '#ffd23f', 120), 12) }; },
  // 11 END: do you crack your knuckles? he cracks them, grins at us (loops to the CRACK)
  (t, T) => { base(t); place(DOC, t, DOCSPOT, Math.PI / 2 - 0.15, clipOr('kimodo/kn_crack', 'kimodo/explain'), 0.2, 0.8, { neck: [0.4, 0, 0], head: [0.35, 0, 0] }); DOC.setFace({ smile: 0.5 + 0.2 * smooth(range(t, 1, 1)), blink: blinkAt(t + 0.5), look: [0, 0] });
    const d = 1.0 - 0.25 * smooth(t / T.dur); faceCam(DOC, t, d, -0.3, 32, -0.14, -0.05);
    return { exposure: 1.0, dof: { focus: d, aperture: 0.003, maxblur: 0.008 } }; },
];
const Q = (t) => t < 1.15 ? `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 60px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">DOES CRACKING<br>CAUSE ARTHRITIS?</div>` : '';
const FN = [
  // 0 HOOK (growth rules): frame 1 = the CRACK on a glowing X-ray hand + yellow question; then the doctor cracking his left hand
  (t, T) => { if (t < 1.15) { const r = FN0[0](t, { dur: 4 }); r.gfx = Q(t) + (r.gfx || '').replace('top:22%', 'top:30%'); return r; }
    const r = FN0[1](t - 1.15, { dur: T.dur - 1.15 }); r.gfx = Q(t); return r; },
  FN0[3], FN0[4], FN0[5], FN0[6], FN0[7], FN0[9], FN0[10], FN0[11],
];
const CUTS = { 0: [1.15, 2.6], 2: [1.3], 4: [1.3], 6: [1.56], 5: [1.25] };
const PUNCH = { 0: [[2.6, 0.66]], 2: [[1.3, 0.8]], 4: [[1.3, 0.72]], 5: [[1.25, 0.82]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { DOC, MOM, KID, CAM, scene, THREE, HAVE };
// clipscan: the eyeballs sit in their sockets behind the lids (intended overlap with the head skin), not a prop
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
