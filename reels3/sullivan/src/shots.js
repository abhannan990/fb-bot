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
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">STRUCK 7 TIMES<br>BY LIGHTNING?</div>`;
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
{ const covers = [['#e8505b', '#2b2b6e'], ['#f6c445', '#c8323a'], ['#3a8fd8', '#ffffff'], ['#8a4a7a', '#ffd23f']];
  covers.slice(0, 2).forEach(([bg, fg], i) => { const [c, x] = canvas(300, 400); x.fillStyle = bg; x.fillRect(0, 0, 300, 400); x.fillStyle = fg; x.font = `900 64px ${FONT}`; x.textAlign = 'center'; x.fillText('MODE', 150, 74);
    x.fillStyle = 'rgba(255,255,255,0.85)'; x.beginPath(); x.ellipse(150, 205, 52, 64, 0, 0, 6.3); x.fill(); x.fillRect(80, 265, 140, 135); x.fillStyle = fg; x.font = `700 26px ${FONT}`; x.fillText('PARIS 1995', 150, 380);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.32, 0.43), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 })); m.position.set(-0.4 + i * 0.42, 1.55, -1.38); lab.add(m); }); }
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


// ======================= SULLIVAN reel: Roy Sullivan, the park ranger hit by lightning seven times (named real person) =======================
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
// Roy = real_dad in a khaki ranger uniform + a campaign (ranger) hat
HEN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material.color.set(0x56603a); o.material.needsUpdate = true; } if (o.isMesh && /shoe/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.color.set(0x3a2818); o.material.roughness = 0.6; o.material.needsUpdate = true; } });
const HAT = new THREE.Group(); HAT.userData.noClip = true; scene.add(HAT);
const feltM = new THREE.MeshStandardMaterial({ color: 0x7a6440, roughness: 0.85 });
{ const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.012, 48), feltM); brim.position.y = 0; HAT.add(brim);
  const prof = [[0.1, 0], [0.098, 0.035], [0.09, 0.07], [0.072, 0.1], [0.045, 0.12], [0.015, 0.132], [0.0, 0.134]].map(([r, y]) => new THREE.Vector2(r, y));
  const cg = new THREE.LatheGeometry(prof, 48); const p = cg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), y = p.getY(i); const a = Math.atan2(z, x); if (y > 0.04) { const pinch = 1 - 0.32 * Math.pow(Math.abs(Math.cos(2 * a + Math.PI / 4)), 8) * Math.min(1, (y - 0.04) / 0.06); p.setX(i, x * pinch); p.setZ(i, z * pinch); } } cg.computeVertexNormals();
  const crown = new THREE.Mesh(cg, feltM); crown.position.y = 0.0; HAT.add(crown);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.101, 0.101, 0.022, 32, 1, true), std(0x3a2a1a)); band.position.y = 0.017; HAT.add(band);
  HAT.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
function hatOn(P, lift = 0) { P.root.updateMatrixWorld(true); const hb = P.head.head; const q = hb.getWorldQuaternion(new THREE.Quaternion()); const rest = P.__hr || (P.__hr = q.clone().invert()); HAT.visible = true;
  const up = V(0, 1, 0).applyQuaternion(q.clone().multiply(P.__hrInv)); HAT.position.copy(P.headPos()).addScaledVector(up, 0.058 + lift).add(V(0, 0, -0.01)); HAT.quaternion.copy(q).multiply(P.__hrInv); }
// rest orientation of Roy's head (upright, standing idle) -> the hat stays level on his head as he moves
{ place(HEN, 0, V(0, 0, 0), 0, '56_07', 0.9, 0.0001); HEN.root.updateMatrixWorld(true); HEN.__hrInv = HEN.head.head.getWorldQuaternion(new THREE.Quaternion()).invert(); }

