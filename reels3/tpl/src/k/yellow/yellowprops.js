// Props for "Why Are Pencils Yellow?": hex pencils whose paint can change/flip, a graphite crate from China, a golden
// throne room, a paint vat, a 1900s shop shelf of pencil boxes, a 3-of-4 pencil chart, the slat-sandwich pencil line, school desk.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { glow, textPlate, canvasTex } from './washprops.js';
export { glow, textPlate, canvasTex };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
export const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const cyl = (rt, rb, h, m, seg = 32) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.castShadow = c.receiveShadow = true; return c; };
let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
export const seed = s => { _s = s; };
export const YEL = 0xf5c400, CEDAR = 0xd9a06a, GRAPH = 0x2e3034;
export const PALETTE = [0xd8342c, 0x2a6ad8, 0x2aa84a, 0x8a3ad8, 0xff7a1a, 0x1a1a1a, 0xe84a9a, 0x18b0b0];

// one hex pencil along +Y, length L (tip at +Y). pencil.paint(color) / pencil.segs for dip painting (n segments).
export function pencil(color = YEL, L = 0.19, r = 0.0042, n = 1) {
  const g = new THREE.Group();
  const body = L * 0.78, segH = body / n; g.segs = [];
  for (let i = 0; i < n; i++) { const m = std(color, { roughness: 0.35 }); const s = new THREE.Mesh(new THREE.CylinderGeometry(r, r, segH, 6), m); s.position.y = -L / 2 + L * 0.13 + segH * (i + 0.5); s.castShadow = true; g.add(s); g.segs.push(s); }
  const ferr = cyl(r * 1.02, r * 1.02, L * 0.07, std(0xc8c8c0, { metalness: 0.9, roughness: 0.25 }), 20); ferr.position.y = -L / 2 + L * 0.095; g.add(ferr);
  for (const k of [0.3, 0.7]) { const ring = cyl(r * 1.06, r * 1.06, L * 0.006, std(0xa8a8a0, { metalness: 0.9, roughness: 0.3 }), 20); ring.position.y = -L / 2 + L * (0.06 + k * 0.07); g.add(ring); }
  const er = new THREE.Mesh(new RoundedBoxGeometry(r * 1.8, L * 0.06, r * 1.8, 2, r * 0.8), std(0xf08a90, { roughness: 0.9 })); er.position.y = -L / 2 + L * 0.03; g.add(er);
  const wood = cyl(r * 0.25, r, L * 0.07, std(CEDAR, { roughness: 0.85 }), 6); wood.position.y = L / 2 - L * 0.07 - L * 0.02 + L * 0.035 + 0.0; wood.position.y = -L / 2 + L * 0.13 + body + L * 0.035; g.add(wood);
  const tip = cyl(0.0001, r * 0.25, L * 0.025, std(GRAPH, { metalness: 0.6, roughness: 0.3 }), 12); tip.position.y = wood.position.y + L * 0.047; g.add(tip);
  g.paint = c => { for (const s of g.segs) s.material.color.set(c); };
  g.L = L; g.r = r;
  return g;
}

// rows x cols pencils lying side by side on a table (long axis = z); wave(k) flips each one round its axis, swapping to yellow
export function pencilBed(rows = 1, cols = 26, gap = 0.0095) {
  const g = new THREE.Group(); const P = [];
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const c = PALETTE[(i * 3 + j * 5) % PALETTE.length]; const p = pencil(c); p.rotation.x = Math.PI / 2; const holder = new THREE.Group(); holder.add(p); holder.position.set((i - (cols - 1) / 2) * gap, 0.0042, (j - (rows - 1) / 2) * 0.21); g.add(holder); P.push({ p, holder, c, i, j }); }
  g.wave = (k, front = 0, width = 6) => { for (const q of P) { const loc = clamp01((k * (cols + width) - q.i) / width); q.holder.rotation.z = loc * Math.PI * 2; q.p.paint(loc > 0.5 ? YEL : q.c); q.holder.position.y = 0.0042 + Math.sin(loc * Math.PI) * 0.02; } };
  g.P = P; return g;
}
const clamp01 = x => Math.max(0, Math.min(1, x));

