// "Why Sherman Crews Welded Spare Tracks to Their Tanks" - Military Short 14 (20 Dec 2026), danger vs tank (Panzerfaust vs Sherman).
// Sources: Sandboxx / We Are The Mighty "5 types of extra armor": spare track links welded on as add-on armour; track steel softer than armour plate, little protection, extra weight strained the suspension.
// Models: M4 Sherman by barking_dogo, WW2 German Panzerfaust by Tactical_Beard (both CC-BY). GI = real MakeHuman person on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, xray, glow, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { mt_strike: K('mt_strike'), kn_proud: K('kn_proud'), ht_flinch: K('ht_flinch'), st_peek: K('st_peek'), kn_look: K('kn_look') });
await preload(['sherman2', 'pfaust']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'PANZERFAUST', 52],
  [B(2) + 0.3, B(3) - 0.05, 'SPARE TRACK LINKS', 44],
  [B(4) + 0.2, B(5) - 0.05, 'SOFT STEEL', 54],
  [B(5) + 0.2, B(6) - 0.05, 'EXTRA WEIGHT', 50],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'TRACKS AS<br>ARMOUR?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.28}px;text-align:center;font:900 78px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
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
  const scene = makeStage({ shadowSize: 18, sunDir: [-5, 9, 4], sun: 2.1 });
  setSky(scene, 0x5a86bd, 0x9fbfdc, 0xe2e6dc, 0x6a6a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe8efe4); h.groundColor.set(0x5a5a36); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#6e7a40', '#4a5228', { rep: 34, seed: 9 }); scene.fog = new THREE.Fog(0xcdd4cc, 40, 160);
  let s = 21; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const hms = [0x3e5226, 0x34481f, 0x4a5e2c].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 1 }));
  for (let i = 0; i < 160; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55 + rn() * 0.5, 2), hms[i % 3]); const row = i % 2; b.position.set(-34 + (i >> 1) * 0.85 + rn() * 0.5, 0.5 + rn() * 1.3, row ? -12 - rn() * 1.5 : 14 + rn() * 1.5); b.castShadow = true; scene.add(b); }
  const bank = new THREE.MeshStandardMaterial({ color: 0x4a4228, roughness: 1 }); for (const z of [-12.5, 14.5]) { const e = new THREE.Mesh(new THREE.BoxGeometry(80, 0.8, 2.4), bank); e.position.set(0, 0.3, z); scene.add(e); }
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  // glacis: ray-cast from the front (+x side, looking -x) over a grid; keep hits on the sloped front plate
  const hull = []; T.traverse(o => { if (o.isMesh) hull.push(o); }); const rc = new THREE.Raycaster(); const L = new THREE.Group(); T.add(L); const spots = [];
  const hits = []; for (const y of [1.15, 1.3, 1.45]) for (const z of [-0.3, 0, 0.3]) { rc.set(V(tb.max.x + 2, y, z), V(-1, 0, 0)); const hh = rc.intersectObjects(hull, false)[0]; if (hh) hits.push(hh.point.clone()); }
  hits.sort((a, b) => a.y - b.y); const lo = hits.slice(0, 3), hi = hits.slice(-3); const avg = arr => arr.reduce((m, p) => m.add(p), V()).multiplyScalar(1 / arr.length);
  const pLo = avg(lo), pHi = avg(hi); const up = pHi.clone().sub(pLo); up.z = 0; up.normalize(); const nrm = V(up.y, -up.x, 0); if (nrm.x < 0) nrm.negate();   // slope direction + outward normal in the x-y plane
  const base = pLo.clone().addScaledVector(up, -0.12).addScaledVector(nrm, 0.07); base.z = 0;
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(up, nrm, up.clone().cross(nrm)));
  for (let r = 0; r < 6; r++) for (let k = -2; k <= 2; k++) { const pnt = base.clone().addScaledVector(up, r * 0.16).add(V(0, 0, k * 0.43)); spots.push({ p: pnt, r, k }); const l = LINK.clone(true); l.position.copy(pnt); l.quaternion.copy(q); l.userData.i = r * 5 + (k + 2); l.userData.r = r; L.add(l); }
  L.visible = !!links;
  return { scene, T, tb, L, spots, front: spots[12].p.clone() };
}
const glowRing = (col = 0xff4a3a) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 })); s.scale.setScalar(0.5); return s; };
function jetFX(scene) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.05, 1, 8), glow(0xffd080, 2.2)); m.rotation.z = Math.PI / 2; m.visible = false; scene.add(m); return m; }

