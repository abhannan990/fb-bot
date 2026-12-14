// "Why Do Footballers Spit So Much?" — AH FOOTBALL reel, three.js cast + body insides, timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, tubeAlong, fleshMat, heart } from './gumprops.js';
import { sparks, streak } from './props.js';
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
  [w('reason', 'l1', B(0) + 1.8), B(1) - 0.05, 'THERE\'S A REASON', 50],
  [w('fightorflight', 'l2', B(1) + 1.5), B(2) - 0.05, 'FIGHT OR FLIGHT', 56],
  [w('sticky', 'l3', B(2) + 2.0), B(3) - 0.05, 'STICKY SLIME', 70],
  [w('hundred', 'l4', B(3) + 1.6), B(4) - 0.05, '100 L / MIN', 80],
  [w('mucus', 'l5', B(4) + 2.2), B(5) - 0.05, 'MORE MUCUS', 70],
  [B(6) + 0.1, B(7) - 0.05, 'ALMOST IMPOSSIBLE', 50],
  [w('spit', 'l9', B(8) + 0.8), B(9) - 0.05, 'SPIT!', 110],
];


const DEF = { ...player(KIT.red), skin: SKIN.tan, hair: 0x1c120c, hairStyle: 'short', eyes: 0x4a3322 };
const STRIKER = { ...player(KIT.blue), skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', eyes: 0x3a2a1a };
const SUB = { ...player(KIT.red), skin: SKIN.light, hair: 0xb07a2a, hairStyle: 'tousled', eyes: 0x3d6db5 };
const MID = { ...player(KIT.green), skin: SKIN.light, hair: 0x6a3a1a, hairStyle: 'tousled', eyes: 0x2f6a3a };   // the spitter (#8)
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
// living face: periodic blinks, small eye darts, brow micro-motion on top of each shot's expression
function face(p, t, f = {}) {
  const bl = Math.max(f.blink || 0, clamp(1 - Math.abs(((t + 0.7) % 2.6) - 1.3) / 0.07));
  const dart = Math.floor(t * 1.7), dx = Math.sin(dart * 12.9898) * 0.18, dy = Math.sin(dart * 78.233) * 0.08;
  const look = f.look ? [f.look[0] + dx * 0.4, f.look[1] + dy * 0.4] : [dx, dy];
  p.setFace({ ...f, blink: bl, look, brow: (f.brow || 0) + 0.12 * Math.sin(t * 3.1), worry: (f.worry || 0) + 0.08 * Math.max(0, Math.sin(t * 1.9)) });
}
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


// ---------- spit: blobs + strings flying from the mouth, falling with gravity ----------
const goo = new THREE.MeshPhysicalMaterial({ color: 0xf2fbff, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.85, emissive: 0x9fdcff, emissiveIntensity: 0.25 });
function spitJet(scene, n = 18, size = 0.012) {
  const parts = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(size * (0.5 + ((i * 37) % 10) / 10), 14, 10), goo); scene.add(m); parts.push(m); }
  const splat = new THREE.Mesh(new THREE.CircleGeometry(0.05, 24), goo); splat.rotation.x = -Math.PI / 2; scene.add(splat); splat.visible = false;
  const tmp = V();
  // u = seconds since the spit left the mouth; dir = launch velocity (m/s); slow = time scale for slow-mo
  return (u, mouth, dir) => {
    parts.forEach((m, i) => {
      const lag = i * 0.008, tt = u - lag;
      m.visible = tt > 0 && u < 2.5;
      if (!m.visible) return;
      const spread = 1 - i / n * 0.25;
      tmp.copy(dir).multiplyScalar(tt * spread); tmp.y -= 4.9 * tt * tt;
      m.position.copy(mouth).add(tmp);
      if (m.position.y < 0.005) { m.position.y = 0.005; m.scale.set(1.6, 0.25, 1.6); } else m.scale.set(1, 1 + Math.min(2, tt * 4), 1);
      m.lookAt(m.position.clone().add(V(dir.x, dir.y - 9.8 * tt, dir.z)));
    });
    const land = parts[0].position;
    splat.visible = land.y <= 0.006 && u > 0.05; if (splat.visible) { splat.position.set(land.x, 0.004, land.z); splat.scale.setScalar(1 + Math.min(1, u)); }
  };
}
const SPIT_POSE = k => ({ spine: [0.25 * k, 0.35 * k, 0], neck: [0.35 * k, 0.25 * k, 0], head: [0.15 * k, 0.15 * k, 0],
  lSh: [0.2, 0, 0.15], rSh: [0.25, 0, -0.15], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0] });

