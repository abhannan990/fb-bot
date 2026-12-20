// "What Happens If You Get Struck By Lightning" — three.js cast + storm + x-ray current, timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, heart } from './gumprops.js';
import { sparks } from './props.js';
import { stormSky, wetGround, clouds, rain, bolt, currentPath, steam, fernTexture, ekgScreen, house } from './boltprops.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
// local time of a word in beat i (falls back to a fraction of the beat)
const w = (word, lid, i, frac = 0.4) => (WORD[`${word}@${lid}`] ?? (BEATS[i][0] + D(i) * frac)) - BEATS[i][0];
const A = (word, lid, i, frac) => BEATS[i][0] + w(word, lid, i, frac);   // absolute

export const LABELS = [
  [A('rise', 'l1', 0, 0.6), BEATS[0][1] - 0.05, 'HAIR UP = DANGER', 50],
  [A('five', 'l4', 3, 0.15), BEATS[3][1] - 0.1, '30,000°C', 80],
  [A('skin', 'l5', 4, 0.6), BEATS[4][1] - 0.1, 'FLASHOVER', 66],
  [A('ferns', 'l10', 9, 0.6), BEATS[10][1] - 0.1, 'LIGHTNING FLOWERS', 46],
  [A('nine', 'l13', 12, 0.1), BEATS[12][1] - 0.1, '9 IN 10 SURVIVE', 58],
];

export const MAN = { kind: 'man', skin: SKIN.brown, hair: 0x1b1410, hairStyle: 'spiky', shirt: 0xff6a1a, trim: 0xfff1e0, pants: 0x27364f, shoes: 0x22d0c0, eyes: 0x3b2414, sleeves: 'long' };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const hairRise = (p, k) => { const sy = 1 + k * 0.4; p.head.P.H.scale.set(1 - k * 0.05, sy, 1 - k * 0.05); p.head.P.H.position.y = -0.09 * (sy - 1); };

// shared storm set: sky, wet street, clouds, rain, distant flicker
function storm(makeStage, { rainAt = V(0, 0, 0), n = 900, area = 6, flick = 1 } = {}) {
  const scene = makeStage({ shadowSize: 2, sunDir: [2, 7, 3], sun: 1.6 });
  stormSky(scene);
  wetGround(scene);
  const cl = clouds(scene);
  const rn = rain(scene, { center: rainAt, n, area });
  const fl = new THREE.PointLight(0xbcd4ff, 0, 60, 1.2); fl.position.set(-6, 10, -8); scene.add(fl);
  scene.fog = new THREE.Fog(0x1c2c46, 8, 34);
  const tick = (t, extra = 0) => {
    rn.update(t);
    const f = flick * (Math.pow(Math.max(0, Math.sin(t * 1.7 + 1.3)), 40) + extra);
    fl.intensity = 120 * f; cl.mat.emissiveIntensity = 0.25 + 1.2 * f;
  };
  return { scene, cl, rn, tick };
}

// ============ 0: storm, his hair starts to rise ============
function s_hair({ makeStage }) {
  const S = storm(makeStage);
  const m = makePerson(MAN); S.scene.add(m.root);
  const sp = sparks(50, { speed: 0.35, spread: 2, gravity: 0.4, life: 0.35, color: [0.6, 0.8, 1], size: 0.012, seed: 4, dir: V(0, 1, 0) });
  S.scene.add(sp);
  const c = cam(32);
  const rise = w('rise', 'l1', 0, 0.75);
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t);
    const k = easeOut(range(t, rise - 0.5, rise + 0.3));
    relax(m, t, { neck: [-0.25 * k, 0.15 * Math.sin(t * 1.3) * (1 - k), 0], head: [-0.15 * k, 0, 0], lSh: [-0.2, 0, 0.3], rSh: [-0.2, 0, -0.3], lEl: [-1.4, 0, 0], rEl: [-1.4, 0, 0] });
    m.setHand('l', 'fist'); m.setHand('r', 'fist');
    hairRise(m, k + 0.05 * Math.sin(t * 30) * k);
    m.setFace({ worry: 0.6 + 0.4 * k, brow: 0.3 + 0.6 * k, wide: k * 0.8, look: [0, 0.2 + k * 0.5], blink: blinkAt(t, [0.4]) });
    const hp = m.headPos();
    sp.position.copy(hp).add(V(0, 0.12 + 0.06 * k, 0.03)); sp.update(((t - rise + 0.3) % 0.35 + 0.35) % 0.35 * (k > 0.1 ? 1 : -1));
    const u = easeInOut(t / D(0));
    place(c, [lerp(0.5, 0.2, u), lerp(1.25, hp.y + 0.02, u), lerp(2.6, 1.15, u)], [hp.x, lerp(1.2, hp.y + 0.06, u), hp.z]);
    addShake(c, t, 0.6, 1);
    return { bloom: 0.7, exposure: 1.1 };
  } };
}

