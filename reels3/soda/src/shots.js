// "How Do They Get the Fizz Inside a Soda Can?" — three.js reel (cast + factory + x-ray molecules), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, bubbles } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { conveyor } from './cherryprops.js';
import { sodaCan, xrayCan, co2, h2o, gauge, tyre, tank, foam } from './sodaprops.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (key, i, frac = 0.5) => (WORD[key] != null ? WORD[key] - BEATS[i][0] : D(i) * frac);
const A = (key, i, frac) => BEATS[i][0] + W(key, i, frac);
export const LABELS = [
  [A('sealed@l2', 1, 0.3), BEATS[2][0] - 0.05, 'NO BUBBLES?!', 70],
  [A('flat@l3', 2, 0.6), BEATS[3][0] - 0.05, 'ICE COLD', 80],
  [A('cold@l4', 3, 0.3), BEATS[4][0] - 0.05, 'COLD = MORE GAS', 54],
  [A('carbon@l5', 4, 0.3), BEATS[5][0] - 0.05, 'CO₂ GAS', 80],
  [A('two@l7', 6, 0.5), BEATS[7][0] - 0.05, '2,000 / MINUTE', 60],
  [A('sealed@l8', 7, 0.4), BEATS[8][0] - 0.05, 'SEALED', 84],
  [A('tyre@l9', 8, 0.7), BEATS[9][0] - 0.05, '= CAR TYRE', 74],
  [A('millions@l12', 11, 0.6), BEATS[12][0] - 0.05, 'MILLIONS OF BUBBLES', 46],
];
export const MAN = { kind: 'man', skin: SKIN.dark, hair: 0x111111, hairStyle: 'short', shirt: 0xff7a1a, trim: 0xffffff, pants: 0x2a3550, shoes: 0xffffff, eyes: 0x3a2614 };
export const WORKER = { kind: 'woman', skin: SKIN.light, hair: 0x7a3e12, hairStyle: 'bun', shirt: 0x2bb3a0, trim: 0xffffff, pants: 0x2a3550, shoes: 0x222222, sleeves: 'long', eyes: 0x3d6db5 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function skyCols(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
const RED = s => skyCols(s, 0xb0102a, 0xe8304a, 0xff9aa8, 0xffd0d6);
const FACT = s => skyCols(s, 0x2a6fd0, 0x5aa6ee, 0xcfe8ff, 0xe8eef4);
const DEEP = s => skyCols(s, 0x03081a, 0x08204a, 0x0e3f70, 0x041020);
const ICE = s => skyCols(s, 0x0b3a6a, 0x1f78c0, 0x9fe0ff, 0xd8f4ff);
const SUN = s => skyCols(s, 0xff7a10, 0xffa83a, 0xffe08a, 0xfff0c8);
function lookFrom(c, target, dist, yaw, pitch, fov) { if (fov) c.fov = fov; c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist); c.up.set(0, 1, 0); c.lookAt(target); }
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function floor(scene, color = 0xdfe6ee, size = 30) { const f = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ color, roughness: 0.4 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f); return f; }

// man holding a can in front of his chest; returns can world anchor
function holdCan(p, can, t, lift = 0, top = false) {
  p.root.updateMatrixWorld(true);
  const hp = p.headPos(), tgt = hp.clone().add(V(0.0, -0.38 + lift, 0.28));
  ikArm(p, 'l', tgt.clone().add(V(0.04, -0.02, 0)), hp.clone().add(V(0.6, -0.7, 0)), V(0, 1, 0.2));
  // top=true: right fingers at the back edge of the lid (pulling the tab) so the top of the can stays visible
  ikArm(p, 'r', tgt.clone().add(top ? V(-0.06, 0.06, -0.05) : V(-0.02, 0.1, 0.02)), hp.clone().add(V(-0.6, -0.6, 0)), V(0, 0, 1));
  can.position.copy(tgt).add(V(0, -0.04, 0));
  return tgt;
}

