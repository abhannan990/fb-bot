// The tank that became a bridge: a Churchill with no turret and a ramp at each end (Churchill Ark). Drives into the gap, drops its ramps, and the army drives over it.
// Military Short (24 Dec 2026). Facts and sources: witness/arkbridge/make.py. Churchill and Sherman models: Sketchfab, CC BY; Poly Haven CC0 sky and plants. River, ramps, hoist and bridge are built in code.
import * as THREE from 'three';
import { splitTurret, preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { sea, screen, props, waveAt } from './sea.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'], texs: ['dry_ground_01', 'dry_ground_rocks'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'grass_medium_01', 'rock_07'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['churchill', 'sherman2']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
// the pop-in never pushes a long line past the picture edge (about 66 px of 1080 per letter)
const POPW = a => Math.max(0, Math.min(0.22, 1030 / (66 * Math.max(...a.split('<br>').map(l => l.replace(/<[^>]*>/g, '').length))) - 1));
const HOOK = (W, H, t, a = 'ALWAYS<br>FIRST?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 68}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1 + POPW(a) * (1 - backOut(range(t, 0, 0.35)))})">${a}</div>`;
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


const LOOK = (o = {}) => ({ exposure: 1.27, bloom: 0.35, ao: !globalThis.NOAO, film: 1, night: 0.1, ...o });
const OD = [92, 96, 62], FG = [86, 88, 80];
const at = (w, p, x, z, face, y) => { p.root.position.set(x, y ?? w.hAt(x, z), z); p.root.rotation.y = 0; p.face = face; };   // pose() turns the body itself
const gi = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: OD, height: 1.76 + (o.h || 0), helmet: 'm1', ...o });
const smk = (w, p, o = {}) => smoke(w.scene, p.toArray(), { n: 8, r: 0.5, h: 1.6, size: 1.6, color: 0x8a8680, op: 0.28, ...o });
const drift = (sm, t, sp = 0.3, h = 2, op = 0.3) => sm.children.forEach(s => { const f = (t * sp + s.userData.k) % 1; s.position.y = s.userData.base.y + f * h; s.material.opacity = op * (1 - f); });
const COUNT = (H, n, label, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 150px/1 Lab;color:${col};-webkit-text-stroke:8px #000;paint-order:stroke fill">${n}</div><div style="position:absolute;left:0;right:0;top:${H * 0.08 + 150}px;text-align:center;font:900 60px/1 Lab;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill">${label}</div>`;
const steelM = () => new THREE.MeshStandardMaterial({ color: 0x9a8a78, roughness: 0.85, metalness: 0.1, map: noiseTex('#6a6660', '#5a3a26', { rep: 1, blobs: 600, seed: 5 }) });
function hedgehog() {   // Czech hedgehog: three crossed steel angle beams
  const g = new THREE.Group(); const m = steelM();
  for (let i = 0; i < 3; i++) { const beam = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.12), m); const q = new THREE.Euler([0, 0, 0.95][i], [0, 1.05, -1.05][i] , [0.62, 0.62, 0.62][i]); beam.rotation.copy(q); g.add(beam); }
  g.position.y = 0.55; g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g;
}

// ================= sets =================
const base = (makeStage, { az = 2.4, fog = 0.012, fogC = 0xb4bec4, sun = 1.6, bg = 0.85 } = {}) => { const sc = makeStage({ shadowSize: 12, sunDir: [-6, 7, 4], sun }); sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xf6efe2); key.intensity = sun; realSky(sc, 'kloofendal_overcast_puresky_2k', { az, bg, env: 0.85, key }); sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd4dee6); h.groundColor.set(0x5a6a70); h.intensity = 0.6; });
  const c = key.shadow.camera; c.left = c.bottom = -12; c.right = c.top = 12; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); sc.fog = new THREE.FogExp2(fogC, fog); return { scene: sc, key }; };
const FLOAT = 2.02;   // how deep the tracks hang below the waterline
// Sherman with its canvas screen; sail() puts it on the waves and cuts the sea open inside the screen
function dd(sc, { ry = 0, plain = false } = {}) { const T = model('sherman2'); T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { m.metalness = Math.min(0.2, m.metalness ?? 0); m.roughness = Math.max(0.6, m.roughness ?? 0.8); }); }); sc.add(T); const R = { T, x: 0, z: 0, ry, sunk: 0 }; T.rotation.order = 'YXZ'; T.rotation.y = ry; if (plain) return R;
  const C = screen(), P = props(); T.add(C.g, P.g); return Object.assign(R, { C, P, sail(S, t, x, z, { hole = 0, fold = 0, sunk = 0, h = 1, dip = 0, roll = 0 } = {}) { const ry = R.ry, c = Math.cos(ry), s = Math.sin(ry), f = 2.4, b = 1.3; const hf = S.h(x + c * f, z - s * f), hr = S.h(x - c * f, z + s * f), hl = S.h(x + s * b, z + c * b), hm = S.h(x - s * b, z - c * b); const y = (hf + hr + hl + hm) / 4;
      T.position.set(x, y - FLOAT - sunk, z); T.rotation.set(-(hl - hm) / (2 * b) * 0.45 + roll, ry, (hf - hr) / (2 * f) * 0.75 + dip); C.set(h, fold, t); P.spin(t); T.updateMatrixWorld(true); if (hole != null) { const q = T.localToWorld(V(0, FLOAT + sunk, 0)); S.hole(hole, q.x, q.z, ry, sunk < 0.55 ? 1 : 0); } } }); }
