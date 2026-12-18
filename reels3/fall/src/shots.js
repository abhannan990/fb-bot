// "He Fell 18,000 Feet Without a Parachute and Lived" - Military Short (18 Dec 2026), rule 13 (one named real person).
// Nicholas Alkemade, RAF rear gunner, night of 24/25 March 1944. Look: blue night sky over Germany, a burning Lancaster
// (fire is the key light: orange on faces, blue moon rim), a REAL MakeHuman gunner in a leather flying helmet, free fall
// with rushing cloud streaks, a snowy pine forest that bends as he crashes through, the wreck with his burnt parachute.
// Motion: Kimodo mocap (fl_gunner / fl_freefall / fl_snowwake) + falling camera, in-shot cuts every ~1.2 s.
import * as THREE from 'three';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { flyingHelmet } from './pilotkit.js';
import { conformGear, skinBind } from './clipcheck.js';
import { nightSky, fire, lancaster, streaks, cloudWisps, pineForest, snowBurst, burntPack } from './fallkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { fl_gunner: K('fl_gunner'), fl_freefall: K('fl_freefall'), fl_snowwake: K('fl_snowwake'), scared: K('scared'), aw_paranoid: K('aw_paranoid'), fb_cramp: K('fb_cramp') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Math.min(1.4, D(0) * 0.55), B(1) - 0.05, 'HIS PARACHUTE', 46, 58],
  [B(1) + 0.9, B(2) - 0.05, 'NICHOLAS ALKEMADE', 44],
  [B(6) + 0.8, B(7) - 0.05, '0 BROKEN BONES', 60],
  [B(8) + 1.2, B(9) - 0.05, 'RIPCORD STILL PACKED', 42],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'NO PARACHUTE?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 70 : 84}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a.replace(' ', '<br>')}</div>`;