// ============ 1: the sky above him is charging ============
function s_sky({ makeStage }) {
  const S = storm(makeStage, { flick: 0 });
  const m = makePerson(MAN); S.scene.add(m.root);
  hairRise(m, 1);
  S.cl.position.set(0, 4, -6);
  const leaders = [0, 1, 2].map(i => { const b = bolt(V(-3 + i * 3, 13, -9), V(-1.2 + i * 1.2, 6.5, -5), { seed: 20 + i, width: 0.03, branches: 3, jag: 0.12, segs: 30 }); S.scene.add(b); return b; });
  const c = cam(40);
  return { scene: S.scene, camera: c, update(t) {
    const u = t / D(1);
    S.tick(t, 0.35 + 0.65 * Math.pow(Math.max(0, Math.sin(t * 23)), 6) * u);
    leaders.forEach((b, i) => b.set(range(u, 0.15 + i * 0.12, 0.9), 0.55 + 0.45 * Math.abs(Math.sin(t * 40 + i))));
    relax(m, t, { neck: [-0.45, 0, 0], head: [-0.3, 0, 0] });
    hairRise(m, 1 + 0.05 * Math.sin(t * 35));
    m.setFace({ wide: 1, brow: 1, worry: 1, o: 0.4, look: [0, 0.9] });
    const hp = m.headPos();
    // low angle up past his face to the glowing sky
    place(c, [0.12, hp.y - 0.45, 1.05 - u * 0.2], [0, hp.y + 1.6 + u * 0.8, -3.5]);
    addShake(c, t, 1 + u * 2, 2);
    return { bloom: 1.1, exposure: 1.15 };
  } };
}

// ============ 2: the strike ============
function s_strike({ makeStage }) {
  const S = storm(makeStage, { flick: 0 });
  const m = makePerson(MAN); S.scene.add(m.root);
  hairRise(m, 1);
  const hp0 = m.headPos();
  const b = bolt(V(1.2, 12, -3), hp0.clone().add(V(0, 0.12, 0)), { seed: 9, width: 0.03, branches: 7, jag: 0.3 }); S.scene.add(b);
  const flash = new THREE.PointLight(0xdfe9ff, 0, 30, 1); flash.position.copy(hp0).add(V(0, 0.6, 0.5)); S.scene.add(flash);
  const sp = sparks(140, { speed: 2.5, spread: 1.4, gravity: -5, life: 0.6, color: [0.75, 0.85, 1], size: 0.03, seed: 2, dir: V(0, 1, 0) }); sp.position.copy(hp0); S.scene.add(sp);
  const c = cam(38);
  const T = w('does', 'l3', 2, 0.55);        // impact lands on "does"
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t, t > T ? Math.exp(-(t - T) * 5) * 2 : 0.6 * range(t, 0, T) * Math.pow(Math.max(0, Math.sin(t * 19)), 8));
    const p = range(t, T - 0.12, T);
    const bright = t < T ? 0.8 : Math.max(0.15, (0.6 + 0.4 * Math.sin(t * 60)) * Math.exp(-(t - T) * 1.4));
    b.set(p, bright);
    flash.intensity = t > T ? 120 * Math.exp(-(t - T) * 6) : 0;
    sp.update(t - T);
    const jolt = t > T ? Math.exp(-(t - T) * 3) : 0;
    relax(m, t, { spine: [-0.2 * jolt, 0, 0], neck: [-0.3 * jolt - 0.3, 0, 0], lSh: [0, 0, 1.0 * jolt + 0.14], rSh: [0, 0, -1.0 * jolt - 0.14], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0] });
    m.setHand('l', 'open'); m.setHand('r', 'open');
    m.setFace({ wide: 1, brow: 1, o: t > T ? 1 : 0.3, jaw: t > T ? 0.6 : 0.1 });
    // wide shot: bolt from the clouds to him
    place(c, [2.6, 1.6, 5.2], [0.2, 3.2, -0.6]);
    if (t > T) addShake(c, t, 6 * Math.exp(-(t - T) * 3), 5);
    return { bloom: 1.6, exposure: 1.0 + 0.8 * (t > T ? Math.exp(-(t - T) * 6) : 0), flash: t > T ? [235, 242, 255, 0.9 * Math.exp(-(t - T) * 12)] : null };
  } };
}

