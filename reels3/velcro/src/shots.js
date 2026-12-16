// "Velcro Was Copied From a Weed" — How It's Made (Factory Inside 3D). Real MakeHuman man moved ONLY by mocap
// (Kimodo typed clips / Quaternius). Look: sunny alpine green + teal-and-cream 1940s study + orange/blue factory + x-ray.
// Framing rule (16 Dec clarity audit): every subject sits in the TOP 60% of the frame (captions live at 66%) -> hi(c).
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { strip, burr, alps, study, calendar, loomLine, strapPair, std, glow, seed, textPlate } from './velcroprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place as place0, shake } from './anim.js';
const place = (c, pos, look, roll = 0) => { c.userData.look = look; place0(c, pos, look, roll); };
import { BEATS, CAPS, WORD } from './timing.js';

const WANT = {
  walk: ['quaternius/q_Walk_Loop'],
  burrs: ['kimodo/coin_look', 'quaternius/q_Idle_Loop'],
  scope: ['kimodo/aw_write', 'quaternius/q_Sitting_Idle_Loop'],
  rip: ['kimodo/vc_rip', 'kimodo/fb_squeeze', 'quaternius/q_Idle_Talking_Loop'],
};
await document.fonts.load('900 40px Lab');
await loadCast(['real_dad'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }
console.warn('velcro clips', JSON.stringify(CL));

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [-0.3, B(1) - 0.05, 'COPIED FROM A WEED?', 50, 12],
  [Wd('1941', 'l2', B(1) + 0.1), B(2) - 0.05, '1941', 110, 50],
  [Wd('burrs', 'l3', B(2) + 1.0), B(3) - 0.05, 'BURRS', 100, 52],
  [Wd('hooks', 'l5', B(4) + 0.3), B(5) - 0.05, 'TINY HOOKS!', 80, 12],
  [Wd('nylon', 'l7', B(6) + 0.8), B(7) - 0.05, 'NYLON LOOPS', 74, 12],
  [Wd('thousands', 'l8', B(7) + 0.6), B(8) - 0.05, 'GRAB!', 110, 12],
  [Wd('weed', 'l10', B(9) + 2.0), DURATION + 1, 'FROM A WEED', 76, 12],
];

const DAD = () => makeReal({ who: 'real_dad', height: 1.78, idle: [0.3, 0.35], iris: 0x3a2a1a });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, sd = 1) {
  const R = s => Math.sin(t * (1.3 + s) + sd * 7.1) * Math.sin(t * (0.7 + s * 0.4) + sd);
  const dart = Math.floor(t * 1.4 + sd) % 3, lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + sd * 0.37) % 2.9, [2.5])) });
}
// subject in the top 60%: shift the picture up 12% so whatever the camera looks at lands at ~38% height
const hi = (c, px = 150) => { c.setViewOffset(720, 1280, 0, px, 720, 1280); return c; };
const PL = (c, pos, look, f = 1) => { const L = V(...look), P = V(...pos).sub(L).multiplyScalar(f).add(L); place(c, [P.x, P.y, P.z], look); };
const addShake = (c, t, amp, sd = 0) => { const s = shake(t, amp, sd); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.0, col = 0xfff0e0) => { const l = new THREE.PointLight(col, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.35, h.y + 0.2, h.z + 0.8); }; };
const floorPlane = (scene, col) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(col, { roughness: 0.6 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; };
function alpStage(makeStage) { const scene = makeStage({ shadowSize: 4, sunDir: [3, 6, 4], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, 0x3f86d8, 0x8cc0ec, 0xdcecf8, 0x5f9a3a); alps(scene); return scene; }
function studyStage(makeStage) { const scene = makeStage({ shadowSize: 3, sunDir: [-2, 5, 4], sun: 1.4 }); hideShadowFloor(scene); skyTo(scene, 0x2a3a36, 0x3e5a52, 0x4a6a60, 0x3a2a1c); scene.environmentIntensity = 0.6; const st = study(scene); return { scene, st }; }
function xrayStage(makeStage) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x020814, 0x041228, 0x08204a, 0x020814); scene.environmentIntensity = 0.25; return scene; }
const xMat = (c, e) => new THREE.MeshStandardMaterial({ color: c, emissive: e, emissiveIntensity: 0.9, roughness: 0.4, transparent: true, opacity: 0.85 });

