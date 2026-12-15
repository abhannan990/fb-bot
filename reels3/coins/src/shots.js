// "Why Do Coins Have Ridges?" — AH MARKETS Short. Candlelit 1600s clipper workshop (Z-Image photoreal close-ups as
// camera-locked cards + 3D candle table), the ridged-edge fix, modern coin macro on velvet, real MakeHuman girl (Kimodo).
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { coin, shavedCoin, pile, shavings, candle, workshop, shears, portrait, wanted, velvet, glow, textPlate, canvasTex, SILVER, GOLD, COPPER, NICKEL } from './coinsprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

await loadCast(['real_girl', 'real_dad'], ['kimodo/explain', '13_04']);
const TLd = new THREE.TextureLoader();
const AI = {}; for (const n of ['clip', 'file', 'melt', 'pile']) { try { const t = await TLd.loadAsync(`./assets/ai/${n}.png`); t.colorSpace = THREE.SRGBColorSpace; AI[n] = t; } catch (e) { AI[n] = null; } }
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [0.15, B(1) - 0.05, 'STEALING SILVER?!', 64, 58],
  [Wd('rich', 'l4', B(3) + 1.0), B(4) - 0.05, 'RICH!', 100, 14],
  [Wd('ridges', 'l6', B(5) + 0.8), B(6) - 0.05, 'RIDGES', 100, 14],
  [Wd('see', 'l7', B(6) + 1.4), B(7) - 0.05, 'CAUGHT!', 96, 14],
  [Wd('smooth', 'l9', B(8) + 1.0), B(9) - 0.05, 'SMOOTH = CHEAP', 60, 14],
  [Wd('touch', 'l10', B(9) + 1.8), B(10) - 0.05, 'FEEL THE EDGE', 64, 14],
];

const GIRL = () => makeReal({ who: 'real_girl', height: 1.42, idle: [1.2, 0.3], iris: 0x5a3a20 });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { p.tick(t); const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3; const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.5) => { const l = new THREE.PointLight(0xfff0e0, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.3, h.y + 0.25, h.z + 0.9 * Math.cos(p.root.rotation.y)); }; };
const hand = (t, k = 1) => [Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k];

// photoreal Z-Image close-up shown full frame, slow push + drift + candle flicker
function photoShot(name, o = {}) {
  return ({ makeStage }) => {
    const scene = makeStage({ shadowSize: 1 }); hideShadowFloor(scene); skyTo(scene, 0x000000, 0x000000, 0x000000, 0x000000);
    const c = cam(40); c.position.set(0, 0, 0); c.lookAt(0, 0, -1);
    const d = 1, h = 2 * d * Math.tan(THREE.MathUtils.degToRad(20)), w = h * 720 / 1280;
    const card = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: AI[name], color: AI[name] ? 0xffffff : 0x332211, toneMapped: false })); scene.add(card);
    const T = () => o.T;
    return { scene, camera: c, update(t) {
      const k = easeOut(clamp(t / (o.dur || 2.5))), z = lerp(o.z0 ?? 1.04, o.z1 ?? 1.16, k), hd = hand(t, 3);
      card.position.set(lerp(o.x0 ?? 0, o.x1 ?? 0, k) * w + hd[0], lerp(o.y0 ?? 0, o.y1 ?? 0, k) * h + hd[1], -d); card.scale.set(w * z, h * z, 1);
      const fl = 1 - (o.flick ?? 0.08) * (0.5 + 0.5 * Math.sin(t * 23) * Math.sin(t * 7.3)); card.material.color.setScalar(AI[name] ? fl : 0.2);
      return { exposure: 1.0, bloom: o.bloom ?? 0.25 };
    } };
  };
}

function shopScene(makeStage) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 2], sun: 0.15 }); hideShadowFloor(scene); skyTo(scene, 0x0a0604, 0x140c06, 0x1a1008, 0x0a0604);
  const W = workshop(scene); const cd = candle(); cd.position.set(0.25, W.topY, -0.15); scene.add(cd);
  return { scene, W, cd };
}

