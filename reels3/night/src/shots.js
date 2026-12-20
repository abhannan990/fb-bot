// "His Phone Took a Photo Every Night at 3:07" — screen-story mystery (15 Dec reference format).
// ONE shared night bedroom (+ the PC desk for the Claude intro), one real MakeHuman teen, phone / laptop / monitor screens
// drawn as crisp canvas UIs, in-world "photos" rendered from the corner camera (with a flash) into those screens.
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
await loadCast([QS.get('boy') || 'real_teen', QS.get('man') || 'real_dad'], ['13_04', 'kimodo/sitphone', 'kimodo/scared']);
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
  const wallM = new THREE.MeshStandardMaterial({ color: 0x6a7488, roughness: 0.92 });
  const wall = (w, pos, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, ROOM.h), wallM); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; scene.add(m); return m; };
  // back wall with a window hole (built from 4 pieces)
  const bw = (w, h, x, y) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); m.position.set(x, y, ROOM.z0); m.receiveShadow = true; scene.add(m); };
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
  const ct = new THREE.CanvasTexture(c); ct.colorSpace = THREE.SRGBColorSpace;
  const city = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshBasicMaterial({ map: ct })); city.position.set(0.85, 1.4, ROOM.z0 - 1.6); scene.add(city);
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
  const pil = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.12, 0.36, 5, 0.06), new THREE.MeshStandardMaterial({ color: 0xdfe3ea, roughness: 0.95 })); pil.position.set(BED.x, 0.55, BED.z0 + 0.25); pil.rotation.x = -0.12; pil.castShadow = pil.receiveShadow = true; scene.add(pil);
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

// ======================= the PC corner for the Claude intro (separate small set behind the camera side) =======================
const PC = new THREE.Group(); PC.position.set(0, 0, 8); scene.add(PC);
const monitor = (() => {
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(4, 2.6), new THREE.MeshStandardMaterial({ color: 0x1d2433, roughness: 0.95 })); wall.position.set(0, 1.3, -0.9); PC.add(wall);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), pbr('laminate_floor_02', 2, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; PC.add(fl);
  const dk = prop('WoodenTable_01', [0, 0, -0.45], 0, 1.15); dk.scale.y = 1.15 * 1.3; PC.add(dk); dk.updateMatrixWorld(true); const top = new THREE.Box3().setFromObject(dk).max.y - 8 * 0 ;
  const g = new THREE.Group(); g.position.set(0, top, -0.62); PC.add(g);
  const stand = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.18, 0.05), new THREE.MeshStandardMaterial({ color: 0x222 })); stand.position.y = 0.09; g.add(stand);
  const fr = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.37, 0.03, 2, 0.008), new THREE.MeshStandardMaterial({ color: 0x111, roughness: 0.4 })); fr.position.y = 0.36; g.add(fr);
  const [c, x] = canvas(1600, 940); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.35), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.set(0, 0.36, 0.016); g.add(scr);
  const kb = new THREE.Mesh(new RoundedBoxGeometry(0.44, 0.02, 0.14, 2, 0.006), new THREE.MeshStandardMaterial({ color: 0x1b1b1f, roughness: 0.6 })); kb.position.set(0, top + 0.01, -0.32); PC.add(kb);
  const strip = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.003, 0.004), new THREE.MeshBasicMaterial({ color: 0x8a5cff })); strip.position.set(0, top + 0.002, -0.25); PC.add(strip);
  const L = new THREE.PointLight(0xc9d6ff, 1.2, 2.5, 2); L.position.set(0, top + 0.4, -0.35); PC.add(L);
  const warm = new THREE.PointLight(0xff9a5a, 0.6, 4, 2); warm.position.set(-1.2, 1.8, 0.4); PC.add(warm);
  return { c, x, t, top }; })();

// ======================= people =======================
const BOY = makeReal({ who: QS.get('boy') || 'real_teen', idle: [0.3, 0.35] }); scene.add(BOY.root);
const MAN = makeReal({ who: QS.get('man') || 'real_dad', clip: '13_04', idle: [3.8, 0.4] }); PC.add(MAN.root);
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

