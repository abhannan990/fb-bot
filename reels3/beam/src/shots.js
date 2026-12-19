// "He Put His Head in a Particle Beam" (What If). Facts: Wikipedia 'Anatoli Bugorski'; Mental Floss; IFLScience.
// 13 July 1978, Protvino (USSR), U-70 synchrotron: a proton beam went through the back of his head and out by his nose; flash "brighter than a thousand
// suns", no pain; skin peeled along the path; expected to die; survived, deaf in the left ear, finished his PhD. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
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
for (const n of ['desk_lamp_arm_01', 'binder_notebook', 'metal_tool_chest', 'industrial_storage_cart'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/kn_proud', 'kimodo/ht_flinch'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_grandpa'], okClips);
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



// ======================= 1. accelerator hall (U-70 style beam line: blue magnets, yellow pipe, bright hall) =======================
const tun = new THREE.Group(); scene.add(tun);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(0xc4c8cc, { roughness: 0.8 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; tun.add(fl);
  const wm = std(0xc8d4dc, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 2, -2.2], 0], [[-3.5, 2, 0], Math.PI / 2], [[3.5, 2, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(30, 4), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; tun.add(m); }
  const stripe = new THREE.Mesh(new THREE.PlaneGeometry(30, 0.25), std(0xffc21a)); stripe.position.set(0, 0.9, -2.19); tun.add(stripe);
  const [c, x] = canvas(1024, 200); x.fillStyle = '#ffc21a'; x.fillRect(0, 0, 1024, 200); x.fillStyle = '#111'; for (let i = -200; i < 1100; i += 80) { x.beginPath(); x.moveTo(i, 200); x.lineTo(i + 40, 200); x.lineTo(i + 140, 0); x.lineTo(i + 100, 0); x.fill(); }
  x.fillStyle = '#ffc21a'; x.fillRect(250, 40, 524, 120); x.fillStyle = '#c00'; x.textAlign = 'center'; x.font = `900 90px ${FONT}`; x.fillText('RADIATION', 512, 132);
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.47), new THREE.MeshStandardMaterial({ map: tx(c) })); sg.position.set(-0.8, 2.6, -2.18); tun.add(sg);
  tun.add(prop('metal_tool_chest', [2.4, 0, -1.6], -0.3, 1.0), prop('industrial_storage_cart', [-2.4, 0, -1.4], 0.4, 1.0));
  const s = new THREE.DirectionalLight(0xffffff, 2.4); s.position.set(3, 6, 5); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 }); tun.add(s, s.target);
  tun.add(new THREE.HemisphereLight(0xeef4ff, 0x8a8a8a, 1.7)); }
// beam line along x at waist-to-chest height: pipe + blue dipole magnets on stands; a gap at x = 0 where the part is opened
const BEAMY = 1.5, BEAMZ = -0.6;
const pipeM = std(0xd8dde2, { metalness: 0.8, roughness: 0.3 });
for (const [x0, x1] of [[-12, -0.35], [0.35, 12]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, x1 - x0, 20), pipeM); p.rotation.z = Math.PI / 2; p.position.set((x0 + x1) / 2, BEAMY, BEAMZ); p.castShadow = true; tun.add(p); }
for (const x of [-2.6, -1.4, 1.4, 2.6, 3.8, -3.8]) { const m = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.5, 0.6, 3, 0.04), std(0x2a5ad0, { roughness: 0.4 })); m.position.set(x, BEAMY, BEAMZ); m.castShadow = true; tun.add(m);
  const coil = new THREE.Mesh(new RoundedBoxGeometry(0.95, 0.12, 0.66, 2, 0.03), std(0xc87a2a, { metalness: 0.6, roughness: 0.35 })); coil.position.set(x, BEAMY + 0.2, BEAMZ); tun.add(coil);
  const st = new THREE.Mesh(new THREE.BoxGeometry(0.5, BEAMY - 0.25, 0.4), std(0x8a9098, { metalness: 0.4 })); st.position.set(x, (BEAMY - 0.25) / 2, BEAMZ); st.castShadow = true; tun.add(st); }
