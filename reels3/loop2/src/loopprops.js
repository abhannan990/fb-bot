// Night crossroads kit for the loop-detector reel: road, signals, car, copper loop, field lines, cabinet, bicycle, bike symbol.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, glowTexture } from './textures.js';

export const LOOP = { x: 1.75, z: 1.7, s: 1.8 };      // our lane's loop: centre + side (m)
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- textures ----------
function asphaltTex(seed = 3) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = '#3a3c41'; g.fillRect(0, 0, 512, 512);
  const r = rng(seed);
  for (let i = 0; i < 26000; i++) { const v = 45 + r() * 55; g.fillStyle = `rgb(${v},${v},${v + 3})`; g.fillRect(r() * 512, r() * 512, 1 + r() * 2, 1 + r() * 2); }
  for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(10,10,12,${0.15 + r() * 0.2})`; g.lineWidth = 1 + r() * 2; g.beginPath(); let x = r() * 512, y = r() * 512; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); } g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function windowsTex(seed) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d'); const r = rng(seed);
  g.fillStyle = '#000'; g.fillRect(0, 0, 128, 256);
  for (let y = 8; y < 250; y += 22) for (let x = 8; x < 120; x += 20) {
    const on = r() < 0.13; g.fillStyle = on ? (r() < 0.5 ? '#ffcf7a' : '#ffe9b8') : '#090a0e'; if (on) { const bl = (r() * 9) | 0; g.fillRect(x, y + bl, 12, 14 - bl); } else if (r() < 0.5) g.fillRect(x, y, 12, 14);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export function bikeSymbolTex() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d');
  g.clearRect(0, 0, 512, 512); g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineWidth = 22; g.lineCap = 'round'; g.lineJoin = 'round';
  // bicycle (side view), facing up the road (drawn upright, plane is rotated)
  g.beginPath(); g.arc(150, 200, 78, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.arc(362, 200, 78, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.moveTo(150, 200); g.lineTo(230, 200); g.lineTo(320, 110); g.lineTo(205, 110); g.lineTo(150, 200); g.stroke();
  g.beginPath(); g.moveTo(230, 200); g.lineTo(190, 80); g.moveTo(160, 80); g.lineTo(225, 80); g.moveTo(320, 110); g.lineTo(362, 200); g.moveTo(320, 110); g.lineTo(312, 72); g.lineTo(345, 66); g.stroke();
  // the dots of the detector line underneath
  for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(150 + i * 106, 395, 26, 0, Math.PI * 2); g.fill(); }
  g.fillRect(150 - 14, 448, 212 + 28, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------- night set ----------
export function nightSet(scene, { lamps = true } = {}) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x05070f); u.mid.value.set(0x0c1428); u.horizon.value.set(0x24304e); u.floorC.value.set(0x0b0d14);
  scene.environmentIntensity = 0.25;
  scene.fog = new THREE.Fog(0x0d1426, 12, 48);
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.intensity = 0.35; h.color.set(0x7d95c8); h.groundColor.set(0x2a2018); });
  const key = scene.userData.key; key.intensity = 0.55; key.color.set(0x9db4ff); key.position.set(-6, 12, 6);
  const tex = asphaltTex(); tex.repeat.set(10, 10);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.82, metalness: 0.0, transparent: true, opacity: 1 }));
  road.rotation.x = -Math.PI / 2; road.receiveShadow = true; scene.add(road);
  const white = new THREE.MeshStandardMaterial({ color: 0xd8d8d2, roughness: 0.7, emissive: 0x111111 });
  const yel = new THREE.MeshStandardMaterial({ color: 0xe0b21e, roughness: 0.7, emissive: 0x1a1200 });
  const strip = (w, l, x, z, m = white, ry = 0) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, l), m); p.rotation.set(-Math.PI / 2, 0, ry); p.position.set(x, 0.004, z); p.receiveShadow = true; scene.add(p); return p; };
  const marks = new THREE.Group(); scene.add(marks);
  // our road runs along z (we drive toward -z), cross road along x between z=-2.5 and z=-12.5
  for (let z = 2; z < 40; z += 6) { strip(0.12, 3, -0.08, z + 1.5, yel); strip(0.12, 3, 0.08, z + 1.5, yel); }
  strip(3.5, 0.45, 1.75, 0.2);                                         // stop line
  for (let x = -3.2; x <= 3.2; x += 0.9) strip(0.5, 1.8, x, -1.4);      // crosswalk
  for (let x = -3.2; x <= 3.2; x += 0.9) strip(0.5, 1.8, x, -13.6);
  for (let z = -3.6; z >= -11.4; z -= 0.9) { strip(1.8, 0.5, 5.2, z); strip(1.8, 0.5, -5.2, z); }
  for (let x = 8; x < 40; x += 6) { strip(3, 0.12, x + 1.5, -7.5, white); strip(3, 0.12, -x - 1.5, -7.5, white); }
  // sidewalks (raised) on the four corners
  const kerbM = new THREE.MeshStandardMaterial({ color: 0x6d6f74, roughness: 0.9 });
  const walk = (x0, x1, z0, z1) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.15, z1 - z0), kerbM); b.position.set((x0 + x1) / 2, 0.075, (z0 + z1) / 2); b.receiveShadow = b.castShadow = true; scene.add(b); };
  walk(3.6, 30, -0.4, 40); walk(-30, -3.6, -0.4, 40); walk(3.6, 30, -40, -14.6); walk(-30, -3.6, -40, -14.6);
  // buildings with lit windows
  const r = rng(11);
  const bld = (x, z, w, d, h, seed) => {
    const wt = windowsTex(seed); wt.wrapS = wt.wrapT = THREE.RepeatWrapping; wt.repeat.set(Math.max(1, Math.round(w / 3)), Math.max(1, Math.round(h / 5)));
    const m = new THREE.MeshStandardMaterial({ color: 0x1a1d26, roughness: 0.9, emissiveMap: wt, emissive: 0xffffff, emissiveIntensity: 0.7 });
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, h / 2, z); scene.add(b);
  };
  for (let z = 4; z < 44; z += 9) { bld(11 + r() * 2, z, 8, 7, 6 + r() * 10, 3 + z); bld(-11 - r() * 2, z, 8, 7, 6 + r() * 10, 5 + z); }
  for (let x = 10; x < 44; x += 9) { bld(x, -22 - r() * 2, 7, 8, 7 + r() * 12, 9 + x); bld(-x, -22 - r() * 2, 7, 8, 7 + r() * 12, 13 + x); }
  bld(14, -19, 8, 6, 14, 41); bld(-14, -19, 8, 6, 11, 43);
  // sodium street lamps
  if (lamps) [[4.2, 6], [-4.2, -16], [4.2, -16], [-4.2, 14]].forEach(([x, z], i) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    const pm = new THREE.MeshStandardMaterial({ color: 0x3a3d44, metalness: 0.6, roughness: 0.5 });
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 7, 12), pm); p.position.y = 3.5; g.add(p);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), pm); arm.rotation.z = Math.PI / 2; arm.position.set(-Math.sign(x) * 0.8, 6.9, 0); g.add(arm);
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.12, 0.3), new THREE.MeshStandardMaterial({ color: 0xffd9a0, emissive: 0xffa64a, emissiveIntensity: 3 })); hd.position.set(-Math.sign(x) * 1.5, 6.85, 0); g.add(hd);
    const sl = new THREE.SpotLight(0xffb366, 110, 24, 0.95, 0.6, 1.3); sl.position.set(-Math.sign(x) * 1.5, 6.8, 0); sl.target.position.set(-Math.sign(x) * 2.5, 0, 0); g.add(sl, sl.target);
    if (i === 0) { sl.castShadow = true; sl.shadow.mapSize.set(1024, 1024); }
  });
  return { road, marks };
}

// ---------- traffic signal ----------
const LAMP = { r: 0xff2a1a, y: 0xffb000, g: 0x18ff8a };
export function signalHead() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.42, 1.2, 0.3, 4, 0.06), new THREE.MeshStandardMaterial({ color: 0x1b1d22, roughness: 0.55, metalness: 0.3 }));
  g.add(body);
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.62, 1.42, 0.03), new THREE.MeshStandardMaterial({ color: 0x111215, roughness: 0.8 })); back.position.z = -0.17; g.add(back);
  const lamps = {};
  ['r', 'y', 'g'].forEach((k, i) => {
    const y = 0.37 - i * 0.37;
    const m = new THREE.MeshStandardMaterial({ color: 0x111111, emissive: LAMP[k], emissiveIntensity: 0.06, roughness: 0.2 });
    const l = new THREE.Mesh(new THREE.CircleGeometry(0.12, 32), m); l.position.set(0, y, 0.152); g.add(l);
    const visor = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.2, 24, 1, true, -Math.PI / 2 - 0.9, Math.PI + 1.8), new THREE.MeshStandardMaterial({ color: 0x15161a, side: THREE.DoubleSide, roughness: 0.6 }));
    visor.rotation.x = Math.PI / 2; visor.position.set(0, y, 0.25); g.add(visor);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), color: LAMP[k], transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
    sp.scale.set(1.1, 1.1, 1); sp.position.set(0, y, 0.2); g.add(sp);
    const pl = new THREE.PointLight(LAMP[k], 0, 9, 1.6); pl.position.set(0, y, 0.5); g.add(pl);
    lamps[k] = { m, sp, pl };
  });
  g.userData.set = (state, k = 1) => {
    for (const s of ['r', 'y', 'g']) {
      const on = s === state ? k : 0;
      lamps[s].m.emissiveIntensity = 0.06 + on * 6; lamps[s].sp.material.opacity = on * 0.85; lamps[s].pl.intensity = on * 3;
    }
  };
  g.userData.set('r');
  return g;
}
export function signalPole(headsAt) {
  // pole on the far right corner with a mast arm over the lanes
  const g = new THREE.Group();
  const pm = new THREE.MeshStandardMaterial({ color: 0x5b6068, metalness: 0.7, roughness: 0.4 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 6.2, 16), pm); pole.position.set(4.4, 3.1, -14.2); g.add(pole);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.1, 6, 12), pm); arm.rotation.z = Math.PI / 2; arm.position.set(1.5, 5.9, -14.2); g.add(arm);
  const heads = headsAt.map(x => { const h = signalHead(); h.position.set(x, 5.15, -14.05); g.add(h); const hang = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.2, 8), pm); hang.position.set(x, 5.85, -14.2); g.add(hang); return h; });
  return { g, heads };
}

// ---------- car ----------
export function car(color = 0xd23a2a) {
  const g = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({ color, metalness: 0.5, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08 });
  const glass = new THREE.MeshPhysicalMaterial({ color: 0x0b1220, metalness: 0.2, roughness: 0.05, clearcoat: 1 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.7 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.62, 4.4, 6, 0.22), paint); body.position.y = 0.62; g.add(body);
  const cab = new THREE.Mesh(new RoundedBoxGeometry(1.56, 0.56, 2.2, 6, 0.24), paint); cab.position.set(0, 1.12, 0.25); g.add(cab);
  const win = new THREE.Mesh(new RoundedBoxGeometry(1.6, 0.42, 2.0, 4, 0.18), glass); win.position.set(0, 1.14, 0.25); g.add(win);
  const wheels = [];
  [[-0.82, -1.35], [0.82, -1.35], [-0.82, 1.4], [0.82, 1.4]].forEach(([x, z]) => {
    const w = new THREE.Group(); w.position.set(x, 0.34, z); g.add(w);
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 32), dark); tire.rotation.z = Math.PI / 2; w.add(tire);
    const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.26, 20), new THREE.MeshStandardMaterial({ color: 0xb8bcc4, metalness: 1, roughness: 0.25 })); rim.rotation.z = Math.PI / 2; w.add(rim);
    wheels.push(w);
  });
  const hl = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff2d0, emissiveIntensity: 4 });
  const tl = new THREE.MeshStandardMaterial({ color: 0x330000, emissive: 0xff1a10, emissiveIntensity: 3 });
  const heads = [];
  [-0.6, 0.6].forEach(x => {
    const h = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.14, 0.06, 2, 0.03), hl); h.position.set(x, 0.72, -2.2); g.add(h);
    const t = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.12, 0.06, 2, 0.03), tl); t.position.set(x, 0.74, 2.2); g.add(t);
    const s = new THREE.SpotLight(0xfff0d0, 40, 25, 0.45, 0.5, 1.2); s.position.set(x, 0.72, -2.25); s.target.position.set(x * 1.5, 0, -12); g.add(s, s.target); heads.push(s);
  });
  // steel underbody: engine block + frame rails, shown in x-ray
  const steel = new THREE.Group(); g.add(steel);
  const sm = new THREE.MeshStandardMaterial({ color: 0xb8c6d4, metalness: 0.7, roughness: 0.35, emissive: 0x3d7fb8, emissiveIntensity: 0.9 });
  const eng = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.55, 0.8, 3, 0.06), sm); eng.position.set(0, 0.62, -1.45); steel.add(eng);
  [-0.6, 0.6].forEach(x => { const rl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.12, 3.9), sm); rl.position.set(x, 0.34, 0); steel.add(rl); });
  const floor = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.04, 3.2), sm); floor.position.set(0, 0.3, 0.2); steel.add(floor);
  steel.visible = false;
  g.userData = { body, cab, win, wheels, steel, paint, glass };
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  g.userData.roll = (dist) => wheels.forEach(w => { w.rotation.x = -dist / 0.34; });
  g.userData.xray = (k) => {   // 0 = paint, 1 = see-through shell with steel inside
    steel.visible = k > 0.02;
    hl.emissiveIntensity = 4 - 3.6 * k; heads.forEach(s => { s.intensity = 40 * (1 - 0.9 * k); });
    for (const m of [paint, glass]) { m.transparent = k > 0; m.opacity = 1 - 0.85 * k; m.depthWrite = k < 0.5; }
  };
  return g;
}

// ---------- the loop in the road ----------
function squarePts(s, x, z, y, inset = 0) {
  const h = s / 2 - inset;
  return [V(x - h, y, z - h), V(x + h, y, z - h), V(x + h, y, z + h), V(x - h, y, z + h)];
}
export function sawCuts() {
  // tar-sealed saw cuts: a square + the lead to the kerb
  const g = new THREE.Group();
  const tar = new THREE.MeshPhysicalMaterial({ color: 0x070708, roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x000000 });
  const { x, z, s } = LOOP; const w = 0.05;
  const seg = (a, b) => { const L = a.distanceTo(b); const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.006, L + w), tar); m.position.copy(a).add(b).multiplyScalar(0.5); m.lookAt(b.x, m.position.y, b.z); g.add(m); };
  const p = squarePts(s, x, z, 0.004);
  for (let i = 0; i < 4; i++) seg(p[i], p[(i + 1) % 4]);
  seg(V(x + s / 2, 0.004, z), V(3.6, 0.004, z + 0.4));
  // diagonal corner cuts (real loops chamfer the corners so the wire doesn't kink)
  p.forEach((c, i) => { const n = p[(i + 1) % 4], pr = p[(i + 3) % 4]; const a = c.clone().lerp(n, 0.08), b = c.clone().lerp(pr, 0.08); seg(a, b); });
  g.userData.tar = tar;
  return g;
}
export function copperLoop(turns = 3) {
  const g = new THREE.Group();
  const cu = new THREE.MeshStandardMaterial({ color: 0xd9733f, metalness: 1, roughness: 0.3, emissive: 0xff7a2a, emissiveIntensity: 0.2 });
  const { x, z, s } = LOOP;
  const paths = [];
  for (let t = 0; t < turns; t++) {
    const p = squarePts(s, x, z, -0.05 - t * 0.022);
    const curve = new THREE.CurvePath();
    for (let i = 0; i < 4; i++) curve.add(new THREE.LineCurve3(p[i], p[(i + 1) % 4]));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 400, 0.012, 8, true), cu); g.add(tube);
    paths.push(curve);
  }
  const lead = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(V(x + s / 2, -0.06, z), V(3.6, -0.06, z + 0.4)), 20, 0.014, 8), cu); g.add(lead);
  // current pulses that run round the loop
  const pulses = [];
  const pm = new THREE.SpriteMaterial({ map: glowTexture(), color: 0xffc070, transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending });
  for (let i = 0; i < 18; i++) { const sp = new THREE.Sprite(pm); sp.scale.set(0.14, 0.14, 1); g.add(sp); pulses.push(sp); }
  pm.opacity = 0;
  g.userData = { cu, paths, pulses, pm,
    run(t, k, speed = 1) {
      pm.opacity = k;
      pulses.forEach((sp, i) => { const c = paths[i % paths.length]; const u = (((i / pulses.length) + t * 0.9 * speed * (Math.floor(t * 4) % 2 ? 1 : -1)) % 1 + 1) % 1; sp.position.copy(c.getPointAt(u)); sp.position.y += 0.01; });
      cu.emissiveIntensity = 0.2 + 1.6 * k;
    } };
  return g;
}
export function fieldLines() {
  // closed field loops wrapped round each side of the wire, rising above the road
  const g = new THREE.Group();
  const { x, z, s } = LOOP;
  const mat = new THREE.MeshBasicMaterial({ color: 0x4fb8ff, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
  const rings = [];
  const p = squarePts(s, x, z, 0);
  for (let i = 0; i < 4; i++) {
    const a = p[i], b = p[(i + 1) % 4]; const dir = b.clone().sub(a).normalize();
    for (const f of [0.25, 0.5, 0.75]) {
      const c = a.clone().lerp(b, f);
      for (const R of [0.28, 0.55, 0.85]) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.012 + R * 0.006, 6, 64, Math.PI), mat);
        // torus lies in XY; rotate so its plane is perpendicular to the wire and it arches upward
        ring.position.copy(c);
        ring.quaternion.setFromUnitVectors(V(0, 0, 1), dir);
        g.add(ring); rings.push({ ring, R });
      }
    }
  }
  g.userData = { mat, rings,
    set(t, k, squash = 0) {
      mat.opacity = 0.55 * k;
      mat.color.setHSL(0.57 - 0.45 * squash, 1, 0.6);
      rings.forEach(({ ring, R }, i) => { const w = 1 + 0.06 * Math.sin(t * 6 - R * 6 + i); ring.scale.set(w * (1 - 0.15 * squash), w * (1 - 0.55 * squash), 1); });
    } };
  return g;
}

// ---------- roadside detector cabinet + its screen ----------
export function screenCanvas(w = 512, h = 320) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const hist = [];
  const draw = (t, level, label, color) => {
    const g = c.getContext('2d');
    g.fillStyle = '#04110b'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(80,255,170,0.12)'; g.lineWidth = 1;
    for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    for (let y = 0; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    hist.push(level); while (hist.length > 90) hist.shift();
    g.strokeStyle = color || '#4dffa6'; g.lineWidth = 5; g.beginPath();
    hist.forEach((v, i) => { const X = w - (hist.length - 1 - i) * (w / 90); const Y = h * 0.78 - v * h * 0.55 + Math.sin(i * 1.7 + t * 30) * 2; i ? g.lineTo(X, Y) : g.moveTo(X, Y); });
    g.stroke();
    g.font = 'bold 40px sans-serif'; g.fillStyle = color || '#4dffa6'; g.textAlign = 'left';
    if (label) g.fillText(label, 22, 52);
    tex.needsUpdate = true;
  };
  return { tex, draw, canvas: c };
}
export function cabinet() {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color: 0x8c9399, metalness: 0.6, roughness: 0.45 });
  const box = new THREE.Mesh(new RoundedBoxGeometry(1.0, 1.5, 0.7, 4, 0.05), m); box.position.y = 0.9; g.add(box);
  const base = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.15, 0.85), new THREE.MeshStandardMaterial({ color: 0x777777, roughness: 0.9 })); base.position.y = 0.075; g.add(base);
  const inside = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.35, 0.02), new THREE.MeshStandardMaterial({ color: 0x1b1f24, roughness: 0.8 })); inside.position.set(0, 0.9, 0.351); g.add(inside);
  // rack of cards, one with the screen
  for (let i = 0; i < 5; i++) { const card = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.32, 0.05), new THREE.MeshStandardMaterial({ color: 0x2d6a3e, roughness: 0.6 })); card.position.set(-0.33 + i * 0.165, 0.55, 0.38); g.add(card); const led = new THREE.Mesh(new THREE.CircleGeometry(0.012, 12), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x30ff60 : 0xffb020 })); led.position.set(-0.33 + i * 0.165, 0.67, 0.406); g.add(led); }
  const scr = screenCanvas();
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.45), new THREE.MeshBasicMaterial({ map: scr.tex, toneMapped: false })); screen.position.set(0, 1.15, 0.37); g.add(screen);
  const door = new THREE.Group(); door.position.set(0.5, 0.9, 0.36); g.add(door);
  const dm = new THREE.Mesh(new RoundedBoxGeometry(1.0, 1.48, 0.04, 2, 0.015), m); dm.position.x = -0.5; door.add(dm);
  const glowL = new THREE.PointLight(0x4dffa6, 0, 3, 1.5); glowL.position.set(0, 1.15, 0.9); g.add(glowL);
  g.userData = { door, scr, glowL };
  return g;
}

// ---------- bicycle (no rider) ----------
export function bicycle(color = 0x22c7ff) {
  const g = new THREE.Group();
  const fm = new THREE.MeshStandardMaterial({ color, metalness: 0.6, roughness: 0.3 });
  const tm = new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.8 });
  const wheel = z => {
    const w = new THREE.Group(); w.position.set(0, 0.34, z); g.add(w);
    const t = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 10, 48), tm); t.rotation.y = Math.PI / 2; w.add(t);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.008, 6, 48), new THREE.MeshStandardMaterial({ color: 0xcfd3d8, metalness: 1, roughness: 0.3 })); rim.rotation.y = Math.PI / 2; w.add(rim);
    for (let i = 0; i < 12; i++) { const sp = new THREE.Mesh(new THREE.CylinderGeometry(0.0025, 0.0025, 0.6, 4), rim.material); sp.rotation.x = i * Math.PI / 12; w.add(sp); }
    return w;
  };
  const wb = wheel(0.52), wf = wheel(-0.52);
  const tube = (a, b, r = 0.02) => { const L = a.distanceTo(b); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 10), fm); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); g.add(m); };
  const BB = V(0, 0.32, 0.05), ST = V(0, 0.82, 0.2), HT = V(0, 0.8, -0.38), RA = V(0, 0.34, 0.52), FA = V(0, 0.34, -0.52);
  tube(BB, ST); tube(ST, HT); tube(BB, HT, 0.024); tube(BB, RA, 0.014); tube(ST, RA, 0.014); tube(HT, FA, 0.018);
  tube(HT, V(0, 0.98, -0.34), 0.016);
  tube(V(-0.24, 0.98, -0.34), V(0.24, 0.98, -0.34), 0.014);
  const seat = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.05, 0.26, 2, 0.02), tm); seat.position.set(0, 0.9, 0.22); g.add(seat);
  tube(ST, V(0, 0.88, 0.22), 0.012);
  // kickstand so it can stand on its own
  tube(BB, V(0.18, 0.0, 0.2), 0.01);
  g.rotation.z = 0.08;
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}

export function bikeSymbol() {
  const m = new THREE.MeshStandardMaterial({ map: bikeSymbolTex(), transparent: true, roughness: 0.6, emissive: 0x222222, emissiveMap: null, depthWrite: false });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), m);
  p.rotation.x = -Math.PI / 2;   // bike points along the road (-z)
  p.position.set(LOOP.x, 0.006, LOOP.z);
  p.material.opacity = 0;
  return p;
}

export function glowAt(color, size) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.set(size, size, 1); return s;
}
