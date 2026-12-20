// "Why Money Survives the Washing Machine" — AH MARKETS Short. Real MakeHuman cast (dad + daughter) with CMU mocap
// idles; sunny mint laundry room, drum macro, cotton/linen donut, fibre macro, fold test, clothesline payoff.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { laundryRoom, washer, jeans, receipt, cottonPlant, flaxPlant, fibreMat, towel, clothesline, clothespin, basket, check, glow, textPlate, canvasTex, bill, BILL_W, BILL_H } from './washprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

await loadCast(['real_dad', 'real_girl']);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('ruined', 'l1', 2.0), B(1) - 0.05, 'RUINED?', 90, 22],
  [Wd('paper', 'l3', B(2) + 0.8), B(3) - 0.05, 'NOT PAPER', 80, 22],
  [Wd('fabric', 'l5', B(4) + 0.9), B(5) - 0.05, 'FABRIC!', 96, 22],
  [Wd('fibers', 'l6', B(5) + 1.6), B(6) - 0.05, 'RED + BLUE FIBERS', 54, 22],
  [Wd('folds', 'l7', B(6) + 1.6), B(7) - 0.05, '4,000 FOLDS', 80, 22],
  [Wd('worth', 'l9', B(8) + 0.5), B(9) - 0.05, 'STILL $20', 88, 12],
  [Wd('laundering', 'l10', B(9) + 1.5), B(10) - 0.05, 'MONEY LAUNDERING', 56, 12],
];

const DAD = () => makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a });
const GIRL = () => makeReal({ who: 'real_girl', height: 1.42, idle: [1.2, 0.3], iris: 0x5a3a20 });

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { p.tick(t); const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3;
  const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.5) => { const l = new THREE.PointLight(0xfff0e0, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.3, h.y + 0.25, h.z + 0.9 * Math.cos(p.root.rotation.y)); }; };
const two = (A, Bs, cut) => ({ get scene() { return this._t < cut ? A.scene : Bs.scene; }, get camera() { return this._t < cut ? A.camera : Bs.camera; }, _t: 0,
  update(t) { this._t = t; return t < cut ? A.update(t) : Bs.update(t - cut); } });
// a bill that faces the camera, gently waving; 20 dollar note
const note = () => { const b = bill(20); return b; };
// water drips that fall from a moving point
function drips(scene, n = 6) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.45 });
  const D_ = []; for (let i = 0; i < n; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.0035, 10, 8), m); d.scale.y = 1.6; scene.add(d); D_.push(d); }
  return (src, t, on = 1) => D_.forEach((d, i) => { const u = (t * 1.6 + i / n) % 1; d.visible = on > 0.5; d.position.copy(src).add(V((i % 3 - 1) * 0.03, -u * u * 0.9, 0)); });
}

function roomScene(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 6, 3], sun: 1.0 }); hideShadowFloor(scene); skyTo(scene, 0xa8d8d0, 0xa8d8d0, 0xa8d8d0, 0xe8eef2);
  laundryRoom(scene);
  const Wm = washer(); Wm.position.set(-0.55, 0, -0.85); scene.add(Wm);
  const Wm2 = washer(); Wm2.position.set(-1.18, 0, -0.85); scene.add(Wm2);
  const bs = basket(); bs.position.set(0.75, 0, -0.7); scene.add(bs);
  return { scene, Wm };
}