// ---- STORM world: mountain forest at night in the rain (Shenandoah), trail, jeep, power pole, pond ----
const FO = V(300, 0, 0); const fo = new THREE.Group(); fo.position.copy(FO); scene.add(fo);
skyDome(fo, '#2a3850', '#4a5d7a', '#7a8ca6').scale.setScalar(1.8);
{ const [gc, gx] = canvas(512, 512); gx.fillStyle = '#2f4a2a'; gx.fillRect(0, 0, 512, 512); for (let i = 0; i < 5000; i++) { gx.fillStyle = `rgba(${30 + rnd(i) * 50},${60 + rnd(i * 2) * 60},${25 + rnd(i * 3) * 30},0.6)`; gx.fillRect(rnd(i * 5) * 512, rnd(i * 7) * 512, 2, 6); } const gt = tx(gc); gt.wrapS = gt.wrapT = THREE.RepeatWrapping; gt.repeat.set(24, 24);
  const g = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({ map: gt, roughness: 0.75 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; g.userData.noClip = true; fo.add(g);
  const trail = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 40), std(0x5a4a38, { roughness: 0.6 })); trail.rotation.x = -Math.PI / 2; trail.position.set(0, 0.005, -8); trail.userData.noClip = true; fo.add(trail);
  fo.add(new THREE.HemisphereLight(0xb0c0e0, 0x2a3424, 2.6)); const d = new THREE.DirectionalLight(0xd0dcff, 2.4); d.position.set(-4, 7, 5); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); fo.add(d);
  const pine = (x, z, s) => { const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.scale.setScalar(s); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 1.2, 8), std(0x3e2c20)); tr.position.y = 0.6; grp.add(tr);
    for (let k = 0; k < 4; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(1.3 - k * 0.27, 1.4, 12), std(0x1f3f2a, { roughness: 0.9 })); c.position.y = 1.3 + k * 0.75; grp.add(c); }
    grp.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); fo.add(grp); };
  for (const [x, z, s] of [[-2.4, -3, 1.2], [2.9, -5, 1.4], [-4.5, -7, 1.5], [5, -9, 1.3], [-1.2, -11, 1.6], [3.6, -2.2, 1.0], [-6, -2.5, 1.3], [7, -4, 1.4], [-8, -6, 1.5], [1.5, -14, 1.7]]) pine(x, z, s); }
// jeep on the trail (ranger truck, park green)
const JP = jeep({ cutter: false }); JP.position.set(5.5, 0, 3); JP.rotation.y = -0.4; JP.traverse(o => { if (o.isMesh) { o.userData.noClip = true; if (o.material && o.material.map && o.material.color && o.material.bumpMap) { o.material = o.material.clone(); o.material.color.set(0xa8c8a0); } } }); fo.add(JP);
const JSEAT = () => JP.localToWorld(JSEATS.driver.clone());
// power pole in his front yard + a picket fence
const POLE = new THREE.Group(); POLE.position.set(-6, 0, -1); fo.add(POLE);
{ const pm = std(0x5a4632, { roughness: 0.9 }); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 7, 12), pm); p.position.y = 3.5; POLE.add(p); const arm = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.1, 0.1), pm); arm.position.y = 6.5; POLE.add(arm);
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.6, 16), std(0x8a9096, { roughness: 0.4, metalness: 0.6 })); tr.position.set(0.3, 5.6, 0.2); POLE.add(tr); POLE.tr = tr;
  for (const x of [-0.7, 0, 0.7]) { const ins = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.14, 8), std(0x7aa0b0, { roughness: 0.2 })); ins.position.set(x, 6.62, 0); POLE.add(ins); }
  const fm = std(0xe8e4da, { roughness: 0.8 }); for (let i = 0; i < 14; i++) { const pk = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.9, 0.03), fm); pk.position.set(-2.4 + i * 0.3, 0.45, 1.2); POLE.add(pk); } const rail = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.07, 0.03), fm); rail.position.set(-0.45, 0.65, 1.18); POLE.add(rail);
  POLE.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
