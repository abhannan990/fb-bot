// "America Paid Almost 4 Cents for Every Penny" — AH MARKETS Short, three.js. Look: dark mint factory, teal + furnace orange, sparks.
// New cast: mint worker, inspector, kid. Coin faces are our own generic design (no real coin artwork).
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';
import { penny, blanks, copperMat, factoryHall, sparks, coil, press, furnaceDrum, rimMill, coinBin, waffler, wavyCoin, sack, piggyBank, hardHat, scale } from './mintprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;export const LABELS = [
  [Wd('last', 'l1', 1.2), B(1) - 0.05, 'ONE OF THE LAST', 60],
  [Wd('232', 'l2', B(1) + 2.0), B(2) - 0.05, '232 YEARS', 78, 62],
  [Wd('fifteen', 'l4', B(3) + 1.6), B(4) - 0.05, '1,500 FEET', 72],
  [Wd('fourteen', 'l5', B(4) + 1.4), B(5) - 0.05, '14,000 / MIN', 66],
  [Wd('sixteen', 'l6', B(5) + 1.4), B(6) - 0.05, 'SO HOT!', 80],
  [Wd('rim', 'l7', B(6) + 1.4), B(7) - 0.05, 'RIM', 96],
  [Wd('hundred', 'l8', B(7) + 1.4), B(8) - 0.05, '100 TONS!', 80],
  [Wd('seven', 'l9', B(8) + 1.2), B(9) - 0.05, '750 / MIN', 76],
  [Wd('waffler', 'l10', B(9) + 1.8), B(10) - 0.05, 'THE WAFFLER', 64],
  [Wd('four', 'l11', B(10) + 2.2), B(11) - 0.05, '3.69¢ TO MAKE 1¢', 54],
  [Wd('real', 'l12', B(11) + 2.0), B(11) + D(11) * 0.85, 'STILL REAL MONEY', 56, 48],
];

