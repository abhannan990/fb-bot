// "He Kept Fighting World War 2 for 29 Years After It Ended" (Hiroo Onoda) - Military reel, jungle film look
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { transport, sea } from './stripeprops.js';
import { fieldCap } from './stripeprops.js';
import { bigLeaf, jungleStage, jungle, godRays, mist, rain, leaflet, rifle, capWithFlaps, glasses, backpack, campfire, island, boat, palm, fern, bananaPlant, bananaBunch, patches, ONODA, SUIT, TRAVELLER } from './onodaprops.js';
import { glow } from './gumprops.js';
import { lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.6, DURATION - 0.01, DURATION, DURATION + 1]];
const W = (w, line, fb = 0) => WORD[`${w}@l${line}`] ?? fb;
const at = (w, line, beat) => W(w, line, BEATS[beat][0] + 0.5) - BEATS[beat][0];
const LEN = i => BEATS[i][1] - BEATS[i][0];
// [t0, t1, text, size]
export const LABELS = [
  [W('seventy-four', 1, 2.4), BEATS[0][1], '1945  →  1974', 60],
  [W('philippines', 2, 4.6), BEATS[1][1], 'LUBANG ISLAND', 58],
  [W('surrender', 3, 6.2), BEATS[2][1], 'NEVER SURRENDER', 56],
  [W('trick', 5, 12.0), BEATS[4][1], 'A TRICK?', 64],
  [W('alone', 7, 17.6), BEATS[6][1], 'ALONE', 72],
  [W('commander', 9, 22.6), BEATS[8][1], 'ONLY MY COMMANDER', 48],
  [W('twenty-nine', 12, 29.1), DURATION - 0.3, '29 YEARS', 76],
];

// ---------- face / body helpers ----------
function live(f, t, seed = 0, k = 1) {
  const step = Math.floor(t * 2.0 + seed), fr = t * 2.0 + seed - step;
  const h = n => (Math.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1;
  const ease = Math.min(1, fr / 0.12);
  const lx = lerp(h(step - 1) * 0.8, h(step) * 0.8, ease), ly = lerp(h(step + 7) * 0.3, h(step + 8) * 0.3, ease);
  const look = f.look || [0, 0];
  const blinkPh = (t + seed * 0.37) % 1.6;
  return { ...f,
    look: [look[0] + lx * k, look[1] + ly * k],
    brow: (f.brow || 0) + 0.25 * k * Math.max(0, Math.sin(t * 3.1 + seed)) ** 3,
    worry: (f.worry || 0) + 0.15 * k * Math.sin(t * 1.7 + seed),
    jaw: (f.jaw || 0) + 0.03 * k * (0.5 + 0.5 * Math.sin(t * 4.0 + seed)),
    blink: Math.max(f.blink || 0, clamp(1 - Math.abs(blinkPh - 0.8) / 0.07)),
  };
}
const breathe = t => Math.sin(t * 2.0) * 0.02;
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function bigCam(fov = 35) { const c = cam(fov); c.near = 0.05; c.far = 6000; return c; }
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }

// cast
function onoda({ worn = 0 } = {}) {
  const p = makePerson({ ...ONODA, skin: SKIN.tan, eyes: 0x2a1a10, lip: 0xa0604e });
  capWithFlaps(p, worn ? 0x6f6440 : 0x7d7148);
  if (worn) patches(p);
  const r = rifle(); p.root.add(r); p.rifle = r;
  return p;
}
function officer(suit = false) {
  const p = suit ? makePerson({ ...SUIT, skin: SKIN.tan, eyes: 0x2a1a10 }) : makePerson({ ...ONODA, shirt: 0x5f6440, pants: 0x55593a, skin: SKIN.tan, eyes: 0x2a1a10, hair: 0x1a1a1a });
  if (!suit) capWithFlaps(p, 0x5f6440, { flaps: false }); glasses(p);
  return p;
}
function traveller() {
  const p = makePerson({ ...TRAVELLER, skin: SKIN.tan, eyes: 0x2a1a10 });
  const b = backpack(); b.position.set(0, 0.2, -0.2); p.j.chest.add(b);
  return p;
}
// rifle placement relative to the chest + both hands on it (IK)
// mode: 'port' (diagonal across chest), 'aim' (at shoulder, forward), 'low' (lowered, muzzle down)
const RMODE = {
  port: { pos: [0.02, -0.02, 0.2], dir: [0.55, 0.8, 0.22] },
  aim: { pos: [-0.1, 0.3, 0.12], dir: [0.0, 0.02, 1] },
  low: { pos: [-0.05, -0.32, 0.2], dir: [0.15, -0.55, 0.8] },
};
const _q = new THREE.Quaternion();
function holdRifle(p, mode, k = 1, mode2 = null) {
  const A = RMODE[mode], B = mode2 ? RMODE[mode2] : A;
  const pos = V(...A.pos).lerp(V(...B.pos), mode2 ? k : 0), dir = V(...A.dir).normalize().lerp(V(...B.dir).normalize(), mode2 ? k : 0).normalize();
  p.root.updateMatrixWorld(true);
  const r = p.rifle;
  if (r.parent !== p.j.chest) { p.j.chest.add(r); }
  r.position.copy(pos); r.quaternion.setFromUnitVectors(V(0, 0, 1), dir);
  r.updateMatrixWorld(true);
  const grip = r.localToWorld(V(0.0, -0.04, 0.02)), fore = r.localToWorld(V(0, -0.04, 0.42));
  const hp = p.headPos();
  const side = V(1, 0, 0).applyQuaternion(p.root.quaternion);
  ikArm(p, 'r', grip, hp.clone().addScaledVector(side, -0.6).add(V(0, -0.8, 0)), V(0, 1, 0));
  ikArm(p, 'l', fore, hp.clone().addScaledVector(side, 0.6).add(V(0, -0.8, 0)), V(0, 1, 0));
  p.setHand('r', 'hold'); p.setHand('l', 'hold');
}
function jungleSet(makeStage, o = {}) {
  const scene = jungleStage(makeStage, o.stage || {});
  const sway = jungle(scene, o.jungle || {});
  const rays = godRays(o.rays ?? 6, 3, o.rayOpts || {}); scene.add(rays);
  const ms = mist(12, 4, { area: 30 }); scene.add(ms);
  return { scene, sway, rays, ms, tick(t, c) { sway(t); rays.face(c); ms.drift(t); } };
}

