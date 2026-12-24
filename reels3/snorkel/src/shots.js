// The Tiger that drove under rivers: rubber seals, an air ring under the turret, a snorkel for the engine, and two rooms flooded on purpose.
// Military Short (24 Dec 2026). Facts and sources: witness/snorkel/make.py. Tiger I model: Sketchfab, CC BY (see reels3/tiger); Poly Haven CC0 sky and plants. River, bridge, snorkel and cutaway are built in code.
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
await preload(['tiger']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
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


const LOOK = (o = {}) => ({ exposure: 1.12, bloom: 0.35, ao: !globalThis.NOAO, film: 1, night: 0.1, ...o });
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

// ---------- the river: channel along z, 18 m wide, 4 m deep, grassy banks. The tank crosses along +x ----------
const BED = -4.0, bank = x => { const a = Math.abs(x); return a < 9 ? BED : a < 19 ? lerp(BED, 0.7, easeInOut((a - 9) / 10)) : 0.7; };
const hAt = (x, z) => bank(x + 0.8 * Math.sin(z * 0.13)) + 0.05 * Math.sin(x * 1.3 + z * 0.7) + 0.04 * Math.sin(z * 2.1 + Math.sin(x)) + 0.02 * Math.sin(x * 5 + z * 3) + Math.max(0, Math.abs(x) - 24) * 0.05;
function river(makeStage, { az = 2.2, sun = 1.9, fog = 0.010, seed = 3, clear = [] } = {}) {
  const w = base(makeStage, { az, sun, fog, fogC: 0xb9c2ba, bg: 0.8 }); const G = sand(w.scene, hAt, { wet: -99 }); G.material.color.set(0x7d8850); const S = sea(w.scene, { A: 0.07, color: 0x27382a });
  const rn = RN(seed * 97 + 5), free = (x, z) => !clear.some(([a, b, r]) => Math.hypot(x - a, z - b) < r);
  const plant = (o, x, z, sink) => { o.position.set(x, hAt(x, z) - sink, z); o.rotation.y = rn() * 6; o.traverse(q => { q.userData.noClip = true; }); w.scene.add(o); };
  for (let i = 0, n = 0; i < 400 && n < 26; i++) { const x = (rn() < 0.5 ? -1 : 1) * (27 + rn() * 26), z = (rn() - 0.5) * 90; if (!free(x, z)) continue; plant(cardTree('island_tree_02', 8 + rn() * 5, 0x9cae78), x, z, 0.2); n++; }
  for (let i = 0, n = 0; i < 900 && n < 60; i++) { const x = (rn() < 0.5 ? -1 : 1) * (16.6 + rn() * rn() * 16), z = (rn() - 0.5) * 60; if (!free(x, z)) continue; plant(cardTree(['shrub_01', 'shrub_02'][n % 2], 0.6 + rn() * 1.0, 0xa8b880), x, z, 0.05); n++; }
  grass(w.scene, hAt, 46000, () => { const x = (rn() < 0.5 ? -1 : 1) * (15.3 + rn() * 16); return [x, (rn() + rn() - 1) * 17]; }, 0.14, 0.42, [0x7c8a4a, 0x94985a, 0x66763c, 0xa8a068], rn, 0.03);
  return { ...w, S, G, hAt, tick(t) { S.tick(t); } };
}
// real blades of grass (or river weed): one instanced draw, bent and tapered
function grass(sc, h, n, pick, lo, hi, cols, rn, wd) { const g = new THREE.BufferGeometry(); const P = [], ix = []; for (let j = 0; j <= 3; j++) { const v = j / 3, b = v * v * 0.35, q = (1 - v) * 0.5 + 0.04; P.push(-q, v, b, q, v, b); if (j < 3) ix.push(j * 2, j * 2 + 1, j * 2 + 2, j * 2 + 1, j * 2 + 3, j * 2 + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(ix); g.computeVertexNormals();
  const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.95 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), C = new THREE.Color(); for (let i = 0; i < n; i++) { const [x, z] = pick(), L = lo + rn() * rn() * (hi - lo); Q.setFromEuler(E.set((rn() - 0.5) * 0.5, rn() * 6.28, (rn() - 0.5) * 0.5)); M.compose(V(x, h(x, z) - 0.02, z), Q, V(wd * (0.6 + rn() * 0.8), L, L)); m.setMatrixAt(i, M); m.setColorAt(i, C.setHex(cols[Math.floor(rn() * cols.length)])); } m.frustumCulled = false; m.receiveShadow = true; m.userData.noClip = true; sc.add(m); return m; }
// Tiger I with its snorkel on the engine deck. snork(0..1) slides the three sections up; tu = turret pivot
const SX = -2.42, SY = 1.72, SZ = 0.55, SEC = 0.98;
function tig(sc, { snork = 1 } = {}) {
  const T = model('tiger'); T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { m.metalness = Math.min(0.2, m.metalness ?? 0); m.roughness = Math.max(0.62, m.roughness ?? 0.8); }); }); sc.add(T); T.rotation.order = 'YXZ'; T.updateMatrixWorld(true); const tu = splitTurret(T);
  const st = new THREE.MeshStandardMaterial({ color: 0x6f6a4c, roughness: 0.55, metalness: 0.35 }), dk = new THREE.MeshStandardMaterial({ color: 0x3a382c, roughness: 0.6, metalness: 0.4 }), P = new THREE.Group(), secs = []; P.position.set(SX, SY, SZ); T.add(P);
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.30, 0.16, 28), dk); col.position.y = 0.06; P.add(col);
  for (let i = 0; i < 3; i++) { const g = new THREE.Group(), r = 0.21 - i * 0.03, add = (a, b, h, y, m) => { const q = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, 28), m); q.position.y = y; g.add(q); }; add(r, r, SEC, SEC / 2, st); add(r + 0.022, r + 0.022, 0.07, SEC - 0.03, dk); if (i === 2) add(r + 0.06, r + 0.02, 0.10, SEC + 0.1, dk); P.add(g); secs.push(g); }
  P.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; o.userData.noClip = true; });
  const R = { T, tu, P, snork(k) { P.visible = k > 0.001; secs.forEach((g, i) => { g.position.y = i * SEC * k - (1 - clamp(k * 1.8)) * SEC; }); }, top: () => T.localToWorld(V(SX, SY + SEC * 3 + 0.12, SZ)),
    go(h, x, z, ry = 0, bob = 0) { const c = Math.cos(ry), s = Math.sin(ry), f = 1.9, a = h(x + c * f, z - s * f), b = h(x - c * f, z + s * f); T.position.set(x, (a + b) / 2 + bob, z); T.rotation.set(0, ry, Math.atan2(a - b, 2 * f)); T.updateMatrixWorld(true); } };
  R.snork(snork); return R;
}
// the river from inside: green and murky, stones and weed on the bed
function deepR(makeStage, { dark = 1 } = {}) {
  const w = under(makeStage, { floor: BED - 5 }), C = new THREE.Color(0x2c5a48).multiplyScalar(dark); w.scene.background = C; w.scene.fog = new THREE.FogExp2(C.getHex(), 0.048); w.S.U.uA.value = 0.09; w.S.M.material.color.set(0x8fc8a4); w.S.M.material.emissive.set(0x4a9a78);
  const h = (x, z) => BED + 0.10 * Math.sin(x * 0.7 + z * 0.4) + 0.05 * Math.sin(z * 1.9 + x) + 0.03 * Math.sin(x * 4.1), G = sand(w.scene, h, {}), rn = RN(77); G.material.color.set(0x8c9a78); const side = () => (rn() < 0.5 ? -1 : 1);
  for (let i = 0; i < 46; i++) { const p = prop('rock_07', 0.25 + rn() * rn() * 1.2), x = -24 + rn() * 60, z = side() * (2.9 + rn() * 9); p.position.set(x, h(x, z) - 0.08, z); p.rotation.y = rn() * 6; p.traverse(o => { o.userData.noClip = true; }); w.scene.add(p); }
  const tuft = [...Array(60)].map(() => [-24 + rn() * 60, side() * (2.9 + rn() * 9)]); const wm = grass(w.scene, h, 2200, () => { const c = tuft[Math.floor(rn() * 60)]; return [c[0] + (rn() - 0.5) * 0.9, c[1] + (rn() - 0.5) * 0.9]; }, 0.3, 1.5, [0x4d7a3a, 0x5f8c44, 0x3f6a40, 0x6f8f4a], rn, 0.06);
  return { ...w, h, tick(t) { w.tick(t); wm.position.x = 0.05 * Math.sin(t * 1.4); } };
}
// mud stirred up by the tracks
function silt(sc, n = 34, seed = 6) { const rn = RN(seed), P = [...Array(n)].map(() => { const s = smokeSprite(0x9a9a72); s.userData = { a: rn(), b: rn(), c: rn(), k: rn(), sd: rn() < 0.5 ? -1 : 1 }; sc.add(s); return s; });
  return (t, x, y, z, amp = 1) => P.forEach(s => { const u = s.userData, f = (t * 0.5 + u.k) % 1; s.position.set(x - 2.6 - f * 3.4 + u.a, y + 0.25 + f * 1.3 * u.c, z + u.sd * (1.5 + 0.5 * u.b + f * 0.7)); s.scale.setScalar(0.5 + f * 2.1); s.material.opacity = 0.30 * amp * Math.min(1, f * 6) * (1 - f); }); }
