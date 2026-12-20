// "How He Held His Breath for 29 Minutes" (What If). Facts: Guinness World Records news 10 Sep 2025: Vitomir Maricic (Croatia), 29 min 3 s underwater
// (14 June 2025), beat Budimir Sobat's 24:37.36; took his last breath from an oxygen tank; diaphragm contractions got worse; rising CO2 makes the brain signal
// to breathe; dive reflex slows the heart. Anatomy: BodyParts3D (c) DBCLS CC BY-SA 2.1 JP.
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
for (const n of ['painted_wooden_bench'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/ck_relief'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_dad', 'real_teen'], okClips);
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
{ const tm = new THREE.MeshStandardMaterial({ map: tileTex, roughness: 0.5, emissive: 0xffffff, emissiveMap: CAUS, emissiveIntensity: 0.18 });
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), tm); fl.rotation.x = -Math.PI / 2; uw.add(fl);
  const wm = new THREE.MeshStandardMaterial({ map: tileTex, roughness: 0.5 }); for (const [pos, ry] of [[[0, 1, -3], 0], [[-4, 1, 0], Math.PI / 2], [[4, 1, 0], -Math.PI / 2]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(16, 2), wm); m.position.set(...pos); m.rotation.y = ry; uw.add(m); }
  // lane line on the floor
  const lane = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 16), std(0x123a7a)); lane.rotation.x = -Math.PI / 2; lane.position.set(0.6, 0.005, 0); uw.add(lane);
  // water surface seen from below: bright rippled sheet
  const sm = new THREE.MeshBasicMaterial({ color: 0xc8f8ff, transparent: true, opacity: 0.9, side: THREE.DoubleSide, toneMapped: false, fog: false }); const s = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), sm); s.rotation.x = Math.PI / 2; s.position.y = SURF; uw.add(s); uw.userData.surf = s;
  const d = new THREE.DirectionalLight(0xe8fbff, 2.4); d.position.set(1, 6, 2); uw.add(d, d.target); uw.add(new THREE.HemisphereLight(0xcff6ff, 0xd8eef2, 2.6)); }
// light shafts from the surface
const RAYS = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.25, 2.2, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  m.position.set(-1.6 + i * 0.55, SURF - 1.1, -2.4 + (i % 3) * 0.25); m.rotation.z = 0.15; m.userData.noClip = true; uw.add(m); RAYS.push(m); }
// rising bubbles (from the pool floor jets, not from him)
const BUB = []; for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008 + (i % 4) * 0.004, 10, 8), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, roughness: 0.1, metalness: 0.3 }));
  m.userData = { x: -2 + ((i * 37) % 40) / 10, z: -1.6 + ((i * 13) % 12) / 10, ph: (i * 0.137) % 1, noClip: true }; uw.add(m); BUB.push(m); }
function water(t) { CAUS.offset.set(t * 0.03, t * 0.02); for (const b of BUB) { const u = (t * 0.25 + b.userData.ph) % 1; b.position.set(b.userData.x + 0.03 * Math.sin(t * 3 + b.userData.ph * 9), u * SURF, b.userData.z); } RAYS.forEach((r, i) => r.material.opacity = 0.06 + 0.04 * Math.sin(t * 1.5 + i)); }
// big pool-side record clock (on the end wall)
const CLK = (() => { const [c, x] = canvas(1024, 360); const t = tx(c); const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.56), new THREE.MeshBasicMaterial({ map: t, toneMapped: false, fog: false })); m.position.set(0, 1.55, -2.98); uw.add(m);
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
const KID = makeReal({ who: 'real_teen', idle: [0.3, 0.35] }); scene.add(KID.root);
VIT.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x1c2026); o.material.roughness = 0.45; o.material.needsUpdate = true; } });
KID.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0xff7a2a); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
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
function base(t, w = 'uw') { VIT.root.visible = KID.root.visible = false; uw.visible = w === 'uw'; deck.visible = w === 'deck'; xr.visible = w === 'xr'; faceKey.intensity = 0; scene.fog = w === 'uw' ? UWFOG : null; water(t); spasmD(0); gas(t, 0, false); ALARM.material.opacity = 0; CLK.set(0); CLK.m.visible = true; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 62px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">29 MINUTES<br>WITHOUT AIR?</div>`;
function key(P, off, i = 1.4) { const hp = P.headPos(); faceKey.position.copy(hp).add(off); faceKey.target.position.copy(hp); faceKey.intensity = i; return hp; }
function faceCam(t, P, dist, side = 0, up = 0, fov = 38, push = 0.15, k = 0) { const hp = P.headPos(); const f = P.mouthPos().sub(hp); f.y = 0; f.normalize(); const sd = V(f.z, 0, -f.x);
  const d = dist * (1 - push * smooth(k)); shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sd, side * d).add(V(0, up, 0)).add(hand(t, 2)), hp.clone().add(V(0, -0.1, 0)), fov, 0.02); return hp; }