// ============ 3: slow-mo: five times hotter than the sun ============
function s_hot({ makeStage }) {
  const S = storm(makeStage, { flick: 0, n: 500, area: 3 });
  const m = makePerson(MAN); S.scene.add(m.root);
  hairRise(m, 1.1);
  const hp = m.headPos();
  const top = hp.clone().add(V(0, 0.13, 0));
  const b = bolt(top.clone().add(V(0.3, 3, -0.4)), top, { seed: 31, width: 0.018, branches: 3, jag: 0.35 }); S.scene.add(b);
  const heat = glow(0xff8a2a, 0.3); heat.position.copy(top); S.scene.add(heat);
  const core = glow(0xffffff, 0.12); core.position.copy(top); S.scene.add(core);
  const sp = sparks(120, { speed: 0.7, spread: 1.6, gravity: -2, life: 0.9, color: [1, 0.7, 0.35], size: 0.018, seed: 6, dir: V(0, 1, 0) }); sp.position.copy(top); S.scene.add(sp);
  const lamp = new THREE.PointLight(0xffc890, 4, 2, 1.5); lamp.position.copy(top).add(V(0, 0.1, 0.25)); S.scene.add(lamp);
  const c = cam(34);
  const cut = D(3) * 0.5;
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t * 0.15, 0.6);
    S.rn.update(t * 0.12);                           // slow motion rain
    b.set(1, 0.85 + 0.15 * Math.sin(t * 25));
    heat.scale.setScalar(0.25 + 0.06 * Math.sin(t * 9) + range(t, 0, 0.6) * 0.08);
    sp.update((t % 0.9));
    relax(m, t, { neck: [-0.35, 0, 0], head: [-0.2, 0, 0] });
    m.setFace({ wide: 1, brow: 1, o: 0.9, jaw: 0.5, blink: 0 });
    if (t < cut) lookFrom(c, top.clone().add(V(0, -0.1, 0)), lerp(0.9, 0.7, t / cut), 0.5 + t * 0.25, 0.05, 34);
    else lookFrom(c, top.clone().add(V(0, -0.05, 0)), lerp(1.4, 1.2, range(t, cut, D(3))), -0.6 - (t - cut) * 0.2, 0.25, 34);
    return { bloom: 0.6, exposure: 0.85 };
  } };
}

// x-ray man with current paths over the skin + heart
function xrayMan(scene) {
  const m = makePerson(MAN); scene.add(m.root);
  relax(m, 0, { lSh: [0, 0, 0.45], rSh: [0, 0, -0.45], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0] }); hairRise(m, 1); m.setFace({ wide: 1, o: 0.6 });
  m.root.updateMatrixWorld(true);
  toXray(m.root, 0x7fe8ff);
  const P = k => m.j[k].getWorldPosition(V());
  const hp = m.headPos(), top = hp.clone().add(V(0, 0.12, 0));
  const off = (p, x, z) => p.clone().add(V(x, 0, z));
  // over the skin: head -> shoulder -> arm/side -> leg -> foot (both sides, front surface)
  const paths = [
    [top, off(hp, 0.09, 0.05), off(P('lSh'), 0.03, 0.09), off(P('chest'), 0.13, 0.14), off(P('spine'), 0.13, 0.12), off(P('lHip'), 0.03, 0.1), off(P('lKn'), 0.0, 0.08), off(P('lAn'), 0.0, 0.07), off(P('lAn'), 0.0, 0.07).add(V(0, -0.08, 0.06))],
    [top, off(hp, -0.09, 0.05), off(P('rSh'), -0.03, 0.09), off(P('chest'), -0.13, 0.14), off(P('spine'), -0.13, 0.12), off(P('rHip'), -0.03, 0.1), off(P('rKn'), 0.0, 0.08), off(P('rAn'), 0.0, 0.07), off(P('rAn'), 0.0, 0.07).add(V(0, -0.08, 0.06))],
    [top, off(hp, 0.0, -0.1), off(P('neck'), 0, -0.08), off(P('chest'), 0.05, -0.12), off(P('spine'), 0.06, -0.12), off(P('lHip'), 0.0, -0.08), off(P('lKn'), 0.0, -0.07), off(P('lAn'), 0.0, -0.06)],
    [off(P('lSh'), 0.05, 0.05), off(P('lEl'), 0.04, 0.04), off(P('lWr'), 0.04, 0.03), off(P('lWr'), 0.02, 0.02).add(V(0.02, -0.12, 0))],
    [off(P('rSh'), -0.05, 0.05), off(P('rEl'), -0.04, 0.04), off(P('rWr'), -0.04, 0.03), off(P('rWr'), -0.02, 0.02).add(V(-0.02, -0.12, 0))],
  ];
  const cur = paths.map((p, i) => { const c = currentPath(p, { radius: 0.009, speed: 2.2 + i * 0.3 }); scene.add(c); return c; });
  const C = P('chest');
  const h = heart(); h.scale.setScalar(1.25); h.position.copy(C).add(V(0.035, 0.11, 0.06)); scene.add(h);
  const hg = glow(0xff2040, 0.3); h.add(hg);
  const inner = currentPath([off(P('lSh'), 0.03, 0.06), off(C, 0.06, 0.08).add(V(0, 0.16, 0)), h.position.clone()], { radius: 0.007, color: 0xfff2a0, speed: 3, dash: 5 });
  scene.add(inner);
  return { m, cur, heart: h, hg, inner, hp, top, C };
}
function xrayStage(makeStage) {
  const scene = makeStage({ shadowSize: 2 });
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x031326); u.mid.value.set(0x07324e); u.horizon.value.set(0x0d5b80); u.floorC.value.set(0x041a2a);
  return scene;
}

