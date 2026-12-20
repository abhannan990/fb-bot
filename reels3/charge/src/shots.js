// "Should You Charge Your Phone Overnight?" (What If). Same teen bedroom as the night reel but a NEW look:
// thermal-camera night (ironbow palette, HUD), warm sunrise morning, phone battery UIs. One real MakeHuman teen, real mocap only.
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
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [];

const gl = new GLTFLoader();
const PH = {};
for (const n of ['WoodenChair_01', 'WoodenTable_01', 'wooden_bookshelf_worn', 'desk_lamp_arm_01', 'binder_notebook', 'ceramic_vase_03'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
await loadCast([QS.get('boy') || 'real_teen'], ['13_04', '56_07', 'kimodo/sitphone']);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = (n, rep, o = {}) => new THREE.MeshStandardMaterial({ map: tex(`./assets/ph/tex/${n}/Diffuse.jpg`, rep, true), normalMap: tex(`./assets/ph/tex/${n}/nor_gl.jpg`, rep),
  roughnessMap: tex(`./assets/ph/tex/${n}/Rough.jpg`, rep), ...o });
const prop = (n, pos, ry = 0, s = 1) => { const o = PH[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';

// ======================= the world =======================
const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0x05070d);
const ROOM = { x0: -1.9, x1: 1.9, z0: -1.8, z1: 1.9, h: 2.6 };
{ // floor, walls, ceiling
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 3.7), pbr('laminate_floor_02', 2.5, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0.05); fl.receiveShadow = true; scene.add(fl);
  const wallM = scene.userData.wallM = new THREE.MeshStandardMaterial({ color: 0x6a7488, roughness: 0.92 });
  const wall = (w, pos, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, ROOM.h), wallM); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); return m; };
  // back wall with a window hole (built from 4 pieces)
  const bw = (w, h, x, y) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); m.position.set(x, y, ROOM.z0); m.receiveShadow = true; m.castShadow = true; scene.add(m); };
  bw(2.25, ROOM.h, -0.775, ROOM.h / 2); bw(0.45, ROOM.h, 1.675, ROOM.h / 2); bw(1.2, 0.9, 0.85, 0.45); bw(1.2, 0.4, 0.85, 2.4);
  wall(3.7, [ROOM.x0, ROOM.h / 2, 0.05], Math.PI / 2); wall(3.7, [ROOM.x1, ROOM.h / 2, 0.05], -Math.PI / 2); wall(3.8, [0, ROOM.h / 2, ROOM.z1], Math.PI);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 3.7), new THREE.MeshStandardMaterial({ color: 0x3a4050, roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, ROOM.h, 0.05); scene.add(ce);
  // skirting
  const sk = new THREE.MeshStandardMaterial({ color: 0xd8d8d0, roughness: 0.5 });
  for (const [w, x, z, ry] of [[3.8, 0, ROOM.z0 + 0.006, 0], [3.7, ROOM.x0 + 0.006, 0.05, Math.PI / 2], [3.7, ROOM.x1 - 0.006, 0.05, -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, 0.012), sk); m.position.set(x, 0.04, z); m.rotation.y = ry; scene.add(m); }
  // window: frame, glass, night city outside
  const [c, x] = canvas(1024, 768); const g = x.createLinearGradient(0, 0, 0, 768); g.addColorStop(0, '#0a1226'); g.addColorStop(0.6, '#1b2747'); g.addColorStop(1, '#2a2f4a'); x.fillStyle = g; x.fillRect(0, 0, 1024, 768);
  let s = 3; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let b = 0; b < 14; b++) { const bx = rnd() * 1024, bwid = 60 + rnd() * 120, bh = 200 + rnd() * 380; x.fillStyle = '#070a14'; x.fillRect(bx, 768 - bh, bwid, bh);
    for (let k = 0; k < 40; k++) if (rnd() < 0.35) { x.fillStyle = rnd() < 0.7 ? '#f7c56a' : '#9fd2ff'; x.globalAlpha = 0.5 + rnd() * 0.5; x.fillRect(bx + 6 + (k % 5) * (bwid - 12) / 5, 768 - bh + 10 + Math.floor(k / 5) * 28, 8, 12); x.globalAlpha = 1; } }
  x.fillStyle = '#e8eefc'; x.beginPath(); x.arc(780, 120, 34, 0, 7); x.fill();
  const ct = scene.userData.ctNight = new THREE.CanvasTexture(c); ct.colorSpace = THREE.SRGBColorSpace;
  const city = scene.userData.city = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshBasicMaterial({ map: ct })); city.position.set(0.85, 1.4, ROOM.z0 - 1.6); scene.add(city);
  const fm = new THREE.MeshStandardMaterial({ color: 0xe6e6e0, roughness: 0.4 });
  for (const [w, h, px, py] of [[1.24, 0.05, 0.85, 0.9], [1.24, 0.05, 0.85, 2.2], [0.05, 1.35, 0.25, 1.55], [0.05, 1.35, 1.45, 1.55], [0.03, 1.3, 0.85, 1.55]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.07), fm); m.position.set(px, py, ROOM.z0); scene.add(m); }
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.3), new THREE.MeshPhysicalMaterial({ color: 0x223355, transparent: true, opacity: 0.12, roughness: 0.05 })); glass.position.set(0.85, 1.55, ROOM.z0 - 0.01); scene.add(glass);
  // curtains (wavy, half closed)
  const cm = new THREE.MeshStandardMaterial({ color: 0x2f3550, roughness: 0.95, side: THREE.DoubleSide });
  for (const cx of [0.12, 1.58]) { const geo = new THREE.PlaneGeometry(0.42, 2.3, 40, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 48) * 0.025); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, cm); m.position.set(cx, 1.25, ROOM.z0 + 0.09); m.castShadow = true; scene.add(m); }
  // poster frames
  const [pc, px] = canvas(256, 360); px.fillStyle = '#121620'; px.fillRect(0, 0, 256, 360); px.fillStyle = '#c33'; px.font = `900 54px ${FONT}`; px.fillText('NEON', 40, 150); px.fillStyle = '#ddd'; px.font = `700 22px ${FONT}`; px.fillText('WORLD TOUR', 50, 200);
  const pt = new THREE.CanvasTexture(pc); pt.colorSpace = THREE.SRGBColorSpace;
  const pos = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.7), new THREE.MeshStandardMaterial({ map: pt, roughness: 0.6 })); pos.position.set(ROOM.x0 + 0.01, 1.6, -0.2); pos.rotation.y = Math.PI / 2; scene.add(pos);
}
// bed (headboard on the back wall, left side)
const BED = { x: -0.95, w: 1.05, z0: -1.75, z1: 0.3, top: 0.52 };
const duvet = (() => {
  const wood = pbr('oak_veneer_01', 1, { roughness: 0.5, color: 0x8a6a50 });
  const fr = new THREE.Mesh(new RoundedBoxGeometry(BED.w + 0.08, 0.28, BED.z1 - BED.z0 + 0.06, 3, 0.02), wood); fr.position.set(BED.x, 0.2, (BED.z0 + BED.z1) / 2); fr.castShadow = fr.receiveShadow = true; scene.add(fr);
  const hb = new THREE.Mesh(new RoundedBoxGeometry(BED.w + 0.1, 0.95, 0.06, 3, 0.02), wood); hb.position.set(BED.x, 0.5, BED.z0 - 0.01); hb.castShadow = true; scene.add(hb);
  const mat = new THREE.Mesh(new RoundedBoxGeometry(BED.w, 0.16, BED.z1 - BED.z0, 4, 0.06), new THREE.MeshStandardMaterial({ color: 0xe9e7e2, roughness: 0.9 })); mat.position.set(BED.x, 0.42, (BED.z0 + BED.z1) / 2); mat.receiveShadow = mat.castShadow = true; scene.add(mat);
  const pil = scene.userData.pil = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.12, 0.36, 5, 0.06), new THREE.MeshStandardMaterial({ color: 0xdfe3ea, roughness: 0.95 })); pil.position.set(BED.x, 0.55, BED.z0 + 0.25); pil.rotation.x = -0.12; pil.castShadow = pil.receiveShadow = true; scene.add(pil);
  // duvet: draped grid, folded at the top, soft noise wrinkles; height map follows the sleeper when he is in bed
  const geo = new THREE.PlaneGeometry(BED.w + 0.24, 1.8, 60, 90); geo.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x41557a, roughness: 0.95, side: THREE.DoubleSide })); m.position.set(BED.x, 0, BED.z1 - 0.88); m.castShadow = m.receiveShadow = true; scene.add(m);
  const base = geo.attributes.position.array.slice();
  m.userData.shape = (body) => { const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2], ax = Math.abs(x), hw = BED.w / 2;
      let y = BED.top + 0.03 + Math.sin(x * 13 + z * 7) * 0.006 + Math.sin(z * 21 - x * 5) * 0.005;
      if (ax > hw) y -= (ax - hw) * 2.4;                             // hangs over the sides
      if (body) { const bz = z + (BED.z1 - 0.88); const along = THREE.MathUtils.smoothstep(bz, BED.z0 + 0.36, BED.z0 + 0.46) * (1 - THREE.MathUtils.smoothstep(bz, BED.z1 - 0.25, BED.z1));
        const cx = x - 0.03; y += (Math.exp(-(cx * cx) / 0.1) * 0.28 + 0.08 + 0.05 * Math.sin(bz * 7 + x * 4) * Math.exp(-(cx * cx) / 0.09)) * along; }                 // a body under it
      p.setY(i, y); }
    p.needsUpdate = true; geo.computeVertexNormals(); };
  m.userData.shape(false);
  return m;
})();
// nightstand + lamp + phone spot
const NS = V(-1.7, 0, -1.5);
{ const wood = pbr('oak_veneer_01', 1, { roughness: 0.55, color: 0x6f5440 });
  const b = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.5, 0.38, 3, 0.015), wood); b.position.set(NS.x, 0.25, NS.z); b.castShadow = b.receiveShadow = true; scene.add(b);
  const dr = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.005, 0.01), new THREE.MeshStandardMaterial({ color: 0x222 })); dr.position.set(NS.x, 0.33, NS.z + 0.192); scene.add(dr);
}
const lamp = (() => { const g = new THREE.Group(); g.position.set(NS.x - 0.06, 0.5, NS.z - 0.05);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.07, 0.22, 24), new THREE.MeshStandardMaterial({ color: 0xcfc6b8, roughness: 0.3 })); base.position.y = 0.11; g.add(base);
  const shadeM = new THREE.MeshStandardMaterial({ color: 0xf3e2c4, emissive: 0xffb56b, emissiveIntensity: 1.2, side: THREE.DoubleSide, roughness: 0.9 });
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.13, 0.16, 32, 1, true), shadeM); shade.position.y = 0.3; g.add(shade);
  const L = new THREE.PointLight(0xffb070, 1.6, 4, 2); L.position.y = 0.28; L.castShadow = true; L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.002; g.add(L);
  scene.add(g); return { g, L, shadeM, show(v) { base.visible = v; shade.visible = v; }, set(k) { L.intensity = 1.6 * k; shadeM.emissiveIntensity = 1.2 * k; } }; })();
