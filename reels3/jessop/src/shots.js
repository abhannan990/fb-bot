// "He Wrote a Whole Book With One Eyelid" (What If). Facts: Wikipedia (Jean-Dominique Bauby; The Diving Bell and the Butterfly), TIME 1997, Publishers Weekly 1997:
// editor-in-chief of French Elle, brainstem stroke 8 Dec 1995 at 43, locked-in syndrome, only the left eyelid moved; a helper read a frequency-ordered alphabet and he
// blinked at the right letter; ~200,000 blinks; book out March 1997, bestseller; he died 9 March 1997, days later. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { loadCast, makeReal } from './realperson.js';
import { jeep, SEAT as JSEATS } from './jeepkit.js';
import { bolt } from './boltkit.js';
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
for (const n of ['desk_lamp_arm_01', 'binder_notebook', 'wooden_bookshelf_worn', 'WoodenChair_01', 'stationery_supplies', 'Sofa_01', 'WoodenTable_01', 'mantel_clock_01', 'street_lamp_01', 'painted_wooden_bench'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['13_04', '56_07', '02_01'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_mom'], okClips);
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

let ECG = 0;
const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0xdfeef5);
const skyDome = (grp, top, mid, bot) => { const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(0.5, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const m = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false, fog: false })); grp.add(m); return m; };




// ======================= 1. X-ray head world (real skull + brain, BodyParts3D) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#2fb3a8'); g.addColorStop(0.5, '#17707a'); g.addColorStop(1, '#0b3640'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(200,255,240,0.14)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); const r = new THREE.DirectionalLight(0xc0e0ff, 1.2); r.position.set(-2, 1, -2); xr.add(r); }

// ======================= 2. 1960s research office (mint walls, wood desk, bookshelf, warm window light) =======================
const LO = V(40, 0, 0);
const lab = new THREE.Group(); lab.position.copy(LO); scene.add(lab);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), pbr('laminate_floor_02', 4, { color: 0xd8b48a })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; lab.add(fl);
  const wm = std(0xd6ecf4, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.4], 0], [[-2.2, 1.6, 0], Math.PI / 2], [[2.2, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; lab.add(m); }
  const wood = std(0x8a5a32, { roughness: 0.55 }); const rail = new THREE.Mesh(new THREE.BoxGeometry(10, 0.9, 0.02), wood); rail.position.set(0, 0.45, -1.39); lab.add(rail);
  lab.add(prop('wooden_bookshelf_worn', [-1.45, 0, -1.15], 0, 1.0));
  const desk = new THREE.Mesh(new RoundedBoxGeometry(1.4, 0.05, 0.7, 2, 0.01), wood); desk.position.set(1.0, 0.75, -1.0); desk.castShadow = true; lab.add(desk);
  for (const [x, z] of [[0.36, -1.3], [1.64, -1.3], [0.36, -0.7], [1.64, -0.7]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.75, 0.05), wood); l.position.set(x, 0.375, z); lab.add(l); }
  lab.add(prop('desk_lamp_arm_01', [1.5, 0.775, -1.15], -0.6, 1.0), prop('binder_notebook', [0.65, 0.775, -0.95], 0.3, 1.0));
  // window with a sunny sky + a 1955 wall calendar
  const [c, x] = canvas(512, 640); const g = x.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, '#7fc4ff'); g.addColorStop(1, '#d8f0ff'); x.fillStyle = g; x.fillRect(0, 0, 512, 640); x.fillStyle = '#fff'; 
  x.fillStyle = '#6a9a4a'; x.fillRect(0, 520, 512, 120); x.strokeStyle = '#f4efe6'; x.lineWidth = 26; x.strokeRect(0, 0, 512, 640); x.beginPath(); x.moveTo(256, 0); x.lineTo(256, 640); x.moveTo(0, 320); x.lineTo(512, 320); x.stroke();
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.12), new THREE.MeshBasicMaterial({ map: tx(c), toneMapped: false })); win.position.set(0.15, 1.75, -1.385); lab.add(win);
  const s = new THREE.DirectionalLight(0xfff1d8, 2.3); s.position.set(2, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); lab.add(s, s.target);
  lab.add(new THREE.HemisphereLight(0xfff8ee, 0x8a7060, 1.7)); }
const CAL = (() => { const [c, x] = canvas(320, 420); x.fillStyle = '#fff'; x.fillRect(0, 0, 320, 420); x.fillStyle = '#c8323a'; x.fillRect(0, 0, 320, 110); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = `900 80px ${FONT}`; x.fillText('1955', 160, 85);
  x.fillStyle = '#333'; x.font = `700 30px ${FONT}`; for (let d = 1; d <= 30; d++) x.fillText(String(d), 30 + ((d - 1) % 7) * 44, 160 + Math.floor((d - 1) / 7) * 56); const t = tx(c);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.42), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 })); m.position.set(-1.05, 1.75, -1.38); m.visible = false; lab.add(m);
  return { set(y) { x.fillStyle = '#c8323a'; x.fillRect(0, 0, 320, 110); x.fillStyle = '#fff'; x.font = `900 80px ${FONT}`; x.fillText(String(y), 160, 85); t.needsUpdate = true; } }; })();

// ======================= 3. mirror-drawing desk (Milner's test: a board hides the hand, he traces a star looking only in the mirror) =======================
const DO = V(80, 0, 0); const DY = 0.75;
const dk = new THREE.Group(); dk.position.copy(DO); scene.add(dk);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0xb98a5a, { roughness: 0.8 })); fl.rotation.x = -Math.PI / 2; dk.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0xcfe6d6, { roughness: 0.9 })); wall.position.set(0, 2, -1.2); dk.add(wall);
  const top = new THREE.Mesh(new RoundedBoxGeometry(1.4, 0.05, 0.9, 2, 0.01), std(0x9a6438, { roughness: 0.5 })); top.position.set(0, DY - 0.025, -0.2); top.receiveShadow = true; dk.add(top);
  const s = new THREE.DirectionalLight(0xfff1d8, 2.0); s.position.set(1, 4, 2); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2 }); dk.add(s, s.target);
  dk.add(new THREE.HemisphereLight(0xfff8ee, 0x8a7060, 1.9)); }
// star sheet canvas: a double-line star track; the red ink line follows it with wobble w (1 = shaky day 1, 0.1 = smooth day 3), drawn up to k
const STAR = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 165 : 380; STAR.push([512 + Math.cos(a) * r, 540 + Math.sin(a) * r]); } STAR.push(STAR[0]);
const SEG = []; let PER = 0; for (let i = 0; i < 10; i++) { const [a, b] = [STAR[i], STAR[i + 1]]; const l = Math.hypot(b[0] - a[0], b[1] - a[1]); SEG.push([a, b, PER, l]); PER += l; }
const starAt = (u) => { const d = (u % 1) * PER; for (const [a, b, s, l] of SEG) if (d <= s + l) { const f = (d - s) / l; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[1] - a[1]) / l, -(b[0] - a[0]) / l]; } return [...STAR[0], 0, 0]; };
function drawSheet(x, k, w, label) { x.fillStyle = '#fbf8f0'; x.fillRect(0, 0, 1024, 1024); x.lineJoin = 'miter';
  x.strokeStyle = '#111'; x.lineWidth = 64; x.beginPath(); STAR.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); x.stroke();
  x.strokeStyle = '#fbf8f0'; x.lineWidth = 44; x.stroke();
  if (k > 0) { x.strokeStyle = '#d0202a'; x.lineWidth = 9; x.lineJoin = 'round'; x.beginPath(); const n = Math.floor(400 * k);
    for (let i = 0; i <= n; i++) { const u = i / 400; const [px, py, nx, ny] = starAt(u); const o = w * (26 * Math.sin(u * 97) + 18 * Math.sin(u * 211 + 1) + 10 * Math.sin(u * 433)); if (i) x.lineTo(px + nx * o, py + ny * o); else x.moveTo(px + nx * o, py + ny * o); } x.stroke(); }
  if (label) { x.fillStyle = '#1a3a8a'; x.font = `900 92px ${FONT}`; x.textAlign = 'left'; x.fillText(label, 40, 110); } }
