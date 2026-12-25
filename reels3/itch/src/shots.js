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
const WANT = ['13_04', '56_07', 'kimodo/cv_shiver', 'kimodo/fb_shrug'];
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
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">WHY DO MOSQUITO<br>BITES ITCH?</div>`;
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


// ======================= GOOSE reel: what goosebumps really are (arrector pili, piloerection) =======================
const rm = new THREE.Group();
const rnd = (x) => { const v = Math.sin(x) * 43758.5453; return v - Math.floor(v); };
// ---- macro skin world: skin surface with follicles; bumps rise and hairs stand up with k ----
const MO = V(600, 0, 0); const mk = new THREE.Group(); mk.position.copy(MO); scene.add(mk);
mk.add(new THREE.HemisphereLight(0xfff0e6, 0x8a6a60, 1.6)); { const d = new THREE.DirectionalLight(0xfff2e2, 2.2); d.position.set(-1.4, 0.9, 0.5); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -1, right: 1, top: 1, bottom: -1 }); mk.add(d, d.target); const r = new THREE.DirectionalLight(0xbfd8ff, 0.8); r.position.set(1, 0.6, -1); mk.add(r); }
skyDome(mk, '#2a1a1e', '#4a2e30', '#2a1a1e');
const SKW = 1.3, SKD = 2.2; const skinGeo = new THREE.PlaneGeometry(SKW, SKD, 180, 300); skinGeo.rotateX(-Math.PI / 2);
const FOL = []; for (let i = 0; i < 14; i++) for (let j = 0; j < 24; j++) FOL.push(V(-SKW / 2 + (i + 0.5) * SKW / 14 + (rnd(i * 7 + j) - 0.5) * 0.04, 0, -SKD / 2 + (j + 0.5) * SKD / 24 + (rnd(i * 3 + j * 5) - 0.5) * 0.04));
const SKP = skinGeo.attributes.position; const SKWT = new Float32Array(SKP.count);
for (let v = 0; v < SKP.count; v++) { const x = SKP.getX(v), z = SKP.getZ(v); let best = 0; for (const f of FOL) { const d2 = (x - f.x) ** 2 + (z - f.z) ** 2; if (d2 < 0.003) best = Math.max(best, Math.exp(-d2 / 0.0005)); } SKWT[v] = best; }
const skinTex = (() => { const [c, x] = canvas(1024, 1024); x.fillStyle = '#f2c4ae'; x.fillRect(0, 0, 1024, 1024); for (let i = 0; i < 4000; i++) { x.fillStyle = `rgba(${190 + rnd(i) * 30},${120 + rnd(i * 2) * 30},${100 + rnd(i * 3) * 20},${0.10 + rnd(i * 5) * 0.12})`; x.beginPath(); x.arc(rnd(i * 7) * 1024, rnd(i * 11) * 1024, 1 + rnd(i * 13) * 3, 0, 7); x.fill(); }
  x.strokeStyle = 'rgba(190,120,100,0.10)'; x.lineWidth = 1.0; for (let i = 0; i < 0; i++) { x.beginPath(); const y = rnd(i * 17) * 1024; x.moveTo(0, y); for (let k = 0; k < 8; k++) x.lineTo(k * 146, y + (rnd(i * 3 + k) - 0.5) * 60); x.stroke(); } const t2 = tx(c); t2.wrapS = t2.wrapT = THREE.RepeatWrapping; t2.repeat.set(1.2, 2); return t2; })();
const SKIN = new THREE.Mesh(skinGeo, new THREE.MeshPhysicalMaterial({ map: skinTex, color: 0xffe6dc, roughness: 0.55, clearcoat: 0.15, sheen: 0.4, sheenColor: new THREE.Color(0xffc0a0) })); SKIN.receiveShadow = true; SKIN.userData.noClip = true; mk.add(SKIN);
const HAIRS = []; { const hm = std(0x5a3e2c, { roughness: 0.5 }); const hg = new THREE.CylinderGeometry(0.0008, 0.0016, 0.08, 6); hg.translate(0, 0.05, 0);
  FOL.forEach((f, i) => { const h = new THREE.Mesh(hg, hm); h.position.copy(f); h.userData = { noClip: true, ry: 0.3 + (rnd(i * 9) - 0.5) * 0.5, lie: 1.32 + rnd(i * 4) * 0.12, up: 0.12 + rnd(i * 6) * 0.2 }; h.castShadow = true; mk.add(h); HAIRS.push(h); }); }
let skinK = -1;
function goose(k) { if (Math.abs(k - skinK) > 0.002) { for (let v = 0; v < SKP.count; v++) SKP.setY(v, SKWT[v] * 0.03 * k); SKP.needsUpdate = true; skinGeo.computeVertexNormals(); skinK = k; }
  HAIRS.forEach(h => { const tilt = lerp(h.userData.lie, h.userData.up, k); h.rotation.set(0, h.userData.ry, 0); h.rotateX(-tilt); h.position.y = 0.03 * k; }); }
