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
for (const n of ['desk_lamp_arm_01', 'binder_notebook', 'wooden_bookshelf_worn', 'WoodenChair_01', 'stationery_supplies', 'Sofa_01', 'WoodenTable_01', 'mantel_clock_01'])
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
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;white-space:nowrap;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">HIT BY A<br>SPACE ROCK?</div>`;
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


// ======================= HODGES reel: the space rock that hit her on the couch (Ann Hodges, Sylacauga, Alabama, 30 Nov 1954) =======================
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
let annSuit = null; BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) annSuit = o.material; });
if (annSuit) { annSuit.map = null; annSuit.color.setHex(0x9c4a5e); annSuit.needsUpdate = true; }
// ---- the meteorite: lumpy black stone with a dull fusion crust ----
const rockGeo = (() => { const g = new THREE.IcosahedronGeometry(0.068, 4); const p = g.attributes.position; const v = V();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(); const d = 1 + 0.16 * Math.sin(n.x * 5.1 + 1) * Math.sin(n.y * 4.3 + 2) + 0.1 * Math.sin(n.z * 7.7 + n.x * 3) + 0.05 * Math.sin(n.y * 17 + n.z * 13); v.copy(n).multiplyScalar(0.068 * d); v.y *= 0.82; p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g; })();
const rockMat = () => new THREE.MeshStandardMaterial({ color: 0x2b2724, roughness: 0.88, metalness: 0.15 });
const mkRock = (s = 1) => { const m = new THREE.Mesh(rockGeo, rockMat()); m.scale.setScalar(s); m.castShadow = true; m.userData.noClip = true; return m; };

// ---- LIVING ROOM world (1954 rented house: wallpaper, couch, console radio, ceiling) ----
const RO = V(300, 0, 0); const rm = new THREE.Group(); rm.position.copy(RO); scene.add(rm);
const RH = 2.6;
{ const [c, x] = canvas(512, 512); x.fillStyle = '#cfdcc0'; x.fillRect(0, 0, 512, 512); for (let i = 0; i < 8; i++) { x.fillStyle = 'rgba(255,255,255,.35)'; x.fillRect(i * 64 + 28, 0, 8, 512); }
  for (let i = 0; i < 64; i++) { const px = (i % 8) * 64 + (Math.floor(i / 8) % 2 ? 32 : 0), py = Math.floor(i / 8) * 64 + 20; x.fillStyle = '#c4707a'; for (let k = 0; k < 5; k++) { x.beginPath(); x.arc(px + 6 * Math.cos(k * 1.26), py + 6 * Math.sin(k * 1.26), 4, 0, 7); x.fill(); } x.fillStyle = '#e8c860'; x.beginPath(); x.arc(px, py, 3, 0, 7); x.fill(); x.strokeStyle = '#6f9a6a'; x.lineWidth = 2; x.beginPath(); x.moveTo(px, py + 8); x.quadraticCurveTo(px + 8, py + 20, px + 2, py + 30); x.stroke(); }
  const wt = tx(c); wt.wrapS = wt.wrapT = THREE.RepeatWrapping; const wallM = new THREE.MeshStandardMaterial({ map: wt, roughness: 0.85 });
  const wall = (w, h, pos, ry, rep) => { const t2 = wt.clone(); t2.repeat.set(rep, rep * h / w); t2.needsUpdate = true; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t2, roughness: 0.85 })); m.position.copy(pos); m.rotation.y = ry; m.receiveShadow = true; m.userData.noClip = true; rm.add(m); return m; };
  wall(5, RH, V(0, RH / 2, -1.95), 0, 6); wall(5, RH, V(-2.2, RH / 2, 0.4), Math.PI / 2, 6); wall(5, RH, V(2.2, RH / 2, 0.4), -Math.PI / 2, 6); wall(5, RH, V(0, RH / 2, 2.9), Math.PI, 6);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(5, 5), pbr('wood_floor_deck', 3, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 0.4); fl.receiveShadow = true; fl.userData.noClip = true; rm.add(fl);
  const base2 = std(0xf2eee4, { roughness: 0.6 }); for (const [w, pos, ry] of [[5, V(0, 0.06, -1.94), 0], [5, V(-2.19, 0.06, 0.4), Math.PI / 2], [5, V(2.19, 0.06, 0.4), -Math.PI / 2]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, 0.12, 0.02), base2); b.position.copy(pos); b.rotation.y = ry; b.userData.noClip = true; rm.add(b); }
  // rug
  const [rc, rx] = canvas(512, 384); rx.fillStyle = '#8a3a34'; rx.fillRect(0, 0, 512, 384); rx.strokeStyle = '#e8c27a'; rx.lineWidth = 14; rx.strokeRect(24, 24, 464, 336); rx.strokeStyle = '#2f4a6a'; rx.lineWidth = 8; rx.strokeRect(56, 56, 400, 272); rx.fillStyle = '#e8c27a'; rx.beginPath(); rx.ellipse(256, 192, 90, 60, 0, 0, 7); rx.fill();
  const rug = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.8), new THREE.MeshStandardMaterial({ map: tx(rc), roughness: 1 })); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.004, -0.2); rug.receiveShadow = true; rug.userData.noClip = true; rm.add(rug);
  // window on the left wall with daylight + curtains
  const [sc, sx] = canvas(256, 256); const sg = sx.createLinearGradient(0, 0, 0, 256); sg.addColorStop(0, '#8fc4ee'); sg.addColorStop(1, '#e4f1fa'); sx.fillStyle = sg; sx.fillRect(0, 0, 256, 256); sx.fillStyle = '#6f9a5a'; sx.fillRect(0, 190, 256, 66);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.2), new THREE.MeshBasicMaterial({ map: tx(sc), toneMapped: false })); win.position.set(-2.18, 1.45, 0.2); win.rotation.y = Math.PI / 2; rm.add(win);
  const fr = std(0xf4f2ea); for (const [w, h, y, z] of [[0.06, 1.3, 1.45, -0.37], [0.06, 1.3, 1.45, 0.77], [1.2, 0.06, 2.08, 0.2], [1.2, 0.08, 0.82, 0.2], [0.04, 1.2, 1.45, 0.2], [1.1, 0.04, 1.45, 0.2]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, h, w), fr); m.position.set(-2.16, y, z); m.userData.noClip = true; rm.add(m); }
  const cur = std(0xe8d49a, { roughness: 0.95, side: THREE.DoubleSide }); for (const z of [-0.55, 0.95]) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.2, 1.7, 14, 1, true), cur); m.scale.z = 0.35; m.position.set(-2.1, 1.35, z); m.userData.noClip = true; rm.add(m); }
  // framed picture + calendar on the back wall
  const [pc, px2] = canvas(256, 200); px2.fillStyle = '#c9a76a'; px2.fillRect(0, 0, 256, 200); px2.fillStyle = '#7fb0d8'; px2.fillRect(18, 18, 220, 110); px2.fillStyle = '#5f8a4a'; px2.fillRect(18, 120, 220, 62); px2.fillStyle = '#f4f0e0'; px2.beginPath(); px2.moveTo(60, 120); px2.lineTo(110, 70); px2.lineTo(160, 120); px2.fill();
  const pic = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.48, 0.03), [std(0x5a3a1a), std(0x5a3a1a), std(0x5a3a1a), std(0x5a3a1a), new THREE.MeshStandardMaterial({ map: tx(pc), roughness: 0.6 }), std(0x5a3a1a)]); pic.position.set(-0.2, 1.55, -1.93); pic.userData.noClip = true; rm.add(pic);
  const [cc, cx] = canvas(300, 400); cx.fillStyle = '#fbf8f0'; cx.fillRect(0, 0, 300, 400); cx.fillStyle = '#b8323a'; cx.fillRect(0, 0, 300, 120); cx.fillStyle = '#fff'; cx.textAlign = 'center'; cx.font = `900 58px ${FONT}`; cx.fillText('NOV', 150, 60); cx.font = `900 46px ${FONT}`; cx.fillText('1954', 150, 108);
  cx.fillStyle = '#333'; cx.font = `700 26px ${FONT}`; for (let d = 1; d <= 30; d++) { const r = Math.floor((d + 0) / 7), k = (d + 0) % 7; cx.fillText(String(d), 26 + k * 41, 160 + r * 48); } cx.strokeStyle = '#d62839'; cx.lineWidth = 5; cx.beginPath(); cx.arc(26 + (30 % 7) * 41, 152 + 4 * 48, 22, 0, 7); cx.stroke();
  const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.4), new THREE.MeshStandardMaterial({ map: tx(cc), roughness: 0.8 })); cal.position.set(-1.55, 1.5, -1.935); cal.userData.noClip = true; rm.add(cal);
  rm.add(new THREE.HemisphereLight(0xfff6e8, 0x7a6a5a, 1.5));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.4); sun.position.set(-4, 3.5, 1.2); sun.target.position.set(0.3, 0.5, -1.2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); sun.shadow.bias = -0.0004; rm.add(sun, sun.target);
  const fillL = new THREE.PointLight(0xffe0b0, 3, 6, 1.5); fillL.position.set(0.8, 2.2, 1.2); rm.add(fillL); }