const sheet = (pos, ry = 0) => { const [c, x] = canvas(1024, 1024); const t = tx(c); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.3), new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 })); m.rotation.x = -Math.PI / 2; m.rotation.z = ry; m.position.copy(pos); m.receiveShadow = true; dk.add(m);
  return { m, set(k, w, label) { drawSheet(x, k, w, label); t.needsUpdate = true; } }; };
const SH0 = sheet(V(0, DY + 0.001, 0.02));
const DAYS = [sheet(V(-0.36, DY + 0.001, -0.25), 0.04), sheet(V(0, DY + 0.001, -0.25), -0.03), sheet(V(0.36, DY + 0.001, -0.25), 0.05)];
const DAYG = new THREE.Group(); dk.add(DAYG); DAYS.forEach(s => DAYG.add(s.m));
DAYS.forEach((s, i) => s.set(1, [1, 0.45, 0.08][i], ''));
// the mirror stands behind the sheet, tilted; the board over the sheet hides the hand (so he can only look in the mirror)
const MIR = new Reflector(new THREE.PlaneGeometry(0.42, 0.34), { textureWidth: 1024, textureHeight: 830, color: 0xdde4ea });
const MIRG = new THREE.Group(); dk.add(MIRG);
MIR.position.set(0, DY + 0.18, -0.16); MIR.rotation.x = 0.3; MIR.userData.noClip = true; MIRG.add(MIR);
{ const fr = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.38, 0.02, 2, 0.008), std(0x4a2e18, { roughness: 0.5 })); fr.position.set(0, DY + 0.18, -0.16).add(V(0, -Math.sin(-0.35) * 0.012 * 0, -0.012)); fr.rotation.x = 0.3; fr.userData.noClip = true; MIRG.add(fr);
  const leg = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.2, 0.04), std(0x4a2e18)); leg.position.set(0, DY + 0.06, -0.23); MIRG.add(leg); }
const BOARD = new THREE.Mesh(new RoundedBoxGeometry(0.4, 0.012, 0.3, 2, 0.004), std(0x5b6e7c, { roughness: 0.6 })); BOARD.position.set(0, DY + 0.19, 0.12); BOARD.castShadow = true; BOARD.visible = false; MIRG.add(BOARD);
for (const x of [-0.19, 0.19]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.19, 0.012), std(0x5b6e7c)); p.position.set(x, DY + 0.095, 0.25); p.visible = false; MIRG.add(p); }
// ink tip: a small red dot where the line is drawn (the hand is under the board)
const TIP = new THREE.Mesh(new THREE.SphereGeometry(0.004, 12, 8), new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false })); TIP.userData.noClip = true; dk.add(TIP);
const sheetW = (px, py, s = SH0) => s.m.localToWorld(V((px / 1024 - 0.5) * 0.3, -(py / 1024 - 0.5) * 0.3, 0.002));

// ======================= people =======================
const HEN = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(HEN.root);
const BRE = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(BRE.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fffe8);
HEN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x2c3e5a); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x2a9d8f); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }
const HP = await (await fetch('./assets/anat/head.json')).json(); const HB = new Float32Array(await (await fetch('./assets/anat/head.bin')).arrayBuffer());
const HEAD = new THREE.Group(); AX.root.add(HEAD);
const AXH = (() => { AX.root.position.set(0, 0, 0); AX.root.quaternion.identity(); AX.setPose({ clip: '56_07', from: 0.3, speed: 0 }); AX.root.updateMatrixWorld(true); return AX.headPos().y + 0.1; })();
const SC = 0.001 * AXH / 1.70;
const C0 = V(0, -95, 1540);
const toL = (X, Y, Z) => V(X * SC, (Z - C0.z) * SC, -(Y - C0.y) * SC);
const boneHM = new THREE.MeshStandardMaterial({ color: 0xf6fbff, emissive: 0x9cd8ff, emissiveIntensity: 0.15, roughness: 0.4, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide });
const brainM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.4, depthWrite: false });
const frontM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.4, depthWrite: false });
const GRP = {};
const SPLIT = /hippocamp|precentral|cerebellum|medulla|pons|^mandible$/i;
for (const g of ['skull', 'brain', 'frontal']) { const ps = HP.parts.filter(p => p.group === g && !SPLIT.test(p.name)); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, g === 'skull' ? boneHM : g === 'frontal' ? frontM : brainM); m.renderOrder = g === 'skull' ? 7 : 4; m.userData.noClip = true; HEAD.add(m); GRP[g] = m; }

// memory centre (both hippocampi + parahippocampal gyri) and the "hands" parts (motor strip + cerebellum) as their own meshes
const hipM = new THREE.MeshPhysicalMaterial({ color: 0xffd23f, emissive: 0xffb000, emissiveIntensity: 0.9, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.95, depthWrite: false });
const motM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.4, depthWrite: false });
function partMesh(re, mat) { const ps = HP.parts.filter(p => re.test(p.name)); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals(); geo.computeBoundingBox();
  const m = new THREE.Mesh(geo, mat); m.renderOrder = 5; m.userData.noClip = true; HEAD.add(m); return m; }
const HIPPO = partMesh(/hippocamp/i, hipM);
const MOTOR = partMesh(/precentral|cerebellum/i, motM);
const HIPC = HIPPO.geometry.boundingBox.getCenter(V()); const HSZ = HIPPO.geometry.boundingBox.getSize(V());
const HALO = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffc23a, toneMapped: false, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false })); HALO.scale.copy(HSZ).multiplyScalar(1.25); HALO.position.copy(HIPC); HALO.userData.noClip = true; HALO.renderOrder = 6; HIPPO.add(HALO);
// memories = small glowing sparks that fly in from in front of the face towards the memory centre
const SPK = []; const spkM = () => new THREE.MeshBasicMaterial({ color: 0xfff2a0, toneMapped: false, transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false });
for (let i = 0; i < 14; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 14, 10), spkM()); s.userData.noClip = true; s.renderOrder = 10; s.visible = false; HEAD.add(s);
  const a = i * 2.39996; s.userData.from = V(Math.cos(a) * 0.09, 0.05 + Math.sin(a) * 0.07, 0.3); s.userData.ph = (i * 0.37) % 1; SPK.push(s); }
// mode 'keep' = spark lands and glows on the memory centre; 'lost' = spark reaches the empty spot and fizzles out
function sparks(t, on, mode = 'keep', rate = 1) { for (const s of SPK) { s.visible = on; if (!on) continue; const u = (t * 0.7 * rate + s.userData.ph) % 1;
  const tgt = HIPC.clone().add(V(s.userData.from.x > 0 ? 0.025 : -0.025, 0, 0)); s.position.copy(L3(s.userData.from, tgt, smooth(Math.min(1, u / 0.7))));
  const land = clamp((u - 0.7) / 0.3); if (mode === 'keep') { s.scale.setScalar(1 + land * 0.8); s.material.opacity = 1 - land * 0.3; s.material.color.setHex(0xfff2a0); }
  else { s.scale.setScalar(1 + land * 2.5); s.material.opacity = (1 - land) * 0.9; s.material.color.setHex(land > 0.05 ? 0xff6060 : 0xfff2a0); } } }
