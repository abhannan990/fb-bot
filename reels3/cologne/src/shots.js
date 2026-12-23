// "Cologne 1945": Pershing vs Panther at the cathedral (6 Mar 1945), filmed by an Army cameraman; 68 years later the gunner meets a German tank man (2013).
// (engine copied from reels3/spersh) "Super Pershing": the one T26E4 sent to Europe (3rd Armored Division, 1945); its crew welded an 80 mm plate cut from a wrecked Panther's glacis over the
// gun mantlet, then a ~1 t box on the turret rear to balance it; April 1945 it hit a German tank at 1,500 yd; it ended in a scrap dump - Military Short (23 Dec 2026).
// Models: Pershing by Joanthan To (Sketchfab CC BY, recoloured, gun lengthened), Panther by brow.wes (Sketchfab CC BY), Panzer IV + M4 Sherman (Sketchfab CC BY,
// see credits), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed as GIs; Poly Haven CC0 ground/sky/plants.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
import { loadCast, makeReal } from './realperson.js';
await loadWorld({ hdris: ['farm_field_puresky_2k', 'kloofendal_overcast_puresky_2k', 'kloofendal_48d_partly_cloudy_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04', 'cobblestone_floor_08', 'burned_ground_01'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'rock_09', 'barrel_03'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['pershing', 'panther', 'sherman2']);
await loadCast(['real_grandpa', 'real_dad'], { walk_in: K('walk_in'), pp_shake: K('pp_shake'), ch_pat: K('ch_pat'), talk: Q('q_Idle_Talking_Loop') });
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


// ================= Cologne: a cobbled square, ruined facades, the cathedral's two dark towers at the end of the street =================
const TL = new THREE.TextureLoader(); const PT = {};
for (const n of ['castle_brick_07']) { PT[n] = {}; for (const k of ['diff', 'nor', 'arm']) { const t = await TL.loadAsync(`./assets/ph/tex/${n}/${k}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (k === 'diff') t.colorSpace = THREE.SRGBColorSpace; PT[n][k] = t; } }
const ptex = (n, rx, ry) => { const o = {}; for (const k of ['diff', 'nor', 'arm']) { const t = PT[n][k].clone(); t.repeat.set(rx, ry); t.needsUpdate = true; o[k] = t; } return o; };
const OLIVE = noiseTex('#4e5032', '#3d3f27', { seed: 5, blobs: 1600, rep: 3 }), TRK = noiseTex('#34322c', '#24221e', { seed: 7, blobs: 900, rep: 6 });
const paintPershing = T => { T.traverse(o => { if (!o.isMesh) return; const nm = [].concat(o.material)[0].name || ''; o.material = new THREE.MeshStandardMaterial({ map: /TRACK/.test(nm) ? TRK : OLIVE, color: /TRACK/.test(nm) ? 0xffffff : (/texto|wire/.test(nm) ? 0x2a2a24 : 0xffffff), roughness: /TRACK/.test(nm) ? 0.9 : 0.72, metalness: 0.15 }); if (/GLASS/.test(nm)) o.material = new THREE.MeshStandardMaterial({ color: 0x223322, roughness: 0.2, metalness: 0.3 }); o.castShadow = o.receiveShadow = true; }); return T; };
const stoneMat = (rx, ry, color = 0x6a645c) => { const t = ptex('castle_brick_07', rx, ry); return new THREE.MeshStandardMaterial({ map: t.diff, normalMap: t.nor, roughnessMap: t.arm, color, roughness: 1 }); };
const DARK = new THREE.MeshStandardMaterial({ color: 0x14120f, roughness: 1 });
function box(g, w, h, d, x, y, z, m) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y + h / 2, z); b.castShadow = b.receiveShadow = true; g.add(b); return b; }
// one gothic tower: stacked stages with buttresses, lancet windows, an open octagon and a spire with crockets
function tower(g, x, z, s, m) {
  const st = [[11, 26], [9.6, 18], [8.2, 12]]; let y = 0;
  for (const [w, hh] of st) { box(g, w, hh, w, x, y, z, m);
    for (const sx of [-1, 1]) { box(g, 1.1, hh * 0.96, 1.1, x + sx * (w / 2 - 0.2), y, z + w / 2 - 0.2, m); box(g, 1.1, hh * 0.96, 1.1, x + sx * (w / 2 - 0.2), y, z - w / 2 + 0.2, m); }
    for (const wx of [-w / 4, w / 4]) { const win = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.16, hh * 0.55), DARK); win.position.set(x + wx, y + hh * 0.5, z + w / 2 + 0.02); g.add(win);
      const tip = new THREE.Mesh(new THREE.ConeGeometry(w * 0.08 * 1.42, w * 0.18, 4), DARK); tip.rotation.y = Math.PI / 4; tip.scale.z = 0.05; tip.position.set(x + wx, y + hh * 0.775 + w * 0.09, z + w / 2 + 0.02); g.add(tip); }
    y += hh; }
  const oc = new THREE.Mesh(new THREE.CylinderGeometry(3.4, 3.8, 10, 8), m); oc.position.set(x, y + 5, z); oc.castShadow = true; g.add(oc); y += 10;
  const sp = new THREE.Mesh(new THREE.ConeGeometry(3.6, 24, 8), m); sp.position.set(x, y + 12, z); sp.castShadow = true; g.add(sp);
  for (let k = 0; k < 7; k++) for (let a = 0; a < 8; a++) { const r = 3.4 * (1 - k / 7.5), yy = y + 2 + k * 3; const c = new THREE.Mesh(new THREE.ConeGeometry(0.35, 1.2, 5), m); c.position.set(x + Math.cos(a * Math.PI / 4) * r, yy, z + Math.sin(a * Math.PI / 4) * r); g.add(c); }
  const fin = new THREE.Mesh(new THREE.SphereGeometry(0.6, 8, 6), m); fin.position.set(x, y + 24.3, z); g.add(fin);
}
function cathedral(sc, z0, blackened = 1) {
  const g = new THREE.Group(); const m = stoneMat(3, 6, blackened ? 0x46423c : 0x6e695f);
  tower(g, -8.5, 0, 1, m); tower(g, 8.5, 0, 1, m);
  box(g, 6, 34, 10, 0, 0, 0, m); const pg = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 14), DARK); pg.position.set(0, 7, 5.03); g.add(pg);
  const gab = new THREE.Mesh(new THREE.ConeGeometry(4.3, 8, 4), m); gab.rotation.y = Math.PI / 4; gab.scale.z = 0.3; gab.position.set(0, 38, 0); g.add(gab);
  const rw = new THREE.Mesh(new THREE.CircleGeometry(2.4, 24), DARK); rw.position.set(0, 25, 5.03); g.add(rw);
  box(g, 26, 30, 60, 0, 0, -36, m); const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 13.5, 12, 4, 1), m); roof.rotation.set(Math.PI / 2, Math.PI / 4, 0); roof.scale.set(1, 5, 0.6); roof.position.set(0, 36, -36); g.add(roof);
  g.position.set(0, 0, z0); sc.add(g); return g;
}
// a street wall: houses side by side with window holes; ruined = broken tops, blackened, some empty window frames lit by sky
function facades(sc, side, z0, z1, ruined, rn) {
  const g = new THREE.Group(); let z = z0;
  while (z > z1) { const w = 7 + rn() * 4, hh = ruined ? 7 + rn() * 9 : 13 + rn() * 4; const m = stoneMat(w / 4, hh / 4, ruined ? 0x6a5e52 : [0xb8a890, 0xa89880, 0xc0b49c][Math.floor(rn() * 3)]);
    const b = box(g, 6, hh, w, side * 16, 0, z - w / 2, m);
    if (ruined) for (let k = 0; k < 3; k++) { const c = box(g, 6.2, 1.5 + rn() * 2.5, 1 + rn() * 2, side * 16, hh - 1.5 - rn() * 2, z - rn() * w, m); c.rotation.x = (rn() - 0.5) * 0.4; }
    for (let fl = 0; fl < Math.floor(hh / 3.4) - (ruined ? 0 : 1); fl++) for (let c = 0; c < Math.floor(w / 2.4); c++) { const wn = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.7), DARK);
      wn.position.set(side * (16 - 3.02), 2.2 + fl * 3.4, z - 1.3 - c * 2.4); wn.rotation.y = -side * Math.PI / 2; g.add(wn); }
    z -= w + (ruined && rn() < 0.25 ? 3 + rn() * 4 : 0); }
  sc.add(g); return g;
}
function city(makeStage, { year = 1945, az = 1.9, fog = 0.006, seed = 6 } = {}) {
  const old = year < 2000; const sc = makeStage({ shadowSize: 24, sunDir: [-6, 7, 4], sun: 1.6 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(old ? 0xf2e6d4 : 0xfff2dc); key.intensity = old ? 1.6 : 2.2;
  realSky(sc, old ? 'kloofendal_overcast_puresky_2k' : 'kloofendal_48d_partly_cloudy_puresky_2k', { az, bg: 1.0, env: 0.85, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd0dae6); h.groundColor.set(0x585048); h.intensity = 0.5; });
  terrain(sc, { a: 'cobblestone_floor_08', b: old ? 'burned_ground_01' : 'cobblestone_floor_08', tint: old ? 0xa8a49c : 0xd8d4cc, tintB: 0x9a9088, rep: 3.0, amp: 0.05, flat: [[0, 0, 400]], craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(old ? 0xa8acb0 : 0xc0ccd8, old ? fog : fog * 0.5);
  const rn = RN(seed); cathedral(sc, -78, old ? 1 : 0); facades(sc, -1, 30, -62, old, rn); facades(sc, 1, 30, -62, old, rn);
  if (old) { scatter(sc, ['rock_07', 'rock_09'], 70, { area: [-13, 13, -60, 26], size: [0.3, 1.1], clear: [[0, -36, 5], [-2, 12, 5], [0, 0, 4]], seed: seed + 2, sink: 0.2, tilt: 0.6, tintC: 0x8a8278 });
    const rb = stoneMat(1, 1, 0x6a5e52); for (let i = 0; i < 26; i++) { const sd = rn() < 0.5 ? -1 : 1; const b = box(sc, 0.6 + rn() * 1.6, 0.3 + rn() * 0.9, 0.6 + rn() * 1.6, sd * (10.5 + rn() * 2.4), -0.1, -55 + rn() * 80, rb); b.rotation.set(rn() * 0.5, rn() * 3, rn() * 0.5); } }
  else { for (let i = 0; i < 6; i++) { const lp = new THREE.Group(); const pm = new THREE.MeshStandardMaterial({ color: 0x23272a, roughness: 0.6, metalness: 0.5 }); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 4.2, 8), pm); pole.position.y = 2.1; lp.add(pole);
      const hd = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.5, 0.35), pm); hd.position.y = 4.4; lp.add(hd); lp.position.set(i % 2 ? 9 : -9, 0, 18 - i * 12); sc.add(lp); } }
  return { scene: sc, key, rn };
}
const tank = (sc, n, x, z, ry) => { const T = model(n); if (n === 'pershing') paintPershing(T); T.position.set(x, 0, z); T.rotation.y = ry; sc.add(T); T.userData.b = tbox(T); return T; };
function burnt(T, k = 0.5) { T.traverse(o => { if (!o.isMesh) return; const arr = Array.isArray(o.material); const ms = [].concat(o.material).map(m => { m = m.clone(); if (m.color) m.color.lerp(new THREE.Color(0x2a2420), k); if (m.map) m.color.multiplyScalar(0.7); return m; }); o.material = arr ? ms : ms[0]; }); return T; }
// fire on a wreck: flame sprites + embers + a thin grey smoke column (light, so it never reads as a black blob)
function fire(sc, pos, s = 1, seed = 3) { const g = new THREE.Group(); g.position.copy(pos); sc.add(g); const rn = RN(seed); const fl = [], sm = [];
  for (let i = 0; i < 16; i++) { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: i % 3 ? 0xff6a18 : 0xffc060, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); p.userData.o = [rn() - 0.5, rn(), rn() - 0.5, rn() * 6]; g.add(p); fl.push(p); }
  for (let i = 0; i < 10; i++) { const p = smokeSprite(0x8a8682); p.userData.r = rn(); p.userData.x = rn() - 0.5; g.add(p); sm.push(p); }
  const L = new THREE.PointLight(0xff7a30, 30 * s, 14 * s, 1.6); L.position.y = 1; g.add(L);
  return { g, set(t, a = 1) { g.visible = a > 0.01; fl.forEach(p => { const [x, y, z, ph] = p.userData.o; const k = (t * 1.4 + ph) % 1; p.position.set(x * 1.2 * s, (0.2 + k * 1.6) * s, z * 1.2 * s); p.scale.setScalar(s * (1.4 - k) * (0.8 + 0.3 * Math.sin(t * 9 + ph)) * a); p.material.opacity = (1 - k) * a; });
    sm.forEach(p => { const k = (t * 0.12 + p.userData.r) % 1; p.position.set(p.userData.x * s + k * 1.5 * s, (1.6 + k * 7) * s, 0); p.scale.setScalar(s * (1.2 + k * 3.5)); p.material.opacity = 0.32 * Math.sin(k * Math.PI) * a; });
    L.intensity = 30 * s * a * (0.8 + 0.2 * Math.sin(t * 17)); } };
}
const SEPIA = (W, H, t, txt = 'NEWSREEL \u00b7 1945') => `<div style="position:absolute;inset:0;background:rgba(120,82,40,.55);mix-blend-mode:color"></div><div style="position:absolute;inset:0;background:rgba(40,28,14,${0.08 + 0.05 * Math.abs(Math.sin(t * 23))})"></div>`
  + `<div style="position:absolute;left:0;top:0;bottom:0;width:${W * 0.07}px;background:repeating-linear-gradient(#0a0a0a 0 34px,#d8d0c0 34px 58px,#0a0a0a 58px 76px);background-position:0 ${-(t * 480) % 76}px;border-right:6px solid #0a0a0a"></div>`
  + `<div style="position:absolute;right:0;top:0;bottom:0;width:${W * 0.07}px;background:repeating-linear-gradient(#0a0a0a 0 34px,#d8d0c0 34px 58px,#0a0a0a 58px 76px);background-position:0 ${-(t * 480) % 76}px;border-left:6px solid #0a0a0a"></div>`
  + `<div style="position:absolute;left:0;right:0;top:${H * 0.2}px;text-align:center;font:900 54px/1 Lab;color:#f4ead0;-webkit-text-stroke:5px #000;paint-order:stroke fill;letter-spacing:3px">${txt}</div>`;
// grey the old men's hair, dark civilian jacket (no cap)
function oldMan(p, jacket = '#2a3450') { p.root.traverse(o => { if (!o.isMesh || !o.material) return; const n = (o.name + ' ' + (o.material.name || '')).toLowerCase();
  if (o.userData.hair || /hair|brow|beard|mustache/.test(n)) { o.material = o.material.clone(); const mp = o.material.map; if (mp && mp.image) { const cv = document.createElement('canvas'); cv.width = mp.image.width; cv.height = mp.image.height; const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(4.5)'; x.drawImage(mp.image, 0, 0);
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = mp.flipY; o.material.map = tx; } o.material.color = new THREE.Color(0xdedcd6); if (o.material.sheenColor) o.material.sheenColor = new THREE.Color(0.5, 0.5, 0.5); }
  else if (o.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|jean|top|cloth/.test(n)) { const img = o.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(1.9) contrast(0.9)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = /pant|trous|jean/.test(n) ? '#6a6a6e' : jacket; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = o.material.map.flipY; o.material = o.material.clone(); o.material.map = tx; o.material.color = new THREE.Color(0xffffff); } }); return p; }
// tank forward = +x; facing -z (toward the cathedral) = ry +PI/2, facing +z = -PI/2
const PZ = [3, -34], PERS = [-2.5, 6];
function duelSet(makeStage, { pantherBurnt = 0 } = {}) {
  const w = city(makeStage, { year: 1945 }); const sc = w.scene;
  const P = tank(sc, 'panther', PZ[0], PZ[1], -Math.PI / 2 - 0.12); if (pantherBurnt) burnt(P, 0.35);
  const S1 = burnt(tank(sc, 'sherman2', -4.5, -17, Math.PI / 2 + 0.3), 0.6), S2 = burnt(tank(sc, 'sherman2', 5.5, -9, Math.PI / 2 - 0.4), 0.6);
  const f1 = fire(sc, S1.localToWorld(V(0, 1.9, 0)), 1.0, 3), f2 = fire(sc, S2.localToWorld(V(0, 1.9, 0)), 0.9, 7);
  return { ...w, P, S1, S2, f1, f2 };
}
const pantherGun = P => { const b = P.userData.b; return { tip: P.localToWorld(V(b.max.x + 0.3, 2.05, 0)), hull: P.localToWorld(V(b.max.x - 1.0, 1.3, 0)), mid: P.localToWorld(V(mid(b), 1.4, 0)) }; };
const persGun = T => { const b = T.userData.b; return { tip: T.localToWorld(V(b.max.x + 0.2, 2.3, 0)), mid: T.localToWorld(V(mid(b), 1.6, 0)), rear: T.localToWorld(V(b.min.x, 1.5, 0)) }; };

// 0 HOOK: the duel itself, from behind the Pershing: a flash, the tracer down the street, the hit on the Panther under the cathedral towers
function c_hook({ makeStage, W, H }) {
  const w = duelSet(makeStage); const sc = w.scene; const T = tank(sc, 'pershing', PERS[0], PERS[1] - 4, Math.PI / 2 + 0.08); const c = cam(W > H ? 34 : 40); const d = D(0);
  const g = persGun(T), pg = pantherGun(w.P); const tf = 0.7; const mf = muzzle(sc, g.tip, pg.hull.clone().sub(g.tip).normalize(), 1.4); const tr = tracer(sc, g.tip, pg.hull, 0xffd080, 9); const sp = sparkBurst(sc, pg.hull, V(1, 0.6, 0.2), { n: 90, len: 2.4, seed: 4 });
  const tc = WD('cathedral@l1', 0, 0.8);
  return { scene: sc, camera: c, update(t) { TT = t; w.f1.set(t); w.f2.set(t); mf.set(t > tf ? Math.exp(-(t - tf) * 10) : 0); tr.set(range(t, tf, tf + 0.32)); sp.set(t - tf - 0.32);
    T.position.x = PERS[0] - (t > tf ? Math.exp(-(t - tf) * 6) * Math.sin((t - tf) * 30) * 0.08 : 0);
    const u = easeOut(range(t, 0, d)); const f = T.localToWorld(V(T.userData.b.min.x + lerp(0.6, -0.4, u), 0, lerp(-2.2, -2.6, u))); place(c, [f.x, lerp(3.1, 3.4, u), f.z], [lerp(2.0, 1.5, u), lerp(3.5, 8, u), lerp(-34, -44, u)]);
    addShake(c, t, 0.12 + (t > tf && t < tf + 0.7 ? 2.0 * Math.exp(-(t - tf) * 5) : 0), 2);
    return LOOK({ gfx: HOOK(W, H, t, 'DUEL AT THE<br>CATHEDRAL') + (t > tc ? TAG(c, W, H, V(-8.5, 55, -78), 'COLOGNE, 1945', 40, 120, '#ffd400', tc) : '') });
  } };
}
// 1 the Panther waits by the cathedral; two Shermans burn in the street
function c_panther({ makeStage, W, H }) {
  const w = duelSet(makeStage); const sc = w.scene; const c = cam(W > H ? 36 : 42); const d = D(1); const pg = pantherGun(w.P);
  const tp = WD('panther@l2', 1, 0.3), ts = WD('shermans@l2', 1, 0.85);
  return { scene: sc, camera: c, update(t) { TT = t; w.f1.set(t + 3); w.f2.set(t + 3); const u = easeInOut(range(t, 0, d));
    place(c, [lerp(-7.5, -6.8, u), lerp(2.6, 2.9, u), lerp(-3, -5, u)], [lerp(1.5, 0.5, u), lerp(1.8, 2.4, u), lerp(-30, -28, u)]); addShake(c, t, 0.12, 3);
    return LOOK({ gfx: (t > tp && t < ts - 0.15 ? TAG(c, W, H, pg.mid.clone().add(V(0, 1.2, 0)), 'GERMAN PANTHER', 40, -200, '#ff6a4a', tp) : '') + (t > ts ? BIG(H, '2 SHERMANS HIT', t - ts, '#ffd84a') : '') });
  } };
}
// 2 the new Pershing rolls into the square; gunner Smoyer, 21
function c_pershing({ makeStage, W, H }) {
  const w = duelSet(makeStage); const sc = w.scene; const T = tank(sc, 'pershing', PERS[0], PERS[1] + 8, Math.PI / 2 + 0.08); const c = cam(W > H ? 36 : 42); const d = D(2);
  const tp = WD('pershing@l3', 2, 0.25), tg = WD('smoyer@l3', 2, 0.7);
  return { scene: sc, camera: c, update(t) { TT = t; w.f1.set(t + 6); w.f2.set(t + 6); const k = easeOut(range(t, 0, d * 0.85)); T.position.z = lerp(PERS[1] + 9, PERS[1], k); T.position.y = Math.sin(t * 14) * 0.012 * (1 - k);
    const g = persGun(T); const u = easeInOut(range(t, 0, d)); place(c, [lerp(9.5, 8.6, u), lerp(1.6, 1.9, u), lerp(PERS[1] + 4, PERS[1] - 1, u)], [g.mid.x - 0.3, 1.8, g.mid.z + 0.5]); addShake(c, t, 0.15, 4);
    return LOOK({ gfx: (t > tp ? TAG(c, W, H, g.mid.clone().add(V(0, 1.3, 0)), 'M26 PERSHING', -40, -220, '#ffd400', tp) : '') + (t > tg ? BIG(H, 'GUNNER, AGE 21', t - tg, '#ffd84a') : '') });
  } };
}
// 3 he fires first: three hits, the Panther burns
function c_fire({ makeStage, W, H }) {
  const w = duelSet(makeStage); const sc = w.scene; const T = tank(sc, 'pershing', PERS[0], PERS[1], Math.PI / 2 + 0.08); const c = cam(W > H ? 34 : 40); const d = D(3);
  const g = persGun(T), pg = pantherGun(w.P); const t1 = Math.max(0.15, WD('first@l4', 3, 0.15) - 0.1), t3 = WD('three@l4', 3, 0.45), tb = WD('burned@l4', 3, 0.85);
  const shots = [t1, (t1 + t3) / 2, t3]; const hitP = [V(0, 0.1, 0.4), V(0, 0.5, -0.3), V(0, -0.2, 0)].map(o => pg.hull.clone().add(o));
  const mf = shots.map(() => muzzle(sc, g.tip, pg.hull.clone().sub(g.tip).normalize(), 1.3)), tr = shots.map((s, i) => tracer(sc, g.tip, hitP[i], 0xffd080, 9)), sp = shots.map((s, i) => sparkBurst(sc, hitP[i], V(1, 0.7, 0.2), { n: 70, len: 2.0, seed: 5 + i }));
  const pf = fire(sc, pg.mid.clone().add(V(0, 0.6, 0)), 1.3, 11);
  return { scene: sc, camera: c, update(t) { TT = t; w.f1.set(t + 9); w.f2.set(t + 9);
    shots.forEach((s, i) => { mf[i].set(t > s ? Math.exp(-(t - s) * 10) : 0); tr[i].set(range(t, s, s + 0.3)); sp[i].set(t - s - 0.3); }); pf.set(t, ss(range(t, tb - 0.4, tb + 0.4)));
    const u = easeInOut(range(t, 0, d)); const p = pg.mid; place(c, [p.x + lerp(-8, -7, u), lerp(2.4, 2.6, u), p.z + lerp(9, 8, u)], [p.x + 1, 1.8, p.z]); const lt = shots.filter(s => t > s + 0.3).pop();
    addShake(c, t, 0.12 + (lt != null && t < lt + 0.6 ? 1.2 * Math.exp(-(t - lt - 0.3) * 6) : 0), 5);
    const n = shots.filter(s => t > s + 0.3).length; return LOOK({ gfx: n ? BIG(H, `${n} HIT${n > 1 ? 'S' : ''}`, t - shots[n - 1] - 0.3, '#ffd84a') : '' });
  } };
}
const ss = x => { x = clamp(x); return x * x * (3 - 2 * x); };
// 4 an Army cameraman films it: newsreel look over the burning Panther
function c_film({ makeStage, W, H }) {
  const w = duelSet(makeStage, { pantherBurnt: 1 }); const sc = w.scene; const pg = pantherGun(w.P); const pf = fire(sc, pg.mid.clone().add(V(0, 0.6, 0)), 1.3, 11); const c = cam(W > H ? 30 : 36); const d = D(4);
  const tw = WD('world@l5', 4, 0.8);
  return { scene: sc, camera: c, update(t) { TT = t; w.f1.set(t + 12); w.f2.set(t + 12); pf.set(t + 3); const u = easeInOut(range(t, 0, d));
    place(c, [lerp(-6.5, -6.0, u), lerp(1.9, 2.0, u), lerp(-21, -22.5, u)], [pg.mid.x, lerp(2.4, 3.0, u), pg.mid.z]); addShake(c, t, 0.35, 6);
    return LOOK({ gfx: SEPIA(W, H, t) + (t > tw ? `<div style="position:absolute;left:0;right:0;top:${H * 0.62}px;text-align:center;font:900 46px/1 Lab;color:#fff;-webkit-text-stroke:5px #000;paint-order:stroke fill">SEEN AROUND THE WORLD</div>` : '') });
  } };
}
// 5 2013: the same street, rebuilt and peaceful; an old man walks toward the cathedral
const MEET = [0.5, -24];
function c_back({ makeStage, W, H }) {
  const w = city(makeStage, { year: 2013, az: 2.4 }); const sc = w.scene; const c = cam(W > H ? 38 : 44); const d = D(5);
  const A = oldMan(makeReal({ who: 'real_grandpa', height: 1.7, idle: [0.4, 0.2], iris: 0x5a6a7a })); sc.add(A.root);
  const Bm = oldMan(makeReal({ who: 'real_dad', height: 1.74, idle: [0.4, 0.2], iris: 0x5a6a7a }), '#3a3a30'); sc.add(Bm.root); Bm.root.position.set(MEET[0] + 1.6, 0, MEET[1] - 1.2); Bm.root.rotation.y = -0.4;
  const tm = WD('met@l6', 5, 0.6);
  return { scene: sc, camera: c, update(t) { TT = t; const k = range(t, 0, d); A.root.position.set(MEET[0] - 0.6, 0, lerp(MEET[1] + 8, MEET[1] + 1.0, k)); A.root.rotation.y = Math.PI; A.tick(t); A.useClip('walk_in', 0.3 + (t * 0.7) % 3.5, 0.7); Bm.tick(t); Bm.useClip('talk', t, 0.6);
    face(A, t, { smile: 0.1, brow: 0.3 }, 3); face(Bm, t, { smile: 0.15, brow: 0.3 }, 5);
    const u = easeInOut(k); const ap = A.root.position; const bp = Bm.root.position; place(c, [ap.x + lerp(-1.9, -1.6, u), lerp(1.8, 1.7, u), ap.z + lerp(3.6, 3.0, u)], [lerp(ap.x, bp.x - 0.4, 0.55), lerp(2.6, 1.5, u), bp.z]);
    return LOOK({ gfx: (t < 2.6 ? BIG(H, '68 YEARS LATER', t, '#ffd84a') : '') + (t > tm ? TAG(c, W, H, Bm.headPos().add(V(0, 0.35, 0)), 'GERMAN TANK MAN', 40, -200, '#ffd400', tm) : '') });
  } };
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
// 6 they shake hands in front of the cathedral; FRIENDS; slow pull back and hold
function c_friends({ makeStage, W, H }) {
  const w = city(makeStage, { year: 2013, az: 2.4 }); const sc = w.scene; const c = cam(W > H ? 38 : 44); const d = D(6);
  const A = oldMan(makeReal({ who: 'real_grandpa', height: 1.7, idle: [0.4, 0.2], iris: 0x5a6a7a })); sc.add(A.root); A.root.position.set(MEET[0] - 0.42, 0, MEET[1]); A.root.rotation.y = Math.PI / 2;
  const Bm = oldMan(makeReal({ who: 'real_dad', height: 1.74, idle: [0.4, 0.2], iris: 0x5a6a7a }), '#3a3a30'); sc.add(Bm.root); Bm.root.position.set(MEET[0] + 0.42, 0, MEET[1]); Bm.root.rotation.y = -Math.PI / 2;
  const tf = WD('friends@l7', 6, 0.75);
  return { scene: sc, camera: c, update(t) { TT = t; A.tick(t); Bm.tick(t); A.useClip('talk', t, 0.6); Bm.useClip('talk', t + 1.3, 0.6); face(A, t, { smile: t > tf ? 0.5 : 0.2, brow: 0.3, look: [0.3, 0] }, 3); face(Bm, t, { smile: t > tf ? 0.5 : 0.2, brow: 0.3, look: [-0.3, 0] }, 5);
    const sh = 0.02 * Math.sin(t * 7) * (t > 0.6 ? 1 : 0); const hp = V(MEET[0], 1.02 + sh, MEET[1] + 0.06); A.root.updateMatrixWorld(true); Bm.root.updateMatrixWorld(true); A.reach('r', hp.clone().add(V(-0.03, 0, 0))); Bm.reach('r', hp.clone().add(V(0.03, 0, -0.04)));
    const u = easeOut(range(t, 0, d)); place(c, [MEET[0] + lerp(0.3, 0.2, u), lerp(1.5, 2.1, u), MEET[1] + lerp(2.2, 5.2, u)], [MEET[0], lerp(1.4, 3.6, u), MEET[1] - lerp(1, 12, u)]);
    return LOOK({ gfx: t > tf ? BIG(H, 'NOW FRIENDS', t - tf, '#ffd84a') : '' });
  } };
}
const BUILD = [c_hook, c_panther, c_pershing, c_fire, c_film, c_back, c_friends];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
