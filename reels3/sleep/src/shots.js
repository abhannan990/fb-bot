// "Sleep": Normandy 1944 tank crews slept under their tanks for cover from shellfire, the rain came, the ground went soft and the steel sank
// (Max Hastings, Overlord) - Military Short (22 Dec 2026, real look, summer field at night / rain / grey morning).
// Models: M4 Sherman by barking_dogo (Sketchfab CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed as GIs; Poly Haven CC0 ground/sky/shrubs.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'wooden_military_crate', 'metal_jerrycan_green', 'tire_pump'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['sherman2']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { sleep: (await HAS('sl_sleep')) ? K('sl_sleep') : Q('q_Death01'), crawl: (await HAS('sl_crawl')) ? K('sl_crawl') : Q('q_Crouch_Fwd_Loop'), kneel: (await HAS('sl_kneel')) ? K('sl_kneel') : K('kn_look'), tarp: (await HAS('sl_tarp')) ? K('sl_tarp') : Q('q_Interact'), look: K('kn_look'), idle: Q('q_Idle_Loop'), walk: Q('q_Walk_Loop') });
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

// ---------- helpers for this story ----------
const belly = (T, b) => { const h = surf(T, V(mid(b), -0.5, 0), V(0, 1, 0)); return h ? h.y : 0.45; };   // hull underside height (local)
// rain: falling streaks in a box around a centre; .set(t, k) k = 0..1 density
function rain(sc, at, { n = 5000, r = 14, h = 9, len = 0.45, seed = 3 } = {}) {
  const rn = RN(seed); const P = new Float32Array(n * 6), O = []; for (let i = 0; i < n; i++) O.push([at.x + (rn() - 0.5) * 2 * r, at.z + (rn() - 0.5) * 2 * r, rn() * h, rn()]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  const m = new THREE.LineBasicMaterial({ color: 0xcfd8e4, transparent: true, opacity: 0.5, depthWrite: false }); const L = new THREE.LineSegments(g, m); L.frustumCulled = false; sc.add(L);
  return { L, set(t, k = 1) { L.visible = k > 0.01; m.opacity = 0.5 * k; const cnt = Math.floor(n * k); for (let i = 0; i < n; i++) { const [x, z, y0, q] = O[i]; let y = at.y + h - ((y0 + t * 9.5) % h); if (i >= cnt) y = -99;
      P.set([x + 0.04, y + len, z, x, y, z], i * 6); } g.attributes.position.needsUpdate = true; } };
}
// splashes: little rings popping on the ground
function splashes(sc, at, { n = 120, r = 9, seed = 5 } = {}) { const rn = RN(seed); const S = [];
  const mt = new THREE.MeshBasicMaterial({ color: 0xdde6f0, transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide });
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.RingGeometry(0.03, 0.05, 16), mt.clone()); m.rotation.x = -Math.PI / 2; m.userData = { x: at.x + (rn() - 0.5) * 2 * r, z: at.z + (rn() - 0.5) * 2 * r, o: rn() }; sc.add(m); S.push(m); }
  return { set(t, y, k = 1) { S.forEach(m => { const a = (t * 1.6 + m.userData.o) % 1; m.position.set(m.userData.x, y + 0.02, m.userData.z); m.scale.setScalar(1 + a * 4); m.material.opacity = k * 0.55 * (1 - a); m.visible = k > 0.01; }); } };
}
// mud: dark glossy ground spreading under and around the tank (k = wetness), plus standing puddles
function mud(sc, at, y, { r = 9, seed = 6 } = {}) { const g = new THREE.Group(); sc.add(g); const rn = RN(seed);
  const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { const px = rn() * 512, py = rn() * 512, rr = 20 + rn() * 70; const gr = x.createRadialGradient(px, py, 0, px, py, rr); gr.addColorStop(0, 'rgba(255,255,255,.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 512, 512); }
  const rad = x.createRadialGradient(256, 256, 120, 256, 256, 256); rad.addColorStop(0, 'rgba(0,0,0,0)'); rad.addColorStop(1, 'rgba(0,0,0,1)'); x.globalCompositeOperation = 'destination-out'; x.fillStyle = rad; x.fillRect(0, 0, 512, 512);
  const am = new THREE.CanvasTexture(cv);
  const m = new THREE.MeshStandardMaterial({ color: 0x1f170e, roughness: 0.55, metalness: 0.0, transparent: true, alphaMap: am, opacity: 0, depthWrite: false, envMapIntensity: 0.15 });
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 64), m); disc.rotation.x = -Math.PI / 2; disc.position.set(at.x, y + 0.012, at.z); disc.receiveShadow = true; disc.userData.noClip = true; g.add(disc);
  const pm = new THREE.MeshStandardMaterial({ color: 0x1e1a12, roughness: 0.18, metalness: 0.0, transparent: true, opacity: 0, depthWrite: false, envMapIntensity: 0.3 });
  const pud = []; for (let i = 0; i < 14; i++) { const a = rn() * 6.28, d = 3 + rn() * (r - 4); const p = new THREE.Mesh(new THREE.CircleGeometry(0.25 + rn() * 0.45, 32), pm); p.rotation.x = -Math.PI / 2; p.scale.set(1, 0.5 + rn() * 0.6, 1); p.position.set(at.x + Math.cos(a) * d, y + 0.02, at.z + Math.sin(a) * d); p.userData.noClip = true; g.add(p); pud.push(p); }
  return { g, set(k) { m.opacity = 0.92 * k; pm.opacity = 0; } };
}
// track ruts / mud ridge pushed up around a sunken track (dark lumps along both sides)
function ridge(sc, T, b, y) { const g = new THREE.Group(); sc.add(g); const rn = RN(9); const mt = new THREE.MeshStandardMaterial({ color: 0x241c12, roughness: 0.6, metalness: 0.0, envMapIntensity: 0.4 });
  for (const sz of [b.max.z + 0.05, b.min.z - 0.05]) for (let x = b.min.x - 0.2; x < b.max.x + 0.2; x += 0.32) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.22 + rn() * 0.1, 10, 6), mt); s.scale.set(1.2, 0.35, 0.8); s.position.copy(T.localToWorld(V(x, 0, sz))).setY(y); s.userData.noClip = true; g.add(s); }
  return { g, set(k) { g.visible = k > 0.01; g.scale.y = k; g.position.y = y * (1 - k); } };
}
// hurricane lantern: warm glow + point light (the only light under the tank at night)
function lantern(sc, at) { const g = new THREE.Group(); g.position.copy(at); sc.add(g);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.16, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffb050).multiplyScalar(1.4), toneMapped: false })); glass.position.y = 0.12; g.add(glass);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.08, 0.06, 16), new THREE.MeshStandardMaterial({ color: 0x2a2a24, metalness: 0.6, roughness: 0.5 })); cap.position.y = 0.23; g.add(cap);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.05, 16), cap.material); base.position.y = 0.03; g.add(base);
  const L = new THREE.PointLight(0xffa850, 6, 7, 1.6); L.position.y = 0.2; g.add(L); g.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
  return { g, set(t, k = 1) { L.intensity = k * 4 * (0.9 + 0.1 * Math.sin(t * 13) * Math.sin(t * 7.3)); } };
}
// canvas sheet stretched from the hull side down to two poles: the crew's tent beside the tank
function tarp(sc, T, b, side = 1) { const g = new THREE.Group(); sc.add(g); const top = T.localToWorld(V(0, 0, 0));
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d'); x.fillStyle = '#625d3e'; x.fillRect(0, 0, 256, 256); x.fillStyle = 'rgba(30,28,16,.35)'; for (let k = 0; k < 4; k++) x.fillRect(k * 64, 0, 3, 256); const rn = RN(4);
  for (let i = 0; i < 3000; i++) { x.fillStyle = `rgba(${rn() < 0.5 ? '40,38,22' : '150,145,110'},${0.08 + rn() * 0.08})`; x.fillRect(rn() * 256, rn() * 256, 2, 1 + rn() * 3); }
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(3, 2);
  const L = b.max.x - b.min.x - 0.6, geo = new THREE.PlaneGeometry(L, 2.0, 96, 16); const P = geo.attributes.position;
  for (let i = 0; i < P.count; i++) { const u = P.getX(i) / L + 0.5, v = P.getY(i) / 2.0 + 0.5; const sag = Math.sin(Math.PI * u) * Math.sin(Math.PI * v) * 0.16 + 0.035 * Math.sin(u * 23) * Math.sin(Math.PI * v) + 0.02 * Math.sin(u * 61 + v * 4); P.setXYZ(i, P.getX(i), lerp(1.45, 0.8, v) - sag, v * 1.9 * side); }
  { const ix = geo.index.array; for (let i = 0; i < ix.length; i += 3) { const q = ix[i]; ix[i] = ix[i + 2]; ix[i + 2] = q; } }   // top face up (depth/AO passes draw front faces only)
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tx, roughness: 0.95, side: THREE.DoubleSide })); m.castShadow = true; m.receiveShadow = false; m.userData.noClip = true;
  m.position.copy(T.localToWorld(V(mid(b), 0, side * (b.max.z + 0.02)))); m.rotation.y = T.rotation.y; g.add(m);
  const pm = new THREE.MeshStandardMaterial({ color: 0x4a3c28, roughness: 0.8 });
  for (const s of [-1, 1]) { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.9, 8), pm); pole.position.copy(T.localToWorld(V(mid(b) + s * (L / 2 - 0.1), 0.45, side * (b.max.z + 1.9)))); pole.castShadow = true; pole.userData.noClip = true; g.add(pole); }
  return g;
}
// a crewman lying asleep (tanker: soft cap instead of the steel helmet)
const crew = (sc, o = {}) => gi(sc, { cap: true, ...o });
const sleeper = (p, t, x, y, z, face, ph = 0) => { p.root.position.set(x, y, z); p.pose('sleep', t * 0.6, { from: 0.4 + ph, face, smooth: 0.15, inPlace: true }); };
// distant shell bursts beyond the hedgerow: flash + light + smoke
function shells(sc, list) { const B = list.map(([x, z, s], i) => boom(sc, V(x, 0, z), s || 2.2, 7 + i)); return { set(t) { B.forEach((b, i) => b.set(t - list[i][3])); } }; }

