// "Why So Many Goals Come in the Last 15 Minutes" — AH FOOTBALL reel, three.js cast + body insides, timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, tubeAlong, fleshMat } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { KIT, player, dress, runPose, pitch, stadium, nightSky, ball, goal, textPlane, ledPanel, fibreBundle, fuelGauge, bottle, brain } from './fbprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0];
const w = (word, line, fb) => WORD[`${word}@${line}`] ?? fb;          // absolute time of a spoken word
const at = (abs, beat) => abs - B(beat);                                 // absolute -> local shot time
// [t0, t1, text, size]
export const LABELS = [
  [w('eightyfifth', 'l1', B(0) + 1.4), B(1) - 0.05, "85'", 96],
  [w('more', 'l2', B(1) + 0.9), B(2) - 0.05, 'MOST GOALS', 70],
  [w('glycogen', 'l4', B(3) + 1.6), B(4) - 0.05, 'GLYCOGEN', 70],
  [w('full', 'l5', B(4) + 1.1), B(5) - 0.05, '100%', 96],
  [w('eleven', 'l6', B(5) + 1.0), B(6) - 0.05, '11 KM', 96],
  [w('two', 'l7', B(6) + 0.9), B(7) - 0.05, '2 LITRES', 80],
  [w('half', 'l8', B(7) + 0.6), B(8) - 0.05, 'HALF EMPTY', 70],
  [w('late', 'l10', B(9) + 1.5), B(10) - 0.05, 'TOO LATE!', 80],
  [w('fresh', 'l11', B(10) + 1.6), B(11) - 0.05, 'FRESH LEGS', 70],
  [w('chaos', 'l12', B(11) + 2.2), B(11) + 4, 'CHAOS!', 96],
];

const DEF = { ...player(KIT.red), skin: SKIN.tan, hair: 0x1c120c, hairStyle: 'short', eyes: 0x4a3322 };
const STRIKER = { ...player(KIT.blue), skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', eyes: 0x3a2a1a };
const SUB = { ...player(KIT.red), skin: SKIN.light, hair: 0xb07a2a, hairStyle: 'tousled', eyes: 0x3d6db5 };
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1, f = 2.2) => Math.sin(t * f) * 0.02 * k;
function pose(p, t, extra = {}, pant = 0) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t, 1 + pant * 3, 2.2 + pant * 4), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function arena(makeStage, opts = {}) {
  const scene = makeStage({ shadowSize: opts.shadow || 4, sunDir: [-8, 14, 9], sun: 2.2 });
  nightSky(scene); pitch(scene); const st = stadium(scene);
  scene.add(new THREE.AmbientLight(0x8fa6c8, 0.25));
  return { scene, st };
}
// bent-over, hands on knees, panting
const TIRED = pant => ({ spine: [0.55, 0, 0], chest: [0.15, 0, 0], neck: [-0.55, 0, 0], head: [-0.15, 0, 0],
  lHip: [-0.45, 0, 0.1], rHip: [-0.45, 0, -0.1], lKn: [0.45, 0, 0], rKn: [0.45, 0, 0], lAn: [-0.05, 0, -0.06], rAn: [-0.05, 0, 0.06],
  lSh: [-0.95, 0, 0.25], rSh: [-0.95, 0, -0.25], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], drop: -0.1 + pant });
// sweat drops that fall from a head
function sweat(scene, n = 10) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xcff4ff, roughness: 0.05, transmission: 0, clearcoat: 1, emissive: 0x4fb8ff, emissiveIntensity: 0.35, transparent: true, opacity: 0.9 });
  const drops = []; for (let i = 0; i < n; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.009, 12, 10), m); d.scale.set(1, 1.5, 1); scene.add(d); drops.push(d); }
  return (head, t) => drops.forEach((d, i) => {
    const ph = (t * 0.9 + i / n) % 1, a = i * 2.39;
    const sd = i % 2 ? 1 : -1; d.position.set(head.x + sd * (0.1 + 0.015 * Math.sin(a)), head.y + 0.05 - ph * 0.3, head.z + 0.03 + 0.03 * Math.cos(a));
    d.visible = ph < 0.85;
  });
}

