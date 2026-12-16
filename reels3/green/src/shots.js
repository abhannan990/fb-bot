// "Why Is American Money Green?" — AH MARKETS Short. Colour carousel hook, 1861 lantern print shop, counterfeiter (real dad,
// Kimodo 'sneak'/'look_corner') with a bellows camera, black-and-white viewfinder, gray fake vs green real, scrub test,
// 1929 shrink, green ink vat with CHEAP / TOUGH / TRUSTED, real teen asks viewers (Kimodo 'ch_ask').
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { note, noteTex, NOTE_W, NOTE_H, SMALL_W, shop, bellows, viewfinder, bigX, brush, bubbles, vat, glow, textPlate, canvasTex } from './greenprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

const SNEAK = 'kimodo/sneak', ASK = 'kimodo/ch_ask', LOOK = 'kimodo/look_corner';
await document.fonts.load('900 40px Lab');
await loadCast(['real_dad', 'real_teen'], [SNEAK, ASK, LOOK]);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
const GREEN = '#2f7a46', BLUE = '#2a5ac8', RED = '#c8302a', GRAY = '#6a6a6a';
export const LABELS = [
  [Wd('green', 'l1', 1.2), B(1) - 0.05, 'WHY GREEN?', 78, 14],
  [B(1) + 0.3, B(2) - 0.05, '1861', 120, 14],
  [Wd('greenbacks', 'l3', B(2) + 1.3), B(3) - 0.05, 'GREENBACKS', 70, 14],
  [Wd('white', 'l5', B(4) + 1.2), B(5) - 0.05, 'NO COLOR', 84, 14],
  [Wd('gray', 'l6', B(5) + 1.0), B(6) - 0.05, 'FAKE = GRAY', 76, 14],
  [B(7) + 0.3, B(8) - 0.05, '1929', 120, 14],
];
const DAD = () => makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a });
const TEEN = () => { const p = makeReal({ who: 'real_teen', height: 1.72, idle: [0.9, 0.3], iris: 0x3a2a1a });
  p.meshes.forEach(m => { if (m.material && /suit/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0x5ab87a); } }); return p; };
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
function shopScene(makeStage) { const scene = makeStage({ shadowSize: 2, sunDir: [-2, 5, 2], sun: 0.1 }); hideShadowFloor(scene); skyTo(scene, 0x0a0604, 0x140c06, 0x1a1008, 0x0a0604); const S = shop(scene); return { scene, S }; }

