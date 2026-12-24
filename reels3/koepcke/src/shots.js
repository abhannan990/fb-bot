// "He Wrote a Whole Book With One Eyelid" (What If). Facts: Wikipedia (Jean-Dominique Bauby; The Diving Bell and the Butterfly), TIME 1997, Publishers Weekly 1997:
// editor-in-chief of French Elle, brainstem stroke 8 Dec 1995 at 43, locked-in syndrome, only the left eyelid moved; a helper read a frequency-ordered alphabet and he
// blinked at the right letter; ~200,000 blinks; book out March 1997, bestseller; he died 9 March 1997, days later. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
import { STLLoader } from 'three/addons/loaders/STLLoader.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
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
for (const n of ['desk_lamp_arm_01', 'binder_notebook', 'wooden_bookshelf_worn', 'WoodenChair_01', 'stationery_supplies'])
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
const SPLIT = /hippocamp|precentral|cerebellum|medulla|pons/i;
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
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">SHE FELL<br>TWO MILES?</div>`;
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


// ======================= KOEPCKE reel: she fell two miles and walked out of the jungle (Juliane Koepcke, 24 Dec 1971) =======================
const rm = new THREE.Group();
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
let girlSuit = null; BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) girlSuit = o.material; });
if (girlSuit) { girlSuit.map = null; girlSuit.color.setHex(0x3f7fd0); girlSuit.needsUpdate = true; }
// ---- airline seat row (3 seats, belts) ----
const ROW = new THREE.Group(); scene.add(ROW);
{ const fab = std(0x2e4a7a, { roughness: 0.85 }), frame = std(0x9aa4ab, { metalness: 0.6, roughness: 0.35 }), belt = std(0x3a3a3a, { roughness: 0.7 }), buck = std(0xc8ccd0, { metalness: 0.8, roughness: 0.25 });
  for (const x of [-0.58, 0, 0.58]) { const sg = new THREE.Group(); sg.position.x = x; ROW.add(sg);
    const cu = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.11, 0.48, 3, 0.04), fab); cu.position.set(0, 0.4, 0.2); sg.add(cu);
    const bk = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.7, 0.11, 3, 0.05), fab); bk.position.set(0, 0.82, -0.07); bk.rotation.x = -0.14; sg.add(bk);
    const hr = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.06, 0.1, 2, 0.02), std(0xe8e8e0, { roughness: 0.9 })); hr.position.set(0, 1.16, -0.12); hr.rotation.x = -0.14; sg.add(hr);
    if (x !== 0) { const bl = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.012, 0.05, 1, 0.005), belt); bl.position.set(0, 0.47, 0.28); sg.add(bl); } }
  for (const x of [-0.85, -0.29, 0.29, 0.85]) { const ar = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.06, 0.42, 2, 0.02), frame); ar.position.set(x, 0.6, 0.18); ROW.add(ar); }
  const rail = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.05, 0.05), frame); rail.position.set(0, 0.3, 0.2); ROW.add(rail);
  for (const x of [-0.7, 0.7]) for (const z of [0.0, 0.38]) { const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 8), frame); lg.position.set(x, 0.15, z); ROW.add(lg); }
  ROW.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } }); }
// her own lap belt (sits just above the thighs) + buckle
const BELT = new THREE.Mesh(new RoundedBoxGeometry(0.4, 0.014, 0.05, 1, 0.006), std(0x6a7078, { roughness: 0.6 })); BELT.userData.noClip = true; scene.add(BELT);
const BUCK = new THREE.Mesh(new RoundedBoxGeometry(0.07, 0.02, 0.05, 1, 0.006), std(0xc8ccd0, { metalness: 0.8, roughness: 0.25 })); BUCK.userData.noClip = true; scene.add(BUCK);
// seat her in the middle seat of the row (row local space), belt across her lap
function seated(t, look = [0, -0.05], o = {}) { BRE.root.visible = true; ROW.updateMatrixWorld(true);
  const p = ROW.localToWorld(V(0, 0, 0.24)); BRE.tick(t); BRE.root.position.copy(p); BRE.root.quaternion.copy(ROW.getWorldQuaternion(new THREE.Quaternion()));
  BRE.setPose({ clip: '13_04', from: 3.8, speed: 0.0001, seat: { ref: 4.0, y: 0.45 }, ...o }); BRE.root.updateMatrixWorld(true);
  const hips = BRE.B.Hips.getWorldPosition(V()), q = ROW.getWorldQuaternion(new THREE.Quaternion()); const up = V(0, 1, 0).applyQuaternion(q), fw = V(0, 0, 1).applyQuaternion(q);
  BELT.visible = BUCK.visible = true; BELT.position.copy(hips).addScaledVector(up, 0.07).addScaledVector(fw, 0.1); BELT.quaternion.copy(q); BUCK.position.copy(BELT.position).addScaledVector(fw, 0.028); BUCK.quaternion.copy(q);
  BRE.setFace({ blink: o.blink ?? blinkAt(t + 0.5, 2.6), look, brow: o.brow ?? 0.2, smile: o.smile ?? 0 }); }

