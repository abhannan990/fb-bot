// "Lucky": Marine Sherman on Iwo Jima - Military Short 17 (21 Dec 2026, Cobra King standard). Facts: see witness/lucky/make.py.
// Sources: Wikipedia M4A3E2 "Jumbo" (extra 1.5 in plate on the glacis, ~4 in hull front, ~6 in turret front, 254 built, led columns); Cobra King first into Bastogne 26 Dec 1944.
// Models: M4 Sherman by barking_dogo, Tiger I by Miron (CC-BY). GI = real MakeHuman person on library mocap.
// "The D-Day Piper": Bill Millin plays his bagpipes on Sword Beach, 6 June 1944 - Facebook veteran reel 1 (21 Dec 2026).
// Facts: see witness/millin/make.py. Look: Poly Haven CC0 sky/sand/metal/concrete, pro soldier (britdawgmasterfunk, CC BY) on library mocap.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { smoke, boom, smokeSprite, glow, tracer, snowfall, muzzle } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop } from './world.js';
import { LAND } from './mapdata.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_4k', 'kloofendal_misty_morning_puresky_4k'], texs: ['coast_sand_01', 'damp_beach_sand', 'green_metal_rust', 'metal_plate', 'concrete_layers', 'chipped_concrete'], models: ['wooden_military_crate', 'rock_07', 'rock_09'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { march: Q('q_Walk_Formal_Loop'), jog: Q('q_Jog_Fwd_Loop'), run: K('vb_run2'), dive: K('vb_dive'), talk: Q('q_Idle_Talking_Loop'), idle: Q('q_Idle_Loop'), prone: K('sk_prone'), point: K('vb_point'), crouch: Q('q_Crouch_Idle_Loop') });
const HOUSE = (await new GLTFLoader().loadAsync('./assets/french_house.glb')).scene;
const TX = {}; const tl = new THREE.TextureLoader(); for (const n of ['coast_sand_01', 'green_metal_rust', 'metal_plate', 'concrete_layers', 'chipped_concrete']) TX[n] = ['diff', 'nor', 'arm'].map(k => { const t = tl.load(`./assets/ph/tex/${n}/${k}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; if (k === 'diff') t.colorSpace = THREE.SRGBColorSpace; return t; });
const WN = tl.load('./assets/tex/waternormals.jpg'); WN.wrapS = WN.wrapT = THREE.RepeatWrapping;
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.05, B(2) - 0.05, 'SWORD BEACH, D-DAY', 46],
];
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
const BARS = (W, H, rows) => `<div style="position:absolute;left:46px;right:46px;top:${H * 0.075}px;background:linear-gradient(160deg,rgba(14,18,12,.9),rgba(38,44,30,.8));border:2px solid #ffd40099;border-top:10px solid #ffd400;border-radius:20px;box-shadow:0 0 40px #ffd40033,0 16px 40px rgba(0,0,0,.6);padding:22px 30px 10px;font:900 42px/1.1 Lab;color:#fff">`
  + rows.map(([lab, a, b, max, unit, t0]) => { const k = eo((TT - t0) / 0.6); if (TT < t0) return ''; const n = (v) => (v * k).toFixed(v % 1 ? 1 : 0);
    return `<div style="margin:4px 0 16px;opacity:${eo((TT - t0) / 0.2)}"><div style="color:#ffd400;letter-spacing:2px;font-size:36px">${lab}</div>`
      + `<div style="display:flex;align-items:center;margin-top:10px"><span style="width:190px;color:#c8ccd0">NORMAL</span><div style="height:44px;width:${a / max * 400 * k}px;border-radius:8px;background:linear-gradient(90deg,#6a7078,#b4bac2)"></div><span style="margin-left:14px;white-space:nowrap">${n(a)} ${unit}</span></div>`
      + `<div style="display:flex;align-items:center;margin-top:10px"><span style="width:190px;color:#ffd400">JUMBO</span><div style="height:44px;width:${b / max * 400 * k}px;border-radius:8px;background:linear-gradient(90deg,#c89a00,#ffe066);box-shadow:0 0 18px #ffd40088"></div><span style="margin-left:14px;color:#ffd400;white-space:nowrap">${n(b)} ${unit}</span></div></div>`; }).join('') + `</div>`;
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;
const greyBoom = b => { const s0 = b.set; b.set = a => { s0(a); if (a < 0) return; b.g.children.forEach(o => { if (o.isPointLight) o.intensity *= 0.25; if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.material.color.set(0x8a847c); o.material.opacity *= 0.4; o.position.multiplyScalar(1.6); } }); }; return b; };
const FX = (o = {}) => ({ exposure: 1.15, bloom: 0.3, ao: !globalThis.NOAO, film: 1, ...o });
const pbr = (n, rep = 1, o = {}) => { const [d, nr, a] = TX[n].map(t => { const c = t.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; }); return new THREE.MeshStandardMaterial({ map: d, normalMap: nr, roughnessMap: a, metalnessMap: a, roughness: 1, metalness: o.metal ?? 0.6, color: o.color ?? 0xffffff, ...o.extra }); };
const KHAKI = [132, 112, 74], BERET = 0x2c4628;

// ---------- Sword Beach: overcast dawn, scanned sand sloping into a grey sea, steel hedgehogs, smoke, villas behind the dunes ----------
function sword(makeStage, { sky = 'kloofendal_overcast_puresky_4k', az = 2.2 } = {}) {
  const sc = makeStage({ shadowSize: 18, sunDir: [-6, 5, 3], sun: 2.2 }); sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => o.visible = false);
  const key = sc.userData.key; key.color.set(0xf4ece0); key.intensity = 2.2;
  realSky(sc, sky, { az, bg: 1.0, env: 0.8, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd8dce4); h.groundColor.set(0x6a6050); h.intensity = 0.5; });
  const c = key.shadow.camera; c.left = c.bottom = -18; c.right = c.top = 18; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048);
  // beach: flat hard sand where the action is, sloping under the sea (-z), dunes rising behind (+z)
  terrain(sc, { a: 'coast_sand_01', b: 'damp_beach_sand', rep: 2.4, amp: 0.25, craters: 12, seed: 4, far: false, flat: [[0, 0, 6]],
    shape: (x, z) => (z < -5 ? (z + 5) * 0.07 : 0) + (z > 14 ? Math.pow(z - 14, 1.3) * 0.22 : 0) });
  // sea: rolling normal-mapped water reflecting the grey sky
  const wn = WN.clone(); wn.repeat.set(30, 15); wn.needsUpdate = true;
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(500, 250, 1, 1), new THREE.MeshStandardMaterial({ color: 0x4a5a5c, roughness: 0.18, metalness: 0.1, normalMap: wn, normalScale: new THREE.Vector2(0.6, 0.6), envMapIntensity: 1.2 }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, -0.32, -131); sea.receiveShadow = true; sc.add(sea);
  const foam = new THREE.Mesh(new THREE.PlaneGeometry(500, 1.6), new THREE.MeshBasicMaterial({ color: 0xdfe4e0, transparent: true, opacity: 0.35, depthWrite: false })); foam.rotation.x = -Math.PI / 2; foam.position.set(0, -0.3, -9.6); sc.add(foam);
  sc.userData.sea = t => { wn.offset.set(t * 0.012, t * 0.03); foam.position.z = -9.6 + Math.sin(t * 0.9) * 0.5; foam.material.opacity = 0.25 + 0.12 * Math.sin(t * 0.9 + 1); };
  // Czech hedgehogs (welded steel beams) along the waterline
  const steel = pbr('green_metal_rust', 1, { metal: 0.7, color: 0x8a7a6a });
  const hog = () => { const g = new THREE.Group(); for (const r of [[0, 0, 0.9], [0.9, 0, 0], [0, 0.9, 0]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.14, 2.2, 0.14), steel); b.rotation.set(r[0], r[1], r[2]); b.position.y = 0.62; b.castShadow = true; g.add(b); } return g; };
  let s = 9; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const hAt = sc.userData.heightAt;
  for (let i = 0; i < 26; i++) { const x = -40 + i * 3.2 + rn() * 1.5, z = -6 - rn() * 6; if (Math.abs(x) < 5.5) continue; const h = hog(); h.position.set(x, hAt(x, z) - 0.15, z); h.rotation.y = rn() * 3; sc.add(h); }
  // stakes, crates and debris washed up
  scatter(sc, ['wooden_military_crate'], 6, { area: [-30, 30, -6, 6], size: [0.6, 0.9], clear: [[0, 0, 5]], seed: 3, sink: 0.1, tilt: 0.4 });
  scatter(sc, ['rock_07', 'rock_09'], 30, { area: [-40, 40, 8, 20], size: [0.2, 0.8], clear: [[0, 0, 6]], seed: 6, sink: 0.25, tilt: 0.5, tintC: 0x8a8274 });
  // seafront villas behind the dunes (Colleville / La Breche)
  for (const [x, z, r] of [[-22, 34, 0.2], [-6, 38, -0.1], [12, 35, 0.15], [30, 37, -0.2]]) { const hs = HOUSE.clone(true); const b = new THREE.Box3().setFromObject(hs), q = b.getSize(V()); const k = 11 / Math.max(q.x, q.z); hs.scale.setScalar(k); hs.position.set(x, hAt(x, z) - b.min.y * k - 0.3, z); hs.rotation.y = Math.PI + r; hs.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } }); sc.add(hs); }
  // smoke drifting along the beach + fleet silhouettes on the horizon
  const cols = [[-26, 22], [18, 26], [36, 4], [-34, -2], [8, 30]].map(([x, z], i) => smoke(sc, [x, 0, z], { n: 20, r: 3, h: 12, size: 9, color: 0x9a948c, op: 0.38, seed: 3 + i }));
  sc.userData.drift = t => cols.forEach(g => g.children.forEach(p => { p.position.y = p.userData.base.y + ((t * 0.7 + p.userData.k * 12) % 12); p.position.x = p.userData.base.x + t * 0.6; }));
  const shipM = new THREE.MeshStandardMaterial({ color: 0x4a5058, roughness: 0.9 });
  for (const [x, z, l] of [[-80, -170, 40], [-20, -190, 60], [50, -175, 35], [110, -200, 55]]) { const g = new THREE.Group(); const h = new THREE.Mesh(new THREE.BoxGeometry(l, 4, 6), shipM); h.position.y = 1.5; g.add(h); const tw = new THREE.Mesh(new THREE.BoxGeometry(l * 0.18, 7, 4), shipM); tw.position.set(l * 0.1, 6, 0); g.add(tw); const fu = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1, 5, 10), shipM); fu.position.set(-l * 0.08, 8, 0); g.add(fu); g.position.set(x, -0.5, z); sc.add(g); }
  sc.fog = new THREE.FogExp2(0xb8bcc0, 0.0085);
  const dust = snowfall(sc, [0, 0, 0], { n: 700, r: 22, h: 8, size: 0.035, seed: 4 }); dust.material.color.set(0xe8e0d0); dust.material.opacity = 0.4; sc.userData.dustP = dust;
  return { scene: sc, hAt };
}
const tickW = (w, t) => { const u = w.scene.userData; if (u.drift) u.drift(t); if (u.sea) u.sea(t); if (u.dustP) u.dustP.position.set(Math.sin(t * 0.3) * 0.6, -((t * 0.15) % 1) * 0.6, t * 0.25); };

// ---------- tartan + kilt + bagpipes ----------
let TART = null;
function tartan() { if (TART) return TART; const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  g.fillStyle = '#2e4a34'; g.fillRect(0, 0, 256, 256);
  const band = (p, w, c, a = 0.8) => { g.globalAlpha = a; g.fillStyle = c; g.fillRect(p, 0, w, 256); g.fillRect(0, p, 256, w); };
  band(0, 64, '#1f2d4a', 0.75); band(128, 64, '#1f2d4a', 0.75); band(96, 6, '#a82820', 0.9); band(224, 6, '#a82820', 0.9); band(40, 3, '#d8b840', 0.9); band(168, 3, '#d8b840', 0.9);
  g.globalAlpha = 0.18; for (let i = 0; i < 256; i += 2) { g.fillStyle = i % 4 ? '#000' : '#fff'; g.fillRect(i, 0, 1, 256); }
  g.globalAlpha = 1; TART = new THREE.CanvasTexture(cv); TART.colorSpace = THREE.SRGBColorSpace; TART.wrapS = TART.wrapT = THREE.RepeatWrapping; TART.repeat.set(3, 1.4); return TART; }
function piper(scene, opts = {}) {
  const p = makePro(scene, { who: 'pzgren', hue: KHAKI, height: 1.76, beret: BERET, grip: 0.55, ...opts }); const S = 1.76 / 1.78;
  // kilt: tartan from the natural waist to the knee, hung on the Hips bone; every frame the cloth is pushed out over the thighs
  const KH = 0.45 * S, R0 = 0.172 * S, R1 = 0.2 * S;
  const kg = new THREE.CylinderGeometry(R0, R1, KH, 64, 12, true); const kp = kg.attributes.position; const base = kp.array.slice();
  const kilt = new THREE.Mesh(kg, new THREE.MeshStandardMaterial({ map: tartan(), roughness: 0.95, side: THREE.DoubleSide })); kilt.castShadow = true; kilt.userData.noClip = true;
  const sporran = new THREE.Mesh(new THREE.SphereGeometry(0.075 * S, 16, 10), new THREE.MeshStandardMaterial({ color: 0x2a2018, roughness: 0.85 })); sporran.scale.set(0.85, 1.05, 0.38); sporran.userData.noClip = true;
  p.pose('march', 0, { face: 0, inPlace: true, loop: true, ground: true }); p.root.updateMatrixWorld(true); const hp = p.B.Hips.getWorldPosition(V());
  kilt.position.set(hp.x, hp.y + 0.08 * S - KH / 2, hp.z); sporran.position.set(hp.x, hp.y - 0.17 * S, hp.z + R0 + 0.04); p.B.Hips.attach(kilt); p.B.Hips.attach(sporran);
  const fitKilt = () => { kilt.updateMatrixWorld(true); const legs = ['Left', 'Right'].map(sd => [kilt.worldToLocal(p.B[sd + 'UpLeg'].getWorldPosition(V())), kilt.worldToLocal(p.B[sd + 'Leg'].getWorldPosition(V()))]);
    for (let i = 0; i < kp.count; i++) { const x0 = base[i * 3], y = base[i * 3 + 1], z0 = base[i * 3 + 2], r0 = Math.hypot(x0, z0), dx = x0 / r0, dz = z0 / r0; let r = r0;
      for (const [h, k] of legs) { const tt = Math.min(1.0, Math.max(0, (h.y - y) / Math.max(0.05, h.y - k.y))); const cx = h.x + (k.x - h.x) * tt, cz = h.z + (k.z - h.z) * tt;
        const proj = cx * dx + cz * dz, lat = Math.abs(cx * dz - cz * dx), TR = (0.09 + 0.03 * tt) * S; if (lat < TR && proj > 0) r = Math.max(r, Math.min(r0 + 0.14, proj + Math.sqrt(TR * TR - lat * lat) + 0.015)); }
      kp.setXYZ(i, dx * r, y, dz * r); }
    kp.needsUpdate = true; kg.computeVertexNormals(); };
  // bagpipes (body frame: x = his left, y up, z forward; origin on the sternum)
  const pipes = new THREE.Group(); const wood = new THREE.MeshStandardMaterial({ color: 0x1a1410, roughness: 0.35 }), ivory = new THREE.MeshStandardMaterial({ color: 0xe8dcc0, roughness: 0.4 }), cord = new THREE.MeshStandardMaterial({ color: 0x2a4a8a, roughness: 0.8 });
  const bag = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshStandardMaterial({ map: tartan(), roughness: 0.9 })); bag.scale.set(0.075, 0.095, 0.15); bag.position.set(0.16, -0.06, 0.06); bag.rotation.set(0.3, 0, 0.1); pipes.add(bag);
  const drone = (len, x, z, tilt, lean) => { const d = new THREE.Group(); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.015, len, 10), wood); m.position.y = len / 2; d.add(m);
    for (const f of [0.4, 0.72]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.022, 12), ivory); r.position.y = len * f; d.add(r); }
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.017, 0.05, 12), ivory); top.position.y = len; d.add(top); d.position.set(x, -0.02, z); d.rotation.set(lean, 0, tilt); pipes.add(d); return d; };
  const drones = [drone(0.72, 0.16, -0.01, -0.22, -0.6), drone(0.48, 0.13, 0.02, -0.14, -0.55), drone(0.48, 0.19, 0.01, -0.3, -0.65)];
  
  const chanter = new THREE.Group(); chanter.position.set(0.09, -0.09, 0.21); chanter.rotation.set(-0.3, 0, -0.12); pipes.add(chanter);   // top of the chanter at the stock; hangs down 33 cm
  const cm = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.019, 0.31, 12), wood); cm.position.y = -0.155; chanter.add(cm);
  const stock = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.04, 12), ivory); stock.position.y = 0.0; chanter.add(stock);
  const bell = new THREE.Mesh(new THREE.CylinderGeometry(0.021, 0.021, 0.025, 12), ivory); bell.position.y = -0.32; chanter.add(bell);
  const blow = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.008, 1, 8), wood); pipes.add(blow);
  pipes.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); scene.add(pipes);
  const q = new THREE.Quaternion();
  p.play = (t, { clip = 'march', speed = 1, face = 0, from = 0 } = {}) => {
    p.pose(clip, t * speed, { from, face, inPlace: true, loop: true, ground: true });
    const cp = p.B.Neck.getWorldPosition(V()).add(V(0, -0.21, 0)); p.root.getWorldQuaternion(q);
    pipes.quaternion.copy(q).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), face)); pipes.position.copy(cp); pipes.updateMatrixWorld(true);
    // wrists sit just outside the chanter so the curled fingers wrap the holes: left hand high, right hand low
    p.rig.reach('LeftHand', chanter.localToWorld(V(0.055, -0.03, -0.045))); p.rig.reach('RightHand', chanter.localToWorld(V(-0.06, -0.2, -0.035))); p.root.updateMatrixWorld(true);
    const a = bag.localToWorld(V(-0.6, 0.75, 0.3)); const h = p.headPos(); const fwd = V(0, 0, 1).applyQuaternion(pipes.quaternion); const lf = V(1, 0, 0).applyQuaternion(pipes.quaternion);
    const mouth = h.clone().add(fwd.multiplyScalar(0.105)).add(V(0, -0.075, 0)).add(lf.multiplyScalar(0.01));
    blow.position.copy(a).lerp(mouth, 0.5); blow.scale.y = a.distanceTo(mouth); blow.quaternion.setFromUnitVectors(V(0, 1, 0), mouth.clone().sub(a).normalize());
    fitKilt(); };
  p.pipes = pipes; p.chanter = chanter; return p;
}
function commando(scene, o = {}) { return makePro(scene, { who: 'pzgren', hue: KHAKI, height: 1.74 + (o.h || 0), beret: BERET, ...o }); }

// ---------- landing craft (LCA): steel walls, deck, ramp that drops onto the sand ----------
function craft(sc, at) { const g = new THREE.Group(); g.position.copy(at); sc.add(g); const st = pbr('metal_plate', 2, { metal: 0.6, color: 0x7a8278 }), rs = pbr('green_metal_rust', 2, { metal: 0.6, color: 0x6a7a6a });
  const wall = (x) => { const w = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.7, 9), rs); w.position.set(x, 0.55, -4.5); w.castShadow = w.receiveShadow = true; g.add(w); };
  wall(-1.6); wall(1.6); const fl = new THREE.Mesh(new THREE.BoxGeometry(3.3, 0.1, 9), st); fl.position.set(0, -0.3, -4.5); fl.receiveShadow = true; g.add(fl);
  const hinge = new THREE.Group(); hinge.position.set(0, -0.3, 0); g.add(hinge); const ramp = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.12, 2.3), st); ramp.position.set(0, 0, 1.15); ramp.castShadow = true; hinge.add(ramp);
  for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.05, 0.06), rs); r.position.set(0, 0.08, 0.2 + i * 0.36); hinge.add(r); }
  const bow = new THREE.Mesh(new THREE.BoxGeometry(3.3, 1.7, 0.12), rs); bow.position.set(0, 0.55, -9); g.add(bow);
  return { g, hinge, set(k) { hinge.rotation.x = lerp(-Math.PI / 2, 0.12, k); } }; }

// ---------- TAG (explainer callout) is in the header; scope overlay for the sniper ----------
const SCOPE = (W, H, k = 1) => `<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%, transparent 0, transparent ${W * 0.34}px, rgba(0,0,0,.96) ${W * 0.35}px);opacity:${k}"></div><svg style="position:absolute;left:0;top:0;opacity:${k}" width="${W}" height="${H}"><line x1="${W * 0.16}" y1="${H * 0.42}" x2="${W * 0.84}" y2="${H * 0.42}" stroke="#000" stroke-width="3"/><line x1="${W * 0.5}" y1="${H * 0.42 - W * 0.34}" x2="${W * 0.5}" y2="${H * 0.42 + W * 0.34}" stroke="#000" stroke-width="3"/><line x1="${W * 0.5}" y1="${H * 0.42}" x2="${W * 0.5}" y2="${H * 0.42 + W * 0.34}" stroke="#000" stroke-width="9"/></svg>`;

// ---------- MAP: Natural Earth coastline as an SVG overlay; zooms from the Channel to Sword Beach, the fleet's arrow crosses ----------
const LAB_DD = (W, H) => `<div style="position:absolute;left:${W * 0.06}px;top:${H * 0.235}px;padding:10px 22px;background:#111;border-left:8px solid #ffd400;font:900 44px Lab;color:#fff;letter-spacing:2px">D-DAY, 6 JUNE 1944</div>`;
function MAP(W, H, k, a = 1) {
  const z = easeInOut(clamp(k)); const cx = lerp(-1.0, -0.33, z), cy = lerp(50.2, 49.32, z), span = lerp(5.2, 1.1, z);   // degrees of longitude across the frame
  const s = W / span, ky = s / Math.cos(cy * Math.PI / 180) * 0.66 * 1.0; const P = (lo, la) => [(lo - cx) * s + W / 2, (cy - la) * s * 1.52 + H * 0.46];
  let d = ''; for (const r of LAND) { d += 'M' + r.map(([x, y]) => P(x, y).map(v => v.toFixed(1)).join(',')).join('L') + 'Z'; }
  const A = P(-1.09, 50.78), Bp = P(-0.31, 49.335); const ar = clamp(k * 1.6); const mx = A[0] + (Bp[0] - A[0]) * ar, my = A[1] + (Bp[1] - A[1]) * ar;
  const lab = (lo, la, txt, sz, col = '#2a2418') => { const [x, y] = P(lo, la); return `<text x="${x}" y="${y}" font-family="Lab" font-weight="900" font-size="${sz}" fill="${col}" text-anchor="middle" letter-spacing="3">${txt}</text>`; };
  const pin = k > 0.55 ? `<circle cx="${Bp[0]}" cy="${Bp[1]}" r="${10 + 40 * ((k * 3) % 1)}" fill="none" stroke="#ff3b2f" stroke-width="5" opacity="${1 - ((k * 3) % 1)}"/><circle cx="${Bp[0]}" cy="${Bp[1]}" r="13" fill="#ff3b2f" stroke="#fff" stroke-width="4"/>` +
    `<g transform="translate(${Bp[0]},${Bp[1] - 70})"><rect x="-190" y="-44" width="380" height="64" rx="10" fill="#111" stroke="#ffd400" stroke-width="4"/><text x="0" y="0" font-family="Lab" font-weight="900" font-size="38" fill="#ffd400" text-anchor="middle">SWORD BEACH</text></g>` : '';
  return `<svg style="position:absolute;left:0;top:0;opacity:${a}" width="${W}" height="${H}"><defs><radialGradient id="sea" cx="50%" cy="45%" r="70%"><stop offset="0" stop-color="#2f5d7c"/><stop offset="1" stop-color="#12283a"/></radialGradient></defs>
    <rect width="${W}" height="${H}" fill="url(#sea)"/><path d="${d}" fill="#d8cca8" stroke="#5a4a30" stroke-width="2.5" fill-rule="evenodd"/>
    ${lab(-1.6, 51.35, 'ENGLAND', 54)}${z < 0.5 ? lab(-0.9, 49.0, 'FRANCE', 54) : ''}${z < 0.6 ? lab(-1.2, 50.05, 'ENGLISH CHANNEL', 30, '#bcd4e4') : ''}
    <line x1="${A[0]}" y1="${A[1]}" x2="${mx}" y2="${my}" stroke="#ff3b2f" stroke-width="14" stroke-linecap="round" stroke-dasharray="2 26"/>${pin}</svg>`;
}
// 0 hook: inside the landing craft the ramp slams down onto Sword Beach; commandos pour out; then the piper steps up with his pipes
function m_hook({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(0);
  const L = craft(sc, V(0, 0.05, -11)); L.g.rotation.y = 0; const men = [0, 1, 2, 3].map(i => commando(sc, { h: (i % 2) * 0.04 })); const pp = piper(sc);
  const bm = [greyBoom(boom(sc, V(-6, 0, 3), 1.0, 3)), greyBoom(boom(sc, V(7, 0, 6), 0.9, 6))];
  const C0 = [WORD['only@l1'] - B(0) - 0.15];
  const A1 = 1.25, MT = 2.4;   // FB order: 0-1.25 s the strongest moment (piper playing as a shell bursts), 1.25-2.4 s the map, then the landing
  const bA = greyBoom(boom(sc, V(4.2, 0, -5.0), 1.7, 11));
  return { scene: sc, camera: c, update(T0) { const t = Math.max(0, T0 - MT); TT = T0; tickW(w, T0); const sg = SEG(T0, C0); L.set(easeOut(range(t, 0.0, 0.55))); bA.set(T0 - 0.12);
    if (T0 < A1) { pp.root.position.set(0.6, 0, -2.2 + T0 * 0.9); pp.play(T0 + 2, { face: 0 }); const hp = pp.headPos(); place(c, [hp.x - 1.5 + T0 * 0.2, 1.05, hp.z + 3.7 - T0 * 0.3], [hp.x + 1.3, 1.6, hp.z - 2]);
      men.forEach(m => m.root.position.set(0, -50, 0)); const s = shake(T0, T0 > 0.15 && T0 < 0.6 ? 10 : 2, 1); c.position.x += s[0]; c.position.y += s[1];
      return FX({ gfx: HOOK(W, H, T0, 'NO RIFLE.<br>ONLY BAGPIPES') + LAB_DD(W, H) }); }
    men.forEach((m, i) => { const u = Math.max(0, t - 0.5 - i * 0.28); m.root.position.set((i % 2 ? 0.7 : -0.7), 0, -12.5 + u * 4.2); m.pose('jog', t * 1.1 + i * 0.3, { face: 0, inPlace: true, loop: true }); });
    const pu = Math.max(0, T0 - C0[0] + 0.2); pp.root.position.set(0.1, 0, -10.6 + Math.min(pu * 1.1, 2.2)); pp.play(t, { face: 0 });
    bm[0].set(t - 0.9); bm[1].set(t - 2.1);
    if (sg === 0) { place(c, [0.0, 1.35, -16.0 + t * 0.35], [0, 0.9, -4]); }   // from the back of the boat: the ramp drops, the beach, men run out
    else { const u = easeOut(range(T0, C0[0], d)); const hp = pp.headPos(); place(c, [hp.x + 1.1 - u * 0.2, hp.y - 0.25, hp.z + 1.6 - u * 0.25], [hp.x - 0.05, hp.y - 0.35, hp.z]); }   // his face and pipes as he steps up
    const s = shake(t, (t > 0.45 && t < 0.75) ? 9 : 1.8, 1); c.position.x += s[0]; c.position.y += s[1];
    return FX({ dof: sg ? { focus: 1.8, aperture: 0.004, maxblur: 0.008 } : undefined, gfx: (T0 < MT + 0.12 ? MAP(W, H, (T0 - A1) / (MT - A1), T0 < MT ? 1 : 1 - (T0 - MT) / 0.12) : '') + HOOK(W, H, T0, 'NO RIFLE.<br>ONLY BAGPIPES') + (sg ? TAG(c, W, H, pp.pipes.children[0].getWorldPosition(V()), 'BAGPIPES', 60, 250, '#ffd400', C0[0] + 0.2) : '') });
  } };
}
// 1 the rule: wide on the beach, the piper marches out of the craft into the chaos; label + BANNED stamp
function m_rule({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(1); const pp = piper(sc); const L = craft(sc, V(-3, 0.05, -11)); L.set(1);
  const men = [0, 1, 2, 3, 4].map(i => commando(sc, { h: (i % 3) * 0.03 })); const bm = greyBoom(boom(sc, V(9, 0, 4), 1.1, 4));
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(-3 + t * 0.9, 0, -6.5 + t * 0.6); pp.play(t + 1, { face: 0.9 });
    men.forEach((m, i) => { m.root.position.set(-6 + i * 2.1, 0, -7 + (t * 3.2 + i * 1.3) % 9); m.pose('run', t + i * 0.4, { face: 0, inPlace: true, loop: true }); }); bm.set(t - 0.8);
    const u = easeInOut(range(t, 0, d)); const px = pp.root.position; place(c, [px.x + lerp(3.4, 2.9, u), 1.55, px.z + lerp(3.6, 3.1, u)], [px.x - 0.3, 1.15, px.z]);
    return FX({ gfx: BIG(H, 'PIPES BANNED<br>IN BATTLE', t - 0.35) });
  } };
}
// 2 Lord Lovat turns to him: "That's the English War Office. You and I are Scottish."
function m_lovat({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(2); const pp = piper(sc); const lv = commando(sc, { h: 0.12 });
  const C2 = [WORD['that@l4'] !== undefined ? WORD['that@l4'] - B(2) - 0.1 : 1.3];
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(0.5, 0, -3); pp.play(t * 0.25, { clip: 'idle', face: -Math.PI / 2 }); lv.root.position.set(-0.6, 0, -3); lv.pose('talk', t, { face: Math.PI / 2, inPlace: true, loop: true });
    if (SEG(t, C2) === 0) place(c, [0.0, 1.5, 1.4], [0, 1.35, -3]);   // two-shot: commander and piper face to face
    else { const hp = lv.headPos(); place(c, [hp.x + 1.0, hp.y - 0.05, hp.z + 1.05], [hp.x, hp.y - 0.08, hp.z]); }   // over the piper's shoulder onto Lovat as he says it
    return FX({ gfx: TAG(c, W, H, lv.headPos().add(V(0, 0.2, 0)), 'LORD LOVAT', 60, -260, '#ffd400', 0.2) });
  } };
}
// 3 he marches up and down the beach playing while the landing goes on around him: tracking shot, bursts, men diving
function m_march({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(3); const pp = piper(sc);
  const men = [0, 1, 2, 3, 4, 5].map(i => commando(sc, { h: (i % 3) * 0.03 })); const bms = [[-3, 6, 0.5], [8, 7, 1.7], [2, -8.5, 2.6]].map(([x, z, tt], i) => ({ b: greyBoom(boom(sc, V(x, 0, z), 1.0, 3 + i)), tt }));
  const trs = [0, 1, 2].map(i => tracer(sc, V(-10 + i * 6, 1.0, 30), V(4 - i * 5, 0.2, -10), 0xffb060, 3));
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); const x = -4 + t * 1.0; pp.root.position.set(x, 0, -3.4); pp.play(t, { face: Math.PI / 2 });
    men.forEach((m, i) => { const dv = i % 3 === 0; m.root.position.set(-8 + i * 3.1, 0, 2.5 - (i % 2) * 2 + (dv ? 0 : -((t * 2.6 + i) % 6))); m.pose(dv ? 'dive' : 'run', dv ? Math.min(t * 0.8 + i * 0.1, 1.6) : t + i * 0.3, { face: dv ? Math.PI : Math.PI, inPlace: true, loop: !dv }); });
    bms.forEach(o => o.b.set(t - o.tt)); trs.forEach((tr, i) => tr.set((t * 1.5 + i * 0.33) % 1));
    place(c, [x + 0.6, 1.45, 0.6], [x - 0.2, 1.25, -3.4]); const s = shake(t, bms.some(o => t > o.tt && t < o.tt + 0.4) ? 7 : 1.5, 3); c.position.x += s[0]; c.position.y += s[1];
    return FX({ gfx: TAG(c, W, H, pp.headPos().add(V(0, 0.2, 0)), 'BILL MILLIN, 21', -60, -300, '#ffd400', 0.3) });
  } };
}
// 4 a German sniper in a concrete bunker has him in the scope
function m_sniper({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(4); const pp = piper(sc);
  const bk = new THREE.Group(); bk.position.set(-2, 0, 16); sc.add(bk); const cm = pbr('concrete_layers', 1.5, { metal: 0, color: 0xb8b4ac });
  const roof = new THREE.Mesh(new THREE.BoxGeometry(6, 0.6, 4), cm); roof.position.y = 2.3; bk.add(roof); const back = new THREE.Mesh(new THREE.BoxGeometry(6, 2.4, 0.5), cm); back.position.set(0, 1.0, 2); bk.add(back);
  const fr = new THREE.Mesh(new THREE.BoxGeometry(6, 1.3, 0.5), cm); fr.position.set(0, 0.45, -2); bk.add(fr); for (const x of [-2.6, 2.6]) { const sd = new THREE.Mesh(new THREE.BoxGeometry(0.5, 2.4, 4), cm); sd.position.set(x, 1.0, 0); bk.add(sd); }
  bk.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  const sn = makePro(sc, { who: 'pzgren', height: 1.78, helmet: 'own' }); const rifle = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 1.1, 8), new THREE.MeshStandardMaterial({ color: 0x2a2218, roughness: 0.5 })); rifle.userData.noClip = true; sc.add(rifle);
  const C4 = [1.4];
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(-6 + t * 0.9, 0, -4); pp.play(t, { face: Math.PI / 2 });
    sn.root.position.set(-2, 0.15, 16.5); sn.pose('crouch', t, { face: Math.PI, inPlace: true, loop: true }); const hl = sn.hand('l'), hr = sn.hand('r'); rifle.position.copy(hl.clone().lerp(hr, 0.5)); rifle.lookAt(pp.headPos()); rifle.rotateX(Math.PI / 2);
    const sg = SEG(t, C4);
    if (sg === 0) { const hp = sn.headPos(); const u = easeOut(range(t, 0, C4[0])); place(c, [hp.x + 0.5 - u * 0.2, hp.y + 0.3, 13.0 + u * 0.4], [hp.x, hp.y - 0.05, hp.z]); }   // behind the sniper in the bunker slit
    else { const tg = pp.headPos(); const from = V(-2, 1.4, 14); const dir = tg.clone().sub(from).normalize(); c.fov = 9; place(c, [from.x, from.y, from.z], [tg.x, tg.y - 0.25, tg.z]); }   // through the scope
    return FX({ gfx: (sg ? SCOPE(W, H, eo((t - C4[0]) / 0.2)) : '') + (sg === 0 ? TAG(c, W, H, sn.headPos().add(V(0, 0.2, 0)), 'GERMAN SNIPER', -60, -280, '#ff6a4a', 0.2) : '') });
  } };
}
// 5 "They thought he had gone mad": the sniper lowers his rifle; the piper plays on, oblivious
function m_mad({ makeStage, W, H }) {
  const w = sword(makeStage); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(5); const pp = piper(sc);
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(-1 + t * 0.9, 0, -4); pp.play(t + 3, { face: Math.PI / 2 });
    const hp = pp.headPos(); const u = easeOut(range(t, 0, d)); place(c, [hp.x + 2.6 - u * 0.4, hp.y - 0.05, hp.z + 2.3 - u * 0.3], [hp.x, hp.y - 0.05, hp.z]);   // face sits below the BIG text
    return FX({ gfx: BIG(H, "\"HE'S MAD!\"", t - 0.3) });
  } };
}
// 6 today: the bronze statue of Bill Millin on the seafront at Colleville-Montgomery, piping toward the beach
function m_statue({ makeStage, W, H }) {
  const w = sword(makeStage, { sky: 'kloofendal_misty_morning_puresky_4k', az: 1.4 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(6); const pp = piper(sc);
  const br = new THREE.MeshStandardMaterial({ color: 0x6a4a2a, metalness: 0.95, roughness: 0.38 }); pp.root.traverse(o => { if (o.isMesh) o.material = br; }); pp.pipes.traverse(o => { if (o.isMesh) o.material = br; });
  const plinth = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.5, 1.4), pbr('chipped_concrete', 1, { metal: 0, color: 0xd8d0c4 })); plinth.position.set(0, 0.75, 4); plinth.castShadow = plinth.receiveShadow = true; sc.add(plinth);
  pp.root.position.set(0, 1.5, 4); pp.play(0.6, { face: -0.4 }); pp.pose('march', 0.6, { face: -0.4, inPlace: true, loop: true, ground: false }); pp.play(0.6, { face: -0.4 });
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(0, 1.5, 4); pp.play(0.6, { face: -0.4 });
    const a = lerp(0.9, 0.35, easeInOut(range(t, 0, d))); place(c, [Math.sin(a) * 4.2, 2.0, 4 + Math.cos(a) * 4.2], [0, 2.4, 4]);
    return FX({ exposure: 1.2, gfx: TAG(c, W, H, V(0, 3.4, 4), 'NORMANDY, TODAY', -40, -220, '#ffd400', 0.4) });
  } };
}
// debug turntable of the piper (index.html?dbg=1&ang=deg&dist=m&y=m)
function m_dbg({ makeStage, W, H }) { const Q = new URLSearchParams(location.search); const w = sword(makeStage); const sc = w.scene; const c = cam(40); const pp = piper(sc);
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); pp.root.position.set(0, 0, 0); pp.play(t, { face: 0 }); const a = (+Q.get('ang') || 0) * Math.PI / 180, r = +Q.get('dist') || 2.2, y = +Q.get('y') || 1.1;
    place(c, [Math.sin(a) * r, y + 0.1, Math.cos(a) * r], [0, y, 0]); return FX({}); } }; }
const BUILD0 = [m_hook, m_rule, m_lovat, m_march, m_sniper, m_mad, m_statue]; const BUILD = new URLSearchParams(location.search).has('dbg') ? [m_dbg, ...BUILD0.slice(1)] : BUILD0;
const CUTS = BUILD.map(() => []);
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
