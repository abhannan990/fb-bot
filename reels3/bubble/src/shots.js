// "Bubble Wrap Was Meant to Be Wallpaper" — How It's Made (Factory Inside 3D). Real MakeHuman woman moved ONLY by mocap
// (Kimodo typed clips / Quaternius), retro sepia 1957 story -> bright clean factory -> x-ray cushion -> loop question.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { bubbleSheet, curtain, retroRoom, greenhouse, mainframe, crate, extruder, holeDrum, rollers, roll, filmMat, std, glow } from './bubbleprops.js';
import { check } from './washprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

// mocap: Kimodo typed clips when they exist, else the closest Quaternius loop
const WANT = { shake: ['kimodo/bw_headshake', 'quaternius/q_Idle_Talking_Loop'], lap: ['kimodo/bw_lappop', 'quaternius/q_Sitting_Talking_Loop'], look: ['kimodo/bw_look', 'quaternius/q_Interact'] };
await loadCast(['real_mom'], []);
const CL = {};
for (const k in WANT) for (const c of WANT[k]) { try { await loadCast([], [c]); CL[k] = c; break; } catch (e) { /* not made yet */ } }

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('1957', 'l2', B(1) + 0.4), B(2) - 0.05, '1957', 110, 14],
  [Wd('wallpaper', 'l3', B(2) + 1.0), B(3) - 0.05, 'WALLPAPER?!', 84, 14],
  [Wd('flop', 'l5', B(4) + 1.4), B(5) - 0.05, 'FLOP', 110, 14],
  [Wd('perfect', 'l7', B(6) + 0.8), B(7) - 0.05, 'PERFECT!', 96, 14],
  [Wd('drum', 'l9', B(8) + 1.0), B(9) - 0.05, 'VACUUM DRUM', 70, 14],
  [Wd('cushion', 'l11', B(10) + 1.4), B(11) - 0.05, 'AIR CUSHION', 76, 14],
];