// ceiling: full, or with a ragged hole above the radio
const HOLE = V(1.05, RH, -1.3);
const CEIL = new THREE.Group(); rm.add(CEIL);
const ceilM = std(0xf3efe6, { roughness: 0.9, side: THREE.DoubleSide });
const CF = new THREE.Mesh(new THREE.PlaneGeometry(5, 5), ceilM); CF.rotation.x = Math.PI / 2; CF.position.set(0, RH, 0.4); CF.userData.noClip = true; CEIL.add(CF);
const CH = (() => { const s = new THREE.Shape(); s.moveTo(-2.5, -2.5); s.lineTo(2.5, -2.5); s.lineTo(2.5, 2.5); s.lineTo(-2.5, 2.5); s.closePath(); const h = new THREE.Path(); for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2, r = 0.13 + 0.05 * rnd(i * 3.1); const p = [HOLE.x + Math.cos(a) * r, (HOLE.z - 0.4) + Math.sin(a) * r]; i ? h.lineTo(...p) : h.moveTo(...p); } s.holes.push(h);
  const m = new THREE.Mesh(new THREE.ShapeGeometry(s), ceilM); m.rotation.x = Math.PI / 2; m.position.set(0, RH, 0.4); m.userData.noClip = true; m.visible = false; CEIL.add(m); return m; })();
// broken lath + dark attic seen through the hole
const ATTIC = new THREE.Group(); rm.add(ATTIC); ATTIC.visible = false;
{ const lath = std(0x8a6a44, { roughness: 0.9 }); for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.015, 0.22 + rnd(i) * 0.1), lath); m.position.set(HOLE.x - 0.18 + i * 0.07, RH + 0.03, HOLE.z + (i % 2 ? 0.17 : -0.17)); m.rotation.x = (rnd(i * 2) - 0.5) * 0.8; m.userData.noClip = true; ATTIC.add(m); }
  const att = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.5, 20, 1, true), new THREE.MeshBasicMaterial({ color: 0x2a2018, side: THREE.BackSide })); att.position.set(HOLE.x, RH + 0.25, HOLE.z); ATTIC.add(att);
  const sky = new THREE.Mesh(new THREE.CircleGeometry(0.4, 20), new THREE.MeshBasicMaterial({ color: 0xaed6f5, toneMapped: false })); sky.rotation.x = Math.PI / 2; sky.position.set(HOLE.x, RH + 0.45, HOLE.z); ATTIC.add(sky); }
