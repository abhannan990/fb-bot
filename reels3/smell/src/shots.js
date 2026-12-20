// "The Woman Who Can Smell Parkinson's" (What If). Facts: Smithsonian 2019, CBS News, Scientific American: Joy Milne noticed a musky smell on her husband
// Les ~12 years before his Parkinson's diagnosis; Tilo Kunath (Edinburgh) tested her with 12 worn T-shirts: she picked all 6 Parkinson's shirts + 1 more,
// whose wearer was diagnosed 8 months later; the odour is in sebum -> skin-swab test (ACS Central Science 2019). Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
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
const WANT = ['bw_headshake', 'pa_nod'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_mom', 'real_grandpa'], okClips);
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
  const wm = std(0xf3dcc4, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.4], 0], [[-2.2, 1.6, 0], Math.PI / 2], [[2.2, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; lab.add(m); }
  const wood = std(0x8a5a32, { roughness: 0.55 }); const rail = new THREE.Mesh(new THREE.BoxGeometry(10, 0.9, 0.02), wood); rail.position.set(0, 0.45, -1.39); lab.add(rail);
  lab.add(prop('wooden_bookshelf_worn', [-1.45, 0, -1.15], 0, 1.0), prop('WoodenChair_01', [1.35, 0, -0.55], -0.6, 1.0));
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
const HEN = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(HEN.root);
const BRE = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(BRE.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fffe8);
HEN.root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (/nipple/i.test(m.name)) { m.colorWrite = false; m.depthWrite = false; }
  if (o.isMesh && /pants_wool|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.aoMap = null; o.material.roughnessMap = null; o.material.color.set(/sweater/i.test(o.name) ? 0x3f6a4a : 0x3a3a44); o.material.roughness = 0.85;
    if (/sweater/i.test(o.name)) o.material.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += objectNormal * 0.006;'); }; o.material.needsUpdate = true; } });
BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x8a4a7a); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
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
const SPLIT = /hippocamp|precentral|cerebellum/i;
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
function base(t, w = 'lab') { if (typeof WISP !== 'undefined') { wisps(0, V(), V(), false); smellXray(0, 0); tl.visible = w === 'tl'; } MIRG.visible = true; DAYG.visible = false; SH0.m.visible = true; HEN.root.visible = BRE.root.visible = AX.root.visible = false; xr.visible = w === 'xr'; lab.visible = w === 'lab'; dk.visible = w === 'dk'; faceKey.intensity = 0; TIP.visible = false; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">SHE SMELLED<br>A DISEASE?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
function faceCam(t, P, dist, side = 0, up = 0, fov = 38, push = 0.15, k = 0) { const hp = P.headPos(); const f = P.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const d = dist * (1 - push * smooth(k)); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sd, side * d).add(V(0, up, 0)).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), fov, 0.02); return hp; }
const HSPOT = W2(V(0.3, 0, -0.35), LO), BSPOT = W2(V(-0.28, 0, -0.1), LO);
const henry = (t, clip = '56_07', from = 0.6, sp = 0.35, ry = -0.75) => place(HEN, t, HSPOT, ry, clip, from, sp);
// tracing: k 0..1 around the star on the main sheet, wobble w; red tip at the pen point
function trace(k, w) { SH0.set(k, w); const [px, py, nx, ny] = starAt(Math.min(k, 0.999)); const o = w * (26 * Math.sin(k * 97) + 18 * Math.sin(k * 211 + 1) + 10 * Math.sin(k * 433)); TIP.visible = k > 0; TIP.position.copy(dk.worldToLocal(sheetW(px + nx * o, py + ny * o))); }
// ======================= 4. smell lab: a rail of 12 worn T-shirts with number tags (white lab, bright) =======================
const TO = V(120, 0, 0);
const tl = new THREE.Group(); tl.position.copy(TO); scene.add(tl);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xd9dee4, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; tl.add(fl);
  const wl = new THREE.Mesh(new THREE.PlaneGeometry(12, 4), std(0xeef3f6, { roughness: 0.9 })); wl.position.set(0, 2, -1.2); tl.add(wl);
  const stripe = new THREE.Mesh(new THREE.PlaneGeometry(12, 0.12), std(0x2f8ae0)); stripe.position.set(0, 1.0, -1.19); tl.add(stripe);
  const s = new THREE.DirectionalLight(0xffffff, 2.2); s.position.set(1, 5, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); tl.add(s, s.target);
  tl.add(new THREE.HemisphereLight(0xffffff, 0x9aa8b4, 1.9)); }
