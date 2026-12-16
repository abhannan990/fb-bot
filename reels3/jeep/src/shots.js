// "Why WW2 Jeeps Had a Steel Pole on the Front" - Military reel with REAL MakeHuman soldiers (15 Dec 2026).
// Look: bright summer day on a dusty Normandy road (hedgerows, poplars, golden fields), warm sun + hard shadows, dust
// trails, olive label tabs. Motion: real seated mocap (Kimodo jp_drive / jp_ride typed clips), bumpy ride, the wire.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { jeep, SEAT, roadWorld, trapWire, weldFX } from './jeepkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

await loadCast(['real_dad', 'real_teen'], { jp_drive: './assets/kimodo/jp_drive.bvh', jp_ride: './assets/kimodo/jp_ride.bvh', sit: './assets/kimodo/sitphone.bvh', q_drive: './assets/quaternius/q_Driving_Loop.bvh', q_sit: './assets/quaternius/q_Sitting_Talking_Loop.bvh' });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.35, DURATION - 0.05, DURATION, DURATION + 1]];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('pole', 'l1', 1.2), B(1) - 0.05, 'WHY THIS POLE?', 58],
  [Wd('1944', 'l2', B(1) + 0.8), B(2) - 0.05, 'FRANCE, 1944', 60],
  [Wd('flat', 'l3', B(2) + 1.5), B(3) - 0.05, 'NO GLASS GLARE', 54],
  [Wd('trick', 'l4', B(3) + 1.2), B(4) - 0.05, 'THE TRAP', 64],
  [Wd('neck', 'l5', B(4) + 2.5), B(5) - 0.05, 'NECK HEIGHT', 60],
  [Wd('post', 'l7', B(6) + 2.6), B(7) - 0.05, 'WIRE CUTTER', 60],
  [Wd('snaps', 'l8', B(7) + 2.6), B(8) - 0.05, 'SNAP!', 80],
  [Wd('spotted', 'l9', B(8) + 0.8), DURATION - 0.1, 'SPOT IT IN TIME?', 52],
];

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
  p.setFace({ ...f, look: [lk[0] + R(0.9) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.3])) });
}

