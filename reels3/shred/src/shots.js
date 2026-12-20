// "What Happens to Worn-Out Money?" — AH MARKETS Short, three.js (new cast: Fed tech, shopper, fake-money expert, gardener)
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { bill, billStack, glow, shadowAll, magnifier, grassStage } from './cashprops.js';
import { fire } from './burnprops.js';
import { shredder, sorter, shreds, shredPile, wornBill, wornMat, textPlate, lifeBar, gardenBed, plant, shovel, sunHat, furnace, bulb, wirePulse, mixerTruck, kiln, cementBag, BILL_W, BILL_H } from './shredprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;export const LABELS = [
  [Wd('thousand', 'l1', 1.0), B(1) - 0.05, '5,000 TONS A YEAR', 58],
  [Wd('old', 'l2', B(1) + 0.6), B(2) - 0.05, 'YOUR OLD $1', 70],
  [Wd('federal', 'l3', B(2) + 0.6), B(3) - 0.05, 'FEDERAL RESERVE', 60],
  [Wd('fake', 'l5', B(4) + 0.3), B(5) - 0.05, 'FAKE?!', 84],
  [Wd('shredded', 'l6', B(5) + 1.0), B(6) - 0.05, 'SHREDDED', 78],
  [Wd('orleans', 'l8', B(7) + 1.2), B(8) - 0.05, 'COMPOST', 76],
  [Wd('electricity', 'l9', B(8) + 1.2), B(9) - 0.05, 'ELECTRICITY', 70],
  [Wd('cement', 'l10', B(9) + 1.4), B(10) - 0.05, 'CEMENT', 80],
  [Wd('dies', 'l11', B(10) + 1.0), B(10) + D(10) * 0.62, 'NEVER REALLY DIES', 56],
];

const TECH = { kind: 'woman', skin: SKIN.brown, hair: 0x1a0e08, hairStyle: 'bob', shirt: 0xf4f6f8, trim: 0x1d6fe0, pants: 0x2a3a5a, shoes: 0x222222, sleeves: 'long', eyes: 0x2a1a10 };
const SHOPPER = { kind: 'man', skin: SKIN.light, hair: 0xa0522d, hairStyle: 'tousled', shirt: 0x2f8a4a, trim: 0xffffff, pants: 0x3a3a44, shoes: 0x6a3a1a, eyes: 0x3a6a3a };
const EXPERT = { kind: 'man', skin: SKIN.tan, hair: 0xb8b8b8, hairStyle: 'short', shirt: 0x6a4ab0, trim: 0xffffff, pants: 0x2a2c30, shoes: 0x111111, sleeves: 'long', eyes: 0x3a2a1a };
const GARDENER = { kind: 'woman', skin: SKIN.tan, hair: 0x7a3a1a, hairStyle: 'bob', shirt: 0xf27a2a, trim: 0xffffff, pants: 0x3a6aa0, shoes: 0x3a6a3a, eyes: 0x3a6a3a };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function reach(p, side, tgt, out = 0.4) {
  p.root.updateMatrixWorld(true);
  const s = side === 'r' ? -1 : 1;
  const pole = p.root.localToWorld(V(s * out, 0.7, -0.35));
  const hint = p.root.localToWorld(V(0, 1, 0)).sub(p.root.getWorldPosition(V()));
  ikArm(p, side, tgt, pole, hint, 0.3, 0.335);
}
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };
const look = (c, p, t) => place(c, p, t);
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
function warmRoom(scene) { skyTo(scene, 0x0a0604, 0x140a06, 0x1e1008, 0x0a0604); scene.children.filter(o => o.isDirectionalLight || o.isHemisphereLight).forEach(o => { o.intensity *= 0.3; }); }
// falling bill stream helper: n bills raining into a point
function billRain(scene, n, d = 1, worn = true) {
  const a = []; for (let i = 0; i < n; i++) { const b = worn ? wornBill(d, i + 1) : bill(d); scene.add(b); a.push(b); }
  return (t, to, h = 1.4, rate = 1.3, spread = 0.25) => a.forEach((b, i) => {
    const u = (t * rate + i / n) % 1; const x = Math.sin(i * 2.3) * spread * (1 - u), z = Math.cos(i * 1.7) * spread * 0.5 * (1 - u);
    b.position.set(to.x + x, to.y + h * (1 - u), to.z + z); b.rotation.set(Math.PI / 2 - 0.3 + Math.sin(t * 3 + i) * 0.4, i, Math.sin(t * 4 + i) * 0.6);
    const sq = u > 0.85 ? 1 - (u - 0.85) / 0.15 : 1; b.scale.set(1, Math.max(0.01, sq), 1); b.visible = sq > 0.02;
  });
}
// spray of shreds from a point (forward + gravity), each loops
function shredSpray(s, from, dir, t, rate = 1, life = 0.9, g = 2.5) {
  s.userData.r.forEach((q, i) => {
    const u = ((t * rate + q[0]) % 1) * life; const v = 0.5 + q[1] * 0.8;
    const x = from.x + (dir.x + (q[2] - 0.5) * 0.6) * u * v, z = from.z + (dir.z + (q[3] - 0.5) * 0.3) * u * v, y = from.y + dir.y * u * v - g * u * u * 0.5;
    s.setAt(i, x, Math.max(0.01, y), z, q[3] * 6 + t * 7 * q[4], q[4] * 6 + t * 5, q[5] * 6, 1.2);
  }); s.done();
}
function factory(scene) {
  skyTo(scene, 0x1a3e7a, 0x3a6ab0, 0xb8d4f0, 0x6a7f99);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x8a96a6, roughness: 0.7 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const lineM = new THREE.MeshBasicMaterial({ color: 0xf2c230 }); for (const x of [-1.6, 1.6]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 20), lineM); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.002, 0); scene.add(l); }
  return floor;
}

