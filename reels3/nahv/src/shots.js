// "Why Tiger Tanks Had a Grenade Launcher on the Roof" - Military Short (19 Dec 2026), Zimmerit-winner shape.
// Nahverteidigungswaffe (Wikipedia): 26 mm close-defence launcher on the turret roof, 360 deg, fixed 50 deg, loaded from inside,
// from March 1944 (Panther, Panzer IV, Tiger I/II). Anti-personnel round: lands 7-10 m out, bursts 0.5-2 m up after 1 s; hatches shut first.
// Real Tiger model (Sketchfab CC-BY M1RON). Soviet riflemen = real MakeHuman people on Kimodo/library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, smoke, flare, glowTex, boom, sparkBurst, smokeSprite, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { sneak: K('sneak'), vb_duckrun: K('vb_duckrun'), st_peek: K('st_peek'), vb_dive: K('vb_dive'), st_duck: K('st_duck'), sit_shock: K('sit_shock'), ht_flinch: K('ht_flinch'), fb_creep: K('fb_creep') });
await preload(['tiger']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'TOO CLOSE FOR THE GUN', 40],
  [B(2) + 0.5, B(3) - 0.05, 'CLOSE-DEFENCE LAUNCHER', 38],
  [B(3) + 0.3, B(4) - 0.05, 'LOADED FROM INSIDE', 44],
  [B(4) + 0.2, B(5) - 0.05, 'TURNS 360\u00b0', 54],
  [B(5) + 0.4, B(6) - 0.05, 'BURSTS ~10 M AWAY', 44],
  [B(6) + 0.2, B(7) - 0.05, 'ALL HATCHES SHUT', 46],
  [B(7) + 0.2, B(8) - 0.05, 'SMOKE + FLARES', 50],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WHY THIS<br>ROOF GUN?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 72}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.3, bloom: 0.4, ...o });
