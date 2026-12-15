// "What Happens If You Swallow Gum" — three.js version (cast + props + insides), timed to the approved voice
import * as THREE from 'three';
import { makePerson as makeToon, RELAX, SKIN } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { gumMat, gumPiece, gumPack, glow, toXray, heart, tubeAlong, stomachGeo, intestinePath, bubbles, acidPool, nail, foodBit, toilet, glove, forceps, fleshMat, GUM_PINK } from './gumprops.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, VO_END } from './timing.js';
import { rng } from './textures.js';
const QS = new URLSearchParams(location.search);
const WHO = { boy: QS.get('boy') || 'kid_face', mom: QS.get('mom') || 'real_mom', man: QS.get('man') || 'real_dad' };
await loadCast([...new Set(Object.values(WHO))]);
// real MakeHuman cast in place of the cartoon people (same API); heights keep the old framings
function makePerson(o) {
  if (QS.has('toon')) return makeToon(o);
  if (o.kind === 'boy') return makeReal({ who: WHO.boy, height: +(QS.get('bh') || 1.32), idle: [0.3, 0.35], iris: 0x4a3322 });
  if (o.kind === 'woman') { const p = makeReal({ who: WHO.mom, height: +(QS.get('mh') || 1.62), idle: [0.8, 0.3], iris: 0x5a3a20 });
    p.meshes.forEach(m => { if (!m.material) return; const n = m.name + m.material.name;   // mom must not look like the girl: plum top, darker hair
      if (/suit/i.test(n)) { m.material = m.material.clone(); m.material.color = new THREE.Color(QS.get('momc') || 0xb04a6a); }
      if (/ponytail|braid|bob|long/i.test(n)) { m.material.color = new THREE.Color(0.45, 0.36, 0.32); } });
    return p; }
  return makeReal({ who: WHO.man, height: 1.75, idle: [0.5, 0.3] });
}
const arm = (p, side, tgt, ...rest) => p.reach ? p.reach(side, tgt) : ikArm(p, side, tgt, ...rest);

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
// [t0, t1, text, size]
export const LABELS = [
  [4.31, 5.15, '7 YEARS?!', 76],
  [11.27, 13.6, 'STOMACH ACID', 64],
  [17.46, 19.68, 'GUM BASE = RUBBER', 50],
  [22.55, 24.45, '8 METRES OF GUT', 56],
  [30.11, 30.85, '~3 DAYS', 76],
  [34.98, 36.9, 'GUM BALL', 76],
];

export const BOY = { kind: 'boy', skin: SKIN.light, hair: 0x5a3416, hairStyle: 'tousled', shirt: 0xf5b301, trim: 0xffffff, pants: 0x2a4f8f, shoes: 0xe8392b, eyes: 0x3d6db5 };
export const MOM = { kind: 'woman', skin: SKIN.tan, hair: 0x2b1810, hairStyle: 'bob', shirt: 0x1f6fe0, trim: 0xffffff, pants: 0x3a3f4a, shoes: 0xffffff, eyes: 0x5a3a20 };

const at = (w, beat) => w - BEATS[beat][0];          // absolute word time -> local shot time
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = (t, k = 1) => Math.sin(t * 2.2) * 0.02 * k;
function relax(p, t, extra = {}) {
  if (p.tick) p.tick(t);
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
function darkSky(scene, top = 0x02101c, mid = 0x063049, hor = 0x0b5a7a, fl = 0x041826) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl);
}
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) { c.fov = fov; }
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };

// gum ball that sits inside the boy's mouth while he chews
function mouthGum(p) {
  const g = gumPiece(0.011, 7); g.position.set(0, -0.006, -0.004); p.head.P.mg.add(g); return g;
}

