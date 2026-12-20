// "What Happens If You Microwave A Boiled Egg" — AH CRICKET cooking reel 2, three.js (cast + kitchen + x-ray egg), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { kitchen, cup, cloud, gauge, TOP, egg, bowl, fork, microwave, xrayEgg, splat, WHITE, YOLK } from './kitchen.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD, VO_END } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B0 = i => BEATS[i][0];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (word, line, beat, fb = 0) => WORD[`${word}@l${line}`] ?? (B0(beat) + fb);
const at = (w, beat) => w - B0(beat);
const BANG = () => at(W('firecracker', 4, 3, 1.0), 3);   // local time of the burst in shot 3
// [t0, t1, text, size]
export const LABELS = [
  [W('normal', 2, 1, 0.6), B0(2), 'TOTALLY NORMAL?', 64],
  [W('firecracker', 4, 3, 1.0), B0(4) - 0.05, 'BANG!', 120],
  [W('hotter', 6, 5, 1.6), B0(6) - 0.05, 'OVER 100°C', 96],
  [W('bubble', 7, 6, 0.6), B0(7) - 0.05, 'NO BUBBLES', 80],
  [W('trigger', 8, 7, 0.7), B0(8), 'TRIGGER', 96],
  [W('steam', 9, 8, 1.0), B0(9), 'STEAM!', 100],
  [W('hundred', 11, 10, 1.4), B0(11) - 0.05, '~100 EGGS', 90],
  [W('loudest', 12, 11, 0.6), B0(12) - 0.05, 'UP TO 133 dB', 76],
  [W('scalding', 13, 12, 2.4), B0(13) - 0.05, 'SCALDING', 96],
  [W('chop', 14, 13, 0.3), DURATION, 'CHOP IT FIRST', 76],
];

export const MAN = { kind: 'man', skin: SKIN.light, hair: 0x7a4a22, hairStyle: 'tousled', shirt: 0x7a4fe0, trim: 0xffffff, pants: 0x2b2f3a, shoes: 0xffffff, eyes: 0x3d6db5 };
export const FRIEND = { kind: 'woman', skin: SKIN.dark, hair: 0x120c08, hairStyle: 'bun', shirt: 0xf2b705, trim: 0xffffff, pants: 0x1f6fe0, shoes: 0xe8392b, eyes: 0x3a2414 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function darkSky(scene, top = 0x050608, mid = 0x10141c, hor = 0x1c2433, fl = 0x07090c) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const MW = V(-0.95, TOP, -0.06);               // microwave on the counter, left of the stove
const PLATE = V(-0.35, TOP + 0.006, 0.08);     // small plate where the egg sits after
function kitchenStage(makeStage) {
  const scene = makeStage({ shadowSize: 2.5, sunDir: [-2, 5, 4], sun: 1.6 });
  scene.environmentIntensity = 0.8;
  const k = kitchen(scene, { props: false });
  const fill = new THREE.PointLight(0xfff0dd, 3, 6, 1.5); fill.position.set(-0.3, 2.2, 1.6); scene.add(fill);
  return { scene, k };
}
function plateWithEgg(scene) {
  const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.07, 0.012, 48), new THREE.MeshPhysicalMaterial({ color: 0x2f6fd0, roughness: 0.2, clearcoat: 1 }));
  pl.position.copy(PLATE); pl.castShadow = pl.receiveShadow = true; scene.add(pl);
  const e = egg(1.15); e.position.copy(PLATE).add(V(0, 0.036, 0)); e.rotation.z = Math.PI / 2 - 0.15; scene.add(e);
  return { pl, e };
}
const person = (scene, o, pos, rotY) => { const p = makePerson(o); p.root.position.copy(pos); p.root.rotation.y = rotY; scene.add(p.root); return p; };
function lab(makeStage) {
  const scene = makeStage({ shadowSize: 1.2, sunDir: [-2, 4, 3], sun: 1.2 });
  darkSky(scene, 0x06121e, 0x0d2a40, 0x1c4a66, 0x081420);
  const rimA = new THREE.PointLight(0xff9a40, 2.5, 3, 1.5); rimA.position.set(-0.6, 0.5, 0.6); scene.add(rimA);
  const rimB = new THREE.PointLight(0x4fa8ff, 2.5, 3, 1.5); rimB.position.set(0.7, 0.3, 0.7); scene.add(rimB);
  const X = xrayEgg(); X.position.y = 0.45; scene.add(X);
  return { scene, X };
}