const MOM = () => makeReal({ who: 'real_mom', height: 1.66, idle: [0.3, 0.35], iris: 0x4a3020 });
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
// face motion: eye darts, blinks, small brow life on top of the acted values
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3, lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
// place the camera, pushed f times farther from what it looks at (portrait frames need room)
const PL = (c, pos, look, f = 1) => { const L = V(...look), P = V(...pos).sub(L).multiplyScalar(f).add(L); place(c, [P.x, P.y, P.z], look); };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.0, col = 0xfff0e0) => { const l = new THREE.PointLight(col, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.35, h.y + 0.2, h.z + 0.8); }; };
const floorPlane = (scene, col) => { const f = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(col, { roughness: 0.6 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; };
// motes in a light beam
function motes(scene, n = 90, box = [2, 1.6, 1.5], c = [0, 1.2, 0]) {
  const geo = new THREE.BufferGeometry(); const p = new Float32Array(n * 3); let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { p[i * 3] = c[0] + (rnd() - 0.5) * box[0]; p[i * 3 + 1] = c[1] + (rnd() - 0.5) * box[1]; p[i * 3 + 2] = c[2] + (rnd() - 0.5) * box[2]; }
  geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); const p0 = p.slice();
  const cv = document.createElement('canvas'); cv.width = cv.height = 32; const x = cv.getContext('2d'); const g = x.createRadialGradient(16, 16, 0, 16, 16, 16); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 32, 32);
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.012, map: new THREE.CanvasTexture(cv), transparent: true, opacity: 0.55, depthWrite: false, color: 0xfff2d0 })); scene.add(pts);
  pts.update = t => { for (let i = 0; i < n; i++) { p[i * 3] = p0[i * 3] + Math.sin(t * 0.3 + i) * 0.03; p[i * 3 + 1] = p0[i * 3 + 1] + Math.sin(t * 0.2 + i * 1.3) * 0.04; } geo.attributes.position.needsUpdate = true; };
  return pts;
}
// warm 1950s studio light setup (sepia shots)
function retroStage(makeStage) { const scene = makeStage({ shadowSize: 3, sunDir: [2.5, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0x3a2a20, 0x5a4030, 0x6a4a38, 0x2a1e18); scene.environmentIntensity = 0.55; return scene; }
function factoryStage(makeStage) { const scene = makeStage({ shadowSize: 4, sunDir: [-2, 7, 4], sun: 2.0 }); hideShadowFloor(scene); skyTo(scene, 0x9fd0f0, 0xcfe8f8, 0xf0f8ff, 0xdfe8f0); floorPlane(scene, 0xd8dde4); return scene; }

// ============ 0: hook macro — bubbles pop one after another under the light ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 1, sunDir: [1.5, 4, 2], sun: 2.6 }); hideShadowFloor(scene); skyTo(scene, 0xf4efe6, 0xf4efe6, 0xf4efe6, 0xf4efe6);
  const tab = floorPlane(scene, 0x6a4a32);
  const sh = bubbleSheet(16, 22, 0.014); sh.rotation.x = -Math.PI / 2; sh.position.y = 0.002; scene.add(sh);
  const order = [137, 138, 121, 154, 120, 155, 136, 139, 104, 170];
  const c = cam(30); const T = D(0);
  return { scene, camera: c, update(t) {
    sh.reset(); order.forEach((k, i) => { const at = 0.35 + i * 0.22; sh.pop(k, easeOut(range(t, at, at + 0.06))); }); sh.update();
    const k = easeInOut(t / T); PL(c, [lerp(0.05, 0.02, k), lerp(0.22, 0.14, k), lerp(0.2, 0.12, k)], [0, 0, 0], 1.6);
    addShake(c, t, 0.25, 2);
    return { bloom: 0.35, exposure: 1.0, dof: { focus: c.position.length(), aperture: 0.004, maxblur: 0.012 } };
  } };
}

// ============ 1: 1957 — two shower curtains pressed together, bubbles of air trapped ============
function s_curtains({ makeStage }) {
  const scene = retroStage(makeStage); floorPlane(scene, 0x5a4636);
  const bench = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.05, 0.8), std(0x8a6a48)); bench.position.y = 0.7; bench.receiveShadow = true; scene.add(bench);
  const A = curtain('#bfe8e0', 1), Bc = curtain('#f6c6c6', 3); scene.add(A, Bc);
  const sh = bubbleSheet(14, 20, 0.0125); scene.add(sh); sh.rotation.x = -Math.PI / 2;
  const lamp = new THREE.PointLight(0xffd8a0, 2.5, 3, 1.5); lamp.position.set(0.3, 1.4, 0.5); scene.add(lamp);
  const mo = motes(scene, 70, [1.4, 1, 1], [0, 1.1, 0.2]);
  const c = cam(32); const T = D(1);
  return { scene, camera: c, update(t) {
    const fall = easeInOut(range(t, 0.1, 1.1));
    A.position.set(0, 0.73 + 0.0, 0); A.rotation.x = -Math.PI / 2; A.wave(t, 1 - fall * 0.8);
    Bc.position.set(0, lerp(1.25, 0.745, fall), lerp(-0.1, 0, fall)); Bc.rotation.x = lerp(-0.4, -Math.PI / 2, fall); Bc.wave(t + 1, 1 - fall * 0.7);
    const grow = easeOut(range(t, 1.1, 2.0)); sh.position.set(0, 0.74, 0); sh.visible = grow > 0.01; sh.reset(); sh.update(grow); sh.mat.opacity = 0.5 * grow;
    Bc.material.opacity = lerp(0.92, 0.55, grow);
    mo.update(t);
    const k = easeInOut(t / T), ang = lerp(0.9, -0.5, k), dist = lerp(1.9, 0.35, easeIn(range(t, 1.4, T)));
    place(c, [Math.sin(ang) * dist, 0.76 + lerp(0.9, 0.18, k), Math.cos(ang) * dist], [0, 0.75, 0]);
    return { bloom: 0.3, exposure: 1.05, grade: 'sepia' };
  } };
}

