// Why Tiger crews could not tow each other: the gearbox would not stand it; 2-3 18-ton half-tracks were needed; many repairable tanks were lost; the Bergepanther
// (Panther hull, no gun, 40-ton winch, rear spade) - Military Short (23 Dec 2026). Models: Tiger I by Miron (Sketchfab CC BY), Panther Ausf. G by brow.wes (CC BY),
// Panzer IV (CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) as German crew; Poly Haven CC0 ground/sky/plants.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k', 'kloofendal_overcast_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['panther', 'tiger', 'pz4']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { point: K('fb_point'), look: K('kn_look'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), rub: K('fb_headrub'), shrug: K('fb_shrug'), wave: K('vb_point') });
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




// ================= helpers for this story =================
const BLACK = [34, 33, 31];
const crew = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: BLACK, height: 1.76 + (o.h || 0), helmet: 'own', ...o });
const at = (w, p, x, z, face) => { p.root.position.set(x, w.hAt(x, z), z); p.root.rotation.y = face; };
const tiger = (w, x, z, ry) => { const T = model('tiger'); T.position.set(x, w.hAt(x, z), z); T.rotation.y = ry; w.scene.add(T); T.updateMatrixWorld(true); T.userData.b = tbox(T); T.userData.hull = 6.3; return T; };
const pzx = (w, n, x, z, ry, dim = 0.8) => { const T = model(n); T.position.set(x, w.hAt(x, z), z); T.rotation.y = ry; w.scene.add(T); T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.color) m.color.multiplyScalar(dim); }); }); T.updateMatrixWorld(true); T.userData.b = tbox(T); return T; };
// local points on a tank (tank forward = +x): front tow hook, rear tow hook
// hull ends from rays at hull height; the end with the longer gun overhang is the front (sign +1 = front at +x)
function ends(T) { if (T.userData.E) return T.userData.E; const b = T.userData.b; T.updateMatrixWorld(true); const hp = surf(T, V(b.max.x + 3, 0.9, 0), V(-1, 0, 0)), hm = surf(T, V(b.min.x - 3, 0.9, 0), V(1, 0, 0));
  const xp = hp ? hp.x : b.max.x, xm = hm ? hm.x : b.min.x; const sg = (b.max.x - xp) >= (xm - b.min.x) ? 1 : -1; return T.userData.E = { sg, f: sg > 0 ? xp : xm, r: sg > 0 ? xm : xp }; }
const front = T => V(ends(T).f, 0.75, 0), rear = T => V(ends(T).r, 0.75, 0), gbx = T => V(ends(T).f - ends(T).sg * 1.1, 0.95, 0);
// a steel tow cable that sags between two world points (rebuilt per frame; k = how far it is paid out)
function cable(sc, r = 0.035) { const m = new THREE.MeshStandardMaterial({ color: 0x2a2a28, roughness: 0.5, metalness: 0.7 }); let mesh = null;
  return { set(a, b, sag = 0.15) { if (mesh) { sc.remove(mesh); mesh.geometry.dispose(); } const mid = a.clone().lerp(b, 0.5); mid.y -= sag; mesh = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 24, r, 6), m); mesh.castShadow = true; mesh.userData.noClip = true; sc.add(mesh); } }; }
// a glowing red gearbox block inside a hull (seen through the armour)
function gearbox(T, pos, size = [0.9, 0.6, 1.4]) { const m = new THREE.MeshBasicMaterial({ color: 0xff3a1a, transparent: true, opacity: 0, depthTest: false, toneMapped: false }); const g = new THREE.Mesh(new THREE.BoxGeometry(...size), m); g.position.copy(pos); g.renderOrder = 10; g.userData.noClip = true; T.add(g);
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(g.geometry), new THREE.LineBasicMaterial({ color: 0xffd0a0, transparent: true, opacity: 0, depthTest: false })); e.renderOrder = 11; g.add(e);
  return { set(k, pulse = 0) { m.opacity = k * (0.45 + 0.3 * pulse); e.material.opacity = k; } }; }