// ============ 0: man cracks open a soda -> fizz ============
function s_open({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); RED(scene);
  const m = makePerson(MAN); scene.add(m.root);
  const can = sodaCan(1.2); scene.add(can);
  const fm = foam(36, 0.012, 3); scene.add(fm);
  const spray = sparks(50, { speed: 0.6, spread: 0.6, gravity: -2, life: 0.6, color: [1, 0.95, 0.85], size: 0.02, seed: 4, dir: V(0, 1, 0.2) }); scene.add(spray);
  const pop = W('open@l1', 0, 0.3) + 0.05;
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const surp = range(t, pop + 0.1, pop + 0.3);
    relax(m, t, { neck: [0.25 - surp * 0.25, 0, 0], spine: [-surp * 0.06, 0, 0] });
    m.setHand('l', 'hold'); m.setHand('r', 'pinch');
    holdCan(m, can, t, 0.1, true);
    can.open(easeOut(range(t, pop - 0.1, pop + 0.05)));
    const top = can.position.clone().add(V(0, can.H, 0));
    fm.position.copy(top); fm.set(easeOut(range(t, pop, pop + 0.9)));
    spray.position.copy(top); spray.update(t - pop);
    m.setFace({ wide: surp, o: surp * 0.5, brow: 0.2 + surp * 0.8, smile: surp * 0.5, look: [0, -0.6 + surp * 0.6], blink: blinkAt(t, [0.3]) });
    const hp = m.headPos(), k = easeOut(t / D(0));
    place(c, [lerp(0.3, 0.12, k), hp.y - 0.1, hp.z + lerp(1.4, 1.2, k)], [hp.x, hp.y - 0.17, hp.z]);
    if (t > pop) addShake(c, t, 2.5 * (1 - range(t, pop, pop + 0.5)), 3);
    return { dof: { focus: c.position.distanceTo(top), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

// ============ 1: x-ray of the sealed can: no bubbles ============
function s_xsealed({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const x = xrayCan(3); scene.add(x);
  const q = glow(0x7fd0ff, 0.0); q.position.set(0, x.H * 0.5, 0); scene.add(q);
  const R = rng(11), hid = [];   // the gas is already there, dissolved: tiny CO2 molecules hiding among the liquid
  for (let i = 0; i < 26; i++) { const m = co2(0.006); const a = R() * 6.28, rr = Math.sqrt(R()) * x.R * 0.8; m.position.set(Math.cos(a) * rr, x.H * (0.06 + R() * 0.78), Math.sin(a) * rr); x.add(m); hid.push([m, R() * 6]); }
  const c = cam(32);
  return { scene, camera: c, update(t) {
    hid.forEach(([m, ph]) => m.rotation.set(t * 2 + ph, ph, t));
    x.rotation.y = t * 0.6; q.scale.setScalar(0.25 + 0.05 * Math.sin(t * 8));
    const k = smooth(t / D(1));
    lookFrom(c, V(0, x.H * 0.5, 0), lerp(0.95, 0.7, k), 0.4 - k * 0.3, 0.12, 34);
    return { bloom: 0.7 };
  } };
}

const icy = (tk) => tk.traverse(o => { if (o.isMesh && o.material.opacity < 1) { o.material = o.material.clone(); o.material.color.set(0xbfe9ff); o.material.emissive = new THREE.Color(0x3aa0e0); o.material.emissiveIntensity = 0.35; o.material.opacity = 0.85; } });
// ============ 2: flat drink, ice cold, in a big tank ============
function s_tank({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); ICE(scene); floor(scene, 0xd8e8f2);
  const tk = tank(1.6, 0.5); scene.add(tk); icy(tk);
  const tk2 = tank(1.6, 0.5); tk2.position.set(1.4, 0, -0.6); scene.add(tk2); icy(tk2);
  const thermo = gauge(0.14, '°C'); thermo.position.set(0, 0.95, 0.51); scene.add(thermo);
  const fr = sparks(60, { speed: 0.15, spread: 1, gravity: -0.05, life: 2, color: [0.8, 0.95, 1], size: 0.03, seed: 5, dir: V(0, -1, 0.3) }); fr.position.set(0, 1.2, 0.6); scene.add(fr);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    thermo.set(lerp(0.6, 0.12, smooth(range(t, 0.2, D(2) - 0.4))));
    fr.update(t % 2);
    const k = smooth(t / D(2));
    place(c, [lerp(-0.7, -0.25, k), lerp(1.3, 1.05, k), lerp(2.8, 1.6, k)], [0.1, 0.95, 0.3]);
    return { bloom: 0.4 };
  } };
}

// ---- molecule world: water molecules + CO2 ----
function molWorld(scene, nW = 60, nC = 24, seed = 3) {
  DEEP(scene); const R = rng(seed);
  const W_ = [], C_ = [];
  for (let i = 0; i < nW; i++) { const m = h2o(0.03); scene.add(m); W_.push([m, V((R() - 0.5) * 1.4, (R() - 0.5) * 1.6, (R() - 0.5) * 0.8), R() * 6]); }
  for (let i = 0; i < nC; i++) { const m = co2(0.025); scene.add(m); C_.push([m, V((R() - 0.5) * 1.3, (R() - 0.5) * 1.4, (R() - 0.5) * 0.7), R() * 6, V((R() - 0.5) * 1.4, 0.9 + R() * 0.5, (R() - 0.5) * 0.6)]); }
  return { W: W_, C: C_ };
}

// ============ 3: cold water can hold more gas (slow molecules, gas slips in) ============
function s_cold({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  const M = molWorld(scene, 70, 20, 4);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const slow = 0.25;    // cold = slow jiggle
    M.W.forEach(([m, p, ph]) => { m.position.set(p.x + Math.sin(t * 3 * slow + ph) * 0.03, p.y + Math.cos(t * 2.6 * slow + ph) * 0.03, p.z); m.rotation.set(ph + t * slow, t * slow, 0); });
    M.C.forEach(([m, p, ph, from], i) => { const u = easeOut(range(t, 0.1 + i * 0.05, 0.9 + i * 0.05)); m.position.lerpVectors(from, p, u); m.rotation.set(t + ph, ph, t * 0.5); });
    const k = smooth(t / D(3));
    place(c, [lerp(0.4, 0.1, k), lerp(0.25, 0.05, k), lerp(2.1, 1.7, k)], [0, 0, 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 4: CO2 pumped in under high pressure (see-through pipe straight down into the tank) ============
function s_pump({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); FACT(scene); floor(scene, 0xe3e9f0);
  const tk = tank(1.6, 0.5); scene.add(tk);
  const TOP = 2.1;
  const pipeM = new THREE.MeshPhysicalMaterial({ color: 0xffd24a, roughness: 0.1, transparent: true, opacity: 0.3, depthWrite: false });
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.4, 32, 1, true), pipeM); pipe.position.set(0, TOP + 0.7, 0); scene.add(pipe);
  const ringM = new THREE.MeshPhysicalMaterial({ color: 0xffc21a, roughness: 0.35, clearcoat: 0.6 });
  [TOP + 0.02, TOP + 0.75, TOP + 1.38].forEach(y => { const rg = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.018, 10, 40), ringM); rg.rotation.x = Math.PI / 2; rg.position.y = y; scene.add(rg); });
  const g = gauge(0.15, 'PRESSURE'); g.position.set(0.25, TOP + 0.5, 0.05); scene.add(g);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.17, 12), ringM); arm.rotation.z = Math.PI / 2; arm.position.set(0.12, TOP + 0.5, 0); scene.add(arm);
  const flow = []; for (let i = 0; i < 20; i++) { const m = co2(0.024); scene.add(m); flow.push(m); }
  const hiss = sparks(40, { speed: 0.5, spread: 0.8, gravity: 0, life: 0.4, color: [0.9, 0.95, 1], size: 0.04, seed: 2, dir: V(0, -1, 0) }); hiss.position.set(0, TOP + 0.05, 0.3); scene.add(hiss);
  const on = W('pumped@l5', 4, 0.5) - 0.2;
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const f = range(t, on, on + 0.3);
    g.set(lerp(0.1, 0.85, easeOut(range(t, on, D(4)))) + Math.sin(t * 30) * 0.01 * f);
    flow.forEach((m, i) => { const u = ((t * 1.4 + i / 20) % 1); m.visible = f > 0; m.position.set(Math.sin(u * 17 + i) * 0.03, TOP + 1.4 - u * 1.4, Math.cos(u * 13 + i) * 0.03); m.rotation.set(t * 4 + i, t * 3, 0); });
    hiss.update(f > 0 ? (t % 0.4) : -1);
    const k = smooth(t / D(4));
    place(c, [lerp(0.5, 0.25, k), lerp(2.9, 2.75, k), lerp(2.4, 1.9, k)], [0.05, lerp(2.45, 2.5, k), 0]);
    addShake(c, t, 0.6 + f * 0.6, 4);
    return {};
  } };
}

