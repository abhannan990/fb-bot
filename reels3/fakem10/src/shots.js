// Germany dressed Panthers up as American M10 tank destroyers for the Battle of the Bulge: sheet-metal turret and nose, olive paint, white stars. The wheels, tracks and gun tip gave it away;
// at Malmedy (21 Dec 1944) one was burned by a bazooka, four were knocked out, none reached the Meuse. Military Short (24 Dec 2026).
// Models: Panther G by brow.wes (Sketchfab, CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) as GIs and German crew; Poly Haven CC0 ground/sky/trees. The disguise is built in code from the US intelligence report.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'], texs: ['snow_02', 'forest_ground_04'], models: ['fir_tree_01', 'pine_tree_01', 'rock_07', 'rock_09', 'dead_tree_trunk', 'shrub_04'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['panther']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { point: K('fb_point'), look: K('kn_look'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), rub: K('fb_headrub'), shrug: K('fb_shrug'), wave: K('vb_point'), crouch: Q('q_Crouch_Idle_Loop'), lift: Q('q_PickUp_Table'), weld: K('cu_weld'), kneel: Q('q_Fixing_Kneeling') });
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


// ================= the Ardennes, December 1944: patchy snow on frozen mud, fir woods in the fog =================
function ardennes(makeStage, { flats = [[0, 0, 14]], az = 2.2, fog = 0.026, seed = 4, near = 20, dusk = 0 } = {}) {
  const sc = makeStage({ shadowSize: 16, sunDir: [-6, 5, 4], sun: 1.6 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xf4f0e8); key.intensity = 1.7;
  realSky(sc, 'kloofendal_overcast_puresky_2k', { az, bg: 0.9, env: 0.8, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd0d8e4); h.groundColor.set(0x7a7468); h.intensity = 0.5; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.5; });
  const c = key.shadow.camera; c.left = c.bottom = -16; c.right = c.top = 16; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4;
  terrain(sc, { a: 'snow_02', b: 'forest_ground_04', tint: 0xdfe4ea, tintB: 0x9a8e7c, rep: 3.2, amp: 0.6, flat: flats, craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(0xc2c7cb, fog); const hAt = sc.userData.heightAt || (() => 0); const rn = RN(seed + 11); const clr = flats.map(([x, z, r]) => [x, z, r - 1]);
  for (let i = 0; i < 90; i++) { const a = rn() * Math.PI * 2, r = near + 4 + rn() * 38, x = Math.cos(a) * r, z = Math.sin(a) * r; if (sc.userData.keep && sc.userData.keep(x, z)) continue; const tr = cardTree(i % 3 ? 'fir_tree_01' : 'pine_tree_01', 9 + rn() * 9, 0x7e8c7c); tr.position.set(x, hAt(x, z) - 0.2, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  scatter(sc, ['rock_07', 'rock_09', 'shrub_04'], 26, { area: [-26, 26, -22, 22], size: [0.25, 0.9], clear: clr, seed: seed + 5, sink: 0.35, tilt: 0.5, tintC: 0x9a968c });
  const sn = snowfall(sc, [0, 0, 0], { n: 900, r: 20, h: 9, size: 0.045, seed: 2 }); sn.material.opacity = 0.6;
  return { scene: sc, hAt, key, tick(t) { sn.position.set((t * 0.7) % 4 - 2, -((t * 0.6) % 2), 0); } };
}
const LOOK = (o = {}) => ({ exposure: 1.12, bloom: 0.35, ao: !globalThis.NOAO, film: 1, night: 0.1, ...o });
const OD = [92, 96, 62], FG = [86, 88, 80];
const at = (w, p, x, z, face, y) => { p.root.position.set(x, y ?? w.hAt(x, z), z); p.root.rotation.y = 0; p.face = face; };   // pose() turns the body itself
const gi = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: OD, height: 1.76 + (o.h || 0), helmet: 'm1', ...o });

// ================= the disguise =================
// olive paint over the Panther: uniform k 0 = German dark yellow, 1 = US olive drab
function paint(T) { const U = { value: 1 }; T.traverse(o => { if (!o.isMesh) return; const nm = o.material.name || ''; const trk = /26/.test(nm); const m = o.material = o.material.clone(); m.metalness = trk ? 0.25 : 0.05; m.roughness = Math.max(0.72, m.roughness ?? 0.8); if (trk) { m.color.set(0x4a443c); m.metalnessMap = null; }
    m.onBeforeCompile = sh => { sh.uniforms.uOD = U; sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uOD;').replace('#include <map_fragment>', `#include <map_fragment>
      ${trk ? '' : 'float lm = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15)); vec3 od = vec3(0.105, 0.115, 0.05) * (0.55 + 2.2 * lm); vec3 dy = vec3(0.42, 0.33, 0.16) * (0.45 + 2.0 * lm); diffuseColor.rgb = mix(dy, od, uOD);'}`); }; m.needsUpdate = true; }); return U; }
const ODTEX = (() => { let t; return () => t || (t = noiseTex('#5a5c3a', '#45482c', { seed: 14, blobs: 1300, rep: 1, streak: 1 })); })();
const starTex = (() => { let t; return () => { if (t) return t; const cv = document.createElement('canvas'); cv.width = cv.height = 512; const g = cv.getContext('2d'); g.translate(256, 262); g.fillStyle = '#e9e7dc'; g.beginPath();
  for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 94 : 246; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.globalCompositeOperation = 'destination-out'; const rn = RN(5); for (let i = 0; i < 260; i++) { g.globalAlpha = 0.12 + rn() * 0.35; g.beginPath(); g.arc((rn() - 0.5) * 500, (rn() - 0.5) * 500, 1 + rn() * 5, 0, 7); g.fill(); }
  t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }; })();
const textTex = s => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 160; const g = cv.getContext('2d'); g.fillStyle = '#e2e0d4'; g.font = '900 130px "Courier New", monospace'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 256, 84); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; };
// flat plate from 3-4 corners (counter-clockwise seen from outside), 3 cm thick
function plate(pts, th = 0.03) { const n = pts[1].clone().sub(pts[0]).cross(pts[2].clone().sub(pts[0])).normalize(), k = pts.length, P = [], uv = [], ix = []; const u = pts[1].clone().sub(pts[0]).normalize(), v = n.clone().cross(u);
  const add = (a, b, c) => { for (const p of [a, b, c]) { P.push(p.x, p.y, p.z); const q = p.clone().sub(pts[0]); uv.push(q.dot(u) / 2.2, q.dot(v) / 2.2); } }; const lo = pts.map(p => p.clone().addScaledVector(n, -th));
  for (let i = 1; i < k - 1; i++) { add(pts[0], pts[i], pts[i + 1]); add(lo[0], lo[i + 1], lo[i]); } for (let i = 0; i < k; i++) { const j = (i + 1) % k; add(pts[i], lo[i], lo[j]); add(pts[i], lo[j], pts[j]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: ODTEX(), roughness: 0.82, metalness: 0.08 })); m.castShadow = m.receiveShadow = true; m.userData.noClip = true; m.userData.n = n;
  // weld bead along the edges
  const bm = new THREE.MeshStandardMaterial({ color: 0x4a4c30, roughness: 0.75, metalness: 0.2 }); pts.forEach((p, i) => { const q = pts[(i + 1) % k], L = p.distanceTo(q); const c = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, L, 6), bm); c.position.copy(p).lerp(q, 0.5); c.quaternion.setFromUnitVectors(V(0, 1, 0), q.clone().sub(p).normalize()); c.userData.noClip = true; m.add(c); }); return m; }
function decal(tex, pos, n, up, w, h = w) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.85, polygonOffset: true, polygonOffsetFactor: -4 })); const z = n.clone().normalize(), x = up.clone().cross(z).normalize(), y = z.clone().cross(x);
  m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); m.position.copy(pos).addScaledVector(z, 0.012); m.receiveShadow = true; m.userData.noClip = true; return m; }
function fakeM10(w, x, z, ry, { no = 'B 7' } = {}) {
  const T = model('panther'); T.position.set(x, w.hAt(x, z), z); T.rotation.y = ry; w.scene.add(T); T.updateMatrixWorld(true); const U = paint(T); T.traverse(o => { if (!o.isMesh) return; o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (bb.max.y - T.position.y > 2.545 || /^Box(036|165)_/.test(o.name)) { o.layers.disableAll(); o.userData.noClip = true; } });   // cupola removed, as on the real ones
  const G = new THREE.Group(); T.add(G); const parts = []; const add = (m, k) => { m.userData.k = k; G.add(m); parts.push(m); return m; };
  const S = (pts, k, dec) => { for (const s of [1, -1]) { let q = pts.map(p => V(p[0], p[1], p[2] * s)); if (s < 0) q.reverse(); const m = add(plate(q), k + (s < 0 ? 0.04 : 0)); if (dec) dec(m, s, m.userData.n); } };
  const C = (pts, k, dec) => { const m = add(plate(pts.map(p => V(...p))), k); if (dec) dec(m, m.userData.n); };
  const up = V(0, 1, 0), st = starTex();
  // hull: sloped side armour like an M10, flat skirts above the tracks, false nose, false tail
  S([[-3.3, 1.2, 1.68], [2.55, 1.2, 1.68], [2.2, 1.83, 1.28], [-3.1, 1.83, 1.28]], 0.0, (m, s, n) => { m.add(decal(st, V(-0.2, 1.51, 1.485 * s), n, up, 0.62)); m.add(decal(textTex('US 1-29'), V(-1.9, 1.5, 1.49 * s), n, up, 0.95, 0.3)); });
  S([[-3.3, 0.98, 1.68], [2.95, 0.98, 1.68], [2.55, 1.2, 1.68], [-3.3, 1.2, 1.68]], 0.05);
  C([[2.2, 1.83, 1.28], [2.55, 1.2, 1.68], [2.55, 1.2, -1.68], [2.2, 1.83, -1.28]], 0.3);
  C([[2.55, 1.2, 1.68], [3.62, 1.02, 1.62], [3.62, 1.02, -1.62], [2.55, 1.2, -1.68]], 0.32);
  C([[2.3, 1.80, 0.86], [3.6, 1.06, 0.86], [3.6, 1.06, -0.86], [2.3, 1.80, -0.86]], 0.36, (m, n) => { m.add(decal(st, V(2.95, 1.43, 0), n, V(-1, 0.4, 0).normalize(), 0.72)); });
  S([[2.3, 1.80, 0.86], [2.55, 1.2, 0.86], [3.6, 1.06, 0.86]], 0.38);
  { const N = 5; for (let i = 0; i < N; i++) { const a0 = 0.35 - i * 0.42, a1 = a0 - 0.42; const p = a => [3.36 + Math.cos(a) * 0.3, 0.92 + Math.sin(a) * 0.34]; const [x0, y0] = p(a0), [x1, y1] = p(a1); C([[x0, y0, 0.86], [x1, y1, 0.86], [x1, y1, -0.86], [x0, y0, -0.86]], 0.4 + i * 0.02); } }   // rounded cast nose
  C([[-3.1, 1.83, -1.28], [-3.42, 0.8, -1.3], [-3.42, 0.8, 1.3], [-3.1, 1.83, 1.28]], 0.45);
  // turret: tall sloped slab walls, wedge at the back, closed roof, false gun shield
  const b = [[1.3, 1.0], [0.45, 1.34], [-1.5, 1.16]], t = [[0.95, 0.92], [0.35, 1.0], [-1.95, 0.86]], y0 = 1.8, y1 = 2.68;
  S([[b[1][0], y0, b[1][1]], [b[0][0], y0, b[0][1]], [t[0][0], y1, t[0][1]], [t[1][0], y1, t[1][1]]], 0.5);
  S([[b[2][0], y0, b[2][1]], [b[1][0], y0, b[1][1]], [t[1][0], y1, t[1][1]], [t[2][0], y1, t[2][1]]], 0.55, (m, s, n) => { m.add(decal(st, V(-0.62, 2.24, 1.165 * s), n, up, 0.7)); });
  C([[b[2][0], y0, -b[2][1]], [b[2][0], y0, b[2][1]], [t[2][0], y1, t[2][1]], [t[2][0], y1, -t[2][1]]], 0.62);
  C([[t[0][0], y1, t[0][1]], [t[0][0], y1, -t[0][1]], [t[1][0], y1, -t[1][1]], [t[1][0], y1, t[1][1]]], 0.7);
  C([[t[1][0], y1, t[1][1]], [t[1][0], y1, -t[1][1]], [t[2][0], y1, -t[2][1]], [t[2][0], y1, t[2][1]]], 0.72, (m, n) => m.add(decal(st, V(-1.25, y1, 0), n, V(1, 0, 0), 0.9)));
  const sh = [[1.42, 1.86], [1.56, 2.2], [1.3, 2.66]];
  C([[sh[0][0], sh[0][1], 0.92], [sh[0][0], sh[0][1], -0.92], [sh[1][0], sh[1][1], -0.92], [sh[1][0], sh[1][1], 0.92]], 0.8); C([[sh[1][0], sh[1][1], 0.92], [sh[1][0], sh[1][1], -0.92], [sh[2][0], sh[2][1], -0.92], [sh[2][0], sh[2][1], 0.92]], 0.82);
  S([[1.0, 1.86, 0.92], [1.42, 1.86, 0.92], [1.56, 2.2, 0.92], [1.3, 2.66, 0.92], [0.9, 2.66, 0.92]], 0.84);
  C([[1.3, 2.66, 0.92], [1.3, 2.66, -0.92], [0.9, 2.66, -0.92], [0.9, 2.66, 0.92]], 0.86);
  // open split hatch on the roof
  const hm = new THREE.MeshStandardMaterial({ color: 0x3e4128, roughness: 0.8, side: THREE.DoubleSide }); const hole = new THREE.Mesh(new THREE.CircleGeometry(0.33, 28), new THREE.MeshBasicMaterial({ color: 0x050505 })); hole.rotation.x = -Math.PI / 2; hole.position.set(-0.45, y1 + 0.015, 0.3); hole.userData.noClip = true; const lids = [];
  for (const s of [1, -1]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.03, 24, 1, false, s > 0 ? 0 : Math.PI, Math.PI), hm); const g = new THREE.Group(); g.position.set(-0.45 + 0, y1 + 0.03, 0.3); l.castShadow = true; l.userData.noClip = true; g.add(l); G.add(g); lids.push([g, l, s]); } G.add(hole);
  const lid = k => lids.forEach(([g, l, s]) => { g.position.x = -0.45 + s * 0.33; l.position.x = -s * 0.33; g.rotation.z = -s * k * 1.75; }); lid(0); hole.visible = false; const hatchY = y1;
  T.userData.b = tbox(T);
  const xm = xrayMat(0x5ab8ff, 0.32, 0.03); parts.forEach(p => p.traverse(o => { if (o.isMesh) o.userData.m0 = o.material; }));
  return { T, G, U, parts, lid: k => { lid(k); hole.visible = k > 0.05; }, hatch: V(-0.45, hatchY, 0.3),
    ghost(on) { parts.forEach(p => p.traverse(o => { if (o.isMesh) o.material = on ? xm : o.userData.m0; })); lids.forEach(l => { l[0].visible = !on; }); },
    build(k) { parts.forEach(p => { const u = clamp((k * 1.25 - p.userData.k) / 0.22), q = 1 - easeOut(u); p.visible = u > 0; p.position.copy(p.userData.n).multiplyScalar(q * 2.6).add(V(0, q * 0.6, 0)); p.rotation.x = q * 0.5 * (p.userData.n.z || 0.3); }); lids.forEach(l => { l[0].visible = k > 0.95; }); },
    char(k) { T.traverse(o => { if (o.isMesh && o.material.color && !o.material.transparent) { o.userData.c0 = o.userData.c0 || o.material.color.clone(); o.material = o.material.clone(); o.material.color.copy(o.userData.c0).multiplyScalar(1 - k); } }); } };
}
// German commander standing in the turret hatch; up = how far he is out
function commander(w, F) { const p = makePro(w.scene, { who: 'pzgren', hue: FG, height: 1.76, helmet: 'own' }); return { p, set(t, up, face = 0, clip = 'idle') { const h = F.T.localToWorld(F.hatch.clone()); const f = F.T.rotation.y + Math.PI / 2 + face; p.root.rotation.y = 0; p.pose(clip, t, { face: f }); p.root.position.set(h.x, h.y - lerp(1.75, 0.86, up), h.z); p.root.visible = up > 0.02; p.root.updateMatrixWorld(true); } }; }
// 2.36-inch bazooka on the right shoulder
function bazooka(w, p) { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x4a4c30, roughness: 0.6, metalness: 0.35 }), wd = new THREE.MeshStandardMaterial({ color: 0x6a4a2c, roughness: 0.8 });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 1.4, 20, 1, true), m); m.side = THREE.DoubleSide; tube.rotation.x = Math.PI / 2; g.add(tube); for (const z of [0.69, -0.69]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.038, 0.006, 8, 20), m); r.position.z = z; g.add(r); }
  const st = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.14, 0.05), wd); st.position.set(0, -0.09, 0.1); g.add(st); const st2 = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.16), wd); st2.position.set(0, -0.08, -0.16); g.add(st2); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); w.scene.add(g);
  return { g, aim(target) { const hd = p.face; const lat = V(Math.cos(hd), 0, -Math.sin(hd)); for (const [n, a] of [['Spine1', -0.22], ['Neck', -0.42], ['Head', -0.42]]) { const b = p.B[n]; if (!b) continue; const wq = b.getWorldQuaternion(new THREE.Quaternion()).premultiply(new THREE.Quaternion().setFromAxisAngle(lat, a)); b.quaternion.copy(b.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(wq)); b.updateMatrixWorld(true); } p.root.updateMatrixWorld(true); const hp = p.headPos(); const rt = V(Math.cos(hd), 0, -Math.sin(hd)); g.position.copy(hp).addScaledVector(rt, -0.17).add(V(0, -0.02, 0)).add(V(Math.sin(hd), 0, Math.cos(hd)).multiplyScalar(0.12)); g.lookAt(target); g.updateMatrixWorld(true); p.rig.reach('RightHand', g.localToWorld(V(-0.02, -0.1, 0.12)), 10); p.rig.reach('LeftHand', g.localToWorld(V(0.03, -0.07, 0.42)), 10); p.root.updateMatrixWorld(true); }, tip() { return g.localToWorld(V(0, 0, 0.7)); } }; }
// flame tongue sprite (from the frost reel)
let FT = null; const flameTex = () => { if (FT) return FT; const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128; const g = cv.getContext('2d');
  // teardrop tongue: white-yellow root, orange body, red tip fading out; soft edge
  const gr = g.createLinearGradient(0, 128, 0, 0); gr.addColorStop(0, 'rgba(255,246,200,1)'); gr.addColorStop(0.25, 'rgba(255,196,70,1)'); gr.addColorStop(0.6, 'rgba(255,110,20,.9)'); gr.addColorStop(1, 'rgba(190,40,10,0)');
  g.filter = 'blur(4px)'; g.fillStyle = gr; g.beginPath(); g.moveTo(32, 4); g.bezierCurveTo(44, 40, 58, 78, 50, 104); g.bezierCurveTo(44, 124, 20, 124, 14, 104); g.bezierCurveTo(6, 78, 20, 40, 32, 4); g.fill(); FT = new THREE.CanvasTexture(cv); FT.colorSpace = THREE.SRGBColorSpace; return FT; };
const smk = (w, p, o = {}) => smoke(w.scene, p.toArray(), { n: 8, r: 0.5, h: 1.6, size: 1.6, color: 0x8a8680, op: 0.28, ...o });
const drift = (sm, t, sp = 0.3, h = 2, op = 0.3) => sm.children.forEach(s => { const f = (t * sp + s.userData.k) % 1; s.position.y = s.userData.base.y + f * h; s.material.opacity = op * (1 - f); });
const plume = (sm, t, k, wind = -2.2) => sm.children.forEach(s => { s.userData.z = s.userData.z || s.scale.x; const f = (t * 0.28 + s.userData.k) % 1, b = s.userData.base; s.material.fog = false; s.position.set(b.x + f * f * wind, b.y + f * 5, b.z); s.scale.setScalar(s.userData.z * (0.7 + f * 2.6)); s.material.opacity = 0.6 * k * Math.min(1, f * 6) * (1 - f) ** 1.3; });   // dark column that widens and leans with the wind
const roll = (F, w, x, z, t) => { F.T.position.set(x, w.hAt(x, z) + 0.012 * Math.sin(t * 17), z); F.T.rotation.z = 0.006 * Math.sin(t * 5.3); F.T.updateMatrixWorld(true); };
const COUNT = (H, n, label, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 150px/1 Lab;color:${col};-webkit-text-stroke:8px #000;paint-order:stroke fill">${n}</div><div style="position:absolute;left:0;right:0;top:${H * 0.08 + 150}px;text-align:center;font:900 60px/1 Lab;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill">${label}</div>`;

// 0 HOOK: the "American" tank rolls at us out of the fog, stars everywhere; the hatch opens and a German rises out of it
function s_hook({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 15]] }); const F = fakeM10(w, -4, 0, 0); const cm = commander(w, F); const c = cam(W > H ? 34 : 42), d = D(0), tb = WD('but@l1', 0, 0.62), tg = WD('german@l1', 0, 0.85);
  const ex = smk(w, V(-8, 1.4, 0), { n: 10, color: 0x6a6864 });
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const x = -4 + t * 1.15; roll(F, w, x, 0, t); ex.position.x = x + 4; drift(ex, t, 0.4, 2);
    const u = easeOut(range(t, tb - 0.25, tb + 0.7)); F.lid(easeOut(range(t, tb - 0.35, tb + 0.15))); cm.set(t, u, -0.55);
    const k = easeInOut(range(t, tb - 0.4, tb + 0.5)); place(c, [x + lerp(12.5, 10.2, easeOut(range(t, 0, tb))) - k * 5.6, lerp(1.7, 3.2, k), lerp(8.2, 7.2, easeOut(range(t, 0, tb))) - k * 2.6], [x + lerp(1.5, -0.3, k), lerp(1.5, 2.55, k), 0.1 * k]); addShake(c, t, 0.14, 1);
    return LOOK({ gfx: t < tb - 0.1 ? HOOK(W, H, t + 0.4, 'AMERICAN<br>TANK?', '#ffffff') : HOOK(W, H, t - tb + 0.1, 'GERMAN<br>CREW', '#ff6a3a') });
  } };
}
// 1 the Panther underneath: the disguise turns to glass and the dark-yellow Panther shows
function s_panther({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 15]], seed: 5, az: 1.9 }); const F = fakeM10(w, 0, 0, 0); const c = cam(W > H ? 34 : 42), d = D(1), tp = WD('panther@l2', 1, 0.2), td = WD('december@l2', 1, 0.5);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const on = t > tp - 0.05 && t < td + 1.6; F.ghost(on); F.U.value = on ? 0 : 1; const u = easeInOut(range(t, 0, d)), a = lerp(0.95, 0.35, u), r = lerp(14.0, 12.8, u);
    place(c, [Math.sin(a + 0.35) * r, lerp(2.6, 3.4, u), Math.cos(a + 0.35) * r], [1.2, 1.25, 0]); addShake(c, t, 0.08, 2);
    return LOOK({ gfx: (t > tp - 0.05 && t < td - 0.1 ? HOOK(W, H, t - tp + 0.05, 'GERMAN<br>PANTHER') : '') + (t >= td - 0.1 ? HOOK(W, H, t - td + 0.1, 'BATTLE OF THE BULGE<br>DECEMBER 1944'.replace('BATTLE OF THE BULGE', '<span style="font-size:54px">BATTLE OF THE BULGE</span>'), '#ffffff') : ''), flash: Math.abs(t - tp) < 0.06 ? [180, 220, 255, 0.35] : null });
  } };
}
// 2 the workshop: plates fly in and lock on, a welder at the nose
function s_build({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 15]], seed: 6, az: 2.4, near: 15 }); const F = fakeM10(w, 0, 0, 0); const c = cam(W > H ? 34 : 42), d = D(2), ts = WD('sheet@l3', 2, 0.4), ta = WD('american@l3', 2, 0.75);
  const p = makePro(w.scene, { who: 'pzgren', hue: FG, height: 1.76, helmet: 'none' }); p.root.visible = false; const spk = [V(1.4, 2.0, 0.76), V(2.5, 1.25, 1.66), V(-0.6, 1.83, 1.3)].map((v, i) => sparkBurst(w.scene, F.T.localToWorld(v), V(0.4, 0.5, 1), { n: 46, len: 0.9, seed: 4 + i }));
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const k = easeInOut(range(t, 0.1, ta + 0.1)); F.build(k); F.U.value = range(t, ta - 0.6, ta + 0.2); F.parts.forEach(m => { m.material.color.setRGB(...(t < ta - 0.6 ? [1.5, 1.5, 1.75] : [lerp(1.5, 1, F.U.value), lerp(1.5, 1, F.U.value), lerp(1.75, 1, F.U.value)])); m.children.forEach(q => { if (q.material.transparent) q.visible = F.U.value > 0.6; }); });
    spk.forEach((s, i) => s.set(t > 0.5 + i * 0.4 && t < ta + 0.2 ? ((t + i * 0.23) % 0.7) : -1)); const u = easeInOut(range(t, 0, d)), a = lerp(0.3, 0.95, u); place(c, [Math.sin(a) * 13.2, lerp(4.2, 3.2, u), Math.cos(a) * 13.8], [1.0, 1.35, 0]); addShake(c, t, 0.08, 3);
    return LOOK({ gfx: t < ta - 0.1 ? (t > ts - 0.2 ? HOOK(W, H, t - ts + 0.2, 'THIN<br>SHEET METAL') : '') : HOOK(W, H, t - ta + 0.1, 'FAKE AMERICAN<br>TANK DESTROYER', '#ffffff').replace('68px', '60px') });
  } };
}
// 3 the plan on a map: from the German line, past the US lines, to the river Meuse
const LL = (lon, lat) => [60 + (lon - 4.55) / (6.55 - 4.55) * 600, 330 + (50.78 - lat) / (50.78 - 49.92) * 400];
const PT = a => a.map(p => LL(...p).map(v => v.toFixed(1)).join(',')).join(' L');
function s_map({ makeStage, W, H }) {
  const sc = makeStage({}); const c = cam(40); const d = D(3), tl = WD('past@l4', 3, 0.3), tb = WD('bridges@l4', 3, 0.7);
  const meuse = [[4.72, 49.95], [4.82, 50.14], [4.91, 50.26], [4.87, 50.38], [4.87, 50.47], [5.05, 50.49], [5.24, 50.52], [5.42, 50.6], [5.57, 50.64], [5.68, 50.92], [5.7, 50.9]], front = [[6.22, 50.72], [6.2, 50.58], [6.32, 50.48], [6.38, 50.36], [6.2, 50.2], [6.13, 50.06], [6.25, 49.92], [6.35, 49.85]], route = [[6.5, 50.36], [6.3, 50.36], [6.03, 50.4], [5.75, 50.42], [5.45, 50.48], [5.28, 50.51]];
  const br = [[5.24, 50.52], [4.87, 50.47], [4.91, 50.26]], M = LL(6.03, 50.43);
  return { scene: sc, camera: c, update(t) { place(c, [0, 2, 6], [0, 1, 0]); const k = easeInOut(range(t, 0.35, tb)), z = lerp(1.0, 1.06, easeInOut(range(t, 0, d))), L = 700; const pulse = 1 + 0.18 * Math.sin(t * 7);
    const svg = `<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,#e2d5b0,#b9a677 78%);"></div><svg style="position:absolute;left:0;top:0;transform:scale(${z});transform-origin:360px 520px" width="720" height="1280" viewBox="0 0 720 1280">`
      + `<path d="M${PT(front)} L760,790 L760,240 Z" fill="#7a2a20" opacity=".28"/><path d="M${PT(front)}" fill="none" stroke="#8a2a1e" stroke-width="9" stroke-dasharray="20 9"/>`
      + `<path d="M${PT(meuse)}" fill="none" stroke="#2f6ea3" stroke-width="16" stroke-linejoin="round" stroke-linecap="round"/><path d="M${PT(meuse)}" fill="none" stroke="#7fb4dc" stroke-width="6" stroke-linejoin="round"/>`
      + `<path d="M${PT(route)}" fill="none" stroke="#c22a18" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" pathLength="${L}" stroke-dasharray="${L}" stroke-dashoffset="${L * (1 - k)}"/>`
      + br.map(p => { const [x, y] = LL(...p), s = t > tb - 0.1 ? pulse * eo((t - tb + 0.1) / 0.25) : 0; return `<g transform="translate(${x},${y}) scale(${s})"><circle r="25" fill="#ffd84a" stroke="#111" stroke-width="5"/><path d="M-14,6 Q0,-14 14,6 M-14,6 V11 M0,-4 V11 M14,6 V11" fill="none" stroke="#111" stroke-width="4"/></g>`; }).join('')
      + `<circle cx="${M[0]}" cy="${M[1]}" r="9" fill="#111"/><text x="${M[0] - 6}" y="${M[1] - 24}" text-anchor="middle" font-family="Lab" font-weight="900" font-size="30" fill="#111">MALMEDY</text>`
      + `<text x="215" y="590" font-family="Lab" font-weight="900" font-size="32" fill="#1d4c74">RIVER MEUSE</text><text x="400" y="700" text-anchor="middle" font-family="Lab" font-weight="900" font-size="40" fill="#3f4a22" opacity="${t > tl - 0.3 ? 1 : 0.55}">US ARMY</text><text transform="translate(672,652) rotate(-90)" text-anchor="middle" font-family="Lab" font-weight="900" font-size="38" fill="#7a1f14">GERMANY</text></svg>`;
    return { exposure: 1, gfx: svg + HOOK(W, H, t + 0.2, t > tb - 0.1 ? 'GRAB THE<br>BRIDGES' : 'THE PLAN', '#ffd84a') };
  } };
}
// 4 the three giveaways: wheels, wide tracks, gun tip (a cut on each word)
function s_tells({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 15]], seed: 8, az: 1.8 }); const F = fakeM10(w, 0, 0, 0); const c = cam(W > H ? 34 : 42), d = D(4), a = WD('wheels@l5', 4, 0.45) - 0.12, b = WD('wide@l5', 4, 0.62) - 0.12, e = WD('tip@l5', 4, 0.86) - 0.3;
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const s = SEG(t, [a, b, e]);
    if (s === 0) { const u = range(t, 0, a); place(c, [lerp(11.6, 10.8, u), 2.4, lerp(9.4, 8.6, u)], [1.3, 1.2, 0]); }
    if (s === 1) { const u = range(t, a, b); place(c, [lerp(-0.6, 0.6, u), 0.6, 5.2], [lerp(-0.6, 0.6, u) + 0.1, 0.45, 1.4]); }
    if (s === 2) { const u = range(t, b, e); place(c, [lerp(6.8, 6.2, u), 0.75, lerp(2.7, 2.4, u)], [3.0, 0.75, 1.0]); }
    if (s === 3) { const u = range(t, e, d); place(c, [lerp(7.6, 7.0, u), 2.35, lerp(2.7, 2.2, u)], [4.6, 2.15, 0]); }
    addShake(c, t, 0.05, 5); const g = [HOOK(W, H, t + 0.2, '3 THINGS<br>GAVE IT AWAY', '#ffffff'), COUNT(H, '1', 'THE WHEELS'), COUNT(H, '2', 'WIDE TRACKS'), COUNT(H, '3', 'THE GUN TIP')][s];
    return LOOK({ gfx: g + (s === 3 ? TAG(c, W, H, F.T.localToWorld(V(5.0, 2.19, 0.08)), 'PANTHER GUN', -60, 190, '#ff6a3a', e + 0.2) : '') });
  } };
}
// 5 Malmedy: a lieutenant behind a bank fires a bazooka into the engine at the back; it burns
function s_baz({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 15]], seed: 9, az: 2.5, fog: 0.032 }); const F = fakeM10(w, 0, -3, 0); const c = cam(W > H ? 34 : 42), d = D(5), fire = WD('hit@l6', 5, 0.35), hit = fire + 0.35;
  const p = gi(w.scene, { grip: 1.15 }), gx = -7.2, gz = 4.6; const stop = 0.6; const eng = () => F.T.localToWorld(V(-2.7, 1.7, 0.5)); const B0 = bazooka(w, p);
  const bank = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.MeshStandardMaterial({ color: 0xcfd3d8, roughness: 1 })); bank.scale.set(1.6, 0.5, 0.9); bank.position.set(gx + 1.2, w.hAt(gx, gz) - 0.12, gz - 1.0); bank.receiveShadow = true; bank.userData.noClip = true;
  const fl = muzzle(w.scene, V(0, 0, 0), V(0, 0, 1), 0.5), back = smk(w, V(0, 1.2, 0), { n: 8, r: 0.3, h: 0.4, size: 0.7, color: 0xb8b6b0 }); const tr = tracer(w.scene, V(0, 1, 0), V(1, 1, 0), 0xffc060, 1.6); const bm = boom(w.scene, V(0, 1, 0), 0.8, 9); const sm = smk(w, V(0, 0, 0), { n: 46, r: 0.35, h: 0.3, size: 0.9, color: 0x3a3733, op: 0.4 }), fr = [...Array(16).keys()].map(i => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex(), depthWrite: false, toneMapped: false, transparent: true })); w.scene.add(s); return s; }); const L = new THREE.PointLight(0xff7a30, 0, 9, 1.6); w.scene.add(L);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); const x = -1.6 + Math.min(t, hit + 0.25) * 1.0; roll(F, w, x, -3, t < hit ? t : 0); const e = eng(); const face = Math.atan2(e.x - gx, e.z - gz); at(w, p, gx, gz, face); p.pose('crouch', t, { face }); p.root.position.set(gx, w.hAt(gx, gz), gz); p.root.updateMatrixWorld(true); B0.aim(e); const tip = B0.tip();
    fl.g.position.copy(tip); fl.set(t > fire && t < fire + 0.1 ? 1 : 0); back.position.set(gx - Math.sin(face) * 0.9, 0.1, gz - Math.cos(face) * 0.9); back.visible = t > fire; drift(back, Math.max(0, t - fire) * 1.0, 0.5, 1.0, 0.3 * (1 - range(t, fire + 0.4, fire + 1.8)));
    const k = range(t, fire, hit); if (t > fire && t < hit) { const q = tr.l.geometry.attributes.position; const A = tip.clone().lerp(e, Math.max(0, k - 0.2)), Z = tip.clone().lerp(e, k); q.setXYZ(0, A.x, A.y, A.z); q.setXYZ(1, Z.x, Z.y, Z.z); q.needsUpdate = true; tr.l.visible = true; } else tr.l.visible = false;
    bm.g.position.copy(e).add(V(0, -0.9, 0)); bm.set(t - hit); bm.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) o.visible = false; }); const bk = range(t, hit + 0.15, hit + 1.0); sm.position.copy(e); sm.visible = bk > 0; plume(sm, t, bk); fr.forEach((s, i) => { const f = 0.75 + 0.2 * Math.sin(t * (9 + i % 5) + i * 2) + 0.12 * Math.sin(t * 23 + i), h = (0.9 + 0.5 * ((i * 7) % 5) / 5) * f * bk; s.position.copy(e).add(V(((i * 37) % 16) / 16 * 1.3 - 0.75, h * 0.42 - 0.08, ((i * 11) % 16) / 16 * 1.3 - 1.0)); s.scale.set(0.42 * bk + 0.001, h + 0.001, 1); s.material.rotation = Math.sin(t * 4 + i) * 0.12; s.material.opacity = 0.92; s.visible = bk > 0; }); L.position.copy(e).add(V(0, 0.8, 0.6)); L.intensity = bk * (14 + 4 * Math.sin(t * 23));
    const cut = t > fire + 0.17, prof = !cut && t > fire - 1.05; if (prof) { const u = range(t, fire - 1.05, fire + 0.2), fx = Math.sin(face), fz = Math.cos(face), rx = -fz, rz = fx; const R = lerp(3.5, 3.1, u); place(c, [gx + rx * R + fx * 0.9, 1.25, gz + rz * R + fz * 0.9], [gx + fx * 0.32, 1.12, gz + fz * 0.32]); } else if (!cut) { const u = range(t, 0, hit); place(c, [gx - lerp(1.9, 1.6, u), 1.55, gz + lerp(3.9, 3.5, u)], [lerp(-5.0, -4.7, u), 1.2, 0]); } else { const u = easeOut(range(t, fire + 0.17, d)); place(c, [x - lerp(8.2, 7.2, u), lerp(2.6, 3.0, u), lerp(4.8, 4.0, u)], [x - 1.4, 1.9, -3]); }
    addShake(c, t, t > hit && t < hit + 0.5 ? 0.6 : 0.09, 6); return LOOK({ gfx: t < fire ? HOOK(W, H, t + 0.2, 'MALMEDY<br>21 DEC 1944', '#ffffff') : (t > hit + 0.2 ? HOOK(W, H, t - hit - 0.2, 'ENGINE HIT', '#ff6a3a') : '') });
  } };
}
// 6 the end: the burnt fake in the snow, stars still on it, GIs walking around it
function s_end({ makeStage, W, H }) {
  const w = ardennes(makeStage, { flats: [[0, 0, 16]], seed: 10, az: 1.7, fog: 0.03 }); const F = fakeM10(w, 0, 0, 0); F.char(0.68); const c = cam(W > H ? 34 : 42), d = D(6), tr = WD('not@l7', 6, 0.45);
  const g1 = gi(w.scene), g2 = gi(w.scene, { h: 0.05 }); const sm = smk(w, F.T.localToWorld(V(-2.0, 1.8, 0)), { n: 46, r: 0.3, h: 0.3, size: 0.8, color: 0x4a4744, op: 0.4 });
  return { scene: w.scene, camera: c, update(t) { TT = t; w.tick(t); plume(sm, t, 1, 1.6); at(w, g1, 1.6, 3.2, 3.0); g1.pose('point', t + 0.6, { face: 3.0 }); at(w, g2, 2.9, 3.0, 3.6); g2.pose('look', t, { face: 3.6 });
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(8, 9.6, u), lerp(1.9, 2.6, u), lerp(9.5, 11.4, u)], [1.0, 1.35, 0]); addShake(c, t, 0.06, 7);
    return LOOK({ gfx: t < tr - 0.1 ? COUNT(H, '4', 'KNOCKED OUT') : COUNT(H, '0', 'REACHED<br>THE RIVER', '#ff6a3a') });
  } };
}
const BUILD = [s_hook, s_panther, s_build, s_map, s_tells, s_baz, s_end];
const cutsOf = i => i === 4 ? [WD('wheels@l5', 4, 0.45) - 0.12, WD('wide@l5', 4, 0.62) - 0.12, WD('tip@l5', 4, 0.86) - 0.3] : i === 5 ? [WD('hit@l6', 5, 0.35) - 1.05, WD('hit@l6', 5, 0.35) + 0.17] : [];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