// spray thrown up at a bow
function spray(sc, n = 26, seed = 3) { const rn = RN(seed), P = [...Array(n * 3)].map(() => { const s = smokeSprite(0xe8eeee); s.userData = { a: rn(), b: rn(), c: rn(), k: rn() }; sc.add(s); return s; }); return (t, x, y, z, amp = 1, w = 1.5) => P.forEach(s => { const u = s.userData, f = (t * 1.5 + u.k) % 1; s.position.set(x + (u.a - 0.3) * 0.9 * f, y + (f * 1.6 - f * f * 1.7) * (0.6 + u.c) * amp, z + (u.b - 0.5) * 2 * w * (0.7 + f * 0.5)); s.scale.setScalar((0.05 + f * (0.10 + 0.38 * u.c * u.c)) * (0.6 + 0.4 * amp)); s.material.opacity = Math.min(0.55, 0.42 * amp) * Math.min(1, f * 8) * (1 - f) * (amp > 0.01 ? 1 : 0); }); }
const SM = (c, a, o = {}) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...a), new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0.25, ...o })); m.castShadow = m.receiveShadow = true; m.userData.noClip = true; return m; };
// landing craft, tank: open hull along x, bow ramp at +x, bridge at the stern. ramp 0 = up, 1 = down
function lct(sc) { const g = new THREE.Group(), gr = 0x59646a, dk = 0x434c50; const L = 26, B = 4.4; const add = (m, x, y, z) => { m.position.set(x, y, z); g.add(m); return m; };
  add(SM(dk, [L, 1.6, B * 2]), -L / 2, -0.5, 0); add(SM(0x3c4040, [L - 5, 0.06, B * 2 - 1.4]), -L / 2 + 1, 0.33, 0); for (const s of [1, -1]) { add(SM(gr, [L, 2.3, 0.7]), -L / 2, 1.4, s * (B - 0.35)); add(SM(dk, [L, 0.1, 0.9]), -L / 2, 2.58, s * (B - 0.35)); for (let i = 0; i < 13; i++) add(SM(dk, [0.12, 2.2, 0.08]), -1 - i * 1.95, 1.4, s * (B + 0.03)); for (let i = 0; i < 9; i++) { add(SM(dk, [0.05, 0.9, 0.05]), -3 - i * 2.6, 3.05, s * (B - 0.1)); } const r = SM(dk, [21, 0.04, 0.04]); add(r, -13.4, 3.5, s * (B - 0.1)); const r2 = SM(dk, [21, 0.04, 0.04]); add(r2, -13.4, 3.1, s * (B - 0.1)); }
  add(SM(gr, [3.4, 3.4, 5]), -L + 1.6, 2.2, 0); add(SM(gr, [2.4, 1.3, 3.2]), -L + 1.4, 4.5, 0); const ln = 4.6, R = new THREE.Group(); R.position.set(0, 0.35, 0); const pl = SM(0x4c5458, [ln, 0.14, B * 2 - 1.5]); pl.position.x = ln / 2; R.add(pl); for (let i = 0; i < 9; i++) { const c = SM(dk, [0.08, 0.06, B * 2 - 1.7]); c.position.set(0.4 + i * 0.48, 0.1, 0); R.add(c); } g.add(R);
  sc.add(g); return { g, ramp(k) { R.rotation.z = lerp(1.35, -0.30, k); } }; }
// under the sea: green dark water, light from above, bubbles
function under(makeStage, { floor = -11 } = {}) { const sc = makeStage({ shadowSize: 14, sunDir: [-2, 9, 3], sun: 2.2 }); sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; }); if (sc.userData.sky) sc.userData.sky.visible = false; const C = 0x1d5a60; sc.background = new THREE.Color(C); sc.fog = new THREE.FogExp2(C, 0.034); sc.environmentIntensity = 0.35;
  const key = sc.userData.key; key.color.set(0xbfeee4); key.position.set(-3, 18, 6); key.intensity = 2.6; sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x9adbd4); h.groundColor.set(0x123c40); h.intensity = 1.2; }); sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.6; l.color.set(0x80c8c8); });
  const S = sea(sc, { A: 0.8, color: 0x7fd0cc }); S.M.material.emissive = new THREE.Color(0x3f9a98); S.M.material.emissiveIntensity = 0.55; S.M.material.envMapIntensity = 0.3;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ map: noiseTex('#8a8a68', '#6a6e54', { seed: 5, blobs: 1600, rep: 24 }), roughness: 1 })); fl.rotation.x = -Math.PI / 2; fl.position.y = floor; fl.receiveShadow = true; fl.userData.noClip = true; sc.add(fl);
  const rays = [...Array(9)].map((_, i) => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const x = cv.getContext('2d'), gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(200,255,245,0)'); gr.addColorStop(0.22, 'rgba(200,255,245,.45)'); gr.addColorStop(1, 'rgba(200,255,245,0)'); x.filter = 'blur(7px)'; x.fillStyle = gr; x.beginPath(); x.moveTo(24, 0); x.lineTo(40, 0); x.lineTo(56, 256); x.lineTo(8, 256); x.fill(); const m = new THREE.Mesh(new THREE.PlaneGeometry(3 + i % 3, 15), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.35, fog: false, side: THREE.DoubleSide })); m.position.set(-14 + i * 3.6, -7.0, -5 - (i % 4) * 2.2); m.rotation.z = 0.16; m.userData.noClip = true; sc.add(m); return m; });
  return { scene: sc, S, tick(t) { S.tick(t); rays.forEach((r, i) => { r.material.opacity = 0.18 + 0.14 * Math.sin(t * 0.9 + i * 1.7); }); } }; }
