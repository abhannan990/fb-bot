// "Why You Have to SNAP a Glow Stick" — three.js reel (night campsite + neon x-ray + glass-vial factory)
// Look for this reel: DARK night scenes lit only by neon glow (green/pink/blue), black x-ray world, hot flame factory, cold freezer.
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { conveyor } from './cherryprops.js';
import { glowStick, battery, flame, freezer, molBall, stars, NEON, steelM } from './glowprops.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('battery@l2', 1, 0.2), BEATS[2][0] - 0.05, 'NO BATTERY?!', 70],
  [A('glass@l3', 2, 0.4), BEATS[3][0] - 0.05, 'GLASS TUBE', 76],
  [A('one@l4', 3, 0.25), A('another@l4', 3, 0.6) - 0.05, 'CHEMICAL 1', 70],
  [A('another@l4', 3, 0.6), BEATS[4][0] - 0.05, 'CHEMICAL 2 + DYE', 56],
  [A('flame@l5', 4, 0.7), BEATS[5][0] - 0.05, 'SEALED BY FIRE', 58],
  [A('mix@l7', 6, 0.7), BEATS[7][0] - 0.05, 'MIX!', 110],
  [A('chemiluminescence@l9', 8, 0.6), BEATS[9][0] - 0.05, 'CHEMILUMINESCENCE', 44],
  [A('freezer@l10', 9, 0.6), BEATS[10][0] - 0.05, 'FREEZER TRICK', 64],
  [A('longer@l11', 10, 0.6), BEATS[11][0] - 0.05, 'GLOWS LONGER', 64],
];
export const BOY = { kind: 'boy', skin: SKIN.tan, hair: 0x5a3418, hairStyle: 'tousled', shirt: 0x1d2a52, trim: 0x39ff6a, pants: 0x222833, shoes: 0xffffff, eyes: 0x3a6a3a };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
// night: dim every stage light, deep blue sky
function night(scene, amt = 0.18) {
  skyCols(scene, 0x01020a, 0x050a24, 0x0e1a44, 0x05070f);
  scene.environmentIntensity = amt; scene.traverse(o => { if (o.isHemisphereLight) o.intensity = 0.75 * amt; if (o.isDirectionalLight) o.intensity *= amt * 0.6; });
}
const VOID = s => { skyCols(s, 0x000000, 0x02020a, 0x060818, 0x000000); s.environmentIntensity = 0.25; };
const HOT = s => skyCols(s, 0x2a0a02, 0x6a2a0a, 0xd8803a, 0x3a1a0a);
const ICE = s => skyCols(s, 0x0b3a6a, 0x1f78c0, 0x9fe0ff, 0xd8f4ff);
const DAWN = s => skyCols(s, 0x3a5aa8, 0xff9a6a, 0xffd8a0, 0x7a5a48);
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.8 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }
function holdAt(p, side, tgt, pole) { const hp = p.headPos(); ikArm(p, side, tgt, pole || hp.clone().add(V(side === 'r' ? -0.5 : 0.5, -0.6, 0)), V(0, 1, 0.3), 0.3 * 0.72, 0.335 * 0.72); }
function campsite(scene) {
  night(scene); floor(scene, 0x0e2a18);
  scene.add(stars(260, 9, 5));
  const tent = new THREE.Mesh(new THREE.ConeGeometry(0.9, 1.1, 4), new THREE.MeshStandardMaterial({ color: 0xd8641a, roughness: 0.7 })); tent.position.set(-1.1, 0.55, -1.6); tent.rotation.y = 0.5; scene.add(tent);
  const moon = glow(0xdfe8ff, 0.9); moon.position.set(2.5, 4.5, -6); scene.add(moon);
}
// boy holding a stick in both hands at chest height; bend 0..1 makes it bow
function holdStick(b, st, bend = 0, lift = 0) {
  b.root.updateMatrixWorld(true);
  const hp = b.headPos(), c = hp.clone().add(V(0, -0.28 + lift, 0.2));
  holdAt(b, 'l', c.clone().add(V(st.L * 0.45, -bend * 0.02, 0)));
  holdAt(b, 'r', c.clone().add(V(-st.L * 0.45, -bend * 0.02, 0)));
  st.position.copy(c); st.rotation.set(0, 0, Math.PI / 2); st.halves.forEach((h, i) => { h.rotation.z = (i ? -1 : 1) * bend * 0.3; });
  return c;
}

