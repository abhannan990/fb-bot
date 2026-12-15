// "Where Does Your Bank Put Your Savings?" — AH MARKETS Short. Real MakeHuman cast (grandma, teller, dad, mom) with
// CMU mocap idles; bright daytime bank lobby, bank front + city, car lot, shop, chart/scale infographics.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { bankLobby, tellerCounter, vault, bankFront, cityGround, billFlock, car, keys, card, cardReader, bars, balance, passbook, coin, glow, textPlate, canvasTex, bill, billStack, BILL_W } from './bankprops.js';
import { shopShelf, shoppingBag } from './nineprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

const QS = new URLSearchParams(location.search);
await loadCast(['real_grandma', 'real_teen', 'real_dad', 'real_mom']);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [Wd('go', 'l1', 2.0), B(1) - 0.05, 'WHERE DOES IT GO?', 56],
  [Wd('vault', 'l3', B(2) + 1.0), B(3) - 0.05, 'EMPTY!', 90],
  [Wd('lends', 'l4', B(3) + 0.6), B(4) - 0.05, 'LENT OUT', 84],
  [Wd('seven', 'l5', B(4) + 1.2), B(5) - 0.05, 'CAR LOAN 7.5%', 62],
  [Wd('twenty-one', 'l6', B(5) + 1.0), B(6) - 0.05, 'CREDIT CARD 21%', 58],
  [Wd('four', 'l9', B(8) + 0.6), B(9) - 0.05, '$4 A YEAR', 76, 58],
  [Wd('spread', 'l11', B(10) + 1.4), B(11) - 0.05, 'THE SPREAD', 80, 42],
  [Wd('comments', 'l12', B(11) + 2.0), B(11) + D(11) * 0.95, 'TELL ME IN THE COMMENTS', 46, 60],
];

const GRANDMA = () => makeReal({ who: 'real_grandma', height: 1.62, idle: [0.4, 0.3], iris: 0x4a5a6a });
const TELLER = () => { const p = makeReal({ who: 'real_teen', height: 1.72, idle: [0.9, 0.3], iris: 0x3a2a1a });
  p.meshes.forEach(m => { if (m.material && /suit/i.test(m.name + m.material.name)) { m.material = m.material.clone(); m.material.color = new THREE.Color(0x7aa0d8); } }); return p; };
const DAD = () => makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a });
const MOM = () => makeReal({ who: 'real_mom', height: 1.66, idle: [1.2, 0.3], iris: 0x5a3a20 });

const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const breathe = t => Math.sin(t * 2.2) * 0.02;
function relax(p, t, extra = {}) { p.tick(t); const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
function live(p, f, t, seed = 1) {
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3;
  const lk = f.look || [0, 0];
  p.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.06, lk[1] + R(0.4) * 0.04], brow: (f.brow || 0) + R(1.1) * 0.1, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.9, [2.5])) });
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const local = (p, x, y, z) => { p.root.updateMatrixWorld(true); return p.root.localToWorld(V(x, y, z)); };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
const faceKey = (scene, p, i = 2.5) => { const l = new THREE.PointLight(0xfff0e0, i, 2.5, 1.6); scene.add(l); return () => { const h = p.headPos(); l.position.set(h.x + 0.3, h.y + 0.25, h.z + 0.9 * Math.cos(p.root.rotation.y)); }; };
const two = (A, Bs, cut) => ({ get scene() { return this._t < cut ? A.scene : Bs.scene; }, get camera() { return this._t < cut ? A.camera : Bs.camera; }, _t: 0,
  update(t) { this._t = t; return t < cut ? A.update(t) : Bs.update(t - cut); } });

function lobbyScene(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 6, 3], sun: 1.4 }); hideShadowFloor(scene); skyTo(scene, 0xf2e6d2, 0xf2e6d2, 0xf2e6d2, 0xefe9e0);
  bankLobby(scene); const C = tellerCounter(); scene.add(C);
  return { scene, C };
}