// a hooks strip (face down) over a loops strip; press k 0..1 (1 = locked), peel k 0..1 (top strip hinges up from x=-W/2)
function pair(scene, w, d, n, h, hookCol, loopCol, o = {}) {
  seed(o.seed || 3);
  const lo = strip('loop', w, d, n, h, loopCol, o.loop || {}); scene.add(lo);
  const hk = strip('hook', w, d, n, h, hookCol, o.hook || {}); const hinge = new THREE.Group(); hinge.position.set(-w / 2, 0, 0); scene.add(hinge);
  hk.rotation.x = Math.PI; hk.position.set(w / 2, 0, 0); hinge.add(hk);
  return { lo, hk, hinge, set(press, peel, t = 0) {
    const gap = h * 1.0 * (1 - press) + h * 0.95;
    hinge.position.y = gap + h * 0.1; hinge.rotation.z = peel * 1.1;
    // loops just behind the peel line get yanked up, then snap back
    const lineX = -w / 2 + Math.cos(peel * 1.1) * w * (1 - peel) * 1.0;
    const peelX = -w / 2 + w * peel * 0.0 + (1 - peel) * 0; // (unused, kept simple)
    hinge.updateMatrixWorld(true);
    const front = w / 2 - w * Math.min(1, peel * 1.25);
    lo.set((i, b) => { if (peel <= 0) return { s: 1 }; const dx = b.x - front; const pull = dx > -h * 2 && dx < h * 1.5 ? 1 + 0.9 * Math.exp(-((dx + h * 0.3) ** 2) / (h * h * 0.6)) : 1; return { s: pull, tilt: pull > 1.05 ? (dx) * 3 : 0 }; });
    hk.set((i, b) => ({ s: 1, tilt: press > 0.9 ? Math.sin(i + t * 20) * 0.03 * (1 - peel) : 0 }));
    return lineX + peelX;
  } };
}

// ============ 0: hook — macro: a strap rips open, hooks pop off loops ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.6, sunDir: [1.5, 4, 2], sun: 2.8 }); hideShadowFloor(scene); skyTo(scene, 0x1c2430, 0x2a3440, 0x3a4656, 0x1c2430);
  floorPlane(scene, 0x2a3240);
  const P = pair(scene, 0.4, 0.14, 700, 0.02, 0x1a3f9a, 0x8fc8ff, { seed: 5 }); P.lo.position.y = 0.004;
  const c = hi(cam(30)); const T = D(0);
  return { scene, camera: c, update(t) {
    const peel = 0.3 * easeOut(range(t, 0.08, T - 0.05));
    P.set(1, peel, t); P.hinge.position.y += 0.004;
    const k = easeInOut(t / T); place(c, [lerp(0.12, 0.08, k), lerp(0.1, 0.085, k), lerp(0.46, 0.38, k)], [lerp(0.08, 0.05, k), lerp(0.045, 0.055, k), 0]);
    if (t > 0.08) addShake(c, t, 0.5 * Math.exp(-(t - 0.08) * 3), 2);
    return { bloom: 0.15, exposure: 1.0, dof: { focus: c.position.distanceTo(V(0, 0.04, 0)), aperture: 0.0012, maxblur: 0.005 } };
  } };
}

// ============ 1: 1941 — he walks an alpine trail (walk mocap), camera tracks ahead of him ============
function s_walk({ makeStage }) {
  const scene = alpStage(makeStage);
  const p = DAD(); scene.add(p.root); p.root.rotation.y = Math.PI;   // walks toward -z (into the mountains)… we film from the front
  p.root.rotation.y = 0;
  const key = faceKey(scene, p, 1.2, 0xfff4e0);
  const c = hi(cam(34)); const T = D(1), v = 1.15;
  return { scene, camera: c, update(t) {
    p.tick(t); p.root.position.set(0.1, 0, -t * v);
    p.root.rotation.y = Math.PI;
    p.setPose({ clip: CL.walk, from: 0.2, speed: 1.0 });
    live(p, { smile: 0.35, brow: 0.2, look: [0.1, 0.1] }, t, 2); key();
    const h = p.headPos(), k = easeInOut(t / T);
    // from behind him at first (the Alps ahead), then swing round to his face
    const ang = lerp(1.9, 2.8, k), dist = lerp(3.0, 2.0, k);
    place(c, [h.x + Math.sin(ang) * dist, h.y + lerp(0.2, -0.15, k), h.z + Math.cos(ang) * dist], [h.x, h.y - lerp(0.35, 0.3, k), h.z - 0.2]);
    return { bloom: 0.2, exposure: 1.05 };
  }, alt(t) { const h = p.headPos(); place(c, [h.x + 0.9, h.y - 0.05, h.z - 1.9], [h.x, h.y - 0.4, h.z]); } };
}