// ============ 0: night: the boy bends the stick — CRACK — green light floods his face ============
function s_snap({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); campsite(scene);
  const b = makePerson(BOY); scene.add(b.root);
  const st = glowStick(1.6, NEON.green); scene.add(st);
  const fill = new THREE.PointLight(0x6a8aff, 0.4, 3); fill.position.set(0.5, 1.5, 1); scene.add(fill);
  const snap = W('crack@l1', 0, 0.45);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const bend = t < snap ? easeIn(range(t, 0.1, snap)) : 1 - easeOut(range(t, snap, snap + 0.25)) * 0.7;
    const on = easeOut(range(t, snap + 0.05, snap + 0.5));
    relax(b, t, { neck: [0.2 - on * 0.15, 0, 0], spine: [0.04, 0, 0] });
    b.setHand('l', 'fist'); b.setHand('r', 'fist');
    holdStick(b, st, bend, on * 0.06); st.glow(on); st.crack(t > snap ? 1 : 0);
    b.setFace({ puff: bend * 0.5 * (t < snap ? 1 : 0), brow: t < snap ? -0.4 * bend : 0.8 * on, wide: on, smile: on * 0.9, look: [0, -0.5 + on * 0.3], blink: blinkAt(t, [snap + 0.02]) });
    const hp = b.headPos(), k = smooth(t / D(0));
    place(c, [hp.x + lerp(0.3, 0.12, k), hp.y - 0.1, hp.z + lerp(1.2, 0.95, k)], [hp.x, hp.y - 0.13, hp.z]);
    if (t > snap) addShake(c, t, 2.5 * Math.exp(-(t - snap) * 5), 3);
    return { bloom: 0.55, exposure: 1.1, flash: t > snap && t < snap + 0.15 ? [60, 255, 110, 0.3 * (1 - (t - snap) / 0.15)] : null };
  } };
}

// ============ 1: no battery, no plug — the stick spins in the dark, battery crossed out ============
function s_nobatt({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const st = glowStick(4, NEON.green); st.glow(1); st.crack(1); st.position.set(-0.07, 0.58, 0); scene.add(st);
  const bat = battery(2.2); bat.position.set(0.08, 0.6, 0); scene.add(bat);
  const X = new THREE.Group(); const xm = new THREE.MeshBasicMaterial({ color: 0xff2030, toneMapped: false }); for (const a of [0.785, -0.785]) { const bb = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.04, 0.01), xm); bb.rotation.z = a; X.add(bb); } X.position.set(0.08, 0.6, 0.1); scene.add(X);
  const xt = W('battery@l2', 1, 0.2) + 0.15;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    st.rotation.set(0.2, t * 1.4, 0.25); bat.rotation.y = -t; bat.position.y = 0.6 + Math.sin(t * 2) * 0.01;
    X.scale.setScalar(Math.max(0.001, easeOut(range(t, xt, xt + 0.12)) * (t < xt + 0.12 ? 1.3 : 1)));
    const k = smooth(t / D(1));
    place(c, [lerp(0.05, 0.0, k), 0.6, lerp(1.4, 1.2, k)], [0.0, 0.59, 0]);
    if (t > xt && t < xt + 0.3) addShake(c, t, 1.5, 2);
    return { bloom: 0.5 };
  } };
}

