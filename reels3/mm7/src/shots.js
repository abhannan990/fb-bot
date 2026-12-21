// "7 SECONDS": Magnet Mine sequel sample (21 Dec 2026). One German tank hunter, a Hafthohlladung magnetic mine, a Sherman, the dead ground next to a tank.
// Facts: witness/mm7/make.py. Models: M4 Sherman by barking_dogo (CC-BY), WW2 Panzergrenadier by britdawgmasterfunk (CC-BY), Poly Haven CC0 world.
// SAMPLE ONLY (not queued).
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
await preload(['sherman2']);
const Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { kn_look: K('kn_look'), walk_in: K('walk_in'), fb_sprint: K('fb_sprint'), q_Interact: Q('q_Interact'), q_Fixing_Kneeling: Q('q_Fixing_Kneeling'), q_Sprint_Loop: Q('q_Sprint_Loop'), q_Crouch_Idle_Loop: Q('q_Crouch_Idle_Loop'), vb_dive: K('vb_dive'), st_peek: K('st_peek'), ht_flinch: K('ht_flinch') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.1, B(1) + 1.5, 'NORMANDY, 1944', 52],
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


const greyBoom = b => { b.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) o.userData.smk = 1; }); const s0 = b.set; b.set = a => { s0(a); if (a < 0) return; b.g.children.forEach(o => { if (o.isPointLight) o.intensity *= 0.28; if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.material.color.set(0xb0a89e); o.material.opacity *= 0.22; o.position.multiplyScalar(1.6); } }); }; return b; };
const IWO = (o = {}) => ({ exposure: 1.2, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in
const tickW = (w, t) => { if (w.scene.userData.drift) w.scene.userData.drift(t); if (w.scene.userData.dustP) w.scene.userData.dustP.position.set(Math.sin(t * 0.3) * 0.6, -((t * 0.15) % 1) * 0.6, t * 0.25); };

// ================= 7 SECONDS (21 Dec 2026) =================
const GER = { who: 'pzgren', helmet: 'own', height: 1.78, hue: [92, 100, 80] };
// Normandy evening: scanned farm ground, hedgerow walls of trees on both sides of the field, low sun, drifting dust
function lane(makeStage, opts = {}) {
  const w = field(makeStage, { links: 0 }); const sc = w.scene;
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80) || (o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 400))).forEach(o => o.visible = false);
  const key = sc.userData.key; key.color.set(0xffc888); key.intensity = 4.0;
  realSky(sc, 'belfast_sunset_puresky_4k', { az: opts.sunAz ?? 2.5, bg: 0.95, env: 0.6, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd0ccd8); h.groundColor.set(0x3a4030); h.intensity = 0.4; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.45; l.color.set(0xa8b8d8); });
  const c = key.shadow.camera; c.left = c.bottom = -18; c.right = c.top = 18; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 3;
  terrain(sc, { a: 'forest_ground_04', b: 'leaves_forest_ground', tint: 0x9aa47a, tintB: 0x8a9068, rep: 2.6, amp: 0.7, flat: [[0, 0, 14], [12, 8, 8]], craters: 6, seed: 21 });
  sc.fog = new THREE.FogExp2(0xc8b49a, 0.011);
  const hAt = sc.userData.heightAt; let s = 41; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const TN = ['tree_small_02', 'island_tree_02'];
  for (const zr of [-17, 26]) for (let i = 0; i < 46; i++) { const x = -70 + i * 3.1 + rn() * 1.5, z = zr + (rn() - 0.5) * 2.5; const tr = cardTree(TN[i % 2], 5 + rn() * 5); tr.position.set(x, hAt(x, z) - 0.1, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  for (let i = 0; i < 26; i++) { const a = rn() * 6.28, r = 40 + rn() * 40; const x = Math.cos(a) * r, z = Math.sin(a) * r; const tr = cardTree(TN[i % 2], 7 + rn() * 6); tr.position.set(x, hAt(x, z) - 0.1, z); sc.add(tr); }
  scatter(sc, ['rock_07', 'rock_09'], 50, { area: [-30, 30, -14, 22], size: [0.15, 0.5], clear: [[0, 0, 6], [12, 8, 4]], seed: 5, sink: 0.2, tilt: 0.6, tintC: 0x8a8478 });
  scatter(sc, ['tree_stump_01', 'tree_stump_02'], 8, { area: [-40, 40, -14, 22], size: [0.6, 1.4], clear: [[0, 0, 9], [12, 8, 6]], seed: 9, sink: 0.05, tilt: 0.3 });
  const dust = snowfall(sc, [0, 0, 0], { n: 900, r: 22, h: 8, size: 0.04, seed: 4 }); dust.material.color.set(0xf4dcb8); dust.material.opacity = 0.4; sc.userData.dustP = dust;
  const cols = [[-40, -30], [35, -38]].map(([x, z], i) => smoke(sc, [x, 0, z], { n: 18, r: 3, h: 14, size: 9, color: 0x8a8078, op: 0.3, seed: 3 + i }));
  sc.userData.drift = t => cols.forEach(g => g.children.forEach(p => { p.position.y = p.userData.base.y + ((t * 0.8 + p.userData.k * 14) % 14); p.position.x = p.userData.base.x + t * 0.5; }));
  w.T.userData.idle = t => { w.T.position.y = Math.sin(t * 47) * 0.004 + Math.sin(t * 31) * 0.003; };   // engine running: hull trembles
  return w;
}
// Hafthohlladung 3: hollow-charge cone on a handle, three horseshoe magnets on a wooden ring, friction igniter with a YELLOW cap (7 s).
// origin = magnet faces; +y points away from the steel
function HHL() { const g = new THREE.Group(); const body = new THREE.MeshStandardMaterial({ color: 0x8a8a6e, roughness: 0.7, metalness: 0.12, map: noiseTex('#7a7a60', '#5e5e48', { seed: 8, rep: 1, blobs: 300 }) });
  const mag = new THREE.MeshStandardMaterial({ color: 0x2c2c2e, roughness: 0.35, metalness: 0.9 }), wood = new THREE.MeshStandardMaterial({ color: 0x6a5232, roughness: 0.85 }), cap = new THREE.MeshStandardMaterial({ color: 0xc89a1a, roughness: 0.5, metalness: 0.2 });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.012, 8, 24), wood); ring.rotation.x = Math.PI / 2; ring.position.y = 0.035; g.add(ring);
  for (let i = 0; i < 3; i++) { const a = i * 2.094 + 0.5; const m = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.009, 8, 16, Math.PI), mag); m.position.set(Math.cos(a) * 0.09, 0.026, Math.sin(a) * 0.09); m.rotation.set(Math.PI, -a, 0); g.add(m); }
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.075, 0.2, 24), body); cone.position.y = 0.13; g.add(cone);
  const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.03, 24), body); ch.position.y = 0.045; g.add(ch);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.16, 12), body); hd.position.y = 0.3; g.add(hd);
  const cp = new THREE.Mesh(new THREE.CylinderGeometry(0.023, 0.023, 0.035, 12), cap); cp.position.y = 0.395; g.add(cp); g.userData.cap = cp;
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }
const capPos = mn => mn.userData.cap.getWorldPosition(V());
// mine held in both hands, pointing forward (magnets out)
function holdMine(p, mn, fwd) { const a = p.hand('l'), b = p.hand('r'); const m = a.clone().lerp(b, 0.5); mn.position.copy(m).addScaledVector(fwd, 0.04); mn.quaternion.setFromUnitVectors(V(0, 1, 0), fwd.clone().negate()); }
function carry(p, mn) { const h = p.hand('r'); mn.position.copy(h).add(V(0, -0.36, 0)); mn.rotation.set(0.08, 0, 0.1); }
// put the soldier so that his right hand at the clip's most-forward moment lands on `target`; returns {tPeak, root}
function reachFit(p, clip, face, target, { from = 0, span = 2.4 } = {}) { p.root.position.set(0, 0, 0); let best = -1e9, bt = 0, bh = null; const f = V(Math.sin(face), 0, Math.cos(face));
  for (let tt = 0; tt < span; tt += 0.04) { p.pose(clip, tt, { from, face, inPlace: true }); const h = p.hand('r'); const d = h.dot(f); if (d > best) { best = d; bt = tt; bh = h.clone(); } }
  const off = target.clone().sub(bh); off.y = 0; p.root.position.copy(off); return { tPeak: bt, off }; }