// ============ 0: 85th minute: defender bent over, gasping ============
function s_tired({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(DEF), KIT.red, '4'); scene.add(d.root);
  const board = ledPanel(3.2, 1.3); board.position.set(-0.9, 2.6, -9); scene.add(board);
  const sw = sweat(scene, 6);
  const b = ball(); b.position.set(3.5, 0.11, -6); scene.add(b);
  const c = cam(30);
  const cut = 1.25;
  return { scene, camera: c, update(t, T) {
    const pant = Math.abs(Math.sin(t * 6.5)) * 0.03;
    pose(d, t, TIRED(pant), 1);
    d.setFace({ jaw: 0.35 + 0.35 * Math.abs(Math.sin(t * 6.5)), worry: 0.9, brow: 0.6, blink: blinkAt(t, [0.7, 2.0]), look: [0, 0.35] });
    const sec = Math.floor(T * 1) % 60;
    board.set([[`AH FC  1 - 1  FC BLUE`, 64], [`85:${String(12 + Math.floor(t)).padStart(2, '0')}`, 150]], ['#ffffff', '#ffd400']);
    const hp = d.headPos(); sw(hp, t);
    b.position.x = 3.5 - t * 2; b.rotation.z = t * 18;
    if (t < cut) {                                              // wide: low behind-the-board angle, push in
      const k = easeOut(t / cut);
      place(c, [lerp(2.7, 2.1, k), 0.8, lerp(3.3, 2.6, k)], [-0.15, 0.95, -0.2]); c.fov = 40;
      return { bloom: 0.6 };
    }
    const k = easeOut(range(t, cut, cut + 1.2));                // close-up on the face, sweat
    place(c, [0.2, hp.y - 0.12, hp.z + lerp(1.05, 0.8, k)], [hp.x, hp.y - 0.06, hp.z]); c.fov = 32;
    addShake(c, t, 1.4, 2);
    return { dof: { focus: 0.6, aperture: 0.002, maxblur: 0.01 }, bloom: 0.6 };
  } };
}

// ============ 1: goals per 15 minutes: bars grow out of the pitch, the last one glows ============
function s_chart({ makeStage }) {
  const { scene } = arena(makeStage);
  const vals = [13, 15, 17, 16, 18, 21];                       // share of goals per 15-min period (%), last = 76-90+
  const names = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"];
  const bars = vals.map((v, i) => {
    const last = i === 5;
    const m = new THREE.MeshPhysicalMaterial({ color: last ? 0xffd400 : 0x2ad3ff, emissive: last ? 0xffb000 : 0x0aa0d0, emissiveIntensity: last ? 0.9 : 0.45, roughness: 0.25, clearcoat: 1 });
    const bar = new THREE.Mesh(new THREE.BoxGeometry(1.1, 1, 1.1), m); bar.castShadow = true; bar.position.set(-6.5 + i * 2.6, 0, 0); scene.add(bar);
    const lab = textPlane(names[i], { w: 2.2, h: 0.55, font: '900 90px sans-serif' }); lab.position.set(bar.position.x, 0.35, 0.9); scene.add(lab);
    const num = textPlane(v + '%', { w: 2.2, h: 0.7, color: last ? '#ffd400' : '#ffffff', font: '900 120px sans-serif' }); scene.add(num);
    return { bar, num, v, last };
  });
  const gl = glow(0xffd400, 9); scene.add(gl);
  const c = cam(40);
  const tLast = at(w('more', 'l2', B(1) + 0.9), 1);
  return { scene, camera: c, update(t) {
    bars.forEach((b, i) => {
      const g = easeOut(range(t, 0.15 + i * 0.12, 0.75 + i * 0.12)) * (b.last ? easeOut(range(t, tLast - 0.2, tLast + 0.35)) * 1.0 + 0 : 1);
      const hgt = Math.max(0.01, (b.v / 21) * 6 * (b.last ? Math.max(g, easeOut(range(t, 0.85, 1.4)) * 0.75) : g));
      b.bar.scale.y = hgt; b.bar.position.y = hgt / 2;
      b.num.position.set(b.bar.position.x, hgt + 0.55, 0); b.num.lookAt(c.position);
    });
    const L = bars[5];
    gl.position.set(L.bar.position.x, L.bar.scale.y, 0); gl.material.opacity = 0.35 + 0.35 * Math.max(0, Math.sin(t * 8)) * range(t, tLast, tLast + 0.3);
    L.bar.material.emissiveIntensity = 0.9 + 0.8 * range(t, tLast, tLast + 0.3) * (0.5 + 0.5 * Math.sin(t * 10));
    const k = smooth(t / 3.2);
    place(c, [lerp(-2.5, 6.0, k), lerp(4.0, 3.6, k), lerp(19, 12.5, k)], [lerp(-2.5, 5.75, k), 3.0, 0]); c.fov = 44;
    return { bloom: 0.8 };
  } };
}

