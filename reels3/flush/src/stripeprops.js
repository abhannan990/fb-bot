// Props for the invasion-stripes reel: striped fighter, transport, warship with AA gun, sea, night sky, brush, secret order.
import * as THREE from 'three';
import { rng } from './textures.js';
import { fighter, bomber, OLIVE } from './ballprops.js';
import { glow } from './gumprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const WHITE = () => std(0xf3f1ea, { roughness: 0.5 }), BLACK = () => std(0x141414, { roughness: 0.5 });
const lerp = (a, b, t) => a + (b - a) * t;

// fighter (olive) with 5 wing stripes per side + 5 fuselage bands. paint(k 0..1 per stripe index) grows each stripe from the leading edge.
export function stripedFighter(seed = 1, { olive = true } = {}) {
  const f = fighter(seed);
  if (olive) f.traverse(o => { if (o.isMesh && o.material.color && o.material.color.getHex() === 0x6c7682) { o.material = o.material.clone(); o.material.color.set(0x4f5a2e); o.material.metalness = 0.1; o.material.roughness = 0.7; } });
  const stripes = [];   // {mesh, i, z0, len}
  const W = 0.42;
  for (const s of [1, -1]) {
    for (let i = 0; i < 5; i++) {
      const x = s * (1.25 + i * W + W / 2), u = Math.abs(x) / 5.2;
      const zl = lerp(1.4, 0.6, u) + 0.03, zt = lerp(-0.5, -0.2, u) - 0.03, len = zl - zt;
      const g = new THREE.BoxGeometry(W, 0.3, 1); g.translate(0, 0, -0.5);
      const m = new THREE.Mesh(g, i % 2 ? BLACK() : WHITE()); m.position.set(x, -0.25, zl); m.castShadow = true; f.add(m);
      stripes.push({ mesh: m, i, len, wing: true });
    }
  }
  for (let i = 0; i < 5; i++) {
    const z0 = -1.9 - i * 0.36, z1 = z0 - 0.36;
    const r = z => z > -1 ? 0.55 : lerp(0.28, 0.55, (z + 4.2) / 3.2);
    const g = new THREE.CylinderGeometry(r(z0) + 0.025, r(z1) + 0.025, 0.36, 32, 1, true); g.rotateX(Math.PI / 2); g.translate(0, 0, -0.18);
    const m = new THREE.Mesh(g, i % 2 ? BLACK() : WHITE()); m.material.side = THREE.DoubleSide; m.position.set(0, 0, z0); f.add(m);
    stripes.push({ mesh: m, i, len: 1, wing: false });
  }
  f.stripes = stripes;
  f.paint = (k) => stripes.forEach(st => {
    const v = typeof k === 'function' ? k(st) : k;
    st.mesh.visible = v > 0.01;
    if (st.wing) st.mesh.scale.z = Math.max(0.01, v) * st.len; else st.mesh.scale.set(1, 1, Math.max(0.01, v));
  });
  f.paint(1);
  return f;
}

export function transport(paint = OLIVE) {
  const t = bomber({ turret: false, engines: [-4.5, 4.5], paint });
  t.scale.setScalar(0.72); return t;
}

// ---------- sea + warship ----------
export function sea(size = 3000, night = true) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.fillStyle = night ? '#0b2236' : '#1f6f9a'; x.fillRect(0, 0, 512, 512);
  const r = rng(9);
  for (let i = 0; i < 1600; i++) { x.strokeStyle = `rgba(255,255,255,${0.04 + r() * 0.12})`; x.lineWidth = 1 + r() * 2; const px = r() * 512, py = r() * 512, l = 6 + r() * 22; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + l / 2, py - 3, px + l, py); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(60, 60); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ map: t, roughness: 0.25, metalness: 0.3 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true; m.tex = t; return m;
}
export function warship() {
  const g = new THREE.Group(); const grey = std(0x6e7a86, { roughness: 0.55, metalness: 0.3 }), dark = std(0x3a434c, { roughness: 0.6 });
  const sh = new THREE.Shape(); sh.moveTo(0, 30); sh.quadraticCurveTo(4.2, 18, 4.2, 0); sh.lineTo(4.0, -26); sh.lineTo(-4.0, -26); sh.lineTo(-4.2, 0); sh.quadraticCurveTo(-4.2, 18, 0, 30);
  const hg = new THREE.ExtrudeGeometry(sh, { depth: 5, bevelEnabled: true, bevelSize: 0.2, bevelThickness: 0.2, bevelSegments: 2 }); hg.rotateX(Math.PI / 2); hg.translate(0, 3.2, 0);
  const hull = new THREE.Mesh(hg, grey); g.add(hull);                     // deck at y=3.2, hull down to y=-1.8
  const deck = new THREE.Mesh(new THREE.ShapeGeometry(sh), std(0x8a7a62, { roughness: 0.9 })); deck.rotation.x = -Math.PI / 2; deck.position.y = 3.25; g.add(deck);
  const b1 = new THREE.Mesh(new THREE.BoxGeometry(5, 4, 8), grey); b1.position.set(0, 5.2, -4); g.add(b1);
  const b2 = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3, 5), grey); b2.position.set(0, 8.7, -4.5); g.add(b2);
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.3, 5, 20), dark); fun.position.set(0, 8.5, -11); g.add(fun);
  const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 9, 8), dark); mast.position.set(0, 12, -2); g.add(mast);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// twin anti-aircraft gun on a round mount; aim(yaw, pitch); muzzles for tracers
