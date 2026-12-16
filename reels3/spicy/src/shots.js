// "Never Drink Water After Spicy Food" — AH CRICKET cooking Short #4 (realistic pipeline, 15 Dec).
// Sets (separate scenes): sunny KITCHEN with the real MakeHuman dad (Kimodo text-to-motion clips), a wet TONGUE macro world
// (papillae, capsaicin oil drops, the heat switch, water beads, casein strands), an X-RAY head (nerve pulse -> brain),
// and a CARD scene that shows photoreal Z-Image macro stills (bite, water, peppers, milk, gulp) with a slow push.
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
const L3 = (a, b, t) => a.clone().lerp(b, t);
let seedR = 1; const rnd = () => (seedR = (seedR * 16807) % 2147483647) / 2147483647;
const rngS = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const Wd = (w, lid, fb) => WORD[w + '@' + lid] ?? fb;
export const LABELS = [
  [-0.3, 2.2, 'WHY NOT WATER?', 58],   // hook question from frame 1 (growth rules)
  [Wd('ghost', 'l1', 0.6), B(1) - 0.05, '1,000,000 SCOVILLE', 54],
  [Wd('capsaicin', 'l7', B(6) + 1.6), B(7) - 0.05, 'CAPSAICIN = OIL', 64],
  [Wd('heat', 'l8', B(7) + 2.0), B(8) - 0.05, 'HEAT SWITCH: ON', 64],
  [Wd('burning', 'l9', B(8) + 1.6), B(9) - 0.05, 'FIRE?!', 96],
  [Wd('mix', 'l10', B(9) + 1.4), B(10) - 0.05, 'OIL ≠ WATER', 80],
  [Wd('casein', 'l12', B(11) + 1.7), B(12) - 0.05, 'CASEIN', 96],
];