// ---- SKY world (storm clouds, falling) ----
const SO = V(300, 0, 0); const sk = new THREE.Group(); sk.position.copy(SO); scene.add(sk);
skyDome(sk, '#3d4a63', '#8a9ab3', '#c9d3df');
sk.add(new THREE.HemisphereLight(0xdfe8ff, 0x55606f, 2.0)); { const d = new THREE.DirectionalLight(0xfff2e0, 2.2); d.position.set(2, 5, 3); sk.add(d); }
const CLOUDS = []; { const cm = new THREE.MeshStandardMaterial({ color: 0xf2f4f8, roughness: 1, transparent: true, opacity: 0.92 }), cm2 = new THREE.MeshStandardMaterial({ color: 0xb8c0cc, roughness: 1, transparent: true, opacity: 0.9 });
  for (let i = 0; i < 26; i++) { const g = new THREE.Group(); for (let k = 0; k < 9; k++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), k % 3 ? cm : cm2); m.position.set((rnd(i * 9 + k) - 0.5) * 3.2, (rnd(i * 5 + k * 3) - 0.5) * 1.0, (rnd(i * 7 + k * 2) - 0.5) * 2.0); m.scale.set(1, 0.6, 1).multiplyScalar(0.9 + rnd(i + k * 11) * 1.1); m.userData.noClip = true; g.add(m); }
    const a = rnd(i * 3.3) * Math.PI * 2, r = 3 + rnd(i * 1.7) * 7; g.userData = { x: Math.cos(a) * r, z: Math.sin(a) * r - 2, y0: i * 1.6 }; g.scale.setScalar(1.4); sk.add(g); CLOUDS.push(g); } }
// fall: clouds rush upward past the camera (k = metres fallen)
function clouds(fall) { CLOUDS.forEach(g => { const y = ((g.userData.y0 + fall) % 42) - 21; g.position.set(g.userData.x, y, g.userData.z); }); }
const STREAK = []; { const m = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, toneMapped: false, depthWrite: false, fog: false });
  for (let i = 0; i < 70; i++) { const s2 = new THREE.Mesh(new THREE.BoxGeometry(0.008, 1.2, 0.008), m); s2.userData = { noClip: true, x: (rnd(i * 4.1) < 0.5 ? -1 : 1) * (0.8 + rnd(i * 5.1) * 1.6), z: -0.6 - rnd(i * 2.9) * 2.5, y0: rnd(i * 7.7) * 8 }; sk.add(s2); STREAK.push(s2); } }
function streaks(on, fall) { STREAK.forEach(s2 => { s2.visible = on; s2.position.set(s2.userData.x, ((s2.userData.y0 + fall * 1.6) % 8) - 4, s2.userData.z); }); }
// lightning bolt (jagged line of thin boxes) + flash light
const BOLT = new THREE.Group(); scene.add(BOLT); BOLT.visible = false;
{ const bm = new THREE.MeshBasicMaterial({ color: 0xf4f8ff, toneMapped: false }); let p = V(0, 0, 0); for (let i = 0; i < 12; i++) { const q2 = p.clone().add(V((rnd(i * 3.1) - 0.5) * 0.9, -0.7, (rnd(i * 1.3) - 0.5) * 0.3)); const d = q2.clone().sub(p); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, d.length(), 6), bm); m.position.copy(p).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.userData.noClip = true; BOLT.add(m); p = q2; } }
const FLASHL = new THREE.PointLight(0xdfe8ff, 0, 40); scene.add(FLASHL);

