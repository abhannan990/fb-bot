// "Why Pasta Water Boils Over" — AH CRICKET cooking Short #10 (rule 0: ~30 s complete arc + loop line).
// EVENING kitchen (white tiles, navy cabinets) + real MakeHuman mom (Kimodo pm_* moves); pot on an induction plate, instanced foam, wooden spoon; BUBBLE macro (iridescent films, starch net, popping).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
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
  [-0.3, 2.2, 'WHY IT BOILS OVER?', 52],
  [B(1) + 0.2, B(2) - 0.05, 'PLAIN WATER: POP!', 54],
  [B(2) + 0.2, B(3) - 0.05, 'STARCH', 96],
  [B(3) + 0.2, B(4) - 0.05, 'STARCH SKIN', 70],
  [B(4) + 0.2, B(5) - 0.05, 'NO POP = FOAM', 62],
  [B(6) + 0.2, B(7) - 0.05, 'WOODEN SPOON', 66],
  [B(7) + 0.2, B(8) - 0.05, 'BUBBLES BURST', 60],
  [B(8) + 0.2, B(9) - 0.05, 'HEAT DOWN', 76],
];

// ---- Kimodo clips for this reel (fallbacks keep the engine running until they land) ----
const WANT = { wash: 'kimodo/fb_coldhands', stir: 'kimodo/pm_stir', back: 'kimodo/pm_back', lay: 'kimodo/pm_lay' };
const FALL = { wash: 'kimodo/fb_coldhands', stir: 'kimodo/explain', back: 'kimodo/ch_shock', lay: 'kimodo/explain' };
const CL = {};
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
const KIT = newScene(0xbfe0f5);
const TOP = 0.92, BACKZ = -1.25;
const SINK = V(-0.12, TOP, 0.62);
const L = {};   // lights (normal + uv)
{ const s = KIT;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), pbr('laminate_floor_02', 3, { roughness: 0.55, color: 0x9a8a7a })); fl.rotation.x = -Math.PI / 2; fl.position.z = 0.5; fl.receiveShadow = true; s.add(fl);
  // teal glazed vertical tiles (stacked), with a real normal map
  const [tc, tx] = canvas(512, 512), [hc, hx] = canvas(512, 512); tx.fillStyle = '#e8efe9'; tx.fillRect(0, 0, 512, 512); hx.fillStyle = '#000'; hx.fillRect(0, 0, 512, 512);
  const r = rngS(5);
  for (let row = 0; row < 2; row++) for (let col = 0; col < 8; col++) { const x = col * 64, y = row * 256, v = r();
    tx.fillStyle = `rgb(${232 + v * 14},${236 + v * 12},${240 + v * 10})`; tx.beginPath(); tx.roundRect(x + 3, y + 3, 58, 250, 6); tx.fill();
    const g = hx.createLinearGradient(x, 0, x + 64, 0); g.addColorStop(0, '#777'); g.addColorStop(0.15, '#fff'); g.addColorStop(0.85, '#fff'); g.addColorStop(1, '#777'); hx.fillStyle = g; hx.beginPath(); hx.roundRect(x + 3, y + 3, 58, 250, 8); hx.fill(); }
  const tileM = new THREE.MeshPhysicalMaterial({ map: ctex(tc, [6, 1.4]), normalMap: ctex(normalFrom(hc, 3), [6, 1.4], false), roughness: 0.15, clearcoat: 0.8, clearcoatRoughness: 0.1 });
  const paintM = std(0xf4efe4, { roughness: 0.92 });
  const wall = (w, h, x, y, m) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, BACKZ); o.receiveShadow = true; s.add(o); return o; };
  const WY0 = 1.05, WY1 = 2.15;
  wall(1.55, 0.68, -2.225, 1.26, tileM); wall(2.85, 0.68, 1.075, 1.26, tileM); wall(1.1, 0.13, -0.9, 0.985, tileM);
  wall(6, 0.95, 0, 0.475, paintM); wall(1.55, 1.1, -2.225, 2.15, paintM); wall(2.85, 1.1, 1.075, 2.15, paintM); wall(1.1, 0.55, -0.9, 2.425, paintM);
  { // dusk outside: deep blue sky, house silhouettes, a few warm windows
    const [c, x] = canvas(1024, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#6a5acd'); g.addColorStop(0.55, '#ff9a6a'); g.addColorStop(0.68, '#ffd9a0'); g.addColorStop(1, '#4a6a4a'); x.fillStyle = g; x.fillRect(0, 0, 1024, 1024);
    const q = rngS(9); for (let i = 0; i < 9; i++) { const bx = i * 120 + q() * 40, bw = 90 + q() * 60, bh = 220 + q() * 180; x.fillStyle = '#6fa864'; x.beginPath(); x.moveTo(bx, 1024 - bh); x.lineTo(bx + bw / 2, 1024 - bh - 60); x.lineTo(bx + bw, 1024 - bh); x.lineTo(bx + bw, 1024); x.lineTo(bx, 1024); x.fill();
      if (q() < 0) { x.fillStyle = '#ffc56a'; x.globalAlpha = 0.85; x.fillRect(bx + 20, 1024 - bh + 40, 22, 30); x.globalAlpha = 1; } }
    x.filter = 'blur(3px)'; x.drawImage(c, 0, 0); x.filter = 'none';
    const out = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false })); out.position.set(-0.9, 1.6, BACKZ - 1.2); s.add(out); L.out = out; }
  const frM = std(0x1d2430, { roughness: 0.35 });
  for (const [w, h, x, y] of [[1.16, 0.06, -0.9, WY0], [1.16, 0.06, -0.9, WY1], [0.06, 1.16, -1.45, 1.6], [0.06, 1.16, -0.35, 1.6], [0.035, 1.1, -0.9, 1.6]]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), frM); m.position.set(x, y, BACKZ); m.castShadow = true; s.add(m); }
  const cabM = new THREE.MeshPhysicalMaterial({ color: 0x24385a, roughness: 0.45, clearcoat: 0.35 }), brass = std(0xc9a24f, { metalness: 1, roughness: 0.28 });
  const oak = pbr('oak_veneer_01', 1.5, { roughness: 0.42, color: 0xb08860 });
  for (let i = 0; i < 7; i++) { const x = -2.6 + i * 0.62 + 0.31; const d = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.78, 0.04, 2, 0.008), cabM); d.position.set(x, 0.47, BACKZ + 0.6); s.add(sh(d));
    const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, 0.12, 4, 8), brass); hd.rotation.z = Math.PI / 2; hd.position.set(x, 0.8, BACKZ + 0.63); s.add(hd); }
  const top = new THREE.Mesh(new RoundedBoxGeometry(4.42, 0.045, 0.66, 2, 0.01), oak); top.position.set(-0.39, TOP - 0.022, BACKZ + 0.33); s.add(sh(top));
  // under-shelf LED strip + upper shelf with jars + a plant (warm practicals)
  const shelf = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.04, 0.24, 2, 0.008), oak); shelf.position.set(0.75, 1.72, BACKZ + 0.12); s.add(sh(shelf));
  const led = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.008, 0.02), new THREE.MeshBasicMaterial({ color: 0xffd9a0 })); led.position.set(0.75, 1.695, BACKZ + 0.2); s.add(led); L.ledM = led.material;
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
  const key = new THREE.SpotLight(0xfff4e2, 7, 8, 0.6, 0.8, 1.4); key.position.set(1.1, 2.2, 2.4); key.target.position.set(-0.1, 1.4, 0); s.add(key, key.target);
  const fill = new THREE.DirectionalLight(0xfff0d8, 1.6); fill.position.set(-2, 1.6, 2.5); s.add(fill);
  const hemi = new THREE.HemisphereLight(0xcfe6ff, 0x8a7a60, 0.9); s.add(hemi);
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
  L.key.intensity = 7 * (1 - k); L.fill.intensity = 1.6 * (1 - k) + 0.1 * k; L.hemi.intensity = 0.9 * (1 - k);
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
function cam(C, pos, look, fov = 34, roll = 0) { if (C === MCAM) pos = look.clone().add(pos.clone().sub(look).multiplyScalar(MS)); C.fov = fov; C.position.copy(pos); C.up.set(Math.sin(roll), Math.cos(roll), 0); C.lookAt(look); C.updateProjectionMatrix(); }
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
let MS = 1.6; const MCAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.05, 200);

// ======================= POPCORN PROPS =======================
const POT = V(0.32, TOP, 0.6);
function popGeo(seed = 1, r = 1) {   // one popped kernel: cluster of lumpy foam lobes
  const q = rngS(seed * 13 + 5); const geos = []; const n = 11 + Math.floor(q() * 5);
  for (let i = 0; i < n; i++) { const g = new THREE.IcosahedronGeometry(r * (0.3 + q() * 0.22), 3); const p = g.attributes.position; const ph = q() * 9;
    for (let k = 0; k < p.count; k++) { const v = V(p.getX(k), p.getY(k), p.getZ(k)); const f = 1 + 0.18 * Math.sin(v.x * 9 / r + ph) * Math.sin(v.y * 8 / r + ph) * Math.sin(v.z * 7 / r); v.multiplyScalar(f); p.setXYZ(k, v.x, v.y, v.z); }
    const a = q() * 6.28, b = (q() - 0.5) * 2.4; const d = 0.45 + q() * 0.35; g.translate(Math.cos(a) * Math.cos(b) * r * d, Math.sin(b) * r * d * 0.85, Math.sin(a) * Math.cos(b) * r * d); geos.push(g); }
  let tot = 0; geos.forEach(g => tot += g.attributes.position.count); const pos = new Float32Array(tot * 3); let o = 0; const idx = [];
  geos.forEach(g => { const g2 = g.toNonIndexed(); pos.set(g2.attributes.position.array, o * 3); o += g2.attributes.position.count; });
  const out = new THREE.BufferGeometry(); out.setAttribute('position', new THREE.BufferAttribute(pos.slice(0, o * 3), 3)); const mg = mergeVertices(out, 1e-5 * r); mg.computeVertexNormals(); return mg; }