const BEAM = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.4, RH, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff4d0, transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false })); BEAM.position.set(HOLE.x - 0.25, RH / 2, HOLE.z + 0.15); BEAM.rotation.z = 0.18; BEAM.userData.noClip = true; BEAM.visible = false; rm.add(BEAM);
// couch (Poly Haven Sofa_01) against the back wall
const SOFA = prop('Sofa_01', [-0.1, 0, -1.55], 0, 1.12); SOFA.traverse(m => { if (m.isMesh) m.userData.noClip = true; }); rm.add(SOFA);
// big wooden console radio to her left
const RADIO = new THREE.Group(); rm.add(RADIO); RADIO.position.set(1.18, 0, -1.55);
{ const wood = pbr('oak_veneer_01', 1, { roughness: 0.45 }); const body = new THREE.Mesh(new RoundedBoxGeometry(0.72, 0.92, 0.42, 3, 0.03), wood); body.position.y = 0.46; RADIO.add(body);
  const [gc, gx] = canvas(256, 256); gx.fillStyle = '#d8c79a'; gx.fillRect(0, 0, 256, 256); gx.strokeStyle = 'rgba(90,70,40,.35)'; gx.lineWidth = 1; for (let i = 0; i < 256; i += 4) { gx.beginPath(); gx.moveTo(i, 0); gx.lineTo(i, 256); gx.stroke(); gx.beginPath(); gx.moveTo(0, i); gx.lineTo(256, i); gx.stroke(); }
  const gril = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.42), new THREE.MeshStandardMaterial({ map: tx(gc), roughness: 1 })); gril.position.set(0, 0.36, 0.212); RADIO.add(gril);
  for (const x of [-0.1, 0.1]) { const bar = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.42, 0.012), wood); bar.position.set(x, 0.36, 0.218); RADIO.add(bar); }
  const [dc, dx] = canvas(256, 96); dx.fillStyle = '#f2c060'; dx.fillRect(0, 0, 256, 96); dx.fillStyle = 'rgba(90,58,16,.35)'; dx.fillRect(14, 46, 228, 3); dx.fillStyle = '#c01818'; dx.fillRect(130, 20, 4, 56);
  const dial = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.13), new THREE.MeshStandardMaterial({ map: tx(dc), emissive: 0xffb040, emissiveIntensity: 0.5, emissiveMap: tx(dc), roughness: 0.4 })); dial.position.set(0, 0.73, 0.212); RADIO.add(dial);
  for (const x of [-0.24, 0.24]) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 20), std(0x3a2410, { roughness: 0.4 })); k.rotation.x = Math.PI / 2; k.position.set(x, 0.73, 0.225); RADIO.add(k); }
  const top = new THREE.Mesh(new RoundedBoxGeometry(0.76, 0.03, 0.45, 2, 0.01), wood); top.position.y = 0.93; RADIO.add(top);
  const clock = prop('mantel_clock_01', [0.12, 0.945, 0.02], -0.2, 0.85); RADIO.add(clock);
  RADIO.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } }); }
const DENT = new THREE.Mesh(new THREE.CircleGeometry(0.05, 14), new THREE.MeshStandardMaterial({ color: 0x2a1a0a, roughness: 1, transparent: true, opacity: 0.8 })); DENT.rotation.x = -Math.PI / 2; DENT.position.set(-0.14, 0.947, 0.05); DENT.userData.noClip = true; DENT.visible = false; RADIO.add(DENT);
const RADIO_TOP = () => RADIO.localToWorld(V(-0.14, 0.95 + 0.055, 0.05));
// coffee table
const TABLE = prop('WoodenTable_01', [0.05, 0, -0.1], 0, 0.75); TABLE.traverse(m => { if (m.isMesh) m.userData.noClip = true; }); rm.add(TABLE);
// music notes floating out of the radio
const NOTES = []; { const [nc, nx] = canvas(128, 128); nx.fillStyle = '#ffd23f'; nx.strokeStyle = '#000'; nx.lineWidth = 6; nx.beginPath(); nx.ellipse(44, 96, 22, 16, -0.4, 0, 7); nx.fill(); nx.stroke(); nx.fillRect(60, 18, 8, 80); nx.strokeRect(60, 18, 8, 80); nx.beginPath(); nx.moveTo(64, 18); nx.quadraticCurveTo(100, 30, 96, 62); nx.lineWidth = 10; nx.strokeStyle = '#ffd23f'; nx.stroke();
  const nm = new THREE.SpriteMaterial({ map: tx(nc), transparent: true, depthWrite: false }); for (let i = 0; i < 5; i++) { const s = new THREE.Sprite(nm.clone()); s.scale.setScalar(0.12); s.userData.noClip = true; s.visible = false; rm.add(s); NOTES.push(s); } }
function notes(t, on) { NOTES.forEach((s, i) => { s.visible = on; if (!on) return; const u = (t * 0.45 + i / NOTES.length) % 1; s.position.copy(RADIO.position).add(V(-0.1 + 0.25 * Math.sin(u * 6 + i), 1.05 + u * 0.8, 0.1 + 0.1 * Math.cos(u * 5 + i))); s.material.opacity = Math.sin(u * Math.PI); }); }
// plaster dust + chunks when the rock breaks through the ceiling
const DUST = []; { const dm = new THREE.MeshStandardMaterial({ color: 0xe8e2d6, roughness: 1, transparent: true, opacity: 0.7, depthWrite: false }); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.05, 1), dm.clone()); m.userData = { noClip: true, v: V((rnd(i * 2.3) - 0.5) * 1.2, -0.4 - rnd(i * 3.7) * 1.4, (rnd(i * 5.1) - 0.5) * 1.2), s: 0.6 + rnd(i * 7.9) * 1.6 }; m.visible = false; rm.add(m); DUST.push(m); } }
const CHUNK = []; { const cm2 = std(0xefe9dc, { roughness: 0.9 }); for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.04 + rnd(i) * 0.05, 0.012, 0.03 + rnd(i * 2) * 0.05), cm2); m.castShadow = true; m.userData = { noClip: true, v: V((rnd(i * 4.1) - 0.5) * 1.0, -rnd(i * 6.3) * 0.6, (rnd(i * 8.7) - 0.5) * 1.0), r: rnd(i * 9.1) * 12 }; m.visible = false; rm.add(m); CHUNK.push(m); } }
function burst(k, dust = true) { const c = HOLE.clone().add(V(0, -0.05, 0)); DUST.forEach(d => { d.visible = dust && k > 0 && k < 1.6; if (!d.visible) return; d.position.copy(c).addScaledVector(d.userData.v, Math.min(k, 1) * 0.9).add(V(0, -0.5 * k * k, 0)); d.scale.setScalar(d.userData.s * (0.5 + 1.1 * k)); d.material.opacity = 0.5 * Math.max(0, 1 - k / 1.2); });
  CHUNK.forEach(ch => { ch.visible = k > 0; if (!ch.visible) return; const tt = Math.min(k, 1.2); const p = c.clone().addScaledVector(ch.userData.v, tt).add(V(0, -4.9 * tt * tt, 0)); p.y = Math.max(0.01, p.y); ch.position.copy(p); ch.rotation.set(ch.userData.r * tt, ch.userData.r * 0.5 * tt, 0); }); }