export function aaGun() {
  const base = new THREE.Group(); const m = std(0x59636d, { metalness: 0.5, roughness: 0.45 }), d = std(0x22272c, { metalness: 0.6, roughness: 0.4 });
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.1, 0.5, 32), m); ring.position.y = 0.25; base.add(ring);
  const yaw = new THREE.Group(); yaw.position.y = 0.5; base.add(yaw);
  const shield = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 1.1, 32, 1, true, -1.1, 2.2), m); shield.material.side = THREE.DoubleSide; shield.position.y = 0.55; yaw.add(shield);
  const pitch = new THREE.Group(); pitch.position.y = 0.95; yaw.add(pitch);
  const mz = [];
  for (const x of [-0.18, 0.18]) {
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.25, 0.9), d); body.position.set(x, 0, 0.2); pitch.add(body);
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 2.2, 12), d); bar.rotation.x = Math.PI / 2; bar.position.set(x, 0, 1.7); pitch.add(bar);
    const muz = new THREE.Group(); muz.position.set(x, 0, 2.85); pitch.add(muz); mz.push(muz);
  }
  base.traverse(o => { if (o.isMesh) o.castShadow = true; });
  base.aim = (y, p) => { yaw.rotation.y = y; pitch.rotation.x = -p; };
  base.muzzles = mz; base.yaw = yaw; base.pitch = pitch;
  return base;
}

