// "How Does a Red Light Know You Are Waiting?" — objects only (no people): night crossroads, copper loop, field, detector
import * as THREE from 'three';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { LOOP, nightSet, signalPole, signalHead, car, sawCuts, copperLoop, fieldLines, cabinet, screenCanvas, bicycle, bikeSymbol, glowAt } from './loopprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const w = (word, lid, i, frac = 0.4) => (WORD[`${word}@${lid}`] ?? (BEATS[i][0] + D(i) * frac)) - BEATS[i][0];
const A = (word, lid, i, frac) => BEATS[i][0] + w(word, lid, i, frac);

export const LABELS = [
  [0.1, BEATS[0][1] - 0.05, '2:00 AM', 84],
  [A('nobody', 'l3', 2, 0.1) + 0.2, BEATS[2][1] - 0.05, 'NO CAMERA?', 70],
  [A('black', 'l5', 4, 0.3), BEATS[4][1] - 0.05, 'SAW CUTS', 76],
  [A('copper', 'l6', 5, 0.5), BEATS[5][1] - 0.05, 'COPPER WIRE', 72],
  [A('thousands', 'l7', 6, 0.5), BEATS[6][1] - 0.05, '1000s OF TIMES A SECOND', 46],
  [A('magnetic', 'l8', 7, 0.5), BEATS[7][1] - 0.05, 'MAGNETIC FIELD', 64],
  [A('jumps', 'l10', 9, 0.75), BEATS[9][1] - 0.05, 'SIGNAL JUMPS', 70],
  [A('box', 'l11', 10, 0.2), BEATS[10][1] - 0.05, 'DETECTOR', 76],
  [A('little', 'l13', 12, 0.6), BEATS[12][1] - 0.05, 'TOO LITTLE METAL', 58],
  [BEATS[13][0] + D(13) * 0.25, BEATS[13][0] + D(13) * 0.55, 'STILL RED...', 70],
  [BEATS[13][0] + D(13) * 0.55, BEATS[13][1] - 0.05, '5 MINUTES LATER', 60],
  [A('symbol', 'l15', 14, 0.5), BEATS[14][1] - 0.05, 'STOP HERE, BIKES', 58],
];

const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const lookAt = (c, p, l) => place(c, p.toArray ? p.toArray() : p, l.toArray ? l.toArray() : l);
const lerpV = (a, b, u) => V(lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u));
const HEAD = V(1.75, 5.15, -14.05);
const CAR_STOP = 2.6;            // car centre z when stopped (engine sits over the loop)

// the whole crossroads, built once per shot
function world(makeStage, { withCar = true, carZ = CAR_STOP } = {}) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-6, 12, 6], sun: 0.6 });
  const set = nightSet(scene);
  const sig = signalPole([1.75, -1.75]); scene.add(sig.g);
  // cross-street signal on the near-left corner, facing the cross traffic (+x)
  const cpole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.13, 5.2, 12), new THREE.MeshStandardMaterial({ color: 0x5b6068, metalness: 0.7, roughness: 0.4 }));
  cpole.position.set(-4.4, 2.6, -2.2); scene.add(cpole);
  const cross = signalHead(); cross.position.set(-4.4, 4.6, -2.2); cross.rotation.y = Math.PI / 2; scene.add(cross); cross.userData.set('g');
  const cuts = sawCuts(); scene.add(cuts);
  const wire = copperLoop(); wire.visible = false; scene.add(wire);
  const field = fieldLines(); scene.add(field);
  const under = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshStandardMaterial({ color: 0x0a1424, emissive: 0x06142a, roughness: 1 }));
  under.rotation.x = -Math.PI / 2; under.position.set(LOOP.x, -0.12, LOOP.z); under.visible = false; scene.add(under);
  const cabi = cabinet(); cabi.position.set(5.2, 0.15, 0.6); cabi.rotation.y = -0.35; scene.add(cabi);
  let c1 = null;
  if (withCar) { c1 = car(0xc8321f); c1.position.set(LOOP.x, 0, carZ); scene.add(c1); }
  const xrayRoad = k => {    // see through the asphalt to the wire
    set.road.material.opacity = 1 - 0.72 * k; set.road.material.depthWrite = k < 0.5;
    wire.visible = under.visible = k > 0.01;
    cuts.visible = k < 0.98;
  };
  return { scene, set, sig, cross, cuts, wire, field, under, cabi, car: c1, xrayRoad };
}
const R = (W) => { W.sig.heads.forEach(h => h.userData.set('r')); W.cross.userData.set('g'); };
const G = (W) => { W.sig.heads.forEach(h => h.userData.set('g')); W.cross.userData.set('r'); };

