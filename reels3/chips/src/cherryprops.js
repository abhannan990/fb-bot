// Props for "How Do They Get Liquid Inside a Chocolate Cherry?" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const CHOC = 0x3d1d0e, CHERRY = 0xc4001f, SYRUP = 0xd0102e, FONDANT = 0xfff6ec;
export const chocMat = () => new THREE.MeshPhysicalMaterial({ color: CHOC, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.15, sheen: 0.3, sheenColor: new THREE.Color(0x8a4a20) });
export const cherryMat = () => new THREE.MeshPhysicalMaterial({ color: CHERRY, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x400008, emissiveIntensity: 0.3 });
export const fondantMat = () => new THREE.MeshPhysicalMaterial({ color: FONDANT, roughness: 0.55, sheen: 0.8, sheenColor: new THREE.Color(0xffffff), clearcoat: 0.2 });
export const syrupMat = (op = 0.88) => new THREE.MeshPhysicalMaterial({ color: SYRUP, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, emissive: 0x7a0010, emissiveIntensity: 0.45, transparent: true, opacity: op });

// lumpy sphere (organic, not a perfect ball)
export function blob(r, seed = 1, lump = 0.06, mat = fondantMat(), seg = 48) {
  const g = new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75));
  const R = rng(seed), k = [R() * 6, R() * 6, R() * 6], p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    const n = Math.sin(v.x * 4 + k[0]) * Math.sin(v.y * 5 + k[1]) * Math.sin(v.z * 4 + k[2]);
    p.setXYZ(i, ...v.multiplyScalar(r * (1 + lump * n)).toArray());
  }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; return m;
}

// cherry with stem (r = cherry radius)
export function cherry(r = 0.1, seed = 1, stem = true) {
  const g = new THREE.Group();
  const geo = new THREE.SphereGeometry(r, 48, 36), p = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {           // heart-ish cherry: dimple at the top, slight cleft line
    v.fromBufferAttribute(p, i); const n = v.clone().normalize();
    const dimple = Math.exp(-((1 - n.y) / 0.06)) * 0.28;
    const cleft = Math.exp(-((n.x) ** 2) / 0.004) * 0.03 * Math.max(0, n.z);
    v.multiplyScalar(1 - dimple - cleft); v.y *= 0.92; p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals();
  const body = new THREE.Mesh(geo, cherryMat()); body.castShadow = true; g.add(body);
  if (stem) {
    const R = rng(seed);
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, r * 0.65, 0), new THREE.Vector3(r * 0.1, r * 1.4, 0), new THREE.Vector3(r * (0.4 + R() * 0.3), r * 2.3, r * 0.1)]);
    const s = new THREE.Mesh(new THREE.TubeGeometry(curve, 20, r * 0.06, 8), new THREE.MeshStandardMaterial({ color: 0x5a7a20, roughness: 0.6 }));
    s.castShadow = true; g.add(s); g.userData.stem = s;
  }
  g.userData.body = body;
  return g;
}

// finished chocolate cherry: chocolate shell with a swirl on top. layers: shell / fondant-or-syrup / cherry
export function chocCherry(r = 0.12, seed = 3) {
  const g = new THREE.Group();
  const shell = blob(r, seed, 0.03, chocMat(), 64); shell.scale.set(1, 0.9, 1); g.add(shell);
  const sw = new THREE.Mesh(new THREE.TorusGeometry(r * 0.28, r * 0.07, 10, 40), chocMat()); sw.rotation.x = Math.PI / 2; sw.position.y = r * 0.86; g.add(sw);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(r * 0.13, r * 0.25, 16), chocMat()); tip.position.y = r * 0.98; g.add(tip);
  g.userData.shell = shell;
  return g;
}

