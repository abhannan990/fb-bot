// Props for "Sent to Police for a $2 Bill": generic $2 note (red seal 1953 / green seal modern, not a copy of the real design),
// bright school cafeteria + lunch tray, counterfeit pen with ink streak, school police office with red/blue flash,
// grandma's warm kitchen, dusty shelf, calendar year counter.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 24) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

const _tex = {};
export function twoTex(seal = '#c8302a', year = '1953') {
  const key = seal + year; if (_tex[key]) return _tex[key];
  _tex[key] = canvasTex(1024, 436, (g, w, h) => {
    g.fillStyle = '#ece8d8'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(40,60,50,0.55)'; g.lineWidth = 1.2; for (let i = 0; i < 60; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.02 + i * 0.4) * h * 0.45 * Math.cos(i * 0.1)); g.stroke(); }
    g.strokeStyle = '#1c2a22'; g.lineWidth = 14; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = '#1c2a22'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [x, y] of [[88, 86], [w - 88, 86], [88, h - 86], [w - 88, h - 86]]) { g.font = '900 96px serif'; g.fillText('2', x, y + 6); }
    g.font = '700 30px serif'; g.fillText('THE UNITED STATES OF AMERICA', w / 2, 62);
    g.font = '900 58px serif'; g.fillText('TWO DOLLARS', w / 2, h - 56);
    g.font = '700 26px monospace'; g.fillText('SERIES ' + year, w - 230, h / 2 + 96);
    g.lineWidth = 6; g.beginPath(); g.ellipse(w / 2, h / 2 - 6, 90, 110, 0, 0, 7); g.stroke();
    g.beginPath(); g.ellipse(w / 2, h / 2 - 36, 34, 44, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(w / 2 - 78, h / 2 + 92); g.quadraticCurveTo(w / 2, h / 2 - 8, w / 2 + 78, h / 2 + 92); g.fill();
    g.fillStyle = seal; g.beginPath(); g.arc(240, h / 2, 50, 0, 7); g.fill(); g.strokeStyle = '#ece8d8'; g.lineWidth = 4; g.beginPath(); g.arc(240, h / 2, 36, 0, 7); g.stroke();
    g.font = '700 26px monospace'; g.fillText('B ' + year + '0002', 240, h / 2 - 90);
  });
  return _tex[key];
}
export const TWO_W = 0.156, TWO_H = 0.066;
export function twoNote(seal, year, o = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(TWO_W, TWO_H, 12, 2), new THREE.MeshStandardMaterial({ map: twoTex(seal, year), roughness: 0.85, side: THREE.DoubleSide }));
  m.castShadow = m.receiveShadow = true; return m;
}
function tileTex(a = '#f2efe6', b = '#d8d2c2', n = 8) { const t = canvasTex(256, 256, (g, w, h) => { for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? a : b; g.fillRect(i * w / n, j * h / n, w / n, h / n); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export function cafeteria(scene) {
  const ft = tileTex('#e8e4da', '#9ab8c8'); ft.repeat.set(6, 6);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0xffffff, { map: ft, roughness: 0.4 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wt = tileTex('#f4f1e8', '#e6e0d0', 16); wt.repeat.set(6, 2);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(12, 4), std(0xffffff, { map: wt })); wall.position.set(0, 2, -1.4); scene.add(wall);
  const stripe = box(12, 0.12, 0.01, std(0x2a8ad0), 0, 1.2, -1.39); scene.add(stripe);
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xc8ccd2, metalness: 0.9, roughness: 0.3 });
  const counter = box(3.2, 0.9, 0.6, steel, 0, 0.45, -0.9); counter.receiveShadow = true; scene.add(counter);
  const rail = box(3.2, 0.03, 0.3, steel, 0, 0.88, -0.45); scene.add(rail);
  const guard = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.4), new THREE.MeshBasicMaterial({ color: 0xddeeff, transparent: true, opacity: 0.12 })); guard.position.set(0, 1.2, -0.75); scene.add(guard);
  const pans = [0xe0a040, 0x6aa040, 0xe8d8a0, 0xc85030]; for (let i = 0; i < 4; i++) { const p = box(0.5, 0.04, 0.3, std(pans[i], { roughness: 0.6 }), -0.9 + i * 0.6, 0.91, -0.9); scene.add(p); }
  scene.add(new THREE.HemisphereLight(0xffffff, 0xb0a890, 0.9));
  const L = new THREE.DirectionalLight(0xfff4e0, 1.6); L.position.set(1, 4, 2); L.castShadow = true; L.shadow.mapSize.set(1024, 1024); L.shadow.camera.left = L.shadow.camera.bottom = -2; L.shadow.camera.right = L.shadow.camera.top = 2; scene.add(L);
  return { topY: 0.9 };
}
export function tray() {
  const g = new THREE.Group(); const m = std(0xe8742a, { roughness: 0.5 });
  g.add(box(0.42, 0.012, 0.32, m, 0, 0.006, 0)); for (const [w, d, x, z] of [[0.42, 0.012, 0, 0.154], [0.42, 0.012, 0, -0.154], [0.012, 0.32, 0.204, 0], [0.012, 0.32, -0.204, 0]]) g.add(box(w, 0.025, d, m, x, 0.02, z));
  const plate = cyl(0.08, 0.07, 0.012, std(0xd8d4cc, { roughness: 0.6 }), 32); plate.position.set(-0.08, 0.018, 0.02); g.add(plate);
  const gold = std(0xd8962a, { roughness: 0.9 }); const R = rng(9);
  for (let i = 0; i < 4; i++) { const t = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.06, 4, 8), gold); t.rotation.set(Math.PI / 2, 0, (R() - 0.5) * 1.2 + 1.2); t.position.set(-0.1 + i * 0.016, 0.034, (R() - 0.5) * 0.06 + 0.02); t.scale.set(1, 1, 0.7); g.add(t); }
  const milk = new THREE.Group(); milk.add(box(0.05, 0.08, 0.05, std(0xf4f4f4), 0, 0.04, 0)); const roof = box(0.05, 0.022, 0.036, std(0x2a7ad0), 0, 0.09, 0); roof.rotation.x = 0; milk.add(roof); milk.position.set(0.12, 0.012, -0.06); g.add(milk);
  shadowAll(g); return g;
}
export function pen() {
  const g = new THREE.Group(); const body = cyl(0.008, 0.008, 0.12, std(0x1a1a1a, { roughness: 0.4 }), 16); g.add(body);
  const capT = cyl(0.0085, 0.0085, 0.035, std(0xf2c230, { roughness: 0.4 }), 16); capT.position.y = 0.075; g.add(capT);
  const tip = cyl(0.003, 0.006, 0.014, std(0xd8c060), 12); tip.position.y = -0.066; g.add(tip);
  shadowAll(g); return g;
}
export function streak() { // pen mark that does not change colour: pale yellow line
  return new THREE.Mesh(new THREE.PlaneGeometry(1, 0.006), new THREE.MeshBasicMaterial({ color: 0xf0d860, transparent: true, opacity: 0.85 }));
}
export function office(scene) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x6a6e74, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0xb8c4cc)); wall.position.set(0, 2, -1.2); scene.add(wall);
  const board = box(0.9, 0.6, 0.02, std(0x8a6a44), -0.7, 1.6, -1.18); scene.add(board);
  const R = rng(2); for (let i = 0; i < 6; i++) scene.add(box(0.14, 0.18, 0.005, std([0xffffff, 0xf2e8a0, 0xa0d0f0][i % 3]), -0.98 + (i % 3) * 0.28 + (R() - 0.5) * 0.04, 1.72 - Math.floor(i / 3) * 0.26, -1.165));
  const desk = box(1.3, 0.05, 0.7, std(0x5a4a3a, { roughness: 0.5 }), 0.1, 0.75, -0.3); desk.castShadow = desk.receiveShadow = true; scene.add(desk);
  scene.add(new THREE.HemisphereLight(0xdde6f0, 0x303030, 0.6));
  const red = new THREE.PointLight(0xff2020, 0, 6, 1.2), blue = new THREE.PointLight(0x2060ff, 0, 6, 1.2); red.position.set(-1.2, 2.0, 0.8); blue.position.set(1.2, 2.0, 0.8); scene.add(red, blue);
  return { topY: 0.775, tick(t, on = 1) { const p = Math.floor(t * 4) % 2; red.intensity = on * (p ? 6 : 0.5); blue.intensity = on * (p ? 0.5 : 6); } };
}
export function kitchen(scene) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x8a6a4a, { roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const paper = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#f2e2b8'; g.fillRect(0, 0, w, h); g.fillStyle = '#e2c890'; for (let x = 0; x < w; x += 32) g.fillRect(x, 0, 10, h); }); paper.wrapS = paper.wrapT = THREE.RepeatWrapping; paper.repeat.set(8, 2);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0xffffff, { map: paper })); wall.position.set(0, 2, -1.3); scene.add(wall);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ color: 0xfff2d0, toneMapped: false })); win.position.set(0.7, 1.6, -1.29); scene.add(win);
  for (const [w, h, x, y] of [[0.84, 0.04, 0.7, 1.95], [0.84, 0.04, 0.7, 1.25], [0.04, 0.74, 0.3, 1.6], [0.04, 0.74, 1.1, 1.6], [0.84, 0.03, 0.7, 1.6]]) scene.add(box(w, h, 0.03, std(0xffffff), x, y, -1.28));
  const table = box(1.2, 0.04, 0.8, std(0xc89a6a, { roughness: 0.5 }), 0, 0.74, -0.1); table.castShadow = table.receiveShadow = true; scene.add(table);
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.5), std(0xffffff, { map: tileTex('#ffffff', '#e86a6a', 10) })); cloth.rotation.x = -Math.PI / 2; cloth.position.set(0, 0.762, -0.1); scene.add(cloth);
  const mug = cyl(0.035, 0.032, 0.09, std(0x2a6ab8, { roughness: 0.4 }), 20); mug.position.set(-0.32, 0.805, -0.2); mug.castShadow = true; scene.add(mug);
  scene.add(new THREE.HemisphereLight(0xfff0d8, 0x4a3020, 0.7));
  const sun = new THREE.DirectionalLight(0xffe0b0, 2.2); sun.position.set(1.5, 3, -0.5); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); scene.add(sun);
  return { topY: 0.762 };
}
export function purse() {
  const g = new THREE.Group(); const m = std(0x7a2a4a, { roughness: 0.6 });
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), m); b.scale.set(1.2, 0.9, 0.5); g.add(b);
  const clasp = box(0.06, 0.012, 0.012, new THREE.MeshPhysicalMaterial({ color: 0xd8b050, metalness: 1, roughness: 0.3 }), 0, 0.005, 0); g.add(clasp);
  shadowAll(g); return g;
}
export function shelf(scene) {
  const wood = std(0x6a4a2a, { roughness: 0.6 });
  scene.add(box(2.4, 0.04, 0.4, wood, 0, 0.9, 0)); scene.add(box(2.4, 0.04, 0.4, wood, 0, 0.3, 0));
  for (const x of [-1.2, 1.2]) scene.add(box(0.04, 1.2, 0.4, wood, x, 0.6, 0));
  const back = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.2), std(0x2a2420)); back.position.set(0, 0.6, -0.2); scene.add(back);
}
export function dust(n = 120, seed = 4, spread = [1.2, 1.0, 0.6]) {
  const R = rng(seed), p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p[i * 3] = (R() - 0.5) * spread[0]; p[i * 3 + 1] = R() * spread[1]; p[i * 3 + 2] = (R() - 0.5) * spread[2]; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xfff0c8, size: 0.006, transparent: true, opacity: 0.7 }));
  pts.tick = t => { pts.rotation.y = t * 0.05; pts.position.y = Math.sin(t * 0.5) * 0.02; }; return pts;
}
export { glow, textPlate, canvasTex };
