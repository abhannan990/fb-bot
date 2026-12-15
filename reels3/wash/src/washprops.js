// Props for "Why Money Survives the Washing Machine" — sunny home laundry room: front-load washer with a spinning drum
// and clothes, jeans, receipt that falls apart, cotton bolls + flax, fibre macro, clothesline, towel, basket.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll, bill, billMat, BILL_W, BILL_H } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const metal = (color = 0xc8ccd2, r = 0.25) => phys(color, { metalness: 0.9, roughness: r });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

export function laundryRoom(scene) {
  const tile = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e8eef2'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c8d2da'; g.lineWidth = 4; for (let i = 0; i <= w; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } });
  tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(8, 8);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), phys(0xffffff, { map: tile, roughness: 0.3 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wallM = std(0xa8d8d0, { roughness: 0.9 });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), wallM); back.position.set(0, 2.5, -1.2); back.receiveShadow = true; scene.add(back);
  const left = back.clone(); left.position.set(-2.2, 2.5, 0); left.rotation.y = Math.PI / 2; scene.add(left);
  const right = back.clone(); right.position.set(2.2, 2.5, 0); right.rotation.y = -Math.PI / 2; scene.add(right);
  const front = back.clone(); front.position.set(0, 2.5, 3.2); front.rotation.y = Math.PI; scene.add(front);
  // sunny window
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.0), new THREE.MeshBasicMaterial({ map: canvasTex(64, 64, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7ac4ff'); gr.addColorStop(1, '#e8f6ff'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }), toneMapped: false }));
  win.position.set(0.9, 1.85, -1.19); scene.add(win);
  const fr = std(0xffffff); scene.add(box(1.08, 0.05, 0.05, fr, 0.9, 2.36, -1.17), box(1.08, 0.05, 0.05, fr, 0.9, 1.34, -1.17), box(0.05, 1.05, 0.05, fr, 0.37, 1.85, -1.17), box(0.05, 1.05, 0.05, fr, 1.43, 1.85, -1.17), box(0.03, 1.0, 0.03, fr, 0.9, 1.85, -1.17));
  // shelf with detergent
  scene.add(box(1.2, 0.03, 0.25, std(0xd8b080), -0.7, 1.75, -1.07));
  const cols = [0xff7a2a, 0x2a8aff, 0xffd040]; for (let i = 0; i < 3; i++) { const b = box(0.14, 0.24, 0.1, phys(cols[i], { roughness: 0.3 }), -1.05 + i * 0.3, 1.89, -1.05); b.castShadow = true; scene.add(b); }
  const sun = new THREE.DirectionalLight(0xfff2d8, 2.0); sun.position.set(1.5, 4, -3); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); const sc = sun.shadow.camera; sc.left = sc.bottom = -3; sc.right = sc.top = 3; scene.add(sun, sun.target);
  const fill = new THREE.PointLight(0xfff4e8, 3, 7, 1.3); fill.position.set(0, 2.8, 1.6); scene.add(fill);
  const shaft = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 3.5), new THREE.MeshBasicMaterial({ color: 0xfff2d0, transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  shaft.position.set(0.8, 1.2, -0.2); shaft.rotation.set(-0.7, 0, 0.1); scene.add(shaft);
  return {};
}
// front-load washer: body, door ring + glass, drum with tumbling clothes; spin(t) rotates the drum
export function washer() {
  const g = new THREE.Group(); const white = phys(0xf6f8fa, { roughness: 0.3, clearcoat: 0.8 });
  // body = back/sides/top/bottom + a front panel with a round porthole so the drum is visible
  g.add(box(0.6, 0.85, 0.02, white, 0, 0.425, -0.29), box(0.02, 0.85, 0.6, white, -0.29, 0.425, 0), box(0.02, 0.85, 0.6, white, 0.29, 0.425, 0), box(0.6, 0.02, 0.6, white, 0, 0.84, 0), box(0.6, 0.05, 0.6, white, 0, 0.025, 0));
  const fs = new THREE.Shape(); fs.moveTo(-0.3, 0); fs.lineTo(0.3, 0); fs.lineTo(0.3, 0.85); fs.lineTo(-0.3, 0.85); fs.lineTo(-0.3, 0);
  const hole = new THREE.Path(); hole.absarc(0, 0.4, 0.2, 0, Math.PI * 2, true); fs.holes.push(hole);
  const fp = new THREE.Mesh(new THREE.ExtrudeGeometry(fs, { depth: 0.02, bevelEnabled: false, curveSegments: 48 }), white); fp.position.z = 0.28; g.add(fp);
  const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.25, 48, 1, true), phys(0x9aa2ae, { roughness: 0.5, side: THREE.BackSide })); lip.rotation.x = Math.PI / 2; lip.position.set(0, 0.4, 0.17); g.add(lip);
  g.add(box(0.58, 0.1, 0.02, phys(0xdfe4ea), 0, 0.78, 0.301));
  for (let i = 0; i < 3; i++) { const k = cyl(0.025, 0.025, 0.02, metal(0xb8bec8), 20); k.rotation.x = Math.PI / 2; k.position.set(-0.18 + i * 0.12, 0.78, 0.315); g.add(k); }
  const disp = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.04), new THREE.MeshBasicMaterial({ color: 0x29d0ff, toneMapped: false })); disp.position.set(0.18, 0.78, 0.313); g.add(disp);
  const drumG = new THREE.Group(); drumG.position.set(0, 0.4, -0.05); g.add(drumG);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.4, 40, 1, true), metal(0x8a9099, 0.4)); drum.rotation.x = Math.PI / 2; drum.material.side = THREE.BackSide; drumG.add(drum);
  const back = new THREE.Mesh(new THREE.CircleGeometry(0.22, 40), metal(0xa8aeb8, 0.4)); back.position.z = -0.2; drumG.add(back);
  const tumble = new THREE.Group(); drumG.add(tumble);
  const R = rng(4); const ccol = [0x2a4f8f, 0xe8392b, 0xf2c230, 0xffffff, 0x3aa86a];
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.07 + R() * 0.03, 12, 8), std(ccol[i % 5], { roughness: 0.9 })); c.scale.set(1.4, 0.6, 1); const a = R() * 6.28; c.position.set(Math.cos(a) * 0.12, Math.sin(a) * 0.12, (R() - 0.5) * 0.2); c.rotation.set(R() * 3, R() * 3, R() * 3); tumble.add(c); }
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.21, 40), new THREE.MeshBasicMaterial({ color: 0x8ad8ff, transparent: true, opacity: 0.35, depthWrite: false })); water.position.z = 0.15; drumG.add(water);
  const ringM = phys(0xb8c0cc, { metalness: 0.6, roughness: 0.25 });
  const door = new THREE.Group(); door.position.set(-0.24, 0.4, 0.31); g.add(door);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.035, 16, 48), ringM); ring.position.x = 0.24; door.add(ring);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.19, 40), new THREE.MeshBasicMaterial({ color: 0xcfeaff, transparent: true, opacity: 0.18, depthWrite: false })); glass.position.set(0.24, 0, 0.01); door.add(glass);
  shadowAll(g);
  g.spin = t => { tumble.rotation.z = t * 5; tumble.children.forEach((c, i) => { c.rotation.x = t * (2 + i * 0.3); }); };
  g.open = v => { door.rotation.y = -v * 1.6; };
  g.drumG = drumG; g.tumble = tumble; return g;
}
// jeans: two legs + waist, simple denim
export function jeans() {
  const g = new THREE.Group(); const den = std(0x2a4a8a, { roughness: 0.9, map: canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#2f5294'; c.fillRect(0, 0, w, h); c.strokeStyle = 'rgba(255,255,255,0.12)'; for (let i = -h; i < w; i += 4) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + h, h); c.stroke(); } }) });
  g.add(box(0.42, 0.02, 0.2, den, 0, 0, -0.1));
  for (const x of [-0.11, 0.11]) g.add(box(0.19, 0.02, 0.62, den, x, 0, 0.28));
  const pocket = box(0.12, 0.022, 0.1, std(0x24427a), 0.13, 0.002, -0.08); g.add(pocket);
  const stitch = box(0.12, 0.024, 0.005, std(0xe8a040), 0.13, 0.002, -0.13); g.add(stitch);
  shadowAll(g); g.pocket = pocket; return g;
}
// receipt that falls apart: set(k) 0 = whole, 1 = mush flakes
export function receipt(seed = 2) {
  const g = new THREE.Group(); const R = rng(seed);
  const tex = canvasTex(128, 256, (c, w, h) => { c.fillStyle = '#fbfaf4'; c.fillRect(0, 0, w, h); c.fillStyle = '#555'; c.font = '700 12px Lab'; for (let y = 20; y < h; y += 16) c.fillRect(10, y, 40 + (y * 7) % 60, 4); });
  const F = [];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 8; j++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 0.02), new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.9 }));
    const uv = p.geometry.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, (i + uv.getX(k)) / 4, (j + uv.getY(k)) / 8);
    p.userData = { x: (i - 1.5) * 0.02, y: (j - 3.5) * 0.02, vx: (R() - 0.5) * 0.3, vy: (R() - 0.5) * 0.3, r: R() * 6 }; g.add(p); F.push(p); }
  g.set = (k, t = 0) => F.forEach(p => { const u = p.userData; p.position.set(u.x + u.vx * k + Math.sin(t * 3 + u.r) * 0.01 * k, u.y + u.vy * k, Math.sin(u.r) * 0.04 * k); p.rotation.set(u.r * k, u.r * 0.7 * k, u.r * k); p.scale.setScalar(1 - 0.5 * k); p.material.color.setRGB(1 - 0.15 * k, 1 - 0.12 * k, 1 - 0.25 * k); });
  g.set(0); return g;
}
export function cottonPlant(seed = 1) {
  const g = new THREE.Group(); const R = rng(seed); const stem = std(0x6a4a2a);
  const s = cyl(0.012, 0.018, 0.8, stem, 8); s.position.y = 0.4; g.add(s);
  for (let i = 0; i < 6; i++) { const a = i * 1.1 + R(); const y = 0.35 + i * 0.08; const br = cyl(0.006, 0.008, 0.2, stem, 6); br.position.set(Math.cos(a) * 0.08, y, Math.sin(a) * 0.08); br.rotation.set(Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8); g.add(br);
    const boll = new THREE.Group(); boll.position.set(Math.cos(a) * 0.16, y + 0.07, Math.sin(a) * 0.16); g.add(boll);
    for (let k = 0; k < 4; k++) { const p = new THREE.Mesh(new THREE.SphereGeometry(0.035, 14, 10), std(0xffffff, { roughness: 1 })); p.position.set(Math.cos(k * 1.57) * 0.025, (k % 2) * 0.01, Math.sin(k * 1.57) * 0.025); boll.add(p); }
    const husk = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.04, 8), std(0x5a3a1a)); husk.position.y = -0.03; husk.rotation.x = Math.PI; boll.add(husk); }
  shadowAll(g); return g;
}
export function flaxPlant(seed = 3) {
  const g = new THREE.Group(); const R = rng(seed);
  for (let i = 0; i < 14; i++) { const h = 0.7 + R() * 0.3; const s = cyl(0.004, 0.006, h, std(0x7aa04a), 6); const x = (R() - 0.5) * 0.3, z = (R() - 0.5) * 0.3; s.position.set(x, h / 2, z); s.rotation.set((R() - 0.5) * 0.15, 0, (R() - 0.5) * 0.15); g.add(s);
    const fl = new THREE.Mesh(new THREE.SphereGeometry(0.025, 10, 6), std(0x6a8aff, { roughness: 0.6 })); fl.scale.y = 0.4; fl.position.set(x, h + 0.01, z); g.add(fl); }
  shadowAll(g); return g;
}
// macro fibre mat: woven threads + a few red/blue fibres
export function fibreMat(w = 0.6, seed = 5) {
  const g = new THREE.Group(); const R = rng(seed);
  const base = new THREE.Mesh(new THREE.PlaneGeometry(w, w), std(0xb8c4a8, { roughness: 1 })); g.add(base);
  const thread = std(0xd4dcc4, { roughness: 0.9 });
  for (let i = 0; i < 22; i++) { const t = cyl(0.007, 0.007, w, thread, 8); t.rotation.z = Math.PI / 2; t.position.set(0, -w / 2 + (i + 0.5) * w / 22, 0.006 + (i % 2) * 0.004); g.add(t);
    const u = cyl(0.007, 0.007, w, thread, 8); u.position.set(-w / 2 + (i + 0.5) * w / 22, 0, 0.006 + ((i + 1) % 2) * 0.004); g.add(u); }
  const reds = [];
  for (let i = 0; i < 22; i++) { const f = cyl(0.0055, 0.0055, 0.06 + R() * 0.1, std(i % 2 ? 0xe01818 : 0x1840f0, { roughness: 0.5, emissive: i % 2 ? 0x600000 : 0x001060 }), 6); f.position.set((R() - 0.5) * w * 0.7, (R() - 0.5) * w * 0.7, 0.018); f.rotation.z = R() * 3.14; f.rotation.x = Math.PI / 2 * 0 ; f.rotateX(Math.PI / 2); f.rotateX(-Math.PI / 2); g.add(f); reds.push(f); }
  shadowAll(g); g.reds = reds; return g;
}
export function towel(color = 0xffffff) { const t = box(0.5, 0.015, 0.35, std(color, { roughness: 1 })); t.receiveShadow = true; return t; }
export function clothesline(len = 1.6) {
  const g = new THREE.Group(); const r = cyl(0.003, 0.003, len, std(0xeeeeee), 6); r.rotation.z = Math.PI / 2; g.add(r);
  for (const x of [-len / 2, len / 2]) { const p = box(0.04, 0.1, 0.04, std(0xd8b080), x, 0, 0); g.add(p); }
  shadowAll(g); return g;
}
export function clothespin() { const g = new THREE.Group(); const m = std(0xd8b080); g.add(box(0.012, 0.06, 0.012, m, -0.004, 0, 0), box(0.012, 0.06, 0.012, m, 0.004, 0, 0)); shadowAll(g); return g; }
export function basket() { const g = new THREE.Group(); const m = std(0xf2f2f2, { roughness: 0.6 }); const b = cyl(0.25, 0.2, 0.3, m, 24); b.position.y = 0.15; g.add(b); const inn = cyl(0.23, 0.19, 0.25, std(0x2a4a8a), 24); inn.position.y = 0.2; g.add(inn); shadowAll(g); return g; }
export function check(ok = true, size = 0.08) {
  const t = canvasTex(256, 256, (c, W, H) => { c.fillStyle = ok ? '#22c25a' : '#e8262a'; c.beginPath(); c.arc(W / 2, H / 2, 118, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 30; c.lineCap = 'round'; c.beginPath(); if (ok) { c.moveTo(70, 132); c.lineTo(112, 176); c.lineTo(188, 86); } else { c.moveTo(82, 82); c.lineTo(174, 174); c.moveTo(174, 82); c.lineTo(82, 174); } c.stroke(); });
  return new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthTest: false }));
}
export { glow, textPlate, canvasTex, bill, billMat, BILL_W, BILL_H };
