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
const WANT = ['13_04'];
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
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">HEART STOPPED<br>2 HOURS?</div>`;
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

// ======================= PULSE reel: Craig Lewis (2011), whole heart replaced by two spinning pumps =======================
// heart monitor on a stand beside his chair: canvas screen, flat green trace sweeping
const MON = new THREE.Group(); hs.add(MON); MON.position.set(0.5, -0.3, -0.15); MON.rotation.y = -0.3; MON.scale.setScalar(1.3);
const [monC, monX] = canvas(512, 384); const monT = tx(monC);
{ const steel = std(0x9aa4aa, { metalness: 0.5, roughness: 0.4 }); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1.1, 10), steel); pole.position.y = 0.55; MON.add(pole);
  const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.04, 20), std(0x40484e)); foot.position.y = 0.02; MON.add(foot);
  const box = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.36, 0.1, 3, 0.02), std(0x2a2f35, { roughness: 0.5 })); box.position.y = 1.25; MON.add(box);
  const scr2 = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.3), new THREE.MeshBasicMaterial({ map: monT, toneMapped: false })); scr2.position.set(0, 1.25, 0.051); MON.add(scr2);
  MON.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
const MONS = () => MON.localToWorld(V(0, 1.25, 0.05)); const MONN = () => V(Math.sin(-0.3), 0, Math.cos(-0.3));
function monitor(t, label = 'BPM', val = '0') { const x = monX; x.fillStyle = '#04110a'; x.fillRect(0, 0, 512, 384); x.strokeStyle = 'rgba(60,255,140,0.12)'; x.lineWidth = 1;
  for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 384); x.stroke(); } for (let i = 0; i < 384; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); }
  const sweep = (t * 160) % 512; x.strokeStyle = '#3cff8c'; x.lineWidth = 5; x.shadowColor = '#3cff8c'; x.shadowBlur = 12; x.beginPath();
  for (let i = 0; i <= sweep; i += 4) { const y = 230 + Math.sin(i * 0.9 + t * 30) * 1.2; i ? x.lineTo(i, y) : x.moveTo(i, y); } x.stroke();
  x.fillStyle = '#3cff8c'; x.beginPath(); x.arc(sweep, 230, 7, 0, 6.3); x.fill(); x.shadowBlur = 0;
  x.font = `900 40px ${FONT}`; x.textAlign = 'left'; x.fillText('HR', 24, 60); x.font = `900 96px ${FONT}`; x.textAlign = 'right'; x.fillText(val, 488, 100); x.font = `900 30px ${FONT}`; x.fillText(label, 488, 140); monT.needsUpdate = true; }

// ======================= FROZEN reel: Anna Bagenholm (1999), 80 min under ice, 13.7 C, heart stopped ~2 h 35 min =======================
let annaSuit = null, annaShoe = null; BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) annaSuit = o.material; });
const outfit = (c) => { annaSuit.color.setHex(c); annaSuit.needsUpdate = true; };
function monitor2(t, mode, val, label) { const x = monX; x.fillStyle = '#04110a'; x.fillRect(0, 0, 512, 384); x.strokeStyle = 'rgba(60,255,140,0.12)'; x.lineWidth = 1;
  for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 384); x.stroke(); } for (let i = 0; i < 384; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); }
  const sweep = (t * 160) % 512; x.strokeStyle = '#3cff8c'; x.lineWidth = 5; x.shadowColor = '#3cff8c'; x.shadowBlur = 12; x.beginPath();
  const ekg = (i) => { if (mode !== 'beat') return 0; const p = ((i + 40) % 128) / 128; return p > 0.42 && p < 0.46 ? -110 * Math.sin((p - 0.42) / 0.04 * Math.PI) : p > 0.46 && p < 0.49 ? 40 * Math.sin((p - 0.46) / 0.03 * Math.PI) : p > 0.6 && p < 0.7 ? -18 * Math.sin((p - 0.6) / 0.1 * Math.PI) : 0; };
  for (let i = 0; i <= sweep; i += 2) { const y = 230 + ekg(i) + Math.sin(i * 0.9 + t * 30) * 1.2; i ? x.lineTo(i, y) : x.moveTo(i, y); } x.stroke();
  x.fillStyle = '#3cff8c'; x.beginPath(); x.arc(sweep, 230 + ekg(sweep), 7, 0, 6.3); x.fill(); x.shadowBlur = 0;
  x.font = `900 40px ${FONT}`; x.textAlign = 'left'; x.fillText('HR', 24, 60); x.font = `900 96px ${FONT}`; x.textAlign = 'right'; x.fillText(val, 488, 100); x.font = `900 30px ${FONT}`; x.fillText(label, 488, 140); monT.needsUpdate = true; }

