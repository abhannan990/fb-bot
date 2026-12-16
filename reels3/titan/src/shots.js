// "The £100 Million Banknote" — AH MARKETS Short (objects only, ~20 s loop). A4 giant note turning in a glass case under a vault
// spotlight, vault door shuts on it, TITAN vs GIANT plates, six generic own-pound notes fan out, pound-for-pound balance levels,
// notes fly back into the vault and the camera lands on the opening frame (loop).
import * as THREE from 'three';
import { giantNote, vaultRoom, glassCase, regionalNotes, poundToken, textPlate, canvasTex } from './titanprops.js';
import { vault, balance } from './bankprops.js';
import { dust } from './twoprops.js';
import { check } from './noteprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { rng } from './textures.js';

await document.fonts.load('900 40px Lab');
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [0, B(1) - 0.05, '£100 MILLION NOTE?', 50, 12],
  [B(1) + 0.05, B(2) - 0.05, 'CAN\'T SPEND IT', 64, 12],
  [B(3) + 0.05, B(4) - 0.05, '6 BANKS', 80, 12],
  [B(4) + 0.05, B(5) - 0.05, '£1 = £1', 80, 12],
  [B(5) + 0.05, B(6) - 0.05, 'LOCKED AWAY', 66, 12],
];
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function skyTo(scene, top, mid, hor, fl) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(hor); u.floorC.value.set(fl); }
function hideShadowFloor(scene) { const f = scene.children.find(o => o.isMesh && o.material?.isShadowMaterial); if (f) f.visible = false; }
function studio(makeStage, top = 0x141a26, mid = 0x2a3448) { const scene = makeStage({ shadowSize: 2 }); hideShadowFloor(scene); skyTo(scene, top, mid, mid, top);
  const key = new THREE.SpotLight(0xfff4e0, 10, 5, 0.6, 0.5); key.position.set(0.5, 1.8, 1.6); key.target.position.set(0, 1, 0); scene.add(key, key.target); scene.add(new THREE.HemisphereLight(0xffffff, 0x203040, 0.7)); return scene; }
const stamp = (m, t, t0, s = 1) => { m.visible = t > t0; m.scale.setScalar(Math.max(0.001, kf(t, [[t0, 2.2 * s], [t0 + 0.12, 0.92 * s], [t0 + 0.22, s]]))); };