// ---- Kimodo clips made for this reel (fallbacks keep the engine running until they land) ----
const BITE0 = +(QS.get('bite0') || 0.2), DRINK0 = +(QS.get('drink0') || 0.6);
const PO = (QS.get('po') || '0,0.08,0.03').split(',').map(Number), PR = (QS.get('pr') || '0,0,0').split(',').map(Number);
const WANT = { drink: 'kimodo/ck_drink', bite: 'kimodo/ck_bite', fan: 'kimodo/ck_fan', cough: 'kimodo/ck_cough', relief: 'kimodo/ck_relief', ask: 'kimodo/ck_ask' };
const FALL = { drink: 'kimodo/explain', bite: 'kimodo/scared', fan: 'kimodo/scared', cough: 'kimodo/scared', relief: 'kimodo/explain', ask: 'kimodo/explain' };
const CL = {};
for (const k in WANT) { const ok = await fetch(`./assets/lib/${WANT[k]}.bvh`, { method: 'HEAD' }).then(r => r.ok).catch(() => false); CL[k] = ok ? WANT[k] : FALL[k]; }
await loadCast(['real_dad'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = (n, rep, o = {}) => new THREE.MeshStandardMaterial({ map: tex(`./assets/ph/tex/${n}/Diffuse.jpg`, rep, true), normalMap: tex(`./assets/ph/tex/${n}/nor_gl.jpg`, rep),
  roughnessMap: tex(`./assets/ph/tex/${n}/Rough.jpg`, rep), ...o });
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const ctex = (c, rep = [1, 1], srgb = true) => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const sh = o => { o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
// height canvas -> tangent-space normal map
function normalFrom(hc, k = 2) { const w = hc.width, h = hc.height, src = hc.getContext('2d').getImageData(0, 0, w, h).data; const [c, x] = canvas(w, h); const im = x.createImageData(w, h);
  const H = (i, j) => src[(((j + h) % h) * w + ((i + w) % w)) * 4] / 255;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const dx = (H(i + 1, j) - H(i - 1, j)) * k, dy = (H(i, j + 1) - H(i, j - 1)) * k, n = Math.hypot(dx, dy, 1), o = (j * w + i) * 4;
    im.data[o] = (-dx / n * 0.5 + 0.5) * 255; im.data[o + 1] = (dy / n * 0.5 + 0.5) * 255; im.data[o + 2] = (1 / n * 0.5 + 0.5) * 255; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); return c; }
const newScene = (bg) => { const s = new THREE.Scene(); s.userData.sky = new THREE.Object3D(); s.background = new THREE.Color(bg); return s; };
let ENV = null;
function env(s, k = 1) { if (!s.environment && window.__R) { if (!ENV) ENV = new THREE.PMREMGenerator(window.__R).fromScene(new RoomEnvironment(), 0.04).texture; s.environment = ENV; s.environmentIntensity = k; } }

// ======================= KITCHEN =======================
const KIT = newScene(0xdfe8ee);
const TOP = 0.92, BACKZ = -1.25;
{ const s = KIT;
  // floor
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(6, 5), pbr('laminate_floor_02', 3, { roughness: 0.55 })); fl.rotation.x = -Math.PI / 2; fl.position.z = 0.5; fl.receiveShadow = true; s.add(fl);
  // back wall: subway tiles (with a real normal map) up to 1.6 m, warm white paint above, window over the back counter
  const [tc, tx] = canvas(512, 512), [hc, hx] = canvas(512, 512); tx.fillStyle = '#c9cfd1'; tx.fillRect(0, 0, 512, 512); hx.fillStyle = '#000'; hx.fillRect(0, 0, 512, 512);
  const r = rngS(5);
  for (let row = 0; row < 8; row++) for (let col = -1; col < 5; col++) { const x = col * 128 + (row % 2) * 64, y = row * 64, v = 238 + Math.floor(r() * 12);
    tx.fillStyle = `rgb(${v},${v + 1},${v + 2})`; tx.beginPath(); tx.roundRect(x + 3, y + 3, 122, 58, 6); tx.fill();
    const g = hx.createLinearGradient(0, y, 0, y + 64); g.addColorStop(0, '#888'); g.addColorStop(0.12, '#fff'); g.addColorStop(0.88, '#fff'); g.addColorStop(1, '#888'); hx.fillStyle = g; hx.beginPath(); hx.roundRect(x + 3, y + 3, 122, 58, 8); hx.fill(); }
  const tileM = new THREE.MeshPhysicalMaterial({ map: ctex(tc, [5, 2.6]), normalMap: ctex(normalFrom(hc, 3), [5, 2.6], false), roughness: 0.18, clearcoat: 0.6, clearcoatRoughness: 0.15 });
  const paintM = std(0xf1ebe1, { roughness: 0.92 });
  const wall = (w, h, x, y, m) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, BACKZ); o.receiveShadow = true; s.add(o); return o; };
  const WX0 = -1.45, WX1 = -0.35, WY0 = 1.05, WY1 = 2.15;   // window opening
  tileM.map.offset.set(0, 0); wall(1.55, 0.68, -2.225, 1.26, tileM); wall(2.85, 0.68, 1.075, 1.26, tileM); wall(1.1, 0.13, -0.9, 0.985, tileM);
  wall(6, 0.95, 0, 0.475, paintM); wall(1.55, 1.1, -2.225, 2.15, paintM); wall(2.85, 1.1, 1.075, 2.15, paintM); wall(1.1, 0.55, -0.9, 2.425, paintM);
  // view outside: bright garden morning (soft, slightly overexposed like a real window)
  { const [c, x] = canvas(1024, 1024); const g = x.createLinearGradient(0, 0, 0, 1024); g.addColorStop(0, '#bfe0ff'); g.addColorStop(0.55, '#e9f4ff'); g.addColorStop(0.62, '#cfe3c2'); g.addColorStop(1, '#7fa865'); x.fillStyle = g; x.fillRect(0, 0, 1024, 1024);
    const q = rngS(9); for (let i = 0; i < 70; i++) { x.fillStyle = `rgba(${60 + q() * 50},${110 + q() * 60},${50 + q() * 40},${0.35 + q() * 0.4})`; x.beginPath(); x.arc(q() * 1024, 560 + q() * 300, 40 + q() * 110, 0, 7); x.fill(); }
    x.filter = 'blur(6px)'; x.drawImage(c, 0, 0); x.filter = 'none';
    const out = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ map: ctex(c), toneMapped: false, color: new THREE.Color(1.15, 1.15, 1.15) })); out.position.set(-0.9, 1.6, BACKZ - 1.2); s.add(out); }
  const frM = std(0xffffff, { roughness: 0.35 });
  for (const [w, h, x, y] of [[1.16, 0.06, -0.9, WY0], [1.16, 0.06, -0.9, WY1], [0.06, 1.16, WX0, 1.6], [0.06, 1.16, WX1, 1.6], [0.035, 1.1, -0.9, 1.6], [1.1, 0.035, -0.9, 1.75]]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.08), frM); m.position.set(x, y, BACKZ); m.castShadow = true; s.add(m); }
  const sill = new THREE.Mesh(new RoundedBoxGeometry(1.25, 0.04, 0.16, 2, 0.01), frM); sill.position.set(-0.9, WY0 - 0.03, BACKZ + 0.07); s.add(sh(sill));
  // back counter: sage cabinets, oak top, brass bar handles
  const cabM = new THREE.MeshPhysicalMaterial({ color: 0x8ea58c, roughness: 0.5, clearcoat: 0.3 }), brass = std(0xc9a24f, { metalness: 1, roughness: 0.28 });
  const oak = pbr('oak_veneer_01', 1.5, { roughness: 0.42, color: 0xd9b48c });
  for (let i = 0; i < 8; i++) { const x = -2.6 + i * 0.62 + 0.31; const d = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.78, 0.04, 2, 0.008), cabM); d.position.set(x, 0.47, BACKZ + 0.6); s.add(sh(d));
    const p = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.62, 0.01, 2, 0.004), cabM); p.position.set(x, 0.47, BACKZ + 0.622); s.add(p);
    const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, 0.12, 4, 8), brass); hd.rotation.z = Math.PI / 2; hd.position.set(x, 0.8, BACKZ + 0.65); s.add(hd); }
  const kick = new THREE.Mesh(new THREE.BoxGeometry(5, 0.08, 0.04), std(0x2c2f2b)); kick.position.set(0, 0.04, BACKZ + 0.55); s.add(kick);
  const top = new THREE.Mesh(new RoundedBoxGeometry(5.2, 0.045, 0.66, 2, 0.01), oak); top.position.set(0, TOP - 0.022, BACKZ + 0.33); s.add(sh(top));
  // sink (steel bowl) under the window + tap
  const steel = std(0xd7dbe0, { metalness: 1, roughness: 0.22 });
  const sink = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.01, 0.42), std(0x7d8389, { metalness: 1, roughness: 0.35 })); sink.position.set(-0.9, TOP + 0.002, BACKZ + 0.32); s.add(sink);
  const tap = new THREE.Group(); const tp = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.012, 10, 24, Math.PI), steel); tp.position.y = 0.2; tap.add(tp);
  const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.02, 0.2, 14), steel); tb.position.set(0.12, 0.1, 0); tap.add(tb); tap.rotation.y = Math.PI / 2; tap.position.set(-0.9, TOP, BACKZ + 0.08); s.add(sh(tap));
  // open shelf with jars + plants on the right
  const shelf = new THREE.Mesh(new RoundedBoxGeometry(1.5, 0.04, 0.24, 2, 0.008), oak); shelf.position.set(0.85, 1.72, BACKZ + 0.12); s.add(sh(shelf));
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xe8f2f2, roughness: 0.05, transparent: true, opacity: 0.35, clearcoat: 1 });
  const fills = [0xd9a54a, 0xb8442a, 0xe7dcc4, 0x6d4c2e, 0xd9cc9b];
  for (let i = 0; i < 5; i++) { const x = 0.25 + i * 0.26, hgt = 0.16 + (i % 2) * 0.06; const j = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, hgt, 24), glassM); j.position.set(x, 1.74 + hgt / 2, BACKZ + 0.12); s.add(j);
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, hgt * 0.7, 20), std(fills[i], { roughness: 0.8 })); f.position.set(x, 1.74 + hgt * 0.36, BACKZ + 0.12); s.add(f);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.058, 0.025, 24), std(0x2a2a2a, { roughness: 0.4 })); l.position.set(x, 1.74 + hgt + 0.012, BACKZ + 0.12); s.add(l); }
  const pot = (x, y, z, k = 1) => { const g = new THREE.Group(); const p = new THREE.Mesh(new THREE.CylinderGeometry(0.07 * k, 0.055 * k, 0.12 * k, 20), std(0xc9714a, { roughness: 0.85 })); p.position.y = 0.06 * k; g.add(p);
    const lm = std(0x3f7d3a, { roughness: 0.6, side: THREE.DoubleSide }); const q = rngS(x * 100 | 0 + 7);
    for (let i = 0; i < 16; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.05 * k, 8, 6), lm); lf.scale.set(0.45, 1.2, 0.18); const a = q() * 6.28, rr = 0.03 * k + q() * 0.03 * k;
      lf.position.set(Math.cos(a) * rr, 0.14 * k + q() * 0.12 * k, Math.sin(a) * rr); lf.rotation.set((q() - 0.5) * 0.8, a, (q() - 0.5) * 1.2); g.add(lf); }
    g.position.set(x, y, z); s.add(sh(g)); return g; };
  pot(-1.25, WY0 - 0.01, BACKZ + 0.08, 1.1); pot(1.75, 1.74, BACKZ + 0.12, 1); pot(-0.5, WY0 - 0.01, BACKZ + 0.08, 0.8);
  // cooker hob on the right of the back counter + a pot
  const hob = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.008, 0.5), new THREE.MeshPhysicalMaterial({ color: 0x0b0b0d, roughness: 0.1, clearcoat: 1 })); hob.position.set(1.0, TOP + 0.004, BACKZ + 0.33); s.add(hob);
  const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.12, 0.14, 32, 1, true), std(0xb8bec4, { metalness: 1, roughness: 0.3, side: THREE.DoubleSide })); pan.position.set(1.12, TOP + 0.08, BACKZ + 0.35); s.add(sh(pan));
  // pendant lamp over the island
  const pend = new THREE.Group(); const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.7, 6), std(0x111111)); cord.position.y = 0.42; pend.add(cord);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.17, 32, 16, 0, 6.29, 0, 1.25), std(0x1d2422, { metalness: 0.6, roughness: 0.35, side: THREE.DoubleSide })); dome.position.y = 0.05; pend.add(dome);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff0d0 })); bulb.position.y = -0.01; pend.add(bulb);
  pend.position.set(0.0, 1.98, 0.75); s.add(pend);
  const pl = new THREE.PointLight(0xffd9a8, 0.9, 3.5, 2); pl.position.set(0, 1.9, 0.75); s.add(pl);
  // island (white base, thick oak top) between the dad and the camera
  const isl = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.86, 0.66, 2, 0.01), std(0xf3f1ec, { roughness: 0.5 })); isl.position.set(0, 0.43, 0.68); s.add(sh(isl));
  const itop = new THREE.Mesh(new RoundedBoxGeometry(1.85, 0.06, 0.78, 3, 0.012), oak); itop.position.set(0, TOP - 0.03, 0.66); s.add(sh(itop));
  // lights: sun through the window (rim + floor patch), soft front key, sky fill
  const sun = new THREE.DirectionalLight(0xfff0d8, 3.2); sun.position.set(-1.6, 3.2, -3.6); sun.target.position.set(0.2, 0.9, 0.4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 12 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; s.add(sun, sun.target);
  const key = new THREE.SpotLight(0xfff6ec, 9, 8, 0.6, 0.8, 1.4); key.position.set(1.3, 2.3, 2.3); key.target.position.set(0, 1.4, -0.1); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.bias = -0.0006; s.add(key, key.target);
  const fill = new THREE.DirectionalLight(0xdfeaff, 0.7); fill.position.set(-2, 1.6, 2.5); s.add(fill);
  s.add(new THREE.HemisphereLight(0xeaf3ff, 0x9a8366, 0.9));
  KIT.userData.key = key;
}
// --- island props: cutting board + peppers + knife, glass of water, milk bottle ---
function pepper(seed = 1, s = 1, color = 0xc8180c) {   // wrinkled ghost pepper: lathe pod + noise wrinkles, glossy skin, green cap
  const q = rngS(seed * 31 + 3); const pts = [];
  for (let i = 0; i <= 24; i++) { const u = i / 24; const r = (u < 0.15 ? Math.sin(u / 0.15 * Math.PI / 2) : 1) * (0.018 * (1 - Math.pow(u, 1.6) * 0.92)) * (u > 0.96 ? (1 - u) / 0.04 : 1); pts.push(new THREE.Vector2(r, -u * 0.07)); }
  const g = new THREE.LatheGeometry(pts, 64); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
    const w = 1 + 0.09 * Math.sin(a * 4 + y * 70 + seed) + 0.04 * Math.sin(a * 7 - y * 110) + 0.02 * Math.sin(y * 180 + a * 2);
    p.setXYZ(i, x * w, y, z * w + Math.sin(y * 30 + seed) * 0.004 * (-y / 0.07)); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.3, sheenColor: new THREE.Color(1, 0.4, 0.3) }));
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.0095, 20, 12), std(0x2f5a1c, { roughness: 0.55 })); cap.scale.y = 0.5; cap.position.y = 0.0; m.add(cap);
  const sc = new THREE.CatmullRomCurve3([V(0, 0, 0), V(0.002, 0.008, 0), V(0.008, 0.016, 0), V(0.016, 0.02, 0)]);
  const st = new THREE.Mesh(new THREE.TubeGeometry(sc, 12, 0.0018, 6), std(0x5d7f2c, { roughness: 0.6 })); m.add(st);
  const o = new THREE.Group(); m.rotation.z = Math.PI / 2; o.add(m); o.scale.setScalar(s); return sh(o); }
