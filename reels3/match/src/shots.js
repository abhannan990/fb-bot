// "Why Matches Only Light on Their Own Box" — How It's Made (Factory Inside 3D). Look: dark warm macro world lit by the
// flames (amber/black), blue-violet x-ray chemistry, sepia 1880s factory, clean green factory today. Real man moved only by mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { match, matchbox, brickWall, grains, oldFactory, fumes, dipper, fire, glow, std } from './matchprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const WANT = { look: ['kimodo/mt_lookbox', 'quaternius/q_Idle_Loop'], sit: ['13_04'] };
await loadCast(['real_dad'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('nothing', 'l1', B(0) + 1.4), B(1) - 0.05, 'NOTHING', 96, 14],
  [Wd('half', 'l3', B(2) + 0.8), B(3) - 0.05, 'HALF + HALF', 84, 14],
  [Wd('potassium', 'l4', B(3) + 0.8), B(4) - 0.05, 'CHLORATE + SULFUR', 54, 14],
  [Wd('red', 'l5', B(4) + 1.0), B(5) - 0.05, 'RED PHOSPHORUS', 62, 14],
  [Wd('friction', 'l6', B(5) + 1.0), B(6) - 0.05, 'FRICTION = FIRE', 62, 14],
  [Wd('1844', 'l9', B(8) + 0.6), B(9) - 0.05, '1844', 110, 14],
  [Wd('half', 'l11', B(10) + 1.2), B(11) - 0.05, "IT'S HALF THE MATCH", 54, 56],
];
const DAD = () => makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3, lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const PL = (c, pos, look, f = 1) => { const L = V(...look), P = V(...pos).sub(L).multiplyScalar(f).add(L); place(c, [P.x, P.y, P.z], look); };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.0, col = 0xfff0e0) => { const l = new THREE.PointLight(col, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.35, h.y + 0.2, h.z + 0.8); }; };
const table = (scene, col = 0x3a2418) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), std(col, { roughness: 0.55 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; };
// dark macro stage: one warm key + amber rim, near-black world
function dark(makeStage, key = 1.4) { const s = makeStage({ shadowSize: 0.6, sunDir: [1.5, 3, 2], sun: key }); hideShadowFloor(s); skyTo(s, 0x050302, 0x0c0705, 0x1a0e08, 0x050302); s.environmentIntensity = 0.25; return s; }
function xrayStage(makeStage) { const s = makeStage({ shadowSize: 0.6 }); hideShadowFloor(s); skyTo(s, 0x05030f, 0x0c0828, 0x1a1050, 0x05030f); s.environmentIntensity = 0.3; return s; }
// sparks burst (glow points flying out)
function sparkBurst(scene, n = 30, col = 0xffc060) { const P = []; let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const g = glow(col, 0.004 + rnd() * 0.004); scene.add(g); P.push({ g, v: V(rnd() - 0.3, rnd() * 0.8 + 0.2, rnd() - 0.5).normalize().multiplyScalar(0.05 + rnd() * 0.12) }); }
  return (o, t, t0) => P.forEach(p => { const u = t - t0; p.g.visible = u > 0 && u < 0.6; p.g.position.copy(o).addScaledVector(p.v, u).add(V(0, -0.15 * u * u, 0)); p.g.material.opacity = Math.max(0, 1 - u / 0.6); }); }