// ---- skin cross-section world: epidermis / dermis / fat block, one follicle with its hair and its tiny muscle ----
const XO2 = V(700, 0, 0); const xs = new THREE.Group(); xs.position.copy(XO2); scene.add(xs);
skyDome(xs, '#1d2a3a', '#33465c', '#1d2a3a');
xs.add(new THREE.HemisphereLight(0xffffff, 0x404858, 1.5)); { const d = new THREE.DirectionalLight(0xfff4e8, 2.4); d.position.set(1, 2, 3); xs.add(d); }
const XW = 1.4, XD = 0.5;
{ const lay = (y0, h, col) => { const m = new THREE.Mesh(new THREE.BoxGeometry(XW, h, XD), new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.6, clearcoat: 0.3 })); m.position.y = y0 + h / 2; m.userData.noClip = true; xs.add(m); };
  lay(-1.0, 0.35, 0xf3d47a); lay(-0.65, 0.6, 0xe79a9e); for (let i = 0; i < 18; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.045 + rnd(i) * 0.03, 12, 8), std(0xf7e08e, { roughness: 0.5 })); b.position.set(-XW / 2 + 0.06 + rnd(i * 3) * (XW - 0.12), -0.85 + rnd(i * 5) * 0.15, XD / 2 - 0.02); b.userData.noClip = true; xs.add(b); } }
// top epidermis as a displaced strip so a bump can rise around the follicle opening
const epiGeo = new THREE.BoxGeometry(XW, 0.06, XD, 140, 1, 4); const EPI = new THREE.Mesh(epiGeo, new THREE.MeshPhysicalMaterial({ color: 0xf2c2a6, roughness: 0.5, clearcoat: 0.3 })); EPI.position.y = -0.03; EPI.userData.noClip = true; xs.add(EPI);
const EP = epiGeo.attributes.position; const EP0 = Float32Array.from(EP.array);
const FX = 0.0; // follicle opening x
function bump(k) { for (let v = 0; v < EP.count; v++) { const x = EP0[v * 3], y = EP0[v * 3 + 1]; const w = Math.exp(-((x - FX - 0.12) ** 2) / 0.012); EP.setY(v, y + (y > 0 ? 1 : 0.6) * w * 0.07 * k); } EP.needsUpdate = true; epiGeo.computeVertexNormals(); }
const FOLG = new THREE.Group(); xs.add(FOLG); FOLG.position.set(FX, 0, XD / 2 + 0.03);
const FOLM = new THREE.Mesh(new THREE.CapsuleGeometry(0.045, 0.42, 6, 14), new THREE.MeshPhysicalMaterial({ color: 0xffc6c6, roughness: 0.5, clearcoat: 0.4, transparent: true, opacity: 0.9 })); FOLM.position.y = -0.26; FOLM.userData.noClip = true; FOLG.add(FOLM);
const SHAFT = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.016, 0.95, 10), std(0x3a2418, { roughness: 0.45 })); SHAFT.position.y = 0.0; SHAFT.userData.noClip = true; FOLG.add(SHAFT);
const BULB = new THREE.Mesh(new THREE.SphereGeometry(0.05, 14, 10), std(0x5a3a28)); BULB.position.y = -0.47; BULB.userData.noClip = true; FOLG.add(BULB);
const musM = new THREE.MeshPhysicalMaterial({ color: 0xd8323a, emissive: 0x801018, emissiveIntensity: 0.2, roughness: 0.5, clearcoat: 0.4 });
const MUS = new THREE.Mesh(new THREE.CapsuleGeometry(0.025, 1, 6, 12), musM); MUS.userData.noClip = true; xs.add(MUS);
const NERV = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0.0, -0.98, XD / 2 + 0.03), V(0.06, -0.6, XD / 2 + 0.03), V(0.1, -0.15, XD / 2 + 0.05)]), 30, 0.012, 8), new THREE.MeshStandardMaterial({ color: 0xffe14a, emissive: 0xffc000, emissiveIntensity: 0.8 })); NERV.userData.noClip = true; xs.add(NERV);
const NDOT = new THREE.Mesh(new THREE.SphereGeometry(0.028, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); NDOT.userData.noClip = true; xs.add(NDOT);
// hair angle: lying (k = 0) to upright (k = 1); the muscle runs from the follicle's mid-point up to just under the skin on the lean side
function follicle(k, t, sig = -1) { const lean = lerp(1.0, 0.12, k); FOLG.rotation.set(0, 0, -lean); FOLG.updateMatrixWorld(true); bump(k);
  const a = xs.worldToLocal(FOLG.localToWorld(V(0.03, -0.3, 0))), b2 = V(FX + 0.32, -0.12, XD / 2 + 0.04); const d = b2.clone().sub(a); const L = d.length();
  MUS.position.copy(a).addScaledVector(d, 0.5); MUS.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); MUS.scale.set(1 + 0.5 * k, (L - 0.05) / 1.05, 1 + 0.5 * k); musM.emissiveIntensity = 0.2 + 1.2 * k;
  NDOT.visible = sig >= 0 && sig <= 1; if (NDOT.visible) NDOT.position.copy(NERV.geometry.parameters.path.getPointAt(clamp(sig))); }
