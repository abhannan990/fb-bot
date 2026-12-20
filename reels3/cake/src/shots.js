// "How Do They Get the Cream Inside a Snack Cake?" — three.js reel (cast + bakery line + x-ray cream), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { conveyor, droplets, nozzle } from './cherryprops.js';
import { snackCake, xrayCake, tray, batterBlob, oven, injector, cellMacro, wrapper, cardBox, creamMat, steelM } from './cakeprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('seam@l2', 1, 0.3), BEATS[2][0] - 0.05, 'NO HOLE?!', 76],
  [A('baked@l4', 3, 0.3), BEATS[4][0] - 0.05, 'OVEN', 90],
  [A('upside@l5', 4, 0.6), BEATS[5][0] - 0.05, 'FLIP!', 90],
  [A('three@l6', 5, 0.3), BEATS[6][0] - 0.05, '3 NEEDLES', 76],
  [A('air@l8', 7, 0.4), BEATS[8][0] - 0.05, 'AIR POCKETS', 64],
  [A('thousands@l10', 9, 0.2), BEATS[10][0] - 0.05, '1000s / HOUR', 64],
  [A('three@l12', 11, 0.2), A('that\'s@l12', 11, 0.6) - 0.05, '3 DOTS', 90],
];
export const GIRL = { kind: 'girl', skin: SKIN.light, hair: 0xe0a040, hairStyle: 'bob', shirt: 0x7a4bff, trim: 0xffffff, pants: 0x2a3550, shoes: 0xffffff, eyes: 0x3d6db5 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
const MINT = s => skyCols(s, 0x0f8a7a, 0x2fc4a8, 0xa8f0dc, 0xd8fbef);      // snack studio
const FACT = s => skyCols(s, 0x2a6fd0, 0x5aa6ee, 0xcfe8ff, 0xe8eef4);
const DEEP = s => skyCols(s, 0x03081a, 0x08204a, 0x0e3f70, 0x041020);
const WARM = s => skyCols(s, 0x8a2a06, 0xd8641a, 0xffc070, 0xffe0b0);
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.4 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }
function pedestal(scene, r = 0.22, h = 0.4) { const p = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.05, h, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3, clearcoat: 0.5 })); p.position.y = h / 2; p.castShadow = p.receiveShadow = true; scene.add(p); return p; }
function magnifier() {
  const lens = new THREE.Group(); lens.scale.setScalar(0.55);
  lens.add(new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.012, 16, 48), new THREE.MeshPhysicalMaterial({ color: 0x222831, metalness: 0.6, roughness: 0.3 })));
  lens.add(new THREE.Mesh(new THREE.CircleGeometry(0.09, 48), new THREE.MeshPhysicalMaterial({ color: 0xdff6ff, roughness: 0, transparent: true, opacity: 0.18 })));
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.014, 0.16, 16), new THREE.MeshStandardMaterial({ color: 0x2b2b2b })); h.position.set(0.1, -0.1, 0); h.rotation.z = Math.PI / 4; lens.add(h);
  return lens;
}
const creamDrops = (n, o) => { const d = droplets(n, o); d.material = creamMat(); return d; };
// kid arm lengths
function holdAt(p, side, tgt, pole) {
  const hp = p.headPos();
  ikArm(p, side, tgt, pole || hp.clone().add(V(side === 'r' ? -0.5 : 0.5, -0.6, 0)), V(0, 1, 0.3), 0.3 * 0.72, 0.335 * 0.72);
}
function factory(scene) { FACT(scene); floor(scene, 0xe3e9f0); const b = conveyor(8, 0.5, '#16a37f'); b.position.set(0, 0.92, 0); scene.add(b); return b; }
const BELT = 0.94;   // belt top
// place() with the camera pulled back f times from the target (keeps the same angle)
function placeF(f, c, pos, tgt) { const P = V(...pos), T = V(...tgt); place(c, T.clone().add(P.sub(T).multiplyScalar(f)).toArray(), tgt); }

