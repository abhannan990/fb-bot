// "Why Marines Covered Their Shermans in Wood and Nails" - Military Short 13 (20 Dec 2026), danger vs tank, US Marines.
// Tank Encyclopedia (improvised armour on PTO Shermans): magnetic/lunge mines and satchel charges carried by infantry; wooden planks ~5 cm
// off the hull, concrete poured behind; nails welded point-up on decks and hatches; wire cages; Iwo Jima 1945 (4th Tank Bn 'Beelzebub').
// Sherman model 'sherman2' (barking_dogo CC-BY). Marine = real MakeHuman person on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { fb_creep: K('fb_creep'), st_peek: K('st_peek'), fb_point: K('fb_point') });
await preload(['sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.9, B(2) - 0.05, 'MAGNETIC MINE', 50],
  [B(3) + 0.2, B(4) - 0.05, '5 CM OF CONCRETE', 46],
  [B(4) + 0.3, B(5) - 0.05, 'NAILS, POINT UP', 48],
  [B(6) + 0.2, B(7) - 0.05, 'IWO JIMA, 1945', 50],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WOOD ON<br>A TANK?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.13}px;text-align:center;font:900 96px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
// ---------- the GI ----------
function gi(scene, who = 'real_teen') {
  const p = makeReal({ who, height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#6e7048'; x.fillRect(0, 0, cv.width, cv.height);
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



function hideStrap(p) { if (p.helm) { p.helm.strapC.visible = p.helm.hL.visible = p.helm.hR.visible = false; if (p.helm.buckle) p.helm.buckle.visible = false; } }
function marine(scene, x, z, who = 'real_teen') { const p = gi(scene, who); p.root.position.set(x, 0, z); p.root.traverse(o => { if (o.isMesh && o.userData.hair) o.visible = false; }); return p; }

// ---------- Iwo Jima: black volcanic sand, Mount Suribachi, a Marine Sherman boxed in wood with nails on top ----------
function woodTex() { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 64; const g = cv.getContext('2d'); g.fillStyle = '#8a6a44'; g.fillRect(0, 0, 512, 64);
  let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 18; i++) { g.strokeStyle = `rgba(${70 + r() * 30},${48 + r() * 20},${26 + r() * 12},${0.15 + r() * 0.2})`; g.lineWidth = 3 + r() * 5; g.beginPath(); const y = r() * 64; g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + i) * 3); g.stroke(); }
  g.fillStyle = 'rgba(30,20,10,.55)'; g.fillRect(0, 0, 512, 2); g.fillRect(0, 62, 512, 2); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function island(makeStage, { planks = 1, nails: withNails = 1 } = {}) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-4, 9, 5], sun: 2.1 });
  setSky(scene, 0x6a90bd, 0xa8c0d8, 0xd8dcd6, 0x4a4640);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xeef0ea); h.groundColor.set(0x3a3228); h.intensity = 1.3; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#3e3830', '#1e1a16', { rep: 30, seed: 4 }); scene.fog = new THREE.Fog(0xc8ccc8, 35, 150);
  const sm = new THREE.MeshStandardMaterial({ color: 0x5a554c, roughness: 1, flatShading: true });
  const sur = new THREE.Mesh(new THREE.ConeGeometry(34, 26, 18, 4, true), sm); sur.position.set(-60, 12, -70); sur.geometry.attributes.position.array.forEach((v, i, a) => { if (i % 3 === 1 && v > -12) a[i] += Math.sin(i) * 1.2; }); scene.add(sur);
  let s = 13; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const rk = new THREE.MeshStandardMaterial({ color: 0x3a3632, roughness: 1, flatShading: true }); const tm = new THREE.MeshStandardMaterial({ color: 0x4a3a2c, roughness: 1 });
  for (let i = 0; i < 40; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.3 + rn() * 0.8, 0), rk); r.position.set(-30 + rn() * 60, 0.1, (rn() > 0.5 ? 1 : -1) * (6 + rn() * 18)); r.scale.y = 0.5; r.castShadow = true; scene.add(r); }
  for (let i = 0; i < 10; i++) { const h = 1.5 + rn() * 3; const st = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.14, h, 6), tm); st.position.set(-25 + i * 6 + rn() * 3, h / 2, (i % 2 ? -1 : 1) * (12 + rn() * 10)); st.rotation.z = (rn() - 0.5) * 0.4; st.castShadow = true; scene.add(st); }
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  const P = new THREE.Group(); T.add(P); const wm = new THREE.MeshStandardMaterial({ map: woodTex(), roughness: 0.9 }); const planksL = [];
  const x0 = tb.min.x + 0.55, x1 = tb.max.x - 0.9, zs = tb.max.z + 0.05;
  for (const sg of [-1, 1]) for (let r = 0; r < 7; r++) { const y = 0.42 + r * 0.19; const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.17, 0.045), wm); m.position.set((x0 + x1) / 2, y, sg * (zs - (r > 3 ? 0.02 : 0))); m.castShadow = true; m.userData.row = r; m.userData.side = sg; P.add(m); planksL.push(m); }
  const bm = new THREE.MeshStandardMaterial({ color: 0x3a3a36, metalness: 0.6, roughness: 0.5 });
  for (const sg of [-1, 1]) for (let k = 0; k < 6; k++) for (let r = 0; r < 7; r += 3) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.02, 8), bm); b.rotation.x = Math.PI / 2; b.position.set(x0 + 0.2 + k * (x1 - x0 - 0.4) / 5, 0.42 + r * 0.19, sg * (zs + 0.03)); P.add(b); planksL.push(b); }
  P.visible = !!planks;
  const conc = new THREE.Group(); T.add(conc); const cm = new THREE.MeshStandardMaterial({ color: 0x8e8c86, roughness: 1, map: noiseTex('#9a9892', '#6e6c66', { seed: 5, size: 256, blobs: 600, rep: 2 }) });
  for (const sg of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0 - 0.1, 1.25, 0.1), cm); c.position.set((x0 + x1) / 2, 0.42 + 0.58, sg * (zs - 0.08)); conc.add(c); } conc.visible = false;
  // nails welded point-up on the deck: ray-cast a grid onto the hull roof (turret excluded by height)
  const hull = []; T.traverse(o => { if (o.isMesh) hull.push(o); }); const rc = new THREE.Raycaster(); const nailPts = [];
  for (let x = tb.min.x + 0.25; x < tb.max.x - 0.2; x += 0.085) for (let z = -1.0; z <= 1.0; z += 0.085) { rc.set(V(x, 5, z), V(0, -1, 0)); const h = rc.intersectObjects(hull, false)[0]; if (h && h.point.y > 1.2 && h.point.y < 2.0) nailPts.push(h.point.clone()); }
  const ng = new THREE.ConeGeometry(0.007, 0.07, 5); ng.translate(0, 0.035, 0); const nm = new THREE.MeshStandardMaterial({ color: 0xb8b8b4, metalness: 0.9, roughness: 0.3 });
  const nails = new THREE.InstancedMesh(ng, nm, nailPts.length); const M4 = new THREE.Matrix4(); nails.userData.pts = nailPts; nails.userData.noClip = true;
  nails.userData.set = k => { nailPts.forEach((p, i) => { const g = clamp(k * 1.6 - (i % 37) / 37 * 0.6); M4.makeScale(1, Math.max(0.001, g), 1).setPosition(p); nails.setMatrixAt(i, M4); }); nails.instanceMatrix.needsUpdate = true; };
  nails.userData.set(withNails ? 1 : 0); scene.add(nails); nails.visible = !!withNails;
  const side = x => { rc.set(V(x, 1.45, 4), V(0, 0, -1)); const h = rc.intersectObjects(hull, false)[0]; return h ? h.point.clone() : V(x, 1.45, tb.max.z); };
  return { scene, T, tb, P, planksL, conc, nails, x0, x1, zs, side };
}
function magMine() { const g = new THREE.Group(); const km = new THREE.MeshStandardMaterial({ color: 0x8a7a4e, roughness: 0.9 }); const d = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.07, 20), km); d.rotation.x = Math.PI / 2; g.add(d);
  const mm = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.7, roughness: 0.4 }); for (let i = 0; i < 4; i++) { const a = i / 4 * Math.PI * 2 + 0.78; const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.03), mm); m.position.set(Math.cos(a) * 0.1, Math.sin(a) * 0.1, -0.04); g.add(m); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }
function satchel() { const g = new THREE.Group(); const km = new THREE.MeshStandardMaterial({ color: 0x7a6e48, roughness: 1 }); const b = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.14, 0.18), km); g.add(b);
  const st = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.012, 6, 16, Math.PI), km); st.position.y = 0.07; g.add(st); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }
const glowRing = (col = 0xff4a3a) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 })); s.scale.setScalar(0.5); return s; };

// 0 hook: sweep past a Sherman boxed in wooden planks with nails bristling on top; a Marine crouches beside it
function s_hook({ makeStage, W, H }) {
  const w = island(makeStage); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.5; const p = marine(w.scene, w.tb.max.x - 1.6, w.zs + 1.1, 'real_teen'); p.root.rotation.y = Math.PI; hideStrap(p);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'st_peek', { from: 0.6 + t * 0.3, speed: 0, yaw: 0.3 }); face(p, t, { brow: 0.6, worry: 0.5 }, 1);
    if (t < CU) { const k = range(t, 0, CU); place(c, [lerp(w.tb.max.x + 3.5, w.tb.min.x + 1.0, k), lerp(1.0, 1.6, k), lerp(5.6, 4.4, k)], [lerp(w.tb.max.x - 0.5, w.tb.min.x + 2.2, k), 1.2, 0]); addShake(c, t, 4, 1); }
    else { const k = easeOut(range(t, CU, d)); place(c, [lerp(w.tb.min.x - 0.6, w.tb.min.x - 0.2, k), lerp(3.6, 3.3, k), lerp(2.6, 2.2, k)], [w.tb.min.x + 1.4, 1.5, 0]); addShake(c, t, 1.5, 1); }
    return DAY({ gfx: t < CU ? HOOK(W, H, t) : '' });
  } };
}
// 1 Japanese soldiers ran at Shermans with magnetic mines: a bare (no wood) Sherman; a magnetic mine flies in from low and SNAPS onto the side
function s_mine({ makeStage, W, H }) {
  const w = island(makeStage, { planks: 0, nails: 0 }); const c = cam(W > H ? 40 : 46); const d = D(1), CU = 1.0; const m = magMine(); w.scene.add(m); const gl = glowRing(); m.add(gl);
  const hit = w.side(w.tb.min.x + 2.2); const A = V(hit.x - 2.5, 0.6, hit.z + 3.5);
  return { scene: w.scene, camera: c, update(t) {
    const k = easeIn(range(t, 0.15, 0.85)); m.position.copy(A).lerp(hit, k); m.position.y += Math.sin(k * Math.PI) * 0.6; m.rotation.set(0, 0, t < 0.85 ? t * 8 : 0); if (t > 0.85) { m.position.copy(hit).add(V(0, 0, 0.045)); m.rotation.set(0, 0, 0); }
    gl.material.opacity = t > 0.85 ? 0.5 + 0.4 * Math.sin(t * 14) : 0.3;
    if (t < CU) { const kk = easeOut(range(t, 0, CU)); place(c, [hit.x + lerp(3.5, 3.0, kk), lerp(1.4, 1.3, kk), hit.z + lerp(5.5, 4.8, kk)], [hit.x - 0.5, 1.1, hit.z]); }
    else { const kk = easeOut(range(t, CU, d)); place(c, [hit.x + lerp(0.6, 0.5, kk), hit.y + 0.15, hit.z + lerp(1.2, 1.0, kk)], [hit.x, hit.y, hit.z]); }
    addShake(c, t, t > 0.85 && t < 1.2 ? 7 : 1.5, 2);
    return DAY();
  } };
}
// 2 a magnet will not stick to wood: the same mine hits a plank and drops into the sand
function s_wood({ makeStage, W, H }) {
  const w = island(makeStage, { nails: 0 }); const c = cam(W > H ? 40 : 46); const d = D(2); const m = magMine(); w.scene.add(m); const gl = glowRing(0xffd84a); m.add(gl);
  const hit = V(w.tb.min.x + 2.2, 1.15, w.zs + 0.08); const A = V(hit.x - 1.6, 0.8, hit.z + 2.4);
  return { scene: w.scene, camera: c, update(t) {
    if (t < 0.7) { const k = easeIn(range(t, 0.05, 0.7)); m.position.copy(A).lerp(hit, k); m.position.y += Math.sin(k * Math.PI) * 0.4; m.rotation.set(0, 0, t * 8); }
    else { const u = t - 0.7; m.position.set(hit.x + u * 0.25, Math.max(0.06, hit.y + 0.4 * u - 4.9 * u * u), hit.z + 0.08 + u * 0.35); m.rotation.set(-Math.min(1.4, u * 3), 0, 0.5); }
    place(c, [hit.x + 1.6, 1.1, hit.z + 2.2], [hit.x - 0.1, 0.8, hit.z]); addShake(c, t, t > 0.7 && t < 1.0 ? 5 : 1.2, 3);
    return DAY({ gfx: t > 0.75 ? BIG(H, 'NO GRIP!', t - 0.75, '#ffd84a') : '' });
  } };
}
// 3 planks bolted to the sides, concrete poured behind: planks pop on row by row, then a cutaway shows the grey concrete layer
function s_build({ makeStage, W, H }) {
  const w = island(makeStage, { nails: 0 }); const c = cam(W > H ? 40 : 46); const d = D(3), CU = d * 0.48;
  return { scene: w.scene, camera: c, update(t) {
    w.planksL.forEach((m, i) => { const r = m.userData.row ?? 3; const g = easeOut(range(t, 0.05 + r * 0.12, 0.3 + r * 0.12)); m.scale.setScalar(Math.max(0.001, g)); });
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [w.tb.max.x + lerp(3.6, 3.0, k), lerp(1.8, 1.6, k), w.zs + lerp(4.4, 3.8, k)], [(w.x0 + w.x1) / 2, 1.0, w.zs]); w.conc.visible = false; }
    else { w.conc.visible = true; const cx = (w.x0 + w.x1) / 2; const peel = easeOut(range(t, CU, CU + 0.5)); w.P.children.forEach(m => { if (m.userData.side === 1) { const cut = m.position.x > cx - 0.4 && (m.userData.row ?? 9) >= 3; m.visible = true; if (cut) { m.position.z = w.zs + peel * 0.9; m.rotation.x = peel * 0.5; m.visible = peel < 0.98; } } });
      const k = easeOut(range(t, CU, d)); place(c, [cx + lerp(3.2, 2.8, k), lerp(1.9, 1.8, k), w.zs + lerp(3.6, 3.2, k)], [cx + 0.1, 1.0, w.zs - 0.1]); }
    addShake(c, t, 1.2, 4);
    return DAY();
  } };
}
// 4 on top, hundreds of nails welded point up: nails grow out of the deck; low glancing close-up
function s_nails({ makeStage, W, H }) {
  const w = island(makeStage); const c = cam(W > H ? 40 : 46); const d = D(4), CU = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    w.nails.userData.set(easeOut(range(t, 0.1, 1.3)));
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [w.tb.min.x - lerp(2.0, 1.5, k), lerp(4.2, 3.8, k), lerp(2.8, 2.4, k)], [w.tb.min.x + 1.2, 1.5, 0]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [w.tb.min.x + lerp(0.0, 0.2, k), 2.35, lerp(1.4, 1.2, k)], [w.tb.min.x + 1.1, 1.65, 0.2]); }
    addShake(c, t, 1.2, 5);
    return DAY();
  } };
}
// 5 a bomb on the roof just rolled away: a satchel lands on the nails, tips and rolls off the side, bursts in the sand
function s_roll({ makeStage, W, H }) {
  const w = island(makeStage); const c = cam(W > H ? 40 : 46); const d = D(5); const sb = satchel(); sb.scale.setScalar(1.7); w.scene.add(sb); const gl = glowRing(0xff6a3a); sb.add(gl);
  const top = V(w.tb.min.x + 1.3, 1.75, 0.3), edge = V(w.tb.min.x + 1.3, 1.6, w.zs + 0.1), ground_ = V(w.tb.min.x + 1.3, 0.08, w.zs + 1.4); const A = V(top.x - 0.8, 2.9, top.z - 1.0);
  const bm = boom(w.scene, ground_.clone().add(V(0, 0, 0.4)), 0.9, 6); const tB = d * 0.72;
  return { scene: w.scene, camera: c, update(t) {
    if (t < 0.45) { const k = range(t, 0, 0.45); sb.position.copy(A).lerp(top, k); sb.position.y += Math.sin(k * Math.PI) * 0.8; sb.rotation.set(t * 6, t * 3, 0); }
    else if (t < 1.0) { const k = easeIn(range(t, 0.45, 1.0)); sb.position.copy(top).lerp(edge, k); sb.position.y += 0.05 * Math.abs(Math.sin(k * 12)); sb.rotation.set(k * 4, 0, k * 2); }
    else { const u = t - 1.0; sb.position.set(edge.x, Math.max(0.08, edge.y - 4.9 * u * u), edge.z + u * 1.4); sb.rotation.set(4 + u * 6, 0, 2); }
    sb.visible = t < tB + 0.05; bm.set(t > tB ? t - tB : -1);
    const sp = t < 0.45 ? top : t < tB ? sb.position : ground_; place(c, [top.x - 2.4, 3.3, top.z + 4.4], [lerp(top.x, sp.x, 0.5), lerp(1.5, sp.y, 0.5), lerp(top.z + 0.5, sp.z, 0.5)]); addShake(c, t, t > tB && t < tB + 0.4 ? 9 : 1.4, 6);
    return DAY();
  } };
}
// 6 on Iwo Jima the tanks looked like wooden boxes: wide, Suribachi behind, three boxed Shermans; a Marine creeps alongside
function s_iwo({ makeStage, W, H }) {
  const w = island(makeStage); const c = cam(W > H ? 40 : 46); const d = D(6), CU = d * 0.5; const more = [];
  for (const [x, z] of [[-9, -6], [-17, 4]]) { const T2 = w.T.clone(true); T2.position.set(x, 0, z); T2.rotation.y = 0.2; w.scene.add(T2); more.push(T2); }
  const p = marine(w.scene, w.tb.max.x + 0.5, w.zs + 1.4, 'real_dad'); p.root.rotation.y = -Math.PI / 2; hideStrap(p);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'fb_creep', { from: 0.4 + t * 0.9, speed: 0 }); p.root.position.x = w.tb.max.x + 0.5 - t * 0.9; face(p, t, { brow: 0.7, worry: 0.6 }, 2);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [lerp(12, 11, k), lerp(3.2, 3.0, k), lerp(11, 10, k)], [-12, 2.5, -10]); }
    else { const k = easeOut(range(t, CU, d)); const r = p.root.position; place(c, [r.x - lerp(3.0, 2.6, k), 1.1, r.z + lerp(2.4, 2.1, k)], [r.x + 0.4, 1.0, r.z - 0.6]); }
    addShake(c, t, 1.5, 7);
    return DAY();
  } };
}
// 7 loop: back to the sweep
function s_loop({ makeStage, W, H }) {
  const w = island(makeStage); const c = cam(W > H ? 40 : 46); const d = D(7); const p = marine(w.scene, w.tb.max.x - 1.6, w.zs + 1.1, 'real_teen'); p.root.rotation.y = Math.PI; hideStrap(p);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, 'st_peek', { from: 0.6, speed: 0, yaw: 0.3 }); face(p, t, { brow: 0.6, worry: 0.5 }, 1); const k = range(t, 0, d) * 0.15;
    place(c, [lerp(w.tb.max.x + 3.5, w.tb.min.x + 1.0, k), lerp(1.0, 1.6, k), lerp(5.6, 4.4, k)], [lerp(w.tb.max.x - 0.5, w.tb.min.x + 2.2, k), 1.2, 0]); addShake(c, t, 4, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_mine, s_wood, s_build, s_nails, s_roll, s_iwo, s_loop];
const CUTS = [[1.5], [1.0], [], [D(3) * 0.48], [D(4) * 0.5], [], [D(6) * 0.5], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