// ---- PLANE world (four-propeller airliner over the rainforest) ----
const PO = V(420, 0, 0); const pl = new THREE.Group(); pl.position.copy(PO); scene.add(pl);
skyDome(pl, '#4a5a78', '#9fb0c6', '#d8dfe6').scale.setScalar(6);
pl.add(new THREE.HemisphereLight(0xe6eeff, 0x3f5a3a, 2.0)); { const d = new THREE.DirectionalLight(0xfff0dc, 2.4); d.position.set(-3, 6, 4); pl.add(d); }
const CANOPY = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 }), 900);
{ const m4 = new THREE.Matrix4(), col = new THREE.Color(); for (let i = 0; i < 900; i++) { const x = (rnd(i * 1.37) - 0.5) * 160, z = -rnd(i * 2.71) * 160 + 40, s3 = 3 + rnd(i * 5.3) * 4; m4.compose(V(x, -32 + rnd(i) * 2, z), new THREE.Quaternion(), V(s3 * 0.6, s3 * 0.4, s3 * 0.6)); CANOPY.setMatrixAt(i, m4); col.setHSL(0.28 + rnd(i * 3.9) * 0.07, 0.55, 0.22 + rnd(i * 8.1) * 0.12); CANOPY.setColorAt(i, col); }
  CANOPY.userData.noClip = true; const [fc, fx] = canvas(1024, 1024); fx.fillStyle = '#1f4a26'; fx.fillRect(0, 0, 1024, 1024); for (let i = 0; i < 2600; i++) { fx.fillStyle = `hsl(${100 + rnd(i) * 30},${40 + rnd(i * 2) * 25}%,${16 + rnd(i * 3) * 18}%)`; fx.beginPath(); fx.arc(rnd(i * 5) * 1024, rnd(i * 7) * 1024, 6 + rnd(i * 11) * 16, 0, 7); fx.fill(); }
  const ft = tx(fc); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(10, 10); const gr = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshStandardMaterial({ map: ft, roughness: 1 })); ft.repeat.set(30, 30); gr.rotation.x = -Math.PI / 2; gr.position.y = -22; pl.add(gr);
  const riv = new THREE.Mesh(new THREE.PlaneGeometry(6, 400), std(0x8a7a52, { roughness: 0.3 })); riv.rotation.x = -Math.PI / 2; riv.rotation.z = 0.3; riv.position.set(25, -21.9, -60); pl.add(riv); }