// orange-hot igniter smoke after the cord is pulled
function fuseFX(scene) { const g = new THREE.Group(); scene.add(g); const ps = []; for (let i = 0; i < 14; i++) { const p = smokeSprite(0xc8c0b4); p.userData.i = i; g.add(p); ps.push(p); }
  const fl = flare(scene, [0, 0, 0], 0xffa040, 0.18, 3);
  return { set(pos, a) { g.visible = a >= 0; fl.visible = a >= 0; fl.userData.light.intensity = a >= 0 ? 3 + 2 * Math.sin(a * 40) : 0; if (a < 0) return; fl.position.copy(pos); fl.userData.light.position.copy(pos); fl.scale.setScalar(0.14 + 0.05 * Math.sin(a * 33));
    ps.forEach(p => { const k = ((a * 0.9 + p.userData.i / 14) % 1); p.position.copy(pos).add(V(Math.sin(p.userData.i * 2.3) * 0.08 * k, k * 0.7, Math.cos(p.userData.i * 1.7) * 0.08 * k + k * 0.1)); p.scale.setScalar(0.08 + k * 0.45); p.material.opacity = 0.55 * (1 - k) * Math.min(1, a * 6); }); } }; }
// the cord: thin line from the cap to his hand until it is yanked
function cord(scene) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 1, 5), new THREE.MeshStandardMaterial({ color: 0xd8d0b8, roughness: 0.9 })); m.userData.noClip = true; scene.add(m);
  return { set(a, b, on) { m.visible = on; if (!on) return; const d = b.clone().sub(a); m.position.copy(a).addScaledVector(d, 0.5); m.scale.set(1, Math.max(0.01, d.length()), 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); } }; }