const WORKER = { kind: 'man', skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', shirt: 0x1d3a70, trim: 0xf27a2a, pants: 0x1d3a70, shoes: 0x111111, sleeves: 'long', eyes: 0x2a1a10 };
const INSPECTOR = { kind: 'woman', skin: SKIN.light, hair: 0xc84a1a, hairStyle: 'bob', shirt: 0xf27a2a, trim: 0xdfe3e8, pants: 0x2a2e36, shoes: 0x111111, sleeves: 'long', eyes: 0x3a6a3a };
const KID = { kind: 'boy', skin: SKIN.tan, hair: 0x3a2412, hairStyle: 'tousled', shirt: 0x29b36a, trim: 0xffffff, pants: 0x2a4f8f, shoes: 0xe8392b, eyes: 0x3a2a1a };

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
function dark(scene) { skyTo(scene, 0x07090e, 0x0f141c, 0x1a2230, 0x07090e); scene.children.filter(o => o.isDirectionalLight).forEach(o => { o.intensity *= 0.7; o.color.set(0xffe2c0); }); }
function teal(scene, x, y, z, i = 2) { const l = new THREE.PointLight(0x3ad8e8, i, 6, 1.6); l.position.set(x, y, z); scene.add(l); return l; }
function dressWorker(p, color = 0xf2c230) { const h = hardHat(color); p.j.head.add(h); h.position.set(0, 0.155, 0.0); return h; }

// ============ 0: hook — one of the last pennies, struck in slow motion ============
function s_hook({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); factoryHall(scene); teal(scene, -1.5, 2, 1.5);
  const P = press(0x1d6fe0, 'PHILADELPHIA'); scene.add(P);
  const coinP = penny(0.07); scene.add(coinP);
  const spot = new THREE.SpotLight(0xffe6b0, 30, 8, 0.35, 0.5, 1.2); spot.position.set(0.3, 3.2, 1.6); spot.target.position.set(0, 1.2, 0.3); scene.add(spot, spot.target);
  const sp = sparks(scene, 50, 0xffc050);
  const w = makePerson(WORKER); w.root.position.set(0.75, 0, 0.7); w.root.rotation.y = -0.7; scene.add(w.root); dressWorker(w);
  const c = cam(34); const T = D(0), hit = 0.25, cut = T * 0.5;
  return { scene, camera: c, update(t) {
    const down = t < hit ? easeIn(t / hit) : 1 - easeOut(range(t, hit + 0.05, hit + 0.5)); P.set(down);
    const fly = range(t, hit + 0.05, cut + 0.6);
    coinP.position.set(lerp(0, 0.35, fly), P.bedY + 0.02 + Math.sin(fly * Math.PI) * 0.55 + fly * 0.3, lerp(0, 0.45, fly)); coinP.rotation.set(Math.PI / 2 + t * 4, t * 2, 0);
    sp(t, V(0, P.bedY + 0.05, 0.1), t > hit && t < hit + 0.5 ? 1 : 0, 0.5);
    relax(w, t, { neck: [-0.15, 0.2, 0] }); reach(w, 'r', local(w, -0.1, 1.25 + fly * 0.2, 0.42), 0.5); w.setHand('r', 'open');
    w.setFace({ wide: 0.6 + 0.3 * range(t, hit, hit + 0.3), o: 0.5, brow: 0.7, look: [-0.4, 0.3], blink: blinkAt(t, [2.0]) });
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.25, 1.25, 1.3 - k * 0.15], [0, 1.05, 0]); c.fov = 36; if (t > hit && t < hit + 0.3) addShake(c, t, 4, 1); return { bloom: 1.0, flash: t > hit && t < hit + 0.06 ? [255, 230, 180, 0.5] : null }; }
    const k = easeOut(range(t, cut, T)); coinP.position.set(0.2, 1.4, 0.5); coinP.rotation.set(Math.PI / 2, 0, 0); coinP.rotateY(Math.sin(t * 2.5) * 0.5); coinP.scale.setScalar(1);
    sp(t, V(0.2, 1.4, 0.45), 1, 0.4);
    place(c, [0.24, 1.43, 0.5 + lerp(0.6, 0.48, k)], [0.2, 1.4, 0.5]); c.fov = 34;
    return { bloom: 1.2, dof: { focus: 0.5, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 1: Nov 2025, the Mint stopped after 232 years ============
function s_stop({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); factoryHall(scene); teal(scene, 1.5, 2, 1.5, 1.5);
  const P = press(0x1d6fe0, 'PHILADELPHIA'); P.position.set(-0.6, 0, -0.9); scene.add(P);
  const ban = textPlate('FINAL RUN', 0.9, 0.22, '#fff', '#d8262a'); ban.position.set(-0.6, 2.55, -0.5); scene.add(ban);
  const w = makePerson(WORKER); w.root.position.set(0.15, 0, 0.3); w.root.rotation.y = 0.1; scene.add(w.root); dressWorker(w);
  const pc = penny(0.04); scene.add(pc);
  const conf = []; const R = rng(4); for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.05), new THREE.MeshBasicMaterial({ color: [0xf2c230, 0xd8262a, 0x29b36a, 0x3ad8e8][i % 4], side: THREE.DoubleSide })); scene.add(m); conf.push({ m, x: (R() - 0.5) * 2, z: (R() - 0.5) * 1.2, s: 0.3 + R() * 0.4, o: R() }); }
  const c = cam(32); const T = D(1);
  return { scene, camera: c, update(t) {
    conf.forEach(q => { const u = (t * q.s + q.o) % 1; q.m.position.set(q.x + Math.sin(t * 3 + q.o * 9) * 0.1, 2.4 - u * 2.4, q.z); q.m.rotation.set(t * 5 * q.s, t * 3, q.o * 6); });
    relax(w, t, { neck: [0.05, 0, 0.08 * Math.sin(t * 1.5)] });
    const hp = local(w, 0.0, 1.5, 0.3); reach(w, 'r', hp, 0.5); w.setHand('r', 'pinch');
    pc.position.copy(hp).add(V(0, 0.05, 0.02)); pc.rotation.set(Math.PI / 2, 0, 0);
    w.setFace({ smile: 0.35 + 0.15 * Math.sin(t * 2), worry: 0.7, brow: kf(t, [[0, 0.2], [1.2, 0.6], [2.4, 0.3]]), look: [0, 0], blink: blinkAt(t, [1.0, 2.6]) });
    const hd = w.headPos(), k = easeOut(t / T); place(c, [hd.x + 0.2, hd.y - 0.1, hd.z + lerp(1.5, 1.3, k)], [hd.x + 0.02, hd.y - 0.08, hd.z]);
    return { bloom: 0.6 };
  } };
}

