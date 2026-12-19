// "The Iron Rod That Went Through His Head" (What If). Facts: Wikipedia (Phineas Gage), Harlow 1848/1868, Warren Anatomical Museum (Harvard).
// 13 Sept 1848, Cavendish VT: tamping iron 1.1 m / 6 kg through the left cheek and frontal lobe, out the top; talked within minutes; 'no longer Gage'.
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
for (const n of ['wooden_bookshelf_worn', 'ceramic_vase_03'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['13_04', 'kimodo/explain', 'kimodo/ch_shock'];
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
for (const n of ['wooden_crate_01'])
  PH2[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const prop2 = (n, pos, ry = 0, s = 1) => { const o = PH2[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s); o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0xdfeef5);
const skyDome = (grp, top, mid, bot) => { const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(0.5, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false, fog: false })); grp.add(m); return m; };

// ======================= 1. railroad rock cut, Vermont 1848 (bright autumn day) =======================
const rail = new THREE.Group(); scene.add(rail);
skyDome(rail, '#3f8fe0', '#a9d6f7', '#f2f8ff');
{ const gr = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), pbr('dry_ground_01', 10, { color: 0xd8c4a0 })); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; rail.add(gr);
  const rockM = pbr('mossy_stone_wall', 2, { color: 0xcfc6b8, roughness: 0.9 });
  for (const [x, z, sx, sy, sz] of [[-1.6, -1.2, 1.4, 1.6, 1.0], [-0.2, -1.6, 1.6, 2.0, 1.0], [1.5, -1.3, 1.3, 1.5, 1.1], [2.4, 0.2, 0.8, 1.0, 1.2]]) {
    const geo = new THREE.SphereGeometry(1, 40, 24), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); const n = 1 + 0.12 * Math.sin(v.x * 5 + v.z * 3) * Math.sin(v.y * 4 + x); p.setXYZ(i, v.x * n, v.y * n, v.z * n); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, rockM); m.scale.set(sx, sy, sz); m.position.set(x, 0, z); m.name = 'cliff' + x; m.castShadow = m.receiveShadow = true; rail.add(m); }
  const tieM = std(0x6b4a2e, { roughness: 0.85 }), railM = std(0x5a5550, { metalness: 0.7, roughness: 0.4 });
  for (let i = -10; i <= 10; i++) { const t = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.08, 0.2), tieM); t.position.set(0, 0.04, 1.6 + i * 0.55); t.rotation.y = Math.PI / 2; t.position.x = 3.2; t.receiveShadow = true; rail.add(t); }
  for (const x of [2.9, 3.5]) { const r = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.1, 12), railM); r.position.set(x, 0.13, 1.6); rail.add(r); }
  // trees in autumn colours
  for (let i = 0; i < 7; i++) { const tr = new THREE.Group(); tr.position.set(-4 + i * 1.5, 0, -3.5 - (i % 2)); rail.add(tr); const tk = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.15, 2, 12), std(0x5a3d25)); tk.position.y = 1; tr.add(tk);
    for (let k = 0; k < 14; k++) { const l = new THREE.Mesh(new THREE.IcosahedronGeometry(0.3 + (k % 3) * 0.06, 1), std([0xe08a2a, 0xc8432a, 0xe8b23a, 0x6a9a3a][(i + k) % 4], { roughness: 0.8 })); l.position.set(Math.sin(k * 2.4) * 0.55, 1.8 + (k % 4) * 0.28, Math.cos(k * 2.4) * 0.55); l.rotation.set(k, k * 2, 0); tr.add(l); } }
  const s = new THREE.DirectionalLight(0xfff0d6, 3.0); s.position.set(3, 5, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); rail.add(s, s.target);
  rail.add(new THREE.HemisphereLight(0xeaf6ff, 0x8a7a5a, 1.5)); }