// ============ 2: wallpaper — a 1950s room with shiny bubble walls ============
function s_wall({ makeStage }) {
  const scene = retroStage(makeStage); const room = retroRoom(scene, true);
  const mo = motes(scene, 120, [2.4, 1.8, 1.6], [0, 1.2, -0.3]);
  const c = cam(34); const T = D(2);
  return { scene, camera: c, update(t) {
    room.wall.update(); mo.update(t);
    const k = easeInOut(t / T); place(c, [lerp(1.2, 0.5, k), lerp(1.45, 1.35, k), lerp(3.4, 2.6, k)], [lerp(-0.2, -0.1, k), 1.0, -1.0]);
    return { bloom: 0.45, exposure: 1.1, grade: 'sepia' };
  } };
}

// ============ 3: nobody wanted it — she looks at the bubble wall, shakes her head (mocap) ============
function s_nope({ makeStage }) {
  const scene = retroStage(makeStage); const room = retroRoom(scene, true);
  const p = MOM(); scene.add(p.root); p.root.position.set(0.15, 0, -0.35); p.root.rotation.y = 0.35;
  const key = faceKey(scene, p, 2.4, 0xffe0c0);
  const c = cam(30); const T = D(3);
  return { scene, camera: c, update(t) {
    room.wall.update(); p.tick(t);
    p.setPose({ clip: CL.shake, from: CL.shake.includes('kimodo') ? 1.8 : 0.5, speed: 1.2 });
    live(p, { brow: -0.6, smile: -0.6, look: [-0.2, 0.05] }, t, 3);
    key();
    const h = p.headPos(), k = easeOut(t / T); PL(c, [h.x + 0.25, h.y - 0.05, h.z + lerp(1.05, 0.85, k)], [h.x, h.y - 0.1, h.z], 1.15);
    return { bloom: 0.35, exposure: 1.05, grade: 'sepia', dof: { focus: c.position.distanceTo(h), aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 4: greenhouse — the plant wilts under the bubble film ============
function s_green({ makeStage }) {
  const scene = retroStage(makeStage); skyTo(scene, 0x6a8ab0, 0xb0c4d8, 0xe0d0b0, 0x5a4a30); scene.environmentIntensity = 0.8; floorPlane(scene, 0x6a5a3a);
  const gh = greenhouse(); scene.add(gh);
  const sun = new THREE.PointLight(0xfff0c0, 4, 6, 1.4); sun.position.set(1.2, 2.2, 2); scene.add(sun);
  const c = cam(34); const T = D(4);
  return { scene, camera: c, update(t) {
    gh.droop(easeInOut(range(t, 0.4, T - 0.2)));
    const k = easeInOut(t / T); place(c, [lerp(1.2, 0.5, k), lerp(1.3, 0.9, k), lerp(3.6, 2.4, k)], [0, lerp(0.6, 0.45, k), 0.1]);
    return { bloom: 0.35, exposure: 1.05, grade: 'sepia' };
  } };
}

// ============ 5: a computer company needed to ship its new computer — cabinet gets wrapped in the crate ============
function s_ship({ makeStage }) {
  const scene = retroStage(makeStage); floorPlane(scene, 0x4a4038); scene.environmentIntensity = 0.7;
  const mf = mainframe(); scene.add(mf); const cr = crate(); scene.add(cr);
  const sheets = []; for (const [x, z, ry] of [[0.37, 0, Math.PI / 2], [-0.37, 0, -Math.PI / 2], [0, 0.3, 0]]) { const s = bubbleSheet(ry ? 18 : 24, 48, 0.0135); s.position.set(x, 0.78, z); s.rotation.y = ry; scene.add(s); sheets.push(s); }
  const lamp = new THREE.PointLight(0xffe0b0, 3, 4, 1.5); lamp.position.set(0.6, 1.8, 1.2); scene.add(lamp);
  const c = cam(34); const T = D(5);
  return { scene, camera: c, update(t) {
    mf.update(t);
    sheets.forEach((s, i) => { const a = easeOut(range(t, 0.5 + i * 0.4, 1.0 + i * 0.4)); s.visible = a > 0.01; s.scale.set(1, a, 1); s.position.y = 0.78 * a + 0.02; s.update(); });
    const k = easeInOut(t / T); place(c, [lerp(-1.6, 1.3, k), lerp(1.6, 1.3, k), lerp(3.6, 3.8, k)], [0, 0.9, 0]);
    return { bloom: 0.35, exposure: 1.05, grade: t < T * 0.6 ? 'sepia' : 'sepia' };
  } };
}

// ============ 6: perfect! — the crate bumps on a truck, bubbles squash, the computer is fine ============
function s_bump({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 6, 3], sun: 2.2 }); hideShadowFloor(scene); skyTo(scene, 0x5aa0e0, 0xa8d4f0, 0xf0f4f0, 0x6a6a6a);
  const road = floorPlane(scene, 0x5a5a5e);
  const truck = new THREE.Group(); scene.add(truck);
  const bed = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.12, 1.5), std(0x2a6a4a, { roughness: 0.5 })); bed.position.y = 0.7; bed.castShadow = true; truck.add(bed);
  for (const x of [-0.7, 0.7]) for (const z of [-0.78, 0.78]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.2, 32), std(0x1a1a1a)); w.rotation.x = Math.PI / 2; w.position.set(x, 0.3, z); truck.add(w); }
  const load = new THREE.Group(); load.position.y = 0.76; truck.add(load);
  const mf = mainframe(); load.add(mf); const cr = crate(); load.add(cr);
  const front = bubbleSheet(24, 48, 0.0135); front.position.set(0, 0.78, 0.3); load.add(front);
  const ck = check(true, 0.22); scene.add(ck);
  const c = cam(36); const T = D(6), hit = 0.35;
  return { scene, camera: c, update(t) {
    mf.update(t);
    const b = kf(t, [[0, 0], [hit, 0.12], [hit + 0.12, -0.03], [hit + 0.3, 0.02], [hit + 0.5, 0]]);
    truck.position.y = b; load.position.y = 0.76 + Math.max(0, b * 0.6); truck.position.x = -t * 0.3;
    const sq = Math.exp(-Math.max(0, t - hit - 0.1) * 6) * (t > hit + 0.1 ? 1 : 0); front.squash(V(0, -0.1, 0), 0.6, sq); front.update();
    ck.position.set(truck.position.x + 0.55, 2.3, 0.5); ck.scale.setScalar(Math.max(0.001, kf(t, [[0.8, 0], [1.0, 1.25], [1.15, 1]])));
    PL(c, [truck.position.x + 1.5, 1.7, 3.0], [truck.position.x, 1.4, 0], 1.35);
    if (t > hit + 0.08) addShake(c, t, 3 * Math.exp(-(t - hit) * 6), 4);
    return { bloom: 0.35, exposure: 1.0 };
  } };
}