// half-cut chocolate cherry seen from the cut face (+z): shell ring, middle layer, cherry
export function cherryHalf(r = 0.12, mid = 'syrup') {
  const g = new THREE.Group();
  const half = (rad, mat) => { const m = new THREE.Mesh(new THREE.SphereGeometry(rad, 48, 32, 0, Math.PI), mat); m.rotation.y = -Math.PI / 2; m.rotation.y = Math.PI; return m; };
  const shellM = chocMat(); shellM.side = THREE.DoubleSide;
  const shell = half(r, shellM); g.add(shell);
  const capM = new THREE.MeshPhysicalMaterial({ color: 0x5a2c14, roughness: 0.5 });
  const ring = new THREE.Mesh(new THREE.RingGeometry(r * 0.86, r, 64), capM); g.add(ring);
  const midMat = mid === 'syrup' ? syrupMat(0.95) : fondantMat();
  const midDisc = new THREE.Mesh(new THREE.CircleGeometry(r * 0.86, 64), midMat); midDisc.position.z = -0.0005; g.add(midDisc);
  const ch = new THREE.Mesh(new THREE.SphereGeometry(r * 0.55, 40, 30, 0, Math.PI), cherryMat()); ch.position.z = 0.001; ch.scale.z = 0.6; g.add(ch);
  g.userData = { shell, ring, midDisc, cherry: ch };
  return g;
}

// red droplets that burst and fall (instanced): update(t since burst)
export function droplets(n = 40, { speed = 1.2, spread = 0.7, gravity = -4, size = 0.02, seed = 5, dir = new THREE.Vector3(0, 0.6, 1) } = {}) {
  const R = rng(seed), mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), syrupMat(0.95), n);
  const D = []; const d = dir.clone().normalize();
  for (let i = 0; i < n; i++) D.push([new THREE.Vector3(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(spread).add(d).normalize().multiplyScalar(speed * (0.4 + R() * 0.8)), size * (0.4 + R()), R()]);
  const M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3();
  mesh.update = (t) => {
    for (let i = 0; i < n; i++) {
      const [v, s] = D[i], tt = Math.max(0, t);
      P.set(v.x * tt, v.y * tt + 0.5 * gravity * tt * tt, v.z * tt);
      const sp = 1 + Math.min(2, v.length() * 0.6);        // stretch along motion when fast
      S.set(s, s * (t > 0 ? sp : 0.0001), s);
      q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(v.x, v.y + gravity * tt, v.z).normalize());
      M4.compose(P, q, t > 0 ? S : S.set(0.0001, 0.0001, 0.0001)); mesh.setMatrixAt(i, M4);
    }
    mesh.instanceMatrix.needsUpdate = true;
  };
  mesh.update(-1); mesh.frustumCulled = false;
  return mesh;
}

// canvas texture helper
function canvasTex(w, h, draw, repeat = [1, 1]) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// conveyor belt along x: length L, width w. update(t, speed) scrolls the belt
export function conveyor(L = 4, w = 0.5, color = '#2d6fd6') {
  const g = new THREE.Group();
  const tex = canvasTex(256, 64, (c, W, H) => { c.fillStyle = color; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.18)'; for (let x = 0; x < W; x += 32) c.fillRect(x, 0, 6, H); }, [L * 2, 1]);
  const belt = new THREE.Mesh(new THREE.BoxGeometry(L, 0.04, w), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }));
  belt.receiveShadow = true; g.add(belt);
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
  for (const s of [-1, 1]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(L, 0.09, 0.03), steel); rail.position.set(0, 0.02, s * (w / 2 + 0.015)); rail.castShadow = true; g.add(rail); }
  for (let x = -L / 2 + 0.2; x < L / 2; x += 0.6) for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.9, 0.05), steel); leg.position.set(x, -0.47, s * (w / 2)); g.add(leg); }
  g.update = (t, speed = 0.5) => { tex.offset.x = -(t * speed) / L * tex.repeat.x / 1; };
  g.userData.belt = belt;
  return g;
}

