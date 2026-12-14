// "Why Did Bomber Gunners Fly Curled Up Inside a Glass Ball?" — Military reel on the three.js pipeline (gum template)
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { bomber, fighter, cloud, cloudCarpet, runway, flightHelmet, collar, ballTurret, parachutePack, redX, frostTexture, puffs, ALU } from './ballprops.js';
import { glow, toXray, tubeAlong } from './gumprops.js';
import { sparks, streak } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD, VO_END } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.5, DURATION - 0.01, DURATION, DURATION + 1]];
const W = (w, line, fb = 0) => WORD[`${w}@l${line}`] ?? fb;      // absolute word time
const at = (w, line, beat) => W(w, line, BEATS[beat][0] + 0.5) - BEATS[beat][0];  // -> local shot time
// [t0, t1, text, size]
export const LABELS = [
  [W('nineteen', 2), W('a', 2, 3.6), '1944', 84],
  [W('seven', 2), BEATS[1][1], '7 KM UP', 76],
  [W('below', 3), BEATS[2][1], 'BLIND SPOT', 66],
  [W('ball', 4), BEATS[3][1], 'BALL TURRET', 62],
  [W('four', 5), BEATS[4][1], '4 FEET WIDE', 64],
  [W('smallest', 6), W('squeezed', 6, 15), 'SMALLEST MAN', 60],
  [W('parachute', 7), W('he', 7, 18.6), 'NO PARACHUTE', 60],
  [W('forty', 8), W('only', 8, 22), '-40°C', 84],
  [W('electric', 8), BEATS[7][1], 'HEATED SUIT', 62],
  [W('ten', 9), BEATS[8][1], '10 HOURS', 76],
  [W('straight', 10), BEATS[9][1], 'GUNS DOWN', 70],
  [W('wheels', 11), W('ball', 11, 31.8), 'WHEELS JAMMED', 56],
];

const GUNNER = { kind: 'man', skin: SKIN.light, hair: 0x4a2c18, eyes: 0x3d6db5, shirt: 0x6b4a2e, trim: 0xe9dcc3, pants: 0x5d6237, shoes: 0x3a2a1a, sleeves: 'long' };
const CREW = [
  { kind: 'man', skin: SKIN.tan, hair: 0x2a1a10, shirt: 0x5c3f28, trim: 0xe9dcc3, pants: 0x4e5530, shoes: 0x2a1a10, sleeves: 'long' },
  { kind: 'man', skin: SKIN.light, hair: 0xc8a060, shirt: 0x6b4a2e, trim: 0xe9dcc3, pants: 0x4e5530, shoes: 0x2a1a10, sleeves: 'long' },
  { kind: 'man', skin: SKIN.brown, hair: 0x111111, shirt: 0x54402c, trim: 0xe9dcc3, pants: 0x4e5530, shoes: 0x2a1a10, sleeves: 'long' },
];

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);