// the rock's path: through the ceiling -> hits the radio top -> bounces into her left hip -> drops onto the rug
const ROCK = mkRock(1.25); rm.add(ROCK); ROCK.visible = false;
const TRAIL = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 1, 10, 1, true), new THREE.MeshBasicMaterial({ color: 0xf4eee2, transparent: true, opacity: 0.35, depthWrite: false })); TRAIL.userData.noClip = true; TRAIL.visible = false; rm.add(TRAIL);
const FLOOR_SPOT = V(0.78, 0.07, -0.82);
function rockAt(u, hip) { const top = RADIO_TOP().sub(RO); const h = HOLE.clone().add(V(0, 0.15, 0)); let p;
  if (u < 0.35) { const k = u / 0.35; p = L3(h, top, k * k); }
  else if (u < 0.6) { const k = (u - 0.35) / 0.25; p = L3(top, hip, k); p.y += 0.25 * Math.sin(k * Math.PI); }
  else { const k = Math.min(1, (u - 0.6) / 0.25); p = L3(hip, FLOOR_SPOT, k); p.y = lerp(hip.y, FLOOR_SPOT.y, k * k) + 0.06 * Math.sin(Math.min(1, (u - 0.6) / 0.4) * Math.PI * 2) * (1 - k) ; }
  return p; }
// seat: Ann on the right end of the couch, napping (head tipped) or awake
const ASEAT = V(0.32, 0, -1.47);
const SLEEP = { blink: 1, head: [0.55, -0.25, 0.7], neck: [0.35, 0, 0.45], chest: [0.15, 0, 0.1] };
function ann(t, o = {}) { place(BRE, t, W2(ASEAT, RO), 0, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: 0.45 }, head: o.head, neck: o.neck, chest: o.chest }); BRE.root.updateMatrixWorld(true);
  BRE.setFace({ blink: o.blink ?? blinkAt(t + 0.5, 2.6), look: o.look || [0, -0.05], brow: o.brow ?? 0.1, smile: o.smile ?? 0, wide: o.wide || 0, jaw: 0 }); quilt(); }
const QUILT = new THREE.Group(); rm.add(QUILT);
{ const [qc, qx] = canvas(512, 768); const cols = ['#b85a5a', '#e8d29a', '#6a8ab0', '#f2ecdc', '#7a9a6a', '#d09a6a']; for (let y = 0; y < 12; y++) for (let x = 0; x < 8; x++) { qx.fillStyle = cols[Math.floor(rnd(x * 12 + y + 0.5) * cols.length)]; qx.fillRect(x * 64, y * 64, 64, 64); qx.strokeStyle = 'rgba(255,248,232,.8)'; qx.lineWidth = 2; qx.setLineDash([7, 6]); qx.strokeRect(x * 64 + 4, y * 64 + 4, 56, 56); }
  const W = 0.66, L = 0.95, NX = 16, NL = 48; const g = new THREE.PlaneGeometry(W, L, NX, NL); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), v = (0.5 - p.getY(i) / L) * L; let y, z; const flat = 0.44, r = 0.07;
    if (v < flat) { y = 0; z = v; } else if (v < flat + r * Math.PI / 2) { const a = (v - flat) / r; y = -r * (1 - Math.cos(a)); z = flat + r * Math.sin(a); } else { y = -r - (v - flat - r * Math.PI / 2); z = flat + r; }
    const side = Math.abs(x) / (W / 2); y -= 0.06 * Math.pow(side, 3) * (v < flat ? 1 : 0.4); const wr = 0.008 * Math.sin(x * 40 + v * 9) * Math.sin(v * 23); p.setXYZ(i, x, y + wr, z + (v >= flat ? 0.012 * Math.sin(x * 30) : 0)); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tx(qc), roughness: 0.95, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; m.userData.noClip = true; QUILT.add(m); }
function quilt() { const h = BRE.B.Hips.getWorldPosition(V()).sub(RO); const l = BRE.B.LeftLeg.getWorldPosition(V()).sub(RO); QUILT.visible = true; QUILT.position.set(h.x, Math.max(h.y, l.y) + 0.12, h.z - 0.04); }
const hipW = () => { const l = BRE.B.LeftUpLeg.getWorldPosition(V()); return l.add(V(0.16, 0.1, 0.08)); };
const BRUISE = new THREE.Mesh(new THREE.SphereGeometry(0.07, 20, 12), new THREE.MeshBasicMaterial({ color: 0x8a2a8a, toneMapped: false, transparent: true, opacity: 0.45, blending: THREE.AdditiveBlending, depthWrite: false })); BRUISE.userData.noClip = true; BRUISE.renderOrder = 12; BRUISE.visible = false; scene.add(BRUISE);
// dollar bills for the landlady beat
const BILLS = []; { const [bc, bx] = canvas(256, 108); bx.fillStyle = '#cfe0c2'; bx.fillRect(0, 0, 256, 108); bx.strokeStyle = '#2f5a3a'; bx.lineWidth = 6; bx.strokeRect(6, 6, 244, 96); bx.fillStyle = '#2f5a3a'; bx.beginPath(); bx.ellipse(128, 54, 30, 36, 0, 0, 7); bx.fill(); bx.beginPath(); bx.arc(36, 30, 14, 0, 7); bx.arc(220, 78, 14, 0, 7); bx.fill();
  const bm = new THREE.MeshStandardMaterial({ map: tx(bc), side: THREE.DoubleSide, roughness: 0.8 }); for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.156, 0.066), bm); m.castShadow = true; m.userData.noClip = true; m.visible = false; rm.add(m); BILLS.push(m); } }
