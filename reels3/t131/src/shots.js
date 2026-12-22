// "Tiger 131": one 6-pounder shot from a British Churchill hit a Tiger's gun barrel, bounced into the turret ring and jammed it; the crew bailed out,
// the British shipped it home, and today it is the only Tiger in the world that still runs (Tunisia, April 1943) - Military Short (22 Dec 2026, real look).
// Models: Tiger I by M1RON (Sketchfab CC BY), low-poly Churchill Mk. VII by D_U (Sketchfab CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed;
// Poly Haven CC0 ground/sky/rocks/shrubs.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_48d_partly_cloudy_puresky_2k', 'farm_field_puresky_2k'], texs: ['dry_ground_rocks', 'dry_ground_01', 'grass_path_2', 'forest_ground_04'], models: ['shrub_01', 'shrub_02', 'shrub_04', 'rock_07', 'rock_09', 'dead_tree_trunk', 'grass_medium_01', 'island_tree_02'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['tiger', 'churchill']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { run: K('vb_run2'), point: K('fb_point'), look: K('kn_look'), idle: Q('q_Idle_Loop'), walk: Q('q_Walk_Loop'), climb: K('vb_climbdown') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'ALWAYS<br>FIRST?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.28}px;text-align:center;font:900 78px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;

// plain explainer tag: dot on the 3D point, line, solid label box (readable at phone size)
let TT = 0;   // shot-local time, set at the top of every update (drives the motion graphics)
const ck = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - ck(x), 3);
// motion-designed callout: dot pops, line draws itself, glass label slides + fades in (t0 = when it appears in the shot)
const TAG = (c, W, H, at, text, dx = 160, dy = -160, col = '#ffd400', t0 = 0) => { c.updateMatrixWorld(true); const p = at.clone().project(c); if (p.z > 1) return ''; const ax = (p.x + 1) / 2 * W, ay = (1 - p.y) / 2 * H;
  if (ax < -50 || ax > W + 50 || ay < -50 || ay > H + 50) return ''; const age = TT - t0; if (age < 0) return '';
  const bw = String(text).replace(/<[^>]*>/g, '').length * 30 + 70; let tx = ax + dx, ty = Math.min(Math.max(ay + dy, 90), H * 0.62); const left = Math.min(Math.max(dx >= 0 ? tx - 14 : tx - bw + 14, 24), W * 0.85 - bw); tx = Math.min(Math.max(tx, left + 20), left + bw - 20);
  const kd = eo(age / 0.18), kl = eo((age - 0.08) / 0.28), kb = eo((age - 0.25) / 0.3), lx = ax + (tx - ax) * kl, ly = ay + (ty - ay) * kl;
  return `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${W}" height="${H}"><defs><filter id="gl"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`
    + `<circle cx="${ax}" cy="${ay}" r="${26 * kd * (1 + 0.15 * Math.sin(age * 6))}" fill="none" stroke="${col}" stroke-width="3" opacity="${0.6 * kd}"/>`
    + `<line x1="${ax}" y1="${ay}" x2="${lx}" y2="${ly}" stroke="${col}" stroke-width="5" filter="url(#gl)" stroke-linecap="round"/><circle cx="${ax}" cy="${ay}" r="${11 * kd}" fill="${col}" filter="url(#gl)"/></svg>`
    + `<div style="position:absolute;left:${left}px;top:${ty - 36}px;opacity:${kb};transform:translateY(${(1 - kb) * 24}px) scale(${0.92 + 0.08 * kb});transform-origin:${dx >= 0 ? 'left' : 'right'} center;`
    + `background:linear-gradient(135deg,rgba(16,20,14,.9),rgba(44,50,36,.78));border:2px solid ${col}aa;border-left:12px solid ${col};border-radius:12px;box-shadow:0 0 26px ${col}55,0 10px 26px rgba(0,0,0,.55);`
    + `color:#fff;font:900 44px/1 Lab;letter-spacing:1px;padding:14px 22px 14px 18px;white-space:nowrap;text-shadow:0 2px 8px rgba(0,0,0,.6)">${text}</div>`; };
// comparison panel: glass card, bars grow and numbers count up (t0 per row)
const surf = (T, from, dir) => { const ms = []; T.traverse(o => { if (o.isMesh && !o.userData.noClip && o.visible) ms.push(o); }); const rc = new THREE.Raycaster(T.localToWorld(from.clone()), dir.clone().normalize()); const h = rc.intersectObjects(ms, false)[0]; return h ? T.worldToLocal(h.point.clone()) : null; };
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in