// ============ 0: girl bites a snack cake -> cream squirts ============
function s_bite({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); MINT(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const ck = snackCake(1.4, 2); scene.add(ck);
  const drops = creamDrops(30, { speed: 0.8, spread: 0.5, gravity: -3, size: 0.0045, seed: 3, dir: V(0.3, 0.4, 1) }); scene.add(drops);
  const blobOut = new THREE.Mesh(new THREE.SphereGeometry(0.012, 24, 16), creamMat()); scene.add(blobOut);
  const c = cam(30);
  const bite = W('bite@l1', 0, 0.3) + 0.15, dur = D(0);
  return { scene, camera: c, update(t) {
    const shock = range(t, bite + 0.08, bite + 0.25);
    relax(g, t, { neck: [0.05 - shock * 0.12, 0, 0], head: [shock * -0.15, 0, 0], spine: [-shock * 0.05, 0, 0] });
    g.setHand('r', 'hold'); g.setHand('l', 'open');
    const mp = g.mouthPos();
    const reach = kf(t, [[0, 0], [bite - 0.25, 0.7], [bite, 1], [bite + 0.25, 0.6]]);
    const tgt = mp.clone().add(V(-0.02, -0.05 - 0.06 * (1 - reach), 0.05 + 0.1 * (1 - reach)));
    holdAt(g, 'r', tgt);
    const hpos = g.j.rWr.localToWorld(V(0, -0.06, 0));
    ck.position.copy(hpos).add(V(0.035, 0.0, 0)); ck.rotation.set(0, 0.25, 0.15);
    const tip = ck.localToWorld(V(-ck.L / 2 - ck.r, ck.r * 0.7, 0));
    blobOut.position.copy(tip); blobOut.scale.setScalar(easeOut(range(t, bite, bite + 0.4)) * 1.2 + 0.001);
    drops.position.copy(tip); drops.update(t - bite);
    g.setFace({ jaw: t < bite ? 0.6 * range(t, bite - 0.35, bite - 0.05) : 0.1, o: shock * 0.6, wide: shock, brow: shock * 0.9, look: [0, 0.1], blink: blinkAt(t, [0.4]) });
    const hp = g.headPos(), k = easeOut(t / dur);
    placeF(1.45, c, [lerp(0.25, 0.1, k), hp.y - lerp(0.1, 0.07, k), hp.z + lerp(0.95, 0.7, k)], [hp.x, hp.y - 0.09, hp.z]);
    if (t > bite) addShake(c, t, 3 * (1 - range(t, bite, bite + 0.5)), 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: no cut, no seam -> magnifier, then x-ray shows cream inside ============
function s_noseam({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); MINT(scene);
  pedestal(scene, 0.25, 0.4);
  const ck = snackCake(5, 3); ck.position.set(0, 0.4, 0); scene.add(ck);
  const xr = xrayCake(5); xr.position.copy(ck.position); scene.add(xr); xr.fill(1);
  const lens = magnifier(); lens.scale.setScalar(0.6); scene.add(lens);
  const q = glow(0xfff2c0, 0.0); scene.add(q);
  const xcut = W('so@l2', 1, 0.55), dur = D(1);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const x = t >= xcut;
    ck.visible = !x; xr.visible = x;
    ck.rotation.y = t * 0.8; xr.rotation.y = t * 0.8;
    xr.pockets.forEach((b, i) => b.scale.multiplyScalar(1 + 0.03 * Math.sin(t * 6 + i)));
    const a = t * 3.2;
    lens.visible = !x; lens.position.set(Math.sin(a) * 0.14, 0.5 + Math.cos(a * 0.7) * 0.04, 0.22); lens.lookAt(c.position);
    q.position.set(0, 0.47, 0.05); q.scale.setScalar(x ? 0.15 + 0.03 * Math.sin(t * 10) : 0);
    if (!x) { const k = smooth(t / xcut); placeF(1.7, c, [lerp(0.35, 0.15, k), 0.62, lerp(0.95, 0.75, k)], [0, 0.47, 0]); }
    else { const k = easeOut(range(t, xcut, dur)); placeF(1.7, c, [lerp(-0.3, -0.12, k), lerp(0.72, 0.64, k), lerp(0.85, 0.7, k)], [0, 0.46, 0]); }
    return { bloom: x ? 0.45 : 0.35, exposure: x ? 0.9 : 1.0 };
  } };
}

// ============ 2: batter squirted into long metal trays ============
function s_batter({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); const belt = factory(scene);
  const S = 3, tr = tray(6, S); tr.position.set(0, BELT + 0.01, 0); scene.add(tr);
  const blobs = tr.xs.map(x => { const b = batterBlob(S); b.position.set(x, BELT + 0.02, 0); scene.add(b); return b; });
  const noz = tr.xs.map(x => { const n = nozzle(); n.scale.setScalar(0.16); n.position.set(x, BELT + 0.15, 0); scene.add(n); return n; });
  const batM = new THREE.MeshPhysicalMaterial({ color: 0xf7dc9a, roughness: 0.2, clearcoat: 0.7 });
  const streams = tr.xs.map(x => { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, 1, 16), batM); scene.add(s); return s; });
  const bar = new THREE.Mesh(new THREE.BoxGeometry(tr.W + 0.1, 0.05, 0.08), steelM()); bar.position.set(0, BELT + 0.3, 0); scene.add(bar);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    belt.update(0);
    blobs.forEach((b, i) => {
      const t0 = 0.2 + i * 0.12, u = range(t, t0, t0 + 1.0);
      b.set(easeOut(u)); b.scale.x *= 1 + 0.05 * Math.sin(t * 9 + i);
      const on = u > 0 && u < 1; const s = streams[i]; s.visible = on;
      const top = BELT + 0.13, bot = BELT + 0.02 + 0.03 * u; s.scale.y = top - bot; s.position.set(tr.xs[i], (top + bot) / 2, 0);
    });
    const k = smooth(t / D(2)), cut2 = D(2) * 0.5;
    if (t < cut2) placeF(2.0, c, [lerp(0.55, 0.2, k), lerp(BELT + 0.4, BELT + 0.3, k), lerp(0.75, 0.55, k)], [lerp(0.15, -0.05, k), BELT + 0.07, 0]);
    else { const k2 = smooth(range(t, cut2, D(2))); place(c, [lerp(-0.75, -0.6, k2), BELT + 0.12, lerp(0.35, 0.3, k2)], [0.1, BELT + 0.06, 0]); }   // low angle down the row of filling wells
    return { dof: { focus: c.position.distanceTo(V(0, BELT, 0)), aperture: 0.0018, maxblur: 0.008 } };
  } };
}