// k: 0 = in place, 1 = lifted out (down + outwards) and gone
function hippo(k, glow = 1, t = 0) { HIPPO.visible = k < 0.99; HIPPO.position.set(0, -0.06 * smooth(k), 0.05 * smooth(k)); hipM.opacity = 0.95 * (1 - smooth(clamp((k - 0.4) / 0.6)));
  hipM.emissiveIntensity = 0.6 + 1.2 * glow * (0.75 + 0.25 * Math.sin(t * 9)); HALO.material.opacity = (0.22 + 0.15 * Math.sin(t * 9)) * glow * (1 - smooth(clamp((k - 0.4) / 0.6))); brainM.opacity = frontM.opacity = 0.26; }
function motor(g) { motM.color.setHex(g > 0 ? 0x7dff9a : 0xffb0c4); motM.emissive.setHex(g > 0 ? 0x22dd55 : 0xff6a90); motM.emissiveIntensity = 0.3 + 0.9 * g; motM.opacity = 0.4 + 0.5 * g; }
function xHead(t, o = {}) { place(AX, t, XO.clone(), o.ry ?? 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  hippo(o.out ?? 0, o.glow ?? 1, t); motor(o.motor || 0); sparks(t, !!o.sparks, o.sparks || 'keep', o.rate || 1); }
const hW = (v) => HEAD.localToWorld(v.clone());

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'lab') { if (typeof HS !== 'undefined') { hs.visible = w === 'hs'; STEM.visible = false; BUT.visible = false; STACK.visible = false; BOOKS.visible = false; } MIRG.visible = true; DAYG.visible = false; SH0.m.visible = true; HEN.root.visible = BRE.root.visible = AX.root.visible = false; xr.visible = w === 'xr'; lab.visible = w === 'lab'; dk.visible = w === 'dk'; faceKey.intensity = 0; TIP.visible = false; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;white-space:nowrap;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">SHE SURVIVED<br>ALL THREE?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
function faceCam(t, P, dist, side = 0, up = 0, fov = 38, push = 0.15, k = 0) { const hp = P.headPos(); const f = P.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const d = dist * (1 - push * smooth(k)); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sd, side * d).add(V(0, up, 0)).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), fov, 0.02); return hp; }
const HSPOT = W2(V(0.3, 0, -0.35), LO), BSPOT = W2(V(-0.28, 0, -0.1), LO);
const henry = (t, clip = '56_07', from = 0.6, sp = 0.35, ry = -0.75) => place(HEN, t, HSPOT, ry, clip, from, sp);
// tracing: k 0..1 around the star on the main sheet, wobble w; red tip at the pen point
function trace(k, w) { SH0.set(k, w); const [px, py, nx, ny] = starAt(Math.min(k, 0.999)); const o = w * (26 * Math.sin(k * 97) + 18 * Math.sin(k * 211 + 1) + 10 * Math.sin(k * 433)); TIP.visible = k > 0; TIP.position.copy(dk.worldToLocal(sheetW(px + nx * o, py + ny * o))); }

// ======================= stroke: brainstem (medulla + pons) as its own mesh =======================
const stemM = new THREE.MeshPhysicalMaterial({ color: 0xff3a3a, emissive: 0xff1010, emissiveIntensity: 1.0, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.95, depthWrite: false });
const STEM = partMesh(/medulla|pons/i, stemM);
const STC = STEM.geometry.boundingBox.getCenter(V());
const BURST = new THREE.Mesh(new THREE.SphereGeometry(0.03, 24, 16), new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false }));
BURST.position.copy(STC); BURST.userData.noClip = true; BURST.renderOrder = 9; HEAD.add(BURST); BURST.visible = false;

// ======================= office extras: magazine covers on the wall + paper stack + books =======================

const DESK = V(1.0, 0.775, -1.0);
const pageM = std(0xfbf8f0, { roughness: 0.9 });
const STACK = new THREE.Group(); lab.add(STACK); STACK.position.set(0.95, 0.775, -0.92);
const PAGES = []; for (let i = 0; i < 60; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.0022, 0.297), pageM); p.position.y = 0.0011 + i * 0.0024; p.rotation.y = (Math.sin(i * 7.1) * 0.04); p.castShadow = true; STACK.add(p); PAGES.push(p); }
function pages(k, t) { const n = Math.floor(k * PAGES.length); PAGES.forEach((p, i) => { p.visible = i < n; p.position.x = 0; }); const top = PAGES[Math.min(n, PAGES.length - 1)]; if (n < PAGES.length) { const u = (k * PAGES.length) % 1; top.visible = true; top.position.y = 0.0011 + n * 0.0024 + 0.12 * (1 - smooth(u)); top.position.x = 0.1 * (1 - smooth(u)); } }
const coverTex = (() => { const [c, x] = canvas(420, 640); const g = x.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, '#1b4a8a'); g.addColorStop(1, '#0d2445'); x.fillStyle = g; x.fillRect(0, 0, 420, 640);
  x.fillStyle = '#ffd23f'; x.font = `900 44px ${FONT}`; x.textAlign = 'center'; ['THE DIVING', 'BELL AND', 'THE', 'BUTTERFLY'].forEach((l, i) => x.fillText(l, 210, 120 + i * 56));
  x.fillStyle = '#ff9f43'; x.beginPath(); x.ellipse(170, 450, 50, 34, -0.5, 0, 6.3); x.ellipse(250, 450, 50, 34, 0.5, 0, 6.3); x.fill(); x.fillStyle = '#fff'; x.font = `700 28px ${FONT}`; x.fillText('J.-D. BAUBY', 210, 590); return tx(c); })();
const bookMats = [std(0xf4efe6), std(0xf4efe6), std(0xf4efe6), std(0xf4efe6), new THREE.MeshStandardMaterial({ map: coverTex, roughness: 0.5 }), std(0x0d2445)];
const BOOKS = new THREE.Group(); lab.add(BOOKS); BOOKS.position.set(0.95, 0.775, -0.95);
const BK = []; for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.22, 0.03), bookMats); b.castShadow = true; BOOKS.add(b); BK.push(b); }
function books(t, k) { BK.forEach((b, i) => { const at = 0.1 + i * 0.4, u = smooth(range(t, at, 0.3)); b.visible = t > at; const row = false; const x = -0.16 + i * 0.16;
  b.position.set(x, 0.11 + (row ? 0 : 0) + 0.3 * (1 - u), row ? -0.05 : 0.08); b.rotation.set(row ? -0.12 : -0.5, 0, 0); }); }

