// "FROZEN" no-narration Military Short sample (21 Dec 2026): Russia, winter 1941. The engine oil froze solid, so the driver lit a fire
// under the tank and the crew hand-cranked it until it caught. Source: "Panzer Warfare on the Eastern Front" (H. Schaufler, ed.), ch. "Knocked out at fifty below":
// "The driver lit up a bundle of straw under the oil pan to warm up the oil enough so that the engine could turn over." / "That meant using the hand crank!" / -54 that night.
// Models: Panzer IV (Sketchfab CC-BY, see tiger/assets), WW2 Panzergrenadier by britdawgmasterfunk (CC-BY), Poly Haven CC0 world. SAMPLE ONLY (not queued).
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, flare, glowTex, boom, sparkBurst, smokeSprite, xray, glow, noiseTex, muzzle, tracer, snowfall } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';
import { loadPros, makePro, OD, OD_DARK } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['qwantani_moonrise_puresky_2k'], texs: ['snow_02', 'snow_03'], models: ['fir_tree_01', 'wooden_bucket_01', 'wooden_crate_01', 'metal_jerrycan_green', 'rock_07', 'tree_stump_01'] });

globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`;
await preload(['pz4']);
const Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { kn_look: K('kn_look'), walk_in: K('walk_in'), fb_sprint: K('fb_sprint'), q_Interact: Q('q_Interact'), q_Fixing_Kneeling: Q('q_Fixing_Kneeling'), q_Crouch_Idle_Loop: Q('q_Crouch_Idle_Loop'), cv_shiver: K('cv_shiver'), fb_coldhands: K('fb_coldhands'), fb_celebrate: K('fb_celebrate'), fb_tired: K('fb_tired'), ht_lever: K('ht_lever'), q_Push_Loop: Q('q_Push_Loop'), fb_mowpush: K('fb_mowpush') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.2, B(1) + 2.6, 'RUSSIA, WINTER 1941', 52],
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


const greyBoom = b => { const s0 = b.set; b.set = a => { s0(a); if (a < 0) return; b.g.children.forEach(o => { if (o.isPointLight) o.intensity *= 0.28; if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) { o.material.color.set(0x8a847c); o.material.opacity *= 0.35; o.position.multiplyScalar(1.6); } }); }; return b; };
const IWO = (o = {}) => ({ exposure: 1.2, bloom: 0.35, ao: !globalThis.NOAO, film: 1, ...o });
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in
const tickW = (w, t) => { if (w.scene.userData.drift) w.scene.userData.drift(t); if (w.scene.userData.dustP) w.scene.userData.dustP.position.set(Math.sin(t * 0.3) * 0.6, -((t * 0.15) % 1) * 0.6, t * 0.25); };


// ================= FROZEN (21 Dec 2026): no narration, picture + sound only =================
const GER = { who: 'pzgren', helmet: 'own', height: 1.78, hue: [92, 100, 80] };
const COLD = (o = {}) => ({ exposure: 0.95, bloom: 0.6, ao: !globalThis.NOAO, film: 1, night: 1, ...o });
// winter night: moonrise photo sky, scanned snow, fir forest (impostor cards), falling snow, the Panzer IV parked (gun +x)
function steppe(makeStage, opts = {}) {
  const sc = makeStage({ shadowSize: 14, sunDir: [-6, 4, 3], sun: 1.2 }); const key = sc.userData.key;
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  key.color.set(0xa8bcff); key.intensity = 1.1; realSky(sc, 'qwantani_moonrise_puresky_2k', { az: opts.az ?? 2.4, bg: 1.3, env: 0.9, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x8a9ad0); h.groundColor.set(0x404858); h.intensity = 0.45; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.5; l.color.set(0x9ab0e8); });
  const kc = key.shadow.camera; kc.left = kc.bottom = -14; kc.right = kc.top = 14; kc.far = 60; kc.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048);
  terrain(sc, { a: 'snow_02', b: 'snow_03', tint: 0xb8c2d8, tintB: 0xb0bad0, rep: 3.0, amp: 0.8, flat: [[0, 0, 10]], craters: 0, seed: 15 }); sc.fog = new THREE.FogExp2(0x5a6688, 0.018);
  const hAt = sc.userData.heightAt; let s = 7; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 70; i++) { const a = rn() * 6.28, r = 13 + rn() * 40; const x = Math.cos(a) * r, z = Math.sin(a) * r; const tr = cardTree('fir_tree_01', 7 + rn() * 7, 0x8a96a8); tr.position.set(x, hAt(x, z) - 0.2, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  const T = model('pz4'); sc.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  T.traverse(o => { if (o.isMesh && o.material) { o.material = o.material.clone(); o.material.color.multiplyScalar(0.95); } });
  // frost/snow on the deck: white sprinkles over the top surfaces
  const sn = snowfall(sc, [0, 0, 0], { n: 3200, r: 24, h: 14, size: 0.06, seed: 5 }); sn.material.color.set(0xe8eeff); sc.userData.snowP = sn;
  for (const [n, x, z, sz, ry] of [['wooden_crate_01', -5.5, 3.2, 0.7, 0.4], ['metal_jerrycan_green', -5.0, 2.4, 0.45, 1.2], ['wooden_bucket_01', -4.6, -2.6, 0.35, 0], ['tree_stump_01', 7, 4.5, 0.9, 0]]) { const p = prop(n, sz); p.position.set(x, hAt(x, z), z); p.rotation.y = ry; sc.add(p); }
  const rear = V(tb.min.x, 0, 0), belly = V((tb.min.x + tb.max.x) / 2 - 1.2, 0, 0);
  const exh = [V(tb.min.x + 0.05, 1.22, 0.35), V(tb.min.x + 0.05, 1.22, -0.35)];
  return { scene: sc, T, tb, rear, belly, exh, hAt };
}
const tickSnow = (w, t, wind = 0.6) => { const p = w.scene.userData.snowP; if (p) p.position.set(Math.sin(t * 0.4) * 0.5 + t * wind * 0.3, -((t * 0.9) % 14), 0); };
// a bundle of straw on the snow under the oil pan + its fire (flames = additive glow sprites that lick upward, warm flickering light)
function strawFire(sc, at) { const g = new THREE.Group(); g.position.copy(at); sc.add(g);
  const st = new THREE.MeshStandardMaterial({ color: 0x8a7040, roughness: 0.95 }); const geo = new THREE.CylinderGeometry(0.0022, 0.0028, 0.42, 3); const im = new THREE.InstancedMesh(geo, st, 520); const M = new THREE.Matrix4(); let s = 3; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 520; i++) { const r = Math.sqrt(rn()) * 0.2, a = rn() * 6.28; M.makeRotationFromEuler(new THREE.Euler((rn() - 0.5) * 0.7, rn() * 6, Math.PI / 2 + (rn() - 0.5) * 0.7)); M.setPosition(Math.cos(a) * r, 0.01 + rn() * 0.09 * (1 - r * 3), Math.sin(a) * r); im.setMatrixAt(i, M); }
  const ash = new THREE.Mesh(new THREE.CircleGeometry(0.32, 24), new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 1, transparent: true, opacity: 0.85 })); ash.rotation.x = -Math.PI / 2; ash.position.y = 0.006; g.add(ash); im.castShadow = true; im.userData.noClip = true; g.add(im);
  const fl = []; for (let i = 0; i < 12; i++) { const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: i % 3 ? 0xff7a20 : 0xffc060, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); f.userData.i = i; g.add(f); fl.push(f); }
  const L = new THREE.PointLight(0xff8a30, 0, 9, 1.6); L.position.y = 0.4; g.add(L); const sm = []; for (let i = 0; i < 8; i++) { const p = smokeSprite(0x5a5650); p.userData.i = i; g.add(p); sm.push(p); }
  return { g, set(t, k = 1) { fl.forEach(f => { const a = (t * 1.6 + f.userData.i / 12) % 1; f.position.set(Math.sin(f.userData.i * 2.1 + t * 3) * 0.12 * (1 - a), 0.08 + a * 0.55 * k, Math.cos(f.userData.i * 1.3 + t * 2) * 0.1); f.scale.set(0.45 * (1 - a * 0.7) * k, 0.75 * (1 - a * 0.5) * k, 1); f.material.opacity = (1 - a) * k * 0.9; f.visible = k > 0.01; });
    L.intensity = k * (14 + 5 * Math.sin(t * 23) + 3 * Math.sin(t * 37)); sm.forEach(p => { const a = (t * 0.5 + p.userData.i / 8) % 1; p.position.set(a * 0.3, 0.5 + a * 0.6, 0); p.scale.setScalar(0.3 + a * 0.9); p.material.opacity = 0.35 * (1 - a) * k; }); } }; }
// exhaust: cough (k small, dark puffs) or running (steady grey jet); .set(t, mode, a) mode 'off' | 'cough' | 'run'
function exhaust(sc, pts) { const ps = pts.map(() => { const arr = []; for (let i = 0; i < 16; i++) { const p = smokeSprite(0x6a6660); p.userData.i = i; sc.add(p); arr.push(p); } return arr; });
  return { set(t, mode, a = 0) { ps.forEach((arr, j) => arr.forEach(p => { const u = (t * (mode === 'run' ? 2.2 : 1.2) + p.userData.i / 16) % 1; const on = mode === 'run' || (mode === 'cough' && a < 1.2);
    p.visible = on; if (!on) return; const burst = mode === 'run' ? 1 : Math.exp(-a * 2.2); p.position.copy(pts[j]).add(V(-u * 2.2 * (mode === 'run' ? 1 : 0.6), u * 1.1, (p.userData.i % 3 - 1) * 0.15 * u)); p.scale.setScalar(0.3 + u * (mode === 'run' ? 2.2 : 1.5)); p.material.opacity = (mode === 'run' ? 0.8 : 0.65) * (1 - u) * burst; p.material.color.set(mode === 'run' ? 0xb4b4bc : 0x2e2a26); })); } }; }
// the hand crank stuck into the rear plate (inertia starter), turns with angle .set(a)
function crank(w) { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x3a3c3a, metalness: 0.8, roughness: 0.4 }); const ax = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.45, 8), m); ax.rotation.z = Math.PI / 2; ax.position.x = -0.22; g.add(ax);
  const arm = new THREE.Group(); arm.position.x = -0.45; g.add(arm); const a1 = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.19, 0.035), m); a1.position.y = 0.095; arm.add(a1); const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 8), new THREE.MeshStandardMaterial({ color: 0x5a3e24, roughness: 0.8 })); hd.rotation.z = Math.PI / 2; hd.position.set(-0.1, 0.19, 0); arm.add(hd);
  g.position.set(w.tb.min.x, 0.72, 0); w.scene.add(g); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return { g, grip: () => hd.getWorldPosition(V()), set(a) { arm.rotation.x = a; a1.scale.y = 1; a1.position.y = 0.095; hd.position.y = 0.19; g.updateMatrixWorld(true); },
    snap(p) { p.root.updateMatrixWorld(true); const H = p.B.RightHand.getWorldPosition(V()), E = p.B.RightForeArm.getWorldPosition(V()); const pm = H.clone().add(H.clone().sub(E).normalize().multiplyScalar(0.07)); const l = g.worldToLocal(pm);
      const r = clamp(Math.hypot(l.y, l.z), 0.12, 0.3); arm.rotation.x = Math.atan2(l.z, l.y); a1.scale.y = r / 0.19; a1.position.y = r / 2; hd.position.y = r; g.updateMatrixWorld(true); } }; }
// generic two-bone IK for the pro rig: swing upper arm then forearm so the hand lands on target; elbow bends toward pole
const _qa = new THREE.Quaternion(), _qb = new THREE.Quaternion();
function swing(bone, from, to) { const q = _qa.setFromUnitVectors(from.clone().normalize(), to.clone().normalize()); const wq = bone.getWorldQuaternion(_qb.clone()); const pq = bone.parent.getWorldQuaternion(new THREE.Quaternion()).invert(); bone.quaternion.copy(pq.multiply(q.multiply(wq))); bone.updateMatrixWorld(true); }
function follow(p, side, target, keep) { const S_ = side === 'l' ? 'Left' : 'Right'; if (p._off) p.root.position.sub(p._off); p._off = V(); p.root.updateMatrixWorld(true); const S = p.B[S_ + 'Arm'].getWorldPosition(V()); const dv = target.clone().sub(S); const L = dv.length(); if (L <= keep) return; dv.multiplyScalar((L - keep) / L); dv.y = clamp(dv.y, -0.14, 0.04); p.root.position.add(dv); p._off.copy(dv); p.root.updateMatrixWorld(true); }
function ik2(p, side, target, pole) { const S_ = side === 'l' ? 'Left' : 'Right'; const up = p.B[S_ + 'Arm'], lo = p.B[S_ + 'ForeArm'], hd = p.B[S_ + 'Hand']; p.root.updateMatrixWorld(true);
  const S = up.getWorldPosition(V()), E0 = lo.getWorldPosition(V()), H0 = hd.getWorldPosition(V()); const a = E0.distanceTo(S), b = H0.distanceTo(E0);
  const D = target.clone().sub(S); const d = Math.min(D.length(), a + b - 1e-3); const dir = D.normalize(); const cA = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1), sA = Math.sqrt(1 - cA * cA);
  const pp = pole.clone().sub(S); pp.addScaledVector(dir, -pp.dot(dir)).normalize(); const E = S.clone().addScaledVector(dir, a * cA).addScaledVector(pp, a * sA);
  swing(up, E0.clone().sub(S), E.clone().sub(S)); const E1 = lo.getWorldPosition(V()), H1 = hd.getWorldPosition(V()); swing(lo, H1.clone().sub(E1), S.clone().addScaledVector(dir, d).sub(E1)); }
const engShake = (w, t, amp) => { w.T.position.set(Math.sin(t * 61) * 0.004 * amp, Math.sin(t * 47) * 0.006 * amp, Math.sin(t * 53) * 0.003 * amp); };
const FIRE_AT = w => V(w.tb.min.x + 1.3, w.hAt(w.tb.min.x + 1.3, 0) + 0.02, 0.0);

// 0 HOOK: under the tank, a flame bursts out of a straw bundle on the snow; orange light on frosted steel
function f_fire({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(0); const F = strawFire(w.scene, FIRE_AT(w)); const fp = FIRE_AT(w);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t, easeOut(range(t, 0.0, 0.35)));
    const u = easeOut(range(t, 0, d)); place(c, [fp.x - lerp(2.9, 2.5, u), 0.3, fp.z + 0.35], [fp.x, 0.3, fp.z]); addShake(c, t, 1, 1);
    return COLD({ dof: { focus: 2.2, aperture: 0.004, maxblur: 0.008 }, gfx: HOOK(W, H, t, '&minus;40&deg;', '#e8f2ff') }); } }; }
// 1 wide: the Panzer stands frozen in the snow, fir forest, moonrise; two men stamp and shiver beside it; the glow underneath
function f_wide({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(1); const F = strawFire(w.scene, FIRE_AT(w));
  const a = makePro(w.scene, GER), b = makePro(w.scene, GER); a.root.position.set(-1.0, 0, 2.6); b.root.position.set(1.0, 0, 2.9);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 2, 1); a.pose('cv_shiver', t, { face: 0.4, inPlace: true, loop: true }); b.pose('fb_coldhands', t, { face: -0.6, inPlace: true, loop: true });
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-3, -1.5, u), lerp(2.6, 2.3, u), lerp(12.5, 11.5, u)], [0, 1.2, 0]); addShake(c, t, 0.8, 2);
    return COLD({}); } }; }
// 2 the driver kneels in the snow and pushes the burning straw right under the oil pan; frost on the steel
function f_oil({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(2); const fp = FIRE_AT(w); const F = strawFire(w.scene, fp);
  const p = makePro(w.scene, GER); p.root.position.set(w.tb.min.x - 0.6, 0, -0.35);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 4, 1); p.pose('q_Fixing_Kneeling', t, { from: 0.3, face: Math.PI / 2, inPlace: true, loop: true });
    const u = easeOut(range(t, 0, d)); place(c, [w.tb.min.x - lerp(2.3, 2.0, u), lerp(0.75, 0.7, u), lerp(-1.6, -1.4, u)], [fp.x - 0.6, 0.35, 0.2]); addShake(c, t, 1, 3);
    return COLD({ gfx: t > 0.6 ? TAG(c, W, H, V(fp.x, 0.5, fp.z), 'OIL FROZE SOLID', -40, -300, '#9ad0ff', 0.6) : '' }); } }; }
// 3 the hand crank: a man at the rear heaves it round and round, the fire still burning under the hull
function f_crank({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(3); const F = strawFire(w.scene, FIRE_AT(w)); const K = crank(w);
  const p = makePro(w.scene, GER); p.root.position.set(w.tb.min.x - 0.95, 0, 0.32);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 6, 1); K.set(t * 5.5); p.root.position.x = w.tb.min.x - 0.95 + Math.sin(t * 5.5) * 0.05; p.pose('q_Crouch_Idle_Loop', t, { face: Math.PI / 2 - 0.2, inPlace: true, loop: true }); follow(p, 'r', K.grip(), 0.4); ik2(p, 'r', K.grip(), p.root.position.clone().add(V(0, 0.3, 1.2))); K.snap(p);
    const u = easeInOut(range(t, 0, d)); place(c, [w.tb.min.x - lerp(1.6, 1.4, u), 1.0, lerp(-2.0, -1.7, u)], [w.tb.min.x - 0.4, 0.75, 0.2]); addShake(c, t, 1.4, 4);
    return COLD({ gfx: t > 0.4 ? TAG(c, W, H, K.g.getWorldPosition(V()).add(V(-0.3, 0, 0)), 'HAND CRANK', 40, -320, '#ffd400', 0.4) : '' }); } }; }
// 4 a cough: one dark puff from the exhausts, the hull jerks, then nothing; he slumps over the crank
function f_cough({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(4); const F = strawFire(w.scene, FIRE_AT(w)); const K = crank(w); const E = exhaust(w.scene, w.exh);
  const p = makePro(w.scene, GER); p.root.position.set(w.tb.min.x - 0.95, 0, 0.32); const tC = 0.35;
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 9, 1); if (t < 0.9) p.root.position.x = w.tb.min.x - 0.95 + Math.sin((t + 3) * 5.5) * 0.05;
    K.set(t < 0.9 ? (t + 3) * 5.5 : (3.9) * 5.5); p.pose('q_Crouch_Idle_Loop', t + 3, { face: Math.PI / 2 - 0.2, inPlace: true, loop: true }); follow(p, 'r', K.grip(), 0.4); ik2(p, 'r', K.grip(), p.root.position.clone().add(V(0, 0.3, 1.2))); K.snap(p); E.set(t, t > tC ? 'cough' : 'off', t - tC); engShake(w, t, t > tC && t < tC + 0.4 ? 6 : 0);
    const u = easeOut(range(t, 0, d)); place(c, [w.tb.min.x - lerp(2.6, 2.4, u), 1.3, lerp(-2.4, -2.2, u)], [w.tb.min.x - 0.35, 0.85, 0.35]); addShake(c, t, t > tC && t < tC + 0.3 ? 6 : 1, 5);
    return COLD({}); } }; }
// 5 again, harder: the crank spins fast, then the engine CATCHES: exhaust blasts, the hull shakes, snow jumps off the deck
function f_catch({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(5); const F = strawFire(w.scene, FIRE_AT(w)); const K = crank(w); const E = exhaust(w.scene, w.exh);
  const p = makePro(w.scene, GER); p.root.position.set(w.tb.min.x - 0.95, 0, 0.32); const tR = 1.7;
  const puff = snowfall(w.scene, [w.tb.min.x + 2.5, 0, 0], { n: 500, r: 2.2, h: 0.5, size: 0.05, seed: 11 }); puff.material.color.set(0xf4f8ff);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 12, 1);
    const ca = t < tR ? t * 9 : tR * 9 + (t - tR) * 2; K.set(ca); if (t < tR) p.root.position.x = w.tb.min.x - 0.95 + Math.sin(ca) * 0.06; p.pose('q_Crouch_Idle_Loop', t + 5, { face: Math.PI / 2 - 0.2, inPlace: true, loop: true }); if (t < tR + 0.3) { follow(p, 'r', K.grip(), 0.4); ik2(p, 'r', K.grip(), p.root.position.clone().add(V(0, 0.3, 1.2))); K.snap(p); } else p._off = null;
    E.set(t, t > tR ? 'run' : 'off'); engShake(w, t, t > tR ? (t < tR + 0.6 ? 9 : 3) : 0);
    const a = t - tR; puff.visible = a > 0 && a < 1.4; if (puff.visible) { puff.position.set(0, 2.0 + a * 1.2 - a * a * 1.6, 0); puff.material.opacity = 0.9 * (1 - a / 1.4); }
    const u = easeOut(range(t, 0, d)); place(c, [w.tb.min.x - lerp(4.6, 5.4, u), lerp(1.6, 1.9, u), lerp(3.4, 4.0, u)], [w.tb.min.x + 0.8, 1.1, 0]); addShake(c, t, t > tR && t < tR + 0.5 ? 12 : 1.5, 6);
    return COLD({ flash: a > 0 && a < 0.12 ? [255, 210, 150, 0.18] : null }); } }; }
// 6 it runs: they throw their arms up; one holds his hands into the warm exhaust; pull back wide under the moon
function f_cheer({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(6); const F = strawFire(w.scene, FIRE_AT(w)); const E = exhaust(w.scene, w.exh);
  const a = makePro(w.scene, GER), b = makePro(w.scene, GER); a.root.position.set(w.tb.min.x - 1.4, 0, 1.6); b.root.position.set(w.tb.min.x - 1.0, 0, -1.0);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 15, 1 - 0.5 * range(t, 0, d)); E.set(t, 'run'); engShake(w, t, 3);
    a.pose('fb_celebrate', t, { face: -Math.PI / 2 - 0.4, inPlace: true }); b.pose('fb_coldhands', t, { face: Math.PI / 2 + 0.3, inPlace: true, loop: true });
    const u = easeInOut(range(t, 0, d)); place(c, [w.tb.min.x - lerp(4.0, 8.5, u), lerp(1.5, 3.0, u), lerp(3.6, 7.5, u)], [w.tb.min.x + 0.5, 1.0, 0]); addShake(c, t, 1, 7);
    return COLD({}); } }; }
// 7 back under the hull: the straw burns down on the snow, the engine rumbling above it -> loops to frame 1
function f_loop({ makeStage, W, H }) { const w = steppe(makeStage); const c = cam(46); const d = D(7); const fp = FIRE_AT(w); const F = strawFire(w.scene, fp);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickSnow(w, t); F.set(t + 18, lerp(0.6, 0.45, range(t, 0, d))); engShake(w, t, 2.5);
    const u = easeInOut(range(t, 0, d)); place(c, [fp.x - lerp(6.0, 2.9, u), lerp(0.9, 0.3, u), fp.z + lerp(1.6, 0.35, u)], [fp.x, lerp(0.6, 0.3, u), fp.z]); addShake(c, t, 1, 8);
    return COLD({ dof: { focus: lerp(5, 2.4, u), aperture: 0.003, maxblur: 0.008 } }); } }; }
const BUILD = [f_fire, f_wide, f_oil, f_crank, f_cough, f_catch, f_cheer, f_loop];
const CUTS = [[], [], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
