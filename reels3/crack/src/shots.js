// "You Hear the Bullet Before the Gun. Why?" - Military Mysteries #001 (16 Dec 2026). Object-only mystery style:
// no people, dusk desert valley, an empty helmet on a sandbag post = "you", rifle on the far ridge, bullet + Mach cone,
// sound shell, boat wake, map arrows, stopwatch. Works portrait (Short) and ?wide=1 (long video chapter).
import * as THREE from 'three';
import { duskWorld, post, rifle, bullet, machCone, soundShell, crackRing, boatScene, arrow, heightAt, RIFLE, TARGET_MISS, VS, VB, MU } from './crackkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.35, DURATION - 0.05, DURATION, DURATION + 1]];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [4.15, 5.3, 'HOW?', 96],
  [Math.max(5.35, Wd('three', 'l2', B(1) + 0.9)), B(2) - 0.05, '343 m/s', 70],
  [Wd('twice', 'l3', B(2) + 1.2), B(3) - 0.05, '2.5x FASTER', 62],
  [Wd('crack', 'l6', B(5) + 1.8), B(6) - 0.05, 'CRACK!', 84],
  [Wd('thump', 'l7', B(6) + 1.4), B(7) - 0.05, 'THUMP...', 72],
  [Wd('lies', 'l8', B(7) + 0.6), B(8) - 0.05, 'THE CRACK LIES', 56],
  [Wd('count', 'l9', B(8) + 1.5), B(9) - 0.05, 'COUNT THE GAP', 58],
  [Wd('close', 'l11', B(10) + 0.8), B(11) - 0.05, 'CLOSE!', 84],
  [Wd('trust', 'l12', B(11) + 0.8), DURATION - 0.1, 'CRACK OR THUMP?', 54],
];

const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
// anticipation (small pull back) then overshoot settle - for camera moves
const antic = (u, back = 0.08) => u <= 0 ? 0 : u < 0.2 ? -back * Math.sin(u / 0.2 * Math.PI / 2) : -back + (1 + back) * backOut((u - 0.2) / 0.8, 1.3);
const DUSK = (o = {}) => ({ exposure: 0.85, bloom: 0.7, ...o });

