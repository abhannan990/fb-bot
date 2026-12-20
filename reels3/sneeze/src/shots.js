// "What Happens If You Hold In A Sneeze" — three.js cast + x-ray airways, timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, tubeAlong, fleshMat } from './gumprops.js';
import { currentPath, fernTexture, ekgScreen } from './boltprops.js';
import { gauge, airBall, droplets, carInterior, hospitalBed } from './sneezeprops.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const w = (word, lid, i, frac = 0.4) => (WORD[`${word}@${lid}`] ?? (BEATS[i][0] + D(i) * frac)) - BEATS[i][0];
const A = (word, lid, i, frac) => BEATS[i][0] + w(word, lid, i, frac);

export const LABELS = [
  [A('hundred', 'l3', 2, 0.5), BEATS[2][1] - 0.05, '160 KM/H', 80],
  [A('twenty', 'l5', 4, 0.6), BEATS[4][1] - 0.05, '20x PRESSURE', 62],
  [A('tore', 'l9', 8, 0.3), BEATS[8][1] - 0.05, 'THROAT TORN', 66],
  [A('week', 'l10', 9, 0.7), BEATS[9][1] - 0.05, '1 WEEK IN HOSPITAL', 46],
];

export const GIRL = { kind: 'girl', skin: SKIN.light, hair: 0xc2561b, hairStyle: 'bun', shirt: 0x14b8a0, trim: 0xffffff, pants: 0x3a3f8f, shoes: 0xffffff, eyes: 0x2f7a3a, sleeves: 'long' };
export const MAN = { kind: 'man', skin: SKIN.dark, hair: 0x8f8f8f, hairStyle: 'short', shirt: 0x3b5bdb, trim: 0xffffff, pants: 0x30343c, shoes: 0x222222, eyes: 0x3a2414, sleeves: 'short' };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const nosePos = p => { p.root.updateMatrixWorld(true); return p.head.head.localToWorld(V(0, 0.06, 0.14)); };
const kidArm = (p, side, tgt, pole) => ikArm(p, side, tgt, pole, V(0, 1, 0), p.kid ? 0.216 : 0.3, p.kid ? 0.241 : 0.335);
// blush/strain: tint the head skin
const strain = (p, k) => { const m = p.head.P.skinMesh.material; m.color.setRGB(1, 1 - 0.35 * k, 1 - 0.4 * k); };
// right hand pinches the nose (k 0..1 blends from rest)
function pinch(p, k) {
  if (k <= 0) return;
  const np = nosePos(p); const sh = p.j.rSh.getWorldPosition(V());
  const tgt = sh.clone().lerp(np.clone().add(V(-0.01, -0.02, 0.06)), easeInOut(k));
  kidArm(p, 'r', tgt, sh.clone().add(V(-0.3, -0.4, 0.1)));
  p.setHand('r', k > 0.6 ? 'pinch' : 'open');
}
const teal = scene => { const u = scene.userData.sky.material.uniforms; u.top.value.set(0x0b78b4); u.mid.value.set(0x2fb0e6); u.horizon.value.set(0x9fe3f7); u.floorC.value.set(0xb4ecfa); };

