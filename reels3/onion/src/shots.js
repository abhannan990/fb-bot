// "Why Onions Make You Cry" — AH CRICKET cooking reel 3, three.js (cast + kitchen + x-ray onion cells + eye cut-away), timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { kitchen, cloud, gauge, TOP, bowl, onion, board, knife, cells, eyeCut, fan, goggles, cheekTears } from './kitchen.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD, VO_END } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B0 = i => BEATS[i][0];
const D = i => BEATS[i][1] - BEATS[i][0];
const W = (word, line, beat, fb = 0) => WORD[`${word}@l${line}`] ?? (B0(beat) + fb);
const at = (w, beat) => w - B0(beat);
// [t0, t1, text, size]
export const LABELS = [
  [W('attack', 2, 1, 1.0), B0(2) - 0.05, 'UNDER ATTACK!', 84],
  [W('chemicals', 3, 2, 1.6), B0(3) - 0.05, '2 CHEMICALS', 86],
  [W('mix', 4, 3, 1.5), B0(4) - 0.05, 'MIX!', 120],
  [W('stinging', 5, 4, 1.2), B0(5) - 0.05, 'STINGING GAS', 82],
  [W('burn', 7, 6, 1.2), B0(7) - 0.05, 'BURN!', 120],
  [W('tears', 8, 7, 1.4), B0(8) - 0.05, 'TEARS', 110],
  [W('more', 9, 8, 1.0), B0(9) - 0.05, 'DULL = MORE GAS', 72],
  [W('sharp', 10, 9, 0.3), B0(10) - 0.05, 'SHARP KNIFE', 86],
  [W('chilling', 11, 10, 0.2), B0(11) - 0.05, 'CHILL IT', 100],
  [W('fan', 12, 11, 0.3), B0(12) - 0.05, 'FAN IT', 104],
  [W('goggles', 13, 12, 2.2), DURATION, 'GOGGLES!', 104],
];


export const GIRL = { kind: 'woman', skin: SKIN.brown, hair: 0x1a0f0a, hairStyle: 'bob', shirt: 0x14a38b, trim: 0xffffff, pants: 0x2b2f3a, shoes: 0xffffff, eyes: 0x3a2414 };
export const GRAN = { kind: 'woman', skin: SKIN.tan, hair: 0xd9d6d2, hairStyle: 'bun', shirt: 0xa22c4e, trim: 0xf2d28a, pants: 0x3a3340, shoes: 0x6b4a33, eyes: 0x3a2414 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function darkSky(scene, top = 0x050608, mid = 0x10141c, hor = 0x1c2433, fl = 0x07090c) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const BRD = V(-0.35, TOP + 0.011, 0.05);       // chopping board on the counter
function kitchenStage(makeStage) {
  const scene = makeStage({ shadowSize: 2.5, sunDir: [-2, 5, 4], sun: 1.6 });
  scene.environmentIntensity = 0.8;
  const k = kitchen(scene, { props: false });
  const fill = new THREE.PointLight(0xfff0dd, 3, 6, 1.5); fill.position.set(-0.3, 2.2, 1.6); scene.add(fill);
  return { scene, k };
}
const person = (scene, o, pos, rotY) => { const p = makePerson(o); p.root.position.copy(pos); p.root.rotation.y = rotY; scene.add(p.root); return p; };
function lab(makeStage) {
  const scene = makeStage({ shadowSize: 1.2, sunDir: [-2, 4, 3], sun: 1.2 });
  darkSky(scene, 0x06121e, 0x0d2a40, 0x1c4a66, 0x081420);
  const rimA = new THREE.PointLight(0xff9a40, 2.5, 3, 1.5); rimA.position.set(-0.6, 0.5, 0.6); scene.add(rimA);
  const rimB = new THREE.PointLight(0x4fa8ff, 2.5, 3, 1.5); rimB.position.set(0.7, 0.3, 0.7); scene.add(rimB);
  scene.traverse(o => { if (o.isMesh && o.geometry.type === 'PlaneGeometry' && Math.abs(o.rotation.x + Math.PI / 2) < 0.01) o.visible = false; });
  return { scene };
}


// chopping rig: board + onion halves + knife in her right hand. chop(t, rate) moves the knife; returns knife tip pos
function choppingSet(scene, who, { dull = false } = {}) {
  const b = board(); b.position.copy(BRD); scene.add(b);
  const o1 = onion(0.045, { half: true }); o1.rotation.set(-Math.PI / 2, Math.PI / 2, 0, 'YXZ'); o1.position.copy(BRD).add(V(0.03, 0.012, 0.0)); scene.add(o1);
  const slices = []; for (let i = 0; i < 5; i++) { const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.04 - i * 0.002, 0.04 - i * 0.002, 0.006, 28), new THREE.MeshStandardMaterial({ color: 0xf3ead0, roughness: 0.35 }));
    sl.rotation.set(0, 0, Math.PI / 2 + 0.25); sl.position.copy(BRD).add(V(-0.035 - i * 0.011, 0.011, 0.0)); sl.castShadow = true; scene.add(sl); slices.push(sl); }
  const k = knife({ dull }); scene.add(k);
  const chop = (t, rate = 3.2, x = -0.045) => {
    const ph = (t * rate) % 1, up = Math.sin(ph * Math.PI) ** 0.7;
    k.rotation.set(0, 0.12, 0);   // blade across the onion (along -z), handle toward her, edge down
    k.position.copy(BRD).add(V(x + 0.02, 0.012 + up * 0.07, 0.11));
    if (who) { who.root.updateMatrixWorld(true); const hp = who.headPos();
      ikArm(who, 'r', k.localToWorld(V(0, 0.02, 0.085)), hp.clone().add(V(-0.4, -0.7, 0.3)), V(0, 1, 0)); who.setHand('r', 'fist');
      ikArm(who, 'l', BRD.clone().add(V(0.12, 0.045, -0.01)), hp.clone().add(V(0.4, -0.7, 0.3)), V(0, 1, 0)); who.setHand('l', 'open'); }
    return up;
  };
  return { b, o1, slices, k, chop };
}
const chopCam = (c, t, k = 0) => { place(c, [0.06 - 0.06 * k, 1.56, -0.33], [BRD.x - 0.02, 1.18 + 0.03 * k, 0.32]); c.fov = 66; };
const lean = (p, t, extra = {}) => relax(p, t, { spine: [0.32, 0, 0], chest: [0.1, 0, 0], neck: [0.3, 0, 0], ...extra });
const gasTint = c => { c.userData.keepTint = true; c.children.forEach(m => m.material.uniforms.uTint.value.setRGB(1.5, 2.6, 0.9)); return c; };

