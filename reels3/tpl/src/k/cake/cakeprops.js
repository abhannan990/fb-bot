// Props for "How Do They Get the Cream Inside a Snack Cake?" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const steelM = () => new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
export const creamMat = () => new THREE.MeshPhysicalMaterial({ color: 0xfffaf0, roughness: 0.32, sheen: 1, sheenColor: new THREE.Color(0xffffff), clearcoat: 0.4, emissive: 0x262420, emissiveIntensity: 0.4 });
const batterCol = new THREE.Color(0xf7dc9a), goldCol = new THREE.Color(0xe0912e), paleCol = new THREE.Color(0xf6d58e);

// sponge texture: crumb holes, golden crust
function spongeTex(seed = 1, base = '#e39a3a') {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const c = cv.getContext('2d'); const R = rng(seed);
  c.fillStyle = base; c.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 700; i++) { const x = R() * 256, y = R() * 256, r = 0.6 + R() * 2.4; c.fillStyle = R() < 0.5 ? 'rgba(120,60,10,0.18)' : 'rgba(255,230,170,0.22)'; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 1); return t;
}
export const spongeMat = (seed = 1) => new THREE.MeshPhysicalMaterial({ map: spongeTex(seed), roughness: 0.75, sheen: 0.6, sheenColor: new THREE.Color(0xffd08a) });

// loaf-shaped sponge geometry (length along x), origin at bottom centre; bottom is flatter and paler
function cakeGeo(s) {
  const L = 0.05 * s, r = 0.021 * s;
  const g = new THREE.CapsuleGeometry(r, L, 12, 40); g.rotateZ(Math.PI / 2);
  const p = g.attributes.position, v = new THREE.Vector3(), col = [];
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    v.y *= v.y < 0 ? 0.55 : 0.95; v.z *= 1.05;                       // flat bottom, slightly wide
    v.y += Math.sin(v.x * 300 / s) * 0.0006 * s * (v.y > 0 ? 1 : 0);    // soft wavy top
    p.setXYZ(i, v.x, v.y + r * 0.55, v.z);
    const k = THREE.MathUtils.clamp((v.y / r + 0.3) * 1.2, 0, 1);       // pale underside -> golden top
    const cc = paleCol.clone().lerp(goldCol, k); col.push(cc.r, cc.g, cc.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals(); return { g, L, r };
}

// snack cake: three cream-hole dots on the underside (dots.visible / set dotsK)
export function snackCake(s = 1, seed = 1) {
  const grp = new THREE.Group();
  const { g, L, r } = cakeGeo(s);
  const m = spongeMat(seed); m.vertexColors = true; m.color.set(0xffffff);
  const body = new THREE.Mesh(g, m); body.castShadow = body.receiveShadow = true; grp.add(body);
  const dots = new THREE.Group(); grp.add(dots);
  const dm = new THREE.MeshPhysicalMaterial({ color: 0xfff4dc, roughness: 0.4, emissive: 0x302820, emissiveIntensity: 0.3, side: THREE.DoubleSide });
  for (const x of [-0.36, 0, 0.36]) { const d = new THREE.Mesh(new THREE.CircleGeometry(r * 0.16, 20), dm); d.rotation.x = Math.PI / 2; d.position.set(x * (L / 2 + r * 0.4), -0.0008 * s, 0); dots.add(d); }
  grp.L = L; grp.r = r; grp.H = r * 1.5; grp.body = body; grp.dots = dots; grp.mat = m;
  grp.bake = (k) => { m.color.copy(batterCol).lerp(new THREE.Color(0xffffff), k); body.scale.y = 0.45 + 0.55 * k; };
  return grp;
}

// x-ray cake: glassy sponge outline + 3 cream pockets that inflate with fill(k)
export function xrayCake(s = 1) {
  const grp = new THREE.Group();
  const { g, L, r } = cakeGeo(s);
  const shell = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: 0xffc070, transparent: true, opacity: 0.22, roughness: 0.2, depthWrite: false, side: THREE.DoubleSide }));
  grp.add(shell);
  const pockets = [-0.36, 0, 0.36].map((x, i) => {
    const b = new THREE.Mesh(new THREE.SphereGeometry(r * 0.55, 32, 24), creamMat()); b.position.set(x * (L / 2 + r * 0.4), r * 0.62, 0); grp.add(b); return b;
  });
  grp.fill = (k) => pockets.forEach((b, i) => { const kk = THREE.MathUtils.clamp(k * 1.15 - i * 0.05, 0, 1); b.visible = kk > 0.01; b.scale.set(0.25 + kk * 0.75, 0.2 + kk * 0.6, 0.25 + kk * 0.6); });
  grp.L = L; grp.r = r; grp.pockets = pockets;
  return grp;
}