// ============ 0: hook — a giant shredder eating money ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); factory(scene);
  const S = shredder(1.3); scene.add(S);
  const pile = shredPile(0.7, 0.45, 1800, 3); pile.position.set(0, 0, 1.25); scene.add(pile);
  const rain = billRain(scene, 14, 100, false);
  const spray = shreds(500, 5); scene.add(spray);
  const w = makePerson(TECH); w.root.position.set(0.95, 0, 1.6); w.root.rotation.y = -0.35; scene.add(w.root);
  const c = cam(34); const T = D(0), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    S.update(t); rain(t, S.mouth, 1.5, 1.6, 0.3);
    shredSpray(spray, S.out, V(0, 0.4, 1.6), t, 1.4, 0.8, 3.0);
    pile.scale.setScalar(1 + t * 0.05);
    relax(w, t, { neck: [-0.1, -0.3, 0] }); reach(w, 'l', w.j.head.localToWorld(V(0.13, 0.0, 0.0)), 0.5); reach(w, 'r', w.j.head.localToWorld(V(-0.13, 0.0, 0.0)), 0.5);
    w.setHand('l', 'open'); w.setHand('r', 'open');
    w.setFace({ wide: 0.5 + 0.4 * range(t, 0.1, 0.5), o: kf(t, [[0, 0.1], [0.4, 0.8], [1.4, 0.5], [2.4, 0.9]]), brow: 0.5 + 0.4 * Math.sin(t * 3), worry: 0.6, look: [-0.5 + 0.3 * Math.sin(t * 2), 0.2], blink: blinkAt(t, [1.8]) });
    if (t < cut) { const k = easeOut(t / cut); place(c, [1.5 - k * 0.2, 0.9, 4.9 - k * 0.4], [0.45, 1.05, 0.6]); addShake(c, t, 1.2, 1); return { bloom: 0.4 }; }
    const k = easeOut(range(t, cut, T)); place(c, [0.05, 2.75 - k * 0.1, 0.75], [0, 1.45, 0]); c.fov = 40; addShake(c, t, 1.5, 2);
    return { bloom: 0.4 };
  } };
}