const RAILY = 1.75, RAILZ = -0.6, NS = 12, GAP = 0.36;
{ const m = std(0xc0c6cc, { metalness: 0.85, roughness: 0.25 }); const r = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, NS * GAP + 0.4, 16), m); r.rotation.z = Math.PI / 2; r.position.set(0, RAILY, RAILZ); tl.add(r);
  for (const x of [-(NS * GAP) / 2 - 0.2, (NS * GAP) / 2 + 0.2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, RAILY, 12), m); p.position.set(x, RAILY / 2, RAILZ); tl.add(p); } }
const shirtShape = (() => { const sh = new THREE.Shape(); const P = [[-0.09, 0], [0.09, 0], [0.09, 0.3], [0.13, 0.27], [0.2, 0.36], [0.12, 0.44], [0.05, 0.46], [0.0, 0.43], [-0.05, 0.46], [-0.12, 0.44], [-0.2, 0.36], [-0.13, 0.27], [-0.09, 0.3]];
  P.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y)); sh.closePath(); const g = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 2 }); g.translate(0, -0.46, -0.006); return g; })();
const SHIRTS = []; const SCOL = [0x6fa8dc, 0xf4f4f4, 0xe8c07a, 0x9fc98a, 0xd8d8e8, 0xf0a8a0, 0xb8b8b8, 0x8ec8d8, 0xf6e6b0, 0xc8a8d8, 0xa8d8b8, 0xe0b8a0];
for (let i = 0; i < NS; i++) { const g = new THREE.Group(); g.position.set(-((NS - 1) * GAP) / 2 + i * GAP, RAILY - 0.03, RAILZ); tl.add(g);
  const mat = new THREE.MeshStandardMaterial({ color: SCOL[i], roughness: 0.9, emissive: 0x000000 }); const m = new THREE.Mesh(shirtShape, mat); m.castShadow = true; g.add(m);
  const hk = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.003, 6, 16, Math.PI), std(0x888c90, { metalness: 0.8 })); hk.position.y = 0.0; g.add(hk);
  const [c, x] = canvas(128, 128); x.fillStyle = '#fff'; x.beginPath(); x.arc(64, 64, 60, 0, 7); x.fill(); x.fillStyle = '#111'; x.font = `900 70px ${FONT}`; x.textAlign = 'center'; x.fillText(String(i + 1), 64, 88);
  const tag = new THREE.Mesh(new THREE.CircleGeometry(0.035, 24), new THREE.MeshBasicMaterial({ map: tx(c) })); tag.position.set(0, -0.12, 0.02); g.add(tag);
  SHIRTS.push({ g, mat }); }
const PICK = [1, 3, 4, 7, 9, 11], EXTRA = 6;   // six Parkinson's shirts (0-based) + the extra one
function shirts(t, k = 0, extra = 0, red = 1) { SHIRTS.forEach((s, i) => { s.g.rotation.y = 0.05 * Math.sin(t * 1.3 + i); const on = PICK.indexOf(i) >= 0 && PICK.indexOf(i) < k * 6.99;
  const ex = i === EXTRA && extra > 0; s.mat.color.setHex(on || (ex && red) ? 0xe8303a : ex ? 0xffa020 : SCOL[i]); s.mat.emissive.setHex(on || ex ? 0x601010 : 0x000000); s.mat.emissiveIntensity = on || ex ? 0.4 + 0.3 * Math.sin(t * 8) : 0; }); }