// 0 hook: fast sweep past the Sherman's nose, track links covering the front
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.5; const f = w.front;
  return { scene: w.scene, camera: c, update(t) {
    if (t < CU) { const k = range(t, 0, CU); place(c, [f.x + lerp(2.6, 3.4, k), lerp(1.0, 1.7, k), lerp(-4.5, 3.5, k)], [f.x - 0.3, 1.2, lerp(-0.6, 0.6, k)]); addShake(c, t, 4, 1); }
    else { const k = easeOut(range(t, CU, d)); place(c, [f.x + lerp(1.6, 1.3, k), lerp(1.6, 1.5, k), lerp(0.9, 0.7, k)], [f.x, 1.3, 0]); addShake(c, t, 1.5, 1); }
    return DAY({ gfx: t < CU ? HOOK(W, H, t) : '' });
  } };
}
// 1 one Panzerfaust could punch through the front: the tube pokes from the hedge, fires (back-blast), the jet hits a BARE Sherman's front
function s_faust({ makeStage, W, H }) {
  const w = field(makeStage, { links: 0 }); w.T.position.x = -2; const c = cam(W > H ? 40 : 46); const d = D(1), tF = 0.55, CU = 1.15;
  const ger = gi2(w.scene, 9.6, 0.4, -Math.PI / 2, 'real_dad', '#6c6c58'); stahlhelm(ger.helm); ger.root.traverse(o => { if (o.isMesh && o.material && o.material.map && o.material.color) {} });
  const hb2 = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.8, 3.6), new THREE.MeshStandardMaterial({ color: 0x4a4228, roughness: 1 })); hb2.position.set(8.9, 0.4, 0.4); w.scene.add(hb2);
  for (let i = 0; i < 9; i++) { if (i >= 3 && i <= 5) continue; const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.45 + (i % 3) * 0.1, 2), new THREE.MeshStandardMaterial({ color: [0x3e5226, 0x34481f, 0x4a5e2c][i % 3], roughness: 1 })); b.position.set(8.9 + (i % 2) * 0.2, 1.05 + (i % 3) * 0.08, -1.2 + i * 0.4); w.scene.add(b); }
  const pf = model('pfaust'); pf.traverse(o => { if (o.isMesh) o.userData.noClip = true; }); const P0 = V(9.3, 1.32, 0.55); pf.position.copy(P0); pf.rotation.y = Math.PI; w.scene.add(pf);
  const hit = w.front.clone().add(V(-2, 0, 0)); const wh = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshStandardMaterial({ color: 0x4a4a30 })); wh.scale.x = 2; w.scene.add(wh); const tr = glowRing(0xffb060); wh.add(tr);
  const bb = boom(w.scene, P0.clone().add(V(0.9, 0, 0)), 0.8, 3); const hb = boom(w.scene, hit, 1.1, 5); const sp = sparkBurst(w.scene, hit, V(1, 0.3, 0), { n: 60, len: 1.4 });
  return { scene: w.scene, camera: c, update(t) {
    act(ger, t, 'st_peek', { from: 0.6, speed: 0, yaw: 0.1 }); face(ger, t, { brow: 0.7 }, 2); pf.position.x = P0.x + (t > tF ? 0.08 * Math.exp(-(t - tF) * 8) : 0); bb.set(t > tF ? t - tF : -1);
    const u = range(t, tF, CU); wh.visible = t > tF && t < CU; wh.position.copy(P0).lerp(hit, u); hb.set(t > CU ? t - CU : -1); sp.set(t > CU ? t - CU : -1);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [P0.x - lerp(2.4, 2.1, k), 1.45, P0.z + lerp(1.6, 1.3, k)], [P0.x, 1.25, P0.z]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [hit.x + lerp(2.8, 2.4, k), 1.7, hit.z + lerp(2.4, 2.0, k)], [hit.x, 1.2, hit.z]); }
    addShake(c, t, (t > tF && t < tF + 0.3) || (t > CU && t < CU + 0.5) ? 9 : 1.3, 2);
    return DAY();
  } };
}
// 2 so crews grabbed spare track links and welded them on: a GI swings a hammer; links pop onto the glacis one by one with sparks
function s_weld({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(2); const f = w.front; const p = gi2(w.scene, f.x + 0.6, -1.2, 0.5, 'real_teen');
  const n = w.L.children.length; const sp = sparkBurst(w.scene, f.clone(), V(1, 0.5, 0), { n: 40, len: 0.8 }); const per = (d - 0.3) / Math.max(1, n);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 0.8 + ((t * 1.2) % 0.8), speed: 0 }); face(p, t, { brow: 0.5, jaw: 0.1 }, 3);
    let last = null; w.L.children.forEach(l => { const i = l.userData.i ?? 0; const a = t - 0.1 - i * per; l.visible = a > 0; l.scale.setScalar(a > 0 ? backOut(range(a, 0, 0.18)) : 0.001); if (a > 0 && a < 0.25) last = l; });
    if (last) { sp.set(range(t - 0.1, 0, per) * 0.4); } else sp.set(-1);
    if (t < d * 0.5) { const k = easeOut(range(t, 0, d * 0.5)); place(c, [f.x + lerp(2.6, 2.3, k), lerp(1.7, 1.6, k), lerp(-2.6, -2.3, k)], [f.x + 0.3, 1.2, -0.5]); } else { const k = easeOut(range(t, d * 0.5, d)); place(c, [f.x + lerp(1.3, 1.1, k), lerp(1.9, 1.8, k), lerp(0.9, 0.7, k)], [f.x - 0.1, 1.3, 0]); } addShake(c, t, 1.2, 3);
    return DAY();
  } };
}
// 3 more steel, more chances to live: the GI stands back proud; camera pulls out over the covered front
function s_more({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(3); const f = w.front; const p = gi2(w.scene, f.x + 1.4, 1.3, Math.PI / 2 + 0.6, 'real_dad');
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, null, { yaw: 0.2 + 0.1 * Math.sin(t * 2) }); face(p, t, { smile: 0.4, brow: 0.2 }, 4);
    if (t < d * 0.5) { const k = easeOut(range(t, 0, d * 0.5)); place(c, [f.x + lerp(2.4, 3.2, k), lerp(1.4, 1.7, k), lerp(2.6, 3.2, k)], [f.x - 0.2, 1.2, 0.4]); } else { const k = easeOut(range(t, d * 0.5, d)); place(c, [f.x + lerp(5.5, 6.5, k), lerp(2.6, 3.0, k), lerp(-3.5, -4.2, k)], [f.x - 1.5, 1.2, 0]); } addShake(c, t, 1.2, 4);
    return DAY({ gfx: t > 0.4 ? BIG(H, 'MORE STEEL', t - 0.4) : '' });
  } };
}
// 4 but track steel was soft: X-ray cutaway; a jet goes straight through the link AND the plate
function s_soft({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4); const f = w.front; const LL = w.L; w.T.remove(LL); xray(w.T, 0x5ab8ff, 0.16, 0.04); w.T.add(LL); const om = new THREE.MeshStandardMaterial({ color: 0xc87a3a, emissive: 0x5a2a08, metalness: 0.4, roughness: 0.5 }); LL.traverse(o => { if (o.isMesh) o.material = om; });
  
  const jet = jetFX(w.scene); const sp = sparkBurst(w.scene, f.clone().add(V(-0.3, 0, 0)), V(-1, 0, 0), { n: 50, len: 1.2 }); const tJ = 0.6; const gl = glowRing(0xffb060); gl.scale.setScalar(0.9); w.scene.add(gl);
  return { scene: w.scene, camera: c, update(t) {
    const u = range(t, tJ, tJ + 0.35); jet.visible = t > tJ; jet.scale.y = Math.max(0.01, u * 2.4); jet.position.copy(f).add(V(1.2 - u * 1.2 - u * 0.0, 0, 0)).add(V(-jet.scale.y / 2 + 1.2, 0, 0).multiplyScalar(0)); jet.position.x = f.x + 1.2 - jet.scale.y / 2;
    gl.position.copy(f); gl.material.opacity = t > tJ + 0.2 ? 0.6 + 0.3 * Math.sin(t * 15) : 0; sp.set(t > tJ + 0.3 ? t - tJ - 0.3 : -1);
    const k = easeOut(range(t, 0, d)); if (t < 1.35) place(c, [f.x + lerp(1.6, 1.3, k), lerp(1.7, 1.6, k), lerp(2.8, 2.4, k)], [f.x - 0.4, 1.2, 0]); else place(c, [f.x - lerp(0.6, 0.8, k), 2.3, -2.6], [f.x - 0.2, 1.2, 0]); addShake(c, t, t > tJ && t < tJ + 0.4 ? 7 : 1.2, 5);
    return DAY({ gfx: t > tJ + 0.4 ? BIG(H, 'STRAIGHT<br>THROUGH', t - tJ - 0.4) : '' });
  } };
}
// 5 extra weight wore the tank out: side view, the hull sinks on its springs, wheels strain, dust
function s_heavy({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(5), CU = d * 0.5; const f = w.front;
  const kg = []; for (let i = 0; i < 3; i++) { const l = LINK.clone(true); l.scale.setScalar(2.2); w.scene.add(l); kg.push(l); }
  return { scene: w.scene, camera: c, update(t) {
    const sag = easeOut(range(t, 0.2, 0.9)) * 0.08; w.T.position.y = -sag + 0.01 * Math.sin(t * 20) * (t > 0.2 && t < 0.9 ? 1 : 0); w.T.rotation.z = -sag * 0.5;
    kg.forEach(l => { l.visible = false; });
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [lerp(1.0, 0.6, k), 1.6, lerp(12.5, 11.5, k)], [0.4, 1.0, 0]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [f.x - 1.4 + k * 0.2, 0.9, 6.0], [f.x - 2.0, 0.7, 1.2]); }
    addShake(c, t, t > 0.3 && t < 0.9 ? 4 : 1.2, 6);
    return DAY({ gfx: t > 0.5 && t < CU ? BIG(H, 'TOO HEAVY', t - 0.5) : '' });
  } };
}
// 6 crews kept welding it on anyway: three link-covered Shermans in a row, sparks on the nearest
function s_anyway({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(6); for (const [x, z] of [[-3, -6], [-6, 6]]) { const T2 = w.T.clone(true); T2.position.set(x, 0, z); w.scene.add(T2); }
  const f = w.front; const sp = sparkBurst(w.scene, f.clone(), V(1, 0.5, 0.3), { n: 40, len: 0.8 }); const p = gi2(w.scene, f.x + 1.0, 1.1, -Math.PI / 2 - 0.5, 'real_teen');
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'mt_strike', { from: 0.8 + ((t * 1.2) % 0.8), speed: 0 }); face(p, t, { brow: 0.5 }, 5); sp.set((t * 1.5) % 1 * 0.5);
    const k = easeOut(range(t, 0, d)); place(c, [f.x + lerp(5.5, 6.5, k), lerp(2.2, 2.6, k), lerp(5.5, 7.0, k)], [f.x - 3, 1.2, 0]); addShake(c, t, 1.3, 6);
    return DAY();
  } };
}
// 7 loop: back to the sweep
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 40 : 46); const d = D(7); const f = w.front;
  return { scene: w.scene, camera: c, update(t) {
    const k = range(t, 0, d) * 0.25; place(c, [f.x + lerp(2.6, 3.4, k), lerp(1.0, 1.7, k), lerp(-4.5, 3.5, k)], [f.x - 0.3, 1.2, lerp(-0.6, 0.6, k)]); addShake(c, t, 4, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_faust, s_weld, s_more, s_soft, s_heavy, s_anyway, s_loop];
const CUTS = [[1.5], [1.15], [D(2) * 0.5], [D(3) * 0.5], [1.35], [D(5) * 0.5], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