// ============ 2+3: x-ray: thin glass vial floating inside; two liquids ============
function s_vial({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const st = glowStick(7, NEON.green); st.xray(true); st.glow(0.05); st.position.set(0, 0.6, 0); scene.add(st);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(st.R * 0.7, st.R * 0.06, 10, 40), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); ring.rotation.x = Math.PI / 2; scene.add(ring);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    st.rotation.set(0, t * 0.5, 0.08 * Math.sin(t));
    ring.position.set(0, 0.6 + st.L * 0.2, 0); ring.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.5, 0.8))));
    const k = easeInOut(t / D(2));
    place(c, [lerp(0.25, 0.08, k), lerp(0.9, 0.7, k), lerp(0.9, 0.5, k)], [0, lerp(0.65, 0.62, k), 0]);
    return { bloom: 0.6 };
  } };
}
function s_two({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const st = glowStick(7, NEON.green); st.xray(true); st.glow(0.15); st.position.set(0, 0.6, 0); st.rotation.z = 0.18; scene.add(st);
  // labels as glowing dots + leader lines: inner (blue) and outer (yellow-green)
  const tagA = new THREE.Mesh(new THREE.SphereGeometry(0.012, 16, 12), new THREE.MeshBasicMaterial({ color: 0x9fd8ff, toneMapped: false })); scene.add(tagA);
  const tagB = new THREE.Mesh(new THREE.SphereGeometry(0.012, 16, 12), new THREE.MeshBasicMaterial({ color: 0xc8ff3a, toneMapped: false })); scene.add(tagB);
  const lineM = new THREE.LineBasicMaterial({ color: 0xffffff });
  const lA = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(), V()]), lineM), lB = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(), V()]), lineM); scene.add(lA, lB);
  const ta = W('one@l4', 3, 0.25), tb = W('another@l4', 3, 0.6);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    st.rotation.y = Math.sin(t * 0.8) * 0.3;
    const pA = V(0.015, 0.68, 0.01), pB = V(-st.R * 0.75, 0.52, 0.02);
    const a = easeOut(range(t, ta, ta + 0.25)), b = easeOut(range(t, tb, tb + 0.25));
    tagA.position.copy(pA).add(V(0.09 * a, 0.03 * a, 0)); tagA.visible = a > 0.01; lA.geometry.setFromPoints([pA, tagA.position]);
    tagB.position.copy(pB).add(V(-0.07 * b, -0.03 * b, 0)); tagB.visible = b > 0.01; lB.geometry.setFromPoints([pB, tagB.position]);
    st.halves.forEach(h => h.children[1].material.emissive?.set(0x3a6aff));
    const k = smooth(t / D(3));
    place(c, [lerp(-0.08, 0.05, k), 0.61, lerp(0.75, 0.6, k)], [0, 0.6, 0]);
    return { bloom: 0.5 };
  } };
}

// ============ 4: factory: vials sealed shut with a flame ============
function s_flame({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); HOT(scene); floor(scene, 0x3a2a22);
  const rack = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.05, 0.2), steelM()); rack.position.y = 0.5; scene.add(rack);
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, roughness: 0.02, clearcoat: 1, depthWrite: false });
  const liq = new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, transparent: true, opacity: 0.6, roughness: 0.05 });
  const vials = []; for (let i = 0; i < 7; i++) { const v = new THREE.Group(); const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.16, 20, 1, true), glassM); v.add(gl); const lq = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.12, 16), liq); lq.position.y = -0.015; v.add(lq); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.012, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), glassM); tip.position.y = 0.08; tip.scale.y = 0.2; v.add(tip); const hot = new THREE.Mesh(new THREE.SphereGeometry(0.013, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff8a2a, toneMapped: false, transparent: true, opacity: 0 })); hot.position.y = 0.08; v.add(hot); v.position.set((i - 3) * 0.1, 0.605, 0); scene.add(v); vials.push([v, tip, hot]); }
  const fl = flame(2); scene.add(fl);
  const sp = sparks(40, { speed: 0.3, spread: 1, gravity: -1, life: 0.3, color: [1, 0.7, 0.3], size: 0.008, seed: 3 }); scene.add(sp);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const u = clamp(t / D(4) * 1.1);
    const fx = lerp(-0.3, 0.3, u); fl.position.set(fx, 0.605 + 0.08 + 0.07 * 2 / 2 + 0.02, 0); fl.update(t);
    vials.forEach(([v, tip, hot]) => { const d = Math.abs(v.position.x - fx); const heat = clamp(1 - d / 0.05); const done = v.position.x < fx - 0.03; tip.scale.y = done ? 1 : 0.2 + 0.8 * heat; hot.material.opacity = Math.max(heat * 0.9, done ? clamp(1 - (fx - v.position.x) / 0.25) * 0.6 : 0); });
    sp.position.set(fx, 0.69, 0); sp.update(t % 0.3);
    const k = smooth(t / D(4));
    place(c, [fx + 0.15, lerp(0.8, 0.75, k), lerp(0.55, 0.45, k)], [fx * 0.8, 0.66, 0]);
    return { bloom: 0.3, exposure: 0.85 };
  } };
}