// smell wisps: soft musky puffs drifting from a point to a target (nose)
const WISP = []; for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffc860, toneMapped: false, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending })); m.userData = { ph: i / 16, noClip: true }; m.visible = false; scene.add(m); WISP.push(m); }
function wisps(t, from, to, on = true, size = 0.025) { for (const m of WISP) { m.visible = on; if (!on) continue; const u = (t * 0.45 + m.userData.ph) % 1; const p = from.clone().lerp(to, u); p.y += 0.06 * Math.sin(u * 3.14) + 0.01 * Math.sin(t * 3 + m.userData.ph * 20); p.x += 0.02 * Math.sin(t * 2 + m.userData.ph * 13);
  m.position.copy(p); m.scale.setScalar(size * (0.6 + 0.8 * u)); m.material.opacity = 0.8 * Math.sin(u * 3.14); } }
// smell into the X-ray head: puffs go up the nose to the smell centre behind the eyes (frontal lobe glows)
const NOSE = toL(0, -215, 1525), OLF = toL(0, -150, 1555);
// swab test: cotton swab + sample tube on a tray (lab)
const SWAB = (() => { const g = new THREE.Group(); g.position.set(3.0, 0.0, 0.3); tl.add(g); const tray = new THREE.Mesh(new RoundedBoxGeometry(0.5, 0.02, 0.32, 2, 0.006), std(0x2f6ab0)); tray.position.set(0, 0.9, 0.2); g.add(tray);
  const tbl = new THREE.Mesh(new RoundedBoxGeometry(1.2, 0.05, 0.6, 2, 0.01), std(0xe8ecf0, { roughness: 0.4 })); tbl.position.set(0, 0.865, 0.2); tbl.receiveShadow = true; g.add(tbl);
  for (const x of [-0.55, 0.55]) for (const z of [-0.05, 0.45]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.84, 8), std(0x9aa4ae, { metalness: 0.6 })); l.position.set(x, 0.42, z); g.add(l); }
  const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.15, 8), std(0xf8f4ea)); stick.rotation.z = Math.PI / 2; stick.position.set(-0.08, 0.918, 0.22); g.add(stick);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.009, 14, 10), std(0xffffff, { roughness: 1 })); tip.scale.set(1.6, 1, 1); tip.position.set(-0.155, 0.918, 0.22); g.add(tip);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.11, 18), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 0.6, roughness: 0.1, transparent: true, opacity: 0.6 })); tube.position.set(0.1, 0.97, 0.2); g.add(tube);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.02, 18), std(0xc8323a)); cap.position.set(0.1, 1.035, 0.2); g.add(cap);
  return g; })();