const ROT = 0.3;
// camera behind the tank (rear = -x local), low, looking in between the tracks
const rearCam = (c, T, b, y0, back, h, lookU = 0.1, side = 0.25, lookY = 0.18) => { const f = T.localToWorld(V(b.min.x - back, 0, side)); const l = under(T, b, lookU, 0); place(c, [f.x, y0 + h, f.z], [l.x, y0 + lookY, l.z]); };   // tank heading in every shot (same parking spot: continuity)
function setTank(makeStage, o = {}) { const w = field(makeStage, { az: 2.2, tanks: [[0, 0, ROT]], ...o }); const T = w.TS[0], b = w.TB[0]; const y0 = w.hAt(0, 0); const by = belly(T, b); return { w, T, b, y0, by }; }
// world point under the hull: u along the hull (-1..1), s across (-1..1)
const under = (T, b, u, s, y = 0) => T.localToWorld(V(mid(b) + u * (b.max.x - b.min.x) * 0.36, y, s * (b.max.z - b.min.z) * 0.22));

// 0 hook (night): low at the side of the hull, the camera creeps toward the gap under the tank; two men asleep beneath it; a shell bursts beyond the hedge
function s_hook({ makeStage, W, H }) {
  const { w, T, b, y0, by } = setTank(makeStage, { night: 1, fog: 0.014 }); const c = cam(W > H ? 40 : 46); const d = D(0);
  const m1 = crew(w.scene), m2 = crew(w.scene, { h: -0.03 }); const sh = shells(w.scene, [[34, -6, 3.0, 0.15], [26, -14, 2.6, WD('every@l1', 0, 0.35) + 0.5], [44, -24, 2.4, WD('every@l1', 0, 0.35) + 2.6]]); const lp = lantern(w.scene, T.localToWorld(V(b.min.x + 0.35, 0, -0.95)).setY(y0));
  return { scene: w.scene, camera: c, update(t) { TT = t; sh.set(t); lp.set(t);
    const a1 = under(T, b, -0.62, 0.55), a2 = under(T, b, -0.48, -0.55); sleeper(m1, t, a1.x, y0, a1.z, ROT + Math.PI / 2); sleeper(m2, t, a2.x, y0, a2.z, ROT + Math.PI / 2, 0.8);
    const C0 = WD('every@l1', 0, 0.35);
    if (t < C0) { const u = easeOut(range(t, 0, C0)); rearCam(c, T, b, y0, lerp(3.6, 2.2, u), lerp(0.55, 0.28, u), -0.4, 0.15, lerp(0.35, 0.18, u)); }
    else { const u = easeInOut(range(t, C0, d)); const f = T.localToWorld(V(b.min.x - lerp(6.5, 5.8, u), 0, b.max.z + lerp(4.2, 3.8, u))); const l = T.localToWorld(V(mid(b) + 2.5, 0, 0)); place(c, [f.x, y0 + lerp(1.3, 1.1, u), f.z], [l.x, y0 + 1.5, l.z]); }
    addShake(c, t, 0.25 + [0.15, C0 + 0.5, C0 + 2.6].reduce((a, t0) => a + (t > t0 && t < t0 + 0.9 ? 1.5 * Math.exp(-(t - t0) * 4) : 0), 0), 1);
    return NIGHT({ gfx: HOOK(W, H, t, 'THEY SLEPT<br>UNDER THIS') });
  } };
}
// 1 (night): a third man crawls in under the hull beside the other two; 30 TONS OF STEEL on the hull above them
function s_crawl({ makeStage, W, H }) {
  const { w, T, b, y0 } = setTank(makeStage, { night: 1, fog: 0.014 }); const c = cam(W > H ? 40 : 46); const d = D(1);
  const m1 = crew(w.scene), m2 = crew(w.scene, { h: -0.03 }), m3 = crew(w.scene, { h: 0.02 }); const sh = shells(w.scene, [[24, -30, 2.4, 1.0]]); const lp = lantern(w.scene, T.localToWorld(V(b.min.x + 0.35, 0, -0.95)).setY(y0));
  const t30 = WD('thirty@l2', 1, 0.6), tr = WD('roof@l2', 1, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; sh.set(t); lp.set(t);
    const a1 = under(T, b, -0.62, 0.55), a2 = under(T, b, -0.48, -0.55); sleeper(m1, t, a1.x, y0, a1.z, ROT + Math.PI / 2); sleeper(m2, t, a2.x, y0, a2.z, ROT + Math.PI / 2, 0.8);
    const s3 = T.localToWorld(V(b.min.x - 1.6, 0, 0.05)); m3.root.position.set(s3.x, y0, s3.z); m3.pose('crawl', t, { from: 0, face: ROT + Math.PI / 2 });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(b.min.x - lerp(5.2, 4.6, u), 0, b.max.z + lerp(3.6, 3.2, u))); const l = T.localToWorld(V(b.min.x + 0.8, 0, 0));
    place(c, [f.x, y0 + lerp(1.6, 1.4, u), f.z], [l.x, y0 + 0.6, l.z]); addShake(c, t, 0.25, 2);
    return NIGHT({ gfx: (t > t30 ? TAG(c, W, H, T.localToWorld(V(b.min.x + 1.3, 1.8, 0)), '30 TONS OF STEEL', 40, -240, '#ffd400', t30) : '') + (t > tr ? BIG(H, 'A ROOF', t - tr, '#ffffff') : '') });
  } };
}
// 2 (night, rain): wide - the rain comes, hard, onto the tank and the hedgerow
function s_rain({ makeStage, W, H }) {
  const { w, T, b, y0 } = setTank(makeStage, { night: 1, fog: 0.03 }); const c = cam(W > H ? 40 : 46); const d = D(2);
  const m1 = crew(w.scene), m2 = crew(w.scene, { h: -0.03 }), m3 = crew(w.scene, { h: 0.02 }); const lp = lantern(w.scene, T.localToWorld(V(b.min.x + 0.35, 0, -0.95)).setY(y0));
  const R = rain(w.scene, V(0, y0, 2)), SP = splashes(w.scene, V(0, 0, 3)), M = mud(w.scene, V(0, 0, 0), y0); const tr = WD('rain@l3', 2, 0.3);
  return { scene: w.scene, camera: c, update(t) { TT = t; lp.set(t); const k = easeOut(range(t, tr - 0.3, tr + 0.6)); R.set(t, k); M.set(0.25 * k);
    const a1 = under(T, b, -0.62, 0.55), a2 = under(T, b, -0.48, -0.55), a3 = under(T, b, -0.2, 0.0); sleeper(m1, t, a1.x, y0, a1.z, ROT + Math.PI / 2); sleeper(m2, t, a2.x, y0, a2.z, ROT + Math.PI / 2, 0.8); sleeper(m3, t, a3.x, y0, a3.z, ROT + Math.PI / 2, 1.5);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-7.5, -7.0, u), y0 + lerp(2.4, 2.2, u), lerp(9.5, 8.8, u)], [0.3, y0 + 0.9, 0]); addShake(c, t, 0.2, 3);
    return NIGHT({ exposure: 1.5, gfx: t > tr ? BIG(H, 'THEN RAIN', t - tr, '#9fd8ff') : '' });
  } };
}
// 3 (night, rain): low and close at the track - the ground under the tank turns to mud, puddles spread
function s_mud({ makeStage, W, H }) {
  const { w, T, b, y0 } = setTank(makeStage, { night: 1, fog: 0.03 }); const c = cam(W > H ? 40 : 46); const d = D(3);
  const m1 = crew(w.scene), m3 = crew(w.scene, { h: 0.02 }); const lp = lantern(w.scene, T.localToWorld(V(b.min.x + 0.35, 0, -0.95)).setY(y0));
  const R = rain(w.scene, V(0, y0, 2), { r: 9 }), SP = splashes(w.scene, V(0, 0, 3)), M = mud(w.scene, V(0, 0, 0), y0); const tm = WD('mud@l4', 3, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; lp.set(t); R.set(t, 1); M.set(lerp(0.3, 1, easeInOut(range(t, 0, d))));
    const a1 = under(T, b, -0.62, 0.55), a3 = under(T, b, -0.2, 0.0); sleeper(m1, t, a1.x, y0 + 0.012, a1.z, ROT + Math.PI / 2); sleeper(m3, t, a3.x, y0 + 0.012, a3.z, ROT + Math.PI / 2, 1.5);
    const u = easeInOut(range(t, 0, d)); rearCam(c, T, b, y0, lerp(2.8, 2.3, u), lerp(0.7, 0.45, u), -0.4, 0.7, 0.05); addShake(c, t, 0.2, 4);
    return NIGHT({ exposure: 1.5, gfx: t > tm ? TAG(c, W, H, T.localToWorld(V(b.min.x - 0.8, 0.02, 0.9)), 'MUD', 60, -300, '#ffd400', tm) : '' });
  } };
}
// 4 (night, rain): eye level with the sleepers - the hull above them slowly settles; the gap label turns red
function s_sink({ makeStage, W, H }) {
  const { w, T, b, y0, by } = setTank(makeStage, { night: 1, fog: 0.03 }); const c = cam(W > H ? 40 : 46); const d = D(4);
  const m1 = crew(w.scene), m3 = crew(w.scene, { h: 0.02 }); const lp = lantern(w.scene, T.localToWorld(V(b.min.x + 0.35, 0, -0.95)).setY(y0));
  const R = rain(w.scene, V(0, y0, 2), { r: 9 }), M = mud(w.scene, V(0, 0, 0), y0); M.set(1); const RG = ridge(w.scene, T, b, y0); const ts = WD('sank@l5', 4, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; lp.set(t); R.set(t, 1); const s = 0.16 * easeInOut(range(t, 0.2, d)); T.position.y = y0 - s; RG.set(clamp(s / 0.16) * 0.9 + 0.1);
    const a1 = under(T, b, -0.62, 0.55), a3 = under(T, b, -0.2, 0.0); sleeper(m1, t, a1.x, y0 + 0.012, a1.z, ROT + Math.PI / 2); sleeper(m3, t, a3.x, y0 + 0.012, a3.z, ROT + Math.PI / 2, 1.5);
    const u = easeInOut(range(t, 0, d)); rearCam(c, T, b, y0, lerp(1.8, 1.4, u), 0.22, -0.4, 0.1, 0.16); addShake(c, t, 0.15, 5);
    const red = t > ts; const gapP = T.localToWorld(V(b.min.x + 0.9, by, 0.0));
    return NIGHT({ exposure: 1.55, gfx: TAG(c, W, H, gapP, red ? 'SINKING' : '43 CM OF SPACE', 40, -300, red ? '#ff5a3a' : '#ffd400', 0.3) });
  } };
}
// 5 (grey morning): the tank sits deep in the mud, two crewmen kneel beside it; one takes off his cap
function s_morning({ makeStage, W, H }) {
  const { w, T, b, y0 } = setTank(makeStage, { fog: 0.018 }); const c = cam(W > H ? 40 : 46); const d = D(5);
  w.key.intensity = 0.8; w.key.color.set(0xe8e2d2); w.scene.fog.color.set(0xb4b8ac); w.scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.intensity = 0.6; h.color.set(0xd6d8cc); h.groundColor.set(0x5a5a40); });
  const M = mud(w.scene, V(0, 0, 0), y0); M.set(1); const RG = ridge(w.scene, T, b, y0); RG.set(1); T.position.y = y0 - 0.2; T.rotation.z = 0.015;
  const k1 = crew(w.scene), k2 = crew(w.scene, { h: -0.02 }); const p1 = T.localToWorld(V(mid(b) - 0.4, 0, b.max.z + 1.1)), p2 = T.localToWorld(V(mid(b) + 0.8, 0, b.max.z + 1.4));
  const R = rain(w.scene, V(0, y0, 2), { r: 9, n: 1500 }); const tf = WD('found@l6', 5, 0.35);
  return { scene: w.scene, camera: c, update(t) { TT = t; R.set(t, 0.4); k1.root.position.set(p1.x, y0, p1.z); k1.pose('kneel', t, { from: 0.6, face: ROT + Math.PI }); k2.root.position.set(p2.x, y0, p2.z); k2.pose('look', t, { from: 0.2, face: ROT + Math.PI + 0.3 });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(mid(b) + lerp(3.6, 3.0, u), 0, b.max.z + lerp(7.2, 6.4, u)));
    place(c, [f.x, y0 + lerp(1.7, 1.5, u), f.z], [T.localToWorld(V(mid(b) + 0.2, 0, b.max.z)).x, y0 + 0.6, T.localToWorld(V(mid(b) + 0.2, 0, b.max.z)).z]);
    return LOOK({ exposure: 1.1, gfx: t > tf ? TAG(c, W, H, T.localToWorld(V(b.max.x - 0.6, 0.0, b.max.z + 0.05)), 'SANK IN THE NIGHT', -40, -380, '#ff5a3a', tf) : '' });
  } };
}
// 6 (dusk, dry): canvas sheet stretched from the hull, three men asleep BESIDE the tank; the camera rises and pulls back; hold
function s_end({ makeStage, W, H }) {
  const { w, T, b, y0 } = setTank(makeStage, { az: 2.2, fog: 0.008 }); const c = cam(W > H ? 40 : 46); const d = D(6);
  w.key.intensity = 1.4; w.key.color.set(0xffc890); w.key.position.set(-8, 3, 6);
  tarp(w.scene, T, b, 1); const ms = [crew(w.scene), crew(w.scene, { h: -0.03 }), crew(w.scene, { h: 0.02 })]; const lp = lantern(w.scene, T.localToWorld(V(mid(b) + 2.6, 0, b.max.z + 2.9)).setY(y0));
  const tb = WD('beside@l7', 6, 0.35);
  return { scene: w.scene, camera: c, update(t) { TT = t; lp.set(t);
    ms.forEach((m, i) => { const p = T.localToWorld(V(mid(b) - 1.3 + i * 1.2, 0, b.max.z + 0.05 + (i % 2) * 0.1)); sleeper(m, t, p.x, y0, p.z, ROT, i * 0.7); });
    const u = easeInOut(range(t, 0, d)); const f = T.localToWorld(V(mid(b) + lerp(0.8, 2.6, u), 0, b.max.z + lerp(3.4, 8.5, u))); const l = T.localToWorld(V(mid(b), 0, b.max.z + lerp(0.8, 1.2, u)));
    place(c, [f.x, y0 + lerp(0.5, 4.2, u), f.z], [l.x, y0 + lerp(0.25, 0.4, u), l.z]);
    return LOOK({ exposure: 1.0, gfx: t > tb ? BIG(H, 'BESIDE, NOT UNDER', t - tb, '#ffd84a') : '' });
  } };
}
const BUILD = [s_hook, s_crawl, s_rain, s_mud, s_sink, s_morning, s_end];
const CUTS = [[WD('every@l1', 0, 0.35)], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
