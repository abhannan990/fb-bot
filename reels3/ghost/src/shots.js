// "Ghost": two Frenchmen watched four GIs lift a Sherman - it was rubber (Ghost Army, Normandy 1944) - Military Short (22 Dec 2026, real look, summer field).
// Facts: see witness/ghost/make.py. Models: M4 Sherman by barking_dogo (Sketchfab CC BY), Retro Peugeot Bicycle by flewfatoo (Sketchfab CC BY),
// WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed as GIs (OD dye, clean tunic, M1 helmet) and Frenchmen (berets); Poly Haven CC0 ground/sky/shrubs.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'wooden_military_crate', 'metal_jerrycan_green', 'tire_pump'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['sherman2', 'bike']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { lift: (await HAS('gh_lift')) ? K('gh_lift') : Q('q_PickUp_Table'), pump: (await HAS('gh_pump')) ? K('gh_pump') : Q('q_Push_Loop'), shrug: K('fb_shrug'), laugh: K('tk_laugh'), point: K('fb_point'), look: K('kn_look'), crouch: Q('q_Crouch_Idle_Loop'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), walk: Q('q_Walk_Loop') });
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
const frenchman = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: o.hue || [70, 62, 54], height: 1.72, beret: 0x1a1a1e, ...o });
// a Sherman that is really a rubber balloon: soft wobble, can sag flat (k = air 0..1)
function balloon(T) { const b = tbox(T); const P = T.position.clone();
  return { b, set(t, air = 1, wob = 0) { const w = wob * Math.sin(t * 7) * Math.exp(-0) * 0.03; T.scale.set(1 + (1 - air) * 0.08 + w, Math.max(0.12, air) * (1 - w * 0.6), 1 + (1 - air) * 0.06 + w); T.rotation.z = (1 - air) * 0.02 * Math.sin(t * 2); } };
}
// lift: four GIs at the corners, the tank rises to their hands
function lifters(sc, T, b) { const ps = []; const hw = Math.max(Math.abs(b.min.z), b.max.z);
  for (const [sx, sz] of [[0.32, 1], [-0.32, 1], [0.32, -1], [-0.32, -1]]) { const p = gi(sc, { h: (sx + sz) * 0.01 }); p.userData = { lx: mid(b) + sx * (b.max.x - b.min.x), lz: sz * (hw + 0.24), face: sz > 0 ? Math.PI : 0 }; ps.push(p); }
  return { ps, set(t, lift = 0, y0 = 0, clip = 'lift', from = 0) { ps.forEach((p, i) => { const u = p.userData; p.root.position.copy(T.localToWorld(V(u.lx, 0, u.lz))).setY(y0); p.root.rotation.y = 0; p.pose(clip, t, { from: from + i * 0.07, face: u.face + T.rotation.y, loop: clip !== 'lift' }); }); } };
}
// binoculars mask (what a German scout saw)
const BINO = (W, H, k = 1) => `<div style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;opacity:${k};background:radial-gradient(circle at 30% 44%, rgba(0,0,0,0) ${W * 0.3}px, rgba(0,0,0,0) ${W * 0.3}px, transparent ${W * 0.31}px),radial-gradient(circle at 70% 44%, rgba(0,0,0,0) ${W * 0.3}px, transparent ${W * 0.31}px);"></div>`
  + `<svg style="position:absolute;left:0;top:0;opacity:${k}" width="${W}" height="${H}"><defs><mask id="bm"><rect width="${W}" height="${H}" fill="white"/><circle cx="${W * 0.32}" cy="${H * 0.44}" r="${W * 0.34}" fill="black"/><circle cx="${W * 0.68}" cy="${H * 0.44}" r="${W * 0.34}" fill="black"/></mask></defs><rect width="${W}" height="${H}" fill="#05070a" mask="url(#bm)"/></svg>`;