// Bergepanther: Panther hull, turret + gun removed, open box superstructure, a small jib crane and the rear earth spade
function bergepanther(w, x, z, ry) { const T = pzx(w, 'panther', x, z, ry, 0.85); const b = T.userData.b; T.userData.hull = 6.9; const H = b.max.y - b.min.y, cut = b.min.y + H * 0.56; const inv = T.matrixWorld.clone().invert();
  T.traverse(o => { if (!o.isMesh) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv); if (bb.min.y > cut) o.visible = false; });
  const deck = surf(T, V((b.min.x + b.max.x) / 2, b.max.y + 2, 0), V(0, -1, 0)); const dy = deck ? deck.y : cut;
  const M = new THREE.MeshStandardMaterial({ map: noiseTex('#7c7558', '#5e5842', { seed: 8, blobs: 900, rep: 2 }), roughness: 0.75, metalness: 0.2 }); const Wd = new THREE.MeshStandardMaterial({ map: noiseTex('#7a6040', '#5c4830', { seed: 5, blobs: 700, rep: 3, streak: 1 }), roughness: 0.9 });
  const cx = (b.min.x + b.max.x) / 2 - 0.4, L = 2.4, Wb = 2.1, h = 0.42; const box = new THREE.Group();
  for (const [px, pz, sx, sz, mat] of [[cx, Wb / 2, L, 0.06, M], [cx, -Wb / 2, L, 0.06, M], [cx + L / 2, 0, 0.06, Wb, M], [cx - L / 2, 0, 0.06, Wb, Wd]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(sx, h, sz), mat); p.position.set(px, dy + h / 2, pz); p.castShadow = true; box.add(p); }
  const tarp = new THREE.Mesh(new THREE.BoxGeometry(L * 0.9, 0.08, Wb * 0.9), new THREE.MeshStandardMaterial({ color: 0x4a4a36, roughness: 0.95 })); tarp.position.set(cx, dy + 0.3, 0); box.add(tarp);
  // jib crane (A-frame) on the front plate
  const J = new THREE.Group(); const jm = new THREE.MeshStandardMaterial({ color: 0x5a5444, roughness: 0.6, metalness: 0.4 });
  for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.2, 8), jm); leg.position.set(0, 0.6, s * 0.3); leg.rotation.x = s * 0.18; J.add(leg); } const top = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.2, 8), jm); top.rotation.z = Math.PI / 2; top.position.set(0.35, 1.15, 0); J.add(top);
  J.position.set(b.max.x - 1.9, dy, 0.6); J.rotation.z = -0.35;
  // rear earth spade
  const sp = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.7, Wb + 0.2), M); sp.position.set(b.min.x - 0.05, b.min.y + 0.95, 0); sp.rotation.z = -1.1; sp.castShadow = true; box.add(sp);
  // winch drum glowing inside (x-ray reveal)
  const wm = new THREE.MeshBasicMaterial({ color: 0x5ad0ff, transparent: true, opacity: 0, depthTest: false, toneMapped: false }); const drum = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 1.2, 24), wm); drum.rotation.x = Math.PI / 2; drum.position.set(cx - 0.3, dy - 0.25, 0); drum.renderOrder = 10; box.add(drum);
  box.traverse(o => { o.userData.noClip = true; }); T.add(box); T.userData.winch = k => { wm.opacity = 0.75 * k; }; T.userData.drumPos = () => T.localToWorld(V(cx - 0.3, dy - 0.25, 0)); T.userData.deckY = dy; return T; }
const TRY = w => { const P = tiger(w, 0, -60, 0); const r = ends(P).sg > 0 ? 0 : Math.PI; w.scene.remove(P); return r; };
const smk = (w, p, o = {}) => smoke(w.scene, p.toArray(), { n: 8, r: 0.5, h: 1.6, size: 1.6, color: 0x8a8680, op: 0.28, ...o });
const drift = (sm, t, sp = 0.3, h = 2) => sm.children.forEach(s => { const f = (t * sp + s.userData.k) % 1; s.position.y = s.userData.base.y + f * h; s.material.opacity = 0.3 * (1 - f); });