// ======================= in-world photos (rendered from a camera into a canvas) =======================
const PH_W = 540, PH_H = 720;
function snap(cfg) {   // cfg: {state(), cam:[pos], look:[pos], fov, flash}
  const R = window.__R; const rt = new THREE.WebGLRenderTarget(PH_W, PH_H, { samples: 4 }); rt.texture.colorSpace = THREE.SRGBColorSpace;
  cfg.state(); const c = new THREE.PerspectiveCamera(cfg.fov || 62, PH_W / PH_H, 0.05, 50); c.position.copy(cfg.cam); c.lookAt(cfg.look);
  const keep = [flash.intensity, flash.position.clone(), lamp.L.intensity, R.toneMappingExposure, phone.g.visible];
  flash.position.copy(cfg.cam); flash.intensity = cfg.flash ?? 6; lamp.set(cfg.lamp ?? 0.0); phone.g.visible = false; scene.updateMatrixWorld(true);
  R.setRenderTarget(rt); R.toneMappingExposure = 1.0; R.render(scene, c); R.setRenderTarget(null);
  const buf = new Uint8Array(PH_W * PH_H * 4); R.readRenderTargetPixels(rt, 0, 0, PH_W, PH_H, buf);
  flash.intensity = keep[0]; flash.position.copy(keep[1]); lamp.L.intensity = keep[2]; R.toneMappingExposure = keep[3]; phone.g.visible = keep[4];
  const [cv, x] = canvas(PH_W, PH_H); const im = x.createImageData(PH_W, PH_H); let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let y = 0; y < PH_H; y++) for (let xx = 0; xx < PH_W; xx++) { const i = ((PH_H - 1 - y) * PH_W + xx) * 4, o = (y * PH_W + xx) * 4, n = (rnd() - 0.5) * 26;   // flip + sensor grain
    const dx = (xx / PH_W - 0.5), dy = (y / PH_H - 0.5), v = 1 - 0.55 * (dx * dx + dy * dy) * 2.2;
    im.data[o] = buf[i] * v + n; im.data[o + 1] = buf[i + 1] * v + n; im.data[o + 2] = buf[i + 2] * v * 1.04 + n; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); return cv; }
const PHOTOS = {};
const corner = V(1.5, 1.7, 1.55);
function photos() { if (PHOTOS.far) return PHOTOS;
  PHOTOS.far = snap({ state: () => { boyLying(2.0); chairAt(0); }, cam: corner, look: V(BED.x + 0.1, 0.55, -1.1), fov: 58 });
  PHOTOS.close = snap({ state: () => { boyLying(2.0); chairAt(0); }, cam: V(-0.25, 1.35, -0.9), look: V(BED.x - 0.05, 0.62, -1.45), fov: 50 });
  PHOTOS.empty = snap({ state: () => { boyGone(); chairAt(1); }, cam: V(1.2, 1.6, 1.2), look: V(BED.x + 0.2, 0.45, -1.0), fov: 56 });
  PHOTOS.room = snap({ state: () => { boyLying(2.0); chairAt(0); }, cam: V(1.45, 1.12, -0.95), look: V(BED.x, 0.6, -0.9), fov: 70, flash: 0.4, lamp: 0.25 });
  PHOTOS.roomChair = snap({ state: () => { boyLying(2.0); chairAt(1); }, cam: V(1.45, 1.12, -0.95), look: V(BED.x, 0.6, -0.9), fov: 70, flash: 0.4, lamp: 0.25 });
  return PHOTOS; }

// ======================= phone UIs =======================
function rr(x, X, Y, w, h, r) { x.beginPath(); x.roundRect(X, Y, w, h, r); }
function statusBar(x, time, dark = true) { x.fillStyle = dark ? '#fff' : '#111'; x.font = `600 30px ${FONT}`; x.textAlign = 'left'; x.fillText(time, 54, 62); x.textAlign = 'right'; x.fillText('▂▄▆ 82%', 670, 62); x.textAlign = 'left'; }
function uiLock(x, time, opt = {}) {
  const g = x.createLinearGradient(0, 0, 0, 1520); g.addColorStop(0, '#1d2a4d'); g.addColorStop(1, '#0a0d18'); x.fillStyle = g; x.fillRect(0, 0, 720, 1520);
  statusBar(x, '', true); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `500 34px ${FONT}`; x.fillText(opt.date || 'Tuesday, 15 December', 360, 250);
  x.font = `700 190px ${FONT}`; x.fillText(time, 360, 440);
  if (opt.notif) { const a = opt.notifA ?? 1; x.globalAlpha = a; rr(x, 40, 560, 640, 150, 34); x.fillStyle = 'rgba(255,255,255,0.18)'; x.fill();
    x.fillStyle = '#fff'; x.textAlign = 'left'; x.font = `700 30px ${FONT}`; x.fillText('📷  Photos', 80, 615); x.font = `500 30px ${FONT}`; x.fillText(opt.notif, 80, 665);
    x.textAlign = 'right'; x.font = `500 26px ${FONT}`; x.fillText('now', 650, 615); x.globalAlpha = 1; }
  x.textAlign = 'center'; x.font = `500 26px ${FONT}`; x.fillStyle = 'rgba(255,255,255,0.6)'; x.fillText('Swipe up to open', 360, 1440); x.textAlign = 'left'; }
