// "Why Your Stomach Growls" (What If). Facts: Scientific American; Cleveland Clinic; Wikipedia 'Migrating motor complex'.
// ~2 h after a meal the empty stomach/intestine start the migrating motor complex: squeezing waves sweep leftovers; with no food they move gas + fluid
// = loud rumbling (borborygmi). Also happens after meals, muffled by food. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP (reels3/lib/anatomy/gut).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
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
for (const n of ['WoodenChair_01', 'WoodenTable_01', 'hanging_industrial_lamp', 'metal_tool_chest'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad'], okClips);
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

const metalM = [std(0xd8dde2, { metalness: 0.85, roughness: 0.3 }), std(0xc8323a, { metalness: 0.5, roughness: 0.35 }), std(0xf2f2f0, { metalness: 0.4, roughness: 0.35 }), std(0x8a9098, { metalness: 0.9, roughness: 0.4 })];
// ---------- a Cessna-150-style high-wing trainer (white with red stripes), built in metres at sc = 1 ----------
function buildPlane() { const g = new THREE.Group(); const parts = [];
  const [c, x] = canvas(512, 128); x.fillStyle = '#f4f4f2'; x.fillRect(0, 0, 512, 128); x.fillStyle = '#c8323a'; x.fillRect(0, 70, 512, 14); x.fillRect(0, 90, 512, 6);
  const skin = new THREE.MeshStandardMaterial({ map: tx(c), metalness: 0.35, roughness: 0.35 });
  const prof = [[0, -3.3], [0.18, -3.2], [0.35, -2.4], [0.55, -1.2], [0.62, 0.2], [0.6, 0.9], [0.45, 1.3], [0.0, 1.45]].map(([r, y]) => new THREE.Vector2(r, y));
  const fus = new THREE.Mesh(new THREE.LatheGeometry(prof, 32), skin); fus.rotation.x = Math.PI / 2; fus.scale.set(1, 1, 1.15); fus.position.y = 1.15; g.add(fus); parts.push(fus);
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.62, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0x1b3a5a, roughness: 0.05, metalness: 0.2, clearcoat: 1 })); glass.scale.set(0.95, 0.55, 1.3); glass.position.set(0, 1.55, 0.1); g.add(glass); parts.push(glass);
  const wing = new THREE.Mesh(new RoundedBoxGeometry(10, 0.12, 1.5, 3, 0.05), metalM[2]); wing.position.set(0, 1.95, -0.1); g.add(wing); parts.push(wing);
  for (const s of [-1, 1]) { const tip = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.13, 1.5, 3, 0.05), metalM[1]); tip.position.set(s * 4.75, 1.95, -0.1); g.add(tip); parts.push(tip);
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.9, 8), metalM[3]); st.position.set(s * 1.2, 1.4, -0.1); st.rotation.z = s * 0.95; g.add(st); parts.push(st);
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.9, 0.12), metalM[3]); leg.position.set(s * 0.8, 0.5, -0.3); leg.rotation.z = s * 0.55; g.add(leg); parts.push(leg);
    const wh = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.08, 12, 24), std(0x222222, { roughness: 0.8 })); wh.rotation.y = Math.PI / 2; wh.position.set(s * 1.1, 0.24, -0.3); g.add(wh); parts.push(wh); }
  const nw = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.07, 12, 24), std(0x222222, { roughness: 0.8 })); nw.rotation.y = Math.PI / 2; nw.position.set(0, 0.22, 1.1); g.add(nw); parts.push(nw);
  const fin = new THREE.Mesh(new RoundedBoxGeometry(0.08, 1.3, 1.0, 2, 0.03), metalM[1]); fin.position.set(0, 1.75, -3.0); fin.rotation.x = -0.35; g.add(fin); parts.push(fin);
  const hs = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.07, 0.8, 2, 0.03), metalM[2]); hs.position.set(0, 1.2, -3.0); g.add(hs); parts.push(hs);
  const spin = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.35, 20), metalM[1]); spin.rotation.x = Math.PI / 2; spin.position.set(0, 1.12, 1.62); g.add(spin); parts.push(spin);
  const prop = new THREE.Group(); prop.position.set(0, 1.12, 1.58); g.add(prop); const bl = new THREE.Mesh(new RoundedBoxGeometry(1.9, 0.14, 0.04, 2, 0.02), std(0x2a2a2a, { metalness: 0.6, roughness: 0.4 })); prop.add(bl); parts.push(bl);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  for (const p of parts) p.userData.home = { pos: p.position.clone(), rot: p.rotation.clone(), sc: p.scale.clone() };
  g.userData.parts = parts; g.userData.prop = prop; return g; }
