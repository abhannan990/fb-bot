// Props for "Why You Have to SNAP a Glow Stick" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const steelM = () => new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
export const NEON = { green: 0x39ff6a, pink: 0xff3fb4, blue: 0x3fb8ff, orange: 0xff9a1a };

// glow stick along +y, length 0.15*s, centred. glow(k) 0 dark .. 1 bright; crack(k) breaks the inner vial; xray(on) shows the insides
export function glowStick(s = 1, col = NEON.green) {
  const g = new THREE.Group(); const L = 0.15 * s, R = 0.005 * s;
  const C = new THREE.Color(col);
  const outerM = new THREE.MeshPhysicalMaterial({ color: C.clone().lerp(new THREE.Color(0xffffff), 0.4), transparent: true, opacity: 0.6, roughness: 0.15, clearcoat: 1, emissive: C, emissiveIntensity: 0, depthWrite: false });
  const outer = new THREE.Mesh(new THREE.CapsuleGeometry(R, L - 2 * R, 8, 24), outerM); g.add(outer);
  const capM = new THREE.MeshPhysicalMaterial({ color: C.clone().multiplyScalar(0.6), roughness: 0.3, clearcoat: 0.6 });
  for (const sg of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.05, R * 1.05, R * 1.2, 20), capM); c.position.y = sg * (L / 2 - R * 0.3); g.add(c); }
  // inner glass vial (two halves so it can crack)
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.35, roughness: 0.02, clearcoat: 1, depthWrite: false });
  const liqA = new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, transparent: true, opacity: 0.55, roughness: 0.05, depthWrite: false });
  const halves = [-1, 1].map(sg => { const h = new THREE.Group(); const v = new THREE.Mesh(new THREE.CapsuleGeometry(R * 0.45, L * 0.33, 6, 16), glassM); v.position.y = sg * L * 0.2; h.add(v); const a = new THREE.Mesh(new THREE.CapsuleGeometry(R * 0.38, L * 0.31, 6, 16), liqA); a.position.y = sg * L * 0.2; h.add(a); g.add(h); return h; });
  const R_ = rng(4);
  const shards = []; for (let i = 0; i < 10; i++) { const sh = new THREE.Mesh(new THREE.TetrahedronGeometry(R * 0.25 * (0.5 + R_()), 0), glassM); sh.userData.v = new THREE.Vector3((R_() - 0.5) * 2, (R_() - 0.5) * 2, (R_() - 0.5) * 2).normalize().multiplyScalar(R * 0.5); sh.visible = false; g.add(sh); shards.push(sh); }
  const light = new THREE.PointLight(col, 0, 0.6 * s); g.add(light);
  g.glow = (k) => { outerM.emissiveIntensity = 1.6 * k; outerM.opacity = 0.6 + 0.3 * k; light.intensity = g.noLight ? 0 : 0.06 * k * s; };   // small light: big point lights next to skin overflow the bloom (black frames)
  g.crack = (k) => { halves.forEach((h, i) => { h.rotation.z = (i ? -1 : 1) * 0.08 * Math.min(1, k * 2); h.position.x = (i ? -1 : 1) * 0.0008 * s * k; }); shards.forEach((sh, i) => { sh.visible = k > 0.05; sh.position.copy(sh.userData.v).multiplyScalar(Math.min(1.5, k * 1.5)); sh.rotation.set(k * 4 + i, k * 3, i); }); };
  g.xray = (on) => { g.noLight = on; if (on) light.intensity = 0; outerM.opacity = on ? 0.18 : 0.6; halves.forEach(h => { h.visible = true; }); };
  g.glow(0); g.crack(0);
  g.L = L; g.R = R; g.outerM = outerM; g.light = light; g.halves = halves; g.col = col;
  return g;
}

// battery (to cross out)
export function battery(s = 1) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.03 * s, 0.03 * s, 0.1 * s, 32), new THREE.MeshPhysicalMaterial({ color: 0x222222, roughness: 0.3, clearcoat: 1 })); g.add(body);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0305 * s, 0.0305 * s, 0.035 * s, 32), new THREE.MeshPhysicalMaterial({ color: 0xffb21a, roughness: 0.3, clearcoat: 1 })); band.position.y = 0.032 * s; g.add(band);
  const nub = new THREE.Mesh(new THREE.CylinderGeometry(0.01 * s, 0.01 * s, 0.01 * s, 20), steelM()); nub.position.y = 0.055 * s; g.add(nub);
  return g;
}