// ---------- night sky ----------
export function nightSky(scene, { stars = true } = {}) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x030814); u.mid.value.set(0x0a1a36); u.horizon.value.set(0x1d3a5e); u.floorC.value.set(0x0a1626);
  scene.children.forEach(o => { if (o.isHemisphereLight) { o.color.set(0x6f8fc0); o.groundColor.set(0x101828); o.intensity = 0.35; } if (o.isDirectionalLight) { o.color.set(0x9fb8ff); o.intensity *= 0.35; } });
  scene.fog = new THREE.Fog(0x0d1d33, 80, 1400);
  if (stars) {
    const r = rng(3), n = 900, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, e = 0.08 + r() * 1.4; pos.set([Math.cos(a) * Math.cos(e) * 70, Math.sin(e) * 70, Math.sin(a) * Math.cos(e) * 70], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const st = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.5, sizeAttenuation: false, fog: false, toneMapped: false }));
    st.frustumCulled = false; st.renderOrder = -9; scene.add(st); scene.userData.stars = st;
  }
  const moon = glow(0xdfe8ff, 9); moon.material.fog = false; scene.add(moon); scene.userData.moon = moon;
  return scene;
}
// airfield work lamp: pole + warm light + glow
export function workLamp(intensity = 6) {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 2.6, 8), std(0x333333)); pole.position.y = 1.3; g.add(pole);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.25, 16, 1, true), std(0x2a2a2a, { side: THREE.DoubleSide })); head.position.y = 2.65; head.rotation.x = Math.PI; g.add(head);
  const L = new THREE.PointLight(0xffd59a, intensity, 14, 1.6); L.position.y = 2.5; L.castShadow = false; g.add(L);
  const gl = glow(0xffc070, 1.2); gl.position.y = 2.55; g.add(gl);
  return g;
}
export function brush(wide = true) {
  const g = new THREE.Group();
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.55, 10), std(0x9a6a3a, { roughness: 0.7 })); handle.position.y = -0.2; g.add(handle);
  const ferr = new THREE.Mesh(new THREE.BoxGeometry(wide ? 0.16 : 0.08, 0.05, 0.04), std(0xb8b8b8, { metalness: 0.9, roughness: 0.3 })); ferr.position.y = -0.48; g.add(ferr);
  const bri = new THREE.Mesh(new THREE.BoxGeometry(wide ? 0.15 : 0.075, 0.09, 0.035), std(0xf3f1ea, { roughness: 0.9 })); bri.position.y = -0.55; g.add(bri); g.tip = bri;
  return g;
}
export function paintCan(col = 0xf3f1ea) {
  const g = new THREE.Group();
  const can = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.24, 24, 1, true), std(0x8a8f96, { metalness: 0.8, roughness: 0.35, side: THREE.DoubleSide })); can.position.y = 0.12; g.add(can);
  const p = new THREE.Mesh(new THREE.CircleGeometry(0.125, 24), std(col, { roughness: 0.3 })); p.rotation.x = -Math.PI / 2; p.position.y = 0.2; g.add(p);
  return g;
}
// secret order sheet (canvas texture)
export function orderSheet() {
  const c = document.createElement('canvas'); c.width = 600; c.height = 820; const x = c.getContext('2d');
  x.fillStyle = '#efe6cf'; x.fillRect(0, 0, 600, 820);
  x.fillStyle = '#2a2a2a'; x.font = 'bold 34px monospace'; x.fillText('OPERATION OVERLORD', 70, 90);
  x.font = '24px monospace'; x.fillText('AIRCRAFT RECOGNITION MARKINGS', 70, 140);
  x.fillText('5 BANDS: WHITE BLACK WHITE', 70, 210); x.fillText('BLACK WHITE. WINGS + FUSELAGE.', 70, 245);
  for (let i = 0; i < 5; i++) { x.fillStyle = i % 2 ? '#111' : '#fff'; x.fillRect(90 + i * 80, 300, 80, 180); }
  x.strokeStyle = '#111'; x.lineWidth = 3; x.strokeRect(90, 300, 400, 180);
  x.fillStyle = '#2a2a2a'; x.font = '22px monospace'; for (let i = 0; i < 6; i++) x.fillRect(70, 540 + i * 34, 300 + (i * 53) % 160, 8);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.575), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }));
  // red SECRET stamp as its own mesh so it can slam in
  const s = document.createElement('canvas'); s.width = 512; s.height = 160; const y = s.getContext('2d');
  y.strokeStyle = '#d01818'; y.lineWidth = 12; y.strokeRect(10, 10, 492, 140); y.fillStyle = '#d01818'; y.font = 'bold 110px sans-serif'; y.textAlign = 'center'; y.fillText('SECRET', 256, 120);
  const st = new THREE.CanvasTexture(s); st.colorSpace = THREE.SRGBColorSpace;
  const stamp = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.106), new THREE.MeshBasicMaterial({ map: st, transparent: true, depthWrite: false }));
  stamp.position.set(0.02, 0.17, 0.002); stamp.rotation.z = 0.15; sheet.add(stamp); sheet.stamp = stamp;
  return sheet;
}
// sailor / ground-crew outfits for person.js
export const SAILOR = { kind: 'man', shirt: 0x26375a, trim: 0xffffff, pants: 0x1c2740, shoes: 0x111111, sleeves: 'long' };
export const CREWMAN = { kind: 'man', shirt: 0x8b7a52, trim: 0x8b7a52, pants: 0x55603a, shoes: 0x2a1a10, sleeves: 'long' };
export function steelHelmet(p, col = 0x5d6670) {
  const h = new THREE.Mesh(new THREE.SphereGeometry(0.155, 28, 14, 0, Math.PI * 2, 0, 1.5), std(col, { roughness: 0.5, metalness: 0.3, side: THREE.DoubleSide }));
  h.position.set(0, 0.095, -0.015); h.scale.set(1.05, 0.95, 1.1);
  const brim = new THREE.Mesh(new THREE.TorusGeometry(0.157, 0.014, 6, 36), h.material); brim.rotation.x = Math.PI / 2; brim.position.y = 0.012; brim.scale.set(1.04, 1.06, 1); h.add(brim);
  h.castShadow = true; p.head.head.add(h); return h;
}
export function fieldCap(p, col = 0x55603a) {
  const c = new THREE.Mesh(new THREE.SphereGeometry(0.165, 28, 12, 0, Math.PI * 2, 0, 1.3), std(col, { roughness: 0.8 }));
  c.position.set(0, 0.075, -0.01); c.scale.set(1.05, 0.75, 1.1);
  const peak = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.012, 24, 1, false, -1.2, 2.4), c.material); peak.position.set(0, 0.0, 0.11); peak.scale.set(1, 1, 0.9); c.add(peak);
  p.head.head.add(c); return c;
}