// floating detector read-out (hologram card) used over the loop
function holo(scene) {
  const scr = screenCanvas(512, 300);
  const m = new THREE.MeshBasicMaterial({ map: scr.tex, transparent: true, opacity: 0.92, toneMapped: false, side: THREE.DoubleSide });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.88), m);
  const edge = new THREE.Mesh(new THREE.PlaneGeometry(1.58, 0.96), new THREE.MeshBasicMaterial({ color: 0x4dffa6, transparent: true, opacity: 0.35, toneMapped: false, side: THREE.DoubleSide }));
  edge.position.z = -0.005; p.add(edge);
  scene.add(p);
  return { p, scr, m };
}

// ============ 0: 2 AM, empty road, a car rolls up to the red ============
function s_arrive({ makeStage }) {
  const W = world(makeStage, { carZ: 14 });
  const c = cam(36);
  const stopT = D(0) * 0.78;
  return { scene: W.scene, camera: c, update(t) {
    R(W);
    const u = easeOut(range(t, 0, stopT));
    const z = lerp(16, CAR_STOP, u); W.car.position.z = z; W.car.userData.roll(16 - z);
    W.car.position.y = t > stopT ? 0.02 * Math.exp(-(t - stopT) * 6) * Math.sin((t - stopT) * 22) : 0;   // nose dip on the stop
    const k = easeInOut(t / D(0));
    lookAt(c, lerpV([1.95, 1.3, z + 8.5], [1.9, 1.75, CAR_STOP + 8.0], k), lerpV([1.7, 1.4, -10], [1.2, 3.4, -14], k));
    addShake(c, t, 1.2, 1);
    return { bloom: 1.1, exposure: 1.2 };
  } };
}

// ============ 1: three seconds... green ============
function s_green({ makeStage }) {
  const W = world(makeStage);
  const c = cam(30);
  const T = w('green', 'l2', 1, 0.8);
  return { scene: W.scene, camera: c, update(t) {
    if (t < T) R(W); else G(W);
    const u = easeInOut(t / D(1));
    lookAt(c, lerpV([1.2, 3.3, -8.6], [1.4, 3.9, -10.2], u), HEAD.clone().add(V(0, -0.1, 0)));
    addShake(c, t, 0.8, 2);
    return { bloom: 1.5, exposure: 1.0, dof: { focus: 6.5, aperture: 0.006, maxblur: 0.008 } };
  } };
}

// ============ 2: nobody around: who saw you? (look round the empty pole) ============
function s_who({ makeStage }) {
  const W = world(makeStage);
  const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    const u = easeInOut(t / D(2));
    lookAt(c, lerpV([2.2, 1.5, -9.4], [2.8, 1.5, -10.2], u), lerpV([0.6, 5.4, -14.2], [4.3, 5.0, -14.2], u));
    addShake(c, t, 1.4, 3);
    return { bloom: 1.2, exposure: 1.2 };
  } };
}

// ============ 3: not a camera, the road itself (dive down to the asphalt) ============
function s_dive({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    const u = easeInOut(range(t, 0.15, D(3) - 0.1));
    lookAt(c, lerpV([2.4, 5.4, -9.5], [3.2, 2.4, 5.4], u), lerpV([1.75, 5.0, -14], [LOOP.x, 0, LOOP.z], u));
    addShake(c, t, 1 + 2 * Math.sin(u * Math.PI), 4);
    return { bloom: 1.0, exposure: 1.2 };
  } };
}

