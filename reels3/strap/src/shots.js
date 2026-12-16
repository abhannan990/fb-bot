// "The Helmet Strap That Could Break Your Neck" - Military reel with a REAL MakeHuman soldier (15 Dec 2026).
// Look: rainy night in a Normandy foxhole, a drifting parachute flare as the warm key light, cold moon rim, hedgerow
// silhouettes against the fire glow, teal/warm night grade, khaki stencil-tag labels. Motion: real mocap (CMU idle +
// Kimodo typed clips st_duck / st_peek when present), anticipation turns, camera shake on every shell.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { m1Helmet, foxholeWorld, blastFX, windLines, neckSpine, t1Buckle, dirtRain } from './trenchkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

await loadCast(['real_dad'], { st_duck: './assets/kimodo/st_duck.bvh', st_peek: './assets/kimodo/st_peek.bvh' });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.35, DURATION - 0.05, DURATION, DURATION + 1]];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('strap', 'l1', 0.8), B(1) - 0.05, 'THIS STRAP', 64],
  [Wd('1944', 'l2', B(1) + 0.9), B(2) - 0.05, 'FRANCE 1944', 60],
  [Wd('tight', 'l3', B(2) + 1.6), B(3) - 0.05, 'BUCKLED TIGHT', 56, 6],
  [Wd('sail', 'l5', B(4) + 2.2), B(5) - 0.05, 'LIKE A SAIL', 60],
  [Wd('snap', 'l6', B(5) + 3.0), B(6) - 0.05, 'NECK AT RISK', 56],
  [Wd('open', 'l7', B(6) + 3.2), B(7) - 0.05, 'LEFT OPEN', 64],
  [Wd('pops', 'l8', B(7) + 2.2), B(8) - 0.05, 'T-1 RELEASE', 60],
  [Wd('buckle', 'l9', B(8) + 0.6), DURATION - 0.1, 'BUCKLE IT?', 62],
];

// ---------- motion helpers ----------
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const antic = (u, back = 0.12, s = 1.6) => u <= 0 ? 0 : u < 0.25 ? -back * Math.sin(u / 0.25 * Math.PI / 2) : -back + (1 + back) * backOut((u - 0.25) / 0.75, s);
function turn(t, keys) { let yaw = 0, pit = 0, py = 0, pp = 0;
  for (const [t0, y, p, dur = 0.45] of keys) { if (t < t0) break; const k = antic(range(t, t0, t0 + dur), 0.1, 1.4); yaw = py + (y - py) * k; pit = pp + (p - pp) * k; py = y; pp = p; }
  return [yaw, pit]; }
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + R(0.9) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.7, [2.2])) });
}