// ============ 0: hook — dad pulls a soaked $20 from his jeans pocket, then his worried face ============
function s_hook({ makeStage }) {
  const T = D(0), cut = T * 0.45;
  const { scene, Wm } = roomScene(makeStage);
  const d = DAD(); d.root.position.set(0.05, 0, -0.15); d.root.rotation.y = -0.35; scene.add(d.root);
  const J = jeans(); J.position.set(-0.5, 0.62, -0.5); J.rotation.set(Math.PI / 2 - 0.15, 0, 0.12); scene.add(J);
  const b = note(); scene.add(b); const drop = drips(scene);
  const wet = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.5), new THREE.MeshBasicMaterial({ color: 0x0a1a3a, transparent: true, opacity: 0.25, depthWrite: false }));
  const key = faceKey(scene, d, 2.0);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    Wm.open(1); Wm.spin(0);
    relax(d, t, { neck: [0.2, 0.15, 0] }); d.root.position.x = 0.15;
    J.updateMatrixWorld(true); const pk = J.localToWorld(V(0.13, 0.03, -0.1));
    const pull = easeOut(range(t, 0.15, 0.9)); b.position.copy(pk).add(V(0, 0.03 + pull * 0.04, 0.012)); b.rotation.set(-0.15, 0, Math.PI / 2 + 0.25 + Math.sin(t * 3) * 0.04); b.bend(0.05, 0.6, t);
    drop(b.position.clone().add(V(0, -0.02, 0.01)), t);
    key();
    if (t < cut) { const k = easeOut(range(t, 0, cut)); place(c, [pk.x + 0.06, pk.y + 0.04, pk.z + lerp(0.62, 0.5, k)], [pk.x, pk.y + 0.02, pk.z]);
      return { bloom: 0.4, exposure: 0.95, dof: { focus: 0.55, aperture: 0.002, maxblur: 0.01 } }; }
    live(d, { worry: 0.9, brow: 0.9, o: 0.35, wide: 0.3, look: [0.25, 0.15] }, t, 1);
    const h = d.headPos(), kk = easeOut(range(t, cut, T)); place(c, [h.x - 0.12, h.y - 0.05, h.z + lerp(1.0, 0.85, kk)], [h.x, h.y - 0.08, h.z]);
    return { bloom: 0.4, exposure: 1.05, dof: { focus: 0.9, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: normal paper (a receipt) turns to mush in the drum ============
function s_mush({ makeStage }) {
  const { scene, Wm } = roomScene(makeStage);
  const r = receipt(); r.position.set(0.02, 0.0, 0.16); r.scale.setScalar(1.8); Wm.drumG.add(r);
  const bub = []; const R = rng(9); for (let i = 0; i < 24; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.006 + R() * 0.01, 10, 8), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.45, clearcoat: 1 })); s.userData = { x: (R() - 0.5) * 0.36, o: R(), z: 0.05 + R() * 0.12 }; Wm.drumG.add(s); bub.push(s); }
  
  const c = cam(34); const T = D(1);
  return { scene, camera: c, update(t) {
    Wm.open(0.15); Wm.spin(t * 0.6);
    const k = easeInOut(range(t, 0.3, T * 0.9)); r.set(k, t); r.rotation.z = t * 0.8;
    bub.forEach(s => { const u = (t * 0.4 + s.userData.o) % 1; s.position.set(s.userData.x, -0.2 + u * 0.4, s.userData.z); });
    const kk = easeOut(t / T); place(c, [-0.55 + 0.03, 0.45, -0.85 + lerp(1.25, 1.0, kk)], [-0.55, 0.4, -0.85]);
    return { bloom: 0.25, exposure: 0.85 };
  } };
}

