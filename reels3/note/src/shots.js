// "Can You Spot a Fake $100 Bill?" — AH MARKETS Short, three.js. Look: night corner shop, pink/cyan neon, UV purple.
// Cast: cashier (Rosa), nervous customer in a cap, man checking his wallet. Note art is our own stylised design.
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { register } from './nineprops.js';
import { wallet } from './burnprops.js';
import { heroNote, featPos, FEAT, NW, NH, nightShop, counter, uvLamp, phone, cap, bigStamp, check, glow, textPlate, canvasTex } from './noteprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('fake', 'l1', 1.3), B(1) - 0.05, 'REAL OR FAKE?', 64, 54],
  [Wd('woven', 'l3', B(2) + 1.4), B(3) - 0.05, 'WOVEN IN, NOT PRINTED', 50],
  [Wd('hundreds', 'l4', B(3) + 1.2), B(4) - 0.05, 'BELLS → 100s', 70],
  [Wd('green', 'l6', B(5) + 2.0), B(6) - 0.05, 'COPPER → GREEN', 60],
  [Wd('ghost', 'l8', B(7) + 1.6), B(8) - 0.05, 'HIDDEN PORTRAIT', 58],
  [Wd('pink', 'l9', B(8) + 2.2), B(9) - 0.05, 'GLOWS PINK', 72],
  [Wd('back', 'l11', B(10) + 0.8), B(11) - 0.05, "DON'T HAND IT BACK", 52, 62],
  [Wd('wallet', 'l12', B(11) + 1.8), B(11) + D(11) * 0.92, 'CHECK YOURS', 70],
];

const CASHIER = { kind: 'woman', skin: SKIN.brown, hair: 0x1a1010, hairStyle: 'bun', shirt: 0x6a2aa8, trim: 0xff3aa8, pants: 0x22222e, shoes: 0x111111, sleeves: 'long', eyes: 0x2a1a10 };
const CUSTOMER = { kind: 'man', skin: SKIN.tan, hair: 0x8a6a3a, hairStyle: 'short', shirt: 0x3a4a3a, trim: 0x2a2a2a, pants: 0x2a2e36, shoes: 0x3a2a1a, sleeves: 'long', eyes: 0x3a5a7a };
const DAD = { kind: 'man', skin: SKIN.tan, hair: 0x2a1a10, hairStyle: 'tousled', shirt: 0xf2c230, trim: 0xffffff, pants: 0x2a4f8f, shoes: 0x111111, eyes: 0x3a2a1a };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
// living face: blinks, eye darts and brow twitches on top of the acted expression
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.6 + seed) % 3;
  const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.08, lk[1] + R(0.4) * 0.05], brow: (f.brow || 0) + R(1.1) * 0.12, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.7, [2.4])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function reach(p, side, tgt, out = 0.4) {
  p.root.updateMatrixWorld(true);
  const s = side === 'r' ? -1 : 1;
  const pole = p.root.localToWorld(V(s * out, 0.7, -0.35));
  const hint = p.root.localToWorld(V(0, 1, 0)).sub(p.root.getWorldPosition(V()));
  ikArm(p, side, tgt, pole, hint, 0.3, 0.335);
}
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
function night(scene, k = 0.45) { skyTo(scene, 0x07060e, 0x100c1c, 0x1a1428, 0x07060e); scene.children.filter(o => o.isDirectionalLight || o.isHemisphereLight).forEach(o => { o.intensity *= k; }); scene.children.filter(o => o.isDirectionalLight).forEach(o => o.color.set(0xd8d0ff)); }
// a shop set: counter, register, cashier behind it
function shopSet(scene, { cashier = true, customer = true } = {}) {
  const S = nightShop(scene);
  const C = counter(); scene.add(C);
  const reg = register(); reg.position.set(-0.6, C.topY, -0.05); reg.rotation.y = Math.PI; scene.add(reg);
  reg.win.visible = false;
  let ca = null, cu = null;
  if (cashier) { ca = makePerson(CASHIER); ca.root.position.set(0.05, 0, -0.6); scene.add(ca.root); }
  if (customer) { cu = makePerson(CUSTOMER); cu.root.position.set(0.15, 0, 0.75); cu.root.rotation.y = Math.PI; scene.add(cu.root); const h = cap(0x1a1a1a); cu.j.head.add(h); h.position.set(0, 0.165, -0.01); h.rotation.x = -0.15; }
  return { S, C, reg, ca, cu };
}
// macro stage: big note floating over the counter, blurred neon behind
function macroSet(scene) { const S = nightShop(scene); const C = counter(); scene.add(C); return { S, C }; }
function holdNote(p, side, note, tgt, face = V(0, 0, 1)) { reach(p, side, tgt, 0.45); p.setHand(side, 'pinch'); note.position.copy(tgt).add(V(side === 'r' ? -0.07 : 0.07, 0.03, 0.02)); note.lookAt(note.position.clone().add(face)); }