// ============ 3: into the oven -> rise + turn golden ============
function s_bake({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); const belt = factory(scene); WARM(scene);
  const S = 3, tr = tray(6, S); scene.add(tr);
  const cakes = tr.xs.map((x, i) => { const ck = snackCake(S, 10 + i); ck.rotation.y = 0; tr.add(ck); ck.position.set(x, 0.002, 0); return ck; });
  const ov = oven(1.4, 0.32, 0.5); ov.position.set(0.9, BELT, 0); scene.add(ov);
  const heat = sparks(40, { speed: 0.12, spread: 1, gravity: 0.15, life: 1.2, color: [1, 0.7, 0.3], size: 0.012, seed: 4, dir: V(0, 1, 0) }); heat.position.set(0.15, BELT + 0.1, 0); scene.add(heat);
  const cut = D(3) * 0.5;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    belt.update(t, 0.25);
    if (t < cut) {          // tray slides toward the glowing oven mouth
      tr.position.set(lerp(-0.1, 0.1, t / cut), BELT + 0.01, 0); cakes.forEach(ck => ck.bake(0));
      placeF(1.6, c, [-0.55, BELT + 0.28, 0.6], [0.25, BELT + 0.1, 0]);
    } else {                // inside: cakes puff up and go golden (orange light)
      const u = easeInOut(range(t, cut, D(3) - 0.15));
      tr.position.set(0.15, BELT + 0.01, 0); cakes.forEach((ck, i) => ck.bake(clamp(u * 1.2 - i * 0.04)));
      ov.visible = false;
      placeF(1.6, c, [lerp(0.05, 0.25, u), BELT + 0.16, 0.38], [0.15, BELT + 0.04, 0]);
    }
    heat.update(t % 1.2);
    ov.light.intensity = 4 + Math.sin(t * 9) * 0.6;
    return { bloom: 0.6, exposure: t < cut ? 1 : 1.05 };
  } };
}

