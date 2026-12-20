// "Why America's Fastest Tank Had No Roof" - Military Short 11 (20 Dec 2026), US crews first (53 % US viewers).
// M18 Hellcat (Wikipedia): 55 mph, armour 4.8-25.4 mm, open-top turret (visibility for ambush; exposed to grenades, snipers, fragments);
// Arracourt Sep 1944: Sgt Henry R. Hartman's M18 knocked out six German tanks. Models: 'Low Poly M18 Hellcat' by SIpriv (CC BY),
// Panzer IV (credits in reels3/tiger/assets/credits.json). Crew = real MakeHuman people on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, muzzle, tracer } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { bw_look: K('bw_look'), fb_point: K('fb_point'), ht_flinch: K('ht_flinch'), kn_look: K('kn_look') });
await preload(['hellcat', 'pz4']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(0) + 1.9, B(1) - 0.05, 'ARMOUR: 1/2 INCH', 46],
  [B(2) + 0.3, B(2) + 2.6, 'M18 HELLCAT', 50],
  [B(3) + 0.2, B(4) - 0.05, 'OPEN TOP', 54],
  [B(5) + 0.2, B(6) - 0.05, 'ARRACOURT, 1944', 46],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'A TANK WITH<br>NO ROOF?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.13}px;text-align:center;font:900 96px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
// ---------- the GI ----------
function gi(scene, who = 'real_teen') {
  const p = makeReal({ who, height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#6e7048'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true); p.helm = h;
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0, roll = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, roll * 0.5], head: [pitch * 0.6, yaw * 0.9, roll * 0.5] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };




// ---------- Lorraine farm field: the Hellcat (gun +x) with two crew in the open turret ----------
const TUR = new Set([82, 84, 86, 88, 90, 92, 95, 97, 99, 102, 104, 106, 109, 112, 115, 117, 119, 121].map(n => 'Object_' + n));
function field(makeStage, { fog = 0, crew: withCrew = true } = {}) {
  const scene = makeStage({ shadowSize: 18, sunDir: [-5, 9, 4], sun: 2.1 });
  setSky(scene, 0x5a86bd, 0x9fbfdc, 0xe2e6dc, 0x6a6a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe8efe4); h.groundColor.set(0x5a5a36); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#7c7a4e', '#4e4a2c', { rep: 34, seed: 9 }); scene.fog = new THREE.Fog(fog ? 0xc4c8c4 : 0xcdd4cc, fog ? 14 : 40, fog ? 70 : 160);
  const T = model('hellcat'); T.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); scene.add(T); T.updateMatrixWorld(true); /* vehicle, not worn gear: the crew stands inside it, below the rim is hidden */ const tb = new THREE.Box3().setFromObject(T);
  let tc = V(0, 1.0, 0); T.traverse(o => { if (o.isMesh && o.name === 'Object_90') { const b = new THREE.Box3().setFromObject(o); tc = b.getCenter(V()); tc.y = b.max.y; } });
  let s = 21; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const bm = new THREE.MeshStandardMaterial({ color: 0x3e5a2a, roughness: 1 }); const trunk = new THREE.MeshStandardMaterial({ color: 0x5a4a38, roughness: 1 });
  const bushes = new THREE.Group(); scene.add(bushes);
  for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.0 + rn() * 1.3, 1), bm); const side = i % 2; b.position.set(-40 + i * 2.2 + rn(), 0.5 + rn() * 0.4, side ? -16 - rn() * 6 : 15 + rn() * 6); b.scale.y = 0.7 + rn() * 0.4; b.castShadow = true; bushes.add(b); }
  for (let i = 0; i < 16; i++) { const g = new THREE.Group(); const h = 7 + rn() * 4; const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, h, 8), trunk); tr.position.y = h / 2; g.add(tr);
    const cr = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 10), bm); cr.scale.set(1.3, h * 0.42, 1.3); cr.position.y = h * 0.62; g.add(cr); g.position.set(-45 + i * 6 + rn() * 2, 0, (i % 2 ? -24 : 23) + rn() * 4); g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); }
  const crew = [];
  if (withCrew) [['real_dad', -0.35, 0.36], ['real_teen', -0.45, -0.36]].forEach(([who, dx, dz], i) => { const p = gi(scene, who); p.root.traverse(o => { if (o.isMesh && o.userData.hair) o.visible = false; }); T.add(p.root); p.root.position.set(tc.x + dx - T.position.x, 0.62, tc.z + dz - T.position.z); p.root.rotation.y = Math.PI / 2; hideStrap(p); crew.push(p); });
  const tcL = T.worldToLocal(tc.clone());
  return { scene, T, tb, tc, tcL, crew, bushes };
}
function hideStrap(p) { if (p.helm) { p.helm.strapC.visible = p.helm.hL.visible = p.helm.hR.visible = false; if (p.helm.buckle) p.helm.buckle.visible = false; } }
// crew idle: looking around from the open turret (bw_look), each with its own phase
function crewLook(w, t, yaws = [0.5, -0.6]) { w.crew.forEach((p, i) => { act(p, t + i * 0.7, null, { yaw: Math.sin(t * 1.3 + i * 2) * 0.5 + yaws[i] * 0.3 }); face(p, t, { brow: 0.4, worry: 0.2 }, i + 1); }); }
// dust trail behind a moving tank
function dust(scene, n = 16) { const ps = []; for (let i = 0; i < n; i++) { const s = smokeSprite(0xa89a78); s.material.opacity = 0; scene.add(s); ps.push(s); }
  return { set(t, T, speed = 1) { ps.forEach((s, i) => { const age = ((t * 1.6 + i / n) % 1); const back = T.localToWorld(V(-3.1 - age * 6 * speed, 0.4 + age * 1.6, (i % 2 ? 1 : -1) * (0.9 + age))); s.position.copy(back); s.scale.setScalar(1.2 + age * 4); s.material.opacity = 0.42 * (1 - age) * Math.min(1, speed); }); } }; }