// ============ 2: but money isn't paper — the $20 comes out of the drum whole ============
function s_whole({ makeStage }) {
  const { scene, Wm } = roomScene(makeStage);
  const b = note(); scene.add(b); const ck = check(true, 0.05); scene.add(ck);
  const g = glow(0xfff2b0, 0.35); scene.add(g);
  const c = cam(32); const T = D(2);
  return { scene, camera: c, update(t) {
    Wm.open(1); Wm.spin(0);
    const k = easeOut(range(t, 0.0, 0.7)); const p = V(-0.55 + lerp(0.0, 0.08, k), lerp(0.4, 0.55, k), -0.85 + lerp(0.15, 0.6, k));
    b.position.copy(p); b.rotation.set(lerp(-1.2, 0, k), lerp(1.5, 0, k), Math.sin(t * 2) * 0.05); b.bend(lerp(0.4, 0, k), 0.4, t);
    g.position.copy(p).add(V(0, 0, -0.03)); g.scale.setScalar(0.4 + easeOut(range(t, 0.5, 0.9)) * 0.6);
    ck.position.copy(p).add(V(0.04, 0.06, 0.02)); ck.scale.setScalar(Math.max(0.001, kf(t, [[0.8, 0], [1.0, 1.25], [1.15, 1]])));
    place(c, [p.x + 0.02, p.y + 0.02, p.z + 0.42], [p.x, p.y, p.z]);
    return { bloom: 0.45, exposure: 0.9 };
  } };
}

// ============ 3: 75% cotton + 25% linen (donut chart, cotton + flax plants) ============
function arc(r, tube, from, len, mat) { const m = new THREE.Mesh(new THREE.TorusGeometry(r, tube, 16, 80, len), mat); m.rotation.z = from; return m; }
function s_fibre({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 6, 4], sun: 2.2 }); hideShadowFloor(scene); skyTo(scene, 0x7ac4ff, 0xbfe4ff, 0xf2f8e8, 0xc8b888);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(4, 64), std(0xc8b888, { roughness: 1 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const cp = cottonPlant(); cp.position.set(-0.36, 0, -0.6); cp.scale.setScalar(1.2); scene.add(cp);
  const fp = flaxPlant(); fp.position.set(0.36, 0, -0.6); fp.scale.setScalar(1.2); scene.add(fp);
  const ring = new THREE.Group(); ring.position.set(0, 1.25, 0); scene.add(ring);
  const A = arc(0.26, 0.055, Math.PI / 2, 0.001, new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.6, sheen: 1 }));
  const Bm = arc(0.26, 0.055, 0, 0.001, new THREE.MeshPhysicalMaterial({ color: 0x9ad860, roughness: 0.6, sheen: 1 })); ring.add(A, Bm);
  const b = note(); b.position.set(0, 0, 0.02); b.scale.setScalar(1.6); ring.add(b);
  const L1 = textPlate('75% COTTON', 0.38, 0.09, '#2a2a2a', '#ffffff'), L2 = textPlate('25% LINEN', 0.34, 0.09, '#fff', '#5a9a2a'); scene.add(L1, L2);
  L1.position.set(-0.12, 0.84, 0.3); L2.position.set(0.12, 0.72, 0.35);
  const c = cam(34); const T = D(3);
  return { scene, camera: c, update(t) {
    const k1 = easeOut(range(t, 0.15, 1.1)), k2 = easeOut(range(t, 1.3, 2.0));
    ring.remove(A, Bm); A.geometry.dispose(); Bm.geometry.dispose();
    A.geometry = new THREE.TorusGeometry(0.26, 0.055, 16, 80, Math.max(0.001, Math.PI * 1.5 * k1)); A.rotation.z = Math.PI / 2;
    Bm.geometry = new THREE.TorusGeometry(0.26, 0.055, 16, 80, Math.max(0.001, Math.PI * 0.5 * k2)); Bm.rotation.z = Math.PI / 2 + Math.PI * 1.5;
    ring.add(A, Bm); ring.rotation.y = Math.sin(t * 1.2) * 0.15;
    L1.scale.setScalar(Math.max(0.001, kf(t, [[0.6, 0], [0.8, 1.15], [0.95, 1]]))); L2.scale.setScalar(Math.max(0.001, kf(t, [[1.6, 0], [1.8, 1.15], [1.95, 1]])));
    cp.rotation.y = Math.sin(t * 0.8) * 0.1; fp.rotation.z = Math.sin(t * 2.0) * 0.03;
    const k = easeInOut(t / T); place(c, [lerp(-0.08, 0.1, k), 1.0, lerp(3.2, 2.9, k)], [0, 0.95, 0]);
    return { bloom: 0.45, exposure: 1.0 };
  } };
}