// ============ 0: sneeze coming -> pinches nose ============
function s_hold({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const c = cam(30);
  const hold = w('hold', 'l1', 0, 0.75);
  return { scene, camera: c, update(t) {
    const tick = t < hold ? Math.pow(Math.max(0, Math.sin(t * 9)), 8) * range(t, 0.2, 0.6) : 0;
    relax(g, t, { neck: [-0.15 * range(t, 0.3, hold), 0, 0], head: [-0.12 * range(t, 0.3, hold) + 0.1 * range(t, hold, hold + 0.2), 0, 0] });
    pinch(g, range(t, hold - 0.35, hold));
    const k = range(t, hold, hold + 0.3);
    g.setFace({ blink: t < hold ? 0.35 + 0.4 * tick : 0, brow: 0.4 + 0.4 * k, worry: 0.6 * (1 - k), o: t < hold ? 0.25 * range(t, 0.4, hold) : 0, puff: 0.4 * k, wide: k * 0.4, look: [0, 0.2] });
    const hp = g.headPos();
    const u = easeOut(t / D(0));
    place(c, [lerp(0.35, 0.12, u), lerp(1.2, hp.y - 0.02, u), lerp(1.6, 0.8, u)], [hp.x, hp.y - lerp(0.25, 0.06, u), hp.z]);
    addShake(c, t, 0.6, 1);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 1: "Bad idea." face swells red ============
function s_swell({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0, 0.9));
    relax(g, t, { neck: [0.05 * Math.sin(t * 30) * k, 0, 0] });
    pinch(g, 1);
    g.setFace({ puff: 0.6 + 0.5 * k, wide: 0.8 + 0.2 * k, brow: 1, look: [0.3 * Math.sin(t * 6), 0.1] });
    strain(g, k);
    g.head.head.scale.setScalar(1.28 * (1 + 0.06 * k + 0.015 * Math.sin(t * 25) * k));
    const hp = g.headPos();
    place(c, [0.12, hp.y - 0.04, hp.z + lerp(1.0, 0.78, easeOut(t / D(1)))], [hp.x, hp.y - 0.06, hp.z]);
    addShake(c, t, 1 + 2.5 * k, 2);
    return { flash: [255, 40, 40, 0.08 * k] };
  } };
}

// x-ray girl: lungs + windpipe up to the nose + ear tubes
function xrayGirl(scene) {
  const g = makePerson(GIRL); scene.add(g.root);
  relax(g, 0, {}); pinch(g, 1); g.setFace({ puff: 1, wide: 1, brow: 1 });
  g.root.updateMatrixWorld(true); toXray(g.root, 0x7fe8ff);
  const C = g.j.chest.getWorldPosition(V()), N = g.j.neck.getWorldPosition(V()), np = nosePos(g), mp = g.mouthPos();
  const organ = (col, op = 0.6) => new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.3, clearcoat: 1, emissive: col, emissiveIntensity: 0.35, transparent: true, opacity: op });
  const lungs = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), organ(0xff8fa8, 0.5)); m.scale.set(0.85, 1.4, 0.8); m.position.copy(C).add(V(s * 0.055, 0.12, 0.01)); scene.add(m); return m; });
  const path = [C.clone().add(V(0, 0.1, 0.01)), C.clone().add(V(0, 0.22, 0.02)), N.clone().add(V(0, 0.02, 0.02)), N.clone().add(V(0, 0.1, 0.03)), mp.clone().add(V(0, 0.0, -0.05)), np.clone().add(V(0, -0.01, -0.04)), np.clone().add(V(0, 0, -0.01))];
  const pipe = tubeAlong(path, 0.009, organ(0xffb0c0, 0.55), 160); pipe.renderOrder = 3; scene.add(pipe);
  const hd = g.head.head;
  const ears = [-1, 1].map(s => { const drum = new THREE.Mesh(new THREE.CircleGeometry(0.012, 24), new THREE.MeshPhysicalMaterial({ color: 0xffc0a0, emissive: 0xff6040, emissiveIntensity: 0.4, side: THREE.DoubleSide, transparent: true, opacity: 0.9 })); drum.position.copy(hd.localToWorld(V(s * 0.085, 0.045, -0.005))); drum.lookAt(drum.position.clone().add(V(s, 0, 0))); scene.add(drum); return drum; });
  const tubes = [-1, 1].map(s => { const t = tubeAlong([mp.clone().add(V(0, 0.01, -0.06)), hd.localToWorld(V(s * 0.04, 0.04, -0.02)), hd.localToWorld(V(s * 0.08, 0.045, -0.005))], 0.004, organ(0xffb0c0, 0.5), 40); scene.add(t); return t; });
  return { g, C, N, np, mp, pipe, lungs, ears, tubes };
}
const xrayStage = makeStage => { const scene = makeStage({ shadowSize: 2 }); const u = scene.userData.sky.material.uniforms; u.top.value.set(0x031326); u.mid.value.set(0x07324e); u.horizon.value.set(0x0d5b80); u.floorC.value.set(0x041a2a); return scene; };