// ============ 4: macro along the tar lines ============
function s_lines({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(42);
  const L = new THREE.PointLight(0xffc68a, 6, 5, 1.2); W.scene.add(L);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    const u = t / D(4);
    const x = LOOP.x - LOOP.s / 2;
    lookAt(c, V(x - 0.32, 0.2, lerp(3.4, 2.0, u)), V(x + 0.05, 0, lerp(1.6, 0.4, u)));
    L.position.set(x + 0.8, 0.9, lerp(2.4, 1.2, u));
    W.cuts.userData.tar.emissive.setRGB(0, 0, 0);
    return { bloom: 0.8, exposure: 1.15, dof: { focus: 1.0, aperture: 0.03, maxblur: 0.012 } };
  } };
}

// ============ 5: x-ray: a loop of copper wire ============
function s_wire({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(40);
  const T = w('loop', 'l6', 5, 0.4);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    const k = easeInOut(range(t, T - 0.35, T + 0.25));
    W.xrayRoad(k); W.wire.userData.run(t, 0);
    const u = easeInOut(t / D(5));
    lookAt(c, lerpV([3.6, 2.2, 4.6], [3.9, 3.2, 4.4], u), V(LOOP.x, -0.05, LOOP.z));
    return { bloom: 1.2, exposure: 1.1 };
  } };
}

// ============ 6: current races back and forth ============
function s_current({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(38);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    W.xrayRoad(1);
    W.wire.userData.run(t, easeOut(range(t, 0, 0.4)), 1.6);
    const a = lerp(0.55, 1.15, easeInOut(t / D(6)));
    lookAt(c, V(LOOP.x + Math.sin(a) * 2.6, 1.6, LOOP.z + Math.cos(a) * 2.6), V(LOOP.x, -0.05, LOOP.z));
    addShake(c, t, 0.8, 6);
    return { bloom: 1.6, exposure: 1.2 };
  } };
}

// ============ 7: an invisible magnetic field rises ============
function s_field({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(38);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    W.xrayRoad(0.75);
    W.wire.userData.run(t, 0.8, 1.6);
    const k = easeOut(range(t, 0.1, 1.2));
    W.field.userData.set(t, k);
    W.field.scale.set(1, lerp(0.2, 1, k), 1);
    const u = easeInOut(t / D(7));
    lookAt(c, lerpV([5.2, 0.9, 4.8], [4.8, 1.5, 5.6], u), V(LOOP.x, 0.45, LOOP.z));
    return { bloom: 1.5, exposure: 1.2 };
  } };
}

// ============ 8: your car rolls in: a ton of steel ============
function s_car({ makeStage }) {
  const W = world(makeStage, { carZ: 10 });
  const c = cam(36);
  const stopT = D(8) * 0.7;
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    W.xrayRoad(0.75); W.wire.userData.run(t, 0.8, 1.6); W.field.userData.set(t, 1, 0);
    const u = easeOut(range(t, 0, stopT));
    const z = lerp(10, CAR_STOP, u); W.car.position.z = z; W.car.userData.roll(10 - z);
    W.car.userData.xray(easeInOut(range(t, 0.2, 0.8)));
    lookAt(c, V(lerp(-2.2, -2.8, easeInOut(t / D(8))), 2.3, -4.6), V(LOOP.x, 0.5, lerp(5.5, 2.4, u)));
    addShake(c, t, 1, 7);
    return { bloom: 1.3, exposure: 1.2 };
  } };
}