// the blasting hole in a flat rock + the tamping iron
const ROCK = new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.35, 0.55, 4, 0.12), pbr('mossy_stone_wall', 1, { color: 0xd8d0c4, roughness: 0.9 })); ROCK.position.set(0.1, 0.17, 0.17); ROCK.castShadow = ROCK.receiveShadow = true; rail.add(ROCK);
const HOLEP = V(0.1, 0.35, 0.02);
{ const h = new THREE.Mesh(new THREE.CircleGeometry(0.03, 24), new THREE.MeshBasicMaterial({ color: 0x111111 })); h.rotation.x = -Math.PI / 2; h.position.copy(HOLEP).add(V(0, 0.002, 0)); rail.add(h); }
const ironM = std(0x3a3d42, { metalness: 0.75, roughness: 0.35 });
function ironRod(len = 1.1) { const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, len - 0.3, 20), ironM); body.position.y = -0.15; g.add(body);
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.016, 0.3, 20), ironM); tip.position.y = len / 2 - 0.15; g.add(tip); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }   // y-up, centre at 0, pointed end +y
const ROD = ironRod(); rail.add(ROD);
const blast = (() => { const g = new THREE.Group(); rail.add(g); g.position.copy(HOLEP);
  const fl = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffc860, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); g.add(fl);
  const pl = new THREE.PointLight(0xffa040, 0, 6, 1.5); pl.position.y = 0.1; g.add(pl); const sm = [];
  for (let i = 0; i < 16; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshStandardMaterial({ color: 0xd8d4cc, transparent: true, opacity: 0, depthWrite: false, roughness: 1 })); g.add(p); sm.push(p); }
  const sp = []; for (let i = 0; i < 24; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffe08a, toneMapped: false, transparent: true })); g.add(s); sp.push(s); }
  g.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
  return { set(k) { const f = k > 0 && k < 0.25 ? 1 - k / 0.25 : 0; fl.scale.set(0.06 + 0.12 * (1 - f), 0.1 + 0.3 * (1 - f), 0.06 + 0.12 * (1 - f)); fl.position.y = fl.scale.y * 0.5; fl.material.opacity = 0.8 * f; pl.intensity = 50 * f;
    sm.forEach((p, i) => { const a = clamp(k * 1.1 - i * 0.02); p.position.set(Math.sin(i * 2.1) * 0.25 * a, 0.05 + a * (0.3 + (i % 4) * 0.12), Math.cos(i * 1.7) * 0.25 * a); p.scale.setScalar(0.03 + a * (0.12 + (i % 3) * 0.05)); p.material.opacity = k > 0 ? 0.7 * (1 - a) * clamp(a * 8) : 0; p.visible = p.material.opacity > 0.01; });
    sp.forEach((s, i) => { const a = clamp(k * 2.5); s.position.set(Math.sin(i * 2.6) * a * 0.4, a * (0.2 + (i % 5) * 0.12) - a * a * 0.2, Math.cos(i * 1.9) * a * 0.4); s.material.opacity = k > 0 && k < 0.4 ? 1 - k / 0.4 : 0; s.visible = s.material.opacity > 0.01; }); fl.visible = f > 0; } }; })();
const spark = (() => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff0a0, toneMapped: false, transparent: true })); m.name = 'spark'; m.userData.noClip = true; rail.add(m); { const h = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffa030, transparent: true, opacity: 0.45, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); m.add(h); } const l = new THREE.PointLight(0xffd080, 0, 2, 2); m.add(l); return { set(k) { m.visible = k > 0; m.position.copy(HOLEP).add(V(0.025, 0.015, 0.02)); m.scale.setScalar(0.8 + 0.5 * Math.abs(Math.sin(performance.now() * 0.05))); l.intensity = k > 0 ? 0.5 : 0; } }; })();
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);

// ======================= 2. X-ray head world (real skull + brain, BodyParts3D) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#3fd0c0'); g.addColorStop(0.5, '#1a8a9a'); g.addColorStop(1, '#0d3f5e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(180,255,240,0.18)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); const r = new THREE.DirectionalLight(0xc0fff0, 1.2); r.position.set(-2, 1, -2); xr.add(r); }

