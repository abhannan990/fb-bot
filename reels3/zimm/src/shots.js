// "Why Tiger Tanks Wore a Coat of Paste" - Military Short (18 Dec 2026): tank trick + one man in danger.
// Zimmerit: from late 1943 German tanks were coated in a ridged paste (~5 mm) so magnetic mines could not grip the steel,
// though the Allies hardly ever used magnetic mines. Real Tiger model (Sketchfab CC-BY M1RON, credits in tiger/assets/credits.json),
// ridged paste = a shader layer over the hull (world-space ridges + bump), a REAL MakeHuman GI moving with Kimodo mocap.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { preload, model, xray, ground, setSky, smoke, flare, glowTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_teen'], { zm_slap: K('zm_slap'), mt_strike: K('mt_strike'), fb_sprint: K('fb_sprint') });
await preload(['tiger']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [B(1) + 0.3, B(2) - 0.05, 'MAGNETIC MINE', 50],
  [B(3) + 0.6, B(4) - 0.05, 'ZIMMERIT PASTE', 48],
  [B(4) + 0.5, B(5) - 0.05, '5 MM THICK', 54],
  [B(5) + 0.5, B(6) - 0.05, 'TOO FAR TO GRIP', 46],
  [B(6) + 0.6, B(7) - 0.05, 'ALLIES: ALMOST NEVER', 40],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'WHY WON\'T IT<br>STICK?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 74}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.3, bloom: 0.4, ...o });

// ---------- Zimmerit: a shader skin over the hull. Ridges in world space (vertical combed stripes in 30 cm blocks), bump from
// derivatives, only on steep surfaces above the tracks. reveal(x): paste exists only where world x < x (the coat sweeps on).
function zimmerit(T, { reveal = 99, grow = 1 } = {}) {
  const U = { uReveal: { value: reveal }, uGrow: { value: grow } };
  const mat = new THREE.MeshStandardMaterial({ color: 0x9c8a5e, roughness: 0.97, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vZW; varying vec3 vZN;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvZW = (modelMatrix * vec4(transformed, 1.0)).xyz; vZN = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vZW; varying vec3 vZN; uniform float uReveal; uniform float uGrow;
float zr(vec3 p) { float bx = floor((p.x + p.z) * 3.2);
  float ph = fract(sin(bx * 12.9) * 437.5) * 6.28; float s = (p.x + p.z) * 190.0 + ph + sin(p.y * 7.0 + bx) * 1.2;
  float aa = clamp(1.6 - fwidth(s) * 0.9, 0.0, 1.0); float r = mix(0.5, 0.5 + 0.5 * sin(s), aa);
  return r * uGrow; }`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
if (vZW.x > uReveal || vZW.y < 1.47 || abs(normalize(vZN).y) > 0.72 || length(fwidth(normalize(vZN))) > 0.06) discard;`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ float h = zr(vZW) * 0.55; vec3 sp = -vViewPosition; vec3 dx = dFdx(sp), dy = dFdy(sp); vec2 dh = vec2(dFdx(h), dFdy(h));
  vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float det = dot(dx, r1) * (gl_FrontFacing ? 1.0 : -1.0);
  vec3 g = sign(det) * (dh.x * r1 + dh.y * r2); normal = normalize(abs(det) * normal - g * 0.9); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
diffuseColor.rgb *= 0.84 + 0.18 * zr(vZW) + 0.03 * sin(vZW.y * 31.0 + vZW.x * 7.0);`);
  };
  const skin = T.clone(true); const off = []; skin.traverse(o => { if (o.isMesh && !/body|turret/i.test(o.name)) off.push(o); }); off.forEach(o => { o.visible = false; }); skin.traverse(o => { if (o.isMesh) { o.material = mat; o.castShadow = false; o.receiveShadow = true; o.renderOrder = 1; } });
  skin.userData.U = U; return skin;
}

// ---------- the mine (Hafthohlladung-style): funnel charge, fuze knob on top, three horseshoe magnets round the base ----------
function mine() {
  const g = new THREE.Group(); const body = new THREE.MeshStandardMaterial({ color: 0x4a4e3a, roughness: 0.75, metalness: 0.35 });
  const a = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.085, 0.12, 24), body); a.position.y = 0.06; g.add(a);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.06, 0.12, 20), body); b.position.y = 0.18; g.add(b);
  const f = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.05, 16), new THREE.MeshStandardMaterial({ color: 0x8a6a2a, roughness: 0.5, metalness: 0.6 })); f.position.y = 0.26; g.add(f);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.16, 12), new THREE.MeshStandardMaterial({ color: 0x6a4a2a, roughness: 0.8 })); hd.position.y = 0.36; g.add(hd);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.008, 8, 32), body); ring.rotation.x = Math.PI / 2; ring.position.y = 0.01; g.add(ring);
  const mags = [], mm = new THREE.MeshStandardMaterial({ color: 0xc8281e, roughness: 0.45, metalness: 0.3, emissive: 0xff2010, emissiveIntensity: 0 });
  for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.009, 8, 16, Math.PI), mm); const a2 = i / 3 * Math.PI * 2;
    m.position.set(Math.cos(a2) * 0.085, -0.012, Math.sin(a2) * 0.085); m.rotation.set(Math.PI, a2, 0); g.add(m); mags.push(m); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.userData.mag = mm; g.scale.setScalar(1.15); return g;
}
// place mine base on point p with axis along normal n (mine "up" = out of the plate)
const seat = (m, p, n) => { m.position.copy(p); m.quaternion.setFromUnitVectors(V(0, 1, 0), n.clone().normalize()); };

// ---------- the GI ----------
function gi(scene) {
  const p = makeReal({ who: 'real_teen', height: 1.76, idle: [0.5, 0.3], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous|sweater|hood/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#8f8a62'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.92; } });
  const h = m1Helmet(p); h.strap(true);
  scene.add(p.root); return p;
}
function act(p, t, clip, { from = 0, speed = 1, yaw = 0, pitch = 0 } = {}) {
  p.tick(t); if (!p.useClip(clip, from, speed)) p.useClip(null);
  p.setPose({ neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const faceCam = (c, p, h, dist, side = 0, up = 0.03, look = -0.03) => { const q = p.j.chest.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize(); const r = V(f.z, 0, -f.x);
  place(c, [h.x + f.x * dist + r.x * side, h.y + up, h.z + f.z * dist + r.z * side], [h.x, h.y + look, h.z]); };
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };

// ---------- the field: autumn Normandy, hedgerows, the Tiger (faces +x), GI side = -z ----------
const SPOT_X = 0.6, SPOT_Y = 1.72;   // where the mine is slapped: hull side, under the turret
function field(makeStage, { paste = true, reveal = 99, xr = false } = {}) {
  const scene = makeStage({ shadowSize: 14, sunDir: [-4, 9, -6], sun: 1.8 });
  setSky(scene, 0x7c90a8, 0xa8b8c4, 0xd0d0c4, 0x5a5a48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xe0e2d4); h.groundColor.set(0x4a4636); h.intensity = 1.2; });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  ground(scene, '#56503a', '#353022', { rep: 30, seed: 5 });
  scene.fog = new THREE.Fog(0xc0c2b8, 30, 120);
  const T = model('tiger'); scene.add(T); T.updateMatrixWorld(true); const tb = new THREE.Box3().setFromObject(T);
  if (xr) xray(T, 0x5ab8ff, 0.13, 0.03);
  let Z = null; if (paste && !xr) { Z = zimmerit(T, { reveal }); scene.add(Z); }
  const hm = new THREE.MeshStandardMaterial({ color: 0x34401f, roughness: 1 }); let s = 4; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 60; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + rn() * 1.4, 1), hm); const side = i % 2; b.position.set(side ? -30 + i * 1.2 : 26 + rn() * 3, 0.9 + rn() * 0.8, side ? -24 - rn() * 3 : -30 + i * 1.1); b.scale.y = 0.8 + rn() * 0.5; b.castShadow = true; scene.add(b); }
  // the slap spot on the hull side: ray from the GI side
  const rc = new THREE.Raycaster(V(SPOT_X, SPOT_Y, -10), V(0, 0, 1)); const hit = rc.intersectObject(T, true)[0];
  const spot = hit ? hit.point.clone() : V(SPOT_X, SPOT_Y, -1.6); const nrm = hit ? hit.face.normal.clone().transformDirection(hit.object.matrixWorld) : V(0, 0, -1);
  if (nrm.z > 0) nrm.negate();
  return { scene, T, tb, Z, spot, nrm };
}
// mine falling off the paste: hangs 0.12 s, slides 0.25 s, tumbles to the ground
function fallMine(m, w, tt) {
  const n = w.nrm, p0 = w.spot;
  if (tt < 0.3) { seat(m, V(p0.x, p0.y - 0.12 * easeIn(tt / 0.3), p0.z), n); return; }
  const k = tt - 0.3, y = p0.y - 0.12 - 0.5 * 9.8 * k * k * 0.7; const out = Math.min(0.5, k * 0.9);
  const yy = Math.max(0.12, y); seat(m, V(p0.x + k * 0.2, yy, p0.z + n.z * out), n);
  m.rotateX(Math.min(0.35, k * 1.2)); m.rotateZ(Math.min(0.5, k * 1.5));
  if (y < 0.12) { m.position.y = 0.1; }
}
const GI_Z = -2.4;

// 0 hook: the GI runs in and slams the mine on the ridged hull; it drops straight off
function s_hook({ makeStage, W, H }) {
  const w = field(makeStage); const p = gi(w.scene); const m = mine(); w.scene.add(m); const c = cam(56); const d = D(0), SL = 1.0;
  return { scene: w.scene, camera: c, update(t) {
    const tc = Math.min(0.2 + t * 0.8, 0.95);   // running part of the clip only (it bends over after 1.2 s)
    p.root.position.set(w.spot.x - 0.62, 0, w.spot.z - 0.62 - Math.max(0, SL - 0.1 - t) * 1.5); p.root.rotation.y = 0;
    act(p, t, 'zm_slap', { from: tc, speed: 0, pitch: t > SL - 0.3 ? 0.25 : 0 }); face(p, t, { brow: 0.7, wide: 0.6, worry: 0.7, jaw: 0.25 }, 1);
    if (t > SL - 0.45) { const r = p.root.position; p.reach('r', V(r.x - 0.28, 1.0, r.z + 0.12)); }
    const n = w.nrm; if (t > SL - 0.25 && t < SL + 0.2) { const k = easeIn(range(t, SL - 0.25, SL)), back = easeInOut(range(t, SL + 0.15, SL + 0.5));
      const tg = w.spot.clone().add(n.clone().multiplyScalar(0.06 + (1 - k) * 0.25 + back * 0.3)).add(V(-(1 - k) * 0.15, -0.02 - (1 - k) * 0.3 - back * 0.25, 0)); p.reach('l', tg); }
    if (t < SL) { const hp = handPos(p, 'l'); m.position.copy(hp).add(V(0, 0, 0.05)); m.quaternion.setFromUnitVectors(V(0, 1, 0), V(0, 0, -1)); } else fallMine(m, w, t - SL);
    const sp = w.spot; if (t < SL + 0.2) { const k = easeOut(range(t, 0, SL + 0.2)); place(c, [sp.x + lerp(2.9, 1.7, k), lerp(2.9, 2.35, k), sp.z - lerp(3.8, 2.5, k)], [sp.x - 0.3, 1.3, sp.z - 0.5]); }
    else if (t > d - 1.3) { const k = easeOut(range(t, d - 1.3, d)); place(c, [sp.x + lerp(1.1, 0.9, k), lerp(0.45, 0.35, k), sp.z - lerp(1.5, 1.3, k)], [sp.x + 0.15, 0.15, sp.z - 0.5]); }
    else { const k = easeOut(range(t, SL + 0.2, d)); place(c, [sp.x + lerp(2.3, 2.0, k), lerp(1.3, 1.1, k), sp.z - lerp(1.9, 1.7, k)], [sp.x - 0.1, lerp(1.0, 0.6, k), sp.z - 0.5]); }
    addShake(c, t, t < 1.0 ? 7 : (t < SL + 0.3 ? 6 : 1.5), 1);
    return DAY({ gfx: HOOK(W, H, t) });
  } };
}
// 1 Germany built mines that stick with magnets: hero spin of the mine, magnets glow, then it CLANKS onto bare steel and holds
function s_mine({ makeStage, W, H }) {
  const w = field(makeStage, { paste: false }); const m = mine(); w.scene.add(m); const c = cam(W > H ? 36 : 42); const d = D(1), cu = d * 0.45;
  const glowS = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff4020, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); w.scene.add(glowS);
  return { scene: w.scene, camera: c, update(t) {
    m.userData.mag.emissiveIntensity = 0.6 + 0.4 * Math.sin(t * 10);
    if (t < cu) { const k = easeOut(range(t, 0, cu)); const at = V(w.spot.x, w.spot.y, w.spot.z - 0.9);
      m.position.copy(at); m.rotation.set(-Math.PI / 2 + 0.5, t * 2.4, 0); glowS.visible = false;
      place(c, [at.x + lerp(1.4, 1.0, k), at.y + 0.15, at.z - lerp(1.2, 0.9, k)], [at.x, at.y + 0.1, at.z]); }
    else { const k = easeIn(range(t, cu, cu + 0.25)); const p0 = V(w.spot.x, w.spot.y, w.spot.z - 0.9); seat(m, p0.lerp(w.spot, k), w.nrm); 
      const k2 = easeOut(range(t, cu, d)); place(c, [w.spot.x + lerp(1.4, 1.1, k2), w.spot.y + 0.25, w.spot.z - lerp(1.4, 1.2, k2)], [w.spot.x, w.spot.y - 0.05, w.spot.z]); }
    addShake(c, t, t > cu + 0.25 && t < cu + 0.5 ? 6 : 1, 2);
    return DAY();
  } };
}
// 2 what if the enemy copied them? red alarm: mine after mine snaps onto the bare Tiger, camera pulls back
function s_fear({ makeStage, W, H }) {
  const w = field(makeStage, { paste: false }); const c = cam(W > H ? 42 : 50); const d = D(2);
  const ms = []; const spots = [[-2.0, 1.66], [1.9, 1.66], [-0.6, 2.3], [3.0, 1.66], [-1.0, 1.66], [1.2, 2.4]];
  spots.forEach(([x, y]) => { const r = new THREE.Raycaster(V(x, y, -10), V(0, 0, 1)).intersectObject(w.T, true)[0]; if (!r) return; const n = r.face.normal.clone().transformDirection(r.object.matrixWorld); if (n.z > 0) n.negate(); const m = mine(); w.scene.add(m); ms.push({ m, p: r.point.clone(), n }); });
  return { scene: w.scene, camera: c, update(t) {
    ms.forEach((o, i) => { const t0 = 0.15 + i * 0.36, k = easeIn(range(t, t0, t0 + 0.18)); seat(o.m, o.p.clone().add(o.n.clone().multiplyScalar((1 - k) * 2.5)), o.n); o.m.visible = t > t0 - 0.05; o.m.userData.mag.emissiveIntensity = 0.8; });
    if (t < d * 0.5) { const k = easeOut(range(t, 0, d * 0.5)); place(c, [lerp(4.8, 4.2, k), 1.6, lerp(-5.0, -4.5, k)], [0.3, 1.6, -1.5]); } else { const k = easeOut(range(t, d * 0.5, d)); place(c, [lerp(-1.0, -2.6, k), lerp(1.6, 2.4, k), lerp(-5.0, -8.2, k)], [0, 1.4, 0]); }
    addShake(c, t, 1.8, 3);
    return DAY({ exposure: 1.15, gfx: `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(200,20,10,${0.28 + 0.12 * Math.sin(t * 9)}) 100%)"></div>` });
  } };
}
// 3 from late 1943 new tanks got a coat of paste: the coat sweeps along the hull, front to back, orbiting
function s_coat({ makeStage, W, H }) {
  const w = field(makeStage, { reveal: -10 }); const c = cam(W > H ? 40 : 48); const d = D(3), cu = d * 0.5;
  return { scene: w.scene, camera: c, update(t) {
    w.Z.userData.U.uReveal.value = lerp(-4.6, 4.8, easeInOut(range(t, 0.1, d - 0.2)));
    if (t < cu) { const k = easeInOut(range(t, 0, cu)); const a = lerp(-2.0, -1.6, k); place(c, [Math.cos(a) * 9.5, lerp(1.4, 1.8, k), Math.sin(a) * 9.5], [0, 1.3, 0]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [lerp(-0.6, -1.0, k), 2.0, lerp(-4.0, -3.5, k)], [lerp(-1.6, -2.0, k), 1.6, -1.5]); }
    addShake(c, t, 1, 4);
    return DAY();
  } };
}
// 4 combed into ridges, 5 mm: macro along the hull, ridges rise out of the flat coat
function s_ridges({ makeStage, W, H }) {
  const w = field(makeStage); const c = cam(W > H ? 34 : 40); const d = D(4);
  return { scene: w.scene, camera: c, update(t) {
    w.Z.userData.U.uGrow.value = easeOut(range(t, 0.1, d * 0.6));
    const sx = w.spot.x; if (t < d * 0.5) { const k = easeInOut(range(t, 0, d * 0.5)); place(c, [sx + lerp(-1.6, -0.6, k), w.spot.y + 0.05, w.spot.z - lerp(0.95, 0.85, k)], [sx + lerp(-0.4, 0.6, k), w.spot.y - 0.1, w.spot.z]); }
    else { const k = easeOut(range(t, d * 0.5, d)); place(c, [sx + lerp(0.5, 0.3, k), w.spot.y + 0.02, w.spot.z - lerp(0.7, 0.5, k)], [sx + 0.3, w.spot.y + 0.12, w.spot.z]); }
    addShake(c, t, 0.7, 5);
    return DAY({ exposure: 1.35 });
  } };
}
// 5 the magnet sits too far from the steel: X-ray cut-away. Steel block, paste layer, magnet; field lines reach only into the paste
function s_gap({ makeStage, W, H }) {
  const w = field(makeStage); const m = mine(); w.scene.add(m); const c = cam(W > H ? 34 : 40); const d = D(5), sl = d * 0.6;
  return { scene: w.scene, camera: c, update(t) {
    const sp = w.spot, n = w.nrm; m.userData.mag.emissive.set(t < d * 0.35 ? 0x30a0ff : 0xff2010); m.userData.mag.emissiveIntensity = 0.7 + 0.3 * Math.sin(t * 14);
    if (t < sl) seat(m, sp.clone().add(n.clone().multiplyScalar(0.01 + 0.004 * Math.sin(t * 30))), n); else fallMine(m, w, (t - sl) * 0.8 + 0.3);
    if (t < d * 0.5) { const k = easeOut(range(t, 0, d * 0.5)); place(c, [sp.x + lerp(1.6, 1.3, k), sp.y + 0.12, sp.z - lerp(0.75, 0.6, k)], [sp.x, sp.y, sp.z - 0.1]); }
    else { const k = easeOut(range(t, d * 0.5, d)); place(c, [sp.x + lerp(0.9, 0.75, k), sp.y - 0.05, sp.z - lerp(1.6, 1.4, k)], [sp.x, sp.y - 0.3, sp.z - 0.2]); }
    addShake(c, t, t > sl && t < sl + 0.3 ? 4 : 0.6, 6);
    return DAY({ exposure: 1.35 });
  } };
}
// 6 the twist: the GI stares down at the mine lying in the mud
function s_twist({ makeStage, W, H }) {
  const w = field(makeStage); const p = gi(w.scene); const m = mine(); w.scene.add(m); const c = cam(W > H ? 38 : 46); const d = D(6), cu = d * 0.5;
  m.position.set(w.spot.x + 0.2, 0.08, w.spot.z - 0.5); m.rotation.set(Math.PI / 2, 0, 0.4); m.position.y = 0.1;
  p.root.position.set(w.spot.x - 0.1, 0, w.spot.z - 1.25); p.root.rotation.y = 0.15;
  return { scene: w.scene, camera: c, update(t) {
    for (let i = 0; i < (w.warm ? 1 : 12); i++) act(p, t, 'mt_strike', { from: 2.8 + t * 0.4, speed: 0, pitch: -0.2 - 0.2 * range(t, cu, d) }); w.warm = 1; face(p, t, { brow: 0.7, worry: 0.5, jaw: 0.15 }, 2);
    const h = p.headPos();
    if (t < cu) { const k = easeOut(range(t, 0, cu)); place(c, [h.x + 0.2, h.y - 0.1, h.z + lerp(0.82, 0.7, k)], [h.x, h.y - 0.06, h.z]); }
    else { const k = easeOut(range(t, cu, d)); place(c, [m.position.x + lerp(1.3, 1.1, k), lerp(0.75, 0.65, k), m.position.z - lerp(1.4, 1.2, k)], [m.position.x - 0.05, 0.3, m.position.z - 0.1]); }
    addShake(c, t, 0.9, 7);
    return DAY();
  } };
}
// 7 armoured against its own weapon: low hero orbit of the pasted Tiger, the mine glowing in the foreground mud
function s_own({ makeStage, W, H }) {
  const w = field(makeStage); const m = mine(); w.scene.add(m); const c = cam(W > H ? 40 : 50); const d = D(7);
  m.position.set(w.spot.x + 0.2, 0.08, w.spot.z - 0.5); m.rotation.set(Math.PI / 2, 0, 0.4); m.position.y = 0.1;
  return { scene: w.scene, camera: c, update(t) {
    m.userData.mag.emissiveIntensity = 0.5 + 0.5 * Math.sin(t * 6);
    if (t < d * 0.5) { const k = easeInOut(range(t, 0, d * 0.5)); const a = lerp(-1.25, -1.6, k); place(c, [Math.cos(a) * 6.4 + 0.5, lerp(1.4, 1.6, k), Math.sin(a) * 6.4], [1.0, 1.2, 0]); }
    else { const k = easeOut(range(t, d * 0.5, d)); place(c, [lerp(-5.5, -4.8, k), lerp(3.4, 3.0, k), lerp(-5.2, -4.6, k)], [0.4, 1.8, -0.6]); }
    addShake(c, t, 1, 8);
    return DAY();
  } };
}
// 8 loop: "And that is why," -> the hook's hull close-up with the mine sliding off
function s_loop({ makeStage, W, H }) {
  const w = field(makeStage); const m = mine(); w.scene.add(m); const c = cam(40); const d = D(8);
  return { scene: w.scene, camera: c, update(t) {
    fallMine(m, w, t * 0.6 + 0.05); const k = easeInOut(range(t, 0, d));
    place(c, [w.spot.x + lerp(-1.6, -1.3, k), lerp(2.2, 2.1, k), w.spot.z - lerp(2.2, 1.9, k)], [w.spot.x, 1.5, w.spot.z]); addShake(c, t, 2, 1);
    return DAY();
  } };
}

const BUILD = [s_hook, s_mine, s_fear, s_coat, s_ridges, s_gap, s_twist, s_own, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
