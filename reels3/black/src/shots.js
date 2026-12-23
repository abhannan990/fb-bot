// Why German tank crews wore black: oil and petrol stains did not show; the black beret hid a padded crash helmet (dropped 1941) - Military Short (23 Dec 2026).
// Models: Panther by brow.wes (Sketchfab CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) re-dyed black / field grey with insignia painted out; Poly Haven CC0 ground/sky/plants.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k', 'kloofendal_overcast_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['panther']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
await loadPros(['pzgren'], { point: K('fb_point'), look: K('kn_look'), idle: Q('q_Idle_Loop'), talk: Q('q_Idle_Talking_Loop'), pour: K('ic_pour'), laugh: K('tk_laugh'), rub: K('fb_headrub'), shrug: K('fb_shrug'), grin: K('fb_holdgrin') });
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
const BLACK = [34, 33, 31], FGREY = [112, 116, 104];
const crew = (sc, o = {}) => fixBeret(makePro(sc, { who: 'pzgren', hue: o.grey ? FGREY : BLACK, height: 1.76 + (o.h || 0), helmet: o.beret === false ? 'none' : 'm1', beret: o.beret === false ? undefined : 0x141416, beretY: 0.1, ...o }));
function fixBeret(p) { const cr = beretOf(p); if (!cr) return p; cr.scale.multiply(V(1.35, 1.25, 1.35)); cr.rotation.z = 0.12; cr.position.y += cr.scale.y * 0.25; cr.parent.children.forEach(o => { if (o !== cr && o.material && o.material.metalness > 0.5) o.visible = false; }); return p; }
const beretOf = p => { const out = []; p.B.Head.traverse(o => { if (o.isMesh && o.userData.noClip && o.geometry.type === 'SphereGeometry' && o.material.color && o.material.color.getHex() === 0x141416) out.push(o); }); return out[0]; };
// the padded crash helmet inside the beret: a glowing padded shell (x-ray reveal)
function padShell(p) { const cr = beretOf(p); if (!cr) return null; const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x4fc8ff, emissiveIntensity: 1.2, transparent: true, opacity: 0, depthWrite: false, depthTest: false, toneMapped: false });
  const sh = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m); g.add(sh);
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 6, 40), m); r.rotation.x = Math.PI / 2; const k = 0.2 + i * 0.22; r.position.y = k; r.scale.setScalar(Math.sqrt(1 - k * k) * 1.02); g.add(r); }
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1.01, 0.05, 6, 40, Math.PI), m); r.rotation.y = i * Math.PI / 4; g.add(r); }
  const sx = cr.scale.x * 0.6; g.scale.set(sx, sx * 0.62, sx); g.position.copy(cr.position).add(V(0, -cr.scale.y * 0.9, 0)); g.traverse(o => { o.userData.noClip = true; o.renderOrder = 10; }); cr.parent.add(g);
  return { set(k) { m.opacity = 0.7 * k; cr.material.depthWrite = k < 0.5; } }; }
// oil stains on a man's chest: dark glossy blotches stuck to the chest bone (they read on grey, vanish on black)
function stains(p, n = 6, seed = 3, src = null) { const rn = RN(seed); const ch = chestB(p); p.root.updateMatrixWorld(true);
  const c0 = chest(p); const fw = V(Math.sin(p.root.rotation.y), 0, Math.cos(p.root.rotation.y)), rt = V(fw.z, 0, -fw.x); const list = [];
  const dm = new THREE.MeshStandardMaterial({ color: 0x1a140a, roughness: 0.1, metalness: 0.5 });
  for (let i = 0; i < n; i++) { const dx = (rn() - 0.5) * 0.3, dy = (rn() - 0.55) * 0.42; const pt = c0.clone().addScaledVector(rt, dx).add(V(0, dy, 0)).addScaledVector(fw, 0.155 - 1.6 * dx * dx - 0.3 * Math.max(0, -dy) * Math.max(0, -dy));
    const m = new THREE.Mesh(new THREE.CircleGeometry(1, 18), new THREE.MeshStandardMaterial({ color: 0x15120b, roughness: 0.12, metalness: 0.45 }));
    const r = 0.025 + rn() * 0.035; m.scale.set(r * (1 + rn() * 0.7), r, 1); m.position.copy(pt); m.lookAt(pt.clone().add(fw)); m.rotateZ(rn() * 3); m.userData.noClip = true; ch.attach(m); m.userData.r = m.scale.clone(); list.push(m);
    const d = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), dm); d.userData.noClip = true; d.visible = false; p.root.parent.add(d); m.userData.drop = d; m.userData.pt = pt; }
  return { set(k) { list.forEach((m, i) => { const ti = i / n, q = clamp((k - ti) * n); m.visible = q > 0; m.scale.copy(m.userData.r).multiplyScalar(Math.max(0.01, Math.min(1, q * 1.5)));
    const d = m.userData.drop; const f = clamp((k - ti + 0.35 / n * 2) / (0.7 / n)); d.visible = !!src && f > 0 && f < 1 && q <= 0.05; if (d.visible) { d.position.copy(src).lerp(m.userData.pt, f); d.position.y += Math.sin(f * Math.PI) * 0.35; } }); } }; }
