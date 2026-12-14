// Props for "How Do They Get the Fizz Inside a Soda Can?" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

const steelM = () => new THREE.MeshPhysicalMaterial({ color: 0xdfe4ea, metalness: 1, roughness: 0.22 });
function labelTex(col = '#e8243c') {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const c = cv.getContext('2d');
  c.fillStyle = col; c.fillRect(0, 0, 512, 256);
  c.fillStyle = 'rgba(255,255,255,0.9)'; c.beginPath(); c.moveTo(0, 170); c.bezierCurveTo(130, 120, 260, 220, 512, 150); c.lineTo(512, 175); c.bezierCurveTo(260, 245, 130, 145, 0, 195); c.fill();
  c.fillStyle = '#ffffff'; c.font = 'italic 900 92px sans-serif'; c.textAlign = 'center'; c.fillText('FIZZ', 128, 120); c.fillText('FIZZ', 384, 120);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// soda can, height ~0.122 * s (real can 12.2 cm). origin at the bottom centre
export function sodaCan(s = 1, col = '#e8243c') {
  const g = new THREE.Group();
  const R = 0.033 * s, H = 0.122 * s;
  const pts = [[0, 0], [R * 0.75, 0], [R * 0.92, H * 0.02], [R, H * 0.08], [R, H * 0.86], [R * 0.82, H * 0.96], [R * 0.8, H], [0.0001, H]].map(p => new THREE.Vector2(p[0], p[1]));
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), steelM()); g.add(body);
  const label = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.002, R * 1.002, H * 0.76, 64, 1, true), new THREE.MeshPhysicalMaterial({ map: labelTex(col), metalness: 0.6, roughness: 0.3, clearcoat: 1 }));
  label.position.y = H * 0.47; g.add(label);
  const lid = new THREE.Group(); lid.position.y = H; g.add(lid);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(R * 0.8, R * 0.05, 8, 48), steelM()); rim.rotation.x = Math.PI / 2; lid.add(rim);
  const tab = new THREE.Group(); tab.position.set(0, R * 0.03, 0); lid.add(tab);
  const tm = new THREE.Mesh(new THREE.BoxGeometry(R * 0.35, R * 0.03, R * 0.7), steelM()); tm.position.z = R * 0.2; tab.add(tm);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(R * 0.18, 24), new THREE.MeshBasicMaterial({ color: 0x0a0a0a })); hole.rotation.x = -Math.PI / 2; hole.position.set(0, 0.001, -R * 0.4); hole.visible = false; lid.add(hole);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.open = (k) => { tab.rotation.x = -k * 1.2; hole.visible = k > 0.5; };
  g.R = R; g.H = H; g.lid = lid; g.label = label; g.body = body;
  return g;
}
// clear glass-like can for x-ray: liquid + optional bubbles inside
export function xrayCan(s = 1) {
  const g = new THREE.Group(); const R = 0.033 * s, H = 0.122 * s;
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(R, R, H, 64, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xbfe8ff, transparent: true, opacity: 0.18, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }));
  shell.position.y = H / 2; g.add(shell);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.96, R * 0.96, H * 0.9, 48), new THREE.MeshPhysicalMaterial({ color: 0x5a1e08, transparent: true, opacity: 0.55, roughness: 0.05, emissive: 0x3a1004, emissiveIntensity: 0.4, depthWrite: false }));
  liq.position.y = H * 0.45; g.add(liq);
  for (const y of [0, H]) { const e = new THREE.Mesh(new THREE.TorusGeometry(R, R * 0.06, 10, 64), steelM()); e.rotation.x = Math.PI / 2; e.position.y = y; g.add(e); }
  const top = new THREE.Mesh(new THREE.CircleGeometry(R * 0.98, 48), new THREE.MeshPhysicalMaterial({ color: 0xdfe4ea, metalness: 1, roughness: 0.25, transparent: true, opacity: 0.6 })); top.rotation.x = -Math.PI / 2; top.position.y = H; g.add(top);
  g.R = R; g.H = H; g.liq = liq;
  return g;
}
// CO2 molecule (O=C=O): black carbon, two red oxygens
export function co2(r = 0.01) {
  const g = new THREE.Group();
  const C = new THREE.MeshPhysicalMaterial({ color: 0x333333, roughness: 0.3, clearcoat: 1 }), O = new THREE.MeshPhysicalMaterial({ color: 0xff3b3b, roughness: 0.3, clearcoat: 1, emissive: 0x500000, emissiveIntensity: 0.4 });
  g.add(new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), C));
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(r * 0.9, 20, 14), O); o.position.x = s * r * 1.5; g.add(o); }
  return g;
}
// water molecule (H2O): red oxygen, two white hydrogens
export function h2o(r = 0.01) {
  const g = new THREE.Group();
  const O = new THREE.MeshPhysicalMaterial({ color: 0x2f8cff, roughness: 0.3, clearcoat: 1, emissive: 0x0a2050, emissiveIntensity: 0.3 }), Hm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.3 });
  g.add(new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), O));
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.SphereGeometry(r * 0.55, 16, 12), Hm); h.position.set(s * r * 0.8, r * 0.6, 0); g.add(h); }
  return g;
}
// round pressure gauge: set(k 0..1)
export function gauge(r = 0.12, label = 'PRESSURE') {
  const g = new THREE.Group();
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const c = cv.getContext('2d');
  c.fillStyle = '#ffffff'; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill();
  for (let i = 0; i <= 10; i++) { const a = Math.PI * 0.75 + i / 10 * Math.PI * 1.5; c.strokeStyle = i > 7 ? '#e8243c' : '#222'; c.lineWidth = i % 5 ? 4 : 8; c.beginPath(); c.moveTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); c.lineTo(128 + Math.cos(a) * 118, 128 + Math.sin(a) * 118); c.stroke(); }
  c.fillStyle = '#222'; c.font = '900 26px sans-serif'; c.textAlign = 'center'; c.fillText(label, 128, 200);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.CircleGeometry(r, 64), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4 })); g.add(face);
  const bez = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.08, 12, 64), steelM()); g.add(bez);
  const needle = new THREE.Mesh(new THREE.BoxGeometry(r * 0.06, r * 0.8, r * 0.02), new THREE.MeshStandardMaterial({ color: 0xe8243c })); needle.geometry.translate(0, r * 0.35, 0); needle.position.z = 0.004; g.add(needle);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.08, r * 0.08, 0.01, 20), steelM()); hub.rotation.x = Math.PI / 2; hub.position.z = 0.006; g.add(hub);
  g.set = (k) => { needle.rotation.z = Math.PI * 0.75 - k * Math.PI * 1.5 + Math.PI * 0.0; needle.rotation.z = (0.75 - k * 1.5) * Math.PI - Math.PI / 2 + Math.PI; };
  g.set(0);
  return g;
}
// car tyre
export function tyre(r = 0.32) {
  const g = new THREE.Group();
  const rub = new THREE.Mesh(new THREE.TorusGeometry(r * 0.78, r * 0.24, 24, 64), new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.85 })); g.add(rub);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.56, r * 0.56, r * 0.3, 48), steelM()); hub.rotation.x = Math.PI / 2; g.add(hub);
  for (let i = 0; i < 5; i++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(r * 0.1, r * 0.5, r * 0.06), new THREE.MeshStandardMaterial({ color: 0x8a9099, metalness: 0.8, roughness: 0.3 })); sp.rotation.z = i / 5 * Math.PI * 2; sp.position.z = r * 0.16; g.add(sp); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
