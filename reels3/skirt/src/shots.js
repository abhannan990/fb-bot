// "Why This Panzer Wore a Steel Skirt" - Military Short (19 Dec 2026): tank trick + one man in danger.
// From 1943 Panzer IVs carried Schürzen: 5 mm plates hung outside the tracks/hull against Soviet 14.5 mm anti-tank rifles.
// The bullet hits the thin plate first, tumbles, slows, and bounces off the real side armour.
// Panzer IV model (Sketchfab CC-BY, credits in tiger/assets/credits.json), REAL MakeHuman rifleman with Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, sparkBurst, tracer, flare, glowTex, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen'], { sk_prone: K('ht_crawl'), mt_strike: K('mt_strike'), kn_proud: K('kn_proud') });
await preload(['pz4']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.4, B(2) - 0.05, 'ANTI-TANK RIFLE: 2 M', 42],
  [B(2) + 0.4, B(3) - 0.05, 'THIN SIDE ARMOUR', 46],
  [B(4) + 0.3, B(5) - 0.05, '5 MM + A GAP', 52],
  [B(5) + 0.4, B(6) - 0.05, 'TUMBLING', 54],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WHY THE<br>SKIRT?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.3, bloom: 0.45, ...o });

// ---------- geometry of the Panzer IV (faces +x): hull side z -1.02 (low) / -1.34 (upper), tracks out to -1.57 ----------
const HIT = V(0.4, 1.38, -1.02);           // where a bullet strikes the real side armour
const SKZ = -1.68;                          // skirt plane
const SKIRT_HIT = V(0.4, 1.38, SKZ);
function skirts(T, scene) {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ map: noiseTex('#5a5c56', '#6e4a30', { rep: 1, blobs: 900, streak: 1, seed: 12 }), roughness: 0.8, metalness: 0.4 });
  const plates = [];
  for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.9, 0.012), m); p.position.set(-2.4 + i * 1.04, 1.12, SKZ); p.castShadow = p.receiveShadow = true; g.add(p); plates.push(p);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.34), new THREE.MeshStandardMaterial({ color: 0x3a3a30, roughness: 0.8 })); rail.position.set(p.position.x, 1.55, SKZ + 0.17); g.add(rail); }
  scene.add(g); return { g, plates };
}
// ---------- the anti-tank rifle (PTRD-like): long barrel, box muzzle brake, bipod, stock ----------
function atRifle() {
  const g = new THREE.Group(); const steel = new THREE.MeshStandardMaterial({ color: 0x2a2c2a, roughness: 0.45, metalness: 0.8 }); const wood = new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.7 });
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 1.35, 12), steel); bar.rotation.x = Math.PI / 2; bar.position.z = 0.95; g.add(bar);
  const brake = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.06, 0.12), steel); brake.position.z = 1.66; g.add(brake);
  const rec = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.45, 12), steel); rec.rotation.x = Math.PI / 2; rec.position.z = 0.1; g.add(rec);
  const stock = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.35), wood); stock.position.set(0, -0.03, -0.25); g.add(stock);
  for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.32, 6), steel); leg.position.set(s * 0.09, -0.13, 0.62); leg.rotation.z = s * 0.45; g.add(leg); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
function rifleman(scene) {
  const p = makeReal({ who: 'real_teen', height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#9a8a5c'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true);
  const r = atRifle(); scene.add(r); scene.add(p.root); return { p, r };
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
// the rifle rests on its bipod in front of the man: stock at his right shoulder, aimed along his facing
function holdRifle(S) { const p = S.p; p.root.updateMatrixWorld(true); const sh = (p.B.RightArm || p.B.RightShoulder || p.j.chest).getWorldPosition(V());
  const f = V(0, 0, 1).applyQuaternion(p.root.quaternion); S.r.position.copy(sh).add(f.clone().multiplyScalar(0.12)); S.r.position.y = Math.max(0.16, sh.y - 0.02); S.r.lookAt(S.r.position.clone().add(f)); }

// ---------- the steppe: summer 1943, dry grass, sunflower-yellow light ----------
function field(makeStage, { sk = true, xr = false } = {}) {
  const scene = makeStage({ shadowSize: 14, sunDir: [-4, 9, -6], sun: 1.9 });
  setSky(scene, 0x6f8fb4, 0xa8bccc, 0xe0d8bc, 0x6a6040);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xeae4cc); h.groundColor.set(0x5a5036); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#7a7048', '#4e4630', { rep: 30, seed: 7 });
  scene.fog = new THREE.Fog(0xd8d2bc, 35, 130);
  const T = model('pz4'); scene.add(T); T.updateMatrixWorld(true);
  if (xr) xray(T, 0x5ab8ff, 0.14, 0.03);
  const SK = sk ? skirts(T, scene) : null;
  // tufts of dry grass
  const gm = new THREE.MeshStandardMaterial({ color: 0x8a7a40, roughness: 1 }); let s = 9; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 140; i++) { const b = new THREE.Mesh(new THREE.ConeGeometry(0.12 + rn() * 0.1, 0.35 + rn() * 0.3, 5), gm); const a = rn() * 6.28, r = 4 + rn() * 26; b.position.set(Math.cos(a) * r, 0.15, Math.sin(a) * r - 6); scene.add(b); }
  return { scene, T, SK };
}
const RIF = V(0.8, 0, -9.0);   // rifleman position (prone, facing the tank: +z)
function bulletMesh(scene) { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0xc89040, metalness: 0.9, roughness: 0.25, emissive: 0xff7a20, emissiveIntensity: 0.35 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.1, 14), m); g.add(body); const tip = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.07, 14), m); tip.position.y = 0.085; g.add(tip);
  const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffa040, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.6 })); gl.scale.setScalar(0.14); g.add(gl); scene.add(g); return g; }

