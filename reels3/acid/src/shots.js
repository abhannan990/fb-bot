// "Why Your Stomach Doesn't Digest Itself" (What If). Facts: Live Science, Scientific American, UAF Alaska Science Forum: hydrochloric acid strong enough
// to dissolve metal; thick alkaline mucus rich in bicarbonate (= baking soda) buffers it; mucus constantly renewed; the lining cells are replaced every few
// days; when the barrier breaks, acid + pepsin make an ulcer. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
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
for (const n of ['wooden_bookshelf_worn', 'ceramic_vase_03'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_grandpa'], okClips);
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

const PH2 = {};
for (const n of ['WoodenTable_01', 'wooden_barrels_01', 'wooden_lantern_01', 'wooden_bowl_01', 'wooden_crate_01', 'binder_notebook'])
  PH2[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const prop2 = (n, pos, ry = 0, s = 1) => { const o = PH2[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s); o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0xdfeef5);
const skyDome = (grp, top, mid, bot) => { const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(0.5, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false, fog: false })); grp.add(m); return m; };

// ======================= 1. fort infirmary (1820s, bright whitewashed plaster, timber beams, lake window) =======================
const room = new THREE.Group(); scene.add(room);
const ROOM = { x0: -2.0, x1: 2.0, z0: -1.6, z1: 2.0, h: 2.6 };
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.6), pbr('wood_planks_dirt', 2, { roughness: 0.7, color: 0xe2c49a })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0.2); fl.receiveShadow = true; room.add(fl);
  const wallM = new THREE.MeshStandardMaterial({ color: 0xf6ecd8, normalMap: tex('./assets/ph/tex/white_plaster_rough_01/nor_gl.jpg', 2), roughness: 0.95 });
  const wall = (w, h, pos, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), wallM); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; room.add(m); return m; };
  // back wall with a window (x 0.3 .. 1.5, y 0.9 .. 2.1)
  wall(2.3, ROOM.h, [-0.85, ROOM.h / 2, ROOM.z0], 0); wall(0.5, ROOM.h, [1.75, ROOM.h / 2, ROOM.z0], 0); wall(1.2, 0.9, [0.9, 0.45, ROOM.z0], 0); wall(1.2, 0.5, [0.9, 2.35, ROOM.z0], 0);
  wall(3.6, ROOM.h, [ROOM.x0, ROOM.h / 2, 0.2], Math.PI / 2); wall(3.6, ROOM.h, [ROOM.x1, ROOM.h / 2, 0.2], -Math.PI / 2); wall(4, ROOM.h, [0, ROOM.h / 2, ROOM.z1], Math.PI);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.6), std(0xf6efe0, { roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, ROOM.h, 0.2); room.add(ce);
  const beamM = std(0x6b4a2e, { roughness: 0.8 });
  for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(4, 0.16, 0.14), beamM); b.position.set(0, ROOM.h - 0.08, -1.2 + i * 0.95); room.add(b); }
  for (const x of [-1.9, -0.2, 1.9]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.14, ROOM.h, 0.1), beamM); p.position.set(x, ROOM.h / 2, ROOM.z0 + 0.05); room.add(p); }
  // lake + sky outside the window
  const [c, x] = canvas(512, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#5aa8ec'); g.addColorStop(0.5, '#bfe2fb'); g.addColorStop(0.52, '#3f8fc8'); g.addColorStop(1, '#2b6fa8'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.fillStyle = '#3d7a3a'; x.beginPath(); x.moveTo(0, 262); for (let i = 0; i <= 512; i += 32) x.lineTo(i, 250 - 18 * Math.abs(Math.sin(i * 0.02))); x.lineTo(512, 268); x.lineTo(0, 268); x.fill();
  for (let i = 0; i < 6; i++) { x.fillStyle = 'rgba(255,255,255,0.9)'; for (let k = 0; k < 5; k++) { x.beginPath(); x.arc(40 + i * 90 + k * 18, 70 + (i % 3) * 40, 18 + (k % 2) * 8, 0, 7); x.fill(); } }
  const out = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshBasicMaterial({ map: tx(c) })); out.position.set(0.9, 1.4, ROOM.z0 - 1.5); room.add(out);
  const fm = std(0x7a5636, { roughness: 0.6 });
  for (const [w, h, px, py] of [[1.26, 0.07, 0.9, 0.9], [1.26, 0.07, 0.9, 2.1], [0.07, 1.26, 0.3, 1.5], [0.07, 1.26, 1.5, 1.5], [0.04, 1.2, 0.9, 1.5], [1.2, 0.04, 0.9, 1.5]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), fm); m.position.set(px, py, ROOM.z0); room.add(m); }
}
// cot (wooden frame, white linen) + table with lantern, bowl, notebook
const COT = V(-0.55, 0, -0.75);
{ const wm = std(0x7a5636, { roughness: 0.65 }); const fr = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.36, 1.9, 2, 0.02), wm); fr.position.set(COT.x, 0.18, COT.z); fr.castShadow = fr.receiveShadow = true; room.add(fr);
  const ma = new THREE.Mesh(new RoundedBoxGeometry(0.94, 0.1, 1.84, 3, 0.04), std(0xf4f1ea, { roughness: 0.95 })); ma.position.set(COT.x, 0.41, COT.z); ma.castShadow = ma.receiveShadow = true; room.add(ma);
  const bl = new THREE.Mesh(new RoundedBoxGeometry(0.96, 0.03, 0.9, 2, 0.012), std(0xb83a32, { roughness: 0.95 })); bl.position.set(COT.x, 0.47, COT.z - 0.45); room.add(bl);
  const pi = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.1, 0.3, 3, 0.05), std(0xffffff, { roughness: 1 })); pi.position.set(COT.x, 0.51, COT.z - 0.75); room.add(pi); }