// ============ 4: basically fabric, like your jeans — the bill on the jeans, same weave ============
function s_jeans({ makeStage }) {
  const { scene, Wm } = roomScene(makeStage);
  const J = jeans(); J.position.set(-0.55, 0.86, -0.85); J.rotation.y = Math.PI / 2; scene.add(J);
  const b = note(); scene.add(b);
  const c = cam(34); const T = D(4);
  return { scene, camera: c, update(t) {
        const k = easeOut(range(t, 0.1, 0.8)); b.position.set(-0.55 + lerp(-0.05, 0.08, k), 0.885, -0.85 + lerp(-0.1, 0.05, k)); b.rotation.set(-Math.PI / 2, 0, lerp(0.6, 0.15, k)); b.bend(0, 0.2, t);
    const kk = easeInOut(t / T); place(c, [-0.5, lerp(1.4, 1.28, kk), -0.66], [-0.52, 0.86, -0.86]);
    return { bloom: 0.3, exposure: 0.9 };
  } };
}

// ============ 5: tiny red and blue fibres (macro under a lens) ============
function s_macro({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x0e1a24, 0x14283a, 0x1d3a50, 0x0e1a24);
  const F = fibreMat(0.8); scene.add(F);
  const key = new THREE.PointLight(0xffffff, 1.2, 3, 1.2); key.position.set(0.3, 0.3, 0.7); scene.add(key);
  const ringT = canvasTex(256, 256, (g, w, h) => { g.strokeStyle = '#fff'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, 118, 0, 7); g.stroke(); });
  const lens = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.34), new THREE.MeshBasicMaterial({ map: ringT, transparent: true, toneMapped: false, depthTest: false })); scene.add(lens);
  const c = cam(30); const T = D(5);
  return { scene, camera: c, update(t) {
    const pulse = easeOut(range(t, 1.0, 1.5));
    F.reds.forEach((f, i) => { f.material.emissive = f.material.emissive || new THREE.Color(); f.material.emissive.set(f.material.color).multiplyScalar(0.25 + pulse * (0.4 + 0.4 * Math.sin(t * 5 + i))); });
    const k = easeInOut(t / T); const cx = lerp(-0.12, 0.1, k), cy = lerp(-0.08, 0.06, k);
    place(c, [cx, cy, lerp(0.75, 0.55, k)], [cx, cy, 0]);
    lens.position.set(cx, cy, 0.05); lens.visible = t > 0.2;
    return { bloom: 0.5, exposure: 0.8 };
  } };
}

