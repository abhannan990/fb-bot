// "Why This Sherman Whipped the Ground With Chains" - Military Short (19 Dec 2026): named real person + tank trick.
// Maj Gen Percy Hobart's 79th Armoured Division ("Hobart's Funnies"): the Sherman Crab mine flail, a rotor drum on arms in front
// of the tank swinging 43 chains that beat the ground and set off buried mines ahead of the tank (about 1.25 mph while flailing).
// Sherman model 'M4 Sherman' by barking_dogo (Sketchfab CC-BY), REAL MakeHuman people with library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, sparkBurst, flare, glowTex, smokeSprite, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad', 'real_grandpa'], { mt_strike: K('mt_strike'), walk_in: K('walk_in'), kn_proud: K('kn_proud') });
await preload(['sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'BURIED MINES', 56],
  [B(2) + 0.2, B(3) - 0.05, 'MAJ GEN PERCY HOBART', 42],
  [B(3) + 0.3, B(4) - 0.05, '43 CHAINS', 58],
  [B(6) + 0.3, B(7) - 0.05, 'SLOWER THAN WALKING', 44],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WHIPPING<br>CHAINS?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.2, bloom: 0.35, ...o });

// ---------- props ----------
const steelM = () => new THREE.MeshStandardMaterial({ color: 0x5a5650, roughness: 0.55, metalness: 0.75, map: noiseTex('#6a6660', '#5a3a26', { rep: 1, blobs: 600, seed: 5 }) });
function hedgehog() {   // Czech hedgehog: three crossed steel angle beams
  const g = new THREE.Group(); const m = steelM();
  for (let i = 0; i < 3; i++) { const beam = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.12), m); const q = new THREE.Euler([0, 0, 0.95][i], [0, 1.05, -1.05][i] , [0.62, 0.62, 0.62][i]); beam.rotation.copy(q); g.add(beam); }
  g.position.y = 0.55; g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
// the flail: two arms forward from the hull sides, a drum across the front, 43 chains swinging out as it spins (tank faces +x)
const NCH = 43, DR = 0.17, CL = 0.86;
function flail(T) {
  const b = new THREE.Box3().setFromObject(T); const g = new THREE.Group(); const m = steelM(); const w = b.max.z - b.min.z;
  const cx = b.max.x + 1.05, cy = 0.98, cz = (b.min.z + b.max.z) / 2; g.userData.c = V(cx, cy, cz);
  for (const s of [-1, 1]) { const arm = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.12, 0.1), m); arm.position.set(b.max.x + 0.25, 1.25, cz + s * (w / 2 + 0.02)); arm.rotation.z = -0.27; g.add(arm); }
  const rotor = new THREE.Group(); rotor.position.set(cx, cy, cz); g.add(rotor); g.userData.rotor = rotor;
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(DR, DR, w + 0.1, 16), m); drum.rotation.x = Math.PI / 2; rotor.add(drum);
  const cm = new THREE.MeshStandardMaterial({ color: 0x3c3a36, roughness: 0.5, metalness: 0.85 }); const lg = new THREE.TorusGeometry(0.035, 0.011, 5, 8);
  const ch = []; for (let i = 0; i < NCH; i++) { const c = new THREE.Group(); const z = -w / 2 + 0.05 + (i / (NCH - 1)) * (w - 0.1); c.position.z = z; c.userData.a0 = (i * 2.399) % (Math.PI * 2);
    for (let k = 0; k < 11; k++) { const l = new THREE.Mesh(lg, cm); l.position.y = -(DR + 0.04 + k * (CL / 11)); l.rotation.y = k % 2 ? Math.PI / 2 : 0; c.add(l); }
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), cm); ball.position.y = -(DR + CL); c.add(ball); rotor.add(c); ch.push(c); }
  g.userData.ch = ch; g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