// ============ 2: "Let's look inside your legs": run at the thigh -> dive in ============
function muscleTunnel(scene) {
  const pts = []; for (let i = 0; i <= 12; i++) pts.push(V(Math.sin(i * 0.7) * 0.4, -40, -i * 1.2));
  const fm = fleshMat({ side: THREE.BackSide, color: 0xff7f7f });
  const tube = tubeAlong(pts, 0.55, fm, 300); scene.add(tube);
  for (let i = 1; i < 50; i++) {                                 // striations
    const u = i / 50, p = tube.curve.getPointAt(u), tg = tube.curve.getTangentAt(u);
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.53, 0.03, 8, 40), fm); r.position.copy(p); r.lookAt(p.clone().add(tg)); scene.add(r);
  }
  return tube;
}
function s_dive({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(DEF), KIT.red, '4'); scene.add(d.root);
  const tube = muscleTunnel(scene);
  const lamp = new THREE.PointLight(0xffc0a0, 6, 6, 1.5); scene.add(lamp);
  const pel = []; for (let i = 0; i < 40; i++) { const g = glow(0x7dff4a, 0.25); scene.add(g); pel.push(g); }
  const c = cam(38);
  const T1 = 0.75;
  return { scene, camera: c, update(t) {
    pose(d, t, { ...TIRED(0), spine: [0.1, 0, 0], chest: [0, 0, 0], neck: [0, 0, 0], lHip: [-0.2, 0, 0.06], rHip: [0.1, 0, -0.06], lKn: [0.2, 0, 0], rKn: [0.1, 0, 0], lSh: [0.05, 0, 0.2], rSh: [0.05, 0, -0.2] });
    d.setFace({ jaw: 0.3, worry: 0.6 });
    if (t < T1) {
      d.root.updateMatrixWorld(true);
      const th = d.j.lHip.localToWorld(V(0, -0.3, 0.1));
      const k = easeIn(t / T1);
      place(c, [th.x + lerp(1.1, 0.03, k), th.y + lerp(0.15, 0, k), th.z + lerp(1.3, 0.02, k)], [th.x - 0.04, th.y, th.z - 0.1]); c.fov = 38; c.near = 0.005;
      return { flash: [255, 120, 120, k * k * 0.8], bloom: 0.5 };
    }
    const u = range(t, T1, B(3) - B(2));
    const cu = 0.05 + u * 0.55, cp = tube.curve.getPointAt(cu), lk = tube.curve.getPointAt(cu + 0.06);
    c.position.copy(cp); c.up.set(0, 1, 0); c.lookAt(lk); c.fov = 70; c.near = 0.01; lamp.position.copy(cp);
    pel.forEach((g, i) => { const p = tube.curve.getPointAt(clamp(cu + 0.02 + (i / 40) * 0.4)); g.position.copy(p).add(V(Math.sin(i * 2.3) * 0.35, Math.cos(i * 1.7) * 0.35, 0)); });
    return { bloom: 0.9, flash: [255, 160, 160, Math.max(0, 1 - (t - T1) / 0.15)] };
  } };
}

