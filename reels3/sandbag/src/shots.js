// Why US crews piled up to 170 sandbags on their Shermans, why tests showed a Panzerfaust still went through the side, Patton hated the weight, and the fix:
// armour cut from wrecked tanks welded on. Military Short (24 Dec 2026). Models: M4 Sherman (Sketchfab CC BY, see tiger/assets credits), Panzerfaust (CC BY),
// WW2 Panzergrenadier by britdawgmasterfunk (CC BY) as GIs (olive drab) and a German soldier; Poly Haven CC0 ground/sky/plants.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k', 'kloofendal_overcast_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['sherman2', 'pfaust']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { point: K('fb_point'), look: K('kn_look'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), rub: K('fb_headrub'), shrug: K('fb_shrug'), wave: K('vb_point'), crouch: Q('q_Crouch_Idle_Loop'), lift: Q('q_PickUp_Table'), weld: K('cu_weld'), kneel: Q('q_Fixing_Kneeling') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'ALWAYS<br>FIRST?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 68}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.28}px;text-align:center;font:900 70px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;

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
const surf = (T, from, dir) => { const ms = []; T.traverse(o => { if (o.isMesh && !o.userData.noClip && o.visible) ms.push(o); }); const rc = new THREE.Raycaster(T.localToWorld(from.clone()), dir.clone().transformDirection(T.matrixWorld)); const h = rc.intersectObjects(ms, false)[0]; return h ? T.worldToLocal(h.point.clone()) : null; };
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




// ================= helpers for this story =================
const FG = [86, 88, 80];   // German field grey
const at = (w, p, x, z, face) => { p.root.position.set(x, w.hAt(x, z), z); p.root.rotation.y = face; };
// field-worn running gear: dull mud instead of shiny bare-metal edges
const mud = T => T.traverse(o => { if (o.isMesh && /Tracks|Suspension/.test(o.material.name || '')) { const m = o.material.clone(); m.color.set(/Tracks/.test(m.name) ? 0x8a7658 : 0x9a9078); m.metalnessMap = m.roughnessMap = null; m.metalness = 0.05; m.roughness = 1; m.normalScale?.set(0.35, 0.35); m.envMapIntensity = 0.4; o.material = m; } });
const sher = (w, x, z, ry, dim = 1) => { const T = model('sherman2'); T.position.set(x, w.hAt(x, z), z); T.rotation.y = ry; w.scene.add(T); mud(T); if (dim !== 1) T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.color) { m.color = m.color.clone().multiplyScalar(dim); } }); }); T.updateMatrixWorld(true); T.userData.b = tbox(T); return T; };
// hull ends from rays (front = the end with the longer gun overhang)
function ends(T) { if (T.userData.E) return T.userData.E; const b = T.userData.b; T.updateMatrixWorld(true); const hp = surf(T, V(b.max.x + 3, 0.9, 0), V(-1, 0, 0)), hm = surf(T, V(b.min.x - 3, 0.9, 0), V(1, 0, 0));
  return T.userData.E = { sg: 1, f: hp ? hp.x : b.max.x - 0.6, r: hm ? hm.x : b.min.x }; }   // sherman2 faces +x (checked from above)
// burlap sandbags stacked in staggered rows like a wall: against the front plate and both hull sides (horizontal rays, so nothing lands on the gun); .set(k) = share that is on
const BAGTEX = () => noiseTex('#a8946a', '#7e6c4a', { seed: 12, blobs: 1500, rep: 2, streak: 1 });
function bagGeo() { const g = new THREE.SphereGeometry(1, 20, 14), p = g.attributes.position; const sq = (v, e) => Math.sign(v) * Math.abs(v) ** e;   // pillow shape, pinched ends
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const pinch = 1 - 0.25 * Math.abs(x) ** 6; p.setXYZ(i, sq(x, 0.6) * 0.27, sq(y, 0.75) * 0.085 * pinch, sq(z, 0.65) * 0.15 * pinch); }
  g.computeVertexNormals(); return g; }