// ============ 0: hook - leaves part, a soldier's face, then he is alone in an endless jungle ============
function s_hook({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 1, clear: 2.2 } });
  const p = onoda({ worn: 1 }); p.root.position.set(0, 0, 0); J.scene.add(p.root);
  // leaves in front of the lens that part
  const L1 = new THREE.Group(), L2 = new THREE.Group(); const a1 = bigLeaf(1.3, 0.75, 0.3), a2 = bigLeaf(1.2, 0.7, 0.3); a1.rotation.set(0, 0, -1.35); a2.rotation.set(0, 0, 1.35); L1.add(a1); L2.add(a2); L1.position.set(-0.05, 1.45, 0.85); L2.position.set(0.05, 1.62, 0.83); J.scene.add(L1, L2);
  const c = cam(34); const cut = at('soldier', 1, 0), aimAt = at('fighting', 1, 0);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const part = easeOut(range(t, 0.2, 1.0));
    L1.position.x = -0.05 - part * 0.9; L1.rotation.z = part * 0.4; L2.position.x = 0.05 + part * 0.9; L2.rotation.z = -part * 0.4; L1.visible = L2.visible = t < cut;
    const aimK = easeInOut(range(t, aimAt, aimAt + 0.45));
    relax(p, t, { neck: [0.05, aimK * 0.15, 0] });
    holdRifle(p, 'port', aimK, 'aim'); p.rifle.rotation.y += 0;
    p.setFace(live({ brow: -0.6 - aimK * 0.4, worry: 0.2, look: [aimK * -0.4, 0.05] }, t, 1, 0.5));
    const hp = p.headPos();
    if (t < cut) {
      const k = easeOut(t / cut);
      place(c, [hp.x + 0.05, hp.y + 0.02, hp.z + lerp(1.9, 1.1, k)], [hp.x, hp.y - 0.02, hp.z]); c.fov = 30;
      addShake(c, t, 1.5, 1);
      return { dof: { focus: lerp(1.9, 1.1, k), aperture: 0.004, maxblur: 0.012 }, exposure: 1.0 };
    }
    const k = easeOut(range(t, cut, LEN(0)));
    place(c, [lerp(-0.9, -0.12, aimK), lerp(1.1, 1.62, aimK), lerp(2.6, 2.2, k)], [-0.05, 1.5, 0]); c.fov = 40;
    addShake(c, t, 1 + aimK * 2, 2);
    return { exposure: 1.0, dof: { focus: 2.2, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 1: Dec 1944 - landing craft to a jungle island ============
function s_land({ makeStage }) {
  const scene = makeStage({ shadowSize: 40, sunDir: [-30, 25, 40], sun: 2.4 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x5a86a8); u.mid.value.set(0xa8c4c8); u.horizon.value.set(0xf0d8a8);
  scene.fog = new THREE.Fog(0xd8d0b0, 200, 2200);
  const s = sea(4000, false); s.material.color.set(0x7fc0c0); scene.add(s);
  const isl = island(2); isl.position.set(0, 0, -520); scene.add(isl);
  const P = []; for (let i = 0; i < 60; i++) { const pl = palm(200 + i, 8 + (i % 4) * 1.5); pl.scale.setScalar(3.2); pl.position.set(-220 + i * 7.5 + Math.sin(i * 3.1) * 4, 0, -372 - (i % 3) * 14 + Math.cos(i * 1.7) * 5); scene.add(pl); P.push(pl); }
  const b = boat(); b.visible = false; scene.add(b);
  const wake = []; const wm = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, depthWrite: false });
  for (let i = 0; i < 20; i++) { const w = new THREE.Mesh(new THREE.CircleGeometry(1, 16), wm.clone()); w.rotation.x = -Math.PI / 2; w.visible = false; scene.add(w); wake.push(w); }
  const c = bigCam(36);
  return { scene, camera: c, update(t) {
    s.tex.offset.y = t * 0.02; P.forEach(pl => pl.sway(t));
    const z = -100 - t * 14; b.position.set(0, Math.sin(t * 2) * 0.15, z); b.rotation.x = Math.sin(t * 2.2) * 0.03; b.rotation.y = Math.PI;
    wake.forEach((w, i) => { const a = (t * 3 + i / 20) % 1; w.position.set(Math.sin(i) * a * 3, 0.05, z + 4 + a * 30); w.scale.setScalar(1 + a * 4); w.material.opacity = 0.5 * (1 - a); });
    const k = easeInOut(t / LEN(1)); const cz = lerp(-60, -300, k);
    place(c, [lerp(-30, 0, k), lerp(55, 14, k), cz], [0, lerp(-5, 8, k), -420]);
    addShake(c, t, 2.5, 3);
    return { exposure: 1.05 };
  } };
}

// ============ 2: his orders - an officer gives the order, Onoda salutes ============
function s_orders({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 2, clear: 3 }, stage: { sun: 2.0 } });
  const p = onoda(); p.root.position.set(0.45, 0, 0); p.root.rotation.y = -1.35; J.scene.add(p.root);
  const o = officer(); o.root.position.set(-0.55, 0, 0.05); o.root.rotation.y = 1.4; J.scene.add(o.root);
  const r = p.rifle; r.position.set(0.05, 0, -0.25); r.rotation.set(-0.25, 0, 0); r.parent !== p.root && p.root.add(r);
  const c = cam(30); const sal = at('never', 3, 2) - 0.2, cut = at('take', 3, 2) - 0.3;
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const s = easeOut(range(t, sal, sal + 0.35));
    // salute: right hand to the brow
    relax(p, t, { neck: [0, 0, 0] });
    if (s > 0) {
      p.root.updateMatrixWorld(true);
      const brow = p.head.head.localToWorld(V(-0.08, 0.15, 0.1)), rest = p.j.chest.localToWorld(V(-0.25, -0.45, 0.05));
      const side = V(-1, 0, 0).applyQuaternion(p.root.quaternion), fwd = V(0, 0, 1).applyQuaternion(p.root.quaternion);
      const hp0 = p.headPos();
      ikArm(p, 'r', rest.lerp(brow, s), hp0.clone().addScaledVector(side, 0.7).addScaledVector(fwd, 0.1).add(V(0, -0.15, 0)), fwd);
    }
    p.setHand('r', 'open');
    p.setFace(live({ brow: lerp(0, -0.4, s), look: [0.1, 0.1] }, t, 3, 0.4));
    relax(o, t, { rSh: [-0.9, 0, -0.2], rEl: [-0.6, 0, 0], neck: [0.05, 0, 0] });
    o.setHand('r', 'point');
    o.setFace(live({ brow: -0.5, jaw: 0.0, look: [-0.1, 0] }, t, 4, 0.4));
    if (t < cut) {
      const op = o.headPos();
      place(c, [op.x + 1.1, op.y + 0.05, op.z + 1.3], [op.x + 0.15, op.y - 0.05, op.z]); c.fov = 32;
      addShake(c, t, 1.2, 4);
      return { dof: { focus: 1.6, aperture: 0.003, maxblur: 0.01 } };
    }
    const hp = p.headPos();
    place(c, [hp.x - 1.25, hp.y - 0.05, hp.z + 0.9], [hp.x, hp.y + 0.02, hp.z]); c.fov = 36;
    addShake(c, t, 1, 5);
    return { dof: { focus: 1.2, aperture: 0.003, maxblur: 0.01 } };
  } };
}

