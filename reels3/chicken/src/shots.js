// "Stop Washing Raw Chicken" — AH CRICKET cooking Short #5 (realistic pipeline, 15 Dec).
// EVENING kitchen (teal glazed tiles, navy cabinets, warm pendants, dusk window), real MakeHuman mom (Kimodo clips) at an island sink.
// UV reveal: the room drops to violet black-light and every splash glows green (dots spread up to ~1 m, sponge, salad, sink).
// Macro world: rod bacteria with flagella on the counter / on chicken skin under running water / dying in the pan heat.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { loadCast, makeReal } from './realperson.js';
import { BEATS, CAPS, WORD } from './timing.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const range = (t, a, d) => clamp((t - a) / d);
const rngS = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [-0.3, 2.2, 'WASH RAW CHICKEN?', 50],   // hook question from frame 1 (growth rules)
  [Wd('uv', 'l2', B(1) + 0.5), B(2) - 0.05, 'UV LIGHT ON', 72],
  [Wd('three', 'l4', B(3) + 1.0), B(4) - 0.05, '3 FEET!', 100],
  [Wd('sixty', 'l6', B(5) + 1.0), B(6) - 0.05, '60% OF SINKS', 80],
  [Wd('one', 'l7', B(6) + 0.3), B(7) - 0.05, '1 IN 4 SALADS', 76],
  [Wd('thirty', 'l8', B(7) + 1.4), B(8) - 0.05, '32 HOURS', 96],
  [Wd('seventy', 'l11', B(10) + 1.2), B(11) - 0.05, '74°C / 165°F', 80],
];

