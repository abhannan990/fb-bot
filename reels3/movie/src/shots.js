// "CRICKET" - 2-minute 16:9 movie scene (16 Dec 2026). D-Day night: a captain and a lost young paratrooper in a
// Normandy hedgerow; something moves in the field; one click asks, two clicks answer. No narrator: they act and talk.
// ?pass=look|normal (normal = line pass for the cel ink lines composited in tools/comp_movie.py)
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { moonWorld, parachute, c47, clicker, soundRings, PA, PB } from './clickerkit.js';
import { lerp, easeOut, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { MT } from './mtiming.js';

await loadCast(['real_dad', 'real_teen'], { scared: './assets/kimodo/scared.bvh', walk_in: './assets/kimodo/walk_in.bvh' });
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'look';
export const DURATION = MT.dur;
export const CAPTIONS = [];
export const LABELS = [];
export const FADES = [];

const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const antic = (u, back = 0.1, s = 1.4) => u <= 0 ? 0 : u < 0.25 ? -back * Math.sin(u / 0.25 * Math.PI / 2) : -back + (1 + back) * backOut((u - 0.25) / 0.75, s);
function turn(t, keys) { let yaw = 0, pit = 0, py = 0, pp = 0;
  for (const [t0, y, p, dur = 0.5] of keys) { if (t < t0) break; const k = antic(range(t, t0, t0 + dur)); yaw = py + (y - py) * k; pit = pp + (p - pp) * k; py = y; pp = p; }
  return [yaw, pit]; }
// face: idle micro-moves + blinks + lip sync from this speaker's voice envelope at global time T
function face(p, who, T, f = {}, seed = 1) {
  const R = s => Math.sin(T * (1.3 + s) + seed * 7.1) * Math.sin(T * (0.7 + s * 0.4) + seed);
  const E = MT.env[who] || [], i = Math.min(E.length - 1, Math.round(T * 30)), en = E[i] || 0, en2 = E[Math.max(0, i - 2)] || 0;
  const lk = f.look || [0, 0];
  p.setFace({ ...f, jaw: Math.min(0.7, en * 0.55) + (f.jaw || 0), o: Math.max(0, en2 - en) * 0.7 + 0.12 * en * (0.5 + 0.5 * Math.sin(T * 17)), brow: (f.brow || 0) + R(1.1) * 0.08 + 0.12 * en,
    look: [lk[0] + R(0.9) * 0.04, lk[1] + R(0.4) * 0.03], blink: Math.max(f.blink || 0, blinkAt((T + seed * 0.37) % 3.1, [2.4])) });
}
function trooper(who, at, ry, tint) {
  const p = makeReal({ who, height: who === 'real_teen' ? 1.76 : 1.8, idle: [0.4, 0.1], iris: who === 'real_dad' ? 0x5a3a20 : 0x4a6a8a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.9; } });
  if (who === 'real_dad' && p.M.skin) { p.M.skin.color = new THREE.Color(0xf0dccb); }
  const h = m1Helmet(p); h.strap(true);
  p.root.position.copy(at); p.root.rotation.y = ry;
  return { p, h };
}
function captainBars(S) {   // two silver bars on the helmet front
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xe8e8e0, metalness: 0.85, roughness: 0.25 });
  for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.0045, 0.03, 0.004), m); b.position.x = sx * 0.006; g.add(b); }
  g.userData.noClip = true; S.h.helmet.add(g); g.position.set(0, 0.035, 0.17); g.rotation.x = -0.35;
}
function pose(S, t, { yaw = 0, pitch = 0, lean = 0, clip = null, from = 0 } = {}) {
  const p = S.p; p.tick(t); p.useClip(clip, from, 1);
  if (clip) p.setPose({ ...RELAX });
  else p.setPose({ ...RELAX, spine: [lean, yaw * 0.25, 0], chest: [Math.sin(t * 2.6) * 0.025, yaw * 0.35, 0], neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function world(makeStage) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-3, 9, 7], sun: 1.2 }); const F = moonWorld(scene);
  const A = trooper('real_dad', PA, Math.PI / 2, '#8f8a62'), B = trooper('real_teen', PB, -Math.PI / 2, '#a09a70'); scene.add(A.p.root, B.p.root); captainBars(A);
  const fill = new THREE.PointLight(0x9ab4ff, 0, 3.5, 1.6); scene.add(fill);
  // the bush in the field where "something" moves
  const bush = new THREE.Group(); let hm = null; scene.traverse(o => { if (o.isInstancedMesh && o.material.map && !hm) hm = o; });
  const bm = hm ? hm.material : new THREE.MeshStandardMaterial({ color: 0x24321e, roughness: 0.95 }), bg = hm ? hm.geometry : new THREE.IcosahedronGeometry(1, 3);
  const bm2 = bm.clone(); bm2.color = new THREE.Color(0x9cc090);
  for (let i = 0; i < 7; i++) { const s = new THREE.Mesh(bg, bm2); s.scale.setScalar(0.45 + (i % 3) * 0.12); s.position.set((i % 4 - 1.5) * 0.45, 0.35 + (i > 3 ? 0.45 : 0), (i % 2) * 0.3); s.castShadow = true; bush.add(s); }
  bush.position.set(0.6, 0, 8.5); scene.add(bush);
  if (PASS === 'normal') { scene.overrideMaterial = new THREE.MeshNormalMaterial(); scene.fog = null; scene.userData.sky.visible = false; scene.background = new THREE.Color(0);
    scene.traverse(o => { if (o.isSprite || o.isLine || o.isLineSegments || o.isPoints) o.userData.hideN = true; }); }
  return { scene, F, A, B, fill, bush };
}
function hideFX(w) { if (PASS === 'normal') w.scene.traverse(o => { if (o.userData.hideN) o.visible = false; }); }
const MOON = (o = {}) => PASS === 'normal' ? { raw: true, linear: true } : ({ exposure: 1.75, bloom: 0.55, ...o });
function overBarrel(w, c, S, other, { dist = 0.95, side = 0.16, up = 0.0 } = {}) {
  const h = S.p.headPos(), o = other.p.headPos(); const dir = o.clone().sub(h).setY(0).normalize(), right = V(-dir.z, 0, dir.x);
  const pos = h.clone().addScaledVector(dir, dist).addScaledVector(right, side).add(V(0, up - 0.03, 0)); const look = h.clone().add(V(0, -0.05, 0));
  place(c, pos.toArray(), look.toArray()); w.fill.position.copy(pos).add(V(0, 0.25, 0)); w.fill.intensity = 1.6;
}
const T0 = name => MT.shots.find(s => s[2] === name)[0];

