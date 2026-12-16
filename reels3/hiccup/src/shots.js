// "He Hiccupped for 68 Years" (What If): Charles Osborne, Nebraska farmer, 1922-1990 (Guinness World Records, Wikipedia).
// BRIGHT look: sunny farmhouse kitchen (wood, gingham, fields in the window), barnyard in full sun, real-anatomy X-ray chest
// (BodyParts3D ribs/lungs/diaphragm/trachea, CC BY-SA). Real MakeHuman farmer (grey hair, plaid shirt), Kimodo mocap only.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { loadCast, makeReal } from './realperson.js';
import { BEATS, CAPS, WORD } from './timing.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const range = (t, a, d) => clamp((t - a) / d);
const L3 = (a, b, t) => a.clone().lerp(b, t);
const back = t => { t = clamp(t); const s = 1.7; return 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2); };
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [];

const gl = new GLTFLoader();
const PH = {};
for (const n of ['WoodenChair_01', 'WoodenTable_01', 'wooden_bookshelf_worn', 'ceramic_vase_03', 'wooden_bowl_01', 'mantel_clock_01', 'wooden_crate_01', 'painted_wooden_bench'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/hc_hiccup', 'kimodo/hc_fall', 'kimodo/hc_read', 'kimodo/hc_relief', 'kimodo/explain', 'kimodo/kn_look', '13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_grandpa'], okClips);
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
let s0 = 5; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;

const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0x9fd0f5);

// ======================= 1. farmhouse kitchen (sunny) =======================
const K = new THREE.Group(); scene.add(K);
const ROOM = { x0: -2.0, x1: 2.0, z0: -1.8, z1: 2.0, h: 2.6 };
{ const plank = new THREE.MeshStandardMaterial({ color: 0xf2e4c4, roughness: 0.85, normalMap: tex('./assets/ph/tex/fine_grained_wood/nor_gl.jpg', 1.5) });
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.8), pbr('wood_floor_deck', 2.5, { roughness: 0.6, color: 0xc89a6a })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0.1); fl.receiveShadow = true; K.add(fl);
  const wall = (w, h, pos, ry, m = plank) => { const ms = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); ms.position.set(...pos); ms.rotation.y = ry; ms.receiveShadow = true; K.add(ms); return ms; };
  wall(2.2, ROOM.h, [-0.9, ROOM.h / 2, ROOM.z0], 0); wall(0.4, ROOM.h, [1.8, ROOM.h / 2, ROOM.z0], 0); wall(1.4, 0.9, [0.9, 0.45, ROOM.z0], 0); wall(1.4, 0.35, [0.9, 2.425, ROOM.z0], 0);
  wall(3.8, ROOM.h, [ROOM.x0, ROOM.h / 2, 0.1], Math.PI / 2); wall(3.8, ROOM.h, [ROOM.x1, ROOM.h / 2, 0.1], -Math.PI / 2); wall(4, ROOM.h, [0, ROOM.h / 2, ROOM.z1], Math.PI);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.8), std(0xf3ead8, { roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, ROOM.h, 0.1); K.add(ce);
  for (let i = -1; i <= 1; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(4, 0.12, 0.14), pbr('oak_veneer_01', 1, { color: 0x8a6440 })); b.position.set(0, ROOM.h - 0.07, i * 1.1); K.add(b); }
  // fields + red barn + blue sky outside the window
  const [c, x] = canvas(1024, 768); let g = x.createLinearGradient(0, 0, 0, 430); g.addColorStop(0, '#4f9fe8'); g.addColorStop(1, '#cfe9fb'); x.fillStyle = g; x.fillRect(0, 0, 1024, 430);
  for (let i = 0; i < 6; i++) { const cx = rnd() * 1024, cy = 60 + rnd() * 160; x.fillStyle = 'rgba(255,255,255,0.92)'; for (let k = 0; k < 6; k++) { x.beginPath(); x.arc(cx + k * 28, cy + Math.sin(k) * 10, 28 + rnd() * 16, 0, 7); x.fill(); } }
  g = x.createLinearGradient(0, 430, 0, 768); g.addColorStop(0, '#d9b65a'); g.addColorStop(1, '#a98a38'); x.fillStyle = g; x.fillRect(0, 430, 1024, 338);
  x.strokeStyle = 'rgba(120,90,30,0.35)'; x.lineWidth = 3; for (let i = 0; i < 40; i++) { x.beginPath(); x.moveTo(512 + (i - 20) * 8, 440); x.lineTo(512 + (i - 20) * 60, 768); x.stroke(); }
  x.fillStyle = '#a3302a'; x.fillRect(640, 300, 220, 150); x.beginPath(); x.moveTo(620, 300); x.lineTo(750, 210); x.lineTo(880, 300); x.fill(); x.fillStyle = '#f3efe6'; x.fillRect(720, 370, 60, 80); x.fillStyle = '#7a1f1a'; x.fillRect(726, 376, 48, 74);
  x.fillStyle = '#c9c9c4'; x.fillRect(560, 250, 40, 200); x.beginPath(); x.arc(580, 250, 22, 0, 7); x.fill();
  const out = new THREE.Mesh(new THREE.PlaneGeometry(5, 3.6), new THREE.MeshBasicMaterial({ map: tx(c) })); out.position.set(0.9, 1.5, ROOM.z0 - 1.8); K.add(out);
  const fm = std(0xf6f1e6, { roughness: 0.4 });
  for (const [w, h, px, py] of [[1.46, 0.06, 0.9, 0.9], [1.46, 0.06, 0.9, 2.25], [0.06, 1.4, 0.2, 1.575], [0.06, 1.4, 1.6, 1.575], [0.035, 1.35, 0.9, 1.575], [1.4, 0.035, 0.9, 1.575]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), fm); m.position.set(px, py, ROOM.z0); K.add(m); }
  // gingham curtains
  const [gc, gx] = canvas(256, 256); gx.fillStyle = '#fff'; gx.fillRect(0, 0, 256, 256); gx.fillStyle = 'rgba(200,60,60,0.22)'; for (let i = 0; i < 8; i++) { gx.fillRect(i * 32, 0, 16, 256); gx.fillRect(0, i * 32, 256, 16); }
  const gt = tx(gc); gt.wrapS = gt.wrapT = THREE.RepeatWrapping; gt.repeat.set(3, 6);
  for (const cx of [0.08, 1.72]) { const geo = new THREE.PlaneGeometry(0.36, 1.5, 30, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 50) * 0.02); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: gt, roughness: 0.9, side: THREE.DoubleSide })); m.position.set(cx, 1.55, ROOM.z0 + 0.07); K.add(m); }
  // wall calendar (year shown live)
}
const cal = (() => { const [c, x] = canvas(400, 560); const t = tx(c); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.5), new THREE.MeshStandardMaterial({ map: t, roughness: 0.8 })); m.position.set(ROOM.x0 + 0.012, 1.6, -0.35); m.rotation.y = Math.PI / 2; K.add(m);
  return { set(y) { x.fillStyle = '#fbf6ea'; x.fillRect(0, 0, 400, 560); x.fillStyle = '#b3332a'; x.fillRect(0, 0, 400, 150); x.fillStyle = '#fff'; x.font = `900 120px ${FONT}`; x.textAlign = 'center'; x.fillText(String(y), 200, 125);
    x.fillStyle = '#333'; x.font = `600 30px ${FONT}`; for (let r = 0; r < 5; r++) for (let k = 0; k < 7; k++) if (r * 7 + k < 31) x.fillText(String(r * 7 + k + 1).padStart(2, ' '), 40 + k * 53, 220 + r * 70); t.needsUpdate = true; } }; })();
