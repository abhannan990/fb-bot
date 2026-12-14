// "What Happens If Your Dog Eats Your Cash?" — AH MARKETS Short, three.js (new cast: curly doodle, two owners, teller, lab expert)
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { makeDog, bill, billStack, billMat, scrap, envelope, kitchen, sink, tapeStrip, tapeRoll, tweezers, magnifier, lightTable, burnt,
  caseBox, bankWindow, meter, redX, grassStage, poopBag, glow, BILL_W, BILL_H, shadowAll } from './cashprops.js';
import { toXray, glove } from './gumprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
// word time (absolute) with a fallback, and local-in-shot version
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
const at = (w, lid, beat, fbLocal = 0.3) => Wd(w, lid, B(beat) + fbLocal) - B(beat);
export const LABELS = [
  [Wd('dollars', 'l1', 1.0), B(1) - 0.05, '$4,000', 84],
  [Wd('chewed', 'l3', B(2) + 0.6), B(3) - 0.05, 'CHEWED TO BITS', 60],
  [Wd('washed', 'l5', B(4) + 0.3), B(5) - 0.05, 'WASHED 3 TIMES', 60],
  [Wd('secret', 'l7', B(6) + 1.2), B(7) - 0.05, 'THE 50% RULE', 70],
  [Wd('half', 'l8', B(7) + 1.0), B(8) - 0.05, 'MORE THAN 50% = FULL VALUE', 38],
  [Wd('nothing', 'l10', B(9) + 1.4), B(10) - 0.05, '50% OR LESS = $0', 52],
  [Wd('experts', 'l11', B(10) + 1.2), B(10) + D(10) * 0.75, 'U.S. CASH EXPERTS', 54],
  [Wd('cases', 'l12', B(11) + 1.0), B(12) - 0.05, '22,000+ CASES A YEAR', 46],
  [Wd('back', 'l13', B(12) + 1.6), B(13) - 0.05, 'MOST OF IT BACK', 58],
];

// ---------- cast (new for this reel) ----------
export const MAN = { kind: 'man', skin: SKIN.brown, hair: 0x1c120c, hairStyle: 'short', shirt: 0x2e9e5b, trim: 0xffffff, pants: 0x2d3440, shoes: 0x8a5a2b, eyes: 0x3a2212 };
export const WOMAN = { kind: 'woman', skin: SKIN.light, hair: 0xa8461e, hairStyle: 'bob', shirt: 0x7a3fd0, trim: 0xffffff, pants: 0x30425e, shoes: 0xffffff, eyes: 0x2f6a3a };
const TELLER = { kind: 'man', skin: SKIN.dark, hair: 0x111111, hairStyle: 'short', shirt: 0xf4f6fa, trim: 0x1d3a6b, pants: 0x1d3a6b, shoes: 0x111111, sleeves: 'long', eyes: 0x2a1a10 };
const EXPERT = { kind: 'woman', skin: SKIN.tan, hair: 0x1a1a1a, hairStyle: 'bob', shirt: 0xffffff, trim: 0xdde6f0, pants: 0x34405a, shoes: 0x222222, sleeves: 'long', eyes: 0x3a2a1a };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
function skyTo(scene, top, mid, hor, fl) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl);
}
const GLOVE = new THREE.MeshPhysicalMaterial({ color: 0x3f8cff, roughness: 0.35, clearcoat: 0.6, sheen: 0.4 });
function gloveUp(p) { for (const s of ['l', 'r']) p.j[s + 'Wr'].traverse(o => { if (o.isMesh) o.material = GLOVE; }); }
// a hand holding target (world) with a sensible elbow
function reach(p, side, tgt, out = 0.4) {
  p.root.updateMatrixWorld(true);
  const s = side === 'r' ? -1 : 1;
  const pole = p.root.localToWorld(V(s * out, 0.7, -0.35));
  const hint = p.root.localToWorld(V(0, 1, 0)).sub(p.root.getWorldPosition(V()));
  ikArm(p, side, tgt, pole, hint, 0.3, 0.335);
}
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };

// flying scraps (deterministic ballistic)
function scrapBurst(scene, n, seed, { size = 0.02, spd = 1.2, up = 1.4, g = -3.5, spin = 9 } = {}) {
  const R = rng(seed), list = [];
  const mat = billMat(100);
  for (let i = 0; i < n; i++) {
    const m = scrap(seed * 100 + i, size * (0.6 + R() * 0.8), 100, mat); scene.add(m);
    const a = R() * Math.PI * 2;
    list.push({ m, v: V(Math.cos(a) * spd * (0.3 + R()), up * (0.4 + R()), Math.sin(a) * spd * (0.3 + R()) + 0.5), w: V(R() * spin, R() * spin, R() * spin), d: R() * 0.5 });
  }
  return {
    list,
    update(t, origin, t0 = 0) {
      for (const s of list) {
        const u = t - t0 - s.d * 0.6; s.m.visible = u > 0;
        if (u <= 0) continue;
        const drag = 1 - Math.exp(-u * 2.2);
        s.m.position.set(origin.x + s.v.x * drag / 2.2, origin.y + s.v.y * drag / 2.2 + 0.5 * g * 0.25 * u * u, origin.z + s.v.z * drag / 2.2);
        s.m.position.x += Math.sin(u * 5 + s.d * 9) * 0.03 * u;     // flutter
        s.m.rotation.set(s.w.x * u, s.w.y * u, s.w.z * u);
      }
    },
  };
}
// bills hanging from the dog's mouth
function mouthCash(dog) {
  const g = new THREE.Group();
  for (let i = 0; i < 3; i++) {
    const b = bill(i === 1 ? 50 : 100); b.bend(0.12 + i * 0.05);
    b.position.set((i - 1) * 0.05, 0.002 * i, 0.01 + i * 0.01); b.rotation.set(-Math.PI / 2 + 0.25, (i - 1) * 0.5, 0.15 * (i - 1)); g.add(b);
  }
  dog.hold.add(g); return g;
}