for (const x of [-0.35, 0.35]) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.04, 24), std(0xb0b6bc, { metalness: 0.8, roughness: 0.3 })); f.rotation.z = Math.PI / 2; f.position.set(x, BEAMY, BEAMZ); tun.add(f); }
// the warning lamp + the beam itself (glowing line) through the open gap
const LAMP = (() => { const g = new THREE.Group(); g.position.set(0.9, 2.3, -2.1); tun.add(g); const m = new THREE.Mesh(new THREE.SphereGeometry(0.1, 20, 14), new THREE.MeshBasicMaterial({ color: 0xff2020, toneMapped: false })); g.add(m); const l = new THREE.PointLight(0xff2020, 0, 4, 1.5); g.add(l); return { set(on, t) { const k = on ? (Math.sin(t * 14) > 0 ? 1 : 0.15) : 0.15; m.material.color.setRGB(k, 0.08 * k, 0.08 * k); l.intensity = on ? k * 3 : 0; } }; })();
const BEAMG = (() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 24, 12), new THREE.MeshBasicMaterial({ color: 0x9fe8ff, toneMapped: false, transparent: true, opacity: 0.9 })); m.rotation.z = Math.PI / 2; m.position.set(0, BEAMY, BEAMZ); m.userData.noClip = true; tun.add(m);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 24, 12), new THREE.MeshBasicMaterial({ color: 0x3fa8ff, toneMapped: false, transparent: true, opacity: 0.25, blending: THREE.AdditiveBlending, depthWrite: false })); m.add(h); h.userData.noClip = true; return m; })();
// white flash sprite at his face
const flashS = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); flashS.userData.noClip = true; scene.add(flashS);

// ======================= 2. X-ray head world (real skull + brain, BodyParts3D) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#5a7cff'); g.addColorStop(0.5, '#2f3fb8'); g.addColorStop(1, '#141a5e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(200,220,255,0.16)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); { const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); xr.add(d); const r = new THREE.DirectionalLight(0xc0e0ff, 1.2); r.position.set(-2, 1, -2); xr.add(r); }

// ======================= 3. lab 2012 (white room, monitor graph) =======================
const LO = V(40, 0, 0);
const lab = new THREE.Group(); lab.position.copy(LO); scene.add(lab);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), pbr('laminate_floor_02', 4, { color: 0xe8e2da })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; lab.add(fl);
  const wm = std(0xdfe9f2, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.4], 0], [[-2.2, 1.6, 0], Math.PI / 2], [[2.2, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(10, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; lab.add(m); }
  const desk = new THREE.Mesh(new RoundedBoxGeometry(1.6, 0.05, 0.7, 2, 0.01), std(0xf7f7f7, { roughness: 0.4 })); desk.position.set(0.55, 0.75, -0.75); lab.add(desk);
  for (const [x, z] of [[-0.2, -1.05], [1.3, -1.05], [-0.2, -0.45], [1.3, -0.45]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.75, 8), std(0x9aa4ae, { metalness: 0.6 })); l.position.set(x, 0.375, z); lab.add(l); }
  lab.add(prop('desk_lamp_arm_01', [1.15, 0.775, -0.9], -0.6, 1.0), prop('binder_notebook', [-0.05, 0.775, -0.7], 0.3, 1.0));
  const s = new THREE.DirectionalLight(0xffffff, 2.2); s.position.set(2, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); lab.add(s, s.target);
  lab.add(new THREE.HemisphereLight(0xf4f8ff, 0x8a8070, 1.6)); }
