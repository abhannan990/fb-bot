// Props for "Velcro Was Copied From a Weed": hook + loop strips (instanced nylon), a burdock burr, an alpine trail,
// a 1940s study desk with a microscope, a year calendar, a loom/cutter line and an x-ray strip pair.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { glow, textPlate, canvasTex } from './washprops.js';
export { glow, textPlate, canvasTex };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const cyl = (rt, rb, h, m, seg = 32) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.castShadow = c.receiveShadow = true; return c; };
let _s = 7; const rnd = () => (_s = (_s * 16807) % 2147483647) / 2147483647;
export const seed = s => { _s = s; };

// one J hook (stem up +Y, curl at the top) of height h, tube radius r
export function hookGeo(h = 1, r = 0.06) {
  const c = new THREE.CatmullRomCurve3([V(0, 0, 0), V(0, h * 0.55, 0), V(0.02 * h, h * 0.85, 0), V(0.18 * h, h, 0), V(0.34 * h, h * 0.9, 0), V(0.36 * h, h * 0.72, 0), V(0.3 * h, h * 0.62, 0)]);
  return new THREE.TubeGeometry(c, 24, r * h, 8, false);
}
// one loop (upside-down U) of height h
export function loopGeo(h = 1, r = 0.045) {
  const c = new THREE.CatmullRomCurve3([V(-0.22 * h, 0, 0), V(-0.25 * h, h * 0.6, 0), V(0, h, 0), V(0.25 * h, h * 0.6, 0), V(0.22 * h, 0, 0)]);
  return new THREE.TubeGeometry(c, 24, r * h, 8, false);
}

// a strip of fabric (XZ plane, fibres toward +Y): kind 'hook' | 'loop'. strip.set(fn) lets a shot drive each fibre:
// fn(i, base) -> {y: extra lift, s: height scale, open: 0..1 (loop->hook)}.
export function strip(kind, w = 1, d = 0.4, n = 400, h = 0.08, col = 0x2a6ad8, o = {}) {
  const g = new THREE.Group();
  const baseM = o.baseMat || std(col, { roughness: 0.9 });
  const base = box(w, h * 0.18, d, baseM, 0, -h * 0.09, 0); g.add(base);
  const m = o.mat || new THREE.MeshStandardMaterial({ color: new THREE.Color(col).offsetHSL(0, 0, 0.12), roughness: 0.35, metalness: 0.05 });
  const geo = kind === 'hook' ? hookGeo(h, o.r || 0.06) : loopGeo(h);
  const inst = new THREE.InstancedMesh(geo, m, n); inst.castShadow = true; g.add(inst);
  const pos = [], rot = [], hs = [];
  for (let i = 0; i < n; i++) { pos.push(V((rnd() - 0.5) * w * 0.96, 0, (rnd() - 0.5) * d * 0.94)); rot.push(rnd() * Math.PI * 2); hs.push(0.8 + rnd() * 0.4); }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(), p = V();
  g.set = (fn) => {
    for (let i = 0; i < n; i++) { const r = fn ? fn(i, pos[i]) : null; const lift = r?.y || 0, sc = (r?.s ?? 1) * hs[i], tilt = r?.tilt || 0;
      e.set(tilt, rot[i], 0); q.setFromEuler(e); s.set(1, sc, 1); p.copy(pos[i]); p.y += lift; M.compose(p, q, s); inst.setMatrixAt(i, M); }
    inst.instanceMatrix.needsUpdate = true;
  };
  g.set(); g.inst = inst; g.base = base; g.pos = pos; g.W = w; g.D = d; g.h = h; g.mat = m; g.baseMat = baseM;
  return g;
}