// ======================= hospital room (pale green walls, bed, window, his chair) =======================
const HO = V(120, 0, 0);
const hs = new THREE.Group(); hs.position.copy(HO); scene.add(hs); const HS = hs;
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0xc9d4d2, { roughness: 0.55 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; hs.add(fl);
  const wm = std(0xdcefe6, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.6], 0], [[-2.2, 1.6, 0], Math.PI / 2], [[2.2, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; hs.add(m); }
  const [c, x] = canvas(512, 640); const g = x.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, '#9fd2ff'); g.addColorStop(1, '#e6f4ff'); x.fillStyle = g; x.fillRect(0, 0, 512, 640);
  x.fillStyle = '#7fa8c8'; x.fillRect(0, 470, 512, 170); x.strokeStyle = '#f7f7f2'; x.lineWidth = 26; x.strokeRect(0, 0, 512, 640); x.beginPath(); x.moveTo(256, 0); x.lineTo(256, 640); x.stroke();
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.25), new THREE.MeshBasicMaterial({ map: tx(c), toneMapped: false })); win.position.set(-0.75, 1.7, -1.585); hs.add(win);
  const white = std(0xf2f4f5, { roughness: 0.4 }), steel = std(0xb8c2c8, { metalness: 0.6, roughness: 0.35 });
  const bed = new THREE.Group(); bed.position.set(1.15, 0, -0.9); hs.add(bed);
  const mat = new THREE.Mesh(new RoundedBoxGeometry(0.95, 0.18, 2.0, 3, 0.06), std(0xffffff, { roughness: 0.85 })); mat.position.set(0, 0.62, 0); bed.add(mat);
  const blanket = new THREE.Mesh(new RoundedBoxGeometry(0.98, 0.06, 1.2, 3, 0.03), std(0x7fb3d5, { roughness: 0.9 })); blanket.position.set(0, 0.72, 0.35); bed.add(blanket);
  const pil = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.12, 0.35, 3, 0.05), std(0xffffff, { roughness: 0.9 })); pil.position.set(0, 0.76, -0.7); bed.add(pil);
  const frame = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.08, 2.05, 2, 0.02), steel); frame.position.set(0, 0.5, 0); bed.add(frame);
  const head = new THREE.Mesh(new RoundedBoxGeometry(1.0, 0.6, 0.05, 2, 0.02), white); head.position.set(0, 0.85, -1.02); bed.add(head);
  for (const [x2, z] of [[-0.45, -0.95], [0.45, -0.95], [-0.45, 0.95], [0.45, 0.95]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 8), steel); l.position.set(x2, 0.25, z); bed.add(l); }
  bed.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.userData.noClip = true; } });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.8, 8), steel); pole.position.set(-1.3, 0.9, -1.1); hs.add(pole);
  const bag = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.2, 0.03, 2, 0.01), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, transmission: 0.4, roughness: 0.2, transparent: true, opacity: 0.8 })); bag.position.set(-1.3, 1.65, -1.08); hs.add(bag);
  const s = new THREE.DirectionalLight(0xfff4e0, 2.2); s.position.set(-2, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); hs.add(s, s.target);
  hs.add(new THREE.HemisphereLight(0xffffff, 0x9aa0a0, 1.8)); }
const SEAT = W2(V(0, 0, -0.55), HO);
const HCHAIR = new THREE.Group(); hs.add(HCHAIR); HCHAIR.position.set(0, 0, -0.55 - 0.24);
{ const vin = std(0x3f8f9a, { roughness: 0.45 }), steel = std(0xb8c2c8, { metalness: 0.6, roughness: 0.35 });
  const seat = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.12, 0.55, 3, 0.04), vin); seat.position.set(0, 0.38, 0.22); HCHAIR.add(seat);
  const back = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.72, 0.12, 3, 0.05), vin); back.position.set(0, 0.78, -0.08); back.rotation.x = -0.12; HCHAIR.add(back);
  for (const sx of [-1, 1]) { const arm = new THREE.Mesh(new RoundedBoxGeometry(0.09, 0.08, 0.5, 2, 0.03), vin); arm.position.set(sx * 0.35, 0.6, 0.2); HCHAIR.add(arm);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.2, 8), steel); post.position.set(sx * 0.35, 0.48, 0.38); HCHAIR.add(post);
    for (const z of [0.0, 0.44]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.017, 0.017, 0.33, 8), steel); leg.position.set(sx * 0.27, 0.165, z); HCHAIR.add(leg); } }
  HCHAIR.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } }); }
// Bauby seated, body still; only the left eyelid moves. eyeL: 0 open .. 1 closed; right eye stays closed (it was sewn shut)
function bauby(t, eyeL = 0, extra = {}) { place(HEN, t, SEAT, 0, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: 0.45 }, ...extra }); HEN.setFace({ blinkL: eyeL, blinkR: 0.9, look: [0, -0.05], brow: 0.1 }); }
const HELP = W2(V(-0.5, 0, -0.35), HO);
function helper(t) { place(BRE, t, HELP, 0.9, '56_07', 1.0, 0.3); BRE.setFace({ blink: blinkAt(t + 0.9), smile: 0.25, look: [0.4, 0] }); }
// screen position (in % of the frame) of a world point
function scr(v) { CAM.updateMatrixWorld(true); const p = v.clone().project(CAM); return [(p.x + 1) * 50, (1 - p.y) * 50]; }
const ring = (v, col = '#ffd23f') => { const [x, y] = scr(v); return `<div style="position:absolute;left:${x}%;top:${y}%;width:120px;height:120px;margin:-60px 0 0 -60px;border:9px solid ${col};border-radius:50%;box-shadow:0 0 18px ${col}"></div>`; };
// the frequency alphabet his helper read out
const ALPHA = 'ESARINTULOMDPCFBVHGJQZYXKW'.split('');
const strip = (hi) => `<div style="position:absolute;left:0;right:0;top:27%;text-align:center;white-space:nowrap">${ALPHA.slice(0, 11).map((c, i) => `<span style="display:inline-block;width:48px;font:900 ${i === hi ? 50 : 36}px Montserrat,Cap,sans-serif;color:${i === hi ? '#111' : '#fff'};background:${i === hi ? '#ffd23f' : 'rgba(0,0,0,.45)'};border-radius:10px;margin:2px;padding:4px 0">${c}</span>`).join('')}</div>`;
// paper butterfly for the ending
const BUT = new THREE.Group(); scene.add(BUT); BUT.visible = false;
{ const [c, x] = canvas(256, 256); x.fillStyle = '#ffb020'; x.beginPath(); x.ellipse(128, 100, 110, 80, 0, 0, 6.3); x.fill(); x.fillStyle = '#ff7a20'; x.beginPath(); x.ellipse(128, 190, 70, 55, 0, 0, 6.3); x.fill(); x.fillStyle = '#3a1a08'; x.beginPath(); x.ellipse(170, 90, 22, 18, 0, 0, 6.3); x.fill();
  const wm = new THREE.MeshStandardMaterial({ map: tx(c), side: THREE.DoubleSide, transparent: true, alphaTest: 0.5, roughness: 0.6, emissive: 0xff8a20, emissiveIntensity: 0.25 });
  for (const s of [-1, 1]) { const piv = new THREE.Group(); BUT.add(piv); const w = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.05), wm); w.position.x = 0.025 * s; if (s < 0) w.scale.x = -1; piv.add(w); piv.userData.s = s; }
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.05, 6), std(0x2a1408)); body.rotation.x = Math.PI / 2; BUT.add(body); BUT.traverse(o => { o.userData.noClip = true; }); }
function butterfly(t, from, to, k) { BUT.visible = true; BUT.position.copy(L3(from, to, smooth(k))).add(V(0, 0.02 * Math.sin(t * 7), 0)); BUT.rotation.set(0.3, 0.4, 0.2);
  BUT.children.forEach(p => { if (p.userData.s) p.rotation.y = p.userData.s * (0.2 + 0.9 * Math.abs(Math.sin(t * 14))); }); }

const blinkEv = (t, at, d = 0.22) => { const u = (t - at) / d; return u < 0 || u > 1 ? 0 : Math.sin(u * Math.PI); };
const eyeShot = (t, side = 0.15, dist = 0.32, fov = 30) => { const e = HEN.eyePos(0), hp = HEN.headPos(); const f = HEN.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  shotCam(e.clone().addScaledVector(f, dist).addScaledVector(sd, side * dist).add(V(0, 0.01, 0)).add(hand(t, 1)), e.clone().add(V(0, -0.012, 0)), fov, 0.01); return e; };


