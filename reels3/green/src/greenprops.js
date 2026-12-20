// Props for "Why Is American Money Green?" — generic old-style note (tintable: green / blue / red / gray), 1861 lantern
// print shop, bellows camera on a tripod, viewfinder frame, scrub brush + bubbles, ink vat, big/small note sizes.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 24) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

// note face: ink = main colour, black = portrait/text (generic "UNITED STATES NOTE", not a copy of a real design)
const _tex = {};
export function noteTex(ink = '#2f7a46', year = '1861', smear = 0) {
  const key = ink + year + smear; if (_tex[key]) return _tex[key];
  _tex[key] = canvasTex(1024, 436, (g, w, h) => {
    g.fillStyle = '#efe8d4'; g.fillRect(0, 0, w, h);
    g.strokeStyle = ink; g.lineWidth = 1.4; for (let i = 0; i < 70; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.018 + i * 0.35) * h * 0.46 * Math.cos(i * 0.09)); g.stroke(); }
    g.lineWidth = 16; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = ink;
    for (const [x, y] of [[90, 90], [w - 90, 90], [90, h - 90], [w - 90, h - 90]]) { g.beginPath(); g.arc(x, y, 52, 0, 7); g.fill(); g.fillStyle = '#efe8d4'; g.font = '900 64px serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1', x, y + 4); g.fillStyle = ink; }
    g.font = '900 54px serif'; g.textAlign = 'center'; g.fillText('ONE DOLLAR', w / 2, h - 52);
    // black ink: oval portrait + title + serials
    g.fillStyle = '#16140f'; g.font = '700 34px serif'; g.fillText('UNITED STATES NOTE', w / 2, 70); g.font = '700 26px monospace'; g.fillText('A ' + year + '0451', 260, h / 2 + 100); g.fillText('A ' + year + '0451', w - 260, h / 2 + 100);
    g.strokeStyle = '#16140f'; g.lineWidth = 6; g.beginPath(); g.ellipse(w / 2, h / 2 - 10, 92, 112, 0, 0, 7); g.stroke();
    g.beginPath(); g.ellipse(w / 2, h / 2 - 40, 36, 46, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(w / 2 - 80, h / 2 + 90); g.quadraticCurveTo(w / 2, h / 2 - 10, w / 2 + 80, h / 2 + 90); g.fill();
    if (smear) { const R = rng(4); for (let i = 0; i < 40 * smear; i++) { g.fillStyle = `rgba(22,20,15,${0.15 + R() * 0.25})`; g.beginPath(); g.ellipse(w / 2 + (R() - 0.5) * 420, h / 2 + (R() - 0.5) * 260, 30 + R() * 80, 8 + R() * 20, R() * 3, 0, 7); g.fill(); } }
  });
  return _tex[key];
}
export const NOTE_W = 0.187, NOTE_H = 0.079;   // 1861-1928 large size ~7.4 x 3.1 in
export const SMALL_W = 0.156, SMALL_H = 0.066; // since 1929 ~6.14 x 2.61 in
export function note(ink, year, o = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(NOTE_W, NOTE_H, 12, 2), new THREE.MeshStandardMaterial({ map: noteTex(ink, year, o.smear || 0), roughness: 0.85, side: THREE.DoubleSide }));
  m.castShadow = m.receiveShadow = true; return m;
}
export function shop(scene) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x2a1a10)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const plank = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a3a20'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a2410'; g.lineWidth = 5; for (let x = 0; x < w; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } });
  plank.wrapS = plank.wrapT = THREE.RepeatWrapping; plank.repeat.set(5, 2);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.5), std(0xffffff, { map: plank })); wall.position.set(0, 1.75, -1.0); wall.receiveShadow = true; scene.add(wall);
  const table = box(1.6, 0.05, 0.9, std(0x6a4426, { roughness: 0.5 }), 0, 0.75, 0); table.receiveShadow = true; table.castShadow = true; scene.add(table);
  for (const x of [-0.7, 0.7]) for (const z of [-0.38, 0.38]) scene.add(box(0.06, 0.73, 0.06, std(0x4a2a14), x, 0.365, z));
  // lantern
  const lan = new THREE.Group(); lan.add(box(0.1, 0.02, 0.1, std(0x2a2a2a, { metalness: 0.8 }), 0, 0, 0), box(0.1, 0.02, 0.1, std(0x2a2a2a, { metalness: 0.8 }), 0, 0.18, 0));
  const glass = cyl(0.04, 0.045, 0.16, new THREE.MeshBasicMaterial({ color: 0xffd090, transparent: true, opacity: 0.55, toneMapped: false })); glass.position.y = 0.09; lan.add(glass);
  const fl2 = glow(0xffa040, 0.3); fl2.position.y = 0.09; lan.add(fl2);
  const L = new THREE.PointLight(0xffa850, 4, 4, 1.5); L.position.y = 0.12; L.castShadow = true; L.shadow.mapSize.set(512, 512); lan.add(L);
  lan.position.set(0.5, 0.775, -0.2); scene.add(lan);
  // ink pots + shelf of jars
  const inkC = [0x1d6a3a, 0x1d6a3a, 0x16140f]; for (let i = 0; i < 3; i++) { const p = cyl(0.035, 0.04, 0.07, std(inkC[i], { roughness: 0.3 })); p.position.set(-0.55 + i * 0.1, 0.81, -0.25); p.castShadow = true; scene.add(p); }
  scene.add(new THREE.HemisphereLight(0x6a7a9a, 0x1a1008, 0.3));
  lan.tick = t => { L.intensity = 4 * (1 + Math.sin(t * 15) * 0.05 + Math.sin(t * 6.1) * 0.06); };
  return { topY: 0.775, lan };
}
export function bellows() {
  const g = new THREE.Group(); const wood = std(0x7a4a24, { roughness: 0.45 }), black = std(0x141414, { roughness: 0.7 }), brass = new THREE.MeshPhysicalMaterial({ color: 0xc89a3a, metalness: 1, roughness: 0.3 });
  g.add(box(0.22, 0.22, 0.06, wood, 0, 0, -0.16));                      // back standard
  for (let i = 0; i < 6; i++) { const s = 0.2 - i * 0.012; const f = box(s, s, 0.04, black, 0, 0, -0.12 + i * 0.045); g.add(f); }   // bellows folds
  g.add(box(0.14, 0.14, 0.04, wood, 0, 0, 0.15));                         // front standard
  const lens = cyl(0.04, 0.045, 0.07, brass); lens.rotation.x = Math.PI / 2; lens.position.z = 0.2; g.add(lens);
  const glassL = new THREE.Mesh(new THREE.CircleGeometry(0.033, 24), new THREE.MeshPhysicalMaterial({ color: 0x223344, metalness: 0.2, roughness: 0.05, clearcoat: 1 })); glassL.position.z = 0.236; g.add(glassL);
  g.add(box(0.26, 0.02, 0.4, wood, 0, -0.13, 0));
  for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2; const leg = cyl(0.01, 0.012, 1.3, wood, 8); leg.position.set(Math.cos(a) * 0.18, -0.78, Math.sin(a) * 0.18); leg.rotation.set(Math.sin(a) * 0.14, 0, -Math.cos(a) * 0.14); g.add(leg); }
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.4), std(0x0a0a0a, { side: THREE.DoubleSide, roughness: 1 })); cloth.position.set(0, -0.05, -0.2); cloth.rotation.x = 0.15; g.add(cloth);
  shadowAll(g); return g;
}
export function viewfinder() {
  return new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, depthTest: false, map: canvasTex(512, 910, (g, w, h) => {
    g.strokeStyle = '#ffffff'; g.lineWidth = 8; const m = 50, L = 90;
    for (const [x, y, dx, dy] of [[m, m, 1, 1], [w - m, m, -1, 1], [m, h - m, 1, -1], [w - m, h - m, -1, -1]]) { g.beginPath(); g.moveTo(x, y + dy * L); g.lineTo(x, y); g.lineTo(x + dx * L, y); g.stroke(); }
    g.lineWidth = 3; g.beginPath(); g.moveTo(w / 2 - 30, h / 2); g.lineTo(w / 2 + 30, h / 2); g.moveTo(w / 2, h / 2 - 30); g.lineTo(w / 2, h / 2 + 30); g.stroke();
    g.fillStyle = '#ff3030'; g.beginPath(); g.arc(m + 30, h * 0.36, 14, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '700 34px monospace'; g.fillText('REC', m + 56, h * 0.36 + 12);
  }) }));
}
export function bigX(size = 0.12) {
  return new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, depthTest: false, map: canvasTex(256, 256, (g, w, h) => { g.strokeStyle = '#ff2a2a'; g.lineWidth = 34; g.lineCap = 'round'; g.beginPath(); g.moveTo(50, 50); g.lineTo(206, 206); g.moveTo(206, 50); g.lineTo(50, 206); g.stroke(); }) }));
}
export function brush() { // kitchen sponge: yellow foam, green scrub pad underneath
  const g = new THREE.Group(); const foam = box(0.075, 0.024, 0.048, std(0xf2c830, { roughness: 0.95 }), 0, 0.016, 0); g.add(foam);
  g.add(box(0.075, 0.006, 0.048, std(0x1f7a3a, { roughness: 1 }), 0, 0.002, 0));
  const R = rng(3); for (let i = 0; i < 30; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.003, 6, 4), std(0xb88a10)); d.position.set((R() - 0.5) * 0.07, 0.0285, (R() - 0.5) * 0.044); d.scale.y = 0.3; g.add(d); }
  shadowAll(g); return g;
}
export function bubbles(n = 40, seed = 6) {
  const g = new THREE.Group(), R = rng(seed); const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transparent: true, opacity: 0.4, clearcoat: 1 });
  for (let i = 0; i < n; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.004 + R() * 0.008, 10, 8), m); s.userData = { x: (R() - 0.5) * 0.18, z: (R() - 0.5) * 0.08, o: R() }; g.add(s); }
  g.tick = t => g.children.forEach(s => { const u = (t * 0.5 + s.userData.o) % 1; s.position.set(s.userData.x, 0.004 + Math.sin(u * 3.14) * 0.01, s.userData.z); s.scale.setScalar(0.5 + u); });
  return g;
}
export function vat() {
  const g = new THREE.Group(); const steel = new THREE.MeshPhysicalMaterial({ color: 0x6a7a72, metalness: 0.5, roughness: 0.35 });
  const body = cyl(0.35, 0.33, 0.6, steel, 40); body.position.y = 0.3; g.add(body);
  const ink = new THREE.Mesh(new THREE.CircleGeometry(0.33, 40), new THREE.MeshPhysicalMaterial({ color: 0x1d7a3e, roughness: 0.05, clearcoat: 1 })); ink.rotation.x = -Math.PI / 2; ink.position.y = 0.605; g.add(ink);
  shadowAll(g); g.ink = ink; return g;
}
export { glow, textPlate, canvasTex };