// ---------- shared world ----------
function world(makeStage) {
  const scene = makeStage({ shadowSize: 12, sunDir: [-14, 7, -40], sun: 2.6 }); const Wd_ = duskWorld(scene);
  const P = post(); scene.add(P);
  const R = rifle(); R.scale.setScalar(2.5); R.position.copy(RIFLE); R.position.y = heightAt(RIFLE.x, RIFLE.z) + 0.3;  scene.add(R);
  R.updateMatrixWorld(true); const M = R.localToWorld(R.muzzle.clone());
  const dir = TARGET_MISS.clone().sub(M).normalize(); R.lookAt(R.position.clone().add(dir.clone().setY(0)));   // aim down the valley
  R.updateMatrixWorld(true); const M2 = R.localToWorld(R.muzzle.clone()); const dir2 = TARGET_MISS.clone().sub(M2).normalize();
  const Bu = bullet(); scene.add(Bu); const C = machCone(); scene.add(C); const S = soundShell(); S.position.copy(M2); S.groundY = heightAt(M2.x, M2.z); scene.add(S);
  const ring = crackRing(); scene.add(ring);
  return { scene, W: Wd_, P, R, M: M2, dir: dir2, Bu, C, S, ring };
}
// flight state tau seconds after the shot with world speeds vb (bullet) and vb*VS/VB (sound)
function fly(w, tau, vb = 60, coneMax = 30) {
  const on = tau >= 0; w.Bu.visible = w.C.visible = on; w.S.set(on ? tau * vb * VS / VB : 0, on ? 1 : 0);
  if (!on) return null;
  const p = w.M.clone().addScaledVector(w.dir, tau * vb); w.Bu.position.copy(p); w.Bu.glow.scale.setScalar(w.glowS || 0.0001); w.Bu.lookAt(p.clone().add(w.dir)); w.Bu.setTrail(Math.min(tau * vb, w.trailL || 2.5), w.trailW || 1);
  w.C.position.copy(p); w.C.lookAt(p.clone().add(w.dir)); w.C.set(Math.min(tau * vb * 0.95, coneMax), tau, 0.9);
  w.R.fire(tau);
  return p;
}
// screen-anchored HTML tag at a world point
function tag(c, W, H, p, text, color = '#fff', bg = 'rgba(10,14,30,.78)', size = 30, ax = -50) {
  c.aspect = W / H; c.updateProjectionMatrix(); c.updateMatrixWorld(true);
  const v = p.clone().project(c); if (v.z > 1) return '';
  const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H;
  const bw = text.length * size * 0.7 + 28, bh = size + 16;   // keep the whole label on screen
  const lx = Math.min(Math.max(x + ax / 100 * bw, 24), W - 24 - bw), ly = Math.min(Math.max(y - 1.2 * bh, 24), H - 24 - bh);
  return `<div style="position:absolute;left:${lx}px;top:${ly}px;font:900 ${size}px/1 Lab,Cap,sans-serif;color:${color};background:${bg};padding:8px 14px;border-radius:6px;white-space:nowrap;box-shadow:0 6px 18px rgba(0,0,0,.4)">${text}</div>
    <div style="position:absolute;left:${x - 6}px;top:${y - 6}px;width:12px;height:12px;border-radius:50%;background:${color};box-shadow:0 0 12px ${color}"></div>`;
}
function stopwatch(W, H, sec, k = 1, color = '#fff') {
  const s = Math.max(0, sec), a = (s % 1) * 360, top = W > H ? 90 : 300, sz = W > H ? 200 : 260;
  return `<div style="position:absolute;left:50%;top:${top}px;transform:translateX(-50%) scale(${0.6 + 0.4 * k});opacity:${k};width:${sz}px;text-align:center">
    <svg width="${sz}" height="${sz}" viewBox="-60 -60 120 120"><circle r="52" fill="rgba(10,14,30,.82)" stroke="#f2c14e" stroke-width="5"/>
    ${[...Array(12)].map((_, i) => `<line x1="0" y1="-44" x2="0" y2="-${i % 3 ? 40 : 36}" stroke="#fff" stroke-width="${i % 3 ? 1.5 : 3}" transform="rotate(${i * 30})"/>`).join('')}
    <line x1="0" y1="6" x2="0" y2="-42" stroke="#ff5a3c" stroke-width="4" stroke-linecap="round" transform="rotate(${a})"/><circle r="5" fill="#ff5a3c"/>
    <text y="30" text-anchor="middle" font-size="17" font-weight="900" fill="${color}" font-family="Lab">${s.toFixed(1)} s</text></svg></div>`;
}

// ============ 0: title card (series number + paradox), then the bullet cracks past the helmet ============
function s_hook({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 34 : 46); const d = D(0), tf = 1.5;
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); const ta = 3.4, dist = w.M.distanceTo(V(0, 1.2, 0)); const p = fly(w, dist / 60 + (t - ta) * 0.5, 60, 10);
    const pk = easeOut(range(t, 0, 2.2)); place(c, [lerp(-0.9, -0.35, pk), lerp(1.4, 1.08, pk), lerp(1.8, 0.75, pk)], [0.9, 1.1, -5]); addShake(c, t, 1.2, 1);
    const tc = ta;   // bullet abreast of the helmet
    const k = range(t, tc - 0.02, tc + 0.35); w.ring.set(0); if (k > 0 && k < 0.4) addShake(c, t, 14, 2);
    const card = window.LONGMODE ? 0 : 1 - range(t, 1.25, 1.6);
    const gfx = card > 0 ? `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% ${40 + t * 12}%, rgba(27,38,80,.62), rgba(10,15,34,.74));opacity:${card};transform:scale(${1 + t * 0.06});display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:${W > H ? 0 : 260}px;box-sizing:border-box">
      <div style="font:900 ${W > H ? 26 : 30}px Lab;letter-spacing:8px;color:#f2c14e">MILITARY MYSTERIES</div>
      <div style="font:900 ${W > H ? 120 : 150}px/1 Lab;color:#fff;margin:14px 0 22px;transform:scale(${1.7 - 0.7 * backOut(range(t, 0, 0.5))}) rotate(${-8 + 8 * backOut(range(t, 0, 0.5))}deg)">#001</div>
      <div style="font:900 ${W > H ? 44 : 50}px/1.15 Lab;color:#fff;padding:0 60px;transform:translateY(${120 * (1 - easeOut(range(t, 0.1, 0.6)))}px);opacity:${range(t, 0.1, 0.4)}">You hear the bullet <span style="color:#ff5a3c">before</span> the gun.<br>Why?</div></div>` : '';
    return DUSK({ gfx, dof: { focus: 6, aperture: 0.0008, maxblur: 0.006 }, flash: k > 0 && k < 0.12 ? [255, 240, 220, 0.4] : null });
  } };
}

