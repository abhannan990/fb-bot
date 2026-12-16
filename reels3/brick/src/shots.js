// "Velcro Was Copied From a Weed" — How It's Made (Factory Inside 3D). Real MakeHuman man moved ONLY by mocap
// (Kimodo typed clips / Quaternius). Look: sunny alpine green + teal-and-cream 1940s study + orange/blue factory + x-ray.
// Framing rule (16 Dec clarity audit): every subject sits in the TOP 60% of the frame (captions live at 66%) -> hi(c).
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { brick, brickMat, dialScale, balance, heatSlice, wall, mortarSection, extruder, std, box, glow, seed, textPlate, BW, BH, BD, HOLES, HR } from './brickprops.js';
import { check } from './washprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place as place0, shake } from './anim.js';
const place = (c, pos, look, roll = 0) => { c.userData.look = look; place0(c, pos, look, roll); };
import { BEATS, CAPS, WORD } from './timing.js';

const WANT = {
  look: ['kimodo/explain', 'quaternius/q_Idle_Talking_Loop'],
};
await document.fonts.load('900 40px Lab');
await loadCast(['real_dad'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }
console.warn('brick clips', JSON.stringify(CL));

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [-0.3, B(1) - 0.05, 'WHY THE HOLES?', 64, 12],
  [Wd('heavy', 'l2', B(1) + 0.8), B(2) - 0.05, 'SOLID = HEAVY', 70, 12],
  [Wd('clay', 'l3', B(2) + 0.6), B(3) - 0.05, 'LESS CLAY', 96, 12],
  [Wd('raw', 'l4', B(3) + 1.4), B(4) - 0.05, 'RAW MIDDLE', 90, 12],
  [Wd('evenly', 'l5', B(4) + 1.2), B(5) - 0.05, 'BAKES EVENLY', 74, 12],
  [Wd('pins', 'l6', B(5) + 1.6), B(6) - 0.05, 'MORTAR PINS', 80, 12],
  [Wd('die', 'l8', B(7) + 1.0), B(8) - 0.05, 'CORE RODS', 90, 12],
  [Wd('lighter', 'l9', B(8) + 1.2), DURATION + 1, '3 HOLES, 3 JOBS', 56, 50],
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
function xrayStage(makeStage) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x020814, 0x041228, 0x08204a, 0x020814); scene.environmentIntensity = 0.25; return scene; }
const xMat = (c, e) => new THREE.MeshStandardMaterial({ color: c, emissive: e, emissiveIntensity: 0.9, roughness: 0.4, transparent: true, opacity: 0.85 });