function bills(t, at) { BILLS.forEach((b, i) => { const t0 = at + i * 0.3; b.visible = t > t0; if (!b.visible) return; const k = clamp((t - t0) / 0.9); const land = V(-0.16 + i * 0.065, 0.415 + i * 0.002, -0.05 + (i % 2) * 0.04); b.position.copy(land).add(V(0.15 * Math.sin(k * 7 + i) * (1 - k), 0.7 * (1 - smooth(k)), 0)); b.rotation.set(-Math.PI / 2 + (1 - k) * Math.sin(k * 9 + i) * 0.9, 0, i * 0.5 + (1 - k) * 2); }); }

// ---- OUTSIDE world (her little house in Sylacauga; the fireball comes down out of a clear sky) ----
const EO = V(420, 0, 0); const ex = new THREE.Group(); ex.position.copy(EO); scene.add(ex);
skyDome(ex, '#1f64c8', '#4f98e0', '#b4d6f2').scale.setScalar(1.8);
ex.add(new THREE.HemisphereLight(0xe8f2ff, 0x6a7a4a, 1.8)); { const d = new THREE.DirectionalLight(0xfff0d8, 2.6); d.position.set(-6, 10, 6); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12 }); ex.add(d); }
{ const [lc0, lx0] = canvas(512, 512); lx0.fillStyle = '#5f8f3a'; lx0.fillRect(0, 0, 512, 512); for (let i = 0; i < 5000; i++) { lx0.fillStyle = `hsl(${85 + rnd(i) * 25},${40 + rnd(i * 2) * 20}%,${26 + rnd(i * 3) * 18}%)`; lx0.fillRect(rnd(i * 5) * 512, rnd(i * 7) * 512, 2, 5); } const lt0 = tx(lc0); lt0.wrapS = lt0.wrapT = THREE.RepeatWrapping; lt0.repeat.set(40, 40);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ map: lt0, roughness: 1 })); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; gr.userData.noClip = true; ex.add(gr);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(120, 5), pbr('asphalt_02', 1, { roughness: 0.9 })); road.material.map.repeat.set(24, 1); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 8); road.receiveShadow = true; ex.add(road);
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 4.5), std(0xcfc8b8, { roughness: 0.9 })); walk.rotation.x = -Math.PI / 2; walk.position.set(0, 0.012, 3.4); ex.add(walk); }
const HOUSE = new THREE.Group(); ex.add(HOUSE);
{ const [sc2, sx2] = canvas(256, 256); sx2.fillStyle = '#f2efe6'; sx2.fillRect(0, 0, 256, 256); sx2.fillStyle = 'rgba(120,110,90,.35)'; for (let y = 0; y < 256; y += 16) sx2.fillRect(0, y, 256, 3); const st = tx(sc2); st.wrapS = st.wrapT = THREE.RepeatWrapping; st.repeat.set(3, 3);
  const siding = new THREE.MeshStandardMaterial({ map: st, roughness: 0.8 }); const body = new THREE.Mesh(new THREE.BoxGeometry(8, 3, 6), siding); body.position.set(0, 1.6, -2); HOUSE.add(body);
  const [rc2, rx2] = canvas(256, 256); rx2.fillStyle = '#5a5552'; rx2.fillRect(0, 0, 256, 256); for (let y = 0; y < 256; y += 20) for (let x = 0; x < 256; x += 28) { rx2.fillStyle = `rgb(${70 + rnd(x * 3 + y) * 30},${66 + rnd(x + y * 5) * 26},${62 + rnd(x * 7 + y) * 24})`; rx2.fillRect(x + (y / 20 % 2) * 14, y, 26, 18); } const rt = tx(rc2); rt.wrapS = rt.wrapT = THREE.RepeatWrapping; rt.repeat.set(4, 3);
  const roofM = new THREE.MeshStandardMaterial({ map: rt, roughness: 0.9, side: THREE.DoubleSide }); for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 3.9), roofM); r.position.set(0, 4.15, -2 + s * 1.55); r.rotation.x = -s * (Math.PI / 2 - 0.62); r.rotation.order = 'YXZ'; r.castShadow = r.receiveShadow = true; HOUSE.add(r); }
  const gab = new THREE.Shape(); gab.moveTo(-3, 0); gab.lineTo(3, 0); gab.lineTo(0, 2.1); gab.closePath(); for (const x of [-4, 4]) { const g = new THREE.Mesh(new THREE.ShapeGeometry(gab), siding); g.position.set(x, 3.1, -2); g.rotation.y = x > 0 ? Math.PI / 2 : -Math.PI / 2; HOUSE.add(g); }
  const wm = new THREE.MeshStandardMaterial({ color: 0x2a3a4a, roughness: 0.2, metalness: 0.3 }), tr = std(0xffffff); for (const x of [-2.6, 2.6]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.3), wm); w.position.set(x, 1.8, 1.01); HOUSE.add(w); const f = new THREE.Mesh(new THREE.BoxGeometry(1.35, 1.45, 0.05), tr); f.position.set(x, 1.8, 0.99); HOUSE.add(f); for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.BoxGeometry(0.35, 1.4, 0.05), std(0x2f5a3a)); sh.position.set(x + s * 0.82, 1.8, 1.02); HOUSE.add(sh); } }
  const door = new THREE.Mesh(new THREE.BoxGeometry(0.95, 2.1, 0.06), std(0x8a3a2a, { roughness: 0.6 })); door.position.set(0, 1.15, 1.02); HOUSE.add(door);
  const porch = new THREE.Mesh(new THREE.BoxGeometry(3, 0.25, 1.4), std(0xbab2a2)); porch.position.set(0, 0.12, 1.6); HOUSE.add(porch); const awn = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.08, 1.5), roofM); awn.position.set(0, 2.55, 1.65); awn.rotation.x = 0.15; HOUSE.add(awn); for (const x of [-1.4, 1.4]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.4, 10), tr); p.position.set(x, 1.3, 2.25); HOUSE.add(p); }
  const ch = new THREE.Mesh(new THREE.BoxGeometry(0.6, 1.6, 0.6), pbr('brick_wall_02', 1)); ch.position.set(2.4, 4.6, -3); HOUSE.add(ch);
  HOUSE.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } });
  // neighbours' houses far back + telephone poles
  for (const [x, z, c3] of [[-14, -6, 0xe8dcc0], [14, -5, 0xd8e4ea], [-26, -4, 0xf0e6d6], [26, -6, 0xe6d6d0]]) { const h = new THREE.Mesh(new THREE.BoxGeometry(7, 3, 6), std(c3)); h.position.set(x, 1.5, z); h.castShadow = h.receiveShadow = true; ex.add(h); const r = new THREE.Mesh(new THREE.ConeGeometry(5.3, 2, 4), std(0x6a4a3a)); r.position.set(x, 4, z); r.rotation.y = Math.PI / 4; r.scale.z = 0.85; ex.add(r); }
  for (const x of [-9, 9]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 8, 10), std(0x5a4030)); p.position.set(x, 4, 10.6); ex.add(p); const cb = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.12), std(0x5a4030)); cb.position.set(x, 7.6, 10.6); ex.add(cb); }
  { const wire = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 40, 4), std(0x222222)); wire.rotation.z = Math.PI / 2; wire.position.set(0, 7.55, 10.6); ex.add(wire); }
  const treeM = std(0x3f6a34, { roughness: 0.9 }); for (const [x, z, s] of [[-6.5, -1, 1.2], [7, 0.5, 1.0], [-10, 2, 0.9]]) { const tr2 = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.25, 3, 8), std(0x5a4030)); tr2.position.set(x, 1.5, z); ex.add(tr2); for (let k = 0; k < 6; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.2 * s, 2), treeM); b.position.set(x + (rnd(k * 3 + x) - 0.5) * 1.6, 3.4 + rnd(k * 5 + z) * 1.4, z + (rnd(k * 7) - 0.5) * 1.6); b.castShadow = true; ex.add(b); } } }