// graphite: dark shiny lump
export function graphite(R = 0.08) {
  const geo = new THREE.IcosahedronGeometry(R, 2); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const n = 1 + 0.25 * Math.sin(v.x * 40) * Math.sin(v.y * 33 + 1) * Math.sin(v.z * 27 + 2); v.multiplyScalar(n); v.y *= 0.7; p.setXYZ(i, v.x, v.y, v.z); }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, std(0x3a3c42, { metalness: 0.85, roughness: 0.22, flatShading: true })); m.castShadow = true; return m;
}
// wooden crate stamped CHINA, full of graphite
export function chinaCrate() {
  const g = new THREE.Group(); const w = std(0xb8854a, { roughness: 0.8 });
  g.add(box(0.6, 0.04, 0.4, w, 0, 0.02, 0)); for (const [x, z, sw, sd] of [[0, 0.19, 0.6, 0.02], [0, -0.19, 0.6, 0.02], [0.29, 0, 0.02, 0.4], [-0.29, 0, 0.02, 0.4]]) for (let k = 0; k < 3; k++) g.add(box(sw, 0.07, sd, w, x, 0.06 + k * 0.085, z));
  const st = textPlate('CHINA', 0.34, 0.1, '#b8281e', '', 900); st.position.set(0, 0.15, 0.202); g.add(st);
  seed(3); const lumps = []; for (let i = 0; i < 9; i++) { const l = graphite(0.05 + rnd() * 0.03); l.position.set((rnd() - 0.5) * 0.45, 0.24 + rnd() * 0.04, (rnd() - 0.5) * 0.28); l.rotation.set(rnd() * 6, rnd() * 6, 0); g.add(l); lumps.push(l); }
  g.traverse(o => { if (o.isMesh && o !== st) o.castShadow = o.receiveShadow = true; });
  g.lumps = lumps; return g;
}

// throne room: deep red walls, gold-yellow silk banners, golden throne on steps
export function throneRoom(scene) {
  const g = new THREE.Group(); scene.add(g);
  const wall = std(0x7a1a16, { roughness: 0.8 }); g.add(box(8, 5, 0.1, wall, 0, 2.5, -2.5));
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), std(0x3a1e14, { roughness: 0.35 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const gold = std(0xe8b420, { metalness: 0.85, roughness: 0.25 }), silk = std(YEL, { roughness: 0.45, side: THREE.DoubleSide });
  for (let k = 0; k < 3; k++) g.add(box(2.4 - k * 0.5, 0.15, 1.4 - k * 0.3, std(0x9a2a1e, { roughness: 0.6 }), 0, 0.075 + k * 0.15, -1.6 + k * 0.1));
  const th = new THREE.Group(); th.add(box(0.9, 0.12, 0.6, gold, 0, 0.55, 0, 0.03), box(0.95, 1.1, 0.12, gold, 0, 1.1, -0.26, 0.04), box(0.12, 0.35, 0.6, gold, -0.46, 0.75, 0, 0.03), box(0.12, 0.35, 0.6, gold, 0.46, 0.75, 0, 0.03), box(0.8, 0.12, 0.5, silk, 0, 0.63, 0.02, 0.04));
  for (const x of [-0.42, 0.42]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 20, 14), gold); b.position.set(x, 1.68, -0.26); th.add(b); }
  th.position.set(0, 0.45, -1.55); g.add(th);
  for (const x of [-2.2, -1.3, 1.3, 2.2]) { const geo = new THREE.PlaneGeometry(0.6, 3.2, 8, 20); const pp = geo.attributes.position; for (let i = 0; i < pp.count; i++) pp.setZ(i, Math.sin(pp.getX(i) * 12) * 0.04); geo.computeVertexNormals(); const b = new THREE.Mesh(geo, silk); b.position.set(x, 2.6, -2.4); b.castShadow = true; g.add(b); const rod = cyl(0.025, 0.025, 0.75, gold); rod.rotation.z = Math.PI / 2; rod.position.set(x, 4.2, -2.38); g.add(rod); }
  for (const x of [-3, 3]) { const c = cyl(0.22, 0.25, 5, std(0xa8261e, { roughness: 0.5 })); c.position.set(x, 2.5, -1.8); g.add(c); }
  g.throne = th; return g;
}

// paint vat (dip line): open tank of yellow paint
export function vat() {
  const g = new THREE.Group(); const steel = std(0x9aa0a8, { metalness: 0.8, roughness: 0.3 });
  const t = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.2, 40, 1, true), new THREE.MeshStandardMaterial({ color: 0x9aa0a8, metalness: 0.8, roughness: 0.3, side: THREE.DoubleSide })); t.position.y = 0.1; g.add(t);
  const paint = new THREE.Mesh(new THREE.CircleGeometry(0.118, 40), new THREE.MeshStandardMaterial({ color: YEL, roughness: 0.15 })); paint.rotation.x = -Math.PI / 2; paint.position.y = 0.17; g.add(paint);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.006, 8, 40), steel); rim.rotation.x = Math.PI / 2; rim.position.y = 0.2; g.add(rim);
  g.add(cyl(0.125, 0.125, 0.01, steel)); g.paint = paint; return g;
}