const TBL = V(0.75, 0, -0.55);
room.add(prop2('WoodenTable_01', [TBL.x, 0, TBL.z], 0, 1));
const TTOP = (() => { const b = new THREE.Box3().setFromObject(room.children[room.children.length - 1]); return b.max.y; })();
room.add(prop2('wooden_lantern_01', [TBL.x + 0.35, TTOP, TBL.z - 0.15], 0, 1), prop2('wooden_bowl_01', [TBL.x - 0.3, TTOP, TBL.z - 0.05], 0, 1), prop2('binder_notebook', [TBL.x + 0.05, TTOP, TBL.z + 0.1], 0.3, 1));
room.add(prop('wooden_bookshelf_worn', [1.75, 0, 0.6], -Math.PI / 2, 1));
const sun = new THREE.DirectionalLight(0xfff0d6, 3.2); sun.position.set(2.2, 4.0, -4.5); sun.target.position.set(-0.6, 0.6, 0.6); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 14 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.02; room.add(sun, sun.target);
room.add(new THREE.HemisphereLight(0xfff6ea, 0xd8c6a8, 1.4));
{ const f = new THREE.PointLight(0xfff2e0, 1.4, 7, 1.4); f.position.set(0.4, 2.2, 1.2); room.add(f); }
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);

// ======================= 2. fur trading post outside (log wall, lake, barrels) + musket =======================
const OO = V(0, 0, -40);
const outW = new THREE.Group(); outW.position.copy(OO); scene.add(outW);
skyDome(outW, '#3f8fe0', '#a9d6f7', '#e9f4ff');
{ const gr = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), pbr('sparse_grass', 10, { color: 0xc8d8a0 })); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; outW.add(gr);
  const lm = pbr('japanese_cedar_planks', 1, { color: 0xb58a5c, roughness: 0.8 });
  for (let i = 0; i < 12; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 6, 24), lm); l.rotation.z = Math.PI / 2; l.position.set(0, 0.11 + i * 0.21, -1.4); l.castShadow = l.receiveShadow = true; outW.add(l); }
  const sign = (() => { const [c, x] = canvas(1024, 256); x.fillStyle = '#6b4a2e'; x.fillRect(0, 0, 1024, 256); x.strokeStyle = '#3a2614'; x.lineWidth = 14; x.strokeRect(10, 10, 1004, 236);
    x.fillStyle = '#f6e7c4'; x.font = `900 92px ${FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('FUR TRADING POST', 512, 132); return tx(c); })();
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.4), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.8 })); sg.position.set(-0.3, 2.0, -1.27); outW.add(sg);
  outW.add(prop2('wooden_crate_01', [-1.1, 0, -0.9], 0.2, 1));
  const s = new THREE.DirectionalLight(0xfff0d6, 3.0); s.position.set(3, 5, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); outW.add(s, s.target);
  outW.add(new THREE.HemisphereLight(0xeaf6ff, 0x8a7a5a, 1.5)); }
const KEG = (() => { const g = new THREE.Group(); g.position.set(0.1, 0, -0.5); outW.add(g); const w = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.24, 0.82, 32), pbr('japanese_cedar_planks', 1, { color: 0xa0703f, roughness: 0.7 })); w.position.y = 0.41; g.add(w);
  for (const y of [0.1, 0.4, 0.72]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.262, 0.012, 8, 40), std(0x34373c, { metalness: 0.7, roughness: 0.4 })); b.rotation.x = Math.PI / 2; b.position.y = y; g.add(b); }
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.02, 32), std(0x8a5a32, { roughness: 0.7 })); lid.position.y = 0.82; g.add(lid); g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return g; })();
const MUSKET = (() => { const g = new THREE.Group(); const wood = std(0x6a3d1e, { roughness: 0.55 }), iron = std(0x2b2d31, { metalness: 0.8, roughness: 0.35 }), brass = std(0xc9a14a, { metalness: 0.9, roughness: 0.3 });
  const stock = new THREE.Mesh(new RoundedBoxGeometry(0.72, 0.05, 0.04, 2, 0.012), wood); stock.position.x = -0.1; g.add(stock);
  const butt = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.13, 0.045, 3, 0.02), wood); butt.position.set(-0.5, -0.035, 0); butt.rotation.z = 0.12; g.add(butt);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.013, 0.95, 20), iron); bar.rotation.z = Math.PI / 2; bar.position.set(0.5, 0.03, 0); g.add(bar);
  const lock = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.035, 0.012, 2, 0.004), iron); lock.position.set(-0.17, 0.0, 0.026); g.add(lock);
  const ham = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.006, 8, 16, Math.PI), iron); ham.position.set(-0.19, 0.035, 0.026); g.add(ham);
  for (const x of [0.15, 0.55]) { const b = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.004, 8, 20), brass); b.rotation.y = Math.PI / 2; b.position.set(x, 0.03, 0); g.add(b); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.position.set(0.0, 0.865, -0.5); g.rotation.set(0, -0.6, 0); outW.add(g);
  const muzzle = V(0.98, 0.03, 0);
  const flash = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffd27a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); flash.position.copy(muzzle); g.add(flash);
  const pl = new THREE.PointLight(0xffb040, 0, 6, 1.5); pl.position.copy(muzzle); g.add(pl);
  const smoke = []; const sm = new THREE.MeshStandardMaterial({ color: 0xe8e8e8, transparent: true, opacity: 0, depthWrite: false, roughness: 1 });
  for (let i = 0; i < 16; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), sm.clone()); g.add(p); smoke.push(p); }
  return { g, muzzleW() { g.updateMatrixWorld(true); return g.localToWorld(muzzle.clone()); }, fire(k) { const f = k > 0 && k < 0.4 ? 1 - k / 0.4 : 0; flash.scale.set(0.12 + 0.35 * (1 - f), 0.1 + 0.12 * (1 - f), 0.1 + 0.12 * (1 - f)); flash.position.copy(muzzle).add(V(flash.scale.x * 0.8, 0, 0)); flash.material.opacity = f; pl.intensity = 40 * f;
    smoke.forEach((p, i) => { const a = clamp(k * 1.1 - i * 0.015); const d = 0.05 + a * (0.4 + (i % 4) * 0.12); p.position.set(muzzle.x + d, muzzle.y + Math.sin(i * 2.1) * 0.05 * a + a * 0.08, Math.cos(i * 1.7) * 0.06 * a);
      p.scale.setScalar(0.03 + a * (0.1 + (i % 3) * 0.04)); p.material.opacity = k > 0 ? 0.7 * (1 - a) * clamp(a * 8) : 0; }); } }; })();

// ======================= 3. X-ray body world (see-through Alexis + real stomach anatomy) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#3f8fe0'); g.addColorStop(0.5, '#1d5cb0'); g.addColorStop(1, '#0d2f6e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(160,210,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); }

// ======================= 4. graveyard (sunny, green, white fence) =======================
const GO = V(40, 0, 0);
const gw = new THREE.Group(); gw.position.copy(GO); scene.add(gw);
skyDome(gw, '#3f8fe0', '#a9d6f7', '#eef8ff');
{ const gr = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), pbr('leafy_grass', 12, { color: 0xb8d890 })); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; gw.add(gr);
  const wm = std(0xffffff, { roughness: 0.6 });
  for (let i = -14; i <= 14; i++) { if (i === 3 || i === 4) continue; const p = new THREE.Mesh(new RoundedBoxGeometry(0.08, 0.9, 0.03, 2, 0.01), wm); p.position.set(i * 0.16, 0.45, 2.3); p.castShadow = true; gw.add(p); }
  for (const y of [0.3, 0.7]) { for (const [a, b] of [[-14, 2], [5, 14]]) { const r = new THREE.Mesh(new THREE.BoxGeometry((b - a) * 0.16 + 0.08, 0.06, 0.02), wm); r.position.set((a + b) / 2 * 0.16, y, 2.28); gw.add(r); } }
  const tree = new THREE.Group(); tree.position.set(-1.6, 0, -1.6); gw.add(tree); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 2.2, 16), std(0x6b4a2e)); tr.position.y = 1.1; tree.add(tr);
  for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.6 + (i % 3) * 0.15, 20, 14), std([0x3f8f3a, 0x4c9a40, 0x2f7a35][i % 3], { roughness: 0.8 })); l.position.set(Math.sin(i * 2.4) * 0.6, 2.2 + (i % 3) * 0.35, Math.cos(i * 2.4) * 0.6); l.castShadow = true; tree.add(l); }
  const s = new THREE.DirectionalLight(0xfff0d6, 3.0); s.position.set(3, 5, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); gw.add(s, s.target);
  gw.add(new THREE.HemisphereLight(0xeaf6ff, 0x6a8a4a, 1.5)); }
const STONE = (() => { const [c, x] = canvas(512, 640); x.fillStyle = '#c9ccce'; x.fillRect(0, 0, 512, 640); for (let i = 0; i < 2500; i++) { x.fillStyle = `rgba(${90 + (i % 60)},${90 + (i % 60)},${95 + (i % 60)},0.12)`; x.fillRect((i * 97) % 512, (i * 53) % 640, 3, 3); }
  x.fillStyle = '#33363a'; x.textAlign = 'center'; x.font = `900 46px ${FONT}`; x.fillText('ALEXIS', 256, 230); x.fillText('ST. MARTIN', 256, 290); x.font = `800 52px ${FONT}`; x.fillText('1802 - 1880', 256, 390);
  x.strokeStyle = '#55595e'; x.lineWidth = 8; x.beginPath(); x.moveTo(256, 60); x.lineTo(256, 160); x.moveTo(215, 95); x.lineTo(297, 95); x.stroke();
  const st = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.78, 0.12, 4, 0.05), [std(0xc4c7ca), std(0xc4c7ca), std(0xc4c7ca), std(0xc4c7ca), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.8 }), std(0xc4c7ca)]);
  st.position.set(0, 0.39, 0); st.castShadow = st.receiveShadow = true; gw.add(st);
  for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 8), std([0xff5a5a, 0xffd23f, 0xffffff, 0xc86aff][i % 4], { roughness: 0.7 })); f.position.set(-0.3 + (i % 7) * 0.1, 0.05 + (i % 2) * 0.03, 0.15 + Math.floor(i / 7) * 0.08); gw.add(f); }
  return st; })();
const BAG = new THREE.Mesh(new RoundedBoxGeometry(0.36, 0.24, 0.16, 3, 0.04), std(0x1d1a18, { roughness: 0.45 })); BAG.position.set(0.9, 0.12, 2.65); BAG.castShadow = true; gw.add(BAG);

// ======================= people =======================
const ALEX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(ALEX.root);
const DOC = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(DOC.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fdcff);
ALEX.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xe8dcc0); o.material.roughness = 0.95; o.material.needsUpdate = true; } });
DOC.root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (/nipple/i.test(m.name)) { m.colorWrite = false; m.depthWrite = false; } if (o.isMesh && /pants_wool|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.aoMap = null; o.material.roughnessMap = null; o.material.metalnessMap = null; } if (o.isMesh && /pants_wool/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x3a3530); o.material.roughness = 0.9; o.material.needsUpdate = true; } if (o.isMesh && /sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x2c3444); o.material.roughness = 0.8; o.material.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += objectNormal * 0.006;'); }; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// anatomy (BodyParts3D, mm, X = body left, Y = back(+)/front(-), Z = up) -> metres in AX's local space
const ORG = new THREE.Group(); AX.root.add(ORG);
const stl = new STLLoader();
const organM = { stomach: new THREE.MeshPhysicalMaterial({ color: 0xff8090, emissive: 0xff3a5a, emissiveIntensity: 0.35, roughness: 0.35, clearcoat: 0.8, transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide }),
  esophagus: new THREE.MeshPhysicalMaterial({ color: 0xff9aa8, emissive: 0xff5a7a, emissiveIntensity: 0.3, roughness: 0.4, transparent: true, opacity: 0.6, depthWrite: false }),
  duodenum: new THREE.MeshPhysicalMaterial({ color: 0xffb08a, emissive: 0xff7a4a, emissiveIntensity: 0.25, roughness: 0.4, transparent: true, opacity: 0.45, depthWrite: false }),
  liver: new THREE.MeshPhysicalMaterial({ color: 0xa8483a, emissive: 0x6a2018, emissiveIntensity: 0.2, roughness: 0.5, transparent: true, opacity: 0.22, depthWrite: false }) };
const GUT = {};
const AXH = (() => { AX.root.position.set(0, 0, 0); AX.root.quaternion.identity(); AX.setPose({ clip: '56_07', from: 0.3, speed: 0 }); AX.root.updateMatrixWorld(true); return AX.headPos().y + 0.1; })();
const SC = 0.001 * AXH / 1.70;
for (const n of ['liver', 'stomach', 'esophagus', 'duodenum']) { const geo = await stl.loadAsync(`./assets/gut/${n}.stl`); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i); p.setXYZ(i, X * SC, (Z - 1122) * SC, -(Y + 70) * SC); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, organM[n]); m.renderOrder = n === 'liver' ? 1 : 3; m.userData.noClip = true; ORG.add(m); GUT[n] = m; }
const STC = (() => { const b = new THREE.Box3().setFromObject(GUT.stomach); return b.getCenter(V()); })();   // stomach centre in ORG space (before ORG offset)
const ORGY = +(QS.get('orgy') || 1.08) * AXH / 1.75, ORGZ = +(QS.get('orgz') || 0.0);
ORG.position.set(0, ORGY, ORGZ);
// the hole: on his left side, just below the ribs, through the skin into the stomach wall
const HOLE = STC.clone().add(V(0.075, -0.01, 0.085));
const holeG = new THREE.Group(); ORG.add(holeG); holeG.position.copy(HOLE); holeG.lookAt(ORG.localToWorld(HOLE.clone().add(V(0.5, 0, 1))));
const holeRing = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.003, 12, 40), new THREE.MeshBasicMaterial({ color: 0xffb040, toneMapped: false, transparent: true })); holeG.add(holeRing); holeRing.userData.noClip = true;
const holePulse = new THREE.Mesh(new THREE.RingGeometry(0.85, 1, 48), new THREE.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); holeG.add(holePulse); holePulse.userData.noClip = true;
// food on a string (X-ray copy inside the stomach + a real copy in the room)
function meatChunk(s = 1) { const g = new THREE.Group(); const geo = new THREE.SphereGeometry(0.03 * s, 32, 20), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); const n = 1 + 0.12 * Math.sin(v.x * 260 / s + v.y * 90 / s) * Math.sin(v.z * 210 / s); p.setXYZ(i, v.x * n * 1.3, v.y * n * 0.8, v.z * n); }
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, std(0x9a4a32, { roughness: 0.55 })); g.add(m);
  const fat = new THREE.Mesh(new THREE.TorusGeometry(0.026 * s, 0.006 * s, 8, 24, Math.PI), std(0xf4e2c8, { roughness: 0.6 })); fat.rotation.x = Math.PI / 2; fat.scale.set(1.25, 1, 1); g.add(fat);
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.006 * s, 10, 8), std(0xf8f4ea, { roughness: 1 })); knot.position.y = 0.024 * s; g.add(knot); g.userData.knot = V(0, 0.024 * s, 0); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
const MX = meatChunk(0.9); ORG.add(MX); MX.traverse(o => { if (o.isMesh) { o.renderOrder = 2; o.userData.noClip = true; } });
const strM = new THREE.MeshStandardMaterial({ color: 0xfff6e0, roughness: 1, emissive: 0x605a48 });
const strand = (parent) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.0016, 0.0016, 1, 6), strM); parent.add(m); m.userData.noClip = true; m.renderOrder = 2;
  return (a, b) => { m.visible = true; m.position.copy(a).lerp(b, 0.5); m.scale.set(1, Math.max(0.0001, a.distanceTo(b)), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); }; };
const sIn = strand(ORG), sOut = strand(ORG);
const bubbles = (() => { const g = new THREE.Group(); ORG.add(g); const bs = []; const bm = new THREE.MeshBasicMaterial({ color: 0xd8ff6a, transparent: true, opacity: 0.8, toneMapped: false, depthWrite: false });
  for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.004 + (i % 3) * 0.002, 10, 8), bm); b.userData.noClip = true; b.renderOrder = 4; g.add(b); bs.push(b); }
  return { set(k, t) { g.visible = k > 0; bs.forEach((b, i) => { const ph = (t * 0.6 + i * 0.137) % 1; b.position.copy(STC).add(V(Math.sin(i * 2.3) * 0.035, -0.035 + ph * 0.06, Math.cos(i * 1.7) * 0.03)); b.scale.setScalar(k * (1 - ph * 0.5)); }); } }; })();
// one call positions the X-ray food: k = 0 outside, 1 inside; left = how much of the food is left
function xFood(t, k, left = 1, swing = 1) { const inside = STC.clone().add(V(0.01 + Math.sin(t * 3) * 0.006 * swing, -0.005, 0.01)); const outside = HOLE.clone().add(V(0.05, 0.03, 0.05));
  const at = L3(outside, inside, smooth(k)); MX.position.copy(at).sub(V(0, 0.024 * 0.7, 0)); MX.rotation.z = Math.sin(t * 3) * 0.2 * swing; MX.scale.setScalar(0.35 + 0.65 * left);
  const knot = MX.position.clone().add(V(0, 0.024 * 0.7 * (0.35 + 0.65 * left), 0)); const far = HOLE.clone().add(V(0.25, 0.35, 0.3));
  if (k > 0.35) { sIn(knot, HOLE); sOut(HOLE, far); } else { sIn(knot, far); sOut(far, far.clone().add(V(0, 0.001, 0))); } }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, w = 'room') { ALEX.root.visible = DOC.root.visible = AX.root.visible = false; room.visible = w === 'room'; xr.visible = w === 'xr'; outW.visible = w === 'out'; gw.visible = w === 'grave';
  faceKey.intensity = 0; bubbles.set(0, t); holePulse.material.opacity = 0; holeRing.material.opacity = 0; MUSKET.fire(-1); MX.visible = false; if (typeof lab2 !== 'undefined') { lab2.visible = w === 'lab2'; wall.visible = w === 'wall'; SODA.visible = false; POWDER.forEach(p => p.visible = false); } }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DOESN'T<br>IT EAT YOU?</div>`;
// X-ray body: AX stands idle in the X-ray world; organs follow its root
function xBody(t) { place(AX, t, XO.clone(), 0, '56_07', 0.3, 0.35); holeG.visible = false; ORG.children.forEach(o => { if (o.isMesh && o.geometry.type === 'CylinderGeometry') o.visible = false; }); AX.root.updateMatrixWorld(true); }
const stW = () => ORG.localToWorld(STC.clone());
const xCam = (off, lookOff, fov = 34, roll = 0) => { const s = stW(); shotCam(s.clone().add(off), s.clone().add(lookOff), fov, roll); };
const ASEAT = W2(V(0, 0, 0.32), COT);
function docHold(top) { DOC.reach('r', top); const hb = DOC.B.RightHand; hb.rotateX(+(QS.get('hx') || 0)); hb.rotateZ(+(QS.get('hz') || 1.3)); hb.rotateY(+(QS.get('hy') || 0)); DOC.root.updateMatrixWorld(true);
  const q = hb.getWorldQuaternion(new THREE.Quaternion()); return hb.getWorldPosition(V()).add(V(+(QS.get('fx') || 0), +(QS.get('fl') || 0.08), +(QS.get('fz') || 0.03)).applyQuaternion(q)); }
function alexSit(t, o = {}) { place(ALEX, t, ASEAT, 0, '13_04', 3.8, 0.4, { seat: { ref: 4.0, y: 0.5 } }); ALEX.root.updateMatrixWorld(true);
  if (o.hold) { const c = ALEX.B.Spine.getWorldPosition(V()); ALEX.reach('l', c.clone().add(V(0.15, 0.06, 0.13))); ALEX.B.LeftHand.rotateZ(-1.0); } }

// ======================= A. bright lab bench: a steel nail fizzing in a beaker of green acid =======================
const LB = V(80, 0, 0);
const lab2 = new THREE.Group(); lab2.position.copy(LB); scene.add(lab2);
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#fff7e6'); g.addColorStop(1, '#ffd9a8'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  lab2.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  const top = new THREE.Mesh(new RoundedBoxGeometry(2.4, 0.06, 1.2, 3, 0.02), std(0xc89a64, { roughness: 0.55 })); top.position.set(0, 0.87, 0); top.receiveShadow = true; lab2.add(top);
  const s2 = new THREE.DirectionalLight(0xffffff, 2.6); s2.position.set(1, 4, 3); s2.castShadow = true; s2.shadow.mapSize.set(2048, 2048); Object.assign(s2.shadow.camera, { left: -1.5, right: 1.5, top: 1.5, bottom: -1.5 }); lab2.add(s2, s2.target);
  lab2.add(new THREE.HemisphereLight(0xffffff, 0x8a7a6a, 1.8)); }
const BKY = 0.9;
const beaker = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.2, 40, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 0.9, roughness: 0.05, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false }));
beaker.position.set(0, BKY + 0.1, 0); beaker.renderOrder = 6; lab2.add(beaker);
const liquid = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.066, 0.14, 40), new THREE.MeshPhysicalMaterial({ color: 0x9cff3a, emissive: 0x4adf10, emissiveIntensity: 0.5, roughness: 0.1, transparent: true, opacity: 0.55, depthWrite: false }));
liquid.position.set(0, BKY + 0.07, 0); liquid.renderOrder = 5; lab2.add(liquid);
const NAIL = new THREE.Group(); lab2.add(NAIL);
{ const st = std(0xa8b2bc, { metalness: 0.35, roughness: 0.3 }); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.2, 16), st); NAIL.add(sh);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.006, 0.02, 16), st); tip.position.y = -0.11; tip.rotation.x = Math.PI; NAIL.add(tip);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.006, 24), st); hd.position.y = 0.102; NAIL.add(hd); NAIL.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
NAIL.position.set(0.012, BKY + 0.1, 0); NAIL.rotation.z = 0.25;
const FIZZ = []; { const fm = new THREE.MeshBasicMaterial({ color: 0xeaffc0, transparent: true, opacity: 0.85, toneMapped: false, depthWrite: false });
  for (let i = 0; i < 46; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.002 + (i % 3) * 0.0015, 10, 8), fm); b.userData = { ph: (i * 0.137) % 1, a: i * 2.4, r: 0.004 + (i % 4) * 0.004 }; b.renderOrder = 7; lab2.add(b); FIZZ.push(b); } }