// ============ 1: sound speed - aerial, rifle fires, the sound shell rolls down the valley ============
function s_sound({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 38 : 46); const d = D(1);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, t - 0.25, 0.0001); w.Bu.visible = w.C.visible = false; w.S.set(Math.max(0, t - 0.25) * 4, 1);
    const r = Math.max(0, t - 0.25) * 4, sd = V(-w.dir.z, 0, w.dir.x).normalize(); const cp = w.M.clone().addScaledVector(sd, 3 + r * 2.6).addScaledVector(w.dir, r * 0.5 - 0.6).add(V(0, 0.5 + r * 0.45, 0)); place(c, cp.toArray(), w.M.clone().addScaledVector(w.dir, r * 0.45 + 0.3).toArray()); addShake(c, t, t > 0.25 && t < 0.5 ? 6 : 0.8, 3);
    return DUSK({ gfx: (t > 1.0 ? tag(c, W, H, w.M.clone().addScaledVector(w.dir, Math.max(0, t - 0.25) * 4), 'SOUND WAVE', '#ffd9a0', undefined, 26, W > H ? -50 : -100) : '') });
  } };
}

// ============ 2: the race - bullet leaves the sound shell behind (side tracking) ============
function s_race({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 36 : 44); const d = D(2);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); const tau = t * 0.55 + 0.02; const p = fly(w, tau, 30);
    const sep = tau * 30 * (1 - VS / VB), s = w.M.clone().addScaledVector(w.dir, tau * 30 * (1 + VS / VB) / 2 + 0.0);
    const side = V(-w.dir.z, 0, w.dir.x).normalize();
    w.glowS = 1.2; w.trailW = 30; w.trailL = 6; if (W > H) place(c, s.clone().addScaledVector(side, 5 + sep * 0.9).add(V(0, 2 + sep * 0.3, 0)).toArray(), s.toArray()); else { const hh = 6 + sep * 2.1; c.position.copy(s).add(V(0, hh, 0)).addScaledVector(w.dir, -1.5).addScaledVector(side, 0.8); c.up.copy(w.dir); c.lookAt(s.clone().addScaledVector(w.dir, sep * 0.08).addScaledVector(side, -hh * 0.14)); } w.C.set(Math.min(tau * 30 * 0.95, 30), tau, 0.45); addShake(c, t, 0.8, 4);
    const sp = w.M.clone().addScaledVector(w.dir, tau * 30 * VS / VB);
    const bars = `<div style="position:absolute;left:${W > H ? 60 : 34}px;top:${W > H ? 70 : 330}px;width:${W > H ? 520 : 300}px;font:900 30px Lab;color:#fff;text-shadow:0 2px 8px #000">
      <div style="margin-bottom:10px">SOUND <span style="color:#ffd9a0">343 m/s</span></div><div style="height:18px;width:${40.4 * easeOut(range(t, 0.2, 1.2))}%;background:#ffd9a0;border-radius:9px"></div>
      <div style="margin:18px 0 10px">BULLET <span style="color:#ff8a4c">~850 m/s</span></div><div style="height:18px;width:${100 * easeOut(range(t, 0.5, 1.5))}%;background:#ff8a4c;border-radius:9px;box-shadow:0 0 16px #ff8a4c"></div></div>`;
    return DUSK({ gfx: bars + tag(c, W, H, p, 'BULLET', '#ff8a4c', undefined, 26) });
  } };
}