// living face: eye darts (held, then snap), brow twitches, regular blinks, breath in the jaw (no talking)
function live(f, t, seed = 0, k = 1) {
  const step = Math.floor(t * 2.2 + seed), fr = t * 2.2 + seed - step;
  const h = n => (Math.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1;
  const ease = Math.min(1, fr / 0.12);
  const lx = lerp(h(step - 1) * 0.9, h(step) * 0.9, ease), ly = lerp(h(step + 7) * 0.35, h(step + 8) * 0.35, ease);
  const look = f.look || [0, 0];
  const blinkPh = (t + seed * 0.37) % 1.4;
  return { ...f,
    look: [look[0] + lx * k, look[1] + ly * k],
    brow: (f.brow || 0) + 0.25 * k * Math.max(0, Math.sin(t * 3.1 + seed)) ** 3,
    worry: (f.worry || 0) + 0.15 * k * Math.sin(t * 1.7 + seed),
    jaw: (f.jaw || 0) + 0.035 * k * (0.5 + 0.5 * Math.sin(t * 4.4 + seed)),
    blink: Math.max(f.blink || 0, clamp(1 - Math.abs(blinkPh - 0.7) / 0.07)),
  };
}
const breathe = t => Math.sin(t * 2.2) * 0.02;
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
function bigCam(fov = 35) { const c = cam(fov); c.near = 0.05; c.far = 6000; return c; }

// ---------- stages ----------
function skyStage(makeStage, { sunset = false, carpet = true } = {}) {
  const scene = makeStage({ shadowSize: 18, sunDir: sunset ? [-60, 18, -30] : [-30, 60, 40], sun: sunset ? 2.6 : 2.4 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const k = scene.userData.key; k.shadow.camera.far = 200; k.shadow.camera.updateProjectionMatrix();
  const u = scene.userData.sky.material.uniforms;
  if (sunset) {
    u.top.value.set(0x2a3f7a); u.mid.value.set(0xd8708a); u.horizon.value.set(0xffb060); u.floorC.value.set(0xff9a50);
    k.color.set(0xffb070);
    scene.fog = new THREE.Fog(0xffa868, 300, 3500);
  } else {
    u.top.value.set(0x0f7cc4); u.mid.value.set(0x3fb0ea); u.horizon.value.set(0xbfeafb); u.floorC.value.set(0xd8f2fc);
    scene.fog = new THREE.Fog(0xc6ecfb, 400, 4000);
  }
  if (carpet) { const cc = cloudCarpet(); if (sunset) cc.material.color.set(0xffc49a); scene.add(cc); }
  return scene;
}
// clouds drifting backwards past a plane that flies +z (plane stays still, world moves)
function flyClouds(scene, { n = 14, seed = 5, x = [-120, 120], y = [-70, -12], z = [-400, 400], size = [10, 22], tint = null } = {}) {
  const r = rng(seed), list = [];
  for (let i = 0; i < n; i++) {
    const c = cloud(seed * 13 + i, lerp(size[0], size[1], r()));
    if (tint) c.children.forEach(m => { m.material = m.material.clone(); m.material.color.set(tint); m.material.emissive.set(tint).multiplyScalar(0.4); });
    const p = [lerp(x[0], x[1], r()), lerp(y[0], y[1], r()), lerp(z[0], z[1], r())];
    if (Math.abs(p[0]) < 25 && p[1] > -25) p[0] += p[0] < 0 ? -30 : 30;   // keep the plane's own space clear
    c.position.set(...p); scene.add(c); list.push([c, p]);
  }
  const span = z[1] - z[0];
  return (t, v = 70) => list.forEach(([c, p]) => { c.position.z = z[0] + (((p[2] - z[0] - t * v) % span) + span) % span; });
}

// ---------- gunner in the ball ----------
const CURL = { drop: -0.95, spine: [0.45, 0, 0], chest: [0.25, 0, 0], neck: [-0.35, 0, 0], head: [-0.25, 0, 0], lHip: [-2.35, 0, 0.35], rHip: [-2.35, 0, -0.35], lKn: [2.5, 0, 0], rKn: [2.5, 0, 0], lSh: [-1.2, 0, 0.2], rSh: [-1.2, 0, -0.2], lEl: [-1.0, 0, 0], rEl: [-1.0, 0, 0] };
function gunner(opts = {}) {
  const p = makePerson({ ...GUNNER, ...opts });
  flightHelmet(p); collar(p);
  p.setHand('l', 'fist'); p.setHand('r', 'fist');
  return p;
}
function curl(p, t, extra = {}) {
  const o = { ...RELAX, ...CURL, ...extra };
  o.chest = [(o.chest[0] || 0) + breathe(t), o.chest[1], o.chest[2]];
  p.setPose(o);
}
function turretWithGunner() {
  const T = ballTurret();
  const p = gunner(); p.root.scale.setScalar(0.8); p.root.position.set(0, -0.22, -0.36); T.seat.add(p.root);
  curl(p, 0); p.setFace({});
  return { T, p };
}
function gunsFire(T, scene, n = 2) {
  const fl = T.guns.map(g => { const s = glow(0xffc060, 0.5); g.muzzle.add(s); return s; });
  const tr = []; for (let i = 0; i < 8; i++) { const s = streak(0xffd890); scene.add(s); tr.push(s); }
  const a = V(), b = V();
  return (t, on) => {
    fl.forEach((s, i) => { const f = on ? Math.max(0, Math.sin(t * 60 + i * 2)) : 0; s.scale.setScalar(0.2 + f * 0.6); s.material.opacity = f; });
    tr.forEach((s, i) => {
      const g = T.guns[i % 2]; const ph = ((t * 6 + i / 4) % 1);
      g.muzzle.getWorldPosition(a); g.muzzle.localToWorld(b.set(0, 0, 1)); const d = b.sub(a).normalize();
      const p0 = a.clone().addScaledVector(d, ph * 120), p1 = a.clone().addScaledVector(d, ph * 120 + 6);
      s.set(p0, p1, 0.05, on ? 0.9 : 0);
    });
  };
}

// ============ 0: hook - man curled in a glass ball under a bomber ============
function s_hook({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const { T, p } = turretWithGunner(); b.turret.root.visible = false; b.turret.root.parent.add(T.root); T.root.position.copy(b.turret.root.position);
  const fly = flyClouds(scene, { seed: 3 });
  const c = bigCam(30);
  const rev = 1.55;
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    b.position.y = Math.sin(t * 0.8) * 0.15; b.rotation.z = Math.sin(t * 0.6) * 0.02;
    T.yaw.rotation.y = 0.35 + Math.sin(t * 1.1) * 0.35; T.pitch.rotation.x = 0.15 + Math.sin(t * 0.9) * 0.08;
    curl(p, t, { neck: [-0.35, Math.sin(t * 2.5) * 0.25, 0] });
    p.setFace({ brow: 0.4, worry: 0.6, look: [Math.sin(t * 2.5) * 0.6, 0.1], blink: blinkAt(t, [0.9, 2.4]) });
    b.updateMatrixWorld(true);
    const tp = T.pitch.localToWorld(V(0, 0.05, 0.1));
    if (t < rev) {
      // close: through the glass at his face, slow push
      const k = easeOut(t / rev);
      const eye = T.pitch.localToWorld(V(0.18 - k * 0.08, 0.12, lerp(2.0, 1.35, k)));
      c.position.copy(eye); c.up.set(0, 1, 0); c.lookAt(tp); c.fov = 30;
      addShake(c, t, 1.2, 1);
      return { dof: { focus: c.position.distanceTo(tp), aperture: 0.0015, maxblur: 0.008 } };
    }
    // reveal: fast pull back to the whole bomber, ball tiny under the belly
    const k = easeOut(range(t, rev, BEATS[0][1] - BEATS[0][0]));
    const tgt = tp.clone().lerp(V(0, -0.5, 0), k);
    lookFrom(c, tgt, lerp(3.5, 46, k), lerp(0.9, 0.75, k), lerp(-0.12, -0.2, k), 34);
    addShake(c, t, 1.5, 2);
    return {};
  } };
}

// ============ 1: 1944, B-17 formation, 7 km up ============
function s_1944({ makeStage }) {
  const scene = skyStage(makeStage);
  const planes = [bomber(), bomber(), bomber()];
  const off = [[0, 0, 0], [-34, 6, -30], [30, -5, -42]];
  planes.forEach((p, i) => { p.position.set(...off[i]); scene.add(p); });
  const fly = flyClouds(scene, { seed: 7, n: 18 });
  const c = bigCam(35);
  const cut = at('a', 2, 1);
  return { scene, camera: c, update(t) {
    planes.forEach((p, i) => { p.spin(t + i); p.position.y = off[i][1] + Math.sin(t * 0.7 + i) * 0.3; p.rotation.z = Math.sin(t * 0.5 + i) * 0.02; });
    fly(t, 80);
    if (t < cut) { // high wide from above-front: the formation over the cloud sea
      const k = t / cut;
      place(c, [lerp(-40, -32, k), lerp(14, 11, k), lerp(48, 40, k)], [0, -2, -14]); c.fov = 40;
    } else {       // side tracking close on the lead plane
      const k = range(t, cut, BEATS[1][1] - BEATS[1][0]);
      place(c, [lerp(30, 26, k), lerp(-1, 1.5, k), lerp(12, 4, k)], [0, 0, lerp(2, -2, k)]); c.fov = 38;
    }
    addShake(c, t, 2, 4);
    return {};
  } };
}

// ============ 2: fighters climb from below, into the blind spot ============
function s_below({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber({ turret: false }); scene.add(b);
  const fly = flyClouds(scene, { seed: 11 });
  const F = [fighter(1), fighter(2)]; F.forEach(f => scene.add(f));
  // red "blind spot" cone under the belly
  const coneM = new THREE.MeshBasicMaterial({ color: 0xff1010, blending: THREE.AdditiveBlending, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide, toneMapped: false });
  const cone = new THREE.Mesh(new THREE.ConeGeometry(16, 40, 48, 1, true), coneM); cone.position.set(0, -21.5, -1); scene.add(cone);
  const wg = makePerson(CREW[0]); flightHelmet(wg); wg.root.position.set(0, -0.22, 5.55); scene.add(wg.root);
  const c = bigCam(40);
  const blind = W('below', 3, 7.4) - BEATS[2][0], cut = at('nobody', 3, 2);
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    // fighters climb from far below-behind to just under the belly
    F.forEach((f, i) => {
      const u = clamp(t / 2.6 + i * 0.08);
      const s = V(-14 + i * 26, -120, -160 + i * 20), e = V(-4 + i * 7, -9, -3 + i * 2);
      const pos = s.clone().lerp(e, easeOut(u));
      f.position.copy(pos); f.lookAt(pos.clone().add(e.clone().sub(s).normalize().lerp(V(0, 0.2, 1), easeIn(u)))); f.rotateZ(Math.sin(t * 2 + i) * 0.2);
      f.prop.spin(t);
    });
    coneM.opacity = 0.5 * range(t, blind - 0.1, blind + 0.2) * (0.8 + 0.2 * Math.sin(t * 10));
    wg.setPose({ ...RELAX, neck: [0, Math.sin(t * 3) * 0.6, 0], rSh: [-1.3, 0, -0.2], rEl: [-0.6, 0, 0] });
    wg.setFace(live({ brow: 0.5, worry: 0.6, look: [Math.sin(t * 3) * 0.8, 0], blink: blinkAt(t, [2.4]) }, t, 8));
    if (t < cut) { // from below, looking up at the belly: nobody watches here
      const k = t / cut;
      place(c, [lerp(16, 10, k), lerp(-42, -36, k), lerp(-40, -30, k)], [0, -4, 0]); c.fov = 46;
      return {};
    }
    // in-shot cut: top gunner in his glass dome looks around, can't see below
    const hp = wg.headPos(), k = range(t, cut, BEATS[2][1] - BEATS[2][0]);
    place(c, [hp.x + 1.3, hp.y + 0.35, hp.z + lerp(1.6, 1.3, k)], [hp.x, hp.y - 0.05, hp.z]); c.fov = 30;
    addShake(c, t, 1.5, 6);
    return { dof: { focus: 1.6, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 3: engineers hang a steel + glass ball under the belly ============
function s_hang({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const T = b.turret; const home = T.root.position.clone();
  const ring = glow(0x7fe8ff, 3.5); scene.add(ring);
  const fly = flyClouds(scene, { seed: 17 });
  const c = bigCam(32);
  const hung = at('hung', 4, 3), belly = at('belly', 4, 3);
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    const u = easeOut(range(t, hung - 0.3, hung + 0.6));
    T.root.position.copy(home).add(V(0, (1 - u) * 1.5, 0));
    T.root.scale.setScalar(lerp(0.3, 1, u) + 0.08 * Math.sin(range(t, hung + 0.4, hung + 0.9) * Math.PI));
    T.yaw.rotation.y = t * 0.8; T.pitch.rotation.x = 0.2;
    b.updateMatrixWorld(true);
    const wp = T.root.getWorldPosition(V());
    ring.position.copy(wp); ring.material.opacity = 0.9 * range(t, hung - 0.2, hung + 0.3) * (1 - range(t, belly, belly + 0.8));
    const k = smooth(t / (BEATS[3][1] - BEATS[3][0]));
    lookFrom(c, wp.clone().add(V(0, 0.6, 0)), lerp(14, 6.5, k), lerp(1.9, 2.5, k), lerp(-0.22, -0.12, k), 34);
    addShake(c, t, 1.2, 8);
    return { bloom: 0.8 };
  } };
}

// ============ 4: only four feet wide ============
function s_four({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const T = b.turret;
  const fly = flyClouds(scene, { seed: 19 });
  const yel = new THREE.MeshBasicMaterial({ color: 0xffe11a, toneMapped: false });
  const bar = new THREE.Mesh(new THREE.BoxGeometry(1, 0.035, 0.035), yel); scene.add(bar);
  const ends = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.25, 0.035), yel); scene.add(m); return m; });
  const c = bigCam(30);
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    T.yaw.rotation.y = 0; T.pitch.rotation.x = 0.1;
    b.updateMatrixWorld(true);
    const wp = T.pitch.getWorldPosition(V());
    const u = easeOut(range(t, 0.15, 0.55));
    const R = T.R + 0.08;
    bar.scale.x = 2 * R * u; bar.position.copy(wp).add(V(0, -T.R - 0.12, 0));
    ends[0].position.copy(wp).add(V(-R * u, -T.R - 0.12, 0)); ends[1].position.copy(wp).add(V(R * u, -T.R - 0.12, 0));
    ends.forEach(e => { e.visible = u > 0.02; });
    const k = easeOut(t / 1.8);
    place(c, [wp.x + lerp(0.4, 0.1, k), wp.y - lerp(0.6, 0.35, k), wp.z + lerp(4.0, 3.1, k)], [wp.x, wp.y - 0.15, wp.z]); c.fov = 32;
    addShake(c, t, 1.0, 9);
    return {};
  } };
}

