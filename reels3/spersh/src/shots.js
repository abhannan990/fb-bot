// "Super Pershing": the one T26E4 sent to Europe (3rd Armored Division, 1945); its crew welded an 80 mm plate cut from a wrecked Panther's glacis over the
// gun mantlet, then a ~1 t box on the turret rear to balance it; April 1945 it hit a German tank at 1,500 yd; it ended in a scrap dump - Military Short (23 Dec 2026).
// Models: Pershing by Joanthan To (Sketchfab CC BY, recoloured, gun lengthened), Panther by brow.wes (Sketchfab CC BY), Panzer IV + M4 Sherman (Sketchfab CC BY,
// see credits), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed as GIs; Poly Haven CC0 ground/sky/plants.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k', 'kloofendal_overcast_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['pershing', 'panther', 'pz4', 'sherman2']);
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


// ================= helpers for this story =================
const OLIVE = noiseTex('#4e5032', '#3d3f27', { seed: 5, blobs: 1600, rep: 3 }), TRK = noiseTex('#34322c', '#24221e', { seed: 7, blobs: 900, rep: 6 });
// the Pershing glb is untextured pastel: paint it olive drab, dark tracks, and make its gun 35 % longer (the T15E1 90 mm of the T26E4)
function superPershing({ plate = false, box = false } = {}) {
  const T = model('pershing'); T.updateMatrixWorld(true);
  T.traverse(o => { if (!o.isMesh) return; const nm = [].concat(o.material)[0].name || ''; o.material = new THREE.MeshStandardMaterial({ map: /TRACK/.test(nm) ? TRK : OLIVE, color: /TRACK/.test(nm) ? 0xffffff : (/texto|wire/.test(nm) ? 0x2a2a24 : 0xffffff), roughness: /TRACK/.test(nm) ? 0.9 : 0.72, metalness: 0.15 }); if (/GLASS/.test(nm)) o.material = new THREE.MeshStandardMaterial({ color: 0x223322, roughness: 0.2, metalness: 0.3 }); });
  const b = tbox(T); const hits = []; for (let y = 1.0; y <= 3.0; y += 0.025) { const h = surf(T, V(b.max.x + 3, y, 0), V(-1, 0, 0)); if (h) hits.push([y, h.x]); }
  const gy = hits.filter(([, x]) => x > b.max.x - 1.2).map(([y]) => y); const G = { y: gy.length ? (Math.min(...gy) + Math.max(...gy)) / 2 : 2.1, z: 0, tip: b.max.x, x0: 0 };
  // mantlet face: first hit from the front just above the gun
  const mf = [0.22, 0.3, 0.38].map(dy => surf(T, V(b.max.x + 3, G.y + dy, G.z), V(-1, 0, 0))).filter(h => h && h.x < b.max.x - 1.2).sort((p, q) => q.x - p.x)[0]; const mx = mf ? mf.x : b.max.x - 3.2; G.x0 = mx;
  const vt = surf(T, V(mx + 0.45, 5, G.z), V(0, -1, 0)); if (vt && vt.y > 1.2) G.y = vt.y - 0.1;
  const P = panzerPlate(1.2, 0.85, [0, -0.1]); P.position.set(mx + 0.03, G.y + 0.1, G.z); P.rotation.y = Math.PI / 2; T.add(P); P.visible = plate;
  // turret rear for the counterweight box
  const rb = surf(T, V(b.min.x - 3, G.y + 0.1, G.z), V(1, 0, 0)); const rx = rb ? rb.x : b.min.x + 1.5;
  const BX = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.5, 1.4), new THREE.MeshStandardMaterial({ map: OLIVE, roughness: 0.75, metalness: 0.2 })); BX.position.set(rx - 0.38, G.y + 0.05, G.z); BX.castShadow = true; T.add(BX); BX.visible = box;
  T.userData = { ...T.userData, G, P, BX, mx, rx, b };
  return T;
}
// an 80 mm plate cut from a Panther glacis: Panther grey, rough cut edges, hole for the gun (w x h, hole offset from centre)
function panzerPlate(w, h, [hx, hy]) { const s = new THREE.Shape(); const rn = RN(3); const pts = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]];
  s.moveTo(...pts[0]); for (let i = 1; i <= 4; i++) { const [ax, ay] = pts[i - 1], [bx, by] = pts[i % 4]; for (let k = 1; k <= 6; k++) s.lineTo(lerp(ax, bx, k / 6) + (rn() - 0.5) * 0.03, lerp(ay, by, k / 6) + (rn() - 0.5) * 0.03); }
  const hole = new THREE.Path(); hole.absarc(hx, hy, 0.13, 0, Math.PI * 2, true); s.holes.push(hole);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.09, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 1 }); g.translate(0, 0, -0.045);
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: noiseTex('#5c5c55', '#45463f', { seed: 9, blobs: 900, rep: 2 }), roughness: 0.7, metalness: 0.25 })); m.castShadow = true; m.userData.noClip = true;
  const grp = new THREE.Group(); grp.add(m);
  // German cross stencil fragment on the cut plate (reads "this came off a German tank")
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(30, 0, 30, 128); x.fillRect(0, 50, 100, 30); x.fillStyle = '#111'; x.fillRect(38, 0, 14, 128); x.fillRect(0, 58, 100, 14);
  const dec = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.34), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, roughness: 0.8 })); dec.position.set(w / 2 - 0.22, h / 2 - 0.22, 0.056); dec.userData.noClip = true; grp.add(dec);
  return grp; }
