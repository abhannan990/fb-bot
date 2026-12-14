// "How Do They Get a Toy Inside a Chocolate Egg?" — three.js reel (cast + factory + x-ray), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { conveyor } from './cherryprops.js';
import { chocMat, egg, eggHalf, capsule, mouldTray, stream, hotPlate, robotArm, foil, frost } from './eggprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('seam@l2', 1, 0.55), BEATS[2][0] - 0.05, 'NO SEAM?!', 76],
  [A('hollow@l5', 4, 0.75), BEATS[5][0] - 0.05, 'HOLLOW', 80],
  [A('hot@l8', 7, 0.7), BEATS[8][0] - 0.05, 'HOT PLATE', 72],
  [A('melts@l9', 8, 0.3), BEATS[9][0] - 0.05, 'MELTED EDGES', 60],
  [A('glues@l11', 10, 0.5), BEATS[11][0] - 0.05, 'SEALED', 84],
  [A('banned@l13', 12, 0.3), DURATION, 'BANNED IN THE USA', 52],
];
export const BOY = { kind: 'boy', skin: SKIN.light, hair: 0xd9a441, hairStyle: 'tousled', shirt: 0x19b46a, trim: 0xffffff, pants: 0x2a3f8f, shoes: 0xffffff, eyes: 0x3d7db5 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
const SUNNY = s => skyCols(s, 0xff8a1e, 0xffb54a, 0xffe2a8, 0xfff0d0);    // warm candy studio
const FACT = s => skyCols(s, 0x2a6fd0, 0x5aa6ee, 0xcfe8ff, 0xe8eef4);
const DEEP = s => skyCols(s, 0x05060f, 0x0a1430, 0x123a5a, 0x061020);
const ICE = s => skyCols(s, 0x0b3a6a, 0x1f78c0, 0x9fe0ff, 0xd8f4ff);
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.35 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }
function pedestal(scene, r = 0.22, h = 0.4) { const p = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.05, h, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 0.5 })); p.position.y = h / 2; p.castShadow = p.receiveShadow = true; scene.add(p); return p; }
function magnifier() {
  const lens = new THREE.Group(); lens.scale.setScalar(0.55);
  lens.add(new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.012, 16, 48), new THREE.MeshPhysicalMaterial({ color: 0x222831, metalness: 0.6, roughness: 0.3 })));
  lens.add(new THREE.Mesh(new THREE.CircleGeometry(0.09, 48), new THREE.MeshPhysicalMaterial({ color: 0xdff6ff, roughness: 0, transparent: true, opacity: 0.18 })));
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.16, 16), new THREE.MeshStandardMaterial({ color: 0x2b2b2b })); h.position.set(0.1, -0.1, 0); h.rotation.z = Math.PI / 4; lens.add(h);
  return lens;
}
function factory(scene) {
  FACT(scene); floor(scene, 0xe3e9f0);
  const b = conveyor(8, 0.5, '#16a37f'); b.position.set(0, 0.92, 0); scene.add(b);
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
  void steel;
  return b;
}

