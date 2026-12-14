// "Why You Never Throw Water On A Grease Fire" — AH CRICKET cooking reel, three.js (cast + kitchen + x-ray), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { kitchen, pan, lid, cup, WATER, flames, cloud, gauge, timer, oxygen, TOP } from './kitchen.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD, VO_END } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];

// absolute time of a word (voice timeline) or the beat start + fallback offset
const B0 = i => BEATS[i][0];
const W = (word, line, beat, fb = 0) => WORD[`${word}@l${line}`] ?? (B0(beat) + fb);
const at = (w, beat) => w - B0(beat);
// [t0, t1, text, size]
export const LABELS = [
  [W('water', 2, 1, 1.2), W('water', 2, 1, 1.2) + 1.1, 'WATER?!', 84],
  [W('worst', 3, 2, 0.8), W('worst', 3, 2, 0.8) + 1.3, 'WORST IDEA', 70],
  [W('heavier', 4, 3, 0.6), W('heavier', 4, 3, 0.6) + 1.6, 'WATER SINKS', 70],
  [W('three', 5, 4, 0.6), B0(5) - 0.05, '300°C+', 96],
  [W('steam', 6, 5, 1.2), W('steam', 6, 5, 1.2) + 1.0, 'STEAM!', 90],
  [W('seventeen', 7, 6, 0.9), B0(7) - 0.1, '1,700×', 110],
  [W('fireball', 9, 8, 1.0), W('fireball', 9, 8, 1.0) + 1.4, 'FIREBALL', 84],
  [W('heat', 11, 10, 0.5), B0(11), 'HEAT OFF', 84],
  [W('lid', 12, 11, 0.6), B0(12), 'LID ON', 90],
  [W('air', 13, 12, 1.0), B0(13), 'NO AIR = NO FIRE', 58],
  [W('covered', 14, 13, 0.6), B0(14), 'WAIT TILL IT COOLS', 52],
  [W('never', 15, 14, 0.4), DURATION, 'NEVER MOVE IT', 70],
];

export const DAD = { kind: 'man', skin: SKIN.brown, hair: 0x15100c, hairStyle: 'short', shirt: 0xd8452f, trim: 0xf6f0e6, pants: 0x2b3a55, shoes: 0x3a2a20, eyes: 0x3a2414, sleeves: 'short' };
export const GIRL = { kind: 'girl', skin: SKIN.tan, hair: 0x1c120c, hairStyle: 'bob', shirt: 0x24b3a8, trim: 0xffffff, pants: 0x6a4fb3, shoes: 0xffffff, eyes: 0x4a2c18 };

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
const PAN = V(-0.15, TOP + 0.013, 0.06);     // pan on the front-left burner
const DADPOS = V(-0.08, 0, 0.74);
const KIT = { scene: null };
function kitchenStage(makeStage, o = {}) {
  const scene = makeStage({ shadowSize: 2.5, sunDir: [-2, 5, 4], sun: 1.6, ...o });
  scene.environmentIntensity = 0.8;
  const k = kitchen(scene, o);
  const fill = new THREE.PointLight(0xfff0dd, 3, 6, 1.5); fill.position.set(0.4, 2.2, 1.6); scene.add(fill);
  return { scene, k };
}
function panOnStove(scene) {
  const p = pan(); p.position.copy(PAN); scene.add(p);
  const f = flames(11, 0.1, 3); f.position.copy(PAN).add(V(0, 0.035, 0)); scene.add(f);
  return { p, f };
}
function dadAt(scene, pos = DADPOS, rotY = Math.PI) { const d = makePerson(DAD); d.root.position.copy(pos); d.root.rotation.y = rotY; scene.add(d.root); return d; }
function girlAt(scene, pos, rotY) { const g = makePerson(GIRL); g.root.position.copy(pos); g.root.rotation.y = rotY; scene.add(g.root); return g; }
const fireFlash = (t, k) => [255, 120, 20, k * (0.05 + 0.025 * Math.sin(t * 20))];