// mountain pond + a fishing rod propped on a forked stick
const POND = new THREE.Group(); POND.position.set(9, 0, 9); fo.add(POND);
{ const w = new THREE.Mesh(new THREE.CircleGeometry(2.4, 48), new THREE.MeshPhysicalMaterial({ color: 0x4a6e88, roughness: 0.12, metalness: 0.3, clearcoat: 1 })); w.rotation.x = -Math.PI / 2; w.position.y = 0.012; w.userData.noClip = true; POND.add(w);
  const rodM = std(0x2a1e14, { roughness: 0.5 }); const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.012, 2.2, 8), rodM); rod.position.set(0.55, 0.62, -0.9); rod.rotation.x = -1.0; rod.userData.noClip = true; POND.add(rod);
  const st = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.016, 0.5, 6), rodM); st.position.set(0.55, 0.25, -1.25); st.userData.noClip = true; POND.add(st);
  const line = new THREE.Mesh(new THREE.CylinderGeometry(0.0015, 0.0015, 1.2, 4), new THREE.MeshBasicMaterial({ color: 0xdddddd })); line.position.set(0.55, 0.62, 0.35); line.rotation.x = 0.35; line.userData.noClip = true; POND.add(line);
  for (let i = 0; i < 9; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.2 + rnd(i) * 0.2, 0), std(0x5e5e5a, { roughness: 0.9 })); const a = i / 9 * Math.PI * 2; r.position.set(Math.cos(a) * 2.5, 0.08, Math.sin(a) * 2.5); r.userData.noClip = true; POND.add(r); } }
// rain + lightning
const RAIN = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0025, 0.0025, 0.22, 4), new THREE.MeshBasicMaterial({ color: 0xcfe3ff, transparent: true, opacity: 0.4, depthWrite: false }), 900); RAIN.frustumCulled = false; RAIN.userData.noClip = true; scene.add(RAIN);
function rain(t, c) { const m4 = new THREE.Matrix4(); for (let i = 0; i < 900; i++) { const y = ((rnd(i * 3.1) * 7 - t * 9) % 7 + 7) % 7; m4.makeTranslation(c.x + (rnd(i * 1.7) - 0.5) * 7, c.y + y - 1.5, c.z + (rnd(i * 2.3) - 0.5) * 7); RAIN.setMatrixAt(i, m4); } RAIN.instanceMatrix.needsUpdate = true; RAIN.visible = true; }
const BOLTS = [3, 11, 19, 27, 35].map((sd, i) => { const g = bolt(V(1.2 + i * 0.3, 14, -1.5 - i * 0.4), V(0, 0, 0), { seed: sd, width: 0.03 }); g.traverse(o => { o.userData.noClip = true; }); g.visible = false; scene.add(g); return g; });
const ARC = bolt(V(0, 0, 0), V(1, 0, 0), { seed: 5, segs: 10, branches: 1, width: 0.012, jag: 0.4 }); ARC.traverse(o => { o.userData.noClip = true; }); ARC.visible = false; scene.add(ARC);
const FLASH = new THREE.PointLight(0xd8e6ff, 0, 40, 1); scene.add(FLASH);
// strike k at time `at` on world point p; returns brightness (for exposure)
function strike(k, t, at, p) { const g = BOLTS[k]; const u = t - at; if (u < 0 || u > 0.6) { g.visible = false; return 0; } g.visible = true; g.position.copy(p); const br = u < 0.08 ? 1 : Math.max(0, 1 - (u - 0.08) / 0.5) * (0.6 + 0.4 * Math.abs(Math.sin(u * 60)));
  g.set(Math.min(1, u / 0.07), br); FLASH.position.copy(p).add(V(0.5, 3, 1.5)); FLASH.intensity = Math.max(FLASH.intensity, 40 * br); return br; }
// smoke puffs + flames (sprites)
const SMK = []; { const [sc, sx] = canvas(128, 128); const g = sx.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(200,200,200,.6)'); g.addColorStop(1, 'rgba(200,200,200,0)'); sx.fillStyle = g; sx.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 10; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx(sc), transparent: true, depthWrite: false })); s.userData.noClip = true; s.visible = false; scene.add(s); SMK.push(s); } }
function smoke(t, p, k = 1, size = 0.12) { SMK.forEach((s, i) => { const u = ((t * 0.7) + i / SMK.length) % 1; s.visible = k > 0; s.position.copy(p).add(V(0.03 * Math.sin(i * 2.1) + 0.05 * u, 0.25 * u, 0.03 * Math.cos(i * 1.3))); s.scale.setScalar(size * (0.4 + 1.2 * u)); s.material.opacity = k * 0.7 * Math.sin(Math.PI * u); }); }
const FLM = []; { const [fc, fx] = canvas(64, 128); const g = fx.createRadialGradient(32, 90, 2, 32, 80, 50); g.addColorStop(0, 'rgba(255,240,180,1)'); g.addColorStop(0.4, 'rgba(255,150,40,.9)'); g.addColorStop(1, 'rgba(255,60,0,0)'); fx.fillStyle = g; fx.beginPath(); fx.moveTo(32, 2); fx.quadraticCurveTo(62, 80, 32, 126); fx.quadraticCurveTo(2, 80, 32, 2); fx.fill();
  for (let i = 0; i < 9; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx(fc), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); s.userData.noClip = true; s.visible = false; scene.add(s); FLM.push(s); } }
