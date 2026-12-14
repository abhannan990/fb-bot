// "That Tiny Hole in Your Pen Cap Could Save Your Life" — three.js reel (classroom + x-ray windpipe + cap factory)
// Look for this reel: warm classroom (cream wall, green chalkboard, indigo sky), deep-red medical x-ray, steel cap press.
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, xrayMat } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { penCap, pen, classroom, windpipe, ruleBook, wallClock, steelM } from './pencapprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('hole@l2', 1, 0.6), BEATS[2][0] - 0.05, 'WHY THE HOLE?', 62],
  [A('decoration@l3', 2, 0.3), BEATS[3][0] - 0.05, 'NOPE', 100],
  [A('block@l5', 4, 0.6), BEATS[5][0] - 0.05, 'BLOCKED', 92],
  [A('hole@l6', 5, 0.6), BEATS[6][0] - 0.05, 'AIR HOLE', 84],
  [A('air@l7', 6, 0.4), BEATS[7][0] - 0.05, 'AIR GETS THROUGH', 52],
  [A('minutes@l8', 7, 0.5), BEATS[8][0] - 0.05, 'PRECIOUS MINUTES', 52],
  [A('rule@l9', 8, 0.6), BEATS[9][0] - 0.05, 'ISO 11540', 84],
];
export const GIRL = { kind: 'girl', skin: SKIN.dark, hair: 0x140c08, hairStyle: 'bun', shirt: 0xffc61a, trim: 0xffffff, pants: 0x2a3550, shoes: 0xffffff, eyes: 0x3a2614 };
export const TEACHER = { kind: 'woman', skin: SKIN.light, hair: 0xb8401a, hairStyle: 'bob', shirt: 0x2b5bd8, trim: 0xffffff, pants: 0x333a48, shoes: 0x222222, sleeves: 'long', eyes: 0x3d6db5 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
const CLASS = s => skyCols(s, 0x3a4a8a, 0x8a9ad8, 0xf6e2c0, 0xe8d2a8);
const XRAY = s => skyCols(s, 0x12000a, 0x3a0418, 0x6a0c2a, 0x14000a);
const PRESS = s => skyCols(s, 0x1c2b2a, 0x3f6b66, 0xbfd8d2, 0xd6e2de);
const PAPER = s => skyCols(s, 0xf0e0c0, 0xf8ecd4, 0xfff6e6, 0xfff2dc);
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.6 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }
function holdAt(p, side, tgt, pole) { const hp = p.headPos(); ikArm(p, side, tgt, pole || hp.clone().add(V(side === 'r' ? -0.5 : 0.5, -0.6, 0)), V(0, 1, 0.3), 0.3 * 0.72, 0.335 * 0.72); }
function redX(size = 0.3) {
  const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0xff2030, toneMapped: false });
  for (const a of [0.785, -0.785]) { const b = new THREE.Mesh(new THREE.BoxGeometry(size, size * 0.16, 0.01), m); b.rotation.z = a; g.add(b); }
  return g;
}
// girl at her desk: pen in the right hand, cap at the mouth (capIn 0..1 how far in)
function girlAtDesk(scene) {
  const room = classroom(scene); const g = makePerson(GIRL); scene.add(g.root);
  const pn = pen(1.4); scene.add(pn); const cp = penCap(1.4); scene.add(cp);
  return { room, g, pn, cp };
}
function placeCapAtMouth(g, cp, depth, wob) {
  const mp = g.mouthPos(), hp = g.headPos();
  const fwd = mp.clone().sub(hp).setY(0).normalize();
  cp.position.copy(mp).addScaledVector(fwd, 0.05 - depth * 0.05).add(V(0, -0.004, 0));
  cp.lookAt(mp.clone().addScaledVector(fwd, -1)); cp.rotateX(-Math.PI / 2); cp.rotateZ(wob);
}

