// "Why Did Thousands of Planes Get Zebra Stripes in One Night?" — Military reel on the three.js pipeline
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { bomber, fighter, cloud, cloudCarpet, runway, collar, puffs, ALU } from './ballprops.js';
import { stripedFighter, transport, sea, warship, aaGun, nightSky, workLamp, brush, paintCan, orderSheet, SAILOR, CREWMAN, steelHelmet, fieldCap } from './stripeprops.js';
import { glow, toXray, tubeAlong } from './gumprops.js';
import { sparks, streak } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD, VO_END } from './timing.js';
import { rng } from './textures.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.5, DURATION - 0.01, DURATION, DURATION + 1]];
const W = (w, line, fb = 0) => WORD[`${w}@l${line}`] ?? fb;      // absolute word time
const at = (w, line, beat) => W(w, line, BEATS[beat][0] + 0.5) - BEATS[beat][0];  // -> local shot time
// [t0, t1, text, size]
export const LABELS = [
  [W('july', 2), BEATS[1][1], 'SICILY 1943', 76],
  [W('fire', 3), BEATS[2][1], 'FRIENDLY FIRE', 62],
  [W('twenty-three', 4), BEATS[3][1], '23 SHOT DOWN', 66],
  [W('eleven', 5), BEATS[4][1], '11,590 PLANES', 62],
  [W('friend', 6), BEATS[5][1], 'FRIEND OR ENEMY?', 50],
  [W('three', 7), BEATS[6][1], '3 WHITE + 2 BLACK', 48],
  [W('night', 9), BEATS[8][1], 'ALL NIGHT', 76],
  [W('wet', 10), BEATS[9][1], 'WET PAINT', 76],
  [W('month', 12), BEATS[11][1], '1 MONTH LATER', 60],
];



const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);

// living face: eye darts (held, then snap), brow twitches, regular blinks, breath in the jaw (no talking)
function live(f, t, seed = 0, k = 1) {
  const step = Math.floor(t * 2.2 + seed), fr = t * 2.2 + seed - step;
  const h = n => (Math.sin(n * 12.9898 + seed * 78.233) * 43758.5453) % 1;
  const ease = Math.min(1, fr / 0.12);
  const lx = lerp(h(step - 1) * 0.9, h(step) * 0.9, ease), ly = lerp(h(step + 7) * 0.35, h(step + 8) * 0.35, ease);
  const look = f.look || [0, 0];
  const blinkPh = (t + seed * 0.37) % 1.4;
  return { ...f,
    look: [look[0] + lx * k, look[1] + ly * k],
    brow: (f.brow || 0) + 0.25 * k * Math.max(0, Math.sin(t * 3.1 + seed)) ** 3,
    worry: (f.worry || 0) + 0.15 * k * Math.sin(t * 1.7 + seed),
    jaw: (f.jaw || 0) + 0.035 * k * (0.5 + 0.5 * Math.sin(t * 4.4 + seed)),
    blink: Math.max(f.blink || 0, clamp(1 - Math.abs(blinkPh - 0.7) / 0.07)),
  };
}
const breathe = t => Math.sin(t * 2.2) * 0.02;
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function lookFrom(c, target, dist, yaw, pitch, fov) {
  if (fov) c.fov = fov;
  c.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  c.up.set(0, 1, 0); c.lookAt(target);
}
function bigCam(fov = 35) { const c = cam(fov); c.near = 0.05; c.far = 6000; return c; }

