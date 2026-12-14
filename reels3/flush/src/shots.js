// "The Submarine That Was Sunk by Its Own Toilet" (U-1206, April 1945) - Military reel, steel-and-practical-lights look
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { sea } from './stripeprops.js';
import { godRays, softTex } from './onodaprops.js';
import { gauge, hull, toiletRig, batteries, waterJet, haze, motes, uboat, rafPlane, bomb, splash, cagedBulb, valveWheel, subCap, woolCap, SUBCREW, OVERALLS, STEEL } from './subprops.js';
import { sparks } from './props.js';
import { glow } from './gumprops.js';
import { lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.4, DURATION - 0.01, DURATION, DURATION + 1]];
const W = (w, line, fb = 0) => WORD[`${w}@l${line}`] ?? fb;
const at = (w, line, beat) => W(w, line, BEATS[beat][0] + 0.5) - BEATS[beat][0];
const LEN = i => BEATS[i][1] - BEATS[i][0];
export const LABELS = [
  [W('sunk', 1, 1.5), BEATS[0][1], 'SUNK BY A TOILET', 52],
  [W('metres', 2, 4.3), BEATS[1][1], '60 M DEEP', 64],
  [W('order', 3, 7.5), BEATS[2][1], '1 → 2 → 3', 64],
  [W('wrong', 5, 10.6), BEATS[4][1], 'WRONG VALVE', 60],
  [W('batteries', 7, 15.0), BEATS[6][1] - 0.2, 'BATTERIES', 60],
  [W('chlorine', 8, 17.2), BEATS[7][1], 'CHLORINE GAS', 58],
  [W('drown', 11, 26.0), BEATS[10][1], '3 DROWNED · 46 CAPTURED', 34],
  [W('valve', 13, 31.0), DURATION - 0.2, 'WHICH VALVE?', 64],
];

// ---------- motion: anticipation -> move -> overshoot -> settle ----------
const backOut = (v, s = 1.4) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
// u 0..1 over the whole action: small wind-up back (first 22%), then overshoot and settle
function antic(u, back = 0.12, s = 1.4) { u = clamp(u); if (u < 0.22) return -back * Math.sin(u / 0.22 * Math.PI * 0.5) ** 2; const v = (u - 0.22) / 0.78; return lerp(-back, 1, backOut(v, s)) ; }
const camEase = (u) => backOut(u, 0.6);   // camera pushes land with a small settle

function live(f, t, seed = 0, k = 1) {
  const step = Math.floor(t * 2.2 + seed), fr = t * 2.2 + seed - step;
  const h = n => (Math.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1;
  const ease = Math.min(1, fr / 0.12);
  const lx = lerp(h(step - 1) * 0.8, h(step) * 0.8, ease), ly = lerp(h(step + 7) * 0.3, h(step + 8) * 0.3, ease);
  const look = f.look || [0, 0];
  const blinkPh = (t + seed * 0.37) % 1.5;
  return { ...f,
    look: [look[0] + lx * k, look[1] + ly * k],
    brow: (f.brow || 0) + 0.25 * k * Math.max(0, Math.sin(t * 3.1 + seed)) ** 3,
    worry: (f.worry || 0) + 0.15 * k * Math.sin(t * 1.7 + seed),
    jaw: (f.jaw || 0) + 0.03 * k * (0.5 + 0.5 * Math.sin(t * 4.0 + seed)),
    blink: Math.max(f.blink || 0, clamp(1 - Math.abs(blinkPh - 0.8) / 0.07)),
  };
}
const breathe = t => Math.sin(t * 2.4) * 0.02;
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function bigCam(fov = 35) { const c = cam(fov); c.near = 0.05; c.far = 6000; return c; }
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }

// cast: commander (white cap), engineer (overalls, wool cap), crewmen
function captain() { const p = makePerson({ ...SUBCREW, skin: SKIN.light, eyes: 0x3d6db5, hair: 0x6a4a2a }); subCap(p, 0xf2f2ee); return p; }
function engineer() { const p = makePerson({ ...OVERALLS, skin: SKIN.light, eyes: 0x4a3322, hair: 0x2a1a10 }); woolCap(p, 0x2a2c34); return p; }
function crewman(i) { const p = makePerson({ ...SUBCREW, skin: [SKIN.light, SKIN.tan, SKIN.light, SKIN.tan][i % 4], eyes: 0x3d4a5a, hair: 0x2a1a10 }); woolCap(p, [0x2a2c34, 0x3a2a24, 0x24303a, 0x2a2c34][i % 4]); return p; }