// ============ 0: a player spits right in front of us, then the close-up ============
function s_open({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
  const jet = spitJet(scene, 22, 0.016);
  const c = cam(34);
  const tS = 0.55, cut = 1.15;
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.1, tS)) * (1 - 0.6 * range(t, tS + 0.4, 1.1));
    pose(d, t, { ...runPose(t * 6, 0.25, 0.1), ...SPIT_POSE(k) }, 0.6);
    d.root.position.set(0, 0, t * 0.6);
    face(d, t, { jaw: t < tS ? 0.1 : 0.25, o: t < tS ? 0.8 * k : 0, puff: t < tS - 0.1 ? 0.7 * k : 0, worry: 0.3, blink: blinkAt(t, [0.2]) });
    const m = d.mouthPos();
    jet((t - tS) * 0.6, m, V(2.4, 1.1, 0.4));
    if (t < cut) {                                              // side 3/4: he turns his head and spits past camera-left
      place(c, [lerp(0.7, 0.55, t), 1.45, lerp(3.4, 3.0, t)], [0.3, 1.3, 0.2]); c.fov = 40;
      return { bloom: 0.6 };
    }
    // close-up: wipes his mouth, looking at us
    const hp = d.headPos();
    const pk = easeOut(range(t, cut, cut + 2.0)); place(c, [hp.x + lerp(0.35, 0.15, pk), hp.y - 0.05, hp.z + lerp(1.15, 0.75, pk)], [hp.x, hp.y - 0.08, hp.z]); c.fov = 32;
    pose(d, t, { ...RELAX, rSh: [-1.6, 0.4, -0.3], rEl: [-1.9, 0, 0], neck: [0.05, 0, 0] }, 0.6);
    face(d, t, { jaw: 0.15, smile: 0.7 * range(t, cut + 0.9, cut + 1.3), brow: -0.2 + 0.6 * range(t, cut + 0.9, cut + 1.3), look: [0, 0], blink: blinkAt(t, [cut + 0.5]) });
    addShake(c, t, 1.2, 4);
    return { bloom: 0.6, dof: { focus: 1.0, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: fight-or-flight: x-ray runner, heart slams, red pulse ============
function s_fight({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
  pose(d, 0, {}); d.setFace({}); d.root.updateMatrixWorld(true);
  toXray(d.root, 0x7fe8ff);
  const h = heart(); h.scale.setScalar(2.2); scene.add(h);
  const rings = []; for (let i = 0; i < 3; i++) { const r = glow(0xff2030, 0.3); scene.add(r); rings.push(r); }
  const glands = [-1, 1].map(s => { const g = glow(0xffb020, 0.06); scene.add(g); return [g, s]; });
  const c = cam(34);
  const tF = at(w('fightorflight', 'l2', B(1) + 1.5), 1);
  return { scene, camera: c, update(t) {
    pose(d, t, runPose(t * 13, 0.9, 0.2), 1);
    d.root.position.z = t * 4.5; d.root.updateMatrixWorld(true);
    const ch = d.j.chest.localToWorld(V(0.03, 0.05, 0.07));
    const beat = Math.pow(Math.max(0, Math.sin(t * (t > tF ? 17 : 11))), 6);
    h.position.copy(ch); h.scale.setScalar(2.2 * (1 + 0.25 * beat));
    rings.forEach((r, i) => { const u = ((t * 1.8) + i / 3) % 1; r.position.copy(ch); r.scale.setScalar(0.3 + u * 1.6); r.material.opacity = (1 - u) * 0.6 * range(t, tF - 0.3, tF); });
    const hp = d.headPos();
    glands.forEach(([g, s]) => { g.position.copy(hp).add(V(s * 0.05, -0.09, 0.03)); g.material.opacity = 0.9 * range(t, tF, tF + 0.3); });
    const k = smooth(t / 2.8);
    place(c, [ch.x + lerp(1.6, 1.0, k), ch.y + 0.15, ch.z + lerp(1.8, 1.2, k)], [ch.x, ch.y + 0.15, ch.z]); c.fov = 38;
    return { bloom: 1.0, flash: [255, 20, 40, 0.22 * beat * range(t, tF, tF + 0.2)] };
  } };
}

// ============ 2: inside the mouth: watery drops shrink, thick white strings stretch ============
function s_mouth({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  scene.background = new THREE.Color(0x2a0508);
  const fm = fleshMat({ side: THREE.BackSide, color: 0xd85a62 });
  const cave = new THREE.Mesh(new THREE.SphereGeometry(1.6, 48, 32), fm); cave.scale.set(1.2, 0.75, 1.6); scene.add(cave);
  const tongue = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), new THREE.MeshPhysicalMaterial({ color: 0xd84a5e, roughness: 0.35, clearcoat: 0.6, emissive: 0x400010, emissiveIntensity: 0.3 })); tongue.scale.set(0.9, 0.35, 1.3); tongue.position.set(0, -0.85, -0.4); scene.add(tongue);
  const toothM = new THREE.MeshPhysicalMaterial({ color: 0xfdfbf2, roughness: 0.25, clearcoat: 1 });
  for (const [y, sg] of [[0.72, -1], [-0.62, 1]]) for (let i = 0; i < 12; i++) {
    const a = (i / 11 - 0.5) * 2.4, th = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.16, 6, 12), toothM);
    th.position.set(Math.sin(a) * 1.05, y * 0.8, 1.0 - (1 - Math.cos(a)) * 1.0); th.rotation.z = 0; scene.add(th);
  }
  const lamp = new THREE.PointLight(0xffd0c0, 4, 8, 1.5); lamp.position.set(0, 0.1, 0.6); scene.add(lamp);
  // watery drops (blue) and thick strings (white, stretchy)
  const wet = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0x8fd8ff, roughness: 0.02, transparent: true, opacity: 0.75, clearcoat: 1, emissive: 0x2a8fd0, emissiveIntensity: 0.4 })); scene.add(m); wet.push(m); }
  const strings = []; for (let i = 0; i < 7; i++) { const s = streak(0xf6f2e8); s.material.blending = THREE.NormalBlending; s.material.opacity = 0.95; scene.add(s); const blob = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), goo); scene.add(blob); strings.push([s, blob]); }
  const c = cam(60);
  const tL = at(w('less', 'l3', B(2) + 0.6), 2), tT = at(w('thick', 'l3', B(2) + 1.6), 2);
  return { scene, camera: c, update(t) {
    const dry = range(t, tL, tL + 0.6), thick = range(t, tT - 0.2, tT + 0.6);
    wet.forEach((m, i) => { const u = ((t * 0.7 + i / 14) % 1); m.position.set(Math.sin(i * 2.1) * 0.8, 0.6 - u * 1.1, -0.5 + Math.cos(i * 1.3) * 0.6); m.scale.setScalar(Math.max(0.001, (1 - dry) * (0.6 + 0.4 * Math.sin(u * Math.PI)))); });
    strings.forEach(([s, b], i) => {
      const x = (i / 6 - 0.5) * 1.4, z = 0.2 + Math.sin(i * 1.9) * 0.4, top = V(x, 0.56, z);
      const L = thick * (0.4 + 0.5 * (0.5 + 0.5 * Math.sin(t * 2.2 + i))) * 1.1;
      const bot = V(x + Math.sin(t * 1.3 + i) * 0.05, 0.56 - L, z);
      s.set(top, bot, 0.012 + 0.012 * thick, 0.95 * thick); b.position.copy(bot); b.scale.setScalar(Math.max(0.001, thick * (0.8 + 0.3 * Math.sin(t * 3 + i))));
    });
    const k = smooth(t / 3);
    place(c, [lerp(0.25, -0.15, k), 0.02, lerp(2.15, 1.55, k)], [0, 0.0, -0.8]); c.fov = 64;
    return { bloom: 0.7 };
  } };
}