const bubTex = (() => { let t; return () => { if (t) return t; const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'); const g = x.createRadialGradient(32, 32, 14, 32, 32, 30); g.addColorStop(0, 'rgba(220,255,250,.12)'); g.addColorStop(0.8, 'rgba(230,255,250,.8)'); g.addColorStop(1, 'rgba(230,255,250,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); x.fillStyle = 'rgba(255,255,255,.9)'; x.beginPath(); x.arc(24, 23, 5, 0, 7); x.fill(); return t = new THREE.CanvasTexture(cv); }; })();
function bubbles(sc, n, seed = 4) { const rn = RN(seed), P = [...Array(n)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: bubTex(), transparent: true, depthWrite: false })); s.userData = { a: rn() - 0.5, b: rn() - 0.5, k: rn(), r: 0.03 + rn() * rn() * 0.13 }; sc.add(s); return s; }); return (t, o, { w = 2, h = 6, back = 0, op = 0.8 } = {}) => P.forEach(s => { const u = s.userData, f = (t * 0.55 + u.k) % 1; s.position.set(o.x + u.a * w * 2 - back * f + Math.sin(t * 5 + u.k * 40) * 0.06, o.y + f * h + (back ? u.b * 0.4 : 0), o.z + u.b * w); s.scale.setScalar(u.r * (0.7 + f)); s.material.opacity = op * Math.min(1, f * 6) * (1 - f * f); }); }
// the beach: wet sand sloping up from the water along +x (waterline near x = 0), obstacles in the surf
function sand(sc, hAt, { wet = -99 } = {}) { const g = new THREE.PlaneGeometry(2, 2, 300, 300); g.rotateX(-Math.PI / 2); const P = g.attributes.position, f = v => Math.sign(v) * Math.pow(Math.abs(v), 1.8) * 110, uv = g.attributes.uv, C = new Float32Array(P.count * 3); const dry = new THREE.Color(0x927c58), dk = new THREE.Color(0x4a4030), q = new THREE.Color();
  for (let i = 0; i < P.count; i++) { const x = f(P.getX(i)), z = f(P.getZ(i)); P.setXYZ(i, x, hAt(x, z), z); uv.setXY(i, x / 5, z / 5); q.copy(dk).lerp(dry, wet < -50 ? 1 : clamp((x - wet - 0.8 * Math.sin(z * 0.5) - 0.5 * Math.sin(z * 1.3)) / 5)); q.toArray(C, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals();
  const bump = noiseTex('#8a8a8a', '#606060', { seed: 31, blobs: 5200, rep: 1, streak: 0 }), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: noiseTex('#ffffff', '#b8aa92', { seed: 12, blobs: 5200, rep: 1 }), bumpMap: bump, bumpScale: 5, vertexColors: true, roughness: 0.93, metalness: 0 })); m.receiveShadow = true; m.userData.noClip = true; sc.add(m); return m; }
const slopeY = x => Math.max(0, x) * 0.065;
function omaha(makeStage, { A = 0.32 } = {}) { const w = base(makeStage, { fog: 0.016, az: 2.1 }); const slope = x => x < -25 ? -3.2 : x < 0 ? lerp(-3.2, 0, (x + 25) / 25) : x < 40 ? x * 0.065 : 2.6 + (x - 40) * 0.42; const N0 = (x, z) => 0.045 * Math.sin(x * 1.7 + z * 0.4) + 0.035 * Math.sin(z * 0.9) + 0.018 * Math.sin(x * 7 + 1.2 * Math.sin(z * 0.8)), hAt = (x, z) => slope(x) + N0(x, z); sand(w.scene, hAt, { wet: 2.5 });
  const S = sea(w.scene, { A, color: 0x1d3436 }); for (const [x, z, r] of [[9, -7, 0], [-1.5, 8.2, 1], [6.8, 6.4, 2], [12, -4.6, 0.3], [-3, -10, 0.5], [19, -10, 1.4], [27, -6, 0.7]]) { const h = hedgehog(); h.position.set(x, hAt(x, z) + 0.55, z); h.rotation.y = r; w.scene.add(h); }
  return { ...w, S, hAt, tick(t) { S.tick(t); } }; }