const RN = seed => { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
const tbox = T => { const b = new THREE.Box3(); T.updateMatrixWorld(true); const inv = T.matrixWorld.clone().invert(); T.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.visible) { o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv)); } }); return b; };
const mid = b => (b.min.x + b.max.x) / 2;

// ================= a Normandy field, summer 1944: grass, a farm track, hedgerows of shrubs and trees =================
function field(makeStage, { tanks = [], az = 2.2, fog = 0.008, seed = 4, flats = [], night = 0 } = {}) {
  const sc = makeStage({ shadowSize: 18, sunDir: [-6, 5, 4], sun: 1.8 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(night ? 0x8aa0d8 : 0xfff2dc); key.intensity = night ? 0.5 : 2.0;
  realSky(sc, 'farm_field_puresky_2k', { az, bg: night ? 0.18 : 1.0, env: night ? 0.22 : 0.85, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(night ? 0x5a6a98 : 0xd8e4f4); h.groundColor.set(0x5a6040); h.intensity = night ? 0.25 : 0.45; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = night ? 0.12 : 0.4; });
  const c = key.shadow.camera; c.left = c.bottom = -18; c.right = c.top = 18; c.far = 70; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 3;
  const flat = tanks.map(([x, z]) => [x, z, 8]).concat(flats);
  terrain(sc, { a: 'grass_path_2', b: 'forest_ground_04', tint: 0xd6dcc0, tintB: 0xc8ccb0, rep: 3.0, amp: 0.6, flat, craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(night ? 0x1a2236 : 0xc9d4dc, fog);
  const hAt = sc.userData.heightAt || (() => 0); const clr = flat.map(([x, z, r]) => [x, z, r + 1]); const rn = RN(seed + 3);
  // hedgerow walls around the field (bocage): dense shrubs + trees as cards
  for (const [x0, z0, x1, z1] of [[-40, -22, 40, -22], [-40, 26, 40, 26], [-34, -22, -34, 26], [36, -22, 36, 26]]) {
    const L = Math.hypot(x1 - x0, z1 - z0); for (let d = 0; d < L; d += 2.2) { const k = d / L, x = lerp(x0, x1, k) + (rn() - 0.5), z = lerp(z0, z1, k) + (rn() - 0.5);
      const p = prop(['shrub_01', 'shrub_02', 'shrub_04'][Math.floor(rn() * 3)], 2.6 + rn() * 1.6); p.position.set(x, hAt(x, z) - 0.2, z); p.rotation.y = rn() * 6; sc.add(p);
      if (rn() < 0.22) { const tr = cardTree('island_tree_02', 9 + rn() * 5, 0xa8b890); tr.position.set(x, hAt(x, z) - 0.2, z); tr.rotation.y = rn() * 6; sc.add(tr); } } }
  scatter(sc, ['grass_medium_01'], 260, { area: [-30, 32, -20, 24], size: [0.6, 1.2], clear: clr, seed: seed + 1, sink: 0.05, tilt: 0.1 });
  scatter(sc, ['rock_07'], 10, { area: [-30, 30, -20, 22], size: [0.2, 0.5], clear: clr, seed: seed + 5, sink: 0.3, tilt: 0.5 });
  const TS = tanks.map(([x, z, ry]) => { const T = model('sherman2'); T.position.set(x, hAt(x, z), z); T.rotation.y = ry || 0; sc.add(T); return T; });
  const put = (n, s, x, z, ry = 0) => { const p = prop(n, s); p.position.set(x, hAt(x, z), z); p.rotation.y = ry; sc.add(p); return p; };
  return { scene: sc, TS, TB: TS.map(tbox), put, hAt, key };
}
const LOOK = (o = {}) => ({ exposure: 1.15, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const NIGHT = (o = {}) => ({ exposure: 1.35, bloom: 0.6, ao: !globalThis.NOAO, film: 1, night: 0.75, ...o });
// GIs: olive drab, clean tunic (no German insignia), M1 helmet. Frenchmen: dark jacket + beret, no helmet
const OD = [92, 96, 62];
const gi = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: OD, height: 1.76 + (o.h || 0), helmet: 'm1', ...o });


// ================= Tunisia, April 1943: dry rocky hills, scrub, hard sun =================
function desert(makeStage, { tiger = [0, 0, 0], churchills = [], az = 1.6, fog = 0.006, seed = 7, flats = [] } = {}) {
  const sc = makeStage({ shadowSize: 18, sunDir: [-6, 7, 3], sun: 2.2 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xfff0d8); key.intensity = 2.4;
  realSky(sc, 'kloofendal_48d_partly_cloudy_puresky_2k', { az, bg: 1.0, env: 0.9, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe4e8f0); h.groundColor.set(0x8a7450); h.intensity = 0.5; });
  const c = key.shadow.camera; c.left = c.bottom = -20; c.right = c.top = 20; c.far = 80; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048);
  const all = [[tiger[0], tiger[1], 8], ...churchills.map(([x, z]) => [x, z, 6]), ...flats];
  terrain(sc, { a: 'dry_ground_rocks', b: 'dry_ground_01', tint: 0xf0dcc0, tintB: 0xe6d2b2, rep: 3.2, amp: 1.1, flat: all, craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(0xd8d2c4, fog);
  const hAt = sc.userData.heightAt || (() => 0); const clr = all.map(([x, z, r]) => [x, z, r + 1]);
  scatter(sc, ['shrub_01', 'shrub_02'], 70, { area: [-60, 60, -50, 40], size: [0.5, 1.3], clear: clr, seed: seed + 1, sink: 0.1, tilt: 0.1, tintC: 0x9a9060 });
  scatter(sc, ['rock_07', 'rock_09'], 60, { area: [-60, 60, -50, 40], size: [0.3, 1.4], clear: clr, seed: seed + 5, sink: 0.3, tilt: 0.5 });
  scatter(sc, ['dead_tree_trunk'], 4, { area: [-50, 50, -45, -10], size: [2, 3], clear: clr, seed: seed + 9, sink: 0.2, tilt: 0.1 });
  hills(sc);
  const T = model('tiger'); dunkelgelb(T); T.position.set(tiger[0], hAt(tiger[0], tiger[1]), tiger[1]); T.rotation.y = tiger[2]; sc.add(T);
  const CH = churchills.map(([x, z, ry]) => { const o = model('churchill'); o.position.set(x, hAt(x, z), z); o.rotation.y = ry; sc.add(o); return o; });
  return { scene: sc, T, TB: tbox(T), CH, hAt, key };
}
// Tiger 131 was painted dark sand (dunkelgelb): tint the grey model's materials
function dunkelgelb(T) { T.traverse(o => { if (o.isMesh && o.material) { const ms = [].concat(o.material).map(m => { m = m.clone(); if (m.color) m.color.multiply(new THREE.Color(0xc9a978)); if ('metalness' in m) m.metalness = Math.min(m.metalness, 0.25); return m; }); o.material = Array.isArray(o.material) ? ms : ms[0]; } }); return T; }
// low dry hills on the horizon (Tunisian djebel), textured like the ground and softened by fog
function hills(sc) { let tm = null; sc.traverse(o => { if (!tm && o.isMesh && o.geometry && o.geometry.parameters && o.geometry.parameters.width >= 200) tm = o.material; });
  const mat = tm ? tm.clone() : new THREE.MeshStandardMaterial({ color: 0xb09a74, roughness: 1 }); mat.color = new THREE.Color(0x9a8664); const rn = RN(21);
  for (const [x, z, sx, sy, sz] of [[-110, -60, 70, 16, 40], [-60, -120, 90, 22, 40], [20, -130, 80, 14, 40], [90, -100, 60, 18, 40], [-130, 40, 40, 12, 70], [120, 60, 40, 10, 60], [60, 140, 90, 18, 40], [-50, 130, 80, 14, 40]]) {
    const g = new THREE.SphereGeometry(1, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2); const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); pos.setY(i, y * (0.85 + 0.3 * rn())); } g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.scale.set(sx, sy, sz); m.position.set(x, -1.5, z); m.receiveShadow = true; sc.add(m); } }
const DESERT = (o = {}) => ({ exposure: 1.1, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
// gun muzzle / barrel point (local): ray from ahead of the tank toward the hull at gun height
function gunPts(T, b) { let best = null; for (let y = 1.4; y <= 2.8; y += 0.05) { const h = surf(T, V(b.max.x + 2, y, 0), V(-1, 0, 0)); if (h && (!best || h.x > best.x)) best = h; }
  const tip = best || V(b.max.x, 2.0, 0); const ring = V(mid(b) + 0.9, tip.y - 0.35, 0); const hit = V(lerp(tip.x, ring.x, 0.62), tip.y + 0.02, 0); return { tip, ring, hit }; }
// glowing path line (drawn on as k goes 0..1) through world points
function pathLine(sc, pts, color = 0xffd060) { const cv = new THREE.CatmullRomCurve3(pts); const g = new THREE.TubeGeometry(cv, 120, 0.035, 8, false); const NI = g.index.count;
  const l = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(2.2), toneMapped: false })); l.userData.noClip = true; sc.add(l);
  return { l, cv, set(k) { g.setDrawRange(0, Math.floor(NI * clamp(k) / 48) * 48); l.visible = k > 0; } }; }
// a glowing ring on the turret ring (red when jammed)
function ringGlow(sc, T, at, r = 1.0) { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.05, 10, 64), new THREE.MeshBasicMaterial({ color: 0xff4a2a, toneMapped: false, transparent: true, opacity: 0 }));
  m.rotation.x = Math.PI / 2; m.position.copy(T.localToWorld(at.clone())); m.userData.noClip = true; sc.add(m); return { m, set(k, t = 0) { m.material.opacity = k * (0.7 + 0.3 * Math.sin(t * 14)); m.visible = k > 0.01; } }; }