// fur cross-section: a row of hairs + warm air dots trapped between them when they stand up
const FUR = []; for (let i = 0; i < 14; i++) { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.012, 0.6, 8), std(0x6a4a30)); h.geometry.translate(0, 0.3, 0); h.position.set(-0.62 + i * 0.095, 0, XD / 2 + 0.02); h.userData.noClip = true; h.visible = false; xs.add(h); FUR.push(h); }
const AIR = []; { const am = new THREE.MeshBasicMaterial({ color: 0xff8a3a, toneMapped: false, transparent: true, opacity: 0.85 }); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 8), am); m.userData = { noClip: true, x: -0.6 + rnd(i) * 1.2, y: 0.05 + rnd(i * 3) * 0.45 }; m.visible = false; xs.add(m); AIR.push(m); } }
function fur(k, t) { FOLG.visible = MUS.visible = NERV.visible = NDOT.visible = false; FUR.forEach((h, i) => { h.visible = true; h.rotation.set(0, 0, -lerp(1.25, 0.15, k) + Math.sin(t * 2 + i) * 0.03); });
  AIR.forEach((m, i) => { m.visible = k > 0.3; m.position.set(m.userData.x + Math.sin(t * 2 + i) * 0.02, m.userData.y * k + Math.cos(t * 3 + i) * 0.01, XD / 2 + 0.03); }); }
function xsReset() { FOLG.visible = MUS.visible = NERV.visible = true; FUR.forEach(h => h.visible = false); AIR.forEach(m => m.visible = false); }
// ---- cat shadow on the office wall (invisible cat on layer 2 + a low spotlight: only its shadow shows) ----
const CAT = new THREE.Group(); lab.add(CAT); CAT.position.set(-0.3, 0, -0.85);
const ghost = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
const catPart = (geo, pos, rot = [0, 0, 0], sc = [1, 1, 1]) => { const m = new THREE.Mesh(geo, ghost); m.position.set(...pos); m.rotation.set(...rot); m.scale.set(...sc); m.castShadow = true; m.layers.set(2); m.userData.noClip = true; CAT.add(m); return m; };
const CBODY = catPart(new THREE.SphereGeometry(0.16, 20, 14), [0, 0.32, 0], [0, 0, 0], [1.6, 1, 0.8]);
const CHEAD = catPart(new THREE.SphereGeometry(0.1, 16, 12), [0.27, 0.46, 0]);
for (const z of [-0.04, 0.04]) catPart(new THREE.ConeGeometry(0.04, 0.09, 8), [0.29, 0.57, z], [0, 0, -0.2]);
for (const x of [-0.17, 0.17]) catPart(new THREE.CylinderGeometry(0.025, 0.025, 0.24, 8), [x, 0.12, 0]);
const CTAIL = catPart(new THREE.CylinderGeometry(0.025, 0.02, 0.36, 8), [-0.3, 0.45, 0], [0, 0, 0.5]);
const SPIKES = []; for (let i = 0; i < 26; i++) { const a2 = Math.PI * (0.05 + 0.9 * i / 25); SPIKES.push(catPart(new THREE.ConeGeometry(0.02, 0.08, 6), [Math.cos(a2) * -0.25, 0.32 + Math.sin(a2) * 0.16, 0], [0, 0, a2 - Math.PI / 2 + Math.PI])); }
const CATL = new THREE.SpotLight(0xfff2d8, 0, 8, 0.6, 0.4, 1.0); CATL.castShadow = true; CATL.shadow.mapSize.set(2048, 2048); CATL.position.set(-0.25, 0.42, 1.0); lab.add(CATL, CATL.target); CATL.target.position.set(-0.3, 0.6, -1.4);
const EARS = CAT.children.filter(m => m.geometry.type === 'ConeGeometry' && !SPIKES.includes(m));
function catPuff(k) { const rx = 0.16 * 1.6 * (1 + 0.15 * k), ry = 0.16 * (1 + 0.35 * k), cy = 0.32 + 0.08 * k; CBODY.scale.set(rx / 0.16, ry / 0.16, 0.8); CBODY.position.y = cy;
  CTAIL.scale.set(1 + 0.9 * k, 1 + 0.15 * k, 1 + 0.9 * k); CTAIL.rotation.z = lerp(0.5, 0.0, k); CTAIL.position.set(-rx - 0.02, cy + 0.15 + 0.05 * k, 0);
  const hx = rx + 0.02; CHEAD.position.set(hx, cy + 0.12 + 0.03 * k, 0); EARS.forEach((e, i) => e.position.set(hx + 0.02, cy + 0.23 + 0.03 * k, i ? 0.04 : -0.04));
  SPIKES.forEach((s2, i) => { const a2 = Math.PI * (0.1 + 0.75 * i / 25); s2.position.set(-Math.cos(a2) * rx * 0.97, cy + Math.sin(a2) * ry * 0.97, 0); s2.rotation.set(0, 0, a2 - Math.PI / 2 + Math.PI); s2.scale.setScalar(0.2 + 1.2 * k); }); }