// ============ 4: most of it races over the wet skin ============
function s_skin({ makeStage }) {
  const scene = xrayStage(makeStage);
  const X = xrayMan(scene);
  const sp = sparks(60, { speed: 0.6, spread: 2, gravity: -1, life: 0.4, color: [0.6, 0.9, 1], size: 0.015, seed: 8 }); scene.add(sp);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const u = t / D(4);
    X.cur.forEach((cp, i) => cp.update(t, range(t, i * 0.08, 0.7 + i * 0.08)));
    X.inner.update(t, 0);
    X.heart.scale.setScalar(1.25 * (1 + 0.1 * Math.pow(Math.max(0, Math.sin(t * 9)), 6)));
    const fp = X.cur[0].curve.getPointAt(Math.min(1, range(t, 0, 0.7)));
    sp.position.copy(fp); sp.update(t % 0.4);
    lookFrom(c, V(0, lerp(1.45, 0.9, easeInOut(u)), 0), lerp(1.7, 2.3, u), 0.45 - u * 0.5, 0.12, 34);
    return { bloom: 1.6, exposure: 1.1 };
  } };
}

// ============ 5: rain turns to steam ============
function s_steam({ makeStage }) {
  const S = storm(makeStage, { flick: 0, n: 600, area: 4 });
  const m = makePerson(MAN); S.scene.add(m.root);
  hairRise(m, 0.8);
  relax(m, 0, {}); m.root.updateMatrixWorld(true);
  const pts = ['neck', 'chest', 'lSh', 'rSh', 'spine', 'lEl', 'rEl', 'lKn', 'rKn'].map(k => m.j[k].getWorldPosition(V()).add(V(0, 0, 0.08)));
  pts.push(m.headPos().add(V(0, 0.08, 0)));
  const st = steam(pts, { n: 7, size: 0.22, rise: 0.9 }); S.scene.add(st);
  const cur = currentPath([m.headPos().add(V(0.1, 0.05, 0.08)), m.j.lSh.getWorldPosition(V()).add(V(0.06, 0, 0.1)), m.j.spine.getWorldPosition(V()).add(V(0.15, 0, 0.12)), m.j.lKn.getWorldPosition(V()).add(V(0.03, 0, 0.09)), m.j.lAn.getWorldPosition(V()).add(V(0, 0, 0.08))], { radius: 0.007, speed: 3 });
  S.scene.add(cur);
  const glowM = new THREE.PointLight(0xa8d8ff, 8, 2.5, 1.5); glowM.position.set(0.3, 1.2, 0.8); S.scene.add(glowM);
  const c = cam(36);
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t, 0.3 + 0.3 * Math.abs(Math.sin(t * 31)));
    st.update(t);
    cur.update(t, 1 - range(t, 0.6, 1.4));
    glowM.intensity = 10 * (0.5 + 0.5 * Math.abs(Math.sin(t * 40))) * (1 - range(t, 0.5, 1.6));
    const jit = Math.sin(t * 60) * 0.03 * (1 - range(t, 0, 1.4));
    relax(m, t, { spine: [-0.12, jit, 0], neck: [-0.25, 0, jit], lSh: [0, 0, 0.7 + jit], rSh: [0, 0, -0.7 - jit], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0] });
    m.setHand('l', 'open'); m.setHand('r', 'open');
    m.setFace({ wide: 1, brow: 1, o: 0.8, jaw: 0.5, blink: 0 });
    const u = easeOut(t / D(5));
    lookFrom(c, V(0, lerp(1.2, 1.35, u), 0), lerp(2.4, 1.8, u), -0.55 + u * 0.4, 0.05, 36);
    addShake(c, t, 1.2, 3);
    return { bloom: 1.2, exposure: 1.15 };
  } };
}