// ============ 7: today — plastic beads melted into a thin film ============
function s_extrude({ makeStage }) {
  const scene = factoryStage(makeStage); const ex = extruder(); scene.add(ex);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    ex.update(t);
    const k = easeInOut(t / T); PL(c, [lerp(-0.9, 0.9, k), lerp(1.9, 1.5, k), lerp(1.4, 1.6, k)], [lerp(-0.5, 0.9, k), lerp(1.3, 0.9, k), 0], 1.5);
    return { bloom: 0.25, exposure: 1.0 };
  } };
}

// ============ 8: the vacuum drum full of holes — bubbles form ============
function s_drum({ makeStage }) {
  const scene = factoryStage(makeStage); const dr = holeDrum(); dr.position.set(0, 0.9, 0); scene.add(dr);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.9, 1.3), std(0x3a6ad8, { roughness: 0.4 })); frame.position.set(0, 0.45, 0); scene.add(frame);
  const g1 = glow(0x9fd8ff, 0.5); g1.position.set(0.3, 1.35, 0.3); scene.add(g1);
  const c = cam(32); const T = D(8);
  return { scene, camera: c, update(t) {
    dr.update(t);
    const k = easeInOut(t / T);
    if (t < T * 0.5) place(c, [lerp(1.6, 1.2, k), lerp(1.7, 1.5, k), lerp(1.4, 1.0, k)], [0, 1.1, 0]);
    else { const kk = easeOut(range(t, T * 0.5, T)); place(c, [lerp(0.6, 0.45, kk), lerp(1.42, 1.38, kk), lerp(0.55, 0.4, kk)], [0.2, 1.3, 0.1]); }
    return { bloom: 0.3, exposure: 1.0 };
  } };
}
export const INCUTS = { 8: [0.5] };   // in-shot cut ratio list is turned into seconds below

