// "This Sherman Always Drove First Into German Guns" - Military Short 15 (20 Dec 2026), danger vs tank (German 88 vs Sherman Jumbo).
// Sources: Wikipedia M4A3E2 "Jumbo" (extra 1.5 in plate on the glacis, ~4 in hull front, ~6 in turret front, 254 built, led columns); Cobra King first into Bastogne 26 Dec 1944.
// Models: M4 Sherman by barking_dogo, Tiger I by Miron (CC-BY). GI = real MakeHuman person on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, xray, glow, noiseTex, muzzle, tracer, snowfall } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { mt_strike: K('mt_strike'), kn_proud: K('kn_proud'), ht_flinch: K('ht_flinch'), st_peek: K('st_peek'), kn_look: K('kn_look') });
await preload(['sherman2', 'tiger', 'shell']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(6) + 0.3, B(7) - 0.05, 'DEC 26, 1944', 52],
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
  const w = field(makeStage); w.T.position.z = 1.8; const N = model('sherman2'); N.position.z = -1.8; w.scene.add(N); const c = cam(W > H ? 40 : 46); const d = D(2);
  const pl = w.plate, P0 = pl.position.clone(); const om = pl.material, hot = new THREE.MeshStandardMaterial({ color: 0xff9a3a, emissive: 0x8a3a08, roughness: 0.5, metalness: 0.3 });
  const sp = sparkBurst(w.scene, w.front.clone().add(V(0, 0, 1.8)), V(1, 0.6, 0), { n: 50, len: 0.9 });
  return { scene: w.scene, camera: c, update(t) { TT = t;
    const u = easeOut(range(t, 0.15, 0.9)); pl.position.copy(P0).addScaledVector(w.plateN, (1 - u) * 1.8).addScaledVector(w.plateUp, (1 - u) * 0.5); pl.material = t > 0.9 && t < d - 0.3 ? hot : om; sp.set(t > 0.9 ? t - 0.9 : -1);
    const k = easeInOut(range(t, 0, d)); place(c, [w.front.x + lerp(15, 13, k), lerp(5.5, 5.0, k), 0], [w.front.x - 2.5, 0.9, 0]); addShake(c, t, t > 0.85 && t < 1.2 ? 4 : 0.6, 3);
    const fJ = w.front.clone().add(V(0.1, 0, 1.8)), fN = w.front.clone().add(V(0, 0.6, -1.8));
    return DAY({ gfx: TAG(c, W, H, fN, 'NORMAL', 40, -300, '#e8e8e8') + TAG(c, W, H, fJ, 'JUMBO: EXTRA PLATE', -20, 330, '#ffd400', 0.9) });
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

const BUILD = [s_hook, s_88, s_build, s_numbers, s_bounce, s_column, s_bastogne, s_loop];
const CUTS = [[], [1.0], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