// ============ 0: boy cracks the egg -> toy capsule pops out ============
function s_crack({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene);
  const b = makePerson(BOY); scene.add(b.root);
  const top = eggHalf(0.045, 'top'), bot = eggHalf(0.045, 'bot'); scene.add(top, bot);
  const cap = capsule(0.022); scene.add(cap);
  const crumbs = sparks(26, { speed: 0.5, spread: 1, gravity: -2.5, life: 0.5, color: [0.45, 0.22, 0.1], size: 0.02, seed: 3, dir: V(0, 1, 0.3) }); scene.add(crumbs);
  const crack = W('open@l1', 0, 0.35), toy = W('toy@l1', 0, 0.8);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const sp = easeOut(range(t, crack, crack + 0.3));
    const happy = range(t, toy - 0.2, toy + 0.1);
    relax(b, t, { neck: [0.25 - happy * 0.2, 0, 0], head: [0.1, 0, 0] });
    b.setHand('l', 'hold'); b.setHand('r', 'hold');
    b.root.updateMatrixWorld(true);
    const hp = b.headPos();
    const E = hp.clone().add(V(0, -0.24, 0.2));
    ikArm(b, 'l', E.clone().add(V(0.04 + sp * 0.05, -0.02, 0)), hp.clone().add(V(0.5, -0.6, 0)), V(0, 1, 0), 0.3 * 0.72, 0.335 * 0.72);
    ikArm(b, 'r', E.clone().add(V(-0.04 - sp * 0.05, -0.02, 0)), hp.clone().add(V(-0.5, -0.6, 0)), V(0, 1, 0), 0.3 * 0.72, 0.335 * 0.72);
    top.position.copy(E).add(V(sp * 0.06, 0.005 + sp * 0.01, 0)); top.rotation.set(0, 0, -sp * 0.9);
    bot.position.copy(E).add(V(-sp * 0.05, 0, 0)); bot.rotation.set(0, 0, sp * 0.5);
    const pop = easeOut(range(t, crack + 0.1, crack + 0.5));
    cap.position.copy(E).add(V(0, pop * 0.07, 0.01)); cap.rotation.set(0, t * 2, Math.sin(t * 7) * 0.2 * pop); cap.visible = sp > 0.05;
    cap.open(easeOut(range(t, toy - 0.1, toy + 0.3)));
    crumbs.position.copy(E); crumbs.update(t - crack);
    b.setFace({ smile: 0.3 + happy * 0.7, wide: pop * 0.6, brow: 0.3 + pop * 0.6, o: pop * 0.4 * (1 - happy), look: [0, -0.7 + happy * 0.5], blink: blinkAt(t, [0.3]) });
    const k = easeOut(t / D(0));
    place(c, [lerp(0.2, 0.08, k), hp.y - 0.1, hp.z + lerp(0.95, 0.75, k)], [hp.x, hp.y - lerp(0.1, 0.13, k), hp.z]);
    if (t > crack) addShake(c, t, 2 * (1 - range(t, crack, crack + 0.4)), 3);
    return { dof: { focus: c.position.distanceTo(E), aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 1: no cut, no seam ============
function s_seam({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); SUNNY(scene);
  pedestal(scene);
  const e = egg(0.11); e.position.set(0, 0.52, 0); scene.add(e);
  const lens = magnifier(); scene.add(lens);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    e.rotation.y = t * 1.4;
    const a = t * 3.0; lens.position.set(0.09 + Math.sin(a) * 0.06, 0.53 + Math.cos(a * 0.8) * 0.08, 0.2); lens.lookAt(c.position);
    const k = smooth(t / D(1));
    place(c, [lerp(0.35, 0.15, k), 0.6, lerp(0.85, 0.65, k)], [0, 0.54, 0]);
    return {};
  } };
}

// ============ 2: x-ray: the toy floats inside ============
function s_xray({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); DEEP(scene);
  const e = egg(0.11); e.position.set(0, 0.52, 0); toXray(e, 0xffb36b); scene.add(e);
  const cap = capsule(0.045); cap.position.copy(e.position); scene.add(cap);
  const q = glow(0xffe14a, 0.4); q.position.copy(e.position); scene.add(q);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    e.rotation.y = t * 1.4; cap.rotation.set(Math.sin(t * 2) * 0.3, t * 0.8, 0.2);
    q.scale.setScalar(0.35 + 0.06 * Math.sin(t * 9));
    const k = easeOut(t / D(2));
    place(c, [lerp(0.15, -0.05, k), lerp(0.64, 0.58, k), lerp(0.95, 0.75, k)], [0, 0.53, 0]);
    return { bloom: 1.0 };
  } };
}

