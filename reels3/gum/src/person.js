// Cartoon cast for the What-If reels: any age / gender / outfit, silent acting faces.
// makePerson({kind:'boy'|'girl'|'man'|'woman', skin, hair, hairStyle, shirt, pants, shoes})
//   .setPose({joint:[x,y,z]})  same joints as human.js
//   .setFace({jaw, smile, wide, blink, brow, worry, puff, o, look:[x,y], cheek})
//   .setHand('l'|'r', 'fist'|'point'|'open'|'pinch')
import * as THREE from 'three';
import { torsoShell, TORSO_SX, TORSO_SZ, torsoR } from './human.js';
import { fabricTexture, skinTexture } from './textures.js';

let FAB = null, SKN = null;
function std(color, o = {}) { return new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o }); }
function sph(r, mat, pos = [0, 0, 0], scl = [1, 1, 1], seg = 32) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75)), mat);
  m.position.set(...pos); m.scale.set(...scl); return m;
}
function cap(r, len, mat, seg = 20) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 8, seg), mat);
  m.position.y = -len / 2; return m;
}
function shadowAll(o) { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); }

export const SKIN = { light: 0xf1c3a4, tan: 0xd99b7a, brown: 0xa8714f, dark: 0x6e4630 };

function mats(o) {
  FAB = FAB || fabricTexture(); SKN = SKN || skinTexture();
  return {
    skin: new THREE.MeshPhysicalMaterial({ color: o.skin, roughness: 0.5, sheen: 0.7, sheenColor: new THREE.Color(0xffc8b0), sheenRoughness: 0.5, bumpMap: SKN, bumpScale: 0.3, clearcoat: 0.12, clearcoatRoughness: 0.5 }),
    blush: new THREE.MeshStandardMaterial({ color: 0xff8a80, roughness: 0.6, transparent: true, opacity: 0.22, depthWrite: false }),
    hair: std(o.hair, { roughness: 0.6, bumpMap: FAB, bumpScale: 2.5 }),
    eyeWhite: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.1, clearcoat: 1 }),
    iris: new THREE.MeshPhysicalMaterial({ color: o.eyes, roughness: 0.15, clearcoat: 1 }),
    pupil: new THREE.MeshStandardMaterial({ color: 0x080404, roughness: 0.2 }),
    spark: new THREE.MeshBasicMaterial({ color: 0xffffff }),
    mouth: new THREE.MeshStandardMaterial({ color: 0x4a1210, roughness: 0.9 }),
    tongue: new THREE.MeshStandardMaterial({ color: 0xd8606a, roughness: 0.5 }),
    lip: new THREE.MeshStandardMaterial({ color: o.lip, roughness: 0.4 }),
    teeth: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, clearcoat: 0.6 }),
    shirt: std(o.shirt, { bumpMap: FAB, bumpScale: 1.2 }),
    trim: std(o.trim, { bumpMap: FAB, bumpScale: 1.2 }),
    pants: std(o.pants, { roughness: 0.9, bumpMap: FAB, bumpScale: 2.0 }),
    shoe: new THREE.MeshPhysicalMaterial({ color: o.shoes, roughness: 0.45, clearcoat: 0.4 }),
    sole: std(0xf4f4f4, { roughness: 0.6 }),
    lash: std(0x1a0f0a),
  };
}