// ============ 2: back home his trousers are covered in burrs (he picks at them) ============
function s_burrs({ makeStage }) {
  const { scene } = studyStage(makeStage);
  const p = DAD(); scene.add(p.root); p.root.position.set(0.5, 0, 1.0); p.root.rotation.y = -0.3;
  const key = faceKey(scene, p, 2.2, 0xffe8c8);
  seed(11); const BR = []; for (let i = 0; i < 16; i++) { const b = burr(0.034 + (i % 3) * 0.006); scene.add(b); BR.push({ b, side: i % 2, a: (i * 0.37) % 1, ang: (i * 2.1) % 6.28 - 0.5 }); }
  const c = hi(cam(32)); const T = D(2);
  const isK = CL.burrs.includes('kimodo');
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.burrs, from: isK ? 0.3 : 0.5, speed: 1.0 });
    live(p, { brow: -0.5, smile: -0.3, look: [0, -0.6] }, t, 4); key();
    p.root.updateMatrixWorld(true);
    for (const { b, side, a, ang } of BR) {
      const up = p.B[side ? 'RightUpLeg' : 'LeftUpLeg'], kn = p.B[side ? 'RightLeg' : 'LeftLeg'], ft = p.B[side ? 'RightFoot' : 'LeftFoot'];
      const P0 = up.getWorldPosition(V()), P1 = kn.getWorldPosition(V()), P2 = ft.getWorldPosition(V());
      const q = a < 0.55 ? P0.lerp(P1, a / 0.55) : P1.lerp(P2, (a - 0.55) / 0.45);
      const fwd = V(Math.sin(p.root.rotation.y + ang), 0, Math.cos(p.root.rotation.y + ang)).multiplyScalar(0.075 - a * 0.025);
      b.position.copy(q).add(fwd); b.rotation.set(a * 5, ang, 0);
    }
    const hp = p.B.Hips.getWorldPosition(V()), k = easeInOut(t / T);
    place(c, [hp.x + lerp(0.6, 0.45, k), hp.y + lerp(0.3, 0.1, k), hp.z + lerp(3.0, 2.3, k)], [hp.x, hp.y + lerp(0.15, -0.05, k), hp.z]);
    return { bloom: 0.25, exposure: 1.1, dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.008 } };
  }, alt(t) { const hp = p.B.Hips.getWorldPosition(V()); place(c, [hp.x + 0.75, 0.62, hp.z + 1.25], [hp.x, 0.5, hp.z]); } };
}

// ============ 3: why did they stick? — one burr hooked into his wool trousers, macro orbit ============
function s_why({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.6, sunDir: [1, 4, 3], sun: 2.2 }); hideShadowFloor(scene); skyTo(scene, 0x2e3a36, 0x3e4a44, 0x4a564e, 0x2e3a36); scene.environmentIntensity = 0.7;
  seed(21); const wool = strip('loop', 0.6, 0.6, 1600, 0.022, 0x6a6458, { baseMat: std(0x5a554a, { roughness: 1 }) }); scene.add(wool);
  const b = burr(0.06); b.position.set(0, 0.05, 0); scene.add(b);
  const rim = new THREE.PointLight(0xffe0a8, 1.4, 1.2, 1.5); rim.position.set(-0.2, 0.25, -0.2); scene.add(rim);
  const c = hi(cam(30)); const T = D(0);
  return { scene, camera: c, update(t) {
    b.rotation.y = t * 0.2; b.position.y = 0.05 + Math.sin(t * 9) * 0.002 * range(t, 0.8, 1.6);   // tug: it won't come off
    const k = easeInOut(t / T), ang = lerp(-0.6, 0.7, k);
    place(c, [Math.sin(ang) * lerp(0.42, 0.3, k), lerp(0.2, 0.13, k), Math.cos(ang) * lerp(0.42, 0.3, k)], [0, 0.04, 0]);
    return { bloom: 0.2, exposure: 1.05, dof: { focus: c.position.distanceTo(b.position), aperture: 0.006, maxblur: 0.012 } };
  } };
}

