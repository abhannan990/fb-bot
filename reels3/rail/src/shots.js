// "Why Tiger Crews Ripped Off Their Own Tracks" - Military Short (19 Dec 2026), same shape as the Zimmerit winner.
// Tank Museum "Two Widths of Track": Tiger I 3547 mm wide on 725 mm battle tracks, Berne loading gauge max 3150 mm. For rail the
// battle tracks + 8 outermost road wheels per side came off, 520 mm transport tracks went on -> 3142 mm (8 mm spare) on an SSyms wagon.
// Real Tiger model (Sketchfab CC-BY M1RON). The running gear is squeezed inward in a vertex shader (uN 0 -> 1) = battle -> travel tracks.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { preload, model, ground, setSky, glowTex, sparkBurst, smokeSprite, proj, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_dad', 'real_teen'], { mt_strike: K('mt_strike'), ht_lever: K('ht_lever'), kn_proud: K('kn_proud'), tc_drag: K('tc_drag') });
await preload(['tiger']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'TOO WIDE FOR TRAINS', 44],
  [B(3) + 0.5, B(4) - 0.05, 'BATTLE TRACKS: 725 MM', 40],
  [B(4) + 0.2, B(5) - 0.05, '8 WHEELS EACH SIDE', 40],
  [B(5) + 0.4, B(6) - 0.05, 'TRAVEL TRACKS: 520 MM', 40],
  [B(7) + D(7) * 0.5 + 0.2, B(8) - 0.05, 'THIN TRACKS SINK', 48],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WHY RIP<br>THEM OFF?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 76}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.35, ...o });

