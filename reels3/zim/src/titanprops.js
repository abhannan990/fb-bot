// Props for "The £100 Million Banknote": generic A4 giant note (NOT a copy of the real design: a plain seated-figure
// silhouette + big value text), glass case, spotlight plinth, six generic regional pound notes, pound-for-pound tokens.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 24) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

export function giantTex(value = '£100,000,000', ink = '#6a2a3a', tint = '#efe6d6') {
  return canvasTex(1188, 840, (g, w, h) => {
    g.fillStyle = tint; g.fillRect(0, 0, w, h);
    g.strokeStyle = ink; g.globalAlpha = 0.35; g.lineWidth = 1.3; for (let i = 0; i < 80; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.016 + i * 0.4) * h * 0.45 * Math.cos(i * 0.08)); g.stroke(); } g.globalAlpha = 1;
    g.lineWidth = 18; g.strokeRect(22, 22, w - 44, h - 44); g.lineWidth = 4; g.strokeRect(50, 50, w - 100, h - 100);
    g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '700 44px serif'; g.fillText('BANK NOTE', w / 2, 110);
    g.font = '900 118px serif'; g.fillText(value, w / 2, h - 150);
    // seated figure silhouette with shield + spear (generic)
    const cx = w * 0.27, cy = h * 0.5; g.beginPath(); g.ellipse(cx, cy - 120, 38, 46, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(cx - 70, cy + 120); g.quadraticCurveTo(cx - 60, cy - 70, cx, cy - 70); g.quadraticCurveTo(cx + 60, cy - 70, cx + 80, cy + 120); g.fill();
    g.beginPath(); g.arc(cx + 95, cy + 40, 55, 0, 7); g.lineWidth = 10; g.stroke(); g.fillRect(cx - 110, cy - 200, 8, 330);
    g.font = '700 34px monospace'; g.fillText('No. 000001', w * 0.72, h * 0.42);
  });
}
export const A4_W = 0.297, A4_H = 0.21;
export function giantNote(value, ink, tint) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(A4_W, A4_H, 10, 6), new THREE.MeshStandardMaterial({ map: giantTex(value, ink, tint), roughness: 0.8, side: THREE.DoubleSide }));
  m.castShadow = m.receiveShadow = true; return m;
}
export function vaultRoom(scene) {   // dark vault: steel wall panels, plinth with a spotlight
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x2a2c30, { roughness: 0.5, metalness: 0.3 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const panel = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a6068'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a3e44'; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = '#8a9098'; for (const [x, y] of [[24, 24], [w - 24, 24], [24, h - 24], [w - 24, h - 24]]) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } });
  panel.wrapS = panel.wrapT = THREE.RepeatWrapping; panel.repeat.set(8, 3);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), new THREE.MeshStandardMaterial({ map: panel, metalness: 0.6, roughness: 0.45 })); wall.position.set(0, 2, -1.2); scene.add(wall);
  const plinth = box(0.5, 0.95, 0.4, std(0x1a1a1e, { roughness: 0.3 }), 0, 0.475, 0); plinth.castShadow = plinth.receiveShadow = true; scene.add(plinth);
  const spot = new THREE.SpotLight(0xfff0d0, 14, 4, 0.32, 0.5); spot.position.set(0.2, 2.4, 0.6); spot.target.position.set(0, 0.97, 0); spot.castShadow = true; scene.add(spot, spot.target);
  scene.add(new THREE.HemisphereLight(0x8090a8, 0x101014, 0.35));
  return { topY: 0.95 };
}
export function glassCase(w = 0.4, h = 0.3, d = 0.3) {
  const g = new THREE.Group(); const glass = new THREE.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0.09, depthWrite: false });
  for (const [sx, sy, sz, x, y, z] of [[w, h, 0.003, 0, h / 2, d / 2], [w, h, 0.003, 0, h / 2, -d / 2], [0.003, h, d, w / 2, h / 2, 0], [0.003, h, d, -w / 2, h / 2, 0], [w, 0.003, d, 0, h, 0]]) g.add(box(sx, sy, sz, glass, x, y, z));
  const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(w, h, d)), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5 })); edge.position.y = h / 2; g.add(edge);
  return g;
}
const REG = [['#2a5a9a', '#e8eef6'], ['#6a2a8a', '#f2ecf6'], ['#2a7a4a', '#eef6f0'], ['#b84a2a', '#f8eee8'], ['#9a7a1a', '#f8f4e4'], ['#1a6a7a', '#e8f4f4']];
export function regionalNotes() {   // six generic "own pound notes" (no real bank names or designs)
  return REG.map(([ink, tint], i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.075), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8, map: canvasTex(600, 300, (g, w, h) => {
    g.fillStyle = tint; g.fillRect(0, 0, w, h); g.strokeStyle = ink; g.lineWidth = 10; g.strokeRect(10, 10, w - 20, h - 20); g.globalAlpha = 0.4; g.lineWidth = 1; for (let k = 0; k < 30; k++) { g.beginPath(); for (let x = 0; x <= w; x += 6) g.lineTo(x, h / 2 + Math.sin(x * 0.03 + k * 0.5 + i) * h * 0.42); g.stroke(); } g.globalAlpha = 1;
    g.fillStyle = ink; g.font = '900 90px serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('£' + [5, 10, 20, 50, 10, 20][i], w * 0.72, h * 0.55); g.font = '700 28px serif'; g.fillText('BANK ' + (i + 1), w * 0.3, h * 0.28);
    g.beginPath(); g.arc(w * 0.28, h * 0.62, 50, 0, 7); g.lineWidth = 6; g.stroke(); }) })); m.castShadow = true; return m; });
}
export function poundToken() {   // one "£1" plate for the pound-for-pound match
  return textPlate('£1', 0.06, 0.06, '#1a1a1a', '#f2c230');
}
export { glow, textPlate, canvasTex };
