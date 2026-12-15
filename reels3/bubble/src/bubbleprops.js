// Props for "Bubble Wrap Was Meant to Be Wallpaper": bubble sheets that can pop / squash, shower curtains, a 1950s room,
// greenhouse, a 1959 mainframe cabinet in a crate, the extruder, the vacuum hole drum and the laminating roller.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { glow, textPlate, canvasTex } from './washprops.js';
export { glow, textPlate, canvasTex };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const cyl = (rt, rb, h, m, seg = 32) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.castShadow = c.receiveShadow = true; return c; };
export const filmMat = (o = {}) => new THREE.MeshPhysicalMaterial({ color: 0xeaf6ff, roughness: 0.08, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.05, transparent: true, opacity: 0.38, depthWrite: false, side: THREE.DoubleSide, ...o });

// a flat sheet of bubble wrap in the XY plane (bubbles toward +Z). cols x rows bubbles of radius r.
// sheet.pop(i, k) flattens bubble i (k 0..1), sheet.squash(center, radius, k) squashes bubbles near a point, sheet.reveal(k) grows bubbles in.
export function bubbleSheet(cols = 12, rows = 16, r = 0.012, opts = {}) {
  const g = new THREE.Group(); const gap = r * 2.35, W = cols * gap, H = rows * gap;
  const film = new THREE.Mesh(new THREE.PlaneGeometry(W + gap * 0.4, H + gap * 0.4), filmMat({ opacity: 0.22 })); film.renderOrder = 1; g.add(film);
  const geo = new THREE.SphereGeometry(r, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2); geo.rotateX(Math.PI / 2);
  const m = filmMat({ opacity: 0.45, ...(opts.mat || {}) });
  const n = cols * rows, inst = new THREE.InstancedMesh(geo, m, n); inst.renderOrder = 2; g.add(inst);
  const base = [], state = new Float32Array(n).fill(1), sq = new Float32Array(n).fill(1);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) base.push(V((i - (cols - 1) / 2) * gap + (j % 2 ? gap * 0.5 : 0) - gap * 0.25, (j - (rows - 1) / 2) * gap, 0));
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V();
  const rebuild = (grow = 1) => { for (let k = 0; k < n; k++) { const h = Math.max(0.03, state[k] * sq[k] * grow); const w = 1 + (1 - state[k] * sq[k]) * 0.25; s.set(w * Math.max(0.05, grow), w * Math.max(0.05, grow), h); M.compose(base[k], q, s); inst.setMatrixAt(k, M); } inst.instanceMatrix.needsUpdate = true; };
  rebuild();
  g.n = n; g.base = base; g.W = W; g.H = H; g.r = r; g.inst = inst; g.film = film; g.mat = m;
  g.pop = (k, v) => { state[k] = 1 - v; };
  g.reset = () => { state.fill(1); sq.fill(1); };
  g.squash = (p, rad, v) => { for (let k = 0; k < n; k++) { const d = base[k].distanceTo(p); sq[k] = 1 - v * Math.max(0, 1 - d / rad) * 0.85; } };
  g.update = (grow = 1) => rebuild(grow);
  g.nearest = (p) => { let bi = 0, bd = 1e9; for (let k = 0; k < n; k++) { const d = base[k].distanceTo(p); if (d < bd) { bd = d; bi = k; } } return bi; };
  return g;
}

// 1950s shower curtain (pastel with little fish pattern) as a cloth plane
export function curtain(col = '#bfe8e0', seed = 1) {
  const tex = canvasTex(256, 512, (x, w, h) => { x.fillStyle = col; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(255,255,255,0.55)';
    for (let j = 0; j < 10; j++) for (let i = 0; i < 5; i++) { const cx = 25 + i * 52 + (j % 2) * 26, cy = 25 + j * 50; x.beginPath(); x.ellipse(cx, cy, 11, 6, 0, 0, 7); x.fill(); x.beginPath(); x.moveTo(cx + 10, cy); x.lineTo(cx + 18, cy - 6); x.lineTo(cx + 18, cy + 6); x.fill(); } });
  const geo = new THREE.PlaneGeometry(0.5, 0.7, 30, 30);
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.35, clearcoat: 0.6, side: THREE.DoubleSide, transparent: true, opacity: 0.92 }));
  m.castShadow = true; const p0 = geo.attributes.position.array.slice();
  m.wave = (t, amp = 1) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p0[i * 3], y = p0[i * 3 + 1]; p.setZ(i, amp * (Math.sin(x * 14 + t * 2 + seed) * 0.012 + Math.sin(y * 9 - t * 1.5) * 0.008)); } p.needsUpdate = true; geo.computeVertexNormals(); };
  return m;
}