// music notes floating towards him
const NOTES = []; { const [c, x] = canvas(128, 128); x.fillStyle = '#ffd23f'; x.strokeStyle = '#111'; x.lineWidth = 6; x.font = '900 110px Arial'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.strokeText('♪', 64, 64); x.fillText('♪', 64, 64);
  const nt = tx(c); for (let i = 0; i < 8; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: nt, transparent: true, depthWrite: false })); m.scale.setScalar(0.12); m.userData = { noClip: true, ph: i / 8 }; m.visible = false; scene.add(m); NOTES.push(m); } }
function notes(t, from, to, on, size = 0.12) { NOTES.forEach((m, i) => { m.visible = on; if (!on) return; const u = (t * 0.35 + m.userData.ph) % 1; m.position.copy(L3(from, to, u)).add(V(0, Math.sin(u * 9 + i) * 0.08, 0)); m.scale.setScalar(size * (0.6 + 0.4 * Math.sin(u * Math.PI))); m.material.opacity = Math.sin(u * Math.PI); }); }
// small speaker on the desk
const SPK2 = new THREE.Group(); lab.add(SPK2); SPK2.position.set(0.75, 0.775, -1.0);
{ const bx = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.26, 0.15, 3, 0.02), std(0x2a2a2e, { roughness: 0.6 })); bx.position.y = 0.13; SPK2.add(bx); for (const [y, r] of [[0.18, 0.045], [0.08, 0.03]]) { const c2 = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.01, 20), std(0x555560, { roughness: 0.4 })); c2.rotation.x = Math.PI / 2; c2.position.set(0, y, 0.076); SPK2.add(c2); } SPK2.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
// cold wind: white flakes streaming past him
const WIND = []; { const wm = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0.85 }); for (let i = 0; i < 70; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008, 6, 4), wm); m.userData = { noClip: true, y: 0.3 + rnd(i) * 1.6, z: -0.8 + rnd(i * 3) * 1.6, ph: rnd(i * 7) }; m.visible = false; scene.add(m); WIND.push(m); } }
function wind(t, c, on) { WIND.forEach(m => { m.visible = on; if (!on) return; const u = (t * 0.8 + m.userData.ph) % 1; m.position.copy(c).add(V(lerp(1.4, -1.4, u), m.userData.y + Math.sin(u * 12) * 0.04, m.userData.z)); }); }
const PSPOT = W2(V(0.1, 0, -0.35), LO);
function B(t, w) { base(t, w); mk.visible = w === 'mk'; xs.visible = w === 'xs'; CATL.intensity = 0; CAM.layers.disable(2); NOTES.forEach(m => m.visible = false); WIND.forEach(m => m.visible = false); xsReset(); if (typeof CAL !== 'undefined' && CAL.parent) CAL.visible = false; }
const macroCam = (t, k, push = 0) => shotCam(MO.clone().add(V(lerp(0.14, 0.1, push), lerp(0.42, 0.32, push), lerp(0.36, 0.28, push))).add(hand(t, 0.3)), MO.clone().add(V(0, 0.0, -0.06)), 42, 0.0);
const xsCam = (t, push = 0) => shotCam(XO2.clone().add(V(-0.02, 0.0, lerp(2.15, 1.85, push))).add(hand(t, 1)), XO2.clone().add(V(-0.04, -0.15, 0)), 44, 0.0);

// ======================= ITCH reel: why mosquito bites itch (saliva, mast cells, histamine, leaky vessel, itch nerve) =======================
// ---- bite bump on the macro skin: a raised, reddening welt at the centre ----
const BW = new Float32Array(SKP.count); for (let v = 0; v < SKP.count; v++) { const x = SKP.getX(v), z = SKP.getZ(v); BW[v] = Math.exp(-(x * x + z * z) / 0.006); }
{ const cols = new Float32Array(SKP.count * 3).fill(1); skinGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3)); SKIN.material.vertexColors = true; SKIN.material.needsUpdate = true; }
let biteKey = '';
function bite(k, red = k) { const key = k.toFixed(3) + red.toFixed(3); if (key === biteKey) return; biteKey = key; const C = skinGeo.attributes.color;
  for (let v = 0; v < SKP.count; v++) { const w = BW[v]; SKP.setY(v, w * 0.07 * k); const r = w * red * 0.9; C.setXYZ(v, 1, 1 - 0.45 * r, 1 - 0.4 * r); }
  SKP.needsUpdate = true; C.needsUpdate = true; skinGeo.computeVertexNormals();
  HAIRS.forEach(h => { const d2 = h.position.x ** 2 + h.position.z ** 2; h.rotation.set(0, h.userData.ry, 0); h.rotateX(-h.userData.lie); h.position.y = Math.exp(-d2 / 0.006) * 0.07 * k; }); }
