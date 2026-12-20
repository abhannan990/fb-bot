// "Why Marines Had a Phone on the Back of Their Tanks" - Military Short (20 Dec 2026), US crews first (53 % US viewers).
// Tank phone (Wikipedia): M4 Shermans at Bougainville 1943 = first US tanks with phones; a field telephone on the rear, often in an
// ammo can, wired to the intercom; buttoned-up crews could barely see, so the infantryman steered the gun (left/right/up/down).
// Sherman model 'sherman2' (barking_dogo CC-BY). Marine = real MakeHuman person on library/Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, smoke, flare, glowTex, boom, sparkBurst, smokeSprite, noiseTex, muzzle } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { fb_sprint: K('fb_sprint'), cv_phone: K('cv_phone'), st_peek: K('st_peek'), fb_point: K('fb_point'), ht_flinch: K('ht_flinch'), fb_creep: K('fb_creep') });
await preload(['sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'CREW BUTTONED UP', 46],
  [B(2) + 0.4, B(3) - 0.05, 'BOUGAINVILLE, 1943', 44],
  [B(3) + 0.3, B(4) - 0.05, 'WIRED TO THE INTERCOM', 40],
  [B(4) + 0.2, B(5) - 0.05, 'STRAIGHT TO THE COMMANDER', 36],
  [B(6) + 0.2, B(7) - 0.05, "THE TANK'S EYES", 50],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'A PHONE<br>ON A TANK?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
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



// ---------- jungle island, the Sherman (faces +x) with a split turret, the phone can on the rear ----------
function palm(rn) { const g = new THREE.Group(); const tm = new THREE.MeshStandardMaterial({ color: 0x6a5a44, roughness: 0.95 }); const h = 5 + rn() * 3, lean = (rn() - 0.5) * 0.8;
  const pts = []; for (let i = 0; i <= 8; i++) { const k = i / 8; pts.push(V(lean * k * k * 2, h * k, 0)); }
  const tr = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.14, 8), tm); g.add(tr);
  const fm = new THREE.MeshStandardMaterial({ color: 0x3e6a2a, roughness: 0.85, side: THREE.DoubleSide });
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; const f = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.55, 6, 1), fm); const P = f.geometry.attributes.position;
    for (let v = 0; v < P.count; v++) { const x = P.getX(v) + 1.3; P.setX(v, x); P.setY(v, -0.12 * x * x + P.getY(v) * 0.2); P.setZ(v, P.getY(v) > 0 ? 0 : 0); } P.needsUpdate = true; f.geometry.computeVertexNormals();
    f.position.set(lean * 2, h, 0); f.rotation.set(0.4, a, 0); f.rotateX(-0.2); g.add(f); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
