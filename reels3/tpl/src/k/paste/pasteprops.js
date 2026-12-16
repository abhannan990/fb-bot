// Props for the striped-toothpaste reel: a squeezable toothpaste tube (round -> crimped end, can go x-ray), the striped paste
// column inside (red / white / blue wedges along the whole length), the squeezed striped ribbon, a toothbrush, a cobalt-tile
// bathroom with sink + mirror, and the filling line (carousel pucks, 3-colour nozzle with hoses, hot sealing jaws).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { glow, textPlate, canvasTex, check } from './washprops.js';
export { glow, textPlate, canvasTex, check };

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.5, ...o });
export const box = (w, h, d, m, x = 0, y = 0, z = 0, r = 0) => { const b = new THREE.Mesh(r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
export const cyl = (rt, rb, h, m, seg = 32) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.castShadow = c.receiveShadow = true; return c; };
const shadowAll = g => g.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });

export const RED = '#e2262e', WHITE = '#f6f8fa', BLUE = '#1f6fe0';
export const TL = 0.17, TR = 0.018;            // tube length + radius (real size)
const SECT = [RED, WHITE, BLUE, WHITE];       // 4 equal wedges around the tube

// ---------- paste materials ----------
let _side = null, _pie = null, _rib = null;
function sideTex() { if (_side) return _side; _side = canvasTex(256, 16, (c, w, h) => { SECT.forEach((col, i) => { c.fillStyle = col; c.fillRect(i * w / 4, 0, w / 4 + 1, h); }); }); return _side; }
function pieTex() { if (_pie) return _pie; _pie = canvasTex(256, 256, (c, w, h) => { SECT.forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.moveTo(w / 2, h / 2); c.arc(w / 2, h / 2, w / 2, -i * Math.PI / 2, -(i + 1) * Math.PI / 2, true); c.closePath(); c.fill(); }); }); return _pie; }
// ribbon: stripes run along the ribbon -> bands across the tube's "around" (v) direction
function ribTex() { if (_rib) return _rib; _rib = canvasTex(16, 256, (c, w, h) => { const B = [WHITE, RED, WHITE, WHITE, BLUE, WHITE, WHITE, RED, WHITE, WHITE, BLUE, WHITE]; B.forEach((col, i) => { c.fillStyle = col; c.fillRect(0, i * h / B.length, w, h / B.length + 1); }); }); return _rib; }
export const pasteMat = (map) => new THREE.MeshPhysicalMaterial({ map, roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.25, sheen: 0.2 });

// a striped paste column, axis along Y, from y=0 up to y=len (scale.y animates the fill)
export function pasteColumn(r = TR * 0.94, len = TL) {
  const g = new THREE.CylinderGeometry(r, r, 1, 48, 1); g.translate(0, 0.5, 0);
  const m = new THREE.Mesh(g, [pasteMat(sideTex()), pasteMat(pieTex()), pasteMat(pieTex())]);
  m.scale.y = len; m.castShadow = true; return m;
}

// ---------- the tube ----------
let _label = null;
function labelTex() { if (_label) return _label; _label = canvasTex(512, 512, (c, w, h) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#1846b8'; c.fillRect(0, h * 0.08, w, h * 0.62);
  for (let k = 0; k < 2; k++) { const x0 = k * w / 2; // label printed on front + back
    c.save(); c.translate(x0 + w / 4, h * 0.39); c.rotate(-Math.PI / 2);
    [RED, WHITE, BLUE].forEach((col, i) => { c.fillStyle = col; c.beginPath(); c.roundRect(-h * 0.25, -34 + i * 24, h * 0.5, 20, 10); c.fill(); });
    c.fillStyle = '#fff'; c.font = '900 44px Lab, sans-serif'; c.textAlign = 'center'; c.fillText('FRESH', 0, 70); c.restore(); }
  c.fillStyle = '#d8dde4'; for (let i = 0; i < 18; i++) c.fillRect(0, h * 0.93 + i * 2, w, 1);
}); return _label; }

