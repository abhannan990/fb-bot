// "Firefly": crews painted half the long 17-pounder barrel so the Firefly looked like an ordinary Sherman - Military Short (22 Dec 2026, real look, Normandy field).
// Facts: see witness/firefly/make.py. Models: M4 Sherman + M4 Sherman Firefly by barking_dogo (Sketchfab CC BY),
// WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dressed as a British tank crewman (khaki, clean tunic, black beret); Poly Haven CC0.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'wooden_military_crate', 'metal_jerrycan_green', 'tire_pump'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['sherman2', 'firefly']);
await loadPros(['pzgren'], { point: K('fb_point'), idle: Q('q_Idle_Loop'), look: K('kn_look'), talk: Q('q_Idle_Talking_Loop'), crouch: Q('q_Crouch_Idle_Loop') });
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
  const TS = tanks.map(([x, z, ry, ty]) => { const T = model(ty || 'sherman2'); T.position.set(x, hAt(x, z), z); T.rotation.y = ry || 0; sc.add(T); return T; });
  const put = (n, s, x, z, ry = 0) => { const p = prop(n, s); p.position.set(x, hAt(x, z), z); p.rotation.y = ry; sc.add(p); return p; };
  return { scene: sc, TS, TB: TS.map(tbox), put, hAt, key };
}
const LOOK = (o = {}) => ({ exposure: 1.15, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const NIGHT = (o = {}) => ({ exposure: 1.35, bloom: 0.6, ao: !globalThis.NOAO, film: 1, night: 0.75, ...o });
const KHAKI = [132, 112, 74];
const tommy = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: KHAKI, height: 1.76, beret: 0x15151a, ...o });
// countershading on the front half of the long barrel: white where the surface faces down, dark green where it faces up
function counter(T, b, x0) { T.updateMatrixWorld(true); const inv = T.matrixWorld.clone().invert(); const v = new THREE.Vector3(); const xa = x0 + 0.2, xb = b.max.x - 0.9; const bin = [[1e9, -1e9], [1e9, -1e9]];
  T.traverse(o => { if (!o.isMesh || o.isInstancedMesh) return; const P = o.geometry.attributes.position; const M = inv.clone().multiply(o.matrixWorld); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(M); if (v.y < 1.55) continue;
    const k = Math.abs(v.x - xa) < 0.35 ? 0 : Math.abs(v.x - xb) < 0.35 ? 1 : -1; if (k >= 0) { bin[k][0] = Math.min(bin[k][0], v.y); bin[k][1] = Math.max(bin[k][1], v.y); } } });
  const ya = (bin[0][0] + bin[0][1]) / 2, yb = (bin[1][0] + bin[1][1]) / 2, sl = (yb - ya) / (xb - xa); console.warn('barrel axis', ya, yb, bin);
  const U = { uK: { value: 0 }, uX0: { value: x0 }, uLen: { value: b.max.x - x0 }, uInv: { value: inv }, uV: { value: 0 }, uAx: { value: ya - sl * xa }, uSl: { value: sl } };
  T.traverse(o => { if (!o.isMesh || o.isInstancedMesh) return; const m = o.material = o.material.clone(); m.transparent = false; m.depthWrite = true; m.alphaTest = 0.5;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWc; varying vec3 vNc;').replace('#include <project_vertex>', '#include <project_vertex>\nvWc = (modelMatrix * vec4(transformed, 1.0)).xyz; vNc = normalize(mat3(modelMatrix) * objectNormal);');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uK; uniform float uV; uniform float uAx; uniform float uSl; uniform float uX0; uniform float uLen; uniform mat4 uInv; varying vec3 vWc; varying vec3 vNc;')
        .replace('#include <map_fragment>', `#include <map_fragment>
        vec3 lc = (uInv * vec4(vWc, 1.0)).xyz;
        float on = step(uX0, lc.x) * step(lc.x, uX0 + uLen * uK) * step(1.55, lc.y);
        float up = smoothstep(-0.3, 0.3, normalize(vNc).y);
        float reg = step(uX0, lc.x) * step(1.55, lc.y); vec3 ol = vec3(0.06, 0.08, 0.045);
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(ol, mix(vec3(0.82, 0.82, 0.78), ol, up), on), reg);`)
        .replace('#include <dithering_fragment>', '#include <dithering_fragment>\n{ vec3 lq = (uInv * vec4(vWc, 1.0)).xyz; float rg = step(uX0, lq.x) * step(lq.x, uX0 + uLen * uK) * step(1.55, lq.y); gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(0.78, 0.79, 0.75), rg * uV); }')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ vec3 lq = (uInv * vec4(vWc, 1.0)).xyz; float onN = step(uX0, lq.x) * step(1.55, lq.y); normal = normalize(mix(normal, normalize(vNormal) * faceDirection, onN)); }')
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.9, step(0.5, step(uX0, (uInv * vec4(vWc, 1.0)).x)));'); }; });
  return { sync() { T.updateMatrixWorld(true); U.uInv.value.copy(T.matrixWorld).invert(); }, set(k) { U.uK.value = k; }, fade(k) { U.uV.value = k; }, ax: x => U.uAx.value + U.uSl.value * x }; }
