// "Is It Illegal to Burn Your Own Money?" — AH MARKETS Short, three.js (new cast: two burners, fisherman, officer, US guy, girl)
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { bill, scrap, billMat, glow, shadowAll, redX } from './cashprops.js';
import { fire, note50, note50Mat, bundle50, charredMat, hearth, nightIsland, nightSky, clock, lawBook, jailBars, coin, pennyPress, lighter, wallet, policeHat, beanie, N50_W, N50_H } from './burnprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('pounds', 'l1', 1.3), B(1) - 0.05, '£1,000,000', 76],
  [Wd('scottish', 'l2', B(1) + 1.0), B(2) - 0.05, 'SCOTLAND, 1994', 62],
  [Wd('bundles', 'l3', B(2) + 0.6), B(3) - 0.05, '20 x £50,000', 66],
  [Wd('hour', 'l4', B(3) + 0.8), B(4) - 0.05, 'OVER 1 HOUR', 70],
  [Wd('fifteen', 'l6', B(5) + 1.2), B(6) - 0.05, '£1,500 FOUND', 66],
  [Wd('america', 'l7', B(6) + 1.4), B(7) - 0.05, 'IN THE USA?', 70],
  [Wd('six', 'l9', B(8) + 1.0), B(9) - 0.05, 'UP TO 6 MONTHS', 64],
  [Wd('legal', 'l10', B(9) + 1.6), B(10) - 0.05, 'LEGAL?!', 80],
  [Wd('cheat', 'l11', B(10) + 2.2), B(11) - 0.05, 'CHEATING = CRIME', 56],
  [Wd('charged', 'l12', B(11) + 1.2), B(12) - 0.05, 'RARELY CHARGED', 52],
  [Wd('real', 'l13', B(12) + 0.8), B(12) + D(12) * 0.6, 'THE LAW IS REAL', 54],
];

const BURNER1 = { kind: 'man', skin: SKIN.light, hair: 0x5a4a3a, hairStyle: 'short', shirt: 0x1d1f24, trim: 0x3a3d44, pants: 0x2a2c30, shoes: 0x111111, sleeves: 'long', eyes: 0x4a5a6a };
const BURNER2 = { kind: 'man', skin: SKIN.tan, hair: 0x2a1a12, hairStyle: 'tousled', shirt: 0x7a2a22, trim: 0x2a2c30, pants: 0x2a2c30, shoes: 0x3a2a1a, sleeves: 'long', eyes: 0x3a2a1a };
const FISHER = { kind: 'man', skin: SKIN.light, hair: 0x9a9a9a, hairStyle: 'short', shirt: 0xf2c21a, trim: 0xf2c21a, pants: 0x2a3a5a, shoes: 0x1a1a1a, sleeves: 'long', eyes: 0x3a6a8a };
const OFFICER = { kind: 'man', skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', shirt: 0x15203a, trim: 0xffffff, pants: 0x15203a, shoes: 0x111111, sleeves: 'long', eyes: 0x2a1a10 };
const USGUY = { kind: 'man', skin: SKIN.tan, hair: 0xc9a14a, hairStyle: 'tousled', shirt: 0xd8262a, trim: 0xffffff, pants: 0x2a4f8f, shoes: 0xffffff, eyes: 0x3d6db5 };
const GIRL = { kind: 'girl', skin: SKIN.dark, hair: 0x140c08, hairStyle: 'bob', shirt: 0x2bb3a0, trim: 0xffffff, pants: 0xf2c230, shoes: 0xe8392b, eyes: 0x2a1a10 };

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function reach(p, side, tgt, out = 0.4) {
  p.root.updateMatrixWorld(true);
  const s = side === 'r' ? -1 : 1;
  const pole = p.root.localToWorld(V(s * out, 0.7, -0.35));
  const hint = p.root.localToWorld(V(0, 1, 0)).sub(p.root.getWorldPosition(V()));
  ikArm(p, side, tgt, pole, hint, 0.3, 0.335);
}
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };
const look = (c, p, t) => place(c, p, t);
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
function warmRoom(scene) { skyTo(scene, 0x0a0604, 0x140a06, 0x1e1008, 0x0a0604); scene.children.filter(o => o.isDirectionalLight || o.isHemisphereLight).forEach(o => { o.intensity *= 0.3; }); }

