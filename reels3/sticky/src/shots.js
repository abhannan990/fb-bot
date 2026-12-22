// "Sticky": Britain's No. 74 sticky bomb - a glass ball in glue that stuck to its own soldiers - Military Short (22 Dec 2026, real look, English field).
// Facts: see witness/sticky/make.py. Models: Panzer IV by Greg McKechnie (Sketchfab CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY)
// re-dressed as a British soldier (khaki, clean tunic, code-made Brodie helmet); bomb, desk, papers and crates made in code; Poly Haven CC0.
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['farm_field_puresky_2k'], texs: ['grass_path_2', 'forest_ground_04'], models: ['island_tree_02', 'shrub_01', 'shrub_02', 'shrub_04', 'grass_medium_01', 'rock_07', 'wooden_military_crate', 'metal_jerrycan_green', 'tire_pump'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['pz4']);
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
const [hs, hp] = await Promise.all([HAS('st_stuck'), HAS('st_pull')]);
await loadPros(['pzgren'], { idle: Q('q_Idle_Loop'), look: K('kn_look'), slap: K('zm_slap'), run: K('fb_sprint'), shock: K('ch_shock'), shake: K('pp_shake'), stuck: K(hs ? 'st_stuck' : 'pp_shake'), pull: hp ? K('st_pull') : Q('q_Idle_Loop') });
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
// British soldier: khaki, M1 shell re-shaped into a Brodie helmet (shallow dome + wide flat brim)
function brodie(p) { p.B.Head.traverse(o => { if (o.isMesh && o.geometry.type === 'LatheGeometry') {
  const prof = [[0, 1.08], [0.4, 1.04], [0.68, 0.9], [0.86, 0.64], [0.95, 0.36], [0.98, 0.16], [1.16, 0.12], [1.26, 0.09], [1.28, 0.05]].map(([r, y]) => new THREE.Vector2(r, y));
  o.geometry = new THREE.LatheGeometry(prof, 64); o.material.color.set(0x575338); o.position.y += 0.01; } }); return p; }
const tommy = (sc, o = {}) => brodie(makePro(sc, { who: 'pzgren', hue: KHAKI, height: 1.76, helmet: 'm1', ...o }));
// the No. 74 sticky bomb: glass ball in a sticky sock + bakelite handle with a lever
const GLUE = new THREE.MeshStandardMaterial({ color: 0x9a7a3c, roughness: 0.18, metalness: 0.05 });
function bomb() { const g = new THREE.Group(); const ball = new THREE.Mesh(new THREE.SphereGeometry(0.052, 40, 24), GLUE); ball.position.y = 0.19; g.add(ball);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.021, 0.2, 20), new THREE.MeshStandardMaterial({ color: 0x2a1a12, roughness: 0.45 })); h.position.y = 0.06; g.add(h);
  const lv = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.15, 0.008), new THREE.MeshStandardMaterial({ color: 0x6a6a64, metalness: 0.8, roughness: 0.35 })); lv.position.set(0, 0.07, 0.024); g.add(lv);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.014, 0.003, 8, 20), lv.material); ring.position.set(0.026, 0.14, 0); g.add(ring);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); g.userData.ball = ball; return g; }
// a stretching glue string between two world points
function strand(sc) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 10, 1, true), GLUE); m.userData.noClip = true; sc.add(m);
  return { m, set(a, b, r = 0.006) { const d = b.clone().sub(a), L = d.length(); m.position.copy(a).add(b).multiplyScalar(0.5); m.scale.set(r / Math.max(1, L * 6), L, r / Math.max(1, L * 6)); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); m.visible = L > 0.005; } }; }