// ---------- stages ----------
function skyStage(makeStage, { sunset = false, carpet = true } = {}) {
  const scene = makeStage({ shadowSize: 18, sunDir: sunset ? [-60, 18, -30] : [-30, 60, 40], sun: sunset ? 2.6 : 2.4 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const k = scene.userData.key; k.shadow.camera.far = 200; k.shadow.camera.updateProjectionMatrix();
  const u = scene.userData.sky.material.uniforms;
  if (sunset) {
    u.top.value.set(0x2a3f7a); u.mid.value.set(0xd8708a); u.horizon.value.set(0xffb060); u.floorC.value.set(0xff9a50);
    k.color.set(0xffb070);
    scene.fog = new THREE.Fog(0xffa868, 300, 3500);
  } else {
    u.top.value.set(0x0f7cc4); u.mid.value.set(0x3fb0ea); u.horizon.value.set(0xbfeafb); u.floorC.value.set(0xd8f2fc);
    scene.fog = new THREE.Fog(0xc6ecfb, 400, 4000);
  }
  if (carpet) { const cc = cloudCarpet(); if (sunset) cc.material.color.set(0xffc49a); scene.add(cc); }
  return scene;
}
// clouds drifting backwards past a plane that flies +z (plane stays still, world moves)
function flyClouds(scene, { n = 14, seed = 5, x = [-120, 120], y = [-70, -12], z = [-400, 400], size = [10, 22], tint = null } = {}) {
  const r = rng(seed), list = [];
  for (let i = 0; i < n; i++) {
    const c = cloud(seed * 13 + i, lerp(size[0], size[1], r()));
    if (tint) c.children.forEach(m => { m.material = m.material.clone(); m.material.color.set(tint); m.material.emissive.set(tint).multiplyScalar(0.4); });
    const p = [lerp(x[0], x[1], r()), lerp(y[0], y[1], r()), lerp(z[0], z[1], r())];
    if (Math.abs(p[0]) < 25 && p[1] > -25) p[0] += p[0] < 0 ? -30 : 30;   // keep the plane's own space clear
    c.position.set(...p); scene.add(c); list.push([c, p]);
  }
  const span = z[1] - z[0];
  return (t, v = 70) => list.forEach(([c, p]) => { c.position.z = z[0] + (((p[2] - z[0] - t * v) % span) + span) % span; });
}


// ---------- people ----------
function sailor(skin = SKIN.tan, hair = 0x2a1a10) { const p = makePerson({ ...SAILOR, skin, hair }); steelHelmet(p); return p; }
function crewman(skin = SKIN.light, hair = 0x6a3a1a, eyes = 0x3d6db5) { const p = makePerson({ ...CREWMAN, skin, hair, eyes }); fieldCap(p); return p; }
function relax(p, t, extra = {}) { const o = { ...RELAX, ...extra }; o.chest = [(extra.chest?.[0] || 0) + breathe(t), extra.chest?.[1] || 0, extra.chest?.[2] || 0]; p.setPose(o); }
// brush in the right hand; stroke(u) sweeps the arm forward/back
function holdBrush(p, wide = true) { const b = brush(wide); p.j.rWr.add(b); b.position.set(0, -0.08, 0.02); b.rotation.set(0.25, 0, 0); p.setHand('r', 'hold'); return b; }
function paintPose(p, t, s, extra = {}) {   // s = stroke phase 0..1, painting something at chest height in front
  const sw = Math.sin(s * Math.PI * 2);
  relax(p, t, { spine: [0.25, 0, 0], neck: [0.25, 0, 0], rSh: [-1.15 + sw * 0.25, 0.1, -0.15], rEl: [-0.5 - sw * 0.2, 0, 0], lSh: [0.05, 0, 0.4], lEl: [-1.2, 0, 0], ...extra });
}
// night airfield stage
function nightField(makeStage, { lamps = [[-3, 0, 2], [4, 0, -1]] } = {}) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-10, 30, 15], sun: 1.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const rw = runway(); rw.children[0].material = rw.children[0].material.clone(); rw.children[0].material.color.set(0x2f4a2a); scene.add(rw);
  nightSky(scene);
  scene.userData.moon.position.set(-40, 30, -60);
  lamps.forEach(l => { const L = workLamp(8); L.position.set(...l); scene.add(L); });
  return scene;
}
function seaStage(makeStage, night = true) {
  const scene = makeStage({ shadowSize: 30, sunDir: [-20, 40, 20], sun: night ? 1.5 : 2.4 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const s = sea(4000, night); scene.add(s); scene.userData.sea = s;
  if (night) { nightSky(scene); scene.userData.moon.position.set(30, 25, -60); }
  return scene;
}
function tracers(scene, n = 10, color = 0xffb060) { const l = []; for (let i = 0; i < n; i++) { const s = streak(color); scene.add(s); l.push(s); } return l; }
function fireTracers(list, from, dir, t, on, speed = 5, reach = 160, spread = 0.05, seed = 0) {
  list.forEach((s, i) => {
    const ph = (t * speed + i / list.length) % 1;
    const d = dir.clone().add(V(Math.sin(i * 7.1 + seed) * spread, Math.cos(i * 3.3 + seed) * spread, 0)).normalize();
    const a = from.clone().addScaledVector(d, ph * reach), b = a.clone().addScaledVector(d, 5);
    s.set(a, b, 0.09, on ? 0.95 : 0);
  });
}

// ============ 0: hook - a crewman slaps a white stripe on a fighter at night ============
function s_hook({ makeStage }) {
  const scene = nightField(makeStage, { lamps: [[-2.5, 0, 2.5], [6, 0, -3]] });
  const f = stripedFighter(1); f.position.set(0, 1.25, 0); f.rotation.x = -0.12; scene.add(f);
  const others = [-14, 14].map((x, i) => { const o = stripedFighter(2 + i); o.position.set(x, 1.25, -8 - i * 3); o.rotation.x = -0.12; scene.add(o); return o; });
  const p = crewman(); p.root.position.set(-2.6, 0, 1.6); p.root.rotation.y = 2.2; scene.add(p.root);
  const b = holdBrush(p); const can = paintCan(); can.position.set(-2.2, 0, 2.2); scene.add(can);
  const c = cam(34);
  const rev = 1.5;
  return { scene, camera: c, update(t) {
    // stripes appear as he paints: the wing stripe under his brush grows, the rest come on all over the field
    const grow = clamp(t / 1.4);
    f.paint(st => st.wing && st.mesh.position.x < 0 && st.i === 0 ? grow : st.wing && st.mesh.position.x < 0 && st.i === 1 ? range(t, 1.2, 2.2) : range(t, rev + 0.2 + st.i * 0.12, rev + 0.5 + st.i * 0.12));
    others.forEach((o, k) => o.paint(st => range(t, rev + 0.1 + k * 0.2 + st.i * 0.1, rev + 0.4 + k * 0.2 + st.i * 0.1)));
    f.prop.spin(0);
    paintPose(p, t, t * 1.6);
    p.setFace(live({ brow: 0.3, jaw: 0.05, look: [0.2, -0.4] }, t, 1));
    if (t < rev) {
      const k = easeOut(t / rev);
      place(c, [lerp(-1.0, -1.3, k), lerp(1.75, 1.6, k), lerp(3.4, 3.0, k)], [-2.3, 1.15, 1.2]); c.fov = 38;
      addShake(c, t, 1.2, 1);
      return { dof: { focus: 1.3, aperture: 0.002, maxblur: 0.01 }, exposure: 1.15 };
    }
    const k = easeOut(range(t, rev, BEATS[0][1] - BEATS[0][0]));
    place(c, [lerp(-5, -12, k), lerp(2.2, 6, k), lerp(6, 13, k)], [0, 0.8, -3]); c.fov = 40;
    addShake(c, t, 1.0, 2);
    return { exposure: 1.15 };
  } };
}

// ============ 1: July 1943, paratroop planes over Sicily (night, sea) ============
function s_sicily({ makeStage }) {
  const scene = seaStage(makeStage, true);
  const T = []; for (let i = 0; i < 6; i++) { const t = transport(); t.position.set((i % 3 - 1) * 26, 120 + (i % 2) * 6, -i * 28); scene.add(t); T.push(t); }
  const coast = new THREE.Mesh(new THREE.ConeGeometry(260, 60, 7), new THREE.MeshStandardMaterial({ color: 0x1a2416, roughness: 1, flatShading: true })); coast.position.set(-300, 5, -900); coast.scale.set(2.5, 1, 1); scene.add(coast);
  const c = bigCam(38);
  return { scene, camera: c, update(t) {
    T.forEach((p, i) => { p.spin(t + i); p.position.z = -i * 28 - 120 + t * 30; p.position.y = 120 + (i % 2) * 6 + Math.sin(t + i) * 0.4; });
    scene.userData.sea.tex.offset.y = t * 0.01;
    const k = smooth(t / (BEATS[1][1] - BEATS[1][0]));
    place(c, [lerp(55, 40, k), lerp(112, 118, k), lerp(40, 30, k)], [0, 120, lerp(-70, -40, k)]);
    addShake(c, t, 2, 3);
    return { exposure: 1.2 };
  } };
}

// ============ 2: their own ships open fire ============
function s_ships({ makeStage }) {
  const scene = seaStage(makeStage, true);
  const ship = warship(); ship.position.set(0, 0, 0); scene.add(ship);
  const ship2 = warship(); ship2.position.set(60, 0, -80); ship2.rotation.y = 0.3; scene.add(ship2);
  const gun = aaGun(); gun.position.set(0, 3.25, 14); scene.add(gun);
  const gl = new THREE.PointLight(0xffd08a, 10, 8, 1.5); gl.position.set(1.5, 6, 16); scene.add(gl);
  const sl = sailor(); sl.root.position.set(-0.9, 3.25, 13.2); sl.root.rotation.y = 0.5; scene.add(sl.root);
  const pl = transport(); scene.add(pl);
  const tr = tracers(scene, 14), tr2 = tracers(scene, 10);
  const flash = glow(0xffc060, 1.5); scene.add(flash);
  const c = bigCam(36);
  const fire = at('fire', 3, 2), cut = at('enemy', 3, 2);
  return { scene, camera: c, update(t) {
    pl.spin(t); pl.position.set(-30 + t * 18, 95, -40);
    scene.userData.sea.tex.offset.y = t * 0.01;
    const gp = gun.position.clone().add(V(0, 1.45, 0)); const toP = pl.position.clone().sub(gp);
    const yaw = Math.atan2(toP.x, toP.z), pit = Math.atan2(toP.y, Math.hypot(toP.x, toP.z));
    gun.aim(yaw, pit);
    const on = t > fire;
    gun.updateMatrixWorld(true);
    const mp = gun.muzzles[0].getWorldPosition(V());
    fireTracers(tr, mp, toP.clone().normalize(), t, on, 4);
    gl.intensity = on ? 10 + 30 * Math.max(0, Math.sin(t * 50)) : 10;
    fireTracers(tr2, ship2.position.clone().add(V(0, 8, 0)), pl.position.clone().sub(ship2.position).normalize(), t, on, 3.5, 160, 0.08, 3);
    flash.position.copy(mp); flash.material.opacity = on ? Math.max(0, Math.sin(t * 50)) : 0;
    const look = range(t, 0.2, 0.8);
    relax(sl, t, { neck: [-0.6 * look, 0.2, 0], head: [-0.3 * look, 0, 0], rSh: [-1.2 * look, 0, -0.3], lSh: [-1.2 * look, 0, 0.3], rEl: [-0.6, 0, 0], lEl: [-0.6, 0, 0] });
    sl.setFace(live({ brow: on ? -0.8 : 0.3, worry: on ? 0 : 0.5, jaw: on ? 0.35 : 0, look: [0, 0.8] }, t, 2));
    sl.setHand('l', 'hold'); sl.setHand('r', 'hold');
    if (t < cut) { // the sailor looks up at dark shapes in the sky
      const hp = sl.headPos();
      place(c, [hp.x + 0.5, hp.y - 0.1, hp.z + 1.2], [hp.x, hp.y + 0.05, hp.z]); c.fov = 34;
      return { exposure: 1.25, dof: { focus: 2.1, aperture: 0.0015, maxblur: 0.008 } };
    }
    place(c, [18, 9, 36], [0, lerp(10, 18, range(t, cut, fire + 0.5)), 4]); c.fov = 56;
    addShake(c, t, on ? 3 : 1, 4);
    return { exposure: 1.2, bloom: 1.2, flash: on && Math.sin(t * 50) > 0.8 ? [255, 190, 90, 0.08] : null };
  } };
}

// ============ 3: 23 planes shot down by their own side ============
function s_down({ makeStage }) {
  const scene = seaStage(makeStage, true);
  const P = [0, 1, 2].map(i => { const p = transport(); scene.add(p); return p; });
  const smokes = P.map((p, i) => { const s = puffs(16, { color: 0x222222, size: 7, life: 1.4, dir: V(0, 0.2, -1), speed: 20, opacity: 0.85, seed: 4 + i }); p.add(s); s.position.z = -1; return s; });
  const fires = P.map(p => { const g = glow(0xff6a20, 7); p.add(g); g.position.set(4.5 / 0.72 * 0.72, 0, 1); return g; });
  const tr = tracers(scene, 16);
  const c = bigCam(40);
  return { scene, camera: c, update(t) {
    P.forEach((p, i) => {
      const fall = Math.max(0, t - 0.3 - i * 0.35);
      p.spin(t); p.position.set((i - 1) * 30, 110 - fall * fall * 9, -60 + t * 22 - i * 20);
      p.rotation.set(-0.15 * fall, 0, (i - 1) * 0.6 * fall);
      smokes[i].update(t, fall > 0 ? 1 : 0); fires[i].material.opacity = fall > 0 ? 0.8 + 0.2 * Math.sin(t * 30 + i) : 0;
    });
    fireTracers(tr, V(0, 0, 20), V(-0.05, 1, -0.6).normalize(), t, true, 4, 160, 0.25, 1);
    place(c, [40, 85, 60], [0, 95, -40]); c.fov = 44;
    addShake(c, t, 2.5, 5);
    return { exposure: 1.2, bloom: 1.0 };
  } };
}

// ============ 4: D-Day: over 11,000 planes in the sky ============
function s_swarm({ makeStage }) {
  const scene = skyStage(makeStage);
  const planes = [], r = rng(31);
  for (let i = 0; i < 26; i++) { const f = stripedFighter(i); f.position.set((r() - 0.5) * 160, (r() - 0.5) * 50, -r() * 420); f.userData.v = 40 + r() * 15; scene.add(f); planes.push(f); }
  for (let i = 0; i < 10; i++) { const tp = transport(); tp.position.set((r() - 0.5) * 200, -20 + (r() - 0.5) * 30, -r() * 500); tp.userData.v = 30; scene.add(tp); planes.push(tp); }
  const fly = flyClouds(scene, { seed: 41 });
  const c = bigCam(40);
  return { scene, camera: c, update(t) {
    planes.forEach((p, i) => { p.position.z += 0; const z0 = p.userData.z0 ?? (p.userData.z0 = p.position.z); p.position.z = z0 + t * p.userData.v * 0.6; if (p.prop) p.prop.spin(t + i); if (p.spin) p.spin(t + i); });
    fly(t, 40);
    const k = smooth(t / (BEATS[4][1] - BEATS[4][0]));
    place(c, [lerp(30, 10, k), lerp(10, 18, k), lerp(40, 70, k)], [0, 0, -150]);
    addShake(c, t, 1.5, 6);
    return {};
  } };
}

// ============ 5: friend or enemy in one second? ============
function s_which({ makeStage }) {
  const scene = seaStage(makeStage, false);
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x0f7cc4); u.mid.value.set(0x3fb0ea); u.horizon.value.set(0xbfeafb);
  scene.fog = new THREE.Fog(0xc6ecfb, 300, 3000);
  const gun = aaGun(); gun.position.set(0, 0, 0); scene.add(gun);
  const sl = sailor(SKIN.light, 0xc8a060); sl.root.position.set(-0.85, 0, -0.4); sl.root.rotation.y = 0.3; scene.add(sl.root);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(8, 0.2, 8), new THREE.MeshStandardMaterial({ color: 0x8a7a62, roughness: 0.9 })); deck.position.y = -0.1; scene.add(deck);
  const ship = warship(); ship.position.set(0, -3.25, -5); scene.add(ship);
  const f = fighter(5); scene.add(f);
  // silhouette: plane rendered dark against the sky
  f.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.color.set(0x1a1f26); o.material.metalness = 0; } });
  const c = cam(30);
  const q = at('friend', 6, 5);
  return { scene, camera: c, update(t) {
    scene.userData.sea.tex.offset.y = t * 0.01;
    f.position.set(-60 + t * 30, 45, 40); f.lookAt(f.position.clone().add(V(1, 0, 0))); f.prop.spin(t);
    gun.aim(Math.atan2(f.position.x, f.position.z) * range(t, 0.3, 1.2), 0.6 * range(t, 0.3, 1.2));
    relax(sl, t, { neck: [-0.3, 0.3 - t * 0.25, 0], head: [-0.15, 0, 0], rSh: [-2.6, 0, -0.2], rEl: [-1.4, 0, 0] });   // hand shading his eyes
    sl.setHand('r', 'open');
    sl.setFace(live({ brow: 0.9, worry: 0.9, look: [0.3, 0.8] }, t, 3, 0.5));
    const hp = sl.headPos();
    if (t < q) { place(c, [hp.x + 0.35, hp.y - 0.05, hp.z + 0.95], [hp.x, hp.y + 0.05, hp.z]); c.fov = 32; return { dof: { focus: 1.0, aperture: 0.002, maxblur: 0.01 } }; }
    // his view: dark plane shape crossing the sky
    place(c, [hp.x + 0.1, hp.y + 0.35, hp.z + 0.4], [f.position.x * 0.9, f.position.y, f.position.z]); c.fov = 22;
    addShake(c, t, 2, 7);
    return {};
  } };
}