// ============ 0: chewing -> gulp ============
function s_chew({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 });
  const b = makePerson(BOY); scene.add(b.root);
  const g = mouthGum(b);
  const bulge = new THREE.Mesh(new THREE.SphereGeometry(0.03, 20, 14), b.M.skin); scene.add(bulge);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const gulp = 0.95;
    const up = kf(t, [[0, 0], [gulp, 0], [gulp + 0.12, -0.22], [gulp + 0.45, -0.05]]);
    relax(b, t, { neck: [up, 0.1 * Math.sin(t * 2), 0], head: [up * 0.6, 0, 0], rSh: kf(t, [[1.15, [0.05, 0, -0.14]], [1.5, [-1.15, 0.2, -0.5]]]), rEl: kf(t, [[1.15, [-0.3, 0, 0]], [1.5, [-1.9, 0, 0]]]) });
    b.setHand('r', 'open');
    const chew = t < gulp - 0.05 ? 0.12 + 0.22 * Math.sin(t * 17) ** 2 : 0;
    const shock = range(t, gulp + 0.15, gulp + 0.35);
    b.setFace({ jaw: chew + shock * 0.35, o: shock * 0.5, wide: shock, brow: shock * 0.9, puff: t < gulp ? 0.15 : 0, blink: blinkAt(t, [0.55]) , look: [0, shock * 0.2] });
    g.visible = t < gulp;
    // bulge slides down the throat
    const n = b.j.neck.localToWorld(V(0, 0.06, 0.035));
    const n2 = b.j.chest.localToWorld(V(0, 0.28, 0.07));
    const u = range(t, gulp, gulp + 0.35);
    bulge.visible = u > 0 && u < 1; bulge.position.lerpVectors(n, n2, easeInOut(u)); bulge.scale.set(0.8, 0.9, 0.55).multiplyScalar(0.7 + 0.3 * Math.sin(u * Math.PI));
    const hp = b.headPos();
    const k = easeOut(t / 1.958);
    place(c, [lerp(0.22, 0.08, k), hp.y - lerp(0.3, 0.16, k), lerp(1.35, 0.85, k)], [hp.x, hp.y - lerp(0.14, 0.08, k), hp.z]);
    if (t > gulp + 0.1) addShake(c, t, 1.6 * (1 - range(t, gulp + 0.1, gulp + 0.6)), 3);
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 1: mom warns (finger wag) -> boy shocked ============
function s_mom({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const b = makePerson(BOY); b.root.position.set(0, 0, 0); scene.add(b.root);
  const m = makePerson(MOM); m.root.position.set(0.08, 0, m.real ? 1.15 : 0.62); m.root.rotation.y = Math.PI; scene.add(m.root);
  const c = cam(32);
  const cut = at(4.25, 1);
  return { scene, camera: c, update(t) {
    const wag = Math.sin(t * 15) * 0.35 * range(t, 0.25, 0.45);
    relax(m, t, { spine: [0.12, 0, 0], chest: [0.1, 0, 0], neck: [0.25, 0, 0], head: [0.15, 0, Math.sin(t * 3) * 0.05], rSh: [-1.15, 0.35, -0.3], rEl: [-1.35, 0, 0], rWr: [0, 0, wag], lSh: [0.1, 0, 0.6], lEl: [-1.6, 0, 0], lWr: [0, 0, 0] });
    m.setHand('r', 'point'); m.setHand('l', 'fist');
    { const hp = m.headPos(); m.root.updateMatrixWorld(true);
      const fwd = V(0, 0, -1), side = V(-1, 0, 0);            // mom faces -z; her right hand is on -x
      const tgt = hp.clone().addScaledVector(fwd, 0.3).addScaledVector(side, 0.3).add(V(0, -0.2 + Math.sin(t * 15) * 0.015 * range(t, 0.25, 0.45), 0));
      arm(m, 'r', tgt, hp.clone().addScaledVector(side, 0.6).add(V(0, -0.5, 0)), V(0, 1, 0), 0.3, 0.335);
      if (!m.real) m.j.rWr.rotation.set(0, 0, wag * 1.5); }
    m.setFace({ brow: -1, smile: -0.5, look: [0, -0.5], blink: blinkAt(t, [1.6]) });
    const shock = range(t, cut, cut + 0.12);
    relax(b, t, { neck: [-0.35 + shock * 0.05, 0, 0], head: [-0.2, 0, 0], spine: [-shock * 0.08, 0, 0] });
    b.setFace({ wide: shock, o: shock * 0.75, brow: 0.3 + shock * 0.7, worry: 0.5, look: [0, 0.6] });
    if (t < cut) {
      // over the boy's shoulder, looking up at mom
      const mh = m.headPos();
      const k = easeOut(t / cut);
      place(c, [-0.42 + k * 0.08, 0.95, -0.55 - k * 0.05], [mh.x * 0.5, mh.y - 0.22, mh.z]);
      c.fov = 36; addShake(c, t, 0.8, 1);
      return { dof: { focus: c.position.distanceTo(mh), aperture: 0.0015, maxblur: 0.01 } };
    }
    const hp = b.headPos(); const k = easeOut(range(t, cut, cut + 0.5));
    place(c, [0.05, hp.y - 0.02, hp.z + lerp(0.85, 0.62, k)], [hp.x, hp.y - 0.07, hp.z]);
    c.fov = 30; addShake(c, t, 2.0 * (1 - k), 2);
    return { dof: { focus: 0.4, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 2: dive into the mouth -> down the throat ============
function throatTunnel(scene, y0 = -30) {
  const pts = []; for (let i = 0; i <= 12; i++) pts.push(V(Math.sin(i * 0.8) * 0.25, y0 - i * 0.6, Math.cos(i * 0.6) * 0.2));
  const fm = fleshMat({ side: THREE.BackSide });
  const tube = tubeAlong(pts, 0.22, fm, 300); scene.add(tube);
  for (let i = 1; i < 40; i++) {                                // muscle rings
    const u = i / 40, p = tube.curve.getPointAt(u), tg = tube.curve.getTangentAt(u);
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.215, 0.025, 10, 40), fm); r.position.copy(p); r.lookAt(p.clone().add(tg)); scene.add(r);
  }
  return tube;
}
function s_dive({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 });
  const b = makePerson(BOY); scene.add(b.root);
  const tube = throatTunnel(scene);
  const gum = gumPiece(0.06, 3, gumMat(0.6)); scene.add(gum);
  const gl = glow(0xff5aa8, 0.4); scene.add(gl);
  const lamp = new THREE.PointLight(0xffb0c0, 3, 3, 1.5); scene.add(lamp);
  const c = cam(40);
  const T1 = 0.62;
  return { scene, camera: c, update(t) {
    relax(b, t, { neck: [-0.1, 0, 0] });
    b.setFace({ jaw: 1, o: 0.3, wide: 0.6, brow: 0.6 });
    if (t < T1) {
      const mp = b.mouthPos(); const k = easeIn(t / T1);
      place(c, [mp.x, mp.y + 0.01, mp.z + lerp(0.45, 0.0, k)], [mp.x, mp.y - 0.01, mp.z - 0.1]);
      c.fov = 40; c.near = 0.005;
      return { flash: [40, 5, 10, k * k] };
    }
    const u = range(t, T1, 1.375);
    const gu = 0.12 + u * 0.75, cu = Math.max(0, gu - 0.09);
    const cp = tube.curve.getPointAt(cu), gp = tube.curve.getPointAt(gu);
    gum.position.copy(gp); gum.rotation.set(t * 3, t * 2, 0); gl.position.copy(gp);
    c.position.copy(cp); c.up.set(0, 0, 1); c.lookAt(gp); c.fov = 70; c.near = 0.01;
    lamp.position.copy(cp);
    return { bloom: 0.8, flash: [40, 5, 10, Math.max(0, 1 - (t - T1) / 0.12)] };
  } };
}

// ============ x-ray boy with organs (shots 3, 8, 13) ============
function xrayBoy(scene) {
  const b = makePerson(BOY); scene.add(b.root);
  relax(b, 0, {}); b.setFace({});
  b.root.updateMatrixWorld(true);
  if (b.xray) b.xray(0x7fe8ff); else toXray(b.root, 0x7fe8ff);
  const C = b.j.chest.getWorldPosition(V()), N = b.j.neck.getWorldPosition(V()), S = b.j.spine.getWorldPosition(V());
  const mp = b.mouthPos();
  const st = C.clone().add(V(0.035, -0.085, 0.012));
  const organ = (col, em = 0.4, op = 0.85) => new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.3, clearcoat: 1, emissive: col, emissiveIntensity: em, transparent: true, opacity: op });
  const stomach = new THREE.Mesh(stomachGeo(0.045), organ(0xff6f8a, 0.35, 0.55)); stomach.position.copy(st); stomach.rotation.z = 0.25; stomach.renderOrder = 3; scene.add(stomach);
  const oes = tubeAlong([mp.clone().add(V(0, -0.01, -0.03)), N.clone().add(V(0, 0.04, -0.012)), N.clone().add(V(0, -0.02, -0.012)), C.clone().add(V(0.0, 0.12, -0.012)), C.clone().add(V(0.004, 0.02, -0.01)), st.clone().add(V(-0.03, 0.035, 0))], 0.0075, organ(0xff8fa8, 0.4, 0.6), 120);
  oes.renderOrder = 3; scene.add(oes);
  const h = heart(); h.scale.setScalar(0.62); h.position.copy(C.clone().add(V(0.012, 0.075, 0.03))); scene.add(h);
  const ip = intestinePath(0.15, 0.085, 5).map(p => p.add(S.clone().add(V(0, 0.02, 0.015))));
  ip.unshift(st.clone().add(V(0.045, -0.035, 0)));
  const gut = tubeAlong(ip, 0.0085, organ(0xff9a6a, 0.3, 0.55), 400); gut.renderOrder = 3; scene.add(gut);
  const hg = glow(0xff2040, 0.12); h.add(hg);
  return { b, C, N, S, st, stomach, oes, heart: h, gut, mp };
}

// ============ 3: gum slides down behind the heart ============
function s_gullet({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); darkSky(scene);
  const X = xrayBoy(scene);
  const gum = gumPiece(0.012, 4, gumMat(1.2)); scene.add(gum);
  const gl = glow(0xff4fa0, 0.09); scene.add(gl);
  const c = cam(30);
  const hb = at(9.02, 3);           // "heart"
  return { scene, camera: c, update(t) {
    const u = kf(t, [[0, 0.05], [2.9, 0.97]], x => x);
    const p = X.oes.curve.getPointAt(u);
    gum.position.copy(p); gum.rotation.set(t * 2, t, 0); gl.position.copy(p);
    const beat = Math.pow(Math.max(0, Math.sin(t * 2 * Math.PI * 1.6)), 6);
    X.heart.scale.setScalar(0.62 * (1 + 0.14 * beat + 0.1 * range(t, hb - 0.1, hb + 0.1) * (1 - range(t, hb + 0.3, hb + 0.6))));
    const tgt = p.clone().lerp(X.heart.position, 0.25 * range(t, 1.2, 2.2));
    if (t < 1.45) lookFrom(c, tgt, lerp(0.62, 0.52, t / 1.45), 0.55 - t * 0.1, 0.08, 30);
    else lookFrom(c, tgt, lerp(0.34, 0.28, range(t, 1.45, 2.9)), -0.75 + (t - 1.45) * 0.15, 0.18, 30);
    return { bloom: 1.2, exposure: 1.05, dof: { focus: c.position.distanceTo(tgt), aperture: 0.002, maxblur: 0.008 } };
  } };
}

// ============ stomach interior (shots 4, 5, 6) ============
function stomachRoom(scene) {
  scene.userData.sky.visible = false; scene.background = new THREE.Color(0x3a0610);
  scene.children.filter(o => o.isDirectionalLight || o.isHemisphereLight).forEach(o => { o.intensity *= 0.45; });
  const room = new THREE.Mesh(new THREE.SphereGeometry(2.2, 64, 48), fleshMat({ side: THREE.BackSide })); room.scale.set(1.3, 0.85, 1.0); scene.add(room);
  // stomach folds (rugae): long soft ridges on the walls
  const fm = fleshMat();
  for (let i = 0; i < 14; i++) {
    const a = i / 14 * Math.PI * 2;
    const pts = []; for (let k = 0; k <= 8; k++) { const v = k / 8; pts.push(V(Math.cos(a + Math.sin(v * 3) * 0.1) * 2.6 * Math.sin(0.4 + v * 1.9), 1.7 - v * 2.6, Math.sin(a + Math.sin(v * 3) * 0.1) * 2.05 * Math.sin(0.4 + v * 1.9))); }
    const r = tubeAlong(pts, 0.09, fm, 60); scene.add(r);
  }
  const pool = acidPool(2.7); pool.position.y = -0.55; scene.add(pool);
  const top = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.09, 16, 40), fm); top.rotation.x = Math.PI / 2; top.position.set(-0.3, 1.82, 0); scene.add(top);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.27, 40), new THREE.MeshBasicMaterial({ color: 0x1a0205 })); hole.rotation.x = Math.PI / 2; hole.position.set(-0.3, 1.86, 0); scene.add(hole);
  const gL = new THREE.PointLight(0x7cff3a, 6, 4, 1.4); gL.position.set(0, -0.3, 0.3); scene.add(gL);
  const pL = new THREE.PointLight(0xff8aa0, 4, 6, 1.2); pL.position.set(0.6, 1.0, 1.2); scene.add(pL);
  const fog = new THREE.Mesh(new THREE.PlaneGeometry(8, 1.2), new THREE.MeshBasicMaterial({ color: 0x9cff60, transparent: true, opacity: 0.08, depthWrite: false })); fog.position.set(0, -0.3, -1.2); scene.add(fog);
  return { pool, holePos: V(-0.3, 1.8, 0) };
}

