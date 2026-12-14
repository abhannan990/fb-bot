// "Why Chip Bags Are Half Air" — three.js reel (grandpa + night-shift snack factory + cartoon gas molecules), timed to the voice
// Look for this reel: sunny yellow studio for grandpa, NIGHT-BLUE factory with warm lamps, molecules with little faces.
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { conveyor, calendar } from './cherryprops.js';
import { chipBag, chip, mol, fryer, weigher, bagger, truck, airPie, steelM } from './chipsprops.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('rip@l1', 0, 0.6), BEATS[1][0] - 0.05, 'RIP-OFF?!', 84],
  [A('normal@l2', 1, 0.5), BEATS[2][0] - 0.05, 'NOT NORMAL AIR', 56],
  [A('nitrogen@l5', 4, 0.6), BEATS[5][0] - 0.05, 'NITROGEN', 84],
  [A('oxygen@l6', 5, 0.4), BEATS[6][0] - 0.05, 'OXYGEN OUT', 72],
  [A('stale@l7', 6, 0.7), BEATS[7][0] - 0.05, 'STALE', 96],
  [A('fresh@l8', 7, 0.6), BEATS[8][0] - 0.05, 'FRESH FOR MONTHS', 52],
  [A('pillow@l9', 8, 0.6), BEATS[9][0] - 0.05, 'PILLOW', 92],
  [A('nitrogen@l11', 10, 0.6), BEATS[11][0] - 0.05, '78% NITROGEN', 64],
];
export const GRANDPA = { kind: 'man', skin: SKIN.tan, hair: 0xdedede, hairStyle: 'short', shirt: 0x2f6b3a, trim: 0xf2e6c8, pants: 0x5a4632, shoes: 0x3a2a1a, sleeves: 'long', eyes: 0x4a3322 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
const SUNNY = s => skyCols(s, 0xff8a00, 0xffb21a, 0xffe27a, 0xfff2c0);     // grandpa studio
const NIGHT = s => skyCols(s, 0x050a24, 0x0e1f5a, 0x2a4a9a, 0x1a2238);     // night-shift factory
const LAB = s => skyCols(s, 0x0a0a2a, 0x1a1060, 0x5a2aa0, 0x120a30);       // molecule world (purple)
const ROAD = s => skyCols(s, 0x2a7fe0, 0x6ab4ff, 0xd0ecff, 0xbfc6cc);
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.4 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }
function placeF(f, c, pos, tgt) { const P = V(...pos), T = V(...tgt); place(c, T.clone().add(P.sub(T).multiplyScalar(f)).toArray(), tgt); }
// night factory: dark floor, warm hanging lamps
function nightFactory(scene) {
  NIGHT(scene); floor(scene, 0x2a3348);
  for (let i = -2; i <= 2; i++) { const l = new THREE.PointLight(0xffc070, 1.0, 2.5); l.position.set(i * 1.2, 2.2, 0.3); scene.add(l);
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.1, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xffcc00, side: THREE.DoubleSide, emissive: 0x553300 })); shade.position.set(i * 1.2, 2.25, 0.3); scene.add(shade);
    const bulb = glow(0xffd08a, 0.12); bulb.position.set(i * 1.2, 2.2, 0.3); scene.add(bulb); }
}
// hold a bag in both hands in front of the chest
function holdBag(p, bag, lift = 0, spread = 0) {
  p.root.updateMatrixWorld(true);
  const hp = p.headPos(), c = hp.clone().add(V(0, -0.42 + lift, 0.3));
  ikArm(p, 'l', c.clone().add(V(bag.W * 0.5 + spread, bag.H * 0.3, 0)), hp.clone().add(V(0.6, -0.7, -0.1)), V(0, 1, 0.2));
  ikArm(p, 'r', c.clone().add(V(-bag.W * 0.5 - spread, bag.H * 0.3, 0)), hp.clone().add(V(-0.6, -0.7, -0.1)), V(0, 1, 0.2));
  bag.position.copy(c);
  return c;
}