// what a German gunner saw: long-lens view through a round sight with a reticle
const RET = (W, H, k = 1, col = '#ff4a3a', cx = 0.5) => `<svg style="position:absolute;left:0;top:0;opacity:${k}" width="${W}" height="${H}"><g stroke="${col}" stroke-width="3" fill="none"><line x1="${W * cx}" y1="${H * 0.45 - W * 0.3}" x2="${W * cx}" y2="${H * 0.45 - 30}"/><line x1="${W * cx}" y1="${H * 0.45 + 30}" x2="${W * cx}" y2="${H * 0.45 + W * 0.3}"/><line x1="${W * cx - W * 0.3}" y1="${H * 0.45}" x2="${W * cx - 30}" y2="${H * 0.45}"/><line x1="${W * cx + 30}" y1="${H * 0.45}" x2="${W * cx + W * 0.3}" y2="${H * 0.45}"/>${[1, 2, 3].map(i => `<line x1="${W * cx - 12}" y1="${H * 0.45 + 30 + i * 28}" x2="${W * cx + 12}" y2="${H * 0.45 + 30 + i * 28}"/>`).join('')}</g></svg>`
  + `<div style="position:absolute;left:0;top:0;width:${W}px;height:${H}px;background:radial-gradient(circle at 50% 45%, rgba(0,0,0,0) ${W * 0.42}px, rgba(0,0,0,${0.85 * k}) ${W * 0.5}px)"></div>`;
// a column of Shermans on the field, the Firefly third in line (long gun)
const COL = [[-2, -10, 0, 'sherman2'], [-12, -10.4, 0, 'sherman2'], [-22, -9.7, 0, 'firefly'], [-32, -10, 0, 'sherman2']];
const colX = (t, i) => COL[i][0] + t * 1.6;
function column(makeStage, o = {}) { const w = field(makeStage, { az: o.az ?? 2.3, tanks: COL, flats: [[-40, -10, 8], [-26, -10, 8], [-12, -10, 8], [2, -10, 8], [8, -10, 8]], fog: 0.006 }); const FI = 2; const T = w.TS[FI], b = w.TB[FI];
  const P = counter(T, b, b.max.x - 1.75); P.set(o.paint ?? 0); return { ...w, FI, T, b, P }; }
const driveCol = (w, t) => { w.TS.forEach((T, i) => { const x = colX(t, i), z = COL[i][1]; T.position.set(x, w.hAt(x, z) + Math.sin(t * 9 + i) * 0.015, z); }); if (w.P) w.P.sync(); };
const sightCam = (c, w, t, tx) => { c.fov = 28; c.updateProjectionMatrix(); place(c, [tx - 5, 2.4, 22], [tx, 1.6, -10]); };

