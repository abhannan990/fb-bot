// "The Sergeant Who Gave Sherman Tanks Teeth" - Military Short (19 Dec 2026): named real person + tank trick.
// Normandy 1944: Sgt Curtis G. Culin welded prongs cut from German beach obstacles onto a Sherman so it could punch
// through the hedgerow banks instead of climbing them (and showing its thin belly). ~3 in 5 First Army Shermans got them.
// Sherman model 'M4 Sherman' by barking_dogo (Sketchfab CC-BY), REAL MakeHuman sergeant with Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, sparkBurst, flare, glowTex, smokeSprite, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen'], { cu_weld: K('fb_cramp'), mt_strike: K('mt_strike') });
await preload(['sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(2) + 0.5, B(3) - 0.05, 'THIN BELLY', 54],
  [B(3) + 0.2, B(4) - 0.05, 'SGT CURTIS CULIN', 46],
  [B(4) + 0.3, B(5) - 0.05, 'GERMAN BEACH OBSTACLE', 38],
  [B(7) + 0.3, B(8) - 0.05, '3 IN 5 SHERMANS', 46],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'THROUGH A<br>WALL?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.3, bloom: 0.4, ...o });

// ---------- props ----------
const steelM = () => new THREE.MeshStandardMaterial({ color: 0x5a5650, roughness: 0.55, metalness: 0.75, map: noiseTex('#6a6660', '#5a3a26', { rep: 1, blobs: 600, seed: 5 }) });
function teeth(T) {   // 5 flat prongs + a cross bar across the lower front hull (tank faces +x, front at box max x)
  const b = new THREE.Box3().setFromObject(T); const g = new THREE.Group(); const m = steelM();
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 2.3), m); g.add(bar);
  for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.06, 0.09), m); p.position.set(0.3, -0.02, -0.9 + i * 0.45); p.rotation.z = -0.12; g.add(p);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.22, 4), m); tip.rotation.z = -Math.PI / 2; tip.position.set(0.62, -0.06, -0.9 + i * 0.45); g.add(tip); }
  g.position.set(b.max.x - 0.12, 0.62, (b.min.z + b.max.z) / 2); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
function hedgehog() {   // Czech hedgehog: three crossed steel angle beams
  const g = new THREE.Group(); const m = steelM();
  for (let i = 0; i < 3; i++) { const beam = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.12), m); const q = new THREE.Euler([0, 0, 0.95][i], [0, 1.05, -1.05][i] , [0.62, 0.62, 0.62][i]); beam.rotation.copy(q); g.add(beam); }
  g.position.y = 0.55; g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