// 0 hook: a tracer slams into the skirt, sparks; fast dolly along the plated side
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(44); const d = D(0);
  const tr = tracer(w.scene, V(0.8, 0.5, -9), SKIRT_HIT, 0xffc060, 6); const sp = sparkBurst(w.scene, SKIRT_HIT.toArray(), [0, 0.6, -1], { n: 180, len: 2.6, seed: 4 });
  const fl = flare(w.scene, SKIRT_HIT.toArray(), 0xffb060, 1.6, 12);
  return { scene: w.scene, camera: c, update(t) {
    const a = (t % 1.3); tr.set(a / 0.18); sp.set(a - 0.18); fl.scale.setScalar(a > 0.18 && a < 0.45 ? 3.4 : 0.01);
    const k = easeOut(range(t, 0, 1.1)); place(c, [lerp(5.2, 2.9, k), lerp(2.0, 1.6, k), lerp(-6.0, -4.3, k)], [lerp(1.4, 0.4, k), 1.25, SKZ]);
    addShake(c, t, t < 1.0 ? 7 : 2, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 the anti-tank rifle, two metres long: prone soldier fires, muzzle flash, recoil
function s_rifle({ makeStage, W, H }) {
  const w = field(makeStage); const S = rifleman(w.scene); const c = cam(W > H ? 40 : 48); const d = D(1), cu = d * 0.32;
  const RP = V(RIF.x + 0.95, 0.17, RIF.z - 0.3); S.r.position.copy(RP); S.r.lookAt(RP.clone().add(V(0, 0, 1)));
  return { scene: w.scene, camera: c, update(t) {
    S.p.root.position.copy(RIF); S.p.root.rotation.y = 0.55; act(S.p, t, 'kn_proud', { from: 0.3 + t * 0.6, speed: 0 }); face(S.p, t, { brow: 0.5, worry: 0.4, jaw: 0.1 }, 1);
    const h = S.p.headPos();
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); const z = lerp(RP.z + 2.0, RP.z + 0.2, k); place(c, [RP.x + 1.0, 0.85, z], [RP.x, 0.18, z - 0.4]); }
    else if (t < d * 0.68) { const k = easeOut(range(t, cu, d * 0.68)); place(c, [RIF.x + lerp(3.4, 3.0, k), lerp(1.7, 1.75, k), RIF.z + lerp(3.4, 3.0, k)], [RIF.x + 0.55, 1.0, RIF.z + 0.55]); }
    else { const k = easeOut(range(t, d * 0.68, d)); place(c, [RIF.x + lerp(-2.5, -2.2, k), lerp(1.2, 1.25, k), RIF.z + lerp(3.6, 3.2, k)], [RIF.x + 0.5, 0.75, RIF.z + 0.2]); }
    addShake(c, t, 1, 2);
    return DAY();
  } };
}
// 2 the bullet punches the thin side (no skirts, x-ray): tracer straight into the hull, sparks inside
function s_pierce({ makeStage, W, H }) {
  const w = field(makeStage, { sk: false }); const c = cam(W > H ? 40 : 48); const d = D(2);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.035, 14), new THREE.MeshBasicMaterial({ color: 0x080808 })); hole.position.copy(HIT).add(V(0, 0, -0.01)); hole.rotation.y = Math.PI; w.scene.add(hole);
  const glowR = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff5020, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); glowR.position.copy(hole.position); w.scene.add(glowR);
  const tr = tracer(w.scene, V(0.8, 0.5, -9), HIT, 0xffc060, 6); const sp = sparkBurst(w.scene, HIT.toArray(), [0, 0.4, 1], { n: 120, len: 1.6, seed: 6 });
  return { scene: w.scene, camera: c, update(t) {
    const a = (t - 0.4) % 1.5; tr.set(a / 0.18); sp.set(a - 0.18); hole.visible = t > 0.58; glowR.visible = hole.visible; glowR.scale.setScalar(0.25 + 0.15 * Math.max(0, 1 - (t - 0.58)));
    const k = easeOut(range(t, 0, d)); place(c, [HIT.x + lerp(2.6, 1.9, k), lerp(1.9, 1.7, k), HIT.z - lerp(2.6, 2.0, k)], [HIT.x - 0.2, 1.35, HIT.z]);
    addShake(c, t, a > 0.18 && a < 0.4 ? 5 : 1, 3);
    return DAY({ exposure: 1.2 });
  } };
}
// 3 1943: the plates are hung along the sides one by one (clank), orbit
function s_hang({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 42 : 50); const d = D(3), cu = d * 0.5;
  const Y = w.SK.plates.map(p => p.position.y);
  return { scene: w.scene, camera: c, update(t) {
    w.SK.plates.forEach((p, i) => { const t0 = 0.15 + i * 0.4, k = easeIn(range(t, t0, t0 + 0.22)); p.position.y = Y[i] + (1 - k) * 0.8; p.visible = t > t0 - 0.05; });
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); const a = lerp(-1.9, -1.5, k); place(c, [Math.cos(a) * 9 + 0.4, lerp(2.0, 2.3, k), Math.sin(a) * 9], [0.2, 1.2, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(4.6, 4.0, k), 1.4, lerp(-4.0, -3.6, k)], [0.0, 1.1, SKZ]); }
    addShake(c, t, 1.2, 4);
    return DAY();
  } };
}
// 4 just 5 mm with a gap: looking down the gap between skirt and hull
function s_gap({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 38 : 44); const d = D(4);
  return { scene: w.scene, camera: c, update(t) {
    if (t < d * 0.5) { const k = easeInOut(range(t, 0, d * 0.5)); place(c, [lerp(3.4, 3.0, k), lerp(2.15, 2.05, k), lerp(-1.5, -1.45, k)], [lerp(-0.6, -1.0, k), 0.9, -1.4]); }
    else { const k = easeOut(range(t, d * 0.5, d)); place(c, [lerp(0.9, 0.7, k), lerp(2.5, 2.4, k), lerp(-2.0, -1.9, k)], [0.1, 0.95, -1.36]); }
    addShake(c, t, 0.7, 5);
    return DAY({ exposure: 1.35 });
  } };
}
// 5+6 cutaway: the skirt and the side armour seen edge-on, out on the steppe; the bullet hits the skirt, tumbles, slows,
// reaches the armour sideways and bounces off. Labels name both plates.
const CZ = 7, SKC = CZ - 0.32, ARC = CZ + 0.34;
function cutaway(makeStage) {
  const w = field(makeStage, { sk: false }); w.T.visible = false;
  const sm = new THREE.MeshStandardMaterial({ map: noiseTex('#5a5c56', '#6e4a30', { rep: 1, blobs: 600, streak: 1, seed: 12 }), roughness: 0.8, metalness: 0.4 });
  const am = new THREE.MeshStandardMaterial({ map: noiseTex('#6a6e66', '#4a4c46', { rep: 1, blobs: 300, seed: 3 }), roughness: 0.6, metalness: 0.5 });
  const sk = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.9, 0.02), sm); sk.position.set(0, 1.05, SKC); w.scene.add(sk);
  const ar = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.3, 0.09), am); ar.position.set(0, 1.0, ARC); w.scene.add(ar);
  const b = bulletMesh(w.scene); b.scale.setScalar(2.2);
  return { ...w, sk, ar, b };
}
function tag(c, W, H, p, txt, col = '#fff') { const v = p.clone().project(c); const x = clamp((v.x * 0.5 + 0.5) * W, W * 0.34, W * 0.66), y = clamp((-v.y * 0.5 + 0.5) * H, H * 0.31, H * 0.6);
  return `<div style="position:absolute;left:${x}px;top:${y}px;transform:translate(-50%,-50%);font:900 ${Math.round(W * 0.07)}px/1 Lab;color:${col};-webkit-text-stroke:5px #000;paint-order:stroke fill;white-space:nowrap">${txt}</div>`; }
