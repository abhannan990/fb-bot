// "Why Soldiers Rode on Top of Tanks" - Military Short (19 Dec 2026): crew trick + men in danger.
// Soviet tank desant: the Red Army lacked trucks, so infantry rode on T-34 hulls holding welded-on handrails and jumped
// off when the shooting started; up there they had no armour at all. T-34 model (Sketchfab CC-BY, credits in tiger/assets/credits.json),
// REAL MakeHuman riflemen moving with Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, sparkBurst, tracer, flare, glowTex, smokeSprite, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { ds_ride: K('jp_ride'), ds_jump: K('vb_climbdown'), ht_flinch: K('ht_flinch'), mt_strike: K('mt_strike'), ht_crawl: K('ht_crawl'), sit_shock: K('sit_shock'), st_peek: K('st_peek') });
await preload(['t34']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'NOT ENOUGH TRUCKS', 46],
  [B(3) + 0.4, B(4) - 0.05, 'HANDRAILS', 56],
  [B(4) + 0.3, B(5) - 0.05, 'UP TO 10 MEN', 54],
  [B(6) + 0.3, B(7) - 0.05, 'NO ARMOUR', 56],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'RIDING ON<br>TOP?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.3, bloom: 0.4, ...o });

// ---------- T-34 (faces +x): engine deck x -2.2..-0.7 at y 1.94, turret x -0.6..1.4 ----------
const DECK = 1.94;
const SEATS = [[-0.85, -0.62, 'real_teen', '#8a7a52'], [-1.98, -0.6, 'real_dad', '#7a7050'], [-0.95, 0.62, 'real_dad', '#958560'], [-2.05, 0.58, 'real_teen', '#857a58']];
function rails(T) { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x3a4030, roughness: 0.6, metalness: 0.6 });
  for (const z of [-1, 1]) for (const x of [-0.2, 0.5, 1.1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.018, 6, 16, Math.PI), m); r.position.set(x, 2.3, z * 0.98); g.add(r); }
  return g; }