function jungle(makeStage) {
  const scene = makeStage({ shadowSize: 16, sunDir: [-4, 9, -6], sun: 2.0 });
  setSky(scene, 0x5f8fc4, 0x9ec0dc, 0xdfe6dc, 0x6a6448);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe6efe0); h.groundColor.set(0x5a5236); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#8a7a56', '#5a4a30', { rep: 30, seed: 7 }); scene.fog = new THREE.Fog(0xc8d0c0, 28, 110);
  const T = model('sherman2'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  // turret = every mesh whose centre sits above 2.0 m -> one pivot at the turret ring
  const top = []; T.traverse(o => { if (o.isMesh) { const c = new THREE.Box3().setFromObject(o).getCenter(V()); if (c.y > 2.0) top.push(o); } });
  const tx = top.length ? top.map(o => new THREE.Box3().setFromObject(o).getCenter(V())).filter(c => c.y < 2.6).reduce((a, c, i, A) => a.add(c.clone().multiplyScalar(1 / A.length)), V(0, 0, 0)) : V(0, 2, 0);
    const big = top.map(o => new THREE.Box3().setFromObject(o)).filter(b => b.max.y - b.min.y < 1.2).sort((a, b) => { const v = x => (x.max.x - x.min.x) * (x.max.z - x.min.z); return v(b) - v(a); })[0]; const t225 = top.find(o => o.name === 'Object_225'); const pc = t225 ? new THREE.Box3().setFromObject(t225).getCenter(V()).add(V(-0.08, 0, 0)) : big ? big.getCenter(V()) : V(tx.x, 2, 0);
    const tur = new THREE.Group(); tur.position.set(pc.x, 2.0, pc.z); T.add(tur); T.updateMatrixWorld(true); top.forEach(o => tur.attach(o));
  let s = 11; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const bm = new THREE.MeshStandardMaterial({ color: 0x2e5a22, roughness: 1 });
  for (let i = 0; i < 34; i++) { const p = palm(rn); const side = i % 2; p.position.set(-26 + i * 1.6 + rn(), 0, side ? -14 - rn() * 8 : 12 + rn() * 8); p.rotation.y = rn() * 6; scene.add(p); }
  for (let i = 0; i < 50; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.0 + rn() * 1.2, 1), bm); const side = i % 2; b.position.set(-30 + i * 1.3, 0.5 + rn() * 0.5, side ? -11 - rn() * 6 : 10 + rn() * 6); b.scale.y = 0.7 + rn() * 0.4; b.castShadow = true; scene.add(b); }
  // phone can: olive ammo box on the rear plate, handset clipped on it, wire up to the turret
  const can = new THREE.Group(); const om = new THREE.MeshStandardMaterial({ color: 0x55603a, roughness: 0.7, metalness: 0.4 });
  const bx = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.2, 0.3), om); can.add(bx); const lid = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.03, 0.31), om); lid.position.y = 0.11; can.add(lid);
  const glowM = new THREE.MeshBasicMaterial({ color: 0xffd24a, transparent: true, opacity: 0, toneMapped: false }); const ring = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.24, 0.34), glowM); ring.material.wireframe = true; can.add(ring);
  can.position.set(tb.min.x - 0.06, 1.05, -0.45); scene.add(can);
  const hs = handset(); hs.position.set(tb.min.x - 0.16, 1.05, -0.45); hs.rotation.z = Math.PI / 2; scene.add(hs);
  return { scene, T, tb, tur, can, glowM, hs };
}
function handset() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x1e1e1a, roughness: 0.5 });
  const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.018, 0.13, 4, 10), m); g.add(h);
  [-1, 1].forEach(sg => { const e = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.024, 0.035, 14), m); e.position.y = sg * 0.085; e.rotation.z = Math.PI / 2; e.position.x = 0.015; g.add(e); });
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); return g; }
// coiled cord from the can to the handset (straight tube with a sag)
function cord(scene) { const m = new THREE.MeshStandardMaterial({ color: 0x141414, roughness: 0.6 }); let mesh = null;
  return { set(a, b) { if (mesh) { scene.remove(mesh); mesh.geometry.dispose(); } const mid = a.clone().lerp(b, 0.5); mid.y -= 0.25; mesh = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, mid, b), 20, 0.006, 6), m); mesh.userData.noClip = true; scene.add(mesh); } }; }
// Japanese log bunker in the jungle: log walls + dark firing slit; boom when hit
function bunker(scene, x, z) { const g = new THREE.Group(); const lm = new THREE.MeshStandardMaterial({ color: 0x5a4632, roughness: 0.95 });
  for (let i = 0; i < 4; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 3.0, 10), lm); l.rotation.x = Math.PI / 2; l.position.set(0, 0.16 + i * 0.3, 0); if (i !== 2) g.add(l); }
  const slit = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.18, 1.6), new THREE.MeshBasicMaterial({ color: 0x080806 })); slit.position.set(0.12, 0.75, 0); g.add(slit);
  const rf = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x7a6a48, roughness: 1 })); rf.scale.set(1.5, 1.1, 2.2); rf.position.set(-0.9, 0.9, 0); g.add(rf);
  const ln = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 3.2, 10), lm); ln.rotation.x = Math.PI / 2; ln.position.set(0.05, 1.08, 0); g.add(ln);
  g.position.set(x, 0, z); g.rotation.y = Math.PI; g.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(g); return g; }
