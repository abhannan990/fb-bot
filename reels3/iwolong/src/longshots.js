// Iwo Jima long video, chapter 2 sample (24 Dec 2026): "the island and the tunnels", 16:9, voice 31.
// abdul: "use pictures (real footage) which you did perfectly, but we need our effects also".
// So: our 3D shots (map dive, island, x-ray tunnels, Suribachi cutaway, bunker) between real 1945 footage shots.
// Footage shots (kind 'film') render only the graphics layer here; iwo/sample.py lays it over the footage with ffmpeg.
// Island shape is a hand-drawn approximation of Iwo Jima (about 8 km SW-NE, Suribachi at the SW tip), heights x2.5.
import * as THREE from 'three';
export const CAPTIONS = [];
export const LABELS = [];
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), rg = (t, a, b) => cl((t - a) / (b - a));
const eo = x => 1 - (1 - cl(x)) ** 3, eio = x => { x = cl(x); return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; };
const lerp = (a, b, k) => a + (b - a) * k;
const F = `font-family:Lab,Cap,sans-serif;font-weight:900;`;
const W = 1280, H = 720;
const TL = new THREE.TextureLoader();
const [PAC, KURI] = await Promise.all(['./assets/pacific.jpg', './assets/kuribayashi.jpg'].map(u => TL.loadAsync(u)));
PAC.colorSpace = KURI.colorSpace = THREE.SRGBColorSpace; PAC.anisotropy = 8;

// ---------- timeline (local seconds; line times from master.json minus 45.4) ----------
import { STARTS, DUR, HITS } from './timing.js';   // written by iwo/sample.py from the chapter's voice timeline
const KINDS = [['map'], ['film', 'airfield'], ['photo'], ['film', 'beach'], ['shore'], ['men'], ['film', 'dig'], ['tunnels'], ['tunnel'], ['suribachi'], ['film', 'arcs'], ['vow']];
export const PLANT = KINDS.map((k, i) => [STARTS[i], i + 1 < STARTS.length ? STARTS[i + 1] : DUR, ...k]);
const hit = (name, i) => HITS[name] - STARTS[i];   // key word, in the shot's own seconds
export const DURATION = DUR;
export const FADES = [[-1, -0.5, -0.2, 0.5], [DURATION - 1.8, DURATION - 0.2, DURATION, DURATION + 1]];

// ---------- island ----------
const RING = [[-0.6, 0.0], [-0.45, -0.45], [0, -0.62], [0.45, -0.4], [0.7, 0.1], [1.2, 0.5], [1.9, 0.85], [2.6, 1.2], [3.4, 1.55], [4.2, 2.05],
  [4.9, 2.8], [5.35, 3.6], [5.45, 4.4], [5.05, 5.1], [4.35, 5.6], [3.55, 5.85], [2.8, 5.65], [2.2, 5.05], [1.7, 4.2], [1.15, 3.2], [0.65, 2.2],
  [0.25, 1.4], [-0.3, 0.7]];