// ============ 2: here's how a coin is born — lights switch on ============
function s_born({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); dark(scene); const H = factoryHall(scene);
  const P1 = press(0x1d6fe0, 'BLANKING'); P1.position.set(-1.2, 0, -1.3); scene.add(P1);
  const P2 = press(0xd8262a, 'STRIKING'); P2.position.set(1.2, 0, -1.6); scene.add(P2);
  const C = coil(); C.position.set(-2.5, 0, -2.0); C.set(0.2); scene.add(C);
  const c = cam(36); const T = D(2);
  return { scene, camera: c, update(t) {
    for (let i = 0; i < 4; i++) H.set(i, easeOut(range(t, 0.1 + i * 0.25, 0.25 + i * 0.25)));
    const k = easeInOut(t / T); place(c, [0.2, 2.0 + k * 0.2, 5.4 - k * 1.0], [0, 1.2, -1.4]);
    return { bloom: 0.9 };
  } };
}

// ============ 3: a metal coil, 1,500 feet long ============
function s_coil({ makeStage }) {
  const scene = makeStage({ shadowSize: 4 }); dark(scene); const H = factoryHall(scene); [0, 1, 2, 3].forEach(i => H.set(i, 1)); teal(scene, -1, 2.2, 2);
  const C = coil(); C.position.set(-0.6, 0, 0); scene.add(C);
  const w = makePerson(INSPECTOR); w.root.position.set(0.75, 0, 0.9); w.root.rotation.y = 0.2; scene.add(w.root); dressWorker(w, 0xffffff);
  const c = cam(34); const T = D(3);
  return { scene, camera: c, update(t) {
    C.set(range(t, 0, T) * 0.7); C.roll.rotation.y = -t * 2;
    relax(w, t, { neck: [-0.1, -0.5, 0] }); reach(w, 'r', local(w, -0.35, 1.35, 0.2), 0.5); w.setHand('r', 'point');
    w.setFace({ wide: 0.6, o: 0.3 + 0.2 * Math.sin(t * 3), brow: 0.8, look: [-0.5, 0.3], blink: blinkAt(t, [1.6]) });
    const k = easeOut(t / T); place(c, [1.0, 1.5, 4.8 - k * 0.3], [0.0, 1.0, 0.2]);
    return { bloom: 0.6 };
  } };
}

