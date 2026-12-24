// The Shermans that swam to D-Day: canvas screen, air tubes, two propellers. 741st Tank Battalion launched 29 far off Omaha Beach in high waves, 27 sank;
// Captain Ned Elder (743rd) had his tanks landed straight on the sand. Military Short (24 Dec 2026).
// Models: M4 Sherman (Sketchfab, CC BY, see reels3/tiger), WW2 soldier by britdawgmasterfunk (CC BY); Poly Haven CC0 sky/ground. Sea, canvas, propellers and landing craft are built in code.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { sea, screen, props, waveAt } from './sea.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'], texs: ['dry_ground_01', 'dry_ground_rocks'], models: [] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['sherman2']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { point: K('fb_point'), look: K('kn_look'), shake: K('bw_headshake'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), rub: K('fb_headrub'), shrug: K('fb_shrug'), wave: K('vb_point'), crouch: Q('q_Crouch_Idle_Loop'), lift: Q('q_PickUp_Table'), weld: K('cu_weld'), kneel: Q('q_Fixing_Kneeling') });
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

// 0 HOOK: a Sherman inside a canvas boat ploughs through the waves; we look down into it, then sink to the waterline
function s_hook({ makeStage, W, H }) {
  const w = base(makeStage); const S = sea(w.scene, { A: 0.75 }); const D0 = dd(w.scene), c = cam(42), d = D(0), tc = WD('canvas@l1', 0, 0.55), sp = spray(w.scene, 30);
  return { scene: w.scene, camera: c, update(t) { TT = t; const tt = t + 3, x = t * 1.7; S.tick(tt, x, 0); D0.sail(S, tt, x, 0); sp(tt, x + 3.3, S.h(x + 3.3, 0) + 0.1, 0, 0.9);
    const k = easeInOut(range(t, tc - 1.0, tc + 0.4)); place(c, [x + lerp(9.0, 10.8, k), lerp(10.2, 2.1, k), lerp(8.2, 9.2, k)], [x + 0.2, lerp(-0.2, 0.9, k), 0]); addShake(c, t, 0.25, 1);
    return LOOK({ ao: false, gfx: t < tc - 0.15 ? HOOK(W, H, t + 0.4, 'SWIMMING<br>TANK', '#ffffff') : HOOK(W, H, t - tc + 0.15, 'ONLY CANVAS<br>KEEPS IT UP') }); } };
}
// 1 the trick on dry sand: air fills the tubes, the canvas climbs, then it floats
function s_trick({ makeStage, W, H }) {
  const w = base(makeStage, { az: 1.6 }); const G = sand(w.scene, (x, z) => 0.05 * Math.sin(x * 0.9 + z * 0.3) * Math.min(1, Math.hypot(x, z) / 9) + Math.max(0, Math.hypot(x, z) - 26) * 0.09 + 0.012 * Math.sin(z * 6 + Math.sin(x)) ); const S = sea(w.scene, { A: 0.45 }); const T = dd(w.scene), c = cam(42), d = D(1), ta = WD('air@l2', 1, 0.45), tr = WD('rises@l2', 1, 0.6), tt = WD('thirty@l2', 1, 0.75) - 0.12, sp = spray(w.scene, 20);
  return { scene: w.scene, camera: c, update(t) { TT = t; const wet = t >= tt; G.visible = !wet; S.M.visible = wet; S.tick(t + 6); const fill = range(t, ta - 0.7, ta + 0.35), up = easeInOut(range(t, ta + 0.1, Math.min(tt - 0.1, tr + 0.75)));
    if (!wet) { T.T.position.set(0, 0, 0); T.T.rotation.set(0, 0, 0); T.C.set(up, 0, t * 0.3, { glow: fill * (1.6 + 0.4 * Math.sin(t * 9)), clear: 0.62 * fill * (1 - range(t, tt - 0.4, tt)) }); T.P.spin(0); const u = easeInOut(range(t, 0, tt)), a = lerp(0.95, 0.5, u); place(c, [Math.sin(a) * lerp(12.6, 14.6, u), lerp(3.6, 6.2, u), Math.cos(a) * lerp(12.6, 14.6, u)], [0, 1.6, 0]); addShake(c, t, 0.06, 2); T.T.updateMatrixWorld(true); }
    else { const q = t - tt, x = q * 1.5; T.sail(S, t + 6, x, 0); sp(t + 6, x + 3.3, S.h(x + 3.3, 0) + 0.05, 0, 0.6); place(c, [x + 8.2, 5.4 - q * 0.4, 11.0], [x, 0.6, 0]); addShake(c, t, 0.18, 2); } if (!wet) sp(t, 0, -50, 0, 0);
    return LOOK({ ao: !wet, gfx: wet ? HOOK(W, H, t - tt, '30 TONS<br>AND IT FLOATS') : t > ta - 0.5 ? HOOK(W, H, t - ta + 0.5, up > 0.25 ? 'CANVAS UP' : 'AIR TUBES FILL', up > 0.25 ? '#ffd84a' : '#7fd4ff') : HOOK(W, H, t + 0.2, 'THE TRICK', '#ffffff') }); } };
}
// 2 underwater at the stern: two propellers bite
function s_props({ makeStage, W, H }) {
  const w = under(makeStage); const T = dd(w.scene), c = cam(40), d = D(2), b1 = bubbles(w.scene, 130, 4), b2 = bubbles(w.scene, 130, 9), lamp = new THREE.PointLight(0xffe2b0, 26, 9, 1.6); w.scene.add(lamp);
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = t * 1.5; lamp.position.set(x - 5.6, -0.9, 1.6); w.tick(t + 2); T.sail(w.S, t + 2, x, 0); const e = z => T.T.localToWorld(V(-3.5, 0.62, z)); b1(t * 1.6, e(-0.62), { w: 0.35, h: 0.7, back: 3.2 }); b2(t * 1.6 + 0.3, e(0.62), { w: 0.35, h: 0.7, back: 3.2 }); const u = easeInOut(range(t, 0, d)), a = lerp(0.75, 0.42, u), r = lerp(6.6, 5.4, u); place(c, [x - 3.1 - Math.cos(a) * r, lerp(-1.9, -1.6, u), Math.sin(a) * r], [x - 2.4, -1.0, 0]); addShake(c, t, 0.12, 3);
    return LOOK({ ao: false, gfx: HOOK(W, H, t + 0.1, '2 PROPELLERS') }); } };
}
// 3 off Omaha: a string of tanks leaves the landing craft, far out, in high waves
function s_launch({ makeStage, W, H }) {
  const w = base(makeStage, { fog: 0.010, az: 2.7, sun: 1.3, bg: 0.7 }); const S = sea(w.scene, { A: 1.25, holes: 12 }); const c = cam(46), d = D(3), t2 = WD('three@l4', 3, 0.45) - 0.15, t3 = WD('waves@l4', 3, 0.72) - 0.2; const F = [dd(w.scene), dd(w.scene), dd(w.scene), dd(w.scene)], L = lct(w.scene), L2 = lct(w.scene); L.ramp(1); L2.ramp(0); const far = [[-4, -11], [7, -14], [-14, -8], [21, -15], [12, -21], [-6, -20], [-20, -18], [24, -3]].map(([x, z]) => { const C = screen(); C.set(1); C.g.rotation.order = 'YXZ'; w.scene.add(C.g); return { C, x, z }; }); const sp = F.slice(0, 3).map((_, i) => spray(w.scene, 18, 3 + i));
  return { scene: w.scene, camera: c, update(t) { TT = t; const tt = t + 11; S.tick(tt, 0, 0); const pos = [[8 + t * 1.3, 1.0], [-1.5 + t * 1.3, -3.4], [16 + t * 1.3, -7.5], [-9 + t * 1.3, 3.5]]; F.forEach((f, i) => { const [x, z] = pos[i]; f.sail(S, tt, x, z, { hole: i }); if (sp[i]) sp[i](tt + i * 0.4, x + 3.3, S.h(x + 3.3, z) + 0.15, z, 1.2); });
    far.forEach((q, i) => { const x = q.x + t * 1.3, z = q.z; const y = S.h(x, z), f = S.h(x + 2.4, z) - S.h(x - 2.4, z), l = S.h(x, z + 1.3) - S.h(x, z - 1.3); q.C.g.position.set(x, y - FLOAT, z); q.C.g.rotation.set(-l / 2.6 * 0.45, 0, f / 4.8 * 0.75); q.C.g.updateMatrixWorld(true); const o = q.C.g.localToWorld(V(0, FLOAT, 0)); S.hole(4 + i, o.x, o.z, 0); }); for (const [l, x, z] of [[L, -17, 3.5], [L2, -26, -13]]) { l.g.position.set(x, S.h(x - 12, z) * 0.5 + 0.2, z); l.g.rotation.z = (S.h(x, z) - S.h(x - 24, z)) / 40; l.g.rotation.x = 0.03 * Math.sin(tt * 0.8); }
    const s = SEG(t, [t3]); if (s === 0) { const u = easeInOut(range(t, 0, t3)); place(c, [lerp(23, 26, u), lerp(8.6, 10.6, u), lerp(19, 22, u)], [lerp(3, 1, u), 0.2, -1.5]); } else { const u = range(t, t3, d); const x = pos[0][0]; place(c, [x + 10.4, lerp(1.2, 1.6, u) + S.h(x + 10.4, 9.0) * 0.6, 9.0], [x + 0.2, 1.1, 1.0]); } addShake(c, t, 0.5, 4);
    return LOOK({ ao: false, gfx: t < t2 ? COUNT(H, '29', 'TANKS LAUNCHED', '#ffffff') : t < t3 ? COUNT(H, '3 MILES', 'FROM THE BEACH') : COUNT(H, '6 FEET', 'HIGH WAVES', '#ff6a3a') }); } };
}
// 4 the canvas folds, the sea pours in; under the water tank after tank sinks
function s_sink({ makeStage, W, H }) {
  const w = base(makeStage, { fog: 0.012, az: 2.7, sun: 1.2, bg: 0.68 }); const S = sea(w.scene, { A: 1.35 }); const U = under(makeStage, { floor: -13 }); const c = cam(44), d = D(4), tf = WD('folded@l5', 4, 0.2), t1 = WD('one@l5', 4, 0.32) + 0.12, tn = WD('twenty@l5', 4, 0.55) - 0.05; const A0 = dd(w.scene), sp = spray(w.scene, 40, 8); const B0 = [dd(U.scene), dd(U.scene), dd(U.scene)], bb = B0.map((_, i) => bubbles(U.scene, 90, 5 + i)); B0.forEach((b, i) => { b.ry = [0.5, -0.7, 2.4][i]; });
  const out = { scene: w.scene, camera: c, update(t) { TT = t; if (t < t1) { out.scene = w.scene; const tt = t + 5; S.tick(tt); const f = easeInOut(range(t, tf - 0.35, tf + 0.3)), sk = easeIn(range(t, tf + 0.05, t1 + 0.35)) * 2.4; A0.sail(S, tt, t * 0.8, 0, { fold: f, sunk: sk, dip: 0.12 * f, roll: 0.16 * f }); sp(tt * 1.3, t * 0.8, 0.5, 1.9, 0.5 + 1.8 * f, 2.6); place(c, [t * 0.8 + 8.0, 5.6, 10.2], [t * 0.8, 0.3, 0]); addShake(c, t, 0.9, 5); }
    else { out.scene = U.scene; const q = t - t1; U.tick(t); const P = [[0.4, -3.0, 0, 0], [-7.5, -1.6, -6, -0.9], [7, -5.0, -8, 1.4]]; B0.forEach((b, i) => { const [x, y, z, off] = P[i], v = Math.max(-1, q + off); b.T.position.set(x, Math.max(-13, y - 1.9 * v), z); b.T.rotation.set(0.35 * Math.sin(v * 0.6 + i), b.ry + v * 0.08, -0.42 - 0.08 * v); b.C.set(1, 0.95, t * 0.4); b.T.updateMatrixWorld(true); bb[i](t, b.T.position.clone().add(V(0, 1.6, 0)), { w: 2.2, h: 6 }); }); const u = easeOut(range(q, 0, d - t1)); place(c, [lerp(3.4, 2.6, u), lerp(-5.0, -7.4, u), lerp(16.5, 17.8, u)], [0.2, lerp(-4.0, -6.6, u), -1]); addShake(c, t, 0.12, 5); }
    const n = Math.round(lerp(1, 27, easeOut(range(t, t1, tn + 0.75)))); return LOOK({ ao: false, gfx: t < t1 ? (t > tf - 0.2 ? HOOK(W, H, t - tf + 0.2, 'CANVAS<br>FOLDS IN', '#ff6a3a') : '') : COUNT(H, String(n), 'TANKS SANK', '#ff6a3a') }); } }; return out;
}
// 5 Captain Elder at the rail of his landing craft: he looks at the sea and refuses to launch
function s_captain({ makeStage, W, H }) {
  const w = base(makeStage, { fog: 0.014, az: 0.9 }); const S = sea(w.scene, { A: 1.1 }); const L = lct(w.scene); L.ramp(0); const TS = [dd(w.scene, { plain: true }), dd(w.scene, { plain: true })]; const p = gi(w.scene, { h: 0.04 }); { const hm = p.B.Head.children.filter(o => o.isGroup || o.type === 'Group').at(-1); if (hm) { const up = V(0, 1, 0).applyQuaternion(p.B.Head.getWorldQuaternion(new THREE.Quaternion()).invert()).normalize(), k = 1 / p.B.Head.getWorldScale(V(1, 1, 1)).x; hm.position.addScaledVector(up, 0.045 * k); hm.rotateX(-0.16); } } const c = cam(38), d = D(5), tn = WD('said@l6', 5, 0.42) - 0.05, to = WD('tanks@l6', 5, 0.55) - 0.05;
  return { scene: w.scene, camera: c, update(t) { TT = t; const tt = t + 4; S.tick(tt, -8, 0); L.g.position.set(0, 0.25 + 0.12 * Math.sin(tt * 0.9), 0); L.g.rotation.set(0.025 * Math.sin(tt * 0.8), 0, 0.012 * Math.sin(tt * 0.7)); L.g.updateMatrixWorld(true); const y0 = L.g.position.y; TS.forEach((q, i) => { q.T.position.set(-6 - i * 7.4, y0 + 0.36, -0.6); q.T.rotation.z = L.g.rotation.z; q.T.updateMatrixWorld(true); });
    const px = -9.5, pz = 4.05, py = y0 + 2.70, s = SEG(t, [to]); const face = s ? 1.35 : 0.35; p.root.rotation.y = 0; p.pose(s ? 'point' : 'idle', s ? t - to + 0.5 : t, { face }); { const hs = s ? 0 : Math.sin(clamp((t - tn + 0.1) / 1.1) * Math.PI * 4) * 0.42; p.B.Head.rotateY(hs + (t < tn && !s ? 0.22 : 0)); p.B.Head.rotateX(-0.10); } p.root.position.set(px, py, pz); p.root.updateMatrixWorld(true);
    if (!s) { const u = easeInOut(range(t, 0, to)); place(c, [px + lerp(1.7, 1.3, u), py + 1.28, pz + lerp(3.6, 2.7, u)], [px - 0.05, py + 1.42, pz - 0.3]); } else { const u = easeOut(range(t, to, d)); place(c, [px - lerp(5.2, 5.8, u), py + 3.0, pz + lerp(3.0, 3.4, u)], [px + 4.2, py + 0.1, pz - 2.4]); } addShake(c, t, 0.12, 6);
    return LOOK({ ao: false, gfx: t < tn ? HOOK(W, H, t + 0.2, 'ONE CAPTAIN<br>LOOKED', '#ffffff') : !s ? HOOK(W, H, t - tn, 'HE SAID NO') : HOOK(W, H, t - to, 'LAND THEM<br>ON THE SAND') }); } };
}
// 6 the beach: his Shermans roll through the surf onto the sand
function s_beach({ makeStage, W, H }) {
  const w = omaha(makeStage); const c = cam(44), d = D(6), th = WD('his@l7', 6, 0.4) - 0.1; const TS = [dd(w.scene, { plain: true }), dd(w.scene, { plain: true }), dd(w.scene, { plain: true })], L = lct(w.scene); L.ramp(1); const trk = [0, 1].map(() => { const g = new THREE.Group(); for (const z of [-0.98, 0.98]) { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64; const q = cv.getContext('2d'); q.fillStyle = 'rgba(40,32,20,.55)'; q.fillRect(4, 0, 56, 64); q.fillStyle = 'rgba(20,15,8,.6)'; q.fillRect(6, 8, 52, 16); q.fillRect(6, 40, 52, 16); const tx = new THREE.CanvasTexture(cv); tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(1, 60); const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 18), new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6 })); m.rotation.set(-Math.PI / 2, 0, -Math.PI / 2, 'XYZ'); m.position.set(-9, 0.06, z); m.receiveShadow = true; m.userData.noClip = true; g.add(m); } w.scene.add(g); return g; }); const D2 = dd(w.scene), sp = [0, 1, 2].map(i => spray(w.scene, 22, 4 + i));
  return { scene: w.scene, camera: c, update(t) { TT = t; const tt = t + 2; w.tick(tt); const s = SEG(t, [th]); L.g.position.set(-13.5, 0.25, 0.5); L.g.visible = s > 0; TS.forEach((q, i) => { q.T.visible = s > 0; const x = [4.5, -3.0, -10.5][i] + Math.max(0, t - th) * 1.7, z = [0.4, 2.0, 0.2][i]; const y = Math.max(w.hAt(x, z), i === 2 ? -0.7 : -9), y1 = w.hAt(x + 2, z), y2 = w.hAt(x - 2, z); q.T.position.set(x, y, z); q.T.rotation.set(0, -0.03, Math.atan2(y1 - y2, 4)); q.T.updateMatrixWorld(true); if (trk[i]) { trk[i].visible = s > 0; trk[i].position.set(x, slopeY(x), z); trk[i].rotation.z = Math.atan(0.065); } const wet = s > 0 && w.hAt(x + 2.6, z) < 0.15 ? 1 : 0; sp[i](tt + i * 0.3, x + 2.7, 0.05, z, wet * 0.8 || 0.001, 1.3); });
    D2.T.visible = s === 0; if (!s) { const x = -23 + t * 1.8; D2.sail(w.S, tt, x, 0, {}); const g = w.hAt(x, 0); if (D2.T.position.y < g) { D2.T.position.y = g; D2.T.updateMatrixWorld(true); } sp[0](tt, x + 3.3, 0.1, 0, 0.8); place(c, [x + 10.6, 2.6, 8.8], [x + 0.4, 0.9, 0]); } else { w.S.hole(0, 0, 0, 0, 0); const u = easeInOut(range(t, th, d)); place(c, [lerp(18, 21.5, u), lerp(3.6, 4.8, u), lerp(9.4, 11.2, u)], [lerp(3.6, 8.2, u), 0.9, 0.6]); } addShake(c, t, 0.14, 7);
    return LOOK({ ao: s > 0, gfx: !s ? COUNT(H, '2', 'SWAM<br>ALL THE WAY', '#ffffff') : HOOK(W, H, t - th, 'HIS DROVE<br>ONTO THE SAND') }); } };
}
const BUILD = [s_hook, s_trick, s_props, s_launch, s_sink, s_captain, s_beach];
const cutsOf = i => i === 1 ? [WD('thirty@l2', 1, 0.75) - 0.12] : i === 3 ? [WD('waves@l4', 3, 0.72) - 0.2] : i === 4 ? [WD('one@l5', 4, 0.32) + 0.12] : i === 5 ? [WD('tanks@l6', 5, 0.55) - 0.05] : i === 6 ? [WD('his@l7', 6, 0.4) - 0.1] : [];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