// ============ 0: hook — dog chomping cash, scraps flying ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const K = kitchen(); K.position.set(0, 0, -0.9); scene.add(K);
  const env = envelope(); env.position.set(0.5, K.topY, -0.75); env.rotation.y = 0.4; scene.add(env);
  const dog = makeDog(); dog.root.rotation.y = 0.25; scene.add(dog.root);
  const cash = mouthCash(dog);
  const burst = scrapBurst(scene, 46, 3, { spd: 1.3, up: 1.8 });
  const c = cam(30);
  const cut = D(0) * 0.48;
  return { scene, camera: c, update(t) {
    const chomp = Math.max(0, Math.sin(t * 15));
    dog.set({ t, jaw: 0.25 + chomp * 0.35, wag: 0.7, wagHz: 16, wide: 0.15, look: [0.1, -0.1], head: [-0.05 + chomp * 0.06, Math.sin(t * 3) * 0.12, Math.sin(t * 7) * 0.05], earBounce: 1.5, blink: blinkAt(t, [1.7]) });
    cash.rotation.z = Math.sin(t * 15) * 0.08;
    burst.update(t, dog.mouthPos(), 0.1);
    const hp = dog.headPos();
    if (t < cut) {      // nose-in close-up, pushing in
      const k = easeOut(t / cut);
      place(c, [hp.x + 0.15, hp.y + 0.04, hp.z + lerp(1.0, 0.72, k)], [hp.x, hp.y - 0.04, hp.z]);
      c.fov = 34; addShake(c, t, 1.4, 1);
      return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0016, maxblur: 0.01 } };
    }
    const k = easeOut(range(t, cut, D(0)));     // low wide: the whole mess
    place(c, [lerp(0.8, 0.95, k), 0.5, lerp(2.1, 1.9, k)], [0.05, 0.72, 0]);
    c.fov = 40; addShake(c, t, 1.0, 2);
    return { dof: { focus: 1.7, aperture: 0.0008, maxblur: 0.006 } };
  } };
}

// ============ 1: owners find the empty envelope ============
export const AI_BASE = {};          // shots that feed the AI clips (see witness/ai/hf-cash.txt)
function s_find({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const K = kitchen(); K.position.set(0, 0, -0.9); scene.add(K);
  const w = makePerson(WOMAN); w.root.position.set(-0.25, 0, -0.1); w.root.rotation.y = 0.2; scene.add(w.root);
  const m = makePerson(MAN); m.root.position.set(0.32, 0, -0.3); m.root.rotation.y = -0.25; scene.add(m.root);
  const env = envelope(); scene.add(env);
  { const R = rng(61); for (let i = 0; i < 9; i++) { const sc = scrap(600 + i, 0.014 + R() * 0.01); sc.rotation.set(-Math.PI / 2, 0, R() * 6); sc.position.set(0.05 + (R() - 0.5) * 0.4, K.topY + 0.001 + i * 0.0003, -0.62 + (R() - 0.5) * 0.12); scene.add(sc); } }
  const dog = makeDog(); dog.root.position.set(0.55, 0, 0.55); dog.root.rotation.y = -0.6; dog.root.scale.setScalar(0.9); scene.add(dog.root);
  const c = cam(32);
  const cut = D(1) * 0.42;
  return { scene, camera: c, update(t) {
    const shock = range(t, cut - 0.05, cut + 0.12);
    relax(w, t, { neck: [0.25 - shock * 0.3, 0, 0], head: [0.1 - shock * 0.2, 0, 0], spine: [-shock * 0.06, 0, 0] });
    reach(w, 'r', local(w, lerp(-0.14, -0.085, shock), lerp(1.2, 1.56, shock), lerp(0.2, 0.1, shock)), 0.5); w.setHand('r', 'open');
    reach(w, 'l', local(w, lerp(0.14, 0.085, shock), lerp(1.2, 1.56, shock), lerp(0.2, 0.1, shock)), 0.5); w.setHand('l', 'open');
    env.position.set(0.05, K.topY, -0.62); env.rotation.set(0, 0.35, 0);
    env.flap.rotation.x = -1.9 - Math.sin(t * 9) * 0.1;
    w.setFace({ wide: shock, o: shock * 0.85, brow: shock, look: [0, -0.6 + shock * 0.6], blink: blinkAt(t, [0.5]) });
    relax(m, t, { neck: [0.2 - shock * 0.35, -0.15, 0], spine: [-shock * 0.05, 0, 0] });
    m.setHand('l', 'open');
    m.setFace({ wide: shock * 0.9, jaw: shock * 0.5, brow: shock * 0.8, look: [-0.2, -0.4 + shock * 0.4] });
    dog.set({ t, wag: 0.8, wagHz: 13, look: [0.6, 0.3], head: [0.1, 0.4, 0.15], tongue: 0.6, jaw: 0.4, blink: blinkAt(t, [1.9]) });
    w.root.visible = m.root.visible = dog.root.visible = t >= cut;
    if (t < cut) {        // over the shoulder: empty envelope
      const k = easeOut(t / cut);
      const e = env.position; place(c, [e.x + lerp(0.2, 0.15, k), e.y + lerp(0.62, 0.5, k), e.z + lerp(0.6, 0.48, k)], [e.x, e.y, e.z - 0.02]);
      c.fov = 30;
      return { dof: { focus: c.position.distanceTo(env.position), aperture: 0.0012, maxblur: 0.008 } };
    }
    // two-shot of shocked faces (AI clip base)
    const k = easeOut(range(t, cut, D(1)));
    const mid = w.headPos().lerp(m.headPos(), 0.5);
    place(c, [mid.x - lerp(0.95, 0.85, k), mid.y - 0.05, mid.z + lerp(1.35, 1.2, k)], [mid.x + 0.02, mid.y - 0.07, mid.z]);
    c.fov = 32; addShake(c, t, 1.5 * (1 - k), 3);
    return { dof: { focus: 1.5, aperture: 0.0008, maxblur: 0.005 } };
  } };
}

// ============ 2: x-ray belly, scraps swirling ============
function s_xray({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x020a18, 0x062440, 0x0b4a70, 0x041020);
  const dog = makeDog(); dog.set({}); scene.add(dog.root);
  dog.root.updateMatrixWorld(true);
  toXray(dog.root, 0x7fe8ff);
  dog.root.traverse(o => { if (o.isInstancedMesh) o.visible = false; });
  const belly = dog.bellyPos();
  const st = new THREE.Mesh(new THREE.SphereGeometry(0.11, 48, 32), new THREE.MeshPhysicalMaterial({ color: 0xff6f8a, emissive: 0xff3050, emissiveIntensity: 0.35, transparent: true, opacity: 0.45, roughness: 0.3, depthWrite: false }));
  st.scale.set(1, 0.8, 1.3); st.position.copy(belly).add(V(0, 0.0, 0.1)); st.renderOrder = 3; scene.add(st);
  const mat = new THREE.MeshStandardMaterial({ map: billMat(100).map, emissive: 0x3cff8a, emissiveIntensity: 0.6, side: THREE.DoubleSide });
  const R = rng(8), bits = [];
  for (let i = 0; i < 70; i++) { const s = scrap(800 + i, 0.012 + R() * 0.008, 100, mat); s.renderOrder = 4; scene.add(s); bits.push({ s, a: R() * 6.28, r: 0.02 + R() * 0.07, y: (R() - 0.5) * 0.1, w: 1 + R() * 2 }); }
  const gl = glow(0x3cff8a, 0.5); gl.position.copy(st.position); scene.add(gl);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const churn = 1 + 0.15 * Math.sin(t * 7);
    st.scale.set(churn, 0.8 / churn, 1.3);
    for (const b of bits) {
      const a = b.a + t * b.w * 1.6;
      b.s.position.set(st.position.x + Math.cos(a) * b.r, st.position.y + b.y + Math.sin(t * 3 + b.a) * 0.01, st.position.z + Math.sin(a) * b.r * 1.3);
      b.s.rotation.set(a * 2, a, t * b.w);
    }
    const tg = st.position.clone();
    if (t < D(2) * 0.5) lookFrom(c, tg.clone().add(V(0, 0.12, 0)), lerp(2.7, 2.3, t / D(2)), 1.3 - t * 0.12, 0.12, 30);
    else lookFrom(c, tg, lerp(0.75, 0.62, range(t, D(2) * 0.5, D(2))), 0.6 + t * 0.1, 0.25, 30);
    return { bloom: 1.3, exposure: 1.05 };
  } };
}

