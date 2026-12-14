// "Why Do Prices End in .99?" — AH MARKETS Short, three.js (new cast: shopper, rushing shopper, two scientists, old-time clerk)
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, shadowAll } from './cashprops.js';
import { coin } from './burnprops.js';
import { textPlate } from './shredprops.js';
import { priceTag, dress, rack, catalog, salesChart, brain, bigPrice, register, shopShelf, shoppingBag } from './nineprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;export const LABELS = [
  [Wd('more', 'l1', 0.9), B(1) - 0.05, 'PRICE UP, SALES UP?!', 56],
  [Wd('mit', 'l2', B(1) + 0.8), B(2) - 0.05, 'MIT + NORTHWESTERN', 54],
  [Wd('okay', 'l3', B(2) + 1.2), B(3) - 0.05, 'OK SALES', 70],
  [Wd('third', 'l4', B(3) + 1.8), B(4) - 0.05, '+ ABOUT 1/3!', 70],
  [Wd('better', 'l5', B(4) + 1.4), B(5) - 0.05, 'NO BETTER', 72],
  [Wd('nine', 'l6', B(5) + 1.0), B(6) - 0.05, 'WHY 9?', 90],
  [Wd('right', 'l7', B(6) + 1.6), B(7) - 0.05, 'LEFT ➜ RIGHT', 64],
  [Wd('digit', 'l9', B(8) + 1.0), B(9) - 0.05, 'LEFT-DIGIT EFFECT', 56],
  [Wd('bargain', 'l10', B(9) + 1.8), B(10) - 0.05, 'BARGAIN?', 76],
  [Wd('hundred', 'l11', B(10) + 1.6), B(11) - 0.05, '100+ YEARS', 72],
  [Wd('round', 'l12', B(11) + 2.0), B(11) + D(11) * 0.75, 'ROUND IT UP!', 68],
];

const SHOPPER = { kind: 'woman', skin: SKIN.light, hair: 0xd8a040, hairStyle: 'bob', shirt: 0x2bb3a0, trim: 0xffffff, pants: 0x2a3a5a, shoes: 0xe8392b, eyes: 0x3d6db5 };
const SHOPPER2 = { kind: 'man', skin: SKIN.dark, hair: 0x111111, hairStyle: 'short', shirt: 0xf2c230, trim: 0x111111, pants: 0x3a3a44, shoes: 0x111111, eyes: 0x2a1a10 };
const SCI1 = { kind: 'woman', skin: SKIN.tan, hair: 0x1a0e08, hairStyle: 'bob', shirt: 0xf4f6f8, trim: 0x8a1a2a, pants: 0x2a2c30, shoes: 0x111111, sleeves: 'long', eyes: 0x2a1a10 };
const SCI2 = { kind: 'man', skin: SKIN.light, hair: 0x6a4a2a, hairStyle: 'tousled', shirt: 0xf4f6f8, trim: 0x4e2a84, pants: 0x2a2c30, shoes: 0x111111, sleeves: 'long', eyes: 0x4a5a6a };
const CLERK = { kind: 'man', skin: SKIN.tan, hair: 0x2a1a12, hairStyle: 'short', shirt: 0xe8e0c8, trim: 0x6a4020, pants: 0x3a2a1a, shoes: 0x111111, sleeves: 'long', eyes: 0x3a2a1a };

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
function shop(scene) {
  skyTo(scene, 0xf2d0e0, 0xf8e4ee, 0xfff6fa, 0xd8b8c8);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0xe8dccc, roughness: 0.6 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), new THREE.MeshStandardMaterial({ color: 0xf6c8d8, roughness: 0.9 })); wall.position.set(0, 2.5, -1.6); scene.add(wall);
  const sale = textPlate('SALE', 0.9, 0.3, '#fff', '#e8392b'); sale.position.set(-0.9, 2.2, -1.58); scene.add(sale);
}
function studio(scene, c1 = 0x0b1a3a, c2 = 0x1d3a70, c3 = 0x4a78c0) { skyTo(scene, c1, c2, c3, c1); hideShadowFloor(scene); }