// ---- the mosquito (Aedes-style: dark body with white bands, long legs, two clear wings, long needle mouth) ----
const MQ = new THREE.Group(); mk.add(MQ); MQ.userData.noClip = true;
const mqDark = new THREE.MeshPhysicalMaterial({ color: 0x1a1612, roughness: 0.4, clearcoat: 0.6 }), mqBand = std(0xe8e4dc, { roughness: 0.5 });
const MQB = new THREE.Group(); MQ.add(MQB);   // body pivot at the head (so the body tilts while the mouth stays put)
{ const head = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 12), mqDark); MQB.add(head);
  for (const s of [-1, 1]) { const eye = new THREE.Mesh(new THREE.SphereGeometry(0.009, 12, 10), new THREE.MeshPhysicalMaterial({ color: 0x3a1a10, roughness: 0.2, clearcoat: 1 })); eye.position.set(s * 0.009, 0.003, 0.004); MQB.add(eye);
    const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0015, 0.05, 5), mqDark); ant.position.set(s * 0.006, 0.012, 0.025); ant.rotation.set(1.1, 0, -s * 0.3); MQB.add(ant); }
  const th = new THREE.Mesh(new THREE.SphereGeometry(0.026, 18, 14), mqDark); th.scale.set(1, 0.95, 1.2); th.position.set(0, 0.012, -0.035); MQB.add(th);
  const stripe = new THREE.Mesh(new THREE.SphereGeometry(0.0262, 18, 14, 0, Math.PI * 2, 0, 0.5), mqBand); stripe.scale.set(0.4, 0.95, 1.2); stripe.position.copy(th.position); MQB.add(stripe); }
const ABD = new THREE.Group(); ABD.position.set(0, 0.018, -0.06); ABD.rotation.x = -0.35; MQB.add(ABD);
const ABS = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.016 - i * 0.0012, 14, 10), i % 2 ? mqBand : new THREE.MeshPhysicalMaterial({ color: 0x1a1612, roughness: 0.35, clearcoat: 0.7, transparent: true, opacity: 1 })); m.scale.set(1, 0.85, 0.9); m.position.set(0, 0, -0.016 * i); ABD.add(m); ABS.push(m); }
const BLOODB = new THREE.Mesh(new THREE.SphereGeometry(0.02, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0xc0101a, emissive: 0x600008, emissiveIntensity: 0.6, roughness: 0.2, clearcoat: 1, transparent: true, opacity: 0.85 })); BLOODB.position.set(0, 0, -0.05); BLOODB.scale.set(0.8, 0.7, 2.4); ABD.add(BLOODB);
const PROB = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0024, 0.07, 6), mqDark); PROB.geometry.translate(0, -0.035, 0); PROB.position.set(0, -0.004, 0.012); MQB.add(PROB);
const WINGS = []; { const [wc, wx] = canvas(64, 256); wx.fillStyle = 'rgba(220,235,255,0.35)'; wx.beginPath(); wx.ellipse(32, 128, 28, 124, 0, 0, 7); wx.fill(); wx.strokeStyle = 'rgba(60,60,70,0.6)'; wx.lineWidth = 2; for (let i = 0; i < 5; i++) { wx.beginPath(); wx.moveTo(32, 10); wx.lineTo(10 + i * 11, 250); wx.stroke(); }
  for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.022, 0.085), new THREE.MeshBasicMaterial({ map: tx(wc), transparent: true, side: THREE.DoubleSide, depthWrite: false })); w.geometry.translate(0, -0.042, 0); w.position.set(s * 0.012, 0.03, -0.03); MQB.add(w); WINGS.push([w, s]); } }
const LEGS = []; for (let i = 0; i < 6; i++) { const s = i < 3 ? -1 : 1, k = i % 3; const root = new THREE.Group(); root.position.set(s * 0.012, -0.006, -0.02 - k * 0.012); MQB.add(root);
  const a = new THREE.Mesh(new THREE.CylinderGeometry(0.0011, 0.0016, 0.07, 5), mqDark); a.geometry.translate(0, -0.035, 0); root.add(a); const knee = new THREE.Group(); knee.position.y = -0.07; a.add(knee);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.0008, 0.0011, 0.11, 5), mqBand); b.geometry.translate(0, -0.055, 0); knee.add(b); root.rotation.set((k - 1) * 0.7, 0, s * 1.3); knee.rotation.set(0, 0, -s * 1.9); LEGS.push(root); }