// interior stage: dark, lit only by the hull's caged bulbs (+ alarms)
function subStage(makeStage, { bulbs = 1, red = 0 } = {}) {
  const scene = makeStage({ shadowSize: 4, sunDir: [0, 10, 0], sun: 0.0 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.intensity = 0.16; h.color.set(0x8fb0c0); h.groundColor.set(0x202428); });
  scene.children.filter(o => o.isDirectionalLight).forEach(l => { l.intensity = l === scene.userData.key ? 0 : 0.15; });
  scene.environmentIntensity = 0.35;
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x050708); u.mid.value.set(0x0a0d10); u.horizon.value.set(0x101418); u.floorC.value.set(0x080a0c);
  const H = hull({}); scene.add(H);
  const M = motes(); M.position.y = 0.2; scene.add(M);
  scene.fog = new THREE.Fog(0x0c1114, 3, 11);
  const setLights = (t, warm, alarm) => {
    H.bulbs.forEach((b, i) => b.set(warm * (0.92 + 0.08 * Math.sin(t * 23 + i * 3) * Math.sin(t * 7 + i))));
    H.alarms.forEach(a => a.set(alarm * (0.5 + 0.5 * Math.max(0, Math.sin(t * 9))) * 3.5));
  };
  setLights(0, bulbs, red);
  return { scene, H, M, setLights };
}
// underwater stage: deep blue-green, rays from above
function deepStage(makeStage, { depth = 60 } = {}) {
  const scene = makeStage({ shadowSize: 40, sunDir: [-10, 60, 10], sun: 1.0 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.intensity = 0.5; h.color.set(0x5fa8b8); h.groundColor.set(0x0a1a22); });
  scene.userData.key.color.set(0x9fd8e0);
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x2a7a8a); u.mid.value.set(0x0f3a48); u.horizon.value.set(0x0a2a36); u.floorC.value.set(0x041218);
  scene.fog = new THREE.FogExp2(0x0b3340, 0.012);
  const rays = godRays(10, 7, { color: 0x9fe8f0, opacity: 0.12, spread: 80, h: 120 }); rays.position.y = -40; scene.add(rays);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), new THREE.MeshStandardMaterial({ color: 0x2a3a34, roughness: 1 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -depth; scene.add(floor);
  // drifting particles (marine snow)
  const n = 500, pos = new Float32Array(n * 3), r = rng(4), base = [];
  for (let i = 0; i < n; i++) base.push([(r() - 0.5) * 80, (r() - 0.5) * 50, (r() - 0.5) * 120]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const snow = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.12, color: 0xcfeef0, transparent: true, opacity: 0.55, depthWrite: false })); snow.frustumCulled = false; scene.add(snow);
  const tick = (t, c) => { rays.face(c); base.forEach(([x, y, z], i) => pos.set([c.position.x + x, c.position.y + y - ((t * 0.4) % 50), c.position.z + z], i * 3)); geo.attributes.position.needsUpdate = true; };
  return { scene, rays, tick };
}
function bubbles(n = 80, seed = 3) {
  const r = rng(seed), g = new THREE.Group(), m = new THREE.MeshPhysicalMaterial({ color: 0xe8fbff, roughness: 0.05, transparent: true, opacity: 0.5, clearcoat: 1 });
  const S = []; for (let i = 0; i < n; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.08 + r() * 0.2, 10, 8), m); g.add(b); S.push([b, r(), r(), r()]); }
  g.update = (t, k = 1) => S.forEach(([b, a, c, d]) => { const ph = (t * 0.6 + a) % 1; b.position.set((c - 0.5) * 4 + Math.sin(t * 3 + a * 9) * 0.3, ph * 14, (d - 0.5) * 10); b.visible = k > 0 && ph < 0.95; b.scale.setScalar(0.6 + ph); });
  return g;
}