// ============ 1: here's where your old dollar goes ============
function s_dollar({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x2a5a3a, 0x4a8a5a, 0xcfe8c0, 0x3a5a3a);
  const m = makePerson(SHOPPER); scene.add(m.root);
  const b = wornBill(1, 3); scene.add(b);
  const c = cam(32); const T = D(1);
  return { scene, camera: c, update(t) {
    const pull = easeOut(range(t, 0, 0.6));
    relax(m, t, { neck: [0.12, 0, 0], head: [0, -0.15 + 0.05 * Math.sin(t * 2), 0.05] });
    const hp = local(m, 0.05, lerp(1.0, 1.42, pull), lerp(0.2, 0.36, pull));
    reach(m, 'r', hp, 0.5); m.setHand('r', 'pinch');
    b.position.copy(hp).add(V(0.0, 0.06, 0.0)); b.rotation.set(0, 0, Math.PI / 2 + 0.2 + Math.sin(t * 5) * 0.06);
    m.setFace({ brow: kf(t, [[0, 0.3], [0.5, -0.7]]), worry: 0.7, puff: kf(t, [[0, 0], [0.6, 0.4], [1.2, 0.1]]), smile: 0, look: [0.3 * Math.sin(t * 2), -0.2], jaw: 0.1, blink: blinkAt(t, [1.4]) });
    const hd = m.headPos(), k = easeOut(t / T);
    place(c, [hd.x + 0.15, hd.y - 0.12, hd.z + lerp(1.15, 0.98, k)], [hd.x + 0.02, hd.y - 0.15, hd.z]);
    return { dof: { focus: 1.0, aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 2: the Fed's sorting machine ============
function s_fed({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); factory(scene);
  const M = sorter(); scene.add(M);
  const w = makePerson(TECH); w.root.position.set(-1.05, 0, -0.62); w.root.rotation.y = 0.15; scene.add(w.root);
  const stack = billStack(30, 1); stack.position.set(-1.05, 0.805, 0.05); stack.rotation.y = Math.PI / 2; scene.add(stack);
  const run = []; for (let i = 0; i < 12; i++) { const b = i % 3 ? bill(1) : wornBill(1, i); b.rotation.set(-Math.PI / 2, 0, 0); scene.add(b); run.push(b); }
  const c = cam(34); const T = D(2), cut = T * 0.55;
  return { scene, camera: c, update(t) {
    M.update(t);
    run.forEach((b, i) => { const u = (t * 0.9 + i / run.length) % 1; b.position.set(-1.0 + u * 2.0, M.beltY + 0.004, 0.05); b.visible = u < 0.98; });
    relax(w, t, { spine: [0.2, 0, 0], neck: [0.25, 0, 0] });
    reach(w, 'r', V(-1.12, 0.88, -0.05 + 0.03 * Math.sin(t * 6)), 0.4); reach(w, 'l', V(-0.9, 0.88, -0.1), 0.4); w.setHand('r', 'open'); w.setHand('l', 'open');
    w.setFace({ smile: 0.5, look: [0.1, -0.5], blink: blinkAt(t, [1.1]) });
    if (t < cut) { const k = easeOut(t / cut); place(c, [-1.55 + k * 0.1, 1.5, 2.2 - k * 0.2], [-0.85, 1.05, -0.3]); c.fov = 34; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [-0.62, 1.38 - k * 0.05, 0.42], [-0.62, 0.82, 0.05]); c.fov = 36;
    return { dof: { focus: 0.9, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 3: sensors check for tears, holes, dirt, writing ============
function s_scan({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  skyTo(scene, 0x050a14, 0x0a1628, 0x14284a, 0x050a14); hideShadowFloor(scene);
  const bed = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.6), new THREE.MeshStandardMaterial({ color: 0x1a1d22, roughness: 0.6 })); bed.rotation.x = -Math.PI / 2; bed.position.y = 0.799; scene.add(bed);
  const b = wornBill(1, 5); b.rotation.set(-Math.PI / 2, 0, Math.PI / 2); b.scale.setScalar(1.9); b.position.set(0, 0.812, 0); scene.add(b);
  const beam = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.012), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false, transparent: true })); beam.rotation.x = -Math.PI / 2; scene.add(beam);
  const bg = glow(0xff3a3a, 0.5); scene.add(bg);
  // 4 problem spots with ring + tag (bill is vertical in frame: long axis along z)
  const marks = [['TEAR', 0.08, -0.12, 'tears'], ['HOLE', -0.05, -0.03, 'holes'], ['DIRT', 0.06, 0.06, 'dirt'], ['INK', -0.06, 0.14, 'writing']].map(([txt, x, z, word], i) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.03, 0.038, 32), new THREE.MeshBasicMaterial({ color: 0xf2c230, toneMapped: false, transparent: true }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(x, 0.822, z); scene.add(ring);
    const tag = textPlate(txt, 0.12, 0.04, '#111', '#f2c230'); tag.rotation.x = -Math.PI / 2; tag.position.set(x + (x > 0 ? 0.06 : -0.06), 0.824, z); scene.add(tag);
    return { ring, tag, at: Wd(word, 'l4', B(3) + 0.4 + i * 0.4) - B(3) };
  });
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.012, 20), new THREE.MeshBasicMaterial({ color: 0x1a1d22 })); hole.rotation.x = -Math.PI / 2; hole.position.set(-0.05, 0.818, -0.03); scene.add(hole);
  const ink = textPlate('Bob ♥', 0.09, 0.03, '#1a3aa0', null, 700); ink.rotation.set(-Math.PI / 2, 0, 0.3); ink.position.set(-0.06, 0.818, 0.14); scene.add(ink);
  const c = cam(36); const T = D(3);
  return { scene, camera: c, update(t) {
    const z = -0.25 + ((t * 0.55) % 1) * 0.5; beam.position.set(0, 0.826, z); bg.position.set(0, 0.84, z); beam.material.opacity = 0.7 + 0.3 * Math.sin(t * 30);
    marks.forEach(m => { const p = easeOut(range(t, m.at, m.at + 0.2)); const s = Math.max(0.001, p * (1 + 0.15 * Math.sin(t * 10))); m.ring.scale.setScalar(s); m.tag.scale.setScalar(Math.max(0.001, p)); m.ring.visible = m.tag.visible = p > 0; });
    const k = easeOut(t / T); place(c, [0.02, 0.8 + lerp(0.92, 0.8, k), 0.12], [0, 0.8, 0.0]);
    return { bloom: 0.9 };
  } };
}

// ============ 4: fake bills pulled out and handed to experts ============
function s_fake({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); factory(scene);
  const M = sorter(); scene.add(M);
  const fake = bill(100); fake.rotation.set(-Math.PI / 2, 0, 0); scene.add(fake);
  const redG = glow(0xff2a2a, 0.5); scene.add(redG);
  const e = makePerson(EXPERT); e.root.position.set(0.75, 0, 0.75); e.root.rotation.y = -0.4; scene.add(e.root);
  const mag = magnifier(); scene.add(mag);
  const c = cam(34); const T = D(4), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    M.update(t);
    if (t < cut) {
      const u = range(t, 0, cut * 0.6), kick = easeOut(range(t, cut * 0.6, cut * 0.95));
      fake.position.set(lerp(0.12, 0.55, u), M.beltY + 0.004 + Math.sin(kick * Math.PI) * 0.3, 0.05 + kick * 0.1); fake.rotation.set(-Math.PI / 2 + kick * 0.5, 0, kick * 0.6);
      redG.position.copy(fake.position).add(V(0, 0.03, 0)); redG.visible = u > 0.45; redG.material.opacity = Math.sin(t * 25) > 0 ? 0.9 : 0.3;
      e.root.visible = false; mag.visible = false;
      const k = easeOut(t / cut); place(c, [0.6, 1.4, 1.15 - k * 0.15], [0.38, 0.86, 0.05]); c.fov = 34; return { bloom: 0.8 };
    }
    e.root.visible = true; mag.visible = true; redG.visible = false;
    relax(e, t, { spine: [0.1, 0, 0], neck: [0.15, 0, 0] });
    const hp = local(e, 0.08, 1.33, 0.36), mp = local(e, 0.06, 1.4, 0.5);
    reach(e, 'l', hp, 0.45); e.setHand('l', 'pinch'); reach(e, 'r', mp.clone().add(V(-0.02, -0.17, 0)), 0.5); e.setHand('r', 'fist');
    fake.position.copy(hp).add(V(0, 0.06, 0.02)); fake.rotation.set(0, e.root.rotation.y, Math.PI / 2);
    mag.position.copy(mp); mag.rotation.set(0, e.root.rotation.y, 0.2);
    e.setFace({ brow: kf(t - cut, [[0, 0], [0.4, 1]]), wide: 0.5, o: 0.3, look: [0.1, -0.1], blink: blinkAt(t, [cut + 1.0]) });
    const hd = e.headPos(), k = easeOut(range(t, cut, T));
    place(c, [hd.x - 0.25, hd.y - 0.12, hd.z + lerp(1.15, 1.0, k)], [hd.x - 0.05, hd.y - 0.12, hd.z]); c.fov = 34;
    return { dof: { focus: 1.05, aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 5: too worn out? shredded on the spot ============
function s_shred({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); factory(scene);
  const S = shredder(1); scene.add(S);
  const b = wornBill(1, 8); scene.add(b);
  const strips = []; for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.0087, BILL_H, 1, 4), wornMat(1, 8)); m.material = m.material.clone(); const tx = m.material.map.clone(); tx.needsUpdate = true; tx.repeat.set(1 / 18, 1); tx.offset.set(i / 18, 0); m.material.map = tx; scene.add(m); strips.push(m); }
  const spray = shreds(300, 6); scene.add(spray);
  const pile = shredPile(0.35, 0.18, 700, 8); pile.position.copy(S.out).add(V(0, -0.25, 0.25)); scene.add(pile);
  const c = cam(34); const T = D(5), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    S.update(t);
    const u = easeIn(range(t, 0.15, cut));
    b.position.copy(S.mouth).add(V(0, 0.45 - u * 0.45, 0)); b.rotation.set(0, 0, Math.PI / 2); b.scale.set(1, 1, 1);
    const eaten = range(t, cut - 0.2, cut); b.scale.x = Math.max(0.01, 1 - eaten); b.position.y -= eaten * BILL_W * 0.5; b.visible = t < cut;
    strips.forEach((m, i) => { const v = Math.max(0, t - cut) ; m.visible = t > cut - 0.05; m.position.set(S.out.x + (i - 9) * 0.011, S.out.y + 0.05 - v * 0.3 - v * v * (0.8 + (i % 4) * 0.2), S.out.z + v * 0.25); m.rotation.set(0.3 + v * (i % 3), 0, Math.sin(i + v * 6) * 0.2 * v); });
    shredSpray(spray, S.out, V(0, 0.2, 0.7), t, 1.1, 0.7, 2.6); spray.visible = t > cut;
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.06, 1.8 - k * 0.05, 0.52 - k * 0.06], [0, 1.3, 0]); c.fov = 38; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [0.55, 0.55, 1.25 - k * 0.15], [0, 0.2, 0.55]); c.fov = 38; addShake(c, t, 0.8, 3);
    return {};
  } };
}