// 0: blue? red? green! three notes, two drop away
function s_hook({ makeStage }) {
  const scene = studio(makeStage, 0x10101a, 0x1a1a2a);
  const N = [note(BLUE, '1861'), note(RED, '1861'), note(GREEN, '1861')]; N.forEach(n => { n.scale.setScalar(1.6); scene.add(n); });
  const gl = glow(0x40ff90, 0.9); scene.add(gl);
  const c = cam(34); const T = D(0);
  return { scene, camera: c, update(t) {
    const dw = [Wd('blue', 'l1', 2.4), Wd('red', 'l1', 3.1)], drop = i => easeIn(range(t, dw[i] - 0.05, dw[i] + 0.3));
    N.forEach((n, i) => { const y = 1.0 + (1 - i) * 0.2; const d = i < 2 ? drop(i) : 0; n.position.set(i < 2 ? d * (i ? 0.7 : -0.7) : 0, y - d * 0.9 + Math.sin(t * 2 + i) * 0.01, 0); n.rotation.set(0, Math.sin(t * 1.5 + i) * 0.25, d * (i ? -1 : 1)); n.visible = d < 0.99; });
    const k = easeOut(range(t, Wd('green', 'l1', 1.3), Wd('green', 'l1', 1.3) + 0.5)) * 0.5 + easeOut(range(t, dw[1] + 0.05, dw[1] + 0.35)) * 0.5; N[2].position.y = lerp(0.8, 1.0, k); N[2].scale.setScalar(lerp(1.6, 2.3, k)); gl.position.set(0, N[2].position.y, -0.05); gl.material.opacity = k * 0.6;
    place(c, [0, 1.0, lerp(1.6, 1.4, easeOut(t / T))], [0, 1.0, 0]);
    return { bloom: 0.5, exposure: 1.0 };
  } };
}
// 1: 1861, Civil War — lantern print shop, a fresh stack of green notes
function s_1861({ makeStage }) {
  const { scene, S } = shopScene(makeStage);
  const R = rng(5); const N = []; for (let i = 0; i < 12; i++) { const n = note(GREEN, '1861'); n.rotation.set(-Math.PI / 2, 0, (R() - 0.5) * 0.3); n.position.set(-0.05 + (R() - 0.5) * 0.04, S.topY + 0.002 + i * 0.0015, 0.1 + (R() - 0.5) * 0.03); scene.add(n); N.push(n); }
  const top = note(GREEN, '1861'); scene.add(top);
  const c = cam(34); const T = D(1);
  return { scene, camera: c, update(t) {
    S.lan.tick(t); const k = easeOut(range(t, 0.2, 1.0)); top.position.set(-0.05, S.topY + 0.03 + (1 - k) * 0.25, 0.1); top.rotation.set(-Math.PI / 2 + (1 - k) * 0.6, 0, (1 - k) * 1.2);
    const kk = easeInOut(t / T), a = lerp(-0.4, -0.1, kk); place(c, [-0.05 + Math.sin(a) * 0.5, S.topY + 0.3, 0.1 + Math.cos(a) * 0.5], [-0.05, S.topY + 0.02, 0.1]);
    return { bloom: 0.4, exposure: 0.9, grade: 'sepia' };
  } };
}
// 2: greenbacks — notes flutter up, green glow
function s_greenbacks({ makeStage }) {
  const scene = studio(makeStage);
  const R = rng(8); const N = []; for (let i = 0; i < 30; i++) { const n = note(GREEN, '1861'); n.userData = { x: (R() - 0.5) * 1.2, z: (R() - 0.5) * 0.8 - 0.3, o: R(), s: 0.4 + R() * 0.4, r: R() * 6 }; scene.add(n); N.push(n); }
  const c = cam(36); const T = D(2);
  return { scene, camera: c, update(t) {
    N.forEach(n => { const u = n.userData, y = ((t * u.s + u.o) % 1.0) * 2.0; n.position.set(u.x + Math.sin(t * 2 + u.r) * 0.05, 0.1 + y, u.z); n.rotation.set(t * 1.5 + u.r, t + u.r, Math.sin(t * 3 + u.r) * 0.5); });
    place(c, [0, 1.0, lerp(1.7, 1.4, easeInOut(t / T))], [0, 1.05, 0]);
    return { bloom: 0.5, exposure: 1.0 };
  } };
}
// 3: crooks copied money with cameras — real dad sneaks up to a bellows camera in the dark shop
function s_crook({ makeStage }) {
  const { scene, S } = shopScene(makeStage);
  const d = DAD(); d.root.position.set(-0.35, 0, 0.75); d.root.rotation.y = Math.PI * 0.8; scene.add(d.root);
  const cm = bellows(); cm.position.set(0.17, 1.38, 0.62); cm.rotation.y = Math.PI; scene.add(cm);
  const n = note(GREEN, '1861'); n.rotation.x = -Math.PI / 2; n.position.set(0.25, S.topY + 0.002, 0.15); scene.add(n);
  const key = faceKey(scene, d, 1.8, 0xffc080);
  const c = cam(34); const T = D(3);
  return { scene, camera: c, update(t) {
    S.lan.tick(t); d.tick(t); d.setPose({ ...RELAX, clip: SNEAK, from: 0.6, speed: 0.8 }); key();
    live(d, { brow: -0.6, smile: 0.25, look: [0.4, -0.2] }, t, 3);
    const h = d.headPos(), k = easeOut(t / T); const mx = (h.x + 0.17) / 2; place(c, [mx + 0.45, h.y - 0.1, h.z - lerp(1.95, 1.75, k)], [mx, h.y - 0.25, h.z - 0.1]);
    return { bloom: 0.4, exposure: 0.95 };
  } };
}
// 4: old cameras only saw black and white — viewfinder POV, the note in gray
function s_bw({ makeStage }) {
  const { scene, S } = shopScene(makeStage);
  const n = note(GREEN, '1861'); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, S.topY + 0.002, 0.1); scene.add(n);
  const c = cam(30); const vf = viewfinder(); vf.renderOrder = 999; scene.add(vf);
  const T = D(4), flip = 0.55;
  return { scene, camera: c, update(t) {
    S.lan.tick(t); const k = easeOut(t / T); place(c, [0, S.topY + lerp(0.48, 0.4, k), 0.16], [0, S.topY, 0.1]);
    c.updateMatrixWorld(true); vf.visible = t > flip; vf.position.copy(c.position).add(c.getWorldDirection(V()).multiplyScalar(0.3)); vf.quaternion.copy(c.quaternion);
    const hh = 2 * 0.3 * Math.tan(THREE.MathUtils.degToRad(15)); vf.scale.set(hh * 0.5625 * 0.98, hh * 0.98, 1);
    return { bloom: 0.3, exposure: 1.1, grade: t > flip ? 'bw' : 'sepia' };
  } };
}
// 5: so the green turned dull gray on the fakes — real (green) vs fake (gray) side by side, red X
function s_fake({ makeStage }) {
  const { scene, S } = shopScene(makeStage);
  const real = note(GREEN, '1861'), fake = note(GRAY, '1861'); [real, fake].forEach((n, i) => { n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(i ? 0.048 : -0.048, S.topY + 0.002, 0.1); scene.add(n); });
  const X = bigX(0.09); scene.add(X); const ok = textPlate('REAL', 0.06, 0.022, '#fff', '#1d8a4a'); scene.add(ok);
  const c = cam(32); const T = D(5);
  return { scene, camera: c, update(t) {
    S.lan.tick(t); X.position.set(0.048, S.topY + 0.03, 0.1); X.scale.setScalar(Math.max(0.001, kf(t, [[0.6, 0], [0.8, 1.3], [0.95, 1]])));
    ok.position.set(-0.048, S.topY + 0.03, 0.1); ok.rotation.x = -Math.PI / 2; ok.scale.setScalar(Math.max(0.001, kf(t, [[0.2, 0], [0.4, 1.2], [0.55, 1]])));
    place(c, [0.0, S.topY + 0.56, 0.22], [0, S.topY, 0.11]); if (t > 0.6 && t < 0.8) addShake(c, t, 1.2, 5);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 6: you couldn't scrub the green off without wrecking the black ink — brush, bubbles, smearing black
function s_scrub({ makeStage }) {
  const { scene, S } = shopScene(makeStage);
  const stages = [0, 1, 2, 3].map(sm => { const n = note(GREEN, '1861', { smear: sm }); n.rotation.set(-Math.PI / 2, 0, Math.PI / 2); n.position.set(0, S.topY + 0.002, 0.1); n.visible = false; scene.add(n); return n; });
  const Br = brush();  scene.add(Br); const Bu = bubbles(30); Bu.rotation.y = Math.PI / 2; Bu.scale.setScalar(0.6); Bu.position.set(0, S.topY + 0.002, 0.1); scene.add(Bu);
  const c = cam(32); const T = D(6);
  return { scene, camera: c, update(t) {
    S.lan.tick(t); Bu.tick(t); const st = Math.min(3, Math.floor(clamp(t / (T * 0.8)) * 4)); stages.forEach((n, i) => n.visible = i === st);
    Br.position.set(0.02 + Math.cos(t * 7) * 0.012, S.topY + 0.004 + Math.abs(Math.sin(t * 12)) * 0.004, 0.1 + Math.sin(t * 12) * 0.05); Br.rotation.y = Math.PI / 2 + Math.sin(t * 12) * 0.1;
    const k = easeOut(t / T); place(c, [0.0, S.topY + lerp(0.44, 0.38, k), 0.2], [0, S.topY, 0.1]);
    return { bloom: 0.3, exposure: 1.05 };
  } };
}
// 7: 1929 — the big note shrinks to today's size, still green
function s_1929({ makeStage }) {
  const scene = studio(makeStage);
  const big = note(GREEN, '1928'); big.scale.setScalar(4); scene.add(big);
  const ghost = new THREE.Mesh(new THREE.PlaneGeometry(NOTE_W * 4, NOTE_H * 4), new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: false, transparent: true, opacity: 0.12 })); ghost.position.z = -0.01; scene.add(ghost);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.5, 1.3)); const s = lerp(3.4, 3.4 * SMALL_W / NOTE_W, k); big.scale.setScalar(s); big.position.set(0, 1.0, 0); big.rotation.set(Math.sin(t * 1.2) * 0.1, Math.sin(t * 0.9) * 0.1, Math.PI / 2);
    ghost.position.set(0, 1.0, -0.01); ghost.scale.setScalar(3.4 / 4); ghost.rotation.z = Math.PI / 2; ghost.visible = k > 0.05;
    place(c, [0, 1.0, 1.35], [0, 1.0, 0]); if (t > 1.25 && t < 1.4) addShake(c, t, 1.0, 7);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}