// ============ 2: air blasts up at 160 km/h ============
function s_air({ makeStage }) {
  const scene = xrayStage(makeStage); const X = xrayGirl(scene);
  const ball = airBall(0xbfefff, 0.025); scene.add(ball);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const u = range(t, 0.25, 1.3);
    X.lungs.forEach(l => l.scale.set(0.85 * (1 - 0.25 * u), 1.4 * (1 - 0.25 * u), 0.8));
    ball.place(X.pipe.curve, easeIn(u) * 0.86, 1 + 0.3 * Math.sin(t * 20));
    const tgt = X.pipe.curve.getPointAt(Math.min(0.86, easeIn(u) * 0.86));
    lookFrom(c, tgt.clone().lerp(X.N, 0.5), lerp(1.4, 1.1, u), 0.5 - t * 0.15, 0.05, 32);
    if (u > 0.2) addShake(c, t, 1.5, 3);
    return { bloom: 1.5, exposure: 1.1 };
  } };
}

// ============ 3: nowhere to go: slams into the closed nose and mouth, bounces ============
function s_trap({ makeStage }) {
  const scene = xrayStage(makeStage); const X = xrayGirl(scene);
  const ball = airBall(0xffd0a0, 0.02); scene.add(ball);
  const stopN = glow(0xff3030, 0.12), stopM = glow(0xff3030, 0.12); stopN.position.copy(X.np); stopM.position.copy(X.mp).add(V(0, 0, 0.01)); scene.add(stopN, stopM);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const hits = [0.35, 0.85, 1.3, 1.7];
    let u = 0.86, flashK = 0;
    for (const h of hits) { const d = t - h; if (d > -0.25 && d < 0.25) { u = 0.86 + 0.13 * (1 - Math.abs(d) / 0.25); } if (d >= 0 && d < 0.2) flashK = Math.max(flashK, 1 - d / 0.2); }
    ball.place(X.pipe.curve, u, 1.2);
    stopN.scale.setScalar(0.1 + 0.25 * flashK); stopM.scale.setScalar(0.1 + 0.25 * flashK);
    const hp = X.g.headPos();
    lookFrom(c, hp.clone().add(V(0, -0.08, 0.02)), lerp(0.85, 0.72, t / D(3)), 1.0 - t * 0.1, 0.05, 30);
    addShake(c, t, 2 * flashK, 4);
    return { bloom: 1.5, exposure: 1.1, flash: [255, 60, 40, 0.18 * flashK] };
  } };
}

// ============ 4: pressure 20x (gauge) ============
function s_gauge({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const ga = gauge(0.32); ga.position.set(0, 1.25, 0); scene.add(ga);
  const g = makePerson(GIRL); g.root.position.set(0.55, 0, -0.9); g.root.rotation.y = -0.4; scene.add(g.root);
  const c = cam(34);
  const tw = w('twenty', 'l5', 4, 0.6);
  return { scene, camera: c, update(t) {
    const v = kf(t, [[0, 0.08], [tw - 0.3, 0.55], [tw, 0.98], [D(4), 0.95]]) + (t > tw ? 0.02 * Math.sin(t * 40) : 0);
    ga.set(v);
    relax(g, t, {}); pinch(g, 1); g.setFace({ puff: 1, wide: 1, brow: 1 }); strain(g, 1);
    const u = easeInOut(t / D(4));
    place(c, [lerp(-0.25, 0.05, u), lerp(1.35, 1.27, u), lerp(1.25, 0.98, u)], [0.05, 1.22, 0]);
    if (t > tw) addShake(c, t, 2.5, 5);
    return { flash: t > tw ? [255, 30, 30, 0.1 + 0.06 * Math.sin(t * 14)] : null };
  } };
}

// ============ 5: into your ears (eardrum bulges) ============
function s_ear({ makeStage }) {
  const scene = xrayStage(makeStage); const X = xrayGirl(scene);
  const ball = airBall(0xffd0a0, 0.01); scene.add(ball);
  const eg = glow(0xff4030, 0.05); scene.add(eg);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const u = range(t, 0.1, 1.1);
    ball.place(X.tubes[1].curve, easeIn(u), 1);
    const b = easeOut(range(t, 0.9, 1.4));
    X.ears.forEach(d => { d.scale.set(1 + 0.3 * b, 1 + 0.3 * b, 1); d.material.emissiveIntensity = 0.4 + 1.6 * b; });
    const e = X.ears[1].position; eg.position.copy(e); eg.scale.setScalar(0.03 + 0.12 * b * (0.7 + 0.3 * Math.sin(t * 18)));
    lookFrom(c, e.clone().add(V(-0.05, 0, 0)), lerp(0.7, 0.5, easeInOut(t / D(5))), 1.25, 0.1, 30);
    return { bloom: 1.5, exposure: 1.1 };
  } };
}