// ---- Kimodo clips for this reel (fallbacks keep the engine running until they land) ----
const WANT = { wash: 'kimodo/ch_wash', shock: 'kimodo/ch_shock', wipe: 'kimodo/ch_wipe', pat: 'kimodo/ch_pat', ask: 'kimodo/ch_ask' };
const FALL = { wash: 'kimodo/fb_coldhands', shock: 'kimodo/scared', wipe: 'kimodo/explain', pat: 'kimodo/explain', ask: 'kimodo/explain' };
const CL = {};
WANT.wash = 'kimodo/fb_coldhands';   // ch_wash never finished on the runner; rubbing-hands clip + forward lean reads as washing
for (const k in WANT) { const ok = await fetch(`./assets/lib/${WANT[k]}.bvh`, { method: 'HEAD' }).then(r => r.ok).catch(() => false); CL[k] = ok ? WANT[k] : FALL[k]; }
await loadCast(['real_mom'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = (n, rep, o = {}) => new THREE.MeshStandardMaterial({ map: tex(`./assets/ph/tex/${n}/Diffuse.jpg`, rep, true), normalMap: tex(`./assets/ph/tex/${n}/nor_gl.jpg`, rep),
  roughnessMap: tex(`./assets/ph/tex/${n}/Rough.jpg`, rep), ...o });
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const ctex = (c, rep = [1, 1], srgb = true) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const sh = o => { o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
function normalFrom(hc, k = 2) { const w = hc.width, h = hc.height, src = hc.getContext('2d').getImageData(0, 0, w, h).data; const [c, x] = canvas(w, h); const im = x.createImageData(w, h);
  const H = (i, j) => src[(((j + h) % h) * w + ((i + w) % w)) * 4] / 255;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const dx = (H(i + 1, j) - H(i - 1, j)) * k, dy = (H(i, j + 1) - H(i, j - 1)) * k, n = Math.hypot(dx, dy, 1), o = (j * w + i) * 4;
    im.data[o] = (-dx / n * 0.5 + 0.5) * 255; im.data[o + 1] = (dy / n * 0.5 + 0.5) * 255; im.data[o + 2] = (1 / n * 0.5 + 0.5) * 255; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); return c; }
const newScene = (bg) => { const s = new THREE.Scene(); s.userData.sky = new THREE.Object3D(); s.background = new THREE.Color(bg); return s; };
let ENV = null;
function env(s, k = 1) { if (!s.environment && window.__R) { if (!ENV) ENV = new THREE.PMREMGenerator(window.__R).fromScene(new RoomEnvironment(), 0.04).texture; s.environment = ENV; } s.environmentIntensity = k; }
const GREEN = new THREE.Color(0x8dff5a);

// ======================= EVENING KITCHEN =======================
const KIT = newScene(0x0c1424);
const TOP = 0.92, BACKZ = -1.25;
const SINK = V(-0.12, TOP, 0.62);
const L = {};   // lights (normal + uv)
{ const s = KIT;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), pbr('laminate_floor_02', 3, { roughness: 0.55, color: 0x9a8a7a })); fl.rotation.x = -Math.PI / 2; fl.position.z = 0.5; fl.receiveShadow = true; s.add(fl);
  // teal glazed vertical tiles (stacked), with a real normal map
  const [tc, tx] = canvas(512, 512), [hc, hx] = canvas(512, 512); tx.fillStyle = '#20393b'; tx.fillRect(0, 0, 512, 512); hx.fillStyle = '#000'; hx.fillRect(0, 0, 512, 512);
  const r = rngS(5);
  for (let row = 0; row < 2; row++) for (let col = 0; col < 8; col++) { const x = col * 64, y = row * 256, v = r();
    tx.fillStyle = `rgb(${38 + v * 14},${104 + v * 18},${106 + v * 16})`; tx.beginPath(); tx.roundRect(x + 3, y + 3, 58, 250, 6); tx.fill();
    const g = hx.createLinearGradient(x, 0, x + 64, 0); g.addColorStop(0, '#777'); g.addColorStop(0.15, '#fff'); g.addColorStop(0.85, '#fff'); g.addColorStop(1, '#777'); hx.fillStyle = g; hx.beginPath(); hx.roundRect(x + 3, y + 3, 58, 250, 8); hx.fill(); }
  const tileM = new THREE.MeshPhysicalMaterial({ map: ctex(tc, [6, 1.4]), normalMap: ctex(normalFrom(hc, 3), [6, 1.4], false), roughness: 0.15, clearcoat: 0.8, clearcoatRoughness: 0.1 });
  const paintM = std(0x5d5a55, { roughness: 0.92 });
  const wall = (w, h, x, y, m) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, BACKZ); o.receiveShadow = true; s.add(o); return o; };
  const WY0 = 1.05, WY1 = 2.15;
  wall(1.55, 0.68, -2.225, 1.26, tileM); wall(2.85, 0.68, 1.075, 1.26, tileM); wall(1.1, 0.13, -0.9, 0.985, tileM);
  wall(6, 0.95, 0, 0.475, paintM); wall(1.55, 1.1, -2.225, 2.15, paintM); wall(2.85, 1.1, 1.075, 2.15, paintM); wall(1.1, 0.55, -0.9, 2.425, paintM);
  { // dusk outside: deep blue sky, house silhouettes, a few warm windows
    const [c, x] = canvas(1024, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#0b1636'); g.addColorStop(0.55, '#2b3f78'); g.addColorStop(0.68, '#6a5a8a'); g.addColorStop(1, '#141a2a'); x.fillStyle = g; x.fillRect(0, 0, 1024, 1024);
    const q = rngS(9); for (let i = 0; i < 9; i++) { const bx = i * 120 + q() * 40, bw = 90 + q() * 60, bh = 220 + q() * 180; x.fillStyle = '#0a0e18'; x.beginPath(); x.moveTo(bx, 1024 - bh); x.lineTo(bx + bw / 2, 1024 - bh - 60); x.lineTo(bx + bw, 1024 - bh); x.lineTo(bx + bw, 1024); x.lineTo(bx, 1024); x.fill();
      if (q() < 0.7) { x.fillStyle = '#ffc56a'; x.globalAlpha = 0.85; x.fillRect(bx + 20, 1024 - bh + 40, 22, 30); x.globalAlpha = 1; } }
    x.filter = 'blur(3px)'; x.drawImage(c, 0, 0); x.filter = 'none';
    const out = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false })); out.position.set(-0.9, 1.6, BACKZ - 1.2); s.add(out); L.out = out; }
  const frM = std(0x1d2430, { roughness: 0.35 });
  for (const [w, h, x, y] of [[1.16, 0.06, -0.9, WY0], [1.16, 0.06, -0.9, WY1], [0.06, 1.16, -1.45, 1.6], [0.06, 1.16, -0.35, 1.6], [0.035, 1.1, -0.9, 1.6]]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), frM); m.position.set(x, y, BACKZ); m.castShadow = true; s.add(m); }
  const cabM = new THREE.MeshPhysicalMaterial({ color: 0x24324c, roughness: 0.45, clearcoat: 0.35 }), brass = std(0xc9a24f, { metalness: 1, roughness: 0.28 });
  const oak = pbr('oak_veneer_01', 1.5, { roughness: 0.42, color: 0xb08860 });
  for (let i = 0; i < 8; i++) { const x = -2.6 + i * 0.62 + 0.31; const d = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.78, 0.04, 2, 0.008), cabM); d.position.set(x, 0.47, BACKZ + 0.6); s.add(sh(d));
    const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, 0.12, 4, 8), brass); hd.rotation.z = Math.PI / 2; hd.position.set(x, 0.8, BACKZ + 0.63); s.add(hd); }
  const top = new THREE.Mesh(new RoundedBoxGeometry(5.2, 0.045, 0.66, 2, 0.01), oak); top.position.set(0, TOP - 0.022, BACKZ + 0.33); s.add(sh(top));
  // under-shelf LED strip + upper shelf with jars + a plant (warm practicals)
  const shelf = new THREE.Mesh(new RoundedBoxGeometry(2.2, 0.04, 0.24, 2, 0.008), oak); shelf.position.set(0.9, 1.72, BACKZ + 0.12); s.add(sh(shelf));
  const led = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.008, 0.02), new THREE.MeshBasicMaterial({ color: 0xffd9a0 })); led.position.set(0.9, 1.695, BACKZ + 0.2); s.add(led); L.ledM = led.material;
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xe8f2f2, roughness: 0.05, transparent: true, opacity: 0.35, clearcoat: 1 });
  const fills = [0xd9a54a, 0xb8442a, 0xe7dcc4, 0x6d4c2e, 0xd9cc9b, 0x8a6a3a];
  for (let i = 0; i < 6; i++) { const x = 0.05 + i * 0.3, hgt = 0.16 + (i % 2) * 0.06; const j = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, hgt, 24), glassM); j.position.set(x, 1.74 + hgt / 2, BACKZ + 0.12); s.add(j);
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, hgt * 0.7, 20), std(fills[i], { roughness: 0.8 })); f.position.set(x, 1.74 + hgt * 0.36, BACKZ + 0.12); s.add(f); }
  // hob + pan on the back counter (used in the cooking shots)
  const hob = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.008, 0.5), new THREE.MeshPhysicalMaterial({ color: 0x0b0b0d, roughness: 0.1, clearcoat: 1 })); hob.position.set(1.0, TOP + 0.004, BACKZ + 0.33); s.add(hob);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.08, 0.11, 40), new THREE.MeshBasicMaterial({ color: 0xff3a10, transparent: true, opacity: 0.0 })); ring.rotation.x = -Math.PI / 2; ring.position.set(1.0, TOP + 0.009, BACKZ + 0.33); s.add(ring); L.ring = ring;
  // two pendants over the island
  L.pend = [];
  for (const px of [-0.55, 0.45]) { const pend = new THREE.Group(); const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.7, 6), std(0x111111)); cord.position.y = 0.42; pend.add(cord);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.15, 32, 16, 0, 6.29, 0, 1.25), std(0xc9a24f, { metalness: 0.9, roughness: 0.3, side: THREE.DoubleSide })); dome.position.y = 0.05; pend.add(dome);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffe2b0 })); bulb.position.y = -0.01; pend.add(bulb);
    pend.position.set(px, 2.2, 0.55); s.add(pend);
    const pl = new THREE.SpotLight(0xffc98a, 5, 4, 0.8, 0.7, 1.5); pl.position.set(px, 2.15, 0.55); pl.target.position.set(px * 0.6, TOP, 0.55); pl.castShadow = true; pl.shadow.mapSize.set(1024, 1024); pl.shadow.bias = -0.0006; s.add(pl, pl.target);
    L.pend.push({ pl, bm: bulb.material }); }
  // island with a sink (white quartz top, navy base)
  const quartz = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#cfccc5'; x.fillRect(0, 0, 512, 512); const q = rngS(13);
    for (let i = 0; i < 3000; i++) { x.fillStyle = `rgba(${120 + q() * 60},${120 + q() * 60},${125 + q() * 60},${q() * 0.15})`; x.fillRect(q() * 512, q() * 512, 1 + q() * 3, 1 + q() * 3); }
    for (let i = 0; i < 8; i++) { x.strokeStyle = `rgba(150,150,160,${0.08 + q() * 0.12})`; x.lineWidth = 1 + q() * 2; x.beginPath(); let a = q() * 512, b = q() * 512; x.moveTo(a, b); for (let k = 0; k < 20; k++) { a += (q() - 0.3) * 40; b += (q() - 0.5) * 30; x.lineTo(a, b); } x.stroke(); }
    return new THREE.MeshPhysicalMaterial({ map: ctex(c, [1.5, 1]), roughness: 0.35, clearcoat: 0.4, clearcoatRoughness: 0.25 }); })();
  const isl = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.68, 0.66, 2, 0.01), cabM); isl.position.set(0, 0.34, 0.66); s.add(sh(isl));   // body stops below the sink basin
  for (const [w, d, x, z] of [[1.7, 0.02, 0, 0.98], [1.7, 0.02, 0, 0.34], [0.02, 0.66, -0.84, 0.66], [0.02, 0.66, 0.84, 0.66]]) { const pn = new THREE.Mesh(new THREE.BoxGeometry(w, 0.2, d), cabM); pn.position.set(x, 0.77, z); s.add(sh(pn)); }
  // top in 4 pieces around the sink hole
  const hw = 0.27, hd2 = 0.19, X0 = -0.925, X1 = 0.925, Z0 = 0.27, Z1 = 1.05;
  const piece = (x0, x1, z0, z1) => { const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.05, z1 - z0), quartz); m.position.set((x0 + x1) / 2, TOP - 0.025, (z0 + z1) / 2); s.add(sh(m)); };
  piece(X0, SINK.x - hw, Z0, Z1); piece(SINK.x + hw, X1, Z0, Z1); piece(SINK.x - hw, SINK.x + hw, Z0, SINK.z - hd2); piece(SINK.x - hw, SINK.x + hw, SINK.z + hd2, Z1);
  const steel = std(0xd9dde2, { metalness: 0.75, roughness: 0.35, side: THREE.DoubleSide });
  const bM = std(0x8a9098, { metalness: 0.8, roughness: 0.3, side: THREE.DoubleSide }), noM = new THREE.MeshBasicMaterial({ visible: false });
  const basin = new THREE.Mesh(new THREE.BoxGeometry(hw * 2, 0.2, hd2 * 2, 1, 1, 1), [bM, bM, noM, bM, bM, bM]); basin.position.set(SINK.x, TOP - 0.1, SINK.z); s.add(basin); const sl = new THREE.PointLight(0xffe0c0, 0.5, 0.8, 1.5); sl.position.set(SINK.x, TOP - 0.02, SINK.z + 0.05); s.add(sl); L.sinkL = sl;
  for (const [w, d, x, z] of [[hw * 2 + 0.03, 0.015, 0, -hd2 - 0.0075], [hw * 2 + 0.03, 0.015, 0, hd2 + 0.0075], [0.015, hd2 * 2, -hw - 0.0075, 0], [0.015, hd2 * 2, hw + 0.0075, 0]]) {
    const lip = new THREE.Mesh(new THREE.BoxGeometry(w, 0.008, d), std(0xe6e9ec, { metalness: 0.9, roughness: 0.2 })); lip.position.set(SINK.x + x, TOP + 0.003, SINK.z + z); s.add(lip); }
  const drain = new THREE.Mesh(new THREE.CircleGeometry(0.03, 24), std(0x333333, { metalness: 1 })); drain.rotation.x = -Math.PI / 2; drain.position.set(SINK.x, TOP - 0.198, SINK.z); s.add(drain);
  // tap at the back edge of the sink, spout toward the camera
  const tap = new THREE.Group(); const post = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.022, 0.2, 16), steel); post.position.y = 0.1; tap.add(post);
  const arc = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.013, 10, 24, Math.PI), steel); arc.rotation.y = Math.PI / 2; arc.position.set(0, 0.2, 0.1); tap.add(arc);
  tap.position.set(SINK.x, TOP, SINK.z - hd2 - 0.04); s.add(sh(tap));
  L.spout = V(SINK.x, TOP + 0.19, SINK.z - hd2 - 0.04 + 0.2);
  // light rig: warm pendants + cool dusk fill + soft key on the face; UV = violet tubes
  const key = new THREE.SpotLight(0xffe7d0, 4.5, 8, 0.55, 0.8, 1.4); key.position.set(1.1, 2.2, 2.4); key.target.position.set(-0.1, 1.4, 0); s.add(key, key.target);
  const fill = new THREE.DirectionalLight(0x6f8cff, 0.6); fill.position.set(-2, 1.6, 2.5); s.add(fill);
  const hemi = new THREE.HemisphereLight(0x8aa0d0, 0x3a2a20, 0.45); s.add(hemi);
  const uv1 = new THREE.PointLight(0x7a3cff, 0, 5, 1.2); uv1.position.set(-0.6, 2.1, 1.0); const uv2 = new THREE.PointLight(0x6a2cff, 0, 5, 1.2); uv2.position.set(0.8, 2.0, 1.6); s.add(uv1, uv2);
  const uvA = new THREE.HemisphereLight(0x4a1a9a, 0x14062a, 0); s.add(uvA);
  Object.assign(L, { key, fill, hemi, uv1, uv2, uvA });
}
// --- props ---
const props = new THREE.Group(); KIT.add(props);
function chickenThigh(seed = 3) {   // raw chicken thigh: lumpy pale-pink skin with goose-bump pores, wet sheen
  const geo = new THREE.SphereGeometry(1, 64, 40); const p = geo.attributes.position; const q = rngS(seed);
  const ph = [q() * 6, q() * 6, q() * 6];
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const n = v.clone();
    const f = 1 + 0.12 * Math.sin(n.x * 3 + ph[0]) * Math.sin(n.z * 2.5 + ph[1]) + 0.06 * Math.sin(n.y * 6 + n.x * 4 + ph[2]) + 0.015 * Math.sin(n.x * 40) * Math.sin(n.z * 38);
    v.multiplyScalar(f); v.x *= 0.075; v.y *= 0.03; v.z *= 0.055; if (v.y < 0) v.y *= 0.5; p.setXYZ(i, v.x, v.y, v.z); }
  geo.computeVertexNormals();
  const [c, x] = canvas(256, 256); x.fillStyle = '#e9c3b4'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${200 + q() * 40},${150 + q() * 40},${140 + q() * 30},0.5)`; x.beginPath(); x.arc(q() * 256, q() * 256, 1 + q() * 4, 0, 7); x.fill(); }
  for (let i = 0; i < 12; i++) { x.fillStyle = 'rgba(255,240,215,0.6)'; x.beginPath(); x.ellipse(q() * 256, q() * 256, 10 + q() * 20, 5 + q() * 10, q() * 3, 0, 7); x.fill(); }   // fat patches
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: ctex(c), roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.15, sheen: 0.4, sheenColor: new THREE.Color(1, 0.8, 0.75) }));
  return sh(m); }
const chick = chickenThigh(3); props.add(chick);
const chick2 = chickenThigh(7); chick2.position.set(0.32, TOP + 0.02, 0.48); chick2.rotation.y = 0.8; props.add(chick2);   // on a plate next to the sink
const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.1, 0.015, 40), std(0xf4f2ee, { roughness: 0.25 })); plate.position.set(0.32, TOP + 0.008, 0.48); props.add(sh(plate));
function bowl(x, z) { const g = new THREE.Group(); const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push(new THREE.Vector2(0.03 + 0.1 * Math.sin(u * Math.PI / 2), u * 0.08)); }
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), std(0xf2efe8, { roughness: 0.25, side: THREE.DoubleSide })); g.add(b); const q = rngS(x * 1000 | 0 + 11);
  const lm = new THREE.MeshPhysicalMaterial({ color: 0x5fae3a, roughness: 0.4, clearcoat: 0.5, side: THREE.DoubleSide });
  for (let i = 0; i < 22; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), lm); lf.scale.set(1, 0.25, 0.7); const a = q() * 6.28, r = q() * 0.07;
    lf.position.set(Math.cos(a) * r, 0.07 + q() * 0.03, Math.sin(a) * r); lf.rotation.set((q() - 0.5) * 1.2, a, (q() - 0.5) * 1.2); g.add(lf); }
  for (let i = 0; i < 4; i++) { const tm = new THREE.Mesh(new THREE.SphereGeometry(0.017, 14, 10), new THREE.MeshPhysicalMaterial({ color: 0xd8261a, roughness: 0.2, clearcoat: 1 })); const a = q() * 6.28; tm.position.set(Math.cos(a) * 0.05, 0.095, Math.sin(a) * 0.05); g.add(tm); }
  g.position.set(x, TOP, z); return sh(g); }
const salad = bowl(0.62, 0.62); props.add(salad);
const sponge = (() => { const g = new THREE.Group(); const y = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.03, 0.065, 3, 0.008), std(0xf2c230, { roughness: 0.9 })); g.add(y);
  const gr = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.01, 0.065, 2, 0.003), std(0x2f7a3a, { roughness: 0.95 })); gr.position.y = 0.02; g.add(gr); g.position.set(-0.52, TOP + 0.015, 0.45); g.rotation.y = 0.3; return sh(g); })(); props.add(sponge);
const towel = (() => { const g = new THREE.PlaneGeometry(0.22, 0.24, 20, 20); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 40) * 0.003 + Math.sin(p.getY(i) * 33) * 0.002); g.computeVertexNormals();
  const m = new THREE.Mesh(g, std(0xd8d6d0, { roughness: 1, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.set(0.32, TOP + 0.035, 0.48); m.visible = false; props.add(m); return m; })();
// running water (scrolling streak texture) + splash droplets
const stream = (() => { const [c, x] = canvas(64, 256); x.clearRect(0, 0, 64, 256); for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(255,255,255,${0.2 + Math.random() * 0.5})`; x.fillRect(Math.random() * 64, Math.random() * 256, 2 + Math.random() * 4, 20 + Math.random() * 60); }
  const t = ctex(c, [1, 2], true); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.012, 0.36, 16, 1, true), new THREE.MeshPhysicalMaterial({ map: t, color: 0xdff2ff, transparent: true, opacity: 0.55, roughness: 0.05, depthWrite: false }));
  m.position.copy(L.spout).add(V(0, -0.18, 0)); KIT.add(m); return { m, t }; })();