// ============ 3: yard — waiting for it to come out ============
function s_yard({ makeStage }) {
  const scene = makeStage({ shadowSize: 3.5 });
  grassStage(scene);
  const dog = makeDog(); dog.root.position.set(0.35, 0, 0.35); dog.root.rotation.y = 1.2; scene.add(dog.root);
  const w = makePerson(WOMAN); w.root.position.set(-0.75, 0, -0.85); w.root.rotation.y = 0.45; scene.add(w.root); gloveUp(w);
  const m = makePerson(MAN); m.root.position.set(0.0, 0, -0.75); m.root.rotation.y = 0.15; scene.add(m.root); gloveUp(m);
  const bag = poopBag(); scene.add(bag);
  const stink = [];
  for (let i = 0; i < 5; i++) { const s = glow(0x8bd640, 0.18); scene.add(s); stink.push(s); }
  const c = cam(34);
  const cut = D(3) * 0.5;
  return { scene, camera: c, update(t) {
    dog.set({ t, walk: 0.6, wag: 0.7, look: [0, 0.2], head: [0.05, -0.3, 0], tongue: 0.5, jaw: 0.35, earBounce: 1 });
    dog.root.position.x = 0.35 + t * 0.2;
    // woman pinches her nose, man holds the bag at arm's length
    relax(w, t, { neck: [0.1, -0.2, 0], head: [0.05, 0, 0.08], spine: [-0.05, 0, 0] });
    reach(w, 'r', w.headPos().add(local(w, 0, 0, 0.13).sub(w.root.position)).add(V(0, -0.06, 0)));
    w.setHand('r', 'pinch');
    w.setFace({ brow: -0.6, worry: 0.7, smile: -0.6, puff: 0.3, blink: blinkAt(t, [0.9]) , look: [0.4, -0.2] });
    relax(m, t, { neck: [0.0, 0.3, 0], head: [-0.1, 0.25, 0.1], spine: [0.05, 0, 0] });
    const bp = t < cut ? local(m, -0.15, 1.1 + Math.sin(t * 4) * 0.01, 0.62) : local(m, -0.07, 1.42 + Math.sin(t * 4) * 0.01, 0.5); reach(m, 'r', bp, 0.6); m.setHand('r', 'pinch');
    bag.position.copy(bp).add(V(0, -0.13, 0)); bag.rotation.z = Math.sin(t * 5) * 0.2;
    m.setFace({ worry: 0.5, smile: -0.8, brow: -0.7, puff: 0.35, look: t < cut ? [-0.5, -0.4] : [-0.6, -0.1], blink: blinkAt(t, [1.4]) });
    stink.forEach((s, i) => { const u = (t * 0.6 + i / 5) % 1; s.position.copy(bag.position).add(V(Math.sin(u * 9 + i) * 0.05, 0.08 + u * 0.35, 0)); s.material.opacity = Math.sin(u * Math.PI) * 0.8; });
    if (t < cut) {      // wide: proud dog trotting past, owners behind
      const k = easeOut(t / cut);
      place(c, [lerp(2.3, 2.1, k), 1.05, 3.3], [0.0, 0.85, -0.3]); c.fov = 34;
      return { dof: { focus: 2.5, aperture: 0.0006, maxblur: 0.005 } };
    }
    const k = easeOut(range(t, cut, D(3)));      // close: the bag + faces
    const tg = bag.position.clone().lerp(m.headPos(), 0.5);
    const cp = local(m, 0.1, 1.5, lerp(1.15, 1.0, k)), lt = local(m, -0.02, 1.47, 0);
    place(c, [cp.x, cp.y, cp.z], [lt.x, lt.y, lt.z]); c.fov = 32;
    return { dof: { focus: c.position.distanceTo(tg), aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 4: washing scraps in the sink ============
function s_wash({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.2 });
  const K = kitchen(); K.position.set(0, 0, 0); scene.add(K); K.children[0].visible = false;
  const S = sink(); S.position.set(0, K.topY, 0); scene.add(S);
  const R = rng(14), bits = [], mat = billMat(100);
  for (let i = 0; i < 26; i++) { const s = scrap(500 + i, 0.022 + R() * 0.01, 100, mat); s.rotation.x = -Math.PI / 2; scene.add(s); bits.push({ s, x: (R() - 0.5) * 0.4, z: (R() - 0.5) * 0.28, p: R() * 6 }); }
  const gL = glove(1), gR = glove(-1); scene.add(gL, gR);
  const c = cam(36);
  const cut = D(4) * 0.5;
  return { scene, camera: c, update(t) {
    S.update(t);
    const wy = K.topY + S.waterY + 0.003;
    const swirl = t * 2.4;
    gR.position.set(0.08 + Math.cos(swirl) * 0.06, wy + 0.06, 0.1 + Math.sin(swirl) * 0.05); gR.rotation.set(-2.0, 0, 0.3 + Math.sin(swirl) * 0.2);
    gL.position.set(-0.12 + Math.sin(swirl * 0.7) * 0.04, wy + 0.06, 0.12); gL.rotation.set(-2.0, 0, -0.4);
    for (const b of bits) {
      const a = Math.atan2(b.z, b.x) + t * 1.5, r = Math.hypot(b.x, b.z * 1.4);
      b.s.position.set(Math.cos(a) * r * 0.95, wy + Math.sin(t * 3 + b.p) * 0.002, Math.sin(a) * r * 0.7);
      b.s.rotation.z = t * 1.5 + b.p;
    }
    if (t < cut) { place(c, [0.0, K.topY + 0.75, 0.42], [0, wy, 0.0]); c.fov = 38; }
    else { const k = easeOut(range(t, cut, D(4))); place(c, [0.28, K.topY + 0.28 - k * 0.04, 0.35], [0.02, wy + 0.01, 0]); c.fov = 32; }
    addShake(c, t, 0.8, 4);
    return { dof: { focus: c.position.distanceTo(V(0, wy, 0)), aperture: 0.0015, maxblur: 0.01 } };
  } };
}

// ============ 5: taping it back together like a puzzle ============
function puzzleBill(seed = 5, nx = 5, ny = 3) {
  // jittered grid -> jagged pieces that tile the bill exactly; returns pieces with home positions
  const R = rng(seed), P = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    const ex = i === 0 || i === nx, ey = j === 0 || j === ny;
    P.push(V((i / nx - 0.5) * BILL_W + (ex ? 0 : (R() - 0.5) * BILL_W / nx * 0.5), (j / ny - 0.5) * BILL_H + (ey ? 0 : (R() - 0.5) * BILL_H / ny * 0.5), 0));
  }
  const mat = billMat(100), pieces = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = P[j * (nx + 1) + i], b = P[j * (nx + 1) + i + 1], c = P[(j + 1) * (nx + 1) + i + 1], d = P[(j + 1) * (nx + 1) + i];
    const ctr = a.clone().add(b).add(c).add(d).multiplyScalar(0.25);
    const shape = new THREE.Shape([a, b, c, d].map(p => new THREE.Vector2(p.x - ctr.x, p.y - ctr.y)));
    const geo = new THREE.ShapeGeometry(shape); const uv = geo.attributes.uv, pos = geo.attributes.position;
    for (let k = 0; k < uv.count; k++) uv.setXY(k, (pos.getX(k) + ctr.x) / BILL_W + 0.5, (pos.getY(k) + ctr.y) / BILL_H + 0.5);
    const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true;
    pieces.push({ m, home: ctr, from: V((R() - 0.5) * 0.5, (R() - 0.5) * 0.3, 0), rot: (R() - 0.5) * 4 });
  }
  return pieces;
}
function s_tape({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  const K = kitchen(); scene.add(K);
  const g = new THREE.Group(); g.position.set(0, K.topY + 0.001, 0.05); g.rotation.set(-Math.PI / 2, 0, Math.PI / 2); g.scale.setScalar(1.6); scene.add(g);
  const pieces = puzzleBill(5); pieces.forEach(p => g.add(p.m));
  const strips = [tapeStrip(0.16), tapeStrip(0.16), tapeStrip(0.07)];
  strips[0].position.set(0, -0.012, 0.0015); strips[1].position.set(0, 0.016, 0.0015); strips[2].position.set(0.02, 0, 0.002); strips[2].rotation.set(0, 0, Math.PI / 2);
  strips.forEach(s => { if (s !== strips[2]) s.rotation.set(0, 0, 0); g.add(s); });
  const tw = tweezers(); scene.add(tw);
  const roll = tapeRoll(); roll.position.set(-0.28, K.topY + 0.02, -0.05); roll.rotation.x = -Math.PI / 2; scene.add(roll);
  const c = cam(34);
  const n = pieces.length, T = D(5);
  return { scene, camera: c, update(t) {
    let active = null;
    pieces.forEach((p, i) => {
      const t0 = 0.05 + i * (T * 0.55 / n), u = easeInOut(range(t, t0, t0 + 0.32));
      p.m.position.set(lerp(p.from.x, p.home.x, u), lerp(p.from.y, p.home.y, u), 0.0005 + Math.sin(u * Math.PI) * 0.01);
      p.m.rotation.z = p.rot * (1 - u);
      if (t >= t0 && t < t0 + 0.32) active = p;
    });
    if (active) { const wp = active.m.getWorldPosition(V()); tw.position.copy(wp).add(V(0.0, 0.07, 0)); tw.rotation.set(-0.2, 0, 0.4); tw.open(0); }
    else { tw.position.set(0.25, K.topY + 0.08, 0.15); tw.open(0.5); }
    strips.forEach((s, i) => { const u = easeOut(range(t, T * 0.62 + i * 0.18, T * 0.62 + i * 0.18 + 0.2)); s.visible = u > 0; s.scale.set(Math.max(u, 0.001), 1, 1); });
    const k = easeInOut(t / T);
    place(c, [lerp(0.06, 0.02, k), K.topY + lerp(0.78, 0.6, k), 0.05 + lerp(0.25, 0.14, k)], [0, K.topY, 0.05], 0.0);
    c.fov = 34;
    return { dof: { focus: c.position.y - K.topY, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 6: the secret rule (glowing taped bill) ============
function s_rule({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  skyTo(scene, 0x07131f, 0x0f2c45, 0x1d5a7c, 0x061420);
  scene.children.find(o => o.isMesh && o.material?.isShadowMaterial).visible = false;
  const g = new THREE.Group(); scene.add(g); g.position.y = 1.0;
  const pieces = puzzleBill(5); pieces.forEach(p => { p.m.position.copy(p.home); g.add(p.m); });
  for (const [y, rz, len] of [[-0.012, 0, 0.17], [0.016, 0, 0.17], [0, Math.PI / 2, 0.07]]) { const s = tapeStrip(len); s.rotation.set(0, 0, rz); s.position.set(0, y, 0.001); g.add(s); }
  g.scale.setScalar(2.6); g.userData.rz = Math.PI / 2;
  const halo = glow(0x8fffc0, 1.4); halo.position.set(0, 1.0, -0.05); scene.add(halo);
  const R = rng(3), sp = [];
  for (let i = 0; i < 26; i++) { const s = glow(0xffe680, 0.05); scene.add(s); sp.push({ s, a: R() * 6.28, r: 0.3 + R() * 0.2, y: (R() - 0.5) * 0.4, w: 0.6 + R() }); }
  const c = cam(30);
  return { scene, camera: c, update(t) {
    g.rotation.set(0.12 * Math.sin(t * 1.3), t * 0.5 - 0.5, Math.PI / 2 + 0.05 * Math.sin(t * 2));
    halo.material.opacity = 0.6 + 0.3 * Math.sin(t * 4);
    sp.forEach(o => { const a = o.a + t * o.w; o.s.position.set(Math.cos(a) * o.r, 1.0 + o.y + Math.sin(t * 2 + o.a) * 0.03, Math.sin(a) * o.r); o.s.material.opacity = 0.5 + 0.5 * Math.sin(t * 6 + o.a); });
    const k = easeInOut(t / D(6));
    place(c, [0, 1.0 + lerp(0.08, 0.0, k), lerp(1.5, 1.0, k)], [0, 1.0, 0]);
    return { bloom: 1.4 };
  } };
}

// ============ 7: more than half survives -> meter past 50% ============
function s_meter({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  skyTo(scene, 0x07131f, 0x0f2c45, 0x1d5a7c, 0x061420);
  scene.children.find(o => o.isMesh && o.material?.isShadowMaterial).visible = false;
  const g = new THREE.Group(); g.position.set(0, 1.1, 0); g.scale.setScalar(2.1); g.rotation.z = Math.PI / 2; scene.add(g);
  const ghost = new THREE.Mesh(new THREE.PlaneGeometry(BILL_W, BILL_H), new THREE.MeshBasicMaterial({ color: 0x5fd0ff, transparent: true, opacity: 0.12, depthWrite: false }));
  g.add(ghost);
  const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(BILL_W, BILL_H)), new THREE.LineBasicMaterial({ color: 0x9fe8ff })); g.add(edge);
  const pieces = puzzleBill(9, 6, 3);
  pieces.sort((a, b) => a.home.x - b.home.x); pieces.forEach(p => g.add(p.m));
  const M = meter(); M.position.set(0, 0.86, 0); M.scale.setScalar(0.5); scene.add(M);
  const chk = glow(0x29e07a, 0.25); chk.position.set(0.18, 0.86, 0); scene.add(chk);
  const c = cam(30);
  const n = pieces.length, T = D(7);
  return { scene, camera: c, update(t) {
    const v = clamp(t / (T * 0.8)) * 0.62;               // fills to 62%
    pieces.forEach((p, i) => { const on = (i + 1) / n <= v + 0.001; const u = easeOut(range(t, (i / n / 0.62) * T * 0.8, (i / n / 0.62) * T * 0.8 + 0.2)); p.m.visible = on || u > 0 && (i / n) < v; p.m.position.set(p.home.x, p.home.y + (1 - u) * 0.05, 0.0005); p.m.scale.setScalar(0.5 + 0.5 * u); });
    M.set(v / 1, v > 0.5 ? 0x29e07a : 0xffb020);
    chk.visible = v > 0.5; chk.material.opacity = 0.6 + 0.4 * Math.sin(t * 12);
    const k = easeOut(t / T);
    place(c, [lerp(0.1, 0.0, k), 1.0, lerp(1.2, 1.05, k)], [0, 1.0, 0]);
    return { bloom: 1.1, flash: v > 0.5 ? [40, 255, 120, 0.25 * Math.max(0, 1 - (t - T * 0.65) * 4)] : null };
  } };
}

// ============ 8: bank swaps it for a brand new bill ============
function s_bank({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const BW = bankWindow(); scene.add(BW);
  const tel = makePerson(TELLER); tel.root.position.set(0, 0, -0.45); scene.add(tel.root);
  const w = makePerson(WOMAN); w.root.position.set(-0.15, 0, 0.6); w.root.rotation.y = Math.PI; scene.add(w.root);
  const old = new THREE.Group(); const op = puzzleBill(5); op.forEach(p => { p.m.position.copy(p.home); old.add(p.m); });
  const ts = tapeStrip(0.17); ts.rotation.set(0, 0, 0); ts.position.z = 0.001; old.add(ts);
  old.rotation.set(-Math.PI / 2, 0, Math.PI / 2); scene.add(old);
  const fresh = bill(100); fresh.rotation.set(-Math.PI / 2, 0, Math.PI / 2); scene.add(fresh);
  const sparkle = glow(0xfff2a0, 0.25); scene.add(sparkle);
  const c = cam(32);
  const T = D(8), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    const y = BW.topY + 0.002;
    const u1 = easeInOut(range(t, 0.0, cut * 0.9));            // old bill slides in
    old.position.set(-0.02, y, lerp(0.32, -0.02, u1)); old.visible = t < cut;
    const u2 = easeOut(range(t, cut, T * 0.85));                // new one slides out
    fresh.position.set(0.02, y + 0.001, lerp(-0.08, 0.26, u2)); fresh.visible = t >= cut;
    sparkle.position.copy(fresh.position).add(V(0.05, 0.03, 0)); sparkle.visible = t >= cut; sparkle.material.opacity = Math.max(0, Math.sin((t - cut) * 8));
    relax(tel, t, { spine: [0.15, 0, 0], neck: [0.3, 0, 0] });
    reach(tel, 'r', local(tel, -0.12, 1.16, 0.38 + 0.03 * Math.sin(t * 3)));
    tel.setHand('r', 'open'); tel.setFace({ smile: 0.4 + range(t, cut, cut + 0.3) * 0.5, look: [0, -0.4], blink: blinkAt(t, [0.7]) });
    relax(w, t, { spine: [0.1, 0, 0], neck: [0.2, 0, 0] });
    reach(w, 'r', t < cut ? old.position.clone().add(V(0, 0.02, 0.06)) : local(w, -0.1, 1.0, 0.35)); w.setHand('r', 'open');
    w.setFace({ smile: range(t, cut, cut + 0.4) * 0.8, wide: range(t, cut, cut + 0.2) * 0.4, look: [0, -0.5] });
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.55, 1.78, lerp(1.6, 1.45, k)], [-0.08, 1.4, -0.4]); c.fov = 34; }
    else { const k = easeOut(range(t, cut, T)); place(c, [0.05, BW.topY + lerp(0.5, 0.42, k), 0.5], [0, BW.topY, 0.14]); c.fov = 32; }
    return { dof: { focus: t < cut ? 1.6 : 0.5, aperture: 0.0012, maxblur: 0.008 }, bloom: 0.6 };
  } };
}

// ============ 9: rip in half -> worth nothing ============
function s_rip({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  skyTo(scene, 0x1a0508, 0x3d0d14, 0x6b1a22, 0x14040a);
  scene.children.find(o => o.isMesh && o.material?.isShadowMaterial).visible = false;
  const g = new THREE.Group(); g.position.y = 1.0; g.scale.setScalar(2.4); g.rotation.z = Math.PI / 2; scene.add(g);
  const mk = (side) => {
    const shape = new THREE.Shape(); const R = rng(side > 0 ? 3 : 3); const pts = [];
    for (let i = 0; i <= 8; i++) { const y = -BILL_H / 2 + i * BILL_H / 8; pts.push(new THREE.Vector2((R() - 0.5) * 0.008, y)); }
    const outer = side < 0 ? [new THREE.Vector2(-BILL_W / 2, BILL_H / 2), new THREE.Vector2(-BILL_W / 2, -BILL_H / 2)] : [new THREE.Vector2(BILL_W / 2, BILL_H / 2), new THREE.Vector2(BILL_W / 2, -BILL_H / 2)];
    const all = side < 0 ? [...pts, outer[0], outer[1]] : [...pts, outer[0], outer[1]];
    const geo = new THREE.ShapeGeometry(new THREE.Shape(side < 0 ? [...pts, outer[0], outer[1]].reverse() : [...pts, outer[0], outer[1]]));
    const uv = geo.attributes.uv, p = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / BILL_W + 0.5, p.getY(i) / BILL_H + 0.5);
    const m = new THREE.Mesh(geo, billMat(100)); return m;
  };
  const L = mk(-1), Rr = mk(1); g.add(L, Rr);
  const X = redX(0.2); X.position.set(0, 1.1, 0.1); scene.add(X);
  const c = cam(30);
  const T = D(9), rip = T * 0.25;
  return { scene, camera: c, update(t) {
    const u = easeOut(range(t, rip, rip + 0.35));
    L.position.set(-u * 0.05, -u * 0.004, 0); L.rotation.z = u * 0.25;
    Rr.position.set(u * 0.05, u * 0.006, 0); Rr.rotation.z = -u * 0.2;
    const grey = range(t, rip + 0.4, rip + 0.8);
    Rr.material = Rr.material; Rr.material.color.setRGB(1 - grey * 0.55, 1 - grey * 0.6, 1 - grey * 0.6);
    const xs = easeOut(range(t, rip + 0.55, rip + 0.75)); X.scale.setScalar(Math.max(0.001, xs * (1 + 0.3 * (1 - range(t, rip + 0.75, rip + 0.95))))); X.visible = xs > 0;
    place(c, [0, 1.0, 1.05 - easeOut(t / T) * 0.1], [0, 1.0, 0]);
    if (t > rip && t < rip + 0.4) addShake(c, t, 4, 5);
    return { bloom: 1.0, flash: t > rip && t < rip + 0.12 ? [255, 255, 255, 0.35] : null };
  } };
}

// ============ 10: the U.S. cash experts' lab ============
function s_lab({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x0e2236, 0x214a6b, 0x5a8fb3, 0x16283a);
  const LT = lightTable(); scene.add(LT);
  const R = rng(21), bits = [];
  for (let i = 0; i < 22; i++) { const b = i % 3 === 0 ? burnt(900 + i, 0.03 + R() * 0.015) : scrap(900 + i, 0.025 + R() * 0.012); b.rotation.set(-Math.PI / 2, 0, R() * 6); b.position.set((R() - 0.5) * 0.9, LT.topY + 0.001 + i * 0.0002, (R() - 0.5) * 0.5); scene.add(b); bits.push(b); }
  const ex = makePerson(EXPERT); ex.root.position.set(0, 0, -0.62); scene.add(ex.root);
  const mag = magnifier(); scene.add(mag);
  const tw = tweezers(); scene.add(tw);
  const box = caseBox(3); box.position.set(0.48, LT.topY + 0.1, -0.2); box.rotation.y = -0.3; scene.add(box);
  const c = cam(32);
  const T = D(10), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    const mx = Math.sin(t * 0.9) * 0.2 - 0.05;
    const mp = V(mx, LT.topY + 0.18, 0.02); mag.position.copy(mp); mag.rotation.set(1.35, 0, 0.2);
    relax(ex, t, { spine: [0.35, 0, 0], chest: [0.15, 0, 0], neck: [0.45, 0, 0], head: [0.1, 0, 0] });
    reach(ex, 'l', mp.clone().add(V(0.0, -0.04, -0.19))); ex.setHand('l', 'hold');
    const tp = V(mx + 0.06, LT.topY + 0.05 + Math.max(0, Math.sin(t * 3)) * 0.04, 0.0);
    tw.position.copy(tp).add(V(0, 0.06, 0)); tw.rotation.set(0.3, 0, -0.3); tw.open(0.3 * Math.max(0, Math.sin(t * 3)));
    reach(ex, 'r', tp.clone().add(V(0.02, 0.12, 0.04))); ex.setHand('r', 'pinch');
    ex.j.rSh.visible = t < cut || t >= T * 0.72; ex.setFace({ brow: 0.2, look: [0, -0.8], blink: blinkAt(t, [1.2, 2.9]), smile: 0.1 });
    if (t < cut) { const k = easeOut(t / cut); place(c, [lerp(1.5, 1.3, k), 1.75, 1.5], [0, 1.1, -0.25]); c.fov = 36; }
    else if (t < T * 0.72) { const k = easeOut(range(t, cut, T * 0.72)); place(c, [mp.x + 0.05, mp.y + lerp(0.5, 0.42, k), mp.z + lerp(0.5, 0.42, k)], [mp.x, LT.topY + 0.02, mp.z - 0.02]); c.fov = 34; }
    else { const k = easeOut(range(t, T * 0.72, T)); place(c, [lerp(-0.75, -0.6, k), LT.topY + 0.16, 0.55], [0.0, LT.topY + 0.05, -0.1]); c.fov = 34; ex.j.rSh.visible = true; }
    return { dof: { focus: t < cut ? 2.0 : t < T * 0.72 ? 0.45 : 0.8, aperture: 0.001, maxblur: 0.008 }, bloom: 0.2, exposure: 0.85 };
  } };
}

// ============ 11: 22,000 cases a year (boxes pile up) ============
function s_boxes({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  skyTo(scene, 0x0e2236, 0x214a6b, 0x5a8fb3, 0x16283a);
  const R = rng(4), boxes = [];
  const slots = [];
  for (let row = 0; row < 6; row++) for (let i = 0; i < 6 - (row % 2); i++) slots.push(V((i - 2.5 + (row % 2) * 0.5) * 0.31, 0.1 + row * 0.205, (R() - 0.5) * 0.04));
  slots.forEach((s, i) => { const b = caseBox(i + 7); b.rotation.y = (R() - 0.5) * 0.15; scene.add(b); boxes.push({ b, s, t0: i * 0.06 }); });
  const c = cam(36);
  const T = D(11);
  return { scene, camera: c, update(t) {
    for (const o of boxes) {
      const u = t - o.t0; o.b.visible = u > 0;
      const fall = Math.max(0, 1.2 - 4.9 * u * u * 1.8);
      const bounce = u > 0.37 ? Math.abs(Math.sin((u - 0.37) * 18)) * 0.02 * Math.exp(-(u - 0.37) * 8) : 0;
      o.b.position.set(o.s.x, o.s.y + fall + bounce, o.s.z);
    }
    const k = easeOut(t / T);
    place(c, [lerp(0.3, 0.6, k), lerp(0.8, 1.0, k), lerp(2.6, 3.3, k)], [0, lerp(0.5, 0.65, k), 0]);
    addShake(c, t, 1.2, 6);
    return { dof: { focus: 3, aperture: 0.0005, maxblur: 0.004 } };
  } };
}

// ============ 12: the family gets most of it back ============
function s_back({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const K = kitchen(); K.position.set(0, 0, -0.95); scene.add(K);
  const w = makePerson(WOMAN); w.root.position.set(-0.19, 0, -0.1); w.root.rotation.y = 0.2; scene.add(w.root);
  const m = makePerson(MAN); m.root.position.set(0.2, 0, -0.2); m.root.rotation.y = -0.2; scene.add(m.root);
  const fan = new THREE.Group(); for (let i = 0; i < 6; i++) { const b = bill(100); b.bend(0.05); b.position.set(0, 0.035, 0); b.geometry.translate(0, BILL_H / 2 - 0.01, 0); b.rotation.z = (i - 2.5) * 0.18; b.position.z = i * 0.0015; fan.add(b); }
  scene.add(fan);
  const dog = makeDog(); dog.root.position.set(0.05, 0, 0.45); dog.root.rotation.y = 0.0; dog.root.scale.setScalar(0.85); scene.add(dog.root);
  const c = cam(32);
  const T = D(12), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    const joy = range(t, 0.1, 0.5);
    relax(m, t, { neck: [0.05, -0.15, 0], head: [-0.05, -0.1, 0.05] });
    const fp = local(m, -0.02, 1.32 + joy * 0.08, 0.28); reach(m, 'r', fp, 0.5); m.setHand('r', 'pinch');
    fan.position.copy(fp).add(V(0, 0.02, 0.03)); fan.rotation.set(0, -0.15, Math.sin(t * 6) * 0.05);
    m.setFace({ smile: 0.6 + joy * 0.4, brow: 0.4, blink: blinkAt(t, [1.6]), look: [-0.3, 0] });
    relax(w, t, { neck: [-0.05, 0.1, 0], head: [-0.1, 0.15, -0.05] });
    reach(w, 'r', local(w, -0.03, 1.25, 0.22), 0.5); reach(w, 'l', local(w, 0.03, 1.25, 0.22), 0.5);
    w.setHand('l', 'open'); w.setHand('r', 'open');
    w.setFace({ smile: 0.6 + joy * 0.4, wide: 0.3, brow: 0.6, blink: blinkAt(t, [1.1]) });
    dog.set({ t, wag: 0.9, wagHz: 16, jaw: 0.4, tongue: 0.7, look: [0, 0.4], head: [-0.15, 0, Math.sin(t * 4) * 0.1] });
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.0, 1.25, lerp(3.2, 2.9, k)], [0, 1.02, 0]); c.fov = 34; return {}; }
    const k = easeOut(range(t, cut, T));
    const mid = w.headPos().lerp(m.headPos(), 0.5);
    place(c, [mid.x, mid.y - 0.1, mid.z + lerp(1.7, 1.5, k)], [mid.x, mid.y - 0.14, mid.z]); c.fov = 32;
    return { dof: { focus: 1.6, aperture: 0.001, maxblur: 0.006 } };
  } };
}

