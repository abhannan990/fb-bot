// "He Dove 830 Feet on One Breath" (What If). Facts: History.com (Dave Roos), Wikipedia (Herbert Nitsch), Guinness: weighted sled down a rope; 6 June 2012
// off Santorini, 253.2 m (830 ft); past ~600 ft the lungs are squeezed to about the size of lemons; on the way up he fell asleep at the ~60 ft stop (nitrogen
// narcosis); decompression sickness, bubbles caused a series of small strokes; doctors expected a wheelchair; months relearning to walk and talk; ~2 years
// later back in the water "just for fun". Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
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
for (const n of ['painted_wooden_bench', 'WoodenChair_01'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['13_04', '02_01'];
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





const W2 = (o, p) => p.clone().add(o);
// ======================= 1. pool, underwater (bright cyan tiles, rippling caustics, surface glow from below) =======================
const UO = V(40, 0, 0); const SURF = 2.0;
const uw = new THREE.Group(); uw.position.copy(UO); scene.add(uw);
const tileTex = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#3fb8e0'; x.fillRect(0, 0, 512, 512); x.strokeStyle = '#e8fbff'; x.lineWidth = 6; for (let i = 0; i <= 512; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 512); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); }
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(8, 8); return t; })();
const CAUS = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512); x.filter = 'blur(3px)'; x.strokeStyle = 'rgba(255,255,255,0.7)'; x.lineWidth = 4;
  let sd = 7; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 60; i++) { x.beginPath(); const cx = R() * 512, cy = R() * 512, r = 20 + R() * 40; for (let a = 0; a <= 6.3; a += 0.5) { const rr = r * (0.7 + 0.3 * Math.sin(a * 3 + i)); x.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr); } x.stroke(); }
  const t = tx(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t; })();
{
  // water surface seen from below: bright rippled sheet
  const sm = new THREE.MeshBasicMaterial({ color: 0x8fe0ff, transparent: true, opacity: 0.75, side: THREE.DoubleSide, toneMapped: false, fog: false }); const s = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), sm); s.rotation.x = Math.PI / 2; s.position.y = SURF; uw.add(s); uw.userData.surf = s;
  const d = new THREE.DirectionalLight(0xe8fbff, 2.4); d.position.set(1, 6, 2); uw.add(d, d.target); uw.add(new THREE.HemisphereLight(0xcff6ff, 0xd8eef2, 2.6)); }
// light shafts from the surface
const RAYS = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.25, 2.2, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  m.position.set(-1.6 + i * 0.55, SURF - 1.1, -2.4 + (i % 3) * 0.25); m.rotation.z = 0.15; m.userData.noClip = true; uw.add(m); RAYS.push(m); m.scale.y = 3; m.position.y = SURF - 3.2; }
// rising bubbles (from the pool floor jets, not from him)
const BUB = []; for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008 + (i % 4) * 0.004, 10, 8), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, roughness: 0.1, metalness: 0.3 }));
  m.userData = { x: -2 + ((i * 37) % 40) / 10, z: -1.6 + ((i * 13) % 12) / 10, ph: (i * 0.137) % 1, noClip: true }; uw.add(m); BUB.push(m); }
function water(t) { CAUS.offset.set(t * 0.03, t * 0.02); for (const b of BUB) { const u = (t * 0.25 + b.userData.ph) % 1; b.position.set(b.userData.x + 0.03 * Math.sin(t * 3 + b.userData.ph * 9), u * SURF, b.userData.z); } RAYS.forEach((r, i) => r.material.opacity = 0.06 + 0.04 * Math.sin(t * 1.5 + i)); }
// big pool-side record clock (on the end wall)
const CLK0 = (() => { const [c, x] = canvas(1024, 360); const t = tx(c); const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.56), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, fog: false })); m.position.set(0, 1.55, -2.98); uw.add(m);
  return { m, set(sec) { x.fillStyle = '#081420'; x.fillRect(0, 0, 1024, 360); x.strokeStyle = '#ffd23f'; x.lineWidth = 14; x.strokeRect(7, 7, 1010, 346); const mm = Math.floor(sec / 60), ss = Math.floor(sec % 60);
    x.fillStyle = '#ff4040'; x.font = `900 250px ${FONT}`; x.textAlign = 'center'; x.fillText(`${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`, 512, 270); t.needsUpdate = true; } }; })();

