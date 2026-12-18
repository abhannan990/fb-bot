// "The Secret Door in the Floor of a Sherman Tank" - Military Short (18 Dec 2026): tank crew trick, one man in danger.
// The M4 Sherman had an escape hatch in the hull floor behind the bow gunner. Look: overcast grey-green Normandy day, wet mud,
// hedgerows, the real Sherman model (Sketchfab CC-BY, credits in tiger/assets/credits.json), bullets sparking on the top hatches,
// an X-ray hull with the floor hatch glowing, a REAL MakeHuman tanker (leather crash helmet) moving with Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { flyingHelmet } from './pilotkit.js';
import { conformGear, skinBind } from './clipcheck.js';
import { preload, model, xray, ground, setSky, smoke, sparkBurst, tracer, flare, smokeSprite, glowTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen'], { ht_lever: K('ht_lever'), ht_crawl: K('ht_crawl'), ht_flinch: K('ht_flinch'), vb_crawlout: K('vb_crawlout'), sit_shock: K('sit_shock') });
await preload(['sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(3) + 0.5, B(4) - 0.05, 'ESCAPE HATCH', 50],
  [B(5) + 0.9, B(6) - 0.05, '30 TONNES OF STEEL', 38],
  [B(8) + 0.3, B(9) - 0.05, 'FURY (2014)', 52],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'NO WAY OUT?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 74}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a.replace(' WAY', '<br>WAY')}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.45, ...o });

// ---------- the tanker ----------
function tanker(scene) {
  const p = makeReal({ who: 'real_teen', height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && /suit|shirt|jacket|pants|trous|sweater/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0x4a4a30); m.material.roughness = 0.95; } });   // olive coveralls
  flyingHelmet(p, { col: '#3a2a1a' }); { const clr = o => o.userData.conform ? 0.0045 : null; conformGear(p.root, clr); conformGear(p.root, clr); }
  { let body = null; p.root.traverse(o => { if (o.isSkinnedMesh && /\.body$/.test(o.material?.name || '')) body = o; });
    const gear = []; p.B.Head.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o.userData.conform && o.geometry.type !== 'SphereGeometry') gear.push(o); });
    if (body) { p.root.updateMatrixWorld(true); gear.forEach(o => skinBind(o, body)); } }
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };

// ---------- the field: wet Normandy mud, hedgerows, the Sherman, smoke from its engine deck ----------
const HX = 1.25, HZ = -0.45, TOP = 2.55;   // TOP = turret roof (the box max is the antenna tip)   // floor hatch under the bow gunner (tank faces +x, his side = -z)
function field(makeStage, { xr = false } = {}) {
  const scene = makeStage({ shadowSize: 14, sunDir: [-4, 9, 5], sun: 1.6 });
  setSky(scene, 0x8a98a8, 0xaab4bc, 0xc4c8c4, 0x5a5a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd8dccc); h.groundColor.set(0x4a4636); h.intensity = 1.1; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#4a4232', '#2e2a20', { rep: 30, seed: 5 });
  scene.fog = new THREE.Fog(0xb4b8b0, 30, 110);
  const T = model('sherman2'); scene.add(T); const tb = new THREE.Box3().setFromObject(T); console.log('sherman box', JSON.stringify(tb.min), JSON.stringify(tb.max));
  if (xr) xray(T, 0x5ab8ff, 0.13, 0.03);
  // hedgerows: dark green lumps along two field edges
  const hm = new THREE.MeshStandardMaterial({ color: 0x2e3a22, roughness: 1 }); let s = 4; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 60; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + rn() * 1.4, 1), hm); const side = i % 2; b.position.set(side ? -30 + i * 1.2 : 26 + rn() * 3, 0.9 + rn() * 0.8, side ? 22 + rn() * 3 : -30 + i * 1.1); b.scale.y = 0.8 + rn() * 0.5; b.castShadow = true; scene.add(b); }
  // ditch behind the tank (dark furrow)
  const ditch = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 30), new THREE.MeshStandardMaterial({ color: 0x1e1a14, roughness: 1 })); ditch.rotation.x = -Math.PI / 2; ditch.position.set(-7.5, 0.004, 0); scene.add(ditch);
  // floor hatch plate (hinged at its front edge)
  const hinge = new THREE.Group(); hinge.position.set(HX + 0.3, tb.min.y + 0.43, HZ); scene.add(hinge);
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.035, 0.55), new THREE.MeshStandardMaterial({ color: xr ? 0xffc040 : 0x15170f, roughness: 0.85, metalness: 0.3, emissive: xr ? 0xff9a20 : 0x000000, emissiveIntensity: xr ? 0.8 : 0 })); plate.position.x = -0.3; hinge.add(plate);
  // engine-deck fire + smoke column
  const sm = smoke(scene, [-1.8, 2.2, 0], { n: 26, r: 0.8, h: 6, size: 3.2, color: 0x2a2826, op: 0.7, seed: 3 });
  const fl = flare(scene, [-1.9, 2.1, 0], 0xff8a30, 2.2, 18);
  return { scene, T, tb, hinge, plate, sm, fl };
}
const smokeTick = (w, t) => { w.sm.children.forEach((p, i) => { const b = p.userData.base, k = (t * 0.25 + p.userData.k) % 1; p.position.set(b.x + k * 1.6, 2.2 + k * 7, b.z + Math.sin(i + t) * 0.3); p.scale.setScalar(2.2 + k * 4); p.material.opacity = 0.65 * (1 - k); }); w.fl.scale.setScalar(2 + 0.5 * Math.sin(t * 17)); };
// bullets: tracers from the far hedge (+x, +z side) ending in spark bursts on the turret hatches
function bullets(w, n = 6, seed = 1) {
  const S = []; let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const top = TOP;
  for (let i = 0; i < n; i++) { const hit = V(-0.4 + rn() * 0.9, top - 0.05, -0.4 + rn() * 0.8); const from = V(40, 2.5 + rn(), 30 + rn() * 10);
    S.push({ tr: tracer(w.scene, from, hit, 0xffc060, 8), sp: sparkBurst(w.scene, hit.toArray(), [-0.6, 1, -0.4], { n: 80, len: 1.5, seed: 3 + i }), t0: i * 0.23 + rn() * 0.15 }); }
  return t => S.forEach(b => { const a = ((t - b.t0) % 1.6 + 1.6) % 1.6; b.tr.set(a / 0.25); b.sp.set(a - 0.25); });
}

