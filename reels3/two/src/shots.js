// "Sent to Police for a $2 Bill" — AH MARKETS Short. Lunch tray POV under police lights, cafeteria FAKE stamp, counterfeit pen,
// school officer (real dad + police hat, Kimodo 'explain'), grandma's kitchen (real grandma, 'coin_look'), bank REAL stamp,
// stacks vs lone $2, 1966 -> 1976 year counter, dusty $2 shelf, REAL MONEY stamp, grandma asks viewers ('ck_ask').
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { twoNote, TWO_W, TWO_H, cafeteria, tray, pen, streak, office, kitchen, purse, shelf, dust, glow, textPlate, canvasTex } from './twoprops.js';
import { bigStamp, check } from './noteprops.js';
import { billStack, bill } from './cashprops.js';
import { policeHat } from './burnprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';
import { bankFront } from './bankprops.js';

const EXPLAIN = 'kimodo/explain', ASK = 'kimodo/ck_ask', LOOK = 'kimodo/coin_look';
await document.fonts.load('900 40px Lab');
await loadCast(['real_dad', 'real_grandma'], [EXPLAIN, ASK, LOOK]);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
const CUT4 = clamp(Wd('from', 'l4', B(3) + 1.4) - B(3), 1.0, 1.8);
export const LABELS = [
  [0, B(1) - 0.05, 'FAKE $2 BILL?', 66, 14],
  [B(1) + 0.05, B(2) - 0.05, 'SCHOOL POLICE', 60, 14],
  [B(3) + 0.05, B(3) + CUT4 - 0.05, '1953', 120, 14],
  [B(6) + 0.05, B(7) - 0.05, 'RARELY SPENT', 62, 14],
  [Wd('never', 'l8', B(7) + 1.6), B(8) - 0.05, 'NO LUNCH', 80, 14],
]
const RED = '#c8302a', GRN = '#2f8a4a';
const DAD = () => makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a });
const GMA = () => makeReal({ who: 'real_grandma', height: 1.62, idle: [0.7, 0.3], iris: 0x4a3a2a });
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
const hatOn = (p, h) => { const hp = p.headPos(); h.position.set(hp.x, hp.y - 0.085, hp.z - 0.02); h.rotation.set(-0.08, p.root.rotation.y, 0); };