// ============ 0: hook - a steel toilet in red light, water gurgling; then the U-boat in the deep ============
function s_hook({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 0.3, red: 0 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const spot = cagedBulb(0xff3a2a, 4.0, 3); spot.position.set(0.5, 1.9, -1.4); S.scene.add(spot);
  const D = deepStage(makeStage); const U = uboat(); D.scene.add(U); const bub = bubbles(60); bub.position.set(0, 2, 5); D.scene.add(bub);
  const c = cam(34), c2 = bigCam(40); const cut = at('sunk', 1, 0) - 0.15;
  return { scene: S.scene, camera: c, update(t) {
    if (t >= cut) {   // swap to the exterior
      this.scene = D.scene; this.camera = c2;
      const k = camEase(range(t, cut, LEN(0)));
      U.position.set(0, 0, (t - cut) * 4); U.rotation.z = Math.sin(t * 0.6) * 0.03;
      bub.update(t, 1);
      place(c2, [lerp(-30, -18, k), lerp(-2, 3, k), U.position.z + lerp(34, 22, k)], [0, 2, U.position.z - 4]);
      addShake(c2, t, 2.5, 2); D.tick(t, c2);
      return { exposure: 1.1 };
    }
    this.scene = S.scene; this.camera = c;
    S.setLights(t, 0.3, 0); spot.set(0.85 + 0.15 * Math.sin(t * 13));
    T.water.position.y = 0.7 + Math.sin(t * 9) * 0.01; S.M.update(t);
    const k = camEase(range(t, 0, cut));
    place(c, [lerp(1.0, 0.75, k), lerp(1.05, 1.0, k), -2.0 + lerp(1.9, 1.4, k)], [0, 0.95, -2.1]); c.fov = 40;
    addShake(c, t, 1.3, 1);
    return { exposure: 1.15, dof: { focus: 1.6, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 1: April 1945, hunting 60 m under the sea off Scotland ============
function s_hunt({ makeStage }) {
  const D = deepStage(makeStage); const U = uboat(); D.scene.add(U);
  const ping = new THREE.Mesh(new THREE.RingGeometry(0.95, 1, 64), new THREE.MeshBasicMaterial({ color: 0x9ff0ff, transparent: true, opacity: 0, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false })); D.scene.add(ping);
  const c = bigCam(38);
  const G = subStage(makeStage, { bulbs: 1 }); const gg = gauge(0.22); gg.position.set(0, 1.4, -1.2); G.scene.add(gg);
  const gl = cagedBulb(0xffd8a0, 2.5, 3); gl.position.set(0.35, 1.75, -0.7); G.scene.add(gl);
  const c2 = cam(30); const gc = at('sixty', 2, 1) - 0.15;
  return { scene: D.scene, camera: c, update(t) {
    if (t > gc) { this.scene = G.scene; this.camera = c2; G.setLights(t, 0.8, 0); gl.set(1); G.M.update(t);
      gg.set(0.1 + 0.5 * antic(range(t, gc + 0.05, gc + 0.9), 0.1, 2.2));   // needle winds back, swings to 60 m, overshoots, settles
      const k = camEase(range(t, gc, LEN(1))); place(c2, [lerp(0.35, 0.15, k), 1.47, -1.2 + lerp(2.0, 1.6, k)], [0, 1.4, -1.2]);
      addShake(c2, t, 0.8, 30); return { exposure: 1.15, bloom: 0.8, dof: { focus: 1.2, aperture: 0.002, maxblur: 0.01 } }; }
    this.scene = D.scene; this.camera = c;
    U.position.set(0, -4, t * 5); U.rotation.z = Math.sin(t * 0.7) * 0.02;
    const ph = (t * 0.7) % 1; ping.position.set(0, -2, U.position.z + 12); ping.scale.setScalar(2 + ph * 26); ping.material.opacity = 0.5 * (1 - ph);
    const k = camEase(range(t, 0, LEN(1)));
    place(c, [lerp(30, 40, k), lerp(-10, -2, k), U.position.z + lerp(80, 50, k)], [0, -3, U.position.z]); c.fov = 40;
    addShake(c, t, 2, 3); D.tick(t, c);
    return { exposure: 1.1 };
  } };
}

// ============ 2: the new deep-water toilet: valves in the right order ============
function s_toilet({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 1 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const lamp = cagedBulb(0xffd8a0, 3.0, 3); lamp.position.set(0.0, 1.95, -1.6); S.scene.add(lamp);
  const c = cam(32); const order = at('order', 3, 2);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.7, 0); lamp.set(1); S.M.update(t);
    // numbers pulse in sequence 1-2-3; each valve turns with wind-up + overshoot
    const ev = at('every', 3, 2); T.valves.forEach((v, i) => { const t0 = ev + i * 0.45; v.rotation.z = antic(range(t, t0, t0 + 0.5)) * Math.PI * 0.75; T.nums[i].scale.setScalar(1 + 0.4 * Math.max(0, 1 - Math.abs(t - t0 - 0.25) * 4)); });
    const k = camEase(range(t, 0, 1.4));
    const bt = at('but', 3, 2) - 0.1; if (t < bt) { const k0 = camEase(range(t, 0, bt)); place(c, [lerp(1.4, 1.0, k0), lerp(1.1, 1.3, k0), -2.0 + lerp(2.0, 1.5, k0)], [0, 1.1, -2.1]); c.fov = 40; }
    else if (t < order - 0.3) { const k1 = camEase(range(t, bt, order)); place(c, [lerp(-0.6, -0.4, k1), lerp(1.65, 1.62, k1), -2.0 + lerp(1.3, 1.1, k1)], [0, 1.52, -2.2]); c.fov = 40; }
    else { const k2 = camEase(range(t, order - 0.3, LEN(2))); place(c, [lerp(-0.15, -0.05, k2), 1.6, -2.0 + lerp(0.95, 0.75, k2)], [0, 1.55, -2.27]); c.fov = 36; }
    addShake(c, t, 1, 4);
    return { exposure: 1.15, dof: { focus: 0.8, aperture: 0.003, maxblur: 0.01 } };
  } };
}

// ============ 3: the captain uses it, something goes wrong ============
function s_captain({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 1 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const lamp = cagedBulb(0xffd8a0, 3.0, 3); lamp.position.set(0.55, 2.05, -0.5); S.scene.add(lamp);
  const p = captain(); p.root.position.set(0.05, 0, -1.25); p.root.rotation.y = Math.PI; S.scene.add(p.root);   // facing the panel
  const wrong = at('wrong', 4, 3);
  const c = cam(32);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.7, 0); lamp.set(1); S.M.update(t);
    // reach to valve 2: wind-up then turn; at "wrong" the valve snaps back and he flinches
    const reach = antic(range(t, 0.2, 1.0), 0.15);
    const tgt = T.valves[1].getWorldPosition(V()).add(V(0, 0, 0.06));
    relax(p, t, { neck: [0.15, 0, 0] });
    p.root.updateMatrixWorld(true);
    const hp = p.headPos(), rest = p.j.chest.localToWorld(V(0.2, -0.45, 0.1));
    ikArm(p, 'r', rest.clone().lerp(tgt, clamp(reach)), hp.clone().add(V(-0.6, -0.6, 0.2)), V(0, 0, -1)); p.setHand('r', reach > 0.6 ? 'hold' : 'open');
    T.valves[1].rotation.z = clamp(range(t, 1.0, 1.4)) * 1.4 - (t > wrong ? Math.sin((t - wrong) * 30) * 0.3 * Math.max(0, 1 - (t - wrong) * 2) : 0);
    const fl = t > wrong ? antic(range(t, wrong, wrong + 0.5), 0.05, 2) : 0;
    p.root.position.z = -1.25 + fl * 0.12;
    p.setFace(live({ brow: lerp(0.1, 0.9, fl), worry: lerp(0.2, 1, fl), wide: fl * 0.8, o: fl * 0.4, look: [0, 0.1] }, t, 3, 0.5));
    T.water.position.y = 0.7 + (t > wrong ? Math.sin(t * 25) * 0.02 : 0);
    // over-the-shoulder, then reverse onto his face at "wrong"
    if (t < wrong - 0.1) { const k = camEase(range(t, 0, wrong)); place(c, [hp.x + 0.35, hp.y + 0.1, hp.z + lerp(0.9, 0.7, k)], [tgt.x, tgt.y + 0.05, tgt.z]); c.fov = 38; addShake(c, t, 1, 5); return { exposure: 1.1, dof: { focus: 0.9, aperture: 0.003, maxblur: 0.01 } }; }
    const k = camEase(range(t, wrong - 0.1, LEN(3)));
    place(c, [hp.x - 0.1, hp.y - 0.02, hp.z - lerp(0.85, 0.6, k)], [hp.x, hp.y - 0.04, hp.z]); c.fov = 30;
    addShake(c, t, 1 + fl * 3, 6);
    return { exposure: 1.2, dof: { focus: 0.7, aperture: 0.004, maxblur: 0.014 } };
  } };
}

// ============ 4: the engineer opens the wrong valve ============
function s_engineer({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 1 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const big = valveWheel(0.2); big.position.set(-0.55, 1.25, -1.9); S.scene.add(big);
  const lamp = cagedBulb(0xffd8a0, 3.0, 3); lamp.position.set(-0.3, 1.95, -1.3); S.scene.add(lamp);
  const e = engineer(); e.root.position.set(-0.45, 0, -1.25); e.root.rotation.y = Math.PI; S.scene.add(e.root);
  const cp = captain(); cp.root.position.set(0.45, 0, -0.8); cp.root.rotation.y = Math.PI - 0.5; S.scene.add(cp.root);
  const turn = at('opens', 5, 4) - 0.2;
  const c = cam(34);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.7, 0); lamp.set(1); S.M.update(t);
    const u = antic(range(t, turn, turn + 0.9), 0.18, 1.8);   // wind-up, big heave, overshoot, settle
    big.rotation.z = u * Math.PI * 1.2;
    relax(e, t, { spine: [0.1, 0, 0], neck: [0.1, 0, 0] });
    e.root.updateMatrixWorld(true);
    const ang = big.rotation.z, rim = r => big.localToWorld(V(Math.cos(r) * 0.2, Math.sin(r) * 0.2, 0.03));
    const hp = e.headPos();
    ikArm(e, 'r', rim(ang + 0.2), hp.clone().add(V(0.5, -0.6, 0.3)), V(0, 0, -1)); ikArm(e, 'l', rim(ang + Math.PI - 0.2), hp.clone().add(V(-0.6, -0.6, 0.3)), V(0, 0, -1));
    e.setHand('r', 'hold'); e.setHand('l', 'hold');
    e.setFace(live({ brow: 0.2 + u * 0.3, puff: u > 0.2 && u < 1 ? 0.5 : 0, jaw: 0.05, look: [-0.2, 0.2] }, t, 7, 0.4));
    relax(cp, t, { lSh: [0.2, 0, 0.3], rSh: [0.2, 0, -0.3] }); cp.setFace(live({ worry: 0.6, brow: 0.5, look: [-0.4, 0] }, t, 8, 0.4));
    const k = camEase(range(t, 0, LEN(4)));
    place(c, [lerp(-1.3, -1.05, k), lerp(1.45, 1.55, k), lerp(-0.3, -0.55, k)], [-0.5, 1.3, -1.75]); c.fov = 38;
    addShake(c, t, 1 + (u > 0.3 ? 1 : 0), 9);
    return { exposure: 1.1, dof: { focus: 1.4, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 5: seawater blasts into the boat ============
function s_blast({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 1, red: 0 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const jet = waterJet(320, { speed: 8 }); jet.position.set(0.3, 1.2, -2.2); S.scene.add(jet);
  const jet2 = waterJet(160, { speed: 6, size: 0.025 }); jet2.position.set(0, 0.85, -2.0); S.scene.add(jet2);
  const mist = haze(18, { color: 0xdfeef4, box: [2, 1.6, 3], y0: 0.5, size: 1.2, opacity: 0.3 }); mist.position.z = -1.2; S.scene.add(mist);
  const jet3 = waterJet(220, { speed: 6, spread: 0.5, size: 0.02 }); jet3.position.set(-0.05, 1.7, -1.9); S.scene.add(jet3);
  const e = engineer(); e.root.position.set(-0.15, 0, -0.95); e.root.rotation.y = Math.PI - 0.2; S.scene.add(e.root);
  const cp = captain(); cp.root.position.set(-0.55, 0, 0.1); cp.root.rotation.y = Math.PI + 0.3; S.scene.add(cp.root);
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1, 32), new THREE.MeshPhysicalMaterial({ color: 0x3f6670, roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.85 })); pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0.01, -1.4); S.scene.add(pool);
  const c = cam(30);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, Math.max(0.15, 0.7 - t * 0.4), clamp(t * 2)); S.M.update(t);
    const on = clamp(t / 0.15);
    jet.update(t, on, V(-0.2, 0.15, 1)); jet3.update(t + 0.17, t > 1.0 ? 1 : 0, V(-0.05, 0.05, 1)); jet2.update(t + 0.3, on * 0.8, V(0.1, 0.4, 1)); mist.set(t, on);
    pool.scale.setScalar(0.3 + t * 0.8);
    const hit = antic(range(t, 0.05, 0.6), 0.0, 2.2);
    if (t > 1.0) relax(e, t, { spine: [-0.15, 0, 0], lSh: [-0.5, 0, 0.9], rSh: [-0.5, 0, -0.9], lEl: [-1.3, 0, 0], rEl: [-1.3, 0, 0], neck: [Math.sin(t * 20) * 0.03, 0.15, 0] });
    else relax(e, t, { spine: [-0.3 * hit, 0, 0], lSh: [-1.6 * hit, 0, 0.3], rSh: [-1.6 * hit, 0, -0.3], lEl: [-1.2 * hit, 0, 0], rEl: [-1.2 * hit, 0, 0], neck: [-0.2 * hit, 0, 0] });
    e.root.position.z = -0.95 + hit * 0.25; e.setHand('l', 'open'); e.setHand('r', 'open');
    e.setFace(live({ wide: hit, o: hit * 0.8, brow: hit, blink: hit * 0.3 }, t, 9, 0.3));
    relax(cp, t, { spine: [-0.2 * hit, 0, 0], rSh: [-1.2 * hit, 0, -0.2], rEl: [-1.5 * hit, 0, 0] }); cp.root.position.z = 0.1 + hit * 0.2;
    cp.setFace(live({ wide: hit, o: hit, brow: hit }, t, 10, 0.3));
    if (t > 1.0) { const hp = e.headPos(); const kk = camEase(range(t, 1.0, LEN(5))); place(c, [hp.x + lerp(0.75, 0.62, kk), hp.y + 0.02, hp.z - lerp(0.7, 0.58, kk)], [hp.x, hp.y - 0.04, hp.z]); c.fov = 38; addShake(c, t, 4, 24); return { exposure: 1.2, dof: { focus: 0.75, aperture: 0.004, maxblur: 0.014 } }; }
    const k = camEase(range(t, 0, 0.5));
    place(c, [lerp(1.15, 1.05, k), lerp(1.4, 1.5, k), lerp(0.45, 0.75, k)], [-0.3, 1.05, -1.35]); c.fov = 50;
    addShake(c, t, 6 * (1 - range(t, 0.2, 2.0)) + 2, 11);
    return { exposure: 1.2, flash: t < 0.12 ? [255, 255, 255, 0.4 * (1 - t / 0.12)] : null };
  } };
}