// ============ 6: lifespan — $1 ~6 years, $100 ~15 years ============
function s_life({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x0b1a3a, 0x1d3a70, 0x4a78c0, 0x0b1a3a); hideShadowFloor(scene);
  const one = bill(1), hun = bill(100); [one, hun].forEach(b => { b.scale.setScalar(2.2); scene.add(b); });
  one.position.set(-0.16, 1.47, 0); hun.position.set(0.16, 1.47, 0); one.rotation.z = hun.rotation.z = Math.PI / 2;
  const oneW = wornMat(1, 11);
  const bar1 = lifeBar(0.45, 0x29e07a), bar2 = lifeBar(0.45, 0x29e07a);
  [bar1, bar2].forEach(b => { b.rotation.z = Math.PI / 2; scene.add(b); });
  bar1.position.set(-0.16, 0.76, 0.05); bar2.position.set(0.16, 0.76, 0.05);
  const t1 = textPlate('6 YEARS', 0.22, 0.07, '#fff', '#d8262a'), t2 = textPlate('15 YEARS', 0.22, 0.07, '#111', '#29e07a');
  t1.position.set(-0.16, 0.66, 0.08); t2.position.set(0.16, 0.66, 0.08); scene.add(t1, t2);
  const c = cam(34); const T = D(6);
  const a1 = Wd('six', 'l7', B(6) + 1.0) - B(6), a2 = Wd('fifteen', 'l7', B(6) + 2.6) - B(6);
  return { scene, camera: c, update(t) {
    const g1 = easeOut(range(t, 0.2, a1 + 0.2)) * 0.4, g2 = easeOut(range(t, 0.2, a2 + 0.2));
    bar1.set(g1); bar2.set(g2);
    t1.visible = t > a1; t1.scale.setScalar(Math.max(0.001, easeOut(range(t, a1, a1 + 0.2))));
    t2.visible = t > a2; t2.scale.setScalar(Math.max(0.001, easeOut(range(t, a2, a2 + 0.2))));
    if (t > a1 && one.material !== oneW) one.material = oneW;
    one.bend(t > a1 ? 0.12 : 0, 0.2, t); hun.bend(0, 0.15, t);
    one.rotation.y = Math.sin(t * 1.3) * 0.15; hun.rotation.y = Math.sin(t * 1.3 + 1) * 0.15;
    const k = easeOut(t / T); place(c, [0.02, 1.15, lerp(2.15, 1.95, k)], [0, 1.13, 0]);
    return { bloom: 0.7 };
  } };
}