// ---------- the GI ----------
function gi(scene, who = 'real_teen') {
  const p = makeReal({ who, height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#857a50'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true);
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };


// ---------- the field + the Tiger + the roof launcher ----------
function field(makeStage) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-4, 9, -6], sun: 1.8 });
  setSky(scene, 0x7c90a8, 0xa8b8c4, 0xd0d0c4, 0x5a5a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe0e2d4); h.groundColor.set(0x4a4636); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#5c5a3c', '#3a3826', { rep: 30, seed: 5 }); scene.fog = new THREE.Fog(0xc0c2b8, 30, 120);
  const T = model('tiger'); scene.add(T); T.updateMatrixWorld(true);
  const hm = new THREE.MeshStandardMaterial({ color: 0x34401f, roughness: 1 }); let s = 4; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 60; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + rn() * 1.4, 1), hm); const side = i % 2; b.position.set(side ? -30 + i * 1.2 : 26 + rn() * 3, 0.9 + rn() * 0.8, side ? -24 - rn() * 3 : -30 + i * 1.1); b.scale.y = 0.8 + rn() * 0.5; b.castShadow = true; scene.add(b); }
  // roof height map by raycasts straight down
  const rc = new THREE.Raycaster(); const roof = (x, z) => { rc.set(V(x, 10, z), V(0, -1, 0)); const h = rc.intersectObject(T, true)[0]; return h ? h.point.y : 0; };
  let top = { y: 0 }; for (let x = -2; x <= 1.6; x += 0.1) for (let z = -1.3; z <= 1.3; z += 0.1) { const y = roof(x, z); if (y > top.y) top = { x, y, z }; }   // cupola top
  const L = launcher(); const lx = top.x + 0.25, lz = -top.z * 0.6; L.position.set(lx, roof(lx, lz) - 0.02, lz); scene.add(L);
  return { scene, T, roof, top, L };
}
// launcher: round traversing base, armoured plug cap, short tube at 50 deg; L.userData.yaw turns it, muzzle() = world tip
function launcher() {
  const g = new THREE.Group(); const st = new THREE.MeshStandardMaterial({ color: 0x8a8c80, roughness: 0.75, metalness: 0.35, map: noiseTex('#8a8c80', '#5a5c52', { rep: 2, blobs: 500, seed: 9 }) });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.18, 0.08, 28), st); base.position.y = 0.04; g.add(base);
  const yaw = new THREE.Group(); yaw.position.y = 0.08; g.add(yaw);
  const blk = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.09, 0.11, 20), st); blk.position.y = 0.055; yaw.add(blk);
  const tubeP = new THREE.Group(); tubeP.position.set(0.02, 0.08, 0); tubeP.rotation.z = -(Math.PI / 2 - 50 * Math.PI / 180); yaw.add(tubeP);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.035, 0.26, 18, 1, true), st); tube.position.y = 0.13; tube.material.side = THREE.DoubleSide; tubeP.add(tube);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.032, 0.008, 8, 18), st); lip.rotation.x = Math.PI / 2; lip.position.y = 0.26; tubeP.add(lip);
  const glowM = new THREE.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0, toneMapped: false });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.012, 8, 48), glowM); ring.rotation.x = Math.PI / 2; ring.position.y = 0.03; g.add(ring);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData = { yaw, tubeP, glowM };
  g.muzzle = () => { g.updateMatrixWorld(true); return tubeP.localToWorld(V(0, 0.27, 0)); };
  g.dir = () => { g.updateMatrixWorld(true); return V(0, 1, 0).applyQuaternion(tubeP.getWorldQuaternion(new THREE.Quaternion())).normalize(); };
  return g;
}
// grenade on a ballistic arc from the muzzle: reaches ~9 m out, bursts 1.2 m above ground at tb; returns {set(t)}
function grenade(scene, w, { at = 0, yaw = 0, burstY = 1.2 } = {}) {
  const gm = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.08, 10), new THREE.MeshStandardMaterial({ color: 0x3a3a30, metalness: 0.5, roughness: 0.5 })); scene.add(gm);
  const tr = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffa040, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); scene.add(tr);
  const puff = smokeSprite(0xd8d4c8); scene.add(puff);
  w.L.userData.yaw.rotation.y = yaw; const m0 = w.L.muzzle(), d0 = w.L.dir(); const hd = V(d0.x, 0, d0.z).normalize();
  const v0h = 6.0, v0y = v0h * Math.tan(50 * Math.PI / 180); const g = 9.8;
  // time when y falls back to burstY
  const tb = (v0y + Math.sqrt(v0y * v0y + 2 * g * (m0.y - burstY))) / g;
  const pos = u => V(m0.x + hd.x * v0h * u, m0.y + v0y * u - 0.5 * g * u * u, m0.z + hd.z * v0h * u);
  const bp = pos(tb); const B = boom(scene, bp.clone().add(V(0, -1.0, 0)), 0.42, 7); const S = sparkBurst(scene, bp, V(0, 1, 0), { n: 80, len: 1.6, seed: 9 });
  return { tb, bp, hd, m0, set(t) { const u = t - at; const fly = u >= 0 && u < tb; gm.visible = tr.visible = fly;
    if (fly) { const p = pos(u); gm.position.copy(p); tr.position.copy(p); tr.scale.setScalar(0.9); gm.lookAt(pos(u + 0.01)); gm.rotateX(Math.PI / 2); }
    puff.visible = u >= 0 && u < 1.2; if (puff.visible) { puff.position.copy(m0).addScaledVector(d0, 0.1 + u * 0.5); puff.scale.setScalar(0.3 + u * 1.2); puff.material.opacity = 0.7 * (1 - u / 1.2); }
    B.set(u >= tb ? u - tb : -1); S.set(u >= tb ? u - tb : -1); } };
}
// Soviet rifleman crouched at ground point (x,z) facing the tank
function rifleman(scene, x, z, who = 'real_teen') { const p = gi(scene, who); p.root.position.set(x, 0, z); p.root.rotation.y = Math.atan2(-x, -z); return p; }
// hatch lids (cupola + loader): discs hinged on one edge; set(k) 0 open (upright) -> 1 shut
function hatches(scene, w) {
  const st = new THREE.MeshStandardMaterial({ color: 0x9a9a8e, roughness: 0.8, metalness: 0.3, map: noiseTex('#9a9a8e', '#6a6a60', { rep: 1, blobs: 400, seed: 4 }) }); const H = [];
  [[w.top.x, w.top.z, 0.29], [w.top.x + 1.15, -w.top.z * 0.9, 0.24]].forEach(([x, z, r]) => { const y = w.roof(x, z) + 0.01; const hinge = new THREE.Group(); hinge.position.set(x - r, y, z); scene.add(hinge);
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.035, 32), st); lid.position.x = r; lid.castShadow = true; hinge.add(lid); H.push(hinge); });
  return { set(k) { H.forEach((h, i) => { const kk = clamp(k * 1.25 - i * 0.25); h.rotation.z = (1 - easeIn(kk)) * 1.45; }); } };
}

