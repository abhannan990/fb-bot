// "Termites Ate His Life Savings" — AH MARKETS Short (objects only, ~20 s loop). Trunk lid opens on a termite swarm, macro of
// notes being eaten away, family house that fades, cotton fibre + macro termite, bank offer, US $20 eaten vs 50% meter, cash
// goes back into the trunk and the lid shuts (loops to the opening).
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { bundle, eatNote, rupeeTex, trunk, termites, room, house, fibres, bigTermite, usBill, meter, glow, textPlate, canvasTex } from './termprops.js';
import { bigStamp, check } from './noteprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

await document.fonts.load('900 40px Lab');
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [0, B(1) - 0.05, 'TERMITES ATE IT?', 62, 14],
  [B(1) + 0.05, B(2) - 0.05, '5 LAKH RUPEES', 62, 14],
  [B(2) + 0.05, B(3) - 0.05, 'NEW HOUSE', 76, 14],
  [B(3) + 0.05, B(4) - 0.05, 'COTTON', 90, 14],
  [B(5) + 0.05, B(6) - 0.05, 'OVER 50% = FREE', 62, 14],
]
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3; const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.5, col = 0xfff0e0) => { const l = new THREE.PointLight(col, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.3, h.y + 0.25, h.z + 0.9 * Math.cos(p.root.rotation.y)); }; };
function studio(makeStage, top = 0x0e1a14, mid = 0x16301f) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, top, mid, mid, top);
  const key = new THREE.SpotLight(0xfff4e0, 10, 5, 0.6, 0.5); key.position.set(0.5, 1.6, 1.6); key.target.position.set(0, 1, 0); scene.add(key, key.target); scene.add(new THREE.HemisphereLight(0xffffff, 0x203020, 0.5)); return scene; }

const stamp = (m, t, t0, s = 1) => { m.visible = t > t0; m.scale.setScalar(Math.max(0.001, kf(t, [[t0, 2.2 * s], [t0 + 0.12, 0.92 * s], [t0 + 0.22, s]]))); };
const toCam = (o, c, d) => { c.updateMatrixWorld(true); o.position.copy(c.position).add(c.getWorldDirection(V()).multiplyScalar(d)); o.quaternion.copy(c.quaternion); };


function trunkScene(makeStage) { const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.5 }); hideShadowFloor(scene); room(scene);
  const T = trunk(); scene.add(T); const Bn = bundle(3, 14); Bn.position.set(0, 0.03, 0); Bn.scale.setScalar(1.6); scene.add(Bn);
  const Tm = termites(90, 3, 0.13, 0.85); Tm.position.set(0, 0.03 + 14 * 0.0016 * 1.6, 0); scene.add(Tm);
  const L = new THREE.PointLight(0xffe8c0, 0.6, 1.2, 1.5); L.position.set(0, 0.5, 0.25); scene.add(L); return { scene, T, Bn, Tm }; }
// 0: hook — the trunk lid swings open on a termite swarm and a half-eaten cash bundle
function s_open({ makeStage }) {
  const { scene, T, Bn, Tm } = trunkScene(makeStage); const c = cam(36); const TT = D(0);
  return { scene, camera: c, update(t) {
    T.lid.rotation.x = -lerp(1.1, 1.9, easeOut(range(t, 0, 0.4))); Bn.eat(0.55 + t * 0.03); Tm.tick(t);
    if (t < 1.5) place(c, [0, lerp(1.0, 0.9, easeOut(t / 1.5)), lerp(0.32, 0.28, easeOut(t / 1.5))], [0, 0.05, -0.02]); else place(c, [0.12, lerp(0.55, 0.5, range(t, 1.5, TT)), 0.2], [0.0, 0.04, -0.01], 0.08); if (t < 0.12) addShake(c, t, 1.2, 1);
    return { bloom: 0.35, exposure: 1.0 };
  } };
}
// 1: termites ate 5 lakh — macro on the notes being eaten away
function s_eat({ makeStage }) {
  const { scene, T, Bn, Tm } = trunkScene(makeStage); T.lid.rotation.x = -1.9; const c = cam(30); const TT = D(1);
  return { scene, camera: c, update(t) {
    Bn.eat(lerp(0.3, 0.85, easeInOut(t / TT))); Tm.tick(t + 3);
    if (t < TT * 0.5) place(c, [0.05, 0.42, 0.22], [0, 0.05, 0]); else place(c, [-0.08, 0.32, 0.14], [0, 0.05, 0.01], 0.1);
    return { bloom: 0.3, exposure: 1.05 };
  } };
}
// 2: cash for a new family house — the house turns, then fades to a wire outline (dream gone)
function s_house({ makeStage }) {
  const scene = studio(makeStage, 0x1a1408, 0x3a2a14); const H = house(); H.position.y = 0.85; scene.add(H);
  const Bn = bundle(8, 10); Bn.scale.setScalar(2.2); Bn.position.set(0, 0.83, 0.32); scene.add(Bn);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(0.6, 40), std(0x6a8a4a)); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.849; fl.receiveShadow = true; scene.add(fl);
  const mats = []; H.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.transparent = true; mats.push(o.material); } });
  const c = cam(34); const TT = D(2);
  return { scene, camera: c, update(t) {
    H.rotation.y = 0.5 + t * 0.4; const f = range(t, TT * 0.55, TT); mats.forEach(m => { m.opacity = 1 - f * 0.85; m.wireframe = f > 0.5; }); Bn.eat(f * 0.9);
    place(c, [0, 1.2, lerp(1.75, 1.6, easeOut(t / TT))], [0, 1.02, 0]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}
// 3: money is cotton, termites eat plant fibre — cotton boll beside a note that termites chew away
function cottonBoll() { const g = new THREE.Group(), R = rng(21); const w = std(0xd8d4cc, { roughness: 0.95 });
  for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.03 + R() * 0.012, 14, 10), w); b.position.set((R() - 0.5) * 0.07, 0.04 + R() * 0.04, (R() - 0.5) * 0.07); g.add(b); }
  for (let i = 0; i < 5; i++) { const a = i / 5 * 6.28; const p = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.07, 6), std(0x5a3a1a)); p.position.set(Math.cos(a) * 0.04, 0.02, Math.sin(a) * 0.04); p.rotation.set(Math.sin(a) * 1.2, 0, -Math.cos(a) * 1.2); g.add(p); }
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.006, 0.12, 6), std(0x4a6a2a)); stem.position.y = -0.04; g.add(stem); return g; }
function s_fibre({ makeStage }) {
  const scene = studio(makeStage, 0x0e1612, 0x1c2c22);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), std(0x6a4a2a, { roughness: 0.7 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.9; top.receiveShadow = true; scene.add(top);
  const n = eatNote(rupeeTex(500), 31); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.scale.setScalar(1.4); n.position.set(0.03, 0.902, 0.02); scene.add(n);
  const Tm = termites(70, 9, 0.06, 0.6); Tm.position.set(0.03, 0.9, 0.02); scene.add(Tm);
  const C = cottonBoll(); C.scale.setScalar(0.6); C.position.set(-0.04, 0.93, -0.11); scene.add(C);
  const c = cam(32); const TT = D(3);
  return { scene, camera: c, update(t) {
    Tm.tick(t, 1.2); n.eat(lerp(0.25, 0.7, t / TT)); C.rotation.y = t * 0.4;
    if (t < 1.2) place(c, [0.0, 1.3, 0.32], [0.0, 0.92, -0.03]); else place(c, [0.05, 1.15, 0.2], [0.03, 0.9, 0.02], 0.06);
    return { bloom: 0.35, exposure: 1.05 };
  } };
}
// 4: a bank offered to pay him back — eaten bundle on a bank counter, tick + "BANK" plate
function s_bank({ makeStage }) {
  const scene = studio(makeStage, 0x0e1622, 0x1a2a3a);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), std(0xe8e2d4, { roughness: 0.3 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.9; top.receiveShadow = true; scene.add(top);
  const Bn = bundle(11, 10); Bn.position.set(0, 0.9, 0); Bn.scale.setScalar(1.3); Bn.rotation.y = Math.PI / 2; Bn.eat(0.6); scene.add(Bn);
  const plate = textPlate('BANK', 0.16, 0.05, '#fff', '#1d4fc8'); plate.position.set(0, 0.93, -0.16); scene.add(plate);
  const ok = check(true, 0.06); ok.renderOrder = 1000; scene.add(ok);
  const c = cam(32); const TT = D(4), ts = Wd('back', 'l5', B(4) + 1.2) - B(4);
  return { scene, camera: c, update(t) {
    place(c, [0, 0.9 + lerp(0.5, 0.44, easeOut(t / TT)), 0.26], [0, 0.9, -0.05]);
    ok.position.set(0.07, 0.95, 0.02); ok.lookAt(c.position); stamp(ok, t, ts, 1);
    return { bloom: 0.4, exposure: 1.05 };
  } };
}
// 5: US: over half a bill survives -> free swap — $20 eaten, meter stays above 50%
function s_us({ makeStage }) {
  const scene = studio(makeStage, 0x0c1a10, 0x163a22);
  const b = usBill(4); b.scale.setScalar(2.6); b.rotation.z = Math.PI / 2; b.position.set(0, 1.03, 0); scene.add(b);
  const M = meter(); M.scale.setScalar(0.5); M.position.set(0, 0.86, 0.05); scene.add(M);
  const ok = check(true, 0.07); ok.renderOrder = 1000; scene.add(ok);
  const c = cam(34); const TT = D(5);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.1, 1.4)); b.eat(k * 0.3); M.set(1 - k * 0.42); b.rotation.y = Math.sin(t * 1.3) * 0.15;
    if (t < 1.4) place(c, [0, 1.0, 0.95], [0, 1.0, 0]); else if (t < 3.2) place(c, [0.1, 0.98, 0.72], [0, 0.97, 0], 0.04); else place(c, [-0.06, 1.02, lerp(0.85, 0.8, range(t, 3.2, TT))], [0, 0.98, 0], -0.03);
    ok.visible = false;
    return { bloom: 0.45, exposure: 1.0 };
  } };
}
// 6: so before you hide cash in a box... — fresh bundle drops into the trunk, lid swings shut (loops into the hook)
function s_loop({ makeStage }) {
  const { scene, T, Bn, Tm } = trunkScene(makeStage); const c = cam(36); const TT = D(6);
  Tm.visible = false; Bn.eat(0);
  return { scene, camera: c, update(t) {
    const d = easeIn(range(t, 0, 0.4)); Bn.position.y = 0.03 + (1 - d) * 0.3;
    T.lid.rotation.x = -lerp(1.9, 1.1, easeIn(range(t, TT - 0.6, TT)));
    place(c, [0, lerp(0.85, 1.0, easeIn(t / TT)), lerp(0.26, 0.32, easeIn(t / TT))], [0, 0.05, -0.02]);
    return { bloom: 0.35, exposure: 1.0 };
  } };
}

const BUILD = [s_open, s_eat, s_house, s_fibre, s_bank, s_us, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = {};   // in-shot angle cuts are inside s_eat, s_fibre, s_us (sound.py CF)
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
