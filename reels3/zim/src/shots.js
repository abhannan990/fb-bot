// "The 100 Trillion Dollar Note" — AH MARKETS Short (objects only, ~30 s loop, complete story). A generic 100-trillion note spins out of
// a pile of cash, hangs in a collector's frame, a loaf's price tag doubles, the note = three $10 bills, twelve zeros fly off, a bank counter
// pays 40 cents back, collectors frame it again and the camera pushes in to the opening close-up (loop).
import * as THREE from 'three';
import { zimNote, frame, loaf, tagPlates, usTen, coin, textPlate, canvasTex, ZW, ZH } from './zimprops.js';
import { bigStamp, check } from './noteprops.js';
import { dust } from './twoprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

await document.fonts.load('900 40px Lab');
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [0, B(1) - 0.05, '$100 TRILLION?', 62, 12],
  [B(1) + 0.05, B(2) - 0.05, 'SOUVENIR', 80, 12],
  [B(2) + 0.05, B(3) - 0.05, 'PRICES x2 A DAY', 56, 12],
  [B(3) + 0.05, B(4) - 0.05, '$30 ON DAY 1', 64, 12],
  [B(4) + 0.05, B(5) - 0.05, '12 ZEROS CUT', 64, 12],
  [B(5) + 0.05, B(6) - 0.05, '40 CENTS', 80, 12],
];
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
function studio(makeStage, top = 0x141a26, mid = 0x2a3448) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, top, mid, mid, top);
  const key = new THREE.SpotLight(0xfff4e0, 10, 5, 0.6, 0.5); key.position.set(0.5, 1.8, 1.6); key.target.position.set(0, 1, 0); scene.add(key, key.target); scene.add(new THREE.HemisphereLight(0xffffff, 0x203040, 0.7)); return scene; }
const stamp = (m, t, t0, s = 1) => { m.visible = t > t0; m.scale.setScalar(Math.max(0.001, kf(t, [[t0, 2.2 * s], [t0 + 0.12, 0.92 * s], [t0 + 0.22, s]]))); };


const ang = (t, TT, n) => Math.min(n - 1, Math.floor(t / (TT / n)));   // which in-shot angle (n equal parts)
const loc = (t, TT, n) => (t % (TT / n)) / (TT / n);
function room(makeStage, top = 0x1a2a24, mid = 0x2e4a3e) { const scene = studio(makeStage, top, mid);
  const tb = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), std(0x5a3a22, { roughness: 0.55 })); tb.rotation.x = -Math.PI / 2; tb.position.y = 0.9; tb.receiveShadow = true; scene.add(tb); return scene; }
function stacks(scene, n = 14, seed = 2) { const R = rng(seed), g = new THREE.Group();
  for (let i = 0; i < n; i++) { const h = 0.04 + R() * 0.12; const s = new THREE.Mesh(new THREE.BoxGeometry(ZW * 0.5, h, ZH * 0.5), [std(0xbfe0c8), std(0xbfe0c8), new THREE.MeshStandardMaterial({ map: zimTexSmall }), std(0xd8ecf0), std(0xbfe0c8), std(0xbfe0c8)]);
    s.position.set((R() - 0.5) * 0.9, 0.9 + h / 2, -0.15 - R() * 0.6); s.rotation.y = (R() - 0.5) * 0.8; s.castShadow = s.receiveShadow = true; g.add(s); }
  scene.add(g); return g; }