// big steel tank with frost
export function tank(h = 1.4, r = 0.45) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 64), steelM()); body.position.y = h / 2; g.add(body);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(r, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), steelM()); dome.position.y = h; g.add(dome);
  const frost = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.004, r * 1.004, h * 0.6, 64, 1, true), new THREE.MeshStandardMaterial({ color: 0xe8f8ff, transparent: true, opacity: 0.55, roughness: 0.9 })); frost.position.y = h * 0.32; g.add(frost);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
// white foam blob cluster: set(k) grows
export function foam(n = 40, r = 0.03, seed = 2) {
  const g = new THREE.Group(); const R = rng(seed);
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xfff6e8, roughness: 0.6, sheen: 1, sheenColor: new THREE.Color(0xffffff) });
  const B = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(r * (0.4 + R() * 0.6), 16, 12), mat); g.add(m); B.push([m, (R() - 0.5) * r * 2.5, R() * r * 3, (R() - 0.5) * r * 2.5, R()]); }
  g.set = (k) => B.forEach(([m, x, y, z, d]) => { const kk = Math.max(0, Math.min(1, k * 1.6 - d * 0.6)); m.visible = kk > 0.02; m.position.set(x * kk, y * kk, z * kk); m.scale.setScalar(Math.max(0.01, kk)); });
  g.set(0);
  return g;
}