// ============ 9: the steel pushes back; the signal jumps ============
function s_jump({ makeStage }) {
  const W = world(makeStage);
  const H = holo(W.scene);
  const c = cam(38);
  const tP = w('pushes', 'l10', 9, 0.2), tJ = w('jumps', 'l10', 9, 0.8);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    W.xrayRoad(0.75); W.wire.userData.run(t, 0.8, 1.6);
    W.car.userData.xray(1);
    const sq = easeInOut(range(t, tP - 0.1, tP + 0.5));
    W.field.userData.set(t, 1, sq);
    const lv = 0.18 + 0.62 * easeOut(range(t, tJ - 0.15, tJ + 0.1));
    for (let i = 0; i < 2; i++) H.scr.draw(t, lv, t > tJ ? 'CAR!' : 'LOOP SIGNAL', t > tJ ? '#ffd23d' : '#4dffa6');
    const u = easeInOut(t / D(9));
    lookAt(c, lerpV([-2.8, 2.3, -4.6], [-2.4, 2.6, -5.4], u), V(1.5, 1.2, 2.0));
    H.p.position.set(-0.4, 2.3, 0.6); H.p.lookAt(c.position);
    if (t > tJ) addShake(c, t, 2 * Math.exp(-(t - tJ) * 4), 9);
    return { bloom: 1.4, exposure: 1.2 };
  } };
}

// ============ 10: a box on the corner sees it: car waiting ============
function s_cabinet({ makeStage }) {
  const W = world(makeStage);
  const c = cam(38);
  const tD = w('jump', 'l11', 10, 0.55);
  return { scene: W.scene, camera: c, update(t) {
    R(W);
    const cb = W.cabi.userData;
    cb.door.rotation.y = -1.9 * easeOut(range(t, 0.05, 0.6));
    const det = t > tD;
    cb.scr.draw(t, det ? 0.8 : 0.2, det ? 'CAR WAITING' : 'LANE 1', det ? '#ffd23d' : '#4dffa6');
    cb.glowL.intensity = det ? 2.2 : 0.8;
    const u = easeInOut(t / D(10));
    const tgt = W.cabi.localToWorld(V(0, 1.05, 0.35));
    const pos = W.cabi.localToWorld(V(lerp(-0.6, -0.2, u), lerp(1.5, 1.3, u), lerp(3.4, 2.3, u)));
    lookAt(c, pos, tgt);
    if (det) addShake(c, t, 1.5 * Math.exp(-(t - tD) * 4), 10);
    return { bloom: 1.2, exposure: 1.1 };
  } };
}

// ============ 11: ends the other green, gives it to you (high angle) ============
function s_switch({ makeStage }) {
  const W = world(makeStage);
  const c = cam(40);
  const tEnd = w('ends', 'l12', 11, 0.2), tGive = w('gives', 'l12', 11, 0.65);
  const cg = glowAt(0x18ff8a, 3); cg.position.set(-4.4, 4.6, -2.2); W.scene.add(cg);
  const mg = glowAt(0xff2a1a, 3.4); mg.position.copy(HEAD); W.scene.add(mg);
  return { scene: W.scene, camera: c, update(t) {
    const crossState = t < tEnd ? 'g' : t < tGive - 0.25 ? 'y' : 'r';
    W.cross.userData.set(crossState);
    cg.material.color.set(crossState === 'g' ? 0x18ff8a : crossState === 'y' ? 0xffb000 : 0xff2a1a);
    if (t < tGive) R(W); else G(W);
    mg.material.color.set(t < tGive ? 0xff2a1a : 0x18ff8a);
    const u = easeInOut(t / D(11));
    lookAt(c, lerpV([7, 13, 10], [6, 12, 8.5], u), V(0.8, 1.0, -5));
    return { bloom: 1.5, exposure: 1.1 };
  } };
}