// corner chair (the "photographer"), desk + laptop on the right wall, bookshelf
const CHAIR0 = { pos: V(1.45, 0, 1.35), ry: -2.3 }, CHAIR_BED = { pos: V(-0.18, 0, -0.55), ry: -1.35 };
const chair = prop('WoodenChair_01', [CHAIR0.pos.x, 0, CHAIR0.pos.z], CHAIR0.ry, 1); scene.add(chair);
const desk = prop('WoodenTable_01', [1.45, 0, -0.85], Math.PI / 2, 1); desk.scale.y = 1.36; scene.add(desk);
const deskChair = prop('WoodenChair_01', [0.95, 0, -0.95], Math.PI / 2, 1); deskChair.visible = false; scene.add(deskChair);
const deskTop = new THREE.Box3().setFromObject(desk).max.y;
scene.add(prop('wooden_bookshelf_worn', [-1.6, 0, 1.0], Math.PI / 2, 1));
scene.add(prop('binder_notebook', [1.55, deskTop, -0.5], 0.4, 1));
// laptop on the desk, screen facing the room (toward -x)
const laptop = (() => { const g = new THREE.Group(); g.position.set(1.5, deskTop, -0.95); g.rotation.y = -Math.PI / 2;
  const al = new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.35 });
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.015, 0.24, 2, 0.006), al); base.position.y = 0.008; g.add(base);
  const lid = new THREE.Group(); lid.position.set(0, 0.015, -0.12); lid.rotation.x = -0.28; g.add(lid);
  const back = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.23, 0.008, 2, 0.004), al); back.position.y = 0.115; lid.add(back);
  const [c, x] = canvas(1280, 820); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.205), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.set(0, 0.115, 0.0045); lid.add(scr);
  const glow = new THREE.RectAreaLight ? null : null;
  const L = new THREE.PointLight(0x9fc8ff, 0, 2.2, 2); L.position.set(0, 0.15, 0.25); lid.add(L);
  const cam = new THREE.Mesh(new THREE.SphereGeometry(0.003, 8, 8), new THREE.MeshBasicMaterial({ color: 0x111111 })); cam.position.set(0, 0.222, 0.005); lid.add(cam);
  scene.add(g); return { g, c, x, t, scr, L, lid }; })();
