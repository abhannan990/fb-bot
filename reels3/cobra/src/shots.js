// "This Sherman Always Drove First Into German Guns" - Military Short 15 (20 Dec 2026), danger vs tank (German 88 vs Sherman Jumbo).
// Sources: Wikipedia M4A3E2 "Jumbo" (extra 1.5 in plate on the glacis, ~4 in hull front, ~6 in turret front, 254 built, led columns); Cobra King first into Bastogne 26 Dec 1944.
// Models: M4 Sherman by barking_dogo, Tiger I by Miron (CC-BY). GI = real MakeHuman person on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, xray, glow, noiseTex, muzzle, tracer, snowfall } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';
import { loadPros, makePro, OD, OD_DARK } from './pro.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { mt_strike: K('mt_strike'), kn_proud: K('kn_proud'), ht_flinch: K('ht_flinch'), st_peek: K('st_peek'), kn_look: K('kn_look') });
await preload(['sherman2', 'tiger', 'shell']);
const Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { vb_point: K('vb_point'), kn_look: K('kn_look'), cv_shiver: K('cv_shiver'), walk_in: K('walk_in'), q_Interact: Q('q_Interact') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.1, B(2) - 0.05, 'DEC 1944, BASTOGNE', 52],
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

// 0 hook: the Jumbo grinds forward, a shell slams its front and bounces off in a shower of sparks
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); road(w.scene); const c = cam(W > H ? 40 : 46); const d = D(0); const f = () => w.T.localToWorld(w.spots[0].p.clone());
  const hp = w.front.clone(); const out = V(0.6, 1, 0.3).normalize(); const fx = bounceFX(w.scene, hp.clone().add(V(30, 0.8, -4)), hp, out); const tH = 0.35;
  return { scene: w.scene, camera: c, update(t) { TT = t;
    w.T.position.x = (t - tH) * 1.2; w.T.userData.dust(t); const h = f(); fx.set(t - tH + 0.25);
    const k = range(t, 0, d); place(c, [h.x + lerp(5.2, 4.4, k), lerp(1.3, 1.7, k), lerp(-3.2, 1.6, easeOut(k))], [h.x - 0.6, 1.3, lerp(-0.3, 0.2, k)]); addShake(c, t, t > tH && t < tH + 0.5 ? 10 : 2.5, 1);
    return DAY({ gfx: HOOK(W, H, t) + TAG(c, W, H, h.clone().add(V(0, -0.2, 0.6)), 'SHERMAN "JUMBO"', 60, 380, '#ffd400', 1.2) });
  } };
}
// 1 a German 88 punches through a normal Sherman: Tiger fires from the hedge, cut to a bare Sherman taking the hit
function s_88({ makeStage, W, H }) {
  const w = field(makeStage, { links: 0 }); road(w.scene); const tg = tiger(w.scene, 22, -6); const c = cam(W > H ? 40 : 46); const d = D(1), tF = 0.35, CU = 1.0;
  const mz = muzzle(w.scene, tg.muzzle, V(-1, 0, 0.2), 1.6); const hit = w.front.clone(); const tr = tracer(w.scene, tg.muzzle, hit, 0xffd080, 5); const hb = boom(w.scene, hit.clone().add(V(-0.6, -0.4, 0)), 0.3, 5); const sp = sparkBurst(w.scene, hit, V(-1, 0.4, 0), { n: 50, len: 1.2 });
  return { scene: w.scene, camera: c, update(t) { TT = t;
    mz.set(t > tF ? Math.exp(-(t - tF) * 9) : 0); tg.T.position.x = 22 + (t > tF ? 0.25 * Math.exp(-(t - tF) * 5) : 0); tr.set(range(t, tF, CU + 0.05));
    hb.set(t > CU ? t - CU : -1); hb.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.material.color.set(0x8a847c); o.material.opacity *= 0.3; o.position.multiplyScalar(1.8); } }); sp.set(t > CU ? t - CU : -1);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [tg.muzzle.x - lerp(6.5, 5.5, k), lerp(2.6, 2.4, k), tg.muzzle.z + lerp(7.5, 6.0, k)], [tg.muzzle.x + 2, 1.8, tg.muzzle.z]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [hit.x + lerp(6.0, 5.2, k), 2.2, hit.z + lerp(5.2, 4.6, k)], [hit.x - 1.2, 1.1, hit.z]); }
    addShake(c, t, (t > tF && t < tF + 0.3) || (t > CU && t < CU + 0.5) ? 9 : 1.3, 2);
    return DAY({ gfx: t < CU ? TAG(c, W, H, tg.muzzle.clone().add(V(3.5, 0.4, 0)), 'GERMAN TIGER', -40, -260, '#ff6a4a') : TAG(c, W, H, hit.clone().add(V(-1.5, 0.9, 0)), 'NORMAL SHERMAN', -60, -330, '#e8e8e8', CU) + (t > CU + 0.15 ? BIG(H, 'STRAIGHT<br>THROUGH', t - CU - 0.15, '#ff5a4a') : '') });
  } };
}
// 2 so America built the Jumbo: normal Sherman and Jumbo side by side; the extra plate drops onto the Jumbo and glows
function s_build({ makeStage, W, H }) {
  const w = winter(makeStage); w.T.position.z = 1.8; const N = model('sherman2'); N.position.z = -1.8; w.scene.add(N); const c = cam(W > H ? 40 : 46); const d = D(2);
  const pl = w.plate, P0 = pl.position.clone(); const om = pl.material, hot = new THREE.MeshStandardMaterial({ color: 0xff9a3a, emissive: 0x8a3a08, roughness: 0.5, metalness: 0.3 });
  const sp = sparkBurst(w.scene, w.front.clone().add(V(0, 0, 1.8)), V(1, 0.6, 0), { n: 50, len: 0.9 });
  return { scene: w.scene, camera: c, update(t) { TT = t;
    const u = easeOut(range(t, 0.15, 0.9)); pl.position.copy(P0).addScaledVector(w.plateN, (1 - u) * 1.8).addScaledVector(w.plateUp, (1 - u) * 0.5); pl.material = t > 0.9 && t < d - 0.3 ? hot : om; sp.set(t > 0.9 ? t - 0.9 : -1);
    const k = easeInOut(range(t, 0, d)); place(c, [w.front.x + lerp(15, 13, k), lerp(5.5, 5.0, k), 0], [w.front.x - 2.5, 0.9, 0]); addShake(c, t, t > 0.85 && t < 1.2 ? 4 : 0.6, 3);
    const fJ = w.front.clone().add(V(0.1, 0, 1.8)), fN = w.front.clone().add(V(0, 0.6, -1.8));
    return DAY({ gfx: TAG(c, W, H, fN, 'NORMAL', 40, -300, '#e8e8e8') + TAG(c, W, H, fJ, 'DOUBLE ARMOUR', 30, 330, '#ffd400', 0.9) });
  } };
}
// 3 ten centimetres on the hull, fifteen on the turret: side profile of the Jumbo + simple bar chart normal vs Jumbo
function s_numbers({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(3), CU = d * 0.45; const tb = w.tb; const tur = V(tb.max.x - 2.35, 2.25, 0);
  const hot = new THREE.MeshStandardMaterial({ color: 0xff9a3a, emissive: 0x8a3a08, roughness: 0.5 }); w.plate.material = hot;
  return { scene: w.scene, camera: c, update(t) { TT = t;
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(0.5, 0.9, k), lerp(3.2, 3.4, k), lerp(12.5, 11.5, k)], [0.4, 3.2, 0]);
    return DAY({ gfx: BARS(W, H, [['HULL FRONT', 5, 10, 15, 'cm', 0.1], ['TURRET FRONT', 7.6, 15, 15, 'cm', CU]]) + TAG(c, W, H, w.front, '10 cm', 80, 220, '#ffd400', 0.3) + TAG(c, W, H, tur, '15 cm', 60, -220, '#ffd400', CU) });
  } };
}
// 4 shots that killed other Shermans bounced off: 3/4 view, a shell streaks in, hits the plate and flies off upward
function s_bounce({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4); const hp = w.front.clone(); const out = V(0.5, 1, -0.4).normalize(); const fx = bounceFX(w.scene, hp.clone().add(V(26, 0.6, 9)), hp, out, 0.45); const tH = 0.7;
  return { scene: w.scene, camera: c, update(t) { TT = t; const a = t - tH, sl = a < -0.25 ? a : -0.25 + (a + 0.25) * 0.3; fx.set(sl + 0.45, 0.45);   // slow motion around the hit
    const k = easeOut(range(t, 0, d)); place(c, [hp.x + lerp(6.5, 5.6, k), lerp(2.4, 2.2, k), lerp(5.5, 4.8, k)], [hp.x - 1.2, 1.2, 0]); addShake(c, t, t > tH && t < tH + 0.5 ? 9 : 0.6, 5);
    return DAY({ gfx: TAG(c, W, H, hp, 'BOUNCED OFF!', 40, -300, '#ff6a4a', tH + 0.1) });
  } };
}
// 5 the Jumbo led the column: one steady aerial follow; the Tiger fires, the hit lands on the leader; labels say who is who
function s_column({ makeStage, W, H }) {
  const w = field(makeStage); road(w.scene); const c = cam(W > H ? 40 : 46); const d = D(5); const tg = tiger(w.scene, 34, -12);
  const Ts = [w.T]; for (let i = 1; i <= 3; i++) { const T2 = model('sherman2'); T2.position.set(-i * 9, 0, 0); w.scene.add(T2); Ts.push(T2); }
  const mz = muzzle(w.scene, tg.muzzle, V(-1, 0, 0.3), 1.6); const hp = w.front.clone(); const tF = d * 0.4; const fx = bounceFX(w.scene, tg.muzzle, hp.clone().add(V((tF + 0.3) * 1.4, 0, 0)), V(0.3, 1, 0.5).normalize(), 0.3);
  return { scene: w.scene, camera: c, update(t) { TT = t; const dx = t * 1.4; Ts.forEach((T, i) => { T.position.x = -i * 9 + dx; }); w.T.userData.dust(t);
    mz.set(t > tF ? Math.exp(-(t - tF) * 9) : 0); fx.set(t - tF, 0.3);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-24, -21, k) + dx, lerp(26, 24, k), lerp(22, 20, k)], [lerp(-3, -2, k) + dx, 0, -3]); addShake(c, t, t > tF + 0.3 && t < tF + 0.8 ? 5 : 0.5, 6);
    return DAY({ gfx: TAG(c, W, H, V(dx + 1.5, 2.6, 0), 'JUMBO GOES FIRST', 40, -260, '#ffd400', 0.3) + TAG(c, W, H, V(-18 + dx, 2.4, 0), 'NORMAL SHERMANS', -60, 230, '#e8e8e8', 0.6) + TAG(c, W, H, tg.muzzle.clone().add(V(3, 0.5, 0)), 'GERMAN GUN', -40, -200, '#ff6a4a', tF - 0.2) });
  } };
}
// 6 Cobra King first into Bastogne: winter road, BASTOGNE sign, Jumbo with COBRA KING on the side rolls past a paratrooper
function s_bastogne({ makeStage, W, H }) {
  const w = field(makeStage); setSky(w.scene, 0x8a96a6, 0xb4bcc6, 0xd8dce0, 0xcfd2d4); ground(w.scene, '#d6d8da', '#b4b8bc', { rep: 30, seed: 4 }); road(w.scene, true); w.scene.fog = new THREE.Fog(0xd0d4d8, 30, 120);
  w.scene.children.filter(o => o.isMesh && o.material && o.material.color && o.geometry && o.geometry.type === 'IcosahedronGeometry').forEach(o => o.material = o.material.clone()); w.scene.traverse(o => { if (o.isMesh && o.geometry && o.geometry.type === 'IcosahedronGeometry') o.material.color.set(0x3a4a3a); });
  snowfall(w.scene, V(0, 0, 0), { n: 1800, r: 18, h: 10 });
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const g = cv.getContext('2d'); g.fillStyle = '#f0ede4'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#1a1a1a'; g.font = '900 78px Lab, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('BASTOGNE', 256, 66); g.strokeStyle = '#1a1a1a'; g.lineWidth = 8; g.strokeRect(6, 6, 500, 116);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(cv), roughness: 0.9 })); sign.position.set(6, 2.0, 3.1); sign.rotation.y = -0.35; w.scene.add(sign);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.0, 8), new THREE.MeshStandardMaterial({ color: 0x4a3a2a })); post.position.set(6, 1.0, 3.15); w.scene.add(post);
  const cv2 = document.createElement('canvas'); cv2.width = 512; cv2.height = 96; const g2 = cv2.getContext('2d'); g2.fillStyle = '#f2efe0'; g2.font = '900 64px Lab, sans-serif'; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText('COBRA KING', 256, 50);
  const nm = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 0.36), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv2), transparent: true })); nm.position.set(w.tb.max.x - 2.6, 1.25, w.tb.max.z + 0.02); w.T.add(nm);
  const p = gi2(w.scene, 7.2, 3.6, -0.4, 'real_dad'); const c = cam(W > H ? 40 : 46); const d = D(6);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.T.position.x = 1.8 + t * 1.0; w.T.userData.dust(t); act(p, t, null, { yaw: -0.9 }); face(p, t, { smile: 0.5, brow: 0.3 }, 6);
    const k = easeOut(range(t, 0, d)); place(c, [lerp(11.5, 12.5, k), lerp(1.8, 2.1, k), lerp(11.0, 12.0, k)], [lerp(3, 5, k), 1.4, 0.5]); addShake(c, t, 1.4, 7);
    return DAY({ exposure: 1.1, gfx: (t > 0.5 ? BIG(H, 'FIRST INTO<br>BASTOGNE', t - 0.5) : '') + TAG(c, W, H, w.T.localToWorld(V(w.tb.max.x - 2.6, 1.3, w.tb.max.z)), 'COBRA KING', -40, 300, '#ffd400', 0.4) });
  } };
}
// 7 loop: back to the hook drive
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); road(w.scene); const c = cam(W > H ? 40 : 46); const d = D(7);
  return { scene: w.scene, camera: c, update(t) { TT = t; w.T.position.x = t * 1.2 - 2.5; w.T.userData.dust(t); const h = w.T.localToWorld(w.spots[0].p.clone()); const k = range(t, 0, d) * 0.3;
    place(c, [h.x + lerp(5.2, 4.4, k), lerp(1.3, 1.7, k), lerp(-3.2, 1.6, k)], [h.x - 0.6, 1.3, lerp(-0.3, 0.2, k)]); addShake(c, t, 2.5, 1);
    return DAY();
  } };
}