// ============ 12: a bicycle has so little metal ============
function s_bike({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const bk = bicycle(); bk.position.set(2.25, 0, LOOP.z + 0.1); W.scene.add(bk);
  const H = holo(W.scene);
  const c = cam(38);
  return { scene: W.scene, camera: c, update(t) {
    R(W);
    const k = easeInOut(range(t, 0.2, 0.8));
    W.xrayRoad(0.7 * k); W.wire.userData.run(t, 0.8 * k, 1.6); W.field.userData.set(t, 0.5 * k, 0.06);
    for (let i = 0; i < 2; i++) H.scr.draw(t, 0.18 + 0.04 * Math.sin(t * 9), 'LOOP SIGNAL', '#4dffa6');
    const u = easeInOut(t / D(12));
    lookAt(c, lerpV([4.4, 0.8, 4.9], [3.9, 1.1, 4.4], u), V(1.6, 0.75, 1.8));
    H.p.position.set(0.5, 1.35, 0.6); H.p.lookAt(c.position); H.m.opacity = 0.92 * k;
    return { bloom: 1.3, exposure: 1.1 };
  } };
}

// ============ 13: the loop never sees it: red stays red ============
function s_wait({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const bk = bicycle(); bk.position.set(2.25, 0, LOOP.z + 0.1); W.scene.add(bk);
  const c = cam(34);
  return { scene: W.scene, camera: c, update(t) {
    R(W);
    const u = easeInOut(t / D(13));
    lookAt(c, lerpV([3.3, 1.0, 4.6], [3.0, 0.9, 4.2], u), lerpV([2.2, 0.6, 1.8], [1.6, 4.6, -14], easeInOut(range(t, 0.3, D(13) * 0.5))));
    addShake(c, t, 0.6, 13);
    return { bloom: 1.3, exposure: 1.1 };
  } };
}

// ============ 14: some roads paint this symbol on top of the wire ============
function s_symbol({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const sym = bikeSymbol(); W.scene.add(sym);
  const c = cam(40);
  const T = w('symbol', 'l15', 14, 0.5);
  return { scene: W.scene, camera: c, update(t) {
    R(W);
    const k = easeOut(range(t, T - 0.25, T + 0.2));
    sym.material.opacity = k; sym.scale.setScalar(lerp(1.35, 1, k));
    const g = 0.4 + 0.6 * Math.max(0, Math.sin(t * 3));
    W.xrayRoad(0.35); W.wire.userData.run(t, 0.5 * g, 1.2);
    const u = easeInOut(t / D(14));
    lookAt(c, V(LOOP.x + 0.05, lerp(5.2, 3.8, u), LOOP.z + 1.2), V(LOOP.x, 0, LOOP.z - 0.1));
    return { bloom: 1.2, exposure: 1.15 };
  } };
}

// ============ 15: stop right on it: the road knows -> green ============
function s_knows({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const sym = bikeSymbol(); sym.material.opacity = 1; W.scene.add(sym);
  const bk = bicycle(); bk.position.set(LOOP.x, 0, LOOP.z); W.scene.add(bk);
  const c = cam(36);
  const tK = w('knows', 'l16', 15, 0.6);
  return { scene: W.scene, camera: c, update(t) {
    if (t < tK) R(W); else G(W);
    W.field.userData.set(t, 0.8, t > tK - 0.3 ? 0.5 : 0.1);
    const u = easeInOut(range(t, 0.2, tK + 0.2));
    lookAt(c, lerpV([3.3, 0.7, 4.6], [2.7, 1.0, 5.4], u), lerpV([LOOP.x, 0.4, LOOP.z], [1.75, 4.8, -14], u));
    if (t > tK) addShake(c, t, 1.5 * Math.exp(-(t - tK) * 4), 15);
    return { bloom: 1.5, exposure: 1.2 };
  } };
}

// ============ 16: look down. seen the lines? ============
function s_end({ makeStage }) {
  const W = world(makeStage, { withCar: false });
  const c = cam(40);
  return { scene: W.scene, camera: c, update(t) {
    G(W);
    const g = 0.5 + 0.5 * Math.sin(t * 5);
    W.cuts.userData.tar.emissive.setRGB(0.1 * g, 0.55 * g, 1.0 * g);
    const u = easeInOut(t / D(16));
    lookAt(c, lerpV([2.9, 0.6, 4.4], [4.6, 5.2, 8.4], u), lerpV([LOOP.x, 0, LOOP.z], [1.2, 0.4, -2], u));
    return { bloom: 1.5, exposure: 1.1 };
  } };
}

const FN = [s_arrive, s_green, s_who, s_dive, s_lines, s_wire, s_current, s_field, s_car, s_jump, s_cabinet, s_switch, s_bike, s_wait, s_symbol, s_knows, s_end];
export const INCUTS = {};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
