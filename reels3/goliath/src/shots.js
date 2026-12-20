// "Why Germany's Tiny Bomb Tank Stopped on D-Day" - Military Short 12 (20 Dec 2026), danger vs tank (Goliath tracked mine vs Sherman).
// Wikipedia Goliath tracked mine: Sd.Kfz. 302, 1.5 m, 60 kg charge, 650 m command cable, 6 km/h; Normandy: shellfire cut most cables.
// Models: Goliath tracked mine by 42manako, M4 Sherman by barking_dogo (both CC-BY). Soldiers = real MakeHuman people on library mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, ground, setSky, smoke, glowTex, boom, sparkBurst, smokeSprite, xray, glow } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen', 'real_dad'], { st_peek: K('st_peek'), laptop_type: K('laptop_type'), ht_lever: K('ht_lever'), vb_run2: K('vb_run2'), fb_sprint: K('fb_sprint'), ht_flinch: K('ht_flinch'), kn_look: K('kn_look') });
const OPCLIP = globalThis.OPCLIP || 'laptop_type', OPFROM = 1.0;
await preload(['goliath', 'sherman2']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, '60 KG OF EXPLOSIVE', 44],
  [B(2) + 1.6, B(3) - 0.05, '650 M OF WIRE', 50],
  [B(4) + 0.2, B(5) - 0.05, 'TOP SPEED: 6 KM/H', 44],
  [B(5) + 0.2, B(6) - 0.05, 'D-DAY, 1944', 52],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'A BOMB ON<br>TRACKS?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.255}px;text-align:center;font:900 96px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