// ============ 3/4/7: inside the muscle: fibres full of glowing fuel ============
function fibreRoom(scene) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x2a0410); u.mid.value.set(0x5a0c1e); u.horizon.value.set(0x8a1a2c); u.floorC.value.set(0x2a0410);
  scene.environmentIntensity = 0.6;
  const fb = fibreBundle(19, 6); scene.add(fb);
  const lamp = new THREE.PointLight(0xffd0c0, 4, 10, 1.2); lamp.position.set(0, 1.2, 1.5); scene.add(lamp);
  return fb;
}
function s_fuel({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const fb = fibreRoom(scene);
  const c = cam(45);
  const ct = at(w('fuel', 'l4', B(3) + 1.0), 3);
  return { scene, camera: c, update(t) {
    fb.set(1, t);
    fb.fibres.forEach((F, i) => { F.pm.emissiveIntensity = 1.0 + 1.2 * Math.max(0, Math.sin(t * 5 - F.x * 6 - F.y * 4)) * range(t, ct - 0.2, ct + 0.3); });
    if (t < ct) { const k = smooth(t / ct); place(c, [lerp(1.8, 0.9, k), lerp(0.9, 0.5, k), lerp(4, 1.5, k)], [0, 0, -1]); c.fov = 45; }
    else { const k = smooth(range(t, ct, B(4) - B(3))); place(c, [0.12, 0.08, lerp(2.4, -1.2, k)], [0.12, 0.08, -3], 0.2 * k); c.fov = 60; }
    return { bloom: 1.0 };
  } };
}
function s_full({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const fb = fibreRoom(scene); fb.position.z = -2.5; fb.position.x = -0.6;
  const gauge = fuelGauge(); gauge.position.set(0.85, -0.9, 0.4); scene.add(gauge);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const k = easeOut(range(t, 0.1, 1.1));
    fb.set(1, t); gauge.set(k, t); gauge.rotation.y = t * 0.6;
    place(c, [lerp(1.9, 1.4, smooth(t / 1.8)), 0.1, lerp(3.4, 2.8, smooth(t / 1.8))], [0.6, 0, 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 5: 11 km: glowing run trail scribbles the pitch from above ============
function s_trail({ makeStage }) {
  const { scene } = arena(makeStage, { shadow: 40 });
  const pts = [], R = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(7);
  let x = -30, z = 10; for (let i = 0; i < 90; i++) { x = clamp(x + (R() - 0.45) * 18, -48, 30); z = clamp(z + (R() - 0.5) * 16, -30, 30); pts.push(V(x, 0.15, z)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const N = 900, geo = new THREE.TubeGeometry(curve, N, 0.35, 8, false);
  const trail = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); scene.add(trail);
  const head = glow(0xffe14a, 6); scene.add(head);
  const d = dress(makePerson(DEF), KIT.red, '4'); d.root.scale.setScalar(2.2); scene.add(d.root);
  const c = cam(42);
  const tEnd = B(6) - B(5);
  return { scene, camera: c, update(t) {
    const u = easeInOut(range(t, 0.05, tEnd - 0.1));
    geo.setDrawRange(0, Math.floor(u * N) * 8 * 6);
    const p = curve.getPointAt(Math.max(0.001, u)), q = curve.getPointAt(Math.min(1, u + 0.003));
    head.position.copy(p);
    d.root.position.set(p.x, 0, p.z); d.root.rotation.y = Math.atan2(q.x - p.x, q.z - p.z);
    pose(d, t, runPose(t * 16, 1));
    const k = smooth(t / tEnd);
    place(c, [lerp(-10, 0, k), lerp(55, 70, k), lerp(55, 40, k)], [lerp(-14, -6, k), 0, 0]);
    return { bloom: 1.0 };
  } };
}

// ============ 6: two litres of sweat: close-up, sweat pours, bottle drains ============
function s_sweat({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(DEF), KIT.red, '4'); scene.add(d.root);
  const sw = sweat(scene, 8);
  const bt = bottle(); bt.scale.setScalar(0.75); scene.add(bt);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    pose(d, t, { neck: [0.15, 0.2, 0], head: [-0.1, 0, 0], rSh: [-0.2, 0, -0.3], rEl: [-2.2, 0, 0], lSh: [0.05, 0, 0.2] }, 1);
    d.setFace({ jaw: 0.4 + 0.2 * Math.abs(Math.sin(t * 6)), worry: 1, brow: 0.5, blink: blinkAt(t, [1.1]) });
    const hp = d.headPos(); sw(hp, t * 1.6); bt.position.set(0.36, hp.y - 0.62, 0.3);
    bt.set(1 - easeInOut(range(t, 0.25, 1.9))); bt.rotation.y = t * 0.8;
    const k = smooth(t / 2.2);
    place(c, [lerp(0.6, 0.45, k), hp.y - 0.15, lerp(2.2, 1.9, k)], [0.15, hp.y - 0.28, 0.0]);
    addShake(c, t, 1.2, 5);
    return { dof: { focus: 1.0, aperture: 0.0012, maxblur: 0.008 }, bloom: 0.6 };
  } };
}

function s_empty({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const fb = fibreRoom(scene); fb.position.z = -2.5; fb.position.x = -0.6;
  const gauge = fuelGauge(); gauge.position.set(0.5, -0.9, 0.4); scene.add(gauge);
  const c = cam(40);
  const th = at(w('half', 'l8', B(7) + 0.6), 7);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, th - 0.4, th + 0.6));
    fb.set(1 - k * 0.5, t); gauge.set(1 - k * 0.55, t); gauge.rotation.y = 0.3 + t * 0.3;
    place(c, [lerp(-0.6, -0.2, smooth(t / 3)), lerp(0.3, 0.15, smooth(t / 3)), lerp(4.6, 4.0, smooth(t / 3))], [0.3, -0.05, -0.8]);
    addShake(c, t, 1.5 * range(t, th, th + 0.4), 7);
    return { bloom: 1.0, flash: [255, 30, 30, 0.18 * Math.max(0, Math.sin(t * 10)) * k] };
  } };
}

// ============ 8: brain fog: x-ray head, the brain dims, legs slow down ============
function s_brain({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(DEF), KIT.red, '4'); scene.add(d.root);
  pose(d, 0, {}); d.setFace({}); d.root.updateMatrixWorld(true);
  const xr = toXray(d.root, 0x7fe8ff);
  const br = brain(); scene.add(br);
  const fog = []; for (let i = 0; i < 14; i++) { const g = glow(0x9aa4b0, 0.18); g.material.blending = THREE.NormalBlending; scene.add(g); fog.push(g); }
  const c = cam(30);
  const tf = at(w('foggy', 'l9', B(8) + 1.8), 8);
  const ts = at(w('sprint', 'l9', B(8) + 0.4), 8);
  return { scene, camera: c, update(t) {
    const slow = 1 - 0.6 * range(t, ts, ts + 1.0);
    pose(d, t, runPose(t * 13 * slow, 0.75 * slow, 0.15));
    d.root.position.z = t * 3.2 * slow;
    d.root.updateMatrixWorld(true);
    const hp = d.headPos();
    br.position.copy(hp).add(V(0, 0.01, -0.02)); br.rotation.y = 0.4;
    const fogk = range(t, tf - 0.7, tf + 0.3);
    br.set(1 - 0.75 * fogk + 0.1 * Math.sin(t * 9) * fogk);
    fog.forEach((g, i) => { const a = i * 0.45 + t * 0.8; g.position.copy(hp).add(V(Math.cos(a) * 0.09, 0.02 + Math.sin(a * 1.3) * 0.05, Math.sin(a) * 0.09)); g.material.opacity = 0.75 * fogk; });
    const k = smooth(t / 2.6);
    place(c, [hp.x + lerp(0.9, 0.5, k), hp.y + 0.05, hp.z + lerp(0.9, 0.55, k)], [hp.x, hp.y - lerp(0.25, 0.02, k), hp.z]);
    return { bloom: 0.9 };
  } };
}

// ============ 9: a split second too late: striker flies past (slow-mo) ============
function s_late({ makeStage }) {
  const { scene } = arena(makeStage, { shadow: 6 });
  const d = dress(makePerson(DEF), KIT.red, '4'); scene.add(d.root);
  const s = dress(makePerson(STRIKER), KIT.blue, '9'); scene.add(s.root);
  const bl = ball(); scene.add(bl);
  const c = cam(34);
  const tl = at(w('late', 'l10', B(9) + 1.6), 9);
  return { scene, camera: c, update(t) {
    const slow = t < tl - 0.5 ? 1 : 0.35;                         // slow-motion as he goes past
    const tt = t < tl - 0.5 ? t : tl - 0.5 + (t - (tl - 0.5)) * 0.35;
    s.root.position.set(lerp(-0.7, 0.4, range(tt, 0, 2)), 0, lerp(-3.5, 2.8, range(tt, 0, 1.9))); s.root.rotation.y = 0.15;
    pose(s, tt, runPose(tt * 15, 1, 0.3));
    s.setFace({ brow: -0.6, jaw: 0.15, look: [0, -0.2] });
    bl.position.set(s.root.position.x + 0.05, 0.11 + Math.abs(Math.sin(tt * 7.5)) * 0.08, s.root.position.z + 0.55); bl.rotation.x = tt * 20;
    // defender lunges a beat too late
    const lunge = easeOut(range(tt, 0.85, 1.35));
    d.root.position.set(0.35, 0, 0.6); d.root.rotation.y = -1.2;
    pose(d, tt, { spine: [0.3 * lunge, 0, -0.25 * lunge], lHip: [-1.0 * lunge, 0, 0.3 * lunge], lKn: [0.2, 0, 0], rHip: [0.3 * lunge, 0, -0.1], rKn: [0.6 * lunge, 0, 0], lSh: [-0.6 * lunge, 0, 0.6], rSh: [0.3, 0, -0.5], drop: -0.15 * lunge });
    d.setFace({ jaw: 0.4 * lunge, wide: lunge, brow: 0.8 * lunge, worry: 0.8 });
    const k = smooth(t / 2.4);
    place(c, [lerp(2.6, 1.8, k), lerp(0.9, 0.7, k), lerp(3.6, 4.0, k)], [s.root.position.x * 0.5 + 0.2, 0.8, s.root.position.z * 0.6]);
    addShake(c, t, 1.0, 9);
    return { bloom: 0.6, dof: { focus: c.position.distanceTo(s.root.position), aperture: 0.0008, maxblur: 0.006 } };
  } };
}

// ============ 10: fresh legs: sub board, a new player sprints on with full tanks ============
function s_sub({ makeStage }) {
  const { scene } = arena(makeStage);
  const official = makePerson({ kind: 'man', shirt: 0x111111, trim: 0x111111, pants: 0x111111, shoes: 0x111111, skin: SKIN.light, hair: 0x555555 });
  official.root.position.set(-0.9, 0, -0.4); scene.add(official.root);
  const brd = ledPanel(0.9, 0.55, 360); scene.add(brd);
  const sub = dress(makePerson(SUB), KIT.red, '17'); scene.add(sub.root);
  const legGlow = [glow(0x7dff4a, 0.5), glow(0x7dff4a, 0.5)]; legGlow.forEach(g => scene.add(g));
  const c = cam(34);
  const cut = at(w('fresh', 'l11', B(10) + 1.4), 10) - 0.35;
  return { scene, camera: c, update(t) {
    pose(official, t, { lSh: [-2.6, 0, 0.25], rSh: [-2.6, 0, -0.25], lEl: [-0.2, 0, 0], rEl: [-0.2, 0, 0] });
    official.setFace({ blink: blinkAt(t, [0.8]) });
    official.root.updateMatrixWorld(true);
    const hl = official.j.lWr.getWorldPosition(V()), hr = official.j.rWr.getWorldPosition(V());
    brd.position.copy(hl).add(hr).multiplyScalar(0.5).add(V(0, 0.22, 0.05));
    brd.set([['4', 120], ['17', 120]], ['#ff3b3b', '#3bff6a']);
    const run = range(t, 0.25, 10);
    sub.root.position.set(lerp(0.6, 0.2, run), 0, lerp(-0.6, 6, run * 1.0)); sub.root.rotation.y = 0;
    pose(sub, t, runPose(t * 14, t > 0.25 ? 1 : 0.2, 0.3));
    sub.setFace({ smile: 0.6, brow: -0.2, blink: blinkAt(t, [1.5]) });
    sub.root.updateMatrixWorld(true);
    legGlow[0].position.copy(sub.j.lKn.getWorldPosition(V())); legGlow[1].position.copy(sub.j.rKn.getWorldPosition(V()));
    legGlow.forEach(g => { g.material.opacity = 0.5 + 0.4 * Math.sin(t * 12); });
    if (t < cut) { place(c, [0.6, 1.4, 3.4], [-0.75, 1.75, -0.4]); c.fov = 36; return { bloom: 0.7 }; }
    const sp = sub.root.position;
    place(c, [sp.x + 0.9, 1.2, sp.z + 3.6 - range(t, cut, cut + 1.5) * 0.6], [sp.x, 1.05, sp.z]); c.fov = 36;
    addShake(c, t, 1.3, 11);
    return { bloom: 0.8 };
  } };
}

// ============ 11: chaos: late winner, the net bulges, the crowd explodes ============
function s_goal({ makeStage }) {
  const { scene, st } = arena(makeStage, { shadow: 8 });
  const gl = goal(); gl.position.set(0, 0, -5); scene.add(gl);
  const bl = ball(); scene.add(bl);
  const kp = makePerson({ kind: 'man', shirt: 0x15e07a, trim: 0x111111, pants: 0x15e07a, shoes: 0x111111, skin: SKIN.light, hair: 0x2a1a10, sleeves: 'long' });
  kp.root.position.set(-1.2, 0, -4.4); scene.add(kp.root);
  const sc = dress(makePerson(SUB), KIT.red, '17'); sc.root.position.set(1.2, 0, 6); sc.root.rotation.y = Math.PI; scene.add(sc.root);
  const conf = sparks(160, { speed: 6, spread: 3, gravity: -3, life: 2.2, color: [1, 0.85, 0.2], size: 0.05, seed: 4, dir: V(0, 1, 0.3) });
  conf.position.set(2.6, 2.0, -5.6); scene.add(conf);
  const c = cam(36);
  const T = 0.55;                                              // ball hits the net
  return { scene, camera: c, update(t) {
    const u = range(t, 0, T);
    const p0 = V(1.0, 0.3, 10), p1 = V(2.6, 2.0, -5.6);
    bl.position.lerpVectors(p0, p1, u); bl.position.y += Math.sin(u * Math.PI) * 0.8; bl.rotation.set(t * 25, t * 9, 0);
    const hit = range(t, T, T + 0.15), back = range(t, T + 0.15, T + 0.9);
    if (t > T) bl.position.set(2.6, 2.0 - back * 1.9, -5.6 - 0.6 * hit + 0.3 * back);
    gl.bulge(2.6, 2.0, 0.9 * hit * (1 - back * 0.7));
    const dive = easeOut(range(t, T - 0.35, T + 0.1));
    kp.root.rotation.z = -1.2 * dive; kp.root.position.set(-1.2 + 2.4 * dive, 0.15 + Math.sin(dive * Math.PI) * 0.5, -4.4);
    pose(kp, t, { lSh: [-2.6, 0, 0.3], rSh: [-2.6, 0, -0.3], lEl: [-0.1, 0, 0], rEl: [-0.1, 0, 0] });
    kp.setFace({ wide: 1, jaw: 0.5 });
    // scorer runs off celebrating
    const cel = range(t, T + 0.3, 5);
    sc.root.position.set(1.2 + cel * 2, 0, 6 - cel * 1); sc.root.rotation.y = Math.PI * 0.75;
    pose(sc, t, { ...runPose(t * 14, 0.9, 0.1), lSh: [-2.9, 0, 0.5], rSh: [-2.9, 0, -0.5], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0] });
    sc.setFace({ smile: 1, jaw: 0.8, wide: 0.6, brow: 0.6 });
    if (conf.update) conf.update(Math.max(0, t - T - 0.1));
    st.lights.forEach((l, i) => { l.material.opacity = 0.7 + 0.3 * Math.max(0, Math.sin(t * 14 + i)) * range(t, T, T + 0.2); });
    if (t < T + 0.9) {                                        // behind the goal, net in the face
      place(c, [3.4, 1.7, -8.8], [1.5, 1.4, 2]); c.fov = 40;
      addShake(c, t, 5 * hit * (1 - back), 3);
      return { bloom: 0.9, flash: [255, 255, 255, 0.5 * Math.max(0, 1 - Math.abs(t - T) / 0.08)] };
    }
    const sp = sc.root.position, k = smooth(range(t, T + 0.9, 3.2));
    place(c, [sp.x - 1.5, 1.2 + k * 0.3, sp.z - 3.4], [sp.x, 1.45, sp.z]); c.fov = 38;
    addShake(c, t, 1.4, 13);
    return { bloom: 1.0 };
  } };
}

const FN = [s_tired, s_chart, s_dive, s_fuel, s_full, s_trail, s_sweat, s_empty, s_brain, s_late, s_sub, s_goal];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = {
  0: [1.25], 2: [0.75], 3: [at(w('fuel', 'l4', B(3) + 1.0), 3)],
  10: [at(w('fresh', 'l11', B(10) + 1.4), 10) - 0.35], 11: [0.55 + 0.9],
};
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