function flames(t, p, k = 1, r = 0.08) { FLM.forEach((s, i) => { const a = i / FLM.length * Math.PI * 2; const fl = 0.7 + 0.3 * Math.sin(t * 23 + i * 1.7); s.visible = k > 0; s.position.copy(p).add(V(Math.cos(a) * r * (0.6 + 0.4 * rnd(i)), 0.05 * fl + 0.03 * rnd(i * 2), Math.sin(a) * r * 0.8)); s.scale.set((0.07 + 0.04 * rnd(i * 3)) * fl * k, (0.13 + 0.08 * rnd(i * 5)) * (0.6 + 0.4 * Math.sin(t * 17 + i)) * k, 1); }); }
const ZAP = new THREE.InstancedMesh(new THREE.SphereGeometry(0.008, 6, 4), new THREE.MeshBasicMaterial({ color: new THREE.Color(2, 1.6, 0.8), toneMapped: false }), 60); ZAP.userData.noClip = true; ZAP.frustumCulled = false; scene.add(ZAP);
function sparksAt(t, at, p) { const u = t - at; ZAP.visible = u > 0 && u < 0.7; if (!ZAP.visible) return; const m4 = new THREE.Matrix4(); for (let i = 0; i < 60; i++) { const d = V(rnd(i) - 0.5, rnd(i * 2) * 0.8 + 0.2, rnd(i * 3) - 0.5).normalize().multiplyScalar(2 + rnd(i * 4) * 2); const q = p.clone().addScaledVector(d, u).add(V(0, -4.9 * u * u, 0)); m4.makeTranslation(q.x, Math.max(0.01, q.y), q.z); ZAP.setMatrixAt(i, m4); } ZAP.instanceMatrix.needsUpdate = true; }
const bone = (n) => HEN.B[n] || HEN.B['mixamorig' + n];
const bp = (n) => { HEN.root.updateMatrixWorld(true); const b = bone(n); return b ? b.getWorldPosition(V()) : HEN.headPos(); };
const ROY = W2(V(0, 0, 0), FO);
function roy(t, o = {}) { const jolt = o.jolt || 0; place(HEN, t, (o.at || ROY).clone().add(V(0.01 * jolt * Math.sin(t * 50), 0, 0)), o.ry ?? 0, o.clip || '56_07', o.from ?? 0.9, o.speed ?? 0.3, { chest: [-0.15 * jolt, 0, 0], head: o.head || [-0.1 * jolt, 0, 0], ...(o.extra || {}) });
  HEN.setFace({ wide: o.wide ?? jolt, brow: o.brow ?? (jolt ? 0.8 : 0.2), worry: o.worry ?? 0.2, jaw: o.jaw ?? 0.06 * jolt, smile: o.smile || 0, blink: o.blink ?? blinkAt(t + 0.7, 2.6), look: o.look || [0, 0] }); if (o.hat !== false) hatOn(HEN, o.hatLift || 0); }