const SPOT = W2(V(0.35, 0, -0.45), LO), LSPOT = W2(V(-0.25, 0, -0.55), LO);
const joy = (t, at = SPOT, ry = -0.3, extra = {}) => place(BRE, t, at, ry, '56_07', 0.6, 0.35, extra);
const les = (t, ry = 0.35) => place(HEN, t, LSPOT, ry, '56_07', 1.2, 0.35);
const smellXray = (t, g) => { frontM.color.setHex(g > 0 ? 0xffd07a : 0xffb0c4); frontM.emissive.setHex(g > 0 ? 0xffa020 : 0xff6a90); frontM.emissiveIntensity = 0.3 + g * (1.4 + 0.4 * Math.sin(t * 9)); frontM.opacity = 0.4 + 0.5 * g; brainM.opacity = g > 0 ? 0.18 : 0.26; };
const FN = [
  // 0 HOOK: X-ray head, musky puffs stream up the nose and the smell centre behind the eyes flares gold, yellow question
  (t, T) => { base(t, 'xr'); xHead(t, { out: 0, glow: 0 }); HIPPO.visible = false; smellXray(t, smooth(range(t, 0.3, 0.6))); wisps(t, hW(NOSE.clone().add(V(0, -0.04, 0.12))), hW(OLF), true, 0.011);
    const k = 1 - Math.exp(-t * 2.2); xCam(L3(V(0.55, 0.0, 0.5), V(0.38, -0.01, 0.34), k).add(hand(t, 2)), V(0, -0.02, 0.04), 36, 0.05 * (1 - k));
    return { exposure: 1.05, bloom: 0.8, gfx: Q(t) }; },
  // 1 Joy noticed her husband Les had a new musky smell: home, Les in his green sweater, Joy leans in, musky puffs drift from his neck to her
  (t, T) => { base(t, 'lab'); les(t, 0.5); const lean = smooth(range(t, 0.2, 1.0)); joy(t, W2(V(0.3, 0, -0.35), LO), -0.9, { spine: [-0.25 * lean, 0, 0], neck: [0.1 * lean, 0, 0] });
    BRE.setFace({ brow: 0.5, worry: 0.3 * lean, blink: blinkAt(t + 0.4), look: [-0.3, -0.1] }); HEN.setFace({ smile: 0.3, blink: blinkAt(t + 1.2), look: [0, 0] });
    const cut = T.dur * 0.5; wisps(t, HEN.headPos().add(V(0.05, -0.18, 0)), BRE.headPos().add(V(-0.05, -0.04, 0.03)), t < cut, 0.02); key(BRE, V(0.3, 0.3, 0.6)); if (t < cut) shotCam(L3(W2(V(0.1, 1.55, 1.5), LO), W2(V(0.08, 1.53, 1.25), LO), smooth(t / cut)).add(hand(t, 2)), W2(V(0.05, 1.42, -0.45), LO), 40, 0.02);
    else faceCam(t, BRE, 0.75, 0.3, -0.04, 38, 0.15, (t - cut) / (T.dur - cut));
    return { exposure: 1.05, gfx: gfxBox(t < cut ? chip('JOY MILNE', '#8a4a7a', '#fff', 66 * pop(t, 0.05)) : chip('"A MUSKY SMELL?"', '#c8a050', '#111', 56 * pop(t, cut)), 8) }; },
  // 2 years later he was diagnosed with Parkinson's: Les's face, years tick +12
  (t, T) => { base(t, 'lab'); les(t, 0.25); HEN.setFace({ worry: 0.6, brow: 0.3, blink: blinkAt(t + 0.6), look: [0, -0.1] }); key(HEN, V(0.5, 0.3, 0.6));
    faceCam(t, HEN, 0.9, 0.2, -0.04, 38, 0.15, t / T.dur); const y = Math.round(12 * smooth(range(t, 0.1, T.dur * 0.55)));
    return { exposure: 1.05, gfx: gfxBox(t < T.dur * 0.6 ? chip(`+${y} YEARS`, '#fff', '#111', 76) : chip("PARKINSON'S", '#c8323a', '#fff', 64 * pop(t, T.dur * 0.6)), 8) }; },
  // 3 scientists tested her with twelve worn T-shirts: the lab rail of 12 numbered shirts, camera tracks along
  (t, T) => { base(t, 'tl'); shirts(t, 0); const k = smooth(t / T.dur);
    shotCam(W2(V(lerp(-1.2, 0.9, k), 1.5, 1.35), TO).add(hand(t, 2)), W2(V(lerp(-0.9, 0.7, k), 1.45, RAILZ), TO), 42, 0.02);
    return { exposure: 1.05, gfx: gfxBox(chip('12 WORN SHIRTS', '#2f8ae0', '#fff', 64 * pop(t, 0.05)), 8) }; },
  // 4 she picked all six Parkinson's shirts plus one more: Joy sniffs along the rail, shirts light up red one by one + one amber
  (t, T) => { base(t, 'tl'); const k = smooth(range(t, 0.1, T.dur * 0.7)); shirts(t, k, t > T.dur * 0.75 ? 1 : 0, 0);
    const jx = lerp(-1.4, 0.8, k); joy(t, W2(V(jx, 0, RAILZ + 0.42), TO), Math.PI, { spine: [-0.2, 0, 0], neck: [0.15, 0, 0] }); BRE.setFace({ blink: blinkAt(t + 0.2), look: [0, 0] });
    if (t > T.dur * 0.75) shotCam(W2(V(-2.4, 1.75, 1.3), TO).add(hand(t, 2)), W2(V(0.2, 1.3, RAILZ), TO), 50, 0.02); else { const hp = BRE.headPos(); const f = BRE.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x); shotCam(hp.clone().addScaledVector(sd, 0.7).addScaledVector(f, -0.3).add(V(0, 0.04, 0)).add(hand(t, 2)), hp.clone().addScaledVector(f, 0.12).add(V(0, -0.1, 0)), 48, 0.02); }
    const n = Math.min(6, Math.floor(k * 6.99)); return { exposure: 1.05, gfx: gfxBox(t > T.dur * 0.75 ? chip('6 / 6 + ONE MORE?', '#ffa020', '#111', 54 * pop(t, T.dur * 0.75)) : chip(`PARKINSON'S: ${n}`, '#c8323a', '#fff', 60), 8) }; },
  // 5 eight months later that person was diagnosed too: close on shirt 7 (amber -> red), +8 MONTHS
  (t, T) => { base(t, 'tl'); const red = t > T.dur * 0.5 ? 1 : 0; shirts(t, 1, 1, red); const sp = SHIRTS[EXTRA].g.getWorldPosition(V());
    shotCam(L3(sp.clone().add(V(0.25, -0.15, 0.8)), sp.clone().add(V(0.18, -0.15, 0.6)), smooth(t / T.dur)).add(hand(t, 2)), sp.clone().add(V(0, -0.22, 0)), 40, 0.02);
    return { exposure: 1.05, gfx: gfxBox(red ? chip('DIAGNOSED TOO', '#c8323a', '#fff', 62 * pop(t, T.dur * 0.5)) : chip('+8 MONTHS', '#fff', '#111', 76 * pop(t, 0.05)), 8) }; },
  // 6 her nose led to a new skin swab test: the swab + sample tube on the lab table -> X-ray smell centre glowing
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t, 'tl'); shirts(t, 1, 1, 1); const c = W2(V(2.97, 0.93, 0.52), TO); shotCam(L3(c.clone().add(V(0.02, 0.5, 0.75)), c.clone().add(V(0.02, 0.42, 0.62)), smooth(t / cut)).add(hand(t, 1)), c.clone().add(V(0.02, 0.03, 0)), 40, 0.02);
      return { exposure: 1.05, gfx: gfxBox(chip('SKIN SWAB TEST', '#2fbf5a', '#fff', 62 * pop(t, 0.05)), 8) }; }
    const u = t - cut; base(t, 'xr'); xHead(t, { out: 0, glow: 0 }); HIPPO.visible = false; smellXray(t, 1); wisps(t, hW(NOSE.clone().add(V(0, -0.04, 0.12))), hW(OLF), true, 0.01);
    xCam(L3(V(-0.45, 0.02, 0.42), V(-0.34, 0.01, 0.32), smooth(u / (T.dur - cut))).add(hand(t, 2)), V(0, -0.02, 0.03), 36, -0.03);
    return { exposure: 1.05, bloom: 0.8, gfx: gfxBox(chip('SUPER SMELLER', '#ffa020', '#111', 62 * pop(u, 0.05)), 9) }; },
  // 7 all because this woman... (loops into the hook): Joy's face, she breathes in
  (t, T) => { base(t, 'lab'); joy(t, SPOT, -0.2); BRE.setFace({ smile: 0.4, blink: blinkAt(t + 1.4), look: [0, 0] }); key(BRE, V(0.5, 0.3, 0.6));
    faceCam(t, BRE, 0.85, 0.1, -0.03, 38, 0.2, t / T.dur); return { exposure: 1.05 }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.6, 0.86]], 1: [[1.7, 0.88]], 2: [[1.4, 0.88]], 3: [[1.3, 0.88]], 5: [[1.3, 0.86]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE, HEAD };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