function rider(scene, who, tint) {
  const p = makeReal({ who, height: who === 'real_teen' ? 1.74 : 1.8, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|coat/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true); p.helmet = h; scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const SIT_Y = 0.0;   // root offset above the deck for the seated clip (set after looking at stills)

// ---------- the steppe road: dust, the T-34 rolls along +x; tank group carries the riders ----------
function world(makeStage, { riders = 4, xr = false } = {}) {
  const scene = makeStage({ shadowSize: 14, sunDir: [-4, 9, -6], sun: 1.9 });
  setSky(scene, 0x7090b4, 0xa8bccc, 0xe0d8bc, 0x6a6040);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xeae4cc); h.groundColor.set(0x5a5036); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#7a7048', '#4e4630', { rep: 40, seed: 7 }); scene.fog = new THREE.Fog(0xd8d2bc, 35, 140);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(400, 5), new THREE.MeshStandardMaterial({ map: noiseTex('#8a7a58', '#6a5a40', { rep: 60, seed: 4, streak: 1 }), roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.y = 0.003; scene.add(road);
  const tank = new THREE.Group(); scene.add(tank); const T = model('t34'); tank.add(T); const R = rails(T); tank.add(R);
  if (xr) xray(T, 0x5ab8ff, 0.14, 0.03);
  const P = []; for (let i = 0; i < riders; i++) { const [x, z, who, tint] = SEATS[i]; const p = rider(scene, who, tint); tank.add(p.root); p.root.position.set(x, DECK + SIT_Y, z); p.root.rotation.y = z < 0 ? Math.PI : 0; P.push(p); }
  // dust behind the tracks
  const dust = []; for (let i = 0; i < 18; i++) { const sp = smokeSprite(0x9a8a68); scene.add(sp); dust.push(sp); }
  let s = 9; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const gm = new THREE.MeshStandardMaterial({ color: 0x8a7a40, roughness: 1 });
  for (let i = 0; i < 160; i++) { const b = new THREE.Mesh(new THREE.ConeGeometry(0.12 + rn() * 0.1, 0.35 + rn() * 0.3, 5), gm); const a = rn() * 6.28, r = 4 + rn() * 40; b.position.set(Math.cos(a) * r + 10, 0.15, Math.sin(a) * r); if (Math.abs(b.position.z) > 3) scene.add(b); }
  return { scene, tank, T, R, P, dust };
}
function roll(w, t, speed = 3) { w.tank.position.x = t * speed; w.tank.position.y = 0.02 * Math.sin(t * 9); w.tank.rotation.z = 0.012 * Math.sin(t * 5.3);
  w.dust.forEach((sp, i) => { const k = ((t * 0.9 + i / 18) % 1); sp.position.set(w.tank.position.x - 3.2 - k * 5, 0.4 + k * 1.6, (i % 2 ? 1 : -1) * (1.3 + k)); sp.scale.setScalar(1 + k * 3); sp.material.opacity = 0.6 * (1 - k); }); }
function ride(w, t, seed = 0) { w.P.forEach((p, i) => { act(p, t, 'ds_ride', { from: 0.4 + i * 0.9 + t * 0.9, speed: 0, yaw: i % 2 ? 0.3 : -0.2 }); face(p, t, { brow: 0.4, worry: 0.3 + 0.2 * (i % 2) }, i + seed); }); }

// 0 hook: low tracking shot, T-34 charging with men clinging to the deck, dust
function s_hook({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(46); const d = D(0);
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 4); ride(w, t); const x = w.tank.position.x; const k = easeOut(range(t, 0, 1.0));
    if (t < 1.55) place(c, [x + lerp(6.5, 3.2, k), lerp(0.6, 1.2, k), lerp(-5.5, -4.2, k)], [x - 1.0, 1.9, 0]);
    else { const k2 = easeOut(range(t, 1.55, d)); place(c, [x + lerp(2.6, 2.2, k2), lerp(2.9, 2.8, k2), lerp(-2.6, -2.3, k2)], [x - 1.4, 2.5, -0.5]); }
    addShake(c, t, t < 1 ? 7 : 2.5, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 not enough trucks: a long column of T-34s on the steppe road, men on every deck, high wide
function s_column({ makeStage, W, H }) {
  const w = world(makeStage, { riders: 2 }); const c = cam(W > H ? 44 : 52); const d = D(1);
  const more = []; for (let i = 1; i < 6; i++) { const T = model('t34'); w.scene.add(T); more.push(T); }
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 3); ride(w, t, 2); more.forEach((T, i) => { T.position.set(w.tank.position.x - (i + 1) * 11, 0, 0); });
    const x = w.tank.position.x; const k = easeInOut(range(t, 0, d)); place(c, [x + lerp(8, 6, k), lerp(9, 12, k), lerp(-12, -16, k)], [x - 18, 0, 0]);
    addShake(c, t, 0.8, 2);
    return DAY();
  } };
}
// 2 they climbed on and held on: close on two riders swaying, the turret behind them
function s_hold({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 38 : 44); const d = D(2), cu = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 3); ride(w, t, 3); w.tank.updateMatrixWorld(true);
    const h = w.P[0].headPos(); const h2 = w.P[1].headPos();
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [h.x + lerp(1.0, 0.8, k), h.y + 0.05, h.z - lerp(0.9, 0.75, k)], [h.x, h.y - 0.1, h.z]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [h2.x - 0.9, h2.y + 0.25, h2.z - lerp(1.6, 1.3, k)], [h2.x + 0.4, h2.y - 0.2, h2.z + 0.2]); }
    addShake(c, t, 2, 3);
    return DAY();
  } };
}
// 3 handrails welded on just for them: x-ray hull, the rails glow orange
function s_rails({ makeStage, W, H }) {
  const w = world(makeStage, { riders: 0, xr: true }); const c = cam(W > H ? 40 : 48); const d = D(3);
  w.R.children.forEach(r => { r.material = new THREE.MeshBasicMaterial({ color: 0xffa030, toneMapped: false }); });
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 0.6); w.R.children.forEach((r, i) => { r.visible = t > 0.2 + i * 0.15; r.scale.setScalar(1 + 0.15 * Math.sin(t * 8 + i)); });
    const x = w.tank.position.x, cu = d * 0.5;
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); const a = lerp(-2.2, -1.8, k); place(c, [x + Math.cos(a) * 5.5, lerp(3.6, 3.2, k), Math.sin(a) * 5.5], [x + 0.3, 2.1, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [x + lerp(3.6, 3.2, k), lerp(3.8, 3.5, k), lerp(-3.4, -3.0, k)], [x + 0.4, 2.1, 0]); }
    addShake(c, t, 0.8, 4);
    return DAY({ exposure: 1.2 });
  } };
}
// 4 up to ten men: riders pop on one by one (4 real men + 6 x-ray silhouettes), counter label
function s_ten({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 42 : 50); const d = D(4);
  const XS = [[-1.42, -0.62, 'real_dad', '#80744e'], [-1.5, 0.6, 'real_teen', '#8c7c54']];
  const ghosts = XS.map(([x, z, who, tint]) => { const p = rider(w.scene, who, tint); w.tank.add(p.root); p.root.position.set(x, DECK + SIT_Y, z); p.root.rotation.y = z < 0 ? Math.PI : 0; w.P.push(p); return p.root; });
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 1.2); ride(w, t, 4); w.P.forEach((p, i) => { p.root.visible = t > 0.05 + i * 0.11; }); 
    const x = w.tank.position.x; const k = easeOut(range(t, 0, d)); place(c, [x + lerp(5.5, 4.6, k), lerp(4.6, 4.2, k), lerp(-5.5, -4.6, k)], [x - 0.5, 1.8, 0]);
    addShake(c, t, 1, 5);
    return DAY();
  } };
}
// 5 shooting starts, they jump down and fight beside it: tracers, a rider leaps off the deck
function s_jump({ makeStage, W, H }) {
  const w = world(makeStage, { riders: 2 }); const c = cam(W > H ? 40 : 48); const d = D(5), cu = d * 0.45;
  const trs = []; for (let i = 0; i < 6; i++) trs.push(tracer(w.scene, V(40, 1.5 + i * 0.2, 25 + i * 3), V(0, 2.2, 0), 0xffc060, 7));
  w.tank.remove(w.P[0].root); w.scene.add(w.P[0].root);
  return { scene: w.scene, camera: c, update(t) {
    roll(w, 0, 0); w.P.slice(1).forEach((p, i) => { act(p, t, 'ds_ride', { from: 1 + t, speed: 0 }); face(p, t, { brow: 0.6, worry: 0.8 }, 9); });
    trs.forEach((tr, i) => tr.set(((t + i * 0.27) % 0.9) / 0.25));
    const p = w.P[0]; const jt = clamp(t / (d * 0.95)); const tc = 0.2 + jt * 3.0;
    p.root.position.set(-0.85, lerp(DECK, 0, easeIn(range(tc, 0.6, 1.4))), lerp(-0.62, -2.2, easeInOut(range(tc, 0.5, 1.5)))); p.root.rotation.y = Math.PI;
    if (tc < 1.45) act(p, t, 'ds_jump', { from: tc, speed: 0 }); else act(p, t, 'st_peek', { from: 0.4 + (tc - 1.45) * 0.9, speed: 0 }); face(p, t, { brow: 0.7, worry: 0.9, jaw: 0.3 }, 7);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [lerp(3.5, 3.0, k), 1.3, lerp(-5.5, -5.0, k)], [-0.9, 1.4, -1.2]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(-4.2, -3.8, k), 0.9, lerp(-4.5, -4.0, k)], [-0.9, 0.8, -1.8]); }
    addShake(c, t, 2.2, 6);
    return DAY();
  } };
}
// 6 no armour up there: a rider flinches as bullets spark on the turret beside him
function s_exposed({ makeStage, W, H }) {
  const w = world(makeStage, { riders: 1 }); const c = cam(W > H ? 38 : 44); const d = D(6); { const hm = w.P[0].helmet; hm.strapC.visible = false; hm.strap = () => {}; hm.hL.visible = hm.hR.visible = false; }
  const hits = []; for (let i = 0; i < 4; i++) { const at = V(-0.4 + i * 0.25, 2.3 + (i % 2) * 0.2, -0.75); hits.push({ sp: sparkBurst(w.scene, at.toArray(), [-0.3, 0.6, -1], { n: 60, len: 0.9, seed: 10 + i }), t0: i * 0.37 }); }
  return { scene: w.scene, camera: c, update(t) {
    roll(w, 0, 0); const p = w.P[0]; act(p, t, 'sit_shock', { from: 0.6 + t * 0.9, speed: 0 }); face(p, t, { brow: 0.8, wide: 0.7, worry: 0.9, jaw: 0.3 }, 11);
    hits.forEach(h => h.sp.set(((t - h.t0) % 1.5 + 1.5) % 1.5));
    const h = p.headPos(); const k = easeOut(range(t, 0, d)); faceCam(c, p, h, lerp(1.1, 0.85, k), 0.45, -0.32, -0.02);
    addShake(c, t, 3, 7);
    return DAY();
  } };
}
// 7 the tank was their ride and their only cover: men crouched behind the hull, tracers passing over
function s_cover({ makeStage, W, H }) {
  const w = world(makeStage, { riders: 2 }); const c = cam(W > H ? 42 : 50); const d = D(7);
  const trs = []; for (let i = 0; i < 5; i++) trs.push(tracer(w.scene, V(30, 2.5 + i * 0.12, 20), V(-30, 2.4 + i * 0.1, -22), 0xffc060, 8));
  w.P.forEach((p, i) => { w.tank.remove(p.root); w.scene.add(p.root); p.root.position.set(-1.4 + i * 1.3, 0, -2.3); p.root.rotation.y = Math.PI; });
  const rics = []; for (let i = 0; i < 3; i++) rics.push({ sp: sparkBurst(w.scene, [-1.6 + i * 1.1, 2.15 + (i % 2) * 0.25, -1.0], [-0.2, 0.8, -0.6], { n: 50, len: 0.7, seed: 20 + i }), t0: i * 0.33 });
  return { scene: w.scene, camera: c, update(t) {
    roll(w, 0, 0); trs.forEach((tr, i) => tr.set(((t + i * 0.23) % 0.6) / 0.5)); rics.forEach(h => h.sp.set(((t - h.t0) % 1.1 + 1.1) % 1.1));
    w.P.forEach((p, i) => { act(p, t, 'st_peek', { from: 0.5 + i * 0.7 + t * 0.8, speed: 0 }); face(p, t, { brow: 0.6, worry: 0.8 }, 12 + i); });
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-1.0, 0.2, k), lerp(0.7, 0.8, k), lerp(-5.6, -5.0, k)], [-0.6, 1.45, -2.0]);
    addShake(c, t, 1.5, 8);
    return DAY();
  } };
}
// 8 loop: back to the hook's low tracking shot
function s_loop({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(46); const d = D(8);
  return { scene: w.scene, camera: c, update(t) {
    roll(w, t, 4); ride(w, t); const x = w.tank.position.x; const k = easeInOut(range(t, 0, d)); place(c, [x + lerp(8, 6.5, k), lerp(0.5, 0.6, k), lerp(-6.2, -5.5, k)], [x - 1.0, 1.9, 0]); addShake(c, t, 2.5, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_column, s_hold, s_rails, s_ten, s_jump, s_exposed, s_cover, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
