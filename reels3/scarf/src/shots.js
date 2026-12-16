import { conformGear, skinBind, conformSkinned, smoothGridDisp } from './clipcheck.js';
// "The Real Reason Fighter Pilots Wore Silk Scarves" - Military sample with a REAL MakeHuman pilot (15 Dec 2026).
// Look: golden late-afternoon sky over farmland, WWI biplane, warm sun as the key light, haze + cloud sprites, film grade.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { flyingHelmet, goggles, silkScarf, rawNeck } from './pilotkit.js';
import { biplane, farmland, cloudField, tracers, oilSpray } from './planeprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

const QS = new URLSearchParams(location.search);
await loadCast(['real_dad']);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.35, DURATION - 0.05, DURATION, DURATION + 1]];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('cool', 'l1', 2.0), B(1) - 0.05, 'NOT FOR STYLE', 66],
  [Wd('never', 'l2', B(1) + 1.0), B(2) - 0.05, 'THE ONE YOU DON\'T SEE', 46],
  [Wd('hours', 'l3', B(2) + D(2) * 0.75), B(3) - 0.05, 'FOR HOURS', 70],
  [Wd('raw', 'l4', B(3) + 1.2), B(4) - 0.05, 'RAW SKIN', 74],
  [Wd('smooth', 'l5', B(4) + 0.6), B(5) - 0.05, 'SILK SLIDES', 70],
  [Wd('castor', 'l6', B(5) + 1.4), B(6) - 0.05, 'CASTOR OIL', 70],
  [Wd('six', 'l8', B(7) + 1.2), B(8) - 0.05, 'CHECK YOUR SIX', 60],
  [Wd('last', 'l9', B(8) + 0.8), DURATION - 0.1, 'WOULD YOU LAST?', 62],
];

// ---------- motion helpers: anticipation -> move -> overshoot -> settle ----------
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const antic = (u, back = 0.12, s = 1.6) => u <= 0 ? 0 : u < 0.25 ? -back * Math.sin(u / 0.25 * Math.PI / 2) : -back + (1 + back) * backOut((u - 0.25) / 0.75, s);
// head turn through targets, each with anticipation + settle: keys = [[t, yaw, pitch, dur?], ...]
function turn(t, keys) { let yaw = 0, pit = 0, py = 0, pp = 0;
  for (const [t0, y, p, dur = 0.45] of keys) { if (t < t0) break; const k = antic(range(t, t0, t0 + dur), 0.1, 1.4); yaw = py + (y - py) * k; pit = pp + (p - pp) * k; py = y; pp = p; }
  return [yaw, pit]; }
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + R(0.9) * 0.05, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.08, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 3.1, [2.6])) });
}