// moonlight + city spill through the window, tiny fill
const moon = new THREE.DirectionalLight(0x8aa8ff, 1.1); moon.position.set(0.85 + 0.8, 3.2, ROOM.z0 - 3); moon.target.position.set(-0.6, 0, 0.3); moon.castShadow = true;
moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); moon.shadow.bias = -0.0005; moon.shadow.normalBias = 0.02;
scene.add(moon, moon.target);
const hemi = new THREE.HemisphereLight(0x6a5aa8, 0x1a1520, 0.35); scene.add(hemi);
// teal city rim from the window side (the reference's purple/teal night)
const rim = new THREE.DirectionalLight(0x3fd0c8, 1.2); rim.position.set(1.8, 1.6, -2.5); rim.target.position.set(-0.8, 0.8, 0.5); scene.add(rim, rim.target);
const faceKey = new THREE.SpotLight(0xa9c4ff, 0, 6, 0.5, 0.6, 1.5); scene.add(faceKey, faceKey.target);
const flash = new THREE.PointLight(0xf4f8ff, 0, 7, 1.5); scene.add(flash);
// dust in the moonbeam
const dust = (() => { const N = 500, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3); let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < N; i++) { p[i * 3] = -1.6 + r() * 3.2; p[i * 3 + 1] = 0.2 + r() * 2.2; p[i * 3 + 2] = -1.6 + r() * 3.2; } g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.012, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.55, depthWrite: false, color: 0xbcd0ff })); scene.add(m); return m; })();

// ======================= people =======================
const BOY = makeReal({ who: QS.get('boy') || 'real_teen', idle: [0.3, 0.35] }); scene.add(BOY.root);
if (!QS.has('jacket')) BOY.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x5d6b7c); o.material.roughness = 0.95; o.material.needsUpdate = true; } });
let tNow = 0;
function face(p, f) { p.setFace(f); }
// boy states: lying in bed / seated on bed edge / seated at desk / out of the room
// natural sleep: curled on his side facing the room, knees bent, hands tucked in front of his chest, duvet up to the neck
const _q = new THREE.Quaternion(), _p = new THREE.Quaternion();
function rotW(bone, ax, ang) { if (!bone) return; bone.parent.getWorldQuaternion(_p); const la = V(...ax).applyQuaternion(_p.invert()); bone.quaternion.premultiply(_q.setFromAxisAngle(la.normalize(), ang)); bone.updateMatrixWorld(true); }
const HEAD_ON_PILLOW = V(BED.x - 0.02, 0.69, BED.z0 + 0.33);
function boyLying(t) { const B = BOY.B; BOY.root.visible = true; BOY.tick(t * 0.6);
  BOY.root.position.set(0, 0, 0); BOY.root.quaternion.identity(); BOY.setPose({ from: 0.3, speed: 0.05 }); BOY.root.updateMatrixWorld(true);
  const br = 0.012 * Math.sin(t * 1.6);                                     // slow breathing
  rotW(B.Spine, [1, 0, 0], 0.28 + br); rotW(B.Spine1, [1, 0, 0], 0.12); rotW(B.Neck1, [1, 0, 0], 0.15); rotW(B.Head, [1, 0, 0], 0.1);
  for (const [sd, k] of [['Left', 1], ['Right', -1]]) {
    rotW(B[sd + 'UpLeg'], [1, 0, 0], sd === 'Left' ? -1.25 : -0.95); rotW(B[sd + 'Leg'], [1, 0, 0], sd === 'Left' ? 1.5 : 1.25);
    rotW(B[sd + 'Arm'], [1, 0, 0], -0.9); rotW(B[sd + 'Arm'], [0, 0, 1], 0.35 * k); rotW(B[sd + 'ForeArm'], [1, 0, 0], -1.9); B[sd + 'Arm'].scale.setScalar(0.04); }
  BOY.root.quaternion.setFromAxisAngle(V(0, 0, 1), -Math.PI / 2).multiply(_q.setFromAxisAngle(V(1, 0, 0), -Math.PI / 2)); BOY.root.updateMatrixWorld(true);
  const hp = B.Head.getWorldPosition(V()); BOY.root.position.copy(HEAD_ON_PILLOW).sub(hp); BOY.root.updateMatrixWorld(true);
  BOY.setFace({ blink: 1 }); duvet.userData.shape(true); }
function armsBack() { for (const sd of ['Left', 'Right']) BOY.B[sd + 'Arm'].scale.setScalar(1); }
function boySeated(t, at, ry, opt = {}) { armsBack(); BOY.root.visible = true; BOY.tick(t);
  BOY.root.position.copy(at); BOY.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0));
  BOY.setPose({ clip: opt.clip || '13_04', from: opt.from ?? 3.8, speed: opt.speed ?? 0.45, seat: { ref: opt.ref ?? 4.0, y: opt.seatY ?? 0.5 }, neck: opt.neck, head: opt.head, spine: opt.spine }); duvet.userData.shape(false); }
function boyGone() { BOY.root.visible = false; duvet.userData.shape(false); }
function chairAt(k) { chair.position.lerpVectors(CHAIR0.pos, CHAIR_BED.pos, k); chair.rotation.y = lerp(CHAIR0.ry, CHAIR_BED.ry, k); }