// ============ 5: gas squeezed into the liquid (pressure arrows push CO2 down among water) ============
function s_dissolve({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  const M = molWorld(scene, 60, 30, 6);
  const surf = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.2), new THREE.MeshBasicMaterial({ color: 0x4aa8ff, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })); surf.rotation.x = -Math.PI / 2; surf.position.y = 0.82; scene.add(surf);
  const arrows = []; for (let i = 0; i < 5; i++) { const a = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.18, 24), new THREE.MeshBasicMaterial({ color: 0xffe14a, toneMapped: false })); a.rotation.x = Math.PI; scene.add(a); arrows.push(a); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    M.W.forEach(([m, p, ph]) => { m.position.set(p.x + Math.sin(t * 2 + ph) * 0.02, Math.min(0.75, p.y) + Math.cos(t * 1.7 + ph) * 0.02, p.z); m.rotation.set(ph + t * 0.5, t * 0.4, 0); });
    M.C.forEach(([m, p, ph, from], i) => { const u = easeInOut(range(t, 0.15 + i * 0.05, 1.2 + i * 0.05)); m.position.lerpVectors(from.clone().setY(1.1 + (i % 4) * 0.08), p.clone().setY(Math.min(0.7, p.y)), u); m.rotation.set(t * 2 + ph, ph, t); });
    arrows.forEach((a, i) => { const ph = (t * 1.5 + i / 5) % 1; a.position.set((i - 2) * 0.3, 1.12 - ph * 0.25, 0.2); a.scale.setScalar(1 - ph * 0.3); });
    const k = smooth(t / D(5));
    place(c, [lerp(0.6, 0.2, k), lerp(0.9, 0.55, k), lerp(2.2, 1.75, k)], [0, lerp(0.6, 0.45, k), 0]);
    return { bloom: 0.7 };
  } };
}