// ---- MUSEUM: his burned ranger hat in a glass case ----
const MO = V(540, 0, 0); const mu = new THREE.Group(); mu.position.copy(MO); scene.add(mu);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), pbr('laminate_floor_02', 4, { roughness: 0.35 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; fl.userData.noClip = true; mu.add(fl);
  const room = new THREE.Mesh(new THREE.BoxGeometry(14, 6, 14), std(0x2e3a4c, { roughness: 0.9, side: THREE.BackSide })); room.position.y = 3; room.userData.noClip = true; mu.add(room);
  mu.add(new THREE.HemisphereLight(0xc8d6ea, 0x302a24, 1.3));
  const spot = new THREE.SpotLight(0xfff2dc, 16, 8, 0.32, 0.5, 1.6); spot.position.set(0.4, 3.6, 0.8); spot.target.position.set(0, 1.15, 0); spot.castShadow = true; mu.add(spot, spot.target);
  const ped = new THREE.Mesh(new RoundedBoxGeometry(0.7, 1.05, 0.7, 3, 0.02), std(0xf4f2ee, { roughness: 0.5 })); ped.position.y = 0.525; ped.castShadow = ped.receiveShadow = true; ped.userData.noClip = true; mu.add(ped);
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.12, 24), std(0xc8a050, { roughness: 0.3, metalness: 0.8 })); stand.position.y = 1.11; stand.userData.noClip = true; mu.add(stand);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.55, 0.62), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.1, depthWrite: false })); glass.position.y = 1.33; glass.userData.noClip = true; mu.add(glass);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(glass.geometry), new THREE.LineBasicMaterial({ color: 0xdde6ee, transparent: true, opacity: 0.6 })); edges.position.copy(glass.position); mu.add(edges);
  for (const x of [-2.2, 2.2]) { const fr = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.2, 0.05), std(0x6a5030)); fr.position.set(x, 1.8, -3); mu.add(fr); const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 1.05), std(0x8a9aa8)); pic.position.set(x, 1.8, -2.97); mu.add(pic); } }
// the museum hat: same hat, scorched (dark burn patches + a hole)
const MHAT = HAT.clone(true); { const [bc, bx] = canvas(256, 256); bx.fillStyle = '#7a6440'; bx.fillRect(0, 0, 256, 256); for (let i = 0; i < 4; i++) { const x = 40 + rnd(i * 9) * 176, y = 40 + rnd(i * 13) * 176, r = 18 + rnd(i * 5) * 22; const g = bx.createRadialGradient(x, y, 2, x, y, r); g.addColorStop(0, 'rgba(10,6,2,.95)'); g.addColorStop(0.6, 'rgba(40,25,10,.6)'); g.addColorStop(1, 'rgba(60,40,20,0)'); bx.fillStyle = g; bx.fillRect(0, 0, 256, 256); }
  const bm = new THREE.MeshStandardMaterial({ map: tx(bc), roughness: 0.9 }); MHAT.traverse(o => { if (o.isMesh && o.material === feltM) o.material = bm; }); }
MHAT.position.set(0, 1.235, 0); MHAT.rotation.set(0.08, 0.5, 0); mu.add(MHAT);

