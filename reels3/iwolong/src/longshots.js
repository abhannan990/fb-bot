// Iwo Jima long video, chapter 2 sample (24 Dec 2026): "the island and the tunnels", 16:9, voice 31.
// abdul: "use pictures (real footage) which you did perfectly, but we need our effects also".
// So: our 3D shots (map dive, island, x-ray tunnels, Suribachi cutaway, bunker) between real 1945 footage shots.
// Footage shots (kind 'film') render only the graphics layer here; iwo/sample.py lays it over the footage with ffmpeg.
// Island shape is a hand-drawn approximation of Iwo Jima (about 8 km SW-NE, Suribachi at the SW tip), heights x2.5.
import * as THREE from 'three';
import { preload, model, xray, muzzle, boom, tracer, sparkBurst, smoke, flare, smokeSprite, glowTex } from './tankkit.js';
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
import { PLAN_T, DUR, HITS } from './timing.js';   // written by iwo/sample.py (chapter 2 sample) or iwo/full.py (whole video): [start, end, kind, which, params]
export const PLANT = PLAN_T;
let T0 = 0;                                          // start of the shot being built/updated
const hit = (name) => { if (!(name in HITS)) console.warn('missing hit ' + name); return HITS[name] - T0; };   // key word, in the shot's own seconds
const at0 = (abs) => abs - T0;                       // absolute time -> shot seconds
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
function camAt(cam, p, look) { cam.position.set(...p); cam.lookAt(...look); cam.aspect = W / H; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }   // matrices now, so labels project from this frame's camera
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
// ======================= full video (24 Dec, abdul "Ok done make full"): more 3D shots for chapters 1, 3-9 =======================
// Times inside a shot come from hit('<chapter>.<line>@<word>') (absolute word time from master.json, written by iwo/full.py).
const lower = (txt, sub, k, col = '#ffd23f') => k <= 0 ? '' : `<div style="position:absolute;left:70px;bottom:64px;${F}opacity:${k};transform:translateX(${(1 - k) * -40}px)"><div style="font-size:22px;color:${col};letter-spacing:4px">${sub}</div><div style="font-size:40px;color:#fff;text-shadow:0 4px 14px #000">${txt}</div></div>`;
const at3 = (cam, v, txt, k, col, size = 26, sub = '', dy = -8) => { const [x, y, ok] = screen(cam, v); return ok && x > 30 && x < W - 30 && y > 50 && y < H + 20 ? tag(Math.min(W - (txt.length * size * 0.36 + 24), Math.max(txt.length * size * 0.36 + 24, x)), y + dy, txt, k, col, size, sub) : ''; };
const kin = (t, h, a = 0.35) => eo(rg(t, h - 0.05, h - 0.05 + a));              // pop in on a word
const kio = (t, h0, h1, a = 0.35) => eo(rg(t, h0 - 0.05, h0 + a)) * (1 - rg(t, h1, h1 + 0.4));
const ROCK = () => new THREE.MeshStandardMaterial({ color: 0x5a4c3e, roughness: 1, bumpMap: SURF[1], bumpScale: 3 });
function guy(color = 0x4fb6ff, s = 1) {           // a person as a clean capsule figure (diagram look, no faces)
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color, roughness: 0.6, emissive: color, emissiveIntensity: 0.35 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.22 * s, 0.9 * s, 6, 12), m); b.position.y = 0.67 * s; g.add(b);
  const h = new THREE.Mesh(new THREE.SphereGeometry(0.2 * s, 16, 12), m); h.position.y = 1.5 * s; g.add(h); return g;
}
function spark(color = 0xffa040, size = 1) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); s.scale.setScalar(size); return s; }
// burning-fuel stream: n glowing blobs along a ballistic arc a -> b; set(t since fire start, k length 0..1)
function fstream(scene, a, b, { n = 90, up = 2.5, size = 0.9, seed = 3 } = {}) {
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const parts = [];
  for (let i = 0; i < n; i++) { const p = spark(i % 4 ? 0xff7a1a : 0xffd27a, size); p.userData.o = [rn() - 0.5, rn() - 0.5, rn() - 0.5, rn()]; scene.add(p); parts.push(p); }
  const P = u => new THREE.Vector3(lerp(a.x, b.x, u), lerp(a.y, b.y, u) + Math.sin(Math.PI * u) * up, lerp(a.z, b.z, u));
  return { P, set(age, len = 1, fade = 1) { parts.forEach((p, i) => { const o = p.userData.o; const u = ((i / n + age * 1.6) % 1) * len; p.visible = age >= 0 && fade > 0.01;
    const q = P(u); const spread = 0.12 + u * 0.9; p.position.set(q.x + o[0] * spread, q.y + o[1] * spread, q.z + o[2] * spread); p.scale.setScalar(size * (0.5 + u * 1.6) * (0.7 + o[3] * 0.6)); p.material.opacity = fade * (0.55 + 0.45 * Math.sin(age * 30 + i)); }); } };
}
function fireAt(scene, pos, n = 10, size = 1.2, seed = 5) {      // flickering fire blobs at a point
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const ps = [];
  for (let i = 0; i < n; i++) { const p = spark(i % 3 ? 0xff6a10 : 0xffc060, size); p.userData.o = [rn() - 0.5, rn(), rn() - 0.5, rn() * 6]; scene.add(p); ps.push(p); }
  const L = new THREE.PointLight(0xff7a30, 0, 30, 1.5); L.position.copy(pos); scene.add(L);
  return { set(k, t) { ps.forEach(p => { const o = p.userData.o; p.visible = k > 0.01; p.position.set(pos.x + o[0] * size, pos.y + o[1] * size * 0.9 * (0.6 + 0.4 * Math.sin(t * 9 + o[3])), pos.z + o[2] * size); p.scale.setScalar(size * (0.6 + 0.5 * Math.sin(t * 13 + o[3] * 3) ** 2) * k); p.material.opacity = k * 0.9; }); L.intensity = 40 * k * (0.8 + 0.2 * Math.sin(t * 17)); } };
}
function puffs(scene, pos, n = 12, size = 2, color = 0x3a3632, seed = 4) {
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const ps = [];
  for (let i = 0; i < n; i++) { const p = smokeSprite(color); p.userData.v = [rn() - 0.5, rn() * 0.8 + 0.3, rn() - 0.5, rn()]; scene.add(p); ps.push(p); }
  return { set(age) { ps.forEach(p => { const v = p.userData.v, a = age - v[3] * 0.3; p.visible = a > 0 && a < 6; if (!p.visible) return; p.position.set(pos.x + v[0] * size * (0.4 + a), pos.y + v[1] * size * (0.3 + a * 0.8), pos.z + v[2] * size * (0.4 + a)); p.scale.setScalar(size * (0.8 + a * 0.9)); p.material.opacity = Math.min(0.8, a * 2) * Math.max(0, 1 - a / 5); }); } };
}
await preload(['sherman']);
function tank(scene, { color = null, x = 0, z = 0, ry = 0, s = 1 } = {}) { const o = model('sherman'); o.position.set(x, 0, z); o.rotation.y = ry; o.scale.setScalar(s);
  if (color) o.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.color && m.material.color.lerp(new THREE.Color(color), 0.35); } }); scene.add(o); return o; }
function studio(c = 0x0b0d10, floor = 0x15171a) {
  const scene = darkScene(c); const f = new THREE.Mesh(new THREE.CircleGeometry(60, 64), new THREE.MeshStandardMaterial({ color: floor, roughness: 0.9 })); f.rotation.x = -Math.PI / 2; f.receiveShadow = true; scene.add(f);
  scene.fog = new THREE.Fog(c, 18, 60); return scene;
}
function groundPatch(scene, size = 120, c = 0x3b342c, amp = 0.6) {
  const g = new THREE.PlaneGeometry(size, size, 160, 160); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, (fbm(x * 0.06 + 3, z * 0.06) - 0.45) * amp * 3 * cl((Math.hypot(x, z) - 8) / 20) + (fbm(x * 0.5, z * 0.5) - 0.5) * 0.15); }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: c, roughness: 1, bumpMap: SURF[1], bumpScale: 2 })); m.receiveShadow = true; scene.add(m); return m;
}
function rocks(scene, n, area, seed = 11, c = 0x4a4038) { let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const mat = new THREE.MeshStandardMaterial({ color: c, roughness: 1, flatShading: true });
  for (let i = 0; i < n; i++) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(0.4 + rn() * 1.4, 0), mat); const [x0, x1, z0, z1] = area; r.position.set(lerp(x0, x1, rn()), 0.1, lerp(z0, z1, rn())); r.rotation.set(rn() * 3, rn() * 3, rn() * 3); r.scale.y = 0.5 + rn() * 0.4; r.castShadow = r.receiveShadow = true; scene.add(r); } }