// ============ 6: cans race past (rotary filler) ============
function s_filler({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); FACT(scene); floor(scene, 0xe3e9f0);
  const table = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.06, 64), new THREE.MeshPhysicalMaterial({ color: 0xc9d1da, metalness: 1, roughness: 0.3 })); table.position.y = 0.9; scene.add(table);
  const ring = new THREE.Group(); ring.position.y = 0.93; scene.add(ring);
  const N = 22; const cans = [];
  for (let i = 0; i < N; i++) { const cn = sodaCan(1.6, i % 2 ? '#e8243c' : '#d81a30'); const a = i / N * Math.PI * 2; cn.position.set(Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62); ring.add(cn); cans.push(cn); }
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.78, 0.78, 0.12, 64), new THREE.MeshPhysicalMaterial({ color: 0xc9d1da, metalness: 1, roughness: 0.3 })); top.position.y = 1.42; scene.add(top);
  const valves = new THREE.Group(); valves.position.y = 1.3; scene.add(valves);
  for (let i = 0; i < N; i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.02, 0.16, 16), new THREE.MeshPhysicalMaterial({ color: 0xdfe4ea, metalness: 1, roughness: 0.2 })); const a = i / N * Math.PI * 2; v.position.set(Math.cos(a) * 0.62, 0, Math.sin(a) * 0.62); valves.add(v); }
  const c = cam(38);
  return { scene, camera: c, update(t) {
    ring.rotation.y = -t * 2.4; valves.rotation.y = ring.rotation.y;
    const k = smooth(t / D(6));
    place(c, [lerp(0.35, 0.05, k), lerp(1.12, 1.05, k), lerp(1.25, 1.05, k)], [0, 1.05, 0.5]);
    addShake(c, t, 1.2, 6);
    return { dof: { focus: 0.55, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 7: lid sealed in a split second ============
function s_seam({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); FACT(scene);
  const cn = sodaCan(4); cn.position.set(0, 0, 0); scene.add(cn);
  const lidPos = cn.lid.position.clone();
  const chuck = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.07, 0.08, 48), new THREE.MeshPhysicalMaterial({ color: 0x8a939c, metalness: 1, roughness: 0.3 })); scene.add(chuck);
  const rollers = [0, 1].map(i => { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.05, 32), new THREE.MeshPhysicalMaterial({ color: 0x5c656e, metalness: 1, roughness: 0.3 })); scene.add(r); return r; });
  const flash = sparks(40, { speed: 0.5, spread: 1, gravity: 0, life: 0.3, color: [1, 1, 0.8], size: 0.05, seed: 3 }); scene.add(flash);
  const seal = W('sealed@l8', 7, 0.35);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const d = easeIn(range(t, 0.05, seal - 0.05));
    cn.lid.position.copy(lidPos).add(V(0, (1 - d) * 0.15, 0));
    chuck.position.set(0, cn.lid.position.y + 0.065 + (1 - d) * 0.05, 0); chuck.rotation.y = t * 30;
    const spin = t > seal ? t * 40 : 0;
    rollers.forEach((r, i) => { const a = spin + i * Math.PI; const rr = lerp(0.24, cn.R * 0.8 + 0.035, easeOut(range(t, seal - 0.05, seal + 0.1))); r.position.set(Math.cos(a) * rr, cn.H - 0.005, Math.sin(a) * rr); });
    flash.position.set(0, cn.H, 0); flash.update(t - seal);
    const k = smooth(t / D(7));
    place(c, [lerp(0.45, 0.3, k), lerp(0.66, 0.6, k), lerp(0.85, 0.7, k)], [0, 0.47, 0]);
    if (t > seal) addShake(c, t, 3 * Math.exp(-(t - seal) * 6), 2);
    return { bloom: 0.4 };
  } };
}