// ============ 0: grandpa opens a bag -> half empty, rip-off ============
function s_open({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene);
  const m = makePerson(GRANDPA); scene.add(m.root);
  const bag = chipBag(0.8); scene.add(bag);
  const pop = W('open@l1', 0, 0.25) + 0.1, look = W('half@l1', 0, 0.55);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const tug = easeOut(range(t, pop - 0.2, pop));
    relax(m, t, { neck: [0.1 + 0.25 * range(t, pop, look), 0, 0], spine: [0.05 * range(t, pop, look), 0, 0] });
    m.setHand('l', 'pinch'); m.setHand('r', 'pinch');
    holdBag(m, bag, 0.02, tug * 0.03);
    bag.open(tug); bag.puff(1 - 0.12 * tug);
    const dis = range(t, look, look + 0.3);
    m.setFace({ brow: 0.3 - 1.1 * dis, smile: 0.4 - 0.9 * dis, worry: dis * 0.4, look: [0, -0.7 * range(t, pop, look)], jaw: dis * 0.05, wide: range(t, pop, pop + 0.2) * (1 - dis), blink: blinkAt(t, [0.25, look + 0.5]) });
    const hp = m.headPos(), k = easeOut(t / D(0));
    place(c, [lerp(0.35, 0.15, k), hp.y - 0.12, hp.z + lerp(1.45, 1.2, k)], [hp.x, hp.y - 0.2, hp.z]);
    if (t > pop && t < pop + 0.4) addShake(c, t, 1.5, 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

// ============ 1: x-ray bag: chips at the bottom, the top half full of gas (not air) ============
function s_xbag({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); LAB(scene);
  const bag = chipBag(2.6); bag.position.y = 0.6; scene.add(bag);
  bag.body.material = new THREE.MeshPhysicalMaterial({ color: 0xffe27a, transparent: true, opacity: 0.16, roughness: 0.1, depthWrite: false, side: THREE.DoubleSide });
  const R = rng(5), chips = [], gas = [];
  for (let i = 0; i < 22; i++) { const c_ = chip(0.05, i + 1); c_.position.set((R() - 0.5) * bag.W * 0.7, 0.6 - bag.H * 0.42 + R() * bag.H * 0.22, (R() - 0.5) * bag.T * 0.5); c_.rotation.set(R() * 3, R() * 3, R() * 3); scene.add(c_); chips.push(c_); }
  for (let i = 0; i < 18; i++) { const g = mol('N2', 0.028); g.userData.p = V((R() - 0.5) * bag.W * 0.7, 0.6 + R() * bag.H * 0.4 - bag.H * 0.05, (R() - 0.5) * bag.T * 0.4); g.userData.ph = R() * 6; scene.add(g); gas.push(g); }
  const gl = glow(0x3b7bff, 0.0); gl.position.set(0, 0.6 + bag.H * 0.2, 0); scene.add(gl);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const on = easeOut(range(t, 0.2, 0.8));
    gas.forEach(g => { const p = g.userData.p, ph = g.userData.ph; g.position.set(p.x + Math.sin(t * 1.5 + ph) * 0.03, p.y + Math.cos(t * 1.2 + ph) * 0.03, p.z); g.rotation.set(0, Math.sin(t + ph) * 0.4, Math.sin(t * 0.7 + ph) * 0.3); g.scale.setScalar(on); });
    gl.scale.setScalar(on * (0.5 + 0.05 * Math.sin(t * 8)));
    const k = smooth(t / D(1));
    place(c, [lerp(0.5, 0.2, k), 0.7, lerp(1.6, 1.3, k)], [0, 0.62, 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 2: potato slices fry in a river of hot oil ============
function s_fry({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); nightFactory(scene);
  const fr = fryer(4, 0.7); fr.position.y = 0.6; scene.add(fr);
  const R = rng(7), chips = [];
  for (let i = 0; i < 46; i++) { const c_ = chip(0.04, i + 3); c_.userData = { x: R() * 4, z: (R() - 0.5) * 0.55, ph: R() * 6 }; c_.rotation.set(-Math.PI / 2 + (R() - 0.5) * 0.4, 0, R() * 6); scene.add(c_); chips.push(c_); }
  const bub = sparks(90, { speed: 0.12, spread: 1, gravity: 0.15, life: 0.5, color: [1, 0.9, 0.6], size: 0.012, seed: 3, dir: V(0, 1, 0) }); bub.position.set(0, 0.86, 0); scene.add(bub);
  const steam = sparks(30, { speed: 0.2, spread: 0.6, gravity: 0.3, life: 1.2, color: [0.7, 0.7, 0.8], size: 0.012, seed: 4, dir: V(0, 1, 0) }); steam.position.set(0, 0.9, -0.2); scene.add(steam);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    fr.update(t);
    chips.forEach(c_ => { const u = c_.userData; const x = ((u.x + t * 0.35) % 4) - 2; c_.position.set(x, 0.6 + fr.oilY + 0.006 + Math.sin(t * 6 + u.ph) * 0.004, u.z); c_.stale(-0.2 * clamp((x + 2) / 4)); c_.material.color.offsetHSL(0, 0, 0); });
    bub.update(t % 0.5); steam.update(t % 1.5);
    const k = smooth(t / D(2));
    place(c, [lerp(-0.9, -0.5, k), lerp(1.4, 1.2, k), lerp(1.2, 0.9, k)], [lerp(-0.2, 0.1, k), 0.85, 0]);
    return { bloom: 0.15, exposure: 0.8 };
  } };
}

// ============ 3: salted, tumble into a multihead weigher ============
function s_weigh({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); nightFactory(scene);
  const wg = weigher(14, 0.38); wg.position.y = 1.0; scene.add(wg);
  const R = rng(9), falling = [];
  for (let i = 0; i < 30; i++) { const c_ = chip(0.035, i + 30); scene.add(c_); falling.push([c_, R() * 6, R()]); }
  const salt = sparks(80, { speed: 0.05, spread: 0.4, gravity: -1.5, life: 0.6, color: [1, 1, 1], size: 0.008, seed: 2, dir: V(0, -1, 0) }); salt.position.set(0, 1.75, 0); scene.add(salt);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    wg.rotation.y = Math.sin(t * 0.8) * 0.1;
    falling.forEach(([c_, ph, r], i) => { const u = ((t * 0.9 + i / 30) % 1); const a = ph + u * 2; c_.position.set(Math.cos(a) * 0.28 * (1 - u), 1.7 - u * 0.4, Math.sin(a) * 0.28 * (1 - u)); c_.rotation.set(t * 3 + ph, t * 2, 0); });
    for (let i = 0; i < 14; i++) wg.light(i, Math.floor(t * 6 + i * 3) % 5 === 0);
    salt.update(t % 0.6);
    const k = smooth(t / D(3));
    place(c, [lerp(0.9, 0.5, k), lerp(1.75, 1.6, k), lerp(1.6, 1.2, k)], [0, 1.25, 0]);
    return { bloom: 0.15, exposure: 0.8 };
  } };
}

// ============ 4: bagger seals the bag and blasts in nitrogen; the bag puffs up ============
function s_bagger({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); nightFactory(scene);
  const S = 1.6, bg = bagger(S); scene.add(bg);
  const bag = chipBag(0.95); scene.add(bag);
  const jet = sparks(80, { speed: 0.8, spread: 0.15, gravity: 0, life: 0.25, color: [0.4, 0.6, 1], size: 0.02, seed: 6, dir: V(0, -1, 0) }); scene.add(jet);
  const blast = W('blasts@l5', 4, 0.5) - 0.15;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const fill = easeOut(range(t, blast, blast + 0.6));
    bag.position.set(0, 0.2 * S - bag.H / 2 - 0.02, 0); bag.puff(0.1 + 0.9 * fill);
    bg.jaws(t < blast ? easeIn(range(t, blast - 0.35, blast - 0.05)) : 1 - easeOut(range(t, blast + 0.7, blast + 0.9)));
    jet.position.set(0.08 * S, 0.2 * S, 0.05 * S); jet.update(t > blast && t < blast + 0.6 ? (t % 0.25) : -1);
    const k = smooth(t / D(4));
    place(c, [lerp(0.4, 0.25, k), lerp(0.55, 0.45, k), lerp(1.25, 1.0, k)], [0, lerp(0.3, 0.2, k), 0]);
    if (t > blast) addShake(c, t, 1.2 * Math.exp(-(t - blast) * 3), 4);
    return { bloom: 0.6 };
  } };
}