// ============ 6: tiny blood vessels in the eyes ============
function s_eye({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const F = fernTexture({ skin: '#f7f2ee', seed: 21 });
  const eye = new THREE.Mesh(new THREE.SphereGeometry(0.3, 64, 48), new THREE.MeshPhysicalMaterial({ map: F.tex, roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05 }));
  eye.position.set(0, 1.2, 0); eye.rotation.y = -Math.PI / 2 - 0.5; scene.add(eye);
  const iris = new THREE.Mesh(new THREE.SphereGeometry(0.301, 64, 32, 0, Math.PI * 2, 0, 0.42), new THREE.MeshPhysicalMaterial({ color: 0x3f8f4a, roughness: 0.3, clearcoat: 1 })); iris.rotation.x = Math.PI / 2; iris.position.copy(eye.position); scene.add(iris);
  const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.302, 64, 32, 0, Math.PI * 2, 0, 0.18), new THREE.MeshPhysicalMaterial({ color: 0x050505, roughness: 0.1, clearcoat: 1 })); pupil.rotation.x = Math.PI / 2; pupil.position.copy(eye.position); scene.add(pupil);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    F.draw(easeOut(range(t, 0.2, D(6))));
    const u = easeInOut(t / D(6));
    place(c, [lerp(0.45, 0.3, u), lerp(1.4, 1.32, u), lerp(1.35, 1.15, u)], [0.0, 1.2, 0.0]);
    return { bloom: 0.4, flash: [255, 0, 0, 0.05 * range(t, 0.5, D(6))] };
  } };
}

// ============ 7: 2018: a man in England holds in a sneeze (car) ============
function s_man({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); teal(scene);
  const car = carInterior(); scene.add(car);
  const m = makePerson(MAN); scene.add(m.root);
  const c = cam(32);
  const hold = w('held', 'l8', 7, 0.6);
  return { scene, camera: c, update(t) {
    relax(m, t, { drop: -0.45, lHip: [-1.45, 0, 0.08], rHip: [-1.45, 0, -0.08], lKn: [1.4, 0, 0], rKn: [1.4, 0, 0], lSh: [-0.9, 0, 0.2], lEl: [-0.6, 0, 0] });
    m.setHand('l', 'hold');
    pinch(m, range(t, hold - 0.3, hold));
    const k = range(t, hold, hold + 0.4);
    m.setFace({ blink: t < hold ? 0.3 * Math.pow(Math.max(0, Math.sin(t * 8)), 6) : 0, puff: k, wide: k, brow: 0.3 + 0.7 * k, o: t < hold ? 0.2 : 0 });
    strain(m, k * 0.8);
    const hp = m.headPos();
    const u = easeInOut(t / D(7));
    place(c, [lerp(0.55, 0.3, u), hp.y + 0.05, lerp(1.0, 0.7, u)], [hp.x, hp.y - 0.12, hp.z]);
    if (k > 0) addShake(c, t, 1.5 * k, 6);
    return {};
  } };
}