// monitor with a live blood-flow graph
const MON = (() => { const g = new THREE.Group(); g.position.set(0.75, 0.775, -0.95); lab.add(g);
  const st = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.22, 0.05), std(0x333a44)); st.position.y = 0.11; g.add(st);
  const fr = new THREE.Mesh(new RoundedBoxGeometry(0.66, 0.42, 0.03, 2, 0.01), std(0x22262c)); fr.position.y = 0.43; g.add(fr);
  const [c, x] = canvas(640, 400); const t = tx(c); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.38), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.set(0, 0.43, 0.016); g.add(scr);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { g, set(k) { x.fillStyle = '#071a2a'; x.fillRect(0, 0, 640, 400); x.strokeStyle = 'rgba(120,200,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 640; i += 40) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 400); x.stroke(); } for (let i = 0; i < 400; i += 40) { x.beginPath(); x.moveTo(0, i); x.lineTo(640, i); x.stroke(); }
    x.fillStyle = '#9fe4ff'; x.font = `800 34px ${FONT}`; x.fillText(ECG ? 'HEART' : 'BRAIN BLOOD FLOW', 24, 48); if (ECG) { x.strokeStyle = '#2fff7a'; x.lineWidth = 6; x.beginPath(); const ph = performance.now() * 0.0004; for (let i = 0; i <= 120; i++) { const u = (i / 120 + ph) % 1; const y = 220 - (u % 0.25 > 0.2 && u % 0.25 < 0.22 ? 150 : 0) + (u % 0.25 > 0.22 && u % 0.25 < 0.23 ? 60 : 0); if (i === 0) x.moveTo(30, y); else x.lineTo(30 + i * 4.8, y); } x.stroke(); t.needsUpdate = true; return; }
    x.strokeStyle = '#ff4060'; x.lineWidth = 8; x.lineJoin = 'round'; x.beginPath(); const n = Math.floor(clamp(k) * 60);
    for (let i = 0; i <= n; i++) { const u = i / 60; const y = 320 - (u > 0.45 ? 190 * smooth((u - 0.45) / 0.2) : 0) + 10 * Math.sin(i * 1.7); if (i === 0) x.moveTo(30, y); else x.lineTo(30 + u * 580, y); } x.stroke();
    if (n > 30) { x.fillStyle = '#ff4060'; x.font = `900 60px ${FONT}`; x.fillText('▲ RUSH', 40, 200); } t.needsUpdate = true; } }; })();
// glass of ice water (held in the scientist's right hand)

// lab extras: PhD diploma on the wall + ECG monitor reuse (MON shows a pulse when set via ecg)
const DIP = (() => { const [c, x] = canvas(512, 380); x.fillStyle = '#f6efd8'; x.fillRect(0, 0, 512, 380); x.strokeStyle = '#8a6a2a'; x.lineWidth = 14; x.strokeRect(10, 10, 492, 360); x.fillStyle = '#3a2a10'; x.textAlign = 'center'; x.font = `900 64px ${FONT}`; x.fillText('DIPLOMA', 256, 110); x.font = `900 96px ${FONT}`; x.fillStyle = '#a51c30'; x.fillText('PhD', 256, 220); x.font = `700 34px ${FONT}`; x.fillStyle = '#3a2a10'; x.fillText('A. N. BUGORSKI', 256, 300);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.36), new THREE.MeshStandardMaterial({ map: tx(c), roughness: 0.6 })); m.position.set(-0.3, 1.98, -1.38); lab.add(m); return m; })();
MON.ecg = (k) => { ECG = k; MON.set(0); };
// ======================= people =======================
const BUG = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(BUG.root);
const DOC = makeReal({ who: 'real_grandpa', idle: [0.3, 0.35] }); scene.add(DOC.root);
const AX = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(AX.root); AX.xray(0x9fc8ff);
BUG.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xeef2f4); o.material.roughness = 0.85; o.material.needsUpdate = true; } });
DOC.root.traverse(o => { if (o.isMesh) for (const m of [].concat(o.material)) if (/nipple/i.test(m.name)) { m.colorWrite = false; m.depthWrite = false; }
  if (o.isMesh && /pants_wool|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.aoMap = null; o.material.roughnessMap = null; o.material.color.set(/sweater/i.test(o.name) ? 0xf4f6f8 : 0x3a3a44); o.material.roughness = 0.85;
    if (/sweater/i.test(o.name)) o.material.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += objectNormal * 0.006;'); }; o.material.needsUpdate = true; } });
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
for (const g of ['skull', 'brain', 'frontal']) { const ps = HP.parts.filter(p => p.group === g); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, g === 'skull' ? boneHM : g === 'frontal' ? frontM : brainM); m.renderOrder = g === 'skull' ? 7 : 4; m.userData.noClip = true; HEAD.add(m); GRP[g] = m; }
// anterior cerebral artery (simplified path): carotid up from the neck, forward over the palate, arching up the front of the brain and back on top

// proton beam through the head: in at the back of the skull, out beside the left of the nose (pack mm)
const B_IN = toL(10, 10, 1560), B_OUT = toL(18, -200, 1520); const B_DIR = B_OUT.clone().sub(B_IN).normalize();
const xbM = new THREE.MeshBasicMaterial({ color: 0x9fe8ff, toneMapped: false, transparent: true, opacity: 0.95 });
const XB = new THREE.Mesh(new THREE.CylinderGeometry(0.0018, 0.0018, 1, 10), xbM); XB.userData.noClip = true; XB.renderOrder = 9; HEAD.add(XB);
const XBH = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 1, 14), new THREE.MeshBasicMaterial({ color: 0x3fa8ff, toneMapped: false, transparent: true, opacity: 0.3, blending: THREE.AdditiveBlending, depthWrite: false })); XBH.userData.noClip = true; XBH.renderOrder = 9; HEAD.add(XBH);
// red burn streak along the path (skin peels): glowing spots at entry + exit on the skin
const BURN = (() => { const g = new THREE.Group(); HEAD.add(g); const m = new THREE.MeshBasicMaterial({ color: 0xff3a2a, toneMapped: false, transparent: true, opacity: 0.9, depthWrite: false });
  for (const p of [B_IN.clone().addScaledVector(B_DIR, 0.012), B_OUT.clone().addScaledVector(B_DIR, -0.03)]) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.012, 20, 14), m); s.position.copy(p); s.scale.set(1, 1, 0.5); s.userData.noClip = true; s.renderOrder = 9; g.add(s); }
  return { g, m }; })();