// k 0 = whole plane; k 0..1 parts fly apart and shrink away (the plane is "cut up")
function explode(pl, k, t) { pl.userData.prop.rotation.z = t * 30; pl.userData.parts.forEach((p, i) => { const h = p.userData.home; const d = V(Math.sin(i * 2.1), 0.6 + (i % 3) * 0.3, Math.cos(i * 1.7)).multiplyScalar(2.2 * smooth(k));
  p.position.copy(h.pos).add(d); p.rotation.set(h.rot.x + k * i * 0.7, h.rot.y + k * i * 0.4, h.rot.z + k * 0.5); p.scale.copy(h.sc).multiplyScalar(1 - 0.85 * smooth(range(k, 0.35, 0.65))); p.visible = k < 0.98; }); }
// a heap of small metal pieces (instanced), each flies in from 'from' to its spot in the heap
function bitHeap(n, parent, r = 0.12, h = 0.08, s = 0.012) { const geo = new THREE.TetrahedronGeometry(1, 0); const ms = metalM.map(m => m.clone()); const im = ms.map(m => { const x = new THREE.InstancedMesh(geo, m, n); x.castShadow = true; x.userData.noClip = true; parent.add(x); return x; });
  const spots = []; for (let i = 0; i < n * 4; i++) { const a = i * 2.39996, rr = r * Math.sqrt((i + 0.5) / (n * 4)); spots.push(V(Math.cos(a) * rr, h * (1 - rr / r) * (0.6 + 0.4 * Math.sin(i * 7.1)) + s * 0.6, Math.sin(a) * rr)); }
  const M = new THREE.Matrix4(), Qt = new THREE.Quaternion();
  return { set(k, from, t = 0) { im.forEach((x, j) => { for (let i = 0; i < n; i++) { const id = i * 4 + j; const kk = clamp(k * 1.6 - (id / (n * 4)) * 0.6); const p = from ? L3(from, spots[id], smooth(kk)).add(V(0, Math.sin(kk * Math.PI) * 0.3, 0)) : spots[id];
    Qt.setFromEuler(new THREE.Euler(id * 1.3 + kk * 6, id * 0.7, id * 2.1)); M.compose(p, Qt, V(1, 1, 1).multiplyScalar(s * (0.6 + (id % 5) * 0.2) * (from && kk <= 0 ? 0 : 1))); x.setMatrixAt(i, M); } x.instanceMatrix.needsUpdate = true; }); } }; }

// ======================= 1. French dining room (warm, white tablecloth) =======================
const room = new THREE.Group(); scene.add(room);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), pbr('patterned_slate_tiles', 5, { color: 0xe8d8c4 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; room.add(fl);
  const wm = std(0xe0b070, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.6], 0], [[-2.4, 1.6, 0], Math.PI / 2], [[2.4, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; room.add(m); }
  // framed poster on the back wall
  const [c, x] = canvas(512, 700); x.fillStyle = '#1d3b6a'; x.fillRect(0, 0, 512, 700); x.fillStyle = '#ffd23f'; x.textAlign = 'center'; x.font = `900 70px ${FONT}`; x.fillText('BON', 256, 260); x.fillText('APPETIT', 256, 350); x.font = `700 40px ${FONT}`; x.fillStyle = '#fff'; x.fillText('Cafe', 256, 450);
  const po = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.95), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 })); po.position.set(-0.9, 1.75, -1.58); room.add(po);
  const s = new THREE.DirectionalLight(0xfff0d8, 2.6); s.position.set(2, 5, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); room.add(s, s.target);
  room.add(new THREE.HemisphereLight(0xfff4e8, 0x8a6a4a, 1.6)); }
const CLOCK = (() => { const [c, x] = canvas(256, 256); const t_ = tx(c); const m = new THREE.Mesh(new THREE.CircleGeometry(0.22, 48), new THREE.MeshStandardMaterial({ map: t_, roughness: 0.5 })); m.position.set(0.45, 1.68, -1.58); room.add(m);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.02, 10, 48), std(0x3a2a1e)); rim.position.copy(m.position); room.add(rim);
  return { set(h) { x.fillStyle = '#fbf6ea'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#222'; x.textAlign = 'center'; x.font = `800 30px ${FONT}`; for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; x.fillText(String(i), 128 + Math.sin(a) * 96, 138 - Math.cos(a) * 96); }
    const hand_ = (a, L, w) => { x.lineWidth = w; x.lineCap = 'round'; x.strokeStyle = '#222'; x.beginPath(); x.moveTo(128, 128); x.lineTo(128 + Math.sin(a) * L, 128 - Math.cos(a) * L); x.stroke(); };
    hand_((h % 12) / 12 * Math.PI * 2, 55, 9); hand_((h % 1) * Math.PI * 2, 85, 6); t_.needsUpdate = true; } }; })();
const TBL = V(0, 0, 0);
const TTOP = 0.78;
{ const top = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.04, 48), std(0x7a4a2a, { roughness: 0.6 })); top.position.set(0, TTOP - 0.02, 0); room.add(top);
  const cloth = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.72, 0.28, 48, 1, true), std(0xfbfbf8, { roughness: 0.9, side: THREE.DoubleSide })); cloth.position.set(0, TTOP - 0.13, 0); room.add(cloth);
  const ct = new THREE.Mesh(new THREE.CircleGeometry(0.66, 48), std(0xfbfbf8, { roughness: 0.9 })); ct.rotation.x = -Math.PI / 2; ct.position.set(0, TTOP + 0.002, 0); room.add(ct);
  const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.2, TTOP - 0.3, 16), std(0x5a3a22)); leg.position.set(0, (TTOP - 0.3) / 2, 0); room.add(leg);
  room.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); }