// ============ 6: under the floor: batteries + salt water = poison gas ============
function s_battery({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 0.4, red: 1 });
  const B = batteries(); B.position.set(0, -0.06, -1.0); S.scene.add(B);
  S.H.deck.visible = false;
  for (const [z0, z1] of [[-6, -1.75], [-0.25, 6]]) { const d = S.H.deck.clone(); d.visible = true; d.scale.z = (z1 - z0) / 12; d.position.z = (z0 + z1) / 2; S.scene.add(d); }
  // floor goes see-through around the batteries (x-ray grate)
  const grate = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.02, 1.6), new THREE.MeshStandardMaterial({ color: 0x9aa0a0, metalness: 0.8, roughness: 0.4, wireframe: true })); grate.position.set(0, 0.01, -1.0); S.scene.add(grate);
  const pit = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.6, 1.5), new THREE.MeshStandardMaterial({ color: 0x1a1e20, side: THREE.BackSide, roughness: 0.8 })); pit.position.set(0, -0.3, -1.0); S.scene.add(pit);
  const water = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.5, 1.4), new THREE.MeshPhysicalMaterial({ color: 0x3a7078, transparent: true, opacity: 0.55, roughness: 0.05 })); water.position.set(0, -0.55, -1.0); S.scene.add(water);
  const drip = waterJet(200, { speed: 2.5, spread: 0.5, size: 0.02 }); drip.position.set(-0.3, 0.7, -1.3); S.scene.add(drip);
  const sp = sparks(90, { speed: 1.6, spread: 1.4, life: 0.5, color: [0.6, 0.85, 1], size: 0.05, dir: V(0, 1, 0) }); sp.position.set(0, -0.1, -1.0); S.scene.add(sp);
  const gas = haze(22, { color: 0xb8d040, box: [1.4, 0.8, 1.3], y0: -0.2, size: 0.55, opacity: 0.3 }); gas.position.z = -1.0; S.scene.add(gas);
  const pl = new THREE.PointLight(0x7fd0ff, 9, 3, 1.2); pl.position.set(0.4, -0.05, -0.6); S.scene.add(pl);
  const pl2 = new THREE.PointLight(0xffb070, 6, 3, 1.2); pl2.position.set(-0.6, 0.1, -1.4); S.scene.add(pl2);
  const gasAt = at('poison', 7, 6) - 0.3;
  const c = cam(38);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.4, 0.8); S.M.update(t);
    drip.update(t, 1, V(0.25, -0.4, 0.15));
    const lvl = clamp(t / (LEN(6) * 0.6)); water.scale.y = 0.05 + lvl; water.position.y = -0.55 - 0.25 + 0.25 * (0.05 + lvl);
    sp.update(((t - gasAt + 0.2) % 0.6)); sp.visible = t > gasAt - 0.2;
    gas.set(t, clamp((t - gasAt) / 0.8));
    const sc = at('salt', 7, 6) - 0.1;
    if (t > sc) { const k2 = camEase(range(t, sc, LEN(6))); place(c, [lerp(-0.55, -0.4, k2), lerp(0.55, 0.45, k2), lerp(-0.35, -0.5, k2)], [0.1, -0.15, -1.1]); c.fov = 46; addShake(c, t, 1.5, 31); return { exposure: 1.25, bloom: 0.9 }; }
    const k = camEase(range(t, 0, sc));
    place(c, [lerp(0.9, 0.6, k), lerp(1.3, 0.95, k), lerp(-0.1, -0.35, k)], [0, -0.2, -1.05]); c.fov = 44;
    addShake(c, t, 1.5, 12);
    return { exposure: 1.25 };
  } };
}