// ---- snowy mountain slope (Narvik, Norway): snow ground, peaks, pines, falling snow ----
const SO = V(200, 0, 0); const sn = new THREE.Group(); sn.position.copy(SO); scene.add(sn);
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#6fa8dc'); g.addColorStop(0.6, '#cfe6f7'); g.addColorStop(1, '#f4f8fb'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  sn.add(new THREE.Mesh(new THREE.SphereGeometry(60, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  const snowM = std(0xf6f9fc, { roughness: 0.95 }); const gr = new THREE.Mesh(new THREE.PlaneGeometry(80, 80, 60, 60), snowM); const p = gr.geometry.attributes.position;
  for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i); p.setZ(i, 0.15 * Math.sin(X * 0.7) * Math.cos(Y * 0.5) ); } gr.geometry.computeVertexNormals(); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; sn.add(gr);
  const rockM = std(0x7d8590, { roughness: 0.9 }), capM = std(0xffffff, { roughness: 0.8 });
  for (const [x2, z, h, r] of [[-14, -30, 16, 12], [6, -36, 22, 15], [24, -28, 14, 10], [-30, -24, 12, 10], [38, -34, 18, 12]]) { const m = new THREE.Mesh(new THREE.ConeGeometry(r, h, 7), rockM); m.position.set(x2, h / 2 - 1, z); sn.add(m); const cap = new THREE.Mesh(new THREE.ConeGeometry(r * 0.45, h * 0.45, 7), capM); cap.position.set(x2, h - 1 - h * 0.225 + 0.05, z); sn.add(cap); }
  const pineM = std(0x1f4d3a, { roughness: 0.9 }); for (let i = 0; i < 26; i++) { let x2 = -12 + (i * 37 % 24); const z = -4 - (i * 53 % 14); if (Math.abs(x2) < 3.5) x2 += x2 < 0 ? -4 : 4; const t2 = new THREE.Group(); for (let k = 0; k < 3; k++) { const c2 = new THREE.Mesh(new THREE.ConeGeometry(0.7 - k * 0.18, 1.1, 8), pineM); c2.position.y = 0.8 + k * 0.6; t2.add(c2); } t2.position.set(x2, 0, z); t2.scale.setScalar(0.8 + (i % 3) * 0.3); t2.traverse(o => { if (o.isMesh) o.castShadow = true; }); sn.add(t2); }
  const sun = new THREE.DirectionalLight(0xfff4e6, 2.6); sun.position.set(4, 8, 5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); sn.add(sun, sun.target);
  sn.add(new THREE.HemisphereLight(0xdcecff, 0xb0b8c0, 1.6)); }
const FLAKES = []; { const fm = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0.9 }); for (let i = 0; i < 160; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.012, 6, 4), fm); m.userData = { noClip: true, x: (rnd2(i) - 0.5) * 6, z: (rnd2(i + 9) - 0.5) * 6, ph: rnd2(i + 3) }; scene.add(m); FLAKES.push(m); } }
function rnd2(x) { const v = Math.sin(x * 12.9898) * 43758.5453; return v - Math.floor(v); }
function snow(t, on, base0) { FLAKES.forEach(m => { m.visible = on; if (!on) return; const u = (t * 0.25 + m.userData.ph) % 1; m.position.set(base0.x + m.userData.x + 0.2 * Math.sin(t + m.userData.ph * 9), base0.y + 3.2 - u * 3.4, base0.z + m.userData.z); }); }
// skis: two long boards that follow her feet
const SKIS = new THREE.Group(); scene.add(SKIS); const skiM = std(0xe63946, { roughness: 0.4 });
const SKI = [0, 1].map(() => { const m = new THREE.Mesh(new RoundedBoxGeometry(0.09, 0.025, 1.6, 2, 0.01), skiM); m.castShadow = true; m.userData.noClip = true; SKIS.add(m); return m; });
function skis(P, on, inv = false) { SKIS.visible = on; if (!on) return; P.root.updateMatrixWorld(true); ['LeftFoot', 'RightFoot'].forEach((n, i) => { const f = P.B[n].getWorldPosition(V()); const toe = P.B[n.replace('Foot', 'ToeBase')].getWorldPosition(V());
  const dir = toe.clone().sub(f); if (!inv) dir.y = 0; if (dir.lengthSq() < 1e-6) dir.set(0, 0, 1); dir.normalize(); SKI[i].position.copy(f).add(V(0, inv ? 0.07 : -0.07, 0)).addScaledVector(dir, inv ? 0.05 : 0.1); SKI[i].quaternion.setFromUnitVectors(V(0, 0, 1), dir); }); }

