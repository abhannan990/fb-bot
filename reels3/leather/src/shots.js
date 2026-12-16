// "Why Old Footballs Hurt in the Rain" — AH FOOTBALL reel 8 (real-people pipeline).
// ONE rainy 1950s mud pitch (sepia grade, real_teen in a white shirt, Kimodo header) + ONE studio: x-ray of the laced leather ball
// (panels + rubber bladder), leather pores filling with water, a balance scale, and a modern ball that water beads off (full colour).
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { loadCast, makeReal } from './realperson.js';
import { BEATS, CAPS } from './timing.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const range = (t, a, d) => clamp((t - a) / d);
const L3 = (a, b, t) => a.clone().lerp(b, t);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [];

const CLIPN = ['kimodo/fb_header', 'kimodo/fb_headrub', 'kimodo/fb_holdgrin', 'kimodo/fb_tired'];
const MISSING = [];
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast(['real_teen'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 11; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;

// ======================= the sunny pitch =======================
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0x8e939a, 0.045); scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
let envDone = false;
const sky = (() => { const m = new THREE.MeshBasicMaterial({ map: hdr, side: THREE.BackSide, fog: false, depthWrite: false });
  const s = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); return s; })();
scene.userData.sky = sky;
const pitchTex = (() => { const [c, x] = canvas(1024, 1024);
  for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#4a5a2c' : '#55602e'; x.fillRect(0, i * 64, 1024, 64); }
  for (let k = 0; k < 90; k++) { x.fillStyle = `rgba(${70 + rnd() * 30},${50 + rnd() * 20},${30},${0.5 + rnd() * 0.4})`; x.beginPath(); x.ellipse(rnd() * 1024, rnd() * 1024, 20 + rnd() * 90, 10 + rnd() * 50, rnd() * 3, 0, 6.3); x.fill(); }
  const im = x.getImageData(0, 0, 1024, 1024); for (let i = 0; i < im.data.length; i += 4) { const n = (rnd() - 0.5) * 22; im.data[i] += n; im.data[i + 1] += n; im.data[i + 2] += n * 0.6; } x.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.anisotropy = 8; return t; })();
{ const g = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshStandardMaterial({ map: pitchTex, roughness: 0.35, metalness: 0.05 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  // grass blades around the kick spot (close-ups) and in front of the goal
  const blade = new THREE.BufferGeometry(); const h = 0.05, w = 0.006;
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-w / 2, 0, 0, w / 2, 0, 0, -w * 0.3, h * 0.55, 0.006, w * 0.3, h * 0.55, 0.006, 0, h, 0.018], 3)); blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
  blade.setAttribute('color', new THREE.Float32BufferAttribute([0.12, 0.3, 0.1, 0.12, 0.3, 0.1, 0.25, 0.55, 0.18, 0.25, 0.55, 0.18, 0.42, 0.72, 0.28], 3)); blade.computeVertexNormals();
  const N = 160000, im = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }), N);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const spot = i < N * 0.7 ? V(0, 0, 9.2) : V(0, 0, 0), rr = i < N * 0.7 ? 4.5 : 4; const r = Math.sqrt(rnd()) * rr, a = rnd() * 6.283;
    e.set((rnd() - 0.5) * 0.5, rnd() * 6.283, (rnd() - 0.5) * 0.5); q.setFromEuler(e); const sc = 0.6 + rnd() * 0.9; const pz = spot.z + Math.sin(a) * r, keep = Math.abs(pz - 9.15) > 0.09; m.compose(V(spot.x + Math.cos(a) * r, 0, pz), q, keep ? V(sc, sc * (0.7 + rnd() * 0.6), sc) : V(sc, sc * 0.35, sc)); im.setMatrixAt(i, m); }
  im.receiveShadow = true; scene.add(im);
  // pitch lines: penalty box + six-yard box + arc (z = 20 goal line)
  const lm = new THREE.MeshBasicMaterial({ color: 0xf4f6f2 }); const line = (x0, z0, x1, z1) => { const l = Math.hypot(x1 - x0, z1 - z0); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.12, l), lm); p.rotation.set(-Math.PI / 2, 0, Math.atan2(x1 - x0, z1 - z0)); p.position.set((x0 + x1) / 2, 0.006, (z0 + z1) / 2); scene.add(p); };
  line(-30, 20, 30, 20); line(-20.16, 20, -20.16, 3.5); line(20.16, 20, 20.16, 3.5); line(-20.16, 3.5, 20.16, 3.5); line(-9.16, 20, -9.16, 14.5); line(9.16, 20, 9.16, 14.5); line(-9.16, 14.5, 9.16, 14.5);
  const spot = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), lm); spot.rotation.x = -Math.PI / 2; spot.position.set(0, 0.006, -40); scene.add(spot);
  // background: ad boards, low stand, green trees
  const [bc, bx] = canvas(2048, 128); const cols = ['#1d4fa3', '#e8b82a', '#d6402e', '#1d4fa3'];
  for (let i = 0; i < 8; i++) { bx.fillStyle = cols[i % 4]; bx.fillRect(i * 256, 0, 256, 128); }
  const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace; bt.wrapS = THREE.RepeatWrapping; bt.repeat.set(3, 1);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(70, 0.9), new THREE.MeshStandardMaterial({ map: bt, roughness: 0.5, emissive: 0xffffff, emissiveMap: bt, emissiveIntensity: 0.25 })); board.position.set(0, 0.45, 25); board.rotation.y = Math.PI; scene.add(board);
  const leaf = new THREE.MeshStandardMaterial({ color: 0x3e6b2e, roughness: 0.9 }), trunk = new THREE.MeshStandardMaterial({ color: 0x4a3a2a });
  for (let i = 0; i < 26; i++) { const x = -40 + i * 3.2 + (rnd() - 0.5) * 2, z = 32 + rnd() * 6, hgt = 5 + rnd() * 3; const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.22, hgt * 0.5, 8), trunk); tr.position.set(x, hgt * 0.25, z); scene.add(tr);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4 + rnd() * 1.1, 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.55 + rnd() * hgt * 0.4, z + (rnd() - 0.5) * 2); b.castShadow = true; scene.add(b); } }
  for (let i = 0; i < 30; i++) { const x = -40 + i * 2.8, z = -14 - rnd() * 6, hgt = 4 + rnd() * 3; for (let k = 0; k < 3; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.3 + rnd(), 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.6 + rnd() * 2, z); scene.add(b); } }
}
// the goal at z = 20, net that bulges where the ball hits
const GOALZ = 70;   // goal pushed into the fog (its crossbar cut through the player's neck)
const net = (() => { const wm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 });
  const post = (x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.44, 16), wm); p.position.set(x, 1.22, GOALZ); p.castShadow = true; scene.add(p); };
  post(-3.66); post(3.66); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7.44, 16), wm); bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.44, GOALZ); bar.castShadow = true; scene.add(bar);
  const geo = new THREE.PlaneGeometry(7.32, 2.44, 60, 24); const base = geo.attributes.position.array.slice();
  const nm = new THREE.MeshStandardMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.6, visible: false }); const m = new THREE.Mesh(geo, nm); m.position.set(0, 1.22, GOALZ + 1.6); scene.add(m);
  return { bulge(at, k) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; const d2 = (x - at.x) ** 2 + (y + 1.22 - at.y) ** 2; p.setZ(i, k * 0.7 * Math.exp(-d2 / 0.5)); } p.needsUpdate = true; } }; })();