// ============ 13: the dog — not sorry at all (burps a scrap) ============
function s_dog({ makeStage }) {
  const scene = makeStage({ shadowSize: 2.5 });
  const K = kitchen(); K.position.set(0, 0, -1.0); scene.add(K);
  const dog = makeDog(); scene.add(dog.root);
  const w = makePerson(WOMAN); w.root.position.set(-0.55, 0, -0.55); w.root.rotation.y = 0.5; scene.add(w.root);
  const m = makePerson(MAN); m.root.position.set(0.55, 0, -0.6); m.root.rotation.y = -0.5; scene.add(m.root);
  const s = scrap(77, 0.03); scene.add(s);
  const c = cam(32);
  const T = D(13), burp = T * 0.45;
  return { scene, camera: c, update(t) {
    const b = range(t, burp - 0.1, burp + 0.1) * (1 - range(t, burp + 0.3, burp + 0.6));
    dog.set({ t, wag: 0.9, wagHz: 15, jaw: 0.15 + b * 0.9, tongue: b > 0.1 ? 0 : 0.4, blink: t > burp + 0.6 ? 0.55 : blinkAt(t, [0.6]), look: [0, 0.3], head: [-0.15 - b * 0.15, 0.1, 0.12], earBounce: 1 });
    const mp = dog.mouthPos();
    const u = Math.max(0, t - burp);
    s.visible = u > 0; s.position.set(mp.x + Math.sin(u * 5) * 0.04, mp.y + u * 0.35 - u * u * 0.12, mp.z + u * 0.1); s.rotation.set(u * 6, u * 4, u * 3);
    for (const [p, sg] of [[w, 1], [m, -1]]) {
      relax(p, t, { neck: [0.35, 0, 0], head: [0.1, 0, 0], lSh: [0.25, 0, 0.55], lEl: [-0.9, 0, 0.0], rSh: [0.25, 0, -0.55], rEl: [-0.9, 0, 0.0] });
      p.setHand('l', 'fist'); p.setHand('r', 'fist');
      p.setFace({ brow: -1, smile: -0.4, look: [sg * 0.3, -0.6], blink: blinkAt(t, [1.0 + sg * 0.3]) });
    }
    const hp = dog.headPos();
    if (t < burp + 0.05) { const k = easeOut(t / burp); place(c, [0.05, 1.3, lerp(3.4, 3.1, k)], [0, 1.08, -0.3]); c.fov = 34; return {}; }
    const k = easeOut(range(t, burp, T));
    place(c, [hp.x + 0.08, hp.y + 0.02, hp.z + lerp(0.7, 0.55, k)], [hp.x, hp.y + 0.03, hp.z]); c.fov = 34;
    return { dof: { focus: c.position.distanceTo(hp), aperture: 0.0015, maxblur: 0.01 } };
  } };
}

const BUILD = [s_hook, s_find, s_xray, s_yard, s_wash, s_tape, s_rule, s_meter, s_bank, s_rip, s_lab, s_boxes, s_back, s_dog];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
// in-shot angle cuts (local seconds) -> zoom punch in main.js + whoosh in sound.py
const CUTS = { 0: [D(0) * 0.48], 1: [D(1) * 0.42], 2: [D(2) * 0.5], 3: [D(3) * 0.5], 4: [D(4) * 0.5], 8: [D(8) * 0.5], 10: [D(10) * 0.45, D(10) * 0.72], 12: [D(12) * 0.45], 13: [D(13) * 0.45] };
for (const k in CUTS) SHOTS[k].cuts = CUTS[k];