function studio(makeStage, bg = [0x1a1a1e, 0x26262c, 0x34343c, 0x1a1a1e], fl = 0x22222a) { const scene = makeStage({ shadowSize: 1.5, sunDir: [1.5, 5, 3], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, ...bg); floorPlane(scene, fl); return scene; }
const sunny = makeStage => { const scene = makeStage({ shadowSize: 3, sunDir: [3, 6, 4], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, 0x3f86d8, 0x8cc0ec, 0xe8f0f8, 0xa89a88); return scene; };

// ============ 0: hook — a brick spins in the sky, light streams through its 3 holes ============
function s_hook({ makeStage }) {
  const scene = sunny(makeStage); floorPlane(scene, 0x9a8a78);
  const b = brick(true); b.scale.setScalar(2.2); scene.add(b);
  const beams = HOLES.map(() => { const g = glow(0xfff4d0, 0.08); scene.add(g); return g; });
  const c = hi(cam(32)); const T = D(0);
  return { scene, camera: c, update(t) {
    const spin = (1 - easeOut(range(t, 0, T * 0.8))) * 9;
    b.position.set(0, 1.2 + Math.sin(t * 2) * 0.02, 0); b.rotation.set(Math.PI / 2 - 0.25 + spin * 0.35, spin * 0.6, 0.15);
    b.updateMatrixWorld(); HOLES.forEach((hx, i) => { const p = V(hx, 0, 0).applyMatrix4(b.matrixWorld); beams[i].position.copy(p); beams[i].material.opacity = clamp(1 - spin / 3) * 0.9; });
    place(c, [0.05, 1.22, lerp(0.95, 0.8, easeInOut(t / T))], [0, 1.2, 0]);
    return { bloom: 0.35, exposure: 1.0 };
  } };
}

// ============ 1: a solid brick is heavy — it thumps onto a scale, needle swings ============
function s_heavy({ makeStage }) {
  const scene = studio(makeStage, [0x2a2420, 0x3a322a, 0x4a4036, 0x2a2420], 0x3a3028);
  const sc = dialScale(); scene.add(sc); const b = brick(false); scene.add(b);
  const c = hi(cam(32)); const T = D(1), hit = 0.4;
  return { scene, camera: c, update(t) {
    const y = t < hit ? lerp(0.6, 0.134 + BH / 2, easeIn(t / hit)) : 0.134 + BH / 2 - 0.004 * Math.exp(-(t - hit) * 8); b.position.set(0, y, 0);
    sc.needle(t < hit ? 0 : 0.85 + 0.12 * Math.exp(-(t - hit) * 4) * Math.cos((t - hit) * 14));
    const k = easeInOut(t / T); place(c, [lerp(0.35, 0.2, k), lerp(0.36, 0.3, k), lerp(0.75, 0.6, k)], [0, 0.13, 0]);
    if (t > hit) addShake(c, t, 1.2 * Math.exp(-(t - hit) * 6), 2);
    return { bloom: 0.2, exposure: 1.05 };
  }, alt(t) { place(c, [0.02, 0.09, 0.42], [0, 0.07, 0.15]); } };
}

// ============ 2: holes save clay and weight — solid vs cored on a balance ============
function s_balance({ makeStage }) {
  const scene = studio(makeStage, [0x2a2420, 0x3a322a, 0x4a4036, 0x2a2420], 0x3a3028);
  const bl = balance(); scene.add(bl); const s1 = brick(false), s2 = brick(true); scene.add(s1, s2);
  const t1 = textPlate('SOLID', 0.12, 0.034, '#ffffff', '#5a3a2a'), t2 = textPlate('HOLES', 0.12, 0.034, '#ffffff', '#c8601a'); t1.visible = t2.visible = false;   // tiny plates got cut at the frame edge -> the LESS CLAY label carries it
  const c = hi(cam(32)); const T = D(2);
  return { scene, camera: c, update(t) {
    bl.tilt(-0.16 * easeOut(range(t, 0.2, 1.0)) * (1 + 0.15 * Math.exp(-Math.max(0, t - 1) * 4) * Math.sin(t * 12)));
    bl.updateMatrixWorld(true);
    [s1, s2].forEach((s, i) => { const p = bl.pans[i].children[1].getWorldPosition(V()); s.position.set(p.x, p.y + 0.008 + BH / 2, p.z); s.rotation.y = 0.3; });
    t1.position.set(s1.position.x, s1.position.y + 0.11, 0.05); t2.position.set(s2.position.x, s2.position.y + 0.11, 0.05);
    const k = easeInOut(t / T); place(c, [lerp(0.15, 0.05, k), lerp(0.75, 0.7, k), lerp(2.3, 2.05, k)], [0, 0.4, 0]);
    t1.lookAt(c.position); t2.lookAt(c.position);
    return { bloom: 0.2, exposure: 1.05 };
  }, alt(t) { place(c, [0.5, 0.55, 1.3], [0.2, 0.38, 0]); t2.lookAt(c.position); t1.lookAt(c.position); } };
}

// kiln x-ray stage: dark red, glowing coils
function kilnStage(makeStage) { const scene = makeStage({ shadowSize: 1 }); hideShadowFloor(scene); skyTo(scene, 0x1a0602, 0x2a0a04, 0x3a1006, 0x120402); scene.environmentIntensity = 0.2;
  for (let i = 0; i < 9; i++) for (const y of [-0.11, 0.11]) { const g = glow(0xff5a1a, 0.05); g.position.set((i - 4) * 0.05, y, -0.08); scene.add(g); }
  return scene; }

// ============ 3: in the kiln a solid brick stays raw in the middle (heat cross-section) ============
function s_raw({ makeStage }) {
  const scene = kilnStage(makeStage); const sl = heatSlice(false); scene.add(sl);
  const c = hi(cam(30)); const T = D(3);
  return { scene, camera: c, update(t) {
    sl.heat(0.034 * easeOut(range(t, 0.1, T * 0.9)));
    const k = easeInOut(t / T); place(c, [lerp(0.04, 0.0, k), 0.0, lerp(1.0, 0.85, k)], [0, 0, 0]);
    return { bloom: 0.45, exposure: 1.0 };
  }, alt(t) { place(c, [0.0, 0.0, 0.6], [0, 0, 0]); } };
}

// ============ 4: holes let the heat in — it bakes evenly ============
function s_even({ makeStage }) {
  const scene = kilnStage(makeStage); const sl = heatSlice(true); scene.add(sl);
  const c = hi(cam(30)); const T = D(4);
  return { scene, camera: c, update(t) {
    sl.heat(0.034 * easeOut(range(t, 0.05, T * 0.8)));
    const k = easeInOut(t / T); place(c, [lerp(-0.04, 0.0, k), 0.0, lerp(1.0, 0.85, k)], [0, 0, 0]);
    return { bloom: 0.45, exposure: 1.0 };
  }, alt(t) { place(c, [0.0, 0.0, 0.6], [0, 0, 0]); } };
}

// ============ 5: wet mortar squeezes into the holes and sets like pins (x-ray section) ============
function s_mortar({ makeStage }) {
  const scene = xrayStage(makeStage); const ms = mortarSection(); scene.add(ms);
  const c = hi(cam(30)); const T = D(5);
  return { scene, camera: c, update(t) {
    const press = easeInOut(range(t, 0.1, 0.8)); ms.set(press, easeOut(range(t, 0.6, T * 0.85)));
    const k = easeInOut(t / T); place(c, [lerp(0.35, 0.2, k), lerp(0.3, 0.2, k), lerp(0.95, 0.8, k)], [0, 0.08, 0]);
    return { bloom: 0.5, exposure: 1.0 };
  }, alt(t) { place(c, [0.0, 0.09, 0.65], [0, 0.08, 0]); } };
}

// ============ 6: the wall locks together — a swinging beam hits it, it holds ============
function s_lock({ makeStage }) {
  const scene = sunny(makeStage); floorPlane(scene, 0x9a8a78);
  const w = wall(12, 6); scene.add(w);
  const beam = new THREE.Group(); const log = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.9, 20), std(0x7a5a3a, { roughness: 0.9 })); log.rotation.x = Math.PI / 2; log.position.y = -1.2; log.castShadow = true; beam.add(log);
  for (const x of [-0.04, 0.04]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 1.2, 6), std(0xc8b890)); r.position.set(x, -0.6, 0); beam.add(r); }
  beam.position.set(0, 1.85, 0.62); scene.add(beam);
  const ok = check(true, 0.2); scene.add(ok);
  const c = hi(cam(34)); const T = D(6), hit = 0.45;
  return { scene, camera: c, update(t) {
    beam.rotation.x = t < hit ? lerp(0.9, 0.12, easeIn(t / hit)) : 0.12 + 0.35 * Math.sin((t - hit) * 4) * Math.exp(-(t - hit) * 1.5);
    w.position.z = t > hit ? -0.004 * Math.exp(-(t - hit) * 10) * Math.cos((t - hit) * 40) : 0;
    ok.position.set(0.25, 0.75, 0.3); ok.scale.setScalar(Math.max(0.001, kf(t, [[hit + 0.3, 0], [hit + 0.5, 1.2], [hit + 0.65, 1]])));
    const k = easeInOut(t / T); place(c, [lerp(2.2, 1.9, k), lerp(1.0, 0.9, k), lerp(3.0, 2.7, k)], [0, 0.45, 0.1]);
    if (t > hit) addShake(c, t, 2.5 * Math.exp(-(t - hit) * 7), 5);
    return { bloom: 0.2, exposure: 1.05 };
  } };
}