cal.set(1922);
const table = prop('WoodenTable_01', [0.2, 0, 0.35], 0, 1); table.scale.set(1.3, 1.36, 1.1); K.add(table);
const tableTop = new THREE.Box3().setFromObject(table).max.y;
{ const [c, x] = canvas(256, 256); x.fillStyle = '#fff'; x.fillRect(0, 0, 256, 256); x.fillStyle = 'rgba(40,90,190,0.5)'; for (let i = 0; i < 8; i++) { x.fillRect(i * 32, 0, 16, 256); x.fillRect(0, i * 32, 256, 16); }
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 3);
  const cloth = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.01, 0.95), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 })); cloth.position.set(0.2, tableTop + 0.004, 0.35); cloth.receiveShadow = true; K.add(cloth); }
K.add(prop('WoodenChair_01', [0.95, 0, 0.35], -Math.PI / 2, 1));
K.add(prop('wooden_bowl_01', [0.0, tableTop + 0.01, 0.2], 0, 1));
K.add(prop('mantel_clock_01', [-1.5, 1.2, 1.6], Math.PI, 1));
K.add(prop('wooden_bookshelf_worn', [-1.7, 0, 1.3], Math.PI / 2, 1));
// letters: a pile on the table + falling ones
const letters = (() => { const g = new THREE.Group(); K.add(g); const mats = [];
  for (let i = 0; i < 4; i++) { const [c, x] = canvas(256, 160); x.fillStyle = ['#f6eedb', '#efe4c8', '#fbf7ee', '#e9dcc0'][i]; x.fillRect(0, 0, 256, 160); x.strokeStyle = 'rgba(0,0,0,0.25)'; x.lineWidth = 3; x.strokeRect(2, 2, 252, 156);
    x.fillStyle = ['#b3332a', '#2a5bb3', '#2a8a4a', '#8a2ab3'][i]; x.fillRect(196, 14, 44, 50); x.fillStyle = '#333'; x.font = `italic 22px Georgia, serif`; x.fillText('Mr. C. Osborne', 40, 96); x.fillText('Anthon, Iowa', 60, 126); mats.push(new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.85, side: THREE.DoubleSide })); }
  const N = 70, list = [];
  for (let i = 0; i < N; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.1), mats[i % 4]); m.castShadow = true; g.add(m);
    list.push({ m, x: 0.2 + (rnd() - 0.5) * 1.0, z: 0.35 + (rnd() - 0.5) * 0.7, d: rnd() * 1.6, sp: 0.6 + rnd() * 0.5, r: rnd() * 6, k: i }); }
  return { set(t, on) { g.visible = on; for (const L of list) { const ft = clamp((t - L.d) * L.sp * 1.6); const y = lerp(2.3, tableTop + 0.008 + (L.k % 12) * 0.003, smooth(ft));
    L.m.position.set(L.x + Math.sin(t * 2 + L.r) * 0.06 * (1 - ft), y, L.z); L.m.rotation.set(-Math.PI / 2 + (1 - ft) * Math.sin(t * 3 + L.r) * 0.9, 0, L.r + (1 - ft) * t); L.m.visible = t > L.d; } } }; })();