// ---- ice cutaway: thick translucent ice over dark water, a hole, her body head-down under the ice, feet + skis above ----
const IO = V(240, 0, 0); const ic = new THREE.Group(); ic.position.copy(IO); scene.add(ic);
const ICEY = 1.6;
{ const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#cfe6f7'); g.addColorStop(0.45, '#e9f3fb'); g.addColorStop(0.5, '#0d3b5e'); g.addColorStop(1, '#04192b'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  ic.add(new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  const iceM = new THREE.MeshPhysicalMaterial({ color: 0xd8f0ff, roughness: 0.15, transmission: 0.3, transparent: true, opacity: 0.7, clearcoat: 1, depthWrite: false });
  for (const sx of [-1, 1]) { const slab = new THREE.Mesh(new THREE.BoxGeometry(3, 0.2, 2), iceM); slab.position.set(sx * 1.75, ICEY, 0); slab.renderOrder = 3; slab.userData.noClip = true; ic.add(slab);
    const top = new THREE.Mesh(new THREE.BoxGeometry(3, 0.05, 2), std(0xf4f9fd, { roughness: 0.9 })); top.position.set(sx * 1.75, ICEY + 0.125, 0); top.userData.noClip = true; ic.add(top); }
  const water = new THREE.Mesh(new THREE.BoxGeometry(6.5, ICEY - 0.1, 0.02), new THREE.MeshBasicMaterial({ color: 0x0b3f63, transparent: true, opacity: 0.35, depthWrite: false })); water.position.set(0, (ICEY - 0.1) / 2, -0.9); ic.add(water);
  const bed = new THREE.Mesh(new THREE.BoxGeometry(6.5, 0.2, 2), std(0x2f3a40, { roughness: 1 })); bed.position.set(0, -0.1, 0); ic.add(bed);
  const l = new THREE.DirectionalLight(0xcfe6ff, 2.0); l.position.set(2, 6, 4); ic.add(l, l.target); ic.add(new THREE.HemisphereLight(0xcfe6ff, 0x0b2a40, 1.4)); }
const POCKET = new THREE.Mesh(new THREE.SphereGeometry(0.22, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }));
POCKET.rotation.x = Math.PI; POCKET.position.set(0.32, ICEY - 0.1, 0.05); POCKET.userData.noClip = true; POCKET.renderOrder = 4; ic.add(POCKET);
const UWB = []; { const bm = new THREE.MeshBasicMaterial({ color: 0xcfefff, transparent: true, opacity: 0.7, toneMapped: false, depthWrite: false }); for (let i = 0; i < 30; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008 + (i % 3) * 0.004, 8, 6), bm); m.userData = { noClip: true, ph: rnd2(i), x: (rnd2(i + 4) - 0.5) * 0.5 }; ic.add(m); UWB.push(m); } }
function uwBubbles(t, on, k = 1) { UWB.forEach((m, i) => { m.visible = on && i < 30 * k; const u = (t * 0.5 + m.userData.ph) % 1; m.position.set(0.15 + m.userData.x, 0.4 + u * (ICEY - 0.55), 0.1); }); }
// Anna head-down under the ice: root flipped upside down so her feet poke out of the hole
function annaUnder(t, drop = 0) { place(BRE, t, W2(V(0, ICEY + 0.32 + 0.6 * (1 - smooth(drop)), 0), IO), 0, '56_07', 0.6, 0.35); BRE.root.quaternion.setFromEuler(new THREE.Euler(0, 0.3, Math.PI)); BRE.root.updateMatrixWorld(true); BRE.setFace({ blink: blinkAt(t, 2.0), brow: 0.4 }); }