const DROPS = []; { const q = rngS(21);
  for (let i = 0; i < 90; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.0045, 10, 8), new THREE.MeshPhysicalMaterial({ color: 0xdff2ff, roughness: 0.02, transparent: true, opacity: 0.7, emissive: 0x000000 })); m.visible = false; KIT.add(m);
    const a = q() * 6.28, sp = 0.6 + q() * 1.4, up = 1.2 + q() * 1.6; DROPS.push({ m, a, sp, up, t0: q() }); } }
function splash(t, k = 1, uv = 0, slow = 1) {   // droplets bursting out of the sink in arcs, looping
  for (const d of DROPS) { const u = ((t * 0.9 * slow + d.t0) % 1); const tt = u * 0.75; d.m.visible = k > 0.01 && u < 0.98;
    d.m.position.set(SINK.x + Math.cos(d.a) * d.sp * tt * 0.5, TOP + 0.03 + d.up * tt * 0.45 - 4.9 * tt * tt * 0.45, SINK.z + Math.sin(d.a) * d.sp * tt * 0.5);
    d.m.material.emissive.copy(GREEN).multiplyScalar(uv * 2.2); d.m.material.color.setRGB(lerp(0.87, 0.55, uv), lerp(0.95, 1, uv), lerp(1, 0.35, uv)); } }