// ============ 0: the pan bursts into flame -> dad jumps back ============
function s_hook({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const d = dadAt(scene);
  const c = cam(34);
  const ign = 0.12, cut = 0.95;
  return { scene, camera: c, update(t) {
    const k = kf(t, [[0, 0.15], [ign, 0.2], [ign + 0.25, 1.4], [ign + 0.6, 1.1]]);
    f.userData.update(t, c, k, 0.36);
    const jump = range(t, ign + 0.05, ign + 0.35);
    relax(d, t, { spine: [-0.18 * jump, 0, 0], chest: [-0.1 * jump, 0, 0], neck: [-0.15 * jump, 0, 0],
      lSh: [-1.6 * jump, 0, 0.5 * jump + 0.14], rSh: [-1.6 * jump, 0, -0.5 * jump - 0.14], lEl: [-1.4 * jump - 0.3, 0, 0], rEl: [-1.4 * jump - 0.3, 0, 0] });
    d.root.position.z = DADPOS.z + 0.12 * easeOut(jump);
    d.setHand('l', 'open'); d.setHand('r', 'open');
    d.setFace({ wide: jump, o: jump * 0.8, brow: jump * 0.9 + 0.1, worry: 0.4 * jump, look: [0, -0.4 + 0.3 * jump], blink: blinkAt(t, [1.8]) });
    if (t < cut) {   // low macro on the pan as it ignites, pushing in
      const u = easeOut(t / cut);
      place(c, [PAN.x + lerp(0.75, 0.55, u), PAN.y + lerp(0.22, 0.16, u), PAN.z + lerp(0.8, 0.6, u)], [PAN.x, PAN.y + 0.14, PAN.z]);
      c.fov = 38; if (t > ign) addShake(c, t, 2.5 * (1 - range(t, ign, cut)), 2);
      return { bloom: 0.65, exposure: 0.95, flash: t > ign && t < ign + 0.12 ? [255, 200, 120, 0.5] : null };
    }
    // reverse angle: through the flames onto dad's lit face
    const hp = d.headPos(); const u = easeOut(range(t, cut, B0(1) - B0(0)));
    place(c, [PAN.x - 0.02 + u * 0.03, PAN.y + 0.26, -0.25], [hp.x, hp.y - 0.12, hp.z]);
    c.fov = lerp(30, 27, u); addShake(c, t, 1.5, 4);
    return { bloom: 0.6, exposure: 0.95, flash: fireFlash(t, 1), dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.008 } };
  } };
}