// ======================= JESSOP reel: Violet Jessop survived Olympic 1911, Titanic 1912, Britannic 1916 (named real person) =======================
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
const tag = (v, s, bg = '#fff', col = '#111', size = 36, dx = 0, dy = 0) => { const [x, y] = scr(v); return `<div style="position:absolute;left:${x}%;top:${y}%;transform:translate(-50%,-50%) translate(${dx}px,${dy}px);white-space:nowrap;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:6px 16px;border-radius:12px;box-shadow:0 6px 18px rgba(0,0,0,.4)">${s}</div>`; };
let SUIT = null; BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) SUIT = o.material; });
const suit = (c) => { if (SUIT) { SUIT.color.setHex(c); SUIT.needsUpdate = true; } };
HEN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material.color.set(0x1c2740); o.material.needsUpdate = true; } });
const kneesIn = (P, k = 0.3) => { const L = P.root.getObjectByName('LeftUpLeg'), R = P.root.getObjectByName('RightUpLeg'); if (L && R) { L.rotateZ(k); R.rotateZ(-k); P.root.updateMatrixWorld(true); } };
// ---- one sea world (night / day / Aegean looks swap the sky, fog and light) ----
const SO = V(600, 0, 0); const sw = new THREE.Group(); sw.position.copy(SO); scene.add(sw);
const SG = new THREE.PlaneGeometry(150, 150, 150, 150); SG.rotateX(-Math.PI / 2); const S0 = SG.attributes.position.array.slice();
const seaM = new THREE.MeshStandardMaterial({ color: 0x1f4a66, roughness: 0.22, metalness: 0.15 });
const SEA = new THREE.Mesh(SG, seaM); SEA.userData.noClip = true; SEA.receiveShadow = true; sw.add(SEA);
const waveY = (x, z, t, A = 1) => A * (0.16 * Math.sin(0.55 * x + 0.3 * z + t * 1.3) + 0.1 * Math.sin(0.9 * z - 0.4 * x + t * 1.9 + 1.2) + 0.05 * Math.sin(1.7 * x + 1.3 * z + t * 2.7));
let SEAA = 1; function waves(t) { const p = SG.attributes.position; for (let i = 0; i < p.count; i++) { const x = S0[i * 3], z = S0[i * 3 + 2]; p.setY(i, waveY(x, z, t, SEAA)); } p.needsUpdate = true; SG.computeVertexNormals(); }
const SKY = {}; { const mk = (top, mid, bot, stars) => { const m = skyDome(sw, top, mid, bot); m.scale.setScalar(2.4); m.position.y = -4; m.visible = false; m.userData.noClip = true;
    if (stars) { const tx2 = m.material.map; const c = tx2.image, x = c.getContext('2d'); x.fillStyle = '#fff'; for (let i = 0; i < 260; i++) { const r = rnd(i * 3) * 1.3 + 0.3; x.globalAlpha = 0.4 + rnd(i) * 0.6; x.fillRect(rnd(i * 7) * 256, rnd(i * 11) * 220, r, r); } x.globalAlpha = 1; tx2.needsUpdate = true; } return m; };
  SKY.n = mk('#02040c', '#0b1a33', '#1b3050', true); SKY.d = mk('#3c86d8', '#8fc2ee', '#dcecf8'); SKY.a = mk('#4a8fd0', '#a8d0ee', '#f3e6cf'); }
const SUN = new THREE.DirectionalLight(0xfff1dc, 2.4); SUN.position.set(-20, 30, 25); SUN.castShadow = true; SUN.shadow.mapSize.set(2048, 2048); Object.assign(SUN.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, far: 120 }); sw.add(SUN, SUN.target);
const HEMI = new THREE.HemisphereLight(0xdfefff, 0x203040, 1.5); sw.add(HEMI);
const MOON = new THREE.DirectionalLight(0x9fb8ff, 0.0); MOON.position.set(15, 25, -10); sw.add(MOON);
const LAMP = new THREE.PointLight(0xffd8a0, 0, 12, 1.6); sw.add(LAMP);
function look(t, k) { for (const s of Object.values(SKY)) s.visible = false; SKY[k].visible = true;
  if (k === 'n') { seaM.color.setHex(0x1d4068); SUN.intensity = 0; HEMI.intensity = 0.95; HEMI.color.setHex(0x9fb8e8); MOON.intensity = 1.8; scene.fog = new THREE.Fog(0x0b1a33, 25, 75); }
  else { seaM.color.setHex(k === 'a' ? 0x1f5f86 : 0x22557a); SUN.intensity = 2.4; HEMI.intensity = 1.5; HEMI.color.setHex(0xdfefff); MOON.intensity = 0; scene.fog = new THREE.Fog(k === 'a' ? 0xe6e2d6 : 0xd6e6f2, 35, 78); } }
// ---- Olympic-class liner (sisters look alike): bow at +x, waterline y = 0; length ~44 (miniature, placed far) ----
function liner(o = {}) { const g = new THREE.Group(); const L = 44, Bm = 4.8, H = 4.2; const white = o.white;
  const hg = new THREE.BoxGeometry(L, H, Bm, 60, 4, 6); const p = hg.attributes.position; const cols = [];
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const u = x / (L / 2); let w = 1; if (u > 0.55) w = Math.sqrt(Math.max(0.0, 1 - Math.pow((u - 0.55) / 0.45, 2))); if (u < -0.8) w = Math.sqrt(Math.max(0.05, 1 - Math.pow((-u - 0.8) / 0.2, 2)) );
    const yb = (y + H / 2) / H; w *= 0.55 + 0.45 * Math.min(1, yb * 2.2); p.setZ(i, z * w); p.setY(i, y + H / 2 - 1.6 + (u > 0.6 ? (u - 0.6) * 1.2 * yb : 0));
    const yy = y + H / 2; let c; if (white) c = yy < 1.25 ? [0.62, 0.22, 0.12] : (Math.abs(yy - 2.2) < 0.18 ? [0.15, 0.55, 0.3] : [0.95, 0.95, 0.93]); else c = yy < 1.25 ? [0.55, 0.12, 0.08] : (yy > 3.6 ? [0.95, 0.95, 0.93] : [0.06, 0.06, 0.07]); cols.push(...c); }
  hg.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); hg.computeVertexNormals();
  const hull = new THREE.Mesh(hg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55 })); hull.castShadow = true; g.add(hull);
  const wm = std(0xf2f0ea, { roughness: 0.6 });
  [[0, 2.6 + 0.5, 30, 1.0, 4.0], [-1, 3.6 + 0.4, 24, 0.8, 3.4], [-1.5, 4.4 + 0.3, 16, 0.6, 2.8]].forEach(([x, y, l, h, b]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(l, h, b), wm); m.position.set(x, y, 0); m.castShadow = true; g.add(m); });
  const fm = std(0xd89a3a, { roughness: 0.5 }), bk = std(0x111111);
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.8, 4.2, 20), fm); c.scale.z = 0.8; f.add(c); const top = new THREE.Mesh(new THREE.CylinderGeometry(0.77, 0.77, 0.7, 20), bk); top.scale.z = 0.8; top.position.y = 1.75; f.add(top);
    f.position.set(9 - i * 6.2, 6.6, 0); f.rotation.z = 0.14; g.add(f); }
  for (const x of [17, -17]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 11, 8), std(0x8a6a4a)); m.position.set(x, 7, 0); m.rotation.z = 0.12; g.add(m); }
  for (let i = 0; i < 8; i++) for (const s of [-1, 1]) { const b = new THREE.Mesh(new RoundedBoxGeometry(1.3, 0.35, 0.45, 2, 0.1), std(0xffffff)); b.position.set(10 - i * 2.4 - (i > 3 ? 4 : 0), 4.75, s * 1.85); g.add(b); }
  if (white) for (const [x, s] of [[4, 1], [-12, 1], [4, -1], [-12, -1]]) { const [c, xx] = canvas(128, 128); xx.fillStyle = '#fff'; xx.fillRect(0, 0, 128, 128); xx.fillStyle = '#d0202a'; xx.fillRect(48, 12, 32, 104); xx.fillRect(12, 48, 104, 32); const m = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.9), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 })); m.position.set(x, 3.0, s * 2.42); if (s < 0) m.rotation.y = Math.PI; g.add(m); }
  // lit portholes (emissive dots), both sides
  const [pc, px] = canvas(1024, 64); px.fillStyle = '#000'; px.fillRect(0, 0, 1024, 64); px.fillStyle = '#ffd890'; for (let r = 0; r < 3; r++) for (let i = 0; i < 90; i++) if (rnd(i * 13 + r) > 0.25) { px.beginPath(); px.arc(12 + i * 11.2, 12 + r * 20, 3, 0, 7); px.fill(); }
  const PM = new THREE.MeshBasicMaterial({ map: tx(pc), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0 });
  for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(L * 0.8, 2.2), PM); m.position.set(-1, 2.2, s * 2.47); if (s < 0) m.rotation.y = Math.PI; g.add(m); }
  // propellers at the stern (3), spin with g.userData.spin
  const PR = []; for (const z of [-1.3, 0, 1.3]) { const pr = new THREE.Group(); for (let k = 0; k < 3; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.9, 0.35), std(0xb08a40, { metalness: 0.8, roughness: 0.3 })); b.position.y = 0.45; const h = new THREE.Group(); h.rotation.x = k * Math.PI * 2 / 3; b.rotation.y = 0.5; h.add(b); pr.add(h); } pr.position.set(-21.6, -1.0, z); g.add(pr); PR.push(pr); }
  g.traverse(m => { if (m.isMesh) m.userData.noClip = true; });
  g.userData = { PM, PR, noClip: true }; return g; }