// ============ 7: chlorine - the crew can barely breathe ============
function s_gas({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 0.3, red: 1 });
  const gas = haze(40, { color: 0xb6c84a, box: [2.2, 1.8, 7], y0: 0.2, size: 1.8, opacity: 0.4 }); S.scene.add(gas);
  const crew = [0, 1, 2].map(i => { const p = crewman(i); p.root.position.set([0.25, -0.35, 0.3][i], 0, [-0.5, -1.6, -2.8][i]); p.root.rotation.y = [0.2, -0.3, 0.1][i]; S.scene.add(p.root); return p; });
  const c = cam(32); const cut = at('crew', 8, 7) - 0.15;
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.3, 1); S.M.update(t); gas.set(t, 1);
    crew.forEach((p, i) => {
      const cough = Math.max(0, Math.sin(t * 7 + i * 2)) ** 4;
      relax(p, t, { spine: [0.35 + cough * 0.25, 0, 0], neck: [0.2 + cough * 0.2, 0, 0], rSh: [-1.0, 0.3, -0.35], rEl: [-1.5, 0, 0], lSh: [-0.4, 0, 0.3], lEl: [-0.6, 0, 0] });
      p.setHand('r', 'fist'); p.setFace(live({ blink: 0.4 + cough * 0.5, brow: 0.9, worry: 1, jaw: 0.1 + cough * 0.2, o: cough * 0.3 }, t, 12 + i, 0.3));
    });
    const hp = crew[0].headPos();
    if (t > cut) { const k = camEase(range(t, cut, LEN(7))); place(c, [hp.x + 0.12, hp.y - 0.38, hp.z + lerp(0.8, 0.62, k)], [hp.x, hp.y - 0.06, hp.z]); c.fov = 32; addShake(c, t, 1.5, 13); return { exposure: 1.3, dof: { focus: 0.7, aperture: 0.004, maxblur: 0.016 } }; }
    const k = camEase(range(t, 0, cut));
    place(c, [lerp(0.1, 0.0, k), lerp(1.5, 1.4, k), lerp(1.6, 1.2, k)], [0, 1.2, -2.0]); c.fov = 38;
    addShake(c, t, 1.5, 14);
    return { exposure: 1.25 };
  } };
}

