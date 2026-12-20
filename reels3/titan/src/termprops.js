// Props for "Termites Ate His Life Savings": generic rupee-style note bundle (not a copy of a real design) that gets eaten
// through an alpha-threshold noise mask, old steel trunk, instanced termites, house sketch, cotton fibre macro, bank counter,
// US-style $20 (cashprops billTex) half eaten + 50% meter.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll, billTex } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 24) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

// blotchy noise mask: white = eaten first. alphaTest threshold sweeps 0 -> 1 to eat the note away (edges first + bite blobs)
const _mask = {};
export function biteMask(seed = 1) {
  if (_mask[seed]) return _mask[seed];
  const R = rng(seed);
  _mask[seed] = canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const x = R() * w, y = R() * h, r = 6 + R() * 26; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(0,0,0,0.95)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
    const e = g.createLinearGradient(0, 0, 0, h); e.addColorStop(0, 'rgba(255,255,255,0.35)'); e.addColorStop(0.5, 'rgba(255,255,255,0)'); e.addColorStop(1, 'rgba(255,255,255,0.35)'); g.fillStyle = e; g.fillRect(0, 0, w, h);
  }, false);
  return _mask[seed];
}
const _rt = {};
export function rupeeTex(v = 500) {
  if (_rt[v]) return _rt[v];
  const col = { 500: '#8a8a7a', 200: '#d8a040', 100: '#8a7ab8', 20: '#a8c070', 10: '#a0704a' }[v] || '#8a8a7a';
  _rt[v] = canvasTex(1024, 470, (g, w, h) => {
    g.fillStyle = '#e8e2d0'; g.fillRect(0, 0, w, h); g.fillStyle = col; g.globalAlpha = 0.55; g.fillRect(0, 0, w, h); g.globalAlpha = 1;
    g.strokeStyle = 'rgba(40,30,30,0.35)'; g.lineWidth = 1.2; for (let i = 0; i < 50; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.021 + i * 0.5) * h * 0.44 * Math.cos(i * 0.12)); g.stroke(); }
    g.fillStyle = '#2a2020'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 120px serif'; g.fillText(String(v), 150, 120); g.fillText(String(v), w - 150, h - 110);
    g.font = '700 40px serif'; g.fillText('RUPEES', w - 170, 110);
    g.beginPath(); g.ellipse(w * 0.62, h / 2, 95, 120, 0, 0, 7); g.lineWidth = 6; g.strokeStyle = '#2a2020'; g.stroke(); g.beginPath(); g.ellipse(w * 0.62, h / 2 - 30, 36, 46, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(w * 0.62 - 80, h / 2 + 100); g.quadraticCurveTo(w * 0.62, h / 2 - 10, w * 0.62 + 80, h / 2 + 100); g.fill();
  });
  return _rt[v];
}
export const RN_W = 0.15, RN_H = 0.066;
// an eatable note: m.eat(k) 0..1
export function eatNote(map, seed = 1, w = RN_W, h = RN_H) {
  const mat = new THREE.MeshStandardMaterial({ map, alphaMap: biteMask(seed), alphaTest: 0.001, roughness: 0.85, side: THREE.DoubleSide });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 8, 2), mat); m.castShadow = m.receiveShadow = true;
  m.eat = k => { mat.alphaTest = 0.001 + k * 0.9; }; return m;
}
export function bundle(seed = 1, n = 12, v = 500) {   // loose stack of notes (each eats with its own mask)
  const g = new THREE.Group(), R = rng(seed + 9), N = [];
  for (let i = 0; i < n; i++) { const m = eatNote(rupeeTex([500, 200, 100, 500][i % 4]), seed + i); m.rotation.set(-Math.PI / 2, 0, (R() - 0.5) * 0.25); m.position.set((R() - 0.5) * 0.02, 0.002 + i * 0.0016, (R() - 0.5) * 0.015); g.add(m); N.push(m); }
  g.eat = k => N.forEach((m, i) => m.eat(Math.min(1, Math.max(0, k * 1.3 - (n - 1 - i) * 0.02)))); return g;
}
export function trunk() {
  const g = new THREE.Group(); const steel = new THREE.MeshPhysicalMaterial({ color: 0x4a6a8a, metalness: 0.6, roughness: 0.45 });
  const rim = new THREE.MeshPhysicalMaterial({ color: 0xb8a070, metalness: 0.9, roughness: 0.35 });
  const W = 0.7, H = 0.32, D = 0.42, t = 0.012;
  g.add(box(W, t, D, steel, 0, t / 2, 0)); g.add(box(W, H, t, steel, 0, H / 2, D / 2)); g.add(box(W, H, t, steel, 0, H / 2, -D / 2)); g.add(box(t, H, D, steel, W / 2, H / 2, 0)); g.add(box(t, H, D, steel, -W / 2, H / 2, 0));
  const inside = box(W - 0.03, 0.005, D - 0.03, std(0x3a2a1a), 0, 0.015, 0); g.add(inside);
  for (const y of [0.04, H - 0.04]) { g.add(box(W + 0.014, 0.02, 0.006, rim, 0, y, D / 2 + 0.004), box(W + 0.014, 0.02, 0.006, rim, 0, y, -D / 2 - 0.004), box(0.006, 0.02, D + 0.014, rim, W / 2 + 0.004, y, 0), box(0.006, 0.02, D + 0.014, rim, -W / 2 - 0.004, y, 0)); }
  const lid = new THREE.Group(); lid.add(box(W + 0.01, 0.06, D + 0.01, steel, 0, 0.03, D / 2)); lid.add(box(W + 0.02, 0.015, D + 0.02, rim, 0, 0.005, D / 2));
  const lock = box(0.06, 0.07, 0.01, rim, 0, -0.01, D + 0.006); lid.add(lock);
  lid.position.set(0, H, -D / 2); g.add(lid); g.lid = lid;
  // fertiliser-bag plastic liner (white woven)
  const bagT = canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#ece8dc'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(160,150,130,0.6)'; for (let i = 0; i < w; i += 4) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); } c.fillStyle = '#2a7a3a'; c.font = '900 22px sans-serif'; c.fillText('UREA', 30, 70); });
  const bag = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.06, D - 0.06, 12, 8), std(0xffffff, { map: bagT, side: THREE.DoubleSide }));
  const p = bag.geometry.attributes.position; const R = rng(5); for (let i = 0; i < p.count; i++) p.setZ(i, (R() - 0.5) * 0.02); bag.geometry.computeVertexNormals();
  bag.rotation.x = -Math.PI / 2; bag.position.y = 0.022; g.add(bag);
  shadowAll(g); g.H = H; g.D = D; return g;
}
// instanced termites crawling on a disc; tick(t) moves them
export function termites(n = 120, seed = 3, radius = 0.12, size = 1) {
  const R = rng(seed), body = new THREE.CapsuleGeometry(0.0025 * size, 0.007 * size, 3, 6); body.rotateZ(Math.PI / 2);
  const head = new THREE.SphereGeometry(0.0026 * size, 8, 6);
  const mb = new THREE.InstancedMesh(body, std(0xe0d0a8, { roughness: 0.6 }), n), mh = new THREE.InstancedMesh(head, std(0x9a5a22, { roughness: 0.4 }), n);
  const S = []; for (let i = 0; i < n; i++) S.push({ a: R() * 6.28, r: Math.sqrt(R()) * radius, sp: 0.4 + R() * 0.8, ph: R() * 6.28, dir: R() < 0.5 ? 1 : -1 });
  const g = new THREE.Group(); g.add(mb, mh); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), Sc = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
  g.tick = (t, spread = 1) => { S.forEach((s, i) => { const a = s.a + t * s.sp * s.dir * 0.8 + Math.sin(t * 3 + s.ph) * 0.3, r = s.r * spread;
    P.set(Math.cos(a) * r, 0.004, Math.sin(a) * r); Q.setFromAxisAngle(up, -a - s.dir * Math.PI / 2 + Math.sin(t * 8 + s.ph) * 0.3); M.compose(P, Q, Sc); mb.setMatrixAt(i, M);
    P.add(new THREE.Vector3(0.0065 * size, 0, 0).applyQuaternion(Q)); M.compose(P, Q, Sc); mh.setMatrixAt(i, M); }); mb.instanceMatrix.needsUpdate = mh.instanceMatrix.needsUpdate = true; };
  g.tick(0); return g;
}
export function room(scene, wallCol = 0xc8b89a) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x8a7a62, { roughness: 0.9 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(wallCol)); wall.position.set(0, 2, -0.8); wall.receiveShadow = true; scene.add(wall);
  scene.add(new THREE.HemisphereLight(0xfff0d8, 0x40301c, 0.9));
  const sun = new THREE.DirectionalLight(0xfff0d0, 2.0); sun.position.set(1.2, 3, 1.5); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.camera.left = sun.shadow.camera.bottom = -1.5; sun.shadow.camera.right = sun.shadow.camera.top = 1.5; scene.add(sun);
}
export function house() {   // simple family house: walls, roof, door, windows
  const g = new THREE.Group(); const wall = std(0xf2d8a8, { roughness: 0.7 }), roofM = std(0xb84a2a, { roughness: 0.6 });
  g.add(box(0.5, 0.32, 0.36, wall, 0, 0.16, 0));
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.34, 0.2, 4, 1), roofM); roof.rotation.y = Math.PI / 4; roof.scale.set(1.05, 1, 0.78); roof.position.y = 0.42; g.add(roof);
  g.add(box(0.08, 0.14, 0.01, std(0x6a3a1a), 0, 0.07, 0.182)); for (const x of [-0.16, 0.16]) g.add(box(0.08, 0.07, 0.01, std(0x8ac8f0, { emissive: 0x3a5a7a }), x, 0.2, 0.182));
  shadowAll(g); return g;
}
export function fibres(n = 26, seed = 7) {   // cotton fibre macro: twisted white strands
  const g = new THREE.Group(), R = rng(seed); const m = std(0xf6f2e8, { roughness: 0.6 });
  for (let i = 0; i < n; i++) { const pts = []; const y0 = (R() - 0.5) * 0.5, z0 = (R() - 0.5) * 0.2; for (let k = 0; k <= 10; k++) pts.push(new THREE.Vector3(-0.6 + k * 0.12, y0 + Math.sin(k * 0.8 + i) * 0.03, z0 + Math.cos(k * 0.6 + i) * 0.03));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.008 + R() * 0.006, 8), m); g.add(tube); }
  shadowAll(g); return g;
}
export function bigTermite() {   // macro termite: pale body segments, brown head, mandibles
  const g = new THREE.Group(); const pale = std(0xcdb88c, { roughness: 0.5 }), brown = std(0x9a5a22, { roughness: 0.35 });
  for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05 - i * 0.004, 20, 14), pale); s.scale.set(1.1, 0.75, 1); s.position.x = -0.06 - i * 0.075; g.add(s); }
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.045, 20, 14), brown); head.scale.set(1.2, 0.8, 1); head.position.x = 0.03; g.add(head);
  const jaws = []; for (const s of [-1, 1]) { const j = new THREE.Mesh(new THREE.ConeGeometry(0.008, 0.06, 8), std(0x3a1a08)); j.rotation.z = -Math.PI / 2; j.position.set(0.09, -0.01, s * 0.018); g.add(j); jaws.push(j); }
  for (let i = 0; i < 3; i++) for (const s of [-1, 1]) { const leg = cyl(0.004, 0.003, 0.09, brown, 6); leg.position.set(-0.04 - i * 0.04, -0.03, s * 0.05); leg.rotation.x = s * 0.9; g.add(leg); }
  for (const sd of [-1, 1]) { const pts = [new THREE.Vector3(0.06, 0.02, sd * 0.02), new THREE.Vector3(0.12, 0.06, sd * 0.05), new THREE.Vector3(0.17, 0.07, sd * 0.09)]; const ant = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 12, 0.003, 6), brown); g.add(ant); }
  g.tick = t => jaws.forEach((j, i) => { j.rotation.y = (i ? -1 : 1) * (0.15 + Math.abs(Math.sin(t * 9)) * 0.35); });
  shadowAll(g); return g;
}
export function usBill(seed = 4) { return eatNote(billTex(20), seed, 0.156, 0.066); }
export function meter() {   // horizontal % bar with a 50% line
  const g = new THREE.Group(); g.add(box(0.5, 0.06, 0.01, std(0x222222), 0, 0, 0));
  const fill = box(0.49, 0.05, 0.012, new THREE.MeshBasicMaterial({ color: 0x22c25a, toneMapped: false }), 0, 0, 0.002); fill.geometry.translate(0.245, 0, 0); fill.position.x = -0.245; g.add(fill);
  g.add(box(0.008, 0.1, 0.014, new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), 0, 0, 0.004));
  g.set = k => { fill.scale.x = Math.max(0.001, k); fill.material.color.set(k > 0.5 ? 0x22c25a : 0xe8262a); }; return g;
}
export { glow, textPlate, canvasTex };