// ============ 5: vials drop into plastic tubes on the line; caps press on ============
function s_fill({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); HOT(scene); floor(scene, 0x2a2228);
  const belt = conveyor(5, 0.4, '#3a3a4a'); belt.position.set(0, 0.6, 0); scene.add(belt);
  const cols = [NEON.green, NEON.pink, NEON.blue, NEON.orange];
  const sticks = []; for (let i = 0; i < 8; i++) { const s_ = glowStick(2.4, cols[i % 4]); s_.glow(0.25); scene.add(s_); sticks.push(s_); }
  const press = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.12, 0.25), steelM()); scene.add(press);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    belt.update(t, 0.4);
    sticks.forEach((s_, i) => { const x = ((t * 0.4 + i * 0.25) % 2) - 1; s_.position.set(x, 0.62 + s_.L / 2, 0); s_.rotation.set(0, 0, 0); s_.halves.forEach(h => { h.position.y = x < -0.2 ? 0.3 * (-0.2 - x) : 0; }); });
    const pp = Math.abs(Math.sin(t * 4)); press.position.set(0.25, 0.62 + 0.4 + 0.08 * pp, 0);
    const k = smooth(t / D(5));
    place(c, [lerp(-0.4, -0.2, k), lerp(1.0, 0.9, k), lerp(1.6, 1.4, k)], [0.05, 0.75, 0]);
    return { bloom: 0.35 };
  } };
}

// ============ 6: x-ray macro: the glass cracks, the two liquids swirl together ============
function s_crack({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const st = glowStick(7, NEON.green); st.xray(true); st.position.set(0, 0.6, 0); st.rotation.z = Math.PI / 2; scene.add(st);
  const R = rng(9), swirl = [];
  for (let i = 0; i < 50; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.004, 8, 6), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x9fd8ff : 0xc8ff3a, toneMapped: false })); m.userData = { x: (R() - 0.5) * st.L * 0.8, a: R() * 6, r: R() }; scene.add(m); swirl.push(m); }
  const snap = W('snap@l7', 6, 0.25) + 0.05;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const k1 = easeOut(range(t, snap, snap + 0.3)), mix = easeInOut(range(t, snap + 0.2, D(6)));
    st.crack(k1); st.glow(mix * 0.55);
    swirl.forEach(m => { const u = m.userData; const a = u.a + t * 6; const rr = st.R * 0.7 * u.r; m.position.set(u.x + Math.sin(t * 3 + u.a) * 0.01 * mix, 0.6 + Math.cos(a) * rr, Math.sin(a) * rr); m.visible = mix > 0.05; });
    const k = smooth(t / D(6));
    place(c, [lerp(0.1, 0.03, k), lerp(0.66, 0.63, k), lerp(0.35, 0.24, k)], [0, 0.6, 0]);
    if (t > snap) addShake(c, t, 3 * Math.exp(-(t - snap) * 6), 5);
    return { bloom: 0.7 };
  } };
}