const BIG = (W, H, t, txt, col = '#fff', top = 0.1) => `<div style="position:absolute;left:0;right:0;top:${H * top}px;text-align:center;font:900 ${W > H ? 64 : 92}px/1 Lab;color:${col};-webkit-text-stroke:5px #000;paint-order:stroke fill;transform:scale(${1.18 - 0.18 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
const STAMP = (W, H, t, txt, col = '#ff3b30', top = 0.14) => `<div style="position:absolute;left:50%;top:${H * top}px;transform:translateX(-50%) rotate(-8deg) scale(${1.6 - 0.6 * backOut(range(t, 0, 0.22), 2)});font:900 ${W > H ? 70 : 104}px/1 Lab;color:${col};border:10px solid ${col};border-radius:16px;padding:10px 28px;opacity:${clamp(t / 0.1)};background:rgba(0,0,0,.25)">${txt}</div>`;
const NIGHT = (o = {}) => ({ exposure: 2.0, bloom: 0.7, ...o });

// ---------- the gunner ----------
function gunner(scene) {
  const p = makeReal({ who: 'real_teen', height: 1.78, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (/shoe|boot/i.test(m.name + ' ' + (m.material?.name || ''))) m.visible = false; });
  p.meshes.forEach(m => { if (m.material && /suit|shirt|jacket|pants|trous|sweater/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0x3a4258); m.material.roughness = 0.9; } });   // RAF blue-grey battledress
  flyingHelmet(p); { const clr = o => o.userData.conform ? 0.0045 : null; conformGear(p.root, clr); conformGear(p.root, clr); }   /* helmet piping/straps rest ON the skin (scarf-reel fit) */
  { /* 18 Dec: bind the leather shell + its piping to the skin's own bones, so the nape/jaw never bend through the rim */
    let body = null; p.root.traverse(o => { if (o.isSkinnedMesh && /\.body$/.test(o.material?.name || '')) body = o; });
    const gear = []; p.B.Head.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o.userData.conform && o.geometry.type !== 'SphereGeometry') gear.push(o); });
    if (body) { p.root.updateMatrixWorld(true); gear.forEach(o => skinBind(o, body)); } }
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }

// ---------- world A: inside the burning rear turret (perspex dome, frame, twin guns, fire behind him) ----------
function turret(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 6, 5], sun: 1.0 }); nightSky(scene);
  const p = gunner(scene); p.root.position.set(0, 0, 0);
  const frameM = new THREE.MeshStandardMaterial({ color: 0x2a2e33, metalness: 0.7, roughness: 0.4 });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.95, 40, 24, 0, Math.PI * 2, 0, Math.PI * 0.62), new THREE.MeshPhysicalMaterial({ color: 0xcfe0f0, transparent: true, opacity: 0.16, roughness: 0.04, side: THREE.DoubleSide, depthWrite: false }));
  dome.position.set(0, 1.0, 0.05); dome.rotation.x = -0.15; dome.visible = false; scene.add(dome);
  const guns = new THREE.Group(); for (const x of [-0.16, -0.06, 0.06, 0.16]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.016, 0.9, 10), frameM); b.rotation.x = Math.PI / 2; b.position.set(x, 1.2, 0.75); guns.add(b); } scene.add(guns);
  const back = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 1.6, 24, 1, true, Math.PI * 0.6, Math.PI * 0.8), new THREE.MeshStandardMaterial({ color: 0x15171a, side: THREE.DoubleSide, roughness: 0.8 })); back.position.set(0, 1.0, -0.4); scene.add(back);
  const F1 = fire(18, { size: 0.75, spread: 0.7, rise: 1.0, smoke: 10, light: 9, seed: 3 }); F1.position.set(0.5, 1.05, -0.3); scene.add(F1);
  const F2 = fire(10, { size: 0.35, spread: 0.4, rise: 0.8, smoke: 4, light: 3, seed: 8 }); F2.position.set(-0.55, 0.95, -0.35); scene.add(F2);
  const pack = burntPack(); pack.position.set(0.55, 0.9, 0.15); pack.rotation.set(0.2, -0.9, 0.1); scene.add(pack);
  const F3 = fire(14, { size: 0.22, spread: 0.22, rise: 0.5, smoke: 5, light: 2.5, seed: 13 }); F3.position.set(0.55, 0.98, 0.17); scene.add(F3);
  const moonRim = new THREE.PointLight(0x9ab4ff, 1.2, 4, 1.5); moonRim.position.set(-0.8, 1.9, 1.4); scene.add(moonRim);
  return { scene, p, F1, F2, F3, pack, guns };
}
// camera in front of his face whatever way the mocap turns him (chest forward, flattened)
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const rig = (w, h) => { w.F1.position.set(h.x + 0.22, h.y - 0.25, h.z - 0.7); w.F2.position.set(h.x + 0.5, h.y - 0.35, h.z - 0.85); w.pack.position.set(h.x + 0.55, h.y - 0.6, h.z + 0.15); w.F3.position.set(h.x + 0.55, h.y - 0.5, h.z + 0.17); };
// ---------- world B: open night sky with the Lancaster ----------
function sky(makeStage) {
  const scene = makeStage({ shadowSize: 30, sunDir: [-4, 9, 6], sun: 1.0 }); nightSky(scene);
  const L = lancaster(); scene.add(L);
  const fires = [[-4.5, -0.1, 1.5], [0, 0.6, -3.5], [0, 0.4, -9.5]].map(([x, y, z], i) => { const f = fire(24, { size: 3.6, spread: 2.2, rise: 5, smoke: 14, light: 40, seed: 4 + i }); f.position.set(x, y, z); L.add(f); return f; });
  return { scene, L, fires };
}
const flyL = (w, t, sp = 1) => { w.L.spin && w.L.spin(t * 3); w.L.rotation.set(-0.05 + Math.sin(t * 0.7) * 0.03, 0, 0.12 + Math.sin(t * 0.9) * 0.05); w.fires.forEach(f => f.set(t, V(0, 0.6, -6))); };

// 0 hook: the gunner's face lit by the fire behind him; cut: the burning parachute pack in his reach
function s_hook({ makeStage, W, H }) {
  const w = turret(makeStage); const c = cam(30); const d = D(0), cut = Math.min(1.4, d * 0.55);
  return { scene: w.scene, camera: c, update(t) {
    w.F1.set(t); w.F2.set(t + 1); w.F3.set(t + 2); w.pack.embers(t);
    act(w.p, t, 'fl_gunner', { from: 0.4, speed: 0.9, pitch: 0.55 }); face(w.p, t, { brow: 0.5, wide: 0.6, jaw: 0.25 + 0.1 * Math.sin(t * 5), worry: 0.6 }, 1);
    const h = w.p.headPos(); rig(w, h);
    if (t < cut) { const k = easeOut(range(t, 0, cut)); faceCam(c, w.p, h, lerp(1.0, 0.72, k), -0.28, -0.14, -0.04); }
    else { const k = easeOut(range(t, cut, d)); const pp = w.pack.position; place(c, [pp.x + lerp(0.85, 0.65, k), pp.y + 0.3, pp.z + lerp(0.95, 0.75, k)], [pp.x - 0.1, pp.y + 0.1, pp.z]); }
    addShake(c, t, 2.2, 1);
    return NIGHT({ gfx: HOOK(W, H, t), dof: { focus: t < cut ? 0.7 : 0.5, aperture: 0.0015, maxblur: 0.004 } });
  } };
}
// 1 March 1944, burning Lancaster: wide orbit, flames streaming off the wing; name tag on the cut to his face
function s_plane({ makeStage, W, H }) {
  const w = sky(makeStage); const c = cam(W > H ? 40 : 52); const d = D(1), cut = d * 0.62;
  const T = turret(makeStage);   // second set for the face cut lives in its own scene
  let first = true;
  return { scene: w.scene, camera: c, update(t) {
    if (t < cut) { flyL(w, t); const c1 = 1.5, c2 = 2.7;
      if (t < c1) { const k = easeInOut(range(t, 0, c1)); const a = lerp(-0.9, -0.6, k); place(c, [Math.sin(a) * 34, lerp(-6, -3, k), Math.cos(a) * 34 - 4], [0, 0, -2]); }
      else if (t < c2) { const k = easeOut(range(t, c1, c2)); place(c, [lerp(-12, -10.5, k), 2.2, lerp(7, 6, k)], [-4.5, 0.3, 1.5]); }       // flames streaming off the wing engine
      else { const k = easeOut(range(t, c2, cut)); place(c, [lerp(2.5, 1.8, k), -1.6, lerp(-19, -17, k)], [0, 0.3, -11.7]); }             // the tail turret, where he sits
      addShake(c, t, 1, 2); this.scene = w.scene; return NIGHT({ bloom: 0.9 }); }
    T.F1.set(t); T.F2.set(t + 1); T.F3.set(t + 2); T.pack.embers(t); act(T.p, t, 'fl_gunner', { from: 1.6, speed: 0.9 }); face(T.p, t, { brow: 0.3, wide: 0.4, worry: 0.5 }, 2);
    const h = T.p.headPos(), k = easeOut(range(t, cut, d)); rig(T, h); faceCam(c, T.p, h, lerp(0.8, 0.62, k), 0.35, 0.02); addShake(c, t, 1.6, 3);
    this.scene = T.scene; return NIGHT({ dof: { focus: 0.75, aperture: 0.0015, maxblur: 0.004 } });
  } };
}
// 2 18,000 feet - burn or fall: camera drops below the bomber, the black drop under it; altitude counter
function s_alt({ makeStage, W, H }) {
  const w = sky(makeStage); const c = cam(W > H ? 46 : 58); const d = D(2);
  return { scene: w.scene, camera: c, update(t) {
    flyL(w, t + 3); const k = easeInOut(range(t, 0, d)); place(c, [lerp(10, 6, k), lerp(-4, -16, k), lerp(14, 8, k)], [0, lerp(-1, 3, k), -3]); addShake(c, t, 1, 4);
    return NIGHT({ gfx: BIG(W, H, t, '18,000 FT', '#ffd84a', 0.09), bloom: 0.9 });
  } };
}
// 3 he falls at 200 km/h: the falling man tumbling, streaks rushing up, speed counter
function fallWorld(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 7, 5], sun: 1.2 }); nightSky(scene);
  const p = gunner(scene); const S = streaks(220); scene.add(S);
  const glow = new THREE.PointLight(0xff9a50, 2.5, 5, 1.6); scene.add(glow);   // last glow of the burning plane above
  return { scene, p, S, glow };
}
function s_fall({ makeStage, W, H }) {
  const w = fallWorld(makeStage); const c = cam(W > H ? 40 : 50); const d = D(3), cut = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    act(w.p, t, 'fl_freefall', { from: 0.3, speed: 1 }); face(w.p, t, { brow: 0.6, wide: 0.8, jaw: 0.55, worry: 0.7 }, 3);
    w.p.root.position.set(0, 0, 0); w.p.root.rotation.set(0.9 + Math.sin(t * 1.3) * 0.25, t * 0.9, Math.sin(t * 0.8) * 0.3);
    const h = w.p.headPos(), ctr = h.clone().multiplyScalar(0.55); w.S.set(t, ctr, 46); w.glow.position.set(ctr.x + 0.5, ctr.y + 3, ctr.z + 0.8); w.glow.intensity = 2.5 * (1 - range(t, 0, d) * 0.6);
    const first = t < cut, k = easeOut(range(first ? t : t - cut, 0, first ? cut : d - cut));
    if (first) place(c, [ctr.x + lerp(3.0, 2.4, k), ctr.y - lerp(1.6, 1.2, k), ctr.z + 1.6], ctr); else place(c, [ctr.x - 1.2, ctr.y - lerp(2.6, 2.0, k), ctr.z + 1.0], ctr);
    addShake(c, t, 3, 5); const kmh = Math.round(lerp(120, 200, easeOut(range(t, 0, d * 0.8))));
    return NIGHT({ gfx: BIG(W, H, t, `${kmh} KM/H`, '#fff', 0.09), exposure: 2.3 });
  } };
}
// 4 pine branches bend and slow him: falling through the hero tree, branches whip, needles + snow fly
function forest(makeStage) {
  const scene = makeStage({ shadowSize: 14, sunDir: [-4, 10, 6], sun: 1.6 }); nightSky(scene, { stars: true });
  scene.fog = new THREE.FogExp2(0x1a2640, 0.03);
  const P = pineForest({ n: 110 }); scene.add(P); const p = gunner(scene); const SB = snowBurst(80); scene.add(SB);
  const moonFill = new THREE.PointLight(0xb8ccff, 2.2, 18, 1.4); moonFill.position.set(-3, 9, 5); scene.add(moonFill);
  return { scene, P, p, SB };
}
function s_pines({ makeStage, W, H }) {
  const w = forest(makeStage); const c = cam(W > H ? 42 : 54); const d = D(4), cut = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    const tr = w.P.hero.position, y = lerp(13, 1.4, easeIn(range(t, 0, d)) * 0.4 + range(t, 0, d) * 0.6);
    act(w.p, t, 'fl_freefall', { from: 1.2, speed: 0.8 }); face(w.p, t, { brow: 0.6, wide: 0.9, jaw: 0.6 }, 4);
    w.p.root.position.set(tr.x + 0.5, y, tr.z + 0.2); w.p.root.rotation.set(Math.PI * 0.45, t * 0.6, 0.2); w.P.bend(t, V(0, y + 0.6, 0));
    w.SB.position.set(tr.x + 0.5, y + 0.6, tr.z + 0.2); w.SB.set((t * 1.7) % 0.9);
    if (t < cut) place(c, [tr.x + 4.5, y + 1.2, tr.z + 4.5], [tr.x + 0.5, y + 0.4, tr.z]); else place(c, [tr.x + 0.4, y - 3.5, tr.z + 2.2], [tr.x + 0.5, y + 0.6, tr.z + 0.2]);
    addShake(c, t, 3.5, 6);
    return NIGHT({ exposure: 1.9, bloom: 0.5 });
  } };
}
// 5 deep snow caught him: impact, white burst, the crater
function s_snow({ makeStage, W, H }) {
  const w = forest(makeStage); const c = cam(W > H ? 40 : 50); const d = D(5), hit = 0.45;
  return { scene: w.scene, camera: c, update(t) {
    const tr = w.P.hero.position, base = V(tr.x + 1.4, 0, tr.z + 1.0); const y = t < hit ? lerp(3.2, 0.25, range(t, 0, hit)) : 0.22;
    act(w.p, t, 'fl_freefall', { from: 2.2, speed: t < hit ? 1 : 0.1 }); face(w.p, t, { brow: 0.3, wide: t < hit ? 0.8 : 0.1, blink: t < hit ? 0 : 1 }, 5);
    w.p.root.position.set(base.x, y - 0.06, base.z); w.p.root.rotation.set(0, 0.4, 0);
    w.SB.position.copy(base); w.SB.set(t - hit);
    const k = easeOut(range(t, 0, d)); place(c, [base.x + lerp(1.5, 1.9, k), lerp(0.8, 1.3, k), base.z + lerp(1.4, 1.7, k)], [base.x, 0.2, base.z]);
    addShake(c, t, 1 + (t > hit && t < hit + 0.3 ? 9 : 0), 7);
    return NIGHT({ exposure: 1.9, bloom: 0.6 });
  } };
}
// 6 woke up: twisted knee, not one broken bone - he sits up in the snow (fl_snowwake), knee tag
function s_wake({ makeStage, W, H }) {
  const w = forest(makeStage); const c = cam(W > H ? 34 : 44); const d = D(6);
  return { scene: w.scene, camera: c, update(t) {
    const tr = w.P.hero.position, base = V(tr.x + 1.4, 0.05, tr.z + 1.0); w.SB.visible = false;
    act(w.p, t, 'fb_cramp', { from: 4.6, speed: 0.45 });   /* on the snow holding his twisted leg (fl_snowwake kept its hands on the helmet = clipping) */ face(w.p, t, { brow: 0.2, wide: 0.3 * range(t, 0.6, 1.0), worry: 0.6 }, 6);
    w.p.root.position.copy(base); w.p.root.rotation.set(0, 1.0, 0);
    const cut = d * 0.45; if (t < cut) { const k = easeInOut(range(t, 0, cut)); place(c, [base.x + lerp(2.6, 2.2, k), lerp(1.6, 1.3, k), base.z + lerp(2.6, 2.2, k)], [base.x, 0.5, base.z]); }
    else { const h = w.p.headPos(), k = easeOut(range(t, cut, d)); place(c, [h.x + lerp(1.3, 1.05, k), h.y + lerp(1.5, 1.2, k), h.z + lerp(0.9, 0.7, k)], [h.x - 0.1, h.y - 0.25, h.z]); }
    addShake(c, t, 1, 8);
    return NIGHT({ exposure: 2.0, bloom: 0.5 });
  } };
}
// 7 the Germans called him a liar, a spy: harsh lamp interrogation close-up, red SPY? stamp
function s_liar({ makeStage, W, H }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [0, 6, 2], sun: 0.4 }); nightSky(scene, { stars: false });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x0a0a0c); u.mid.value.set(0x111114); u.horizon.value.set(0x18181c);
  const p = gunner(scene); const lamp = new THREE.SpotLight(0xfff0d0, 30, 6, 0.45, 0.4, 1.4); lamp.position.set(0.3, 2.4, 1.0); lamp.target = p.root; scene.add(lamp, lamp.target);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff6e0 })); bulb.position.copy(lamp.position); scene.add(bulb);
  const officer = makeReal({ who: 'real_dad', height: 1.84, idle: [0.2, 0.3] }); officer.meshes.forEach(m => { if (m.material && /suit|shirt|jacket|pants|trous|sweater/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0x4a4f48); } });
  officer.root.position.set(0.15, 0, 1.15); officer.root.rotation.y = Math.PI; scene.add(officer.root);
  const c = cam(30); const d = D(7), cut = d * 0.45;
  return { scene, camera: c, update(t) {
    act(p, t, 'aw_paranoid', { from: 0.5, speed: 0.8 }); face(p, t, { brow: -0.2, worry: 0.7, wide: 0.3 }, 7);
    officer.tick(t); officer.useClip(null); officer.setPose({ spine: [0.1, 0, 0], head: [0.1, 0, 0] });
    const h = p.headPos(), k = easeOut(range(t < cut ? t : t - cut, 0, t < cut ? cut : d - cut));
    if (t < cut) place(c, [h.x - 0.35, h.y + 0.08, h.z + lerp(1.9, 1.6, k)], [h.x, h.y - 0.1, h.z]); else faceCam(c, p, h, lerp(0.8, 0.65, k), 0.12, -0.06, -0.1);
    addShake(c, t, 1, 9);
    return NIGHT({ exposure: 1.7, gfx: t > cut ? STAMP(W, H, t - cut, 'SPY?') : '', dof: { focus: t < cut ? 1.7 : 0.65, aperture: 0.0015, maxblur: 0.004 } });
  } };
}
// 8 then they found it in the wreck: burning Lancaster wreck in the snow, macro on the charred pack, PROOF stamp
function s_proof({ makeStage, W, H }) {
  const w = forest(makeStage); w.p.root.visible = false; w.SB.visible = false;
  const L = lancaster(); L.scale.setScalar(0.6); L.position.set(-6, 0.4, -8); L.rotation.set(0.12, 0.7, -0.35); w.scene.add(L);
  const fires = [[-6, 1, -8], [-9, 0.8, -6], [-4, 0.6, -10]].map(([x, y, z], i) => { const f = fire(16, { size: 1.4, spread: 1.4, rise: 2.2, smoke: 10, light: 12, seed: 20 + i }); f.position.set(x, y, z); w.scene.add(f); return f; });
  const pack = burntPack(); pack.position.set(-2.2, 0.12, -3.4); pack.rotation.set(-0.35, 0.5, 0.05); w.scene.add(pack);
  w.P.trees.forEach(tr => { if (tr !== w.P.hero && (tr.position.distanceTo(V(-2.2, 0, -3.4)) < 4 || tr.position.distanceTo(V(1, 0, 0)) < 4.5 || tr.position.distanceTo(V(-6, 0, -8)) < 4)) tr.visible = false; }); w.P.hero.visible = false;
  const pf = fire(10, { size: 0.3, spread: 0.25, rise: 0.4, smoke: 4, light: 3, seed: 31 }); pf.position.set(-2.2, 0.3, -3.4); w.scene.add(pf); pack.position.y = 0.3;
  const c = cam(W > H ? 36 : 46); const d = D(8), cut = d * 0.42;
  return { scene: w.scene, camera: c, update(t) {
    fires.forEach((f, i) => f.set(t + i)); pf.set(t); pack.embers(t); const pp = pack.position;
    if (t < cut) { const k = easeInOut(range(t, 0, cut)); place(c, [lerp(4, 2.5, k), lerp(2.4, 1.6, k), lerp(4, 2.5, k)], [-5, 1, -7]); }
    else { const k = easeOut(range(t, cut, d)); place(c, [pp.x + lerp(1.1, 0.85, k), pp.y + lerp(0.7, 0.5, k), pp.z + lerp(1.1, 0.85, k)], [pp.x, pp.y + 0.05, pp.z]); }
    addShake(c, t, 1.2, 10);
    return NIGHT({ exposure: 1.9, bloom: 0.8, gfx: t > d - 1.0 ? STAMP(W, H, t - (d - 1.0), 'PROOF', '#7dffa0', 0.4) : '', dof: t > cut ? { focus: 1.3, aperture: 0.006, maxblur: 0.018 } : undefined });
  } };
}
// 9 loop: "Because that night," -> back into the burning turret, ending on the hook's opening framing
function s_loop({ makeStage, W, H }) {
  const w = turret(makeStage); const c = cam(30); const d = D(9);
  return { scene: w.scene, camera: c, update(t) {
    w.F1.set(t + 5); w.F2.set(t + 6); w.F3.set(t + 7); w.pack.embers(t);
    act(w.p, t, 'fl_gunner', { from: Math.max(0, 0.4 - d + t), speed: 0.9, pitch: 0.55 }); face(w.p, t, { brow: 0.5, wide: 0.6, worry: 0.6 }, 1);
    const h = w.p.headPos(), k = easeInOut(range(t, 0, d)); rig(w, h); faceCam(c, w.p, h, lerp(1.25, 1.0, k), -0.28, -0.14, -0.04); addShake(c, t, 2.2, 1);
    return NIGHT({ dof: { focus: lerp(1.6, 0.95, k), aperture: 0.0015, maxblur: 0.004 } });
  } };
}

const BUILD = [s_hook, s_plane, s_alt, s_fall, s_pines, s_snow, s_wake, s_liar, s_proof, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