// ============ 8: up to the surface ============
function s_surface({ makeStage }) {
  const scene = makeStage({ shadowSize: 60, sunDir: [-30, 30, 20], sun: 1.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x4a5a66); u.mid.value.set(0x8a98a0); u.horizon.value.set(0xb8c0c4); u.floorC.value.set(0x3a4850);
  scene.fog = new THREE.Fog(0x9aa6ac, 80, 1200);
  const s = sea(4000, false); s.material.color.set(0x5a7480); scene.add(s);
  const U = uboat(); scene.add(U);
  const foam = []; const fm = new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: 0.8, roughness: 1 });
  for (let i = 0; i < 30; i++) { const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color: 0xf4f8fa, transparent: true, opacity: 0.8, depthWrite: false })); scene.add(f); foam.push([f, i]); }
  const c = bigCam(38); const up = 0.0;
  return { scene, camera: c, update(t) {
    s.tex.offset.y = t * 0.02;
    const k = antic(range(t, up, up + 1.6), 0.05, 1.6);   // surges up, overshoots, settles back
    U.position.set(0, lerp(-12, 0, k), 0); U.rotation.x = lerp(-0.25, 0, clamp(k)) + Math.sin(t * 1.3) * 0.015;
    foam.forEach(([f, i]) => { const a = (i / 30) * Math.PI * 2, rr = 6 + (i % 5) * 2; const kk = clamp(range(t, up + 0.5, up + 1.8)); f.position.set(Math.cos(a) * rr * 0.4, kk * (2 + Math.sin(i) * 1.5) * (1 - kk) * 2, Math.sin(a) * rr * 3); f.scale.setScalar(kk * (5 + (i % 3) * 3)); f.material.opacity = 0.8 * (1 - kk * 0.7); f.visible = kk > 0; });
    const kc = camEase(range(t, 0, LEN(8)));
    place(c, [lerp(36, 30, kc), lerp(2, 6, kc), lerp(34, 26, kc)], [0, lerp(-1, 3, kc), 0]);
    addShake(c, t, 3, 15);
    return { exposure: 1.05 };
  } };
}