// retro 1950s room: mint walls (optionally covered in bubble wallpaper), checker floor, sofa, floor lamp
export function retroRoom(scene, bubbleWall = true) {
  const g = new THREE.Group(); scene.add(g);
  const wallM = std(0xb8e2d2, { roughness: 0.85 });
  const back = box(4, 2.7, 0.05, wallM, 0, 1.35, -1.2); g.add(back);
  const side = box(0.05, 2.7, 3, wallM, -1.6, 1.35, 0.2); g.add(side);
  const fl = canvasTex(512, 512, (x, w, h) => { const n = 8; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { x.fillStyle = (i + j) % 2 ? '#f3ead8' : '#c2423a'; x.fillRect(i * w / n, j * h / n, w / n, h / n); } });
  fl.wrapS = fl.wrapT = THREE.RepeatWrapping; fl.repeat.set(3, 3);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.4), std(0xffffff, { map: fl, roughness: 0.4 })); floor.rotation.x = -Math.PI / 2; floor.position.z = 0.2; floor.receiveShadow = true; g.add(floor);
  const sofaM = std(0xf2a07a, { roughness: 0.9 });
  const sofa = new THREE.Group(); sofa.add(box(1.5, 0.42, 0.7, sofaM, 0, 0.21, 0, 0.06), box(1.5, 0.55, 0.16, sofaM, 0, 0.6, -0.28, 0.06), box(0.16, 0.6, 0.7, sofaM, -0.75, 0.3, 0, 0.06), box(0.16, 0.6, 0.7, sofaM, 0.75, 0.3, 0, 0.06));
  for (const x of [-0.65, 0.65]) for (const z of [-0.28, 0.28]) { const l = cyl(0.02, 0.012, 0.12, std(0x3a2a20)); l.position.set(x, -0.04, z); sofa.add(l); }
  sofa.position.set(-0.4, 0.06, -0.75); g.add(sofa);
  const lamp = new THREE.Group(); const pole = cyl(0.012, 0.012, 1.5, std(0x2a2a2a, { metalness: 0.6, roughness: 0.3 })); pole.position.y = 0.75; lamp.add(pole);
  const shade = cyl(0.12, 0.22, 0.25, std(0xfff1c8, { emissive: 0xffd890, emissiveIntensity: 0.6, side: THREE.DoubleSide })); shade.position.y = 1.5; lamp.add(shade);
  const pl = new THREE.PointLight(0xffd8a0, 2.2, 4, 1.6); pl.position.y = 1.4; lamp.add(pl); lamp.position.set(0.75, 0, -0.85); g.add(lamp);
  let wall = null;
  if (bubbleWall) { wall = bubbleSheet(60, 46, 0.022); wall.position.set(0, 1.35, -1.17); g.add(wall);
    wall.mat.opacity = 0.55; wall.mat.color.set(0xf8ffff); wall.film.material.opacity = 0.3; }
  g.wall = wall; g.sofa = sofa;
  return g;
}