const COUNT = (W, H, n, a) => `<div style="position:absolute;left:0;right:0;top:${H * 0.22}px;text-align:center;font:900 300px/1 Lab;color:#ffd84a;-webkit-text-stroke:12px #000;paint-order:stroke fill;text-shadow:0 10px 40px rgba(0,0,0,.6);transform:scale(${1.35 - 0.35 * backOut(clamp(a / 0.22))});opacity:${clamp(1.6 - a * 1.4)}">${n}</div>`;
const RED = '#ff5a40', GRN = '#5aff8a';
// mine spot on the Sherman's right (+z) side, local to the tank; the tank's gun points +x
const MSPOT = w => SIDE(w, (w.tb.min.x + w.tb.max.x) / 2 + 0.3, 1.25);
function stuckMine(w) { const mn = HHL(); const p = MSPOT(w); mn.position.copy(p); mn.rotation.x = Math.PI / 2; w.T.add(mn); return mn; }

// 0 HOOK: the mine clanks onto the Sherman's side, the cord is yanked, igniter smoke; then wider: him flat against the hull
function m_hook({ makeStage, W, H }) {
  const w = lane(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0); const sc = w.scene;
  const tgt = w.T.localToWorld(MSPOT(w)); const p = makePro(sc, GER); const fit = reachFit(p, 'q_Interact', Math.PI, tgt.clone().add(V(0, 0, 0.12)), { from: 0.2 });
  const mn = HHL(); sc.add(mn); const fx = fuseFX(sc), cd = cord(sc); const tS = 0.45, tP = 1.25, C0 = [1.75];
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.userData.idle(t); w.T.userData.dust(t, false);
    const ct = clamp(fit.tPeak - tS + t, 0, 9); p.pose('q_Interact', ct, { from: 0.2, face: Math.PI, inPlace: true });
    if (t < tS) { const h = p.hand('r'); mn.position.copy(h.clone().lerp(tgt, clamp(t / tS) ** 2)); mn.rotation.set(Math.PI / 2, 0, (1 - t / tS) * 0.6); }
    else { mn.position.copy(tgt); mn.rotation.set(Math.PI / 2, 0, 0); }
    const cp = capPos(mn); const hr = p.hand('r'); cd.set(cp, t < tP ? hr : cp.clone().add(V(0.05, -0.3, 0.15)), t > tS && t < tP + 0.05); fx.set(cp, t - tP);
    const sg = SEG(t, C0);
    if (sg === 0) { const u = easeOut(range(t, 0, C0[0])); place(c, [tgt.x + lerp(-1.75, -1.5, u), tgt.y + lerp(0.3, 0.25, u), tgt.z + lerp(0.75, 0.65, u)], [tgt.x + 0.25, tgt.y + 0.12, tgt.z + 0.2]); }
    else { const u = easeOut(range(t, C0[0], d)); place(c, [tgt.x + lerp(3.0, 2.7, u), lerp(0.75, 0.8, u), tgt.z + lerp(3.4, 3.0, u)], [tgt.x - 0.6, 1.0, tgt.z - 0.2]); }
    addShake(c, t, t > tS && t < tS + 0.2 ? 7 : 1.2, 1);
    return IWO({ dof: sg === 0 ? { focus: 1.0, aperture: 0.01, maxblur: 0.01 } : undefined, gfx: HOOK(W, H, t, '7 SECONDS', '#ffd84a') + (t > tP ? TAG(c, W, H, cp.clone(), 'FUSE LIT', -60, 300, RED, tP + 0.1) : '') });
  } };
}
// 1 Normandy: he crouches in the hedgerow, mine in his hands; the Sherman grinds up the field toward him
function m_wait({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 0.5 }); const c = cam(W > H ? 40 : 46); const d = D(1); const sc = w.scene; const p = makePro(sc, GER); const mn = HHL(); sc.add(mn);
  w.T.position.set(-15, 0, 0); const px = 6, pz = 4.5;
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.position.x = -15 + t * 1.4; w.T.userData.dust(t);
    p.root.position.set(px, 0, pz); p.pose('q_Crouch_Idle_Loop', t, { face: -Math.PI / 2 - 0.35, inPlace: true, loop: true }); carry(p, mn);
    const u = easeInOut(range(t, 0, d)); const hp = p.headPos(); const tp = V(w.T.position.x + 1, 1.2, 0); const sg = SEG(t, [3.4]); const aw = hp.clone().sub(tp); aw.y = 0; aw.normalize(); const sd = V(-aw.z, 0, aw.x); const lk = tp.clone().lerp(hp, 0.2); place(c, [hp.x + aw.x * lerp(3.0, 2.6, u) - sd.x * 0.9, hp.y + 0.2, hp.z + aw.z * lerp(3.0, 2.6, u) - sd.z * 0.9], [lk.x, lk.y, lk.z]);
    if (sg === 1) { const m = mn.position; const k = easeOut(range(t, 3.4, d)); place(c, [m.x + aw.x * 0.9 - sd.x * lerp(0.9, 0.75, k), m.y + 0.25, m.z + aw.z * 0.9 - sd.z * lerp(0.9, 0.75, k)], [m.x, m.y + 0.12, m.z]); }
    addShake(c, t, 1.2, 2);
    return IWO({ dof: sg === 1 ? { focus: 1.25, aperture: 0.008, maxblur: 0.01 } : { focus: 14, aperture: 0.0014, maxblur: 0.005 }, gfx: (sg === 1 ? TAG(c, W, H, mn.position.clone().add(V(0, 0.15, 0)), 'MAGNETIC MINE', -40, -300, '#ffd400', 3.5) : '') });
  } };
}
// 2 the run: he breaks cover and sprints straight at the Sherman; bow-MG tracers crack past above him
function m_run({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.2 }); const c = cam(W > H ? 40 : 46); const d = D(2); const sc = w.scene; const p = makePro(sc, GER); const mn = HHL(); sc.add(mn);
  w.T.position.set(-3, 0, 0); const bow = w.T.localToWorld(V(w.tb.max.x - 0.9, 1.35, 0.45));
  const trs = [0, 1, 2, 3].map(i => tracer(sc, bow.clone(), V(40, 3.2 + i * 0.5, 22 + i * 2), 0xffb060, 3)); const g = guns(w, []);
  const s0 = V(9, 0, 7), s1 = V(4.6, 0, 3.6);
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.position.x = -3 + t * 0.6; w.T.userData.dust(t);
    const u = range(t, 0, d + 0.6); const pos = s0.clone().lerp(s1, u); p.root.position.copy(pos); const face = Math.atan2(s1.x - s0.x, s1.z - s0.z);
    p.pose('fb_sprint', t, { from: 0.2, face, inPlace: true, loop: true }); carry(p, mn);
    trs.forEach((tr, i) => tr.set((t * 2.4 + i * 0.25) % 1)); g.set(t, []);
    place(c, [pos.x + 2.2, 0.9, pos.z + 2.6], [pos.x - 4.5, 1.3, pos.z - 3.6]); addShake(c, t, 5, 3);
    return IWO({});
  } };
}
// 3 the trick, as a picture: a red beam = lowest the gun can aim, red ground = where it can hit, green ground = dead ground next to the hull
function m_zone({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.2 }); const c = cam(W > H ? 40 : 46); const d = D(3); const sc = w.scene; const p = makePro(sc, GER); const mn = HHL(); sc.add(mn);
  const mz = w.T.localToWorld(SHERM_MUZZLE(w.tb)); const reach = 11.5;   // 75 mm at full depression (-10 deg) from ~2.1 m meets the ground ~12 m out
  const hit = V(mz.x + reach, 0.05, 0); const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 8), glow(0xff4a30, 2.4)); aim(beam, mz, hit); sc.add(beam);
  const gm = (col) => new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  const redM = gm(0xff3020), grnM = gm(0x30ff70);
  const red = new THREE.Mesh(new THREE.RingGeometry(reach, reach + 14, 64, 1, -0.55, 1.1), redM); red.rotation.x = -Math.PI / 2; red.position.set(mz.x, 0.07, 0); sc.add(red);
  const grn = new THREE.Mesh(new THREE.CircleGeometry(reach, 64, -0.55, 1.1), grnM); grn.rotation.x = -Math.PI / 2; grn.position.set(mz.x, 0.06, 0); sc.add(grn);
  const s0 = V(mz.x + reach + 9, 0, 2.5), s1 = V(w.tb.max.x + 1.3, 0, 1.4);
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.userData.idle(t);
    beam.visible = t > 0.1; beam.scale.x = beam.scale.z = 1 + 0.25 * Math.sin(t * 12);
    redM.opacity = 0.42 * easeOut(range(t, 0.2, 0.7)); grnM.opacity = 0.36 * easeOut(range(t, 1.3, 1.8));
    const u = easeOut(range(t, 0, d - 0.3)); const pos = s0.clone().lerp(s1, u); p.root.position.copy(pos); const face = Math.atan2(s1.x - s0.x, s1.z - s0.z);
    if (u < 0.97) p.pose('fb_sprint', t, { from: 0.2, face, inPlace: true, loop: true }); else p.pose('q_Crouch_Idle_Loop', t, { face, inPlace: true, loop: true }); carry(p, mn);
    const k = easeInOut(range(t, 0, d)); place(c, [mz.x + lerp(23, 21.5, k), lerp(11.5, 11, k), lerp(2.6, 2.3, k)], [mz.x + 5.5, 0, 0.8]);
    return IWO({ gfx: (t > 0.3 ? TAG(c, W, H, V(mz.x + reach + 3, 0.1, 2.5), 'GUN HITS HERE', -40, -700, RED, 0.3) : '') + (t > 1.3 ? TAG(c, W, H, V(mz.x + 5, 0.1, -2.0), 'BLIND SPOT', 40, -200, GRN, 1.3) : '') });
  } };
}
// 4 under the gun: low by the track, the barrel passes over his helmet; then the crew's view through the driver's slit: he isn't in it
function m_under({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.2 }); const c = cam(W > H ? 40 : 46); const d = D(4); const sc = w.scene; const p = makePro(sc, GER); const mn = HHL(); sc.add(mn);
  const mz = w.T.localToWorld(SHERM_MUZZLE(w.tb)); const px = w.tb.max.x + 0.7, pz = 0.9; const C4 = [d * 0.5];
  const tip = V(mz.x + 11.5, 0.05, 0); const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 8), glow(0xff4a30, 2.4)); aim(beam, mz, tip); sc.add(beam);
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.userData.idle(t);
    p.root.position.set(px, 0, pz); p.pose('q_Crouch_Idle_Loop', t + 0.4, { face: Math.PI / 2 + 0.6, inPlace: true, loop: true }); carry(p, mn);
    const sg = SEG(t, C4); beam.visible = false;
    if (sg === 0) { const u = easeOut(range(t, 0, C4[0])); place(c, [px + lerp(3.0, 2.7, u), 0.45, pz + lerp(2.3, 2.0, u)], [px - 0.6, 1.5, pz - 0.4]); }
    else { const u = range(t, C4[0], d); const eye = w.T.localToWorld(V(w.tb.max.x - 0.2, 2.05, 0.45)); place(c, [eye.x, eye.y, eye.z], [eye.x + 10, eye.y - 0.5 - u * 0.1, eye.z + 0.8 * u]); }
    const slit = sg === 1 ? `<div style="position:absolute;left:0;right:0;top:${H * 0.40}px;height:${H * 0.11}px;box-shadow:0 0 0 2000px rgba(4,6,4,.97);border-radius:8px;outline:6px solid #1a1c18"></div><div style="position:absolute;left:0;right:0;top:${H * 0.27}px;text-align:center;font:900 52px Lab;color:#fff;-webkit-text-stroke:5px #000;paint-order:stroke fill">THE CREW'S VIEW</div><div style="position:absolute;left:0;right:0;top:${H * 0.56}px;text-align:center;font:900 56px Lab;color:${RED};-webkit-text-stroke:5px #000;paint-order:stroke fill;transform:translateY(${Math.sin(t * 8) * 8}px)">HE'S DOWN HERE &#9660;</div>` : '';
    return IWO({ gfx: (sg === 0 ? BIG(H, 'TOO LOW<br>FOR THE GUN', t, '#ff6a4a') : '') + slit });
  } };
}
// 5 the slap: magnets clank onto the hull (sparks of grit), he rips the cord, the igniter starts to smoke
function m_slap({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.6 }); const c = cam(W > H ? 40 : 46); const d = D(5); const sc = w.scene;
  const tgt = w.T.localToWorld(MSPOT(w)); const p = makePro(sc, GER); const fit = reachFit(p, 'q_Interact', Math.PI, tgt.clone().add(V(0, 0, 0.12)), { from: 0.2 });
  const mn = HHL(); sc.add(mn); const fx = fuseFX(sc), cd = cord(sc); const tS = 0.5, tP = 1.4; const sp = sparkBurst(sc, tgt.clone(), V(0.2, 0.3, 1), { n: 30, len: 0.5, seed: 3 });
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.userData.idle(t);
    const ct = clamp(fit.tPeak - tS + t, 0, 9); p.pose('q_Interact', ct, { from: 0.2, face: Math.PI, inPlace: true });
    if (t < tS) { const h = p.hand('r'); mn.position.copy(h.clone().lerp(tgt, clamp(t / tS) ** 2)); mn.rotation.set(Math.PI / 2, 0, (1 - t / tS) * 0.5); } else { mn.position.copy(tgt); mn.rotation.set(Math.PI / 2, 0, 0); }
    sp.set(t - tS); const cp = capPos(mn); const hr = p.hand('r'); cd.set(cp, t < tP ? hr : cp.clone().add(V(0.05, -0.3, 0.15)), t > tS && t < tP + 0.05); fx.set(cp, t - tP);
    const u = easeOut(range(t, 0, d)); const hp = p.headPos(); place(c, [tgt.x + lerp(-1.5, -1.25, u), lerp(1.55, 1.5, u), tgt.z + lerp(1.7, 1.45, u)], [tgt.x + 0.2, tgt.y + 0.05, tgt.z]);
    addShake(c, t, t > tS && t < tS + 0.2 ? 7 : 1.0, 2);
    return IWO({ dof: { focus: 1.9, aperture: 0.006, maxblur: 0.008 }, gfx: (t > tP + 0.1 ? TAG(c, W, H, cp.clone(), 'YELLOW CAP = 7 SEC', 40, -280, '#ffd400', tP + 0.1) : '') });
  } };
}
// 6 seven seconds: he sprints away, the countdown slams 7..1, he dives behind a fallen trunk
function m_count({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.6 }); const c = cam(W > H ? 40 : 46); const d = D(6); const sc = w.scene; const p = makePro(sc, GER); stuckMine(w); const mn = w.T.children[w.T.children.length - 1]; const fx = fuseFX(sc);
  const trunk = prop('dead_tree_trunk', 4.2); trunk.position.set(9.0, 0, 8.7); trunk.rotation.y = 0.35; sc.add(trunk);
  const s0 = w.T.localToWorld(MSPOT(w)).add(V(0, 0, 0.9)); s0.y = 0; const s1 = V(9.0, 0, 9.9); const tD = d - 1.25;
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); w.T.userData.idle(t); fx.set(capPos(mn), t + 1.0);
    const face = Math.atan2(s1.x - s0.x, s1.z - s0.z); const u = range(t, 0, tD); const pos = s0.clone().lerp(s1, u); p.root.position.copy(pos);
    if (t < tD) p.pose('fb_sprint', t, { from: 0.2, face, inPlace: true, loop: true }); else { p.root.position.copy(s1); p.pose('vb_dive', t - tD, { from: 0.0, face, travel: 0.5 }); }
    const n = 7 - Math.floor(range(t, 0.15, d + 0.05) * 7); const a = (range(t, 0.15, d + 0.05) * 7) % 1 / 7 * d;
    const hp = p.headPos(); place(c, [hp.x + 2.6, 1.3, hp.z + 3.2], [hp.x - 1.0, 1.1, hp.z - 1.6]); addShake(c, t, 4.5, 4);
    return IWO({ gfx: COUNT(W, H, Math.max(1, n), a) + TAG(c, W, H, capPos(mn), 'MINE', -40, 240, RED, 0.2) });
  } };
}
// 7 the blast behind him; he lifts his head over the trunk; smoke rolls off the Sherman; hold while the music fades
function m_boom({ makeStage, W, H }) {
  const w = lane(makeStage, { sunAz: 2.6 }); const c = cam(W > H ? 40 : 46); const d = D(7); const sc = w.scene; const p = makePro(sc, GER); const mn = stuckMine(w);
  const tgt = w.T.localToWorld(MSPOT(w)); const bm = greyBoom(boom(sc, tgt.clone().add(V(0, -0.6, 0.3)), 0.9, 7)); const sm = smoke(sc, [tgt.x - 0.5, 2.2, tgt.z - 0.8], { n: 24, r: 0.8, h: 7, size: 3.5, color: 0xb4aca2, op: 0.3, seed: 5 });
  const trunk = prop('dead_tree_trunk', 4.2); trunk.position.set(9.0, 0, 8.7); trunk.rotation.y = 0.35; sc.add(trunk); const tB = 0.1;
  return { scene: sc, camera: c, update(t) { TT = t; tickW(w, t); mn.visible = t < tB; bm.set(t - tB);
    sm.children.forEach(q => { const k = (t * 0.8 + q.userData.k * 7) % 7; q.position.y = q.userData.base.y + k; q.position.x = q.userData.base.x + k * 0.35; q.material.opacity = 0.45 * Math.min(1, (t - tB) * 0.8) * (1 - k / 7); });
    p.root.position.set(9.6, 0, 10.9); const fc = Math.atan2(tgt.x - 9.6, tgt.z - 10.9); if (t < 1.0) p.pose('ht_flinch', t * 0.9, { from: 0.0, face: fc, inPlace: true }); else p.pose('q_Crouch_Idle_Loop', t - 1.0, { face: fc, inPlace: true, loop: true });
    const u = easeInOut(range(t, 0.2, d)); const hp = p.headPos(); const sd = V(Math.cos(fc), 0, -Math.sin(fc)); const fw = V(Math.sin(fc), 0, Math.cos(fc));
    const lk = tgt.clone().lerp(hp.clone().addScaledVector(fw, 2.5), u * 0.5); place(c, [hp.x - fw.x * lerp(2.2, 1.7, u) + sd.x * lerp(0.45, 0.4, u), hp.y + 0.2, hp.z - fw.z * lerp(2.2, 1.7, u) + sd.z * lerp(0.45, 0.4, u)], [lk.x, lerp(1.4, hp.y - 0.1, u * 0.5), lk.z]);
    addShake(c, t, t > tB && t < tB + 0.7 ? 16 : 1.0, 5);
    return IWO({ dof: { focus: 2.2, aperture: 0.0025, maxblur: 0.006 } });
  } };
}
const BUILD = [m_hook, m_wait, m_run, m_zone, m_under, m_slap, m_count, m_boom];
const CUTS = [[1.75], [3.4], [], [], [D(4) * 0.5], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