// ============ 0: girl chewing her pen cap in class ============
function s_chew({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); CLASS(scene);
  const { g, pn, cp } = girlAtDesk(scene);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.12, Math.sin(t * 0.9) * 0.08, 0], head: [0, 0, Math.sin(t * 1.3) * 0.04] });
    g.setHand('r', 'hold'); g.setHand('l', 'open');
    const mp = g.mouthPos();
    holdAt(g, 'r', mp.clone().add(V(-0.05, -0.04, 0.12)));
    pn.position.copy(g.j.rWr.localToWorld(V(0, -0.06, 0))); pn.rotation.set(-1.1, 0, 0.5);
    const chew = Math.abs(Math.sin(t * 7));
    placeCapAtMouth(g, cp, 0.45, Math.sin(t * 7) * 0.1); cp.chewed(1);
    g.setFace({ jaw: 0.12 + chew * 0.12, smile: 0.1, look: [Math.sin(t * 0.8) * 0.3, 0.2], brow: -0.1 + 0.2 * Math.sin(t * 0.6), blink: blinkAt(t, [0.9, 2.0]) });
    const hp = g.headPos(), k = smooth(t / D(0));
    place(c, [hp.x + lerp(0.35, 0.18, k), hp.y - 0.05, hp.z + lerp(1.3, 1.0, k)], [hp.x, hp.y - 0.12, hp.z]);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: macro: the cap turns -> a hole right through the top ============
function s_macro({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.6 }); CLASS(scene); floor(scene, 0xc9884a);
  const cp = penCap(8); cp.position.set(0, 0.0, 0); cp.rotation.z = 0; scene.add(cp);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(cp.R * 0.5, cp.R * 0.06, 12, 40), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); ring.rotation.x = -Math.PI / 2; ring.position.y = cp.L + 0.003; scene.add(ring);
  const spot = W('hole@l2', 1, 0.6);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    cp.rotation.y = t * 0.8;
    ring.scale.setScalar(Math.max(0.001, easeOut(range(t, spot - 0.2, spot + 0.1)) * (1 + 0.15 * Math.sin(t * 10))));
    const k = easeInOut(range(t, 0, D(1)));
    place(c, [lerp(0.9, 0.06, k), lerp(0.35, 0.8, k), lerp(0.9, 0.14, k)], [0, lerp(0.22, cp.L, k), 0]);
    return { bloom: 0.4, dof: { focus: c.position.distanceTo(V(0, cp.L, 0)), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 2: not for decoration, not to stop the ink drying -> red X twice ============
function s_nope({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.8 }); CLASS(scene); floor(scene, 0xc9884a);
  const cp = penCap(6); cp.position.set(-0.13, 0.05, 0); cp.rotation.z = 0.2; scene.add(cp);
  const bow = new THREE.Group(); const bm = new THREE.MeshPhysicalMaterial({ color: 0xff4fa3, roughness: 0.3, clearcoat: 1 });
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 12), bm); l.scale.set(1.4, 0.8, 0.5); l.position.x = s * 0.035; bow.add(l); } bow.add(new THREE.Mesh(new THREE.SphereGeometry(0.015, 12, 8), bm));
  bow.position.set(-0.13, cp.L + 0.08, 0.03); scene.add(bow);
  const pn = pen(3.2); pn.position.set(0.14, 0.02, 0); pn.rotation.z = -0.15; scene.add(pn);
  const drop = new THREE.Mesh(new THREE.SphereGeometry(0.03, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0x1f2f7a, roughness: 0.1, clearcoat: 1 })); drop.scale.set(1, 1.3, 1); drop.position.set(0.15, 0.035, 0.03); scene.add(drop);
  const x1 = redX(0.14), x2 = redX(0.14); x1.position.set(-0.13, 0.17, 0.12); x2.position.set(0.15, 0.17, 0.12); scene.add(x1, x2);
  const t1 = W('decoration@l3', 2, 0.3) + 0.15, t2 = W('ink@l3', 2, 0.75) + 0.1;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    bow.rotation.z = Math.sin(t * 3) * 0.2; bow.visible = t < t1 + 0.6; bow.position.y = cp.L + 0.08 - easeIn(range(t, t1 + 0.2, t1 + 0.6)) * 0.4;
    drop.scale.setScalar(1 + 0.05 * Math.sin(t * 6)); drop.visible = t < t2 + 0.6;
    x1.scale.setScalar(Math.max(0.001, easeOut(range(t, t1, t1 + 0.15)) * (t1 + 0.15 > t ? 1.3 : 1))); x2.scale.setScalar(Math.max(0.001, easeOut(range(t, t2, t2 + 0.15))));
    x1.lookAt(c.position); x2.lookAt(c.position);
    const k = smooth(t / D(2));
    place(c, [lerp(-0.05, 0.05, k), lerp(0.3, 0.26, k), lerp(1.35, 1.2, k)], [0, 0.13, 0]);
    if (t > t1 && t < t1 + 0.3) addShake(c, t, 1.5, 2); if (t > t2 && t < t2 + 0.3) addShake(c, t, 1.5, 3);
    return {};
  } };
}