// ============ 3: lungs pumping huge air, litres counter ============
function s_lungs({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
  pose(d, 0, {}); d.setFace({}); d.root.updateMatrixWorld(true);
  toXray(d.root, 0x7fe8ff);
  const lm = new THREE.MeshPhysicalMaterial({ color: 0xff8fa8, roughness: 0.4, emissive: 0xc03060, emissiveIntensity: 0.5, transparent: true, opacity: 0.9, clearcoat: 0.6 });
  const lungs = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.07, 32, 24), lm); m.scale.set(0.8, 1.35, 0.7); scene.add(m); return [m, s]; });
  const air = []; for (let i = 0; i < 26; i++) { const s = streak(0x9ff0ff); scene.add(s); air.push(s); }
  const counter = textPlane('0 L', { w: 0.9, h: 0.3, color: '#ffd400', font: '900 150px sans-serif' }); // counter dropped: the yellow 100 L / MIN label says it
  const c = cam(34);
  const tH = at(w('hundred', 'l4', B(3) + 1.6), 3);
  return { scene, camera: c, update(t) {
    pose(d, t, runPose(t * 12, 0.7, 0.2), 1);
    d.root.position.z = t * 3.5; d.root.updateMatrixWorld(true);
    face(d, t, { jaw: 0.6 + 0.25 * Math.sin(t * 14), worry: 0.6 });
    const ch = d.j.chest.localToWorld(V(0, 0.06, 0.02)), m = d.mouthPos();
    const br = 0.5 + 0.5 * Math.sin(t * 9);
    lungs.forEach(([l, s]) => { l.position.copy(ch).add(V(s * 0.075, 0, 0)); l.scale.set(0.8 + 0.25 * br, 1.35 + 0.2 * br, 0.7 + 0.2 * br); });
    air.forEach((s, i) => { const u = ((t * 2.2 + i / 26) % 1), a = i * 2.4;
      const p0 = m.clone().add(V(Math.cos(a) * 0.35 * (1 - u), 0.05 + Math.sin(a) * 0.2 * (1 - u), 0.6 * (1 - u)));
      const p1 = p0.clone().lerp(m, 0.25); s.set(p0, p1, 0.004, 0.8 * Math.sin(u * Math.PI)); });
    const n = Math.round(100 * easeOut(range(t, 0.2, tH + 0.2)));
    if (false) { counter.userData.n = n; counter.material.map.dispose?.(); const tp = textPlane(n + ' L', { w: 0.9, h: 0.3, color: '#ffd400', font: '900 150px sans-serif' }); counter.material.map = tp.material.map; counter.material.needsUpdate = true; }
    const hp = d.headPos();
    
    const k = smooth(t / 2.8);
    place(c, [ch.x + lerp(0.9, 0.7, k), ch.y + 0.15, ch.z + lerp(1.4, 1.0, k)], [ch.x - 0.1, ch.y + 0.18, ch.z]); c.fov = 40;
    return { bloom: 0.9 };
  } };
}