// ======================= 2. pool deck (above water: tiled deck, oxygen tank, bench) =======================
const PO = V(80, 0, 0);
const deck = new THREE.Group(); deck.position.copy(PO); scene.add(deck);
{ const dm = std(0xeef3f5, { roughness: 0.6 }); const d1 = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), dm); d1.rotation.x = -Math.PI / 2; d1.position.set(0, 0, -2); deck.add(d1);
  const wat = new THREE.Mesh(new THREE.PlaneGeometry(10, 6), new THREE.MeshStandardMaterial({ color: 0x2fb0e0, emissive: 0x0a5a80, emissiveMap: CAUS, emissiveIntensity: 1, roughness: 0.1, metalness: 0.1 })); wat.rotation.x = -Math.PI / 2; wat.position.set(0, -0.08, 3); deck.add(wat);
  const edge = new THREE.Mesh(new THREE.BoxGeometry(10, 0.1, 0.25), std(0x2a6ab0)); edge.position.set(0, -0.04, 0.1); deck.add(edge);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0xf6f2ea, { roughness: 0.9 })); wall.position.set(0, 2, -3); deck.add(wall);
  const [c, x] = canvas(1024, 256); x.fillStyle = '#1a4a9a'; x.fillRect(0, 0, 1024, 256); x.fillStyle = '#fff'; x.font = `900 120px ${FONT}`; x.textAlign = 'center'; x.fillText('POOL', 512, 170);
  
  deck.add(prop('painted_wooden_bench', [-1.2, 0, -2.2], 0, 1.0));
  const s = new THREE.DirectionalLight(0xffffff, 2.4); s.position.set(2, 5, 4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); deck.add(s, s.target);
  deck.add(new THREE.HemisphereLight(0xffffff, 0x9ab0c0, 1.8)); }
// green oxygen tank with a hose and a mouthpiece-free label
const TANK = (() => { const g = new THREE.Group(); g.position.set(0.62, 0, -0.42); deck.add(g); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.9, 28), std(0x2f9a4a, { metalness: 0.5, roughness: 0.35 })); b.position.y = 0.45; b.castShadow = true; g.add(b);
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.11, 24, 12, 0, 6.3, 0, 1.6), std(0x2f9a4a, { metalness: 0.5, roughness: 0.35 })); top.position.y = 0.9; g.add(top);
  const v = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.08, 16), std(0xc0c4c8, { metalness: 0.9, roughness: 0.25 })); v.position.y = 1.03; g.add(v);
  const [c, x] = canvas(256, 256); x.fillStyle = '#fff'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#2f9a4a'; x.font = `900 120px ${FONT}`; x.textAlign = 'center'; x.fillText('O₂', 128, 170);
  const lb = new THREE.Mesh(new THREE.CylinderGeometry(0.112, 0.112, 0.22, 28, 1, true, -0.7, 1.4), new THREE.MeshStandardMaterial({ map: tx(c) })); lb.position.y = 0.55; g.add(lb); return g; })();

// ======================= 3. X-ray chest (real anatomy) =======================
const XO = V(0, -40, 0);
const xr = new THREE.Group(); xr.position.copy(XO); scene.add(xr);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#4fa0ff'); g.addColorStop(0.5, '#2a5fd0'); g.addColorStop(1, '#10276e'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  x.strokeStyle = 'rgba(160,210,255,0.18)'; x.lineWidth = 2; for (let i = 0; i < 1024; i += 32) { x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } for (let i = 0; i < 512; i += 32) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); }
  xr.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false }))); }