// a leaking fuel drum (code), with a spout point to spray from
function drum(sc, x, y, z) { const m = new THREE.MeshStandardMaterial({ map: noiseTex('#3c4030', '#2a2c22', { seed: 6, blobs: 700, rep: 2 }), roughness: 0.55, metalness: 0.4 }); const g = new THREE.Group();
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.29, 0.88, 24), m); c.position.y = 0.44; c.castShadow = true; g.add(c); for (const h of [0.2, 0.68]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.295, 0.015, 6, 30), m); r.rotation.x = Math.PI / 2; r.position.y = h; g.add(r); }
  const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.06, 10), m); sp.position.set(0.12, 0.9, 0.1); g.add(sp); const pud = new THREE.Mesh(new THREE.CircleGeometry(0.6, 24), new THREE.MeshStandardMaterial({ color: 0x0e0c08, roughness: 0.05, metalness: 0.6 })); pud.rotation.x = -Math.PI / 2; pud.position.set(0.3, 0.012, 0.25); pud.scale.set(1.3, 0.8, 1); g.add(pud);
  g.position.set(x, y, z); g.traverse(o => { o.userData.noClip = true; }); sc.add(g); return { g, spout: () => g.localToWorld(V(0.12, 0.95, 0.1)) }; }
// a jerrycan in the hand
function can() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ map: noiseTex('#4a4c3a', '#34362a', { seed: 4, blobs: 600, rep: 2 }), roughness: 0.6, metalness: 0.3 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.46, 0.34), m); b.castShadow = true; g.add(b); const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.08, 10), m); sp.position.set(0, 0.27, 0.12); g.add(sp);
  g.traverse(o => { o.userData.noClip = true; }); return g; }
// a stream + droplets of fuel (dark amber, glossy)
function pourFX(sc) { const g = new THREE.Group(); sc.add(g); const m = new THREE.MeshStandardMaterial({ color: 0x3a2a10, roughness: 0.1, metalness: 0.5, transparent: true, opacity: 0.85 }); const ds = [];
  for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.012 + (i % 5) * 0.004, 8, 6), m); d.userData.k = i / 40; d.userData.v = V((Math.sin(i * 7.1)) * 0.6, 0.4 + (i % 7) * 0.12, (Math.cos(i * 3.3)) * 0.6); g.add(d); ds.push(d); }
  return { set(t, at, on) { ds.forEach(d => { const a = ((t * 1.4 + d.userData.k) % 1) * 0.6; d.visible = on; d.position.copy(at).addScaledVector(d.userData.v, a).add(V(0, -4.9 * a * a, 0)); }); } }; }