// ============ 4: airway tunnel: dry air rushes past, mucus blobs swell on the walls ============
function s_airway({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  scene.background = new THREE.Color(0x1a0306);
  const pts = []; for (let i = 0; i <= 12; i++) pts.push(V(Math.sin(i * 0.6) * 0.35, Math.cos(i * 0.45) * 0.2, -i * 1.2));
  const tube = tubeAlong(pts, 0.6, fleshMat({ side: THREE.BackSide, color: 0xf08a8a }), 300); scene.add(tube);
  for (let i = 1; i < 40; i++) { const u = i / 40, p = tube.curve.getPointAt(u), tg = tube.curve.getTangentAt(u);
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.58, 0.04, 8, 40), fleshMat({ color: 0xf6b0a0 })); r.position.copy(p); r.lookAt(p.clone().add(tg)); scene.add(r); }
  const mucM = new THREE.MeshPhysicalMaterial({ color: 0xeaf5c8, roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.9, emissive: 0xa0c050, emissiveIntensity: 0.25 });
  const blobs = []; for (let i = 0; i < 70; i++) { const u = 0.04 + (i / 70) * 0.9, p = tube.curve.getPointAt(u), a = i * 2.39;
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), mucM); m.position.copy(p).add(V(Math.cos(a) * 0.5, Math.sin(a) * 0.5, 0)); m.userData.d = (i % 7) / 7; scene.add(m); blobs.push(m); }
  const air = []; for (let i = 0; i < 40; i++) { const s = streak(0xbff6ff); scene.add(s); air.push(s); }
  const lamp = new THREE.PointLight(0xffd8c8, 8, 6, 1.5); scene.add(lamp);
  const c = cam(70);
  const tM = at(w('mucus', 'l5', B(4) + 2.2), 4);
  return { scene, camera: c, update(t, T) {
    const cu = 0.02 + range(t, 0, 3) * 0.35, cp = tube.curve.getPointAt(cu), lk = tube.curve.getPointAt(cu + 0.08);
    c.position.copy(cp); c.up.set(0, 1, 0); c.lookAt(lk); c.fov = 72; lamp.position.copy(cp);
    blobs.forEach(m => { const g = range(t, 0.3 + m.userData.d * 1.2, tM + 0.2); m.scale.setScalar(Math.max(0.001, 0.25 + g * 1.1 + 0.08 * Math.sin(t * 4 + m.userData.d * 9))); });
    air.forEach((s, i) => { const u = ((t * 1.6 + i / 40) % 1), a = i * 1.7, uu = clamp(cu + u * 0.3, 0, 0.99);
      const p = tube.curve.getPointAt(uu).add(V(Math.cos(a) * 0.3, Math.sin(a) * 0.3, 0)), p2 = tube.curve.getPointAt(clamp(uu + 0.03, 0, 0.995)).add(V(Math.cos(a) * 0.3, Math.sin(a) * 0.3, 0));
      s.set(p, p2, 0.006, 0.7 * Math.sin(u * Math.PI)); });
    addShake(c, t, 0.6, 2);
    return { bloom: 0.8 };
  } };
}