// ============ 3: warm chocolate poured into half-egg moulds ============
function s_pour({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const belt = factory(scene);
  const tray = mouldTray(4, 0.08, 0.24); tray.position.set(0, 1.03, 0); scene.add(tray);
  const fills = tray.cups.map(p => { const f = new THREE.Mesh(new THREE.CircleGeometry(0.083, 40), new THREE.MeshStandardMaterial({ color: 0x5a2a10, roughness: 0.55 })); f.rotation.x = -Math.PI / 2; f.position.copy(p).add(tray.position); scene.add(f); return f; });
  const streams = tray.cups.map(() => { const s = stream(0.01); scene.add(s); return s; });
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.2 });
  const head = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.12, 0.2), new THREE.MeshPhysicalMaterial({ color: 0x5d6670, metalness: 0.8, roughness: 0.35 })); head.position.set(0, 1.42, 0); head.castShadow = true; scene.add(head);
  const c = cam(36);
  const dur = D(3);
  return { scene, camera: c, update(t) {
    belt.update(t, 0.0);
    tray.cups.forEach((p, i) => {
      const t0 = 0.1 + i * 0.35, u = range(t, t0, t0 + 2.2);
      const top = V(p.x, 1.36, p.z);
      const surf = 1.06 - 0.083 * (1 - u * 0.92);
      streams[i].set(top, u > 0 && u < 1 ? top.y - surf : 0);
      const depth = 0.083 * (1 - u * 0.92); fills[i].scale.setScalar(Math.sqrt(Math.max(0.0001, 1 - (depth / 0.083) ** 2))); fills[i].position.y = 1.06 - depth; fills[i].visible = u > 0;
    });
    const k = smooth(t / dur);
    place(c, [lerp(-0.5, -0.35, k), lerp(1.5, 1.42, k), lerp(0.7, 0.58, k)], [lerp(-0.15, 0.05, k), 1.02, 0]);
    addShake(c, t, 0.5, 2);
    return { bloom: 0.1, exposure: 0.9, dof: { focus: c.position.distanceTo(V(0, 1.0, 0)), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 4: spun fast -> chocolate climbs the walls, middle stays hollow ============
function s_spin({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); SUNNY(scene);
  const holder = new THREE.Group(); holder.position.set(0, 0.62, 0); scene.add(holder);
  const cup = eggHalf(0.14, 'bot', new THREE.MeshPhysicalMaterial({ color: 0x3fa9f5, roughness: 0.2, clearcoat: 1 })); holder.add(cup);
  cup.userData.inner.material = new THREE.MeshPhysicalMaterial({ color: 0x8fd0ff, roughness: 0.2, side: THREE.BackSide });
  cup.userData.rim.material = new THREE.MeshPhysicalMaterial({ color: 0x8fd0ff, roughness: 0.2, side: THREE.DoubleSide });
  const coat = new THREE.Mesh(new THREE.SphereGeometry(0.124, 48, 24, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0x5a2a10, roughness: 0.15, clearcoat: 1, side: THREE.BackSide })); holder.add(coat);
  const pool = new THREE.Mesh(new THREE.CircleGeometry(0.06, 40), chocMat(0x5a2a10)); pool.rotation.x = -Math.PI / 2; holder.add(pool);
  const motor = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.5, 24), new THREE.MeshPhysicalMaterial({ color: 0x9aa3ad, metalness: 1, roughness: 0.3 })); motor.position.y = 0.25; motor.castShadow = true; scene.add(motor);
  const sp = W('spun@l5', 4, 0.15), hol = W('hollow@l5', 4, 0.75);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const spin = range(t, sp - 0.1, sp + 0.4);
    holder.rotation.set(Math.sin(t * 30) * 0.02 * spin, t * t * 14 * spin, 0);
    const climb = smooth(range(t, sp + 0.1, hol - 0.1));
    // a puddle at the bottom that spreads up the walls into a thin even shell
    coat.scale.set(1, Math.max(0.05, climb), 1); coat.visible = climb > 0.05;
    pool.position.y = -0.12 + 0.01; pool.scale.setScalar(1 + climb * 0.5); pool.visible = climb < 0.6;
    const k = smooth(t / D(4));
    if (t < hol) place(c, [lerp(0.42, 0.32, k), lerp(0.98, 0.95, k), lerp(0.45, 0.35, k)], [0, 0.58, 0]);
    else { const k2 = easeOut(range(t, hol, D(4))); place(c, [0.03, lerp(1.05, 0.98, k2), 0.12], [0, 0.55, 0]); }
    addShake(c, t, 0.4 + spin * 1.0, 4);
    return {};
  } };
}