const CX = 2.4, CZ = 2.6;                                   // island centre -> world origin; x east, z south (so north = -z)
const ISL = RING.map(([x, y]) => [x - CX, -(y - CZ)]);
const SURI = [-CX, CZ];                                     // Suribachi centre in world x,z
function inside(x, z) { let c = false; for (let i = 0, j = ISL.length - 1; i < ISL.length; j = i++) { const [xi, zi] = ISL[i], [xj, zj] = ISL[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; }
function edge(x, z) { let m = 1e9; for (let i = 0, j = ISL.length - 1; i < ISL.length; j = i++) { const [ax, az] = ISL[j], [bx, bz] = ISL[i]; const dx = bx - ax, dz = bz - az; const k = cl(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); m = Math.min(m, Math.hypot(x - ax - k * dx, z - az - k * dz)); } return m; }
function hash(x, z) { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x, z) { const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi; const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  return lerp(lerp(hash(xi, zi), hash(xi + 1, zi), u), lerp(hash(xi, zi + 1), hash(xi + 1, zi + 1), u), v); }
const fbm = (x, z) => vnoise(x, z) * 0.5 + vnoise(x * 2.1, z * 2.1) * 0.25 + vnoise(x * 4.3, z * 4.3) * 0.125 + vnoise(x * 9.1, z * 9.1) * 0.0625;
export function hgt(x, z) {
  const ds = Math.hypot(x - SURI[0], z - SURI[1]);
  const cone = ds < 0.75 ? 0.62 * Math.pow(1 - ds / 0.75, 1.15) - (ds < 0.16 ? 0.1 * (1 - ds / 0.16) : 0) : 0;   // crater on top
  if (!inside(x, z) && ds > 0.62) return -0.06 - Math.min(0.3, edge(x, z) * 0.5);
  const e = Math.min(1, edge(x, z) / 0.35);
  const north = cl((-z + 0.6) / 2.2);                       // the northern plateau rises
  const plateau = 0.03 + 0.3 * eio(north) * e + 0.12 * (fbm(x * 2.2, z * 2.2) - 0.3) * e * (0.4 + north) + 0.03 * fbm(x * 9, z * 9) * e;
  return Math.max(cone, plateau * e + 0.004);
}
function terrain(n = 360, size = 7.6) {
  const g = new THREE.PlaneGeometry(size, size, n, n); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i), y = hgt(x, z); p.setY(i, y);
    const r = fbm(x * 9, z * 9), sand = y < 0.035;
    const c = y < 0 ? [0.1, 0.11, 0.11] : sand ? [0.09 + r * 0.04, 0.085 + r * 0.035, 0.08 + r * 0.03] :
      [lerp(0.13, 0.2, r) + 0.06 * cl(y * 2), lerp(0.12, 0.19, r) + 0.05 * cl((-z) * 0.4), lerp(0.1, 0.13, r)];
    col.set(c, i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const TERR = terrain();
function landOnly(g) {   // x-ray: keep only triangles on the island (no square of sea)
  const p = g.attributes.position, idx = g.index.array, keep = [];
  for (let i = 0; i < idx.length; i += 3) if (p.getY(idx[i]) > 0 || p.getY(idx[i + 1]) > 0 || p.getY(idx[i + 2]) > 0) keep.push(idx[i], idx[i + 1], idx[i + 2]);
  const h = g.clone(); h.setIndex(keep); return h;
}
const TERRX = landOnly(TERR);
const SURF = (() => {
  const N = 1024, size = 7.6, col = new Uint8Array(N * N * 4), bmp = new Uint8Array(N * N * 4);
  const cr = []; for (let i = 0; i < 900; i++) { const a = Math.sin(i * 12.9898) * 43758.5; const b = Math.sin(i * 78.233) * 12345.7; cr.push([(a - Math.floor(a)) * 7.6 - 3.8, (b - Math.floor(b)) * 7.6 - 3.8, 0.008 + ((a * 7) % 1 + 1) % 1 * 0.025]); }
  const CRA = new Float32Array(N * N), px = N / size;
  for (const [cx, cz, r] of cr) { const ci = (cx / size + 0.5) * N, cj = (cz / size + 0.5) * N, R = Math.ceil(r * 1.4 * px);
    for (let j = Math.max(0, Math.floor(cj - R)); j < Math.min(N, cj + R); j++) for (let i = Math.max(0, Math.floor(ci - R)); i < Math.min(N, ci + R); i++) {
      const d = Math.hypot(i - ci, j - cj) / px; CRA[j * N + i] += d < r ? -0.6 * (1 - (d / r) ** 2) : d < r * 1.4 ? 0.25 * (1 - (d - r) / (0.4 * r)) : 0; } }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = (i / N - 0.5) * size, z = (0.5 - j / N) * size, y = hgt(x, z), k = (j * N + i) * 4;
    let b = fbm(x * 30, z * 30) * 0.7 + fbm(x * 90, z * 90) * 0.3 + CRA[j * N + i];
    const shore = y > 0 && y < 0.03, scrub = cl((-z + 0.2) / 2) * cl((y - 0.08) * 8) * fbm(x * 14, z * 14);
    let c = y <= 0 ? [40, 70, 80] : shore ? [52, 48, 44] : [70 + b * 40, 64 + b * 34, 56 + b * 28];
    c = c.map((v, q) => v * (1 - scrub * 0.6) + [70, 78, 44][q] * scrub * 0.6);
        col.set([...c.map(v => Math.max(0, Math.min(255, v))), 255], k); const bv = Math.max(0, Math.min(255, 128 + b * 90)); bmp.set([bv, bv, bv, 255], k);
  }
  const t1 = new THREE.DataTexture(col, N, N), t2 = new THREE.DataTexture(bmp, N, N); [t1, t2].forEach(t => { t.flipY = false; t.needsUpdate = true; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; });
  t1.colorSpace = THREE.SRGBColorSpace; return [t1, t2];
})();
function sea(scene, c = 0x1b4a63) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: c, roughness: 0.22, metalness: 0.1 }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.0; scene.add(m); return m;
}
function island(scene, xray = false) {
  const mat = xray ? new THREE.MeshBasicMaterial({ color: 0x5fc8ff, transparent: true, opacity: 0.1, depthWrite: false })
    : new THREE.MeshStandardMaterial({ map: SURF[0], bumpMap: SURF[1], bumpScale: 2.5, roughness: 0.95, metalness: 0, envMapIntensity: 0.35 });
  const m = new THREE.Mesh(xray ? TERRX : TERR, mat); m.receiveShadow = m.castShadow = !xray; scene.add(m);
  if (xray) { const w = new THREE.Mesh(landOnly(terrain(110)), new THREE.MeshBasicMaterial({ color: 0x7fd6ff, wireframe: true, transparent: true, opacity: 0.16, depthWrite: false })); scene.add(w); m.userData.wire = w; }
  // airfields: No.1 just north of the neck, No.2 in the middle of the plateau
  if (!xray) for (const [x, z, a, L] of [[-0.75, 0.55, 0.62, 1.5], [0.55, -0.45, 0.2, 1.6], [1.05, -0.2, -0.75, 1.3]]) {
    const s = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.09), new THREE.MeshStandardMaterial({ color: 0x8a8176, roughness: 1 }));
    s.rotation.set(-Math.PI / 2, 0, a); s.position.set(x, hgt(x, z) + 0.012, z); scene.add(s);
  }
  return m;
}
function darkScene(c = 0x06101c) {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(c);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 16, 8), new THREE.MeshBasicMaterial({ color: c, side: THREE.BackSide })); scene.add(sky); scene.userData.sky = sky;
  scene.add(new THREE.HemisphereLight(0x9fc4ff, 0x101820, 0.9)); const k = new THREE.DirectionalLight(0xffffff, 1.2); k.position.set(-3, 6, 4); scene.add(k); return scene;
}
function dayScene(makeStage) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-6, 2.6, 2], sun: 3.0 }); const s = scene.userData.sky.material.uniforms;
  s.top.value.set(0x2f6f9e); s.mid.value.set(0x6fa6c8); s.horizon.value.set(0xc9d9dd); s.floorC.value.set(0x9fb6bf);
  scene.fog = new THREE.Fog(0xb8cdd3, 14, 40); return scene;
}
function camAt(cam, p, look) { cam.position.set(...p); cam.lookAt(...look); }
function screen(cam, v) { const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z < 1]; }
const tag = (x, y, txt, k, col = '#ffd23f', size = 30, sub = '') => k <= 0 ? '' : `<div style="position:absolute;left:${x}px;top:${y}px;transform:translate(-50%,-100%) translateY(${(1 - k) * 14}px);opacity:${k};text-align:center;${F}">
  <div style="font-size:${size}px;color:#fff;background:rgba(8,14,26,.82);padding:7px 16px 6px;border-bottom:5px solid ${col};letter-spacing:1.5px;white-space:nowrap">${txt}</div>
  ${sub ? `<div style="font-size:${size * 0.6}px;color:${col};margin-top:4px;letter-spacing:2px;text-shadow:0 2px 8px #000">${sub}</div>` : ''}
  <div style="width:3px;height:${26 * k}px;background:${col};margin:0 auto"></div><div style="width:12px;height:12px;border-radius:50%;background:${col};margin:-2px auto 0;box-shadow:0 0 14px ${col}"></div></div>`;