// ============ 9: British patrols spot them - bombs fall ============
function s_bombs({ makeStage }) {
  const scene = makeStage({ shadowSize: 60, sunDir: [-30, 30, 20], sun: 1.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x4a5a66); u.mid.value.set(0x8a98a0); u.horizon.value.set(0xb8c0c4); u.floorC.value.set(0x3a4850);
  scene.fog = new THREE.Fog(0x9aa6ac, 80, 1400);
  const s = sea(4000, false); s.material.color.set(0x5a7480); scene.add(s);
  const U = uboat(); U.rotation.y = 0.6; scene.add(U);
  const P = rafPlane(); P.scale.setScalar(1.3); scene.add(P);
  const B = [0, 1, 2].map(() => { const b = bomb(); scene.add(b); return b; });
  const SP = [[-8, 5], [7, -2], [-2, -9]].map(([x, z]) => { const sp = splash(); sp.position.set(x, 0, z); sp.scale.setScalar(1.6); scene.add(sp); return sp; });
  const drop = at('bombs', 10, 9) - 0.55;
  const c = bigCam(40);
  return { scene, camera: c, update(t) {
    s.tex.offset.y = t * 0.02; P.spin && P.spin(t);
    const L9 = LEN(9), px = lerp(-150, 90, t / L9); P.position.set(px, 45, 6); P.rotation.set(0, Math.PI / 2, Math.sin(t * 0.8) * 0.06);
    const rel = drop; B.forEach((b, i) => { const t0 = rel + i * 0.15, tt = t - t0; b.visible = tt > 0 && tt < 1.0; const sx = lerp(-150, 90, t0 / L9); b.position.set(sx + tt * 25, 44 - 45 * tt * tt, 6 - i * 6 - tt * 6); b.rotation.set(0.3 + tt * 1.2, Math.PI / 2, 0); });
    SP.forEach((sp, i) => sp.set(range(t, drop + 1.0 + i * 0.15, drop + 2.1 + i * 0.15)));
    U.position.y = Math.sin(t * 1.3) * 0.3;
    const kc = camEase(range(t, 0, LEN(9)));
    const tilt = easeInOut(range(t, drop, drop + 1.0)); const bk = easeInOut(range(t, drop + 0.5, drop + 1.5)); place(c, [lerp(28, 24, kc) + bk * 22, lerp(3, 5, kc) + bk * 7, lerp(42, 36, kc) + bk * 14], [lerp(Math.max(-60, Math.min(20, px)), -1, tilt), lerp(38, 2, tilt), lerp(6, 0, tilt)]); c.fov = 44;
    const boom = SP.reduce((m, sp, i) => Math.max(m, 1 - Math.abs(t - (drop + 1.0 + i * 0.15)) * 3), 0);
    addShake(c, t, 2 + Math.max(0, boom) * 12, 16);
    return { exposure: 1.05 };
  } };
}

// ============ 10: they scuttle her and jump - 3 drown, 46 captured ============
function s_abandon({ makeStage }) {
  const scene = makeStage({ shadowSize: 30, sunDir: [-30, 30, 20], sun: 1.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x3a4852); u.mid.value.set(0x7a8890); u.horizon.value.set(0xa8b0b4); u.floorC.value.set(0x3a4850);
  scene.fog = new THREE.Fog(0x8a969c, 60, 900);
  const s = sea(4000, false); s.material.color.set(0x1a2c34); s.material.roughness = 0.35; s.material.envMapIntensity = 0.25; s.material.metalness = 0.05; scene.add(s);
  const U = uboat(); U.rotation.y = 0.3; scene.add(U);
  const rings = []; for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.RingGeometry(0.25, 0.42, 32), new THREE.MeshBasicMaterial({ color: 0xe8f2f4, transparent: true, opacity: 0, depthWrite: false })); r.rotation.x = -Math.PI / 2; r.position.y = 0.02; scene.add(r); rings.push(r); }
  const men = []; for (let i = 0; i < 6; i++) { const p = crewman(i); p.root.scale.setScalar(1); scene.add(p.root); men.push([p, i]); }
  const c = bigCam(36);
  return { scene, camera: c, update(t) {
    s.tex.offset.y = t * 0.02;
    const sink = easeIn(range(t, 0.2, LEN(10) + 1)); U.position.y = -sink * 5; U.rotation.x = -sink * 0.12; U.rotation.z = sink * 0.08;
    men.forEach(([p, i]) => {
      const t0 = 0.2 + i * 0.3, tt = t - t0;
      const sx = -2.2 + (i % 3) * 0.3, sz = 6 - i * 3.5;
      if (tt < 0) { p.root.position.set(sx + 0.8, 2.9 - sink * 5, sz); relax(p, t + i, { spine: [0.2, 0, 0] }); }
      else { const jy = 2.9 + 3 * tt - 9.8 * tt * tt, inW = jy < -1.35; const tj = Math.min(tt, 0.95); if (inW) p.root.position.set(-4.0 - (i % 2) * 1.3 + Math.sin(t * 0.5 + i) * 0.1, -1.45 + Math.sin(t * 2.2 + i) * 0.08, 3.2 - i * 1.25); else p.root.position.set(sx + 0.8 - tj * 3, jy, sz);
        relax(p, t, inW ? { lSh: [-0.7 + Math.sin(t * 3 + i) * 0.4, 0, 0.5], rSh: [-0.7 + Math.cos(t * 3 + i) * 0.4, 0, -0.5], spine: [0.15, 0, 0] } : { lSh: [-2.6, 0, 0.3], rSh: [-2.6, 0, -0.3], lHip: [-0.5, 0, 0], rKn: [1, 0, 0] }); }
      p.root.rotation.y = -Math.PI / 2;
      { const rg = rings[i], inw = tt > 0 && 2.9 + 3 * tt - 9.8 * tt * tt < -1.35; rg.visible = inw; if (inw) { rg.position.x = p.root.position.x; rg.position.z = p.root.position.z; const w = (t * 1.3 + i * 0.37) % 1; rg.scale.setScalar(1 + w * 1.6); rg.material.opacity = 0.55 * (1 - w); } }
      p.setFace(live({ wide: 0.6, worry: 1, brow: 0.8, o: 0.3 }, t, 20 + i, 0.3));
    });
    const tc = at('three', 11, 10) - 0.1;
    if (t > tc) { const k2 = camEase(range(t, tc, LEN(10))); place(c, [lerp(-9.5, -8.2, k2), 0.8 + Math.sin(t * 1.6) * 0.15, lerp(7.5, 6.5, k2)], [-4.4, 0.1, 0.2]); c.fov = 40; addShake(c, t, 3, 32); return { exposure: 1.0 }; }
    const kc = camEase(range(t, 0, tc));
    place(c, [lerp(-26, -20, kc), lerp(5, 3, kc), lerp(18, 14, kc)], [0, 1.5, 0]);
    addShake(c, t, 2, 17);
    return { exposure: 1.0 };
  } };
}