// chocolate waterfall (enrober): glossy rippling curtain, width w (along z), height h. update(t)
export function chocFall(w = 0.6, h = 0.5) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x5a2a10, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.04, sheen: 0.4, sheenColor: new THREE.Color(0xc07a48), side: THREE.DoubleSide });
  const geo = new THREE.PlaneGeometry(w, h, 48, 32); const base = geo.attributes.position.array.slice();
  const curtain = new THREE.Mesh(geo, mat); curtain.rotation.y = Math.PI / 2; g.add(curtain);
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
  const trough = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.16, w + 0.16), steel); trough.position.y = h / 2 + 0.07; trough.castShadow = true; g.add(trough);
  const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, w + 0.02, 24), mat); lip.rotation.x = Math.PI / 2; lip.position.y = h / 2 - 0.01; g.add(lip);
  g.update = (t) => {
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = base[i * 3], y = base[i * 3 + 1];
      const bulge = (0.5 - y / h) * 0.05;               // curtain curves outward as it falls
      p.setZ(i, bulge + Math.sin(y * 22 + t * 18) * 0.0015 + Math.sin(x * 30 + y * 6 + t * 7) * 0.0012);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  return g;
}

// red candy box with n x m cups, lid hinged at the back. update(lidOpen 0..1)
export function candyBox(nx = 4, nz = 3, cell = 0.3) {
  const g = new THREE.Group(), W = nx * cell, D = nz * cell;
  const red = new THREE.MeshPhysicalMaterial({ color: 0xd4122c, roughness: 0.35, clearcoat: 0.6 });
  const gold = new THREE.MeshPhysicalMaterial({ color: 0xffc94a, metalness: 1, roughness: 0.3 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(W + 0.04, 0.12, D + 0.04), red); base.position.y = 0.06; base.castShadow = base.receiveShadow = true; g.add(base);
  const tray = new THREE.MeshStandardMaterial({ color: 0x6b3a1c, roughness: 0.4 });
  const cups = [];
  for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(cell * 0.42, cell * 0.3, 0.06, 24, 1, true), tray); const x = (i - (nx - 1) / 2) * cell, z = (k - (nz - 1) / 2) * cell;
    c.position.set(x, 0.13, z); g.add(c); cups.push(new THREE.Vector3(x, 0.13 + cell * 0.33, z));
  }
  const hinge = new THREE.Group(); hinge.position.set(0, 0.12, -D / 2 - 0.02); g.add(hinge);
  const lid = new THREE.Mesh(new THREE.BoxGeometry(W + 0.06, 0.05, D + 0.06), red); lid.position.set(0, 0.025, D / 2 + 0.02); lid.castShadow = true; hinge.add(lid);
  const ribbon = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.055, D + 0.07), gold); ribbon.position.copy(lid.position); hinge.add(ribbon);
  const ribbon2 = new THREE.Mesh(new THREE.BoxGeometry(W + 0.07, 0.055, 0.06), gold); ribbon2.position.copy(lid.position); hinge.add(ribbon2);
  const bow = new THREE.Mesh(new THREE.TorusKnotGeometry(0.06, 0.018, 64, 8, 2, 3), gold); bow.position.set(0, 0.08, D / 2 + 0.02); hinge.add(bow);
  g.cups = cups;
  g.update = (open) => { hinge.rotation.x = -open * 1.9; };
  return g;
}

// tiny glowing enzyme "worker": chomping jaws + eyes. chomp(0..1)
export function enzyme(r = 0.05, color = 0x39ff9a) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color, emissive: color, emissiveIntensity: 0.8, roughness: 0.2, clearcoat: 1 });
  const top = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat);
  const bot = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat);
  const inside = new THREE.MeshBasicMaterial({ color: 0x0b4a2a, side: THREE.BackSide });
  const ti = new THREE.Mesh(top.geometry, inside), bi = new THREE.Mesh(bot.geometry, inside);
  const jt = new THREE.Group(), jb = new THREE.Group(); jt.add(top, ti); jb.add(bot, bi); g.add(jt, jb);
  const white = new THREE.MeshBasicMaterial({ color: 0xffffff }), black = new THREE.MeshBasicMaterial({ color: 0x050505 });
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(r * 0.26, 16, 12), white); e.position.set(s * r * 0.38, r * 0.55, r * 0.62); jt.add(e);
    const p = new THREE.Mesh(new THREE.SphereGeometry(r * 0.13, 12, 10), black); p.position.set(s * r * 0.38, r * 0.57, r * 0.84); jt.add(p);
  }
  g.chomp = (k) => { jt.rotation.x = -k * 0.7; jb.rotation.x = k * 0.35; };
  return g;
}