function fizz(t, k, gone = 0) { NAIL.visible = gone < 1; NAIL.scale.set(1 - 0.5 * k, 1 - 0.35 * k, 1 - 0.5 * k); NAIL.position.y = BKY + 0.12 - 0.02 * k; FIZZ.forEach(b => b.visible = gone < 1 || Math.sin(b.userData.a * 7) > 0.6); FIZZ.forEach(b => { const u = (t * 1.4 + b.userData.ph) % 1; b.position.set(0.012 + Math.cos(b.userData.a) * b.userData.r + 0.02 * u * Math.sin(b.userData.a), BKY + 0.03 + u * 0.11, Math.sin(b.userData.a) * b.userData.r); b.scale.setScalar(0.6 + u); }); }

// ======================= B. stomach wall cross-section (acid on top, mucus shield, living cells below) =======================
const WO = V(120, 0, 0);
const wall = new THREE.Group(); wall.position.copy(WO); scene.add(wall);
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#3a0e1a'); g.addColorStop(1, '#7a2a3a'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  wall.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  wall.add(new THREE.HemisphereLight(0xfff0f0, 0x502030, 2.2)); const d = new THREE.DirectionalLight(0xffffff, 2.2); d.position.set(1, 3, 3); wall.add(d); }
// living cells: a row of plump pink cells (3 deep, 9 wide), new cells grow up from the bottom row
const CELLS = []; const cellM = (c) => new THREE.MeshPhysicalMaterial({ color: c, emissive: 0xff4a6a, emissiveIntensity: 0.15, roughness: 0.4, clearcoat: 0.6 });
for (let i = 0; i < 9; i++) for (let j = 0; j < 1; j++) { const m = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.13, 0.2, 4, 0.035), cellM(0xff9aa8)); m.position.set(-0.44 + i * 0.11, 0.07, -0.04); wall.add(m); CELLS.push({ m, i, j });
  const nuc = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), std(0x8a2a5a)); nuc.position.set(0, 0, 0.1); m.add(nuc); }