// ============ 3: planes drop leaflets over the jungle ============
function s_leaflets({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 3, clear: 4, radius: 40, palms: 40 }, rays: 8 });
  const pl = transport(0x8a9098); J.scene.add(pl);
  const sheets = []; const r = rng(7);
  for (let i = 0; i < 70; i++) { const l = leaflet(i); l.scale.setScalar(2.2); J.scene.add(l); sheets.push([l, r(), r(), r(), r()]); }
  const near = []; for (let i = 0; i < 18; i++) { const l = leaflet(100 + i); J.scene.add(l); near.push([l, r(), r(), r(), r()]); }
  const c = bigCam(40); const drop = 0.5;
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c); pl.spin && pl.spin(t);
    pl.position.set(-60 + t * 40, 45, -20); pl.rotation.y = Math.PI / 2;
    sheets.forEach(([l, a, b, d, e]) => {
      const t0 = drop + a * 1.0, tt = Math.max(0, t - t0);
      const x0 = -60 + t0 * 40;
      l.visible = t > t0;
      l.position.set(x0 + tt * 6 + Math.sin(tt * 3 + b * 6) * 1.5 + (b - 0.5) * 6, 44 - tt * (9 + d * 5), -20 + (d - 0.5) * 14 + Math.cos(tt * 2.5 + e * 6) * 1.2);
      l.rotation.set(tt * (3 + e * 4), tt * (2 + b * 3), tt * (1 + d * 2));
    });
    near.forEach(([l, a, b, d, e]) => { const t0 = 0.9 + a * 1.2, tt = Math.max(0, t - t0); l.visible = t > t0; l.position.set(-3 + b * 8 + Math.sin(tt * 3 + e * 6) * 0.6, 9 - tt * (2.2 + d), 9 + d * 6); l.rotation.set(tt * (2 + e * 3), tt * (1.5 + b * 2), tt); });
    const k = smooth(t / LEN(3));
    place(c, [lerp(-4, 2, k), lerp(2, 3, k), 18], [lerp(-14, 8, k), lerp(34, 26, k), -20]); c.fov = 52;
    addShake(c, t, 2, 6);
    return { exposure: 1.05 };
  } };
}

// ============ 4: he reads a leaflet and decides it is a trick ============
function s_reads({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 4, clear: 2.5 } });
  const p = onoda(); J.scene.add(p.root);
  const sheet = new THREE.Group(); const front = leaflet(3); front.material.side = THREE.FrontSide; sheet.add(front);
  const back = new THREE.Mesh(front.geometry, new THREE.MeshStandardMaterial({ color: 0xe2d8bc, roughness: 0.9, side: THREE.BackSide })); sheet.add(back);
  sheet.scale.setScalar(1.25); J.scene.add(sheet);
  const r = p.rifle; r.position.set(0.32, 0.0, -0.1); r.rotation.set(-1.45, 0, 0.1);   // slung, muzzle up behind shoulder
  const c = cam(32); const trick = at('trick', 5, 4);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const sc = easeOut(range(t, trick - 0.1, trick + 0.35));
    relax(p, t, { neck: [lerp(0.35, 0.05, sc), 0, 0] });
    const hp = p.headPos();
    const readP = V(0, hp.y - 0.3, 0.36), lowP = V(0.02, hp.y - 0.62, 0.3);
    sheet.position.copy(readP.clone().lerp(lowP, sc));
    sheet.up.set(0, 1, 0); sheet.lookAt(hp.clone().add(V(0, 0.05, 0)));
    sheet.scale.set(1.25 * (1 - sc * 0.75), 1.25 * (1 - sc * 0.55), 1.25);
    sheet.rotateZ(sc * 0.5);
    sheet.updateMatrixWorld(true);
    const L = sheet.localToWorld(V(0.1 * (1 - sc), -0.05, 0.0)), R = sheet.localToWorld(V(-0.1 * (1 - sc), -0.05, 0.0));
    ikArm(p, 'l', L, hp.clone().add(V(0.6, -0.8, 0)), V(0, 1, 0));
    ikArm(p, 'r', R, hp.clone().add(V(-0.6, -0.8, 0)), V(0, 1, 0));
    p.setHand('l', sc > 0.5 ? 'fist' : 'pinch'); p.setHand('r', sc > 0.5 ? 'fist' : 'pinch');
    p.setFace(live({ brow: lerp(0.3, -1, sc), worry: lerp(0.4, 0, sc), smile: lerp(0, -0.3, sc), look: [0, lerp(-0.6, 0.05, sc)] }, t, 6, 0.4));
    if (t < trick - 0.2) {   // over-the-shoulder on the paper
      const k = easeOut(t / trick);
      place(c, [hp.x + 0.28, hp.y + 0.12, hp.z - 0.12], [readP.x, readP.y, readP.z]); c.fov = lerp(42, 34, k);
      addShake(c, t, 1, 7);
      return { dof: { focus: 0.55, aperture: 0.004, maxblur: 0.012 } };
    }
    const k = easeOut(range(t, trick, LEN(4)));
    place(c, [hp.x + 0.12, hp.y - 0.02, hp.z + lerp(1.15, 0.95, k)], [hp.x, hp.y + 0.07, hp.z]); c.fov = 30;
    addShake(c, t, 1, 8);
    return { dof: { focus: 0.85, aperture: 0.003, maxblur: 0.01 } };
  } };
}