// ---------- shot builders (local time t, global T) ----------
const SHOTB = {
  sky({ makeStage }) {
    const w = world(makeStage); const c = cam(46);
    const chutes = []; const r = (i, k) => Math.abs(Math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1;
    for (let i = 0; i < 30; i++) { const p = parachute({ color: i % 3 ? 0xd8d2b8 : 0x8a8c6a }); p.scale.setScalar(0.7 + r(i, 1) * 0.4); p.userData.p = [(r(i, 2) - 0.5) * 80, 30 + r(i, 3) * 45, -15 - r(i, 4) * 50, 1.0 + r(i, 5)]; w.scene.add(p); chutes.push(p); }
    const planes = [0, 1, 2, 3].map(i => { const p = c47(); p.userData.p = [-95 + i * 11, 52 + i * 4, -45 - i * 8]; w.scene.add(p); return p; });
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t); hideFX(w); w.A.p.root.visible = w.B.p.root.visible = false; pose(w.A, t); pose(w.B, t);
      chutes.forEach(p => { const [x, y, z, sp] = p.userData.p; p.position.set(x + Math.sin(t * 0.5 + x) * 0.6, y - Math.max(0, t - 3) * sp, z); p.rotation.z = Math.sin(t * 0.8 + x) * 0.08; p.visible = t > 2.2 + (x % 3 + 3) * 0.3; });
      planes.forEach(p => { const [x, y, z] = p.userData.p; p.position.set(x + t * 14, y, z); });
      const k = easeInOut(range(t, 0, 12)); place(c, [0, 1.3, 4], [lerp(-12, 6, k), lerp(40, 20, k), -40]); addShake(c, t, 0.8, 3);
      return MOON({ bloom: 0.8, exposure: 1.45 });
    } };
  },
  tree({ makeStage }) {   // the private's canopy drops past an apple tree into the hedgerow field
    const w = world(makeStage); const c = cam(40); const lander = parachute({ color: 0xd8d2b8, trooper: false }); lander.scale.setScalar(0.75); w.scene.add(lander);
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t + 4); hideFX(w); w.A.p.root.visible = false; const k = easeOut(range(t, 0, 6));
      lander.position.set(3.0 - k * 0.8, lerp(9.5, 6.0, k), 1.2); lander.rotation.z = Math.sin(t * 1.7) * 0.08;
      w.B.p.root.position.set(lander.position.x, lander.position.y - 4.96, 1.2); w.B.p.root.rotation.set(0, -0.6, -lander.rotation.z);
      pose(w.B, t, { pitch: 0.35, yaw: Math.sin(t * 0.9) * 0.4 }); face(w.B.p, 'PVT', T0('tree') + t, { brow: -0.6, wide: 0.5, look: [0, 0.3] }, 2);
      const h = w.B.p.headPos(); place(c, [h.x - 1.6, lerp(1.2, 1.5, k), h.z + 2.4], [h.x, h.y - 0.2, h.z]); addShake(c, t, 1.2, 4);
      return MOON({ dof: { focus: 2.9, aperture: 0.002, maxblur: 0.01 } });
    } };
  },
  ditch({ makeStage }) {   // wide: two men crouched in the hedgerow, the private turns to whisper
    const w = world(makeStage); const c = cam(34); const t0 = T0('ditch');
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t + 8); hideFX(w); const [ya, pa] = turn(t, [[0.5, 0.45, 0.05], [3.6, 0, -0.03]]); pose(w.A, t, { yaw: ya, pitch: pa }); pose(w.B, t + 1, { yaw: 0, pitch: -0.05 });
      face(w.A.p, 'CPT', t0 + t, { brow: -0.3, look: [ya, 0] }, 1); face(w.B.p, 'PVT', t0 + t, { brow: -0.5, worry: 0.4, look: [0, 0] }, 2);
      const k = easeInOut(range(t, 0, 7)); place(c, [lerp(-0.6, -0.3, k), lerp(1.75, 1.6, k), lerp(4.6, 4.0, k)], [0, 1.35, 0]); addShake(c, t, 0.8, 2);
      w.fill.position.set(0, 2.4, 2.0); w.fill.intensity = 3.0; return MOON();
    } };
  },
  flak({ makeStage }) {   // MG burst + flak: both duck (real mocap flinch), heavy shake, tracers overhead
    const w = world(makeStage); const c = cam(36); const t0 = T0('flak');
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t * 2.2 + 20); hideFX(w); const duck = t > 0.6;
      pose(w.A, t, duck ? { clip: 'scared', from: -0.6 } : {}); pose(w.B, t, duck ? { clip: 'scared', from: -0.45 } : {});
      face(w.A.p, 'CPT', t0 + t, { brow: -0.6 }, 1); face(w.B.p, 'PVT', t0 + t, { brow: -0.8, wide: 0.6, worry: 0.5 }, 2);
      const k = easeOut(range(t, 0, 6)); place(c, [lerp(-0.2, 0.1, k), 0.9, 3.3], [0, 1.3, 0]); addShake(c, t, 1 + 7 * Math.exp(-Math.max(0, t - 0.6) * 1.5) * (t > 0.6 ? 1 : 0), 6);
      w.fill.position.set(0, 2.4, 2.0); w.fill.intensity = 2.5; return MOON({ bloom: 0.9 });
    } };
  },
  field({ makeStage }) { return fieldShot(makeStage, 'field', true); },
  field2({ makeStage }) { return fieldShot(makeStage, 'field2', false); },
  toy({ makeStage }) { return clickShot(makeStage, 'toy'); },
  click1({ makeStage }) { return clickShot(makeStage, 'click1'); },
  handoff({ makeStage }) { return clickShot(makeStage, 'handoff'); },
  click2({ makeStage }) {   // two clicks answer from the dark: green rings pulse out of the bush, camera low behind the two men
    const w = world(makeStage); const c = cam(38); const R2 = soundRings(3, 0x8dffb0); R2.position.set(0.6, 0.9, 8.2); w.scene.add(R2); const t0 = T0('click2');
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t + 30); hideFX(w); R2.visible = PASS !== 'normal'; R2.set([1.0, 1.32], t, 0.9);
      const [yb] = turn(t, [[1.05, -0.9, 0, 0.35]]), [ya] = turn(t, [[1.2, 0.9, 0, 0.4]]);
      pose(w.A, t, { yaw: ya }); pose(w.B, t, { yaw: yb }); face(w.A.p, 'CPT', t0 + t, { brow: -0.3 }, 1); face(w.B.p, 'PVT', t0 + t, { brow: -0.4, wide: 0.5 * range(t, 1.0, 1.2) }, 2);
      const k = easeInOut(range(t, 0, 3.5)); place(c, [lerp(-0.3, -0.1, k), 1.5, lerp(-1.7, -1.4, k)], [0.3, 1.1, 8]); addShake(c, t, 0.7, 7);
      return MOON();
    } };
  },
  stranger({ makeStage }) {   // a dark figure rises from behind the bush and walks in with his hands up
    const w = world(makeStage); const c = cam(30); const M = trooper('real_dad', V(0.6, 0, 9.4), Math.PI, '#5b5a44'); w.scene.add(M.p.root); if (M.p.M.skin) M.p.M.skin.color = new THREE.Color(0xd8bca8); const t0 = T0('stranger'); const sl = new THREE.PointLight(0xa8c0ff, 3.5, 5, 1.4); w.scene.add(sl);
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t + 33); hideFX(w); const k = range(t, 0.8, 6.5);
      M.p.root.position.set(0.6 - 0.2 * k, lerp(-0.9, 0, easeOut(range(t, 0.2, 1.2))), lerp(9.4, 6.6, k)); pose(M, t, t > 1.2 ? { clip: 'walk_in', from: -1.2 } : { pitch: 0.2 });
      face(M.p, 'MAN', t0 + t, { brow: 0.2 }, 3); pose(w.A, t, { yaw: 0.9 }); pose(w.B, t, { yaw: -0.9 });
      const h = M.p.headPos(); sl.position.set(h.x - 0.6, h.y + 0.8, h.z - 1.6); place(c, [0.1, 1.45, 0.4], [h.x, h.y - 0.35, h.z]); c.fov = lerp(30, 24, easeInOut(range(t, 0, 6.5))); addShake(c, t, 0.9, 8);
      return MOON({ dof: { focus: h.distanceTo(c.position), aperture: 0.002, maxblur: 0.008 } });
    } };
  },
  crane({ makeStage }) {   // payoff: they rise and move out along the hedgerow; crane up over the moonlit field, canopies in the trees
    const w = world(makeStage); const c = cam(40); const t0 = T0('crane');
    [[-6.3, 3.6, -5.2], [7.3, 3.8, 4.6], [-7.8, 3.2, 6.2]].forEach(([x, y, z], i) => { const p = parachute({ color: 0xe0dac4, trooper: false }); p.position.set(x, y, z); p.rotation.set(0.8, i, 0.4); p.scale.setScalar(0.8); w.scene.add(p); });
    return { scene: w.scene, camera: c, update(t) {
      w.F.update(t + 40); hideFX(w); pose(w.A, t, { yaw: 0.05 }); pose(w.B, t, { yaw: -0.05 });
      face(w.A.p, 'CPT', t0 + t, { smile: 0.12 }, 1); face(w.B.p, 'PVT', t0 + t, { smile: 0.18 * range(t, 0.5, 1.5) }, 2);
      const k = easeInOut(range(t, 0, 10)); place(c, [lerp(-3.6, -2.6, k), lerp(1.7, 9.0, k), lerp(2.0, 11.0, k)], [0, lerp(1.3, 0.6, k), 0]); addShake(c, t, 0.6, 9);
      w.fill.position.set(0, 2.4, 1.8); w.fill.intensity = 2.0 * (1 - k * 0.6); return MOON({ bloom: 0.7 });
    } };
  },
};
function fieldShot(makeStage, name, rustle) {
  const w = world(makeStage); const c = cam(26);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 25); hideFX(w); pose(w.A, t); pose(w.B, t); w.A.p.root.visible = w.B.p.root.visible = false;
    const sh = rustle ? Math.exp(-Math.pow((t - 2.2) / 0.7, 2)) : 0; w.bush.children.forEach((s, i) => { s.rotation.z = Math.sin(t * 22 + i) * 0.12 * sh; s.position.x = (i % 4 - 1.5) * 0.45 + Math.sin(t * 17 + i * 2) * 0.05 * sh; });
    const k = easeInOut(range(t, 0, 4)); place(c, [0.0, 1.35, 0.3], [0.5, 0.8, 9]); c.fov = lerp(26, 18, k); addShake(c, t, 0.6, 11);
    return MOON();
  } };
}
function clickShot(makeStage, name) {
  const w = world(makeStage); const K = clicker(); w.scene.add(K); const R = soundRings(3); w.scene.add(R);
  const glint = new THREE.PointLight(0xffe2b0, 0.12, 0.4, 2); w.scene.add(glint); const c = cam(24); const hp = V();
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 12); hideFX(w); pose(w.A, t, { pitch: 0.25 }); pose(w.B, t, { pitch: 0.2 }); R.visible = PASS !== 'normal';
    const k = name === 'handoff' ? easeInOut(range(t, 0.3, 3.4)) : 0;
    const tgt = V(lerp(-0.92, 0.25, k), 1.12 + Math.sin(k * Math.PI) * 0.05, 0.16);
    w.A.p.reach('r', tgt); if (name === 'handoff' && k > 0.5) w.B.p.reach('l', V(tgt.x + 0.06, tgt.y - 0.02, tgt.z));
    { const ax = QS.get('cax') || 'z', sg = +(QS.get('csg') || 1), Bn = w.A.p.B; Bn.RightHand.rotation.y += 3.0; Bn.RightFingerBase.rotation.x += 0.15; Bn.RightHandFinger1.rotation.x += 0.25; w.A.p.root.updateMatrixWorld(true); }
    { const Bn = w.A.p.B, fb = Bn.RightFingerBase.getWorldPosition(V()), th = Bn.RThumb.getWorldPosition(V()); w.A.p.j.rWr.getWorldPosition(hp);
      const ax1 = fb.clone().sub(hp).normalize(), n = ax1.clone().cross(th.clone().sub(hp)).normalize(); if (n.z < 0) n.negate();
      K.position.copy(fb).addScaledVector(ax1, 0.03).addScaledVector(n, 0.03); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), n); K.quaternion.copy(q);
      const xNow = V(1, 0, 0).applyQuaternion(q), tgtX = ax1.clone().sub(n.clone().multiplyScalar(ax1.dot(n))).normalize(); K.quaternion.premultiply(new THREE.Quaternion().setFromUnitVectors(xNow, tgtX)); K.scale.setScalar(1.25); }
    R.position.copy(K.position);
    const P = K.position;
    if (name === 'toy') { const kk = easeInOut(range(t, 0, 4)); K.flex(0); R.set([], t);
      const a = lerp(0.7, -0.1, kk), d = lerp(0.75, 0.55, kk); place(c, [P.x + Math.sin(a) * d, P.y + lerp(0.12, 0.07, kk), P.z + Math.cos(a) * d], P.toArray()); }
    else if (name === 'click1') { const tc = 0.7; K.flex(t < tc ? range(t, 0.15, tc) : Math.max(0, 1 - (t - tc) / 0.04)); R.set([tc], t, 0.07);
      const kk = easeOut(range(t, 0, 2.2)); place(c, [P.x - 0.08, P.y + 0.05, P.z + lerp(0.55, 0.45, kk)], P.toArray()); addShake(c, t, 0.5 + (t > tc && t < tc + 0.15 ? 5 : 0), 5); }
    else { K.flex(0); R.set([], t);
      place(c, [P.x - 0.05, P.y + 0.25, P.z + 1.0], P.toArray()); }
    glint.position.copy(P).add(V(0.05, 0.12, 0.08)); if (name === 'click1') { w.fill.position.set(P.x + 0.5, P.y + 0.6, P.z - 0.2); w.fill.intensity = 0.45; } else { w.fill.position.set(P.x + 0.2, P.y + 0.45, P.z + 0.6); w.fill.intensity = 0.7; }
    return MOON({ exposure: 1.3, bloom: 0.25, dof: { focus: c.position.distanceTo(P), aperture: 0.02, maxblur: 0.02 } });
  } };
}
// close-ups: who, framing and reaction keys per shot
const CU = {
  cptA: ['A', { dist: 0.95, to: 0.8, side: -0.16 }, { brow: -0.3 }], cptB: ['A', { dist: 0.85, to: 0.75, side: -0.14 }, { brow: 0.1, smile: 0.08 }],
  cptStop: ['A', { dist: 0.8, to: 0.7, side: -0.2 }, { brow: -0.5 }], cptWait: ['A', { dist: 0.75, to: 0.65, side: -0.18 }, { brow: -0.4 }],
  cptExplain: ['A', { dist: 0.9, to: 0.75, side: -0.16 }, { brow: -0.2 }],
  pvtA: ['B', { dist: 0.9, to: 0.75, side: 0.16 }, { brow: -0.6, worry: 0.6 }], pvtB: ['B', { dist: 0.8, to: 0.72, side: 0.18 }, { brow: -0.5, worry: 0.5 }],
  pvtC: ['B', { dist: 0.75, to: 0.65, side: 0.16 }, { brow: -0.5, worry: 0.6 }], pvtRelief: ['B', { dist: 0.8, to: 0.68, side: 0.16 }, { brow: 0.2 }],
  pvtYes: ['B', { dist: 0.85, to: 0.75, side: 0.16 }, { smile: 0.2 }], pvtRifle: ['B', { dist: 0.9, to: 0.7, side: 0.22 }, { brow: -0.7, wide: 0.6 }],
  pvtEyes: ['B', { dist: 0.55, to: 0.4, side: 0.12 }, { brow: -0.6, worry: 0.5, wide: 0.3 }],
};
for (const [name, [who, fr, fc]] of Object.entries(CU)) SHOTB[name] = ({ makeStage }) => {
  const w = world(makeStage); const c = cam(28); const t0 = T0(name), sh = MT.shots.find(s => s[2] === name), d = sh[1] - sh[0];
  const S = who === 'A' ? w.A : w.B, O = who === 'A' ? w.B : w.A, spk = who === 'A' ? 'CPT' : 'PVT', lis = who === 'A' ? 'PVT' : 'CPT';
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + t0 * 0.37); hideFX(w);
    let keys = [];
    if (name === 'pvtRifle') keys = [[0.3, -0.9, 0.02, 0.3]];             // snaps his head to the field
    if (name === 'pvtEyes' || name === 'pvtC') keys = [[0, -0.55, 0.02]];   // still staring at the field
    if (name === 'cptWait') keys = [[0, 0.5, 0.0], [0.5, 0.75, 0.02, 0.4]];
    if (name === 'pvtRelief') keys = [[0, -0.5, 0], [1.0, 0.0, 0.0, 0.6]];
    const [yaw, pit] = turn(t, keys); pose(S, t, { yaw, pitch: pit - 0.03 }); pose(O, t + 1, { pitch: -0.03 });
    const fx = { ...fc }; if (name === 'pvtRelief') { fx.smile = 0.25 * range(t, 1.9, 2.6); fx.brow = 0.2; }
    face(S.p, spk, t0 + t, { ...fx, look: [yaw * 1.2, 0] }, who === 'A' ? 1 : 2); face(O.p, lis, t0 + t, {}, who === 'A' ? 2 : 1);
    const k = easeOut(range(t, 0, d)); overBarrel(w, c, S, O, { dist: lerp(fr.dist, fr.to, k), side: fr.side }); addShake(c, t, name === 'pvtEyes' ? 0.5 : 1.0, 12);
    return MOON({ dof: { focus: lerp(fr.dist, fr.to, k), aperture: 0.004, maxblur: 0.014 } });
  } };
};
export const SHOTS = MT.shots.map(([s, e, name]) => ({ start: s, end: e, build: SHOTB[name], cuts: [] }));
export const BUILDERS = SHOTB;