// a washing line with black jackets flapping
function jacket(col) { const s = new THREE.Shape(); s.moveTo(-0.16, 0); s.lineTo(-0.2, -0.02); s.lineTo(-0.44, -0.08); s.lineTo(-0.46, -0.2); s.lineTo(-0.24, -0.18); s.lineTo(-0.22, -0.5); s.lineTo(0.22, -0.5); s.lineTo(0.24, -0.18); s.lineTo(0.46, -0.2); s.lineTo(0.44, -0.08); s.lineTo(0.2, -0.02); s.lineTo(0.16, 0); s.lineTo(0.06, -0.08); s.lineTo(-0.06, -0.08); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelEnabled: false, curveSegments: 2 }); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: noiseTex(col, col === '#16161a' ? '#222228' : '#5c6054', { seed: 2, blobs: 500, rep: 2 }), roughness: 0.9, side: THREE.DoubleSide })); m.castShadow = true;
  const grp = new THREE.Group(); grp.add(m); const bm = new THREE.MeshStandardMaterial({ color: 0x8a8a80, metalness: 0.6, roughness: 0.4 });
  for (const x of [-0.07, 0.07]) for (let r = 0; r < 3; r++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.014, 8, 6), bm); b.position.set(x, -0.18 - r * 0.1, 0.025); grp.add(b); }
  grp.traverse(o => { o.userData.noClip = true; }); return grp; }
function washLine(sc, a, b, cols) { const line = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, a.clone().lerp(b, 0.5).add(V(0, -0.25, 0)), b), 30, 0.008, 5), new THREE.MeshStandardMaterial({ color: 0xd8d0b8, roughness: 0.8 })); sc.add(line);
  const js = cols.map((c, i) => { const k = (i + 1) / (cols.length + 1); const p = a.clone().lerp(b, k).add(V(0, -0.25 * 4 * k * (1 - k), 0)); const J = jacket(c); const piv = new THREE.Group(); piv.position.copy(p); piv.lookAt(p.clone().add(V(-(b.z - a.z), 0, b.x - a.x))); piv.add(J); sc.add(piv); return piv; });
  return { set(t) { js.forEach((j, i) => { j.children[0].rotation.x = 0.12 + 0.18 * Math.sin(t * 2.2 + i * 1.3); }); } }; }
const pz = (w, x, z, ry) => { const T = model('panther'); T.position.set(x, w.hAt(x, z), z); T.rotation.y = ry; w.scene.add(T); T.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.color) m.color.multiplyScalar(0.8); }); }); return T; };
const chestB = p => p.B.Spine1 || p.B.Spine || p.B.LowerBack; const chest = p => p.B.Neck.getWorldPosition(V(0, 0, 0)).add(V(0, -0.24, 0));
const at = (w, p, x, z, face) => { p.root.position.set(x, w.hAt(x, z), z); p.root.rotation.y = face; };