// germ splatter that glows under UV: instanced dots on the island top, around the sink, out to ~1 m (3 ft)
const GERM = (() => { const N = 2600, q = rngS(33); const im = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 14), new THREE.MeshBasicMaterial({ color: GREEN, toneMapped: false, transparent: true, opacity: 0.95, depthWrite: false }), N);
  const D_ = []; const M = new THREE.Matrix4();
  for (let i = 0; i < N; i++) { const a = q() * 6.28, r = i < 500 ? q() * 0.2 : Math.pow(q(), 0.7) * 1.0; let x = SINK.x + Math.cos(a) * r, z = SINK.z + Math.sin(a) * r * 0.85;
    const inSink = Math.abs(x - SINK.x) < 0.27 && Math.abs(z - SINK.z) < 0.19; const onIsl = x > -0.92 && x < 0.92 && z > 0.27 && z < 1.05; const onBack = z < BACKZ + 0.66 && z > BACKZ;
    let y = inSink ? TOP - 0.19 : onIsl ? TOP + 0.002 : onBack ? TOP + 0.002 : 0.005; if (!inSink && !onIsl && !onBack) { y = 0.004; }
    D_.push({ x, y, z, r, s: 0.0015 + q() * 0.0035 * (1 - r * 0.4) }); }
  im.frustumCulled = false; KIT.add(im);
  return { im, D_, show(k, rmax = 1.0) { let n = 0; for (const d of D_) { const on = d.r <= rmax; M.compose(V(d.x, d.y, d.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)), V(1, 1, 1).multiplyScalar(on ? d.s : 0.00001)); im.setMatrixAt(n++, M); }
      im.instanceMatrix.needsUpdate = true; im.material.opacity = k; im.visible = k > 0.01; } }; })();
// glow layers on the sponge, salad and sink walls (green emissive shells)
const glowM = new THREE.MeshBasicMaterial({ color: GREEN, toneMapped: false, transparent: true, opacity: 0, depthWrite: false });
const sGlow = new THREE.Mesh(new RoundedBoxGeometry(0.106, 0.036, 0.071, 3, 0.01), glowM); sGlow.position.copy(sponge.position); sGlow.rotation.copy(sponge.rotation); KIT.add(sGlow);
const saladGlow = (() => { const g = new THREE.Group(); const q = rngS(41); for (let i = 0; i < 40; i++) { const d = new THREE.Mesh(new THREE.CircleGeometry(0.004 + q() * 0.006, 10), glowM); const a = q() * 6.28, r = q() * 0.08;
  d.position.set(Math.cos(a) * r, 0.1 + q() * 0.02, Math.sin(a) * r); d.rotation.x = -Math.PI / 2 + (q() - 0.5); g.add(d); } g.position.copy(salad.position); KIT.add(g); return g; })();
