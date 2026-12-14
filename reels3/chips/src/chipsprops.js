// Props for "Why Chip Bags Are Half Air" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const steelM = () => new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
export const chipMat = () => new THREE.MeshPhysicalMaterial({ color: 0xe89a1c, roughness: 0.45, clearcoat: 0.6, clearcoatRoughness: 0.3, sheen: 0.5, sheenColor: new THREE.Color(0xffe08a) });

function bagTex() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512; const c = cv.getContext('2d');
  c.fillStyle = '#ffcc00'; c.fillRect(0, 0, 512, 512);
  c.fillStyle = '#e4002b'; c.beginPath(); c.moveTo(0, 300); c.bezierCurveTo(170, 230, 340, 380, 512, 290); c.lineTo(512, 400); c.bezierCurveTo(340, 480, 170, 340, 0, 410); c.fill();
  c.fillStyle = '#e4002b'; c.font = 'italic 900 120px sans-serif'; c.textAlign = 'center'; c.fillText('CRUNCH', 256, 190);
  c.fillStyle = '#ffffff'; c.font = '900 44px sans-serif'; c.fillText('POTATO CHIPS', 256, 375);
  c.fillStyle = '#f2b640'; for (const [x, y, r] of [[120, 460, 34], [250, 470, 40], [380, 458, 34]]) { c.beginPath(); c.ellipse(x, y, r, r * 0.7, 0.2, 0, 7); c.fill(); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// puffy pillow bag, height ~0.3*s, origin at centre. puff(k) 0 flat .. 1 full; open(k) peels the top seal
export function chipBag(s = 1) {
  const g = new THREE.Group(); const W = 0.22 * s, H = 0.3 * s, T = 0.11 * s;
  const geo = new THREE.BoxGeometry(W, H, T, 24, 32, 12); const base = geo.attributes.position.array.slice();
  const mat = new THREE.MeshPhysicalMaterial({ map: bagTex(), metalness: 0.35, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.15 });
  const body = new THREE.Mesh(geo, mat); body.castShadow = body.receiveShadow = true; g.add(body);
  const sealM = new THREE.MeshPhysicalMaterial({ color: 0xe4002b, metalness: 0.4, roughness: 0.3 });
  const top = new THREE.Mesh(new THREE.BoxGeometry(W * 1.02, H * 0.07, T * 0.08), sealM); top.position.y = H / 2 + H * 0.02; g.add(top);
  const bot = top.clone(); bot.position.y = -H / 2 - H * 0.02; g.add(bot);
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(W * 0.8, T * 0.6), new THREE.MeshBasicMaterial({ color: 0x1a0e04 })); hole.rotation.x = -Math.PI / 2; hole.position.y = H / 2 - 0.001; hole.visible = false; g.add(hole);
  let P = 1;
  g.puff = (k) => {
    P = k; const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2];
      const ey = 1 - Math.pow(Math.abs(y) / (H / 2), 2.2), ex = 1 - Math.pow(Math.abs(x) / (W / 2), 4) * 0.35;   // pinched at the seals
      const zz = z * (0.12 + 0.88 * k) * Math.max(0.04, ey) * ex;
      p.setXYZ(i, x * (1 - 0.04 * k * ey), y, zz);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  g.open = (k) => { top.position.y = H / 2 + H * 0.02 + k * 0.1 * s; top.rotation.z = k * 1.2; top.visible = k < 0.95; hole.visible = k > 0.3; };
  g.puff(1);
  g.W = W; g.H = H; g.T = T; g.body = body; g.mat = mat;
  return g;
}

// one wavy chip (radius r). stale(k) greys it
export function chip(r = 0.03, seed = 1) {
  const R = rng(seed);
  const geo = new THREE.CircleGeometry(r, 28, 0, Math.PI * 2); const p = geo.attributes.position;
  const ph = R() * 6, ax = 0.6 + R() * 0.6;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), d = Math.hypot(x, y) / r, a = Math.atan2(y, x);
    const rr = 1 + 0.08 * Math.sin(a * 5 + ph);                                   // ragged outline
    p.setXYZ(i, x * rr, y * rr, (x * x * ax - y * y) / r * 0.35 + Math.sin(d * 7 + ph) * r * 0.03);   // saddle curl + ripples
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, chipMat()); m.material.side = THREE.DoubleSide; m.castShadow = true;
  const fresh = new THREE.Color(0xe89a1c), old = new THREE.Color(0x8c8a6a);
  m.stale = (k) => { m.material.color.copy(fresh).lerp(old, k); m.material.clearcoat = 0.6 * (1 - k); m.material.roughness = 0.45 + 0.4 * k; };
  return m;
}

