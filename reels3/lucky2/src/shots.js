// "Lucky": Marine Sherman on Iwo Jima - Military Short 17 (21 Dec 2026, Cobra King standard). Facts: see witness/lucky/make.py.
// Sources: Wikipedia M4A3E2 "Jumbo" (extra 1.5 in plate on the glacis, ~4 in hull front, ~6 in turret front, 254 built, led columns); Cobra King first into Bastogne 26 Dec 1944.
// Models: M4 Sherman by barking_dogo, Tiger I by Miron (CC-BY). GI = real MakeHuman person on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, flare, glowTex, boom, sparkBurst, smokeSprite, xray, glow, noiseTex, muzzle, tracer, snowfall } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';
import { loadPros, makePro, OD, OD_DARK } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['belfast_sunset_puresky_4k', 'kloofendal_48d_partly_cloudy_puresky_2k'], texs: ['rock_ground', 'burned_ground_01', 'forest_ground_04', 'leaves_forest_ground'], models: ['tree_small_02', 'island_tree_02', 'namaqualand_boulder_02', 'namaqualand_boulder_04', 'rock_07', 'rock_09', 'dead_tree_trunk', 'dead_tree_trunk_02', 'tree_stump_01', 'tree_stump_02', 'old_military_crate', 'wooden_military_crate', 'metal_jerrycan_green'] });

globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_grandpa'], { walk_in: K('walk_in'), ch_pat: K('ch_pat'), kn_proud: K('kn_proud') });
await preload(['sherman2', 'tiger', 'shell']);
const Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { kn_look: K('kn_look'), walk_in: K('walk_in'), fb_sprint: K('fb_sprint'), q_Interact: Q('q_Interact'), q_Fixing_Kneeling: Q('q_Fixing_Kneeling'), q_Sprint_Loop: Q('q_Sprint_Loop') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.1, B(1) + 1.5, 'IWO JIMA, 1945', 52],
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
// ---------- the GI ----------
function gi(scene, who = 'real_teen', tint = '#6e7048') {
  const p = makeReal({ who, height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|jean/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true); p.helm = h;
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0, roll = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, roll * 0.5], head: [pitch * 0.6, yaw * 0.9, roll * 0.5] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };

function stahlhelm(h) {
  const prof = [[0, 1], [0.34, 0.97], [0.6, 0.87], [0.8, 0.68], [0.9, 0.46], [0.95, 0.24], [0.97, 0.02], [1.04, -0.14], [1.2, -0.3], [1.36, -0.38]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(prof, 72); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), rr = Math.hypot(x, z) || 1, sx = x / rr, cz = z / rr; const low = 1 - clamp(y / 0.9);
    P.setY(i, y - (0.6 * sx * sx + 0.45 * Math.max(0, -cz)) * low * 0.9 + 0.1 * Math.max(0, cz) * low); }
  g.computeVertexNormals(); h.shell.geometry = g; h.shell.material = new THREE.MeshStandardMaterial({ color: 0x4c5048, roughness: 0.7, metalness: 0.25, side: THREE.DoubleSide });
  h.helmet.children.forEach(o => { if (o !== h.shell) o.visible = false; }); for (const k of ['hL', 'hR', 'frame', 'strapC', 'buckle', 'under']) if (h[k] && h[k].isObject3D) h[k].visible = false;
  h.helmet.position.y += 0.03; h.helmet.rotation.x -= 0.08;
}
function hideStrap(p) { if (p.helm) { p.helm.strapC.visible = p.helm.hL.visible = p.helm.hR.visible = false; if (p.helm.buckle) p.helm.buckle.visible = false; } }
function gi2(scene, x, z, ry, who = 'real_teen', tint) { const p = gi(scene, who, tint); p.root.position.set(x, 0, z); p.root.rotation.y = ry; p.root.traverse(o => { if (o.isMesh && o.userData.hair) o.visible = false; }); hideStrap(p); return p; }

// one Sherman T48 track link (rubber chevron pad on a steel shoe, end connectors), ~0.42 m x 0.15 m
const LINK = (() => { const g = new THREE.Group(); const st = new THREE.MeshStandardMaterial({ color: 0x7a7068, metalness: 0.6, roughness: 0.5 }); const ru = new THREE.MeshStandardMaterial({ color: 0x2a2826, roughness: 0.9 });
  const sh = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.03, 0.42), st); const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.46, 8), st); pin.rotation.x = Math.PI / 2; pin.position.x = 0.075; g.add(pin); g.add(sh);
  for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.04, 0.04), st); c.position.set(0, 0.01, s * 0.23); g.add(c); const v = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.025, 0.17), ru); v.position.set(0, 0.027, s * 0.1); v.rotation.y = s * 0.35; g.add(v); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; })();

// ---------- Normandy 1944: hedgerow field; Sherman (gun +x) with spare track links welded over the glacis ----------
function field(makeStage, { links = 1, extra = [] } = {}) {
  const scene = makeStage({ shadowSize: 18, sunDir: [-6, 4.5, 3], sun: 2.4 });   // low evening sun
  setSky(scene, 0x47689a, 0xb89a86, 0xf2c48e, 0x6a6a48); scene.children.filter(o => o.isDirectionalLight).forEach((l, i) => { if (i === 0) l.color.set(0xffd2a0); });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe8efe4); h.groundColor.set(0x5a5a36); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#6e7a40', '#4a5228', { rep: 34, seed: 9 }); scene.fog = new THREE.Fog(0xd9bf9c, 30, 140);
  let s = 21; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const hms = [0x3e5226, 0x34481f, 0x4a5e2c].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 1 }));
  for (let i = 0; i < 160; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55 + rn() * 0.5, 2), hms[i % 3]); const row = i % 2; b.position.set(-34 + (i >> 1) * 0.85 + rn() * 0.5, 0.5 + rn() * 1.3, row ? -12 - rn() * 1.5 : 14 + rn() * 1.5); b.castShadow = true; scene.add(b); }
  const bank = new THREE.MeshStandardMaterial({ color: 0x4a4228, roughness: 1 }); for (const z of [-12.5, 14.5]) { const e = new THREE.Mesh(new THREE.BoxGeometry(80, 0.8, 2.4), bank); e.position.set(0, 0.3, z); scene.add(e); }
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  const dust = new THREE.Group(); for (let i = 0; i < 9; i++) { const p = smokeSprite(0xb09a78); p.userData.i = i; dust.add(p); } dust.position.set(tb.min.x - 0.4, 0.3, 0); T.add(dust); dust.visible = false;
  T.userData.dust = (t, on = true) => { dust.visible = on; dust.children.forEach(p => { const a = (t * 1.3 + p.userData.i / 9) % 1; p.position.set(-a * 3.5, 0.2 + a * 1.2, (p.userData.i % 3 - 1) * 1.1 + Math.sin(p.userData.i) * 0.3); p.scale.setScalar(1.2 + a * 3); p.material.opacity = 0.45 * (1 - a); }); };
  // glacis: ray-cast from the front (+x side, looking -x) over a grid; keep hits on the sloped front plate
  const hull = []; T.traverse(o => { if (o.isMesh) hull.push(o); }); const rc = new THREE.Raycaster(); const L = new THREE.Group(); T.add(L); const spots = [];
  const hits = []; for (const y of [1.15, 1.3, 1.45]) for (const z of [-0.3, 0, 0.3]) { rc.set(V(tb.max.x + 2, y, z), V(-1, 0, 0)); const hh = rc.intersectObjects(hull, false)[0]; if (hh) hits.push(hh.point.clone()); }
  hits.sort((a, b) => a.y - b.y); const lo = hits.slice(0, 3), hi = hits.slice(-3); const avg = arr => arr.reduce((m, p) => m.add(p), V()).multiplyScalar(1 / arr.length);
  const pLo = avg(lo), pHi = avg(hi); const up = pHi.clone().sub(pLo); up.z = 0; up.normalize(); const nrm = V(up.y, -up.x, 0); if (nrm.x < 0) nrm.negate();   // slope direction + outward normal in the x-y plane
  const base = pLo.clone().addScaledVector(up, -0.12).addScaledVector(nrm, 0.07); base.z = 0;
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(up, nrm, up.clone().cross(nrm)));
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.06, 2.0), new THREE.MeshStandardMaterial({ color: 0x5a6640, roughness: 0.55, metalness: 0.4, map: noiseTex('#6a7448', '#4e5834', { seed: 5, rep: 2, blobs: 600 }) }));
  plate.position.copy(base).addScaledVector(up, 0.5).addScaledVector(nrm, -0.02); plate.quaternion.copy(q); plate.castShadow = true; plate.userData.noClip = true; L.add(plate);
  const weld = new THREE.Mesh(new THREE.BoxGeometry(0.97, 0.02, 2.02), new THREE.MeshStandardMaterial({ color: 0x3a3a30, roughness: 0.6, metalness: 0.5 })); weld.position.copy(plate.position).addScaledVector(nrm, -0.035); weld.quaternion.copy(q); L.add(weld);
  spots.push({ p: base.clone().addScaledVector(up, 0.5).addScaledVector(nrm, 0.03) }); const plateN = nrm.clone(), plateUp = up.clone(), plateBase = plate.position.clone();
  L.visible = !!links;
  return { scene, T, tb, L, plate, plateN, plateUp, plateBase, spots, front: spots[0].p.clone() };
}
const DUMMY = () => {
  return {};
};
const glowRing = (col = 0xff4a3a) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 })); s.scale.setScalar(0.5); return s; };
function jetFX(scene) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.05, 1, 8), glow(0xffd080, 2.2)); m.rotation.z = Math.PI / 2; m.visible = false; scene.add(m); return m; }

