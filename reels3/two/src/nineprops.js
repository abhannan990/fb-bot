// Props for "Why Do Prices End in .99?" — price tags, dress + rack, catalog, sales chart, brain, big digits, register, shop
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const metal = (color = 0xc8ccd2, r = 0.25) => phys(color, { metalness: 0.9, roughness: r });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };

// ---------- swing price tag with string; setText swaps the price (with a flip) ----------
function tagTex(text, bg = '#fff7e0', fg = '#d8262a') {
  return canvasTex(512, 300, (c, w, h) => {
    c.fillStyle = bg; c.beginPath(); c.moveTo(60, 0); c.lineTo(w, 0); c.lineTo(w, h); c.lineTo(60, h); c.lineTo(0, h / 2); c.closePath(); c.fill();
    c.fillStyle = '#333'; c.beginPath(); c.arc(50, h / 2, 16, 0, 7); c.fill();
    c.fillStyle = fg; c.font = `900 ${text.length > 5 ? 130 : 150}px Lab`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, w / 2 + 30, h / 2 + 8);
  });
}
export function priceTag(text = '$34', w = 0.16) {
  const g = new THREE.Group(); const h = w * 300 / 512;
  const pivot = new THREE.Group(); g.add(pivot);
  const mats = {};
  const mat = new THREE.MeshStandardMaterial({ map: tagTex(text), roughness: 0.7, side: THREE.DoubleSide, transparent: true, alphaTest: 0.5 });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.x = w / 2; pivot.add(m);
  const str = new THREE.Mesh(new THREE.CylinderGeometry(0.0015, 0.0015, 0.08, 6), std(0xd8262a)); str.rotation.z = Math.PI / 2; str.position.x = -0.04; g.add(str);
  let cur = text;
  g.setText = (t, fg) => { if (t === cur) return; cur = t; const k = t + (fg || ''); mats[k] = mats[k] || tagTex(t, '#fff7e0', fg || '#d8262a'); mat.map = mats[k]; mat.needsUpdate = true; };
  g.flip = v => { pivot.rotation.y = v * Math.PI * 2; };
  g.swing = t => { pivot.rotation.z = Math.sin(t * 3) * 0.12; };
  return g;
}

// ---------- dress on a hanger ----------
export function dress(color = 0xe8392b) {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; const r = u < 0.35 ? 0.09 + u * 0.05 : u < 0.45 ? 0.1 - (u - 0.35) * 0.3 : 0.07 + (u - 0.45) * 0.42; pts.push(new THREE.Vector2(r, -u * 0.75)); }
  const geo = new THREE.LatheGeometry(pts, 40); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < -0.4) { const a = Math.atan2(p.getZ(i), p.getX(i)); const f = 1 + 0.06 * Math.sin(a * 9) * (-y - 0.4) * 3; p.setX(i, p.getX(i) * f); p.setZ(i, p.getZ(i) * f * 0.8); } else { p.setZ(i, p.getZ(i) * 0.6); } }
  geo.computeVertexNormals();
  const dots = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#' + color.toString(16).padStart(6, '0'); c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(255,255,255,0.85)'; for (let y = 0; y < h; y += 42) for (let x = (y / 42) % 2 * 21; x < w; x += 42) { c.beginPath(); c.arc(x, y, 7, 0, 7); c.fill(); } });
  dots.wrapS = dots.wrapT = THREE.RepeatWrapping; dots.repeat.set(4, 3);
  const body = new THREE.Mesh(geo, std(0xffffff, { map: dots, roughness: 0.75, side: THREE.DoubleSide })); g.add(body);
  for (const s of [-1, 1]) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.12, 8), body.material); st.position.set(s * 0.06, 0.03, 0); st.rotation.z = s * 0.2; g.add(st); }
  const hook = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.004, 8, 20, Math.PI * 1.4), metal()); hook.position.y = 0.16; g.add(hook);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.26, 8), std(0x8a5a2a)); bar.rotation.z = Math.PI / 2; bar.position.y = 0.1; g.add(bar);
  for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.11, 8), std(0x8a5a2a)); a.position.set(s * 0.05, 0.125, 0); a.rotation.z = s * 1.0; g.add(a); }
  shadowAll(g); g.tagAt = new THREE.Vector3(0.09, -0.02, 0.05); return g;
}
export function rack(n = 5, seed = 1) {
  const g = new THREE.Group(); const R = rng(seed);
  const m = metal(0xd8dce2);
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.4, 12), m); rail.rotation.z = Math.PI / 2; rail.position.y = 1.55; g.add(rail);
  for (const x of [-0.7, 0.7]) { g.add(box(0.025, 1.55, 0.025, m, x, 0.775, 0)); g.add(box(0.025, 0.025, 0.5, m, x, 0.02, 0)); }
  const cols = [0x2bb3a0, 0xf2c230, 0x1d6fe0, 0x8a4ab0, 0xf27a2a, 0x3aa64a];
  for (let i = 0; i < n; i++) { const d = dress(cols[i % cols.length]); d.position.set(-0.55 + i * (1.1 / Math.max(1, n - 1)), 1.43, 0); d.rotation.y = Math.PI / 2 + (R() - 0.5) * 0.3; d.scale.setScalar(0.95); g.add(d); }
  shadowAll(g); return g;
}