// glowing weld bead along the plate edge (k 0..1 drawn)
function weldLine(T, P, w, h) { const pts = []; for (const [a, c] of [[[-w / 2, -h / 2], [w / 2, -h / 2]], [[w / 2, -h / 2], [w / 2, h / 2]], [[w / 2, h / 2], [-w / 2, h / 2]], [[-w / 2, h / 2], [-w / 2, -h / 2]]]) for (let k = 0; k < 12; k++) pts.push(V(lerp(a[0], c[0], k / 12), lerp(a[1], c[1], k / 12), -0.03));
  const cv = new THREE.CatmullRomCurve3(pts, true); const g = new THREE.TubeGeometry(cv, 160, 0.022, 6, true); const NI = g.index.count;
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffa040).multiplyScalar(2.5), toneMapped: false, transparent: true })); m.userData.noClip = true; P.add(m);
  return { cv, set(k, glow = 1) { g.setDrawRange(0, Math.floor(NI * clamp(k) / 36) * 36); m.visible = k > 0; m.material.opacity = glow; m.material.color.set(0xffa040).multiplyScalar(0.4 + 2.2 * glow); } }; }
function panther(sc, x, z, ry, tilt = 0) { const T = model('panther'); T.position.set(x, 0, z); T.rotation.set(0, ry, tilt); sc.add(T); T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.color) m.color.multiplyScalar(0.62); }); }); return T; }
function burnt(T, k = 0.45) { T.traverse(o => { if (o.isMesh) o.material = [].concat(o.material).map(m => { m = m.clone(); if (m.color) m.color.lerp(new THREE.Color(0x2a2420), k); return m; }).at(0); }); return T; }
const GRAY = (o = {}) => ({ exposure: 1.05, bloom: 0.3, ao: !globalThis.NOAO, film: 1, ...o });