// ============ 5: crew lineup -> smallest man squeezes in, knees to chest ============
function s_smallest({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-4, 7, 5] });
  scene.add(runway());
  const big = bomber(); big.position.set(-2, 3.0, 8); big.rotation.y = -0.4; big.gear(1); scene.add(big);
  const crew = [...CREW, CREW[1]].map((o, i) => { const m = makePerson(o); flightHelmet(m); collar(m); m.root.scale.setScalar([1.1, 1.05, 1.0, 0.98][i]); m.root.position.set(-1.6 + i * 0.75, 0, 0); scene.add(m.root); return m; });
  const small = gunner(); small.root.scale.setScalar(0.84); small.root.position.set(1.45, 0, 0.1); scene.add(small.root);
  // x-ray ball for the squeeze
  const X = turretWithGunner(); X.T.root.position.set(40, 1.2, 0); scene.add(X.T.root);
  toXray(X.T.shell, 0x7fe8ff); X.T.glass.visible = false; X.T.yaw.children.slice(0, 3).forEach(o => { o.visible = false; }); X.T.guns.forEach(g => toXray(g, 0x7fe8ff)); X.T.hatchHinge.visible = false;
  const c = cam(34);
  const sm = at('smallest', 6, 5), sq = at('squeezed', 6, 5);
  return { scene, camera: c, update(t) {
    big.spin(t * 0.1);
    crew.forEach((m, i) => {
      const turn = range(t, sm - 0.1 + i * 0.05, sm + 0.25 + i * 0.05);
      m.setPose({ ...RELAX, chest: [breathe(t + i), 0, 0], neck: [0.15 * turn, -0.9 * turn, 0], head: [0.1 * turn, -0.2 * turn, 0] });
      m.setFace({ smile: 0.4 * turn, look: [0.7 * turn, -0.2 * turn], blink: blinkAt(t, [0.6 + i * 0.4]) });
    });
    const st = range(t, sm + 0.2, sm + 0.5);
    small.setPose({ ...RELAX, chest: [breathe(t), 0, 0], neck: [-0.15 * st, 0, 0], lSh: [0.05, 0, 0.14 + 0.3 * st], rSh: [0.05, 0, -0.14 - 0.3 * st] });
    small.setHand('l', 'open'); small.setHand('r', 'open');
    small.setFace(live({ wide: st * 0.7, o: st * 0.3, brow: st * 0.8, worry: 0.4, blink: blinkAt(t, [0.4]) }, t, 1));
    if (t < sq) {
      // dolly down the line, tall to small
      const k = smooth(range(t, 0, sq));
      const hp = (k < 0.6 ? crew[Math.min(3, Math.floor(k / 0.6 * 4))] : small).headPos();
      place(c, [lerp(-1.2, 1.35, k) + 0.1, lerp(1.95, 1.55, k), 2.6], [lerp(-1.2, 1.4, k), lerp(1.8, 1.45, k), 0]); c.fov = 38;
      return { dof: { focus: 1.6, aperture: 0.0015, maxblur: 0.008 } };
    }
    // in-shot cut: x-ray ball, he folds himself in
    scene.children.forEach(o => { if (o !== X.T.root && !o.isLight) o.visible = false; }); scene.background = new THREE.Color(0x041826);
    const u = easeInOut(range(t, sq, sq + 1.1));
    const P = X.p;
    P.setPose({ ...RELAX, drop: -0.95,
      spine: [lerp(0.0, 0.45, u), 0, 0], chest: [lerp(0, 0.25, u) + breathe(t), 0, 0], neck: [lerp(0, -0.35, u), 0, 0], head: [lerp(0, -0.25, u), 0, 0],
      lHip: [lerp(-1.4, -2.35, u), 0, 0.35], rHip: [lerp(-1.4, -2.35, u), 0, -0.35], lKn: [lerp(1.4, 2.5, u), 0, 0], rKn: [lerp(1.4, 2.5, u), 0, 0],
      lSh: [-1.2, 0, 0.2], rSh: [-1.2, 0, -0.2], lEl: [-1.0, 0, 0], rEl: [-1.0, 0, 0] });
    P.root.position.set(0, lerp(0.15, -0.22, u), -0.36);
    P.setFace(live({ brow: 0.6, worry: 0.8, puff: 0.3 * (1 - u), blink: blinkAt(t, [sq + 1.3]) }, t, 2));
    X.T.pitch.rotation.x = 0.1; X.T.yaw.rotation.y = 0;
    const wp = X.T.root.getWorldPosition(V());
    lookFrom(c, wp.clone().add(V(0, -0.05, 0)), lerp(2.6, 2.25, range(t, sq, sq + 1.6)), 1.25, 0.12, 34);
    scene.userData.sky.material.uniforms.top.value.set(0x02101c);
    return { bloom: 1.0 };
  } };
}

// ============ 6: no room for his parachute ============
function fuselageInside(scene) {
  const g = new THREE.Group(); scene.add(g);
  const alu = ALU(); alu.side = THREE.BackSide; alu.color.set(0x9aa6b2); alu.metalness = 0.6; alu.roughness = 0.5;
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.25, 10, 48, 1, true), alu); tube.rotation.x = Math.PI / 2; g.add(tube);
  for (let z = -4.5; z <= 4.5; z += 0.6) { const r = new THREE.Mesh(new THREE.TorusGeometry(1.22, 0.035, 8, 48), new THREE.MeshStandardMaterial({ color: 0x7a8590, metalness: 0.7, roughness: 0.4 })); r.position.z = z; g.add(r); }
  const floor = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.04, 10), new THREE.MeshStandardMaterial({ color: 0x6b5a40, roughness: 0.8 })); floor.position.y = -0.8; g.add(floor);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.5), new THREE.MeshBasicMaterial({ color: 0xbfeafb, toneMapped: false })); win.position.set(1.18, 0.2, 0.5); win.rotation.y = -Math.PI / 2; g.add(win);
  const lamp = new THREE.PointLight(0xfff2e0, 3, 6, 1.5); lamp.position.set(0, 0.8, 0.5); g.add(lamp);
  return g;
}
function s_parachute({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const inside = fuselageInside(scene);
  const pack = parachutePack(); pack.position.set(0.95, 0.15, 0.4); pack.rotation.y = -Math.PI / 2; scene.add(pack);
  const hook = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.01, 8, 16, Math.PI * 1.3), new THREE.MeshStandardMaterial({ color: 0x333333, metalness: 0.8 })); hook.position.set(1.0, 0.33, 0.4); scene.add(hook);
  const X = redX(0.5); X.position.set(0.7, 0.15, 0.4); X.rotation.y = -Math.PI / 2; scene.add(X);
  // the ball sits in the floor: hatch open, gunner's face looking up
  const B = turretWithGunner(); B.T.root.position.set(-0.1, -1.55, -0.6); scene.add(B.T.root);
  B.T.pitch.rotation.x = 0; B.T.hatchHinge.rotation.x = -1.6;
  const c = cam(36);
  const no = at('parachute', 7, 6), left = at('he', 7, 6);
  return { scene, camera: c, update(t) {
    const pop = range(t, no - 0.05, no + 0.12);
    X.scale.setScalar(pop * (1.25 - 0.25 * range(t, no + 0.12, no + 0.25))); X.visible = pop > 0 && t < left;
    pack.rotation.z = Math.sin(t * 7) * 0.03 * (1 - pop);
    curl(B.p, t, { neck: [-0.3, 0, 0], head: [-0.25 - 0.15 * range(t, left, left + 0.4), 0, 0] });
    B.p.setFace(live({ worry: 0.9, brow: 0.6, look: [0.3, 0.6], blink: blinkAt(t, [left + 0.9]) }, t, 3));
    if (t < left) {
      const k = easeOut(t / Math.max(left, 0.1));
      const pp = pack.getWorldPosition(V());
      place(c, [pp.x - lerp(1.5, 1.05, k), pp.y + 0.1, pp.z + lerp(0.6, 0.25, k)], [pp.x, pp.y, pp.z]); c.fov = 36;
      addShake(c, t, 1.2, 10);
      return { dof: { focus: c.position.distanceTo(pp), aperture: 0.002, maxblur: 0.01 } };
    }
    // he looks up at the pack he can't take
    const hp = B.p.headPos(), k = easeOut(range(t, left, BEATS[6][1] - BEATS[6][0]));
    const ey = B.T.pitch.localToWorld(V(0.1, 0.0, lerp(1.5, 1.2, k))); c.position.copy(ey); c.up.set(0, 1, 0); c.lookAt(hp); c.fov = 34;
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 7: forty below -> heated suit ============
function s_cold({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const { T, p } = turretWithGunner(); b.turret.root.visible = false; b.add(T.root); T.root.position.copy(b.turret.root.position);
  const fly = flyClouds(scene, { seed: 23 });
  // frost layer just outside the glass
  const frostG = new THREE.SphereGeometry(T.R + 0.006, 48, 16, 0, Math.PI * 2, 0, 0.62); frostG.rotateX(Math.PI / 2);
  const frostM = new THREE.MeshBasicMaterial({ map: frostTexture(), transparent: true, opacity: 0, depthWrite: false, color: 0xeaf6ff });
  const frost = new THREE.Mesh(frostG, frostM); frost.renderOrder = 6; T.pitch.add(frost);
  const breath = puffs(10, { size: 0.07, life: 1.2, dir: V(0, 0.2, 1), speed: 0.18, opacity: 0.3 }); p.head.head.add(breath); breath.position.set(0, -0.06, 0.12);
  // heating wires (shown in the x-ray cut)
  const wires = new THREE.Group(); scene.add(wires);
  const wireM = new THREE.MeshBasicMaterial({ color: 0xff7a1a, toneMapped: false });
  const c = bigCam(30);
  const cut = at('electric', 8, 7);
  let built = false;
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    T.yaw.rotation.y = 0.5; T.pitch.rotation.x = 0.12;
    curl(p, t, { neck: [-0.35, Math.sin(t * 1.3) * 0.2, 0] });
    const shiver = Math.sin(t * 40) * 0.015;
    p.root.rotation.z = shiver;
    p.setFace(live({ brow: 0.7, worry: 1, jaw: 0.08 + Math.abs(Math.sin(t * 30)) * 0.06, blink: blinkAt(t, [1.1, 2.6]) }, t, 4));
    breath.update(t, 1);
    frostM.opacity = 0.9 * easeOut(range(t, 0.1, cut));
    b.updateMatrixWorld(true);
    const tp = T.pitch.localToWorld(V(0, 0.05, 0.05));
    if (t < cut) {
      const k = easeOut(t / cut);
      const eye = T.pitch.localToWorld(V(0.3, 0.1, lerp(2.2, 1.5, k)));
      c.position.copy(eye); c.up.set(0, 1, 0); c.lookAt(tp); c.fov = 30;
      addShake(c, t, 1.0, 11);
      return { exposure: 1.05, dof: { focus: c.position.distanceTo(tp), aperture: 0.0012, maxblur: 0.006 } };
    }
    // x-ray: ball + suit go see-through, heating wires glow orange
    if (!built) {
      built = true;
      toXray(T.shell, 0x7fe8ff); T.glass.visible = false; frost.visible = false;
      p.root.traverse(o => { if (o.isMesh && o.material !== wireM) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.35; o.material.depthWrite = false; } });
      // wires along arms, legs and torso: follow joints in seat space
      const J = p.j; p.root.updateMatrixWorld(true);
      const lw = (a, b2) => [a.getWorldPosition(V()), b2.getWorldPosition(V())];
      const paths = [lw(J.lSh, J.lWr), lw(J.rSh, J.rWr), lw(J.lHip, J.lAn), lw(J.rHip, J.rAn), lw(J.pelvis, J.neck)];
      paths.forEach(([a, b2], i) => {
        const pts = []; for (let k = 0; k <= 12; k++) { const q = a.clone().lerp(b2, k / 12); q.x += Math.sin(k * 1.6 + i) * 0.03; pts.push(q); }
        const w = tubeAlong(pts, 0.006, wireM, 80); wires.add(w);
      });
      scene.userData.sky.material.uniforms.top.value.set(0x02101c);
    }
    wires.children.forEach((w, i) => { w.scale.setScalar(1); w.material.color.setRGB(1, 0.45 + 0.1 * Math.sin(t * 8 + i), 0.1); });
    const k = smooth(range(t, cut, BEATS[7][1] - BEATS[7][0]));
    lookFrom(c, tp, lerp(2.1, 1.7, k), lerp(1.2, 1.0, k), 0.1, 32);
    return { bloom: 1.5, exposure: 1.0 };
  } };
}

// ============ 8: ten hours spinning, hunting fighters ============
function s_hunt({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const { T, p } = turretWithGunner(); b.turret.root.visible = false; b.add(T.root); T.root.position.copy(b.turret.root.position);
  const fly = flyClouds(scene, { seed: 29 });
  const f = fighter(3); scene.add(f);
  const fire = gunsFire(T, scene);
  const smoke = puffs(18, { color: 0x333333, size: 2.5, life: 1.2, dir: V(0, 0.2, -1), speed: 8, opacity: 0.8, seed: 8 }); f.add(smoke); smoke.position.z = -2;
  const flame = glow(0xff7020, 2.5); f.add(flame); flame.position.set(0, 0.3, 2.5);
  const reticle = new THREE.Group();
  const rM = new THREE.MeshBasicMaterial({ color: 0xff3030, toneMapped: false, transparent: true, opacity: 0.9 });
  reticle.add(new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.0012, 6, 64), rM));
  for (const a of [0, Math.PI / 2, Math.PI, Math.PI * 1.5]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.0012, 0.0012), rM); l.position.set(Math.cos(a) * 0.035, Math.sin(a) * 0.035, 0); l.rotation.z = a; reticle.add(l); }
  const c = bigCam(30); c.add(reticle); reticle.position.set(0, 0, -0.5); scene.add(c);
  const cut = at('hunting', 9, 8), hit = cut + 0.9;
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    // fighter swings across below and gets hit
    const u = t / 3.2;
    const fp = V(lerp(-70, 40, u), lerp(-26, -18, u) - (t > hit ? (t - hit) ** 2 * 8 : 0), lerp(-60, -30, u));
    f.position.copy(fp); f.lookAt(fp.clone().add(V(1, 0, 0.3))); f.rotateZ(-0.4 - (t > hit ? (t - hit) * 2 : 0)); f.prop.spin(t);
    smoke.visible = flame.visible = t > hit; smoke.update(t, 1); flame.scale.setScalar(2 + Math.sin(t * 30) * 0.5);
    b.updateMatrixWorld(true);
    // turret: whole spins (hours pass), then tracks the fighter
    const tp0 = T.root.getWorldPosition(V());
    const toF = fp.clone().sub(tp0); const yawT = Math.atan2(toF.x, toF.z), pitT = Math.atan2(-toF.y, Math.hypot(toF.x, toF.z));
    const spin = t < cut ? t * 3.2 : yawT;
    T.yaw.rotation.y = spin; T.pitch.rotation.x = t < cut ? 0.4 + Math.sin(t * 2) * 0.2 : pitT;
    curl(p, t); p.setFace(live({ brow: -0.6, look: [0, 0.1], blink: blinkAt(t, [0.6]), jaw: t > cut ? 0.1 : 0 }, t, 5));
    fire(t, t > cut && t < hit + 0.5);
    const tp = T.pitch.localToWorld(V(0, 0, 0));
    if (t < cut) {
      reticle.visible = false;
      lookFrom(c, tp, 3.6, 0.9 + t * 0.4, -0.25, 34);
      addShake(c, t, 1.2, 12);
      return {};
    }
    // gunner's sight view: camera at his eye, looking down the guns
    reticle.visible = true;
    const eye = T.pitch.localToWorld(V(0, 0.08, 0.25)), ahead = T.pitch.localToWorld(V(0, 0.0, 10));
    c.position.copy(eye); c.up.set(0, 1, 0); c.lookAt(ahead); c.fov = 30;
    addShake(c, t, t > cut ? 3 : 1, 13);
    return { flash: t > hit && t < hit + 0.12 ? [255, 160, 60, 0.35] : null, bloom: 1.0 };
  } };
}