function s_drop({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const R = stomachRoom(scene);
  const gum = gumPiece(0.12, 5, gumMat(0.5)); scene.add(gum);
  const bub = bubbles(50, { area: 3, rise: 0.4, size: 0.04, y0: -0.6, seed: 2 }); scene.add(bub);
  const spl = sparks(80, { speed: 2.2, spread: 0.6, gravity: -5, life: 0.7, color: [0.5, 1, 0.2], size: 0.07, dir: V(0, 1, 0) }); scene.add(spl);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.02, 8, 64), new THREE.MeshBasicMaterial({ color: 0xc8ff80, transparent: true })); ring.rotation.x = Math.PI / 2; scene.add(ring);
  const c = cam(55);
  const hit = 0.62;
  return { scene, camera: c, update(t) {
    R.pool.update(t + 10); bub.update(t + 10);
    const y = t < hit ? lerp(1.75, -0.5, easeIn(t / hit)) : -0.5 + Math.sin(range(t, hit, hit + 0.5) * Math.PI) * 0.1 - 0.05;
    gum.position.set(lerp(-0.3, -0.15, range(t, 0, hit)), y, 0); gum.rotation.set(t * 4, t * 3, 0);
    const sq = t > hit ? 1 - 0.3 * Math.sin(range(t, hit, hit + 0.25) * Math.PI) : 1;
    gum.scale.set(2 - sq, sq, 2 - sq);
    spl.position.set(-0.15, -0.5, 0); spl.update(t - hit);
    const ru = range(t, hit, hit + 0.6); ring.visible = t > hit; ring.position.set(-0.15, -0.53, 0); ring.scale.setScalar(0.1 + ru * 1.2); ring.material.opacity = 1 - ru;
    place(c, [0.9, -0.25 + t * 0.1, 1.5], [-0.2, lerp(0.8, -0.35, smooth(t / 0.9)), 0]);
    addShake(c, t, t > hit ? 4 * (1 - range(t, hit, hit + 0.4)) : 0.5, 5);
    return { bloom: 0.7, flash: t > hit && t < hit + 0.08 ? [180, 255, 120, 0.35] : null };
  } };
}