// ---------- the soldier in his foxhole ----------
const SOL_Y = -1.18;   // feet in the hole: chest and head above the parapet
function soldier({ open = false } = {}) {
  const p = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x4a5a6a });
  // the dark casual suit becomes an olive-khaki M1941 field jacket (keep the cloth folds of the texture, re-tint them)
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#9c9468'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(!open);
  p.root.position.set(0, SOL_Y, 0); p.root.rotation.y = 0;   // faces +z = toward the enemy hedgerows
  return { p, h };
}
function pose(S, t, { yaw = 0, pitch = 0, lean = 0, clip = null, from = 0, speed = 1 } = {}) {
  const p = S.p; p.tick(t); p.useClip(clip, from, speed);
  p.setPose({ ...RELAX, spine: [lean, yaw * 0.25, 0], chest: [Math.sin(t * 2.6) * 0.025, yaw * 0.35, 0], neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function world(makeStage, opt) {
  const scene = makeStage({ shadowSize: 4, sunDir: [-6, 8, -10], sun: 0.5 }); const F = foxholeWorld(scene, opt); return { scene, F };
}
const NIGHT = (o = {}) => ({ exposure: 1.15, bloom: 0.8, ...o });

// ============ 0: hook - macro on the buckle under his chin, flare glints, pull out as a shell lands ============
function s_hook({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root);
  F.boom(1.15, V(-6, 0, 26), 1.6, 70);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    F.update(t); const [yaw, pit] = turn(t, [[0.2, -0.15, 0.08], [1.2, 0.35, 0.0, 0.3]]); pose(S, t, { yaw, pitch: pit });
    live(S.p, { brow: -0.3 - 0.4 * range(t, 1.2, 1.5), wide: 0.4 * range(t, 1.2, 1.4), look: [yaw, -0.1] }, t, 1); S.h.glow(0.55 * (0.5 + 0.5 * Math.sin(t * 7)) * (1 - range(t, 1.1, 1.4)));
    const h = S.p.headPos(), k = easeOut(range(t, 0, 1.15)), k2 = easeOut(range(t, 1.15, D(0)));
    const pos = V(h.x + lerp(0.3, 0.2, k) + 0.12 * k2, h.y - 0.06 + 0.03 * k2, h.z + lerp(0.75, 0.55, k) + 0.35 * k2), look = V(h.x, h.y - 0.12 + 0.04 * k2, h.z);
    place(c, pos.toArray(), look.toArray()); addShake(c, t, 1 + 6 * Math.exp(-Math.max(0, t - 1.15) * 4) * (t > 1.15 ? 1 : 0), 1);
    return NIGHT({ dof: { focus: pos.distanceTo(look), aperture: 0.004, maxblur: 0.014 }, flash: t > 1.15 && t < 1.25 ? [255, 190, 120, 0.25] : null });
  } };
}

// ============ 1: France 1944, night, shells walking closer - crane down to the foxhole ============
function s_night({ makeStage, o }) {   // o.front (long video): face-on view lit by the shell flashes, not the back of the helmet
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root);
  const d = D(1); [[0.3, -9, 34, 2.4], [1.3, 7, 26, 2.6], [2.2, -3, 18, 2.8], [d - 0.35, 2.5, 12, 3.0]].forEach(([t0, x, z, s]) => F.boom(t0, V(x, 0, z), s, 90));
  const c = cam(34);
  return { scene, camera: c, update(t) {
    F.update(t); const [yaw, pit] = turn(t, [[0.4, -0.5, -0.05], [1.4, 0.45, 0], [2.3, -0.2, 0.05, 0.3]]); pose(S, t, { yaw, pitch: o && o.front ? pit + 0.12 : pit });
    live(S.p, { brow: -0.4, worry: 0.3, look: [yaw, 0] }, t, 2);
    const k = easeInOut(range(t, 0, d)), h = S.p.headPos(); if (o && o.front) place(c, [h.x + lerp(0.38, 0.26, k), h.y - lerp(0.13, 0.1, k), h.z + lerp(0.95, 0.72, k)], [h.x, h.y + 0.02, h.z]);   // below eye level so the brim never hides the eyes else place(c, [h.x - lerp(0.3, 0.2, k), h.y + lerp(0.12, 0.06, k), h.z - lerp(1.0, 0.65, k)], [h.x + 1.2, h.y - 0.1, h.z + 10]); addShake(c, t, 2.5 + 3 * Math.exp(-((t - 2.2) ** 2) * 30), 2);
    return NIGHT({ exposure: o && o.front ? 1.45 : 1.2 });
  } };
}

// ============ 2: strap buckled tight under the chin - slow orbit, the webbing glows a moment ============
function s_tight({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root);
  const c = cam(28);
  return { scene, camera: c, update(t) {
    F.update(t + 3); pose(S, t, { yaw: 0.25 + Math.sin(t * 0.8) * 0.12, pitch: -0.08 });
    live(S.p, { brow: -0.25, look: [0.3, 0.1] }, t, 3);
    S.h.glow(0.35 * range(t, 1.2, 1.6) * (1 - range(t, 2.6, 3.2)));
    const h = S.p.headPos(), k = easeInOut(range(t, 0, D(2))), a = lerp(1.15, 0.6, k);
    const pos = [h.x + Math.sin(a) * 0.7, h.y - 0.06, h.z + Math.cos(a) * 0.7]; place(c, pos, [h.x, h.y - 0.08, h.z - 0.02]); addShake(c, t, 1, 3);
    return NIGHT({ dof: { focus: 0.55, aperture: 0.003, maxblur: 0.012 } });
  } };
}