// ---------- head ----------
function buildHead(M, o) {
  const head = new THREE.Group();
  const jaw = new THREE.Group(); jaw.position.set(0, 0.05, 0.0); head.add(jaw);
  const P = {};
  const fem = o.kind === 'woman' || o.kind === 'girl', kid = o.kind === 'boy' || o.kind === 'girl';
  head.add(sph(0.1, M.skin, [0, 0.098, 0], [0.9, 1.08, 1.0], 48));                      // skull
  head.add(sph(0.08, M.skin, [0, 0.062, 0.02], [1.04, 0.86, 1.0], 40));                 // cheeks mass
  P.cheekL = sph(0.04, M.skin, [-0.05, 0.05, 0.05]); head.add(P.cheekL);                // puff balls (hidden at rest)
  P.cheekR = sph(0.04, M.skin, [0.05, 0.05, 0.05]); head.add(P.cheekR);
  jaw.add(sph(0.066, M.skin, [0, -0.012, 0.02], [fem ? 0.98 : 1.06, 0.74, 1.0], 32));  // jaw
  jaw.add(sph(0.04, M.skin, [0, -0.036, 0.062], [fem ? 0.9 : 1.0, 0.85, 0.85], 32));    // chin
  head.add(sph(0.014, M.skin, [0, 0.09, 0.1], [0.8, 1.8, 1.0]));                        // nose bridge
  head.add(sph(kid ? 0.016 : 0.018, M.skin, [0, 0.07, 0.108], [1.2, 0.95, 1.05]));      // nose tip
  for (const s of [-1, 1]) head.add(sph(0.008, M.skin, [s * 0.013, 0.067, 0.1]));
  for (const s of [-1, 1]) head.add(sph(0.024, M.skin, [s * 0.088, 0.096, -0.004], [0.4, 1, 0.72]));   // ears
  for (const s of [-1, 1]) head.add(sph(0.016, M.blush, [s * 0.05, 0.07, 0.086], [1.2, 0.55, 0.3]));    // blush
  const ER = kid ? 0.022 : 0.02;
  P.eyes = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.037, 0.112, 0.08); head.add(eg);
    eg.add(sph(ER, M.eyeWhite, [0, 0, 0], [1, 1.1, 0.8]));
    const ball = new THREE.Group(); eg.add(ball);
    ball.add(sph(ER * 0.6, M.iris, [0, 0, ER * 0.66], [1, 1, 0.45]));
    ball.add(sph(ER * 0.32, M.pupil, [0, 0, ER * 0.76], [1, 1, 0.4]));
    ball.add(sph(ER * 0.12, M.spark, [ER * 0.2, ER * 0.22, ER * 0.84], [1, 1, 0.4], 12));
    const up = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.08, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), M.skin);
    up.scale.set(1.02, 1.1, 0.86); eg.add(up);
    const lo = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.07, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), M.skin);
    lo.scale.set(1.02, 1.1, 0.85); eg.add(lo);
    const brow = new THREE.Mesh(new THREE.CapsuleGeometry(fem ? 0.0034 : 0.005, 0.03, 4, 8), M.hair);
    brow.scale.z = 0.55; brow.position.set(s * 0.038, 0.142, 0.094); head.add(brow);
    let lash = null;
    if (fem) { lash = new THREE.Mesh(new THREE.TorusGeometry(ER * 1.1, 0.0026, 4, 20, Math.PI), M.lash); lash.rotation.x = Math.PI / 2; lash.scale.z = 1.3; up.add(lash); }
    P.eyes.push({ s, eg, ball, up, lo, brow, lash });
  }
  // mouth: thin dark line (closed) that curves into a smile/frown, or a dark opening with teeth/tongue
  const mg = new THREE.Group(); mg.position.set(0, 0.036, 0.097); head.add(mg); P.mg = mg;
  P.hole = sph(0.022, M.mouth, [0, -0.006, -0.004], [1, 0.3, 0.45]); mg.add(P.hole);
  P.tongue = sph(0.015, M.tongue, [0, -0.012, -0.002], [1.1, 0.4, 0.55]); mg.add(P.tongue);
  P.teethU = sph(0.018, M.teeth, [0, 0.0, -0.001], [1.1, 0.26, 0.45]); mg.add(P.teethU);
  P.teethL = sph(0.016, M.teeth, [0, -0.012, -0.002], [1.05, 0.22, 0.45]); mg.add(P.teethL);
  P.line = new THREE.Mesh(new THREE.BufferGeometry(), M.mouth); mg.add(P.line);
  P.lipL = sph(0.017, M.lip, [0, -0.008, -0.003], [1.0, 0.3, 0.45]); mg.add(P.lipL);
  P.grin = new THREE.Mesh(new THREE.BufferGeometry(), M.mouth); mg.add(P.grin);
  P.grinT = new THREE.Mesh(new THREE.BufferGeometry(), M.teeth); mg.add(P.grinT);
  P.lipU = sph(0.015, M.lip, [0, 0.005, -0.004], [1.0, 0.16, 0.4]); mg.add(P.lipU); P.lipU.visible = fem;
  // hair
  const H = new THREE.Group(); head.add(H);
  const capG = new THREE.SphereGeometry(0.106, 48, 24, 0, Math.PI * 2, 0, 1.5);
  const hcap = new THREE.Mesh(capG, M.hair); hcap.scale.set(0.94, 1.08, 1.04); hcap.position.set(0, 0.106, -0.008); hcap.rotation.x = -0.5; H.add(hcap);
  const style = o.hairStyle;
  if (style === 'tousled') {             // boy: messy tufts + fringe
    const tufts = [[0, 0.205, 0.03, 0.045, -0.3], [-0.045, 0.195, 0.045, 0.04, 0.4], [0.045, 0.198, 0.04, 0.042, -0.6], [-0.02, 0.2, -0.04, 0.05, 0.2], [0.035, 0.19, -0.06, 0.045, -0.2], [-0.07, 0.16, 0.0, 0.04, 0.9], [0.072, 0.16, 0.0, 0.04, -0.9]];
    for (const [x, y, z, r, rz] of tufts) { const t = sph(r, M.hair, [x, y, z], [1.0, 0.62, 1.15]); t.rotation.z = rz; H.add(t); }
    for (let i = 0; i < 5; i++) { const f = sph(0.024, M.hair, [-0.05 + i * 0.025, 0.168 - Math.abs(i - 2) * 0.004, 0.078], [1.1, 0.75, 0.7]); f.rotation.x = 0.6; H.add(f); }
    for (const s of [-1, 1]) H.add(sph(0.022, M.hair, [s * 0.083, 0.122, 0.0], [0.4, 1.2, 0.9]));
  } else if (style === 'bob') {          // woman: chin bob with side part
    const bob = new THREE.Mesh(new THREE.SphereGeometry(0.118, 48, 28, Math.PI * 0.62, Math.PI * 1.76, 0.0, 2.1), M.hair);
    bob.scale.set(0.98, 1.1, 1.0); bob.position.set(0, 0.1, -0.02); H.add(bob);
    const sw = sph(0.07, M.hair, [0.028, 0.19, 0.05], [1.25, 0.5, 0.85]); sw.rotation.z = -0.35; H.add(sw);
    const sw2 = sph(0.05, M.hair, [-0.06, 0.18, 0.04], [0.8, 0.55, 0.9]); sw2.rotation.z = 0.5; H.add(sw2);
    for (const s of [-1, 1]) { const l = sph(0.045, M.hair, [s * 0.094, 0.04, -0.005], [0.5, 1.35, 0.9]); l.rotation.z = s * 0.12; H.add(l); }
  } else if (style === 'bun') {
    H.add(sph(0.055, M.hair, [0, 0.2, -0.07], [1, 0.9, 0.9]));
  } else if (style === 'short') {
    H.add(sph(0.07, M.hair, [0.01, 0.19, 0.035], [1.1, 0.5, 0.9]));
    for (const s of [-1, 1]) H.add(sph(0.02, M.hair, [s * 0.083, 0.118, -0.002], [0.32, 1.3, 0.9]));
  }
  shadowAll(head);
  P.H = H;

  let lastKey = '';
  const curve = (w, up, sag, z = 0) => { const pts = []; for (let i = 0; i <= 14; i++) { const u = i / 14 * 2 - 1; pts.push(new THREE.Vector3(u * w, u * u * up - (1 - u * u) * sag, z - (u * u) * 0.009)); } return new THREE.CatmullRomCurve3(pts); };
  function line(smile, wide) {
    const key = smile.toFixed(2) + wide.toFixed(2);
    if (key === lastKey) return; lastKey = key;
    const w = 0.02 * (1 + Math.max(0, smile) * 0.3 + wide * 0.1);
    for (const m of [P.line, P.grin, P.grinT]) m.geometry.dispose();
    P.line.geometry = new THREE.TubeGeometry(curve(w, smile * 0.014, 0), 24, 0.0024, 6, false);
    const g = Math.max(0, smile - 0.5) * 2;
    P.grin.geometry = new THREE.TubeGeometry(curve(w * 1.08, 0.016, 0.004 + g * 0.006, -0.002), 24, 0.003 + g * 0.006, 8, false);
    P.grinT.geometry = new THREE.TubeGeometry(curve(w * 0.92, 0.014, 0.0, 0.0), 24, 0.0032 + g * 0.0015, 8, false);
  }
  function setFace(f = {}) {
    const jawO = f.jaw || 0, smile = f.smile || 0, wide = f.wide || 0, blink = f.blink || 0, brow = f.brow || 0;
    const worry = f.worry || 0, puff = f.puff || 0, oo = f.o || 0, look = f.look || [0, 0];
    const open = Math.max(jawO, oo);
    jaw.rotation.x = open * 0.28;
    const grin = Math.max(0, smile - 0.5) * 2;               // big smile opens into a toothy grin
    const hw = 1 - oo * 0.35;
    const op = open;
    P.hole.visible = op > 0.03; P.hole.scale.set(hw, 0.08 + op * 1.25, 0.45); P.hole.position.y = -0.006 - op * 0.012;
    P.tongue.visible = open > 0.25; P.tongue.position.y = -0.012 - open * 0.014;
    P.teethU.visible = op > 0.05; P.teethU.scale.x = 1.1 * hw;
    P.teethL.visible = open > 0.3; P.teethL.position.y = -0.012 - open * 0.026;
    P.line.visible = op <= 0.03 && grin < 0.05; P.grin.visible = P.grinT.visible = op <= 0.03 && grin >= 0.05; line(smile, wide);
    P.lipL.position.y = -0.008 - op * 0.03 - grin * 0.01; P.lipL.scale.x = 1.0 * hw;
    P.lipU.position.y = 0.005 + op * 0.006;
    // cheeks rise in a smile, balloon when puffed
    for (const [c, s] of [[P.cheekL, -1], [P.cheekR, 1]]) {
      c.visible = puff > 0.02;
      c.scale.setScalar(0.75 + puff * 0.35); c.position.set(s * (0.038 + puff * 0.006), 0.055, 0.05 + puff * 0.006);
    }
    for (const e of P.eyes) {
      const s = e.s;
      // lids: wide = lids pulled back; blink = closed; smile squints the lower lid
      const upR = THREE.MathUtils.lerp(-0.72 - wide * 0.55 + Math.max(0, -brow) * 0.3 + worry * 0.12, Math.PI / 2 + 0.12, blink);
      e.up.rotation.x = upR;
      e.lo.rotation.x = Math.PI + 0.95 - Math.max(0, smile) * 0.5 + wide * 0.15;
      e.ball.rotation.set(-look[1] * 0.35, look[0] * 0.45, 0);
      e.eg.scale.setScalar(1 + wide * 0.12);
      // brows: + raised (surprise), - angry (inner down), worry = inner up
      e.brow.position.y = 0.142 + brow * 0.012 + wide * 0.01 + worry * 0.004;
      e.brow.rotation.z = Math.PI / 2 + s * (0.1 - Math.min(0, brow) * 0.75 - worry * 0.45);
      e.brow.position.x = s * (0.038 + Math.min(0, brow) * 0.004);
    }
  }
  return { head, jaw, setFace, P };
}