// timber bridge over the channel, deck at y = 1.05; set(where the weight is, sag, broken 0..1)
function bridge(sc) {
  const g = new THREE.Group(), wd = new THREE.MeshStandardMaterial({ color: 0x9a7a52, map: noiseTex('#d8c8a8', '#8a7456', { seed: 9, blobs: 900, rep: 1, streak: 1 }), roughness: 0.9 }), BY = 1.05, L = 38, N = 76, box = (a, u) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...a), wd); m.userData = u; g.add(m); return m; };
  const P = [...Array(N)].map((_, i) => box([L / N * 0.93, 0.12, 5 + 0.2 * Math.sin(i * 7)], { x: -L / 2 + (i + 0.5) * L / N, k: Math.sin(i * 12.9) * 43758.5 % 1 }));
  const beams = [-1.6, 1.6].flatMap(z => [...Array(38)].map((_, i) => box([L / 38 * 1.06, 0.34, 0.3], { x: -L / 2 + i + 0.5, z })));
  const rail = [-2.4, 2.4].flatMap(z => [...Array(20)].map((_, i) => box([0.1, 0.9, 0.1], { x: -L / 2 + 1 + i * 1.9, z }))), bar = [-2.4, 2.4].flatMap(z => [...Array(19)].map((_, i) => box([1.92, 0.09, 0.07], { x: -L / 2 + 1.95 + i * 1.9, z })));
  for (const x of [-13.5, -6.8, 6.8, 13.5]) { for (const z of [-2, 2]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.2, 6, 12), wd); p.position.set(x, BY - 3.4, z); g.add(p); } box([0.3, 0.3, 5], {}).position.set(x, BY - 0.55, 0); }
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; o.userData.noClip = true; }); sc.add(g); const y = (x, x0, k) => BY - k * Math.exp(-(((x - x0) / 4.2) ** 2)), sl = (x, x0, k) => y(x + 0.5, x0, k) - y(x - 0.5, x0, k);
  return { g, y, set(x0 = 0, k = 0, br = 0) {
    P.forEach(m => { const u = m.userData, f = br * clamp(1.4 - Math.abs(u.x - x0 - 2.6) / 1.6); m.position.set(u.x + f * 0.2 * u.k, y(u.x, x0, k) + 0.06 - f * f * 3.2 * (0.7 + Math.abs(u.k)), f * u.k); m.rotation.set(f * 1.4 * u.k, f * 0.6, f * u.k * 1.8); });
    beams.forEach(m => { const u = m.userData, d = u.x - x0 - 2.6, f = br * clamp(1.5 - Math.abs(d) / 1.5); m.position.set(u.x, y(u.x, x0, k) - 0.17 - f * 0.9, u.z); m.rotation.z = sl(u.x, x0, k) + f * Math.sign(d) * 0.8; });
    rail.forEach(m => { const u = m.userData; m.position.set(u.x, y(u.x, x0, k) + 0.5, u.z); }); bar.forEach(m => { const u = m.userData; m.position.set(u.x, y(u.x, x0, k) + 0.92, u.z); m.rotation.z = sl(u.x, x0, k); }); } };
}
const lamp = (sc, k = 26, c = 0xffe9c0) => { const l = new THREE.PointLight(c, k, 12, 1.5); sc.add(l); return l; };