const SHIP = liner({}); sw.add(SHIP); const WSHIP = liner({ white: true }); sw.add(WSHIP);
// HMS Hawke: grey cruiser with a ram bow, two funnels
const HAWKE = new THREE.Group(); { const gm = std(0x7a8288, { roughness: 0.6 }); const hg = new THREE.BoxGeometry(26, 2.6, 3.2, 30, 2, 4); const p = hg.attributes.position; for (let i = 0; i < p.count; i++) { const u = p.getX(i) / 13; let w = 1; if (u > 0.5) w = Math.max(0.03, 1 - (u - 0.5) / 0.5); p.setZ(i, p.getZ(i) * w); p.setY(i, p.getY(i) + 0.3); }
  hg.computeVertexNormals(); const h = new THREE.Mesh(hg, gm); h.castShadow = true; HAWKE.add(h); const sup = new THREE.Mesh(new THREE.BoxGeometry(8, 1.2, 2.2), gm); sup.position.set(-1, 2.2, 0); HAWKE.add(sup);
  for (const x of [1.5, -2.5]) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 2.8, 16), std(0x55595c)); f.position.set(x, 3.6, 0); HAWKE.add(f); } const m = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 7, 8), std(0x55595c)); m.position.set(4, 4.5, 0); HAWKE.add(m);
  HAWKE.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); } sw.add(HAWKE);
// splash / mine plume sprites
const SPL = []; { const [c, x] = canvas(128, 128); const g = x.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); const T = tx(c);
  for (let i = 0; i < 24; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: T, transparent: true, depthWrite: false })); s.userData.noClip = true; s.visible = false; sw.add(s); SPL.push(s); } }
function splash(t, at, k, h = 6, w = 3, big = 1) { SPL.forEach((s, i) => { const u = clamp(k * 1.3 - (i % 6) * 0.06); s.visible = k > 0 && u > 0 && u < 1; if (!s.visible) return; const a = i * 2.4;
  s.position.set(at.x + Math.cos(a) * w * u * (0.3 + rnd(i) * 0.7), at.y + h * Math.sin(u * Math.PI) * (0.4 + rnd(i * 3) * 0.6), at.z + Math.sin(a) * w * u * 0.6); const sc = big * (1.2 + rnd(i * 5) * 1.6) * (0.5 + u); s.scale.set(sc, sc, sc); s.material.opacity = 1 - u; }); }
// ---- wooden lifeboat (real size ~7 m), seat at y = +0.2 on its thwart ----
const BOAT = new THREE.Group(); { const pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12; pts.push(new THREE.Vector2(0.05 + 1.05 * Math.sin(u * Math.PI / 2), -0.55 + u * 1.0)); }
  const lg = new THREE.LatheGeometry(pts, 40, 0, Math.PI * 2); lg.scale(3.4, 1, 1); const wood = std(0xf4f2ec, { roughness: 0.6, side: THREE.DoubleSide }); const hull = new THREE.Mesh(lg, wood); hull.castShadow = true; BOAT.add(hull);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.1, 0.06, 8, 60), std(0x8a5a32)); rim.rotation.x = Math.PI / 2; rim.scale.set(3.4, 1, 1); rim.position.y = 0.45; BOAT.add(rim);
  for (const x of [-2.2, -0.8, 0.6, 2.0]) { const th = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.06, 2.0), std(0x9a6a3a)); th.position.set(x, 0.05, 0); BOAT.add(th); }
  const inner = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 1.8), std(0x9a6a3a)); inner.rotation.x = -Math.PI / 2; inner.position.y = -0.4; BOAT.add(inner);
  BOAT.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); } sw.add(BOAT);
// the baby: wrapped white bundle with a little face
const BABY = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.22, 6, 14), std(0xf6f3ea, { roughness: 0.9 })); b.rotation.z = Math.PI / 2; BABY.add(b); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.075, 18, 12), std(0xf0c8a8, { roughness: 0.7 })); hd.position.set(0.17, 0.03, 0); BABY.add(hd);
  const hood = new THREE.Mesh(new THREE.SphereGeometry(0.095, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.6), std(0xf6f3ea, { roughness: 0.9 })); hood.position.set(0.16, 0.035, 0); hood.rotation.z = -1.2; BABY.add(hood); BABY.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); } BABY.scale.setScalar(0.75); scene.add(BABY);
// boat on the waves at local (x, z), facing ry; returns world matrix helpers
function boat(t, x, z, ry, A = 1) { BOAT.visible = true; const y = waveY(x, z, t, A) - 0.05; BOAT.position.set(x, y, z); BOAT.rotation.set(0.04 * Math.sin(t * 1.4), ry, 0.05 * Math.sin(t * 1.1 + 1)); BOAT.updateMatrixWorld(true); return BOAT; }
// Violet seated on a thwart of the boat; o.baby = holds the baby in her lap
function violet(t, lx, o = {}) { const at = BOAT.localToWorld(V(lx, 0.05, 0)); const ry = BOAT.rotation.y + (o.turn ?? Math.PI / 2); place(BRE, t, at, ry, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: 0.03 }, head: o.head, neck: o.neck });
  BRE.root.rotateZ(BOAT.rotation.z * 0.8); BRE.root.updateMatrixWorld(true); kneesIn(BRE, 0.3);
  BRE.setFace({ smile: o.smile ?? 0, worry: o.worry ?? 0, brow: o.brow ?? 0, jaw: o.jaw ?? 0, look: o.look || [0, -0.1], blink: blinkAt(t + 0.4, 2.7) });
  BABY.visible = !!o.baby; if (o.baby) { const hp = BRE.headPos(), f = BRE.mouthPos().sub(hp); f.y = 0; f.normalize(); BABY.position.copy(hp).addScaledVector(f, 0.24).add(V(0, -0.46, 0)); BABY.rotation.set(0, Math.atan2(-f.z, f.x) + Math.PI / 2 + 0.4, 0.25); } }