// ============ 4: he puts one under a microscope (sitting mocap), warm desk lamp ============
function s_scope({ makeStage }) {
  const { scene, st } = studyStage(makeStage);
  const p = DAD(); scene.add(p.root); p.root.position.set(0, 0, 0.6); p.root.rotation.y = Math.PI;
  const key = faceKey(scene, p, 2.4, 0xffd8a0);
  const lampL = new THREE.PointLight(0xffd08a, 1.5, 2.2, 1.6); lampL.position.set(-0.35, 1.15, 0.0); scene.add(lampL);
  const isK = CL.scope.includes('kimodo');
  const c = hi(cam(32)); const T = D(3);
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.scope, from: isK ? 0.4 : 0.3, speed: 1.0, seat: { ref: isK ? 0.4 : 0.3, y: 0.5 } });
    live(p, { brow: lerp(0, 0.8, range(t, D(3) * 0.6, D(3))), look: [0, -0.5] }, t, 6); key();
    p.root.updateMatrixWorld(true);
    const h = p.headPos();
    // microscope eyepiece follows his head (it sits just under his eye), on the desk top
    st.ms.position.set(h.x, 0.785, Math.min(0.2, h.z - 0.16));
    const k = easeInOut(t / T);
    place(c, [h.x + lerp(1.35, 1.0, k), h.y + lerp(0.2, 0.1, k), h.z - lerp(1.25, 0.95, k)], [h.x, h.y - 0.25, h.z - 0.2]);
    return { bloom: 0.3, exposure: 1.1, dof: { focus: c.position.distanceTo(h), aperture: 0.0014, maxblur: 0.008 } };
  } };
}

// round microscope vignette glued to the camera
function scopeRing(c) { const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'); const g = x.createRadialGradient(256, 256, 150, 256, 256, 240); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.75, 'rgba(0,0,0,0.2)'); g.addColorStop(1, 'rgba(0,0,0,1)'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  const tex = new THREE.CanvasTexture(cv); const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false }));
  const outer = new THREE.Mesh(new THREE.RingGeometry(0.5, 5, 64), new THREE.MeshBasicMaterial({ color: 0, depthTest: false, depthWrite: false })); m.add(outer); m.renderOrder = outer.renderOrder = 999; m.position.set(0, 0.06, -0.5); m.scale.setScalar(0.36); c.add(m); return m; }

// ============ 5: under the microscope — hundreds of tiny hooks grab every loop ============
function s_micro({ makeStage }) {
  const scene = makeStage({ shadowSize: 0.6, sunDir: [0, 5, 2], sun: 2.0 }); hideShadowFloor(scene); skyTo(scene, 0xdaf2ea, 0xdaf2ea, 0xdaf2ea, 0xdaf2ea); scene.environmentIntensity = 0.9;
  seed(31); const wool = strip('loop', 0.5, 0.5, 900, 0.03, 0x8a8070, { baseMat: std(0x7a7060, { roughness: 1 }) }); scene.add(wool);
  seed(32); const hooks = strip('hook', 0.5, 0.5, 110, 0.05, 0x9a8a3a, { r: 0.04, baseMat: std(0x6a5a2a, { roughness: 1 }) }); hooks.rotation.x = Math.PI; scene.add(hooks);
  const c = cam(34); scene.add(c); scopeRing(c); hi(c, 120);
  const T = D(4);
  return { scene, camera: c, update(t) {
    const g = easeInOut(range(t, 0.2, 1.4)); hooks.position.y = lerp(0.1, 0.055, g);
    hooks.set((i, b) => ({ s: 1, tilt: Math.sin(i * 1.3 + t * 6) * 0.08 * (1 - g) }));
    const focus = Math.sin(t * 3) * 0.004;
    const k = easeInOut(t / T); place(c, [lerp(0.06, 0.02, k), lerp(0.075, 0.065, k), lerp(0.42, 0.34, k)], [0, 0.03 + focus, 0.18]);
    return { bloom: 0.2, exposure: 1.05, dof: { focus: 0.16, aperture: 0.003, maxblur: 0.006 } };
  } };
}

