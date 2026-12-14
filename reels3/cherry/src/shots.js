// "How Do They Get Liquid Inside a Chocolate Cherry?" — three.js reel (cast + factory + x-ray insides), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, bubbles } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';
import { chocMat, cherryMat, fondantMat, syrupMat, blob, cherry, chocCherry, cherryHalf, droplets, conveyor, chocFall, candyBox, enzyme, sucrose, calendar, nozzle, FONDANT, SYRUP } from './cherryprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
// local time of a word in beat i ('word@l3'); falls back to a fraction of the beat
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);           // absolute
// [t0, t1, text, size]
export const LABELS = [
  [A('hole@l3', 2, 0.3), BEATS[2][0] + D(2) * 0.55, 'NO HOLE?!', 76],
  [A('sugar@l6', 5, 0.7), BEATS[6][0] - 0.05, 'SUGAR PASTE', 64],
  [A('solid@l7', 6, 0.4), BEATS[7][0] - 0.05, '100% SOLID', 72],
  [A('enzyme@l10', 9, 0.8), BEATS[10][0] - 0.05, 'ENZYME', 80],
  [A('two@l11', 10, 0.55), BEATS[11][0] - 0.05, '1 SUGAR → 2', 66],
  [A('syrup@l12', 11, 0.85), BEATS[12][0] - 0.05, 'PASTE → SYRUP', 58],
  [A('two@l13', 12, 0.5), BEATS[13][0] - 0.05, '~2 WEEKS', 80],
];

export const GIRL = { kind: 'girl', skin: SKIN.tan, hair: 0x2a1408, hairStyle: 'bob', shirt: 0xff4fa3, trim: 0xffffff, pants: 0x3156c9, shoes: 0xffffff, eyes: 0x4a2a12 };
export const WORKER = { kind: 'man', skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', shirt: 0xf6f8fb, trim: 0xdde6ee, pants: 0xf0f2f5, shoes: 0x2a2a2a, sleeves: 'long', eyes: 0x3a2614 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function skyCols(scene, top, mid, hor, fl) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl);
}
const PINK = s => skyCols(s, 0xd8306e, 0xff6f9a, 0xffc2d4, 0xffd6e2);        // candy studio
const CREAM = s => skyCols(s, 0x2a6fd0, 0x5aa6ee, 0xcfe8ff, 0xe8eef4);       // factory: bright blue sky backdrop
const DEEP = s => skyCols(s, 0x05060f, 0x110a24, 0x2a0d3a, 0x0a0614);        // x-ray / molecule world
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) {
  const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.35, metalness: 0.0 }));
  f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f;
}
function pedestal(scene, r = 0.25, h = 0.5, color = 0xffffff) {
  const p = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.05, h, 64), new THREE.MeshPhysicalMaterial({ color, roughness: 0.3, clearcoat: 0.5 }));
  p.position.y = h / 2; p.castShadow = p.receiveShadow = true; scene.add(p); return p;
}

// girl holding a chocolate cherry in her right hand at `tgt`
function holdAt(p, side, tgt, pole) {
  const hp = p.headPos();
  ikArm(p, side, tgt, pole || hp.clone().add(V(side === 'r' ? -0.5 : 0.5, -0.6, 0)), V(0, 1, 0.3), 0.3 * 0.72, 0.335 * 0.72);
}