// k = how far the beam has gone (0..1 head length, >1 keeps going); burn 0..1
function xBeam(k, burn = 0) { const L = (R => R)(B_IN.distanceTo(B_OUT) + 0.6); const a = B_IN.clone().addScaledVector(B_DIR, -0.3); const len = Math.max(0.0001, k * L);
  for (const m of [XB, XBH]) { m.visible = k > 0; m.scale.set(1, len, 1); m.position.copy(a).addScaledVector(B_DIR, len / 2); m.quaternion.setFromUnitVectors(V(0, 1, 0), B_DIR); }
  BURN.g.visible = burn > 0; BURN.m.opacity = 0.9 * burn; }
function xHead(t, o = {}) { place(AX, t, XO.clone(), o.ry ?? 0, '56_07', 0.3, 0.35); AX.root.updateMatrixWorld(true); HEAD.position.copy(AX.root.worldToLocal(AX.headPos())).add(V(0, -0.02, -0.01)); HEAD.updateMatrixWorld(true);
  xBeam(o.beam ?? 0, o.burn || 0); xbM.opacity = 0.7 + 0.3 * Math.sin(t * 30); frontM.emissiveIntensity = 0.3; }
const hW = (v) => HEAD.localToWorld(v.clone());

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'tun') { BUG.root.visible = DOC.root.visible = AX.root.visible = false; tun.visible = w === 'tun'; xr.visible = w === 'xr'; lab.visible = w === 'lab'; faceKey.intensity = 0; flashS.visible = false; DIP.visible = false; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const W2 = (o, p) => p.clone().add(o);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">HIS HEAD IN A<br>PARTICLE BEAM?</div>`;
const hc = () => hW(V(0, 0, 0));
const xCam = (off, lookOff, fov = 34, roll = 0) => { const c = hc(); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, roll); };
function key(P, off) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = 1.4; return hp; }