const foamM = new THREE.MeshStandardMaterial({ color: 0xe9d6b0, roughness: 0.9 }); const foamK = new THREE.MeshStandardMaterial({ color: 0xc9b48c, roughness: 0.95 });
const hullM = new THREE.MeshPhysicalMaterial({ color: 0xe8a020, roughness: 0.3, clearcoat: 0.6, clearcoatRoughness: 0.2 }); const hullM2 = hullM.clone();
const KPOP = [0, 1, 2, 3].map(i => popGeo(i + 1, 0.022));
// pot on an induction plate on the island + popcorn heaps (instanced)
const potG = (() => { const g = new THREE.Group(); const st = std(0xc9ced4, { metalness: 1, roughness: 0.25, side: THREE.DoubleSide });
  const plateI = new THREE.Mesh(new RoundedBoxGeometry(0.32, 0.03, 0.32, 3, 0.01), new THREE.MeshPhysicalMaterial({ color: 0x0d0d10, roughness: 0.1, clearcoat: 1 })); plateI.position.y = 0.015; g.add(plateI);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.11, 0.13, 40, 1, true), st); body.position.y = 0.03 + 0.065; g.add(body);
  const bot = new THREE.Mesh(new THREE.CircleGeometry(0.11, 40), std(0x8a8f95, { metalness: 1, roughness: 0.4 })); bot.rotation.x = -Math.PI / 2; bot.position.y = 0.032; g.add(bot);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.2, 10), std(0x111111)); hd.rotation.z = Math.PI / 2; hd.position.set(-0.22, 0.1, 0); g.add(hd);
  g.position.copy(POT); KIT.add(sh(g)); return g; })();
const HEAP = (() => { const N = 160, q = rngS(77); const ims = KPOP.map(geo => { const m = new THREE.InstancedMesh(geo, foamK, N / 4); m.castShadow = true; m.frustumCulled = false; KIT.add(m); return m; });
  const P = []; for (let i = 0; i < N; i++) { const a = q() * 6.28, r = Math.sqrt(q()); P.push({ a, r, h: q(), ry: q() * 6, rx: q() * 6, sp: (q() - 0.5) * 2 }); }
  const M = new THREE.Matrix4();
  return { set(base, fill, over = 0, t = 0) {   // fill 0..1 of a bowl/pot of radius ~0.1; over = spill out
      P.forEach((p, i) => { const im = ims[i % 4], k = Math.floor(i / 4); const on = p.h < fill; const sp = over * clamp(p.h - 0.6) * 2.5;
        const yy = 0.02 + p.h * 0.12 * fill, rw = this.bowl ? Math.max(0.01, 0.03 + 0.1 * Math.sin(Math.min(1, yy / 0.08) * Math.PI / 2) - 0.022) : 0.095; const pos = base.clone().add(V(Math.cos(p.a) * (p.r * rw + sp * 0.15), yy + sp * 0.05 * Math.sin(t * 3 + i), Math.sin(p.a) * (p.r * rw + sp * 0.15)));
        if (sp > 0.05) pos.y = Math.max(TOP + 0.02, base.y + 0.14 - sp * 0.1);
        M.compose(pos, new THREE.Quaternion().setFromEuler(new THREE.Euler(p.rx, p.ry + t * p.sp * 0.3, 0)), V(1, 1, 1).multiplyScalar(on ? 1 : 0.0001)); im.setMatrixAt(k, M); });
      ims.forEach(m => { m.instanceMatrix.needsUpdate = true; m.visible = fill > 0; }); } }; })();
const RAW = (() => { const geo = makeKernelMesh().geometry.clone(); geo.scale(0.0015, 0.0015, 0.0015); const N = 260, q = rngS(91); const im = new THREE.InstancedMesh(geo, hullM2, N); im.frustumCulled = false; KIT.add(im); const M = new THREE.Matrix4();
  const P = []; for (let i = 0; i < N; i++) P.push({ a: q() * 6.28, r: Math.sqrt(q()) * 0.095, rx: q() * 6, ry: q() * 6, rz: q() * 6 });
  return { set(base, n, t = 0, shake = 0) { P.forEach((p, i) => { const on = i < n; M.compose(base.clone().add(V(Math.cos(p.a + shake * Math.sin(t * 9 + i) * 0.1) * p.r, 0.005 + Math.abs(Math.sin(t * 13 + i * 1.7)) * 0.012 * shake, Math.sin(p.a) * p.r)), new THREE.Quaternion().setFromEuler(new THREE.Euler(p.rx, p.ry, p.rz)), V(1, 1, 1).multiplyScalar(on ? 1 : 1e-4)); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; im.visible = n > 0; } }; })();
const piece = new THREE.Mesh(popGeo(21, 0.011), foamK); piece.visible = false; KIT.add(piece);
const bowlP = bowl(-0.35, 0.62); bowlP.children.slice(1).forEach(c => c.visible = false); KIT.add(bowlP);
salad.visible = false;
function makeKernelMesh(mat = hullM2) {   // teardrop kernel ~6 mm, pointed white tip (pericarp/tip cap), lying on its side
  const pts = []; for (let i = 0; i <= 30; i++) { const u = i / 30; const r = Math.sin(Math.PI * Math.pow(u, 0.8)) * (2.6 - u * 1.1) + 0.02; pts.push(new THREE.Vector2(r, u * 6.2 - 3.1)); }
  const g = new THREE.LatheGeometry(pts, 48); g.scale(1, 1, 0.68); const m = new THREE.Mesh(g, mat); m.castShadow = true;
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 12), std(0xf4e6c0, { roughness: 0.6 })); tip.position.y = 2.9; tip.scale.set(1, 0.8, 0.68); m.add(tip); return m; }
// ======================= KITCHEN DRINK PROPS (glass of cola + bottle) =======================
const GL = V(0.45, TOP, 0.5);   // glass on the island, in front of the teen
const glassKM = new THREE.MeshPhysicalMaterial({ color: 0xeaf6ff, roughness: 0.04, transparent: true, opacity: 0.28, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false });
const colaM = new THREE.MeshPhysicalMaterial({ color: 0x5a2208, roughness: 0.1, clearcoat: 1, transparent: true, opacity: 0.88 });
const kGlass = (() => { const g = new THREE.Group();
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.036, 0.13, 40, 1, true), glassKM); w.position.y = 0.065; g.add(w);
  const bot = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.012, 40), glassKM); bot.position.y = 0.006; g.add(bot);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(0.039, 0.035, 0.09, 40), colaM); liq.position.y = 0.057; g.add(liq);
  const cubes = []; for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.03, 0.03, 3, 0.005), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, roughness: 0.05, transparent: true, opacity: 0.7, clearcoat: 1 }));
    c.position.set([-0.012, 0.014, 0.0][i], 0.095 + i * 0.006, [0.008, 0.004, -0.014][i]); c.rotation.set(i, i * 0.7, 0.3); g.add(c); cubes.push(c); }
  g.position.copy(GL); KIT.add(sh(g)); return { g, liq, cubes }; })();
const bottle = (() => { const g = new THREE.Group(); const pts = [];
  for (const [r, y] of [[0.0, 0], [0.033, 0], [0.034, 0.01], [0.034, 0.15], [0.03, 0.18], [0.013, 0.22], [0.012, 0.26], [0.014, 0.265], [0.0, 0.265]]) pts.push(new THREE.Vector2(r, y));
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), new THREE.MeshPhysicalMaterial({ color: 0x3a1a08, roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.92 })); g.add(b);
  const lab = new THREE.Mesh(new THREE.CylinderGeometry(0.0345, 0.0345, 0.06, 32, 1, true), std(0xd8261a, { roughness: 0.5 })); lab.position.y = 0.09; g.add(lab);
  g.visible = false; KIT.add(sh(g)); return g; })();
const pourS = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.005, 1, 10), colaM); pourS.visible = false; KIT.add(pourS);
function kit2(t, r = {}) { const o = kit(t, 0, r); potG.visible = false; HEAP.set(POT, 0); RAW.set(POT, 0); bowlP.visible = false; piece.visible = false; salad.visible = false; chick.visible = false; chick2.visible = false; plate.visible = false; sponge.visible = false;
  kGlass.g.visible = true; bottle.visible = false; pourS.visible = false; return o; }

// ======================= BREAD PROPS (kitchen, metres) =======================
function crumbCanvas(seed = 5, stale = false) {   // cut face of white bread: cream crumb with soft air holes
  const [c, x] = canvas(512, 512), [hc, hx] = canvas(512, 512); const q = rngS(seed);
  x.fillStyle = stale ? '#e9dcc0' : '#f3e4c2'; x.fillRect(0, 0, 512, 512); hx.fillStyle = '#c0c0c0'; hx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 1400; i++) { const px = q() * 512, py = q() * 512, r = 1.5 + Math.pow(q(), 3) * 11, e = 0.5 + q() * 0.6, a = q() * 3;
    x.fillStyle = `rgba(${170 + q() * 30},${140 + q() * 25},${95 + q() * 20},0.55)`; x.beginPath(); x.ellipse(px, py, r, r * e, a, 0, 7); x.fill();
    x.fillStyle = 'rgba(255,248,230,0.5)'; x.beginPath(); x.ellipse(px - r * 0.3, py - r * 0.3, r * 0.5, r * e * 0.4, a, 0, 7); x.fill();
    hx.fillStyle = '#303030'; hx.beginPath(); hx.ellipse(px, py, r, r * e, a, 0, 7); hx.fill(); }
  return [c, hc]; }
const [crC, crH] = crumbCanvas(5);
const crumbM = new THREE.MeshStandardMaterial({ color: 0xd9c6a2, map: ctex(crC), normalMap: ctex(normalFrom(crH, 3), [1, 1], false), roughness: 0.95 });
const crustCanvas = (() => { const [c, x] = canvas(256, 256); const q = rngS(8); const g = x.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#9a5418'); g.addColorStop(1, '#c47e34'); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 500; i++) { x.fillStyle = `rgba(${90 + q() * 80},${45 + q() * 40},${10 + q() * 20},0.25)`; x.beginPath(); x.arc(q() * 256, q() * 256, 1 + q() * 6, 0, 7); x.fill(); } return c; })();
const crustM = new THREE.MeshStandardMaterial({ map: ctex(crustCanvas, [2, 2]), roughness: 0.7 });
function sliceShape(w = 0.11, h = 0.075, dome = 0.05) { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h);
  s.bezierCurveTo(w / 2 + 0.012, h + dome, -w / 2 - 0.012, h + dome, -w / 2, h); s.lineTo(-w / 2, 0); return s; }
function makeSlice(th = 0.012, faceM = crumbM) { const g = new THREE.ExtrudeGeometry(sliceShape(), { depth: th, bevelEnabled: true, bevelThickness: 0.002, bevelSize: 0.004, bevelSegments: 3, curveSegments: 24 });
  g.translate(0, -0.06, -th / 2); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 0.13 + 0.5, uv.getY(i) / 0.13 + 0.05);
  const m = new THREE.Mesh(g, [faceM, crustM]); return sh(m); }