// ============ 0: hook — grandma at the counter ============
function s_hook({ makeStage }) {
  const T = D(0), cut = T * 0.4;
  const { scene, C } = lobbyScene(makeStage);
  const g = GRANDMA(); g.root.position.set(0.15, 0, 0.62); g.root.rotation.y = Math.PI; scene.add(g.root);
  const te = TELLER(); te.root.position.set(-0.2, 0, -0.6); scene.add(te.root);
  const st = billStack(10); scene.add(st);
  const key = faceKey(scene, g);
  const c = cam(32);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.1, 0, 0] }); relax(te, t, { neck: [0.15, 0.2, 0] });
    const k = easeOut(range(t, 0.15, 0.9)); const sp = V(lerp(0.15, -0.05, k), C.topY, lerp(0.22, -0.05, k));
    st.position.copy(sp); st.rotation.y = 0.3;
    if (t < cut) g.reach('r', sp.clone().add(V(0.02, 0.03, 0.04)));
    key();
    live(g, { smile: 0.45, brow: 0.3, look: [0, -0.3] }, t, 1); live(te, { smile: 0.5, brow: 0.2, look: [0.2, -0.2] }, t, 2);
    const h = g.headPos();
    if (t < cut) { place(c, [h.x + 0.35, h.y + 0.02, h.z - 1.5], [h.x - 0.05, h.y - 0.3, h.z - 0.3]); return { bloom: 0.4, exposure: 1.2 }; }
    const kk = easeOut(range(t, cut, T)); place(c, [h.x + 0.2, h.y - 0.02, h.z - lerp(0.9, 0.75, kk)], [h.x, h.y - 0.04, h.z]);
    live(g, { smile: 0.25, worry: 0.3, brow: 0.6, look: [0.4 * Math.sin(t * 2.5), 0.1] }, t, 1);
    return { bloom: 0.4, exposure: 1.2, dof: { focus: 0.8, aperture: 0.0015, maxblur: 0.008 } };
  } };
}

// ============ 1: grandma deposits $1,000 (bills fanned on the counter) ============
function s_deposit({ makeStage }) {
  const { scene, C } = lobbyScene(makeStage);
  const g = GRANDMA(); g.root.position.set(0.15, 0, 0.62); g.root.rotation.y = Math.PI; scene.add(g.root);
  const B_ = []; for (let i = 0; i < 10; i++) { const b = bill(100); b.rotation.x = -Math.PI / 2; scene.add(b); B_.push(b); }
  const tag = textPlate('$1,000', 0.26, 0.08, '#fff', '#29a35a'); scene.add(tag);
  const c = cam(32); const T = D(1);
  return { scene, camera: c, update(t) {
    relax(g, t); live(g, { smile: 0.6, brow: 0.3, look: [0, -0.5] }, t, 3);
    B_.forEach((b, i) => { const k = easeOut(range(t, 0.1 + i * 0.12, 0.35 + i * 0.12)); const a = (i - 4.5) * 0.14 * k; b.position.set(Math.sin(a) * 0.12, C.topY + 0.002 + i * 0.0008, -Math.cos(a) * 0.12 + 0.12); b.rotation.set(-Math.PI / 2, 0, a + Math.PI); });
    tag.position.set(0, C.topY + 0.2, 0.0); tag.scale.setScalar(Math.max(0.001, easeOut(range(t, 1.2, 1.4))));
    const k = easeInOut(t / T); place(c, [0.08, C.topY + lerp(0.6, 0.5, k), -0.3], [0, C.topY, 0.08]);
    return { bloom: 0.4, exposure: 1.2 };
  } };
}

// ============ 2: it doesn't sit in a vault ============
function s_vault({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 6, 3], sun: 1.4 }); hideShadowFloor(scene); skyTo(scene, 0xf2e6d2, 0xf2e6d2, 0xf2e6d2, 0xefe9e0); bankLobby(scene);
  const Vt = vault(); Vt.scale.setScalar(0.75); Vt.position.set(0, 0, -1.3); scene.add(Vt);
  const c = cam(34); const T = D(2);
  return { scene, camera: c, update(t) {
    Vt.spin(-easeInOut(range(t, 0, 0.5)) * 3); Vt.open(easeOut(range(t, 0.45, 1.2)));
    const k = easeInOut(t / T); place(c, [0.25, 1.05, lerp(3.2, 2.6, k)], [0, 0.9, -1.6]);
    return { bloom: 0.5 };
  } };
}