// greenhouse: glass-less frame wrapped in bubble film, a pot with a drooping plant
export function greenhouse() {
  const g = new THREE.Group(); const fm = std(0xf4f4f0, { roughness: 0.5 });
  const W = 1.6, D = 1.2, H = 1.2;
  for (const x of [-W / 2, W / 2]) for (const z of [-D / 2, D / 2]) g.add(box(0.04, H, 0.04, fm, x, H / 2, z));
  for (const z of [-D / 2, D / 2]) g.add(box(W, 0.04, 0.04, fm, 0, H, z));
  for (const x of [-W / 2, W / 2]) g.add(box(0.04, 0.04, D, fm, x, H, 0));
  const roofL = box(0.04, 0.04, D, fm, 0, H + 0.4, 0); g.add(roofL);
  const panel = (w, h, pos, ry, rz = 0) => { const s = bubbleSheet(Math.round(w / 0.03), Math.round(h / 0.03), 0.0115); s.position.set(...pos); s.rotation.set(0, ry, rz); s.mat.opacity = 0.35; g.add(s); return s; };
  panel(W, H, [0, H / 2, -D / 2], 0); panel(D, H, [W / 2, H / 2, 0], Math.PI / 2); panel(D, H, [-W / 2, H / 2, 0], -Math.PI / 2);
  // plant in a pot
  const pot = cyl(0.12, 0.09, 0.18, std(0xb8562e, { roughness: 0.9 })); pot.position.set(0, 0.09, 0.1); g.add(pot);
  const leaves = []; const lm = std(0x5aa83a, { roughness: 0.6, side: THREE.DoubleSide });
  const stem = cyl(0.008, 0.01, 0.45, std(0x4a8a30)); stem.position.set(0, 0.4, 0.1); g.add(stem);
  for (let i = 0; i < 8; i++) { const piv = new THREE.Group(); piv.position.set(0, 0.25 + i * 0.045, 0.1); piv.rotation.y = i * 2.4; const l = new THREE.Mesh(new THREE.CircleGeometry(0.06, 16), lm); l.scale.set(1.6, 0.7, 1); l.position.x = 0.09; l.rotation.x = -Math.PI / 2; piv.add(l); g.add(piv); leaves.push(piv); }
  g.droop = k => { leaves.forEach((p, i) => { p.rotation.z = -0.2 - k * (0.9 + i * 0.05); p.children[0].material.color.setRGB(0.35 + k * 0.35, 0.66 - k * 0.2, 0.23 - k * 0.1); }); stem.rotation.z = k * 0.4; stem.position.x = k * 0.08; };
  g.droop(0); g.W = W; g.H = H; g.D = D;
  return g;
}

// 1959 mainframe cabinet: grey box, two tape reels, a panel of lamps
export function mainframe() {
  const g = new THREE.Group();
  const body = box(0.7, 1.5, 0.55, std(0x9aa3ab, { roughness: 0.5, metalness: 0.2 }), 0, 0.75, 0, 0.02); g.add(body);
  const win = box(0.56, 0.62, 0.02, new THREE.MeshPhysicalMaterial({ color: 0x223040, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.6 }), 0, 1.05, 0.28); g.add(win);
  const reels = [];
  for (const y of [1.22, 0.88]) { const r = new THREE.Group(); const d = cyl(0.15, 0.15, 0.02, std(0x1a1a1a, { roughness: 0.4 }), 40); d.rotation.x = Math.PI / 2; r.add(d); const hub = cyl(0.05, 0.05, 0.03, std(0xd8d8d8, { metalness: 0.7, roughness: 0.3 })); hub.rotation.x = Math.PI / 2; r.add(hub); for (let k = 0; k < 3; k++) { const s = box(0.012, 0.09, 0.025, std(0xd8d8d8)); s.rotation.z = k * 2.09; s.position.set(Math.sin(k * 2.09) * 0.045, Math.cos(k * 2.09) * 0.045, 0); r.add(s); } r.position.set(0, y, 0.26); g.add(r); reels.push(r); }
  const lamps = []; for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff6a3a, toneMapped: false })); l.position.set(-0.2 + i * 0.08, 0.5 - j * 0.07, 0.28); g.add(l); lamps.push(l); }
  g.update = t => { reels.forEach((r, i) => { r.rotation.z = -t * (2 + i); }); lamps.forEach((l, i) => { l.visible = Math.sin(t * 7 + i * 1.7) > -0.2; }); };
  return g;
}
// wooden shipping crate (open front so we can see inside)
export function crate(w = 1.0, h = 1.75, d = 0.8) {
  const g = new THREE.Group(); const wm = std(0xc8945a, { roughness: 0.85 });
  const plank = (pw, ph, pd, x, y, z) => g.add(box(pw, ph, pd, wm, x, y, z));
  plank(w, 0.05, d, 0, 0.025, 0); plank(0.05, h, d, -w / 2, h / 2, 0); plank(0.05, h, d, w / 2, h / 2, 0); plank(w, h, 0.05, 0, h / 2, -d / 2); plank(w, 0.05, d, 0, h, 0);
  for (const y of [0.3, h - 0.3]) { plank(w + 0.02, 0.12, 0.03, 0, y, d / 2); }
  return g;
}