const PLANE = new THREE.Group(); pl.add(PLANE); const PF = new THREE.Group(), PB = new THREE.Group(); PLANE.add(PF, PB); const PROPS = [];
{ const wh = std(0xf4f4f0, { roughness: 0.4, metalness: 0.2 }), bl = std(0x1f4f9a, { roughness: 0.45 }), gy = std(0x8e959c, { metalness: 0.6, roughness: 0.35 }), win = new THREE.MeshBasicMaterial({ color: 0x1b2430 });
  const half = (grp, z0, z1, front) => { const len = z1 - z0; const body = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 1.4, len, 28), wh); body.rotation.x = Math.PI / 2; body.position.z = (z0 + z1) / 2; grp.add(body);
    const str = new THREE.Mesh(new THREE.CylinderGeometry(1.415, 1.415, len, 28, 1, true, Math.PI * 0.35, Math.PI * 0.3), bl); str.rotation.x = Math.PI / 2; str.rotation.z = -Math.PI / 2; str.position.z = body.position.z; grp.add(str);
    for (let z = z0 + 0.6; z < z1 - 0.3; z += 0.85) for (const sx of [-1, 1]) { const w = new THREE.Mesh(new THREE.CircleGeometry(0.17, 14), win); w.position.set(sx * 1.405, 0.35, z); w.rotation.y = sx * Math.PI / 2; grp.add(w); }
    if (front) { const nose = new THREE.Mesh(new THREE.SphereGeometry(1.4, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), wh); nose.rotation.x = Math.PI / 2; nose.scale.set(1, 1.7, 1); nose.position.z = z1; grp.add(nose);
      const ck = new THREE.Mesh(new THREE.SphereGeometry(0.75, 16, 10, 0, Math.PI * 2, 0, Math.PI / 3), win); ck.position.set(0, 0.55, z1 + 1.2); ck.rotation.x = 0.9; grp.add(ck); }
    else { const tail = new THREE.Mesh(new THREE.ConeGeometry(1.4, 4, 28), wh); tail.rotation.x = -Math.PI / 2; tail.position.z = z0 - 2; grp.add(tail); const fin = new THREE.Mesh(new RoundedBoxGeometry(0.15, 2.4, 2.2, 2, 0.06), bl); fin.position.set(0, 2.0, z0 - 2.6); fin.rotation.x = -0.35; grp.add(fin);
      const hs2 = new THREE.Mesh(new RoundedBoxGeometry(6, 0.1, 1.2, 2, 0.04), wh); hs2.position.set(0, 0.4, z0 - 3.2); grp.add(hs2); } };
  half(PF, 0, 9, true); half(PB, -9, 0, false);
  const wing = new THREE.Mesh(new RoundedBoxGeometry(26, 0.25, 3.2, 2, 0.1), wh); wing.position.set(0, -0.5, 2.5); PF.add(wing);
  for (const x of [-8.5, -4.2, 4.2, 8.5]) { const nac = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.55, 3.2, 16), gy); nac.rotation.x = Math.PI / 2; nac.position.set(x, -0.45, 4.0); PF.add(nac);
    const pr = new THREE.Group(); pr.position.set(x, -0.45, 5.7); PF.add(pr); for (let k = 0; k < 4; k++) { const bl2 = new THREE.Mesh(new RoundedBoxGeometry(0.22, 1.9, 0.05, 1, 0.02), std(0x222222)); bl2.rotation.z = k * Math.PI / 2; pr.add(bl2); } PROPS.push(pr); }
  PLANE.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
const FIRE = []; { const fm = new THREE.MeshBasicMaterial({ color: 0xffa030, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }); for (let i = 0; i < 30; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.4, 1), fm); m.userData.noClip = true; m.visible = false; pl.add(m); FIRE.push(m); } }
const DEB = []; { const dm = std(0xd8d8d0, { metalness: 0.4 }); for (let i = 0; i < 24; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.4 + rnd(i) * 0.6, 0.05, 0.3 + rnd(i * 2) * 0.5), dm); m.userData = { noClip: true, v: V((rnd(i * 3) - 0.5) * 8, (rnd(i * 5) - 0.3) * 5, (rnd(i * 7) - 0.5) * 6), r: V(rnd(i * 11), rnd(i * 13), rnd(i * 17)).multiplyScalar(6) }; m.visible = false; pl.add(m); DEB.push(m); } }
function planeAt(t, split = 0) { PLANE.position.set(0, 0, 0); PROPS.forEach(p => p.rotation.z = t * 40); PF.position.set(0, -split * 0.5, split * 3); PF.rotation.set(split * 0.35, 0, split * 0.25); PB.position.set(0, -split * 1.2, -split * 3); PB.rotation.set(-split * 0.5, 0, -split * 0.3);
  FIRE.forEach((f, i) => { f.visible = split > 0; if (!f.visible) return; const u = (i / FIRE.length); f.position.set((rnd(i * 3.3) - 0.5) * 2.4 * split, -split * 0.8 + (rnd(i * 2.1) - 0.5) * 1.5, (u - 0.5) * 6 * split); f.scale.setScalar((0.6 + rnd(i * 5 + Math.floor(t * 12)) * 0.9) * Math.min(1, split * 2)); });
  DEB.forEach(d => { d.visible = split > 0; if (!d.visible) return; d.position.copy(d.userData.v).multiplyScalar(split); d.rotation.set(d.userData.r.x * split, d.userData.r.y * split, d.userData.r.z * split); }); }