function uiGallery(x, P, opt = {}) {   // grid of the same photo; optional highlighted odd one
  x.fillStyle = '#000'; x.fillRect(0, 0, 720, 1520); statusBar(x, opt.time || '7:42');
  x.fillStyle = '#fff'; x.font = `800 58px ${FONT}`; x.fillText('Recents', 40, 170); x.font = `500 28px ${FONT}`; x.fillStyle = '#9aa'; x.fillText(opt.sub || '43 photos · 3:07 AM', 40, 215);
  const cw = 236, ch = 236, sy = 250 - (opt.scroll || 0);
  for (let i = 0; i < 18; i++) { const cx = 4 + (i % 3) * (cw + 2), cy = sy + Math.floor(i / 3) * (ch + 2); if (cy > 1520 || cy + ch < 230) continue;
    const img = opt.odd === i ? P[opt.oddImg] : P[opt.img || 'far']; x.save(); x.beginPath(); x.rect(cx, Math.max(cy, 230), cw, ch - Math.max(0, 230 - cy)); x.clip();
    const sc = Math.max(cw / img.width, ch / img.height); x.drawImage(img, cx + (cw - img.width * sc) / 2, cy + (ch - img.height * sc) / 2, img.width * sc, img.height * sc); x.restore();
    x.fillStyle = 'rgba(255,255,255,0.85)'; x.font = `600 20px ${FONT}`; x.fillText(opt.odd === i ? 'TONIGHT' : '3:07', cx + 10, cy + ch - 12);
    if (opt.odd === i && opt.glow) { x.lineWidth = 8; x.strokeStyle = `rgba(255,70,70,${opt.glow})`; x.strokeRect(cx + 4, cy + 4, cw - 8, ch - 8); } }
  x.fillStyle = 'rgba(20,20,22,0.92)'; x.fillRect(0, 1380, 720, 140); x.fillStyle = '#4da3ff'; x.font = `600 26px ${FONT}`; x.textAlign = 'center'; x.fillText('Library        For You        Albums', 360, 1450); x.textAlign = 'left'; }
function uiPhoto(x, img, opt = {}) {
  x.fillStyle = '#000'; x.fillRect(0, 0, 720, 1520); statusBar(x, opt.time || '7:43');
  const w = 720, h = w * img.height / img.width, y = (1520 - h) / 2 + 20; x.drawImage(img, 0, y, w, h);
  x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `700 32px ${FONT}`; x.fillText(opt.title || 'Today', 360, 150); x.font = `500 28px ${FONT}`; x.fillStyle = '#bbb'; x.fillText(opt.sub || '3:07 AM', 360, 192);
  if (opt.info) { const a = opt.info; x.globalAlpha = a; rr(x, 30, 1110, 660, 270, 30); x.fillStyle = 'rgba(30,30,34,0.96)'; x.fill(); x.textAlign = 'left';
    x.fillStyle = '#fff'; x.font = `700 34px ${FONT}`; x.fillText(opt.infoTitle || 'Tonight', 70, 1180); x.font = `600 56px ${FONT}`; x.fillStyle = '#ff5a5a'; x.fillText(opt.infoTime || '3:07 AM', 70, 1258);
    x.font = `500 28px ${FONT}`; x.fillStyle = '#aaa'; x.fillText(opt.infoSub || 'Camera · Back camera · Flash fired', 70, 1320); x.globalAlpha = 1; }
  x.textAlign = 'left'; }
// laptop: recording / playback UI
function uiLaptop(x, mode, P, opt = {}) {
  x.fillStyle = '#0d0f14'; x.fillRect(0, 0, 1280, 820);
  const img = P[opt.img || 'room']; x.drawImage(img, 0, (820 - 1280 * img.height / img.width) / 2 + 40, 1280, 1280 * img.height / img.width);
  x.fillStyle = 'rgba(0,0,0,0.55)'; x.fillRect(0, 0, 1280, 70); x.fillStyle = '#fff'; x.font = `600 30px ${FONT}`; x.fillText(mode === 'rec' ? 'Camera' : 'night_recording.mp4', 30, 46);
  if (mode === 'rec') { x.fillStyle = (opt.blink ?? 1) > 0.5 ? '#ff3030' : '#661010'; x.beginPath(); x.arc(1180, 36, 14, 0, 7); x.fill(); x.fillStyle = '#fff'; x.fillText('REC', 1080, 46); }
  x.fillStyle = 'rgba(0,0,0,0.6)'; x.fillRect(0, 740, 1280, 80); x.fillStyle = '#fff'; x.font = `700 44px ${FONT}`; x.fillText(opt.clock || '03:06:12', 40, 798);
  if (mode === 'play') { x.fillStyle = '#555'; x.fillRect(330, 775, 900, 8); x.fillStyle = '#ff3b3b'; x.fillRect(330, 775, 900 * (opt.prog || 0.6), 8); }
  if (opt.flash) { x.fillStyle = `rgba(255,255,255,${opt.flash})`; x.fillRect(0, 70, 1280, 670); } }