const KHAKI = [132, 112, 74], FELDGRAU = [78, 76, 66];
// British soldier: khaki, M1 shell re-shaped into a Brodie helmet (shallow dome + wide flat brim)
function brodie(p) { p.B.Head.traverse(o => { if (o.isMesh && o.geometry.type === 'LatheGeometry') {
  const prof = [[0, 1.08], [0.4, 1.04], [0.68, 0.9], [0.86, 0.64], [0.95, 0.36], [0.98, 0.16], [1.16, 0.12], [1.26, 0.09], [1.28, 0.05]].map(([r, y]) => new THREE.Vector2(r, y));
  o.geometry = new THREE.LatheGeometry(prof, 64); o.material.color.set(0x575338); o.position.y += 0.01; } }); return p; }
const tommy = (sc, o = {}) => brodie(makePro(sc, { who: 'pzgren', hue: KHAKI, height: 1.76, helmet: 'm1', ...o }));
const panzer = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: FELDGRAU, height: 1.75, helmet: 'own', ...o });   // German crew: the model's own Stahlhelm
// Tiger at the origin facing +x (local = world), Churchills down the slope ahead of it, facing back at it
const CHU = [[30, 7, Math.PI], [35, -4, Math.PI]];
const SHOT_FROM = V(30, 2.0, 7);