// ============ 5: inside the bag: nitrogen shoves the oxygen out ============
function s_shove({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); LAB(scene);
  const R = rng(11), N = [], O = [];
  for (let i = 0; i < 16; i++) { const g = mol('O2', 0.05); g.userData = { p: V((R() - 0.5) * 1.0, (R() - 0.5) * 0.8, (R() - 0.5) * 0.4), ph: R() * 6, v: V((R() - 0.5) * 2, 1.2 + R(), 0.3) }; scene.add(g); O.push(g); }
  for (let i = 0; i < 20; i++) { const g = mol('N2', 0.05); g.userData = { p: V((R() - 0.5) * 1.0, (R() - 0.5) * 0.8, (R() - 0.5) * 0.4), ph: R() * 6 }; scene.add(g); N.push(g); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const push = easeIn(range(t, 0.2, D(5) - 0.1));
    N.forEach((g, i) => { const u = g.userData; const k = easeOut(range(t, i * 0.03, 0.5 + i * 0.03)); g.position.set(u.p.x, lerp(-1.4, u.p.y, k), u.p.z); g.rotation.set(0, Math.sin(t * 2 + u.ph) * 0.4, t + u.ph); g.mood(0.6); });
    O.forEach(g => { const u = g.userData; g.position.copy(u.p).addScaledVector(u.v, push * 1.2); g.rotation.set(t * 3 + u.ph, 0, t * 2); g.mood(-1); });
    const k = smooth(t / D(5));
    place(c, [lerp(0.2, 0.0, k), lerp(-0.1, 0.1, k), lerp(2.6, 2.3, k)], [0, 0.05, 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 6: macro: angry oxygen attacks the oil -> chip goes stale ============
function s_stale({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); LAB(scene);
  const ch = chip(0.35, 4); ch.position.set(0, 0.6, 0); ch.rotation.set(-0.9, 0, 0.2); scene.add(ch);
  const R = rng(3), O = [];
  for (let i = 0; i < 9; i++) { const g = mol('O2', 0.06); g.userData = { a: R() * 6, r: 0.5 + R() * 0.3, ph: R() * 6 }; scene.add(g); O.push(g); }
  const crumbs = sparks(40, { speed: 0.3, spread: 1, gravity: -0.5, life: 0.6, color: [0.6, 0.55, 0.4], size: 0.015, seed: 8, dir: V(0, 1, 0) }); crumbs.position.set(0, 0.62, 0.05); scene.add(crumbs);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const att = easeInOut(range(t, 0.2, D(6) - 0.4));
    O.forEach((g, i) => { const u = g.userData; const r = lerp(u.r, 0.22, att) + Math.sin(t * 14 + i) * 0.02 * att; const a = u.a + t * 0.9; g.position.set(Math.cos(a) * r, 0.6 + Math.sin(a) * r * 0.55 + 0.05, 0.1 + Math.sin(t * 3 + u.ph) * 0.05); g.lookAt(ch.position); g.mood(-1); g.rotation.z += Math.sin(t * 20 + i) * 0.2 * att; });
    ch.stale(att);
    crumbs.update(att > 0.4 ? (t % 0.6) : -1);
    const k = smooth(t / D(6));
    place(c, [lerp(0.3, 0.1, k), lerp(0.95, 0.85, k), lerp(1.35, 1.15, k)], [0, 0.6, 0]);
    addShake(c, t, 0.6 * att, 6);
    return { bloom: 0.4 };
  } };
}

// ============ 7: lazy nitrogen just floats around a fresh chip; calendar months fly by ============
function s_fresh({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); LAB(scene);
  const ch = chip(0.3, 6); ch.position.set(0, 0.6, 0); ch.rotation.set(-0.9, 0, -0.3); scene.add(ch);
  const R = rng(13), N = [];
  for (let i = 0; i < 8; i++) { const g = mol('N2', 0.06); g.userData = { a: R() * 6, r: 0.45 + R() * 0.2, ph: R() * 6 }; scene.add(g); N.push(g); }
  const cal = calendar(); cal.scale.setScalar(0.5); cal.position.set(0.32, 0.98, -0.2); scene.add(cal);
  const sp = glow(0xfff2a0, 0.0); sp.position.set(0, 0.62, 0.1); scene.add(sp);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    N.forEach((g, i) => { const u = g.userData; const a = u.a + t * 0.25; g.position.set(Math.cos(a) * u.r, 0.6 + Math.sin(a) * u.r * 0.5 + Math.sin(t + u.ph) * 0.03, 0.1); g.rotation.set(0, 0, Math.sin(t * 0.8 + u.ph) * 0.3); g.mood(0.2 + 0.3 * Math.sin(t + u.ph)); });
    cal.flip(1 + easeIn(range(t, 0.6, D(7) - 0.2)) * 12);
    ch.rotation.z = -0.3 + Math.sin(t * 0.7) * 0.05; sp.scale.setScalar(0.2 + 0.08 * Math.sin(t * 6));
    const k = smooth(t / D(7));
    place(c, [lerp(-0.2, 0.05, k), lerp(0.95, 0.9, k), lerp(1.5, 1.3, k)], [0.05, 0.68, 0]);
    return { bloom: 0.5 };
  } };
}