// ============ 7: molecules collide -> energy -> the dye lights up ============
function s_react({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const R = rng(17), pairs = [];
  for (let i = 0; i < 12; i++) { const a = molBall(0.03, 0x9fd8ff, 3, i), b = molBall(0.035, 0xc8ff3a, 4, i + 40), d = molBall(0.03, NEON.green, 2, i + 80); scene.add(a, b, d); pairs.push({ a, b, d, p: V((R() - 0.5) * 0.9, (R() - 0.5) * 1.1, (R() - 0.5) * 0.4), t0: 0.15 + R() * (D(7) - 0.8), dir: V(R() - 0.5, R() - 0.5, 0).normalize() }); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    pairs.forEach(P => {
      const u = range(t, P.t0 - 0.5, P.t0); const hit = t > P.t0;
      P.a.position.copy(P.p).addScaledVector(P.dir, 0.25 * (1 - u)); P.b.position.copy(P.p).addScaledVector(P.dir, -0.25 * (1 - u));
      P.a.visible = P.b.visible = !hit || t < P.t0 + 0.08;
      const f = hit ? Math.exp(-(t - P.t0) * 2.5) : 0; P.d.position.copy(P.p); P.d.visible = hit; P.d.flash(0.4 + f); P.d.scale.setScalar(1 + f * 0.6);
      [P.a, P.b].forEach(m => m.rotation.set(t * 2, t, 0));
    });
    const k = smooth(t / D(7));
    place(c, [lerp(0.2, -0.1, k), 0.05, lerp(2.2, 1.9, k)], [0, 0, 0]);
    return { bloom: 1.1 };
  } };
}

// ============ 8: no heat: he holds the glowing stick to his cheek, calm ============
function s_cool({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); campsite(scene);
  const b = makePerson(BOY); scene.add(b.root);
  const st = glowStick(1.6, NEON.green); st.glow(1); st.crack(1); scene.add(st);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    relax(b, t, { neck: [0.05, -0.15, 0.12], head: [0, 0, 0.08] });
    b.setHand('r', 'hold');
    const hp = b.headPos();
    const tgt = hp.clone().add(V(-0.12, -0.1, 0.08));
    holdAt(b, 'r', tgt);
    st.position.copy(b.j.rWr.localToWorld(V(0, -0.05, 0))).add(V(0, 0.05, 0)); st.rotation.set(0, 0, 0.15);
    b.setFace({ smile: 0.7, brow: 0.3, look: [0.3, 0], blink: Math.max(range(t, 0.4, 0.7) * (1 - range(t, 1.3, 1.5)), 0) });
    const k = smooth(t / D(8));
    place(c, [hp.x + lerp(0.35, 0.2, k), hp.y - 0.05, hp.z + lerp(0.95, 0.75, k)], [hp.x - 0.03, hp.y - 0.08, hp.z]);
    return { bloom: 0.5, dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 9: the freezer trick ============
function s_freezer({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); ICE(scene); floor(scene, 0xcfe6f4);
  const fz = freezer(1); scene.add(fz);
  const st = glowStick(2.6, NEON.pink); st.glow(1); st.crack(1); scene.add(st);
  fz.traverse(o => { if (o.isMesh && o.material.color && o.material.clearcoat !== undefined && !o.material.transparent) { o.material = o.material.clone(); o.material.color.set(0x9cc4e0); } });
  const frost = sparks(80, { speed: 0.2, spread: 1, gravity: -0.3, life: 1.2, color: [0.9, 0.97, 1], size: 0.012, seed: 6, dir: V(0, 0.2, 1) }); frost.position.set(0, 0.55, 0.3); scene.add(frost);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const op = easeOut(range(t, 0.05, 0.5)); fz.open(op);
    const ins = easeInOut(range(t, 0.25, D(9) - 0.15));
    st.position.set(lerp(0.08, 0.0, ins), lerp(0.75, fz.shelfY + 0.03, ins), lerp(0.75, 0.0, ins)); st.rotation.set(0, 0, lerp(0.6, Math.PI / 2, ins));
    frost.update(op > 0.2 ? (t % 1.2) : -1);
    const k = smooth(t / D(9));
    place(c, [lerp(0.35, 0.2, k), lerp(0.7, 0.55, k), lerp(1.5, 1.2, k)], [0, 0.42, 0]);
    return { bloom: 0.35, exposure: 0.6 };
  } };
}