function uvMode(k) {   // 0 = warm evening, 1 = black-light
  L.key.intensity = 4.5 * (1 - k); L.fill.intensity = 0.6 * (1 - k) + 0.1 * k; L.hemi.intensity = 0.45 * (1 - k);
  for (const p of L.pend) { p.pl.intensity = 5 * (1 - k); p.bm.color.setRGB(lerp(1, 0.2, k), lerp(0.89, 0.1, k), lerp(0.69, 0.35, k)); }
  L.sinkL.color.setRGB(lerp(1, 0.55, k), lerp(0.88, 0.3, k), lerp(0.75, 1, k)); L.sinkL.intensity = 0.5 + 0.6 * k; L.uv1.intensity = 6 * k; L.uv2.intensity = 5 * k; L.uvA.intensity = 1.2 * k; L.ledM.color.setRGB(lerp(1, 0.45, k), lerp(0.85, 0.2, k), lerp(0.63, 1, k));
  L.out.material.color.setScalar(1 - 0.7 * k); }

// --- the real mom (Kimodo motion), behind the island sink facing the camera ---
const MOM = makeReal({ who: 'real_mom', idle: [0.5, 0.3], iris: 0x4a3020 }); KIT.add(MOM.root);
const MOMZ = 0.0;
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(f, t, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3, lk = f.look || [0, 0];
  MOM.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.7, [2.3])) }); }
function wash(t) {   // lean over the sink, hands brought down into the stream by IK, rubbing the chicken in small circles
  mom(t, 'wash', 1.0 + 1.1 * (1 - Math.cos(t * 0.8)), 0.0001, { spine: [0.35, 0, 0], neck: [0.45, 0, 0] });
  const c = V(SINK.x + 0.01 * Math.sin(t * 7), TOP + 0.1 + 0.015 * Math.sin(t * 5.3), SINK.z - 0.06 + 0.012 * Math.cos(t * 7));
  for (let k = 0; k < 3; k++) { MOM.reach('r', c.clone().add(V(-0.055, 0, 0.01))); MOM.reach('l', c.clone().add(V(0.055, 0, 0.01))); }
  MOM.root.updateMatrixWorld(true); const a = MOM.B.RightHand.getWorldPosition(V()), b = MOM.B.LeftHand.getWorldPosition(V());
  if (chick.parent !== KIT) KIT.attach(chick); chick.position.copy(a).add(b).multiplyScalar(0.5).add(V(0, -0.055, 0.05)); chick.rotation.set(0.25 * Math.sin(t * 3), t * 0.6, 0.3 * Math.sin(t * 2.3)); }
function mom(t, clip, from, speed = 1, o = {}) { MOM.root.visible = true; MOM.tick(t); MOM.root.position.set(o.x ?? SINK.x, 0, o.z ?? MOMZ); MOM.root.rotation.set(0, o.ry ?? 0, 0);
  MOM.setPose({ clip: CL[clip], from, speed, neck: o.neck, head: o.head, spine: o.spine }); }
const HO = (QS.get('ho') || '0,0.07,-0.05').split(',').map(Number), HR = (QS.get('hr') || '0,0,0').split(',').map(Number), FC = (QS.get('fc') || '1.0,0,0').split(',').map(Number);
function inHand(obj, side = 'Right', o = HO, r = HR) { const f = MOM.B[side + 'HandFinger1']; if (f) { f.rotateX(FC[0]); f.updateMatrixWorld(true); }
  const hb = MOM.B[side + 'Hand']; MOM.root.updateMatrixWorld(true); hb.updateMatrixWorld(true); const q = hb.getWorldQuaternion(new THREE.Quaternion());
  if (obj.parent !== KIT) KIT.attach(obj); obj.position.copy(hb.localToWorld(V(...o).divideScalar(hb.getWorldScale(V()).x))); obj.quaternion.copy(q).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...r))); }
const restChick = () => { if (chick.parent !== props) props.attach(chick); chick.position.set(SINK.x + 0.02, TOP - 0.17, SINK.z); chick.quaternion.identity(); };
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.006 * k, Math.sin(t * 1.9 + 1) * 0.004 * k, Math.sin(t * 0.7) * 0.003 * k);
const shakeV = (t, a) => V(Math.sin(t * 61) * a, Math.sin(t * 47 + 1) * a, 0);
const KCAM = new THREE.PerspectiveCamera(34, 720 / 1280, 0.01, 60);
function cam(C, pos, look, fov = 34, roll = 0) { C.fov = fov; C.position.copy(pos); C.up.set(Math.sin(roll), Math.cos(roll), 0); C.lookAt(look); C.updateProjectionMatrix(); }
// extra salad bowls for the "1 in 4" shot
const ROW = [-0.45, -0.15, 0.15, 0.45].map((x, i) => { const b = bowl(x, 0.75); b.visible = false; KIT.add(b); const g = saladGlow.clone(); g.position.copy(b.position); g.visible = false; KIT.add(g); return { b, g }; });
// thermometer for the cooking shot: steel probe + body with a canvas screen
const thermo = (() => { const g = new THREE.Group(); const steelT = std(0xd7dbe0, { metalness: 1, roughness: 0.2 });
  const probe = new THREE.Mesh(new THREE.CylinderGeometry(0.0025, 0.0025, 0.13, 12), steelT); probe.position.y = -0.065; g.add(probe);
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.11, 0.022, 3, 0.008), std(0xd8342a, { roughness: 0.4 })); body.position.y = 0.055; g.add(body);
  const [c, x] = canvas(256, 160); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.04, 0.025), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); scr.position.set(0, 0.075, 0.0115); g.add(scr);
  g.visible = false; KIT.add(g); return { g, set(v) { x.fillStyle = '#c9e6c0'; x.fillRect(0, 0, 256, 160); x.fillStyle = v >= 74 ? '#0a6a1a' : '#111'; x.font = '900 100px Montserrat, Arial'; x.textAlign = 'center'; x.fillText(`${Math.round(v)}°`, 128, 118); t.needsUpdate = true; } }; })();
// frying pan on the island (cooking shot): golden chicken, steam
const fry = (() => { const g = new THREE.Group(); const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.13, 0.04, 40, 1, true), std(0x2a2a2c, { metalness: 0.6, roughness: 0.35, side: THREE.DoubleSide })); pan.position.y = 0.02; g.add(pan);
  const bot = new THREE.Mesh(new THREE.CircleGeometry(0.13, 40), std(0x1d1d1f, { metalness: 0.5, roughness: 0.4 })); bot.rotation.x = -Math.PI / 2; bot.position.y = 0.003; g.add(bot);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.2, 10), std(0x111111)); hd.rotation.z = Math.PI / 2; hd.position.set(0.24, 0.03, 0); g.add(hd);
  const c1 = chickenThigh(11); c1.material = c1.material.clone(); c1.position.set(-0.04, 0.03, 0.01); g.add(c1); const c2 = chickenThigh(13); c2.material = c1.material; c2.position.set(0.05, 0.03, -0.03); c2.rotation.y = 1.2; g.add(c2);
  g.position.set(1.0, TOP + 0.01, BACKZ + 0.33); g.visible = false; KIT.add(g); return { g, m: c1.material }; })();