// ============ 3: it outruns its own bang - close tracking beside the bullet, the shell wall falls behind ============
function s_outrun({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 34 : 40); const d = D(3);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); const tau = 0.004 + t * 0.022; w.glowS = 0.12; w.trailW = 0.6; w.trailL = 0.6; const p = fly(w, tau, 60); w.Bu.trail.material.opacity = 0.2; w.C.set(Math.min(tau * 60 * 0.95, 3), tau, 0.15);
    const side = V(-w.dir.z, 0, w.dir.x).normalize(); const mid = w.M.clone().addScaledVector(w.dir, tau * 60 * 0.62);
    place(c, mid.clone().addScaledVector(side, lerp(2.2, 2.8, range(t, 0, D(3)))).add(V(0, -0.25, 0)).toArray(), mid.toArray()); addShake(c, t, 0.4, 5);
    const g = tag(c, W, H, p, 'BULLET', '#ff8a4c', undefined, 24) + tag(c, W, H, w.M.clone().addScaledVector(w.dir, tau * 60 * VS / VB).add(V(0, 0.2, 0)), 'ITS OWN BANG', '#ffd9a0', undefined, 22);
    return DUSK({ bloom: 0.3, gfx: g });
  } };
}

// ============ 4: the cone drags behind it - like a boat's wake (in-shot cut to water) ============
function s_cone({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 34 : 42);
  const s2 = makeStage({ shadowSize: 8, sunDir: [-14, 7, -40] }); const boat = boatScene(s2); const c2 = cam(W > H ? 40 : 50);
  const d = D(4), cutAt = Wd('wake', 'l5', B(4) + d * 0.7) - B(4) - 0.35;
  const sh = { scene: w.scene, camera: c, update(t) {
    w.W.update(t);
    if (t < cutAt) { sh.scene = w.scene; sh.camera = c; const tau = 0.35 + t * 0.06; const p = fly(w, tau, 60, 6);
      const side = V(-w.dir.z, 0, w.dir.x).normalize(); const a = t * 0.25;
      w.glowS = 0.05; w.trailW = 0.6; w.Bu.trail.material.opacity = 0.15; place(c, p.clone().addScaledVector(side, lerp(0.75, 0.6, t / 2)).addScaledVector(w.dir, lerp(-1.1, -0.7, t / 2)).add(V(0, -0.25, 0)).toArray(), p.clone().addScaledVector(w.dir, -0.25).toArray()); addShake(c, t, 0.5, 6);
      return DUSK({ bloom: 0.9, gfx: tag(c, W, H, p.clone().addScaledVector(w.dir, -0.55).add(V(0, Math.tan(MU) * 0.55, 0)), 'SHOCK WAVE CONE', '#bfe4ff', undefined, 24) }); }
    sh.scene = s2; sh.camera = c2; const u = t - cutAt; boat.update(u, 4 + u * 3);
    place(c2, [3.5, 5.5, -6 + u * 3], [0, 0, 2 + u * 3]); addShake(c2, u, 0.6, 7);
    return DUSK({ gfx: tag(c2, W, H, V(0, 0.6, 4 + u * 3), 'SAME SHAPE', '#fff', undefined, 26) });
  }, cuts: [cutAt] };
  return sh;
}

// ============ 5: the cone sweeps over the helmet - CRACK ============
function s_crack({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 34 : 44); const d = D(5);
  const tc = Wd('crack', 'l6', B(5) + d * 0.75) - B(5);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); const vb = 20; const dist = w.M.distanceTo(V(0, 1.2, 0)); const tau = (t - tc) + dist / vb; fly(w, tau, vb, 8);
    const k = range(t, tc, tc + 0.4); w.ring.set(0);
    const hit = t > tc && t < tc + 0.5; w.P.helmet.position.y = 0.92 + (hit ? Math.sin((t - tc) * 60) * 0.006 * (1 - k) : 0);
    place(c, [-0.35, 1.08, 0.75], [0.9, 1.05, -5]); addShake(c, t, hit ? 10 * (1 - k) : 0.8, 8);
    return DUSK({ flash: t > tc && t < tc + 0.06 ? [255, 255, 255, 0.45] : null, dof: { focus: 2.8, aperture: 0.0012, maxblur: 0.008 } });
  } };
}