// ---------- jeep + crew ----------
function crew() {
  const J = jeep(); const people = [];
  for (const [who, seat, clip, seed, hs] of [['real_dad', SEAT.driver, 'jp_drive', 0.4, 1], ['real_teen', SEAT.pass, 'jp_ride', 1.3, 1]]) {
    const p = makeReal({ who, height: 1.78, idle: [0.5, 0.3], iris: 0x4a5a6a });
    p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
      const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#9c9468'; x.fillRect(0, 0, cv.width, cv.height); x.globalCompositeOperation = 'destination-over'; x.fillStyle = '#6f6847'; x.fillRect(0, 0, cv.width, cv.height);   // no see-through holes (ripped-jeans texture)
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; m.material.alphaTest = 0; m.material.transparent = false;
      m.material.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <skinning_vertex>', '#include <skinning_vertex>\n transformed += normalize(objectNormal) * 0.006;'); }; } });
    const h = m1Helmet(p, { scale: hs, lift: hs < 1 ? 0.008 : 0 }); h.strap(false);   /* 16 Dec: straps left open (as most GIs did); a closed loop gapped under the chin when he looked up */
    p.root.position.copy(seat); p.root.position.y += 0.022; p.root.position.z -= 0.05; J.add(p.root);   // 16 Dec clip test: sat 2 cm inside the seat cushion
    const c = CLIPS[clip] ? clip : clip === 'jp_drive' ? 'q_drive' : 'q_sit';
    people.push({ p, h, clip: c, seed });
  }
  return { J, D: people[0], P: people[1] };
}
function pose(C, t, look = {}) {
  for (const S of [C.D, C.P]) { const lk = look[S === C.D ? 'd' : 'p'] || [0, 0];
    S.p.tick(t + S.seed); S.p.useClip(S.clip, 0.2, S.clip.startsWith('q_') ? 0.5 : 1);
    S.p.setPose({ ...RELAX, spine: [0, 0, 0], chest: [0, lk[0] * 0.3, 0], neck: [lk[1] * 0.6, lk[0] * 0.8, 0], head: [lk[1] * 0.6, lk[0] * 0.8, 0] }); }
  wheelToHands(C);
}
// the steering wheel sits where the driver's mocap hands are (rim through both palms, facing his chest)
let WOFF = 0.0, WTILT = 0;   // 16 Dec clip test: rim sat 18 mm inside the palms; now just in front of the hands (fingers rest on it)
function wheelToHands(C) {
  const p = C.D.p, J = C.J; J.updateMatrixWorld(true); p.root.updateMatrixWorld(true);
  const L = p.B.LeftHand.getWorldPosition(V()), R = p.B.RightHand.getWorldPosition(V()), ch = p.B.Spine1.getWorldPosition(V());
  const inv = J.matrixWorld.clone().invert(); const l = L.applyMatrix4(inv), r = R.applyMatrix4(inv), c0 = ch.applyMatrix4(inv);
  const mid = l.clone().add(r).multiplyScalar(0.5), rad = clamp(l.distanceTo(r) / 2 + 0.055, 0.15, 0.28);
  const ax = r.clone().sub(l).normalize(), toChest = c0.clone().sub(mid); const n = toChest.sub(ax.clone().multiplyScalar(toChest.dot(ax))).normalize();
  const w = J.wheel; w.position.copy(mid).addScaledVector(n, -WOFF); w.scale.setScalar(rad / 0.19);
  const yv = V().crossVectors(n, ax).normalize(); w.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(ax, yv, n)); w.rotateX(WTILT);
  const dash = V(w.position.x, 0.86, 0.36), cv = dash.clone().sub(w.position); J.column.position.copy(w.position).addScaledVector(cv, 0.5); J.column.scale.set(1, cv.length(), 1); J.column.quaternion.setFromUnitVectors(V(0, 1, 0), cv.normalize());
}
function ride(C, t, amp = 1) { C.J.position.y = (Math.sin(t * 9.1) * 0.012 + Math.sin(t * 5.3) * 0.01) * amp; C.J.rotation.z = Math.sin(t * 4.1) * 0.012 * amp; C.J.rotation.x = Math.sin(t * 3.3) * 0.008 * amp; C.J.drive(t, amp > 0 ? 1 : 0); }
function world(makeStage) { const scene = makeStage({ shadowSize: 6, sunDir: [-6, 9, 5], sun: 3.0 }); const R = roadWorld(scene); return { scene, R }; }
const DAY = (o = {}) => ({ exposure: 1.0, bloom: 0.35, ...o });

// ============ 0: hook - low close on the iron post, jeep rushing at us, rack to the crew ============
function s_hook({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    R.update(t); ride(C, t); pose(C, t, { d: [0, 0], p: [Math.sin(t) * 0.3, 0] }); live(C.D.p, { brow: -0.2 }, t, 1); live(C.P.p, { look: [0.3, 0] }, t, 2);
    const k = easeInOut(range(t, 0, D(0))); C.J.updateMatrixWorld(true); const tip = C.J.hookTipLocal.clone().applyMatrix4(C.J.matrixWorld);
    place(c, [lerp(0.45, 0.9, k), lerp(1.55, 1.5, k), lerp(2.6, 3.4, k)], [lerp(tip.x, 0, k), lerp(tip.y - 0.05, 1.3, k), lerp(tip.z, 0.4, k)]); addShake(c, t, 2, 1);
    return DAY({ dof: { focus: lerp(1.1, 3.1, k), aperture: 0.002, maxblur: 0.01 } });
  } };
}

// ============ 1: drone tracking shot along the dusty road ============
function s_road({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); C.J.cutter.visible = false;
  const c = cam(40);
  return { scene, camera: c, update(t) {
    R.update(t + 3); ride(C, t); pose(C, t, { d: [0, 0], p: [0.4 * Math.sin(t * 0.8), 0] });
    const k = easeInOut(range(t, 0, D(1))); place(c, [lerp(-5.5, -3.6, k), lerp(5.0, 2.4, k), lerp(-7.5, -2.2, k)], [0, 0.9, lerp(0.8, 0.3, k)]); addShake(c, t, 1.5, 2);
    return DAY();
  } };
}