const props = new THREE.Group(); KIT.add(props);
const BOARD = V(0.33, TOP + 0.011, 0.5);
{ const bd = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.024, 0.28, 3, 0.008), pbr('oak_veneer_01', 0.6, { color: 0xc89a6a, roughness: 0.5 })); bd.position.copy(BOARD); props.add(sh(bd));
  for (let i = 0; i < 4; i++) { const pp = pepper(i + 1, 1.1); pp.position.set(BOARD.x - 0.1 + i * 0.06, BOARD.y + 0.03, BOARD.z - 0.05 + (i % 2) * 0.07); pp.rotation.y = 0.6 * i - 0.8; props.add(pp); }
  const k = new THREE.Group(); const blade = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.002, 0.04), std(0xe8edf2, { metalness: 1, roughness: 0.12 })); k.add(blade);
  const hd = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.09, 4, 10), std(0x1d1f22, { roughness: 0.4 })); hd.rotation.z = Math.PI / 2; hd.position.x = 0.15; k.add(hd); k.position.set(BOARD.x + 0.02, BOARD.y + 0.016, BOARD.z + 0.1); k.rotation.y = 0.2; props.add(sh(k)); }
const glassW = (() => { const g = new THREE.Group();
  const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.032, 0.15, 32, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xf4fbff, roughness: 0.03, transparent: true, opacity: 0.45, clearcoat: 1, side: THREE.DoubleSide, envMapIntensity: 2 })); gl.position.y = 0.075; g.add(gl);
  const bt = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.032, 0.012, 32), new THREE.MeshPhysicalMaterial({ color: 0xdff2ff, roughness: 0.05, transparent: true, opacity: 0.5 })); bt.position.y = 0.006; g.add(bt);
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.031, 0.11, 32), new THREE.MeshPhysicalMaterial({ color: 0xbfe6ff, roughness: 0.02, transparent: true, opacity: 0.35, clearcoat: 1 })); w.position.y = 0.065; g.add(w);
  g.position.set(-0.36, TOP, 0.55); props.add(g); return g; })();
const milk = (() => { const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(new THREE.Vector2(u < 0.62 ? 0.042 : lerp(0.042, 0.016, smooth((u - 0.62) / 0.3)), u * 0.24)); }
  const b = new THREE.Mesh(new THREE.LatheGeometry(pts, 36), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.25, clearcoat: 1, sheen: 0.2 })); g.add(b);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.02, 20), std(0x2f6bd1, { roughness: 0.4 })); cap.position.y = 0.245; g.add(cap);
  const lb = new THREE.Mesh(new THREE.CylinderGeometry(0.0425, 0.0425, 0.07, 36, 1, true), std(0x3c7be0, { roughness: 0.5 })); lb.position.y = 0.08; g.add(lb);
  g.position.set(-0.62, TOP, 0.72); props.add(sh(g)); return g; })();