// hedgerow bank: long earth bank (rounded) topped with bushes
function bank(len = 24, seed = 3) {
  const g = new THREE.Group(); const earth = new THREE.MeshStandardMaterial({ map: noiseTex('#5a4630', '#3a2e20', { rep: 6, seed }), roughness: 1 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, len, 18, 1), earth); body.rotation.x = Math.PI / 2; body.scale.set(1.3, 1, 1); body.position.y = 0.2; body.receiveShadow = body.castShadow = true; g.add(body);
  const bms = [0x2e4a1a, 0x3a5a22, 0x26401a, 0x44622a].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 1, flatShading: false })); let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < len * 3; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35 + rn() * 0.45, 2), bms[i % 4]); b.position.set((rn() - 0.5) * 1.0, 1.2 + rn() * 0.9, -len / 2 + i / 3); b.scale.y = 1.2 + rn() * 0.6; b.castShadow = true; g.add(b); }
  return g;
}
function gi(scene) {
  const p = makeReal({ who: 'real_teen', height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#8f8a62'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true); scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }

// ---------- the bocage: green fields boxed in by banks, the Sherman faces +x toward the bank at x = BX ----------
const BX = 6.0;
function field(makeStage, { teeth: th = true, xr = false, grid = false } = {}) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-4, 9, -6], sun: 1.8 });
  setSky(scene, 0x7c94b0, 0xaabccc, 0xd4d8cc, 0x4a5a30);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe4e8d8); h.groundColor.set(0x4a5030); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#5a6a34', '#3a4a22', { rep: 40, seed: 5 });
  scene.fog = new THREE.Fog(0xc8ccc0, 40, 160);
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  let TH = null; if (th) { TH = teeth(T); T.add(TH); T.worldToLocal(TH.position); }
  if (xr) xray(T, 0x5ab8ff, 0.13, 0.03);
  const BK = bank(30, 3); BK.position.x = BX; scene.add(BK);
  if (grid) for (let i = -3; i <= 3; i++) for (const r of [0, 1]) { const b = bank(28, 10 + i * 3 + r); if (r) { b.rotation.y = Math.PI / 2; b.position.set(BX - 14 + i * 0, 0, i * 28); } else b.position.set(BX + i * 28, 0, 0); if (i || r) scene.add(b); }
  return { scene, T, tb, TH, BK };
}
// the burst: earth chunks + dust thrown forward from the bank at the tank's nose
function burst(scene, at, seed = 4) {
  const g = new THREE.Group(); scene.add(g); let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const em = new THREE.MeshStandardMaterial({ color: 0x6e5434, roughness: 1 }); const lm = new THREE.MeshStandardMaterial({ color: 0x3a5a1e, roughness: 1 });
  const P = []; for (let i = 0; i < 160; i++) { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.03 + rn() * rn() * 0.12, 0), i % 3 ? em : lm); m.scale.set(1.2, 0.45 + rn() * 0.4, 0.6 + rn() * 0.6); m.castShadow = true; g.add(m); P.push({ m, v: V(2 + rn() * 5, 2 + rn() * 4, (rn() - 0.5) * 5), p0: V(at.x + rn() * 0.5, 0.4 + rn() * 1.4, at.z + (rn() - 0.5) * 2.2) }); }
  const D = []; for (let i = 0; i < 16; i++) { const sp = smokeSprite(0x6a5a44); g.add(sp); D.push({ sp, v: V(1 + rn() * 2, 0.6 + rn(), (rn() - 0.5) * 3), p0: V(at.x, 0.8 + rn(), at.z + (rn() - 0.5) * 2) }); }
  return t => { g.visible = t > 0; if (t <= 0) return; P.forEach(o => { o.m.position.set(o.p0.x + o.v.x * t, Math.max(0.05, o.p0.y + o.v.y * t - 4.9 * t * t), o.p0.z + o.v.z * t); o.m.rotation.set(t * 5 + o.v.x, t * 4, 0); });
    D.forEach(o => { o.sp.position.copy(o.p0).addScaledVector(o.v, t); o.sp.scale.setScalar(1.5 + t * 3); o.sp.material.opacity = Math.max(0, 0.45 - t * 0.3); }); };
}
// drive the tank toward the bank: nose reaches the bank at time tHit; after that it keeps going through
function drive(w, t, tHit, speed = 3.2) { const front = w.tb.max.x; w.T.position.x = BX - 1.0 - front + (t - tHit) * speed; w.T.position.y = Math.max(0, Math.sin(clamp((t - tHit) * 2.2) * Math.PI) * 0.18); w.T.rotation.z = (t > tHit && t < tHit + 0.5) ? 0.05 * Math.sin((t - tHit) * 12) : 0; }