function tiger(scene, x = 46, z = -9) { const T = model('tiger'); T.rotation.y = Math.PI; T.position.set(x, 0, z); scene.add(T); T.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(T); return { T, muzzle: V(b.min.x - 0.2, 2.05, z) }; }
function road(scene, snow = false) { const r = new THREE.Mesh(new THREE.PlaneGeometry(200, 4.4), new THREE.MeshStandardMaterial({ color: snow ? 0xb8b6ae : 0x8a7a5a, roughness: 1, map: noiseTex(snow ? '#c4c2ba' : '#8a7a5a', snow ? '#9a9890' : '#6a5c40', { seed: 4, rep: 30, blobs: 900 }) })); r.rotation.x = -Math.PI / 2; r.position.y = 0.012; scene.add(r); return r; }
function streak(scene) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 1, 8), glow(0xffd080, 2.6)); m.visible = false; scene.add(m); return m; }
const aim = (m, a, b) => { const d = b.clone().sub(a); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, Math.max(0.01, d.length()), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
// shell from a (muzzle) to the Jumbo's plate, then ricochet up and away; returns {set(t)} for t since fire
function bounceFX(scene, from, hitP, out) { const sh = streak(scene), ri = streak(scene), sp = sparkBurst(scene, hitP, out, { n: 80, len: 1.6, seed: 9 }); const fl = glowRing(0xffd890); fl.scale.setScalar(1.4); scene.add(fl); fl.position.copy(hitP);
  return { set(a, tt = 0.25) { tt = tt || 0.25; const u = range(a, 0, tt); sh.visible = a > 0 && u < 1; if (sh.visible) aim(sh, from.clone().lerp(hitP, Math.max(0, u - 0.25)), from.clone().lerp(hitP, u));
    const r = a - tt; ri.visible = r > 0 && r < 0.35; if (ri.visible) aim(ri, hitP.clone().addScaledVector(out, r * 6), hitP.clone().addScaledVector(out, r * 6 + 1.4)); sp.set(r >= 0 ? r : -1); fl.material.opacity = r > 0 ? Math.exp(-r * 6) : 0; } }; }


const PINE = (() => { const g = new THREE.Group(); const dk = new THREE.MeshStandardMaterial({ color: 0x1f3324, roughness: 1 }), sn = new THREE.MeshStandardMaterial({ color: 0xdfe4ea, roughness: 0.9 }), tr = new THREE.MeshStandardMaterial({ color: 0x3a2a1e, roughness: 1 });
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 1.6, 6), tr); t.position.y = 0.8; g.add(t);
  [[2.2, 2.6, 1.6], [1.7, 2.2, 2.9], [1.15, 1.9, 4.0], [0.6, 1.4, 4.9]].forEach(([r, h, y], i) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 9), dk); c.position.y = y; c.castShadow = true; g.add(c);
    const cs = new THREE.Mesh(new THREE.ConeGeometry(r * 0.82, h * 0.42, 9), sn); cs.position.y = y + h * 0.3; g.add(cs); }); return g; })();
function winter(makeStage, opts = {}) {
  const w = field(makeStage, opts); const sc = w.scene;
  setSky(sc, 0x3c4a66, 0x8a94a8, 0xe9b98a, 0xc8ccd2); ground(sc, '#dfe2e6', '#b9bec6', { rep: 30, seed: 4 }); sc.fog = new THREE.Fog(0xb9b4b4, 25, 110);
  sc.traverse(o => { if (o.isMesh && o.geometry && o.geometry.type === 'IcosahedronGeometry') { o.material = o.material.clone(); o.material.color.set(0x52604e); } if (o.isMesh && o.geometry && o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80) { o.material = o.material.clone(); o.material.color.set(0xd8dce2); } });
  sc.children.filter(o => o.isDirectionalLight).forEach((l, i) => { if (i === 0) { l.color.set(0xffc890); l.intensity *= 0.9; } });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xc8d4e8); h.groundColor.set(0x8a8c90); });
  let s = 5; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 90; i++) { const p = PINE.clone(); const side = i % 2 ? 1 : -1; p.position.set(-60 + rn() * 140, 0, side * (9 + rn() * 24)); p.scale.setScalar(0.8 + rn() * 0.7); p.rotation.y = rn() * 6; sc.add(p); }
  snowfall(sc, [0, 0, 0], { n: 2600, r: 26, h: 12, size: 0.07 }); road(sc, true);
  return w;
}
// turret hatch spot on the Sherman model (local coords, gun +x); the commander's hips sit 0.95 m under it
const _hy = new WeakMap();
const surf = (T, from, dir) => { const ms = []; T.traverse(o => { if (o.isMesh && !o.userData.noClip && o.visible) ms.push(o); }); const rc = new THREE.Raycaster(T.localToWorld(from.clone()), dir.clone().normalize()); const h = rc.intersectObjects(ms, false)[0]; return h ? T.worldToLocal(h.point.clone()) : null; };
function HATCH(tb, T) { if (!T) return V(tb.max.x - 3.4, 2.6, -0.35); if (!_hy.has(T)) { T.updateMatrixWorld(true); const h = surf(T, V(tb.max.x - 3.4, 8, 0.35), V(0, -1, 0)); _hy.set(T, h ? Math.min(h.y, 2.9) : 2.6); } return V(tb.max.x - 3.4, _hy.get(T), 0.35); }
// side armour surface point (local) at x, y on the +z side
const SIDE = (w, x, y) => { w.T.updateMatrixWorld(true); const h = surf(w.T, V(x, y, 6), V(0, 0, -1)); return h ? h.add(V(0, 0, 0.03)) : V(x, y, w.tb.max.z + 0.03); };
function commander(w, clip = 'kn_look') { const p = makePro(w.T, { who: 'pzgren', hue: OD_DARK, height: 1.78, cap: true }); const h = HATCH(w.tb, w.T); p.root.position.set(h.x, h.y - 1.02, h.z); p.root.rotation.y = Math.PI / 2; p.clip = clip;
  p.root.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); return p; }
const SHERM_MUZZLE = tb => V(tb.max.x + 0.15, tb.max.y - 0.62, 0);
function guns(w, targets) {   // 75 mm flash + bow MG tracers (all on the tank, so they ride with it)
  const mz = muzzle(w.T, SHERM_MUZZLE(w.tb), V(1, 0, 0), 2.0); const bow = V(w.tb.max.x - 0.9, 1.35, 0.45);
  const trs = targets.map((tg, i) => tracer(w.T, bow, tg, 0xffb060, 3));
  return { mz, set(t, fires) { let f = 0; for (const tf of fires) if (t > tf) f = Math.max(f, Math.exp(-(t - tf) * 9)); mz.set(f);
    trs.forEach((tr, i) => tr.set(((t * 2.6 + i / trs.length) % 1))); } };
}
function textPlane(txt, w, h, { color = '#f2efe0', font = '900 64px Lab, sans-serif', cw = 512, chh = 128 } = {}) { const cv = document.createElement('canvas'); cv.width = cw; cv.height = chh; const g = cv.getContext('2d'); g.fillStyle = color; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, cw / 2, chh / 2 + 2);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false })); m.userData.noClip = true; return m; }