MQ.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } });
// pose: at = skin point under the mouth, dig 0..1 (needle sinks in), full 0..1 (belly swells red), fly 0..1 (takes off)
function mosq(t, at, dig = 0, full = 0, fly = 0, ry = 0.5) { MQ.visible = true; const lift = 0.09 + 0.0 * dig; MQ.position.copy(at).add(V(0, lift + fly * 0.1, 0)).add(V(-0.08 * fly, 0, -0.3 * fly)); MQ.rotation.set(0, ry, 0);
  MQB.rotation.x = 0.55 - 0.15 * dig - 0.3 * fly; PROB.rotation.x = -0.55 + 0.15 * dig; PROB.scale.y = 1.2 - 0.55 * dig;
  BLOODB.visible = full > 0.02; BLOODB.scale.set(0.8 + 0.5 * full, 0.7 + 0.5 * full, 2.4 + 0.5 * full); ABD.scale.set(1 + 0.35 * full, 1 + 0.35 * full, 1 + 0.15 * full); ABS.forEach((m, i) => { if (!(i % 2)) m.material.opacity = 1 - 0.55 * full; });
  const flap = fly > 0 ? Math.sin(t * 90) : 0; WINGS.forEach(([w, s]) => { w.rotation.set(-1.2 + 0.3 * flap, s * (0.25 + 0.8 * Math.abs(flap) * (fly > 0 ? 1 : 0)), 0); }); }
// ---- the scratching fingernail (huge at this scale) ----
const FING = new THREE.Group(); mk.add(FING); FING.visible = false;
{ const fm = new THREE.MeshStandardMaterial({ color: 0xe0a088, roughness: 0.6 }); const f = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.5, 8, 24), fm); f.rotation.x = Math.PI / 2; f.position.set(0, 0.11, 0.3); FING.add(f);
  const nail = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12), new THREE.MeshStandardMaterial({ color: 0xf6dcd4, roughness: 0.45 })); nail.scale.set(0.085, 0.02, 0.12); nail.position.set(0, 0.205, 0.12); nail.rotation.x = 0.12; FING.add(nail);
  FING.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); }
// ---- cross-section additions: bite point, needle, blood vessel, saliva, mast cells, histamine, plasma leak, itch nerve ----
const BX = 0.18, ZF = XD / 2 + 0.03;
FOLG.position.x = -0.5; FOLG.rotation.set(0, 0, -1.0);
function bumpX(k) { for (let v = 0; v < EP.count; v++) { const x = EP0[v * 3], y = EP0[v * 3 + 1]; const w = Math.exp(-((x - BX) ** 2) / 0.02); EP.setY(v, y + (y > 0 ? 1 : 0.6) * w * 0.12 * k); } EP.needsUpdate = true; epiGeo.computeVertexNormals(); }
const VES = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, XW, 32, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xff5a60, roughness: 0.25, clearcoat: 0.8, transparent: true, opacity: 0.35, depthWrite: false })); VES.rotation.z = Math.PI / 2; VES.renderOrder = 6; VES.position.set(0, -0.42, XD / 2 + 0.005); VES.userData.noClip = true; xs.add(VES);
const RBC = []; { const rm2 = new THREE.MeshPhysicalMaterial({ color: 0xe01822, roughness: 0.35, clearcoat: 0.5 }); for (let i = 0; i < 16; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 10), rm2); c.userData = { noClip: true, ph: rnd(i * 3), dy: (rnd(i * 5) - 0.5) * 0.06 }; xs.add(c); RBC.push(c); } }
const NEED = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.016, 0.75, 10), std(0x1a1612, { roughness: 0.35 })); NEED.geometry.translate(0, 0.375, 0); NEED.userData.noClip = true; xs.add(NEED);
const MQH = new THREE.Mesh(new THREE.SphereGeometry(0.14, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0x1a1612, roughness: 0.35, clearcoat: 0.7 })); MQH.userData.noClip = true; xs.add(MQH);
const dotM = (c) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, transparent: true });
const SAL = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8), dotM(0x7cff6a)); m.userData = { noClip: true, a: rnd(i * 7) * Math.PI * 2, r: 0.05 + rnd(i * 9) * 0.22 }; xs.add(m); SAL.push(m); }
const MAST = []; { for (let i = 0; i < 3; i++) { const g = new THREE.Group(); g.position.set(BX + [-0.24, 0.26, 0.02][i], [-0.22, -0.26, -0.58][i], ZF); xs.add(g);
    const cell = new THREE.Mesh(new THREE.SphereGeometry(0.065, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0x9a6ad0, emissive: 0x5020a0, emissiveIntensity: 0.3, roughness: 0.4, clearcoat: 0.6, transparent: true, opacity: 0.8 })); cell.userData.noClip = true; g.add(cell);
    const gr = []; for (let j = 0; j < 14; j++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 6), dotM(0xffa020)); const a = rnd(i * 31 + j) * Math.PI * 2, r = rnd(i * 17 + j * 3) * 0.045; d.userData = { noClip: true, home: V(Math.cos(a) * r, Math.sin(a) * r, 0.03), dir: V(Math.cos(a), Math.sin(a), 0.1).normalize() }; g.add(d); gr.push(d); }
    MAST.push({ g, cell, gr }); } }