// ============ 5: survival - rain, heat, bananas ============
function s_survive({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 5, clear: 2.2 }, stage: { sun: 0.9, fog: 0x55665a, near: 3, far: 30, sky: [0x5a6a6a, 0x7a8a80, 0x9aa69a] }, rays: 0 });
  const p = onoda({ worn: 1 }); p.root.position.set(0, 0, 0); J.scene.add(p.root);
  const bp = bananaPlant(55, 2.6, true); bp.position.set(0.9, 0, -0.4); J.scene.add(bp);
  const hand = bananaBunch(5); hand.scale.setScalar(0.8); p.j.lWr.add(hand); hand.position.set(0, -0.1, 0.03);
  const r = p.rifle; r.position.set(-0.4, 0.0, 0.25); r.rotation.set(-1.3, 0.3, 0);   // leaning on the ground
  const R = rain(1100); J.scene.add(R);
  const c = cam(34); const cut = at('heat', 6, 5);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    relax(p, t, { drop: -0.42, lHip: [-1.5, 0, 0.2], rHip: [-1.5, 0, -0.2], lKn: [1.6, 0, 0], rKn: [1.6, 0, 0], spine: [0.25, 0, 0], neck: [0.1, 0, 0], lSh: [-1.0, 0, 0.1], lEl: [-1.3 - Math.max(0, Math.sin(t * 2.5)) * 0.3, 0, 0], rSh: [-0.3, 0, -0.2], rEl: [-1.2, 0, 0] });
    p.setFace(live({ brow: 0.2, worry: 0.6, jaw: 0.08 + Math.max(0, Math.sin(t * 5)) * 0.1, look: [0, 0.2] }, t, 7, 0.5));
    const hp = p.headPos(); R.update(t, hp);
    if (t < cut) {
      place(c, [hp.x - 0.55, hp.y + 0.05, hp.z + 0.95], [hp.x, hp.y - 0.12, hp.z]); c.fov = 34;
      addShake(c, t, 1, 9);
      return { exposure: 0.95, dof: { focus: 1.05, aperture: 0.003, maxblur: 0.01 } };
    }
    const k = easeOut(range(t, cut, LEN(5)));
    place(c, [lerp(2.4, 3.2, k), lerp(1.4, 2.2, k), lerp(2.6, 3.6, k)], [0, 0.6, 0]); c.fov = 40;
    addShake(c, t, 1, 10);
    return { exposure: 0.95 };
  } };
}