// ================= LUCKY (21 Dec 2026): Marine Sherman on Iwo Jima, nails/wood/tracks, lost in a forest, found 2002, vet aged 100 =================
const MARINE = [92, 98, 64], MARINE_D = [78, 84, 56], JAP = [150, 128, 78];
// Iwo Jima: black volcanic sand terraces, Mount Suribachi in the haze, shell craters, wrecked pillboxes, burnt stumps, smoke columns
function iwo(makeStage, opts = {}) {
  const w = field(makeStage, { links: 0 }); const sc = w.scene;
  // drop every cheap primitive from the base field (hedges, banks, flat ground plane)
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80) || (o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 400))).forEach(o => o.visible = false);
  const key = sc.userData.key; key.color.set(0xffbf7a); key.intensity = 4.2;
  realSky(sc, opts.sky || 'belfast_sunset_puresky_4k', { az: opts.sunAz ?? 2.6, bg: 0.9, env: 0.55, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xc8c4d0); h.groundColor.set(0x3a3430); h.intensity = 0.35; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.5; l.color.set(0xa8b8d8); });
  // shadow box follows the action, soft and wide
  const c = key.shadow.camera; c.left = c.bottom = -16; c.right = c.top = 16; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 3;
  // black volcanic ash: scanned gravel darkened + burnt patches, real dips and shell craters, flat where the tank drives
  terrain(sc, { a: 'rock_ground', b: 'burned_ground_01', tint: 0x6e6862, tintB: 0x8a8078, rep: 3.0, amp: 1.2, flat: [[0, 0, 10], [-14, 0, 6], [14, 0, 6]], craters: 34, seed: 7 });
  sc.fog = new THREE.FogExp2(0xb4a090, opts.fog ?? 0.0065);
  // Suribachi on the horizon: big jagged volcano, hazy
  // Suribachi on the horizon: smooth volcanic cone with eroded gullies and a flat crater rim, hazed by the fog
  const prof = []; for (let i = 0; i <= 40; i++) { const u = i / 40; prof.push(new THREE.Vector2(lerp(80, 18, Math.pow(u, 0.8)), 40 * Math.sin(u * Math.PI / 2) * (1 - 0.12 * Math.sin(u * 9)))); } prof.push(new THREE.Vector2(12, 39), new THREE.Vector2(0.1, 36));
  const mg = new THREE.LatheGeometry(prof, 160); const mp = mg.attributes.position;
  for (let i = 0; i < mp.count; i++) { const x = mp.getX(i), y = mp.getY(i), z = mp.getZ(i), a = Math.atan2(z, x); const gul = Math.pow(Math.abs(Math.sin(a * 23 + Math.sin(a * 7) * 1.5)), 4) * 5.5 + Math.sin(a * 61 + y * 0.2) * 0.5;
    const r = Math.hypot(x, z); const k = r > 1 ? (r - gul * Math.min(1, y / 20) * (1 - y / 70)) / r : 1; mp.setXYZ(i, x * k, y + Math.sin(a * 5) * 1.5 * (y / 58), z * k); }
  mg.computeVertexNormals();
  const sm = new THREE.Mesh(mg, new THREE.MeshStandardMaterial({ color: 0x8a7a6c, roughness: 1 })); sm.position.set(-170, -6, -150); sc.add(sm);
  // scanned boulders + small rocks, splintered palm/tree trunks, Marine supply crates and jerrycans
  const clr = [[0, 0, 9], [-14, 0, 5], [14, 0, 5], [-24, 0, 4], [24, 0, 4]];
  scatter(sc, ['namaqualand_boulder_02', 'namaqualand_boulder_04'], 26, { area: [-70, 70, -70, 70], size: [1.2, 3.6], clear: clr.map(([x, z, r]) => [x, z, r + 4]), seed: 11, sink: 0.25, tintC: 0x6a6460 });
  scatter(sc, ['rock_07', 'rock_09'], 90, { area: [-40, 40, -30, 30], size: [0.15, 0.7], clear: clr, seed: 5, sink: 0.2, tilt: 0.6, tintC: 0x5a5652 });
  scatter(sc, ['dead_tree_trunk', 'dead_tree_trunk_02', 'tree_stump_01', 'tree_stump_02'], 22, { area: [-70, 70, -60, 60], size: [1.2, 4.5], clear: clr.map(([x, z, r]) => [x, z, r + 3]), seed: 17, sink: 0.05, tilt: 0.5, tintC: 0x4a4440 });
  for (const [x, z, r] of [[-6, -6.5, 0.4], [-7.2, -7.4, 1.4], [5, 6.8, 2.2]]) { const cr = prop('wooden_military_crate', 0.9); cr.position.set(x, 0, z); cr.rotation.y = r; sc.add(cr); }
  for (const [x, z, r] of [[-5.2, -7.2, 0.3], [6.1, 6.3, 1.0]]) { const j = prop('metal_jerrycan_green', 0.48); j.position.set(x, 0, z); j.rotation.y = r; sc.add(j); }
  // smoke columns drifting on the horizon (lit, not black)
  const cols = [[-30, -40], [20, -46], [45, 30], [-38, 36]].map(([x, z], i) => smoke(sc, [x, 0, z], { n: 22, r: 3, h: 16, size: 10, color: 0x8a8078, op: 0.38, seed: 3 + i }));
  sc.userData.drift = t => cols.forEach(g => g.children.forEach(p => { p.position.y = p.userData.base.y + ((t * 0.8 + p.userData.k * 14) % 14); p.position.x = p.userData.base.x + t * 0.5; }));
  // floating ash motes catching the low sun
  const dust = snowfall(sc, [0, 0, 0], { n: 900, r: 22, h: 8, size: 0.04, seed: 4 }); dust.material.color.set(0xf0d8b8); dust.material.opacity = 0.45; sc.userData.dustP = dust;
  return w;
}
// welded nails point-up over the deck + turret top (InstancedMesh); .grow(k) 0..1 sweeps them on from the rear
function porcupine(w, { step = 0.17 } = {}) {
  const T = w.T, tb = w.tb; T.updateMatrixWorld(true); const pts = [];
  const ms = []; T.traverse(o => { if (o.isMesh && o.visible && !o.userData.noClip) ms.push(o); }); const rc = new THREE.Raycaster();
  for (let x = tb.min.x + 0.35; x < tb.max.x - 0.25; x += step) for (let z = tb.min.z + 0.25; z < tb.max.z - 0.25; z += step) {
    rc.set(T.localToWorld(V(x, 9, z)), V(0, -1, 0)); const h = rc.intersectObjects(ms, false)[0]; if (!h || !h.face) continue; const p = T.worldToLocal(h.point.clone());
    const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (n.y < 0.6 || p.y < 1.55) continue;
    if (Math.abs(p.z) < 0.22 && p.x > tb.max.x - 2.3 && p.y > 2.1) continue;   // not on the gun barrel
    pts.push(p.add(V((Math.sin(x * 91 + z * 37)) * 0.03, 0, Math.cos(x * 53 + z * 17) * 0.03))); }
  const geo = new THREE.CylinderGeometry(0.006, 0.011, 0.16, 5); geo.translate(0, 0.08, 0);
  const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: 0x8a8a86, metalness: 0.85, roughness: 0.35 }), pts.length); im.castShadow = true; im.userData.noClip = true; T.add(im);
  const head = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.016, 0.016, 0.012, 8), im.material, pts.length); head.userData.noClip = true; T.add(head);
  const xr = pts.map(p => (p.x - tb.min.x) / (tb.max.x - tb.min.x)); const M = new THREE.Matrix4(), Q0 = new THREE.Quaternion();
  const grow = (k, hot) => { pts.forEach((p, i) => { const u = clamp((k * 1.25 - xr[i] * 0.25 - (i % 7) * 0.012) / 0.12); const sc = Math.max(0.001, u);
    const tilt = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.sin(i * 7.3) * 0.12, 0, Math.cos(i * 3.1) * 0.12));
    M.compose(p, tilt, V(1, sc, 1)); im.setMatrixAt(i, M); M.compose(p.clone().add(V(0, 0.16 * sc, 0).applyQuaternion(tilt)), tilt, V(sc, 1, sc)); head.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = head.instanceMatrix.needsUpdate = true; };
  grow(1); return { im, head, pts, grow };
}
// wooden planks on both hull sides (above the tracks); .set(k) slams them in
function planks(w) { const g = new THREE.Group(); w.T.add(g); const out = [];
  const wood = [0x8a6a44, 0x7a5c3a, 0x9a7a50].map((c, i) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, map: noiseTex('#8e6e48', '#5e4428', { seed: 4 + i, rep: 1, blobs: 300, streak: 1 }) }));
  for (const zs of [1, -1]) for (let r = 0; r < 3; r++) { const y = 1.12 + r * 0.24; const p0 = SIDE(w, (w.tb.min.x + w.tb.max.x) / 2, y); const z = zs > 0 ? p0.z + 0.05 : -(p0.z + 0.05);
    const b = new THREE.Mesh(new THREE.BoxGeometry((w.tb.max.x - w.tb.min.x) * 0.62, 0.21, 0.07), wood[(r + (zs > 0 ? 0 : 1)) % 3]); b.position.set((w.tb.min.x + w.tb.max.x) / 2 - 0.2, y, z); b.castShadow = true; b.userData.noClip = true; b.userData.z0 = z; b.userData.zs = zs; b.userData.r = r; g.add(b); out.push(b); }
  return { g, set(k) { out.forEach(b => { const u = backOut(clamp(k * 1.6 - b.userData.r * 0.25), 1.2); b.position.z = b.userData.z0 + b.userData.zs * (1 - u) * 1.6; b.visible = u > 0.001; }); } }; }