// ---------- catalog (open book with dress photo + price) ----------
export function catalog() {
  const g = new THREE.Group();
  const page = t => new THREE.MeshStandardMaterial({ map: t, roughness: 0.8, side: THREE.DoubleSide });
  const left = canvasTex(512, 680, (c, w, h) => { c.fillStyle = '#fbfaf5'; c.fillRect(0, 0, w, h); c.fillStyle = '#d8262a'; c.font = '900 56px Lab'; c.fillText('SPRING', 40, 90); c.fillStyle = '#ddd'; for (let i = 0; i < 9; i++) c.fillRect(40, 150 + i * 50, w - 80, 16); });
  const right = canvasTex(512, 680, (c, w, h) => { c.fillStyle = '#fbfaf5'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffd9d0'; c.fillRect(60, 60, w - 120, 420);
    c.fillStyle = '#e8392b'; c.beginPath(); c.moveTo(w / 2 - 50, 120); c.lineTo(w / 2 + 50, 120); c.lineTo(w / 2 + 130, 440); c.lineTo(w / 2 - 130, 440); c.closePath(); c.fill();
    c.fillStyle = '#333'; c.font = '900 44px Lab'; c.fillText('Dress No. 7', 70, 550); c.fillStyle = '#d8262a'; c.font = '900 72px Lab'; c.fillText('$39', 70, 640); });
  const L = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), page(left)); L.position.x = -0.105; L.rotation.y = 0.12; g.add(L);
  const Rm = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), page(right)); Rm.position.x = 0.105; Rm.rotation.y = -0.12; g.add(Rm);
  const cover = box(0.44, 0.29, 0.01, std(0x1d3a70), 0, 0, -0.012); g.add(cover);
  shadowAll(g); return g;
}

// ---------- sales chart: 3 bars with price tags under them ----------
export function salesChart() {
  const g = new THREE.Group();
  const base = box(1.1, 0.04, 0.3, std(0x2a3346), 0, 0.02, 0); g.add(base);
  const bars = [], labels = [];
  [['$34', 0x8aa0c0], ['$39', 0x29e07a], ['$44', 0x8aa0c0]].forEach(([t, c], i) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.22, 1, 0.2), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 0.25, roughness: 0.4 }));
    b.position.set(-0.34 + i * 0.34, 0.04, 0); g.add(b); bars.push(b);
    const l = textPlate(t, 0.24, 0.09, '#fff', '#d8262a'); l.position.set(-0.34 + i * 0.34, -0.06, 0.12); g.add(l); labels.push(l);
  });
  g.set = (i, h) => { const b = bars[i]; const v = Math.max(0.001, h); b.scale.y = v; b.position.y = 0.04 + v / 2; };
  [0, 1, 2].forEach(i => g.set(i, 0));
  g.bars = bars; g.labels = labels; shadowAll(g); return g;
}

// ---------- glowing brain ----------
export function brain() {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xff9ab8, emissive: 0xff5a8a, emissiveIntensity: 0.6, roughness: 0.35, clearcoat: 1 });
  for (const s of [-1, 1]) {
    const geo = new THREE.SphereGeometry(0.06, 48, 32), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i); const n = 1 + 0.07 * Math.sin(v.x * 160 + v.y * 90) * Math.sin(v.z * 150 - v.y * 70); p.setXYZ(i, v.x * n * 0.85, v.y * n * 0.8, v.z * n * 1.15); }
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat); m.position.x = s * 0.042; g.add(m);
  }
  g.set = k => { mat.emissiveIntensity = 0.15 + 0.9 * k; };
  return g;
}