// ============ 7: New Orleans — compost for gardens ============
function sunny(scene) { skyTo(scene, 0x2a7ad8, 0x6ab0f0, 0xdff0ff, 0x5a8a3a); grassStage(scene); }
function s_garden({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); sunny(scene);
  const bed = gardenBed(1.6, 0.9); bed.position.set(0, 0, -0.2); scene.add(bed);
  const plants = []; for (let i = 0; i < 5; i++) { const p = plant(i + 1, 2); p.position.set(-0.6 + i * 0.3, bed.top, -0.2 + (i % 2) * 0.15); p.userData.s = 1.8; scene.add(p); plants.push(p); }
  const pile = shredPile(0.35, 0.3, 900, 12); pile.position.set(0.95, 0, 0.55); scene.add(pile);
  const g = makePerson(GARDENER); g.root.position.set(0.5, 0, 0.6); g.root.rotation.y = -0.5; scene.add(g.root);
  const hat = sunHat(); g.j.head.add(hat); hat.position.set(0, 0.16, 0);
  const sh = shovel(); scene.add(sh);
  const fly = shreds(110, 13); scene.add(fly);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    const cyc = (t * 0.9) % 1, lift = Math.sin(cyc * Math.PI);
    plants.forEach((p, i) => { p.grow(1.8 * (0.4 + easeOut(range(t, 0.2 + i * 0.15, T)) * 0.6)); p.ripe(range(t, 0.5, T)); p.rotation.y = Math.sin(t + i) * 0.1; });
    relax(g, t, { spine: [0.25 - lift * 0.15, 0.2, 0], neck: [0.1, 0, 0] });
    const hp = local(g, -0.12, 0.95 + lift * 0.2, 0.4);
    reach(g, 'r', hp, 0.5); reach(g, 'l', hp.clone().add(V(0.1, 0.25, -0.05)), 0.5); g.setHand('r', 'fist'); g.setHand('l', 'fist');
    sh.position.copy(hp).add(V(0.0, -0.45, 0.05)); sh.rotation.set(0.5 - lift * 0.6, g.root.rotation.y, -0.3);
    g.setFace({ smile: 0.8, look: [-0.3, -0.3], blink: blinkAt(t, [1.5]) });
    shredSpray(fly, V(0.2, 0.7, 0.3), V(-0.9, 0.7, -0.4), t, 0.9, 0.6, 2.0); fly.visible = lift > 0.3;
    const k = easeOut(t / T); place(c, [-0.3 + k * 0.1, 1.65, 3.7 - k * 0.3], [0.25, 0.72, 0.1]);
    return {};
  } };
}