const LINEZ = 9.15;   // the spray line, 9.15 m from the ball at z = 0
const sun = new THREE.DirectionalLight(0xdfe6ee, 1.4); sun.position.set(-4, 9, -6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 40 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.target.position.set(0, 0, 9); scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xd8dde4, 0x4a4a3a, 1.6); scene.add(hemi);
const faceKey = new THREE.SpotLight(0xfff1e4, 0, 8, 0.5, 0.7, 1.2); scene.add(faceKey, faceKey.target);
const WORLD = scene.children.filter(o => o !== sky && !o.isLight && o !== sun.target && o !== faceKey.target);   // the pitch, hidden in the studio/board shots

sky.material.color.set(0x8d939b);
const M4 = new THREE.Matrix4(), Q0 = new THREE.Quaternion(), ZERO = V(0, 0, 0);
// ======================= the two balls =======================
const R = 0.11;
// old laced leather ball: 18 panels (6 gores x 3), dark stitched seams, a laced slit
const leatherTex = (() => { const W = 1024, H = 512, [c, x] = canvas(W, H);
  const im = x.createImageData(W, H); for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const n = (rnd() - 0.5) * 26; const o = (j * W + i) * 4; im.data[o] = 128 + n; im.data[o + 1] = 78 + n * 0.7; im.data[o + 2] = 42 + n * 0.5; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); x.strokeStyle = 'rgba(40,22,10,0.95)'; x.lineWidth = 5;
  for (let g = 0; g < 6; g++) { const xx = g * W / 6; x.beginPath(); x.moveTo(xx, 0); x.lineTo(xx, H); x.stroke(); }
  for (let g = 0; g < 6; g++) for (const yy of [H * 0.36, H * 0.64]) { x.beginPath(); x.moveTo(g * W / 6, yy + (g % 2 ? 18 : -18)); x.lineTo((g + 1) * W / 6, yy + (g % 2 ? 18 : -18)); x.stroke(); }
  x.fillStyle = 'rgba(30,16,8,0.9)'; x.fillRect(W * 0.08 - 6, H * 0.4, 12, H * 0.2);
  for (let k = 0; k < 7; k++) { x.strokeStyle = '#d8c7a0'; x.lineWidth = 6; x.beginPath(); x.moveTo(W * 0.08 - 22, H * 0.41 + k * H * 0.028); x.lineTo(W * 0.08 + 22, H * 0.41 + k * H * 0.028 + 8); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
const oldMat = new THREE.MeshPhysicalMaterial({ map: leatherTex, roughness: 0.75, clearcoat: 0, color: 0xffffff });
function wetOld(k) { oldMat.color.setScalar(1 - 0.45 * k); oldMat.roughness = 0.75 - 0.5 * k; oldMat.clearcoat = k; oldMat.clearcoatRoughness = 0.15; }
const modernTex = (() => { const [c, x] = canvas(1024, 512); x.fillStyle = '#f4f6f8'; x.fillRect(0, 0, 1024, 512);
  for (let k = 0; k < 6; k++) { x.fillStyle = ['#1f6fe0', '#ff6a1a', '#1f6fe0'][k % 3]; x.beginPath(); const cx = k * 170 + 80, cy = 256 + (k % 2 ? 90 : -90); x.ellipse(cx, cy, 70, 34, 0.6, 0, 6.3); x.fill(); }
  x.strokeStyle = 'rgba(0,0,0,0.25)'; x.lineWidth = 3; for (let g = 0; g < 8; g++) { x.beginPath(); x.moveTo(g * 128, 0); x.bezierCurveTo(g * 128 + 60, 170, g * 128 - 60, 340, g * 128, 512); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
const newMat = new THREE.MeshPhysicalMaterial({ map: modernTex, roughness: 0.3, clearcoat: 0.8, clearcoatRoughness: 0.2 });
const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 40), oldMat); ball.castShadow = true; scene.add(ball);
// rain: falling streaks in a box around a centre (deterministic in t)
const NR = 5000, rainGeo = new THREE.BufferGeometry(), rainPos = new Float32Array(NR * 6); rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
const RD = Array.from({ length: NR }, () => [rnd() * 2 - 1, rnd(), rnd() * 2 - 1, 0.7 + rnd() * 0.6]);
const rain = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({ color: 0xdfe8f2, transparent: true, opacity: 0.55, fog: false })); rain.frustumCulled = false; scene.add(rain);
function rainAt(t, c, size = 6) { rain.visible = true; for (let i = 0; i < NR; i++) { const d = RD[i]; const y = ((d[1] - t * 1.6 * d[3]) % 1 + 1) % 1 * size * 0.8;
    const x = c.x + d[0] * size * 0.5, z = c.z + d[2] * size * 0.5, l = 0.16; rainPos.set([x, y, z, x - 0.01, y + l, z], i * 6); } rainGeo.attributes.position.needsUpdate = true; }
// water spray off the ball at the header
const SPL = Array.from({ length: 60 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.006 + rnd() * 0.006, 8, 6), new THREE.MeshStandardMaterial({ color: 0xe8f2ff, roughness: 0.05, emissive: 0x334455 }));
  m.userData = { d: V(rnd() - 0.5, rnd() * 0.8, rnd() - 0.7).normalize(), sp: 1.2 + rnd() * 1.8 }; scene.add(m); m.visible = false; return m; });