// blowtorch flame: blue inner cone + orange outer, flickers. set(k)
export function flame(s = 1) {
  const g = new THREE.Group();
  const outer = new THREE.Mesh(new THREE.ConeGeometry(0.012 * s, 0.07 * s, 16), new THREE.MeshBasicMaterial({ color: 0xff8a1a, transparent: true, opacity: 0.7, toneMapped: false, depthWrite: false })); outer.position.y = -0.035 * s; outer.rotation.x = Math.PI; g.add(outer);
  const inner = new THREE.Mesh(new THREE.ConeGeometry(0.006 * s, 0.04 * s, 16), new THREE.MeshBasicMaterial({ color: 0x5ab8ff, toneMapped: false })); inner.position.y = -0.02 * s; inner.rotation.x = Math.PI; g.add(inner);
  const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.008 * s, 0.01 * s, 0.05 * s, 16), steelM()); nozzle.position.y = 0.025 * s; g.add(nozzle);
  const light = new THREE.PointLight(0xff9a3a, 0.1, 0.5 * s); light.position.y = -0.05 * s; g.add(light);
  g.update = (t) => { const f = 1 + 0.12 * Math.sin(t * 40) + 0.08 * Math.sin(t * 67); outer.scale.set(f, f * (1 + 0.1 * Math.sin(t * 23)), f); inner.scale.setScalar(1 + 0.06 * Math.sin(t * 50)); };
  return g;
}

// freezer: white box with a door that opens (open(k)), blue light inside, frost shelf
export function freezer(s = 1) {
  const g = new THREE.Group();
  const wM = new THREE.MeshPhysicalMaterial({ color: 0xf4f8fb, roughness: 0.3, clearcoat: 0.6 });
  const W = 0.6 * s, H = 0.8 * s, Dp = 0.55 * s, t = 0.03 * s;
  const parts = [[W, t, Dp, 0, H, 0], [W, t, Dp, 0, 0, 0], [t, H, Dp, -W / 2, H / 2, 0], [t, H, Dp, W / 2, H / 2, 0], [W, H, t, 0, H / 2, -Dp / 2]];
  parts.forEach(([a, b, c, x, y, z]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), wM); m.position.set(x, y, z); g.add(m); });
  const inside = new THREE.PointLight(0x9fe0ff, 0.6, 1.2 * s); inside.position.set(0, H * 0.8, 0); g.add(inside);
  const shelf = new THREE.Mesh(new THREE.BoxGeometry(W * 0.95, t * 0.4, Dp * 0.9), new THREE.MeshPhysicalMaterial({ color: 0xdff4ff, transparent: true, opacity: 0.6, roughness: 0.1 })); shelf.position.y = H * 0.45; g.add(shelf);
  const hinge = new THREE.Group(); hinge.position.set(-W / 2, H / 2, Dp / 2); g.add(hinge);
  const door = new THREE.Mesh(new THREE.BoxGeometry(W, H, t * 1.5), wM); door.position.set(W / 2, 0, 0); hinge.add(door);
  const handle = new THREE.Mesh(new THREE.BoxGeometry(0.02 * s, 0.25 * s, 0.03 * s), steelM()); handle.position.set(W * 0.88, 0, t * 1.5); hinge.add(handle);
  g.open = (k) => { hinge.rotation.y = -k * 1.9; };
  g.W = W; g.H = H; g.shelfY = H * 0.45;
  return g;
}

// simple molecule ball cluster that can light up: flash(k)
export function molBall(r = 0.02, col = 0xffffff, n = 3, seed = 1) {
  const g = new THREE.Group(); const R = rng(seed);
  const m = new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.3, clearcoat: 1, emissive: new THREE.Color(col), emissiveIntensity: 0 });
  for (let i = 0; i < n; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(r * (0.7 + R() * 0.4), 16, 12), m); b.position.set((R() - 0.5) * r * 2, (R() - 0.5) * r * 2, (R() - 0.5) * r * 1.5); g.add(b); }
  g.flash = (k) => { m.emissiveIntensity = 3 * k; };
  return g;
}

// stars sky dots
export function stars(n = 200, R = 8, seed = 3) {
  const r = rng(seed); const geo = new THREE.BufferGeometry(); const p = [];
  for (let i = 0; i < n; i++) { const a = r() * Math.PI * 2, e = 0.15 + r() * 1.2; p.push(Math.cos(a) * Math.cos(e) * R, Math.sin(e) * R, Math.sin(a) * Math.cos(e) * R - 2); }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.03, sizeAttenuation: true }));
}
