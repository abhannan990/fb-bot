// "He Stayed Awake for 11 Days Straight" (What If): Randy Gardner, San Diego, Dec 1963 - Jan 1964.
// 1964 teen den (cedar panels, pinball, chalkboard, science-fair board, wall clock), warm 60s film grade, real MakeHuman teen, Kimodo mocap only.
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
await loadCast([QS.get('boy') || 'real_teen'], ['13_04', 'kimodo/aw_pinball', 'kimodo/aw_paranoid', 'kimodo/aw_write', 'kimodo/aw_rubeyes', 'kimodo/aw_collapse', 'kimodo/aw_shuffle', 'kimodo/explain']);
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
  const wallM = scene.userData.wallM = pbr('japanese_cedar_planks', 1.6, { color: 0xb08a68, roughness: 0.7 });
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
  const [pc, px] = canvas(256, 360); px.fillStyle = '#121620'; px.fillRect(0, 0, 256, 360); px.fillStyle = '#c33'; px.font = `900 54px ${FONT}`; px.fillStyle = '#e8b04a'; px.fillRect(0, 0, 256, 360); px.fillStyle = '#c4462a'; px.beginPath(); px.arc(128, 150, 70, 0, 7); px.fill(); px.fillStyle = '#1d3b5a'; px.font = `900 64px ${FONT}`; px.fillText('SURF', 48, 290); px.font = `700 30px ${FONT}`; px.fillText("'64", 98, 330);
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
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x8a5a2a, roughness: 0.95, side: THREE.DoubleSide })); m.position.set(BED.x, 0, BED.z1 - 0.88); m.castShadow = m.receiveShadow = true; scene.add(m);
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
laptop.g.visible = false; phone.g.visible = false;
const BATT = { v: 0 };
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
  scene.userData.wallM.color.set(0xb08a68).lerp(new THREE.Color(0xe0c49a), k);
  scene.userData.city.material.map = k > 0.5 ? ctDay : scene.userData.ctNight; scene.userData.city.material.color.setScalar(k > 0.5 ? lerp(0.6, 1.4, (k - 0.5) * 2) : lerp(1, 0.5, k * 2));
  sun.intensity = 5.5 * smooth(range(k, 0.45, 0.55)); shaft.visible = false; sunSpot.intensity = 9 * smooth(range(k, 0.5, 0.5));
  moon.intensity *= 1 - k; rim.intensity *= 1 - k; hemi.color.set(0x6a5aa8).lerp(new THREE.Color(0xd9c7b0), k); hemi.intensity = lerp(hemi.intensity, 2.6, k);
  dust.material.color.set(k > 0.5 ? 0xffe2b8 : 0xbcd0ff); dust.material.opacity = 0.55 + 0.25 * k; }


// ======================= 1964 set dressing =======================
const tx = (c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
// wall clock on the left wall (hands animated)
const clock = (() => { const [c, x] = canvas(512, 512); const t = tx(c);
  const g = new THREE.Group(); g.position.set(ROOM.x0 + 0.03, 1.85, -0.55); g.rotation.y = Math.PI / 2; scene.add(g);
  const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.04, 48), new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.4 })); rim.rotation.x = Math.PI / 2; g.add(rim);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.155, 48), new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 })); face.position.z = 0.021; g.add(face);
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.16, 32, 12, 0, Math.PI * 2, 0, 0.35), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0.05 })); glass.rotation.x = Math.PI / 2; glass.position.z = -0.12; g.add(glass);
  function set(hours) { x.fillStyle = '#f1e6cf'; x.fillRect(0, 0, 512, 512); x.fillStyle = '#2a2420'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `700 46px ${FONT}`;
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; x.fillText(String(i), 256 + Math.sin(a) * 196, 256 - Math.cos(a) * 196); }
    const hand = (a, len, w) => { x.save(); x.translate(256, 256); x.rotate(a); x.fillStyle = '#1a1512'; x.fillRect(-w / 2, -len, w, len + 20); x.restore(); };
    hand(hours / 12 * Math.PI * 2, 120, 14); hand((hours % 1) * Math.PI * 2, 180, 9); x.fillStyle = '#b02a1a'; x.beginPath(); x.arc(256, 256, 12, 0, 7); x.fill(); t.needsUpdate = true; }
  set(3.1); return { g, set }; })();