const turretTop = w => { w.T.updateMatrixWorld(true); return w.T.localToWorld(w.tcL.clone()); };

// 0 hook: the Hellcat races at the camera, two helmets sticking out of the open turret; cut high: look down into the open roof
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.7; const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.set(-16 + t * 12, 0, 0); w.T.rotation.z = Math.sin(t * 9) * 0.004; w.T.updateMatrixWorld(true); du.set(t, w.T); crewLook(w, t);
    const x = w.T.position.x;
    if (t < CU) { { const k = range(t, 0, CU); place(c, [x + lerp(9.0, -1.0, k), lerp(1.0, 1.5, k), lerp(6.6, 5.4, k)], [x + 0.4, 1.4, 0]); } addShake(c, t, 6, 1); }
    else { const k = easeOut(range(t, CU, d)); const tp = turretTop(w); place(c, [tp.x + lerp(-2.4, -1.9, k), tp.y + lerp(2.9, 2.6, k), tp.z + lerp(1.9, 1.6, k)], [tp.x + 0.2, tp.y - 0.2, tp.z]); addShake(c, t, 2, 1); }
    return DAY({ gfx: t < CU ? HOOK(W, H, t) : '' });
  } };
}
// 1 one German tank shell could punch right through: the Panzer IV fires; the shell punches through the thin turret side (sparks + hole)
function s_shell({ makeStage, W, H }) {
  const w = field(makeStage); const P = model('pz4'); P.position.set(34, 0, -14); P.rotation.y = Math.atan2(14, -34) * -1 + Math.PI; w.scene.add(P); P.rotation.y = Math.PI - Math.atan2(-14, 34 - 0);
  const c = cam(W > H ? 38 : 44); const d = D(1), CU = 1.15; P.updateMatrixWorld(true);
  const pb = new THREE.Box3().setFromObject(P); const mz = V(pb.min.x - 0.3, 2.0, P.position.z + (pb.min.x - P.position.x) * Math.tan(-P.rotation.y + Math.PI) * 0);
  const tp = turretTop(w); const hit = V(tp.x + 0.4, tp.y - 0.45, tp.z - 1.05);
  const gd = V(Math.cos(P.rotation.y), 0, -Math.sin(P.rotation.y)); const tip = P.position.clone().addScaledVector(gd, 3.75); tip.y = 1.95;
  const mu = muzzle(w.scene, tip, gd, 1.4); const tr = tracer(w.scene, tip, hit, 0xffc070, 5); w.scene.add(tr.l);
  const sb = sparkBurst(w.scene, hit, [0, 0.4, -1], { n: 80, len: 1.6 }); const hole = new THREE.Mesh(new THREE.CircleGeometry(0.11, 18), new THREE.MeshBasicMaterial({ color: 0x0a0806 })); hole.position.copy(hit).add(V(0, 0, -0.03)); hole.rotation.y = Math.PI; hole.visible = false; hole.userData.noClip = true; w.scene.add(hole);
  return { scene: w.scene, camera: c, update(t) {
    crewLook(w, t + 3); mu.set(t > 0.25 && t < 0.4 ? 1 - (t - 0.25) / 0.15 : 0);
    tr.set(range(t, 0.28, CU + 0.25)); sb.set(t - CU - 0.25); hole.visible = t > CU + 0.25;
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [P.position.x - lerp(9, 8, k), 2.4, P.position.z + lerp(7, 6.2, k)], [P.position.x - 1, 1.6, P.position.z]); addShake(c, t, t > 0.25 && t < 0.6 ? 8 : 1, 2); }
    else { const k = easeOut(range(t, CU, d)); place(c, [hit.x + lerp(1.4, 1.1, k), hit.y + 0.5, hit.z - lerp(3.2, 2.7, k)], [hit.x - 0.2, hit.y + 0.1, hit.z]); addShake(c, t, t > CU + 0.25 && t < CU + 0.6 ? 9 : 1.2, 2); }
    return DAY();
  } };
}
// 2 traded armour for speed, 55 mph: side tracking at full speed, low front, aerial with the dust trail; BIG 55 MPH
function s_speed({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(2), c1 = d * 0.33, c2 = d * 0.64; const du = dust(w.scene, 20); const t55 = 9.15 - B(2);
  return { scene: w.scene, camera: c, update(t) {
    const x = -30 + t * 13; w.T.position.set(x, 0, 0); w.T.rotation.z = Math.sin(t * 11) * 0.005; w.T.updateMatrixWorld(true); du.set(t, w.T, 1.3); crewLook(w, t + 1);
    if (t < c1) place(c, [x + 1.0, 1.5, 7.5], [x + 0.8, 1.3, 0]);
    else if (t < c2) { const k = range(t, c1, c2); place(c, [x + lerp(6.5, 5.0, k), 0.5, -1.6], [x, 1.2, 0]); }
    else { const k = easeOut(range(t, c2, d)); place(c, [x - lerp(9, 8, k), lerp(8, 7.2, k), 5], [x + 2, 0.5, 0]); }
    addShake(c, t, 3.5, 3);
    return DAY({ gfx: t > t55 ? BIG(H, '55 MPH', t - t55) : '' });
  } };
}
// 3 with no roof the crew could see everything: down into the open turret, then over the commander's shoulder across the field
function s_see({ makeStage, W, H }) {
  const w = field(makeStage); const P = model('pz4'); P.position.set(26, 0, 9); P.rotation.y = Math.PI * 0.85; w.scene.add(P); const c = cam(W > H ? 40 : 46); const d = D(3), CU = d * 0.5;
  w.T.position.set(-2, 0, 0); w.T.updateMatrixWorld(true);
  return { scene: w.scene, camera: c, update(t) {
    w.crew.forEach((p, i) => { act(p, t + i, i === 0 ? 'fb_point' : null, { from: 0.8 + Math.min(t, 1.2) * 0.4, speed: 0, yaw: i === 0 ? 0.3 : lerp(-0.8, 0.6, range(t, 0, d)) }); face(p, t, { brow: 0.5, wide: 0.3 }, i + 1); });
    const tp = turretTop(w);
    if (t < CU) { const a = lerp(2.4, 3.0, easeInOut(range(t, 0, CU))); place(c, [tp.x + Math.cos(a) * 2.4, tp.y + 2.7, tp.z + Math.sin(a) * 2.4], [tp.x, tp.y - 0.4, tp.z]); }
    else { const h = w.crew[0].headPos(); const k = easeOut(range(t, CU, d)); place(c, [h.x - 2.0, h.y + 0.6, h.z - 1.0], [lerp(h.x + 10, P.position.x, k), 0.9, lerp(h.z + 2, P.position.z, k)]); }
    addShake(c, t, 1.4, 4);
    return DAY();
  } };
}
// 4 hide, fire first, then race away: behind a hedge the gun fires; far Panzer IV hit; the Hellcat reverses away fast
function s_ambush({ makeStage, W, H }) {
  const w = field(makeStage); const P = model('pz4'); P.position.set(44, 0, 6); P.rotation.y = Math.PI * 0.92; w.scene.add(P); P.updateMatrixWorld(true);
  const hedge = new THREE.Group(); const hm = new THREE.MeshStandardMaterial({ color: 0x3a5a26, roughness: 1 }); for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.9 + (i % 3) * 0.2, 1), hm); b.position.set(4.6 + (i % 2) * 0.4, 0.8 + (i % 3) * 0.25, -3.2 + i * 0.8); b.castShadow = true; hedge.add(b); } w.scene.add(hedge);
  const c = cam(W > H ? 40 : 46); const d = D(4), c1 = 1.25, c2 = 2.6, tF = 0.5; const muzW = V(4.1, 1.58, 0.05);
  const mu = muzzle(w.scene, muzW, V(1, 0, 0), 1.1); const bm = boom(w.scene, V(P.position.x, 0.4, P.position.z), 1.6, 8); const du = dust(w.scene, 14); const tr = tracer(w.scene, muzW, V(P.position.x - 2, 1.4, P.position.z), 0xffd080, 6); w.scene.add(tr.l);
  return { scene: w.scene, camera: c, update(t) {
    const back = t > c2 ? easeIn(range(t, c2, d)) * 9 : 0; w.T.position.set(-0.4 - back - (t > tF && t < tF + 0.25 ? 0.12 * Math.sin((t - tF) * 12) : 0), 0, 0); w.T.updateMatrixWorld(true); du.set(t, w.T, t > c2 ? 1 : 0); crewLook(w, t + 2, [1, 1]);
    mu.g.position.copy(w.T.localToWorld(V(4.1, 1.58, 0.05)).sub(w.T.position).add(w.T.position)); mu.set(t > tF && t < tF + 0.13 ? 1 - (t - tF) / 0.13 : 0); tr.set(range(t, tF, tF + 0.45)); bm.set(t > tF + 0.45 ? t - tF - 0.45 : -1);
    if (t < c1) { const k = easeOut(range(t, 0, c1)); place(c, [lerp(-5.6, -5.0, k), 1.9, lerp(4.4, 3.9, k)], [3.5, 1.4, -0.4]); addShake(c, t, t > tF && t < tF + 0.4 ? 9 : 1, 5); }
    else if (t < c2) { const k = easeOut(range(t, c1, c2)); place(c, [P.position.x - lerp(12, 11, k), 2.2, P.position.z - 6], [P.position.x, 1.4, P.position.z]); addShake(c, t, 2, 5); }
    else { const k = range(t, c2, d); const x = w.T.position.x; place(c, [x + 6.5, 2.0, -4.6], [x + 0.5, 1.2, 0]); addShake(c, t, 3, 5); }
    const word = t < 0.42 ? 'HIDE.' : t < c1 ? 'FIRE!' : t < c2 ? 'FIRE!' : 'RUN!'; const wt = t < 0.42 ? t : t < c2 ? t - 0.42 : t - c2;
    return DAY({ gfx: t > 0.05 && !(t > c1 && t < c2) ? BIG(H, word, wt, word === 'FIRE!' ? '#ff5a3a' : '#ffd84a') : '' });
  } };
}
// 5 at Arracourt one Hellcat knocked out six German tanks: foggy field, six Panzer IVs, each one bursts; big counter 1..6
function s_six({ makeStage, W, H }) {
  const w = field(makeStage, { fog: 1, crew: false }); w.T.position.set(-6, 0, 0); w.T.updateMatrixWorld(true);
  const c = cam(W > H ? 40 : 46); const d = D(5), CU = d * 0.5; const tanks = [], booms = [];
  for (let i = 0; i < 6; i++) { const P = model('pz4'); const z = -12 + i * 4.8, x = 24 + (i % 2) * 6 + (i === 2 || i === 3 ? -4 : 0); P.position.set(x, 0, z); P.rotation.y = Math.PI * (0.9 + (i % 3) * 0.05); w.scene.add(P); tanks.push(P); booms.push(boom(w.scene, V(x, 0.4, z), 1.3, 11 + i)); }
  const hits = [0.15, 0.6, 1.05, 1.5, 2.0, 2.5].map(v => v * d / 3.0); const mu = muzzle(w.scene, V(0, 0, 0), V(1, 0, 0), 1.0);
  return { scene: w.scene, camera: c, update(t) {
    booms.forEach((b, i) => b.set(t > hits[i] ? t - hits[i] : -1)); const n = hits.filter(h => t > h).length;
    const last = Math.max(...hits.filter(h => t > h).concat([-9])); mu.g.position.copy(w.T.localToWorld(V(4.1, 1.58, 0.05))); mu.set(t - last + 0.3 < 0.1 && t > 0.05 ? 1 : 0);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [lerp(-13, -12, k), lerp(5.5, 5.0, k), lerp(-4.5, -4.0, k)], [20, 0.8, 0]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [lerp(10, 12, k), 3.0, lerp(-20, -19, k)], [27, 0.8, 0]); }
    addShake(c, t, 1.8, 6);
    return DAY({ gfx: n ? BIG(H * 1.7, String(n), t - last, '#ffd84a') : '', exposure: 1.15 });
  } };
}
// 6 but a grenade could drop straight in: a grenade arcs over the rim into the open turret, the crew flinch
function s_grenade({ makeStage, W, H }) {
  const w = field(makeStage); w.T.position.set(0, 0, 0); w.T.updateMatrixWorld(true); const c = cam(W > H ? 40 : 46); const d = D(6), CU = d * 0.5; const tp = turretTop(w);
  const g = new THREE.Group(); const gm = new THREE.MeshStandardMaterial({ color: 0x3a3e2a, roughness: 0.6, metalness: 0.4 }); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.11, 14), gm); g.add(body);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.035, 10), new THREE.MeshStandardMaterial({ color: 0x777777, metalness: 0.7, roughness: 0.4 })); cap.position.y = 0.07; g.add(cap); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); g.scale.setScalar(2.0); const gl = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffd84a, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.6 })); gl.scale.setScalar(0.5); g.add(gl); w.scene.add(g);
  const A = V(tp.x + 5, 3.0, tp.z - 4.5), Bp = V(tp.x - 0.2, tp.y - 0.15, tp.z), M = V(tp.x + 2.6, 4.4, tp.z - 2.2); const arc = k => { const a = A.clone().lerp(M, k), b = M.clone().lerp(Bp, k); return a.lerp(b, k); };
  return { scene: w.scene, camera: c, update(t) {
    const k = range(t, 0.0, CU + 0.15); g.position.copy(arc(easeIn(k) * 0.4 + k * 0.6)); g.rotation.set(t * 9, 0, t * 6);
    w.crew.forEach((p, i) => { if (t < CU) { act(p, t + i, null, { yaw: -0.3 }); face(p, t, { brow: 0.4 }, i + 1); } else { act(p, t, 'ht_flinch', { from: 0.3 + (t - CU) * 0.35, speed: 0 }); face(p, t, { brow: 1, wide: 0.8, worry: 1, jaw: 0.4 }, i + 1); } });
    if (t < CU) { const kk = easeOut(range(t, 0, CU)); place(c, [tp.x - lerp(3.6, 3.2, kk), tp.y + lerp(1.5, 1.4, kk), tp.z + lerp(3.4, 3.0, kk)], [tp.x - 1.2, tp.y + 0.7, tp.z + 0.8]); }
    else { const kk = easeOut(range(t, CU, d)); place(c, [tp.x + lerp(2.2, 1.9, kk), tp.y + lerp(1.5, 1.4, kk), tp.z + lerp(2.8, 2.5, kk)], [tp.x - 0.2, tp.y + 0.1, tp.z]); }
    addShake(c, t, t > CU ? 3 : 1.5, 7);
    return DAY();
  } };
}
// 7 loop: back to the race at the camera
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(7); const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    w.T.position.set(-16 - 1.3 * 12 + t * 12, 0, 0); w.T.updateMatrixWorld(true); du.set(t, w.T); crewLook(w, t + 4); const x = w.T.position.x;
    place(c, [x + 7.6, 1.2, 6.4], [x + 0.4, 1.4, 0]); addShake(c, t, 5, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_shell, s_speed, s_see, s_ambush, s_six, s_grenade, s_loop];
const CUTS = [[1.7], [1.15], [D(2) * 0.33, D(2) * 0.64], [D(3) * 0.5], [1.25, 2.6], [D(5) * 0.5], [D(6) * 0.5], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