// 8: green ink was easy to get, tough, trusted — ink vat, three pop-up tags
function s_vat({ makeStage }) {
  const scene = studio(makeStage, 0x0c1410, 0x1a2a20);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x2a2e2a)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const Vt = vat(); scene.add(Vt); Vt.ink.material = new THREE.MeshBasicMaterial({ color: 0x0c6a2c, map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(140,255,170,0.5)'; g.lineWidth = 3; for (let r = 10; r < 128; r += 14) { g.beginPath(); g.arc(128, 128, r, 0, 4.5); g.stroke(); } }) }); 
  const tags = [['CHEAP', '#1d8a4a'], ['TOUGH', '#1d5aa8'], ['TRUSTED', '#a8841a']].map(([s, bg]) => { const p = textPlate(s, 0.3, 0.09, '#fff', bg); scene.add(p); return p; });
  const words = ['get@l9', 'tough@l9', 'strong@l9'].map((w, i) => Wd(w.split('@')[0], 'l9', B(8) + 0.4 + i * 0.7) - B(8));
  const c = cam(34); const T = D(8);
  return { scene, camera: c, update(t) {
    Vt.ink.material.color.setHSL(0.39, 0.8, 0.22 + Math.sin(t * 3) * 0.02); Vt.ink.rotation.z = t * 0.3;
    tags.forEach((p, i) => { p.position.set(0, 1.25 - i * 0.12, 0.3); p.scale.setScalar(0.8 * Math.max(0.001, kf(t, [[words[i], 0], [words[i] + 0.15, 1.2], [words[i] + 0.3, 1]]))); });
    const k = easeInOut(t / T); place(c, [lerp(0.1, -0.1, k), 1.5, lerp(2.3, 2.1, k)], [0, 0.8, 0]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}
// 9: what colour would you pick? (real teen to camera, Kimodo ask)
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0xe0ecf8, 0xe0ecf8, 0xe0ecf8, 0xb8c0c8);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xb8c0c8, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), std(0xd8e8f0)); wall.position.set(0, 2.5, -1.6); scene.add(wall);
  const sw = []; const cols = [0x2a5ac8, 0xc8302a, 0x8a3ac8, 0xf2b230, 0x2f9a56]; for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.42), std(cols[i])); p.position.set(-1.0 + i * 0.5, 1.9, -1.58); scene.add(p); sw.push(p); }
  const p = TEEN(); p.root.position.set(0.05, 0, -0.1); scene.add(p.root);
  const key = faceKey(scene, p, 1.8);
  const c = cam(32); const T = D(9);
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ ...RELAX, clip: ASK, from: 0.3, speed: 0.75 }); key();
    live(p, { smile: kf(t, [[0, 0.4], [1.2, 0.5], [1.8, 0.9]]), brow: kf(t, [[0, 0.3], [0.8, 1.0], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = p.headPos(), k = easeOut(t / T); place(c, [h.x + 0.06, h.y - 0.2, h.z + lerp(1.4, 1.2, k)], [h.x, h.y - 0.27, h.z]);
    return { bloom: 0.4, exposure: 1.0 };
  } };
}

const BUILD = [s_hook, s_1861, s_greenbacks, s_crook, s_bw, s_fake, s_scrub, s_1929, s_vat, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = {};
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