// ============ 7: factories push clay through a die with rods, then wire-cut it ============
function s_extrude({ makeStage }) {
  const scene = studio(makeStage, [0x8ab0c8, 0xb8cede, 0xe0e8ee, 0x8ab0c8], 0x9aa4ae);
  const ex = extruder(); scene.add(ex);
  const c = hi(cam(32)); const T = D(7);
  return { scene, camera: c, update(t) {
    ex.update(t);
    const k = easeInOut(t / T); place(c, [lerp(1.5, 1.25, k), lerp(1.3, 1.2, k), lerp(1.3, 1.1, k)], [lerp(0.1, 0.2, k), 0.95, 0]);
    return { bloom: 0.2, exposure: 1.0 };
  }, alt(t) { place(c, [1.0, 1.1, 0.6], [0.1, 0.96, 0]); } };
}

// ============ 8: end — a builder looks at a cored brick in his hands in front of a wall (loops to the question) ============
function s_end({ makeStage }) {
  const scene = sunny(makeStage); skyTo(scene, 0x4a70b8, 0xf0b080, 0xffd8a8, 0xa89a88); floorPlane(scene, 0x9a8a78);
  const w = wall(22, 10); w.position.set(0, 0, -1.2); scene.add(w);
  const p = DAD(); scene.add(p.root); p.root.position.set(0, 0, 0);
  p.root.rotation.y = 0.35;
  const key = faceKey(scene, p, 2.2, 0xffe0c0);
  const isK = CL.look.includes('kimodo');
  const c = hi(cam(32)); const T = D(8);
  return { scene, camera: c, update(t) {
    p.tick(t); p.setPose({ clip: CL.look, from: isK ? 0.4 : 0.3, speed: 1.0 });
    p.root.updateMatrixWorld(true);
    const rh = p.B.RightHand.getWorldPosition(V()), rf = p.B.RightForeArm.getWorldPosition(V()); const fw = rh.clone().sub(rf).normalize();
    
    
    live(p, { brow: 0.45, smile: 0.35, look: [0.05, 0.0] }, t, 4); key();
    const h = p.headPos(), k = easeInOut(t / T);
    place(c, [h.x + lerp(0.6, 0.4, k), h.y - 0.1, h.z + lerp(2.1, 1.8, k)], [h.x + 0.05, h.y - 0.3, h.z]);
    return { bloom: 0.25, exposure: 1.05, dof: { focus: c.position.distanceTo(h), aperture: 0.0012, maxblur: 0.006 } };
  }, alt(t) { const h = p.headPos(); place(c, [h.x - 0.8, h.y - 0.1, h.z + 1.6], [h.x, h.y - 0.25, h.z]); } };
}

const FN = [s_hook, s_heavy, s_balance, s_raw, s_even, s_mortar, s_lock, s_extrude, s_end];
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