// acid eats a nail
function s_acid({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const R = stomachRoom(scene);
  const bub = bubbles(90, { area: 2.4, rise: 0.5, size: 0.045, y0: -0.6, seed: 3 }); scene.add(bub);
  const n = nail(); n.scale.setScalar(1.6); scene.add(n);
  const fizz = bubbles(60, { area: 0.12, rise: 0.35, size: 0.014, y0: -0.58, seed: 8, life: 0.5, color: 0xeaffc0 }); scene.add(fizz);
  const gl = glow(0x9cff40, 0.6); scene.add(gl);
  const c = cam(45);
  return { scene, camera: c, update(t) {
    R.pool.update(t + 20); bub.update(t + 20); fizz.update(t);
    const dip = kf(t, [[0, 0.6], [0.6, -0.05], [3, -0.25]]);
    const melt = range(t, 0.7, 2.8);
    n.position.set(0.05, dip, 0.1); n.rotation.z = 0.15;
    n.children.forEach(ch => { ch.scale.x = ch.scale.z = 1 - melt * 0.55; });
    n.children[1].visible = melt < 0.5;
    fizz.position.set(0.05, 0, 0.1); fizz.visible = t > 0.6;
    gl.position.set(0.05, -0.5, 0.1); gl.material.opacity = 0.4 + 0.3 * Math.sin(t * 20) * range(t, 0.6, 0.9);
    const k = smooth(t / 3);
    if (t < 1.5) place(c, [lerp(0.9, 0.6, k), lerp(-0.05, -0.18, k), lerp(1.4, 1.0, k)], [0.05, -0.3, 0.1]);
    else place(c, [lerp(-0.3, -0.2, range(t, 1.5, 3)), -0.15, lerp(1.0, 0.85, range(t, 1.5, 3))], [0.05, -0.4, 0.1]);
    addShake(c, t, 0.6, 7);
    return { bloom: 0.45, exposure: 0.9, dof: { focus: c.position.distanceTo(V(0.05, -0.3, 0.1)), aperture: 0.004, maxblur: 0.01 } };
  } };
}

// acid attacks gum -> nothing happens
function s_attack({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const R = stomachRoom(scene);
  const gum = gumPiece(0.12, 5, gumMat(0.35)); gum.position.set(0, -0.5, 0); scene.add(gum);
  const bub = bubbles(70, { area: 2, rise: 0.45, size: 0.05, y0: -0.6, seed: 4 }); scene.add(bub);
  const hits = [0.2, 0.45, 0.7, 0.9, 1.1].map((h, i) => { const s = sparks(30, { speed: 1.2, spread: 0.8, gravity: -3, life: 0.4, color: [0.6, 1, 0.3], size: 0.05, seed: 20 + i, dir: V(Math.cos(i * 2), 0.6, Math.sin(i * 2)) }); scene.add(s); return [h, s]; });
  const darts = [0, 1, 2, 3, 4].map(i => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshPhysicalMaterial({ color: 0xa8ff50, emissive: 0x6aff20, emissiveIntensity: 0.6, clearcoat: 1 })); scene.add(m); return m; });
  const glint = glow(0xffffff, 0.0); scene.add(glint);
  const calm = at(15.17, 6);         // "nothing"
  const c = cam(40);
  return { scene, camera: c, update(t) {
    R.pool.update(t + 30); bub.update(t + 30);
    hits.forEach(([h, s], i) => {
      const a = i * 2.0, from = V(Math.cos(a) * 1.2, -0.45, Math.sin(a) * 1.2);
      const u = range(t, h - 0.25, h);
      darts[i].visible = u > 0 && u < 1; darts[i].position.lerpVectors(from, V(0, -0.45, 0), easeIn(u));
      s.position.set(Math.cos(a) * 0.12, -0.45, Math.sin(a) * 0.12); s.update(t - h);
    });
    const jolt = hits.reduce((acc, [h]) => acc + Math.exp(-(((t - h) / 0.05) ** 2)), 0);
    gum.position.y = -0.5 + jolt * 0.02; gum.rotation.y = t * 0.3;
    const g = range(t, calm + 0.3, calm + 0.45) * (1 - range(t, calm + 0.75, calm + 1.0));
    glint.position.set(0.06, -0.4, 0.12); glint.scale.setScalar(g * 0.22); glint.material.rotation = t;
    const k = smooth(range(t, calm, 2.58));
    place(c, [lerp(0.8, 0.35, k), lerp(-0.1, -0.33, k), lerp(1.0, 0.55, k)], [0, -0.48, 0]);
    if (t < calm) addShake(c, t, 1 + jolt * 3, 9);
    return { bloom: 0.35, exposure: 0.85, dof: { focus: c.position.distanceTo(V(0, -0.48, 0)), aperture: 0.004, maxblur: 0.012 } };
  } };
}