// spin: chains point out from the drum; where a chain would dig into the sand it is bent back (flattened) - a dust puff marks the hit
function spin(F, t, rate = 9) { const ch = F.userData.ch; const a = -t * rate;
  ch.forEach(c => { let ang = c.userData.a0 + a; ang = ((ang % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2); c.rotation.z = ang;
    const down = Math.cos(ang); c.scale.y = down > 0.94 ? 0.94 / down : 1; }); }
// buried mine: flat steel disc with a pressure plate
function mine(m) { const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.19, 0.09, 18), m); g.add(d); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.05, 12), m); p.position.y = 0.06; g.add(p); return g; }
// sand blast: a mine goes off - flash, sand chunks, a tall smoke column
function blast(scene, at, seed = 4) {
  const g = new THREE.Group(); scene.add(g); let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const em = new THREE.MeshStandardMaterial({ color: 0xb09a6a, roughness: 1 }), dm = new THREE.MeshStandardMaterial({ color: 0x5a4a34, roughness: 1 });
  const P = []; for (let i = 0; i < 120; i++) { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.03 + rn() * rn() * 0.1, 0), i % 3 ? em : dm); m.scale.set(1.2, 0.5 + rn() * 0.4, 0.7 + rn() * 0.5); g.add(m);
    const a = rn() * 6.28, sp = 1 + rn() * 3; P.push({ m, v: V(Math.cos(a) * sp, 3 + rn() * 5, Math.sin(a) * sp) }); }
  const D = []; for (let i = 0; i < 14; i++) { const sp = smokeSprite(i % 2 ? 0x6a5e4c : 0x8a7c62); g.add(sp); D.push({ sp, v: V((rn() - 0.5) * 1.2, 1 + rn() * 2.4, (rn() - 0.5) * 1.2) }); }
  const fl = flare(scene, [at.x, at.y + 0.4, at.z], 0xffc070, 3, 14);
  return t => { g.visible = t > 0; fl.visible = t > 0 && t < 0.25; if (fl.visible) fl.scale.setScalar(3 * (1 - t / 0.25) + 0.2); if (t <= 0) return;
    P.forEach(o => { o.m.position.set(at.x + o.v.x * t, Math.max(0.03, at.y + o.v.y * t - 4.9 * t * t), at.z + o.v.z * t); o.m.rotation.set(t * 6, t * 4, 0); });
    D.forEach(o => { o.sp.position.set(at.x + o.v.x * t, at.y + 0.3 + o.v.y * t, at.z + o.v.z * t); o.sp.scale.setScalar(1.2 + t * 3); o.sp.material.opacity = Math.max(0, 0.7 - t * 0.28); }); };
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

function officer(scene, who = 'real_dad') {   // Hobart: older man, khaki battledress, black beret (Royal Tank Regiment)
  const p = makeReal({ who, height: 1.8, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|coat/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#9a8a5c'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  scene.add(p.root); return p;
}

// ---------- the beach: sand, hedgehogs, the Crab faces +x and flails up the beach ----------
function beach(makeStage, { xr = false, mines = 0 } = {}) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-4, 9, -6], sun: 1.8 });
  setSky(scene, 0x7890ac, 0xa8b8c8, 0xd0ccbc, 0x8a7a5a);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe8e4d4); h.groundColor.set(0x7a6a4c); h.intensity = 1.15; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#a8966c', '#8a7a56', { rep: 40, seed: 8 }); scene.fog = new THREE.Fog(0xc8c4b4, 35, 140);
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  const F = flail(T); T.add(F); T.worldToLocal(F.position);
  if (xr) xray(T, 0x5ab8ff, 0.13, 0.03);
  for (let i = 0; i < (mines ? 0 : 7); i++) { const h = hedgehog(); h.position.set(-6 + i * 4.3 + (i % 2) * 1.1, 0.55, (i % 2 ? 1 : -1) * (5 + (i % 3) * 2.2)); h.rotation.y = i; scene.add(h); }
  const MS = []; const mm = new THREE.MeshStandardMaterial({ color: 0x4a4e3a, roughness: 0.6, metalness: 0.6 });
  for (let i = 0; i < mines; i++) { const g = mine(mm); g.position.set(-2 + (i % 6) * 1.9, -0.03, -1.6 + Math.floor(i / 6) * 1.1 + (i % 2) * 0.3); scene.add(g); MS.push(g); }
  return { scene, T, tb, F, MS };
}
const puffs = (scene, n = 10) => { const P = []; for (let i = 0; i < n; i++) { const sp = smokeSprite(0xb8a67c); scene.add(sp); P.push(sp); } return P; };
// sand kicked up along the chain line, in front of the drum
function kick(P, w, t, op = 0.65) { const c = w.F.userData.c, x0 = w.T.position.x + c.x; P.forEach((sp, i) => { const k = ((t * 2.2 + i / P.length) % 1); sp.position.set(x0 + 0.35 + k * 1.2, 0.15 + k * 1.1, -1.25 + (i / P.length) * 2.5); sp.scale.setScalar(0.6 + k * 1.8); sp.material.opacity = op * (1 - k); }); }