// ============ 3: a big blast throws a wall of air - he ducks (typed mocap), debris + shock shell ============
let DUCKP = 0; const SHAX = new THREE.Vector3(...(new URLSearchParams(location.search).get('shax') || '0,0,1').split(',').map(Number)).normalize(); let SHDROP = +(new URLSearchParams(location.search).get('shd') || -0.3);   /* 16 Dec: lifts the head a little out of the hunched shoulders so the helmet rim stays clear of them */
function s_blast({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root);
  const bp = V(1.6, 0, 6.5), tb = 0.55; F.boom(tb, bp, 1.5, 160); const X = blastFX(scene, bp.clone().add(V(0, 0.4, 0))); const DR = dirtRain(scene, V(0.1, 0.45, -0.35), { n: 160, r: 0.55 });
  const c = cam(32), duck = !!CLIPS.st_duck;
  return { scene, camera: c, update(t) {
    F.update(t + 6); X.update(t - tb); DR.update(t - tb - 0.15);
    if (duck) { pose(S, t, { clip: 'st_duck', from: 1.4, speed: 1.0, pitch: DUCKP }); for (const [n, sx] of [['LeftShoulder', 1], ['RightShoulder', -1]]) { const b = S.p.B[n]; if (b) b.rotateOnAxis(SHAX, SHDROP * sx); } } else { const [yaw, pit] = turn(t, [[0.1, 0.1, -0.1], [tb + 0.05, -0.35, 0.15, 0.25]]); pose(S, t, { yaw, pitch: pit, lean: -0.15 * range(t, tb, tb + 0.3) }); }
    live(S.p, { wide: range(t, tb, tb + 0.12), brow: 0.7 * range(t, tb, tb + 0.2), jaw: 0.25 * range(t, tb, tb + 0.15), blink: range(t, tb + 0.05, tb + 0.12) * (1 - range(t, tb + 0.35, tb + 0.5)) }, t, 4);
    const h = S.p.headPos(); /* 16 Dec: fixed cameras above the hole (head-relative ones went into the mud when he ducked to y -0.46) */
    if (t < tb + 0.05) place(c, [h.x - 0.18, 0.42, h.z - 0.5], [h.x + 0.3, -0.35, h.z + 3]); else place(c, [-0.42, 0.52, 0.02], [0.0, lerp(-0.05, -0.38, range(t, tb, tb + 0.6)), 0.58]);
    addShake(c, t, 1.5 + 8 * Math.exp(-Math.max(0, t - tb) * 3) * (t > tb ? 1 : 0), 5);
    return NIGHT({ bloom: 1.0, flash: t > tb && t < tb + 0.12 ? [255, 220, 170, 0.55] : t > tb && t < tb + 0.3 ? [255, 150, 70, 0.18] : null });
  } };
}

// ============ 4: slow motion - air catches the brim like a sail and tips the helmet back ============
function s_sail({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root);
  const WL = windLines(90); scene.add(WL); const c = cam(30); const d = D(4);
  return { scene, camera: c, update(t) {
    F.update(t * 0.25 + 9);   // slow motion: rain + flare flicker crawl
    const k = easeInOut(range(t, 0.6, d - 0.4));
    pose(S, t * 0.25, { yaw: 0, pitch: 0.6 * k });
    S.h.tip(k * 0.7); live(S.p, { wide: 0.6, brow: 0.6, jaw: 0.2, look: [0, -0.2] }, t * 0.25, 5);
    const h = S.p.headPos(); S.p.root.updateMatrixWorld(true); const hb = S.h.shell.getWorldPosition(V());
    WL.update(t, V(h.x, hb.y - 0.03, h.z), hb.y - 0.005, 1);
    place(c, [h.x + 0.85, h.y + 0.05, h.z + 0.25], [h.x, h.y + 0.02, h.z + 0.05]); addShake(c, t, 0.6, 6);
    return NIGHT({ dof: { focus: 0.85, aperture: 0.0025, maxblur: 0.012 } });
  } };
}