// ============ 3: the bank lends most of it out ============
function s_lend({ makeStage }) {
  const scene = makeStage({ shadowSize: 8, sunDir: [4, 8, 5], sun: 2.4 }); hideShadowFloor(scene);
  skyTo(scene, 0x3a8ae0, 0x7ab8f0, 0xd8ecff, 0x8ec46a); cityGround(scene); const F = bankFront(scene);
  const fl = billFlock(90, 4); scene.add(fl);
  const c = cam(40); const T = D(3);
  return { scene, camera: c, update(t) {
    fl.update(range(t, 0.1, T), V(0, 1.4, 0.4));
    const k = easeInOut(t / T); place(c, [lerp(3.2, 2.6, k), 1.0, lerp(7.5, 6.5, k)], [0, 2.0, 0]);
    return { bloom: 0.4, exposure: 1.2 };
  } };
}

// ============ 4: a car loan at about 7.5% (dad with keys to a new car) ============
function s_car({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [3, 7, 4], sun: 2.6 }); hideShadowFloor(scene);
  skyTo(scene, 0x3a8ae0, 0x7ab8f0, 0xd8ecff, 0x9aa0a8); cityGround(scene);
  const lot = new THREE.Mesh(new THREE.PlaneGeometry(10, 6), std(0x6a6e76, { roughness: 0.9 })); lot.rotation.x = -Math.PI / 2; lot.position.set(0, 0.012, 0); lot.receiveShadow = true; scene.add(lot);
  const Cr = car(); Cr.position.set(-0.45, 0, -1.2); Cr.rotation.y = 0.6; scene.add(Cr);
  const d = DAD(); d.root.position.set(0.45, 0, 0.2); d.root.rotation.y = -0.3; scene.add(d.root);
  const K = keys(); scene.add(K);
  const key = faceKey(scene, d, 1.5);
  const c = cam(32); const T = D(4);
  return { scene, camera: c, update(t) {
    relax(d, t, { neck: [0.05, -0.2, 0] });
    const up = easeOut(range(t, 0.1, 0.6)); const hp = local(d, 0.22, lerp(1.0, 1.5, up), 0.32); d.reach('r', hp);
    K.position.copy(hp).add(V(0, -0.05, 0.03)); K.rotation.z = Math.sin(t * 6) * 0.4;
    key(); live(d, { smile: 0.9, brow: 0.5, wide: 0.2, look: [0.3, 0.1] }, t, 4);
    const k = easeOut(t / T); place(c, [0.55, 1.5, lerp(3.2, 2.8, k)], [0.2, 1.15, -0.3]);
    return { bloom: 0.4, exposure: 1.2 };
  } };
}

