// Template-mode shots: every beat (one voice line) is one of a few reusable scene templates, filled from src/spec.js
// (written by tools/tpl_build.py from tpl/<channel>/<reel>.json). Objects come from src/kit.js.
// scenes: hero (one object, turntable + tag), pair (A vs/= B), stamp (object + big stamp word), count (N copies + number),
//         swap (A turns into B on a word), zoom (macro push into the object).
import * as THREE from 'three';
import { obj } from './kit.js';
import { textPlate } from './k/zim/shredprops.js';
import { bigStamp } from './k/zim/noteprops.js';
import { dust } from './k/zim/twoprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { SPEC } from './spec.js';

await document.fonts.load('900 40px Lab');
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const LOOKS = {
  sunny: { top: 0xf0a020, mid: 0xffc84a, table: 0xd98a1a, wall: 0xf2b23a, key: 0xfff2dc },
  mint: { top: 0x1f9a78, mid: 0x5fd0aa, table: 0x2a8a6e, wall: 0x48b892, key: 0xf4fff8 },
  candy: { top: 0xd83a7a, mid: 0xff7fb0, table: 0xc0306a, wall: 0xf06a9e, key: 0xfff0f6 },
  ocean: { top: 0x1450b0, mid: 0x3f8ae8, table: 0x1d5cc0, wall: 0x2f74d8, key: 0xf0f6ff },
  night: { top: 0x0c1430, mid: 0x24366e, table: 0x2a3770, wall: 0x1e2c62, key: 0xdfe8ff },
  ember: { top: 0xb0300e, mid: 0xf07032, table: 0xa8381a, wall: 0xe0602a, key: 0xfff0e0 },
  grape: { top: 0x4a22a8, mid: 0x8a62e8, table: 0x4c2aa0, wall: 0x7450d8, key: 0xf6f0ff },
  lime: { top: 0x4a8a1a, mid: 0x8ac83a, table: 0x4f8f22, wall: 0x78b832, key: 0xfbfff0 },
  steel: { top: 0x2e3a4c, mid: 0x6a7a90, table: 0x4a586c, wall: 0x5c6a80, key: 0xffffff },
  pitch: { top: 0x146a2a, mid: 0x4fb05a, table: 0x22803a, wall: 0x3a9a4c, key: 0xffffff },
};
const LOOK = LOOKS[SPEC.look] || LOOKS.sunny;
const W = (w, i) => { if (!w) return null; const k = String(w).toLowerCase().replace(/[^a-z0-9$£%]/g, '') + '@l' + (i + 1); return WORD[k] != null ? WORD[k] - B(i) : null; };
const fit = (s, n) => Math.round(Math.min(n, 600 / (Math.max(6, s.length) * 0.68)));
export const LABELS = SPEC.beats.map((b, i) => b.label ? [i === 0 ? -0.3 : B(i) + 0.05, BEATS[i][1] - 0.05, b.label.toUpperCase(), fit(b.label, i === 0 ? 74 : 66), 11] : null).filter(Boolean);

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.75, ...o });
function stage(makeStage) {
  const scene = makeStage({ shadowSize: 1.5 }); const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false;
  const u = scene.userData.sky.material.uniforms; u.top.value.set(LOOK.top); u.mid.value.set(LOOK.mid); u.horizon.value.set(LOOK.mid); u.floorC.value.set(LOOK.table);
  const tb = new THREE.Mesh(new THREE.CircleGeometry(3, 64), std(LOOK.table, { roughness: 0.5 })); tb.rotation.x = -Math.PI / 2; tb.receiveShadow = true; scene.add(tb);
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.2, 4, 64, 1, true, Math.PI * 0.6, Math.PI * 0.8), std(LOOK.wall, { side: THREE.BackSide, roughness: 0.95 })); wall.position.y = 2; scene.add(wall);
  const key = new THREE.SpotLight(LOOK.key, 7, 6, 0.55, 0.6); key.position.set(0.6, 1.6, 1.4); key.target.position.set(0, 0.1, 0); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); scene.add(key, key.target);
  scene.add(new THREE.HemisphereLight(0xffffff, LOOK.table, 0.6));
  const du = dust(70, 3, [1.2, 0.8, 0.8]); du.position.y = 0.05; scene.add(du); scene.userData.du = du;
  return scene;
}
// camera that keeps the subject in the top ~60% of the portrait frame (captions live at 66%)
function camera() { const c = cam(32); c.setViewOffset(720, 1280, 0, 150, 720, 1280); return c; }
const dist = (w, h) => Math.max(w * 3.7, h * 3.0, 0.25);
const ang = (t, TT, n) => Math.min(n - 1, Math.floor(t / (TT / n)));
const loc = (t, TT, n) => (t % (TT / n)) / (TT / n);
const nAng = TT => TT > 2.6 ? 3 : TT > 1.5 ? 2 : 1;
// three camera angles around a point; u = progress inside the angle (slow push)
function orbit(c, t, TT, ctr, w, h, seed, hook = false) {
  const n = nAng(TT), a = (ang(t, TT, n) + seed) % 3, u = easeInOut(loc(t, TT, n)), d = dist(w, h);
  const A = [[0.0, 0.32, 1.0], [0.5, 0.2, 0.85], [-0.45, 0.42, 0.9]][a];
  const sw = hook ? (1 - easeOut(range(t, 0, 0.7))) : 0;   // hook: fast swing-in from frame 1
  const s = shake(t, 0.6, seed);
  place(c, [ctr[0] + (A[0] + sw * 1.4) * d + s[0], ctr[1] + (A[1] + sw * 0.5) * d * 0.6 + s[1], ctr[2] + A[2] * d * lerp(1.06, 0.92, u) * (1 + sw * 0.6)], ctr, a === 1 ? -0.03 : a === 2 ? 0.03 : 0);
}
const enter = (o, t, k0 = 0) => { const k = easeOut(range(t, k0, k0 + 0.35)); o.scale.setScalar(Math.max(0.001, lerp(0.2, 1, k) * (1 + 0.12 * Math.sin(range(t, k0, k0 + 0.5) * Math.PI)))); o.rotation.y = lerp(-2.2, 0, k); o.visible = t >= k0; };
const stampIn = (m, t, t0, s = 1) => { m.visible = t > t0; m.scale.setScalar(Math.max(0.001, kf(t, [[t0, 2.2 * s], [t0 + 0.12, 0.92 * s], [t0 + 0.22, s]]))); };
const tagPlate = s => textPlate(s, Math.max(0.12, 0.035 * s.length + 0.05), 0.075, '#111', '#ffe11a');