const slice = makeSlice(); KIT.add(slice); slice.visible = false;
const toastSlice = makeSlice(); KIT.add(toastSlice); toastSlice.visible = false;
function makeLoaf(n = 8) {   // sliced sandwich loaf: n slices pressed together + end heel; cut face shows at +x
  const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.ExtrudeGeometry(sliceShape(0.115, 0.08, 0.055), { depth: 0.22, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.008, bevelSegments: 4, curveSegments: 24 }), [crumbM, crustM]);
  body.geometry.translate(0, 0, -0.11); const uv = body.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 0.13 + 0.5, uv.getY(i) / 0.13 + 0.05);
  body.rotation.y = Math.PI / 2; g.add(body); return sh(g); }
const loaf = makeLoaf(); KIT.add(loaf); loaf.visible = false;
const loafF = makeLoaf(); KIT.add(loafF); loafF.visible = false;   // in the fridge / freezer
// crumbs that fly off when she knocks the slice
const CRUMB = (() => { const N = 40, q = rngS(17); const im = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.005, 0), new THREE.MeshStandardMaterial({ color: 0xe8cf9a, roughness: 0.9 }), N); im.frustumCulled = false; KIT.add(im);
  const P = []; for (let i = 0; i < N; i++) P.push({ v: V((q() - 0.3) * 0.5, 0.3 + q() * 0.6, 0.2 + q() * 0.5), s: 0.6 + q() * 0.9, k: i % 4 }); const M = new THREE.Matrix4();
  return { set(origin, times, t) { P.forEach((p, i) => { const t0 = times[p.k] ?? -9; const a = t - t0; const on = a >= 0 && a < 0.9 && t0 > -9; const pos = origin.clone().addScaledVector(p.v, Math.max(0, a)).add(V(0, -2.4 * a * a, 0));
      M.compose(pos, new THREE.Quaternion().setFromEuler(new THREE.Euler(a * 9 + i, a * 7, 0)), V(1, 1, 1).multiplyScalar(on ? p.s : 1e-4)); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; } }; })();
// fridge with a bottom freezer drawer, right of the counter run
const FR = V(2.2, 0, -0.9), FW = 0.76, FH = 1.86, FD = 0.66;
const fridge = (() => { const g = new THREE.Group(); const wh = new THREE.MeshPhysicalMaterial({ color: 0xeef0ee, roughness: 0.25, clearcoat: 0.6 }); const inM = std(0xf7f8fa, { roughness: 0.5 });
  const box = (w, h, d, x, y, z, m) => { const o = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, 0.006), m); o.position.set(x, y, z); g.add(sh(o)); return o; };
  box(FW, FH, 0.03, 0, FH / 2, -FD / 2, wh); box(0.03, FH, FD, -FW / 2, FH / 2, 0, wh); box(0.03, FH, FD, FW / 2, FH / 2, 0, wh); box(FW, 0.04, FD, 0, FH - 0.02, 0, wh); box(FW, 0.06, FD, 0, 0.03, 0, wh);
  box(FW - 0.06, 0.04, FD - 0.04, 0, 0.6, 0, wh);   // divider fridge | freezer
  const liner = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.07, FH - 0.7, FD - 0.06), new THREE.MeshStandardMaterial({ color: 0xbccbd9, roughness: 0.4, side: THREE.BackSide })); liner.position.set(0, 0.62 + (FH - 0.7) / 2, 0.0); g.add(liner);
  const shelfM = new THREE.MeshPhysicalMaterial({ color: 0xdff2ff, roughness: 0.05, transparent: true, opacity: 0.45, clearcoat: 1 });
  for (const y of [0.95, 1.27, 1.56]) { const s = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.08, 0.008, FD - 0.1), shelfM); s.position.set(0, y, -0.02); g.add(s);
    const lip = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.08, 0.016, 0.01), std(0x7f93a8)); lip.position.set(0, y, FD / 2 - 0.07); g.add(lip); }
  // contents: milk, jam jars, eggs, lemons
  const milk = box(0.08, 0.2, 0.08, -0.22, 1.37, -0.08, std(0xffffff, { roughness: 0.6 })); const mlab = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.07), std(0x2f6fd0)); mlab.position.set(-0.22, 1.37, -0.039); g.add(mlab);
  for (const [x, c] of [[0.05, 0xb3202a], [0.16, 0xe0a020]]) { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.08, 20), new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.15, clearcoat: 1 })); j.position.set(x, 1.31, -0.05); g.add(j);
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.037, 0.037, 0.015, 20), std(0xd9b23a, { metalness: 0.8, roughness: 0.3 })); lid.position.set(x, 1.357, -0.05); g.add(lid); }
  for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.028, 16, 12), std(0xf2d22a, { roughness: 0.5 })); l.scale.set(1.25, 1, 1); l.position.set(-0.2 + i * 0.06, 1.6, 0.0); g.add(l); }
  const led = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.12, 0.012, 0.03), new THREE.MeshBasicMaterial({ color: 0xeaf6ff })); led.position.set(0, FH - 0.06, 0.1); g.add(led);
  const pl = new THREE.PointLight(0xdcefff, 0, 1.6, 1.4); pl.position.set(0, 1.5, 0.18); g.add(pl);
  // door (hinged on the right edge), handle, magnets
  const hinge = new THREE.Group(); hinge.position.set(FW / 2, 0.62, FD / 2 + 0.005); g.add(hinge);
  const door = new THREE.Mesh(new RoundedBoxGeometry(FW, FH - 0.64, 0.06, 3, 0.012), wh); door.position.set(-FW / 2, (FH - 0.64) / 2, 0.03); hinge.add(sh(door));
  const dIn = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.08, FH - 0.74, 0.01), std(0xe9eef2)); dIn.position.set(-FW / 2, (FH - 0.64) / 2, -0.002); hinge.add(dIn);
  for (const y of [0.25, 0.6, 0.9]) { const bin = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.12, 0.07, 0.06), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, transparent: true, opacity: 0.5, roughness: 0.1 })); bin.position.set(-FW / 2, y, -0.035); hinge.add(bin); }
  const hM = std(0xbfc6cc, { metalness: 0.9, roughness: 0.25 }); const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.36, 4, 10), hM); hd.position.set(-FW + 0.06, 0.55, 0.085); hinge.add(hd);
  for (const [x, y, c] of [[-0.25, 0.95, 0xe2402a], [-0.45, 1.0, 0x2a8ae2], [-0.35, 0.8, 0x3ab04a]]) { const mg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.012, 20), std(c, { roughness: 0.4 })); mg.rotation.x = Math.PI / 2; mg.position.set(x, y, 0.066); hinge.add(mg); }
  // freezer drawer (slides out along +z): front + frosty bin
  const drawer = new THREE.Group(); drawer.position.set(0, 0, FD / 2); g.add(drawer);
  const df = new THREE.Mesh(new RoundedBoxGeometry(FW, 0.54, 0.06, 3, 0.012), wh); df.position.set(0, 0.32, 0.03); drawer.add(sh(df));
  const dh = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.4, 4, 10), hM); dh.rotation.z = Math.PI / 2; dh.position.set(0, 0.52, 0.085); drawer.add(dh);
  const frostM = std(0xa9c8e4, { roughness: 0.9 }); const binB = new THREE.Mesh(new THREE.BoxGeometry(FW - 0.1, 0.02, FD - 0.1), frostM); binB.position.set(0, 0.12, -(FD - 0.1) / 2); drawer.add(binB);
  for (const [w, d, x, z] of [[FW - 0.1, 0.02, 0, -(FD - 0.1)], [0.02, FD - 0.1, -(FW - 0.1) / 2, -(FD - 0.1) / 2], [0.02, FD - 0.1, (FW - 0.1) / 2, -(FD - 0.1) / 2]]) { const w_ = new THREE.Mesh(new THREE.BoxGeometry(w, 0.32, d), frostM); w_.position.set(x, 0.27, z); drawer.add(w_); }
  const ice = []; const q = rngS(61); for (let i = 0; i < 26; i++) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(0.008 + q() * 0.012, 0), new THREE.MeshPhysicalMaterial({ color: 0xf4fbff, roughness: 0.1, clearcoat: 1, transparent: true, opacity: 0.8 })); c.position.set((q() - 0.5) * (FW - 0.16), 0.14 + q() * 0.03, -0.05 - q() * (FD - 0.2)); drawer.add(c); ice.push(c); }
  const fl = new THREE.PointLight(0xcfe6ff, 0, 1.2, 1.4); fl.position.set(0, 0.5, -0.1); drawer.add(fl);
  g.position.copy(FR); KIT.add(g); return { g, hinge, drawer, pl, fl, led: led.material }; })();
function fridgeState(door = 0, drawer = 0) { fridge.hinge.rotation.y = door; fridge.drawer.position.z = FD / 2 + drawer; fridge.pl.intensity = 1.0 * clamp(door / 0.4); fridge.fl.intensity = 1.6 * clamp(drawer / 0.1);
  fridge.led.color.setScalar(door > 0.05 ? 1 : 0.4); }