// plate, fork, knife, napkin
const PLATE = V(0, TTOP + 0.005, -0.3);
{ const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.11, 0.02, 48), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.2, clearcoat: 1 })); pl.position.copy(PLATE).add(V(0, 0.01, 0)); pl.castShadow = pl.receiveShadow = true; room.add(pl);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.004, 8, 60), std(0x2a5ab0, { metalness: 0.3, roughness: 0.3 })); rim.rotation.x = Math.PI / 2; rim.position.copy(PLATE).add(V(0, 0.021, 0)); room.add(rim);
  const sil = std(0xe8edf2, { metalness: 0.55, roughness: 0.3 });
  const fork = new THREE.Group(); const fh = new THREE.Mesh(new RoundedBoxGeometry(0.018, 0.006, 0.15, 2, 0.003), sil); fork.add(fh); for (let i = -1.5; i <= 1.5; i++) { const ti = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.004, 0.05), sil); ti.position.set(i * 0.006, 0, -0.095); fork.add(ti); } fork.position.copy(PLATE).add(V(-0.2, 0.004, 0)); room.add(fork);
  const knife = new THREE.Group(); const kh = new THREE.Mesh(new RoundedBoxGeometry(0.018, 0.008, 0.11, 2, 0.003), sil); kh.position.z = 0.04; knife.add(kh); const kb = new THREE.Mesh(new RoundedBoxGeometry(0.022, 0.003, 0.11, 2, 0.001), sil); kb.position.z = -0.07; knife.add(kb); knife.position.copy(PLATE).add(V(0.2, 0.004, 0)); room.add(knife);
  const nap = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.012, 0.16, 2, 0.004), std(0xc8323a, { roughness: 0.9 })); nap.position.copy(PLATE).add(V(-0.29, 0.006, 0.02)); room.add(nap);
  for (const o of [fork, knife]) o.traverse(m => { if (m.isMesh) m.castShadow = true; });
  window.LAMPH = prop('hanging_industrial_lamp', [0, 2.6, 0], 0, 1.0); room.add(window.LAMPH); }
const MINI = buildPlane(); MINI.scale.setScalar(0.024); MINI.position.copy(PLATE).add(V(0, 0.02, 0)); MINI.rotation.y = 0.6; room.add(MINI);
const HEAP = bitHeap(70, room, 0.1, 0.05, 0.009); const HEAPG = room.children[room.children.length - 1];
const heapAt = (k, t) => { HEAP.set(k, null, t); };
const heapRoot = (() => { const g = new THREE.Group(); g.position.copy(PLATE).add(V(0, 0.02, 0)); room.add(g); return g; })();
// move the heap meshes under heapRoot (centred on the plate)
for (const m of room.children.filter(o => o.isInstancedMesh)) heapRoot.add(m);
// brass Guinness plaque on a little stand
const FOODP = (() => { const g = new THREE.Group(); g.position.copy(PLATE).add(V(0, 0.022, 0)); room.add(g); const geo = new THREE.SphereGeometry(0.05, 24, 16); const rice = new THREE.Mesh(geo, std(0xf8f2e0, { roughness: 0.9 })); rice.scale.set(1.2, 0.45, 1); g.add(rice);
  const meat = new THREE.Mesh(new THREE.SphereGeometry(0.04, 20, 14), std(0x8a4a2a, { roughness: 0.6 })); meat.scale.set(1.3, 0.5, 0.9); meat.position.set(0.05, 0.01, 0.03); g.add(meat); for (let i = 0; i < 6; i++) { const p_ = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), std(0x5aaa3a)); p_.position.set(-0.06 + i * 0.01, 0.012, -0.04 + (i % 2) * 0.01); g.add(p_); } g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.visible = false; return g; })();
const PLAQ = (() => { const g = new THREE.Group(); const [c, x] = canvas(512, 360); const gr = x.createLinearGradient(0, 0, 512, 360); gr.addColorStop(0, '#f6d77a'); gr.addColorStop(0.5, '#c8962e'); gr.addColorStop(1, '#f2cf6a'); x.fillStyle = gr; x.fillRect(0, 0, 512, 360);
  x.strokeStyle = '#7a5410'; x.lineWidth = 10; x.strokeRect(14, 14, 484, 332); x.fillStyle = '#5a3a08'; x.textAlign = 'center'; x.font = `900 58px ${FONT}`; x.fillText('WORLD RECORD', 256, 120); x.font = `800 44px ${FONT}`; x.fillText('MICHEL LOTITO', 256, 200); x.font = `700 34px ${FONT}`; x.fillText('Strangest diet', 256, 270);
  const p = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.14, 0.008, 2, 0.003), [std(0xc8962e, { metalness: 0.9, roughness: 0.3 }), std(0xc8962e, { metalness: 0.9, roughness: 0.3 }), std(0xc8962e, { metalness: 0.9, roughness: 0.3 }), std(0xc8962e, { metalness: 0.9, roughness: 0.3 }), new THREE.MeshStandardMaterial({ map: tx(c), metalness: 0.7, roughness: 0.3 }), std(0xc8962e, { metalness: 0.9, roughness: 0.3 })]);
  p.position.y = 0.075; p.rotation.x = -0.25; p.castShadow = true; g.add(p); g.position.copy(PLATE).add(V(0, 0.02, 0)); room.add(g); g.userData.p = p; return g; })();