// ============ 0: she chops an onion; ten seconds later, tears ============
function s_chop({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const girl = person(scene, GIRL, V(-0.33, 0, 0.55), Math.PI);
  const C = choppingSet(scene, girl);
  const tr = cheekTears(); girl.head.head.add(tr);
  const c = cam(36); const cut = 1.3;
  return { scene, camera: c, update(t) {
    lean(girl, t); C.chop(t);
    const cry = range(t, cut, cut + 0.4);
    girl.setFace({ look: [0, -0.8 + 0.5 * cry], brow: -0.3 * cry, worry: 0.9 * cry, smile: 0.25 * (1 - cry), jaw: 0.2 * cry * (0.5 + 0.5 * Math.sin(t * 9)), blink: Math.max(blinkAt(t, [0.6]), 0.55 * cry + 0.4 * cry * Math.max(0, Math.sin(t * 7))) });
    tr.userData.update(t, cry);
    const hp = girl.headPos();
    if (t < cut) {   // over the counter: knife, onion, her focused face behind
      const u = easeOut(t / cut);
      chopCam(c, t, u);
      return { dof: { focus: 0.45, aperture: 0.002, maxblur: 0.008 } };
    }
    const u = easeOut(range(t, cut, D(0)));
    place(c, [hp.x + 0.14, hp.y - 0.1, hp.z - 0.72 + u * 0.08], [hp.x, hp.y - 0.08, hp.z]); c.fov = 36;
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}
// ============ 1: not sad - under attack (eyes streaming, fanning her face) ============
function s_attack({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const girl = person(scene, GIRL, V(-0.33, 0, 0.6), Math.PI + 0.15);
  const tr = cheekTears(); girl.head.head.add(tr);
  const gas = gasTint(cloud(10, 'steam', 44)); scene.add(gas);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    relax(girl, t, { spine: [0.05, 0, 0], neck: [-0.15, 0.2 * Math.sin(t * 8), 0] });
    const hp = girl.headPos();
    ikArm(girl, 'r', hp.clone().add(V(-0.12 + 0.05 * Math.sin(t * 18), -0.05, -0.15)), hp.clone().add(V(-0.4, -0.5, 0)), V(0, 1, 0)); girl.setHand('r', 'open');
    girl.setFace({ blink: 0.75 + 0.25 * Math.sin(t * 11), worry: 1, brow: -0.5, jaw: 0.35 + 0.15 * Math.sin(t * 6), o: 0.3, smile: -0.2 });
    tr.userData.update(t, 1);
    gas.position.copy(hp).add(V(-0.12, -0.32, -0.1)); gas.userData.update(t, c, (t * 0.5) % 1, 0.16, 0.08);
    place(c, [hp.x + 0.08, hp.y - 0.06, hp.z - 0.75 + t * 0.06], [hp.x, hp.y - 0.07, hp.z]); c.fov = 36;
    addShake(c, t, 1.2, 2);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}
// ============ 2: every cell is a tiny bomb (x-ray) ============
function s_cells({ makeStage }) {
  const { scene } = lab(makeStage);
  const G = cells(4, 6); G.position.y = 0.5; scene.add(G);
  const o = onion(0.4, { half: true }); o.rotation.x = -Math.PI / 2; o.position.set(0, 0.0, -1.2); o.visible = false; scene.add(o);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    G.userData.update(t, 0, 0);
    const cut = D(2) * 0.5;
    if (t > cut) { const u = easeOut(range(t, cut, D(2))); place(c, [0.12 - 0.08 * u, 0.6, 0.5 - 0.1 * u], [-0.02, 0.55, 0]); c.fov = 44; return { bloom: 0.55 }; }
    const k = easeInOut(t / cut);
    place(c, [lerp(0.35, -0.1, k), lerp(0.9, 0.62, k), lerp(1.8, 1.05, k)], [0, 0.5, 0]); c.fov = 44;
    return { bloom: 0.5 };
  } };
}
// ============ 3: the knife smashes the walls, they mix ============
function s_smash({ makeStage }) {
  const { scene } = lab(makeStage);
  const G = cells(4, 6); G.position.y = 0.5; scene.add(G);
  const k = knife(); k.scale.setScalar(6); scene.add(k);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const u = easeIn(range(t, 0.15, 0.75)), mix = easeOut(range(t, 0.5, 1.6));
    k.rotation.set(0, Math.PI / 2, 0); k.position.set(0.62, lerp(0.95, 0.15, u), 0.2);
    G.userData.update(t, u * 1.1, mix);
    place(c, [0.2, 0.62, 1.55], [0, 0.55, 0]); c.fov = 50;
    if (t > 0.5) addShake(c, t, 3 * Math.exp(-(t - 0.5) * 3), 3);
    return { bloom: 0.55, flash: t > 0.5 && t < 0.56 ? [255, 255, 255, 0.4] : null };
  } };
}
// ============ 4: in seconds they become a stinging gas ============
function s_gas({ makeStage }) {
  const { scene } = lab(makeStage);
  const G = cells(4, 6); G.position.y = 0.5; scene.add(G);
  const puffs = []; for (let i = 0; i < 6; i++) { const p = gasTint(cloud(9, 'steam', 60 + i)); p.position.set((i % 3 - 1) * 0.18, 0.55 + Math.floor(i / 3) * 0.12, 0.1); scene.add(p); puffs.push(p); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    G.userData.update(t, 1.2, 1);
    puffs.forEach((p, i) => p.userData.update(t, c, range(t, 0.1 + i * 0.12, 0.1 + i * 0.12 + 1.6), 0.9, 0.3));
    const k = easeOut(t / D(4));
    place(c, [-0.15, lerp(0.55, 0.85, k), lerp(1.3, 1.6, k)], [0, lerp(0.5, 0.8, k), 0]); c.fov = 46;
    return { bloom: 0.55 };
  } };
}
// ============ 5: it floats up into her eyes ============
function s_float({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const girl = person(scene, GIRL, V(-0.33, 0, 0.55), Math.PI);
  const C = choppingSet(scene, girl);
  const wisps = []; for (let i = 0; i < 3; i++) { const w = gasTint(cloud(10, 'steam', 80 + i)); scene.add(w); wisps.push(w); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    lean(girl, t); C.chop(t, 2.4);
    const hp = girl.headPos(); const k = easeInOut(t / D(5));
    wisps.forEach((w, i) => { const u = range(t, i * 0.25, i * 0.25 + 1.8); w.position.copy(BRD).lerp(hp.clone().add(V(0, -0.04, -0.08)), easeInOut(u)).add(V(0.03 * i, 0.05, 0)); w.userData.update(t, c, Math.min(0.85, u + 0.1), 0.18, 0.08); });
    const hit = range(t, 1.5, 1.9);
    girl.setFace({ look: [0, -0.8 + 0.3 * hit], blink: hit * 0.8, worry: hit, brow: -0.4 * hit });
    const tgt = V(BRD.x, BRD.y, BRD.z).lerp(hp, k);
    place(c, [tgt.x + 0.3, tgt.y + lerp(0.25, -0.08, k), Math.max(-0.3, tgt.z - 0.42)], [tgt.x, tgt.y, tgt.z]); c.fov = 46;
    return { dof: { focus: c.position.distanceTo(tgt), aperture: 0.002, maxblur: 0.01 } };
  } };
}
// ============ 6: eye nerves feel the burn and fire a warning to the brain ============
function s_eye({ makeStage }) {
  const { scene } = lab(makeStage);
  const E = eyeCut(); E.position.y = 0.5; E.rotation.y = -0.5; scene.add(E);
  const hit = gasTint(cloud(12, 'steam', 90)); scene.add(hit);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const sting = easeOut(range(t, 0.4, 0.9)), np = range(t, 1.0, D(6) * 0.5 + 0.9);
    E.userData.update(t, sting, 0, np);
    hit.position.set(-0.05, 0.5, 0.55); hit.userData.update(t, c, range(t, 0.0, 1.4), 0.25, 0.2);
    const cut = D(6) * 0.5;
    if (t > cut) { const u = easeOut(range(t, cut, D(6))); place(c, [0.5 + 0.1 * u, 0.82, 1.0 - 0.15 * u], [0.78, 0.8, -0.05]); c.fov = 50; return { bloom: 0.7 }; }
    const k = easeInOut(t / cut);
    place(c, [lerp(-0.25, 0.1, k), lerp(0.55, 0.65, k), lerp(1.35, 1.5, k)], [lerp(0.02, 0.15, k), 0.56, -0.1]); c.fov = 48;
    if (t > 0.4 && t < 1.2) addShake(c, t, 1.5, 4);
    return { bloom: 0.6 };
  } };
}
// ============ 7: the brain floods the eye with tears -> her crying face ============
function s_tears({ makeStage }) {
  const L = lab(makeStage);
  const E = eyeCut(); E.position.y = 0.5; E.rotation.y = -0.5; L.scene.add(E);
  const c = cam(40);
  const K = kitchenStage(makeStage);
  const girl = person(K.scene, GIRL, V(-0.33, 0, 0.6), Math.PI + 0.1);
  const tr = cheekTears(); girl.head.head.add(tr);
  const cut = at(W('wash', 8, 7, 1.6), 7) - 0.1;
  return { get scene() { return this._s || L.scene; }, camera: c, update(t) {
    if (t < cut) {
      this._s = L.scene; E.userData.update(t, 0.6, easeOut(range(t, 0.1, 0.8)), 1.2);
      place(c, [0.22, 0.62, 1.35], [0.08, 0.55, 0]); c.fov = 46;
      return { bloom: 0.55 };
    }
    this._s = K.scene; const lt = t - cut;
    relax(girl, t, { neck: [0.1, 0.25 * Math.sin(lt * 7), 0] }); const hp = girl.headPos();
    ikArm(girl, 'r', hp.clone().add(V(-0.05, -0.02, -0.12)), hp.clone().add(V(-0.4, -0.5, 0)), V(0, 1, 0)); girl.setHand('r', 'fist');
    girl.setFace({ blink: 0.9, worry: 1, brow: -0.4, jaw: 0.45 + 0.1 * Math.sin(lt * 9), smile: -0.3 });
    tr.userData.update(t, 1.4);
    place(c, [hp.x + 0.12, hp.y - 0.07, hp.z - 0.7], [hp.x, hp.y - 0.07, hp.z]); c.fov = 36;
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.002, maxblur: 0.01 } };
  } };
}
// ============ 8: a dull knife crushes cells -> more gas ============
function s_dull({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const C = choppingSet(scene, null, { dull: true });
  const gas = gasTint(cloud(18, 'steam', 99)); scene.add(gas);
  const sq = []; for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.004, 8, 6), new THREE.MeshPhysicalMaterial({ color: 0xe8f0d0, roughness: 0, transmission: 0.3 })); scene.add(d); sq.push(d); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const ph = (t * 1.6) % 1, press = Math.min(1, ph * 3) * (1 - Math.max(0, ph - 0.7) * 3.3);
    C.k.rotation.set(0, 0.12, 0); C.k.position.copy(BRD).add(V(0.01, 0.06 - press * 0.03, 0.11));
    C.o1.scale.set(1, 1, 1 - 0.25 * press);
    gas.position.copy(BRD).add(V(0.0, 0.04, 0)); gas.userData.update(t, c, (t * 0.55) % 1, 0.3, 0.12);
    sq.forEach((d, i) => { const u = (t * 2 + i / 6) % 1; d.position.copy(BRD).add(V(-0.03 + i * 0.012, 0.03 + u * 0.05, 0.03 + u * 0.03)); d.visible = press > 0.3; });
    place(c, [BRD.x + 0.17, BRD.y + 0.1, BRD.z + 0.2], [BRD.x + 0.01, BRD.y + 0.035, BRD.z]); c.fov = 42;
    return { dof: { focus: 0.28, aperture: 0.003, maxblur: 0.012 } };
  } };
}
// ============ 9: grandma hands over a sharp knife - clean slice ============
function s_sharp({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const gran = person(scene, GRAN, V(-0.02, 0, 0.78), Math.PI - 0.35);
  const girl = person(scene, GIRL, V(-0.4, 0, 0.55), Math.PI + 0.3);
  const k = knife(); scene.add(k);
  const glint = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.06), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, toneMapped: false, depthWrite: false, map: (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); x.fillRect(30, 0, 4, 64); x.fillRect(0, 30, 64, 4); return new THREE.CanvasTexture(cv); })() })); scene.add(glint);
  const c = cam(36);
  return { scene, camera: c, update(t) {
    relax(gran, t, { neck: [0.05, 0.25, 0] }); relax(girl, t, { neck: [0.1, -0.3, 0] });
    const gh = gran.headPos(), mid = gh.clone().add(girl.headPos()).multiplyScalar(0.5);
    const u = easeOut(range(t, 0.1, 0.8));
    k.position.set(lerp(-0.05, -0.17, u), 1.18 + 0.02 * Math.sin(t * 3), lerp(0.55, 0.5, u)); k.rotation.set(-0.2, Math.PI / 2 + 0.3, 0.5);
    ikArm(gran, 'r', k.localToWorld(V(0, 0.02, 0.085)), gh.clone().add(V(0.3, -0.7, 0.3)), V(0, 1, 0)); gran.setHand('r', 'fist');
    gran.setFace({ smile: 0.8, brow: 0.6 + 0.3 * Math.sin(t * 5), look: [-0.4, -0.2], blink: blinkAt(t, [1.1]) });
    girl.setFace({ smile: 0.4 * u, wide: 0.4, brow: 0.6, look: [0.3, -0.3], blink: 0.4 });
    const gl = range(t, 0.9, 1.2) * (1 - range(t, 1.2, 1.5)); glint.position.copy(k.localToWorld(V(0, 0.03, -0.12))); glint.quaternion.copy(c.quaternion); glint.scale.setScalar(0.3 + gl * 2.5); glint.material.opacity = gl;
    place(c, [mid.x, mid.y + 0.02, -0.32], [mid.x, mid.y - 0.12, mid.z]); c.fov = 60;
    return { dof: { focus: c.position.distanceTo(mid), aperture: 0.0015, maxblur: 0.008 } };
  } };
}
// ============ 10: chill it first (ice bowl, frost, gauge drops) ============
function s_chill({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const bw = bowl(); bw.scale.setScalar(1.6); bw.position.copy(BRD).add(V(0.0, -0.01, 0)); scene.add(bw);
  const ice = []; const r = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.02, 0.022), new THREE.MeshPhysicalMaterial({ color: 0xdff4ff, roughness: 0.05, transmission: 0.6, thickness: 0.02, clearcoat: 1 }));
    m.position.copy(BRD).add(V((r() - 0.5) * 0.15, 0.035 + r() * 0.02, (r() - 0.5) * 0.15)); m.rotation.set(r() * 3, r() * 3, r() * 3); scene.add(m); ice.push(m); }
  const o = onion(0.045); o.position.copy(BRD).add(V(0, 0.07, 0)); scene.add(o);
  const frost = cloud(10, 'steam', 120); scene.add(frost);
  const gg = gauge({ max: 30, step: 10, unit: '°C', zones: [[0, 8, '#3fa0e8'], [8, 18, '#3fae5a'], [18, 30, '#f2b21b']] }); gg.scale.setScalar(0.2); gg.position.copy(BRD).add(V(0.1, 0.16, -0.06)); gg.rotation.y = -0.2; scene.add(gg);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.2, D(10) - 0.4));
    o.rotation.y = t * 0.6; o.children[0].material.color.setRGB(lerp(0.79, 0.85, k), lerp(0.54, 0.75, k), lerp(0.23, 0.72, k));
    frost.position.copy(BRD).add(V(0, 0.06, 0)); frost.userData.update(t, c, (t * 0.4) % 1, 0.15, 0.12);
    gg.userData.set(lerp(22, 4, k));
    place(c, [BRD.x + 0.03 + 0.03 * k, BRD.y + 0.2, BRD.z + 0.5 - 0.06 * k], [BRD.x + 0.04, BRD.y + 0.09, BRD.z]); c.fov = 40;
    return { dof: { focus: 0.4, aperture: 0.002, maxblur: 0.008 } };
  } };
}
// ============ 11: a fan blows the gas away from her face ============
function s_fan({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const girl = person(scene, GIRL, V(-0.33, 0, 0.55), Math.PI);
  const C = choppingSet(scene, girl);
  const f = fan(); f.position.set(-0.02, TOP, -0.1); f.rotation.y = -Math.PI / 2 - 0.5; scene.add(f);
  const wisps = []; for (let i = 0; i < 3; i++) { const w = gasTint(cloud(9, 'steam', 130 + i)); scene.add(w); wisps.push(w); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    lean(girl, t); C.chop(t, 3.4); f.userData.update(t);
    wisps.forEach((w, i) => { const u = ((t * 0.7 + i / 3) % 1); w.position.copy(BRD).add(V(-0.05 - u * 0.6, 0.05 + u * 0.12, -0.02)); w.userData.update(t, c, 0.3 + u * 0.6, 0.15, 0.1); });
    girl.setFace({ look: [0, -0.8], smile: 0.6 + 0.1 * Math.sin(t * 4), brow: 0.3, blink: blinkAt(t, [0.9]) });
    chopCam(c, t, 0.5);
    return {};
  } };
}
// ============ 12: or do what grandma does: swimming goggles ============
function s_goggles({ makeStage }) {
  const { scene } = kitchenStage(makeStage);
  const gran = person(scene, GRAN, V(-0.33, 0, 0.55), Math.PI);
  const C = choppingSet(scene, gran);
  const gg = goggles(); gg.position.set(0, 0.112, 0.098); gran.head.head.add(gg);
  const girl = person(scene, GIRL, V(-0.85, 0, 1.0), Math.PI / 2 + 0.6);
  const tr = cheekTears(); girl.head.head.add(tr);
  const c = cam(40);
  const cut = at(W('goggles', 13, 12, 2.2), 12) + 0.25;
  return { scene, camera: c, update(t) {
    lean(gran, t, { neck: [0.25, 0.1 * Math.sin(t * 3), 0.08 * Math.sin(t * 2.4)] }); C.chop(t, 4);
    gran.setFace({ smile: 0.9, brow: 0.5 + 0.4 * Math.max(0, Math.sin(t * 5)), look: [0, -0.5], blink: 0 });
    const lol = range(t, cut - 0.2, cut + 0.1);
    relax(girl, t, { spine: [0.15 * lol * Math.abs(Math.sin(t * 9)), 0, 0], neck: [-0.1 * lol, -0.3, 0] });
    girl.setFace({ smile: 0.3 + 0.65 * lol, jaw: 0.45 * lol * (0.6 + 0.4 * Math.sin(t * 20)), blink: 0.5 * lol, look: [-0.5, -0.2], brow: 0.4 });
    tr.userData.update(t, 0.6);
    const gh = gran.headPos();
    if (t < cut) {   // wide: the reveal, girl in the background
      const k = easeOut(t / cut);
      chopCam(c, t, k);
      return {};
    }
    const u = easeOut(range(t, cut, D(12)));   // close on grandma's goggled grin
    place(c, [gh.x + 0.06, gh.y - 0.14, gh.z - 0.62 + u * 0.06], [gh.x, gh.y - 0.07, gh.z]); c.fov = 36;
    return { dof: { focus: c.position.distanceTo(gh), aperture: 0.002, maxblur: 0.01 } };
  } };
}

const FN = [s_chop, s_attack, s_cells, s_smash, s_gas, s_float, s_eye, s_tears, s_dull, s_sharp, s_chill, s_fan, s_goggles];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 0: [1.3], 2: [D(2) * 0.5], 6: [D(6) * 0.5], 7: [at(W('wash', 8, 7, 1.6), 7) - 0.1], 12: [at(W('goggles', 13, 12, 2.2), 12) + 0.25] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