const sun = new THREE.DirectionalLight(0xfff0d0, 3.4); sun.position.set(2.4, 4.0, -4.5); sun.target.position.set(-0.3, 0.7, 0.5); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 14 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; K.add(sun, sun.target);
K.add(new THREE.HemisphereLight(0xeaf4ff, 0xd8b890, 2.0));
const kfill = new THREE.PointLight(0xfff0dc, 2.2, 7, 1.4); kfill.position.set(0.6, 2.3, 1.5); K.add(kfill);
const dust = (() => { const N = 400, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) { p[i * 3] = -1.6 + rnd() * 3.2; p[i * 3 + 1] = 0.2 + rnd() * 2.2; p[i * 3 + 2] = -1.6 + rnd() * 3.2; } g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.01, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.6, depthWrite: false, color: 0xfff1d0 })); K.add(m); return m; })();

// ======================= 2. barnyard in full sun (far right) =======================
const BO = V(30, 0, 0);
const barn = new THREE.Group(); barn.position.copy(BO); scene.add(barn);
{ const gnd = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), pbr('dry_ground_01', 8, { roughness: 0.95, color: 0xd8c4a0 })); gnd.rotation.x = -Math.PI / 2; gnd.receiveShadow = true; barn.add(gnd);
  const red = pbr('fine_grained_wood', 2, { color: 0xe0645a, roughness: 0.8 });
  const wallB = new THREE.Mesh(new THREE.BoxGeometry(8, 4.2, 0.2), red); wallB.position.set(0, 2.1, -3.0); wallB.receiveShadow = true; barn.add(wallB);
  const trim = std(0xf2eee4, { roughness: 0.6 }); for (const [w, h, x, y] of [[2.4, 0.12, 0, 3.0], [0.12, 3.0, -1.2, 1.5], [0.12, 3.0, 1.2, 1.5]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), trim); m.position.set(x, y, -2.88); barn.add(m); }
  const door = new THREE.Mesh(new THREE.PlaneGeometry(2.28, 2.94), new THREE.MeshStandardMaterial({ map: (() => { const [c, x] = canvas(256, 256); x.fillStyle = '#8a6440'; x.fillRect(0, 0, 256, 256); x.strokeStyle = 'rgba(60,40,20,0.5)'; x.lineWidth = 4; for (let i = 0; i < 256; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 256); x.stroke(); } x.strokeStyle = '#f2eee4'; x.lineWidth = 10; x.beginPath(); x.moveTo(0, 0); x.lineTo(256, 256); x.moveTo(256, 0); x.lineTo(0, 256); x.stroke(); return tx(c); })(), roughness: 1 })); door.position.set(0, 1.47, -2.89); door.receiveShadow = true; barn.add(door);
  for (const [x, z, r] of [[-1.9, -1.9, 0.2], [2.0, -2.1, -0.3], [-2.6, -0.6, 0.6]]) { const [c, xx] = canvas(256, 256); xx.fillStyle = '#d9b65a'; xx.fillRect(0, 0, 256, 256); xx.strokeStyle = 'rgba(140,100,30,0.6)'; xx.lineWidth = 2; for (let i = 0; i < 160; i++) { xx.beginPath(); const a = rnd() * 256, b = rnd() * 256; xx.moveTo(a, b); xx.lineTo(a + (rnd() - 0.5) * 60, b + (rnd() - 0.5) * 20); xx.stroke(); }
    const hb = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.5, 0.55, 3, 0.08), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.95 })); hb.position.set(x, 0.25, z); hb.rotation.y = r; hb.castShadow = hb.receiveShadow = true; barn.add(hb); }
  const fenceM = pbr('oak_veneer_01', 1, { color: 0x9a7a5a }); for (let i = -6; i <= 6; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.1, 0.1), fenceM); p.position.set(i * 0.9, 0.55, 2.6); barn.add(p); }
  for (const y of [0.45, 0.9]) { const r = new THREE.Mesh(new THREE.BoxGeometry(11, 0.08, 0.05), fenceM); r.position.set(0, y, 2.6); barn.add(r); }
  const sky = new THREE.Mesh(new THREE.SphereGeometry(25, 32, 16), new THREE.MeshBasicMaterial({ color: 0x8fc6f2, side: THREE.BackSide })); barn.add(sky);
  const s = new THREE.DirectionalLight(0xfff2d8, 3.6); scene.userData.barnSun = s; s.position.set(3, 6, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 20 }); barn.add(s, s.target);
  barn.add(new THREE.HemisphereLight(0xdfeeff, 0xb89a70, 1.4));
  barn.add(prop('wooden_crate_01', [1.3, 0, -1.6], 0.3, 1)); }
const puff = (() => { const N = 160, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3), d = []; for (let i = 0; i < N; i++) d.push(V(rnd() - 0.5, rnd() * 0.6, rnd() - 0.5).normalize());
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.1, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0, depthWrite: false, color: 0xd9c4a0 })); scene.add(m);
  return { set(at, k) { m.material.opacity = k > 0 && k < 1 ? 0.6 * (1 - k) : 0; m.material.size = 0.07; for (let i = 0; i < N; i++) { const r = 0.25 + k * 1.5 * (0.5 + (i % 7) / 7); p[i * 3] = at.x + d[i].x * r; p[i * 3 + 1] = at.y + d[i].y * r * 0.6; p[i * 3 + 2] = at.z + d[i].z * r; } g.attributes.position.needsUpdate = true; } }; })();