// 1900s shop shelf with pencil boxes (each box shows its pencils); box.setCol(c)
export function shopShelf(scene) {
  const g = new THREE.Group(); scene.add(g);
  const wood = std(0x6a3a20, { roughness: 0.6 });
  g.add(box(1.6, 1.6, 0.05, std(0x3e2414, { roughness: 0.8 }), 0, 1.0, -0.22));
  for (const y of [0.55, 0.95, 1.35]) g.add(box(1.6, 0.03, 0.4, wood, 0, y, 0));
  for (const x of [-0.8, 0.8]) g.add(box(0.04, 1.6, 0.42, wood, x, 1.0, 0));
  const boxes = []; seed(17);
  for (const y of [0.565, 0.965, 1.365]) for (let i = 0; i < 6; i++) { const c = PALETTE[(i * 2 + Math.round(y * 10)) % PALETTE.length]; const bx = new THREE.Group();
    const lid = box(0.2, 0.012, 0.13, std(0xf4ead2, { roughness: 0.8 }), 0, 0.006, 0); bx.add(lid);
    const ps = []; for (let k = 0; k < 6; k++) { const p = pencil(c, 0.18, 0.0042); p.rotation.z = Math.PI / 2; p.rotation.x = 0.0; p.position.set(0, 0.018, -0.045 + k * 0.018); bx.add(p); ps.push(p); }
    const band = box(0.06, 0.016, 0.132, std(c, { roughness: 0.5 }), 0.05, 0.02, 0); bx.add(band);
    bx.position.set(-0.62 + i * 0.245, y + 0.07, 0.04); bx.rotation.x = 1.15; g.add(bx);
    bx.setCol = col => { ps.forEach(p => p.paint(col)); band.material.color.set(col); }; bx.c = c; boxes.push(bx); }
  g.boxes = boxes; return g;
}

// pencil line: grooved cedar slat, leads drop in, top slat closes, saw cuts the sandwich, pencils come out painted
export function pencilLine() {
  const g = new THREE.Group(); const N = 6, W = 0.07, L = 0.19;
  const steel = std(0x6a7078, { metalness: 0.7, roughness: 0.35 });
  g.add(box(1.4, 0.05, 0.4, steel, 0.2, 0.775, 0)); for (const x of [-0.4, 0.8]) g.add(box(0.05, 0.75, 0.35, std(0x2a2c30), x, 0.375, 0));
  const slatM = std(CEDAR, { roughness: 0.75 });
  const low = new THREE.Group(), top = new THREE.Group();
  for (let i = 0; i < N; i++) { low.add(box(0.0105, 0.006, L, slatM, (i - (N - 1) / 2) * 0.0115, 0.003, 0)); }
  low.add(box(N * 0.0115, 0.002, L, std(0xb07a48), 0, 0.0005, 0));
  for (let i = 0; i < N; i++) top.add(box(0.0105, 0.006, L, slatM, (i - (N - 1) / 2) * 0.0115, 0.003, 0));
  const leads = []; for (let i = 0; i < N; i++) { const l = cyl(0.0012, 0.0012, L * 0.98, std(GRAPH, { metalness: 0.6, roughness: 0.3 }), 10); l.rotation.x = Math.PI / 2; low.add(l); leads.push(l); l.position.set((i - (N - 1) / 2) * 0.0115, 0.0065, 0); }
  low.scale.setScalar(4); top.scale.setScalar(4); low.position.set(0, 0.8, 0); top.position.set(0, 0.8, 0); g.add(low, top);
  const saw = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.006, 48), std(0xe8ecf0, { metalness: 0.6, roughness: 0.25 })); saw.rotation.z = Math.PI / 2; saw.position.set(0.35, 0.92, 0); g.add(saw);
  const out = []; for (let i = 0; i < N; i++) { const p = pencil(CEDAR, L * 4, 0.0042 * 4); p.rotation.x = Math.PI / 2; p.visible = false; g.add(p); out.push(p); }
  g.update = (t, T) => {
    const a = Math.min(1, t / (T * 0.3)), b = Math.min(1, Math.max(0, (t - T * 0.3) / (T * 0.25))), c = Math.max(0, (t - T * 0.55) / (T * 0.45));
    leads.forEach((l, i) => { const d = Math.min(1, Math.max(0, a * 1.6 - i * 0.12)); l.position.y = 0.0065 + (1 - d) * 0.05; l.visible = d > 0; });
    top.position.y = 0.8 + 0.0065 * 4 + (1 - b) * 0.15; top.visible = true;
    saw.rotation.x = t * 30;
    const slide = Math.min(1, c * 1.4); low.position.x = top.position.x = slide * 0.35; low.visible = top.visible = slide < 0.98;
    out.forEach((p, i) => { p.visible = c > 0.25; const k = Math.min(1, Math.max(0, (c - 0.25) / 0.6)); p.position.set(0.62 + (i - (N - 1) / 2) * (0.045 + k * 0.02), 0.82 + Math.sin(Math.min(1, k * 2) * Math.PI) * 0.04, 0); p.paint(k > 0.4 ? YEL : CEDAR); });
    saw.visible = true;
  };
  return g;
}

// school desk with a sheet of paper
export function schoolDesk() {
  const g = new THREE.Group(); const top = box(0.75, 0.03, 0.5, std(0xc89a62, { roughness: 0.5 }), 0, 0.74, 0, 0.008); g.add(top);
  for (const x of [-0.34, 0.34]) for (const z of [-0.22, 0.22]) g.add(box(0.03, 0.73, 0.03, std(0x2a3a5a, { metalness: 0.5, roughness: 0.4 }), x, 0.365, z));
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.297), std(0xf8f8f4, { roughness: 0.9 })); paper.rotation.x = -Math.PI / 2; paper.position.set(0.02, 0.757, 0.06); g.add(paper);
  return g;
}