// ============ 3: she gasps — the cap slips back ============
function s_gasp({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); CLASS(scene);
  const { g, pn, cp } = girlAtDesk(scene);
  const gasp = W('breathe@l4', 3, 0.45) - 0.05;
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const gs = easeOut(range(t, gasp, gasp + 0.2)), panic = range(t, gasp + 0.25, gasp + 0.6);
    relax(g, t, { neck: [0.1 - gs * 0.25, 0, 0], spine: [-gs * 0.08, 0, 0], head: [0, 0, Math.sin(t * 25) * 0.02 * panic] });
    g.setHand('r', 'hold'); g.setHand('l', panic > 0 ? 'open' : 'open');
    const mp = g.mouthPos(), hp = g.headPos();
    holdAt(g, 'r', mp.clone().add(V(-0.08, -0.12 - gs * 0.05, 0.12)));
    holdAt(g, 'l', mp.clone().add(V(0.02, -0.12, 0.06)).lerp(mp.clone().add(V(0.05, -0.2, 0.15)), 1 - panic));   // hand flies to her throat
    pn.position.copy(g.j.rWr.localToWorld(V(0, -0.06, 0))); pn.rotation.set(-1.1, 0, 0.5);
    placeCapAtMouth(g, cp, 0.45 + gs * 0.8, 0); cp.chewed(1); cp.visible = gs < 0.85;
    g.setFace({ jaw: 0.15 + gs * 0.25, o: gs * 0.9, wide: gs, brow: gs * 0.9, worry: panic, look: [0, 0.2], blink: blinkAt(t, [0.4]) });
    const k = smooth(t / D(3));
    place(c, [hp.x + lerp(0.15, 0.05, k), hp.y - 0.06, hp.z + lerp(0.95, 0.7, k)], [hp.x, hp.y - 0.12, hp.z]);
    if (t > gasp) addShake(c, t, 2.5 * Math.exp(-(t - gasp) * 2), 4);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 4: x-ray: the cap tumbles down the windpipe and jams; air piles up ============
function s_block({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); XRAY(scene);
  const wp = windpipe(xrayMat, 1); scene.add(wp);
  const cp = penCap(9); cp.hole.visible = false; scene.add(cp);   // the OLD cap: no hole
  const alarm = glow(0xff2040, 0.0); alarm.position.set(0, 0.42, 0.05); scene.add(alarm);
  const jam = W('stuck@l5', 4, 0.35);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const fall = easeIn(range(t, 0, jam)); const capY = lerp(1.25, 0.62, fall);
    cp.position.set(0, capY + (t > jam ? Math.sin(t * 30) * 0.003 : 0), 0); cp.rotation.set(Math.PI + Math.sin(t * 2) * 0.15 * (1 - fall), t * 2 * (1 - fall), 0);
    wp.update(t, t > jam ? 1 : 0, 0, 0.42);
    alarm.scale.setScalar(t > jam ? 0.35 + 0.15 * Math.sin(t * 12) : 0);
    const k = smooth(t / D(4));
    place(c, [lerp(0.3, 0.12, k), lerp(0.55, 0.45, k), lerp(1.6, 1.2, k)], [0, 0.38, 0]);
    if (t > jam) addShake(c, t, 2 * Math.exp(-(t - jam) * 3), 5);
    return { bloom: 0.8 };
  } };
}