// spare track links welded over the glacis (+ 2 on the turret front); .set(k) drops them on
function frontTracks(w) { const g = new THREE.Group(); w.T.add(g); const out = []; const q = w.plate.quaternion;
  for (let r = 0; r < 4; r++) for (const z of [-0.66, -0.22, 0.22, 0.66]) { const l = LINK.clone(); l.scale.setScalar(1.15); l.quaternion.copy(q); const p = w.plateBase.clone().addScaledVector(w.plateUp, -0.28 + r * 0.19).addScaledVector(w.plateN, 0.05); p.z = z; l.position.copy(p); l.userData.p0 = p.clone(); l.userData.i = r * 4 + (z + 0.66) / 0.44; g.add(l); out.push(l); }
  return { g, set(k) { out.forEach(l => { const u = backOut(clamp(k * 1.5 - l.userData.i * 0.03), 1.4); l.position.copy(l.userData.p0).addScaledVector(w.plateN, (1 - u) * 1.4); l.visible = u > 0.001; }); } }; }
// Type 99 magnetic mine ("hakobakurai"): khaki canvas disc + 4 magnets + fuse
const MINE = () => { const g = new THREE.Group(); const kh = new THREE.MeshStandardMaterial({ color: 0xd8c488, roughness: 0.85, emissive: 0x2a2208, map: noiseTex('#d0bc80', '#a89660', { seed: 3, rep: 1, blobs: 200 }) }), mg = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.8, roughness: 0.4 });
  const d = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.11, 20), kh); g.add(d); for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.06), mg); const a = i * Math.PI / 2 + 0.4; m.position.set(Math.cos(a) * 0.15, -0.055, Math.sin(a) * 0.15); g.add(m); }
  const f = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.06, 8), mg); f.position.y = 0.08; g.add(f); const band = new THREE.Mesh(new THREE.CylinderGeometry(0.152, 0.152, 0.025, 20), new THREE.MeshStandardMaterial({ color: 0xb02020, roughness: 0.7 })); g.add(band); g.scale.setScalar(1.35); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; };