const milkG = (() => { const g = glassW.clone(true); g.children[2].material = new THREE.MeshPhysicalMaterial({ color: 0xfbfaf6, roughness: 0.3, clearcoat: 0.6, sheen: 0.3 }); g.position.set(-0.5, TOP, 0.5); props.add(g); return g; })();
milkG.visible = false;
const bitePep = pepper(9, 1.2); bitePep.visible = false; KIT.add(bitePep);
// --- the real dad (Kimodo motion), behind the island facing the camera ---
const DAD = makeReal({ who: 'real_dad', idle: [0.5, 0.3], iris: 0x3a2a1a }); KIT.add(DAD.root);
const DADZ = 0.02;
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
function live(f, t, seed = 1) {   // eye darts + blinks + brow twitches on top of the acted face
  const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed);
  const dart = Math.floor(t * 1.4 + seed) % 3, lk = f.look || [0, 0];
  DAD.setFace({ ...f, look: [lk[0] + (dart - 1) * 0.05, lk[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08, blink: Math.max(f.blink || 0, blinkAt((t + seed * 0.37) % 2.7, [2.3])) });
}
function heat(h) {   // red flushed, sweaty skin (h 0..1)
  const m = DAD.M.skin; if (!m) return; m.color.setRGB(1, 1 - 0.26 * h, 1 - 0.3 * h); m.clearcoat = 0.06 + 0.2 * h; m.clearcoatRoughness = 0.35 - 0.1 * h; m.roughness = 0.62 - 0.08 * h; }
function dad(t, clip, from, speed = 1, o = {}) { DAD.root.visible = true; DAD.tick(t); DAD.root.position.set(o.x ?? 0, 0, o.z ?? DADZ); DAD.root.rotation.set(0, o.ry ?? 0, 0);
  DAD.setPose({ clip: CL[clip], from, speed, neck: o.neck, head: o.head, spine: o.spine }); }
// a prop held in the right hand: follows the hand bone each frame (offset/rotation in hand space; ?ho=x,y,z&hr=x,y,z to tune)
const HO = (QS.get('ho') || '0,0.06,-0.06').split(',').map(Number), HR = (QS.get('hr') || '0,0,1.5708').split(',').map(Number);
const FC = (QS.get('fc') || '1.1,0,0').split(',').map(Number);
function grip(k = 1, c = FC) { const f = DAD.B.RightHandFinger1; if (!f) return; f.rotateX(c[0] * k); f.rotateY(c[1] * k); f.rotateZ(c[2] * k); f.updateMatrixWorld(true); }
function inHand(obj, o = HO, r = HR) { const hb = DAD.B.RightHand; grip(); DAD.root.updateMatrixWorld(true); hb.updateMatrixWorld(true);
  const q = hb.getWorldQuaternion(new THREE.Quaternion()); if (obj.parent !== KIT) KIT.attach(obj);
  obj.position.copy(hb.localToWorld(V(...o).divideScalar(hb.getWorldScale(V()).x))); obj.quaternion.copy(q).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...r))); }
const restGlass = () => { glassW.position.set(-0.36, TOP, 0.55); glassW.quaternion.identity(); milkG.position.set(-0.5, TOP, 0.5); milkG.quaternion.identity(); bitePep.visible = false; };
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.006 * k, Math.sin(t * 1.9 + 1) * 0.004 * k, Math.sin(t * 0.7) * 0.003 * k);
const KCAM = new THREE.PerspectiveCamera(34, 720 / 1280, 0.02, 60);
function cam(C, pos, look, fov = 34, roll = 0) { C.fov = fov; C.position.copy(pos); C.up.set(Math.sin(roll), Math.cos(roll), 0); C.lookAt(look); C.updateProjectionMatrix(); }
const shakeV = (t, a) => V(Math.sin(t * 61) * a, Math.sin(t * 47 + 1) * a, 0);

// ======================= TONGUE MACRO (1 unit = about 1 mm) =======================
const TNG = newScene(0x1a0306);
TNG.fog = new THREE.FogExp2(0x2a0508, 0.045);
const PAP = [];   // papillae: {x, z, h, heat}
const tongue = (() => { const s = TNG;
  const [hc, hx] = canvas(512, 512); hx.fillStyle = '#808080'; hx.fillRect(0, 0, 512, 512); const q = rngS(4);
  for (let i = 0; i < 2600; i++) { hx.fillStyle = `rgba(${q() < 0.5 ? 255 : 0},${q() < 0.5 ? 255 : 0},${q() < 0.5 ? 255 : 0},0.06)`; hx.beginPath(); hx.arc(q() * 512, q() * 512, 2 + q() * 7, 0, 7); hx.fill(); }
  const nrm = ctex(normalFrom(hc, 4), [8, 8], false);
  const geo = new THREE.PlaneGeometry(60, 60, 160, 160); geo.rotateX(-Math.PI / 2); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, Math.sin(x * 0.18) * 0.35 + Math.sin(z * 0.13 + 1) * 0.4 - Math.exp(-x * x / 3) * 0.6); }
  geo.computeVertexNormals();
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xd8707a, roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.18, normalMap: nrm, normalScale: new THREE.Vector2(0.6, 0.6), sheen: 0.6, sheenColor: new THREE.Color(1, 0.6, 0.6) });
  const m = new THREE.Mesh(geo, skin); m.receiveShadow = true; s.add(m);
  // papillae: rounded mushroom bumps (instanced), each gets its own colour so the burn can spread bump by bump
  const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push(new THREE.Vector2(Math.max(0.001, 0.5 * Math.pow(Math.sin(Math.acos(clamp(u * 2 - 1, -1, 1))), 0.7)), u)); }
  const pg = new THREE.LatheGeometry(pts, 24); pg.computeVertexNormals();
  const pm = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.55, clearcoat: 0.55, clearcoatRoughness: 0.28, normalMap: nrm, normalScale: new THREE.Vector2(0.3, 0.3), sheen: 0.5, sheenColor: new THREE.Color(1, 0.7, 0.7) });
  const N = 3200, im = new THREE.InstancedMesh(pg, pm, N); im.castShadow = im.receiveShadow = true; const M = new THREE.Matrix4(); let n = 0;
  for (let gx = -30; gx <= 30 && n < N; gx++) for (let gz = -25; gz <= 18 && n < N; gz++) { const x = gx * 0.78 + (q() - 0.5) * 0.35 + (gz % 2) * 0.39, z = gz * 0.78 + (q() - 0.5) * 0.35;
    const y = Math.sin(x * 0.18) * 0.35 + Math.sin(z * 0.13 + 1) * 0.4 - Math.exp(-x * x / 3) * 0.6, hgt = 0.38 + q() * 0.32, wd = 0.85 + q() * 0.3;
    M.compose(V(x, y - 0.05, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((q() - 0.5) * 0.3, q() * 6, (q() - 0.5) * 0.3)), V(wd, hgt, wd)); im.setMatrixAt(n, M);
    const vv = 0.88 + q() * 0.2; PAP.push({ x, y, z, h: hgt * 1.0 + y - 0.05, i: n, v: vv }); im.setColorAt(n, new THREE.Color(0xe58a92).multiplyScalar(vv)); n++; }
  im.count = n; s.add(im);
  // light: wet white key from above-front, pink rim, warm under-glow (the burn), fog for macro depth
  const key = new THREE.SpotLight(0xfff4f0, 60, 40, 0.7, 0.6, 1.2); key.position.set(4, 14, 12); key.target.position.set(0, 0, -2); key.castShadow = true; key.shadow.mapSize.set(1536, 1536); key.shadow.bias = -0.0005; s.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xff8a9a, 1.4); rim.position.set(-6, 4, -10); s.add(rim);
  s.add(new THREE.HemisphereLight(0xffd0d8, 0x400810, 0.7));
  const glow = new THREE.PointLight(0xff4a10, 0, 14, 1.6); glow.position.set(0, 1.5, 0); s.add(glow);
  return { im, glow, key, base: new THREE.Color(0xe58a92), hot: new THREE.Color(0xff3a12) }; })();