// ============ 6: he copied it — HOOKS strip and LOOPS strip, then pressed together ============
function s_copy({ makeStage }) {
  const { scene, st } = studyStage(makeStage); st.ms.visible = false; st.chair.visible = false;
  const lampL = new THREE.PointLight(0xffd08a, 1.6, 2.2, 1.6); lampL.position.set(-0.2, 1.2, 0.3); scene.add(lampL);
  seed(41); const hk = strip('hook', 0.11, 0.26, 260, 0.016, 0x2a6ad8); const lo = strip('loop', 0.11, 0.26, 300, 0.016, 0xe0702a);
  hk.position.set(-0.1, 0.8, 0.3); lo.position.set(0.1, 0.8, 0.3); scene.add(hk, lo);
  const pH = textPlate('HOOKS', 0.12, 0.035, '#ffffff', '#2a6ad8'), pL = textPlate('LOOPS', 0.12, 0.035, '#ffffff', '#e0702a'); scene.add(pH, pL);
  const tagH = glow(0x7fb8ff, 0.12), tagL = glow(0xffb07a, 0.12); scene.add(tagH, tagL);
  const c = hi(cam(30)); const T = D(5);
  return { scene, camera: c, update(t) {
    const m = easeInOut(range(t, T * 0.55, T * 0.85));
    hk.position.set(lerp(-0.1, 0, m), 0.8 + m * 0.03, 0.3); hk.rotation.z = m * Math.PI; lo.position.set(lerp(0.1, 0, m), 0.8, 0.3);
    hk.position.y = 0.8 + 0.008 + m * 0.012 + (m > 0 ? 0.012 * m : 0); hk.rotation.y = 0;
    tagH.position.set(hk.position.x, 0.84, 0.3); tagL.position.set(lo.position.x, 0.84, 0.3); tagH.material.opacity = tagL.material.opacity = 0.5 * (1 - m);
    const pin = easeOut(range(t, 0.2, 0.6)) * (1 - m);
    pH.position.set(-0.1, 0.87, 0.3); pL.position.set(0.1, 0.87, 0.3); pH.scale.setScalar(Math.max(0.001, pin)); pL.scale.setScalar(Math.max(0.001, pin));
    const k = easeInOut(t / T); place(c, [lerp(0.1, 0.04, k), lerp(1.3, 1.2, k), lerp(1.35, 1.1, k)], [0, 0.83, 0.3]);
    pH.lookAt(c.position); pL.lookAt(c.position);
    if (t > T * 0.85) addShake(c, t, 0.6 * Math.exp(-(t - T * 0.85) * 6), 3);
    return { bloom: 0.25, exposure: 1.1 };
  }, alt(t) { place(c, [0.02, 1.02, 0.98], [0, 0.8, 0.3]); pH.scale.setScalar(0.001); pL.scale.setScalar(0.001); } };
}

// ============ 7: it took ten years — the year calendar flips 1941 -> 1951 ============
function s_years({ makeStage }) {
  const { scene } = studyStage(makeStage);
  const cal = calendar(); cal.position.set(-0.3, 1.45, -0.94); scene.add(cal);
  const lampL = new THREE.PointLight(0xffd08a, 1.2, 2.4, 1.6); lampL.position.set(-0.3, 1.5, -0.4); scene.add(lampL);
  const c = hi(cam(32)); const T = D(0);
  return { scene, camera: c, update(t) {
    const yrs = clamp((t - 0.1) / (T - 0.4)) * 10, y = Math.floor(yrs), f = yrs - y;
    cal.set(1941 + Math.min(10, y), y >= 10 ? 0 : f);
    const k = easeInOut(t / T); place(c, [lerp(0.2, -0.15, k), lerp(1.4, 1.42, k), lerp(2.1, 1.6, k)], [-0.3, 1.36, -0.94]);
    return { bloom: 0.25, exposure: 1.1 };
  } };
}

// ============ 8: today — machines weave nylon loops, a cutter opens some into hooks ============
function s_loom({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-2, 7, 4], sun: 2.2 }); hideShadowFloor(scene); skyTo(scene, 0x1c2a3a, 0x2a4058, 0x3a5a78, 0x2a2e36); scene.environmentIntensity = 0.8;
  floorPlane(scene, 0x30343c);
  seed(51); const ln = loomLine(2.4); scene.add(ln);
  const sp = glow(0xffc070, 0.08); scene.add(sp);
  const c = hi(cam(32)); const T = D(6);
  return { scene, camera: c, update(t) {
    ln.update(t);
    sp.position.set(0.15, 0.89, Math.sin(t * 13) * 0.2); sp.material.opacity = 0.4 + 0.5 * Math.max(0, Math.sin(t * 10));
    const k = easeInOut(t / T);
    if (t < T * 0.45) PL(c, [lerp(-1.6, -0.9, k * 2), lerp(1.9, 1.6, k), lerp(2.2, 1.7, k)], [-0.2, 0.95, 0], 1.0);
    else { const kk = easeOut(range(t, T * 0.45, T)); place(c, [lerp(0.75, 0.6, kk), lerp(1.2, 1.12, kk), lerp(0.75, 0.6, kk)], [0.15, 0.95, 0]); }
    return { bloom: 0.3, exposure: 1.05 };
  } };
}