// ======================= 3. Harvard museum (white room, glass case) =======================
const MO = V(40, 0, 0);
const mus = new THREE.Group(); mus.position.copy(MO); scene.add(mus);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), pbr('oak_veneer_01', 4, { roughness: 0.4, color: 0xd8b48a })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; mus.add(fl);
  const wm = std(0x2e4a6a, { roughness: 0.9 }); for (const [w, pos, ry] of [[10, [0, 1.6, -1.6], 0], [10, [-2.4, 1.6, 0], Math.PI / 2], [10, [2.4, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; mus.add(m); }
  const ped = new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.95, 0.6, 2, 0.02), std(0xf4f2ee, { roughness: 0.5 })); ped.position.set(0, 0.475, 0); ped.castShadow = ped.receiveShadow = true; mus.add(ped);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.7, 0.58), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transmission: 0.0, transparent: true, opacity: 0.12, clearcoat: 1, depthWrite: false })); glass.position.set(0, 1.3, 0); glass.userData.noClip = true; mus.add(glass);
  const [c, x] = canvas(512, 256); x.fillStyle = '#f6f1e4'; x.fillRect(0, 0, 512, 256); x.fillStyle = '#222'; x.textAlign = 'center'; x.font = `900 54px ${FONT}`; x.fillText('PHINEAS GAGE', 256, 100); x.font = `700 40px ${FONT}`; x.fillText('1823 - 1860', 256, 170);
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.2), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 })); lab.position.set(0, 0.75, 0.302); mus.add(lab);
  const sp = new THREE.SpotLight(0xfff4e0, 9, 6, 0.45, 0.5, 1.2); sp.position.set(0.3, 3.0, 1.2); sp.target.position.set(0, 1.1, 0); sp.castShadow = true; mus.add(sp, sp.target);
  mus.add(new THREE.HemisphereLight(0xeaf2ff, 0x4a3a2a, 1.3)); }
const MROD = ironRod(); MROD.rotation.z = Math.PI / 2 - 0.05; MROD.position.set(0, 1.02, 0.12); mus.add(MROD);

// ======================= people =======================
const GAGE = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(GAGE.root);
const PAL = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(PAL.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9ff0ff);
GAGE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x5a6a7a); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
PAL.root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (/nipple/i.test(m.name)) { m.colorWrite = false; m.depthWrite = false; }
  if (o.isMesh && /pants_wool|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.aoMap = null; o.material.roughnessMap = null; o.material.color.set(/sweater/i.test(o.name) ? 0x4a6a3a : 0x3a3530); o.material.roughness = 0.85;
    if (/sweater/i.test(o.name)) o.material.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += objectNormal * 0.006;'); }; o.material.needsUpdate = true; } });
// a felt work hat for Gage (on the head bone, floats 1 cm above the hair)
const HAT = (() => { const g = new THREE.Group(); const m = std(0x3a2a1e, { roughness: 0.9 }); const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.012, 40), m); g.add(brim); const cr = new THREE.Mesh(new THREE.CylinderGeometry(0.095, 0.105, 0.1, 32), m); cr.position.y = 0.055; g.add(cr);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.106, 0.106, 0.025, 32), std(0x1a1410)); band.position.y = 0.02; g.add(band); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); return g; })();
function hatOn(P, k = 1) { HAT.visible = k > 0; if (!HAT.visible) return; HAT.position.copy(P.headPos()).add(V(0, +(QS.get('haty') || 0.1), 0)); HAT.quaternion.copy(P.root.quaternion); }
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }

// skull + brain from the BodyParts3D pack (mm, X = body left, Y = back(+)/front(-), Z = up)
const HP = await (await fetch('./assets/anat/head.json')).json(); const HB = new Float32Array(await (await fetch('./assets/anat/head.bin')).arrayBuffer());
const HEAD = new THREE.Group(); AX.root.add(HEAD);
const AXH = (() => { AX.root.position.set(0, 0, 0); AX.root.quaternion.identity(); AX.setPose({ clip: '56_07', from: 0.3, speed: 0 }); AX.root.updateMatrixWorld(true); return AX.headPos().y + 0.1; })();
const SC = 0.001 * AXH / 1.70;
const C0 = V(0, -95, 1540);   // pack point that lands on the X-ray head centre
const toL = (X, Y, Z) => V(X * SC, (Z - C0.z) * SC, -(Y - C0.y) * SC);
const boneHM = new THREE.MeshStandardMaterial({ color: 0xf6fbff, emissive: 0x9cd8ff, emissiveIntensity: 0.15, roughness: 0.4, transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide });
const brainM = new THREE.MeshPhysicalMaterial({ color: 0xff8aa4, emissive: 0xff4a78, emissiveIntensity: 0.45, roughness: 0.45, clearcoat: 0.6 });
const frontM = new THREE.MeshPhysicalMaterial({ color: 0xff8aa4, emissive: 0xff7a20, emissiveIntensity: 0.45, roughness: 0.45, clearcoat: 0.6 });
const GRP = {};
for (const g of ['skull', 'brain', 'frontal']) { const ps = HP.parts.filter(p => p.group === g); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, g === 'skull' ? boneHM : g === 'frontal' ? frontM : brainM); m.renderOrder = g === 'skull' ? 5 : 2; m.userData.noClip = true; HEAD.add(m); GRP[g] = m; }
// rod path through the skull (pack mm): in under the left cheekbone, behind the left eye, out of the top of the head
const R_IN = toL(42, -175, 1490), R_OUT = toL(12, -120, 1640); const R_DIR = R_OUT.clone().sub(R_IN).normalize();
const XROD = ironRod(); HEAD.add(XROD); XROD.traverse(o => { if (o.isMesh) { o.material = new THREE.MeshStandardMaterial({ color: 0x7a848f, emissive: 0x1a4a80, emissiveIntensity: 0.35, metalness: 0.85, roughness: 0.3 }); o.renderOrder = 6; } });
const chips = (() => { const g = new THREE.Group(); HEAD.add(g); const cs = []; for (let i = 0; i < 18; i++) { const c = new THREE.Mesh(new THREE.TetrahedronGeometry(0.006 + (i % 3) * 0.003), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); c.userData.noClip = true; g.add(c); cs.push(c); }
  return { set(k) { g.visible = k > 0 && k < 1; cs.forEach((c, i) => { const d = V(Math.sin(i * 2.3), 1.2 + (i % 4) * 0.3, Math.cos(i * 1.7)).normalize(); c.position.copy(R_OUT).addScaledVector(d, k * 0.25 + 0.01); c.rotation.set(k * 9 + i, k * 7, i); }); } }; })();