// ============ 0: hook — price goes UP and shoppers rush in ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); shop(scene);
  const R = rack(5, 1); R.position.set(0, 0, -0.6); scene.add(R);
  const d = dress(0xe8392b); scene.add(d);
  const tag = priceTag('$34', 0.15); scene.add(tag);
  const w = makePerson(SHOPPER); w.root.position.set(-0.15, 0, 0.35); w.root.rotation.y = 0.25; scene.add(w.root);
  const m = makePerson(SHOPPER2); m.root.position.set(1.6, 0, 0.6); m.root.rotation.y = -1.3; scene.add(m.root);
  const c = cam(34); const T = D(0), cut = T * 0.8, flip = 0.55;
  return { scene, camera: c, update(t) {
    relax(w, t, { neck: [0.1, 0.2, 0] });
    const hp = local(w, -0.05, 1.42, 0.35); reach(w, 'l', hp, 0.5); w.setHand('l', 'fist');
    d.position.copy(hp).add(V(0.0, -0.12, 0.05)); d.rotation.set(0, 0.25, Math.sin(t * 2) * 0.04);
    tag.position.copy(d.position).add(V(0.1, 0.03, 0.06)); tag.rotation.y = 0.25; tag.swing(t);
    const f = range(t, flip, flip + 0.3); tag.flip(f); tag.setText(f > 0.5 ? '$39' : '$34');
    w.setFace({ wide: range(t, flip + 0.2, flip + 0.5) * 0.9, o: range(t, flip + 0.2, flip + 0.5) * 0.6, brow: 0.3 + range(t, flip + 0.2, flip + 0.5) * 0.7, look: [0.5, 0], blink: blinkAt(t, [0.3, 2.1]) });
    // second shopper runs in after the price goes up
    const run = range(t, cut, T); m.root.position.x = lerp(1.6, 0.55, easeOut(run)); m.root.position.y = Math.abs(Math.sin(t * 14)) * 0.04 * (run < 1 ? 1 : 0);
    const sw = Math.sin(t * 14) * (run < 1 ? 1 : 0.1); relax(m, t, { spine: [0.2, 0, 0], lSh: [sw * 0.7, 0, 0.14], rSh: [-sw * 0.7, 0, -0.14], lHip: [-sw * 0.6, 0, 0], rHip: [sw * 0.6, 0, 0], lKn: [Math.max(0, sw) * 0.8, 0, 0], rKn: [Math.max(0, -sw) * 0.8, 0, 0] });
    m.setFace({ smile: 0.9, wide: 0.5, brow: 0.6, look: [-0.5, 0] });
    if (t < cut) { const hd = w.headPos(), k = easeOut(t / cut); place(c, [hd.x + 0.3, hd.y - 0.15, hd.z + lerp(1.6, 1.45, k)], [hd.x + 0.1, hd.y - 0.2, hd.z]); c.fov = 34; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [0.6, 1.3, 3.1 - k * 0.2], [0.35, 1.0, 0.2]); c.fov = 34; addShake(c, t, 0.6, 1);
    return {};
  } };
}

