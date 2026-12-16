// Props for "The 100 Trillion Dollar Note": a generic big-number note (NOT a copy of the real design), collector frame, bread loaf
// with a doubling price tag, zero digits that fly off, US-style $10 bills (generic), coins, bank counter.
import * as THREE from 'three';
import { rng } from './textures.js';
import { canvasTex, textPlate } from './shredprops.js';
export { canvasTex, textPlate };
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
export const ZW = 0.3, ZH = 0.15;
export function zimTex(big = '100 000 000 000 000', words = 'ONE HUNDRED TRILLION DOLLARS') {
  return canvasTex(1200, 600, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#d8ecf0'); gr.addColorStop(1, '#bfe0c8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2a6a7a'; g.globalAlpha = 0.3; g.lineWidth = 1.2; for (let i = 0; i < 60; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.02 + i * 0.5) * h * 0.42 * Math.cos(i * 0.1)); g.stroke(); } g.globalAlpha = 1;
    g.lineWidth = 14; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = '#1e4e5a'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '700 40px serif'; g.fillText('RESERVE BANK', w * 0.62, 70);
    g.font = '900 86px serif'; g.fillText(big, w * 0.5, h * 0.48);
    g.font = '700 46px serif'; g.fillText(words, w * 0.5, h * 0.7);
    // generic stacked stones (abstract, not the real vignette)
    g.fillStyle = '#4a7a6a'; for (const [x, y, r] of [[120, 470, 60], [140, 390, 44], [128, 330, 30]]) { g.beginPath(); g.ellipse(x, y, r * 1.2, r, 0.2, 0, 7); g.fill(); }
    g.font = '700 30px monospace'; g.fillStyle = '#7a2a2a'; g.fillText('AA 0000001', w * 0.82, h * 0.86);
  });
}
export function zimNote() { const m = new THREE.Mesh(new THREE.PlaneGeometry(ZW, ZH, 8, 4), new THREE.MeshStandardMaterial({ map: zimTex(), roughness: 0.8, side: THREE.DoubleSide })); m.castShadow = true; return m; }
export function frame(w = ZW + 0.08, h = ZH + 0.08) {   // collector's frame: gold moulding + cream mat
  const g = new THREE.Group(); const gold = new THREE.MeshStandardMaterial({ color: 0xc89a3a, metalness: 0.8, roughness: 0.35 });
  g.add(box(w + 0.04, h + 0.04, 0.01, std(0xf2ecdc), 0, 0, -0.006));
  for (const [sx, sy, x, y] of [[w + 0.06, 0.03, 0, h / 2 + 0.02], [w + 0.06, 0.03, 0, -h / 2 - 0.02], [0.03, h + 0.07, w / 2 + 0.02, 0], [0.03, h + 0.07, -w / 2 - 0.02, 0]]) g.add(box(sx, sy, 0.025, gold, x, y, 0));
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g;
}
export function loaf() { const g = new THREE.Group(); const crust = std(0xb8742a, { roughness: 0.7 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.06, 0.14, 8, 16), crust); b.rotation.z = Math.PI / 2; b.scale.set(1, 1, 0.8); b.position.y = 0.05; g.add(b);
  for (let i = 0; i < 4; i++) { const c = box(0.012, 0.004, 0.07, std(0xe8c890), -0.06 + i * 0.04, 0.1, 0); c.rotation.y = 0.5; g.add(c); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); return g; }
export function tagPlates(values, w = 0.16, h = 0.07) {   // one plate per price, show one at a time
  return values.map(v => { const p = textPlate(v, w, h, '#1a1a1a', '#ffd21a'); p.visible = false; return p; });
}
export function usTen() { // generic green US-style $10 (not a real design)
  return new THREE.Mesh(new THREE.PlaneGeometry(0.156, 0.066), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.8, map: canvasTex(624, 264, (g, w, h) => {
    g.fillStyle = '#e8eee0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2a5a3a'; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = '#2a5a3a'; g.font = '900 96px serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$10', w * 0.25, h * 0.55); g.fillText('10', w * 0.82, h * 0.55);
    g.beginPath(); g.ellipse(w * 0.55, h / 2, 50, 64, 0, 0, 7); g.lineWidth = 6; g.stroke(); }) }));
}
export function coin(r = 0.03, color = 0xc8ccd2) { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.15, 32), new THREE.MeshStandardMaterial({ color, metalness: 0.9, roughness: 0.3 })); c.castShadow = true; return c; }