function splash(at, a) { SPL.forEach(m => { const u = m.userData; m.visible = a > 0 && a < 0.7; if (!m.visible) return; m.position.copy(at).addScaledVector(u.d, u.sp * a).add(V(0, -4.9 * a * a, 0)); }); }

// ======================= the player =======================
const BOY = makeReal({ who: 'real_teen', clip: CL['kimodo/fb_header'], idle: [0, 1] }); scene.add(BOY.root);
BOY.root.traverse(o => { if (o.isMesh && /suit|shirt|sweater|tshirt|jacket/i.test(o.name)) { o.material = o.material.clone(); o.material.color = new THREE.Color(0xe8e2d4); } });   // old white cotton shirt
const blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
const PSPOT = V(0, 0, 9.2);
function boy(t, clip, o = {}) { BOY.root.visible = true; BOY.tick(t); BOY.root.position.copy(o.at || PSPOT); BOY.root.rotation.set(0, o.ry ?? Math.PI, 0);
  BOY.setPose({ clip, from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, neck: o.neck, head: o.head }); BOY.setFace({ blink: blink(t), ...(o.face || {}) }); }
// header contact = highest head point of the clip
const HEAD = (() => { let best = -1, bt = 1; for (let t = 0.3; t < 4.5; t += 1 / 60) { BOY.tick(t); BOY.root.position.copy(PSPOT); BOY.root.rotation.set(0, Math.PI, 0); BOY.setPose({ clip: CL['kimodo/fb_header'], from: 0, speed: 1, travel: true }); const y = BOY.headPos().y; if (y > best) { best = y; bt = t; } }
  return { t: bt }; })();