// ============ 1: scientists + the catalog ============
function s_sci({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); studio(scene, 0x10233f, 0x2a4f7a, 0x8ab8e0);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.05, 0.7), new THREE.MeshStandardMaterial({ color: 0xc89a6a, roughness: 0.5 })); desk.position.set(0, 0.78, 0); scene.add(desk);
  const cat = catalog(); cat.rotation.x = -Math.PI / 2 + 0.35; cat.position.set(0, 0.84, 0.12); scene.add(cat);
  const a = makePerson(SCI1); a.root.position.set(-0.3, 0, -0.45); a.root.rotation.y = 0.3; scene.add(a.root);
  const b = makePerson(SCI2); b.root.position.set(0.32, 0, -0.45); b.root.rotation.y = -0.3; scene.add(b.root);
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.14, 8), new THREE.MeshStandardMaterial({ color: 0x1d6fe0 })); scene.add(pen);
  const c = cam(34); const T = D(1);
  return { scene, camera: c, update(t) {
    relax(a, t, { neck: [0.25, 0.1, 0] }); relax(b, t, { neck: [0.25, -0.1, 0] });
    const pp = V(0.08 + Math.sin(t * 5) * 0.02, 0.9, 0.12); reach(b, 'r', pp, 0.4); b.setHand('r', 'pinch'); pen.position.copy(pp).add(V(0, 0.05, 0)); pen.rotation.z = 0.4;
    reach(a, 'l', V(-0.12, 0.86, 0.12), 0.4); a.setHand('l', 'point');
    a.setFace({ smile: 0.4 + 0.3 * Math.sin(t * 2), brow: 0.4, look: [0.2, -0.5], blink: blinkAt(t, [1.0]) });
    b.setFace({ brow: 0.5 + 0.3 * Math.sin(t * 3), wide: 0.3, look: [-0.1, -0.5], blink: blinkAt(t, [1.9]) });
    if (t > T * 0.5) { const k2 = easeOut(range(t, T * 0.5, T)); place(c, [0.08, 1.58 - k2 * 0.05, 0.8], [0.05, 0.84, 0.08]); c.fov = 36; return {}; }
    const k = easeOut(t / T); place(c, [0.2, 1.5, 2.6 - k * 0.25], [0, 1.18, -0.3]); c.fov = 34;
    return {};
  } };
}

// ============ 2-4: the sales chart ($34 ok, $39 jumps, $44 no better) ============
function chartShot(which) {
  return function ({ makeStage }) {
    const scene = makeStage({ shadowSize: 2 }); studio(scene);
    const C = salesChart(); C.position.set(0, 0.6, 0); C.scale.setScalar(0.8); scene.add(C);
    const d = dress(0xe8392b); d.position.set(0, 1.62, -0.3); d.scale.setScalar(0.55); scene.add(d);
    const tag = priceTag('$34', 0.14); tag.position.set(0.07, 1.6, -0.24); scene.add(tag);
    const arrow = textPlate('▲', 0.12, 0.12, '#29e07a', null); scene.add(arrow);
    const c = cam(34); const T = D(2 + which);
    const H = [0.45, 0.6, 0.45];
    return { scene, camera: c, update(t) {
      d.rotation.y = Math.sin(t * 1.5) * 0.3; tag.swing(t);
      for (let i = 0; i < 3; i++) {
        const done = i < which ? 1 : i === which ? easeOut(range(t, 0.3, 1.2)) : 0;
        C.set(i, H[i] * done * (i === which ? 1 + 0.04 * Math.sin(t * 8) * (1 - range(t, 1.2, 1.6)) : 1));
        C.labels[i].scale.setScalar(i <= which ? 1 : 0.6); C.bars[i].material.emissiveIntensity = i === which ? 0.6 : 0.15;
      }
      tag.setText(['$34', '$39', '$44'][which], which === 1 ? '#1a9a4a' : '#d8262a');
      arrow.visible = which === 1 && t > 1.2; arrow.position.set(0, 0.6 + (0.04 + H[1]) * 0.8 + 0.1 + Math.sin(t * 6) * 0.02, 0.1);
      const fx = [-0.34, 0, 0.34][which], k = easeOut(t / T);
      place(c, [fx * 0.3, 1.2, lerp(2.9, 2.7, k)], [fx * 0.15, 1.08, 0]);
      return { bloom: 0.6 };
    } };
  };
}