// ============ 6: his men disappear one by one - alone at a campfire ============
function s_alone({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 6, clear: 3.5 }, stage: { sun: 0.25, fog: 0x10181a, near: 4, far: 26, sky: [0x060a14, 0x0e1622, 0x1a2430] }, rays: 0 });
  J.scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.intensity = 0.25; });
  const fire = campfire(); fire.position.set(0, 0, 0.6); J.scene.add(fire);
  const p = onoda({ worn: 1 }); p.root.position.set(0, 0, -0.4); J.scene.add(p.root);
  const r = p.rifle; r.position.set(0.35, 0.0, 0.25); r.rotation.set(-1.2, -0.2, 0);
  const men = [[-1.3, 0.2, 0.9], [1.4, 0.4, -0.9], [-0.9, 1.6, 2.2]].map(([x, z, ry], i) => {
    const m = makePerson({ ...ONODA, skin: SKIN.tan, eyes: 0x2a1a10 }); capWithFlaps(m); m.root.position.set(x, 0, z); m.root.rotation.y = ry; J.scene.add(m.root);
    m.root.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; } }); return m;
  });
  const ac = at('alone', 7, 6) - 0.15; const gone = [0.25, 0.5, 0.75].map(x => x * ac);
  const c = cam(34);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c); fire.flicker(t);
    relax(p, t, { drop: -0.42, lHip: [-1.5, 0, 0.2], rHip: [-1.5, 0, -0.2], lKn: [1.7, 0, 0], rKn: [1.7, 0, 0], spine: [0.35, 0, 0], neck: [0.2, 0, 0], lSh: [-0.8, 0, 0.1], lEl: [-1.0, 0, 0], rSh: [-0.8, 0, -0.1], rEl: [-1.0, 0, 0] });
    p.setFace(live({ brow: 0.5, worry: 0.9, look: [0, -0.3] }, t, 8, 0.4));
    men.forEach((m, i) => {
      relax(m, t + i, { drop: -0.42, lHip: [-1.5, 0, 0.2], rHip: [-1.5, 0, -0.2], lKn: [1.7, 0, 0], rKn: [1.7, 0, 0], spine: [0.3, 0, 0] });
      m.setFace(live({ worry: 0.4, look: [0, -0.3] }, t, 10 + i, 0.4));
      const o = 1 - range(t, gone[i], gone[i] + 0.3);
      m.root.visible = o > 0.01; m.root.traverse(x => { if (x.isMesh) x.material.opacity = o; });
    });
    if (t > ac) { const hp = p.headPos(); const kk = easeOut(range(t, ac, LEN(6)));
      place(c, [hp.x + 0.25, hp.y - 0.1, hp.z + lerp(0.95, 0.75, kk)], [hp.x, hp.y - 0.05, hp.z]); c.fov = 30; addShake(c, t, 0.8, 21);
      return { exposure: 0.72, dof: { focus: 0.85, aperture: 0.003, maxblur: 0.012 } }; }
    const k = smooth(t / ac);
    place(c, [lerp(0.4, 0.2, k), lerp(1.6, 2.4, k), lerp(4.2, 5.2, k)], [0, 0.6, 0.2]); c.fov = 40;
    addShake(c, t, 1, 11);
    return { exposure: 1.1 };
  } };
}

// ============ 7: 1974 - a young traveller walks into the jungle ============
function s_traveller({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 7, clear: 2, path: true }, rays: 9, rayOpts: { opacity: 0.18 } });
  const p = traveller(); J.scene.add(p.root);
  const lf = new THREE.Group(); const l1 = bigLeaf(1.0, 0.55, 0.3); l1.rotation.z = -1.0; const l2 = bigLeaf(0.9, 0.5, 0.3); l2.rotation.z = 1.2; l2.position.y = 0.15; lf.add(l1, l2); J.scene.add(lf);
  const c = cam(36); const tc = at('looking', 8, 7) - 0.1;
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const z = -6 + t * 1.1; p.root.position.set(0, Math.abs(Math.sin(t * 5)) * 0.03, z);
    const s = Math.sin(t * 5);
    relax(p, t, { lHip: [s * 0.45, 0, 0.04], rHip: [-s * 0.45, 0, -0.04], lKn: [Math.max(0, -s) * 0.6, 0, 0], rKn: [Math.max(0, s) * 0.6, 0, 0], lSh: [-s * 0.35, 0, 0.14], rSh: [s * 0.35, 0, -0.14], neck: [0, Math.sin(t * 1.3) * 0.4, 0] });
    p.setFace(live({ brow: 0.5, worry: 0.3, look: [Math.sin(t * 1.3) * 0.6, 0.2] }, t, 12, 0.5));
    if (t > tc) { const kk = easeOut(range(t, tc, LEN(7))); lf.visible = true;
      place(c, [-3.2, 1.5, z + 1.2], [0, 1.55, z]); c.fov = lerp(34, 26, kk); lf.position.set(-2.55, 0.95, z + 0.95); lf.rotation.set(0, -1.2, 0.2 + Math.sin(t * 2) * 0.03);
      addShake(c, t, 1.2, 22); return { exposure: 1.0, dof: { focus: 3.3, aperture: 0.004, maxblur: 0.015 } }; }
    lf.visible = false;
    const k = smooth(t / tc);
    place(c, [lerp(0.8, 0.4, k), lerp(1.2, 1.5, k), z + lerp(3.6, 2.4, k)], [0, 1.4, z]); c.fov = 38;
    addShake(c, t, 1.6, 12);
    return { exposure: 1.05 };
  } };
}