// ============ 0: hook — a million pounds going into the fire ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); warmRoom(scene);
  const H = hearth(); scene.add(H);
  const F = fire(1.3, 2); F.position.copy(H.fireAt); scene.add(F);
  const a = makePerson(BURNER1); a.root.position.set(-0.24, 0, 1.2); a.root.rotation.y = Math.PI - 0.25; scene.add(a.root);
  const b = makePerson(BURNER2); b.root.position.set(0.24, 0, 1.25); b.root.rotation.y = Math.PI + 0.25; scene.add(b.root);
  const R = rng(4), notes = [];
  for (let i = 0; i < 26; i++) { const n = note50(); scene.add(n); notes.push({ n, d: i * 0.07, x: (R() - 0.5) * 0.4, s: R() * 6, w: 3 + R() * 6, ch: charredMat(i) }); }
  const bun = bundle50(); scene.add(bun);
  const c = cam(32); const cut = D(0) * 0.45;
  return { scene, camera: c, update(t) {
    F.update(t);
    // notes flutter down into the flames, blacken as they land
    for (const o of notes) {
      const u = t - o.d; o.n.visible = u > 0 && u < 1.6;
      const y = 0.95 - u * 0.55 - u * u * 0.2;
      o.n.position.set(o.x * (1 - u * 0.4) + Math.sin(u * 4 + o.s) * 0.05, Math.max(0.15, y), -0.3 + Math.cos(u * 3 + o.s) * 0.05);
      o.n.rotation.set(u * o.w, u * o.w * 0.7, o.s + u * 2);
      if (y < 0.4 && o.n.material !== o.ch) o.n.material = o.ch;
    }
    const sw = range(t, 0.2, 0.7);
    for (const [p, sd] of [[a, 1], [b, -1]]) {
      relax(p, t, { spine: [0.15, 0, 0], neck: [0.2, 0, 0] });
      p.setFace({ smile: 0.3, look: [0, -0.4], blink: blinkAt(t, [1.2 + sd * 0.3]) });
    }
    reach(b, 'r', local(b, -0.12, lerp(1.25, 0.95, easeOut(sw)), lerp(0.25, 0.6, easeOut(sw)))); b.setHand('r', 'hold');
    bun.position.copy(local(b, -0.12, lerp(1.2, 0.9, easeOut(sw)), lerp(0.3, 0.65, easeOut(sw)))).add(V(0, 0, 0)); bun.visible = t < 0.75;
    if (t < cut) {      // close: notes catching fire
      const k = easeOut(t / cut);
      place(c, [0.12, 0.55 - k * 0.05, 0.75 - k * 0.15], [0, 0.32, -0.3]); c.fov = 34;
      return { bloom: 0.4, exposure: 0.75, dof: { focus: 0.9, aperture: 0.001, maxblur: 0.006 } };
    }
    const k = easeOut(range(t, cut, D(0)));   // from behind the fire: two men lit orange
    place(c, [0.05, 0.55, lerp(-0.25, -0.15, k)], [0.0, 1.3, 1.2]); c.fov = 38;
    return { bloom: 0.9, dof: { focus: 1.2, aperture: 0.0008, maxblur: 0.006 } };
  } };
}