// ---------- hands ----------
function hand(M, mat, side) {
  const g = new THREE.Group();
  const palm = sph(0.04, mat, [0, -0.052, 0.004], [0.88, 1.08, 0.55]); g.add(palm);
  const fingers = [];
  for (let i = 0; i < 4; i++) {
    const f = new THREE.Group(); f.position.set(-0.026 + i * 0.0175, -0.088, 0.004); g.add(f);
    const L = 0.034 - Math.abs(i - 1.3) * 0.004;
    const seg = cap(0.0095, L, mat, 10); f.add(seg); f.userData.L = L;
    fingers.push(f);
  }
  const th = new THREE.Group(); th.position.set(side * -0.03, -0.045, 0.018); g.add(th);
  th.add(cap(0.011, 0.03, mat, 10));
  shadowAll(g);
  function set(shape) {
    // curl: 0 straight, 1 fist
    const curls = { open: [0.1, 0.05, 0.05, 0.1], fist: [2.2, 2.2, 2.2, 2.2], point: [2.2, 2.2, 2.2, 0.0], pinch: [0.9, 0.6, 0.4, 0.6], hold: [1.4, 1.4, 1.4, 1.4] }[shape] || [0, 0, 0, 0];
    // index finger is the one nearest the thumb
    const order = side > 0 ? [0, 1, 2, 3] : [3, 2, 1, 0];
    fingers.forEach((f, i) => { f.rotation.x = curls[order.indexOf(i)] ?? 0; });
    th.rotation.set(shape === 'fist' || shape === 'point' ? 1.0 : 0.3, 0, side * (shape === 'open' ? 0.9 : 0.4));
  }
  set('open');
  return { g, set };
}