// baking tray with n oblong wells in a row (along x), spacing dx. wells[i] = world-local x
export function tray(n = 6, s = 1, dx = 0.1 * s) {
  const g = new THREE.Group();
  const W = n * dx + 0.04 * s, Dp = 0.07 * s;
  const plate = new THREE.Mesh(new THREE.BoxGeometry(W, 0.012 * s, Dp), steelM()); plate.position.y = -0.006 * s; plate.castShadow = plate.receiveShadow = true; g.add(plate);
  const wellM = new THREE.MeshPhysicalMaterial({ color: 0x5f6870, metalness: 1, roughness: 0.35 });
  const xs = [];
  for (let i = 0; i < n; i++) {
    const x = (i - (n - 1) / 2) * dx; xs.push(x);
    const w = new THREE.Mesh(new THREE.CapsuleGeometry(0.022 * s, 0.05 * s, 8, 24), wellM); w.rotation.z = Math.PI / 2; w.scale.set(1, 1, 0.3); w.position.set(x, 0.0005, 0); w.scale.set(1.05, 1.05, 0.06); g.add(w);
  }
  for (const z of [-1, 1]) { const rim = new THREE.Mesh(new THREE.BoxGeometry(W, 0.016 * s, 0.006 * s), steelM()); rim.position.set(0, 0.002 * s, z * Dp / 2); g.add(rim); }
  g.xs = xs; g.W = W;
  return g;
}

// batter dollop that grows in a well: set(k)
export function batterBlob(s = 1) {
  const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.019 * s, 0.045 * s, 8, 24), new THREE.MeshPhysicalMaterial({ color: 0xf7dc9a, roughness: 0.25, clearcoat: 0.6 }));
  m.rotation.z = Math.PI / 2; m.castShadow = true;
  m.set = (k) => { m.visible = k > 0.01; m.scale.set(Math.max(0.01, k), Math.max(0.01, 0.2 + 0.8 * k), Math.max(0.01, k) * 0.45); };
  return m;
}

// oven tunnel: steel box with a glowing orange mouth (opening toward -x)
export function oven(len = 1.2, h = 0.4, d = 0.5) {
  const g = new THREE.Group();
  const shell = new THREE.Mesh(new THREE.BoxGeometry(len, h, d), new THREE.MeshPhysicalMaterial({ color: 0xc9d1da, metalness: 0.9, roughness: 0.3 })); shell.position.y = h / 2; shell.castShadow = true; g.add(shell);
  const mouth = new THREE.Mesh(new THREE.PlaneGeometry(d * 0.82, h * 0.6), new THREE.MeshBasicMaterial({ color: 0xff7a1a, toneMapped: false })); mouth.rotation.y = -Math.PI / 2; mouth.position.set(-len / 2 - 0.001, h * 0.36, 0); g.add(mouth);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(len * 0.6, h * 0.35), new THREE.MeshBasicMaterial({ color: 0xff9a2a, toneMapped: false })); win.position.set(0, h * 0.55, d / 2 + 0.001); g.add(win);
  const light = new THREE.PointLight(0xff8a2a, 4, 1.5); light.position.set(-len / 2 - 0.1, h * 0.35, 0); g.add(light);
  g.mouth = mouth; g.win = win; g.light = light;
  return g;
}