// ======================= the 350 lb hog (procedural, smooth, real proportions ~1.5 m long) =======================
const HOG = (() => { const g = new THREE.Group(); scene.add(g);
  const [c, x] = canvas(512, 256); x.fillStyle = '#d4a898'; x.fillRect(0, 0, 512, 256); for (let i = 0; i < 900; i++) { x.strokeStyle = `rgba(90,60,50,${0.05 + rnd() * 0.07})`; x.lineWidth = 1; const a = rnd() * 512, b = rnd() * 256; x.beginPath(); x.moveTo(a, b); x.lineTo(a + 3 + rnd() * 6, b + (rnd() - 0.5) * 2); x.stroke(); }
  for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(${150 + rnd() * 60},${80 + rnd() * 40},${70 + rnd() * 30},${0.05 + rnd() * 0.08})`; x.fillRect(rnd() * 512, rnd() * 256, 2 + rnd() * 5, 1 + rnd() * 3); }
  for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(120,90,60,${0.05 + rnd() * 0.1})`; x.beginPath(); x.ellipse(rnd() * 512, 170 + rnd() * 86, 10 + rnd() * 30, 5 + rnd() * 12, 0, 0, 7); x.fill(); }
  const bumpT = tx(c); const skin = new THREE.MeshStandardMaterial({ map: tx(c), bumpMap: bumpT, bumpScale: 1.5, roughness: 0.8, color: 0xf0e0d8 });
  const dark = std(0x3a2a24, { roughness: 0.5 }), snoutM = std(0xd8867a, { roughness: 0.55 });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.5, 48, 32), skin);   // barrel body, flatter back + rounder belly
  { const p = body.geometry.attributes.position; for (let i = 0; i < p.count; i++) { let X = p.getX(i), Y = p.getY(i), Z = p.getZ(i); X *= 1.45; Y *= Y > 0 ? 0.74 : 0.9; Z *= 0.8; const fr = Math.max(0, X / 0.72); Y *= 1 - 0.12 * fr; Z *= 1 - 0.12 * fr; if (Y < -0.2) Y -= 0.04 * Math.cos(X * 2); p.setXYZ(i, X, Y, Z); } body.geometry.computeVertexNormals(); }
  g.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.25, 40, 24), skin); head.scale.set(1.35, 0.95, 0.9); head.position.set(0.66, 0.05, 0); g.add(head);
  const snout = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.16, 0.3, 32), skin); snout.rotation.z = -Math.PI / 2; snout.position.set(0.95, -0.01, 0); g.add(snout);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.03, 32), snoutM); disc.rotation.z = -Math.PI / 2; disc.position.set(1.105, -0.01, 0); g.add(disc);
  for (const z of [0.035, -0.035]) { const n = new THREE.Mesh(new THREE.SphereGeometry(0.018, 12, 8), dark); n.scale.set(0.4, 1.3, 1); n.position.set(1.12, -0.01, z); g.add(n);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), std(0x1a1210, { roughness: 0.2 })); e.position.set(0.83, 0.12, z * 3.1); g.add(e);
    const earG = new THREE.SphereGeometry(0.13, 24, 12); earG.scale(1.0, 0.18, 0.75); const ear = new THREE.Mesh(earG, skin); ear.position.set(0.7, 0.24, z * 3.4); ear.rotation.set(z > 0 ? -0.35 : 0.35, 0, -0.9); g.add(ear); }
  const legs = []; for (const [lx, lz] of [[0.45, 0.2], [0.45, -0.2], [-0.45, 0.2], [-0.45, -0.2]]) { const L = new THREE.Group(); L.position.set(lx, -0.28, lz); g.add(L);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.055, 0.32, 20), skin); l.position.y = -0.16; L.add(l); const hf = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.06, 0.07, 16), dark); hf.position.y = -0.34; L.add(hf); legs.push(L); }
  { const pts = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * Math.PI * 3.2; pts.push(V(-0.74 - i * 0.003, 0.12 + Math.sin(a) * 0.035, Math.cos(a) * 0.035)); }
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.011, 8), skin)); }
  // rope sling: two bands round the belly + ropes up to the hoist beam (out of frame)
  const ropeM = std(0xc8a36a, { roughness: 0.95 });
  for (const bx of [0.3, -0.3]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.43, 0.018, 8, 48), ropeM); b.rotation.y = Math.PI / 2; b.position.x = bx; b.scale.set(1, 0.95, 0.88); g.add(b); }
  const up = []; for (const bx of [0.3, -0.3]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 3, 8), ropeM); r.position.set(bx, 0.41 + 1.5, 0); g.add(r); up.push(r); }
  const bands = g.children.filter(o => o.geometry && o.geometry.type === 'TorusGeometry');
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; if (o.material !== ropeM) { o.material = o.material.clone(); o.material.colorWrite = false; o.material.depthWrite = false; } } });
  for (const o of [...bands, ...up]) o.visible = false;   // only the hog's SHADOW is seen (a toy-looking 3D pig made viewers doubt it)
  return { g, legs, up }; })();