// ============ 5: credit cards: over 21% (mom taps her card) ============
function s_cardShot({ makeStage }) {
  const scene = makeStage({ shadowSize: 3 }); hideShadowFloor(scene); skyTo(scene, 0xf8efe0, 0xf8efe0, 0xf8efe0, 0xd8c8b0);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xd8c8b0, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), std(0xfbe2c8)); wall.position.set(0, 2.5, -2.2); scene.add(wall);
  const sh = shopShelf(4, ['$49', '$120', '$35', '$89']); sh.position.set(0.5, 0, -1.9); sh.scale.setScalar(1.3); scene.add(sh);
  const ctr = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.0, 0.55), std(0xffffff, { roughness: 0.4 })); ctr.position.set(0, 0.5, 0); ctr.castShadow = true; scene.add(ctr);
  const rd = cardReader(); rd.position.set(-0.2, 1.0, 0.05); scene.add(rd);
  const bag1 = shoppingBag(0xe8392b), bag2 = shoppingBag(0x1d6fe0); bag1.position.set(0.45, 1.0, 0.0); bag2.position.set(0.62, 1.0, -0.05); scene.add(bag1, bag2);
  const m = MOM(); m.root.position.set(-0.1, 0, 0.6); m.root.rotation.y = Math.PI - 0.25; scene.add(m.root);
  const cd = card(); scene.add(cd);
  const lamp = new THREE.PointLight(0xfff0d8, 3, 5, 1.4); lamp.position.set(0.5, 2.6, 1.6); scene.add(lamp);
  const c = cam(32); const T = D(5), tap = 0.7;
  return { scene, camera: c, update(t) {
    relax(m, t, { neck: [0.2, 0, 0] });
    const tp = V(-0.2, 1.08 - easeInOut(range(t, 0.2, tap)) * 0.04 + easeOut(range(t, tap + 0.2, tap + 0.6)) * 0.05, 0.08); m.reach('r', tp.clone().add(V(0.03, 0.02, 0.06)));
    cd.position.copy(tp); cd.rotation.set(-Math.PI / 2 + 0.3, 0, 0.4);
    rd.scr.material.color.set(t > tap ? 0x29e07a : 0x2a3a4a);
    live(m, { smile: 0.55, brow: 0.2, look: [0, -0.4] }, t, 5);
    const h = m.headPos(); place(c, [h.x + 0.7, h.y - 0.1, h.z - 1.6], [h.x + 0.05, h.y - 0.35, h.z - 0.3]);
    return { bloom: 0.4, exposure: 0.95 };
  } };
}

// ============ 6: and grandma's savings account? (at home with her passbook) ============
function homeScene(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 5, 4], sun: 1.6 }); hideShadowFloor(scene); skyTo(scene, 0xf0dcc0, 0xf0dcc0, 0xf0dcc0, 0xb89870);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xa8784a, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), std(0xc8dcc0)); wall.position.set(0, 2.5, -1.6); scene.add(wall);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.4), new THREE.MeshBasicMaterial({ color: 0xdff0ff, toneMapped: false })); win.position.set(-0.9, 1.7, -1.58); scene.add(win);
  const lamp = new THREE.PointLight(0xffd8a0, 3, 4, 1.4); lamp.position.set(0.9, 1.8, 0.8); scene.add(lamp);
  const table = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.04, 0.6), std(0x6a4020, { roughness: 0.4 })); table.position.set(0, 0.78, 0.35); table.castShadow = true; scene.add(table);
  return scene;
}
function s_home({ makeStage }) {
  const scene = homeScene(makeStage);
  const g = GRANDMA(); g.root.position.set(0, 0, -0.1); scene.add(g.root);
  const pb = passbook(); scene.add(pb); const key = faceKey(scene, g, 1.8);
  const c = cam(32); const T = D(6);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.3, 0, 0.05] });
    const hp = local(g, 0.05, 1.12, 0.32); g.reach('r', hp.clone().add(V(-0.05, 0, 0))); g.reach('l', hp.clone().add(V(0.07, 0, 0)));
    pb.position.copy(hp).add(V(0, 0.02, 0.02)); pb.rotation.set(0.9, 0, 0);
    key(); live(g, { brow: 0.5, worry: 0.2, o: 0.15, look: [0, -0.6] }, t, 6);
    const h = g.headPos(), k = easeOut(t / T); place(c, [h.x + 0.3, h.y - 0.1, h.z + lerp(1.5, 1.3, k)], [h.x + 0.05, h.y - 0.25, h.z]);
    return { bloom: 0.4, exposure: 0.95 };
  } };
}