// monitor: chat with Claude
function uiChat(x, typed, reply) {   // dark theme, one centred column that fits a portrait close-up
  x.fillStyle = '#262624'; x.fillRect(0, 0, 1600, 940); x.fillStyle = '#1d1d1b'; x.fillRect(0, 0, 240, 940);
  x.fillStyle = '#d97757'; x.beginPath(); x.arc(690, 110, 24, 0, 7); x.fill(); x.fillStyle = '#f2f0e8'; x.font = `700 46px ${FONT}`; x.fillText('Claude', 730, 126);
  rr(x, 470, 200, 660, 300, 34); x.fillStyle = '#30302e'; x.fill(); x.strokeStyle = '#4a4945'; x.lineWidth = 3; x.stroke();
  x.fillStyle = '#f2f0e8'; x.font = `600 50px ${FONT}`; const lines = wrap(x, typed, 580); lines.slice(-4).forEach((l, i) => x.fillText(l, 505, 270 + i * 62));
  { const k = Math.min(lines.length, 4) - 1, w = x.measureText(lines[lines.length - 1] || '').width; x.fillRect(509 + w, 230 + k * 62, 4, 54); }
  if (reply) { x.fillStyle = '#d97757'; x.beginPath(); x.arc(500, 640, 18, 0, 7); x.fill(); x.fillStyle = '#e8e6dc'; x.font = `500 46px ${FONT}`; wrap(x, reply, 560).forEach((l, i) => x.fillText(l, 535, 656 + i * 58)); } }
function wrap(x, s, w) { const out = []; let cur = ''; for (const wd of s.split(' ')) { const t = cur ? cur + ' ' + wd : wd; if (x.measureText(t).width > w && cur) { out.push(cur); cur = wd; } else cur = t; } out.push(cur); return out; }

// ======================= photoreal close-ups (Z-Image Turbo stills) shown as a camera-locked card =======================
// slow push + drift + light flicker; the swipe/grade/grain post chain still runs on top, so they cut like the 3D shots
const AI = {}; for (const n of ['sleep', 'phone', 'turn', 'desk', 'stare']) { if (QS.has('noai')) break; try { const t = await TL.loadAsync(`./assets/ai/${n}.png`); t.colorSpace = THREE.SRGBColorSpace; AI[n] = t; } catch (e) {} }
// Wan 2.2 I2V clips of those stills (16 fps frame sequences, face checked stable) -> the card plays them
const AIV = {}; for (const [n, N] of [['sleep', 33], ['phone', 33], ['turn', 33]]) { if (QS.has('noai')) break; try { AIV[n] = []; for (let i = 1; i <= N; i++) { const t = await TL.loadAsync(`./assets/ai/${n}/f_${String(i).padStart(2, '0')}.jpg`); t.colorSpace = THREE.SRGBColorSpace; AIV[n].push(t); } } catch (e) { delete AIV[n]; } }
const card = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ toneMapped: false, depthTest: false, depthWrite: false }));
card.renderOrder = 999; card.frustumCulled = false; card.visible = false; scene.add(card);
function photoShot(name, t, T, o = {}) {   // o: z0/z1 zoom, x0/x1 y0/y1 pan (frame fractions), flick (light flicker amount), glow tint
  const k = smooth(t / T.dur), z = lerp(o.z0 ?? 1.0, o.z1 ?? 1.08, k);
  CAM.fov = 40; CAM.position.set(0, 40, 0); CAM.up.set(0, 1, 0); CAM.lookAt(0, 40, -1); CAM.updateProjectionMatrix();
  const d = 0.5, h = 2 * d * Math.tan(THREE.MathUtils.degToRad(20)), w = h * 720 / 1280;
  card.position.copy(CAM.position).add(V(lerp(o.x0 ?? 0, o.x1 ?? 0, k) * w, lerp(o.y0 ?? 0, o.y1 ?? 0, k) * h, -d)).add(hand(t, 0.25)); card.quaternion.copy(CAM.quaternion); card.scale.set(w * z, h * z, 1);
  card.material.map = (AIV[name] && !o.still) ? AIV[name][Math.min(AIV[name].length - 1, Math.floor(t * 16 * (o.speed ?? 1)))] : AI[name]; const fl = (1 - (o.flick || 0) * (0.5 + 0.5 * Math.sin(t * 23) * Math.sin(t * 7.3))) * (o.bright ?? 0.82); card.material.color.setRGB(fl * 0.86, fl * 0.92, fl * 1.05); card.material.needsUpdate = true; card.visible = true;   // night grade: cooler + darker
  return { exposure: 1.0, bloom: 0.25 }; }
// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 60);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);      // hand-held drift
function base(t, o = {}) {   // default night state each frame
  if (window.__R) photos(); card.visible = false; lamp.show(true); BOY.root.visible = false; deskChair.visible = false;
  tNow = t; lamp.set(o.lamp ?? 0.9); flash.intensity = 0; faceKey.intensity = 0; laptop.L.intensity = 0; phone.on(0); phone.tape.visible = !!o.tape; phone.fl.material.color.setScalar(1); chairAt(o.chair || 0);
  phone.g.visible = true; dust.rotation.y = t * 0.01; moon.intensity = (o.moon ?? 1.1) * 1.6; hemi.intensity = (o.hemi ?? 0.35) * 2.2; rim.intensity = o.rim ?? 1.2; }