// ---- JUNGLE world (Poly Haven CC0 trees/ferns/shrubs, stream, light shafts) ----
const JO = V(500, 0, 0); const jg = new THREE.Group(); jg.position.copy(JO); scene.add(jg);
const JM = {}; for (const n of ['island_tree_02', 'fern_02', 'shrub_01', 'shrub_03', 'dead_tree_trunk', 'root_cluster_01']) JM[n] = (await gl.loadAsync(`./jungle/${n}/${n}.gltf`)).scene;
const jprop = (n, pos, ry, s) => { const o = JM[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s); o.traverse(m => { if (m.isMesh) { m.castShadow = n !== 'island_tree_02'; m.receiveShadow = true; m.userData.noClip = true; if (m.material) { m.material.alphaTest = Math.max(m.material.alphaTest || 0, 0.4); } } }); jg.add(o); return o; };
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#cfe8c0'); g.addColorStop(0.6, '#7fae74'); g.addColorStop(1, '#3d6a3f'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  jg.add(new THREE.Mesh(new THREE.SphereGeometry(28, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false, fog: false })));
  const gt = tex('./assets/ph/tex/muddy_tracks/Diffuse.jpg', 8, true); const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: gt, color: 0x8a8a6a, roughness: 0.95 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; jg.add(fl);
  const sun = new THREE.DirectionalLight(0xfff0c8, 2.6); sun.position.set(3, 10, 4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 }); jg.add(sun, sun.target);
  jg.add(new THREE.HemisphereLight(0xe8ffd8, 0x4a5a30, 1.6)); }
// trees along both banks of a stream that runs along -z
const TREES = [[-3.2, -2, 0.3, 1], [3.4, -4, 2.1, 1.1], [-3.8, -8, 4.0, 1.2], [3.0, -11, 5.2, 1], [-2.6, 3.5, 1.2, 0.9]];
{ const tb = new THREE.Box3().setFromObject(JM.island_tree_02); const th = tb.max.y - tb.min.y; for (const [x, z, ry, k] of TREES) jprop('island_tree_02', [x, 0, z], ry, 11 * k / th); }
for (let i = 0; i < 26; i++) { const side = i % 2 ? 1 : -1; const z = 4 - i * 0.65; const x = side * (1.25 + rnd(i * 3.7) * 1.8); jprop(i % 3 ? 'fern_02' : (i % 2 ? 'shrub_01' : 'shrub_03'), [x, 0, z], rnd(i) * 6, i % 3 ? 1.6 + rnd(i * 2) : 2.2); }
jprop('root_cluster_01', [-1.9, 0, -5.5], 0.8, 0.9); jprop('dead_tree_trunk', [1.6, 0, 1.2], 2.2, 1.3);
// stream: animated canvas water strip, 1.6 m wide
const WC = canvas(256, 1024); const WT = tx(WC[0]); WT.wrapS = WT.wrapT = THREE.RepeatWrapping; WT.repeat.set(1, 6);
{ const x = WC[1]; x.fillStyle = '#6f8a74'; x.fillRect(0, 0, 256, 1024); for (let i = 0; i < 120; i++) { x.strokeStyle = `rgba(230,245,235,${0.15 + rnd(i) * 0.35})`; x.lineWidth = 2 + rnd(i * 3) * 3; x.beginPath(); const y = rnd(i * 7) * 1024, xx = rnd(i * 5) * 256; x.moveTo(xx, y); x.quadraticCurveTo(xx + 12, y + 20, xx + 4, y + 50); x.stroke(); } WT.needsUpdate = true; }
const WATER = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 40), new THREE.MeshStandardMaterial({ map: WT, color: 0xbad0c0, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.88 })); WATER.rotation.x = -Math.PI / 2; WATER.position.set(0, 0.32, -10); WATER.userData.noClip = true; WATER.renderOrder = 3; jg.add(WATER);
{ const bed = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 40), std(0x4a4530, { roughness: 1 })); bed.rotation.x = -Math.PI / 2; bed.position.set(0, 0.01, -10); jg.add(bed); }
// light shafts
const SHAFT = []; { const sm = new THREE.MeshBasicMaterial({ color: 0xfff6d0, transparent: true, opacity: 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.6, 12, 12, 1, true), sm); m.position.set((rnd(i * 3) - 0.5) * 6, 6, -2 - i * 2); m.rotation.z = 0.25; m.userData.noClip = true; jg.add(m); SHAFT.push(m); } }
// flying leaves when the seat row crashes through the canopy
const LEAF = []; { const lm = new THREE.MeshStandardMaterial({ color: 0x3f8a3a, side: THREE.DoubleSide, roughness: 0.8 }); for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.CircleGeometry(0.08, 6), lm); m.scale.y = 0.45; m.userData = { noClip: true, v: V((rnd(i) - 0.5) * 3, rnd(i * 2) * 2.5, (rnd(i * 3) - 0.5) * 3) }; m.visible = false; jg.add(m); LEAF.push(m); } }
function leaves(c, k) { LEAF.forEach((m, i) => { m.visible = k > 0 && k < 1; if (!m.visible) return; m.position.copy(c).addScaledVector(m.userData.v, k).add(V(0, -2 * k * k, 0)); m.rotation.set(k * 9 + i, k * 7, i); }); }
// wooden hut with a leaf roof on the bank, far downstream
const HUT = new THREE.Group(); jg.add(HUT); HUT.position.set(-1.9, 0, -14);
{ const wood = pbr('rough_pine_door', 1, { roughness: 0.9 }); for (const [x, z, w, d] of [[0, -1, 2.4, 0.08], [-1.2, 0, 0.08, 2], [1.2, 0, 0.08, 2]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 1.6, d), wood); m.position.set(x, 0.8, z); HUT.add(m); }
  for (const [x, z] of [[-1.2, 1], [1.2, 1], [-1.2, -1], [1.2, -1]]) { const p2 = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.8, 8), wood); p2.position.set(x, 0.9, z); HUT.add(p2); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(2.1, 1.2, 4), std(0x9a8a4a, { roughness: 1 })); roof.position.y = 2.2; roof.rotation.y = Math.PI / 4; HUT.add(roof); HUT.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } }); }