// loudspeaker on a pole with sound rings
function speaker(sc, at) { const g = new THREE.Group(); g.position.copy(at); sc.add(g); const dk = new THREE.MeshStandardMaterial({ color: 0x3c4030, roughness: 0.6, metalness: 0.4 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 2.6, 10), dk); pole.position.y = 1.3; g.add(pole);
  const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.12, 0.9, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0x4a5038, roughness: 0.5, metalness: 0.5, side: THREE.DoubleSide })); horn.rotation.z = -Math.PI / 2; horn.position.set(0.4, 2.5, 0); g.add(horn);
  const rings = []; for (let i = 0; i < 5; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.025, 6, 40), new THREE.MeshBasicMaterial({ color: 0xffe08a, transparent: true, toneMapped: false, depthWrite: false })); r.rotation.y = Math.PI / 2; g.add(r); rings.push(r); }
  return { g, set(t, k = 1) { rings.forEach((r, i) => { const a = (t * 0.8 + i / 5) % 1; r.position.set(0.9 + a * 6, 2.5, 0); r.scale.setScalar(1 + a * 4); r.material.opacity = k * 0.7 * (1 - a); }); } };
}
// white star stencilled on the hull side (paint wipes in)
function star(T, b, side = 1) { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = '#eeeee4'; g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 48 : 118; g.lineTo(128 + Math.cos(a) * r, 128 + Math.sin(a) * r); } g.closePath(); g.fill();
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.75), new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 0.9, alphaTest: 0.05 }));
  const hit = surf(T, V(mid(b), 1.15, side * (b.max.z + 2)), V(0, 0, -side)); m.position.copy(hit || V(mid(b), 1.15, side * b.max.z)).add(V(0, 0, side * 0.02)); if (side < 0) m.rotation.y = Math.PI; m.userData.noClip = true; T.add(m); return m; }