// ============ 8: Boston — burned to make electricity ============
function s_power({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); factory(scene);
  const F = furnace(); F.position.set(-0.4, 0, 0); scene.add(F);
  const fl = fire(0.5, 7); fl.position.copy(F.mouthPos).add(V(-0.4, -0.18, 0)); scene.add(fl);
  const b = bulb(); b.position.set(0.95, 1.3, 0.3); b.scale.setScalar(1.6); scene.add(b);
  const wire = wirePulse([V(0.45, 0.9, 0), V(0.75, 0.6, 0.2), V(0.95, 1.0, 0.3), V(0.95, 1.28, 0.3)]); scene.add(wire);
  const fall = shreds(250, 14); scene.add(fall);
  const c = cam(34); const T = D(8), on = T * 0.45;
  return { scene, camera: c, update(t) {
    fl.update(t);
    fall.userData.r.forEach((q, i) => { const u = (t * 0.8 + q[0]) % 1; fall.setAt(i, -0.4 + (q[1] - 0.5) * 0.4, 1.4 - u * 1.0, 0.8 - u * 0.45 + (q[2] - 0.5) * 0.2, q[3] * 6 + t * 4, q[4] * 6, q[5] * 6, 1.2); }); fall.done();
    const v = easeOut(range(t, on, on + 0.4)); b.set(v * (0.9 + 0.1 * Math.sin(t * 20))); wire.update(t, v);
    if (t < on) { const k = easeOut(t / on); place(c, [0.1, 1.0, 2.9 - k * 0.2], [-0.3, 0.75, 0.3]); c.fov = 36; return { bloom: 1.0 }; }
    const k = easeOut(range(t, on, T)); place(c, [0.75, 1.4, 2.1 - k * 0.15], [0.85, 1.25, 0.3]); c.fov = 36;
    return { bloom: 1.2 };
  } };
}