// science-fair tri-fold board on the desk
const board = (() => { const [c, x] = canvas(1200, 700); x.fillStyle = '#f3eee2'; x.fillRect(0, 0, 1200, 700);
  x.fillStyle = '#1d3b5a'; x.textAlign = 'center'; x.font = `900 64px ${FONT}`; x.fillText('HOW LONG CAN A', 600, 110); x.fillText('HUMAN STAY AWAKE?', 600, 185);
  x.font = `600 30px ${FONT}`; x.fillStyle = '#7a2a1a'; x.fillText('Science Fair  ·  San Diego  ·  1964', 600, 245);
  for (let i = 0; i < 11; i++) { const bx = 120 + i * 88; x.fillStyle = '#d9cbb0'; x.fillRect(bx, 300, 70, 70); x.fillStyle = '#1d3b5a'; x.font = `800 24px ${FONT}`; x.fillText(`DAY`, bx + 35, 328); x.font = `900 30px ${FONT}`; x.fillText(String(i + 1), bx + 35, 360); }
  x.strokeStyle = '#7a2a1a'; x.lineWidth = 5; x.beginPath(); for (let i = 0; i <= 10; i++) { const px = 155 + i * 88, py = 430 + Math.pow(i / 10, 1.6) * 210; i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke();
  x.fillStyle = '#333'; x.font = `600 24px ${FONT}`; x.fillText('reaction time  →  slower every day', 600, 680);
  const t = tx(c); const g = new THREE.Group(); g.position.set(1.55, deskTop, -0.85); g.rotation.y = -Math.PI / 2; scene.add(g);
  const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 });
  const mid = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.7, 0.01), [0, 0, 0, 0, m, 0].map(v => v || new THREE.MeshStandardMaterial({ color: 0xe8e0cc })));
  mid.position.y = 0.35; g.add(mid); return g; })();
// sticky notes on the wall above the bed
const notes = (() => { const g = new THREE.Group(); scene.add(g); const T = ['DAY 3', 'EAT??', 'WHO CALLED?', "DON'T SLEEP", 'WHAT DAY?', 'KEYS = DESK', 'DAY 3!!', 'STAY UP'];
  T.forEach((s, i) => { const [c, x] = canvas(256, 256); x.fillStyle = ['#f7e36b', '#f6a7c1', '#9fe0f0', '#f7e36b'][i % 4]; x.fillRect(0, 0, 256, 256); x.fillStyle = '#222'; x.textAlign = 'center'; x.font = `700 ${s.length > 8 ? 34 : 44}px Comic Sans MS, ${FONT}`; x.fillText(s, 128, 140);
    const n = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.09), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.9, side: THREE.DoubleSide }));
    n.position.set(-1.45 + (i % 4) * 0.27 + Math.sin(i * 7) * 0.04, 1.2 + Math.floor(i / 4) * 0.2 + Math.cos(i * 3) * 0.03, ROOM.z0 + 0.012); n.rotation.z = Math.sin(i * 5) * 0.2; g.add(n); });
  return g; })();
// chalkboard on the front wall (numbers written live)
const chalk = (() => { const [c, x] = canvas(1400, 900); const t = tx(c);
  const g = new THREE.Group(); g.position.set(0.3, 1.45, ROOM.z1 - 0.02); g.rotation.y = Math.PI; scene.add(g);
  const fr = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.98, 0.03), new THREE.MeshStandardMaterial({ color: 0x6b4a2a, roughness: 0.6 })); g.add(fr);
  const b = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.9), new THREE.MeshStandardMaterial({ map: t, roughness: 0.95 })); b.position.z = 0.016; g.add(b);
  const NUM = ['100', '93', '86', '79', '72', '65'];
  function set(k, trail = 0) { x.fillStyle = '#25332b'; x.fillRect(0, 0, 1400, 900); x.globalAlpha = 0.08; for (let i = 0; i < 30; i++) { x.fillStyle = '#fff'; x.fillRect((i * 397) % 1400, (i * 211) % 900, 200, 40); } x.globalAlpha = 1;
    x.fillStyle = '#ecebe4'; x.font = `600 56px Comic Sans MS, ${FONT}`; x.fillText('100 - 7 - 7 - 7 ...', 70, 110);
    const n = Math.floor(k), f = k - n; x.font = `700 120px Comic Sans MS, ${FONT}`;
    for (let i = 0; i < Math.min(n + 1, NUM.length); i++) { const s = NUM[i]; const vis = i < n ? 1 : f; x.save(); x.beginPath(); x.rect(0, 0, 70 + (i % 3) * 430 + 360 * vis, 900); x.clip(); x.fillText(s, 70 + (i % 3) * 430, 300 + Math.floor(i / 3) * 220); x.restore(); }
    if (trail > 0) { x.strokeStyle = '#ecebe4'; x.lineWidth = 9; x.beginPath(); x.moveTo(400 + 430 * 2 - 40, 700); x.quadraticCurveTo(1200, 760 + trail * 40, 1240 + trail * 60, 820 + trail * 30); x.stroke(); }
    t.needsUpdate = true; }
  set(0); return { g, set }; })();