// ============ 1: long ago, coins were real silver and gold (candlelit table, piles of coins) ============
function s_old({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage); cd.position.set(-0.5, W.topY, 0.55);
  const P = pile(50, 3); P.position.set(-0.05, W.topY, 0.05); scene.add(P);
  const big = coin(0.035, 0.004, { color: GOLD, seed: 9 }); scene.add(big);
  const c = cam(36); const T = D(1);
  return { scene, camera: c, update(t) {
    cd.tick(t);
    const k = easeOut(range(t, 0, 0.9)); big.position.set(-0.05, W.topY + lerp(0.12, 0.03, k), 0.12); big.rotation.set(-Math.PI / 2 + lerp(3, 0.35, k), 0, t * 0.2);
    const kk = easeInOut(t / T), a = lerp(-0.5, -0.2, kk); place(c, [-0.05 + Math.sin(a) * 0.45, W.topY + 0.22, 0.05 + Math.cos(a) * 0.45], [-0.05, W.topY + 0.03, 0.05]);
    return { bloom: 0.25, exposure: 0.8 };
  } };
}

// ============ 2b: macro — a file shaves the coin's edge, shavings fall ============
function s_shave3d({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage);
  const cs = []; for (let i = 0; i <= 10; i++) { const k = coin(0.04, 0.004, { color: SILVER, seed: 4, clip: i / 10 }); k.visible = false; k.position.set(0, W.topY + 0.004, 0.05); k.rotation.x = -Math.PI / 2; scene.add(k); cs.push(k); }
  const fileM = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.006, 0.014), new THREE.MeshPhysicalMaterial({ color: 0x55585e, metalness: 1, roughness: 0.6 })); fileM.castShadow = true; scene.add(fileM);
  const S = shavings(50); S.position.set(0, W.topY, 0.05); scene.add(S);
  const c = cam(34); const T0 = 0;
  return { scene, camera: c, update(t, T) {
    cd.tick(t); const k = clamp(t / 1.4); const i = Math.round(k * 10); cs.forEach((x, j) => x.visible = j === i);
    const edge = V(Math.cos(0.3) * 0.04, W.topY + 0.006, 0.05 - Math.sin(0.3) * 0.04);
    fileM.position.copy(edge).add(V(Math.sin(t * 14) * 0.02, 0.002, 0)); fileM.rotation.y = -0.3 + Math.PI / 2;
    S.children.forEach(s => { const u = clamp((t - s.userData.o * 1.2) * 1.5); s.visible = u > 0; s.position.set(edge.x - 0.0 + s.userData.x * u * 0.6, lerp(0.008, 0.0005, u), edge.z - 0.05 + s.userData.z * u * 0.6 + 0.05); });
    place(c, [0.12, W.topY + 0.14, 0.2], [0.02, W.topY, 0.04]);
    return { bloom: 0.4, exposure: 0.85 };
  } };
}

// ============ 4: Isaac Newton even hunted these clippers (portrait + wanted notice by candlelight) ============
function s_newton({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage);
  const Pt = portrait(); Pt.position.set(-0.15, 1.35, -0.58); scene.add(Pt);
  const Wn = wanted(); Wn.position.set(0.32, 1.25, -0.585); Wn.rotation.z = 0.05; scene.add(Wn);
  const P = pile(20, 7, [SILVER]); P.position.set(-0.1, W.topY, 0.0); scene.add(P);
  const sh = shears(); sh.position.set(0.05, W.topY + 0.004, 0.12); sh.rotation.y = 0.6; scene.add(sh);
  const spot = new THREE.SpotLight(0xffc880, 5, 3, 0.45, 0.6); spot.position.set(0.3, 2.0, 0.6); spot.target.position.set(0, 1.3, -0.6); scene.add(spot, spot.target);
  const c = cam(36); const T = D(4);
  return { scene, camera: c, update(t) {
    cd.tick(t); const k = easeInOut(t / T);
    place(c, [lerp(0.15, 0.08, k), lerp(1.15, 1.25, k), lerp(1.9, 1.5, k)], [-0.02, 1.22, -0.58]);
    return { bloom: 0.4, exposure: 0.85 };
  } };
}

