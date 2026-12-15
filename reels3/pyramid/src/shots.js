// "Why Is There a Pyramid on the Dollar?" — AH MARKETS Short. Golden desert dawn: a 13-step pyramid rises out of a $1;
// Great Seal medallion flip; dusty archive; sepia 1934 office (real grandpa slides the book across the President's desk);
// printing press; step count, unfinished top + eye, MDCCLXXVI; real mom to camera (Kimodo motion).
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { seal, pyramid, desert, dollarBack, office, book, archive, dust, press, glow, textPlate } from './pyrprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const MOMCLIP = 'kimodo/explain';
await loadCast(['real_grandpa', 'real_mom'], [MOMCLIP]);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('seal', 'l2', B(1) + 1.0), B(2) - 0.05, 'THE GREAT SEAL', 64, 14],
  [Wd('nobody', 'l3', B(2) + 1.2), B(3) - 0.05, '150+ YEARS UNUSED', 56, 14],
  [B(3) + 0.1, B(4) - 0.05, '1934', 110, 64],
  [B(4) + 0.6, B(5) - 0.05, '1935', 110, 14],
  [Wd('state', 'l6', B(5) + 1.2), B(6) - 0.05, '13 STATES', 90, 14],
  [Wd('growing', 'l7', B(6) + 1.2), B(7) - 0.05, 'STILL GROWING', 70, 14],
  [Wd('seventeen', 'l8', B(7) + 1.4), B(8) - 0.05, '= 1776', 100, 66],
];
const GRANDPA = () => makeReal({ who: 'real_grandpa', height: 1.74, idle: [0.4, 0.3], iris: 0x4a5a6a });
const MOM = () => makeReal({ who: 'real_mom', height: 1.66, idle: [1.2, 0.3], iris: 0x5a3a20 });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3; const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.5) => { const l = new THREE.PointLight(0xfff0e0, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.3, h.y + 0.25, h.z + 0.9 * Math.cos(p.root.rotation.y)); }; };

function desertScene(makeStage) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-6, 4, -4], sun: 0.2 }); hideShadowFloor(scene); skyTo(scene, 0x3a6ab8, 0x9ab8e0, 0xffd8a0, 0xe0b878);
  desert(scene); return scene;
}