// 0: hook — a $2 bill slaps onto a lunch tray, red/blue police light sweeps the tray
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.6 }); hideShadowFloor(scene); const C = cafeteria(scene);
  const T = tray(); T.position.set(0, C.topY, -0.45); scene.add(T);
  const n = twoNote(RED, '1953'); scene.add(n);
  const fx = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xff0000, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthTest: false, toneMapped: false })); fx.renderOrder = 998; scene.add(fx);
  const c = cam(34); const TT = D(0);
  return { scene, camera: c, update(t) {
    const k = easeIn(range(t, 0.0, 0.18)); n.position.set(0.09, C.topY + 0.02 + (1 - k) * 0.25, -0.43); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2 + 0.15 + (1 - k) * 0.8);
    const on = 0.6 + 0.4 * range(t, 0.0, 0.3), p = Math.floor(t * 5) % 2;
    place(c, [0.09, C.topY + lerp(0.55, 0.45, easeOut(t / TT)), -0.25], [0.06, C.topY, -0.45]); if (t > 0.25 && t < 0.4) addShake(c, t, 1.4, 2);
    toCam(fx, c, 0.2); fx.scale.set(0.3, 0.3, 1); fx.material.color.set(p ? 0xff1010 : 0x1040ff); fx.material.opacity = on * 0.45;
    return { bloom: 0.5, exposure: 0.85 };
  } };
}
// 1: Texas 2016 — the lunch line, tray slides along the rail, FAKE stamp on "fake"
function s_lunch({ makeStage }, o = {}) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.6 }); hideShadowFloor(scene); const C = cafeteria(scene);
  const T = tray(); scene.add(T); const n = twoNote(RED, '1953'); n.rotation.set(-Math.PI / 2, 0, 0.2); n.position.set(0.09, 0.016, 0.06); T.add(n);
  const F = bigStamp(o.stamp === false ? 'X' : 'FAKE', '#e8262a'); if (o.stamp === false) F.visible = false; F.renderOrder = 999; scene.add(F); const wf = Wd('fake', 'l3', B(2) + 1.0) - B(2);
  const c = cam(36); const TT = D(o.beat ?? 2);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0, o.stamp === false ? TT : 0.9)); T.position.set(lerp(-0.6, 0, k), 0.9, -0.45);
    place(c, [T.position.x + lerp(0.0, 0.12, easeInOut(t / TT)), 1.42, 0.05], [T.position.x + 0.08, 0.9, -0.36]);
    if (o.stamp !== false) { toCam(F, c, 0.7); F.translateY(-0.02); stamp(F, t, wf, 0.24); if (t > wf && t < wf + 0.15) addShake(c, t, 1.5, 3); } else { const kk = easeIn(range(t, 0, TT)); place(c, [T.position.x + 0.09, lerp(1.42, 1.38, kk), lerp(0.05, -0.32, kk)], [T.position.x + 0.09, 0.9, -0.43]); }
    return { bloom: 0.4, exposure: 1.0 };
  } };
}
// 2: counterfeit pen could not check it — pen swipe across the note, mark stays pale, big "?"
function s_pen({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.6 }); hideShadowFloor(scene); const C = cafeteria(scene);
  const n = twoNote(GRN, '1976'); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, C.topY + 0.002, -0.45); scene.add(n);
  const P = pen(); P.scale.setScalar(0.45); scene.add(P); const S = streak(); S.rotation.set(-Math.PI / 2, 0, Math.PI / 2 + 0.25); scene.add(S);
  const Q = textPlate('?', 0.022, 0.022, '#fff', '#f2a020'); scene.add(Q);
  const c = cam(32); const TT = D(2);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.1, 0.8)); const z0 = -0.5, z1 = -0.4; const z = lerp(z0, z1, k), x = lerp(0.012, -0.012, k);
    P.position.set(x + 0.02, C.topY + 0.04, z); P.rotation.set(0.4, 0, 0.5);
    S.scale.set(Math.max(0.001, Math.hypot(z - z0, 0.025 * k)), 1, 1); S.position.set((0.012 + x) / 2, C.topY + 0.004, (z0 + z) / 2);
    Q.position.set(0.0, C.topY + 0.02, -0.47); Q.rotation.x = -1.2; Q.scale.setScalar(Math.max(0.001, kf(t, [[0.9, 0], [1.05, 1.3], [1.2, 1]])));
    place(c, [0.0, C.topY + lerp(0.38, 0.33, easeOut(t / TT)), -0.3], [0, C.topY, -0.45]);
    return { bloom: 0.35, exposure: 1.0 };
  } };
}
// 3: an officer warned of big trouble — real dad, police hat, red/blue flashes
function s_officer({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 3], sun: 0.5 }); hideShadowFloor(scene); const O = office(scene);
  const d = DAD(); d.root.position.set(0, 0, -0.75); scene.add(d.root);
  const sign = textPlate('POLICE', 0.5, 0.14, '#fff', '#1d3a8a'); sign.position.set(0.05, 2.08, -1.17); sign.scale.setScalar(0.75); 
  const fx = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xff0000, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthTest: false, toneMapped: false })); fx.renderOrder = 998; scene.add(fx);
  const key = faceKey(scene, d, 2.0);
  const c = cam(32); const TT = D(1);
  return { scene, camera: c, update(t) {
    O.tick(t, t < 1.5 ? 1 : 0.2); d.tick(t); d.setPose({ ...RELAX, clip: EXPLAIN, from: 0.8, speed: 0.9 }); key();
    live(d, { brow: -0.8, smile: -0.4, look: [0, 0] }, t, 5);
    const h = d.headPos(), k = easeOut(t / TT); if (t < 1.5) place(c, [h.x - 0.3, h.y - 0.08, h.z + lerp(1.6, 1.4, k)], [h.x + 0.06, h.y - 0.06, h.z], 0.05); else place(c, [h.x + 0.35, h.y - 0.02, h.z + lerp(1.25, 1.15, k)], [h.x, h.y - 0.04, h.z], -0.05);
    toCam(fx, c, 0.2); fx.scale.set(0.3, 0.3, 1); fx.material.color.set(Math.floor(t * 4) % 2 ? 0xff1010 : 0x1040ff); fx.material.opacity = t < 1.5 ? 0.16 : 0.04;
    return { bloom: 0.45, exposure: 1.0 };
  } };
}
// 4: it came from Grandma, a 1953 note — red seal note on the kitchen table, cut up to grandma's face
function s_grandma({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, -1], sun: 0.4 }); hideShadowFloor(scene); const K = kitchen(scene);
  const n = twoNote(RED, '1953'); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2 + 0.1); n.position.set(0.05, K.topY + 0.003, 0.05); scene.add(n);
  const pu = purse(); pu.position.set(0.25, K.topY, -0.1); scene.add(pu);
  const g = GMA(); g.root.position.set(0, 0, -0.65); scene.add(g.root);
  const key = faceKey(scene, g, 0.9, 0xffe8c8);
  const R4 = bigStamp('REAL', '#1fae52'); R4.renderOrder = 999; scene.add(R4); const wr = Wd('real', 'l4', B(3) + 0.5) - B(3);
  const c = cam(32); const TT = D(3), cut = CUT4;
  return { scene, camera: c, update(t) {
    g.tick(t); g.setPose({ ...RELAX }); key();
    live(g, { smile: 0.95, brow: 0.15, look: [0.15, -0.1] }, t, 8);
    R4.visible = false; if (t < cut) { place(c, [0.05, K.topY + lerp(0.3, 0.25, t / cut), 0.18], [0.05, K.topY, 0.05]); }
    else { const h = g.headPos(), k = easeOut(range(t, cut, TT)); place(c, [h.x - 0.2, h.y - 0.05, h.z + lerp(1.2, 1.0, k)], [h.x, h.y - 0.12, h.z]); }
    return { bloom: 0.45, exposure: 1.05 };
  } };
}
// 5: a bank checked it — the old note on a counter, green REAL stamp + tick
function s_bank({ makeStage }) {
  const scene = studio(makeStage, 0x0e1622, 0x1a2a3a);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), std(0xe8e2d4, { roughness: 0.3 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.9; top.receiveShadow = true; scene.add(top);
  const n = twoNote(RED, '1953'); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, 0.902, 0); scene.add(n);
  const S = bigStamp('REAL', '#1fae52'); S.renderOrder = 999; scene.add(S); const ok = check(true, 0.05); ok.renderOrder = 1000; scene.add(ok);
  const c = cam(32); const TT = D(5), ts = Wd('real', 'l6', B(5) + 1.0) - B(5) - 0.05;
  return { scene, camera: c, update(t) {
    place(c, [0, 0.9 + lerp(0.36, 0.3, easeOut(t / TT)), 0.12], [0, 0.9, 0]); if (t > ts && t < ts + 0.15) addShake(c, t, 1.4, 4);
    toCam(S, c, 0.6); S.scale.setScalar(1); stamp(S, t, ts, 0.36); S.rotation.z += -0.18;
    toCam(ok, c, 0.55); ok.translateY(-0.04); ok.translateX(0.05); stamp(ok, t, ts + 0.5, 1);
    return { bloom: 0.4, exposure: 1.05 };
  } };
}
// 6: why do people think they're fake? — piles of everyday bills fly past, one lone $2 in the middle
function s_why({ makeStage }) {
  const scene = studio(makeStage, 0x161018, 0x2a1a2e);
  const R = rng(12), F = []; const ds = [1, 5, 20, 10]; for (let i = 0; i < 26; i++) { const b = bill(ds[i % 4]); b.userData = { x: (R() - 0.5) * 1.0, z: -0.3 - R() * 0.6, o: R(), r: R() * 6 }; scene.add(b); F.push(b); }
  const n = twoNote(GRN, '1976'); n.scale.setScalar(1.8); scene.add(n); const gl = glow(0xffe080, 0.25); scene.add(gl); scene.add(new THREE.HemisphereLight(0xffffff, 0x302030, 1.2));
  const c = cam(34); const TT = D(6);
  return { scene, camera: c, update(t) {
    F.forEach(b => { const u = b.userData, x = ((t * 0.6 + u.o) % 1) * 2.0 - 1.0; b.position.set(x * 0.35, 1.0 + u.x * 0.7, u.z * 0.5 + 0.1); b.rotation.set(t + u.r, u.r, Math.sin(t * 2 + u.r) * 0.4); });
    n.position.set(0, 1.0, 0); n.rotation.set(Math.sin(t * 1.3) * 0.15, Math.sin(t * 0.9) * 0.3, Math.PI / 2); gl.position.set(0, 1.0, -0.05);
    place(c, [0, 1.0, lerp(1.1, 0.9, easeOut(t / TT))], [0, 1.0, 0]);
    return { bloom: 0.5, exposure: 1.0 };
  } };
}
// 7: printing stopped in 1966, came back in 1976 — year plates: 1966 + STOPPED, counter rolls to 1976 + check
function s_years({ makeStage }) {
  const scene = studio(makeStage, 0x10141a, 0x1c2430);
  const yrs = []; for (let y = 1966; y <= 1976; y++) { const p = textPlate(String(y), 0.36, 0.14, '#ffe11a', null); p.position.set(0, 1.17, 0); p.visible = false; scene.add(p); yrs.push(p); }
  const ST = bigStamp('STOPPED', '#e8262a'); ST.scale.setScalar(0.6); scene.add(ST); const ok = check(true, 0.07); scene.add(ok);
  const n = twoNote(GRN, '1976'); n.scale.setScalar(1.4); scene.add(n);
  const w66 = Wd('sixty-six', 'l5', B(4) + 0.8) - B(4), w76 = Wd('seventy-six', 'l5', B(4) + 1.8) - B(4); const roll0 = w66 + 0.45;
  const c = cam(34); const TT = D(4);
  return { scene, camera: c, update(t) {
    const idx = t < roll0 ? 0 : Math.min(10, Math.floor(range(t, roll0, w76) * 10.99)); yrs.forEach((p, i) => p.visible = i === idx);
    ST.position.set(0, 1.06, 0.02); stamp(ST, t, w66, 0.6); ST.visible = t > w66 && t < roll0; ST.rotation.z = -0.15;
    ok.position.set(0.09, 1.0, 0.03); stamp(ok, t, w76 + 0.05, 1);
    const lit = range(t, w76, w76 + 0.3); n.position.set(0, 1.045, -0.02); n.rotation.set(0, Math.sin(t) * 0.2, 0); n.material.color.setScalar(0.25 + 0.75 * lit);
    if (t < 1.5) place(c, [0, 1.0, lerp(1.2, 1.1, easeOut(t / TT))], [0, 1.0, 0]); else place(c, [0.08, 1.06, lerp(0.95, 0.88, easeOut(t / TT))], [0, 1.05, 0]);
    return { bloom: 0.45, exposure: 1.0 };
  } };
}
// 8: hardly anyone spends them — busy stacks of $1/$20 vs a dusty little $2 stack
function s_shelf({ makeStage }) {
  const scene = studio(makeStage, 0x14100c, 0x241c14); shelf(scene); scene.add(new THREE.HemisphereLight(0xfff0e0, 0x302010, 0.8));
  const S = [[1, 40, -0.46], [20, 36, -0.27], [5, 30, -0.08], [2, 6, 0.2]].map(([d, h, x]) => { const g = new THREE.Group(); for (let i = 0; i < 3; i++) { const s = billStack(h, d === 2 ? 1 : d); s.position.set(0, i * h * 0.0012 * 0, 0); s.position.z = (i - 1) * 0.08; g.add(s); } g.position.set(x, 0.92, 0); scene.add(g); return g; });
  const two = twoNote(GRN, '1976'); two.rotation.set(-Math.PI / 2, 0, 0); two.position.set(0.2, 0.92 + 6 * 0.0012 + 0.002, 0.0); scene.add(two);
  const Du = dust(160, 4, [0.4, 0.4, 0.3]); Du.position.set(0.2, 0.95, 0); scene.add(Du);
  const spot = new THREE.SpotLight(0xffe0b0, 1.5, 3, 0.35, 0.6); spot.position.set(0.2, 1.8, 0.6); spot.target.position.set(0.2, 0.92, 0); scene.add(spot, spot.target);
  const c = cam(34); const TT = D(6);
  return { scene, camera: c, update(t) {
    S.slice(0, 3).forEach((g, i) => { g.position.y = 0.92 + Math.abs(Math.sin(t * 6 + i * 1.7)) * 0.03; g.rotation.y = Math.sin(t * 3 + i) * 0.1; }); Du.tick(t);
    if (t < 1.6) { const k = easeInOut(range(t, 0, 1.6)); place(c, [lerp(-0.4, -0.1, k), 1.25, 0.85], [lerp(-0.4, -0.1, k), 0.95, 0]); } else { const k = easeOut(range(t, 1.6, TT)); place(c, [0.24, 1.2, lerp(0.5, 0.42, k)], [0.2, 0.94, 0]); }
    return { bloom: 0.25, exposure: 0.95 };
  } };
}
// 9: still real money — modern $2 with REAL MONEY stamp
function s_real({ makeStage }) {
  const scene = studio(makeStage, 0x0c1a10, 0x163a22);
  const n = twoNote(GRN, '2017'); n.scale.setScalar(2.4); n.rotation.z = Math.PI / 2; scene.add(n); const gl = glow(0x60ff90, 0.8); scene.add(gl);
  const S = bigStamp('VALID', '#1fae52'); S.renderOrder = 999; scene.add(S);
  const c = cam(34); const TT = D(9), ts = Wd('real', 'l10', B(9) + 1.0) - B(9);
  return { scene, camera: c, update(t) {
    n.position.set(0, 1.0, 0); n.rotation.y = Math.sin(t * 1.4) * 0.25; gl.position.set(0, 1.0, -0.05);
    place(c, [0, 1.0, lerp(1.0, 0.85, easeOut(t / TT))], [0, 1.0, 0]); if (t > ts && t < ts + 0.15) addShake(c, t, 1.3, 9);
    toCam(S, c, 0.6); stamp(S, t, ts, 0.33); S.rotation.z += -0.2;
    return { bloom: 0.5, exposure: 1.0 };
  } };
}
// 10: has anyone ever handed you a $2 bill? (real grandma to camera, Kimodo ask)
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, -1], sun: 0.4 }); hideShadowFloor(scene); kitchen(scene);
  const g = GMA(); g.root.position.set(0, 0, -0.65); scene.add(g.root);
  const key = faceKey(scene, g, 1.8, 0xffe8c8);
  const c = cam(32); const TT = D(10);
  return { scene, camera: c, update(t) {
    g.tick(t); g.setPose({ ...RELAX, clip: ASK, from: 0.3, speed: 0.8 }); key();
    live(g, { smile: kf(t, [[0, 0.5], [1.2, 0.6], [1.8, 0.9]]), brow: kf(t, [[0, 0.3], [0.8, 1.0], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = g.headPos(), k = easeOut(t / TT); place(c, [h.x - 0.15, h.y - 0.15, h.z + lerp(1.3, 1.1, k)], [h.x, h.y - 0.2, h.z]);
    return { bloom: 0.4, exposure: 1.05 };
  } };
}

// 4: an officer traced it to a corner shop, then took it to a bank — the 1953 note flies out of the shop door, then into the bank
function cornerShop() { const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.5, 1.0), std(0xc84a3a)); body.position.set(0, 0.75, -0.5); g.add(body);
  const aw = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.04, 0.5), new THREE.MeshStandardMaterial({ roughness: 0.8, map: canvasTex(512, 64, (c, W, H) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? '#f4f0e8' : '#2a8a4a'; c.fillRect(i * W / 16, 0, W / 16, H); } }) }));
  aw.position.set(0, 1.25, 0.18); aw.rotation.x = 0.35; g.add(aw);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), new THREE.MeshStandardMaterial({ color: 0xffe8a0, emissive: 0xffd070, emissiveIntensity: 0.6 })); win.position.set(-0.45, 0.75, 0.005); g.add(win);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.95), std(0x3a2a1a)); door.position.set(0.35, 0.475, 0.005); g.add(door);
  const sign = textPlate('CORNER SHOP', 1.2, 0.22, '#fff', '#1a3a6a'); sign.position.set(0, 1.62, 0.01); g.add(sign);
  g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); return g; }