// geometry: axis along -Y from the shoulder (y=0) down to the end (y=-L). flat 0 = round open tube, 1 = sealed crimped end.
// pinch [u, amt] dents the tube at u (a squeeze), roll shortens it (rolled up from the end).
export function tubeGeo(flat = 1, pinch = [0.5, 0], L = TL, r = TR) {
  const nu = 40, nv = 48, pos = [], uv = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const u = i / nu, s = flat * Math.pow(THREE.MathUtils.smoothstep(u, 0.05, 1), 1.4);
    const pz = pinch[1] * Math.exp(-((u - pinch[0]) ** 2) / 0.006);
    const a = r * (1 + 0.5 * s + 0.25 * pz), b = r * Math.max(0.03, 1 - 0.97 * s - 0.75 * pz);
    for (let j = 0; j <= nv; j++) { const th = j / nv * Math.PI * 2; pos.push(Math.cos(th) * a, -u * L, Math.sin(th) * b); uv.push(j / nv, 1 - u); }
  }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j, b = a + nv + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// opts: {xray: start transparent, open: true = no cap (filling line, cap end down)}
export function tube(opts = {}) {
  const g = new THREE.Group();
  const skinM = new THREE.MeshStandardMaterial({ map: labelTex(), roughness: 0.35, metalness: 0.05, side: THREE.DoubleSide, transparent: true });
  const body = new THREE.Mesh(tubeGeo(opts.flat ?? 1), skinM); body.castShadow = true; g.add(body);
  const shM = std(0xf4f6f8, { roughness: 0.35, transparent: true });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.007, TR, 0.012, 48, 1, true), shM); sh.position.y = 0.006; g.add(sh);
  const neck = cyl(0.0068, 0.0068, 0.008, shM); neck.position.y = 0.016; g.add(neck);
  const capM = std(0x1846b8, { roughness: 0.3, transparent: true });
  const cap = cyl(0.0105, 0.0115, 0.016, capM, 40); cap.position.y = 0.022; g.add(cap);
  const col = pasteColumn(TR * 0.9, TL * 0.86); col.position.y = -TL * 0.9; col.visible = false; g.add(col);   // inside (x-ray)
  const neckPaste = pasteColumn(0.006, 0.03); neckPaste.position.y = -0.04; neckPaste.visible = false; g.add(neckPaste);
  shadowAll(g);
  let last = '';
  g.userData = {
    body, cap, col, neckPaste,
    shape(flat, pinch = [0.5, 0]) { const k = flat.toFixed(3) + pinch.map(x => x.toFixed(3)).join(); if (k === last) return; last = k; body.geometry.dispose(); body.geometry = tubeGeo(flat, pinch); },
    xray(k) {   // 0 = solid printed tube, 1 = clear glass-like shell with the striped column inside
      skinM.opacity = 1 - 0.93 * k; shM.opacity = 1 - 0.8 * k; capM.opacity = 1 - 0.75 * k; skinM.depthWrite = k < 0.5; shM.depthWrite = capM.depthWrite = k < 0.5;
      col.visible = neckPaste.visible = k > 0.02;
    },
  };
  g.userData.xray(opts.xray || 0);
  return g;
}

// ---------- squeezed ribbon ----------
// path points (world), ribbon grows to fraction k of the path
export function ribbon(points, r = 0.0055) {
  const curve = new THREE.CatmullRomCurve3(points.map(p => V(...p)), false, 'centripetal');
  const m = new THREE.Mesh(new THREE.BufferGeometry(), pasteMat(ribTex())); m.castShadow = true;
  const tip = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 12), pasteMat(ribTex())); m.add(tip);
  let lastK = -1;
  m.userData.grow = (k, twist = 0) => {
    k = Math.max(0.02, Math.min(1, k)); if (Math.abs(k - lastK) < 1e-4) return; lastK = k;
    const n = Math.max(6, Math.round(120 * k)), pts = [];
    for (let i = 0; i <= n; i++) pts.push(curve.getPointAt(i / n * k));
    m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n * 2, r, 24, false);
    tip.position.copy(pts[pts.length - 1]); tip.rotation.z = twist;
  };
  m.userData.grow(0.02);
  return m;
}