const sW = (x, y, z) => W2(V(x, y, z), SO);
function shipAt(S, t, x, z, ry, o = {}) { S.visible = true; S.position.set(x, (o.dy || 0) + 0.12 * Math.sin(t * 0.7), z); S.rotation.set(o.rx || 0, ry, o.rz || 0); S.userData.PM.opacity = o.lights || 0; S.userData.PR.forEach(p => p.rotation.x = t * (o.spin || 0)); }
// ---- deck of a liner for the ending (rail, planks, a lifeboat on davits, a funnel), local origin = deck ----
const DECK = new THREE.Group(); sw.add(DECK); { const pl = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), pbr('laminate_floor_02', 4, { color: 0xd8b48a })); pl.rotation.x = -Math.PI / 2; pl.receiveShadow = true; DECK.add(pl);
  const rm = std(0xf2f0ea, { roughness: 0.5 }); const top = new THREE.Mesh(new THREE.BoxGeometry(14, 0.06, 0.08), std(0x8a5a32)); top.position.set(0, 1.05, 2.3); DECK.add(top);
  for (let i = 0; i < 29; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.05, 6), rm); p.position.set(-7 + i * 0.5, 0.52, 2.3); DECK.add(p); } for (const y of [0.4, 0.75]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 14, 6), rm); r.rotation.z = Math.PI / 2; r.position.set(0, y, 2.3); DECK.add(r); }
  const wall = new THREE.Mesh(new THREE.BoxGeometry(14, 2.6, 0.2), rm); wall.position.set(0, 1.3, -2.4); DECK.add(wall); for (let i = 0; i < 7; i++) { const w = new THREE.Mesh(new THREE.CircleGeometry(0.22, 24), std(0x2a3a4a, { roughness: 0.2, metalness: 0.5 })); w.position.set(-6 + i * 2, 1.5, -2.29); DECK.add(w); }
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.7, 9, 24), std(0xd89a3a, { roughness: 0.5 })); fun.position.set(-3, 6.5, -4.5); fun.rotation.z = 0.12; DECK.add(fun); const ft = new THREE.Mesh(new THREE.CylinderGeometry(1.62, 1.62, 1.4, 24), std(0x111111)); ft.position.set(-3.6, 10.3, -4.5); ft.rotation.z = 0.12; DECK.add(ft);
  DECK.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.castShadow = o.receiveShadow = true; } }); }
DECK.position.set(0, 9, 0);
// ---- huge stern of the Britannic for the propeller shot: hull end rising out of the water, 2 giant props ----
const STERN = new THREE.Group(); sw.add(STERN); const BPR = []; { const hm = std(0xf2f0ea, { roughness: 0.55 }), red = std(0x9a3a22, { roughness: 0.6 });
  const pts = []; for (let i = 0; i <= 14; i++) { const u = i / 14; pts.push(new THREE.Vector2(0.4 + 5.6 * Math.sin(u * Math.PI / 2), -10 + u * 20)); } const g = new THREE.LatheGeometry(pts, 40, Math.PI, Math.PI); g.rotateZ(Math.PI / 2);
  const low = new THREE.Mesh(new THREE.CylinderGeometry(6, 3, 24, 32, 1, false, 0, Math.PI), red); low.rotation.z = Math.PI / 2; low.rotation.y = Math.PI / 2; low.scale.set(1, 1, 0.6); low.position.set(-12, 0, 0); STERN.add(low);
  const up = new THREE.Mesh(new THREE.BoxGeometry(24, 7, 9), hm); up.position.set(-12, 3.5, 0); STERN.add(up); const band = new THREE.Mesh(new THREE.BoxGeometry(24.05, 0.5, 9.05), std(0x2f9a5a)); band.position.set(-12, 2.4, 0); STERN.add(band);
  for (const z of [-2.6, 2.6]) { const pr = new THREE.Group(); const hub = new THREE.Mesh(new THREE.SphereGeometry(0.6, 16, 12), std(0x8a6a30, { metalness: 0.8, roughness: 0.3 })); pr.add(hub);
    for (let k = 0; k < 3; k++) { const h = new THREE.Group(); h.rotation.x = k * Math.PI * 2 / 3; const b = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), std(0xb08a40, { metalness: 0.85, roughness: 0.28 })); b.scale.set(0.15, 1.9, 0.8); b.position.y = 1.9; b.rotation.y = 0.5; h.add(b); pr.add(h); }
    pr.position.set(0.8, -1.2, z); pr.rotation.y = 0; STERN.add(pr); BPR.push(pr); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 4, 10), std(0x666666)); sh.rotation.z = Math.PI / 2; sh.position.set(-1.2, -1.2, z); STERN.add(sh); }
  const rud = new THREE.Mesh(new THREE.BoxGeometry(2.2, 5, 0.3), red); rud.position.set(0.9, -0.5, 0); STERN.add(rud);
  STERN.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.castShadow = true; } }); }