// cold mist sprites (fall and spread out of the open fridge)
const mist = (() => { const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(235,245,255,0.8)'); gr.addColorStop(1, 'rgba(235,245,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const t = ctex(c); const S = []; for (let i = 0; i < 22; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0 })); KIT.add(s); S.push(s); } return S; })();
function mistAt(p, t, k, w = 0.3) { mist.forEach((s, i) => { const u = (t * 0.45 + i / mist.length) % 1; s.position.copy(p).add(V(Math.sin(i * 2.3) * w + Math.sin(t + i) * 0.03, -u * 0.35, 0.05 + u * 0.25 + Math.cos(i * 1.7) * 0.05)); s.scale.setScalar(0.08 + u * 0.22); s.material.opacity = k * Math.sin(u * Math.PI) * 0.45; }); }
// retro red toaster on the island (slots glow orange)
const TO = V(0.62, TOP, 0.6);
const toaster = (() => { const g = new THREE.Group(); const red = new THREE.MeshPhysicalMaterial({ color: 0xc8302a, roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.1 }); const chrome = std(0xdfe4ea, { metalness: 1, roughness: 0.15 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.26, 0.17, 0.15, 5, 0.04), red); body.position.y = 0.095; g.add(sh(body));
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.28, 0.02, 0.17, 3, 0.008), chrome); base.position.y = 0.01; g.add(sh(base));
  const glowM = new THREE.MeshBasicMaterial({ color: 0x220800, toneMapped: false }); const slots = [];
  for (const z of [-0.03, 0.03]) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.004, 0.022), glowM); sl.position.set(0, 0.181, z); g.add(sl); slots.push(sl); }
  const lever = new THREE.Mesh(new RoundedBoxGeometry(0.025, 0.02, 0.04, 2, 0.006), std(0x222222)); lever.position.set(0.14, 0.15, 0); g.add(lever);
  const pl = new THREE.PointLight(0xff7a2a, 0, 0.7, 1.5); pl.position.set(0, 0.3, 0); g.add(pl);
  g.position.copy(TO); KIT.add(g); return { g, glowM, lever, pl }; })();
function toastState(heat = 0, lever = 0) { toaster.glowM.color.setRGB(0.13 + 1.6 * heat, 0.03 + 0.55 * heat, 0.0 + 0.05 * heat); toaster.pl.intensity = 1.2 * heat; toaster.lever.position.y = 0.15 - 0.08 * lever; }
const heatSh = steam;   // heat shimmer = the steam sprites, warm and faint
function kit3(t, r = {}) { const o = kit2(t, r); toaster.g.visible = true; kGlass.g.visible = false; bowlP.visible = false; L.sinkL.visible = false; slice.visible = false; toastSlice.visible = false; loaf.visible = false; loafF.visible = false;
  fridgeState(0, 0); mistAt(V(), 0, 0); BOARD.visible = false; toastState(0, 0); CRUMB.set(V(), [], 0); return o; }

// ======================= STARCH MACRO (inside the crumb; 1 unit ~ a few nanometres, chains of glucose beads) =======================
const CRB = newScene(0x3a2410);
const crb = (() => { const s = CRB;
  const [c, x] = canvas(512, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#f0c27a'); g.addColorStop(0.5, '#b8742e'); g.addColorStop(1, '#4a2a10'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  const q = rngS(23); for (let i = 0; i < 46; i++) { x.globalAlpha = 0.08 + q() * 0.2; x.fillStyle = q() < 0.5 ? '#ffe6b0' : '#ffd080'; x.beginPath(); x.arc(q() * 512, q() * 800, 10 + q() * 50, 0, 7); x.fill(); } x.globalAlpha = 1;
  const bgM = new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false }); const bg = new THREE.Mesh(new THREE.PlaneGeometry(160, 260), bgM); bg.position.set(0, 0, -70); s.add(bg);
  const [c2, x2] = canvas(256, 512); const g2 = x2.createLinearGradient(0, 0, 0, 512); g2.addColorStop(0, '#bfe4ff'); g2.addColorStop(0.5, '#3d7fc0'); g2.addColorStop(1, '#0a1e3a'); x2.fillStyle = g2; x2.fillRect(0, 0, 256, 512);
  const cold = new THREE.Mesh(new THREE.PlaneGeometry(160, 260), new THREE.MeshBasicMaterial({ map: ctex(c2), toneMapped: false })); cold.position.set(0, 0, -69); cold.visible = false; s.add(cold);
  const key = new THREE.DirectionalLight(0xfff2de, 2.6); key.position.set(8, 14, 16); s.add(key); const rim = new THREE.DirectionalLight(0xffb060, 2.0); rim.position.set(-12, 6, -10); s.add(rim);
  const hemi = new THREE.HemisphereLight(0xfff0e0, 0x402010, 1.0); s.add(hemi); const heat = new THREE.PointLight(0xff6a20, 0, 40, 1.2); heat.position.set(0, -6, 6); s.add(heat);
  // giant bread slice (shot 1): the cut face fills the frame, blue water beads glint inside the crumb
  const big = makeSlice(0.012); big.scale.setScalar(120); big.position.set(0, -1, -4); s.add(big);
  // starch chains: NC chains x NB beads (instanced), soft = loose wavy coils, crystal = straight packed rows
  const NC = 22, NB = 30, beadG = new THREE.SphereGeometry(0.34, 16, 12);
  const beadM = new THREE.MeshPhysicalMaterial({ color: 0xf6dca0, roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.2, emissive: 0x3a2004 });
  const beads = new THREE.InstancedMesh(beadG, beadM, NC * NB); beads.frustumCulled = false; beads.castShadow = true; s.add(beads);
  const C = []; for (let i = 0; i < NC; i++) C.push({ p: V((q() - 0.5) * 14, (q() - 0.5) * 16, (q() - 0.5) * 8 - 1), d: V(q() - 0.5, q() - 0.5, (q() - 0.5) * 0.6).normalize(), ph: q() * 6.28, sp: 0.6 + q() * 0.8, a: 0.8 + q() * 0.6,
    row: Math.floor(i / 6), col: i % 6 });
  // water droplets between the chains
  const NW = 70, wM = new THREE.MeshPhysicalMaterial({ color: 0x3aa8ff, emissive: 0x0a4a9a, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.85 });
  const water = new THREE.InstancedMesh(new THREE.SphereGeometry(0.42, 16, 12), wM, NW); water.frustumCulled = false; s.add(water); const WP = []; for (let i = 0; i < NW; i++) WP.push({ p: V((q() - 0.5) * 16, (q() - 0.5) * 18, (q() - 0.5) * 8 - 1), ph: q() * 6.28, s: 0.6 + q() * 0.7 });
  // frost sparkles (freezer shot)
  const [fc, fx] = canvas(64, 64); fx.fillStyle = '#fff'; fx.beginPath(); for (let k = 0; k < 4; k++) { fx.save(); fx.translate(32, 32); fx.rotate(k * Math.PI / 4); fx.fillRect(-1.5, -30, 3, 60); fx.restore(); } const fpts = new Float32Array(240 * 3);
  for (let i = 0; i < 240; i++) { fpts[i * 3] = (q() - 0.5) * 18; fpts[i * 3 + 1] = (q() - 0.5) * 22; fpts[i * 3 + 2] = (q() - 0.5) * 10; } const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.BufferAttribute(fpts, 3));
  const frost = new THREE.Points(fg, new THREE.PointsMaterial({ size: 0.7, map: ctex(fc), transparent: true, depthWrite: false, color: 0xe0f4ff })); frost.visible = false; s.add(frost);
  return { bg, cold, big, beads, beadM, C, NC, NB, water, wM, WP, NW, frost, heat, key }; })();
const SOFT = new THREE.Color(0xf6dca0), HARD = new THREE.Color(0x9fc0e0), ICY = new THREE.Color(0xa9d4ff);
function starch(t, o = {}) {   // o: k (0 loose -> 1 crystal), freeze (0..1 icy + frozen time), heat (0..1 orange glow), wet (0..1 water in), tf (frozen time)
  const k = smooth(o.k || 0), fz = o.freeze || 0, tt = fz > 0 ? (o.tf ?? 0.6) : t; const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  crb.C.forEach((c, i) => { const rowY = (c.row - 1.5) * 1.6, colZ = (c.col - 2.5) * 1.3 - 1;
    for (let j = 0; j < crb.NB; j++) { const u = (j - crb.NB / 2) * 0.62;
      const loose = c.p.clone().addScaledVector(c.d, u).add(V(Math.sin(u * 0.7 + tt * c.sp + c.ph) * c.a, Math.cos(u * 0.55 + tt * c.sp * 0.8 + c.ph) * c.a, Math.sin(u * 0.9 + c.ph) * 0.5));
      const tight = V(u + Math.sin(i) * 0.3, rowY + 0.18 * Math.sin(j * 1.6 + i), colZ + 0.18 * Math.cos(j * 1.6 + i));   // double-helix-ish packed rows
      const p = loose.lerp(tight, k); M.compose(p, Q, V(1, 1, 1)); crb.beads.setMatrixAt(i * crb.NB + j, M); } });
  crb.beads.instanceMatrix.needsUpdate = true;
  crb.beadM.color.copy(SOFT).lerp(HARD, k).lerp(ICY, fz); crb.beadM.color.lerp(new THREE.Color(0xffa860), 0.55 * (o.heat || 0)); crb.beadM.roughness = lerp(0.35, 0.12, Math.max(k, fz)); crb.beadM.clearcoat = lerp(0.6, 1, Math.max(k, fz));
  crb.beadM.emissive.setRGB(lerp(0.23, 0.0, k) + 0.25 * (o.heat || 0), lerp(0.12, 0.02, k) + 0.08 * (o.heat || 0), lerp(0.02, 0.05, k) + 0.15 * fz);
  const wet = o.wet ?? (1 - k); crb.WP.forEach((w, i) => { const out = 1 + (1 - wet) * 1.6; const p = w.p.clone().multiplyScalar(out).add(V(Math.sin(t * 1.1 + w.ph) * 0.3, Math.cos(t * 0.9 + w.ph) * 0.3, 0));
    M.compose(p, Q, V(1, 1, 1).multiplyScalar(w.s * Math.max(0.001, clamp(wet * 1.3) * (fz > 0 ? 0.0 : 1)))); crb.water.setMatrixAt(i, M); }); crb.water.instanceMatrix.needsUpdate = true;
  crb.frost.visible = fz > 0.01; crb.frost.material.opacity = fz; crb.cold.visible = fz > 0.5; crb.heat.intensity = (o.heat || 0) * 35; }
function crbShot(t, r = {}) { env(CRB, 0.7); crb.big.visible = false; crb.beads.visible = true; crb.water.visible = true; crb.frost.visible = false; crb.cold.visible = false; crb.heat.intensity = 0;
  return { scene: CRB, camera: MCAM, r: { exposure: 1.0, bloom: 0.35, ...r } }; }