// ============ 0: hook — a pyramid rises out of a giant $1 lying in the sand ============
function s_hook({ makeStage }) {
  const scene = desertScene(makeStage);
  const b = dollarBack(); b.scale.setScalar(24); b.rotation.x = -Math.PI / 2; b.position.set(0, 0.02, 0.2); scene.add(b);
  const P = pyramid(1.3, 1.0); P.position.set(-1.0, 0, 0.2); scene.add(P);
  const D_ = dust(80, 2.5); D_.position.set(-1.0, 0, 0.2); scene.add(D_);
  const c = cam(40); const T = D(0);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0.15, 1.6)); P.set(k); P.cap.visible = t > 1.5; P.cap.scale.setScalar(Math.max(0.001, kf(t, [[1.5, 0], [1.7, 1.2], [1.85, 1]])));
    D_.tick(t); D_.visible = t > 0.2;
    const kk = easeInOut(t / T); place(c, [lerp(1.4, 0.9, kk), lerp(0.6, 1.0, kk), lerp(3.4, 3.0, kk)], [-0.9, 0.55, 0.2]);
    if (t > 0.15 && t < 1.6) addShake(c, t, 0.6, 1);
    return { bloom: 0.5, exposure: 0.9 };
  } };
}
// ============ 1: it's the back of America's Great Seal (medallion flips from eagle to pyramid) ============
function s_seal({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x1a0e04, 0x2a1808, 0x4a2a10, 0x1a0e04);
  const S = seal(0.35); S.position.set(0, 1.0, 0); scene.add(S);
  const key = new THREE.SpotLight(0xffe0a0, 10, 5, 0.5, 0.6); key.position.set(0.8, 2.2, 2); key.target.position.set(0, 1, 0); scene.add(key, key.target);
  const rim = new THREE.PointLight(0xff9040, 3, 3); rim.position.set(-1, 1.5, -1); scene.add(rim);
  const D_ = dust(60, 1.6, 5); D_.position.set(-0.8, 0.3, -0.3); scene.add(D_);
  const c = cam(34); const T = D(1);
  return { scene, camera: c, update(t) {
    D_.tick(t); const f = easeInOut(range(t, 0.6, 1.3)); S.rotation.set(0, Math.PI * f + Math.sin(t * 0.8) * 0.12, 0);
    const k = easeOut(t / T); place(c, [0.1, 1.05, lerp(2.0, 1.6, k)], [0, 1.0, 0]);
    return { bloom: 0.45, exposure: 0.85 };
  } };
}
// ============ 2: for 150+ years almost nobody used it (dusty archive shelf, seal leaning in the gap) ============
function s_archive({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); hideShadowFloor(scene); skyTo(scene, 0x10141c, 0x161c26, 0x1c2430, 0x10141c);
  archive(scene);
  const S = seal(0.18); S.position.set(0, 0.915 + 0.18, -0.52); S.rotation.set(-0.15, Math.PI, 0); scene.add(S);
  const D_ = dust(160, 1.6, 9); D_.position.set(-0.8, 0.3, -0.5); scene.add(D_);
  const web = new THREE.Mesh(new THREE.CircleGeometry(0.22, 12, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, wireframe: true })); web.position.set(-0.3, 1.38, -0.4); web.rotation.z = -Math.PI / 2; scene.add(web);
  const c = cam(34); const T = D(2);
  return { scene, camera: c, update(t) {
    D_.tick(t); const k = easeInOut(t / T); place(c, [lerp(0.35, 0.15, k), 1.15, lerp(1.6, 1.15, k)], [0, 1.08, -0.5]);
    return { bloom: 0.5, exposure: 0.95 };
  } };
}
// ============ 3: 1934, the book slides across the President's desk (sepia) ============
function s_office({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 5, 3], sun: 1.0 }); hideShadowFloor(scene); skyTo(scene, 0x3a2a18, 0x3a2a18, 0x3a2a18, 0x3a2a18);
  const O = office(scene);
  const g = GRANDPA(); g.root.position.set(-0.25, 0, 0.75); g.root.rotation.y = Math.PI - 0.25; scene.add(g.root);
  const Bk = book(); scene.add(Bk);
  const key = faceKey(scene, g, 1.6);
  const c = cam(34); const T = D(3);
  return { scene, camera: c, update(t) {
    g.tick(t); g.setPose({ ...RELAX, neck: [-0.35, 0, 0], chest: [-0.2 + breathe(t), 0, 0] }); key();
    live(g, { smile: kf(t, [[0, 0.2], [2.5, 0.3], [2.9, 0.8]]), brow: 0.6, look: t < 2.6 ? [0, -0.5] : [0, 0] }, t, 4);
    const h = g.headPos(); const k = easeInOut(range(t, 0.2, 1.4)); Bk.position.set(h.x + 0.05, O.deskY + 0.012, h.z - lerp(0.35, 0.6, k)); Bk.rotation.set(-Math.PI / 2, 0, Math.PI + lerp(0.4, 0, k)); const kk = easeOut(t / T);
    if (t < 2.4) { const bp = Bk.position; place(c, [bp.x + 0.02, bp.y + lerp(1.15, 1.0, kk), bp.z - 0.35], [bp.x, bp.y, bp.z]); return { bloom: 0.1, exposure: 0.5, grade: 'sepia' }; }
    else place(c, [h.x + 0.12, h.y - 0.05, h.z - lerp(0.95, 0.85, kk)], [h.x, h.y - 0.1, h.z]);
    return { bloom: 0.35, exposure: 0.95, grade: 'sepia' };
  } };
}
// ============ 4: a year later it was on the dollar (press stamps, $1 back slides out) ============
function s_press({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x0e2a18, 0x16402a, 0x1e5a3a, 0x0e2a18);
  const notes = []; for (let i = 0; i < 7; i++) { const b = dollarBack(); b.scale.setScalar(2.2); scene.add(b); notes.push(b); }
  const key = new THREE.SpotLight(0xfff4d8, 10, 5, 0.6, 0.5); key.position.set(0.5, 1.5, 1.5); key.target.position.set(0, 0.9, 0); scene.add(key, key.target);
  const gl = glow(0xfff0b0, 0.6); gl.position.set(0, 0.95, -0.15); scene.add(gl);
  const c = cam(34); const T = D(4);
  return { scene, camera: c, update(t) {
    notes.forEach((b, i) => { const u = easeOut(range(t, 0.05 + i * 0.08, 0.6 + i * 0.08)); const a = (i - 3) * 0.16 * u; b.position.set(Math.sin(a) * 0.12, 0.9 + (1 - u) * -0.6 + Math.cos(a) * 0.02, -0.01 * i); b.rotation.set(0, (1 - u) * 2.5, a + Math.PI / 2 * 0 + (1 - u) * 0.8); b.bend(0, 0.3 * (1 - u), t); });
    const k = easeOut(t / T); place(c, [-0.07, 0.95, lerp(0.95, 0.8, k)], [-0.06, 0.93, 0]);
    return { bloom: 0.4, exposure: 0.95 };
  } };
}
// ============ 5: thirteen steps light up one by one ============
function s_steps({ makeStage }) {
  const scene = desertScene(makeStage);
  const P = pyramid(2.0, 1.5); P.set(1); scene.add(P);
  const ctr = []; for (let i = 1; i <= 13; i++) { const tp = textPlate(String(i), 0.14, 0.1, '#3a2410', '#ffd060'); tp.visible = false; scene.add(tp); ctr.push(tp); }
  const c = cam(38); const T = D(5); const t0 = 0.1, t1 = Math.min(T - 0.4, 1.9);
  return { scene, camera: c, update(t) {
    const n = Math.floor(clamp((t - t0) / (t1 - t0)) * 13 + 0.001); P.light(n, 1.4);
    ctr.forEach((tp, i) => { tp.visible = i === n - 1; const w = 2.0 * (1 - i / 16); tp.position.set(w / 2 + 0.1, 1.5 / 13 * (i + 0.5), w / 2 + 0.05); });
    const k = easeInOut(t / T); place(c, [lerp(2.6, 2.2, k), lerp(0.4, 1.4, k), lerp(3.6, 3.2, k)], [0, lerp(0.3, 1.1, k), 0]);
    return { bloom: 0.55, exposure: 0.9 };
  } };
}
// ============ 6: unfinished, the country was still growing (top of the pyramid, floating eye capstone) ============
function s_top({ makeStage }) {
  const scene = desertScene(makeStage);
  const P = pyramid(2.0, 1.5); P.set(1); scene.add(P);
  const blocks = []; for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.1, 0.16), P.steps[12].material); b.castShadow = true; scene.add(b); blocks.push(b); }
  const c = cam(36); const T = D(6);
  return { scene, camera: c, update(t) {
    P.cap.position.y = P.top + 0.27 + Math.sin(t * 2) * 0.03; P.cap.rotation.y = Math.sin(t * 0.7) * 0.2; P.halo.scale.setScalar(1.8 * (1 + Math.sin(t * 3) * 0.08));
    blocks.forEach((b, i) => { const u = easeOut(range(t, 0.3 + i * 0.3, 0.8 + i * 0.3)); b.position.set(-0.25 + i * 0.17, P.top + 0.05 + (1 - u) * 0.8, 0.2); b.rotation.y = (1 - u) * 2; b.visible = t > 0.3 + i * 0.3; });
    const k = easeInOut(t / T); place(c, [lerp(1.6, 1.1, k), lerp(2.2, 2.0, k), lerp(2.2, 1.8, k)], [0, P.top + 0.15, 0]);
    return { bloom: 0.7, exposure: 0.9 };
  } };
}
// ============ 7: at the bottom — MDCCLXXVI ============
function s_roman({ makeStage }) {
  const scene = desertScene(makeStage);
  const P = pyramid(2.0, 1.5); P.set(1); scene.add(P);
  const gl = glow(0xffd070, 0.25); gl.position.set(0, 0.06, 1.02); scene.add(gl);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    gl.material.opacity = easeOut(range(t, 0.5, 1.0)) * 0.35;
    const k = easeOut(t / T); place(c, [lerp(0.3, 0.0, k), lerp(0.3, 0.2, k), lerp(3.6, 3.1, k)], [0, 0.12, 1.0]);
    return { bloom: 0.55, exposure: 0.9 };
  } };
}
// ============ 8: grab a dollar and look (mom to camera, bright kitchen) ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0xe8f0e0, 0xe8f0e0, 0xe8f0e0, 0xc8b898);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xc8b898, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), std(0xcfe0d0)); wall.position.set(0, 2.5, -1.6); scene.add(wall);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.7, 0.35), std(0xffffff, { roughness: 0.4 })); cab.position.set(0.2, 1.9, -1.4); scene.add(cab);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.0), new THREE.MeshBasicMaterial({ color: 0xe8f6ff, toneMapped: false })); win.position.set(-0.9, 1.6, -1.58); scene.add(win);
  const m = MOM(); m.root.position.set(0.05, 0, -0.1); scene.add(m.root);
  const key = faceKey(scene, m, 1.8);
  const c = cam(32); const T = D(8);
  return { scene, camera: c, update(t) {
    m.tick(t); m.setPose({ ...RELAX, clip: MOMCLIP, from: 1.0, speed: 0.8 }); key();
    live(m, { smile: kf(t, [[0, 0.5], [1.2, 0.6], [1.8, 0.95]]), brow: kf(t, [[0, 0.3], [0.8, 1.0], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = m.headPos(), k = easeOut(t / T); place(c, [h.x + 0.06, h.y - 0.15, h.z + lerp(1.25, 1.05, k)], [h.x, h.y - 0.22, h.z]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}

export const CUTF_ = 0;
const BUILD = [s_hook, s_seal, s_archive, s_office, s_press, s_steps, s_top, s_roman, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = { 1: [0.5], 2: [0.5], 3: [2.4 / D(3)], 7: [0.5] };
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