// ============ 1: the island at night ============
function s_island({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); nightSky(scene); hideShadowFloor(scene);
  const I = nightIsland(scene);
  const sm = []; for (let i = 0; i < 8; i++) { const s = glow(0x8a8f99, 0.5); scene.add(s); sm.push(s); }
  const c = cam(34);
  return { scene, camera: c, update(t) {
    I.update(t);
    sm.forEach((s, i) => { const u = (t * 0.25 + i / 8) % 1; s.position.copy(I.chimneyTop).add(V(u * 0.6, u * 1.6, 0)); s.material.opacity = (1 - u) * 0.35; s.scale.setScalar(0.3 + u * 0.9); });
    const k = easeInOut(t / D(1));
    place(c, [lerp(-1.5, -0.5, k), lerp(0.7, 0.9, k), lerp(5.5, 3.6, k)], [0.6, 1.1, -2.2]);
    return { bloom: 0.9 };
  } };
}

// ============ 2: twenty bundles ============
function s_bundles({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); warmRoom(scene);
  const tbl = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.05, 0.7), new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.6 })); tbl.position.set(0, 0.8, 0); scene.add(tbl);
  const lamp = new THREE.PointLight(0xffc080, 3, 4, 1.5); lamp.position.set(0.3, 1.5, 0.5); scene.add(lamp);
  const H = hearth(); H.position.set(0, 0, -1.6); scene.add(H);
  const F = fire(1.3, 5); F.position.copy(H.fireAt).add(V(0, 0, -1.6)); scene.add(F);
  const bs = [];
  for (let i = 0; i < 20; i++) { const b = bundle50(); const r = Math.floor(i / 5), cI = i % 5; b.userData.home = V(-0.36 + cI * 0.18, 0.825 + 0, -0.22 + r * 0.11); b.rotation.y = (i % 3 - 1) * 0.04; scene.add(b); bs.push(b); }
  const c = cam(34); const T = D(2), cut = T * 0.55;
  return { scene, camera: c, update(t) {
    F.update(t);
    bs.forEach((b, i) => {
      const u = easeOut(range(t, i * 0.06, i * 0.06 + 0.2));
      const h = b.userData.home; b.position.set(h.x, h.y + (1 - u) * 0.25, h.z); b.scale.setScalar(Math.max(0.001, u));
      if (t > cut) {   // flung toward the fire
        const v = range(t, cut + i * 0.04, cut + i * 0.04 + 0.6);
        b.position.set(lerp(h.x, (i % 5 - 2) * 0.06, v), h.y + Math.sin(v * Math.PI) * 0.5 - v * 0.6, lerp(h.z, -1.9, v)); b.rotation.x = v * 6;
        b.visible = v < 0.98;
      }
    });
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.0, 1.55 - k * 0.1, 0.55 - k * 0.1], [0, 0.82, -0.05]); c.fov = 38; return { bloom: 0.6 }; }
    const k = easeOut(range(t, cut, T)); place(c, [0.55, 1.2, 0.9 - k * 0.2], [0, 0.7, -1.4]); c.fov = 38;
    return { bloom: 0.9 };
  } };
}

// ============ 3: over an hour (clock spins over the fire) ============
function s_clock({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 }); warmRoom(scene);
  const H = hearth(); scene.add(H);
  const F = fire(1.4, 8); F.position.copy(H.fireAt); scene.add(F);
  const C = clock(); C.position.set(0, 1.28, -0.4); scene.add(C);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    F.update(t * 3);   // time-lapse flames
    const _b = 0.5;
    const hrs = easeInOut(t / D(3)) * 1.3; C.set(hrs + 0.1);
    const k = easeOut(t / D(3));
    place(c, [0.1, 0.95, lerp(1.6, 1.2, k)], [0, 0.85, -0.35]); addShake(c, t, 0.6, 3);
    return { bloom: 1.0 };
  } };
}