// ---------- the gap: along z, 8.4 m flat bottom, steep banks, 14.4 m across at the top. The road runs along x ----------
const WL = -0.95, TOP = 0.7, SHAL = -1.6, DEEPB = -3.3;
const mkH = (bed = SHAL) => { const bank = x => { const a = Math.abs(x); return a < 4.3 ? bed : a < 7.3 ? lerp(bed, TOP, easeInOut((a - 4.3) / 3)) : TOP; }; return (x, z) => bank(x + (Math.abs(z) > 3 ? 0.7 * Math.sin(z * 0.23) * Math.min(1, (Math.abs(z) - 3) / 4) : 0)) + (Math.abs(z) < 2.4 && Math.abs(x) > 6 ? 0.015 : 0.05) * Math.sin(x * 1.3 + z * 0.7) + 0.02 * Math.sin(x * 5 + z * 3) + Math.max(0, Math.abs(x) - 24) * 0.05 + Math.max(0, Math.abs(z) - 14) * (Math.abs(x) > 9 ? 0.03 : 0); };
const hAt = mkH();
function river(makeStage, { az = 2.2, sun = 1.9, fog = 0.010, seed = 3, clear = [], bed = SHAL, wet = true } = {}) { const hAt = mkH(bed);
  const w = base(makeStage, { az, sun, fog, fogC: 0xb9c2ba, bg: 0.8 }); const G = sand(w.scene, hAt, { wet: -99 }); G.material.color.set(0x7d8850); const S = sea(w.scene, { A: 0.05, color: 0x27382a }); S.M.visible = wet; S.M.material.transparent = false; S.M.position.y = WL;
  const rn = RN(seed * 97 + 5), free = (x, z) => !clear.some(([a, b, r]) => Math.hypot(x - a, z - b) < r);
  const plant = (o, x, z, sink) => { o.position.set(x, hAt(x, z) - sink, z); o.rotation.y = rn() * 6; o.traverse(q => { q.userData.noClip = true; }); w.scene.add(o); };
  for (let i = 0, n = 0; i < 400 && n < 26; i++) { const x = (rn() < 0.5 ? -1 : 1) * (15 + rn() * 34), z = (rn() - 0.5) * 90; if (Math.abs(z) < 5) continue; if (!free(x, z)) continue; plant(cardTree('island_tree_02', 8 + rn() * 5, 0x9cae78), x, z, 0.2); n++; }
  for (let i = 0, n = 0; i < 900 && n < 60; i++) { const x = (rn() < 0.5 ? -1 : 1) * (8.2 + rn() * rn() * 18), z = (rn() - 0.5) * 60; if (Math.abs(z) < 3.4) continue; if (!free(x, z)) continue; plant(cardTree(['shrub_01', 'shrub_02'][n % 2], 0.6 + rn() * 1.0, 0xa8b880), x, z, 0.05); n++; }
  grass(w.scene, hAt, 46000, () => { const x = (rn() < 0.5 ? -1 : 1) * (6.7 + rn() * 19); let z = (rn() + rn() - 1) * 17; if (Math.abs(z) < 2.1) z = Math.sign(z || 1) * (2.1 + rn() * 7); return [x, z]; }, 0.14, 0.42, [0x7c8a4a, 0x94985a, 0x66763c, 0xa8a068], rn, 0.03);
  return { ...w, S, G, hAt, tick(t) { S.tick(t); } };
}
// real blades of grass (or river weed): one instanced draw, bent and tapered
function grass(sc, h, n, pick, lo, hi, cols, rn, wd) { const g = new THREE.BufferGeometry(); const P = [], ix = []; for (let j = 0; j <= 3; j++) { const v = j / 3, b = v * v * 0.35, q = (1 - v) * 0.5 + 0.04; P.push(-q, v, b, q, v, b); if (j < 3) ix.push(j * 2, j * 2 + 1, j * 2 + 2, j * 2 + 1, j * 2 + 3, j * 2 + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(ix); g.computeVertexNormals();
  const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.95 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), C = new THREE.Color(); for (let i = 0; i < n; i++) { const [x, z] = pick(), L = lo + rn() * rn() * (hi - lo); Q.setFromEuler(E.set((rn() - 0.5) * 0.5, rn() * 6.28, (rn() - 0.5) * 0.5)); M.compose(V(x, h(x, z) - 0.02, z), Q, V(wd * (0.6 + rn() * 0.8), L, L)); m.setMatrixAt(i, M); m.setColorAt(i, C.setHex(cols[Math.floor(rn() * cols.length)])); } m.frustumCulled = false; m.receiveShadow = true; m.userData.noClip = true; sc.add(m); return m; }
// timber bridge over the channel, deck at y = 1.05; set(where the weight is, sag, broken 0..1)
function bridge(sc) {
  const g = new THREE.Group(), wd = new THREE.MeshStandardMaterial({ color: 0x9a7a52, map: noiseTex('#d8c8a8', '#8a7456', { seed: 9, blobs: 900, rep: 1, streak: 1 }), roughness: 0.9 }), BY = 0.78, L = 19, N = 38, box = (a, u) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...a), wd); m.userData = u; g.add(m); return m; };
  const P = [...Array(N)].map((_, i) => box([L / N * 0.93, 0.12, 5 + 0.2 * Math.sin(i * 7)], { x: -L / 2 + (i + 0.5) * L / N, k: Math.sin(i * 12.9) * 43758.5 % 1 }));
  const beams = [-1.6, 1.6].flatMap(z => [...Array(19)].map((_, i) => box([L / 19 * 1.06, 0.34, 0.3], { x: -L / 2 + i + 0.5, z })));
  const rail = [-2.4, 2.4].flatMap(z => [...Array(10)].map((_, i) => box([0.1, 0.9, 0.1], { x: -L / 2 + 1 + i * 1.9, z }))), bar = [-2.4, 2.4].flatMap(z => [...Array(9)].map((_, i) => box([1.92, 0.09, 0.07], { x: -L / 2 + 1.95 + i * 1.9, z })));
  for (const x of [-5.2, 5.2]) { for (const z of [-2, 2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.2, 6, 12), wd); p.position.set(x, BY - 3.4, z); g.add(p); } box([0.3, 0.3, 5], {}).position.set(x, BY - 0.55, 0); }
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; o.userData.noClip = true; }); sc.add(g); const y = (x, x0, k) => BY - k * Math.exp(-(((x - x0) / 4.2) ** 2)), sl = (x, x0, k) => y(x + 0.5, x0, k) - y(x - 0.5, x0, k);
  return { g, y, set(x0 = 0, k = 0, br = 0) {
    P.forEach(m => { const u = m.userData, f = br * clamp(1.4 - Math.abs(u.x - x0 - 2.6) / 1.6); m.position.set(u.x + f * 0.2 * u.k, y(u.x, x0, k) + 0.06 - f * f * 3.2 * (0.7 + Math.abs(u.k)), f * u.k); m.rotation.set(f * 1.4 * u.k, f * 0.6, f * u.k * 1.8); });
    beams.forEach(m => { const u = m.userData, d = u.x - x0 - 2.6, f = br * clamp(1.5 - Math.abs(d) / 1.5); m.position.set(u.x, y(u.x, x0, k) - 0.17 - f * 0.9, u.z); m.rotation.z = sl(u.x, x0, k) + f * Math.sign(d) * 0.8; });
    rail.forEach(m => { const u = m.userData; m.position.set(u.x, y(u.x, x0, k) + 0.5, u.z); }); bar.forEach(m => { const u = m.userData; m.position.set(u.x, y(u.x, x0, k) + 0.92, u.z); m.rotation.z = sl(u.x, x0, k); }); } };
}
const lamp = (sc, k = 26, c = 0xffe9c0) => { const l = new THREE.PointLight(c, k, 12, 1.5); sc.add(l); return l; };