// ============ 8: tore a hole in the back of his throat (x-ray) ============
function s_tear({ makeStage }) {
  const scene = xrayStage(makeStage);
  const m = makePerson(MAN); scene.add(m.root);
  relax(m, 0, {}); m.setFace({ puff: 1, wide: 1, brow: 1 }); m.root.updateMatrixWorld(true); toXray(m.root, 0x7fe8ff);
  const N = m.j.neck.getWorldPosition(V()), mp = m.mouthPos();
  const organ = new THREE.MeshPhysicalMaterial({ color: 0xff8fa8, roughness: 0.3, clearcoat: 1, emissive: 0xff8fa8, emissiveIntensity: 0.35, transparent: true, opacity: 0.6 });
  const pipe = tubeAlong([N.clone().add(V(0, -0.12, 0.01)), N.clone().add(V(0, 0.05, -0.005)), mp.clone().add(V(0, 0.0, -0.06)), mp.clone().add(V(0, 0.01, -0.01))], 0.02, organ, 80); scene.add(pipe);
  const cp = N.clone().add(V(0, 0.07, -0.025));
  const pts = []; for (let i = 0; i <= 8; i++) pts.push(cp.clone().add(V((i % 2 ? 0.006 : -0.006), -0.03 + i * 0.0075, 0)));
  const crack = currentPath(pts, { radius: 0.0035, color: 0xff2030, speed: 0, dash: 1 }); scene.add(crack);
  const bl = glow(0xff1020, 0.06); bl.position.copy(cp); scene.add(bl);
  const ball = airBall(0xffd0a0, 0.02); scene.add(ball);
  const c = cam(28);
  const tear = w('tore', 'l9', 8, 0.3);
  return { scene, camera: c, update(t) {
    ball.place(pipe.curve, range(t, 0, tear) * 0.45, t < tear + 0.1 ? 1 : 0.001);
    const k = easeOut(range(t, tear, tear + 0.35));
    crack.update(0, k);
    bl.scale.setScalar(0.02 + 0.1 * k * (0.7 + 0.3 * Math.sin(t * 15)));
    lookFrom(c, cp, lerp(0.42, 0.26, easeInOut(t / D(8))), 1.2, 0.1, 28);
    if (t > tear) addShake(c, t, 3 * Math.exp(-(t - tear) * 3), 7);
    return { bloom: 1.6, exposure: 1.05, flash: t > tear ? [255, 20, 30, 0.3 * Math.exp(-(t - tear) * 4)] : null };
  } };
}

// ============ 9: a week in hospital ============
function s_hosp({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5, sunDir: [2, 6, 3] });
  const u0 = scene.userData.sky.material.uniforms; u0.top.value.set(0x9fd8e8); u0.mid.value.set(0xc9eef5); u0.horizon.value.set(0xe9f8fb); u0.floorC.value.set(0xdfe8ec);
  const bed = hospitalBed(); scene.add(bed);
  const m = makePerson({ ...MAN, shirt: 0xbfe3f0, trim: 0xbfe3f0 }); m.root.rotation.x = -Math.PI / 2 + 0.12; m.root.position.set(0, 0.8, 0.95); scene.add(m.root);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.9, 12), new THREE.MeshPhysicalMaterial({ color: 0xcfd6de, metalness: 1, roughness: 0.25 })); pole.position.set(-0.7, 0.95, -0.9); scene.add(pole);
  const bag = new THREE.Mesh(new THREE.SphereGeometry(0.08, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xf6f1d8, transparent: true, opacity: 0.8, roughness: 0.1 })); bag.scale.set(1, 1.5, 0.5); bag.position.set(-0.7, 1.75, -0.9); scene.add(bag);
  const scr = ekgScreen(0.42, 0.24); scr.position.set(0.75, 1.45, -1.05); scr.rotation.y = -0.5; scene.add(scr);
  let tube = null;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    relax(m, t, { lSh: [0, 0, 0.2], rSh: [0, 0, -0.2] });
    m.setFace({ worry: 0.8, brow: 0.6, smile: -0.4, blink: blinkAt(t, [0.8, 2.0]), look: [-0.3, 0] });
    if (!tube) { m.root.updateMatrixWorld(true); const np = m.head.head.localToWorld(V(0.012, 0.0, 0.118)); tube = tubeAlong([np, np.clone().add(V(-0.2, 0.15, 0.1)), V(-0.55, 1.4, -0.7), V(-0.7, 1.62, -0.9)], 0.005, new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.7 }), 60); scene.add(tube); }
    scr.draw(t);
    const hp = m.headPos(); const u = easeInOut(t / D(9));
    place(c, [lerp(0.45, 0.3, u), lerp(2.0, 1.75, u), lerp(0.9, 0.35, u)], [hp.x + 0.1, hp.y, hp.z + 0.1]);
    return { exposure: 1.05 };
  } };
}