HEAD.t = 1.12;   // probed: no jump in the clip; the head snaps back + hand to the forehead from 1.2 s
const fore = () => { const hp = BOY.headPos(), q = BOY.B.Head.getWorldQuaternion(new THREE.Quaternion()); return hp.clone().add(V(0, 0.06, 0.1).applyQuaternion(q)); };
// ball path: comes in from high in front (-z), hits the forehead at contact, flies back out
function headerBall(ct) { const a = ct - HEAD.t; if (a < 0) { const f = fore(); const s = -a; ball.position.copy(f).add(V(0.4 * s, 1.2 * s - 4.9 * s * s * 0.3 + s * 0.2, -6 * s)); }
  else { const f = fore(); ball.position.copy(f).add(V(-0.3 * a, 2.5 * a - 4.9 * a * a, -4.5 * a)); }
  ball.rotation.set(ct * 6, ct * 2, 0); ball.visible = true; ball.material = oldMat; return a; }

// ======================= the studio =======================
const XR = V(0, 60, 0);
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const xKey = new THREE.DirectionalLight(0xffffff, 1.7); xKey.position.set(2, 4, 3); xset.add(xKey, xKey.target);
const xFill = new THREE.HemisphereLight(0xeaf2ff, 0x8a9ab0, 1.3); xset.add(xFill);
const studioBg = new THREE.Color(0x2c4260);
// (a) x-ray old ball at the origin: see-through leather + red rubber bladder + lace cord
const XO = new THREE.Group(); xset.add(XO);
const xShell = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 40), new THREE.MeshStandardMaterial({ map: leatherTex, transparent: true, opacity: 1, roughness: 0.7, depthWrite: false, side: THREE.DoubleSide })); XO.add(xShell);
const bladder = new THREE.Mesh(new THREE.SphereGeometry(0.88, 48, 32), new THREE.MeshStandardMaterial({ color: 0xc23a2a, roughness: 0.4, emissive: 0x401008 })); XO.add(bladder);
const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 0.25, 16), bladder.material); neck.position.set(0.86, 0.05, 0); neck.rotation.z = Math.PI / 2; XO.add(neck);
// (b) leather pores at x = 6: a slab with tube pores that fill with water
const PO = new THREE.Group(); PO.position.set(6, 0, 0); xset.add(PO);
{ const slabM = new THREE.MeshStandardMaterial({ color: 0x8a5530, roughness: 0.85, transparent: true, opacity: 0.28, depthWrite: false });
  const slab = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.8, 1.0), slabM); PO.add(slab);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.82, 0.06, 1.02), new THREE.MeshStandardMaterial({ color: 0x6a3a1c, roughness: 0.6 })); top.position.y = 0.43; PO.add(top); }