// ============ 5: cold air sets them hard ============
function s_cold({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); ICE(scene); floor(scene, 0xcfe8f8);
  const b = conveyor(8, 0.5, '#2d6fd6'); b.position.set(0, 0.92, 0); scene.add(b);
  const tunnel = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 2.4, 48, 1, true, 0, Math.PI), new THREE.MeshPhysicalMaterial({ color: 0xbfe8ff, transparent: true, opacity: 0.35, roughness: 0.05, side: THREE.DoubleSide }));
  tunnel.material.opacity = 0.12; tunnel.rotation.z = Math.PI / 2; tunnel.rotation.y = 0; tunnel.position.set(0.6, 0.94, 0); scene.add(tunnel);
  const blue = new THREE.PointLight(0x7fd0ff, 4, 4, 1.2); blue.position.set(0.6, 1.3, 0.2); scene.add(blue);
  const halves = []; for (let i = 0; i < 8; i++) { const h = eggHalf(0.07, 'bot'); h.rotation.x = 0; scene.add(h); halves.push([h, -i * 0.3]); }
  const fr = frost(160, 2.6, 5); fr.position.set(0.6, 0.95, 0); scene.add(fr);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    b.update(t, 0.6); fr.update(t);
    halves.forEach(([h, x0]) => { const x = ((x0 + t * 0.6 + 20) % 2.4) - 1.2; h.position.set(x, 0.94 + 0.07, 0); const cold = clamp((x + 0.4) / 0.8); h.userData.outer.material.color.setHex(0x5a2a10).lerp(new THREE.Color(0x3a1a0a), cold); });
    const k = smooth(t / D(5));
    place(c, [lerp(-0.9, -0.6, k), lerp(1.25, 1.15, k), lerp(0.9, 0.7, k)], [lerp(-0.1, 0.3, k), 1.0, 0]);
    return { bloom: 0.5 };
  } };
}