function sandbags(T, { max = 170 } = {}) {
  const b = T.userData.b, E = ends(T), P = [], rn = RN(77); const add = (p, yaw) => P.push({ p, yaw: yaw + (rn() - 0.5) * 0.16, roll: (rn() - 0.5) * 0.1, s: 0.93 + rn() * 0.14 });
  const y0 = 1.08, dy = 0.145;
  for (let layer = 0; layer < 2; layer++) {
    for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) { const z = (c - 2 + (r % 2 ? 0.25 : -0.25)) * 0.5, y = y0 + r * dy; const h = surf(T, V(b.max.x + 3, y, z), V(-1, 0, 0)); if (h && h.x > E.f - 2.2) add(V(h.x + 0.13 + layer * 0.27, y, z), Math.PI / 2); }
    for (const s of [-1, 1]) for (let r = 0; r < 4; r++) for (let c = 0; c < 8; c++) { const x = E.r + 0.55 + (c + (r % 2 ? 0.5 : 0)) * 0.52, y = y0 + 0.08 + r * dy; const h = surf(T, V(x, y, s * (b.max.z + 3)), V(0, 0, -s)); if (h && Math.abs(h.z) > 0.8) add(V(x, y, h.z + s * (0.13 + layer * 0.27)), 0); }
  }
  P.sort((a, c) => (a.p.y - c.p.y) || (c.p.x - a.p.x)); P.length = Math.min(P.length, max); console.log('BAGS', P.length);
  const M = new THREE.InstancedMesh(bagGeo(), new THREE.MeshStandardMaterial({ map: BAGTEX(), roughness: 0.95 }), P.length); M.castShadow = M.receiveShadow = true; M.userData.noClip = true; M.frustumCulled = false;
  P.forEach((o, i) => M.setColorAt(i, new THREE.Color().setScalar(0.8 + 0.25 * ((i * 37) % 17) / 17))); T.add(M);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const set = k => { const n = k * (P.length + 8); P.forEach((o, i) => { const on = i < n, fall = k >= 1 ? 0 : clamp((i - (n - 8)) / 8); const p = o.p.clone(); p.y += fall * 0.9; q.setFromEuler(e.set(o.roll, o.yaw, 0)); m4.compose(p, q, V(1, 1, 1).multiplyScalar(on ? o.s : 0.0001)); M.setMatrixAt(i, m4); }); M.instanceMatrix.needsUpdate = true; };
  set(1); return { set, n: P.length, M };
}
// the Panzerfaust on the German's right shoulder (tube points where he looks)
function pfaust(w, p) { const F = model('pfaust'); F.scale.multiplyScalar(1.0); w.scene.add(F); return { F, set() { const hp = p.headPos(), hd = p.root.rotation.y; const fw = V(Math.sin(hd), 0, Math.cos(hd)), rt = V(Math.cos(hd), 0, -Math.sin(hd));
  F.position.copy(hp).addScaledVector(rt, -0.18).add(V(0, -0.12, 0)); F.lookAt(F.position.clone().add(fw)); F.rotateY(-Math.PI / 2); F.rotateZ(0.08); } }; }
const smk = (w, p, o = {}) => smoke(w.scene, p.toArray(), { n: 8, r: 0.5, h: 1.6, size: 1.6, color: 0x8a8680, op: 0.28, ...o });
const drift = (sm, t, sp = 0.3, h = 2) => sm.children.forEach(s => { const f = (t * sp + s.userData.k) % 1; s.position.y = s.userData.base.y + f * h; s.material.opacity = 0.3 * (1 - f); });
const COUNT = (H, n, t, label) => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 150px/1 Lab;color:#ffd84a;-webkit-text-stroke:8px #000;paint-order:stroke fill">${n}</div><div style="position:absolute;left:0;right:0;top:${H * 0.08 + 150}px;text-align:center;font:900 60px/1 Lab;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill">${label}</div>`;

