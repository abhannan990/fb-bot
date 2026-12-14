// Smooth sculpted cartoon heads: signed-distance shapes blended with smooth-min, polygonised by MarchingCubes.
// One seamless mesh for skull + cheeks + jaw + nose + ears (no sphere seams), vertex-coloured lips and blush.
import * as THREE from 'three';
import { MarchingCubes } from 'three/addons/objects/MarchingCubes.js';

const HALF = 0.16;               // field spans +-HALF metres around the head origin
function smin(a, b, k) { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * 0.25; }
function smax(a, b, k) { return -smin(-a, -b, k); }
function ell(px, py, pz, cx, cy, cz, rx, ry, rz) {
  const x = (px - cx) / rx, y = (py - cy) / ry, z = (pz - cz) / rz;
  const k0 = Math.sqrt(x * x + y * y + z * z);
  const x1 = x / rx, y1 = y / ry, z1 = z / rz;
  const k1 = Math.sqrt(x1 * x1 + y1 * y1 + z1 * z1);
  return k0 < 1e-6 ? -Math.min(rx, ry, rz) : k0 * (k0 - 1) / k1;
}

// shape presets
export const HEADS = {
  boy:   { skull: [0.096, 0.1, 0.098], face: [0.082, 0.056, 0.072], cheek: 0.04, chin: [0.036, 0.024, 0.03], nose: [0.019, 0.016, 0.018], jawW: 0.066, jawH: 0.034 },
  girl:  { skull: [0.094, 0.1, 0.096], face: [0.078, 0.054, 0.07], cheek: 0.038, chin: [0.032, 0.022, 0.028], nose: [0.015, 0.013, 0.015], jawW: 0.062, jawH: 0.032 },
  woman: { skull: [0.09, 0.104, 0.096], face: [0.074, 0.058, 0.07], cheek: 0.034, chin: [0.03, 0.026, 0.03], nose: [0.016, 0.016, 0.019], jawW: 0.058, jawH: 0.036 },
  man:   { skull: [0.092, 0.104, 0.098], face: [0.08, 0.064, 0.074], cheek: 0.034, chin: [0.042, 0.032, 0.034], nose: [0.019, 0.019, 0.022], jawW: 0.068, jawH: 0.04 },
};