// ============ 5: so why does a nine make us buy? ============
function s_why({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); shop(scene);
  const w = makePerson(SHOPPER); scene.add(w.root);
  const nine = bigPrice('9', 0.3, { 0: '#f2c230' }); scene.add(nine);
  const g9 = glow(0xf2c230, 0.6); scene.add(g9);
  const c = cam(32); const T = D(5);
  return { scene, camera: c, update(t) {
    relax(w, t, { neck: [0.05, 0, 0.12 * Math.sin(t * 2)] });
    reach(w, 'r', local(w, -0.04, 1.45, 0.2), 0.5); w.setHand('r', 'point');
    w.setFace({ brow: kf(t, [[0, 0.2], [0.5, -0.4], [1.2, 0.6]]), worry: 0.5, puff: kf(t, [[0, 0], [0.6, 0.4], [1.4, 0]]), look: [0.6, 0.4], blink: blinkAt(t, [1.5]) });
    const hd = w.headPos();
    nine.position.set(hd.x + 0.22, hd.y + 0.12 + Math.sin(t * 3) * 0.02, hd.z + 0.1); nine.rotation.y = Math.sin(t * 2) * 0.3; nine.scale.setScalar(0.6 + 0.4 * easeOut(range(t, 0, 0.4)));
    g9.position.copy(nine.position).add(V(0, 0, -0.02));
    const k = easeOut(t / T); place(c, [hd.x + 0.12, hd.y - 0.05, hd.z + lerp(1.3, 1.1, k)], [hd.x + 0.12, hd.y - 0.02, hd.z]);
    return { bloom: 0.8 };
  } };
}

// ============ 6: our brains read left to right ============
function s_brain({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); studio(scene, 0x10061e, 0x2a0e44, 0x5a2a80);
  const br = brain(); br.scale.setScalar(2.6); br.position.set(0, 1.58, 0); scene.add(br);
  const bg = glow(0xff6aa0, 1.2); bg.position.set(0, 1.62, -0.1); scene.add(bg);
  const P = bigPrice('$4.99', 0.22); P.position.set(0, 1.1, 0.1); scene.add(P);
  const scan = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.34), new THREE.MeshBasicMaterial({ color: 0x29e0ff, transparent: true, opacity: 0.8, toneMapped: false })); scene.add(scan);
  const beam = glow(0x29e0ff, 0.3); scene.add(beam);
  const c = cam(34); const T = D(6);
  return { scene, camera: c, update(t) {
    const u = range(t, 0.2, T * 0.85); const x0 = -0.36, x1 = 0.36, x = lerp(x0, x1, u);
    scan.position.set(x, 1.1, 0.12); beam.position.set(x, 1.1, 0.13); scan.visible = beam.visible = u > 0 && u < 1;
    P.chars.forEach((ch, i) => { const passed = ch.position.x < x; const first = i === 1; ch.scale.setScalar(first && passed ? 1.25 + 0.05 * Math.sin(t * 8) : 1); ch.material.color.set(first && passed ? 0xf2c230 : passed ? 0xffffff : 0x8a8aa0); });
    br.set(0.5 + 0.4 * Math.sin(t * 6)); br.rotation.y = Math.sin(t * 1.2) * 0.35;
    const k = easeOut(t / T); place(c, [0, 1.35, lerp(2.7, 2.45, k)], [0, 1.33, 0]);
    return { bloom: 1.1 };
  } };
}

// ============ 7: 4.99 feels like four, not five ============
function s_feels({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); studio(scene, 0x0b1a3a, 0x1d3a70, 0x4a78c0);
  const P = bigPrice('$4.99', 0.3); P.position.set(0, 1.4, 0); scene.add(P);
  const four = bigPrice('$4', 0.28, { 1: '#29e07a', 0: '#29e07a' }); four.position.set(-0.24, 0.95, 0); scene.add(four);
  const five = bigPrice('$5', 0.28, { 0: '#ff4a3a', 1: '#ff4a3a' }); five.position.set(0.24, 0.95, 0); scene.add(five);
  const X = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.04), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false })); X.position.set(0.24, 0.95, 0.02); X.rotation.z = 0.6; scene.add(X);
  const c = cam(34); const T = D(7);
  const tf = Wd('four', 'l8', B(7) + 0.3) - B(7), tl = Wd('like', 'l8', B(7) + 1.0) - B(7), t5 = Wd('five', 'l8', B(7) + 2.4) - B(7);
  return { scene, camera: c, update(t) {
    const shrink = easeOut(range(t, tl, tl + 0.4));
    P.chars.forEach((ch, i) => { if (i >= 2) { ch.scale.setScalar(Math.max(0.001, 1 - shrink * 0.6)); ch.material.opacity = 1 - shrink * 0.6; } else ch.scale.setScalar(1 + (i === 1 ? 0.25 * shrink : 0)); });
    const a4 = easeOut(range(t, tl + 0.2, tl + 0.5)), a5 = easeOut(range(t, t5 - 0.1, t5 + 0.2));
    four.scale.setScalar(Math.max(0.001, a4)); five.scale.setScalar(Math.max(0.001, a5)); X.scale.set(Math.max(0.001, easeOut(range(t, t5 + 0.2, t5 + 0.4))), 1, 1);
    const k = easeOut(t / T); place(c, [0, 1.18, lerp(2.7, 2.5, k)], [0, 1.16, 0]);
    return { bloom: 0.9 };
  } };
}