const BSPOT = V(0.05, 0, BEAMZ - +(QS.get('bz') || 0.32));   // he stands in front of the open gap, faces -z, leans over the pipe
function bugLean(t, lean = 1) { place(BUG, t, BSPOT, 0, '56_07', 0.6, 0.35, { spine: [+(QS.get('ls') || -0.5) * lean, 0, 0], chest: [-0.3 * lean, 0, 0], neck: [0.1 * lean, 0, 0], head: [0.25 * lean, 0, 0] }); }
const tunCam = (t, pos, look, fov = 40, roll = 0) => shotCam(pos.clone().add(hand(t, 2)), look, fov, roll);
const FN = [
  // 0 HOOK: X-ray head, a glowing proton beam shoots in at the back of the skull and out beside the nose (frame 1), yellow question
  (t, T) => { base(t, 'xr'); xHead(t, { beam: 0.25 + 1.2 * smooth(t / 1.0), burn: 0 }); const k = 1 - Math.exp(-t * 2.2);
    xCam(L3(V(0.85, 0.05, 0.4), V(0.5, 0.03, 0.22), k).add(hand(t, 2)), V(0, 0.0, 0.0), 38, 0.06 * (1 - k));
    return { exposure: 1.05, bloom: 0.8, gfx: Q(t) }; },
  // 1 in 1978 Anatoli Bugorski leaned in to check a broken part: accelerator hall, he leans over the open beam line
  (t, T) => { base(t, 'tun'); BEAMG.visible = false; LAMP.set(false, t); bugLean(t, smooth(range(t, 0.3, 1.4))); BUG.setFace({ brow: 0.2, blink: blinkAt(t), look: [0, -0.3] }); const hp = key(BUG, V(0.6, 0.4, 0.4));
    if (t < T.dur * 0.5) tunCam(t, L3(V(2.0, 1.8, 2.2), V(1.7, 1.75, 1.8), smooth(t / (T.dur * 0.5))), V(0, 1.25, -0.8), 44, 0.02);
    else tunCam(t, L3(hp.clone().add(V(0.7, 0.05, 0.6)), hp.clone().add(V(0.55, 0.03, 0.5)), smooth(range(t, T.dur * 0.5, T.dur * 0.5))), hp.clone().add(V(0, -0.12, 0)), 38, 0.02);
    return { exposure: 1.0, gfx: gfxBox(t < T.dur * 0.5 ? chip('1978, USSR', '#fff', '#111', 64 * pop(t, 0.05)) : chip('ANATOLI BUGORSKI', '#c8323a', '#fff', 56 * pop(t, T.dur * 0.5)), 8) }; },
  // 2 the beam was still on: red warning lamp flashing, the beam line glows through the gap
  (t, T) => { base(t, 'tun'); BEAMG.visible = true; LAMP.set(true, t); bugLean(t, 1); BUG.setFace({ blink: 0, look: [0, -0.3] });
    tunCam(t, L3(V(-1.0, 1.6, 0.8), V(-0.8, 1.55, 0.6), smooth(t / T.dur)), V(0.05, 1.42, BEAMZ - 0.15), 40, -0.03);
    return { exposure: 1.0, bloom: 0.9, gfx: gfxBox(chip('BEAM: ON', '#ff2020', '#fff', 84 * pop(t, 0.05)), 8) }; },
  // 3 he saw a flash brighter than a thousand suns, but felt no pain: white flash at his face, then his calm face
  (t, T) => { base(t, 'tun'); BEAMG.visible = t < 0.9; LAMP.set(t < 0.9, t); bugLean(t, 1 - smooth(range(t, 1.2, 0.8))); const hp = BUG.headPos();
    const f = Math.exp(-Math.max(0, t - 0.1) * 2.5) * (t > 0.1 ? 1 : 0); flashS.visible = f > 0.02; flashS.position.copy(hp).add(V(0, -0.02, 0.12)); flashS.scale.setScalar(0.05 + 0.25 * f); flashS.material.opacity = f;
    BUG.setFace({ wide: t < 1.5 ? 1 : 0.3, brow: t < 1.5 ? 0.8 : 0.1, blink: t < 0.5 ? 1 : 0, look: [0, 0] }); key(BUG, V(0.5, 0.3, 0.5));
    tunCam(t, L3(hp.clone().add(V(0.55, -0.05, 0.75)), hp.clone().add(V(0.45, -0.05, 0.6)), smooth(t / T.dur)), hp.clone().add(V(0, -0.1, 0)), 38, 0.02);
    return { exposure: 1.0 + 1.6 * f, bloom: 0.5 + 1.5 * f, gfx: gfxBox(t < 1.4 ? chip('1,000 SUNS', '#ffd23f', '#111', 80 * pop(t, 0.1)) : chip('NO PAIN', '#2fbf5a', '#fff', 80 * pop(t, 1.4)), 8) }; },
  // 4 days later the skin along the beam path peeled away: X-ray head, burn marks glow at entry and exit, beam path traced
  (t, T) => { base(t, 'xr'); xHead(t, { beam: 1.4, burn: smooth(range(t, 0.2, 0.8)) });
    if (t < T.dur * 0.5) xCam(L3(V(-0.55, 0.12, -0.35), V(-0.42, 0.1, -0.28), smooth(t / (T.dur * 0.5))).add(hand(t, 2)), V(0, 0.02, 0), 36, -0.03);
    else xCam(L3(V(0.35, -0.02, 0.6), V(0.28, -0.02, 0.48), smooth(range(t, T.dur * 0.5, T.dur * 0.5))).add(hand(t, 2)), V(0, -0.02, 0.03), 36, 0.03);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('BURNED PATH', '#ff3a2a', '#fff', 70 * pop(t, 0.1)), 9) }; },
  // 5 doctors expected him to die. He didn't: lab/clinic, old doctor shakes his head at a heart monitor -> the line keeps beating
  (t, T) => { const cut = T.dur * 0.5; base(t, 'lab'); MON.set(0); MON.ecg(1, t); place(DOC, t, W2(V(0.15, 0, -0.3), LO), 0.25, '56_07', 0.6, 0.35);
    DOC.setFace({ worry: t < cut ? 1 : 0, brow: t < cut ? 0.4 : 0.8, wide: t < cut ? 0 : 0.6, smile: t < cut ? 0 : 0.3, blink: blinkAt(t + 0.7), look: [0.2, 0] }); key(DOC, V(0.5, 0.3, 0.6));
    shotCam(L3(W2(V(0.3, 1.5, 1.55), LO), W2(V(0.33, 1.47, 1.3), LO), smooth(t / T.dur)).add(hand(t, 2)), W2(V(0.42, 1.12, -0.6), LO), 44, 0.02);
    return { exposure: 1.0, gfx: gfxBox(t < cut ? chip('EXPECTED TO DIE', '#111', '#fff', 50 * pop(t, 0.05)) : chip('SURVIVED!', '#2fbf5a', '#fff', 84 * pop(t, cut)), 8) }; },
  // 6 he lost hearing in one ear, then finished his PhD: X-ray side head with the left ear marked -> proud in front of the diploma
  (t, T) => { const cut = T.dur * 0.42;
    if (t < cut) { base(t, 'xr'); xHead(t, { beam: 1.4, burn: 0.4 }); xCam(L3(V(0.55, 0.02, -0.1), V(0.44, 0.02, -0.08), smooth(t / cut)).add(hand(t, 2)), V(0, -0.01, -0.01), 36, 0.02);
      return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('LEFT EAR: DEAF', '#555', '#fff', 62 * pop(t, 0.05)), 9) }; }
    const u = t - cut; base(t, 'lab'); DIP.visible = true; MON.set(0); place(BUG, t, W2(V(-0.2, 0, -0.75), LO), 0.15, '56_07', 0.6, 0.35); BUG.setFace({ smile: 0.8, blink: blinkAt(u + 1), look: [0, 0] }); const hp = key(BUG, V(0.5, 0.3, 0.6));
    shotCam(L3(hp.clone().add(V(0.35, -0.02, 1.25)), hp.clone().add(V(0.28, -0.02, 1.05)), smooth(u / (T.dur - cut))).add(hand(t, 2)), hp.clone().add(V(-0.08, 0.04, -0.3)), 40, 0.02);
    return { exposure: 1.0, gfx: gfxBox(chip('PhD DONE', '#a51c30', '#fff', 80 * pop(u, 0.05)), 8) }; },
  // 7 and it all started when... (loops into the hook): back in the hall, he leans in towards the glowing beam
  (t, T) => { base(t, 'tun'); BEAMG.visible = true; LAMP.set(true, t); bugLean(t, 0.6 + 0.4 * smooth(t / T.dur)); BUG.setFace({ blink: 0, look: [0, -0.3] }); const hp = key(BUG, V(0.6, 0.4, 0.4));
    tunCam(t, L3(hp.clone().add(V(-0.75, 0.1, 1.0)), hp.clone().add(V(-0.6, 0.08, 0.8)), smooth(t / T.dur)), hp.clone().add(V(0, -0.1, 0)), 38, -0.03);
    return { exposure: 1.0, bloom: 0.8 }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.5, 0.85]], 2: [[0.8, 0.85]], 4: [[0.8, 0.88]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { BUG, DOC, AX, CAM, scene, THREE, HAVE, HEAD };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });

