// "Why Do Cats Always Land On Their Feet" — cartoon tabby, righting reflex, 1987 high-rise study
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray } from './gumprops.js';
import { makeCat, building, balcony, city, speedo, catIcon, windLines, slidingWindow, glowSpr } from './catprops.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const w = (word, lid, i, frac = 0.4) => (WORD[`${word}@${lid}`] ?? (BEATS[i][0] + D(i) * frac)) - BEATS[i][0];
const A = (word, lid, i, frac) => BEATS[i][0] + w(word, lid, i, frac);

export const LABELS = [
  [A('down', 'l3', 2, 0.7), BEATS[2][1] - 0.05, 'FINDS DOWN', 70],
  [A('feet', 'l6', 5, 0.7), BEATS[5][1] - 0.05, 'FEET DOWN!', 80],
  [A('hundred', 'l8', 7, 0.5), BEATS[7][1] - 0.05, '100 KM/H', 84],
  [A('cats', 'l9', 8, 0.6), BEATS[8][1] - 0.05, '132 CATS', 80],
  [A('survived', 'l10', 9, 0.6), BEATS[9][1] - 0.05, '9 IN 10 SURVIVED', 58],
  [A('less', 'l11', 10, 0.8), BEATS[10][1] - 0.05, 'HURT LESS?!', 76],
];

const VET = { kind: 'woman', skin: SKIN.brown, hair: 0x1d120c, hairStyle: 'bob', shirt: 0xf4f6f8, trim: 0x2fb0a0, pants: 0x2b3e5c, shoes: 0x333333, eyes: 0x3a2414, sleeves: 'long' };
const BOY = { kind: 'boy', skin: SKIN.light, hair: 0xe0b040, hairStyle: 'tousled', shirt: 0xff5a5f, trim: 0xffffff, pants: 0x2f5fa8, shoes: 0xffffff, eyes: 0x3a6fb0, sleeves: 'short' };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + Math.sin(t * 2.2) * 0.02, extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const sky = (scene, top = 0x2c8fd8, mid = 0x6cc4f2, hor = 0xc9efff, floor = 0xbfe6c0) => { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(floor); };
const grass = (scene, y = 0, size = 40, col = 0x6fc35a) => { const g = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color: col, roughness: 1 })); g.rotation.x = -Math.PI / 2; g.position.y = y + 0.002; g.receiveShadow = true; scene.add(g); return g; };
// a cat in a holder: holder.rotation.y turns the spine; cat.root.rotation.z rolls round the spine
function heldCat(scene, o) { const h = new THREE.Group(); const R = new THREE.Group(); h.add(R); const cat = makeCat(o); R.add(cat.root); cat.root.position.y = -0.2; scene.add(h); return { h, R, cat }; }
const AFRAID = { wide: 1, earsBack: 0.8, mouth: 0.2 };
const curvedArrow = (r, color, arc = 4.4) => {
  const g = new THREE.Group();
  const m = new THREE.MeshBasicMaterial({ color, toneMapped: false, transparent: true, opacity: 0.9 });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.06, 12, 64, arc), m); g.add(ring);
  const head = new THREE.Mesh(new THREE.ConeGeometry(r * 0.16, r * 0.32, 16), m);
  head.position.set(Math.cos(arc) * r, Math.sin(arc) * r, 0); head.rotation.z = arc; g.add(head);
  return g;
};

// ============ 0: your cat slips off the balcony, upside down ============
function s_slip({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 7, 5] }); sky(scene);
  const b = building({ floors: 4, w: 4 }); scene.add(b);
  const bal = balcony(2.2); scene.add(bal);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  h.rotation.y = Math.PI / 2;
  const slip = 1.32, cut0 = 1.25;   // AI clip (walking, uh-oh glance) plays before cut0
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const walkK = t < slip ? 1 : 0;
    const x = lerp(-0.55, -0.1, range(t, 0, slip));
    const f = Math.max(0, t - slip);
    // after the slip: tips off the rail outward (+z), rolls belly-up, drops (slow-mo)
    const roll = Math.PI * easeInOut(range(f, 0, 0.7));
    h.position.set(x + f * 0.12, bal.railY + 0.15 - 2.2 * f * f, bal.railZ + f * 0.35);
    R.rotation.z = roll;
    cat.set({ t, walk: walkK * 0.8, head: [0.1 * walkK, 0, -0.3 * range(f, 0.1, 0.5)], ...(f > 0 ? AFRAID : { blink: blinkAt(t, [0.5]) }), tuckF: 0, spread: 0.35 * range(f, 0.05, 0.3), tailUp: f > 0 ? 1.2 : 0.3, tailCurl: f > 0 ? -0.5 : 0.2 });
    const p = h.position;
    const u = easeOut(range(t, 0, D(0)));
    const fk = range(f, 0, 0.25); const cp0 = t < cut0 ? V(lerp(0.9, 0.7, u), bal.railY + 0.05, lerp(2.0, 1.6, u)) : V(0.85, bal.railY - 0.02, 1.95), cp1 = p.clone().add(V(0.75, 0.25, 1.5)); const cp = cp0.lerp(cp1, fk); place(c, [cp.x, cp.y, cp.z], [p.x - 0.05, lerp(bal.railY + 0.15, p.y, fk), p.z - 0.1]);
    if (f > 0) addShake(c, t, 1.2, 1);
    return { dof: { focus: c.position.distanceTo(p), aperture: 0.0009, maxblur: 0.006 } };
  } };
}

// ============ 1: watch what happens (slow-mo orbit, belly-up) ============
function s_watch({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 7, 5] }); sky(scene);
  const cty = city({ seed: 5, near: 8 }); scene.add(cty);
  const b = building({ floors: 6, w: 4 }); b.position.set(0, 0, -1.4); scene.add(b);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const wl = windLines(50, { area: 1.6 }); scene.add(wl);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    h.position.set(0, 4.0 - t * 0.12, 0); h.rotation.y = 0.3;
    R.rotation.z = Math.PI;
    cat.set({ t, ...AFRAID, mouth: 0.4, spread: 0.3 + 0.08 * Math.sin(t * 9), tailUp: 1.1, tailCurl: -0.4, look: [Math.sin(t * 3) * 0.6, 0], head: [0, 0.3 * Math.sin(t * 2), 0] });
    const p = h.position.clone().add(V(0, 0, 0));
    wl.update(t, p, 2.5);
    lookFrom(c, p, 1.25, 0.9 - t * 0.55, -0.12, 36);
    return { dof: { focus: 1.25, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 2: head turns to find down ============
function s_head({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 7, 5] }); sky(scene);
  const cty = city({ seed: 7, near: 8 }); scene.add(cty);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const wl = windLines(40, { area: 1.0, len: 0.35 }); scene.add(wl);
  const ring = glowSpr(0x7fe8ff, 0.08); scene.add(ring);
  const turn = w('turns', 'l3', 2, 0.35);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    h.position.set(0, 3.5, 0); R.rotation.z = Math.PI;
    const k = easeOut(range(t, turn, turn + 0.45));
    cat.set({ t, ...AFRAID, head: [0, 0, -Math.PI * k], wide: 1 - 0.4 * k, earsBack: 0.8 * (1 - k), spread: 0.25, tailUp: 1.1, tailCurl: -0.4, look: [0, -k] });
    cat.root.updateMatrixWorld(true);
    const ep = cat.head.localToWorld(V(0.06, 0.02, 0.0));
    ring.position.copy(ep); ring.scale.setScalar(0.05 + 0.12 * range(t, turn + 0.2, turn + 0.6) * (0.75 + 0.25 * Math.sin(t * 14)));
    const hp = cat.headPos();
    wl.update(t, hp, 2.5);
    lookFrom(c, hp.clone().add(V(0, 0, 0)), lerp(0.75, 0.55, easeInOut(t / D(2))), 0.25, 0.05, 30);
    return { bloom: 0.8 };
  } };
}

// x-ray cat with glowing spine beads in each half
function spineBeads(cat, color = 0xfff1a8) {
  const m = new THREE.MeshBasicMaterial({ color, toneMapped: false });
  for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), m); s.scale.set(1, 0.8, 0.7); s.position.set(0, 0.03, 0.17 - i * 0.022); cat.front.add(s); }
  for (let i = 0; i < 9; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 8), m); s.scale.set(1, 0.8, 0.7); s.position.set(0, 0.035, -0.02 - i * 0.022); cat.back.add(s); }
  cat.segs.forEach(g => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 6), m); s.position.z = -0.013; g.add(s); });
}
const xrayStage = makeStage => { const scene = makeStage({ shadowSize: 2 }); sky(scene, 0x031326, 0x07324e, 0x0d5b80, 0x041a2a); scene.children.forEach(o => { if (o.isMesh && o.material?.isShadowMaterial) o.visible = false; }); return scene; };

// ============ 3: bends in the middle, spins its front half ============
function s_bend({ makeStage }) {
  const scene = xrayStage(makeStage);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  cat.set({}); toXray(cat.root, 0x7fe8ff); spineBeads(cat);
  const arr = curvedArrow(0.16, 0xffb02e); scene.add(arr);
  const spin = w('spins', 'l4', 3, 0.6);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    h.position.set(0, 3, 0); R.rotation.z = Math.PI; h.rotation.y = 0;
    const bend = easeOut(range(t, 0.3, 1.0));
    const k = easeInOut(range(t, spin - 0.2, spin + 0.7));
    cat.set({ t, bend: 0.7 * bend, twistF: -Math.PI * k, tuckF: bend, tuckB: 0, head: [0, 0, -Math.PI], tailUp: 1.1, tailCurl: -0.4 });
    cat.root.updateMatrixWorld(true);
    const fp = cat.front.localToWorld(V(0, 0, 0.1));
    arr.position.copy(fp); arr.rotation.set(0, 0, -t * 2.5); arr.lookAt(fp.clone().add(V(0, 0, 1)));
    arr.visible = t > spin - 0.25 && t < spin + 0.9;
    const p = h.position.clone().add(V(0, 0, 0));
    lookFrom(c, p, lerp(1.35, 1.15, easeInOut(t / D(3))), 0.55 - t * 0.1, 0.2, 32);
    return { bloom: 1.2, exposure: 1.05 };
  } };
}

// ============ 4: back half twists the other way ============
function s_back({ makeStage }) {
  const scene = xrayStage(makeStage);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  cat.set({}); toXray(cat.root, 0x7fe8ff); spineBeads(cat);
  const arr = curvedArrow(0.17, 0xff5a8a); scene.add(arr);
  const tw = w('twists', 'l5', 4, 0.45);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    h.position.set(0, 3, 0); R.rotation.z = Math.PI;
    const k = easeInOut(range(t, tw - 0.15, tw + 0.7));
    cat.set({ t, bend: 0.7 * (1 - 0.6 * k), twistF: -Math.PI, twistB: -Math.PI * k, tuckF: 1 - 0.5 * k, tuckB: k, head: [0, 0, -Math.PI], tailUp: 1.1, tailCurl: -0.4, tailSide: 2 * k });
    cat.root.updateMatrixWorld(true);
    const bp = cat.back.localToWorld(V(0, 0, -0.1));
    arr.position.copy(bp); arr.lookAt(bp.clone().add(V(0, 0, 1))); arr.rotateZ(t * 2.5); arr.scale.set(-1, 1, 1);
    arr.visible = t > tw - 0.2 && t < tw + 0.9;
    const p = h.position.clone().add(V(0, 0, 0));
    lookFrom(c, p, lerp(1.3, 1.1, easeInOut(t / D(4))), Math.PI - 0.6 + t * 0.1, 0.2, 32);
    return { bloom: 1.2, exposure: 1.05 };
  } };
}

// ============ 5: back legs swing round, feet down ============
function s_feet({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 7, 5] }); sky(scene);
  const cty = city({ seed: 9, near: 8 }); scene.add(cty);
  const b = building({ floors: 6, w: 4 }); b.position.set(-0.6, 0, -1.5); scene.add(b);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const wl = windLines(50, { area: 1.4 }); scene.add(wl);
  const fd = w('feet', 'l6', 5, 0.7);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    h.position.set(0, 3.2 - t * 0.15, 0); h.rotation.y = 0.5;
    const k = easeOut(range(t, 0.1, fd));
    R.rotation.z = Math.PI * (1 - k) * 0.25;
    cat.set({ t, bend: 0.3 * (1 - k), twistF: 0, twistB: 0, tuckF: 0.5 * (1 - k), tuckB: 1 - k, spread: 0.15 * k, head: [-0.15 * k, 0, 0], wide: 0.6, earsBack: 0.3, tailUp: 0.9, tailCurl: -0.3, look: [0, -0.6] });
    const p = h.position.clone().add(V(0, 0, 0));
    wl.update(t, p, 2.5);
    lookFrom(c, p.clone().add(V(0, -0.05, 0)), lerp(1.3, 1.1, easeInOut(t / D(5))), 0.5 + 0.35, -0.08, 34);
    if (t > fd) addShake(c, t, 1.2 * Math.exp(-(t - fd) * 4), 5);
    return { dof: { focus: 1.0, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 6: spreads out like a furry parachute (seen from below) ============
function s_para({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [2, 8, 3] }); sky(scene);
  const cty = city({ seed: 11, near: 6 }); scene.add(cty);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const wl = windLines(60, { area: 1.8, len: 0.6 }); scene.add(wl);
  const sp = w('spreads', 'l7', 6, 0.3);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    h.position.set(0, 5, 0); h.rotation.y = t * 0.25;
    const k = easeOut(range(t, sp, sp + 0.5));
    cat.set({ t, spread: 0.2 + 0.8 * k, tuckF: 0, tuckB: 0, head: [-0.2, 0, 0], wide: 0.5, earsBack: 0.5 * k, tailUp: 0.4, tailCurl: 0.0, look: [0, -0.8] });
    const p = h.position.clone().add(V(0, 0, 0));
    wl.update(t, p, 3);
    // camera under the cat looking up, sky behind
    c.fov = 40; c.position.set(p.x + 0.35, p.y - lerp(1.0, 0.75, easeInOut(t / D(6))), p.z + 0.45); c.up.set(0, 0, -1); c.lookAt(p);
    return {};
  } };
}

// ============ 7: top speed ~100 km/h ============
function s_speed({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); sky(scene, 0x0b78b4, 0x2fb0e6, 0x9fe3f7, 0xb4ecfa);
  const g = speedo(0.36); g.position.set(0, 1.3, 0); scene.add(g);
  const { h, R, cat } = heldCat(scene, { seed: 3 }); h.scale.setScalar(0.7);
  const wl = windLines(40, { area: 1.2, len: 0.4 }); scene.add(wl);
  const hu = w('hundred', 'l8', 7, 0.5);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    g.set(kf(t, [[0, 0], [hu - 0.4, 70], [hu, 100], [D(7), 100]]) + (t > hu ? Math.sin(t * 30) * 1.5 : 0));
    h.position.set(0.0, 1.88 + Math.sin(t * 2) * 0.02, 0.1); h.rotation.y = -0.6;
    cat.set({ t, spread: 1, head: [-0.2, 0, 0], wide: 0.4, earsBack: 0.6, tailUp: 0.4, tailCurl: 0, look: [0, -0.5] });
    wl.update(t, V(0.0, 1.8, 0.15), 4);
    const u = easeInOut(t / D(7));
    place(c, [lerp(-0.12, 0.05, u), lerp(1.55, 1.6, u), lerp(2.3, 2.0, u)], [0.0, 1.55, 0]);
    if (t > hu) addShake(c, t, 0.8, 6);
    return { bloom: 0.9 };
  } };
}

// ============ 8: 1987, New York vets studied 132 falling cats ============
function s_study({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 7, 5] }); sky(scene, 0x2c8fd8, 0x6cc4f2, 0xc9efff, 0xcfd6de);
  const cty = city({ seed: 13, near: 4, n: 34, spread: 20 }); scene.add(cty);
  const tower = building({ floors: 14, w: 2.6, color: 0xf6c7a8 }); tower.position.set(0.9, 0, -2.6); scene.add(tower);
  const v = makePerson(VET); v.root.position.set(-0.15, 0, 0.2); v.root.rotation.y = 0.5; scene.add(v.root);
  const board = new THREE.Group(); const bd = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.23, 0.01), new THREE.MeshStandardMaterial({ color: 0x9c6b3c, roughness: 0.7 }));
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.19), new THREE.MeshStandardMaterial({ color: 0xffffff })); paper.position.z = 0.006; board.add(bd, paper); scene.add(board);
  const lines = []; for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.008), new THREE.MeshBasicMaterial({ color: 0x3a4a6a })); l.position.set(0, 0.06 - i * 0.025, 0.007); board.add(l); lines.push(l); }
  // tiny cats falling from the tower in the background
  const minis = []; for (let i = 0; i < 4; i++) { const m = makeCat({ seed: 20 + i, base: ['#f39a3c', '#9a9a9a', '#3a3a3a', '#f2e6d0'][i], dark: ['#b85a14', '#5a5a5a', '#111111', '#c9a87a'][i] }); m.root.scale.setScalar(0.9); scene.add(m.root); minis.push(m); }
  const c = cam(36);
  return { scene, camera: c, update(t) {
    relax(v, t, { neck: [-0.35, 0, 0], head: [-0.15, 0, 0] });
    v.root.updateMatrixWorld(true);
    const sh = v.j.lSh.getWorldPosition(V()); const hp = v.headPos();
    const bpos = hp.clone().add(V(0.05, -0.38, 0.22));
    ikArm(v, 'l', bpos.clone().add(V(0.05, -0.05, 0)), sh.clone().add(V(0.3, -0.4, -0.1)), V(0, 1, 0), 0.3, 0.335); v.setHand('l', 'hold');
    board.position.copy(bpos); board.lookAt(hp.clone().add(V(0, 0.1, 0.05))); board.rotateX(-0.2);
    lines.forEach((l, i) => { const t0 = D(8) * 0.62 + 0.1; l.scale.x = range(t, t0 + i * 0.3, t0 + 0.2 + i * 0.3) + 0.001; });
    v.setFace({ look: [0.3, 0.9], brow: 0.5, wide: 0.3, smile: 0.1, blink: blinkAt(t, [1.2, 2.4]) });
    minis.forEach((m, i) => { const ph = (t * 0.45 + i * 0.27) % 1; m.root.position.set(0.3 + i * 0.4, 9 - ph * 8, -2.1); m.set({ t, spread: 1, wide: 0.5 }); m.root.visible = ph > 0.02; });
    const c1 = D(8) * 0.32, c2 = D(8) * 0.62;
    if (t < c1) {   // vet looks up at the tower
      const u = easeInOut(t / c1);
      place(c, [lerp(-0.7, -0.5, u), lerp(0.9, 1.0, u), lerp(1.4, 1.2, u)], [lerp(0.1, 0.3, u), lerp(1.8, 2.6, u), -1.0]);
    } else if (t < c2) {   // cats falling past the tower windows
      const u = easeInOut((t - c1) / (c2 - c1));
      place(c, [lerp(-0.2, 0.0, u), lerp(5.0, 4.4, u), 3.2], [0.9, lerp(6.5, 5.5, u), -2.1]);
    } else {   // clipboard close-up, notes being written
      const u = easeInOut((t - c2) / (D(8) - c2));
      const bp = board.position;
      place(c, [bp.x + lerp(-0.25, -0.18, u), bp.y + 0.28, bp.z + lerp(0.38, 0.3, u)], [bp.x, bp.y, bp.z]);
    }
    return {};
  } };
}

// ============ 9: nine out of ten survived ============
function s_survive({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); sky(scene, 0x0b78b4, 0x2fb0e6, 0x9fe3f7, 0xb4ecfa);
  const icons = [];
  for (let i = 0; i < 10; i++) { const m = catIcon(0x9aa6b4); m.position.set(i === 9 ? 0 : -0.22 + (i % 3) * 0.22, 1.85 - Math.floor(i / 3) * 0.22, 0); scene.add(m); icons.push(m); }
  const sv = w('survived', 'l10', 9, 0.6);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    icons.forEach((m, i) => {
      const on = i < 9 ? easeOut(range(t, 0.2 + i * 0.1, 0.35 + i * 0.1)) : 0;
      m.material.color.setRGB(lerp(0.6, 1.0, on), lerp(0.65, 0.62, on), lerp(0.7, 0.18, on));
      m.material.emissive.copy(m.material.color); m.material.emissiveIntensity = 0.35 * on;
      const pop = i < 9 ? 1 + 0.25 * Math.exp(-Math.max(0, t - 0.35 - i * 0.1) * 8) * (t > 0.2 + i * 0.1 ? 1 : 0) : 0.9;
      m.scale.setScalar(0.08 * pop); m.rotation.y = Math.sin(t * 2 + i) * 0.15;
      if (i === 9) { m.material.opacity = 0.5; m.material.transparent = true; }
    });
    const u = easeInOut(t / D(9));
    place(c, [0, 1.55, lerp(2.15, 1.95, u)], [0, 1.55, 0]);
    return { bloom: 0.7 };
  } };
}

// ============ 10: above seven floors -> often hurt LESS (camera climbs the tower) ============
function s_floors({ makeStage }) {
  const scene = makeStage({ shadowSize: 6, sunDir: [4, 10, 6] }); sky(scene);
  const cty = city({ seed: 15, near: 7 }); scene.add(cty);
  const FH = 1.1, b = building({ floors: 14, w: 3, floorH: FH, color: 0xd8e4ef }); scene.add(b);
  // floor numbers
  const nums = [];
  for (let f = 1; f <= 13; f++) {
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 128; const x = cv.getContext('2d');
    x.fillStyle = f >= 8 ? '#ffcc2e' : '#ffffff'; x.font = '900 100px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.strokeStyle = '#111'; x.lineWidth = 12; x.strokeText(String(f), 128, 64); x.fillText(String(f), 128, 64);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const s = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.5), new THREE.MeshBasicMaterial({ map: tx, transparent: true })); s.position.set(0, f * FH + 0.05, 0.05); scene.add(s); nums.push(s);
  }
  const line = new THREE.Mesh(new THREE.BoxGeometry(3.3, 0.05, 0.08), new THREE.MeshBasicMaterial({ color: 0xff3b3b, toneMapped: false })); line.position.set(0, 7 * FH + 0.6, 0.06); scene.add(line);
  const lg = glow(0xff3b3b, 0.6); lg.position.copy(line.position); scene.add(lg);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const ls = w('less', 'l11', 10, 0.8);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const u = easeInOut(range(t, 0, ls));
    const camY = lerp(1.5, 11, u);
    // cat falls past from the top after the climb
    const f = Math.max(0, t - ls + 0.4);
    h.position.set(0.5, 13.5 - f * 3.5, 1.4); h.rotation.y = 0.8;
    cat.set({ t, spread: 1, wide: 0.2, blink: 0.5, earsBack: 0.3, tailUp: 0.4, tailCurl: 0 });
    lg.scale.setScalar(0.4 + 0.15 * Math.sin(t * 8));
    place(c, [2.2, camY - 0.6, 5.0], [0, camY + 0.4, 0]);
    if (t > ls) addShake(c, t, 1.0 * Math.exp(-(t - ls) * 3), 9);
    return { flash: t > ls ? [255, 220, 60, 0.12 * Math.exp(-(t - ls) * 5)] : null };
  } };
}