// ============ 9: a second sheet seals the air in (rollers) ============
function s_seal({ makeStage }) {
  const scene = factoryStage(makeStage); const rl = rollers(1.0); rl.position.set(0, 0.95, 0); scene.add(rl);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.2, 0.06), std(0x3a6ad8)); frame.position.set(0, 0.6, -0.55); scene.add(frame);
  const inS = bubbleSheet(40, 26, 0.016); inS.rotation.x = -Math.PI / 2; scene.add(inS);
  const outS = bubbleSheet(40, 26, 0.016); outS.rotation.x = -Math.PI / 2; scene.add(outS); outS.mat.opacity = 0.65;
  const topF = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.9), filmMat({ opacity: 0.35 })); scene.add(topF);
  const r = roll(0.2, 0.95); r.position.set(1.35, 1.17, 0); scene.add(r);
  const glint = glow(0xffffff, 0.12); scene.add(glint);
  const c = cam(34); const T = D(9);
  return { scene, camera: c, update(t) {
    rl.update(t); const v = 0.3, step = inS.W / 40 * 2;
    inS.position.set(-0.85 + (t * v) % step, 0.935, 0); inS.update();
    outS.position.set(0.72 + (t * v) % step, 0.935, 0); outS.update();
    topF.position.set(-0.35, 1.2, 0); topF.rotation.set(-Math.PI / 2, 0.55, 0, 'YXZ'); topF.rotation.set(0, 0, 0); topF.lookAt(0, 0.95, 0); topF.rotateX(-Math.PI / 2);
    r.mesh.rotation.y = t * 1.5; glint.position.set(0, 0.88, 0.5); glint.material.opacity = 0.6 + 0.3 * Math.sin(t * 8);
    const k = easeInOut(t / T); place(c, [lerp(-1.0, 0.9, k), lerp(2.0, 1.8, k), lerp(3.2, 2.8, k)], [lerp(-0.1, 0.5, k), 0.95, 0]);
    return { bloom: 0.3, exposure: 1.0 };
  } };
}

// ============ 10: x-ray — a heavy box drops, every bubble becomes a little cushion ============
function s_cushion({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x020814, 0x041228, 0x08204a, 0x020814); scene.environmentIntensity = 0.3;
  const sh = bubbleSheet(20, 20, 0.03, { mat: { color: 0x7fe8ff, emissive: 0x2aa8ff, emissiveIntensity: 0.6, opacity: 0.6 } }); sh.rotation.x = -Math.PI / 2; scene.add(sh);
  const bx = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.35, 0.6), new THREE.MeshStandardMaterial({ color: 0xffb84a, transparent: true, opacity: 0.35, emissive: 0xff8a2a, emissiveIntensity: 0.4, depthWrite: false })); scene.add(bx);
  const edge = new THREE.LineSegments(new THREE.EdgesGeometry(bx.geometry), new THREE.LineBasicMaterial({ color: 0xffd08a })); bx.add(edge);
  const c = cam(34); const T = D(10), hit = 0.55;
  return { scene, camera: c, update(t) {
    const y = t < hit ? lerp(1.2, 0.2, easeIn(range(t, 0, hit))) : 0.2 - 0.05 * Math.exp(-(t - hit) * 4) * Math.cos((t - hit) * 18) + 0.0;
    const press = t < hit ? 0 : 0.6 * Math.exp(-(t - hit) * 2.5) + 0.25;
    bx.position.set(0, y + 0.03 - press * 0.03, 0);
    sh.squash(V(0, 0, 0), 0.5, press); sh.update(); sh.mat.emissiveIntensity = 0.6 + press * 1.5;
    const k = easeInOut(t / T); PL(c, [lerp(0.9, 0.7, k), lerp(0.8, 0.5, k), lerp(1.2, 0.9, k)], [0, 0.25, 0], 2.3);
    if (t > hit) addShake(c, t, 2.5 * Math.exp(-(t - hit) * 7), 6);
    return { bloom: 0.6, exposure: 1.0 };
  } };
}