// 0 hook: over two Frenchmen with their bicycles on a farm track, four GIs lift a Sherman off the grass
function g_hook({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, tanks: [[0, 0, 0.25]], flats: [[-6, 6, 6]] }); const c = cam(W > H ? 40 : 46); const d = D(0); const T = w.TS[0]; const B0 = balloon(T); const L = lifters(w.scene, T, B0.b);
  const f1 = frenchman(w.scene), f2 = frenchman(w.scene, { hue: [52, 58, 74] }); f1.root.position.set(-5.2, 0, 7.2); f2.root.position.set(-6.4, 0, 6.6);
  const b1 = model('bike'), b2 = model('bike'); b1.position.set(-4.4, 0, 7.6); b1.rotation.y = 0.3; b2.position.set(-7.3, 0, 6.9); b2.rotation.y = 0.2; w.scene.add(b1, b2);
  const tl = WD('lift@l1', 0, 0.55);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const k = easeInOut(range(t, 0.0, 0.9)); T.position.y = w.hAt(0, 0) + k * 0.92 + Math.sin(t * 3) * 0.02 * k;
    L.set(t, k, w.hAt(0, 0)); f1.pose('look', t, { from: 0.3, face: 2.5 }); f2.pose('idle', t, { from: 0.1, face: 2.4, loop: true });
    const C0 = WD('watched@l1', 0, 0.4);
    if (t < C0) { const u = easeOut(range(t, 0, C0)); const q = L.ps[0].root.position; place(c, [q.x + lerp(4.8, 4.0, u), lerp(0.8, 0.9, u), q.z + lerp(4.8, 4.0, u)], [q.x - 1.2, 1.4, q.z - 1.0]); }
    else { const u = easeOut(range(t, C0, d)); place(c, [lerp(-8.8, -9.6, u), lerp(1.8, 2.0, u), lerp(11.2, 12.2, u)], [lerp(-0.8, -0.4, u), 1.0, 0]); }
    addShake(c, t, 0.3, 1);
    return LOOK({ gfx: HOOK(W, H, t, '4 MEN LIFTED<br>A SHERMAN?') + (t > tl ? TAG(c, W, H, T.localToWorld(V(mid(B0.b), 2.3, 0)), '30 TONS', 80, -40, '#ffd400', tl) : '') });
  } };
}
// 1 with their bare hands: close on the GIs straining under the hull
function g_hands({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.3, tanks: [[0, 0, 0.25]] }); const c = cam(W > H ? 40 : 46); const d = D(1); const T = w.TS[0]; const B0 = balloon(T); const L = lifters(w.scene, T, B0.b);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); T.position.y = w.hAt(0, 0) + 0.92 + Math.sin(t * 3) * 0.02; L.set(t + 2, 1, w.hAt(0, 0));
    const p = L.ps[0].root.position; const u = easeInOut(range(t, 0, d)); place(c, [p.x + lerp(3.2, 2.7, u), 1.3, p.z + lerp(4.2, 3.6, u)], [p.x - 0.6, 1.1, p.z - 0.4]); addShake(c, t, 0.3, 2);
    return LOOK({ gfx: TAG(c, W, H, T.localToWorld(V(L.ps[0].userData.lx + 0.6, 0.02, L.ps[0].userData.lz - 0.2)), 'BARE HANDS', -40, -300, '#ffd400', 0.4) });
  } };
}
// 2 rubber: they set it down, it wobbles like jelly; a GI pokes it, the hull dents, then it sags with a hiss
function g_rubber({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.5, tanks: [[0, 0, 0.25]] }); const c = cam(W > H ? 40 : 46); const d = D(2); const T = w.TS[0]; const B0 = balloon(T); const p = gi(w.scene); p.root.position.copy(T.localToWorld(V(mid(B0.b) + 0.6, 0, B0.b.max.z + 0.7)));
  const tr = WD('rubber@l3', 2, 0.35), tb = WD('balloon@l3', 2, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const air = 1 - 0.55 * easeIn(range(t, tb - 0.2, d)); const wob = Math.exp(-Math.max(0, t - tr) * 1.5) * (t > tr ? 1.6 : 0); B0.set(t, air, wob); T.position.y = w.hAt(0, 0);
    p.pose('point', t, { from: 0.2, face: Math.PI + 0.3 });
    const u = easeInOut(range(t, 0, d)); const m = T.localToWorld(V(mid(B0.b), 0, 0)); place(c, [m.x + lerp(3.0, 2.4, u), lerp(1.8, 2.0, u), m.z + lerp(9.4, 8.6, u)], [m.x, 0.9, m.z]); addShake(c, t, 0.3, 3);
    return LOOK({ gfx: (t > tr ? BIG(H, 'RUBBER', t - tr, '#ffd84a') : '') + (t > tb ? TAG(c, W, H, T.localToWorld(V(mid(B0.b), 1.2 * air, B0.b.max.z)), 'A BALLOON', 40, -260, '#ffffff', tb) : '') });
  } };
}
// 3 the Ghost Army: a row of rubber tanks; an artist-soldier stencils a white star on one
function g_artists({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.2, tanks: [[0, 0, 0], [1.5, -6, 0], [3, -12, 0]] }); const c = cam(W > H ? 40 : 46); const d = D(3); const T = w.TS[0], b = w.TB[0]; const S = star(T, b, 1); S.visible = false;
  const p = gi(w.scene); p.root.position.copy(T.localToWorld(V(mid(b) + 0.9, 0, b.max.z + 0.75))); const ta = WD('artists@l4', 3, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); p.pose('crouch', t, { from: 0.2, face: Math.PI, loop: true }); const k = easeOut(range(t, 0.6, 2.2)); S.visible = k > 0; S.material.opacity = k; S.scale.setScalar(0.6 + 0.4 * k);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(5.5, 4.2, u), lerp(2.2, 1.9, u), lerp(8.5, 7.0, u)], [mid(b), 0.9, 0.5]); addShake(c, t, 0.3, 4);
    return LOOK({ gfx: TAG(c, W, H, T.localToWorld(V(mid(b) + 2.2, 2.4, 0)), 'GHOST ARMY', -40, -240, '#9fd8ff', 0.3) + (t > ta ? BIG(H, 'ARTISTS', t - ta, '#ffffff') : '') });
  } };
}
// 4 overnight: a GI pumps a flat tank up by moonlight while a loudspeaker on a pole blasts recorded tank sounds
function g_night({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.6, tanks: [[0, 0, 0]], night: 1, fog: 0.02 }); const c = cam(W > H ? 40 : 46); const d = D(4); const T = w.TS[0]; const B0 = balloon(T); const b = B0.b;
  const p = gi(w.scene); p.root.position.copy(T.localToWorld(V(b.min.x - 0.9, 0, b.max.z + 0.4))); const pump = w.put('tire_pump', 0.9, p.root.position.x + 0.45, p.root.position.z, 0);
  const sp = speaker(w.scene, V(-1.7, w.hAt(-1.7, 3.4), 3.4)); const ts = WD('played@l5', 4, 0.5);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); B0.set(t, lerp(0.15, 1, easeInOut(range(t, 0.2, ts + 0.6))), 0); T.position.y = w.hAt(0, 0); p.pose('pump', t, { from: 0.1, face: -Math.PI / 2, loop: true }); sp.set(t, t > ts ? 1 : 0);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-2.6, -1.6, u), lerp(2.0, 2.3, u), lerp(10.0, 11.0, u)], [lerp(-2.6, -1.4, u), 1.1, 1.0]); addShake(c, t, 0.3, 5);
    return NIGHT({ gfx: TAG(c, W, H, pump.position.clone().add(V(0, 0.7, 0)), 'PUMPED UP', -40, -320, '#ffd400', 0.4) + (t > ts ? TAG(c, W, H, V(-1.0, 2.5, 3.4), 'FAKE TANK SOUNDS', -40, -280, '#ffe08a', ts) : '') });
  } };
}
// 5 a German scout's binoculars: a whole armoured division across the field - that is not there
function g_scout({ makeStage, W, H }) {
  const tk = []; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) tk.push([-6 + i * 5.2, -8 + j * 7, 0.15 * ((i + j) % 3 - 1)]);
  const w = field(makeStage, { az: 2.4, tanks: tk, flats: [[0, 0, 14]] }); const c = cam(18); const d = D(5); const tn = WD('not@l6', 5, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const u = easeInOut(range(t, 0, d)); c.fov = lerp(20, 16, u); c.updateProjectionMatrix(); place(c, [lerp(-38, -36, u), 3.4, lerp(20, 19, u)], [lerp(0, 2, u), 0.8, 0]);
    return LOOK({ gfx: BINO(W, H, 1) + (t > 0.6 ? BIG(H, 'A WHOLE DIVISION?', t - 0.6, '#ffffff') : '') + (t > tn ? TAG(c, W, H, V(2, 2.6, -1), 'NOT THERE', 40, -200, '#ff6a4a', tn) : '') });
  } };
}
// 6 payoff = the opening again: the Frenchmen stare, a GI turns to them and shrugs; the four lift the tank higher; hold
function g_end({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, tanks: [[0, 0, 0.25]], flats: [[-6, 6, 6]] }); const c = cam(W > H ? 40 : 46); const d = D(6); const T = w.TS[0]; const B0 = balloon(T); const L = lifters(w.scene, T, B0.b);
  const f1 = frenchman(w.scene), f2 = frenchman(w.scene, { hue: [52, 58, 74] }); f1.root.position.set(-5.2, 0, 7.2); f2.root.position.set(-6.4, 0, 6.6);
  const b1 = model('bike'), b2 = model('bike'); b1.position.set(-4.4, 0, 7.6); b1.rotation.y = 0.3; b2.position.set(-7.3, 0, 6.9); b2.rotation.y = 0.2; w.scene.add(b1, b2);
  const g = gi(w.scene); g.root.position.set(-2.8, 0, 4.4); const ts = WD('americans@l7', 6, 0.55);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); T.position.y = w.hAt(0, 0) + 0.92 + easeInOut(range(t, ts, ts + 1.2)) * 0.35; L.set(t + 3, 1, w.hAt(0, 0));
    f1.pose('look', t, { from: 1.2, face: 2.5 }); f2.pose('idle', t, { from: 0.1, face: 2.4, loop: true }); g.pose(t > ts - 0.4 ? 'shrug' : 'idle', t > ts - 0.4 ? t - ts + 0.4 : t, { from: 0, face: -0.74, loop: t <= ts - 0.4 });
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-9.0, -11.5, u), lerp(1.9, 3.2, u), lerp(11.6, 13.4, u)], [-1.2, 1.0, 1.0]);
    return LOOK({ gfx: t > ts + 0.4 ? BIG(H, 'VERY STRONG', t - ts - 0.4, '#ffd84a') : '' });
  } };
}
const tickS = () => {};
const BUILD = [g_hook, g_hands, g_rubber, g_artists, g_night, g_scout, g_end];
const CUTS = [[WD('watched@l1', 0, 0.4)], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