// ============ 8: about as much pressure as a car tyre ============
function s_tyre({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); FACT(scene); floor(scene, 0xe3e9f0);
  const cn = sodaCan(4); cn.position.set(-0.13, 0, 0.35); scene.add(cn);
  const ty = tyre(0.34); ty.position.set(0.14, 0.34, -0.25); scene.add(ty);
  const g1 = gauge(0.11, 'CAN'), g2 = gauge(0.11, 'TYRE'); g1.position.set(-0.13, 0.62, 0.42); g2.position.set(0.16, 0.86, -0.05); scene.add(g1, g2);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    const u = easeOut(range(t, 0.2, 1.4));
    g1.set(0.62 * u + Math.sin(t * 20) * 0.005); g2.set(0.6 * easeOut(range(t, 0.5, 1.7)));
    ty.rotation.z = -t * 0.6;
    const k = smooth(t / D(8));
    place(c, [lerp(-0.2, 0.1, k), lerp(0.7, 0.62, k), lerp(2.3, 2.0, k)], [0, 0.48, 0]);
    return {};
  } };
}

// ============ 9: rock hard (squeeze, no dent) ============
function s_squeeze({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); RED(scene);
  const m = makePerson(MAN); scene.add(m.root);
  const can = sodaCan(1.2); scene.add(can);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const strain = range(t, 0.2, 0.6);
    relax(m, t, { neck: [0.2, 0, 0], spine: [0.05, 0, 0], head: [0, 0, Math.sin(t * 30) * 0.02 * strain] });
    m.setHand('l', 'fist'); m.setHand('r', 'fist');
    holdCan(m, can, t, 0.04);
    can.rotation.z = Math.sin(t * 40) * 0.02 * strain;
    m.setFace({ brow: -0.8 * strain, jaw: 0.05, smile: -0.3 * strain, puff: strain * 0.6, look: [0, -0.5], blink: strain * 0.6 });
    const hp = m.headPos(), k = smooth(t / D(9));
    place(c, [lerp(-0.3, -0.15, k), hp.y - 0.12, hp.z + lerp(1.3, 1.15, k)], [hp.x, hp.y - 0.18, hp.z]);
    addShake(c, t, 0.6 + strain * 1.5, 7);
    return { dof: { focus: c.position.distanceTo(can.position), aperture: 0.0012, maxblur: 0.007 } };
  } };
}