// ============ 7: gum = rubber (breaks apart, base stretches) ============
function s_rubber({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 });
  const R = rng(9);
  const gum = gumPiece(0.12, 5, gumMat(0.15)); gum.position.set(0, 0.25, 0); scene.add(gum);
  const base = gumPiece(0.09, 11, new THREE.MeshPhysicalMaterial({ color: 0xf08ab0, roughness: 0.5, clearcoat: 0.4, sheen: 0.6 })); base.position.set(0, 0.25, 0); scene.add(base);
  const bits = [];
  for (let i = 0; i < 26; i++) {
    const sugar = i % 3 !== 0;
    const m = sugar ? new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.03), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.2, transmission: 0.3, clearcoat: 1 }))
      : new THREE.Mesh(new THREE.SphereGeometry(0.02, 16, 12), new THREE.MeshPhysicalMaterial({ color: [0xff4fa0, 0xffd21a, 0x48d6ff][i % 3 === 0 ? (i / 3) % 3 : 0], emissive: 0xff2a80, emissiveIntensity: 0.3, clearcoat: 1 }));
    const d = V(R() - 0.5, R() * 0.8 - 0.2, R() - 0.5).normalize();
    m.castShadow = true; scene.add(m); bits.push([m, d, R()]);
  }
  const burst = at(16.84, 7);      // "made"
  const pull = at(17.9, 7);        // "your" -> stretch
  const snap = at(18.96, 7);       // "break"
  const c = cam(34);
  return { scene, camera: c, update(t) {
    const pre = 1 + 0.05 * Math.sin(t * 9) * range(t, burst - 0.4, burst);
    gum.visible = t < burst; gum.scale.setScalar(pre); gum.rotation.y = t * 0.6;
    base.visible = t >= burst; base.rotation.y = t * 0.4;
    const u = range(t, burst, burst + 0.9);
    bits.forEach(([m, d, r]) => {
      m.visible = t >= burst && u < 1;
      m.position.set(d.x * easeOut(u) * 0.45, 0.25 + d.y * easeOut(u) * 0.35 - u * u * 0.08, d.z * easeOut(u) * 0.45);
      m.rotation.set(t * 4 * r, t * 3, 0); m.scale.setScalar(1 - u * 0.9);
    });
    const st = range(t, pull, pull + 0.45) * (1 - range(t, snap, snap + 0.12));
    const wob = t > snap ? Math.sin((t - snap) * 30) * Math.exp(-(t - snap) * 5) * 0.25 : 0;
    base.scale.set(1 + st * 2.4 + wob, 1 - st * 0.45 - wob * 0.4, 1 - st * 0.35);
    const k = smooth(t / 3.38);
    if (t < burst + 0.5) place(c, [lerp(-0.25, -0.1, range(t, 0, burst + 0.5)), 0.32, lerp(0.85, 0.65, range(t, 0, burst + 0.5))], [0, 0.25, 0]);
    else place(c, [lerp(0.7, 0.5, range(t, burst + 0.5, 3.38)), 0.2, lerp(1.55, 1.35, range(t, burst + 0.5, 3.38))], [0, 0.25, 0]);
    if (t > snap) addShake(c, t, 2.5 * Math.exp(-(t - snap) * 4), 4);
    return { bloom: 0.5 };
  } };
}

// ============ 8: stomach squeezes, gum shoved into 8 m of gut ============
function s_squeeze({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); darkSky(scene);
  const X = xrayBoy(scene);
  const gum = gumPiece(0.011, 4, gumMat(1.4)); scene.add(gum);
  const gl = glow(0xff4fa0, 0.08); scene.add(gl);
  // glowing trace that runs along the gut
  const trace = new THREE.Mesh(new THREE.TubeGeometry(X.gut.curve, 400, 0.0032, 8), new THREE.MeshBasicMaterial({ color: 0xffe14a, transparent: true, opacity: 0.85, toneMapped: false }));
  trace.scale.setScalar(1); trace.renderOrder = 4; scene.add(trace);
  const idx = trace.geometry.index.count;
  const sq = at(20.61, 8), shove = at(21.74, 8), eight = at(22.55, 8);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const pulse = range(t, sq - 0.2, shove + 0.3) * Math.max(0, Math.sin((t - sq) * 14));
    X.stomach.scale.set(1 - pulse * 0.22, 1 + pulse * 0.1, 1 - pulse * 0.15);
    let p;
    if (t < shove) { p = X.st.clone().add(V(Math.sin(t * 5) * 0.012 * (1 + pulse), -0.01 + Math.cos(t * 4) * 0.006, 0)); }
    else p = X.gut.curve.getPointAt(easeOut(range(t, shove, 4.79)) * 0.3);
    gum.position.copy(p); gl.position.copy(p); gum.rotation.set(t * 2, t * 3, 0);
    const tr = range(t, eight - 0.1, eight + 1.4);
    trace.geometry.setDrawRange(0, Math.floor(idx * tr / 6) * 6); trace.visible = tr > 0;
    // camera: tight on the stomach, then pulls back to the whole belly
    const k = smooth(range(t, shove - 0.3, eight + 0.4));
    const tgt = X.st.clone().lerp(X.S.clone().add(V(0, 0.04, 0)), k);
    lookFrom(c, tgt, t < shove ? lerp(0.42, 0.36, t / shove) : lerp(0.45, 0.95, k), t < shove ? 0.35 + t * 0.05 : -0.6 + k * 0.5, t < shove ? 0.12 : 0.2, 30);
    if (t > sq && t < shove + 0.3) addShake(c, t, 1.2 * pulse, 2);
    return { bloom: 1.2, dof: { focus: c.position.distanceTo(tgt), aperture: 0.0015, maxblur: 0.006 } };
  } };
}