// ---------- the pilot in his plane ----------
const PIL_Y = -1.36;   // pilot root below the coaming (shoulders just above it)
function crew({ scarf = true, raw = false, enemy = false } = {}) {
  const plane = biplane({ enemy });
  const p = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.25], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && /suit/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0xd09a68); } });
  p.meshes.forEach(m => { if (/shoe|boot/i.test(m.name + ' ' + (m.material?.name || ''))) m.visible = false; });   /* 16 Dec: his shoes poked out under the fuselage in wide shots */
  flyingHelmet(p); const gg = goggles(p);
  const sc = scarf ? silkScarf(p) : null; const rn = raw ? rawNeck(p) : null;
  const NOC = new URLSearchParams(location.search).get('noconf');
  { const clr = o => o.userData.conform ? 0.0045 : null;   /* only goggle rims/pads + goggle straps; shells/eyes/ear cups are fitted at the source */
    if (NOC !== '1') { gg.set(0); conformGear(p.root, clr); gg.set(1); conformGear(p.root, clr); conformGear(p.root, clr); } }
  if (sc) { let body = null; p.root.traverse(o => { if (o.isSkinnedMesh && /\.body$/.test(o.material?.name || '')) body = o; }); sc.tube = skinBind(sc.tube, body, [161, 17]); sc.knot.visible = false;
    const PS = []; for (const y of [-1.3, -0.8, -0.4, 0, 0.4, 0.8, 1.3]) for (const pt of [-0.35, 0, 0.35]) PS.push([y, pt]);
    const poseK = k => p.setPose({ neck: [PS[k][1] * 0.6, PS[k][0] * 0.9, 0], head: [PS[k][1] * 0.6, PS[k][0] * 0.9, 0], chest: [0, PS[k][0] * 0.35, 0] });
    const o0 = sc.tube.geometry.attributes.position.array.slice();
    if (NOC !== '2') { conformSkinned(sc.tube, body, poseK, PS.length, 0.005); smoothGridDisp(sc.tube.geometry, o0, 161, 17, 3, 5); conformSkinned(sc.tube, body, poseK, PS.length, 0.0035); } p.setPose({}); }
  p.root.position.set(0, PIL_Y, -0.05); plane.add(p.root);
  return { plane, p, gg, sc, rn };
}
function pose(C, t, { yaw = 0, pitch = 0, lean = 0 } = {}) {
  const p = C.p; p.tick(t);
  p.setPose({ ...RELAX, spine: [0, yaw * 0.25, 0], chest: [Math.sin(t * 2.2) * 0.02, yaw * 0.35, lean], neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function wind(C, t, amp = 1) { return; if (!C.sc) return; C.plane.updateMatrixWorld(true); const back = V(0, 0, -1).transformDirection(C.plane.matrixWorld); back.y += 0.06; back.x += 0.15; C.sc.tail.flutter(t, back, amp); }

// sky world: golden afternoon, farmland far below, cloud sprites; the plane stays near the origin and the world streams past
function skyWorld(makeStage, { sun = [-30, 18, 40], golden = 1 } = {}) {
  const scene = makeStage({ shadowSize: 6, sunDir: sun, sun: 2.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x2f5f94); u.mid.value.set(0x79a3c8); u.horizon.value.set(golden ? 0xf3d6a6 : 0xd8e4ee); u.floorC.value.set(0xb7b08a);
  scene.userData.key.color.set(0xffd9a8);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xbcd4ee); h.groundColor.set(0x6e6a4a); h.intensity = 0.6; });
  scene.fog = new THREE.Fog(0xe9d6b4, 300, 2600);
  const land = farmland(); scene.add(land);
  const clouds = cloudField(70, { area: 1400, y: [-120, 160], size: [70, 200], seed: 4, tint: 0xfff4e6 }); scene.add(clouds);
  const near = cloudField(14, { area: 120, y: [-25, 25], size: [18, 40], seed: 9, tint: 0xffffff }); scene.add(near);
  const streak = (t, speed = 40) => { clouds.position.z = -((t * speed) % 700); land.position.z = -t * speed * 0.6; near.children.forEach(s => { s.userData.z0 ??= s.position.z; s.position.z = ((s.userData.z0 - t * speed) % 120 + 180) % 120 - 60; }); };
  // never let a cloud sprite swallow the camera (white-out frames)
  const tmp = V(0, 0, 0);
  scene.onBeforeRender = (r, sc, cam) => { for (const g of [near, clouds]) { g.updateMatrixWorld(true); for (const sp of g.children) { sp.getWorldPosition(tmp); sp.visible = tmp.distanceTo(cam.position) > sp.scale.x * 0.75; } } };
  return { scene, streak };
}

// ============ 0: hook - close on the pilot, scarf streaming; cut wide to the plane in the clouds ============
function s_hook({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const c = cam(30), cut = Wd('scarves', 'l1', 1.3) - 0.1;
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.rotation.z = Math.sin(t * 0.8) * 0.05; C.plane.position.y = Math.sin(t * 1.1) * 0.15;
    const [yaw, pit] = turn(t, [[0.15, 0.35, 0.05], [1.4, -0.2, 0.0]]); pose(C, t, { yaw, pitch: pit }); C.gg.set(1); wind(C, t);
    live(C.p, { brow: -0.2, look: [yaw * 0.8, 0.05] }, t, 1);
    const h = C.p.headPos();
    if (t < cut) { const k = easeOut(range(t, 0, cut)); place(c, [h.x - 0.25, h.y + 0.02, h.z + lerp(0.95, 0.8, k)], [h.x, h.y - 0.05, h.z]); addShake(c, t, 2.5, 1);
      return { exposure: 1.05, bloom: 0.5, dof: { focus: 0.85, aperture: 0.0025, maxblur: 0.012 } }; }
    const k = easeInOut(range(t, cut, D(0))); place(c, [lerp(-7, -5.5, k), lerp(2.2, 1.6, k), lerp(9, 7.5, k)], [0, 0.1, 0.4]); addShake(c, t, 3, 2);
    return { exposure: 1.0, bloom: 0.5 };
  } };
}