// injector head with 3 hollow needles pointing DOWN, spacing matches the cake dots. push(k) 0 up .. 1 inserted
export function injector(s = 1) {
  const g = new THREE.Group();
  const L = 0.05 * s, r = 0.021 * s;
  const block = new THREE.Mesh(new THREE.BoxGeometry(L + r * 2.6, 0.035 * s, 0.05 * s), steelM()); block.position.y = 0.06 * s; block.castShadow = true; g.add(block);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.012 * s, 0.012 * s, 0.25 * s, 20), steelM()); top.position.y = 0.2 * s; g.add(top);
  const hose = new THREE.Mesh(new THREE.TorusGeometry(0.05 * s, 0.007 * s, 10, 32, Math.PI), new THREE.MeshPhysicalMaterial({ color: 0xfff6e8, transmission: 0.4, roughness: 0.2 })); hose.position.set(0.05 * s, 0.09 * s, 0); g.add(hose);
  const needles = [-0.36, 0, 0.36].map(x => {
    const n = new THREE.Mesh(new THREE.CylinderGeometry(0.0022 * s, 0.0012 * s, 0.05 * s, 12), new THREE.MeshPhysicalMaterial({ color: 0xeef2f6, metalness: 1, roughness: 0.12 }));
    n.position.set(x * (L / 2 + r * 0.4), 0.02 * s, 0); g.add(n); return n;
  });
  g.needles = needles;
  return g;
}

// macro sponge: air cells (dark hollows) on a cut face; cream blob pushes cells aside. set(k)
export function cellMacro(seed = 4) {
  const g = new THREE.Group(); const R = rng(seed);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshStandardMaterial({ map: spongeTex(seed, '#f2c46a'), roughness: 0.85 })); g.add(face);
  const holeM = new THREE.MeshStandardMaterial({ color: 0x9a5a18, roughness: 0.9 });
  const cells = [];
  for (let i = 0; i < 90; i++) {
    const p = new THREE.Vector3((R() - 0.5) * 2.4, (R() - 0.5) * 2.4, 0.01); const r = 0.04 + R() * 0.09;
    const c = new THREE.Mesh(new THREE.CircleGeometry(r, 24), holeM); c.position.copy(p); c.scale.y = 0.7 + R() * 0.5; g.add(c); cells.push([c, p, r]);
  }
  const cream = new THREE.Mesh(new THREE.SphereGeometry(0.5, 48, 32), creamMat()); cream.position.z = 0.02; g.add(cream);
  g.set = (k, t = 0) => {
    const rad = 0.02 + 0.62 * k;
    cream.scale.set(rad * 2 * (1 + 0.04 * Math.sin(t * 7)), rad * 1.7, rad * 0.8);
    cells.forEach(([c, p, r]) => {
      const d = Math.hypot(p.x, p.y), push = Math.max(0, rad * 0.95 + r - d);
      const k2 = (d + push) / Math.max(d, 1e-3);
      c.position.set(p.x * k2, p.y * k2 * 0.85 + p.y * 0.15, 0.01);
      c.scale.x = 1 / (1 + push * 3); c.scale.y = (1 + push * 2);
    });
  };
  g.set(0);
  return g;
}

// clear wrapper sleeve with crimped ends (length along x). wrap(k) slides it over the cake
export function wrapper(s = 1) {
  const g = new THREE.Group(); const L = 0.05 * s, r = 0.021 * s;
  const film = new THREE.Mesh(new THREE.BoxGeometry(L + r * 3.2, r * 1.8, r * 2.6), new THREE.MeshPhysicalMaterial({ color: 0xeaf6ff, transparent: true, opacity: 0.28, roughness: 0.05, clearcoat: 1, depthWrite: false }));
  film.position.y = r * 0.9; g.add(film);
  const crimpM = new THREE.MeshPhysicalMaterial({ color: 0xff4f6a, roughness: 0.3, clearcoat: 1 });
  for (const sgn of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(r * 0.35, r * 1.6, r * 2.7), crimpM); c.position.set(sgn * (L / 2 + r * 1.75), r * 0.9, 0); g.add(c); }
  return g;
}

export function cardBox(w = 0.5, h = 0.18, d = 0.3) {
  const g = new THREE.Group();
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const c = cv.getContext('2d');
  c.fillStyle = '#2b7fe0'; c.fillRect(0, 0, 512, 256); c.fillStyle = '#ffd21a'; c.font = 'italic 900 90px sans-serif'; c.textAlign = 'center'; c.fillText('CREAM', 256, 120); c.fillStyle = '#fff'; c.font = '900 46px sans-serif'; c.fillText('SNACK CAKES', 256, 190);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
  const side = new THREE.MeshStandardMaterial({ color: 0x2b7fe0, roughness: 0.6 }), front = new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 });
  const inside = new THREE.MeshStandardMaterial({ color: 0xc8a070, roughness: 0.9, side: THREE.BackSide });
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [side, side, inside, side, front, side]); b.position.y = h / 2; b.castShadow = true; g.add(b);
  return g;
}