function B(t, w) { base(t, w); fo.visible = w === 'fo'; mu.visible = w === 'mu'; HAT.visible = false; RAIN.visible = false; BOLTS.forEach(b => b.visible = false); ARC.visible = false; FLASH.intensity = 0; ZAP.visible = false; SMK.forEach(s => s.visible = false); FLM.forEach(s => s.visible = false); scene.fog = null; }
const chipS = (s, bg, col, sz, at, t) => chip(s, bg, col, sz * pop(t, at));
const FN = [
  // 0 HOOK: Roy on the forest trail in the storm; a bolt slams into his hat, white flash, he jolts, smoke pours off him
  (t, T) => { B(t, 'fo'); const hp0 = W2(V(0, 1.9, 0), FO); const br = strike(0, t, 0.12, hp0); const j = smooth(range(t, 0.12, 0.1)) * (1 - smooth(range(t, 0.9, 1.2)));
    roy(t, { jolt: j, look: [0.1, 0.2] }); rain(t, HEN.headPos()); smoke(t, HEN.headPos().add(V(0, 0.12, 0)), smooth(range(t, 0.3, 0.4)), 0.16); sparksAt(t, 0.12, hp0);
    const hp = HEN.headPos(); shotCam(hp.clone().add(V(0.8, -0.2, 2.9)).add(hand(t, 1 + 6 * br)), hp.clone().add(V(0, -0.25, 0)), 44, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.4 + 0.3 * br, gfx: Q(t) }; },
  // 1 1942: low at his boots; the bolt hits the ground beside his foot, sparks, and smoke curls out of his shoe
  (t, T) => { B(t, 'fo'); roy(t, { jolt: smooth(range(t, 0.4, 0.1)) * (1 - smooth(range(t, 1.0, 0.8))) }); const f = bp('RightFoot'); const g0 = f.clone().setY(0).add(V(-0.3, 0, -0.45)); const br = strike(1, t, 0.4, g0); sparksAt(t, 0.4, g0.clone().add(V(0, 0.05, 0)));
    smoke(t, f.clone().add(V(0, 0.02, 0.06)), smooth(range(t, 0.5, 0.4)), 0.09); rain(t, f); shotCam(f.clone().add(V(0.55, 0.28, 0.9)).add(hand(t, 1 + 1.5 * br)), f.clone().add(V(0, 0.15, 0)), 44, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.4 + 0.3 * br, gfx: gfxBox(chipS('1942', '#fff', '#111', 46, 0.2, t) + ' ' + chipS('STRIKE 1', '#ffd23f', '#111', 46, 0.5, t), 8) }; },
  // 2 1969: Roy in the driver's seat of his park truck; a bolt hits, flash, his eyebrows smoke
  (t, T) => { B(t, 'fo'); const s = JSEAT(); roy(t, { at: s, ry: JP.rotation.y, clip: '13_04', from: 3.8, speed: 0.0001, extra: { seat: { ref: 4.0, y: s.y } }, jolt: smooth(range(t, 0.6, 0.1)) * (1 - smooth(range(t, 1.3, 0.8))), look: [0.2, 0.1] });
    const hp = HEN.headPos(); const br = strike(2, t, 0.6, hp.clone().add(V(0, 0.3, 0))); smoke(t, hp.clone().add(V(0, 0.02, 0.09)), smooth(range(t, 0.7, 0.3)), 0.07); rain(t, hp);
    const fw = V(Math.sin(JP.rotation.y), 0, Math.cos(JP.rotation.y)); shotCam(hp.clone().addScaledVector(fw, 2.5).add(V(fw.z * 1.3, 0.35, -fw.x * 1.3)).add(hand(t, 1 + 5 * br)), hp.clone().add(V(0, -0.35, 0)), 40, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.4 + 0.3 * br, gfx: gfxBox(chipS('1969', '#fff', '#111', 46, 0.2, t) + ' ' + chipS('EYEBROWS GONE', '#ffd23f', '#111', 40, 0.8, t), 8) }; },
  // 3 1970: his front yard; the bolt hits the power pole, then an arc jumps from the transformer to his shoulder
  (t, T) => { B(t, 'fo'); const at = POLE.localToWorld(V(1.0, 0, 0.4)); roy(t, { at, ry: 0.35, jolt: smooth(range(t, 0.75, 0.1)) * (1 - smooth(range(t, 1.4, 0.8))), look: [0.3, 0.3] });
    const top = POLE.localToWorld(V(0, 6.6, 0)); const br = strike(3, t, 0.3, top); const trp = POLE.tr.getWorldPosition(V()); const sh = bp('LeftArm');
    const u = t - 0.7; ARC.visible = u > 0 && u < 0.45; if (ARC.visible) { ARC.position.copy(trp); const d = sh.clone().sub(trp); ARC.scale.setScalar(d.length()); ARC.quaternion.setFromUnitVectors(V(1, 0, 0), d.normalize()); ARC.set(Math.min(1, u / 0.06), 1 - u / 0.45); FLASH.position.copy(sh).add(V(0, 1, 1)); FLASH.intensity = Math.max(FLASH.intensity, 20 * (1 - u / 0.45)); }
    sparksAt(t, 0.7, sh); smoke(t, sh, smooth(range(t, 0.8, 0.3)), 0.1); rain(t, sh); const mid = sh.clone().lerp(trp, 0.4);
    shotCam(POLE.localToWorld(V(2.6, 2.0, 7.8)).add(hand(t, 1 + 4 * br)), POLE.localToWorld(V(0.6, 3.1, 0.3)), 52, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.4 + 0.3 * br, gfx: gfxBox(chipS('1970', '#fff', '#111', 46, 0.2, t) + ' ' + chipS('SHOULDER', '#ffd23f', '#111', 44, 0.8, t), 8) }; },
  // 4 strikes 4, 5, 6: close on Roy, his hat is gone and his hair is on fire, he swats at it
  (t, T) => { B(t, 'fo'); roy(t, { hat: false, jolt: 0.6 + 0.4 * Math.sin(t * 3), look: [0.1, 0.4], wide: 1, brow: 0.9, jaw: 0.25 }); const hp = HEN.headPos(); const br = strike(4, t, 0.05, hp.clone().add(V(0, 0.15, 0)));
    flames(t, hp.clone().add(V(0, 0.06, -0.02)), 1.6, 0.07); smoke(t, hp.clone().add(V(0, 0.15, -0.02)), 1, 0.12); rain(t, hp);
    shotCam(hp.clone().add(V(0.35, -0.05, 1.0)).add(hand(t, 1.2 + 4 * br)), hp.clone().add(V(0, 0.08, 0)), 40, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.55, gfx: gfxBox(chipS('STRIKES 4, 5, 6', '#fff', '#111', 44, 0.1, t) + '<br><br>' + chipS('HAIR ON FIRE', '#ff7a20', '#fff', 46, 0.5, t), 8) }; },
  // 5 1977: Roy at a mountain pond with his rod propped on a stick; the seventh bolt finds him
  (t, T) => { B(t, 'fo'); const at = POND.localToWorld(V(-0.3, 0, -2.9)); roy(t, { at, ry: 0.1, jolt: smooth(range(t, 0.5, 0.1)) * (1 - smooth(range(t, 1.2, 0.8))), look: [0, -0.1] });
    const hp = HEN.headPos(); const br = strike(0, t, 0.5, hp.clone().add(V(0, 0.15, 0))); sparksAt(t, 0.5, hp); smoke(t, hp.clone().add(V(0, 0.12, 0)), smooth(range(t, 0.6, 0.3)), 0.14); rain(t, hp);
    shotCam(POND.localToWorld(V(2.3, 1.7, 1.0)).add(hand(t, 1 + 5 * br)), POND.localToWorld(V(-0.1, 0.8, -2.4)), 44, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.4 + 0.3 * br, gfx: gfxBox(chipS('1977', '#fff', '#111', 46, 0.2, t) + ' ' + chipS('STRIKE 7', '#ff4a5a', '#fff', 46, 0.6, t), 8) }; },
  // 6 the odds: high wide over the forest, bolts keep landing around the tiny ranger; MOST PEOPLE 1 IN 15,000 vs ROY 7
  (t, T) => { B(t, 'fo'); roy(t, { look: [0, 0.4] }); let br = 0; for (let k = 0; k < 3; k++) { const at = 0.3 + k * 0.9; br = Math.max(br, strike(k + 1, t, at, ROY.clone().add(V(k === 1 ? 0 : (k - 1) * 0.6, k === 1 ? 1.95 : 0, 0.2)))); }
    rain(t, ROY.clone().add(V(0, 0, 3))); const k = smooth(t / T.dur); shotCam(ROY.clone().add(V(lerp(3.5, 3.0, k), lerp(5.0, 4.4, k), lerp(7.5, 6.6, k))), ROY.clone().add(V(0, 0.2, 0)), 42, 0);
    return { exposure: 1.0 + 0.3 * br, bloom: 0.5, gfx: gfxBox(chipS('MOST PEOPLE: 1 IN 15,000', '#fff', '#111', 38, 0.3, t) + (t > T.dur * 0.55 ? '<br><br>' + chipS('ROY: 7', '#ff4a5a', '#fff', 52, T.dur * 0.55, t) : ''), 8) }; },
  // 7 today: his scorched ranger hat in a museum case, slow orbit; held ~2 s while the music fades
  (t, T) => { B(t, 'mu'); MHAT.rotation.y = 0.5 + t * 0.12; const a = lerp(0.6, -0.3, smooth(t / T.dur)); const c = W2(V(0, 1.25, 0), MO); const r = lerp(1.15, 0.85, smooth(t / T.dur));
    shotCam(c.clone().add(V(Math.sin(a) * r, 0.14, Math.cos(a) * r)).add(hand(t, 0.6)), c.clone().add(V(0, 0.06, 0)), 40, 0);
    return { exposure: 1.1, bloom: 0.25, gfx: gfxBox(chipS('HIS HAT TODAY', '#ffd23f', '#111', 44, 0.3, t) + (t > 2.0 ? '<br><br>' + chipS('SURVIVED ALL 7', '#fff', '#111', 44, 2.0, t) : ''), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