// ============ 6: shoes blasted off ============
function s_shoes({ makeStage }) {
  const S = storm(makeStage, { flick: 0, n: 500, area: 3 });
  const m = makePerson(MAN); S.scene.add(m.root);
  relax(m, 0, {}); m.root.updateMatrixWorld(true);
  const shoeMat = m.M.shoe, soleMat = m.M.sole;
  const mk = () => { const g = new THREE.Group(); const a = new THREE.Mesh(new THREE.SphereGeometry(0.058, 24, 16), shoeMat); a.scale.set(1, 0.7, 2); const b2 = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), soleMat); b2.scale.set(1, 0.3, 2.05); b2.position.y = -0.025; g.add(a, b2); g.traverse(o => { o.castShadow = true; }); return g; };
  const L = mk(), R = mk(); S.scene.add(L, R);
  const sock = new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.9 });
  const socks = ['lAn', 'rAn'].map(k => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), sock); s.scale.set(1, 0.7, 1.9); s.position.set(0, -0.04, 0.04); m.j[k].add(s); s.visible = false; return s; });
  const pL = m.j.lAn.getWorldPosition(V()).add(V(0, -0.035, 0.045)), pR = m.j.rAn.getWorldPosition(V()).add(V(0, -0.035, 0.045));
  const sp = sparks(90, { speed: 2, spread: 2, gravity: -6, life: 0.6, color: [0.7, 0.85, 1], size: 0.025, seed: 12, dir: V(0, 1, 0) }); sp.position.set(0, 0.05, 0.05); S.scene.add(sp);
  const st = steam([pL, pR], { n: 10, size: 0.2, rise: 0.8, seed: 3 }); S.scene.add(st);
  const c = cam(40);
  const T = w('blasts', 'l7', 6, 0.15) + 0.05;
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t, t > T ? Math.exp(-(t - T) * 4) : 0);
    const k = Math.max(0, t - T);
    shoeMat.visible = true; soleMat.visible = true;
    const fly = (g, p0, dir, spin) => { g.visible = true; g.position.copy(p0).add(V(dir * 1.6 * k, 3.2 * k - 4.9 * k * k, 0.5 * k)); g.rotation.set(-spin * k * 9, 0, dir * k * 7); };
    if (t < T) { L.position.copy(pL); R.position.copy(pR); L.rotation.set(0, 0, 0); R.rotation.set(0, 0, 0); }
    else { fly(L, pL, 1, 1); fly(R, pR, -1, -1); }
    if (L.position.y < 0.03 && t > T + 0.3) { L.position.y = 0.03; R.position.y = 0.03; }
    socks.forEach(s => { s.visible = t >= T; });
    // hide the shoes that are part of the body (they live in the ankle groups)
    m.j.lAn.children.slice(1, 3).forEach(o => { o.visible = false; }); m.j.rAn.children.slice(1, 3).forEach(o => { o.visible = false; });
    sp.update(t - T); st.update(t - T);
    const jolt = t > T ? Math.exp(-k * 4) : 0;
    relax(m, t, { lHip: [0, 0, 0.06 + 0.25 * jolt], rHip: [0, 0, -0.06 - 0.25 * jolt], lAn: [0.3 * jolt, 0, -0.06], rAn: [0.3 * jolt, 0, 0.06] });
    // low on the wet ground, looking at the feet
    place(c, [lerp(1.3, 1.5, t / D(6)), 0.35, lerp(1.9, 2.2, t / D(6))], [0, 0.35 + k * 0.3, 0]);
    if (t > T) addShake(c, t, 4 * Math.exp(-k * 3), 6);
    return { bloom: 1.2, exposure: 1.1, flash: t > T ? [220, 235, 255, 0.6 * Math.exp(-k * 9)] : null };
  } };
}