// ============ 0: hook — a hundred slapped on the counter ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); night(scene); const { C, ca, cu } = shopSet(scene);
  const n = heroNote({ fake: true }); scene.add(n); n.scale.setScalar(1.6);
  const c = cam(34); const T = D(0), slap = 0.3, cut = T * 0.45;
  return { scene, camera: c, update(t) {
    relax(cu, t, { neck: [0.15, 0, 0] }); relax(ca, t, { neck: [0.25, 0, 0] });
    const slide = easeOut(range(t, slap, slap + 0.6));
    const onC = V(lerp(0.12, 0.05, slide), C.topY + 0.003, lerp(0.38, 0.05, slide));
    if (t < cut) {
      const handP = t < slap ? V(0.12, C.topY + 0.25 - easeIn(t / slap) * 0.24, 0.38) : onC.clone().add(V(0, 0.01, 0.03));
      reach(cu, 'l', handP, 0.4); cu.setHand('l', 'open');
      n.position.copy(t < slap ? handP.clone().add(V(0, -0.005, 0)) : onC); n.rotation.set(-Math.PI / 2, 0, 0.3);
      live(ca, { wide: 0.3 + 0.4 * range(t, slap, slap + 0.2), brow: 0.6, look: [0, -0.6] }, t, 2);
      live(cu, { worry: 0.5, look: [0.3, 0] }, t, 3);
      place(c, [1.25, 1.6, 1.45], [0.0, 1.15, -0.1]); c.fov = 36;
      if (t > slap && t < slap + 0.2) addShake(c, t, 5, 1);
      return { bloom: 0.9, flash: t > slap && t < slap + 0.05 ? [255, 255, 255, 0.35] : null };
    }
    // close-up: cashier lifts it to her eyes, one brow up
    const hp = local(ca, 0.12, 1.42, 0.38); holdNote(ca, 'r', n, hp, V(0.0, 0.0, 1)); n.scale.setScalar(1.6); n.rotation.z += Math.sin(t * 2) * 0.05;
    live(ca, { brow: -0.5, worry: 0.2, smile: 0.1, wide: 0.1, look: [-0.3, -0.1] }, t, 2);
    const hd = ca.headPos(), k = easeOut(range(t, cut, T)); place(c, [hd.x + 0.1, hd.y - 0.08, hd.z + lerp(0.95, 0.8, k)], [hd.x + 0.06, hd.y - 0.1, hd.z]);
    return { bloom: 0.8, dof: { focus: 0.85, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: a real one hides secrets — side by side ============
function s_secrets({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); night(scene); macroSet(scene);
  const real = heroNote(), fake = heroNote({ fake: true }); real.scale.setScalar(3); fake.scale.setScalar(3); scene.add(real, fake);
  const tr = textPlate('REAL', 0.16, 0.06, '#fff', '#22c25a'), tf = textPlate('???', 0.16, 0.06, '#fff', '#e8262a'); scene.add(tr, tf);
  const c = cam(34); const T = D(1);
  return { scene, camera: c, update(t) {
    const a = easeOut(range(t, 0, 0.5)), b = easeOut(range(t, 0.25, 0.75));
    real.position.set(lerp(-0.6, -0.115, a), 1.35, 0.3); real.rotation.set(0, 0.15 * Math.sin(t * 1.5), Math.PI / 2);
    fake.position.set(lerp(0.6, 0.115, b), 1.35, 0.3); fake.rotation.set(0, -0.15 * Math.sin(t * 1.5), Math.PI / 2);
    real.set({ t }); fake.set({ t });
    tr.position.set(real.position.x, 1.63, 0.32); tf.position.set(fake.position.x, 1.63, 0.32);
    tr.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.5, 0.7)))); tf.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.7, 0.9))));
    const k = easeInOut(t / T); place(c, [0, 1.38, 0.3 + lerp(1.6, 1.4, k)], [0, 1.37, 0.3]);
    return { bloom: 0.7, dof: { focus: 1.45, aperture: 0.002, maxblur: 0.012 } };
  } };
}