// mucus shield: a wobbly translucent pale slab on top of the cells, with white bicarbonate specks
const mucM = new THREE.MeshPhysicalMaterial({ color: 0xdff4ff, emissive: 0x9fd8ff, emissiveIntensity: 0.25, roughness: 0.15, transparent: true, opacity: 0.6, depthWrite: false, clearcoat: 1 });
const MUCL = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.09, 0.24, 3, 0.02), mucM), MUCR = MUCL.clone(), MUCF = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.09, 0.24, 3, 0.02), mucM); [MUCL, MUCR, MUCF].forEach(m => { m.position.set(0, 0.185, -0.04); m.renderOrder = 4; wall.add(m); });
const SPECK = []; for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); m.position.set(-0.48 + ((i * 37) % 96) / 100, 0.16 + ((i * 13) % 5) / 100, -0.14 + ((i * 7) % 22) / 100); m.renderOrder = 5; wall.add(m); SPECK.push(m); }
// acid pool above + falling acid drops
const ACID = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.16, 0.24), new THREE.MeshPhysicalMaterial({ color: 0x9cff3a, emissive: 0x5adf20, emissiveIntensity: 0.45, roughness: 0.1, transparent: true, opacity: 0.4, depthWrite: false }));
ACID.position.set(0, 0.31, -0.04); ACID.renderOrder = 3; wall.add(ACID);
const DROPS = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.014, 14, 10), new THREE.MeshBasicMaterial({ color: 0xb8ff40, toneMapped: false, transparent: true })); m.userData = { x: -0.42 + i * 0.065, ph: (i * 0.29) % 1 }; m.renderOrder = 6; wall.add(m); DROPS.push(m); }
// drops fall from the acid; 'stop' = neutralised at the mucus (turn white, pop); 'leak' = some get through and burn cells; gap = hole in the mucus (ulcer)
function drops(t, mode = 'stop', rate = 1) { DROPS.forEach((d, i) => { const u = (t * 0.7 * rate + d.userData.ph) % 1; const through = mode === 'leak' && i % 4 === 1 || mode === 'ulcer' && Math.abs(d.userData.x) < 0.06;
  const stopY = 0.23, endY = through ? 0.1 : stopY; const y = lerp(0.3, endY, Math.min(1, u / 0.6)); d.position.set(d.userData.x, y, 0.03);
  const hit = u > 0.6; d.material.color.setHex(hit && !through ? 0xffffff : 0xb8ff40); d.scale.setScalar(hit ? (through ? 1.2 : 1 + (u - 0.6) * 3) : 1); d.material.opacity = hit ? Math.max(0, 1 - (u - 0.6) * 2.5) : 1; }); }