// ============ 7 + 8: current reaches the heart, heart stops (with monitor) ============
function s_heart({ makeStage }) {
  const scene = xrayStage(makeStage);
  const X = xrayMan(scene);
  const c = cam(30);
  const hit = w('heart', 'l8', 7, 0.7);
  return { scene, camera: c, update(t) {
    X.cur.forEach(cp => cp.update(t, 1));
    X.inner.update(t, range(t, 0.1, hit));
    const beat = Math.pow(Math.max(0, Math.sin(t * 7.5)), 6);
    const shock = t > hit ? Math.exp(-(t - hit) * 4) : 0;
    X.heart.scale.setScalar(1.25 * (1 + 0.12 * beat + 0.35 * shock));
    X.hg.scale.setScalar(0.3 + 1.4 * shock);
    const tg = X.heart.position.clone();
    lookFrom(c, tg.clone().lerp(X.C, 0.2), lerp(1.0, 0.55, easeInOut(range(t, 0, hit + 0.2))), 0.4 - t * 0.12, 0.1, 30);
    if (t > hit) addShake(c, t, 3 * shock, 4);
    return { bloom: 1.7, exposure: 1.1, flash: t > hit ? [255, 240, 160, 0.5 * shock] : null };
  } };
}
function s_stop({ makeStage }) {
  const scene = xrayStage(makeStage);
  const X = xrayMan(scene);
  const scr = ekgScreen(0.5, 0.28); scene.add(scr);
  const c = cam(32);
  const stop = w('stop', 'l9', 8, 0.55);
  return { scene, camera: c, update(t) {
    X.cur.forEach(cp => cp.update(t, 0));
    X.inner.update(t, 0);
    const alive = t < stop;
    const beat = alive ? Math.pow(Math.max(0, Math.sin(t * 9)), 8) : 0;
    X.heart.scale.setScalar(1.25 * (1 + 0.14 * beat));
    X.heart.children.forEach(o => { if (o.material?.emissiveIntensity !== undefined) o.material.emissiveIntensity = alive ? 0.6 : 0.6 * Math.exp(-(t - stop) * 3); });
    X.hg.scale.setScalar(alive ? 0.3 + beat * 0.3 : 0.3 * Math.exp(-(t - stop) * 4));
    scr.draw(t + 3, stop + 3);
    const hp = X.heart.position;
    scr.position.copy(hp).add(V(-0.36, 0.06, 0.25)); scr.lookAt(hp.clone().add(V(-0.2, 0.05, 1.6)));
    lookFrom(c, hp.clone().add(V(-0.17, 0.03, 0.1)), lerp(1.05, 0.9, t / D(8)), -0.15 + t * 0.03, 0.05, 32);
    return { bloom: 1.4, exposure: 1.05, flash: !alive ? [255, 0, 30, 0.16 * (0.5 + 0.5 * Math.sin(t * 10))] : null };
  } };
}

// ============ 9 + 10: Lichtenberg fern on the skin (macro) ============
function skinSet(makeStage, seed) {
  const scene = makeStage({ shadowSize: 1.5, sunDir: [2, 5, 4] });
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x0e3b5c); u.mid.value.set(0x1f78a8); u.horizon.value.set(0x7fc9e8); u.floorC.value.set(0x0e3b5c);
  const F = fernTexture({ seed });
  const bump = F.tex;
  const geo = new THREE.PlaneGeometry(1.6, 1.6, 64, 64);
  const pa = geo.attributes.position; for (let i = 0; i < pa.count; i++) { const x = pa.getX(i), y = pa.getY(i); pa.setZ(i, -x * x * 0.45 - y * y * 0.12); }
  geo.computeVertexNormals();
  const back = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: F.tex, bumpMap: bump, bumpScale: 0.6, roughness: 0.55, sheen: 0.5, sheenColor: new THREE.Color(0xffc0a0), clearcoat: 0.25, clearcoatRoughness: 0.5 }));
  back.position.set(0, 1.0, 0); scene.add(back);
  const lamp = new THREE.PointLight(0xffe0c8, 6, 4, 1.5); lamp.position.set(0.4, 1.6, 1.0); scene.add(lamp);
  return { scene, F, back };
}
function s_fern({ makeStage }) {
  const { scene, F } = skinSet(makeStage, 11);
  const c = cam(34);
  const g0 = w('red', 'l10', 9, 0.4);
  return { scene, camera: c, update(t) {
    F.draw(easeOut(range(t, g0 - 0.2, D(9) + 0.3)));
    const u = easeInOut(t / D(9));
    place(c, [lerp(-0.2, 0.15, u), lerp(1.55, 1.45, u), lerp(0.45, 0.55, u)], [lerp(-0.15, 0.1, u), lerp(1.45, 1.25, u), -0.02]);
    return { bloom: 0.5, exposure: 1.1, dof: { focus: 0.55, aperture: 0.004, maxblur: 0.01 } };
  } };
}
function s_map({ makeStage }) {
  const { scene, F } = skinSet(makeStage, 11);
  F.draw(1);
  // a glowing pulse runs down the branches = "where it flowed"
  const pulse = glow(0xff6070, 0.25); scene.add(pulse);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const u = easeInOut(t / D(10));
    const yy = lerp(1.2, 0.25, range(t, 0.1, D(10) - 0.2));
    pulse.position.set(0.05 * Math.sin(t * 5), yy + 0.4, 0.04);
    pulse.material.opacity = 0.6 + 0.4 * Math.sin(t * 12);
    place(c, [0, lerp(1.4, 1.2, u), lerp(0.7, 1.9, u)], [0, lerp(1.3, 1.0, u), 0]);
    return { bloom: 0.8, exposure: 1.1 };
  } };
}