xr.add(new THREE.HemisphereLight(0xcfe6ff, 0x203050, 1.6)); { const d = new THREE.DirectionalLight(0xffffff, 1.8); d.position.set(1, 2, 3); xr.add(d); }
const AN = await (await fetch('./assets/anat/chest.json')).json(); const ABIN = await (await fetch('./assets/anat/chest.bin')).arrayBuffer();
const MATS = {
  bone: new THREE.MeshStandardMaterial({ color: 0xf2f8ff, emissive: 0x9cc8ff, emissiveIntensity: 0.45, roughness: 0.4 }),
  lung: new THREE.MeshStandardMaterial({ color: 0xff9fb0, emissive: 0xff5a7a, emissiveIntensity: 0.25, transparent: true, opacity: 0.4, depthWrite: false, roughness: 0.6 }),
  diaphragm: new THREE.MeshStandardMaterial({ color: 0xff6a4a, emissive: 0xff3a1a, emissiveIntensity: 0.35, transparent: true, opacity: 0.85, roughness: 0.5, side: THREE.DoubleSide }),
  airway: new THREE.MeshStandardMaterial({ color: 0x9ff0ff, emissive: 0x3fd0ff, emissiveIntensity: 0.5, roughness: 0.4 }) };
const chest = new THREE.Group(); xr.add(chest); const ORG = { diaphragm: null, lungs: [], airway: [] };
for (const p of AN.parts) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ABIN, p.off, p.n * 3), 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, MATS[p.kind]); m.userData.noClip = true; chest.add(m); if (p.kind === 'diaphragm') ORG.diaphragm = m; if (p.kind === 'lung') ORG.lungs.push(m); if (p.kind === 'airway') ORG.airway.push(m); if (p.kind === 'lung') m.renderOrder = 2; }
const DTOP = -0.031;
function spasmD(k) { const d = ORG.diaphragm; d.scale.set(1, 1 - 0.18 * k, 1); d.position.y = DTOP * 0.18 * k - 0.03 * k; MATS.diaphragm.emissiveIntensity = 0.35 + 1.4 * k;
  for (const l of ORG.lungs) { l.scale.set(1 + 0.03 * k, 1 + 0.06 * k, 1 + 0.03 * k); l.position.y = -0.012 * k; } }
// gas dots inside the lungs: blue O2 dots get replaced by grey CO2 dots (k = 0 all O2 .. 1 mostly CO2)
const GAS = []; { const bb = new THREE.Box3(); ORG.lungs.forEach(l => bb.expandByObject(l)); let sd = 11; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 70; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 10, 8), new THREE.MeshBasicMaterial({ color: 0x40c0ff, toneMapped: false })); const side = i % 2 ? 1 : -1;
    m.userData = { p: V(side * (0.03 + R() * 0.07), bb.min.y + 0.03 + R() * (bb.max.y - bb.min.y - 0.08), bb.min.z + 0.03 + R() * (bb.max.z - bb.min.z - 0.06)), ph: R(), th: R(), noClip: true }; m.renderOrder = 3; chest.add(m); GAS.push(m); } }
function gas(t, k, on = true) { for (const g of GAS) { g.visible = on; const co2 = g.userData.th < k; g.material.color.setHex(co2 ? 0x8a8f98 : 0x40c0ff); g.scale.setScalar(co2 ? 1.25 : 1); g.position.copy(g.userData.p).add(V(0.004 * Math.sin(t * 2 + g.userData.ph * 9), 0.004 * Math.cos(t * 1.7 + g.userData.ph * 7), 0)); } }
// brain alarm: a red pulse ring that grows from the top of the trachea
const ALARM = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 10, 48), new THREE.MeshBasicMaterial({ color: 0xff3030, transparent: true, opacity: 0, toneMapped: false })); ALARM.userData.noClip = true; chest.add(ALARM);