HOG.g.visible = false; HOG.g.scale.setScalar(0.85); HOG.g.traverse(o => { o.layers.set(2); o.userData.noClip = true; });   // never drawn (shadow only)
// a low warm 'lantern' spot from the yard throws the hog's side-profile shadow, undistorted, onto the barn door (only it sees layer 2)
const hogSpot = new THREE.SpotLight(0xffe2b0, 0, 9, 0.3, 0.25, 1.2); hogSpot.castShadow = true; hogSpot.shadow.mapSize.set(2048, 2048); hogSpot.shadow.bias = -0.0004; hogSpot.shadow.camera.layers.enable(2);
scene.add(hogSpot, hogSpot.target);

// ======================= 3. X-ray chest (real anatomy) far below =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#3f8fe0'); g.addColorStop(0.5, '#1d5cb0'); g.addColorStop(1, '#0d2f6e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(160,210,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xcfe6ff, 0x203050, 1.6)); { const d = new THREE.DirectionalLight(0xffffff, 1.8); d.position.set(1, 2, 3); xr.add(d); }
const AN = await (await fetch('./assets/anat/chest.json')).json(); const ABIN = await (await fetch('./assets/anat/chest.bin')).arrayBuffer();
const MATS = {
  bone: new THREE.MeshStandardMaterial({ color: 0xf2f8ff, emissive: 0x9cc8ff, emissiveIntensity: 0.45, roughness: 0.4 }),
  lung: new THREE.MeshStandardMaterial({ color: 0xff9fb0, emissive: 0xff5a7a, emissiveIntensity: 0.25, transparent: true, opacity: 0.32, depthWrite: false, roughness: 0.6 }),
  diaphragm: new THREE.MeshStandardMaterial({ color: 0xff6a4a, emissive: 0xff3a1a, emissiveIntensity: 0.35, transparent: true, opacity: 0.85, roughness: 0.5, side: THREE.DoubleSide }),
  airway: new THREE.MeshStandardMaterial({ color: 0x9ff0ff, emissive: 0x3fd0ff, emissiveIntensity: 0.5, roughness: 0.4 }) };
const chest = new THREE.Group(); xr.add(chest); const ORG = { diaphragm: null, lungs: [], airway: [] };
for (const p of AN.parts) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ABIN, p.off, p.n * 3), 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, MATS[p.kind]); chest.add(m); if (p.kind === 'diaphragm') ORG.diaphragm = m; if (p.kind === 'lung') ORG.lungs.push(m); if (p.kind === 'airway') ORG.airway.push(m); if (p.kind === 'lung') m.renderOrder = 2; }
const DTOP = -0.031;   // diaphragm dome top (y), it pivots from there
function hic(k) {   // k = spasm 0..1 : diaphragm yanks down, lungs suck in air, glow pulse
  const d = ORG.diaphragm; d.scale.set(1, 1 - 0.18 * k, 1); d.position.y = DTOP * 0.18 * k - 0.03 * k; MATS.diaphragm.emissiveIntensity = 0.35 + 1.4 * k;
  for (const l of ORG.lungs) { l.scale.set(1 + 0.03 * k, 1 + 0.06 * k, 1 + 0.03 * k); l.position.y = -0.012 * k; } }
const glottis = (() => { // vocal cords seen from above, at the top of the trachea (two pale folds that snap together)
  const g = new THREE.Group(); g.position.set(0, 0.168, -0.075); chest.add(g); const m = new THREE.MeshStandardMaterial({ color: 0xffe6ea, emissive: 0xff9fb0, emissiveIntensity: 0.5, roughness: 0.35 });
  const f = []; for (const s of [1, -1]) { const geo = new THREE.CapsuleGeometry(0.0028, 0.016, 6, 12); geo.rotateX(Math.PI / 2); const ms = new THREE.Mesh(geo, m); ms.userData.s = s; g.add(ms); f.push(ms); }
  return { g, set(k) { for (const ms of f) { ms.position.x = ms.userData.s * lerp(0.0055, 0.0012, k); ms.rotation.y = ms.userData.s * lerp(0.28, 0.0, k); } } }; })();

const ring = (() => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 12, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, toneMapped: false })); chest.add(m); return m; })();
// ======================= people =======================
const FARM = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(FARM.root);
{ const [c, x] = canvas(512, 512); x.fillStyle = '#7a1f1a'; x.fillRect(0, 0, 512, 512); x.fillStyle = 'rgba(30,12,10,0.28)'; for (let i = 0; i < 4; i++) { x.fillRect(i * 128, 0, 56, 512); x.fillRect(0, i * 128, 512, 56); }
  const plaid = tx(c); plaid.wrapS = plaid.wrapT = THREE.RepeatWrapping; plaid.repeat.set(3, 3);
  FARM.root.traverse(o => { if (!o.isMesh) return;
    if (/sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.map = plaid; o.material.normalMap = null; o.material.color.set(0xffffff); o.material.roughness = 0.9; o.material.needsUpdate = true; }
    
    
    if (/pants/i.test(o.name)) { o.material = o.material.clone(); o.material.color.set(0x3a5a8a); o.material.needsUpdate = true; } }); }