const CRUMB = (() => { const g = new THREE.Group(); g.position.copy(PLATE).add(V(0, 0.02, 0)); room.add(g); const cs = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.TetrahedronGeometry(0.008 + (i % 3) * 0.004), new THREE.MeshStandardMaterial({ color: 0xf2c75a, emissive: 0x6a4a10, emissiveIntensity: 0.6, metalness: 0.5, roughness: 0.3 })); m.position.set(Math.sin(i * 2.4) * 0.06 * ((i % 5) / 5 + 0.3), 0.005, Math.cos(i * 2.4) * 0.05 * ((i % 4) / 4 + 0.3)); m.rotation.set(i, i * 2, i * 3); m.castShadow = true; g.add(m); cs.push(m); } return g; })();

// ======================= 2. hangar with the real plane =======================
const HO = V(0, 0, -40);
const hangar = new THREE.Group(); hangar.position.copy(HO); scene.add(hangar);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(0xc9ced4, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; hangar.add(fl);
  const wm = std(0x4a7ab0, { roughness: 0.8 }); const back = new THREE.Mesh(new THREE.PlaneGeometry(30, 10), wm); back.position.set(0, 5, -7); hangar.add(back);
  for (let i = -4; i <= 4; i++) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.2, 10, 0.2), std(0xdde3ea, { metalness: 0.5 })); r.position.set(i * 3, 5, -6.9); hangar.add(r); }
  const [c, x] = canvas(1024, 160); x.fillStyle = '#ffd23f'; x.fillRect(0, 0, 1024, 160); x.fillStyle = '#111'; x.textAlign = 'center'; x.font = `900 110px ${FONT}`; x.fillText('HANGAR 3', 512, 120);
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.62), new THREE.MeshStandardMaterial({ map: tx(c) })); sg.position.set(0, 5.5, -6.85); hangar.add(sg);
  hangar.add(prop('metal_tool_chest', [3.2, 0, -2.5], -0.4, 1.0));
  const s = new THREE.DirectionalLight(0xffffff, 2.6); s.position.set(4, 8, 6); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7 }); hangar.add(s, s.target);
  hangar.add(new THREE.HemisphereLight(0xeef4ff, 0x6a6a6a, 1.7)); }
const BIG = buildPlane(); BIG.rotation.y = 0.5; hangar.add(BIG);
const FLY = bitHeap(90, hangar, 0.9, 0.5, 0.05); const flyRoot = new THREE.Group(); flyRoot.position.set(1.5, 0, 2.0); hangar.add(flyRoot); for (const m of hangar.children.filter(o => o.isInstancedMesh)) flyRoot.add(m);

// ======================= 3. X-ray body (see-through Lotito + real gut anatomy) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#2fd08a'); g.addColorStop(0.5, '#117a5a'); g.addColorStop(1, '#0a3a32'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(200,255,230,0.16)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); }

// ======================= 4. white showroom (18 bikes, 7 TVs, a coffin) =======================
const SO = V(40, 0, 0);
const show = new THREE.Group(); show.position.copy(SO); scene.add(show);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(0xf2f0ec, { roughness: 0.5 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; show.add(fl);
  const bk = new THREE.Mesh(new THREE.PlaneGeometry(30, 10), std(0xffd9a0, { roughness: 0.9 })); bk.position.set(0, 5, -4); show.add(bk);
  const s = new THREE.DirectionalLight(0xffffff, 2.5); s.position.set(3, 7, 5); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); show.add(s, s.target);
  show.add(new THREE.HemisphereLight(0xffffff, 0x9a8a7a, 1.6)); }