// ============ 9: riding through the gut with food ============
function s_ride({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  scene.userData.sky.visible = false; scene.background = new THREE.Color(0x2a0408);
  const pts = []; for (let i = 0; i <= 20; i++) pts.push(V(Math.sin(i * 0.9) * 1.4, Math.cos(i * 0.55) * 0.8, -i * 1.6));
  const fm = fleshMat({ side: THREE.BackSide, color: 0xffb09a });
  const tube = tubeAlong(pts, 0.55, fm, 500); scene.add(tube);
  const fr = fleshMat({ color: 0xffb09a });
  for (let i = 1; i < 70; i++) { const u = i / 70, p = tube.curve.getPointAt(u), tg = tube.curve.getTangentAt(u); const r = new THREE.Mesh(new THREE.TorusGeometry(0.53, 0.06, 10, 48), fr); r.position.copy(p); r.lookAt(p.clone().add(tg)); scene.add(r); }
  const gum = gumPiece(0.11, 6, gumMat(0.6)); scene.add(gum);
  const gl = glow(0xff4fa0, 0.6); scene.add(gl);
  const R = rng(12), food = [];
  for (let i = 0; i < 26; i++) { const f = foodBit(['pea', 'carrot', 'crumb'][i % 3], i); f.scale.setScalar(1.2 + R()); scene.add(f); food.push([f, R() * 0.9, R() * 6, 0.2 + R() * 0.3]); }
  const lamp = new THREE.PointLight(0xfff0e0, 5, 5, 1.3); scene.add(lamp);
  const c = cam(68);
  return { scene, camera: c, update(t) {
    const gu = 0.06 + t / 2.54 * 0.55, cu = gu - 0.035;
    const g = tube.curve.getPointAt(gu), cp = tube.curve.getPointAt(cu);
    gum.position.copy(g); gum.rotation.set(t * 2, t * 1.3, 0); gl.position.copy(g);
    food.forEach(([f, u0, ph, rad]) => {
      const u = clamp(u0 + t * 0.2); const p = tube.curve.getPointAt(u);
      f.position.set(p.x + Math.cos(ph + t) * rad, p.y + Math.sin(ph + t) * rad, p.z); f.rotation.set(t + ph, t * 2, 0);
    });
    c.position.copy(cp).add(V(0, 0.12, 0)); c.up.set(0, 1, 0); c.lookAt(tube.curve.getPointAt(gu + 0.02));
    lamp.position.copy(cp);
    return { bloom: 0.6 };
  } };
}

// ============ 10: out the other end (flush) ============
function s_flush({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  const tl = canvasTiles(); const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshStandardMaterial({ map: tl, roughness: 0.3 })); floor.rotation.x = -Math.PI / 2; floor.position.y = -0.3; scene.add(floor);
  const T = toilet(); scene.add(T);
  const gum = gumPiece(0.03, 8, gumMat(0.3)); scene.add(gum);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    T.update(t);
    const u = range(t, 0.1, 1.4), a = u * 12, r = 0.15 * (1 - u);
    gum.position.set(Math.cos(a) * r, -0.11 - u * 0.05, Math.sin(a) * r * 1.25); gum.scale.setScalar(1 - u * 0.8); gum.visible = u < 0.98;
    c.up.set(Math.sin(t * 1.5), 0, -Math.cos(t * 1.5));
    c.position.set(0, lerp(1.0, 0.55, smooth(t / 1.54)), 0.001); c.lookAt(0, -0.1, 0);
    return {};
  } };
}
function canvasTiles() {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? '#e9f6fb' : '#bfe6f3'; g.fillRect(x * 64, y * 64, 64, 64); }
  g.strokeStyle = '#ffffff'; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 256); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(256, i * 64); g.stroke(); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ============ 11: "Seven years? More like three days." boy grins, mom surprised ============