// camera under the floating diver looking up at his face (his face points down)
function underCam(t, dist = 0.7, side = 0.25, fov = 40, k = 0) { const hp = VIT.headPos(); key(VIT, V(0.2, -0.6, 0.2), 2.2); const d = dist * (1 - 0.15 * smooth(k));
  shotCam(hp.clone().add(V(side * d, -d, 0.35 * d)).add(hand(t, 2)), hp.clone().add(V(0, 0, -0.12)), fov, 0.0); return hp; }
const xrCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO).add(hand(performance.now() * 0.001, 0)), look.clone().add(XO), fov, roll);
const VSPOT = W2(V(0.2, 0, -0.35), PO);
const FN = [
  // 0 HOOK: under the water, a man floats face-down, the red pool clock races to 29:03 behind him
  (t, T) => { base(t, 'uw'); floatVit(t, 0.6); VIT.setFace({ blink: 1, look: [0, 0] }); const sec = Math.min(1743, 1743 * smooth(range(t, 0, T.dur * 0.9)));
    const hp = VIT.headPos(); key(VIT, V(0.4, -0.5, 0.2), 2.2); const kk = smooth(t / T.dur); shotCam(L3(hp.clone().add(V(1.1, -0.3, -0.1)), hp.clone().add(V(0.9, -0.26, -0.1)), kk).add(hand(t, 2)), hp.clone().add(V(0, -0.03, -0.15)), 44, 0.02);
    const clk = `<span style="display:inline-block;font:900 120px Montserrat,Cap,sans-serif;background:#081420;color:#ff4040;padding:4px 30px;border:8px solid #ffd23f;border-radius:16px">${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(Math.floor(sec % 60)).padStart(2, '0')}</span>`;
    return { exposure: 1.05, bloom: 0.5, gfx: Q(t) + gfxBox(clk, 19) }; },
  // 1 most of us give up in a minute (and not because oxygen runs out): a teen on the deck holds his breath, gives up with a gasp at 0:58 -> X-ray lungs still full of blue O2
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t, 'deck'); const gaspt = cut * 0.6; place(KID, t, W2(V(-0.2, 0, -0.5), PO), 0.15, '56_07', 0.6, 0.35, t < gaspt ? {} : { head: [-0.15 * smooth((t - gaspt) / 0.3), 0, 0] });
      KID.setFace(t < gaspt ? { brow: 0.6, worry: 0.6, blink: 0, look: [0, 0] } : { jaw: 0.8, o: 0.7, wide: 0.6, blink: 0, look: [0, 0.2] }); key(KID, V(0.5, 0.3, 0.6));
      faceCam(t, KID, 0.95, 0.15, -0.04, 38, 0.15, t / cut); const sec = Math.min(58, Math.round(lerp(40, 58, t / gaspt)));
      return { exposure: 1.05, gfx: gfxBox(t < gaspt ? chip(`0:${sec}`, '#fff', '#111', 84) : chip('GAVE UP!', '#ff4d4d', '#fff', 80 * pop(t, gaspt)), 8) }; }
    const u = t - cut; base(t, 'xr'); gas(t, 0.15); xrCam(L3(V(0.25, 0.05, 0.75), V(0.18, 0.04, 0.6), smooth(u / (T.dur - cut))), V(0, 0.02, 0), 36, 0.03);
    return { exposure: 1.05, bloom: 0.6, gfx: gfxBox(chip('OXYGEN: STILL PLENTY', '#40a0ff', '#fff', 52 * pop(u, 0.05)), 9) }; },
  // 2 carbon dioxide builds up and the brain sounds the alarm: grey CO2 dots take over, red alarm rings pulse up the airway
  (t, T) => { base(t, 'xr'); gas(t, 0.15 + 0.7 * smooth(range(t, 0.1, T.dur * 0.6))); const a = t > T.dur * 0.55; if (a) { const u = ((t - T.dur * 0.55) * 1.6) % 1; ALARM.material.opacity = 0.8 * (1 - u); ALARM.scale.setScalar(0.02 + 0.12 * u); ALARM.position.set(0, 0.16, -0.06); ALARM.rotation.x = Math.PI / 2; }
    xrCam(L3(V(-0.3, 0.08, 0.7), V(-0.22, 0.07, 0.56), smooth(t / T.dur)), V(0, 0.03, 0), 36, -0.03);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(a ? chip('BRAIN: ALARM!', '#ff3030', '#fff', 70 * pop(t, T.dur * 0.55)) : chip('CO₂ BUILDS UP', '#8a8f98', '#fff', 64 * pop(t, 0.05)), 9) }; },
  // 3 your diaphragm starts jumping: the diaphragm jerks again and again
  (t, T) => { base(t, 'xr'); gas(t, 0.85); const k = Math.max(0, Math.sin(t * 9)) ** 3; spasmD(k);
    xrCam(L3(V(0.35, -0.12, 0.55), V(0.28, -0.1, 0.45), smooth(t / T.dur)), V(0, -0.05, 0), 36, 0.03);
    return { exposure: 1.05, bloom: 0.7, gfx: gfxBox(chip('SPASM!', '#ff6a4a', '#fff', 84 * (1 + 0.1 * k)), 9) }; },
  // 4 in 2025 Vitomir Maricic breathed pure oxygen, then went under: on the deck by the O2 tank -> slips under the surface
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t, 'deck'); place(VIT, t, VSPOT, -0.3, '56_07', 0.6, 0.35); VIT.setFace({ blink: blinkAt(t + 0.4), look: [0, 0] }); key(VIT, V(0.5, 0.3, 0.6));
      shotCam(L3(W2(V(0.85, 1.6, 1.3), PO), W2(V(0.75, 1.58, 1.05), PO), smooth(t / cut)).add(hand(t, 2)), W2(V(0.3, 1.3, -0.4), PO), 42, 0.02);
      return { exposure: 1.05, gfx: gfxBox(t < cut * 0.45 ? chip('2025', '#fff', '#111', 84 * pop(t, 0.05)) : chip('VITOMIR MARIČIĆ', '#1a4a9a', '#fff', 56 * pop(t, cut * 0.45)), 8) + gfxBox(chip('100% OXYGEN', '#2f9a4a', '#fff', 50), 19) }; }
    const u = t - cut; base(t, 'uw'); floatVit(t, smooth(u / (T.dur - cut))); VIT.setFace({ blink: 1 }); underCam(t, 0.9, 0.3, 42, u / (T.dur - cut));
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('UNDER', '#1a4a9a', '#fff', 70 * pop(u, 0.05)), 8) }; },
  // 5 his heart slowed and he fought those spasms for 29 minutes: under him, the clock races past 20:00 to 29:03
  (t, T) => { base(t, 'uw'); floatVit(t, 1); VIT.setFace({ blink: 1, brow: 0.3 * Math.max(0, Math.sin(t * 4)) }); const sec = 1743 * smooth(range(t, 0.2, T.dur - 0.5)); CLK.set(sec); const cut = T.dur * 0.4;
    if (t < cut) underCam(t, 0.75, -0.3, 40, t / cut);
    else { const hp = VIT.headPos(); key(VIT, V(0.4, -0.5, 0.2), 2.2); shotCam(L3(hp.clone().add(V(0.95, -0.28, -0.1)), hp.clone().add(V(0.8, -0.25, -0.1)), smooth(range(t, cut, T.dur - cut))).add(hand(t, 2)), hp.clone().add(V(0, -0.03, -0.15)), 44, 0.02); }
    const clk = `<span style="display:inline-block;font:900 110px Montserrat,Cap,sans-serif;background:#081420;color:#ff4040;padding:4px 30px;border:8px solid #ffd23f;border-radius:16px">${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(Math.floor(sec % 60)).padStart(2, '0')}</span>`;
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(t < cut ? chip('HEART SLOWS', '#ff4d6d', '#fff', 66 * pop(t, 0.05)) : chip('NEW RECORD', '#ffd23f', '#111', 70 * pop(t, T.dur - 0.5)), 8) + (t >= cut ? gfxBox(clk, 17) : '') }; },
  // 6 never try this in water. Blackouts kill: empty pool from below, warning chips
  (t, T) => { base(t, 'uw'); CLK.m.visible = false; shotCam(L3(W2(V(-0.6, 0.6, 1.8), UO), W2(V(-0.5, 0.55, 1.5), UO), smooth(t / T.dur)).add(hand(t, 2)), W2(V(0.1, 1.7, -1.0), UO), 46, -0.03);
    return { exposure: 1.05, bloom: 0.5, gfx: gfxBox(chip('⚠ NEVER TRY THIS', '#ff3030', '#fff', 52 * pop(t, 0.05)) + (t > T.dur * 0.5 ? '<br><br>' + chip('BLACKOUTS KILL', '#111', '#fff', 60 * pop(t, T.dur * 0.5)) : ''), 8) }; },
  // 7 and yes, this man really... (loops into the hook): back under the floating diver, clock running
  (t, T) => { base(t, 'uw'); floatVit(t, 0.6); VIT.setFace({ blink: 1 }); CLK.set(1743 * smooth(t / T.dur) * 0.3); underCam(t, 0.8, 0.2, 42, t / T.dur);
    return { exposure: 1.05, bloom: 0.5 }; },
];
const CUTS = {};
const PUNCH = { 0: [[1.3, 0.86], [2.5, 0.88]], 2: [[1.4, 0.88]], 3: [[1.2, 0.86]], 6: [[1.1, 0.86]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { VIT, KID, CAM, scene, THREE, HAVE, chest };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