// ============ 8: the puffy bag works like a pillow: a weight lands, bag squashes, bounces back ============
function s_pillow({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene); floor(scene, 0xfff2c0);
  const bag = chipBag(1.6); bag.rotation.x = -Math.PI / 2; scene.add(bag);
  const wt = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.16, 6), new THREE.MeshPhysicalMaterial({ color: 0x333a44, metalness: 0.8, roughness: 0.35 })); wt.castShadow = true; scene.add(wt);
  const hit = W('pillow@l9', 8, 0.3);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const fall = easeIn(range(t, hit - 0.35, hit));
    const sq = t > hit ? Math.exp(-(t - hit) * 4) * Math.cos((t - hit) * 18) : 0;
    const p = clamp(1 - 0.55 * Math.max(0, sq) - 0.1 * (t > hit ? 1 : 0), 0.3, 1);
    bag.puff(p); bag.position.y = bag.T * 0.5 * p;
    wt.position.set(0, lerp(1.4, bag.T * p + 0.08, fall), 0); wt.rotation.y = t;
    const k = smooth(t / D(8));
    place(c, [lerp(0.6, 0.45, k), lerp(0.55, 0.45, k), lerp(1.0, 0.85, k)], [0, 0.12, 0]);
    if (t > hit) addShake(c, t, 2 * Math.exp(-(t - hit) * 5), 2);
    return {};
  } };
}