// ---------- the Tiger with squeezable running gear: uN 0 = battle tracks, 1 = travel tracks (outer 205 mm gone each side); uG green paint ----------
const IN = 0.95, SQ = 0.765;   // mesh units: running gear starts at |x| 0.95; travel width keeps 76.5 % of it
function tiger() {
  const T = model('tiger'); const U = { uN: { value: 0 }, uG: { value: 0 }, uR: { value: 0 } };
  T.traverse(o => { if (o.isMesh && /chassis/i.test(o.name)) { const m = o.material; m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uN; varying float vTrk; varying float vOut;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
{ float ax = abs(transformed.x); float wz = 1.0 - smoothstep(1.35, 1.55, transformed.z); vTrk = step(IN_, ax) * (1.0 - smoothstep(1.0, 1.2, transformed.z)); vOut = step(1.643, ax) * (1.0 - step(1.45, transformed.z));
  if (ax > IN_) { float s = mix(1.0, SQ_, uN * wz); transformed.x = sign(transformed.x) * (IN_ + (ax - IN_) * s); } }`.replace(/IN_/g, IN.toFixed(3)).replace(/SQ_/g, SQ.toFixed(3)));
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uG; uniform float uR; varying float vTrk; varying float vOut;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.16, 0.3, 0.1), uG * vTrk * 0.75);\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0, 0.12, 0.05), uR * vOut * 0.85);'); };
    m.customProgramCacheKey = () => 'squeeze2'; } });
  T.userData.U = U; T.updateMatrixWorld(true); T.userData.box = new THREE.Box3().setFromObject(T); return T;
}
const steel = (c = 0x4a4844) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, metalness: 0.7 });
// a run of track plates along x (laid flat on the ground), width w (m); green = travel tracks
function trackRun(n, w, col = 0x3c3a36) {
  const g = new THREE.Group(); const pm = steel(col), gm = steel(0x2e2c2a); const P = [];
  for (let i = 0; i < n; i++) { const p = new THREE.Group(); const a = new THREE.Mesh(new THREE.BoxGeometry(0.125, 0.035, w), pm); a.position.y = 0.0175; p.add(a);
    const r = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, w * 0.9), gm); r.position.y = 0.045; p.add(r);
    const h = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, w * 1.02, 8), gm); h.rotation.x = Math.PI / 2; h.position.set(0.066, 0.02, 0); p.add(h);
    p.position.x = i * 0.132; p.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); g.add(p); P.push(p); }
  g.userData.P = P; return g;
}
// Tiger road wheel: dished steel disc, rubber tyre, hub, axis along z
function roadWheel() {
  const g = new THREE.Group(); const d = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.07, 40), new THREE.MeshStandardMaterial({ color: 0x4c5440, roughness: 0.7, metalness: 0.45 })); d.rotation.x = Math.PI / 2; g.add(d);
  const t = new THREE.Mesh(new THREE.TorusGeometry(0.385, 0.03, 10, 40), new THREE.MeshStandardMaterial({ color: 0x1c1c1c, roughness: 0.9 })); g.add(t);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.12, 16), steel()); h.rotation.x = Math.PI / 2; g.add(h);
  for (let i = 0; i < 8; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.14, 6), steel(0x2a2a28)); b.rotation.x = Math.PI / 2; const a = i / 8 * Math.PI * 2; b.position.set(Math.cos(a) * 0.16, Math.sin(a) * 0.16, 0); g.add(b); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}
// railway: rails along x at y 0, gauge 1.435, sleepers
function railway(scene, x0 = -60, x1 = 60) {
  const rm = steel(0x6a6460), sm = new THREE.MeshStandardMaterial({ color: 0x4a3a2a, roughness: 0.95 });
  [-0.7175, 0.7175].forEach(z => { const r = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.15, 0.07), rm); r.position.set((x0 + x1) / 2, 0.22, z); r.receiveShadow = true; scene.add(r); });
  const n = Math.floor((x1 - x0) / 0.65), sl = new THREE.InstancedMesh(new THREE.BoxGeometry(0.25, 0.14, 2.6), sm, n); const M = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { M.makeTranslation(x0 + i * 0.65, 0.07, 0); sl.setMatrixAt(i, M); } sl.receiveShadow = true; scene.add(sl);
  const bal = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.1, 3.6), new THREE.MeshStandardMaterial({ map: noiseTex('#6a645a', '#3a362e', { rep: 20, seed: 3 }), roughness: 1 })); bal.position.set((x0 + x1) / 2, 0.02, 0); bal.receiveShadow = true; scene.add(bal);
}
// SSyms heavy flat wagon: deck top y = DECK, 2 bogies
const DECK = 1.25;
function wagon(len = 10.5) {
  const g = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ map: noiseTex('#7a5a3a', '#4a3420', { rep: 3, seed: 6, streak: 1 }), roughness: 0.9 }), fr = steel(0x2c2c2a);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(len, 0.12, 3.0), wood); deck.position.y = DECK - 0.06; g.add(deck);
  [-1.45, 1.45].forEach(z => { const s = new THREE.Mesh(new THREE.BoxGeometry(len, 0.3, 0.12), fr); s.position.set(0, DECK - 0.25, z); g.add(s); });
  [-len * 0.32, len * 0.32].forEach(x => { const bg = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.35, 2.0), fr); bg.position.set(x, 0.75, 0); g.add(bg);
    [-0.85, 0.85].forEach(dx => [-0.7175, 0.7175].forEach(z => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.1, 24), steel(0x3a3836)); w.rotation.x = Math.PI / 2; w.position.set(x + dx, 0.71, z); g.add(w); })); });
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g;
}
// loading-gauge gantry: two posts + a beam, inner half width hw (m), at x; glowing colour
function gauge(hw, col = 0xff3020) {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.9, roughness: 0.5 });
  [-1, 1].forEach(s => { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, 4.6, 0.1), m); p.position.set(0, 2.3, s * (hw + 0.05)); g.add(p); });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, hw * 2 + 0.2), m); b.position.y = 4.6; g.add(b);
  const st = new THREE.MeshStandardMaterial({ color: 0xf0f0e8, roughness: 0.6 }); for (let i = 0; i < 6; i++) { [-1, 1].forEach(s => { const q = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.3, 0.11), st); q.position.set(0, 0.5 + i * 0.75, s * (hw + 0.05)); g.add(q); }); }
  g.userData.m = m; return g;
}
// German crewman: black panzer wrap uniform, bare head
function crewman(scene, who = 'real_dad') {
  const p = makeReal({ who, height: 1.78, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|coat/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(1.6) contrast(0.9)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#3a3a3e'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.85; } });
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) { p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null); p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] }); }
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };
// sledgehammer held in both hands: handle from the hand midpoint, head along the forearm direction
function hammer(scene) { const g = new THREE.Group(); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.85, 10), new THREE.MeshStandardMaterial({ color: 0x8a6a42, roughness: 0.8 })); h.position.y = -0.38; g.add(h);
  const hd = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.24), steel(0x3a3a3a)); hd.position.y = -0.78; g.add(hd); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); scene.add(g); return g; }
function holdHammer(hm, p) { p.root.updateMatrixWorld(true); const r = p.j.rWr.getWorldPosition(V()), l = p.j.lWr.getWorldPosition(V());
  let dir = r.clone().sub(l); if (dir.length() < 0.12) dir = r.clone().sub(p.j.rWr.parent.getWorldPosition(V())); dir.normalize();
  hm.position.copy(l).addScaledVector(dir, -0.04); hm.quaternion.setFromUnitVectors(V(0, -1, 0), dir); return hm.localToWorld(V(0, -0.78, 0)); }

// ---------- worlds ----------
function yard(makeStage, { onWagon = false, mud = false } = {}) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-5, 9, -6], sun: 1.9 });
  setSky(scene, 0x6f8fb4, 0xa4b8cc, 0xd4d4c8, 0x6a6450);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe4e6dc); h.groundColor.set(0x5a5444); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, mud ? '#3a2814' : '#6a6450', mud ? '#1e1208' : '#4a4436', { rep: 30, seed: 5, rough: mud ? 0.55 : 0.95 }); scene.fog = new THREE.Fog(0xc4c6bc, 30, 120);
  const T = tiger(); scene.add(T); let Wg = null;
  if (onWagon) { railway(scene); Wg = wagon(); scene.add(Wg); T.position.y = DECK; }
  // station shed + trees far away so the yard reads as a railway yard
  const shed = new THREE.Mesh(new THREE.BoxGeometry(14, 5, 6), new THREE.MeshStandardMaterial({ color: 0x8a6e58, roughness: 0.9 })); shed.position.set(6, 2.5, 22); scene.add(shed);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(14.6, 0.4, 7), new THREE.MeshStandardMaterial({ color: 0x4a4440, roughness: 0.8 })); roof.position.set(6, 5.2, 22); scene.add(roof);
  const hm = new THREE.MeshStandardMaterial({ color: 0x3a4624, roughness: 1 }); let s = 4; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 40; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + rn() * 1.4, 1), hm); b.position.set(-40 + i * 2.2, 1.6 + rn(), -30 - rn() * 6); b.castShadow = true; scene.add(b); }
  const half = T.userData.box.max.z; return { scene, T, Wg, half };
}
const SPARK = (scene) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffb050, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(s); return s; };
// the pin spot: front of the left (camera-side, -z) track at the drive sprocket
const pinSpot = w => V(3.15, 0.75, -w.half + 0.3);

// 0 hook: sledgehammer slams the track pin (sparks), the battle track run drops flat and slides out, the tracks narrow
function s_hook({ makeStage, W, H }) {
  const w = yard(makeStage); const p = crewman(w.scene); const hm = hammer(w.scene); const sp = SPARK(w.scene); const c = cam(W > H ? 40 : 48); const d = D(0), HIT = 0.55, CU = 1.25;
  const run = trackRun(44, 0.725); run.position.set(-2.6, 0, -w.half - 0.5); w.scene.add(run);
  const ps = pinSpot(w); p.root.position.set(ps.x + 0.75, 0, ps.z - 0.85); p.root.rotation.y = -Math.PI * 0.82;
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 1.0 + t, speed: 0 }); face(p, t, { brow: 0.6, jaw: 0.35, worry: 0.3 }, 1); holdHammer(hm, p);
    const k = easeOut(range(t, HIT, HIT + 0.25)); sp.position.copy(ps); sp.scale.setScalar(t > HIT ? 1.4 * (1 - range(t, HIT, HIT + 0.35)) : 0.001);
    w.T.userData.U.uN.value = easeInOut(range(t, CU, d));
    run.userData.P.forEach((q, i) => { q.position.z = lerp(0, -0.6, easeOut(range(t, CU + i * 0.008, d))); q.rotation.x = 0; });
    if (t < CU) { const kk = easeOut(range(t, 0, CU)); place(c, [ps.x + lerp(3.6, 2.5, kk), lerp(1.7, 1.45, kk), ps.z - lerp(4.0, 3.0, kk)], [ps.x + 0.3, lerp(1.0, 0.95, kk), ps.z - 0.4]); }
    else { const kk = easeOut(range(t, CU, d)); place(c, [lerp(6.5, 5.8, kk), lerp(3.2, 2.9, kk), lerp(-8.5, -7.6, kk)], [0.2, 0.9, -0.6]); }
    addShake(c, t, t > HIT && t < HIT + 0.3 ? 9 : 2.5, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 too wide for a train: front view, Tiger on the wagon rolls at a red loading-gauge gantry; the tracks stick out past it
function s_wide({ makeStage, W, H }) {
  const w = yard(makeStage, { onWagon: true }); const G = gauge(w.half * 3150 / 3547); G.position.x = 3.6; w.scene.add(G); const c = cam(W > H ? 16 : 19); const d = D(1), cu = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    const x = lerp(-2.6, 0.0, easeOut(range(t, 0, d * 0.7))); w.T.position.x = x; w.Wg.position.x = x; w.T.userData.U.uR.value = range(t, d * 0.35, d * 0.6) * (0.75 + 0.25 * Math.sin(t * 16)); G.userData.m.emissiveIntensity = 0.8 + 0.5 * Math.sin(t * 14);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(40, 36, k), 3.4, lerp(-6.0, -5.0, k)], [3.0, 2.3, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(8.6, 8.0, k), 2.1, -w.half - lerp(1.9, 1.6, k)], [3.4, DECK + 0.5, -w.half + 0.2]); }
    addShake(c, t, 1.6, 2);
    return DAY();
  } };
}
// 2 3.5 m vs 3.15 m: dead-on front view, yellow width bar over the tank, red bar over the gantry gap
function s_numbers({ makeStage, W, H }) {
  const w = yard(makeStage, { onWagon: true }); const lim = w.half * 3150 / 3547; const G = gauge(lim); G.position.x = 1.2; w.scene.add(G); const c = cam(W > H ? 15 : 18); const d = D(2), cu = d * 0.5;
  const bar = (a, b, y, col, txt, k) => { const A = proj(a, c, W, H), Bp = proj(b, c, W, H); const x0 = A[0], x1 = x0 + (Bp[0] - x0) * k;
    return `<div style="position:absolute;left:${Math.min(x0, x1)}px;width:${Math.abs(x1 - x0)}px;top:${A[1] - 5}px;height:10px;background:${col};border:3px solid #000;border-radius:3px"></div>`
      + `<div style="position:absolute;left:0;right:0;top:${A[1] + (y > 0 ? -92 : 22)}px;text-align:center;font:900 56px Lab;color:${col};-webkit-text-stroke:5px #000;paint-order:stroke fill;opacity:${clamp(k * 3)}">${txt}</div>`; };
  return { scene: w.scene, camera: c, update(t) {
    G.userData.m.emissiveIntensity = 0.9; w.T.userData.U.uR.value = 0.8 + 0.2 * Math.sin(t * 12);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(44, 40, k), 2.8, 0], [0, 2.4, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(26, 23, k), lerp(11, 10, k), lerp(-12, -10.5, k)], [0.6, 2.2, 0]); }
    addShake(c, t, 0.8, 3); c.updateMatrixWorld(true);
    const k1 = easeOut(range(t, 0.15, 0.7)), k2 = easeOut(range(t, d * 0.5, d * 0.5 + 0.5));
    const g = (t < cu ? bar(V(3, DECK + 0.35, -w.half), V(3, DECK + 0.35, w.half), 1, '#ffd84a', '3.55 M', k1) : '') + (t > d * 0.45 ? bar(V(1.2, 4.95, -lim), V(1.2, 4.95, lim), 1, '#ff4a3a', 'LIMIT 3.15 M', k2) : '');
    return DAY({ gfx: g });
  } };
}
// 3 the crew pulled off the wide battle tracks: hammer on the pin (close), then the long run slides out from under the tank
function s_tracks({ makeStage, W, H }) {
  const w = yard(makeStage, { onWagon: false }); const p = crewman(w.scene); const hm = hammer(w.scene); const sp = SPARK(w.scene); const c = cam(W > H ? 38 : 44); const d = D(3), cu = d * 0.45;
  const run = trackRun(44, 0.725); run.position.set(-2.6, 0, -w.half - 0.55); w.scene.add(run);
  const ps = pinSpot(w); p.root.position.set(ps.x - 0.1, 0, ps.z - 0.95); p.root.rotation.y = 0.75;
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 0.8 + 0.8 * (1 - Math.abs(((t * 1.1) % 2) - 1)), speed: 0 }); face(p, t, { brow: 0.5, jaw: 0.3 }, 3); holdHammer(hm, p);
    const hit = (t % 0.9) > 0.45 && (t % 0.9) < 0.6; sp.position.copy(ps); sp.scale.setScalar(hit && t < cu ? 1.2 : 0.001);
    w.T.userData.U.uN.value = 0.35 * easeInOut(range(t, cu, d));
    run.userData.P.forEach((q, i) => { q.position.x = i * 0.132 - lerp(0, 2.2, easeInOut(range(t, cu, d))); q.position.z = -0.4 * easeOut(range(t, cu, d)); });
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [ps.x + lerp(3.9, 3.5, k), lerp(1.5, 1.4, k), ps.z - lerp(1.1, 0.9, k)], [ps.x - 0.1, 1.15, ps.z - 0.6]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(-5.5, -5.0, k), lerp(3.2, 3.0, k), -w.half - lerp(4.6, 4.0, k)], [-0.6, 0.1, -w.half - 0.6]); }
    addShake(c, t, 1.4, 4);
    return DAY();
  } };
}
// 4 and eight wheels from each side: wheels pop out of the running gear one after another and drop in a row on the ground
function s_wheels({ makeStage, W, H }) {
  const w = yard(makeStage); const c = cam(W > H ? 40 : 48); const d = D(4); const WH = [];
  for (let i = 0; i < 8; i++) { const r = roadWheel(); w.scene.add(r); WH.push(r); }
  w.T.userData.U.uN.value = 0.4;
  return { scene: w.scene, camera: c, update(t) {
    w.T.userData.U.uN.value = lerp(0.4, 0.7, range(t, 0, d));
    WH.forEach((r, i) => { const t0 = 0.08 + i * 0.16, k = range(t, t0, t0 + 0.5); const x = 2.6 - i * 0.72; const z0 = -w.half + 0.25;
      const out = easeOut(range(t, t0, t0 + 0.2)); const fall = easeIn(range(t, t0 + 0.2, t0 + 0.5));
      r.position.set(x, lerp(0.55, 0.42, out) * (1 - fall) + 0.04 * fall, z0 - out * 0.55 - fall * 0.5); r.rotation.set(-fall * Math.PI / 2, 0, -k * 2.5); r.visible = t > t0; });
    const k = easeOut(range(t, 0, d)); place(c, [lerp(3.6, 3.0, k), lerp(1.7, 1.9, k), -w.half - lerp(4.6, 4.0, k)], [lerp(0.6, 0.2, k), 0.5, -w.half - 0.6]);
    addShake(c, t, 1.4, 5);
    return DAY();
  } };
}
// 5 thin travel tracks, 52 cm: the narrowed, green-painted tracks; a green run is laid plate by plate in front
function s_thin({ makeStage, W, H }) {
  const w = yard(makeStage); const c = cam(W > H ? 38 : 46); const d = D(5), cu = d * 0.5; const run = trackRun(30, 0.52, 0x3e5a2a); run.position.set(4.6, 0, -w.half + 0.35); w.scene.add(run);
  return { scene: w.scene, camera: c, update(t) {
    const U = w.T.userData.U; U.uN.value = lerp(0.7, 1, easeOut(range(t, 0, 0.8))); U.uG.value = easeOut(range(t, 0.2, 1.0));
    run.userData.P.forEach((q, i) => { const k = easeOut(range(t, 0.1 + i * 0.05, 0.3 + i * 0.05)); q.visible = k > 0; q.position.y = (1 - k) * 0.6; });
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(9.5, 8.6, k), lerp(1.0, 1.1, k), -w.half - lerp(2.6, 2.3, k)], [4.0, 0.45, -w.half + 0.3]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(10.5, 10.0, k), lerp(2.4, 2.2, k), lerp(-1.0, -0.6, k)], [0, 0.9, 0]); }
    addShake(c, t, 1.2, 6);
    return DAY();
  } };
}
// 6 now it fit with 8 mm to spare: the narrowed Tiger glides through the gantry, which turns green; push in on the gap
function s_fit({ makeStage, W, H }) {
  const w = yard(makeStage, { onWagon: true }); const U = w.T.userData.U; U.uN.value = 1; U.uG.value = 1;
  w.T.updateMatrixWorld(true); const nb = narrowHalf(w);
  const G = gauge(nb + 0.012, 0x30d050); G.position.x = 2.0; w.scene.add(G); const c = cam(W > H ? 16 : 19); const d = D(6), cu = d * 0.45;
  return { scene: w.scene, camera: c, update(t) {
    const x = lerp(-2.5, 1.5, easeInOut(range(t, 0, d))); w.T.position.x = x; w.Wg.position.x = x; G.userData.m.emissiveIntensity = 0.7 + 0.3 * Math.sin(t * 8);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(44, 40, k), 2.8, 0], [0, 2.4, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(4.6, 4.2, k), DECK + 0.75, -nb - lerp(0.75, 0.6, k)], [2.0, DECK + 0.5, -nb]); }
    addShake(c, t, 0.9, 7); c.updateMatrixWorld(true);
    const g = t > cu + 0.2 ? `<div style="position:absolute;left:0;right:0;top:${H * 0.12}px;text-align:center;font:900 92px/1 Lab;color:#6cff6a;-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.2 - 0.2 * backOut(range(t, cu + 0.2, cu + 0.55))})">8 MM<br><span style="font-size:58px;color:#fff">TO SPARE</span></div>` : '';
    return DAY({ gfx: g });
  } };
}
// half width of the narrowed tank (world): uN = 1 on the CPU copy of the squeeze
function narrowHalf(w) { const T = w.T; T.updateMatrixWorld(true); let mx = 0; const v = V();
  T.traverse(o => { if (!o.isMesh) return; const pa = o.geometry.attributes.position; const chas = /chassis/i.test(o.name);
    for (let i = 0; i < pa.count; i += 7) { v.fromBufferAttribute(pa, i); if (chas) { const ax = Math.abs(v.x), wz = 1 - THREE.MathUtils.smoothstep(v.z, 1.35, 1.55); if (ax > IN) v.x = Math.sign(v.x) * (IN + (ax - IN) * lerp(1, SQ, wz)); }
      v.applyMatrix4(o.matrixWorld); mx = Math.max(mx, Math.abs(v.z - T.position.z)); } });
  return mx; }
// 7 at the station they swapped it all back / thin tracks sink in mud
function s_back({ makeStage, W, H }) {
  const w = yard(makeStage); const w2 = yard(makeStage, { mud: true }); const p = crewman(w.scene, 'real_teen'); const hm = hammer(w.scene); const sp = SPARK(w.scene); const c = cam(W > H ? 40 : 48); const d = D(7), cu = d * 0.5;
  const U2 = w2.T.userData.U; U2.uN.value = 1; U2.uG.value = 1; const P = []; for (let i = 0; i < 10; i++) { const s = smokeSprite(0x4a3220); w2.scene.add(s); P.push(s); }
  p.root.position.set(1.0, 0, -w.half - 0.85); p.root.rotation.y = 0.75;
  const sh = { scene: w.scene, camera: c, update(t) {
    if (t < cu) { sh.scene = w.scene; const U = w.T.userData.U; U.uN.value = 1 - easeInOut(range(t, 0.1, cu - 0.1)); U.uG.value = 1 - easeInOut(range(t, 0.1, cu - 0.1));
      act(p, t, 'mt_strike', { from: 0.8 + 0.8 * (1 - Math.abs(((t * 1.1) % 2) - 1)), speed: 0 }); face(p, t, { brow: 0.5, jaw: 0.3 }, 4); const hp = holdHammer(hm, p); const ht = (t % 0.9) > 0.45 && (t % 0.9) < 0.6; sp.position.set(1.1, 0.5, -w.half + 0.15); sp.scale.setScalar(ht ? 1.1 : 0.001);
      const k = easeOut(range(t, 0, cu)); place(c, [lerp(5.5, 5.0, k), lerp(1.9, 2.1, k), -w.half - lerp(5.2, 4.6, k)], [0.4, 0.8, -w.half]); }
    else { sh.scene = w2.scene; const k = easeInOut(range(t, cu, d)); w2.T.position.y = -0.42 * k; w2.T.position.x = 0.4 * k; w2.T.rotation.z = -0.03 * k;
      P.forEach((s, i) => { const q = ((t - cu) * 1.4 + i / P.length) % 1; s.position.set(-3.2 + (i % 5) * 1.6, 0.1 + q * 0.8, -w2.half - 0.1 + (i < 5 ? 0 : w2.half * 2 + 0.2)); s.scale.setScalar(0.6 + q * 1.4); s.material.opacity = 0.55 * (1 - q); });
      const k2 = easeOut(range(t, cu, d)); place(c, [lerp(5.0, 4.4, k2), lerp(1.0, 0.9, k2), -w2.half - lerp(4.4, 3.9, k2)], [0, 0.6, -w2.half + 0.3]); }
    addShake(c, t, t > cu ? 1.8 : 1, 8);
    return DAY(t > cu ? { night: 0.15, exposure: 1.35 } : {});
  } };
  return sh;
}
// 8 loop: "And that is why," -> the hammer comes down on the pin again
function s_loop({ makeStage, W, H }) {
  const w = yard(makeStage); const p = crewman(w.scene); const hm = hammer(w.scene); const c = cam(W > H ? 40 : 48); const d = D(8);
  const ps = pinSpot(w); p.root.position.set(ps.x + 0.75, 0, ps.z - 0.85); p.root.rotation.y = -Math.PI * 0.82;
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 0.4 + t * 0.4, speed: 0 }); face(p, t, { brow: 0.5, jaw: 0.3 }, 5); holdHammer(hm, p);
    const k = easeInOut(range(t, 0, d)); place(c, [ps.x + lerp(3.8, 3.4, k), lerp(1.7, 1.6, k), ps.z - lerp(4.0, 3.6, k)], [ps.x, 0.9, ps.z]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_wide, s_numbers, s_tracks, s_wheels, s_thin, s_fit, s_back, s_loop];
const CUTS = [[1.25], [D(1) * 0.5], [D(2) * 0.5], [D(3) * 0.45], [], [D(5) * 0.5], [D(6) * 0.45], [D(7) * 0.5], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
