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
const WANT = ['13_04', '56_07', '02_01', 'kimodo/aw_rubeyes'];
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
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DO YOU<br>SEE STARS?</div>`;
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


// ======================= SPIN reel: why the room spins after you spin (inside your body) =======================
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
const tag = (v, s, bg = '#fff', col = '#111', size = 36, dx = 0, dy = 0) => { const [x, y] = scr(v); return `<div style="position:absolute;left:${x}%;top:${y}%;transform:translate(-50%,-50%) translate(${dx}px,${dy}px);white-space:nowrap;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:6px 16px;border-radius:12px;box-shadow:0 6px 18px rgba(0,0,0,.4)">${s}</div>`; };
BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material.color.set(0x2a6f9a); o.material.needsUpdate = true; } });
// ---- office swivel chair (5-star base on casters, gas lift, padded seat + back); origin = floor under the seat centre ----
const OC = new THREE.Group(); lab.add(OC);
const OCTOP = new THREE.Group(); OC.add(OCTOP);
const CSEAT = 0.47;
{ const blk = std(0x22262c, { roughness: 0.5 }), chr = new THREE.MeshStandardMaterial({ color: 0xc8ced6, metalness: 0.9, roughness: 0.25 }), fab = std(0x2d3e57, { roughness: 0.85 });
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5; const leg = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.035, 0.05, 2, 0.012), blk); leg.position.set(Math.cos(a) * 0.17, 0.08, Math.sin(a) * 0.17); leg.rotation.y = -a; OC.add(leg);
    const w = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), blk); w.scale.set(1, 1, 0.7); w.position.set(Math.cos(a) * 0.33, 0.03, Math.sin(a) * 0.33); OC.add(w); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.06, 18), blk); hub.position.y = 0.09; OC.add(hub);
  const gas = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.3, 14), chr); gas.position.y = 0.27; OCTOP.add(gas);
  const plate = new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.03, 0.22, 2, 0.01), blk); plate.position.y = CSEAT - 0.07; OCTOP.add(plate);
  const seat = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.08, 0.48, 4, 0.035), fab); seat.position.set(0, CSEAT - 0.03, 0.02); OCTOP.add(seat);
  const spine = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.32, 0.03, 2, 0.01), blk); spine.position.set(0, CSEAT + 0.12, -0.25); spine.rotation.x = -0.1; OCTOP.add(spine);
  const back = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.5, 0.07, 4, 0.03), fab); back.position.set(0, CSEAT + 0.42, -0.29); back.rotation.x = -0.12; OCTOP.add(back);
  for (const s of [-1, 1]) { const post = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.2, 0.03, 2, 0.01), blk); post.position.set(s * 0.27, CSEAT + 0.07, 0.0); OCTOP.add(post);
    const pad = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.035, 0.26, 2, 0.015), blk); pad.position.set(s * 0.27, CSEAT + 0.18, 0.0); OCTOP.add(pad); }
  OC.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.userData.noClip = true; } }); }
OC.position.set(0.2, 0, -0.2);
const OCW = W2(V(0.2, 0, -0.2), LO);
// her in the chair, turned to angle a (whole top of the chair turns with her)
function spinner(t, a, o = {}) { OC.visible = true; OCTOP.rotation.y = a; place(BRE, t, OCW, a, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: CSEAT + 0.02 }, ...(o.extra || {}) });
  { const k = +(QS.get('kn') || 0.3), ax = QS.get('ax') || 'z'; const L = BRE.root.getObjectByName('LeftUpLeg') || BRE.root.getObjectByName('LeftLeg'), R = BRE.root.getObjectByName('RightUpLeg'); if (L && R) { const f = { x: 'rotateX', y: 'rotateY', z: 'rotateZ' }[ax]; L[f](k); R[f](-k); BRE.root.updateMatrixWorld(true); } }
  BRE.setFace({ smile: o.smile ?? 0, jaw: o.jaw ?? 0, brow: o.brow ?? 0, worry: o.worry ?? 0, look: o.look || [0, 0], blink: o.blink ?? blinkAt(t + 0.5) }); }
// ---- tiny glowing inner ear inside the x-ray head (3 loops at right angles + the snail) ----
const EARL = new THREE.Group(); HEAD.add(EARL);
const earM = new THREE.MeshPhysicalMaterial({ color: 0xffd23f, emissive: 0xffa000, emissiveIntensity: 1.0, roughness: 0.35, clearcoat: 0.6, transparent: true, opacity: 0.95, depthWrite: false });
{ const r = 0.0075, tb = 0.0012; const a = new THREE.Mesh(new THREE.TorusGeometry(r, tb, 10, 40), earM); a.position.set(0, r * 0.9, 0); EARL.add(a);
  const b = new THREE.Mesh(new THREE.TorusGeometry(r, tb, 10, 40), earM); b.rotation.y = Math.PI / 2; b.position.set(0, r * 0.7, -r * 0.6); EARL.add(b);
  const c = new THREE.Mesh(new THREE.TorusGeometry(r * 0.9, tb, 10, 40), earM); c.rotation.x = Math.PI / 2; c.position.set(0, 0, -r * 0.9); EARL.add(c);
  const v = new THREE.Mesh(new THREE.SphereGeometry(r * 0.45, 16, 12), earM); EARL.add(v);
  const pts = []; for (let i = 0; i <= 80; i++) { const u = i / 80, ang = u * Math.PI * 5, rr = r * 0.8 * (1 - u * 0.7); pts.push(V(Math.cos(ang) * rr, Math.sin(ang) * rr, u * r * 0.6)); }
  const sn = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, tb * 0.9, 8), earM); sn.position.set(0, -r * 0.4, r * 0.9); sn.rotation.y = Math.PI / 2; EARL.add(sn);
  EARL.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.renderOrder = 8; } });
  const gl = new THREE.Mesh(new THREE.SphereGeometry(r * 3.2, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffc23a, toneMapped: false, transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false })); gl.userData.noClip = true; gl.renderOrder = 9; EARL.add(gl); EARL.userData.glow = gl; }
EARL.position.copy(toL(-48, -95, 1488)); EARL.scale.setScalar(1.4);
function xSpin(t, ry, glow = 1) { place(AX, t, XO.clone(), ry, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  HIPPO.visible = false; MOTOR.visible = false; STEM.visible = false; SPK.forEach(s => s.visible = false); brainM.opacity = frontM.opacity = 0.22;
  earM.emissiveIntensity = 0.4 + 1.0 * glow * (0.8 + 0.2 * Math.sin(t * 8)); EARL.userData.glow.material.opacity = 0.03 + 0.1 * glow; }
// ---- big canal close-up world: one fluid loop, the swelling at its foot with the jelly flap + hair cells, a nerve ----
const CNO = V(600, 0, 0); const cn = new THREE.Group(); cn.position.copy(CNO); scene.add(cn);
{ const [bc, bx2] = canvas(512, 1024); const g = bx2.createRadialGradient(256, 420, 40, 256, 520, 640); g.addColorStop(0, '#5a2030'); g.addColorStop(0.6, '#2a0f1c'); g.addColorStop(1, '#12060c'); bx2.fillStyle = g; bx2.fillRect(0, 0, 512, 1024);
  for (let i = 0; i < 260; i++) { bx2.strokeStyle = `rgba(255,120,140,${0.03 + rnd(i) * 0.05})`; bx2.lineWidth = 1 + rnd(i * 2) * 2; bx2.beginPath(); const x = rnd(i * 3) * 512, y = rnd(i * 5) * 1024; bx2.moveTo(x, y); bx2.bezierCurveTo(x + 30, y + 20, x - 20, y + 60, x + 10, y + 90); bx2.stroke(); }
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(9, 16), new THREE.MeshBasicMaterial({ map: tx(bc), toneMapped: false })); bg.position.set(0, -0.3, -1.6); bg.userData.noClip = true; cn.add(bg);
  cn.add(new THREE.HemisphereLight(0xffe8ee, 0x402030, 1.6)); const k = new THREE.DirectionalLight(0xfff0f0, 2.2); k.position.set(1, 2, 3); cn.add(k); const r2 = new THREE.PointLight(0xff8aa0, 3, 6); r2.position.set(-1, 0.5, 1.2); cn.add(r2); }
const LOOP = new THREE.Group(); cn.add(LOOP);
const LR = 0.62, LT = 0.11;
const wallM = new THREE.MeshPhysicalMaterial({ color: 0xf4c0a8, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.35, depthWrite: false, side: THREE.DoubleSide });
{ const tor = new THREE.Mesh(new THREE.TorusGeometry(LR, LT, 24, 96), wallM); LOOP.add(tor);
  const amp = new THREE.Mesh(new THREE.SphereGeometry(LT * 2.0, 32, 20), wallM); amp.position.set(0, -LR, 0); amp.scale.set(1.25, 1, 1); LOOP.add(amp);
  // stripes on the wall so its turning is visible
  for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2; if (Math.abs(Math.sin(a) + 1) < 0.25) continue; const m = new THREE.Mesh(new THREE.TorusGeometry(LT * 1.01, 0.006, 6, 24), std(0xe89a8a, { roughness: 0.5 })); m.position.set(Math.cos(a) * LR, Math.sin(a) * LR, 0); m.rotation.set(Math.PI / 2, a, 0); m.rotation.order = 'ZYX'; m.rotation.set(0, Math.PI / 2, 0); m.rotateOnWorldAxis(V(0, 0, 1), a); LOOP.add(m); }
  LOOP.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); }
// the jelly flap (cupula) across the swelling, hinged at its base; hair cells under it
const CUP = new THREE.Group(); CUP.position.set(0, -LR - LT * 1.7, 0); LOOP.add(CUP);
const cupM = new THREE.MeshPhysicalMaterial({ color: 0xbfe8ff, emissive: 0x5ab8ff, emissiveIntensity: 0.35, roughness: 0.2, clearcoat: 1, transparent: true, opacity: 0.6, depthWrite: false, side: THREE.DoubleSide });
const CUPM = new THREE.Mesh(new THREE.SphereGeometry(LT * 1.6, 28, 18, 0, Math.PI * 2, 0, Math.PI / 2), cupM); CUPM.scale.set(0.35, 2.1, 1.05); CUPM.userData.noClip = true; CUP.add(CUPM);
const HAIRS = []; { const hm = new THREE.MeshStandardMaterial({ color: 0xfff2c0, emissive: 0xffc040, emissiveIntensity: 0.5, roughness: 0.4 });
  for (let i = 0; i < 9; i++) { const h = new THREE.Group(); const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.007, 0.16, 6), hm); stalk.position.y = 0.08; h.add(stalk); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), hm); tip.position.y = 0.16; h.add(tip);
    h.position.set((i % 3 - 1) * 0.025, 0.0, (Math.floor(i / 3) - 1) * 0.06); h.traverse(o => o.userData.noClip = true); CUP.add(h); HAIRS.push(h); }
  const base2 = new THREE.Mesh(new THREE.SphereGeometry(0.1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(0xd8707a, { roughness: 0.6 })); base2.scale.set(0.9, 0.35, 1.3); base2.userData.noClip = true; CUP.add(base2); }
// nerve: from under the swelling down and out of the frame; signal dots run along it
const NCURVE = new THREE.CatmullRomCurve3([V(0, -LR - LT * 1.8, 0), V(0.05, -LR - 0.45, 0.02), V(0.3, -LR - 0.9, 0), V(0.65, -LR - 1.5, 0)]);
const NERVE = new THREE.Mesh(new THREE.TubeGeometry(NCURVE, 60, 0.035, 12, false), new THREE.MeshPhysicalMaterial({ color: 0xffe08a, emissive: 0xffb020, emissiveIntensity: 0.25, roughness: 0.4, transparent: true, opacity: 0.8 })); NERVE.userData.noClip = true; cn.add(NERVE);
const SIG = []; for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), new THREE.MeshBasicMaterial({ color: 0x7dff9a, toneMapped: false })); s.userData.noClip = true; cn.add(s); SIG.push(s); }
// fluid: blue dots inside the loop; their angle = fa (fluid), the wall's = wa
const FL = new THREE.Group(); cn.add(FL); const DOTS = [];
{ const dm = new THREE.MeshBasicMaterial({ color: 0x8fe0ff, toneMapped: false }); for (let i = 0; i < 70; i++) { const a = i / 70 * Math.PI * 2 + rnd(i) * 0.05; const rr = LR + (rnd(i * 3) - 0.5) * LT * 1.1, z = (rnd(i * 7) - 0.5) * LT * 1.1;
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), dm); m.userData = { noClip: true }; m.position.set(Math.cos(a) * rr, Math.sin(a) * rr, z); FL.add(m); DOTS.push(m); } }
// wa = wall angle, fa = fluid angle (rad, about the view axis), bend = flap bend (-1..1), sig = signal (0..1, sign = colour)
function canal(t, wa, fa, bend, sig = 0) { LOOP.rotation.z = wa; NERVE.visible = wa === 0; FL.rotation.z = fa; const b = clamp(bend, -1, 1); CUP.rotation.z = -b * 0.55; HAIRS.forEach((h, i) => h.rotation.z = -b * (0.7 + 0.1 * Math.sin(i))); CUPM.scale.x = 0.35 + 0.1 * Math.abs(b);
  SIG.forEach((s, i) => { const on = Math.abs(sig) > 0.05; s.visible = on && wa === 0; if (!on) return; const u = (t * 1.2 * Math.abs(sig) + i / SIG.length) % 1; s.position.copy(NCURVE.getPoint(u)); s.material.color.setHex(sig > 0 ? 0x7dff9a : 0xff5a5a); s.scale.setScalar(0.8 + 0.4 * Math.sin(u * Math.PI)); }); }
const cW = (x, y, z = 0) => W2(V(x, y, z), CNO);
const cCam = (t, c, d, fov = 42) => shotCam(cW(...c).add(V(0, 0, d)).add(hand(t, 0.8)), cW(...c), fov, 0);
const arrow = (v, dir = 1, col = '#ffd23f', size = 1) => { const [x, y] = scr(v); return `<div style="position:absolute;left:${x}%;top:${y}%;transform:translate(-50%,-50%) scale(${size * dir},${size})"><div style="display:flex;align-items:center"><div style="width:90px;height:24px;background:${col}"></div><div style="width:0;height:0;border-top:32px solid transparent;border-bottom:32px solid transparent;border-left:46px solid ${col}"></div></div></div>`; };

// ======================= BLUSH reel: why your face turns red when you're embarrassed (inside your body) =======================
EARL.visible = false;
// meeting table in the office, phone on it; her office chair on one side, his wooden chair at the end
const MT = new THREE.Group(); lab.add(MT); { const wood = std(0x6e4a2c, { roughness: 0.45 }); const top = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.05, 0.85, 2, 0.012), wood); top.position.y = 0.74; top.castShadow = top.receiveShadow = true; MT.add(top);
  for (const [x, z] of [[-0.78, -0.36], [0.78, -0.36], [-0.78, 0.36], [0.78, 0.36]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.72, 0.05), wood); l.position.set(x, 0.36, z); MT.add(l); }
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.035, 0.1, 18), std(0xf4f2ec, { roughness: 0.3 })); cup.position.set(0.55, 0.815, -0.1); MT.add(cup); const pad = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.01, 0.29), std(0xf8f6ee)); pad.position.set(-0.45, 0.77, 0.05); pad.rotation.y = 0.2; MT.add(pad);
  MT.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.castShadow = true; } }); }
MT.position.set(0.1, 0, -0.35);
const PHONE = new THREE.Group(); MT.add(PHONE); const [phc, phx] = canvas(128, 256); const PHT = tx(phc);
{ const body = new THREE.Mesh(new RoundedBoxGeometry(0.075, 0.009, 0.155, 2, 0.004), std(0x15171a, { roughness: 0.3, metalness: 0.5 })); PHONE.add(body);
  const scr2 = new THREE.Mesh(new THREE.PlaneGeometry(0.068, 0.146), new THREE.MeshBasicMaterial({ map: PHT, toneMapped: false })); scr2.rotation.x = -Math.PI / 2; scr2.position.y = 0.0051; PHONE.add(scr2); PHONE.traverse(o => o.userData.noClip = true); }
function phoneScreen(t, on) { const x = phx; x.fillStyle = on ? '#1b2a44' : '#050608'; x.fillRect(0, 0, 128, 256); if (on) { const p = 1 + 0.15 * Math.sin(t * 12); x.fillStyle = '#ffffff'; x.globalAlpha = 0.25; x.beginPath(); x.arc(64, 90, 34 * p, 0, 7); x.fill(); x.globalAlpha = 1; x.fillStyle = '#d8dde6'; x.beginPath(); x.arc(64, 90, 24, 0, 7); x.fill();
    x.fillStyle = '#2fbf5a'; x.beginPath(); x.arc(94, 210, 16, 0, 7); x.fill(); x.fillStyle = '#e23b3b'; x.beginPath(); x.arc(34, 210, 16, 0, 7); x.fill(); } PHT.needsUpdate = true; }
function phone(t, ring) { PHONE.position.set(0.05 + (ring ? 0.004 * Math.sin(t * 90) : 0), 0.77, 0.26); PHONE.rotation.y = 0.3 + (ring ? 0.05 * Math.sin(t * 70) : 0); phoneScreen(t, ring); }
const CH2 = prop('WoodenChair_01', [0, 0, 0], 0, 1.0); lab.add(CH2); CH2.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
const SEATB = W2(V(0.1, 0, 0.3), LO), SEATH = W2(V(1.25, 0, -0.35), LO);
const BU = { uB: { value: 0 }, uL: { value: V() }, uR: { value: V() }, uF: { value: V() } };
{ const m = BRE.M && BRE.M.skin; if (m) { const prev = m.onBeforeCompile; m.onBeforeCompile = (sh, r) => { if (prev) prev(sh, r); Object.assign(sh.uniforms, BU);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vBW;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvBW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vBW; uniform float uB; uniform vec3 uL, uR, uF;')
      .replace('#include <dithering_fragment>', 'float bk = uB * (0.85 * (exp(-pow(distance(vBW, uL) / 0.035, 2.0)) + exp(-pow(distance(vBW, uR) / 0.035, 2.0))) + 0.35 * exp(-pow(distance(vBW, uF) / 0.09, 2.0)) * uB); gl_FragColor.rgb = mix(gl_FragColor.rgb, gl_FragColor.rgb * vec3(1.18, 0.55, 0.55) + vec3(0.06, 0.0, 0.0), clamp(bk, 0.0, 0.9));\n#include <dithering_fragment>'); };
    m.customProgramCacheKey = () => 'blush1'; m.needsUpdate = true; } }
function blush(k) { BU.uB.value = clamp(k); if (k <= 0) return; const hp = BRE.headPos(), f = BRE.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const e0 = BRE.eyePos(0), e1 = BRE.eyePos(1), em = e0.clone().add(e1).multiplyScalar(0.5), mo = BRE.mouthPos(), dn = mo.clone().sub(em); BU.uF.value.copy(em).addScaledVector(dn, 0.45); BU.uL.value.copy(e0).addScaledVector(dn, 0.6).addScaledVector(e0.clone().sub(em), 0.35); BU.uR.value.copy(e1).addScaledVector(dn, 0.6).addScaledVector(e1.clone().sub(em), 0.35); }
// her, seated at the table facing it (-z); shock = 0..1 into the startle clip
function her(t, o = {}) { const ry = o.ry ?? Math.PI; OC.visible = true; OC.position.set(0.1, 0, 0.3); OCTOP.rotation.y = ry; if (o.shock != null) place(BRE, t, SEATB, ry, 'kimodo/sit_shock', 0.6 + o.shock * 0.9, 0.0001, { seat: { ref: 0.6, y: CSEAT + 0.02 }, head: o.head, neck: o.neck });
  else place(BRE, t, SEATB, ry, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: CSEAT + 0.02 }, head: o.head, neck: o.neck });
  kneesIn(BRE, 0.3); BRE.setFace({ smile: o.smile ?? 0, jaw: o.jaw ?? 0, brow: o.brow ?? 0, worry: o.worry ?? 0, wide: o.wide ?? 0, look: o.look || [0, -0.1], blink: o.blink ?? blinkAt(t + 0.5, 2.6) }); blush(o.red || 0); }
function him(t, o = {}) { CH2.visible = true; CH2.position.set(1.25 + 0.25, 0, -0.35); CH2.rotation.y = -Math.PI / 2; place(HEN, t, SEATH, -Math.PI / 2, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: 0.46 }, head: o.head, neck: o.neck }); kneesIn(HEN, 0.15);
  HEN.setFace({ smile: o.smile ?? 0, brow: o.brow ?? 0, look: o.look || [0, 0], blink: blinkAt(t + 1.1, 3.1) }); }
HEN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material.color.set(0x3a4a5e); o.material.needsUpdate = true; } });
const kneesIn = (P, k = 0.3) => { const L = P.root.getObjectByName('LeftUpLeg'), R = P.root.getObjectByName('RightUpLeg'); if (L && R) { L.rotateZ(k); R.rotateZ(-k); P.root.updateMatrixWorld(true); } };
// ---- x-ray: brain alarm (red pulse deep in the brain), kidneys + adrenal glands, adrenaline dots, cheek veins ----
const alarmM = new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
const ALARM = new THREE.Mesh(new THREE.SphereGeometry(0.012, 20, 14), alarmM); ALARM.position.copy(HIPC).add(V(0, 0.005, 0.012)); ALARM.userData.noClip = true; ALARM.renderOrder = 11; HEAD.add(ALARM);
const ARING = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.0, 40), new THREE.MeshBasicMaterial({ color: 0xff4040, toneMapped: false, transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending })); ARING.userData.noClip = true; ARING.renderOrder = 12; HEAD.add(ARING);
const BODYX = new THREE.Group(); scene.add(BODYX); const KID = [], ADR = [];
{ const km = new THREE.MeshPhysicalMaterial({ color: 0xb03a3a, emissive: 0x801818, emissiveIntensity: 0.4, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.9, depthWrite: false });
  const am = new THREE.MeshPhysicalMaterial({ color: 0xffd23f, emissive: 0xffa000, emissiveIntensity: 0.6, roughness: 0.4, transparent: true, opacity: 0.95, depthWrite: false });
  for (const s of [-1, 1]) { const k = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), km); k.scale.set(0.03, 0.055, 0.025); k.position.set(s * 0.062, 0, 0); k.rotation.z = s * 0.25; BODYX.add(k); KID.push(k);
    const a = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.03, 16), am); a.position.set(s * 0.055, 0.062, 0); a.rotation.z = s * 0.3; BODYX.add(a); ADR.push(a); }
  BODYX.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.renderOrder = 9; } }); }
const DOTS2 = []; { const dm = new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false }); for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), dm); d.userData.noClip = true; d.renderOrder = 12; d.visible = false; scene.add(d); DOTS2.push(d); } }
const SIGD = []; { const dm = new THREE.MeshBasicMaterial({ color: 0xff5050, toneMapped: false }); for (let i = 0; i < 8; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), dm); d.userData.noClip = true; d.renderOrder = 12; d.visible = false; scene.add(d); SIGD.push(d); } }
// body landmarks of the x-ray man (world), from his bones
const bw = (n) => { const b = AX.root.getObjectByName(n); return b ? b.getWorldPosition(V()) : AX.root.getWorldPosition(V()).add(V(0, 1, 0)); };
function xBody(t, o = {}) { place(AX, t, XO.clone(), o.ry ?? 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  HIPPO.visible = false; MOTOR.visible = false; STEM.visible = false; SPK.forEach(s => s.visible = false); brainM.opacity = frontM.opacity = 0.22; EARL.visible = false;
  const sp = bw('Hips'); const f = AX.mouthPos().sub(AX.headPos()); f.y = 0; f.normalize(); BODYX.position.copy(sp).add(V(0, 0.2, 0)).addScaledVector(f, -0.05); BODYX.rotation.y = Math.atan2(f.x, f.z); BODYX.visible = !!o.kid;
  const ag = o.adr || 0; ADR.forEach(a => { a.material.emissiveIntensity = 0.6 + 1.6 * ag * (0.7 + 0.3 * Math.sin(t * 10)); a.scale.setScalar(1 + 0.25 * ag); });
  ALARM.visible = ARING.visible = !!o.alarm; if (o.alarm) { const p = (t * 1.6) % 1; ARING.position.copy(ALARM.position); ARING.scale.setScalar(0.012 + 0.05 * p); ARING.material.opacity = 1 - p; ARING.lookAt(HEAD.worldToLocal(CAM.position.clone())); alarmM.opacity = 0.6 + 0.4 * Math.sin(t * 14); }
  // signal dots: from the brain down the spine to the glands
  const head = hW(ALARM.position), gl = BODYX.position.clone().add(V(0, 0.06, 0)); SIGD.forEach((d, i) => { d.visible = !!o.sig; if (!o.sig) return; const u = (t * 1.1 + i / SIGD.length) % 1; d.position.copy(head).lerp(gl, u); });
  // adrenaline dots: from the glands up to the heart and on to the face
  const heart = bw('Spine1').add(V(0, 0.05, 0)).addScaledVector(f, 0.06), face = AX.headPos().add(V(0, -0.05, 0)).addScaledVector(f, 0.06);
  DOTS2.forEach((d, i) => { d.visible = !!o.adren; if (!o.adren) return; const u = (t * 0.55 * (o.rate || 1) + i / DOTS2.length) % 1; const side = (i % 2 ? 1 : -1) * 0.03 * Math.sin(i);
    if (u < 0.5) d.position.copy(gl).lerp(heart, u / 0.5); else d.position.copy(heart).lerp(face, (u - 0.5) / 0.5); d.position.x += side; d.position.z += side * 0.5; }); }
// cheek veins (HEAD local): a branching network on each cheek that widens with k
const VEINS = []; const veinM = new THREE.MeshPhysicalMaterial({ color: 0xff4050, emissive: 0xd01030, emissiveIntensity: 0.5, roughness: 0.4, transparent: true, opacity: 0.95, depthWrite: false });
for (const s of [-1, 1]) for (let b = 0; b < 6; b++) { const a0 = toL(s * 34, -172, 1498), pts = [a0]; let p = a0.clone(); const ang = (b / 5 - 0.5) * 2.4; for (let j = 0; j < 4; j++) { p = p.clone().add(V(s * Math.cos(ang) * (0.0025 + rnd(b * 7 + j) * 0.002), Math.sin(ang) * (0.0035 + rnd(b * 3 + j) * 0.002), -0.0012 * j * Math.abs(Math.cos(ang)))); pts.push(p); }
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.0012, 8); const m = new THREE.Mesh(g, veinM); m.userData.noClip = true; m.renderOrder = 10; HEAD.add(m); VEINS.push(m); }
VEINS.forEach(v => v.visible = false);
function veins(k, t) { VEINS.forEach((v, i) => { v.visible = true; const w = 0.6 + 2.2 * k; v.scale.set(1, 1, 1); v.material.emissiveIntensity = 0.4 + 1.2 * k; }); veinM.opacity = 0.6 + 0.35 * k; }
function veinScale(k) { VEINS.forEach(v => { const g = v.geometry; if (!g.userData.p0) g.userData.p0 = g.attributes.position.array.slice(); }); }
const CHK = (s) => hW(toL(s * 44, -160, 1478));

// ======================= STARS reel: why you see stars when you stand up fast (inside your body) =======================
function aimBone(bone, child, dir, k = 1) { bone.updateMatrixWorld(true); const a = bone.getWorldPosition(V()), b = child.getWorldPosition(V()); const cur = b.sub(a).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(cur, dir.clone().normalize()); const qk = new THREE.Quaternion().slerp(q, k);
  const wq = bone.getWorldQuaternion(new THREE.Quaternion()); const pq = bone.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); bone.quaternion.copy(pq.multiply(qk.multiply(wq))); bone.updateMatrixWorld(true); }
const bn = (P, n) => P.root.getObjectByName(n);
function arm(P, side, up, fore, k = 1) { const s = side === 'l' ? 'Left' : 'Right'; aimBone(bn(P, s + 'Arm'), bn(P, s + 'ForeArm'), up, k); if (fore) aimBone(bn(P, s + 'ForeArm'), bn(P, s + 'Hand'), fore, k); P.root.updateMatrixWorld(true); }
const handW = (P, side) => bn(P, (side === 'l' ? 'Left' : 'Right') + 'Hand').getWorldPosition(V());
// ---- living room dressing in the lab: sofa, rug, front door on the left wall (porch light outside) ----
const SOFA = prop('Sofa_01', [-0.35, 0, -0.95], 0, 1.0); lab.add(SOFA); SOFA.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
const RUG = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.5), std(0x8a3a3a, { roughness: 1 })); RUG.rotation.x = -Math.PI / 2; RUG.position.set(-0.3, 0.004, 0.0); RUG.receiveShadow = true; RUG.userData.noClip = true; lab.add(RUG);
const DOORX = -2.19, DOORZ = 0.55;
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#1d2a4a'); g.addColorStop(0.55, '#4a5a7a'); g.addColorStop(0.56, '#6a6258'); g.addColorStop(1, '#3a342c'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  x.fillStyle = '#ffd890'; x.beginPath(); x.arc(200, 120, 18, 0, 7); x.fill(); x.fillStyle = 'rgba(255,220,150,.25)'; x.beginPath(); x.arc(200, 120, 60, 0, 7); x.fill(); x.fillStyle = '#2a3a22'; x.fillRect(0, 250, 70, 40);
  const out = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.05), new THREE.MeshBasicMaterial({ map: tx(c), toneMapped: false })); out.rotation.y = Math.PI / 2; out.position.set(DOORX + 0.005, 1.025, DOORZ); out.userData.noClip = true; lab.add(out);
  const fr = std(0xf2efe6, { roughness: 0.5 }); for (const [w, h, y, z] of [[0.08, 2.15, 1.075, DOORZ - 0.49], [0.08, 2.15, 1.075, DOORZ + 0.49], [1.06, 0.08, 2.11, DOORZ]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, h, w), fr); b.position.set(DOORX + 0.02, y, z); lab.add(b); }
  const dp = new THREE.Mesh(new RoundedBoxGeometry(0.88, 2.02, 0.045, 2, 0.01), std(0x7a4a2a, { roughness: 0.5 })); dp.position.set(0.44, 1.01, 0); const DPIV = new THREE.Group(); DPIV.position.set(DOORX + 0.03, 0, DOORZ - 0.45); DPIV.add(dp); DPIV.rotation.y = -1.25; lab.add(DPIV);
  const kn = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 8), std(0xd4b25a, { metalness: 0.8, roughness: 0.3 })); kn.position.set(0.8, 1.0, 0.04); dp.add(kn); DPIV.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); }
// pizza box with a printed lid
const PIZ = new THREE.Group(); scene.add(PIZ); { const [c, x] = canvas(256, 256); x.fillStyle = '#f4efe4'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#d42a2a'; x.beginPath(); x.arc(128, 110, 70, 0, 7); x.fill(); x.fillStyle = '#fff'; x.font = '900 46px Montserrat, Cap, sans-serif'; x.textAlign = 'center'; x.fillText('PIZZA', 128, 126); x.fillStyle = '#d42a2a'; x.fillRect(0, 226, 256, 30);
  const mats = [std(0xe8dfcc), std(0xe8dfcc), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.8 }), std(0xd8cfbc), std(0xe8dfcc), std(0xe8dfcc)]; const b = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.05, 0.34), mats); PIZ.add(b); PIZ.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.castShadow = true; } }); }
const SPOTB = W2(V(-0.35, 0, -0.05), LO);
// her standing up by the sofa: wobble, hand to the eyes (aw_rubeyes) or walking to the door
function stand(t, o = {}) { const clip = clipOr(o.clip || 'kimodo/aw_rubeyes'); place(BRE, t, o.at || SPOTB, o.ry ?? 0.35, clip, o.from ?? 0.3, o.speed ?? 0.8, { head: o.head, neck: o.neck });
  if (o.sway) { BRE.root.rotateZ(o.sway * 0.05 * Math.sin(t * 2.3)); BRE.root.rotateX(o.sway * 0.03 * Math.sin(t * 1.7 + 1)); BRE.root.updateMatrixWorld(true); }
  if (o.palm) { const f = BRE.mouthPos().sub(BRE.headPos()).setY(0).normalize(), sd = V(f.z, 0, -f.x); arm(BRE, 'r', f.clone().multiplyScalar(0.7).add(V(0, -0.25, 0)).addScaledVector(sd, -0.45), null, o.palm); const el = bn(BRE, 'RightForeArm').getWorldPosition(V()); const tg = BRE.headPos().addScaledVector(f, 0.11).add(V(0, 0.0, 0)).addScaledVector(sd, -0.02); aimBone(bn(BRE, 'RightForeArm'), bn(BRE, 'RightHand'), tg.sub(el), o.palm); BRE.root.updateMatrixWorld(true); }
  BRE.setFace({ smile: o.smile || 0, worry: o.worry || 0, brow: o.brow || 0, wide: o.wide || 0, jaw: o.jaw || 0, look: o.look || [0, 0], blink: o.blink ?? blinkAt(t + 0.5, 2.6) }); }
// vision overlay: k 0..1 grey-out + sparkles ("stars")
const STARP = Array.from({ length: 46 }, (_, i) => [rnd(i * 3.1) * 100, 18 + rnd(i * 7.7) * 70, 4 + rnd(i * 1.3) * 10, rnd(i * 5.5) * 6.28]);
function vision(t, k) { if (k <= 0.01) return ''; let h = `<div style="position:absolute;inset:0;backdrop-filter:grayscale(${(k * 0.9).toFixed(2)}) brightness(${(1 - 0.45 * k).toFixed(2)}) blur(${(k * 2.5).toFixed(1)}px);background:radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) ${Math.round(45 - 25 * k)}%, rgba(5,5,10,${(0.92 * k).toFixed(2)}) 78%)"></div>`;
  for (const [x, y, s, ph] of STARP) { const a = k * Math.max(0, Math.sin(t * 7 + ph * 3)) ; if (a < 0.08) continue; const r = s * (0.6 + a); h += `<div style="position:absolute;left:${x}%;top:${y}%;width:${r}px;height:${r}px;margin:-${r / 2}px;border-radius:50%;background:#fff;box-shadow:0 0 ${r * 2}px ${r}px rgba(255,255,255,${(0.7 * a).toFixed(2)}), 0 0 ${r * 4}px ${r * 1.5}px rgba(170,210,255,${(0.35 * a).toFixed(2)});opacity:${a.toFixed(2)}"></div>`; }
  return h; }
// ---- x-ray: blood vessels traced through the see-through body (rebuilt from the bones), blood dots, neck pressure sensors, real heart ----
const vesR = new THREE.MeshPhysicalMaterial({ color: 0xff4050, emissive: 0xd01828, emissiveIntensity: 0.6, roughness: 0.35, transparent: true, opacity: 0.9, depthWrite: false });
const VES = {}; for (const n of ['ao', 'll', 'rl', 'lc', 'rc']) { const m = new THREE.Mesh(new THREE.BufferGeometry(), n === 'll' || n === 'rl' ? vesR.clone() : vesR); m.userData.noClip = true; m.renderOrder = 8; scene.add(m); VES[n] = m; }
const CURV = {};
function vessels(r = 1, legR = 1, neckR = 1) { const f = AX.mouthPos().sub(AX.headPos()).setY(0).normalize(), sd = V(f.z, 0, -f.x); const fr = (v, k) => v.clone().addScaledVector(f, k);
  const sp2 = fr(bw('Spine2'), 0.02), sp = fr(bw('Spine'), 0.03), hip = fr(bw('Hips'), 0.03), nk = fr(bw('Neck'), 0.02), hd = AX.headPos();
  CURV.ao = new THREE.CatmullRomCurve3([sp2.clone().add(V(0, 0.05, 0)), sp2, sp, hip]);
  for (const [n, s, L] of [['ll', 1, 'Left'], ['rl', -1, 'Right']]) CURV[n] = new THREE.CatmullRomCurve3([hip, hip.clone().addScaledVector(sd, 0.07 * s).add(V(0, -0.05, 0)), fr(bw(L + 'UpLeg'), 0.03).add(V(0, -0.08, 0)), fr(bw(L + 'Leg'), 0.02), fr(bw(L + 'Foot'), 0.02).add(V(0, 0.03, 0))]);
  for (const [n, s] of [['lc', 1], ['rc', -1]]) CURV[n] = new THREE.CatmullRomCurve3([sp2.clone().add(V(0, 0.05, 0)), nk.clone().addScaledVector(sd, 0.025 * s).addScaledVector(f, 0.02), hd.clone().addScaledVector(sd, 0.035 * s).add(V(0, -0.06, 0)).addScaledVector(f, 0.0), hd.clone().addScaledVector(sd, 0.02 * s).add(V(0, 0.04, 0))]);
  for (const n in VES) { const rr = 0.006 * r * (n[1] === 'l' ? legR : n[1] === 'c' ? neckR : 1); VES[n].geometry.dispose(); VES[n].geometry = new THREE.TubeGeometry(CURV[n], 40, rr, 8); VES[n].visible = true; } }
const DOTS3 = []; { const dm = new THREE.MeshBasicMaterial({ color: 0xff2030, toneMapped: false }); for (let i = 0; i < 60; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), dm); d.userData.noClip = true; d.renderOrder = 9; d.visible = false; scene.add(d); DOTS3.push(d); } }
// dir: 'down' (aorta then legs) or 'up' (legs/aorta to the neck and head)
function flow(t, dir, rate = 1) { DOTS3.forEach((d, i) => { d.visible = true; const u = (t * 0.5 * rate + i / DOTS3.length * 3) % 1;
    if (dir === 'down') { const leg = i % 2 ? 'll' : 'rl'; d.position.copy(u < 0.3 ? CURV.ao.getPoint(u / 0.3) : CURV[leg].getPoint((u - 0.3) / 0.7)); }
    else { const n = i % 3 === 0 ? 'ao' : i % 3 === 1 ? 'lc' : 'rc'; d.position.copy(n === 'ao' ? CURV.ao.getPoint(1 - u) : CURV[n].getPoint(u)); } }); }
const POOL = []; { const pm = new THREE.MeshBasicMaterial({ color: 0xff2a3a, transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }); for (let i = 0; i < 2; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), pm); p.scale.set(0.06, 0.18, 0.06); p.userData.noClip = true; p.visible = false; scene.add(p); POOL.push(p); } }
function pool(k, t) { [['Left'], ['Right']].forEach(([L], i) => { const p = POOL[i]; p.visible = k > 0.02; p.position.copy(bw(L + 'Leg')).lerp(bw(L + 'Foot'), 0.4); p.material.opacity = 0.45 * k * (0.8 + 0.2 * Math.sin(t * 6)); }); }
const SENS = []; { const sm = new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false }); const rm = new THREE.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0.6, toneMapped: false, depthWrite: false, side: THREE.DoubleSide });
  for (let i = 0; i < 2; i++) { const g = new THREE.Group(); const s = new THREE.Mesh(new THREE.SphereGeometry(0.011, 14, 10), sm); g.add(s); const r = new THREE.Mesh(new THREE.RingGeometry(0.014, 0.017, 32), rm); g.add(r); g.userData.ring = r; g.traverse(o => { o.userData.noClip = true; o.renderOrder = 10; }); g.visible = false; scene.add(g); SENS.push(g); } }
function sensors(t, on) { SENS.forEach((g, i) => { g.visible = on; if (!on) return; g.position.copy(CURV[i ? 'rc' : 'lc'].getPoint(0.42)); g.lookAt(CAM.position); const u = (t * 1.6) % 1; g.userData.ring.scale.setScalar(1 + 2.5 * u); g.userData.ring.material.opacity = 0.7 * (1 - u); }); }
// real heart in the x-ray chest (BodyParts3D)
const stl = new STLLoader(); const HRT = new THREE.Group(); AX.root.add(HRT); const HEARTG = new THREE.Group(); HRT.add(HEARTG);
{ const heartM = new THREE.MeshPhysicalMaterial({ color: 0xff6a78, emissive: 0xff2a40, emissiveIntensity: 0.4, roughness: 0.35, clearcoat: 0.8, transparent: true, opacity: 0.9, side: THREE.DoubleSide }); const SCH = 0.001 * AXH / 1.70; const parts = [];
  for (const n of ['heart', 'aorta_up', 'aorta_arch']) { const geo = await stl.loadAsync(`./assets/heart/${n}.stl`); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i), Z = p.getZ(i); p.setXYZ(i, X * SCH, (Z - 1122) * SCH, -(Y + 70) * SCH); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, heartM); m.userData.noClip = true; m.renderOrder = 7; parts.push(m); }
  parts[0].geometry.computeBoundingBox(); const HC = parts[0].geometry.boundingBox.getCenter(V()); parts.forEach(m => { m.position.sub(HC); HEARTG.add(m); }); HEARTG.position.copy(HC); HRT.position.set(0, 1.08 * AXH / 1.75, 0); }
HRT.visible = false;
const beat = (t, bpm) => { const u = (t * bpm / 60) % 1; return Math.exp(-u * 9) * (u < 0.5 ? 1 : 0) + 0.5 * Math.exp(-Math.abs(u - 0.18) * 30); };
const hearts = (t, bpm) => { HRT.visible = true; HEARTG.scale.setScalar(1 + 0.09 * beat(t, bpm)); };
function B(t, w) { base(t, w); cn.visible = false; OC.visible = false; MT.visible = false; CH2.visible = false; BODYX.visible = false; ALARM.visible = ARING.visible = false; DOTS2.forEach(d => d.visible = false); SIGD.forEach(d => d.visible = false); VEINS.forEach(v => v.visible = false); scene.fog = null; blush(0);
  if (typeof PHONE !== 'undefined') PHONE.visible = false; PIZ.visible = false; Object.values(VES).forEach(m => m.visible = false); DOTS3.forEach(d => d.visible = false); POOL.forEach(p => p.visible = false); SENS.forEach(g => g.visible = false); HRT.visible = false; }
const xb = (t) => { xBody(t, {}); BODYX.visible = false; };
const FN = [
  // 0 HOOK: she has just jumped off the sofa; she wobbles, hand to her eyes, the room greys out and fills with sparkles
  (t, T) => { B(t, 'lab'); const v = (0.5 + 0.5 * smooth(range(t, 0.0, 1.2))) * (1 - 0.3 * smooth(range(t, T.dur * 0.8, 0.6))); stand(t, { clip: '56_07', from: 0.6, speed: 0.3, sway: 1.4, worry: 0.7, brow: 0.6, palm: 0.5 + 0.5 * smooth(range(t, 0.0, 0.4)), blink: t > 1 ? 0.6 : 0 });
    const hp = BRE.headPos(); const k = smooth(t / T.dur); shotCam(hp.clone().add(V(lerp(0.55, 0.45, k), -0.25, lerp(1.6, 1.35, k))).add(hand(t, 3)), hp.clone().add(V(0, -0.3, 0)), 44, 0.02 * Math.sin(t * 1.3));
    return { exposure: 1.05, gfx: vision(t, 0.85 * v) + Q(t) }; },
  // 1 gravity pulls ~half a litre of blood into the legs: x-ray body, red dots run down, the legs fill and glow
  (t, T) => { B(t, 'xr'); xb(t); const k = smooth(range(t, 0.2, T.dur * 0.8)); vessels(1, 1 + 0.8 * k, 1 - 0.3 * k); flow(t, 'down', 1.2); pool(k, t);
    const c = bw('Hips'); shotCam(c.clone().add(V(0.35, lerp(0.05, -0.05, k), lerp(2.3, 2.1, k))).add(hand(t, 0.6)), c.clone().add(V(0, lerp(0.05, -0.15, k), 0)), 44, 0);
    return { exposure: 1.1, bloom: 0.5, gfx: gfxBox(chip('HALF A LITRE OF BLOOD', '#d62839', '#fff', 42 * pop(t, 0.4)), 8) }; },
  // 2 her view of the room: the door greys out and sparkles
  (t, T) => { B(t, 'lab'); stand(t, { at: SPOTB, ry: -1.2, sway: 1 }); const k = smooth(t / T.dur); const ey = BRE.headPos().add(V(0, 0.02, 0));
    shotCam(ey.clone().add(V(Math.sin(t * 2) * 0.02, Math.sin(t * 1.4) * 0.015, 0)), W2(V(0.15, 1.45, -1.385), LO).add(V(0.2 * k, -0.15 * k, 0)), 56, 0.05 * Math.sin(t * 1.7)); BRE.root.visible = false;
    return { exposure: 1.15, gfx: vision(t, 0.45 + 0.3 * smooth(range(t, 0, 1.5))) + gfxBox(chip('EYES: LOW ON OXYGEN', '#fff', '#111', 40 * pop(t, 0.3)), 8) }; },
  // 3 pressure sensors in the neck light up and pulse
  (t, T) => { B(t, 'xr'); xb(t); vessels(1, 1.6, 0.7); sensors(t, true); const c = bw('Neck'); const k = smooth(t / T.dur);
    shotCam(c.clone().add(V(0.12, lerp(0.02, 0.0, k), lerp(0.55, 0.45, k))).add(hand(t, 0.4)), c.clone().add(V(0, 0.0, 0)), 40, 0);
    return { exposure: 1.1, bloom: 0.6, gfx: tag(c.clone().add(V(0, 0.1, 0.05)), 'PRESSURE SENSORS', '#ffd23f', '#111', 38, 0, -60) }; },
  // 4 the heart beats faster, the vessels squeeze
  (t, T) => { B(t, 'xr'); xb(t); const k = smooth(range(t, 0.2, 1.0)); const sq = 1 - 0.35 * k * (0.7 + 0.3 * Math.sin(t * 9)); vessels(sq, 1.6 * sq, 0.8); hearts(t, lerp(70, 150, k)); flow(t, 'up', 0.6 + 1.2 * k);
    const c = bw('Spine1'); shotCam(c.clone().add(V(0.22, 0.1, lerp(0.85, 0.7, k))).add(hand(t, 0.5)), c.clone().add(V(0, 0.08, 0)), 42, 0);
    return { exposure: 1.1, bloom: 0.6, gfx: gfxBox(chip('HEART: FASTER', '#d62839', '#fff', 46 * pop(t, 0.3)), 8) + (t > 1.0 ? gfxBox(chip('VESSELS SQUEEZE', '#fff', '#111', 38 * pop(t, 1.0)), 14) : '') }; },
  // 5 blood rushes back up to the head; the stars fade
  (t, T) => { B(t, 'xr'); xb(t); const k = smooth(range(t, 0.0, T.dur * 0.8)); vessels(1, 1.6 - 0.6 * k, 0.8 + 0.6 * k); flow(t, 'up', 2.2); hearts(t, 110);
    const c = bw('Spine2'); shotCam(c.clone().add(V(0.3, lerp(-0.05, 0.12, k), lerp(1.3, 1.0, k))).add(hand(t, 0.5)), c.clone().add(V(0, lerp(-0.05, 0.2, k), 0)), 44, 0);
    return { exposure: 1.1, bloom: 0.6, gfx: gfxBox(chip('BLOOD BACK UP', '#2f9a4a', '#fff', 46 * pop(t, 0.3)), 8) }; },
  // 6 a few seconds later she walks to the door; the delivery man holds out the pizza; she smiles (callback to the doorbell); held
  (t, T) => { B(t, 'lab'); const k = smooth(t / T.dur), w = smooth(range(t, 0, T.dur * 0.55));
    const at = W2(V(lerp(-0.4, -1.1, w), 0, lerp(0.2, 0.5, w)), LO); if (w < 0.98) stand(t, { at, ry: -1.35, clip: '02_01', from: 0.2, speed: 1, smile: 0.6 }); else stand(t, { at, ry: -1.45, clip: '56_07', from: 0.6, speed: 0.3, smile: 0.85, look: [0, 0.1] });
    const hp0 = W2(V(-1.9, 0, DOORZ), LO); place(HEN, t, hp0, Math.PI / 2, '56_07', 0.9, 0.3); HEN.setFace({ smile: 0.6, look: [0, 0], blink: blinkAt(t + 1, 3) });
    const fw = V(1, 0, 0); arm(HEN, 'r', fw.clone().add(V(0, -1.4, 0.15)), fw.clone().add(V(0, -0.05, -0.15)), 1); arm(HEN, 'l', fw.clone().add(V(0, -1.4, -0.15)), fw.clone().add(V(0, -0.05, 0.15)), 1);
    PIZ.visible = true; PIZ.position.copy(handW(HEN, 'r')).lerp(handW(HEN, 'l'), 0.5).add(V(0.08, 0.085, 0)); PIZ.rotation.set(0, 0, 0);
    const bh = BRE.headPos(); shotCam(W2(V(-2.08, 1.6, lerp(0.3, 0.25, k)), LO).add(hand(t, 1.5)), bh.clone().lerp(PIZ.position, 0.25).add(V(0, -0.08, 0)), 46, 0);
    return { exposure: 1.1, gfx: t > T.dur * 0.45 ? gfxBox(chip('PIZZA!', '#ffd23f', '#111', 64 * pop(t, T.dur * 0.45)), 8) : '' }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
