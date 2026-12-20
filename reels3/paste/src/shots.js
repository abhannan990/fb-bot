// "Striped Toothpaste" — How It's Made (Factory Inside 3D). Real MakeHuman grandma moved ONLY by mocap (Kimodo / Quaternius).
// Look: cobalt-blue tiled bathroom + navy x-ray + bright white factory with blue accents; red/white/blue paste.
// Framing rule (16 Dec clarity audit): every subject sits in the TOP 60% of the frame (captions live at 66%) -> hi(c).
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { tube, ribbon, toothbrush, bathroom, fillLine, nozzle, jaws, factoryHall, arrow, pasteColumn, std, box, cyl, glow, TL, TR } from './pasteprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place as place0, shake } from './anim.js';
const place = (c, pos, look, roll = 0) => { c.userData.look = look; place0(c, pos, look, roll); };
import { BEATS, CAPS, WORD } from './timing.js';

const WANT = {
  look: ['kimodo/bw_look', 'kimodo/explain', 'quaternius/q_Idle_Talking_Loop'],
};
await document.fonts.load('900 40px Lab');
await loadCast(['real_grandma'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }
console.warn('paste clips', JSON.stringify(CL));

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [-0.3, B(1) - 0.05, 'HOW IS IT STRIPED?', 56, 12],
  [Wd('nothing', 'l2', B(1) + 0.1), B(2) - 0.05, 'NO MIXER', 96, 12],
  [Wd('already', 'l3', B(2) + 0.5), B(3) - 0.05, 'STRIPES INSIDE', 64, 12],
  [Wd('upside', 'l4', B(3) + 0.8), B(4) - 0.05, 'UPSIDE DOWN', 76, 12],
  [Wd('nozzle', 'l5', B(4) + 0.5), B(5) - 0.05, 'ONE NOZZLE', 82, 12],
  [Wd('heat', 'l6', B(5) + 0.5), B(6) - 0.05, 'HEAT SEAL', 90, 12],
  [Wd('thick', 'l7', B(6) + 0.6), B(7) - 0.05, 'TOO THICK TO MIX', 56, 12],
  [Wd('stripes', 'l8', B(7) + 1.6), DURATION + 1, 'STILL STRIPED', 64, 50],
];