// big real/fake note held over the counter for macro shots; camera frames one feature
function macroShot(makeStage, { fake = false, feat, tiltFn, dist = 0.32, uv = false, badgeAt = null, ok = true, extra = null, lightFn = null, T }) {
  const scene = makeStage({ shadowSize: 2 }); night(scene); const { S } = macroSet(scene);
  const n = heroNote({ fake }); n.scale.setScalar(3); scene.add(n); n.position.set(0, 1.35, 0.3);
  const tag = textPlate(fake ? 'SUSPECT' : 'REAL', 0.09, 0.034, '#fff', fake ? '#e8262a' : '#22c25a'); scene.add(tag);
  const badge = check(ok, 0.05 * dist / 0.34); scene.add(badge); badge.visible = false;
  const x = extra ? extra(scene, n) : null;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const tilt = tiltFn(t);
    n.rotation.set(tilt * 0.45, 0, 0); n.set({ tilt, t, uv: uv ? 1 : 0, light: lightFn ? lightFn(t) : 0 });
    const fp = featPos(n, feat[0], feat[1]);
    tag.position.copy(fp).add(V(dist * 0.075, dist * 0.03, 0.04)); tag.scale.setScalar(0.45 * dist / 0.35);
    if (badgeAt != null) { badge.visible = t > badgeAt; badge.position.copy(fp).add(V(0, -dist * 0.1, 0.05)); badge.material.depthTest = false; badge.scale.setScalar(Math.max(0.001, kf(t, [[badgeAt, 0.2], [badgeAt + 0.12, 1.3], [badgeAt + 0.22, 1]]))); }
    if (x) x(t);
    const k = easeInOut(t / T); place(c, [fp.x + 0.02, fp.y - 0.02, fp.z + lerp(dist * 1.15, dist, k)], [fp.x, fp.y, fp.z]);
    return { bloom: 0.8, dof: { focus: dist, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 2: tilt it — blue ribbon woven into the paper (then x-ray weave) ============
function s_ribbon({ makeStage }) {
  const T = D(2), cut = T * 0.5;
  const A = macroShot(makeStage, { feat: [FEAT.ribbon, 0.5], tiltFn: t => Math.sin(t * 2.2) * 0.7, dist: 0.42, T: cut });
  // cut-away: slab of paper with the ribbon weaving in and out
  const scene = makeStage({ shadowSize: 2 }); night(scene); hideShadowFloor(scene);
  const slab = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.08, 0.3), new THREE.MeshStandardMaterial({ color: 0xf4f0e0, transparent: true, opacity: 0.5, roughness: 0.9, depthWrite: false })); slab.position.y = 1.3; scene.add(slab);
  const fibres = new THREE.Group(); const R = rng(8); for (let i = 0; i < 12; i++) { const f = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.1 + R() * 0.1, 5), std(0x9ab88a)); f.position.set((R() - 0.5) * 0.56, 1.3 + (R() - 0.5) * 0.06, (R() - 0.5) * 0.28); f.rotation.set(R() * 3, R() * 3, Math.PI / 2); fibres.add(f); } scene.add(fibres);
  const geo = new THREE.PlaneGeometry(0.6, 0.12, 80, 1); const pa = geo.attributes.position;
  for (let i = 0; i < pa.count; i++) { const x = pa.getX(i); pa.setXYZ(i, x, Math.sin(x / 0.6 * Math.PI * 6) * 0.05, pa.getY(i)); } geo.computeVertexNormals();
  const rib = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x3a78ff, side: THREE.DoubleSide, toneMapped: false })); rib.position.y = 1.3; scene.add(rib);
  const lt = textPlate('PAPER', 0.12, 0.04, '#fff', '#3a5a3a'); lt.position.set(-0.2, 1.4, 0.16); scene.add(lt);
  const c2 = cam(32);
  const B_ = { scene, camera: c2, update(t) {
    const g = easeOut(range(t, 0, T - cut)); rib.scale.x = Math.max(0.01, g); rib.position.x = -0.3 * (1 - g);
    place(c2, [0.06 - t * 0.04, 1.55, 0.6], [0, 1.3, 0]);
    return { bloom: 1.0 };
  } };
  return { get scene() { return this._t < cut ? A.scene : B_.scene; }, get camera() { return this._t < cut ? A.camera : B_.camera; }, _t: 0,
    update(t) { this._t = t; return t < cut ? A.update(t) : B_.update(t - cut); } };
}
// ============ 3: bells flip into hundreds ============
const s_bells = ({ makeStage }) => macroShot(makeStage, { feat: [FEAT.ribbon, 0.5], tiltFn: t => Math.sin(t * 2.6) * 0.9, dist: 0.26, T: D(3) });
// ============ 4: this one? just printed (then the cashier squints) ============
function s_printed({ makeStage }) {
  const T = D(4), cut = T * 0.55;
  const A = macroShot(makeStage, { fake: true, feat: [FEAT.ribbon, 0.5], tiltFn: t => Math.sin(t * 2.6) * 0.9, dist: 0.3, badgeAt: 0.6, ok: false, T: cut });
  const scene = makeStage({ shadowSize: 3 }); night(scene); const { ca } = shopSet(scene, { customer: false });
  const n = heroNote({ fake: true }); n.scale.setScalar(1.6); scene.add(n);
  const c2 = cam(32);
  const Bs = { scene, camera: c2, update(t) {
    relax(ca, t, { neck: [0.1, 0, 0.1 * Math.sin(t * 2)] });
    const hp = local(ca, 0.14, 1.36, 0.36); holdNote(ca, 'r', n, hp); n.rotation.x += Math.sin(t * 5) * 0.3;
    live(ca, { brow: -0.9, worry: 0.6, smile: 0, puff: 0.2, look: [-0.4, -0.2] }, t, 5);
    const hd = ca.headPos(); place(c2, [hd.x - 0.05, hd.y - 0.05, hd.z + 0.88], [hd.x, hd.y - 0.1, hd.z]);
    return { bloom: 0.7 };
  } };
  return { get scene() { return this._t < cut ? A.scene : Bs.scene; }, get camera() { return this._t < cut ? A.camera : Bs.camera; }, _t: 0,
    update(t) { this._t = t; return t < cut ? A.update(t) : Bs.update(t - cut); } };
}
// ============ 5: copper bell in the inkwell turns green ============
const s_ink = ({ makeStage }) => macroShot(makeStage, { feat: FEAT.ink, tiltFn: t => kf(t, [[0, -0.9], [0.9, -0.9], [1.8, 0.9], [2.4, 0.9], [3.2, -0.6]]), dist: 0.34, badgeAt: 2.0, ok: true, T: D(5) });
// ============ 6: it stays copper ============
const s_inkFake = ({ makeStage }) => macroShot(makeStage, { fake: true, feat: FEAT.ink, tiltFn: t => Math.sin(t * 4) * 0.9, dist: 0.34, badgeAt: 0.7, ok: false, T: D(6) });