// ---------- big glowing digits "4.99" (each char its own plane so we can scale / glow them) ----------
export function bigPrice(text = '$4.99', h = 0.3, colors = {}) {
  const g = new THREE.Group(); const chars = [];
  let x = 0; const ws = [...text].map(ch => (ch === '.' ? 0.35 : ch === '$' ? 0.6 : 0.62) * h);
  const total = ws.reduce((a, b) => a + b, 0); x = -total / 2;
  [...text].forEach((ch, i) => {
    const t = canvasTex(256, 384, (c, w, hh) => { c.fillStyle = colors[i] || '#ffffff'; c.font = '900 330px Lab'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(ch, w / 2, hh / 2 + 20); });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(h * 256 / 384, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false }));
    m.position.x = x + ws[i] / 2; g.add(m); chars.push(m); x += ws[i];
  });
  g.chars = chars; return g;
}

// ---------- vintage cash register ----------
export function register() {
  const g = new THREE.Group();
  const brass = metal(0xc8a040, 0.3);
  const body = box(0.5, 0.28, 0.36, brass, 0, 0.14, 0); g.add(body);
  const top = box(0.36, 0.2, 0.06, brass, 0, 0.38, -0.08); g.add(top);
  const win = textPlate('$0.99', 0.26, 0.09, '#111', '#fff7e0'); win.position.set(0, 0.4, -0.048); g.add(win);
  const keys = []; for (let r = 0; r < 3; r++) for (let c = 0; c < 6; c++) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.03, 16), phys(0xfaf6ea)); k.position.set(-0.17 + c * 0.068, 0.3 + r * 0.0, 0.05 + r * 0.05); k.rotation.x = 0.5; g.add(k); keys.push(k); }
  const drawer = box(0.46, 0.08, 0.34, phys(0x6a4020), 0, 0.04, 0.03); g.add(drawer);
  const crank = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.008, 8, 20), brass); crank.rotation.y = Math.PI / 2; crank.position.set(0.27, 0.15, 0); g.add(crank);
  shadowAll(g); g.drawer = drawer; g.keys = keys; g.win = win; return g;
}
// shop shelf with tagged goods (jars, boxes)
export function shopShelf(seed = 2, prices = ['$0.99', '$4.99', '$1.99', '$9.99']) {
  const g = new THREE.Group(); const R = rng(seed);
  const wood = std(0x7a4a2a, { roughness: 0.7 });
  g.add(box(1.6, 1.5, 0.05, std(0x5a3418), 0, 0.75, -0.2));
  for (const y of [0.35, 0.8, 1.25]) g.add(box(1.6, 0.03, 0.35, wood, 0, y, -0.02));
  const cols = [0xd8262a, 0x1d6fe0, 0xf2c230, 0x2f8a4a, 0xf27a2a];
  const tags = [];
  [0.35, 0.8, 1.25].forEach((y, r) => { for (let i = 0; i < 4; i++) {
    const jar = R() > 0.5;
    const m = jar ? new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.2, 20), phys(cols[(i + r) % 5], { roughness: 0.3 })) : new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.24, 0.1), std(cols[(i + r * 2) % 5]));
    m.position.set(-0.6 + i * 0.4, y + (jar ? 0.115 : 0.135), 0); g.add(m);
    const tg = textPlate(prices[(i + r) % prices.length], 0.13, 0.05, '#d8262a', '#fff7e0'); tg.position.set(-0.6 + i * 0.4, y - 0.025, 0.16); g.add(tg); tags.push(tg);
  } });
  shadowAll(g); g.tags = tags; return g;
}
export function shoppingBag(color = 0xf2c230) {
  const g = new THREE.Group();
  g.add(box(0.26, 0.3, 0.12, std(color, { roughness: 0.9 }), 0, 0.15, 0));
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.006, 8, 20, Math.PI), std(0x333333)); h.position.y = 0.3; g.add(h);
  shadowAll(g); return g;
}
export { glow };