// k = how far the rod has travelled: 0 = pointed tip at the cheek, 1 = tip 0.4 m past the top of the skull
function xRod(k) { const tipLen = 0.55; const tipPos = R_IN.clone().addScaledVector(R_DIR, -0.02 + k * (R_OUT.distanceTo(R_IN) + 0.4)); XROD.position.copy(tipPos).addScaledVector(R_DIR, -tipLen); XROD.quaternion.setFromUnitVectors(V(0, 1, 0), R_DIR); }
function xHead(t, o = {}) { place(AX, t, XO.clone(), 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  xRod(o.rod ?? 1); XROD.visible = o.rod !== -1; frontM.emissiveIntensity = 0.45 + (o.front || 0) * (0.9 + 0.4 * Math.sin(t * 8)); frontM.color.set(o.front ? 0xffb070 : 0xff8aa4); frontM.emissive.set(o.front ? 0xff7a20 : 0xff4a78); chips.set(o.chips ?? -1); }
const hW = (v) => HEAD.localToWorld(v.clone());

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, w = 'rail') { GAGE.root.visible = PAL.root.visible = AX.root.visible = false; HAT.visible = false; rail.visible = w === 'rail'; xr.visible = w === 'xr'; mus.visible = w === 'mus';
  faceKey.intensity = 0; blast.set(-1); spark.set(0); ROD.visible = true; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">A ROD THROUGH<br>HIS HEAD?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
const GSPOT = V(0.1, 0, -0.3);   // Gage stands behind the rock, facing +z (the hole and the camera side)
function gageTamp(t, k = 1) { place(GAGE, t, GSPOT, 0, '56_07', 0.4, 0.35); GAGE.root.updateMatrixWorld(true); const pump = 0.06 * Math.max(0, Math.sin(t * 7)) * k;
  const top = HOLEP.clone().add(V(0, 1.1 - 0.15 - pump, 0)); ROD.position.copy(HOLEP).add(V(0, 0.55 - 0.15 - pump, 0)); ROD.quaternion.identity(); ROD.rotation.y = 0;
  GAGE.reach('r', top.clone().add(V(-0.025, -0.34, -0.02))); GAGE.reach('l', top.clone().add(V(0.025, -0.14, -0.02))); }

// ======================= shots =======================
const FN = [
  // 0 HOOK: X-ray head, the glowing iron rod slides up through the skull (frame 1), yellow question
  (t, T) => { base(t, 'xr'); xHead(t, { rod: 0.45 + 0.2 * smooth(t / T.dur), chips: -1 }); const k = 1 - Math.exp(-t * 2.2);
    xCam(L3(V(0.75, 0.02, 0.9), V(0.38, 0.0, 0.48), k).add(hand(t, 2)), V(0, 0.08, 0), 38, 0.06 * (1 - k));
    return { exposure: 1.05, bloom: 0.6, gfx: Q(t) + gfxBox(chip('1848', '#fff', '#111', 60 * pop(t, 0.6)), 75).replace('top:75%', 'top:22%') }; },
  // 1 Phineas Gage was blasting rock for a railroad: he tamps powder into a hole with the iron rod
  (t, T) => { base(t); gageTamp(t); GAGE.setFace({ brow: -0.2, blink: blinkAt(t), look: [0, -0.4] });
    const hp = GAGE.headPos(); faceKey.position.copy(hp).add(V(0.6, 0.3, 0.6)); faceKey.target.position.copy(hp); faceKey.intensity = 1.3;
    shotCam(L3(V(0.75, 1.5, 1.6), V(0.6, 1.48, 1.35), smooth(t / T.dur)).add(hand(t, 2)), V(0.1, 1.38, -0.2), 40, 0.02);
    return { exposure: 1.0, gfx: gfxBox(t < T.dur * 0.45 ? chip('PHINEAS GAGE, 25', '#fff', '#111', 58 * pop(t, 0.05)) : chip('RAILROAD BLASTER', '#ffd23f', '#111', 54 * pop(t, T.dur * 0.45)), 6) }; },
  // 2 a spark lit the powder: spark in the hole -> BOOM, the rod shoots up -> X-ray: it enters under his cheekbone
  (t, T) => { const c1 = 0.7, c2 = 1.5;
    if (t < c1) { base(t); gageTamp(t, 0.4); spark.set(1); GAGE.setFace({ brow: 0.3, wide: 0.3, blink: 0, look: [0, -0.5] });
      shotCam(L3(W2(V(0.12, 0.3, 0.6), HOLEP), W2(V(0.1, 0.26, 0.5), HOLEP), smooth(t / c1)), HOLEP.clone().add(V(0, 0.06, 0)), 38, 0.03);
      return { exposure: 1.0, gfx: gfxBox(chip('SPARK!', '#ff8a1a', '#fff', 70 * pop(t, 0.05)), 9) }; }
    if (t < c2) { const u = t - c1; base(t); place(GAGE, t, GSPOT, 0, '56_07', 0.4, 0.35); GAGE.setFace({ wide: 1, brow: 0.8, o: 0.5, blink: 0 }); blast.set(range(u, 0, 1.2)); ROD.position.copy(HOLEP).add(V(0, 0.55 + u * 9, 0)); ROD.visible = u < 0.25;
      const sh = u < 0.4 ? (0.4 - u) * 0.05 : 0; shotCam(V(1.3 + Math.sin(u * 60) * sh, 1.1 + Math.cos(u * 47) * sh, 1.9), V(0.1, 0.95, -0.1), 44, 0.03);
      return { exposure: 1.0, gfx: gfxBox(chip('BOOM!', '#ff4d4d', '#fff', 96 * pop(u, 0)), 8) }; }
    const u = t - c2; base(t, 'xr'); xHead(t, { rod: 0.12 + 0.22 * smooth(u / (T.dur - c2)) });
    xCam(L3(V(0.55, -0.1, 0.55), V(0.42, -0.08, 0.42), smooth(u / (T.dur - c2))).add(hand(t, 2)), V(0.02, -0.02, 0), 36, 0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('THROUGH HIS CHEEK', '#ff8a1a', '#fff', 54 * pop(u, 0.05)), 9) }; },
  // 3 and out the top of his skull: the rod bursts out of the top, bone chips fly
  (t, T) => { base(t, 'xr'); const k = smooth(range(t, 0, T.dur * 0.7)); xHead(t, { rod: 0.4 + 0.6 * k, chips: range(t, T.dur * 0.15, T.dur * 0.7) });
    xCam(L3(V(0.25, 0.35, 0.65), V(0.18, 0.3, 0.52), smooth(t / T.dur)).add(hand(t, 3)), V(0.01, 0.12, 0), 38, -0.03);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('OUT THE TOP!', '#ff4d4d', '#fff', 80 * pop(t, T.dur * 0.2)), 9) }; },
  // 4 minutes later he was talking: he sits on the rock, alive, talking to his crew mate
  (t, T) => { base(t); ROD.visible = false; place(GAGE, t, V(0.1, 0, 0.62), Math.PI / 2 + 0.2, '13_04', 3.8, 0.45, { seat: { ref: 4.0, y: 0.42 } }); hatOn(GAGE, 0); GAGE.setFace({ smile: 0.25, jaw: 0.25 + 0.25 * Math.abs(Math.sin(t * 11)), brow: 0.2, blink: blinkAt(t), look: [0.2, 0] });
    const hp = GAGE.headPos(); faceKey.position.copy(hp).add(V(0.6, 0.3, 0.4)); faceKey.target.position.copy(hp); faceKey.intensity = 1.5;
    shotCam(L3(hp.clone().add(V(1.2, 0.05, 0.6)), hp.clone().add(V(0.95, 0.03, 0.45)), smooth(t / T.dur)).add(hand(t, 2)), hp.clone().add(V(0, -0.18, 0)), 38, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('STILL TALKING!', '#2fbf5a', '#fff', 70 * pop(t, 0.05)), 9) }; },
  // 5 but his friends said he was no longer Gage: he snaps angrily -> his old friend frowns
  (t, T) => { const cut = T.dur * 0.5;
    if (t < cut) { base(t); ROD.visible = false; place(GAGE, t, GSPOT, Math.PI / 2 + 0.25, clipOr('kimodo/explain'), 0.8 + t * 0.4, 1.0); GAGE.setFace({ brow: -1, jaw: 0.35 + 0.2 * Math.abs(Math.sin(t * 9)), blink: 0, look: [0, 0] });
      const hp = GAGE.headPos(); faceKey.position.copy(hp).add(V(0.6, 0.3, 0.3)); faceKey.target.position.copy(hp); faceKey.intensity = 1.5;
      shotCam(L3(hp.clone().add(V(1.0, -0.1, 0.5)), hp.clone().add(V(0.8, -0.1, 0.4)), smooth(t / cut)).add(hand(t, 3)), hp.clone().add(V(0, -0.15, 0)), 36, 0.05);
      return { exposure: 1.0, gfx: gfxBox(chip('ANGRY. RUDE.', '#ff4d4d', '#fff', 66 * pop(t, 0.05)), 9) }; }
    const u = t - cut; base(t); ROD.visible = false; place(PAL, t, V(1.0, 0, 0.5), -Math.PI / 2 - 0.25, '56_07', 1.0, 0.35); PAL.setFace({ worry: 0.9, brow: 0.3, blink: blinkAt(u + 1), look: [0, 0] });
    const hp = PAL.headPos(); faceKey.position.copy(hp).add(V(-0.6, 0.3, 0.3)); faceKey.target.position.copy(hp); faceKey.intensity = 1.5;
    shotCam(L3(hp.clone().add(V(-1.0, -0.1, 0.35)), hp.clone().add(V(-0.8, -0.1, 0.28)), smooth(u / (T.dur - cut))).add(hand(t, 2)), hp.clone().add(V(0, -0.15, 0)), 36, -0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('"NO LONGER GAGE"', '#fff', '#111', 62 * pop(u, 0.05)), 9) }; },
  // 6 the front of your brain shapes who you are: X-ray, the frontal lobe glows where the rod went through
  (t, T) => { base(t, 'xr'); xHead(t, { rod: t < T.dur * 0.35 ? 0.55 : -1, front: smooth(range(t, T.dur * 0.3, 0.4)) }); if (t >= T.dur * 0.35) XROD.visible = false;
    if (t < T.dur * 0.5) xCam(L3(V(0.6, 0.15, 0.55), V(0.45, 0.12, 0.42), smooth(t / (T.dur * 0.5))).add(hand(t, 2)), V(0.02, 0.06, 0.02), 36, 0.02);
    else xCam(L3(V(-0.35, 0.3, 0.6), V(-0.28, 0.26, 0.48), smooth(range(t, T.dur * 0.5, T.dur * 0.5))).add(hand(t, 2)), V(0.0, 0.06, 0.03), 36, -0.02);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(t < T.dur * 0.3 ? chip('FRONT OF THE BRAIN', '#ff8a1a', '#fff', 54) : chip('= WHO YOU ARE', '#ffd23f', '#111', 66 * pop(t, T.dur * 0.3)), 9) }; },
  // 7 today his skull sits in a Harvard museum next to the iron rod: glass case, skull + rod -> X-ray rod again (loop)
  (t, T) => { const cut = T.dur * 0.62;
    if (t < cut) { base(t, 'mus'); MSK.visible = true; shotCam(L3(W2(V(0.35, 1.4, 1.05), MO), W2(V(0.25, 1.35, 0.8), MO), smooth(t / cut)).add(hand(t, 2)), W2(V(0, 1.12, 0), MO), 38, 0.02);
      return { exposure: 1.0, gfx: gfxBox(chip('HARVARD MUSEUM', '#a51c30', '#fff', 64 * pop(t, 0.05)), 9) }; }
    const u = t - cut; base(t, 'xr'); xHead(t, { rod: 0.45 + 0.1 * smooth(u / (T.dur - cut)) }); xCam(L3(V(0.9, 0.02, 1.05), V(0.78, 0.02, 0.92), smooth(u / (T.dur - cut))), V(0, 0.08, 0), 38, 0.05);
    return { exposure: 1.05, bloom: 0.6 }; },
];
// museum skull (a second copy of the pack skull, bone white, no brain) on the plinth
const MSK = (() => { const m = new THREE.Mesh(GRP.skull.geometry, new THREE.MeshStandardMaterial({ color: 0xe8dcc4, roughness: 0.55, side: THREE.DoubleSide })); const g = new THREE.Group(); g.add(m); m.castShadow = true; m.userData.noClip = true;
   g.position.set(-0.02, 1.08, -0.05); g.rotation.y = 0.5; mus.add(g); return g; })();
const CUTS = {};
const PUNCH = { 0: [[1.6, 0.85]], 6: [[1.1, 0.88], [2.9, 0.88]], 7: [[1.4, 0.88]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { GAGE, PAL, AX, CAM, scene, THREE, HAVE, HEAD };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