// ---------- toothbrush (lies along +x, bristles up, head at +x) ----------
export function toothbrush(col = 0x18b4a8) {
  const g = new THREE.Group(); const hm = std(col, { roughness: 0.25 });
  const h = box(0.15, 0.008, 0.014, hm, -0.03, 0.004, 0, 0.003); h.rotation.z = 0.04; g.add(h);
  g.add(box(0.03, 0.006, 0.014, hm, 0.058, 0.005, 0, 0.002));
  const grip = box(0.06, 0.009, 0.015, std(0xf4f4f4, { roughness: 0.8 }), -0.06, 0.0045, 0, 0.004); g.add(grip);
  const bg = new THREE.CylinderGeometry(0.0011, 0.0011, 0.011, 6); bg.translate(0, 0.0055, 0);
  const tufts = new THREE.InstancedMesh(bg, std(0xffffff, { roughness: 0.6 }), 44); let n = 0; const M = new THREE.Matrix4();
  for (let i = 0; i < 11; i++) for (let j = 0; j < 4; j++) { M.makeTranslation(0.045 + i * 0.0026, 0.008, -0.0045 + j * 0.003); tufts.setMatrixAt(n++, M); }
  tufts.castShadow = true; g.add(tufts);
  const tb = new THREE.InstancedMesh(bg, std(0x3fb8ff, { roughness: 0.6 }), 11); for (let i = 0; i < 11; i++) { M.makeTranslation(0.045 + i * 0.0026, 0.0084, 0.0072); tb.setMatrixAt(i, M); } g.add(tb);
  shadowAll(g); return g;
}

// ---------- bathroom (counter top at y=0.9, sink centred at x=0, wall at z=-0.35) ----------
let _tile = null;
function tileTex() { if (_tile) return _tile; _tile = canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#e8eef6'; c.fillRect(0, 0, w, h); const n = 4, s = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = 0.85 + ((i * 7 + j * 3) % 5) * 0.03; c.fillStyle = `rgb(${Math.round(24 * v)},${Math.round(84 * v)},${Math.round(190 * v)})`; c.fillRect(i * s + 4, j * s + 4, s - 8, s - 8); } }); _tile.wrapS = _tile.wrapT = THREE.RepeatWrapping; _tile.repeat.set(6, 4); return _tile; }
export function bathroom(scene) {
  const g = new THREE.Group();
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(3, 2), std(0xffffff, { map: tileTex(), roughness: 0.2 })); wall.position.set(0, 1.4, -0.35); wall.receiveShadow = true; g.add(wall);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), std(0xf2f4f8, { roughness: 0.8 })); side.position.set(-1.2, 1.4, 0.6); side.rotation.y = Math.PI / 2; g.add(side);
  const top = std(0x1c2a44, { roughness: 0.2, metalness: 0.1 });   // dark navy stone: white paste pops   // counter top in 4 strips around the sink hole (a solid slab hides the bowl)
  g.add(box(0.56, 0.04, 0.6, top, -0.52, 0.88, -0.05, 0.006), box(0.56, 0.04, 0.6, top, 0.52, 0.88, -0.05, 0.006));
  g.add(box(0.48, 0.04, 0.16, top, 0, 0.88, -0.27, 0.006), box(0.48, 0.04, 0.12, top, 0, 0.88, 0.19, 0.006));
  g.add(box(1.6, 0.76, 0.56, std(0x22324a, { roughness: 0.5 }), 0, 0.38, -0.06, 0.01));
  const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.2, 40, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std(0xffffff, { roughness: 0.1, side: THREE.DoubleSide })); bowl.scale.set(1.1, 0.5, 0.75); bowl.position.set(0, 0.905, -0.02); g.add(bowl);
  const chrome = std(0xdfe6ee, { metalness: 1, roughness: 0.12 });
  const tap = cyl(0.014, 0.018, 0.16, chrome); tap.position.set(0, 0.98, -0.25); g.add(tap);
  const sp = cyl(0.011, 0.011, 0.12, chrome); sp.rotation.x = Math.PI / 2; sp.position.set(0, 1.055, -0.2); g.add(sp);
  const mir = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.8), std(0xcfe2f2, { metalness: 0.9, roughness: 0.05 })); mir.position.set(0, 1.55, -0.34); g.add(mir);
  g.add(box(0.94, 0.84, 0.01, std(0xffffff), 0, 1.55, -0.347));
  const cupM = std(0xf2c230, { roughness: 0.3 }); const cup = cyl(0.035, 0.03, 0.1, cupM); cup.position.set(0.5, 0.95, -0.2); g.add(cup);
  const lamp = new THREE.PointLight(0xfff4e0, 3, 3, 1.5); lamp.position.set(0, 2.1, 0.2); g.add(lamp);
  shadowAll(g); scene.add(g); return g;
}