function phoneOnStand(face = true) { phone.g.position.set(NS.x + 0.1, 0.505, NS.z + 0.05); phone.g.rotation.set(face ? -Math.PI / 2 : Math.PI / 2, 0, 0.3); }
function phoneInFront(dist = 0.24, tilt = 0.08, t = 0) { // POV: phone held in front of the camera
  const fwd = V(); CAM.getWorldDirection(fwd); phone.g.position.copy(CAM.position).addScaledVector(fwd, dist).add(hand(t, 1.5)); phone.g.quaternion.copy(CAM.quaternion); phone.g.rotateX(-tilt); phone.g.rotateZ(0.03); }
const scrW = () => laptop.scr.getWorldPosition(V());
const draw = (fn) => { fn(phone.x); phone.t.needsUpdate = true; };
const flashAt = (t, t0) => { const a = t - t0; return a < 0 ? 0 : a < 0.05 ? a / 0.05 : Math.exp(-(a - 0.05) * 10); };

// ======================= shots (one per voice beat, in story order) =======================
const BOYSEAT = V(BED.x + 0.42, 0, -0.55);   // sitting on the bed edge facing +x (toward the room)
const FN = [
  // 0 intro: guy at his PC types to Claude
  (t, T) => { base(t); MAN.root.visible = true; MAN.tick(t); MAN.root.position.set(0, 0, 0.05); MAN.root.rotation.y = Math.PI; MAN.root.position.set(0, 0, 0.12); MAN.setPose({ clip: '13_04', from: 3.8, speed: 0.4, seat: { ref: 4.0, y: 0.55 }, neck: [0.25, 0, 0] });
    face(MAN, { brow: 0.15, look: [0, -0.2], blink: t % 2.1 < 0.1 ? 1 : 0 });
    const msg = 'What if your phone took a photo of you every night... by itself?'; const n = Math.floor(clamp((t - 0.2) / 2.2) * msg.length);
    uiChat(monitor.x, msg.slice(0, n), t > 2.6 ? 'Okay. Here is that story...' : ''); monitor.t.needsUpdate = true;
    if (t < 1.5) shotCam(V(0.45, 1.25, 8 + 0.75).add(hand(t)), V(0.0, 1.0, 8 - 0.4), 38, 0.04);
    else { MAN.root.visible = false; shotCam(V(0.0, monitor.top + 0.37, 8 - 0.62 + 0.9 - (t - 1.5) * 0.08).add(hand(t)), V(0.0, monitor.top + 0.36, 8 - 0.62), 32, 0.0); }
    return { exposure: 1.1, bloom: 0.5 }; },
  // 1 phone on the nightstand wakes at 3:07 (lamp mesh hidden: it blew out the top of the frame)
  (t, T) => { base(t, { lamp: 0 }); lamp.show(false); boyLying(t); phoneOnStand(true); const wake = smooth(range(t, 0.25, 0.2)); phone.on(0.05 + wake);
    draw(x => uiLock(x, t < 0.9 ? '3:06' : '3:07'));
    shotCam(V(NS.x + 0.36, 0.86, NS.z + 0.34).lerp(V(NS.x + 0.28, 0.76, NS.z + 0.26), smooth(t / T.dur)), V(NS.x + 0.12, 0.5, NS.z + 0.08), 34, -0.06);
    return { exposure: 1.0, bloom: 0.8, dof: { focus: 0.4, aperture: 0.004, maxblur: 0.012 } }; },
  // 2 asleep (slow push on his face) -> FLASH -> the corner's view of him (where the photos come from)
  (t, T) => { base(t, { lamp: 0 }); boyLying(t); phoneOnStand(true); const ft = 1.3, f = flashAt(t, ft); flash.position.copy(corner); flash.intensity = f * 9;
    const h = BOY.B.Head.getWorldPosition(V());
    if (t < ft + 0.06) { if (AI.sleep) { const r = photoShot('sleep', t, { dur: ft + 0.06 }, { z0: 1.0, z1: 1.07, y0: 0.0, y1: 0.02, bright: 0.72 }); r.flash = f > 0.05 ? [255, 255, 255, (f * 0.6).toFixed(3)] : null; return r; }
      shotCam(L3(V(-0.25, 1.35, -0.9), V(-0.4, 1.15, -1.05), smooth(t / ft)).add(hand(t, 0.5)), V(BED.x + 0.02, 0.66, -1.47), 30, 0.0); }
    else shotCam(L3(corner.clone().add(V(-0.1, -0.05, -0.1)), corner.clone().add(V(-0.25, -0.12, -0.25)), smooth((t - ft) / 1.6)), V(BED.x + 0.1, 0.6, -1.2), 46, -0.03);
    return { exposure: 1.1, flash: f > 0.05 ? [255, 255, 255, (f * 0.6).toFixed(3)] : null, dof: t < ft ? { focus: 0.55, aperture: 0.003, maxblur: 0.01 } : null }; },
  // 3 sits on the bed edge, phone glow on his face
  (t, T) => { if (AI.phone) { base(t); return photoShot('phone', t, T, { z0: 1.02, z1: 1.1, x0: 0.02, x1: -0.01, flick: 0.06 }); } base(t, { lamp: 0.6, moon: 1.4 }); boySeated(t, BOYSEAT, Math.PI / 2, { clip: 'kimodo/sitphone', from: 1.5, speed: 0.8, ref: 1.5 }); face(BOY, { brow: 0.3, worry: 0.3, look: [0, -0.7], blink: t > 1.4 && t < 1.5 ? 1 : 0 });
    const hp = BOY.headPos(); phone.g.position.copy(hp).add(V(0.26, -0.3, 0.02)); phone.g.lookAt(hp); phone.on(1); draw(x => uiGallery(x, photos(), { time: '7:42' }));
    faceKey.position.copy(phone.g.position); faceKey.target.position.copy(hp); faceKey.intensity = 0.8;
    shotCam(hp.clone().add(V(0.95, 0.05, 0.55)).lerp(hp.clone().add(V(0.7, 0.02, 0.4)), smooth(t / T.dur)), hp.clone().add(V(0, -0.08, 0)), 32, 0.03);
    return { exposure: 1.05, dof: { focus: 0.85, aperture: 0.004, maxblur: 0.01 } }; },
  // 4 POV gallery: all the same photo
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos();
    shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.85, -0.45), 40); phoneInFront(0.2, 0.06, t); phone.on(1); draw(x => uiGallery(x, P, { scroll: smooth(t / T.dur) * 260 }));
    return { exposure: 1.0, dof: { focus: 0.2, aperture: 0.006, maxblur: 0.014 } }; },
  // 5 the photo itself, full screen
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos();
    shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.9, -0.45), 40); phoneInFront(0.155 - smooth(t / T.dur) * 0.02, 0.0, t); phone.on(1); draw(x => uiPhoto(x, P.far, {}));
    return { exposure: 1.0, dof: { focus: 0.15, aperture: 0.006, maxblur: 0.014 } }; },
  // 6 he slowly turns his head toward the corner (3/4 front, face lit by the phone) -> his POV of the dark corner
  (t, T) => { base(t, { lamp: 0.6 }); const k = smooth(range(t, 0.2, 1.0));
    if (t < 1.5 && AI.turn) return photoShot('turn', t, { dur: 1.5 }, { z0: 1.0, z1: 1.09, x0: -0.02, x1: 0.02 });
    if (t < 1.5) { boySeated(t, BOYSEAT, Math.PI / 2, { from: 4.6, neck: [-0.3 + 0.3 * k, -0.9 * k, 0], head: [0, -0.6 * k, 0] }); face(BOY, { wide: 0.35 * k, brow: 0.45 * k, worry: 0.3, look: [-0.8 * k, 0] }); phone.g.visible = false;
      const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(0.3, -0.35, 0.05)); faceKey.target.position.copy(hp); faceKey.intensity = 0.7;
      shotCam(hp.clone().add(V(0.62, 0.0, -0.32)).add(hand(t)), hp.clone().add(V(0, -0.03, 0.03)), 30, 0.03); return { exposure: 1.05, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.01 } }; }
    boyGone(); const q = smooth((t - 1.5) / (T.dur - 1.5)); shotCam(L3(V(-0.4, 1.12, -0.45), V(-0.1, 1.1, -0.15), q).add(hand(t, 1.5)), V(1.45, 0.75, 1.3), 36, 0.02);
    return { exposure: 1.2 }; },
  // 7 slow push into the dark corner
  (t, T) => { base(t, { lamp: 0.5, moon: 1.6, rim: 2.2 }); boyGone(); const k = smooth(t / T.dur);
    shotCam(L3(V(-0.2, 1.3, -0.2), V(0.6, 1.2, 0.5), k), V(1.45, 0.75, 1.3), 38, 0.02 * Math.sin(t)); return { exposure: 1.25 }; },
  // 8 the old chair in the moonbeam, low angle, slow push, dust drifting
  (t, T) => { base(t, { lamp: 0.4, moon: 1.9, rim: 2.6 }); boyGone(); const q = smooth(t / T.dur);
    shotCam(L3(V(0.35, 0.42, 0.2), V(0.6, 0.45, 0.48), q), V(1.45, 0.62, 1.35), 34, 0.03); return { exposure: 1.35, dof: { focus: 1.2, aperture: 0.002, maxblur: 0.008 } }; },
  // 9 tape over the camera (phone face down on the nightstand)
  (t, T) => { base(t, { lamp: 0.8, tape: 1 }); lamp.show(false); boyLying(t); phoneOnStand(false);
    shotCam(V(NS.x + 0.34, 0.86, NS.z + 0.3).lerp(V(NS.x + 0.24, 0.74, NS.z + 0.2), smooth(t / T.dur)), V(NS.x + 0.08, 0.505, NS.z + 0.05), 32, 0.1);
    return { exposure: 1.1, dof: { focus: 0.16, aperture: 0.005, maxblur: 0.012 } }; },
  // 10 3:07 — flash fires anyway (wide)
  (t, T) => { base(t, { lamp: 0, tape: 1 }); boyLying(t); phoneOnStand(false); const f = flashAt(t, 0.7); flash.position.copy(corner); flash.intensity = f * 9;
    shotCam(V(0.6, 1.7, 1.2), V(BED.x, 0.5, -1.0), 44, -0.05); return { exposure: 1.0, flash: f > 0.05 ? [255, 255, 255, (f * 0.5).toFixed(3)] : null }; },
  // 11 lock screen: new photo notification
  (t, T) => { base(t, { lamp: 0 }); boyGone(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.85, -0.45), 40); phoneInFront(0.2, 0.05, t); phone.on(1);
    draw(x => uiLock(x, '3:08', { notif: 'New photo added · Recents', notifA: smooth(range(t, 0.25, 0.25)) })); return { exposure: 1.0, bloom: 0.5 }; },
  // 12 this time... closer
  (t, T) => { base(t, { lamp: 0 }); boyGone(); const P = photos(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.9, -0.45), 40);
    phoneInFront(0.17 - smooth(t / T.dur) * 0.035, 0.0, t); phone.on(1); draw(x => uiPhoto(x, P.close, { sub: '3:07 AM' })); return { exposure: 1.0 }; },
  // 13 laptop set to record
  (t, T) => { base(t, { lamp: 0.3 }); boyLying(t); const P = photos(); laptop.L.intensity = 0.8; uiLaptop(laptop.x, 'rec', P, { blink: (t * 2) % 1, clock: '23:58:41' }); laptop.t.needsUpdate = true;
    { const s = scrW(); shotCam(s.clone().add(V(-0.8, 0.25, 0.5)).lerp(s.clone().add(V(-0.55, 0.15, 0.25)), smooth(t / T.dur)), s.clone().add(V(0, -0.03, 0)), 34, 0.05); } return { exposure: 1.0, bloom: 0.5, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.01 } }; },
  // 14 morning: he presses play (seated at the desk, face lit by the screen)
  (t, T) => { if (AI.desk) { base(t); return photoShot('desk', t, T, { z0: 1.0, z1: 1.08, bright: 0.85 }); } base(t, { lamp: 0.2, moon: 1.6, hemi: 0.5 }); const P = photos(); deskChair.visible = true; boySeated(t, V(0.98, 0, -0.95), Math.PI / 2, { from: 5.0, neck: [0.2, 0, 0], seatY: 0.47 });
    face(BOY, { brow: 0.3, look: [0, -0.1], blink: t > 1.2 && t < 1.3 ? 1 : 0 });
    laptop.L.intensity = 0.25; uiLaptop(laptop.x, 'play', P, { clock: '00:00:00', prog: 0.02 }); laptop.t.needsUpdate = true;
    const hp = BOY.headPos(), sc = scrW(); faceKey.intensity = 0;
    shotCam(hp.clone().add(V(-0.4, 0.3, -0.42)).lerp(hp.clone().add(V(-0.3, 0.22, -0.3)), smooth(t / T.dur)), sc.clone().lerp(hp, 0.25), 34, 0.03); return { exposure: 1.0, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.01 } }; },
  // 15 playback 03:06 nothing (over his shoulder at the desk)
  (t, T) => { base(t, { lamp: 0.2, moon: 1.4 }); const P = photos(); deskChair.visible = true; boySeated(t, V(0.98, 0, -0.95), Math.PI / 2, { from: 5.3, neck: [0.25, 0, 0], seatY: 0.47 });
    laptop.L.intensity = 0.3; uiLaptop(laptop.x, 'play', P, { clock: '03:06:' + String(40 + Math.floor(t * 8)).padStart(2, '0'), prog: 0.62 + t * 0.01 }); laptop.t.needsUpdate = true;
    const hp = BOY.headPos(), sc = scrW(); shotCam(hp.clone().add(V(-0.62, 0.16, 0.42)).lerp(hp.clone().add(V(-0.5, 0.12, 0.34)), smooth(t / T.dur)), sc.clone().lerp(hp, 0.35), 38, -0.02); return { exposure: 1.05, bloom: 0.4, dof: { focus: 0.6, aperture: 0.003, maxblur: 0.01 } }; },
  // 16 playback 03:07 flash
  (t, T) => { base(t, { lamp: 0.2 }); boyGone(); const P = photos(); const f = flashAt(t, 0.35); laptop.L.intensity = 1 + f * 3;
    uiLaptop(laptop.x, 'play', P, { clock: '03:07:00', prog: 0.66, flash: f }); laptop.t.needsUpdate = true; { const s = scrW(); shotCam(s.clone().add(V(-0.55, 0.05, 0.02)).add(hand(t, 2)), s, 32); } return { exposure: 1.0, bloom: 0.6 }; },
  // 17 playback: the chair is facing his bed
  (t, T) => { base(t, { lamp: 0.2 }); boyGone(); const P = photos(); laptop.L.intensity = 1; uiLaptop(laptop.x, 'play', P, { img: 'roomChair', clock: '03:07:02', prog: 0.67 }); laptop.t.needsUpdate = true;
    { const s = scrW(); shotCam(s.clone().add(V(-0.66 + smooth(t / T.dur) * 0.16, 0.04, 0.0)), s.clone().add(V(0, 0.0, -0.02)), 30); } return { exposure: 1.0, bloom: 0.4 }; },
  // 18 he opens his photos one last time (POV scroll)
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.85, -0.45), 40); phoneInFront(0.2, 0.06, t); phone.on(1);
    draw(x => uiGallery(x, P, { scroll: 260 - smooth(t / T.dur) * 260, time: '3:04', sub: '44 photos' })); return { exposure: 1.0 }; },
  // 19 one he'd never seen (odd thumbnail glows)
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.85, -0.45), 40); phoneInFront(0.2 - smooth(t / T.dur) * 0.04, 0.06, t); phone.on(1);
    draw(x => uiGallery(x, P, { odd: 1, oddImg: 'empty', glow: 0.5 + 0.5 * Math.sin(t * 9), time: '3:04', sub: '44 photos' })); return { exposure: 1.0 }; },
  // 20 dated tonight 3:07
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t)), V(0.6, 0.9, -0.45), 40); phoneInFront(0.165, 0.0, t); phone.on(1);
    draw(x => uiPhoto(x, P.empty, { title: 'Tonight', sub: '3:07 AM', info: smooth(range(t, 0.2, 0.3)) })); return { exposure: 1.0 }; },
  // 21 it's 3:05 now (POV: lock screen, the hand shakes)
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t, 2.5)), V(0.6, 0.8, -0.45), 40); phoneInFront(0.2 - smooth(t / T.dur) * 0.03, 0.05, t); phone.on(1);
    draw(x => uiLock(x, '3:05')); return { exposure: 1.0 }; },
  // 22 the photo: his bed is empty
  (t, T) => { base(t, { lamp: 0.6 }); boyGone(); const P = photos(); shotCam(V(-0.4, 1.05, -0.5).add(hand(t, 2)), V(0.6, 0.9, -0.45), 40); phoneInFront(0.15 - smooth(t / T.dur) * 0.03, 0.0, t); phone.on(1);
    draw(x => uiPhoto(x, P.empty, { title: 'Tonight', sub: '3:07 AM' })); return { exposure: 1.0 }; },
  // 23 end: he stares at the corner, the lamp flickers out... the phone on the nightstand lights up 3:07 (loops to the start)
  (t, T) => { const off = t > 1.0 ? (t < 1.5 ? (Math.sin(t * 47) > 0.2 ? 0.7 : 0.05) : 0) : 0.8;
    base(t, { lamp: off }); const k = smooth(range(t, 0.1, 0.7));
    if (t < 1.9 && !AI.stare && AI.turn) return photoShot('turn', t, { dur: 1.9 }, { still: 1, z0: 1.35, z1: 1.55, x0: 0.06, x1: 0.08, y0: -0.12, y1: -0.14, flick: t > 1.0 && t < 1.5 ? 0.6 : 0, bright: t > 1.5 ? 0.3 : 0.78 });
    if (t < 1.9 && AI.stare) return photoShot('stare', t, { dur: 1.9 }, { z0: 1.0, z1: 1.12, flick: t > 1.0 && t < 1.5 ? 0.6 : 0, bright: t > 1.5 ? 0.35 : 0.8 });
    if (t < 1.9) { boySeated(t, BOYSEAT, Math.PI / 2, { from: 5.8, neck: [0.0, -0.8 * k, 0], head: [0, -0.55 * k, 0] }); face(BOY, { wide: 0.5 * k, brow: 0.7 * k, worry: 0.5, look: [-0.7 * k, 0] }); phone.g.visible = false;
      const hp = BOY.headPos(); faceKey.position.copy(hp).add(V(-0.4, 0.1, -0.5)); faceKey.target.position.copy(hp); faceKey.intensity = 0.25 + off * 0.8;
      shotCam(hp.clone().add(V(0.6, 0.02, 0.25)).lerp(hp.clone().add(V(0.45, 0.0, 0.18)), smooth(t / 1.9)), hp, 30, 0.04); return { exposure: 1.05, dof: { focus: 0.55, aperture: 0.003, maxblur: 0.01 } }; }
    lamp.show(false); boyGone(); phoneOnStand(true); const w = smooth(range(t, 2.1, 0.15)); phone.on(0.05 + w); draw(x => uiLock(x, '3:07'));
    shotCam(V(NS.x + 0.32, 0.8, NS.z + 0.3).lerp(V(NS.x + 0.24, 0.7, NS.z + 0.22), smooth((t - 1.9) / (T.dur - 1.9))), V(NS.x + 0.12, 0.5, NS.z + 0.08), 34, -0.06);
    return { exposure: 1.0, bloom: 0.6 }; },
];
// beat order from the script: first beat is the Claude intro, then story beats 0..22
const ORDER = [0, ...Array.from({ length: 23 }, (_, i) => i + 1)];
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[ORDER[i]](lt, T); } }; } }));
window.__dbg = { card, AI, BOY, MAN, laptop, deskTop, CAM, monitor, chair, phone, THREE };