// pinball machine against the right wall (front toward -x)
const pin = (() => { const g = new THREE.Group(); g.position.set(1.27, 0, 0.55); g.rotation.y = -Math.PI / 2; scene.add(g);
  const wood = new THREE.MeshStandardMaterial({ color: 0x7a1e2a, roughness: 0.45, metalness: 0.1 });
  const cab = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.22, 1.15, 3, 0.02), wood); cab.position.set(0, 0.95, 0); cab.rotation.x = 0.1; cab.castShadow = true; g.add(cab);
  for (const [lx, lz] of [[-0.27, -0.5], [0.27, -0.5], [-0.27, 0.5], [0.27, 0.5]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.85, 12), new THREE.MeshStandardMaterial({ color: 0xc0c0c0, metalness: 0.9, roughness: 0.3 })); l.position.set(lx, 0.43, lz); g.add(l); }
  const [c, x] = canvas(512, 900); const pt = tx(c);
  const play = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 1.05), new THREE.MeshBasicMaterial({ map: pt, toneMapped: false })); play.rotation.x = -Math.PI / 2 + 0.1; play.position.set(0, 1.065, 0); g.add(play);
  const [bc, bx] = canvas(512, 420); const bt = tx(bc);
  const back = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.5, 0.12, 3, 0.02), wood); back.position.set(0, 1.35, -0.58); g.add(back);
  const glassB = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.42), new THREE.MeshBasicMaterial({ map: bt, toneMapped: false })); glassB.position.set(0, 1.35, -0.515); g.add(glassB);
  const L = new THREE.PointLight(0xff5aa0, 0, 2.2, 2); L.position.set(0, 1.4, 0.3); g.add(L);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 12), new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.1 })); g.add(ball);
  function set(t, on = 1) {
    x.fillStyle = '#0d1a3a'; x.fillRect(0, 0, 512, 900);
    const B = [[150, 260, '#ff3b6b'], [360, 260, '#ffd23b'], [256, 380, '#3bd2ff'], [130, 520, '#7bff6b'], [380, 520, '#ff8a3b']];
    B.forEach(([bx2, by, col], i) => { const lit = on * (0.4 + 0.6 * (Math.sin(t * 9 + i * 1.7) > 0.3 ? 1 : 0)); x.globalAlpha = lit; const gr = x.createRadialGradient(bx2, by, 4, bx2, by, 60); gr.addColorStop(0, '#fff'); gr.addColorStop(0.3, col); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.beginPath(); x.arc(bx2, by, 60, 0, 7); x.fill(); x.globalAlpha = 1; x.strokeStyle = col; x.lineWidth = 6; x.beginPath(); x.arc(bx2, by, 34, 0, 7); x.stroke(); });
    x.fillStyle = '#e8e8e8'; x.save(); x.translate(180, 800); x.rotate(0.35 - (Math.sin(t * 6) > 0.6 ? 0.6 : 0)); x.fillRect(0, -10, 90, 20); x.restore(); x.save(); x.translate(332, 800); x.rotate(Math.PI - 0.35 + (Math.sin(t * 6 + 1) > 0.6 ? 0.6 : 0)); x.fillRect(0, -10, 90, 20); x.restore();
    pt.needsUpdate = true;
    bx.fillStyle = '#1b0f2e'; bx.fillRect(0, 0, 512, 420); bx.fillStyle = Math.sin(t * 5) > 0 ? '#ffd23b' : '#ff3b6b'; bx.textAlign = 'center'; bx.font = `900 64px ${FONT}`; bx.fillText('SPACE', 256, 120); bx.fillText('RACE', 256, 190);
    bx.fillStyle = '#7bff6b'; bx.font = `800 44px monospace`; bx.fillText(String(Math.floor(12000 + t * 2311)).padStart(7, '0'), 256, 330); bt.needsUpdate = true;
    L.intensity = on * (0.35 + 0.2 * Math.sin(t * 13)); L.color.setHSL((t * 0.3) % 1, 0.8, 0.6);
    const u = (t * 0.9) % 1; ball.position.set(Math.sin(t * 4.1) * 0.2, 1.08 + 0.05, -0.4 + Math.abs(Math.sin(t * 2.3)) * 0.8); }
  set(0, 0); return { g, set, play }; })();