// ============ 6: stripes appear one by one on a turntable fighter ============
function s_stripes({ makeStage }) {
  const scene = makeStage({ shadowSize: 6 });
  const f = stripedFighter(7); f.position.y = 1.4; scene.add(f);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(3, 3.2, 0.3, 48), new THREE.MeshStandardMaterial({ color: 0xdfe6ee, roughness: 0.5 })); ped.position.y = 0.15; ped.receiveShadow = true; scene.add(ped);
  const c = cam(34);
  const t3 = at('three', 7, 6), t2 = at('two', 7, 6), wb = at('wings', 7, 6);
  return { scene, camera: c, update(t) {
    f.rotation.y = 0.6 + t * 0.35; f.prop.spin(t * 0.2);
    f.paint(st => {
      const tt = st.i % 2 === 0 ? t3 + (st.i / 2) * 0.12 : t2 + ((st.i - 1) / 2) * 0.12;
      return easeOut(range(t, tt + (st.wing ? 0 : 0.5), tt + 0.25 + (st.wing ? 0 : 0.5)));
    });
    const k = smooth(t / (BEATS[6][1] - BEATS[6][0]));
    place(c, [lerp(9, 7.5, k), lerp(6, 4.2, k), lerp(9, 7.5, k)], [0, 1.2, 0]);
    return {};
  } };
}