// 0 HOOK: a Sherman buried in sandbags in a Normandy field; fast push-in; "170 SANDBAGS ON ONE TANK" from frame 1
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 16]] }); const T = sher(w, 0, 0, 0.5); const S = sandbags(T); const b = T.userData.b; const E = ends(T);
  const p = gi(w.scene); const pp = T.localToWorld(V(E.f - 2.6, 0, b.max.z + 1.7)); at(w, p, pp.x, pp.z, 2.6); const c = cam(W > H ? 34 : 40); const d = D(0);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose('lift', t, { face: 2.6 }); S.set(1);
    const u = easeOut(range(t, 0, 1.1)), v = easeInOut(range(t, 1.1, d)); const f = T.localToWorld(V(E.f + E.sg * lerp(10, 6.2, u) + E.sg * v * 0.7, 0, lerp(7.5, 4.8, u) + v * 0.5)); const l = T.localToWorld(V(E.f - E.sg * 1.6, 1.3, 0));
    place(c, [f.x, w.hAt(0, 0) + lerp(1.2, 2.0, u), f.z], [l.x, l.y, l.z]); addShake(c, t, 0.14, 1);
    return LOOK({ gfx: HOOK(W, H, t, '170 SANDBAGS<br>ON ONE TANK') });
  } };
}
// 1 the Panzerfaust: close on the weapon lying on a crate, slow orbit, tag on the warhead
function s_pf({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.4, flats: [[0, 0, 8]], seed: 5 }); const F = model('pfaust'); const fy = w.hAt(0, 0) + 0.62; F.position.set(0, fy, 0); F.rotation.set(0, 0.3, 0.05); w.scene.add(F);
  const crate = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.55, 0.6), new THREE.MeshStandardMaterial({ map: noiseTex('#6a5a3e', '#4e4230', { seed: 3, blobs: 800, rep: 2, streak: 1 }), roughness: 0.9 })); crate.position.set(0, w.hAt(0, 0) + 0.27, 0); crate.castShadow = crate.receiveShadow = true; w.scene.add(crate);
  const fb = tbox(F); const head = F.localToWorld(V(fb.max.x - 0.08, (fb.min.y + fb.max.y) / 2, 0)); const tail = F.localToWorld(V(fb.min.x + 0.1, (fb.min.y + fb.max.y) / 2, 0));
  const hx = head.x > tail.x ? fb.max.x - 0.08 : fb.min.x + 0.08; const hw = F.localToWorld(V(hx, (fb.min.y + fb.max.y) / 2, 0));
  const c = cam(W > H ? 30 : 36); const d = D(1); const tp = WD('panzerfaust@l2', 1, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; const u = easeInOut(range(t, 0, d)); const a = lerp(0.9, 1.5, u), r = lerp(1.6, 1.25, u);
    place(c, [hw.x + Math.cos(a) * r, fy + lerp(0.55, 0.35, u), hw.z + Math.sin(a) * r], [lerp(0, hw.x, 0.6), fy + 0.02, lerp(0, hw.z, 0.6)]); addShake(c, t, 0.05, 2);
    return LOOK({ exposure: 1.1, gfx: (t < tp - 0.2 ? HOOK(W, H, t + 0.3, 'AFRAID OF<br>ONE WEAPON', '#ffffff') : HOOK(W, H, t - tp + 0.2, 'PANZERFAUST', '#ff6a3a')) + (t > tp + 0.3 ? TAG(c, W, H, hw, 'ANTI-TANK WARHEAD', -40, -170, '#ffd400', tp + 0.3) : '') });
  } };
}
// 2 one man, one tank: a German crouches in the hedge with a Panzerfaust; a plain Sherman rolls past; flash, the rocket streaks, a hit on the side
function s_one({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.4, flats: [[0, 0, 16], [-2, 7, 4]], seed: 6 }); const T = sher(w, -6, -2, 0); const b = T.userData.b; const E = ends(T); const ry = E.sg > 0 ? 0 : Math.PI; T.rotation.y = ry; T.updateMatrixWorld(true); T.userData.E = null; const E2 = ends(T);
  const p = makePro(w.scene, { who: 'pzgren', hue: FG, height: 1.76, helmet: 'own' }); at(w, p, -3.3, 7.2, Math.PI - 0.45); const PF = pfaust(w, p);
  const fire = WD('knock@l3', 2, 0.35) + 0.1, hit = fire + 0.45; const flash = muzzle(w.scene, V(0, 0, 0), V(0, 0, 1), 0.6); const bm = boom(w.scene, V(0, 1.2, 0), 0.7, 9); const tr = tracer(w.scene, V(-1.5, 1.2, 7.3), V(0, 1.2, -1), 0xffc060, 1.5); const sm = smk(w, V(0, 1, 0), { n: 10, color: 0x2e2c2a });
  const c = cam(W > H ? 34 : 40); const d = D(2);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = -6 + Math.min(t, hit) * 2.2; T.position.set(x, w.hAt(x, -2), -2); T.updateMatrixWorld(true);
    p.pose('crouch', t, { face: Math.PI - 0.45 }); PF.set(); const mz = PF.F.localToWorld(V(0, 0, 0)); flash.g.position.copy(p.headPos()).add(V(0.2, -0.1, -0.5)); flash.set(t > fire && t < fire + 0.12 ? 1 : 0);
    const hp = V(x + E2.sg * 0.5, w.hAt(x, -2) + 1.1, -2 + 1.35); tr.l.geometry; const k = range(t, fire, hit); if (t > fire && t < hit) { const a = p.headPos().add(V(0, -0.1, -0.4)); tr.set(k); tr.l.geometry.attributes.position.setXYZ(0, lerp(a.x, hp.x, Math.max(0, k - 0.2)), lerp(a.y, hp.y, Math.max(0, k - 0.2)), lerp(a.z, hp.z, Math.max(0, k - 0.2))); tr.l.geometry.attributes.position.setXYZ(1, lerp(a.x, hp.x, k), lerp(a.y, hp.y, k), lerp(a.z, hp.z, k)); tr.l.geometry.attributes.position.needsUpdate = true; tr.l.visible = true; } else tr.l.visible = false;
    bm.g.position.copy(hp).add(V(0, -1.1, 0)); bm.set(t - hit); sm.position.set(hp.x, 0, hp.z); sm.visible = t > hit + 0.3; drift(sm, t, 0.4, 2.5);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-4.0, -3.6, u), w.hAt(0, 7) + 1.6, lerp(11.6, 11.0, u)], [lerp(-2.0, 0.5, u), 0.9, 0]); addShake(c, t, t > hit && t < hit + 0.5 ? 0.6 : 0.1, 3);
    return LOOK({ gfx: t > hit - 0.1 ? BIG(H, 'ONE MAN,<br>ONE TANK', t - hit + 0.1, '#ff6a3a') : '' });
  } };
}
// 3 walls of sand: GIs lift, bags drop onto the hull one by one; counter to 170, then 3 TONS
function s_build({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.1, flats: [[0, 0, 16]], seed: 7 }); const T = sher(w, 0, 0, 0.35); const S = sandbags(T); const E = ends(T); const b = T.userData.b;
  const ps = [gi(w.scene), gi(w.scene, { h: 0.04 })]; const pp = [T.localToWorld(V(E.f - 1.8, 0, b.max.z + 1.5)), T.localToWorld(V(-1.2, 0, b.max.z + 1.4))]; ps.forEach((p, i) => at(w, p, pp[i].x, pp[i].z, [2.9, 3.6][i]));
  const c = cam(W > H ? 34 : 40); const d = D(3); const tt = WD('three@l4', 3, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; const k = easeInOut(range(t, 0.1, tt - 0.2)); S.set(k); ps.forEach((p, i) => p.pose('lift', t + i * 0.7, { face: [2.9, 3.6][i] }));
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(E.f + E.sg * lerp(7.6, 6.2, u), 0, lerp(6.4, 5.6, u))); const l = T.localToWorld(V(E.f - E.sg * 2.2, 1.1, 0)); place(c, [f.x, w.hAt(0, 0) + lerp(3.2, 2.7, u), f.z], [l.x, l.y, l.z]); addShake(c, t, 0.12, 4);
    return LOOK({ gfx: t < tt - 0.2 ? COUNT(H, Math.round(170 * k), t, 'SANDBAGS') : COUNT(H, '3 TONS', t, 'OF SAND') });
  } };
}
// 4 the test: crews say it works... then side view, the rocket hits the bagged side and an x-ray jet goes straight through into the hull
function s_test({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.6, flats: [[0, 0, 16]], seed: 8 }); const T = sher(w, 0, 0, 0); const S = sandbags(T); const E = ends(T); const b = T.userData.b;
  const tb = WD('but@l5', 4, 0.45), hit = WD('punched@l5', 4, 0.8) - 0.15; const fly = hit - 0.35; const sideZ = b.max.z; const hp = T.localToWorld(V(E.r + E.sg * 2.6, 1.15, sideZ));
  const tr = tracer(w.scene, V(hp.x, hp.y, hp.z + 18), hp, 0xffc060, 2.0); const bm = boom(w.scene, hp.clone().add(V(0, -0.9, 0.3)), 0.55, 11);
  const jm = new THREE.MeshBasicMaterial({ color: 0xff3a1a, transparent: true, opacity: 0, depthTest: false, toneMapped: false }); const jet = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.03, 1, 12), jm); jet.rotation.x = Math.PI / 2; jet.renderOrder = 12; w.scene.add(jet);
  const xm = xrayMat(0x5ab8ff, 0.35, 0.05); const orig = new Map(); T.traverse(o => { if (o.isMesh && !o.isInstancedMesh) orig.set(o, o.material); });
  const c = cam(W > H ? 34 : 40); const d = D(4);
  return { scene: w.scene, camera: c, update(t) { TT = t; S.set(1); const k = range(t, fly, hit); tr.set(t > fly && t < hit ? k : -1); bm.set(t - hit);
    const xr = t > hit + 0.15; orig.forEach((m, o) => { o.material = xr ? xm : m; }); const jk = easeOut(range(t, hit + 0.1, hit + 0.5)); jet.scale.set(1, 1, 1); jet.scale.y = Math.max(0.01, jk * 2.4); jet.position.set(hp.x, hp.y, hp.z - jk * 1.2); jm.opacity = xr ? 0.95 : 0;
    const u = easeInOut(range(t, 0, d)); const cl = t < tb; place(c, [hp.x + (cl ? lerp(5, 3.4, range(t, 0, tb)) : lerp(5.8, 5.2, range(t, tb, d))), hp.y + (cl ? 1.4 : 2.3), hp.z + (cl ? 8.6 : lerp(6.2, 5.4, range(t, tb, d)))], [hp.x - 0.4, hp.y - 0.1, hp.z - 1]); addShake(c, t, t > hit && t < hit + 0.5 ? 0.5 : 0.1, 5);
    return LOOK({ gfx: (t < tb ? BIG(H, '"IT SAVED US"', t + 0.3, '#ffffff') : '') + (t > hit + 0.1 ? BIG(H, 'STILL WENT THROUGH', t - hit - 0.1, '#ff6a3a') : (t > tb ? BIG(H, 'THE TEST', t - tb, '#ffd84a') : '')) });
  } };
}
// 5 Patton hated the weight: the bagged Sherman crawls, rear deck smokes, engine glows red through the hull
function s_weight({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.3, flats: [[0, 0, 18]], seed: 9 }); const T = sher(w, -2, 0, 0.0); const S = sandbags(T); const E = ends(T); const b = T.userData.b;
  const eng = V(E.r + E.sg * 1.1, 1.0, 0); const gm = new THREE.MeshBasicMaterial({ color: 0xff3a1a, transparent: true, opacity: 0, depthTest: false, toneMapped: false }); const G = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.8, 1.4), gm); G.position.copy(eng); G.renderOrder = 10; G.userData.noClip = true; T.add(G);
  const sm = smk(w, T.localToWorld(V(E.r + E.sg * 0.6, b.max.y * 0.62, 0)), { n: 10, color: 0x4a4846 }); const c = cam(W > H ? 34 : 40); const d = D(5); const tp = WD('patton@l6', 5, 0.2), te = WD('engines@l6', 5, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; S.set(1); const x = -2 + t * 0.35; T.position.x = x; T.position.y = w.hAt(x, 0) - 0.04 - 0.02 * Math.sin(t * 9); T.updateMatrixWorld(true); sm.position.x = x + 2; drift(sm, t, 0.35, 2.4); gm.opacity = 0;
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(E.f + lerp(6.5, 5.0, u), 0, lerp(5.5, 4.4, u))); const l = T.localToWorld(V(E.f - 2.6, 1.0, 0)); place(c, [f.x, w.hAt(0, 0) + 2.6, f.z], [l.x, l.y, l.z]); addShake(c, t, 0.12, 6);
    return LOOK({ gfx: (t > tp - 0.2 && t < te - 0.4 ? BIG(H, 'PATTON:<br>TOO HEAVY', t - tp + 0.2, '#ffffff') : '') + (t > te - 0.4 ? BIG(H, 'ENGINES<br>WORN OUT', t - te + 0.4, '#ff6a3a') : '') });
  } };
}
// 6 the fix: a burnt-out wreck behind, a steel plate cut from it now on the Sherman's side; a GI welds, sparks fly; end title
function s_weld({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.8, flats: [[0, 0, 14], [-9, -7, 8]], seed: 10 }); const T = sher(w, 0, 0, 0.25); const E = ends(T); const b = T.userData.b; const WR = sher(w, -9, -7, 2.4, 0.28); const wsm = smk(w, V(-9, 2.2, -7), { n: 12, color: 0x2a2826 });
  const pm = new THREE.MeshStandardMaterial({ map: noiseTex('#5e6250', '#40443a', { seed: 21, blobs: 700, rep: 2 }), roughness: 0.55, metalness: 0.5 }); const plate = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.55, 0.06), pm); plate.castShadow = true; plate.userData.noClip = true;
  const side = V(E.f - 2.3, 1.42, b.max.z - 0.02); plate.position.copy(side).add(V(0, 0, 0.05)); T.add(plate);
  const p = gi(w.scene); const wp = T.localToWorld(side.clone().add(V(-0.1, 0, 0.75))); const face = Math.atan2(T.localToWorld(side.clone()).x - wp.x, T.localToWorld(side.clone()).z - wp.z) + Math.PI / 2; at(w, p, wp.x, wp.z, face);
  const spk = [0, 1, 2].map(i => sparkBurst(w.scene, T.localToWorld(side.clone().add(V(-0.7 + i * 0.7, -0.26, 0.06))), V(0.3, 0.5, 1), { n: 40, len: 0.8, seed: 4 + i }));
  const c = cam(W > H ? 34 : 40); const d = D(6); const tw = WD('wrecked@l7', 6, 0.35), tl = WD('welded@l7', 6, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; drift(wsm, t, 0.3, 3); p.pose('weld', t, { face }); spk.forEach((s, i) => s.set(t > tl - 0.3 ? ((t - tl + 0.3 + i * 0.23) % 0.7) : -1)); plate.visible = t > tw;
    const u = easeInOut(range(t, 0, d)); const sp = T.localToWorld(side.clone()); place(c, [lerp(sp.x + 4.5, sp.x + 3.2, u), sp.y + lerp(1.6, 1.1, u), sp.z + lerp(8.5, 6.4, u)], [lerp(-3, sp.x, range(t, 0, tw + 0.4)), 1.0, lerp(-4, sp.z, range(t, 0, tw + 0.4))]); addShake(c, t, 0.08, 7);
    return LOOK({ gfx: (t < tw ? TAG(c, W, H, V(-9, 2.0, -7), 'WRECKED TANK', 40, -150, '#ffd400', 0.2) : '') + (t > tl - 0.4 ? HOOK(W, H, t - tl + 0.4, 'REAL STEEL<br>NOT SAND') : '') });
  } };
}
const BUILD = [s_hook, s_pf, s_one, s_build, s_test, s_weight, s_weld];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