// factory: hopper + extruder barrel + die, pellets fall in, a film sheet comes out (texture scroll)
export function extruder() {
  const g = new THREE.Group(); const steel = std(0xc8ccd2, { metalness: 0.8, roughness: 0.3 });
  const hop = cyl(0.28, 0.08, 0.4, steel, 32); hop.position.set(-0.6, 1.25, 0); g.add(hop);
  const barrel = cyl(0.12, 0.12, 1.3, std(0x3a6ad8, { metalness: 0.4, roughness: 0.4 })); barrel.rotation.z = Math.PI / 2; barrel.position.set(-0.05, 0.95, 0); g.add(barrel);
  for (let i = 0; i < 4; i++) { const band = cyl(0.135, 0.135, 0.08, std(0xff7a2a, { emissive: 0xff4a10, emissiveIntensity: 0.4 })); band.rotation.z = Math.PI / 2; band.position.set(-0.4 + i * 0.25, 0.95, 0); g.add(band); }
  const die = box(0.12, 0.2, 0.9, steel, 0.65, 0.95, 0); g.add(die);
  g.add(box(1.6, 0.8, 0.5, std(0x4a5260, { roughness: 0.6 }), -0.05, 0.4, 0));
  // pellets (instanced)
  const N = 160, pm = new THREE.MeshStandardMaterial({ color: 0xf4f6f8, roughness: 0.35 });
  const pel = new THREE.InstancedMesh(new THREE.SphereGeometry(0.012, 10, 8), pm, N); g.add(pel);
  const seeds = []; let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < N; i++) seeds.push([rnd(), rnd(), rnd()]);
  // film out of the die, laid onto a table, scrolling
  const ft = canvasTex(64, 256, (x, w, h) => { x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(180,220,255,0.5)'; for (let i = 0; i < 12; i++) x.fillRect(0, i * 22, w, 2); });
  ft.wrapS = ft.wrapT = THREE.RepeatWrapping;
  const film = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.6), new THREE.MeshPhysicalMaterial({ map: ft, color: 0xeef8ff, transparent: true, opacity: 0.55, roughness: 0.1, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false }));
  film.rotation.set(-Math.PI / 2, 0, Math.PI / 2); film.position.set(1.5, 0.82, 0); g.add(film);
  const table = box(1.7, 0.06, 1.0, std(0x8a929e, { metalness: 0.5, roughness: 0.4 }), 1.5, 0.78, 0); g.add(table);
  const heat = new THREE.PointLight(0xff7a3a, 0.6, 1.2); heat.position.set(-0.05, 1.15, 0.3); g.add(heat);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), one = V(1, 1, 1), p = V();
  g.update = t => {
    for (let i = 0; i < N; i++) { const [a, b, c] = seeds[i]; const u = (t * 0.7 + a) % 1; const ang = b * 6.28, rr = 0.2 * c * (1 - u);
      p.set(-0.6 + Math.cos(ang) * rr, 1.75 - u * 0.6, Math.sin(ang) * rr); M.compose(p, q, one); pel.setMatrixAt(i, M); }
    pel.instanceMatrix.needsUpdate = true; ft.offset.y = -t * 0.6;
  };
  return g;
}