const GMA = () => makeReal({ who: 'real_grandma', height: 1.62, idle: [0.4, 0.3], iris: 0x4a5a6a });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, sd = 1) {
  const R = s => Math.sin(t * (1.3 + s) + sd * 7.1) * Math.sin(t * (0.7 + s * 0.4) + sd);
  const dart = Math.floor(t * 1.4 + sd) % 3, lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + sd * 0.37) % 2.9, [1.2])) });
}
const hi = (c, px = 150) => { c.setViewOffset(720, 1280, 0, px, 720, 1280); return c; };
const addShake = (c, t, amp, sd = 0) => { const s = shake(t, amp, sd); c.position.x += s[0] * 0.2; c.position.y += s[1] * 0.2; c.position.z += s[2] * 0.2; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.0, col = 0xfff0e0) => { const l = new THREE.PointLight(col, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.35, h.y + 0.2, h.z + 0.8); }; };
function xrayStage(makeStage) { const scene = makeStage({ shadowSize: 1, sunDir: [1, 4, 3], sun: 2.4 }); hideShadowFloor(scene); skyTo(scene, 0x06142e, 0x0c2550, 0x16387a, 0x06142e); scene.environmentIntensity = 0.6; return scene; }
const bath = makeStage => { const scene = makeStage({ shadowSize: 1.2, sunDir: [1.2, 4, 3], sun: 2.4 }); hideShadowFloor(scene); skyTo(scene, 0xe8eef6, 0xe8eef6, 0xe8eef6, 0xe8eef6); bathroom(scene); return scene; };
const factory = makeStage => { const scene = makeStage({ shadowSize: 1.2, sunDir: [1.5, 5, 3], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, 0xf4f6f8, 0xf4f6f8, 0xf4f6f8, 0xdfe4ea); factoryHall(scene); return scene; };

// a brush on the counter right of the sink + a capless tube nozzle-down above its head (tube body leaves the frame top-left,
// so it reads as held) + the striped ribbon laying onto the bristles. Returns {grow(k), tb, look}
const BR = [0.33, 0.9, 0.06];
function squeezeSet(scene, flat = 1, pinch = [0.5, 0]) {
  const br = toothbrush(); br.position.set(...BR); scene.add(br);
  const t = tube({ flat }); t.userData.cap.visible = false; t.userData.shape(flat, pinch);
  const th = Math.PI + 0.55, dir = V(Math.sin(-th) * -1, Math.cos(th), 0);   // local +y (nozzle) in world
  const nd = V(-Math.sin(th), Math.cos(th), 0);
  const tip = V(BR[0] + 0.068, BR[1] + 0.036, BR[2]);
  t.rotation.z = th; t.position.copy(tip.clone().sub(nd.clone().multiplyScalar(0.02))); scene.add(t);
  const top = BR[1] + 0.0235;
  const rb = ribbon([[tip.x, tip.y, tip.z], [tip.x + 0.002, tip.y - 0.008, tip.z], [BR[0] + 0.072, top + 0.002, BR[2]], [BR[0] + 0.062, top, BR[2]], [BR[0] + 0.05, top + 0.0005, BR[2]], [BR[0] + 0.044, top + 0.001, BR[2]]], 0.0047);
  scene.add(rb);
  return { t, rb, look: [BR[0] + 0.06, BR[1] + 0.03, BR[2]] };
}

// ============ 0: hook — a striped ribbon squeezes out onto a toothbrush ============
function s_hook({ makeStage }) {
  const scene = bath(makeStage); const S = squeezeSet(scene);
  const c = hi(cam(32)); const T = D(0);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0, T * 0.6)); S.rb.userData.grow(0.25 + 0.75 * k); S.t.userData.shape(1, [0.55, 0.45 * k]);
    const L = S.look, e = easeOut(range(t, 0, 1.1)), a = lerp(1.1, 0.2, e), d = lerp(0.2, 0.13, e);   // fast swing-in: the hook must move in second 1
    place(c, [L[0] + Math.sin(a) * d, L[1] + lerp(0.08, 0.035, e), L[2] + Math.cos(a) * d], L);
    return { bloom: 0.08, exposure: 0.82 };
  } };
}

// ============ 1: nothing mixes in the cap — x-ray of the neck, stripes run straight through ============
function s_cap({ makeStage }) {
  const scene = xrayStage(makeStage);
  const t = tube({ xray: 1 }); t.userData.cap.visible = false; t.rotation.z = -Math.PI / 2; t.position.set(0, 1, 0); scene.add(t);
  const np = t.userData.neckPaste; np.scale.y = 0.036; np.position.y = -0.012;
  const tipX = 0.022;
  const rb = ribbon([[tipX, 1, 0], [tipX + 0.02, 1, 0], [tipX + 0.04, 0.997, 0], [tipX + 0.06, 0.99, 0], [tipX + 0.075, 0.978, 0]], 0.0058); scene.add(rb);
  const c = hi(cam(32)); const T = D(1);
  return { scene, camera: c, update(tt) {
    rb.userData.grow(0.15 + 0.85 * easeOut(tt / T));
    const k = easeInOut(tt / T); place(c, [lerp(0.03, 0.05, k), 1.03, lerp(0.17, 0.14, k)], [0.02, 1.0, 0]);
    return { bloom: 0.3, exposure: 1.1 };
  }, alt(tt) { place(c, [0.0, 1.06, 0.12], [0.015, 1.0, 0]); } };
}

// ============ 2: the stripes are already inside — the printed tube turns see-through ============
function s_inside({ makeStage }) {
  const scene = xrayStage(makeStage);
  const t = tube(); t.rotation.z = -0.3; t.position.set(0.02, 1.08, 0); scene.add(t);
  const c = hi(cam(32)); const T = D(2);
  return { scene, camera: c, update(tt) {
    t.userData.xray(easeInOut(range(tt, 0.15, 0.7))); t.rotation.y = 0.5 + tt * 0.35;
    t.updateMatrixWorld(true); const M = t.localToWorld(V(0, -TL * 0.45, 0));
    const k = easeInOut(tt / T); place(c, [M.x + lerp(0.03, 0.0, k), M.y + 0.02, lerp(0.5, 0.44, k)], [M.x, M.y, 0]);
    return { bloom: 0.3, exposure: 1.1 };
  }, alt(tt) { const M = t.localToWorld(V(0, -TL * 0.2, 0)); place(c, [M.x + 0.1, M.y + 0.03, 0.26], [M.x, M.y, 0]); } };
}