// ============ 4: punches out 14,000 blanks a minute ============
function s_blank({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); const H = factoryHall(scene); [0, 1, 2, 3].forEach(i => H.set(i, 1)); teal(scene, 1.2, 2, 1.5);
  const P = press(0x1d6fe0, 'BLANKING'); scene.add(P);
  const strip = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.01, 0.36), copperMat()); strip.position.set(-0.6, P.bedY + 0.01, 0); scene.add(strip);
  const holesT = canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#c8743e'; c.fillRect(0, 0, w, h); c.fillStyle = '#05070a'; for (let x = 18; x < w; x += 36) for (const y of [16, 48]) { c.beginPath(); c.arc(x, y, 12, 0, 7); c.fill(); } });
  holesT.wrapS = THREE.RepeatWrapping; holesT.repeat.set(4, 1);
  const web = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.36), std(0xffffff, { map: holesT, metalness: 0.6, roughness: 0.35, transparent: true, alphaTest: 0.5 })); web.rotation.x = -Math.PI / 2; web.position.set(0.85, P.bedY + 0.016, 0); scene.add(web);
  const B_ = blanks(260, 0.022); scene.add(B_);
  const bin = coinBin(); bin.position.set(0.25, 0, 0.75); scene.add(bin);
  const c = cam(34); const T = D(4), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    const cyc = (t * 6) % 1; P.set(cyc < 0.3 ? easeIn(cyc / 0.3) : 1 - easeOut((cyc - 0.3) / 0.7));
    holesT.offset.x = -t * 1.5;
    B_.userData.r.forEach((q, i) => { const u = (t * 1.6 + q[0]) % 1; B_.setAt(i, 0.0 + (q[1] - 0.5) * 0.3 + u * 0.25, P.bedY - 0.02 - u * u * 0.55 + 0.04, 0.2 + u * 0.55 + (q[2] - 0.5) * 0.2, q[3] * 6 + t * 9, q[4] * 6, q[5] * 6); }); B_.done();
    bin.set(0.2 + range(t, 0, T) * 0.4);
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.9, 1.6, 2.6 - k * 0.2], [0.05, 0.95, 0.2]); c.fov = 34; if (cyc < 0.3) addShake(c, t, 0.5, 3); return { bloom: 0.5 }; }
    const k = easeOut(range(t, cut, T)); place(c, [0.5, 0.85, 1.5 - k * 0.1], [0.2, 0.7, 0.5]); c.fov = 36;
    return { bloom: 0.5 };
  } };
}

// ============ 5: furnace at 1,600 degrees ============
function s_hot({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); factoryHall(scene);
  const F = furnaceDrum(); F.position.set(-0.6, 0, -0.2); scene.add(F);
  const B_ = blanks(220, 0.022); B_.material = B_.material.clone(); B_.material.emissive = new THREE.Color(0xff5a10); B_.material.emissiveIntensity = 0.9; scene.add(B_);
  const sp = sparks(scene, 30, 0xffa040);
  const c = cam(34); const T = D(5);
  return { scene, camera: c, update(t) {
    F.update(t); const m = F.mouthPos.clone().add(F.position);
    B_.userData.r.forEach((q, i) => { const u = (t * 1.2 + q[0]) % 1; B_.setAt(i, m.x + 0.1 + u * 0.6, m.y - 0.2 - u * u * 0.6 + (q[1] - 0.5) * 0.15, m.z + (q[2] - 0.5) * 0.5, q[3] * 6 + t * 6, q[4] * 6, q[5] * 6); }); B_.done();
    sp(t, m.clone().add(V(0.15, 0, 0)), 1, 0.7);
    const k = easeOut(t / T); place(c, [1.9, 1.3, 2.1 - k * 0.2], [0.3, 0.8, 0]);
    return { bloom: 1.3 };
  } };
}