// ============ 5/6: gasping, he tries to swallow: x-ray throat, goo ball jams ============
function gaspShot(variant) {
  return function ({ makeStage }) {
    const { scene } = arena(makeStage);
    const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
    const sw = sweat(scene, 6);
    const ballG = new THREE.Mesh(new THREE.SphereGeometry(0.018, 18, 14), goo); scene.add(ballG);
    const gl = glow(0xff3030, 0.12); scene.add(gl);
    const c = cam(32);
    return { scene, camera: c, update(t) {
      const pant = Math.abs(Math.sin(t * 7));
      pose(d, t, { ...TIRED(pant * 0.02), spine: [0.25, 0, 0], neck: [-0.25, 0, 0], head: [-0.15, 0, 0], lSh: [-0.4, 0, 0.2], rSh: [-0.4, 0, -0.2] }, 1);
      const gulp = variant ? 0 : range(t, 0.8, 1.2) * (1 - range(t, 1.4, 1.8));
      face(d, t, { jaw: variant ? 0.55 + 0.3 * pant : (0.55 + 0.3 * pant) * (1 - gulp), puff: gulp * 0.5, worry: 1, brow: 0.6, wide: variant ? 0.6 : gulp, blink: blinkAt(t, [0.4]) });
      const hp = d.headPos(); sw(hp, t);
      const throat = hp.clone().add(V(0, -0.16, 0.035));
      ballG.position.copy(throat).add(V(0, 0.02 * Math.sin(t * 7), 0)); ballG.visible = false;
      gl.position.copy(ballG.position); gl.material.opacity = variant ? 0.8 * (0.6 + 0.4 * Math.sin(t * 12)) : 0;
      if (!variant) { place(c, [hp.x + 0.3, hp.y - 0.12, hp.z + 1.05], [hp.x, hp.y - 0.1, hp.z]); c.fov = 32; addShake(c, t, 1.4, 6); return { bloom: 0.7 }; }
      const k = easeOut(range(t, 0, 0.5));                     // snap in on the jammed throat
      place(c, [hp.x - 0.45, hp.y - 0.02, hp.z + lerp(1.0, 0.75, k)], [hp.x, hp.y - 0.1, hp.z]); c.fov = 30;
      addShake(c, t, 2.2, 8);
      return { bloom: 0.8, flash: [255, 30, 30, 0.25 * Math.max(0, 1 - t / 0.2)] };
    } };
  };
}