// ============ 1: glass under the tap -> dad winds up with the water ============
function s_water({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const d = dadAt(scene, V(0.3, 0, 1.2), Math.PI);
  const g = cup(); scene.add(g);
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.008, 1, 12), WATER()); scene.add(stream);
  const c = cam(34);
  const cut = 1.05;
  return { scene, camera: c, update(t) {
    f.userData.update(t, c, 1.25, 0.5);
    if (t < cut) {        // macro: water pouring into the glass in the sink
      const fill = range(t, 0, cut);
      g.position.set(0.95, TOP + 0.005, -0.06); g.rotation.set(0, 0, 0);
      g.userData.water.scale.y = 0.2 + fill * 0.8; g.userData.water.position.y = 0.048 * (0.2 + fill * 0.8);
      stream.visible = true; stream.scale.y = 0.16; stream.position.set(0.95, TOP + 0.2, -0.06);
      d.root.visible = false;
      const u = easeOut(t / cut);
      place(c, [1.18 - u * 0.05, TOP + 0.18, 0.28 - u * 0.06], [0.95, TOP + 0.08, -0.06]); c.fov = 30;
      return { flash: fireFlash(t, 0.6), dof: { focus: 0.4, aperture: 0.002, maxblur: 0.01 } };
    }
    d.root.visible = true; stream.visible = false;
    const lt = t - cut, wind = easeInOut(range(lt, 0.1, 1.2));
    relax(d, t, { spine: [0.05, 0.25 * wind, 0], chest: [0, 0.2 * wind, 0], neck: [0.05, -0.3 * wind, 0] });
    d.root.updateMatrixWorld(true);
    // left hand brings the glass up and back (wind-up), pole = elbow out
    const hp = d.headPos();
    const fwd = V(Math.sin(d.root.rotation.y), 0, Math.cos(d.root.rotation.y));
    const side = V(-fwd.z, 0, fwd.x);  // dad's left
    const tgt = hp.clone().addScaledVector(fwd, lerp(0.32, 0.22, wind)).addScaledVector(side, lerp(0.16, 0.24, wind)).add(V(0, lerp(-0.42, -0.22, wind), 0));
    ikArm(d, 'l', tgt, hp.clone().addScaledVector(side, 0.8).add(V(0, -0.6, 0)), V(0, 1, 0));
    d.setHand('l', 'hold');
    d.setHand('r', 'fist');
    const wp = d.j.lWr.localToWorld(V(0, -0.1, 0.02)); g.position.copy(wp).add(V(0, -0.06, 0)); g.rotation.set(0, 0, 0);
    g.userData.water.scale.y = 1; g.userData.water.position.y = 0.048;
    d.setFace({ brow: -0.9, smile: -0.3, look: [0.4, -0.2], blink: blinkAt(lt, [0.3]) });
    // low hero angle, slow push in
    const u = easeOut(lt / 1.5);
    place(c, [hp.x + 0.3 - u * 0.08, 1.15 + u * 0.05, 0.1 + u * 0.08], [hp.x + 0.05, hp.y - 0.25, hp.z]); c.fov = 56;
    c.fov = 40; addShake(c, t, 1.2, 5);
    return { flash: fireFlash(t, 0.8), dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 2: bullet-time — the water flies at the burning pan ============
function s_throw({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const g = cup(); scene.add(g);
  const r = rng(8); const drops = [];
  const dm = WATER();
  for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.006 + r() * 0.01, 14, 10), dm); m.userData = { o: r(), s: [r() - 0.5, r() - 0.5, r() - 0.5] }; scene.add(m); drops.push(m); }
  const blob = new THREE.Mesh(new THREE.SphereGeometry(0.03, 24, 16), dm); scene.add(blob);
  const c = cam(36);
  const A = V(0.45, 1.35, 0.6);           // glass release point
  const dur = B0(3) - B0(2);
  return { scene, camera: c, update(t) {
    // time slows down to almost frozen just before the water lands
    const p = kf(t, [[0, 0.0], [0.9, 0.55], [dur, 0.72]], easeOut);
    f.userData.update(t * 0.4, c, 1.2, 0.5);
    g.position.copy(A).add(V(0.06, 0.02 - p * 0.1, 0.05)); g.rotation.set(0, 0, 1.6 * Math.min(1, p * 3));
    const arc = u => { const x = lerp(A.x, PAN.x, u), z = lerp(A.z, PAN.z, u); const y = lerp(A.y, PAN.y + 0.05, u) + Math.sin(u * Math.PI) * 0.25; return V(x, y, z); };
    blob.position.copy(arc(p)); blob.scale.set(1.6, 0.8, 1.0);
    for (const m of drops) {
      const u = clamp(p - m.userData.o * 0.22); const q = arc(u); const sp = m.userData.s;
      m.position.set(q.x + sp[0] * 0.08 * u, q.y + sp[1] * 0.06 * u, q.z + sp[2] * 0.08 * u); m.visible = u > 0.01;
    }
    // orbiting camera (bullet time) around the flying water
    const ctr = arc(p); const a = lerp(0.6, -0.5, easeInOut(t / dur));
    place(c, [ctr.x + Math.sin(a) * 0.65, ctr.y + 0.1, ctr.z + Math.cos(a) * 0.65], [ctr.x, ctr.y - 0.05, ctr.z]);
    const freeze = range(t, 1.2, 1.5);
    return { bloom: 0.4, exposure: 1.0 - freeze * 0.15, flash: freeze > 0 ? [255, 30, 20, 0.18 * freeze] : fireFlash(t, 0.5), dof: { focus: 0.65, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ---------- x-ray cutaway lab (dark studio, the pan cut in half, oil deep enough to see) ----------
function xrayLab(makeStage) {
  const scene = makeStage({ shadowSize: 1, sunDir: [-2, 4, 3], sun: 1.2 });
  darkSky(scene);
  const p = pan({ cut: true, r: 0.14 }); p.scale.setScalar(1.6); scene.add(p);
  const oil = p.userData.oil, face = p.userData.face;
  oil.scale.y = 2.4; oil.position.y = 0.04; face.scale.y = 2.4; face.position.y = 0.04;
  const burner = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.02, 64), new THREE.MeshStandardMaterial({ color: 0x220800, emissive: 0xff3a00, emissiveIntensity: 0.9 })); burner.position.y = -0.03; scene.add(burner);
  const rim = new THREE.PointLight(0xff9a40, 3, 2, 1.5); rim.position.set(0, 0.45, 0.2); scene.add(rim);
  const blue = new THREE.PointLight(0x4fa8ff, 2.2, 2, 1.5); blue.position.set(0.5, 0.2, 0.6); scene.add(blue);
  const f = flames(9, 0.17, 5); f.position.y = 0.15; scene.add(f);
  // surface y of the oil and bottom of the pan in world units
  return { scene, p, f, top: (0.04 + 0.042) * 1.6, bot: 0.012 };
}
function makeDrops(scene, n, seed = 2, R = 0.016) {
  const r = rng(seed); const out = [];
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(R * (0.7 + r() * 0.6), 20, 14), WATER()); m.userData = { x: (r() - 0.5) * 0.32, z: 0.01 + r() * 0.03, d: r() * 0.5, w: r() * 6 }; scene.add(m); out.push(m); }
  return out;
}

// ============ 3: water is heavier -> sinks to the bottom ============
function s_sink({ makeStage }) {
  const L = xrayLab(makeStage);
  const drops = makeDrops(L.scene, 9, 2);
  const c = cam(34);
  const dur = B0(4) - B0(3);
  return { scene: L.scene, camera: c, update(t) {
    L.f.userData.update(t, c, 0.55, 0.35);
    for (const m of drops) {
      const u = range(t, 0.2 + m.userData.d, 1.6 + m.userData.d);
      const y = u <= 0 ? L.top + 0.3 - 0 : lerp(L.top + 0.25, L.bot, easeIn(Math.min(1, u * 1.15)));
      m.position.set(m.userData.x + Math.sin(t * 3 + m.userData.w) * 0.004, Math.max(L.bot, y), m.userData.z);
      m.visible = t > 0.15 + m.userData.d * 0.5;
      m.scale.set(1, u > 0 && u < 1 ? 1.15 : 1, 1);
    }
    const k = easeInOut(t / dur);
    c.fov = 40; place(c, [lerp(0.2, -0.05, k), lerp(0.42, 0.2, k), lerp(1.6, 1.1, k)], [0, lerp(0.14, 0.07, k), 0]);
    return { bloom: 0.45, exposure: 1.1 };
  } };
}

// ============ 4: the oil is over 300 °C (gauge) ============
function s_hot({ makeStage }) {
  const L = xrayLab(makeStage);
  const drops = makeDrops(L.scene, 9, 2); drops.forEach(m => m.position.set(m.userData.x, L.bot, m.userData.z));
  const gg = gauge(); gg.position.set(0.0, 0.42, 0.3); gg.rotation.x = -0.1; L.scene.add(gg);
  const c = cam(32);
  const dur = B0(5) - B0(4);
  return { scene: L.scene, camera: c, update(t) {
    L.f.userData.update(t, c, 0.6, 0.35);
    const v = kf(t, [[0, 20], [0.25, 20], [1.3, 345], [1.45, 330], [1.6, 338]], easeOut) + (t > 1.3 ? Math.sin(t * 40) * 3 : 0);
    gg.userData.set(v);
    drops.forEach((m, i) => m.position.y = L.bot + Math.abs(Math.sin(t * 25 + i)) * 0.002 * range(t, 1, 1.6));
    const k = easeOut(t / dur);
    c.fov = 40; place(c, [lerp(0.12, 0.02, k), lerp(0.5, 0.42, k), lerp(1.75, 1.3, k)], [0, lerp(0.33, 0.4, k), 0.3]);
    if (t > 1.3) addShake(c, t, 1.5, 7);
    return { bloom: 0.5, flash: t > 1.25 ? [255, 40, 0, 0.12 + 0.06 * Math.sin(t * 18)] : null, dof: { focus: c.position.distanceTo(gg.position), aperture: 0.002, maxblur: 0.008 } };
  } };
}

// ============ 5: the water flash-boils into steam ============
function s_boil({ makeStage }) {
  const L = xrayLab(makeStage);
  const drops = makeDrops(L.scene, 9, 2);
  const steam = drops.map((m, i) => { const s = cloud(8, 'steam', 30 + i); L.scene.add(s); return s; });
  const c = cam(32);
  const pop = at(W('split', 6, 5, 0.3), 5) + 0.15;
  const dur = B0(6) - B0(5);
  return { scene: L.scene, camera: c, update(t) {
    L.f.userData.update(t, c, 0.7, 0.35);
    drops.forEach((m, i) => {
      const tt = pop + m.userData.d * 0.3, u = range(t, tt, tt + 0.12);
      m.position.set(m.userData.x, L.bot + 0.005, m.userData.z);
      m.scale.setScalar(1 + u * 1.5); m.visible = u < 1;
      const s = steam[i]; s.position.copy(m.position);
      s.userData.update(t, c, range(t, tt, tt + 1.2), 0.3, 0.12);
    });
    const k = easeOut(t / dur);
    c.fov = 40; place(c, [lerp(-0.12, 0.05, k), lerp(0.12, 0.18, k), lerp(0.8, 1.0, k)], [0, 0.07, 0]);
    if (t > pop) addShake(c, t, 3 * Math.exp(-(t - pop) * 2), 3);
    return { bloom: 0.55, flash: t > pop && t < pop + 0.08 ? [255, 255, 255, 0.45] : null };
  } };
}

// ============ 6: steam takes up 1,700x more space ============
function s_expand({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5, sunDir: [-2, 5, 3], sun: 1.4 });
  darkSky(scene, 0x06121e, 0x0d2a40, 0x1c4a66, 0x081420);
  const slab = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.06, 0.8), new THREE.MeshStandardMaterial({ color: 0x2a3440, roughness: 0.4 })); slab.position.set(0.25, TOP - 0.03, 0.05); slab.receiveShadow = true; scene.add(slab);
  const rimL = new THREE.PointLight(0x7fc8ff, 3, 4, 1.5); rimL.position.set(0.6, 1.4, -0.4); scene.add(rimL);
  const g = cup(); g.position.set(0.33, TOP + 0.005, 0.0); scene.add(g);
  const drop = new THREE.Mesh(new THREE.SphereGeometry(0.02, 24, 16), WATER()); scene.add(drop);
  const s = cloud(64, 'steam', 77); s.userData.keepTint = true; s.children.forEach(m => m.material.uniforms.uTint.value.setRGB(2.2, 2.3, 2.5)); scene.add(s);
  const c = cam(34);
  const boom = at(W('takes', 7, 6, 0.55), 6);
  const dur = B0(7) - B0(6);
  return { scene, camera: c, update(t) {
    const D = V(0.25, TOP + 0.08, 0.05);
    drop.position.copy(D).add(V(0, Math.sin(t * 3) * 0.006, 0)); drop.visible = t < boom + 0.05;
    drop.scale.setScalar(1 + range(t, boom - 0.15, boom) * 0.6);
    s.position.copy(D); s.userData.update(t, c, range(t, boom, boom + 2.0), 1.9, 1.5);
    // macro on the single drop -> pull way back as the steam fills the kitchen
    const k = easeInOut(range(t, boom - 0.1, dur));
    place(c, [D.x + lerp(0.02, 0.4, k), D.y + lerp(0.03, 0.55, k), D.z + lerp(0.32, 2.6, k)], [D.x + lerp(0.04, 0, k), D.y + lerp(-0.01, 0.5, k), D.z]);
    c.fov = lerp(30, 50, k);
    if (t > boom) addShake(c, t, 2 * Math.exp(-(t - boom) * 2.5), 9);
    return { bloom: 0.3, flash: t > boom && t < boom + 0.07 ? [255, 255, 255, 0.5] : null, dof: t < boom ? { focus: 0.22, aperture: 0.003, maxblur: 0.012 } : null };
  } };
}