// ======================= people =======================
const VIT = makeReal({ who: 'real_dad', idle: [0.3, 0.35] }); scene.add(VIT.root);
const KID = makeReal({ who: 'real_mom', idle: [0.3, 0.35] }); scene.add(KID.root);
VIT.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x1c2026); o.material.roughness = 0.45; o.material.needsUpdate = true; } });
KID.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x2a9d8f); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }
// floating face-down underwater: the standing idle pose tipped forward 90 degrees, slowly drifting
const FLOAT = W2(V(0, 1.05, 0.2), UO);
function floatVit(t, sink = 0) { VIT.root.visible = true; VIT.tick(t); VIT.setPose({ clip: '56_07', from: 0.6, speed: 0.2, head: [0.25, 0, 0] }); VIT.root.position.copy(UO).add(V(0, 1.5 - 0.45 * sink + 0.02 * Math.sin(t * 0.8), -0.7)); VIT.root.quaternion.setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)); VIT.root.updateMatrixWorld(true); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 80);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
const UWFOG = new THREE.FogExp2(0x22b0e6, 0.09);
function base(t, w = 'uw') { if (typeof ROPE !== 'undefined') ROPE.visible = true; RAYS.forEach(r => r.visible = true); VIT.root.visible = KID.root.visible = false; uw.visible = w === 'uw'; deck.visible = w === 'deck'; xr.visible = w === 'xr'; faceKey.intensity = 0; scene.fog = w === 'uw' ? UWFOG : null; water(t); spasmD(0); gas(t, 0, false); ALARM.material.opacity = 0; CLK0.m.visible = false; HEADG.visible = false; hs.visible = w === 'hs'; SLED.visible = false; scene.background = new THREE.Color(0xdfeef5); }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">830 FEET ON<br>ONE BREATH?</div>`;
function key(P, off, i = 1.4) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = i; return hp; }
function faceCam(t, P, dist, side = 0, up = 0, fov = 38, push = 0.15, k = 0) { const hp = P.headPos(); const f = P.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const d = dist * (1 - push * smooth(k)); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sd, side * d).add(V(0, up, 0)).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), fov, 0.02); return hp; }
// camera under the floating diver looking up at his face (his face points down)
function underCam(t, dist = 0.7, side = 0.25, fov = 40, k = 0) { const hp = VIT.headPos(); key(VIT, V(0.2, -0.6, 0.2), 2.2); const d = dist * (1 - 0.15 * smooth(k));
  shotCam(hp.clone().add(V(side * d, -d, 0.35 * d)).add(hand(t, 2)), hp.clone().add(V(0, 0, -0.12)), fov, 0.0); return hp; }
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO).add(hand(performance.now() * 0.001, 0)), look.clone().add(XO), fov, roll);
const VSPOT = W2(V(0.2, 0, -0.35), PO);
// ======================= ocean column: rope + weighted sled (he rides it feet-first, head up) =======================
const ROPE = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 80, 8), std(0xf2e6c8, { roughness: 0.9 })); ROPE.position.set(0.22, SURF - 40, 0); ROPE.userData.noClip = true; uw.add(ROPE);
const SLED = new THREE.Group(); uw.add(SLED);
{ const al = std(0xd8dde2, { metalness: 0.7, roughness: 0.3 }), dark = std(0x30343a, { metalness: 0.5, roughness: 0.4 }), yel = std(0xffc21a, { roughness: 0.4 });
  for (const x of [-0.12, 0.12]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 1.9, 10), al); r.position.set(x, 0.95, -0.16); SLED.add(r); }
  const plate = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.04, 0.34, 2, 0.01), yel); plate.position.set(0, -0.02, 0.0); SLED.add(plate);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.34, 10), al); bar.rotation.z = Math.PI / 2; bar.position.set(0, 1.9, -0.16); SLED.add(bar);
  for (const x of [-0.1, 0.1]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.32, 18), dark); w.position.set(x, -0.2, -0.05); SLED.add(w); }
  const guide = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 8, 16), al); guide.rotation.x = Math.PI / 2; guide.position.set(0.22, 1.2, 0); SLED.add(guide);
  SLED.traverse(o => { o.userData.noClip = true; if (o.isMesh) o.castShadow = true; }); }
