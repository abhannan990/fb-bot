// "Velcro Was Copied From a Weed" — How It's Made (Factory Inside 3D). Real MakeHuman man moved ONLY by mocap
// (Kimodo typed clips / Quaternius). Look: sunny alpine green + teal-and-cream 1940s study + orange/blue factory + x-ray.
// Framing rule (16 Dec clarity audit): every subject sits in the TOP 60% of the frame (captions live at 66%) -> hi(c).
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { pencil, pencilBed, chinaCrate, throneRoom, vat, shopShelf, pencilLine, schoolDesk, graphite, std, box, glow, seed, textPlate, YEL, CEDAR, PALETTE } from './yellowprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place as place0, shake } from './anim.js';
const place = (c, pos, look, roll = 0) => { c.userData.look = look; place0(c, pos, look, roll); };
import { BEATS, CAPS, WORD } from './timing.js';

const WANT = {
  write: ['kimodo/aw_write', 'quaternius/q_Sitting_Idle_Loop'],
};
await document.fonts.load('900 40px Lab');
await loadCast(['real_teen'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }
console.warn('yellow clips', JSON.stringify(CL));

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [0, B(1) - 0.05, 'WHY SO YELLOW?', 64, 12],
  [Wd('graphite', 'l2', B(1) + 1.2), B(2) - 0.05, 'BEST GRAPHITE', 72, 12],
  [Wd('royalty', 'l3', B(2) + 1.0), B(3) - 0.05, 'ROYALTY', 100, 12],
  [Wd('best', 'l5', B(4) + 1.0), B(5) - 0.05, 'THE BEST?', 96, 12],
  [Wd('three', 'l7', B(6) + 0.5), B(7) - 0.05, '3 OUT OF 4', 96, 12],
];

const TEEN = () => makeReal({ who: 'real_teen', height: 1.66, idle: [0.3, 0.35], iris: 0x3a2a1a });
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
function xrayStage(makeStage) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x020814, 0x041228, 0x08204a, 0x020814); scene.environmentIntensity = 0.25; return scene; }
const xMat = (c, e) => new THREE.MeshStandardMaterial({ color: c, emissive: e, emissiveIntensity: 0.9, roughness: 0.4, transparent: true, opacity: 0.85 });