// ============ 4: notes fly up the chimney into the night ============
function s_chimney({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); nightSky(scene); hideShadowFloor(scene);
  const I = nightIsland(scene);
  const top = I.chimneyTop.clone();
  const R = rng(9), ns = [];
  for (let i = 0; i < 30; i++) { const n = note50(); n.scale.setScalar(1.4); if (i % 2) n.material = charredMat(40 + i); scene.add(n); ns.push({ n, d: R() * 1.6, vx: (R() - 0.3) * 0.9, vz: (R() - 0.5) * 0.6, up: 0.9 + R() * 0.8, w: 3 + R() * 5, s: R() * 6 }); }
  const em = glow(0xff9a40, 0.6); em.position.copy(top); scene.add(em);
  const c = cam(34);
  return { scene, camera: c, update(t) {
    I.update(t);
    for (const o of ns) {
      const u = t + 0.6 - o.d; o.n.visible = u > 0;
      o.n.position.set(top.x + o.vx * u + Math.sin(u * 3 + o.s) * 0.15, top.y + o.up * u - 0.15 * u * u, top.z + o.vz * u);
      o.n.rotation.set(u * o.w, u * o.w * 0.6, o.s + u);
    }
    em.material.opacity = 0.6 + 0.3 * Math.sin(t * 11);
    const k = easeOut(t / D(4));
    place(c, [top.x - 1.6 + k * 0.3, top.y - 0.2 + k * 0.4, top.z + 2.6], [top.x + 0.2, top.y + 0.5 + k * 0.4, top.z]);
    return { bloom: 1.1 };
  } };
}

// ============ 5: a fisherman hands £1,500 to the police ============
function s_fisher({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  skyTo(scene, 0x2c4a7a, 0x6a86b0, 0xf0b890, 0x3a4a5a);           // dawn
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0x8a7a62, roughness: 1 })); sand.rotation.x = -Math.PI / 2; scene.add(sand);
  const R = rng(3); for (let i = 0; i < 14; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.1 + R() * 0.25), new THREE.MeshStandardMaterial({ color: 0x5a5a5e, roughness: 1 })); r.position.set((R() - 0.5) * 5, 0, -1 - R() * 3); r.scale.y = 0.6; scene.add(r); }
  const f = makePerson(FISHER); f.root.position.set(-0.25, 0, 0); f.root.rotation.y = 0.5; scene.add(f.root);
  const hat = beanie(0x1f4a8a); f.j.head.add(hat); hat.position.set(0, 0.155, -0.005);
  const o = makePerson(OFFICER); o.root.position.set(0.45, 0, 0.2); o.root.rotation.y = -1.1; scene.add(o.root);
  const ph = policeHat(); o.j.head.add(ph); ph.position.set(0, 0.165, 0.0);
  const notes = new THREE.Group(); for (let i = 0; i < 4; i++) { const n = note50(); n.material = charredMat(70 + i); n.position.set(i * 0.006, 0, i * 0.003); n.rotation.z = (i - 1.5) * 0.15; notes.add(n); } scene.add(notes);
  const c = cam(34); const T = D(5), cut = T * 0.45;
  return { scene, camera: c, update(t) {
    const give = range(t, cut + 0.3, cut + 1.2);
    relax(f, t, { spine: [t < cut ? 0.5 : 0.1, 0, 0], neck: [0.3, 0, 0] });
    const hp = t < cut ? local(f, -0.08, lerp(0.5, 1.05, easeInOut(range(t, 0.3, cut))), 0.45) : local(f, -0.1, 1.2, lerp(0.35, 0.55, give));
    reach(f, 'r', hp, 0.5); f.setHand('r', 'pinch');
    notes.position.copy(hp).add(V(0, 0.06, 0)); notes.rotation.set(-0.2, f.root.rotation.y, 0);
    f.setFace({ wide: t < cut ? range(t, cut - 0.4, cut) * 0.8 : 0, o: t < cut ? range(t, cut - 0.4, cut) * 0.6 : 0, smile: t > cut ? 0.4 : 0, look: [0.2, -0.4], blink: blinkAt(t, [0.6, 2.6]) });
    relax(o, t, { neck: [0.1, 0, 0] });
    if (t > cut) { reach(o, 'l', notes.position.clone().add(V(0.05, -0.02, 0.0)).lerp(local(o, 0.1, 1.1, 0.3), 1 - give), 0.5); o.setHand('l', 'open'); }
    o.setFace({ brow: 0.5 + give * 0.3, wide: give * 0.4, smile: 0.2, look: [0, -0.3] });
    if (t < cut) { const k = easeOut(t / cut); const cp = local(f, 0.3, 1.6, lerp(2.3, 2.1, k)), lt = local(f, 0, 1.15, 0.2); place(c, [cp.x, cp.y, cp.z], [lt.x, lt.y, lt.z]); c.fov = 34; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [0.15, 1.45, lerp(2.4, 2.1, k)], [0.1, 1.3, 0.1]); c.fov = 34;
    return { dof: { focus: 2.2, aperture: 0.0006, maxblur: 0.004 } };
  } };
}