// sugar molecules: ring of n atoms (6 = glucose, 5 = fructose)
function ring(n, r, color) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color, emissive: color, emissiveIntensity: 0.5, roughness: 0.2, clearcoat: 1 });
  const bond = new THREE.MeshPhysicalMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.3, roughness: 0.3 });
  const pts = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + Math.PI / 2; pts.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0)); }
  pts.forEach((p, i) => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(r * 0.28, 20, 14), mat); s.position.copy(p); g.add(s);
    const q = pts[(i + 1) % n], c = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.08, r * 0.08, p.distanceTo(q), 10), bond);
    c.position.copy(p).add(q).multiplyScalar(0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), q.clone().sub(p).normalize()); g.add(c);
  });
  return g;
}
// sucrose = glucose ring + fructose ring joined by one bond. split(k 0..1) pulls them apart; bond breaks at k>0.05
export function sucrose(r = 0.1) {
  const g = new THREE.Group();
  const glu = ring(6, r, 0x38c8ff), fru = ring(5, r * 0.9, 0xffa024);
  glu.position.x = -r * 1.6; fru.position.x = r * 1.6; g.add(glu, fru);
  const link = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.1, r * 0.1, r * 1.4, 10), new THREE.MeshPhysicalMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.6 }));
  link.rotation.z = Math.PI / 2; g.add(link);
  g.split = (k) => {
    glu.position.x = -r * 1.6 - k * r * 2.5; fru.position.x = r * 1.6 + k * r * 2.5;
    glu.rotation.z = k * 1.2; fru.rotation.z = -k * 1.5; glu.position.y = k * r * 0.6; fru.position.y = -k * r * 0.4;
    link.visible = k < 0.05;
  };
  g.glu = glu; g.fru = fru;
  return g;
}

// wall calendar: flip(day) shows that day; pages flip over the top
export function calendar() {
  const g = new THREE.Group();
  const page = (d) => canvasTex(256, 300, (c, W, H) => {
    c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#e8243c'; c.fillRect(0, 0, W, 70);
    c.fillStyle = '#ffffff'; c.font = '900 44px sans-serif'; c.textAlign = 'center'; c.fillText('DAY', W / 2, 52);
    c.fillStyle = '#1b1b1b'; c.font = '900 170px sans-serif'; c.fillText(String(d), W / 2, 250);
  });
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.72, 0.03), new THREE.MeshStandardMaterial({ color: 0x9a6a3c, roughness: 0.6 })); back.position.z = -0.02; g.add(back);
  const pages = [];
  for (let d = 1; d <= 14; d++) {
    const hinge = new THREE.Group(); hinge.position.set(0, 0.33, (15 - d) * 0.002); g.add(hinge);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.66), new THREE.MeshStandardMaterial({ map: page(d), roughness: 0.8, side: THREE.DoubleSide }));
    m.position.y = -0.33; hinge.add(m); pages.push(hinge);
  }
  const rings = new THREE.MeshPhysicalMaterial({ color: 0xc0c6cc, metalness: 1, roughness: 0.3 });
  for (const x of [-0.18, 0, 0.18]) { const t = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.007, 8, 20), rings); t.position.set(x, 0.34, 0.03); t.rotation.y = Math.PI / 2; g.add(t); }
  g.flip = (day) => { pages.forEach((h, i) => { const k = Math.max(0, Math.min(1, day - (i + 1))); h.rotation.x = -k * Math.PI * 0.95; h.visible = k < 0.999; }); };
  return g;
}

// depositor nozzle (steel cone + hopper)
export function nozzle() {
  const g = new THREE.Group();
  const steel = new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.22 });
  const hop = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.1, 0.3, 32), steel); hop.position.y = 0.35; g.add(hop);
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.035, 0.2, 32), steel); cone.position.y = 0.1; g.add(cone);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