// ======================= PINEAPPLE PROPS (kitchen, metres) =======================
const fleshCanvas = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#f7d54a'; x.fillRect(0, 0, 512, 512); const q = rngS(71);
  for (let i = 0; i < 700; i++) { const a = q() * 6.28, r0 = 40 + q() * 200; x.strokeStyle = `rgba(${230 + q() * 25},${180 + q() * 40},${30 + q() * 30},0.35)`; x.lineWidth = 1 + q() * 2; x.beginPath(); x.moveTo(256 + Math.cos(a) * r0, 256 + Math.sin(a) * r0); x.lineTo(256 + Math.cos(a) * (r0 + 20 + q() * 30), 256 + Math.sin(a) * (r0 + 20 + q() * 30)); x.stroke(); }
  return c; })();
const fleshM = new THREE.MeshPhysicalMaterial({ map: ctex(fleshCanvas), roughness: 0.35, clearcoat: 0.7, clearcoatRoughness: 0.2 });
const coreM = std(0xf2e2a0, { roughness: 0.5 });
function pineRing(r = 0.045, th = 0.012) { const g = new THREE.Group(); const pts = [new THREE.Vector2(r * 0.28, -th / 2), new THREE.Vector2(r, -th / 2), new THREE.Vector2(r + 0.002, 0), new THREE.Vector2(r, th / 2), new THREE.Vector2(r * 0.28, th / 2), new THREE.Vector2(r * 0.28, -th / 2)];
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), fleshM); g.add(m);
  for (const s of [1, -1]) { const f = new THREE.Mesh(new THREE.RingGeometry(r * 0.28, r, 48), fleshM); f.rotation.x = -Math.PI / 2 * s; f.position.y = s * th / 2 * 1.001; g.add(f); }
  return sh(g); }
const skinCanvas = (() => { const [c, x] = canvas(512, 512); x.fillStyle = '#8a5a1a'; x.fillRect(0, 0, 512, 512); const n = 10, m = 14;
  for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const cx = (i + (j % 2) * 0.5) * 512 / n, cy = j * 512 / m + 18; const g = x.createRadialGradient(cx, cy, 2, cx, cy, 26); g.addColorStop(0, '#e3b43a'); g.addColorStop(0.6, '#b07a22'); g.addColorStop(1, '#5a3a10');
    x.fillStyle = g; x.beginPath(); x.moveTo(cx, cy - 22); x.lineTo(cx + 25, cy); x.lineTo(cx, cy + 22); x.lineTo(cx - 25, cy); x.closePath(); x.fill(); x.fillStyle = '#4a6a1a'; x.beginPath(); x.arc(cx, cy - 4, 3, 0, 7); x.fill(); }
  return c; })();
function wholePine() { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 40, 30), new THREE.MeshStandardMaterial({ map: ctex(skinCanvas, [2, 1.5]), roughness: 0.75 })); b.scale.set(1, 1.45, 1); b.position.y = 0.1; g.add(b);
  const lm = new THREE.MeshStandardMaterial({ color: 0x3f8a3a, roughness: 0.55, side: THREE.DoubleSide }); const q = rngS(5);
  for (let i = 0; i < 26; i++) { const L = 0.07 + q() * 0.09; const lg = new THREE.ConeGeometry(0.012, L, 4, 1); lg.translate(0, L / 2, 0); lg.scale(1, 1, 0.25); const lf = new THREE.Mesh(lg, lm);
    const a = q() * 6.28, tilt = 0.15 + (1 - i / 26) * 0.7; lf.position.set(0, 0.19, 0); lf.rotation.set(Math.sin(a) * tilt, a, Math.cos(a) * tilt, 'YXZ'); lf.rotation.order = 'YXZ'; lf.rotation.set(tilt, a, 0); g.add(lf); }
  return sh(g); }
const PINE = V(0.62, TOP, 0.55);
const pineW = wholePine(); pineW.position.copy(PINE); KIT.add(pineW);
const plateP = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.09, 0.014, 40), std(0x2a6fd0, { roughness: 0.25 })); plateP.position.set(0.32, TOP + 0.007, 0.5); KIT.add(sh(plateP));
const rings = [0, 1, 2].map(i => { const r = pineRing(); r.position.set(0.3 + i * 0.035, TOP + 0.02 + i * 0.012, 0.5 - i * 0.01); r.rotation.set(0.05 * i, 0, 0.08 * i); KIT.add(r); return r; });
const handRing = pineRing(); handRing.visible = false; KIT.add(handRing);
// can of pineapple (own generic label) + bowl
const can = (() => { const g = new THREE.Group(); const [c, x] = canvas(1024, 256); const gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#1f8a5a'); gr.addColorStop(1, '#0f5a3a'); x.fillStyle = gr; x.fillRect(0, 0, 1024, 256);
  for (let k = 0; k < 2; k++) { const cx = 256 + k * 512; x.fillStyle = '#f7d54a'; x.beginPath(); x.arc(cx, 128, 80, 0, 7); x.fill(); x.fillStyle = '#0f5a3a'; x.beginPath(); x.arc(cx, 128, 24, 0, 7); x.fill();
    x.fillStyle = '#fff'; x.font = '900 46px Montserrat, Arial'; x.textAlign = 'center'; x.fillText('PINEAPPLE', cx, 240); x.fillText('RINGS', cx, 46); }
  const steelC = std(0xd7dbe0, { metalness: 1, roughness: 0.25 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.11, 48, 1, true), new THREE.MeshStandardMaterial({ map: ctex(c), roughness: 0.4 })); body.position.y = 0.055; g.add(body);
  for (const y of [0.0, 0.11]) { const rim = new THREE.Mesh(new THREE.TorusGeometry(0.042, 0.003, 8, 48), steelC); rim.rotation.x = Math.PI / 2; rim.position.y = y; g.add(rim); }
  const lid = new THREE.Mesh(new THREE.CircleGeometry(0.041, 48), steelC); lid.rotation.x = -Math.PI / 2; lid.position.y = 0.112; g.add(lid);
  g.position.set(0.05, TOP, 0.55); KIT.add(sh(g)); g.visible = false; return g; })();
// pan with sizzling rings on the hob (cook it)
const panP = (() => { const g = new THREE.Group(); const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.13, 0.04, 40, 1, true), std(0x2a2a2c, { metalness: 0.6, roughness: 0.35, side: THREE.DoubleSide })); pan.position.y = 0.02; g.add(pan);
  const bot = new THREE.Mesh(new THREE.CircleGeometry(0.13, 40), std(0x1d1d1f, { metalness: 0.5, roughness: 0.4 })); bot.rotation.x = -Math.PI / 2; bot.position.y = 0.003; g.add(bot);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.2, 10), std(0x111111)); hd.rotation.z = Math.PI / 2; hd.position.set(0.24, 0.03, 0); g.add(hd);
  const R = []; for (let i = 0; i < 3; i++) { const r = pineRing(0.04, 0.01); r.position.set(Math.cos(i * 2.1) * 0.065, 0.012, Math.sin(i * 2.1) * 0.065); g.add(r); R.push(r); }
  g.position.set(1.0, TOP + 0.01, BACKZ + 0.33); g.visible = false; KIT.add(g); return { g, R }; })();
function kit4(t, r = {}) { const o = kit3(t, r); toaster.g.visible = false; can.visible = false; panP.g.visible = false; handRing.visible = false; pineW.visible = true; plateP.visible = true; rings.forEach(x => x.visible = true); return o; }

// ======================= TONGUE MACRO (1 unit ~ 0.1 mm) =======================
const TNG = newScene(0x2a0a10); TNG.fog = new THREE.FogExp2(0x3a0c18, 0.025);
const tng = (() => { const s = TNG;
  const [c, x] = canvas(512, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#ff9aa8'); g.addColorStop(0.5, '#b8304a'); g.addColorStop(1, '#3a0a14'); x.fillStyle = g; x.fillRect(0, 0, 512, 1024);
  const q = rngS(13); for (let i = 0; i < 40; i++) { x.globalAlpha = 0.07 + q() * 0.15; x.fillStyle = '#ffd0d8'; x.beginPath(); x.arc(q() * 512, q() * 700, 10 + q() * 40, 0, 7); x.fill(); } x.globalAlpha = 1;
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(200, 300), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false, fog: false })); bg.position.set(0, 10, -80); s.add(bg);
  // tongue surface: bumpy pink wet plane with papillae (instanced cones)
  const geo = new THREE.PlaneGeometry(60, 60, 160, 160); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const X_ = p.getX(i), Z = p.getZ(i); p.setY(i, 0.25 * Math.sin(X_ * 0.6) * Math.sin(Z * 0.5) + 0.12 * Math.sin(X_ * 1.7 + Z)); } geo.computeVertexNormals();
  const skinM = new THREE.MeshPhysicalMaterial({ color: 0xe46a7c, roughness: 0.35, clearcoat: 0.9, clearcoatRoughness: 0.15 }); const surf = new THREE.Mesh(geo, skinM); s.add(surf);
  const NP = 900, papM = new THREE.MeshPhysicalMaterial({ color: 0xf28a9a, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1 }); const pg = new THREE.CapsuleGeometry(0.22, 0.5, 4, 10); pg.translate(0, 0.35, 0);
  const pap = new THREE.InstancedMesh(pg, papM, NP); pap.frustumCulled = false; s.add(pap); const PP = []; for (let i = 0; i < NP; i++) { const X_ = (q() - 0.5) * 40, Z = (q() - 0.5) * 40 - 4; PP.push({ x: X_, z: Z, y: 0.25 * Math.sin(X_ * 0.6) * Math.sin(Z * 0.5) + 0.12 * Math.sin(X_ * 1.7 + Z), s: 0.7 + q() * 0.6, r: Math.hypot(X_, Z + 2) }); }
  // pits (eaten spots) + new cells (regrowth) + acid drops
  const pitM = new THREE.MeshBasicMaterial({ color: 0x7a0f22, transparent: true, opacity: 0.9, depthWrite: false }); const pits = new THREE.InstancedMesh(new THREE.CircleGeometry(0.45, 16), pitM, 60); pits.frustumCulled = false; s.add(pits);
  const newM = new THREE.MeshPhysicalMaterial({ color: 0xffb0bc, roughness: 0.3, clearcoat: 1, emissive: 0x401018 }); const cells = new THREE.InstancedMesh(new THREE.SphereGeometry(0.42, 16, 12), newM, 60); cells.frustumCulled = false; s.add(cells);
  const acidM = new THREE.MeshPhysicalMaterial({ color: 0xc8ff3a, emissive: 0x4a7a00, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.85 }); const acid = new THREE.InstancedMesh(new THREE.SphereGeometry(0.3, 16, 12), acidM, 40); acid.frustumCulled = false; s.add(acid);
  const PIT = []; for (let i = 0; i < 60; i++) { const a = q() * 6.28, r = 1 + Math.sqrt(q()) * 7; PIT.push({ x: Math.cos(a) * r, z: Math.sin(a) * r * 0.7 - 2, d: q() }); }
  // giant pineapple chunk resting on the tongue (hook)
  const chunk = pineRing(); chunk.scale.setScalar(110); chunk.position.set(-3.5, 1.0, -7); chunk.rotation.set(0.35, 0.3, 0.12); s.add(chunk);
  // enzymes: yellow chomping jaws (two hemispheres), glowing
  const enzM = new THREE.MeshPhysicalMaterial({ color: 0xffd22a, emissive: 0x7a5200, roughness: 0.25, clearcoat: 1 }); const mouthM = std(0x5a1a08, { roughness: 0.6, side: THREE.DoubleSide });
  const ENZ = []; for (let i = 0; i < 14; i++) { const e = new THREE.Group(); const up = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), enzM); const dn = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), enzM);
    const lipU = new THREE.Mesh(new THREE.CircleGeometry(0.6, 24), mouthM); lipU.rotation.x = Math.PI / 2; up.add(lipU); const lipD = lipU.clone(); dn.add(lipD);
    const hu = new THREE.Group(); hu.add(up); const hd = new THREE.Group(); hd.add(dn); e.add(hu, hd); for (const sx of [-0.25, 0.25]) { const eye = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), std(0x1a0a00)); eye.position.set(sx, 0.38, 0.4); up.add(eye); }
    e.userData = { hu, hd, a: q() * 6.28, r: 1.5 + q() * 6, ph: q() * 6.28, sp: 0.5 + q() * 0.6 }; s.add(e); ENZ.push(e); }
  const key = new THREE.SpotLight(0xfff0f0, 60, 60, 0.7, 0.6, 1.2); key.position.set(5, 16, 12); key.target.position.set(0, 0, -3); key.castShadow = true; key.shadow.mapSize.set(1536, 1536); s.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xff8a9a, 1.2); rim.position.set(-6, 5, -10); s.add(rim); s.add(new THREE.HemisphereLight(0xffe0e6, 0x401020, 0.7));
  const heat = new THREE.PointLight(0xff6a20, 0, 30, 1.2); heat.position.set(0, 4, 2); s.add(heat);
  return { surf, pap, PP, pits, PIT, cells, acid, chunk, ENZ, enzM, heat, skinM, newM }; })();