// ============ 6: a machine squeezes a rim around the edge ============
function s_rim({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); dark(scene); factoryHall(scene); teal(scene, 0.8, 1.6, 1.2, 2.5);
  const M = rimMill(); scene.add(M);
  const b = penny(0.07, false); scene.add(b);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.008, 12, 48), copperMat()); scene.add(rim);
  const c = cam(34); const T = D(6), cut = 0;
  return { scene, camera: c, update(t) {
    M.update(t);
    const a = -Math.PI / 2 - 0.9 + range(t, 0, T) * 1.8; const pos = M.center.clone().add(V(Math.cos(a) * 0.38, Math.sin(a) * 0.38, 0.0));
    if (t < cut) { b.position.copy(pos); b.rotation.set(Math.PI / 2, 0, t * 8); rim.position.copy(pos); rim.rotation.set(0, 0, 0); }
    const grow = easeOut(range(t, 0.2, T * 0.9)); rim.scale.set(1, 1, 0.3 + grow * 1.4); rim.visible = grow > 0.02;
    if (t >= cut) { b.position.set(0, 1.2, 0.3); b.rotation.set(Math.PI / 2 - 0.5, t * 1.5, 0); rim.position.copy(b.position); rim.rotation.set(-0.5, 0, 0); rim.rotation.y = 0; rim.quaternion.copy(b.quaternion); rim.rotateX(Math.PI / 2); }
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.35, 1.05, 1.5 - k * 0.15], [0, 0.95, 0]); c.fov = 36; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [0.08 - k * 0.06, 1.32, lerp(0.8, 0.62, k)], [0, 1.2, 0.3]); c.fov = 34;
    return { bloom: 0.7, dof: { focus: 0.4, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 7: BANG! up to 100 tons stamp the design ============
function s_bang({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); dark(scene); factoryHall(scene); teal(scene, -1, 2, 1.5);
  const P = press(0xd8262a, 'STRIKING'); scene.add(P);
  const blank = penny(0.07, false), struck = penny(0.07, true); [blank, struck].forEach(p => { p.position.set(0, P.bedY + 0.012, 0); scene.add(p); });
  const sp = sparks(scene, 50, 0xffd070);
  const c = cam(34); const T = D(7); const hit = Wd('bang', 'l8', B(7) + 0.4) - B(7) + 0.05;
  return { scene, camera: c, update(t) {
    const down = t < hit ? easeIn(range(t, hit - 0.25, hit)) : 1 - easeOut(range(t, hit + 0.15, hit + 0.7)); P.set(down);
    blank.visible = t < hit; struck.visible = t >= hit;
    const lift = easeOut(range(t, hit + 0.6, T)); struck.position.y = P.bedY + 0.012 + lift * 0.25; struck.rotation.set(lift * (Math.PI / 2 - 0.2), lift * t * 0.8, 0);
    sp(t, V(0, P.bedY + 0.03, 0.08), t > hit && t < hit + 0.45 ? 1 : 0, 0.45);
    const k = easeOut(t / T);
    if (t < hit + 0.6) { place(c, [0.35, 1.05, 1.05 - k * 0.1], [0, 0.95, 0]); c.fov = 38; } else { const sp2 = struck.position; place(c, [0.05, sp2.y + 0.12, 0.5], [0, sp2.y, 0]); c.fov = 34; }
    if (t > hit && t < hit + 0.35) addShake(c, t, 6, 2);
    return { bloom: 1.0, flash: t > hit && t < hit + 0.07 ? [255, 240, 200, 0.6] : null };
  } };
}

// ============ 8: one press strikes 750 coins a minute ============
function s_fast({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); const H = factoryHall(scene); [0, 1, 2, 3].forEach(i => H.set(i, 1)); teal(scene, 1.4, 2, 1.4);
  const P = press(0xd8262a, 'STRIKING'); P.position.set(-0.5, 0, -0.3); scene.add(P);
  const chute = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.02, 0.2), new THREE.MeshStandardMaterial({ color: 0x9aa2ab, metalness: 0.8, roughness: 0.3 })); chute.position.set(0.1, 0.75, -0.1); chute.rotation.z = -0.35; scene.add(chute);
  const bin = coinBin(); bin.position.set(0.65, 0, 0.1); scene.add(bin);
  const N = 30; const cs = []; for (let i = 0; i < N; i++) { const p = penny(0.022); scene.add(p); cs.push(p); }
  const cnt = textPlate('0', 0.5, 0.15, '#29e07a', '#0b1a2a'); cnt.position.set(-0.5, 2.5, 0.12); scene.add(cnt);
  let lastN = -1; const texCache = {};
  const c = cam(34); const T = D(8);
  return { scene, camera: c, update(t) {
    const cyc = (t * 12) % 1; P.set(cyc < 0.3 ? easeIn(cyc / 0.3) : 1 - easeOut((cyc - 0.3) / 0.7));
    cs.forEach((p, i) => { const u = (t * 1.4 + i / N) % 1; const x = lerp(-0.3, 0.55, u), y = lerp(0.9, 0.55, u) + Math.sin(u * 30 + i) * 0.01 - (u > 0.9 ? (u - 0.9) * 2 : 0); p.position.set(x, y, -0.1 + (i % 3 - 1) * 0.05); p.rotation.set(Math.PI / 2, 0, -0.35 + u * 20); });
    bin.set(0.15 + range(t, 0, T) * 0.6);
    const n = Math.min(750, Math.round(range(t, 0.2, T * 0.85) * 750)); if (n !== lastN) { lastN = n; const key = String(n); if (!texCache[key]) { const tp = textPlate(key, 0.5, 0.15, '#29e07a', '#0b1a2a'); texCache[key] = tp.material.map; } cnt.material.map = texCache[key]; cnt.material.needsUpdate = true; }
    const k = easeOut(t / T); place(c, [1.2, 1.8, 4.3 - k * 0.25], [0.05, 1.3, 0]);
    return { bloom: 0.8 };
  } };
}