// ============ 9: Salt Lake City — helped make cement ============
function s_cement({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 });
  skyTo(scene, 0x3a7ad0, 0x8ab8e8, 0xf0dcc0, 0xa08a6a);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0xb8a68a, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(2.5 + i, 1.5 + i * 0.4, 5), new THREE.MeshStandardMaterial({ color: 0x9a8aa0, roughness: 1 })); m.position.set(-6 + i * 4, 0.6, -12); scene.add(m); }
  const K = kiln(); K.position.set(0.3, 0, -0.6); scene.add(K);
  const truck = mixerTruck(); truck.position.set(0, 0, 0.8); truck.rotation.y = 0.2; scene.add(truck);
  for (let i = 0; i < 5; i++) { const bg = cementBag(i); bg.position.set(-1.3 + (i % 3) * 0.42, 0.06 + Math.floor(i / 3) * 0.12, 1.6); bg.rotation.y = 0.1 * i; scene.add(bg); }
  const into = shreds(220, 15); scene.add(into);
  const c = cam(34); const T = D(9), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    K.update(t); truck.update(t);
    into.userData.r.forEach((q, i) => { const u = (t * 0.7 + q[0]) % 1; into.setAt(i, -0.8 - u * 0.1, 1.6 - u * 0.9 + (q[1] - 0.5) * 0.2, -0.6 + (q[2] - 0.5) * 0.3, q[3] * 6 + t * 4, q[4] * 6, q[5] * 6, 1.4); }); into.done();
    if (t < cut) { const k = easeOut(t / cut); place(c, [-2.0 + k * 0.3, 1.2, 1.4], [-0.7, 0.8, -0.6]); c.fov = 36; return { bloom: 0.8 }; }
    const k = easeOut(range(t, cut, T)); place(c, [3.4, 1.8, 4.2 - k * 0.3], [0.1, 0.7, 0.5]); c.fov = 34;
    return {};
  } };
}