const surfY = (x, z) => Math.sin(x * 0.18) * 0.35 + Math.sin(z * 0.13 + 1) * 0.4 - Math.exp(-x * x / 3) * 0.6;
const nearest = (x, z) => PAP.reduce((b, p) => { const d = (p.x - x) ** 2 + (p.z - z) ** 2; return d < b.d ? { d, p } : b; }, { d: 1e9, p: null }).p;
const _c = new THREE.Color();
function burn(fn, pulse = 0) {   // fn(p) -> 0..1 heat per papilla
  let tot = 0; for (const p of PAP) { const h = clamp(fn(p)); tot += h; _c.copy(tongue.base).multiplyScalar(p.v).lerp(tongue.hot, h); if (h > 0.01) _c.multiplyScalar(1 + h * (0.6 + pulse * 0.4)); tongue.im.setColorAt(p.i, _c); }
  tongue.im.instanceColor.needsUpdate = true; tongue.glow.intensity = Math.min(1, tot / 80) * 16 * (1 + pulse * 0.3); }
// capsaicin oil drops (glossy orange), water drops (clear blue), casein strands (milky white)
const oilM = new THREE.MeshPhysicalMaterial({ color: 0xff8a12, emissive: 0x6a1c00, roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.03, transparent: true, opacity: 0.92 });
const waterM = new THREE.MeshPhysicalMaterial({ color: 0xd8f0ff, roughness: 0.0, metalness: 0.1, clearcoat: 1, transparent: true, opacity: 0.3, specularIntensity: 1, envMapIntensity: 2.5 });
const OIL = [], WAT = [];
{ const q = rngS(77); for (let i = 0; i < 70; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 16), oilM); m.castShadow = true; m.visible = false; TNG.add(m);
    const a = q() * 6.28, r = Math.sqrt(q()) * 9; OIL.push({ m, x: Math.cos(a) * r, z: Math.sin(a) * r * 0.9 - 1, t0: q() * 1.3, s: 0.7 + q() * 0.6, a: q() * 6.28 }); }
  for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), waterM); m.visible = false; TNG.add(m); WAT.push({ m, x: (q() - 0.5) * 10, z: (q() - 0.5) * 8 - 1, t0: q() * 1.0, dir: q() * 6.28, s: 0.7 + q() * 0.6 }); } }
for (const o of OIL) { const p = nearest(o.x, o.z); o.x = p.x + (Math.cos(o.a) * 0.2); o.z = p.z + Math.sin(o.a) * 0.2; o.top = p.h + 0.12; }
// heat switch on the hero papilla: a ring gate with 5 petals that spring open, glowing core, pulse down a nerve
const HERO = nearest(0.4, 1.2);
const gate = (() => { const g = new THREE.Group(); g.position.set(HERO.x, HERO.h - 0.02, HERO.z);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.05, 12, 32), new THREE.MeshPhysicalMaterial({ color: 0x7a5cff, emissive: 0x2a1a80, roughness: 0.25, clearcoat: 1 })); ring.rotation.x = Math.PI / 2; g.add(ring);
  const pet = []; for (let i = 0; i < 5; i++) { const pv = new THREE.Group(); pv.rotation.y = i / 5 * 6.283; const p = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 10), ring.material); p.scale.set(1, 0.4, 1.4); p.position.z = 0.12; pv.add(p); g.add(pv); pet.push(pv); }
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: 0xff5a1a, toneMapped: false })); core.position.y = 0.02; g.add(core);
  const cl = new THREE.PointLight(0xff5020, 0, 4, 2); cl.position.y = 0.3; g.add(cl);
  // nerve below the papilla, seen through the semi-clear surface as a glowing thread running away under the tongue
  const curve = new THREE.CatmullRomCurve3([V(0, 0, 0), V(0.1, -0.6, 0.1), V(1.5, -0.9, -1.5), V(4, -0.8, -6), V(7, -0.7, -14)]);
  const nerve = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, 0.06, 8), new THREE.MeshBasicMaterial({ color: 0xffd080, transparent: true, opacity: 0, toneMapped: false })); g.add(nerve);
  const spark = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff0b0, toneMapped: false })); spark.visible = false; g.add(spark);
  TNG.add(g);
  return { g, pet, core, cl, nerve, spark, curve, set(open, pulse) { pet.forEach(pv => pv.children[0].position.z = 0.12 + open * 0.16, pet.forEach(pv => pv.rotation.x = 0));
      pet.forEach(pv => { pv.children[0].rotation.x = -open * 0.9; }); core.scale.setScalar(0.3 + open * 0.9); core.visible = open > 0.02; g.visible = open > 0.02; cl.intensity = open * 8;
      nerve.material.opacity = open * 0.85; spark.visible = pulse >= 0 && pulse <= 1; if (spark.visible) spark.position.copy(curve.getPoint(pulse)); } }; })();
// casein strands: helix tubes that wrap an oil drop (grow), then lift away carrying it
const CAS = [];
{ const cm = new THREE.MeshPhysicalMaterial({ color: 0xfffaf2, emissive: 0x5a5650, roughness: 0.3, clearcoat: 1, transparent: true, opacity: 0.95 });
  for (let i = 0; i < 26; i++) { const pts = []; const k = 1.5 + (i % 3) * 0.4; for (let j = 0; j <= 60; j++) { const u = j / 60, a = u * 6.28 * k + i; pts.push(V(Math.cos(a) * 0.42, (u - 0.5) * 0.7, Math.sin(a) * 0.42)); }
    const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.05, 8); const m = new THREE.Mesh(geo, cm);
    const shell = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xfffdf8, emissive: 0x3a3836, roughness: 0.35, clearcoat: 1, transparent: true, opacity: 0.8, depthWrite: false })); m.add(shell); m.userData.shell = shell; m.visible = false; m.rotation.set(i * 0.7, i * 1.3, 0); TNG.add(m); CAS.push(m); } }
const MCAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.05, 200);
function oilShow(t, k = 1, o = {}) {   // rain + stick (t = time since the rain started)
  OIL.forEach((d, i) => { const a = t - d.t0 * (o.spread ?? 1); d.m.visible = a > 0 && i < (o.n ?? 70) * k;
    if (!d.m.visible) return; const fall = clamp(1 - a / 0.45), land = range(a, 0.45, 0.25);
    d.m.position.set(d.x, d.top + fall * fall * 14, d.z); const sq = land > 0 ? 1 - 0.45 * Math.sin(land * Math.PI) * (1 - land) - 0.25 * land : 1;
    d.m.scale.set(d.s * (2 - sq), d.s * sq * (fall > 0 ? 1.4 : 1), d.s * (2 - sq)); }); }