// the record book (generic, no logo) + stamp
const book = (() => { const [c, x] = canvas(900, 1200); const t = tx(c);
  const g = new THREE.Group(); g.position.set(1.42, deskTop + 0.015, -0.35); g.rotation.set(-Math.PI / 2, 0, Math.PI / 2 - 0.15); scene.add(g);
  const cover = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.32, 0.03, 2, 0.006), new THREE.MeshStandardMaterial({ color: 0x1d2a4a, roughness: 0.6 })); cover.position.z = -0.016; g.add(cover);
  const pg = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.3), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 })); g.add(pg);
  function set(k) { x.fillStyle = '#f5efe0'; x.fillRect(0, 0, 900, 1200); x.fillStyle = '#e9dfc8'; x.fillRect(448, 0, 4, 1200);
    x.fillStyle = '#222'; x.font = `800 44px Georgia, serif`; x.fillText('BOOK OF RECORDS', 120, 80); x.font = `700 38px Georgia, serif`; x.fillText('Longest time awake', 120, 170);
    x.font = `400 28px Georgia, serif`; for (const [i, s] of ['264 hours (11 days)', 'Randy Gardner, 17', 'San Diego, Jan 1964', '', 'Records in this', 'category are no', 'longer tracked.'].entries()) x.fillText(s, 120, 240 + i * 44);
    if (k > 0) { const sc = k < 1 ? 2.2 - 1.2 * k : 1; x.save(); x.translate(430, 640); x.rotate(-0.2); x.scale(sc, sc); x.globalAlpha = Math.min(1, k * 1.5); x.strokeStyle = '#c0281c'; x.lineWidth = 10; x.strokeRect(-200, -70, 400, 140); x.fillStyle = '#c0281c'; x.font = `900 56px ${FONT}`; x.textAlign = 'center'; x.fillText('NO LONGER', 0, -8); x.fillText('TRACKED', 0, 50); x.restore(); x.textAlign = 'left'; }
    t.needsUpdate = true; }
  set(0); return { g, set }; })();