// ============ 9: to get in or out, guns point straight down ============
function s_down({ makeStage }) {
  const scene = skyStage(makeStage);
  const b = bomber(); scene.add(b);
  const T = b.turret;
  const fly = flyClouds(scene, { seed: 31 });
  const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.3, 24), new THREE.MeshBasicMaterial({ color: 0xffe11a, toneMapped: false })); arrow.rotation.x = Math.PI; scene.add(arrow);
  const c = bigCam(32);
  const dn = at('straight', 10, 9);
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 80);
    const u = easeInOut(range(t, 0.2, dn + 0.2));
    T.yaw.rotation.y = lerp(0.8, 0, u); T.pitch.rotation.x = lerp(0.1, Math.PI / 2, u);
    T.hatchHinge.rotation.x = -1.5 * easeOut(range(t, dn + 0.35, dn + 0.85));
    b.updateMatrixWorld(true);
    const wp = T.root.getWorldPosition(V());
    arrow.position.copy(wp).add(V(0.35, -1.3 - Math.abs(Math.sin(t * 6)) * 0.15, 0.0)); arrow.visible = t > dn;
    const k = smooth(t / (BEATS[9][1] - BEATS[9][0]));
    lookFrom(c, wp.clone().add(V(0, -0.3, 0)), lerp(5.5, 4.2, k), lerp(1.75, 1.45, k), lerp(-0.15, 0.05, k), 34);
    addShake(c, t, 1.0, 14);
    return {};
  } };
}