const PORES = []; for (let i = 0; i < 14; i++) { const x = -0.75 + (i % 7) * 0.25, z = i < 7 ? -0.22 : 0.22;
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.78, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0x5a3018, side: THREE.DoubleSide, transparent: true, opacity: 0.35, depthWrite: false })); tube.position.set(x, 0, z); PO.add(tube);
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 1, 16), new THREE.MeshStandardMaterial({ color: 0x3aa0ff, emissive: 0x1a6aff, emissiveIntensity: 0.9, roughness: 0.1 })); w.position.set(x, -0.39, z); PO.add(w); PORES.push(w); }
const PDROP = Array.from({ length: 30 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshStandardMaterial({ color: 0x5ab4ff, emissive: 0x0a4a99, emissiveIntensity: 0.4, roughness: 0.05 })); m.userData = { x: -0.8 + rnd() * 1.6, z: (rnd() - 0.5) * 0.7, ph: rnd() }; PO.add(m); return m; });
function pores(t, k) { PORES.forEach((w, i) => { const h = Math.max(0.01, clamp(k * 1.2 - (i % 5) * 0.05) * 0.76); w.scale.y = h; w.position.y = -0.39 + h / 2; });
  PDROP.forEach(d => { const u = d.userData, y = 2.2 - ((t * 0.9 + u.ph) % 1) * 1.8; d.position.set(u.x, Math.max(0.47, y), u.z); d.visible = y > 0.47; }); }
// (c) balance scale at x = -6
const SC = new THREE.Group(); SC.position.set(-6, 0, 0); xset.add(SC);
const brass = new THREE.MeshStandardMaterial({ color: 0xc9a24a, roughness: 0.3, metalness: 0.9 });
{ const post = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.08, 2.2, 16), brass); post.position.y = -0.1; SC.add(post); const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.7, 0.12, 32), brass); foot.position.y = -1.2; SC.add(foot); }
const beam = new THREE.Group(); beam.position.y = 1.0; SC.add(beam);
{ const b = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.08, 0.1), brass); beam.add(b); }
const pans = [-1.3, 1.3].map(x => { const g = new THREE.Group(); SC.add(g); const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.35, 0.08, 32), brass); g.add(pan);
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.1, 8), brass); rod.position.y = 0.96; g.add(rod); const arc = new THREE.Mesh(new THREE.TorusGeometry(0.47, 0.015, 6, 32, Math.PI), brass); arc.position.y = 0.44; g.add(arc);
  return { g, x }; });
const panL = new THREE.Mesh(new THREE.SphereGeometry(0.42, 48, 32), oldMat), panR = new THREE.Mesh(new THREE.SphereGeometry(0.42, 48, 32), newMat); SC.add(panL, panR);
const panRdry = new THREE.Mesh(new THREE.SphereGeometry(0.42, 48, 32), new THREE.MeshPhysicalMaterial({ map: modernTex, roughness: 0.4 })); SC.add(panRdry);
function scale(tilt, mode) { beam.rotation.z = tilt; pans.forEach((p, i) => { const s = i ? 1 : -1; p.g.position.set(Math.cos(tilt) * p.x, 1.0 + Math.sin(tilt) * p.x - 1.0, 0); });
  const L = pans[0].g.position, Rr = pans[1].g.position; if (mode === 'old') { panL.material = oldMat; panL.position.copy(L).add(V(0, 0.46, 0)); panR.visible = false; panRdry.visible = true; panRdry.position.copy(Rr).add(V(0, 0.46, 0)); }
  else { panL.material = newMat; panL.position.copy(L).add(V(0, 0.46, 0)); panR.visible = false; panRdry.visible = true; panRdry.position.copy(Rr).add(V(0, 0.46, 0)); } panL.visible = true; }