// ============ 11 + 12: on the ground... he wakes up, sits up, grins ============
function s_wake({ makeStage }) {
  const S = storm(makeStage, { flick: 0.4, n: 500, area: 4 });
  const m = makePerson(MAN); S.scene.add(m.root);
  m.root.rotation.x = -Math.PI / 2; m.root.position.set(0, 0.12, -0.95);
  hairRise(m, 0.25);
  const sock = new THREE.MeshStandardMaterial({ color: 0xf2f2f2 });
  ['lAn', 'rAn'].forEach(k => { m.j[k].children.slice(1, 3).forEach(o => { o.visible = false; }); const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), sock); s.scale.set(1, 0.7, 1.9); s.position.set(0, -0.04, 0.04); m.j[k].add(s); });
  const st = steam([V(0, 0.2, -0.3), V(0.1, 0.2, 0.1), V(-0.1, 0.2, 0.5)], { n: 4, size: 0.16, rise: 0.3, life: 2.4, seed: 8 }); S.scene.add(st);
  const c = cam(34);
  const open = D(11) * 0.55;
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t); st.update(t % 2.4);
    relax(m, t, { lSh: [0, 0, 0.5], rSh: [0, 0, -0.5], lEl: [-0.1, 0, 0], rEl: [-0.1, 0, 0], neck: [0, 0.3 - range(t, open, open + 0.5) * 0.3, 0] });
    const bl = t < open ? 1 : t < open + 0.25 ? 0.4 : blinkAt(t, [open + 0.5, open + 0.7]);
    m.setFace({ blink: bl, worry: 0.5, brow: 0.2 + range(t, open, open + 0.3) * 0.5, wide: range(t, open + 0.3, open + 0.6) * 0.6, look: [0, 0] });
    const hp = m.headPos();
    // top-down, slowly turning and dropping towards his face
    const u = easeInOut(t / D(11));
    c.position.set(hp.x + Math.sin(u * 0.6) * 0.1, hp.y + lerp(1.6, 0.8, u), hp.z + 0.05); c.up.set(Math.sin(0.3 + u * 0.6), 0, -Math.cos(0.3 + u * 0.6)); c.lookAt(hp); c.fov = 34;
    return { bloom: 0.6, exposure: 1.15 };
  } };
}
function s_survive({ makeStage }) {
  const S = storm(makeStage, { flick: 0.2, n: 400, area: 4 });
  const sky = S.scene.userData.sky.material.uniforms;
  const m = makePerson(MAN); S.scene.add(m.root);
  const sock = new THREE.MeshStandardMaterial({ color: 0xf2f2f2 });
  ['lAn', 'rAn'].forEach(k => { m.j[k].children.slice(1, 3).forEach(o => { o.visible = false; }); const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), sock); s.scale.set(1, 0.7, 1.9); s.position.set(0, -0.04, 0.04); m.j[k].add(s); });
  const c = cam(32);
  const nine = w('nine', 'l13', 12, 0.1);
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t);
    // sky brightens a little as hope comes back
    const hope = range(t, nine, D(12));
    sky.top.value.setHex(0x0a1020).lerp(new THREE.Color(0x2a6aa0), hope * 0.6);
    const sit = easeOut(range(t, 0, 0.7));
    m.root.position.set(0, lerp(0.12, 0.0, sit), lerp(-0.95, 0, sit)); m.root.rotation.x = lerp(-Math.PI / 2, 0, sit);
    hairRise(m, 0.25 + 0.05 * Math.sin(t * 3));
    relax(m, t, { pelvis: [0, 0, 0], lHip: [-1.5, 0, 0.1], rHip: [-1.5, 0, -0.1], lKn: [0.1, 0, 0], rKn: [0.1, 0, 0], drop: -0.62, spine: [0.1, 0, 0], lSh: [0.3, 0, 0.35], rSh: [-1.3 * range(t, nine, nine + 0.4), 0, -0.35], rEl: [-0.4 - 0.9 * range(t, nine, nine + 0.4), 0, 0], lEl: [-0.3, 0, 0] });
    m.setHand('r', t > nine ? 'fist' : 'open');
    const g = range(t, nine - 0.2, nine + 0.2);
    m.setFace({ smile: 0.3 + g * 0.6, wide: 0.6 - g * 0.3, brow: 0.6, blink: blinkAt(t, [0.9, nine + 1.0]), look: [0, 0.1] });
    const hp = m.headPos();
    const u = easeInOut(t / D(12));
    place(c, [lerp(0.9, 0.35, u), lerp(0.75, hp.y + 0.02, u), lerp(1.8, 1.1, u)], [hp.x, hp.y - 0.15 + u * 0.1, hp.z]);
    return { bloom: 0.8, exposure: 1.2 + hope * 0.15 };
  } };
}