// ============ 10: wheels jammed, the ball would hit the runway first ============
function s_jam({ makeStage }) {
  const scene = makeStage({ shadowSize: 22, sunDir: [-30, 50, 30] });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.add(runway()); scene.fog = new THREE.Fog(0xc6ecfb, 200, 1500);
  const k0 = scene.userData.key; k0.shadow.camera.far = 200; k0.shadow.camera.updateProjectionMatrix();
  const b = bomber(); scene.add(b);
  const T = b.turret; T.pitch.rotation.x = 0.0;
  const alarm = glow(0xff1020, 3); scene.add(alarm);
  const c = bigCam(36);
  const wh = at('wheels', 11, 10), ballW = at('ball', 11, 10);
  return { scene, camera: c, update(t) {
    b.spin(t);
    // gear tries to come down and sticks
    const g = t < wh ? 0 : 0.18 * Math.abs(Math.sin((t - wh) * 9)) * (1 - range(t, wh + 0.8, wh + 1.2));
    b.gear(g);
    // approach: descending over the runway towards camera
    const D = BEATS[10][1] - BEATS[10][0];
    const z = lerp(-120, -6, t / D), y = lerp(14, 3.0, easeOut(t / D));
    b.position.set(0, y, z); b.rotation.x = -0.06;
    b.updateMatrixWorld(true);
    const wp = T.root.getWorldPosition(V());
    alarm.position.copy(wp); alarm.material.opacity = t > ballW ? 0.6 + 0.4 * Math.sin(t * 18) : 0;
    if (t < ballW) { // low on the runway, plane coming in
      place(c, [5, 1.2, 30], [0, y * 0.8, z]); c.fov = 26;
      addShake(c, t, 1.0, 15);
      return { flash: t > wh ? [255, 0, 20, 0.12 * (0.5 + 0.5 * Math.sin(t * 14))] : null };
    }
    // in-shot cut: close on the ball skimming just above the concrete
    place(c, [wp.x + 2.4, 0.35, wp.z + 4.5], [wp.x, wp.y * 0.6, wp.z]); c.fov = 34;
    addShake(c, t, 3, 16);
    return { flash: [255, 0, 20, 0.16 * (0.5 + 0.5 * Math.sin(t * 16))] };
  } };
}