function mucus(t, gap = 0) { MUCF.visible = gap <= 0; MUCL.visible = MUCR.visible = gap > 0; MUCF.position.y = 0.185 + 0.004 * Math.sin(t * 3); const g = 0.07 * gap, w = 0.5 - g; [[MUCL, -1], [MUCR, 1]].forEach(([m, sg]) => { m.scale.x = w / 0.5; m.position.x = sg * (g + w / 2); m.position.y = 0.185 + 0.004 * Math.sin(t * 3 + sg); });
  SPECK.forEach(s => s.visible = Math.abs(s.position.x) > g + 0.01); }
// burn: cells under the leak points turn dark brown; regrow: fresh bright cells rise from below and push burned ones up and away; ulcer: a crater in the middle
function cells(t, burn = 0, regrow = 0, ulcer = 0) { CELLS.forEach(({ m, i, j }) => { const x = -0.44 + i * 0.11; const hit = (i % 4 === 1) ? burn : 0; const crater = ulcer * Math.exp(-(x * x) / 0.01);
  m.material.color.setHex(crater > 0.4 ? 0x7a1414 : hit > 0.5 ? 0x5a2418 : 0xff9aa8); m.material.emissiveIntensity = crater > 0.4 ? 0 : 0.15;
  const fresh = hit > 0.5 ? smooth(regrow) : 0; m.scale.set(1, 1 - 0.6 * crater, 1); m.position.y = 0.07 - 0.039 * crater;
  if (hit > 0.5 && regrow > 0) { m.material.color.lerpColors(new THREE.Color(0x5a2418), new THREE.Color(0xffb0c0), smooth(regrow)); m.material.emissiveIntensity = 0.15 + 0.6 * Math.max(0, Math.sin(regrow * Math.PI)); } }); }