// 0 hook: low on the turret roof, the launcher kicks and the grenade leaves; cut: it bursts over the field, a rifleman dives
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.3; const G = grenade(w.scene, w, { at: 0.3, yaw: 0.6 });
  const r = rifleman(w.scene, G.bp.x + 0.9, G.bp.z - 0.6);
  return { scene: w.scene, camera: c, update(t) {
    G.set(t); { const hit = 0.3 + G.tb; act(r, t, t < hit ? 'st_peek' : 'ht_flinch', { from: t < hit ? 1.0 + t * 0.3 : 0.2 + (t - hit) * 1.2, speed: 0 }); } face(r, t, { brow: 0.8, wide: 0.7, worry: 0.8, jaw: 0.4 }, 1);
    const m = w.L.position; if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [m.x - lerp(2.4, 1.6, k), m.y + lerp(0.7, 0.5, k), m.z + lerp(0.9, 0.6, k)], [m.x + 1.2, m.y + 0.3 + k * 0.9, m.z - 0.6]); }
    else { const k = easeOut(range(t, CU, d)); const b = G.bp, h = G.hd, P = V(h.z, 0, -h.x); const f = lerp(6.6, 7.0, k); place(c, [m.x + h.x * f - P.x * 2.6, 1.6, m.z + h.z * f - P.z * 2.6], [b.x, 0.9, b.z]); }
    addShake(c, t, t > 0.28 && t < 0.5 ? 9 : (t > 0.3 + G.tb && t < 0.6 + G.tb ? 8 : 2), 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 soldiers who crept close were safe from the big gun: two riflemen sneak in under the barrel; cut to one crouched by the tracks
function s_blind({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(1), cu = d * 0.5;
  const a = gi(w.scene), b = gi(w.scene, 'real_dad');
  return { scene: w.scene, camera: c, update(t) {
    a.root.position.set(5.2 - t * 0.9, 0, -3.6 + t * 0.55); a.root.rotation.y = -2.1; act(a, t, 'fb_creep', { from: 0.5 + t, speed: 0 }); face(a, t, { brow: 0.6, worry: 0.5 }, 2);
    b.root.position.set(6.4 - t * 0.8, 0, -2.2 + t * 0.3); b.root.rotation.y = -1.9; act(b, t, 'fb_creep', { from: 1.6 + t, speed: 0 }); face(b, t, { brow: 0.6, worry: 0.6 }, 3);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(9.5, 9.0, k), lerp(1.2, 1.3, k), lerp(-6.5, -6.0, k)], [3.5, 1.6, -1.5]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(6.9, 6.5, k), lerp(0.45, 0.5, k), lerp(-5.6, -5.2, k)], [3.0, 1.6, -1.8]); }
    addShake(c, t, 1.6, 2);
    return DAY();
  } };
}
// 2 from 1944 a tiny launcher on the turret roof: camera rises over the turret, the launcher ring glows
function s_roof({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 38 : 44); const d = D(2), cu = d * 0.5; const m = w.L.position;
  return { scene: w.scene, camera: c, update(t) {
    w.L.userData.glowM.opacity = 0.6 + 0.4 * Math.sin(t * 8);
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); place(c, [m.x - lerp(4.5, 3.2, k), m.y + lerp(-0.6, 1.4, k), m.z - lerp(4.2, 3.0, k)], [m.x, m.y + 0.1, m.z]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [m.x + lerp(0.9, 0.7, k), m.y + lerp(0.55, 0.45, k), m.z - lerp(0.9, 0.7, k)], [m.x, m.y + 0.12, m.z]); }
    addShake(c, t, 1, 3);
    return DAY();
  } };
}
// 3 loaded from inside, no hatch opened: X-ray turret, a glowing grenade slides up through the breech into the tube
function s_load({ makeStage, W, H }) {
  const w = field(makeStage); xray(w.T, 0x5ab8ff, 0.16, 0.04); const c = cam(W > H ? 38 : 44); const d = D(3), cu = d * 0.5; const m = w.L.position;
  const gr = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.16, 14), new THREE.MeshBasicMaterial({ color: 0xffb040, toneMapped: false })); w.scene.add(gr);
  const hand = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), new THREE.MeshBasicMaterial({ color: 0x9adfff, transparent: true, opacity: 0.6, toneMapped: false })); w.scene.add(hand);
  return { scene: w.scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.2, d - 0.4)); const p = V(m.x, m.y - 0.9 + k * 1.0, m.z); gr.position.copy(p); hand.position.copy(p).add(V(0, -0.1, 0)); hand.visible = k < 0.92;
    if (t < cu) { const kk = easeOut(range(t, 0, cu)); place(c, [m.x - lerp(1.7, 1.4, kk), m.y + lerp(0.0, 0.1, kk), m.z - lerp(1.7, 1.4, kk)], [m.x, m.y - 0.4, m.z]); }
    else { const kk = easeOut(range(t, cu, d)); place(c, [m.x + lerp(1.5, 1.2, kk), m.y + lerp(0.5, 0.4, kk), m.z - lerp(1.4, 1.1, kk)], [m.x, m.y - 0.15, m.z]); }
    addShake(c, t, 0.8, 4);
    return DAY({ exposure: 1.1 });
  } };
}
// 4 it turned all the way round: top-down orbit while the launcher spins 360
function s_turn({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 38 : 44); const d = D(4); const m = w.L.position;
  return { scene: w.scene, camera: c, update(t) {
    w.L.userData.yaw.rotation.y = easeInOut(range(t, 0.1, d - 0.2)) * Math.PI * 2; w.L.userData.glowM.opacity = 0.5;
    const a = lerp(-2.2, -1.2, easeInOut(range(t, 0, d))); place(c, [m.x + Math.cos(a) * 1.3, m.y + lerp(1.3, 1.0, range(t, 0, d)), m.z + Math.sin(a) * 1.3], [m.x, m.y + 0.1, m.z]);
    addShake(c, t, 0.8, 5);
    return DAY();
  } };
}
// 5 lands ~10 m out and bursts just above the ground: wide side view, the arc, the burst; cut low near the rifleman who ducks
function s_burst({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 48); const d = D(5), cu = d * 0.5; const G = grenade(w.scene, w, { at: 0.15, yaw: 1.2, burstY: 1.0 });
  const r = rifleman(w.scene, G.bp.x + 1.3, G.bp.z - 1.2, 'real_dad');
  const ringM = new THREE.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0.8, toneMapped: false }); const ring = new THREE.Mesh(new THREE.RingGeometry(9.0, 9.15, 96), ringM); ring.rotation.x = -Math.PI / 2; ring.position.set(w.L.position.x, 0.03, w.L.position.z); w.scene.add(ring);
  return { scene: w.scene, camera: c, update(t) {
    G.set(t); ringM.opacity = 0.7 * range(t, 0, 0.4);
    act(r, t, t < 0.15 + G.tb ? 'st_peek' : 'ht_flinch', { from: t < 0.15 + G.tb ? 1.0 + t * 0.3 : 0.2 + (t - 0.15 - G.tb) * 1.2, speed: 0 }); face(r, t, { brow: 0.8, wide: 0.6, worry: 0.8, jaw: 0.3 }, 4);
    const b = G.bp; if (t < cu) { const k = easeOut(range(t, 0, cu)); const h = G.hd, P = V(h.z, 0, -h.x), mm = G.m0.clone().addScaledVector(h, 5); place(c, [mm.x - P.x * lerp(23, 21, k), lerp(8.5, 7.5, k), mm.z - P.z * lerp(23, 21, k)], [mm.x, 1.2, mm.z]); }
    else { const k = easeOut(range(t, cu, d)); const rp = r.root.position, h = G.hd, P = V(h.z, 0, -h.x); place(c, [rp.x - P.x * lerp(4.0, 3.6, k) - h.x * 1.4, lerp(1.2, 1.1, k), rp.z - P.z * lerp(4.0, 3.6, k) - h.z * 1.4], [(rp.x * 4 + b.x) / 5, 0.85, (rp.z * 4 + b.z) / 5]); }
    addShake(c, t, t > 0.15 + G.tb && t < 0.5 + G.tb ? 8 : 1.4, 6);
    return DAY({ exposure: t > 0.15 + G.tb && t < 0.6 + G.tb ? 0.9 : 1.3 });
  } };
}
// 6 before firing, the crew shut every hatch: hatch lids slam down on the turret roof
function s_hatch({ makeStage, W, H }) {
  const w = field(makeStage); const Hh = hatches(w.scene, w); const c = cam(W > H ? 38 : 46); const d = D(6), cu = d * 0.5; const tp = w.top;
  return { scene: w.scene, camera: c, update(t) {
    Hh.set(range(t, 0.15, 1.1));
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [tp.x - lerp(2.4, 2.0, k), tp.y + lerp(0.9, 0.8, k), tp.z - lerp(2.3, 1.9, k)], [tp.x + 0.4, tp.y - 0.1, tp.z * 0.3]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [tp.x + lerp(2.6, 2.3, k), tp.y + lerp(1.4, 1.3, k), tp.z - lerp(1.7, 1.5, k)], [tp.x + 0.5, tp.y - 0.15, 0]); }
    addShake(c, t, t > 0.9 && t < 1.2 ? 5 : 1, 7);
    return DAY();
  } };
}
// 7 smoke and flares too: a smoke round blooms white around the tank, then a red flare climbs
function s_smoke({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 48); const d = D(7); const m0 = w.L.position.clone();
  const sm = smoke(w.scene, [0, 0.1, 0], { n: 18, r: 3.6, h: 1.0, size: 2.6, color: 0xd0cec8, op: 0.55, seed: 3 }); const fl = flare(w.scene, [m0.x, m0.y, m0.z], 0xff3a20, 2.6, 40);
  return { scene: w.scene, camera: c, update(t) {
    const k = easeOut(range(t, 0.1, 1.4)); sm.children.forEach(s => { s.material.opacity = 0.6 * k * (0.6 + 0.4 * s.userData.k); s.scale.setScalar((1.8 + 1.8 * k) * (0.7 + s.userData.k * 0.6)); s.position.copy(s.userData.base).add(V(0, k * 0.6, 0)); });
    const u = range(t, d * 0.3, d); fl.visible = u > 0; fl.position.set(m0.x + u * 2.0, m0.y + u * 7.5 - u * u * 2.0, m0.z - u * 1.5); fl.scale.setScalar(2.6 + 0.6 * Math.sin(t * 30)); if (fl.userData.light) { fl.userData.light.position.copy(fl.position); fl.userData.light.intensity = u > 0 ? 25 : 0; }
    const kk = easeOut(range(t, 0, d)); place(c, [lerp(-13, -12, kk), lerp(1.4, 1.6, kk), lerp(-12, -11, kk)], [m0.x, lerp(1.8, 3.6, range(t, d * 0.3, d)), m0.z]);
    addShake(c, t, 1.4, 8);
    return DAY();
  } };
}
// 8 loop: roof close-up, the launcher about to fire again
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(8); const m = w.L.position; w.L.userData.yaw.rotation.y = 0.6;
  return { scene: w.scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0, d)); place(c, [m.x - lerp(2.0, 1.6, k), m.y + lerp(0.45, 0.35, k), m.z - lerp(2.0, 1.6, k)], [m.x + 0.4, m.y + 0.35, m.z + 0.3]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_blind, s_roof, s_load, s_turn, s_burst, s_hatch, s_smoke, s_loop];
const CUTS = [[1.3], [D(1) * 0.5], [D(2) * 0.5], [D(3) * 0.5], [], [D(5) * 0.5], [D(6) * 0.5], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