// ============ 5: the fix? ridges on the edge (coin turns edge-on, ridges grow in) ============
function s_fix({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage);
  const C = coin(0.05, 0.006, { color: 0xb8bcc4, kind: 'old', seed: 2, reeds: 120, rough: 0.6 }); scene.add(C); cd.position.x = 0.6; C.children[0].material[1].clearcoat = 0;
  const g = glow(0xfff2c0, 0.3); g.visible = false; scene.add(g);
  const c = cam(34); const T = D(5);
  return { scene, camera: c, update(t) {
    cd.tick(t); const k = easeInOut(range(t, 0.0, 0.8));
    C.position.set(0, W.topY + 0.12, 0.1); C.rotation.set(0, lerp(0.5, 1.3, k), 0.1); C.rotation.z = t * 0.3;
    const gr = easeOut(range(t, 0.35, 1.0)); const M = new THREE.Matrix4(), s = new THREE.Vector3(), q = new THREE.Quaternion(), p = new THREE.Vector3();
    for (let i = 0; i < 120; i++) { const a = i / 120 * Math.PI * 2; q.setFromAxisAngle(V(0, 0, 1), a); p.set(Math.cos(a) * 0.0503, Math.sin(a) * 0.0503, 0); const on = clamp(gr * 1.6 - (i / 120) * 0.6); s.set(Math.max(0.001, on) * 2.2, 1.6, Math.max(0.001, on)); M.compose(p, q, s); C.ridge.setMatrixAt(i, M); }
    C.ridge.instanceMatrix.needsUpdate = true;
    g.position.set(0, W.topY + 0.12, 0.0); g.scale.setScalar(0.08 + gr * 0.06);
    place(c, [0.08, W.topY + 0.15, 0.4], [0, W.topY + 0.12, 0.1]);
    return { bloom: 0.2, exposure: 0.55 };
  } };
}

// ============ 6: shave a ridged coin and everyone can see it (smooth gap in the ridges, red ring) ============
function s_caught({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage);
  const C = shavedCoin(0.05, 0.006, 120); scene.add(C); cd.position.x = 0.6; C.children[0].material.forEach(m => { m.roughness = 0.55; m.clearcoat = 0; });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.0025, 8, 40), new THREE.MeshBasicMaterial({ color: 0xff2a2a, toneMapped: false })); scene.add(ring);
  const c = cam(34); const T = D(6);
  return { scene, camera: c, update(t) {
    cd.tick(t);
    C.position.set(0, W.topY + 0.12, 0.1); C.rotation.set(0, 0.95, 0.35 + Math.sin(t * 0.8) * 0.05);
    C.updateMatrixWorld(true); const e = C.localToWorld(V(Math.cos(0.3) * 0.05, Math.sin(0.3) * 0.05, 0));
    ring.position.copy(e).add(V(0, 0, 0.02)); const rk = kf(t, [[0.8, 0], [1.0, 1.25], [1.15, 1]], easeOut); ring.scale.setScalar(Math.max(0.001, rk));
    const k = easeOut(t / T); place(c, [0.1, W.topY + 0.15, lerp(0.52, 0.45, k)], [0.01, W.topY + 0.12, 0.1]);
    if (t > 0.8 && t < 1.0) addShake(c, t, 1.5, 2);
    return { bloom: 0.25, exposure: 0.65 };
  } };
}