function B(t, w) { base(t, w); OC_hide(); sw.visible = w !== 'lab' && w !== 'xr'; [SHIP, WSHIP, HAWKE, BOAT, BABY, DECK, STERN].forEach(o => o.visible = false); SPL.forEach(s => s.visible = false); LAMP.intensity = 0; SEAA = 1; suit(0x5a6b8c); }
function OC_hide() {}
function skyFollow() { for (const s of Object.values(SKY)) if (s.visible) { s.position.copy(sw.worldToLocal(CAM.position.clone())); s.position.y -= 4; } }
const FN = [
  // 0 HOOK: night, the Titanic's stern rising out of the sea with lights on; Violet in a lifeboat in front holding a baby
  (t, T) => { B(t, 'sea'); look(t, 'n'); waves(t); const k = smooth(t / T.dur); shipAt(SHIP, t, 0, -34, 0.35, { rz: -0.32 - 0.05 * k, dy: -4.2 - 0.6 * k, lights: 0.9 * (0.85 + 0.15 * Math.sin(t * 23) * (rnd(Math.floor(t * 9)) > 0.7 ? 1 : 0)) });
    boat(t, 1.2, 1.5, Math.PI / 2 + 0.1); violet(t, -0.8, { baby: true, turn: Math.PI / 2 - 1.1, worry: 0.6, brow: 0.3, look: [-0.5, 0.2], head: [0.15, -0.6, 0] }); LAMP.position.copy(BOAT.position).add(V(0.6, 1.8, 1.4)); LAMP.intensity = 7;
    shotCam(sW(lerp(1.7, 1.5, k), 2.2, lerp(6.4, 5.9, k)).add(hand(t, 1.5)), sW(0.2, 0.4, -14), 50, 0);
    return { exposure: 1.25, bloom: 0.5, gfx: Q(t) }; },
  // 1 1911: day, the Olympic; the grey warship HMS Hawke rams her side near the stern (splash)
  (t, T) => { B(t, 'sea'); look(t, 'd'); waves(t); shipAt(SHIP, t, 4, -26, 0); const hit = T.dur * 0.55; const u = smooth(Math.min(1, t / hit)); HAWKE.visible = true;
    HAWKE.position.set(-15.2 - 12 * (1 - u), 0.05 * Math.sin(t), -12 + 22 * (1 - u)); HAWKE.rotation.set(0, 1.07, t > hit ? -0.03 : 0); splash(t, V(-9, 1, -23.2), smooth(range(t, hit, 1.2)), 7, 4);
    shotCam(sW(12, 6, 16).add(hand(t, 2)), sW(-8, 2, -14), 52, 0);
    return { exposure: 1.05, gfx: gfxBox(chip('OLYMPIC, 1911', '#fff', '#111', 46 * pop(t, 0.15)), 8) + (t > hit ? gfxBox(chip('RAMMED!', '#d62839', '#fff', 52 * pop(t, hit)), 15) : '') }; },
  // 2 a year later the Titanic sails: the liner glides past low over the water, smoke from three funnels
  (t, T) => { B(t, 'sea'); look(t, 'd'); waves(t); shipAt(SHIP, t, -6 + t * 2.2, -16, -0.12); shotCam(sW(10, 1.6, 12).add(hand(t, 1.5)), sW(-2 + t * 1.5, 4.5, -16), 50, 0);
    return { exposure: 1.05, gfx: gfxBox(chip('TITANIC, 1912', '#fff', '#111', 50 * pop(t, 0.2)), 8) + (t > 1.0 ? gfxBox(chip('HER SISTER SHIP', '#2f8fd6', '#fff', 40 * pop(t, 1.0)), 15) : '') }; },
  // 3 at night the lifeboat is lowered down the ship's lit side; the officer leans from the deck; she holds the baby
  (t, T) => { B(t, 'sea'); look(t, 'n'); waves(t); shipAt(SHIP, t, 0, -7.5, 0, { lights: 0.95, rz: -0.03 }); SHIP.scale.setScalar(1); const k = smooth(range(t, 0, T.dur));
    boat(t, -3, -3.0, 0); BOAT.position.y = lerp(3.2, 0.1, k) + (k > 0.98 ? waveY(-3, -3.0, t) : 0); BOAT.rotation.set(0, 0, 0); BOAT.updateMatrixWorld(true); violet(t, 0.6, { baby: t > 0.5, worry: 0.5, look: [0.2, 0.25], head: [0.25, 0, 0] });
    place(HEN, t, sW(-2.2, 5.1, -5.6), 0.1, '56_07', 1.0, 0.3, { spine: [0.35, 0, 0] }); HEN.setFace({ worry: 0.5, look: [0, -0.4] }); LAMP.position.copy(BOAT.position).add(V(1, 2, 2)); LAMP.intensity = 5;
    { const bp = BOAT.getWorldPosition(V()); shotCam(bp.clone().add(V(2.0, 1.1, 3.2)).add(hand(t, 1)), bp.clone().add(V(0.4, 0.9, 0)), 46, 0); }
    return { exposure: 1.25, bloom: 0.4, gfx: gfxBox(chip('LIFEBOAT 16', '#fff', '#111', 46 * pop(t, 0.15)), 8) + (t > 0.9 ? gfxBox(chip('KEEP THIS BABY SAFE', '#ffd23f', '#111', 40 * pop(t, 0.9)), 15) : '') }; },
  // 4 1916: the white hospital ship Britannic, a mine blows a column of water at her bow
  (t, T) => { B(t, 'sea'); look(t, 'a'); waves(t); suit(0xeeeeee); const hit = T.dur * 0.6; const k = smooth(range(t, hit, T.dur - hit)); shipAt(WSHIP, t, 2, -24, -0.3, { rz: -0.05 * k, dy: -0.4 * k, rx: 0.04 * k });
    splash(t, V(11.5, 0.5, -18.4), smooth(range(t, hit, 1.6)), 16, 4, 2.2); shotCam(sW(-6, 5, 20).add(hand(t, 2)).add(V(0.15 * Math.sin(t * 30) * Math.exp(-(t - hit) * 3) * (t > hit ? 1 : 0), 0, 0)), sW(8, 3.5, -20), 52, 0);
    return { exposure: 1.05, gfx: gfxBox(chip('BRITANNIC, 1916', '#fff', '#111', 46 * pop(t, 0.15)), 8) + (t > hit ? gfxBox(chip('MINE!', '#d62839', '#fff', 56 * pop(t, hit)), 15) : '') }; },
  // 5 the lifeboat drifts toward the giant spinning propellers of the raised stern; she jumps (splash)
  (t, T) => { B(t, 'sea'); look(t, 'a'); waves(t); suit(0xeeeeee); STERN.visible = true; STERN.position.set(9, 1.2, -14); STERN.rotation.set(0, -0.5, 0.22); BPR.forEach((p, i) => p.rotation.x = t * 4 * (i ? 1 : -1));
    const k = smooth(t / T.dur); boat(t, lerp(-2, 2.5, k), lerp(-1, -6, k), 0.6); const jump = T.dur * 0.62; if (t < jump) violet(t, 1.6, { worry: 0.9, brow: 0.5, look: [0.5, 0.2], head: [0.1, 0.4, 0] }); else { BABY.visible = false; }
    splash(t, BOAT.localToWorld(V(1.6, 0, 1.6)).sub(SO), smooth(range(t, jump, 0.9)), 2.2, 1.2);
    shotCam(sW(-1.8, 1.8, 4.5).add(hand(t, 1.5)), sW(3.5, 1.6, -8), 50, 0);
    return { exposure: 1.05, gfx: gfxBox(chip('PROPELLERS!', '#d62839', '#fff', 50 * pop(t, 0.3)), 8) + (t > jump ? gfxBox(chip('SHE JUMPED', '#ffd23f', '#111', 44 * pop(t, jump)), 15) : '') }; },
  // 6 in the water: only her head above the waves; a broken plank bumps her head; then she is pulled up
  (t, T) => { B(t, 'sea'); look(t, 'a'); waves(t); suit(0xeeeeee); const at = sW(0, waveY(0, 0, t) - 1.3, 0); place(BRE, t, at, 0.55, '56_07', 0.5, 0.3, { head: [-0.25, 0, 0] });
    BRE.setFace({ worry: 0.9, brow: 0.6, jaw: 0.2, blink: t > 0.9 && t < 1.15 ? 1 : 0, look: [0.2, 0.3] }); const hp = BRE.headPos(); const k = smooth(t / T.dur);
    shotCam(hp.clone().add(V(0.8, 0.08, 1.3)).add(hand(t, 2)), hp.clone().add(V(0, 0.0, 0)), 44, 0.05 * Math.sin(t * 2));
    return { exposure: 1.1 + (t > 0.9 && t < 1.1 ? 0.25 : 0), gfx: (t > 0.9 ? gfxBox(chip('HEAD INJURY', '#d62839', '#fff', 46 * pop(t, 0.9)), 8) : '') + (t > T.dur * 0.55 ? gfxBox(chip('SHE LIVED', '#2f9a4a', '#fff', 50 * pop(t, T.dur * 0.55)), 15) : '') }; },
  // 7 callback: decades at sea; she stands at the rail of a liner's deck in daylight, smiling at the sea; held ~2 s
  (t, T) => { B(t, 'sea'); look(t, 'd'); waves(t); SEAA = 0.6; DECK.visible = true; const at = W2(V(0.6, 9, 1.6), SO); place(BRE, t, at, 0.3, '56_07', 0.8, 0.3); BRE.setFace({ smile: 0.7, look: [0.3, 0.05], blink: blinkAt(t + 0.6, 2.6) });
    const hp = BRE.headPos(); const k = smooth(t / T.dur); shotCam(hp.clone().add(V(lerp(0.9, 1.2, k), lerp(-0.1, 0.05, k), lerp(1.5, 2.1, k))).add(hand(t, 1)), hp.clone().add(V(-0.1, -0.3, 0)), 46, 0);
    return { exposure: 1.05, gfx: gfxBox(chip('MISS UNSINKABLE', '#ffd23f', '#111', 50 * pop(t, 0.3)), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; skyFollow(); return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