const ITN = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0.62, -1.0, ZF), V(0.5, -0.7, ZF), V(0.38, -0.35, ZF), V(BX + 0.08, -0.12, ZF)]), 40, 0.013, 8), new THREE.MeshStandardMaterial({ color: 0xffe14a, emissive: 0xffc000, emissiveIntensity: 0.5 })); ITN.userData.noClip = true; xs.add(ITN);
const ISIG = []; for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.026, 12, 8), dotM(0xffffff)); m.userData.noClip = true; xs.add(m); ISIG.push(m); }
const PLAS = []; for (let i = 0; i < 22; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.012, 8, 6), dotM(0xffd6a0)); m.userData = { noClip: true, x: BX + (rnd(i * 11) - 0.5) * 0.4, ph: rnd(i * 13) }; xs.add(m); PLAS.push(m); }
// o: need 0..1 needle depth, sal 0..1 saliva spread, alert 0..1 mast cells glow, burst 0..1 granules out, leak 0..1, bump 0..1, itch 0/1 nerve signal
function xbite(t, o = {}) { FOLG.visible = true; MUS.visible = NERV.visible = NDOT.visible = false; FUR.forEach(h => h.visible = false); AIR.forEach(m => m.visible = false); bumpX(o.bump || 0);
  RBC.forEach(c => { const u = (t * 0.18 + c.userData.ph) % 1; c.position.set(-XW / 2 + u * XW, -0.42 + c.userData.dy, XD / 2 - 0.01); c.scale.set(1, 1, 0.45); c.rotation.set(0.3, 0.6 + u * 3, 0.2); });
  const nd = o.need ?? 0; NEED.visible = MQH.visible = nd > 0; const tipY = lerp(0.35, -0.38, nd); NEED.position.set(BX, tipY, ZF + 0.02); MQH.position.set(BX - 0.04, tipY + 0.86, ZF + 0.02);
  SAL.forEach((m, i) => { const s = o.sal || 0; m.visible = s > 0; const w = 0.5 + 0.5 * Math.sin(t * 2 + i); m.position.set(BX + Math.cos(m.userData.a) * m.userData.r * s, -0.36 + Math.sin(m.userData.a) * m.userData.r * s * 0.7 + 0.01 * w, ZF + 0.03); m.material.opacity = Math.min(1, s * 2); });
  MAST.forEach((M, i) => { const a = o.alert || 0, b = o.burst || 0; M.cell.material.emissive.setHex(a > 0.3 ? 0xd02040 : 0x5020a0); M.cell.material.emissiveIntensity = 0.3 + 0.9 * a * (0.7 + 0.3 * Math.sin(t * 12)); M.cell.scale.setScalar(1 + 0.08 * a * Math.sin(t * 14) - 0.25 * b); M.cell.material.opacity = 0.8 - 0.35 * b;
    M.gr.forEach((d, j) => { const r = b * (0.12 + 0.25 * rnd(i * 7 + j)) * (1 + 0.15 * Math.sin(t * 3 + j)); d.position.copy(d.userData.home).addScaledVector(d.userData.dir, r); d.material.opacity = 1; }); });
  PLAS.forEach(m => { const l = o.leak || 0; m.visible = l > 0; const u = (t * 0.45 + m.userData.ph) % 1; m.position.set(m.userData.x + 0.02 * Math.sin(t * 3 + u * 9), lerp(-0.36, -0.08, u), ZF + 0.035); m.material.opacity = l * Math.sin(Math.PI * u); });
  ITN.material.emissiveIntensity = o.itch ? 0.5 + 0.8 * (0.5 + 0.5 * Math.sin(t * 9)) : 0.4; const path = ITN.geometry.parameters.path; ISIG.forEach((m, i) => { m.visible = !!o.itch; if (!o.itch) return; m.position.copy(path.getPointAt(1 - ((t * 0.9 + i / 4) % 1))).add(V(0, 0, 0.015)); }); }