// ============ 9: truck bumps along; inside the cargo the bags bounce but the chips stay whole ============
function s_truck({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); ROAD(scene); floor(scene, 0x55606a);
  const tr = truck(1.2); scene.add(tr);
  const line = new THREE.Mesh(new THREE.PlaneGeometry(40, 0.06), new THREE.MeshBasicMaterial({ color: 0xffffff })); line.rotation.x = -Math.PI / 2; line.position.set(0, 0.002, 0.6); scene.add(line);
  const bump = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 1.2, 16, 1, false, 0, Math.PI), new THREE.MeshStandardMaterial({ color: 0xffcc00 })); bump.rotation.set(Math.PI / 2, 0, Math.PI / 2); scene.add(bump);
  // cargo cut-away (after the in-shot cut): stacked bags bouncing
  const crate = new THREE.Group(); crate.position.set(0, 0, 8); scene.add(crate);
  const back = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.0, 0.05), new THREE.MeshStandardMaterial({ color: 0xd8c8a8, roughness: 0.8 })); back.position.set(0, 0.5, -0.5); crate.add(back);
  const flo = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.05, 1.1), new THREE.MeshStandardMaterial({ color: 0x8a6a4a, roughness: 0.8 })); crate.add(flo);
  const bags = []; for (let i = 0; i < 6; i++) { const b = chipBag(1.15); b.position.set((i % 3 - 1) * 0.42, 0.2 + Math.floor(i / 3) * 0.36, -0.2); b.rotation.y = (i % 2 - 0.5) * 0.3; crate.add(b); bags.push(b); }
  const cut = W('trucks@l10', 9, 0.35) + 0.5;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const x = lerp(-2.2, 1.2, t / D(9)); tr.position.set(x, 0, 0); tr.roll(-t * 6);
    bump.position.set(-0.4, 0, 0);
    const over = Math.exp(-Math.pow((x + 0.4 - 0.2) * 6, 2)); tr.position.y = over * 0.08; tr.rotation.z = Math.sin(x * 12) * 0.03 * over;
    if (t < cut) {
      place(c, [x + 1.4, 0.7, 2.6], [x, 0.5, 0]);
      addShake(c, t, 0.6 + 2 * over, 3);
    } else {
      const u = t - cut;
      bags.forEach((b, i) => { const j = Math.abs(Math.sin(u * 9 + i)) * Math.exp(-u * 1.2) * 0.12; b.position.y = 0.2 + Math.floor(i / 3) * 0.36 + j; b.puff(1 - 0.25 * Math.max(0, Math.sin(u * 9 + i + 1.5)) * Math.exp(-u)); });
      place(c, [0.3, 0.75, 8 + 1.6], [0, 0.4, 8 - 0.2]);
      addShake(c, t, 2.5 * Math.exp(-u * 1.5), 5);
    }
    return { dof: { focus: 2.5, aperture: 0.0008, maxblur: 0.005 } };
  } };
}