// ============ 10: open -> pressure escapes (macro tab + gauge drops) ============
function s_pop({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); RED(scene);
  const cn = sodaCan(4); scene.add(cn);
  const g = gauge(0.09, 'PRESSURE'); g.position.set(0.2, 0.42, 0.05); g.rotation.y = -0.4; scene.add(g);
  const gas = sparks(70, { speed: 0.7, spread: 0.35, gravity: 0.2, life: 0.6, color: [0.9, 0.95, 1], size: 0.05, seed: 7, dir: V(0, 1, 0) }); scene.add(gas);
  const pop = W('open@l11', 10, 0.35);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    cn.open(easeOut(range(t, pop - 0.15, pop + 0.05)));
    gas.position.set(0, cn.H + 0.01, -cn.R * 0.4); gas.update(t > pop ? ((t - pop) % 0.6) : -1);
    g.set(t < pop ? 0.62 : lerp(0.62, 0.05, easeOut(range(t, pop, pop + 0.8))));
    const k = smooth(t / D(10));
    place(c, [lerp(0.12, 0.05, k), lerp(0.75, 0.68, k), lerp(0.42, 0.36, k)], [0.03, 0.44, 0]);
    if (t > pop) addShake(c, t, 2.5 * Math.exp(-(t - pop) * 4), 2);
    return { bloom: 0.4 };
  } };
}

// ============ 11: gas rushes out as millions of bubbles (x-ray) ============
function s_bubbles({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 }); DEEP(scene);
  const x = xrayCan(3); scene.add(x);
  const bs = [0, 1, 2].map(i => { const b = bubbles(160, { area: x.R * 1.7, rise: x.H * 0.95, size: 0.006 + i * 0.002, color: 0xeaf8ff, seed: 10 + i, life: 0.8 + i * 0.3, y0: 0 }); scene.add(b); return b; });
  const fm = foam(50, 0.03, 5); fm.position.set(0, x.H * 0.92, 0); scene.add(fm);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const k0 = easeOut(range(t, 0, 0.8));
    bs.forEach((b, i) => { b.update(t * (1 + i * 0.3)); b.scale.set(1, 1, 1); b.visible = t > 0.05 * i; });
    fm.set(easeOut(range(t, 0.6, D(11))));
    x.rotation.y = t * 0.4;
    const k = smooth(t / D(11));
    lookFrom(c, V(0, x.H * 0.55, 0), lerp(0.8, 0.62, k), 0.3 - k * 0.4, 0.1, 34);
    void k0;
    return { bloom: 0.9 };
  } };
}