// ============ modern macro on navy velvet ============
function macroScene(makeStage) { const scene = makeStage({ shadowSize: 1 }); hideShadowFloor(scene); skyTo(scene, 0x0a1220, 0x0e1a2e, 0x14223a, 0x14223a); velvet(scene); return scene; }
// 7: a dime has 118 ridges, a quarter 119 (both on edge, turning, counters)
function s_count({ makeStage }) {
  const scene = macroScene(makeStage);
  const dime = coin(0.0179 / 2 * 2.2, 0.00135 * 2.2, { color: SILVER, kind: '10', reeds: 118 }), qtr = coin(0.02426 / 2 * 2.2, 0.00175 * 2.2, { color: SILVER, kind: '25', reeds: 119 });
  scene.add(dime, qtr);
  const L1 = textPlate('118', 0.03, 0.015, '#fff', '#1d6fe0'), L2 = textPlate('119', 0.03, 0.015, '#fff', '#e8392b'); scene.add(L1, L2);
  const c = cam(32); const T = D(7), tq = Wd('quarter', 'l8', B(7) + 1.6) - B(7);
  return { scene, camera: c, update(t) {
    dime.position.set(-0.045, 0.0197 + 0.003, 0); dime.rotation.set(0, 0.5 + Math.sin(t * 0.9) * 0.35, 0); qtr.position.set(0.05, 0.0267 + 0.003, -0.02); qtr.rotation.set(0, -0.5 - Math.sin(t * 0.7) * 0.35, 0);
    L1.position.set(-0.04, 0.052, 0.01); L2.position.set(0.045, 0.064, -0.01);
    L1.scale.setScalar(Math.max(0.001, kf(t, [[0.5, 0], [0.7, 1.2], [0.85, 1]]))); L2.scale.setScalar(Math.max(0.001, kf(t, [[tq, 0], [tq + 0.2, 1.2], [tq + 0.35, 1]])));
    const k = easeInOut(t / T);
    if (t < 0.9) place(c, [lerp(-0.02, 0.0, k), 0.05, lerp(0.5, 0.46, k)], [0.003, 0.035, 0]);
    else if (t < tq - 0.1) { const kk = easeOut(range(t, 0.9, tq - 0.1)); place(c, [-0.045 + 0.02, 0.03, lerp(0.2, 0.17, kk)], [-0.045, 0.022, 0]); }
    else { const kk = easeOut(range(t, tq - 0.1, T)); place(c, [0.05 - 0.02, 0.04, lerp(0.24, 0.2, kk)], [0.05, 0.03, -0.02]); }
    return { bloom: 0.45, exposure: 1.1 };
  } };
}
// 8: pennies and nickels stay smooth (cent + nickel roll in, smooth edges)
function s_smooth({ makeStage }) {
  const scene = macroScene(makeStage, 0x1a1420);
  const cent = coin(0.019 / 2 * 2.2, 0.00152 * 2.2, { color: COPPER, kind: '1', rough: 0.35 }), nk = coin(0.0212 / 2 * 2.2, 0.00195 * 2.2, { color: NICKEL, kind: '5' });
  scene.add(cent, nk);
  const c = cam(32); const T = D(8);
  return { scene, camera: c, update(t) {
    const k1 = easeOut(range(t, 0, 0.9)), k2 = easeOut(range(t, 0.3, 1.2));
    cent.position.set(lerp(-0.25, -0.035, k1), 0.0209 + 0.002, 0.01); cent.rotation.set(0, 0.5, -lerp(-0.25, -0.035, k1) / 0.0209);
    nk.position.set(lerp(0.28, 0.04, k2), 0.0233 + 0.002, -0.015); nk.rotation.set(0, -0.4, -lerp(0.28, 0.04, k2) / 0.0233);
    place(c, [0.0, 0.05, 0.34], [0.0, 0.025, 0]);
    return { bloom: 0.4, exposure: 1.1 };
  } };
}

// ============ real girl (bright home) ============
function homeScene(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0xf0dcc0, 0xf0dcc0, 0xf0dcc0, 0xb89870);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xa8784a, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), std(0xf2d8b8)); wall.position.set(0, 2.5, -1.6); scene.add(wall);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.4), new THREE.MeshBasicMaterial({ color: 0xdff0ff, toneMapped: false })); win.position.set(-0.9, 1.7, -1.58); scene.add(win);
  const lamp = new THREE.PointLight(0xffd8a0, 3, 4, 1.4); lamp.position.set(0.9, 1.8, 0.8); scene.add(lamp);
  return scene;
}
// 9: ridges help people who can't see (girl, eyes closed, feeling; coin edge glints)
function s_touch({ makeStage }) {
  const scene = homeScene(makeStage);
  const g = GIRL(); g.root.position.set(0, 0, -0.1); scene.add(g.root);
  const key = faceKey(scene, g, 1.8);
  const c = cam(32); const T = D(9);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.25, 0.1, 0.1] }); key();
    live(g, { smile: kf(t, [[0, 0.1], [1.4, 0.2], [2.0, 0.7]]), brow: 0.4, look: [0.1, -0.7] }, t, 9);
    const h = g.headPos(), k = easeOut(t / T); place(c, [h.x + 0.1, h.y - 0.05, h.z + lerp(0.9, 0.75, k)], [h.x, h.y - 0.1, h.z]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}
