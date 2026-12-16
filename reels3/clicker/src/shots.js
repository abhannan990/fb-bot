// "The Toy That Saved Paratroopers on D-Day" - Military Short (16 Dec 2026), growth rules: complete story, ~30 s, loop.
// Look: moonlit Normandy hedgerow field (cold blue moon key, silver highlights, ground mist, far flak + tracers),
// two REAL MakeHuman paratroopers in M1 helmets face to face across a hedge gap, over-the-barrel framing (hands off
// screen), a brass cricket clicker in macro, navy/brass labels, sentence-case captions. Motion: mocap idle + anticipation
// head turns, push-ins, in-shot cuts every 1-1.5 s.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { moonWorld, parachute, c47, clicker, soundRings, m1Rifle, PA, PB } from './clickerkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

await loadCast(['real_dad', 'real_teen']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];   // loop: no fade to black
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('shot', 'l4', B(3) + 1.2), B(4) - 0.05, "DON'T SHOUT", 60],
  [Wd('cricket', 'l5', B(4) + 2.0), B(5) - 0.05, 'TOY CRICKET', 64],
  [Wd('friend', 'l7', B(6) + 1.2), B(7) - 0.05, '2 CLICKS = FRIEND', 52],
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
  p.setFace({ ...f, look: [lk[0] + R(0.9) * 0.05, lk[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.3])) });
}

// ---------- the two paratroopers ----------
function trooper(who, at, ry, tint) {
  const p = makeReal({ who, height: who === 'real_teen' ? 1.76 : 1.8, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true);
  p.root.position.copy(at); p.root.rotation.y = ry;
  return { p, h };
}
function pose(S, t, { yaw = 0, pitch = 0, lean = 0 } = {}) {
  const p = S.p; p.tick(t); p.useClip(null, 0, 1);
  p.setPose({ ...RELAX, spine: [lean, yaw * 0.25, 0], chest: [Math.sin(t * 2.6) * 0.025, yaw * 0.35, 0], neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function world(makeStage) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-3, 9, 7], sun: 1.2 }); const F = moonWorld(scene);
  const A = trooper('real_dad', PA, Math.PI / 2, '#8f8a62'), Bt = trooper('real_teen', PB, -Math.PI / 2, '#a09a70'); scene.add(A.p.root, Bt.p.root);
  const fill = new THREE.PointLight(0x9ab4ff, 0, 3.5, 1.6); scene.add(fill);   // moonlight bounce on the face we look at
  const rifle = m1Rifle(); scene.add(rifle); rifle.visible = false;
  return { scene, F, A, B: Bt, fill, rifle };
}
const MOON = (o = {}) => ({ exposure: 1.75, bloom: 0.55, ...o });
// face-on camera for soldier S, seen from the other soldier's side, with that soldier's rifle in the foreground
function overBarrel(w, c, S, other, t, { dist = 0.95, side = 0.16, up = 0.0, k = 0, rifle = true } = {}) {
  const h = S.p.headPos(), o = other.p.headPos(); const dir = o.clone().sub(h).setY(0).normalize(), right = V(-dir.z, 0, dir.x);
  const pos = h.clone().addScaledVector(dir, dist).addScaledVector(right, side).add(V(0, up - 0.03, 0)); const look = h.clone().add(V(0, -0.05, 0));
  place(c, pos.toArray(), look.toArray());
  w.fill.position.copy(pos).add(V(0, 0.25, 0)); w.fill.intensity = 1.6;
  w.rifle.visible = rifle; if (rifle) { c.updateMatrixWorld(true); const sx = side < 0 ? -1 : 1; w.rifle.position.copy(V(0.06 * sx, -0.105, 0.3).applyMatrix4(c.matrixWorld)); w.rifle.lookAt(V(0.02 * sx, -0.075, -1.3).applyMatrix4(c.matrixWorld)); }
  return { h, pos, look };
}
// HTML tag over a world point
function tag(c, W, H, p, text, color = '#fff', bg = 'rgba(10,20,48,.85)', size = 30) {
  c.aspect = W / H; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
  const v = p.clone().project(c); if (v.z > 1) return '';
  const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H, bw = text.length * size * 0.72 + 30, bh = size + 18;
  const lx = Math.min(Math.max(x - bw / 2, 24), W - 24 - bw), ly = Math.min(Math.max(y - bh - 14, 24), H - 24 - bh);
  return `<div style="position:absolute;left:${lx}px;top:${ly}px;font:900 ${size}px/1 Lab,Cap,sans-serif;color:${color};background:${bg};padding:9px 15px;border-radius:8px;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.5);border:2px solid ${color}">${text}</div>`;
}
const QUESTION = (W, H, t) => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 70 : 96}px/1.02 Lab;color:#ffd84a;-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">FRIEND<br>OR ENEMY?</div>`;

