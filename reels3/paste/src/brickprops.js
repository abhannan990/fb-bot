// Props for "The Holes in Bricks Have 3 Jobs": cored + solid bricks, dial scale, balance, heat cross-sections (kiln x-ray),
// mortar pins in an x-ray wall, a brick wall, the clay extruder with core rods and the wire cutter.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { glow, textPlate, canvasTex } from './washprops.js';
export { glow, textPlate, canvasTex };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
export const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const cyl = (rt, rb, h, m, seg = 32) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.castShadow = c.receiveShadow = true; return c; };
let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
export const seed = s => { _s = s; };
export const BW = 0.215, BH = 0.065, BD = 0.1025, TERRA = 0xb4532c;
export const HOLES = [-0.06, 0, 0.06];   // hole centres along x, radius HR
export const HR = 0.016;

let _btex = null;
function brickTex() { if (_btex) return _btex; _btex = canvasTex(256, 128, (x, w, h) => { x.fillStyle = '#b4532c'; x.fillRect(0, 0, w, h); for (let i = 0; i < 2500; i++) { const r = 150 + rnd() * 60; x.fillStyle = `rgba(${r},${60 + rnd() * 30},${30 + rnd() * 20},0.35)`; x.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3); } }); return _btex; }
export const brickMat = (o = {}) => std(0xffffff, { map: brickTex(), roughness: 0.92, ...o });

// a brick (size BW x BH x BD) centred at origin, holes go top-to-bottom (Y)
export function brickGeo(holes = true) {
  const s = new THREE.Shape(); const w = BW / 2, d = BD / 2; s.moveTo(-w, -d); s.lineTo(w, -d); s.lineTo(w, d); s.lineTo(-w, d); s.lineTo(-w, -d);
  if (holes) for (const hx of HOLES) { const p = new THREE.Path(); p.absarc(hx, 0, HR, 0, Math.PI * 2, true); s.holes.push(p); }
  const g = new THREE.ExtrudeGeometry(s, { depth: BH, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.002, bevelSegments: 2, curveSegments: 24 });
  g.rotateX(-Math.PI / 2); g.translate(0, -BH / 2, 0); g.computeVertexNormals(); return g;
}
export function brick(holes = true, mat) { const m = new THREE.Mesh(brickGeo(holes), mat || brickMat()); m.castShadow = m.receiveShadow = true; return m; }

// dial scale: needle(k) 0..1 of full sweep
export function dialScale() {
  const g = new THREE.Group(); const body = box(0.3, 0.12, 0.3, std(0xd8dde4, { metalness: 0.3, roughness: 0.35 }), 0, 0.06, 0, 0.02); g.add(body);
  const pan = cyl(0.14, 0.14, 0.012, std(0xc8ccd2, { metalness: 0.8, roughness: 0.25 })); pan.position.y = 0.128; g.add(pan);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.05, 48), new THREE.MeshBasicMaterial({ map: canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#fff'; x.beginPath(); x.arc(128, 128, 126, 0, 7); x.fill(); x.strokeStyle = '#222'; x.lineWidth = 4; for (let i = 0; i <= 10; i++) { const a = Math.PI * 0.75 + i * Math.PI * 0.15; x.beginPath(); x.moveTo(128 + Math.cos(a) * 100, 128 + Math.sin(a) * 100); x.lineTo(128 + Math.cos(a) * 118, 128 + Math.sin(a) * 118); x.stroke(); } x.fillStyle = '#d02020'; x.fillRect(128 + 60, 60, 0, 0); }) }));
  face.position.set(0, 0.06, 0.151); g.add(face);
  const needle = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.042, 0.002), new THREE.MeshBasicMaterial({ color: 0xd02020 })); needle.geometry.translate(0, 0.021, 0); needle.position.set(0, 0.06, 0.153); g.add(needle);
  g.needle = k => { needle.rotation.z = Math.PI * 0.75 - k * Math.PI * 1.5; }; g.needle(0); g.pan = pan; return g;
}