// 0 HOOK: a crewman in black in front of his Panther; WHY BLACK?
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 14]] }); const T = pz(w, -1, -4.5, 0.25); const p = crew(w.scene); at(w, p, 0.6, 0.6, 0.35); const c = cam(W > H ? 34 : 40); const d = D(0);
  const tb = WD('black@l1', 0, 0.45);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose('idle', t, { face: 0.35 });
    const u = easeOut(range(t, 0, 1.2)), v = easeInOut(range(t, 1.2, d)); const hp = p.headPos();
    place(c, [hp.x + lerp(4.5, 1.9, u) + v * 0.3, lerp(0.6, 1.35, u), hp.z + lerp(5.5, 3.2, u) + v * 0.3], [hp.x - 0.2, hp.y - lerp(0.9, 0.45, u), hp.z]); addShake(c, t, 0.15, 1);
    return LOOK({ gfx: HOOK(W, H, t, 'WHY<br>BLACK?') + (t > tb ? TAG(c, W, H, chest(p), 'ALL BLACK', 150, -40, '#ffd400', tb) : '') });
  } };
}
// 1 oil and petrol: at the back of the Panther a fuel drum sprays; stains land on his chest one by one
function s_oil({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.4, flats: [[0, 0, 14]], seed: 5 }); pz(w, -1.2, -3.6, 0.1); const p = crew(w.scene); at(w, p, 0, 0, 0.15); p.pose('idle', 0, { face: 0.15 }); const Dm = drum(w.scene, 0.75, w.hAt(0.75, 0.55), 0.55); const st = stains(p, 7, 5, Dm.spout()); const c = cam(W > H ? 34 : 40); const d = D(1);
  const to = WD('oil@l2', 1, 0.3), te = WD('everything@l2', 1, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose(t > te ? 'shrug' : 'idle', t > te ? t - te : t, { face: 0.15 }); st.set(range(t, to - 0.2, te + 0.2));
    const hp = p.headPos(); const u = easeInOut(range(t, 0, d)); place(c, [hp.x + lerp(0.9, 0.6, u), hp.y - 0.35, hp.z + lerp(2.6, 2.1, u)], [hp.x + 0.15, hp.y - 0.55, hp.z]); addShake(c, t, 0.12, 2);
    return LOOK({ gfx: t > to ? TAG(c, W, H, chest(p).add(V(0, -0.05, 0.15)), 'OIL + PETROL', -60, -260, '#ffd400', to) : '' });
  } };
}
// 2 grey vs black: two crewmen side by side, same oil stains; on grey they show, on black they vanish
function s_compare({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.2, flats: [[0, 0, 14]], seed: 7 }); pz(w, 0.5, -6, 0.4); const a = crew(w.scene, { grey: true, beret: false, helmet: 'none' }), b = crew(w.scene, { h: 0.02 }); at(w, a, -0.5, 0, 0.12); at(w, b, 0.5, 0, -0.12);
  a.pose('idle', 0, { face: 0.12 }); b.pose('idle', 0, { face: -0.12 }); const sa = stains(a, 8, 9), sb = stains(b, 8, 9); sa.set(1); sb.set(1); const c = cam(W > H ? 34 : 40); const d = D(2);
  const tg = WD('grey@l3', 2, 0.15), tn = WD('nobody@l3', 2, 0.65);
  return { scene: w.scene, camera: c, update(t) { TT = t; a.pose('idle', t, { face: 0.12 }); b.pose('talk', t, { face: -0.12 });
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-0.2, 0.15, u), 1.25, lerp(3.4, 3.0, u)], [0, 1.05, 0]); addShake(c, t, 0.12, 3);
    return LOOK({ gfx: (t > tg ? TAG(c, W, H, chest(a).add(V(0, 0.05, 0.12)), 'GREY', -80, -230, '#ffffff', tg) : '') + (t > tg + 0.9 ? TAG(c, W, H, chest(b).add(V(0, 0.05, 0.12)), 'BLACK', 80, -230, '#ffd400', tg + 0.9) : '') + (t > tn ? HOOK(W, H, t - tn, 'STAINS<br>HIDDEN', '#ffffff') : '') });
  } };
}
// 3 the beret x-ray: under the black wool, a padded crash helmet
function s_beret({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 14]], seed: 8 }); pz(w, -2, -5, 0.6); const p = crew(w.scene); at(w, p, 0, 0, 0.25); p.pose('idle', 0, { face: 0.25 }); const X = padShell(p); const c = cam(W > H ? 30 : 34); const d = D(3);
  const tp = WD('padded@l4', 3, 0.4), ts = WD('steel@l4', 3, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose(t > ts - 0.3 ? 'rub' : 'idle', t > ts - 0.3 ? t - ts + 0.3 : t, { face: 0.25 }); X && X.set(range(t, tp - 0.3, tp + 0.2) * (1 - range(t, d - 0.5, d)));
    const hp = p.headPos(); const u = easeInOut(range(t, 0, d)); place(c, [hp.x + lerp(0.9, 0.7, u), hp.y + lerp(0.15, 0.22, u), hp.z + lerp(1.5, 1.15, u)], [hp.x, hp.y + 0.02, hp.z]); addShake(c, t, 0.08, 4);
    return LOOK({ gfx: t > tp ? TAG(c, W, H, hp.clone().add(V(0, 0.16, 0)), 'PADDED HELMET', -40, -170, '#7fd8ff', tp) : '' });
  } };
}
// 4 1941: the beret alone on an ammo crate by the tank (x-ray glow inside), DROPPED 1941
function beretProp() { const g = new THREE.Group(); const cl = new THREE.MeshStandardMaterial({ color: 0x141416, roughness: 0.95, transparent: true });
  const cr = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), cl); cr.scale.set(0.17, 0.06, 0.17); cr.position.y = 0.09; g.add(cr);
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.105, 0.012, 8, 40), new THREE.MeshStandardMaterial({ color: 0x1c1610, roughness: 0.6 })); band.rotation.x = Math.PI / 2; band.position.y = 0.04; g.add(band);
  const m = new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x4fc8ff, emissiveIntensity: 1.2, transparent: true, opacity: 0, depthWrite: false, depthTest: false, toneMapped: false });
  const sh = new THREE.Mesh(new THREE.SphereGeometry(0.1, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), m); sh.scale.y = 0.75; sh.position.y = 0.04; g.add(sh);
  for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.006, 6, 40), m); r.rotation.x = Math.PI / 2; const k = 0.25 + i * 0.25; r.position.y = 0.04 + k * 0.075; r.scale.setScalar(Math.sqrt(1 - k * k)); g.add(r); }
  g.traverse(o => { o.userData.noClip = true; o.castShadow = o.material !== m; if (o.material === m) o.renderOrder = 10; }); cl.transparent = false; return { g, set(k) { m.opacity = 0.7 * k; } }; }