// ============ 1: the enemy you never see - out of the sun, behind and above ============
function s_enemy({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const E = biplane({ enemy: true }); scene.add(E);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); E.spin(t + 0.3); pose(C, t, { yaw: 0.1 }); C.gg.set(1); wind(C, t); live(C.p, {}, t, 2);
    const k = easeInOut(range(t, 0, D(1)));
    E.position.set(lerp(-6, -3, k), lerp(14, 7, k), lerp(-34, -16, k)); E.rotation.set(0.28, 0.1, -0.2 + 0.1 * Math.sin(t)); C.plane.position.y = Math.sin(t * 1.1) * 0.15;
    const ep = E.position.clone(), mid = ep.clone().lerp(V(0, 0.3, 0), 0.4); place(c, [ep.x - 13, ep.y + 6, ep.z - 12], [mid.x, mid.y, mid.z]); addShake(c, t, 4, 3);
    return { exposure: 1.0, bloom: 0.7 };
  } };
}

// ============ 2: left, right, behind, up - again and again ============
function s_scan({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const c = cam(32), b0 = B(2);
  const tl = Wd('left', 'l3', b0 + 1.6) - b0, tr = Wd('right', 'l3', b0 + 2.2) - b0, tb = Wd('behind', 'l3', b0 + 2.8) - b0, tu = Wd('up', 'l3', b0 + 3.4) - b0, ta = Wd('again', 'l3', b0 + 3.9) - b0;
  const keys = [[0.1, 0.25, 0], [tl - 0.15, 0.85, 0], [tr - 0.15, -0.85, 0.05], [tb - 0.2, 1.35, 0.1, 0.55], [tu - 0.15, 0.1, -0.55], [ta, -0.6, 0], [ta + 0.55, 0.7, 0.05], [ta + 1.1, -0.4, -0.2], [ta + 1.6, 0.6, 0]];
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.rotation.z = Math.sin(t * 0.7) * 0.06; C.plane.position.y = Math.sin(t * 1.1) * 0.12;
    const [yaw, pit] = turn(t, keys); pose(C, t, { yaw, pitch: pit }); C.gg.set(1); wind(C, t);
    live(C.p, { brow: -0.3, look: [yaw * 0.9, -pit * 0.6] }, t, 3);
    const h = C.p.headPos(), side = t < tb - 0.2 ? 0 : t < tu - 0.15 ? 1 : 2;
    if (side === 0) place(c, [h.x + 0.1, h.y + 0.05, h.z + 1.05], [h.x, h.y - 0.08, h.z]);
    else if (side === 1) place(c, [h.x - 0.9, h.y + 0.25, h.z - 0.9], [h.x, h.y - 0.05, h.z]);
    else place(c, [h.x + 0.6, h.y - 0.25, h.z + 0.85], [h.x, h.y + 0.02, h.z]);
    addShake(c, t, 2.5, 4);
    return { exposure: 1.05, bloom: 0.5, dof: { focus: 1.0, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 3: no scarf - the stiff wool collar rubs his neck raw ============
function s_raw({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew({ scarf: false, raw: true }); scene.add(C.plane);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.position.y = Math.sin(t * 1.1) * 0.1;
    const yaw = -0.25 + Math.sin(t * 3.4) * 0.55; pose(C, t, { yaw, pitch: 0.05 }); C.gg.set(1);
    C.rn.set(clamp(0.25 + 0.75 * range(t, 0.2, D(3) - 0.5)));
    live(C.p, { brow: -0.6 * range(t, 0.5, 2), worry: 0.4 * range(t, 1, 2.5), look: [yaw, 0] }, t, 4);
    const h = C.p.headPos(), k = easeOut(range(t, 0, D(3)));
    place(c, [h.x - 0.6, h.y - 0.08, h.z + lerp(0.55, 0.45, k)], [h.x, h.y - 0.14, h.z - 0.03]); addShake(c, t, 1.5, 5);
    return { exposure: 1.05, bloom: 0.4, dof: { focus: 0.75, aperture: 0.0025, maxblur: 0.012 } };
  } };
}

// ============ 4: silk is smooth - it slides ============
function s_silk({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const c = cam(28);
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.position.y = Math.sin(t * 1.1) * 0.1;
    const yaw = -0.25 + Math.sin(t * 2.4) * 0.5; pose(C, t, { yaw, pitch: 0.03 }); C.gg.set(1); wind(C, t, 0.7);
    live(C.p, { smile: 0.15, look: [yaw, 0] }, t, 5);
    const h = C.p.headPos(), k = easeInOut(range(t, 0, D(4)));
    place(c, [h.x + lerp(0.55, 0.45, k), h.y - 0.08, h.z + lerp(0.6, 0.65, k)], [h.x, h.y - 0.12, h.z]); addShake(c, t, 1.2, 6);
    return { exposure: 1.1, bloom: 0.7, dof: { focus: 0.8, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 5: the rotary engine throws castor oil back onto his goggles ============
function s_oil({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const O = oilSpray(160); scene.add(O);
  const c = cam(34), cut = Wd('goggles', 'l6', B(5) + D(5) * 0.7) - B(5) - 0.25;
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.position.y = Math.sin(t * 1.1) * 0.1;
    pose(C, t, { yaw: 0.05, pitch: -0.05 }); C.gg.set(0); wind(C, t);
    C.plane.updateMatrixWorld(true); const eng = V(0, -0.1, 2.0).applyMatrix4(C.plane.matrixWorld), h = C.p.headPos();
    O.update(t, eng, h.clone().add(V(0, 0.02, 0.05)), 1);
    O.visible = t < cut;   // in the goggle close-up the nearest drops would fill the lens as glass blades
    C.gg.oil(clamp(range(t, 0.4, cut + 0.6)));
    live(C.p, { brow: -0.5, look: [0, 0] }, t, 6);
    if (t < cut) { const k = easeInOut(range(t, 0, cut)); place(c, [lerp(0.12, 0.05, k), lerp(0.85, 0.72, k), lerp(2.2, 1.85, k)], [0, 0.38, 0]); addShake(c, t, 3, 7); return { exposure: 1.0, bloom: 0.6 }; }
    const k = easeOut(range(t, cut, D(5))); place(c, [h.x + 0.08, h.y - 0.05, h.z + lerp(0.6, 0.45, k)], [h.x, h.y - 0.07, h.z]); addShake(c, t, 2, 8);
    return { exposure: 1.05, bloom: 0.5, dof: { focus: 0.5, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 6: one wipe with the scarf - his POV through oily goggles, the silk sweeps across, clear sky ============
function ctex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function s_wipe({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane);
  const E = biplane({ enemy: false }); E.scale.setScalar(1); scene.add(E);   // wingman ahead, seen once the lens is clean
  const c = cam(55); scene.add(c);
  // goggle mask: dark leather with two soft round openings
  const mask = new THREE.Mesh(new THREE.PlaneGeometry(0.0315, 0.056), new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, map: ctex(360, 600, (x, w, h) => {
    x.fillStyle = '#120b06'; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'destination-out';
    { const cx = w * 0.5, cy = h * 0.47, r = w * 0.49; x.save(); x.translate(cx, cy); x.scale(1, 1.45); const g = x.createRadialGradient(0, 0, r * 0.82, 0, 0, r); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.beginPath(); x.arc(0, 0, r, 0, 7); x.fill();
    x.globalCompositeOperation = 'source-over'; x.strokeStyle = 'rgba(150,115,60,0.85)'; x.lineWidth = 5; x.beginPath(); x.arc(0, 0, r * 0.97, 0, 7); x.stroke(); x.restore(); } }) }));
  mask.position.set(0, 0, -0.05); mask.renderOrder = 10; c.add(mask);
  const R = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(7);
  const oil = new THREE.Mesh(new THREE.PlaneGeometry(0.0315, 0.056), new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, map: ctex(360, 600, (x, w, h) => {
    x.filter = 'blur(6px)';
    for (let i = 0; i < 70; i++) { const px = R() * w, py = R() * h, rad = 10 + R() * 38; const g = x.createRadialGradient(px, py, 0, px, py, rad);
      g.addColorStop(0, 'rgba(70,44,10,0.85)'); g.addColorStop(0.55, 'rgba(115,76,20,0.5)'); g.addColorStop(1, 'rgba(115,76,20,0)'); x.fillStyle = g; x.fillRect(px - rad, py - rad, rad * 2, rad * 2);
      const len = 40 + R() * 110, lg = x.createLinearGradient(px, py, px, py + len); lg.addColorStop(0, 'rgba(80,52,12,0.55)'); lg.addColorStop(1, 'rgba(80,52,12,0)');
      x.fillStyle = lg; x.beginPath(); x.moveTo(px - rad * 0.35, py); x.lineTo(px + rad * 0.35, py); x.lineTo(px + 1, py + len); x.lineTo(px - 1, py + len); x.fill(); }
    x.filter = 'none'; x.fillStyle = 'rgba(120,85,30,0.25)'; x.fillRect(0, 0, w, h); }) }));
  oil.position.set(0, 0, -0.051); oil.renderOrder = 9; c.add(oil);
  // the silk: a big soft white fold sweeping across right -> left
  const sg = new THREE.PlaneGeometry(0.035, 0.07, 20, 30); { const P = sg.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i); P.setZ(i, Math.sin(x * 160 + y * 40) * 0.003 + Math.sin(y * 90) * 0.002); } sg.computeVertexNormals(); }
  const silkM = new THREE.MeshBasicMaterial({ color: 0xd8d0c2, depthTest: false, side: THREE.DoubleSide, map: ctex(64, 256, (x, w, h) => { for (let i = 0; i < h; i++) { const v = 200 + 40 * Math.sin(i * 0.15) + 15 * Math.sin(i * 0.6); x.fillStyle = `rgb(${v},${v - 6},${v - 16})`; x.fillRect(0, i, w, 1); } }) });
  const silk = new THREE.Mesh(sg, silkM); silk.renderOrder = 11; c.add(silk);
  const w0 = Wd('scarf', 'l7', B(6) + 0.9) - B(6) - 0.35;
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); E.spin(t + 0.2); C.plane.position.y = Math.sin(t * 1.1) * 0.08; C.plane.rotation.z = Math.sin(t * 0.7) * 0.04;
    pose(C, t, { yaw: 0, pitch: 0 }); C.gg.set(0); C.p.root.visible = false;   // POV: we are the pilot
    C.plane.prop.children[0].visible = false;   // a spinning prop reads as a blur disc to the eye, not a frozen blade
    E.position.set(-7 + Math.sin(t * 0.5) * 0.5, 2.5 + Math.sin(t * 0.9) * 0.4, 38); E.rotation.z = Math.sin(t * 0.6) * 0.08;
    C.plane.updateMatrixWorld(true);
    const eye = V(0, 0.3, 0.17).applyMatrix4(C.plane.matrixWorld), fwd = V(0, -0.08, 1).transformDirection(C.plane.matrixWorld);
    c.position.copy(eye); c.up.set(0, 1, 0).applyQuaternion(C.plane.quaternion); c.lookAt(eye.clone().add(fwd)); addShake(c, t, 2.5, 9);
    const sw = easeInOut(clamp((t - w0) / 0.55));
    silk.visible = t > w0 - 0.05 && t < w0 + 0.6; silk.position.set(lerp(0.04, -0.04, sw), 0.004 * Math.sin(sw * 6), -0.045); silk.rotation.z = 0.25 - 0.4 * sw;
    oil.material.opacity = 1 - clamp((sw - 0.15) / 0.6);
    return { exposure: 1.05, bloom: 0.6 };
  } };
}

// ============ 7: just in time - check your six! (whip round, enemy right behind, break hard) ============
function s_six({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const E = biplane({ enemy: true }); scene.add(E); const T = tracers(12); scene.add(T);
  const c = cam(34), cut = Wd('check', 'l8', B(7) + 1.0) - B(7) - 0.05;
  return { scene, camera: c, update(t) {
    streak(t, 55); C.plane.spin(t); E.spin(t);
    const brk = easeInOut(range(t, cut + 0.25, cut + 1.0)); C.plane.rotation.set(0, 0, -1.1 * brk); C.plane.position.set(8 * brk * brk, 0, 0);
    const [yaw, pit] = turn(t, [[0.05, 0.2, 0], [0.35, 1.15, 0.12, 0.35]]); pose(C, t, { yaw, pitch: pit }); C.gg.set(1); wind(C, t, 1.3);
    live(C.p, { wide: range(t, 0.4, 0.6), brow: 0.6 * range(t, 0.4, 0.6), look: [0.9, 0] }, t, 8);
    E.position.set(-1.2, 1.4, -14 + t * 1.2); E.rotation.set(0.05, 0.04, 0.1);
    E.updateMatrixWorld(true); const m = E.muzzle.getWorldPosition(V()), dir = V(0, 0, 1).transformDirection(E.matrixWorld);
    T.fire(t, m, dir, t > cut - 0.35);
    const h = C.p.headPos();
    if (t < cut) { place(c, [h.x + 0.25, h.y + 0.05, h.z + 0.9], [h.x - 0.05, h.y - 0.04, h.z]); addShake(c, t, 2, 10); return { exposure: 1.05, bloom: 0.5, dof: { focus: 0.9, aperture: 0.002, maxblur: 0.01 } }; }
    place(c, [h.x + 0.7, 1.75, h.z + 0.6], [lerp(-1.0, 3, brk), lerp(1.2, 0.4, brk), -12], -0.5 * brk); addShake(c, t, 6 + 6 * brk, 11);
    return { exposure: 1.0, bloom: 0.8, flash: Math.sin(t * 90) > 0.6 && t < cut + 0.8 ? [255, 210, 140, 0.08] : null };
  } };
}

// ============ 8: would you last one mission? ============
function s_end({ makeStage }) {
  const { scene, streak } = skyWorld(makeStage); const C = crew(); scene.add(C.plane); 
  const c = cam(30);
  return { scene, camera: c, update(t) {
    streak(t); C.plane.spin(t); C.plane.rotation.z = Math.sin(t * 0.6) * 0.05; C.plane.position.y = Math.sin(t * 1.1) * 0.1;
    const [yaw, pit] = turn(t, [[0.1, 0.5, 0.05], [0.9, 0.0, 0.0, 0.6]]); pose(C, t, { yaw, pitch: pit }); C.gg.set(1); wind(C, t, 0.8);
    live(C.p, { smile: 0.25 * range(t, 1.0, 1.6), brow: 0.25 * range(t, 1.2, 1.8), look: [yaw, 0] }, t, 9);
    const h = C.p.headPos(), k = easeOut(range(t, 0, D(8)));
    place(c, [h.x + 0.05, h.y - 0.01, h.z + lerp(1.25, 0.85, k)], [h.x, h.y - 0.08, h.z]); addShake(c, t, 1.5, 12);
    return { exposure: 1.08, bloom: 0.5, dof: { focus: 1.0, aperture: 0.0022, maxblur: 0.01 } };
  } };
}

const BUILD = [s_hook, s_enemy, s_scan, s_raw, s_silk, s_oil, s_wipe, s_six, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = { s_hook, s_enemy, s_scan, s_raw, s_silk, s_oil, s_wipe, s_six, s_end };