const xCam2 = (t, push = 0, dx = 0, dy = 0) => shotCam(XO2.clone().add(V(BX - 0.05 + dx, -0.3 + dy, lerp(2.0, 1.55, push))).add(hand(t, 1)), XO2.clone().add(V(BX - 0.05 + dx, -0.36 + dy, 0)), 44, 0.0);
const mCam = (t, d = 0.42, ax = 0.35, h = 0.55, lookY = 0.02) => shotCam(MO.clone().add(V(Math.sin(ax) * d, d * h, Math.cos(ax) * d)).add(hand(t, 0.25)), MO.clone().add(V(0, lookY, 0)), 42, 0.0);
function B2(t, w) { B(t, w); MQ.visible = false; FING.visible = false; NEED.visible = MQH.visible = false; SAL.forEach(m => m.visible = false); PLAS.forEach(m => m.visible = false); ISIG.forEach(m => m.visible = false); }
const bt = (t, s, bg, col, sz, at) => chip(s, bg, col, sz * pop(t, at));
const FN = [
  // 0 HOOK: macro skin; a mosquito stands on the arm, her needle sinks in at once and her belly fills red
  (t, T) => { B2(t, 'mk'); bite(0, 0); mosq(t, V(0, 0, 0), smooth(range(t, 0.05, 0.5)), smooth(range(t, 0.6, T.dur - 0.8)), 0, 0.6); mCam(t, lerp(0.5, 0.42, smooth(t / T.dur)), 1.3, 0.5, 0.09);
    return { exposure: 1.05, bloom: 0.2, gfx: Q(t) }; },
  // 1 only females bite; she slides her needle mouth in: cross-section, the needle slides down through the skin into a blood vessel
  (t, T) => { B2(t, 'xs'); xbite(t, { need: smooth(range(t, 0.2, 1.6)) }); xCam2(t, 0.2 * smooth(t / T.dur));
    return { exposure: 1.05, gfx: gfxBox(bt(t, 'ONLY FEMALES BITE', '#ff4a8a', '#fff', 46, 0.2) + (t > T.dur * 0.5 ? '<br><br>' + bt(t, 'NEEDLE MOUTH', '#fff', '#111', 46, T.dur * 0.5) : ''), 8) }; },
  // 2 she spits in saliva that stops blood clotting: green saliva spreads from the needle tip
  (t, T) => { B2(t, 'xs'); xbite(t, { need: 1, sal: smooth(range(t, 0.2, T.dur - 0.4)) }); xCam2(t, 0.25);
    return { exposure: 1.05, bloom: 0.4, gfx: gfxBox(bt(t, 'SALIVA', '#3fbf4a', '#fff', 54, 0.25) + (t > T.dur * 0.45 ? '<br><br>' + bt(t, 'STOPS CLOTTING', '#fff', '#111', 46, T.dur * 0.45) : ''), 8) }; },
  // 3 your body spots it as an invader: the purple guard cells pulse red
  (t, T) => { B2(t, 'xs'); xbite(t, { need: 1, sal: 1, alert: smooth(range(t, 0.2, 0.6)) }); xCam2(t, 0.25 + 0.15 * smooth(t / T.dur));
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(bt(t, 'INVADER!', '#ff3a3a', '#fff', 60, 0.25), 8) }; },
  // 4 guard cells burst open and release histamine: orange granules fly out of the cells
  (t, T) => { B2(t, 'xs'); xbite(t, { need: 1, sal: 1, alert: 1, burst: smooth(range(t, 0.3, 1.0)) }); xCam2(t, 0.4);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(bt(t, 'GUARD CELLS', '#9a6ad0', '#fff', 48, 0.1) + (t > 0.6 ? '<br><br>' + bt(t, 'HISTAMINE', '#ffa020', '#111', 54, 0.6) : ''), 8) }; },
  // 5 histamine makes vessels leak, a bump swells, it wakes the itch nerve: fluid dots rise, the skin top bulges, signals run down the yellow nerve
  (t, T) => { B2(t, 'xs'); const k = smooth(range(t, 0.3, 2.4)); xbite(t, { need: 1, sal: 1, alert: 0.6, burst: 1, leak: smooth(range(t, 0.1, 0.6)), bump: k, itch: t > T.dur * 0.55 }); xCam2(t, 0.4 - 0.3 * smooth(t / T.dur));
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(bt(t, 'LEAKY VESSEL', '#e01822', '#fff', 46, 0.2) + (t > 1.6 ? ' ' + bt(t, 'BUMP', '#fff', '#111', 46, 1.6) : '') + (t > T.dur * 0.55 ? '<br><br>' + bt(t, 'ITCH NERVE', '#ffe14a', '#111', 50, T.dur * 0.55) : ''), 8) }; },
  // 6 when you scratch, more histamine: a huge fingernail rakes back and forth over the red bump
  (t, T) => { B2(t, 'mk'); bite(1, 0.8 + 0.2 * smooth(t / T.dur)); FING.visible = true; const sw = Math.sin(t * 9); FING.position.set(-0.02 + 0.1 * sw, 0.01 * Math.abs(sw), 0.0); FING.rotation.set(0.2, Math.PI / 2, 0);
    mCam(t, 0.95, 0.15, 0.5, 0.08); return { exposure: 1.05, gfx: gfxBox(bt(t, 'SCRATCH', '#fff', '#111', 52, 0.1) + (t > 1.0 ? ' = ' + bt(t, 'MORE HISTAMINE', '#ffa020', '#111', 44, 1.0) : ''), 8) }; },
  // 7 the more you scratch, the more it itches: the bump swells bigger and redder, the full mosquito flies off; held ~2 s
  (t, T) => { B2(t, 'mk'); bite(1 + 0.3 * smooth(range(t, 0.2, 1.5)), 1); mosq(t, V(-0.07, 0, -0.06), 0, 1, smooth(range(t, 0.9, 2.6)), -0.6); mCam(t, lerp(0.42, 0.52, smooth(t / T.dur)), 0.6, 0.85, 0.06);
    return { exposure: 1.05, gfx: gfxBox(bt(t, 'MORE SCRATCH', '#fff', '#111', 46, 0.2) + '<br><br>' + bt(t, 'MORE ITCH', '#ff3a3a', '#fff', 52, 0.7), 8) }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; return r; } }; } }));
window.__dbg = { HEN, BRE, AX, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