// trail of bubbles streaming up past him
const TRAIL = []; for (let i = 0; i < 30; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.01 + (i % 3) * 0.006, 10, 8), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, roughness: 0.1, metalness: 0.3 })); m.userData = { ph: (i * 0.161) % 1, x: ((i * 7) % 10) / 10 - 0.5, z: ((i * 3) % 10) / 10 - 0.3, noClip: true }; uw.add(m); TRAIL.push(m); }
function trail(t, y, on = true, speed = 1.5) { for (const b of TRAIL) { b.visible = on; const u = (t * speed * 0.4 + b.userData.ph) % 1; b.position.set(b.userData.x * 0.7, y + 0.5 + u * 3.2, b.userData.z * 0.8 + 0.2); } }
// the sea gets darker as he goes down (0 = near the surface .. 1 = 830 ft)
const deep = (k) => { const c = new THREE.Color(0x1590d8).lerp(new THREE.Color(0x041a3a), k); UWFOG.color.copy(c); UWFOG.density = 0.09 + 0.12 * k; scene.background = c.clone(); };
function ride(t, y, extra = {}) { SLED.visible = true; SLED.position.set(0, y, 0); place(VIT, t, UO.clone().add(V(0, y + 0.02, 0.0)), 0, '56_07', 0.6, 0.2, extra); }
const NIT = (f) => VIT.setFace({ blink: 0.0, brow: 0.2, look: [0, 0], ...f });
const depthChip = (ft) => chip(`${Math.round(ft)} FT`, '#081a30', '#4fd0ff', 76);

// ======================= X-ray head (skull + brain, BodyParts3D) for the strokes =======================
const HO2 = V(0, -80, 0);
const HEADG = new THREE.Group(); HEADG.position.copy(HO2); scene.add(HEADG);
{ const [c, x] = canvas(512, 1024); const g = x.createRadialGradient(256, 420, 40, 256, 512, 700); g.addColorStop(0, '#2fb3a8'); g.addColorStop(0.5, '#17707a'); g.addColorStop(1, '#0b3640'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  HEADG.add(new THREE.Mesh(new THREE.SphereGeometry(18, 32, 16), new THREE.MeshBasicMaterial({ map: tx(c), side: THREE.BackSide, toneMapped: false })));
  HEADG.add(new THREE.HemisphereLight(0xffffff, 0x203050, 2.0)); const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(1, 2, 3); HEADG.add(d); }
const HP = await (await fetch('./assets/anat/head.json')).json(); const HB = new Float32Array(await (await fetch('./assets/anat/head.bin')).arrayBuffer());
const SC = 0.001;
const C0 = V(0, -95, 1540);
const toL = (X, Y, Z) => V(X * SC, (Z - C0.z) * SC, -(Y - C0.y) * SC);
const HEADM = new THREE.Group(); HEADG.add(HEADM);
const boneHM = new THREE.MeshStandardMaterial({ color: 0xf6fbff, emissive: 0x9cd8ff, emissiveIntensity: 0.15, roughness: 0.4, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide });
const brainM = new THREE.MeshPhysicalMaterial({ color: 0xffb0c4, emissive: 0xff6a90, emissiveIntensity: 0.3, roughness: 0.45, clearcoat: 0.6, transparent: true, opacity: 0.45, depthWrite: false });
for (const g of ['skull', 'brain', 'frontal']) { const ps = HP.parts.filter(p => p.group === g); const n = ps.reduce((a, p) => a + p.count, 0); const arr = new Float32Array(n * 3); let o = 0;
  for (const p of ps) for (let i = 0; i < p.count; i++) { const k = (p.start / 3 + i) * 3; const v = toL(HB[k], HB[k + 1], HB[k + 2]); arr[o++] = v.x; arr[o++] = v.y; arr[o++] = v.z; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, g === 'skull' ? boneHM : brainM); m.renderOrder = g === 'skull' ? 7 : 4; m.userData.noClip = true; HEADM.add(m); }
HEADG.updateMatrixWorld(true); const HBB = new THREE.Box3().setFromObject(HEADM); const HCEN = HBB.getCenter(V()).sub(HO2); const HSIZE = HBB.getSize(V());
// nitrogen bubbles in the brain arteries + red stroke spots
const NB = []; for (let i = 0; i < 24; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.002 + (i % 3) * 0.001, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0.95 }));
  const a = i * 2.39996; m.userData = { a, r: 0.02 + (i % 5) * 0.012, ph: (i * 0.29) % 1, noClip: true }; m.renderOrder = 9; HEADM.add(m); NB.push(m); }