// ============ 0: match scraped on a brick wall — nothing ============
function s_wall({ makeStage }) {
  const scene = dark(makeStage, 1.6); const wl = brickWall(0.6, 0.6); scene.add(wl);
  const m = match(1.6); scene.add(m); const sp = sparkBurst(scene, 6, 0xffe0b0);
  const lamp = new THREE.PointLight(0xffc890, 1.2, 1.5, 1.5); lamp.position.set(0.1, 0.1, 0.25); scene.add(lamp);
  const c = cam(30); const T = D(0);
  return { scene, camera: c, update(t) {
    const st = kf(t, [[0, 0], [0.35, 0], [0.75, 1], [1.0, 1], [1.35, 0.3], [1.7, 1.25]]);
    m.position.set(lerp(-0.05, 0.05, st % 1), lerp(0.04, -0.04, st % 1), 0.006); m.rotation.set(0, 0, -1.2); m.light(0); const hh = m.head.getWorldPosition(V()); sp(hh, t, 0.6);
    place(c, [hh.x * 0.5 + 0.05, hh.y * 0.5 + 0.03, lerp(0.2, 0.16, easeOut(t / T))], [hh.x * 0.7, hh.y * 0.7, 0]);
    return { bloom: 0.3, exposure: 1.1, dof: { focus: c.position.length(), aperture: 0.004, maxblur: 0.01 } };
  } };
}
// ============ 1: on its own box — whoosh, the flame bursts ============
function s_strike({ makeStage }) {
  const scene = dark(makeStage); table(scene);
  const bx = matchbox(2); bx.position.set(0, 0.012, 0); bx.rotation.y = 0.3; bx.open(0.3); scene.add(bx);
  const m = match(1.6); scene.add(m); const sp = sparkBurst(scene, 26);
  const c = cam(30); const T = D(1), hit = clamp(Wd('whoosh', 'l2', B(1) + 1.2) - B(1) - 0.05, 0.3, T - 0.4);
  return { scene, camera: c, update(t) {
    bx.updateMatrixWorld(true); const s0 = bx.localToWorld(V(-bx.Lx / 2, 0, bx.W / 2 + 0.003)), s1 = bx.localToWorld(V(bx.Lx / 2, 0, bx.W / 2 + 0.003));
    const u = easeIn(range(t, hit - 0.35, hit)); const pos = s0.clone().lerp(s1, u).add(V(0, t > hit ? easeOut(range(t, hit, hit + 0.5)) * 0.05 : 0, t > hit ? easeOut(range(t, hit, hit + 0.5)) * 0.03 : 0));
    m.position.copy(pos).add(V(0, -m.L * 0.9, 0)); m.rotation.set(0.3, 0, -0.2);
    m.light(easeOut(range(t, hit, hit + 0.18)) * (1 + 0.6 * Math.exp(-(t - hit) * 6) * (t > hit ? 1 : 0)), t); sp(m.head.getWorldPosition(V()), t, hit);
    { const hh = m.head.getWorldPosition(V()); place(c, [hh.x + 0.1, hh.y + 0.05, hh.z + lerp(0.26, 0.2, easeOut(t / T))], [hh.x * 0.6, hh.y * 0.7 + 0.01, hh.z * 0.6]); }
    if (t > hit) addShake(c, t, 1.5 * Math.exp(-(t - hit) * 8), 2);
    return { bloom: 0.55, exposure: 1.0, flash: t > hit && t < hit + 0.1 ? [255, 190, 90, 0.25] : null };
  } };
}
// ============ 2: half the fire isn't in the match — match and box slide apart, both glow ============
function s_split({ makeStage }) {
  const scene = dark(makeStage, 1.8); table(scene, 0x2a1a12);
  const bx = matchbox(2.4); bx.position.y = 0.015; scene.add(bx); const m = match(2.2); scene.add(m);
  const gA = glow(0xff6a3a, 0.08), gB = glow(0xffd84a, 0.08); scene.add(gA, gB);
  const c = cam(32); const T = D(2);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.2, 1.2));
    bx.position.x = lerp(0.0, 0.05, k); bx.rotation.y = lerp(0, -0.4, k);
    m.position.set(lerp(0.0, -0.05, k), 0.005, 0.04); m.rotation.set(-Math.PI / 2, 0, lerp(-1.2, -0.3, k));
    const pulse = 0.6 + 0.4 * Math.sin(t * 6); gA.position.copy(bx.position).add(V(0, 0.01, bx.W * 1.2)); gB.position.copy(m.head.getWorldPosition(V())); gA.material.opacity = gB.material.opacity = k * pulse;
    PL(c, [0, 0.16, 0.18], [0, 0.0, 0.02], lerp(2.3, 2.1, easeOut(t / T)));
    return { bloom: 0.5, exposure: 1.05 };
  } };
}
// ============ 3: x-ray of the head: chlorate (white) + sulfur (yellow) grains ============
function s_head({ makeStage }) {
  const scene = xrayStage(makeStage); const m = match(8, 0x7a6aff); scene.add(m); m.position.y = -0.36; m.rotation.z = 0.2;
  m.head.material.transparent = true; m.head.material.opacity = 0.25; m.head.material.depthWrite = false;
  const gw = grains(90, 0.016, 0xffffff, 3), gy = grains(80, 0.016, 0xffd84a, 7); scene.add(gw, gy);
  const c = cam(30); const T = D(3);
  return { scene, camera: c, update(t) {
    const hp = m.head.getWorldPosition(V()); gw.position.copy(hp); gy.position.copy(hp); gw.update(t, 0.0005); gy.update(t + 1, 0.0005);
    gw.visible = t > 0.4; gy.visible = t > 0.9; gy.scale.setScalar(easeOut(range(t, 0.9, 1.2))); gw.scale.setScalar(easeOut(range(t, 0.4, 0.7)));
    const k = easeInOut(t / T); place(c, [hp.x + lerp(0.12, 0.05, k), hp.y + 0.02, hp.z + lerp(0.2, 0.13, k)], [hp.x, hp.y, hp.z]);
    return { bloom: 0.6, exposure: 1.0 };
  } };
}
// ============ 4: x-ray of the box strip: red phosphorus + glass ============
function s_strip({ makeStage }) {
  const scene = xrayStage(makeStage); const bx = matchbox(6); bx.rotation.y = 0.5; scene.add(bx);
  const gr = grains(120, 0.02, 0xff3a2a, 11), gl = grains(40, 0.02, 0xbfe8ff, 13); scene.add(gr, gl);
  const c = cam(30); const T = D(4);
  return { scene, camera: c, update(t) {
    bx.updateMatrixWorld(true); const sp = bx.localToWorld(V(0, 0, bx.W / 2 + 0.004));
    gr.position.copy(sp); gl.position.copy(sp); gr.scale.set(3, 0.5, 0.3); gl.scale.set(3, 0.5, 0.3); gr.update(t, 0.0003); gl.update(t + 2, 0.0003);
    gr.visible = t > 0.5; gl.visible = t > 1.2;
    const k = easeInOut(t / T); place(c, [sp.x + lerp(0.25, 0.1, k), sp.y + 0.05, sp.z + lerp(0.25, 0.15, k)], [sp.x, sp.y, sp.z]);
    return { bloom: 0.55, exposure: 1.0 };
  } };
}
// ============ 5: friction macro — head drags across the strip, sparks, a flame is born ============
function s_friction({ makeStage }) {
  const scene = dark(makeStage, 1.2); table(scene);
  const bx = matchbox(4); bx.position.y = 0.024; scene.add(bx); const m = match(3); scene.add(m); const sp = sparkBurst(scene, 40);
  const c = cam(28); const T = D(5), hit = T * 0.55;
  return { scene, camera: c, update(t) {
    bx.updateMatrixWorld(true); const a = bx.localToWorld(V(-bx.Lx * 0.45, 0, bx.W / 2 + 0.004)), b = bx.localToWorld(V(bx.Lx * 0.45, 0, bx.W / 2 + 0.004));
    const u = easeInOut(range(t, 0.2, hit)); const hp = a.clone().lerp(b, u).add(V(0, 0, 0.002 + (t > hit ? easeOut(range(t, hit, hit + 0.5)) * 0.02 : 0)));
    m.rotation.set(-(Math.PI / 2 - 0.35), 0, 0); m.position.copy(hp).add(V(0, m.L * 0.3, m.L * 0.95));
    m.light(t > hit ? easeOut(range(t, hit, hit + 0.2)) : 0, t);
    if (t > hit - 0.3) sp(hp, t, hit - 0.25);
    const k = easeInOut(t / T); const hh = m.head.getWorldPosition(V()); place(c, [hh.x + 0.06, hh.y + lerp(0.1, 0.07, k), hh.z + lerp(0.2, 0.15, k)], [hh.x, hh.y, hh.z]);
    if (t > hit) addShake(c, t, 1.2 * Math.exp(-(t - hit) * 8), 4);
    return { bloom: 0.55, exposure: 1.0, dof: { focus: c.position.distanceTo(hp), aperture: 0.004, maxblur: 0.012 } };
  } };
}
// ============ 6: old matches — everything in the head, it lights on a rough stone (sepia) ============
function s_old({ makeStage }) {
  const scene = dark(makeStage, 1.6); const wl = brickWall(0.6, 0.6); scene.add(wl);
  const m = match(1.6, 0xe8e0c8); scene.add(m); const sp = sparkBurst(scene, 26);
  const c = cam(30); const T = D(6), hit = 0.55;
  return { scene, camera: c, update(t) {
    const u = easeIn(range(t, 0.1, hit)); m.position.set(lerp(-0.05, 0.03, u), lerp(0.03, -0.02, u) + (t > hit ? easeOut(range(t, hit, hit + 0.4)) * 0.03 : 0), 0.006 + (t > hit ? 0.02 : 0)); m.rotation.set(0, 0, -1.2);
    m.light(t > hit ? easeOut(range(t, hit, hit + 0.15)) : 0, t); const hh = m.head.getWorldPosition(V()); sp(hh, t, hit);
    place(c, [hh.x + 0.05, hh.y + 0.03, hh.z + lerp(0.2, 0.16, easeOut(t / T))], [hh.x - 0.01, hh.y + 0.012, hh.z]);
    return { bloom: 0.5, exposure: 1.1, grade: 'sepia' };
  } };
}
// ============ 7: 1880s match factory, fumes over the tables; a worker sits, worried (sepia) ============
function s_factory({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [2, 5, 3], sun: 0.8 }); hideShadowFloor(scene); skyTo(scene, 0x1a120c, 0x2a1e14, 0x3a2a1c, 0x1a120c); scene.environmentIntensity = 0.4;
  oldFactory(scene); const fu = fumes(scene, 50);
  const p = DAD(); scene.add(p.root); p.root.position.set(0.4, 0, -0.05); p.root.rotation.y = -0.5;
  const stool = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.45, 20), std(0x5a3a22)); stool.position.set(0.4, 0.225, 0.05); scene.add(stool);
  const key = faceKey(scene, p, 2.2, 0xffd8a8);
  const c = cam(32); const T = D(7);
  return { scene, camera: c, update(t) {
    fu(t); p.tick(t); p.setPose({ clip: CL.sit, from: 3.8, speed: 0.4, seat: { ref: 4.0, y: 0.5 }, neck: [0.2, 0, 0] });
    live(p, { worry: 0.8, brow: 0.4, smile: -0.3, look: [-0.3, -0.2] }, t, 2); key();
    const h = p.headPos(), k = easeInOut(t / T); place(c, [lerp(-1.2, -0.3, k), lerp(1.6, 1.3, k), lerp(2.6, 1.6, k)], [lerp(0, h.x, k), lerp(1.0, h.y - 0.1, k), lerp(-0.6, h.z, k)]);
    return { bloom: 0.35, exposure: 1.1, grade: 'sepia' };
  } };
}
// ============ 8: 1844 — the phosphorus moves to the box: the brown strip paints itself on ============
function s_1844({ makeStage }) {
  const scene = dark(makeStage, 1.8); table(scene, 0x4a3020);
  const bx = matchbox(3, false); bx.position.y = 0.018; bx.rotation.y = -0.5; scene.add(bx);
  const gl = glow(0xffb060, 0.05); scene.add(gl);
  const c = cam(30); const T = D(8);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.4, T - 0.6)); bx.rotation.y = -0.5 + t * 0.12; bx.strips.forEach(s => { s.scale.x = Math.max(0.001, k); s.visible = k > 0.01; });
    bx.updateMatrixWorld(true); gl.position.copy(bx.localToWorld(V(-bx.Lx / 2 + bx.Lx * k, 0, bx.W / 2 + 0.003))); gl.material.opacity = k < 1 ? 0.9 : 0;
    PL(c, [lerp(0.12, 0.03, easeInOut(t / T)), lerp(0.08, 0.03, easeInOut(t / T)), 0.22], [0, 0.018, 0.02], lerp(1.6, 1.2, easeOut(t / T)));
    return { bloom: 0.45, exposure: 1.05, grade: 'sepia' };
  } };
}
// ============ 9: today — the dipping machine (clean green factory) ============
function s_dip({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-2, 6, 3], sun: 2.0 }); hideShadowFloor(scene); skyTo(scene, 0xcfe8d8, 0xe8f4ec, 0xf8fcf8, 0xd8e4dc);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), std(0xd8dcd8)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const dp = dipper(); scene.add(dp);
  const c = cam(32); const T = D(9);
  return { scene, camera: c, update(t) {
    dp.update(t + 2);
    const k = easeInOut(t / T); PL(c, [lerp(-0.8, 0.6, k), lerp(1.4, 1.2, k), lerp(1.2, 1.0, k)], [lerp(-0.2, 0.3, k), 0.85, 0], 1.6);
    return { bloom: 0.25, exposure: 1.0 };
  } };
}
// ============ 10: he looks at the box in his hand, gets it, smiles (mocap) ============
function s_get({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [2, 5, 4], sun: 1.0 }); hideShadowFloor(scene); skyTo(scene, 0x1a120c, 0x3a2414, 0x5a3a20, 0x1a120c); scene.environmentIntensity = 0.5;
  const p = DAD(); scene.add(p.root);
  const bx = matchbox(1.6); p.B.LeftHand.add(bx); bx.scale.setScalar(1 / p.root.scale.x); bx.position.set(0, -0.07, 0.03);
  const key = faceKey(scene, p, 2.6, 0xffd8a8);
  const isK = CL.look.includes('kimodo');
  const c = cam(30); const T = D(10);
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.look, from: isK ? 0.3 : 0.5, speed: isK ? 0.9 : 0.4 });
    const smile = range(t, T * 0.5, T * 0.75);
    live(p, { brow: 0.4 + smile * 0.2, smile: smile * 0.9, look: [0.1, -0.5 + smile * 0.5] }, t, 4); key();
    const h = p.headPos(), k = easeOut(t / T); place(c, [h.x + 0.3, h.y - 0.15, h.z + lerp(1.3, 1.0, k)], [h.x, h.y - 0.22, h.z]);
    return { bloom: 0.35, exposure: 1.05, dof: { focus: c.position.distanceTo(h), aperture: 0.0012, maxblur: 0.006 } };
  } };
}
// ============ 11: one lit match burning down in the dark; question ============
function s_end({ makeStage }) {
  const scene = dark(makeStage, 0.6); table(scene, 0x1a100a);
  const m = match(2.4); m.rotation.z = 0.15; scene.add(m); const bx = matchbox(2); bx.position.set(0.05, 0.012, -0.02); bx.rotation.y = 0.6; scene.add(bx);
  const c = cam(30); const T = D(11);
  return { scene, camera: c, update(t) {
    m.position.set(0, 0.0, 0.02); m.light(1, t); m.burn(clamp(t / T));
    const k = easeInOut(t / T); PL(c, [lerp(0.1, 0.05, k), 0.1, lerp(0.22, 0.17, k)], [0, 0.11, 0], 1.7);
    return { bloom: 0.55, exposure: 1.0, dof: { focus: c.position.distanceTo(V(0, 0.11, 0)), aperture: 0.004, maxblur: 0.01 } };
  } };
}

const FN = [s_wall, s_strike, s_split, s_head, s_strip, s_friction, s_old, s_factory, s_1844, s_dip, s_get, s_end];
export const INCUTS = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: (INCUTS[i] || []).map(f => (b - a) * f) }));