// ============ 4: hot cakes pop out and get flipped upside down ============
function s_flip({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); const belt = factory(scene);
  const S = 3, piv = new THREE.Group(); piv.position.set(0, BELT + 0.12, 0); scene.add(piv);
  const tr = tray(6, S); tr.position.y = -0.11; piv.add(tr);
  const cakes = tr.xs.map((x, i) => { const ck = snackCake(S, 20 + i); ck.bake(1); ck.position.set(x, 0.002, 0); tr.add(ck); return ck; });
  const steam = sparks(50, { speed: 0.15, spread: 1, gravity: 0.2, life: 1.5, color: [1, 1, 1], size: 0.02, seed: 6, dir: V(0, 1, 0) }); steam.position.set(0, BELT + 0.15, 0); scene.add(steam);
  // the same cakes landed on the belt upside down (pale bottoms up) after the tray turns over and lifts away
  const landed = tr.xs.map((x, i) => { const ck = snackCake(S, 20 + i); ck.bake(1); ck.dots.visible = false; ck.rotation.x = Math.PI; scene.add(ck); return [ck, x]; });
  const fl = W('flipped@l5', 4, 0.6) - 0.15;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    belt.update(t, 0.3);
    const u = easeInOut(range(t, fl - 0.2, fl + 0.35));
    piv.rotation.x = -Math.PI * u;
    // cakes drop off the upside-down tray onto the belt, bottoms (pale) facing up
    const drop = easeIn(range(t, fl + 0.3, fl + 0.55));
    const land = t > fl + 0.3;
    cakes.forEach(ck => { ck.visible = !land; });
    landed.forEach(([ck, x], i) => { ck.visible = land; const b = Math.max(0, 1 - drop); ck.position.set(x, BELT + ck.H * 0.95 + 0.01 + b * 0.12, 0); ck.rotation.z = Math.sin(t * 9 + i) * 0.05 * b; });
    piv.position.y = BELT + 0.12 + easeIn(range(t, fl + 0.4, fl + 0.9)) * 0.8;
    steam.update(t % 1.5);
    const k = smooth(t / D(4));
    placeF(1.9, c, [lerp(0.45, 0.3, k), BELT + lerp(0.45, 0.38, k), lerp(0.75, 0.6, k)], [0, BELT + 0.06, 0]);
    if (u > 0.95) addShake(c, t, 1.6 * Math.exp(-(t - fl - 0.35) * 5), 4);
    return {};
  } };
}

// ============ 5: three needles stab into the bottom ============
function s_needles({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); const belt = factory(scene);
  const S = 8, ck = snackCake(S, 31); ck.bake(1); ck.rotation.x = Math.PI; ck.position.set(0, BELT + ck.H * 0.95 + 0.02, 0); scene.add(ck); ck.dots.visible = false;
  const inj = injector(S); scene.add(inj);
  const glint = glow(0xffffff, 0.0); scene.add(glint);
  const stab = W('stab@l6', 5, 0.55);
  const c = cam(34);
  const topY = ck.position.y + 0.004;
  return { scene, camera: c, update(t) {
    belt.update(0);
    const d = easeIn(range(t, stab - 0.3, stab));
    inj.position.set(0, topY + lerp(0.18, -0.02 * S * 0.5 + 0.004, d), 0);
    glint.position.copy(inj.needles[1].getWorldPosition(V())).add(V(0, -0.15, 0.05)); glint.scale.setScalar(t < stab ? 0.1 + 0.05 * Math.sin(t * 20) : 0);
    const k = smooth(t / D(5));
    placeF(2.3, c, [lerp(0.25, 0.12, k), topY + lerp(0.22, 0.14, k), lerp(0.85, 0.65, k)], [0, topY + 0.07, 0]);
    if (t > stab) addShake(c, t, 2.5 * Math.exp(-(t - stab) * 6), 5);
    return { dof: { focus: c.position.distanceTo(V(0, topY, 0)), aperture: 0.0015, maxblur: 0.007 } };
  } };
}