// ============ 8: it's called the left-digit effect ============
function s_effect({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); shop(scene);
  const S = shopShelf(2); S.position.set(0, 0, -0.5); scene.add(S);
  const a = makePerson(SCI1); a.root.position.set(0.55, 0, 0.2); a.root.rotation.y = -0.5; scene.add(a.root);
  const c = cam(34); const T = D(8);
  return { scene, camera: c, update(t) {
    relax(a, t, { neck: [0, -0.2, 0] });
    reach(a, 'r', V(0.0, 1.22, -0.25), 0.5); a.setHand('r', 'point');
    a.setFace({ smile: 0.7, brow: 0.5 + 0.3 * Math.sin(t * 4), look: [0.3, 0.1], blink: blinkAt(t, [1.3]) });
    S.tags.forEach((tg, i) => { tg.scale.setScalar(1 + 0.25 * Math.max(0, Math.sin(t * 6 - i * 0.6))); });
    const k = easeOut(t / T); place(c, [0.5, 1.45, 2.9 - k * 0.25], [0.2, 1.1, -0.2]);
    return {};
  } };
}

// ============ 9: one tiny penny and your brain sees a bargain ============
function s_penny({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); shop(scene);
  const counter = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.9, 0.6), new THREE.MeshStandardMaterial({ color: 0x8a5a3a, roughness: 0.6 })); counter.position.set(0, 0.45, -0.1); scene.add(counter);
  const p = coin(0.075, true, 1, 1, '1¢'); scene.add(p);
  const tag = priceTag('$5.00', 0.22); tag.position.set(-0.1, 1.05, 0.05); scene.add(tag);
  const w = makePerson(SHOPPER); w.root.position.set(0.55, 0, 0.55); w.root.rotation.y = -0.6; scene.add(w.root);
  const c = cam(34); const T = D(9), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    const drop = range(t, 0.1, 0.6); const bounce = Math.abs(Math.sin(range(t, 0.6, 1.0) * Math.PI * 2)) * 0.04 * (1 - range(t, 0.6, 1.0));
    p.position.set(0.12, 0.9 + 0.01 + (1 - easeIn(drop)) * 0.5 + bounce, 0.12); p.rotation.set(Math.PI / 2 * (drop >= 1 ? 1 : 0) + t * 10 * (1 - Math.min(1, drop)), 0, 0);
    if (drop >= 1) p.rotation.set(0, 0, 0);
    const f = range(t, 0.6, 0.9); tag.flip(f); tag.setText(f > 0.5 ? '$4.99' : '$5.00', f > 0.5 ? '#1a9a4a' : '#d8262a'); tag.swing(t);
    relax(w, t, { neck: [0.15, 0.1, 0] });
    w.setFace({ smile: range(t, 0.9, 1.3), wide: 0.7 * range(t, 0.9, 1.2), brow: 0.8 * range(t, 0.9, 1.2), look: [-0.2, -0.3], blink: blinkAt(t, [2.0]) });
    if (t < cut) { const k = easeOut(t / cut); place(c, [-0.2, 1.25, 1.0 - k * 0.1], [0.04, 0.98, 0.08]); c.fov = 36; return {}; }
    const hd = w.headPos(), k = easeOut(range(t, cut, T)); place(c, [hd.x - 0.2, hd.y - 0.1, hd.z + lerp(1.05, 0.95, k)], [hd.x, hd.y - 0.12, hd.z]); c.fov = 32;
    return { dof: { focus: 1.0, aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 10: shops have used this for over 100 years (old-timey store) ============
function s_old({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  skyTo(scene, 0x5a3a1a, 0x8a6a3a, 0xd8b880, 0x4a3018);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x7a5030, roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const S = shopShelf(5, ['$0.99', '$0.49', '$1.99', '$0.29']); S.position.set(0, 0, -0.9); scene.add(S);
  const counter = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.9, 0.55), new THREE.MeshStandardMaterial({ color: 0x5a3418, roughness: 0.6 })); counter.position.set(0, 0.45, 0.1); scene.add(counter);
  const Rg = register(); Rg.position.set(-0.25, 0.9, 0.1); scene.add(Rg);
  const k_ = makePerson(CLERK); k_.root.position.set(0.25, 0, -0.35); scene.add(k_.root);
  const c = cam(34); const T = D(10);
  return { scene, camera: c, update(t) {
    relax(k_, t, { neck: [0.1, 0.2, 0] });
    const press = Math.max(0, Math.sin(t * 9)); reach(k_, 'r', V(-0.18, 1.2 - press * 0.04, 0.12), 0.4); k_.setHand('r', 'point');
    Rg.drawer.position.z = 0.03 + easeOut(range(t, T * 0.5, T * 0.6)) * 0.2;
    k_.setFace({ smile: 0.6, brow: 0.3 + 0.2 * Math.sin(t * 3), look: [-0.4, -0.3], blink: blinkAt(t, [1.6]) });
    const k = easeOut(t / T); place(c, [0.5, 1.45, 2.4 - k * 0.25], [0.0, 1.15, -0.1]);
    return { grade: 'sepia' };
  } };
}

// ============ 11: so next time... just round it up ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); shop(scene);
  const S = shopShelf(7, ['$4.99', '$9.99', '$2.99', '$19.99']); S.position.set(0, 0, -0.9); scene.add(S);
  const w = makePerson(SHOPPER); scene.add(w.root);
  const tag = priceTag('$4.99', 0.2); scene.add(tag);
  const c = cam(32); const T = D(11), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    relax(w, t, { neck: [0.05, 0, 0.1 * Math.sin(t * 2)] });
    const hp = local(w, -0.02, 1.42, 0.4); reach(w, 'l', hp, 0.5); w.setHand('l', 'pinch');
    tag.position.copy(hp).add(V(0.0, 0.05, 0.03)); tag.swing(t);
    const f = range(t, cut + 0.3, cut + 0.6); tag.flip(f); tag.setText(f > 0.5 ? '$5' : '$4.99');
    w.setFace({ smile: 0.3 + 0.6 * range(t, cut, cut + 0.6), brow: kf(t, [[0, 0.6], [cut, -0.3], [cut + 0.6, 0.5]]), look: [0, -0.1], blink: blinkAt(t, [cut + 1.1]) });
    w.j.head.rotation.z += 0.1 * Math.sin(t * 3) * range(t, cut, cut + 0.5);
    const hd = w.headPos(), k = easeOut(t / T);
    if (t < cut) { place(c, [hd.x + 0.12, hd.y - 0.15, hd.z + lerp(1.3, 1.2, k)], [hd.x + 0.08, hd.y - 0.18, hd.z]); c.fov = 32; return {}; }
    place(c, [hd.x + 0.14, hd.y - 0.1, hd.z + lerp(1.15, 1.05, k)], [hd.x + 0.08, hd.y - 0.12, hd.z]); c.fov = 32;
    return { dof: { focus: 0.95, aperture: 0.001, maxblur: 0.006 } };
  } };
}

const BUILD = [s_hook, s_sci, chartShot(0), chartShot(1), chartShot(2), s_why, s_brain, s_feels, s_effect, s_penny, s_old, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
const CUTS = { 0: [D(0) * 0.8], 1: [D(1) * 0.5], 6: [D(6) * 0.5], 9: [D(9) * 0.45], 10: [D(10) * 0.5], 11: [D(11) * 0.5] };
for (const k in CUTS) SHOTS[k].cuts = CUTS[k];