function bike(col) { const g = new THREE.Group(); const tm = std(0x222222, { roughness: 0.8 }), fm = std(col, { metalness: 0.5, roughness: 0.35 });
  for (const z of [-0.5, 0.5]) { const w = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 10, 32), tm); w.rotation.y = Math.PI / 2; w.position.set(0, 0.35, z); g.add(w); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.06, 10), fm); hub.rotation.z = Math.PI / 2; hub.position.set(0, 0.35, z); g.add(hub); }
  const bar = (a, b, r = 0.018) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, a.distanceTo(b), 8), fm); m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); g.add(m); };
  const rear = V(0, 0.35, -0.5), front = V(0, 0.35, 0.5), crank = V(0, 0.32, -0.05), seat = V(0, 0.82, -0.2), head = V(0, 0.85, 0.38);
  bar(rear, crank); bar(crank, seat); bar(seat, rear); bar(seat, head); bar(crank, head); bar(head, front); bar(head, head.clone().add(V(0, 0.15, -0.03)));
  const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.5, 8), fm); hb.rotation.z = Math.PI / 2; hb.position.copy(head).add(V(0, 0.15, -0.03)); g.add(hb);
  const sd = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.04, 0.22, 2, 0.015), tm); sd.position.copy(seat).add(V(0, 0.03, 0)); g.add(sd);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
const BIKES = []; { const cols = [0xc8323a, 0x2a6ad0, 0x2fbf5a, 0xffb02a, 0x8a4ad0, 0x222222]; for (let i = 0; i < 18; i++) { const b = bike(cols[i % cols.length]); b.position.set(-2.4 + (i % 6) * 0.95, 0, -1.8 + Math.floor(i / 6) * 1.1); b.rotation.y = Math.PI / 2 + 0.25; show.add(b); BIKES.push(b); } }
function tv(i) { const g = new THREE.Group(); const b = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.48, 0.5, 3, 0.04), std([0x6a4a30, 0x3a3a3a, 0xd8d2c4][i % 3], { roughness: 0.5 })); b.position.y = 0.24; g.add(b);
  const [c, x] = canvas(128, 96); const gr = x.createRadialGradient(64, 48, 5, 64, 48, 80); gr.addColorStop(0, ['#7fd8ff', '#ffd23f', '#ff8fb8', '#9cff8a'][i % 4]); gr.addColorStop(1, '#203040'); x.fillStyle = gr; x.fillRect(0, 0, 128, 96);
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.46, 0.34), new THREE.MeshBasicMaterial({ map: tx(c), toneMapped: false })); sc.position.set(-0.04, 0.25, 0.252); g.add(sc);
  for (let k = 0; k < 2; k++) { const kn = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.02, 12), std(0xbbbbbb, { metalness: 0.6 })); kn.rotation.x = Math.PI / 2; kn.position.set(0.25, 0.32 - k * 0.1, 0.255); g.add(kn); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
const TVS = []; { const pos = [[-0.7, 0, 0], [0, 0, 0], [0.7, 0, 0], [-0.35, 0.5, 0], [0.35, 0.5, 0], [0, 1.0, 0], [1.25, 0, 0.1]]; pos.forEach((p, i) => { const t = tv(i); t.position.set(4 + p[0], p[1], 0 + p[2]); t.rotation.y = -0.15 + (i % 2) * 0.1; show.add(t); TVS.push(t); }); }
const COFFIN = (() => { const sh = new THREE.Shape(); sh.moveTo(-0.22, -0.95); sh.lineTo(0.22, -0.95); sh.lineTo(0.32, 0.45); sh.lineTo(0.22, 0.95); sh.lineTo(-0.22, 0.95); sh.lineTo(-0.32, 0.45); sh.lineTo(-0.22, -0.95);
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.4, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2 }); const m = new THREE.Mesh(geo, pbr('fine_grained_wood', 1, { color: 0xd89a60, roughness: 0.45 })); m.rotation.x = -Math.PI / 2; m.position.set(8, 0.02, 0.6); m.castShadow = true; show.add(m);
  const cr = new THREE.Group(); const gm = std(0xd8b048, { metalness: 0.9, roughness: 0.3 }); const a = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.012, 0.5), gm); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.012, 0.06), gm); b2.position.z = -0.08; cr.add(a, b2); cr.position.set(8, 0.445, 0.45); show.add(cr); return m; })();

// ======================= people =======================
const LOT = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(LOT.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fffd8);
LOT.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x24406a); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }
const SEAT = V(+(QS.get('sx') || 0), 0, +(QS.get('sz') || -0.95));
function bellyHands(P) { P.root.updateMatrixWorld(true); const sp = P.B.Spine.getWorldPosition(V()); const f = V(0, 0, 1).applyQuaternion(P.root.quaternion); for (const [sd, dx] of [['r', -0.07], ['l', 0.07]]) P.reach(sd, sp.clone().addScaledVector(f, +(QS.get('bf') || 0.2)).add(V(dx, +(QS.get('by') || 0.02), 0))); }
function lotSit(t, face = {}) { place(LOT, t, SEAT, 0, '13_04', 3.8, 0.45, { seat: { ref: 4.0, y: +(QS.get('sy') || 0.45) } }); LOT.setFace({ blink: blinkAt(t), look: [0, -0.2], ...face }); }
const CHAIR = prop('WoodenChair_01', [0, 0, +(QS.get('cz') || -1.19)], 0, 1.0); room.add(CHAIR);