// ---------- full person ----------
export function makePerson(opts = {}) {
  const o = {
    kind: 'man', skin: SKIN.tan, hair: 0x3a2618, eyes: 0x4a3322, lip: 0xb86a5e, hairStyle: 'short',
    shirt: 0xf2b705, trim: 0xffffff, pants: 0x24406e, shoes: 0xe63b2e, sleeves: 'short', ...opts,
  };
  if (o.kind === 'woman' || o.kind === 'girl') o.lip = opts.lip ?? 0xc8505a;
  const M = mats(o);
  const kid = o.kind === 'boy' || o.kind === 'girl', fem = o.kind === 'woman' || o.kind === 'girl';

  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const pelvis = new THREE.Group(); pelvis.position.y = 0.95; body.add(pelvis);
  const spine = new THREE.Group(); pelvis.add(spine);
  const chest = new THREE.Group(); chest.position.y = 0.2; spine.add(chest);
  const j = { root, pelvis, spine, chest };

  const bscale = fem ? [0.9, 1, 0.95] : [1, 1, 1];
  const lower = new THREE.Mesh(torsoShell(-0.18, 0.06, 0.004), M.pants); lower.scale.set(...bscale); spine.add(lower);
  const mid = new THREE.Mesh(torsoShell(0.0, 0.2, 0.0), M.shirt); mid.scale.set(...bscale); spine.add(mid);
  const upperG = torsoShell(0.18, 0.58, 0); upperG.translate(0, -0.2, 0);
  const upper = new THREE.Mesh(upperG, M.shirt); upper.scale.set(...bscale); chest.add(upper);
  // collar + hem stripes (makes the shirt read as a tee)
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.011, 8, 32), M.trim); collar.rotation.x = Math.PI / 2 - 0.25; collar.position.set(0, 0.36, 0.012); collar.scale.set(1, 0.82, 1); chest.add(collar);
  if (fem) { const bust = sph(0.075, M.shirt, [0, 0.2, 0.065], [1.5, 0.75, 0.55]); chest.add(bust); }
  // belt
  const belt = new THREE.Mesh(new THREE.TorusGeometry(torsoR(0.05) + 0.004, 0.012, 6, 48), std(0x3a2a20, { roughness: 0.5 }));
  belt.rotation.x = Math.PI / 2; belt.scale.set(TORSO_SX * bscale[0], TORSO_SZ * bscale[2], 1); belt.position.y = 0.05; spine.add(belt);

  const neck = new THREE.Group(); neck.position.y = 0.36; chest.add(neck);
  const neckM = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.052, 0.12, 24), M.skin); neckM.position.y = 0.04; neck.add(neckM);
  const Hd = buildHead(M, o);
  Hd.head.position.y = 0.085; neck.add(Hd.head);
  if (kid) Hd.head.scale.setScalar(1.28); else Hd.head.scale.setScalar(1.1);
  j.neck = neck; j.head = Hd.head;

  const hands = {};
  for (const s of [1, -1]) {
    const k = s > 0 ? 'l' : 'r';
    const sh = new THREE.Group(); sh.position.set(s * 0.2 * bscale[0], 0.26, -0.005); chest.add(sh);
    sh.add(sph(0.068, M.shirt, [0, -0.01, 0]));
    if (o.sleeves === 'long') { sh.add(cap(0.056, 0.24, M.shirt)); }
    else { const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.07, 0.13, 24), M.shirt); sl.position.y = -0.065; sh.add(sl); sh.add(cap(0.045, 0.24, M.skin)); }
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    const am = o.sleeves === 'long' ? M.shirt : M.skin;
    el.add(sph(0.044, am)); el.add(cap(0.04, 0.21, am));
    const wr = new THREE.Group(); wr.position.y = -0.27; el.add(wr);
    const hd = hand(M, M.skin, s); wr.add(hd.g); hands[k] = hd;
    j[k + 'Sh'] = sh; j[k + 'El'] = el; j[k + 'Wr'] = wr;
    const hip = new THREE.Group(); hip.position.set(s * 0.095, -0.06, 0); pelvis.add(hip);
    hip.add(cap(0.08, 0.34, M.pants));
    const kn = new THREE.Group(); kn.position.y = -0.44; hip.add(kn);
    kn.add(sph(0.062, M.pants)); kn.add(cap(0.058, 0.36, M.pants));
    const an = new THREE.Group(); an.position.y = -0.45; kn.add(an);
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.064, 0.066, 0.05, 20), M.pants); cuff.position.y = 0.04; an.add(cuff);
    an.add(sph(0.058, M.shoe, [0, -0.035, 0.045], [1.0, 0.7, 2.0]));
    an.add(sph(0.06, M.sole, [0, -0.06, 0.045], [1.0, 0.3, 2.05]));
    j[k + 'Hip'] = hip; j[k + 'Kn'] = kn; j[k + 'An'] = an;
  }
  shadowAll(root);
  if (kid) { body.scale.set(0.74, 0.7, 0.74); }
  const person = {
    root, j, kid, M, head: Hd,
    headPos: () => { root.updateMatrixWorld(true); return Hd.head.localToWorld(new THREE.Vector3(0, 0.08, 0.02)); },
    mouthPos: () => { root.updateMatrixWorld(true); return Hd.P.mg.localToWorld(new THREE.Vector3(0, -0.004, 0.01)); },
    setFace: Hd.setFace,
    setHand(side, shape) { hands[side].set(shape); },
    setPose(p = {}) {
      for (const k of ['pelvis', 'spine', 'chest', 'neck', 'head', 'lSh', 'lEl', 'lWr', 'rSh', 'rEl', 'rWr', 'lHip', 'lKn', 'lAn', 'rHip', 'rKn', 'rAn']) {
        const v = p[k] || [0, 0, 0];
        j[k].rotation.set(v[0], v[1], v[2], 'YXZ');
      }
      j.pelvis.position.y = 0.95 + (p.drop || 0);
    },
  };
  person.setPose({}); person.setFace({});
  return person;
}

export const RELAX = {
  lSh: [0.05, 0, 0.14], rSh: [0.05, 0, -0.14], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0],
  lHip: [0, 0, 0.06], rHip: [0, 0, -0.06], lAn: [0, 0, -0.06], rAn: [0, 0, 0.06],
};