const SPOTS = []; for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.007, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  m.position.copy(HCEN).add(V([-0.03, 0.035, -0.015, 0.02][i], [0.03, 0.02, 0.0, 0.045][i], [0.01, -0.02, 0.03, -0.01][i])); m.userData.noClip = true; m.renderOrder = 10; HEADM.add(m); SPOTS.push(m); }
function strokes(t, k) { NB.forEach(b => { const u = (t * 0.6 + b.userData.ph) % 1; b.position.copy(HCEN).add(V(Math.cos(b.userData.a) * b.userData.r, -0.09 + u * 0.13, Math.sin(b.userData.a) * b.userData.r * 0.8)); });
  SPOTS.forEach((s, i) => { const on = range(k, i * 0.22, 0.12); s.material.opacity = on * (0.6 + 0.3 * Math.sin(t * 10 + i)); s.scale.setScalar(0.5 + on * (1 + 0.2 * Math.sin(t * 8 + i))); }); }
const hCam = (off, lookOff, fov = 34) => { const c = HO2.clone().add(HCEN); shotCam(c.clone().add(off), c.clone().add(lookOff), fov, 0.02); };

// ======================= hospital: his chair + rehab parallel bars =======================
const HS0 = V(120, 0, 0);
const hs = new THREE.Group(); hs.position.copy(HS0); scene.add(hs);
{ const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xc9d4d2, { roughness: 0.55 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; hs.add(fl);
  const wm = std(0xe8ecd8, { roughness: 0.9 }); for (const [pos, ry] of [[[0, 1.6, -1.6], 0], [[-2.6, 1.6, 0], Math.PI / 2], [[2.6, 1.6, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(12, 3.2), wm); m.position.set(...pos); m.rotation.y = ry; m.receiveShadow = true; hs.add(m); }
  const [c, x] = canvas(512, 640); const g = x.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, '#9fd2ff'); g.addColorStop(1, '#e6f4ff'); x.fillStyle = g; x.fillRect(0, 0, 512, 640);
  x.strokeStyle = '#f7f7f2'; x.lineWidth = 26; x.strokeRect(0, 0, 512, 640); x.beginPath(); x.moveTo(256, 0); x.lineTo(256, 640); x.stroke();
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.25), new THREE.MeshBasicMaterial({ map: tx(c), toneMapped: false })); win.position.set(-0.9, 1.7, -1.585); hs.add(win);
  const steel = std(0xb8c2c8, { metalness: 0.6, roughness: 0.35 });
  // parallel bars along z at x = 1.2 +- 0.38
  for (const dx of [-0.38, 0.38]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 2.6, 12), steel); r.rotation.x = Math.PI / 2; r.position.set(1.2 + dx, 0.95, 0.0); hs.add(r);
    for (const z of [-1.2, 0, 1.2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.95, 10), steel); p.position.set(1.2 + dx, 0.475, z); hs.add(p); } }
  const mat = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.01, 2.8), std(0x3a7bd5, { roughness: 0.8 })); mat.position.set(1.2, 0.005, 0); hs.add(mat);
  hs.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.userData.noClip = true; } });
  const s = new THREE.DirectionalLight(0xfff4e0, 2.2); s.position.set(-2, 4, 3); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); hs.add(s, s.target);
  hs.add(new THREE.HemisphereLight(0xffffff, 0x9aa0a0, 1.8)); }