// 0 HOOK: close front quarter of the Super Pershing; the grey German plate on its gun; weld sparks; GERMAN ARMOUR?
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 12]] }); const T = superPershing({ plate: true, box: true }); T.rotation.y = 0.35; w.scene.add(T); T.position.y = w.hAt(0, 0); const { G, P, b } = T.userData; const c = cam(W > H ? 40 : 46); const d = D(0);
  const wl = weldLine(T, P, 1.2, 0.85); const sp = [0, 1, 2].map(i => sparkBurst(w.scene, T.localToWorld(V(T.userData.mx + 0.12, G.y + 0.1 - 0.42, G.z + 0.45 - i * 0.45)), V(0.4, 0.8, 0.3), { seed: 3 + i }));
  const tp = WD('german@l1', 0, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; wl.set(1, 0.6 + 0.4 * Math.sin(t * 20)); sp.forEach((s, i) => s.set(((t + i * 0.37) % 1.1) * 0.6));
    const u = easeOut(range(t, 0, d)); const f = T.localToWorld(V(G.x0 + lerp(4.2, 3.2, u), 0, lerp(4.6, 3.4, u))); const l = T.localToWorld(V(T.userData.mx, G.y - 0.2, G.z));
    place(c, [f.x, w.hAt(0, 0) + lerp(2.0, 2.3, u), f.z], [l.x, w.hAt(0, 0) + l.y, l.z]); addShake(c, t, 0.2, 1);
    return LOOK({ gfx: HOOK(W, H, t, 'GERMAN<br>ARMOUR?') + (t > tp ? TAG(c, W, H, T.localToWorld(V(T.userData.mx + 0.1, G.y + 0.5, G.z + 0.4)), 'FROM A PANTHER', -40, -110, '#ffd400', tp) : '') });
  } };
}
// 1 1945: the one Super Pershing drives up a field road, long gun first
function s_drive({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.4, flats: [[0, 0, 16]] }); const T = superPershing(); w.scene.add(T); const { G, b } = T.userData; const c = cam(W > H ? 40 : 46); const d = D(1);
  const dust = smoke(w.scene, [0, w.hAt(0, 0) + 0.5, 0], { n: 16, r: 1.6, h: 0.8, size: 2.2, color: 0xa89878, op: 0.25 }); const ts = WD('super@l2', 1, 0.5), tk = WD('king@l2', 1, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = -9 + t * 2.2; T.position.set(x, w.hAt(x, 0) + Math.sin(t * 8) * 0.008, 0); T.rotation.y = 0; dust.position.set(x - 2.5 - (b.max.x - b.min.x) * 0.5, 0, 0);
    const u = easeInOut(range(t, 0, d)); const l = T.localToWorld(V(mid(b) + 1.2, 1.5, 0)); place(c, [x + lerp(9, 6, u), w.hAt(0, 0) + lerp(1.3, 1.6, u), lerp(7.5, 8.5, u)], [l.x, l.y, l.z]); addShake(c, t, 0.3, 2);
    return LOOK({ gfx: (t > ts ? TAG(c, W, H, T.localToWorld(V(mid(b), 3.0, 0)), 'SUPER PERSHING', -40, -170, '#ffd400', ts) : '') + (t > tk ? BIG(H, 'ONLY ONE IN EUROPE', t - tk, '#ffffff') : '') });
  } };
}
// 2 a wrecked Panther in the field; GIs at it; its front plate glows along the cut and lifts away
function s_cut({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 12]], seed: 6 }); const Q = panther(w.scene, 0, 0, 0.5, 0.02); Q.position.y = w.hAt(0, 0) - 0.05; burnt(Q, 0.35); const qb = tbox(Q); const c = cam(W > H ? 40 : 46); const d = D(2);
  // the cut plate lies on the ground in front of the wreck (cut edges still glowing), then is lifted away
  const P = panzerPlate(1.6, 1.1, [9, 9]); const fwd = V(Math.cos(0.5), 0, -Math.sin(0.5)); const pc = V(0, 0, 0).addScaledVector(fwd, 5.4); const piv = new THREE.Group(); piv.position.set(pc.x, w.hAt(pc.x, pc.z) + 0.08, pc.z); piv.rotation.set(-Math.PI / 2 + 0.12, 0, 0.5, 'YXZ'); w.scene.add(piv); piv.add(P);
  const wl = weldLine(null, P, 1.6, 1.1); const sm = smoke(w.scene, Q.localToWorld(V(mid(qb) - 1, 2.6, 0)).toArray(), { n: 10, r: 0.8, h: 2.5, size: 2.2, color: 0x5a5650, op: 0.35 });
  const g1 = gi(w.scene), g2 = gi(w.scene, { h: 0.03 }); const tc = WD('front@l3', 2, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t;
    const a1 = pc.clone().add(V(1.2, 0, 1.6)), a2 = pc.clone().add(V(-1.4, 0, 1.3)); g1.root.position.set(a1.x, w.hAt(a1.x, a1.z), a1.z); const tq = pc; g1.pose('point', t, { from: 0.2, face: Math.atan2(tq.x - a1.x, tq.z - a1.z) }); g2.root.position.set(a2.x, w.hAt(a2.x, a2.z), a2.z); g2.pose('look', t, { from: 0.4, face: Math.atan2(tq.x - a2.x, tq.z - a2.z) });
    sm.children.forEach(s => { s.position.y = s.userData.base.y + ((t * 0.3 + s.userData.k) % 1) * 2; s.material.opacity = 0.3 * (1 - ((t * 0.3 + s.userData.k) % 1)); });
    wl.set(1, Math.max(0, 1 - range(t, 0, tc + 0.8))); const lift = easeInOut(range(t, tc + 0.4, d)); P.position.set(0, 0, lift * 1.4); P.rotation.x = -lift * 0.5;
    const u = easeInOut(range(t, 0, d)); const f = pc.clone().addScaledVector(fwd, lerp(6.5, 5.5, u)).add(V(lerp(2.5, 2, u), 0, lerp(4.5, 3.8, u))); const l = pc.clone().addScaledVector(fwd, -1.6); place(c, [f.x, w.hAt(0, 0) + lerp(3.0, 2.6, u), f.z], [l.x, w.hAt(0, 0) + 0.9, l.z]); addShake(c, t, 0.2, 3);
    return LOOK({ gfx: t > tc ? TAG(c, W, H, P.localToWorld(V(0.3, 0.3, 0.06)), '80 mm PANTHER PLATE', -40, -300, '#ffd400', tc) : '' });
  } };
}
// 3 the plate lowers onto the Pershing's gun mantlet; a GI welds it; WELDED ON
function s_weld({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 12]] }); const T = superPershing({ plate: true }); T.rotation.y = -0.25; w.scene.add(T); T.position.y = w.hAt(0, 0); const { G, P, mx } = T.userData; const c = cam(W > H ? 40 : 46); const d = D(3);
  const wl = weldLine(T, P, 1.2, 0.85); const p0 = P.position.clone(); const tw = WD('welded@l4', 3, 0.3);
  const cs = [[-0.6, -0.42], [0.6, -0.42], [0.6, 0.42], [-0.6, 0.42]].map(([a, h], i) => sparkBurst(w.scene, T.localToWorld(V(mx + 0.12, p0.y + h, G.z - a)), V(0.5, 0.7, 0.3), { seed: 5 + i }));
  return { scene: w.scene, camera: c, update(t) { TT = t; const drop = easeOut(range(t, 0, Math.max(0.5, tw - 0.1))); P.position.set(p0.x + (1 - drop) * 0.4, p0.y + (1 - drop) * 1.4, p0.z);
    const k = range(t, tw, d * 0.95); wl.set(k, 1); cs.forEach((s, i) => s.set(k > i * 0.25 && k < (i + 1) * 0.25 + 0.05 ? ((t * 3) % 1) * 0.5 : -1));
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(mx + lerp(3.6, 3.0, u), 0, G.z + lerp(3.2, 2.6, u))); const l = T.localToWorld(V(mx, G.y, G.z)); place(c, [f.x, w.hAt(0, 0) + lerp(2.4, 2.2, u), f.z], [l.x, w.hAt(0, 0) + l.y, l.z]); addShake(c, t, 0.2, 4);
    return LOOK({ gfx: t > tw ? BIG(H, 'WELDED ON', t - tw, '#ffd84a') : '' });
  } };
}
// 4 side view: the nose dips under the new weight; a 1-ton box drops onto the turret rear; the tank levels
function s_balance({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.2, flats: [[0, 0, 12]] }); const T = superPershing({ plate: true, box: true }); w.scene.add(T); const y0 = w.hAt(0, 0); const { G, BX, rx, b } = T.userData; const c = cam(W > H ? 40 : 46); const d = D(4);
  const by0 = BX.position.y; const tb = WD('box@l5', 4, 0.55);
  return { scene: w.scene, camera: c, update(t) { TT = t; const dip = easeOut(range(t, 0.2, 1.0)) * (1 - easeInOut(range(t, tb + 0.15, tb + 0.8))); T.rotation.z = -0.035 * dip; T.position.y = y0 - 0.06 * dip;
    const drop = easeIn(range(t, tb - 0.5, tb + 0.15)); BX.position.y = by0 + (1 - drop) * 2.2; BX.visible = t > tb - 0.5;
    const u = easeInOut(range(t, 0, d)); const l = T.localToWorld(V(mid(b), 1.4, 0)); place(c, [l.x - 0.8 + lerp(0.4, -0.4, u), y0 + 2.2, lerp(12.5, 13.3, u)], [l.x - 0.8, y0 + 1.4, 0]); addShake(c, t, t > tb + 0.15 && t < tb + 0.6 ? 1.2 : 0.15, 5);
    return LOOK({ gfx: (t < tb ? TAG(c, W, H, T.localToWorld(V(G.tip - 0.6, G.y, G.z)), 'TOO HEAVY', 40, -230, '#ff6a4a', 0.9) : '') + (t > tb + 0.2 ? TAG(c, W, H, T.localToWorld(V(rx - 0.4, G.y + 0.4, G.z)), '1-TON BOX', 40, -260, '#ffd400', tb + 0.2) : '') });
  } };
}
// 5 the shot: behind the Pershing, it fires; tracer far down the valley; a German tank burns; 1,500 YARDS
function s_fire({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.6, flats: [[0, 0, 12], [28, -3, 8]], fog: 0.006 }); const T = superPershing({ plate: true, box: true }); T.rotation.y = -0.11; w.scene.add(T); T.position.y = w.hAt(0, 0); const { G, b } = T.userData; const c = cam(W > H ? 34 : 40); const d = D(5);
  const E = model('pz4'); E.position.set(28, w.hAt(28, -3), -3); E.rotation.y = 2.6; w.scene.add(E);
  const tip = T.localToWorld(V(G.tip, G.y, G.z)); const tgt = E.localToWorld(V(0, 1.6, 0)); const mf = muzzle(w.scene, tip, tgt.clone().sub(tip).normalize(), 1.6); const tr = tracer(w.scene, tip, tgt, 0xffd080, 8); const bm = boom(w.scene, tgt.clone().setY(tgt.y - 1), 1.6, 4); bm.g.children.filter(p => p.isSprite && p.material.blending !== THREE.AdditiveBlending).forEach(p => bm.g.remove(p));
  const tf = Math.max(0.3, WD('hit@l6', 5, 0.35) - 0.25), tt = tf + 0.45, ty = WD('yards@l6', 5, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; mf.set(t > tf ? Math.exp(-(t - tf) * 10) : 0); tr.set(range(t, tf, tt)); bm.set(t - tt);
    const rec = t > tf ? Math.exp(-(t - tf) * 6) * Math.sin((t - tf) * 30) * 0.03 : 0; T.position.x = -rec * 3;
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(b.min.x - lerp(5.0, 6.0, u), 0, lerp(2.4, 2.8, u))); const lk = tip.clone().lerp(tgt, 0.5); place(c, [f.x, w.hAt(0, 0) + 4.6, f.z], [lk.x, lk.y, lk.z]); addShake(c, t, 0.15 + (t > tf && t < tf + 0.8 ? 2.2 * Math.exp(-(t - tf) * 5) : 0), 6);
    return LOOK({ gfx: t > ty - 0.6 ? BIG(H, '1,500 YARDS', t - ty + 0.6, '#ffd84a') : '' });
  } };
}
// 6 after the war: grey day, a vehicle dump; the Super Pershing parked among wrecks; ONLY ONE; hold
function s_scrap({ makeStage, W, H }) {
  const w = field(makeStage, { az: 1.2, flats: [[0, 0, 16]], fog: 0.012, seed: 9 }); const T = burnt(superPershing({ plate: true, box: true }), 0.25); T.rotation.y = 0.5; w.scene.add(T); T.position.y = w.hAt(0, 0); const { G, b } = T.userData; const c = cam(W > H ? 40 : 46); const d = D(6);
  const wr = [['pz4', -10, -9, 1.2], ['sherman2', -3, -13, -0.6], ['pz4', -16, -3, 2.2], ['sherman2', 9, -12, 2.8]].map(([n, x, z, r]) => { const o = burnt(model(n), 0.55); o.position.set(x, w.hAt(x, z), z); o.rotation.set(0, r, (Math.random() - 0.5) * 0.04); w.scene.add(o); return o; });
  const to = WD('one@l7', 6, 0.25);
  return { scene: w.scene, camera: c, update(t) { TT = t; const u = easeInOut(range(t, 0, d)); const l = T.localToWorld(V(mid(b) + 0.5, 1.5, 0)); place(c, [l.x + lerp(7, 9, u), w.hAt(0, 0) + lerp(1.6, 2.6, u), l.z + lerp(8.5, 10.5, u)], [l.x, l.y, l.z]);
    return GRAY({ gfx: t > to ? TAG(c, W, H, T.localToWorld(V(mid(b), 3.0, 0)), 'ONLY ONE', -40, -170, '#ffd400', to) : '' });
  } };
}
const BUILD = [s_hook, s_drive, s_cut, s_weld, s_balance, s_fire, s_scrap];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