// gas molecule: 2 spheres. N2 blue, O2 red
export function mol(kind = 'N2', r = 0.02) {
  const g = new THREE.Group();
  const col = kind === 'N2' ? 0x3b7bff : 0xff3348, em = kind === 'N2' ? 0x0a2a80 : 0x500010;
  const m = new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.25, clearcoat: 1, emissive: em, emissiveIntensity: 0.5 });
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), m); b.position.x = s * r * 0.75; g.add(b); }
  // simple face so molecules can "act"
  const eyeM = new THREE.MeshBasicMaterial({ color: 0x111111 });
  const eyes = [-1, 1].map(s => { const e = new THREE.Mesh(new THREE.SphereGeometry(r * 0.16, 10, 8), eyeM); e.position.set(s * r * 0.35, r * 0.2, r * 0.92); g.add(e); return e; });
  const mouth = new THREE.Mesh(new THREE.TorusGeometry(r * 0.25, r * 0.06, 6, 16, Math.PI), eyeM); mouth.position.set(0, -r * 0.2, r * 0.9); mouth.rotation.z = Math.PI; g.add(mouth);
  g.mood = (k) => { mouth.rotation.z = k >= 0 ? Math.PI : 0; mouth.position.y = (k >= 0 ? -0.2 : -0.35) * r; mouth.scale.set(1, 0.4 + Math.abs(k), 1); eyes.forEach(e => e.scale.y = k < -0.5 ? 0.5 : 1); };
  g.mood(0.5);
  return g;
}

// fryer: long steel trough with rippling amber oil (length L along x). update(t)
export function fryer(L = 3, w = 0.6) {
  const g = new THREE.Group();
  const tub = new THREE.Mesh(new THREE.BoxGeometry(L, 0.25, w), new THREE.MeshStandardMaterial({ color: 0x6a7380, metalness: 0.7, roughness: 0.4 })); tub.position.y = 0.125; tub.castShadow = true; g.add(tub);
  const geo = new THREE.PlaneGeometry(L * 0.98, w * 0.9, 80, 16); const base = geo.attributes.position.array.slice();
  const oil = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xb8650a, roughness: 0.25, metalness: 0.1, emissive: 0x3a1600, emissiveIntensity: 0.5 }));
  oil.rotation.x = -Math.PI / 2; oil.position.y = 0.251; g.add(oil);
  g.update = (t) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; p.setZ(i, Math.sin(x * 9 - t * 5) * 0.004 + Math.sin(y * 20 + t * 7 + x * 3) * 0.003); } p.needsUpdate = true; geo.computeVertexNormals(); };
  g.oilY = 0.255;
  return g;
}

// multihead weigher: ring of buckets around a central cone; open(i, k) drops bucket i
export function weigher(n = 12, R = 0.35) {
  const g = new THREE.Group();
  const cone = new THREE.Mesh(new THREE.ConeGeometry(R * 0.7, R * 0.6, 48), steelM()); cone.position.y = R * 0.75; g.add(cone);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.55, R * 0.4, R * 0.5, 48), steelM()); drum.position.y = R * 0.2; g.add(drum);
  const chute = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.4, R * 0.12, R * 0.7, 48, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xc9d1da, metalness: 1, roughness: 0.3, side: THREE.DoubleSide })); chute.position.y = -R * 0.4; g.add(chute);
  const flaps = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, b = new THREE.Group(); b.position.set(Math.cos(a) * R, R * 0.3, Math.sin(a) * R); b.rotation.y = -a; g.add(b);
    const bucket = new THREE.Mesh(new THREE.BoxGeometry(R * 0.22, R * 0.3, R * 0.2), new THREE.MeshPhysicalMaterial({ color: i % 2 ? 0xd9e0e8 : 0xc4ccd4, metalness: 1, roughness: 0.3 })); b.add(bucket);
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(R * 0.06, R * 0.04, R * 0.02), new THREE.MeshBasicMaterial({ color: 0x22ff66, toneMapped: false })); lamp.position.set(R * 0.11, R * 0.1, 0); b.add(lamp);
    flaps.push([b, lamp]);
  }
  g.light = (i, on) => { flaps[i][1].material.color.set(on ? 0xffd21a : 0x22ff66); };
  g.R = R;
  return g;
}