const STREAM = (z) => W2(V(0, 0, z), JO);

function B(t, w) { base(t, w); for (const [g, n] of [[sk, 'sk'], [pl, 'pl'], [jg, 'jg']]) g.visible = w === n; ROW.visible = BELT.visible = BUCK.visible = false; BOLT.visible = false; FLASHL.intensity = 0; streaks(false, 0); leaves(V(), 0); scene.fog = null; HUT.visible = true; BURST2.visible = false; ARROWS.forEach(a => a.visible = false); }
function walkAlong(t, z0, speed, clip = '02_01') { const z = z0 - t * speed; BRE.root.visible = true; BRE.tick(t); BRE.root.position.copy(STREAM(z)).add(V(0.05, 0, 0)); BRE.root.quaternion.setFromEuler(new THREE.Euler(0, Math.PI, 0)); BRE.setPose({ clip, from: 0.5, speed: 1 }); BRE.root.updateMatrixWorld(true); return z; }
const dayChip = (d) => `<div style="position:absolute;right:30px;top:24%;font:900 54px Montserrat,Cap,sans-serif;color:#fff;background:#1f7a4a;padding:8px 22px;border-radius:16px;box-shadow:0 8px 24px rgba(0,0,0,.35)">DAY ${d}</div>`;

const FN = [
  // 0 HOOK: she falls through storm clouds still buckled into her row of seats, tumbling slowly; clouds rush up past the camera
  (t, T) => { B(t, 'sk'); ROW.visible = true; ROW.position.copy(SO).add(V(0, 0, 0)); ROW.rotation.set(0.2 * Math.sin(t * 0.9) - 0.15, 0.25 + 0.2 * Math.sin(t * 0.5), 0.18 * Math.sin(t * 1.3)); seated(t, [0.25, 0.55], { brow: 0.8, blink: 0, head: [0.7, 0.15, 0], neck: [0.5, 0, 0] });
    scene.fog = new THREE.Fog(0xaab6c6, 4, 24); clouds(t * 9); streaks(true, t * 9); const c = ROW.localToWorld(V(0, 0.8, 0.25)); const hp0 = BRE.headPos(); shotCam(hp0.clone().add(V(0.8, 1.0, 1.55)).add(hand(t, 3)), hp0.clone().add(V(0, -0.7, -0.2)), 50, 0.05 * Math.sin(t));
    return { exposure: 1.05, bloom: 0.3, gfx: Q(t) }; },
  // 1 Christmas Eve 1971, flying over the Amazon: the four-propeller airliner over endless green rainforest, camera tracking alongside
  (t, T) => { B(t, 'pl'); scene.fog = new THREE.Fog(0xc4cfda, 30, 160); planeAt(t, 0); PLANE.position.set(0, 0, t * 0.6); const c = W2(V(0, 0, t * 0.6), PO); shotCam(c.clone().add(V(lerp(30, 26, smooth(t / T.dur)), 9, 22)).add(hand(t, 3)), c.clone().add(V(0, -7.0, 1)), 50, 0.02);
    return { exposure: 1.05, gfx: gfxBox(chip('JULIANE KOEPCKE, 17', '#ffd23f', '#111', 46 * pop(t, 0.2)) + '<br><br>' + chip('CHRISTMAS EVE 1971', '#fff', '#111', 42 * pop(t, 0.5)), 8) }; },
  // 2 lightning hits the plane and it breaks apart in the air: bolt + white flash, then the fuselage splits with fire and debris
  (t, T) => { B(t, 'pl'); scene.fog = new THREE.Fog(0xc4cfda, 30, 160); const hit = 0.45; const sp = smooth(range(t, hit + 0.2, 1.6)); planeAt(t, sp); const c = W2(V(0, 0, 0), PO);
    BOLT.visible = t > hit && t < hit + 0.35 && (Math.floor(t * 20) % 2 === 0); BOLT.position.copy(c).add(V(-6, 9, 2.5)); FLASHL.position.copy(c).add(V(-4, 4, 3)); FLASHL.intensity = t > hit && t < hit + 0.4 ? 400 : 0;
    shotCam(c.clone().add(V(22, 5, 20)).add(hand(t, t > hit ? 8 : 2)), c.clone().add(V(0, -2.5, 0)), 50, 0.0);
    return { exposure: t > hit && t < hit + 0.15 ? 1.8 : 1.05, bloom: 0.5, gfx: t > hit ? gfxBox(chip('LIGHTNING', '#fff', '#111', 58 * pop(t, hit)), 8) : '' }; },
  // 3 her row of seats falls into the rainforest; the trees break her fall: looking up from the forest floor, the row crashes down through the leaves
  (t, T) => { B(t, 'jg'); ROW.visible = true; const k = smooth(range(t, 0, T.dur * 0.75)); const y = lerp(13, 0.0, k); ROW.position.copy(JO).add(V(0.2, y, 1.0)); ROW.rotation.set((1 - k) * 0.8, 0.5 + (1 - k) * 1.5, (1 - k) * 0.6); seated(t, [0, 0.2], { blink: 1, brow: 0 });
    leaves(JO.clone().add(V(0.2, 7.5, 1.0)), range(t, T.dur * 0.25, 1.6)); const c = W2(V(0.2, 0.9, 1.0), JO); shotCam(c.clone().add(V(2.6, 0.2, 4.6)).add(hand(t, 2)), c.clone().add(V(0, lerp(4.5, 0.2, smooth(range(t, 0.3, T.dur * 0.6))), 0)), 52, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('TREES BROKE HER FALL', '#2f9a4a', '#fff', 36 * pop(t, T.dur * 0.6 > t ? 99 : T.dur * 0.6)), 8) }; },
  // 4 she wakes up alone, broken collarbone: her row lies on the forest floor, she opens her eyes and looks around; a red glow pulses at her right collarbone
  (t, T) => { B(t, 'jg'); ROW.visible = true; ROW.position.copy(JO).add(V(0.2, 0, 1.0)); ROW.rotation.set(0, 0.5, 0); const wake = smooth(range(t, 0.2, 0.6)); seated(t, [lerp(0, 0.5 * Math.sin(t * 1.4), wake), -0.05], { blink: 1 - wake, brow: 0.5, head: [0, 0.25 * Math.sin(t * 1.4) * wake, 0] });
    const hp = BRE.headPos(); const sh = BRE.B.RightShoulder ? BRE.B.RightShoulder.getWorldPosition(V()) : BRE.B.RightArm.getWorldPosition(V()); BURST2.visible = false; BURST2.position.copy(sh).add(V(0, 0.02, 0.06).applyQuaternion(BRE.root.quaternion)); BURST2.material.opacity = 0.35 + 0.25 * Math.sin(t * 8);
    const fw = V(0, 0, 1).applyQuaternion(BRE.root.quaternion); shotCam(hp.clone().addScaledVector(fw, 1.25).add(V(0.25, -0.12, 0)).add(hand(t, 1)), hp.clone().add(V(0, -0.22, 0)), 40, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('ALONE', '#fff', '#111', 58 * pop(t, 0.2)) + (t > 1.0 ? '<br><br>' + chip('BROKEN COLLARBONE', '#d62839', '#fff', 46 * pop(t, 1.0)) : ''), 8) }; },
  // 5 her father's rule: find water, follow it downstream: she stands at the stream bank; arrows slide along the water
  (t, T) => { B(t, 'jg'); place(BRE, t, STREAM(2.2).add(V(-0.95, 0, 0)), Math.PI - 0.4, '56_07', 0.8, 0.35); BRE.setFace({ blink: blinkAt(t + 0.3, 2.4), brow: 0.2, look: [0.3, -0.2] });
    ARROWS.forEach((a, i) => { a.visible = t > T.dur * 0.4; a.position.copy(STREAM(1.0 - ((t * 1.2 + i * 1.3) % 6))).add(V(0, 0.34, 0)); });
    HUT.visible = false; const c = STREAM(2.2); shotCam(c.clone().add(V(1.0, 1.65, 3.1)).add(hand(t, 1)), c.clone().add(V(-0.75, 0.85, -0.6)), 48, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('FIND WATER', '#2f8fd6', '#fff', 56 * pop(t, 0.2)) + (t > T.dur * 0.4 ? '<br><br>' + chip('FOLLOW IT DOWNSTREAM', '#fff', '#111', 44 * pop(t, T.dur * 0.4)) : ''), 8) }; },
  // 6 eleven days wading through streams until she finds a hut: she wades away from the camera down the stream, the day counter climbs, the hut comes into view
  (t, T) => { B(t, 'jg'); const z = walkAlong(t, 0.5, 0.75); const d = Math.min(11, 1 + Math.floor(t / T.dur * 11.5)); const c = STREAM(z);
    shotCam(c.clone().add(V(0.9, 1.5, 3.2)).add(hand(t, 1)), c.clone().add(V(-0.3, 0.6, -3.5)), 48, 0.0);
    return { exposure: 1.1, gfx: dayChip(d) + (t > T.dur * 0.6 ? gfxBox(chip('A HUT!', '#ffd23f', '#111', 56 * pop(t, T.dur * 0.6)), 8) : '') }; },
  // 7 the only survivor; years later she came back to protect that jungle: she stands on the bank, then the camera rises up through the canopy into the sky (callback to the fall), held ~2 s
  (t, T) => { B(t, 'jg'); place(BRE, t, STREAM(-1.0).add(V(0.75, 0, 0)), -0.4, '56_07', 1.2, 0.35); BRE.setFace({ blink: blinkAt(t + 0.7, 2.6), smile: 0.35, look: [0, 0.1] });
    const k = smooth(range(t, 1.2, T.dur - 1.0)); const c = STREAM(-1.0).add(V(0.95, 1.4, 0)); shotCam(c.clone().add(V(lerp(0.5, -0.2, k), lerp(0.0, 2.6, k), lerp(2.2, 6.5, k))).add(hand(t, 1)), c.clone().add(V(-0.5 * k, lerp(0, -0.6, k), lerp(0, -3.0, k))), lerp(42, 50, k), 0.0);
    return { exposure: 1.1, gfx: t > T.dur * 0.38 ? gfxBox(chip('NOW SHE PROTECTS IT', '#2f9a4a', '#fff', 46 * pop(t, T.dur * 0.38)), 8) : gfxBox(chip('THE ONLY SURVIVOR', '#ffd23f', '#111', 50 * pop(t, 0.1)), 8) }; },
];
const BURST2 = new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 12), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); BURST2.userData.noClip = true; BURST2.renderOrder = 12; BURST2.visible = false; scene.add(BURST2);
const ARROWS = []; { const am = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0.85 }); for (let i = 0; i < 5; i++) { const sh = new THREE.Shape(); sh.moveTo(-0.12, 0.1); sh.lineTo(0, -0.12); sh.lineTo(0.12, 0.1); sh.lineTo(0, 0.02); sh.closePath(); const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), am); m.rotation.x = -Math.PI / 2; m.scale.setScalar(2.4); m.userData.noClip = true; m.visible = false; m.renderOrder = 9; scene.add(m); ARROWS.push(m); } }
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