// balance beam with two pans
export function balance() {
  const g = new THREE.Group(); const brass = std(0xc8a040, { metalness: 0.85, roughness: 0.25 });
  g.add(cyl(0.12, 0.14, 0.03, brass)); const post = cyl(0.015, 0.015, 0.5, brass); post.position.y = 0.26; g.add(post);
  const beam = new THREE.Group(); beam.position.y = 0.52; g.add(beam); const bar = box(0.7, 0.014, 0.02, brass); beam.add(bar);
  const pans = []; for (const x of [-0.33, 0.33]) { const hang = new THREE.Group(); hang.position.x = x; beam.add(hang); const rod = cyl(0.003, 0.003, 0.2, brass, 8); rod.position.y = -0.1; hang.add(rod); const pan = cyl(0.13, 0.11, 0.015, brass); pan.position.y = -0.2; hang.add(pan); pans.push(hang); }
  g.tilt = a => { beam.rotation.z = a; pans.forEach(p => { p.rotation.z = -a; }); }; g.pans = pans; return g;
}

// heat cross-section of a brick (x-ray kiln view): a plane BW x BD; heat(t) spreads in from the outside (and the holes)
export function heatSlice(holes = true, res = [172, 82]) {
  const [W, H] = res; const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const x = cv.getContext('2d'); const img = x.createImageData(W, H);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  // distance (in m) from each pixel to the nearest hot surface
  const dist = new Float32Array(W * H), inHole = new Uint8Array(W * H);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const px = (i / (W - 1) - 0.5) * BW, pz = (j / (H - 1) - 0.5) * BD; let d = Math.min(BW / 2 - Math.abs(px), BD / 2 - Math.abs(pz));
    if (holes) for (const hx of HOLES) { const r = Math.hypot(px - hx, pz) - HR; if (r < 0) inHole[j * W + i] = 1; d = Math.min(d, Math.max(0, r)); }
    dist[j * W + i] = d; }
  const ramp = (h) => { // 0 raw (dark grey-brown) -> 1 fired (glowing orange)
    const a = [70, 52, 44], b = [255, 120, 30]; return a.map((v, k) => v + (b[k] - v) * h); };
  const g = new THREE.Mesh(new THREE.PlaneGeometry(BW, BD), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false, transparent: true }));
  g.heat = (k) => { // k: how far the heat front has travelled (m)
    for (let p = 0; p < W * H; p++) { if (inHole[p]) { img.data[p * 4 + 3] = 0; continue; } const h = Math.max(0, Math.min(1, (k - dist[p]) / 0.008 + 0.5)); const c = ramp(h); img.data[p * 4] = c[0]; img.data[p * 4 + 1] = c[1]; img.data[p * 4 + 2] = c[2]; img.data[p * 4 + 3] = 255; }
    x.putImageData(img, 0, 0); tex.needsUpdate = true; };
  g.heat(0); return g;
}

// sunny brick wall (n courses x m bricks) facing +z, holes vertical (hidden inside)
export function wall(courses = 8, per = 6, mat) {
  const g = new THREE.Group(); const m = mat || brickMat(); const geo = brickGeo(true); const j = 0.01;
  const mortar = std(0xb8b4aa, { roughness: 1 });
  for (let c = 0; c < courses; c++) { const off = c % 2 ? (BW + j) / 2 : 0; for (let i = -1; i < per; i++) { const x = (i - (per - 1) / 2) * (BW + j) + off; if (Math.abs(x) > (per / 2) * (BW + j)) continue; const b = new THREE.Mesh(geo, m); b.position.set(x, BH / 2 + c * (BH + j), 0); b.castShadow = b.receiveShadow = true; g.add(b); } }
  const back = box(per * (BW + j) + 0.02, courses * (BH + j), BD * 0.8, mortar, 0, courses * (BH + j) / 2, 0); g.add(back);
  g.H = courses * (BH + j); g.W = per * (BW + j); return g;
}