let zimTexSmall = null;
// 0: hook — the note spins up out of a pile of cash toward the camera, then a close-up on the huge number
function s_open({ makeStage }) {
  const scene = room(makeStage); if (!zimTexSmall) zimTexSmall = zimNote().material.map; stacks(scene);
  const N = zimNote(); scene.add(N); const c = cam(34); const TT = D(0), cut = Math.min(1.6, TT * 0.5);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0, cut)); N.position.set(0, lerp(1.05, 1.13, k), lerp(0.05, 0.25, k)); N.rotation.set(-0.15 * (1 - k), lerp(-2.6, -0.25, k), lerp(0.4, 0.05, k));
    if (t < cut) place(c, [0.02, 1.2, lerp(0.78, 0.9, k)], [0, 1.08, 0.1]);
    else { N.rotation.y = -0.25 + (t - cut) * 0.1; place(c, [-0.05, 1.12, lerp(1.3, 1.24, range(t, cut, TT))], [0.0, 1.08, 0.25], 0.03); }
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// collector wall: the note in a gold frame under a picture light
function wallSet(makeStage) { const scene = studio(makeStage, 0x2a1e16, 0x4a3426); scene.children.filter(o => o.isSpotLight).forEach(l => l.intensity = 2.5);
  const wl = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), std(0x2e5a4a, { roughness: 0.9 })); wl.position.set(0, 1.5, -0.03); wl.receiveShadow = true; scene.add(wl);
  const F = frame(); F.position.set(0, 1.2, 0); scene.add(F); const N = zimNote(); N.position.set(0, 1.2, 0.005); scene.add(N);
  const lamp = box(0.3, 0.03, 0.05, new THREE.MeshStandardMaterial({ color: 0xc89a3a, metalness: 0.8, roughness: 0.35 }), 0, 1.38, 0.08); scene.add(lamp);
  const pl = new THREE.PointLight(0xfff0d0, 0.25, 1.2, 1.5); pl.position.set(0, 1.42, 0.25); scene.add(pl);
  return { scene, F, N }; }