// ============ 10: cold: molecules crawl, the glow stays on ============
function s_slow({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); VOID(scene);
  const R = rng(23), M = [];
  for (let i = 0; i < 26; i++) { const m = molBall(0.03, i % 2 ? 0x9fd8ff : 0xc8ff3a, 3, i); m.userData = { p: V((R() - 0.5) * 1.0, (R() - 0.5) * 1.2, (R() - 0.5) * 0.4), ph: R() * 6 }; scene.add(m); M.push(m); }
  const ice = sparks(120, { speed: 0.03, spread: 1, gravity: -0.02, life: 3, color: [0.85, 0.95, 1], size: 0.01, seed: 7 }); scene.add(ice);
  const st = glowStick(5, NEON.pink); st.glow(0.6); st.crack(1); st.position.set(0, -0.05, -0.4); st.rotation.z = 0.4; scene.add(st);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const cold = easeOut(range(t, 0, 1.0)); const sp = lerp(3, 0.4, cold);
    M.forEach(m => { const u = m.userData; m.position.set(u.p.x + Math.sin(t * sp + u.ph) * 0.06 * (1.2 - cold), u.p.y + Math.cos(t * sp * 0.8 + u.ph) * 0.06 * (1.2 - cold), u.p.z); m.flash(0.2 + 0.2 * Math.sin(t * 2 + u.ph)); });
    ice.update(t % 3);
    st.glow(0.55 + 0.05 * Math.sin(t * 2));
    const k = smooth(t / D(10));
    place(c, [lerp(-0.15, 0.1, k), 0.05, lerp(2.1, 1.8, k)], [0, 0, 0]);
    return { bloom: 0.9 };
  } };
}

// ============ 11: next morning — still glowing ============
function s_morning({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5, sun: 1.6, sunDir: [4, 2, 3] }); DAWN(scene); floor(scene, 0x3a5a2a);
  const b = makePerson(BOY); scene.add(b.root);
  const st = glowStick(1.6, NEON.pink); st.glow(0.7); st.crack(1); scene.add(st);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const yawn = kf(t, [[0, 0], [0.3, 1], [0.9, 1], [1.1, 0]]), see = range(t, 1.1, 1.4);
    relax(b, t, { neck: [0.1 + 0.15 * see - 0.15 * yawn, 0, 0], spine: [-0.05 * yawn, 0, 0] });
    b.setHand('r', 'hold'); b.setHand('l', 'fist');
    const hp = b.headPos();
    holdAt(b, 'r', hp.clone().add(V(-0.06, -0.34 + 0.06 * see, 0.2)));
    holdAt(b, 'l', hp.clone().add(V(lerp(0.12, 0.03, yawn), lerp(-0.42, -0.13, yawn), lerp(0.02, 0.14, yawn))));
    st.position.copy(b.j.rWr.localToWorld(V(0, -0.05, 0))).add(V(0.02, 0.02, 0)); st.rotation.set(0.2, 0, 1.25);
    b.setFace({ jaw: yawn * 0.6, o: yawn * 0.6, blink: Math.max(yawn * 0.9, blinkAt(t, [1.8])), wide: see * 0.9, brow: see * 0.9, smile: range(t, 1.5, 1.9) * 0.9, look: [0, -0.4 * see] });
    const k = smooth(t / D(11));
    place(c, [hp.x + lerp(-0.3, -0.12, k), hp.y - 0.1, hp.z + lerp(1.15, 0.9, k)], [hp.x, hp.y - 0.15, hp.z]);
    return { bloom: 0.4, dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

const FN = [s_snap, s_nobatt, s_vial, s_two, s_flame, s_fill, s_crack, s_react, s_cool, s_freezer, s_slow, s_morning];
export const INCUTS = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