const ROOF_HIT = V(1.6, 4.4, -1.0);
const FIREBALL = new THREE.Group(); ex.add(FIREBALL); FIREBALL.visible = false;
{ const core = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 14), new THREE.MeshBasicMaterial({ color: 0xfff4c0, toneMapped: false })); FIREBALL.add(core);
  const glow = new THREE.Mesh(new THREE.SphereGeometry(1.4, 20, 14), new THREE.MeshBasicMaterial({ color: 0xff9a30, toneMapped: false, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false })); FIREBALL.add(glow);
  const tail = new THREE.Mesh(new THREE.ConeGeometry(0.6, 9, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xffb040, toneMapped: false, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); tail.position.y = 4.5; FIREBALL.add(tail);
  FIREBALL.traverse(o => { o.userData.noClip = true; }); }
const SMOKE = []; { const sm = new THREE.MeshStandardMaterial({ color: 0xd8d4cc, roughness: 1, transparent: true, opacity: 0.6, depthWrite: false }); for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.3, 2), sm.clone()); m.userData.noClip = true; m.visible = false; ex.add(m); SMOKE.push(m); } }
const FB_FROM = V(-24, 24, -18);
function fireball(k) { const dir = ROOF_HIT.clone().sub(FB_FROM); FIREBALL.visible = k > 0 && k < 1; FIREBALL.position.copy(FB_FROM).addScaledVector(dir, k); FIREBALL.quaternion.setFromUnitVectors(V(0, -1, 0), dir.clone().normalize());
  SMOKE.forEach((s, i) => { const u = i / SMOKE.length; s.visible = k > u * 0.95 && k > 0; if (!s.visible) return; const age = k - u * 0.95; s.position.copy(FB_FROM).addScaledVector(dir, Math.min(u, 1) * 0.97); s.scale.setScalar(0.6 + age * 2.4 + rnd(i) * 0.4); s.material.opacity = 0.3 * Math.max(0, 1 - age * 1.0); }); }
const PUFF = []; { const pm = new THREE.MeshStandardMaterial({ color: 0xe0dad0, roughness: 1, transparent: true, opacity: 0.5, depthWrite: false }); for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.4, 1), pm.clone()); m.userData = { noClip: true, v: V((rnd(i * 2.2) - 0.5) * 3, 0.8 + rnd(i * 3.3) * 2.2, (rnd(i * 4.4) - 0.5) * 3) }; m.visible = false; ex.add(m); PUFF.push(m); } }
function roofPuff(k) { PUFF.forEach(p => { p.visible = k > 0 && k < 2.5; if (!p.visible) return; p.position.copy(ROOF_HIT).addScaledVector(p.userData.v, 1 - Math.exp(-k * 2)); p.scale.setScalar(0.5 + k * 1.2); p.material.opacity = 0.45 * Math.max(0, 1 - k / 2.0); }); }
const RHOLE = new THREE.Mesh(new THREE.CircleGeometry(0.35, 12), new THREE.MeshBasicMaterial({ color: 0x141210 })); RHOLE.position.copy(ROOF_HIT).add(V(0, 0.05, 0.02)); RHOLE.rotation.x = -(Math.PI / 2 - 0.62); RHOLE.userData.noClip = true; RHOLE.visible = false; ex.add(RHOLE);