const _h = new THREE.Vector3(), _f = new THREE.Vector3();
// bomb held in the right hand: handle along forearm->hand, ball beyond the fist
function hold(p, bm) { p.B.RightHand.getWorldPosition(_h); p.B.RightForeArm.getWorldPosition(_f); const d = _h.clone().sub(_f).normalize(); bm.position.copy(_h).addScaledVector(d, -0.02); bm.quaternion.setFromUnitVectors(V(0, 1, 0), d); }
const tank = (w, i = 0) => ({ T: w.TS[i], b: w.TB[i] });
// a camp table with papers (Ordnance Board report / Churchill note), seen from above
function paperTex(lines, label) { const c = document.createElement('canvas'); c.width = 600; c.height = 800; const x = c.getContext('2d'); x.fillStyle = '#efe6cf'; x.fillRect(0, 0, 600, 800);
  x.fillStyle = '#2a2620'; x.font = 'bold 40px serif'; x.textAlign = 'center'; lines.forEach((l, i) => { x.font = (i === 0 ? 'bold 44px' : '30px') + ' serif'; x.fillText(l, 300, 110 + i * (i === 0 ? 70 : 52)); });
  x.fillStyle = 'rgba(40,36,30,.35)'; for (let i = 0; i < 9; i++) x.fillRect(70, 420 + i * 34, 460 - (i % 3) * 60, 10);
  if (label) { x.fillStyle = '#c8281e'; x.fillRect(150, 18, 300, 54); x.fillStyle = '#fff'; x.font = 'bold 32px sans-serif'; x.fillText(label, 300, 56); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function desk(makeStage) { const sc = makeStage({ shadowSize: 3, sunDir: [-2, 6, 3], sun: 1.6 }); realSky(sc, 'farm_field_puresky_2k', { az: 1.2, bg: 0.25, env: 0.7, key: sc.userData.key });
  const wood = new THREE.MeshStandardMaterial({ color: 0x6b4a2c, roughness: 0.7 }); const top = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.05, 1.2), wood); top.position.y = 0.75; top.receiveShadow = true; sc.add(top);
  const P = (tex, x, z, r) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.56), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 })); m.rotation.x = -Math.PI / 2; m.rotation.z = r; m.position.set(x, 0.777, z); m.receiveShadow = true; sc.add(m); return m; };
  const rep = P(paperTex(['ORDNANCE BOARD', 'Grenade, hand,', 'anti-tank No. 74', '"sticky bomb"', 'Trial report 1940']), -0.22, 0, 0.06);
  const note = P(paperTex(['10 DOWNING STREET', 'Prime Minister', 'to Minister of Supply', 'sticky bomb:', 'make it'], 'ACTION THIS DAY'), 1.6, -0.05, -0.1);
  const bm = bomb(); bm.rotation.z = Math.PI / 2; bm.position.set(0.32, 0.8, 0.22); bm.rotation.y = 0.5; sc.add(bm);
  return { scene: sc, rep, note, bm }; }