const marine = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: o.hue || MARINE, height: o.height || 1.78 });
const japSoldier = sc => makePro(sc, { who: 'pzgren', hue: JAP, height: 1.66, helmetColor: 0x6e6644 });
const greyBoom = b => { const s0 = b.set; b.set = a => { s0(a); if (a < 0) return; b.g.children.forEach(o => { if (o.isPointLight) o.intensity *= 0.28; if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.material.color.set(0x8a847c); o.material.opacity *= 0.35; o.position.multiplyScalar(1.6); } }); }; return b; };
const IWO = (o = {}) => ({ exposure: 1.2, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in
const tickW = (w, t) => { if (w.scene.userData.drift) w.scene.userData.drift(t); if (w.scene.userData.dustP) w.scene.userData.dustP.position.set(Math.sin(t * 0.3) * 0.6, -((t * 0.15) % 1) * 0.6, t * 0.25); };

// 0 hook: a Japanese soldier sprints at a Sherman, a mine held up in his hands; MG tracers rip past, shells land
function l_charge({ makeStage, W, H }) {
  const w = iwo(makeStage, { sunAz: 1.9 }); const c = cam(W > H ? 40 : 46); const d = D(1); const js = japSoldier(w.scene); const mn = MINE(); w.scene.add(mn);
  w.T.rotation.y = Math.PI; w.T.position.set(9.5, 0, 0);   // tank faces -x, toward the runner
  const g = guns(w, [V(-30, 1.2, -1.5), V(-30, 1.6, 2.0), V(-30, 1.0, -3.2)]); const bm1 = greyBoom(boom(w.scene, V(4, 0, -6.5), 1.2, 3)), bm2 = greyBoom(boom(w.scene, V(-2, 0, -7.5), 1.0, 8));
  const C0 = [2.08, 3.67];
  return { scene: w.scene, camera: c, update(t0) { const sg = SEG(t0, C0); const t = sg < 2 ? t0 : C0[1] + (t0 - C0[1]) * 0.35;   // speed ramp into the insert
    TT = t0; tickW(w, t); w.T.position.x = 9.5 - t * 0.5; w.T.userData.dust(t);
    const x = Math.min(-8 + t * 2.0, w.T.position.x - w.tb.max.x - 2.4); js.root.position.set(x, 0, 0.9); js.pose('fb_sprint', t, { from: 0.2, face: Math.PI / 2, inPlace: true, loop: true });
    const hl = js.hand('l'), hr = js.hand('r'); mn.position.copy(hl.clone().lerp(hr, 0.5)).add(V(0.12, 0.02, 0)); mn.rotation.set(0.25, 0.4, 1.35);
    g.set(t, [0.9]); bm1.set(t - 0.35); bm2.set(t - 1.6);
    const dk = lerp(3.4, 2.7, easeOut(range(t, 0, d))); place(c, [x + dk, 1.5, 1.5], [x, 1.15, 0.75]);
    if (sg === 1) { const u = range(t0, C0[0], C0[1]); place(c, [x - 2.3 + u * 0.5, 0.6, 2.5], [w.T.position.x, 1.4, -0.4]); }   // low, over his shoulder: the Sherman looms
    if (sg === 2) { const m = mn.position; const u = range(t0, C0[1], d); place(c, [m.x + 0.95 - u * 0.15, m.y + 0.12, m.z + 0.55], [m.x, m.y, m.z]); }
    addShake(c, t, sg === 2 ? 0 : (t > 0.35 && t < 0.8) || (t > 1.6 && t < 2.0) ? 9 : 3.2, 1);
    return IWO({ dof: sg === 2 ? { focus: 1.1, aperture: 0.012, maxblur: 0.012 } : undefined, gfx: (sg !== 1 ? TAG(c, W, H, mn.position.clone(), 'MAGNETIC MINE', -40, 300, '#ff6a4a', sg === 2 ? C0[1] : 1.0) : '') });
  } };
}
// 1 the crew turns Lucky into a porcupine: two Marines kneel on the deck welding, nails sweep on in a wave of sparks
function l_weld({ makeStage, W, H }) {
  const w = iwo(makeStage); const c = cam(W > H ? 40 : 46); const d = D(3); const P = porcupine(w);
    const m2 = marine(w.T, { hue: MARINE_D }); const dk = surf(w.T, V(w.tb.min.x + 0.9, 8, -0.45), V(0, -1, 0)) || V(w.tb.min.x + 0.9, 1.9, -0.45); m2.root.position.copy(dk); m2.root.traverse(o => { if (o.isMesh) o.userData.noClip = true; });
  const cm = commander(w, 'kn_look');
  const arcs = [0, 1].map(i => { const f = flare(w.scene, [0, 0, 0], 0xb8e0ff, 0.45, 5); return f; }); const sp = [0, 1, 2, 3].map(i => sparkBurst(w.scene, V(0, 0, 0), V(0.3, 1, 0.2), { n: 40, len: 0.6, seed: 3 + i }));
  const nm = textPlane('LUCKY', 1.2, 0.3, { color: '#f2efe0', font: '900 70px Lab, sans-serif' }); nm.position.copy(SIDE(w, w.tb.max.x - 2.2, 1.55)); w.T.add(nm);
  const C1 = [3.27];
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t); const sg = SEG(t, C1); const k = range(t, 0.15, d - 0.3); P.grow(k);
    m2.pose('q_Interact', (t * 0.8) % 1.6, { from: 0.2, face: Math.PI / 2, inPlace: true, ground: false }); cm.pose('kn_look', t, { from: 0.6, face: Math.PI / 2 + 0.5, ground: false, inPlace: true });
    const front = w.T.localToWorld(V(lerp(w.tb.min.x + 0.4, w.tb.max.x - 1.0, clamp(k * 1.25)), 2.0, Math.sin(t * 7) * 0.4));
    arcs[0].position.copy(m2.hand('r')).add(V(0.15, -0.1, 0)); arcs[0].userData.light.visible = false; arcs[1].position.copy(front); arcs.forEach((a, i) => { const fl = 0.5 + 0.5 * Math.sin(t * (37 + i * 11)); a.material.opacity = 0.5 + 0.5 * fl; a.userData.light.intensity = 3 + 4 * fl; a.userData.light.position.copy(a.position); });
    sp.forEach((s, i) => { const a = (t * 2 + i * 0.25) % 1; s.set(a * 0.7); }); 
    const k2 = easeInOut(range(t, 0, d)); place(c, [lerp(6.6, 6.0, k2), lerp(4.5, 4.2, k2), lerp(8.4, 7.6, k2)], [1.7, 1.5, 0.2]);
    const np = w.T.localToWorld(nm.position.clone());
    if (sg === 1) { const u = easeOut(range(t, C1[0], d)); place(c, [lerp(1.6, 1.2, u), lerp(7.2, 6.4, u), lerp(3.4, 2.6, u)], [0.2, 1.8, 0]); }   // high above: a deck full of nails
    addShake(c, t, 0.8, 2);
    return IWO({ gfx: (sg === 0 ? TAG(c, W, H, np, 'SHERMAN "LUCKY"', 40, 260, '#ffd400', 0.2) : '') + (sg === 1 ? BIG(H, 'NAILS ON TOP', t - C1[0]) : '') });
  } };
}
// 2 a magnetic mine slaps onto the nails, rocks on the points, slides off and blows up in the sand (slow motion)
function l_mine({ makeStage, W, H }) {
  const w = iwo(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4); const P = porcupine(w); const mn = MINE(); w.scene.add(mn);
  const top = w.T.localToWorld((surf(w.T, V(w.tb.min.x + 1.3, 8, -0.2), V(0, -1, 0)) || V(w.tb.min.x + 1.3, 1.95, -0.2)).add(V(0, 0.17, 0)));
  const side = V(top.x, 0.08, w.tb.max.z + 1.3); const bm = greyBoom(boom(w.scene, side.clone().add(V(0, 0, 1.2)), 0.9, 6)); const tL = 0.5, tS = 1.9, tB = 2.75;
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t);
    const sl = t < tL ? t : tL + (t - tL) * 0.55;   // slow motion after the landing
    if (sl < tL) { const u = sl / tL; mn.position.copy(top).add(V(-0.6 * (1 - u), 1.6 * (1 - u * u), 0.4 * (1 - u))); mn.rotation.set(0.6 * (1 - u), 0, 0.4 * (1 - u)); }
    else if (t < tS) { const a = t - tL; mn.position.copy(top).add(V(0, Math.abs(Math.sin(a * 14)) * 0.06 * Math.exp(-a * 3), 0)); mn.rotation.set(Math.sin(a * 9) * 0.35 * Math.exp(-a * 1.2), 0, Math.cos(a * 7) * 0.3 + 0.25 * a); }
    else { const a = range(t, tS, tB); mn.position.copy(top.clone().lerp(side, a)).add(V(0, Math.sin(a * Math.PI) * 0.35, 0)); mn.rotation.set(a * 4, 0, 0.5 + a * 3); mn.visible = t < tB; }
    bm.set(t - tB);
    const k = easeOut(range(t, 0, d)); place(c, [top.x + lerp(1.7, 2.1, k), top.y + lerp(0.75, 1.0, k), top.z + lerp(2.1, 2.7, k)], [top.x - 0.1, top.y - 0.2, top.z + 0.4]);
    if (t >= tS) { const u = range(t, tS, d); place(c, [top.x + 3.2 - u * 0.4, 1.5, top.z + 8.6], [top.x - 0.2, 1.1, top.z + 1.6]); }
    addShake(c, t, t > tB && t < tB + 0.5 ? 10 : 0.5, 3);
    return IWO({ gfx: TAG(c, W, H, mn.position.clone(), 'MAGNETIC MINE', -60, 300, '#ff6a4a', 0.15) + (t > tS - 0.3 ? BIG(H, "CAN'T STICK", t - tS + 0.3) : '') });
  } };
}
// 3 wood planks slam onto the sides, spare track links onto the front; one steady 3/4 front view
function l_armour({ makeStage, W, H }) {
  const w = iwo(makeStage); const c = cam(W > H ? 40 : 46); const d = D(3); porcupine(w); const pl = planks(w), ft = frontTracks(w); const t1 = d * 0.42;
  const sp1 = sparkBurst(w.scene, w.front.clone(), V(1, 0.5, 0), { n: 60, len: 1.0, seed: 5 });
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t); pl.set(range(t, 0.05, 0.95)); ft.set(range(t, t1, t1 + 0.8)); sp1.set(t > t1 + 0.5 ? t - t1 - 0.5 : -1);
    const k = easeInOut(range(t, 0, d)); place(c, [w.tb.max.x + lerp(5.6, 5.2, k), lerp(3.0, 2.8, k), lerp(7.6, 7.0, k)], [w.tb.max.x - 1.9, 1.3, 0.3]);
    if (t >= 1.3) { const u = easeOut(range(t, 1.3, d)); const f = w.front; place(c, [f.x + 2.6 - u * 0.3, f.y + 0.9, f.z + 1.9 - u * 0.2], [f.x - 0.2, f.y, f.z]); }   // front close: tracks slam on
    addShake(c, t, (t > 0.4 && t < 0.7) || (t > t1 + 0.4 && t < t1 + 0.7) ? 4 : 0.5, 3);
    return IWO({ gfx: (t < 1.3 ? TAG(c, W, H, w.T.localToWorld(V(-0.8, 1.35, w.tb.max.z + 0.1)), 'WOOD PLANKS', -60, 260, '#ffd400', 0.5) : TAG(c, W, H, w.front.clone(), 'SPARE TRACKS', -60, 300, '#ffd400', t1 + 0.4)) });
  } };
}
// 4 Willhite drops from Lucky's front, sprints through fire to the burning Sherman "Jeannie"
function l_rescue({ makeStage, W, H }) {
  const w = iwo(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4); porcupine(w); planks(w).set(1); frontTracks(w).set(1);
  const J = model('sherman2'); J.position.set(11, 0, -3.2); J.rotation.y = 0.5; w.scene.add(J); J.updateMatrixWorld(true); const jb = new THREE.Box3().setFromObject(J); const jc = jb.getCenter(V());
  const fire = flare(w.scene, [jc.x - 1.2, jb.max.y - 0.5, jc.z], 0xff7a28, 4.5, 30); const C4 = [2.06, 3.17]; const fire2 = flare(w.scene, [jc.x - 1.6, jb.max.y - 0.2, jc.z + 0.4], 0xffb050, 2.6, 0); const sm = smoke(w.scene, [jc.x, jb.max.y, jc.z], { n: 26, r: 1, h: 9, size: 4.5, color: 0x2a2624, op: 0.7, seed: 4 });
  const wh = marine(w.scene); const sx = w.tb.max.x + 0.8, ex = jc.x - 2.6;
  const trs = [0, 1, 2, 3].map(i => tracer(w.scene, V(40, 1.2 + i * 0.3, -14 + i * 2), V(-20, 0.6 + i * 0.2, 6 - i * 1.5), 0xffb060, 3));
  const bms = [[6, -7.5, 0.35], [10, -6.5, 1.3], [17, -8.5, 2.2]].map(([x, z, tt], i) => ({ b: greyBoom(boom(w.scene, V(x, 0, z), 0.9, 4 + i)), tt }));
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t); sm.children.forEach(p => { p.position.y = p.userData.base.y + ((t * 1.2 + p.userData.k * 9) % 9); p.position.x = p.userData.base.x + ((t * 1.2 + p.userData.k * 9) % 9) * 0.25; });
    fire.material.opacity = 0.75 + 0.25 * Math.sin(t * 23); fire2.material.opacity = 0.6 + 0.4 * Math.sin(t * 31 + 1); fire2.scale.setScalar(2.6 + 0.6 * Math.sin(t * 13)); fire.userData.light.intensity = 18 + 6 * Math.sin(t * 17);
    const u = range(t, 0.2, d - 0.2); const x = lerp(sx, ex, u); wh.root.position.set(x, 0, lerp(1.4, 0.2, u)); wh.pose('fb_sprint', t, { from: 0.1, face: Math.PI / 2 - 0.1, inPlace: true, loop: true });
    trs.forEach((tr, i) => tr.set((t * 1.6 + i * 0.27) % 1)); bms.forEach(o => o.b.set(t - o.tt));
    const sg = SEG(t, C4); const wz = wh.root.position.z;
    if (sg === 0) place(c, [x + 2.4, 1.45, wz + 1.9], [x, 1.35, wz]);   // close, in front of him as he runs
    else if (sg === 1) place(c, [x - 1.4, 1.8, 8.2], [x + 1.6, 1.1, -0.6]);   // wide: across the open ground under fire
    else place(c, [x - 2.6, 1.6, wz + 2.0], [jc.x - 0.5, jb.max.y - 1.3, jc.z]);   // over his shoulder: the burning tank ahead
    addShake(c, t, bms.some(o => t > o.tt && t < o.tt + 0.4) ? 8 : 2.6, 4);
    return IWO({ gfx: (sg < 2 ? TAG(c, W, H, wh.headPos().add(V(0, 0.2, 0)), 'LEIGHTON WILLHITE', -40, -290, '#ffd400', 0.25) : '') + (sg === 2 ? TAG(c, W, H, V(jc.x, jb.max.y + 0.3, jc.z), 'TRAPPED CREW', -40, -200, '#ff6a4a', C4[1]) : '') });
  } };
}
// leafy tree for the North Carolina woods
const TREE = (() => { const g = new THREE.Group(); const tr = new THREE.MeshStandardMaterial({ color: 0x4a3a2c, roughness: 1 }); const lv = [0x3e6a2e, 0x4e7a34, 0x5a8a3a].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.95 }));
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.24, 5, 7), tr); t.position.y = 2.5; t.castShadow = true; g.add(t);
  [[0, 5.4, 0, 1.9], [0.9, 4.7, 0.3, 1.4], [-0.8, 4.9, -0.4, 1.5], [0.2, 6.3, -0.2, 1.3], [0.6, 5.8, -0.7, 1.1], [-0.5, 6.0, 0.6, 1.2]].forEach(([x, y, z, r], i) => { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 3), lv[i % 3]); b.position.set(x, y, z); b.castShadow = true; g.add(b); }); return g; })();