// ============ 5: x-ray - strap locked, the head goes with it; the neck vertebrae flash red ============
function s_neck({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier(); scene.add(S.p.root); S.p.xray(0x7fe8ff);
  const sp = neckSpine(S.p); scene.add(sp); S.h.glow(0.6); const c = cam(30); const d = D(5), tHead = Wd('head', 'l6', B(5) + 2.0) - B(5), tSnap = Wd('snap', 'l6', B(5) + 5.0) - B(5);
  return { scene, camera: c, update(t) {
    F.update(t + 12);
    const bump = (a, up, down) => t < a ? 0 : t < a + up ? easeOut((t - a) / up) : 1 - easeInOut(clamp((t - a - up) / down));
    const yank = Math.max(bump(tHead, 0.22, 1.2), bump(tSnap - 0.1, 0.18, 1.0));
    pose(S, t, { pitch: 0.8 * clamp(yank), lean: -0.1 * yank });
    S.h.tip(0.5 * yank); S.p.root.updateMatrixWorld(true); sp.update(Math.max(clamp(yank * 1.3), 1.4 * bump(tSnap - 0.05, 0.1, 1.2)), t);
    const h = S.p.headPos(), k = easeOut(range(t, 0, d));
    if (t < d * 0.5) place(c, [h.x + lerp(0.75, 0.62, k), h.y - 0.12, h.z + 0.2], [h.x, h.y - 0.12, h.z - 0.02]);
    else place(c, [h.x + lerp(0.72, 0.62, k), h.y - 0.1, h.z - lerp(0.05, 0.25, k)], [h.x, h.y - 0.13, h.z - 0.04]);   // in-shot cut: closer, from behind the ear
    addShake(c, t, 1, 7);
    return NIGHT({ exposure: 1.1, bloom: 1.1 });
  } };
}

// ============ 6: veterans leave it hanging open - he peeks over the parapet, straps swinging ============
function s_open({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier({ open: true }); scene.add(S.p.root);
  F.boom(2.2, V(-10, 0, 30), 1.6, 50); const peek = !!CLIPS.st_peek;
  const c = cam(44); const d = D(6);
  return { scene, camera: c, update(t) {
    F.update(t + 15);
    if (peek) pose(S, t, { clip: 'st_peek', from: 0.5, speed: 0.9 }); else { const [yaw, pit] = turn(t, [[0.3, 0.5, 0.05], [1.4, -0.45, 0], [2.6, 0.1, -0.05]]); pose(S, t, { yaw, pitch: pit }); }
    S.h.swing(t, 1); live(S.p, { brow: -0.3, look: [0, 0] }, t, 8);
    const h = S.p.headPos(), k = easeInOut(range(t, 0, d)); const a = lerp(-0.5, 0.45, k);
    place(c, [h.x + Math.sin(a) * 0.6, h.y - 0.1, h.z + Math.cos(a) * 0.6], [h.x, h.y - 0.11, h.z]); addShake(c, t, 1.5, 8);
    return NIGHT({ dof: { focus: 0.75, aperture: 0.0025, maxblur: 0.012 } });
  } };
}

// ============ 7: the T-1 buckle - macro, tension builds, the ball pops out of the socket ============
function s_t1({ makeStage }) {
  const scene = makeStage({ shadowSize: 1, sunDir: [2, 4, 3], sun: 0.6 }); const F = foxholeWorld(scene); scene.environmentIntensity = 1.1;
  const T = t1Buckle(); T.position.set(0, 0.9, 1.3); T.rotation.set(0.1, -0.35, 0.05); scene.add(T);
  const key = new THREE.SpotLight(0xffd8a8, 2.6, 4, 0.5, 0.6, 1.5); const rimL = new THREE.PointLight(0x9fc0ff, 0.6, 2, 2); rimL.position.set(-0.3, 1.0, 1.1); scene.add(rimL); key.position.set(0.4, 1.5, 2.1); key.target = T; scene.add(key);
  const c = cam(26); const d = D(7), tp = Wd('pops', 'l8', B(7) + 2.0) - B(7);
  return { scene, camera: c, update(t) {
    F.update(t + 20);
    const pull = range(t, 0.3, tp), pop = easeOut(range(t, tp, tp + 0.35)); T.set(pull + Math.sin(t * 60) * 0.15 * pull * (t < tp ? 1 : 0), pop);
    const k = easeInOut(range(t, 0, d)); const p0 = T.position;
    place(c, [p0.x + lerp(0.1, 0.05, k), p0.y + 0.07, p0.z + lerp(0.34, 0.27, k)], [p0.x, p0.y, p0.z]); addShake(c, t, 0.5 + (t > tp && t < tp + 0.3 ? 4 : 0), 9);
    return NIGHT({ exposure: 1.2, bloom: 0.9, dof: { focus: 0.32, aperture: 0.005, maxblur: 0.014 } });
  } };
}

// ============ 8: would you buckle it? he looks up into the lens, flare light, rain ============
function s_end({ makeStage }) {
  const { scene, F } = world(makeStage); const S = soldier({ open: true }); scene.add(S.p.root);
  const c = cam(42);
  return { scene, camera: c, update(t) {
    F.update(t + 25); const [yaw, pit] = turn(t, [[0.1, 0.45, 0.05], [0.8, 0.0, -0.05, 0.6]]); pose(S, t, { yaw, pitch: pit });
    S.h.swing(t, 0.6); live(S.p, { brow: 0.2 * range(t, 1.0, 1.6), smile: 0.12 * range(t, 1.2, 1.8), look: [yaw, 0] }, t, 9);
    const h = S.p.headPos(), k = easeOut(range(t, 0, D(8))); place(c, [h.x + 0.05, h.y - 0.07, h.z + lerp(0.72, 0.6, k)], [h.x, h.y - 0.1, h.z]); addShake(c, t, 1.2, 10);
    return NIGHT({ dof: { focus: 0.85, aperture: 0.0022, maxblur: 0.01 } });
  } };
}

const BUILD = [s_hook, s_night, s_tight, s_blast, s_sail, s_neck, s_open, s_t1, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: i === 5 ? [D(5) * 0.5] : [] }));
export const BUILDERS = { s_hook, s_night, s_tight, s_blast, s_sail, s_neck, s_open, s_t1, s_end };