// ============ 6: about 4,000 folds to tear one (folding faster and faster) ============
function s_fold({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0xffd25a, 0xffe08a, 0xfff2c8, 0xffd25a);
  const b = note(); b.scale.setScalar(2.2); scene.add(b);
  const ghosts = []; for (let i = 0; i < 3; i++) { const g = note(); g.scale.setScalar(2.2); g.material = g.material.clone(); g.material.transparent = true; g.material.opacity = 0.25 - i * 0.07; scene.add(g); ghosts.push(g); }
  const key = new THREE.PointLight(0xffffff, 2.5, 3, 1.2); key.position.set(0.3, 0.4, 0.8); scene.add(key);
  const c = cam(32); const T = D(6);
  const ph = t => t * (5 + t * 6);  // speeds up
  return { scene, camera: c, update(t) {
    const cu = u => 0.85 * (0.5 - 0.5 * Math.cos(u));
    b.bend(cu(ph(t)), 0, t); b.position.set(0, 0, 0); b.rotation.set(0.35, -0.95, 0);
    ghosts.forEach((g, i) => { g.bend(cu(ph(Math.max(0, t - 0.03 * (i + 1)))), 0, t); g.position.set(0, 0, -0.002 * (i + 1)); g.rotation.set(0.35, -0.95, 0); g.visible = t > 0.8; });
    const k = easeInOut(t / T); place(c, [lerp(0.05, -0.05, k), 0.08, lerp(1.0, 0.85, k)], [0, 0.02, 0.05]);
    if (t > 1.6) addShake(c, t, 1.2, 6);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}

// ============ 7: so dad lets it dry flat — on a towel on the washer, sunshine ============
function s_dry({ makeStage }) {
  const { scene } = roomScene(makeStage);
  const tw = towel(0xf4a0b4); tw.position.set(-0.55, 0.858, -0.85); scene.add(tw);
  const b = note(); scene.add(b);
  const sunK = new THREE.SpotLight(0xffe8b0, 6, 3, 0.5, 0.6); sunK.position.set(0.2, 2.0, -0.6); sunK.target.position.set(-0.55, 0.86, -0.85); scene.add(sunK, sunK.target);
  const wisps = []; for (let i = 0; i < 6; i++) { const w = glow(0xffffff, 0.06); w.material.opacity = 0.25; scene.add(w); wisps.push(w); }
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.0, 1.0)); const bp = V(-0.55, lerp(1.02, 0.868, k), -0.85);
    b.position.copy(bp); b.rotation.set(-Math.PI / 2, 0, lerp(0.8, 0.2, k)); b.bend(lerp(0.3, 0, k), lerp(0.6, 0, k), t);
    wisps.forEach((w, i) => { const u = (t * 0.5 + i / 6) % 1; w.position.set(bp.x + (i - 2.5) * 0.025 + Math.sin(t * 2 + i) * 0.01, bp.y + 0.02 + u * 0.15, bp.z); w.visible = t > 0.9; w.material.opacity = 0.25 * (1 - u); });
    const kk = easeOut(t / T); place(c, [-0.55, lerp(1.32, 1.22, kk), -0.72], [-0.55, 0.86, -0.86], kk * 0.3);
    return { bloom: 0.45, exposure: 0.85 };
  } };
}

// ============ 8: still worth twenty dollars — dad + daughter, crisp dry bill, check ============
function s_worth({ makeStage }) {
  const { scene } = roomScene(makeStage);
  const d = DAD(); d.root.position.set(-0.05, 0, -0.15); d.root.rotation.y = -0.2; scene.add(d.root);
  const g = GIRL(); g.root.position.set(0.3, 0, 0.35); g.root.rotation.y = -0.45; scene.add(g.root);
  const b = note(); scene.add(b); const ck = check(true, 0.07); scene.add(ck);
  const kd = faceKey(scene, d, 1.8);
  const c = cam(32); const T = D(8);
  return { scene, camera: c, update(t) {
    relax(d, t, { neck: [0.05, 0.15, 0] }); relax(g, t, { neck: [-0.1, 0.3, 0] });
    const up = kf(t, [[0, 0], [0.3, 1.1], [0.5, 1]], easeOut); const hp = local(d, 0.12, lerp(1.0, 1.32, up), 0.42); d.reach('r', hp);
    b.position.copy(hp).add(V(0, 0.05, 0.03)); b.rotation.set(0, -0.2, Math.sin(t * 4) * 0.04); b.bend(0, 0, t);
    ck.position.copy(b.position).add(V(0.1, 0.06, 0.03)); ck.scale.setScalar(Math.max(0.001, kf(t, [[0.4, 0], [0.6, 1.25], [0.75, 1]])));
    kd(); live(d, { smile: 1.0, brow: 0.6, look: [0.1, 0.1] }, t, 8); live(g, { smile: 0.8, brow: 0.4, wide: 0.2, look: [-0.5, 0.25] }, t, 9);
    const h = d.headPos(), k = easeOut(t / T); place(c, [h.x + 0.2, h.y - 0.1, h.z + lerp(2.3, 2.1, k)], [h.x + 0.18, h.y - 0.2, h.z]);
    return { bloom: 0.5, exposure: 1.05 };
  } };
}