// ============ 9: x-ray — press them together, thousands of hooks grab on ============
function s_press({ makeStage }) {
  const scene = xrayStage(makeStage);
  const P = pair(scene, 0.5, 0.3, 500, 0.05, 0x7fe8ff, 0xffa84a, { seed: 61, hook: { mat: xMat(0x7fe8ff, 0x2aa8ff), baseMat: xMat(0x2a6aa8, 0x0a3a7a) }, loop: { mat: xMat(0xffb070, 0xff6a1a), baseMat: xMat(0x8a4a2a, 0x5a2a0a) } });
  const c = hi(cam(32)); const T = D(7), hit = 0.7;
  return { scene, camera: c, update(t) {
    const press = easeIn(range(t, 0.05, hit));
    P.set(press, 0, t); P.hinge.position.y += (1 - press) * 0.05;
    const fl = t > hit ? Math.exp(-(t - hit) * 4) : 0; P.hk.mat.emissiveIntensity = 0.9 + fl * 2; P.lo.mat.emissiveIntensity = 0.9 + fl * 2;
    const k = easeInOut(t / T); place(c, [lerp(0.35, 0.25, k), lerp(0.1, 0.08, k), lerp(0.62, 0.5, k)], [0, 0.06, 0]);
    if (t > hit) addShake(c, t, 1.5 * fl, 6);
    return { bloom: 0.55, exposure: 1.0 };
  } };
}

// ============ 10: x-ray — the ripping sound is hooks letting go ============
function s_rip({ makeStage }) {
  const scene = xrayStage(makeStage);
  const P = pair(scene, 0.5, 0.3, 500, 0.05, 0x7fe8ff, 0xffa84a, { seed: 61, hook: { mat: xMat(0x7fe8ff, 0x2aa8ff), baseMat: xMat(0x2a6aa8, 0x0a3a7a) }, loop: { mat: xMat(0xffb070, 0xff6a1a), baseMat: xMat(0x8a4a2a, 0x5a2a0a) } });
  const sparks = []; for (let i = 0; i < 6; i++) { const s = glow(0xffffff, 0.05); scene.add(s); sparks.push(s); }
  const c = hi(cam(32)); const T = D(8);
  return { scene, camera: c, update(t) {
    const peel = easeInOut(range(t, 0.2, T - 0.1));
    P.set(1, peel, t);
    const front = 0.25 - 0.5 * Math.min(1, peel * 1.25);
    sparks.forEach((s, i) => { s.position.set(front + Math.sin(i * 3 + t * 30) * 0.01, 0.06, -0.12 + i * 0.05); s.material.opacity = peel > 0 && peel < 0.8 ? 0.5 + 0.5 * Math.sin(t * 40 + i) : 0; });
    const k = easeInOut(t / T); PL(c, [lerp(0.25, 0.05, k), lerp(0.2, 0.16, k), lerp(0.55, 0.45, k)], [front * 0.5, 0.06, 0], 1.0);
    addShake(c, t, 0.4 * (peel > 0 && peel < 0.8 ? 1 : 0), 7);
    return { bloom: 0.55, exposure: 1.0 };
  } };
}