// ============ 9: bad coins get crushed in the waffler ============
function s_waffle({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); dark(scene); const H = factoryHall(scene); [0, 1, 2, 3].forEach(i => H.set(i, 1)); teal(scene, -1.2, 2, 1.5);
  const Wf = waffler(); scene.add(Wf);
  const good = penny(0.05), bad = wavyCoin(0.05); scene.add(good, bad);
  const insp = makePerson(INSPECTOR); insp.root.position.set(0.75, 0, 0.55); insp.root.rotation.y = -0.6; scene.add(insp.root); dressWorker(insp, 0xffffff);
  const c = cam(34); const T = D(9), cut = T * 0.5;
  return { scene, camera: c, update(t) {
    Wf.update(t);
    const u = range(t, 0.1, cut); good.visible = t < cut; good.position.set(0, Wf.top.y + 0.35 * (1 - easeIn(u)), 0); good.rotation.set(Math.PI / 2, 0, 0);
    const o = range(t, cut, T); bad.visible = t >= cut; bad.position.set(0, Wf.top.y + 0.05 + Math.sin(o * Math.PI) * 0.35, 0.2 + o * 0.35); bad.rotation.set(0.6 + o * 6, o * 2, 0);
    relax(insp, t, { neck: [0, -0.3, 0], spine: [-range(t, cut, cut + 0.2) * 0.1, 0, 0] });
    insp.setFace({ wide: range(t, cut, cut + 0.2) * 0.8, o: range(t, cut, cut + 0.2) * 0.5, worry: 0.7, brow: 0.9 * range(t, cut, cut + 0.2), look: [-0.4, 0], blink: blinkAt(t, [0.5]) });
    reach(insp, 'l', local(insp, 0.15, 1.45, 0.25), 0.5); insp.setHand('l', 'open'); reach(insp, 'r', local(insp, -0.15, 1.45, 0.25), 0.5); insp.setHand('r', 'open');
    if (t < cut) { const k = easeOut(t / cut); place(c, [0.1, 1.45, 1.3 - k * 0.1], [0, 1.0, 0]); c.fov = 36; return {}; }
    const k = easeOut(range(t, cut, T)); place(c, [0.2, 1.45, 3.2 - k * 0.2], [0.4, 1.15, 0.3]); c.fov = 34;
    return {};
  } };
}

// ============ 10: why stop? each penny cost almost 4 cents ============
function s_cost({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); studioDark(scene);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.05, 0.7), new THREE.MeshStandardMaterial({ color: 0x3a2a20, roughness: 0.5 })); desk.position.y = 0.8; scene.add(desk);
  const one = penny(0.06); one.position.set(-0.14, 0.83, 0.05); one.rotation.set(0, 0, 0); scene.add(one);
  const stack = []; for (let i = 0; i < 4; i++) { const p = penny(0.06); p.rotation.set(0, 0, 0); scene.add(p); stack.push(p); }
  const l1 = textPlate('WORTH 1¢', 0.32, 0.08, '#fff', '#29b36a'), l2 = textPlate('COST 3.69¢', 0.36, 0.08, '#fff', '#d8262a');
  l1.position.set(-0.14, 0.97, 0.05); l2.position.set(0.12, 1.1, 0.05); scene.add(l1, l2);
  const c = cam(34); const T = D(10);
  return { scene, camera: c, update(t) {
    one.position.y = 0.83 + 0.06; one.rotation.set(Math.PI / 2 - 0.3, 0, 0); one.rotateZ(Math.sin(t * 2) * 0.3);
    stack.forEach((p, i) => { const d = easeOut(range(t, 0.4 + i * 0.25, 0.6 + i * 0.25)); p.position.set(0.14, 0.83 + i * 0.009 + (1 - d) * 0.5, 0.05); p.rotation.set(0, i * 0.7, 0); p.visible = t > 0.4 + i * 0.25; if (i === 3) p.scale.set(0.69 + 0.31 * (1 - d), 1, 0.69 + 0.31 * (1 - d)); });
    l1.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.2, 0.4)))); l2.scale.setScalar(Math.max(0.001, easeOut(range(t, 1.5, 1.7))));
    const k = easeOut(t / T); place(c, [0.0, 1.2, lerp(1.9, 1.7, k)], [0, 0.98, 0]);
    return { bloom: 0.6 };
  } };
}
function studioDark(scene) { skyTo(scene, 0x0b1424, 0x183048, 0x2f5878, 0x0b1424); hideShadowFloor(scene); }