// ============ 0: man watches the egg spin in the microwave -> ding ============
function s_micro({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const m = microwave(); m.position.copy(MW); scene.add(m);
  const b = bowl(); const e = egg(1.15); scene.add(b, e);
  const man = person(scene, MAN, V(-0.85, 0, 0.62), Math.PI);
  const glow = new THREE.PointLight(0xffc46b, 2.2, 1.6, 1.5); glow.position.set(MW.x, MW.y + 0.16, MW.z + 0.32); scene.add(glow);
  const c = cam(34);
  const cut = 1.15, ding = D(0) - 0.45;
  return { scene, camera: c, update(t) {
    const open = easeOut(range(t, ding + 0.12, D(0)));
    m.userData.update(t, open, t < ding);
    const ang = m.userData.plate.rotation.y;
    const ip = m.localToWorld(m.userData.inside.clone());
    b.position.copy(ip).add(V(Math.cos(ang) * 0.05, 0.004, Math.sin(ang) * 0.05)); e.position.copy(b.position).add(V(0, 0.04, 0)); e.rotation.set(0, ang, Math.PI / 2);
    const dg = range(t, ding, ding + 0.25);
    relax(man, t, { spine: [0.2, 0, 0], chest: [0.08, 0, 0], neck: [0.12 - 0.12 * dg + 0.03 * Math.sin(t * 7), 0.08 * Math.sin(t * 1.7), 0.1 * Math.sin(t * 1.3) + 0.08 * dg], lSh: [-0.3, 0, 0.3], rSh: [-0.3, 0, -0.3], lEl: [-1.2, 0, 0], rEl: [-1.2, 0, 0] });
    man.setFace({ look: [0.25 * Math.sin(t * 3.1), -0.25 + 0.1 * Math.sin(t * 2.3)], brow: 0.4 + 0.3 * Math.max(0, Math.sin(t * 4)) + 0.4 * dg, smile: lerp(0.3, 0.55, range(t, 0, ding)) + 0.4 * dg, wide: 0.5 * dg, blink: blinkAt(t, [0.7, ding + 0.35]) });
    if (t < cut) {   // through the window: the egg turning under the warm light
      const u = easeOut(t / cut);
      place(c, [MW.x - 0.06 + u * 0.03, MW.y + 0.13, MW.z + 0.55 - u * 0.2], [ip.x, ip.y + 0.04, ip.z]); c.fov = 36;
      return { dof: { focus: c.position.distanceTo(ip), aperture: 0.003, maxblur: 0.012 }, bloom: 0.5 };
    }
    // in-shot cut: from beside the microwave onto his face, lit by the window
    const hp = man.headPos(); const u = easeOut(range(t, cut, D(0)));
    glow.intensity = t < ding ? 0.8 : 0.3;
    place(c, [MW.x + 0.45, hp.y - 0.1 + u * 0.03, MW.z + 0.02], [hp.x, hp.y - 0.08, hp.z]); c.fov = lerp(60, 54, u);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 }, exposure: 1.05 };
  } };
}