function marine(scene, x, z, who = 'real_teen') { const p = gi(scene, who); p.root.position.set(x, 0, z); p.root.traverse(o => { if (o.isMesh && o.userData.hair) o.visible = false; }); return p; }
// the Marine at the phone: standing at the rear-left corner, handset in his right hand at the ear (strap hidden: hand by the face)
function onPhone(w, p, t, seed = 1) { act(p, t, 'cv_phone', { from: 1.2 + (t % 2.0) * 0.3, speed: 0, roll: 0.2 }); face(p, t, { brow: 0.6, worry: 0.4, jaw: 0.25 + 0.15 * Math.sin(t * 9) }, seed);
  // the hand pressing the earpiece tips the helmet up on that side (the rim would sit in the hand otherwise)
  if (!p._helm) p.root.traverse(o => { if (!p._helm && o.isMesh && o.geometry && o.geometry.type === 'LatheGeometry') p._helm = o.parent; });
  if (p._helm) { if (p._helm.userData.r0 === undefined) p._helm.userData.r0 = p._helm.rotation.z; p._helm.rotation.z = p._helm.userData.r0 + (0.16); }
  p.root.updateMatrixWorld(true); const a = p.j.rWr.getWorldPosition(V()), b = p.j.lWr.getWorldPosition(V()); const hp = a.y > b.y ? a : b; const hd = p.headPos(); w.hs.position.copy(hp).lerp(hd, 0.25); w.hs.rotation.set(0, p.root.rotation.y, 0.35); }