// ============ 7: hold it to the light — hidden portrait ============
function s_light({ makeStage }) {
  const T = D(7), cut = T * 0.4;
  const scene = makeStage({ shadowSize: 3 }); night(scene); const { S, ca } = shopSet(scene, { customer: false });
  const n = heroNote(); n.scale.setScalar(1.6); scene.add(n);
  const c = cam(32);
  const A = { scene, camera: c, update(t) {
    relax(ca, t, { neck: [-0.3, 0.25, 0] });
    const up = easeOut(range(t, 0, 0.6));
    const hp = local(ca, 0.3, lerp(1.45, 1.8, up), 0.3); holdNote(ca, 'l', n, hp, V(0, -0.3, 1).normalize());
    n.set({ light: up * 0.3, t });
    live(ca, { wide: 0.4, brow: 0.6, look: [0.6, 0.7] }, t, 6);
    const hd = ca.headPos(); place(c, [hd.x - 0.1, hd.y - 0.25, hd.z + 1.7], [hd.x + 0.2, hd.y + 0.12, hd.z]);
    return { bloom: 0.9 };
  } };
  const M = macroShot(makeStage, { feat: [0.78, 0.5], tiltFn: () => 0, dist: 0.42, lightFn: t => easeOut(range(t, 0.2, 0.9)), T: T - cut,
    extra: (sc, note) => { const g = glow(0xfff2d8, 1.4); sc.add(g); return t => { g.position.copy(note.position).add(V(0, 0, -0.25)); g.material.opacity = 0.3 + 0.7 * range(t, 0.1, 0.8); }; } });
  return { get scene() { return this._t < cut ? A.scene : M.scene; }, get camera() { return this._t < cut ? A.camera : M.camera; }, _t: 0,
    update(t) { this._t = t; if (t < cut) return A.update(t); const r = M.update(t - cut); r.bloom = 1.1; return r; } };
}