// burdock burr: a brown-green ball covered in hooked spines
export function burr(R = 0.05) {
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.IcosahedronGeometry(R * 0.55, 2), std(0x5a4a26, { roughness: 0.95 })); g.add(core);
  const n = 110, geo = hookGeo(R, 0.04), m = std(0x8a7a3a, { roughness: 0.6 });
  const inst = new THREE.InstancedMesh(geo, m, n); g.add(inst);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0);
  for (let i = 0; i < n; i++) { const y = 1 - (i + 0.5) / n * 2, rr = Math.sqrt(1 - y * y), a = i * 2.39996; const d = V(Math.cos(a) * rr, y, Math.sin(a) * rr);
    q.setFromUnitVectors(up, d); const tw = new THREE.Quaternion().setFromAxisAngle(d, i * 1.7); q.premultiply(tw); M.compose(d.clone().multiplyScalar(R * 0.45), q, V(1, 1, 1)); inst.setMatrixAt(i, M); }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}

// sunny alpine trail: meadow, path, pines, snowy peaks
export function alps(scene) {
  const g = new THREE.Group(); scene.add(g);
  const grass = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#5f9a3a'; x.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { x.fillStyle = `hsl(${85 + rnd() * 30},${40 + rnd() * 25}%,${28 + rnd() * 22}%)`; x.fillRect(rnd() * w, rnd() * h, 2, 5); } });
  grass.wrapS = grass.wrapT = THREE.RepeatWrapping; grass.repeat.set(14, 14);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std(0xffffff, { map: grass, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; g.add(ground);
  const path = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 80), std(0xb09a78, { roughness: 1 })); path.rotation.x = -Math.PI / 2; path.position.y = 0.005; path.receiveShadow = true; g.add(path);
  const pineM = std(0x24502c, { roughness: 0.9 }), trunkM = std(0x4a3222);
  for (let i = 0; i < 70; i++) { const side = rnd() < 0.5 ? -1 : 1, x = side * (4 + rnd() * 16), z = 4 - rnd() * 45, s = 1.5 + rnd() * 2.5; const t = new THREE.Group();
    const tr = cyl(0.08 * s, 0.1 * s, 0.6 * s, trunkM, 8); tr.position.y = 0.3 * s; t.add(tr);
    for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry((0.9 - k * 0.22) * s, 1.1 * s, 9), pineM); c.position.y = (0.9 + k * 0.55) * s; c.castShadow = true; t.add(c); }
    t.position.set(x, 0, z); g.add(t); }
  const rockM = std(0x8a8c94, { roughness: 0.9, flatShading: true }), snowM = std(0xf4f8ff, { roughness: 0.6, flatShading: true });
  for (const [x, z, s] of [[-30, -70, 30], [5, -85, 40], [38, -75, 32], [-60, -90, 36], [65, -95, 38]]) {
    const geo = new THREE.ConeGeometry(s * 0.9, s * 1.4, 7, 4); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { if (p.getY(i) < s * 0.69) { p.setX(i, p.getX(i) * (0.85 + rnd() * 0.3)); p.setZ(i, p.getZ(i) * (0.85 + rnd() * 0.3)); } } geo.computeVertexNormals();
    const mt = new THREE.Mesh(geo, rockM); mt.position.set(x, s * 0.6, z); g.add(mt);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(s * 0.33, s * 0.52, 7), snowM); cap.position.set(x, s * 0.6 + s * 0.45, z); g.add(cap); }
  scene.fog = new THREE.Fog(0xcfe4f4, 25, 140);
  return g;
}