// 0 HOOK: a Tiger on the bed of a river, tracks stirring mud, the tube reaching up to the light
function s_hook({ makeStage, W, H }) {
  const w = deepR(makeStage), T = tig(w.scene), c = cam(48), d = D(0), mud = silt(w.scene), bb = bubbles(w.scene, 90, 5), lp = lamp(w.scene, 34);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = t * 1.5; w.tick(t + 2); T.go(w.h, x, 0, 0, 0.012 * Math.sin(t * 21)); mud(t + 3, x, BED, 0); bb(t * 1.2, V(x - 2.6, BED + 1.9, -0.6), { w: 0.4, h: 2.6, back: 1.4 }); lp.position.set(x + 5.5, -1.6, 3.6);
    const u = easeInOut(range(t, 0, d)), a = lerp(0.72, 0.98, u), r = lerp(10.2, 9.4, u); place(c, [x + Math.cos(a) * r, lerp(-2.5, -1.7, u), Math.sin(a) * r], [x + 0.1, lerp(-1.9, -1.75, u), 0]); addShake(c, t, 0.16, 1);
    return LOOK({ ao: false, gfx: HOOK(W, H, t + 0.4, 'TIGER TANK<br>UNDER A RIVER') }); } };
}
// 1 why: 56 tons on a 35-ton bridge
function s_bridge({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.4, clear: [[-24, 0, 9], [24, 0, 9], [0, 17, 14]] }), Br = bridge(w.scene), T = tig(w.scene, { snork: 0 }), c = cam(44), d = D(1), t5 = WD('fifty@l2', 1, 0.28) - 0.1, t3 = WD('small@l2', 1, 0.55) - 0.1, tb = WD('could@l2', 1, 0.7) - 0.1, sp = spray(w.scene, 30, 5);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 3); const go = t < tb ? t : tb + (1 - Math.exp(-(t - tb) * 3)) / 3 * 0.8, x = -13.0 + go * 2.3, on = range(x, -19, -9), br = easeIn(range(t, tb - 0.05, tb + 0.65)), k = 0.42 * on + 0.75 * br; Br.set(x + 1.2, k, br); T.go(a => Br.y(a, x + 1.2, k) + 0.12 - (a > x ? 1.1 * br : 0), x, 0, 0, 0.01 * Math.sin(t * 23)); sp(t * 1.2, x + 3.6, 0.0, 0, br > 0.55 ? 1.6 * (1 - range(t, tb + 1.0, tb + 2.2)) : 0.001, 2.2);
    const u = easeInOut(range(t, 0, d)); place(c, [x + lerp(8.4, 9.6, u), lerp(3.1, 2.3, u), lerp(12.0, 11.0, u)], [x + lerp(0.8, 1.6, u), 1.6, 0]); addShake(c, t, 0.14 + (t > tb ? 0.8 * Math.exp(-(t - tb) * 2) : 0), 2);
    return LOOK({ gfx: t < t5 ? HOOK(W, H, t + 0.1, 'TOO HEAVY', '#ffffff') : t < t3 ? COUNT(H, '<span style="font-size:128px">56 TONS</span>', 'THE TIGER') : COUNT(H, '<span style="font-size:128px">35 TONS</span>', 'THE BRIDGE', '#ff6a3a') }); } };
}
// 2 sealing: gun forward, rubber on the hatches, air ring under the turret
const HATCH = [[-0.40, 2.80, -0.52, 0.36], [-0.13, 2.70, 0.60, 0.27], [1.72, 1.93, 0.9, 0.27], [1.72, 1.93, -0.9, 0.27]], RING = [0.1, 0.05, 1.22];
function s_seal({ makeStage, W, H }) {
  const w = river(makeStage, { az: 1.2, seed: 5, clear: [[-23, 0, 10], [-14, 8, 8]] }), T = tig(w.scene, { snork: 0 }), c = cam(36), d = D(2), t1 = WD('sealed@l3', 2, 0.32) - 0.15, t2 = WD('pumped@l3', 2, 0.62) - 0.15, X = -22, tp = T.tu ? T.tu.position : V(0, 2, 0); T.go(hAt, X, 0);
  const rub = col => new THREE.MeshStandardMaterial({ color: 0x15140f, emissive: col, emissiveIntensity: 0, roughness: 0.6 }), tor = (r, q, col, x, y, z) => { const m = new THREE.Mesh(new THREE.TorusGeometry(r, q, 14, 64), rub(col)); m.rotation.x = Math.PI / 2; m.position.set(x, y, z); m.userData.noClip = true; T.T.add(m); return m; };
  const rings = HATCH.map(([x, y, z, r]) => tor(r, 0.045, 0xffc02a, x, y, z)), air = tor(1.0, 0.075, 0x2a8fff, tp.x + RING[0], tp.y + RING[1], tp.z);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const s = SEG(t, [t1, t2]), q = easeOut(range(t, t2, t2 + 1.0)); if (T.tu) T.tu.rotation.y = lerp(0.62, 0, easeInOut(range(t, 0.15, t1 - 0.25)));
    rings.forEach((m, i) => { const k = eo((t - t1 - i * 0.16) / 0.25); m.material.emissiveIntensity = 1.7 * k * (s === 2 ? 0.25 : 1); m.scale.setScalar(1.25 - 0.25 * k); m.visible = k > 0 && s === 1; }); air.visible = q > 0; air.scale.set(RING[2], RING[2], 0.3 + 1.1 * q); air.material.emissiveIntensity = 0.95 * q * (0.85 + 0.15 * Math.sin(t * 9));
    const y0 = T.T.position.y, u = easeInOut(s === 0 ? range(t, 0, t1) : s === 1 ? range(t, t1, t2) : range(t, t2, d)); if (s === 0) place(c, [X + lerp(9.5, 10.2, u), y0 + 3.9, lerp(9.8, 8.6, u)], [X + 1.2, y0 + 1.5, 0]); else if (s === 1) place(c, [X + lerp(3.6, 2.6, u), y0 + lerp(7.0, 6.6, u), lerp(4.6, 5.0, u)], [X + 0.2, y0 + 2.1, 0]); else place(c, [X + lerp(5.6, 4.6, u), y0 + lerp(2.9, 2.75, u), lerp(5.4, 5.8, u)], [X + 0.2, y0 + 2.05, 0]); addShake(c, t, 0.05, 3);
    return LOOK({ gfx: s === 0 ? HOOK(W, H, t + 0.1, 'GUN LOCKED<br>FORWARD', '#ffffff') : s === 1 ? HOOK(W, H, t - t1, 'RUBBER ON<br>EVERY HATCH') : HOOK(W, H, t - t2, 'AIR RING UNDER<br>THE TURRET', '#7fd4ff') }); } };
}
// 3 the snorkel slides up out of the engine deck and draws air
function s_tube({ makeStage, W, H }) {
  const w = river(makeStage, { az: 0.4, seed: 8, clear: [[-23, 0, 10], [-30, 8, 9]] }), T = tig(w.scene, { snork: 0 }), c = cam(42), d = D(3), tu = WD('went@l4', 3, 0.3) - 0.2, tb = WD('engine@l4', 3, 0.65) - 0.1, X = -22; T.go(hAt, X, 0); const air = [...Array(26)].map((_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0x7fd4ff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.userData.k = i / 26; w.scene.add(s); return s; });
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); T.snork(easeInOut(range(t, tu, tu + 1.25))); const top = T.top(), k = range(t, tb, tb + 0.3); air.forEach((s, i) => { const f = (t * 0.9 + s.userData.k) % 1, r = (1 - f) * 1.3, a = i * 2.4; s.position.set(top.x + Math.cos(a) * r, top.y + (1 - f) * 0.9 + 0.05, top.z + Math.sin(a) * r); s.scale.setScalar(0.34); s.material.opacity = 0.85 * k * Math.min(1, f * 4); });
    const y0 = T.T.position.y, u = easeInOut(range(t, 0, d)); place(c, [X - lerp(9.4, 10.6, u), y0 + lerp(3.6, 4.0, u), lerp(7.0, 8.6, u)], [X - 1.7, y0 + lerp(1.9, 2.9, u), 0.1]); addShake(c, t, 0.06, 4);
    return LOOK({ gfx: t < tb ? HOOK(W, H, t + 0.1, 'THE SNORKEL', '#ffffff') : HOOK(W, H, t - tb, 'AIR FOR<br>THE ENGINE', '#7fd4ff') }); } };
}
// 4 cutaway: river water fills the two rooms beside the engine, the engine itself stays dry
function s_flood({ makeStage, W, H }) {
  const w = deepR(makeStage, { dark: 0.42 }); w.S.M.visible = false; const T = tig(w.scene), c = cam(40), d = D(4), tf = WD('river@l5', 4, 0.22), tp = WD('purpose@l5', 4, 0.42) - 0.15, tc = WD('engine@l5', 4, 0.8) - 0.3, bb = bubbles(w.scene, 110, 6), xm = xrayMat(0x6ab4e0, 0.17, 0.012); T.T.traverse(o => { if (o.isMesh && !o.userData.noClip) { o.material = xm; o.castShadow = false; } });
  const E = new THREE.Group(), em = new THREE.MeshStandardMaterial({ color: 0xff8a2a, emissive: 0xff5a10, emissiveIntensity: 1.2, roughness: 0.5 }), HB = 0.95; E.add(new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.62, 0.62), em)); for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { const y = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.42, 14), em); y.position.set(-0.52 + i * 0.21, 0.36, s * 0.2); y.rotation.x = s * 0.5; E.add(y); } E.position.set(-2.15, 1.12, 0); T.T.add(E);
  const rooms = [-1, 1].map(s => { const g = new THREE.Group(), bx = new THREE.BoxGeometry(1.7, HB, 0.72), m = new THREE.Mesh(bx, new THREE.MeshStandardMaterial({ color: 0x2a9dff, emissive: 0x2a9dff, emissiveIntensity: 0.75, transparent: true, opacity: 0.72, depthWrite: false })), e = new THREE.LineSegments(new THREE.EdgesGeometry(bx), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.8 })); e.position.y = HB / 2; g.add(m, e); g.position.set(-2.15, 0.78, s * 1.22); T.T.add(g);
    const f = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.05, 10, 30), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.5 })); f.rotation.x = Math.PI / 2; f.position.set(-2.15, 1.8, s * 1.22); T.T.add(f); return m; });
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t + 4); T.go(w.h, 0, 0); const k = Math.max(0.02, easeInOut(range(t, tf - 0.35, tp + 0.7))), cool = range(t, tc, tc + 1.0); rooms.forEach(m => { m.scale.y = k; m.position.y = HB * k / 2; }); em.emissive.setHex(0xff3a08).lerp(new THREE.Color(0xff9a40), cool); em.emissiveIntensity = lerp(1.9 + 0.4 * Math.sin(t * 11), 0.55, cool); bb(t, T.T.localToWorld(V(-2.15, 1.7, 0)), { w: 1.2, h: 2.0, op: 0.7 * k });
    const u = easeInOut(range(t, 0, d)), a = lerp(2.55, 2.05, u); place(c, [-1.7 + Math.cos(a) * 8.4, BED + lerp(6.2, 5.3, u), Math.sin(a) * 8.4], [-1.7, BED + 1.55, 0]); addShake(c, t, 0.06, 5);
    return LOOK({ ao: false, bloom: 0.3, gfx: t < tp ? HOOK(W, H, t + 0.1, 'WATER IN', '#7fd4ff') : t < tc ? HOOK(W, H, t - tp, 'ON PURPOSE') : HOOK(W, H, t - tc, 'IT COOLS<br>THE ENGINE', '#7fd4ff') }); } };
}
// 5 only the tube shows above; below, a stalled tank in the dark
function s_danger({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.9, seed: 4, clear: [[0, 17, 15]] }), U = deepR(makeStage, { dark: 0.6 }), T = tig(w.scene), T2 = tig(U.scene), c = cam(44), d = D(5), tb = WD('break@l6', 5, 0.52) - 0.12, tc = WD('drown@l6', 5, 0.88) - 0.55, sp = spray(w.scene, 22, 6), bb = bubbles(U.scene, 130, 8), mud = silt(U.scene, 26, 9), red = lamp(U.scene, 0, 0xff3a1a);
  const out = { scene: w.scene, camera: c, update(t) { TT = t; if (t < tb) { out.scene = w.scene; w.tick(t + 2); const x = -3.4 + t * 1.6; T.go(hAt, x, 0); const p = T.top(); sp(t * 0.9, p.x + 0.2, -0.05, p.z, 0.45, 0.35); const u = easeInOut(range(t, 0, tb)); place(c, [x + lerp(3.6, 2.4, u), lerp(1.7, 2.4, u), lerp(8.6, 9.6, u)], [x - 1.6, lerp(0.35, 0.5, u), 0]); }
    else { out.scene = U.scene; const q = t - tb, x = 4 + 0.5 * (1 - Math.exp(-q * 4)), u = easeInOut(range(t, tb, d)); U.tick(t + 4); T2.go(U.h, x, 0); mud(1 + q * 0.6, x, BED, 0, Math.exp(-q * 0.9)); bb(t * 0.8, T2.T.localToWorld(V(0.2, 2.4, 0)), { w: 1.3, h: 2.2 }); red.position.set(x + 3.6, BED + 2.6, 2.6); red.intensity = 16 * (0.55 + 0.45 * Math.sin(q * 6)); place(c, [x + lerp(8.6, 7.0, u), BED + lerp(1.4, 1.7, u), lerp(7.4, 6.2, u)], [x + 0.4, BED + 1.8, 0]); } addShake(c, t, 0.1, 6);
    return LOOK({ ao: t < tb, gfx: t < tb ? COUNT(H, '13 FEET', 'UNDER WATER') : HOOK(W, H, t - tb, t < tc ? 'IF IT<br>BREAKS DOWN' : 'THE CREW<br>COULD DROWN', '#ff6a3a') }); } }; return out;
}
// 6 it climbs out; 495 had the gear; the rest stand in front of a bridge
function s_out({ makeStage, W, H }) {
  const w = river(makeStage, { az: 2.2, seed: 6, clear: [[22, 0, 10], [18, 12, 13], [28, 8, 8]] }), w2 = river(makeStage, { az: 2.4, seed: 3, clear: [[-24, 0, 9], [-12, 14, 12], [24, 0, 9]] }), T = tig(w.scene), T2 = tig(w2.scene, { snork: 0 }); bridge(w2.scene).set(); const c = cam(44), d = D(6), t4 = WD('four@l7', 6, 0.42) - 0.12, tr = WD('rest@l7', 6, 0.72) - 0.15, tc = WD('but@l7', 6, 0.18) - 0.05, sp = spray(w.scene, 34, 7);
  const out = { scene: w.scene, camera: c, update(t) { TT = t; if (t < tr) { out.scene = w.scene; w.tick(t + 2); const x = 13.4 + easeOut(range(t, 0, tr + 0.6)) * 8.1, u = easeInOut(range(t, 0, tr)); T.go(hAt, x, 0, 0, 0.012 * Math.sin(t * 22)); sp(t, Math.min(x + 1.2, 16.2), 0.0, 0, 1.0 * (1 - range(x, 17, 20)) + 0.001, 1.9); place(c, [lerp(24.0, 30, u), lerp(3.7, 3.6, u), lerp(9.0, 9.6, u)], [lerp(15.2, 21.0, u), lerp(0.9, 2.0, u), 0]); addShake(c, t, 0.16, 7); }
    else { out.scene = w2.scene; w2.tick(t); const q = t - tr, u = easeInOut(range(t, tr, d)); T2.go(hAt, -25.0 + 1.6 * (1 - Math.exp(-q * 1.6)), 0); place(c, [lerp(-12.6, -11.8, u), lerp(4.2, 4.8, u), lerp(13.4, 14.6, u)], [-20.9, 1.5, 0]); addShake(c, t, 0.05, 7); }
    return LOOK({ gfx: t < tc ? HOOK(W, H, t + 0.1, 'IT WORKED', '#ffffff') : t < t4 ? HOOK(W, H, t - tc, 'BUT IT COST<br>TOO MUCH') : t < tr ? COUNT(H, '495', 'TIGERS HAD IT') : HOOK(W, H, t - tr, 'THE REST<br>NEED A BRIDGE') }); } }; return out;
}
const BUILD = [s_hook, s_bridge, s_seal, s_tube, s_flood, s_danger, s_out];
const cutsOf = i => i === 2 ? [WD('sealed@l3', 2, 0.32) - 0.15, WD('pumped@l3', 2, 0.62) - 0.15] : i === 5 ? [WD('break@l6', 5, 0.52) - 0.12] : i === 6 ? [WD('rest@l7', 6, 0.72) - 0.15] : [];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