// ============ 0: hook - over the barrel: the teen is in his sights... cut: reverse, the other one is in his ============
function s_hook({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(30); const cut = Math.min(1.5, D(0) * 0.48);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t); const first = t < cut, tt = first ? t : t - cut;
    pose(w.A, t, { yaw: first ? 0 : -0.08, pitch: -0.05 }); pose(w.B, t + 1, { yaw: first ? 0.06 : 0, pitch: -0.05 });
    live(w.A.p, { brow: -0.45, wide: 0.25, look: [0, 0] }, t, 1); live(w.B.p, { brow: -0.4, wide: 0.35 * range(t, 0.3, 0.6), look: [0, 0] }, t, 2);
    const k = easeOut(range(tt, 0, first ? cut : D(0) - cut));
    overBarrel(w, c, first ? w.B : w.A, first ? w.A : w.B, t, { dist: lerp(1.3, 0.95, k), side: first ? 0.14 : -0.14 });
    addShake(c, t, 1.4, 1);
    return MOON({ gfx: QUESTION(W, H, t), dof: { focus: lerp(1.3, 0.95, k), aperture: 0.004, maxblur: 0.014 } });
  } };
}
// ============ 1: friend or enemy? high two-shot across the hedge gap, question tags over each man ============
function s_gap({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 34 : 44); const d = D(1);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 3); pose(w.A, t, { yaw: 0, pitch: -0.05 }); pose(w.B, t + 1, { yaw: 0, pitch: -0.05 });
    live(w.A.p, { brow: -0.4, look: [0, 0] }, t, 1); live(w.B.p, { brow: -0.4, look: [0, 0] }, t, 2); w.rifle.visible = false;
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-4.4, -4.0, k), lerp(2.1, 1.85, k), lerp(1.5, 1.2, k)], [lerp(-0.1, 0.1, k), 1.3, 0]); addShake(c, t, 1, 2);
    w.fill.position.set(-1, 2.6, 2.0); w.fill.intensity = 3.0;
    const g = (t > 0.35 ? tag(c, W, H, w.A.p.headPos().add(V(0, 0.3, 0)), 'FRIEND?', '#7dffa0', undefined, 34) : '') + (t > 0.8 ? tag(c, W, H, w.B.p.headPos().add(V(0, 0.3, 0)), 'ENEMY?', '#ff7a6a', undefined, 34) : '');
    return MOON({ gfx: g });
  } };
}
// ============ 2: D-Day night sky - parachutes drifting down past the moon, C-47s, flak; cut: canopy caught in a tree ============
function s_sky({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 50 : 62); const d = D(2), cut = d * 0.55;
  const chutes = []; const r = (i, k) => Math.abs(Math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1;
  for (let i = 0; i < 26; i++) { const p = parachute({ color: i % 3 ? 0xd8d2b8 : 0x8a8c6a }); const s = 0.7 + r(i, 1) * 0.4; p.scale.setScalar(s); p.userData.p = [(r(i, 2) - 0.5) * 70, 18 + r(i, 3) * 40, -10 - r(i, 4) * 50, 1.2 + r(i, 5)]; w.scene.add(p); chutes.push(p); }
  const lander = parachute({ color: 0xd8d2b8, trooper: false }); lander.scale.setScalar(0.75); w.scene.add(lander);
  const planes = [0, 1, 2].map(i => { const p = c47(); p.userData.p = [-60 + i * 9, 48 + i * 4, -40 - i * 7]; w.scene.add(p); return p; });
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 5); w.rifle.visible = false; w.B.p.root.visible = false; w.A.p.root.visible = t >= cut; pose(w.A, t, { pitch: 0.15 });
    chutes.forEach(p => { const [x, y, z, sp] = p.userData.p; p.position.set(x + Math.sin(t * 0.5 + x) * 0.6, y - t * sp, z); p.rotation.z = Math.sin(t * 0.8 + x) * 0.08; });
    planes.forEach(p => { const [x, y, z] = p.userData.p; p.position.set(x + t * 18, y, z); });
    lander.visible = t >= cut; if (t < cut) { const k = easeInOut(range(t, 0, cut)); place(c, [0, 1.4, 4], [lerp(-4, 4, k), lerp(34, 22, k), -40]); }
    else { const k = range(t, cut, d), ke = easeOut(k); lander.position.set(3.2 - k * 0.6, lerp(7.6, 5.4, ke), 0.8); lander.rotation.z = Math.sin(t * 1.7) * 0.07; w.A.p.root.position.set(lander.position.x, lander.position.y - 4.96, 0.8); w.A.p.root.rotation.set(0, -0.35, -lander.rotation.z); place(c, [lerp(-0.6, -0.2, ke), lerp(1.4, 1.6, ke), 7.6], [lander.position.x, lerp(4.4, 3.3, ke), 0.8]); }
    addShake(c, t, 1.2, 3); w.fill.intensity = 0;
    return MOON({ bloom: 0.8, exposure: 1.4 });
  } };
}
// ============ 3: shouting a name could get you shot - the older one's face, a sharp turn toward a sound ============
function s_shout({ makeStage }) {
  const w = world(makeStage); const c = cam(28);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 7); const [yaw, pit] = turn(t, [[0.25, -0.5, 0.02], [1.3, 0.05, -0.04, 0.5]]); pose(w.A, t, { yaw, pitch: pit }); pose(w.B, t, {});
    live(w.A.p, { brow: -0.5, wide: 0.35 * range(t, 0.25, 0.45), look: [yaw * 1.4, 0] }, t, 4);
    const k = easeOut(range(t, 0, D(3))); overBarrel(w, c, w.A, w.B, t, { dist: lerp(0.85, 0.65, k), side: -0.25, rifle: false });
    addShake(c, t, 1.2 + 4 * Math.exp(-Math.max(0, t - 0.3) * 6) * (t > 0.25 ? 1 : 0), 4);
    return MOON({ dof: { focus: 0.7, aperture: 0.004, maxblur: 0.014 } });
  } };
}
// ============ clicker macro (used by 4, 5, 6) ============
function clickStage(makeStage) {
  const w = world(makeStage); const K = clicker(); K.position.set(-0.6, 1.25, 0.45); w.scene.add(K);
  const R = soundRings(3); R.position.copy(K.position); w.scene.add(R); w.A.p.root.visible = false;
  const glint = new THREE.PointLight(0xffe2b0, 0.6, 0.6, 2); glint.position.copy(K.position).add(V(0.05, 0.12, 0.08)); w.scene.add(glint);
  return { ...w, K, R };
}
function s_toy({ makeStage, W, H }) {
  const w = clickStage(makeStage); const c = cam(W > H ? 24 : 30); const d = D(4);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 9); w.rifle.visible = false; pose(w.A, t, {}); pose(w.B, t, {});
    const k = easeInOut(range(t, 0, d)); w.K.rotation.set(0.25, lerp(-0.9, 0.5, k), 0.15); w.K.position.y = 1.25 + Math.sin(t * 1.5) * 0.004;
    const a = lerp(0.7, -0.2, k); place(c, [-0.6 + Math.sin(a) * lerp(0.22, 0.13, k), 1.25 + lerp(0.09, 0.05, k), 0.45 + Math.cos(a) * lerp(0.22, 0.13, k)], [-0.6, 1.25, 0.45]);
    w.fill.position.set(-0.45, 1.45, 0.7); w.fill.intensity = 0.8; w.R.set([], t);
    return MOON({ exposure: 1.35, bloom: 0.7, dof: { focus: lerp(0.24, 0.15, k), aperture: 0.02, maxblur: 0.02 } });
  } };
}
// 5: one click asks "who's there?" - the tongue snaps (ring), cut: the teen hears it
function s_click1({ makeStage, W, H }) {
  const w = clickStage(makeStage); const c = cam(W > H ? 24 : 30); const d = D(5), tc = 0.45, cut = Math.min(1.15, d * 0.55);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 11); pose(w.A, t, {}); const [yaw, pit] = turn(t, [[cut + 0.1, -0.35, 0.03]]); pose(w.B, t, { yaw, pitch: pit });
    live(w.B.p, { brow: -0.2 + 0.5 * range(t, cut + 0.1, cut + 0.3), wide: 0.5 * range(t, cut + 0.1, cut + 0.3), look: [yaw * 1.5, 0] }, t, 5);
    w.K.flex(t < tc ? range(t, 0.1, tc) : Math.max(0, 1 - (t - tc) / 0.04)); w.K.rotation.set(0.3, 0.2, 0.1); w.R.set([tc], t, 0.07);
    if (t < cut) { w.rifle.visible = false; const k = easeOut(range(t, 0, cut)); place(c, [-0.6 + 0.04, 1.25 + 0.1, 0.45 + lerp(0.24, 0.19, k)], [-0.6, 1.25, 0.45]); w.fill.position.set(-0.45, 1.45, 0.7); w.fill.intensity = 0.8;
      addShake(c, t, 0.6 + (t > tc && t < tc + 0.15 ? 5 : 0), 5); return MOON({ dof: { focus: 0.21, aperture: 0.02, maxblur: 0.02 } }); }
    const k = easeOut(range(t, cut, d)); overBarrel(w, c, w.B, w.A, t, { dist: lerp(0.9, 0.7, k), side: 0.2, rifle: false }); addShake(c, t, 1, 6);
    return MOON({ dof: { focus: 0.8, aperture: 0.004, maxblur: 0.014 } });
  } };
}
// 6: two clicks back = friend - low two-shot, two ring pulses from the teen, green FRIEND tag
function s_click2({ makeStage, W, H }) {
  const w = clickStage(makeStage); const c = cam(W > H ? 34 : 42); const d = D(6);
  const R2 = soundRings(3, 0x8dffb0); w.scene.add(R2);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 13); w.rifle.visible = false; w.K.visible = false; w.A.p.root.visible = true; pose(w.A, t, { yaw: 0.05 }); pose(w.B, t, { yaw: -0.05 });
    live(w.A.p, { brow: 0.1 * range(t, 0.9, 1.2), look: [0, 0] }, t, 1); live(w.B.p, { brow: 0, look: [0, 0] }, t, 2);
    const hb = w.B.p.headPos(); R2.position.set(hb.x - 0.15, hb.y - 0.45, hb.z + 0.1); R2.rotation.y = Math.PI / 2; R2.set([0.2, 0.5], t, 0.6);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-4.0, -3.6, k), 1.55, lerp(1.3, 1.0, k)], [lerp(0.1, 0.3, k), 1.45, 0]); addShake(c, t, 0.8, 7);
    w.fill.position.set(-0.5, 2.2, 1.6); w.fill.intensity = 3.0;
    return MOON({ gfx: t > 0.85 ? tag(c, W, H, w.B.p.headPos().add(V(0, 0.3, 0)), 'FRIEND', '#7dffa0', undefined, 38) : '' });
  } };
}
// 7: no clicker? the password - FLASH from the older one, cut on "Thunder" to the teen answering
function s_pass({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(28); const d = D(7), cut = Math.max(1.0, Math.min(d - 0.8, Wd('thunder', 'l8', B(7) + d * 0.7) - B(7) - 0.15));
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 15); const first = t < cut; pose(w.A, t, { yaw: 0.04, pitch: -0.03 }); pose(w.B, t, { yaw: -0.04, pitch: -0.03 });
    live(w.A.p, { brow: -0.2, look: [0, 0] }, t, 1); live(w.B.p, { brow: -0.1, look: [0, 0] }, t, 2);
    const tt = first ? t : t - cut, k = easeOut(range(tt, 0, first ? cut : d - cut));
    overBarrel(w, c, first ? w.A : w.B, first ? w.B : w.A, t, { dist: lerp(0.95, 0.75, k), side: first ? -0.2 : 0.2, rifle: false }); addShake(c, t, 1, 8);
    const word = first ? (t > Wd('flash', 'l8', B(7) + 1.5) - B(7) - 0.05 ? 'FLASH' : '') : 'THUNDER';
    const g = word ? `<div style="position:absolute;left:50%;top:${H * 0.12}px;transform:translateX(-50%) scale(${1.15 - 0.15 * backOut(range(tt, 0, 0.25))});font:900 ${W > H ? 60 : 80}px/1 Lab;color:#fff;background:rgba(10,20,48,.88);border:4px solid ${first ? '#ffd84a' : '#7dffa0'};border-radius:18px;padding:16px 30px">"${word}"</div>` : '';
    return MOON({ gfx: g, dof: { focus: 0.85, aperture: 0.004, maxblur: 0.014 } });
  } };
}
// 8: payoff - a child's toy: crane up from the two men to the moonlit field, canopies in the trees
function s_pay({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 40 : 52); const d = D(8);
  const chutes = [[-6.3, 3.6, -5.2], [7.3, 3.8, 4.6], [-7.8, 3.2, 6.2]].map(([x, y, z], i) => { const p = parachute({ color: 0xe0dac4, trooper: false }); p.position.set(x, y, z); p.rotation.set(0.8, i, 0.4); p.scale.setScalar(0.8); w.scene.add(p); return p; });
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 17); w.rifle.visible = false; pose(w.A, t, { yaw: 0.05 }); pose(w.B, t, { yaw: -0.05 });
    live(w.A.p, { smile: 0.15 * range(t, 0.4, 1.0), look: [0, 0] }, t, 1); live(w.B.p, { smile: 0.15 * range(t, 0.5, 1.1), look: [0, 0] }, t, 2);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-4.2, -3.0, k), lerp(1.9, 7.5, k), lerp(1.4, 9.5, k)], [lerp(-0.1, 0, k), lerp(1.3, 0.8, k), 0]); addShake(c, t, 0.8, 9);
    w.fill.position.set(0, 2.4, 1.8); w.fill.intensity = 2.0 * (1 - k * 0.6);
    return MOON({ bloom: 0.7 });
  } };
}
// 9: loop - push back in toward the teen over the barrel; ends on the hook's opening frame
function s_loop({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(30); const d = D(9);
  return { scene: w.scene, camera: c, update(t) {
    w.F.update(t + 19); pose(w.A, t, { pitch: -0.05 }); pose(w.B, t + 1, { pitch: -0.05 });
    live(w.A.p, { brow: -0.4, look: [0, 0] }, t, 1); live(w.B.p, { brow: -0.4, look: [0, 0] }, t, 2);
    const k = easeInOut(range(t, 0, d)); overBarrel(w, c, w.B, w.A, t, { dist: lerp(2.0, 1.3, k), side: 0.14, up: lerp(0.08, 0, k) }); addShake(c, t, 1.2, 1);
    return MOON({ dof: { focus: lerp(2.0, 1.3, k), aperture: 0.004, maxblur: 0.014 } });
  } };
}

const BUILD = [s_hook, s_gap, s_sky, s_shout, s_toy, s_click1, s_click2, s_pass, s_pay, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = { s_hook, s_gap, s_sky, s_shout, s_toy, s_click1, s_click2, s_pass, s_pay, s_loop };