// hallucination shadow figure on the wall (a tall soft silhouette that slides behind him)
const ghost = (() => { const [c, x] = canvas(256, 512); const gr = x.createRadialGradient(128, 110, 10, 128, 110, 60); gr.addColorStop(0, 'rgba(0,0,0,0.95)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = gr; x.fillRect(0, 0, 256, 256); x.fillStyle = 'rgba(0,0,0,0.85)'; x.beginPath(); x.ellipse(128, 330, 70, 180, 0, 0, 7); x.fill();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.8), new THREE.MeshBasicMaterial({ map: tx(c), transparent: true, depthWrite: false, opacity: 0 })); m.position.set(-1.25, 1.0, ROOM.z0 + 0.03); scene.add(m); return m; })();
// red, veined eye whites for the hook
const veins = (() => { const [c, x] = canvas(512, 256); x.fillStyle = '#f0c8bf'; x.fillRect(0, 0, 512, 256); x.strokeStyle = 'rgba(200,20,20,0.9)'; x.lineWidth = 3;
  let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 60; i++) { let px = r() * 512, py = r() < 0.5 ? r() * 60 + 90 : r() * 60 + 100; x.beginPath(); x.moveTo(px, py); for (let k = 0; k < 6; k++) { px += (r() - 0.5) * 40; py += (r() - 0.5) * 30; x.lineTo(px, py); } x.stroke(); }
  return tx(c); })();
function redEyes(on) { for (const e of BOY.B.Head.userData.eyes || []) { const wh = e.children[0]; wh.material.map = on ? veins : null; wh.material.color.set(on ? 0xffffff : 0xece3dc); wh.material.needsUpdate = true; } }

const fill = new THREE.PointLight(0xffc58a, 1.6, 6, 1.6); fill.position.set(0.2, 2.3, 0.2); scene.add(fill);
// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 60);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  lamp.show(true); BOY.root.visible = false; deskChair.visible = false; redEyes(false); ghost.material.opacity = 0; pin.set(t, o.pin ? 1 : 0.3);
  tNow = t; lamp.set(o.lamp ?? 1.0); flash.intensity = 0; faceKey.intensity = 0; faceKey.color.set(0xffc890); laptop.L.intensity = 0; chairAt(0);
  dust.rotation.y = t * 0.01; moon.intensity = (o.moon ?? 0.7) * 1.6; hemi.intensity = (o.hemi ?? 0.8) * 2.2; fill.intensity = o.fill ?? 1.6; rim.intensity = o.rim ?? 0.5; morning(o.morning || 0); }
function stand(t, at, ry, clip, from = 0, speed = 1, extra = {}) { armsBack(); BOY.root.visible = true; BOY.tick(t); duvet.userData.shape(false);
  BOY.root.position.copy(at); BOY.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); BOY.setPose({ clip, from, speed, ...extra }); }
function sit(t, clip, from, speed = 1, ref) { boySeated(t, BOYSEAT, Math.PI / 2, { clip, from, speed, ref: ref ?? from }); }
const BOYSEAT = V(BED.x + 0.42, 0, -0.55);
function faceFwd() { const f = BOY.mouthPos().sub(BOY.headPos()); f.y = 0; return f.normalize(); }
function faceCam(t, d, side = 0.3, fov = 24, look = 0) { const hp = BOY.headPos(), f = faceFwd(), sv = V(-f.z, 0, f.x); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.03); return hp; }
const tired = (t, k = 1) => ({ blink: (t % 1.7 < 0.22 ? 1 : 0.35) * k, brow: -0.1, worry: 0.4 * k, look: [Math.sin(t * 0.7) * 0.15, -0.1] });

