// "Why You Sigh Every Five Minutes" (What If). Facts: UCLA/Stanford 2016 (Feldman, Krasnow, Nature): we sigh about every 5 min (~12/h); a sigh is about
// twice a normal breath and re-opens collapsed alveoli (~half a billion); without sighing the lungs fail over time; the reflex starts in the brainstem.
// Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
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
const HEN = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(HEN.root);
const BRE = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(BRE.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fffe8);
HEN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x5d6b7c); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
BRE.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xf0a030); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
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
function base(t, w = 'lab') { if (typeof SACS !== 'undefined') { cx.visible = w === 'cx'; al.visible = w === 'al'; STEM.visible = false; lungs(0); } MIRG.visible = true; DAYG.visible = false; SH0.m.visible = true; HEN.root.visible = BRE.root.visible = AX.root.visible = false; xr.visible = w === 'xr'; lab.visible = w === 'lab'; dk.visible = w === 'dk'; faceKey.intensity = 0; TIP.visible = false; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DO YOU<br>SIGH SO MUCH?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }
function faceCam(t, P, dist, side = 0, up = 0, fov = 38, push = 0.15, k = 0) { const hp = P.headPos(); const f = P.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const d = dist * (1 - push * smooth(k)); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sd, side * d).add(V(0, up, 0)).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), fov, 0.02); return hp; }
const HSPOT = W2(V(0.3, 0, -0.35), LO), BSPOT = W2(V(-0.28, 0, -0.1), LO);
const henry = (t, clip = '56_07', from = 0.6, sp = 0.35, ry = -0.75) => place(HEN, t, HSPOT, ry, clip, from, sp);
// tracing: k 0..1 around the star on the main sheet, wobble w; red tip at the pen point
function trace(k, w) { SH0.set(k, w); const [px, py, nx, ny] = starAt(Math.min(k, 0.999)); const o = w * (26 * Math.sin(k * 97) + 18 * Math.sin(k * 211 + 1) + 10 * Math.sin(k * 433)); TIP.visible = k > 0; TIP.position.copy(dk.worldToLocal(sheetW(px + nx * o, py + ny * o))); }
// ======================= 4. X-ray chest world (ribs, lungs, diaphragm) =======================
const CO = V(0, -80, 0);
const cx = new THREE.Group(); cx.position.copy(CO); scene.add(cx);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#ff9a6a'); g.addColorStop(0.5, '#d0503a'); g.addColorStop(1, '#5a1a2a'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(255,220,200,0.16)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  cx.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
cx.add(new THREE.HemisphereLight(0xfff0e6, 0x502030, 1.7)); { const d = new THREE.DirectionalLight(0xffffff, 1.8); d.position.set(1, 2, 3); cx.add(d); }
const AN = await (await fetch('./assets/anat/chest.json')).json(); const ABIN = await (await fetch('./assets/anat/chest.bin')).arrayBuffer();
const MATS = {
  bone: new THREE.MeshStandardMaterial({ color: 0xf2f8ff, emissive: 0x9cc8ff, emissiveIntensity: 0.45, roughness: 0.4 }),
  lung: new THREE.MeshStandardMaterial({ color: 0xff9fb0, emissive: 0xff5a7a, emissiveIntensity: 0.25, transparent: true, opacity: 0.4, depthWrite: false, roughness: 0.6 }),
  diaphragm: new THREE.MeshStandardMaterial({ color: 0xff6a4a, emissive: 0xff3a1a, emissiveIntensity: 0.35, transparent: true, opacity: 0.85, roughness: 0.5, side: THREE.DoubleSide }),
  airway: new THREE.MeshStandardMaterial({ color: 0x9ff0ff, emissive: 0x3fd0ff, emissiveIntensity: 0.5, roughness: 0.4 }) };