let PEL = null; FARM.root.traverse(o => { if (o.isBone && !PEL && /pelvis|hips/i.test(o.name)) PEL = o; });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'kitchen') { FARM.root.visible = false; K.visible = w === 'kitchen'; barn.visible = w === 'barn'; xr.visible = w === 'xr'; HOG.g.visible = false; hogSpot.intensity = 0; CAM.layers.disable(2); scene.userData.barnSun.castShadow = true; scene.userData.barnSun.intensity = 3.6; faceKey.intensity = 0; dust.rotation.y = t * 0.01; letters.set(0, false); puff.set(V(), -1); hic(0); glottis.set(0); cal.set(1922); ring.material.opacity = 0; }
function fwd(P) { const f = P.mouthPos().sub(P.headPos()); f.y = 0; return f.normalize(); }
function faceCam(P, t, d, side = 0.3, fov = 28, look = 0, up = 0) { const hp = P.headPos(), f = fwd(P), sv = V(-f.z, 0, f.x);
  shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(V(0, up, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.02);
  faceKey.position.copy(hp).addScaledVector(f, 0.7).addScaledVector(sv, 0.3).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3; return hp; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO), look.clone().add(XO), fov, roll);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 60px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">HICCUPS FOR<br>68 YEARS?!</div>`;
const spasm = (t, per = 1.6, at = 0.15) => { const p = ((t - at) % per + per) % per; return p < 0.08 ? smooth(p / 0.08) : Math.exp(-(p - 0.08) * 9); };
const FARMSPOT = V(0.25, 0, -0.35);
const hicPop = (t, per, at = 0.15) => { const p = ((t - at) % per + per) % per; return p < 0.5 ? chip('HIC!', '#ff5a2a', '#fff', 80 * (1 + 0.3 * Math.exp(-p * 10))) : ''; };