// ======================= shots =======================
const FN = [
  // 0 HOOK: red-eyed stare, the clock racing, DAY 11
  (t, T) => { base(t, { lamp: 0.9 }); sit(t, '13_04', 3.8, 0.35, 4.0); redEyes(true); face(BOY, { wide: 0.7, brow: 0.35, worry: 0.3, look: [0, 0] });
    const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(0.5, 0.25, 0.35)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3;
    if (t > 1.1 && t < 1.9) { clock.set(3 + (t - 1.1) * 30); shotCam(L3(V(-1.45, 1.86, -0.52), V(-1.55, 1.85, -0.54), smooth((t - 1.1) / 0.8)), V(-1.9, 1.85, -0.55), 34, 0.1); return { exposure: 1.05 }; }
    if (t > 3.5) { const k = smooth((t - 3.5) / (T.dur - 3.5)); shotCam(L3(V(0.55, 1.15, 0.25), V(0.35, 1.12, 0.0), k).add(hand(t)), hp.clone().add(V(0, -0.2, 0)), 34, 0.02); return { exposure: 1.08 }; }
    const d = t < 1.1 ? 0.62 - 0.1 * smooth(t / 1.1) : 0.6 - 0.08 * smooth((t - 1.9) / (3.5 - 1.9));
    faceCam(t, d, 0.25, 28, -0.02); { const f = faceFwd(); faceKey.position.copy(hp).addScaledVector(f, 0.6).add(V(0, 0.25, 0)); } return { exposure: 1.08, dof: { focus: d, aperture: 0.004, maxblur: 0.01 } }; },
  // 1 science-fair board, he presents it
  (t, T) => { base(t); stand(t, V(1.05, 0, -0.2), -Math.PI / 2 + 0.5, 'kimodo/explain', 0.8, 0.9); face(BOY, { smile: 0.25, brow: 0.2, blink: t % 2 < 0.1 ? 1 : 0 });
    const k = smooth(t / T.dur); shotCam(L3(V(-0.45, 1.4, 0.35), V(-0.15, 1.35, 0.15), k).add(hand(t)), V(1.3, 1.15, -0.55), 38, 0.0); return { exposure: 1.08 }; },
  // 2 DAY 3: sticky notes everywhere, he rubs his eyes on the bed edge
  (t, T) => { base(t, { lamp: 1.1 }); sit(t, 'kimodo/aw_rubeyes', 0.4, 0.9); face(BOY, tired(t)); const k = smooth(t / T.dur);
    shotCam(L3(V(0.55, 1.3, 0.55), V(0.3, 1.25, 0.3), k).add(hand(t)), V(-0.85, 1.05, -1.25), 36, -0.02); return { exposure: 1.08 }; },
  // 3 paranoia: looks over his shoulders, dutch angle, low lamp
  (t, T) => { base(t, { lamp: 0.55, hemi: 0.3 }); stand(t, V(-0.1, 0, -0.25), 0.25, 'kimodo/aw_paranoid', 0.3, 0.95); face(BOY, { ...tired(t, 0.6), wide: 0.4, brow: 0.3 });
    const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(-0.6, -0.3, 0.7)); faceKey.target.position.copy(hp); faceKey.intensity = 0.9;
    shotCam(L3(hp.clone().add(V(0.35, -0.2, 1.3)), hp.clone().add(V(0.25, -0.15, 1.0)), smooth(t / T.dur)), hp.clone().add(V(0, -0.15, 0)), 34, 0.16); return { exposure: 1.0 }; },
  // 4 hallucinations: the room warps, a shadow on the wall behind him
  (t, T) => { base(t, { lamp: t % 0.5 < 0.08 ? 0.3 : 1.0, hemi: 0.6 }); stand(t, V(-0.1, 0, -0.25), 0.25, 'kimodo/aw_paranoid', 3.0, 0.8); face(BOY, { wide: 0.7, brow: 0.6, worry: 0.6 });
    ghost.material.opacity = smooth(range(t, 0.2, 0.6)) * 0.95; ghost.scale.setScalar(1.25); ghost.position.x = -1.3 + t * 0.12;
    const hp = BOY.headPos(); shotCam(hp.clone().add(V(0.9, 0.1, 1.6)).add(hand(t, 3)), hp.clone().add(V(-0.3, -0.2, -0.6)), 40, -0.18 + t * 0.05); return { exposure: 1.0, shimmer: 2.2, chroma: 2 }; },
  // 5 DAY 10: pinball, lights on his face, he beats the scientist
  (t, T) => { base(t, { lamp: 0.5, pin: 1 }); stand(t, V(0.5, 0, 0.55), Math.PI / 2, 'kimodo/aw_pinball', 0.5, 1.0); face(BOY, { smile: t > T.dur - 1 ? 0.6 : 0.15, brow: 0.2, look: [0, -0.5], blink: t % 1.9 < 0.1 ? 1 : 0 });
    const hp = BOY.headPos();
    if (t < T.dur * 0.55) shotCam(L3(V(1.15, 1.62, 1.35), V(1.05, 1.58, 1.2), smooth(t / T.dur)), hp.clone().add(V(0, -0.15, 0)), 34, 0.04);
    else shotCam(V(0.72, 1.5, 0.25).add(hand(t, 2)), V(1.25, 1.02, 0.6), 40, -0.08);
    return { exposure: 1.05, bloom: 0.9 }; },
  // 6 DAY 11: counting down by sevens on the chalkboard
  (t, T) => { base(t); stand(t, V(0.3, 0, 1.32), 0, 'kimodo/aw_write', 0.3, 0.9); chalk.set(Math.min(4.6, t / T.dur * 4.8)); face(BOY, tired(t));
    shotCam(L3(V(-0.55, 1.55, 0.35), V(-0.4, 1.5, 0.55), smooth(t / T.dur)), V(0.35, 1.4, 1.85), 38, 0.02); return { exposure: 1.08 }; },
  // 7 ...65, the chalk trails off; his blank stare
  (t, T) => { base(t); stand(t, V(0.3, 0, 1.32), 0, 'kimodo/aw_write', 3.3, 0.6); const h = T.dur * 0.45;
    if (t < h) { chalk.set(5 + Math.min(1, t / (h * 0.6)) * 0.99, smooth(range(t, h * 0.6, h * 0.4))); { const P65 = V(0.3 - (1080 / 1400 * 1.4 - 0.7), 1.45 + 0.45 - 520 / 900 * 0.9, ROOM.z1 - 0.04); shotCam(V(-0.5, 1.5, 0.5).add(hand(t)), P65.clone().add(V(0.02, 0, 0)), 24 - 3 * smooth(t / h), 0.0); } return { exposure: 1.08 }; }
    chalk.set(5.99, 1); face(BOY, { blink: 0.4, brow: -0.05, look: [0, 0] }); const hp = faceCam(t, 0.45 - 0.05 * smooth((t - h) / (T.dur - h)), 0.2, 40, -0.03); faceKey.position.copy(hp).addScaledVector(faceFwd(), 0.6).add(V(0.1, 0.2, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.0;
    return { exposure: 1.08, dof: { focus: 0.45, aperture: 0.004, maxblur: 0.01 } }; },
  // 8 264 hours: he finally collapses onto the bed
  (t, T) => { base(t, { lamp: 0.7 }); const c = Math.min(2.0, T.dur * 0.55);
    if (t < c) { sit(t, 'kimodo/aw_rubeyes', 0.2, 0.7); face(BOY, { blink: Math.min(1, 0.4 + t * 0.4) }); const hp = BOY.headPos();
      shotCam(L3(V(0.35, 1.25, 0.1), V(0.25, 1.2, -0.05), smooth(t / c)).add(hand(t)), hp.clone().add(V(0, -0.25, 0)), 36, 0.0); return { exposure: 1.05 }; }
    boyLying(t); shotCam(L3(V(-0.45, 1.85, -0.5), V(-0.55, 1.65, -0.7), smooth((t - c) / (T.dur - c))), V(BED.x + 0.02, 0.66, -1.42), 32, 0.0); return { exposure: 1.05 }; },
  // 9 almost 15 hours: clock races, sunrise on the sleeping boy
  (t, T) => { const k = smooth(range(t, 0.2, T.dur - 0.2)); base(t, { lamp: 0.7 * (1 - k), morning: k }); boyLying(t);
    if (t < T.dur * 0.45) { clock.set(9 + t * 18); shotCam(V(-1.5, 1.85, -0.53), V(-1.9, 1.85, -0.55), 30, -0.05); return { exposure: 1.05 }; }
    shotCam(L3(V(-0.4, 1.95, -0.3), V(-0.5, 1.8, -0.5), k).add(hand(t)), V(BED.x, 0.6, -1.3), 38, 0.0); return { exposure: 1.05 }; },
  // 10 the record book: no longer tracked (stamp)
  (t, T) => { base(t, { morning: 1, lamp: 0 }); book.set(range(t, 0.7, 0.35));
    shotCam(L3(V(1.3, deskTop + 0.75, -0.3), V(1.38, deskTop + 0.6, -0.33), smooth(t / T.dur)), V(1.42, deskTop, -0.33), 46, -Math.PI / 2 - 0.15 + 0.04 * t); return { exposure: 0.92 }; },
  // 11 END: red eyes again (loops into the hook)
  (t, T) => { base(t, { lamp: 0.9 }); sit(t, '13_04', 3.8, 0.35, 4.0); redEyes(true); face(BOY, { wide: 0.6, brow: 0.3, worry: 0.3, blink: t > 1.2 && t < 1.32 ? 1 : 0 });
    const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(0.5, 0.25, 0.35)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3;
    const d = 0.75 - 0.13 * smooth(t / T.dur); faceCam(t, d, -0.25, 28, -0.02); { const f = faceFwd(); faceKey.position.copy(hp).addScaledVector(f, 0.6).add(V(0, 0.25, 0)); } return { exposure: 1.08, dof: { focus: d, aperture: 0.004, maxblur: 0.01 } }; },
];
for (const [i, s] of [[0, 'DAY 11'], [2, 'DAY 3'], [5, 'DAY 10'], [6, 'DAY 11'], [8, '264 HOURS']]) { const [a, b] = BEATS[i]; LABELS.push([a + 0.15, b - 0.12, s, 84]); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T); r.retro = 1; return r; } }; } }));
window.__dbg = { BOY, CAM, scene, THREE };