// ============ 7/8: slow-mo wind-up, then the spit flies (and lands) ============
function spitShot(fly) {
  return function ({ makeStage }) {
    const { scene } = arena(makeStage);
    const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
    const jet = spitJet(scene, 26, 0.02);
    const c = cam(30);
    return { scene, camera: c, update(t) {
      const slow = 0.35;                                       // slow motion
      const k = fly ? 1 : easeInOut(range(t, 0.2, 2.2));
      pose(d, t * slow, { ...SPIT_POSE(fly ? 1 - 0.4 * range(t, 0.1, 0.6) : -0.6 * k), neck: fly ? [0.4, 0.3, 0] : [-0.35 * k, 0.3, 0] }, 0.3);
      face(d, t, { puff: fly ? Math.max(0, 0.9 - t * 4) : 0.9 * k, o: fly ? Math.max(0, 0.9 - t * 3) : 0.4 * k, jaw: 0.05, brow: 0.3, worry: 0.2 });
      const m = d.mouthPos();
      if (fly) jet(t * slow * 1.4, m, V(2.6, 1.4, 0.5));
      const hp = d.headPos();
      if (!fly) { place(c, [hp.x - 0.45, hp.y - 0.04, hp.z + lerp(1.2, 0.85, k)], [hp.x, hp.y - 0.06, hp.z]); c.fov = 32; return { bloom: 0.6, dof: { focus: 0.8, aperture: 0.002, maxblur: 0.01 } }; }
      if (t > 1.15) {                                          // in-cut: ground level as it splats on the grass
        const u = 0.74, lx = m.x + 2.6 * u, lz = m.z + 0.5 * u;
        place(c, [lx - 0.7, 0.18, lz + 1.0], [lx, 0.05, lz]); c.fov = 38;
        return { bloom: 0.8, dof: { focus: 1.2, aperture: 0.002, maxblur: 0.01 } };
      }
      // low side angle, the spit arcs across frame toward the grass
      place(c, [hp.x + 0.25, 1.15, hp.z + 3.0], [hp.x + 0.35, 1.0, hp.z]); c.fov = 42;
      return { bloom: 0.8 };
    } };
  };
}

// ============ 9: the TV camera catches him: broadcast view zooms in, he notices and grins ============
function s_tv({ makeStage }) {
  const { scene } = arena(makeStage);
  const d = dress(makePerson(MID), KIT.green, '8'); scene.add(d.root);
  const jet = spitJet(scene, 22, 0.016);
  const c = cam(28); scene.add(c);
  // broadcast graphics stuck to the lens: score bug + LIVE + red REC dot
  const bug = textPlane('AH 0 - 0 FC  88:14', { w: 0.5, h: 0.08, color: '#ffffff', bg: 'rgba(10,20,40,0.85)', font: '800 60px sans-serif', px: 1024 });
  bug.position.set(-0.1, 0.66, -1.5); c.add(bug);
  const live = textPlane('● LIVE', { w: 0.2, h: 0.07, color: '#ffffff', bg: '#d8102e', font: '900 70px sans-serif' });
  live.position.set(0.27, 0.66, -1.5); c.add(live);
  [bug, live].forEach(m => { m.material.depthTest = false; m.material.toneMapped = false; m.renderOrder = 10; });
  const tS = 0.45;
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.05, tS)), look = range(t, 1.3, 1.7);
    pose(d, t, { ...SPIT_POSE(k * (1 - range(t, tS + 0.3, 1.1))), ...(t > 1.2 ? { neck: [0, -0.35 * look, 0], head: [0, -0.15 * look, 0] } : {}) }, 0.6);
    face(d, t, { puff: t < tS ? k * 0.7 : 0, jaw: 0.1, smile: 0.9 * range(t, 1.6, 2.0), brow: 0.3 * look, look: [-0.6 * look, 0], blink: blinkAt(t, [2.4]) });
    jet((t - tS) * 0.6, d.mouthPos(), V(2.4, 1.1, 0.4));
    const hp = d.headPos(), z = easeInOut(range(t, 0.9, 1.5));   // TV zoom in once he has spat
    place(c, [hp.x - 1.4, hp.y + 0.1, hp.z + 3.2], [hp.x + 0.25 * (1 - z), hp.y - lerp(0.35, 0.12, z), hp.z]); c.fov = lerp(26, 11, z);
    c.updateProjectionMatrix(); const hh = 1.5 * Math.tan(c.fov * Math.PI / 360), ww = hh * 720 / 1280;   // keep the graphics glued to the frame corners
    bug.scale.setScalar(hh / 0.7); bug.position.set(-ww + 0.03 * hh + 0.25 * hh / 0.7, hh * 0.86, -1.5);
    live.scale.setScalar(hh / 0.7); live.position.set(ww - 0.03 * hh - 0.1 * hh / 0.7, hh * 0.86, -1.5);
    live.material.opacity = 0.7 + 0.3 * Math.sin(t * 8);
    addShake(c, t, 0.5, 11);
    return { bloom: 0.7 };
  } };
}

const FN = [s_open, s_fight, s_mouth, s_lungs, s_airway, gaspShot(false), gaspShot(true), spitShot(false), spitShot(true), s_tv];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 0: [1.15], 8: [1.15] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