// ======================= X-RAY HEAD =======================
const XR = newScene(0x050a14);
const XDAD = makeReal({ who: 'real_dad', idle: [0.5, 0.3] }); XR.add(XDAD.root); XDAD.xray(0x7fe8ff);
XR.add(new THREE.HemisphereLight(0x88aaff, 0x101020, 1.0));
const brain = (() => { const geo = new THREE.IcosahedronGeometry(0.056, 40); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const v = V(p.getX(i), p.getY(i), p.getZ(i)); const n = v.clone().normalize(); const f = 1 + 0.06 * Math.sin(n.x * 22 + Math.sin(n.y * 14) * 2) * Math.sin(n.z * 19 + n.y * 11) - 0.12 * Math.exp(-n.x * n.x * 400);
    v.multiplyScalar(f); v.z *= 1.25; v.y *= 0.85; p.setXYZ(i, v.x, v.y, v.z); } geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf2a2b0, emissive: 0xff6a7a, emissiveIntensity: 0.3, roughness: 0.5 })); XR.add(m);
  const fire = new THREE.PointLight(0xff5a10, 0, 1.2, 2); m.add(fire); return { m, fire }; })();
const xNerve = (() => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xffd060, toneMapped: false, transparent: true, opacity: 0.9 })); XR.add(m);
  const sp = new THREE.Mesh(new THREE.SphereGeometry(0.008, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); XR.add(sp); return { m, sp }; })();
const XKEY = new THREE.PointLight(0x9fd8ff, 2, 3, 1.5); XR.add(XKEY);
// flames inside the brain (camera-facing additive sprites)
const FL = []; { const [c, x] = canvas(128, 128); const g = x.createRadialGradient(64, 70, 4, 64, 64, 60); g.addColorStop(0, 'rgba(255,240,180,1)'); g.addColorStop(0.35, 'rgba(255,140,30,0.8)'); g.addColorStop(1, 'rgba(255,40,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const ft = ctex(c); for (let i = 0; i < 16; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: ft, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false })); s.visible = false; XR.add(s); FL.push(s); } }

// ======================= CARD (photoreal Z-Image stills) =======================
const CARD = newScene(0x000000);
const AI = {}; for (const n of ['bite', 'water', 'peppers', 'milk', 'gulp']) { const t = TL.load(`./assets/ai/${n}.png`, undefined, undefined, () => {}); t.colorSpace = THREE.SRGBColorSpace; AI[n] = t; }
const card = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ toneMapped: false })); CARD.add(card);
const CCAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.01, 10);
function photo(name, t, dur, o = {}) {
  const k = smooth(t / dur), z = lerp(o.z0 ?? 1.0, o.z1 ?? 1.1, k);
  CCAM.fov = 40; CCAM.position.set(0, 0, 0); CCAM.lookAt(0, 0, -1); CCAM.updateProjectionMatrix();
  const d = 0.5, h = 2 * d * Math.tan(THREE.MathUtils.degToRad(20)), w = h * 720 / 1280;
  card.position.set(lerp(o.x0 ?? 0, o.x1 ?? 0, k) * w, lerp(o.y0 ?? 0, o.y1 ?? 0, k) * h, -d).add(hand(t, 0.3)).add(o.shake ? shakeV(t, o.shake * Math.exp(-t * 4)) : V());
  card.scale.set(w * z, h * z, 1); card.material.map = AI[name]; card.material.color.setScalar(o.bright ?? 1); card.material.needsUpdate = true;
  return { scene: CARD, camera: CCAM, r: { exposure: 1.0, bloom: 0.2 } }; }

// ======================= shots =======================
// each returns {scene, camera, r}
function kit(t, r = {}) { env(KIT, 0.55); DAD.root.visible = true; heat(0); restGlass(); milkG.visible = false; milk.visible = true; return { scene: KIT, camera: KCAM, r: { exposure: 1.05, bloom: 0.25, ...r } }; }
function mac(t, r = {}) { env(TNG, 0.4); for (const o of OIL) o.m.visible = false; for (const w of WAT) w.m.visible = false; for (const c of CAS) c.visible = false; gate.set(0, -1); burn(() => 0);
  return { scene: TNG, camera: MCAM, r: { exposure: 1.0, bloom: 0.45, ...r } }; }