// (d) modern ball at z = 8: water beads and rolls off
const MO = new THREE.Group(); MO.position.set(0, 0, 8); xset.add(MO);
const bigNew = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 40), newMat); MO.add(bigNew);
const BEAD = Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05 + rnd() * 0.04, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xbfe2ff, roughness: 0.02, transparent: true, opacity: 0.75, clearcoat: 1 })); m.userData = { a: rnd() * 6.28, ph: rnd(), sp: 0.5 + rnd() * 0.5 }; MO.add(m); return m; });
function beads(t) { BEAD.forEach(b => { const u = b.userData, p = (t * u.sp * 0.6 + u.ph) % 1; // 0-0.15 falling onto the top, then sliding down the side, then dropping
    if (p < 0.15) b.position.set(Math.cos(u.a) * 0.25, 2.2 - p / 0.15 * 1.17, Math.sin(u.a) * 0.25);
    else if (p < 0.75) { const th = 0.25 + (p - 0.15) / 0.6 * 1.45; b.position.set(Math.cos(u.a) * Math.sin(th) * 1.04, Math.cos(th) * 1.04, Math.sin(u.a) * Math.sin(th) * 1.04); }
    else { const q = (p - 0.75) / 0.25; b.position.set(Math.cos(u.a) * 1.04, -0.13 - q * q * 1.5, Math.sin(u.a) * 1.04); } }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 300);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.5; envDone = true; }
  BOY.root.visible = false; ball.visible = false; rain.visible = false; SPL.forEach(m => m.visible = false); faceKey.intensity = 0;
  const xr = !!o.xr; scene.fog = xr ? null : FOG; sky.visible = !xr; scene.background = xr ? studioBg : null; xset.visible = xr; WORLD.forEach(w => w.visible = !xr);
  XO.visible = PO.visible = SC.visible = MO.visible = false; sun.intensity = xr ? 0 : 1.4; hemi.intensity = xr ? 0 : 1.6; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.0 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);
const SEP = 0.85;