// ============ 11: don't throw yours away — still real money ============
function s_end({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 });
  skyTo(scene, 0x3a8ad8, 0x8ac0f0, 0xfff0d8, 0x8a6a4a);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshStandardMaterial({ color: 0xd8b890, roughness: 0.7 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const table = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.05, 0.6), new THREE.MeshStandardMaterial({ color: 0xf2f2f2, roughness: 0.5 })); table.position.set(0, 0.62, 0.1); scene.add(table);
  const pig = piggyBank(); pig.position.set(-0.12, 0.76, 0.12); pig.rotation.y = -0.4; scene.add(pig);
  const k_ = makePerson(KID); k_.root.position.set(0.2, 0, -0.35); k_.root.rotation.y = -0.2; scene.add(k_.root);
  const pc = penny(0.03); scene.add(pc);
  const c = cam(32); const T = D(11), drop = T * 0.4;
  return { scene, camera: c, update(t) {
    relax(k_, t, { neck: [0.25, 0, 0.1 * Math.sin(t * 2)] });
    const slot = pig.localToWorld(pig.slot.clone());
    const hp = slot.clone().add(V(0.0, 0.18 - range(t, 0, drop) * 0.06, 0.0)); reach(k_, 'r', hp, 0.4); k_.setHand('r', 'pinch');
    const f = range(t, drop, drop + 0.25); pc.position.copy(hp).add(V(0, 0.03 - easeIn(f) * 0.18, 0)); pc.rotation.set(0, 0.4, Math.PI / 2); pc.visible = f < 1;
    pig.position.y = 0.76 + (t > drop + 0.25 ? Math.abs(Math.sin((t - drop - 0.25) * 18)) * 0.01 * Math.exp(-(t - drop - 0.25) * 4) : 0);
    k_.setFace({ smile: 0.5 + 0.5 * range(t, drop + 0.2, drop + 0.6), wide: 0.2, brow: 0.3 + 0.3 * Math.sin(t * 3), look: [0, -0.5 + 0.5 * range(t, drop + 0.3, drop + 0.7)], blink: blinkAt(t, [drop + 1.2]) });
    const hd = k_.headPos(), kk = easeOut(t / T); place(c, [hd.x - 0.25, hd.y - 0.05, hd.z + lerp(1.9, 1.7, kk)], [hd.x - 0.15, hd.y - 0.25, hd.z + 0.2]);
    return { dof: { focus: 1.3, aperture: 0.0008, maxblur: 0.005 } };
  } };
}

const BUILD = [s_hook, s_stop, s_born, s_coil, s_blank, s_hot, s_rim, s_bang, s_fast, s_waffle, s_cost, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
const CUTS = { 0: [D(0) * 0.5], 1: [1.0], 4: [D(4) * 0.5], 10: [D(10) * 0.5], 9: [D(9) * 0.5], 11: [D(11) * 0.4] };
for (const k in CUTS) SHOTS[k].cuts = CUTS[k];