// ---------- the GI ----------
function gi(scene, who = 'real_teen', tint = '#6e7048') {
  const p = makeReal({ who, height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|jean/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(tint !== GREY); p.helm = h; if (tint === GREY) stahlhelm(h);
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

const GREY = '#6c6c58';
// German Stahlhelm (from reels3/clicks): swap the M1 shell for the flared coal-scuttle shape, field grey, no strap
function stahlhelm(h) {
  const prof = [[0, 1], [0.34, 0.97], [0.6, 0.87], [0.8, 0.68], [0.9, 0.46], [0.95, 0.24], [0.97, 0.02], [1.04, -0.14], [1.2, -0.3], [1.36, -0.38]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(prof, 72); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), rr = Math.hypot(x, z) || 1, sx = x / rr, cz = z / rr; const low = 1 - clamp(y / 0.9);
    P.setY(i, y - (0.6 * sx * sx + 0.45 * Math.max(0, -cz)) * low * 0.9 + 0.1 * Math.max(0, cz) * low); }
  g.computeVertexNormals(); h.shell.geometry = g;
  h.shell.material = new THREE.MeshStandardMaterial({ color: 0x4c5048, roughness: 0.7, metalness: 0.25, side: THREE.DoubleSide });
  h.helmet.children.forEach(o => { if (o !== h.shell) o.visible = false; }); for (const k of ['hL', 'hR', 'frame', 'strapC', 'buckle', 'under']) if (h[k] && h[k].isObject3D) h[k].visible = false;
}
function hideStrap(p) { if (p.helm) { p.helm.strapC.visible = p.helm.hL.visible = p.helm.hR.visible = false; if (p.helm.buckle) p.helm.buckle.visible = false; } }
function soldier(scene, x, z, ry, who = 'real_dad', tint = GREY) { const p = gi(scene, who, tint); p.root.position.set(x, 0, z); p.root.rotation.y = ry; p.root.traverse(o => { if (o.isMesh && o.userData.hair) o.visible = false; }); return p; }

// ---------- Normandy bocage field: a Goliath (front +x) crawling at a Sherman, wire trailing back to a hedge ----------
function field(makeStage, { sherman = 1, gx = 0, beach = 0 } = {}) {
  const scene = makeStage({ shadowSize: 18, sunDir: [-5, 9, 4], sun: 2.1 });
  setSky(scene, 0x5a86bd, 0x9fbfdc, 0xe2e6dc, 0x6a6a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe8efe4); h.groundColor.set(0x5a5a36); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  if (beach) ground(scene, '#9a8862', '#6a5c40', { rep: 30, seed: 3 }); else ground(scene, '#6e7a40', '#4a5228', { rep: 34, seed: 9 });
  scene.fog = new THREE.Fog(0xcdd4cc, 40, 160);
  let s = 21; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const hm = new THREE.MeshStandardMaterial({ color: beach ? 0x6a6a50 : 0x3e5226, roughness: 1, flatShading: true });
  const hms = [0x3e5226, 0x34481f, 0x4a5e2c].map(c => new THREE.MeshStandardMaterial({ color: beach ? 0x6a6a50 : c, roughness: 1 }));
  for (let i = 0; i < 160; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.55 + rn() * 0.5, 2), hms[i % 3]); const row = i % 2; b.position.set(-34 + (i >> 1) * 0.85 + rn() * 0.5, 0.5 + rn() * 1.3, row ? -14 - rn() * 1.5 : 16 + rn() * 1.5); b.castShadow = true; scene.add(b); }
  const bank = new THREE.MeshStandardMaterial({ color: 0x4a4228, roughness: 1 }); for (const z of [-14.5, 16.5]) { const e = new THREE.Mesh(new THREE.BoxGeometry(80, 0.8, 2.4), bank); e.position.set(0, 0.3, z); scene.add(e); }
  if (beach) { const wm = new THREE.MeshStandardMaterial({ color: 0x5a6a70, roughness: 0.3, metalness: 0.2 }); const sea = new THREE.Mesh(new THREE.PlaneGeometry(400, 200), wm); sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0.02, 112); scene.add(sea);
    const xm = new THREE.MeshStandardMaterial({ color: 0x3a3a3a, metalness: 0.6, roughness: 0.6 }); for (let i = 0; i < 9; i++) { const g = new THREE.Group(); for (let k = 0; k < 3; k++) { const bb = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.12, 0.12), xm); bb.rotation.set(k === 0 ? 0 : 0.9, k * 1.05, k === 2 ? 0.9 : 0); g.add(bb); } g.position.set(-24 + i * 6 + rn() * 2, 0.6, -4 - rn() * 6); g.traverse(o => { o.castShadow = true; }); scene.add(g); } }
  let T = null; if (sherman) { T = model('sherman2'); scene.add(T); T.position.set(7, 0, 0); T.rotation.y = Math.PI; }
  const G = model('goliath'); scene.add(G); G.position.set(gx, 0, 0); G.updateMatrixWorld(true); const gb = new THREE.Box3().setFromObject(G);
  // the wire: from the Goliath's tail back along the ground to the hedge at x -26 (a slight wander)
  const wireM = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.6, emissive: 0x000000 });
  const wire = new THREE.Group(); scene.add(wire);
  const setWire = (tailX, endX = -26, cut = null) => { const segs = [[]]; for (let i = 0; i <= 60; i++) { const k = i / 60; const x = lerp(tailX, endX, k); if (cut !== null && x < cut[1] && x > cut[0]) { if (segs[segs.length - 1].length) segs.push([]); continue; } segs[segs.length - 1].push(V(x, 0.03 + (i === 0 ? 0.12 : 0), Math.sin(x * 0.35) * 0.6 * k)); }
    wire.children.slice().forEach(m => { m.geometry.dispose(); wire.remove(m); });
    segs.filter(a => a.length >= 2).forEach(a => { const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(a), Math.max(8, a.length * 3), 0.022, 6, false), wireM); m.userData.noClip = true; wire.add(m); }); };
  setWire(gx - 0.75);
  return { scene, T, G, gb, wire, wireM, setWire };
}
const glowRing = (col = 0xff4a3a) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.7 })); s.scale.setScalar(0.6); return s; };
function dust(scene, n = 12) { const ps = []; for (let i = 0; i < n; i++) { const s = smokeSprite(0x9a8a68); s.material.opacity = 0; scene.add(s); ps.push(s); }
  return (pos, t, k = 1) => ps.forEach((s, i) => { const a = ((t * 1.2 + i / n) % 1); s.position.set(pos.x - 0.7 - a * 0.8, 0.1 + a * 0.4, pos.z + (i % 2 ? 0.4 : -0.4) * (0.5 + a)); s.scale.setScalar(0.3 + a * 0.8); s.material.opacity = k * 0.35 * Math.sin(a * Math.PI); }); }