// ============ 11: end — she sits with a sheet on her lap, pops bubbles, laughs; question for the comments ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0xffe8d0, 0xffe0c8, 0xffd8c0, 0xd8c0a8);
  const room = retroRoom(scene, true); room.sofa.position.set(0, 0.06, -0.6);
  const p = MOM(); scene.add(p.root); p.root.position.set(0, 0, -0.55);
  const sh = bubbleSheet(14, 10, 0.014); scene.add(sh);
  const key = faceKey(scene, p, 2.6, 0xfff0e0);
  const seatY = 0.53, isK = CL.lap.includes('kimodo');
  const c = cam(30); const T = D(11);
  const L = [], R = [];
  return { scene, camera: c, update(t) {
    room.wall.update(); p.tick(t);
    p.setPose({ clip: CL.lap, from: isK ? 0.5 : 0.3, speed: isK ? 0.9 : 0.6, seat: { ref: isK ? 0.5 : 0.3, y: seatY } });
    p.root.updateMatrixWorld(true);
    const lk = p.B.LeftLeg.getWorldPosition(V()), rk = p.B.RightLeg.getWorldPosition(V()), hp = p.B.Hips.getWorldPosition(V());
    const lh = p.B.LeftHand.getWorldPosition(V()), rh = p.B.RightHand.getWorldPosition(V()); const mid = lh.clone().add(rh).multiplyScalar(0.5); sh.position.copy(mid).add(V(0, -0.03, 0.02)); sh.rotation.set(-0.9, 0, 0);
    // pop the bubble under each hand when the hand dips to the sheet
    sh.updateMatrixWorld(true);
    for (const hb of [p.B.LeftHand, p.B.RightHand]) { const w = hb.getWorldPosition(V()); const loc = sh.worldToLocal(w.clone()); if (Math.abs(loc.z) < 0.05 && (t * 2.6 + (hb === p.B.LeftHand ? 0.5 : 0)) % 1 < 0.2 && Math.abs(loc.x) < sh.W / 2 && Math.abs(loc.y) < sh.H / 2) sh.pop(sh.nearest(V(loc.x, loc.y, 0)), 1); }
    sh.update();
    const laugh = range(t, T * 0.45, T * 0.65);
    live(p, { smile: 0.35 + laugh * 0.6, jaw: laugh * 0.25, brow: 0.3 + laugh * 0.3, look: [0.1, -0.35 + laugh * 0.4] }, t, 5);
    key();
    const h = p.headPos(), k = easeInOut(t / T);
    place(c, [h.x + lerp(0.5, 0.2, k), h.y - lerp(0.15, 0.1, k), h.z + lerp(2.3, 1.5, k)], [h.x, h.y - lerp(0.4, 0.25, k), h.z]);
    return { bloom: 0.35, exposure: 1.05, dof: { focus: c.position.distanceTo(h), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

const FN = [s_hook, s_curtains, s_wall, s_nope, s_green, s_ship, s_bump, s_extrude, s_drum, s_seal, s_cushion, s_end];
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: (INCUTS[i] || []).map(f => (b - a) * f) }));