// ============ 6: the thump is still on its way - the sound shell rolling toward the post ============
function s_thump({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 32 : 40); const d = D(6);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, 5, 1); w.Bu.visible = w.C.visible = false; w.R.fire(9);
    const r = w.M.distanceTo(V(0, 1, 0)) - lerp(26, 12, t / d); w.S.set(r, 1);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(1.4, 1.0, k), lerp(2.6, 2.2, k), lerp(3.6, 2.8, k)], [-0.8, 0.6, -14]); addShake(c, t, 0.7, 9);
    return DUSK({ gfx: tag(c, W, H, V(-1.5, 0.4, -(w.M.distanceTo(V(0,1,0)) - r) + 2), 'THUMP', '#ffd9a0', undefined, 24) });
  } };
}

// ============ 7: the crack lies - top-down map, red arrow (where the crack seems to come from) vs green (the gun) ============
function s_lie({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 40 : 50); const d = D(7);
  const red = arrow(0xff4a3a, 0.38), green = arrow(0x46e07a, 0.38); w.scene.add(red, green);
  const pm = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: 0.85, depthTest: false });
  const path = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.02, 60), pm); path.renderOrder = 7; path.position.set(2.6, 1.5, -25); w.scene.add(path);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, -1); w.S.set(0, 0);
    const L = V(0, 1.5, 0), pe = V(2.6, 1.5, -1.2), pg = V(-0.5, 1.5, -11);
    red.set(pe, L, easeOut(range(t, 0.3, 0.9))); green.set(pg, L, easeOut(range(t, 1.4, 2.1)));
    const k = easeInOut(range(t, 0, d)); if (W > H) { c.position.set(0.9, lerp(14.5, 13, k), -5.0); c.up.set(1, 0, 0); c.lookAt(0.9, 0, -5.0); } else { c.position.set(0.8, lerp(11, 9.5, k), -3.6); c.up.set(0, 0, -1); c.lookAt(0.8, 0, -3.8); } addShake(c, t, 0.5, 10);
    let g = tag(c, W, H, L, 'YOU', '#fff', undefined, 24) + tag(c, W, H, V(2.6, 1.5, -8), 'BULLET PATH', '#ffd9a0', undefined, 20, W > H ? -50 : -100);
    if (t > 0.5) g += tag(c, W, H, pe, 'CRACK SEEMS HERE', '#ff6a5a', undefined, 22, W > H ? -50 : -100);
    if (t > 1.6) g += tag(c, W, H, pg, 'GUN IS THIS WAY', '#46e07a', undefined, 22);
    return DUSK({ gfx: g });
  } };
}

// ============ 8: wait for the thump and count - from behind the helmet, the far flash, a stopwatch ============
function s_count({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 28 : 34); const d = D(8), t0 = 0.4, gap = 1.0;
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, -1); w.R.fire(t - t0);
    w.S.set(0, 0);
    { const kp = easeInOut(range(t, 0, 3.6)); place(c, [lerp(1.3, -0.6, kp), lerp(1.45, 1.2, kp), lerp(1.6, 0.8, kp)], [lerp(-0.5, -3.5, kp), 3.0, -40]); } addShake(c, t, 0.9, 11);
    const run = t >= t0 ? Math.min(t - t0, gap) : 0;
    let g = stopwatch(W, H, run, easeOut(range(t, 0.1, 0.4)), t - t0 >= gap ? '#46e07a' : '#fff');
    if (t > t0 && t < t0 + 0.5) g += tag(c, W, H, V(0.2, 1.2, -0.6), 'CRACK', '#ff6a5a', undefined, 26);
    if (t > t0 + gap) g += tag(c, W, H, w.M, 'THUMP', '#46e07a', undefined, 26);
    return DUSK({ gfx: g, dof: { focus: 40, aperture: 0.0003, maxblur: 0.004 } });
  } };
}

