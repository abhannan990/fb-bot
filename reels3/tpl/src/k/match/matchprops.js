// Props for "Why Matches Only Light on Their Own Box": match sticks (head + flame), matchbox with brown striker strips,
// brick wall, x-ray grain clusters, 1880s sepia match factory, dipping machine with racks of splints.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { fire } from './burnprops.js';
import { glow, canvasTex } from './washprops.js';
export { fire, glow, canvasTex };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const woodTex = () => canvasTex(64, 512, (x, w, h) => { x.fillStyle = '#e8c890'; x.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { x.strokeStyle = `rgba(150,100,50,${0.1 + Math.random() * 0.15})`; x.beginPath(); const xx = Math.random() * w; x.moveTo(xx, 0); x.bezierCurveTo(xx + 4, h * 0.3, xx - 4, h * 0.6, xx + 2, h); x.stroke(); } });
let _wood = null;

// one match along +Y (head at the top). m.light(k) grows a flame, m.burn(k) chars the head
export function match(s = 1, headCol = 0xc8302a) {
  const g = new THREE.Group(); const L = 0.05 * s, w = 0.0022 * s;
  _wood = _wood || woodTex();
  const stick = box(w, L, w, std(0xffffff, { map: _wood, roughness: 0.8 }), 0, L / 2, 0); g.add(stick);
  const hm = new THREE.MeshStandardMaterial({ color: headCol, roughness: 0.55 });
  const head = new THREE.Mesh(new THREE.SphereGeometry(w * 1.05, 20, 14), hm); head.scale.set(1, 1.6, 1); head.position.y = L - w * 0.4; head.castShadow = true; g.add(head);
  const fl = fire(0.03 * s, 3); fl.position.y = L + w * 0.6; fl.visible = false; g.add(fl);
  const sm = new THREE.Group(); g.add(sm);
  g.light = (k, t = 0) => { fl.visible = k > 0.02; fl.scale.setScalar(0.03 * s * Math.max(0.001, k)); fl.update(t); };
  g.burn = k => { hm.color.setHex(headCol).lerp(new THREE.Color(0x1a1410), k); };
  g.L = L; g.head = head; g.flame = fl;
  return g;
}
// matchbox: drawer + sleeve with brown striker strips on both long sides. strip on/off (old boxes had none)
export function matchbox(s = 1, label = true) {
  const g = new THREE.Group(); const W = 0.036 * s, H = 0.012 * s, Lx = 0.054 * s;
  const lab = canvasTex(512, 340, (x, w, h) => { x.fillStyle = '#1f4fa8'; x.fillRect(0, 0, w, h); x.fillStyle = '#f6d04a'; x.beginPath(); x.arc(w / 2, h / 2, 110, 0, 7); x.fill(); x.fillStyle = '#c8302a';
    x.beginPath(); x.moveTo(w / 2, h / 2 - 80); x.bezierCurveTo(w / 2 + 60, h / 2 - 10, w / 2 + 40, h / 2 + 70, w / 2, h / 2 + 70); x.bezierCurveTo(w / 2 - 40, h / 2 + 70, w / 2 - 60, h / 2 - 10, w / 2, h / 2 - 80); x.fill();
    x.fillStyle = '#fff'; x.font = '900 44px Lab, Arial'; x.textAlign = 'center'; x.fillText('SAFETY', w / 2, 52); x.fillText('MATCHES', w / 2, h - 22); });
  const sleeveM = std(0xffffff, { map: label ? lab : null, color: label ? 0xffffff : 0xd8c8a0, roughness: 0.75 });
  const side = std(0x1f4fa8, { roughness: 0.75 });
  const sleeve = new THREE.Mesh(new THREE.BoxGeometry(Lx, H, W), [side, side, sleeveM, sleeveM, side, side]); sleeve.castShadow = sleeve.receiveShadow = true; g.add(sleeve);
  const stripTex = canvasTex(256, 64, (x, w, h) => { x.fillStyle = '#5a2e1a'; x.fillRect(0, 0, w, h); for (let i = 0; i < 1500; i++) { x.fillStyle = Math.random() < 0.5 ? 'rgba(20,8,4,0.6)' : 'rgba(150,90,60,0.5)'; x.fillRect(Math.random() * w, Math.random() * h, 1.5, 1.5); } });
  const strips = [];
  for (const sg of [-1, 1]) { const st = new THREE.Mesh(new THREE.PlaneGeometry(Lx * 0.96, H * 0.8), std(0xffffff, { map: stripTex, roughness: 0.95 })); st.position.z = sg * (W / 2 + 0.0002); if (sg < 0) st.rotation.y = Math.PI; g.add(st); strips.push(st); }
  const drawer = new THREE.Group(); g.add(drawer);
  const tray = box(Lx * 0.96, H * 0.8, W * 0.94, std(0xf2e8d0, { roughness: 0.8 }), 0, 0, 0); drawer.add(tray);
  const heads = []; for (let i = 0; i < 9; i++) { const m = match(1); m.rotation.z = -Math.PI / 2; m.position.set(-Lx * 0.42, H * 0.32, (i - 4) * W * 0.1); drawer.add(m); heads.push(m); }
  g.open = k => { drawer.position.x = k * Lx * 0.55; };
  g.strip = on => strips.forEach(s => { s.visible = on; });
  g.strips = strips; g.W = W; g.H = H; g.Lx = Lx;
  return g;
}
// rough red brick wall in the XY plane
export function brickWall(w = 1.5, h = 1.5, rep = 2.4) {
  const t = canvasTex(512, 512, (x, W, H) => { x.fillStyle = '#c9c0b0'; x.fillRect(0, 0, W, H); const bw = 64, bh = 26;
    for (let j = 0; j < H / bh + 1; j++) for (let i = -1; i < W / bw + 1; i++) { const ox = (j % 2) * bw / 2; const r = 150 + Math.random() * 50; x.fillStyle = `rgb(${r},${60 + Math.random() * 20},${45 + Math.random() * 15})`; x.fillRect(i * bw + ox + 2, j * bh + 2, bw - 4, bh - 4);
      for (let k = 0; k < 20; k++) { x.fillStyle = 'rgba(0,0,0,0.15)'; x.fillRect(i * bw + ox + Math.random() * bw, j * bh + Math.random() * bh, 2, 2); } } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(w * rep, h * rep);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), std(0xffffff, { map: t, bumpMap: t, bumpScale: 0.6, roughness: 0.95 })); m.receiveShadow = true;
  return m;
}
// a cluster of glowing grains (x-ray chemistry): colour + count
export function grains(n = 60, r = 0.02, col = 0xffd84a, seed = 3) {
  const g = new THREE.Group(); let s = seed; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const m = new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.7, roughness: 0.4 });
  const inst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(r * 0.12, 0), m, n); g.add(inst);
  const P = []; for (let i = 0; i < n; i++) { const a = rnd() * 6.28, b = Math.acos(2 * rnd() - 1), rr = r * Math.cbrt(rnd()); P.push(V(Math.sin(b) * Math.cos(a) * rr, Math.cos(b) * rr * 1.5, Math.sin(b) * Math.sin(a) * rr)); }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), one = V(1, 1, 1);
  g.update = (t, jit = 0) => { for (let i = 0; i < n; i++) { const p = P[i].clone().add(V(Math.sin(t * 9 + i) * jit, Math.cos(t * 7 + i * 2) * jit, 0)); q.setFromEuler(new THREE.Euler(t + i, i, 0)); M.compose(p, q, one); inst.setMatrixAt(i, M); } inst.instanceMatrix.needsUpdate = true; };
  g.update(0); g.mat = m;
  return g;
}
// old factory hall (sepia): long tables, hanging lamps, haze
export function oldFactory(scene) {
  const g = new THREE.Group(); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), std(0x4a3a2a, { roughness: 0.95 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const wall = brickWall(12, 5, 0.6); wall.position.set(0, 2.5, -3); g.add(wall);
  const tabM = std(0x6a4a30, { roughness: 0.85 });
  for (let r = 0; r < 3; r++) { const tb = box(5, 0.06, 0.7, tabM, 0, 0.85, -1.8 + r * 1.3); g.add(tb); for (const x of [-2.3, 2.3]) for (const z of [-0.3, 0.3]) g.add(box(0.06, 0.85, 0.06, tabM, x, 0.42, -1.8 + r * 1.3 + z));
    for (let k = 0; k < 14; k++) { const b = box(0.12, 0.05, 0.08, std(0xd8c8a0), -2.1 + k * 0.32, 0.91, -1.8 + r * 1.3); g.add(b); } }
  for (let i = 0; i < 4; i++) { const l = new THREE.PointLight(0xffc880, 1.6, 4, 1.6); l.position.set(-1.8 + i * 1.2, 2.0, -0.6); g.add(l); const bulb = glow(0xffd890, 0.15); bulb.position.copy(l.position); g.add(bulb); }
  return g;
}
// fume puffs (soft sprites) rising
export function fumes(scene, n = 40, col = 0xd8e8a0, area = [4, 0.5, 2], base = [0, 0.95, -0.5]) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(cv); const S = []; let s = 9; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: col, transparent: true, opacity: 0.3, depthWrite: false })); sp.userData = { x: base[0] + (rnd() - 0.5) * area[0], z: base[2] + (rnd() - 0.5) * area[2], o: rnd(), sp: 0.15 + rnd() * 0.2 }; scene.add(sp); S.push(sp); }
  return t => S.forEach(sp => { const u = (t * sp.userData.sp + sp.userData.o) % 1; sp.position.set(sp.userData.x + Math.sin(t + sp.userData.o * 9) * 0.1, base[1] + u * 1.6, sp.userData.z); sp.scale.setScalar(0.3 + u * 0.8); sp.material.opacity = 0.32 * Math.sin(u * Math.PI); });
}
// dipping machine: a chain of racks full of splints passes over a tray of red paste and lifts out with red heads
export function dipper() {
  const g = new THREE.Group(); const steel = std(0xc8ccd2, { metalness: 0.8, roughness: 0.3 });
  const tray = box(1.4, 0.12, 0.6, steel, 0, 0.7, 0); g.add(tray);
  const paste = new THREE.Mesh(new THREE.BoxGeometry(1.36, 0.02, 0.56), std(0xb8221a, { roughness: 0.35 })); paste.position.y = 0.765; g.add(paste);
  g.add(box(1.6, 0.7, 0.7, std(0x3a6a5a, { roughness: 0.5 }), 0, 0.32, 0));
  const N = 5, racks = [];
  const sticks = new THREE.InstancedMesh(new THREE.BoxGeometry(0.004, 0.09, 0.004), std(0xe8c890, { roughness: 0.8 }), N * 120);
  const heads = new THREE.InstancedMesh(new THREE.SphereGeometry(0.0045, 10, 8), std(0xc8302a, { roughness: 0.5 }), N * 120); g.add(sticks, heads);
  for (let r = 0; r < N; r++) { const rk = box(0.3, 0.025, 0.5, steel); g.add(rk); racks.push(rk); }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), one = V(1, 1, 1), p = V();
  g.update = t => { let k = 0;
    racks.forEach((rk, r) => { const u = ((t * 0.18 + r / N) % 1); const x = -1.2 + u * 2.4; const dip = Math.max(0, 1 - Math.abs(x) / 0.35); const y = 0.95 - dip * 0.12;
      rk.position.set(x, y + 0.05, 0);
      for (let i = 0; i < 10; i++) for (let j = 0; j < 12; j++) { p.set(x - 0.12 + i * 0.027, y - 0.01, -0.2 + j * 0.036); M.compose(p, q, one); sticks.setMatrixAt(k, M);
        p.y -= 0.045; const has = x > 0.05 ? 1 : 0.001; M.compose(p, q, V(has, has * 1.3, has)); heads.setMatrixAt(k, M); k++; } });
    sticks.instanceMatrix.needsUpdate = true; heads.instanceMatrix.needsUpdate = true; };
  return g;
}