// ============ 6: what if you tried this in America? ============
function s_usa({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x0b2a6b, 0x1f4fb0, 0x8fb4ff, 0x203050);
  const g = makePerson(USGUY); scene.add(g.root);
  const L = lighter(); scene.add(L);
  const F = fire(0.12, 4); scene.add(F);
  const b = bill(100); scene.add(b);
  // stars + stripes backdrop
  const R = rng(2); for (let i = 0; i < 30; i++) { const s = glow(0xffffff, 0.08); s.position.set((R() - 0.5) * 3, 1.2 + R() * 1.4, -2.5); scene.add(s); }
  for (let i = 0; i < 7; i++) { const st = new THREE.Mesh(new THREE.PlaneGeometry(8, 0.14), new THREE.MeshBasicMaterial({ color: i % 2 ? 0xffffff : 0xc8202a, transparent: true, opacity: 0.25 })); st.position.set(0, 0.3 + i * 0.28, -3); scene.add(st); }
  const c = cam(32);
  return { scene, camera: c, update(t) {
    F.update(t);
    relax(g, t, { neck: [0.12, 0, 0], head: [0, 0.08 * Math.sin(t * 2), 0] });
    const lp = local(g, -0.12, 1.32, 0.32), bp = local(g, 0.14, 1.36, 0.32);
    reach(g, 'r', lp); g.setHand('r', 'fist'); reach(g, 'l', bp); g.setHand('l', 'pinch');
    L.position.copy(lp).add(V(0, 0.04, 0.02)); L.rotation.set(0, 0, 0.15);
    const lit = t > 0.5; F.visible = lit; F.position.copy(L.position).add(V(0, 0.05, 0)); F.scale.setScalar(lit ? 0.12 * (1 + 0.1 * Math.sin(t * 20)) : 0.001);
    b.position.copy(bp).add(V(-0.02, 0.07, 0)); b.rotation.set(0, 0, Math.PI / 2 + 0.25); b.bend(0.05, 0.3, t);
    g.setFace({ smile: 0.6 + 0.3 * range(t, 0.5, 1.0), brow: kf(t, [[0, 0], [0.8, 0.6], [1.6, -0.3]]), look: [0.4, -0.2], blink: blinkAt(t, [1.7]) });
    const hp = g.headPos(), k = easeOut(t / D(6));
    place(c, [hp.x + 0.05, hp.y - 0.2, hp.z + lerp(1.55, 1.3, k)], [hp.x, hp.y - 0.24, hp.z]);
    return { bloom: 0.8, dof: { focus: 1.0, aperture: 0.0012, maxblur: 0.008 } };
  } };
}