// ============ 1: egg on the plate, he leans in: looks normal ============
function s_lift({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const m = microwave(); m.position.copy(MW); scene.add(m); m.userData.update(0, 1, false);
  const { e } = plateWithEgg(scene);
  const man = person(scene, MAN, V(-0.3, 0, 0.62), Math.PI);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    relax(man, t, { spine: [0.55, 0, 0], chest: [0.2, 0, 0], neck: [0.2, 0.15 * Math.sin(t * 2), 0.1 * Math.sin(t * 1.6)] });
    const sq = range(t, 0.2, 0.6) * (1 - range(t, 0.85, 1.1));
    man.setFace({ look: [0.3 * Math.sin(t * 2.5), -0.7], brow: lerp(0.6, -0.6, sq) + 0.7 * range(t, 0.9, 1.2), smile: 0.15 + 0.25 * range(t, 1.0, 1.3), worry: 0.3 * sq, puff: 0.15 * sq, blink: blinkAt(t, [0.9]) });
    const k = easeInOut(t / D(1));
    const E = e.position;
    const hp = man.headPos();
    const cp = V(E.x + 0.04, lerp(E.y + 0.05, hp.y - 0.02, k), lerp(E.z - 0.2, -0.28, k));
    place(c, cp, [lerp(E.x, hp.x, k), lerp(E.y, hp.y - 0.08, k), lerp(E.z, hp.z, k)]);
    c.fov = 44;
    return { dof: { focus: c.position.distanceTo(k < 0.5 ? E : hp), aperture: 0.002, maxblur: 0.008 } };
  } };
}

// ============ 2: the fork comes in, slow ============
function s_poke({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { e } = plateWithEgg(scene);
  const f = fork(); scene.add(f);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const E = e.position;
    const u = easeOut(range(t, 0.0, D(2) + 0.3));
    f.rotation.order = 'YXZ'; f.position.copy(E).add(V(lerp(0.18, 0.042, u), lerp(0.11, 0.022, u), 0.004)); f.rotation.set(-0.5, Math.PI / 2, Math.PI / 2);
    e.scale.setScalar(1.15 * (1 + 0.02 * Math.sin(t * 30) * range(t, 1.0, D(2))));   // it's trembling
    place(c, [E.x + 0.03 + t * 0.006, E.y + 0.04, E.z + 0.22 - t * 0.02], [E.x + 0.03, E.y + 0.01, E.z]); c.fov = 36;
    addShake(c, t, 0.6, 1);
    return { dof: { focus: c.position.distanceTo(E), aperture: 0.006, maxblur: 0.016 } };
  } };
}