// ============ 3: factories fill tubes upside down, through the open end ============
const SLOT = 0.9 + 0.08 + TL;   // open end height of a tube standing cap-down in its puck
function s_line({ makeStage }) {
  const scene = factory(makeStage); const fl = fillLine(); scene.add(fl);
  const nz = nozzle(); nz.position.set(0, SLOT + 0.03, fl.userData.R); scene.add(nz);
  const c = hi(cam(32)); const T = D(3), n = fl.userData.n;
  return { scene, camera: c, update(tt) {
    const step = Math.floor(tt / 0.8), f = easeInOut(range(tt % 0.8, 0.45, 0.8)); fl.userData.rot.rotation.y = (step + f) * Math.PI * 2 / n;
    nz.position.y = SLOT + 0.03 - 0.06 * Math.sin(Math.PI * range(tt % 0.8, 0.05, 0.42));
    const k = easeInOut(tt / T); place(c, [lerp(0.35, 0.25, k), lerp(1.35, 1.3, k), lerp(0.95, 0.85, k)], [0, 1.05, 0.3]);
    return { bloom: 0.15, exposure: 1.0 };
  }, alt(tt) { place(c, [-0.3, 1.32, 0.95], [0, 1.08, 0.3]); } };
}

// ============ 4: one nozzle pumps every colour in, side by side — x-ray tube fills bottom-up ============
function s_fill({ makeStage }) {
  const scene = factory(makeStage);
  const puck = cyl(0.026, 0.026, 0.05, std(0x2c6fd8, { roughness: 0.4 })); puck.position.set(0, 0.925, 0); scene.add(puck);
  scene.add(box(0.3, 0.04, 0.3, std(0xc8d0d8, { metalness: 0.85, roughness: 0.25 }), 0, 0.88, 0));
  const t = tube({ flat: 0, xray: 1 }); t.rotation.x = Math.PI; t.position.set(0, 0.98, 0); scene.add(t);
  const col = t.userData.col; col.rotation.set(Math.PI, 0.8, 0); col.position.y = -0.007;
  const nz = nozzle(); scene.add(nz);
  const c = hi(cam(32)); const T = D(4);
  return { scene, camera: c, update(tt) {
    const k = easeInOut(range(tt, 0.1, T - 0.1)); col.scale.y = Math.max(0.002, TL * 0.95 * k);
    nz.position.set(0, 0.98 + 0.007 + TL * 0.95 * k + 0.002, 0);
    const m = easeInOut(tt / T); place(c, [lerp(0.18, 0.12, m), lerp(1.08, 1.12, m), lerp(0.42, 0.36, m)], [0, lerp(1.02, 1.08, m), 0]);
    return { bloom: 0.15, exposure: 1.0 };
  }, alt(tt) { const y = 0.98 + TL * 0.95 * easeInOut(range(tt, 0.1, T - 0.1)); place(c, [-0.12, y + 0.07, 0.24], [0, y - 0.01, 0]); } };
}

// ============ 5: then the end is heat-sealed shut — hot jaws clamp and crimp ============
function s_seal({ makeStage }) {
  const scene = factory(makeStage);
  const puck = cyl(0.026, 0.026, 0.05, std(0x2c6fd8, { roughness: 0.4 })); puck.position.set(0, 0.925, 0); scene.add(puck);
  scene.add(box(0.3, 0.04, 0.3, std(0xc8d0d8, { metalness: 0.85, roughness: 0.25 }), 0, 0.88, 0));
  const t = tube({ flat: 0 }); t.rotation.x = Math.PI; t.position.set(0, 0.98, 0); scene.add(t);
  const j = jaws(); j.rotation.y = Math.PI / 2; j.position.set(0, 0.98 + TL - 0.035, 0); scene.add(j);
  const c = hi(cam(32)); const T = D(5);
  return { scene, camera: c, update(tt) {
    const close = kf(tt, [[0, 0.05], [0.35, 0.004], [T - 0.45, 0.004], [T - 0.1, 0.05]]), heat = kf(tt, [[0.3, 0], [0.5, 1], [T - 0.5, 1], [T - 0.2, 0.2]]);
    j.userData.set(close, heat); t.userData.shape(easeInOut(range(tt, 0.15, 0.55)));
    const m = easeInOut(tt / T); place(c, [lerp(0.3, 0.24, m), 1.24, lerp(0.42, 0.36, m)], [0, 1.08, 0]);
    return { bloom: 0.35, exposure: 1.0 };
  }, alt(tt) { place(c, [-0.16, 1.22, 0.24], [0, 1.12, 0]); } };
}