// ---- heart-lung machine beside the bed: console box, spinning roller pump, red tubes, temperature display ----
const HLM = new THREE.Group(); hs.add(HLM); HLM.position.set(-0.75, 0, -0.35); HLM.rotation.y = 0.5;
const [tc, tx2] = canvas(256, 128); const tT = tx(tc);
const ROLL = new THREE.Group();
{ const body = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.9, 0.5, 3, 0.03), std(0xe8edf0, { roughness: 0.5 })); body.position.y = 0.55; HLM.add(body);
  const disp = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.17), new THREE.MeshBasicMaterial({ map: tT, toneMapped: false })); disp.position.set(0, 0.85, 0.251); HLM.add(disp);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.05, 32), std(0x9aa4aa, { metalness: 0.6, roughness: 0.3 })); drum.rotation.x = Math.PI / 2; drum.position.set(0, 0.52, 0.27); HLM.add(drum);
  ROLL.position.set(0, 0.52, 0.3); HLM.add(ROLL); for (let i = 0; i < 2; i++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.06, 16), std(0xffd23f, { metalness: 0.5, roughness: 0.3 })); r.rotation.x = Math.PI / 2; r.position.set(i ? 0.08 : -0.08, 0, 0); ROLL.add(r); }
  const tubeM = new THREE.MeshPhysicalMaterial({ color: 0xc81e2a, emissive: 0x6a0a10, roughness: 0.2, clearcoat: 1 });
  for (const [a, b] of [[V(-0.1, 0.52, 0.3), V(-0.6, 0.62, 0.9)], [V(0.1, 0.52, 0.3), V(-0.45, 0.7, 1.0)]]) { const cv = new THREE.CatmullRomCurve3([a, a.clone().add(V(0, -0.35, 0.15)), L3(a, b, 0.6).add(V(0, -0.3, 0)), b]); const m = new THREE.Mesh(new THREE.TubeGeometry(cv, 40, 0.012, 8, false), tubeM); HLM.add(m); }
  HLM.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
function hlm(t, temp) { ROLL.rotation.z = -t * 6; const x = tx2; x.fillStyle = '#071018'; x.fillRect(0, 0, 256, 128); x.fillStyle = '#ffb040'; x.font = `900 30px ${FONT}`; x.textAlign = 'center'; x.fillText('BLOOD TEMP', 128, 38); x.fillStyle = '#fff'; x.font = `900 58px ${FONT}`; x.fillText(temp.toFixed(1) + '°C', 128, 104); tT.needsUpdate = true; }
const BLOODD = []; { const bm = new THREE.MeshBasicMaterial({ color: 0xff2030, toneMapped: false }); for (let i = 0; i < 20; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.014, 8, 6), bm); m.userData = { noClip: true, u: i / 20 }; HLM.add(m); BLOODD.push(m); } }
// the bed patient (blanket mound) so the machine has someone to warm (no face shown)
const UWFOG = new THREE.FogExp2(0x0b3f63, 0.55);
function B(t, w) { base(t, w); scene.fog = null; sn.visible = w === 'sn'; ic.visible = w === 'ic'; snow(t, false, V()); SKIS.visible = false; uwBubbles(t, false); BRE.root.visible = false; HLM.visible = false; MON.visible = true; HEAD.visible = true; }
const flatCam = (t, k) => { const m = MONS(); shotCam(m.clone().addScaledVector(MONN(), lerp(1.9, 1.65, k)).add(V(0.03, 0.02, 0)).add(hand(t, 1)), m.clone(), 34, 0.0); };