// ======================= shots =======================
const FN = [
  // 0 HOOK: frame 1 = X-ray chest, the diaphragm yanks down (HIC!) + question; then the old farmer hiccupping in his kitchen; calendar 1922
  (t, T) => {
    if (t < 1.2) { base(t, 'xr'); const k = spasm(t, 0.6, 0.05); hic(k); xrCam(L3(V(0.05, -0.02, 0.85), V(0.02, -0.04, 0.7), smooth(t / 1.2)).add(hand(t, 2)), V(0, -0.06, 0), 38, 0.02);
      return { exposure: 1.05, bloom: 0.6, gfx: Q(t) + gfxBox(k > 0.3 ? chip('HIC!', '#ff5a2a', '#fff', 84) : '', 32) }; }
    base(t, 'kitchen'); place(FARM, t, FARMSPOT, 0.25, clipOr('kimodo/hc_hiccup', 'kimodo/explain'), 0.3, 1.0); FARM.setFace({ brow: -0.2, worry: 0.3, blink: blinkAt(t), look: [0, 0] });
    const hp = FARM.headPos();
    if (t < 2.3) { faceKey.position.copy(hp).add(V(0.4, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.2; const k = smooth(range(t, 1.2, 1.1));
      shotCam(L3(V(0.5, 1.45, 1.6), V(0.45, 1.45, 1.35), k).add(hand(t)), hp.clone().add(V(0, -0.3, 0)), 34, 0.02); return { exposure: 1.0, gfx: gfxBox(hicPop(t, 1.0, 1.3), 14) }; }
    cal.set(Math.round(lerp(1922, 1990, smooth(range(t, 2.4, T.dur - 2.6)))));
    shotCam(L3(V(-0.72, 1.5, -0.1), V(-0.9, 1.5, -0.25), smooth(range(t, 2.3, T.dur - 2.3))).add(hand(t)), V(-2.0, 1.47, -0.35), 40, 0.0); return { exposure: 1.0 }; },
  // 1 he was hanging a 350 lb hog when it fell on him: barnyard, hog swinging in a rope sling, rope snaps, hog drops on him; dust
  (t, T) => { base(t, 'barn'); const at = BO.clone().add(V(0, 0, -0.6)), clip = clipOr('kimodo/hc_fall', 'kimodo/explain');
    const SNAP = 2.45, LAND = 2.85, SP = 0.55, FR = 0;   // drop lands on "fell on him"
    // where his body lies once down (pose the clip at LAND, read the pelvis), then the real frame
    place(FARM, LAND + 0.6, at, 0.35, clip, FR, SP); const pel = PEL ? PEL.getWorldPosition(V()) : at.clone(), hd = FARM.headPos(); const land = pel.clone().addScaledVector(pel.clone().sub(hd).setY(0), 0.55);
    place(FARM, Math.min(t, 3.25), at, 0.35, clip, FR, SP); FARM.setFace({ wide: 0.6, brow: 0.4, blink: blinkAt(t), look: [0, 0] });
    // the hog hangs above, out of frame: its shadow sways over him, the rope snaps, the shadow rushes onto him -> dust impact
    HOG.g.visible = t < LAND + 0.05; const hang = BO.clone().add(V(0.45, 1.5, -2.45)), sw = Math.sin(t * 2.6) * 0.12;   // hangs between the spot and the door (invisible itself; its shadow is the hog)
    hogSpot.position.copy(BO).add(V(1.6, 1.55, 1.7)); hogSpot.target.position.copy(BO).add(V(0.35, 1.45, -2.9)); hogSpot.intensity = 70; CAM.layers.enable(2); scene.userData.barnSun.castShadow = false; scene.userData.barnSun.intensity = 1.8;
    if (t < SNAP) { HOG.g.position.copy(hang).add(V(Math.sin(sw) * 0.35, 0, Math.cos(t * 2.6) * 0.1)); HOG.g.rotation.set(sw * 0.3, 0.37 + Math.PI, sw * 0.3); HOG.legs.forEach((L, i) => L.rotation.z = Math.sin(t * 9 + i) * 0.25); }
    else { const k = range(t, SNAP, LAND - SNAP), dst = land.clone().setY(BO.y + 0.36); HOG.g.position.copy(L3(hang, dst, k * k)); HOG.g.rotation.set(0.3 * k, 0.37 + Math.PI, -0.35 * k); HOG.legs.forEach((L, i) => L.rotation.z = Math.sin(t * 14 + i) * 0.4); }
    const hp = FARM.headPos(); faceKey.position.copy(hp).add(V(0.4, 0.5, 1.0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.0;
    const fallK = range(t, LAND - 0.05, 0.9); puff.set(land.clone().add(V(0, 0.15, 0)), fallK > 0 ? fallK : -1);
    if (t < 2.85) shotCam(L3(BO.clone().add(V(1.1, 1.35, 2.4)), BO.clone().add(V(0.85, 1.2, 2.0)), smooth(t / T.dur)).add(hand(t, 2)), BO.clone().add(V(0.05, 1.0, -0.9)), 46, 0.03);
    else shotCam(L3(BO.clone().add(V(1.3, 1.25, 2.4)), BO.clone().add(V(1.1, 1.1, 2.1)), smooth(range(t, 2.85, 1.4))).add(hand(t, 2)), BO.clone().add(V(-0.1, 0.45, -0.7)), 40, 0.03);   // after impact: the old wide angle, he lies in the dust   // after impact: high angle down on him in the dust
    if (t > LAND && t < LAND + 0.3) CAM.position.y += Math.sin(t * 90) * 0.02 * (1 - (t - LAND) / 0.3);
    return { exposure: 1.0, flash: t > LAND && t < LAND + 0.08 ? [255, 240, 210, 0.35] : null, gfx: gfxBox(chip('350 LB HOG', '#ffd23f', '#111', 70), 12) }; },
  // 2 20-40 a minute, day and night: close on his face jolting + a ticking per-minute meter
  (t, T) => { base(t, 'kitchen'); place(FARM, t, FARMSPOT, 0.25, clipOr('kimodo/hc_hiccup', 'kimodo/explain'), 0.3, 1.0, { neck: [0.3, 0, 0] }); FARM.setFace({ brow: -0.25, worry: 0.4, blink: blinkAt(t + 0.7), look: [0.1, 0] });
    const alt = t > 1.5 && t < 3.0; const d = 0.9 - 0.1 * smooth(t / T.dur); if (alt) { const hp = FARM.headPos(), f = V(Math.sin(0.25), 0, Math.cos(0.25)), sv = V(-f.z, 0, f.x); shotCam(hp.clone().addScaledVector(f, 1.6).addScaledVector(sv, 0.6).add(V(0, -0.1, 0)).add(hand(t)), hp.clone().add(V(0, -0.3, 0)), 34, 0.02); faceKey.position.copy(hp).addScaledVector(f, 0.7).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3; } else faceCam(FARM, t, d, 0.3, 30, -0.1, 0.0);
    return { exposure: 1.0, dof: { focus: d, aperture: 0.003, maxblur: 0.008 }, gfx: gfxBox(chip('20–40 / MIN', '#fff', '#b3332a', 72) + '<br><br>' + hicPop(t, 0.9, 0.2), 10) }; },
  // 3 over 430 million: X-ray, diaphragm pumping fast + counter
  (t, T) => { base(t, 'xr'); hic(spasm(t, 0.45, 0.05)); const n = Math.round(430000000 * Math.pow(smooth(range(t, 0.05, T.dur - 0.4)), 0.8));
    xrCam(L3(V(-0.25, 0.02, 0.95), V(-0.18, 0.0, 0.8), smooth(t / T.dur)).add(hand(t, 3)), V(0, -0.05, 0), 40, -0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip(n.toLocaleString('en-US'), '#ffd23f', '#111', 84) + `<div style="font:900 48px Montserrat,Cap,sans-serif;color:#fff;text-shadow:0 4px 12px #000;margin-top:14px">HICCUPS</div>`, 10) }; },
  // 4 4,000 letters with cures, none worked: letters rain onto the kitchen table, he reads one and shakes his head
  (t, T) => { base(t, 'kitchen'); letters.set(t + 0.4, true); place(FARM, t, V(0.25, 0, -0.25), 0.1, clipOr('kimodo/hc_read', 'kimodo/explain'), 0.5, 1.0); FARM.setFace({ brow: -0.3, worry: 0.3, blink: blinkAt(t), look: [0, -0.3] });
    const hp = FARM.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 1.0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.1;
    const n = Math.round(4000 * smooth(range(t, 0.1, T.dur * 0.6)));
    if (t < T.dur * 0.5) shotCam(L3(V(0.25, 1.85, 1.6), V(0.25, 1.8, 1.45), smooth(t / T.dur)).add(hand(t)), V(0.2, tableTop, 0.55), 40, 0.0);
    else shotCam(L3(V(0.6, 1.55, 1.4), V(0.5, 1.55, 1.2), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.18, 0)), 24, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip(n.toLocaleString('en-US') + ' CURES', '#fff', '#2a5bb3', 64) + (t > T.dur * 0.55 ? '<br><br>' + chip('NONE WORKED', '#ff4d4d', '#fff', 58) : ''), 10) }; },
  // 5 the hic = diaphragm jerks, then the vocal cords slam shut: X-ray chest, then the throat close-up
  (t, T) => { base(t, 'xr'); const h = T.dur * 0.5;
    if (t < h) { const k = spasm(t, 0.8, 0.1); hic(k); xrCam(L3(V(0.3, -0.12, 0.6), V(0.25, -0.14, 0.5), smooth(t / h)).add(hand(t, 2)), V(0, -0.12, -0.05), 40, 0.03);
      return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('DIAPHRAGM', '#ff6a4a', '#fff', 66) + '<br><br>' + chip('JERKS ↓', '#fff', '#111', 54), 10) }; }
    const k = spasm(t - h, 0.8, 0.15); glottis.set(k); hic(k * 0.6);
    xrCam(L3(V(0.02, 0.15, 0.5), V(0.02, 0.15, 0.4), smooth((t - h) / (T.dur - h))).add(hand(t, 1)), V(0, 0.13, -0.075), 34, 0.0); ring.position.set(0, 0.168, -0.06); ring.scale.setScalar(0.012 + 0.03 * (1 - k)); ring.material.opacity = k;
    return { exposure: 1.05, bloom: 0.8, flash: k > 0.95 ? [255, 255, 255, 0.25] : null, gfx: gfxBox(chip('VOCAL CORDS SNAP SHUT', '#9ff0ff', '#0d2f6e', 52) + '<br><br>' + (k > 0.4 ? chip('HIC!', '#ff5a2a', '#fff', 80) : ''), 10) }; },
  // 6 one morning in 1990... they stopped: sunlit kitchen, calendar 1990, he waits, breathes, smiles (loops to the 1922 opening)
  (t, T) => { base(t, 'kitchen'); cal.set(1990); place(FARM, t, FARMSPOT, 0.25, clipOr('kimodo/explain'), 0.3, 0.6); FARM.setFace({ smile: smooth(range(t, T.dur * 0.45, 0.8)) * 0.7, blink: blinkAt(t), look: [0, 0] });
    if (t < T.dur * 0.35) { shotCam(V(-0.85, 1.5, -0.3).add(hand(t)), V(-2.0, 1.47, -0.35), 40, 0.0); return { exposure: 1.0 }; }
    const d = 1.0 - 0.2 * smooth(range(t, T.dur * 0.35, T.dur * 0.65)); const hp = FARM.headPos(), f = V(Math.sin(0.25), 0, Math.cos(0.25)), sv = V(-f.z, 0, f.x); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, -0.2 * d).add(V(0, -0.02, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, -0.12, 0)), 30, 0.02); faceKey.position.copy(hp).addScaledVector(f, 0.7).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3; return { exposure: 1.02, dof: { focus: d, aperture: 0.003, maxblur: 0.008 } }; },
  // 7 nobody knows why / he died a year later: X-ray chest, diaphragm calm, then the calendar turns to 1991
  (t, T) => { const h = T.dur * 0.5;
    if (t < h) { base(t, 'xr'); hic(0.04 * Math.sin(t * 2)); xrCam(L3(V(-0.2, -0.05, 0.7), V(-0.15, -0.06, 0.6), smooth(t / h)).add(hand(t, 2)), V(0, -0.08, 0), 38, -0.02);
      return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('WHY?', '#ffd23f', '#111', 84) + '<br><br>' + chip('NOBODY KNOWS', '#fff', '#111', 58), 10) }; }
    base(t, 'kitchen'); const k = range(t, h + 0.25, 0.35); cal.set(k > 0.5 ? 1991 : 1990);
    shotCam(L3(V(-0.72, 1.5, -0.1), V(-0.9, 1.5, -0.25), smooth(range(t, h, T.dur - h))).add(hand(t)), V(-2.0, 1.47, -0.35), 40, 0.0);
    return { exposure: 1.0, flash: k > 0.4 && k < 0.7 ? [255, 255, 255, 0.2] : null }; },
  // 8 loop line "and it all began with one hiccup...": X-ray chest, dolly into frame 1's camera, one spasm right at the end
  (t, T) => { base(t, 'xr'); const k = spasm(t, 9, T.dur - 0.12); hic(t > T.dur - 0.2 ? k : 0);
    if (t < 1.4) xrCam(L3(V(-0.55, -0.1, 0.75), V(-0.45, -0.08, 0.7), smooth(t / 1.4)).add(hand(t, 2)), V(0, -0.06, 0), 38, -0.03);
    else xrCam(L3(V(0.12, 0.0, 1.15), V(0.05, -0.02, 0.85), smooth((t - 1.4) / (T.dur - 1.4))).add(hand(t, 2)), V(0, -0.06, 0), 38, 0.02);
    return { exposure: 1.05, bloom: 0.6 }; },
];
const CUTS = { 0: [1.2, 2.3], 1: [1.4, 2.85], 8: [1.4], 2: [1.5, 3.0], 3: [1.7] };
const PUNCH = { 1: [[1.4, 0.85]], 2: [[3.0, 0.8]], 3: [[1.7, 0.78]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { FARM, CAM, scene, THREE, HAVE, chest };
// clipscan: the eyeballs sit in their sockets behind the lids (intended overlap with the head skin), not a prop
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