// ============ 7: the steam throws burning oil up (x-ray -> fire) ============
function s_blast({ makeStage }) {
  const L = xrayLab(makeStage);
  const r = rng(4); const oilDrops = [];
  const om = new THREE.MeshStandardMaterial({ color: 0xffb020, emissive: 0xff7a00, emissiveIntensity: 1.2 });
  for (let i = 0; i < 60; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008 + r() * 0.01, 12, 8), om); m.userData = { v: V((r() - 0.5) * 0.9, 1.6 + r() * 1.6, (r() - 0.5) * 0.4), d: r() * 0.25 }; L.scene.add(m); oilDrops.push(m); }
  const steam = cloud(18, 'steam', 12); steam.position.y = L.bot; L.scene.add(steam);
  const fire = cloud(30, 'fire', 21); fire.position.y = L.top; L.scene.add(fire);
  const c = cam(36);
  const go = 0.15, ign = at(W('burning', 8, 7, 1.4), 7);
  const dur = B0(8) - B0(7);
  return { scene: L.scene, camera: c, update(t) {
    L.f.userData.update(t, c, 0.8, 0.35);
    steam.userData.update(t, c, range(t, go, go + 1.0), 0.9, 0.3);
    oilDrops.forEach(m => { const tt = Math.max(0, t - go - m.userData.d); m.visible = tt > 0;
      m.position.set(m.userData.v.x * tt * 0.5, L.top + m.userData.v.y * tt * 0.5 - 2.0 * tt * tt * 0.5, m.userData.v.z * tt * 0.5); });
    fire.userData.update(t, c, range(t, ign - 0.1, ign + 1.5), 1.6, 0.6);
    const k = easeInOut(t / dur);
    c.fov = 45; place(c, [lerp(0.1, 0.0, k), lerp(0.25, 0.6, k), lerp(1.3, 2.2, k)], [0, lerp(0.15, 0.7, k), 0]);
    addShake(c, t, 2.5 * range(t, go, go + 0.3), 2);
    return { bloom: 0.7, flash: t > ign ? fireFlash(t, 1.5) : null };
  } };
}