// ================= Cobra King rebuild (20 Dec, person: complete story, more happening, real sound) =================
// winter Ardennes: field() with snow ground, dark pines, dusk sky, falling snow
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
const HOOKTXT = 'ONE JOB:<br>BREAK IN';
// 0 hook: the Jumbo charges at camera through the snowy forest, 75 mm firing, bow MG tracers into the trees
function c_dash({ makeStage, W, H }) {
  const w = winter(makeStage, { links: 1 }); const c = cam(W > H ? 40 : 46); const d = D(0); const cm = commander(w, 'kn_look');
  const tgs = [V(60, 1.2, 9), V(58, 2.0, -8), V(62, 0.8, 11), V(57, 1.6, -10)]; const g = guns(w, tgs);
  const bm1 = boom(w.scene, V(40, 0, 10), 1.4, 3), bm2 = boom(w.scene, V(44, 0, -9), 1.2, 7); const F = [0.12, 2.1];
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = -6 + t * 3.2; w.T.position.x = x; w.T.position.y = Math.sin(t * 9) * 0.02; w.T.userData.dust(t);
    g.set(t, F); for (const f of F) if (t > f && t < f + 0.25) w.T.position.x -= 0.12 * Math.sin((t - f) / 0.25 * Math.PI);
    bm1.set(t - 0.55); bm2.set(t - 2.5); cm.pose(cm.clip, t, { from: 0.4, face: Math.PI / 2, ground: false, inPlace: true });
    const k = easeOut(range(t, 0, d)); place(c, [x + lerp(10, 12.5, k), lerp(0.9, 1.4, k), lerp(-4.6, -3.6, k)], [x + 1.5, 1.6, 0.3]); addShake(c, t, F.some(f => t > f && t < f + 0.4) ? 12 : 3, 1);
    return DAY({ exposure: 1.2, gfx: HOOK(W, H, t, HOOKTXT) + TAG(c, W, H, w.T.localToWorld(w.spots[0].p.clone()), 'SHERMAN "JUMBO"', -60, 300, '#ffd400', 1.3) });
  } };
}
// 1 Bastogne surrounded: two 101st paratroopers shiver in a foxhole, camera cranes up to show the town ringed by German tanks
function c_ring({ makeStage, W, H }) {
  const scene = makeStage({ shadowSize: 40, sunDir: [-6, 4, 3], sun: 1.8 }); setSky(scene, 0x3c4a66, 0x8a94a8, 0xe9b98a, 0xc8ccd2); ground(scene, '#dfe2e6', '#b9bec6', { rep: 40, seed: 6 }); scene.fog = new THREE.Fog(0xb9b4b4, 40, 160);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  let s = 11; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const wallM = [0x7a6a5a, 0x6a5c50, 0x8a7a66].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.95 })), roofM = new THREE.MeshStandardMaterial({ color: 0x8e8a86, roughness: 0.8 });
  for (let i = 0; i < 70; i++) { const a = rn() * 6.28, r = 2 + Math.sqrt(rn()) * 13; const hh = 3 + rn() * 3, ww = 3 + rn() * 3, dd = 4 + rn() * 4; const g = new THREE.Group();
    const b = new THREE.Mesh(new THREE.BoxGeometry(ww, hh, dd), wallM[i % 3]); b.position.y = hh / 2; b.castShadow = true; g.add(b);
    const rf = new THREE.Mesh(new THREE.CylinderGeometry(ww * 0.62, ww * 0.62, dd + 0.4, 3, 1), roofM); rf.rotation.z = Math.PI / 2; rf.rotation.y = Math.PI / 2; rf.rotation.x = Math.PI / 2; rf.position.y = hh + ww * 0.28; g.add(rf);
    g.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); g.rotation.y = rn() * 0.4 + (i % 2) * Math.PI / 2; scene.add(g); }
  const ch = new THREE.Mesh(new THREE.BoxGeometry(3, 12, 3), wallM[2]); ch.position.set(0, 6, 0); scene.add(ch); const sp = new THREE.Mesh(new THREE.ConeGeometry(2.2, 7, 4), new THREE.MeshStandardMaterial({ color: 0x4a5058, roughness: 0.6 })); sp.position.set(0, 15.5, 0); sp.rotation.y = Math.PI / 4; scene.add(sp);
  for (let i = 0; i < 70; i++) { const p = PINE.clone(); const a = rn() * 6.28, r = 32 + rn() * 30; p.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); p.scale.setScalar(0.9 + rn() * 0.6); scene.add(p); }
  const ring = new THREE.Mesh(new THREE.TorusGeometry(24, 0.7, 8, 120), new THREE.MeshBasicMaterial({ color: 0xff3a2a, transparent: true, toneMapped: false })); ring.rotation.x = Math.PI / 2; ring.position.y = 0.3; scene.add(ring);
  const gTanks = []; for (let i = 0; i < 7; i++) { const a = -0.6 + i * 0.9; const T = model('tiger'); T.scale.setScalar(0.8); T.position.set(Math.cos(a) * 26, 0, Math.sin(a) * 26); T.rotation.y = -a + Math.PI; scene.add(T); gTanks.push(T); }
  // foxhole near camera at the south edge, two paratroopers looking out at a German tank
  const fx = V(4, 0, 19); const hole = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.0, 0.3, 18), new THREE.MeshStandardMaterial({ color: 0x8a8278, roughness: 1 })); hole.position.set(fx.x, 0.05, fx.z); scene.add(hole);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.3, 0.22, 8, 24), new THREE.MeshStandardMaterial({ color: 0xd8dce2, roughness: 0.9 })); rim.rotation.x = Math.PI / 2; rim.position.set(fx.x, 0.2, fx.z); scene.add(rim);
  const s1 = makePro(scene, { who: 'pzgren', hue: OD, height: 1.78 }), s2 = makePro(scene, { who: 'pzgren', hue: OD_DARK, height: 1.74 });
  s1.root.position.set(fx.x - 0.6, -0.75, fx.z); s2.root.position.set(fx.x + 0.65, -0.75, fx.z + 0.2);
  snowfall(scene, [fx.x, 0, fx.z], { n: 1500, r: 14, h: 10, size: 0.06 });
  const c = cam(W > H ? 40 : 46); const d = D(1);
  return { scene, camera: c, update(t) { TT = t; ring.material.opacity = 0.55 + 0.35 * Math.sin(t * 6); ring.scale.setScalar(1 - 0.06 * easeInOut(range(t, 0.8, d)));
    s1.pose('kn_look', t, { from: 0.2, face: 0.35, ground: false }); s2.pose('kn_look', t, { from: 1.0, face: -0.3, ground: false });
    const k = easeInOut(range(t, 0.25, d)); place(c, [fx.x + lerp(0.3, 4, k), lerp(1.25, 34, k), fx.z + lerp(3.0, 44, k)], [lerp(fx.x, 0, k), lerp(0.9, 0, k), lerp(fx.z, 0, k)]);
    const hp = s1.headPos();
    return DAY({ exposure: 1.15, gfx: TAG(c, W, H, hp.clone().add(V(0, 0.15, 0)), '101st AIRBORNE', -60, -260, '#9fd0ff', 0.15) + TAG(c, W, H, gTanks[3].position.clone().add(V(0, 3, 0)), 'GERMAN ARMY', 40, 260, '#ff6a4a', 1.2) + (t > 1.6 ? BIG(H, 'SURROUNDED', t - 1.6, '#ff5a4a') : '') });
  } };
}
// 2 the Jumbo: normal Sherman next to it, the extra plate drops on and glows (winter)
function c_build(a) { const o = s_build({ ...a, makeStage: a.makeStage }); return o; }
// 3 Lt. Charles Boggess in the hatch, tracking alongside: 75 mm fires, tracers into the trees, a hit in the woods
function c_boggess({ makeStage, W, H }) {
  const w = winter(makeStage, { links: 1 }); const c = cam(W > H ? 40 : 46); const d = D(3); const cm = commander(w, 'vb_point');
  const tgs = [V(48, 1.5, 9), V(46, 2.4, 7), V(50, 1.0, 10), V(47, 2.0, 8.5), V(49, 1.2, 11)]; const g = guns(w, tgs.map(p => p.clone()));
  const bm = boom(w.scene, V(34, 0, 10), 1.6, 4), bm2 = boom(w.scene, V(38, 0, 12), 1.1, 9); const F = [0.6, 1.9];
  return { scene: w.scene, camera: c, update(t) { TT = t; const x = t * 3.0; w.T.position.x = x; w.T.position.y = Math.sin(t * 9) * 0.02; w.T.userData.dust(t);
    g.set(t, F); bm.set(t - 0.85); bm2.set(t - 2.15); cm.pose(cm.clip, t, { from: 0.2, face: Math.PI / 2 + 0.25, ground: false });
    const h = w.T.localToWorld(HATCH(w.tb, w.T).clone()); place(c, [h.x + 3.8, h.y + 0.5, h.z - 4.6], [h.x - 0.3, h.y - 0.1, h.z]); addShake(c, t, F.some(f => t > f && t < f + 0.4) ? 10 : 2.2, 4);
    return DAY({ exposure: 1.15, gfx: TAG(c, W, H, cm.headPos().add(V(0, 0.2, 0)), 'LT. BOGGESS', 120, -300, '#ffd400', 0.2) });
  } };
}
// 4 German shots bounce off the Jumbo front (winter, slow motion)
function c_bounce({ makeStage, W, H }) {
  const w = winter(makeStage, { links: 1 }); const c = cam(W > H ? 40 : 46); const d = D(4); const hp = w.front.clone(); const out = V(0.5, 1, -0.4).normalize(); const fx = bounceFX(w.scene, hp.clone().add(V(26, 0.6, 9)), hp, out, 0.45);
  const fx2 = bounceFX(w.scene, hp.clone().add(V(24, 1.2, -8)), hp.clone().add(V(0, 0.25, -0.4)), V(0.4, 1, 0.6).normalize(), 0.3); const tH = 0.55, t2 = 1.55;
  return { scene: w.scene, camera: c, update(t) { TT = t; const a = t - tH, sl = a < -0.25 ? a : -0.25 + (a + 0.25) * 0.3; fx.set(sl + 0.45, 0.45); fx2.set(t - t2, 0.3);
    const k = easeOut(range(t, 0, d)); place(c, [hp.x + lerp(7.6, 6.9, k), lerp(2.4, 2.2, k), lerp(6.4, 5.9, k)], [hp.x - 1.6, 1.2, 0]); addShake(c, t, (t > tH && t < tH + 0.5) || (t > t2 + 0.3 && t < t2 + 0.7) ? 9 : 0.6, 5);
    return DAY({ exposure: 1.15, gfx: TAG(c, W, H, hp, 'BOUNCED OFF!', 40, -300, '#ff6a4a', tH + 0.1) });
  } };
}
// 5 4:50 PM: the tank stops at a pillbox, a 101st soldier walks up to the hatch and reaches up to shake Boggess's hand
function c_meet({ makeStage, W, H }) {
  const w = winter(makeStage, { links: 1 }); const c = cam(W > H ? 40 : 46); const d = D(5); const cm = commander(w, 'kn_look');
  const pb = new THREE.Mesh(new THREE.BoxGeometry(4, 2.2, 4), new THREE.MeshStandardMaterial({ color: 0x8a8a84, roughness: 0.95, map: noiseTex('#8a8a84', '#6a6a64', { seed: 3, rep: 2, blobs: 700 }) })); pb.position.set(12, 1.1, -5); pb.castShadow = true; w.scene.add(pb);
  const slit = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.25, 0.1), new THREE.MeshStandardMaterial({ color: 0x101010 })); slit.position.set(12, 1.5, -2.96); slit.visible = false; w.scene.add(slit);
  const sn = new THREE.Mesh(new THREE.BoxGeometry(4.3, 0.25, 4.3), new THREE.MeshStandardMaterial({ color: 0xe4e8ec, roughness: 0.9 })); sn.position.set(12, 2.3, -5); w.scene.add(sn);
  const gi = makePro(w.scene, { who: 'pzgren', hue: OD, height: 1.78 }); const tR = 2.6;
  return { scene: w.scene, camera: c, update(t) { TT = t; w.T.userData.dust(t, false); const h = w.T.localToWorld(HATCH(w.tb, w.T).clone());
    const walkT = Math.min(t, tR); const u = easeOut(range(walkT, 0, tR)); gi.root.position.set(lerp(h.x + 8, h.x + 1.4, u), 0, lerp(-2.6, 1.9, u)); gi.root.rotation.y = 0;
    if (t < tR) gi.pose('walk_in', t, { from: 0.3, face: Math.atan2(-6.6, 4.5), inPlace: true }); else gi.pose('q_Interact', t - tR, { from: 0.0, face: Math.PI * 0.86, inPlace: true });
    if (t < tR) cm.pose(cm.clip, t, { from: 0.8, face: 0.6, ground: false }); else cm.pose('q_Interact', t - tR, { face: 0.6, ground: false });
    place(c, [h.x + 5.0, 3.1, h.z + 6.6], [h.x + 0.9, 2.0, h.z + 1.0]); addShake(c, t, 1.0, 8);
    return DAY({ exposure: 1.15, gfx: TAG(c, W, H, gi.headPos().add(V(0, 0.15, 0)), '101st AIRBORNE', 40, -250, '#9fd0ff', 0.3) + TAG(c, W, H, cm.headPos().add(V(0, 0.15, 0)), 'BOGGESS', -40, -300, '#ffd400', 0.6) });
  } };
}
// stencil / chalk text on a transparent canvas plane
function textPlane(txt, w, h, { color = '#f2efe0', font = '900 64px Lab, sans-serif', cw = 512, chh = 128 } = {}) { const cv = document.createElement('canvas'); cv.width = cw; cv.height = chh; const g = cv.getContext('2d'); g.fillStyle = color; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, cw / 2, chh / 2 + 2);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false })); m.userData.noClip = true; return m; }
// 6 forgotten: the tank on a plinth at a US base gate in Germany; time-lapse days/seasons, chalk name fades, soldiers hurry past
function c_gate({ makeStage, W, H }) {
  const w = field(makeStage, { links: 1 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(6);
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80))).forEach(o => o.visible = false);
  const conc = new THREE.MeshStandardMaterial({ color: 0xa8a49c, roughness: 0.9, map: noiseTex('#aaa69e', '#8e8a82', { seed: 8, rep: 3, blobs: 800 }) });
  const plinth = new THREE.Mesh(new THREE.BoxGeometry(10, 0.6, 4.8), conc); plinth.position.set(-0.2, 0.3, 0); sc.add(plinth);
  const wall = new THREE.Mesh(new THREE.BoxGeometry(30, 1.2, 0.5), conc); wall.position.set(0, 0.6, -6); sc.add(wall);
  const booth = new THREE.Mesh(new THREE.BoxGeometry(2.2, 2.6, 2.2), new THREE.MeshStandardMaterial({ color: 0xd8d2c0, roughness: 0.8 })); booth.position.set(9, 1.3, -3.5); sc.add(booth);
  const bar = new THREE.Mesh(new THREE.BoxGeometry(6, 0.12, 0.12), new THREE.MeshStandardMaterial({ color: 0xd83a2a, roughness: 0.6 })); bar.position.set(13, 1.1, -3.5); sc.add(bar);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 9, 8), new THREE.MeshStandardMaterial({ color: 0xcfd2d6, metalness: 0.6, roughness: 0.3 })); pole.position.set(-7, 4.5, -4.5); sc.add(pole);
  const sign = textPlane('U.S. ARMY GARRISON', 4.6, 0.6, { color: '#f4f1e6', font: '900 54px Lab, sans-serif' }); const sb = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 0.8), new THREE.MeshStandardMaterial({ color: 0x2a3a5a })); sb.position.set(4, 1.75, -5.7); sign.position.set(4, 1.75, -5.68); sc.add(sb, sign);
  const chalk = textPlane('FIRST IN BASTOGNE', 2.6, 0.4, { color: '#f4f4ee', font: '700 58px "Segoe Print", cursive' }); w.T.position.y = 0; chalk.position.copy(SIDE(w, w.tb.max.x - 3.0, 1.75)); w.T.add(chalk);
  w.T.position.y = 0.6; const ground0 = sc.children.find(o => o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.width === 400);
  const snowG = ground(sc, '#e2e5e8', '#c0c4ca', { rep: 30, seed: 2 }); snowG.position.y = 0.002; snowG.material.transparent = true;
  const sun = sc.children.find(o => o.isDirectionalLight); const hemi = sc.children.find(o => o.isHemisphereLight); const sun0 = sun.intensity, hemi0 = hemi.intensity;
  const wk = [0, 1, 2].map(i => makePro(sc, { who: 'pzgren', hue: i % 2 ? OD : OD_DARK, height: 1.76 + i * 0.03 }));
  const tankM = []; w.T.traverse(o => { if (o.isMesh && o.material && o.material.color && o !== chalk) { o.material = o.material.clone(); tankM.push([o.material, o.material.color.clone()]); } });
  return { scene: sc, camera: c, update(t) { TT = t; const k = range(t, 0, d), cyc = t * 2.2;
    const day = 0.5 + 0.5 * Math.cos(cyc * Math.PI * 2); sun.intensity = sun0 * (0.15 + 0.85 * day); hemi.intensity = hemi0 * (0.35 + 0.65 * day); sun.position.set(-8 * Math.cos(cyc * 6.28), 6 + 3 * Math.sin(cyc * 6.28), 4);
    snowG.material.opacity = 0.5 + 0.5 * Math.sin(t * 2.6 * Math.PI * 0.5 + 1); chalk.material.opacity = 1 - easeIn(range(t, 0.3, d * 0.8));
    tankM.forEach(([m, c0]) => m.color.copy(c0).lerp(new THREE.Color(0x7a7c6a), k * 0.45));
    wk.forEach((p, i) => { const ph = ((t * 0.55 + i * 0.37) % 1); p.root.position.set(lerp(-14, 16, ph), 0, 3.2 + i * 0.7); p.pose('walk_in', t * 2.2 + i, { from: 0.3, face: Math.PI / 2, inPlace: true, loop: true }); });
    place(c, [lerp(9.5, 8.2, k), lerp(2.4, 2.2, k), lerp(11.5, 10.0, k)], [0.3, 1.5, 0]);
    const yr = Math.round(lerp(1957, 2007, k));
    return DAY({ exposure: 1.1, gfx: `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 120px/1 Lab;color:#fff;-webkit-text-stroke:7px #000;paint-order:stroke fill">${yr}</div>` + TAG(c, W, H, w.T.localToWorld(chalk.position.clone()), 'NAME WORN OFF', -40, 300, '#e8e8e8', 1.0) });
  } };
}
// 7 2008: a scan finds the serial number, MATCH, chalk name writes itself back on, pull back into the museum spotlight
function c_reveal({ makeStage, W, H }) {
  const w = field(makeStage, { links: 1 }); const sc = w.scene; const c = cam(W > H ? 40 : 46); const d = D(7);
  sc.children.filter(o => o.isMesh && o.geometry && (o.geometry.type === 'IcosahedronGeometry' || (o.geometry.type === 'BoxGeometry' && o.geometry.parameters.width === 80))).forEach(o => o.visible = false);
  setSky(sc, 0x0c0e12, 0x16181e, 0x22252c, 0x22252c); sc.fog = null; ground(sc, '#2a2c30', '#1c1e22', { rep: 20, seed: 3, rough: 0.35 });
  sc.children.filter(o => o.isDirectionalLight).forEach(l => l.intensity *= 0.25); sc.children.filter(o => o.isHemisphereLight).forEach(h => h.intensity *= 0.35);
  for (const x of [-4, 0, 4]) { const sp = new THREE.SpotLight(0xfff0d8, 70, 30, 0.55, 0.5, 1.3); sp.position.set(x, 10, 5); sp.target.position.set(x * 0.5, 0.5, 0); sp.castShadow = x === 0; sc.add(sp, sp.target); }
  const rope = new THREE.MeshStandardMaterial({ color: 0x8a1a1a, roughness: 0.6 }), brass = new THREE.MeshStandardMaterial({ color: 0xc8a050, metalness: 0.9, roughness: 0.3 });
  for (let i = 0; i < 7; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1, 10), brass); p.position.set(-6 + i * 2.4, 0.5, 4.2); sc.add(p); if (i < 6) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.4, 6), rope); r.rotation.z = Math.PI / 2; r.position.set(-4.8 + i * 2.4, 0.85, 4.2); sc.add(r); } }
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.28), new THREE.MeshStandardMaterial({ color: 0x8a8670, metalness: 0.6, roughness: 0.45 })); const sp = SIDE(w, w.tb.max.x - 1.6, 1.7); plate.position.copy(sp); w.T.add(plate);
  const scanL = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.4), glow(0x6ad8ff, 3)); scanL.position.copy(sp).add(V(0, 0, 0.01)); w.T.add(scanL);
  const ch1 = textPlane('COBRA KING', 1.7, 0.34, { color: '#f4f4ee', font: '700 70px "Segoe Print", cursive' }), ch2 = textPlane('FIRST IN BASTOGNE', 1.9, 0.27, { color: '#f4f4ee', font: '700 54px "Segoe Print", cursive' });
  ch1.position.copy(SIDE(w, w.tb.max.x - 3.1, 1.85)); ch2.position.copy(SIDE(w, w.tb.max.x - 3.1, 1.52)); w.T.add(ch1, ch2);
  const tM = d * 0.38;
  return { scene: sc, camera: c, update(t) { TT = t; const sw = range(t, 0.1, tM); scanL.position.x = sp.x - 0.22 + 0.44 * ((sw * 3) % 1); scanL.visible = t < tM + 0.1;
    ch1.material.opacity = easeOut(range(t, tM + 0.2, tM + 0.8)); ch2.material.opacity = easeOut(range(t, tM + 0.5, tM + 1.1));
    const P = w.T.localToWorld(sp.clone()); const k = easeInOut(range(t, tM + 0.3, d)); const M = w.T.localToWorld(V(w.tb.max.x - 2.9, 1.65, P.z)); place(c, [M.x + lerp(0.3, 3.5, k), lerp(1.9, 2.8, k), P.z + lerp(9.0, 13.5, k)], [lerp(M.x, w.T.position.x + 0.3, k), lerp(1.65, 1.5, k), lerp(P.z, 0, k)]);
    const match = t > tM ? `<div style="position:absolute;left:0;right:0;top:${H * 0.1}px;text-align:center"><span style="display:inline-block;background:linear-gradient(135deg,rgba(10,30,16,.92),rgba(20,60,30,.85));border:3px solid #5aff8a;border-radius:16px;padding:16px 30px;font:900 56px/1 Lab;color:#fff;box-shadow:0 0 30px #5aff8a66;opacity:${eo((t - tM) / 0.25)}">SERIAL No. <span style="color:#5aff8a">MATCH ✓</span></span></div>` : `<div style="position:absolute;left:0;right:0;top:${H * 0.1}px;text-align:center;font:900 64px/1 Lab;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill">2008</div>`;
    return DAY({ exposure: 1.2, bloom: 0.5, gfx: match + (t > tM + 0.9 ? BIG(H, 'COBRA KING', t - tM - 0.9) : '') + TAG(c, W, H, P, 'SERIAL No.', -40, 260, '#6ad8ff', 0.15) });
  } };
}

const BUILD = [c_dash, c_ring, s_build, c_boggess, c_bounce, c_meet, c_gate, c_reveal];
const CUTS = [[], [], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