const chest = new THREE.Group(); cx.add(chest); const ORG = { diaphragm: null, lungs: [], airway: [] };
for (const p of AN.parts) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ABIN, p.off, p.n * 3), 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, MATS[p.kind]); m.userData.noClip = true; chest.add(m); if (p.kind === 'diaphragm') ORG.diaphragm = m; if (p.kind === 'lung') ORG.lungs.push(m); if (p.kind === 'airway') ORG.airway.push(m); if (p.kind === 'lung') m.renderOrder = 2; }
const DTOP = -0.031;
function spasmD(k) { const d = ORG.diaphragm; d.scale.set(1, 1 - 0.18 * k, 1); d.position.y = DTOP * 0.18 * k - 0.03 * k; MATS.diaphragm.emissiveIntensity = 0.35 + 1.4 * k;
  for (const l of ORG.lungs) { l.scale.set(1 + 0.03 * k, 1 + 0.06 * k, 1 + 0.03 * k); l.position.y = -0.012 * k; } }
for (const m of ORG.lungs) m.userData.noClip = true;
// k = 0 normal .. 1 big sigh (lungs swell, diaphragm drops); dim = collapsed / failing look
function lungs(k, dim = 0) { const d = ORG.diaphragm; d.scale.set(1, 1 - 0.2 * k, 1); d.position.y = -0.035 * k; for (const l of ORG.lungs) { l.scale.set(1 + 0.08 * k, 1 + 0.1 * k, 1 + 0.08 * k); l.position.y = -0.015 * k; }
  MATS.lung.color.setHex(dim > 0 ? 0x9a8f98 : 0xff9fb0); MATS.lung.emissive.setHex(dim > 0 ? 0x303038 : 0xff5a7a); MATS.lung.emissiveIntensity = 0.25 + 0.6 * k * (1 - dim); MATS.lung.opacity = 0.4 + 0.25 * Math.max(0, k) + 0.35 * dim; MATS.diaphragm.color.setHex(dim > 0 ? 0x8a8086 : 0xff6a4a); MATS.diaphragm.emissive.setHex(dim > 0 ? 0x202024 : 0xff3a1a); }
// ======================= 5. alveoli macro (a bunch of pink air sacs at the end of a tiny airway) =======================
const AO = V(0, -120, 0);
const al = new THREE.Group(); al.position.copy(AO); scene.add(al);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 500, 40, 256, 512, 700); g.addColorStop(0, '#ffb8a8'); g.addColorStop(1, '#a03850'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  al.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  al.add(new THREE.HemisphereLight(0xfff0f0, 0x803040, 2.0)); const d = new THREE.DirectionalLight(0xffffff, 2.0); d.position.set(1, 2, 3); al.add(d); }
const SACS = []; { let sd = 5; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647; const sm = () => new THREE.MeshPhysicalMaterial({ color: 0xff8a9a, emissive: 0xff4060, emissiveIntensity: 0.25, roughness: 0.35, clearcoat: 0.8, transparent: true, opacity: 0.85 });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 0.8, 20), new THREE.MeshPhysicalMaterial({ color: 0xff9aa8, roughness: 0.4, clearcoat: 0.6 })); tube.position.set(0, 0.55, 0); al.add(tube);
  for (let i = 0; i < 26; i++) { const a = R() * 6.28, r = 0.05 + R() * 0.17, y = -0.05 - R() * 0.3; const m = new THREE.Mesh(new THREE.SphereGeometry(0.06 + R() * 0.03, 24, 16), sm()); m.position.set(Math.cos(a) * r, 0.15 + y, Math.sin(a) * r); al.add(m); SACS.push(m); } }
const FLAT = SACS.map((m, i) => [i, m.position.z - Math.abs(m.position.x) * 1.5]).sort((a, b) => b[1] - a[1]).slice(0, 5).map(a => a[0]);
// collapse 0..1 flattens the FLAT sacs (grey, squashed); pop 0..1 re-inflates them with an overshoot
function sacs(t, collapse = 0, pop = 0) { SACS.forEach((m, i) => { const f = FLAT.indexOf(i) >= 0 ? clamp(collapse - back(pop) * collapse) : 0; const br = 1 + 0.03 * Math.sin(t * 2 + i);
  m.scale.set(br * (1 + 0.1 * f), br * (1 - 0.55 * f), br * (1 + 0.1 * f)); m.material.color.setHex(f > 0.3 ? 0xa86878 : 0xff8a9a); m.material.emissiveIntensity = f > 0.3 ? 0.05 : 0.25 + (FLAT.indexOf(i) >= 0 ? 0.6 * Math.exp(-Math.max(0, pop - 0.5) * 4) * (pop > 0.3 ? 1 : 0) : 0); }); }