const big = (txt, k, sub = '', top = 70, col = '#ffd23f') => k <= 0 ? '' : `<div style="position:absolute;left:0;right:0;top:${top}px;text-align:center;opacity:${k};transform:scale(${1.18 - 0.18 * eo(k)});${F}">
  <div style="font-size:84px;line-height:1;color:${col};-webkit-text-stroke:5px #000;paint-order:stroke fill;text-shadow:0 8px 26px rgba(0,0,0,.7)">${txt}</div>
  ${sub ? `<div style="display:inline-block;margin-top:10px;font-size:30px;color:#fff;background:rgba(8,14,26,.82);padding:8px 18px;letter-spacing:3px">${sub}</div>` : ''}</div>`;
const num = (n) => Math.round(n).toLocaleString('en-US');
function glowLine(points, color, radius, seg = 400) {
  const c = new THREE.CatmullRomCurve3(points); const g = new THREE.TubeGeometry(c, seg, radius, 8, false);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, toneMapped: false })); m.userData.curve = c; m.userData.n = g.index.count; return m;
}
const grow = (m, k) => m.geometry.setDrawRange(0, Math.floor(m.userData.n * cl(k) / 6) * 6);
function ring(color, r = 0.2) { const m = new THREE.Mesh(new THREE.RingGeometry(r * 0.75, r, 48), new THREE.MeshBasicMaterial({ color, transparent: true, toneMapped: false, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; return m; }

// ---------- shot builders ----------
const B = {};
B.map = ({}) => {   // the Pacific: B-29 bases on the Marianas, Tokyo, Iwo Jima halfway; camera dives onto the island
  const scene = darkScene(0x040a14), cam = new THREE.PerspectiveCamera(40, W / H, 0.001, 200);
  const tex = PAC;
  const S = 30, map = new THREE.Mesh(new THREE.PlaneGeometry(S, S), new THREE.MeshBasicMaterial({ map: tex })); map.rotation.x = -Math.PI / 2; scene.add(map); const ocean = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshBasicMaterial({ color: 0x102c46 })); ocean.rotation.x = -Math.PI / 2; ocean.position.y = -0.03; scene.add(ocean);
  const P = (lon, lat, y = 0) => new THREE.Vector3((lon - 142) / 40 * S, y, -(lat - 25) / 40 * S);
  const iwo = P(141.32, 24.78), sai = P(145.7, 15.1), tok = P(139.7, 35.7);
  const mid = sai.clone().lerp(tok, 0.5); mid.y = 2.2;
  const route = glowLine([sai, sai.clone().lerp(mid, 0.5).setY(1.5), mid, tok.clone().lerp(mid, 0.5).setY(1.5), tok], 0xffc23a, 0.045); scene.add(route);
  const rings = [sai, tok, iwo].map((p, i) => { const r = ring(i === 2 ? 0xff4b3a : 0xffc23a, i === 2 ? 0.5 : 0.35); r.position.copy(p).setY(0.02); scene.add(r); return r; });
  const mini = new THREE.Mesh(TERR, new THREE.MeshStandardMaterial({ map: SURF[0], bumpMap: SURF[1], roughness: 0.9 })); mini.scale.setScalar(0.0068); mini.position.copy(iwo).setY(0.001); scene.add(mini);
  scene.add(new THREE.AmbientLight(0xffffff, 0.6));
  const plane = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.5, 4), new THREE.MeshBasicMaterial({ color: 0xffffff })); scene.add(plane);
  return { scene, camera: cam, update(t) {
    const k = eio(rg(t, 4.2, 7.9));
    const hy = 30 * Math.pow(0.06 / 30, k), kt = eo(rg(t, 4.0, 5.6)), tx = lerp(1, iwo.x, kt), tz = lerp(0, iwo.z, kt); camAt(cam, [tx + hy * 0.05, hy, tz + hy * 0.45], [tx, 0, tz]); cam.near = Math.max(0.0005, hy * 0.05); cam.far = 200;
    grow(route, rg(t, 0.4, 2.6)); const u = cl(rg(t, 0.6, 3.2)); plane.position.copy(route.userData.curve.getPoint(u)); plane.lookAt(route.userData.curve.getPoint(Math.min(1, u + 0.01))); plane.rotateX(Math.PI / 2); plane.visible = t > 0.6 && u < 1;
    rings.forEach((r, i) => { const p = (t * 0.9 + i * 0.3) % 1; r.scale.setScalar(1 + p * 1.6); r.material.opacity = (1 - p) * (i === 2 ? rg(t, 2.6, 3.0) : rg(t, 0.2, 0.6)) * (1 - rg(t, 4.6, 5.2)); r.visible = t < 5.2; });
    let g = '';
    const lab = (v, txt, a, sub, col) => { const [x, y, ok] = screen(cam, v); if (ok && x > 40 && x < W - 40 && y > 60 && y < H) g += tag(x, y - 8, txt, eo(rg(t, a, a + 0.4)) * (1 - rg(t, 6.4, 6.9)), col, 26, sub); };
    lab(sai, 'SAIPAN · TINIAN', 0.3, 'B-29 BOMBER BASES'); lab(tok, 'TOKYO', 1.0); lab(iwo, 'IWO JIMA', 2.6, 'HALFWAY', '#ff5a46');
    if (t > 3.2) g += `<div style="position:absolute;left:${W / 2 - 170}px;bottom:46px;width:340px;text-align:center;${F}font-size:26px;color:#fff;opacity:${eo(rg(t, 3.3, 3.7)) * (1 - rg(t, 6.2, 6.6))};background:rgba(8,14,26,.8);padding:8px;letter-spacing:2px">1,300 MILES OF OCEAN</div>`;
    g += big('IWO JIMA', eo(rg(t, 6.9, 7.3)), '8 SQUARE MILES', 60, '#ffd23f');
    return { gfx: g, night: 0, bloom: 0.9, exposure: 1.1 };
  } };
};
B.photo = ({}) => {   // Kuribayashi's portrait on the island map, slow dolly, light sweep
  const scene = darkScene(0x0b0b0c), cam = new THREE.PerspectiveCamera(32, W / H, 0.05, 200);
  const tex = KURI, mt = PAC;
  const table = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshStandardMaterial({ map: mt, roughness: 0.9 })); table.rotation.x = -Math.PI / 2; scene.add(table);
  const ph = new THREE.Group(); const card = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.012, 1.9), new THREE.MeshStandardMaterial({ color: 0xe9e1cf, roughness: 0.8 })); ph.add(card);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(1.32, 1.68), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 })); pic.rotation.x = -Math.PI / 2; pic.position.y = 0.007; ph.add(pic);
  ph.position.set(0.1, 0.02, 0); ph.rotation.y = 0.08; scene.add(ph);
  const spot = new THREE.SpotLight(0xffe2b0, 40, 12, 0.5, 0.6); spot.position.set(-1.5, 4, 1.5); spot.target = ph; scene.add(spot); scene.children.filter(c => c.isHemisphereLight).forEach(h => h.intensity = 0.25);
  return { scene, camera: cam, update(t) {
    camAt(cam, [lerp(-0.35, 0.25, t / 4.8), lerp(3.6, 2.6, eio(t / 4.8)), lerp(1.6, 0.9, t / 4.8)], [0.1, 0, 0]);
    spot.position.x = lerp(-2, 1.5, t / 4.8);
    const g = `<div style="position:absolute;left:70px;bottom:70px;${F}opacity:${eo(rg(t, 0.8, 1.3))}"><div style="font-size:46px;color:#fff;text-shadow:0 4px 18px #000">GEN. TADAMICHI KURIBAYASHI</div>
      <div style="font-size:26px;color:#ffd23f;letter-spacing:3px;margin-top:6px">SENT TO HOLD IWO JIMA · 1944</div></div>`;
    return { gfx: g, night: 0, bloom: 0.2, exposure: 1.0, dof: { focus: 2.8, aperture: 0.0025, maxblur: 0.008 } };
  } };
};
B.shore = ({ makeStage }) => {   // the defence line leaves the beach and moves into the hills
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(36, W / H, 0.02, 200); sea(scene); island(scene);
  const beach = [[0.9, 0.45], [1.6, 0.8], [2.3, 1.15], [3.0, 1.45], [3.8, 1.85]].map(([x, y]) => new THREE.Vector3(x - CX, 0, -(y - CZ)));
  const hills = [[0.3, 1.9], [1.1, 2.7], [1.9, 3.3], [2.9, 3.9], [3.9, 4.3]].map(([x, y]) => new THREE.Vector3(x - CX, 0, -(y - CZ)));
  const dash = new THREE.Group(); scene.add(dash); const dots = [];
  for (let i = 0; i < 40; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.03, 0.05), new THREE.MeshBasicMaterial({ color: 0xff3b30, toneMapped: false })); dash.add(m); dots.push(m); }
  const arrows = []; for (let i = 0; i < 4; i++) { const a = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.3, 3), new THREE.MeshBasicMaterial({ color: 0x4fb6ff, toneMapped: false })); scene.add(a); arrows.push(a); }
  return { scene, camera: cam, update(t) {
    camAt(cam, [lerp(4.4, 3.6, t / 3.2), 2.6, lerp(4.8, 4.2, t / 3.2)], [-0.6, 0.1, 0.4]);
    const k = eio(rg(t, 0.9, 2.4));
    dots.forEach((d, i) => { const u = i / 39, f = u * 4, j = Math.min(3, Math.floor(f)), r = f - j;
      const a = beach[j].clone().lerp(beach[j + 1], r), b = hills[j].clone().lerp(hills[j + 1], r), p = a.lerp(b, k);
      d.position.set(p.x, hgt(p.x, p.z) + 0.04, p.z); d.visible = i % 2 === 0; d.lookAt(b.x, d.position.y, b.z); });
    arrows.forEach((a, i) => { const s = beach[i].clone().add(new THREE.Vector3(1.1, 0, 0.9)); const u = rg(t, 0.2 + i * 0.12, 1.6 + i * 0.12); const p = s.clone().lerp(beach[i], eo(u));
      a.position.set(p.x, 0.06, p.z); a.lookAt(beach[i].x, 0.06, beach[i].z); a.rotateX(Math.PI / 2); a.visible = u > 0; });
    const q = eo(rg(t, 0.8, 1.2)); let g = `<div style="position:absolute;left:70px;bottom:64px;${F}opacity:${q};transform:translateX(${(1 - q) * -40}px)"><div style="font-size:22px;color:#ff5a46;letter-spacing:4px">DEFENCE LINE</div><div style="font-size:40px;color:#fff;text-shadow:0 4px 14px #000">PULLED BACK INTO THE HILLS</div></div>`;
    return { gfx: g, night: 0, bloom: 0.5, exposure: 0.95 };
  } };
};
// tunnels: random walks under the plateau and Suribachi (seeded)
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function walk(x, z, n, step) { const pts = []; let a = rnd() * 6.28; for (let i = 0; i < n; i++) { a += (rnd() - 0.5) * 1.1; const nx = x + Math.cos(a) * step, nz = z + Math.sin(a) * step; if (inside(nx, nz) && edge(nx, nz) > 0.15) { x = nx; z = nz; } else a += 2.2; pts.push(new THREE.Vector3(x, hgt(x, z) - 0.06 - rnd() * 0.05, z)); } return pts; }
const TUN = []; for (let i = 0; i < 26; i++) { const n = ISL.length; let x, z; do { x = -2.6 + rnd() * 5.6; z = -3.4 + rnd() * 6.4; } while (!inside(x, z) || edge(x, z) < 0.3); TUN.push(walk(x, z, 12 + Math.floor(rnd() * 10), 0.13)); }
TUN.push(walk(SURI[0], SURI[1], 10, 0.08));
B.men = ({}) => {   // x-ray island: 21,000 men go underground
  const scene = darkScene(0x061320), cam = new THREE.PerspectiveCamera(34, W / H, 0.02, 200); const isl = island(scene, true);
  const N = 2400, pos = new Float32Array(N * 3), from = [], to = [];
  for (let i = 0; i < N; i++) { let x, z; do { x = -2.8 + rnd() * 6; z = -3.4 + rnd() * 6.6; } while (!inside(x, z)); from.push([x, hgt(x, z) + 0.02, z]); const tp = TUN[i % TUN.length]; const q = tp[Math.floor(rnd() * tp.length)]; to.push([q.x + (rnd() - 0.5) * 0.04, q.y, q.z + (rnd() - 0.5) * 0.04]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffc44d, size: 0.035, toneMapped: false, transparent: true, opacity: 0.95 })); scene.add(pts);
  return { scene, camera: cam, update(t) {
    camAt(cam, [lerp(6.4, 5.8, t / 3.1), lerp(6.4, 5.4, t / 3.1), lerp(6.0, 5.4, t / 3.1)], [0, -0.2, 0.2]);
    for (let i = 0; i < N; i++) { const k = eio(rg(t, 0.6 + (i % 50) * 0.02, 2.2 + (i % 50) * 0.02)); for (let j = 0; j < 3; j++) pos[i * 3 + j] = lerp(from[i][j], to[i][j], k); }
    g.attributes.position.needsUpdate = true;
    const h = hit('thousand', 5); const k = rg(t, 0.2, h + 0.15); const gx = big(num(21000 * eo(k)), eo(rg(t, 0.1, 0.4)), 'MEN WENT UNDERGROUND', 40);
    return { gfx: gx, night: 0, bloom: 1.0, exposure: 1.0 };
  } };
};
B.tunnels = ({}) => {   // the network grows: 11 miles of tunnels (amber, old-map look: not the blue of the shot before)
  const scene = darkScene(0x0d0804), cam = new THREE.PerspectiveCamera(34, W / H, 0.02, 200); const isl = island(scene, true);
  isl.material.color.set(0xd08a3a); isl.material.opacity = 0.08; isl.userData.wire.material.color.set(0xe0a050); isl.userData.wire.material.opacity = 0.13;
  const lines = TUN.map(p => { const m = glowLine(p, 0xffe9a8, 0.018, 120); scene.add(m); return m; });
  const lamps = TUN.map(p => { const r = ring(0xffd23f, 0.06); const q = p[0]; r.position.set(q.x, hgt(q.x, q.z) + 0.01, q.z); scene.add(r); return r; });
  return { scene, camera: cam, update(t) {
    const a = 0.75 + t * 0.09; camAt(cam, [Math.cos(a) * 7.6, 5.6, Math.sin(a) * 7.6], [0, -0.2, 0]);
    const he = hit('eleven', 7); lines.forEach((m, i) => grow(m, rg(t, 0.1 + (i % 9) * 0.1, he - 0.9 + (i % 9) * 0.1)));
    lamps.forEach((r, i) => { const p = (t * 1.2 + i * 0.17) % 1; r.scale.setScalar(1 + p * 2); r.material.opacity = (1 - p) * rg(t, 0.3, 0.8); });
    const k = rg(t, 0.1, he + 0.1); return { gfx: big(`${Math.round(11 * eo(k))} MILES`, eo(rg(t, 0.2, 0.5)), 'OF TUNNELS UNDER THE ISLAND', 40), night: 0, bloom: 1.2, exposure: 1.0 };
  } };
};
B.cave = ({}) => {   // one cave: 800 feet, 14 exits (a block of ground cut open)
  const scene = darkScene(0x0a0f16), cam = new THREE.PerspectiveCamera(34, W / H, 0.02, 200);
  const L = 6, block = new THREE.Mesh(new THREE.BoxGeometry(L + 0.6, 1.4, 1.6), new THREE.MeshStandardMaterial({ color: 0x3a3430, roughness: 1, transparent: true, opacity: 0.28, depthWrite: false }));
  block.position.y = -0.7; scene.add(block); const ed = new THREE.LineSegments(new THREE.EdgesGeometry(block.geometry), new THREE.LineBasicMaterial({ color: 0x8fb8d8, transparent: true, opacity: 0.6 })); ed.position.copy(block.position); scene.add(ed);
  const top = new THREE.Mesh(new THREE.BoxGeometry(L + 0.6, 0.06, 1.6), new THREE.MeshStandardMaterial({ color: 0x6a5a4a, roughness: 1 })); top.position.y = 0.0; scene.add(top);
  const path = []; for (let i = 0; i <= 24; i++) { const u = i / 24; path.push(new THREE.Vector3(-L / 2 + u * L, -0.9 + Math.sin(u * 9) * 0.12, Math.sin(u * 5.3) * 0.35)); }
  const tun = glowLine(path, 0xff8a2a, 0.07, 300); scene.add(tun);
  const exits = []; for (let i = 0; i < 14; i++) { const u = (i + 0.5) / 14; const p = tun.userData.curve.getPoint(u);
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, -p.y, 8), new THREE.MeshBasicMaterial({ color: 0xffb347, toneMapped: false })); s.position.set(p.x, p.y / 2, p.z); scene.add(s);
    const r = ring(0xff4b3a, 0.16); r.position.set(p.x, 0.04, p.z); scene.add(r); exits.push([s, r]); }
  return { scene, camera: cam, update(t) {
    camAt(cam, [lerp(-1.2, 1.0, t / 3.8), 2.4, 5.2], [0, -0.5, 0]);
    grow(tun, rg(t, 0.1, 1.2)); let n = 0;
    exits.forEach(([s, r], i) => { const k = rg(t, 1.0 + i * 0.13, 1.15 + i * 0.13); s.scale.y = Math.max(0.001, k); s.visible = k > 0; r.visible = k >= 1; if (k >= 1) n++; const p = (t * 1.3 + i * 0.2) % 1; r.scale.setScalar(1 + p); r.material.opacity = 1 - p; });
    return { gfx: big('800 FEET', eo(rg(t, 0.2, 0.5)), `ONE CAVE · ${n} EXITS`, 40), night: 0, bloom: 1.1, exposure: 1.1 };
  } };
};
B.suribachi = ({ makeStage }) => {   // Suribachi cut open: seven floors
  const scene = darkScene(0x0a121c), cam = new THREE.PerspectiveCamera(32, W / H, 0.02, 200);
  const prof = []; for (let i = 0; i <= 30; i++) { const r = i / 30 * 2.2; prof.push(new THREE.Vector2(Math.max(0.001, r), 1.7 * Math.pow(1 - r / 2.2, 1.1) - (r < 0.4 ? 0.3 * (1 - r / 0.4) : 0))); }
  prof.reverse();
  const lg = new THREE.LatheGeometry(prof, 96, Math.PI * 0.5, Math.PI * 1.5); { const q = lg.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i), r = Math.hypot(x, z); if (r > 0.05 && y > 0.02) { const f = 1 + (fbm(x * 3 + 7, z * 3 + y * 4) - 0.45) * 0.18; q.setX(i, x * f); q.setZ(i, z * f); q.setY(i, y + (fbm(x * 6, z * 6) - 0.4) * 0.05); } } lg.computeVertexNormals(); }
  const cone = new THREE.Mesh(lg, new THREE.MeshStandardMaterial({ color: 0x6b5a4c, roughness: 1, side: THREE.DoubleSide, flatShading: true, bumpMap: SURF[1], bumpScale: 2 })); scene.add(cone);
  const sh = new THREE.Shape(); sh.moveTo(-2.2, 0); prof.slice().reverse().forEach(p => sh.lineTo(-p.x, p.y)); prof.forEach(p => sh.lineTo(p.x, p.y)); sh.lineTo(2.2, 0);
  const cut = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshStandardMaterial({ color: 0x2b2420, roughness: 1, side: THREE.DoubleSide })); cut.rotation.y = 0; scene.add(cut);
  // the cut face is the x-y plane (z=0); floors sit just in front of it
  const floors = []; for (let i = 0; i < 7; i++) { const y = 0.2 + i * 0.17, w = 1.9 * Math.pow(1 - y / 1.75, 0.9) * 0.62;
    const f = new THREE.Mesh(new THREE.BoxGeometry(w * 2, 0.06, 0.04), new THREE.MeshBasicMaterial({ color: 0xffa23a, toneMapped: false })); f.position.set(0, y, 0.03); scene.add(f); floors.push(f); }
  const shaft = new THREE.Mesh(new THREE.BoxGeometry(0.07, 1.3, 0.04), new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false })); shaft.position.set(0.25, 0.85, 0.035); scene.add(shaft);
  const sea2 = sea(scene, 0x0f2c3e); sea2.position.y = -0.02; const kl = new THREE.DirectionalLight(0xffd7a8, 2.2); kl.position.set(3, 4, 5); scene.add(kl);
  return { scene, camera: cam, update(t) {
    camAt(cam, [lerp(1.4, 0.4, t / 4.1), lerp(1.4, 1.0, t / 4.1), lerp(5.6, 4.6, eio(t / 4.1))], [0, 0.75, 0]);
    const hs = hit('seven', 9), st0 = Math.max(0.3, hs - 2.0); let n = 0; floors.forEach((f, i) => { const k = eo(rg(t, st0 + (6 - i) * (hs - st0) / 6.5, st0 + 0.25 + (6 - i) * (hs - st0) / 6.5)); f.scale.x = Math.max(0.001, k); f.visible = k > 0; if (k > 0.5) n++; });
    shaft.scale.y = Math.max(0.001, eo(rg(t, 0.3, 2.6))); shaft.position.y = 1.5 - 0.65 * shaft.scale.y;
    return { gfx: big(`${Math.max(1, n)} ${n > 1 ? "FLOORS" : "FLOOR"} DEEP`, eo(rg(t, 0.4, 0.8)), 'INSIDE MOUNT SURIBACHI', 40), night: 0, bloom: 1.0, exposure: 1.2 };
  } };
};
B.bunker = ({ makeStage }) => {   // dusk: a concrete pillbox, the gun slit, push in to black; the vow
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(30, W / H, 0.01, 200);
  const s = scene.userData.sky.material.uniforms; s.top.value.set(0x1a2236); s.mid.value.set(0x5a4a52); s.horizon.value.set(0xd08a55); s.floorC.value.set(0x3a2e2a);
  scene.fog = new THREE.Fog(0x7a5a48, 4, 18); scene.userData.key.color.set(0xffa86a); scene.userData.key.intensity = 2.2; scene.userData.key.position.set(-6, 1.6, 3);
  const gnd = new THREE.Mesh(new THREE.PlaneGeometry(40, 40, 120, 120), new THREE.MeshStandardMaterial({ color: 0x2c2724, roughness: 1 })); gnd.rotation.x = -Math.PI / 2;
  const gp = gnd.geometry.attributes.position; for (let i = 0; i < gp.count; i++) gp.setZ(i, fbm(gp.getX(i) * 0.8, gp.getY(i) * 0.8) * 0.5 + Math.max(0, 0.7 - Math.hypot(gp.getX(i), gp.getY(i) + 0.3) * 0.35)); gnd.geometry.computeVertexNormals(); gnd.receiveShadow = true; scene.add(gnd);
  const conc = new THREE.MeshStandardMaterial({ color: 0x4a4541, roughness: 0.95, bumpMap: SURF[1], bumpScale: 3 });
  const box = new THREE.Group(); box.position.set(0, 1.05, 0); scene.add(box);
  const parts = [[2.4, 0.5, 1.8, 0, 0.55, 0], [2.4, 0.42, 1.8, 0, -0.5, 0], [0.9, 0.3, 0.2, -0.75, 0.15, 0.8], [0.9, 0.3, 0.2, 0.75, 0.15, 0.8]];
  for (const [w, h, d, x, y, z] of parts) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), conc); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; box.add(m); }
  const back = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.4, 1.6), new THREE.MeshStandardMaterial({ color: 0x050505 })); back.position.set(0, 0.15, -0.1); box.add(back);
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.045, 1.1, 16), new THREE.MeshStandardMaterial({ color: 0x1a1a1a, metalness: 0.7, roughness: 0.4 })); barrel.rotation.x = Math.PI / 2; barrel.position.set(0.05, 0.12, 0.85); box.add(barrel);
  const sand = new THREE.Mesh(new THREE.SphereGeometry(1.8, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x2f2925, roughness: 1 })); sand.scale.set(1.3, 0.55, 1.1); sand.position.set(0, 0.5, -1.9); scene.add(sand);
  return { scene, camera: cam, update(t) {
    const k = eio(rg(t, 0, 5.6)); camAt(cam, [lerp(1.2, 0.08, k), lerp(1.6, 1.2, k), lerp(7.5, 2.4, k)], [0.03, 1.15, 0.6]);
    barrel.position.x = 0.05 + Math.sin(t * 0.6) * 0.05 * rg(t, 1.5, 3);
    const q = eo(rg(t, 0.4, 0.9)) * (1 - rg(t, 5.6, 6.2));
    const g = q <= 0 ? '' : `<div style="position:absolute;left:0;right:0;top:90px;text-align:center;opacity:${q};${F}">
      <div style="font-size:30px;color:#ffd23f;letter-spacing:6px">THE VOW</div>
      <div style="font-size:72px;color:#fff;line-height:1.05;margin-top:12px;-webkit-text-stroke:4px #000;paint-order:stroke fill;text-shadow:0 8px 26px rgba(0,0,0,.8)">BEFORE YOU DIE,<br>KILL TEN OF THE ENEMY</div>
      <div style="margin-top:18px;font-size:44px;color:#ff4b3a;letter-spacing:10px">${'|'.repeat(Math.min(10, Math.floor(rg(t, hit('kill', 11) - 0.2, hit('enemy', 11) + 0.6) * 10 + 0.001)))}</div></div>`;
    return { gfx: g, night: 0, bloom: 0.5, exposure: 1.0 };
  } };
};
B.vow = ({}) => {   // the whole network glows red, slow push towards Suribachi: the vow
  const scene = darkScene(0x12060a), cam = new THREE.PerspectiveCamera(34, W / H, 0.02, 200); island(scene, true);
  const lines = TUN.map(p => { const m = glowLine(p, 0xff3324, 0.02, 120); scene.add(m); return m; });
  return { scene, camera: cam, update(t) {
    const k = eio(rg(t, 0, 6.4)); camAt(cam, [lerp(4.0, -0.6, k), lerp(4.4, 1.3, k), lerp(5.0, 3.6, k)], [lerp(0, SURI[0], k), 0, lerp(0, SURI[1], k)]);
    lines.forEach((m, i) => m.material.color.setRGB(1, 0.2 + 0.15 * Math.sin(t * 3 + i), 0.12));
    const q = eo(rg(t, hit('vow', 11) - 1.0, hit('vow', 11) - 0.5)) * (1 - rg(t, 5.0, 5.8));
    const g = q <= 0 ? '' : `<div style="position:absolute;left:0;right:0;top:70px;text-align:center;opacity:${q};${F}">
      <div style="font-size:30px;color:#ffd23f;letter-spacing:6px">EVERY SOLDIER'S VOW</div>
      <div style="font-size:72px;color:#fff;line-height:1.05;margin-top:12px;-webkit-text-stroke:4px #000;paint-order:stroke fill;text-shadow:0 8px 26px rgba(0,0,0,.8)">BEFORE YOU DIE,<br>KILL TEN OF THE ENEMY</div>
      <div style="margin-top:18px;font-size:44px;color:#ff4b3a;letter-spacing:10px">${'|'.repeat(Math.min(10, Math.floor(rg(t, hit('kill', 11) - 0.2, hit('enemy', 11) + 0.6) * 10 + 0.001)))}</div></div>`;
    return { gfx: g, night: 0, bloom: 1.3, exposure: 1.0 };
  } };
};
B.tunnel = ({}) => {   // inside: one cave, 800 feet, lantern light, sulphur haze; daylight shafts = the 14 exits, counted as we fly under them
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0e0b06); scene.fog = new THREE.FogExp2(0x2b2410, 0.16);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 8, 4), new THREE.MeshBasicMaterial({ color: 0x0e0b06, side: THREE.BackSide })); scene.add(sky); scene.userData.sky = sky;
  scene.add(new THREE.HemisphereLight(0x8a7040, 0x100a05, 0.35));
  const pts = []; for (let i = 0; i <= 40; i++) pts.push(new THREE.Vector3(Math.sin(i * 0.31) * 1.2, Math.sin(i * 0.17) * 0.25, -i * 1.6));
  const path = new THREE.CatmullRomCurve3(pts), L = path.getLength();
  const tg = new THREE.TubeGeometry(path, 400, 1.1, 24, false); const q = tg.attributes.position, nn = tg.attributes.normal;
  for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i); const d = (fbm(x * 1.7 + z * 0.3, y * 1.7 + z * 0.9) - 0.45) * 0.55 + (fbm(x * 6, z * 6 + y * 6) - 0.45) * 0.12;
    q.setXYZ(i, x - nn.getX(i) * d, y - nn.getY(i) * d + (nn.getY(i) > 0.7 ? 0 : 0), z - nn.getZ(i) * d); }
  tg.computeVertexNormals();
  scene.add(new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ color: 0x6b5a40, roughness: 1, side: THREE.BackSide, bumpMap: SURF[1], bumpScale: 4 })));
  const wood = new THREE.MeshStandardMaterial({ color: 0x4a3220, roughness: 0.9 });
  const frames = [], lamps = [];
  for (let i = 1; i < 34; i++) { const u = i / 34, p = path.getPointAt(u), tn = path.getTangentAt(u); const g = new THREE.Group(); g.position.copy(p); g.lookAt(p.clone().add(tn));
    for (const x of [-0.82, 0.82]) { const post = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1.7, 0.14), wood); post.position.set(x, -0.15, 0); g.add(post); }
    const beam = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.16, 0.16), wood); beam.position.y = 0.72; g.add(beam); scene.add(g); frames.push(g);
    if (i % 4 === 2) { const l = new THREE.PointLight(0xffa040, 6, 6, 1.6); l.position.set(0.62, 0.45, 0).applyMatrix4(g.matrixWorld.clone()); g.updateMatrixWorld(); l.position.copy(new THREE.Vector3(0.62, 0.45, 0.1).applyMatrix4(g.matrixWorld)); scene.add(l);
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffc070, toneMapped: false })); bulb.position.copy(l.position); scene.add(bulb); lamps.push(l); } }
  const shafts = []; for (let i = 0; i < 14; i++) { const u = 0.12 + i * 0.055, p0 = path.getPointAt(u), tn0 = path.getTangentAt(u), side = new THREE.Vector3(-tn0.z, 0, tn0.x).normalize().multiplyScalar(i % 2 ? 0.55 : -0.55), p = p0.clone().add(side);
    const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.38, 1.9, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff0c0, transparent: true, opacity: 0.05, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    sh.position.set(p.x, p.y + 0.05, p.z); scene.add(sh);
    const hole = new THREE.Mesh(new THREE.CircleGeometry(0.13, 20), new THREE.MeshBasicMaterial({ color: 0xfff6d8, toneMapped: false })); hole.position.set(p.x, p.y + 0.97, p.z); hole.rotation.x = Math.PI / 2; scene.add(hole);
    const spot = new THREE.Mesh(new THREE.CircleGeometry(0.32, 24), new THREE.MeshBasicMaterial({ color: 0xffe7a8, transparent: true, opacity: 0.22, depthWrite: false, blending: THREE.AdditiveBlending })); spot.position.set(p.x, p.y - 0.86, p.z); spot.rotation.x = -Math.PI / 2; scene.add(spot);
    shafts.push([u, sh]); }
  const dust = new THREE.BufferGeometry(), DP = new Float32Array(900 * 3); for (let i = 0; i < 900; i++) { const p = path.getPointAt(Math.random()); DP.set([p.x + (Math.random() - 0.5) * 1.6, p.y + (Math.random() - 0.5) * 1.4, p.z + (Math.random() - 0.5) * 1.6], i * 3); }
  dust.setAttribute('position', new THREE.BufferAttribute(DP, 3)); scene.add(new THREE.Points(dust, new THREE.PointsMaterial({ color: 0xffd890, size: 0.011, transparent: true, opacity: 0.6 })));
  const cam = new THREE.PerspectiveCamera(62, W / H, 0.02, 200);
  return { scene, camera: cam, update(t) {
    const hx = hit('exits', 8), u = 0.06 + 0.86 * eio(rg(t, 0, hx + 0.6)) * 0.95; const p = path.getPointAt(u), a = path.getPointAt(Math.min(1, u + 0.03));
    cam.position.set(p.x, p.y - 0.12 + Math.sin(t * 2.1) * 0.02, p.z); cam.lookAt(a.x, a.y - 0.05, a.z); cam.rotateZ(Math.sin(t * 0.9) * 0.03);
    const n = Math.round(14 * rg(t, 0.4, hit('fourteen', 8)));
    lamps.forEach((l, i) => l.intensity = 6 * (0.85 + 0.15 * Math.sin(t * 13 + i * 2.7) * Math.sin(t * 7.3 + i)));
    const he = hit('eight', 8), k = eo(rg(t, he - 0.1, he + 0.3));
    const g = `<div style="position:absolute;right:70px;top:60px;text-align:right;${F}opacity:${k}"><div style="font-size:76px;color:#ffd23f;line-height:1;-webkit-text-stroke:4px #000;paint-order:stroke fill">800 FT</div>
      <div style="font-size:26px;color:#fff;background:rgba(8,14,26,.8);padding:6px 14px;margin-top:8px;display:inline-block;letter-spacing:2px">ONE CAVE</div></div>
      <div style="position:absolute;left:70px;bottom:60px;${F}"><div style="font-size:26px;color:#ffd23f;letter-spacing:4px">EXITS</div><div style="font-size:84px;color:#fff;line-height:1;-webkit-text-stroke:4px #000;paint-order:stroke fill">${Math.min(14, n)}</div></div>`;
    return { gfx: g, night: 0, bloom: 0.9, exposure: 1.25 };
  } };
};
// footage shots: graphics only (transparent layer over real 1945 film, laid over by iwo/sample.py)
const FILM = {
  airfield: t => tag(500, 395, 'AIRFIELD No. 1', eo(rg(t, hit('airfields', 1) - 0.2, hit('airfields', 1) + 0.2)), '#ffd23f', 28) + tag(895, 300, 'MOUNT SURIBACHI', eo(rg(t, 0.9, 1.3)), '#ffffff', 28),
  beach: t => { const hb = hit('beaches', 3); const k = eo(rg(t, hb - 1.4, hb - 1.0)), s = eo(rg(t, hb - 0.05, hb + 0.35)); return k <= 0 ? '' : `<div style="position:absolute;left:0;right:0;top:120px;text-align:center;opacity:${k};${F}">
    <span style="position:relative;display:inline-block;font-size:96px;color:#fff;-webkit-text-stroke:5px #000;paint-order:stroke fill;text-shadow:0 8px 26px rgba(0,0,0,.7)">THE BEACHES
    <span style="position:absolute;left:-10px;top:50%;height:14px;width:${(100 + 3) * s}%;background:#ff3b30;box-shadow:0 0 20px #ff3b30;transform:rotate(-4deg)"></span></span>
    <div style="font-size:30px;color:#ffd23f;letter-spacing:4px;margin-top:6px;opacity:${s}">GIVEN UP</div></div>`; },
  dig: t => { const k = eo(rg(t, 0.2, 0.9)); return `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 40%, rgba(255,215,60,${0.0}) 30%, rgba(190,160,20,${0.3 * k}) 100%);mix-blend-mode:screen"></div>
    <div style="position:absolute;inset:0;background:rgba(220,190,40,${0.12 * k});mix-blend-mode:overlay"></div>` +
    tag(410, 330, 'HEAT', eo(rg(t, hit('sulphur', 6) - 0.7, hit('sulphur', 6) - 0.4)), '#ff8a2a', 30) + tag(1030, 260, 'SULPHUR FUMES', eo(rg(t, hit('sulphur', 6) - 0.1, hit('sulphur', 6) + 0.25)), '#ffd23f', 30); },
  arcs: t => { const pts = [[200, 330], [560, 300], [900, 320], [1120, 360]]; let s = '';
    for (let i = 0; i < pts.length; i++) for (let j = 0; j < pts.length; j++) if (i !== j && Math.abs(i - j) <= 2) { const [a, b] = [pts[i], pts[j]]; const h0 = hit('fire', 10) - 0.9; const k = eo(rg(t, h0 + (i * 3 + j) * 0.09, h0 + 0.5 + (i * 3 + j) * 0.09));
      const mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - 120 - Math.abs(i - j) * 40; const L = 1400;
      s += `<path d="M${a[0]},${a[1]} Q${mx},${my} ${b[0]},${b[1]}" stroke="#ff3b30" stroke-width="5" fill="none" stroke-dasharray="${L}" stroke-dashoffset="${L * (1 - k)}" opacity="0.9" filter="url(#g)"/>`; }
    pts.forEach(([x, y], i) => { const k = eo(rg(t, 0.2 + i * 0.1, 0.5 + i * 0.1)); s += `<circle cx="${x}" cy="${y}" r="${12 * k}" fill="#ff3b30" filter="url(#g)"/>`; });
    return `<svg width="${W}" height="${H}" style="position:absolute;inset:0"><defs><filter id="g"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>${s}</svg>` +
      ''; },
};
B.film = ({ which }) => { const scene = darkScene(0x000000), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 200); camAt(cam, [0, 0, 5], [0, 0, 0]);
  return { scene, camera: cam, update(t) { return { gfx: FILM[which](t), night: 0, bloom: 0, exposure: 1 }; } }; };

export const SHOTS = PLANT.map(([a, b, kind, which]) => ({ start: a, end: b, cuts: [], build: ctx => B[kind]({ ...ctx, which }) }));