// the hero set: vault room, plinth, glass case, the Titan note turning above the plinth
function heroScene(makeStage) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.4 }); hideShadowFloor(scene); skyTo(scene, 0x101418, 0x1e242c, 0x1e242c, 0x101418);
  const { topY } = vaultRoom(scene); const G = glassCase(0.42, 0.36, 0.26); G.position.y = topY; scene.add(G);
  const N = giantNote(); N.position.set(0, topY + 0.18, 0); scene.add(N);
  const fill = new THREE.PointLight(0xffe8c8, 1.6, 2.5, 1.5); fill.position.set(-0.3, topY + 0.4, 0.7); scene.add(fill);
  const Du = dust(90, 5, [0.8, 0.8, 0.6]); Du.position.y = topY - 0.1; scene.add(Du);
  return { scene, N, topY, Du };
}
const HOOK0 = [[0.03, 1.12, 0.98], [0, 1.08, 0]];   // opening (and closing) camera
const noteTurn = t => -0.45 + t * 0.22;
// 0: hook — the A4 £100m note turns in its glass case under the spotlight
function s_open({ makeStage }) {
  const { scene, N, Du } = heroScene(makeStage); const c = cam(34); const TT = D(0), cut = Math.min(1.4, TT * 0.5);
  return { scene, camera: c, update(t) {
    N.rotation.y = noteTurn(t); N.position.y = 0.95 + 0.18 + Math.sin(t * 2) * 0.006; Du.rotation.y = t * 0.05;
    if (t < cut) { const k = easeOut(t / cut); place(c, [lerp(HOOK0[0][0], 0.02, k), lerp(HOOK0[0][1], 1.11, k), lerp(HOOK0[0][2], 0.78, k)], HOOK0[1]); }
    else place(c, [-0.16, 1.15, lerp(0.84, 0.8, range(t, cut, TT))], [0.0, 1.09, 0], -0.04);
    return { bloom: 0.35, exposure: 1.15 };
  } };
}
// 1: nobody can ever spend it — close on the note in its case, a red cross stamps onto the glass
function s_spend({ makeStage }) {
  const { scene, N, Du } = heroScene(makeStage); const c = cam(34); const TT = D(1);
  const X = check(false, 0.11); X.renderOrder = 1000; scene.add(X);
  return { scene, camera: c, update(t) {
    N.rotation.y = noteTurn(t + D(0)) ; N.position.y = 0.95 + 0.18; Du.rotation.y = t * 0.05;
    place(c, [0.22, 1.2, lerp(0.86, 0.8, t / TT)], [0.0, 1.1, 0], 0.03);
    X.position.set(0.0, 1.18, 0.14); X.quaternion.copy(c.quaternion); stamp(X, t, 0.35);
    if (t > 0.35 && t < 0.5) addShake(c, t, 0.6, 3);
    return { bloom: 0.35, exposure: 1.15 };
  } };
}
// 2: it's called a Titan; the million-pound ones are Giants — two A4 notes stacked, plates stamp in on the words
function s_names({ makeStage }) {
  const scene = studio(makeStage);
  const T = giantNote(); T.position.set(0, 1.12, 0); scene.add(T);
  const G = giantNote('£1,000,000', '#1a4a3a', '#e6efe6'); G.position.set(1.2, 1.12, 0); scene.add(G);
  const pT = textPlate('TITAN', 0.14, 0.042, '#1a1a1a', '#f2c230'); pT.position.set(0.0, 1.255, 0.02); pT.renderOrder = 10; scene.add(pT);
  const pG = textPlate('GIANT', 0.14, 0.042, '#fff', '#1d6a4a'); pG.position.set(1.2, 1.255, 0.02); pG.renderOrder = 10; scene.add(pG);
  const k2 = new THREE.SpotLight(0xfff4e0, 6, 4, 0.5, 0.5); k2.position.set(1.6, 1.8, 1.4); k2.target.position.set(1.2, 1.1, 0); scene.add(k2, k2.target);
  const c = cam(34); const TT = D(2);
  const tT = Wd('titan', 'l3', B(2) + 1.3) - B(2), tG = Wd('giants', 'l3', B(2) + TT - 0.9) - B(2);
  const cut = clamp(tG - 0.45, tT + 0.5, TT - 0.6);
  return { scene, camera: c, update(t) {
    T.rotation.y = Math.sin(t * 1.1) * 0.14; G.rotation.y = -Math.sin(t * 1.1 + 1) * 0.14;
    stamp(pT, t, tT - 0.05); stamp(pG, t, tG - 0.05);
    if (t < cut) place(c, [0.05, 1.1, lerp(0.98, 0.9, t / cut)], [0, 1.08, 0]);
    else place(c, [1.12, 1.1, lerp(0.95, 0.88, range(t, cut, TT))], [1.2, 1.08, 0], 0.03);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 3: six banks print their own pound notes — six generic notes fan out of a stack
function s_six({ makeStage }) {
  const scene = studio(makeStage, 0x12162a, 0x26305a); const Ns = regionalNotes(); const R = rng(3);
  const home = Ns.map((n, i) => { scene.add(n); return [((i % 2) - 0.5) * 0.155, 1.2 - Math.floor(i / 2) * 0.09, 0]; });
  const c = cam(34); const TT = D(3), cut = TT * 0.35, cut2 = TT * 0.68;
  return { scene, camera: c, update(t) {
    Ns.forEach((n, i) => { const k = easeOut(range(t, 0.05 + i * 0.12, 0.45 + i * 0.12)); const h = home[i];
      n.position.set(lerp(0, h[0], k), lerp(1.11, h[1], k), lerp(-0.01 * i, h[2], k) + i * 0.001); n.rotation.set(0, Math.sin(t * 1.3 + i) * 0.15, lerp(0.4 - i * 0.16, 0, k)); });
    if (t < cut) place(c, [0, 1.12, lerp(1.12, 1.04, t / cut)], [0, 1.1, 0]);
    else if (t < cut2) place(c, [0.42, 1.16, lerp(0.8, 0.74, range(t, cut, cut2))], [0.0, 1.13, 0], 0.04);
    else place(c, [-0.3, 1.3, lerp(0.75, 0.68, range(t, cut2, TT))], [0.0, 1.17, 0], -0.05);
    return { bloom: 0.35, exposure: 1.1 };
  } };
}
// 4: every pound must be backed pound for pound — a balance: notes on one pan, £1 tokens drop on the other, beam levels
function s_backed({ makeStage }) {
  const scene = studio(makeStage, 0x4a3c28, 0x8a7450); const Bl = balance(); Bl.scale.setScalar(0.5); Bl.position.set(0, 0.55, 0); scene.add(Bl);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(1.2, 48), std(0x6a4a2a, { roughness: 0.5 })); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.55; fl.receiveShadow = true; scene.add(fl);
  const Ns = regionalNotes().slice(0, 4); Ns.forEach(n => { n.rotation.x = -Math.PI / 2; scene.add(n); });
  const Tk = Array.from({ length: 4 }, () => { const p = poundToken(); p.scale.setScalar(1.0); scene.add(p); return p; });
  const c = cam(34); const TT = D(4), cut = TT * 0.34, cut2 = TT * 0.67;
  return { scene, camera: c, update(t) {
    const lev = easeInOut(range(t, 0.2, TT * 0.62)); Bl.tilt(lerp(-1, 0, lev) + Math.sin(t * 7) * 0.04 * (1 - lev) + Math.sin(t * 3.1) * 0.05 * lev); Bl.rotation.y = Math.sin(t * 0.8) * 0.15;
    const a = Bl.panPos(0), b = Bl.panPos(1);
    Ns.forEach((n, i) => { n.position.set(a.x, a.y + 0.004 + i * 0.004, a.z); n.rotation.z = i * 0.4; n.scale.setScalar(0.8); });
    Tk.forEach((p, i) => { const d = easeIn(range(t, 0.1 + i * 0.18, 0.4 + i * 0.18)); p.visible = t > 0.1 + i * 0.18; p.position.set(b.x + ((i % 2) - 0.5) * 0.068, b.y + 0.035 + Math.floor(i / 2) * 0.066 + (1 - d) * 0.4, b.z + 0.03); p.quaternion.copy(c.quaternion); });
    if (t < cut) place(c, [lerp(1.55, 1.45, t / cut), 1.25, lerp(1.55, 1.45, t / cut)], [0, 0.92, 0]);
    else if (t < cut2) place(c, [0.85, 1.12, lerp(1.0, 0.94, range(t, cut, cut2))], [0.3, 0.92, 0], -0.03);
    else { const k = range(t, cut2, TT); place(c, [lerp(-1.0, -0.4, k), 1.35, lerp(3.1, 2.9, k)], [0.05, 0.9, 0], lerp(0.05, -0.02, k)); }
    return { bloom: 0.3, exposure: 1.1 };
  } };
}
// 5: part of that backing is giant notes, locked in a vault — notes on the shelf, the round door swings shut
function s_vault({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [1, 5, 2], sun: 0.3 }); hideShadowFloor(scene); skyTo(scene, 0x1a2230, 0x2e3a4c, 0x2e3a4c, 0x1a2230);
  scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x203040, 0.8)); const Vt = vault(); scene.add(Vt);
  const N = giantNote(); N.scale.setScalar(2.2); N.position.set(-0.3, 1.15 + 0.03 + 0.21 * 1.1, -0.9); N.rotation.x = -0.1; scene.add(N);
  const G = giantNote('£1,000,000', '#1a4a3a', '#e6efe6'); G.scale.setScalar(2.2); G.position.set(0.32, 1.15 + 0.03 + 0.21 * 1.1, -0.95); G.rotation.set(-0.1, -0.1, 0); scene.add(G);
  const lamp = new THREE.PointLight(0xfff0d0, 1.2, 2.5, 1.5); lamp.position.set(0, 1.75, -0.4); scene.add(lamp);
  const wall = new THREE.Mesh(new THREE.RingGeometry(1.0, 6, 64), std(0x5a6270, { metalness: 0.3, roughness: 0.5 })); wall.position.set(0, 1.15, 0.0); scene.add(wall);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), std(0x3a3e46, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.position.set(0, 0, 3); scene.add(fl);
  const c = cam(34); const TT = D(5);
  return { scene, camera: c, update(t) {
    const k = easeInOut(range(t, 0.15, TT * 0.75)); Vt.open(1 - k); Vt.spin(range(t, TT * 0.7, TT) * 3);
    if (t < TT * 0.6) place(c, [0.3, 1.1, lerp(4.6, 4.3, t / TT)], [0, 1.0, -0.4]); else place(c, [-0.4, 1.3, lerp(2.2, 2.05, range(t, TT * 0.6, TT))], [-0.2, 1.15, 0], 0.04);
    if (k > 0.98 && t < TT * 0.8) addShake(c, t, 0.8, 2);
    return { bloom: 0.2, exposure: 0.95 };
  } };
}