// ============ 0: girl bites a chocolate cherry -> syrup squirts ============
function s_bite({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); PINK(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const cc = chocCherry(0.024, 5); scene.add(cc);
  const half = cherryHalf(0.024, 'syrup'); scene.add(half);
  const drops = droplets(26, { speed: 0.9, spread: 0.6, gravity: -3, size: 0.0035, seed: 3, dir: V(0.1, 0.3, 1) }); scene.add(drops);
  const c = cam(30);
  const bite = W('bite@l1', 0, 0.45) + 0.12, dur = D(0);
  return { scene, camera: c, update(t) {
    const shock = range(t, bite + 0.08, bite + 0.25);
    relax(g, t, { neck: [0.05 - shock * 0.12, 0, 0], head: [shock * -0.15, 0, 0], spine: [-shock * 0.05, 0, 0] });
    g.setHand('r', 'open'); g.setHand('l', 'open');
    const mp = g.mouthPos();
    const reach = kf(t, [[0, 0], [bite - 0.25, 0.7], [bite, 1], [bite + 0.25, 0.55]]);
    const tgt = mp.clone().add(V(0.0, -0.04 - 0.06 * (1 - reach), 0.04 + 0.11 * (1 - reach)));
    holdAt(g, 'r', tgt);
    const hpos = g.j.rWr.localToWorld(V(0, -0.06, 0)).add(V(0, 0.028, 0));
    cc.position.copy(hpos); cc.rotation.set(0.3, t * 0.5, 0); cc.visible = t < bite;
    half.position.copy(hpos); half.rotation.set(-0.2, 0, 0); half.visible = t >= bite; half.scale.setScalar(1);
    drops.position.copy(mp).add(V(0, -0.005, 0.02)); drops.update(t - bite);
    g.setFace({ jaw: t < bite ? 0.6 * range(t, bite - 0.35, bite - 0.05) : 0.1, o: shock * 0.6, wide: shock, brow: shock * 0.9, look: [0, 0.1], blink: blinkAt(t, [0.4]) });
    const hp = g.headPos(), k = easeOut(t / dur);
    place(c, [lerp(0.25, 0.1, k), hp.y - lerp(0.12, 0.08, k), hp.z + lerp(0.9, 0.62, k)], [hp.x, hp.y - 0.08, hp.z]);
    if (t > bite) addShake(c, t, 3 * (1 - range(t, bite, bite + 0.5)), 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 }, flash: t > bite && t < bite + 0.25 ? [200, 10, 40, 0.35 * (1 - (t - bite) / 0.25)] : null };
  } };
}

// ============ 1: macro — syrup gushes out of the bitten cherry ============
function s_gush({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); PINK(scene);
  const h = cherryHalf(0.12, 'syrup'); h.position.set(0, 0.5, 0); h.rotation.set(-0.2, -0.35, 0); scene.add(h);
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1, 64), syrupMat(0.95)); pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.002, 0.05); scene.add(pool);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.38, 0.02, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.2, clearcoat: 1 })); plate.position.y = -0.01; plate.receiveShadow = true; scene.add(plate);
  const drip = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 1, 8, 20), syrupMat(0.95)); scene.add(drip);
  const drops = droplets(46, { speed: 0.8, spread: 0.9, gravity: -2.5, size: 0.007, seed: 8, dir: V(0.2, 0.9, 1) }); drops.position.set(0, 0.52, 0.06); scene.add(drops);
  const gl = glow(0xff3050, 0.5); gl.position.set(0, 0.5, 0.08); scene.add(gl);
  const c = cam(34);
  const dur = D(1), out = 0.25;
  return { scene, camera: c, update(t) {
    drops.update((t - out + 0.15) * 0.7);
    const u = range(t, out - 0.1, dur);
    const len = 0.38 * easeOut(u); h.updateMatrixWorld(true); const lipP = h.localToWorld(V(0.0, -0.105, 0.03));
    drip.scale.set(1 + 0.3 * Math.sin(t * 9) * u, Math.max(0.001, len), 1); drip.position.set(lipP.x, lipP.y - len / 2, lipP.z);
    pool.scale.setScalar(0.02 + 0.22 * easeOut(range(t, out + 0.3, dur)));
    h.rotation.z = Math.sin(t * 3) * 0.04;
    const k = smooth(t / dur);
    place(c, [lerp(0.75, 0.55, k), lerp(0.68, 0.6, k), lerp(0.95, 0.75, k)], [0, lerp(0.42, 0.38, k), 0.05]);
    return { bloom: 0.5, dof: { focus: c.position.distanceTo(V(0, 0.45, 0.05)), aperture: 0.004, maxblur: 0.01 } };
  } };
}