const SEAT = W2(V(-0.6, 0, -0.55), HS0); hs.add(prop('WoodenChair_01', [-0.6, 0, -0.55 - 0.24], 0, 1.0));
const sitDown = (t) => { place(VIT, t, SEAT, 0, '13_04', 3.8, 0.0001, { seat: { ref: 4.0, y: 0.45 } }); };
const walkBars = (t, k) => place(VIT, t, W2(V(1.2, 0, lerp(-0.9, 0.5, k)), HS0), 0, '02_01', 0.5, 0.45);
// hospital clothes: grey-blue (wetsuit stays black in the sea)
let suitMat = null; VIT.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) suitMat = o.material; if (o.isMesh && /shoe/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.color.set(0x15181c); } });
const suit = (sea) => { suitMat.color.set(sea ? 0x1c2026 : 0x7f93a8); suitMat.roughness = sea ? 0.45 : 0.9; };

const FN = [
  // 0 HOOK: he plunges down on the sled past the camera, depth counter races to 830 FT, water darkens (frame 1 moving)
  (t, T) => { base(t, 'uw'); suit(true); const k = smooth(range(t, 0, T.dur * 0.9)); const y = -0.8 - 9 * k - 0.6 * t; ride(t, y); NIT({ blink: 1 }); deep(k); trail(t, y, true, 2.5);
    key(VIT, V(0.3, 0.4, 0.6), 1.8); shotCam(UO.clone().add(V(0.8, y + 2.0 + 0.4 * (1 - k), 2.3)).add(hand(t, 3)), UO.clone().add(V(0, y + 1.25, 0)), 46, 0.06 * Math.sin(t * 2));
    return { exposure: 1.2, gfx: Q(t) + gfxBox(depthChip(830 * k), 50) }; },
  // 1 Herbert Nitsch rode a heavy sled down a rope into the dark: side wide, the sled slides down the rope into the dark
  (t, T) => { base(t, 'uw'); suit(true); const y = -1 - 1.2 * t; ride(t, y); NIT({ blink: 1 }); deep(0.55 + 0.15 * smooth(t / T.dur)); trail(t, y, true, 2);
    key(VIT, V(0.4, 0.5, 0.7), 2.0); shotCam(UO.clone().add(V(-1.8, y + 1.15, 2.7)).add(hand(t, 2)), UO.clone().add(V(0.05, y + 0.95, 0)), 50, 0.0);
    return { exposure: 1.2, gfx: gfxBox(chip('HERBERT NITSCH', '#ffd23f', '#111', 60 * pop(t, 0.05)) + '<br><br>' + chip('SLED + ROPE', '#fff', '#111', 50 * pop(t, 0.7)), 8) }; },
  // 2 the water squeezed his lungs to the size of lemons: X-ray chest, the lungs shrink hard
  (t, T) => { base(t, 'xr'); const k = smooth(range(t, 0.2, T.dur * 0.6)); for (const l of ORG.lungs) { l.scale.set(1 - 0.55 * k, 1 - 0.6 * k, 1 - 0.55 * k); l.position.y = 0.02 * k; } MATS.lung.emissiveIntensity = 0.25 + 0.6 * k; MATS.lung.opacity = 0.45 + 0.3 * k;
    xrCam(L3(V(0.18, 0.02, 0.85), V(0.12, 0.02, 0.7), smooth(t / T.dur)), V(0, 0.0, 0), 38, 0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('PRESSURE ×26', '#c8323a', '#fff', 60 * pop(t, 0.1)) + '<br><br>' + (t > T.dur * 0.5 ? chip('LUNGS = 🍋 SIZE', '#ffd23f', '#111', 56 * pop(t, T.dur * 0.5)) : ''), 8) }; },
  // 3 on the way up nitrogen put him to sleep underwater: close on his face at the 60 ft stop, eyes close, he drifts
  (t, T) => { base(t, 'uw'); suit(true); const y = -1.2 + 0.03 * Math.sin(t); ride(t, y, { head: [0.25 * smooth(range(t, 0.6, 1.2)), 0, 0.1 * smooth(range(t, 0.6, 1.2))] }); NIT({ blink: t > 0.9 ? 1 : blinkAt(t + 0.3) }); deep(0.25); trail(t, y, false);
    key(VIT, V(0.3, 0.3, 0.6), 2.2); faceCam(t, VIT, 0.85, 0.25, -0.05, 38, 0.15, t / T.dur);
    return { exposure: 1.2, gfx: gfxBox(chip('60 FT', '#081a30', '#4fd0ff', 64) + '<br><br>' + (t > 0.9 ? chip('ASLEEP 💤', '#fff', '#111', 58 * pop(t, 0.9)) : ''), 8) }; },
  // 4 bubbles reached his brain, a series of small strokes: X-ray head, white bubbles rise, red spots flash one by one
  (t, T) => { base(t, 'xr'); xr.visible = false; HEADG.visible = true; strokes(t, smooth(range(t, 0.2, T.dur * 0.8)));
    hCam(L3(V(0.36, 0.04, 0.34), V(0.3, 0.04, 0.28), smooth(t / T.dur)), V(0, 0.0, 0), 38);
    return { exposure: 1.05, bloom: 0.9, gfx: gfxBox(chip('N₂ BUBBLES', '#fff', '#111', 56) + '<br><br>' + (t > 0.6 ? chip('SMALL STROKES', '#c8323a', '#fff', 58 * pop(t, 0.6)) : ''), 8) }; },
  // 5 doctors said he'd never walk again: hospital, he sits slumped in the chair, his head drops
  (t, T) => { base(t, 'hs'); suit(false); sitDown(t); VIT.setFace({ worry: 0.6, brow: 0.3, blink: blinkAt(t + 0.5), look: [0, -0.2] }); key(VIT, V(0.4, 0.3, 0.8));
    const hp = VIT.headPos(); shotCam(hp.clone().add(V(0.3, 0.05, lerp(1.1, 0.95, smooth(t / T.dur)))).add(hand(t, 1)), hp.clone().add(V(0, -0.15, 0)), 40, 0.01);
    return { exposure: 1.05, gfx: gfxBox(chip('"NEVER WALK AGAIN"', '#555', '#fff', 54 * pop(t, 0.1)), 8) }; },
  // 6 months learning to walk and talk again: he walks slowly between rehab bars toward the camera
  (t, T) => { base(t, 'hs'); suit(false); const k = smooth(t / T.dur); walkBars(t, k); VIT.setFace({ brow: 0.3, blink: blinkAt(t + 0.2), look: [0, 0] }); key(VIT, V(0.3, 0.4, 0.9));
    const hp = VIT.headPos(); shotCam(W2(V(1.55, 1.45, 2.4), HS0).add(hand(t, 1)), hp.clone().add(V(0, -0.45, 0)), 42, 0.0);
    return { exposure: 1.05, gfx: gfxBox(chip('MONTHS OF REHAB', '#2fbf5a', '#fff', 56 * pop(t, 0.1)), 8) }; },
  // 7 two years later back into the sea, just for fun: bright blue near the surface, he glides face-down under the sun rays, held ~2 s
  (t, T) => { base(t, 'uw'); suit(true); deep(0); floatVit(t, 1.6); VIT.root.position.x += 0.25 * t - 0.6; VIT.root.updateMatrixWorld(true); VIT.setFace({ blink: 1, smile: 0.4 }); trail(t, 0, false);
    ROPE.visible = false; RAYS.forEach(r => r.visible = false); const mid = VIT.headPos().add(VIT.root.position).multiplyScalar(0.5); shotCam(mid.clone().add(V(4.2, 0.7, 0.8 - 0.15 * t)).add(hand(t, 1)), mid.clone().add(V(0, 0.1, -0.15 * t)), 44, 0.0); VIT.root.position.z -= 0.15 * t; VIT.root.rotation.z = 0.06 * Math.sin(t * 1.5); VIT.root.updateMatrixWorld(true); key(VIT, V(0.2, 0.5, 0.6), 2.0);
    return { exposure: 1.15, gfx: t > 1.0 ? gfxBox(chip('JUST FOR FUN', '#ffd23f', '#111', 62 * pop(t, 1.0)), 8) : '' }; },
];
const CUTS = {};
const PUNCH = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { VIT, KID, CAM, scene, THREE, HAVE, chest };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