// preload every object (kit builders can be async)
const SZ = 0.3;
const PRE = await Promise.all(SPEC.beats.map(async b => {
  const r = { a: await obj(b.a || 'box:' + (b.label || '?'), b.scene === 'pair' ? SZ * 0.6 : SZ) };
  if (b.b) r.b = await obj(b.b, b.scene === 'pair' ? SZ * 0.6 : SZ);
  return r;
}));

function s_hero(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), O = PRE[i].a; scene.add(O); const c = camera(), TT = D(i), h = O.userData.h;
  const tg = b.tag ? tagPlate(b.tag) : null; if (tg) scene.add(tg); const tw = W(b.word, i) ?? TT * 0.55;
  return { scene, camera: c, update(t) { enter(O, t, i === 0 ? -0.2 : 0); O.rotation.y += Math.sin(t * 0.9) * 0.45; scene.userData.du.tick(t);
    orbit(c, t, TT, [0, h * 0.5, 0], O.userData.w, h, i, i === 0);
    if (tg) { tg.position.set(0, h + 0.07, 0.05); tg.lookAt(c.position); stampIn(tg, t, tw); }
    return { bloom: 0.3, exposure: 1.0 }; } };
}
function s_pair(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), A = PRE[i].a, Bo = PRE[i].b || PRE[i].a.clone(); scene.add(A, Bo); const c = camera(), TT = D(i);
  const op = textPlate(b.op || 'VS', 0.11, 0.08, '#111', '#ffe11a'); scene.add(op); const h = Math.max(A.userData.h, Bo.userData.h);
  return { scene, camera: c, update(t) { const g = 0.11; A.position.set(-g, 0, 0.03); Bo.position.set(g, 0, -0.03); enter(A, t, 0); enter(Bo, t, 0.25); A.rotation.y += Math.sin(t) * 0.3 + 0.3; Bo.rotation.y += Math.sin(t + 1) * 0.3 - 0.3;
    op.position.set(0, h * 0.55, 0.06); stampIn(op, t, 0.45); if (ang(t, TT, nAng(TT)) > 0) op.visible = false; scene.userData.du.tick(t);
    const n = nAng(TT), a = ang(t, TT, n), u = easeInOut(loc(t, TT, n)), d = Math.max(1.6, h * 3.0);
    if (a === 0) place(c, [0, h * 0.5 + d * 0.2, d * lerp(1.0, 0.92, u)], [0, h * 0.45, 0]);
    else if (a === 1) place(c, [-0.1, h * 0.55 + 0.1, lerp(1.15, 1.05, u)], [-g * 0.6, h * 0.45, 0], -0.03);
    else place(c, [0.1, h * 0.55 + 0.1, lerp(1.15, 1.05, u)], [g * 0.6, h * 0.45, 0], 0.03);
    op.lookAt(c.position); return { bloom: 0.3, exposure: 1.0 }; } };
}
function s_stamp(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), O = PRE[i].a; scene.add(O); const c = camera(), TT = D(i), h = O.userData.h;
  const X = bigStamp((b.stamp || 'NO').toUpperCase(), b.color || '#e8262a'); X.renderOrder = 999; scene.add(X); const tw = W(b.word, i) ?? Math.min(TT * 0.5, 1.2);
  return { scene, camera: c, update(t) { enter(O, t, i === 0 ? -0.2 : 0); O.rotation.y += Math.sin(t * 0.9) * 0.4; scene.userData.du.tick(t);
    orbit(c, t, TT, [0, h * 0.5, 0], O.userData.w, h, i + 1, i === 0);
    if (t > tw && t < tw + 0.25) { const s = shake(t * 8, 6, i); c.position.x += s[0]; c.position.y += s[1]; }
    X.position.set(0, h * 0.55, 0.1); X.quaternion.copy(c.quaternion); X.rotateZ(-0.15); stampIn(X, t, tw, 0.42 * c.position.distanceTo(X.position));
    return { bloom: 0.3, exposure: 1.0 }; } };
}
function s_count(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), n = clamp(Math.round(b.n || 12), 2, 36); const src = PRE[i].a; const s = 0.42 / Math.ceil(Math.sqrt(n)) / Math.max(src.userData.w, 0.05);
  const C = Array.from({ length: n }, (_, k) => { const o = k ? src.clone() : src; o.userData = { ...src.userData }; scene.add(o); return o; });
  const cols = Math.ceil(Math.sqrt(n)), sp = 0.62 / cols; const num = b.tag || String(b.n); const P = tagPlate(num); scene.add(P);
  const c = camera(), TT = D(i), h = src.userData.h * s;
  return { scene, camera: c, update(t) { scene.userData.du.tick(t);
    C.forEach((o, k) => { const r = Math.floor(k / cols), q = k % cols, t0 = Math.min(TT * 0.6, 0.05 + k * (TT * 0.55 / n)); const e = easeOut(range(t, t0, t0 + 0.2));
      o.visible = t >= t0; o.scale.setScalar(Math.max(0.001, s * e * (1 + 0.3 * Math.sin(range(t, t0, t0 + 0.3) * Math.PI)))); o.position.set((q - (cols - 1) / 2) * sp, 0, (r - (cols - 1) / 2) * sp * 0.9); o.rotation.y = k * 0.7 + t * 0.2; });
    const tw = W(b.word, i) ?? TT * 0.65; P.position.set(0, h + 0.12, 0.05); stampIn(P, t, tw, 1.3);
    const n2 = nAng(TT), a = ang(t, TT, n2), u = easeInOut(loc(t, TT, n2));
    if (a === 0) place(c, [0, 0.6, lerp(1.4, 1.28, u)], [0, 0.08, 0]); else if (a === 1) place(c, [0.55, 0.4, lerp(1.1, 1.0, u)], [0, 0.1, 0], -0.03); else place(c, [-0.45, 0.5, lerp(1.15, 1.05, u)], [0, 0.1, 0], 0.03);
    P.lookAt(c.position); return { bloom: 0.3, exposure: 1.0 }; } };
}
function s_swap(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), A = PRE[i].a, Bo = PRE[i].b || PRE[i].a; scene.add(A); if (Bo !== A) scene.add(Bo); const c = camera(), TT = D(i);
  const tw = W(b.word, i) ?? TT * 0.45, h = Math.max(A.userData.h, Bo.userData.h), fl = textPlate('', 0.01, 0.01);
  return { scene, camera: c, update(t) { scene.userData.du.tick(t);
    if (Bo !== A) { const k = easeIn(range(t, tw - 0.2, tw)); A.visible = t < tw; A.scale.setScalar(Math.max(0.001, 1 - k)); A.rotation.y = Math.sin(t) * 0.4 + k * 4; enter(Bo, t, tw); Bo.rotation.y += Math.sin(t * 0.9) * 0.4; }
    else { enter(A, t, 0); A.rotation.y += Math.sin(t * 0.9) * 0.4; }
    orbit(c, t, TT, [0, h * 0.5, 0], Math.max(A.userData.w, Bo.userData.w), h, i + 2);
    return { bloom: 0.3, exposure: 1.0, flash: t > tw && t < tw + 0.08 ? [255, 255, 255, 0.18] : null }; } };
}
function s_zoom(i, ms) {
  const b = SPEC.beats[i], scene = stage(ms), O = PRE[i].a; scene.add(O); const c = camera(), TT = D(i), h = O.userData.h, w = O.userData.w;
  const tg = b.tag ? tagPlate(b.tag) : null; if (tg) scene.add(tg); const tw = W(b.word, i) ?? TT * 0.6;
  return { scene, camera: c, update(t) { O.visible = true; O.scale.setScalar(1); O.rotation.y = Math.sin(t * 0.7) * 0.35; scene.userData.du.tick(t); const u = easeInOut(range(t, 0, TT)), d = dist(w, h);
    const n = nAng(TT), a = ang(t, TT, n);
    if (a < 2) place(c, [lerp(0.25, 0.08, u) * d, h * 0.5 + d * lerp(0.3, 0.08, u), d * lerp(1.05, 0.8, u)], [0, h * 0.5, 0]);
    else place(c, [-0.25 * d, h * 0.6 + 0.04, d * lerp(0.9, 0.8, loc(t, TT, n))], [0, h * 0.5, 0], 0.03);
    if (tg) { tg.position.set(0, h * 0.3, 0.09); tg.lookAt(c.position); stampIn(tg, t, tw, 0.8); }
    return { bloom: 0.3, exposure: 1.0, dof: { focus: Math.max(0.2, d * lerp(1.0, 0.45, u)), aperture: 0.0015, maxblur: 0.006 } }; } };
}
const T = { hero: s_hero, pair: s_pair, stamp: s_stamp, count: s_count, swap: s_swap, zoom: s_zoom };
// universal hook (reelcheck WEAK HOOK): whatever the first scene is, the camera whips in around the subject during the first 0.8 s
function hooked(sh) { const up = sh.update.bind(sh), T0 = new THREE.Vector3(0, 0.13, 0), v = new THREE.Vector3();
  sh.update = (t, g) => { const r = up(t, g), k = easeOut(range(t, 0, 0.8)); if (k < 1) { const c = sh.camera; v.copy(c.position).sub(T0);
    v.applyAxisAngle(new THREE.Vector3(0, 1, 0), (1 - k) * 1.5).multiplyScalar(1 + (1 - k) * 0.9); v.y += (1 - k) * 0.25; c.position.copy(T0).add(v); c.lookAt(T0); } return r; }; return sh; }
export const SHOTS = SPEC.beats.map((b, i) => ({ start: B(i), end: B(i) + D(i), build: ({ makeStage }) => { const sh = (T[b.scene] || s_hero)(i, makeStage); return i === 0 ? hooked(sh) : sh; },
  cuts: nAng(D(i)) === 3 ? [D(i) / 3, D(i) * 2 / 3] : nAng(D(i)) === 2 ? [D(i) / 2] : [] }));