// ============ 3: BANG — yolk everywhere, they both jump ============
function s_bang({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { e } = plateWithEgg(scene);
  const f = fork(); scene.add(f);
  const sp = splat(160, 12, 1.1, 0.8); sp.position.copy(e.position); scene.add(sp);
  const chunks = splat(14, 5, 0.9, 1.0, 4); chunks.position.copy(e.position); scene.add(chunks);
  const puff = cloud(10, 'steam', 31); puff.position.copy(e.position); scene.add(puff);
  const man = person(scene, MAN, V(-0.3, 0, 0.6), Math.PI);
  const fr = person(scene, FRIEND, V(0.3, 0, 0.85), Math.PI + 0.45);
  const c = cam(34);
  const bang = BANG(), cut = bang + 0.5;
  return { scene, camera: c, update(t) {
    const E = e.position;
    f.rotation.order = 'YXZ'; f.position.copy(E).add(V(0.042 + 0.3 * range(t, bang, bang + 0.3), 0.022 + 0.2 * range(t, bang, bang + 0.3), 0.004)); f.rotation.set(-0.5 - 3 * range(t, bang, bang + 0.4), Math.PI / 2, Math.PI / 2);
    e.visible = t < bang; sp.userData.update(t - bang); chunks.userData.update(t - bang);
    if (t < bang) e.scale.setScalar(1.15 * (1 + 0.03 * Math.sin(t * 40) * range(t, bang - 0.6, bang))); puff.userData.update(t, c, range(t, bang, bang + 1.2), 0.25, 0.12);
    const jump = range(t, bang + 0.02, bang + 0.25);
    relax(man, t, { spine: [0.4 - 0.6 * jump, 0, 0], neck: [0.35 - 0.6 * jump, 0, 0], lSh: [-0.7 * jump, 0, 0.5 * jump + 0.14], rSh: [-0.7 * jump, 0, -0.5 * jump - 0.14], lEl: [-1.9 * jump - 0.3, 0, 0], rEl: [-1.9 * jump - 0.3, 0, 0] });
    man.root.position.z = 0.6 + 0.15 * easeOut(jump);
    const gr = range(t, bang + 0.5, bang + 0.8);
    man.setFace({ wide: jump * (1 - 0.3 * gr), o: jump * 0.9 * (1 - gr), jaw: 0.25 * gr, brow: jump, worry: 0.5 * jump + 0.5 * gr, look: [0.3 * gr, -0.5 + 0.4 * jump], blink: t > bang && t < bang + 0.07 ? 1 : 0 });
    relax(fr, t, { spine: [-0.2 * jump, 0, 0], lSh: [-0.6 * jump, 0, 0.3], rSh: [-0.6 * jump, 0, -0.3], lEl: [-2.0 * jump - 0.3, 0, 0], rEl: [-2.0 * jump - 0.3, 0, 0] });
    const lol = range(t, bang + 0.7, bang + 1.0);
    fr.setFace({ wide: jump * (1 - 0.7 * lol), o: jump * (1 - lol), smile: 0.95 * lol, jaw: 0.4 * lol * (0.6 + 0.4 * Math.sin(t * 22)), brow: jump, look: [0.5 - 0.3 * lol, 0], blink: blinkAt(t, [bang + 1.3]) });
    if (t < cut) {   // macro on the egg as it pops
      place(c, [E.x + 0.02, E.y + 0.04, E.z + 0.24], [E.x + 0.01, E.y + 0.02, E.z]); c.fov = 38;
      if (t > bang) addShake(c, t, 6 * Math.exp(-(t - bang) * 4), 3);
      return { flash: t > bang && t < bang + 0.06 ? [255, 250, 220, 0.85] : null, bloom: 0.5, dof: { focus: 0.2, aperture: 0.004, maxblur: 0.012 } };
    }
    // in-shot cut: wide on both of them jumping, yolk on his face
    const hp = man.headPos(); const u = easeOut(range(t, cut, D(3)));
    const fp = fr.headPos(); const mid = hp.clone().lerp(fp, 0.5);
    place(c, [mid.x, mid.y + 0.12, -0.25 + u * 0.05], [mid.x, mid.y - 0.05, mid.z]); c.fov = 58;
    addShake(c, t, 2, 5);
    return { bloom: 0.4 };
  } };
}

// ============ 4: dive into the egg (x-ray) ============
function s_dive({ makeStage }) {
  const L = lab(makeStage);
  const c = cam(36);
  return { scene: L.scene, camera: c, update(t) {
    L.X.userData.update(t, 0.35, 0); L.X.rotation.y = t * 0.4;
    const k = easeInOut(t / D(4));
    place(c, [lerp(0.6, 0.12, k), 0.45 + lerp(0.5, 0.05, k), lerp(2.6, 1.05, k)], [0, 0.45, 0]); c.fov = 40;
    return { bloom: 0.6, flash: t < 0.12 ? [255, 255, 255, 0.7 * (1 - t / 0.12)] : null };
  } };
}

// ============ 5: pockets of water superheat (gauge past 100) ============
function s_pockets({ makeStage }) {
  const L = lab(makeStage);
  const gg = gauge({ max: 150, step: 50, unit: '°C', zones: [[0, 60, '#3fae5a'], [60, 100, '#f2b21b'], [100, 150, '#e2352b']] });
  gg.scale.setScalar(0.42); gg.position.set(0.02, 0.36, 0.55); L.scene.add(gg);
  const c = cam(38);
  return { scene: L.scene, camera: c, update(t) {
    const heat = easeInOut(range(t, 0.2, D(5) - 0.4));
    L.X.userData.update(t, heat, 0.3 * heat);
    gg.userData.set(lerp(20, 112, heat) + (heat > 0.95 ? Math.sin(t * 30) * 1.5 : 0));
    const k = easeOut(t / D(5));
    place(c, [lerp(-0.25, 0.05, k), 0.62, lerp(1.25, 1.05, k)], [0.03, 0.42, 0]); c.fov = 48;
    return { bloom: 0.45 };
  } };
}

// ============ 6: ...but they can't bubble (tremble, nothing happens) ============
function s_still({ makeStage }) {
  const L = lab(makeStage);
  const c = cam(36);
  return { scene: L.scene, camera: c, update(t) {
    L.X.userData.update(t, 1, 1.4);
    const a = lerp(0.7, -0.4, easeInOut(t / D(6)));
    place(c, [Math.sin(a) * 0.95, 0.5, Math.cos(a) * 0.95], [0, 0.44, 0]); c.fov = 40;
    return { bloom: 0.45 };
  } };
}

// ============ 7: the fork is the trigger ============
function s_trigger({ makeStage }) {
  const L = lab(makeStage);
  const f = fork(); f.scale.setScalar(9); L.scene.add(f);
  const c = cam(38);
  return { scene: L.scene, camera: c, update(t) {
    L.X.userData.update(t, 1, 1.2);
    const u = easeIn(range(t, 0.1, 0.9));
    f.position.set(0.05, 0.5, lerp(1.6, 0.55, u)); f.rotation.set(0.15, 0, 0);
    place(c, [0.45, 0.6, 1.3], [-0.02, 0.45, 0.1]); c.fov = 46;
    if (t > 0.9) addShake(c, t, 3 * Math.exp(-(t - 0.9) * 4), 2);
    return { bloom: 0.5, flash: t > 0.9 && t < 0.97 ? [255, 255, 255, 0.4] : null };
  } };
}

// ============ 8: every pocket flashes into steam at once ============
function s_flash({ makeStage }) {
  const L = lab(makeStage);
  const P = L.X.userData.pockets;
  const steams = P.map((m, i) => { const s = cloud(5, 'steam', 50 + i); L.scene.add(s); return s; });
  const c = cam(38);
  return { scene: L.scene, camera: c, update(t) {
    L.X.userData.update(t, 1, 0.5);
    P.forEach((m, i) => {
      const tt = 0.15 + i * 0.05, u = range(t, tt, tt + 0.1);
      m.scale.setScalar(1 + u * 2.5); m.visible = u < 1;
      const s = steams[i]; s.position.copy(m.position).add(L.X.position);
      s.userData.update(t, c, range(t, tt, tt + 1.0), 0.18, 0.12);
    });
    const k = easeOut(t / D(8));
    place(c, [lerp(0.1, -0.05, k), 0.5, lerp(0.95, 1.2, k)], [0, 0.45, 0]); c.fov = 42;
    addShake(c, t, 2.5 * range(t, 0.15, 0.4), 4);
    return { bloom: 0.8 };
  } };
}

// ============ 9: it rips through the egg white ============
function s_rip({ makeStage }) {
  const L = lab(makeStage);
  const sp = splat(140, 22, 0.6, 5, 4, 0.5); sp.position.set(0, 0.45, 0); L.scene.add(sp);
  const big = cloud(28, 'steam', 8); big.position.set(0, 0.4, 0); L.scene.add(big);
  const c = cam(40);
  const go = 0.25;
  return { scene: L.scene, camera: c, update(t) {
    L.X.userData.update(t, 1, 2);
    const s = 1 + 0.25 * easeIn(range(t, 0, go)); L.X.scale.set(s, s, s); L.X.visible = t < go;
    sp.userData.update(t - go); big.userData.update(t, c, range(t, go, go + 2.2), 0.8, 0.45);
    place(c, [0.15, 0.55, 1.9 + 0.3 * easeOut(range(t, go, D(9)))], [0, 0.5, 0]); c.fov = 46;
    if (t > go) addShake(c, t, 6 * Math.exp(-(t - go) * 3), 6);
    return { bloom: 0.6, flash: t > go && t < go + 0.05 ? [255, 255, 255, 0.5] : null };
  } };
}

// ============ 10: scientists microwaved ~100 eggs ============
function s_lab100({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 3], sun: 1.8 });
  const bench = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.06, 1.4), new THREE.MeshStandardMaterial({ color: 0x3e5a72, roughness: 0.35 })); bench.position.y = 0.87; bench.receiveShadow = true; scene.add(bench);
  for (let i = 0; i < 4; i++) { const m = microwave(); m.position.set(-0.8 + i * 0.55, 0.9, -0.95); scene.add(m); m.userData.update(i, 0, true); }
  const eggs = [], pops = [];
  for (let i = 0; i < 100; i++) { const x = (i % 10 - 4.5) * 0.17, z = (Math.floor(i / 10) - 4.5) * 0.11; const e = egg(1.1); e.position.set(x, 0.93, z); e.rotation.z = Math.PI / 2; scene.add(e); eggs.push(e); }
  [7, 23, 45, 58, 66, 81, 92].forEach((i, k) => { const s = splat(30, 40 + k, 0.8); s.position.copy(eggs[i].position); scene.add(s); pops.push([i, s, 0.5 + k * 0.25]); });
  const c = cam(40);
  return { scene, camera: c, update(t) {
    pops.forEach(([i, s, tt]) => { eggs[i].visible = t < tt; s.userData.update(t - tt); });
    const k = easeInOut(t / D(10));
    place(c, [lerp(-0.7, 0.5, k), lerp(1.25, 1.15, k), lerp(0.95, 0.85, k)], [lerp(-0.25, 0.25, k), 0.92, -0.1]); c.fov = 46;
    return { bloom: 0.4 };
  } };
}