// gut anatomy inside AX (BodyParts3D, mm) as in reels3/stomach
const ORG = new THREE.Group(); AX.root.add(ORG);
const stl = new STLLoader();
const organM = { stomach: new THREE.MeshPhysicalMaterial({ color: 0xff8090, emissive: 0xff3a5a, emissiveIntensity: 0.35, roughness: 0.35, clearcoat: 0.8, transparent: true, opacity: 0.45, depthWrite: false, side: THREE.DoubleSide }),
  esophagus: new THREE.MeshPhysicalMaterial({ color: 0xff9aa8, emissive: 0xff5a7a, emissiveIntensity: 0.3, roughness: 0.4, transparent: true, opacity: 0.55, depthWrite: false }),
  duodenum: new THREE.MeshPhysicalMaterial({ color: 0xffb08a, emissive: 0xff7a4a, emissiveIntensity: 0.25, roughness: 0.4, transparent: true, opacity: 0.45, depthWrite: false }),
  liver: new THREE.MeshPhysicalMaterial({ color: 0xa8483a, emissive: 0x6a2018, emissiveIntensity: 0.2, roughness: 0.5, transparent: true, opacity: 0.18, depthWrite: false }) };
const GUT = {};
const AXH = (() => { AX.root.position.set(0, 0, 0); AX.root.quaternion.identity(); AX.setPose({ clip: '56_07', from: 0.3, speed: 0 }); AX.root.updateMatrixWorld(true); return AX.headPos().y + 0.1; })();
const SC = 0.001 * AXH / 1.70;
for (const n of ['liver', 'stomach', 'esophagus', 'duodenum']) { const geo = await stl.loadAsync(`./assets/gut/${n}.stl`); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i); p.setXYZ(i, X * SC, (Z - 1122) * SC, -(Y + 70) * SC); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, organM[n]); m.renderOrder = n === 'liver' ? 1 : 3; m.userData.noClip = true; ORG.add(m); GUT[n] = m; }
const STC = (() => { const b = new THREE.Box3().setFromObject(GUT.stomach); return b.getCenter(V()); })();
ORG.position.set(0, 1.08 * AXH / 1.75, 0);
// thick lining: a glowing shell just outside the stomach wall
const LINE = new THREE.Mesh(GUT.stomach.geometry, new THREE.MeshBasicMaterial({ color: 0xffe066, transparent: true, opacity: 0, toneMapped: false, depthWrite: false, side: THREE.BackSide })); LINE.userData.noClip = true; LINE.renderOrder = 4; ORG.add(LINE);
// path the metal takes: down the oesophagus, into the stomach, out through the duodenum
const PATHC = (() => { const eb = new THREE.Box3().setFromObject(GUT.esophagus), db = new THREE.Box3().setFromObject(GUT.duodenum); const ec = eb.getCenter(V()), dc = db.getCenter(V());
  return new THREE.CatmullRomCurve3([V(ec.x, eb.max.y, ec.z), V(ec.x, (eb.max.y + eb.min.y) / 2, ec.z), V(ec.x + 0.01, eb.min.y + 0.01, ec.z), STC.clone().add(V(0.02, 0.02, 0)), STC.clone().add(V(-0.01, -0.03, 0)), dc.clone().add(V(0.02, 0.02, 0)), dc.clone(), dc.clone().add(V(-0.03, -0.08, 0))]); })();
const XBITS = (() => { const g = new THREE.Group(); ORG.add(g); const cs = []; for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.006 + (i % 3) * 0.004, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0xe8fbff, emissive: 0x9fe8ff, emissiveIntensity: 0.9, roughness: 0.05, transparent: true, opacity: 0.75, clearcoat: 1 })); m.userData.noClip = true; m.renderOrder = 5; g.add(m); cs.push(m); }
  return { set(k, t, sp = 0.25) { g.visible = k > 0; cs.forEach((c, i) => { const u = ((i / cs.length) + t * sp) % 1; c.position.copy(PATHC.getPointAt(u)).add(V(Math.sin(i * 3) * 0.006, 0, Math.cos(i * 5) * 0.006)); c.rotation.set(t * 4 + i, i, t * 3); c.scale.setScalar(k); }); } }; })();
const RINGS = (() => { const g = new THREE.Group(); ORG.add(g); const rs = []; for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 48), new THREE.MeshBasicMaterial({ color: 0xffe066, toneMapped: false, transparent: true, depthWrite: false })); r.userData.noClip = true; r.renderOrder = 6; g.add(r); rs.push(r); }
  return { set(k, t) { g.visible = k > 0; rs.forEach((r, i) => { const ph = (t * 1.4 + i / 3) % 1; r.position.copy(STC).add(V(0, 0, 0.02)); r.scale.setScalar(0.03 + ph * 0.12); r.material.opacity = k * (1 - ph); }); } }; })();