// ============ 7: the order stays secret ============
function s_secret({ makeStage }) {
  const scene = makeStage({ shadowSize: 1.5, sunDir: [2, 6, 1], sun: 0.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.userData.sky.visible = false; scene.background = new THREE.Color(0x0b0d12);
  const desk = new THREE.Mesh(new THREE.BoxGeometry(2, 0.06, 1.2), new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.6 })); desk.position.y = 0.75; desk.receiveShadow = true; scene.add(desk);
  const sheet = orderSheet(); sheet.rotation.x = -Math.PI / 2; sheet.rotation.z = 0.12; sheet.position.set(0, 0.785, 0); scene.add(sheet);
  const lamp = new THREE.SpotLight(0xffd8a0, 3, 4, 0.6, 0.5, 1.5); lamp.position.set(-0.4, 1.7, 0.3); lamp.target.position.set(0, 0.78, 0); lamp.castShadow = true; scene.add(lamp, lamp.target);
  const hand = new THREE.Group(); scene.add(hand);   // the stamp in a hand
  const stampB = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.06, 20), new THREE.MeshStandardMaterial({ color: 0x8a2020 })); hand.add(stampB);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), new THREE.MeshStandardMaterial({ color: 0x5a3a22 })); knob.position.y = 0.09; hand.add(knob);
  const h2 = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.08, 10), knob.material); h2.position.y = 0.05; hand.add(h2);
  const c = cam(34);
  const slam = at('secret', 8, 7);
  return { scene, camera: c, update(t) {
    const d = slam - 0.15;
    const y = t < d ? lerp(1.3, 0.83, easeIn(t / d)) : t < d + 0.15 ? 0.83 : lerp(0.83, 1.4, easeOut((t - d - 0.15) / 0.5));
    hand.position.set(0.02, y, -0.17); sheet.stamp.visible = t > d;
    sheet.stamp.scale.setScalar(t > d ? 1 + 0.25 * Math.exp(-(t - d) * 10) : 1);
    const k = smooth(t / (BEATS[7][1] - BEATS[7][0]));
    place(c, [lerp(0.15, 0.05, k), lerp(1.55, 1.3, k), lerp(0.55, 0.35, k)], [0, 0.78, -0.05]);
    if (t > d) addShake(c, t, 5 * Math.exp(-(t - d) * 6), 8);
    return { dof: { focus: c.position.distanceTo(V(0, 0.78, 0)), aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 8: ground crews painting all night ============
function s_allnight({ makeStage }) {
  const scene = nightField(makeStage, { lamps: [[-4, 0, 3], [3, 0, 3.5], [10, 0, -2], [-12, 0, -4]] });
  const planes = [[0, 0], [-9, -5], [9, -6], [-18, -10]].map(([x, z], i) => { const f = stripedFighter(10 + i); f.position.set(x, 1.25, z); f.rotation.x = -0.12; scene.add(f); return f; });
  const crew = [[-2.6, 1.6, 2.2, 1], [2.6, 1.6, -2.2, -1], [-11.5, -3.5, 2.2, 1], [6.4, -4.4, -2.2, -1]].map(([x, z, ry], i) => {
    const p = crewman([SKIN.light, SKIN.brown, SKIN.tan, SKIN.dark][i], [0x6a3a1a, 0x111111, 0x2a1a10, 0x111111][i]);
    p.root.position.set(x, 0, z); p.root.rotation.y = ry; scene.add(p.root); holdBrush(p); return p;
  });
  const moon = scene.userData.moon;
  const c = cam(38);
  const cut = at('hand', 9, 8);
  return { scene, camera: c, update(t) {
    planes.forEach((f, i) => f.paint(st => clamp((t * 0.45 + i * 0.15) * 2.2 - st.i * 0.3)));
    crew.forEach((p, i) => { paintPose(p, t, t * (1.5 + i * 0.2) + i); p.setFace(live({ brow: 0.4, look: [0.2, -0.4] }, t, 4 + i, 0.6)); });
    moon.position.set(-40 + t * 18, 30 - t * 4, -60);   // time-lapse: the moon crosses the sky
    if (t < cut) {
      const k = smooth(t / cut);
      place(c, [lerp(-14, -6, k), lerp(7, 5, k), lerp(14, 10, k)], [-2, 0.8, -2]); c.fov = 42;
      return { exposure: 1.15 };
    }
    // close on hands and brush on the wing
    const kk = smooth(range(t, cut, BEATS[8][1] - BEATS[8][0]));
    place(c, [lerp(-1.0, -1.3, kk), 1.85, lerp(3.4, 3.1, kk)], [-2.3, 1.1, 1.1]); c.fov = 38;
    addShake(c, t, 1.3, 9);
    return { exposure: 1.15, dof: { focus: 1.2, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 9: some took off with the paint still wet ============
function s_wet({ makeStage }) {
  const scene = makeStage({ shadowSize: 20, sunDir: [-20, 14, -30], sun: 2.2 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x24406e); u.mid.value.set(0x8a7aa0); u.horizon.value.set(0xffb27a);
  scene.add(runway()); scene.fog = new THREE.Fog(0xe8b890, 150, 1500);
  const f = stripedFighter(20); scene.add(f);
  const drops = []; const dm = new THREE.MeshStandardMaterial({ color: 0xf3f1ea, roughness: 0.2 });
  for (let i = 0; i < 26; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), dm); d.scale.y = 2.2; f.add(d); drops.push([d, i]); }
  const c = bigCam(34);
  return { scene, camera: c, update(t) {
    const D = BEATS[9][1] - BEATS[9][0];
    const run = t * t * 9;
    f.position.set(0, 1.25 + Math.max(0, t - 1.2) ** 2 * 3, run); f.rotation.x = -0.12 - range(t, 1.0, 1.6) * 0.1; f.prop.spin(t * 2);
    drops.forEach(([d, i]) => {
      const st = f.stripes[i % 10]; const ph = ((t * 1.8 + i * 0.137) % 1);
      d.position.set(st.mesh.position.x + Math.sin(i) * 0.15, -0.4 - ph * 1.2, st.mesh.position.z - st.len + 0.1 - ph * (1 + run * 0.02));
      d.visible = ph < 0.9;
    });
    place(c, [11, 1.0 + Math.max(0, t - 1.2) * 1.8, run + 13 - t * 2], [0, f.position.y + 0.3, run - 1]); c.fov = 40;
    addShake(c, t, 2 + t, 10);
    return { exposure: 1.1 };
  } };
}

// ============ 10: this time the gunners could see who was a friend ============
function s_friend({ makeStage }) {
  const scene = seaStage(makeStage, false);
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x0f7cc4); u.mid.value.set(0x3fb0ea); u.horizon.value.set(0xbfeafb);
  scene.fog = new THREE.Fog(0xc6ecfb, 300, 3000);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(8, 0.2, 8), new THREE.MeshStandardMaterial({ color: 0x8a7a62, roughness: 0.9 })); deck.position.y = -0.1; scene.add(deck);
  const ship = warship(); ship.position.set(0, -3.25, -5); scene.add(ship);
  const gun = aaGun(); scene.add(gun);
  const sl = sailor(SKIN.light, 0xc8a060); sl.root.position.set(-0.85, 0, -0.4); sl.root.rotation.y = 0.3; scene.add(sl.root);
  const F = [0, 1, 2].map(i => { const f = stripedFighter(30 + i); scene.add(f); return f; });
  const c = cam(32);
  const fr = at('friend', 11, 10);
  return { scene, camera: c, update(t) {
    scene.userData.sea.tex.offset.y = t * 0.01;
    F.forEach((f, i) => { f.position.set(-45 + t * 32 + i * 9, 38 + i * 3, 30 - i * 8); f.lookAt(f.position.clone().add(V(1, 0, 0))); f.prop.spin(t); });
    const relaxK = range(t, fr - 0.4, fr + 0.3);
    gun.aim(0.6, 0.7 - relaxK * 0.6);
    relax(sl, t, { neck: [-0.3 + relaxK * 0.15, 0.3, 0], head: [-0.15, 0, 0], rSh: [lerp(-2.6, -2.9, relaxK), 0, -0.2 - relaxK * 0.5], rEl: [lerp(-1.4, -0.2, relaxK), 0, 0] });   // hand from shading eyes to a wave
    sl.setHand('r', 'open');
    sl.setFace(live({ smile: relaxK * 0.9, brow: 0.3 + relaxK * 0.4, worry: (1 - relaxK) * 0.6, look: [0.3, 0.7 - relaxK * 0.3] }, t, 5, 0.6));
    const hp = sl.headPos();
    if (t < 1.0) { place(c, [hp.x - 1.2, hp.y + 0.2, hp.z + 0.8], [F[1].position.x, F[1].position.y, F[1].position.z]); c.fov = 50; return {}; }
    place(c, [hp.x + 0.45, hp.y - 0.12, hp.z + 1.25], [hp.x, hp.y - 0.08, hp.z]); c.fov = 32;
    return { dof: { focus: 1.0, aperture: 0.002, maxblur: 0.01 } };
  } };
}

// ============ 11: one month later: paint them off ============
function s_off({ makeStage }) {
  const scene = makeStage({ shadowSize: 5, sunDir: [-6, 10, 6] });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.add(runway());
  const f = stripedFighter(40); f.position.set(0, 1.25, 0); f.rotation.x = -0.12; scene.add(f);
  // olive paint covering the top of the left wing stripes
  const cover = new THREE.Mesh(new THREE.BoxGeometry(2.15, 0.02, 1), new THREE.MeshStandardMaterial({ color: 0x4f5a2e, roughness: 0.7 })); cover.geometry.translate(0, 0, -0.5); f.add(cover);
  const p = crewman(SKIN.tan, 0x2a1a10); p.root.position.set(-2.6, 0, 2.0); p.root.rotation.y = 2.4; scene.add(p.root);
  const b = holdBrush(p); b.tip.material = b.tip.material.clone(); b.tip.material.color.set(0x4f5a2e);
  const c = cam(36);
  const off = at('paint', 12, 11);
  return { scene, camera: c, update(t) {
    const k = range(t, off - 0.6, BEATS[11][1] - BEATS[11][0]);
    cover.position.set(-2.3, -0.085, 1.35); cover.scale.z = Math.max(0.01, k * 1.7);
    paintPose(p, t, t * 1.7);
    p.setFace(live({ brow: -0.2, smile: -0.2, look: [0.2, -0.4] }, t, 6, 0.6));
    const ks = smooth(t / (BEATS[11][1] - BEATS[11][0]));
    place(c, [lerp(-1.0, -1.4, ks), lerp(2.6, 2.3, ks), lerp(3.6, 3.2, ks)], [-2.3, 1.1, 0.8]); c.fov = 40;
    return {};
  } };
}

// ============ 12: the marking that saved them was the opposite of camouflage ============
function s_end({ makeStage }) {
  const scene = skyStage(makeStage, { sunset: true });
  const F = [0, 1, 2, 3].map(i => { const f = stripedFighter(50 + i); f.position.set((i - 1.5) * 9, (i % 2) * 2, -i * 6); scene.add(f); return f; });
  const fly = flyClouds(scene, { seed: 61, tint: 0xffd2b0 });
  const c = bigCam(34);
  return { scene, camera: c, update(t) {
    F.forEach((f, i) => { f.prop.spin(t + i); f.position.y = (i % 2) * 2 + Math.sin(t + i) * 0.3; f.rotation.z = Math.sin(t * 0.7 + i) * 0.05; });
    fly(t, 60);
    const D = BEATS[12][1] - BEATS[12][0], k = easeInOut(range(t, 0.3, D));
    place(c, [lerp(-6, -40, k), lerp(1.5, 14, k), lerp(9, 60, k)], [0, 0, -6]); c.fov = lerp(34, 40, k);
    addShake(c, t, 0.8, 11);
    return { exposure: 1.05, bloom: 0.6 };
  } };
}

const FN = [s_hook, s_sicily, s_ships, s_down, s_swarm, s_which, s_stripes, s_secret, s_allnight, s_wet, s_friend, s_off, s_end];
export const INCUTS = { 0: [1.5], 2: [at('enemy', 3, 2)], 5: [at('friend', 6, 5)], 8: [at('hand', 9, 8)], 10: [1.0] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