// ============ 9: yes, he just did real money laundering — bill pegged on a clothesline, girl rolls her eyes ============
function s_joke({ makeStage }) {
  const { scene } = roomScene(makeStage);
  const L = clothesline(1.6); L.position.set(0.1, 1.75, -0.55); scene.add(L);
  const b = note(); b.rotation.x = 0; scene.add(b);
  const p1 = clothespin(), p2 = clothespin(); scene.add(p1, p2);
  const socks = []; const cols = [0xe8392b, 0x2a8aff, 0xf2c230]; for (let i = 0; i < 3; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.18, 0.01), std(cols[i], { roughness: 1 })); s.position.set(-0.5 + i * 0.22 + (i > 1 ? 0.55 : 0), 1.66, -0.55); s.castShadow = true; scene.add(s); socks.push(s); }
  const d = DAD(); d.root.position.set(-0.15, 0, 0.0); d.root.rotation.y = 0.25; scene.add(d.root);
  const g = GIRL(); g.root.position.set(0.2, 0, 0.4); g.root.rotation.y = -0.4; scene.add(g.root);
  const kd = faceKey(scene, d, 1.6);
  const c = cam(34); const T = D(9);
  return { scene, camera: c, update(t) {
    relax(d, t, { neck: [0, 0.1, 0.05] }); relax(g, t, { neck: [-0.15, -0.2, 0.1] });
    const sw = Math.sin(t * 2.2) * 0.08; const bp = V(0.02, 1.7, -0.55);
    b.position.copy(bp).add(V(0, -BILL_H * 0.6, 0)); b.rotation.set(sw * 0.4, 0, 0); b.bend(0, 0.4, t);
    p1.position.copy(bp).add(V(-BILL_W * 0.35, 0, 0.005)); p2.position.copy(bp).add(V(BILL_W * 0.35, 0, 0.005));
    socks.forEach((s, i) => { s.rotation.x = Math.sin(t * 2.2 + i) * 0.08; });
    kd();
    live(d, { smile: 1.0, brow: kf(t, [[0, 0.3], [0.6, 1.0], [1.2, 0.5]]), blink: kf(t, [[0.9, 0], [1.0, 1], [1.25, 1], [1.35, 0]]), look: [0.1, 0.1] }, t, 10);
    live(g, { smile: 0.35, brow: 0.9, look: [-0.2, kf(t, [[0, 0], [0.8, 0.8], [1.6, 0.8], [2.0, 0.2]])] }, t, 11);
    const k = easeInOut(t / T); place(c, [lerp(0.02, 0.08, k), 1.55, lerp(2.5, 2.35, k)], [0.0, 1.5, -0.2]);
    return { bloom: 0.45, exposure: 1.05 };
  } };
}

// ============ 10: what's the most you've found in your pockets? (girl to camera) ============
function s_end({ makeStage }) {
  const { scene } = roomScene(makeStage);
  const g = GIRL(); g.root.position.set(0.1, 0, -0.1); scene.add(g.root);
  const key = faceKey(scene, g, 1.8);
  const c = cam(32); const T = D(10);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.05, 0, 0.12 * Math.sin(t * 1.5)] });
    key(); live(g, { smile: kf(t, [[0, 0.3], [1.2, 0.4], [1.8, 0.85]]), brow: kf(t, [[0, 0.3], [0.8, 1.0], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = g.headPos(), k = easeOut(t / T); place(c, [h.x + 0.06, h.y - 0.05, h.z + lerp(0.95, 0.8, k)], [h.x, h.y - 0.12, h.z]);
    return { bloom: 0.4, exposure: 1.05 };
  } };
}

const BUILD = [s_hook, s_mush, s_whole, s_fibre, s_jeans, s_macro, s_fold, s_dry, s_worth, s_joke, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = { 0: [0.45] };
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