// ============ 10: your dollar never dies — it grows tomatoes ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); sunny(scene);
  const bed = gardenBed(1.4, 0.8); bed.position.set(0, 0, -0.55); scene.add(bed);
  const p = plant(21, 4); p.position.set(-0.25, bed.top, -0.45); p.scale.setScalar(1.6); scene.add(p); p.ripe(1);
  const g = makePerson(GARDENER); g.root.position.set(0.1, 0, 0.1); scene.add(g.root);
  const hat = sunHat(); g.j.head.add(hat); hat.position.set(0, 0.16, 0);
  const tom = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xe8301a, roughness: 0.25, clearcoat: 1 })); tom.scale.y = 0.85; scene.add(tom);
  const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.02, 5), new THREE.MeshStandardMaterial({ color: 0x2f8a3a })); tom.add(leaf); leaf.position.y = 0.05;
  const c = cam(32); const T = D(10), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    p.rotation.y = Math.sin(t) * 0.1;
    relax(g, t, { neck: [0.05, 0, 0] });
    const up = easeOut(range(t, 0.2, 0.8)), up2 = easeOut(range(t, cut, cut + 0.5)); const hp = local(g, 0.02, lerp(1.1, 1.3, up) + up2 * 0.04, 0.3);
    reach(g, 'r', hp, 0.5); g.setHand('r', 'hold');
    tom.position.copy(hp).add(V(0, 0.07, 0.02));
    g.setFace({ smile: 0.6 + 0.4 * up, wide: t > cut ? 0.25 + 0.15 * Math.sin(t * 5) : 0, brow: 0.3 + 0.3 * Math.sin(t * 3), look: [0, t > cut ? 0 : -0.3], blink: blinkAt(t, [cut + 0.7]) });
    g.j.head.rotation.z += 0.12 * Math.sin(t * 4) * up;
    const hd = g.headPos(), k = easeOut(t / T);
    if (t < cut) { place(c, [hd.x + 0.6, hd.y - 0.3, hd.z + 1.95 - k * 0.1], [hd.x - 0.05, hd.y - 0.42, hd.z - 0.2]); c.fov = 34; return {}; }
    place(c, [hd.x + 0.08, hd.y - 0.12, hd.z + lerp(1.15, 1.0, k)], [hd.x, hd.y - 0.17, hd.z]); c.fov = 32;
    return { dof: { focus: 0.95, aperture: 0.001, maxblur: 0.006 } };
  } };
}

const BUILD = [s_hook, s_dollar, s_fed, s_scan, s_fake, s_shred, s_life, s_garden, s_power, s_cement, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
const CUTS = { 0: [D(0) * 0.45], 2: [D(2) * 0.55], 4: [D(4) * 0.45], 5: [D(5) * 0.45], 6: [D(6) * 0.5], 7: [D(7) * 0.5], 8: [D(8) * 0.45], 9: [D(9) * 0.5], 10: [D(10) * 0.45] };
for (const k in CUTS) SHOTS[k].cuts = CUTS[k];