// ======================= phone =======================
const phone = (() => { const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.074, 0.156, 0.008, 4, 0.006), new THREE.MeshStandardMaterial({ color: 0x15161a, metalness: 0.6, roughness: 0.3 })); body.castShadow = true; g.add(body);
  const [c, x] = canvas(720, 1520); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const sm = new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.069, 0.1505), sm); scr.position.z = 0.0042; g.add(scr);
  const camBump = new THREE.Mesh(new RoundedBoxGeometry(0.026, 0.026, 0.003, 2, 0.004), new THREE.MeshStandardMaterial({ color: 0x0c0c0e, metalness: 0.7, roughness: 0.25 })); camBump.position.set(-0.019, 0.056, -0.0052); g.add(camBump);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.0045, 24), new THREE.MeshPhysicalMaterial({ color: 0x050508, metalness: 0.2, roughness: 0.05, clearcoat: 1 })); lens.position.set(-0.023, 0.06, -0.0069); lens.rotation.y = Math.PI; g.add(lens);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(0.0025, 16), new THREE.MeshBasicMaterial({ color: 0xfff6dd })); fl.position.set(-0.013, 0.051, -0.0069); fl.rotation.y = Math.PI; g.add(fl);
  const tape = new THREE.Mesh(new THREE.PlaneGeometry(0.034, 0.02), new THREE.MeshStandardMaterial({ color: 0xd9c9a0, roughness: 0.8, transparent: true, opacity: 0.93 })); tape.position.set(-0.019, 0.056, -0.0072); tape.rotation.set(0, Math.PI, 0.12); tape.visible = false; g.add(tape);
  const glow = new THREE.PointLight(0xbcd4ff, 0, 1.2, 2); glow.position.z = 0.05; g.add(glow);
  scene.add(g); return { g, c, x, t, scr, glow, tape, fl, on(k) { sm.color.setScalar(k); glow.intensity = 0.12 * k; } }; })();

function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
function statusBar(x, time, dark = true) { x.fillStyle = dark ? '#fff' : '#111'; x.font = `600 30px ${FONT}`; x.textAlign = 'left'; x.fillText(time, 54, 62); x.textAlign = 'right'; x.fillText('▂▄▆ ' + (BATT.v|0) + '%', 670, 62); x.textAlign = 'left'; }
function wrap(x, s, w) { const out = []; let cur = ''; for (const wd of s.split(' ')) { const t = cur ? cur + ' ' + wd : wd; if (x.measureText(t).width > w && cur) { out.push(cur); cur = wd; } else cur = t; } out.push(cur); return out; }
const BATT = { v: 82 };

// ======================= morning: sunrise sky in the window + warm sun beam through it =======================
const ctDay = (() => { const [c, x] = canvas(1024, 768); const g = x.createLinearGradient(0, 0, 0, 768); g.addColorStop(0, '#7fb2e6'); g.addColorStop(0.55, '#f6c79a'); g.addColorStop(1, '#ffdcae'); x.fillStyle = g; x.fillRect(0, 0, 1024, 768);
  const sg = x.createRadialGradient(300, 520, 10, 300, 520, 260); sg.addColorStop(0, 'rgba(255,250,225,1)'); sg.addColorStop(0.2, 'rgba(255,226,170,0.8)'); sg.addColorStop(1, 'rgba(255,200,140,0)'); x.fillStyle = sg; x.fillRect(0, 0, 1024, 768);
  let s = 3; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let b = 0; b < 14; b++) { const bx = rnd() * 1024, bwid = 60 + rnd() * 120, bh = 200 + rnd() * 380; x.fillStyle = '#6d6f86'; x.globalAlpha = 0.85; x.fillRect(bx, 768 - bh, bwid, bh); x.globalAlpha = 1; }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const sun = new THREE.DirectionalLight(0xffc98a, 0); sun.position.set(5.55, 3.65, -2.8); sun.target.position.set(-1.5, 0.5, -1.3); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 16 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const sunSpot = new THREE.SpotLight(0xffc483, 0, 7, 0.75, 0.55, 1.2); sunSpot.position.set(0.85, 2.0, ROOM.z0 + 0.15); sunSpot.target.position.set(-1.3, 0.4, -1.0); scene.add(sunSpot, sunSpot.target);
// visible light shaft (additive slab from the window to the bed)
const shaft = (() => { const geo = new THREE.CylinderGeometry(0.42, 0.62, 2.6, 4, 1, true); geo.rotateY(Math.PI / 4);
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xffcf96, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  const a = V(0.85, 1.55, ROOM.z0), b = V(-0.95, 0.45, -0.75); m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), a.clone().sub(b).normalize()); m.scale.set(1, a.distanceTo(b) / 2.6, 0.35); scene.add(m); return m; })();
function morning(k) {   // 0 = night, 1 = full morning
  scene.userData.wallM.color.set(0x6a7488).lerp(new THREE.Color(0xcdb9a0), k);
  scene.userData.city.material.map = k > 0.5 ? ctDay : scene.userData.ctNight; scene.userData.city.material.color.setScalar(k > 0.5 ? lerp(0.6, 1.4, (k - 0.5) * 2) : lerp(1, 0.5, k * 2));
  sun.intensity = 5.5 * smooth(range(k, 0.45, 0.55)); shaft.visible = false; sunSpot.intensity = 9 * smooth(range(k, 0.5, 0.5));
  moon.intensity *= 1 - k; rim.intensity *= 1 - k; hemi.color.set(0x6a5aa8).lerp(new THREE.Color(0xd9c7b0), k); hemi.intensity = lerp(hemi.intensity, 2.6, k);
  dust.material.color.set(k > 0.5 ? 0xffe2b8 : 0xbcd0ff); dust.material.opacity = 0.55 + 0.25 * k; }

// ======================= charging cable (rebuilt per shot) =======================
const SOCKET = V(-1.88, 0.3, -1.15);
const cable = (() => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.45 })); m.castShadow = true; scene.add(m);
  const plug = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.045, 0.025, 2, 0.006), new THREE.MeshStandardMaterial({ color: 0xf5f5f5, roughness: 0.4 })); plug.position.copy(SOCKET).add(V(0.012, 0, 0)); scene.add(plug);
  const plate = new THREE.Mesh(new RoundedBoxGeometry(0.008, 0.09, 0.07, 2, 0.004), new THREE.MeshStandardMaterial({ color: 0xe8e4dc, roughness: 0.5 })); plate.position.copy(SOCKET); scene.add(plate);
  return { m, to(pts) { const c = new THREE.CatmullRomCurve3([SOCKET.clone().add(V(0.03, 0, 0)), ...pts]); m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(c, 80, 0.0022, 6, false); } }; })();