const tY = (x, z) => 0.25 * Math.sin(x * 0.6) * Math.sin(z * 0.5) + 0.12 * Math.sin(x * 1.7 + z);
function tongue(t, o = {}) {   // o: eat (0..1 pits + papillae shrink), acid (0..1), heal (0..1), enz (0..1 visible), broken (0..1 enzymes fall apart), chunk
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), eat = o.eat || 0, heal = o.heal || 0;
  tng.PP.forEach((p, i) => { const bite = clamp(eat * 1.6 - p.r / 10) * (1 - heal); const sc = p.s * (1 - 0.65 * bite); M.compose(V(p.x, p.y - 0.05, p.z), Q, V(sc, sc * (1 - 0.5 * bite), sc)); tng.pap.setMatrixAt(i, M); }); tng.pap.instanceMatrix.needsUpdate = true;
  const qx = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
  tng.PIT.forEach((p, i) => { const on = clamp(eat * 1.5 - p.d * 0.6) * (1 - heal); M.compose(V(p.x, tY(p.x, p.z) + 0.04, p.z), qx, V(1, 1, 1).multiplyScalar(Math.max(1e-4, on * (0.8 + p.d * 0.6)))); tng.pits.setMatrixAt(i, M);
    const c = clamp(heal * 1.6 - p.d * 0.6); M.compose(V(p.x, tY(p.x, p.z) + 0.1, p.z), Q, V(1, 0.6, 1).multiplyScalar(Math.max(1e-4, c * (0.8 + p.d * 0.5)))); tng.cells.setMatrixAt(i, M); });
  tng.pits.instanceMatrix.needsUpdate = true; tng.cells.instanceMatrix.needsUpdate = true; tng.cells.visible = heal > 0; tng.pits.material.color.setRGB(lerp(0.48, 0.9, o.acid || 0), lerp(0.06, 0.2, o.acid || 0), lerp(0.13, 0.05, o.acid || 0));
  for (let i = 0; i < 40; i++) { const p = tng.PIT[i]; const u = ((t * 0.9 + p.d) % 1); const y = 6 - u * 6.5; M.compose(V(p.x * 0.9, Math.max(tY(p.x, p.z) + 0.2, y), p.z), Q, V(1, 1.3, 1).multiplyScalar((o.acid || 0) > 0.01 ? 0.8 + p.d * 0.6 : 1e-4)); tng.acid.setMatrixAt(i, M); } tng.acid.instanceMatrix.needsUpdate = true;
  tng.chunk.visible = !!o.chunk; const br = o.broken || 0;
  tng.ENZ.forEach((e, i) => { const u = e.userData; e.visible = (o.enz || 0) > 0.01 && i < (o.n ?? 14); const ang = u.a + t * u.sp * 0.4, r = u.r; const x = Math.cos(ang) * r, z = Math.sin(ang) * r * 0.7 - 2;
    e.position.set(x, tY(x, z) + 0.75 + Math.sin(t * 3 + u.ph) * 0.12 - br * 0.5, z); e.rotation.set(0.35, -ang + Math.PI, 0); e.scale.setScalar(Math.max(1e-3, (o.enz || 0) * 1.1));
    const ch = Math.abs(Math.sin(t * 9 + u.ph)) * 0.6 * (1 - br); u.hu.rotation.x = -ch - br * 1.2; u.hd.rotation.x = ch + br * 0.9; u.hu.position.y = br * 0.4; u.hd.position.set(br * 0.5, -br * 0.3, 0); });
  tng.enzM.emissive.setRGB(0.48 + 0.3 * br, 0.32 - 0.2 * br, 0); tng.heat.intensity = br * 90; }
function tngShot(t, r = {}) { env(TNG, 0.6); return { scene: TNG, camera: MCAM, r: { exposure: 1.0, bloom: 0.35, ...r } }; }
// protein chain + one big enzyme cutting it (shot 1): reuse the CRB scene beads as a red chain
const CHN = newScene(0x2a0a10);
const chn = (() => { const s = CHN;
  const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#ffb070'); g.addColorStop(0.5, '#c0503a'); g.addColorStop(1, '#3a0e10'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(200, 300), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false })); bg.position.set(0, 0, -80); s.add(bg);
  s.add(new THREE.HemisphereLight(0xfff0e0, 0x402020, 1.0)); const k = new THREE.DirectionalLight(0xffffff, 2.4); k.position.set(6, 10, 12); s.add(k);
  const NB = 34, bm = new THREE.MeshPhysicalMaterial({ color: 0xe0405a, roughness: 0.3, clearcoat: 1, emissive: 0x300810 }); const beads = new THREE.InstancedMesh(new THREE.SphereGeometry(0.5, 18, 14), bm, NB); beads.frustumCulled = false; s.add(beads);
  const enz = tng.ENZ[0].clone(true); enz.scale.setScalar(3.2); enz.visible = true; s.add(enz); const hu = enz.children[0], hd = enz.children[1];
  return { beads, NB, enz, hu, hd }; })();
function chainCut(t, T) { const M = new THREE.Matrix4(), Q = new THREE.Quaternion(); const cut = [0.5, 1.4, 2.3, 3.0].filter(c => t > c).length; const ex = (i) => { let k = 0; [0.5, 1.4, 2.3, 3.0].forEach((c, j) => { if (t > c) k += (i >= [17, 14, 20, 15][j] ? 1 : -1) * Math.min(1, (t - c) * 3) * 0.8; }); return k; };
  for (let i = 0; i < chn.NB; i++) { const u = (i - chn.NB / 2) * 0.95; M.compose(V(u + ex(i), Math.sin(u * 0.5 + t * 1.5) * 0.8, Math.cos(u * 0.4 + t) * 0.5), Q, V(1, 1, 1)); chn.beads.setMatrixAt(i, M); } chn.beads.instanceMatrix.needsUpdate = true;
  const CT = [0.5, 1.4, 2.3, 3.0], CI = [17, 14, 20, 15], px = j => (CI[Math.min(3, Math.max(0, j))] - chn.NB / 2) * 0.95 - 0.45; const j = CT.findIndex(c => c > t); const jj = j < 0 ? 3 : j;
  const t0 = jj > 0 ? CT[jj - 1] : 0, t1 = CT[jj]; const k = smooth(clamp((t - t0 - 0.12) / Math.max(0.1, t1 - t0 - 0.3))); const ex0 = lerp(jj > 0 ? px(jj - 1) : px(0) + 4, px(jj), j < 0 ? 1 : k);
  chn.enz.position.set(ex0, 2.0 + 0.15 * Math.sin(t * 5), 0.6); chn.enz.rotation.set(0.6, 0, 0); const ph = clamp(1 - Math.abs(t - (j < 0 ? 3.0 : t1)) / 0.18); chn.hu.rotation.x = -0.7 * (1 - ph) - 0.05; chn.hd.rotation.x = 0.7 * (1 - ph) + 0.05;
  return { scene: CHN, camera: MCAM, r: { exposure: 1.0, bloom: 0.35 } }; }