// 1940s study: wood desk, green lamp, microscope
export function microscope() {
  const g = new THREE.Group(); const blk = std(0x1a1c20, { roughness: 0.35, metalness: 0.6 }), brass = std(0xc8a050, { roughness: 0.3, metalness: 0.9 });
  const foot = box(0.16, 0.025, 0.2, blk, 0, 0.0125, 0, 0.008); g.add(foot);
  const arm = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.018, 10, 24, Math.PI * 0.75), blk); arm.position.set(0, 0.12, -0.05); arm.rotation.set(0, Math.PI / 2, -0.4); g.add(arm);
  const stage = box(0.12, 0.012, 0.11, blk, 0, 0.1, 0.02); g.add(stage);
  const slide = box(0.07, 0.003, 0.024, new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, roughness: 0.05 }), 0, 0.108, 0.02); g.add(slide);
  const tube = cyl(0.02, 0.02, 0.17, brass); tube.position.set(0, 0.22, 0.02); tube.rotation.x = -0.12; g.add(tube);
  const eye = cyl(0.014, 0.014, 0.05, blk); eye.position.set(0, 0.32, 0.005); eye.rotation.x = -0.12; g.add(eye);
  const obj = cyl(0.008, 0.012, 0.04, brass); obj.position.set(0, 0.135, 0.025); g.add(obj);
  const knob = cyl(0.028, 0.028, 0.02, blk); knob.rotation.z = Math.PI / 2; knob.position.set(0.05, 0.16, -0.06); g.add(knob);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; }); g.eye = eye; g.knob = knob;
  return g;
}
export function study(scene) {
  const g = new THREE.Group(); scene.add(g);
  const wall = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#3e5a52'; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(255,240,200,0.07)'; for (let i = 0; i < w; i += 32) x.fillRect(i, 0, 12, h); });
  wall.wrapS = wall.wrapT = THREE.RepeatWrapping; wall.repeat.set(4, 2);
  g.add(box(5, 3, 0.05, std(0xffffff, { map: wall, roughness: 0.9 }), 0, 1.5, -1.0));
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), std(0x5a3a24, { roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const wood = std(0x7a4a28, { roughness: 0.45 });
  const desk = new THREE.Group(); desk.add(box(1.3, 0.05, 0.7, wood, 0, 0.76, 0, 0.01)); for (const x of [-0.6, 0.6]) desk.add(box(0.06, 0.74, 0.6, wood, x, 0.37, 0)); g.add(desk);
  const ms = microscope(); ms.position.set(0, 0.785, 0.05); ms.rotation.y = Math.PI; g.add(ms);
  const lamp = new THREE.Group(); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.14, 0.1, 24, 1, true), std(0x1f6a3a, { side: THREE.DoubleSide, roughness: 0.3 })); sh.position.set(0, 0.42, 0); lamp.add(sh);
  const st = cyl(0.01, 0.01, 0.4, std(0xc8a050, { metalness: 0.9, roughness: 0.3 })); st.position.y = 0.2; lamp.add(st); lamp.add(cyl(0.08, 0.08, 0.02, std(0x1a1a1a))); lamp.position.set(-0.45, 0.785, -0.15); g.add(lamp);
  const bulb = glow(0xffd890, 0.3); bulb.position.set(-0.45, 1.17, -0.15); g.add(bulb);
  const chair = new THREE.Group(); chair.add(box(0.45, 0.05, 0.45, wood, 0, 0.47, 0, 0.01), box(0.45, 0.5, 0.04, wood, 0, 0.75, 0.22, 0.01)); for (const x of [-0.2, 0.2]) for (const z of [-0.2, 0.2]) chair.add(box(0.04, 0.46, 0.04, wood, x, 0.23, z)); chair.position.set(0, 0, 0.62); g.add(chair);
  // shelf of books
  const shelf = box(1.4, 0.03, 0.25, wood, 0.6, 1.75, -0.85); g.add(shelf);
  const cols = [0x8a2a22, 0x2a4a7a, 0xc8a050, 0x3a6a3a, 0x6a3a6a]; for (let i = 0; i < 16; i++) { const h = 0.22 + rnd() * 0.1; g.add(box(0.05, h, 0.18, std(cols[i % 5], { roughness: 0.8 }), 0.05 + i * 0.07, 1.765 + h / 2, -0.85)); }
  g.ms = ms; g.chair = chair; g.desk = desk;
  return g;
}