const steam = (() => { const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const t = ctex(c); const S = []; for (let i = 0; i < 18; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0 })); KIT.add(s); S.push(s); } return S; })();
function steamAt(p, t, k) { steam.forEach((s, i) => { const u = (t * 0.5 + i / steam.length) % 1; s.position.copy(p).add(V(Math.sin(i * 2.3) * 0.08 + Math.sin(t + i) * 0.02 * u, u * 0.35, Math.cos(i * 1.7) * 0.06)); s.scale.setScalar(0.05 + u * 0.15); s.material.opacity = k * (1 - u) * 0.5; }); }

// ======================= BACTERIA MACRO (1 unit = about 10 microns) =======================
const MAC = newScene(0x05060c); MAC.fog = new THREE.FogExp2(0x060410, 0.06);
const macro = (() => { const s = MAC;
  // surface: counter (pale speckled stone) or chicken skin (pink bumps) — vertex colours swap per shot
  const geo = new THREE.PlaneGeometry(60, 60, 200, 200); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; const base = p.array.slice();
  const [hc, hx] = canvas(512, 512); hx.fillStyle = '#808080'; hx.fillRect(0, 0, 512, 512); const q = rngS(4);
  for (let i = 0; i < 3000; i++) { hx.fillStyle = `rgba(${q() < 0.5 ? 255 : 0},${q() < 0.5 ? 255 : 0},${q() < 0.5 ? 255 : 0},0.07)`; hx.beginPath(); hx.arc(q() * 512, q() * 512, 2 + q() * 9, 0, 7); hx.fill(); }
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xd9d4cc, roughness: 0.5, clearcoat: 0.6, clearcoatRoughness: 0.25, normalMap: ctex(normalFrom(hc, 5), [6, 6], false), normalScale: new THREE.Vector2(0.8, 0.8) });
  const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; s.add(m);
  const shape = (skin) => { for (let i = 0; i < p.count; i++) { const x = base[i * 3], z = base[i * 3 + 2];
      p.setY(i, skin ? 0.5 * Math.sin(x * 0.35) * Math.sin(z * 0.3) + 0.25 * Math.sin(x * 1.3 + z) * Math.sin(z * 1.1) + 0.12 * Math.sin(x * 3.1) * Math.sin(z * 2.9) : 0.05 * Math.sin(x * 2) * Math.sin(z * 1.7)); }
    p.needsUpdate = true; geo.computeVertexNormals(); mat.color.set(skin ? 0xeab4a6 : 0xd9d4cc); mat.sheen = skin ? 0.6 : 0; mat.sheenColor = new THREE.Color(1, 0.75, 0.7); };
  const key = new THREE.SpotLight(0xeef4ff, 50, 40, 0.7, 0.6, 1.2); key.position.set(4, 14, 12); key.target.position.set(0, 0, -2); key.castShadow = true; key.shadow.mapSize.set(1536, 1536); s.add(key, key.target);
  const rim = new THREE.DirectionalLight(0x9a7aff, 1.0); rim.position.set(-6, 4, -10); s.add(rim); const hemi = new THREE.HemisphereLight(0xd0d8ff, 0x201830, 0.5); s.add(hemi);
  const heat = new THREE.PointLight(0xff6a20, 0, 20, 1.5); heat.position.set(0, 3, 0); s.add(heat);
  // rod bacteria: capsule bodies + 3 wavy flagella, glowing green-yellow
  const BAC = []; const bm = new THREE.MeshPhysicalMaterial({ color: 0x9be37a, emissive: 0x2f7a10, roughness: 0.3, clearcoat: 1, transparent: true, opacity: 0.95 });
  const fm = new THREE.MeshBasicMaterial({ color: 0xb8ff8a, transparent: true, opacity: 0.6 });
  for (let i = 0; i < 70; i++) { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.75, 8, 16), bm); b.rotation.z = Math.PI / 2; b.castShadow = true; g.add(b);
    const fl = []; for (let k = 0; k < 3; k++) { const f = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, 0, 0), V(0.3, 0.1, 0), V(0.6, -0.1, 0), V(0.9, 0.05, 0)]), 20, 0.02, 5), fm); f.position.set(0.55, 0, 0); f.rotation.set(k * 2.1, 0.2 * k, 0.3 * (k - 1)); g.add(f); fl.push(f); }
    const a = q() * 6.28, r = Math.sqrt(q()) * 9; g.userData = { x: Math.cos(a) * r, z: Math.sin(a) * r - 1, ry: q() * 6.28, ph: q() * 6.28, sp: 0.2 + q() * 0.3, fl, b }; s.add(g); BAC.push(g); }
  // water sheet (scrolling streaks) for "water doesn't clean it"
  const [wc, wx] = canvas(256, 256); for (let i = 0; i < 160; i++) { wx.fillStyle = `rgba(220,240,255,${0.05 + Math.random() * 0.25})`; wx.fillRect(Math.random() * 256, Math.random() * 256, 1 + Math.random() * 3, 20 + Math.random() * 60); }
  const wt = ctex(wc, [3, 3]); const water = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshPhysicalMaterial({ map: wt, color: 0xcfe8ff, transparent: true, opacity: 0.5, roughness: 0.02, clearcoat: 1, depthWrite: false }));
  water.rotation.x = -Math.PI / 2; water.position.y = 1.1; water.visible = false; s.add(water);
  return { shape, BAC, bm, heat, water, wt, mat }; })();