// ======================= PASTA POT PROPS (island, metres) =======================
const PT = V(0.32, TOP, 0.52);   // pot centre on an induction plate on the island
const PR_ = 0.12, PH = 0.17, WY = 0.11;   // pot radius, height, water level
const pot = (() => { const g = new THREE.Group(); const st = std(0xc9ced4, { metalness: 1, roughness: 0.22, side: THREE.DoubleSide });
  const plate = new THREE.Mesh(new RoundedBoxGeometry(0.34, 0.03, 0.34, 3, 0.01), new THREE.MeshPhysicalMaterial({ color: 0x0d0d10, roughness: 0.1, clearcoat: 1 })); plate.position.y = 0.015; g.add(plate);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.1, 0.14, 48), new THREE.MeshBasicMaterial({ color: 0xff3a10, transparent: true, opacity: 0.9, toneMapped: false })); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.031; g.add(ring);
  const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.012, 20), std(0xdddddd, { metalness: 0.6, roughness: 0.3 })); knob.rotation.x = Math.PI / 2; knob.position.set(0.12, 0.016, 0.172); g.add(knob);
  const tick = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.014, 0.004), std(0xd8261a)); tick.position.set(0, 0.008, 0.007); knob.add(tick);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(PR_, PR_ * 0.95, PH, 48, 1, true), st); body.position.y = 0.03 + PH / 2; g.add(body);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(PR_, 0.004, 8, 48), st); lip.rotation.x = Math.PI / 2; lip.position.y = 0.03 + PH; g.add(lip);
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.006, 8, 16, Math.PI), std(0x222222)); h.position.set(s * (PR_ + 0.012), 0.03 + PH - 0.025, 0); h.rotation.set(0, s > 0 ? Math.PI / 2 : -Math.PI / 2, Math.PI / 2); g.add(h); }
  const water = new THREE.Mesh(new THREE.CircleGeometry(PR_ * 0.97, 48), new THREE.MeshPhysicalMaterial({ color: 0xdfe8e0, roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.92 })); water.rotation.x = -Math.PI / 2; water.position.y = 0.03 + WY; g.add(water);
  // spaghetti bundle (instanced thin rods) leaning in the pot
  const sp = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0012, 0.0012, 0.22, 5), std(0xf2d48a, { roughness: 0.6 }), 60); const M = new THREE.Matrix4(), q = rngS(9);
  for (let i = 0; i < 60; i++) { const a = q() * 6.28, r = q() * 0.03; M.compose(V(Math.cos(a) * r + 0.02, 0.03 + WY + 0.04, Math.sin(a) * r), new THREE.Quaternion().setFromEuler(new THREE.Euler((q() - 0.5) * 0.3, 0, -0.5 + (q() - 0.5) * 0.3)), V(1, 1, 1)); sp.setMatrixAt(i, M); }
  g.add(sp);
  g.position.copy(PT); KIT.add(sh(g)); return { g, ring, knob, water, sp }; })();
// foam: instanced bubbles that stack up from the water, over the rim and down the outside
const FOAM = (() => { const N = 900, q = rngS(31); const m = new THREE.MeshPhysicalMaterial({ color: 0xdcd6c8, roughness: 0.3, clearcoat: 0.6, transparent: true, opacity: 0.95 });
  const im = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 10), m, N); im.frustumCulled = false; KIT.add(im); const P = []; for (let i = 0; i < N; i++) P.push({ a: q() * 6.28, r: Math.sqrt(q()), h: q(), s: 0.004 + q() * 0.007, ph: q() * 6.28, sp: q() });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  return { set(level, t, popAt = null) {   // level 0 = flat, 1 = at the rim, 1.6 = spilling down the outside
      const top = WY + level * (PH - WY + 0.01); P.forEach((p, i) => { let y = 0.03 + WY + p.h * Math.max(0, top - WY), rr = p.r * (PR_ * 0.93 - p.s - 0.004), x = Math.cos(p.a) * rr, z = Math.sin(p.a) * rr; let sc = p.s * (0.8 + 0.2 * Math.sin(t * 6 + p.ph));
        if (level > 1 && p.sp < (level - 1) * 0.9 && p.r > 0.6) { const d = (level - 1) * 0.12 * p.h; y = 0.03 + PH + 0.01 - d; rr = PR_ + 0.006 + p.s; x = Math.cos(p.a) * rr; z = Math.sin(p.a) * rr; }
        if (popAt && popAt(x, y, z, p)) sc = 1e-4; if (level <= 0.001) sc = 1e-4;
        M.compose(V(PT.x + x, PT.y + y, PT.z + z), Q, V(sc, sc, sc)); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; im.visible = level > 0.001; } }; })();
const SPOON = (() => { const g = new THREE.Group(); const wood = std(0xb9874e, { roughness: 0.55 }); const h = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.008, 0.34, 12), wood); h.rotation.z = Math.PI / 2; g.add(h);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.03, 20, 12), wood); head.scale.set(1.4, 0.3, 1); head.position.set(0.19, 0, 0); g.add(head); g.visible = false; KIT.add(sh(g)); return g; })();
const boilB = (() => { const N = 30, q = rngS(17); const im = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.6 }), N); im.frustumCulled = false; KIT.add(im);
  const P = []; for (let i = 0; i < N; i++) P.push({ a: q() * 6.28, r: Math.sqrt(q()) * PR_ * 0.85, ph: q() }); const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  return { set(t, k) { P.forEach((p, i) => { const u = (t * 2.2 + p.ph) % 1; M.compose(V(PT.x + Math.cos(p.a) * p.r, PT.y + 0.03 + WY + 0.002, PT.z + Math.sin(p.a) * p.r), Q, V(1, 0.6, 1).multiplyScalar(k > 0 ? 0.004 + 0.008 * u : 1e-4)); im.setMatrixAt(i, M); }); im.instanceMatrix.needsUpdate = true; } }; })();
function heat(k) { pot.ring.material.opacity = 0.15 + 0.8 * k; pot.ring.material.color.setRGB(1, 0.15 + 0.1 * k, 0.05); pot.knob.rotation.y = -1.6 * k; }
function kit5(t, r = {}) { const o = kit4(t, r); pineW.visible = false; plateP.visible = false; rings.forEach(x => x.visible = false); SPOON.visible = false; FOAM.set(0, t); boilB.set(t, 0); heat(1); steamAt(PT.clone().add(V(0, 0.2, 0)), t, 0.18); o.r.exposure = 0.86; o.r.bloom = 0.2; return o; }

// ======================= BUBBLE MACRO (inside the pot; 1 unit ~ 1 mm) =======================
const BUB = newScene(0x0a2a3a);
const bub = (() => { const s = BUB;
  const [c, x] = canvas(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#bfe9ff'); g.addColorStop(0.45, '#4aa6d0'); g.addColorStop(1, '#0c3048'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  const q = rngS(5); for (let i = 0; i < 30; i++) { x.globalAlpha = 0.08 + q() * 0.15; x.fillStyle = '#ffffff'; x.beginPath(); x.arc(q() * 256, q() * 350, 6 + q() * 20, 0, 7); x.fill(); } x.globalAlpha = 1;
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(200, 300), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false })); bg.position.set(0, 0, -70); s.add(bg);
  s.add(new THREE.HemisphereLight(0xffffff, 0x204050, 1.1)); const k = new THREE.DirectionalLight(0xffffff, 2.4); k.position.set(6, 12, 14); s.add(k); const rim = new THREE.DirectionalLight(0x9fe0ff, 1.6); rim.position.set(-8, 4, -10); s.add(rim);
  const filmM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.32, iridescence: 1, iridescenceIOR: 1.3, iridescenceThicknessRange: [200, 600], depthWrite: false, side: THREE.DoubleSide });
  const netG = new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1.01, 2)); const netM = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0 });
  const knotM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, transparent: true, opacity: 0 }); const knotG = new THREE.IcosahedronGeometry(1.01, 1);
  const B = []; for (let i = 0; i < 26; i++) { const g2 = new THREE.Group(); const f = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), filmM); g2.add(f); const n = new THREE.LineSegments(netG, netM); g2.add(n);
    const kn = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 6, 5), knotM, knotG.attributes.position.count); const M = new THREE.Matrix4(); for (let j = 0; j < knotG.attributes.position.count; j++) { M.makeTranslation(knotG.attributes.position.getX(j), knotG.attributes.position.getY(j), knotG.attributes.position.getZ(j)); kn.setMatrixAt(j, M); } g2.add(kn);
    g2.userData = { x: (q() - 0.5) * 10, z: (q() - 0.5) * 6 - 2, r: 0.6 + q() * 0.9, ph: q(), sp: 0.7 + q() * 0.6 }; s.add(g2); B.push(g2); }
  // popping droplets
  const drops = new THREE.InstancedMesh(new THREE.SphereGeometry(0.08, 8, 6), new THREE.MeshPhysicalMaterial({ color: 0xe8f8ff, roughness: 0.02, clearcoat: 1, transparent: true, opacity: 0.8 }), 26 * 8); drops.frustumCulled = false; s.add(drops);
  // one big spaghetti strand with white starch grains drifting off
  const strand = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 40, 40), new THREE.MeshStandardMaterial({ color: 0xf0cf7a, roughness: 0.55 })); strand.rotation.z = 1.2; strand.position.set(0, -1, -3); s.add(strand);
  const grains = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.12, 1), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7, emissive: 0x303030 }), 160); grains.frustumCulled = false; s.add(grains);
  const GP = []; for (let i = 0; i < 160; i++) GP.push({ u: (q() - 0.5) * 30, a: q() * 6.28, sp: 0.3 + q() * 0.8, ph: q() });
  return { B, filmM, netM, knotM, drops, strand, grains, GP }; })();
function bubbles(t, o = {}) {   // o: net 0..1 (starch skin), pop (plain bubbles pop at the top), stack 0..1 (pile into foam), n, strand, grains 0..1
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(); let d = 0; const net = o.net || 0, st = smooth(o.stack || 0);
  bub.B.forEach((g, i) => { const u = g.userData; g.visible = i < (o.n ?? 26); if (!g.visible) return; let y, sc = u.r;
    const cyc = (t * 0.28 * u.sp + u.ph) % 1; y = -7 + cyc * 15;
    if (o.pop && y > 5.2) { const k = (y - 5.2) / 2.8; sc = u.r * (1 + k * 0.4); if (k > 0.25) { sc = 1e-4; for (let j = 0; j < 8; j++) { const a = j / 8 * 6.28, rr = u.r * (1 + (k - 0.25) * 6); M.compose(V(u.x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.6, u.z + Math.sin(a * 1.7) * 0.3), Q, V(1, 1, 1)); bub.drops.setMatrixAt(d++, M); } } }
    const pile = V(((i % 6) - 2.5) * 1.75 + (Math.floor(i / 6) % 2) * 0.85, -4 + Math.floor(i / 6) * 1.55, -2 + ((i * 7) % 3 - 1) * 0.8);
    const p = V(u.x, y, u.z).lerp(pile, st); g.position.copy(p); g.scale.setScalar(lerp(sc, 0.95, st)); g.rotation.set(t * 0.2 + i, t * 0.3, 0); });
  for (; d < bub.drops.count; d++) { M.compose(V(0, -99, 0), Q, V(1e-4, 1e-4, 1e-4)); bub.drops.setMatrixAt(d, M); } bub.drops.instanceMatrix.needsUpdate = true;
  bub.netM.opacity = 0.85 * net; bub.knotM.opacity = net; bub.filmM.opacity = 0.32 + 0.12 * net;
  bub.strand.visible = !!o.strand; const gk = o.grains || 0; bub.GP.forEach((p, i) => { const u = ((t * 0.25 * p.sp + p.ph) % 1) * gk; const base = V(Math.cos(1.2 + Math.PI / 2) * p.u * -1, 0, 0);
    const pos = V(-Math.sin(1.2) * p.u * 0.5, -1 + Math.cos(1.2) * p.u * 0.5 + 1.2 + u * 6, -3 + Math.sin(p.a) * 1.2 + Math.cos(p.a) * u * 2); M.compose(pos, Q, V(1, 1, 1).multiplyScalar(gk > 0.01 ? 1 : 1e-4)); bub.grains.setMatrixAt(i, M); }); bub.grains.instanceMatrix.needsUpdate = true; }