// ============ 10: so next time, let it out (pre-sneeze) ============
function s_let({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.2, D(10)));
    relax(g, t, { neck: [-0.3 * k, 0, 0], head: [-0.2 * k, 0, 0], spine: [-0.1 * k, 0, 0] });
    pinch(g, 1 - range(t, 0, 0.5));
    g.setFace({ blink: 0.5 + 0.5 * k, o: 0.3 + 0.5 * k, jaw: 0.3 * k, brow: 0.6 * k, look: [0, 0.4] });
    const hp = g.headPos();
    place(c, [0.25, hp.y - 0.1, lerp(1.0, 0.75, k)], [hp.x, hp.y - 0.08, hp.z]);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 11: into a tissue, or your elbow (sneeze + droplets, relief) ============
function s_elbow({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); teal(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const dr = droplets(180, { speed: 1.6, spread: 0.9, size: 0.004 }); scene.add(dr);
  const c = cam(32);
  const sn = w('elbow', 'l12', 11, 0.6) - 0.25;
  return { scene, camera: c, update(t) {
    const up = easeOut(range(t, 0, 0.35));
    const snz = t > sn ? Math.exp(-(t - sn) * 5) : 0;
    relax(g, t, { neck: [0.45 * snz - 0.2 * (1 - up) * (t < sn ? 1 : 0), 0, 0], head: [0.3 * snz, 0, 0], spine: [0.25 * snz, 0, 0] });
    const mp = g.mouthPos(); const sh = g.j.lSh.getWorldPosition(V());
    // left elbow comes up in front of the face, forearm across the mouth
    kidArm(g, 'l', mp.clone().add(V(-0.13, -0.02, 0.07)).lerp(sh.clone().add(V(0, -0.35, 0.1)), 1 - up), mp.clone().add(V(0.2, -0.05, 0.35)));
    g.setHand('l', 'fist');
    const after = range(t, sn + 0.5, sn + 0.9);
    g.setFace({ blink: t < sn + 0.25 ? 1 : blinkAt(t, [sn + 1.2]), o: t < sn ? 0.6 : 0, jaw: t < sn ? 0.4 : 0, smile: 0.7 * after, brow: 0.5 * (1 - after), look: [0, 0] });
    dr.update(t - sn, mp.clone().add(V(0, -0.01, 0.02)), V(0.6, 0.1, 0.6));
    const hp = g.headPos(); const u = easeInOut(t / D(11));
    place(c, [lerp(-0.45, -0.3, u), hp.y - 0.04, lerp(0.75, 0.9, u)], [hp.x - 0.05, hp.y - 0.08, hp.z]);
    if (t > sn) addShake(c, t, 3 * snz, 8);
    return { flash: t > sn ? [255, 255, 255, 0.25 * Math.exp(-(t - sn) * 10)] : null };
  } };
}

const FN = [s_hold, s_swell, s_air, s_trap, s_gauge, s_ear, s_eye, s_man, s_tear, s_hosp, s_let, s_elbow];
export const INCUTS = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