const wCam = (pos, look, fov = 40) => shotCam(WO.clone().add(pos), WO.clone().add(look), fov, 0.0);
// a plain box of baking soda (no brand) pouring white powder into the mucus
const SODA = new THREE.Group(); wall.add(SODA);
{ const [c, x] = canvas(256, 384); x.fillStyle = '#f28a1a'; x.fillRect(0, 0, 256, 384); x.fillStyle = '#fff'; x.fillRect(0, 120, 256, 150); x.fillStyle = '#c8321a'; x.font = `900 52px ${FONT}`; x.textAlign = 'center'; x.fillText('BAKING', 128, 185); x.fillText('SODA', 128, 245);
  const box = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.24, 0.08, 3, 0.01), [std(0xf28a1a), std(0xf28a1a), std(0xf28a1a), std(0xf28a1a), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 }), std(0xf28a1a)]); SODA.add(box); }
const POWDER = []; for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.005, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); m.userData.ph = (i * 0.173) % 1; m.userData.x = ((i * 7) % 10) / 100 - 0.05; wall.add(m); POWDER.push(m); }
function soda(t, on) { SODA.visible = on; POWDER.forEach(p => { p.visible = on; if (!on) return; const u = (t * 0.9 + p.userData.ph) % 1; p.position.set(0.0 + p.userData.x * 0.4 + 0.03 * u, 0.4 - u * 0.19, 0.02 + p.userData.x * 0.3); });
  SODA.position.set(0.06, 0.44, 0.02); SODA.rotation.z = 2.3; SODA.scale.setScalar(0.7); }