function bubShot(t, r = {}) { env(BUB, 0.8); return { scene: BUB, camera: MCAM, r: { exposure: 1.0, bloom: 0.3, ...r } }; }

// ======================= shots =======================
function kit(t, k = 0, r = {}) { L.sinkL && (L.sinkL.visible = true); env(KIT, 0.45 * (1 - k) + 0.05); uvMode(k); MOM.root.visible = true; restChick(); stream.m.visible = false; splash(0, 0); GERM.show(0); glowM.opacity = 0; saladGlow.visible = false;
  towel.visible = false; thermo.g.visible = false; fry.g.visible = false; steamAt(V(), 0, 0); L.ring.material.opacity = 0; ROW.forEach(R => { R.b.visible = false; R.g.visible = false; }); salad.visible = true; chick.visible = true;
  return { scene: KIT, camera: KCAM, r: { exposure: 1.0 + 0.25 * k, bloom: 0.3 + 0.5 * k, ...r } }; }
const X = 0.32;
const BOARD = new THREE.Object3D();
const momAt = (t, clip, from, o = {}) => { mom(t, clip, from, 1.0, { x: X, z: 0.0, ...o }); };
const FN = [
  // 0 HOOK: foam already over the rim and spilling down the pot (frame 1), steam, push-in
  (t, T) => { const o = kit5(t); momAt(t, 'stir', 0.5); live({ look: [0, -0.5], brow: 0.5, wide: 0.3 }, t, 1); FOAM.set(1.25 + 0.35 * smooth(t / T.dur), t); boilB.set(t, 1);
    const k = 1 - Math.pow(1 - Math.min(1, t / T.dur), 2); cam(KCAM, V(PT.x + 0.26, TOP + 0.46, PT.z + 0.72).lerp(V(PT.x + 0.2, TOP + 0.4, PT.z + 0.58), k).add(hand(t)), PT.clone().add(V(0, 0.13, 0)), 34, 0.03);
    o.r.dof = { focus: 0.5, aperture: 0.0015, maxblur: 0.008 }; return o; },
  // 1 plain water: clear bubbles rise and pop at the top
  (t, T) => { const o = bubShot(t); bubbles(t, { pop: 1, n: 16 }); cam(MCAM, V(2, 1, 16).lerp(V(1, 2, 13), smooth(t / T.dur)), V(0, 1.5, -2), 38, 0.02); return o; },
  // 2 pasta leaks starch: a spaghetti strand sheds white starch grains
  (t, T) => { const o = bubShot(t); bubbles(t, { n: 0, strand: 1, grains: 1 }); cam(MCAM, V(-3, 3, 13).lerp(V(-1.5, 2.5, 10), smooth(t / T.dur)), V(0, 1, -3), 38, -0.03); return o; },
  // 3 starch wraps every bubble in a skin (white net appears)
  (t, T) => { const o = bubShot(t); bubbles(t, { n: 10, net: smooth(range(t, 0.2, 1.2)) }); cam(MCAM, V(3, 1.5, 12).lerp(V(2, 1, 9), smooth(t / T.dur)), V(0, 0.5, -2), 38, 0.03); return o; },
  // 4 the bubbles can't pop, they pile into foam
  (t, T) => { const o = bubShot(t); bubbles(t, { n: 26, net: 1, stack: range(t, 0.1, 1.4) }); cam(MCAM, V(0, 2, 18).lerp(V(0, 1, 15), smooth(t / T.dur)), V(0, 0, -2), 40, 0); return o; },
  // 5 foam climbs and spills over -> incut: mom steps back
  (t, T) => { const h = T.dur * 0.55; if (t < h) { const o = kit5(t); momAt(t, 'stir', 1.5); live({ look: [0, -0.5] }, t, 2); FOAM.set(0.5 + 1.0 * smooth(t / h), t); boilB.set(t, 1);
      cam(KCAM, V(PT.x + 0.24, TOP + 0.42, PT.z + 0.66), PT.clone().add(V(0, 0.12, 0)), 34, 0.02); return o; }
    const a = t - h, o = kit5(t); momAt(a, 'back', 0.2); live({ look: [0, -0.4], brow: 0.7, wide: 0.15, o: 0.12 }, a, 3); FOAM.set(1.5, t); const hp = MOM.headPos();
    cam(KCAM, V(X + 0.3, hp.y - 0.12, 1.25), hp.clone().add(V(0, -0.2, 0.05)), 34, -0.03); o.r.dof = { focus: 1.1, aperture: 0.0012, maxblur: 0.006 }; return o; },
  // 6 the trick: mom lays a wooden spoon across the pot
  (t, T) => { const o = kit5(t); momAt(t, 'lay', 0.3); live({ look: [0, -0.5], smile: 0.3 }, t, 4); FOAM.set(0.9, t); boilB.set(t, 1); const k = smooth(range(t, 0.2, 0.9));
    SPOON.visible = true; SPOON.position.copy(PT).add(V(0.0, 0.03 + PH + 0.012 + 0.12 * (1 - k), 0.0)); SPOON.rotation.set(0, 0.35, 0.15 * (1 - k)); for (let i = 0; i < 3; i++) MOM.reach('r', SPOON.localToWorld(V(-0.15, 0.01, 0)));
    cam(KCAM, V(PT.x + 0.3, TOP + 0.62, PT.z + 0.62).lerp(V(PT.x + 0.24, TOP + 0.55, PT.z + 0.52), smooth(t / T.dur)).add(hand(t)), PT.clone().add(V(-0.02, 0.17, -0.04)), 34, 0.02); return o; },
  // 7 bubbles that touch the dry wood burst (close on the rim)
  (t, T) => { const o = kit5(t); MOM.root.visible = false; SPOON.visible = true; SPOON.position.copy(PT).add(V(0, 0.03 + PH + 0.012, 0)); SPOON.rotation.set(0, 0.35, 0);
    const d = V(Math.cos(0.35), 0, -Math.sin(0.35)); FOAM.set(1.02 + 0.03 * Math.sin(t * 3), t, (x, y, z) => { const dist = Math.abs(-x * d.z + z * d.x); return y > PH + 0.0 && dist < 0.02 + 0.01 * Math.sin(t * 9); }); boilB.set(t, 1);
    cam(KCAM, V(PT.x + 0.14, TOP + 0.48, PT.z + 0.32).lerp(V(PT.x + 0.11, TOP + 0.43, PT.z + 0.26), smooth(t / T.dur)), PT.clone().add(V(0, 0.18, 0)), 34, 0.03); return o; },
  // 8 better: turn the heat down, the foam sinks back
  (t, T) => { const o = kit5(t); MOM.root.visible = false; const k = smooth(range(t, 0.1, 0.8)); heat(1 - 0.7 * k); FOAM.set(1.0 - 0.75 * smooth(range(t, 0.5, 1.6)), t); boilB.set(t, 1);
    const up = smooth(range(t, 0.9, 1.7)); cam(KCAM, V(PT.x + 0.3, TOP + 0.5, PT.z + 0.62).lerp(V(PT.x + 0.2, TOP + 0.8, PT.z + 0.48), up).add(hand(t)), PT.clone().add(V(0.04, 0.09, 0.08)).lerp(PT.clone().add(V(0, 0.08, 0)), up), 34, 0.02); return o; },
  // 9 "leave it on full heat": knob back up, foam surges to the rim (loops to the spill)
  (t, T) => { const o = kit5(t); momAt(t, 'stir', 2.5); live({ look: [0, -0.5] }, t, 5); heat(0.3 + 0.7 * smooth(range(t, 0, 0.4))); FOAM.set(0.25 + 1.0 * smooth(range(t, 0.2, T.dur - 0.2)), t); boilB.set(t, 1);
    const k = smooth(t / T.dur); cam(KCAM, V(PT.x + 0.32, TOP + 0.52, PT.z + 0.86).lerp(V(PT.x + 0.26, TOP + 0.46, PT.z + 0.72), k).add(hand(t)), PT.clone().add(V(0, 0.13, 0)), 34, 0.03); return o; },
];
const INCUTS = { 5: [D(5) * 0.55] };
// growth rules (16 Dec): no shot over 2.5 s -> long beats get punch-in angle cuts every ~1.3 s (fov x0.76 on odd segments)
const PUNCH = BEATS.map(([a, b], i) => { const d = b - a, own = INCUTS[i] || []; if (d <= 2.5 || own.length) return []; const n = Math.ceil(d / 1.4) - 1; return Array.from({ length: n }, (_, k) => d * (k + 1) / (n + 1)); });
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [...(INCUTS[i] || []), ...PUNCH[i]], build: () => {
  const T = { dur: b - a }; let cur = null;
  return { get scene() { return cur.scene; }, get camera() { return cur.camera; }, update(lt) { cur = FN[i](lt, T);
    const seg = PUNCH[i].filter(c => lt >= c).length; if (seg % 2 === 1 && cur.camera.isPerspectiveCamera) { cur.camera.fov *= 0.76; cur.camera.updateProjectionMatrix(); }
    return cur.r; } }; } }));
window.__dbg = { MOM, KCAM, MCAM, THREE, CL, KIT, BUB };