// ============ 8: the fireball hits the ceiling, dad recoils ============
function s_fireball({ makeStage }) {
  const { scene, k } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const d = dadAt(scene, V(-0.05, 0, 0.82));
  const fb = cloud(46, 'fire', 5); fb.position.copy(PAN); scene.add(fb);
  const roll = cloud(26, 'fire', 9); roll.position.set(PAN.x, 2.35, PAN.z + 0.1); roll.rotation.x = Math.PI / 2; scene.add(roll);
  const smoke = cloud(20, 'steam', 15); smoke.position.set(PAN.x, 2.2, 0.4); scene.add(smoke);
  const c = cam(44);
  const cut = at(W('hits', 9, 8, 1.6), 8);
  const dur = B0(9) - B0(8);
  return { scene, camera: c, update(t) {
    f.userData.update(t, c, 1.6, 0.6);
    const life = range(t, 0.0, 1.9);
    fb.userData.update(t, c, life, 1.7, 0.6);
    roll.userData.update(t, c, range(t, 0.45, 1.9), 0.9, 1.6);
    smoke.userData.keepTint = true; smoke.children.forEach(m => m.material && m.material.uniforms && m.material.uniforms.uTint.value.setRGB(0.6, 0.6, 0.62));
    smoke.userData.update(t, c, range(t, 0.9, 2.8), 0.6, 1.4);
    if (k.alarm) k.alarm.userData.led.material.color.set(Math.sin(t * 20) > 0 ? 0xff2020 : 0x330000);
    const jump = range(t, 0.1, 0.4);
    relax(d, t, { spine: [-0.25 * jump, 0, 0], chest: [-0.12 * jump, 0, 0], neck: [-0.25 * jump, 0, 0],
      lSh: [-1.2 * jump, 0, 0.9 * jump + 0.14], rSh: [-1.2 * jump, 0, -0.9 * jump - 0.14], lEl: [-1.2 * jump - 0.3, 0, 0], rEl: [-1.2 * jump - 0.3, 0, 0] });
    d.root.position.z = 0.82 + 0.2 * easeOut(jump);
    d.setHand('l', 'open'); d.setHand('r', 'open');
    d.setFace({ wide: 1, o: 0.9 * jump, brow: 1, worry: 0.6, look: [0, 0.5] });
    if (t < cut) {  // wide from the doorway: whole kitchen, fireball to the ceiling
      const u = easeOut(t / cut);
      place(c, [1.3 - u * 0.15, 1.15 + u * 0.1, 2.6 - u * 0.2], [PAN.x + 0.1, 1.45, PAN.z]); c.fov = 52;
      addShake(c, t, 4 * Math.exp(-t * 1.2), 1);
      return { bloom: 0.75, exposure: 0.9, flash: fireFlash(t, 2.2) };
    }
    // in-shot cut: dad's face lit by the fire, looking up
    const hp = d.headPos(); const u = easeOut(range(t, cut, dur));
    place(c, [hp.x + 0.35, hp.y - 0.15, hp.z - 0.75 + u * 0.08], [hp.x, hp.y + 0.0, hp.z]); c.fov = 32;
    addShake(c, t, 2, 3);
    return { bloom: 0.65, exposure: 0.9, flash: fireFlash(t, 1.8), dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 9: rewind back to the burning pan ============
function s_rewind({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const d = dadAt(scene, V(-0.05, 0, 0.82));
  const fb = cloud(46, 'fire', 5); fb.position.copy(PAN); scene.add(fb);
  const c = cam(44);
  const dur = B0(10) - B0(9);
  return { scene, camera: c, update(t) {
    const back = easeIn(range(t, 0, 0.8));
    fb.userData.update(t, c, lerp(0.8, 0.0, back), 1.7, 0.6);
    f.userData.update(t, c, 1.2, 0.5);
    relax(d, t, { neck: [0.25, 0, 0] });
    d.root.position.z = lerp(1.0, 0.74, back);
    d.setFace({ worry: 0.8, brow: 0.5, look: [0, -0.5] });
    const u = easeOut(range(t, 0, dur));
    place(c, [lerp(1.3, 0.75, u), lerp(1.35, 1.3, u), lerp(2.1, 0.95, u)], [PAN.x, lerp(1.4, TOP + 0.15, u), PAN.z]); c.fov = 44;
    const tint = t < 0.8 ? [80, 160, 255, 0.22 + 0.08 * Math.sin(t * 60)] : null;
    return { bloom: 0.5, flash: tint };
  } };
}

// ============ 10: turn off the heat (knob click) ============
function s_knob({ makeStage }) {
  const { scene, k } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const d = dadAt(scene, V(-0.62, 0, 0.6), Math.PI - 0.5);
  const c = cam(30);
  const turn = 0.35;
  return { scene, camera: c, update(t) {
    f.userData.update(t, c, lerp(1.2, 0.9, range(t, turn, turn + 0.6)), 0.5);
    const kn = k.knobs[0]; kn.rotation.z = -1.7 * easeInOut(range(t, turn, turn + 0.25));
    relax(d, t, { spine: [0.45, 0, 0], chest: [0.15, 0, 0], neck: [0.3, 0, 0] });
    d.root.updateMatrixWorld(true);
    const kp = kn.getWorldPosition(V(0, 0, 0));
    const hp = d.headPos();
    ikArm(d, 'l', kp.clone().add(V(0.0, 0.0, 0.05 + 0.08 * (1 - range(t, 0, turn)))), hp.clone().add(V(0.2, -0.7, 0.4)), V(-1, 0, 0));
    d.j.lWr.rotation.set(0, -1.4 * easeInOut(range(t, turn, turn + 0.25)), 0);
    d.setHand('l', 'hold');
    d.setFace({ brow: -0.4, look: [0, -0.6] });
    const u = easeOut(t / (B0(11) - B0(10)));
    c.fov = 40; place(c, [kp.x + 0.36 - u * 0.05, kp.y + 0.16, kp.z + 0.45 - u * 0.06], [kp.x - 0.02, kp.y + 0.06, kp.z]);
    return { flash: fireFlash(t, 0.5), dof: { focus: c.position.distanceTo(kp), aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 11: the girl slides a lid over the pan ============
function s_lid({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const { f } = panOnStove(scene);
  const gl = girlAt(scene, V(-0.62, 0, 0.52), Math.PI * 0.72);
  const L = lid(0.15); scene.add(L);
  const c = cam(32);
  const on = 0.75;
  return { scene, camera: c, update(t) {
    const u = easeInOut(range(t, 0.1, on));
    const lp = V(lerp(-0.55, PAN.x, u), PAN.y + 0.065 + (1 - u) * 0.05, lerp(0.3, PAN.z, u));
    L.position.copy(lp); L.rotation.z = (1 - u) * 0.3;
    f.userData.update(t, c, lerp(1.0, 0.35, range(t, on - 0.15, on + 0.3)), lerp(0.34, 0.07, range(t, on - 0.15, on + 0.2)));
    relax(gl, t, { spine: [0.15, 0, 0], neck: [0.2, 0, 0] });
    gl.root.updateMatrixWorld(true);
    const hp = gl.headPos();
    ikArm(gl, 'r', lp.clone().add(V(-0.12, 0.06, 0.05)), hp.clone().add(V(-0.5, -0.5, 0.2)), V(0, 1, 0), 0.216, 0.241);
    gl.setHand('r', 'hold');
    gl.setFace({ brow: -0.6, look: [0.3, -0.5], blink: blinkAt(t, [1.2]) });
    const k = easeOut(t / (B0(12) - B0(11)));
    place(c, [PAN.x + 0.6 - k * 0.1, PAN.y + 0.32, PAN.z + 0.7 - k * 0.1], [PAN.x - 0.05, PAN.y + 0.08, PAN.z]);
    if (t > on) addShake(c, t, 1.2 * Math.exp(-(t - on) * 4), 2);
    return { flash: fireFlash(t, 0.5 * (1 - u)), dof: { focus: c.position.distanceTo(PAN), aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 12: x-ray under the lid — no oxygen, the flames die ============
function s_noair({ makeStage }) {
  const L = xrayLab(makeStage);
  const ld = lid(0.15); ld.scale.setScalar(1.6); ld.position.y = L.top + 0.11; L.scene.add(ld);
  const ox = oxygen(30); L.scene.add(ox);
  const c = cam(34);
  const dur = B0(13) - B0(12);
  return { scene: L.scene, camera: c, update(t) {
    const die = range(t, 0.25, 1.3);
    L.f.userData.update(t, c, lerp(0.75, 0.0, die), lerp(0.25, 0.05, die));
    ox.userData.items.forEach(o => {   // molecules bounce off the lid dome
      const U = o.userData; const a = t * U.sp + U.ph;
      const x = U.x * 1.3 + Math.sin(a) * 0.05, y = 0.2 + U.y * 0.5 + Math.cos(a * 1.3) * 0.04;
      o.position.set(x, Math.max(y, 0.2 + 0.16 * (1 - Math.min(1, Math.abs(x) / 0.36))), U.z + 0.1);
      o.rotation.z = a;
    });
    const k = easeInOut(t / dur);
    c.fov = 40; place(c, [lerp(-0.2, 0.05, k), lerp(0.42, 0.35, k), lerp(1.6, 1.3, k)], [0, 0.2, 0]);
    return { bloom: 0.45 };
  } };
}

// ============ 13: leave it covered (timer spins, smoke wisps, both relax) ============
function s_wait({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const p = pan(); p.position.copy(PAN); scene.add(p);
  const L = lid(0.15); L.position.copy(PAN).add(V(0, 0.065, 0)); scene.add(L);
  const wisp = cloud(10, 'steam', 44); wisp.position.copy(PAN).add(V(0, 0.1, 0)); scene.add(wisp);
  wisp.userData.keepTint = true; wisp.children.forEach(m => m.material && m.material.uniforms && m.material.uniforms.uTint.value.setRGB(1.6, 1.6, 1.65));
  const tm = timer(); tm.position.set(0.16, TOP + 0.12, 0.17); tm.rotation.y = 0.25; scene.add(tm);
  const d = dadAt(scene, V(-0.6, 0, 0.72), Math.PI + 0.55); const gl = girlAt(scene, V(0.6, 0, 0.75), Math.PI - 0.6);
  const c = cam(34);
  const dur = B0(14) - B0(13);
  return { scene, camera: c, update(t) {
    wisp.userData.update(t, c, (t * 0.5) % 1, 0.5, 0.15);
    tm.userData.hand.rotation.z = -t * 6;
    relax(d, t, { neck: [0.25, 0, 0], chest: [-0.05, 0, 0] }); d.setFace({ smile: 0.25, brow: 0.2, look: [0, -0.4], blink: blinkAt(t, [0.9]) });
    relax(gl, t, { neck: [0.1, 0, 0] }); gl.setFace({ smile: 0.4, look: [-0.3, -0.2], blink: blinkAt(t, [1.5]) });
    const k = easeOut(t / dur);
    const T = tm.position;
    c.fov = 50; place(c, [0.25 - k * 0.1, 1.25 - k * 0.05, 1.45 - k * 0.25], [0.0, 1.05, 0.2]);
    return { dof: { focus: c.position.distanceTo(T), aperture: 0.0025, maxblur: 0.01 } };
  } };
}

// ============ 14: dad goes to carry the pan to the sink — the girl stops him ============
function s_never({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const p = pan(); p.position.copy(PAN); scene.add(p);
  const L = lid(0.15); scene.add(L);
  const d = dadAt(scene, V(-0.1, 0, 0.72)); const gl = girlAt(scene, V(0.32, 0, 0.88), Math.PI + 0.9);
  const c = cam(34);
  const grab = at(W('carry', 15, 14, 0.8), 14), stop = grab + 0.45;
  return { scene, camera: c, update(t) {
    // dad lifts the pan a little toward the sink, then freezes
    const lift = easeInOut(range(t, grab - 0.3, grab + 0.2)) * (1 - 0.3 * range(t, stop, stop + 0.3));
    p.position.copy(PAN).add(V(0.06 * lift, 0.06 * lift, 0.1 * lift)); L.position.copy(p.position).add(V(0, 0.065, 0));
    relax(d, t, { spine: [0.15, 0, 0], neck: [0.2 - 0.3 * range(t, stop, stop + 0.2), 0.5 * range(t, stop, stop + 0.3), 0] });
    d.root.updateMatrixWorld(true);
    const hp = d.headPos();
    const handle = p.position.clone().add(V(0.25, 0.05, 0));
    ikArm(d, 'l', handle, hp.clone().add(V(0.6, -0.6, 0.1)), V(0, 1, 0)); d.setHand('l', 'hold');
    d.setFace({ wide: range(t, stop, stop + 0.2) * 0.7, brow: 0.5 * range(t, stop, stop + 0.2), o: 0.3 * range(t, stop, stop + 0.2), look: [0.4, 0] });
    // girl: grabs his arm, finger up, shaking her head
    const shakeH = Math.sin(t * 12) * 0.28 * range(t, stop, stop + 0.15);
    relax(gl, t, { neck: [-0.15, shakeH, 0], head: [-0.1, shakeH * 0.6, 0] });
    gl.root.updateMatrixWorld(true);
    const gh = gl.headPos();
    const arm = d.j.lEl.getWorldPosition(V(0, 0, 0));
    ikArm(gl, 'l', t < stop ? gh.clone().add(V(-0.15, -0.35, 0.05)) : arm.clone().add(V(0.03, -0.02, 0.04)), gh.clone().add(V(0.4, -0.5, 0.2)), V(0, 1, 0), 0.216, 0.241);
    gl.setHand('l', t < stop ? 'open' : 'hold');
    ikArm(gl, 'r', gh.clone().add(V(-0.12, -0.04, -0.12)), gh.clone().add(V(0.3, -0.5, 0)), V(0, 1, 0), 0.216, 0.241); gl.setHand('r', 'point');
    gl.setFace({ brow: -1, smile: -0.4, look: [-0.5, 0.4], blink: blinkAt(t, [0.4]) });
    if (t < stop + 0.35) {  // two-shot over the stove
      const u = easeOut(t / (stop + 0.35));
      place(c, [lerp(1.55, 1.4, u), 1.3, lerp(0.25, 0.35, u)], [0.0, 1.05, 0.8]); c.fov = 50;
      return { dof: { focus: 0.9, aperture: 0.0015, maxblur: 0.008 } };
    }
    // cut: close on the girl's "no"
    const u = easeOut(range(t, stop + 0.35, 2.6));
    place(c, [gh.x + 0.12 - u * 0.03, gh.y - 0.02, gh.z - 0.75 + u * 0.1], [gh.x, gh.y + 0.06, gh.z]); c.fov = 34;
    return { dof: { focus: c.position.distanceTo(gh), aperture: 0.002, maxblur: 0.01 } };
  } };
}

const FN = [s_hook, s_water, s_throw, s_sink, s_hot, s_boil, s_expand, s_blast, s_fireball, s_rewind, s_knob, s_lid, s_noair, s_wait, s_never];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 0: [0.95], 1: [1.05], 8: [at(W('hits', 9, 8, 1.6), 8)], 14: [at(W('carry', 15, 14, 0.8), 14) + 0.8] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