// ============ 6: robot drops the capsule into one half ============
function s_robot({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const belt = factory(scene);
  const half = eggHalf(0.08, 'bot'); half.position.set(0, 0.94 + 0.08, 0); scene.add(half);
  const other = eggHalf(0.08, 'bot'); other.position.set(-0.3, 0.94 + 0.08, 0); scene.add(other);
  const arm = robotArm(0.9); arm.position.set(0.2, 0.92, -0.42); scene.add(arm);
  const cap = capsule(0.035); scene.add(cap);
  const drop = W('half@l7', 6, 0.75);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    belt.update(t, 0);
    // arm swings from the capsule tray (left/back) over the egg half, then releases
    const sw = smooth(range(t, 0.1, drop - 0.3));
    arm.pose(lerp(-0.5, -2.01, sw), lerp(-0.3, -0.685, sw), lerp(-1.5, -1.713, sw), t > drop ? 1 : 0);
    const tip = arm.tip();
    if (t < drop) { cap.position.copy(tip).add(V(0, -0.03, 0)); cap.rotation.set(0, t, 0); }
    else { const u = easeIn(range(t, drop, drop + 0.25)); cap.position.lerpVectors(tip.clone().add(V(0, -0.03, 0)), half.position.clone().add(V(0, 0.0, 0)), u); }
    const k = smooth(t / D(6));
    place(c, [lerp(0.95, 0.8, k), lerp(1.6, 1.5, k), lerp(1.05, 0.9, k)], [0.0, lerp(1.25, 1.15, k), -0.15]);
    if (t > drop + 0.25) addShake(c, t, 2 * Math.exp(-(t - drop - 0.25) * 6), 2);
    return { dof: { focus: c.position.distanceTo(half.position), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 7: halves slide over a hot plate ============
function s_plate({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); FACT(scene); floor(scene, 0xe3e9f0);
  const hp = hotPlate(1.4, 0.4); hp.position.set(0, 0.92, 0); scene.add(hp);
  const L = new THREE.PointLight(0xff6a20, 0.5, 1.5, 1.5); L.position.set(0, 1.0, 0.1); scene.add(L);
  const pairs = []; for (let i = 0; i < 4; i++) { const a = eggHalf(0.07, 'top'), b2 = eggHalf(0.07, 'top'); a.rotation.x = Math.PI; b2.rotation.x = Math.PI; scene.add(a, b2); pairs.push([a, b2, -i * 0.45]); }
  const c = cam(34);
  return { scene, camera: c, update(t) {
    hp.heat(0.1 + 0.1 * Math.sin(t * 6));
    // rim-down halves sliding across the plate
    pairs.forEach(([a, b2, x0]) => { const x = ((x0 + t * 0.5 + 20) % 1.8) - 0.9; a.position.set(x, 0.932, -0.09); b2.position.set(x, 0.932, 0.09); a.rotation.x = b2.rotation.x = 0; a.scale.y = b2.scale.y = 1; });
    const k = smooth(t / D(7));
    place(c, [lerp(0.6, 0.35, k), lerp(1.15, 1.05, k), lerp(0.85, 0.6, k)], [0, 0.96, 0]);
    return { bloom: 0.3 };
  } };
}

// ============ 8: melts their edges for a second (half lifts: glossy melted rim + drips) ============
function s_melt({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); FACT(scene);
  const hp = hotPlate(1, 0.6); hp.position.set(0, 0, 0); hp.heat(0); scene.add(hp);
  const piv = new THREE.Group(); scene.add(piv);
  const h = eggHalf(0.12, 'top'); h.rotation.x = 0; piv.add(h);
  const rimMat = h.userData.rim.material;
  const drips = []; for (let i = 0; i < 12; i++) { const d = new THREE.Mesh(new THREE.CapsuleGeometry(0.006, 0.02, 6, 12), chocMat(0x6b3215)); const a = i / 12 * Math.PI * 2; d.position.set(Math.cos(a) * 0.112, -0.01, Math.sin(a) * 0.112); piv.add(d); drips.push(d); }
  const glowRing = new THREE.Mesh(new THREE.RingGeometry(0.105, 0.125, 64), new THREE.MeshBasicMaterial({ color: 0xff7a2a, transparent: true, opacity: 0.0, toneMapped: false, side: THREE.DoubleSide })); glowRing.rotation.x = -Math.PI / 2; glowRing.position.y = 0.012; scene.add(glowRing);
  const m0 = W('melts@l9', 8, 0.25);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const heat = range(t, 0, m0 + 0.3);
    glowRing.material.opacity = 0.8 * heat * (1 - range(t, m0 + 0.4, m0 + 0.7));
    const u = smooth(range(t, m0, m0 + 0.5));
    rimMat.color.setHex(0x5c2e14).lerp(new THREE.Color(0x8a4520), u); rimMat.roughness = lerp(0.45, 0.05, u); rimMat.clearcoat = u;
    const lift = easeInOut(range(t, m0 + 0.35, m0 + 1.0));
    piv.position.set(0, 0.012 + lift * 0.13, -lift * 0.02); piv.rotation.x = -lift * 1.15;
    drips.forEach((d, i) => { d.visible = u > 0.1; d.scale.set(1, 0.4 + u * (0.3 + 0.2 * Math.sin(i * 1.7)), 1); d.position.y = -0.01 - d.scale.y * 0.012; });
    const k = smooth(t / D(8));
    place(c, [lerp(0.15, 0.08, k), lerp(0.42, 0.36, k), lerp(0.72, 0.62, k)], [0, lerp(0.05, 0.1, k), 0.0]);
    return { bloom: 0.25, dof: { focus: c.position.distanceTo(piv.position), aperture: 0.001, maxblur: 0.005 } };
  } };
}

// ============ 9: pressed together while still soft ============
function s_press({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); SUNNY(scene);
  const bot = eggHalf(0.12, 'bot'); bot.position.set(0, 0.5, 0); scene.add(bot);
  const top = eggHalf(0.12, 'top'); scene.add(top);
  const cap = capsule(0.045); cap.position.set(0, 0.5, 0); scene.add(cap);
  const pad = new THREE.MeshPhysicalMaterial({ color: 0x9aa3ad, metalness: 1, roughness: 0.3 });
  const clampT = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.05, 32), pad), clampB = clampT.clone(); scene.add(clampT, clampB);
  const ooze = new THREE.Mesh(new THREE.TorusGeometry(0.121, 0.006, 10, 64), chocMat(0x6b3215)); ooze.rotation.x = Math.PI / 2; ooze.position.y = 0.5; scene.add(ooze);
  const pr = W('pressed@l10', 9, 0.4);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const u = easeIn(range(t, 0.1, pr + 0.1));
    top.position.set(0, 0.5 + (1 - u) * 0.22, 0); top.rotation.z = (1 - u) * 0.5;
    clampT.position.set(0, top.position.y + 0.17, 0); clampB.position.set(0, 0.5 - 0.15, 0);
    const sq = t > pr + 0.1 ? Math.exp(-(t - pr - 0.1) * 8) : 0;
    bot.scale.set(1 + sq * 0.04, 1 - sq * 0.04, 1 + sq * 0.04);
    ooze.visible = t > pr + 0.08; ooze.scale.setScalar(1 + 0.04 * clamp((t - pr - 0.08) * 4));
    cap.rotation.y = t;
    const k = smooth(t / D(9));
    place(c, [lerp(0.4, 0.3, k), lerp(0.6, 0.55, k), lerp(0.65, 0.5, k)], [0, 0.53, 0]);
    if (t > pr + 0.1) addShake(c, t, 2.5 * sq, 2);
    return {};
  } };
}

