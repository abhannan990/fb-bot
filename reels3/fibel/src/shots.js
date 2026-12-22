// "Fibel": the Tiger's crew manual was a comic with rhymes; Guderian approved the Panther one in rhyme - Military Short (22 Dec 2026, real look + drawn comic pages).
// Facts: see witness/fibel/make.py. All comic pages are drawn here in SVG (no original Tigerfibel artwork reproduced).
// Models: Tiger I (tiger/assets/tiger1_miron.glb, CC BY, credits there), Panther (panther_v, CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY); Poly Haven CC0.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'wooden_military_crate', 'metal_jerrycan_green'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['tiger', 'panther']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { read: (await HAS('fb_read')) ? K('fb_read') : Q('q_Sitting_Talking_Loop'), laugh: K('tk_laugh'), idle: Q('q_Idle_Loop'), point: K('fb_point'), crouch: Q('q_Crouch_Idle_Loop') });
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
  const TS = tanks.map(([x, z, ry, ty]) => { const T = model(ty || 'tiger'); T.position.set(x, hAt(x, z), z); T.rotation.y = ry || 0; sc.add(T); return T; });
  const put = (n, s, x, z, ry = 0) => { const p = prop(n, s); p.position.set(x, hAt(x, z), z); p.rotation.y = ry; sc.add(p); return p; };
  return { scene: sc, TS, TB: TS.map(tbox), put, hAt, key };
}
const LOOK = (o = {}) => ({ exposure: 1.15, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const NIGHT = (o = {}) => ({ exposure: 1.35, bloom: 0.6, ao: !globalThis.NOAO, film: 1, night: 0.75, ...o });
// German tank crewman (own uniform + helmet off: soft look), sits on a plain wooden ammo box
const crew = (sc, o = {}) => makePro(sc, { who: 'pzgren', height: 1.78, helmet: 'own', ...o });
function box(sc, at, ry = 0) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.42, 0.45), new THREE.MeshStandardMaterial({ color: 0x6a5238, roughness: 0.85 })); m.position.copy(at).add(V(0, 0.21, 0)); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; m.userData.noClip = true; sc.add(m); return m; }

// ================= drawn comic pages (our own art, SVG) =================
const INK = '#1b1712', PAPER = '#efe4c8';
const tigerToon = (x, y, s, col = '#8a8a6a') => `<g transform="translate(${x},${y}) scale(${s})" stroke="${INK}" stroke-width="5" stroke-linejoin="round">
  <path d="M-150,20 L-140,-30 L130,-30 L160,20 Z" fill="${col}"/><rect x="-70" y="-75" width="120" height="48" rx="10" fill="${col}"/><rect x="48" y="-62" width="150" height="14" rx="6" fill="${col}"/>
  <rect x="-165" y="18" width="335" height="46" rx="23" fill="#4a4636"/>${[-130, -85, -40, 5, 50, 95, 135].map(cx => `<circle cx="${cx}" cy="41" r="17" fill="#8d8a70"/>`).join('')}
  <circle cx="-38" cy="-55" r="9" fill="#fff"/><circle cx="-36" cy="-55" r="4" fill="${INK}" stroke="none"/><circle cx="-8" cy="-55" r="9" fill="#fff"/><circle cx="-6" cy="-55" r="4" fill="${INK}" stroke="none"/><path d="M-36,-38 Q-22,-28 -8,-38" fill="none"/></g>`;