// ============ 11: all because of one flush - the toilet on the sea floor ============
function s_wreck({ makeStage }) {
  const D = deepStage(makeStage, { depth: 1 });
  D.scene.fog = new THREE.FogExp2(0x0b3340, 0.12);
  const T = toiletRig(); T.position.set(0, -1, 0); T.rotation.z = 0.25; T.rotation.y = 0.4; D.scene.add(T);
  T.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); if (o.material.color) o.material.color.lerp(new THREE.Color(0x5a6a50), 0.35); } });
  const torch = new THREE.SpotLight(0xe8f4ff, 25, 8, 0.45, 0.6, 1.2); torch.position.set(1.5, 2.5, 2.5); torch.target = T; D.scene.add(torch, torch.target);
  const bub = bubbles(20, 9); bub.position.set(0.1, -0.4, 0); bub.scale.setScalar(0.08); bub.children.forEach(b => b.geometry.scale(0.4, 0.4, 0.4)); D.scene.add(bub);
  const c = bigCam(34);
  return { scene: D.scene, camera: c, update(t) {
    D.tick(t, c); bub.update(t, 1);
    const k = camEase(range(t, 0, LEN(11)));
    place(c, [lerp(1.6, 1.2, k), lerp(1.9, 1.5, k), lerp(2.2, 1.6, k)], [0, -0.3, 0]);
    addShake(c, t, 1.2, 18);
    return { exposure: 1.15, dof: { focus: 2.0, aperture: 0.003, maxblur: 0.012 } };
  } };
}

// ============ 12: question - three valves, which one? ============
function s_question({ makeStage }) {
  const S = subStage(makeStage, { bulbs: 0.5, red: 0 });
  const T = toiletRig(); T.position.set(0, 0, -2.0); S.scene.add(T);
  const lights = T.valves.map((v, i) => { const g = glow([0xffd24a, 0xff4030, 0xffd24a][i], 0.5); g.position.copy(v.position).add(V(0, 0, 0.05)); T.add(g); return g; });
  const lamp = cagedBulb(0xffd8a0, 2.4, 3); lamp.position.set(0, 1.95, -1.5); S.scene.add(lamp);
  const c = cam(32);
  return { scene: S.scene, camera: c, update(t) {
    S.setLights(t, 0.5, 0); lamp.set(1); S.M.update(t);
    lights.forEach((g, i) => { g.material.opacity = 0.25 + 0.75 * Math.max(0, Math.sin(t * 4 - i * 2.1)); });
    T.nums.forEach((n, i) => n.scale.setScalar(1 + 0.3 * Math.max(0, Math.sin(t * 4 - i * 2.1))));
    const k = camEase(range(t, 0, LEN(12)));
    place(c, [lerp(-0.1, 0.0, k), lerp(1.7, 1.6, k), -2.0 + lerp(1.35, 1.0, k)], [0, 1.52, -2.28]); c.fov = 38;
    addShake(c, t, 1, 19);
    return { exposure: 1.15, dof: { focus: lerp(1.3, 1.0, k), aperture: 0.0015, maxblur: 0.006 } };
  } };
}

const FN = [s_hook, s_hunt, s_toilet, s_captain, s_engineer, s_blast, s_battery, s_gas, s_surface, s_bombs, s_abandon, s_wreck, s_question];
export const INCUTS = { 1: [at('sixty', 2, 1) - 0.15], 6: [at('salt', 7, 6) - 0.1], 10: [at('three', 11, 10) - 0.1], 5: [1.0], 0: [at('sunk', 1, 0) - 0.15], 2: [at('but', 3, 2) - 0.1, at('order', 3, 2) - 0.3], 3: [at('wrong', 4, 3) - 0.1], 7: [at('crew', 8, 7) - 0.15] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