// 0 hook: close on the glue ball in a soldier's fist; he tries to let go and a glue string stretches from his glove
function s_hook({ makeStage, W, H }) { const w = field(makeStage, { az: 2.2, tanks: [[-14, -9, 0.4, 'pz4']] }); const p = tommy(w.scene); p.root.position.set(0, 0, 0); const HOLD = 'pull'; const bm = bomb(); w.scene.add(bm); const st = strand(w.scene); const c = cam(W > H ? 34 : 40); const d = D(0);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose(HOLD, 3.25 + t * 0.06, { from: 0, face: 0.6 }); hold(p, bm); const bp = bm.userData.ball.getWorldPosition(new THREE.Vector3());
    const pull = 0.5 + 0.5 * Math.sin(t * 2.4); const tip = bp.clone().add(V(0.04 + 0.08 * pull, -0.05 - 0.05 * pull, 0.06)); st.m.visible = false;
    const u = easeInOut(range(t, 0, d)); place(c, [bp.x + lerp(1.35, 1.1, u), bp.y + 0.12, bp.z + lerp(1.5, 1.25, u)], [bp.x - 0.15, bp.y - 0.2, bp.z]); addShake(c, t, 0.1, 1);
    return LOOK({ gfx: HOOK(W, H, t, 'A BOMB<br>MADE OF GLUE?') + TAG(c, W, H, bp.clone().add(V(0, 0.05, 0)), 'GLASS BALL', 60, -260, '#ffd400', WD('glass@l1', 0, 0.35)) + TAG(c, W, H, bp.clone().add(V(0.03, -0.03, 0.03)), 'STICKY GLUE', -60, 220, '#ff9a3a', WD('glue@l1', 0, 0.75)) }); } };
}
// 1 he runs at a Panzer IV and slams the bomb onto the side; it sticks
function s_slap({ makeStage, W, H }) { const w = field(makeStage, { az: 2.4, tanks: [[0, 0, 0, 'pz4']] }); const { T, b } = tank(w); const p = tommy(w.scene); const bm = bomb(); w.scene.add(bm); const c = cam(W > H ? 40 : 50); const d = D(1);
  const ts = WD('stuck@l2', 1, 0.6) - 0.35; const SL = (globalThis.SLAPT ?? 2.05) - ts; let stuck = null; const side = b.max.z + 0.05;
  return { scene: w.scene, camera: c, update(t) { TT = t; T.position.x = -0.4 * t; T.updateMatrixWorld(true);
    const run = 1 - easeOut(range(t, 0, ts - 0.25)), back = easeInOut(range(t, ts + 0.15, ts + 0.75)); p.root.position.set(T.position.x + 0.6 - 1.2 * back, 0, side + 0.5 + 2.6 * run + 0.6 * back); p.pose('slap', t + SL, { from: 0, face: Math.PI });
    if (t < ts) { stuck = null; hold(p, bm); } else { if (!stuck) { p.B.RightHand.getWorldPosition(_h); stuck = T.worldToLocal(_h.clone()); stuck.z = side + 0.04; stuck.y = clamp(stuck.y, 1.0, 1.35); } bm.position.copy(T.localToWorld(stuck.clone())); bm.quaternion.setFromUnitVectors(V(0, 1, 0), V(0, 0, 1)); }
    const m = T.localToWorld(V(0.5, 1.0, side)); const u = easeInOut(range(t, 0, d)); place(c, [m.x + lerp(3.8, 3.3, u), 1.5, m.z + lerp(2.6, 2.2, u)], [m.x - 0.2, 1.15, m.z + 0.2]); addShake(c, t, 0.2, 2);
    return LOOK({ gfx: t > ts ? TAG(c, W, H, bm.position.clone(), 'STUCK BY HAND', 40, -260, '#ffd400', ts + 0.1) : '' }); } };
}
// 2 the glue grabs anything - the ball is stuck to his own jacket; he tugs in panic
function s_jacket({ makeStage, W, H }) { const w = field(makeStage, { az: 2.0, tanks: [[-12, -6, 0.6, 'pz4']] }); const p = tommy(w.scene); const bm = bomb(); w.scene.add(bm); const st = strand(w.scene); const c = cam(W > H ? 36 : 44); const d = D(2);
  const _s = new THREE.Vector3(), _n = new THREE.Vector3(); const tu = WD('anything@l3', 2, 0.45);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose('stuck', t, { from: 0.2, face: 0.5 }); p.B.LowerBack.getWorldPosition(_s); p.B.Neck.getWorldPosition(_n);
    const ch = _s.clone().lerp(_n, 0.5).add(V(Math.sin(0.5) * 0.17, 0, Math.cos(0.5) * 0.17)); bm.position.copy(ch); bm.quaternion.setFromUnitVectors(V(0, 1, 0), V(Math.sin(0.5), -0.3, Math.cos(0.5)).normalize()); bm.translateY(-0.2);
    p.B.RightHand.getWorldPosition(_h); st.set(ch, _h, 0.003);
    const u = easeInOut(range(t, 0, d)); place(c, [ch.x + lerp(1.9, 1.5, u), ch.y + 0.15, ch.z + lerp(2.1, 1.7, u)], [ch.x, ch.y - 0.1, ch.z]); addShake(c, t, 0.15, 3);
    return LOOK({ gfx: t > tu ? TAG(c, W, H, ch, 'STUCK TO HIM', 60, -320, '#ff6a4a', tu) : '' }); } };
}
// 3 the dangerous fix: thumb on the lever, peel it off slowly
function s_lever({ makeStage, W, H }) { const w = field(makeStage, { az: 2.0, tanks: [[-12, -6, 0.6, 'pz4']] }); const p = tommy(w.scene); const bm = bomb(); w.scene.add(bm); const c = cam(W > H ? 32 : 40); const d = D(3); const tl = WD('lever@l4', 3, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose('pull', t, { from: 0.2, face: 0.5 }); hold(p, bm); const lv = bm.localToWorld(V(0, 0.08, 0.03));
    const u = easeInOut(range(t, 0, d)); const hd = p.headPos(); place(c, [lv.x + lerp(2.0, 1.8, u), lv.y + 0.1, lv.z + lerp(2.2, 2.0, u)], [lerp(lv.x, hd.x, 0.5), lerp(lv.y, hd.y, 0.5) - 0.1, lerp(lv.z, hd.z, 0.5)]); addShake(c, t, 0.12, 4);
    return LOOK({ gfx: TAG(c, W, H, lv, 'HOLD THE LEVER', 40, -320, '#ffd400', 0.3) + (t > tl ? BIG(H, 'OR IT GOES OFF', t - tl, '#ff6a4a') : '') }); } };
}
const STAMP = (W, H, txt, col, age, rot = -12) => { if (age < 0) return ''; const k = range(age, 0, 0.18); return `<div style="position:absolute;left:0;right:0;top:${H * 0.36}px;text-align:center"><span style="display:inline-block;transform:rotate(${rot}deg) scale(${lerp(1.8, 1, easeIn(k))});opacity:${k > 0 ? 0.92 : 0};border:10px solid ${col};border-radius:14px;padding:6px 26px;font:900 96px/1 Lab;color:${col};letter-spacing:4px;mix-blend-mode:multiply">${txt}</span></div>`; };
// 4 the army experts say no: Ordnance Board report, REJECTED stamp slams down
function s_board({ makeStage, W, H }) { const w = desk(makeStage); const c = cam(W > H ? 34 : 42); const d = D(4); const tr = WD('refused@l5', 4, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; const u = easeInOut(range(t, 0, d)); place(c, [-0.1 + 0.05 * u, lerp(2.0, 1.75, u), lerp(0.75, 0.6, u)], [-0.12, 0.77, 0.02]); if (t > tr && t < tr + 0.15) addShake(c, t, 0.6, 5);
    return LOOK({ gfx: TAG(c, W, H, V(-0.22, 0.8, -0.2), 'ARMY EXPERTS', -40, -260, '#ffffff', 0.2) + STAMP(W, H, 'REJECTED', '#d42a1e', t - tr) }); } };
}
// 5 Churchill overrules them: his ACTION THIS DAY note slides over the report
function s_pm({ makeStage, W, H }) { const w = desk(makeStage); const c = cam(W > H ? 34 : 42); const d = D(5); const tc = WD('churchill@l6', 5, 0.3), tm = WD('made@l6', 5, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; const k = easeOut(range(t, 0.1, tc + 0.6)); w.note.position.x = lerp(1.6, -0.12, k); w.note.rotation.z = lerp(-0.4, -0.08, k); w.note.position.y = 0.779;
    place(c, [-0.1, 1.75, 0.6], [-0.12, 0.77, 0.02]);
    return LOOK({ gfx: STAMP(W, H, 'REJECTED', '#d42a1e', 1, -12).replace('opacity:0.92', 'opacity:' + (0.92 * (1 - k)).toFixed(2)) + (t > tc ? TAG(c, W, H, V(-0.12, 0.8, -0.22), 'WINSTON CHURCHILL', -40, -250, '#ffd400', tc) : '') + (t > tm ? STAMP(W, H, 'MAKE IT', '#1c8a3a', t - tm, 8) : '') }); } };
}
// 6 payoff: stacks of sticky-bomb crates fill the field while the count runs to 2.5 million; the camera rises from the soldier to the whole depot and holds
function crateTex() { const c = document.createElement('canvas'); c.width = 256; c.height = 160; const x = c.getContext('2d'); x.fillStyle = '#6e5636'; x.fillRect(0, 0, 256, 160);
  for (let i = 0; i < 5; i++) { x.fillStyle = i % 2 ? '#654e30' : '#735a39'; x.fillRect(0, i * 32, 256, 30); x.fillStyle = '#3e2f1c'; x.fillRect(0, i * 32 + 30, 256, 2); }
  x.fillStyle = '#e9dcc0'; x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.fillText('GRENADES No.74', 128, 72); x.font = 'bold 20px sans-serif'; x.fillText('ST  x 5', 128, 100);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function s_end({ makeStage, W, H }) { const w = field(makeStage, { az: 2.2, tanks: [[-16, -10, 0.4, 'pz4']] }); const p = tommy(w.scene); p.root.position.set(0, 0, 0); const bm = bomb(); w.scene.add(bm); const c = cam(W > H ? 40 : 48); const d = D(6);
  const wood = new THREE.MeshStandardMaterial({ map: crateTex(), roughness: 0.85 }); const N = 420; const cr = new THREE.InstancedMesh(new THREE.BoxGeometry(0.6, 0.3, 0.38), wood, N); cr.castShadow = true; cr.receiveShadow = true; cr.userData.noClip = true; cr.frustumCulled = false; w.scene.add(cr);
  const m4 = new THREE.Matrix4(); const PS = []; const rn = RN(7);
  for (let i = 0; i < N; i++) { const L = i % 5, k = Math.floor(i / 5), row = k % 6, col = Math.floor(k / 6); PS.push([-1.6 - col * 0.68 + (rn() - 0.5) * 0.04, 0.15 + L * 0.3, -1.0 - row * 1.3 + (rn() - 0.5) * 0.04, (rn() - 0.5) * 0.06]); }
  const tn = WD('million@l7', 6, 0.5);
  return { scene: w.scene, camera: c, update(t) { TT = t; p.pose('pull', 3.5 + t * 0.1, { from: 0, face: 2.2 }); hold(p, bm); const n = Math.floor(N * easeOut(range(t, 0.0, tn + 0.6)));
    for (let i = 0; i < N; i++) { const [x, y, z, r] = PS[i]; const a = i < n ? 1 : 1e-4; m4.makeRotationY(r).scale(V(a, a, a)).setPosition(x, (w.hAt(x, z) || 0) + y, z); cr.setMatrixAt(i, m4); } cr.instanceMatrix.needsUpdate = true;
    const u = easeInOut(range(t, 0, Math.min(d - 1.6, 3.4)));
    const dr = Math.max(0, t - 3.4) * 0.35; place(c, [lerp(1.4, 4.5, u) + dr, lerp(1.5, 5.2, u) + dr * 0.2, lerp(1.8, 6.5, u) - dr * 0.4], [lerp(0, -8, u) + dr * 0.5, lerp(1.2, 0.4, u), lerp(0, -4, u)]); addShake(c, t, 0.12, 7);
    const cnt = Math.round(2500000 * easeOut(range(t, 0.0, tn + 0.4)) / 1000) * 1000;
    return LOOK({ gfx: BIG(H, cnt.toLocaleString('en-US') + '<br><span style="font-size:54px">STICKY BOMBS</span>', 1, '#ffd84a') }); } };
}
const BUILD = [s_hook, s_slap, s_jacket, s_lever, s_board, s_pm, s_end];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