// ============ 2: no hole! -> x-ray: liquid sealed inside ============
function s_nohole({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); PINK(scene);
  pedestal(scene, 0.22, 0.4);
  const cc = chocCherry(0.12, 7); cc.position.set(0, 0.52, 0); scene.add(cc);
  // x-ray version
  const xr = chocCherry(0.12, 7); xr.position.copy(cc.position); toXray(xr, 0x9fe8ff); scene.add(xr);
  const liq = blob(0.1, 4, 0.05, syrupMat(0.72)); liq.position.copy(cc.position); liq.scale.y = 0.85; scene.add(liq);
  const ch = cherry(0.042, 2, true); ch.position.copy(cc.position).add(V(0, -0.01, 0)); scene.add(ch);
  const lens = new THREE.Group();
  lens.scale.setScalar(0.55); lens.add(new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.012, 16, 48), new THREE.MeshPhysicalMaterial({ color: 0x222831, metalness: 0.6, roughness: 0.3 })));
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.09, 48), new THREE.MeshPhysicalMaterial({ color: 0xdff6ff, roughness: 0, transparent: true, opacity: 0.18 })); lens.add(glass);
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.16, 16), new THREE.MeshStandardMaterial({ color: 0x2b2b2b })); handle.position.set(0.1, -0.1, 0); handle.rotation.z = Math.PI / 4; lens.add(handle);
  scene.add(lens);
  const q = glow(0xffe14a, 0.0); scene.add(q);
  const dur = D(2), xcut = W('so@l3', 2, 0.5);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const x = t >= xcut;
    cc.visible = !x; xr.visible = liq.visible = ch.visible = x;
    cc.rotation.y = t * 1.2; xr.rotation.y = t * 1.2;
    liq.rotation.y = t * 0.8; liq.scale.set(1 + 0.04 * Math.sin(t * 6), 0.85 + 0.04 * Math.cos(t * 5), 1);
    ch.position.y = 0.51 + Math.sin(t * 3) * 0.006;
    // magnifier sweeps over the shell, looking for a hole
    const a = t * 3.2;
    lens.visible = !x; lens.position.set(0.1 + Math.sin(a) * 0.08, 0.5 + Math.cos(a * 0.7) * 0.06, 0.2); lens.lookAt(c.position);
    q.position.set(0, 0.52, 0.05); q.scale.setScalar(x ? 0.5 + 0.1 * Math.sin(t * 10) : 0);
    if (!x) { const k = smooth(t / xcut); place(c, [lerp(0.35, 0.18, k), 0.62, lerp(0.8, 0.6, k)], [0, 0.53, 0]); }
    else { const k = easeOut(range(t, xcut, dur)); place(c, [lerp(-0.25, -0.1, k), lerp(0.75, 0.66, k), lerp(0.85, 0.7, k)], [0, 0.52, 0]); }
    return { bloom: x ? 1.0 : 0.35, exposure: x ? 0.95 : 1.0 };
  } };
}

// ---- factory floor kit ----
function factory(scene, { lines = 3 } = {}) {
  CREAM(scene); floor(scene, 0xe3e9f0);
  const belts = [];
  for (let i = 0; i < lines; i++) { const b = conveyor(8, 0.5, ['#2d6fd6', '#16a37f', '#e8892a'][i % 3]); b.position.set(0, 0.92, (i - (lines - 1) / 2) * 1.6); scene.add(b); belts.push(b); }
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
  const yellow = new THREE.MeshPhysicalMaterial({ color: 0xffc21a, roughness: 0.35, clearcoat: 0.5 });
  for (let i = 0; i < lines; i++) {          // machines on each line
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.9, 0.8), steel); m.position.set(1.6, 1.45, belts[i].position.z); m.castShadow = true; scene.add(m);
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 3, 16), yellow); pipe.position.set(1.6, 3.2, belts[i].position.z); scene.add(pipe);
    const hood = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.5, 0.75), yellow); hood.position.set(-1.8, 1.4, belts[i].position.z); hood.castShadow = true; scene.add(hood);
  }
  return belts;
}
function cherriesOnBelt(scene, belt, n, spacing, r, seed, wrap = 'none') {
  const items = [];
  for (let i = 0; i < n; i++) {
    const g = new THREE.Group();
    const c = cherry(r, seed + i, true); g.add(c);
    const f = blob(r * 1.35, seed + i, 0.07, fondantMat()); f.visible = wrap !== 'none'; g.add(f);
    const s = blob(r * 1.45, seed + i + 50, 0.03, chocMat()); s.visible = wrap === 'choc'; g.add(s);
    g.userData = { c, f, s, x0: -i * spacing }; scene.add(g); items.push(g);
  }
  return items;
}