// 0 hook: the Marine sprints to the rear of the Sherman under fire (dirt kicks), snatches the handset; cut close as he lifts it
function s_hook({ makeStage, W, H }) {
  const w = jungle(makeStage); const p = marine(w.scene, w.tb.min.x - 2.6, -2.2); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.2; const cd = cord(w.scene); hideStrap(p);
  const kicks = []; for (let i = 0; i < 6; i++) { const s = smokeSprite(0x8a7a56); w.scene.add(s); kicks.push(s); }
  return { scene: w.scene, camera: c, update(t) {
    const run = easeOut(range(t, 0, 1.0)); p.root.position.set(lerp(w.tb.min.x - 2.6, w.tb.min.x - 0.75, run), 0, lerp(-2.2, -0.75, run)); p.root.rotation.y = t < 1.0 ? Math.atan2(1.85, 1.45) : Math.PI / 2;
    if (t < 1.0) { act(p, t, 'fb_sprint', { from: 0.4 + t * 0.9, speed: 0 }); face(p, t, { brow: 0.8, wide: 0.6, worry: 0.8, jaw: 0.35 }, 1); w.hs.position.set(w.tb.min.x - 0.16, 1.05, -0.45); w.hs.rotation.set(0, 0, Math.PI / 2); }
    else { p.root.rotation.y = lerp(Math.PI / 2, Math.PI, easeOut(range(t, 1.0, 1.3))); onPhone(w, p, t - 1.0, 1); }
    cd.set(w.can.position.clone().add(V(-0.08, 0.05, 0)), w.hs.position.clone());
    kicks.forEach((s, i) => { const t0 = 0.1 + i * 0.35, u = t - t0; s.visible = u > 0 && u < 0.7; if (!s.visible) return; s.position.set(w.tb.min.x - 3.5 + i * 0.5, 0.1 + u * 0.8, -3.0 + (i % 2) * 0.8); s.scale.setScalar(0.3 + u * 1.4); s.material.opacity = 0.7 * (1 - u / 0.7); });
    const r = p.root.position; if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [w.tb.min.x - lerp(1.5, 0.6, k), lerp(1.5, 1.4, k), lerp(-8.6, -6.0, k)], [w.tb.min.x - lerp(1.7, 0.2, k), 1.1, -0.6]); }
    else { const k = easeOut(range(t, CU, d)); const h = p.headPos(); place(c, [h.x + lerp(0.35, 0.3, k), h.y + 0.02, h.z - lerp(1.0, 0.85, k)], [h.x - 0.05, h.y - 0.1, h.z]); }
    addShake(c, t, t < 1.0 ? 6 : 2, 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
function hideStrap(p) { if (p.helm) { p.helm.strapC.visible = p.helm.hL.visible = p.helm.hR.visible = false; if (p.helm.buckle) p.helm.buckle.visible = false; } }
// 1 the crew was sealed in and could barely see: periscope view (black mask, two slits) of jungle, then hatches shut from outside
function s_blind({ makeStage, W, H }) {
  const w = jungle(makeStage); const c = cam(W > H ? 30 : 36); const d = D(1), cu = d * 0.55; bunker(w.scene, 21, -1.5).scale.setScalar(1.6); w.scene.fog = new THREE.Fog(0xc8d0c0, 45, 160);
  const mask = t => `<div style="position:absolute;inset:0;background:radial-gradient(ellipse 60% 14% at 50% ${42 + Math.sin(t * 3) * 1.5}%, rgba(0,0,0,0) 70%, rgba(0,0,0,.96) 100%)"></div><div style="position:absolute;left:0;right:0;top:${H * 0.415}px;height:2px;background:rgba(120,255,140,.35)"></div>`;
  return { scene: w.scene, camera: c, update(t) {
    if (t < cu) { const a = lerp(-0.25, 0.2, easeInOut(range(t, 0, cu))); place(c, [w.tb.max.x + 0.4, 1.75, -0.4], [w.tb.max.x + 12, 1.0, -0.4 + Math.sin(a) * 6]); addShake(c, t, 2.5, 2); return DAY({ gfx: mask(t), exposure: 0.9 }); }
    const k = easeOut(range(t, cu, d)); place(c, [w.tb.max.x + lerp(4.5, 4.0, k), lerp(3.4, 3.2, k), lerp(-3.6, -3.2, k)], [0, 2.2, 0]); addShake(c, t, 1, 2);
    return DAY();
  } };
}
// 2 from 1943 Marines bolted a field phone to the back: orbit to the rear, the can glows
function s_can({ makeStage, W, H }) {
  const w = jungle(makeStage); const c = cam(W > H ? 38 : 44); const d = D(2), cu = d * 0.34; const cp = w.can.position; const cd = cord(w.scene); cd.set(cp.clone().add(V(-0.08, 0.05, 0)), w.hs.position.clone());
  return { scene: w.scene, camera: c, update(t) {
    w.glowM.opacity = 0.5 + 0.5 * Math.sin(t * 8);
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); const a = lerp(-2.2, -2.9, k); place(c, [Math.cos(a) * 7.5, lerp(2.6, 1.8, k), Math.sin(a) * 7.5], [w.tb.min.x + 1.2, 1.1, -0.2]); }
    else if (t < d * 0.68) { const k = easeOut(range(t, cu, d * 0.68)); place(c, [cp.x - lerp(1.3, 1.0, k), cp.y + 0.25, cp.z - lerp(1.1, 0.85, k)], [cp.x, cp.y - 0.02, cp.z]); }
    else { const k = easeOut(range(t, d * 0.68, d)); place(c, [cp.x - lerp(1.6, 1.3, k), lerp(0.7, 0.8, k), cp.z + lerp(1.9, 1.6, k)], [cp.x + 0.1, cp.y, cp.z]); }
    addShake(c, t, 1, 3);
    return DAY();
  } };
}
// 3 inside an ammo can, wired to the intercom: X-ray Sherman, a glowing wire runs from the can to the commander's headset spot
function s_wire({ makeStage, W, H }) {
  const w = jungle(makeStage); xray(w.T, 0x5ab8ff, 0.14, 0.035); const c = cam(W > H ? 38 : 44); const d = D(3), cu = d * 0.5; const cp = w.can.position, tp = w.tur.getWorldPosition(V());
  const path = new THREE.CatmullRomCurve3([cp.clone().add(V(0.05, 0.1, 0)), V(cp.x + 0.6, 1.5, -0.4), V(tp.x - 0.8, 1.7, -0.2), V(tp.x - 0.2, 2.15, 0.25)]);
  const wm = new THREE.MeshBasicMaterial({ color: 0xffc04a, toneMapped: false }); let tube = null; const head = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), new THREE.MeshBasicMaterial({ color: 0xfff0b0, toneMapped: false })); w.scene.add(head);
  const pulse = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffc04a, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); w.scene.add(pulse);
  return { scene: w.scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.1, d * 0.7)); if (tube) { w.scene.remove(tube); tube.geometry.dispose(); }
    if (k > 0.01) { const pts = path.getPoints(60).slice(0, Math.max(2, Math.round(61 * k))); tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.018, 6), wm); w.scene.add(tube); }
    head.position.copy(path.getPoint(k)); pulse.position.copy(head.position); pulse.scale.setScalar(0.5 + 0.2 * Math.sin(t * 20)); head.visible = pulse.visible = k > 0.01;
    if (t < cu) { const kk = easeOut(range(t, 0, cu)); place(c, [cp.x - lerp(2.2, 1.8, kk), lerp(2.2, 2.0, kk), cp.z - lerp(3.0, 2.6, kk)], [cp.x + 0.8, 1.3, -0.3]); }
    else { const kk = easeOut(range(t, cu, d)); place(c, [tp.x - lerp(1.6, 1.3, kk), lerp(3.4, 3.2, kk), -lerp(3.0, 2.6, kk)], [tp.x - 0.6, 1.9, 0]); }
    addShake(c, t, 0.8, 4);
    return DAY({ exposure: 1.1 });
  } };
}
// 4 now he talked straight to the commander: face close-up of the Marine on the phone, cut to the commander's hatch (cupola)
function s_talk({ makeStage, W, H }) {
  const w = jungle(makeStage); const p = marine(w.scene, w.tb.min.x - 0.75, -0.75); p.root.rotation.y = Math.PI; hideStrap(p); const c = cam(W > H ? 36 : 42); const d = D(4); const cd = cord(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    onPhone(w, p, t + 1.0, 2); cd.set(w.can.position.clone().add(V(-0.08, 0.05, 0)), w.hs.position.clone());
    const h = p.headPos(); const k = easeOut(range(t, 0, d)); place(c, [h.x + lerp(0.45, 0.35, k), h.y + 0.02, h.z - lerp(0.95, 0.8, k)], [h.x, h.y - 0.08, h.z]);
    addShake(c, t, 1.2, 5);
    return DAY();
  } };
}
// 5 the big gun as a pointer: Left. Up. Fire.: turret swings left, gun lifts, then fires at the bunker; big LEFT / UP / FIRE words
function s_point({ makeStage, W, H }) {
  const w = jungle(makeStage); const BX = 12, BZ = -9; const bk = bunker(w.scene, BX, BZ); bk.scale.setScalar(1.6); const c = cam(W > H ? 40 : 48); const d = D(5);
  const tw = w.tur.getWorldPosition(V()); const aim = Math.atan2(-BZ, BX - tw.x);
  const muz = muzzle(w.scene, V(0, 0, 0), V(1, 0, 0), 0.9); const bm = boom(w.scene, V(BX, 0.3, BZ), 1.5, 6);
  const tL = 2.95, tU = 3.5, tF = 3.86, cA = 1.4, cB = 2.9;
  return { scene: w.scene, camera: c, update(t) {
    w.tur.rotation.y = lerp(-0.35, aim * 0.55, easeInOut(range(t, 0.6, cB))) + aim * 0.45 * easeInOut(range(t, tL - 0.08, tL + 0.4)); w.tur.rotation.z = lerp(0, 0.14, easeInOut(range(t, tU - 0.1, tU + 0.4)));
    w.T.updateMatrixWorld(true); const dir = V(Math.cos(-aim), 0, Math.sin(-aim)); const tip = w.tur.localToWorld(V(2.95, 0.13, 0)); muz.g.position.copy(tip); muz.set(t > tF && t < tF + 0.12 ? 1 - (t - tF) / 0.12 : 0);
    bm.set(t > tF + 0.08 ? t - tF - 0.08 : -1);
    const L = range(t, tF - 0.1, d); const tp = w.tur.getWorldPosition(V());
    if (t < cA) { const k = easeOut(range(t, 0, cA)); place(c, [tp.x + lerp(1.2, 1.5, k), tp.y + lerp(0.9, 0.7, k), tp.z + lerp(3.2, 2.8, k)], [tp.x + 1.2, tp.y + 0.1, tp.z]); }
    else if (t < cB) { const k = easeOut(range(t, cA, cB)); place(c, [lerp(-4.5, -4.0, k), lerp(9.0, 8.4, k), lerp(5.5, 5.0, k)], [4.0, 0.5, -3.0]); }
    else { const k = easeOut(range(t, cB, d)); place(c, [lerp(-4.4, -3.9, k), lerp(11.8, 11.2, k), lerp(8.2, 7.6, k)], [lerp(4.0, 5.2, easeOut(L)), 0.9, lerp(-3.2, -4.2, easeOut(L))]); }
    addShake(c, t, t > tF && t < tF + 0.35 ? 10 : 1.2, 6);
    const word = t < tU - 0.05 ? 'LEFT' : t < tF - 0.05 ? 'UP' : 'FIRE!'; const wt = t < tU - 0.05 ? t - tL : t < tF - 0.05 ? t - tU : t - tF;
    return DAY({ gfx: t > tL ? BIG(H, word, wt, word === 'FIRE!' ? '#ff5a3a' : '#ffd84a') : '' });
  } };
}
// 6 the Marine became the tank's eyes: low hero shot, the Marine on the phone at the rear, smoke from the bunker beyond
function s_eyes({ makeStage, W, H }) {
  const w = jungle(makeStage); const p = marine(w.scene, w.tb.min.x - 0.75, -0.75); p.root.rotation.y = Math.PI; hideStrap(p); const c = cam(W > H ? 40 : 46); const d = D(6), cu = d * 0.5; const cd = cord(w.scene);
  const sm = smoke(w.scene, [12, 0.5, -9], { n: 14, r: 1.2, h: 3, size: 3, color: 0x3a3632, op: 0.6, seed: 5 });
  return { scene: w.scene, camera: c, update(t) {
    onPhone(w, p, t + 1.0, 3); cd.set(w.can.position.clone().add(V(-0.08, 0.05, 0)), w.hs.position.clone());
    sm.children.forEach(s => { s.position.y = s.userData.base.y + ((t * 0.6 + s.userData.k) % 1) * 2; });
    const r = p.root.position; if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [r.x - lerp(2.6, 2.2, k), 0.6, r.z - lerp(1.0, 0.8, k)], [r.x + 0.3, 1.45, r.z + 0.1]); }
    else { const h = p.headPos(); const k = easeOut(range(t, cu, d)); place(c, [h.x - lerp(0.35, 0.3, k), h.y + 0.05, h.z - lerp(0.9, 0.75, k)], [h.x + 0.05, h.y - 0.08, h.z]); }
    addShake(c, t, 1.2, 7);
    return DAY();
  } };
}
// 7 loop: back to the sprint toward the tank
function s_loop({ makeStage, W, H }) {
  const w = jungle(makeStage); const p = marine(w.scene, w.tb.min.x - 4.0, -2.2); const c = cam(W > H ? 40 : 46); const d = D(7);
  return { scene: w.scene, camera: c, update(t) {
    const run = easeIn(range(t, 0, d)) * 0.4; p.root.position.set(lerp(w.tb.min.x - 4.0, w.tb.min.x - 0.75, run), 0, lerp(-2.2, -0.75, run)); p.root.rotation.y = Math.atan2(3.25, 1.45);
    act(p, t, 'fb_sprint', { from: 0.4 + t * 0.9, speed: 0 }); face(p, t, { brow: 0.8, wide: 0.6, worry: 0.8, jaw: 0.35 }, 1);
    const r = p.root.position; place(c, [r.x + 0.6, 1.5, -8.0], [r.x + 0.9, 1.1, -0.6]); addShake(c, t, 4, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_blind, s_can, s_wire, s_talk, s_point, s_eyes, s_loop];
const CUTS = [[1.2], [D(1) * 0.55], [D(2) * 0.34, D(2) * 0.68], [D(3) * 0.5], [], [1.4, 2.9], [D(6) * 0.5], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