// ============ 10: sets again -> one perfect egg (x-ray seam fades) ============
function s_seal({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); DEEP(scene);
  const e = egg(0.12); e.position.set(0, 0.5, 0); scene.add(e);
  const xe = egg(0.12); xe.position.copy(e.position); toXray(xe, 0xffb36b); scene.add(xe);
  const cap = capsule(0.045); cap.position.copy(e.position); scene.add(cap);
  const seam = new THREE.Mesh(new THREE.TorusGeometry(0.121, 0.004, 10, 96), new THREE.MeshBasicMaterial({ color: 0xffa030, toneMapped: false, transparent: true })); seam.rotation.x = Math.PI / 2; seam.position.y = 0.5; scene.add(seam);
  const sh = sparks(40, { speed: 0.4, spread: 1, gravity: 0, life: 0.5, color: [1, 0.9, 0.5], size: 0.04, seed: 5 }); sh.position.set(0, 0.5, 0); scene.add(sh);
  const g = W('glues@l11', 10, 0.5), xr = 0.15;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const solid = t >= g;
    e.visible = solid; xe.visible = cap.visible = !solid;
    seam.material.opacity = solid ? 0 : 1 - range(t, xr, g - 0.1) * 0.7; seam.scale.setScalar(1 + 0.02 * Math.sin(t * 20));
    e.rotation.y = xe.rotation.y = t * 1.2; cap.rotation.set(0.2, t, 0);
    sh.update(t - g);
    const k = smooth(t / D(10));
    place(c, [lerp(0.35, 0.15, k), lerp(0.62, 0.56, k), lerp(0.6, 0.48, k)], [0, 0.52, 0]);
    return { bloom: solid ? 0.5 : 1.0, flash: solid && t < g + 0.12 ? [255, 240, 200, 0.4 * (1 - (t - g) / 0.12)] : null };
  } };
}