// ============ 9: one second = about 600 m - aerial distance line from the post to the rifle ============
function s_dist({ makeStage, W, H, o = {} }) {
  const SEC = o.sec || 1.0, FR = o.frac || 1, LBL = o.label || 'SHOOTER ≈ 600 m';
  const w = world(makeStage); const c = cam(W > H ? 40 : 50); const d = D(9);
  const lm = new THREE.MeshBasicMaterial({ color: 0xf2c14e, transparent: true, depthTest: false });
  const a = V(0, 1.2, 0), b = w.M.clone(); let tube = null;
  const ticks = [1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.35, 16, 12), lm); m.renderOrder = 7; w.scene.add(m); return m; });
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, -1); w.S.set(0, 0);
    const k = easeOut(range(t, 0.3, 2.0)) * FR; const e = a.clone().lerp(b, Math.max(0.01, k));
    if (tube) { w.scene.remove(tube); tube.geometry.dispose(); } tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(a, e), 8, 0.14, 8), lm); tube.renderOrder = 7; w.scene.add(tube);
    ticks.forEach((m, i) => { m.position.copy(a.clone().lerp(b, (i + 1) / 4)); m.visible = k >= (i + 1) / 4; });
    const u = easeInOut(range(t, 0, d)); const mid = a.clone().lerp(b, 0.5); if (W > H) place(c, [mid.x + lerp(52, 56, u), lerp(30, 34, u), mid.z + lerp(6, 2, u)], [mid.x, 0, mid.z]); else place(c, [mid.x + lerp(30, 34, u), lerp(26, 30, u), mid.z + lerp(10, 4, u)], [mid.x, 0, mid.z + 2]); addShake(c, t, 0.6, 12);
    let g = stopwatch(W, H, SEC, easeOut(range(t, 0, 0.3)), '#f2c14e') + tag(c, W, H, a, 'YOU', '#fff', undefined, 22);
    if (k > 0.97 * FR) g += tag(c, W, H, a.clone().lerp(b, FR), LBL, '#f2c14e', undefined, 26);
    return DUSK({ gfx: g });
  } };
}

// ============ 10: no gap at all - the rifle is right there in the scrub ============
function s_close({ makeStage, W, H }) {
  const w = world(makeStage); const c = cam(W > H ? 22 : 26); const d = D(10);
  w.R.scale.setScalar(1.1); w.R.position.set(-2.2, heightAt(-2.2, -6) + 0.16, -6); w.R.lookAt(0, 1.2, 2); w.R.updateMatrixWorld(true);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); w.Bu.visible = w.C.visible = false; w.S.set(0, 0); w.R.fire(t - 0.35);
    const k = antic(range(t, 0.3, 1.1)); place(c, [lerp(0.4, -0.3, k), 1.2, lerp(1.4, -1.2, k)], [-2.2, heightAt(-2.2, -6) + 0.4, -6]); addShake(c, t, t > 0.35 && t < 0.7 ? 8 : 0.8, 13);
    return DUSK({ gfx: stopwatch(W, H, 0, 1, '#ff5a3c') + (t > 0.4 ? tag(c, W, H, w.R.localToWorld(w.R.muzzle.clone()), 'RIGHT HERE', '#ff6a5a', undefined, 26) : ''), flash: t > 0.35 && t < 0.4 ? [255, 200, 120, 0.3] : null });
  } };
}

// ============ 11: end - the empty helmet at dusk, slow push, comment question ============
function s_end({ makeStage, W, H }) {   // the hook's own view of the helmet on the sandbags (the low side view made it look like it floats)
  const w = world(makeStage); const c = cam(W > H ? 34 : 46); const d = D(11);
  return { scene: w.scene, camera: c, update(t) {
    w.W.update(t); fly(w, -1); w.S.set(0, 0);
    const k = easeInOut(range(t, 0, d)); place(c, [lerp(-0.95, -0.6, k), lerp(1.45, 1.25, k), lerp(2.0, 1.2, k)], [0.9, 1.1, -5]); addShake(c, t, 1.2, 1);
    return DUSK({ dof: { focus: 6, aperture: 0.0008, maxblur: 0.006 } });
  } };
}

const BUILD = [s_hook, s_sound, s_race, s_outrun, s_cone, s_crack, s_thump, s_lie, s_count, s_dist, s_close, s_end];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: [] }));
export const BUILDERS = { s_hook, s_sound, s_race, s_outrun, s_cone, s_crack, s_thump, s_lie, s_count, s_dist, s_close, s_end };