const FN = [
  // 0 HOOK: the heart monitor, flat line, a clock races 0:00 -> 2:35 "NO PULSE" (frame 1 moving: sweep + counter)
  (t, T) => { B(t, 'hs'); const mins = Math.min(155, Math.floor(t / T.dur * 170)); monitor2(t, 'flat', `${Math.floor(mins / 60)}:${String(mins % 60).padStart(2, '0')}`, 'NO PULSE'); flatCam(t, smooth(t / T.dur));
    return { exposure: 1.1, gfx: Q(t) }; },
  // 1 in 1999 doctor Anna Bagenholm went skiing in Norway: snowy slope, she stands on red skis, snow falls, mountains behind
  (t, T) => { B(t, 'sn'); snow(t, true, W2(V(0, 0, 1.5 - t * 2.4), SO)); const z = 6 - t * 2.4, x = 0.6 * Math.sin(t * 1.3); const cam = W2(V(x, 1.55, z), SO);
    shotCam(cam.clone().add(hand(t, 3)), cam.clone().add(V(0.25 * Math.cos(t * 1.3), -0.75, -2.2)), 60, 0.06 * Math.cos(t * 1.3)); CAM.updateMatrixWorld(true);
    SKIS.visible = true; { const e = new THREE.Euler().setFromQuaternion(CAM.quaternion, 'YXZ'); const fw = V(-Math.sin(e.y), 0, -Math.cos(e.y)), sd = V(fw.z, 0, -fw.x); SKI.forEach((m, i) => { m.position.copy(cam).addScaledVector(fw, 1.75).addScaledVector(sd, i ? 0.1 : -0.1); m.position.y = SO.y + 0.03 + 0.15 * 0; m.rotation.set(0, e.y, 0); }); }
    return { exposure: 1.05, gfx: gfxBox(chip('ANNA BÅGENHOLM, 29', '#ffd23f', '#111', 54 * pop(t, 0.05)) + '<br><br>' + chip('DOCTOR · NORWAY 1999', '#fff', '#111', 38 * pop(t, 0.6)), 8) }; },
  // 2 she fell head first through the ice into a freezing stream: cutaway, she drops head-down through the hole, only her skis stick out
  (t, T) => { B(t, 'ic'); outfit(0xd62839); annaUnder(t, range(t, 0.1, 0.7)); skis(BRE, true, true); uwBubbles(t, t > 0.6, 0.6); POCKET.visible = false;
    snow(t, true, W2(V(0, ICEY, 0), IO)); shotCam(W2(V(1.3, ICEY + 1.25, 2.5), IO).add(hand(t, 2)), W2(V(0, ICEY + 0.55, 0), IO), 46, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('HEAD FIRST', '#e63946', '#fff', 60 * pop(t, 0.5)) + '<br><br>' + chip('UNDER THE ICE', '#9fe8ff', '#111', 50 * pop(t, 1.1)), 8) }; },
  // 3 she found an air pocket and fought for 40 minutes, then her heart stopped: close under the ice, silvery air pocket at her face, 40 MIN
  (t, T) => { B(t, 'ic'); outfit(0xd62839); place(BRE, t, W2(V(0, ICEY - 0.42, 0.85), IO), 0, '56_07', 0.6, 0.35); BRE.root.quaternion.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)); BRE.root.updateMatrixWorld(true); BRE.setFace({ blink: blinkAt(t, 2.0), brow: 0.4 }); { const h = ic.worldToLocal(BRE.headPos()); POCKET.position.set(h.x, ICEY - 0.1, h.z + 0.04); } uwBubbles(t, true, 1 - 0.8 * smooth(range(t, T.dur * 0.6, 0.8))); POCKET.visible = true; POCKET.material.opacity = 0.45 + 0.1 * Math.sin(t * 3);
    scene.fog = UWFOG; const hp = BRE.headPos(); shotCam(hp.clone().add(V(0.75, -0.25, 0.35)).add(hand(t, 1)), hp.clone().add(V(0, 0.05, 0.05)), 40, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('AIR POCKET', '#fff', '#111', 56 * pop(t, 0.2)) + '<br><br>' + (t > T.dur * 0.6 ? chip('HEART STOPPED', '#555', '#fff', 56 * pop(t, T.dur * 0.6)) : chip('40 MIN', '#ffd23f', '#111', 56 * pop(t, 0.9))), 8) }; },
  // 4 rescuers cut her out after 80 minutes, her body was down to 57 degrees: X-ray body frosted blue, thermometer chip
  (t, T) => { B(t, 'xr'); place(AX, t, XO.clone(), 0, '56_07', 0.3, 0.0001); AX.root.updateMatrixWorld(true); HEAD.visible = false; const k = smooth(t / T.dur);
    const c = AX.B.Spine1.getWorldPosition(V()); shotCam(c.clone().add(V(lerp(0.5, 0.35, k), 0.1, lerp(2.0, 1.7, k))).add(hand(t, 1)), c.clone().add(V(0, -0.1, 0)), 44, 0.0); const tmp = lerp(37, 13.7, smooth(range(t, 0.2, 1.6)));
    return { exposure: 1.0, bloom: 0.5, gfx: gfxBox(chip('80 MIN UNDER ICE', '#9fe8ff', '#111', 52 * pop(t, 0.1)) + '<br><br>' + chip(`${tmp.toFixed(1)}°C · ${(tmp * 9 / 5 + 32).toFixed(1)}°F`, '#1d5cb0', '#fff', 56), 8) }; },
  // 5 the cold had slowed everything, so her brain needed almost no oxygen: X-ray head, frost-blue brain, a few slow oxygen sparks
  (t, T) => { B(t, 'xr'); xHead(t, { out: 0, glow: 0, sparks: 'keep', rate: 0.25 }); HIPPO.visible = false; motor(0); brainM.color && brainM.color.setHex(0x9fd8ff);
    const hc2 = hW(V(0, 0.02, 0)); shotCam(hc2.clone().add(V(lerp(0.5, 0.44, smooth(t / T.dur)), 0.05, 0.42)).add(hand(t, 1)), hc2, 36, 0.02);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('COLD = SLOW MOTION', '#9fe8ff', '#111', 52 * pop(t, 0.2)) + '<br><br>' + chip('LITTLE OXYGEN NEEDED', '#fff', '#111', 44 * pop(t, 1.0)), 8) }; },
  // 6 over 100 doctors and nurses warmed her blood in a machine for nine hours: heart-lung machine, roller spins, blood temp climbs, a doctor watches
  (t, T) => { B(t, 'hs'); MON.visible = false; HLM.visible = true; const temp = lerp(13.7, 30, smooth(t / T.dur)); hlm(t, temp); place(HEN, t, W2(V(-1.35, 0, 0.05), HO), 1.4, '56_07', 0.6, 0.35); HEN.setFace({ blink: blinkAt(t + 0.7), brow: 0.2, look: [0, -0.1] });
    BLOODD.forEach(m => { const u = (t * 0.4 + m.userData.u) % 1; m.position.set(-0.1 + Math.cos(u * 6.28) * 0.11, 0.52 + Math.sin(u * 6.28) * 0.11, 0.3); }); key(HEN, V(0.3, 0.3, 0.8));
    const c = HLM.localToWorld(V(0, 0.6, 0.25)); shotCam(c.clone().add(V(0.9, 0.35, 1.3)).add(hand(t, 1)), c.clone().add(V(0.15, 0.05, 0)), 44, 0.0);
    return { exposure: 1.1, gfx: gfxBox(chip('100+ DOCTORS & NURSES', '#2a9d8f', '#fff', 48 * pop(t, 0.1)) + '<br><br>' + chip('9 HOURS', '#ffd23f', '#111', 56 * pop(t, 1.0)), 8) }; },
  // 7 then her heart beat again; she went on to work as a doctor at the hospital that saved her: the same monitor, now beating, Anna stands beside it in scrubs (held ~2 s)
  (t, T) => { B(t, 'hs'); monitor2(t, 'beat', '62', 'BPM'); outfit(0x9fc8e8); place(BRE, t, W2(V(-0.05, 0, -0.1), HO), 0.25, '56_07', 0.6, 0.35); BRE.setFace({ smile: 0.6, blink: blinkAt(t + 0.4), look: [0.05, 0] }); key(BRE, V(0.3, 0.3, 0.8));
    const k = smooth(t / T.dur); shotCam(W2(V(lerp(0.3, 0.32, k), 1.3, lerp(2.4, 2.75, k)), HO).add(hand(t, 1)), W2(V(0.25, 1.1, -0.2), HO), 46, 0.01);
    return { exposure: 1.1, gfx: gfxBox(t > T.dur * 0.35 ? chip('DOCTOR AT THE SAME HOSPITAL', '#2fbf5a', '#fff', 40 * pop(t, T.dur * 0.35)) : chip('HEARTBEAT ✓', '#3cff8c', '#111', 58 * pop(t, 0.1)), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