// ============ 11: wrapped in foil ============
function s_foil({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); SUNNY(scene); pedestal(scene);
  const e = egg(0.11); e.position.set(0, 0.52, 0); scene.add(e);
  const f = foil(0.11); f.position.set(0, 0.52, 0); scene.add(f);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const u = easeOut(range(t, 0.1, D(11) - 0.4));
    f.wrap(u); f.position.y = 0.52 - (1 - u) * 0.1; f.rotation.y = t * 2; e.rotation.y = t * 2;
    const k = smooth(t / D(11));
    place(c, [lerp(0.3, 0.12, k), lerp(0.66, 0.6, k), lerp(0.7, 0.55, k)], [0, 0.54, 0]);
    return { bloom: 0.5 };
  } };
}

// ============ 12: banned in America: boy shocked, red no-sign over the egg ============
function s_banned({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUNNY(scene);
  const b = makePerson(BOY); scene.add(b.root);
  const e = egg(0.045); scene.add(e);
  const f = foil(0.045); f.wrap(1); scene.add(f);
  const red = new THREE.MeshBasicMaterial({ color: 0xff1a2a, toneMapped: false });
  const sign = new THREE.Group(); sign.add(new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.011, 12, 64), red));
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.02, 0.01), red); bar.rotation.z = -Math.PI / 4; sign.add(bar); scene.add(sign);
  const ban = W('banned@l13', 12, 0.3);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const sh = range(t, ban, ban + 0.2);
    relax(b, t, { neck: [0.1 - sh * 0.1, 0, 0], spine: [-sh * 0.05, 0, 0] });
    b.setHand('l', 'hold'); b.setHand('r', 'hold');
    b.root.updateMatrixWorld(true);
    const hp = b.headPos(), E = hp.clone().add(V(0, -0.23, 0.2));
    ikArm(b, 'l', E.clone().add(V(0.035, -0.03, 0)), hp.clone().add(V(0.5, -0.6, 0)), V(0, 1, 0), 0.3 * 0.72, 0.335 * 0.72);
    ikArm(b, 'r', E.clone().add(V(-0.035, -0.03, 0)), hp.clone().add(V(-0.5, -0.6, 0)), V(0, 1, 0), 0.3 * 0.72, 0.335 * 0.72);
    e.position.copy(E); f.position.copy(E); e.rotation.y = f.rotation.y = 0.4;
    const s = easeOut(range(t, ban, ban + 0.18)); sign.visible = s > 0; sign.scale.setScalar(Math.max(0.01, s * (1 + 0.15 * Math.exp(-(t - ban) * 8)))); sign.position.copy(E).add(V(0, 0, 0.06));
    b.setFace({ wide: sh, o: sh * 0.6, brow: 0.2 + sh * 0.8, worry: sh * 0.6, smile: 0.6 * (1 - sh), look: [0, -0.3 + sh * 0.3], blink: blinkAt(t, [0.5]) });
    const k = smooth(t / D(12)), bc = W('because@l13', 12, 0.45);
    if (t < bc) place(c, [lerp(0.15, 0.05, k), hp.y - 0.05, hp.z + lerp(1.15, 1.0, k)], [hp.x, hp.y - 0.1, hp.z]);
    else { const k2 = easeOut(range(t, bc, D(12))); place(c, [E.x - lerp(0.22, 0.18, k2), E.y + 0.04, E.z + lerp(0.42, 0.36, k2)], [E.x, E.y + 0.06, E.z]); }
    if (t > ban) addShake(c, t, 2.5 * (1 - range(t, ban, ban + 0.5)), 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

const FN = [s_crack, s_seam, s_xray, s_pour, s_spin, s_cold, s_robot, s_plate, s_melt, s_press, s_seal, s_foil, s_banned];
export const INCUTS = { 12: [W('because@l13', 12, 0.45)], 4: [W('hollow@l5', 4, 0.75)], 10: [W('glues@l11', 10, 0.5)] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