const crawl = (w, x, t) => { w.G.position.x = x; w.G.position.y = 0.006 * Math.abs(Math.sin(t * 18)); w.G.rotation.z = 0.01 * Math.sin(t * 9); w.setWire(x - 0.75); };

// 0 hook: low fast sweep past the Goliath crawling across the field at a Sherman, then a front close-up
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0 }); const c = cam(W > H ? 40 : 46); const d = D(0), CU = 1.5; const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    const x = 0 + t * 0.6; crawl(w, x, t); du(w.G.position, t);
    if (t < CU) { const k = range(t, 0, CU); place(c, [x + lerp(3.2, -1.2, k), lerp(0.4, 0.75, k), lerp(1.5, 1.8, k)], [x + lerp(0.6, 0.1, k), 0.3, 0]); addShake(c, t, 4, 1); }
    else { const k = easeOut(range(t, CU, d)); place(c, [x + lerp(2.0, 1.6, k), 0.35, lerp(0.7, 0.5, k)], [x, 0.3, 0]); addShake(c, t, 2, 1); }
    return DAY({ gfx: t < CU ? HOOK(W, H, t) : '' });
  } };
}
// 1 sixty kilos of explosive, no crew inside: X-ray of the Goliath, a glowing charge in the middle; then top-down: no hatch, no seat
function s_bomb({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0, sherman: 0 }); const c = cam(W > H ? 40 : 46); const d = D(1), CU = 1.6;
  const ghost = model('goliath'); xray(ghost, 0x5ab8ff, 0.45, 0.1); ghost.position.copy(w.G.position); w.scene.add(ghost);
  const ch = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.22, 0.4), glow(0xff5a2a, 1.4)); ch.position.set(0, 0.3, 0); ghost.add(ch); const gl = glowRing(0xff6a3a); gl.scale.setScalar(1.2); ch.add(gl);
  return { scene: w.scene, camera: c, update(t) {
    const x = t * 0.3; crawl(w, x, t); ghost.position.x = x; const xr = t > 0.25; w.G.visible = !xr; ghost.visible = xr; ch.scale.setScalar(xr ? 0.6 + 0.4 * backOut(range(t, 0.25, 0.6)) : 0.001); gl.material.opacity = 0.5 + 0.3 * Math.sin(t * 10);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [x + lerp(1.6, 1.2, k), lerp(1.1, 0.9, k), lerp(2.0, 1.7, k)], [x, 0.25, 0]); }
    else { w.G.visible = true; ghost.visible = false; const k = easeOut(range(t, CU, d)); place(c, [x + 0.05, lerp(2.4, 2.0, k), 0.01], [x, 0.2, 0]); }
    addShake(c, t, 1.2, 2);
    return DAY({ gfx: t > CU + 0.15 ? BIG(H, 'NO CREW', t - CU - 0.15) : '' });
  } };
}
// 2 a soldier steered it with a joystick through a 650 m wire: German soldier crouched at the hedge with the box; pull back along the glowing wire to the Goliath far off
function s_stick({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 14, sherman: 0 }); const c = cam(W > H ? 40 : 46); const d = D(2), C1 = 1.5;
  const p = soldier(w.scene, -26.4, 0.3, Math.PI / 2 + 0.3, 'real_dad'); const crate = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.42, 0.42), new THREE.MeshStandardMaterial({ color: 0x5a4a30, roughness: 0.9 })); crate.userData.noClip = true; crate.castShadow = true; w.scene.add(crate); let crateSet = false;
  p.helm.helmet.position.y += 0.03; p.helm.helmet.rotation.x -= 0.08;
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.1, 0.14), new THREE.MeshStandardMaterial({ color: 0x3e4438, roughness: 0.7 })); box.userData.noClip = true; w.scene.add(box);
  const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.09, 6), new THREE.MeshStandardMaterial({ color: 0x111111 })); stick.position.y = 0.09; stick.userData.noClip = true; box.add(stick);
  return { scene: w.scene, camera: c, update(t) {
    act(p, t, OPCLIP, { from: OPFROM, speed: 0, pitch: 0.2 }); face(p, t, { brow: 0.4, look: [0, -0.3] }, 3);
    if (!crateSet) { p.root.updateMatrixWorld(true); const hip = p.j.spine.getWorldPosition(V()); crate.scale.y = Math.max(0.42, hip.y - 0.16) / 0.42; crate.position.set(hip.x, Math.max(0.21, (hip.y - 0.16) / 2), hip.z); crate.rotation.y = p.root.rotation.y; crateSet = true; }
    const hp = handPos(p, 'r').lerp(handPos(p, 'l'), 0.5); box.position.copy(hp).add(V(0.0, -0.03, 0)); box.rotation.y = p.root.rotation.y; stick.rotation.z = 0.35 * Math.sin(t * 3);
    const x = 14 + t * 0.4; crawl(w, x, t); w.wireM.emissive.setHex(t > C1 ? 0xffc040 : 0x000000); w.wireM.emissiveIntensity = t > C1 ? 0.9 : 0;
    if (t < C1) { const h = p.headPos ? p.headPos() : hp; const hd = p.headPos(); const mid = hd.clone().lerp(hp, 0.5); place(c, [mid.x + 1.05, hd.y - 0.08, mid.z + 0.75], [mid.x, mid.y + 0.05, mid.z]); addShake(c, t, 1.2, 3); }
    else { const k = easeInOut(range(t, C1, C1 + 1.1)); place(c, [lerp(-24, x - 3, k), lerp(1.6, 3.2, k), lerp(4.0, 6.0, k)], [lerp(-25, x, k), 0.3, 0]); addShake(c, t, 1.5, 3); }
    return DAY();
  } };
}
// 3 it crawled under the enemy and blew itself up: the Goliath reaches the Sherman's nose; blast
function s_boom({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 3.2 }); const c = cam(W > H ? 40 : 46); const d = D(3), tB = 1.45; const bm = boom(w.scene, V(4.6, 0.4, 0), 2.4, 6); const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    const x = 3.2 + Math.min(t, tB) * 0.6; crawl(w, x, t); w.G.visible = t < tB; du(w.G.position, t, t < tB ? 1 : 0); bm.set(t > tB ? t - tB : -1);
    place(c, [x - 2.6 + t * 0.3, 1.0, 4.4 - t * 0.2], [x + 1.2, 0.8, 0]); addShake(c, t, t > tB && t < tB + 0.6 ? 12 : 1.5, 4);
    return DAY();
  } };
}
// 4 but it was slow, slower than a jogger: a US soldier jogs past the creeping Goliath
function s_slow({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0, sherman: 0 }); const c = cam(W > H ? 40 : 46); const d = D(4); const p = soldier(w.scene, -2.5, 1.4, Math.PI / 2, 'real_teen', '#6e7048'); hideStrap(p); const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    const x = t * 0.5; crawl(w, x, t); du(w.G.position, t); act(p, t, 'fb_sprint', { from: 1.0 + t, speed: 0 }); p.root.position.x = -2.5 + t * 2.6; face(p, t, { brow: 0.3 }, 4); const mid = (x + p.root.position.x) / 2;
    place(c, [mid + 0.2, 1.3, 5.4], [mid + 0.3, 0.6, 0.6]); addShake(c, t, 1.5, 5);
    return DAY({ gfx: t > 0.9 ? BIG(H, 'TOO SLOW', t - 0.9) : '' });
  } };
}
// 5 on D-Day shellfire cut the wires and most just stopped dead: a shell lands on the wire behind a Goliath on the sand, the wire snaps, it stops
function s_dday({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0, sherman: 0, beach: 1 }); const c = cam(W > H ? 40 : 46); const d = D(5), tS = 0.7, CU = d * 0.5; const bm = boom(w.scene, V(-2.2, 0.3, 0), 1.1, 9); const du = dust(w.scene);
  const sp = sparkBurst(w.scene, V(-2.2, 0.1, 0), V(0, 1, 0), { n: 50, len: 1.2 });
  return { scene: w.scene, camera: c, update(t) {
    const x = -0.35 + Math.min(t, tS) * 0.5; crawl(w, x, t); if (t > tS) w.setWire(x - 0.75, -26, [-2.8, -1.6]); du(w.G.position, t, t < tS ? 1 : 0); bm.set(t > tS ? t - tS : -1); sp.set(t > tS ? t - tS : -1);
    if (t < CU) { const k = easeOut(range(t, 0, CU)); place(c, [lerp(-1.4, -1.1, k), lerp(3.4, 3.1, k), lerp(11, 10.2, k)], [-1.2, 0.3, 0]); }
    else { const k = easeOut(range(t, CU, d)); place(c, [x + lerp(1.6, 1.3, k), 0.45, lerp(1.4, 1.1, k)], [x - 0.2, 0.25, 0]); }
    addShake(c, t, t > tS && t < tS + 0.5 ? 10 : 1.2, 6);
    return DAY();
  } };
}
// 6 the wire that steered it was its weakness: close-up on the cut wire end, glowing
function s_weak({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0, sherman: 0, beach: 1 }); const c = cam(W > H ? 40 : 46); const d = D(6); w.setWire(-0.75, -26, [-2.8, -1.6]); w.wireM.emissive.setHex(0xffc040); w.wireM.emissiveIntensity = 0.9;
  const end = V(-3.8, 0.05, Math.sin(-3.8 * 0.35) * 0.6 * ((0.75 - 3.8) / -25.25 * -1)); const gl = glowRing(0xffd84a); gl.position.set(-1.6, 0.06, Math.sin(-1.6 * 0.35) * 0.6 * 0.034); w.scene.add(gl); const sp = sparkBurst(w.scene, V(-1.6, 0.06, 0), V(-1, 0.6, 0), { n: 30, len: 0.5 });
  return { scene: w.scene, camera: c, update(t) {
    gl.material.opacity = 0.5 + 0.4 * Math.sin(t * 12); gl.scale.setScalar(0.4 + 0.1 * Math.sin(t * 7));
    const k = easeOut(range(t, 0, d)); place(c, [lerp(-3.9, -3.6, k), lerp(1.3, 1.15, k), lerp(2.9, 2.6, k)], [-1.0, 0.25, 0]); addShake(c, t, 1.2, 7); if (t < 0.6) sp.set(t * 0.5); else sp.set(-1);
    return DAY({ gfx: t > 0.3 ? BIG(H, 'THE WIRE', t - 0.3) : '' });
  } };
}
// 7 loop: back to the hook sweep
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage, { gx: 0, sherman: 0 }); const c = cam(W > H ? 40 : 46); const d = D(7); const du = dust(w.scene);
  return { scene: w.scene, camera: c, update(t) {
    const x = t * 0.6; crawl(w, x, t); du(w.G.position, t); const k = range(t, 0, d) * 0.2;
    place(c, [x + lerp(3.2, -1.2, k), lerp(0.4, 0.75, k), lerp(1.5, 1.8, k)], [x + lerp(0.6, 0.1, k), 0.3, 0]); addShake(c, t, 4, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_bomb, s_stick, s_boom, s_slow, s_dday, s_weak, s_loop];
const CUTS = [[1.5], [1.6], [1.5, 3.0], [1.45], [], [D(5) * 0.5], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