function outdoor(makeStage, { dusk = false } = {}) {
  const scene = makeStage({ shadowSize: 30, sunDir: [-14, 10, 8], sun: dusk ? 2.2 : 3.0 }); const s = scene.userData.sky.material.uniforms;
  if (dusk) { s.top.value.set(0x1c2436); s.mid.value.set(0x5c4c50); s.horizon.value.set(0xc88a5a); s.floorC.value.set(0x3a2e2a); scene.fog = new THREE.Fog(0x7a5a48, 30, 120); }
  else { s.top.value.set(0x3a6a8e); s.mid.value.set(0x7fa6be); s.horizon.value.set(0xc8d2cf); s.floorC.value.set(0x8a8a80); scene.fog = new THREE.Fog(0xb8c4c4, 40, 160); }
  return scene;
}
const WP = (x, y) => new THREE.Vector3(x - CX, 0, -(y - CZ));              // ring coords -> world (y up added later)
const onI = (v, dy = 0.02) => v.clone().setY(hgt(v.x, v.z) + dy);
const BEACH = [[0.9, 0.45], [1.6, 0.8], [2.3, 1.15], [3.0, 1.45], [3.8, 1.85]].map(([x, y]) => WP(x, y));
const SEA_OFF = new THREE.Vector3(1.1, 0, 0.9);
// hills that fire on the beach: Suribachi + the plateau edge (pre-aimed)
const GUNS = [[-2.35, 2.45], [-2.15, 2.25], [-2.5, 2.2], [-1.2, 0.9], [-0.7, 0.3], [-0.2, -0.3], [0.4, -0.9], [0.9, -1.2], [1.4, -1.5], [1.9, -1.1], [2.2, -0.6], [0.6, -0.2], [1.2, -0.5], [-0.3, 0.5], [0.1, -0.6], [1.6, -0.9]].map(([x, z]) => new THREE.Vector3(x, hgt(x, z) + 0.03, z));
B.dive = ({ makeStage, p }) => {   // ch1 end: "what was waiting for them under the ground" -> dive into the island, the ground turns to x-ray
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(36, W / H, 0.01, 200); sea(scene); const solid = island(scene); const xr = island(scene, true);
  xr.material.color.set(0xffd6a0); xr.material.opacity = 0; xr.userData.wire.material.opacity = 0;
  const lines = TUN.map(p => { const m = glowLine(p, 0xfff2c0, 0.016, 120); scene.add(m); return m; });
  return { scene, camera: cam, update(t) {
    const d = p.dur , k = eio(rg(t, 0, d)); camAt(cam, [lerp(4.6, 0.9, k), lerp(4.2, 0.9, k), lerp(5.4, 1.4, k)], [lerp(0, 0.2, k), 0, lerp(0.3, 0.1, k)]);
    const x = rg(t, d * 0.45, d * 0.85); solid.material.transparent = true; solid.material.opacity = 1 - x * 0.92; solid.material.depthWrite = x < 0.5;
    xr.material.opacity = 0.1 * x; xr.userData.wire.material.opacity = 0.16 * x; lines.forEach((m, i) => { grow(m, rg(t, d * 0.5 + (i % 7) * 0.05, d * 0.95)); });
    scene.background = new THREE.Color().lerpColors(new THREE.Color(0x8fb0c4), new THREE.Color(0x0a0806), x); scene.fog.color.copy(scene.background); scene.fog.far = 40 - 30 * x;
    return { gfx: lower('UNDER THE GROUND', 'WHAT WAS WAITING', kio(t, hit('iwo01.l10@under'), p.dur - 0.9)), night: 0, bloom: 0.4 + 0.8 * x, exposure: 1.0 };
  } };
};
B.shelling = ({ makeStage, p }) => {   // ch3: battleships shell the island for three days; from the ships nothing could be alive
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(32, W / H, 0.01, 300); sea(scene, 0x24526a); island(scene);
  scene.fog = new THREE.Fog(0xb0b8b8, 6, 30);
  const shipM = new THREE.MeshStandardMaterial({ color: 0x6a7078, roughness: 0.7 }); const ships = [];
  for (let i = 0; i < 6; i++) { const g = new THREE.Group(); const hull = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.05, 0.1), shipM); g.add(hull); const top = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.07, 0.06), shipM); top.position.set(-0.05, 0.06, 0); g.add(top);
    g.position.set(1.8 + i * 0.55, 0.02, 3.6 + (i % 2) * 0.45); g.rotation.y = 0.6; scene.add(g); ships.push(g); }
  const targets = GUNS.slice(0, 12).concat(BEACH.map(v => onI(v)));
  const shells = [], booms = [];
  for (let i = 0; i < 26; i++) { const s = ships[i % ships.length].position.clone().setY(0.08), e = targets[(i * 7) % targets.length].clone();
    const tr = tracer(scene, s, e, 0xffc080, 0.5); shells.push([tr, i * 0.27 + (i % 3) * 0.08]); const b = boom(scene, e, 0.05, i + 3); b.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) o.material.color.set(0x8a8278); }); booms.push([b, i * 0.27 + (i % 3) * 0.08 + 0.35]); }
  const smk = smoke(scene, [0, 0.2, 0.3], { n: 40, r: 2.2, h: 0.8, size: 1.4, color: 0x58504a, op: 0.35, seed: 5 });
  const fl = ships.map(s => { const f = spark(0xffc070, 0.25); f.position.copy(s.position).setY(0.1); scene.add(f); return f; });
  return { scene, camera: cam, update(t) {
    const L = p.dur, k = t / L; camAt(cam, [lerp(5.4, 4.6, k), lerp(0.55, 0.7, k), lerp(6.0, 5.4, k)], [lerp(0.2, -0.4, k), 0.25, lerp(0.6, 0.8, k)]);
    const per = 26 * 0.27 + 0.4; shells.forEach(([tr, d0]) => tr.set(((t - d0) % per) / 0.35)); booms.forEach(([b, d0]) => b.set(((t - d0) % per + per) % per > 2.5 ? -1 : ((t - d0) % per + per) % per));
    fl.forEach((f, i) => { const ph = ((t * 1.7 + i * 0.37) % 1); f.material.opacity = ph < 0.12 ? 1 - ph / 0.12 : 0; f.scale.setScalar(0.12); });
    smk.children.forEach((p, i) => { p.material.opacity = 0.35 * rg(t, 0.5, 3) * (0.6 + 0.4 * Math.sin(t * 0.5 + i)); p.position.y = p.userData.base.y + t * 0.04; });
    const h3 = hit('iwo03.l1@three'); const n = Math.round(3 * eo(rg(t, at0(h3) - 1.0, at0(h3) + 0.1)));
    let g = big(`${Math.max(1, n)} ${n > 1 ? 'DAYS' : 'DAY'} STRAIGHT`, kio(t, at0(h3) - 1.0, L - 0.6), 'NAVAL SHELLING', 40);
    g += lower('NOTHING COULD STILL BE ALIVE', 'FROM THE SHIPS', kin(t, (hit('iwo03.l2@nothing'))) , '#9fd0ff');
    return { gfx: g, night: 0, bloom: 0.6, exposure: 1.0 };
  } };
};
B.untouched = ({ p }) => {   // ch3: under the rock almost nothing was touched (green x-ray: craters on top, tunnels whole below)
  const scene = darkScene(0x04140c), cam = new THREE.PerspectiveCamera(30, W / H, 0.02, 200); const isl = island(scene, true);
  isl.material.color.set(0x5cffb0); isl.material.opacity = 0.07; isl.userData.wire.material.color.set(0x6dffb8); isl.userData.wire.material.opacity = 0.12;
  const lines = TUN.map(p => { const m = glowLine(p, 0xd8fff0, 0.018, 120); scene.add(m); return m; });
  const hits = []; for (let i = 0; i < 40; i++) { let x, z; do { x = -2.6 + rnd() * 5.6; z = -3.2 + rnd() * 6; } while (!inside(x, z)); const r = ring(0xff6a3a, 0.09); r.position.set(x, hgt(x, z) + 0.02, z); scene.add(r); hits.push([r, rnd() * 2]); }
  lines.forEach(m => grow(m, 1));
  return { scene, camera: cam, update(t) {
    const L = p.dur; camAt(cam, [lerp(-6.2, -5.2, t / L), lerp(1.3, 1.6, t / L), lerp(4.6, 4.0, t / L)], [0.3, -0.25, 0]);
    hits.forEach(([r, d0], i) => { const p = ((t + d0) % 1.4) / 1.4; r.scale.setScalar(0.5 + p * 2.4); r.material.opacity = (1 - p) * (1 - rg(t, L * 0.45, L * 0.7)); });
    lines.forEach((m, i) => m.material.color.setRGB(0.85, 1, 0.94).multiplyScalar(1 + 0.6 * rg(t, L * 0.4, L * 0.6)));
    const g = tag(W * 0.5, 150, 'ON TOP: BOMB CRATERS', kio(t, 0.3, L * 0.5), '#ff6a3a', 28) + tag(W * 0.5, 520, 'UNDERNEATH: UNTOUCHED', kin(t, (hit('iwo03.l3@touched')) - 0.4), '#6dffb8', 30);
    return { gfx: g, night: 0, bloom: 1.2, exposure: 1.05 };
  } };
};
B.openfire = ({ makeStage, p }) => {   // ch3: the Marines crowd the beach; then the whole island opens fire at once, every gun pre-aimed at the beach
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.01, 200); sea(scene); island(scene);
  const men = new THREE.Group(); scene.add(men); const blue = new THREE.MeshBasicMaterial({ color: 0x4fb6ff, toneMapped: false });
  for (let i = 0; i < 260; i++) { const j = Math.floor(rnd() * 4), u = rnd(); const a = BEACH[j].clone().lerp(BEACH[j + 1], u).add(new THREE.Vector3((rnd() - 0.3) * 0.2, 0, (rnd() - 0.3) * 0.2)); const m = new THREE.Mesh(new THREE.SphereGeometry(0.012, 6, 4), blue); m.position.copy(onI(a, 0.012)); men.add(m); }
  const boats = []; for (let i = 0; i < 18; i++) { const j = i % 5; const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.015, 0.03), new THREE.MeshStandardMaterial({ color: 0x5a6a62 })); m.position.copy(BEACH[j]).add(SEA_OFF.clone().multiplyScalar(0.25 + (i / 18) * 0.5)).setY(0.01); m.lookAt(BEACH[j].x, 0.01, BEACH[j].z); scene.add(m); boats.push(m); }
  const arcs = []; GUNS.forEach((g0, i) => { const b = onI(BEACH[i % 5].clone().lerp(BEACH[(i + 1) % 5], (i * 0.37) % 1), 0.01); const mid = g0.clone().lerp(b, 0.5); mid.y += 0.35 + (i % 4) * 0.08;
    const m = glowLine([g0, mid, b], 0xff3b30, 0.008, 80); m.material.transparent = true; scene.add(m); arcs.push([m, i]); const r = ring(0xff3b30, 0.06); r.position.copy(g0); scene.add(r); arcs[arcs.length - 1].push(r); });
  const bursts = []; for (let i = 0; i < 16; i++) { const v = onI(BEACH[i % 5].clone().lerp(BEACH[(i + 1) % 5], (i * 0.61) % 1)); const b = boom(scene, v, 0.04, i + 9); b.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) o.material.color.set(0x8a8278); }); bursts.push([b, i * 0.13]); }
  return { scene, camera: cam, update(t) {
    const L = p.dur, hf = (hit('iwo03.l9@fire')); const k = eio(rg(t, 0, L));
    camAt(cam, [lerp(-3.4, -3.0, k), lerp(1.7, 2.1, k), lerp(4.4, 4.0, k)], [lerp(0.2, 0.0, k), 0, lerp(1.0, 0.8, k)]);
    arcs.forEach(([m, i, r]) => { grow(m, rg(t, hf - 0.6 + i * 0.05, hf - 0.2 + i * 0.05)); r.material.opacity = rg(t, hf - 1.2, hf - 0.8) * (0.6 + 0.4 * Math.sin(t * 8 + i)); r.scale.setScalar(1 + 0.4 * Math.sin(t * 6 + i)); });
    bursts.forEach(([b, d0]) => { const a = t - (hf + d0); b.set(a < 0 ? -1 : a % 1.9); });
    const g = lower('KURIBAYASHI WAITED FOR THIS', 'THE BEACH IS FULL', kio(t, 0.3, hf - 0.8), '#4fb6ff') + big('THE ISLAND OPENS FIRE', kin(t, hf - 0.2), 'EVERY GUN AIMED AT THE BEACH IN ADVANCE', 40, '#ff4b3a');
    return { gfx: g, night: 0, bloom: 1.0, exposure: 1.0 };
  } };
};
B.eight = ({ makeStage, p }) => {   // ch6: eight flame tanks landed: four with each of two tank battalions
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.01, 200); sea(scene); island(scene);
  const pins = []; for (let i = 0; i < 8; i++) { const g = new THREE.Group(); const c = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.14, 16), new THREE.MeshBasicMaterial({ color: 0xff7a1a, toneMapped: false })); c.rotation.x = Math.PI; c.position.y = 0.07; g.add(c);
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffb060, toneMapped: false })); s.position.y = 0.16; g.add(s); const r = ring(0xff7a1a, 0.08); r.position.y = 0.005; g.add(r); g.userData.r = r; scene.add(g); pins.push(g); }
  const grpA = BEACH[1].clone().lerp(BEACH[2], 0.3), grpB = BEACH[3].clone().lerp(BEACH[4], 0.2);
  return { scene, camera: cam, update(t) {
    const L = p.dur, he = (hit('iwo06.l1@Eight')), hf = (hit('iwo06.l1@Four')); camAt(cam, [lerp(2.4, 1.9, t / L), lerp(1.9, 1.5, t / L), lerp(3.9, 3.4, t / L)], [0.2, 0, 1.2]);
    let n = 0; pins.forEach((g, i) => { const d0 = 0.2 + i * (Math.max(0.6, he + 0.1) - 0.2) / 8; const k = eo(rg(t, d0, d0 + 0.4)); if (k > 0.5) n++;
      const line = BEACH[0].clone().lerp(BEACH[4], 0.1 + i * 0.1); const grp = (i < 4 ? grpA : grpB).clone().add(new THREE.Vector3(((i % 4) - 1.5) * 0.1, 0, ((i % 4) % 2) * 0.08)); const s = eio(rg(t, hf - 0.2, hf + 0.8));
      const p = line.lerp(grp, s); g.position.set(p.x, hgt(p.x, p.z) + 0.01 + (1 - k) * 0.8, p.z); g.visible = k > 0; const ph = (t * 1.1 + i * 0.2) % 1; g.userData.r.scale.setScalar(1 + ph); g.userData.r.material.opacity = 1 - ph; });
    let g = big(`${n} FLAME ${n === 1 ? 'TANK' : 'TANKS'}`, kio(t, 0.15, hf + 0.1), 'LANDED ON THE FIRST DAY', 40);
    const ka = kin(t, hf + 0.5); g += at3(cam, onI(grpA, 0.25), '4', ka, '#ff7a1a', 30, 'TANK BATTALION') + at3(cam, onI(grpB, 0.25), '4', kin(t, hf + 0.8), '#ff7a1a', 30, 'TANK BATTALION');
    return { gfx: g, night: 0, bloom: 0.9, exposure: 1.0 };
  } };
};
// the Meat Grinder (approximate places on the north-east plateau)
const MG = { hill: new THREE.Vector3(1.55, 0, -0.35), knob: new THREE.Vector3(1.85, 0, 0.0), amph: new THREE.Vector3(1.35, 0, 0.22) };
Object.values(MG).forEach(v => v.setY(hgt(v.x, v.z)));
B.grinder = ({ makeStage, p }) => {
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.01, 200); sea(scene); island(scene);
  const zone = new THREE.Mesh(new THREE.CircleGeometry(0.55, 48), new THREE.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: 0.0, depthWrite: false, toneMapped: false })); zone.rotation.x = -Math.PI / 2; zone.position.set(1.6, 0.45, -0.05); zone.scale.set(1, 0.75, 1); scene.add(zone);
  const edgeR = ring(0xff3b30, 0.56); edgeR.position.copy(zone.position).setY(0.46); edgeR.scale.set(1, 0.75, 1); scene.add(edgeR);
  return { scene, camera: cam, update(t) {
    const L = p.dur, k = eio(rg(t, 0, L * 0.6)); camAt(cam, [lerp(-1.5, 3.4, k), lerp(4.5, 1.6, k), lerp(4.5, 1.9, k)], [lerp(0.3, 1.5, k), 0.2, lerp(0.4, -0.05, k)]);
    const hz = (hit('iwo08.l2@Meat')); zone.material.opacity = 0.22 * rg(t, hz - 0.3, hz + 0.3) * (0.8 + 0.2 * Math.sin(t * 4)); edgeR.material.opacity = rg(t, hz - 0.3, hz + 0.3);
    let g = big('THE MEAT GRINDER', kio(t, hz - 0.1, (hit('iwo08.l3')) - 0.3), 'RIDGES · GULLIES · BUNKERS', 40, '#ff4b3a');
    g += at3(cam, MG.hill.clone().setY(MG.hill.y + 0.05), 'HILL 382', kin(t, (hit('iwo08.l3'))), '#ffd23f', 24);
    g += at3(cam, MG.knob.clone().setY(MG.knob.y + 0.05), 'TURKEY KNOB', kin(t, (hit('iwo08.l3@Turkey')) - 0.2), '#ffd23f', 24);
    g += at3(cam, MG.amph.clone().setY(MG.amph.y + 0.05), 'THE AMPHITHEATER', kin(t, (hit('iwo08.l3@Amphitheater')) - 0.2), '#ffd23f', 24);
    return { gfx: g, night: 0, bloom: 0.8, exposure: 1.0 };
  } };
};
B.force = ({ makeStage, p }) => {   // the tanks of three divisions join into one armoured force; flame tanks at its centre
  const scene = dayScene(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.01, 200); sea(scene); island(scene);
  const S = [new THREE.Vector3(-1.3, 0, -0.6), new THREE.Vector3(-0.3, 0, 0.9), new THREE.Vector3(0.5, 0, 1.5)], J = new THREE.Vector3(0.8, 0, 0.3), E = new THREE.Vector3(1.55, 0, -0.1);
  const arr = S.map(s => { const a = onI(s, 0.06), b = onI(J, 0.1); const m = glowLine([a, a.clone().lerp(b, 0.5).setY(Math.max(a.y, b.y) + 0.1), b], 0x4fb6ff, 0.02, 80); scene.add(m); return m; });
  const main = glowLine([onI(J, 0.1), onI(J.clone().lerp(E, 0.5), 0.16), onI(E, 0.12)], 0x4fb6ff, 0.05, 80); scene.add(main);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.22, 16), new THREE.MeshBasicMaterial({ color: 0x4fb6ff, toneMapped: false })); scene.add(head);
  const core = []; for (let i = 0; i < 6; i++) { const s = spark(0xff7a1a, 0.12); scene.add(s); core.push(s); }
  return { scene, camera: cam, update(t) {
    const L = p.dur, k = t / L; camAt(cam, [lerp(-0.4, -0.1, k), lerp(2.5, 2.2, k), lerp(3.2, 2.8, k)], [0.6, 0, 0.2]);
    const h4 = (hit('iwo08.l4@together')); arr.forEach((m, i) => grow(m, rg(t, 0.2 + i * 0.2, h4))); const km = rg(t, h4, h4 + 1.4); grow(main, km);
    const tip = main.userData.curve.getPoint(Math.max(0.01, km)), pre = main.userData.curve.getPoint(Math.max(0, km - 0.02)); head.position.copy(tip); head.lookAt(tip.clone().add(tip.clone().sub(pre))); head.rotateX(Math.PI / 2); head.visible = km > 0.02;
    core.forEach((s, i) => { const p = main.userData.curve.getPoint(Math.max(0, km - 0.05 - i * 0.03)); s.position.copy(p).setY(p.y + 0.03); s.visible = km > 0.1; s.material.opacity = 0.8 + 0.2 * Math.sin(t * 9 + i); });
    let g = tag(W * 0.24, 430, '3 DIVISIONS', kio(t, 0.4, h4 - 0.1), '#4fb6ff', 28, 'ALL THEIR TANKS') + big('ONE ARMOURED FORCE', kin(t, h4 + 0.2), '', 60, '#4fb6ff');
    g += lower('FLAME TANKS AT THE CENTRE', 'BIGGEST MARINE TANK FORCE OF THE WAR', kin(t, (hit('iwo08.l5@flame')) - 0.2), '#ff7a1a');
    return { gfx: g, night: 0, bloom: 1.0, exposure: 1.0 };
  } };
};
// ---- a hill cut open (side section). Metres. Attack side is +x. The cut face is z = 0; the hill runs back to z = -8.
const HILL = [[-18, 0], [-15, 2.2], [-11, 7], [-7, 10.2], [-3, 9.6], [0, 7.4], [2, 5.2], [3.4, 3.6], [5, 1.4], [6.5, 0]];
const TUNP = [[3.05, 3.85], [1.2, 3.6], [-1.2, 3.0], [-3.6, 2.5], [-6.0, 2.3], [-8.4, 2.4]];   // from the cave mouth (on the slope) deep into the hill
const TUNB = [[-1.2, 3.0], [-1.6, 5.0], [-0.9, 6.9], [-0.2, 7.9]];                                 // a branch up to a second gun slit
const MOUTH = new THREE.Vector3(3.15, 3.85, 0.3), SLIT = new THREE.Vector3(-0.1, 8.0, 0.3);
function hillSection(scene) {
  const sh = new THREE.Shape(); HILL.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y)); sh.lineTo(6.5, -1.5); sh.lineTo(-18, -1.5); sh.lineTo(-18, 0);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 8, bevelEnabled: false, curveSegments: 4 }); g.translate(0, 0, -8);
  const body = new THREE.Mesh(g, [new THREE.MeshStandardMaterial({ color: 0x1a120c, roughness: 1 }), ROCK()]); body.castShadow = body.receiveShadow = true; scene.add(body);
  // the cut face: rock layers + tunnels drawn on a canvas
  const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 1024; const c = cv.getContext('2d'); const X = x => (x + 18) / 26 * 2048, Y = y => 1024 - (y + 1.5) / 13 * 1024;
  const gr = c.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#6b5640'); gr.addColorStop(1, '#2e241b'); c.fillStyle = gr; c.fillRect(0, 0, 2048, 1024);
  let s = 5; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 14; i++) { c.strokeStyle = `rgba(20,14,8,${0.15 + rn() * 0.2})`; c.lineWidth = 3 + rn() * 8; c.beginPath(); const y0 = rn() * 1024; c.moveTo(0, y0); for (let x = 0; x <= 2048; x += 64) c.lineTo(x, y0 + Math.sin(x * 0.004 + i) * 30 + (rn() - 0.5) * 10); c.stroke(); }
  for (let i = 0; i < 3000; i++) { c.fillStyle = `rgba(${rn() < 0.5 ? '0,0,0' : '255,230,200'},${rn() * 0.12})`; c.fillRect(rn() * 2048, rn() * 1024, 2 + rn() * 6, 2 + rn() * 6); }
  const path = (P, w) => { c.lineCap = c.lineJoin = 'round'; c.strokeStyle = '#a08a6a'; c.lineWidth = w + 10; c.beginPath(); P.forEach(([x, y], i) => i ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y))); c.stroke();
    c.strokeStyle = '#0d0905'; c.lineWidth = w; c.stroke(); };
  path(TUNP, 46); path(TUNB, 34); c.fillStyle = '#0d0905'; c.fillRect(X(-9.6), Y(3.4), X(-7.4) - X(-9.6), Y(1.7) - Y(3.4));   // a deep room at the end
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const fg = new THREE.ShapeGeometry(sh); const p = fg.attributes.position, uv = fg.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + 18) / 26, (p.getY(i) + 1.5) / 13);
  const face = new THREE.Mesh(fg, new THREE.MeshStandardMaterial({ map: tex, roughness: 1 })); face.position.z = 0.01; face.receiveShadow = true; scene.add(face);
  const rim = new THREE.Line(new THREE.BufferGeometry().setFromPoints(HILL.map(([x, y]) => new THREE.Vector3(x, y, 0.03))), new THREE.LineBasicMaterial({ color: 0xffd23f })); scene.add(rim);
  const gnd = groundPatch(scene, 160, 0x3a3128, 0.3); gnd.position.set(30, -0.02, -10);
  return body;
}
const TP = (P, u) => { const L = []; let tot = 0; for (let i = 1; i < P.length; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); L.push(d); tot += d; } let r = cl(u) * tot;
  for (let i = 0; i < L.length; i++) { if (r <= L[i] || i === L.length - 1) { const k = cl(r / L[i]); return new THREE.Vector3(lerp(P[i][0], P[i + 1][0], k), lerp(P[i][1], P[i + 1][1], k) - 0.55, 0.25); } r -= L[i]; } };