const surfMac = (x, z, skin) => skin ? 0.5 * Math.sin(x * 0.35) * Math.sin(z * 0.3) + 0.25 * Math.sin(x * 1.3 + z) * Math.sin(z * 1.1) + 0.12 * Math.sin(x * 3.1) * Math.sin(z * 2.9) : 0.05 * Math.sin(x * 2) * Math.sin(z * 1.7);
let macSkin = null;
function bacteria(t, o = {}) {   // o: skin, flow (water push 0..1), die (0..1 heat), n
  if (macSkin !== !!o.skin) { macro.shape(!!o.skin); macSkin = !!o.skin; }
  macro.BAC.forEach((g, i) => { const u = g.userData; g.visible = i < (o.n ?? 70); if (!g.visible) return; const die = clamp((o.die || 0) * 1.6 - (i % 7) * 0.08);
    const x = u.x + Math.cos(u.ry) * Math.sin(t * u.sp + u.ph) * 0.4 + (o.flow || 0) * Math.sin(t * 9 + i) * 0.06, z = u.z + Math.sin(u.ry) * Math.sin(t * u.sp + u.ph) * 0.4;
    g.position.set(x, surfMac(x, z, o.skin) + 0.24, z); g.rotation.set(0, u.ry + Math.sin(t * 2 + u.ph) * 0.15, 0); u.fl.forEach((f, k) => { f.rotation.y = 0.2 * k + Math.sin(t * 14 + k + u.ph) * 0.35; });
    g.scale.setScalar(Math.max(0.001, 1 - die)); u.b.material = die > 0 ? u.b.userData.dm || (u.b.userData.dm = macro.bm.clone()) : macro.bm; if (die > 0) u.b.material.color.setRGB(lerp(0.6, 0.4, die), lerp(0.9, 0.25, die), lerp(0.48, 0.1, die)); });
  macro.water.visible = (o.flow || 0) > 0; macro.wt.offset.y = -t * 1.4; macro.heat.intensity = (o.die || 0) * 60; }
const MCAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.05, 200);

// ======================= shots =======================
function kit(t, k = 0, r = {}) { L.sinkL.visible = true; env(KIT, 0.45 * (1 - k) + 0.05); uvMode(k); MOM.root.visible = true; restChick(); stream.m.visible = false; splash(0, 0); GERM.show(0); glowM.opacity = 0; saladGlow.visible = false;
  towel.visible = false; thermo.g.visible = false; fry.g.visible = false; steamAt(V(), 0, 0); L.ring.material.opacity = 0; ROW.forEach(R => { R.b.visible = false; R.g.visible = false; }); salad.visible = true; chick.visible = true;
  return { scene: KIT, camera: KCAM, r: { exposure: 1.0 + 0.25 * k, bloom: 0.3 + 0.5 * k, ...r } }; }