// 0 hook: sparks on the turret hatch (close), then the bow gunner flinching inside
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const fire = bullets(w, 7, 2); const p = tanker(w.scene); const c = cam(36); const d = D(0), cut = 1.3;
  p.root.position.set(HX, w.tb.min.y + 0.5, HZ); p.root.rotation.y = Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t); fire(t + 0.3); act(p, t, 'ht_flinch', { from: t < cut ? 0 : 1.6 + (t - cut) * 0.7, speed: 0, pitch: 0.5 }); face(p, t, { brow: 0.6, wide: 0.7, worry: 0.8, jaw: 0.2 }, 1);
    if (t < cut) { const k = easeOut(range(t, 0, 0.8)); place(c, [lerp(3.4, 1.6, k), TOP + lerp(1.3, 0.4, k), lerp(3.2, 1.5, k)], [-0.1, TOP - 0.35, -0.1], lerp(0.25, 0, k)); p.root.visible = false; }
    else { p.root.visible = true; if (!w.xd) { xray(w.T, 0x5ab8ff, 0.12, 0.03); w.xd = 1; } const h = p.headPos(), k = easeOut(range(t, cut, d)); faceCam(c, p, h, lerp(0.95, 0.75, k), 0.22, -0.22, -0.06); }
    addShake(c, t, t < 1.0 ? 4.5 : 2.2, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 Normandy 1944, a Sherman is hit and burns: low wide orbit, smoke column, then a push-in on the engine fire
function s_hit({ makeStage, W, H }) {
  const w = field(makeStage); const fire = bullets(w, 5, 7); const c = cam(W > H ? 40 : 50); const d = D(1), c1 = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 2); fire(t);
    const c0 = d * 0.34, c2 = d * 0.68;
    if (t < c0) { const k = easeInOut(range(t, 0, c0)); const a = lerp(0.9, 0.6, k); place(c, [Math.cos(a) * 11, lerp(1.2, 1.7, k), Math.sin(a) * 11], [0, 1.4, 0]); }
    else if (t < c2) { const k = easeOut(range(t, c0, c2)); place(c, [lerp(-6, -5, k), 3.4, lerp(5, 4, k)], [-1.6, 2.2, 0]); }
    else { const k = easeOut(range(t, c2, d)); place(c, [lerp(7.5, 6.2, k), 0.7, lerp(-2.5, -2.0, k)], [0, 1.5, 0]); }
    addShake(c, t, 1.2, 2);
    return DAY();
  } };
}
// 2 the top hatches face the enemy guns: over-the-turret view toward the far hedge, tracers coming in, sparks
function s_hatches({ makeStage, W, H }) {
  const w = field(makeStage); const fire = bullets(w, 8, 11); const c = cam(W > H ? 44 : 54); const d = D(2);
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 4); fire(t + 0.6); const k = easeOut(range(t, 0, d));
    place(c, [lerp(-2.2, -1.8, k), TOP + lerp(0.8, 0.6, k), lerp(-1.8, -1.4, k)], [3, TOP - 0.6, 2]);
    addShake(c, t, 1.6, 3);
    return DAY();
  } };
}
// 3 a door in the floor: X-ray hull, the floor hatch glows, the gunner seated above it
function s_xray({ makeStage, W, H }) {
  const w = field(makeStage, { xr: true }); const p = tanker(w.scene); const c = cam(W > H ? 40 : 48); const d = D(3);
  p.root.position.set(HX, w.tb.min.y + 0.5, HZ); p.root.rotation.y = Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 5); act(p, t, 'ht_flinch', { from: 2.0, speed: 0.6 }); face(p, t, { brow: 0.3, worry: 0.6 }, 2);
    w.plate.material.emissiveIntensity = 0.6 + 0.4 * Math.sin(t * 8);
    const cx = d * 0.5; if (t < cx) { const k = easeInOut(range(t, 0, cx)); place(c, [lerp(5.5, 4.4, k), lerp(0.9, 0.75, k), lerp(-4.5, -3.7, k)], [HX, w.tb.min.y + 0.7, HZ]); }
    else { const k = easeOut(range(t, cx, d)); place(c, [HX + lerp(1.9, 1.5, k), 1.6, HZ - lerp(1.5, 1.2, k)], [HX, w.tb.min.y + 0.45, HZ]); }
    addShake(c, t, 0.8, 4);
    return DAY({ exposure: 1.15 });
  } };
}
// 4 he pulls the lever, the hatch drops into the mud (x-ray close, then under-hull view of the plate falling)
function s_lever({ makeStage, W, H }) {
  const w = field(makeStage, { xr: true }); const p = tanker(w.scene); const c = cam(W > H ? 38 : 46); const d = D(4), drop = d * 0.45;
  p.root.position.set(HX, w.tb.min.y + 0.5, HZ); p.root.rotation.y = Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 6); act(p, t, 'ht_lever', { from: 0.3, speed: 1.0 }); face(p, t, { brow: 0.5, jaw: 0.3, worry: 0.7 }, 3);
    w.hinge.position.y = lerp(w.tb.min.y + 0.43, 0.02, easeIn(range(t, drop, drop + 0.3))); w.hinge.rotation.z = -0.12 * easeIn(range(t, drop, drop + 0.3));
    if (t < drop) { const h = p.headPos(), k = easeOut(range(t, 0, drop)); place(c, [h.x + lerp(2.4, 2.0, k), h.y + 0.1, h.z - lerp(2.4, 2.0, k)], [HX, w.tb.min.y + 0.8, HZ]); }
    else { const k = easeOut(range(t, drop, d)); place(c, [HX + lerp(2.8, 2.4, k), 0.3, HZ - lerp(2.4, 2.0, k)], [HX, 0.3, HZ]); }
    addShake(c, t, t > drop + 0.3 && t < drop + 0.6 ? 6 : 1, 5);
    return DAY({ exposure: 1.15 });
  } };
}
// 5 he slides out under thirty tonnes of steel: low camera beside the tracks, he crawls out from under the belly
function s_under({ makeStage, W, H }) {
  const w = field(makeStage); const p = tanker(w.scene); const c = cam(W > H ? 42 : 52); const d = D(5);
  w.hinge.position.y = 0.02; w.hinge.rotation.z = -0.12; p.root.position.set(HX + 0.3, 0.16, HZ); p.root.rotation.y = Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 7); act(p, t, 'ht_crawl', { from: 0.2, speed: 0.8 }); face(p, t, { brow: 0.5, worry: 0.8 }, 4);
    const h = p.headPos(), cu = d * 0.5, k = easeOut(range(t, t < cu ? 0 : cu, t < cu ? cu : d)); if (t < cu) place(c, [h.x + lerp(2.0, 1.6, k), 0.22, HZ - 0.55], [h.x - 0.3, 0.2, h.z]); else place(c, [h.x + lerp(2.4, 2.0, k), 0.42, HZ + lerp(0.9, 0.7, k)], [h.x - 0.4, 0.22, h.z]);
    addShake(c, t, 1, 6);
    return DAY({ exposure: 1.3 });
  } };
}
// 6 the whole tank is his shield: wide side, tracers smack the hull above him, he lies safe underneath
function s_shield({ makeStage, W, H }) {
  const w = field(makeStage); const fire = bullets(w, 8, 19); const p = tanker(w.scene); const c = cam(W > H ? 40 : 50); const d = D(6);
  w.hinge.position.y = 0.02; w.hinge.rotation.z = -0.12; p.root.position.set(-1.9, 0.16, HZ); p.root.rotation.y = -Math.PI / 2;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 8); fire(t + 1.1); act(p, t, 'ht_crawl', { from: 2.0, speed: 0.4 }); face(p, t, { brow: 0.4, worry: 0.7 }, 5);
    const k = easeOut(range(t, 0, d)); place(c, [lerp(-5.6, -4.8, k), lerp(0.4, 0.36, k), lerp(-1.9, -1.5, k)], [-1.4, 0.75, HZ]);
    addShake(c, t, 1.4, 7);
    return DAY({ gfx: `<svg style="position:absolute;inset:0" viewBox="0 0 ${W} ${H}"><path d="M${W * 0.5} ${H * 0.2} L${W * 0.5} ${H * 0.36}" stroke="#ff3b30" stroke-width="14" marker-end="url(#a)"/><defs><marker id="a" markerWidth="4" markerHeight="4" refX="2" refY="2" orient="auto"><path d="M0,0 L4,2 L0,4 Z" fill="#ff3b30"/></marker></defs></svg>` });
  } };
}
// 7 he crawls to the ditch behind it, out of sight: follow from behind and low
function s_ditch({ makeStage, W, H }) {
  const w = field(makeStage); const p = tanker(w.scene); const c = cam(W > H ? 42 : 52); const d = D(7);
  w.hinge.position.y = 0.02; w.hinge.rotation.z = -0.12;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 9); const x = lerp(-3.6, -6.4, range(t, 0, d)); p.root.position.set(x, 0.16, HZ); p.root.rotation.y = -Math.PI / 2;
    act(p, t, 'ht_crawl', { from: 0.5, speed: 1.0 }); face(p, t, { brow: 0.4, worry: 0.6 }, 6);
    const k = easeOut(range(t, 0, d)); place(c, [x + lerp(3.2, 2.6, k), lerp(1.4, 1.1, k), HZ - lerp(2.6, 2.2, k)], [x - 1.0, 0.3, HZ]);
    addShake(c, t, 1, 8);
    return DAY();
  } };
}
// 8 the movie Fury shows this exact hatch: slow macro push on the open hatch in the mud, sun breaking through smoke
function s_fury({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 36 : 44); const d = D(8);
  w.hinge.position.y = 0.02; w.hinge.rotation.z = -0.12;
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t + 10); const k = easeInOut(range(t, 0, d));
    const cf = d * 0.5; if (t < cf) place(c, [HX + lerp(3.6, 3.0, k), lerp(0.42, 0.36, k), HZ - 0.2], [HX, 0.05, HZ]);
    else { const k2 = easeOut(range(t, cf, d)); place(c, [HX + lerp(2.4, 2.1, k2), 0.5, HZ + lerp(0.7, 0.5, k2)], [HX, 0.03, HZ]); }
    addShake(c, t, 0.6, 9);
    return DAY({ exposure: 1.3 });
  } };
}
// 9 loop: "Because in that tank," -> back to the hook's spark close-up
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const fire = bullets(w, 7, 2); const c = cam(36); const d = D(9);
  return { scene: w.scene, camera: c, update(t) {
    smokeTick(w, t - d); fire(t - d + 0.3); const k = easeInOut(range(t, 0, d));
    place(c, [lerp(2.6, 2.0, k), TOP + lerp(0.75, 0.55, k), lerp(2.5, 1.9, k)], [-0.1, TOP - 0.35, -0.1]); addShake(c, t, 2.2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_hit, s_hatches, s_xray, s_lever, s_under, s_shield, s_ditch, s_fury, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