// ============ 11: louder than a rock concert (dB meter) ============
function s_db({ makeStage }) {
  const L = lab(makeStage); L.X.visible = false;
  const gg = gauge({ max: 140, step: 20, unit: 'dB', zones: [[0, 85, '#3fae5a'], [85, 110, '#f2b21b'], [110, 140, '#e2352b']] });
  gg.position.set(0, 0.6, 0.2); L.scene.add(gg);
  const e = egg(4); e.position.set(0, 0.12, 0.25); e.rotation.z = Math.PI / 2; L.scene.add(e);
  const sp = splat(60, 33, 0.9); sp.position.copy(e.position); L.scene.add(sp);
  const rings = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.006, 8, 64), new THREE.MeshBasicMaterial({ color: 0xffe11a, transparent: true })); r.position.copy(e.position); L.scene.add(r); rings.push(r); }
  const c = cam(40);
  const pop = 0.35;
  return { scene: L.scene, camera: c, update(t) {
    e.visible = t < pop; sp.userData.update(t - pop);
    rings.forEach((r, i) => { const u = range(t, pop + i * 0.12, pop + i * 0.12 + 0.9); r.visible = u > 0 && u < 1; r.scale.setScalar(0.3 + u * 4); r.material.opacity = 1 - u; r.lookAt(c.position); });
    gg.userData.set(kf(t, [[0, 0], [pop, 0], [pop + 0.35, 133], [pop + 0.5, 126], [pop + 0.7, 133]], easeOut) + (t > pop + 0.7 ? Math.sin(t * 40) * 1.2 : 0));
    const k = easeOut(t / D(11));
    place(c, [0.08, 0.5, lerp(1.45, 1.2, k)], [0, 0.48, 0.2]); c.fov = 44;
    if (t > pop) addShake(c, t, 4 * Math.exp(-(t - pop) * 3), 1);
    return { bloom: 0.6, flash: t > pop && t < pop + 0.06 ? [255, 255, 255, 0.6] : null };
  } };
}