// ============ 5: factory: a steel pin punches a hole through every cap ============
function s_punch({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); PRESS(scene); floor(scene, 0xd6e2de);
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 0.4), new THREE.MeshPhysicalMaterial({ color: 0x2f6b5a, roughness: 0.4, clearcoat: 0.4 })); base.position.y = 0.25; scene.add(base);
  const caps = []; for (let i = 0; i < 5; i++) { const c_ = penCap(5); c_.position.set((i - 2) * 0.12, 0.5, 0.05); c_.hole.visible = false; scene.add(c_); caps.push(c_); }
  const head = new THREE.Group(); scene.add(head);
  const block = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.12, 0.2), steelM()); head.add(block);
  const pins = caps.map((c_, i) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.12, 12), steelM()); p.position.set((i - 2) * 0.12, -0.12, 0.05); head.add(p); return p; });
  const sp = sparks(60, { speed: 0.5, spread: 1, gravity: -1, life: 0.3, color: [1, 1, 0.8], size: 0.012, seed: 3 }); scene.add(sp);
  const hit = W('punched@l6', 5, 0.5) - 0.05;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const down = t < hit ? easeIn(range(t, hit - 0.3, hit)) : 1 - easeOut(range(t, hit + 0.1, hit + 0.4));
    const topY = 0.5 + caps[0].L;
    head.position.set(0, topY + 0.24 - down * 0.06 + 0.12, 0);
    caps.forEach(c_ => { c_.hole.visible = t > hit; });
    sp.position.set(0, topY, 0.05); sp.update(t - hit);
    const k = smooth(t / D(5));
    place(c, [lerp(0.25, 0.12, k), lerp(0.75, 0.68, k), lerp(0.9, 0.7, k)], [0, topY, 0]);
    if (t > hit) addShake(c, t, 3 * Math.exp(-(t - hit) * 6), 2);
    return {};
  } };
}

// ============ 6: x-ray again, new cap: air squeezes through the hole ============
function s_flow({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); XRAY(scene);
  const wp = windpipe(xrayMat, 1); scene.add(wp);
  const cp = penCap(9); cp.position.set(0, 0.62, 0); cp.rotation.set(Math.PI, 0, 0); scene.add(cp);
  const relief = glow(0x5ad8ff, 0.0); relief.position.set(0, 0.25, 0.05); scene.add(relief);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const on = easeOut(range(t, 0.2, 0.8));
    wp.update(t, 1, on, 0.42);
    relief.scale.setScalar(on * (0.3 + 0.08 * Math.sin(t * 6)));
    cp.rotation.y = Math.sin(t) * 0.1;
    const k = smooth(t / D(6));
    place(c, [lerp(-0.25, -0.05, k), lerp(0.5, 0.45, k), lerp(1.0, 0.75, k)], [0, 0.36, 0]);
    return { bloom: 0.9 };
  } };
}