// 0 HOOK: slow motion - a solid shot strikes the Tiger's gun barrel, sparks, and skips down into the turret ring
function s_hook({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0] }); const T = w.T, b = w.TB; const c = cam(W > H ? 40 : 46); const d = D(0); const G = gunPts(T, b);
  const tipW = T.localToWorld(G.tip.clone()), hitW = T.localToWorld(G.hit.clone()), ringW = T.localToWorld(G.ring.clone()); const from = SHOT_FROM.clone().setY(hitW.y + 0.4);
  const tr1 = tracer(w.scene, from, hitW, 0xffd080, 4), tr2 = tracer(w.scene, hitW, ringW, 0xffd080, 1.2); const sb1 = sparkBurst(w.scene, hitW, V(0.6, 0.5, 0.4)), sb2 = sparkBurst(w.scene, ringW, V(0.3, 0.8, 0.5), { seed: 9 });
  const t1 = 0.35, t2 = 0.75;
  return { scene: w.scene, camera: c, update(t) { TT = t; tr1.set(range(t, 0.05, t1)); sb1.set((t - t1) * 0.5); tr2.set(range(t, t1 + 0.05, t2)); sb2.set((t - t2) * 0.5);
    const u = easeOut(range(t, 0, d)); const f = T.localToWorld(V(mid(b) + lerp(5.5, 4.2, u), 0, lerp(6.5, 5.4, u))); const l = T.localToWorld(V(mid(b) + 1.2, 0, 0));
    place(c, [f.x, w.hAt(0, 0) + lerp(2.3, 2.6, u), f.z], [l.x, w.hAt(0, 0) + 1.8, l.z]);
    addShake(c, t, 0.3 + (t > t1 && t < t1 + 0.8 ? 2.2 * Math.exp(-(t - t1) * 5) : 0) + (t > t2 && t < t2 + 0.6 ? 1.2 * Math.exp(-(t - t2) * 6) : 0), 1);
    return DESERT({ gfx: HOOK(W, H, t, 'ONE LUCKY<br>SHOT') });
  } };
}
// 1 wide: two Churchills below fire up at the Tiger on the rise
function s_wide({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0], churchills: CHU }); const T = w.T, b = w.TB; const c = cam(W > H ? 24 : 30); const d = D(1);
  const C0 = w.CH[0]; const cb = tbox(C0); const mz = C0.localToWorld(V(cb.max.x + 0.2, 1.9, 0)); const mf = muzzle(w.scene, mz, C0.localToWorld(V(cb.max.x + 3, 1.9, 0)).sub(mz).normalize(), 1.2);
  const tgt = T.localToWorld(V(mid(b) + 1, 1.8, 0)); const trs = [0.6, 2.2].map(() => tracer(w.scene, mz, tgt, 0xffd080, 5));
  const tc = WD('churchill@l2', 1, 0.6), tt = WD('tiger@l2', 1, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; [0.6, 2.2].forEach((t0, i) => { trs[i].set(range(t, t0, t0 + 0.45)); }); mf.set(Math.max(Math.exp(-Math.max(0, t - 0.6) * 12) * (t > 0.6 ? 1 : 0), Math.exp(-Math.max(0, t - 2.2) * 12) * (t > 2.2 ? 1 : 0)));
    const u = easeInOut(range(t, 0, d)); const f = V(lerp(46, 43, u), 0, lerp(18, 16, u)); place(c, [f.x, w.hAt(f.x, f.z) + lerp(1.8, 1.6, u), f.z], [lerp(12, 9, u), w.hAt(0, 0) + 2.4, 0]);
    addShake(c, t, 0.3 + (t > 0.6 && t < 1.3 ? 1.2 * Math.exp(-(t - 0.6) * 6) : 0) + (t > 2.2 && t < 2.9 ? 1.2 * Math.exp(-(t - 2.2) * 6) : 0), 2);
    const cw = w.CH.map(o => new THREE.Box3().setFromObject(o).getCenter(V(0, 0, 0)).setY(w.hAt(o.position.x, o.position.z) + 2.9)).sort((a, z) => Math.abs(a.clone().project(c).x) - Math.abs(z.clone().project(c).x))[0], tw = new THREE.Box3().setFromObject(T).getCenter(V(0, 0, 0)).setY(w.hAt(0, 0) + 3.1);
    return DESERT({ gfx: (t > tc && t < tt ? TAG(c, W, H, cw, 'BRITISH CHURCHILL', -60, -220, '#9fd8ff', tc) : '') + (t > tt ? TAG(c, W, H, tw, 'TIGER', 40, -200, '#ffd400', tt) : '') });
  } };
}
// 2 slow-motion replay, close: the path of the shot - barrel, bounce, turret ring
function s_replay({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0] }); const T = w.T, b = w.TB; const c = cam(W > H ? 40 : 46); const d = D(2); const G = gunPts(T, b);
  const hitW = T.localToWorld(G.hit.clone()), ringW = T.localToWorld(G.ring.clone()), from = hitW.clone().add(V(-12, 1.2, 11));
  const P = pathLine(w.scene, [from, from.clone().lerp(hitW, 0.6), hitW, hitW.clone().lerp(ringW, 0.5).add(V(0, 0.15, 0)), ringW]); const sb1 = sparkBurst(w.scene, hitW, V(0.6, 0.5, 0.4)), sb2 = sparkBurst(w.scene, ringW, V(0.3, 0.8, 0.5), { seed: 9 });
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.2, 12), new THREE.MeshStandardMaterial({ color: 0x6a5a3a, metalness: 0.7, roughness: 0.35, emissive: 0xffa040, emissiveIntensity: 0.6 })); shell.rotation.z = Math.PI / 2; shell.userData.noClip = true; w.scene.add(shell);
  const tb = WD('barrel@l3', 2, 0.5), tr = WD('ring@l3', 2, 0.92), k1 = 0.45, kt = tb, k2 = tr;
  return { scene: w.scene, camera: c, update(t) { TT = t; const k = t < kt ? lerp(0, k1, range(t, 0.2, kt)) : lerp(k1, 1, range(t, kt, k2)); P.set(k); shell.position.copy(P.cv.getPoint(clamp(k))); shell.visible = k > 0 && k < 0.999;
    sb1.set((t - kt) * 0.4); sb2.set((t - k2) * 0.4);
    const u = easeInOut(range(t, 0, d)); const mx = (G.hit.x + G.ring.x) / 2; const f = T.localToWorld(V(mx + lerp(1.2, 0.4, u), 0, lerp(7.5, 6.8, u))); const l = T.localToWorld(V(mx, (G.hit.y + G.ring.y) / 2 - 0.2, 0)); place(c, [f.x, w.hAt(0, 0) + G.tip.y + lerp(0.5, 0.7, u), f.z], [l.x, w.hAt(0, 0) + l.y, l.z]);
    addShake(c, t, 0.2 + (t > kt && t < kt + 0.6 ? 1.0 * Math.exp(-(t - kt) * 6) : 0), 3);
    return DESERT({ gfx: (t > kt ? TAG(c, W, H, hitW, 'GUN BARREL', 40, -240, '#ffd400', kt) : '') + (t > k2 ? TAG(c, W, H, ringW, 'TURRET RING', -60, 90, '#ff6a4a', k2) : '') });
  } };
}
// 3 jammed: from behind the turret, it strains to turn and cannot; the ring glows red
function s_jam({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0] }); const T = w.T, b = w.TB; const c = cam(W > H ? 40 : 46); const d = D(3); const G = gunPts(T, b);
  const RG = ringGlow(w.scene, T, V(mid(b) + 0.25, G.ring.y - 0.1, 0), 1.9); 
  const tj = WD('jammed@l4', 3, 0.3); const y0 = T.position.y;
  return { scene: w.scene, camera: c, update(t) { TT = t; RG.set(easeOut(range(t, tj - 0.2, tj + 0.3)), t); const strain = t > tj ? Math.sin(t * 38) * 0.004 * Math.exp(-((t - tj) % 0.9) * 3) : 0; T.rotation.y = strain; T.position.y = y0 + Math.abs(strain) * 2;
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(mid(b) - lerp(5.5, 4.5, u), 0, b.max.z + lerp(6.5, 5.8, u))); const l = T.localToWorld(V(mid(b) + 0.6, 0, 0)); place(c, [f.x, w.hAt(0, 0) + lerp(5.2, 4.9, u), f.z], [l.x, w.hAt(0, 0) + 1.7, l.z]);
    addShake(c, t, 0.2, 4);
    return DESERT({ gfx: t > tj ? BIG(H, 'JAMMED', t - tj, '#ff6a4a') : '' });
  } };
}
// 4 the crew bail out and run; the tank sits there, engine still fine
function s_bail({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0] }); const T = w.T, b = w.TB; const c = cam(W > H ? 40 : 46); const d = D(4);
  const crew = [panzer(w.scene), panzer(w.scene, { height: 1.72 }), panzer(w.scene, { height: 1.79 })]; const st = [[-0.4, 1.6], [1.2, 2.8], [2.6, 1.9]];
  const ex = smoke(w.scene, [T.localToWorld(V(b.min.x + 0.5, 0, 0)).x, w.hAt(0, 0) + 2.0, T.localToWorld(V(b.min.x + 0.5, 0, 0)).z], { n: 8, r: 0.4, h: 1.2, size: 1.2, color: 0x4a4640, op: 0.3 });
  const ts = WD('could@l5', 4, 0.72);
  return { scene: w.scene, camera: c, update(t) { TT = t; crew.forEach((p, i) => { const s0 = T.localToWorld(V(mid(b) + st[i][0], 0, b.max.z + st[i][1])); p.root.position.set(s0.x, w.hAt(s0.x, s0.z), s0.z); const tt = Math.max(0, t - 0.2 * i), d = V(-1, 0, 0.6).normalize(); const q = s0.clone().addScaledVector(d, tt * 2.4); p.root.position.set(q.x, w.hAt(q.x, q.z), q.z); p.pose('run', t, { from: 0.2 + i * 0.25, face: Math.atan2(-1, 0.6), loop: true, inPlace: true }); });
    ex.children.forEach(s => { s.position.y = s.userData.base.y + ((t * 0.5 + s.userData.k) % 1) * 1.0; s.material.opacity = 0.25 * (1 - ((t * 0.5 + s.userData.k) % 1)); });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(b.min.x - lerp(4.5, 6, u), 0, b.max.z + lerp(7, 7.5, u))); const l = T.localToWorld(V(mid(b) + 0.2, 0, b.max.z + 1.8)); place(c, [f.x, w.hAt(0, 0) + lerp(1.6, 1.8, u), f.z], [l.x, w.hAt(0, 0) + 1.2, l.z]);
    addShake(c, t, 0.25, 5);
    return DESERT({ gfx: t > ts ? TAG(c, W, H, T.localToWorld(V(mid(b) - 1.2, 0.6, b.max.z)), 'STILL DRIVEABLE', 40, -330, '#9fe87a', ts) : '' });
  } };
}
// 5 the British arrive: two Tommies walk up to the Tiger, one points at the jammed turret
function s_brits({ makeStage, W, H }) {
  const w = desert(makeStage, { tiger: [0, 0, 0], az: 1.9 }); const T = w.T, b = w.TB; const c = cam(W > H ? 40 : 46); const d = D(5);
  const p1 = tommy(w.scene), p2 = tommy(w.scene, { height: 1.8 }); const a1 = T.localToWorld(V(mid(b) + 2.4, 0, b.max.z + 2.0)), a2 = T.localToWorld(V(mid(b) + 0.6, 0, b.max.z + 3.0));
  const tk = WD('king@l6', 5, 0.65);
  return { scene: w.scene, camera: c, update(t) { TT = t; p1.root.position.set(a1.x, w.hAt(a1.x, a1.z), a1.z); p1.pose('point', t, { from: 0.3, face: Math.PI }); p2.root.position.set(a2.x, w.hAt(a2.x, a2.z), a2.z); p2.pose('look', t, { from: 0.2, face: Math.PI + 0.4 });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(mid(b) + lerp(4.5, 3.5, u), 0, b.max.z + lerp(11.5, 12.5, u))); const l = T.localToWorld(V(mid(b) + 1.2, 0, b.max.z * 0.5)); place(c, [f.x, w.hAt(0, 0) + lerp(1.7, 2.0, u), f.z], [l.x, w.hAt(0, 0) + 1.4, l.z]);
    return DESERT({ gfx: (t < tk ? BIG(H, 'SHIPPED TO BRITAIN', t - 0.3, '#ffffff') : '') + (t > tk ? TAG(c, W, H, T.localToWorld(V(mid(b), 2.9, 0)), 'KING + CHURCHILL', 30, -140, '#ffd400', tk) : '') });
  } };
}
// 6 today: an English field, the same Tiger rolls forward on its own engine; hold
function s_today({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.2, flats: [[0, 0, 14]], fog: 0.004 }); const T = dunkelgelb(model('tiger')); T.rotation.y = 0.2; w.scene.add(T); const b = tbox(T); const c = cam(W > H ? 40 : 46); const d = D(6);
  const tt = WD('today@l7', 6, 0.1), tr = WD('runs@l7', 6, 0.9);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = -6 + t * 1.6; T.position.set(x * Math.cos(0.2), w.hAt(0, 0) + Math.sin(t * 9) * 0.006, -x * Math.sin(0.2)); 
    const u = easeInOut(range(t, 0, d)); const f = V(lerp(12, 14, u), 0, lerp(11, 13.5, u)); const l = T.localToWorld(V(mid(b) + 0.5, 1.4, 0)); place(c, [f.x, w.hAt(0, 0) + lerp(1.3, 2.0, u), f.z], [l.x, l.y, l.z]);
    return LOOK({ gfx: (t > tt + 0.3 && t < tr ? TAG(c, W, H, T.localToWorld(V(mid(b), 3.0, 0)), 'TIGER 131', -40, -150, '#ffd400', tt + 0.3) : '') + (t > tr ? BIG(H, 'STILL RUNS', t - tr, '#ffd84a') : '') });
  } };
}
const BUILD = [s_hook, s_wide, s_replay, s_jam, s_bail, s_brits, s_today];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