const STEM = partMesh(/medulla|pons/i, new THREE.MeshPhysicalMaterial({ color: 0xffd23f, emissive: 0xffb000, emissiveIntensity: 1.0, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.95, depthWrite: false }));
const SPOT = W2(V(0.35, 0, -0.45), LO);
const girl = (t, sighK = 0, ry = -0.3) => place(BRE, t, SPOT, ry, '56_07', 0.6, 0.35, { spine: [0.08 * sighK, 0, 0], chest: [0.18 * sighK, 0, 0], neck: [-0.1 * sighK, 0, 0], head: [-0.15 * sighK, 0, 0] });
const sighCurve = (t, at, d = 1.4) => { const u = (t - at) / d; return u < 0 || u > 1 ? 0 : Math.sin(Math.PI * Math.min(1, u * 1.6)) * (u < 0.62 ? 1 : 1 - (u - 0.62) / 0.38); };
const cCam = (pos, look, fov = 36, roll = 0) => shotCam(pos.clone().add(CO), look.clone().add(CO), fov, roll);
const aCam = (pos, look, fov = 40, roll = 0) => shotCam(pos.clone().add(AO), look.clone().add(AO), fov, roll);
const FN = [
  // 0 HOOK: X-ray chest, the lungs swell into a big sigh (frame 1 moving), 12x AN HOUR
  (t, T) => { base(t, 'cx'); lungs(Math.max(0, Math.sin(Math.min(1, t / 1.6) * Math.PI)) * 1.0 + 0.15 * Math.sin(t * 3)); const k = 1 - Math.exp(-t * 2);
    cCam(L3(V(0.25, 0.05, 0.85), V(0.15, 0.03, 0.65), k).add(hand(t, 2)), V(0, -0.01, 0), 38, 0.04 * (1 - k));
    return { exposure: 1.05, bloom: 0.7, gfx: Q(t) + (t > 1.2 ? gfxBox(chip('12× AN HOUR', '#fff', '#c8323a', 62 * pop(t, 1.2)), 22) : '') }; },
  // 1 your lungs hold about half a billion tiny air sacs: macro of the alveoli bunch, counter
  (t, T) => { base(t, 'al'); sacs(t); const n = Math.round(500000000 * Math.pow(smooth(range(t, 0.1, T.dur * 0.75)), 0.7));
    aCam(L3(V(0.4, 0.1, 1.1), V(0.3, 0.06, 0.85), smooth(t / T.dur)).add(hand(t, 2)), V(0, 0.02, 0), 40, 0.03);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip(n.toLocaleString('en-US'), '#ffd23f', '#111', 66) + `<div style="font:900 44px Montserrat,Cap,sans-serif;color:#fff;-webkit-text-stroke:4px #000;paint-order:stroke fill;margin-top:10px">AIR SACS</div>`, 8) }; },
  // 2 some slowly collapse, like flat balloons: five sacs squash and turn grey
  (t, T) => { base(t, 'al'); sacs(t, smooth(range(t, 0.2, T.dur * 0.7)));
    aCam(L3(V(-0.3, 0.0, 1.0), V(-0.22, 0.0, 0.85), smooth(t / T.dur)).add(hand(t, 2)), V(0, -0.02, 0), 40, -0.03);
    return { exposure: 1.05, bloom: 0.4, gfx: gfxBox(chip('COLLAPSED', '#555', '#fff', 70 * pop(t, 0.3)), 8) }; },
  // 3 so every five minutes your brainstem fires a sigh: X-ray head, the brainstem flashes gold
  (t, T) => { base(t, 'xr'); xHead(t, { out: 0, glow: 0 }); HIPPO.visible = false; STEM.visible = true; STEM.material.emissiveIntensity = 0.6 + 1.2 * Math.max(0, Math.sin(t * 5));
    xCam(L3(V(0.5, -0.12, 0.25), V(0.38, -0.1, 0.18), smooth(t / T.dur)).add(hand(t, 2)), V(0, -0.06, -0.02), 36, 0.03);
    return { exposure: 1.05, bloom: 0.8, gfx: gfxBox(chip('BRAINSTEM: SIGH!', '#ffd23f', '#111', 58 * pop(t, 0.05)) + '<br><br>' + chip('EVERY 5 MIN', '#fff', '#111', 50), 8) }; },
  // 4 it pulls in twice a normal breath and pops them back open: X-ray lungs balloon -> sacs pop back to pink
  (t, T) => { const cut = T.dur * 0.45;
    if (t < cut) { base(t, 'cx'); lungs(smooth(range(t, 0.05, cut * 0.8))); cCam(L3(V(-0.2, 0.0, 0.8), V(-0.14, 0.0, 0.62), smooth(t / cut)).add(hand(t, 2)), V(0, -0.01, 0), 38, -0.03);
      return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('2× A BREATH', '#2f8ae0', '#fff', 68 * pop(t, 0.05)), 8) }; }
    const u = t - cut; base(t, 'al'); sacs(t, 1, smooth(range(u, 0.1, 0.7))); aCam(L3(V(0.3, 0.0, 0.7), V(0.24, 0.0, 0.58), smooth(u / (T.dur - cut))).add(hand(t, 2)), V(0, -0.02, 0), 40, 0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('POP! OPEN', '#ff4d6d', '#fff', 72 * pop(u, 0.4)), 8) }; },
  // 5 without it your lungs would slowly fail: X-ray lungs go grey and small
  (t, T) => { base(t, 'cx'); lungs(-0.25 * smooth(t / T.dur), smooth(range(t, 0.2, 0.6)));
    cCam(L3(V(0.1, 0.06, 0.72), V(0.07, 0.05, 0.58), smooth(t / T.dur)).add(hand(t, 2)), V(0, 0.0, 0), 38, 0.02);
    return { exposure: 1.0, bloom: 0.3, gfx: gfxBox(chip('LUNGS FAIL', '#c8323a', '#fff', 72 * pop(t, 0.2)), 8) }; },
  // 6 that sigh isn't drama, it's maintenance: she sighs (chest lifts, eyes close) then smiles
  (t, T) => { base(t, 'lab'); const sk = sighCurve(t, 0.1, 1.5); girl(t, sk); BRE.setFace({ blink: sk > 0.4 ? 1 : blinkAt(t + 0.7), smile: t > 1.4 ? 0.6 : 0, brow: 0.3 * sk, look: [0, 0] }); key(BRE, V(0.5, 0.3, 0.6));
    faceCam(t, BRE, 0.9, 0.15, -0.06, 38, 0.15, t / T.dur);
    return { exposure: 1.05, gfx: gfxBox(t < T.dur * 0.5 ? chip('"SIGH..."', '#fff', '#111', 66 * pop(t, 0.05)) : chip('MAINTENANCE ✓', '#2fbf5a', '#fff', 58 * pop(t, T.dur * 0.5)), 8) }; },
  // 7 and right now, you... (loops into the hook): her face, she starts another sigh
  (t, T) => { base(t, 'lab'); const sk = sighCurve(t, 0.4, 1.6); girl(t, sk, -0.2); BRE.setFace({ blink: sk > 0.5 ? 1 : blinkAt(t + 1.4), smile: 0.2, look: [0, 0] }); key(BRE, V(0.5, 0.3, 0.6));
    faceCam(t, BRE, 0.85, 0.1, -0.04, 38, 0.2, t / T.dur); return { exposure: 1.05 }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.6, 0.86]], 1: [[1.6, 0.88]], 3: [[1.4, 0.88]], 4: [[1.3, 0.9]], 5: [[1.5, 0.88]], 6: [[1.4, 0.88]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE, HEAD };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