// ============ 8: under a UV lamp, the thread glows pink ============
function s_uv({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); night(scene, 0.15); const { S, C } = macroSet(scene);
  S.pl.intensity = 0.6; S.tube.material.color.setRGB(0.15, 0.15, 0.2);
  const L = uvLamp(); L.position.set(0, C.topY + 0.32, 0.05); scene.add(L);
  const n = heroNote(); n.scale.setScalar(2.2); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, C.topY + 0.002, 0.05); scene.add(n);
  const purple = new THREE.PointLight(0x8a30ff, 0, 2, 1.2); purple.position.set(0, C.topY + 0.25, 0.1); scene.add(purple);
  const c = cam(32); const T = D(8), on = 0.7;
  return { scene, camera: c, update(t) {
    const flick = t < on ? 0 : t < on + 0.25 ? (Math.sin(t * 90) > 0 ? 1 : 0.2) : 1; L.set(flick * 0.6); purple.intensity = flick * 0.8;
    n.set({ uv: flick * easeOut(range(t, on, on + 0.5)), t });
    const th = featPos(n, FEAT.thread, 0.5); const k = easeInOut(t / T);
    place(c, [th.x + lerp(0.25, 0.08, k), th.y + lerp(0.55, 0.32, k), th.z + lerp(0.3, 0.16, k)], [lerp(0, th.x, k), th.y, lerp(0.05, th.z, k)]);
    return { bloom: 0.8 + flick * 0.3 };
  } };
}

// ============ 9: nothing. it's fake! (then the customer sweats) ============
function s_fake({ makeStage }) {
  const T = D(9), cut = T * 0.5;
  const scene = makeStage({ shadowSize: 2 }); night(scene, 0.15); const { S, C } = macroSet(scene);
  S.pl.intensity = 0.6; S.tube.material.color.setRGB(0.15, 0.15, 0.2);
  const L = uvLamp(); L.position.set(0, C.topY + 0.32, 0.05); scene.add(L); L.set(0.6);
  const pr = new THREE.PointLight(0x8a30ff, 0.8, 2, 1.2); pr.position.set(0, C.topY + 0.25, 0.1); scene.add(pr);
  const n = heroNote({ fake: true }); n.scale.setScalar(2.2); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, C.topY + 0.002, 0.05); scene.add(n); n.set({ uv: 1 });
  const st = bigStamp('FAKE'); scene.add(st);
  const c = cam(32);
  const A = { scene, camera: c, update(t) {
    const th = featPos(n, FEAT.thread, 0.5); place(c, [th.x + 0.06, th.y + 0.5, th.z + 0.25], [th.x * 0.5, th.y, th.z * 0.5]);
    const s = kf(t, [[0.25, 2.4], [0.38, 0.95], [0.48, 1.0]], easeIn); st.visible = t > 0.25; st.scale.setScalar(s * 0.42);
    st.position.copy(c.position).add(V(0, 0, 0).add(new THREE.Vector3().subVectors(V(th.x * 0.5, th.y, th.z * 0.5), c.position).normalize().multiplyScalar(0.4)));
    st.quaternion.copy(c.quaternion); st.rotateZ(-0.2);
    if (t > 0.38 && t < 0.6) addShake(c, t, 6, 2);
    return { bloom: 0.9, flash: t > 0.38 && t < 0.43 ? [255, 40, 40, 0.35] : null };
  } };
  const s2 = makeStage({ shadowSize: 3 }); night(s2); const { cu } = shopSet(s2, { cashier: false });
  const c2 = cam(32);
  const Bs = { scene: s2, camera: c2, update(t) {
    relax(cu, t, { neck: [0.05, 0.15 * Math.sin(t * 3), 0] });
    live(cu, { worry: 1, wide: 0.6, brow: 0.9, smile: 0.1, jaw: 0.1, look: [0.5, 0] }, t, 9);
    const hd = cu.headPos(); place(c2, [hd.x + 0.1, hd.y - 0.05, hd.z - 0.95], [hd.x, hd.y - 0.1, hd.z]);
    return { bloom: 0.7 };
  } };
  return { get scene() { return this._t < cut ? A.scene : Bs.scene; }, get camera() { return this._t < cut ? A.camera : Bs.camera; }, _t: 0,
    update(t) { this._t = t; return t < cut ? A.update(t) : Bs.update(t - cut); } };
}