// ============ 2: the folded windshield - sun glint sweeps over the glass, tilt up to the passenger ============
function s_glass({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); C.J.cutter.visible = false;
  const GL = new THREE.Sprite(new THREE.SpriteMaterial({ map: (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.15, 'rgba(255,250,230,0.6)'); g.addColorStop(1, 'rgba(255,240,200,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); x.fillStyle = 'rgba(255,255,255,0.7)'; x.fillRect(0, 62, 128, 4); x.fillRect(62, 0, 4, 128); return new THREE.CanvasTexture(cv); })(), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); GL.scale.setScalar(0.35); scene.add(GL);
  const c = cam(34); const d = D(2);
  return { scene, camera: c, update(t) {
    R.update(t + 6); ride(C, t); pose(C, t, { d: [0, 0], p: [-0.15, 0.3] }); live(C.P.p, { brow: -0.2, look: [-0.15, 0.1] }, t, 3); live(C.D.p, {}, t, 4);
    C.J.updateMatrixWorld(true); const gp = C.J.glass.getWorldPosition(V()); GL.position.set(gp.x + lerp(0.6, -0.6, range(t, 0.4, 1.6)), gp.y + 0.01, gp.z + 0.05); GL.material.opacity = Math.sin(Math.PI * range(t, 0.4, 1.6));
    const k = easeInOut(range(t, 0.6, d - 0.3)); C.J.updateMatrixWorld(true); const h = C.P.p.headPos();
    place(c, [lerp(-0.25, h.x - 0.1, k), lerp(1.32, h.y - 0.06, k), lerp(2.7, h.z + 1.0, k)], [lerp(-0.1, h.x, k), lerp(1.3, h.y - 0.1, k), lerp(0.0, h.z, k)]); addShake(c, t, 1.5, 3);
    return DAY({ bloom: 0.5, dof: { focus: lerp(0.9, 1.4, k), aperture: 0.002, maxblur: 0.01 } });
  } };
}

// ============ 3: the trap - roadside ditch, the wire glints across the road, the jeep far away ============
function s_trap({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); C.J.cutter.visible = false; const Wr = trapWire(1.71); scene.add(Wr);
  const c = cam(30); const d = D(3);
  return { scene, camera: c, update(t) {
    R.update(0, 0); ride(C, t); pose(C, t);   // world still: the jeep drives toward the camera
    C.J.position.z = -45 + t * 13; Wr.position.z = 0; Wr.set(0, t, lerp(2.5, -2.5, range(t, 0.2, d)));
    place(c, [2.7, 1.3, 1.8], [-0.4, 1.3, -14]); addShake(c, t, 0.8, 4);
    return DAY({ dof: { focus: 2.6, aperture: 0.0012, maxblur: 0.008 } });
  } };
}

// ============ 4: neck height - side view, the jeep rolls toward the wire; dotted guide line to the neck ============
function s_neck({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); C.J.cutter.visible = false; const Wr = trapWire(1.71); scene.add(Wr);
  // red dashes along the wire height, from the wire back along the jeep's path: the line his neck will meet
  const dash = new THREE.Group(); scene.add(dash); const dm = new THREE.MeshBasicMaterial({ color: 0xff3b2f, transparent: true, depthTest: false });
  for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.22), dm); m.position.set(-0.32, Wr.wireY, -i * 0.4); m.renderOrder = 5; dash.add(m); }
  const c = cam(38); const d = D(4); Wr.thick(1.6, 0.35);
  return { scene, camera: c, update(t) {
    R.update(0, 0); C.J.position.z = -9 + t * 1.6; ride(C, t, 0.6); pose(C, t, { p: [0.15, 0.1] }); live(C.P.p, { look: [0.3, 0] }, t, 5); live(C.D.p, {}, t, 6);
    Wr.set(0, t, -0.32); dm.opacity = range(t, 0.8, 1.2) * (0.65 + 0.35 * Math.sin(t * 9));
    place(c, [-3.4, 1.55, 2.6], [-0.3, 1.3, -3.2]); addShake(c, t, 0.5, 5);
    return DAY();
  } };
}

// ============ 5: passenger POV at full speed - the wire rushes at his throat (hard cut before contact) ============
function s_pov({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); C.J.cutter.visible = false; const Wr = trapWire(1.71); scene.add(Wr);
  const c = cam(50); const d = D(5); Wr.thick(3.2, 0.7);
  return { scene, camera: c, update(t) {
    R.update(t, 14); ride(C, t, 1.4); pose(C, t); C.P.p.root.visible = false;
    const tc = d - 0.12; Wr.position.z = Math.max(0.3, 0.6 + (tc - t) * 7); Wr.set(0, t, 0.3 + Math.sin(t * 3) * 0.2);
    C.J.updateMatrixWorld(true); const eye = C.P.p.headPos().clone().add(V(0, -0.06, 0.08)); place(c, eye.toArray(), [eye.x + 0.25, eye.y - 1.2, eye.z + 10]); addShake(c, t, 4, 7);
    return DAY({ flash: t > tc ? [0, 0, 0, 1] : null });
  } };
}

// ============ 6: mechanics weld a tall iron post to the bumper - arc light + sparks ============
function s_weld({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); const X = weldFX(scene);
  const c = cam(34); const d = D(6);
  return { scene, camera: c, update(t) {
    R.update(0, 0); C.J.position.set(0, 0, 0); pose(C, t); C.D.p.root.visible = C.P.p.root.visible = false;
    const grow = easeOut(range(t, 0.2, 1.6)); C.J.cutter.scale.y = Math.max(0.02, grow) * 1.15;
    C.J.updateMatrixWorld(true); const base = C.J.cutter.getWorldPosition(V()).add(V(0.03, 0.02, 0.0)); X.update(t, base, t > 1.6 && t < d - 0.3 ? 1 : 0);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(1.3, 1.6, k), lerp(0.9, 1.4, k), lerp(3.4, 3.6, k)], [0, lerp(0.6, 1.0, k), 1.65]); addShake(c, t, 0.6, 8);
    return DAY({ bloom: 0.7, dof: { focus: 1.3, aperture: 0.002, maxblur: 0.01 } });
  } };
}