// ============ 12: warm soda explodes ============
function s_warm({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); SUN(scene);
  const m = makePerson(MAN); scene.add(m.root);
  const can = sodaCan(1.2); scene.add(can);
  const fm = foam(60, 0.02, 8); scene.add(fm);
  const spray = sparks(160, { speed: 1.6, spread: 0.45, gravity: -3, life: 0.9, color: [1, 0.97, 0.9], size: 0.035, seed: 9, dir: V(0, 1, 0.35) }); scene.add(spray);
  const splat = foam(30, 0.012, 12); scene.add(splat);   // foam lands on his face
  const boom = W('explodes@l13', 12, 0.35);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    const sh = range(t, boom, boom + 0.15);
    relax(m, t, { neck: [0.2 - sh * 0.35, 0, 0], spine: [-sh * 0.1, 0, 0] });
    m.setHand('l', 'hold'); m.setHand('r', 'pinch');
    holdCan(m, can, t, 0.1, true);
    can.open(easeOut(range(t, boom - 0.12, boom)));
    const top = can.position.clone().add(V(0, can.H, 0));
    fm.position.copy(top); fm.set(easeOut(range(t, boom, boom + 0.6)) * 1.3);
    spray.position.copy(top); spray.update(t > boom ? (t - boom < 1.2 ? (t - boom) % 0.9 : -1) : -1);
    const fp = m.headPos().add(V(0, -0.06, 0.1)); splat.position.copy(fp); splat.set(t > boom + 0.12 ? 0.8 - 0.4 * range(t, boom + 1.3, boom + 3) : 0);
    // face acts the moment: curious -> flinch (eyes squeezed) -> blinks foam away -> stunned -> sheepish grin
    const tb = t - boom;
    const squeeze = tb > 0 ? kf(tb, [[0, 0], [0.08, 1], [0.7, 1], [0.9, 0]]) : 0;
    const stun = tb > 0.8 ? kf(tb, [[0.8, 0], [1.0, 1], [2.2, 1], [2.5, 0.3]]) : 0;
    const grin = tb > 2.2 ? range(tb, 2.2, 2.6) : 0;
    m.setFace({ wide: stun, o: stun * 0.6 + squeeze * 0.3, brow: t < boom ? 0.2 + 0.3 * Math.sin(t * 3) : 0.9 * stun - 0.5 * squeeze, worry: squeeze + stun * 0.5, puff: squeeze * 0.4,
      smile: grin * 0.6 - squeeze * 0.3, jaw: squeeze * 0.1, look: [Math.sin(t * 1.7) * 0.15 * (1 - stun), t < boom ? -0.5 : 0],
      blink: Math.max(squeeze, blinkAt(t, [0.4, boom + 1.3, boom + 1.55, boom + 2.9])) });
    const hp = m.headPos(), k = smooth(t / D(12));
    const wide = t > boom ? 1 : 0;   // in-shot cut on the burst: jump to a wider, lower angle
    place(c, [lerp(0.25, 0.08, k) - wide * 0.35, hp.y - 0.1 - wide * 0.2, hp.z + lerp(1.4, 1.2, k) + wide * 0.35], [hp.x, hp.y - 0.17 + wide * 0.05, hp.z]);
    if (t > boom) addShake(c, t, 3 * Math.exp(-(t - boom) * 2), 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.006 } };
  } };
}

const FN = [s_open, s_xsealed, s_tank, s_cold, s_pump, s_dissolve, s_filler, s_seam, s_tyre, s_squeeze, s_pop, s_bubbles, s_warm];
export const INCUTS = { 2: [D(2) * 0.5], 5: [D(5) * 0.5], 11: [D(11) * 0.45], 12: [W('explodes@l13', 12, 0.35)] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