// ---------- the Churchill Ark ----------
const TUR = ['Object_4', 'Object_5', 'Object_6', 'Object_8', 'Object_10', 'Object_12', 'Object_14', 'Object_16'], DK = 1.98, HX = 3.55, RL = 4.1;   // deck height, ramp hinge, ramp length
const matte = T => T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { m.metalness = Math.min(0.2, m.metalness ?? 0); m.roughness = Math.max(0.64, m.roughness ?? 0.8); }); });
const paint = (T, PO, wet) => T.traverse(o => { if (!o.isMesh) return; [].concat(o.material).forEach(m => { m.color.multiplyScalar(0.8); m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMud;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMud = (modelMatrix * vec4(position, 1.0)).xyz;');
  sh.uniforms.uOrg = PO; sh.uniforms.uWet = { value: wet ? 1 : 0 }; sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vMud; uniform vec3 uOrg; uniform float uWet; float h3(vec3 p){ p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float n3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }').replace('#include <color_fragment>', '#include <color_fragment>\nvec3 q = vMud - uOrg; float a = n3(q * 1.7), b = n3(q * 6.0), d = n3(q * 21.0); float mud = smoothstep(1.35, 0.25, q.y + (a - 0.5) * 1.3 + (b - 0.5) * 0.5); diffuseColor.rgb *= 0.74 + 0.34 * a + 0.22 * (b - 0.5) + 0.18 * (d - 0.5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.23, 0.175, 0.105) * (0.7 + 0.6 * b), mud * 0.82); diffuseColor.rgb *= mix(1.0, mix(0.35, 1.0, smoothstep(-0.95, -0.6, vMud.y)), uWet); if (uWet > 0.5 && vMud.y < -1.02) discard;'); }; m.needsUpdate = true; }); });
const PO0 = () => ({ value: new THREE.Vector3() });
const steel = (c = 0x5c6146) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.72, metalness: 0.25, map: noiseTex('#e8e4d8', '#a8a08c', { seed: 8, blobs: 700, rep: 1 }) });
function runway(L, m, w = 0.92) { const g = new THREE.Group(), bx = (a, x, y, z) => { const q = new THREE.Mesh(new THREE.BoxGeometry(...a), m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; q.userData.noClip = true; g.add(q); };
  bx([L, 0.07, w], L / 2, 0.035, 0); for (const s of [-1, 1]) bx([L, 0.2, 0.07], L / 2, 0.06, s * w / 2); const n = Math.round(L / 0.32); for (let i = 0; i < n; i++) bx([0.06, 0.05, w - 0.08], (i + 0.5) * L / n, 0.09, 0); return g; }
function ark(sc, { turret = false, ramps = true, top = true, wet = true } = {}) {
  const T = model('churchill'), PO = PO0(); matte(T); paint(T, PO, wet); sc.add(T); T.rotation.order = 'YXZ'; T.updateMatrixWorld(true); const tur = new THREE.Group(), ms = []; T.traverse(o => { if (o.isMesh && TUR.includes(o.name)) ms.push(o); }); T.add(tur); T.updateMatrixWorld(true); ms.forEach(m => tur.attach(m)); tur.visible = turret;
  const m = steel(), mk = steel(0x6d7250), deck = new THREE.Group(), R = [new THREE.Group(), new THREE.Group()]; T.add(deck); deck.visible = top; for (const z of [-1.2, 1.2]) { const r = runway(HX * 2, m); r.position.set(-HX, DK, z); deck.add(r); }
  R.forEach((g, i) => { g.position.set((i ? -1 : 1) * HX, DK + 0.02, 0); g.rotation.order = 'YXZ'; g.rotation.y = i ? Math.PI : 0; const q = new THREE.Group(); for (const z of [-1.2, 1.2]) { const r = runway(RL, mk); r.position.z = z; q.add(r); } for (const x of [0.4, RL * 0.5, RL - 0.4]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.12, 2.6), mk); b.position.set(x, -0.03, 0); b.castShadow = true; q.add(b); } g.add(q); g.userData.q = q; g.visible = ramps; T.add(g); });
  return { T, tur, deck, R, mk, ramp(i, k, dn = 0.0) { R[i].userData.q.rotation.z = lerp(1.12, dn, k); },
    go(h, x, z = 0, bob = 0) { const f = 2.2, a = Math.max(h(x + f, z), h(x + 3.1, z) - 0.9), b = Math.max(h(x - f, z), h(x - 3.1, z) - 0.9); T.position.set(x, (a + b) / 2 + bob, z); T.rotation.set(0, 0, Math.atan2(a - b, 2 * f)); T.updateMatrixWorld(true); PO.value.copy(T.position); } };
}
const DN = Math.asin((TOP + 0.02 - (SHAL + DK)) / RL);   // ramp angle when it rests on the bank
const road = (x, base = SHAL) => { const a = Math.abs(x), y = base + DK + 0.12, e = HX + RL * Math.cos(DN); return a < HX ? y : a < e ? lerp(y, TOP + 0.06, (a - HX) / (e - HX)) : TOP; };
function sher(sc) { const T = model('sherman2'); matte(T); sc.add(T); T.rotation.order = 'YXZ'; return { T, go(y, x, z = 0, bob = 0) { const f = 1.5, a = y(x + f), b = y(x - f); T.position.set(x, (a + b) / 2 + bob, z); T.rotation.set(0, 0, Math.atan2(a - b, 2 * f)); T.updateMatrixWorld(true); } }; }
function dust(sc, n = 20, seed = 4, col = 0xb8a888) { const rn = RN(seed), P = [...Array(n)].map(() => { const s = smokeSprite(col); s.userData = { a: rn(), b: rn(), k: rn() }; sc.add(s); return s; }); return (t, x, y, z, amp = 1) => P.forEach(s => { const u = s.userData, f = (t * 0.6 + u.k) % 1; s.position.set(x - f * 2.6 + u.a - 0.5, y + 0.2 + f * 1.0 * u.b, z + (u.b < 0.5 ? -1 : 1) * (1.1 + 0.3 * u.a)); s.scale.setScalar(0.4 + f * 1.5); s.material.opacity = 0.2 * amp * Math.min(1, f * 6) * (1 - f); }); }
const CL = [[-10, 0, 7], [10, 0, 7], [0, 14, 12], [9, 10, 8], [-9, 10, 8]];

// 0 HOOK: a tank with no turret drives straight into a river
function s_hook({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.3, clear: CL }), A = ark(w.scene), c = cam(46), d = D(0), sp = spray(w.scene, 44, 5), du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 3); const x = lerp(-8.3, 0, 1 - Math.pow(1 - range(t, -0.35, 3.0), 1.7)), v = 1 - range(t, 2.3, 3.0); A.go(hAt, x, 0, 0.012 * Math.sin(t * 22) * v); A.ramp(0, 0); A.ramp(1, 0); const wet = range(x, -6.6, -4.6); sp(t * 1.25, Math.min(x + 3.6, 3.4), WL, 0, 0.001 + 1.7 * wet * v, 2.4); du(t, x - 2, TOP, 0, (1 - wet) * 1.2);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(7.4, 10.0, u), lerp(3.0, 4.4, u), lerp(8.6, 11.8, u)], [lerp(-3.4, 0.2, u), lerp(1.3, 0.8, u), 0]); addShake(c, t, 0.16 * v + 0.03, 1);
    return LOOK({ gfx: HOOK(W, H, t + 0.4, 'THE TANK THAT<br>IS A BRIDGE') }); } };
}
// 1 why: the bridge goes up, the tanks stop at the bank
function s_why({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.5, seed: 4, clear: [...CL, [-14, 12, 9]] }), Br = bridge(w.scene), S = sher(w.scene), S2 = sher(w.scene), c = cam(46), d = D(1), tb = WD('blowing@l2', 1, 0.42), ts = WD('tanks@l2', 1, 0.76) - 0.12, bm = boom(w.scene, V(0, 0.6, 0), 2.0, 6); Br.set(0, 0, 0);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 2); const q = t - tb, br = q > 0 ? easeOut(range(q, 0, 0.8)) : 0; Br.set(-2.6, 0.9 * br, br * 2.4); bm.set(q); bm.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.position.x *= 7; o.position.z *= 5; o.position.y *= 0.6; o.material.color.set(0x6a6258); o.material.opacity *= 0.5; } }); const s = t < ts ? 0 : 1, y = () => TOP; bm.g.visible = !s && q > 0; S.go(y, lerp(-17.5, -12.4, easeOut(range(t, 0, ts + 0.5))), 0, 0.008 * Math.sin(t * 20)); S2.go(y, lerp(-25.5, -20.2, easeOut(range(t, 0, ts + 0.7))), 0.2);
    if (!s) { const u = easeInOut(range(t, 0, ts)); place(c, [lerp(9.5, 11, u), lerp(4.2, 5.0, u), lerp(14, 15.5, u)], [-1.2, 1.2, 0]); } else { const u = easeInOut(range(t, ts, d)); place(c, [lerp(-3.4, -2.2, u), lerp(3.4, 3.9, u), lerp(8.4, 9.4, u)], [-10.4, 1.3, 0]); } addShake(c, t, 0.05 + (q > 0 ? 0.9 * Math.exp(-q * 2.6) : 0), 2);
    return LOOK({ ao: false,  gfx: t < tb ? HOOK(W, H, t + 0.1, 'ITALY, 1944', '#ffffff') : !s ? HOOK(W, H, q, 'BRIDGE GONE', '#ff6a3a') : HOOK(W, H, t - ts, 'TANKS STUCK') }); } };
}
// a chain hoist: four timber legs, a beam, chains to the load
function hoist(sc, x, y, h = 6.6) { const g = new THREE.Group(), wd = new THREE.MeshStandardMaterial({ color: 0x8a6c48, roughness: 0.9 }), rod = (a, b, r, m) => { const v = b.clone().sub(a), q = new THREE.Mesh(new THREE.CylinderGeometry(r, r, v.length(), 12), m); q.position.copy(a).addScaledVector(v, 0.5); q.quaternion.setFromUnitVectors(V(0, 1, 0), v.normalize()); q.castShadow = true; q.userData.noClip = true; g.add(q); return q; };
  for (const s of [-1, 1]) { const X = s * 5.6; rod(V(X, 0, -2.3), V(X, h, 0), 0.14, wd); rod(V(X, 0, 2.3), V(X, h, 0), 0.14, wd); rod(V(X, h * 0.4, -1.4), V(X, h * 0.4, 1.4), 0.08, wd); } rod(V(-6, h, 0), V(6, h, 0), 0.18, wd); g.position.set(x, y, 0); sc.add(g);
  const dk = new THREE.MeshStandardMaterial({ color: 0x2c2c28, roughness: 0.5, metalness: 0.6 }), ch = [[-0.7, -0.45], [-0.7, 0.45], [0.7, -0.45], [0.7, 0.45]].map(([a, b]) => { const q = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 8), dk); q.userData = { a, b, noClip: true }; g.add(q); return q; }), blk = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.5, 0.4), dk); g.add(blk); const main = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1, 8), dk); g.add(main);
  return top => { const by = Math.min(h - 0.5, top - y + 1.3); blk.position.set(0, by, 0); main.position.set(0, (by + h) / 2, 0); main.scale.y = h - by; ch.forEach(q => { const A = V(0, by - 0.2, 0), Bq = V(q.userData.a, top - y, q.userData.b), v = Bq.clone().sub(A); q.position.copy(A).addScaledVector(v, 0.5); q.scale.y = v.length(); q.quaternion.setFromUnitVectors(V(0, 1, 0), v.normalize()); }); }; }