// ============ 6: x-ray: cream pumped in at all three needles ============
function s_xfill({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const S = 8, xr = xrayCake(S); xr.rotation.x = Math.PI; xr.position.set(0, 0.5 + xr.r * 1.3, 0); scene.add(xr);
  const inj = injector(S); inj.position.set(0, xr.position.y + 0.004 - 0.02 * S * 0.5 + 0.004, 0); scene.add(inj);
  inj.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.55; } });
  const glows = xr.pockets.map(() => { const g = glow(0xfff0c0, 0.0); scene.add(g); return g; });
  const go = W('pump@l7', 6, 0.25);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const k1 = easeInOut(range(t, go, D(6) - 0.2));
    xr.fill(k1);
    xr.pockets.forEach((b, i) => { b.scale.x *= 1 + 0.04 * Math.sin(t * 8 + i); glows[i].position.copy(b.getWorldPosition(V())).add(V(0, 0, 0.1)); glows[i].scale.setScalar(k1 > 0 ? 0.12 + 0.04 * Math.sin(t * 9 + i) : 0); });
    const k = smooth(t / D(6));
    placeF(1.5, c, [lerp(-0.35, 0.3, k), lerp(0.62, 0.56, k), lerp(0.85, 0.85, k)], [0, xr.position.y - 0.04, 0]);
    return { bloom: 0.9 };
  } };
}

// ============ 7: macro: cream pushes the sponge's air pockets aside ============
function s_cells({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); WARM(scene);
  const m = cellMacro(5); m.position.set(0, 1, 0); scene.add(m);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    m.set(easeOut(range(t, 0.1, D(7) - 0.2)), t);
    const k = smooth(t / D(7));
    place(c, [lerp(0.15, -0.1, k), 1 + lerp(0.05, -0.03, k), lerp(2.4, 1.9, k)], [0, 1, 0]);
    return { bloom: 0.3 };
  } };
}

// ============ 8: needles pull out -> tiny holes ============
function s_out({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); const belt = factory(scene);
  const S = 8, ck = snackCake(S, 31); ck.bake(1); ck.rotation.x = Math.PI; ck.position.set(0, BELT + ck.H * 0.95 + 0.02, 0); scene.add(ck);
  const inj = injector(S); scene.add(inj);
  const out = W('pull@l9', 8, 0.25);
  const topY = ck.position.y + 0.004;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    belt.update(0);
    const u = easeOut(range(t, out - 0.05, out + 0.25));
    inj.position.set(0, topY + lerp(-0.02 * S * 0.5 + 0.004, 0.3, u), 0);
    ck.dots.visible = u > 0.2; ck.dots.children.forEach(d => d.scale.setScalar(1 + 0.25 * Math.sin(t * 8)));
    const k = smooth(range(t, out + 0.1, D(8)));
    placeF(2.0, c, [lerp(0.2, 0.05, k), topY + lerp(0.3, 0.26, k), lerp(0.55, 0.2, k)], [0, topY, 0]);
    return { dof: { focus: c.position.distanceTo(V(0, topY, 0)), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 9: thousands an hour wrapped and boxed ============
function s_wrap({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); const belt = factory(scene);
  const S = 3, N = 9, items = [];
  for (let i = 0; i < N; i++) { const ck = snackCake(S, 40 + i); ck.bake(1); const w = wrapper(S); const g = new THREE.Group(); g.add(ck, w); scene.add(g); items.push([g, w]); }
  const hood = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.25, 0.55), new THREE.MeshPhysicalMaterial({ color: 0xffc21a, roughness: 0.35, clearcoat: 0.5 })); hood.position.set(-0.75, BELT + 0.2, 0); scene.add(hood);
  const box = cardBox(0.5, 0.18, 0.32); box.position.set(1.05, 0, 0.02); box.scale.setScalar(1); box.position.y = BELT - 0.2; scene.add(box);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    belt.update(t, 0.8);
    items.forEach(([g, w], i) => {
      const x = ((t * 0.55 + i * 0.22) % (N * 0.22)) - 1.0;
      g.position.set(x, BELT + 0.005, 0); w.visible = x > -0.1;
    });
    const k = smooth(t / D(9));
    placeF(1.7, c, [lerp(-0.6, -0.4, k), BELT + lerp(0.5, 0.42, k), lerp(1.05, 0.9, k)], [lerp(0.05, 0.2, k), BELT + 0.05, 0]);
    addShake(c, t, 1.0, 8);
    return { exposure: 0.85, bloom: 0.15, dof: { focus: 1.0, aperture: 0.0012, maxblur: 0.006 } };
  } };
}