// 10: did you ever count the ridges? (girl to camera, Kimodo 'explain' body motion)
function s_end({ makeStage }) {
  const scene = homeScene(makeStage);
  const g = GIRL(); g.root.position.set(0.05, 0, -0.1); scene.add(g.root);
  const key = faceKey(scene, g, 1.8);
  const c = cam(32); const T = D(10);
  return { scene, camera: c, update(t) {
    g.tick(t); g.setPose({ ...RELAX, clip: 'kimodo/explain', from: 0.5, speed: 0.8 }); key();
    live(g, { smile: kf(t, [[0, 0.4], [1.2, 0.5], [1.8, 0.9]]), brow: kf(t, [[0, 0.3], [0.8, 1.0], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = g.headPos(), k = easeOut(t / T); place(c, [h.x + 0.05, h.y - 0.08, h.z + lerp(1.0, 0.88, k)], [h.x, h.y - 0.13, h.z]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}


// ============ 0 (3D): a clipper's shears snip a sliver off a silver coin, candlelight macro ============
function s_hook({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage); cd.position.set(0.18, W.topY, -0.12);
  const cs = []; for (let i = 0; i <= 6; i++) { const k = coin(0.04, 0.004, { color: SILVER, seed: 6, clip: i / 6 * 0.9 }); k.visible = false; k.position.set(0, W.topY + 0.004, 0.05); k.rotation.x = -Math.PI / 2; scene.add(k); cs.push(k); }
  const sh = shears(); scene.add(sh);
  const sliver = new THREE.Mesh(new THREE.TorusGeometry(0.039, 0.0022, 6, 24, 1.1), new THREE.MeshPhysicalMaterial({ color: SILVER, metalness: 1, roughness: 0.25 })); sliver.castShadow = true; scene.add(sliver);
  const P = pile(14, 11, [SILVER]); P.position.set(-0.12, W.topY, -0.08); scene.add(P);
  const c = cam(34); const T = D(0) - 1.3;
  return { scene, camera: c, update(t) {
    cd.tick(t);
    const snip = kf(t, [[0.0, 0], [0.35, 1], [0.5, 0.2], [0.95, 1], [1.1, 0.2]], easeIn);
    const cut = clamp((t - 0.3) / 0.8); const i = Math.min(6, Math.round(cut * 6)); cs.forEach((x, j) => x.visible = j === i);
    const e = V(Math.cos(0.3) * 0.04, W.topY + 0.006, 0.05 - Math.sin(0.3) * 0.04);
    sh.position.copy(e).add(V(-0.085 * Math.cos(-0.3), 0.003, 0.085 * Math.sin(-0.3))); sh.rotation.y = 0.3; sh.snip(snip);
    const f = clamp((t - 1.1) / 0.5); sliver.visible = t > 1.1; sliver.position.copy(e).add(V(0.015 * f, -0.004 * f + 0.002, 0.01 * f)); sliver.rotation.set(-Math.PI / 2, 0, -0.85 + f * 0.5);
    const k = easeOut(t / T); place(c, [0.0, W.topY + lerp(0.36, 0.3, k), lerp(0.26, 0.22, k)], [0.0, W.topY, 0.02]);
    if (t > 0.33 && t < 0.45) addShake(c, t, 1.2, 1);
    return { bloom: 0.4, exposure: 0.8 };
  } };
}
// ============ 3 (3D): melt enough shavings — crucible of molten silver on glowing coals ============
function s_melt({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage); cd.position.set(0.5, W.topY, -0.2);
  const cr = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.045, 0.08, 32, 1, true), new THREE.MeshStandardMaterial({ color: 0x2a2624, roughness: 0.8, side: THREE.DoubleSide })); cr.position.set(0, W.topY + 0.1, 0.05); scene.add(cr);
  const melt = new THREE.Mesh(new THREE.CircleGeometry(0.056, 32), new THREE.MeshBasicMaterial({ color: 0xffd8a0, toneMapped: false })); melt.rotation.x = -Math.PI / 2; melt.position.set(0, W.topY + 0.13, 0.05); scene.add(melt);
  const R = rng(4), coals = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.014 + R() * 0.01), new THREE.MeshStandardMaterial({ color: 0x1a0a04, emissive: 0xff4a10, emissiveIntensity: 0.5 + R() })); const a = R() * 6.28, d = R() * 0.09; m.position.set(Math.cos(a) * d, W.topY + 0.02 + R() * 0.03, 0.05 + Math.sin(a) * d); scene.add(m); coals.push(m); }
  const L = new THREE.PointLight(0xff8030, 4, 1.5, 1.5); L.position.set(0, W.topY + 0.2, 0.1); scene.add(L);
  const S = shavings(30, 8); scene.add(S); const gl = glow(0xffa040, 0.35); gl.position.set(0, W.topY + 0.14, 0.05); scene.add(gl);
  const sparks = []; for (let i = 0; i < 20; i++) { const g = glow(0xffc060, 0.012); g.userData = { o: R(), x: (R() - 0.5) * 0.1, z: (R() - 0.5) * 0.1 }; scene.add(g); sparks.push(g); }
  const c = cam(34); const T = D(3);
  return { scene, camera: c, update(t) {
    cd.tick(t); L.intensity = 4 * (1 + Math.sin(t * 13) * 0.1); coals.forEach((m, i) => m.material.emissiveIntensity = 0.6 + 0.5 * Math.sin(t * 3 + i));
    melt.material.color.setHSL(0.08, 1, 0.55 + Math.sin(t * 9) * 0.04);
    S.children.forEach(s => { const u = ((t * 0.9 + s.userData.o) % 1); s.position.set(s.userData.x * 0.5, W.topY + 0.13 + (1 - u) * 0.25, 0.05 + s.userData.z * 0.5); s.visible = u < 0.98; });
    sparks.forEach(g => { const u = (t * 0.7 + g.userData.o) % 1; g.position.set(g.userData.x * (0.3 + u), W.topY + 0.14 + u * 0.25, 0.05 + g.userData.z * (0.3 + u)); g.material.opacity = 1 - u; });
    const k = easeInOut(t / T); place(c, [lerp(0.12, 0.05, k), W.topY + 0.32, lerp(0.42, 0.34, k)], [0, W.topY + 0.1, 0.05]);
    return { bloom: 0.6, exposure: 0.75 };
  } };
}

function s_clipper({ makeStage }) {
  const { scene, W, cd } = shopScene(makeStage); cd.position.set(0.12, W.topY, 0.12);
  const d = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a }); d.root.position.set(0, 0, -0.38); scene.add(d.root);
  const P = pile(24, 12, [SILVER]); P.position.set(-0.08, W.topY, 0.12); scene.add(P);
  const sh = shears(); sh.position.set(0.02, W.topY + 0.004, 0.2); sh.rotation.y = -0.4; scene.add(sh);
  const under = new THREE.PointLight(0xffa850, 2.0, 1.2, 1.5); scene.add(under);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    cd.tick(t); d.tick(t); d.setPose({ ...RELAX, neck: [-0.5, 0.1, 0], chest: [-0.3 + breathe(t), 0, 0] });
    live(d, { brow: -0.5, smile: kf(t, [[0, 0], [0.8, 0.35]]), look: [0.25, -0.7] }, t, 3);
    const h = d.headPos(); under.position.set(h.x + 0.05, h.y - 0.35, h.z + 0.3);
    const k = easeOut(clamp(t / 1.3)); place(c, [0.12, lerp(1.08, 1.12, k), lerp(0.95, 0.8, k)], [h.x, h.y - 0.25, h.z]);
    return { bloom: 0.5, exposure: 0.8 };
  } };
}
// hook: photoreal clipper with shears, then 3D macro of the clipped coin
const two = (A, Bs, cut) => ({ makeStage, W, H }) => { const a = A({ makeStage, W, H }), b = Bs({ makeStage, W, H }); return {
  _t: 0, get scene() { return this._t < cut ? a.scene : b.scene; }, get camera() { return this._t < cut ? a.camera : b.camera; },
  update(t) { this._t = t; return t < cut ? a.update(t) : b.update(t - cut); } }; };

const BUILD = [
  AI.clip ? photoShot('clip', { z0: 1.0, z1: 1.18, dur: 2.4, flick: 0.1 }) : two(s_clipper, s_hook, 1.3),
  s_old,
  AI.file ? two(photoShot('file', { z0: 1.05, z1: 1.15, dur: 1.4 }), s_shave3d, 1.4) : s_shave3d,
  AI.melt ? photoShot('melt', { z0: 1.02, z1: 1.2, dur: 2.0, flick: 0.18, bloom: 0.5 }) : s_melt,
  s_newton, s_fix, s_caught, s_count, s_smooth, s_touch, s_end,
];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = { 0: [1.3 / D(0)], 1: [0.5], 4: [0.5], 7: [0.9 / D(7), (Wd('quarter', 'l8', B(7) + 3.4) - B(7) - 0.1) / D(7)], 9: [0.5] };
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