function studio(makeStage, bg = [0x1a1a1e, 0x26262c, 0x34343c, 0x1a1a1e], fl = 0x22222a) { const scene = makeStage({ shadowSize: 1.5, sunDir: [1.5, 5, 3], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, ...bg); floorPlane(scene, fl); return scene; }

// ============ 0: hook — a rainbow row of pencils flips to yellow, one after another ============
function s_hook({ makeStage }) {
  const scene = studio(makeStage);
  const bed = pencilBed(1, 26); scene.add(bed);
  const c = hi(cam(30)); const T = D(0);
  return { scene, camera: c, update(t) {
    bed.wave(range(t, 0.05, T * 0.95));
    const k = easeInOut(t / T); place(c, [lerp(-0.12, 0.06, k), lerp(0.07, 0.06, k), lerp(0.2, 0.17, k)], [lerp(-0.04, 0.04, k), 0.0, -0.01]);
    return { bloom: 0.2, exposure: 1.0, dof: { focus: 0.19, aperture: 0.002, maxblur: 0.006 } };
  } };
}

// ============ 1: the best graphite came from China — crate of shiny graphite on a dock ============
function s_china({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [3, 5, 3], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, 0x6aa0d8, 0xb8d4ec, 0xf0e6d0, 0x7a5a3a);
  const dock = floorPlane(scene, 0x8a6a48);
  const cr = chinaCrate(); scene.add(cr);
  const cr2 = chinaCrate(); cr2.position.set(-0.75, 0, -0.5); cr2.rotation.y = 0.4; scene.add(cr2);
  const shine = glow(0xffffff, 0.06); scene.add(shine);
  const c = hi(cam(32)); const T = D(1);
  return { scene, camera: c, update(t) {
    cr.lumps.forEach((l, i) => { l.rotation.y = i + t * 0.3; });
    shine.position.set(0.05, 0.3, 0.05); shine.material.opacity = 0.3 + 0.5 * Math.max(0, Math.sin(t * 3));
    const k = easeInOut(t / T), ang = lerp(0.45, 0.05, k);
    place(c, [Math.sin(ang) * lerp(1.9, 1.6, k), lerp(0.9, 0.75, k), Math.cos(ang) * lerp(1.9, 1.6, k)], [-0.2, 0.18, -0.1]);
    return { bloom: 0.25, exposure: 1.05 };
  }, alt(t) { place(c, [0.7, 0.75, 1.25], [0.0, 0.2, 0]); } };
}

// ============ 2: in China, yellow meant royalty — golden throne room push-in ============
function s_throne({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-2, 6, 4], sun: 1.8 }); hideShadowFloor(scene); skyTo(scene, 0x3a0e0a, 0x5a1a12, 0x7a2a18, 0x2a0e08); scene.environmentIntensity = 0.7;
  const room = throneRoom(scene);
  const key = new THREE.PointLight(0xffd890, 3, 5, 1.5); key.position.set(0.6, 2.4, 0.6); scene.add(key);
  const c = hi(cam(34)); const T = D(2);
  return { scene, camera: c, update(t) {
    const k = easeInOut(t / T); place(c, [lerp(0.6, 0.15, k), lerp(1.4, 1.3, k), lerp(3.6, 2.3, k)], [0, lerp(1.25, 1.35, k), -1.5]);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}

// ============ 3: a pencil maker painted its best pencil yellow — dip into the paint vat ============
function s_paint({ makeStage }) {
  const scene = studio(makeStage, [0x24201a, 0x342c22, 0x4a3e2e, 0x24201a], 0x2a241c);
  const v = vat(); scene.add(v);
  const p = pencil(CEDAR, 0.19, 0.0042, 24); p.scale.setScalar(1.6); p.rotation.z = Math.PI; scene.add(p);
  const drip = new THREE.Mesh(new THREE.SphereGeometry(0.004, 12, 8), std(YEL, { roughness: 0.15 })); scene.add(drip);
  const c = hi(cam(32)); const T = D(3);
  let painted = 0;
  return { scene, camera: c, update(t) {
    const dip = kf(t, [[0, 0], [0.5, 1], [0.8, 1], [T, 0.35]]);  // 1 = deepest
    const L = 0.19 * 1.6, bottom = lerp(0.24, 0.04, dip); p.position.set(0, bottom + L / 2, 0);
    // paint every segment that has been below the paint surface (y 0.17)
    p.segs.forEach((s, i) => { const wy = p.position.y - (s.position.y * 1.6); if (wy < 0.17) s.userData.pt = 1; s.material.color.set(s.userData.pt ? YEL : CEDAR); });
    drip.position.set(0.004, bottom - 0.01 - ((t * 0.4) % 0.06), 0); drip.visible = t > 0.9;
    const k = easeInOut(t / T); place(c, [lerp(0.25, 0.18, k), lerp(0.32, 0.3, k), lerp(0.42, 0.34, k)], [0, lerp(0.2, 0.24, k), 0]);
    return { bloom: 0.2, exposure: 1.05 };
  } };
}

// ============ 4: buyers thought yellow meant the best — 1900s shop shelf, the yellow box glows ============
function s_shop({ makeStage }) {
  const scene = studio(makeStage, [0x2a1a10, 0x3a2414, 0x4a3018, 0x2a1a10], 0x3a2414);
  const sh = shopShelf(scene); const star = sh.boxes[8]; star.setCol(YEL);
  const g = glow(0xffe080, 0.5); scene.add(g);
  const lamp = new THREE.PointLight(0xffe0a0, 2.2, 3, 1.5); lamp.position.set(0, 1.5, 1.0); scene.add(lamp);
  const c = hi(cam(32)); const T = D(4);
  return { scene, camera: c, update(t) {
    star.position.z = 0.02 + easeOut(range(t, 0.3, 0.9)) * 0.08; star.updateMatrixWorld(); g.position.setFromMatrixPosition(star.matrixWorld); g.position.z += 0.05; g.material.opacity = 0.35 + 0.25 * Math.sin(t * 5);
    const k = easeInOut(t / T); place(c, [lerp(0.5, 0.2, k), 1.0, lerp(2.0, 1.4, k)], [star.position.x, 0.95, 0]);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}

// ============ 5: everyone copied it — every box on the shelf turns yellow ============
function s_copy({ makeStage }) {
  const scene = studio(makeStage, [0x2a1a10, 0x3a2414, 0x4a3018, 0x2a1a10], 0x3a2414);
  const sh = shopShelf(scene);
  const lamp = new THREE.PointLight(0xffe0a0, 2.2, 3, 1.5); lamp.position.set(0, 1.5, 1.0); scene.add(lamp);
  const order = sh.boxes.map((b, i) => i).sort((a, b) => ((a * 7) % 11) - ((b * 7) % 11));
  const c = hi(cam(34)); const T = D(5);
  return { scene, camera: c, update(t) {
    order.forEach((bi, n) => { const at = 0.1 + n * (T * 0.75 / order.length); const bx = sh.boxes[bi]; const on = t >= at; bx.setCol(on ? YEL : bx.c); bx.position.y = (bx.userData.y0 ??= bx.position.y) + Math.max(0, 0.03 * Math.sin(Math.min(1, (t - at) / 0.2) * Math.PI)) * (on ? 1 : 0); });
    const k = easeInOut(t / T); place(c, [lerp(-0.4, 0.3, k), 1.0, lerp(3.0, 2.7, k)], [0, 0.9, 0]);
    return { bloom: 0.3, exposure: 1.1 };
  } };
}

// ============ 6: three out of four pencils sold in America are yellow — four giant pencils rise ============
function s_chart({ makeStage }) {
  const scene = studio(makeStage, [0x101014, 0x1a1a20, 0x26262e, 0x101014], 0x18181c);
  const cols = [YEL, YEL, 0xd8342c, YEL]; const P = cols.map((col, i) => { const p = pencil(col, 1.0, 0.035); p.position.set((i - 1.5) * 0.17, 0.5, 0); scene.add(p); return p; });
  const spot = new THREE.PointLight(0xfff4d0, 3, 4, 1.5); spot.position.set(0.3, 1.6, 1.2); scene.add(spot);
  const c = hi(cam(34)); const T = D(6);
  return { scene, camera: c, update(t) {
    P.forEach((p, i) => { const k = easeOut(range(t, i * 0.12, 0.4 + i * 0.12)); p.position.y = -0.3 + k * 0.8; p.rotation.y = t * 0.6 + i; });
    const k = easeInOut(t / T); place(c, [lerp(0.15, -0.1, k), lerp(0.75, 0.7, k), lerp(2.2, 1.9, k)], [0, 0.62, 0]);
    return { bloom: 0.3, exposure: 1.05 };
  } };
}

// ============ 7: lead in a wood sandwich, cut, painted — pencil line ============
function s_factory({ makeStage }) {
  const scene = studio(makeStage, [0x8ab0c8, 0xb8cede, 0xe0e8ee, 0x8ab0c8], 0x9aa4ae);
  const ln = pencilLine(); scene.add(ln);
  const c = hi(cam(32)); const T = D(7);
  return { scene, camera: c, update(t) {
    ln.update(t, T);
    const k = easeInOut(t / T); place(c, [lerp(0.1, 0.4, k), lerp(2.5, 2.3, k), lerp(2.3, 2.0, k)], [lerp(0.2, 0.4, k), 0.8, 0]);
    return { bloom: 0.2, exposure: 1.0 };
  }, alt(t) { place(c, [0.45, 1.75, 1.65], [0.15, 0.8, 0]); } };
}

// ============ 8: end — a teen writes at a school desk, stops and looks at the yellow pencil (loops to the question) ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 4], sun: 2.0 }); hideShadowFloor(scene); skyTo(scene, 0xd8e4ec, 0xe4ecf0, 0xf0f2f0, 0xb89a78);
  const fl = floorPlane(scene, 0x9a7a58);
  const wall = box(6, 3, 0.05, std(0xe8dcc0, { roughness: 0.9 }), 0, 1.5, -1.4); scene.add(wall);
  const board = box(2.4, 1.1, 0.03, std(0x1e3a2a, { roughness: 0.9 }), 0, 1.55, -1.36); scene.add(board);
  const desk = schoolDesk(); desk.position.set(0, 0, 0); scene.add(desk);
  const chair = new THREE.Group(); chair.add(box(0.42, 0.04, 0.4, std(0x2a3a5a), 0, 0.45, 0), box(0.42, 0.4, 0.03, std(0x2a3a5a), 0, 0.68, 0.2)); chair.position.set(0, 0, 0.55); scene.add(chair);
  const p = TEEN(); scene.add(p.root); p.root.position.set(0, 0, 0.5); p.root.rotation.y = Math.PI;
  const pen = pencil(YEL, 0.19, 0.0045); scene.add(pen);
  const key = faceKey(scene, p, 2.2, 0xfff0e0);
  const isK = CL.write.includes('kimodo');
  const c = hi(cam(32)); const T = D(8);
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.write, from: isK ? 0.6 : 0.3, speed: 1.0, seat: { ref: isK ? 0.6 : 0.3, y: 0.47 } });
    p.root.updateMatrixWorld(true);
    const rh = p.B.RightHand.getWorldPosition(V()), fa = p.B.RightForeArm.getWorldPosition(V());
    const dir = rh.clone().sub(fa).normalize(); pen.position.copy(rh).add(dir.clone().multiplyScalar(0.05)); pen.quaternion.setFromUnitVectors(V(0, 1, 0), dir.clone().add(V(0, -0.8, 0)).normalize());
    const look = range(t, T * 0.5, T * 0.7);
    live(p, { brow: look * 0.6, smile: 0.1, look: [0.1, -0.5 + look * 0.2] }, t, 3); key();
    const h = p.headPos(), k = easeInOut(t / T);
    place(c, [h.x - lerp(0.55, 0.4, k), h.y + 0.05, h.z - lerp(1.7, 1.4, k)], [h.x, h.y - 0.18, h.z]);
    return { bloom: 0.25, exposure: 1.05, dof: { focus: c.position.distanceTo(h), aperture: 0.0012, maxblur: 0.006 } };
  }, alt(t) { const h = p.headPos(); place(c, [h.x + 0.7, h.y + 0.0, h.z - 1.25], [h.x, h.y - 0.22, h.z - 0.1]); } };
}