// 6: so a Scottish fiver is as safe as an English one... because of notes like this — push back into the vault on the turning Titan (= opening frame)
function s_loop({ makeStage }) {
  const { scene, N, Du } = heroScene(makeStage); const c = cam(34); const TT = D(6), cut = TT * 0.45;
  const Ns = regionalNotes(); Ns.forEach(n => scene.add(n)); const R = rng(9); const ph = Ns.map(() => [R() * 6, 0.4 + R() * 0.3]);
  // fiver vs fiver set, off to the side of the vault room
  const F = new THREE.Group(); F.position.set(3, 1.1, 0); scene.add(F);
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), new THREE.MeshBasicMaterial({ color: 0x1d3a6a })); bg.position.z = -0.4; F.add(bg);
  const sc = regionalNotes()[0]; sc.scale.setScalar(1.3); sc.position.set(0, 0.07, 0); F.add(sc);
  const en = giantNote('£5', '#3a4a6a', '#eef0f4'); en.scale.setScalar(0.66); en.position.set(0, -0.08, 0); F.add(en);
  const eq = textPlate('=', 0.05, 0.05, '#fff', null); eq.position.set(0.0, -0.005, 0.01); F.add(eq);
  const ok = check(true, 0.05); ok.renderOrder = 1000; F.add(ok); ok.position.set(0.09, -0.005, 0.02);
  const tS = textPlate('SCOTTISH £5', 0.16, 0.03, '#fff', '#2a5a9a'); tS.position.set(0, 0.125, 0.01); F.add(tS);
  const tE = textPlate('ENGLISH £5', 0.16, 0.03, '#fff', '#3a4a6a'); tE.position.set(0, -0.155, 0.01); F.add(tE);
  const fL = new THREE.PointLight(0xffffff, 1.2, 2, 1.5); fL.position.set(0, 0.2, 0.5); F.add(fL);
  return { scene, camera: c, update(t) {
    N.rotation.y = noteTurn(t - TT); N.position.y = 0.95 + 0.18; Du.rotation.y = t * 0.05;
    if (t < cut) { sc.rotation.y = Math.sin(t * 1.5) * 0.12; en.rotation.y = -Math.sin(t * 1.5) * 0.12; stamp(ok, t, cut * 0.55);
      place(c, [3 + 0.02, 0.99, lerp(0.9, 0.85, t / cut)], [3, 0.98, 0]); Ns.forEach(n => n.visible = false); return { bloom: 0.3, exposure: 1.05 }; }
    const k = easeInOut(range(t, cut, TT)), tt = t - cut, T2 = TT - cut;
    Ns.forEach((n, i) => { const f = range(tt, i * 0.08, T2 * 0.6 + i * 0.08); n.visible = f < 1; const a = ph[i][0] + f * 3;
      n.position.set(Math.cos(a) * ph[i][1] * (1 - f), 1.13 + (1 - f) * 0.3, Math.sin(a) * ph[i][1] * (1 - f)); n.rotation.set(f * 3 + i, a, 0); n.scale.setScalar(1 - f * 0.7); });
    place(c, [lerp(-0.25, HOOK0[0][0], k), lerp(1.4, HOOK0[0][1], k), lerp(1.3, HOOK0[0][2], k)], HOOK0[1]);
    return { bloom: 0.35, exposure: 1.15 };
  } };
}

const BUILD = [s_open, s_spend, s_names, s_six, s_backed, s_vault, s_loop];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const CUTF = {};   // in-shot angle cuts are inside s_open, s_names, s_six, s_backed (sound.py CF)
for (const k in CUTF) SHOTS[k].cuts = CUTF[k].map(f => D(+k) * f);