// ============ 7: precious minutes: the teacher rushes over, clock ticking ============
function s_help({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); CLASS(scene);
  classroom(scene);
  const tch = makePerson(TEACHER); scene.add(tch.root);
  const clk = wallClock(0.22); clk.position.set(0.75, 2.25, -1.58); scene.add(clk);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const run = easeOut(range(t, 0, D(7) - 0.2));
    tch.root.position.set(lerp(-1.2, -0.15, run), Math.abs(Math.sin(t * 10)) * 0.03 * (1 - run), lerp(-0.8, 0.1, run)); tch.root.rotation.y = lerp(0.9, 0.2, run);
    const sw = Math.sin(t * 10) * (1 - run);
    relax(tch, t, { spine: [0.15 * (1 - run), 0, 0], lSh: [sw * 0.8, 0, 0.14], rSh: [-sw * 0.8, 0, -0.14], lHip: [-sw * 0.6, 0, 0.06], rHip: [sw * 0.6, 0, -0.06], lKn: [Math.max(0, sw) * 0.8, 0, 0], rKn: [Math.max(0, -sw) * 0.8, 0, 0] });
    tch.setHand('l', 'open'); tch.setHand('r', 'open');
    tch.setFace({ worry: 1, brow: 0.8, wide: 0.8, o: 0.5, look: [0.3, -0.2], blink: blinkAt(t, [1.0]) });
    clk.set(10 + t * 30);
    const hp = tch.headPos();
    place(c, [hp.x + 0.6, hp.y + 0.05, hp.z + 1.6], [hp.x + 0.25, hp.y - 0.05, hp.z]);
    addShake(c, t, 1.2, 6);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 8: the rule book slams onto the desk, stamped ============
function s_rule({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); PAPER(scene); floor(scene, 0xc9884a);
  const bk = ruleBook(); scene.add(bk);
  const cp = penCap(5); cp.position.set(0.2, 0.025, 0.12); cp.rotation.set(0, 0, Math.PI / 2); scene.add(cp);
  const st = new THREE.Mesh(new THREE.RingGeometry(0.06, 0.075, 40), new THREE.MeshBasicMaterial({ color: 0x18a050, toneMapped: false, side: THREE.DoubleSide })); scene.add(st);
  const tick = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.012, 0.002), st.material); st.add(tick); tick.rotation.z = 0.8; tick.position.set(0.01, -0.005, 0.001);
  const tick2 = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.012, 0.002), st.material); st.add(tick2); tick2.rotation.z = -0.8; tick2.position.set(-0.025, -0.012, 0.001);
  const land = 0.45, stamp = W('rule@l9', 8, 0.65);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const f = easeIn(range(t, 0, land));
    bk.position.set(0, lerp(0.8, 0.02, f), 0); bk.rotation.set(-Math.PI / 2 + (1 - f) * 0.5, 0, (1 - f) * 0.6);
    st.position.set(0.08, 0.043, -0.06); st.rotation.x = -Math.PI / 2; st.scale.setScalar(Math.max(0.001, easeOut(range(t, stamp, stamp + 0.12)) * (t < stamp + 0.12 ? 1.4 : 1)));
    const k = smooth(t / D(8));
    place(c, [lerp(0.1, 0.05, k), lerp(0.75, 0.62, k), lerp(0.45, 0.32, k)], [0, 0.02, 0]);
    if (t > land) addShake(c, t, 3 * Math.exp(-(t - land) * 7), 3);
    if (t > stamp) addShake(c, t, 2 * Math.exp(-(t - stamp) * 8), 4);
    return {};
  } };
}