export function sdfHead(kind, skinHex, lipHex, res = 64) {
  const S = HEADS[kind] || HEADS.man;
  const mat = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.48, sheen: 0.8, sheenColor: new THREE.Color(0xffb8a0), sheenRoughness: 0.45, clearcoat: 0.15, clearcoatRoughness: 0.5 });
  const mc = new MarchingCubes(res, mat, false, true, 300000);
  mc.isolation = 0; mc.scale.setScalar(HALF); mc.castShadow = mc.receiveShadow = true;
  const skin = new THREE.Color(skinHex), lip = new THREE.Color(lipHex), blush = skin.clone().lerp(new THREE.Color(0xff6f6f), 0.35);
  // smooth blend to a slightly warmer/darker tone in creases (cheap fake SSS)
  const crease = skin.clone().multiplyScalar(0.86).lerp(new THREE.Color(0xc04040), 0.08);
  let lastKey = '';
  function sdf(x, y, z, f) {
    const jaw = f.jaw || 0, smile = f.smile || 0, puff = f.puff || 0;
    let d = ell(x, y, z, 0, 0.1, 0, ...S.skull);
    d = smin(d, ell(x, y, z, 0, 0.056, 0.024, ...S.face), 0.035);
    const cy = 0.058 + Math.max(0, smile) * 0.006, cr = S.cheek * (1 + puff * 0.55);
    for (const s of [-1, 1]) d = smin(d, ell(x, y, z, s * (0.042 + puff * 0.01), cy, 0.05 + puff * 0.01, cr, cr * 0.9, cr * 0.85), 0.03);
    // jaw + chin rotate open around the jaw hinge
    const ry = y + jaw * 0.014, rz = z - jaw * 0.004;   // jaw + chin drop as one piece (smooth union keeps it seamless)
    d = smin(d, ell(x, ry, rz, 0, 0.02, 0.03, S.jawW, S.jawH, 0.06), 0.03);
    d = smin(d, ell(x, ry, rz, 0, -0.002, 0.066, ...S.chin), 0.025);
    // nose bridge + tip + nostrils
    d = smin(d, ell(x, y, z, 0, 0.09, 0.09, 0.011, 0.022, 0.012), 0.012);
    d = smin(d, ell(x, y, z, 0, 0.072, 0.103, ...S.nose), 0.014);
    for (const s of [-1, 1]) d = smin(d, ell(x, y, z, s * 0.012, 0.064, 0.094, 0.009, 0.007, 0.008), 0.006);
    // ears
    for (const s of [-1, 1]) d = smin(d, ell(x, y, z, s * 0.088, 0.092, -0.008, 0.012, 0.026, 0.018), 0.012);
    // brow ridge
    d = smin(d, ell(x, y, z, 0, 0.132, 0.07, 0.07, 0.018, 0.026), 0.02);
    // eye sockets (soft)
    for (const s of [-1, 1]) d = smax(d, -ell(x, y, z, s * 0.037, 0.112, 0.094, 0.022, 0.019, 0.013), 0.012);
    // mouth: a soft opening that grows with the jaw (dark cavity mesh sits behind it)
    const mw = 0.022 * (1 + Math.max(0, smile) * 0.3) - (f.o || 0) * 0.006, mh = 0.002 + jaw * 0.02;
    const my = 0.034 - jaw * 0.008 + (x / 0.022) ** 2 * smile * 0.006;
    d = smax(d, -ell(x, y, z, 0, my, 0.1, mw, mh, 0.02), 0.006);
    return d;
  }
  function colour(x, y, z, f, out) {
    out.copy(skin);
    const smile = f.smile || 0, jaw = f.jaw || 0;
    const my = 0.034 - jaw * 0.008 + (x / 0.022) ** 2 * smile * 0.006;
    const lw = 0.024 * (1 + Math.max(0, smile) * 0.3);
    if (z > 0.075 && Math.abs(x) < lw) {
      const up = y - my, lo = my - y;
      const upper = up > 0 && up < 0.008, lower = lo > 0 && lo < 0.012 + jaw * 0.01;
      if (upper || lower) out.lerp(lip, 0.85 * (1 - Math.max(0, (Math.abs(x) / lw - 0.75) * 4)));
    }
    for (const s of [-1, 1]) { const dd = Math.hypot(x - s * 0.05, y - 0.064, z - 0.07); if (dd < 0.03) out.lerp(blush, (1 - dd / 0.03) * 0.5); }
    // eye socket shadow tint
    for (const s of [-1, 1]) { const dd = Math.hypot(x - s * 0.037, y - 0.112, z - 0.085); if (dd < 0.03) out.lerp(crease, (1 - dd / 0.03) * 0.5); }
  }
  const col = new THREE.Color();
  function build(f = {}) {
    const key = ['jaw', 'smile', 'puff', 'o'].map(k => (f[k] || 0).toFixed(2)).join();
    if (key === lastKey) return; lastKey = key;
    const n = mc.size, fld = mc.field, pal = mc.palette;
    for (let k = 0; k < n; k++) {
      const z = (k - n / 2) / (n / 2) * HALF;
      for (let j = 0; j < n; j++) {
        const y = (j - n / 2) / (n / 2) * HALF + 0.07;    // field centred a bit above the head origin
        for (let i = 0; i < n; i++) {
          const x = (i - n / 2) / (n / 2) * HALF;
          const idx = i + j * n + k * n * n;
          const d = sdf(x, y, z, f);
          fld[idx] = -d * 400;                         // inside positive; surface at 0
          if (d < 0.01 && d > -0.01) { colour(x, y, z, f, col); pal[idx * 3] = col.r; pal[idx * 3 + 1] = col.g; pal[idx * 3 + 2] = col.b; }
        }
      }
    }
    mc.update();
  }
  mc.position.y = 0.07;
  mc.build = build;
  build({});
  return mc;
}