const pantherToon = (x, y, s) => `<g transform="translate(${x},${y}) scale(${s})" stroke="${INK}" stroke-width="5" stroke-linejoin="round">
  <path d="M-160,20 L-150,-25 L90,-25 L170,20 Z" fill="#b39a62"/><path d="M-80,-25 L-70,-70 L40,-70 L55,-25 Z" fill="#b39a62"/><rect x="50" y="-60" width="170" height="12" rx="6" fill="#b39a62"/>
  <rect x="-170" y="18" width="345" height="46" rx="23" fill="#4a4636"/>${[-140, -100, -60, -20, 20, 60, 100, 140].map(cx => `<circle cx="${cx}" cy="41" r="15" fill="#8d8a70"/>`).join('')}
  <circle cx="-30" cy="-50" r="9" fill="#fff"/><circle cx="-28" cy="-50" r="4" fill="${INK}" stroke="none"/><circle cx="0" cy="-50" r="9" fill="#fff"/><circle cx="2" cy="-50" r="4" fill="${INK}" stroke="none"/><path d="M-28,-36 Q-14,-30 0,-36" fill="none"/></g>`;
const dots = `<pattern id="ht" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="1.8" fill="#c9b78e"/></pattern>`;
// page kinds; k = 0..1 page-in, t = time inside the beat
function PAGE(W, H, kind, k, t, o = {}) { const pw = W * 0.8, ph = H * 0.3, L = (W - pw) / 2, T0 = H * (o.top ?? 0.25); const rot = (1 - eo(k)) * 75; let in_ = '';
  const tx = (x, y, s, txt, col = INK, a = 'middle', w = 900) => `<text x="${x}" y="${y}" font-family="Lab" font-weight="${w}" font-size="${s}" fill="${col}" text-anchor="${a}">${txt}</text>`;
  if (kind === 'cover' || kind === 'panther') { const nm = kind === 'cover' ? 'TIGER' : 'PANTHER';
    in_ = `<rect width="${pw}" height="${ph}" fill="url(#ht)"/>` + tx(pw / 2, 64, 40, `THE ${nm} PRIMER`) + tx(pw / 2, 94, 18, 'FOR TANK CREWS - READ IT, RHYME IT', '#7a2a1a', 'middle', 700)
      + (kind === 'cover' ? tigerToon(pw / 2, ph * 0.68 + Math.sin(t * 3) * 4, 1.0) : pantherToon(pw / 2, ph * 0.68 + Math.sin(t * 3) * 4, 0.95)); }
  else if (kind === 'dull') { let r = ''; for (let i = 0; i < 12; i++) r += `<rect x="40" y="${46 + i * 27}" width="${pw - 80 - ((i * 37) % 5) * 30}" height="12" rx="3" fill="#8a8a84"/>`;
    in_ = `<rect width="${pw}" height="${ph}" fill="#d8d6cf"/>` + tx(30, 30, 15, 'TECHNICAL INSTRUCTIONS  PART 4, SECTION 12', '#55554f', 'start', 700) + r; }
  else if (kind === 'rhyme') { in_ = `<rect width="${pw}" height="${ph}" fill="url(#ht)"/>` + tigerToon(pw * 0.5, ph * 0.33, 0.8, '#8a8a6a')
      + tx(pw / 2, ph * 0.68, 28, 'Check the oil before you roll,', INK, 'middle', 800) + (t > 1.0 ? tx(pw / 2, ph * 0.68 + 40, 28, 'a thirsty Tiger takes its toll!', '#7a2a1a', 'middle', 800) : ''); }
  else if (kind === 'three') { const P = ['DRIVE', 'AIM', 'CARE'], ic = [ // steering levers, crosshair, wrench
      `<path d="M-30,40 L-10,-30 M30,40 L10,-30" stroke="${INK}" stroke-width="10" stroke-linecap="round"/><circle cx="-10" cy="-34" r="12" fill="#7a2a1a"/><circle cx="10" cy="-34" r="12" fill="#7a2a1a"/>`,
      `<circle r="42" fill="none" stroke="${INK}" stroke-width="7"/><path d="M0,-58 V-14 M0,14 V58 M-58,0 H-14 M14,0 H58" stroke="${INK}" stroke-width="7"/><circle r="6" fill="#c0301e"/>`,
      `<path d="M-40,40 L18,-18" stroke="${INK}" stroke-width="16" stroke-linecap="round"/><circle cx="26" cy="-26" r="24" fill="none" stroke="${INK}" stroke-width="12"/>`];
    const pw3 = (pw - 80) / 3; in_ = `<rect width="${pw}" height="${ph}" fill="${PAPER}"/>` + P.map((p, i) => { const a = eo((t - 0.25 - i * 0.55) / 0.3); return `<g opacity="${a}" transform="translate(${30 + i * (pw3 + 10)},30)"><rect width="${pw3}" height="${ph - 60}" fill="url(#ht)" stroke="${INK}" stroke-width="5"/><g transform="translate(${pw3 / 2},${(ph - 60) * 0.42}) scale(${0.8 + 0.2 * a})">${ic[i]}</g>${tx(pw3 / 2, ph - 84, 28, p)}</g>`; }).join(''); }
  else if (kind === 'stamp') { const a = eo((t - (o.ts ?? 0.8)) / 0.18), sc = 1.8 - 0.8 * a;
    in_ = `<rect width="${pw}" height="${ph}" fill="${PAPER}"/>` + tx(pw / 2, 60, 34, 'THE PANTHER PRIMER') + tx(pw / 2, 96, 19, 'Inspector-General of Panzer Troops', '#55554f', 'middle', 700)
      + `<path d="M${pw * 0.2},${ph * 0.62} c40,-50 60,30 100,-10 s50,-40 80,10 s40,20 90,-20" fill="none" stroke="#1f3a7a" stroke-width="6" stroke-linecap="round" stroke-dasharray="600" stroke-dashoffset="${600 * (1 - eo((t - 0.2) / 0.8))}"/>`
      + tx(pw * 0.42, ph * 0.82, 24, 'Guderian', '#1f3a7a', 'middle', 700)
      + (a > 0 ? `<g transform="translate(${pw * 0.72},${ph * 0.62}) rotate(-14) scale(${sc})" opacity="${a * 0.9}"><rect x="-110" y="-36" width="220" height="72" rx="10" fill="none" stroke="#c0301e" stroke-width="8"/>${tx(0, 14, 40, 'APPROVED', '#c0301e')}</g>` : ''); }
  else if (kind === 'rhyme2') { const l1 = eo((t - (o.t1 ?? 0.2)) / 0.3), l2 = eo((t - (o.t2 ?? 1.6)) / 0.3);
    in_ = `<rect width="${pw}" height="${ph}" fill="${PAPER}"/>` + pantherToon(pw / 2, ph * 0.3, 0.65) + `<g opacity="${l1}">${tx(pw / 2, ph * 0.64, 27, 'The Panther primer is approved.')}</g><g opacity="${l2}" transform="translate(0,${(1 - l2) * 20})">${tx(pw / 2, ph * 0.64 + 44, 29, 'Who knows it not will be removed.', '#c0301e')}</g>`; }
  return `<div style="position:absolute;left:${L}px;top:${T0}px;width:${pw}px;height:${ph}px;perspective:1400px"><div style="width:100%;height:100%;transform:rotateY(${rot}deg) rotate(${-1.5 + Math.sin(t * 0.8) * 0.4}deg);transform-origin:left center;box-shadow:0 18px 40px rgba(0,0,0,.55);border-radius:6px;overflow:hidden;opacity:${Math.min(1, k * 3)}">`
    + `<svg width="${pw}" height="${ph}" viewBox="0 0 ${pw} ${ph}"><defs>${dots}</defs><rect width="${pw}" height="${ph}" fill="${PAPER}"/>${in_}<rect x="6" y="6" width="${pw - 12}" height="${ph - 12}" fill="none" stroke="${INK}" stroke-width="6"/></svg></div></div>`; }