// ============ 7: the average pays ~0.4% (bar chart vs car 7.5% and card 21%) ============
function chartScene(makeStage) {
  const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, 0x10304a, 0x1d4f70, 0x3a7aa0, 0x10304a);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(3, 64), std(0x1d3a52, { roughness: 0.4, metalness: 0.2 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const key = new THREE.PointLight(0xffffff, 4, 6, 1.2); key.position.set(1, 2.5, 2); scene.add(key);
  return scene;
}
function s_chart({ makeStage }) {
  const scene = chartScene(makeStage);
  const Bc = bars([{ v: 0.4 / 21 * 1.6 + 0.004, color: 0x29c26a, label: 'SAVE 0.4%', bg: '#1d8a4a' }, { v: 7.5 / 21 * 1.6, color: 0xf2c230, label: 'CAR 7.5%', bg: '#a8841a' }, { v: 1.6, color: 0xe8392b, label: 'CARD 21%', bg: '#b8202a' }]);
  scene.add(Bc);
  const c = cam(34); const T = D(7);
  return { scene, camera: c, update(t) {
    Bc.set(easeOut(range(t, 0.0, 1.4)));
    const k = easeInOut(t / T); place(c, [lerp(-0.3, 0, k), lerp(0.5, 0.9, k), 4.4], [0, lerp(0.45, 0.8, k), 0]);
    return { bloom: 0.6 };
  } };
}

// ============ 8: about $4 a year (grandma not impressed) ============
function s_four({ makeStage }) {
  const scene = homeScene(makeStage);
  const g = GRANDMA(); g.root.position.set(0, 0, -0.1); scene.add(g.root);
  const coins = []; for (let i = 0; i < 4; i++) { const cn = coin(0.016); scene.add(cn); coins.push(cn); }
  const key = faceKey(scene, g, 1.8);
  const c = cam(32); const T = D(8);
  return { scene, camera: c, update(t) {
    relax(g, t, { neck: [0.05, 0, 0] });
    const hp = local(g, 0.05, 1.05, 0.33); g.reach('r', hp);
    coins.forEach((cn, i) => { const f = easeIn(range(t, 0.1 + i * 0.18, 0.35 + i * 0.18)); cn.position.copy(hp).add(V(0.01 + i * 0.004, 0.4 * (1 - f) + 0.04 + i * 0.004, 0.03)); cn.visible = t > 0.1 + i * 0.18; });
    key(); live(g, { smile: -0.4, brow: -0.2, worry: 0.4, look: [0.2, 0.1] }, t, 8);
    const h = g.headPos(); place(c, [h.x + 0.05, h.y - 0.12, h.z + 0.95], [h.x, h.y - 0.18, h.z]);
    return { bloom: 0.4, exposure: 0.95 };
  } };
}

// ============ 9: on a credit card, the bank could earn over $200 (scale) ============
function s_scale({ makeStage }) {
  const scene = chartScene(makeStage);
  const S = balance(); S.scale.setScalar(0.62); scene.add(S);
  const four = []; for (let i = 0; i < 4; i++) { const cn = coin(0.03); scene.add(cn); four.push(cn); }
  const st = billStack(30); st.scale.setScalar(1.6); scene.add(st);
  const L1 = textPlate('YOU: $4', 0.36, 0.1, '#fff', '#1d8a4a'), L2 = textPlate('BANK: $212', 0.42, 0.1, '#fff', '#b8202a'); scene.add(L1, L2);
  const c = cam(34); const T = D(9), drop = Wd('over', 'l10', B(9) + 3.0) - B(9) - 0.1;
  return { scene, camera: c, update(t) {
    const tip = t < drop ? Math.sin(t * 3) * 0.05 : kf(t, [[drop + 0.1, 0], [drop + 0.35, 1.1], [drop + 0.6, 0.9], [drop + 0.8, 1]], easeOut);
    S.tilt(tip);
    const p0 = S.panPos(0), p1 = S.panPos(1);
    four.forEach((cn, i) => { const f = easeIn(range(t, 0.1 + i * 0.12, 0.35 + i * 0.12)); cn.position.copy(p0).add(V((i - 1.5) * 0.045, 0.02 + 0.6 * (1 - f), 0)); });
    const f = easeIn(range(t, drop - 0.3, drop + 0.1)); st.position.copy(p1).add(V(0, 0.01 + 1.0 * (1 - f), 0)); st.rotation.y = 0.3; st.visible = t > drop - 0.3;
    L1.position.copy(p0).add(V(0.12, 0.25, 0.15)); L2.position.copy(p1).add(V(-0.24, 0.32, 0.15)); L1.scale.multiplyScalar(0.8); L2.scale.multiplyScalar(0.8);
    L1.scale.setScalar(Math.max(0.001, easeOut(range(t, 0.5, 0.7)))); L2.scale.setScalar(Math.max(0.001, easeOut(range(t, drop + 0.2, drop + 0.4))));
    const k = easeInOut(t / T); place(c, [0, 0.7, lerp(3.4, 2.7, k)], [0, 0.5, 0]);
    if (t > drop + 0.05 && t < drop + 0.3) addShake(c, t, 3, 3);
    return { bloom: 0.6 };
  } };
}

// ============ 10: that gap is the spread ============
function s_spread({ makeStage }) {
  const scene = chartScene(makeStage);
  const Bc = bars([{ v: 0.4 / 21 * 1.6 + 0.004, color: 0x29c26a, label: 'YOU 0.4%', bg: '#1d8a4a' }, { v: 1.6, color: 0xe8392b, label: 'LOAN 21%', bg: '#b8202a' }]);
  scene.add(Bc); Bc.set(1);
  const gap = new THREE.Mesh(new THREE.BoxGeometry(0.27, 1, 0.27), new THREE.MeshStandardMaterial({ color: 0xffc830, emissive: 0xffa800, emissiveIntensity: 0.6, transparent: true, opacity: 0.55 })); scene.add(gap);
  const coins = []; const R = rng(5); for (let i = 0; i < 30; i++) { const cn = coin(0.025); scene.add(cn); coins.push({ cn, x: (R() - 0.5) * 0.6, o: R(), s: 0.6 + R() * 0.6 }); }
  const c = cam(34); const T = D(10);
  return { scene, camera: c, update(t) {
    const lo = 0.4 / 21 * 1.6 + 0.004, hi = 1.6, k = easeOut(range(t, 0.3, 1.3));
    const top = lerp(lo, hi, k); gap.scale.y = Math.max(0.001, top - lo); gap.position.set(-0.22, lo + (top - lo) / 2, 0);
    coins.forEach(q => { const u = ((t * q.s + q.o) % 1); q.cn.visible = t > 1.3; q.cn.position.set(q.x, 2.2 - u * 2.0, 0.05); q.cn.rotation.set(t * 4 * q.s, 0, t * 3); });
    const kk = easeInOut(t / T); place(c, [lerp(0.3, -0.2, kk), 1.0, lerp(4.8, 4.4, kk)], [0, 0.85, 0]);
    return { bloom: 0.7 };
  } };
}

// ============ 11: did you know? tell me in the comments (teller to camera) ============
function s_end({ makeStage }) {
  const { scene, C } = lobbyScene(makeStage);
  const te = TELLER(); te.root.position.set(-0.2, 0, -0.6); scene.add(te.root);
  const key = faceKey(scene, te, 2);
  const c = cam(32); const T = D(11);
  return { scene, camera: c, update(t) {
    relax(te, t, { neck: [0.05, 0, 0.12 * Math.sin(t * 1.5)] });
    key(); live(te, { smile: kf(t, [[0, 0.2], [1.2, 0.3], [1.8, 0.8]]), brow: kf(t, [[0, 0.2], [0.8, 0.9], [1.6, 0.4]]), look: [0, 0] }, t, 12);
    const h = te.headPos(), k = easeOut(t / T); place(c, [h.x + 0.08, h.y - 0.1, h.z + lerp(1.4, 1.1, k)], [h.x, h.y - 0.22, h.z]);
    return { bloom: 0.4, exposure: 1.2 };
  } };
}

const BUILD = [s_hook, s_deposit, s_vault, s_lend, s_car, s_cardShot, s_home, s_chart, s_four, s_scale, s_spread, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = { 0: [0.4] };
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