// ============ 7: the federal law ============
function s_law({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5 });
  skyTo(scene, 0x0b1424, 0x1a2a44, 0x3a5070, 0x0b1424); hideShadowFloor(scene);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(2, 0.05, 1.2), new THREE.MeshStandardMaterial({ color: 0x4a2c18, roughness: 0.5 })); desk.position.y = 0.8; scene.add(desk);
  const bk = lawBook(); bk.rotation.x = -Math.PI / 2 + 0.25; bk.position.set(-0.2, 0.84, 0); scene.add(bk);
  const gav = new THREE.Group(); const hm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.16, 24), new THREE.MeshStandardMaterial({ color: 0x5a3418, roughness: 0.4 })); hm.rotation.z = Math.PI / 2; gav.add(hm);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.3, 12), new THREE.MeshStandardMaterial({ color: 0x5a3418 })); hd.position.y = -0.15; gav.add(hd); shadowAll(gav); scene.add(gav);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    bk.open(easeOut(range(t, 0.05, 0.6)));
    const hit = T * 0.7, u = range(t, hit - 0.35, hit);
    gav.position.set(0.32, 0.9 + (1 - easeIn(u)) * 0.25, 0.1); gav.rotation.set(0, 0, 0.3 + (1 - easeIn(u)) * 0.8);
    const k = easeOut(t / T);
    if (t < T * 0.45) { place(c, [0.02, 1.5 - k * 0.08, 0.42 - k * 0.06], [0, 0.87, 0.0]); c.fov = 44; }
    else { const k2 = easeOut(range(t, T * 0.45, T)); place(c, [0.5 - k2 * 0.06, 1.3, 0.62 - k2 * 0.06], [0.08, 0.86, -0.02]); c.fov = 40; }
    if (t > hit && t < hit + 0.3) addShake(c, t, 3, 4);
    return { bloom: 0.5, flash: t > hit && t < hit + 0.08 ? [255, 255, 255, 0.25] : null };
  } };
}

// ============ 8: jail bars slam down ============
function s_jail({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x1a1a1e, 0x2a2a30, 0x4a4a52, 0x1a1a1e);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(4, 3), new THREE.MeshStandardMaterial({ color: 0x8a8a84, roughness: 1 })); wall.position.set(0, 1.5, -0.6); scene.add(wall);
  const g = makePerson(USGUY); scene.add(g.root);
  const J = jailBars(1.4, 2.3); J.position.set(0.07, 0, 0.45); scene.add(J);
  const c = cam(32); const slam = 0.25;
  return { scene, camera: c, update(t) {
    const u = easeIn(range(t, 0, slam)); J.position.y = (1 - u) * 2.4 + (t > slam ? Math.abs(Math.sin((t - slam) * 25)) * 0.02 * Math.exp(-(t - slam) * 8) : 0);
    const sh = range(t, slam, slam + 0.15);
    relax(g, t, { spine: [-sh * 0.08, 0, 0], neck: [-0.05, 0, 0] });
    reach(g, 'l', local(g, 0.2, 1.35, 0.42)); reach(g, 'r', local(g, -0.2, 1.35, 0.42)); g.setHand('l', 'fist'); g.setHand('r', 'fist');
    g.setFace({ wide: sh, o: sh * 0.8, brow: sh, worry: 0.6, look: [0, 0], blink: blinkAt(t, [1.6]) });
    const hp = g.headPos(), k = easeOut(range(t, slam, D(8)));
    place(c, [hp.x + 0.05, hp.y - 0.15, hp.z + lerp(1.4, 1.15, k)], [hp.x, hp.y - 0.2, hp.z]);
    if (t > slam && t < slam + 0.35) addShake(c, t, 4, 7);
    return { dof: { focus: 1.2, aperture: 0.0008, maxblur: 0.005 } };
  } };
}

// ============ 9: squished-penny machine ============
function s_penny({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const M = pennyPress(); scene.add(M);
  const k_ = makePerson(GIRL); k_.root.position.set(0.62, 0, 0.32); k_.root.rotation.y = 0.45; scene.add(k_.root);
  const p = coin(0.034); scene.add(p);
  const c = cam(34); const T = D(9), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    M.crank.rotation.x = -t * 7;
    M.updateMatrixWorld(true);
    const kp = M.crank.localToWorld(V(0.08, 0.24, 0));
    relax(k_, t, { neck: [0, 0.15, 0] }); reach(k_, 'r', kp, 0.4); k_.setHand('r', 'fist');
    k_.setFace({ smile: 0.8, look: [0.2, 0], blink: blinkAt(t, [1.2]) });
    // penny squashes into an oval as it passes the rollers
    const sq = range(t, cut * 0.4, T * 0.8);
    p.scale.set(1 + sq * 0.8, 1, 1 - sq * 0.25); p.position.copy(M.winPos).add(V(0, 0.11 - sq * 0.115, 0.012)); p.rotation.set(Math.PI / 2, 0, 0);
    if (t < cut) { const kk = easeOut(t / cut); place(c, [1.5, 1.2, 2.2 - kk * 0.2], [0.2, 0.95, 0.2]); c.fov = 36; return {}; }
    const kk = easeOut(range(t, cut, T)); place(c, [0.12, 0.92, M.winPos.z + lerp(1.0, 0.85, kk)], [0.02, 0.88, 0.2]); c.fov = 34;
    return { bloom: 0.6 };
  } };
}