// 0 HOOK: a broken-down Tiger, engine smoking; a crewman scratches his head; NOT ALLOWED TO TOW IT
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 16]] }); const T = tiger(w, 0, 0, 0.5); const b = T.userData.b; const sm = smk(w, T.localToWorld(V(b.min.x + 1.2, b.max.y - 0.6, 0)));
  const p = crew(w.scene); const pp = T.localToWorld(V(b.max.x + 1.2, 0, 2.6)); at(w, p, pp.x, pp.z, 1.2); const c = cam(W > H ? 34 : 40); const d = D(0);
  const tb = WD('broke@l1', 0, 0.2), tn = WD('allowed@l1', 0, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; drift(sm, t); p.pose('rub', t, { face: 1.2 });
    const u = easeOut(range(t, 0, 1.0)), v = easeInOut(range(t, 1.0, d)); const f = T.localToWorld(V(b.max.x + lerp(9, 6.0, u) + v * 0.6, 0, lerp(7, 5.2, u) + v * 0.6)); const l = T.localToWorld(V(b.max.x - 1.5, 1.2, 0.5));
    place(c, [f.x, w.hAt(0, 0) + lerp(1.0, 1.7, u), f.z], [l.x, l.y, l.z]); addShake(c, t, 0.15, 1);
    return LOOK({ gfx: HOOK(W, H, t, t < tn ? 'BROKEN<br>DOWN' : 'NO TOWING<br>BY TIGERS?') + (t > tb ? TAG(c, W, H, T.localToWorld(V(b.min.x + 1.2, b.max.y - 0.4, 0)), 'ENGINE DEAD', 60, -120, '#ffd400', tb) : '') });
  } };
}
// 1 almost sixty tons; the gearbox (front hull) glows red
function s_weight({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.3, flats: [[0, 0, 16]], seed: 5 }); const T = tiger(w, 0, 0, Math.PI / 2 + 0.6); const b = T.userData.b; const c = cam(W > H ? 34 : 40); const d = D(1);
  const ts = WD('sixty@l2', 1, 0.3), tg = WD('gearbox@l2', 1, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; 
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(b.max.x + lerp(7.5, 6.0, u), 0, lerp(-8.0, -6.8, u))); const l = T.localToWorld(V(b.max.x - 3.2, 1.0, 0)); place(c, [f.x, w.hAt(0, 0) + 2.8, f.z], [l.x, l.y, l.z]); addShake(c, t, 0.12, 2);
    return LOOK({ gfx: (t > ts - 0.3 && t < tg - 0.2 ? BIG(H, '57 TONS', t - ts + 0.3, '#ffffff') : '') + (t > tg - 0.2 ? BIG(H, 'GEARBOX: TOO WEAK', t - tg + 0.2, '#ff6a3a') : '') });
  } };
}
// 2 two Tigers pulling one: they strain, smoke, gearboxes glow: ALL 3 BROKEN
function s_three({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 26]], seed: 6 }); const ry0 = TRY(w); const Ts = [tiger(w, -9.5, 0, ry0), tiger(w, 0, 0, ry0), tiger(w, 9.5, 0, ry0)]; const b = Ts[0].userData.b; const Cs = [cable(w.scene, 0.06), cable(w.scene, 0.06)];
  const sms = Ts.map(T => smk(w, T.localToWorld(V(b.min.x + 1.2, b.max.y - 0.6, 0)), { color: 0x6a6660 })); const c = cam(W > H ? 36 : 42); const d = D(2); const tb = WD('broken@l3', 2, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; const pull = Math.min(t, tb) * 0.35; Ts.forEach((T, i) => { T.position.x = [-9.5, 0, 9.5][i] + pull + (i > 0 ? Math.sin(t * 30 + i) * 0.01 : 0); }); Ts.forEach((T, i) => T.updateMatrixWorld(true));
    for (let i = 0; i < 2; i++) Cs[i].set(Ts[i].localToWorld(front(Ts[i])), Ts[i + 1].localToWorld(rear(Ts[i + 1])), 0.08); sms.forEach((sm, i) => drift(sm, t + i, 0.4, 2.4));
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(19, 20, u), lerp(5.5, 6.2, u), lerp(10, 8.5, u)], [lerp(-1, 0.5, u), 0.8, 0]); addShake(c, t, 0.12, 3);
    return LOOK({ gfx: t > tb - 0.4 ? BIG(H, 'ALL 3 BROKEN', t - tb + 0.4, '#ff6a3a') : '' });
  } };
}
// 3 the half-track way: three steel cables from the Tiger's front run forward out of frame and pull tight
function s_tracks({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.4, flats: [[0, 0, 16], [16, 0, 10]], seed: 7 }); const T = tiger(w, 0, 0, TRY(w)); const b = T.userData.b; const Cs = [0, 1, 2].map(() => cable(w.scene, 0.022)); const c = cam(W > H ? 38 : 44); const d = D(3);
  const th = WD('half-tracks@l4', 3, 0.7), tc = WD('chained@l4', 3, 0.3);
  return { scene: w.scene, camera: c, update(t) { TT = t; const mv = Math.max(0, t - tc) * 0.5; T.position.x = mv; T.updateMatrixWorld(true);
    Cs.forEach((C, i) => { const a = T.localToWorld(front(T).add(V(0, 0, (i - 1) * 0.5))); const far = V(a.x + 24, w.hAt(a.x + 24, (i - 1) * 3) + 1.0, (i - 1) * 3.0); C.set(a, far, lerp(0.6, 0.05, range(t, tc - 0.3, tc + 0.3))); });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(b.min.x - lerp(3.5, 2.5, u), 0, 5.0)); const l = T.localToWorld(V(b.max.x + 6, 1.0, 0)); place(c, [f.x, w.hAt(0, 0) + lerp(2.6, 2.9, u), f.z], [l.x, l.y, l.z]); addShake(c, t, 0.15, 4);
    return LOOK({ gfx: t > th - 0.5 ? BIG(H, '2-3 HALF-TRACKS', t - th + 0.5, '#ffd84a') : '' });
  } };
}
// 4 never enough: a field of abandoned, repairable tanks at dusk, light smoke
function s_lost({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.2, flats: [[0, 0, 12], [-9, -6, 8], [9, -8, 8], [-2, -16, 8]], seed: 8, fog: 0.012 }); const A = tiger(w, 0, 0, 0.9); pzx(w, 'panther', -9, -6, 2.2, 0.6); pzx(w, 'pz4', 9, -8, -0.6, 0.6); tiger(w, -2, -16, 2.6);
  const sm = smk(w, V(0, 2.2, 0), { n: 10, color: 0x7a7670 }); const c = cam(W > H ? 36 : 42); const d = D(4); const tl = WD('lost@l5', 4, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; drift(sm, t, 0.25, 3);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(10, 7, u), lerp(3.0, 2.4, u), lerp(12, 10, u)], [-1, 1.2, -5]); addShake(c, t, 0.1, 5);
    return LOOK({ exposure: 1.0, gfx: (t > 0.4 && t < tl - 0.3 ? TAG(c, W, H, V(0, 2.4, 0), 'COULD BE FIXED', -40, -160, '#ffd400', 0.4) : '') + (t > tl - 0.3 ? BIG(H, 'LEFT BEHIND', t - tl + 0.3, '#ffffff') : '') });
  } };
}
// 5 the Bergepanther: Panther hull, no turret, no gun, a 40-ton winch inside (x-ray)
function s_berge({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.2, flats: [[0, 0, 16]], seed: 9 }); const T = bergepanther(w, 0, 0, 0.5); const b = T.userData.b; const c = cam(W > H ? 34 : 40); const d = D(5);
  const tn = WD('gun@l6', 5, 0.45), tw = WD('winch@l6', 5, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; T.userData.winch(range(t, tw - 0.6, tw - 0.2));
    const u = easeOut(range(t, 0, d)); const f = T.localToWorld(V(b.max.x + lerp(7, 4.5, u), 0, lerp(6.5, 5.0, u))); const l = T.localToWorld(V((b.min.x + b.max.x) / 2, 1.4, 0)); place(c, [f.x, w.hAt(0, 0) + lerp(2.2, 2.8, u), f.z], [l.x, l.y, l.z]); addShake(c, t, 0.12, 6);
    return LOOK({ gfx: (t > tn - 0.2 ? TAG(c, W, H, T.localToWorld(V((b.min.x + b.max.x) / 2 + 0.4, T.userData.deckY + 0.5, 0)), 'NO GUN', -40, -160, '#ffd400', tn - 0.2) : '') + (t > tw - 0.6 ? TAG(c, W, H, T.userData.drumPos(), '40-TON WINCH', -60, -60, '#5ad0ff', tw - 0.6) : '') });
  } };
}
// 6 payoff: the Bergepanther tows the broken Tiger home down the field road; hold with dust
function s_home({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.8, flats: [[0, 0, 30]], seed: 10 }); const BP = bergepanther(w, 0, 0, 0); const T = tiger(w, -11, 0, TRY(w)); const C = cable(w.scene, 0.04); const b = BP.userData.b;
  const p = crew(w.scene); const dust = smoke(w.scene, [0, 0.4, 0], { n: 14, r: 1.4, h: 0.7, size: 2.0, color: 0xa89878, op: 0.22 }); const c = cam(W > H ? 36 : 42); const d = D(6); const tB = WD('bergepanther@l7', 6, 0.1), th = WD('home@l7', 6, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = -4 + t * 1.3; BP.position.set(x, w.hAt(x, 0), 0); T.position.set(x - 10.5, w.hAt(x - 10.5, 0), 0); BP.updateMatrixWorld(true); T.updateMatrixWorld(true); C.set(BP.localToWorld(rear(BP)), T.localToWorld(front(T)), 0.12);
    at(w, p, 1.5, 4.2, -2.4); p.pose('wave', t, { face: -2.4 }); dust.position.set(x - 4, 0, 0); drift(dust, t, 0.4, 0.8);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(9, 8, u), lerp(2.4, 3.2, u), lerp(13, 15, u)], [x - 4.5, 1.2, 0]); addShake(c, t, 0.1, 7);
    return LOOK({ gfx: (t > tB - 0.2 ? HOOK(W, H, t - tB + 0.2, 'BERGEPANTHER') : '') + (t > th - 0.3 ? BIG(H, 'BRINGS TANKS HOME', t - th + 0.3, '#ffffff') : '') });
  } };
}
const BUILD = [s_hook, s_weight, s_three, s_tracks, s_lost, s_berge, s_home];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