// 2 the turret comes off
function s_turret({ makeStage, W, H }) {
  const X = -15, w = river(makeStage, { az: 1.3, seed: 6, clear: [[X, 0, 11], [-10, 9, 9], [-20, 9, 8]] }), A = ark(w.scene, { turret: true, ramps: false, top: false }), c = cam(42), d = D(2), tl = WD('lifted@l3', 2, 0.55) - 0.12, tg = WD('gun@l3', 2, 0.85) - 0.1; A.go(hAt, X); const b = new THREE.Box3().setFromObject(A.tur), tm = []; A.tur.traverse(o => { if (o.name === 'Object_4') tm.push(o); }); const bb = new THREE.Box3().setFromObject(tm[0]), hx = (bb.min.x + bb.max.x) / 2, hs = hoist(w.scene, hx, TOP, 7.6), top0 = bb.max.y;
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const k = easeInOut(range(t, tl, tl + 1.7)); A.tur.position.y = 2.3 * k; hs(top0 - 0.85 + 2.3 * k);
    const u = easeInOut(range(t, 0, d)); place(c, [X + lerp(11.0, 12.6, u), lerp(5.0, 5.6, u), lerp(8.4, 9.6, u)], [X + 0.4, lerp(2.0, 3.3, u), 0]); addShake(c, t, 0.05, 3);
    return LOOK({ gfx: t < tl ? HOOK(W, H, t + 0.1, 'CHURCHILL TANK', '#ffffff') : t < tg ? HOOK(W, H, t - tl, 'TURRET OFF') : HOOK(W, H, t - tg, 'NO GUN', '#ff6a3a') }); } };
}
// 3 a ramp on the front, a ramp on the back
function s_ramps({ makeStage, W, H }) {
  const X = -15, w = river(makeStage, { az: 1.0, seed: 6, clear: [[X, 0, 11], [-10, 9, 9], [-20, 9, 8]] }), A = ark(w.scene), c = cam(44), d = D(3), tf = WD('front@l4', 3, 0.45) - 0.35, tb = WD('another@l4', 3, 0.6) - 0.1; A.go(hAt, X); const gl = A.R.map(g => { const ms = []; g.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); ms.push(o.material); } }); return ms; });
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); [tf, tb].forEach((q, i) => { const k = easeOut(range(t, q, q + 0.45)); A.R[i].visible = t >= q; A.R[i].position.y = DK + 0.02 + (1 - k) * 2.4; A.ramp(i, 0); gl[i].forEach(m => { m.emissive.setHex(0xffb020); m.emissiveIntensity = 0.75 * Math.exp(-Math.max(0, t - q - 0.3) * 1.6) * (t >= q ? 1 : 0); }); }); const hit = Math.max(...[tf, tb].map(q => t > q + 0.4 ? Math.exp(-(t - q - 0.4) * 7) : 0));
    const u = easeInOut(range(t, 0, d)); { const a = lerp(0.55, 1.05, u); place(c, [X + Math.cos(a) * 17.5, lerp(6.6, 7.6, u), Math.sin(a) * 17.5], [X, 2.7, 0]); } addShake(c, t, 0.04 + 0.35 * hit, 4);
    return LOOK({ gfx: t < tf ? HOOK(W, H, t + 0.1, 'NOW ADD', '#ffffff') : t < tb ? HOOK(W, H, t - tf, 'FRONT RAMP') : HOOK(W, H, t - tb, 'BACK RAMP') }); } };
}
// 4 into the gap, ramps down on both banks
function s_gap({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.3, seed: 3, clear: [...CL, [14, 6, 8]] }), A = ark(w.scene), c = cam(46), d = D(4), td = WD('dropped@l5', 4, 0.62) - 0.15, sp = spray(w.scene, 40, 9), du = [dust(w.scene, 16, 5), dust(w.scene, 16, 8)];
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 5); const te = td - 0.1, x = lerp(-6.6, 0, 1 - Math.pow(1 - range(t, -0.5, te), 1.8)), v = 1 - range(t, te - 0.5, te); A.go(hAt, x, 0, 0.012 * Math.sin(t * 22) * v); const k = [0, 1].map(i => { const q = range(t, td + i * 0.18, td + 0.75 + i * 0.18); return q * q; }); A.ramp(0, k[0], DN); A.ramp(1, k[1], DN); sp(t * 1.2, x + 3.5, WL, 0, 0.001 + 1.4 * v, 2.2); [0, 1].forEach(i => { const q = t - td - 0.75 - i * 0.18; du[i](q * 1.5 + 0.3, (i ? -1 : 1) * 7.6 + 0.8, TOP, 0, q > 0 ? 2.4 * Math.exp(-q * 2) : 0); }); const hit = Math.max(...[0, 1].map(i => { const q = t - td - 0.75 - i * 0.18; return q > 0 ? Math.exp(-q * 6) : 0; }));
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(10.5, 9.0, u), lerp(5.6, 6.8, u), lerp(13.0, 16.5, u)], [lerp(-0.8, 0, u), 0.7, 0]); addShake(c, t, 0.08 * v + 0.03 + 0.5 * hit, 5);
    return LOOK({ gfx: t < td ? HOOK(W, H, t + 0.1, 'INTO THE GAP', '#ffffff') : HOOK(W, H, t - td, 'RAMPS DOWN') }); } };
}
// 5 the army drives over its back
function s_over({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.3, seed: 3, clear: [...CL, [14, 6, 8]] }), A = ark(w.scene), T = [0, 1, 2].map(() => sher(w.scene)), c = cam(46), d = D(5), t2 = WD('whole@l6', 5, 0.5) - 0.12, du = dust(w.scene, 20, 7);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 5); A.go(hAt, 0); A.ramp(0, 1, DN); A.ramp(1, 1, DN); T.forEach((S, i) => S.go(road, -3.2 + t * 2.7 - i * 8.6, 0, 0.012 * Math.sin(t * 21 + i))); const u = easeInOut(range(t, 0, t2)), q = easeInOut(range(t, t2, d)); du(t, -3.2 + t * 2.7 + 1, TOP, 0, range(t, 2.6, 3.2)); if (t < t2) place(c, [lerp(5.0, 5.8, u), lerp(1.5, 1.7, u), lerp(8.6, 9.0, u)], [lerp(-0.6, 0.4, u), 1.2, 0]); else place(c, [lerp(9, 11.5, q), lerp(7.0, 7.6, q), lerp(12.5, 14, q)], [lerp(-1.2, 0, q), 0.8, 0]); addShake(c, t, 0.1, 6);
    return LOOK({ gfx: t < t2 ? HOOK(W, H, t + 0.1, 'NOW IT IS<br>A BRIDGE') : HOOK(W, H, t - t2, 'DRIVE OVER IT', '#ffffff') }); } };
}
// 6 too deep: a second one on top of the first
function s_stack({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.0, seed: 9, clear: [...CL, [14, 6, 8]], bed: SHAL - DK - 0.12, wet: false }), h = mkH(SHAL - DK - 0.12), A = ark(w.scene, { ramps: false, wet: false }), A2 = ark(w.scene, { wet: false }), c = cam(48), d = D(6), t2 = WD('second@l7', 6, 0.45) - 0.35, t3 = t2 + 1.3; const p = x => Math.max(SHAL, x < -4 ? h(x, 0) : -9);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); A.go(h, 0); A2.T.visible = t > t2; const x = lerp(-9.5, 0, easeOut(range(t, t2, t3))); A2.go(p, x, 0, 0.01 * Math.sin(t * 22)); const k = easeIn(range(t, t3 - 0.1, t3 + 0.45)); A2.ramp(0, k, DN); A2.ramp(1, k, DN); const hit = t > t3 + 0.45 ? Math.exp(-(t - t3 - 0.45) * 6) : 0;
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(8.5, 7.0, u), lerp(4.6, 5.0, u), lerp(13.5, 16.0, u)], [0, lerp(-1.4, -0.6, u), 0]); addShake(c, t, 0.05 + 0.4 * hit, 7);
    return LOOK({ gfx: t < t2 ? HOOK(W, H, t + 0.1, 'TOO DEEP?', '#ffffff') : HOOK(W, H, t - t2, 'STACK TWO') }); } };
}
// 7 the Savio, October 1944
function s_savio({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.9, seed: 12, sun: 2.0, clear: [...CL, [16, 8, 9], [-14, 9, 8]] }), A = ark(w.scene), T = [0, 1, 2, 3].map(() => sher(w.scene)), c = cam(46), d = D(7), t2 = WD('top@l8', 7, 0.55) - 0.15, du = dust(w.scene, 20, 7);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 1); A.go(hAt, 0); A.ramp(0, 1, DN); A.ramp(1, 1, DN); const X = 9 + t * 2.3; T.forEach((S, i) => S.go(road, X - i * 8.8, 0, 0.012 * Math.sin(t * 21 + i))); du(t, X, TOP, 0, 1); const u = easeInOut(range(t, 0, t2)), q = range(t, t2, d); if (t < t2) place(c, [lerp(13, 11.5, u), lerp(8.4, 7.2, u), lerp(14.5, 13.5, u)], [lerp(1.0, 0.4, u), 0.8, 0]); else place(c, [lerp(4.6, 3.4, q), lerp(1.25, 1.45, q), lerp(8.0, 9.4, q)], [lerp(0.6, 0.2, q), lerp(1.15, 1.35, q), 0]); addShake(c, t, 0.08, 8);
    return LOOK({ gfx: t < t2 ? HOOK(W, H, t + 0.1, 'SAVIO RIVER<br>OCTOBER 1944', '#ffffff') : HOOK(W, H, t - t2, 'THE BRIDGE<br>IS A TANK') }); } };
}
const BUILD = [s_hook, s_why, s_turret, s_ramps, s_gap, s_over, s_stack, s_savio];
const cutsOf = i => i === 1 ? [WD('tanks@l2', 1, 0.76) - 0.12] : i === 5 ? [WD('whole@l6', 5, 0.5) - 0.12] : i === 7 ? [WD('top@l8', 7, 0.55) - 0.15] : [];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