// ============ 6: so thick it slides like a plug — squeeze, every stripe moves together ============
function s_plug({ makeStage }) {
  const scene = xrayStage(makeStage); const G = new THREE.Group(); G.position.set(0, 1, 0); G.rotation.z = 0.95; scene.add(G);
  const t = tube({ xray: 1 }); t.userData.cap.visible = false; t.rotation.z = -Math.PI / 2; G.add(t);
  const np = t.userData.neckPaste; np.scale.y = 0.036; np.position.y = -0.012;
  const tipX = 0.022;
  const rb = ribbon([[tipX, 0, 0], [tipX + 0.03, 0, 0], [tipX + 0.06, -0.002, 0], [tipX + 0.085, -0.01, 0], [tipX + 0.1, -0.025, 0]], 0.0058); G.add(rb);
  const arrows = [0, 1, 2].map(i => { const a = arrow(0xffd21a); a.scale.setScalar(0.025); G.add(a); return a; });
  const c = hi(cam(32)); const T = D(6);
  return { scene, camera: c, update(tt) {
    const k = easeInOut(range(tt, 0.2, T - 0.2));
    t.userData.shape(1, [lerp(0.85, 0.45, k), 0.55 * Math.min(1, tt * 3)]);
    rb.userData.grow(0.05 + 0.95 * k);
    arrows.forEach((a, i) => { a.position.set(-0.1 + 0.06 * k, (i - 1) * 0.024, 0.03); });
    const m = easeInOut(tt / T); place(c, [lerp(0.0, -0.02, m), 0.99, lerp(0.46, 0.4, m)], [-0.01, 0.985, 0]);
    return { bloom: 0.3, exposure: 1.1 };
  }, alt(tt) { place(c, [0.08, 1.1, 0.24], [0.03, 1.07, 0]); } };
}

// ============ 7: end — grandma at the sink; the nearly-empty flat tube still squeezes out stripes (loops to line 1) ============
function s_end({ makeStage }) {
  const scene = bath(makeStage); const S = squeezeSet(scene, 1, [0.6, 0.9]);
  const p = GMA(); scene.add(p.root); p.root.position.set(-0.15, 0, 0.42); p.root.rotation.y = 0.5;
  const key = faceKey(scene, p, 2.0, 0xffe8d0);
  const isK = CL.look.includes('kimodo');
  const c = hi(cam(32)); const T = D(7);
  return { scene, camera: c, update(tt) {
    p.tick(tt); p.setPose({ clip: CL.look, from: isK ? 0.3 : 0.3, speed: 1.0 });
    live(p, { brow: 0.4, smile: 0.4, look: [0.1, -0.05] }, tt, 3); key();
    S.rb.userData.grow(0.1 + 0.9 * easeOut(range(tt, T * 0.34, T * 0.66)));
    const h = p.headPos(), k = easeInOut(tt / T);
    place(c, [h.x + lerp(0.7, 0.55, k), h.y - 0.05, h.z + lerp(1.7, 1.5, k)], [h.x + 0.05, h.y - 0.25, h.z]);
    return { bloom: 0.1, exposure: 0.85, dof: { focus: c.position.distanceTo(h), aperture: 0.001, maxblur: 0.005 } };
  }, alt(tt) { const L = S.look; place(c, [L[0] + Math.sin(0.35) * 0.14, L[1] + 0.04, L[2] + Math.cos(0.35) * 0.14], L); } };
}

const FN = [s_hook, s_cap, s_inside, s_line, s_fill, s_seal, s_plug, s_end];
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
