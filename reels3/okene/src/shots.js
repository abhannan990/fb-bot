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
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHOSE HAND<br>IS THAT?</div>`;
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


// ======================= shared helpers (tags, suit colours, sea world) =======================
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
// ======================= OKENE reel: Harrison Okene, 60 h in an air pocket of the capsized tug Jascon-4 (May 2013, ~30 m deep) =======================
// ---- aim a bone so that its child lies along a world direction (arm posing on top of the mocap) ----
function aimBone(bone, child, dir, k = 1) { bone.updateMatrixWorld(true); const a = bone.getWorldPosition(V()), b = child.getWorldPosition(V()); const cur = b.sub(a).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(cur, dir.clone().normalize()); const qk = new THREE.Quaternion().slerp(q, k);
  const wq = bone.getWorldQuaternion(new THREE.Quaternion()); const pq = bone.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); bone.quaternion.copy(pq.multiply(qk.multiply(wq))); bone.updateMatrixWorld(true); }
const bn = (P, n) => P.root.getObjectByName(n);
function arm(P, side, up, fore, k = 1) { const s = side === 'l' ? 'Left' : 'Right'; aimBone(bn(P, s + 'Arm'), bn(P, s + 'ForeArm'), up, k); if (fore) aimBone(bn(P, s + 'ForeArm'), bn(P, s + 'Hand'), fore, k); P.root.updateMatrixWorld(true); }
const handW = (P, side) => bn(P, (side === 'l' ? 'Left' : 'Right') + 'Hand').getWorldPosition(V());
// ---- the diver: second real_dad in a black wetsuit, yellow helmet with lamp, tank ----
const DIV = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(DIV.root);
DIV.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.color.set(0x15171b); o.material.roughness = 0.45; o.material.needsUpdate = true; } });
{ place(DIV, 0, V(0, 0, 0), 0, '56_07', 0.9, 0.0001); DIV.root.updateMatrixWorld(true); DIV.__hrInv = DIV.head.head.getWorldQuaternion(new THREE.Quaternion()).invert(); }
const HELM = new THREE.Group(); scene.add(HELM); const LAMPS = new THREE.SpotLight(0xfff4d8, 0, 9, 0.42, 0.5, 1.2); const BEAM = new THREE.Group();
{ const yel = new THREE.MeshPhysicalMaterial({ color: 0xf2b81a, roughness: 0.3, metalness: 0.2, clearcoat: 0.8 });
  const sh = new THREE.Mesh(new THREE.SphereGeometry(0.155, 40, 28, Math.PI * 0.5 + 0.95, Math.PI * 2 - 1.9), yel); sh.scale.set(1, 1.12, 1.08); HELM.add(sh);
  const gl = new THREE.Mesh(new THREE.SphereGeometry(0.152, 24, 18, Math.PI * 0.5 - 0.95, 1.9, 0.5, 1.7), new THREE.MeshPhysicalMaterial({ color: 0xcfe8f0, roughness: 0.05, transparent: true, opacity: 0.18, depthWrite: false })); gl.scale.set(1, 1.12, 1.08); gl.userData.noClip = true; HELM.add(gl);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.014, 10, 32), std(0x2b2b2b, { metalness: 0.6, roughness: 0.4 })); rim.position.set(0, -0.005, 0.135); rim.scale.set(0.95, 1.1, 1); HELM.add(rim);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.03, 10, 32), std(0x222222, { metalness: 0.5 })); ring.rotation.x = Math.PI / 2; ring.position.y = -0.16; HELM.add(ring);
  const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.035, 0.09, 16), std(0x333333, { metalness: 0.7 })); lamp.rotation.x = Math.PI / 2; lamp.position.set(0.07, 0.15, 0.06); HELM.add(lamp);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.028, 16), new THREE.MeshBasicMaterial({ color: 0xfff8e0, toneMapped: false })); lens.position.set(0.07, 0.15, 0.106); HELM.add(lens);
  LAMPS.position.set(0.07, 0.15, 0.1); LAMPS.target.position.set(0.07, 0.0, 3); HELM.add(LAMPS, LAMPS.target);
  const bm = new THREE.MeshBasicMaterial({ color: 0xfff1c8, transparent: true, opacity: 0.03, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.25 + i * 0.25, 2.6, 24, 1, true), bm); c.rotation.x = -Math.PI / 2; c.position.z = 1.3; c.userData.noClip = true; BEAM.add(c); }
  BEAM.position.set(0.07, 0.15, 0.1); HELM.add(BEAM);
  const tank = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, 0.45, 8, 16), yel); tank.name = 'TANK'; scene.add(tank); HELM.userData.tank = tank; }
HELM.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
for (const sd of ['Left', 'Right']) { const b = DIV.root.getObjectByName(sd + 'Hand'), f = DIV.root.getObjectByName(sd + 'HandFinger1') || DIV.root.getObjectByName(sd + 'FingerBase'); if (!b || !f) continue; DIV.root.updateMatrixWorld(true);
  const ld = b.worldToLocal(f.getWorldPosition(V())); const L = ld.length(); const s = 1 / DIV.root.getWorldScale(V()).x; const gm = new THREE.Mesh(new THREE.CapsuleGeometry(0.042, 0.1, 6, 12), std(0x111214, { roughness: 0.5 })); gm.scale.set(s, s, s * 0.55);
  gm.quaternion.setFromUnitVectors(V(0, 1, 0), ld.clone().normalize()); gm.position.copy(ld).multiplyScalar(0.9); gm.userData.noClip = true; }
function helmOn(P, lamp = 1) { P.root.updateMatrixWorld(true); const q = P.head.head.getWorldQuaternion(new THREE.Quaternion()).multiply(P.__hrInv); HELM.visible = true; { const hp = P.headPos(), fz = P.mouthPos().sub(hp).normalize(), up0 = hp.clone().sub(bn(P, 'Neck1') ? bn(P, 'Neck1').getWorldPosition(V()) : bn(P, 'Neck').getWorldPosition(V())).normalize(); const fx = new THREE.Vector3().crossVectors(up0, fz).normalize(), fy = new THREE.Vector3().crossVectors(fz, fx); HELM.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(fx, fy, fz)); HELM.position.copy(hp).addScaledVector(fy, -0.055).addScaledVector(fz, -0.02); }
  LAMPS.intensity = 9 * lamp; BEAM.visible = lamp > 0; const tk = HELM.userData.tank; tk.visible = true; const sp = bn(P, 'Spine2') || bn(P, 'Spine1'); const sq = sp.getWorldQuaternion(new THREE.Quaternion()).multiply(P.__hrInv);
  tk.position.copy(sp.getWorldPosition(V())).add(V(0, 0.0, -0.17).applyQuaternion(sq)); tk.quaternion.copy(sq); tk.userData.noClip = true; }
// diver swimming prone towards dir (world yaw ry), body centre at c; arms forward (reach k)
function diver(t, c, ry, o = {}) { place(DIV, t, V(0, 0, 0), 0, '56_07', 0.9, 0.0001, { head: [o.lift ?? 1.4, 0, 0], neck: [o.lift ?? 1.4, 0, 0] }); DIV.setFace({ wide: o.wide || 0, brow: o.brow || 0, jaw: o.jaw || 0, look: o.look || [0, 0.4], blink: blinkAt(t + 0.4, 2.9) });
  const r = DIV.root; r.position.set(0, 0, 0); r.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); r.rotateX(o.pitch ?? 1.35); r.updateMatrixWorld(true);
  const hip = bn(DIV, 'Hips').getWorldPosition(V()); r.position.copy(c).sub(hip).add(V(0, 0.02 * Math.sin(t * 2), 0)); r.updateMatrixWorld(true);
  const fw = V(Math.sin(ry), 0, Math.cos(ry)); const ru = fw.clone().multiplyScalar(1).add(V(0, o.armUp ?? 0.15, 0));
  if (o.target) { const sh = bn(DIV, 'RightArm').getWorldPosition(V()); const d = o.target.clone().sub(sh); arm(DIV, 'r', d, d, 1); } else arm(DIV, 'r', ru.clone().add(V(-fw.z * 0.15, 0, fw.x * 0.15)), ru, o.reachR ?? 0.9); arm(DIV, 'l', fw.clone().add(V(0, -0.4, 0)).add(V(fw.z * 0.3, 0, -fw.x * 0.3)), fw.clone().add(V(0, -0.2, 0)), o.reachL ?? 0.7);
  const kick = Math.sin(t * 5) * 0.25; for (const [n, s] of [['LeftUpLeg', 1], ['RightUpLeg', -1]]) { const b = bn(DIV, n); if (b) b.rotateX(kick * s); } r.updateMatrixWorld(true); helmOn(DIV, o.lamp ?? 1); }
// ---- cabin world: an upturned cabin, water up to his chest, an air pocket at the top (old floor) ----
const CO = V(900, 0, 0); const cb = new THREE.Group(); cb.position.copy(CO); scene.add(cb); const cW = (x, y, z) => W2(V(x, y, z), CO);
const WL = 1.3;
{ const wm = pbr('painted_metal_shutter', 3, { color: 0xb8c4c4, roughness: 0.55, side: THREE.BackSide }); const inv = new THREE.MeshBasicMaterial({ visible: false }); const box = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.3, 2.6), [wm, inv, wm, wm, wm, wm]);
  for (const [w, h, y, z] of [[0.9, 2.3, 1.15, 0.85], [0.9, 2.3, 1.15, -1.05], [0.8, 0.7, 1.95, -0.2]]) { const pw = new THREE.Mesh(new THREE.PlaneGeometry(w, h), pbr('painted_metal_shutter', 1, { color: 0xb8c4c4, roughness: 0.55 })); pw.rotation.y = Math.PI / 2; pw.position.set(-1.3, y, z); pw.userData.noClip = true; cb.add(pw); } box.position.y = 1.15; box.receiveShadow = true; box.userData.noClip = true; cb.add(box);
  const rust = pbr('rusty_metal_02', 2, { color: 0x9a8a7a }); const dark = std(0x050a0c, { roughness: 1 });
  
  for (const [w, h, x, y, z] of [[0.08, 1.7, 0, 0.85, 0.24], [0.08, 1.7, 0, 0.85, -0.64], [0.08, 0.96, 0, 1.64, -0.2]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.06, h, w), rust); if (h < 1) f.rotation.x = Math.PI / 2; f.position.set(-1.28, y, z); f.scale.set(1, 1, 1); cb.add(f); }
  // bunk bed fixed to the old floor = now hanging upside down from the top
  const bunk = new THREE.Group(); bunk.position.set(0.6, 2.3, -1.0); cb.add(bunk); const fr = std(0x6d7a80, { metalness: 0.5, roughness: 0.5 });
  for (const [x, z] of [[-0.9, -0.2], [0.9, -0.2], [-0.9, 0.2], [0.9, 0.2]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.6, 8), fr); l.position.set(x, -0.3, z); bunk.add(l); }
  const mat = new THREE.Mesh(new RoundedBoxGeometry(1.9, 0.12, 0.6, 2, 0.04), std(0x3f5c7a, { roughness: 0.9 })); mat.position.y = -0.5; bunk.add(mat);
  const tab = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.04, 0.5), std(0x8a6a4a)); tab.position.set(-0.5, 2.0, 0.9); cb.add(tab); for (const x of [-0.8, -0.2]) for (const z of [0.7, 1.1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), fr); l.position.set(x, 2.15, z); cb.add(l); }
  const port = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.03, 10, 24), rust); port.position.set(0.3, 0.5, 1.29); cb.add(port); const pg = new THREE.Mesh(new THREE.CircleGeometry(0.15, 24), new THREE.MeshBasicMaterial({ color: 0x0d3a48 })); pg.position.set(0.3, 0.5, 1.295); pg.rotation.y = Math.PI; cb.add(pg);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.6, 10), rust); pipe.rotation.x = Math.PI / 2; pipe.position.set(1.2, 2.15, 0); cb.add(pipe);
  // corridor behind the door: flooded, dark
  const cor = new THREE.Mesh(new THREE.BoxGeometry(5, 2.0, 1.1), pbr('rusty_metal_02', 3, { color: 0x5a5048, side: THREE.BackSide })); cor.position.set(-3.8, 1.0, -0.2); cor.userData.noClip = true; cb.add(cor); }
const WG = new THREE.PlaneGeometry(2.6, 2.6, 40, 40); WG.rotateX(-Math.PI / 2); const W0 = WG.attributes.position.array.slice();
const watM = new THREE.MeshPhysicalMaterial({ color: 0x14505c, roughness: 0.1, metalness: 0.1, transparent: true, opacity: 0.78, side: THREE.FrontSide, depthWrite: false });
const WAT = new THREE.Mesh(WG, watM); WAT.position.y = WL; WAT.userData.noClip = true; WAT.renderOrder = 5; cb.add(WAT);
const undM = new THREE.MeshBasicMaterial({ color: 0x8fd0cc, transparent: true, opacity: 0.75, side: THREE.BackSide, depthWrite: false }); const UND = new THREE.Mesh(WG, undM); UND.position.y = WL; UND.userData.noClip = true; UND.renderOrder = 4; cb.add(UND);
const WLIGHT = new THREE.PointLight(0x5fc8d0, 0, 5, 1.5); cb.add(WLIGHT); const CHEMI = new THREE.HemisphereLight(0xb8d8dc, 0x1a3038, 0.0); cb.add(CHEMI); const CKEY = new THREE.SpotLight(0xffe8cc, 0, 6, 0.6, 0.6, 1.2); cb.add(CKEY, CKEY.target); const CLIGHT = new THREE.PointLight(0xbfd8e0, 0, 6, 1.5); CLIGHT.position.set(0.8, 2.1, 0.8); cb.add(CLIGHT);
let WLV = WL; function water(t, lv = WL, A = 1) { WLV = lv; WAT.position.y = UND.position.y = lv; const p = WG.attributes.position; for (let i = 0; i < p.count; i++) { const x = W0[i * 3], z = W0[i * 3 + 2]; p.setY(i, A * (0.012 * Math.sin(x * 7 + t * 2.1) + 0.009 * Math.sin(z * 9 - t * 2.7 + 1) + 0.005 * Math.sin((x + z) * 15 + t * 4))); } p.needsUpdate = true; WG.computeVertexNormals(); }
// floating particles (silt) for motion underwater
const SILT = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ color: 0xcfe8e0, size: 0.012, transparent: true, opacity: 0.6, depthWrite: false }));
{ const a = new Float32Array(900 * 3); for (let i = 0; i < 900; i++) { a[i * 3] = (rnd(i) - 0.5) * 7 - 1.5; a[i * 3 + 1] = rnd(i * 3 + 1) * 2.2; a[i * 3 + 2] = (rnd(i * 7 + 2) - 0.5) * 2.4; } SILT.geometry.setAttribute('position', new THREE.BufferAttribute(a, 3)); SILT.userData.noClip = true; cb.add(SILT); }
// rising bubbles from the helmet
const BUB = []; { const bm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.55, depthWrite: false }); for (let i = 0; i < 26; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.008 + rnd(i) * 0.012, 10, 8), bm); b.userData.noClip = true; b.visible = false; scene.add(b); BUB.push(b); } }
function bubbles(t, from, top) { BUB.forEach((b, i) => { const u = (t * 0.8 + rnd(i * 5)) % 1; const p = from.clone().add(V(Math.sin(i * 7 + t * 3) * 0.04, u * 1.2, Math.cos(i * 3 + t * 2) * 0.04)); b.visible = p.y < top; b.position.copy(p); }); }
// Harrison standing in the water, facing ry; o.bottle = holds the Coke bottle up by his chest; o.reach = arm down into the water
const HSP = cW(-0.1, 0, 0.45);
function harrison(t, o = {}) { const sh = o.shiver ? 0.012 * Math.sin(t * 38) * o.shiver : 0; place(HEN, t, (o.at || HSP).clone().add(V(sh, 0, 0)), o.ry ?? -Math.PI / 2 - 0.35, '56_07', 0.9, 0.3, { head: o.head, neck: o.neck, chest: o.chest });
  HEN.setFace({ smile: o.smile || 0, worry: o.worry || 0, brow: o.brow || 0, wide: o.wide || 0, jaw: o.jaw || 0, look: o.look || [0, 0], blink: o.blink ?? blinkAt(t + 0.7, 2.7) });
  const f = HEN.mouthPos().sub(HEN.headPos()).setY(0).normalize(), sd = V(-f.z, 0, f.x);
  if (o.bottle) { arm(HEN, 'r', f.clone().multiplyScalar(0.9).add(V(0, -0.6, 0)).addScaledVector(sd, -0.15), f.clone().multiplyScalar(0.25).add(V(0, 1.2, 0)).addScaledVector(sd, 0.5), 1); }
  if (o.target) { const sh = bn(HEN, 'LeftArm').getWorldPosition(V()); const d = o.target.clone().sub(sh); arm(HEN, 'l', d.clone().add(V(0, 0.15, 0)), d, 1); }
  else if (o.reach != null) { const k = o.reach; arm(HEN, 'l', f.clone().multiplyScalar(0.3 + 0.7 * k).add(V(0, -1 + 0.3 * k, 0)), f.clone().multiplyScalar(0.4 + 0.6 * k).add(V(0, -1, 0)), 1); } }
// Coke bottle: lathe glass + dark cola + red label
const COKE = new THREE.Group(); scene.add(COKE); { const pts = []; const prof = [[0, 0], [0.032, 0], [0.034, 0.02], [0.028, 0.06], [0.034, 0.1], [0.034, 0.13], [0.024, 0.17], [0.013, 0.2], [0.013, 0.23], [0, 0.23]]; for (const [r, y] of prof) pts.push(new THREE.Vector2(r, y));
  const g = new THREE.Mesh(new THREE.LatheGeometry(pts, 24), new THREE.MeshPhysicalMaterial({ color: 0x9fd0c0, roughness: 0.08, transmission: 0.0, transparent: true, opacity: 0.55, depthWrite: false })); COKE.add(g);
  const liq = new THREE.Mesh(new THREE.LatheGeometry(pts.slice(0, 7).map(v => new THREE.Vector2(v.x * 0.9, v.y)), 20), std(0x2a0e06, { roughness: 0.2 })); COKE.add(liq);
  const [c, x] = canvas(256, 64); x.fillStyle = '#d9161e'; x.fillRect(0, 0, 256, 64); x.fillStyle = '#fff'; x.font = 'italic 900 36px Georgia, serif'; x.fillText('Cola', 20, 46); x.fillText('Cola', 140, 46);
  const lb = new THREE.Mesh(new THREE.CylinderGeometry(0.0355, 0.0355, 0.04, 24, 1, true), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(c), roughness: 0.5 })); lb.position.y = 0.115; COKE.add(lb);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.012, 14), std(0xb8a24a, { metalness: 0.8 })); cap.position.y = 0.235; COKE.add(cap); COKE.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); }
function cokeAt(P, side = 'r') { COKE.visible = true; const h = handW(P, side); const fa = bn(P, side === 'l' ? 'LeftForeArm' : 'RightForeArm').getWorldPosition(V()); const d = h.clone().sub(fa).normalize(); COKE.position.copy(h).addScaledVector(d, 0.04).add(V(0, -0.07, 0)); COKE.rotation.set(0.15, 0, 0.1); }
// ---- the tug (Jascon-4 style anchor-handling tug ~ 9 m miniature): red hull below, black topside, white wheelhouse ----
function tug() { const g = new THREE.Group(); const L = 9, Bm = 3.2, H = 1.8; const hg = new THREE.BoxGeometry(L, H, Bm, 30, 4, 6); const p = hg.attributes.position; const cols = [];
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const u = x / (L / 2); let w = 1; if (u > 0.5) w = Math.sqrt(Math.max(0.0, 1 - Math.pow((u - 0.5) / 0.5, 2))); const yy = (y + H / 2) / H; w *= 0.65 + 0.35 * Math.min(1, yy * 1.6); p.setZ(i, z * w); p.setY(i, y + (u > 0.3 ? 0.35 * (u - 0.3) * yy : 0));
    const c = y < -0.15 ? [0.55, 0.12, 0.1] : [0.08, 0.09, 0.1]; cols.push(...c); }
  hg.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); hg.computeVertexNormals(); const hull = new THREE.Mesh(hg, std(0xffffff, { vertexColors: true, roughness: 0.55 })); hull.position.y = 0.2; hull.castShadow = true; g.add(hull); g.userData.hull = hull;
  const wh = new THREE.Mesh(new RoundedBoxGeometry(2.6, 1.3, 2.4, 2, 0.08), std(0xf2f2ee, { roughness: 0.5 })); wh.position.set(1.0, 1.75, 0); g.add(wh); const wh2 = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.9, 2.0, 2, 0.06), std(0xf2f2ee)); wh2.position.set(1.3, 2.85, 0); g.add(wh2);
  const win = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.35, 1.7), std(0x14202a, { roughness: 0.1, metalness: 0.6 })); win.position.set(2.22, 2.95, 0); g.add(win);
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.3, 1.2, 14), std(0xd23a2a)); fun.position.set(-0.4, 2.7, 0); g.add(fun);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.08, 2.8), std(0x5a5f63, { roughness: 0.8 })); deck.position.set(-2.6, 1.12, 0); g.add(deck);
  const ro = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 1.2, 18), std(0x2d3a2f, { metalness: 0.4 })); ro.rotation.x = Math.PI / 2; ro.position.set(-2.0, 1.55, 0); g.add(ro);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), std(0xeeeeee)); mast.position.set(1.4, 4.0, 0); g.add(mast);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }
const TUG = tug(); sw.add(TUG);
// seabed world for the cutaway: upturned tug lying on sand, see-through hull, the air pocket glowing inside
const UO = V(1000, 0, 0); const uw = new THREE.Group(); uw.position.copy(UO); scene.add(uw);
{ const sand = new THREE.Mesh(new THREE.PlaneGeometry(80, 80, 60, 60), std(0x7c7356, { roughness: 1 })); sand.rotation.x = -Math.PI / 2; const p = sand.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.15 * Math.sin(p.getX(i) * 0.7) * Math.cos(p.getY(i) * 0.5)); sand.geometry.computeVertexNormals(); sand.receiveShadow = true; sand.userData.noClip = true; uw.add(sand); }
const TUGX = tug(); uw.add(TUGX); TUGX.rotation.x = Math.PI; TUGX.position.set(0, 3.6, 0);
TUGX.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.62; o.material.depthWrite = false; } });
const POCK = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.45, 1.2), new THREE.MeshBasicMaterial({ color: 0xcff6ff, transparent: true, opacity: 0.85, toneMapped: false })); POCK.position.set(-1.4, 3.95, 0.3); POCK.userData.noClip = true; uw.add(POCK);
const POCKG = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), new THREE.MeshBasicMaterial({ color: 0x9ff0ff, transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); POCKG.scale.set(1.2, 0.6, 1.0); POCKG.position.copy(POCK.position); POCKG.userData.noClip = true; uw.add(POCKG);
const WATB = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.75, 1.2), new THREE.MeshBasicMaterial({ color: 0x1f6f88, transparent: true, opacity: 0.5, depthWrite: false })); WATB.position.set(-1.4, 3.35, 0.3); WATB.userData.noClip = true; uw.add(WATB);
const MINI = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 0.3, 4, 8), std(0x6b4a3a)); MINI.position.set(-1.3, 3.5, 0.3); uw.add(MINI); const MINIH = new THREE.Mesh(new THREE.SphereGeometry(0.075, 12, 10), std(0x5a3a2a)); MINIH.position.set(-1.3, 3.83, 0.3); uw.add(MINIH);
const SURF = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshBasicMaterial({ color: 0x5fb8c8, side: THREE.BackSide, transparent: true, opacity: 0.6 })); SURF.rotation.x = -Math.PI / 2; SURF.position.y = 30; uw.add(SURF);
const UWL = new THREE.DirectionalLight(0x9fe0ff, 1.4); UWL.position.set(5, 30, 8); uw.add(UWL, UWL.target); const UWH = new THREE.HemisphereLight(0x6fc0d0, 0x203020, 1.2); uw.add(UWH);
const GLOW = new THREE.Mesh(new THREE.CircleGeometry(0.6, 32), new THREE.MeshBasicMaterial({ map: (() => { const [c, x] = canvas(128, 128); const g = x.createRadialGradient(64, 64, 2, 64, 64, 62); g.addColorStop(0, 'rgba(255,250,220,1)'); g.addColorStop(0.4, 'rgba(180,240,230,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); GLOW.rotation.x = -Math.PI / 2; GLOW.userData.noClip = true; GLOW.renderOrder = 7; scene.add(GLOW);
// time counter chip
const hours = (k) => `HOUR ${Math.max(1, Math.round(k * 60))}`;
function B(t, w) { base(t, w); sw.visible = w === 'sea'; cb.visible = w === 'cab'; uw.visible = w === 'uw'; DIV.root.visible = false; HELM.visible = false; HELM.userData.tank.visible = false; LAMPS.intensity = 0; COKE.visible = false; GLOW.visible = false; BUB.forEach(b => b.visible = false);
  WLIGHT.intensity = 0; CLIGHT.intensity = 0; CHEMI.intensity = 1.1; CKEY.intensity = 0; LAMP.intensity = 0; SEAA = 1; scene.fog = null; scene.background = BGC; UND.visible = WAT.visible = true; }
const BGC = scene.background; const UWC = new THREE.Color(0x0a3440);
function under(on, d = 0.5) { if (on) { scene.fog = new THREE.FogExp2(0x0e4450, d); scene.background = UWC; } else { scene.fog = new THREE.FogExp2(0x0a1c22, 0.12); } }
function skyFollow() { for (const s of Object.values(SKY)) if (s.visible) { s.position.copy(sw.worldToLocal(CAM.position.clone())); s.position.y -= 4; } }
const sW = (x, y, z) => W2(V(x, y, z), SO);
const FN = [
  // 0 HOOK: underwater in the flooded cabin; the diver's glove in his lamp beam; a bare hand plunges down from the air above and grabs it
  (t, T) => { B(t, 'cab'); water(t); under(true, 0.4); const k = smooth(t / T.dur); const g = smooth(range(t, T.dur * 0.55, 0.45)); const M = cW(-0.5, 0.9, 0.3);
    const dh = cW(lerp(-1.72, -1.55, k), 0.66, 0.1); diver(t, dh, Math.PI / 2 - 0.15, { target: M.clone().add(V(0.05, -0.02, -0.02)), lamp: 1 }); CKEY.position.set(-0.2, 0.8, -0.6); CKEY.target.position.copy(M).sub(CO); CKEY.intensity = 3;
    const dhand = handW(DIV, 'r'); harrison(t, { at: HSP.clone().add(V(-0.2, 0, -0.15)), target: L3(dhand.clone().add(V(0.15, 0.55, 0.1)), dhand.clone().add(V(0.0, 0.1, 0.03)), g), worry: 0.6 }); bubbles(t, HELM.position.clone(), CO.y + WLV);
    shotCam(cW(lerp(-0.15, -0.25, k), 0.72, lerp(-0.75, -0.65, k)).add(hand(t, 1.5)), cW(-0.75, 0.78, 0.3), 50, 0);
    return { exposure: 1.35, bloom: 0.7, gfx: Q(t) }; },
  // 1 2013, the tug in grey rough sea rolls over and goes under
  (t, T) => { B(t, 'sea'); look(t, 'd'); SEAA = 1.8; waves(t); const r = smooth(range(t, 0.4, T.dur * 0.7)); const s = smooth(range(t, T.dur * 0.78, T.dur * 0.3));
    TUG.visible = true; TUG.position.set(0, waveY(0, -22, t, SEAA) - 0.2 - 3.2 * s, -22); TUG.rotation.set(Math.PI * 0.98 * r, 1.05, 0.1 * Math.sin(t * 1.4));
    shotCam(sW(lerp(-3, -3.5, r), 3.0, lerp(-4, -3, r)).add(hand(t, 3)), sW(0, 0.8, -22), 40, 0.01);
    return { exposure: 0.95, gfx: gfxBox(chip('MAY 2013 · NIGERIA', '#ffd23f', '#111', 46 * pop(t, 0.3)), 8) }; },
  // 2 inside: the cabin is upside down, water pours in and rises up his body; he presses up into the last air
  (t, T) => { B(t, 'cab'); const lv = lerp(0.6, WL, smooth(range(t, 0, T.dur * 0.85))); water(t, lv, 2.2); under(false); CLIGHT.intensity = 2.2; WLIGHT.position.set(-0.5, lv - 0.3, 0); WLIGHT.intensity = 3;
    harrison(t, { worry: 0.9, wide: 0.5, brow: 0.6, jaw: 0.25, look: [0.3, 0.3], head: [0.25, 0.3, 0], shiver: 0.4 });
    CKEY.position.set(-0.9, 1.9, 0.3); CKEY.target.position.copy(HEN.headPos()).sub(CO); CKEY.intensity = 4; const hp = HEN.headPos(); shotCam(cW(-1.05, 1.5, 1.0).add(hand(t, 2.5)), hp.clone().add(V(0, -0.24, 0)), 48, 0);
    return { exposure: 1.25, gfx: gfxBox(chip('HARRISON OKENE, COOK', '#fff', '#111', 36 * pop(t, 0.3)), 8) }; },
  // 3 cutaway: the upturned tug on the sea floor (dim behind), with a drawn cross-section: water fills the upside-down cabin, the air is trapped at the top around his head
  (t, T) => { B(t, 'uw'); under(true, 0.03); const k = smooth(t / T.dur); POCK.visible = POCKG.visible = WATB.visible = MINI.visible = MINIH.visible = false;
    shotCam(W2(V(lerp(-3, -2.5, k), lerp(2.6, 2.8, k), lerp(15, 13, k)), UO).add(hand(t, 3)), W2(V(-0.6, 2.6, 0.3), UO), 36, 0);
    const lv = 0.25 + 0.4 * smooth(range(t, 0.2, T.dur * 0.6)), wob = 4 * Math.sin(t * 5), roomY = 210, roomH = 300, wy = roomY + roomH * (1 - lv);
    const svg = `<svg viewBox="0 0 600 640" width="540" height="576" style="filter:drop-shadow(0 10px 24px rgba(0,0,0,.5))">
      <path d="M40 120 L560 120 L520 40 Q300 0 80 40 Z" fill="#b8352a" stroke="#fff" stroke-width="5"/>
      <rect x="40" y="120" width="520" height="440" fill="#262b30" stroke="#fff" stroke-width="5"/>
      <rect x="150" y="${roomY}" width="300" height="${roomH}" fill="#e9fbff"/>
      <path d="M150 ${wy} Q225 ${wy - wob} 300 ${wy} T450 ${wy} L450 ${roomY + roomH} L150 ${roomY + roomH} Z" fill="#1f86b0"/>
      <circle cx="300" cy="${wy - 38}" r="26" fill="#6b4a3a"/><rect x="280" y="${wy - 12}" width="40" height="${roomY + roomH - wy + 12}" rx="14" fill="#1c2740" opacity=".75"/>
      <rect x="150" y="${roomY}" width="300" height="${roomH}" fill="none" stroke="#fff" stroke-width="5"/>
      <text x="210" y="${roomY + 44}" text-anchor="middle" font-family="Montserrat,Cap,sans-serif" font-weight="900" font-size="38" fill="#111">AIR</text>
      <text x="300" y="${roomY + roomH - 24}" text-anchor="middle" font-family="Montserrat,Cap,sans-serif" font-weight="900" font-size="38" fill="#fff">WATER</text>
      <text x="300" y="90" text-anchor="middle" font-family="Montserrat,Cap,sans-serif" font-weight="900" font-size="30" fill="#fff">KEEL (BOTTOM OF BOAT)</text>
      <text x="300" y="610" text-anchor="middle" font-family="Montserrat,Cap,sans-serif" font-weight="900" font-size="30" fill="#fff">SEA FLOOR</text></svg>`;
    return { exposure: 1.2, bloom: 0.4, gfx: gfxBox(chip('UPSIDE DOWN', '#d62839', '#fff', 48 * pop(t, 0.4)), 8) + `<div style="position:absolute;left:0;right:0;top:14%;text-align:center;transform:scale(${0.9 + 0.1 * smooth(range(t, 0, 0.4))});opacity:${smooth(range(t, 0, 0.3))}">${svg}</div>` }; },
  // 4 almost three days: cold, black water to his chest, shivering, the Coke bottle in his hand; the hours count up
  (t, T) => { B(t, 'cab'); water(t, WL, 0.8); under(false); const k = smooth(t / T.dur); CLIGHT.intensity = lerp(1.6, 0.8, k); WLIGHT.position.set(0.2, WL - 0.25, 0.9); WLIGHT.intensity = 2.2;
    harrison(t, { bottle: true, worry: 0.8, brow: 0.3, look: [-0.2, 0.25], head: [0.15, 0.2, 0], shiver: 1 }); cokeAt(HEN, 'r');
    const hp = HEN.headPos(); const f = HEN.mouthPos().sub(hp).setY(0).normalize(); CKEY.position.copy(hp).sub(CO).addScaledVector(f, 1.2).add(V(0.4, 0.5, 0.3)); CKEY.target.position.copy(hp).sub(CO); CKEY.intensity = 2.5; const hr = handW(HEN, 'r'); shotCam(hp.clone().addScaledVector(f, lerp(0.95, 0.8, k)).add(V(0.0, -0.1, -0.12)).add(hand(t, 2)), hp.clone().lerp(hr, 0.62).add(V(0, -0.02, 0)), 46, 0);
    return { exposure: 1.3, gfx: gfxBox(chip(hours(k), '#111', '#fff', 48), 6) + gfxBox(chip('1 BOTTLE OF COKE', '#d62839', '#fff', 32 * pop(t, 0.6)), 12) }; },
  // 5 a light glows under the water from the doorway; he looks down at it, then plunges his arm in (above-water view, his face)
  (t, T) => { B(t, 'cab'); water(t, WL, 1); under(false); CLIGHT.intensity = 0.8; const g = smooth(range(t, 0.1, 1.4)); const r = smooth(range(t, T.dur * 0.6, 0.6));
    const dh = cW(lerp(-2.4, -1.55, g), 0.66, 0.1); diver(t, dh, Math.PI / 2 - 0.15, { lamp: g }); GLOW.visible = true; GLOW.position.copy(HELM.position).setY(CO.y + WLV + 0.005).add(V(0.35, 0, 0)); GLOW.material.opacity = 0.45 * g; GLOW.scale.setScalar(0.5 + 0.5 * g);
    WLIGHT.position.copy(HELM.position).sub(CO).add(V(0.3, 0, 0)).setY(WL - 0.25); WLIGHT.intensity = 2 * g;
    harrison(t, { at: HSP.clone().add(V(-0.2, 0, -0.15)), reach: r, wide: 0.6 * g, brow: 0.5 * g, look: [0.1, -0.3], head: [-0.5 * g, 0, 0] });
    const hp = HEN.headPos(); const f = HEN.mouthPos().sub(hp).setY(0).normalize(); CKEY.position.copy(hp).sub(CO).addScaledVector(f, 1).add(V(0, 0.4, 0)); CKEY.target.position.copy(hp).sub(CO); CKEY.intensity = 2;
    shotCam(hp.clone().addScaledVector(f, 0.95).add(V(0.0, -0.05, -0.35)).add(hand(t, 2)), hp.clone().add(V(-0.1, -0.3, -0.1)), 46, 0);
    return { exposure: 1.3, bloom: 0.8, gfx: gfxBox(chip('A LIGHT!', '#ffd23f', '#111', 52 * pop(t, 0.4)), 8) }; },
  // 6 the diver's face in his helmet: he thought it was a body; then the hand squeezes and he jolts
  (t, T) => { B(t, 'cab'); water(t); under(true, 0.35); const j = smooth(range(t, T.dur * 0.45, 0.25));
    const dh = cW(-1.55, 0.66, 0.1); diver(t, dh, Math.PI / 2 - 0.15, { wide: j, brow: j, jaw: 0.35 * j, look: [0, 0.3], lift: 1.6 }); const dhand = handW(DIV, 'r');
    harrison(t, { at: HSP.clone().add(V(-0.2, 0, -0.15)), target: dhand.clone().add(V(0.0, 0.1, 0.03)) }); bubbles(t, HELM.position.clone(), CO.y + WLV);
    const hp = DIV.headPos(); CKEY.position.copy(hp).sub(CO).add(V(0.6, 0.3, -0.3)); CKEY.target.position.copy(hp).sub(CO); CKEY.intensity = 3;
    shotCam(hp.clone().add(V(0.85 - 0.1 * j, 0.1, -0.6)).add(hand(t, 2 + 4 * j)), hp.clone().add(V(0, -0.02, 0)), 40, 0);
    return { exposure: 1.35, bloom: 0.6, gfx: gfxBox(t < T.dur * 0.45 ? chip('"A BODY..."', '#fff', '#111', 50 * pop(t, 0.2)) : chip("HE'S ALIVE!", '#2f9a4a', '#fff', 62 * pop(t, T.dur * 0.45)), 8) }; },
  // 7 callback: the diver has come up into the air pocket beside him (helmet above the water, lamp on his face); Harrison, crying and smiling; held as the music fades
  (t, T) => { B(t, 'cab'); water(t, WL, 0.6); under(false); CLIGHT.intensity = 1.0; const k = smooth(t / T.dur);
    harrison(t, { at: HSP.clone().add(V(-0.2, 0, -0.15)), smile: 0.75, worry: 0.6, brow: 0.4, look: [-0.25, 0.15], head: [0.15, -0.25, 0] });
    place(DIV, t, cW(-0.72, -0.15, -0.15), Math.PI / 2 - 0.3, '56_07', 0.9, 0.3, { head: [0.1, 0.3, 0] }); DIV.setFace({ smile: 0.5, look: [0.3, 0], blink: blinkAt(t + 0.4, 2.9) }); helmOn(DIV, 0.6);
    const hp = HEN.headPos(); const f = HEN.mouthPos().sub(hp).setY(0).normalize(), sd = V(-f.z, 0, f.x); CKEY.position.copy(hp).sub(CO).addScaledVector(f, 0.9).addScaledVector(sd, 0.5).add(V(0, 0.25, 0)); CKEY.target.position.copy(hp).sub(CO); CKEY.intensity = 1.6;
    shotCam(hp.clone().addScaledVector(f, lerp(0.78, 0.68, k)).addScaledVector(sd, -0.22).add(V(0, -0.08, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, -0.12, 0)).addScaledVector(sd, -0.06), 44, 0);
    return { exposure: 1.3, bloom: 0.5, gfx: gfxBox(chip('1 OF 12 CAME HOME', '#ffd23f', '#111', 50 * pop(t, 0.4)), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; skyFollow(); return r; } }; } }));
window.__dbg = { HEN, BRE, AX, DIV, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