// x-ray two-course section: bottom brick + mortar bed + top brick; pins(k) grow mortar down into the holes
export function mortarSection() {
  const g = new THREE.Group();
  const xm = (c, e, o = 0.35) => new THREE.MeshStandardMaterial({ color: c, emissive: e, emissiveIntensity: 0.7, transparent: true, opacity: o, roughness: 0.4, depthWrite: false });
  const low = brick(true, xm(0xff9a5a, 0xc04a1a)); low.position.y = BH / 2; g.add(low);
  const top = brick(true, xm(0xff9a5a, 0xc04a1a)); g.add(top);
  const bed = box(BW, 0.01, BD, xm(0xd8e8ff, 0x6a8ab8, 0.9), 0, BH + 0.005, 0); g.add(bed);
  const pins = HOLES.map(hx => { const p = cyl(HR * 0.95, HR * 0.95, 1, xm(0xe8f4ff, 0x8ab0e0, 0.95), 20); p.position.x = hx; g.add(p); return p; });
  const pinsUp = HOLES.map(hx => { const p = cyl(HR * 0.95, HR * 0.95, 1, xm(0xe8f4ff, 0x8ab0e0, 0.95), 20); p.position.x = hx; g.add(p); return p; });
  g.set = (press, k) => { top.position.y = BH + 0.01 + BH / 2 + (1 - press) * 0.06; bed.scale.y = 1; const dn = BH * 0.55 * k, up = BH * 0.4 * k;
    pins.forEach(p => { p.visible = k > 0.01; p.scale.y = Math.max(0.001, dn); p.position.y = BH - dn / 2; });
    pinsUp.forEach(p => { p.visible = k > 0.01; p.scale.y = Math.max(0.001, up); p.position.y = BH + 0.01 + up / 2; }); };
  g.set(0, 0); return g;
}

// clay extruder: hopper + barrel + die; a clay column with 3 holes comes out along +x; wire cutter frame
export function extruder() {
  const g = new THREE.Group(); const steel = std(0x5a6470, { metalness: 0.7, roughness: 0.35 }), blue = std(0x2a5ab0, { roughness: 0.45 });
  const barrel = cyl(0.2, 0.2, 0.9, blue); barrel.rotation.z = Math.PI / 2; barrel.position.set(-0.75, 0.9, 0); g.add(barrel);
  const hop = cyl(0.3, 0.12, 0.35, blue); hop.position.set(-0.95, 1.25, 0); g.add(hop);
  const clay = cyl(0.27, 0.27, 0.02, std(0x9a4a2a, { roughness: 1 })); clay.position.set(-0.95, 1.4, 0); g.add(clay);
  const die = box(0.08, 0.3, 0.32, steel, -0.27, 0.9, 0, 0.01); g.add(die);
  for (const y of [0.45, 0.2]) g.add(box(1.0, 0.04, 0.04, steel, -0.75, y, 0));
  const table = box(1.4, 0.05, 0.3, std(0x8a9098, { metalness: 0.5, roughness: 0.4 }), 0.45, 0.83, 0); g.add(table);
  for (const x of [-0.2, 1.1]) g.add(box(0.05, 0.8, 0.25, steel, x, 0.4, 0));
  // the column: cross-section = brick face with 3 holes (holes run along the extrusion axis +x); the wire slices it every BH
  const colGeo = brickGeo(true); colGeo.rotateZ(-Math.PI / 2);   // holes along x, brick length vertical
  const m = std(0xffffff, { map: brickTex(), roughness: 0.95, color: 0xc88a6a });   // wet clay = lighter
  const N = 16, pieces = []; for (let i = 0; i < N; i++) { const b = new THREE.Mesh(colGeo, m); b.castShadow = true; g.add(b); pieces.push(b); }
  const frame = new THREE.Group(); frame.add(box(0.02, 0.02, 0.2, steel, 0, 0.24, 0), box(0.02, 0.26, 0.02, steel, 0, 0.12, -0.1), box(0.02, 0.26, 0.02, steel, 0, 0.12, 0.1));
  const wire = new THREE.Mesh(new THREE.CylinderGeometry(0.0015, 0.0015, 0.2, 6), std(0x202020, { metalness: 1, roughness: 0.2 })); wire.rotation.x = Math.PI / 2; frame.add(wire); g.add(frame);
  const cutX = 0.05, y0 = 0.855 + BW / 2;
  g.update = (t) => {
    const v = 0.16, trav = t * v;
    pieces.forEach((b, i) => { const sp = trav - i * BH + BH * 6; const sx = sp < cutX + 0.23 ? sp : sp + (sp - cutX - 0.23) * 1.2; b.visible = sp > 0 && sp < 1.3; b.position.set(-0.23 + sx - BH / 2, y0, 0); });
    const cyc = (trav % BH) / BH; frame.position.set(-0.23 + cutX + 0.23 - 0.0, y0 - BW / 2 - 0.02 + (cyc < 0.5 ? (1 - cyc * 2) : (cyc - 0.5) * 2) * 0.0 + Math.abs(Math.sin(cyc * Math.PI)) * (BW + 0.04) - 0.02, 0);
    wire.position.y = 0;
    clay.position.y = 1.4 - (t * 0.01) % 0.05;
  };
  return g;
}