// ---- MUSEUM world (the same rock on show today) ----
const MO = V(540, 0, 0); const mu = new THREE.Group(); mu.position.copy(MO); scene.add(mu);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), pbr('laminate_floor_02', 4, { roughness: 0.35 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; fl.userData.noClip = true; mu.add(fl);
  const wm2 = std(0x3e4c60, { roughness: 0.9, side: THREE.BackSide }); const room = new THREE.Mesh(new THREE.BoxGeometry(14, 6, 14), wm2); room.position.y = 3; room.userData.noClip = true; mu.add(room);
  mu.add(new THREE.HemisphereLight(0xc8d6ea, 0x302a24, 0.6));
  const spot = new THREE.SpotLight(0xfff2dc, 16, 8, 0.32, 0.5, 1.6); spot.position.set(0.4, 3.6, 0.8); spot.target.position.set(0, 1.15, 0); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); mu.add(spot, spot.target);
  const ped = new THREE.Mesh(new RoundedBoxGeometry(0.7, 1.05, 0.7, 3, 0.02), std(0xf4f2ee, { roughness: 0.5 })); ped.position.y = 0.525; ped.castShadow = ped.receiveShadow = true; ped.userData.noClip = true; mu.add(ped);
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.05, 24), std(0xc8a050, { roughness: 0.3, metalness: 0.8 })); stand.position.y = 1.08; stand.userData.noClip = true; mu.add(stand);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.55, 0.62), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.12, depthWrite: false })); glass.position.y = 1.33; glass.userData.noClip = true; mu.add(glass);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(glass.geometry), new THREE.LineBasicMaterial({ color: 0xdde6ee, transparent: true, opacity: 0.6 })); edges.position.copy(glass.position); mu.add(edges);
  const [lc, lx] = canvas(512, 256); lx.fillStyle = '#f6f3ea'; lx.fillRect(0, 0, 512, 256); lx.fillStyle = '#1a1a1a'; lx.font = `900 40px ${FONT}`; lx.fillText('SYLACAUGA METEORITE', 24, 64); lx.font = `600 30px ${FONT}`; lx.fillText('Fell 30 November 1954', 24, 120); lx.fillText('Struck Ann Hodges on her couch', 24, 166); lx.fillText('Sylacauga, Alabama', 24, 212);
  const lab2 = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.25), new THREE.MeshStandardMaterial({ map: tx(lc), roughness: 0.6 })); lab2.position.set(0, 0.86, 0.352); lab2.rotation.x = -0.25; lab2.userData.noClip = true; mu.add(lab2);
  const ph = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.2), new THREE.MeshStandardMaterial({ color: 0x4a5462, roughness: 0.9 })); ph.position.set(-1.6, 1.7, -1.5); mu.add(ph); }
const MROCK = mkRock(1.0); MROCK.position.set(0, 1.17, 0); mu.add(MROCK);

function B(t, w) { base(t, w); for (const [g, n] of [[rm, 'rm'], [ex, 'ex'], [mu, 'mu']]) g.visible = w === n; scene.fog = null; ROCK.visible = TRAIL.visible = false; BRUISE.visible = false; burst(0); notes(t, false); BILLS.forEach(b => b.visible = false); QUILT.visible = false;
  CF.visible = true; CH.visible = false; ATTIC.visible = false; BEAM.visible = false; DENT.visible = false; FIREBALL.visible = false; fireball(0); roofPuff(0); RHOLE.visible = false; RADIO.position.set(1.18, 0, -1.55); }
const holeOpen = () => { CF.visible = false; CH.visible = true; ATTIC.visible = true; };
// the impact moment shared by the hook and the slow-motion replay: rock phase u in [0,1]
function impact(t, u, dust = true) { const hp = hipW().sub(RO); if (u > 0.02) holeOpen(); burst(u > 0.02 ? (u - 0.02) * 2.2 : 0, dust); ROCK.visible = u > 0.02; ROCK.position.copy(rockAt(u, hp)); ROCK.rotation.set(u * 9, u * 6, u * 4);
  TRAIL.visible = u > 0.02 && u < 0.35; if (TRAIL.visible) { const a = HOLE.clone(), b2 = ROCK.position.clone(); const d = b2.clone().sub(a); TRAIL.position.copy(a).addScaledVector(d, 0.5); TRAIL.scale.set(1, Math.max(0.01, d.length()), 1); TRAIL.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); }
  DENT.visible = u > 0.35; RADIO.position.set(1.18 + (u > 0.35 && u < 0.5 ? 0.012 * Math.sin((u - 0.35) * 200) : 0), 0, -1.55); }