// wall calendar whose year counts up: cal.set(year)
export function calendar() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 640; const x = cv.getContext('2d'); const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const draw = (y) => { x.fillStyle = '#f6f0e2'; x.fillRect(0, 0, 512, 640); x.fillStyle = '#b8322a'; x.fillRect(0, 0, 512, 150); x.fillStyle = '#fff'; x.font = '900 90px Lab'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('YEAR', 256, 80);
    x.fillStyle = '#1a1a1a'; x.font = '900 190px Lab'; x.fillText(String(y), 256, 400); tex.needsUpdate = true; };
  draw(1941);
  const g = new THREE.Group(); const page = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.5), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 })); g.add(page);
  const flip = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.5), new THREE.MeshStandardMaterial({ color: 0xf0e8d6, roughness: 0.8, side: THREE.DoubleSide })); flip.geometry.translate(0, -0.25, 0); flip.position.set(0, 0.25, 0.002); g.add(flip);
  let last = 0; g.set = (y, k) => { if (y !== last) { draw(y); last = y; } flip.rotation.x = -k * Math.PI * 0.95; flip.visible = k > 0.02 && k < 0.98; };
  return g;
}

// loom line: a strip of loops slides along +x; past the cutter (x>0) some loops are opened into hooks
export function loomLine(len = 2.4) {
  const g = new THREE.Group();
  const bed = box(len, 0.06, 0.6, std(0x3a3e46, { roughness: 0.4, metalness: 0.5 }), 0, 0.82, 0, 0.01); g.add(bed);
  for (const x of [-len / 2 + 0.1, len / 2 - 0.1]) for (const z of [-0.25, 0.25]) g.add(box(0.06, 0.8, 0.06, std(0xe07a22, { roughness: 0.4 }), x, 0.4, z));
  // warp threads coming from a creel on the left
  const thr = new THREE.Group(); const tm = new THREE.LineBasicMaterial({ color: 0xbfe0ff }); for (let i = 0; i < 40; i++) { const z = -0.22 + i * 0.011; thr.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(-len / 2 - 0.3, 1.25, z * 2), V(-len / 2 + 0.25, 0.88, z)]), tm)); } g.add(thr);
  const reed = box(0.04, 0.3, 0.56, std(0xc8ccd4, { metalness: 0.8, roughness: 0.25 }), -0.6, 1.0, 0); g.add(reed);
  const cutter = new THREE.Group(); const blade = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.12, 0.56), std(0xe8eef4, { metalness: 1, roughness: 0.12 })); cutter.add(blade);
  const head = box(0.14, 0.12, 0.6, std(0xe07a22, { roughness: 0.4 }), 0, 0.12, 0, 0.01); cutter.add(head); cutter.position.set(0.15, 1.0, 0); g.add(cutter);
  const col = 0x1f8ad0;
  const L = strip('loop', len * 0.9, 0.48, 900, 0.05, col); const Hk = strip('hook', len * 0.9, 0.48, 900, 0.05, col, { baseMat: L.baseMat, mat: L.mat });
  L.position.y = Hk.position.y = 0.865; g.add(L, Hk); Hk.base.visible = false;
  g.update = (t, v = 0.12) => {
    const off = (t * v) % 0.2; L.position.x = Hk.position.x = off;
    const cutX = 0.15 - off;
    L.set((i, b) => ({ s: b.x < cutX ? 1 : (i % 2 ? 1 : 0.001) }));
    Hk.set((i, b) => ({ s: b.x >= cutX && !(i % 2) ? 1 : 0.001 }));
    cutter.position.y = 1.0 - Math.max(0, Math.sin(t * 10)) * 0.06; reed.position.x = -0.6 + Math.sin(t * 9) * 0.04;
  };
  g.cutter = cutter;
  return g;
}

// a small pair of strips you can hold (end shot): top = hooks (dark), bottom = loops (soft), sep 0..1
export function strapPair(w = 0.32, d = 0.09) {
  const g = new THREE.Group();
  const a = box(w, 0.008, d, std(0x1f5fd0, { roughness: 0.6 }), 0, 0.005, 0, 0.003), b = box(w, 0.008, d, std(0xf08a2a, { roughness: 0.9 }), 0, -0.005, 0, 0.003);
  g.add(a, b); g.a = a; g.b = b; g.set = (sep) => { a.position.y = 0.004 + sep * 0.05; a.rotation.z = sep * 0.6; };
  return g;
}