// ============ 8: "only if my commander orders it" ============
function s_refuse({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 8, clear: 3 } });
  const p = onoda({ worn: 1 }); p.root.position.set(0.5, 0, 0); p.root.rotation.y = -1.45; J.scene.add(p.root);
  const tv = traveller(); tv.root.position.set(-0.7, 0, 0.1); tv.root.rotation.y = 1.45; J.scene.add(tv.root);
  const c = cam(32); const shakeHead = at('only', 9, 8), rc = at('commander', 9, 8) + 0.1;
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const no = t > shakeHead && t < shakeHead + 1.0 ? Math.sin((t - shakeHead) * 14) * 0.25 * (1 - (t - shakeHead)) : 0;
    relax(p, t, { neck: [0, no, 0] }); holdRifle(p, 'port');
    p.setFace(live({ brow: -0.7, smile: -0.2, look: [0, 0] }, t, 13, 0.4));
    relax(tv, t, { lSh: [-0.6, 0, 0.3], lEl: [-0.8, 0, 0], rSh: [-0.6, 0, -0.3], rEl: [-0.8, 0, 0] }); tv.setHand('l', 'open'); tv.setHand('r', 'open');
    tv.setFace(live({ brow: 0.6, worry: 0.6, look: [0, 0] }, t, 14, 0.5));
    const hp = p.headPos();
    const k = smooth(t / LEN(8));
    if (t > rc) { const th = tv.headPos(); place(c, [hp.x + 0.25, hp.y + 0.05, hp.z + 0.4], [th.x, th.y - 0.08, th.z]); c.fov = 30; addShake(c, t, 1, 23);
      return { dof: { focus: 1.1, aperture: 0.003, maxblur: 0.012 } }; }
    const th = tv.headPos(); place(c, [th.x - 0.35, th.y + 0.08, th.z + lerp(0.55, 0.45, k)], [hp.x, hp.y - 0.1, hp.z]); c.fov = 32;
    addShake(c, t, 1, 14);
    return { dof: { focus: 1.3, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 9: Japan flies his old commander in ============
function s_fly({ makeStage }) {
  const scene = makeStage({ shadowSize: 30, sunDir: [-30, 40, 30], sun: 2.4 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x3a78b0); u.mid.value.set(0x8ab8d8); u.horizon.value.set(0xe8e0c8);
  scene.fog = new THREE.Fog(0xd8dcd0, 300, 3000);
  const s = sea(5000, false); s.material.color.set(0x6fb0c0); scene.add(s);
  const isl = island(5); isl.position.set(150, 0, -900); scene.add(isl);
  const pl = transport(0xe8e8e8); scene.add(pl);
  const hideStars = []; pl.traverse(o => { if (o.isMesh && o.material.color && o.material.color.getHex() === 0x1d2f6b) hideStars.push(o.parent); }); hideStars.forEach(g => { g.visible = false; });
  const rs = []; pl.traverse(o => { if (o.isMesh && o.geometry.type === 'CircleGeometry') { o.material = o.material.clone(); o.material.color.set(0xc81e1e); rs.push(o); } });
  const c = bigCam(38);
  return { scene, camera: c, update(t) {
    s.tex.offset.y = t * 0.01; pl.spin && pl.spin(t);
    pl.position.set(0, 140 - t * 4, -t * 50); pl.rotation.set(0.04, 0, -0.15 + t * 0.08);
    const k = smooth(t / LEN(9));
    place(c, [lerp(-16, 4, k), 141 - t * 4 + lerp(6, 2, k), -t * 50 + lerp(30, 24, k)], [lerp(-2, 6, k), 138 - t * 4, -t * 50 - 30]);
    addShake(c, t, 2.5, 15);
    return { exposure: 1.05 };
  } };
}

// ============ 10: the commander reads the order - Onoda lowers his rifle ============
function s_lower({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 10, clear: 3.2 }, rays: 7, rayOpts: { opacity: 0.2 } });
  const p = onoda({ worn: 1 }); p.root.position.set(0.55, 0, 0); p.root.rotation.y = -1.5; J.scene.add(p.root);
  const o = officer(true); o.root.position.set(-0.6, 0, 0.05); o.root.rotation.y = 1.5; J.scene.add(o.root);
  const paper = leaflet(9); paper.material = paper.material.clone(); paper.material.map = null; paper.material.color.set(0xf2ecd8); o.j.lWr.add(paper); paper.position.set(0, -0.15, 0.05);
  const c = cam(30); const low = at('lowers', 11, 10);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    const k = easeInOut(range(t, low - 0.2, low + 0.8));
    relax(p, t, { neck: [k * 0.35, 0, 0], spine: [k * 0.1, 0, 0] });
    holdRifle(p, 'port', k, 'low');
    p.setFace(live({ brow: lerp(-0.4, 0.8, k), worry: lerp(0.2, 1, k), smile: lerp(0, -0.3, k), look: [0, lerp(0, -0.6, k)] }, t, 16, 0.4 * (1 - k) + 0.1));
    relax(o, t, { lSh: [-1.1, 0, 0.2], lEl: [-0.9, 0, 0], neck: [0.2, 0, 0] }); o.setHand('l', 'pinch');
    o.setFace(live({ brow: 0.3, worry: 0.3, jaw: 0.08 + Math.max(0, Math.sin(t * 9)) * 0.12, look: [0, -0.4] }, t, 17, 0.3));
    const hp = p.headPos();
    if (t < low + 0.15) {
      place(c, [hp.x - 0.55, hp.y + 0.05, hp.z + 2.6], [hp.x - 0.6, hp.y - 0.2, hp.z]); c.fov = 38;
      addShake(c, t, 1, 17);
      return { dof: { focus: 2.4, aperture: 0.002, maxblur: 0.01 } };
    }
    const kk = easeOut(range(t, low + 0.15, LEN(10)));
    place(c, [hp.x - 0.55, hp.y - 0.04, hp.z + lerp(0.7, 0.55, kk)], [hp.x, hp.y - 0.08, hp.z]); c.fov = 30;
    addShake(c, t, 0.8, 18);
    return { dof: { focus: 0.85, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 11: 29 years - crane up and away, sunset through the jungle ============
function s_end({ makeStage }) {
  const J = jungleSet(makeStage, { jungle: { seed: 11, clear: 9, radius: 45, palms: 60, ferns: 90 }, stage: { sun: 2.6, sunDir: [-30, 8, -40], fog: 0xb8885a, near: 10, far: 90, sky: [0x3a4a7a, 0xd8885a, 0xffc070] }, rays: 10, rayOpts: { color: 0xffb060, opacity: 0.22 } });
  J.scene.userData.key.color.set(0xffa860);
  const p = onoda({ worn: 1 }); J.scene.add(p.root);
  const c = bigCam(40);
  return { scene: J.scene, camera: c, update(t) {
    J.tick(t, c);
    relax(p, t, { neck: [0.1, 0, 0] }); holdRifle(p, 'low');
    p.setFace(live({ brow: 0.6, worry: 0.8, look: [0, -0.2] }, t, 19, 0.3));
    const k = easeInOut(t / LEN(11));
    place(c, [lerp(0.6, 1.5, k), lerp(1.7, 4.5, k), lerp(2.2, 7.5, k)], [0, lerp(1.4, 1.0, k), lerp(0, -6, k)]); c.fov = lerp(34, 50, k);
    addShake(c, t, 0.8, 20);
    return { exposure: 1.0 };
  } };
}

const FN = [s_hook, s_land, s_orders, s_leaflets, s_reads, s_survive, s_alone, s_traveller, s_refuse, s_fly, s_lower, s_end];
export const INCUTS = { 0: [at('soldier', 1, 0)], 2: [at('take', 3, 2) - 0.3], 4: [at('trick', 5, 4) - 0.2], 5: [at('heat', 6, 5)], 6: [at('alone', 7, 6) - 0.15], 7: [at('looking', 8, 7) - 0.1], 8: [at('commander', 9, 8) + 0.1], 10: [at('lowers', 11, 10) + 0.15] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