// ============ 12: the yolk stays scalding (x-ray) -> he goes to bite, stops ============
function s_heat({ makeStage }) {
  const L = lab(makeStage);
  const wisp = cloud(8, 'steam', 70); wisp.position.set(0, 0.85, 0); L.scene.add(wisp);
  const c = cam(38);
  const K = kitchenStage(makeStage);
  const man = person(K.scene, MAN, V(-0.3, 0, 0.9), Math.PI + 0.2);
  const e = egg(1.15); K.scene.add(e);
  const steam = cloud(8, 'steam', 71); K.scene.add(steam); steam.userData.keepTint = true; steam.children.forEach(m => m.material.uniforms.uTint.value.setRGB(1.8, 1.8, 1.9));
  const cut = at(W('scalding', 13, 12, 2.4), 12) - 0.2;
  return { get scene() { return this._s || L.scene; }, camera: c, update(t) {
    if (t < cut) {
      this._s = L.scene;
      L.X.userData.update(t, 1, 0.3); L.X.userData.yolk.material.color.setRGB(0.9, 0.12, 0.02); L.X.userData.yolk.material.emissive.setRGB(1, 0.15, 0.01); L.X.userData.yolk.material.emissiveIntensity = 0.55 + 0.15 * Math.sin(t * 6);
      wisp.userData.update(t, c, (t * 0.6) % 1, 0.4, 0.1);
      const k = easeInOut(t / cut);
      place(c, [lerp(0.3, 0.05, k), lerp(0.7, 0.55, k), lerp(1.2, 0.95, k)], [0, 0.45, 0]); c.fov = 40;
      return { bloom: 0.5 };
    }
    this._s = K.scene;
    const lt = t - cut;
    relax(man, t, {}); man.root.updateMatrixWorld(true);
    const hp = man.headPos();
    const near = easeOut(range(lt, 0, 0.5)) * (1 - 0.6 * easeInOut(range(lt, 0.6, 0.9)));
    const tgt = man.mouthPos().clone().add(V(0.02, -0.03, lerp(0.25, 0.06, near)).applyAxisAngle(V(0, 1, 0), man.root.rotation.y));
    ikArm(man, 'r', tgt, hp.clone().add(V(-0.5, -0.6, 0.0)), V(0, 1, 0)); man.setHand('r', 'pinch');
    e.position.copy(man.j.rWr.localToWorld(V(0, -0.1, 0.02))); e.rotation.set(0, 0, 0.3);
    steam.position.copy(e.position); steam.userData.update(t, c, (lt * 0.8) % 1, 0.25, 0.05);
    const stop = range(lt, 0.55, 0.75);
    const blow = range(lt, 0.9, 1.1) * (0.7 + 0.3 * Math.sin(lt * 18));
    man.setFace({ jaw: 0.5 * near * (1 - stop), wide: stop * (1 - 0.5 * blow), brow: stop * 0.8, worry: stop * 0.6, puff: blow, o: 0.3 * blow, look: [0, -0.4], blink: blinkAt(lt, [0.6]) });
    place(c, [hp.x + 0.25, hp.y - 0.08, hp.z - 0.85], [hp.x + 0.03, hp.y - 0.12, hp.z]); c.fov = 34;
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 13: friend chops it up; both grin ============
function s_chop({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const board = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.02, 0.24), new THREE.MeshStandardMaterial({ color: 0xc08a52, roughness: 0.6 })); board.position.set(-0.35, TOP + 0.01, 0.06); board.receiveShadow = true; scene.add(board);
  const pieces = []; const r = rng(3);
  for (let i = 0; i < 8; i++) { const g = new THREE.Group(); const w = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.016, 0.02), WHITE()); g.add(w);
    if (i % 2) { const y = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.009, 0.012), YOLK()); y.position.y = 0.006; g.add(y); }
    g.userData = { x: -0.42 + (i % 4) * 0.025 + r() * 0.01, z: 0.04 + Math.floor(i / 4) * 0.03, rz: r() * 6 }; g.position.set(g.userData.x, TOP + 0.03, g.userData.z); g.rotation.y = g.userData.rz; scene.add(g); pieces.push(g); }
  const whole = egg(1.15); whole.position.set(-0.36, TOP + 0.045, 0.06); whole.rotation.z = Math.PI / 2; scene.add(whole);
  const knife = new THREE.Group();
  const blade = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.04, 0.16), new THREE.MeshStandardMaterial({ color: 0xe2e6ea, metalness: 1, roughness: 0.15 })); blade.position.z = -0.08; knife.add(blade);
  const hnd = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.022, 0.1), new THREE.MeshStandardMaterial({ color: 0x222222 })); hnd.position.z = 0.05; knife.add(hnd); scene.add(knife);
  const fr = person(scene, FRIEND, V(-0.35, 0, 0.6), Math.PI);
  const man = person(scene, MAN, V(0.2, 0, 0.8), Math.PI + 0.9);
  const c = cam(36);
  const cut = 1.6;
  return { scene, camera: c, update(t) {
    const chops = Math.min(5, Math.floor(t / 0.2));
    const ch = Math.abs(Math.sin(t * Math.PI / 0.2));
    knife.position.set(-0.36 + (chops % 3) * 0.02, TOP + 0.03 + ch * 0.06, 0.06); knife.rotation.set(0, Math.PI / 2, 0);
    whole.visible = t < 0.2; pieces.forEach(p => p.visible = t >= 0.2);
    const up = easeInOut(range(t, cut - 0.2, cut + 0.3)); relax(fr, t, { spine: [0.3 - 0.2 * up, 0, 0], neck: [0.35 - 0.35 * up, 0, 0] }); fr.root.updateMatrixWorld(true);
    const fh = fr.headPos();
    ikArm(fr, 'r', knife.position.clone().add(V(0, 0.03, 0.12)), fh.clone().add(V(-0.5, -0.6, 0.2)), V(0, 1, 0)); fr.setHand('r', 'fist');
    const fl = Math.max(0, Math.sin((t - cut - 0.4) * 9)) * range(t, cut + 0.4, cut + 0.75) * (1 - range(t, cut + 0.75, cut + 0.8));
    fr.setFace({ smile: t > cut ? 0.75 + 0.2 * range(t, cut + 0.3, cut + 0.8) : 0.3 + 0.1 * Math.sin(t * 5), look: t > cut ? [0.3 - 0.3 * range(t, cut + 0.2, cut + 0.5), 0.1] : [0.15 * Math.sin(t * 4), -0.7], brow: t > cut ? 0.3 + 0.7 * fl : 0, blink: blinkAt(t, [1.2, cut + 1.3]) });
    if (t > cut) fr.j.neck && fr.j.neck.rotation && (fr.j.neck.rotation.x += 0.12 * Math.sin((t - cut) * 6) * range(t, cut + 0.9, cut + 1.2));
    relax(man, t, { neck: [0.15 + 0.1 * Math.sin(t * 6), 0, 0.05 * Math.sin(t * 2)] }); man.setFace({ smile: 0.6 + 0.3 * Math.sin(t * 3) ** 2, jaw: 0.15 * Math.max(0, Math.sin(t * 9)), look: [-0.5, -0.2], blink: blinkAt(t, [0.8, 2.2]) });
    if (t < cut) {
      const P = V(-0.36, TOP + 0.03, 0.06); const u = easeOut(t / cut);
      place(c, [P.x - 0.24 + u * 0.04, P.y + 0.16, P.z + 0.22 - u * 0.04], [P.x, P.y + 0.01, P.z]); c.fov = 38;
      return { dof: { focus: 0.35, aperture: 0.003, maxblur: 0.012 } };
    }
    // in-shot cut: her smug grin to camera
    const u = easeOut(range(t, cut, D(13)));
    place(c, [fh.x + 0.18, fh.y - 0.02, fh.z - 0.85 + u * 0.08], [fh.x, fh.y - 0.07, fh.z]); c.fov = 34;
    return { dof: { focus: c.position.distanceTo(fh), aperture: 0.002, maxblur: 0.01 } };
  } };
}

const FN = [s_micro, s_lift, s_poke, s_bang, s_dive, s_pockets, s_still, s_trigger, s_flash, s_rip, s_lab100, s_db, s_heat, s_chop];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 0: [1.15], 3: [BANG() + 0.5], 12: [at(W('scalding', 13, 12, 2.4), 12) - 0.2], 13: [1.6] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