// 0 hook: through a German gunsight, the reticle slides along a column of Shermans and stops on the one with the long gun
function f_hook({ makeStage, W, H }) { const w = column(makeStage); const c = cam(9); const d = D(0);
  return { scene: w.scene, camera: c, update(t) { TT = t; driveCol(w, t); const lock = easeInOut(range(t, 0.1, 1.4)); const tx = lerp(colX(t, 0) + 0.5, colX(t, 2) + 1.5, lock); sightCam(c, w, t, tx);
    return LOOK({ gfx: RET(W, H, 1) + HOOK(W, H, t, 'WHY SHOOT<br>THIS ONE FIRST?') + (t > 1.5 ? TAG(c, W, H, w.T.localToWorld(V(w.b.max.x - 0.4, 2.0, 0)), 'LONG GUN', 40, -200, '#ff6a4a', 1.5) : '') }); } };
}
// 1 the Firefly up close: the huge 17-pounder, TIGER KILLER
function f_close({ makeStage, W, H }) { const w = column(makeStage, { az: 2.0 }); const c = cam(W > H ? 40 : 46); const d = D(1); const tt = WD('tiger@l2', 1, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; driveCol(w, t * 0.5 + 3); const m = w.T.localToWorld(V(mid(w.b), 0, 0)); const u = easeInOut(range(t, 0, d));
    place(c, [m.x + lerp(6.5, 5.4, u), lerp(1.6, 1.9, u), m.z + lerp(5.0, 4.0, u)], [m.x + 1.4, 1.6, m.z]); addShake(c, t, 0.35, 2);
    return LOOK({ gfx: TAG(c, W, H, w.T.localToWorld(V(w.b.max.x - 0.6, 2.0, 0)), 'FIREFLY', -40, -330, '#ffd400', 0.3) + (t > tt ? BIG(H, 'TIGER KILLER', t - tt, '#ffd84a') : '') }); } };
}
// 2 why it was picked out: an ordinary Sherman and the Firefly side by side, the extra barrel length lit red
function f_long({ makeStage, W, H }) { const w = field(makeStage, { az: 2.4, tanks: [[0, -3.0, 0, 'sherman2'], [0, 3.0, 0, 'firefly']] }); const c = cam(W > H ? 40 : 44); const d = D(2); const [bs, bf] = w.TB;
  return { scene: w.scene, camera: c, update(t) { TT = t; const u = easeInOut(range(t, 0, d)); place(c, [lerp(1.0, 1.6, u), lerp(10.5, 10.0, u), lerp(20, 19, u)], [1.3, 0.4, 0]); addShake(c, t, 0.25, 3);
    const z = 3.0, y = 2.05; return LOOK({ gfx: DIMS(c, W, H, V(bs.max.x, y, z), V(bf.max.x, y, z), 'LONGER GUN', '#ff6a4a', 0.5) + TAG(c, W, H, V(-1, 2.9, -3.0), 'NORMAL', -40, -140, '#ffffff', 0.2) + TAG(c, W, H, V(-1, 2.9, 3.0), 'FIREFLY', -40, 160, '#ffd400', 0.2) }); } };
}
const DIMS = (c, W, H, a, b, text, col, t0) => { c.updateMatrixWorld(true); const age = TT - t0; if (age < 0) return ''; const k = eo(age / 0.4); const P = v => { const p = v.clone().project(c); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; }; const [ax, ay] = P(a), [bx, by] = P(b);
  return `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${W}" height="${H}"><line x1="${ax}" y1="${ay + 26}" x2="${ax + (bx - ax) * k}" y2="${ay + 26 + (by - ay) * k}" stroke="${col}" stroke-width="9" stroke-linecap="round"/><line x1="${ax}" y1="${ay + 8}" x2="${ax}" y2="${ay + 44}" stroke="${col}" stroke-width="7"/></svg>`
    + `<div style="position:absolute;left:${Math.min(Math.max((ax + bx) / 2 - 170, 24), W * 0.85 - 340)}px;width:340px;top:${(ay + by) / 2 + 50}px;text-align:center;opacity:${eo((age - 0.3) / 0.3)};font:900 54px/1 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill">${text}</div>`; };