// shared set: a Tiger parked by a hedgerow, a crewman on an ammo box beside it reading
function camp(makeStage, o = {}) { const w = field(makeStage, { az: o.az ?? 2.2, tanks: o.tanks || [[0, 0, 0.2, 'tiger']], ...o }); const T = w.TS[0], b = w.TB[0];
  const at = T.localToWorld(V(mid(b) - 0.6, 0, b.max.z + 1.4)); at.y = w.hAt(at.x, at.z); box(w.scene, at, 0.2); const p = crew(w.scene); p.root.position.copy(at);
  return { ...w, T, b, p, at }; }
const BK = []; function book(sc) { const g = new THREE.Group(); const cv = new THREE.MeshStandardMaterial({ color: 0x7a2a1a, roughness: 0.8 }), pg = new THREE.MeshStandardMaterial({ color: 0xefe4c8, roughness: 0.9 });
  const a = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.012, 0.24), cv), b = a.clone(), q = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.02, 0.23), pg); a.position.x = -0.09; b.position.x = 0.09; a.rotation.z = 0.25; b.rotation.z = -0.25; q.scale.x = 2.05; q.position.y = 0.012; g.add(a, b, q);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); sc.add(g); return g; }
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _h = new THREE.Vector3();
const sitPose = (p, t, clip = 'read', face = 0.3) => { p.pose(clip, t, { from: 0.2, face, loop: true }); if (!p.bk) p.bk = book(p.root.parent); const ok = clip === 'read' && p.B.LeftHand && p.B.RightHand; p.bk.visible = !!ok; if (!ok) return;
  p.B.LeftHand.getWorldPosition(_a); p.B.RightHand.getWorldPosition(_b); p.B.Head.getWorldPosition(_h); p.bk.position.copy(_a).add(_b).multiplyScalar(0.5); p.bk.lookAt(_h); p.bk.rotateX(-Math.PI / 2); };