// 1: worth more as a souvenir than as money — the note hangs in a collector's frame (3 angles)
function s_souvenir({ makeStage }) {
  const { scene } = wallSet(makeStage); const c = cam(34); const TT = D(1);
  return { scene, camera: c, update(t) { const a = ang(t, TT, 3), u = loc(t, TT, 3);
    if (a === 0) place(c, [0, 1.15, lerp(1.5, 1.35, u)], [0, 1.08, 0]);
    else if (a === 1) place(c, [0.3, 1.2, lerp(0.95, 0.9, u)], [0, 1.15, 0], -0.04);
    else place(c, [-0.25, 1.15, lerp(0.92, 0.86, u)], [0.0, 1.15, 0], 0.04);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 2: printed in 2009 when prices doubled about every day — a loaf on a shop counter, the price tag doubles again and again (3 angles)
const PRICES = ['Z$1', 'Z$2', 'Z$4', 'Z$8', 'Z$16', 'Z$32', 'Z$64', 'Z$128', 'Z$256', 'Z$512', 'Z$1,024'];
function s_double({ makeStage }) {
  const scene = room(makeStage, 0x2a2418, 0x5a4a30); const L = loaf(); L.position.set(0, 0.9, 0); scene.add(L);
  const P = tagPlates(PRICES, 0.2, 0.07); P.forEach(p => { p.position.set(0, 1.08, 0.04); scene.add(p); });
  const c = cam(34); const TT = D(2);
  return { scene, camera: c, update(t) { const i = Math.min(PRICES.length - 1, Math.floor(t / (TT / PRICES.length))); P.forEach((p, j) => p.visible = j === i);
    const pop = 1 + 0.25 * Math.max(0, 1 - ((t % (TT / PRICES.length)) / 0.12)); P[i].scale.setScalar(pop);
    const a = ang(t, TT, 3), u = loc(t, TT, 3); L.rotation.y = Math.sin(t * 0.8) * 0.25;
    if (a === 0) place(c, [0, 1.12, lerp(0.85, 0.78, u)], [0, 1.0, 0]);
    else if (a === 1) place(c, [0.3, 1.08, lerp(0.7, 0.65, u)], [0, 1.0, 0], -0.04);
    else place(c, [-0.25, 1.15, lerp(0.85, 0.8, u)], [0, 1.02, 0], 0.04);
    return { bloom: 0.3, exposure: 1.1 };
  } };
}
// 3: on its first day it was worth about $30 — the note on top, "=", three $10 bills fan out under it (3 angles)
function s_thirty({ makeStage }) {
  const scene = studio(makeStage, 0x10202a, 0x22445a); const N = zimNote(); N.scale.setScalar(0.75); N.position.set(0, 1.25, 0); scene.add(N);
  const eq = textPlate('=', 0.06, 0.06, '#ffd21a', null); eq.position.set(-0.05, 1.172, 0.01); scene.add(eq);
  const T = [0, 1, 2].map(() => { const b = usTen(); b.scale.setScalar(0.8); scene.add(b); return b; });
  const ok = textPlate('$30', 0.1, 0.05, '#1a1a1a', '#ffd21a'); ok.position.set(0.04, 1.172, 0.02); scene.add(ok);
  const c = cam(34); const TT = D(3), tw = Wd('thirty', 'l4', B(3) + TT * 0.6) - B(3);
  return { scene, camera: c, update(t) { N.rotation.y = Math.sin(t * 1.2) * 0.1;
    T.forEach((b, i) => { const k = easeOut(range(t, 0.2 + i * 0.25, 0.6 + i * 0.25)); b.position.set(lerp(0, (i - 1) * 0.04, k), lerp(1.35, 1.115 - i * 0.01, k), 0.01 + i * 0.004); b.rotation.set(0, 0, lerp(1.5, (i - 1) * 0.12, k)); b.visible = t > 0.2 + i * 0.25; });
    stamp(ok, t, tw); const a = ang(t, TT, 3), u = loc(t, TT, 3);
    if (a === 0) place(c, [0, 1.16, lerp(1.05, 0.98, u)], [0, 1.15, 0]);
    else if (a === 1) place(c, [0.25, 1.16, lerp(0.95, 0.9, u)], [0, 1.15, 0], -0.04);
    else place(c, [-0.22, 1.17, lerp(0.95, 0.9, u)], [0, 1.16, 0], 0.03);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 4: weeks later twelve zeros were cut off, and in April the country dropped its dollar — digits fly off, then a red X on the note
function s_zeros({ makeStage }) {
  const scene = studio(makeStage, 0x1a1424, 0x3a2a4a);
  const DIG = '100000000000000'.split(''); const P = DIG.map((d, i) => { const p = textPlate(d, 0.04, 0.06, '#1e4e5a', '#d8ecf0'); scene.add(p); return p; });
  const N = zimNote(); N.position.set(0, 1.05, -0.02); scene.add(N); const X = bigStamp('DROPPED', '#e8262a'); X.renderOrder = 999; X.scale.setScalar(0.32); scene.add(X);
  const c = cam(34); const TT = D(4), tz = Wd('twelve', 'l5', B(4) + 1.0) - B(4), tA = Wd('april', 'l5', B(4) + TT * 0.7) - B(4), cut = clamp(tA - 0.4, 1.8, TT - 0.8);
  return { scene, camera: c, update(t) {
    P.forEach((p, i) => { const row = i < 3 ? 0 : 1, x = (i < 3 ? (i - 1) : ((i - 3) % 6 - 2.5)) * 0.045, y = i < 3 ? 1.29 : (i < 9 ? 1.22 : 1.15);
      const f = i < 3 ? 0 : easeIn(range(t, tz + (i - 3) * 0.06, tz + (i - 3) * 0.06 + 0.35)); p.position.set(x + f * (x > 0 ? 0.6 : -0.6), y + f * 0.3, f * 0.3); p.rotation.z = f * 3; p.visible = f < 0.99;
      if (i < 3) p.position.set((i - 1) * 0.045 * (1 + range(t, tz + 0.8, tz + 1.1) * 0.6), lerp(1.3, 1.22, range(t, tz + 0.8, tz + 1.1)), 0); p.scale.setScalar(i < 3 ? 1 + range(t, tz + 0.8, tz + 1.1) * 0.6 : 1); if (t > cut) p.visible = false; });
    N.visible = t > cut; X.position.set(0, 1.05, 0.03); stamp(X, t, tA, 0.32); X.rotation.z = -0.15;
    if (t < cut) place(c, [0, 1.18, lerp(1.05, 0.98, t / cut)], [0, 1.17, 0]);
    else place(c, [0.08, 1.02, lerp(0.85, 0.8, range(t, cut, TT))], [0, 1.0, 0], -0.03);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 5: when old notes were bought back in 2015, this one was worth 40 cents — slid across a bank counter, four coins come back
function s_forty({ makeStage }) {
  const scene = studio(makeStage, 0x0e1622, 0x1a2a3a);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), std(0x6a4a30, { roughness: 0.5 })); top.rotation.x = -Math.PI / 2; top.position.y = 0.9; top.receiveShadow = true; scene.add(top);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.5), new THREE.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.1, depthWrite: false })); glass.position.set(0, 1.18, -0.2); scene.add(glass);
  const sign = textPlate('BANK', 0.2, 0.06, '#fff', '#1d4fc8'); sign.position.set(0, 1.47, -0.21); scene.add(sign);
  const N = zimNote(); N.rotation.x = -Math.PI / 2; scene.add(N); const C = [0, 1, 2, 3].map(() => { const k = coin(0.022); scene.add(k); return k; });
  const pl = textPlate('40¢', 0.12, 0.06, '#1a1a1a', '#ffd21a'); scene.add(pl);
  const c = cam(34); const TT = D(5), tf = Wd('forty', 'l6', B(5) + TT * 0.75) - B(5);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.1, 1.2)); N.position.set(0, 0.902, lerp(0.15, -0.35, k));
    C.forEach((m, i) => { const f = easeOut(range(t, tf - 0.6 + i * 0.12, tf - 0.2 + i * 0.12)); m.visible = t > tf - 0.6 + i * 0.12; m.position.set(-0.06 + i * 0.04, 0.905 + (1 - f) * 0.05, lerp(-0.4, -0.12, f)); });
    pl.position.set(0, 1.0, -0.32); stamp(pl, t, tf); const a = ang(t, TT, 3), u = loc(t, TT, 3); pl.lookAt(c.position);
    if (a === 0) place(c, [0.1, 1.4, lerp(0.95, 0.9, u)], [0, 0.95, -0.15]);
    else if (a === 1) place(c, [0.28, 1.25, lerp(0.65, 0.6, u)], [0, 0.95, -0.25], -0.03);
    else place(c, [0, 1.18, lerp(0.58, 0.54, u)], [0, 0.94, -0.2]);
    pl.lookAt(c.position);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 6: now collectors pay far more... just to hold this — back in the frame, sparkle, camera pushes into the note (= the opening close-up)
function s_loop({ makeStage }) {
  const { scene } = wallSet(makeStage); const c = cam(34); const TT = D(6);
  const Du = dust(80, 6, [0.6, 0.5, 0.3]); Du.position.set(0, 0.95, 0.1); scene.add(Du);
  return { scene, camera: c, update(t) { const k = easeInOut(range(t, 0, TT)); Du.tick?.(t);
    if (t < TT * 0.4) place(c, [0.4, 1.2, lerp(1.3, 1.15, t / (TT * 0.4))], [0, 1.15, 0], -0.03);
    else { const u = easeIn(range(t, TT * 0.4, TT)); place(c, [lerp(-0.2, 0.0, u), 1.2, lerp(1.0, 0.82, u)], [0, 1.2, 0]); }
    return { bloom: 0.35, exposure: 1.1 };
  } };
}

const BUILD = [s_open, s_souvenir, s_double, s_thirty, s_zeros, s_forty, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = {};
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