const FN = [
  // 0 HOOK: the ceiling bursts, a black rock drops onto the radio and bounces into the sleeping woman's hip; she jolts awake
  (t, T) => { B(t, 'rm'); const u = clamp((t - 0.04) / 1.5); const awake = t > 0.95; ann(t, awake ? { blink: 0, brow: 0.9, wide: 1, look: [0.4, -0.3], head: [0.15, 0.3, 0], neck: [0.1, 0.2, 0] } : SLEEP); impact(t, u);
    if (awake) { BRUISE.visible = true; BRUISE.position.copy(hipW()); BRUISE.material.opacity = 0.5 * Math.exp(-(t - 0.95) * 1.2); }
    notes(t, t < 0.15); const c = W2(V(0.6, 1.1, -1.2), RO); shotCam(c.clone().add(V(0.55, 0.2, 1.9)).add(hand(t, t > 0.2 && t < 1.2 ? 6 : 1.5)), c.clone().add(V(0.05, 0.3, 0)), 52, 0);
    return { exposure: 1.1, bloom: 0.2, gfx: Q(t) }; },
  // 1 November 1954, Alabama: Ann naps on the couch while the radio plays; slow push-in
  (t, T) => { B(t, 'rm'); ann(t, { ...SLEEP, smile: 0.15 }); notes(t, true); const k = smooth(t / T.dur);
    const c = W2(V(0.35, 0.95, -1.3), RO); shotCam(c.clone().add(V(lerp(-0.4, -0.15, k), lerp(0.55, 0.35, k), lerp(3.2, 2.2, k))).add(hand(t, 1)), c.clone().add(V(0.15, 0.1, 0)), 46, 0);
    return { exposure: 1.1, gfx: gfxBox(chip('ANN HODGES', '#ffd23f', '#111', 54 * pop(t, 0.2)) + '<br><br>' + chip('NOVEMBER 1954 · ALABAMA', '#fff', '#111', 32 * pop(t, 0.6)), 8) }; },
  // 2 a meteorite punches down out of a clear sky into the roof of her small house
  (t, T) => { B(t, 'ex'); const hit = T.dur * 0.55; const k = clamp(t / hit); fireball(k < 1 ? smooth(k) * 0.4 + k * 0.6 : 1.0); if (t >= hit) { FIREBALL.visible = false; roofPuff(t - hit); RHOLE.visible = true; fireball(0.999); FIREBALL.visible = false; }
    const c = W2(V(0, 2.6, -2), EO); shotCam(c.clone().add(V(-4.5, -0.6, 19)).add(hand(t, t > hit && t < hit + 0.5 ? 10 : 2)), c.clone().add(V(-2.2, 3.4, 0)), 56, 0);
    return { exposure: 1.05, bloom: 0.6, gfx: t > 0.3 ? gfxBox(chip('METEORITE', '#ff7a20', '#fff', 58 * pop(t, 0.3)) + (t > hit ? '<br><br>' + chip('GRAPEFRUIT SIZE', '#fff', '#111', 42 * pop(t, hit)) : ''), 8) : '' }; },
  // 3 slow-motion replay, close on the radio: the rock bangs off the radio top (dent, radio shakes) and flies into her hip
  (t, T) => { B(t, 'rm'); const u = 0.18 + clamp(t / (T.dur * 0.85)) * 0.5; ann(t, SLEEP); impact(t, u, false);
    const hitHip = u > 0.6; if (hitHip) { BRUISE.visible = true; BRUISE.position.copy(hipW()); BRUISE.material.opacity = 0.5; }
    const c = W2(V(0.85, 0.85, -1.4), RO); shotCam(c.clone().add(V(1.25, 0.35, 1.5)).add(hand(t, 1)), c.clone().add(V(-0.05, 0.05, 0)), 44, 0);
    return { exposure: 1.1, gfx: gfxBox(chip('SLOW MOTION', '#fff', '#111', 36) + '<br><br>' + (u > 0.36 ? chip('OFF THE RADIO...', '#ffd23f', '#111', 46 * pop(u * T.dur, 0.36 * T.dur)) : '') + (hitHip ? '<br><br>' + chip('INTO HER HIP', '#d62839', '#fff', 50 * pop(t, (0.6 - 0.18) / 0.5 * T.dur * 0.85)) : ''), 8) }; },
  // 4 she wakes with a huge bruise; the space rock lies on the rug in front of her
  (t, T) => { B(t, 'rm'); holeOpen(); DENT.visible = true; ann(t, { blink: blinkAt(t + 0.4, 2.4), brow: 0.7, wide: 0.6, look: [0.2, -0.6], head: [-0.35, 0.15, 0], neck: [-0.2, 0.1, 0] }); ROCK.visible = true; ROCK.position.copy(FLOOR_SPOT); ROCK.rotation.set(1, 2, 0.5);
    
    const k = smooth(t / T.dur); const c = W2(V(0.55, 0.5, -1.05), RO); shotCam(c.clone().add(V(lerp(0.95, 0.8, k), lerp(0.1, 0.2, k), lerp(1.3, 1.1, k))).add(hand(t, 1)), c.clone().add(V(-0.1, -0.08, 0)), 50, 0);
    return { exposure: 1.1, gfx: ring(hipW(), '#b04ad0') + gfxBox(chip('HUGE BRUISE', '#7a2a8a', '#fff', 54 * pop(t, 0.2)) + (t > T.dur * 0.45 ? '<br><br>' + chip('ROCK FROM SPACE', '#fff', '#111', 44 * pop(t, T.dur * 0.45)) : ''), 8) }; },
  // 5 her landlady said the rock was hers, so Ann paid to keep it: the rock on the coffee table, bills drop down beside it; Ann looks on
  (t, T) => { B(t, 'rm'); holeOpen(); DENT.visible = true; ann(t, { blink: blinkAt(t + 0.2, 2.5), brow: -0.3, look: [0.3, -0.45], head: [-0.3, 0.2, 0] }); ROCK.visible = true; ROCK.position.set(0.05, 0.415 + 0.07, -0.1); ROCK.rotation.set(0.4, t * 0.3, 0.2); bills(t, T.dur * 0.45);
    const c = W2(V(0.2, 0.62, -0.6), RO); shotCam(c.clone().add(V(-0.75, 0.45, 1.65)).add(hand(t, 1)), c.clone().add(V(0.0, 0.0, 0)), 46, 0);
    return { exposure: 1.1, gfx: gfxBox(chip('LANDLADY: "IT\'S MINE!"', '#d62839', '#fff', 46 * pop(t, 0.2)) + (t > T.dur * 0.45 ? '<br><br>' + chip('SHE PAID $500 TO KEEP IT', '#2f9a4a', '#fff', 40 * pop(t, T.dur * 0.45)) : ''), 8) }; },
  // 6 the first person known to be hit by a meteorite: sunlight pours down through the hole onto her; camera tilts up from her to the hole
  (t, T) => { B(t, 'rm'); holeOpen(); BEAM.visible = true; DENT.visible = true; ann(t, { blink: blinkAt(t + 0.8, 2.6), brow: 0.4, look: [0.3, 0.7], head: [0.45, 0.25, 0], neck: [0.3, 0.1, 0] }); const k = smooth(range(t, 0.3, T.dur - 0.5));
    const c = W2(V(0.6, 1.0, -1.3), RO); shotCam(c.clone().add(V(-0.1, lerp(0.1, 0.25, k), 2.3)).add(hand(t, 1)), c.clone().add(V(lerp(-0.1, 0.15, k), lerp(0.1, 0.8, k), 0)), lerp(50, 60, k), 0);
    return { exposure: 1.1, bloom: 0.3, gfx: gfxBox(chip('THE FIRST PERSON EVER', '#ffd23f', '#111', 38 * pop(t, 0.2)) + '<br><br>' + chip('HIT BY A METEORITE', '#fff', '#111', 44 * pop(t, 0.5)), 8) }; },
  // 7 the same rock today in a museum case in Alabama; slow orbit, held ~2 s
  (t, T) => { B(t, 'mu'); MROCK.rotation.set(0.3, t * 0.25, 0.1); const a = lerp(0.5, -0.35, smooth(t / T.dur)); const c = W2(V(0, 1.2, 0), MO); const r = lerp(1.25, 0.95, smooth(t / T.dur));
    shotCam(c.clone().add(V(Math.sin(a) * r, 0.32, Math.cos(a) * r)).add(hand(t, 0.6)), c.clone().add(V(0, 0.02, 0)), 40, 0);
    return { exposure: 1.1, bloom: 0.25, gfx: gfxBox(chip('IN A MUSEUM TODAY', '#ffd23f', '#111', 42 * pop(t, 0.3)), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