// seated laugh = the laugh at the end of the fb_read clip, rocked back and forth (no standing up on the box)
const LAUGH = t => 4.5 + 0.6 * (1 - Math.cos(t * 2.2));
// 0 hook: the comic cover flips in over a Tiger in the field; the crewman reads on his box
function f_hook({ makeStage, W, H }) { const w = camp(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0);
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t); const u = easeOut(range(t, 0, d)); const a = w.at; place(c, [a.x + lerp(4.5, 3.2, u), lerp(2.6, 2.0, u), a.z + lerp(6.5, 5.2, u)], [a.x - 0.8 + 0.75, 2.3, a.z - 1.5 - 0.5]); addShake(c, t, 0.3, 1);
    return LOOK({ gfx: HOOK(W, H, t, 'TANK MANUAL<br>IN COMICS?') + PAGE(W, H, 'cover', range(t, 0.05, 0.6), t, { top: 0.24 }) }); } };
}
// 1 the usual manual: a grey wall of text; the crewman looks bored
function f_dull({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.4 }); const c = cam(W > H ? 40 : 46); const d = D(1);
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t + 3); const a = w.at; const u = easeInOut(range(t, 0, d)); place(c, [a.x + lerp(1.8, 1.4, u), 1.5, a.z + lerp(3.4, 2.9, u)], [a.x, 1.9, a.z]); addShake(c, t, 0.3, 2);
    return LOOK({ gfx: PAGE(W, H, 'dull', range(t, 0.05, 0.45), t, { top: 0.07 }) + (t > 1.0 ? BIG(H, 'LONG AND DULL', t - 1.0, '#ffffff').replace(`top:${H * 0.28}px`, `top:${H * 0.55}px`) : '') }); } };
}
// 2 the Tiger primer: cartoon tank + a rhyme; the crewman laughs
function f_rhyme({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.0 }); const c = cam(W > H ? 40 : 46); const d = D(2); const tc = WD('cartoons@l3', 2, 0.5);
  return { scene: w.scene, camera: c, update(t) { TT = t; if (t > tc + 0.4) sitPose(w.p, LAUGH(t - tc - 0.4)); else sitPose(w.p, t + 1); w.p.root.position.y = w.at.y;
    const a = w.at; const u = easeInOut(range(t, 0, d)); place(c, [a.x - lerp(2.6, 2.0, u), 1.7, a.z + lerp(4.6, 4.0, u)], [a.x + 0.6, 2.0, a.z - 0.6]); addShake(c, t, 0.3, 3);
    return LOOK({ gfx: PAGE(W, H, 'rhyme', range(t, 0.05, 0.5), t - 0.6, { top: 0.07 }) }); } };
}
// 3 drive, aim, care: three comic panels pop in; behind them the Tiger turret turns
function f_three({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.6 }); const c = cam(W > H ? 40 : 46); const d = D(3);
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t + 2); const m = w.T.localToWorld(V(mid(w.b), 0, 0)); const u = easeInOut(range(t, 0, d)); const ang = lerp(0.6, 1.0, u);
    place(c, [m.x + Math.cos(ang) * 10.5, lerp(2.2, 2.8, u), m.z + Math.sin(ang) * 10.5], [m.x, 2.6, m.z]); addShake(c, t, 0.25, 4);
    return LOOK({ gfx: PAGE(W, H, 'three', range(t, 0.0, 0.35), t, { top: 0.07 }) }); } };
}
// 4 the Panther gets one too: a Panther rolls up beside the Tiger, its own cover flips in
function f_panther({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.3, tanks: [[0, 0, 0.2, 'tiger'], [-12, 6, 0, 'panther']], flats: [[-6, 6, 7]] }); const c = cam(W > H ? 40 : 46); const d = D(4); const P = w.TS[1];
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t + 4); const x = lerp(-9, -1.5, easeOut(range(t, 0, d))); P.position.set(x, w.hAt(x, 6) + Math.sin(t * 9) * 0.015, 6);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(5, 7, u), lerp(2.4, 2.8, u), lerp(16, 15, u)], [x + 1.5, 2.6, 2.5]); addShake(c, t, 0.3, 5);
    return LOOK({ gfx: PAGE(W, H, 'panther', range(t, 0.5, 1.0), t, { top: 0.07 }) }); } };
}
// 5 the general signs it with a rhyme: signature draws, APPROVED stamp slams on
function f_stamp({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.1 }); const c = cam(W > H ? 40 : 46); const d = D(5); const tr = WD('rhyme@l6', 5, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t + 5); const a = w.at; const u = easeInOut(range(t, 0, d)); place(c, [a.x + lerp(3.0, 2.4, u), lerp(2.2, 1.9, u), a.z + lerp(4.6, 4.0, u)], [a.x - 0.4, 1.9, a.z - 0.8]); addShake(c, t, 0.3, 6); if (t > tr - 0.4 && t < tr) addShake(c, t, 1.4, 9);
    return LOOK({ gfx: PAGE(W, H, 'stamp', range(t, 0.0, 0.4), t, { top: 0.07, ts: tr - 0.4 }) }); } };
}
// 6 the punchline: both lines of the rhyme, the second in red; the crewman stops laughing; pull back to the Tiger, hold
function f_end({ makeStage, W, H }) { const w = camp(makeStage, { az: 2.2 }); const c = cam(W > H ? 40 : 46); const d = D(6); const t2 = WD('who@l7', 6, 0.5);
  return { scene: w.scene, camera: c, update(t) { TT = t; sitPose(w.p, t < t2 + 0.6 ? LAUGH(t + 1) : LAUGH(t2 + 1.6) + (t - t2 - 0.6) * 0.3); w.p.root.position.y = w.at.y;
    const a = w.at; const u = easeInOut(range(t, 0, d)); place(c, [a.x + lerp(3.2, 7.5, u), lerp(2.0, 3.6, u), a.z + lerp(5.2, 9.5, u)], [a.x - lerp(0.8, 1.8, u) + 0.9, lerp(2.2, 2.8, u), a.z - lerp(1.5, 2.5, u) - 0.6]);
    return LOOK({ gfx: PAGE(W, H, 'rhyme2', range(t, 0.0, 0.35), t, { top: 0.07, t1: 0.1, t2 }) }); } };
}
const BUILD = [f_hook, f_dull, f_rhyme, f_three, f_panther, f_stamp, f_end];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