// ============ 10: girl flips her cake over ============
function s_flipcake({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); MINT(scene);
  const g = makePerson(GIRL); scene.add(g.root);
  const ck = snackCake(1.4, 2); ck.bake(1); scene.add(ck);
  const fl = W('flip@l11', 10, 0.6) - 0.1;
  const c = cam(30);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.25, 0, 0] });
    g.setHand('r', 'hold'); g.setHand('l', 'open');
    const mp = g.mouthPos();
    holdAt(g, 'r', mp.clone().add(V(0.02, -0.16, 0.2)));
    const hpos = g.j.rWr.localToWorld(V(0, -0.06, 0));
    ck.position.copy(hpos).add(V(0.03, 0.01, 0)); ck.rotation.set(-Math.PI * easeInOut(range(t, fl, fl + 0.4)), 0.3, 0);
    const cur = range(t, fl + 0.3, fl + 0.6);
    g.setFace({ smile: 0.4 - cur * 0.3, brow: cur * 0.8, wide: cur * 0.6, look: [0, -0.7], blink: blinkAt(t, [0.35]) });
    const hp = g.headPos(), k = smooth(t / D(10));
    place(c, [lerp(-0.3, -0.12, k), hp.y - 0.1, hp.z + lerp(1.0, 0.85, k)], [hp.x, hp.y - 0.15, hp.z]);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

// ============ 11: macro on the 3 dots -> girl's face ============
function s_dots({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 }); MINT(scene);
  const ped = pedestal(scene, 0.25, 0.4);
  const ck = snackCake(5, 2); ck.bake(1); ck.rotation.x = Math.PI; ck.position.set(0, 0.4 + ck.H * 0.95 + 0.004, 0); scene.add(ck);
  const rings = ck.dots.children.map(() => { const r = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.0035, 12, 48), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); r.rotation.x = -Math.PI / 2; scene.add(r); return r; });
  const g = makePerson(GIRL); g.root.position.set(0, 0, -1.2); scene.add(g.root);
  const three = W('three@l12', 11, 0.12);
  const cut = W("that's@l12", 11, 0.55);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    ck.rotation.y = Math.sin(t * 0.8) * 0.1;
    ck.updateMatrixWorld(true);
    ck.dots.children.forEach((d, i) => { const p = d.getWorldPosition(V()); const on = easeOut(range(t, three + i * 0.25, three + i * 0.25 + 0.2)); rings[i].position.set(p.x, p.y + 0.002, p.z); rings[i].scale.setScalar(Math.max(0.001, on * (1 + 0.15 * Math.sin(t * 8 + i)))); });
    const u = t - cut;   // after the cut: stunned -> slow grin -> laugh, head tilts and nods
    const stun = clamp(1 - range(u, 0.6, 1.1)), grin = range(u, 0.7, 1.2), laugh = u > 1.3 ? 0.5 + 0.5 * Math.sin(u * 14) : 0;
    relax(g, t, { neck: [0.1 - grin * 0.08 + laugh * 0.04, Math.sin(t * 1.3) * 0.08, grin * 0.12] });
    g.setFace({ wide: stun * 0.9, o: stun * 0.5 + laugh * 0.3, brow: 0.9 * stun + 0.4 * grin, smile: grin * (0.9 + laugh * 0.2), jaw: laugh * 0.15,
      look: [Math.sin(t * 2) * 0.1, -0.3 * stun], blink: blinkAt(t, [cut + 0.55, cut + 1.6]) });
    const top = ck.position.y + 0.004;
    if (t < cut) { const k = smooth(t / cut); placeF(2.4, c, [lerp(0.1, 0.03, k), top + lerp(0.34, 0.28, k), lerp(0.3, 0.18, k)], [0, top, 0]); g.root.visible = false; }
    else { g.root.visible = true; ck.visible = false; ped.visible = false; rings.forEach(r_ => r_.visible = false); const hp = g.headPos(), k = smooth(range(t, cut, D(11))); place(c, [hp.x + lerp(0.15, 0.05, k), hp.y - 0.1, hp.z + lerp(1.0, 0.85, k)], [hp.x, hp.y - 0.12, hp.z]); }
    return { bloom: 0.5, dof: t < cut ? { focus: c.position.distanceTo(V(0, top, 0)), aperture: 0.001, maxblur: 0.006 } : null };
  } };
}

const FN = [s_bite, s_noseam, s_batter, s_bake, s_flip, s_needles, s_xfill, s_cells, s_out, s_wrap, s_flipcake, s_dots];
export const INCUTS = { 2: [D(2) * 0.5], 3: [D(3) * 0.5], 11: [W("that's@l12", 11, 0.55)] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