function s_laugh({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const b = makePerson(BOY); b.root.position.set(-0.12, 0, 0.1); b.root.rotation.y = 0.6; scene.add(b.root);
  const m = makePerson(MOM); m.root.position.set(0.16, 0, -0.12); m.root.rotation.y = -0.7; scene.add(m.root);
  const c = cam(32);
  const three = at(30.11, 11);
  return { scene, camera: c, update(t) {
    relax(b, t, { neck: [-0.3, -0.2, 0], head: [-0.1, 0, 0.08 * Math.sin(t * 6)], lSh: [-0.2, 0, 1.0], lEl: [-1.4, 0, 0], rSh: [0.05, 0, -0.2] });
    b.setHand('l', 'point');
    b.setFace({ smile: 1, wide: 0.2, brow: 0.5, look: [0.4, 0.5], blink: blinkAt(t, [1.2]) });
    const sur = range(t, 0.1, 0.3), laugh = range(t, three, three + 0.25);
    relax(m, t, { neck: [0.35, 0.25, 0], chest: [0.2, 0, 0], drop: -0.04, head: [0.1, 0, laugh * Math.sin(t * 14) * 0.05], spine: [-sur * 0.06 + laugh * 0.08, 0, 0], rSh: [0.05 - laugh * 0.6, 0, -0.14 - laugh * 0.2], rEl: [-0.3 - laugh * 1.6, 0, 0] });
    m.setFace({ wide: sur * (1 - laugh), o: sur * 0.45 * (1 - laugh), brow: 0.8 * sur * (1 - laugh) + laugh * 0.3, smile: laugh, blink: laugh * 0.25, look: [-0.4, -0.4] });
    if (t >= three) { const mh2 = m.headPos(); place(c, [mh2.x - 0.5, mh2.y - 0.1, mh2.z + 0.75], [mh2.x, mh2.y - 0.1, mh2.z]); return { dof: { focus: 0.9, aperture: 0.0015, maxblur: 0.008 } }; }
    const k = smooth(t / 2.29), bh = b.headPos(), mh = m.headPos();
    const mid = bh.clone().lerp(mh, 0.5);
    place(c, [mid.x + lerp(-0.3, 0.1, k), mid.y - 0.05, mid.z + lerp(1.85, 1.6, k)], [mid.x, mid.y - 0.04, mid.z]);
    return { dof: { focus: 1.75, aperture: 0.0008, maxblur: 0.005 } };
  } };
}

// ============ 12: whole pack every day ============
function s_pack({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 });
  const b = makePerson(BOY); scene.add(b.root);
  const pk = gumPack(); scene.add(pk);
  const R = rng(4);
  const pieces = []; for (let i = 0; i < 7; i++) { const p = gumPiece(0.012, 30 + i, gumMat(0.2)); scene.add(p); pieces.push([p, 0.15 + i * 0.25, R()]); }
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const chomp = Math.sin(t * 16);
    relax(b, t, { neck: [-0.05, 0, 0], lSh: [-0.9, 0, 0.35], lEl: [-1.5, 0, 0], rSh: [0.05, 0, -0.14], rEl: [-0.3, 0, 0] });
    b.setHand('l', 'hold'); b.setHand('r', 'pinch');
    const fill = range(t, 0.1, 1.9);
    b.setFace({ puff: fill, jaw: 0.1 + 0.15 * Math.max(0, chomp), brow: 0.4, wide: 0.3, smile: 0.2, look: [0, -0.2] });
    b.root.updateMatrixWorld(true);
    const hp0 = b.headPos();
    const ht = b.real ? hp0.clone().add(V(0.13, -0.36, 0.24)) : hp0.clone().add(V(0.1, -0.13, 0.2));
    arm(b, 'l', ht, hp0.clone().add(V(0.4, -0.5, 0)), V(0, 0, 1), 0.3 * 0.72, 0.335 * 0.72);
    const lw = b.j.lWr.localToWorld(V(0, -0.07, 0.03));
    pk.position.copy(lw); pk.rotation.set(0.3, 0.4, 0.2);
    const mp = b.mouthPos();
    pieces.forEach(([p, t0, r]) => {
      const u = range(t, t0, t0 + 0.28);
      p.visible = u > 0 && u < 1;
      const a = pk.position.clone().add(V(0, 0.03, 0.02));
      p.position.lerpVectors(a, mp, easeInOut(u)); p.position.y += Math.sin(u * Math.PI) * 0.015; p.rotation.set(t * 5, r * 4, 0);
    });
    const hp = b.headPos();
    place(c, [0.1, hp.y - 0.06, hp.z + 0.78 - fill * 0.12], [hp.x, hp.y - 0.12, hp.z]);
    addShake(c, t, 1.4, 6);
    return { dof: { focus: 0.6, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 13: pieces glue into a giant ball that blocks everything ============
function s_ball({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); darkSky(scene);
  const X = xrayBoy(scene);
  const meet = 0.55, mp = X.gut.curve.getPointAt(meet);
  const R = rng(6);
  const pcs = []; for (let i = 0; i < 12; i++) { const p = gumPiece(0.008, 50 + i, gumMat(1.0)); scene.add(p); pcs.push([p, R() * 0.4, 0.2 + i * 0.12]); }
  const ball = gumPiece(0.02, 60, gumMat(0.9)); ball.position.copy(mp); scene.add(ball);
  const bulge = new THREE.Mesh(new THREE.SphereGeometry(0.03, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xff9a6a, transparent: true, opacity: 0.35, emissive: 0xff5030, emissiveIntensity: 0.3, depthWrite: false })); bulge.position.copy(mp); scene.add(bulge);
  const alarm = glow(0xff1020, 0.2); alarm.position.copy(mp); scene.add(alarm);
  const food = []; for (let i = 0; i < 8; i++) { const f = foodBit(['pea', 'carrot', 'crumb'][i % 3], 70 + i); f.scale.setScalar(0.12); scene.add(f); food.push([f, i]); }
  const ballW = at(34.98, 13), blocks = at(35.64, 13);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    let n = 0;
    pcs.forEach(([p, u0, t0]) => {
      const u = range(t, t0, t0 + 0.9);
      p.position.copy(X.gut.curve.getPointAt(lerp(u0, meet, easeInOut(u)))); p.rotation.set(t * 3, t * 2, 0);
      p.visible = u < 1; if (u >= 1) n++;
    });
    const grow = n / pcs.length;
    ball.scale.setScalar(0.4 + grow * 1.0 + range(t, ballW - 0.1, ballW + 0.2) * 0.25);
    bulge.scale.setScalar(0.5 + grow * 0.6 + range(t, ballW - 0.1, ballW + 0.2) * 0.2);
    food.forEach(([f, i]) => { const u = Math.min(meet - 0.012 - i * 0.008, (meet - 0.25) + t * 0.12 - i * 0.01); f.position.copy(X.gut.curve.getPointAt(clamp(u))); f.rotation.set(t, i, 0); });
    const al = range(t, blocks - 0.1, blocks + 0.1);
    alarm.scale.setScalar(0.2 + al * (0.25 + 0.12 * Math.sin(t * 18)));
    const k = smooth(range(t, 0, ballW));
    if (t < ballW) lookFrom(c, mp.clone().lerp(X.S, 0.4 * (1 - k)), lerp(0.95, 0.5, k), 0.4 - k * 0.25, 0.12, 30);
    else lookFrom(c, mp, lerp(0.42, 0.36, range(t, ballW, 4.04)), -0.3, 0.65, 30);
    if (t > blocks) addShake(c, t, 2.5 * Math.exp(-(t - blocks) * 3), 3);
    return { bloom: 1.3, flash: t > blocks ? [255, 0, 20, 0.22 * (0.5 + 0.5 * Math.sin(t * 16)) * Math.exp(-(t - blocks) * 1.5)] : null, dof: { focus: c.position.distanceTo(mp), aperture: 0.0015, maxblur: 0.006 } };
  } };
}