// the North Carolina woods: scanned forest floor, photo sky, crossed-card scanned trees
function forestWorld(sc, seed = 31, n = 90) {
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 400)).forEach(o => o.visible = false);
  const key = sc.userData.key; key.color.set(0xfff0d8); key.intensity = 3.4; realSky(sc, 'kloofendal_48d_partly_cloudy_puresky_2k', { az: 2.4, bg: 0.9, env: 0.6, key, blur: 0.04 });
  const kc = key.shadow.camera; kc.left = kc.bottom = -16; kc.right = kc.top = 16; kc.far = 60; kc.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048);
  terrain(sc, { a: 'leaves_forest_ground', b: 'forest_ground_04', tint: 0x9a8a78, tintB: 0x8a7e6c, rep: 2.6, amp: 0.8, flat: [[0, 0, 5]], craters: 0, seed: 12 }); sc.fog = new THREE.FogExp2(0xc0c2a4, 0.02);
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const hAt = sc.userData.heightAt; const TN = ['tree_small_02', 'island_tree_02'];
  for (let i = 0; i < n; i++) { const a = rn() * 6.28, r = 8 + rn() * 34; const x = Math.cos(a) * r, z = Math.sin(a) * r - 4; if (x > -3 && z > -2 && Math.abs(x * 0.73 - z * 0.69) < 6) continue;
    const tr = cardTree(TN[i % 2], 6 + rn() * 6); tr.position.set(x, hAt(x, z) - 0.1, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  scatter(sc, ['tree_stump_01', 'tree_stump_02', 'dead_tree_trunk'], 14, { area: [-25, 25, -25, 25], size: [0.6, 2.2], clear: [[0, 0, 6], [6, 6, 5]], seed: 8, sink: 0.05, tilt: 0.3 });
  scatter(sc, ['rock_07', 'rock_09'], 30, { area: [-20, 20, -20, 20], size: [0.2, 0.7], clear: [[0, 0, 5.5], [7, 7, 4]], seed: 9, sink: 0.2, tilt: 0.6, tintC: 0x8a8a80 });
  return { rn, hAt, TN }; }
// 5 left to rot: Lucky in a forest clearing, time-lapse 1946 -> 2002: sun cycles, trees grow in, the paint rusts, leaves pile up
function l_forest({ makeStage, W, H }) {
  const w = field(makeStage, { links: 0 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(5); porcupine(w); planks(w).set(1); frontTracks(w).set(1);
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80) || (o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 400))).forEach(o => o.visible = false);
  const key = sc.userData.key; key.color.set(0xfff0d8); key.intensity = 3.4; realSky(sc, 'kloofendal_48d_partly_cloudy_puresky_2k', { az: 2.4, bg: 0.9, env: 0.6, key, blur: 0.04 });
  const kc = key.shadow.camera; kc.left = kc.bottom = -16; kc.right = kc.top = 16; kc.far = 60; kc.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048);
  terrain(sc, { a: 'leaves_forest_ground', b: 'forest_ground_04', tint: 0x9a8a78, tintB: 0x8a7e6c, rep: 2.6, amp: 0.8, flat: [[0, 0, 5]], craters: 0, seed: 12 }); sc.fog = new THREE.FogExp2(0xc0c2a4, 0.02);
  let s = 31; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const young = []; const hAt = sc.userData.heightAt;
  const TN = ['tree_small_02', 'island_tree_02'];
  for (let i = 0; i < 90; i++) { const a = rn() * 6.28, r = 8 + rn() * 34; const x = Math.cos(a) * r, z = Math.sin(a) * r - 4; if (x > -3 && z > -2 && Math.abs(x * 0.73 - z * 0.69) < 6) continue;
    const tr = cardTree(TN[i % 2], 6 + rn() * 6); tr.position.set(x, hAt(x, z) - 0.1, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  for (let i = 0; i < 10; i++) { const tr = cardTree(TN[i % 2], 4.5); const x = -7 + rn() * 12, z = -(3.4 + rn() * 3); tr.position.set(x, hAt(x, z), z); tr.rotation.y = rn() * 6; tr.userData.s = 0.5 + rn() * 0.5; sc.add(tr); young.push(tr); }
  scatter(sc, ['tree_stump_01', 'tree_stump_02', 'dead_tree_trunk'], 14, { area: [-25, 25, -25, 25], size: [0.6, 2.2], clear: [[0, 0, 6], [6, 6, 5]], seed: 8, sink: 0.05, tilt: 0.3 });
  scatter(sc, ['rock_07', 'rock_09'], 30, { area: [-20, 20, -20, 20], size: [0.2, 0.7], clear: [[0, 0, 5.5], [7, 7, 4]], seed: 9, sink: 0.2, tilt: 0.6, tintC: 0x8a8a80 });
  const leaf = new THREE.MeshStandardMaterial({ color: 0x8a5a2a, roughness: 1, transparent: true }); const lp = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), leaf); const leaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.14, 0.1), leaf, 500); const M = new THREE.Matrix4();
  for (let i = 0; i < 500; i++) { const x = w.tb.min.x + rn() * (w.tb.max.x - w.tb.min.x), z = (rn() - 0.5) * 2.6; M.makeRotationFromEuler(new THREE.Euler(-Math.PI / 2, 0, rn() * 6)); M.setPosition(x, 1.95 + rn() * 0.02, z); leaves.setMatrixAt(i, M); } w.T.add(leaves); leaves.userData.noClip = true;
  const sun = sc.children.find(o => o.isDirectionalLight), hemi = sc.children.find(o => o.isHemisphereLight); const sun0 = sun.intensity, hemi0 = hemi.intensity;
  const tankM = []; w.T.traverse(o => { if (o.isMesh && o.material && o.material.color && o !== leaves) { o.material = o.material.clone(); tankM.push([o.material, o.material.color.clone()]); } });
  return { scene: sc, camera: c, update(t) { TT = t; const k = range(t, 0, d), cyc = t * 2.0;
    const day = 0.5 + 0.5 * Math.cos(cyc * Math.PI * 2); sun.intensity = sun0 * (0.2 + 0.8 * day); hemi.intensity = hemi0 * (0.45 + 0.55 * day); sc.backgroundIntensity = 0.9 * (0.35 + 0.65 * day); sc.environmentIntensity = 0.6 * (0.4 + 0.6 * day); sun.position.set(-8 * Math.cos(cyc * 6.28), 6 + 3 * Math.sin(cyc * 6.28), 4);
    tankM.forEach(([m, c0]) => m.color.copy(c0).lerp(new THREE.Color(0x7a4a2a), easeIn(k) * 0.55)); leaves.material.opacity = clamp(k * 1.6);
    young.forEach(tr => tr.scale.setScalar(Math.max(0.01, tr.userData.s * easeOut(k) * 1.4)));
    const k2 = easeInOut(k); place(c, [lerp(8.5, 7.6, k2), lerp(3.4, 3.0, k2), lerp(9.0, 8.2, k2)], [0, 1.2, 0]);
    const yr = Math.round(lerp(1946, 2002, k));
    return { exposure: 1.15, bloom: 0.35, ao: !globalThis.NOAO, film: 1, gfx: `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 120px/1 Lab;color:#fff;-webkit-text-stroke:7px #000;paint-order:stroke fill">${yr}</div>` + TAG(c, W, H, w.T.localToWorld(V(-0.5, 2.0, 0.6)), 'FORGOTTEN', -40, 300, '#e8e8e8', 0.6) };
  } };
}
// 6 2002: close on the rusty deck, the nails are gone; a scan line lights up every weld scar, then MATCH
function l_scars({ makeStage, W, H }) {
  const w = field(makeStage, { links: 0 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(6);
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80))).forEach(o => o.visible = false);
  forestWorld(sc, 41, 50);
  w.T.traverse(o => { if (o.isMesh && o.material && o.material.color) { o.material = o.material.clone(); o.material.color.lerp(new THREE.Color(0x7a4a2a), 0.5); } });
  const P = porcupine(w, { step: 0.2 }); P.im.visible = false; P.head.visible = false;
  const scarM = new THREE.MeshStandardMaterial({ color: 0x3a2a1e, roughness: 0.7, metalness: 0.4 }); const scars = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.022, 0.03, 0.012, 8), scarM, P.pts.length); const dots = new THREE.InstancedMesh(new THREE.CircleGeometry(0.045, 12), glow(0x6ad8ff, 3), P.pts.length);
  dots.material.transparent = true; const M = new THREE.Matrix4(), R = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
  P.pts.forEach((p, i) => { M.compose(p, new THREE.Quaternion(), V(1, 1, 1)); scars.setMatrixAt(i, M); }); scars.userData.noClip = dots.userData.noClip = true; w.T.add(scars, dots);
  const scan = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 3.2), glow(0x6ad8ff, 3)); scan.rotation.x = -Math.PI / 2; scan.userData.noClip = true; w.T.add(scan); const tM = d * 0.62;
  return { scene: sc, camera: c, update(t) { TT = t; const sx = lerp(w.tb.min.x + 0.2, w.tb.max.x - 0.4, range(t, 0.2, tM)); scan.position.set(sx, 2.75, 0); scan.visible = t > 0.2 && t < tM + 0.1;
    P.pts.forEach((p, i) => { const on = p.x < sx || t > tM; const s = on ? 1 + 0.25 * Math.sin(t * 8 + i) : 0.001; M.compose(p.clone().add(V(0, 0.012, 0)), R, V(s, s, s)); dots.setMatrixAt(i, M); }); dots.instanceMatrix.needsUpdate = true;
    const k = easeInOut(range(t, 0, 2.13)); place(c, [lerp(1.8, 3.0, k), lerp(4.6, 5.0, k), lerp(3.6, 5.0, k)], [lerp(-0.6, -0.4, k), 1.9, 0]);
    if (t >= 2.13) { const u = easeOut(range(t, 2.13, d)); place(c, [lerp(-6.0, -5.2, u), lerp(3.0, 2.8, u), lerp(7.4, 6.6, u)], [0, 1.7, 0]); }   // wide reveal: every nail marked, in the woods
    const match = t > tM ? `<div style="position:absolute;left:0;right:0;top:${H * 0.1}px;text-align:center"><span style="display:inline-block;background:linear-gradient(135deg,rgba(10,30,16,.92),rgba(20,60,30,.85));border:3px solid #5aff8a;border-radius:16px;padding:16px 30px;font:900 52px/1.1 Lab;color:#fff;box-shadow:0 0 30px #5aff8a66;opacity:${eo((t - tM) / 0.25)}">NAIL SCARS<br><span style="color:#5aff8a">IT'S LUCKY ✓</span></span></div>` : '';
    return { exposure: 1.15, bloom: 0.5, ao: !globalThis.NOAO, film: 1, gfx: match + TAG(c, W, H, w.T.localToWorld(P.pts[Math.floor(P.pts.length * 0.3)].clone()), 'WELD SCARS', -40, 260, '#6ad8ff', 0.5) };
  } };
}
// 100-year-old veteran: white hair, navy jacket (re-dye the MakeHuman clothes like gi())
function oldMan(p) { p.root.traverse(o => { if (!o.isMesh || !o.material) return; const n = (o.name + ' ' + (o.material.name || '')).toLowerCase();
  if (o.userData.hair || /hair|brow|beard|mustache/.test(n)) { o.material = o.material.clone(); const mp = o.material.map; if (mp && mp.image) { const cv = document.createElement('canvas'); cv.width = mp.image.width; cv.height = mp.image.height; const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(4.5)'; x.drawImage(mp.image, 0, 0);
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = mp.flipY; o.material.map = tx; } o.material.color = new THREE.Color(0xdedcd6); if (o.material.sheenColor) o.material.sheenColor = new THREE.Color(0.5, 0.5, 0.5); }
  else if (o.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|jean|top|cloth/.test(n)) { const img = o.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(1.9) contrast(0.9)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = /pant|trous|jean/.test(n) ? '#6a6a6e' : '#2a3450'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = o.material.map.flipY; o.material = o.material.clone(); o.material.map = tx; o.material.color = new THREE.Color(0xffffff); } });
  // navy veteran's cap with gold lettering, parented to the head bone
  const Hb = p.head.head; p.root.updateMatrixWorld(true); const hp = p.headPos(); const cap = new THREE.Group(); const nv = new THREE.MeshStandardMaterial({ color: 0x1c2440, roughness: 0.8 });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.108, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), nv); dome.scale.set(1, 0.72, 1.08); cap.add(dome);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.008, 20, 1, false, -Math.PI / 2, Math.PI), nv); brim.scale.set(0.95, 1, 0.75); brim.position.set(0, 0.004, 0.085); brim.rotation.x = 0.12; cap.add(brim);
  const lab = textPlane('IWO JIMA', 0.13, 0.032, { color: '#e8c050', font: '900 92px Lab, sans-serif', cw: 512, chh: 128 }); lab.position.set(0, 0.04, 0.112); lab.rotation.x = -0.35; cap.add(lab);
  cap.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); cap.scale.setScalar(1.1); cap.position.copy(hp).add(V(0, 0.05, 0.02)); p.root.add(cap); p.root.updateMatrixWorld(true); Hb.attach(cap); p.cap = cap; }