// ============ 10: never hand it back — keep it, call the police ============
function s_police({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); night(scene); const { S, C, ca, cu } = shopSet(scene);
  cu.root.visible = false;
  const n = heroNote({ fake: true }); n.scale.setScalar(1.6); n.rotation.set(-Math.PI / 2, 0, 0.2); n.position.set(-0.05, C.topY + 0.003, 0.0); scene.add(n);
  const ph = phone(); scene.add(ph);
  const red = new THREE.PointLight(0xff2020, 0, 6, 1.2), blue = new THREE.PointLight(0x2040ff, 0, 6, 1.2); red.position.set(-1, 1.6, -1.8); blue.position.set(1.4, 1.6, -1.8); scene.add(red, blue);
  const c = cam(34); const T = D(10);
  return { scene, camera: c, update(t) {
    relax(ca, t, { neck: [0.05, -0.2, 0.1] }); relax(cu, t, { neck: [0.1, 0.3, 0] });
    
    reach(ca, 'l', V(-0.03, C.topY + 0.02, 0.0), 0.4); ca.setHand('l', 'open');           // hand pinning the note
    const ear = local(ca, -0.14, 1.52, 0.06); reach(ca, 'r', ear.clone().add(V(0, -0.02, 0.05)), 0.5); ca.setHand('r', 'fist');
    ph.position.copy(ear).add(V(0, 0, 0.03)); ph.lookAt(ph.position.clone().add(V(-1, 0, 0.6)));
    const flick = Math.sin(t * 14) > 0; red.intensity = t > 0.8 ? (flick ? 6 : 0.5) : 0; blue.intensity = t > 0.8 ? (flick ? 0.5 : 6) : 0;
    live(ca, { brow: -0.6, smile: 0.25, look: [0.5, 0], jaw: Math.max(0, Math.sin(t * 11)) * 0.25 }, t, 4);
    const k = easeOut(t / T); place(c, [0.4, 1.5, lerp(2.0, 1.7, k)], [0.0, 1.25, -0.3]);
    return { bloom: 0.9 };
  } };
}

// ============ 11: check the hundreds in your wallet ============
function s_wallet({ makeStage }) {
  const T = D(11), cut = T * 0.45;
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x4a3a2a, 0x7a5a3a, 0xe8c8a0, 0x5a4030);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 5), std(0xe8b878)); wall.position.set(0, 2, -1.2); scene.add(wall);
  const lamp = new THREE.PointLight(0xffc880, 4, 5, 1.4); lamp.position.set(-0.8, 2, 0.8); scene.add(lamp);
  const d = makePerson(DAD); d.root.position.set(0, 0, 0); scene.add(d.root);
  const W = wallet(); W.scale.setScalar(1.3); scene.add(W);
  const n = heroNote(); n.scale.setScalar(1.6); scene.add(n);
  const c = cam(32);
  const A = { scene, camera: c, update(t) {
    relax(d, t, { neck: [0.2, 0, 0.05 * Math.sin(t * 2)] });
    const wp = local(d, 0.12, 1.2, 0.34); reach(d, 'l', wp.clone().add(V(0.04, -0.02, 0)), 0.4); d.setHand('l', 'open');
    W.position.copy(wp); W.rotation.set(-0.5, 0, 0); W.open(easeOut(range(t, 0.1, 0.5)));
    const pull = easeOut(range(t, 0.5, 1.1)); const hp = local(d, lerp(0.1, -0.1, pull), lerp(1.22, 1.42, pull), 0.36);
    holdNote(d, 'r', n, hp, V(0.1, 0, 1)); n.set({ tilt: Math.sin(t * 4) * pull, t });
    live(d, { smile: 0.3, brow: 0.4, look: [-0.3, -0.4 + pull * 0.3] }, t, 11);
    const hd = d.headPos(); place(c, [hd.x - 0.1, hd.y - 0.15, hd.z + 1.6], [hd.x - 0.02, hd.y - 0.1, hd.z]);
    return { bloom: 0.6 };
  } };
  const M = macroShot(makeStage, { feat: [FEAT.ribbon, 0.5], tiltFn: t => Math.sin(t * 3) * 0.9, dist: 0.3, badgeAt: 0.4, ok: true, T: T - cut });
  return { get scene() { return this._t < cut ? A.scene : M.scene; }, get camera() { return this._t < cut ? A.camera : M.camera; }, _t: 0,
    update(t) { this._t = t; return t < cut ? A.update(t) : M.update(t - cut); } };
}

const BUILD = [s_hook, s_secrets, s_ribbon, s_bells, s_printed, s_ink, s_inkFake, s_light, s_uv, s_fake, s_police, s_wallet];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = { 0: [0.45], 2: [0.5], 4: [0.55], 7: [0.4], 9: [0.5], 11: [0.45] };
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