// ============ 14: doctors pull it out ============
function s_doctor({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5, sunDir: [1, 6, 3] });
  const tray = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.02, 0.45), new THREE.MeshPhysicalMaterial({ color: 0xcfd6de, metalness: 1, roughness: 0.25 })); tray.position.y = 0.6; scene.add(tray);
  const ball = gumPiece(0.075, 71, gumMat(0.2)); scene.add(ball);
  const strands = []; for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.006, 1, 8), gumMat(0.2)); scene.add(s); strands.push([s, (i - 1.5) * 0.03]); }
  const gL = glove(1), gR = glove(-1); scene.add(gL, gR);
  const fc = forceps(); scene.add(fc);
  const doc = makePerson({ kind: 'man', skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', shirt: 0x2bb3a0, trim: 0x2bb3a0, pants: 0x2bb3a0, shoes: 0xffffff, sleeves: 'short' });
  doc.root.position.set(0.05, -0.62, -0.55); scene.add(doc.root);
  if (doc.real) doc.meshes.forEach(o => { if (/casualsuit|suit/i.test(o.name) && o.material) { o.material = o.material.clone(); o.material.color = new THREE.Color(0x3fd0b8); } });
  const mask = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16, 0, Math.PI * 2, 0.6, 1.4), new THREE.MeshStandardMaterial({ color: 0x8fd6ff, side: THREE.DoubleSide })); if (doc.real) { mask.position.set(0, +(QS.get('my') || -0.045), +(QS.get('mz') || 0.06)); mask.scale.set(0.85, 0.75, 0.8); } else { mask.position.set(0, 0.04, 0.035); mask.scale.set(1.25, 1, 1.25); } doc.head.head.add(mask);
  const hat = new THREE.Mesh(new THREE.SphereGeometry(0.115, 24, 16, 0, Math.PI * 2, 0, 1.5), new THREE.MeshStandardMaterial({ color: 0x2bb3a0 })); if (doc.real) { hat.position.set(0, 0.085, -0.01); hat.scale.setScalar(0.82); } else hat.position.y = 0.11; doc.head.head.add(hat);
  const pull = at(37.89, 14);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    relax(doc, t, { spine: [0.25, 0, 0], neck: [0.3, 0, 0], lSh: [-0.9, 0, 0.2], rSh: [-0.9, 0, -0.2], lEl: [-0.9, 0, 0], rEl: [-0.9, 0, 0] });
    doc.setFace({ brow: 0.2, look: [0, -0.6], blink: blinkAt(t, [1.0]) });
    const lift = easeInOut(range(t, pull - 0.3, 2.83));
    const bp = V(0, 0.68 + lift * 0.32, 0.05 + lift * 0.12);
    ball.position.copy(bp); ball.rotation.set(0.2, t * 0.5, 0);
    fc.position.copy(bp).add(V(0, 0.07, 0)); fc.open(0.2); fc.rotation.x = 0.0;
    gR.position.copy(bp).add(V(0.02, 0.31, 0)); gR.rotation.set(Math.PI, 0, 0.1);
    gL.position.set(-0.22, 0.66 + lift * 0.05, 0.1); gL.rotation.set(-0.4, 0, -0.6);
    if (doc.real) { gL.visible = gR.visible = false; fc.visible = false; hat.visible = false; mask.visible = !!QS.get('mask'); arm(doc, 'r', bp.clone().add(V(0.02, 0.075, 0.01))); }
    strands.forEach(([s, x]) => {
      const a = V(x, 0.615, 0.04), bb = bp.clone().add(V(x * 0.8, -0.06, 0));
      const L = a.distanceTo(bb); s.visible = lift > 0.02 && lift < 0.95;
      s.position.copy(a).add(bb).multiplyScalar(0.5); s.scale.set(1 - lift * 0.6, L, 1 - lift * 0.6);
      s.quaternion.setFromUnitVectors(V(0, 1, 0), bb.clone().sub(a).normalize());
    });
    const k = smooth(t / 2.83);
    place(c, [lerp(0.3, 0.12, k), lerp(0.85, 1.0, k), lerp(1.2, 0.9, k)], [0, 0.85 + lift * 0.18, -0.15]);
    return { dof: { focus: c.position.distanceTo(bp), aperture: 0.002, maxblur: 0.01 } };
  } };
}

const FN = [s_chew, s_mom, s_dive, s_gullet, s_drop, s_acid, s_attack, s_rubber, s_squeeze, s_ride, s_flush, s_laugh, s_pack, s_ball, s_doctor];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 1: [at(4.25, 1)], 2: [0.62], 3: [1.45], 5: [1.5], 7: [at(16.84, 7) + 0.5], 8: [at(21.74, 8)], 11: [at(30.11, 11)], 13: [at(34.98, 13)] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