function s_trace({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 5, 3], sun: 0.9 }); hideShadowFloor(scene); skyTo(scene, 0x5a9ae0, 0xa8d0f4, 0xd8ecfa, 0x8a8a8a);
  scene.add(new THREE.HemisphereLight(0xeaf4ff, 0x605848, 0.9));
  const road = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0x8a8a88, { roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.receiveShadow = true; scene.add(road);
  const shop = cornerShop(); shop.position.set(0, 0, 0); scene.add(shop);
  const bk = new THREE.Group(); scene.add(bk); bankFront(bk); bk.scale.setScalar(0.4); bk.position.set(3, 0, 0);
  const n = twoNote(RED, '1953'); n.scale.setScalar(4); scene.add(n);
  const c = cam(34); const TT = D(4), cut = clamp(Wd('bank', 'l5', B(4) + TT * 0.7) - B(4) - 0.5, 1.0, TT - 0.8);
  return { scene, camera: c, update(t) {
    if (t < cut) { const k = easeOut(range(t, 0.1, cut)); n.position.set(0.35 + k * 0.3, 0.5 + Math.sin(k * 3) * 0.3 + k * 0.4, 0.3 + k * 1.2); n.rotation.set(t * 3, t * 2, 0.3);
      place(c, [lerp(0.0, 0.2, k), 1.1, 5.2], [lerp(0.0, 0.2, k), 1.0, 0]); }
    else { const k = easeInOut(range(t, cut, TT)); n.position.set(lerp(2.7, 3.0, k), lerp(1.4, 0.5, k), lerp(1.8, 0.1, k)); n.rotation.set(t * 3, t * 2, 0.3); n.scale.setScalar(4 * (1 - k * 0.6));
      place(c, [lerp(2.9, 3.0, k), 1.1, lerp(5.6, 5.3, k)], [3.0, 1.0, 0]); }
    return { bloom: 0.3, exposure: 1.05 };
  } };
}
// 7: the officer brought the bill back... but she never got her lunch — note lands by grandma's purse, then the empty tray
function s_return({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, -1], sun: 0.5 }); hideShadowFloor(scene); const K = kitchen(scene);
  const n = twoNote(RED, '1953'); n.scale.setScalar(1.5); scene.add(n); const pu = purse(); pu.visible = false;
  const ok = check(true, 0.05); ok.renderOrder = 1000; scene.add(ok);
  const C = new THREE.Group(); C.position.set(0, 0, -8); scene.add(C);   const caf = cafeteria(C); const T = tray(); T.children.forEach((o, i) => { if (i >= 6) o.visible = false; }); T.position.set(0, caf.topY, -0.45); C.add(T);
  const c = cam(34); const TT = D(7), cut = clamp(Wd('but', 'l8', B(7) + TT * 0.55) - B(7) - 0.1, 1.0, TT - 0.9);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0, 0.5)); n.position.set(lerp(-0.5, 0.0, k), K.topY + 0.003 + (1 - k) * 0.1, -0.1); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2 + 0.1 + (1 - k));
    ok.visible = false;
    if (t < cut) { place(c, [0.04, K.topY + lerp(0.62, 0.56, range(t, 0, cut)), 0.42], [0.02, K.topY, 0.06]); ok.position.set(0.07, K.topY + 0.05, -0.04); ok.quaternion.copy(c.quaternion); stamp(ok, t, 0.55, 1); }
    else { const kk = easeOut(range(t, cut, TT)); const p = C.position; place(c, [p.x + 0.05, caf.topY + lerp(0.75, 0.68, kk), p.z + lerp(0.25, 0.18, kk)], [p.x - 0.03, caf.topY, p.z - 0.5]); }
    return { bloom: 0.3, exposure: t < cut ? 0.88 : 0.85 };
  } };
}

const s_loop = a => s_lunch(a, { stamp: false, beat: 8 });   // last beat pushes into the hook's tray: loops into line 1
const BUILD = [s_hook, s_officer, s_lunch, s_grandma, s_trace, s_bank, s_shelf, s_return, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = {};   // s_grandma cuts internally at CUT4 (sound.py CF)
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