// smooth hair caps from blended blobs; blobs = [[x,y,z, rx,ry,rz], ...]; cut = optional face-opening ellipsoid
export function sdfHair(blobs, hex, { cut = null, res = 96, k = 0.02 } = {}) {
  const mat = new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.42, sheen: 1, sheenColor: new THREE.Color(hex).offsetHSL(0, 0, 0.25), sheenRoughness: 0.3, clearcoat: 0.25, clearcoatRoughness: 0.35 });
  const mc = new MarchingCubes(res, mat, false, false, 300000);
  mc.isolation = 0; mc.scale.setScalar(HALF + 0.02); mc.castShadow = true;
  const n = mc.size, H = HALF + 0.02;
  for (let kk = 0; kk < n; kk++) for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = (i - n / 2) / (n / 2) * H, y = (j - n / 2) / (n / 2) * H + 0.07, z = (kk - n / 2) / (n / 2) * H;
    let d = 1;
    for (const b of blobs) d = smin(d, ell(x, y, z, ...b), k);
    if (cut) d = smax(d, -ell(x, y, z, ...cut), 0.012);
    // strand grooves: shallow ridges running back over the head
    d += 0.001 * Math.sin(Math.atan2(x, z) * 24 + y * 30);
    mc.field[i + j * n + kk * n * n] = -d * 400;
  }
  mc.update(); mc.position.y = 0.07;
  return mc;
}

export const HAIR = {
  tousled: { blobs: [[0, 0.135, -0.01, 0.1, 0.085, 0.108], [0, 0.2, 0.02, 0.07, 0.035, 0.07], [-0.05, 0.19, 0.03, 0.04, 0.03, 0.05], [0.05, 0.19, 0.035, 0.045, 0.03, 0.05], [0.01, 0.18, 0.075, 0.06, 0.025, 0.035], [-0.07, 0.15, 0.02, 0.035, 0.05, 0.05], [0.07, 0.15, 0.02, 0.035, 0.05, 0.05], [0, 0.11, -0.06, 0.08, 0.07, 0.05]],
             cut: [0, 0.07, 0.09, 0.085, 0.085, 0.085] },
  bob:     { blobs: [[0, 0.13, -0.012, 0.102, 0.098, 0.108], [0.03, 0.2, 0.04, 0.07, 0.03, 0.06], [-0.07, 0.07, 0.0, 0.045, 0.085, 0.07], [0.07, 0.07, 0.0, 0.045, 0.085, 0.07], [0, 0.06, -0.05, 0.09, 0.09, 0.06], [-0.04, 0.17, 0.07, 0.05, 0.03, 0.03]],
             cut: [0, 0.055, 0.1, 0.07, 0.085, 0.09] },
  short:   { blobs: [[0, 0.135, -0.012, 0.096, 0.085, 0.104], [0.01, 0.195, 0.03, 0.06, 0.025, 0.06]], cut: [0, 0.065, 0.095, 0.085, 0.09, 0.09] },
  spiky:   { blobs: [[0, 0.135, -0.012, 0.097, 0.086, 0.104], [0, 0.19, 0.03, 0.03, 0.04, 0.03], [-0.045, 0.185, 0.0, 0.028, 0.038, 0.028], [0.045, 0.185, 0.0, 0.028, 0.038, 0.028], [-0.02, 0.19, -0.045, 0.03, 0.036, 0.03], [0.03, 0.188, -0.05, 0.028, 0.036, 0.028], [0.0, 0.18, 0.07, 0.035, 0.03, 0.025]],
             cut: [0, 0.065, 0.095, 0.085, 0.09, 0.09] },
  bun:     { blobs: [[0, 0.135, -0.012, 0.098, 0.09, 0.105], [0, 0.2, -0.075, 0.045, 0.042, 0.042]], cut: [0, 0.065, 0.095, 0.085, 0.09, 0.09] },
};