// 3 the trick: a crewman in a black beret paints the front half of the barrel
function f_paint({ makeStage, W, H }) { const w = field(makeStage, { az: 2.2, tanks: [[0, 0, 0, 'firefly']] }); const T = w.TS[0], b = w.TB[0]; const P = counter(T, b, b.max.x - 1.75); const c = cam(W > H ? 40 : 46); const d = D(3);
  const p = tommy(w.scene); const tp = WD('painted@l4', 3, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; const k = easeInOut(range(t, tp - 0.3, d)); P.set(k); const px = b.max.x - 1.75 + 1.75 * k;
    p.root.position.copy(T.localToWorld(V(px - 0.1, 0, 0.75))); p.pose('point', t, { from: 0.2, face: Math.PI });
    const u = easeInOut(range(t, 0, d)); place(c, [b.max.x + lerp(1.2, 0.6, u), lerp(1.7, 1.9, u), lerp(5.2, 4.6, u)], [b.max.x - 1.4, 1.7, 0]); addShake(c, t, 0.3, 4);
    return LOOK({ gfx: t > tp ? TAG(c, W, H, T.localToWorld(V(b.max.x - 1.75, 2.0, 0)), 'FRONT HALF', -40, -300, '#ffd400', tp) : '' }); } };
}
// 4 close on the barrel: white underneath, dark green on top
function f_two({ makeStage, W, H }) { const w = field(makeStage, { az: 2.4, tanks: [[0, 0, 0, 'firefly']] }); const T = w.TS[0], b = w.TB[0]; const P = counter(T, b, b.max.x - 1.75); P.set(1); const c = cam(W > H ? 40 : 40); const d = D(4);
  const tw = WD('white@l5', 4, 0.1), tg = WD('green@l5', 4, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; const u = easeInOut(range(t, 0, d)); const q = T.localToWorld(V(b.max.x - 0.9, 0, 0)); const ay = P.ax(b.max.x - 1.0); place(c, [q.x + lerp(1.2, 0.8, u), ay - 0.35, q.z + lerp(4.4, 3.8, u)], [q.x - 0.4, ay, 0]); addShake(c, t, 0.25, 5);
    return LOOK({ gfx: TAG(c, W, H, T.localToWorld(V(b.max.x - 0.8, P.ax(b.max.x - 0.8) - 0.06, 0.05)), 'WHITE BELOW', -40, 260, '#ffffff', tw) + TAG(c, W, H, T.localToWorld(V(b.max.x - 1.2, P.ax(b.max.x - 1.2) + 0.06, 0)), 'GREEN ON TOP', 40, -260, '#7dff8a', tg) }); } };
}
// 5 gunsight again: the painted half melts into the field, the gun looks short
function f_vanish({ makeStage, W, H }) { const w = column(makeStage, { paint: 1 }); const c = cam(9); const d = D(5); const tv = WD('vanish@l6', 5, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; driveCol(w, t + 8); w.P.fade(0.85 * easeInOut(range(t, tv - 0.4, tv + 0.6))); sightCam(c, w, t, colX(t + 8, 2) + 1.0); return LOOK({ gfx: RET(W, H, 1) + (t > tv ? BIG(H, 'SHORT GUN?', t - tv, '#ffffff') : '') }); } };
}
// 6 payoff = the hook again: the reticle slides along the column, passes the Firefly and moves on; hold
function f_end({ makeStage, W, H }) { const w = column(makeStage, { paint: 1 }); const c = cam(9); const d = D(6); const to = WD('ordinary@l7', 6, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; driveCol(w, t + 12); w.P.fade(0.85); const tx = lerp(colX(t + 12, 3) + 1.5, colX(t + 12, 2) + 1.5, easeInOut(range(t, 0.1, 2.2))); sightCam(c, w, t, tx);
    return LOOK({ gfx: RET(W, H, 1) + (t > to ? BIG(H, 'JUST A SHERMAN', t - to, '#ffd84a') : '') }); } };
}
const BUILD = [f_hook, f_close, f_long, f_paint, f_two, f_vanish, f_end];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