const FN = [s_hook, s_china, s_throne, s_paint, s_shop, s_copy, s_chart, s_factory, s_end];
// growth rules: a cut every ~1 s. Shots over 1.5 s get a real in-shot cut at half: the camera jumps to a closer,
// rotated angle on the same subject (works for every shot because place() records what the camera looks at).
// growth rules: a cut every ~1-1.5 s. Beats over 1.5 s cut at half, beats over 2.6 s cut at 1/3 and 2/3; odd segments use the
// shot's own alt(t) angle (or a generic closer, rotated angle), even segments go back to the main move -> every cut is real.
const CUTS = i => { const d = BEATS[i][1] - BEATS[i][0]; return d > 2.6 ? [d * 0.34, d * 0.68] : d > 1.5 ? [d * 0.5] : []; };
export const SHOTS = BEATS.map(([a, b], i) => {
  const cts = CUTS(i), ang = (i % 2 ? 0.45 : -0.45);
  return { start: a, end: b, cuts: cts, build(arg) {
    const sh = FN[i](arg), up = sh.update, c = sh.camera;
    sh.update = t => { const r = up(t) || {}; const seg = cts.filter(x => t >= x).length;
      if (seg % 2 === 1) {
        if (sh.alt) sh.alt(t);
        else if (c.userData.look) { const L = V(...c.userData.look), off = c.position.clone().sub(L);
          off.applyAxisAngle(V(0, 1, 0), ang).multiplyScalar(0.72); c.position.copy(L).add(off); c.lookAt(L); if (r.dof) r.dof = { ...r.dof, focus: r.dof.focus * 0.72 }; } }
      return r; };
    return sh; } };
});