function s_drop({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.3, flats: [[0, 0, 14]], seed: 9 }); pz(w, 0.6, -3.2, -0.3); const y0 = w.hAt(0, 0);
  const cm = new THREE.MeshStandardMaterial({ map: noiseTex('#6a5a3c', '#54462e', { seed: 3, blobs: 800, rep: 2 }), roughness: 0.85 }); const box = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.45, 0.45), cm); box.position.set(0, y0 + 0.225, 0); box.castShadow = box.receiveShadow = true; w.scene.add(box);
  const bp = beretProp(); bp.g.position.set(0, y0 + 0.45, 0); bp.g.rotation.z = 0.08; w.scene.add(bp.g); const c = cam(W > H ? 30 : 34); const d = D(4);
  const td = WD('dropped@l5', 4, 0.35), ty = WD('forty-one@l5', 4, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; bp.set(0.6 + 0.4 * Math.sin(t * 3)); bp.g.rotation.y = t * 0.25;
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(0.9, 0.6, u), y0 + lerp(1.05, 0.95, u), lerp(1.5, 1.15, u)], [0, y0 + 0.5, 0]); addShake(c, t, 0.08, 5);
    return LOOK({ gfx: (t > td ? TAG(c, W, H, V(0, y0 + 0.58, 0), 'DROPPED', 120, -40, '#ffd400', td) : '') + (t > ty - 0.4 ? BIG(H, '1941', t - ty + 0.4, '#ffd84a') : '') });
  } };
}
// 5 payoff: black jackets drying on a washing line tied to the Panther's gun; the crewman laughs. Hold.
function s_laundry({ makeStage, W, H }) {
  const w = field(makeStage, { az: 2.0, flats: [[0, 0, 16]], seed: 10 }); const T = pz(w, -3.5, -2.5, 0.2); const tb = tbox(T); T.updateMatrixWorld(true);
  const tip = T.localToWorld(V(tb.max.x - 0.2, 2.15, 0)); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 2.6, 8), new THREE.MeshStandardMaterial({ color: 0x5a4630, roughness: 0.9 })); const pp = V(tip.x + 4.6, 0, tip.z + 2.2); pole.position.set(pp.x, w.hAt(pp.x, pp.z) + 1.3, pp.z); pole.castShadow = true; w.scene.add(pole);
  const L = washLine(w.scene, tip, V(pp.x, w.hAt(pp.x, pp.z) + 2.5, pp.z), ['#16161a', '#16161a', '#16161a', '#16161a']); const p = crew(w.scene); const mp = tip.clone().lerp(pp, 0.5); at(w, p, mp.x - 0.5, mp.z + 2.2, 0.3); const c = cam(W > H ? 36 : 42); const d = D(5);
  const tl = WD('laundry@l6', 5, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; L.set(t); p.pose(t > tl - 0.4 ? 'shrug' : 'talk', t > tl - 0.4 ? t - tl + 0.4 : t, { face: 0.3 });
    const u = easeInOut(range(t, 0, d)); place(c, [mp.x + lerp(-0.6, -0.2, u), lerp(1.7, 1.9, u), mp.z + lerp(5.8, 6.8, u)], [mp.x - 0.9, 1.55, mp.z + 0.8]); addShake(c, t, 0.1, 6);
    return LOOK({ gfx: t > tl - 0.2 ? HOOK(W, H, t - tl + 0.2, 'IT WAS<br>LAUNDRY') : '' });
  } };
}
const BUILD = [s_hook, s_oil, s_compare, s_beret, s_drop, s_laundry];
const CUTS = [[], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