// vertical bagger: film tube, gas nozzle, sealing jaws. jaws(k) 0 open .. 1 closed
export function bagger(s = 1) {
  const g = new THREE.Group();
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.5 * s, 0.06 * s, 0.4 * s), steelM()); frame.position.y = 0.62 * s; g.add(frame);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.06 * s, 0.06 * s, 0.4 * s, 32), new THREE.MeshPhysicalMaterial({ color: 0xffcc00, metalness: 0.3, roughness: 0.3, clearcoat: 1 })); tube.position.y = 0.42 * s; g.add(tube);
  const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * s, 0.012 * s, 0.5 * s, 16), new THREE.MeshPhysicalMaterial({ color: 0x3b7bff, roughness: 0.3, clearcoat: 1 })); nozzle.position.set(0.08 * s, 0.4 * s, 0.05 * s); g.add(nozzle);
  const jawM = new THREE.MeshPhysicalMaterial({ color: 0xe4002b, roughness: 0.35, clearcoat: 0.6 });
  const jaws = [-1, 1].map(sg => { const j = new THREE.Mesh(new THREE.BoxGeometry(0.3 * s, 0.03 * s, 0.05 * s), jawM); j.position.set(0, 0.2 * s, sg * 0.12 * s); g.add(j); return [j, sg]; });
  g.jaws = (k) => jaws.forEach(([j, sg]) => { j.position.z = sg * (0.12 - 0.09 * k) * s; });
  g.nozzleTip = V3(0.08 * s, 0.15 * s, 0.05 * s);
  return g;
}
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// box truck
export function truck(s = 1) {
  const g = new THREE.Group();
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.2 * s, 0.6 * s, 0.55 * s), new THREE.MeshPhysicalMaterial({ map: bagTex(), roughness: 0.4, clearcoat: 0.5 })); box.position.set(-0.15 * s, 0.55 * s, 0); box.castShadow = true; g.add(box);
  const cab = new THREE.Mesh(new THREE.BoxGeometry(0.4 * s, 0.45 * s, 0.53 * s), new THREE.MeshPhysicalMaterial({ color: 0x1f5fd6, roughness: 0.3, clearcoat: 1 })); cab.position.set(0.65 * s, 0.47 * s, 0); cab.castShadow = true; g.add(cab);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(0.3 * s, 0.18 * s), new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.05, metalness: 0.3 })); glass.position.set(0.851 * s, 0.56 * s, 0); glass.rotation.y = Math.PI / 2; g.add(glass);
  const tireM = new THREE.MeshStandardMaterial({ color: 0x1b1b1d, roughness: 0.8 });
  const wheels = [];
  for (const x of [-0.5, 0.0, 0.62]) for (const z of [-1, 1]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.13 * s, 0.13 * s, 0.08 * s, 24), tireM); w.rotation.x = Math.PI / 2; w.position.set(x * s, 0.13 * s, z * 0.27 * s); g.add(w); wheels.push(w); }
  g.roll = (a) => wheels.forEach(w => { w.rotation.y = a; });
  return g;
}

// big "78%" style pie of air: ring segments (k fill)
export function airPie(r = 0.3) {
  const g = new THREE.Group();
  const n2 = new THREE.Mesh(new THREE.RingGeometry(r * 0.55, r, 64, 1, Math.PI / 2, Math.PI * 2 * 0.78), new THREE.MeshBasicMaterial({ color: 0x3b7bff, toneMapped: false, side: THREE.DoubleSide })); g.add(n2);
  const rest = new THREE.Mesh(new THREE.RingGeometry(r * 0.55, r, 64, 1, Math.PI / 2 + Math.PI * 2 * 0.78, Math.PI * 2 * 0.22), new THREE.MeshBasicMaterial({ color: 0xff3348, toneMapped: false, side: THREE.DoubleSide })); g.add(rest);
  g.set = (k) => { g.scale.setScalar(Math.max(0.001, k)); g.rotation.z = (1 - k) * 1.5; };
  return g;
}
