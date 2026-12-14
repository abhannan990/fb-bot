// Props for "How Do They Get a Toy Inside a Chocolate Egg?" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const chocMat = (c = 0x4a2412) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.15, sheen: 0.3, sheenColor: new THREE.Color(0x8a4a20) });
export const innerMat = () => new THREE.MeshPhysicalMaterial({ color: 0x6b3a1c, roughness: 0.6, side: THREE.BackSide });
const EGG = (y) => (y > 0 ? 1.32 : 1.0);   // pointier top

// egg profile (radius r at the equator), as a lathe: half 'top' | 'bot' | 'full'
function eggGeo(r, part = 'full', seg = 64) {
  const pts = [];
  const a0 = part === 'top' ? 0 : -Math.PI / 2, a1 = part === 'bot' ? 0 : Math.PI / 2;
  for (let i = 0; i <= 40; i++) {
    const a = a0 + (a1 - a0) * i / 40, y = Math.sin(a) * r, x = Math.cos(a) * r * (1 - 0.08 * Math.max(0, Math.sin(a)));
    pts.push(new THREE.Vector2(Math.max(1e-4, x), y * EGG(y)));
  }
  return new THREE.LatheGeometry(pts, seg);
}
export function egg(r = 0.1, mat = chocMat()) {
  const m = new THREE.Mesh(eggGeo(r, 'full'), mat); m.castShadow = m.receiveShadow = true; return m;
}
// open half shell with a visible rim + inner wall. part 'top'|'bot'
export function eggHalf(r = 0.1, part = 'bot', mat = chocMat()) {
  const g = new THREE.Group();
  const outer = new THREE.Mesh(eggGeo(r, part), mat); outer.castShadow = outer.receiveShadow = true; g.add(outer);
  const inner = new THREE.Mesh(eggGeo(r * 0.9, part), innerMat()); g.add(inner);
  const rim = new THREE.Mesh(new THREE.RingGeometry(r * 0.9, r, 64), new THREE.MeshPhysicalMaterial({ color: 0x5c2e14, roughness: 0.45, side: THREE.DoubleSide }));
  rim.rotation.x = -Math.PI / 2; g.add(rim);
  g.userData = { outer, inner, rim };
  return g;
}
// yellow toy capsule (two halves) with a tiny toy inside. open(k) separates the halves
export function capsule(r = 0.035) {
  const g = new THREE.Group();
  const y = new THREE.MeshPhysicalMaterial({ color: 0xffc81e, roughness: 0.25, clearcoat: 1 });
  const top = new THREE.Mesh(new THREE.CapsuleGeometry(r, r * 0.6, 12, 32), y); top.scale.y = 1;
  const clipT = new THREE.Group(), clipB = new THREE.Group();
  const t = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), y); t.scale.y = 1.25;
  const tc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.35, 32, 1, true), y); tc.position.y = -r * 0.17;
  clipT.add(t, tc);
  const b = new THREE.Mesh(new THREE.SphereGeometry(r * 0.97, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), y); b.scale.y = 1.25;
  const bc = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.97, r * 0.97, r * 0.35, 32, 1, true), y); bc.position.y = r * 0.17;
  clipB.add(b, bc); clipT.position.y = r * 0.35; clipB.position.y = -r * 0.0;
  for (const m of [t, tc, b, bc]) { m.castShadow = true; m.material.side = THREE.DoubleSide; }
  g.add(clipT, clipB); void top;
  const toy = toyRobot(r * 0.75); toy.visible = false; g.add(toy);
  g.open = (k) => { clipT.position.y = r * 0.35 + k * r * 2.2; clipT.rotation.z = k * 0.9; clipT.position.x = k * r * 1.2; toy.visible = k > 0.05; toy.position.y = k * r * 0.6; };
  g.toy = toy; g.open(0);
  return g;
}
// tiny toy robot
export function toyRobot(h = 0.03) {
  const g = new THREE.Group();
  const blue = new THREE.MeshPhysicalMaterial({ color: 0x2f8cff, roughness: 0.3, clearcoat: 0.8 }), red = new THREE.MeshPhysicalMaterial({ color: 0xff3b3b, roughness: 0.3 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(h * 0.7, h * 0.7, h * 0.5), blue); body.position.y = h * 0.1; g.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(h * 0.55, h * 0.45, h * 0.45), blue); head.position.y = h * 0.7; g.add(head);
  const eye = new THREE.MeshBasicMaterial({ color: 0xffffff });
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(h * 0.08, 10, 8), eye); e.position.set(s * h * 0.13, h * 0.72, h * 0.23); g.add(e); }
  const ant = new THREE.Mesh(new THREE.SphereGeometry(h * 0.08, 10, 8), red); ant.position.y = h * 1.05; g.add(ant);
  return g;
}
// plastic mould tray with n egg-half cavities along x (spacing s)
export function mouldTray(n = 4, r = 0.1, s = 0.28) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x3fa9f5, roughness: 0.5 });
  for (const z of [-1, 1]) { const bar = new THREE.Mesh(new THREE.BoxGeometry(n * s + 0.06, 0.02, 0.03), mat); bar.position.set(0, 0.03, z * (r + 0.03)); g.add(bar); }
  for (const x of [-1, 1]) { const bar = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.02, 2 * r + 0.09), mat); bar.position.set(x * (n * s / 2 + 0.015), 0.03, 0); g.add(bar); }
  const legs = new THREE.Mesh(new THREE.BoxGeometry(n * s, 0.09, 0.03), mat); legs.position.set(0, -0.02, 0); g.add(legs);
  const cups = [];
  for (let i = 0; i < n; i++) {
    const c = new THREE.Mesh(eggGeo(r * 1.04, 'bot'), new THREE.MeshPhysicalMaterial({ color: 0x8fd0ff, roughness: 0.5, side: THREE.DoubleSide }));
    c.position.set((i - (n - 1) / 2) * s, 0.03, 0); g.add(c); cups.push(c.position.clone());
  }
  g.cups = cups;
  return g;
}
// liquid chocolate stream from a nozzle: set(len)
export function stream(r = 0.012) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.3, 1, 16), chocMat(0x5a2a10));
  m.set = (top, len) => { m.scale.y = Math.max(0.001, len); m.position.set(top.x, top.y - len / 2, top.z); m.visible = len > 0.002; };
  return m;
}
// glowing hot plate
export function hotPlate(w = 1.2, d = 0.4) {
  const g = new THREE.Group();
  const steel = new THREE.MeshPhysicalMaterial({ color: 0x9aa3ad, metalness: 1, roughness: 0.3 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.12, d + 0.1), steel); base.position.y = -0.06; base.receiveShadow = true; g.add(base);
  const hot = new THREE.MeshStandardMaterial({ color: 0xff5a1a, emissive: 0xff3a00, emissiveIntensity: 1.6, roughness: 0.4 });
  const top = new THREE.Mesh(new THREE.BoxGeometry(w, 0.01, d), hot); top.position.y = 0.005; g.add(top);
  const coil = new THREE.MeshStandardMaterial({ color: 0xffb060, emissive: 0xffa040, emissiveIntensity: 2.2 });
  for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(w * 0.95, 0.012, 0.012), coil); c.position.set(0, 0.011, (i - 2) * d / 5); g.add(c); }
  g.heat = (k) => { hot.emissiveIntensity = 0.35 + 0.6 * k; coil.emissiveIntensity = 0.6 + 0.8 * k; };
  return g;
}
// simple industrial robot arm: base, two links, gripper. pose(yaw, a1, a2, grip)
export function robotArm(scale = 1) {
  const g = new THREE.Group();
  const orange = new THREE.MeshPhysicalMaterial({ color: 0xff7a1a, roughness: 0.35, clearcoat: 0.6 }), dark = new THREE.MeshStandardMaterial({ color: 0x2b2f36, roughness: 0.5 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 0.1, 32), dark); base.position.y = 0.05; g.add(base);
  const yaw = new THREE.Group(); yaw.position.y = 0.1; g.add(yaw);
  const tur = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.1, 0.12, 32), orange); tur.position.y = 0.06; yaw.add(tur);
  const sh = new THREE.Group(); sh.position.y = 0.14; yaw.add(sh);
  const l1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.045, 0.4, 8, 20), orange); l1.position.y = 0.2; sh.add(l1);
  const el = new THREE.Group(); el.position.y = 0.42; sh.add(el);
  el.add(new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), dark));
  const l2 = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.32, 8, 20), orange); l2.position.y = 0.17; el.add(l2);
  const wr = new THREE.Group(); wr.position.y = 0.36; el.add(wr);
  wr.add(new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.05, 20), dark));
  const f1 = new THREE.Mesh(new THREE.BoxGeometry(0.015, 0.07, 0.03), dark), f2 = f1.clone(); f1.position.y = f2.position.y = 0.05; wr.add(f1, f2);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.scale.setScalar(scale);
  g.pose = (y, a1, a2, grip = 0) => { yaw.rotation.y = y; sh.rotation.z = a1; el.rotation.z = a2; wr.rotation.z = -(a1 + a2) + Math.PI; f1.position.x = 0.02 + grip * 0.02; f2.position.x = -0.02 - grip * 0.02; };
  g.tip = () => { g.updateMatrixWorld(true); return wr.localToWorld(new THREE.Vector3(0, 0.08, 0)); };
  return g;
}
// crinkled foil sheet that wraps an egg: wrap(k 0..1)
export function foil(r = 0.1) {
  const geo = eggGeo(r * 1.03, 'full', 96); const p = geo.attributes.position, R = rng(3);
  for (let i = 0; i < p.count; i++) { const k = 1 + (R() - 0.5) * 0.04; p.setXYZ(i, p.getX(i) * k, p.getY(i) * (1 + (R() - 0.5) * 0.02), p.getZ(i) * k); }
  geo.computeVertexNormals();
  const tex = (() => { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 256; const c = cv.getContext('2d');
    c.fillStyle = '#e8243c'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#ffffff'; for (let i = 0; i < 8; i++) { c.beginPath(); c.arc(32 + (i % 4) * 64, 64 + Math.floor(i / 4) * 128, 18, 0, 7); c.fill(); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: tex, metalness: 0.85, roughness: 0.28, clearcoat: 0.5 }));
  m.castShadow = true;
  // reveal from the bottom up with a clipping-like scale trick: wrap(k) scales the sheet from flat to closed
  m.wrap = (k) => { m.visible = k > 0.01; m.scale.set(1 + (1 - k) * 1.4, Math.max(0.02, k), 1 + (1 - k) * 1.4); m.position.y = -(1 - k) * r * 0.9; };
  return m;
}
// frost flakes for the cold tunnel
export function frost(n = 120, area = 2, seed = 4) {
  const R = rng(seed), mesh = new THREE.InstancedMesh(new THREE.OctahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color: 0xdff6ff, emissive: 0x9fdcff, emissiveIntensity: 0.6, transparent: true, opacity: 0.85 }), n);
  const D = []; for (let i = 0; i < n; i++) D.push([(R() - 0.5) * area, R() * 1.2, (R() - 0.5) * area * 0.5, 0.004 + R() * 0.008, R() * 6]);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3(), e = new THREE.Euler();
  mesh.update = (t) => { for (let i = 0; i < n; i++) { const [x, y, z, s, ph] = D[i]; P.set(x - t * 0.3, ((y - t * 0.25) % 1.2 + 1.2) % 1.2, z); e.set(t + ph, t * 2, 0); q.setFromEuler(e); S.setScalar(s); M.compose(P, q, S); mesh.setMatrixAt(i, M); } mesh.instanceMatrix.needsUpdate = true; };
  mesh.update(0); mesh.frustumCulled = false; return mesh;
}