const CAMC = (c, t, d) => { const k = easeInOut(range(t, 0, d)); place(c, [lerp(2.5, 2.2, k), lerp(1.75, 1.6, k), CZ + lerp(-0.5, -0.3, k)], [0, 0.95, CZ]); };
function s_tumble({ makeStage, W, H }) {
  const w = cutaway(makeStage); const c = cam(W > H ? 36 : 42); const d = D(5); const b = w.b;
  const sp = sparkBurst(w.scene, [0.2, 1.05, SKC], [0, 0.4, -1], { n: 90, len: 1.0, seed: 8 });
  return { scene: w.scene, camera: c, update(t) {
    const hitT = 0.45; sp.set(t - hitT);
    if (t < hitT) { b.position.set(0.2, 1.05, lerp(CZ - 2.2, SKC, t / hitT)); b.rotation.set(Math.PI / 2, 0, 0); }
    else { const u = t - hitT, k = 1 - Math.exp(-u * 0.9); b.position.set(0.2, 1.05 + k * 0.08, lerp(SKC + 0.03, ARC - 0.12, k)); b.rotation.set(Math.PI / 2 + u * 2.4, u * 0.8, 0); }
    if (t < 1.8) CAMC(c, t, d); else { const k = easeOut(range(t, 1.8, d)); place(c, [lerp(2.2, 1.9, k), lerp(1.3, 1.2, k), CZ + lerp(-0.3, -0.15, k)], [0, 1.05, CZ]); } addShake(c, t, t > hitT && t < hitT + 0.3 ? 4 : 0.6, 6); c.updateMatrixWorld(); c.updateProjectionMatrix();
    return DAY({ exposure: 1.2, gfx: tag(c, W, H, V(0, 0.75, SKC), '5 MM SKIRT', '#ffd84a') + tag(c, W, H, V(0, 1.45, ARC), 'REAL ARMOUR') });
  } };
}
function s_bounce({ makeStage, W, H }) {
  const w = cutaway(makeStage); const c = cam(W > H ? 36 : 42); const d = D(6); const b = w.b;
  const sp = sparkBurst(w.scene, [0.2, 1.13, ARC - 0.05], [0, 0.6, -1], { n: 120, len: 1.2, seed: 9 });
  return { scene: w.scene, camera: c, update(t) {
    const hitT = 0.5; sp.set(t - hitT);
    if (t < hitT) { b.position.set(0.2, 1.13, lerp(ARC - 0.2, ARC - 0.07, t / hitT)); b.rotation.set(Math.PI / 2 + 1.3 + t * 2, 0.4, 0); }
    else { const u = t - hitT; b.position.set(0.2 + u * 0.1, 1.13 + u * 0.5 - u * u * 0.5, ARC - 0.07 - u * 0.35); b.rotation.set(t * 9, t * 4, 0); }
    { const k = easeOut(range(t, 0, d)); place(c, [lerp(2.0, 1.7, k), lerp(1.55, 1.45, k), ARC + lerp(-0.9, -0.75, k)], [0, 1.1, ARC - 0.25]); } addShake(c, t, t > hitT && t < hitT + 0.3 ? 6 : 0.6, 7); c.updateMatrixWorld(); c.updateProjectionMatrix();
    return DAY({ exposure: 1.2, gfx: tag(c, W, H, V(0, 0.75, SKC), '5 MM SKIRT', '#ffd84a') + tag(c, W, H, V(0, 1.45, ARC), 'REAL ARMOUR') });
  } };
}
// 7 a sheet thinner than a pencil saved the tank: the rifleman looks up from his sights, the plated Panzer beyond
function s_saved({ makeStage, W, H }) {
  const w = field(makeStage); const S = rifleman(w.scene); const c = cam(W > H ? 40 : 48); const d = D(7), cu = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    S.p.root.position.copy(RIF); S.p.root.rotation.y = 0; act(S.p, t, 'mt_strike', { from: 0.3 + t * 0.12, speed: 0 }); face(S.p, t, { brow: 0.8, worry: 0.8, jaw: 0.2 }, 3); S.r.visible = false;
    const h = S.p.headPos();
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [h.x + 0.35, h.y + 0.08, h.z + lerp(0.85, 0.7, k)], [h.x, h.y, h.z]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [h.x - 0.6, lerp(0.9, 1.0, k), h.z - lerp(1.6, 1.3, k)], [0.4, 1.1, 0]); }
    addShake(c, t, 1, 8);
    return DAY();
  } };
}
// 8 loop: back to the hook's sparks on the skirt
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(44); const d = D(8);
  const tr = tracer(w.scene, V(0.8, 0.5, -9), SKIRT_HIT, 0xffc060, 6); const sp = sparkBurst(w.scene, SKIRT_HIT.toArray(), [0, 0.6, -1], { n: 110, len: 1.8, seed: 4 });
  return { scene: w.scene, camera: c, update(t) {
    const a = (t + 0.6) % 1.3; tr.set(a / 0.18); sp.set(a - 0.18);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(4.4, 3.6, k), lerp(2.0, 1.9, k), lerp(-4.8, -4.4, k)], [lerp(1.9, 1.6, k), 1.2, SKZ]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_rifle, s_pierce, s_hang, s_gap, s_tumble, s_bounce, s_saved, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