// v3 0 hook: glide low across a roof bristling with nails, rise to reveal the whole Sherman (what we see, then "here's why")
function l_hook2({ makeStage, W, H }) {
  const w = iwo(makeStage, { sunAz: 2.3 }); const c = cam(W > H ? 40 : 46); const d = D(0); const P = porcupine(w); P.grow(1);
  const top = w.T.localToWorld((surf(w.T, V(w.tb.min.x + 1.2, 8, 0), V(0, -1, 0)) || V(w.tb.min.x + 1.2, 1.95, 0)));
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t); const u = easeInOut(range(t, 0, d));
    if (t < 1.25) { const a = range(t, 0, 1.25); place(c, [top.x - 1.4 + a * 2.2, top.y + 0.22, top.z + 0.7 - a * 0.3], [top.x + 0.2 + a * 2.2, top.y + 0.02, top.z - 0.4]); }   // skimming the nail points
    else { const a = easeOut(range(t, 1.25, d)); place(c, [w.tb.max.x + lerp(1.5, 4.6, a), lerp(2.6, 3.4, a), lerp(2.4, 6.6, a)], [w.tb.max.x - 2.2, 1.4, 0]); }   // rise: the whole tank
    addShake(c, t, 0.8, 1);
    return IWO({ dof: t < 1.25 ? { focus: 0.9, aperture: 0.01, maxblur: 0.01 } : undefined, gfx: HOOK(W, H, t, 'WHY THE<br>NAILS?') + (t > 1.4 ? TAG(c, W, H, top.clone().add(V(0.4, 0.1, 0)), 'NAILS', -40, 300, '#ffd400', 1.4) : '') });
  } };
}
// v3 2 the danger: a plain Sherman (no nails); a magnetic mine clamps flat on the roof, the crew inside, then it blows
function l_danger({ makeStage, W, H }) {
  const w = iwo(makeStage, { sunAz: 1.9 }); const c = cam(W > H ? 40 : 46); const d = D(2); const mn = MINE(); w.scene.add(mn);
  const top = w.T.localToWorld((surf(w.T, V(w.tb.min.x + 1.3, 8, -0.2), V(0, -1, 0)) || V(w.tb.min.x + 1.3, 1.95, -0.2)).add(V(0, 0.09, 0)));
  const bm = greyBoom(boom(w.scene, top.clone().add(V(0, -0.1, 0)), 1.1, 9)); const tL = 0.45, tB = d - 0.55;
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t);
    if (t < tL) { const u = t / tL; mn.position.copy(top).add(V(-0.7 * (1 - u), 1.4 * (1 - u * u), 0.5 * (1 - u))); mn.rotation.set(0.7 * (1 - u), 0, 0.5 * (1 - u)); }
    else { mn.position.copy(top); mn.rotation.set(0, 0, 0); } mn.visible = t < tB + 0.05; bm.set(t - tB);
    const k = easeOut(range(t, 0, tB)); place(c, [top.x + lerp(1.6, 2.6, k), top.y + lerp(0.6, 1.3, k), top.z + lerp(2.0, 3.6, k)], [top.x - 0.2, top.y - 0.35, top.z]);
    addShake(c, t, t > tB && t < tB + 0.5 ? 12 : (t > tL && t < tL + 0.15 ? 5 : 0.5), 3);
    const pulse = t > tL ? '' : '';
    return IWO({ gfx: (t < tB ? TAG(c, W, H, mn.position.clone(), 'STUCK', -60, 300, '#ff6a4a', tL) : '') + (t > tL + 0.5 && t < tB ? TAG(c, W, H, w.T.localToWorld(V(0, 1.2, w.tb.max.z)), '5 MEN INSIDE', 40, -320, '#ffd400', tL + 0.5) : '') + pulse });
  } };
}
// v3 5 it worked: Lucky, nails and all, rolls out of the smoke toward us
function l_survive({ makeStage, W, H }) {
  const w = iwo(makeStage, { sunAz: 2.3 }); const c = cam(W > H ? 40 : 46); const d = D(5); const P = porcupine(w); P.grow(1);
  const nm = textPlane('LUCKY', 1.2, 0.3, { color: '#f2efe0', font: '900 70px Lab, sans-serif' }); nm.position.copy(SIDE(w, w.tb.max.x - 2.2, 1.55)); w.T.add(nm);
  const bms = [greyBoom(boom(w.scene, V(-6, 0, -5), 1.1, 4)), greyBoom(boom(w.scene, V(-9, 0, 3), 1.0, 7))];
  return { scene: w.scene, camera: c, update(t) { TT = t; tickW(w, t); w.T.position.x = -3 + t * 1.3; w.T.userData.dust(t); bms[0].set(t + 0.6); bms[1].set(t - 0.4);
    const f = w.T.position.x + w.tb.max.x; place(c, [f + 4.2 - t * 0.6, 1.1, 5.2], [f - 1.6, 1.4, 0.2]); addShake(c, t, 1.6, 2);
    return IWO({ gfx: BIG(H, 'IT WORKED', t - 0.6) });
  } };
}
// 7 2025, museum: Lucky restored under spotlights; Willhite, aged 100, walks up and lays his hand on it
function l_reunion({ makeStage, W, H }) {
  const w = field(makeStage, { links: 0 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(6); porcupine(w); planks(w).set(1); frontTracks(w).set(1);
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80))).forEach(o => o.visible = false);
  setSky(sc, 0x16181c, 0x22252a, 0x2e3036, 0x2e3036); sc.fog = null; ground(sc, '#4a4c50', '#36383c', { rep: 20, seed: 3, rough: 0.35 });
  sc.children.filter(o => o.isDirectionalLight).forEach(l => l.intensity *= 0.3); sc.children.filter(o => o.isHemisphereLight).forEach(h => h.intensity *= 0.5);
  for (const x of [-4, 0, 4]) { const sp = new THREE.SpotLight(0xfff0d8, 70, 30, 0.55, 0.5, 1.3); sp.position.set(x, 10, 5); sp.target.position.set(x * 0.5, 0.5, 0); sp.castShadow = x === 0; sc.add(sp, sp.target); }
  const back = new THREE.Mesh(new THREE.PlaneGeometry(60, 14), new THREE.MeshStandardMaterial({ color: 0x3a3e46, roughness: 0.9 })); back.position.set(0, 7, -9); sc.add(back);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 2.8), new THREE.MeshStandardMaterial({ color: 0xa82020, roughness: 0.8 })); flag.position.set(-6.5, 5.2, -8.9); sc.add(flag);
  const eg = textPlane('U.S. MARINES', 4.6, 0.8, { color: '#ffd24a', font: '900 64px Lab, sans-serif' }); eg.position.set(-6.5, 5.2, -8.85); sc.add(eg);
  const brass = new THREE.MeshStandardMaterial({ color: 0xc8a050, metalness: 0.9, roughness: 0.3 }), rope = new THREE.MeshStandardMaterial({ color: 0x8a1a1a, roughness: 0.6 });
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 10), brass); p.position.set(-9 + i * 2.4, 0.5, 4.2); sc.add(p); if (i < 5) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.4, 6), rope); r.rotation.z = Math.PI / 2; r.position.set(-7.8 + i * 2.4, 0.85, 4.2); sc.add(r); } }
  const nm = textPlane('LUCKY', 1.2, 0.3, { color: '#f2efe0', font: '900 70px Lab, sans-serif' }); nm.position.copy(SIDE(w, w.tb.max.x - 2.2, 1.55)); w.T.add(nm);
  const vet = makeReal({ who: 'real_grandpa', height: 1.66, idle: [0.4, 0.2], iris: 0x5a6a7a }); sc.add(vet.root); oldMan(vet); const tA = 1.7;
  const goal = w.T.localToWorld(V(w.tb.max.x - 1.6, 0, w.tb.max.z + 0.48));
  return { scene: sc, camera: c, update(t) { TT = t; const u = easeOut(range(Math.min(t, tA), 0, tA)); vet.root.position.set(goal.x + lerp(-2.6, 0, u), 0, goal.z + lerp(0.5, 0, u)); vet.root.rotation.y = lerp(-Math.PI / 2, -0.2, easeInOut(range(t, tA - 0.5, tA + 0.3)));
    vet.tick(t); if (t < tA) vet.useClip('walk_in', 0.3 + t * 0.7, 0.7); else vet.useClip('ch_pat', t - tA, 0.8);
    face(vet, t, { smile: t > tA + 0.6 ? 0.45 : 0.1, brow: 0.35 }, 3); vet.root.updateMatrixWorld(true);
    if (t > tA + 0.2) vet.reach('l', V(goal.x + 0.06, lerp(0.95, 1.12, easeOut(range(t, tA + 0.2, tA + 0.9))), goal.z - 0.36));
    const C7 = [1.7, 3.05, 4.55], sg = SEG(t, C7); const k = easeInOut(range(t, C7[0], C7[1]));
    if (sg === 0) { const u = easeOut(range(t, 0, C7[0])); place(c, [goal.x + lerp(7.5, 6.6, u), lerp(2.6, 2.4, u), goal.z + lerp(6.0, 5.2, u)], [goal.x - 1.6, 1.3, goal.z - 1.2]); }   // wide: the museum, Lucky under the lights, he walks in
    else if (sg === 1) place(c, [goal.x + lerp(2.9, 2.3, k), lerp(1.7, 1.6, k), goal.z + lerp(1.5, 1.0, k)], [goal.x - lerp(0.2, 0.3, k), 1.35, goal.z - 0.35]);
    else if (sg === 2) { vet.root.updateMatrixWorld(true); const hp = vet.j.lWr.getWorldPosition(V()); const u = range(t, C7[1], C7[2]); const hd = vet.headPos(); const tg = hp.clone().lerp(hd, 0.45); place(c, [tg.x + 1.5 - u * 0.15, tg.y + 0.15, tg.z + 1.35 - u * 0.15], [tg.x - 0.1, tg.y, tg.z - 0.1]); }   // his hand on the steel
    else { const hd = vet.headPos(); const u = easeOut(range(t, C7[2], d)); place(c, [hd.x + lerp(1.5, 1.2, u), hd.y - 0.05, hd.z + lerp(1.1, 0.9, u)], [hd.x - 0.2, hd.y - 0.12, hd.z - 0.15]); }   // slow push on his face
    return { exposure: 1.2, bloom: 0.45, ao: !globalThis.NOAO, film: 1, dof: sg === 2 ? { focus: 2.0, aperture: 0.006, maxblur: 0.008 } : undefined, gfx: sg === 1 ? TAG(c, W, H, vet.root.position.clone().add(V(0, 1.75, 0)), 'WILLHITE, AGE 100', -40, -260, '#ffd400', C7[0]) : '' };
  } };
}
const BUILD = [l_hook2, l_charge, l_danger, l_weld, l_mine, l_survive, l_reunion];
const CUTS = [[1.25], [2.08, 3.67], [], [3.27], [1.9], [], [1.7, 3.05, 4.55]];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