const FOOD = (() => { const g = new THREE.Group(); ORG.add(g); const cols = [0xd89a4e, 0x9a4a32, 0x6abf4a, 0xf2d27a]; for (let i = 0; i < 22; i++) { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.009 + (i % 3) * 0.004), std(cols[i % 4], { roughness: 0.6 })); m.userData.noClip = true; m.renderOrder = 2; m.position.copy(STC).add(V(Math.sin(i * 2.3) * 0.03, -0.02 + ((i * 7) % 5) * 0.008, Math.cos(i * 1.7) * 0.02)); g.add(m); } return g; })();
function xBody(t, o = {}) { place(AX, t, XO.clone(), 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); const l = o.lining || 0; LINE.material.opacity = l * (0.55 + 0.25 * Math.sin(t * 8)); LINE.scale.setScalar(1); LINE.position.set(0, 0, 0);
  LINE.scale.setScalar(1 + 0.12 * l); LINE.position.copy(STC).multiplyScalar(-0.12 * l); XBITS.set(o.bits || 0, t, o.sp || 0.25); const sq = o.squeeze || 0; GUT.stomach.scale.set(1 - 0.12 * sq * Math.max(0, Math.sin(t * 6)), 1 - 0.08 * sq * Math.max(0, Math.sin(t * 6 + 1)), 1); GUT.stomach.position.copy(STC).multiplyScalar(1 - GUT.stomach.scale.x).setY(STC.y * (1 - GUT.stomach.scale.y)).setZ(0); organM.stomach.emissiveIntensity = 0.35 + 0.5 * sq * Math.max(0, Math.sin(t * 6)); RINGS.set(o.rings || 0, t); FOOD.visible = !!o.food; }