// ============ 13: so get inside. fast. (runs in, door slams, bolt hits outside) ============
function s_run({ makeStage }) {
  const S = storm(makeStage, { flick: 0.6, n: 1200, area: 9 });
  const H = house(); H.position.set(0, 0, -6); S.scene.add(H);
  const m = makePerson(MAN); S.scene.add(m.root);
  const sock = new THREE.MeshStandardMaterial({ color: 0xf2f2f2 });
  ['lAn', 'rAn'].forEach(k => { m.j[k].children.slice(1, 3).forEach(o => { o.visible = false; }); const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), sock); s.scale.set(1, 0.7, 1.9); s.position.set(0, -0.04, 0.04); m.j[k].add(s); });
  const strikeP = V(1.15, 0.02, -4.3);
  const b = bolt(V(-0.8, 12, -5), strikeP, { seed: 44, width: 0.05, branches: 6, haloK: 2.2 }); S.scene.add(b);
  const gg = glow(0xcfe0ff, 2.2); gg.position.copy(strikeP).add(V(0, 0.3, 0)); S.scene.add(gg);
  const scorch = new THREE.Mesh(new THREE.CircleGeometry(0.5, 32), new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true, opacity: 0 })); scorch.rotation.x = -Math.PI / 2; scorch.position.copy(strikeP).add(V(0, 0.01, 0)); S.scene.add(scorch);
  const sp = sparks(220, { speed: 3.5, spread: 1.2, gravity: -8, life: 0.9, color: [1, 0.85, 0.5], size: 0.12, seed: 5, dir: V(0, 1, 0) }); sp.position.copy(strikeP); S.scene.add(sp);
  const c = cam(38);
  const dur = D(13);
  const tIn = dur * 0.62, tSlam = tIn + 0.18, tHit = tSlam + 0.22;
  return { scene: S.scene, camera: c, update(t) {
    S.tick(t, t > tHit ? 2 * Math.exp(-(t - tHit) * 4) : 0);
    const u = range(t, 0, tIn);
    const z = lerp(0.5, -4.85, u);
    m.root.visible = t < tIn + 0.05;
    m.root.position.set(0, Math.abs(Math.sin(t * 11)) * 0.05, z); m.root.rotation.y = Math.PI;
    const s = Math.sin(t * 11);
    relax(m, t, { spine: [0.25, 0, 0], lHip: [-0.9 * s, 0, 0.05], rHip: [0.9 * s, 0, -0.05], lKn: [0.3 + 0.8 * Math.max(0, s), 0, 0], rKn: [0.3 + 0.8 * Math.max(0, -s), 0, 0], lSh: [0.9 * s, 0, 0.2], rSh: [-0.9 * s, 0, -0.2], lEl: [-1.4, 0, 0], rEl: [-1.4, 0, 0] });
    hairRise(m, 0.6);
    m.setFace({ wide: 1, brow: 1, o: 0.5 });
    H.set(range(t, tIn, tSlam));
    b.set(range(t, tHit - 0.1, tHit), t > tHit ? Math.max(0, (0.6 + 0.4 * Math.sin(t * 60)) * Math.exp(-(t - tHit) * 2.5)) : 0);
    sp.update(t - tHit);
    gg.visible = t > tHit; gg.material.opacity = t > tHit ? Math.exp(-(t - tHit) * 1.5) : 0; scorch.material.opacity = t > tHit ? 0.7 : 0;
    // chase cam behind him, then hold on the door as the bolt hits
    const k = easeOut(range(t, 0, tIn));
    const cz = Math.max(z + 2.4, 0.4) + (t > tSlam ? (t - tSlam) * 0.25 : 0); place(c, [0.7, 1.55, cz], [0.2, 1.1, Math.min(z - 1.5, -5.4)]);
    if (t > tSlam) addShake(c, t, 3 * Math.exp(-(t - tSlam) * 5) + 5 * (t > tHit ? Math.exp(-(t - tHit) * 3) : 0), 8);
    return { bloom: 1.4, exposure: 1.1 + (t > tHit ? 1.2 * Math.exp(-(t - tHit) * 4) : 0), flash: t > tHit ? [230, 240, 255, 0.85 * Math.exp(-(t - tHit) * 6)] : null };
  } };
}

const FN = [s_hair, s_sky, s_strike, s_hot, s_skin, s_steam, s_shoes, s_heart, s_stop, s_fern, s_map, s_wake, s_survive, s_run];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 3: [D(3) * 0.5] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