const FN = [
  // 0 HOOK: photoreal bite macro (push in) -> his face freezes (3D, in-shot cut)
  (t, T) => { const o = kit(t); DAD.root.visible = true; DAD.tick(t); DAD.root.position.set(0, 0, DADZ); DAD.root.rotation.set(0, 0, 0); DAD.setPose({ clip: CL.ask, from: 0.0, speed: 0.3 });
    if (t < 1.0) { const fz = smooth(range(t, 0.45, 0.12)), chew = 0.22 + 0.2 * Math.sin(t * 13); heat(0.3 * fz); live({ jaw: chew * (1 - fz) + 0.15 * fz, wide: fz, brow: 0.9 * fz, look: [0, 0.05] }, t, 2);
      const hp = DAD.headPos(); cam(KCAM, hp.clone().add(V(0.05, -0.035, 0.6 - t * 0.1)).add(hand(t)).add(shakeV(t, 0.004 * fz)), hp.clone().add(V(0, -0.055, 0)), 30); o.r.dof = { focus: 0.5, aperture: 0.004, maxblur: 0.01 }; return o; }
    heat(0.3); live({ jaw: 0.15, wide: 1, brow: 0.9 }, t, 2);
    cam(KCAM, BOARD.clone().add(V(0.02, 0.33, 0.3)).lerp(BOARD.clone().add(V(0.0, 0.27, 0.24)), smooth(t - 1.0)).add(hand(t, 0.4)), BOARD.clone().add(V(-0.02, 0.0, -0.04)), 32, 0.04); o.r.dof = { focus: 0.38, aperture: 0.004, maxblur: 0.012 }; return o; },
  // 1 mouth on fire: fanning, bouncing (medium over the island, peppers soft in front)
  (t, T) => { const o = kit(t); dad(t, 'fan', 0.4, 0.95); const k = smooth(t / T.dur); heat(0.35 + 0.4 * k); live({ jaw: 0.55 + 0.2 * Math.sin(t * 9), wide: 0.6, brow: 0.8, worry: 0.6, look: [0, 0] }, t, 3);
    const hp = DAD.headPos(); cam(KCAM, V(0.25, 1.42, 1.75).lerp(V(0.18, 1.48, 1.35), k).add(hand(t, 1.5)), hp.clone().add(V(0, -0.28, 0)), 34, 0.03); o.r.dof = { focus: 1.6, aperture: 0.0025, maxblur: 0.01 }; return o; },
  // 2 grabs water (photoreal, splash) -> quick push
  (t, T) => { const o = kit(t); dad(t, 'drink', DRINK0, 1.0); inHand(glassW); heat(0.6); live({ jaw: 0.1, brow: 0.5, worry: 0.7, blink: 0.3 }, t, 8);
    const hp = DAD.headPos(); cam(KCAM, hp.clone().add(V(0.75, -0.3, 1.4)).lerp(hp.clone().add(V(0.62, -0.26, 1.2)), smooth(t / T.dur)).add(hand(t, 1.3)), hp.clone().add(V(0, -0.06, 0)), 34, 0.04); o.r.dof = { focus: 1.3, aperture: 0.003, maxblur: 0.01 }; return o; },
  // 3 "Big mistake." — cough, doubles over (low dutch angle, shake)
  (t, T) => { const o = kit(t); dad(t, 'cough', 1.7, 1.0); heat(0.8); live({ jaw: 0.5, brow: -0.6, worry: 0.8, blink: t > 0.3 && t < 0.9 ? 0.85 : 0 }, t, 4);
    const hp = DAD.headPos(); cam(KCAM, V(-0.35, 1.05, 1.2).add(shakeV(t, 0.006)), hp.clone().add(V(0, -0.15, 0)), 36, -0.12); o.r.dof = { focus: 1.3, aperture: 0.002, maxblur: 0.01 }; return o; },
  // 4 "burns even worse" — tight close-up: flushed, sweaty, eyes squeezed, mouth open
  (t, T) => { const o = kit(t); dad(t, 'fan', 1.0, 0.8); heat(1.0); live({ jaw: 0.45 + 0.15 * Math.sin(t * 7), brow: -0.4 + 0.5 * Math.sin(t * 3), worry: 1.0, blink: 0.5 + 0.4 * Math.sin(t * 5) }, t, 5);
    const hp = DAD.headPos(); cam(KCAM, hp.clone().add(V(-0.16, -0.12, 0.55 - smooth(t / T.dur) * 0.1)).add(hand(t, 1.2)), hp.clone().add(V(0, -0.04, 0)), 30, 0.04); o.r.dof = { focus: 0.45, aperture: 0.005, maxblur: 0.012 }; o.r.exposure = 1.1; return o; },
  // 5 "There is no real fire": dive down onto the wet tongue
  (t, T) => { const o = mac(t); const k = smooth(t / T.dur); burn(p => 0.15 * Math.exp(-((p.x) ** 2 + (p.z + 1) ** 2) / 30));
    cam(MCAM, V(0, 18, 16).lerp(V(0.5, 4.5, 7), k), V(0, 0, -1).lerp(V(0.3, 0.5, 0), k), 42, 0.05 * (1 - k)); return o; },
  // 6 capsaicin = oil: peppers photo, then orange oil rains down and sticks to the bumps
  (t, T) => {
    const o = mac(t); const a = t - 0.3; oilShow(a); burn(p => 0.25 * range(a, 0.6, 0.8) * Math.exp(-((p.x) ** 2 + (p.z + 1) ** 2) / 40));
    cam(MCAM, V(1.5, 5.5, 9).lerp(V(1.0, 4.2, 7.2), smooth(t / T.dur)).add(hand(t, 6)), V(0, 0.5, -0.5), 40); return o; },
  // 7 the heat switch: close on one bump, its gate springs open, a pulse runs down the nerve, heat spreads
  (t, T) => { const o = mac(t); oilShow(5); const op = smooth(range(t, 0.5, 0.35)), pu = t > 0.9 ? ((t - 0.9) * 0.9) % 1 : -1; gate.set(op, pu);
    burn(p => op * 1.1 * Math.exp(-((p.x - HERO.x) ** 2 + (p.z - HERO.z) ** 2) / (0.5 + 12 * range(t, 0.9, 1.6))), Math.sin(t * 10) * 0.5 + 0.5);
    if (t < T.dur * 0.5) cam(MCAM, V(HERO.x + 1.6, HERO.h + 1.5, HERO.z + 2.6).add(hand(t, 3)), V(HERO.x, HERO.h + 0.1, HERO.z), 36);
    else cam(MCAM, V(HERO.x - 3, HERO.h + 3.4, HERO.z + 6).lerp(V(HERO.x - 2.2, HERO.h + 4.6, HERO.z + 8), smooth((t - T.dur * 0.5) / (T.dur * 0.5))), V(HERO.x + 1, HERO.h - 0.5, HERO.z - 3), 44);
    o.r.bloom = 0.7; return o; },
  // 8 x-ray head: pulse from tongue up to the brain, brain catches "fire"
  (t, T) => { XDAD.tick(t); XDAD.root.position.set(0, 0, 0); XDAD.root.rotation.set(0, 0.5, 0); XDAD.setPose({ clip: CL.fan, from: 1.0, speed: 0.15 }); XDAD.setFace({ jaw: 0.4 });
    const hp = XDAD.headPos(), mp = XDAD.mouthPos(); brain.m.position.copy(hp).add(V(0.0, 0.0, -0.025).applyQuaternion(XDAD.root.quaternion)); brain.m.rotation.y = 0.5;
    const curve = new THREE.CatmullRomCurve3([mp.clone().add(V(0, 0, -0.015)), mp.clone().add(V(0, -0.02, -0.05)), hp.clone().add(V(0, -0.06, -0.06)), brain.m.position.clone().add(V(0, -0.03, 0))]);
    xNerve.m.geometry.dispose(); xNerve.m.geometry = new THREE.TubeGeometry(curve, 40, 0.0025, 6);
    const pu = range(t, 0.2, 0.7), fire = smooth(range(t, 0.85, 0.4)); xNerve.sp.visible = pu > 0 && pu < 1; xNerve.sp.position.copy(curve.getPoint(Math.min(pu, 1)));
    brain.m.material.emissive.setRGB(1, lerp(0.42, 0.3, fire), lerp(0.48, 0.05, fire)); brain.m.material.emissiveIntensity = 0.3 + fire * (1.2 + 0.4 * Math.sin(t * 20)); brain.fire.intensity = fire * 3; brain.m.material.color.setRGB(1, lerp(0.64, 0.35, fire), lerp(0.69, 0.2, fire));
    FL.forEach((s, i) => { s.visible = fire > 0.05; const ph = (t * 1.6 + i / FL.length) % 1, a = i * 2.4; s.position.copy(brain.m.position).add(V(Math.cos(a) * 0.03, -0.02 + ph * 0.09, Math.sin(a) * 0.03)); s.scale.setScalar(0.09 * (1 - ph) * fire + 0.01); s.material.opacity = (1 - ph) * fire; });
    XKEY.position.copy(hp).add(V(0.4, 0.3, 0.6));
    cam(KCAM, hp.clone().add(V(0.62, -0.05, 0.5).multiplyScalar(lerp(1.0, 0.82, smooth(t / T.dur)))).add(hand(t)), hp.clone().add(V(0, -0.07, 0)), 32);
    return { scene: XR, camera: KCAM, r: { exposure: 1.0, bloom: 0.9 } }; },
  // 9 oil and water don't mix: clear drops land, bead up and roll off the oil
  (t, T) => { const o = mac(t); oilShow(5); burn(p => 0.7 * Math.exp(-((p.x) ** 2 + (p.z + 1) ** 2) / 30), Math.sin(t * 8) * 0.5 + 0.5);
    WAT.forEach((w, i) => { const a = t - w.t0 * 0.9; w.m.visible = a > 0; if (!w.m.visible) return; const fall = clamp(1 - a / 0.4), roll = Math.max(0, a - 0.4);
      const x = w.x + Math.cos(w.dir) * roll * 2.2, z = w.z + Math.sin(w.dir) * roll * 2.2; w.m.position.set(x, surfY(x, z) + 1.4 * w.s * 0.6 + fall * fall * 12 + Math.abs(Math.sin(roll * 9)) * 0.35 * Math.exp(-roll * 3), z);
      const sq = roll > 0 ? 0.75 : 1; w.m.scale.set(w.s / Math.sqrt(sq), w.s * sq, w.s / Math.sqrt(sq)); });
    cam(MCAM, V(-2.5, 3.8, 7.5).lerp(V(-1.6, 3.0, 6.0), smooth(t / T.dur)).add(hand(t, 5)), V(0.3, 0.4, -0.5), 40); return o; },
  // 10 water spreads the oil: drops smear outward across more bumps, the burn grows wide (crane up)
  (t, T) => { const o = mac(t); const k = smooth(range(t, 0.2, T.dur - 0.4)); oilShow(5);
    OIL.forEach((d, i) => { d.m.position.x = d.x * (1 + 1.3 * k) + Math.sin(i) * k * 2; d.m.position.z = (d.z + 1) * (1 + 1.3 * k) - 1 + Math.cos(i * 1.7) * k * 2; d.m.position.y = surfY(d.m.position.x, d.m.position.z) + 1.1;
      d.m.scale.set(d.s * (1.4 + k * 0.8), d.s * (0.5 - k * 0.2), d.s * (1.4 + k * 0.8)); });
    WAT.forEach((w, i) => { w.m.visible = i < 10; if (!w.m.visible) return; const x = w.x * (1 + 2 * k), z = w.z * (1 + 2 * k); w.m.position.set(x, surfY(x, z) + 0.9, z); w.m.scale.setScalar(w.s * 0.8); });
    burn(p => 0.75 * Math.exp(-((p.x) ** 2 + (p.z + 1) ** 2) / (30 + 260 * k)), Math.sin(t * 9) * 0.5 + 0.5);
    cam(MCAM, V(0, 7, 10).lerp(V(0, 17, 13), k).add(hand(t, 6)), V(0, 0, -2), 42, 0.04 * Math.sin(t)); o.r.bloom = 0.6; return o; },
  // 11 milk has casein (photoreal pour)
  (t, T) => { const o = kit(t); dad(t, 'drink', DRINK0, 1.0); milkG.visible = true; milk.visible = true; inHand(milkG); heat(0.7); live({ jaw: 0.1, brow: 0.3, worry: 0.4, blink: 0.4 }, t, 10);
    const hp = DAD.headPos(); cam(KCAM, hp.clone().add(V(-0.75, -0.3, 1.4)).lerp(hp.clone().add(V(-0.62, -0.26, 1.2)), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.06, 0)), 34, -0.04); o.r.dof = { focus: 1.3, aperture: 0.003, maxblur: 0.01 }; return o; },
  // 12 casein grabs the oil like soap and pulls it away: strands wrap drops, lift them, the red fades to pink
  (t, T) => { const o = mac(t); oilShow(5); const wrap = smooth(range(t, 0.1, 1.0)), lift = smooth(range(t, 1.3, T.dur - 1.4));
    OIL.slice(0, CAS.length).forEach((d, i) => { const c = CAS[i]; const up = lift * (6 + (i % 5) * 1.5); d.m.position.y = d.top + up; c.visible = wrap > 0.01; c.position.copy(d.m.position); c.scale.setScalar(d.s * (0.6 + 0.5 * wrap));
      c.geometry.setDrawRange(0, Math.floor(c.geometry.index.count * wrap / 3) * 3); c.rotation.y = t * 1.5 + i; c.userData.shell.scale.setScalar(smooth(range(t, 0.5 + (i % 4) * 0.1, 0.6)) * 1.15); });
    OIL.slice(CAS.length).forEach((d, i) => { d.m.visible = lift < 0.6; });
    burn(p => 0.75 * (1 - lift) * Math.exp(-((p.x) ** 2 + (p.z + 1) ** 2) / 40));
    cam(MCAM, V(2.2, 4.2, 8).lerp(V(1.2, 6.5, 9.5), smooth(t / T.dur)).add(hand(t, 5)), V(0, 1.2 + lift * 3, -1), 40); o.r.exposure = 1.05; return o; },
  // 13 relief: gulp photo, then he straightens up, exhales, smiles (sunny wide)
  (t, T) => { const o = kit(t); const a = t; dad(a, 'relief', 2.1, 0.9); heat(0.4 * (1 - smooth(a / 1.2))); live({ smile: 0.35 + 0.35 * smooth(range(a, 0.4, 0.6)), brow: 0.2, jaw: 0.1, look: [0, 0] }, t, 6);
    const hp = DAD.headPos(); cam(KCAM, V(-0.45, 1.5, 1.9).lerp(V(-0.3, 1.5, 1.55), smooth(a / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.25, 0)), 34, -0.02); o.r.dof = { focus: 1.75, aperture: 0.002, maxblur: 0.01 }; return o; },
  // 14 ask: to camera, palms up, smile — comment question
  (t, T) => { const o = kit(t); dad(t, 'ask', 0.3, 0.9); live({ smile: 0.55, brow: 0.45, jaw: 0.08, look: [0, 0] }, t, 7);
    const hp = DAD.headPos(); cam(KCAM, V(0.0, 1.5, 1.5).lerp(V(0.0, 1.55, 1.15), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.22, 0)), 34); o.r.dof = { focus: 1.25, aperture: 0.002, maxblur: 0.01 }; return o; },
];
const INCUTS = { 0: [1.0], 7: [D(7) * 0.5] };
// growth rules (16 Dec): no shot over 2.5 s -> long beats get punch-in angle cuts every ~1.3 s (fov x0.76 on odd segments)
const PUNCH = BEATS.map(([a, b], i) => { const d = b - a, own = INCUTS[i] || []; if (d <= 2.5 || own.length) return []; const n = Math.ceil(d / 1.4) - 1; return Array.from({ length: n }, (_, k) => d * (k + 1) / (n + 1)); });
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [...(INCUTS[i] || []), ...PUNCH[i]], build: () => {
  const T = { dur: b - a }; let cur = null;
  return { get scene() { return cur.scene; }, get camera() { return cur.camera; }, update(lt) { cur = FN[i](lt, T);
    const seg = PUNCH[i].filter(c => lt >= c).length; if (seg % 2 === 1 && cur.camera.isPerspectiveCamera) { cur.camera.fov *= 0.76; cur.camera.updateProjectionMatrix(); }
    return cur.r; } }; } }));
window.__dbg = { DAD, XDAD, KCAM, MCAM, THREE, CL, KIT, TNG };