// 0 hook: the Crab flails up the beach, a mine erupts in front of the drum; low front-side camera
function s_hook({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(46); const d = D(0); const P = puffs(w.scene, 12);
  const bl = blast(w.scene, V(1.6, 0, -0.3), 4);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.x = -2.2 + t * 0.55; spin(w.F, t); kick(P, w, t); bl(t + 0.15);
    if (t < 1.4) { const k = easeOut(range(t, 0, 1.0)); place(c, [lerp(10.5, 7.6, k), lerp(1.7, 1.9, k), lerp(-6.5, -5.0, k)], [lerp(1.2, 0.6, k), 0.55, 0]); }
    else { const k = easeOut(range(t, 1.4, d)); const x = w.T.position.x + w.F.userData.c.x; place(c, [x + lerp(3.4, 3.0, k), lerp(0.9, 1.0, k), lerp(-3.4, -3.0, k)], [x - 0.6, 0.8, 0]); }
    addShake(c, t, t < 1.0 ? 13 : 3, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 the beach was packed with buried mines: x-ray sand, rows of mines glowing red under the surface
function s_mines({ makeStage, W, H }) {
  const w = beach(makeStage, { mines: 18 }); w.T.visible = false; const c = cam(W > H ? 44 : 52); const d = D(1);
  const sandX = null && new THREE.Mesh(new THREE.PlaneGeometry(16, 8), new THREE.MeshStandardMaterial({ color: 0xc8b48a, transparent: true, opacity: 0.5, roughness: 1, depthWrite: false })); 
  const glow = w.MS.map(g => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff3020, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); s.position.copy(g.position).add(V(0, 0.1, 0)); s.scale.setScalar(0.01); s.position.y = 0.15; w.scene.add(s); return s; });
  return { scene: w.scene, camera: c, update(t) {
    w.MS.forEach((g, i) => { const k = backOut(range(t, 0.1 + i * 0.06, 0.35 + i * 0.06)); glow[i].scale.setScalar(0.01 + k * (1.1 + 0.2 * Math.sin(t * 7 + i))); });
    if (t < d * 0.5) { const k = easeInOut(range(t, 0, d * 0.5)); place(c, [lerp(-1.5, -0.8, k), lerp(2.8, 2.6, k), lerp(-4.6, -4.2, k)], [lerp(2.0, 2.6, k), 0, -0.4]); }
    else { const k = easeOut(range(t, d * 0.5, d)); const m = w.MS[8].position; place(c, [m.x + lerp(0.9, 0.7, k), lerp(0.55, 0.45, k), m.z - lerp(1.1, 0.9, k)], [m.x, 0.02, m.z]); }
    addShake(c, t, 0.8, 2);
    return DAY();
  } };
}
// 2 Maj Gen Percy Hobart built strange tanks to beat them: his face close, then over his shoulder to the Crab
function s_hobart({ makeStage, W, H }) {
  const w = beach(makeStage); const p = officer(w.scene, 'real_grandpa'); const c = cam(W > H ? 38 : 44); const d = D(2), cu = d * 0.55;
  const beret = null && new THREE.Mesh(new THREE.SphereGeometry(0.135, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x141414, roughness: 0.95 })); 
  p.root.position.set(-1.5, 0, -3.2); p.root.rotation.y = 0.6; const P = puffs(w.scene, 10);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.x = -1 + t * 0.5; spin(w.F, t); kick(P, w, t);
    act(p, t, 'mt_strike', { from: 0.3 + t * 0.2, speed: 0 }); face(p, t, { brow: 0.4, worry: 0.1, jaw: 0.05 }, 2);
    
    const h = p.headPos();
    if (t < cu) { const k = easeOut(range(t, 0, cu)); const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x); const dd = lerp(0.95, 0.75, k);
      place(c, [h.x + f.x * dd + r.x * 0.3, h.y + 0.02, h.z + f.z * dd + r.z * 0.3], [h.x, h.y - 0.03, h.z]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [h.x + lerp(0.9, 0.7, k), h.y + 0.15, h.z - lerp(1.6, 1.4, k)], [w.T.position.x + 1.5, 1.0, 0]); }
    addShake(c, t, 1, 3);
    return DAY();
  } };
}
// 3 the spinning drum swings 43 heavy chains: close on the drum, chains blur round
function s_drum({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(W > H ? 40 : 46); const d = D(3), cu = d * 0.5; const P = puffs(w.scene, 10);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.x = -1 + t * 0.4; spin(w.F, t, 7); kick(P, w, t); const x = w.T.position.x + w.F.userData.c.x;
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [x + lerp(2.4, 2.0, k), lerp(1.6, 1.5, k), lerp(-2.6, -2.2, k)], [x, 0.8, -0.2]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [x + lerp(1.5, 1.3, k), lerp(1.5, 1.4, k), lerp(-2.4, -2.2, k)], [x, 0.85, -0.6]); }
    addShake(c, t, 1.5, 4);
    return DAY();
  } };
}
// 4 each chain smashes the ground ahead: very low slow-motion view at the chain tips hitting the sand
function s_smash({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4); const P = puffs(w.scene, 5);
  return { scene: w.scene, camera: c, update(t) {
    const ts = t * 0.35; w.T.position.x = -1 + ts * 0.5; spin(w.F, ts); kick(P, w, ts, 0.22); const x = w.T.position.x + w.F.userData.c.x;
    const k = easeOut(range(t, 0, d)); place(c, [x + lerp(2.1, 1.8, k), lerp(0.35, 0.4, k), lerp(-2.2, -1.9, k)], [x - 0.1, 0.45, -0.3]);
    addShake(c, t, 2.5, 5);
    return DAY();
  } };
}
// 5 the mines blow up in front of the tank, not under it: side view, blast just ahead of the drum, tank safe behind
function s_blast({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(W > H ? 42 : 50); const d = D(5), cu = d * 0.55; const P = puffs(w.scene, 10);
  const b1 = blast(w.scene, V(1.4, 0, 0.4), 6), b2 = blast(w.scene, V(1.8, 0, -0.5), 9);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.x = -2.2 + t * 0.5; spin(w.F, t); kick(P, w, t); b1(t - 0.3); b2(t - cu - 0.15);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(1.4, 1.0, k), lerp(1.9, 2.0, k), lerp(-11.5, -10.6, k)], [1.0, 0.55, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(8.0, 7.2, k), lerp(1.9, 2.0, k), lerp(-5.4, -4.8, k)], [1.0, 0.5, 0]); }
    addShake(c, t, (t > 0.3 && t < 0.7) || (t > cu + 0.15 && t < cu + 0.55) ? 10 : 1.5, 6);
    return DAY();
  } };
}
// 6 slower than a man can walk, but a safe lane: high wide, the Crab crawls leaving a churned lane marked by white tape
function s_lane({ makeStage, W, H }) {
  const w = beach(makeStage); w.scene.children.filter(o => o.isGroup && o.position.y === 0.55).forEach(o => { o.visible = false; }); const c = cam(W > H ? 44 : 52); const d = D(6), cu = d * 0.5; const P = puffs(w.scene, 10);
  const lane = new THREE.Mesh(new THREE.PlaneGeometry(1, 3.4), new THREE.MeshStandardMaterial({ map: noiseTex('#8e7c58', '#6e5e44', { rep: 3, blobs: 500, seed: 2 }), roughness: 1 })); lane.rotation.x = -Math.PI / 2; lane.position.y = 0.006; w.scene.add(lane);
  const tm = new THREE.MeshBasicMaterial({ color: 0xf4f0e0 }); const tapes = [-1.75, 1.75].map(z => { const m = new THREE.Mesh(new THREE.BoxGeometry(1, 0.03, 0.04), tm); m.position.set(0, 0.35, z); w.scene.add(m); return m; });
  const posts = []; for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.7, 6), new THREE.MeshStandardMaterial({ color: 0x8a7050 })); m.position.set(-12 + (i >> 1) * 1.6, 0.35, i % 2 ? 1.75 : -1.75); w.scene.add(m); posts.push(m); }
  const walker = officer(w.scene); walker.root.position.set(-10, 0, 0.6); walker.root.rotation.y = Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    const x0 = -12, xt = -3.5 + t * 0.55; w.T.position.x = xt; spin(w.F, t); kick(P, w, t);
    const len = xt + w.F.userData.c.x - x0; lane.scale.x = len; lane.position.x = x0 + len / 2; tapes.forEach(m => { m.scale.x = len - 0.6; m.position.x = x0 + (len - 0.6) / 2; }); posts.forEach(m => { m.visible = m.position.x < x0 + len - 0.6; });
    walker.root.position.x = xt - 4.6 - 0.2; act(walker, t, 'walk_in', { from: 0.5 + t, speed: 0 });
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); place(c, [xt - lerp(2, 4, k), lerp(9, 11, k), lerp(-7, -8, k)], [xt - 3, 0, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [xt - lerp(1.5, 2.2, k), lerp(1.6, 1.7, k), lerp(-3.4, -3.0, k)], [xt - 4.6, 1.1, 0.4]); }
    addShake(c, t, 1, 7);
    return DAY();
  } };
}
// 7 soldiers called his machines Hobart's Funnies: the Crab rolls past, chains slowing, troops follow through the lane
function s_funnies({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(W > H ? 42 : 50); const d = D(7); const P = puffs(w.scene, 10);
  const men = [0, 1].map(i => { const p = officer(w.scene); p.root.rotation.y = Math.PI / 2; return p; });
  return { scene: w.scene, camera: c, update(t) {
    const xt = -1 + t * 0.55; w.T.position.x = xt; spin(w.F, t, 9 - t * 1.5); kick(P, w, t);
    men.forEach((p, i) => { p.root.position.set(xt - 4.4 - i * 1.4, 0, (i ? -0.4 : 0.45)); act(p, t, 'walk_in', { from: 0.8 + i * 0.4 + t, speed: 0 }); face(p, t, { brow: 0.3 }, 4 + i); });
    if (t < d * 0.45) { const k = easeOut(range(t, 0, d * 0.45)); const x = xt + w.F.userData.c.x; place(c, [x + lerp(3.0, 2.6, k), lerp(1.3, 1.4, k), lerp(-4.4, -4.0, k)], [x - 1.6, 1.0, 0]); }
    else { const k = easeInOut(range(t, d * 0.45, d)); place(c, [xt - lerp(9.6, 10.2, k), lerp(1.6, 1.7, k), lerp(-3.4, -3.0, k)], [xt - lerp(3.6, 4.0, k), 1.0, 0]); }
    addShake(c, t, 1.2, 8);
    return DAY({ gfx: `<div style="position:absolute;left:0;right:0;top:${H * 0.17}px;text-align:center;font:900 ${Math.round(W * 0.095)}px/1.05 Lab;color:#ffd84a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1.2 - 0.2 * backOut(range(t, 0.15, 0.5))});opacity:${range(t, 0.1, 0.25)}">HOBART'S<br>FUNNIES</div>` });
  } };
}
// 8 loop: back to the hook framing just before the blast
function s_loop({ makeStage, W, H }) {
  const w = beach(makeStage); const c = cam(46); const d = D(8); const P = puffs(w.scene, 12);
  return { scene: w.scene, camera: c, update(t) {
    const tt = t - d; w.T.position.x = -2.2 + tt * 0.55; spin(w.F, t); kick(P, w, t);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(12, 10.5, k), lerp(1.6, 1.7, k), lerp(-7.4, -6.5, k)], [lerp(1.6, 1.2, k), 0.55, 0]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_mines, s_hobart, s_drum, s_smash, s_blast, s_lane, s_funnies, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