// 0 hook: the toothed Sherman bursts through the hedge bank; low front camera on the far side
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(46); const d = D(0), hit = -0.12; const bu = burst(w.scene, V(BX + 0.6, 0, 0));
  w.BK.children.forEach(o => { if (Math.abs(o.position.z) < 1.6 && o.position.y > 1) o.userData.cut = 1; });
  return { scene: w.scene, camera: c, update(t) {
    drive(w, t, hit, 2.6); bu(t - hit); w.BK.children.forEach(o => { if (o.userData.cut) o.visible = t < hit + 0.05; });
    if (t < 0.8) { const k = easeOut(range(t, 0, 0.8)); place(c, [BX + lerp(8.6, 4.6, k), lerp(0.7, 1.2, k), lerp(-5.4, -3.3, k)], [BX + lerp(0.4, 1.8, k), 1.2, 0]); }
    else { const k = easeOut(range(t, 0.8, d)); const tx = w.T.position.x; place(c, [tx + lerp(6.8, 6.0, k), lerp(2.3, 2.1, k), lerp(-2.4, -2.0, k)], [tx + 1.2, 1.15, 0]); }
    addShake(c, t, t < 1.2 ? 15 : 2.5, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 Normandy 1944: high pull-back over the boxes of hedgerows
function s_bocage({ makeStage, W, H }) {
  const w = field(makeStage, { teeth: false, grid: true }); const c = cam(W > H ? 46 : 54); const d = D(1), cu = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.x = BX - 9 + t * 0.6;
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [BX - lerp(2.2, 3.0, k), lerp(1.5, 1.7, k), lerp(-4.8, -4.2, k)], [w.T.position.x + 0.5, 1.2, 0]); }
    else { const k = easeInOut(range(t, cu, d)); place(c, [lerp(-2, -10, k), lerp(9, 24, k), lerp(-10, -24, k)], [BX - 4, 0, 0]); }
    addShake(c, t, 0.8, 2);
    return DAY();
  } };
}
// 2 climbing over shows the thin belly: Sherman pitched up on the bank, belly glowing red in x-ray, gun flash beyond
function s_belly({ makeStage, W, H }) {
  const w = field(makeStage, { teeth: false }); const c = cam(W > H ? 42 : 50); const d = D(2), cu = d * 0.5;
  const belly = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.2), new THREE.MeshBasicMaterial({ color: 0xff3020, transparent: true, opacity: 0.0, side: THREE.DoubleSide, toneMapped: false })); belly.rotation.x = Math.PI / 2; w.T.add(belly); belly.position.y = 0.42;
  const fl = flare(w.scene, [BX + 40, 1.2, 8], 0xffd080, 3, 0); w.BK.children.forEach(o => { if (Math.abs(o.position.z) < 2.6 && o.position.y > 1) o.visible = false; });
  return { scene: w.scene, camera: c, update(t) {
    const k0 = easeInOut(range(t, 0, d * 0.7)); w.T.position.set(BX - 3.4 + k0 * 1.3, 0.2 + k0 * 1.0, 0); w.T.rotation.z = 0.15 + k0 * 0.38; belly.material.opacity = 0.45 * range(t, 0.4, 0.9) * (0.75 + 0.25 * Math.sin(t * 9));
    fl.scale.setScalar(((t * 1.3) % 1) < 0.1 ? 4 : 0.01);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [BX - 2 + lerp(0, 1, k), lerp(1.2, 1.4, k), lerp(-9, -8, k)], [BX - 1.5, 1.6, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [BX + lerp(5.5, 5.0, k), 0.6, lerp(-2.4, -2.0, k)], [BX - 1.0, 2.2, 0]); }
    addShake(c, t, 1.2, 3);
    return DAY();
  } };
}
// 3 Sergeant Curtis Culin had an idea: face close, he looks up from the bank to the tank
function s_culin({ makeStage, W, H }) {
  const w = field(makeStage, { teeth: false }); const p = gi(w.scene); const c = cam(W > H ? 36 : 42); const d = D(3);
  w.T.position.x = BX - 9; p.root.position.set(BX - 4.4, 0, -2.6); p.root.rotation.y = 2.4;
  for (let i = 0; i < 12; i++) act(p, 0, 'mt_strike', { from: 2.8, speed: 0 });
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 2.8 + t * 0.4, speed: 0, pitch: lerp(-0.1, 0.25, range(t, 0.3, 1.2)), yaw: lerp(0.3, -0.2, range(t, 0.3, 1.4)) }); face(p, t, { brow: lerp(0.3, -0.2, range(t, 0.6, 1.4)), smile: lerp(0, 0.4, range(t, 0.9, 1.6)) }, 1);
    const h = p.headPos(); const f = V(Math.sin(2.4), 0, Math.cos(2.4)); const k = easeOut(range(t, 0, d));
    place(c, [h.x + f.x * lerp(0.95, 0.75, k) + 0.15, h.y - 0.05, h.z + f.z * lerp(0.95, 0.75, k)], [h.x, h.y - 0.04, h.z]);
    addShake(c, t, 0.8, 4);
    return DAY();
  } };
}
// 4 cut the steel from German beach obstacles: a Czech hedgehog on the sand, cutting sparks flying from a beam
function s_hedgehog({ makeStage, W, H }) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-4, 9, -6], sun: 1.9 }); setSky(scene, 0x7c94b0, 0xaabccc, 0xd8d4c0, 0xb8a884);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#8a7a58', '#6a5a40', { rep: 30, seed: 8 }); scene.fog = new THREE.Fog(0xc8c8bc, 30, 120);
  const hh = []; for (let i = 0; i < 6; i++) { const h = hedgehog(); h.position.set(-3 + i * 2.6 + (i % 2) * 0.7, 0.55, 3 + (i % 3) * 2.4); h.rotation.y = i; scene.add(h); hh.push(h); }
  const sp = sparkBurst(scene, [0.2, 0.75, 0.3], [0.5, 0.8, -0.6], { n: 120, len: 1.0, seed: 3 }); const fl = flare(scene, [0.2, 0.75, 0.3], 0xfff0c0, 0.35, 3);
  hh[0].position.set(0, 0.55, 0.4); const c = cam(W > H ? 40 : 48); const d = D(4);
  return { scene, camera: c, update(t) {
    sp.set((t % 0.6)); fl.scale.setScalar(0.2 + 0.08 * Math.sin(t * 37));
    const k = easeOut(range(t, 0, d)); place(c, [lerp(2.6, 1.9, k), lerp(1.4, 1.2, k), lerp(-2.4, -1.9, k)], [0, 0.6, 0.5]);
    addShake(c, t, 1, 5);
    return DAY({ exposure: 0.82, bloom: 0.25 });
  } };
}
// 5 weld it to the front like teeth: the sergeant kneels at the Sherman's nose welding, sparks, prongs appear
function s_weld({ makeStage, W, H }) {
  const w = field(makeStage); const p = gi(w.scene); const c = cam(W > H ? 40 : 46); const d = D(5), cu = d * 0.5;
  w.T.position.x = BX - 9; w.T.updateMatrixWorld(true); const nose = new THREE.Box3().setFromObject(w.T).max.x;
  p.root.position.set(nose + 0.75, 0, -0.5); p.root.rotation.y = -Math.PI / 2; p.root.visible = false;
  const tb = new THREE.Box3().setFromObject(w.TH), WP = [tb.min.x + (tb.max.x - tb.min.x) * 0.35, (tb.min.y + tb.max.y) / 2, tb.min.z + (tb.max.z - tb.min.z) * 0.3];
  const sp = sparkBurst(w.scene, WP, [0.6, 0.6, -0.3], { n: 140, len: 0.7, seed: 7 }); const fl = flare(w.scene, WP, 0xbfe0ff, 0.7, 10);
  const prongs = w.TH.children.filter(o => o.geometry.type !== 'BoxGeometry' || o.geometry.parameters.depth < 0.5);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'cu_weld', { from: 0.5 + t * 0.6, speed: 0, pitch: -0.2 }); face(p, t, { brow: 0.5, worry: 0.2, jaw: 0.1 }, 2);
    sp.set(t % 0.55); fl.scale.setScalar(0.18 + 0.14 * Math.abs(Math.sin(t * 31)));
    prongs.forEach((o, i) => { o.visible = t > 0.05 + (i % 10) * 0.1; });
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [WP[0] + lerp(1.3, 1.05, k), WP[1] + lerp(0.75, 0.65, k), WP[2] - lerp(1.3, 1.1, k)], [WP[0], WP[1] + 0.05, WP[2]]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [nose + lerp(2.4, 2.0, k), 1.5, lerp(1.9, 1.6, k)], [nose - 0.2, 0.6, -0.1]); }
    addShake(c, t, 0.8, 6);
    return DAY();
  } };
}
// 6 the teeth dig in and the tank bursts through: side view, nose into the bank, earth explodes forward
function s_burst({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 42 : 50); const d = D(6), hit = d * 0.45; const bu = burst(w.scene, V(BX + 0.6, 0, 0), 9);
  w.BK.children.forEach(o => { if (Math.abs(o.position.z) < 1.6 && o.position.y > 1) o.userData.cut = 1; });
  return { scene: w.scene, camera: c, update(t) {
    drive(w, t, hit, 2.6); bu(t - hit); w.BK.children.forEach(o => { if (o.userData.cut) o.visible = t < hit + 0.05; });
    if (t < hit + 0.2) { const k = easeOut(range(t, 0, hit)); place(c, [BX - lerp(6.5, 5.5, k), 1.0, lerp(-5.0, -4.4, k)], [BX - 1.0, 1.0, 0]); }
    else { const k = easeOut(range(t, hit + 0.2, d)); place(c, [BX + lerp(5.5, 5.0, k), lerp(1.6, 1.4, k), lerp(-3.4, -3.0, k)], [BX + 1, 1.0, 0]); }
    addShake(c, t, t > hit && t < hit + 0.6 ? 9 : 1.5, 7);
    return DAY();
  } };
}
// 7 three in five Shermans had teeth: a column of five, three toothed ones glow
function s_column({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 42 : 50); const d = D(7), cu = d * 0.45; w.T.visible = false;
  const tanks = []; for (let i = 0; i < 5; i++) { const T = model('sherman2'); T.position.set(BX - 10 - i * 7, 0, 0); if (i < 3) { const th = teeth(T); T.updateMatrixWorld(true); T.add(th); T.worldToLocal(th.position); th.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.emissive = new THREE.Color(0xffb040); o.material.emissiveIntensity = 0; } }); T.userData.th = th; } w.scene.add(T); tanks.push(T); }
  return { scene: w.scene, camera: c, update(t) {
    tanks.forEach((T, i) => { T.position.x = BX - 10 - i * 7 + t * 1.2; if (T.userData.th) T.userData.th.traverse(o => { if (o.isMesh) o.material.emissiveIntensity = range(t, 0.4 + i * 0.3, 0.8 + i * 0.3) * (0.8 + 0.4 * Math.sin(t * 8)); }); });
    if (t < cu) { const x = tanks[0].position.x; const k = easeOut(range(t, 0, cu)); place(c, [x + lerp(6.4, 5.6, k), lerp(1.3, 1.1, k), lerp(-2.6, -2.2, k)], [x + 2.6, 0.7, 0]); }
    else { const k = easeInOut(range(t, cu, d)); place(c, [BX - 4 + lerp(0, -4, k), lerp(5.5, 7, k), lerp(-9, -12, k)], [BX - 22 + k * 3, 0.6, 0]); }
    addShake(c, t, 0.8, 8);
    return DAY();
  } };
}
// 8 loop: back to the hook's burst framing, just before impact
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(46); const d = D(8);
  return { scene: w.scene, camera: c, update(t) {
    drive(w, t - d + 0.12, 0.12, 2.6); const k = easeInOut(range(t, 0, d)); place(c, [BX - lerp(7.5, 6.5, k), 1.5, lerp(-5.5, -4.8, k)], [BX - 1.5, 1.0, 0]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_bocage, s_belly, s_culin, s_hedgehog, s_weld, s_burst, s_column, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