// ============ 7: the post hits the wire first, the hook snaps it, the crew passes under ============
function s_snap({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J); const Wr = trapWire(1.71); scene.add(Wr);
  const c = cam(46); Wr.thick(1.8, 0.4); const d = D(7), th = Wd('snaps', 'l8', B(7) + 2.4) - B(7);
  return { scene, camera: c, update(t) {
    R.update(0, 0); ride(C, t);
    const slow = t < th - 0.3 ? 1 : 0.25; const zt = th - 0.05; const z = t < zt ? -(zt - t) * 6 : (t - zt) * 6 * 0.4;   // tip reaches the wire at zt
    C.J.position.z = z - C.J.hookTipLocal.z; C.J.updateMatrixWorld(true);
    const ks = Math.max(0, t - zt) * 1.2; Wr.set(ks, t, t < zt ? 0 : null);
    pose(C, t, { p: [0, t > zt ? -0.15 : 0], d: [0, 0] }); live(C.P.p, { wide: range(t, zt, zt + 0.15), brow: 0.5 * range(t, zt, zt + 0.2) }, t, 9); live(C.D.p, { brow: -0.2 }, t, 10);
    place(c, [3.0, 1.6, 6.0], [0, 1.45, -3.0]); addShake(c, t, t > zt && t < zt + 0.4 ? 5 : 1, 11);
    return DAY({ bloom: 0.5, flash: t > zt && t < zt + 0.06 ? [255, 255, 255, 0.35] : null });
  } };
}

// ============ 8: passenger looks back at the snapped wire, then into the lens ============
function s_end({ makeStage }) {
  const { scene, R } = world(makeStage); const C = crew(); scene.add(C.J);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    R.update(t + 20); ride(C, t); const [yaw, pit] = turn(t, [[0.1, 0.45, 0.3, 0.5], [1.1, 0.03, 0.28, 0.5]]); pose(C, t, { p: [yaw, pit], d: [0, 0] });
    live(C.P.p, { brow: 0.2 * range(t, 1.2, 1.8), smile: 0.12 * range(t, 1.4, 2.0), look: [yaw, 0] }, t, 12); live(C.D.p, {}, t, 13);
    const h = C.P.p.headPos(), k = easeOut(range(t, 0, D(8))); place(c, [h.x - 0.2, h.y - 0.26, h.z + lerp(1.5, 1.2, k)], [h.x, h.y - 0.08, h.z]); addShake(c, t, 1.5, 12);
    return DAY({ dof: { focus: 0.95, aperture: 0.002, maxblur: 0.01 } });
  } };
}

const BUILD = [s_hook, s_road, s_glass, s_trap, s_neck, s_pov, s_weld, s_snap, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = { s_hook, s_road, s_glass, s_trap, s_neck, s_pov, s_weld, s_snap, s_end };