// ============ 11: they relax, spread out, land softer ============
function s_relax({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 7, 5] }); sky(scene);
  const cty = city({ seed: 17, near: 7 }); scene.add(cty);
  grass(scene);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const land = Math.min(D(11) - 0.7, 1.6);
  const puff = [];
  for (let i = 0; i < 8; i++) { const s = glowSpr(0xdff2c8, 0.2); s.material.blending = THREE.NormalBlending; s.material.opacity = 0; scene.add(s); puff.push(s); }
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const y = t < land ? 0.19 + (land - t) * 1.1 : 0.19 - 0.03 * Math.exp(-(t - land) * 6) * Math.sin((t - land) * 20);
    h.position.set(0, y, 0); h.rotation.y = 1.1;
    const relaxK = easeOut(range(t, 0, 0.6)), landK = easeOut(range(t, land - 0.2, land + 0.1));
    const squash = t > land ? 0.35 * Math.exp(-(t - land) * 5) : 0;
    cat.set({ t, spread: lerp(0.9, 0, landK), tuckF: 0.25 * squash * 3, tuckB: 0.25 * squash * 3, blink: lerp(0.55 * relaxK, 0, landK) + blinkAt(t, [land + 0.6]), earsBack: 0, tailUp: lerp(0.4, 0.7, landK), tailCurl: 0.3, head: [lerp(-0.1, 0.1, landK), 0, 0], look: [0.3, 0] });
    cat.root.scale.set(1, 1 - squash * 0.4, 1);
    puff.forEach((s, i) => { const a = i / 8 * Math.PI * 2, d = Math.max(0, t - land); s.position.set(Math.cos(a) * (0.1 + d * 0.5), 0.05 + d * 0.15, Math.sin(a) * (0.1 + d * 0.5)); s.material.opacity = t > land ? 0.5 * Math.exp(-d * 2.5) : 0; s.scale.setScalar(0.1 + d * 0.3); });
    const p = h.position.clone().add(V(0, -0.05, 0));
    const tg = V(0, Math.max(0.15, p.y - 0.05), 0);
    place(c, [0.95, Math.max(0.28, p.y + 0.1), 0.75], tg);
    if (t > land) addShake(c, t, 1.4 * Math.exp(-(t - land) * 5), 11);
    return { dof: { focus: 1.1, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 12: keep those windows shut (boy slides window, cat purrs) ============
function s_window({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 4] }); sky(scene, 0x2c8fd8, 0x6cc4f2, 0xc9efff, 0xf2e2c8);
  const wallM = new THREE.MeshStandardMaterial({ color: 0xffe0c2, roughness: 0.95 });
  const wl = new THREE.Mesh(new THREE.BoxGeometry(1.6, 2.6, 0.1), wallM); wl.position.set(-1.25, 1.3, -0.05); scene.add(wl);
  const wr = wl.clone(); wr.position.x = 1.25; scene.add(wr);
  const wb = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.95, 0.1), wallM); wb.position.set(0, 0.475, -0.05); scene.add(wb);
  const wt = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.6, 0.1), wallM); wt.position.set(0, 2.3, -0.05); scene.add(wt);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ color: 0xc89a6a, roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.position.z = 2.9; floor.receiveShadow = true; scene.add(floor);
  const cty = city({ seed: 19, near: 6 }); cty.position.y = -6; scene.add(cty);
  const win = slidingWindow(0.96, 1.0); win.position.set(0, 0.97, 0); scene.add(win);
  const { h, R, cat } = heldCat(scene, { seed: 3 });
  const b = makePerson(BOY); b.root.position.set(-0.78, 0, 0.22); b.root.rotation.y = Math.PI / 2 + 0.25; scene.add(b.root);
  const sh = w('shut', 'l13', 12, 0.8), kp = w('keep', 'l13', 12, 0.6);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, kp - 0.3, sh));
    win.set(0.55 * (1 - k));
    // cat sits on the inside sill, purring; turns to the camera
    h.position.set(0.12, 1.17, 0.16); h.rotation.y = -0.9 + 0.6 * range(t, sh, sh + 0.5);
    cat.set({ t, tuckF: 0.0, tuckB: 1, bend: -0.6, blink: 0.75 + 0.25 * range(t, sh, sh + 0.4), mouth: 0, head: [-0.25, 0, 0.1 * Math.sin(t * 1.5)], tailUp: -0.3, tailCurl: 0.4, sway: 0.5 });
    cat.root.scale.setScalar(1 + 0.008 * Math.sin(t * 25));   // purr
    relax(b, t, {});
    b.root.updateMatrixWorld(true);
    const handT = V(-0.48 + 0.48 * 0.55 * (1 - k) + 0.04, 1.26, 0.09);
    ikArm(b, 'r', handT, b.j.rSh.getWorldPosition(V()).add(V(0.2, -0.4, 0.3)), V(0, 1, 0), 0.216, 0.241); b.setHand('r', 'open');
    b.setFace({ smile: 0.6 * range(t, sh, sh + 0.4), look: [0.5, -0.2], blink: blinkAt(t, [0.6, sh + 0.7]) });
    const u = easeInOut(t / D(12));
    if (t > kp - 0.35) { const v = easeOut(range(t, kp - 0.35, D(12))); c.fov = 32; const hp = cat.headPos(); place(c, [hp.x + 0.08, hp.y + 0.05, hp.z + lerp(1.0, 0.85, v)], [hp.x, hp.y - 0.08, hp.z]); return { dof: { focus: 0.9, aperture: 0.001, maxblur: 0.006 } }; }
    c.fov = 40; place(c, [lerp(-0.15, -0.25, u), lerp(1.25, 1.2, u), lerp(3.0, 2.75, u)], [-0.24, 1.1, 0.15]);
    return { dof: { focus: c.position.distanceTo(V(0.18, 1.1, 0.2)), aperture: 0.0008, maxblur: 0.006 } };
  } };
}

const FN = [s_slip, s_watch, s_head, s_bend, s_back, s_feet, s_para, s_speed, s_study, s_survive, s_floors, s_relax, s_window];
export const INCUTS = { 0: [1.25], 8: [D(8) * 0.32, D(8) * 0.62], 12: [w('keep', 'l13', 12, 0.6) - 0.35] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