// ============ 9: macro: the tiny hole in the side of the pen ============
function s_side({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.8 }); PAPER(scene); floor(scene, 0xc9884a);
  const pn = pen(6); pn.rotation.z = Math.PI / 2; pn.position.set(pn.L / 2, pn.R + 0.002, 0); scene.add(pn);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(pn.R * 0.4, pn.R * 0.05, 12, 40), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); scene.add(ring);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    pn.updateMatrixWorld(true); const sp = pn.side.getWorldPosition(V());
    ring.position.copy(sp).add(V(0, 0, 0.002)); ring.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.6, 0.9)) * (1 + 0.15 * Math.sin(t * 10))));
    const k = easeInOut(t / D(9));
    place(c, [sp.x + lerp(0.25, 0.03, k), sp.y + lerp(0.15, 0.04, k), sp.z + lerp(0.4, 0.12, k)], [sp.x, sp.y, sp.z]);
    return { bloom: 0.4, dof: { focus: c.position.distanceTo(sp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 10: x-ray pen writes: ink goes down, air comes in through the side hole ============
function s_ink({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.8 }); PAPER(scene);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 })); paper.rotation.x = -Math.PI / 2; scene.add(paper);
  const pn = pen(5); scene.add(pn);
  const lineM = new THREE.MeshBasicMaterial({ color: 0x1f4fd8 }); const trail = []; for (let i = 0; i < 80; i++) { const d = new THREE.Mesh(new THREE.CircleGeometry(0.004, 8), lineM); d.rotation.x = -Math.PI / 2; d.visible = false; scene.add(d); trail.push(d); }
  const airM = new THREE.MeshBasicMaterial({ color: 0x7fd8ff, toneMapped: false }); const air = []; for (let i = 0; i < 16; i++) { const a = new THREE.Mesh(new THREE.SphereGeometry(0.004, 8, 6), airM); scene.add(a); air.push(a); }
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const u = t / D(10);
    const tipP = V(-0.2 + u * 0.4, 0.0005, Math.sin(u * 30) * 0.03);
    pn.position.copy(tipP); pn.rotation.set(0, 0, -0.45); pn.inkLevel(0.75 - u * 0.25);
    trail.forEach((d, i) => { const uu = i / 80 * u; d.position.set(-0.2 + uu * 0.4, 0.0006, Math.sin(uu * 30) * 0.03); d.visible = uu > 0.002; });
    pn.updateMatrixWorld(true); const sp = pn.side.getWorldPosition(V());
    air.forEach((a, i) => { const k = ((t * 1.5 + i / 16) % 1); const out = V(-0.06, 0.03, 0.06).multiplyScalar(1 - k); a.position.copy(sp).add(out); a.scale.setScalar(1 - k * 0.6); });
    place(c, [tipP.x + 0.12, 0.28, 0.48], [tipP.x - 0.02, 0.1, 0]);
    return { bloom: 0.4 };
  } };
}

// ============ 11: she pulls the cap out of her mouth, sheepish grin, caps the pen ============
function s_stop({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); CLASS(scene);
  const { g, pn, cp } = girlAtDesk(scene);
  const pull = D(11) * 0.3;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const out = easeInOut(range(t, pull - 0.2, pull + 0.3)), grin = range(t, pull + 0.3, pull + 0.7);
    relax(g, t, { neck: [0.05, Math.sin(t * 1.2) * 0.05, grin * 0.12], head: [0, 0, 0] });
    g.setHand('r', 'hold'); g.setHand('l', 'pinch');
    const mp = g.mouthPos(), hp = g.headPos();
    holdAt(g, 'r', mp.clone().add(V(-0.08, -0.16, 0.14)));
    pn.position.copy(g.j.rWr.localToWorld(V(0, -0.06, 0))); pn.rotation.set(0.4, 0, -0.9);
    const lt = mp.clone().add(V(0.03, -0.01, 0.05)).lerp(mp.clone().add(V(0.12, -0.12, 0.18)), out);
    holdAt(g, 'l', lt);
    if (out < 0.05) placeCapAtMouth(g, cp, 0.45, 0); else { cp.position.copy(g.j.lWr.localToWorld(V(0, -0.06, 0))); cp.rotation.set(0.5, 0, 0.8); }
    cp.chewed(1);
    g.setFace({ jaw: out < 0.1 ? 0.15 : 0.02 + grin * 0.05, smile: grin * 0.85, brow: 0.5 * grin, worry: grin * 0.3, look: [-0.3 * grin, -0.1], blink: blinkAt(t, [pull + 0.9, D(11) - 0.4]) });
    const k = smooth(t / D(11));
    place(c, [hp.x + lerp(-0.25, -0.1, k), hp.y - 0.05, hp.z + lerp(1.2, 1.0, k)], [hp.x, hp.y - 0.12, hp.z]);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

const FN = [s_chew, s_macro, s_nope, s_gasp, s_block, s_punch, s_flow, s_help, s_rule, s_side, s_ink, s_stop];
export const INCUTS = { 4: [W('stuck@l5', 4, 0.35)] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