// ============ 11: climb out, fast -> belly hits the runway ============
function s_climb({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  fuselageInside(scene);
  const B = turretWithGunner(); B.T.root.position.set(0, -1.55, 0); scene.add(B.T.root);
  B.T.pitch.rotation.x = Math.PI / 2; B.T.hatchHinge.rotation.x = -1.5;
  const helper = makePerson(CREW[2]); flightHelmet(helper); helper.root.position.set(0.0, -0.8, -0.95); scene.add(helper.root);
  scene.add(B.p.root);
  // outside: belly hits the runway
  const out = new THREE.Group(); out.position.set(0, -3000, 0); scene.add(out);
  out.add(runway());
  const pb = bomber(); pb.position.set(0, 2.5, 0); out.add(pb);
  const SP = [0, 0.18, 0.36, 0.54].map((d, i) => { const s = sparks(220, { speed: 11, spread: 0.7, gravity: -9, life: 0.9, dir: V(0, 0.45, -1), size: 0.07, seed: 4 + i, color: [1, 0.7, 0.25] }); s.delay = d; out.add(s); return s; });
  const dust = puffs(16, { color: 0x9a948a, size: 2.2, life: 1.4, dir: V(0, 0.3, -1), spread: 0.8, speed: 3, opacity: 0.7, seed: 6 }); out.add(dust);
  const glowC = glow(0xffa040, 3); out.add(glowC);
  const c = cam(40);
  const cut = 0.7;
  return { scene, camera: c, update(t) {
    if (t < cut) {
      // he pulls himself up out of the hatch, helper grabs his arms
      const u = easeOut(range(t, 0.0, cut));
      const P = B.p;
      P.root.position.set(0, lerp(-1.75, -0.55, u), lerp(0.1, 0.0, u));
      P.root.rotation.x = lerp(-0.9, 0, u);
      P.setPose({ ...RELAX, drop: -0.95, spine: [lerp(0.45, 0.1, u), 0, 0], lHip: [lerp(-2.35, -0.6, u), 0, 0.2], rHip: [lerp(-2.35, -0.4, u), 0, -0.2], lKn: [lerp(2.5, 1.0, u), 0, 0], rKn: [lerp(2.5, 0.8, u), 0, 0], lSh: [-2.6, 0, 0.3], rSh: [-2.6, 0, -0.3], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0] });
      P.setHand('l', 'hold'); P.setHand('r', 'hold');
      P.setFace(live({ brow: 0.9, worry: 1, jaw: 0.3, o: 0.4, look: [0, 0.7] }, t, 6));
      helper.setPose({ ...RELAX, spine: [0.6, 0, 0], neck: [0.4, 0, 0], lSh: [-1.6, 0, 0.1], rSh: [-1.6, 0, -0.1], lEl: [-0.4 - u * 0.6, 0, 0], rEl: [-0.4 - u * 0.6, 0, 0] });
      helper.setFace({ brow: -0.6, jaw: 0.4, o: 0.3, look: [0, -0.6] });
      const hp = P.headPos();
      place(c, [0.75, 0.35, 1.05], [hp.x, hp.y - 0.25, hp.z]); c.fov = 48;
      addShake(c, t, 2.5, 17);
      return {};
    }
    // outside: the empty ball slams into the concrete
    const lt = t - cut, T2 = pb.turret;
    pb.spin(t); pb.position.z = lt * 12;
    const squash = easeOut(range(lt, 0.05, 0.3));
    T2.pitch.scale.set(1 + squash * 0.25, 1 - squash * 0.38, 1 + squash * 0.12); T2.pitch.position.y = -squash * 0.2;
    pb.position.y = 2.5 - squash * 0.25 + Math.sin(lt * 40) * 0.04 * (1 - range(lt, 0.3, 1.2));
    pb.updateMatrixWorld(true);
    const wp = T2.root.getWorldPosition(V());
    SP.forEach(s => { s.position.set(wp.x, 0.05, wp.z - 0.3); s.update((lt - 0.05 - s.delay) % 0.72); });
    dust.position.set(wp.x, 0.4, wp.z - 0.5); dust.update(lt, range(lt, 0.05, 0.2));
    glowC.position.set(wp.x, 0.15, wp.z); glowC.material.opacity = 0.9 * range(lt, 0.03, 0.08) * (0.7 + 0.3 * Math.sin(lt * 50));
    place(c, [2.4, -3000 + 0.45, 6.5 + lt * 9], [wp.x, -3000 + 0.55, wp.z]); c.fov = 40; c.far = 6000;
    addShake(c, t, 6 * Math.exp(-lt * 3), 18);
    return { flash: lt < 0.1 ? [255, 200, 120, 0.5] : null, bloom: 1.2 };
  } };
}

// ============ 12: the loneliest seat of the war ============
function s_lonely({ makeStage }) {
  const scene = skyStage(makeStage, { sunset: true });
  const b = bomber(); scene.add(b);
  const { T, p } = turretWithGunner(); b.turret.root.visible = false; b.add(T.root); T.root.position.copy(b.turret.root.position);
  const fly = flyClouds(scene, { seed: 37, tint: 0xffd2b0 });
  const c = bigCam(30);
  return { scene, camera: c, update(t) {
    b.spin(t); fly(t, 60);
    T.yaw.rotation.y = -0.6 + t * 0.05; T.pitch.rotation.x = 0.15;
    curl(p, t, { neck: [-0.3, -0.2, 0] });
    p.setFace(live({ worry: 0.5, brow: 0.2, smile: -0.2, look: [-0.3, 0.1], blink: blinkAt(t, [1.2]) }, t, 7));
    b.updateMatrixWorld(true);
    const tp = T.pitch.localToWorld(V(0, 0.05, 0.1));
    const D = BEATS[12][1] - BEATS[12][0];
    const k = easeInOut(range(t, 0.6, D - 0.2));
    const tgt = tp.clone().lerp(V(0, 0, 0), k);
    const dir = V(Math.sin(-0.4), 0.08, Math.cos(-0.4)).normalize();
    const camP = tp.clone().addScaledVector(dir, lerp(1.6, 120, k * k));
    c.position.copy(camP); c.up.set(0, 1, 0); c.lookAt(tgt); c.fov = lerp(30, 40, k);
    addShake(c, t, 0.8, 19);
    return { exposure: 1.05, bloom: 0.6 };
  } };
}

const FN = [s_hook, s_1944, s_below, s_hang, s_four, s_smallest, s_parachute, s_cold, s_hunt, s_down, s_jam, s_climb, s_lonely];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh (sound.py reads the same list from cuts.json)
export const INCUTS = { 0: [1.55], 1: [at('a', 2, 1)], 2: [at('nobody', 3, 2)], 5: [at('squeezed', 6, 5)], 6: [at('he', 7, 6)], 7: [at('electric', 8, 7)], 8: [at('hunting', 9, 8)], 10: [at('ball', 11, 10)], 11: [0.7] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
window.INCUTS_ABS = Object.entries(INCUTS).flatMap(([i, l]) => l.map(x => BEATS[i][0] + x));