// ============ 10: souvenir OK vs shaved coin = crime ============
function s_coins({ makeStage }) {
  const scene = makeStage({ shadowSize: 1 });
  skyTo(scene, 0x0b1424, 0x183048, 0x2f5878, 0x0b1424); hideShadowFloor(scene);
  const ok = coin(0.07, true, 1.6, 0.85); ok.position.set(0, 1.18, 0); scene.add(ok);
  const bad = coin(0.07, false); bad.position.set(0, 0.86, 0); scene.add(bad);
  const okG = glow(0x29e07a, 0.6); okG.position.set(0, 1.18, -0.05); scene.add(okG);
  const X = redX(0.13); X.position.set(0, 0.86, 0.05); scene.add(X);
  const file = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.025, 0.01), new THREE.MeshStandardMaterial({ color: 0x888888, metalness: 0.8, roughness: 0.4 })); scene.add(file);
  const sp = []; const R = rng(5); for (let i = 0; i < 20; i++) { const s = glow(0xe0e6ee, 0.02); scene.add(s); sp.push({ s, a: R() * 6, v: 0.3 + R() * 0.5 }); }
  const c = cam(32); const T = D(10), split = T * 0.42;
  return { scene, camera: c, update(t) {
    ok.rotation.set(Math.PI / 2, 0, 0.2 * Math.sin(t * 2)); okG.material.opacity = 0.5 + 0.3 * Math.sin(t * 6);
    bad.rotation.set(Math.PI / 2, 0, t * 0.4);
    const shave = t > split; file.visible = shave && t < T * 0.85; file.position.set(0.085 + Math.sin(t * 25) * 0.02, 0.86 + 0.065, 0.01); file.rotation.z = 0.3;
    bad.scale.setScalar(shave ? 1 - range(t, split, T * 0.85) * 0.12 : 1);
    sp.forEach(o => { const u = ((t - split) * o.v + o.a) % 1; o.s.visible = shave && t < T * 0.85; o.s.position.set(0.07 + u * 0.15, 0.93 - u * 0.2 + Math.sin(o.a) * 0.03, 0.02); });
    const xs = easeOut(range(t, T * 0.7, T * 0.8)); X.scale.setScalar(Math.max(0.001, xs)); X.visible = xs > 0;
    if (t < split) { const k = easeOut(t / split); place(c, [0, 1.15, lerp(1.4, 1.2, k)], [0, 1.12, 0]); }
    else { const k = easeOut(range(t, split, T)); place(c, [0.03, 1.0, lerp(1.4, 1.25, k)], [0, 1.0, 0]); }
    return { bloom: 1.0 };
  } };
}