// ============ 10: grandpa takes a huge breath — the air is 78% nitrogen ============
function s_breathe({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene);
  const m = makePerson(GRANDPA); scene.add(m.root);
  const pie = airPie(0.065); scene.add(pie);
  const R = rng(21), N = [];
  for (let i = 0; i < 14; i++) { const g = mol(i % 5 === 0 ? 'O2' : 'N2', 0.018); const sd = i % 2 ? 1 : -1; g.userData = { p: V(sd * (0.2 + R() * 0.2), -0.15 - R() * 0.25, 0.25 + R() * 0.25), ph: R() * 6 }; scene.add(g); N.push(g); }   // they start beside/below the face, never over the eyes
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const inh = easeInOut(range(t, 0.15, 1.2)), hold = range(t, 1.2, 1.6), exh = easeOut(range(t, 1.7, 2.3));
    const b = inh * (1 - exh);
    relax(m, t, { chest: [-0.12 * b, 0, 0], neck: [-0.15 * b, 0, 0], spine: [-0.05 * b, 0, 0] });
    m.setHand('l', 'open'); m.setHand('r', 'open');
    m.setFace({ puff: b * 0.8, o: inh * (1 - hold) * 0.4 * (1 - exh) + exh * 0.6 * (1 - range(t, 2.1, 2.4)), brow: 0.6 * b, blink: Math.max(b > 0.8 ? 0.8 : 0, blinkAt(t, [2.5])), smile: exh * 0.5, look: [0, 0.3 * b] });
    const hp = m.headPos(); const mp = m.mouthPos();
    N.forEach(g => { const u = g.userData; const toward = inh; g.position.lerpVectors(hp.clone().add(u.p), mp, toward); g.scale.setScalar(Math.max(0.001, 1 - toward * 1.05)); g.visible = toward < 0.95; g.rotation.set(t + u.ph, 0, t); g.mood(0.5); });   // sucked into the mouth, gone
    pie.position.copy(hp).add(V(0.15, -0.08, 0.05)); pie.set(easeOut(range(t, W('nitrogen@l11', 10, 0.6) - 0.2, W('nitrogen@l11', 10, 0.6) + 0.3)));
    const k = smooth(t / D(10));
    place(c, [hp.x + lerp(0.25, 0.12, k), hp.y - 0.05, hp.z + lerp(1.2, 1.0, k)], [hp.x + 0.08, hp.y - 0.06, hp.z]);
    pie.quaternion.copy(c.quaternion);   // face the camera
    return { bloom: 0.3, dof: { focus: c.position.distanceTo(hp), aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 11: grandpa laughs, crunches a chip ============
function s_laugh({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene);
  const m = makePerson(GRANDPA); scene.add(m.root);
  const bag = chipBag(0.8); bag.open(1); scene.add(bag);
  const ch = chip(0.025, 9); scene.add(ch);
  const crumbs = sparks(30, { speed: 0.4, spread: 1, gravity: -2, life: 0.5, color: [0.95, 0.75, 0.3], size: 0.006, seed: 2, dir: V(0, 0.3, 1) }); scene.add(crumbs);
  const bite = D(11) * 0.55;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const laugh = t < bite - 0.5 ? 0.5 + 0.5 * Math.sin(t * 15) : 0;
    relax(m, t, { neck: [-0.06 * laugh, 0, Math.sin(t * 3) * 0.05], spine: [-0.04 * laugh, 0, 0] });
    m.setHand('l', 'hold'); m.setHand('r', 'pinch');
    m.root.updateMatrixWorld(true);
    const hp = m.headPos(), mp = m.mouthPos();
    const c0 = hp.clone().add(V(0.12, -0.45, 0.3));
    ikArm(m, 'l', c0.clone().add(V(0.05, 0.08, 0)), hp.clone().add(V(0.6, -0.7, -0.1)), V(0, 1, 0.2)); bag.position.copy(c0);
    const reach = kf(t, [[0, 0], [bite - 0.5, 0], [bite - 0.05, 1], [bite + 0.3, 0.6]]);
    const tgt = c0.clone().add(V(-0.06, 0.12, 0)).lerp(mp.clone().add(V(-0.02, -0.06, 0.06)), reach);
    ikArm(m, 'r', tgt, hp.clone().add(V(-0.6, -0.6, 0)), V(0, 0, 1));
    ch.position.copy(m.j.rWr.localToWorld(V(0, -0.07, 0))); ch.rotation.set(1.2, 0, 0.3); ch.visible = t < bite + 0.05;
    crumbs.position.copy(mp).add(V(0, 0, 0.03)); crumbs.update(t - bite);
    const chew = t > bite ? Math.abs(Math.sin((t - bite) * 12)) * 0.3 : 0;
    m.setFace({ smile: 0.9 - 0.3 * (t > bite ? 0 : 0), jaw: laugh * 0.25 + chew + (reach > 0.7 && t < bite ? 0.4 : 0), brow: 0.5, wide: 0.2, look: [0, -0.1], blink: Math.max(laugh * 0.7, blinkAt(t, [bite + 0.6])) });
    const k = smooth(t / D(11));
    place(c, [hp.x + lerp(-0.25, -0.08, k), hp.y - 0.1, hp.z + lerp(1.3, 1.05, k)], [hp.x, hp.y - 0.17, hp.z]);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

const FN = [s_open, s_xbag, s_fry, s_weigh, s_bagger, s_shove, s_stale, s_fresh, s_pillow, s_truck, s_breathe, s_laugh];
export const INCUTS = { 9: [W('trucks@l10', 9, 0.35) + 0.5] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