// ======================= shots =======================
const FN = [
  // 0 FRAME 1 "Heading this ball in the rain really hurt." — the wet ball smacks his forehead, water sprays; then he staggers holding his head
  (t, T) => { base(t); const c = Math.min(0.9, T.dur * 0.5), ct = HEAD.t - 0.05 + (t < 0.5 ? t * 0.3 : 0.15 + (t - 0.5)); wetOld(1); boy(ct, CL['kimodo/fb_header'], { from: 0, travel: true, face: { brow: 0.7, worry: ct > HEAD.t ? 1 : 0, jaw: ct > HEAD.t ? 0.35 : 0.1, blink: ct > HEAD.t && ct < HEAD.t + 0.2 ? 1 : 0 } });
    const a = headerBall(ct); splash(fore(), a); const hp = BOY.headPos(); rainAt(t, hp); key(hp.clone().add(V(0.6, 0.5, -1.5)), hp, 1.0);
    if (t < c) { shotCam(hp.clone().add(V(1.45, -0.05, -0.4)).add(hand(t, 3)), hp.clone().add(V(0, -0.08, -0.2)), 38, 0.04); return { exposure: 1.05, bloom: 0.25, sepia: SEP }; }
    shotCam(hp.clone().add(V(-0.6, -0.35, -2.1)).add(hand(t, 2)), hp.clone().add(V(0, -0.35, 0)), 40, -0.03); return { exposure: 1.05, bloom: 0.25, sepia: SEP }; },
  // 1 "Old footballs were leather, stitched around a rubber bladder." — x-ray old ball: shell fades to see-through, bladder inside
  (t, T) => { base(t, { xr: true }); XO.visible = true; XO.rotation.y = t * 0.5; const k = smooth(range(t, T.dur * 0.35, 0.5)); xShell.material.opacity = 1 - 0.85 * k; bladder.visible = k > 0.02; const c = T.dur * 0.5;
    if (t < c) shotCam(XR.clone().add(L3(V(0.8, 0.6, 7.0), V(0.7, 0.5, 6.2), smooth(t / c))), XR, 40, 0.03);
    else shotCam(XR.clone().add(L3(V(2.6, 0.8, 4.2), V(2.3, 0.7, 3.7), smooth((t - c) / (T.dur - c)))), XR.clone().add(V(0.2, 0, 0)), 40, -0.03);
    return { exposure: 1.0, bloom: 0.3, sepia: 0.25 }; },
  // 2 "And leather is like a sponge." — macro: rain drops landing on the leather slab
  (t, T) => { base(t, { xr: true }); PO.visible = true; pores(t, 0.15 + 0.2 * t / T.dur); const P = XR.clone().add(V(6, 0, 0));
    if (t < T.dur * 0.5) shotCam(P.clone().add(L3(V(0.6, 1.7, 4.6), V(0.5, 1.5, 4.1), smooth(t / T.dur))), P.clone().add(V(0, 0.3, 0)), 40, 0.03);
    else shotCam(P.clone().add(V(-0.9, 2.2, 1.6)), P.clone().add(V(-0.2, 0.3, 0)), 40, -0.03); return { exposure: 1.0, bloom: 0.3, sepia: 0.25 }; },
  // 3 "In the rain, it soaked up water, and the ball got much heavier." — pores fill, then the scale tips under the wet old ball
  (t, T) => { base(t, { xr: true }); const c = T.dur * 0.45;
    if (t < c) { PO.visible = true; pores(t + 2, 0.35 + 0.65 * smooth(t / c)); const P = XR.clone().add(V(6, 0, 0)); shotCam(P.clone().add(V(-0.3, 0.5, 3.3)), P.clone().add(V(0, 0.05, 0)), 40, -0.03); return { exposure: 1.0, bloom: 0.3, sepia: 0.25 }; }
    SC.visible = true; wetOld(1); const k = smooth(range(t - c, 0.1, 0.7)); scale(0.32 * k * (1 + 0.08 * Math.sin((t - c) * 9) * (1 - k)), 'old'); const P = XR.clone().add(V(-6, 0, 0));
    shotCam(P.clone().add(V(0.3, 1.0, 10.0)), P.clone().add(V(0, 0.35, 0)), 40, 0.02); return { exposure: 1.2, bloom: 0.3, sepia: 0.25 }; },
  // 4 "Today's balls have plastic-coated panels, so water can't soak in." — modern ball in colour, drops bead and roll off
  (t, T) => { base(t, { xr: true }); MO.visible = true; bigNew.rotation.y = t * 0.3; beads(t); const P = XR.clone().add(V(0, 0, 8)); const c = T.dur * 0.5;
    if (t < c) shotCam(P.clone().add(L3(V(0.5, 0.9, 6.4), V(0.4, 0.8, 5.6), smooth(t / c))), P.clone().add(V(0, 0.2, 0)), 40, 0.03);
    else shotCam(P.clone().add(V(2.2, 0.5, 2.8)), P.clone().add(V(0.5, -0.1, 0.3)), 40, -0.03);
    return { exposure: 1.0, bloom: 0.3 }; },
  // 5 "Same weight, rain or shine." — the scale with a dry and a wet modern ball stays level
  (t, T) => { base(t, { xr: true }); SC.visible = true; scale(0.02 * Math.sin(t * 6) * Math.exp(-t * 2), 'new'); const P = XR.clone().add(V(-6, 0, 0));
    shotCam(P.clone().add(L3(V(-0.4, 1.1, 10.4), V(-0.3, 1.0, 9.6), smooth(t / T.dur))), P.clone().add(V(0, 0.35, 0)), 40, -0.02); return { exposure: 1.0, bloom: 0.3 }; },
  // 6 LOOP "But back then, one header..." — rainy 1950s pitch, the wet ball drops toward him as he jumps (cut before contact = frame 1)
  (t, T) => { base(t); wetOld(1); const ct = HEAD.t - 0.2 - T.dur + t; boy(ct, CL['kimodo/fb_header'], { from: 0, travel: true, face: { brow: 0.2, blink: blink(t) } }); headerBall(ct);
    const hp = BOY.headPos(); rainAt(t + 5, hp); key(hp.clone().add(V(0.6, 0.6, -1.6)), hp, 1.0); const c = T.dur * 0.5;
    if (t < c) shotCam(V(hp.x + 1.4, 1.2, hp.z - 3.6).add(hand(t)), V(hp.x, 1.2, hp.z), 40, 0.02);
    else shotCam(hp.clone().add(V(-0.6, -0.2, -1.9)).add(hand(t)), hp.clone().add(V(0, -0.3, -0.3)), 40, -0.03);
    return { exposure: 1.05, bloom: 0.25, sepia: SEP }; },
];
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(-0.3, b[1][0], 'WHY DID IT HURT?', 54, 5);
  lab(W(1, 0.15), W(1, 0.5), 'LEATHER', 66); lab(W(1, 0.5), b[1][1], 'RUBBER BLADDER', 54);
  lab(W(2, 0.2), b[2][1], 'LIKE A SPONGE', 58);
  lab(W(3, 0.6), b[3][1], 'MUCH HEAVIER', 60);
  lab(W(4, 0.3), b[4][1], "WATER CAN'T GET IN", 48);
  lab(W(5, 0.1), b[5][1], 'SAME WEIGHT', 62); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { BOY, CAM, THREE };