// ============ 11: end — on the trail at golden hour he rips the strap and grins; question for comments ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-4, 2.5, 3], sun: 2.4 }); hideShadowFloor(scene); skyTo(scene, 0x4a70b8, 0xf0a870, 0xffd8a0, 0x5f9a3a); alps(scene);
  scene.fog.color.set(0xf4d0a8);
  const p = DAD(); scene.add(p.root); p.root.position.set(0.1, 0, 0); p.root.rotation.y = 0.15;
  const sp = strapPair(0.26, 0.08); scene.add(sp);
  const bu = burr(0.042); scene.add(bu);   // payoff: one burr still stuck to his jeans (third angle)
  const key = faceKey(scene, p, 2.2, 0xffd8b0);
  const isK = CL.rip.includes('kimodo');
  const c = hi(cam(32)); const T = D(9);
  let d0 = null;
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.rip, from: isK ? 0.3 : 0.5, speed: 1.0 });
    p.root.updateMatrixWorld(true);
    const lh = p.B.LeftHand.getWorldPosition(V()), rh = p.B.RightHand.getWorldPosition(V()); const mid = lh.clone().add(rh).multiplyScalar(0.5);
    const dist = lh.distanceTo(rh); d0 = 0.3;
    const sep = clamp((dist - d0) / 0.2), ax = rh.clone().sub(lh).normalize();
    // each half rides in one hand once they pull apart; closed = one strap between the hands
    for (const [half, hand, sg] of [[sp.a, lh, 1], [sp.b, rh, -1]]) {
      const end = hand.clone().add(ax.clone().multiplyScalar(sg * 0.12));
      half.position.copy(mid.clone().lerp(end, sep)).sub(sp.position); half.position.y += (sg > 0 ? 0.005 : -0.005) * (1 - sep);
      half.quaternion.setFromUnitVectors(V(1, 0, 0), ax); half.rotateX(sg * sep * 0.5);
    }
    { const P0 = p.B.LeftUpLeg.getWorldPosition(V()), P1 = p.B.LeftLeg.getWorldPosition(V()), q = P0.lerp(P1, 0.6);
      bu.position.copy(q).add(V(Math.sin(p.root.rotation.y + 0.3), 0, Math.cos(p.root.rotation.y + 0.3)).multiplyScalar(0.105)); bu.rotation.set(1.1, 0.4, 0); }
    const grin = range(t, T * 0.35, T * 0.6);
    live(p, { smile: 0.3 + grin * 0.6, jaw: grin * 0.18, brow: 0.25 + grin * 0.3, look: [0.05, -0.2 + grin * 0.25] }, t, 8); key();
    const h = p.headPos(), k = easeInOut(t / T);
    place(c, [h.x + lerp(0.5, 0.3, k), h.y - 0.15, h.z + lerp(2.7, 2.3, k)], [h.x, h.y - 0.3, h.z]);
    return { bloom: 0.3, exposure: 1.05, dof: { focus: c.position.distanceTo(h), aperture: 0.0012, maxblur: 0.006 } };
  }, alt(t) { if (t > T * 0.68) { const q = bu.position; place(c, [q.x + 0.16, q.y + 0.1, q.z + 0.55], [q.x, q.y + 0.03, q.z]); return; }
    const h = p.headPos(); place(c, [h.x + 1.5, h.y - 0.15, h.z + 3.1], [h.x, h.y - 0.42, h.z]); } };
}

const FN = [s_hook, s_walk, s_burrs, s_scope, s_micro, s_copy, s_loom, s_press, s_rip, s_end];
// growth rules: a cut every ~1 s. Shots over 1.5 s get a real in-shot cut at half: the camera jumps to a closer,
// rotated angle on the same subject (works for every shot because place() records what the camera looks at).
const CUTF = i => (i === 6 ? null : BEATS[i][1] - BEATS[i][0] > 1.5 ? 0.5 : null);
export const SHOTS = BEATS.map(([a, b], i) => {
  const f = CUTF(i), ct = f ? (b - a) * f : null, ang = { 1: -0.7, 5: 0.0 }[i] ?? (i % 2 ? 0.45 : -0.45);
  const cts = i === 9 ? [(b - a) * 0.34, (b - a) * 0.68] : ct ? [ct] : i === 6 ? [(b - a) * 0.45] : [];
  return { start: a, end: b, cuts: cts, build(arg) {
    const sh = FN[i](arg), up = sh.update, c = sh.camera;
    sh.update = t => { const r = up(t) || {};
      if (i === 9 && t >= cts[0]) sh.alt(t);
      else if (ct !== null && t >= ct && sh.alt) sh.alt(t);
      else if (ct !== null && t >= ct && c.userData.look) { const L = V(...c.userData.look), off = c.position.clone().sub(L);
        off.applyAxisAngle(V(0, 1, 0), ang).multiplyScalar(0.72); c.position.copy(L).add(off); c.lookAt(L); if (r.dof) r.dof = { ...r.dof, focus: r.dof.focus * 0.72 }; }
      return r; };
    return sh; } };
});