// X-ray stomach glow: green (protected) / orange (regrowing)
const glowStomach = (k, col = 0x40ff9a) => { organM.stomach.emissive.setHex(k > 0 ? col : 0xff3a5a); organM.stomach.emissiveIntensity = 0.35 + 0.9 * k; };

// ======================= shots =======================
const FN = [
  // 0 HOOK: a steel nail fizzes and thins in a beaker of green acid (frame 1 moving)
  (t, T) => { base(t, 'lab2'); fizz(t * (1 + 2 * Math.exp(-t * 2)), smooth(range(t, 0, T.dur))); const drop = 1 - smooth(clamp(t / 0.45)); NAIL.position.y += 0.17 * drop; NAIL.rotation.z = 0.25 + 0.25 * drop; FIZZ.forEach(b => b.visible = t > 0.4); const k = smooth(clamp(t / 1.2)) * 0.6 + 0.4 * smooth(t / T.dur);
    shotCam(W2(V(lerp(0.2, 0.06, k), BKY + lerp(0.42, 0.3, k), lerp(0.85, 0.48, k)), LB).add(hand(t, 1)), W2(V(0.01, BKY + 0.11, 0), LB), 40, 0.02);
    return { exposure: 1.05, bloom: 0.5, gfx: Q(t) + (t > 0.6 ? gfxBox(chip('STOMACH ACID', '#7ad420', '#111', 56 * pop(t, 0.6)), 22) : '') }; },
  // 1 your stomach is lined with a thick, slimy wall of mucus: X-ray body, the stomach lining glows
  (t, T) => { base(t, 'xr'); xBody(t); glowStomach(smooth(range(t, 0.3, 0.8)), 0x9fe8ff);
    xCam(L3(V(0.05, 0.04, 0.62), V(0.03, 0.03, 0.5), smooth(t / T.dur)).add(hand(t, 1)), V(0.0, -0.01, 0), 38, 0.02);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('MUCUS WALL', '#9fe8ff', '#111', 62 * pop(t, 0.3)), 8) }; },
  // 2 the mucus is packed with bicarbonate, basically baking soda: wall cross-section, a box pours white powder into the shield
  (t, T) => { base(t, 'wall'); mucus(t); cells(t); drops(t, 'none'); DROPS.forEach(d => d.visible = false); soda(t, true);
    wCam(V(0.12, 0.42, 0.95), V(0.1, 0.25, -0.1), 40);
    return { exposure: 1.05, gfx: gfxBox(chip('BICARBONATE', '#fff', '#111', 58 * pop(t, 0.1)) + '<br><br>' + (t > T.dur * 0.45 ? chip('= BAKING SODA', '#f28a1a', '#fff', 56 * pop(t, T.dur * 0.45)) : ''), 8) }; },
  // 3 it neutralises the acid before it touches you: acid drops fall and turn white at the mucus
  (t, T) => { base(t, 'wall'); mucus(t); cells(t); DROPS.forEach(d => d.visible = true); drops(t, 'stop', 1.3);
    wCam(V(-0.05, 0.36, 0.85), V(0, 0.22, -0.1), 40);
    return { exposure: 1.05, gfx: gfxBox(chip('ACID STOPPED ✓', '#2fbf5a', '#fff', 58 * pop(t, 0.2)), 8) }; },
  // 4 some acid still gets through and burns the cells below: a few drops leak through, cells under them go dark
  (t, T) => { base(t, 'wall'); mucus(t); cells(t, smooth(range(t, 0.5, 0.6))); DROPS.forEach(d => d.visible = true); drops(t, 'leak', 1.3);
    wCam(V(0.05, 0.3, 0.75), V(0, 0.14, -0.1), 40);
    return { exposure: 1.05, gfx: gfxBox(chip('BURNED CELLS', '#c8323a', '#fff', 58 * pop(t, 0.6)), 8) }; },
  // 5 so your stomach grows a brand new lining every few days: burned cells turn fresh pink with a glow
  (t, T) => { base(t, 'wall'); mucus(t); cells(t, 1, smooth(range(t, 0.3, T.dur * 0.6))); DROPS.forEach(d => d.visible = false);
    wCam(V(0.0, 0.28, 0.8), V(0, 0.12, -0.1), 40);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('NEW LINING', '#ffb0c0', '#111', 62 * pop(t, 0.3)) + '<br><br>' + chip('EVERY FEW DAYS', '#fff', '#111', 50), 8) }; },
  // 6 if the shield breaks, acid burns a hole, an ulcer: a gap opens in the mucus, acid pours in, a crater forms
  (t, T) => { base(t, 'wall'); const g = smooth(range(t, 0.4, 0.8)); mucus(t, g); cells(t, 0, 0, smooth(range(t, 1.2, T.dur * 0.5))); DROPS.forEach(d => d.visible = true); drops(t, 'ulcer', 1.5);
    wCam(V(0.0, 0.45, 0.95), V(0, 0.15, -0.1), 40);
    return { exposure: 1.05, gfx: t > T.dur * 0.55 ? gfxBox(chip('ULCER', '#c8323a', '#fff', 70 * pop(t, T.dur * 0.55)), 8) : gfxBox(chip('SHIELD BREAKS', '#fff', '#111', 56 * pop(t, 0.4)), 8) }; },
  // 7 your stomach isn't acid-proof, it just rebuilds faster than it gets eaten: X-ray body, the stomach glows healthy, camera slowly pulls back (held ~2 s)
  (t, T) => { base(t, 'lab2'); fizz(t * 0.4, 1, 1); const k = smooth(t / T.dur);
    shotCam(W2(V(lerp(0.06, 0.1, k), BKY + lerp(0.3, 0.36, k), lerp(0.48, 0.66, k)), LB).add(hand(t, 1)), W2(V(0.01, BKY + 0.11, 0), LB), 40, 0.02);
    return { exposure: 1.05, bloom: 0.5, gfx: t > 1.2 ? gfxBox(chip('IT REBUILDS FASTER', '#40ff9a', '#111', 54 * pop(t, 1.2)), 8) : '' }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { ALEX, DOC, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