// ============ 11: almost nobody gets charged (officer shrugs) ============
function s_shrug({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 });
  const g = makePerson(USGUY); g.root.position.set(-0.3, 0, 0); g.root.rotation.y = 0.4; scene.add(g.root);
  const o = makePerson(OFFICER); o.root.position.set(0.4, 0, 0.1); o.root.rotation.y = -0.5; scene.add(o.root);
  const ph = policeHat(); o.j.head.add(ph); ph.position.set(0, 0.165, 0);
  const b = bill(100); b.material = charredMat(3); b.material = billMat(100, { color: 0x6a5a48 }); scene.add(b);
  const F = fire(0.1, 6); scene.add(F);
  const c = cam(34); const T = D(11);
  return { scene, camera: c, update(t) {
    F.update(t);
    relax(g, t, { neck: [0.1, 0.2, 0] }); const bp = local(g, 0.05, 1.3, 0.35); reach(g, 'l', bp); g.setHand('l', 'pinch');
    b.position.copy(bp).add(V(0, 0.06, 0)); b.rotation.set(0, 0.4, Math.PI / 2); F.position.copy(bp).add(V(0, 0.13, 0));
    g.setFace({ worry: 0.7, smile: -0.2, look: [0.6, 0], blink: blinkAt(t, [1.0]) });
    const s = Math.sin(clamp((t - 0.6) / 0.9) * Math.PI);
    relax(o, t, { neck: [0.05, 0.3, 0.1 * s], lSh: [0.05, 0, 0.14 + 0.6 * s], rSh: [0.05, 0, -0.14 - 0.6 * s], lEl: [-0.3 - 1.2 * s, 0, 0], rEl: [-0.3 - 1.2 * s, 0, 0] });
    o.setHand('l', 'open'); o.setHand('r', 'open');
    o.setFace({ brow: 0.6 * s, smile: -0.3 * s + 0.1, look: [-0.5, 0], blink: blinkAt(t, [1.8]) });
    const k = easeOut(t / T); place(c, [0.1, 1.35, lerp(2.9, 2.6, k)], [0.05, 1.2, 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 12: wallet shut, lighter tossed ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  const g = makePerson(USGUY); scene.add(g.root);
  const Wl = wallet(); scene.add(Wl);
  const L = lighter(); scene.add(L);
  const money = bill(100); scene.add(money);
  const c = cam(32); const T = D(12), toss = T * 0.45;
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.08, 0, 0] });
    const wp = local(g, 0.1, 1.25, 0.35); reach(g, 'l', wp); g.setHand('l', 'hold');
    Wl.position.copy(wp).add(V(0, 0.05, 0.03)); Wl.rotation.set(0, 0, 0); Wl.open(0.15 * (1 - easeOut(range(t, 0.2, 0.6))));
    money.position.copy(Wl.position).add(V(0.01, 0.045, -0.002)); money.visible = true; money.scale.setScalar(0.6); money.rotation.set(0, 0, Math.PI / 2);
    const u = Math.max(0, t - toss);
    const lp0 = local(g, -0.15, 1.3, 0.35);
    reach(g, 'r', t < toss ? lp0 : local(g, -0.35, 1.45, 0.25)); g.setHand('r', t < toss ? 'fist' : 'open');
    L.position.copy(lp0).add(V(-u * 1.2, 0.04 + u * 1.5 - u * u * 3, -u * 0.3)); L.rotation.set(u * 9, u * 5, 0);
    g.setFace({ smile: 0.8, blink: t > toss + 0.5 && t < toss + 0.8 ? 1 : 0, brow: 0.3, look: [0, 0] });     // wink-blink
    const hp = g.headPos(), k = easeOut(t / T);
    if (t < toss) place(c, [hp.x + 0.1, hp.y - 0.22, hp.z + lerp(1.4, 1.25, k)], [hp.x, hp.y - 0.24, hp.z]);
    else place(c, [hp.x + 0.05, hp.y - 0.05, hp.z + lerp(0.85, 0.75, k)], [hp.x, hp.y - 0.07, hp.z]);
    return { dof: { focus: 1.0, aperture: 0.001, maxblur: 0.006 } };
  } };
}

const BUILD = [s_hook, s_island, s_bundles, s_clock, s_chimney, s_fisher, s_usa, s_law, s_jail, s_penny, s_coins, s_shrug, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
const CUTS = { 0: [D(0) * 0.45], 2: [D(2) * 0.55], 7: [D(7) * 0.45], 5: [D(5) * 0.45], 9: [D(9) * 0.5], 10: [D(10) * 0.42], 12: [D(12) * 0.45] };
for (const k in CUTS) SHOTS[k].cuts = CUTS[k];