const stW = () => ORG.localToWorld(STC.clone());

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 120);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'room') { if (window.LAMPH) window.LAMPH.visible = true; LOT.root.visible = AX.root.visible = false; room.visible = w === 'room'; hangar.visible = w === 'hangar'; xr.visible = w === 'xr'; show.visible = w === 'show'; faceKey.intensity = 0;
  MINI.visible = false; heapRoot.visible = false; PLAQ.visible = false; CRUMB.visible = false; FOODP.visible = false; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DOES IT<br>GROWL?</div>`;
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
const plateCam = (t, off, look = V(0, 0.03, 0), fov = 40, roll = 0) => shotCam(PLATE.clone().add(off).add(hand(t, 1)), PLATE.clone().add(look), fov, roll);

// ======================= shots =======================
const FN = [
  // 0 HOOK: X-ray belly, the empty stomach squeezes, gas bubbles shoot through, sound rings pulse out (frame 1); yellow question
  (t, T) => { base(t, 'xr'); xBody(t, { squeeze: 1, bits: 1, sp: 0.5, rings: 1 }); const s = stW(); const k = 1 - Math.exp(-t * 2.2);
    shotCam(L3(s.clone().add(V(0.4, 0.15, 0.9)), s.clone().add(V(0.15, 0.05, 0.5)), k).add(hand(t, 2)), s.clone().add(V(0, 0.02, 0)), 38, 0.05 * (1 - k));
    return { exposure: 1.05, bloom: 0.7, gfx: Q(t) + gfxBox(chip('GRRRR!', '#ffd23f', '#111', 70 * pop(t, 0.4)), 30) }; },
  // 1 about two hours after you eat, your stomach is empty: he sits at an empty plate, the wall clock spins two hours on
  (t, T) => { base(t); window.LAMPH.visible = false; CLOCK.set(1 + 2 * smooth(t / T.dur)); lotSit(t, { look: [0.3, 0.2], blink: blinkAt(t) }); key(LOT, V(0.5, 0.4, 0.8));
    shotCam(L3(V(0.38, 1.25, 1.25), V(0.35, 1.24, 1.0), smooth(t / T.dur)).add(hand(t, 2)), V(0.2, 1.05, -1.0), 44, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip(`+${(2 * smooth(t / T.dur)).toFixed(1)} HOURS`, '#fff', '#111', 66), 8) }; },
  // 2 so its muscles start squeezing to sweep out every leftover crumb: X-ray, squeeze waves, last crumbs pushed out
  (t, T) => { base(t, 'xr'); xBody(t, { squeeze: smooth(range(t, 0.2, 0.5)), bits: 0.6, sp: 0.35 }); const s = stW();
    if (t < T.dur * 0.5) shotCam(L3(s.clone().add(V(0.3, 0.1, 0.6)), s.clone().add(V(0.22, 0.08, 0.46)), smooth(t / (T.dur * 0.5))).add(hand(t, 2)), s.clone(), 38, 0.03);
    else shotCam(L3(s.clone().add(V(-0.3, 0.05, 0.55)), s.clone().add(V(-0.24, 0.04, 0.45)), smooth(range(t, T.dur * 0.5, T.dur * 0.5))).add(hand(t, 2)), s.clone(), 36, -0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('SQUEEZE!', '#ff8090', '#fff', 80 * pop(t, 0.2)), 9) }; },
  // 3 with no food inside they push around air and juices instead: bubbles race through the stomach
  (t, T) => { base(t, 'xr'); xBody(t, { squeeze: 1, bits: 1, sp: 0.55 }); const s = stW();
    shotCam(L3(s.clone().add(V(0.12, 0.22, 0.55)), s.clone().add(V(0.08, 0.16, 0.42)), smooth(t / T.dur)).add(hand(t, 3)), s.clone().add(V(0, 0.02, 0)), 38, 0.02);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(t < T.dur * 0.5 ? chip('AIR', '#7fd8ff', '#062a44', 84 * pop(t, 0.05)) : chip('+ JUICES', '#2fbf5a', '#fff', 72 * pop(t, T.dur * 0.5)), 9) }; },
  // 4 the gas echoes in the empty space like a drum: sound rings boom out of the belly -> he looks down, embarrassed, hands on belly
  (t, T) => { const cut = T.dur * 0.5;
    if (t < cut) { base(t, 'xr'); xBody(t, { squeeze: 1, bits: 0.8, sp: 0.5, rings: 1 }); const s = stW(); shotCam(L3(s.clone().add(V(0.05, 0.05, 0.75)), s.clone().add(V(0.04, 0.04, 0.6)), smooth(t / cut)).add(hand(t, 4)), s.clone(), 40, 0.04);
      return { exposure: 1.05, bloom: 0.8, gfx: gfxBox(chip('BOOM BOOM', '#ffd23f', '#111', 70 * pop(t, 0.05)), 9) }; }
    const u = t - cut; base(t); CLOCK.set(3); lotSit(t, { worry: 0.8, brow: 0.5, look: [0, -0.6], blink: 0 }); bellyHands(LOT); const hp = key(LOT, V(0.5, 0.4, 0.8));
    shotCam(L3(hp.clone().add(V(0.45, -0.02, 1.15)), hp.clone().add(V(0.36, -0.03, 0.95)), smooth(u / (T.dur - cut))).add(hand(t, 4)), hp.clone().add(V(0, -0.17, 0)), 40, 0.03);
    return { exposure: 1.0, gfx: gfxBox(chip('GRRRR...', '#ff8a1a', '#fff', 72 * pop(u, 0.05)), 8) }; },
  // 5 doctors call it borborygmi: big word card over the X-ray belly
  (t, T) => { base(t, 'xr'); xBody(t, { squeeze: 0.7, bits: 0.6, sp: 0.4, rings: 0.6 }); const s = stW(); shotCam(L3(s.clone().add(V(-0.35, 0.2, 0.8)), s.clone().add(V(-0.28, 0.16, 0.66)), smooth(t / T.dur)).add(hand(t, 2)), s.clone(), 40, -0.02);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('BOR-BOR-YG-MI', '#fff', '#a51c30', 64 * pop(t, 0.1)), 9) }; },
  // 6 it happens when you are full too, but the food muffles it: full plate eaten -> X-ray stomach full of food, rings small and soft
  (t, T) => { const cut = T.dur * 0.45;
    if (t < cut) { base(t); heapRoot.visible = false; FOODP.visible = true; CLOCK.set(4); lotSit(t, { smile: 0.7, jaw: 0.2 * Math.abs(Math.sin(t * 9)), look: [0, -0.2], blink: blinkAt(t) }); const hp = key(LOT, V(0.5, 0.4, 0.8));
      shotCam(L3(hp.clone().add(V(-0.45, 0.02, 1.25)), hp.clone().add(V(-0.38, 0.0, 1.05)), smooth(t / cut)).add(hand(t, 2)), hp.clone().add(V(0, -0.2, 0.25)), 44, -0.02);
      return { exposure: 1.0, gfx: gfxBox(chip('FULL', '#2fbf5a', '#fff', 80 * pop(t, 0.05)), 8) }; }
    const u = t - cut; base(t, 'xr'); xBody(t, { squeeze: 0.4, bits: 0, rings: 0.25, food: 1 }); const s = stW(); shotCam(L3(s.clone().add(V(0.3, 0.1, 0.6)), s.clone().add(V(0.24, 0.08, 0.5)), smooth(u / (T.dur - cut))).add(hand(t, 2)), s.clone(), 38, 0.02);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('MUFFLED', '#555', '#fff', 72 * pop(u, 0.05)), 9) }; },
  // 7 so the next time you hear that rumble... (loops into the hook): he looks down at his belly again, hands on it
  (t, T) => { base(t); CLOCK.set(6); lotSit(t, { worry: 0.6, look: [0, -0.6], blink: 0 }); bellyHands(LOT); const hp = key(LOT, V(0.5, 0.4, 0.8));
    shotCam(L3(hp.clone().add(V(0.08, 0.0, 1.2)), hp.clone().add(V(0.06, -0.02, 0.95)), smooth(t / T.dur)).add(hand(t, 2)), hp.clone().add(V(0, -0.18, 0.05)), 40, 0.02);
    return { exposure: 1.0 }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.4, 0.85], [3.1, 0.88]], 1: [[1.9, 0.85]], 2: [[1.2, 0.9], [3.6, 0.9]], 3: [[1.4, 0.88], [2.9, 0.88]], 6: [[1.0, 0.9], [3.4, 0.9]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { LOT, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