// ============ 3: fly into the factory ============
function s_fly({ makeStage }) {
  const scene = makeStage({ shadowSize: 6 });
  const belts = factory(scene, { lines: 3 });
  const rows = belts.map((b, i) => cherriesOnBelt(scene, b, 14, 0.5, 0.06, 10 + i * 20, ['none', 'fondant', 'choc'][i]));
  const c = cam(40);
  const dur = D(3);
  return { scene, camera: c, update(t) {
    belts.forEach(b => b.update(t, 0.6));
    rows.forEach((row, i) => row.forEach(g => { const x = ((g.userData.x0 + t * 0.6 + 40) % 7) - 3.5; g.position.set(x, 0.92 + 0.02 + 0.06, belts[i].position.z); g.userData.c.rotation.z = -t * 10; }));
    const k = easeInOut(t / dur);
    place(c, [lerp(-3.5, -1.2, k), lerp(5.5, 1.6, k), lerp(5.5, 2.4, k)], [lerp(0, -0.2, k), lerp(0.6, 1.0, k), lerp(0, 0, k)], lerp(0.25, 0, k));
    return { bloom: 0.25 };
  } };
}

// ============ 4: cherries roll down the belt ============
function s_belt({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const belts = factory(scene, { lines: 1 });
  const row = cherriesOnBelt(scene, belts[0], 16, 0.3, 0.07, 30);
  const c = cam(34);
  const dur = D(4), cut = W('belt@l5', 4, 0.6) - 0.15;
  return { scene, camera: c, update(t) {
    belts[0].update(t, 0.7);
    row.forEach(g => { const x = ((g.userData.x0 + t * 0.7 + 40) % 4.8) - 2.4; g.position.set(x, 0.92 + 0.02 + 0.065, 0); g.userData.c.rotation.z = -t * 10; });
    if (t < cut) { const k = smooth(t / cut); place(c, [lerp(-0.9, -0.5, k), 1.08, 0.55], [lerp(0.1, 0.3, k), 1.0, 0]); }
    else { const k = smooth(range(t, cut, dur)); place(c, [lerp(0.3, 0.1, k), 1.9, 0.05], [0, 0.98, 0], 0); c.up.set(1, 0, 0); c.lookAt(0, 0.98, 0); }
    addShake(c, t, 0.6, 2);
    return { dof: { focus: 0.6, aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 5: wrapped in thick white sugar paste ============
function s_wrap({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const belts = factory(scene, { lines: 1 });
  const row = cherriesOnBelt(scene, belts[0], 14, 0.3, 0.07, 40, 'fondant');
  const nz = nozzle(); nz.position.set(0, 1.15, 0); scene.add(nz);
  const fall = blob(0.06, 9, 0.1, fondantMat()); scene.add(fall);
  const c = cam(34);
  const dur = D(5), cut = W('white@l6', 5, 0.55) - 0.1;
  const SPEED = 0.55;
  return { scene, camera: c, update(t) {
    belts[0].update(t, SPEED);
    let near = 9;
    row.forEach(g => {
      const x = ((g.userData.x0 + t * SPEED + 40) % 4.2) - 2.1; g.position.set(x, 0.92 + 0.02 + 0.065, 0);
      const w = clamp((x + 0.02) / 0.12);        // wrapped once it passes the nozzle
      g.userData.f.visible = w > 0; g.userData.f.scale.setScalar(Math.max(0.01, easeOut(w)) * (1 + 0.06 * Math.sin(w * 12) * (1 - w)));
      g.userData.c.visible = w < 0.9; g.userData.c.rotation.z = -t * 8 * (w < 0.01 ? 1 : 0);
      if (Math.abs(x + 0.06) < Math.abs(near)) near = x + 0.06;
    });
    // a paste blob drops from the nozzle onto the next cherry
    const u = clamp(1 - Math.abs(near) / 0.08);
    fall.position.set(0, lerp(1.02, 1.07, 1 - u), 0); fall.scale.set(0.8 + u * 0.3, 0.6 + u * 0.8, 0.8 + u * 0.3);
    if (t < cut) { const k = smooth(t / cut); place(c, [lerp(0.65, 0.45, k), lerp(1.25, 1.15, k), 0.6], [0, 1.02, 0]); }
    else { const k = smooth(range(t, cut, dur)); place(c, [lerp(-0.3, -0.2, k), 1.2, lerp(0.75, 0.65, k)], [0.05, 1.0, 0]); }
    addShake(c, t, 0.5, 4);
    return { dof: { focus: c.position.distanceTo(V(0, 1.0, 0)), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 6: worker knocks on it: totally solid ============
function s_knock({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); CREAM(scene); floor(scene, 0xe3e9f0);
  const table = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.05, 0.7), new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.22 })); table.position.set(0, 0.9, 0.35); table.receiveShadow = true; scene.add(table);
  const ball = blob(0.05, 12, 0.07, fondantMat()); ball.position.set(0.0, 0.975, 0.42); scene.add(ball);
  const m = makePerson(WORKER); m.root.position.set(0, 0, -0.05); scene.add(m.root);
  const net = new THREE.Mesh(new THREE.SphereGeometry(0.125, 32, 20, 0, Math.PI * 2, 0, 1.35), new THREE.MeshPhysicalMaterial({ color: 0x9fc8ff, transparent: true, opacity: 0.75, roughness: 0.8 })); net.position.y = 0.17; net.scale.set(1, 0.7, 1); m.head.head.add(net);
  const spoon = new THREE.Group();
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xe6ebf0, metalness: 1, roughness: 0.15 });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.008, 0.16, 12), steel); sh.position.y = 0.08; spoon.add(sh);
  const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.022, 20, 14), steel); bowl.scale.set(1, 1.4, 0.4); bowl.position.y = -0.01; spoon.add(bowl);
  scene.add(spoon);
  const sp = sparks(14, { speed: 0.6, spread: 1, gravity: -2, life: 0.25, color: [1, 1, 1], size: 0.03, seed: 4, dir: V(0, 1, 0) }); scene.add(sp);
  const dur = D(6);
  const knocks = [0.35, 0.62, 0.89].map(f => W('solid@l7', 6, 0.35) - 0.25 + (f - 0.35) * 1.0);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    relax(m, t, { spine: [0.18, 0, 0], neck: [0.35, 0, 0], head: [0.1, 0, 0], lSh: [-0.5, 0, 0.3], lEl: [-1.2, 0, 0] });
    m.setHand('r', 'fist'); m.setHand('l', 'open');
    const kn = knocks.reduce((a, k) => Math.max(a, Math.exp(-(((t - k) / 0.06) ** 2))), 0);
    const up = knocks.reduce((a, k) => Math.max(a, clamp(1 - Math.abs(t - k + 0.13) / 0.13)), 0);
    const hp = m.headPos();
    const tgt = ball.position.clone().add(V(0.05, 0.16 + up * 0.08 - kn * 0.03, -0.02));
    ikArm(m, 'r', tgt, hp.clone().add(V(-0.6, -0.5, -0.2)), V(0, 0, 1));
    const w = m.j.rWr.localToWorld(V(0, -0.06, 0.02));
    spoon.position.copy(w); spoon.lookAt(ball.position); spoon.rotateX(Math.PI / 2);
    const last = knocks.filter(k => t >= k).pop();
    sp.position.copy(ball.position).add(V(0, 0.05, 0)); sp.update(last != null ? t - last : -1);
    const proud = range(t, knocks[2] + 0.1, knocks[2] + 0.4);
    m.setFace({ smile: 0.3 + proud * 0.6, brow: 0.3 + proud * 0.4, look: [0, -0.6 + proud * 0.6], blink: blinkAt(t, [0.2, dur - 0.3]) });
    ball.scale.setScalar(1 + kn * 0.0);     // no dent: it's solid
    const k = smooth(t / dur);
    if (t < knocks[2] + 0.15) place(c, [lerp(0.35, 0.28, k), lerp(1.12, 1.08, k), lerp(0.95, 0.85, k)], [0.0, 1.05, 0.3]);
    else { const k2 = easeOut(range(t, knocks[2] + 0.15, dur)); place(c, [lerp(0.15, 0.1, k2), hp.y - 0.08, hp.z + lerp(1.1, 0.95, k2)], [hp.x, hp.y - 0.12, hp.z]); }
    addShake(c, t, 0.6 + kn * 3, 5);
    return { dof: { focus: c.position.distanceTo(t < knocks[2] + 0.15 ? ball.position : hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 7: chocolate waterfall seals it shut ============
function s_enrobe({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const belts = factory(scene, { lines: 1 });
  const fallC = chocFall(0.6, 0.42); fallC.position.set(0, 1.18, 0); scene.add(fallC);
  const row = cherriesOnBelt(scene, belts[0], 14, 0.3, 0.07, 60, 'fondant');
  const drips = droplets(30, { speed: 0.3, spread: 0.4, gravity: -3, size: 0.01, seed: 9, dir: V(0, -1, 0) }); drips.material = chocMat(); scene.add(drips);
  const c = cam(36);
  const dur = D(7), SPEED = 0.5;
  return { scene, camera: c, update(t) {
    belts[0].update(t, SPEED); fallC.update(t); drips.position.set(0, 1.35, 0.1); drips.update((t * 1.3) % 0.6);
    row.forEach(g => {
      const x = ((g.userData.x0 + t * SPEED + 40) % 4.2) - 2.1; g.position.set(x, 0.92 + 0.02 + 0.065, 0);
      const w = clamp((x + 0.04) / 0.1);
      g.userData.c.visible = false; g.userData.f.visible = w < 1; g.userData.s.visible = w > 0; g.userData.s.scale.setScalar(Math.max(0.01, w));
    });
    const k = smooth(t / dur);
    place(c, [lerp(0.9, 0.75, k), lerp(1.3, 1.22, k), lerp(1.6, 1.35, k)], [lerp(-0.05, 0.2, k), 1.08, 0]);
    addShake(c, t, 0.5, 6);
    return { bloom: 0.3, dof: { focus: c.position.distanceTo(V(0, 1.05, 0)), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 8: into a box ============
function s_box({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); PINK(scene);
  const bx = candyBox(4, 3, 0.3); scene.add(bx);
  const pcs = bx.cups.map((p, i) => { const cc = chocCherry(0.12, 70 + i); scene.add(cc); return [cc, p, 0.05 + i * 0.07]; });
  const dur = D(8), close = dur - 0.55;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    pcs.forEach(([cc, p, t0]) => { const u = range(t, t0, t0 + 0.25); cc.position.set(p.x, p.y + (1 - easeIn(u)) * 1.2, p.z); cc.visible = u > 0; const sq = u >= 1 ? 1 - 0.15 * Math.exp(-(t - t0 - 0.25) * 12) : 1; cc.scale.set(2 - sq, sq, 2 - sq); });
    bx.update(1 - easeIn(range(t, close, close + 0.35)));
    const k = smooth(t / dur);
    place(c, [lerp(0.2, 0.9, k), lerp(2.2, 1.6, k), lerp(0.4, 1.6, k)], [0, 0.1, 0]);
    if (t > close + 0.35) addShake(c, t, 3 * Math.exp(-(t - close - 0.35) * 6), 2);
    return {};
  } };
}

// ---- big x-ray cherry (shots 9, 11): shell glass, fondant layer, cherry ----
function xrayCherry(scene, r = 0.3) {
  const shell = blob(r, 7, 0.03, chocMat(), 64); shell.scale.y = 0.9; toXray(shell, 0xffb36b); scene.add(shell);
  const fm = new THREE.MeshPhysicalMaterial({ color: FONDANT, roughness: 0.5, transparent: true, opacity: 0.55, emissive: 0xffffff, emissiveIntensity: 0.15, depthWrite: false });
  const fond = blob(r * 0.86, 3, 0.05, fm, 64); fond.scale.y = 0.9; fond.renderOrder = 1; scene.add(fond);
  const ch = cherry(r * 0.5, 4, true); scene.add(ch);
  return { shell, fond, fm, ch };
}

// ============ 9: hidden in the paste: an enzyme ============
function s_enzyme({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const X = xrayCherry(scene, 0.3);
  const R = rng(5);
  const ens = []; for (let i = 0; i < 9; i++) { const e = enzyme(0.028); scene.add(e); const a = R() * 6.28, b = (R() - 0.5) * 2; ens.push([e, a, b, R() * 6, 0.15 + i * 0.12]); }
  const hero = enzyme(0.05); scene.add(hero);
  const gl = glow(0x39ff9a, 0.0); scene.add(gl);
  const dur = D(9), heroT = W('worker@l10', 9, 0.45) - 0.1;
  const c = cam(34);
  return { scene, camera: c, update(t) {
    ens.forEach(([e, a, b, ph, t0]) => {
      const s = easeOut(range(t, t0, t0 + 0.2)); e.visible = s > 0; e.scale.setScalar(Math.max(0.01, s));
      const aa = a + t * 0.8, rr = 0.21;
      e.position.set(Math.cos(aa) * rr * Math.cos(b * 0.6), Math.sin(b * 0.6) * rr * 0.9, Math.sin(aa) * rr * Math.cos(b * 0.6));
      e.lookAt(e.position.clone().add(V(-Math.sin(aa), 0, Math.cos(aa)))); e.chomp(0.5 + 0.5 * Math.sin(t * 14 + ph));
    });
    const hs = easeOut(range(t, heroT, heroT + 0.25)); hero.visible = hs > 0; hero.scale.setScalar(Math.max(0.01, hs));
    hero.position.set(0.0, 0.06, 0.26); hero.rotation.set(0, 0.3 * Math.sin(t * 2), 0); hero.chomp(0.5 + 0.5 * Math.sin(t * 10));
    gl.position.copy(hero.position); gl.scale.setScalar(0.25 * hs);
    X.ch.rotation.y = t * 0.3;
    if (t < heroT) { const k = smooth(t / heroT); lookFrom(c, V(0, 0, 0), lerp(1.5, 1.1, k), 0.6 - k * 0.4, 0.25, 34); }
    else { const k = easeOut(range(t, heroT, dur)); lookFrom(c, hero.position, lerp(0.62, 0.5, k), 0.15, 0.12, 34); }
    return { bloom: 1.1 };
  } };
}

// ============ 10: it chops every sugar into two smaller sugars ============
function s_chop({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const mols = []; const R = rng(3);
  for (let i = 0; i < 7; i++) { const m = sucrose(0.06); m.position.set(i * 0.75, (R() - 0.5) * 0.25, -i * 0.15 - (R()) * 0.2); m.rotation.set((R() - 0.5) * 0.4, (R() - 0.5) * 0.5, (R() - 0.5) * 0.4); scene.add(m); mols.push(m); }
  const en = enzyme(0.08); scene.add(en);
  const pops = mols.map((m, i) => { const s = sparks(30, { speed: 0.8, spread: 1, gravity: 0, life: 0.35, color: [0.4, 1, 0.6], size: 0.05, seed: 30 + i }); scene.add(s); return s; });
  const dur = D(10), first = W('chops@l11', 10, 0.2) + 0.05;
  const gap = Math.max(0.28, (dur - first - 0.4) / 6);
  const hitT = mols.map((_, i) => i === 0 ? first : first + 0.35 + i * gap * 0.8);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    let cur = 0;
    mols.forEach((m, i) => {
      const k = easeOut(range(t, hitT[i], hitT[i] + 0.35)); m.split(k); m.rotation.y += 0; if (t >= hitT[i] - 0.25) cur = i;
      pops[i].position.copy(m.position); pops[i].update(t - hitT[i]);
    });
    const tgt = mols[cur].position;
    const ph = (t - (hitT[cur] - 0.25)) / 0.25;
    en.position.set(tgt.x, tgt.y + 0.05 + 0.08 * clamp(1 - ph), tgt.z + 0.08);
    en.rotation.set(0.3, 0, 0); en.chomp(t < hitT[cur] ? 1 : clamp(1 - (t - hitT[cur]) * 6) * 0 + 0.5 + 0.5 * Math.sin(t * 16) * (t > hitT[cur] + 0.15 ? 1 : 0));
    const fx = lerp(mols[0].position.x, mols[cur].position.x, 1);
    const camX = lerp(c.position.x || fx, fx, 0.0);
    place(c, [fx + 0.15, tgt.y + 0.15, tgt.z + lerp(0.75, 0.95, range(t, 0, dur))], [fx, tgt.y, tgt.z]);
    void camX;
    return { bloom: 1.2 };
  } };
}

// ============ 11: dissolves in the cherry juice -> paste turns to syrup ============
function s_melt({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const h = cherryHalf(0.3, 'paste'); h.position.set(0, 0, 0); scene.add(h);
  const md = h.userData.midDisc.material;
  const white = new THREE.Color(FONDANT), red = new THREE.Color(SYRUP);
  const bub = bubbles(40, { area: 0.35, rise: 0.4, size: 0.012, color: 0xff6a7a, seed: 4, y0: -0.2 }); bub.position.z = 0.01; scene.add(bub);
  const juice = droplets(24, { speed: 0.12, spread: 1, gravity: 0, size: 0.01, seed: 7, dir: V(0, 0, 1) }); scene.add(juice);
  const dur = D(11), turn = W('turning@l12', 11, 0.55);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const u = smooth(range(t, 0.7, turn + 0.5));
    md.color.copy(white).lerp(red, u); md.roughness = lerp(0.55, 0.04, u); md.clearcoat = u; md.sheen = 1 - u;
    md.emissive = md.emissive || new THREE.Color(); md.emissive.set(0x7a0010); md.emissiveIntensity = u * 0.45;
    h.userData.midDisc.scale.setScalar(1 + 0.015 * Math.sin(t * 8) * u);
    bub.visible = u > 0.2; bub.update(t);
    juice.position.set(0, 0, 0.02); juice.update(range(t, 0, dur) * 1.2 + 0.1);
    h.rotation.y = Math.sin(t * 0.8) * 0.15;
    const k = smooth(t / dur);
    place(c, [lerp(0.6, 0.35, k), lerp(0.4, 0.25, k), lerp(1.45, 1.2, k)], [0, -0.02, 0]);
    return { bloom: 0.6 + u * 0.4 };
  } };
}

// ============ 12: about two weeks ============
function s_calendar({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); PINK(scene);
  const cal = calendar(); cal.position.set(-0.05, 1.0, -0.3); scene.add(cal);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshStandardMaterial({ color: 0xffe2ea, roughness: 0.9 })); wall.position.set(0, 1.2, -0.35); wall.receiveShadow = true; scene.add(wall);
  const bx = candyBox(3, 2, 0.15); bx.position.set(0.25, 0.62, 0.05); bx.update(0); scene.add(bx);
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.04, 0.6), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 })); shelf.position.set(0, 0.6, -0.05); shelf.receiveShadow = true; scene.add(shelf);
  const dur = D(12);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    cal.flip(1 + 13 * easeIn(range(t, 0.05, dur - 0.35)));
    const k = smooth(t / dur);
    place(c, [lerp(0.35, 0.15, k), lerp(0.95, 0.9, k), lerp(1.6, 1.25, k)], [0, 0.88, -0.2]);
    addShake(c, t, 0.8, 9);
    return {};
  } };
}

// ============ 13: nobody poured it in: girl grins with the cut cherry ============
function s_grin({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); PINK(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const half = cherryHalf(0.024, 'syrup'); scene.add(half);
  const dur = D(13);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.02, 0.1 * Math.sin(t * 1.5), 0], head: [0, 0, 0.06 * Math.sin(t * 2)] });
    g.setHand('r', 'open'); g.setHand('l', 'open');
    const mp = g.mouthPos();
    holdAt(g, 'r', mp.clone().add(V(0.03, -0.1, 0.14)));
    half.position.copy(g.j.rWr.localToWorld(V(0, -0.06, 0)).add(V(0, 0.034, 0))); half.rotation.set(-0.1, -0.2, 0); half.scale.setScalar(1.25);
    g.setFace({ smile: 1, wide: 0.15, brow: 0.5, look: [0, 0.0], blink: blinkAt(t, [0.9, 2.4]) });
    const hp = g.headPos(), k = smooth(t / dur), mid = dur * 0.45;
    if (t < mid) place(c, [lerp(-0.2, -0.05, k), hp.y - 0.12, hp.z + lerp(1.15, 0.95, k)], [hp.x + 0.07, hp.y - 0.14, hp.z]);
    else { const k2 = easeOut(range(t, mid, dur)); place(c, [hp.x + lerp(0.2, 0.16, k2), hp.y - 0.08, hp.z + lerp(0.86, 0.78, k2)], [hp.x + 0.05, hp.y - 0.09, hp.z]); }
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

const FN = [s_bite, s_gush, s_nohole, s_fly, s_belt, s_wrap, s_knock, s_enrobe, s_box, s_enzyme, s_chop, s_melt, s_calendar, s_grin];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 13: [D(13) * 0.45], 2: [W('so@l3', 2, 0.5)], 4: [W('belt@l5', 4, 0.6) - 0.15], 5: [W('white@l6', 5, 0.55) - 0.1], 9: [W('worker@l10', 9, 0.45) - 0.1] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