// vacuum drum: a big steel cylinder (axis Z) covered in a hole pattern; the film wraps the top and bubbles rise where it touches
export function holeDrum(R = 0.45, L = 0.9) {
  const g = new THREE.Group();
  const ht = canvasTex(1024, 512, (x, w, h) => { x.fillStyle = '#b8bec6'; x.fillRect(0, 0, w, h); for (let j = 0; j < 18; j++) for (let i = 0; i < 64; i++) { const cx = (i + (j % 2) * 0.5) * w / 64, cy = (j + 0.5) * h / 18; const gr = x.createRadialGradient(cx, cy, 1, cx, cy, 9); gr.addColorStop(0, '#0a0c10'); gr.addColorStop(0.7, '#2a2e34'); gr.addColorStop(1, '#b8bec6'); x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, 9, 0, 7); x.fill(); } });
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(R, R, L, 96, 1, true), new THREE.MeshStandardMaterial({ map: ht, metalness: 0.75, roughness: 0.32 }));
  drum.rotation.x = Math.PI / 2; g.add(drum);
  for (const z of [-L / 2, L / 2]) { const cap = new THREE.Mesh(new THREE.CircleGeometry(R, 64), std(0x6a7078, { metalness: 0.7, roughness: 0.35, side: THREE.DoubleSide })); cap.position.z = z; g.add(cap); }
  const axle = cyl(0.05, 0.05, L + 0.3, std(0x2a2e34, { metalness: 0.8, roughness: 0.3 })); axle.rotation.x = Math.PI / 2; g.add(axle);
  // bubbles on the drum surface: rows around the top arc
  const r = 0.016, cols = 22, rows = 36, n = cols * rows;
  const geo = new THREE.SphereGeometry(r, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
  const inst = new THREE.InstancedMesh(geo, filmMat({ opacity: 0.55 }), n); inst.renderOrder = 2; g.add(inst);
  const film = new THREE.Mesh(new THREE.CylinderGeometry(R + 0.003, R + 0.003, L * 0.92, 96, 1, true, 0, Math.PI), filmMat({ opacity: 0.25 })); film.rotation.set(Math.PI / 2, 0, Math.PI / 2); g.add(film);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V(), p = V(), up = V(0, 1, 0);
  g.update = t => { drum.rotation.y = 0; const spin = t * 0.5; drum.material.map.offset.x = -spin / (Math.PI * 2);
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const k = j * cols + i; let a = (j / rows) * Math.PI * 2 - spin; a = ((a % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
      // a = angle from +X counter-clockwise; film covers the upper half (0..PI); bubbles grow as they enter at the right (a ~ 0)
      const on = a < Math.PI ? Math.min(1, a / 0.35) : 0; const z = (i - (cols - 1) / 2) * (L * 0.88 / cols);
      p.set(Math.cos(a) * (R + 0.003), Math.sin(a) * (R + 0.003), z); q.setFromUnitVectors(up, V(Math.cos(a), Math.sin(a), 0)); s.set(on || 0.001, on || 0.001, on || 0.001); M.compose(p, q, s); inst.setMatrixAt(k, M); }
    inst.instanceMatrix.needsUpdate = true; };
  g.R = R; g.L = L;
  return g;
}
// laminating roller pair (top flat sheet comes down onto the bubble sheet)
export function rollers(len = 0.9) {
  const g = new THREE.Group(); const m = std(0xdfe3e8, { metalness: 0.85, roughness: 0.22 });
  const a = cyl(0.11, 0.11, len, m, 48); a.rotation.x = Math.PI / 2; a.position.y = 0.13; g.add(a);
  const b = cyl(0.11, 0.11, len, std(0x2a2e34, { roughness: 0.6 }), 48); b.rotation.x = Math.PI / 2; b.position.y = -0.13; g.add(b);
  g.update = t => { a.rotation.y = 0; a.rotation.z = t * 2; b.rotation.z = -t * 2; };
  return g;
}
// big roll of finished bubble wrap
export function roll(R = 0.25, L = 0.9) {
  const g = new THREE.Group();
  const t = canvasTex(512, 256, (x, w, h) => { x.fillStyle = '#dff1fb'; x.fillRect(0, 0, w, h); for (let j = 0; j < 14; j++) for (let i = 0; i < 28; i++) { const cx = (i + (j % 2) * 0.5) * w / 28, cy = (j + 0.5) * h / 14; const gr = x.createRadialGradient(cx - 2, cy - 2, 1, cx, cy, 8); gr.addColorStop(0, '#ffffff'); gr.addColorStop(1, 'rgba(150,200,230,0.6)'); x.fillStyle = gr; x.beginPath(); x.arc(cx, cy, 7, 0, 7); x.fill(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 2);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(R, R, L, 64), new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.15, clearcoat: 1, transmission: 0, transparent: true, opacity: 0.92 })); c.rotation.x = Math.PI / 2; c.castShadow = true; g.add(c);
  g.mesh = c; return g;
}