function water(t, on = 1) { stream.m.visible = on > 0; stream.t.offset.y = -t * 3; }
function mac(t, r = {}) { env(MAC, 0.3); return { scene: MAC, camera: MCAM, r: { exposure: 1.0, bloom: 0.55, ...r } }; }
const FN = [
  // 0 she rinses raw chicken under the tap (warm evening, medium close over the island)
  (t, T) => { const o = kit(t); wash(t); water(t); splash(t, 1, 0); live({ look: [0, -0.6], brow: 0.1, smile: 0.15 }, t, 1);
    const hp = MOM.headPos(); cam(KCAM, V(SINK.x + 0.55, 1.5, 1.7).lerp(V(SINK.x + 0.45, 1.46, 1.45), smooth(t / T.dur)).add(hand(t)), V(SINK.x, 1.12, 0.3), 34, 0.02); o.r.dof = { focus: 1.3, aperture: 0.002, maxblur: 0.01 }; return o; },
  // 1 UV light on: the room snaps to violet, green specks appear
  (t, T) => { const k = t < 0.45 ? 0 : t < 0.55 ? (Math.sin(t * 90) > 0 ? 1 : 0.2) : 1; const o = kit(t, k); wash(t + 1.6); water(t + 1.6); splash(t + 1.6, 1, k); GERM.show(k * 0.9, 0.35 * smooth(range(t, 0.55, 1.2)));
    live({ look: [0, -0.5], brow: 0.3 * k, wide: 0.3 * k }, t, 2); cam(KCAM, V(SINK.x - 0.55, 1.55, 1.55).lerp(V(SINK.x - 0.45, 1.5, 1.35), smooth(t / T.dur)).add(hand(t)), V(SINK.x, 1.0, 0.45), 36, -0.03); return o; },
  // 2 every splash carries bacteria: low macro of the sink rim, glowing drops flying at the lens (slow motion)
  (t, T) => { const o = kit(t, 1); wash(t * 0.3 + 2.5); water(t * 0.3); splash(t, 1, 1, 0.25); GERM.show(0.9, 0.5);
    cam(KCAM, V(SINK.x + 0.18, TOP + 0.08, SINK.z + 0.42).lerp(V(SINK.x + 0.14, TOP + 0.1, SINK.z + 0.34), smooth(t / T.dur)).add(hand(t, 0.4)), V(SINK.x, TOP + 0.1, SINK.z - 0.06), 38, 0.04); o.r.dof = { focus: 0.45, aperture: 0.004, maxblur: 0.012 }; o.r.bloom = 1.0; return o; },
  // 3 up to three feet: top-down crane, the green ring of specks spreads out to ~1 m
  (t, T) => { const o = kit(t, 1); wash(t + 3); water(t); splash(t, 1, 1); const k = smooth(range(t, 0.1, T.dur - 0.5)); GERM.show(0.95, 0.35 + 0.65 * k);
    cam(KCAM, V(SINK.x + 0.05, 3.0 + k * 0.5, SINK.z + 0.55), V(SINK.x, TOP, SINK.z + 0.05), 50, 0.0); return o; },
  // 4 onto the counter, the sponge... her salad (in-shot cuts: sponge macro -> salad macro)
  (t, T) => { const o = kit(t, 1); wash(t + 4); GERM.show(0.95, 1.0); const a = T.dur / 3; glowM.opacity = 0.55 + 0.25 * Math.sin(t * 6); saladGlow.visible = true;
    if (t < a) cam(KCAM, V(SINK.x - 0.05, TOP + 0.35, SINK.z + 0.6).add(hand(t)), V(SINK.x - 0.2, TOP, SINK.z + 0.1), 40, 0.05);
    else if (t < 2 * a) cam(KCAM, sponge.position.clone().add(V(0.2, 0.22, 0.34)).add(hand(t, 0.5)), sponge.position.clone(), 34, -0.05);
    else cam(KCAM, salad.position.clone().add(V(-0.1, 0.24, 0.26)).lerp(salad.position.clone().add(V(-0.08, 0.2, 0.2)), smooth((t - 2 * a) / a)).add(hand(t, 0.5)), salad.position.clone().add(V(0, 0.08, 0)), 34, 0.03);
    o.r.dof = t >= a ? { focus: 0.3, aperture: 0.005, maxblur: 0.012 } : null; o.r.bloom = 0.9; return o; },
  // 5 USDA: 60% left germs in the sink — down into the glowing sink, she recoils (shock)
  (t, T) => { const o = kit(t, 1); const h = T.dur * 0.5; GERM.show(0.95, 1.0); glowM.opacity = 0.6;
    if (t < h) { wash(t); cam(KCAM, V(SINK.x, TOP + 0.55, SINK.z + 0.45).lerp(V(SINK.x, TOP + 0.4, SINK.z + 0.3), smooth(t / h)), V(SINK.x, TOP - 0.18, SINK.z - 0.02), 40, 0.02); return o; }
    mom(t - h, 'shock', 0.2, 1.0); chick.visible = false; live({ wide: 1, brow: 0.9, jaw: 0.35, worry: 0.6, look: [0, -0.4] }, t, 3); const hp = MOM.headPos();
    cam(KCAM, hp.clone().add(V(0.08, -0.12, 0.85)).add(hand(t)), hp.clone().add(V(0, -0.12, 0)), 32, 0.03); o.r.dof = { focus: 0.85, aperture: 0.003, maxblur: 0.01 }; return o; },
  // 6 one salad in four: four bowls in a row (warm light), then UV: one glows
  (t, T) => { const k = t < 0.8 ? 0 : 1; const o = kit(t, k); salad.visible = false; MOM.root.visible = false; chick.visible = false; ROW.forEach((R, i) => { R.b.visible = true; R.g.visible = i === 2 && k > 0; });
    glowM.opacity = 0.7 + 0.2 * Math.sin(t * 8); cam(KCAM, V(0.0, TOP + 0.5, 1.75).lerp(V(0.1, TOP + 0.42, 1.55), smooth(t / T.dur)).add(hand(t)), V(t < 0.8 ? 0.0 : 0.12, TOP + 0.04, 0.75), 34, 0); o.r.dof = { focus: 0.7, aperture: 0.002, maxblur: 0.01 }; L.sinkL.visible = false; /* sink light on the bowls gave NaN (black) frames at DPR 1.5 */ return o; },
  // 7 they live on a counter for 32 hours: bacteria macro on the stone, slow glide
  (t, T) => { const o = mac(t); bacteria(t); cam(MCAM, V(-2, 4.5, 8).lerp(V(0.5, 3.0, 6), smooth(t / T.dur)), V(0, 0.2, -1), 40, 0.03); return o; },
  // 8 the water didn't even clean the chicken: chicken skin macro, water streaming over, bacteria hold on
  (t, T) => { const o = mac(t); bacteria(t, { skin: true, flow: 1 }); cam(MCAM, V(3, 3.6, 7).lerp(V(2, 3.0, 5.5), smooth(t / T.dur)).add(V(Math.sin(t * 30) * 0.02, 0, 0)), V(0, 0.4, -1), 40, -0.04); return o; },
  // 9 only heat kills them: hob glows, pan sizzles (wide) -> macro: bacteria shrivel in orange heat
  (t, T) => { const h = T.dur * 0.45; if (t < h) { const o = kit(t, 0); MOM.root.visible = false; fry.g.visible = true; L.ring.material.opacity = 0.8; fry.m.color.setRGB(0.95, 0.68, 0.38); steamAt(fry.g.position.clone().add(V(0, 0.05, 0)), t, 1);
      cam(KCAM, fry.g.position.clone().add(V(-0.2, 0.32, 0.5)).add(hand(t, 0.5)), fry.g.position.clone().add(V(0, 0.02, 0)), 34, 0.04); o.r.dof = { focus: 0.6, aperture: 0.003, maxblur: 0.01 }; o.r.bloom = 0.5; return o; }
    const o = mac(t); bacteria(t, { skin: true, die: smooth(range(t, h, T.dur - h - 0.1)) }); cam(MCAM, V(1, 4, 7.5), V(0, 0.3, -1), 40, 0.02); o.r.bloom = 0.8; return o; },
  // 10 cook until the inside hits 74 C: probe in the pan, display counts up, turns green
  (t, T) => { const o = kit(t, 0); MOM.root.visible = false; fry.g.visible = true; L.ring.material.opacity = 0.8; fry.m.color.setRGB(0.9, 0.6, 0.3); steamAt(fry.g.position.clone().add(V(0, 0.05, 0)), t, 1);
    thermo.g.visible = true; thermo.g.position.copy(fry.g.position).add(V(-0.04, 0.12, 0.01)); thermo.g.rotation.set(0.3, 0.3, -0.2); thermo.set(lerp(38, 74, smooth(range(t, 0.2, T.dur - 0.9))));
    cam(KCAM, thermo.g.position.clone().add(V(-0.08, 0.14, 0.52)).lerp(thermo.g.position.clone().add(V(-0.06, 0.12, 0.42)), smooth(t / T.dur)).add(hand(t, 0.4)), thermo.g.position.clone().add(V(0, 0.04, 0)), 34, 0.03); o.r.dof = { focus: 0.45, aperture: 0.003, maxblur: 0.01 }; return o; },
  // 11 skip the rinse, pat it dry, wash your hands: she pats the chicken with a paper towel
  (t, T) => { const o = kit(t, 0); mom(t, 'pat', 0.6, 0.9, { x: 0.32 }); towel.visible = true; chick.visible = false; live({ smile: 0.3, brow: 0.2, look: [0, -0.5] }, t, 4);
    const hp = MOM.headPos(); cam(KCAM, V(0.55, 1.45, 1.6).lerp(V(0.5, 1.42, 1.35), smooth(t / T.dur)).add(hand(t)), V(0.32, 1.15, 0.3), 34, -0.03); o.r.dof = { focus: 1.3, aperture: 0.002, maxblur: 0.01 }; return o; },
  // 12 the question to camera
  (t, T) => { const o = kit(t, 0); mom(t, 'ask', 0.3, 0.9); chick.visible = false; live({ smile: 0.5, brow: 0.5, look: [0, 0] }, t, 5);
    const hp = MOM.headPos(); cam(KCAM, V(SINK.x + 0.6, 1.5, 1.45).lerp(V(SINK.x + 0.52, 1.52, 1.18), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.22, 0)), 34); o.r.dof = { focus: 1.2, aperture: 0.002, maxblur: 0.01 }; return o; },
];
const INCUTS = { 4: [D(4) / 3, 2 * D(4) / 3], 5: [D(5) * 0.5], 6: [0.8], 9: [D(9) * 0.45] };
// growth rules (16 Dec): no shot over 2.5 s -> long beats get punch-in angle cuts every ~1.3 s (fov x0.76 on odd segments)
const PUNCH = BEATS.map(([a, b], i) => { const d = b - a, own = INCUTS[i] || []; if (d <= 2.5 || own.length) return []; const n = Math.ceil(d / 1.4) - 1; return Array.from({ length: n }, (_, k) => d * (k + 1) / (n + 1)); });
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [...(INCUTS[i] || []), ...PUNCH[i]], build: () => {
  const T = { dur: b - a }; let cur = null;
  return { get scene() { return cur.scene; }, get camera() { return cur.camera; }, update(lt) { cur = FN[i](lt, T);
    const seg = PUNCH[i].filter(c => lt >= c).length; if (seg % 2 === 1 && cur.camera.isPerspectiveCamera) { cur.camera.fov *= 0.76; cur.camera.updateProjectionMatrix(); }
    return cur.r; } }; } }));
window.__dbg = { MOM, KCAM, MCAM, THREE, CL, KIT };