const PHONE_PILLOW = V(BED.x - 0.17, 0.513, BED.z0 + 0.27);
function phoneUnderPillow() { phone.g.position.copy(PHONE_PILLOW); phone.g.rotation.set(-Math.PI / 2, 0, 0.5); scene.userData.pil.position.y = 0.575;
  cable.to([V(-1.75, 0.08, -1.2), V(-1.5, 0.05, -1.05), V(-1.44, 0.4, -1.2), V(-1.36, 0.53, -1.3), PHONE_PILLOW.clone().add(V(-0.06, 0, 0.06))]); }
function phoneOnStand(face = true) { phone.g.position.set(NS.x + 0.1, 0.505, NS.z + 0.05); phone.g.rotation.set(face ? -Math.PI / 2 : Math.PI / 2, 0, 0.3); scene.userData.pil.position.y = 0.55;
  cable.to([V(-1.84, 0.1, -1.25), V(-1.84, 0.4, -1.5), V(-1.8, 0.505, -1.52), V(NS.x + 0.07, 0.505, NS.z + 0.13)]); }

// ======================= THERMAL mode: every mesh gets a temperature shader; main.js maps grey -> ironbow palette =======================
const HEAT = { hot: { value: V() }, hotK: { value: 0 }, hotR: { value: 0.14 }, body: { value: V() }, bodyK: { value: 0 } };
const TMAT = new Map();
function tmat(base) { if (TMAT.has(base)) return TMAT.get(base);
  const m = new THREE.MeshLambertMaterial({ color: 0 });
  m.onBeforeCompile = sd => { Object.assign(sd.uniforms, { uHot: HEAT.hot, uHotK: HEAT.hotK, uHotR: HEAT.hotR, uBody: HEAT.body, uBodyK: HEAT.bodyK });
    sd.vertexShader = 'varying vec3 vWP; varying vec3 vWN;\n' + sd.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);');
    sd.fragmentShader = 'varying vec3 vWP; varying vec3 vWN; uniform vec3 uHot, uBody; uniform float uHotK, uHotR, uBodyK;\n' + sd.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
      float d = length(vWP - uHot), db = length(vWP - uBody);
      float tt = ${base.toFixed(3)} * (0.82 + 0.18 * max(dot(normalize(vWN), normalize(vec3(0.3, 0.8, 0.5))), 0.0));
      vec2 q = vWP.xz - uHot.xz; q = vec2(cos(0.5) * q.x - sin(0.5) * q.y, sin(0.5) * q.x + cos(0.5) * q.y);
      vec2 bq = max(abs(q) - vec2(0.037, 0.078), 0.0); float dbx = length(bq) + abs(vWP.y - uHot.y) * 0.25;
      tt += uHotK * exp(-dbx * dbx / 0.0006) + uHotK * 0.45 * exp(-d * d / (uHotR * uHotR * 4.0));
      tt += uBodyK * exp(-db * db / 0.09);
      gl_FragColor = vec4(vec3(clamp(tt, 0.0, 1.2)), 1.0);`); };
  TMAT.set(base, m); return m; }
const ORIG = new Map(); let thermalOn = false;
function thermal(on) { if (QS.has('notherm')) on = false; if (on === thermalOn) return; thermalOn = on;
  const boyMeshes = new Set(); BOY.root.traverse(o => { if (o.isMesh) boyMeshes.add(o); });
  scene.traverse(o => { if (!o.isMesh || o === shaft) return;
    if (on) { ORIG.set(o, o.material); let b = 0.05;
      if (boyMeshes.has(o)) b = /skin|body|eye/i.test(o.name + (o.material.name || '')) ? 0.36 : /hair|brow|lash/i.test(o.name + (o.material.name || '')) ? 0.2 : 0.22;
      else if (phone.g.getObjectById(o.id)) b = 0.25; else if (o === cable.m) b = 0.2; else if (o === duvet || o === scene.userData.pil) b = 0.07; else if (o === scene.userData.city) b = 0.02;
      o.material = tmat(b); }
    else if (ORIG.has(o)) o.material = ORIG.get(o); });
  dust.visible = !on; scene.background.setHex(on ? 0x0a0a0a : 0x05070d); }
function heatAt(k, r = 0.14) { HEAT.hot.value.copy(PHONE_PILLOW); HEAT.hotK.value = k; HEAT.hotR.value = r;
  const h = BOY.root.visible ? BOY.B.Spine1.getWorldPosition(V()) : V(0, -9, 0); HEAT.body.value.copy(h); HEAT.bodyK.value = BOY.root.visible ? 0.08 : 0; }
// thermal HUD (HTML overlay): crosshair + spot temperature + palette scale
function hud(temp, o = {}) { CAM.updateMatrixWorld(true); const pr = PHONE_PILLOW.clone().add(V(0, 0.1, 0)).project(CAM); o.cx = o.cx ?? (pr.x + 1) * 50; o.cy = o.cy ?? (1 - pr.y) * 50; const warn = o.warn && Math.floor(tNow * 4) % 2 === 0;
  return `<div style="position:absolute;inset:0;font:700 26px Montserrat,Cap,monospace;color:#fff;text-shadow:0 2px 6px #000">
    <div style="position:absolute;left:40px;top:120px;font-size:24px;opacity:.9">● REC &nbsp; THERMAL &nbsp; 03:${String(7 + Math.floor(o.min || 0)).padStart(2, '0')} AM</div>
    <div style="position:absolute;left:${o.cx}%;top:${o.cy}%;width:90px;height:90px;margin:-45px;border:3px solid rgba(255,255,255,.85);border-radius:50%"></div>
    <div style="position:absolute;left:${o.cx}%;top:${o.cy}%;width:2px;height:150px;margin:-75px -1px;background:rgba(255,255,255,.7)"></div>
    <div style="position:absolute;left:${o.cx}%;top:${o.cy}%;width:150px;height:2px;margin:-1px -75px;background:rgba(255,255,255,.7)"></div>
    <div style="position:absolute;left:calc(${o.cx}% + 62px);top:calc(${o.cy}% - 70px);font-size:44px;color:${warn ? '#ff3b30' : '#fff'}">${temp.toFixed(1)}°C</div>
    <div style="position:absolute;right:34px;top:300px;width:22px;height:520px;border-radius:6px;background:linear-gradient(#fff,#ffe25a,#f7a21b,#e8401a,#b0127a,#3a0a7a,#000010)"></div>
    <div style="position:absolute;right:66px;top:288px;font-size:22px">50°</div><div style="position:absolute;right:66px;top:806px;font-size:22px">18°</div></div>`; }

// ======================= phone UIs =======================
function uiBattery(x, pct, o = {}) {   // lock screen with a big battery
  const g = x.createLinearGradient(0, 0, 0, 1520); g.addColorStop(0, o.day ? '#3a5f8f' : '#111a2e'); g.addColorStop(1, '#05070d'); x.fillStyle = g; x.fillRect(0, 0, 720, 1520);
  BATT.v = pct; statusBar(x, ''); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `500 34px ${FONT}`; x.fillText('Tuesday, 15 December', 360, 230); x.font = `700 170px ${FONT}`; x.fillText(o.time || '11:48', 360, 410);
  // battery body
  const bx = 160, by = 600, bw = 400, bh = 190; rr(x, bx, by, bw, bh, 34); x.lineWidth = 10; x.strokeStyle = 'rgba(255,255,255,.85)'; x.stroke(); rr(x, bx + bw + 8, by + 62, 22, 66, 8); x.fillStyle = 'rgba(255,255,255,.85)'; x.fill();
  rr(x, bx + 14, by + 14, (bw - 28) * pct / 100, bh - 28, 22); x.fillStyle = o.color || (pct >= 100 ? '#34c759' : '#30d158'); x.fill();
  x.fillStyle = '#fff'; x.font = `800 72px ${FONT}`; x.fillText(`${pct | 0}%`, 360, 720);
  if (o.bolt) { x.font = `700 60px ${FONT}`; x.fillText('⚡', 360, 560); }
  if (o.line1) { x.font = `700 44px ${FONT}`; x.fillStyle = o.l1c || '#fff'; x.fillText(o.line1, 360, 900); }
  if (o.line2) { x.font = `500 34px ${FONT}`; x.fillStyle = 'rgba(255,255,255,.75)'; for (const [i, s] of wrapL(x, o.line2, 600).entries()) x.fillText(s, 360, 960 + i * 46); }
  if (o.flow != null) { // current flowing into the battery from the bottom, stops when full
    for (let i = 0; i < 9; i++) { const p = ((o.flowT * 0.9 + i / 9) % 1); const y = 1400 - p * 560; const a = o.flow * Math.sin(p * Math.PI);
      x.globalAlpha = a; x.fillStyle = '#ffe14a'; x.beginPath(); x.arc(360, y, 12, 0, 7); x.fill(); } x.globalAlpha = 1;
    x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(357, 820, 6, 600); }
  x.textAlign = 'left'; }
function wrapL(x, s, w) { const out = []; let cur = ''; for (const wd of s.split(' ')) { const t = cur ? cur + ' ' + wd : wd; if (x.measureText(t).width > w && cur) { out.push(cur); cur = wd; } else cur = t; } if (cur) out.push(cur); return out; }
function uiHealth(x, cap, temp) {   // Settings > Battery > Battery Health
  x.fillStyle = '#000'; x.fillRect(0, 0, 720, 1520); BATT.v = 100; statusBar(x, '9:41');
  x.fillStyle = '#0a84ff'; x.font = `500 34px ${FONT}`; x.fillText('‹ Battery', 30, 150); x.fillStyle = '#fff'; x.font = `800 56px ${FONT}`; x.fillText('Battery Health', 40, 250);
  rr(x, 30, 300, 660, 300, 30); x.fillStyle = '#1c1c1e'; x.fill(); x.fillStyle = '#fff'; x.font = `600 36px ${FONT}`; x.fillText('Maximum Capacity', 70, 375);
  x.textAlign = 'right'; x.font = `800 40px ${FONT}`; x.fillStyle = cap < 90 ? '#ff9f0a' : '#fff'; x.fillText(`${cap.toFixed(0)}%`, 650, 375); x.textAlign = 'left';
  rr(x, 70, 420, 580, 36, 18); x.fillStyle = '#3a3a3c'; x.fill(); rr(x, 70, 420, 580 * cap / 100, 36, 18); x.fillStyle = cap < 90 ? '#ff9f0a' : '#34c759'; x.fill();
  x.fillStyle = 'rgba(255,255,255,.6)'; x.font = `500 28px ${FONT}`; for (const [i, s] of wrapL(x, 'Capacity relative to when new. Lower capacity means fewer hours per charge.', 580).entries()) x.fillText(s, 70, 510 + i * 38);
  // two causes, glowing
  const card = (y, icon, title, on) => { rr(x, 30, y, 660, 170, 30); x.fillStyle = on ? 'rgba(255,90,40,0.22)' : '#1c1c1e'; x.fill(); if (on) { x.lineWidth = 4; x.strokeStyle = '#ff6a2a'; x.stroke(); }
    x.fillStyle = '#fff'; x.font = `700 64px ${FONT}`; x.fillText(icon, 70, y + 108); x.font = `700 40px ${FONT}`; x.fillText(title, 170, y + 100); };
  card(680, '🔋', 'Sitting at 100%', temp > 0.2); card(880, '🌡️', 'Heat', temp > 0.55); }
function uiSafety(x, hl) {
  x.fillStyle = '#fff'; x.fillRect(0, 0, 720, 1520); BATT.v = 64; statusBar(x, '9:41', false);
  x.fillStyle = '#6e6e73'; x.font = `500 28px ${FONT}`; x.fillText('iPhone User Guide', 40, 160); x.fillStyle = '#111'; x.font = `800 52px ${FONT}`; for (const [i, s] of wrapL(x, 'Important safety information', 640).entries()) x.fillText(s, 40, 240 + i * 62);
  x.font = `700 34px ${FONT}`; x.fillText('Exposure to heat', 40, 420);
  const para = (y, s, bold, hk) => { x.font = `${bold ? 700 : 400} 31px ${FONT}`; const ls = wrapL(x, s, 640);
    if (hk) for (const [i, l] of ls.entries()) { const w = x.measureText(l).width * clamp(hk * ls.length - i); if (w > 0) { x.fillStyle = 'rgba(255,214,10,0.65)'; x.fillRect(36, y + i * 44 - 32, w + 8, 42); } }
    x.fillStyle = '#222'; for (const [i, l] of ls.entries()) x.fillText(l, 40, y + i * 44); return y + ls.length * 44 + 24; };
  let y = para(480, 'iPhone and its power adapter comply with applicable surface temperature standards and limits.');
  y = para(y, "Don't sleep on a device or power adapter, or cover them with a blanket, pillow, or your body, when it's connected to a power source.", true, hl);
  para(y, 'Keep your iPhone, the power adapter, and any wireless charger in a well-ventilated area when in use or charging.'); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 60);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  thermal(!!o.therm); lamp.show(true); BOY.root.visible = false; deskChair.visible = false;
  tNow = t; lamp.set(o.lamp ?? 0.9); flash.intensity = 0; faceKey.intensity = 0; laptop.L.intensity = 0; phone.on(0); phone.tape.visible = false; chairAt(0);
  phone.g.visible = true; dust.rotation.y = t * 0.01; moon.intensity = (o.moon ?? 1.1) * 1.6; hemi.intensity = (o.hemi ?? 0.35) * 2.2; rim.intensity = o.rim ?? 1.2; morning(o.morning || 0); }
function phoneInFront(dist = 0.24, tilt = 0.08, t = 0) { const fwd = V(); CAM.getWorldDirection(fwd); phone.g.position.copy(CAM.position).addScaledVector(fwd, dist).add(hand(t, 1.5)); phone.g.quaternion.copy(CAM.quaternion); phone.g.rotateX(-tilt); phone.g.rotateZ(0.03); }
const draw = (fn) => { fn(phone.x); phone.t.needsUpdate = true; };
const BOYSEAT = V(BED.x + 0.42, 0, -0.55);
const POVPHONE = (t, k = 1) => shotCam(V(-0.4, 1.05, -0.5).add(hand(t, k)), V(0.6, 0.85, -0.45), 40);

// ======================= shots (one per voice beat) =======================
const FN = [
  // 0 HOOK: thermal camera, 3 AM, white-hot rectangle under his pillow
  (t, T) => { base(t, { therm: 1, lamp: 0 }); lamp.show(false); boyLying(t); phoneUnderPillow(); const k = smooth(t / T.dur); heatAt(0.85 + 0.15 * k);
    shotCam(L3(V(-0.7, 2.35, -0.55), V(-0.85, 1.85, -0.95), k).add(hand(t, 1.2)), V(-1.0, 0.5, -1.4), 46, 0.0);
    return { exposure: 1.0, bloom: 0.25, therm: 1, gfx: hud(41.2 + 2.6 * k) }; },
  // 1 thermal close: the pillow, the cable glowing into it
  (t, T) => { base(t, { therm: 1, lamp: 0 }); lamp.show(false); boyLying(t); phoneUnderPillow(); const k = smooth(t / T.dur); heatAt(0.82 + 0.06 * k, 0.15);
    shotCam(L3(V(-1.0, 1.55, -0.85), V(-1.05, 1.3, -1.05), k).add(hand(t, 1.5)), PHONE_PILLOW.clone().add(V(0, 0.03, 0)), 40, -0.06);
    return { exposure: 1.0, bloom: 0.3, therm: 1, shimmer: 0.6, gfx: hud(43.8 + 0.9 * k, { min: 1 }) }; },
  // 2 night, lamp on: he plugs in and checks the phone on the bed edge
  (t, T) => { base(t, { lamp: 0.8, moon: 1.3 }); boySeated(t, BOYSEAT, Math.PI / 2, { clip: 'kimodo/sitphone', from: 1.5, speed: 0.8, ref: 1.5 }); face(BOY, { brow: 0.1, look: [0, -0.7], blink: t > 1.6 && t < 1.7 ? 1 : 0 });
    const hp = BOY.headPos(); phone.g.position.copy(hp).add(V(0.26, -0.3, 0.02)); phone.g.lookAt(hp); phone.on(1); draw(x => uiBattery(x, 23, { bolt: 1, time: '11:48', line1: 'Charging' }));
    cable.to([V(-1.75, 0.05, -1.0), V(-1.0, 0.02, -0.4), V(BOYSEAT.x + 0.3, 0.3, BOYSEAT.z + 0.05), phone.g.position.clone().add(V(0, -0.08, 0))]);
    faceKey.position.copy(phone.g.position); faceKey.target.position.copy(hp); faceKey.intensity = 0.8;
    const h2 = T.dur * 0.5; rim.intensity = 0.4;
    if (t < h2) shotCam(hp.clone().add(V(1.05, 0.0, 0.5)).lerp(hp.clone().add(V(0.9, -0.02, 0.42)), smooth(t / h2)), hp.clone().add(V(0, 0.0, 0)), 24, 0.03);
    else shotCam(L3(V(BOYSEAT.x + 1.7, 1.25, BOYSEAT.z + 1.2), V(BOYSEAT.x + 1.45, 1.15, BOYSEAT.z + 1.0), smooth((t - h2) / (T.dur - h2))).add(hand(t)), hp.clone().add(V(0, -0.3, -0.1)), 34, -0.02);
    return { exposure: 1.05, dof: { focus: 0.85, aperture: 0.004, maxblur: 0.01 } }; },
  // 3 POV: battery hits 100% and the current stops
  (t, T) => { base(t, { lamp: 0.7 }); POVPHONE(t); phoneInFront(0.21 - 0.02 * smooth(t / T.dur), 0.05, t); phone.on(1); cable.to([V(-1.7, 0.05, -0.9), V(-0.6, 0.6, -0.6), phone.g.position.clone().add(V(0, -0.12, 0.02))]);
    const p = Math.min(100, 96 + t * 4.5), full = p >= 100; draw(x => uiBattery(x, p, { bolt: !full, time: '2:14', flow: full ? Math.max(0, 1 - (t - 0.9) * 3) : 1, flowT: t, line1: full ? 'Charged' : 'Charging', l1c: full ? '#34c759' : '#fff', line2: full ? 'Charging stopped at 100%' : '' }));
    return { exposure: 1.0, dof: { focus: 0.21, aperture: 0.006, maxblur: 0.014 } }; },
  // 4 what wears it out: battery health drops while the phone sits full and warm
  (t, T) => { base(t, { lamp: 0.7 }); POVPHONE(t, 2); phoneInFront(0.2 - 0.025 * smooth(t / T.dur), 0.04, t); phone.on(1);
    const k = smooth(range(t, 0.3, T.dur - 0.6)); draw(x => uiHealth(x, 100 - 14 * k, range(t, 0.4, 1.8))); return { exposure: 1.0 }; },
  // 5 top-down on the nightstand: charging on hold at 80%
  (t, T) => { base(t, { lamp: 0.5 }); boyLying(t); phoneOnStand(true); phone.on(1); draw(x => uiBattery(x, 80, { time: '3:07', line1: 'Charging On Hold', l1c: '#ffd60a', line2: 'Charging will finish by 6:40 AM' }));
    const k = smooth(t / T.dur); shotCam(V(NS.x + 0.1 + 0.02 * k, 0.86 - 0.08 * k, NS.z + 0.12), V(NS.x + 0.1, 0.5, NS.z + 0.05), 36, 0.3 - 0.25 * k);
    return { exposure: 1.0, bloom: 0.5 }; },
  // 6 time-lapse: night -> sunrise behind the charging phone, clock runs, finishes at 100% before the alarm
  (t, T) => { const k = smooth(range(t, 0.1, T.dur - 0.3)); base(t, { lamp: 0.5 * (1 - k), morning: k }); boyLying(t); phoneOnStand(true); phone.on(1);
    const mins = 187 + Math.floor(k * 213), hh = Math.floor(mins / 60), mm = mins % 60; const p = k < 0.8 ? 80 : 80 + (k - 0.8) / 0.2 * 20;
    draw(x => uiBattery(x, p, { time: `${hh}:${String(mm).padStart(2, '0')}`, bolt: p < 100, line1: p >= 100 ? 'Charged' : p > 80 ? 'Charging' : 'Charging On Hold', l1c: p >= 100 ? '#34c759' : p > 80 ? '#fff' : '#ffd60a', line2: p >= 100 ? 'Alarm 6:45 AM' : '' }));
    lamp.show(false); shotCam(L3(V(NS.x + 0.32, 0.8, NS.z + 0.28), V(NS.x + 0.26, 0.74, NS.z + 0.22), smooth(t / T.dur)), V(NS.x + 0.1, 0.5, NS.z + 0.05), 36, -0.2);
    return { exposure: 1.0 + 0.1 * k, bloom: 0.5, dof: { focus: 0.4, aperture: 0.002, maxblur: 0.008 } }; },
  // 7 thermal again: the pillow is the problem — it goes white-hot, readout turns red
  (t, T) => { base(t, { therm: 1, lamp: 0 }); lamp.show(false); boyLying(t); phoneUnderPillow(); const k = smooth(t / T.dur); heatAt(0.9 + 0.3 * k, 0.15 + 0.05 * k);
    shotCam(L3(V(-0.88, 1.7, -0.95), V(-0.97, 1.48, -1.1), k).add(hand(t, 2)), PHONE_PILLOW, 42, 0.15 + 0.1 * k);
    return { exposure: 1.0, bloom: 0.35, therm: 1, gfx: hud(45.1 + 3.4 * k, { warn: 1, min: 2 }) }; },
  // 8 thermal macro at mattress level: the heat spreads into the pillow, nowhere to go
  (t, T) => { base(t, { therm: 1, lamp: 0 }); lamp.show(false); boyLying(t); phoneUnderPillow(); const k = smooth(t / T.dur); heatAt(0.98, 0.11 + 0.03 * k);
    shotCam(L3(V(-1.1, 1.45, -1.15), V(-1.12, 1.25, -1.25), k), PHONE_PILLOW.clone().add(V(0, 0.03, 0)), 38, 0.3 * k);
    return { exposure: 1.0, bloom: 0.4, therm: 1, shimmer: 1.0, gfx: hud(48.5 + 0.8 * k, { warn: 1, min: 3 }) }; },
  // 9 the warning, straight from the iPhone user guide (highlight sweep)
  (t, T) => { base(t, { lamp: 0.8 }); POVPHONE(t, 1.5); phoneInFront(0.2 - 0.03 * smooth(t / T.dur), 0.04, t); phone.on(1); draw(x => uiSafety(x, range(t, 0.35, 1.8))); return { exposure: 1.0 }; },
  // 10 morning: phone charging on the nightstand, out in the open, sun beam, gold dust
  (t, T) => { base(t, { lamp: 0, morning: 1 }); lamp.show(true); boyLying(t); phoneOnStand(true); phone.on(1); draw(x => uiBattery(x, 100, { day: 1, time: '6:41', line1: 'Charged', l1c: '#34c759' }));
    lamp.show(false); const k = smooth(t / T.dur); shotCam(L3(V(-1.15, 1.3, -0.75), V(-1.28, 1.1, -0.95), k), V(NS.x + 0.1, 0.5, NS.z + 0.05), 34, -0.04);
    return { exposure: 1.2, bloom: 0.45, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.01 } }; },
  // 11 he gets up and stretches in the sun... then back to the thermal pillow (loops into the hook)
  (t, T) => { const cut = T.dur - 0.55;
    if (t > cut) { base(t, { therm: 1, lamp: 0 }); lamp.show(false); boyLying(t); phoneUnderPillow(); heatAt(0.85); shotCam(V(-0.7, 2.35, -0.55), V(-1.0, 0.5, -1.4), 46, 0.0); return { exposure: 1.0, bloom: 0.25, therm: 1, gfx: hud(41.2) }; }
    base(t, { lamp: 0, morning: 1 }); phoneOnStand(true); phone.on(1); draw(x => uiBattery(x, 100, { day: 1, time: '6:45', line1: 'Charged', l1c: '#34c759' }));
    BOY.root.visible = true; BOY.tick(t); armsBack(); duvet.userData.shape(false); BOY.root.position.set(0.15, 0, -0.95); BOY.root.rotation.set(0, 0.35, 0); BOY.setPose({ clip: '56_07', from: 4.35, speed: 0.4 }); face(BOY, { smile: 0.25, blink: t % 2.4 < 0.1 ? 1 : 0 });
    const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(0.6, 0.2, 1.0)); faceKey.target.position.copy(hp); faceKey.color.set(0xffd2a0); faceKey.intensity = 0.9;
    shotCam(L3(hp.clone().add(V(0.55, -0.15, 1.9)), hp.clone().add(V(0.4, -0.12, 1.5)), smooth(t / cut)), hp.clone().add(V(0, -0.25, 0)), 38, 0.02);
    return { exposure: 1.05, bloom: 0.4 }; },
];
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { faceKey.color.set(0xa9c4ff); return FN[i](lt, T); } }; } }));
window.__dbg = { BOY, CAM, phone, THREE, scene };