// ---------- filling line ----------
// a steel carousel table; pucks with tubes standing CAP DOWN, open end up. slot(i) gives the puck position.
export function fillLine(n = 8, R = 0.35) {
  const g = new THREE.Group(); const steel = std(0xc8d0d8, { metalness: 0.85, roughness: 0.25 });
  const table = cyl(R + 0.08, R + 0.08, 0.04, steel, 64); table.position.y = 0.88; g.add(table);
  { const leg = cyl(0.05, 0.07, 0.88, std(0x5a6470, { metalness: 0.6, roughness: 0.4 })); leg.position.y = 0.44; g.add(leg); }
  const rot = new THREE.Group(); rot.position.y = 0.9; g.add(rot);
  const tubes = [];
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, p = new THREE.Group(); p.position.set(Math.sin(a) * R, 0, Math.cos(a) * R);
    const puck = cyl(0.026, 0.026, 0.05, std(0x2c6fd8, { roughness: 0.4 })); puck.position.y = 0.025; p.add(puck);
    const t = tube({ flat: 0 }); t.rotation.x = Math.PI; t.position.y = 0.05 + 0.03; p.add(t);   // cap down in the puck
    rot.add(p); tubes.push(t);
  }
  g.userData = { rot, tubes, R, n };
  shadowAll(g); return g;
}
// the filling head: steel block, 3 hoses (red/white/blue) up into the ceiling, nozzle pointing down at local origin
export function nozzle() {
  const g = new THREE.Group(); const steel = std(0xd4dbe2, { metalness: 0.9, roughness: 0.2 });
  const tip = cyl(0.009, 0.009, 0.08, steel, 40); tip.position.y = 0.04; g.add(tip);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.0089, 40), new THREE.MeshStandardMaterial({ map: pieTex(), roughness: 0.4 })); face.rotation.x = Math.PI / 2; face.position.y = -0.0005; g.add(face);
  g.add(box(0.07, 0.05, 0.06, steel, 0, 0.1, 0, 0.006));
  [[RED, -0.02], [WHITE, 0], [BLUE, 0.02]].forEach(([col, x]) => {
    const c = new THREE.CatmullRomCurve3([V(x, 0.12, 0), V(x * 1.5, 0.2, -0.01), V(x * 4, 0.3, -0.06), V(x * 6, 0.5, -0.1)]);
    const h = new THREE.Mesh(new THREE.TubeGeometry(c, 30, 0.008, 12), std(new THREE.Color(col), { roughness: 0.35 })); g.add(h);
  });
  shadowAll(g); return g;
}
// hot sealing jaws: two steel bars that close along X; glow(k) lights their inner faces orange
export function jaws() {
  const g = new THREE.Group(); const steel = std(0x9aa4ae, { metalness: 0.85, roughness: 0.3 });
  const hot = new THREE.MeshStandardMaterial({ color: 0x4a2a1a, emissive: 0xff5a10, emissiveIntensity: 0, roughness: 0.4 });
  const L = new THREE.Group(), R = new THREE.Group();
  for (const [s, grp] of [[-1, L], [1, R]]) {
    grp.add(box(0.03, 0.03, 0.08, steel, s * 0.017, 0, 0, 0.003));
    const f = box(0.004, 0.026, 0.078, hot, s * 0.0015, 0, 0); grp.add(f);
    g.add(grp);
  }
  g.userData = { set(open, heat) { L.position.x = -open; R.position.x = open; hot.emissiveIntensity = heat * 2.2; } };
  shadowAll(g); return g;
}
// factory backdrop: bright white hall with blue stripes + a far line of tubes
export function factoryHall(scene) {
  const g = new THREE.Group();
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), std(0xdfe4ea, { roughness: 0.35 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(20, 6), std(0xf4f6f8, { roughness: 0.8 })); wall.position.set(0, 3, -2.5); g.add(wall);
  g.add(box(20, 0.25, 0.02, std(0x1846b8), 0, 1.4, -2.49));
  for (let i = 0; i < 6; i++) { const l = box(0.9, 0.04, 0.2, new THREE.MeshBasicMaterial({ color: 0xffffff }), -2.5 + i, 3.2, -1); g.add(l); }
  scene.add(g); return g;
}
// big clean arrow (for "all move together"), points along +x, length 1
export function arrow(col = 0xffd21a) {
  const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: col, toneMapped: false });
  const s = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.12, 0.02), m); s.position.x = 0.375; g.add(s);
  const sh = new THREE.Shape(); sh.moveTo(0, -0.2); sh.lineTo(0.3, 0); sh.lineTo(0, 0.2); sh.lineTo(0, -0.2);
  const h = new THREE.Mesh(new THREE.ShapeGeometry(sh), m); h.position.x = 0.7; g.add(h);
  return g;
}