B.cavecut = ({ makeStage, which, p }) => {
  const scene = outdoor(makeStage, { dusk: which === 'flame' || which === 'man' }), cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 400); hillSection(scene);
  scene.userData.key.position.set(30, 30, 40); scene.userData.key.target && scene.userData.key.target.position.set(0, 0, 0);
  const fill = new THREE.DirectionalLight(0xffe0c0, 0.8); fill.position.set(10, 8, 30); scene.add(fill);
  const gun = new THREE.Group(); const gb = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.5, 0.6), new THREE.MeshStandardMaterial({ color: 0x2a2a26 })); gun.add(gb); const br = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.4, 10), gb.material); br.rotation.z = Math.PI / 2; br.position.x = 0.9; gun.add(br); gun.position.set(1.7, 3.55, 0.25); scene.add(gun);
  const R = { scene, cam };
  if (which === 'shell') {
    const tk = tank(scene, { x: 24, z: -2, ry: Math.PI }); const muz = new THREE.Vector3(24 - 4.4, 2.2, -2 + 0.0);
    const tr = tracer(scene, muz, MOUTH.clone().add(new THREE.Vector3(0.3, 0.2, -0.3)), 0xffd080, 3); const mz = muzzle(scene, muz, new THREE.Vector3(-1, 0, 0), 1.2); const bm = boom(scene, MOUTH.clone().add(new THREE.Vector3(0.5, -0.2, -0.3)), 0.7, 4); bm.g.children.forEach(o => { if (o.isSprite && o.material.blending !== THREE.AdditiveBlending) o.material.color.set(0x9a9086); });
    const men = [0, 1, 2].map(i => { const g = guy(0xff5a3a, 0.75); scene.add(g); return g; });
    R.update = t => {
      const L = p.dur, he = hit('iwo04.l2@explode'), hd = hit('iwo04.l3@deeper'), hc = hit('iwo04.l3@came'), hb = hit('iwo04.l3@gun');
      const k = t / L; camAt(cam, [lerp(10, 6, k), lerp(5.5, 5.0, k), lerp(26, 22, k)], [lerp(3, 0, k), 3.6, 0]);
      const tf = he - 0.35; tr.set(rg(t, tf, tf + 0.3)); mz.set(t > tf - 0.05 && t < tf + 0.12 ? 1 : 0); bm.set(t < he - 0.05 ? -1 : t - he + 0.05);
      men.forEach((g, i) => { const out = eio(rg(t, hd - 0.4 + i * 0.12, hd + 0.9 + i * 0.12)), back = eio(rg(t, hc - 0.1 + i * 0.15, hb + 0.3 + i * 0.15)); const u = 0.04 + i * 0.05 + (0.82 - i * 0.08) * out * (1 - back);
        const q = TP(TUNP, u); g.position.copy(q); g.position.y = q.y - 0.05; g.rotation.y = (out > 0 && back < 1 && out < 1) ? -Math.PI / 2 : (back > 0 && back < 1 ? Math.PI / 2 : 0); });
      let g = at3(cam, MOUTH.clone().add(new THREE.Vector3(0.4, 0.6, 0)), 'SHELL BURSTS ON THE ROCK', kio(t, he, hd - 0.3), '#ff8a2a', 26);
      g += at3(cam, TP(TUNP, 0.75).setY(4.6), 'THEY MOVE DEEPER', kio(t, hd, hc - 0.2), '#ffd23f', 26) + at3(cam, MOUTH.clone().add(new THREE.Vector3(-1.2, 0.9, 0)), '…AND COME BACK TO THE GUN', kin(t, hc), '#ff5a3a', 26);
      return { gfx: g, night: 0, bloom: 0.6, exposure: 1.05 };
    };
  } else if (which === 'man') {   // one Marine crawls up with a flamethrower; short flame; then every gun nearby finds him
    const m = guy(0x4fb6ff, 0.8); m.rotation.z = Math.PI / 2 * 0.9; scene.add(m); const pack = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.7, 12), new THREE.MeshStandardMaterial({ color: 0x55603a })); pack.rotation.z = Math.PI / 2; m.add(pack); pack.position.set(0.25, 0.8, -0.2);
    const bunkers = [new THREE.Vector3(-1.5, 0.6, -14), new THREE.Vector3(12, 0.6, -22), SLIT.clone()]; bunkers.slice(0, 2).forEach(b => { const x = new THREE.Mesh(new THREE.BoxGeometry(3, 1.4, 2.4), new THREE.MeshStandardMaterial({ color: 0x5a5650, roughness: 1 })); x.position.copy(b); scene.add(x); });
    const fs = fstream(scene, new THREE.Vector3(4.2, 2.5, 0.3), MOUTH.clone(), { n: 40, up: 0.3, size: 0.6 });
    const lines = bunkers.map(b => { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([b, b]), new THREE.LineBasicMaterial({ color: 0xff3b30, toneMapped: false })); scene.add(l); return [l, b]; });
    R.update = t => {
      const L = p.dur, hh = hit('iwo04.l7@heavy'), hs = hit('iwo04.l7@short'), hf = hit('iwo04.l8@fired'), hk = hit('iwo04.l8@knew');
      const k = t / L; camAt(cam, [lerp(16, 12, k), lerp(4, 6, k), lerp(16, 20, k)], [lerp(5, 2, k), 2.6, -2]);
      const c = eio(rg(t, 0.2, hf - 0.4)); const pos = new THREE.Vector3(lerp(14, 4.6, c), 0, 0.3); pos.y = pos.x > 6.5 ? 0.1 : lerp(1.4, 0.1, (pos.x - 5) / 1.5) + 0.0; if (pos.x < 5) pos.y = 1.4 + (5 - pos.x) * 1.4; m.position.copy(pos); m.position.y += 0.2; m.position.x += Math.sin(t * 9) * 0.03 * (c < 1 ? 1 : 0);
      fs.set(t - hf, 1, t > hf ? 1 - rg(t, hf + 1.6, hf + 2.0) : 0);
      lines.forEach(([l, b]) => { const kk = eo(rg(t, hk - 0.5, hk)); const e = b.clone().lerp(m.position.clone().add(new THREE.Vector3(0, 0.5, 0)), kk); const g = l.geometry.attributes.position; g.setXYZ(1, e.x, e.y, e.z); g.needsUpdate = true; l.visible = kk > 0; });
      m.children.forEach(o => o.material && o.material.emissive && o.material.emissive.set(t > hk ? (Math.sin(t * 20) > 0 ? 0xff2010 : 0x4fb6ff) : 0x4fb6ff));
      let g = at3(cam, m.position.clone().add(new THREE.Vector3(0, 1.4, 0)), 'HEAVY FUEL TANKS', kio(t, hh, hs - 0.2), '#ffd23f', 24) + at3(cam, MOUTH.clone().add(new THREE.Vector3(0.6, 0.8, 0)), 'SHORT FLAME: HE MUST GET CLOSE', kio(t, hs, hf - 0.3), '#ff8a2a', 24);
      g += big('EVERY GUN SEES HIM', kin(t, hk - 0.2), '', 60, '#ff4b3a');
      return { gfx: g, night: 0.1, bloom: 0.9, exposure: 1.05 };
    };
  } else if (which === 'need') {   // what they needed: fire from far away, behind armour
    const gt = tank(scene, { x: 46, z: -3, ry: Math.PI }); const xm = xray(gt, 0x5ab8ff, 0.55, 0.1); xm.uniforms.op.value = 0.55;
    const dash = []; for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false })); scene.add(d); dash.push(d); }
    const a = new THREE.Vector3(42, 2.3, -3), b = MOUTH.clone(); const P = u => new THREE.Vector3(lerp(a.x, b.x, u), lerp(a.y, b.y, u) + Math.sin(Math.PI * u) * 5, lerp(a.z, b.z, u));
    R.update = t => {
      const L = p.dur, hf = hit('iwo04.l10@far'), ha = hit('iwo04.l11@armour'); const k = t / L; camAt(cam, [lerp(20, 24, k), lerp(9, 11, k), lerp(44, 50, k)], [22, 3, -2]);
      dash.forEach((d, i) => { const u = i / 40; d.position.copy(P(u)); d.visible = u < rg(t, 0.3, hf + 0.2); });
      xm.uniforms.col.value.set(t > ha ? 0x9fe0ff : 0x5ab8ff); xm.uniforms.op.value = 0.45 + 0.5 * eo(rg(t, ha - 0.1, ha + 0.3)) * (0.8 + 0.2 * Math.sin(t * 6));
      const g = at3(cam, P(0.5).add(new THREE.Vector3(0, 0.6, 0)), 'FROM FAR AWAY', kin(t, hf - 0.2), '#ffd23f', 28) + at3(cam, new THREE.Vector3(46, 3.4, -3), 'BEHIND ARMOUR', kin(t, ha - 0.1), '#9fe0ff', 28) + lower('A FLAMETHROWER THAT CAN REACH A CAVE', 'WHAT THE MARINES NEEDED', kin(t, 0.3), '#ffd23f');
      return { gfx: g, night: 0, bloom: 0.9, exposure: 1.0 };
    };
  } else {   // 'flame': the flame tank's stream splashes round the rock, into the mouth, and rolls deep inside
    const tk = tank(scene, { x: 20, z: 0.6, ry: Math.PI }); const noz = new THREE.Vector3(20 - 4.3, 2.25, 0.6);
    const fs = fstream(scene, noz, MOUTH.clone().add(new THREE.Vector3(0.2, 0.3, -0.2)), { n: 110, up: 1.6, size: 1.1 });
    const deep = glowLine(TUNP.map(([x, y]) => new THREE.Vector3(x, y, 0.2)), 0xff7a1a, 0.42, 200); deep.material.transparent = true; deep.material.opacity = 0.85; scene.add(deep);
    const fires = TUNP.slice(0, 5).map(([x, y], i) => fireAt(scene, new THREE.Vector3(x, y - 0.1, 0.4), 8, 0.9, i + 2)); const splash = fireAt(scene, MOUTH.clone().add(new THREE.Vector3(0.6, 0.0, 0)), 12, 1.6, 9);
    R.update = t => {
      const L = p.dur, h0 = hit('iwo05.l9'), hc = hit('iwo05.l9@corner'), hm = hit('iwo05.l9@mouth'), hd = hit('iwo05.l9@deep'); const k = t / L;
      camAt(cam, [lerp(13, 8, k), lerp(5, 5.5, k), lerp(19, 15, k)], [lerp(5, -1, k), 3.4, 0]);
      fs.set(t - (h0 - 0.2), 1, t > h0 - 0.2 ? 1 : 0); splash.set(rg(t, hc - 0.4, hc), t);
      grow(deep, rg(t, hm - 0.2, hd + 0.6)); fires.forEach((f, i) => f.set(rg(t, hm + i * 0.3 - 0.2, hm + i * 0.3 + 0.2), t));
      const g = at3(cam, MOUTH.clone().add(new THREE.Vector3(1.4, 1.2, 0)), 'AROUND THE ROCK', kin(t, hc - 0.2), '#ff8a2a', 26) + at3(cam, TP(TUNP, 0.7).setY(4.3), 'DEEP INSIDE', kin(t, hd - 0.2), '#ffd23f', 28);
      return { gfx: g, night: 0.25, bloom: 1.2, exposure: 1.0 };
    };
  }
  return { scene, camera: cam, update: R.update };
};
const face = (o, from, to) => { o.rotation.y = -Math.atan2(to.z - from.z, to.x - from.x); };
B.range = ({ makeStage, p }) => {   // ch5: the flame gun throws burning fuel more than a hundred yards (a backpack flamethrower beside it for scale)
  const scene = outdoor(makeStage, { dusk: true }), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 500); groundPatch(scene, 260, 0x3a3128, 0.25);
  const tk = tank(scene, { x: -50, z: 0, ry: 0 }); const noz = new THREE.Vector3(-50 + 4.3, 2.25, 0);
  const YD = 0.9144, far = noz.clone().setX(noz.x + 110 * YD).setY(0.3); const fs = fstream(scene, noz, far, { n: 160, up: 11, size: 2.0 });
  const man = guy(0x4fb6ff, 1); man.position.set(-50, 0, 9); scene.add(man); const fsm = fstream(scene, new THREE.Vector3(-49.3, 1.0, 9), new THREE.Vector3(-49.3 + 22 * YD, 0.2, 9), { n: 40, up: 1.2, size: 1.0, seed: 9 });
  const ticks = []; for (let y = 0; y <= 110; y += 10) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.05, y % 50 ? 1.2 : 2.4), new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false })); m.position.set(noz.x + y * YD, 0.06, 4.5); scene.add(m); ticks.push([m, y]); }
  const line = new THREE.Mesh(new THREE.BoxGeometry(110 * YD, 0.04, 0.15), new THREE.MeshBasicMaterial({ color: 0xffd23f, toneMapped: false })); line.position.set(noz.x + 55 * YD, 0.05, 4.5); scene.add(line);
  const land = fireAt(scene, far.clone(), 14, 3.5, 3);
  return { scene, camera: cam, update(t) {
    const L = p.dur, hh = hit('iwo05.l8@hundred'), h0 = hit('iwo05.l8'); const k = t / L;
    camAt(cam, [lerp(-40, -14, k), lerp(14, 18, k), lerp(72, 80, k)], [lerp(-24, 0, k), 4, 0]);
    const ks = rg(t, h0, hh + 0.2); fs.set(t - h0, eo(ks), t > h0 ? 1 : 0); fsm.set(t - h0 - 0.3, 1, t > h0 + 0.3 ? 1 : 0); land.set(rg(t, hh + 0.1, hh + 0.5), t);
    const yd = Math.round(110 * eo(ks)); line.scale.x = Math.max(0.001, eo(ks)); line.position.x = noz.x + 55 * YD * eo(ks); ticks.forEach(([m, y]) => m.visible = y <= yd);
    let g = big(yd >= 100 ? '100+ YARDS' : `${yd} YARDS`, kin(t, h0 + 0.2), 'BURNING, THICKENED FUEL', 40, '#ff8a2a');
    g += at3(cam, new THREE.Vector3(-48, 2.6, 9), 'BACKPACK FLAMETHROWER', kio(t, h0 + 0.6, h0 + 2.2), '#4fb6ff', 22);
    return { gfx: g, night: 0.2, bloom: 1.1, exposure: 1.05 };
  } };
};
B.team = ({ makeStage, p }) => {   // ch6 from above: Shermans keep heads down, riflemen guard, the flame tank fires
  const scene = outdoor(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 500); groundPatch(scene, 200, 0x463c32, 0.5); rocks(scene, 40, [-40, 40, -40, -18], 3); rocks(scene, 20, [-45, -20, -10, 30], 5); rocks(scene, 20, [20, 45, -10, 30], 7);
  const bunk = new THREE.Group(); const conc = new THREE.MeshStandardMaterial({ color: 0x6a6560, roughness: 1, bumpMap: SURF[1], bumpScale: 3 });
  const bb = new THREE.Mesh(new THREE.BoxGeometry(7, 2.6, 5), conc); bb.position.y = 1.3; bb.castShadow = bb.receiveShadow = true; bunk.add(bb);
  const slit = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.45, 0.2), new THREE.MeshBasicMaterial({ color: 0x050505 })); slit.position.set(0, 1.7, 2.52); bunk.add(slit); bunk.position.set(0, 0, -24); scene.add(bunk);
  const BK = new THREE.Vector3(0, 1.7, -21.5);
  const s1 = tank(scene, { x: -16, z: 4 }), s2 = tank(scene, { x: 16, z: 4 }); face(s1, s1.position, BK); face(s2, s2.position, BK);
  const ft = tank(scene, { x: 0, z: 16 }); face(ft, ft.position, BK); const ring0 = ring(0xff7a1a, 3.4); scene.add(ring0);
  const tr = [s1, s2].flatMap((s, j) => [0, 1, 2].map(i => [tracer(scene, s.position.clone().setY(2.3).add(BK.clone().sub(s.position).setY(0).normalize().multiplyScalar(4.5)), BK.clone().add(new THREE.Vector3((i - 1) * 1.2, 0, 0)), 0xffd080, 4), j * 0.33 + i * 0.21]));
  const hitsB = [0, 1, 2].map(i => sparkBurst(scene, BK.clone().add(new THREE.Vector3((i - 1) * 1.2, 0, 0.3)), [0, 0.4, 1], { n: 40, len: 1.4, seed: i + 2 }));
  const men = []; for (let i = 0; i < 6; i++) { const g = guy(0x4fb6ff, 1.6); scene.add(g); men.push([g, [(i % 3 - 1) * 5.5, (i < 3 ? -1 : 1) * 3.5 + 2]]); }
  const foe = guy(0xff3b30, 1.6); scene.add(foe); const shot = tracer(scene, new THREE.Vector3(), new THREE.Vector3(), 0xbfe6ff, 2);
  const smk = puffs(scene, BK.clone(), 10, 2.2, 0x6a625a, 2);
  const fa = new THREE.Vector3(); const fs = fstream(scene, fa, BK.clone(), { n: 120, up: 2.2, size: 1.6 }); const bf = fireAt(scene, BK.clone().add(new THREE.Vector3(0, 0, 0.6)), 14, 2.6, 4);
  return { scene, camera: cam, update(t) {
    const L = p.dur, h5 = hit('iwo06.l5'), h6 = hit('iwo06.l6'), h7 = hit('iwo06.l7'), hfi = hit('iwo06.l7@fired'), hr = hit('iwo06.l7@rolled');
    const k = t / L; const a = lerp(0.9, 1.35, k); camAt(cam, [Math.cos(a) * lerp(30, 22, eio(rg(t, h7 - 0.5, h7 + 1.5))), lerp(27, 15, eio(rg(t, h7 - 0.5, h7 + 1.5))), Math.sin(a) * 28 + 8], [0, 0, lerp(0, -10, eio(rg(t, h7, hfi)))]);
    const adv = eio(rg(t, hr - 0.2, hfi - 0.2)); ft.position.z = lerp(16, 2, adv); ring0.position.set(ft.position.x, 0.08, ft.position.z); ring0.material.opacity = 0.7 + 0.3 * Math.sin(t * 5);
    tr.forEach(([x, d0]) => { const ph = t - h5 - d0; x.set(ph > 0 && ph < (h7 - h5) ? (ph % 0.9) / 0.35 : 2); }); hitsB.forEach((s, i) => { const ph = t - h5 - 0.35 - i * 0.21; s.set(ph > 0 && ph < (h7 - h5) ? ph % 0.9 : -1); }); smk.set(t - h5 - 0.4);
    men.forEach(([g, [dx, dz]], i) => { g.position.set(ft.position.x + dx + Math.sin(t * 2 + i) * 0.2, 0, ft.position.z + dz); g.lookAt(g.position.x * 2, 0, g.position.z + (i < 3 ? -6 : 6)); });
    const fk = eio(rg(t, h6 + 0.1, h6 + 2.0)); foe.position.set(lerp(-30, -14, fk), 0, lerp(-6, 6, fk)); foe.rotation.z = rg(t, h6 + 2.1, h6 + 2.4) * 1.5; foe.visible = t < h7 + 0.5;
    const gun = men[0][0].position.clone().setY(1.4); shot.set(rg(t, h6 + 1.85, h6 + 2.05)); shot.l.geometry.attributes.position.setXYZ(0, gun.x, gun.y, gun.z); shot.l.geometry.attributes.position.setXYZ(1, foe.position.x, 1.2, foe.position.z); shot.l.geometry.attributes.position.needsUpdate = true;
    fa.copy(ft.position).add(BK.clone().sub(ft.position).setY(0).normalize().multiplyScalar(4.3)).setY(2.25); fs.set(t - hfi, 1, t > hfi ? 1 : 0); bf.set(rg(t, hfi + 0.3, hfi + 0.9), t);
    let g = at3(cam, s1.position.clone().setY(4), 'SHERMANS: KEEP THEIR HEADS DOWN', kio(t, h5, h7 - 0.2), '#ffd23f', 22) + at3(cam, men[0][0].position.clone().setY(3), 'RIFLEMEN: GUARD THE TANK', kio(t, h6, h7 - 0.2), '#4fb6ff', 22);
    g += at3(cam, ft.position.clone().setY(4.5), 'FLAME TANK', kin(t, h7 - 0.2), '#ff7a1a', 24) + lower('ONE TEAM', 'TANKS + RIFLEMEN', kio(t, 0.2, h5 - 0.2), '#ffd23f');
    return { gfx: g, night: 0, bloom: 0.9, exposure: 1.0 };
  } };
};
B.threats = ({ makeStage, p }) => {   // ch7: how the Japanese answered: hidden anti-tank guns, mines in soft sand, men with charges
  const scene = outdoor(makeStage), cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 500); groundPatch(scene, 200, 0x2c2826, 0.35); rocks(scene, 26, [-10, 14, 12, 24], 9, 0x3e3630); rocks(scene, 14, [-30, -8, -20, 10], 4, 0x3e3630);
  const tk = tank(scene, { x: 0, z: 0 }); const atg = new THREE.Group(); const am = new THREE.MeshStandardMaterial({ color: 0x5a5a48, roughness: 0.8 }); const sh = new THREE.Mesh(new THREE.BoxGeometry(1.4, 1.0, 0.12), am); atg.add(sh); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 2.4, 10), am); b.rotation.x = Math.PI / 2; b.position.set(0, 0.2, -1.1); atg.add(b); atg.position.set(1.5, 0.6, 15); atg.lookAt(0, 0.6, 0); scene.add(atg);
  const muz = muzzle(scene, new THREE.Vector3(1.4, 0.85, 12.8), new THREE.Vector3(0, 0, -1), 0.8); const tr = tracer(scene, new THREE.Vector3(1.4, 0.85, 12.8), new THREE.Vector3(0.3, 1.2, 1.3), 0xffd080, 3); const sp = sparkBurst(scene, new THREE.Vector3(0.3, 1.2, 1.35), [0, 0.3, 1], { n: 60, len: 1.6 });
  const mines = []; for (let i = 0; i < 7; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.12, 20), new THREE.MeshStandardMaterial({ color: 0x4a4a40, emissive: 0xff2a10, emissiveIntensity: 0 })); m.position.set(7 + (i % 4) * 2.3, 0.02, -2.5 + Math.floor(i / 4) * 3.2 + (i % 2) * 0.8); scene.add(m); const r = ring(0xff3b30, 0.7); r.position.copy(m.position).setY(0.06); scene.add(r); mines.push([m, r]); }
  const eng = guy(0x4fb6ff, 1); eng.rotation.x = 0.5; scene.add(eng); const bay = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.6, 6), new THREE.MeshStandardMaterial({ color: 0xc8c8c8, metalness: 0.8, roughness: 0.3 })); scene.add(bay);
  const foe = guy(0xff3b30, 1); scene.add(foe); const box = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.35, 0.35), new THREE.MeshStandardMaterial({ color: 0x6a5a3a })); scene.add(box);
  return { scene, camera: cam, update(t) {
    const L = p.dur, h2 = hit('iwo07.l2'), hs = hit('iwo07.l2@side'), h3 = hit('iwo07.l3'), hb = hit('iwo07.l3@bayonets'), h4 = hit('iwo07.l4');
    const ph = t < h3 - 0.15 ? 0 : t < h4 - 0.15 ? 1 : 2;
    if (ph === 0) { const k = rg(t, 0, h3); camAt(cam, [lerp(6, 4, k), 2.4, lerp(26, 24, k)], [0, 1.2, 0]); }
    else if (ph === 1) { const k = rg(t, h3, h4); camAt(cam, [lerp(22, 20, k), 4.5, lerp(7, 6, k)], [8, 0, -0.5]); }
    else { const k = rg(t, h4, L); camAt(cam, [lerp(-4, -6, k), 2.2, lerp(-12, -11, k)], [0, 0.8, 0]); }
    muz.set(t > hs - 0.3 && t < hs - 0.15 ? 1 : 0); tr.set(rg(t, hs - 0.3, hs - 0.05)); sp.set(t - hs);
    mines.forEach(([m, r], i) => { const k = rg(t, h3 + 0.3 + i * 0.12, h3 + 0.5 + i * 0.12); m.material.emissiveIntensity = k * (0.6 + 0.4 * Math.sin(t * 6 + i)); const q = (t * 1.2 + i * 0.3) % 1; r.scale.setScalar(0.6 + q); r.material.opacity = (1 - q) * k; });
    eng.position.set(lerp(12, 9.5, rg(t, h3, hb)), 0.3, 3.8); const pk = Math.sin(t * 7) * 0.5 + 0.5; bay.position.set(eng.position.x - 0.6 - pk * 0.3, 0.5, 3.3); bay.rotation.set(0.9, 0, 0.8);
    const fk = eio(rg(t, h4, L - 0.3)); foe.position.set(lerp(-14, -2.2, fk), 0, lerp(-10, -1.4, fk)); foe.rotation.x = 1.25; foe.rotation.y = 0.9; box.position.copy(foe.position).add(new THREE.Vector3(0.6, 0.3, 0.3));
    let g = ph === 0 ? at3(cam, atg.position.clone().setY(1.6), 'HIDDEN ANTI-TANK GUN', kin(t, 0.3), '#ff3b30', 26) + at3(cam, new THREE.Vector3(0.3, 2.4, 1.3), 'WAITS FOR THE SIDE', kin(t, hs), '#ffd23f', 24) : '';
    if (ph === 1) g += at3(cam, new THREE.Vector3(9, 0.6, -1), 'MINES IN SOFT SAND', kin(t, h3 + 0.4), '#ff3b30', 26) + at3(cam, eng.position.clone().setY(2.0), 'FOUND WITH BAYONETS', kin(t, hb - 0.2), '#4fb6ff', 24);
    if (ph === 2) g += at3(cam, foe.position.clone().setY(1.3), 'A MAN WITH A CHARGE', kin(t, h4 + 0.3), '#ff3b30', 26, 'READY TO DIE UNDER THE TRACKS');
    return { gfx: g, night: 0, bloom: 0.7, exposure: 1.0 };
  } };
};
B.armour = ({ p }) => {   // ch7: what the crews added: wooden planks (magnetic mines can't stick), concrete, sandbags + spare tracks
  const scene = studio(0x0c0d10, 0x17181b), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 200);
  const key = new THREE.DirectionalLight(0xffe2c0, 2.6); key.position.set(6, 9, 7); key.castShadow = true; scene.add(key); const rim = new THREE.DirectionalLight(0x9fc4ff, 1.6); rim.position.set(-7, 4, -6); scene.add(rim);
  const tk = tank(scene, {}); tk.updateMatrixWorld(true); const bx = new THREE.Box3().setFromObject(tk); const sz = bx.getSize(new THREE.Vector3());
  const hw = sz.z / 2, fx = bx.max.x; const add = new THREE.Group(); tk.add(add);
  const wood = new THREE.MeshStandardMaterial({ color: 0x8a6a44, roughness: 0.85 }), conc = new THREE.MeshStandardMaterial({ color: 0x8a8680, roughness: 1, bumpMap: SURF[1], bumpScale: 2 }), bag = new THREE.MeshStandardMaterial({ color: 0x9a8a62, roughness: 1 }), trk = new THREE.MeshStandardMaterial({ color: 0x2a2a2a, metalness: 0.6, roughness: 0.6 });
  const planks = []; for (const sd of [-1, 1]) for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.135, 0.06), wood); m.position.set(-0.2, 0.98 + i * 0.15, sd * (hw * 0.62)); m.castShadow = true; add.add(m); planks.push([m, sd, i]); }
  const slabs = []; for (const [x, y, z, w, h, d, rx] of [[2.0, 1.45, 0, 0.12, 0.9, 2.3, 0], [-0.2, 2.03, 0, 3.2, 0.1, 2.0, 0]]) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), conc); m.position.set(x, y, z); m.rotation.z = x > 1 ? -0.95 : 0; add.add(m); slabs.push(m); }
  const bags = []; for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.3, 4, 8), bag); m.rotation.x = Math.PI / 2; m.scale.set(1, 1, 0.75); m.position.set(1.65 - r * 0.22, 1.35 + r * 0.24, (i - 2) * 0.42 + (r % 2) * 0.2); add.add(m); bags.push(m); }
  const links = []; for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.15, 0.55), trk); m.position.set(2.42, 0.95 - i * 0.0, (i - 2.5) * 0.4); m.rotation.z = -0.55; add.add(m); links.push(m); }
  return { scene, camera: cam, update(t) {
    const L = p.dur, h6 = hit('iwo07.l6@planks'), h7 = hit('iwo07.l7@concrete'), h8 = hit('iwo07.l8@sandbags'), h8b = hit('iwo07.l8@tracks');
    const a = lerp(0.55, 1.05, t / L); camAt(cam, [Math.cos(a) * 10.5, lerp(3.6, 3.0, t / L), Math.sin(a) * 10.5], [0.2, 1.3, 0]);
    planks.forEach(([m, sd, i]) => { const k = eo(rg(t, h6 - 0.3 + i * 0.08, h6 + 0.1 + i * 0.08)); m.position.z = sd * (hw * 0.62 + (1 - k) * 2.5); m.visible = k > 0; });
    slabs.forEach((m, i) => { const k = eo(rg(t, h7 - 0.2 + i * 0.15, h7 + 0.3 + i * 0.15)); m.scale.setScalar(Math.max(0.001, k)); m.visible = k > 0; });
    bags.forEach((m, i) => { const k = eo(rg(t, h8 - 0.3 + i * 0.04, h8 - 0.05 + i * 0.04)); m.visible = k > 0; m.position.y = 1.35 + Math.floor(i / 5) * 0.24 + (1 - k) * 2; });
    links.forEach((m, i) => { const k = eo(rg(t, h8b - 0.2 + i * 0.05, h8b + 0.1 + i * 0.05)); m.visible = k > 0; m.scale.setScalar(Math.max(0.001, k)); });
    let g = lower('MAGNETIC MINES CAN\'T STICK', 'WOODEN PLANKS', kio(t, h6, h7 - 0.6), '#c8a070') + lower('A THICK LAYER', 'CONCRETE', kio(t, h7, h8 - 0.6), '#d0d0d0') + lower('AS EXTRA ARMOUR', 'SANDBAGS + SPARE TRACKS', kin(t, h8), '#ffd23f');
    return { gfx: g, night: 0, bloom: 0.3, exposure: 1.1 };
  } };
};
B.fuel = ({ p }) => {   // ch8: up to ten thousand gallons of fuel a day: 182 drums pile up
  const scene = studio(0x0d0b09, 0x1a1714), cam = new THREE.PerspectiveCamera(32, W / H, 0.1, 200);
  const key = new THREE.DirectionalLight(0xffe0b0, 2.4); key.position.set(-6, 10, 8); key.castShadow = true; key.shadow.camera.left = key.shadow.camera.bottom = -12; key.shadow.camera.right = key.shadow.camera.top = 12; scene.add(key);
  const N = 182, geo = new THREE.CylinderGeometry(0.29, 0.29, 0.88, 20), mats = [0x6a2a1e, 0x4a5236, 0x7a3a22].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0.4 }));
  const drums = []; let i = 0; for (let layer = 0; i < N; layer++) { const n = 13 - layer * 2; for (let r = 0; r < n && i < N; r++) for (let c = 0; c < Math.max(1, 9 - layer * 2) && i < N; c++, i++) { const m = new THREE.Mesh(geo, mats[i % 3]); m.castShadow = m.receiveShadow = true; const x = (r - (n - 1) / 2) * 0.62, z = (c - (Math.max(1, 9 - layer * 2) - 1) / 2) * 0.62; m.userData.p = [x, 0.44 + layer * 0.9, z]; scene.add(m); drums.push(m); } }
  return { scene, camera: cam, update(t) {
    const L = p.dur, hg = hit('iwo08.l9@gallons'), h0 = 0.2; const k = t / L; camAt(cam, [lerp(9.5, 8.0, k), lerp(5.2, 4.6, k), lerp(9.5, 8.4, k)], [0, 1.2, 0]);
    const kk = rg(t, h0, hg); let n = 0; drums.forEach((m, j) => { const d0 = h0 + (hg - h0 - 0.4) * j / N; const q = eo(rg(t, d0, d0 + 0.35)); const [x, y, z] = m.userData.p; m.position.set(x, y + (1 - q) * 6, z); m.visible = q > 0; if (q > 0.6) n++; });
    const gal = Math.min(10000, Math.round(n / N * 10000 / 50) * 50);
    return { gfx: big(`${num(gal)} GALLONS`, kin(t, 0.15), 'OF FUEL IN A DAY · ONE DIVISION\'S FLAME TANKS', 40, '#ff8a2a'), night: 0, bloom: 0.4, exposure: 1.05 };
  } };
};
B.dots = ({ p }) => {   // ch9: about 21,000 defenders; only 216 taken alive
  const scene = darkScene(0x050608), cam = new THREE.PerspectiveCamera(34, W / H, 0.01, 200);
  const N = 21000, cols = 210, pos = new Float32Array(N * 3), col = new Float32Array(N * 3); const alive = new Set(); let s = 3; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; while (alive.size < 216) alive.add(Math.floor(rn() * N));
  for (let i = 0; i < N; i++) { const x = (i % cols) - cols / 2, y = Math.floor(i / cols) - 50; pos.set([x * 0.05, y * 0.05, 0], i * 3); col.set([1, 0.42, 0.2], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.032, vertexColors: true, toneMapped: false })); scene.add(pts);
  const ap = new Float32Array(216 * 3); [...alive].forEach((i, j) => ap.set(pos.slice(i * 3, i * 3 + 3), j * 3)); const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.BufferAttribute(ap, 3));
  const apts = new THREE.Points(ag, new THREE.PointsMaterial({ size: 0.12, map: glowTex(), color: 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); scene.add(apts);
  return { scene, camera: cam, update(t) {
    const L = p.dur, h21 = hit('iwo09.l5@twenty'), h216 = hit('iwo09.l5@two'), ha = hit('iwo09.l5@alive'); camAt(cam, [0, 0, lerp(7.6, 6.6, t / L)], [0, 0, 0]);
    const show = rg(t, 0.1, h21 + 0.6), dim = eo(rg(t, h216 - 0.2, h216 + 0.8));
    for (let i = 0; i < N; i++) { const on = i / N < show; const a = alive.has(i); const v = on ? (a ? 1 : 1 - dim * 0.93) : 0; col[i * 3] = a ? lerp(1, 1, dim) * v : v; col[i * 3 + 1] = (a ? lerp(0.42, 1, dim) : 0.42) * v; col[i * 3 + 2] = (a ? lerp(0.2, 1, dim) : 0.2) * v; }
    g.attributes.color.needsUpdate = true; apts.material.opacity = dim;
    const gx = dim < 0.5 ? big(num(21000 * eo(rg(t, 0.1, h21 + 0.6))), kin(t, 0.1), 'DEFENDERS', 30, '#ff8a46') : big('216', kin(t, h216), 'TAKEN ALIVE DURING THE BATTLE', 30, '#ffffff');
    return { gfx: gx, night: 0, bloom: 0.6, exposure: 1.0 };
  } };
};
B.row8 = ({ p }) => {   // ch1: only eight of these tanks landed on Iwo Jima (eight tanks in a row, each lights up as it is counted)
  const scene = studio(0x090a0c, 0x141518), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 300);
  const key = new THREE.DirectionalLight(0xffe2c0, 1.4); key.position.set(-8, 12, 10); key.castShadow = true; key.shadow.camera.left = -40; key.shadow.camera.right = 40; key.shadow.camera.top = 20; key.shadow.camera.bottom = -20; scene.add(key);
  const tks = [], glows = []; for (let i = 0; i < 8; i++) { const o = tank(scene, { x: i * 7.2 - 25.2, z: 0, ry: -Math.PI / 2 }); tks.push(o); const g = ring(0xff7a1a, 3.2); g.position.set(o.position.x, 0.03, 0); scene.add(g); const f = flare(scene, [o.position.x, 1.4, 3.6], 0xff8a30, 2.2, 14); glows.push([g, f]); }
  return { scene, camera: cam, update(t) {
    const L = p.dur, he = hit('iwo01.l6@eight'); const k = t / L; camAt(cam, [lerp(-30, -8, k), lerp(4.6, 5.4, k), lerp(17, 22, k)], [lerp(-18, 4, k), 1.4, 0]);
    let n = 0; glows.forEach(([g, f], i) => { const d0 = 0.15 + i * (Math.max(0.8, he - 0.1) - 0.15) / 7; const q = eo(rg(t, d0, d0 + 0.25)); if (q > 0.5) n++; g.material.opacity = q * (0.7 + 0.3 * Math.sin(t * 4 + i)); f.material.opacity = q; f.userData.light.intensity = 14 * q; });
    return { gfx: big(`${n}`, kin(t, 0.15), n === 8 ? 'FLAME TANKS LANDED ON IWO JIMA' : 'FLAME TANKS', 40, '#ff8a2a'), night: 0, bloom: 0.8, exposure: 1.1 };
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
// generic graphics over footage (full video): p.items with absolute times
const fmtN = (f, n) => f.replace('{n}', num(n));
FILM.items = (t, p) => { let g = '';
  for (const it of p.items || []) { const a = at0(it.at), u = it.until != null ? at0(it.until) : 1e9;
    if (it.type === 'lower') g += lower(it.txt, it.sub || '', kio(t, a, u), it.col || '#ffd23f');
    else if (it.type === 'big') g += big(it.txt, kio(t, a, u), it.sub || '', it.top || 70, it.col || '#ffd23f');
    else if (it.type === 'count') { const h = at0(it.hit); const n = (it.from || 0) + ((it.to) - (it.from || 0)) * eo(rg(t, a, h)); g += big(fmtN(it.fmt || '{n}', Math.round(n / (it.step || 1)) * (it.step || 1)), kio(t, a - 0.1, u), it.sub || '', it.top || 70, it.col || '#ffd23f'); }
    else if (it.type === 'tag') g += tag(it.x, it.y, it.txt, kio(t, a, u), it.col || '#ffd23f', it.size || 28, it.sub || '');
    else if (it.type === 'quote') { const k = kio(t, a, u); if (k > 0) g += `<div style="position:absolute;left:0;right:0;top:0;bottom:0;background:rgba(4,6,10,${0.55 * k})"></div><div style="position:absolute;left:150px;right:150px;top:200px;text-align:center;opacity:${k};${F}">
      <div style="font-size:120px;line-height:0.6;color:#ffd23f">“</div><div style="font-size:50px;line-height:1.25;color:#fff;text-shadow:0 6px 22px #000">${it.lines.map((l, i) => `<span style="opacity:${eo(rg(t, at0(it.lt[i]) - 0.1, at0(it.lt[i]) + 0.4))}">${l}</span>`).join('<br>')}</div>
      <div style="margin-top:26px;font-size:26px;color:#ffd23f;letter-spacing:4px;opacity:${eo(rg(t, a + 0.6, a + 1.1))}">${it.by}</div></div>`; }
    else if (it.type === 'title') { const k = kio(t, a, u); if (k > 0) g += `<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%, rgba(0,0,0,${0.15 * k}), rgba(0,0,0,${0.55 * k}))"></div><div style="position:absolute;left:0;right:0;top:250px;text-align:center;opacity:${k};transform:scale(${1.08 - 0.08 * eo(k)});${F}">
      <div style="font-size:28px;color:#ffd23f;letter-spacing:10px">${it.sub || ''}</div><div style="font-size:112px;line-height:1;color:#fff;-webkit-text-stroke:5px #000;paint-order:stroke fill;text-shadow:0 10px 30px rgba(0,0,0,.8);margin-top:12px">${it.txt}</div></div>`; }
  } return g; };

B.film = ({ which, p }) => { const scene = darkScene(0x000000), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 200); camAt(cam, [0, 0, 5], [0, 0, 0]);
  return { scene, camera: cam, update(t) { return { gfx: FILM[which] ? FILM[which](t, p) : '', night: 0, bloom: 0, exposure: 1 }; } }; };

export const SHOTS = PLANT.map(([a, b, kind, which, p]) => ({ start: a, end: b, cuts: (p && p.cuts) || [], build: ctx => { T0 = a; const s = B[kind]({ ...ctx, which, p: { dur: b - a, ...(p || {}) } }); const u = s.update; s.update = (t, g) => { T0 = a; return u(t, g); }; return s; } }));
