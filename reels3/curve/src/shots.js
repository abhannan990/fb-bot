// "Why Does a Football Curve in the Air?" — AH FOOTBALL reel 5 (real-people pipeline).
// ONE sunny training pitch (real MakeHuman teen on Kimodo mocap, a wall of yellow training dummies, a goal with a net that bulges)
// + ONE bright "wind tunnel" set (spinning ball, streamline tracers from 2D flow with circulation, force arrows) + a top-down tactics board.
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

const CLIPN = ['kimodo/fb_kick', 'kimodo/fb_celebrate', 'kimodo/fb_point', 'kimodo/fb_holdgrin'];
const MISSING = [];
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast([QS.get('boy') || 'real_teen'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 11; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;

// ======================= the sunny pitch =======================
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0xcfe3f2, 0.006); scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
let envDone = false;
const sky = (() => { const m = new THREE.MeshBasicMaterial({ map: hdr, side: THREE.BackSide, fog: false, depthWrite: false });
  const s = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); return s; })();
scene.userData.sky = sky;
const pitchTex = (() => { const [c, x] = canvas(1024, 1024);
  for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#3f8a3a' : '#4a9a42'; x.fillRect(0, i * 64, 1024, 64); }
  const im = x.getImageData(0, 0, 1024, 1024); for (let i = 0; i < im.data.length; i += 4) { const n = (rnd() - 0.5) * 22; im.data[i] += n; im.data[i + 1] += n; im.data[i + 2] += n * 0.6; } x.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.anisotropy = 8; return t; })();
{ const g = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.MeshStandardMaterial({ map: pitchTex, roughness: 0.92 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  // grass blades around the kick spot (close-ups) and in front of the goal
  const blade = new THREE.BufferGeometry(); const h = 0.05, w = 0.006;
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-w / 2, 0, 0, w / 2, 0, 0, -w * 0.3, h * 0.55, 0.006, w * 0.3, h * 0.55, 0.006, 0, h, 0.018], 3)); blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
  blade.setAttribute('color', new THREE.Float32BufferAttribute([0.12, 0.3, 0.1, 0.12, 0.3, 0.1, 0.25, 0.55, 0.18, 0.25, 0.55, 0.18, 0.42, 0.72, 0.28], 3)); blade.computeVertexNormals();
  const N = 160000, im = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }), N);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const spot = i < N * 0.7 ? V(0, 0, -0.5) : V(0, 0, 19), rr = i < N * 0.7 ? 4.5 : 4; const r = Math.sqrt(rnd()) * rr, a = rnd() * 6.283;
    e.set((rnd() - 0.5) * 0.5, rnd() * 6.283, (rnd() - 0.5) * 0.5); q.setFromEuler(e); const sc = 0.6 + rnd() * 0.9; m.compose(V(spot.x + Math.cos(a) * r, 0, spot.z + Math.sin(a) * r), q, V(sc, sc * (0.7 + rnd() * 0.6), sc)); im.setMatrixAt(i, m); }
  im.receiveShadow = true; scene.add(im);
  // pitch lines: penalty box + six-yard box + arc (z = 20 goal line)
  const lm = new THREE.MeshBasicMaterial({ color: 0xf4f6f2 }); const line = (x0, z0, x1, z1) => { const l = Math.hypot(x1 - x0, z1 - z0); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.12, l), lm); p.rotation.set(-Math.PI / 2, 0, Math.atan2(x1 - x0, z1 - z0)); p.position.set((x0 + x1) / 2, 0.006, (z0 + z1) / 2); scene.add(p); };
  line(-30, 20, 30, 20); line(-20.16, 20, -20.16, 3.5); line(20.16, 20, 20.16, 3.5); line(-20.16, 3.5, 20.16, 3.5); line(-9.16, 20, -9.16, 14.5); line(9.16, 20, 9.16, 14.5); line(-9.16, 14.5, 9.16, 14.5);
  const spot = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), lm); spot.rotation.x = -Math.PI / 2; spot.position.set(0, 0.006, 9); scene.add(spot);
  // background: ad boards, low stand, green trees
  const [bc, bx] = canvas(2048, 128); const cols = ['#1d4fa3', '#e8b82a', '#d6402e', '#1d4fa3'];
  for (let i = 0; i < 8; i++) { bx.fillStyle = cols[i % 4]; bx.fillRect(i * 256, 0, 256, 128); bx.fillStyle = '#fff'; bx.font = `800 54px ${FONT}`; bx.textAlign = 'center'; bx.fillText(['TRAIN', 'PLAY', 'CURVE', 'SCORE'][i % 4], i * 256 + 128, 84); }
  const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace; bt.wrapS = THREE.RepeatWrapping; bt.repeat.set(3, 1);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(70, 0.9), new THREE.MeshStandardMaterial({ map: bt, roughness: 0.5, emissive: 0xffffff, emissiveMap: bt, emissiveIntensity: 0.25 })); board.position.set(0, 0.45, 25); board.rotation.y = Math.PI; scene.add(board);
  const leaf = new THREE.MeshStandardMaterial({ color: 0x3e6b2e, roughness: 0.9 }), trunk = new THREE.MeshStandardMaterial({ color: 0x4a3a2a });
  for (let i = 0; i < 26; i++) { const x = -40 + i * 3.2 + (rnd() - 0.5) * 2, z = 32 + rnd() * 6, hgt = 5 + rnd() * 3; const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.22, hgt * 0.5, 8), trunk); tr.position.set(x, hgt * 0.25, z); scene.add(tr);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4 + rnd() * 1.1, 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.55 + rnd() * hgt * 0.4, z + (rnd() - 0.5) * 2); b.castShadow = true; scene.add(b); } }
  for (let i = 0; i < 30; i++) { const x = -40 + i * 2.8, z = -14 - rnd() * 6, hgt = 4 + rnd() * 3; for (let k = 0; k < 3; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.3 + rnd(), 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.6 + rnd() * 2, z); scene.add(b); } }
}
// the goal at z = 20, net that bulges where the ball hits
const GOALZ = 20;
const net = (() => { const wm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 });
  const post = (x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.44, 16), wm); p.position.set(x, 1.22, GOALZ); p.castShadow = true; scene.add(p); };
  post(-3.66); post(3.66); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7.44, 16), wm); bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.44, GOALZ); bar.castShadow = true; scene.add(bar);
  const geo = new THREE.PlaneGeometry(7.32, 2.44, 60, 24); const base = geo.attributes.position.array.slice();
  const nm = new THREE.MeshStandardMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.6 }); const m = new THREE.Mesh(geo, nm); m.position.set(0, 1.22, GOALZ + 1.6); scene.add(m);
  return { bulge(at, k) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; const d2 = (x - at.x) ** 2 + (y + 1.22 - at.y) ** 2; p.setZ(i, k * 0.7 * Math.exp(-d2 / 0.5)); } p.needsUpdate = true; } }; })();
// the wall: four yellow training dummies on springs, 9.15 m out
const WALLZ = 9.15;
const dummies = []; { const ym = new THREE.MeshStandardMaterial({ color: 0xf2c418, roughness: 0.55 }), dk = new THREE.MeshStandardMaterial({ color: 0x222, roughness: 0.5 });
  for (let i = 0; i < 4; i++) { const g = new THREE.Group(); g.position.set(-1.35 + i * 0.75, 0, WALLZ);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.35, 8), dk); pole.position.y = 0.17; g.add(pole);
    const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.95, 6, 20), ym); body.position.y = 0.95; body.scale.z = 0.55; body.castShadow = true; g.add(body);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 24, 16), ym); head.position.y = 1.72; head.castShadow = true; g.add(head);
    const foot = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.25, 0.05, 20), dk); foot.position.y = 0.025; g.add(foot); scene.add(g); dummies.push(g); } }
const sun = new THREE.DirectionalLight(0xfff0dc, 3.0); sun.position.set(6, 9, -5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 40 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.target.position.set(0, 0, 8); scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xcfe6ff, 0x5a7a44, 1.0); scene.add(hemi);
const faceKey = new THREE.SpotLight(0xfff1e4, 0, 8, 0.5, 0.7, 1.2); scene.add(faceKey, faceKey.target);
const WORLD = scene.children.filter(o => o !== sky && !o.isLight && o !== sun.target && o !== faceKey.target);   // the pitch, hidden in the studio/board shots

// ======================= the ball (red/black panels, different from the cold reel) =======================
const R = 0.11;
const ballTex = (() => { const W = 1024, H = 512, [c, x] = canvas(W, H), im = x.createImageData(W, H); const C = [], D = []; const ph = (1 + Math.sqrt(5)) / 2;
  for (const [a, b] of [[1, ph], [-1, ph], [1, -ph], [-1, -ph]]) C.push(V(0, a, b), V(a, b, 0), V(b, 0, a));
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) D.push(V(sx, sy, sz));
  for (const [a, b] of [[1 / ph, ph], [-1 / ph, ph], [1 / ph, -ph], [-1 / ph, -ph]]) D.push(V(0, a, b), V(a, b, 0), V(b, 0, a));
  const ALL = [...C.map((v, k) => [v.normalize(), k]), ...D.map(v => [v.normalize(), -1])];
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const lon = i / W * Math.PI * 2, lat = (0.5 - j / H) * Math.PI, d = V(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon));
    let b1 = -2, b2 = -2, k1 = -1; for (const [v, k] of ALL) { const dd = d.dot(v); if (dd > b1) { b2 = b1; b1 = dd; k1 = k; } else if (dd > b2) b2 = dd; }
    let r = 246, g = 244, bb = 238; if (k1 >= 0) { if (k1 % 3 === 0) { r = 200; g = 28; bb = 34; } else { r = 20; g = 20; bb = 24; } }
    if (b1 - b2 < 0.008) { r *= 0.6; g *= 0.6; bb *= 0.6; }
    const o = (j * W + i) * 4; im.data[o] = r; im.data[o + 1] = g; im.data[o + 2] = bb; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
function makeBall(rad) { const g = new THREE.Group(), geo = new THREE.SphereGeometry(rad, 96, 64);
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: ballTex, roughness: 0.4, clearcoat: 0.7, clearcoatRoughness: 0.3 })); m.castShadow = true; m.receiveShadow = true; g.add(m); return { g, m }; }
const ball = makeBall(R); scene.add(ball.g);
const SPIN_AX = V(0, 1, 0);   // curling spin: around the vertical axis
function ballAt(p, spin = 0, axis = SPIN_AX) { ball.g.position.copy(p); ball.g.quaternion.setFromAxisAngle(axis, spin); ball.g.visible = true; }
// the curved free kick: quadratic Bezier from the spot, out past the wall's right end, back into the top corner
const P0 = V(0, R, 0), P1 = V(4.6, 2.3, 10), P2 = V(-2.75, 2.05, GOALZ + 0.1), FLIGHT = 1.3;
const path = s => { const a = (1 - s) * (1 - s), b = 2 * s * (1 - s), c = s * s; return V(P0.x * a + P1.x * b + P2.x * c, P0.y * a + P1.y * b + P2.y * c, P0.z * a + P1.z * b + P2.z * c); };
const trail = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: 0xffe26a, transparent: true, opacity: 0.9, fog: false })); trail.frustumCulled = false; scene.add(trail);
function showTrail(s1, k = 1, rad = 0.035) { trail.visible = k > 0.01 && s1 > 0.02; if (!trail.visible) return; trail.material.opacity = 0.9 * k; trail.geometry.dispose();
  const pts = Array.from({ length: 40 }, (_, i) => path(s1 * i / 39)); trail.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, rad, 6); }
// flight state at time a after contact: ball pos + net bulge after it lands
function flight(a) { if (a < 0) { ballAt(P0, 0); net.bulge(V(), 0); return 0; }
  if (a < FLIGHT) { const s = a / FLIGHT; ballAt(path(s), a * 55); net.bulge(V(), 0); return s; }
  const b = a - FLIGHT, k = Math.exp(-b * 3) * Math.sin(Math.min(b * 9, Math.PI / 2 + b * 6));
  ballAt(V(P2.x * 0.98, Math.max(R, P2.y - b * b * 4.9 - b * 0.5), GOALZ + 1.2 + 0.4 * k), FLIGHT * 55 + b * 8); net.bulge(V(P2.x, P2.y, 0), Math.max(0, k)); return 1; }

// ======================= the wind tunnel (bright studio, high above) =======================
const XR = V(0, 60, 0);
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const XB = 1.0;   // big ball radius
const bigBall = new THREE.Mesh(new THREE.SphereGeometry(XB, 96, 64), new THREE.MeshPhysicalMaterial({ map: ballTex, roughness: 0.6, clearcoat: 0.25, clearcoatRoughness: 0.5 })); xset.add(bigBall);
const xLight = new THREE.DirectionalLight(0xffffff, 1.5); xLight.position.set(2, 4, 3); xset.add(xLight); xset.add(xLight.target);
const xFill = new THREE.HemisphereLight(0xe8f2ff, 0x9aa8bb, 1.2); xset.add(xFill);
const studioBg = new THREE.Color(0x17324f);
// spin ring arrow around the ball
const spinRing = (() => { const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0xffd23a, transparent: true, opacity: 0.95 });
  const arc = new THREE.Mesh(new THREE.TorusGeometry(XB * 1.18, 0.035, 10, 64, Math.PI * 1.6), m); arc.rotation.x = Math.PI / 2; g.add(arc);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.24, 16), m); const a = Math.PI * 1.6; head.position.set(Math.cos(a) * XB * 1.18, 0, -Math.sin(a) * XB * 1.18); head.rotation.set(0, a, Math.PI / 2); g.add(head);
  xset.add(g); return g; })();
// flow: 2D potential flow past a cylinder with circulation (x across, z along the flight; air moves toward -z in the ball's frame)
const U = 2.2, GAM = 5.5;
function vel(x, z, gam) { // complex w' = U(1 - a^2/zeta^2) + i*G/(2 pi zeta), zeta = z' + i x' with flow along -z
  const zr = -z, zi = x, r2 = zr * zr + zi * zi; if (r2 < XB * XB * 1.0001) return [0, 0];
  const inv2r = (zr * zr - zi * zi) / (r2 * r2), inv2i = -2 * zr * zi / (r2 * r2);
  let ur = U * (1 - XB * XB * inv2r), ui = -U * (-XB * XB * inv2i);   // u - i v of zeta-plane
  const g = gam / (2 * Math.PI); ur += g * (zi / r2); ui += -g * (zr / r2) * -1;
  let vz = -ur, vx = ui;   // back to scene axes
  if (z < -0.3) vx += -gam * 0.06 * Math.exp(-x * x / 1.5) * clamp((-z - 0.3) / 1.2);   // the deflected wake, flung to one side
  return [vx, vz]; }
const NT = 140, TLEN = 16;
const tracers = Array.from({ length: NT }, (_, i) => ({ x: -2.4 + (i % 28) / 27 * 4.8 + (rnd() - 0.5) * 0.05, y: ((i / 28 | 0) - 2) * 0.28, ph: rnd() * 2.5 }));
const trGeo = new THREE.BufferGeometry(); const trPos = new Float32Array(NT * (TLEN - 1) * 2 * 3), trCol = new Float32Array(NT * (TLEN - 1) * 2 * 3);
trGeo.setAttribute('position', new THREE.BufferAttribute(trPos, 3)); trGeo.setAttribute('color', new THREE.BufferAttribute(trCol, 3));
const trLines = new THREE.LineSegments(trGeo, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.95 })); trLines.frustumCulled = false; xset.add(trLines);
const FAST = new THREE.Color(0x5ef08a), SLOW = new THREE.Color(0xff8a3d), AIR = new THREE.Color(0xe8f4ff);
function flow(t, gam, colorK = 1) { const per = 2.6, dt = 1 / 60; let o = 0;
  for (const tr of tracers) { const age = (t + tr.ph) % per; let x = tr.x, z = 2.6; const pts = [], spd = [];
    for (let s = 0; s * dt < age; s++) { const [vx, vz] = vel(x, z, gam); x += vx * dt; z += vz * dt; pts.push([x, z]); spd.push(Math.hypot(vx, vz)); }
    for (let k = 0; k < TLEN - 1; k++) { const i0 = Math.max(0, pts.length - 1 - (k + 1) * 2), i1 = Math.max(0, pts.length - 1 - k * 2);
      const a = pts[i0] || [x, z], b = pts[i1] || [x, z]; const sp = spd[i1] || U; const c = AIR.clone().lerp(sp > U * 1.15 ? FAST : sp < U * 0.85 ? SLOW : AIR, colorK * clamp(Math.abs(sp - U) / U * 2)); const f = (1 - k / (TLEN - 1)) * clamp(age / 0.2) * clamp((per - age) / 0.3);
      trPos.set([a[0], tr.y, a[1], b[0], tr.y, b[1]], o * 6); trCol.set([c.r * f, c.g * f, c.b * f, c.r * f, c.g * f, c.b * f], o * 6); o++; } }
  trGeo.attributes.position.needsUpdate = true; trGeo.attributes.color.needsUpdate = true; trLines.material.blending = THREE.AdditiveBlending; }
// force arrows: air pushed one way, ball pushed the other
const arrow = (color) => { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.6, roughness: 0.4 });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1, 16), m); sh.position.y = 0.5; const hd = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.34, 20), m); hd.position.y = 1.15; g.add(sh, hd); xset.add(g); return g; };
const airArrow = arrow(0x7fd8ff), ballArrow = arrow(0xffd23a);
function arrowsAt(kAir, kBall) { airArrow.visible = kAir > 0.01; ballArrow.visible = kBall > 0.01;
  airArrow.position.set(0.2, 0, -1.6); airArrow.rotation.set(0, 0, Math.PI / 2); airArrow.scale.set(1, Math.max(0.01, kAir * 1.1), 1);      // points -x
  ballArrow.position.set(XB * 1.05, 0, 0); ballArrow.rotation.set(0, 0, -Math.PI / 2); ballArrow.scale.set(1.6, Math.max(0.01, kBall * 1.6), 1.6); }   // points +x

// ======================= the tactics board (top-down, 1997 free kick) =======================
const BOARD = V(-60, 0.01, 0);
const board = (() => { const g = new THREE.Group(); g.position.copy(BOARD); scene.add(g);
  const [c, x] = canvas(1024, 1820); x.fillStyle = '#1f6b34'; x.fillRect(0, 0, 1024, 1820);
  for (let i = 0; i < 14; i++) { x.fillStyle = i % 2 ? 'rgba(255,255,255,0.03)' : 'rgba(0,0,0,0.04)'; x.fillRect(0, i * 130, 1024, 130); }
  x.strokeStyle = '#eef'; x.lineWidth = 7; const S = 1024 / 50;   // 50 m wide view, 1 m = S px; goal line at y = 140
  x.strokeRect(512 - 20.16 * S, 140, 40.32 * S, 16.5 * S); x.strokeRect(512 - 9.16 * S, 140, 18.32 * S, 5.5 * S); x.beginPath(); x.moveTo(0, 140); x.lineTo(1024, 140); x.stroke();
  x.fillStyle = '#fff'; x.fillRect(512 - 3.66 * S, 112, 7.32 * S, 28);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const W = 50, H = W * 1820 / 1024; const p = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: t, fog: false })); p.rotation.x = -Math.PI / 2; g.add(p);
  // the kick: 35 m out, slightly right; heads far right of the wall, bends in at the near post
  const toW = (px, py) => V(px / S - 25, 0.05, py / S - H / 2);
  const start = toW(512 + 4 * S, 140 + 35 * S), c1 = toW(512 + 19 * S, 140 + 14 * S), end = toW(512 + 3.2 * S, 140 + 0.5 * S);
  const pts = Array.from({ length: 80 }, (_, i) => { const s = i / 79; return start.clone().multiplyScalar((1 - s) ** 2).add(c1.clone().multiplyScalar(2 * s * (1 - s))).add(end.clone().multiplyScalar(s * s)); });
  const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.45, 8), new THREE.MeshBasicMaterial({ color: 0xffd23a, fog: false })); g.add(tube);
  const dot = new THREE.Mesh(new THREE.SphereGeometry(0.7, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })); g.add(dot);
  const wall = []; for (let i = 0; i < 5; i++) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.2, 16), new THREE.MeshBasicMaterial({ color: 0x3a6dff, fog: false })); const w = toW(512 - 1.5 * S + i * 0.9 * S, 140 + 26 * S); d.position.copy(w); g.add(d); wall.push(d); }
  const straight = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(start, toW(512 + 30 * S, 140 - 2 * S)), 4, 0.14, 6), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.45, fog: false })); g.add(straight);
  const n = tube.geometry.index.count;
  return { g, H, start, set(k, ks) { tube.geometry.setDrawRange(0, Math.floor(n * k / 6) * 6); const s = k; dot.position.copy(pts[Math.min(79, Math.floor(s * 79))]).add(V(0, 0.5, 0)); straight.visible = ks > 0.01; straight.material.opacity = 0.45 * ks; } }; })();

// ======================= people =======================
const BOY = makeReal({ who: QS.get('boy') || 'real_teen', clip: CL['kimodo/fb_kick'], idle: [0, 1] }); scene.add(BOY.root);
BOY.root.traverse(o => { if (o.isMesh && /suit|shirt|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.color = new THREE.Color(0xc8222a); } });   // red training top
const blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
function boy(t, clip, o = {}) { BOY.root.visible = true; BOY.tick(t); BOY.root.position.copy(o.at || V()); BOY.root.rotation.set(0, o.ry || 0, 0);
  BOY.setPose({ clip, from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, neck: o.neck, head: o.head }); BOY.setFace({ blink: blink(t), ...(o.face || {}) }); }
// contact time + where the kicker must stand so his right foot meets the ball at P0
const KICK = (() => { let best = 0, bt = 1, prev = null; const d = 1 / 60;
  for (let t = 0.2; t < 4.8; t += d) { BOY.tick(t); BOY.root.position.set(0, 0, 0); BOY.root.rotation.set(0, 0, 0); BOY.setPose({ clip: CL['kimodo/fb_kick'], from: 0, speed: 1, travel: true });
    const p = (BOY.B.RightToeBase || BOY.B.RightFoot).getWorldPosition(V()); if (prev && p.y < 0.14) { const v = p.distanceTo(prev) / d; if (v > best) { best = v; bt = t; } } prev = p; }
  BOY.tick(bt); BOY.setPose({ clip: CL['kimodo/fb_kick'], from: 0, speed: 1, travel: true }); const toe = (BOY.B.RightToeBase || BOY.B.RightFoot).getWorldPosition(V());
  return { t: bt, off: V(P0.x - toe.x - 0.05, 0, P0.z - toe.z - 0.1) }; })();
window.__kick = [KICK.t, KICK.off.x, KICK.off.z]; const OFF = {}; function offFor(from) { const k = from.toFixed(3); if (OFF[k]) return OFF[k];
  BOY.tick(KICK.t - from); BOY.root.position.set(0, 0, 0); BOY.root.rotation.set(0, 0, 0); BOY.setPose({ clip: CL['kimodo/fb_kick'], from, speed: 1, travel: true });
  const toe = (BOY.B.RightToeBase || BOY.B.RightFoot).getWorldPosition(V()); return (OFF[k] = V(P0.x - toe.x - 0.05, 0, P0.z - toe.z - 0.1)); }
console.log('kick contact', KICK.t.toFixed(2), KICK.off.toArray().map(v => v.toFixed(2)).join(','));

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 300);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.6; envDone = true; }
  BOY.root.visible = false; ball.g.visible = false; trail.visible = false; faceKey.intensity = 0; net.bulge(V(), 0);
  const xr = !!o.xr; scene.fog = xr || o.board ? null : FOG; sky.visible = !xr && !o.board; scene.background = xr ? studioBg : o.board ? new THREE.Color(0x0c2414) : null; xset.visible = xr; board.g.visible = !!o.board; WORLD.forEach(w => w.visible = !xr && !o.board);
  sun.intensity = xr ? 0 : 3.0; hemi.intensity = xr ? 0 : 1.0; spinRing.visible = false; airArrow.visible = ballArrow.visible = false; trLines.visible = xr; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.0 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);
const kt0 = Math.max(0, KICK.t - 0.9);   // contact lands ~0.9 s in (between "shoots" and "wall")

// ======================= shots (one per voice line) =======================
const FN = [
  // 0 "He shoots straight at the wall... and the ball bends right around it."
  (t, T) => { base(t); const cut = T.dur * 0.48, ct = kt0 + t, a = ct - KICK.t;
    boy(t, CL['kimodo/fb_kick'], { from: kt0, speed: 1, travel: true, at: offFor(kt0), face: { brow: -0.3, blink: blink(t) } }); const s = flight(a);
    if (t < cut) { const hp = BOY.headPos(); key(hp.clone().add(V(-1, 0.6, -2)), hp, 0.6);
      if (a < 0.04) shotCam(L3(V(-4.4, 0.95, -0.8), V(-4.1, 0.95, -0.65), smooth(t / 0.9)).add(hand(t)), V(0, 0.8, -0.55), 40, -0.02);
      else shotCam(V(-0.35, 1.35, -3.4).add(hand(t)), V(0.9, 1.1, 9), 38, -0.02); return { exposure: 1.0, bloom: 0.3 }; }
    // reverse angle from behind the goal: the ball comes round the wall into the top corner
    shotCam(V(-4.6, 1.7, GOALZ + 5.2), L3(V(1.6, 1.6, 10), V(-2.6, 1.9, GOALZ), smooth(range(t - cut, 0, Math.max(0.3, (KICK.t + FLIGHT - kt0) - cut)))), 34, 0.03); showTrail(s, 0.0);
    return { exposure: 1.0, bloom: 0.3 }; },
  // 1 "That's not magic. It's spin." — slow-motion, the camera rides beside the spinning ball
  (t, T) => { base(t); const s = 0.25 + 0.3 * (t / T.dur); ballAt(path(s), t * 9); const p = path(s), q = path(s + 0.02), dir = q.clone().sub(p).normalize();
    shotCam(p.clone().add(V(-dir.z, 0, dir.x).multiplyScalar(-0.75)).add(V(0, 0.12, 0)).addScaledVector(dir, -0.25), p, 30, 0.04); showTrail(s, 0.6);
    return { exposure: 1.0, bloom: 0.35, dof: { focus: 0.8, aperture: 0.006, maxblur: 0.012 } }; },
  // 2 "Hit the ball off-centre, and it spins as it flies." — low close on the strike, slowed down
  (t, T) => { base(t); const ct = KICK.t - 0.35 + t * 0.32, a = ct - KICK.t; const f2 = KICK.t - 0.35; boy(t * 0.32, CL['kimodo/fb_kick'], { from: f2, speed: 1, travel: true, at: offFor(f2) });
    if (a < 0) ballAt(P0, 0); else ballAt(path(a / FLIGHT * 0.3 * 1), a * 55 * 0.6);
    shotCam(V(-1.0, 0.3, -0.25 + t * 0.04), V(0.05, 0.16, 0.05), 34, -0.03); return { exposure: 1.0, bloom: 0.3, dof: { focus: 0.9, aperture: 0.004, maxblur: 0.01 } }; },
  // 3 "One side spins with the air rushing past. The other side spins against it." — wind tunnel, top view, green fast side / orange slow side
  (t, T) => { base(t, { xr: true }); bigBall.rotation.y = t * 2.4; flow(t + 3, GAM, smooth(range(t, 0.6, 0.8))); spinRing.visible = true; spinRing.rotation.y = -t * 0.8;
    const c2 = T.dur * 0.5; if (t < c2) { const k = smooth(t / c2); shotCam(XR.clone().add(L3(V(0.0, 6.2, 0.3), V(0.0, 5.4, 0.25), k)), XR, 40, 0); CAM.up.set(0, 0, -1); CAM.lookAt(XR); }
    else { const k = smooth((t - c2) / (T.dur - c2)); shotCam(XR.clone().add(L3(V(-3.2, 2.6, 3.4), V(-2.7, 2.2, 2.8), k)), XR.clone().add(V(0, -0.2, 0)), 40, -0.03); }
    return { exposure: 1.0, bloom: 0.5 }; },
  // 4 "So the air gets flung off the back, to one side." — behind the ball, the wake bends away
  (t, T) => { base(t, { xr: true }); bigBall.rotation.y = (t + 3) * 2.4; flow(t + 6, GAM, 1); arrowsAt(smooth(range(t, 0.6, 0.6)), 0);
    shotCam(XR.clone().add(L3(V(1.4, 3.6, -4.6), V(1.0, 3.2, -4.0), smooth(t / T.dur))), XR.clone().add(V(-0.4, 0, -1.2)), 42, 0.02); return { exposure: 1.0, bloom: 0.5 }; },
  // 5 "Push air one way... and the air pushes the ball the other way." — two arrows; then the real ball bends on the pitch
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t, { xr: true }); bigBall.rotation.y = (t + 6) * 2.4; flow(t + 9, GAM, 1); arrowsAt(1, smooth(range(t, 0.5, 0.5)));
      shotCam(XR.clone().add(V(0.4, 6.0, -0.4)), XR.clone().add(V(0.2, 0, -0.4)), 44, 0); CAM.up.set(0, 0, -1); CAM.lookAt(XR.clone().add(V(0.2, 0, -0.4))); return { exposure: 1.0, bloom: 0.5 }; }
    base(t); const a = (t - cut) * 0.8; const s = flight(a * 1.0 + 0.05); showTrail(s, 1, 0.09);
    shotCam(V(2.4, 14, 6), V(0.6, 0, 10), 48, 0); return { exposure: 1.0, bloom: 0.3 }; },
  // 6 "Scientists call it the Magnus effect." — ball whips past a low camera in slow motion
  (t, T) => { base(t); const s = 0.53 + 0.12 * (t / T.dur); ballAt(path(s), t * 10); showTrail(s, 0.5);
    const p = path(0.6); shotCam(p.clone().add(V(-2.4, -0.35, 0.3)), path(s), 30, -0.04); return { exposure: 1.0, bloom: 0.35 }; },
  // 7 "Roberto Carlos used it in 1997 to bend a free kick from thirty-five metres." — top-down board, the path draws itself
  (t, T) => { const c2 = T.dur * 0.56; if (t >= c2) { base(t); const a = (t - c2) * 0.9 - 0.1; const sf = flight(a); showTrail(sf, 1, 0.07);
      shotCam(L3(V(-3.5, 6.5, -6), V(-3.0, 6.0, -4.8), smooth((t - c2) / (T.dur - c2))), V(0.8, 0.5, 11), 42, 0.02); return { exposure: 1.0, bloom: 0.3 }; }
    base(t, { board: true }); const k = smooth(range(t, 0.3, c2 * 0.75)); board.set(k, smooth(range(t, 0.2, 0.4)) * (1 - smooth(range(t, 1.6, 0.5))));
    const h = 58 - 6 * smooth(t / T.dur), c0 = BOARD.clone().add(V(6, 0, -20)); shotCam(c0.clone().add(V(0, h, 0.01)), c0, 44, 0); CAM.up.set(0, 0, -1); CAM.lookAt(c0);
    return { exposure: 1.0, bloom: 0.45 }; },
  // 8 "Could you bend one like that? Tell me below." — the kicker, ball under his arm, grins at us
  (t, T) => { base(t); boy(t, CL['kimodo/fb_holdgrin'], { from: 0.6, speed: 0.9, at: V(0, 0, 2), ry: Math.PI, face: { smile: 0.3 + 0.6 * smooth(range(t, 0.4, 0.6)), brow: 0.25, blink: blink(t + 0.4) } });
    const rf = (BOY.B.RightToeBase || BOY.B.RightFoot).getWorldPosition(V()); ballAt(V(rf.x - 0.12, R, rf.z - 0.2), 0.3);
    const hp = BOY.headPos(); key(hp.clone().add(V(0.5, 0.5, -1.8)), hp, 1);
    shotCam(L3(hp.clone().add(V(0.25, -0.15, -1.9)), hp.clone().add(V(0.22, -0.18, -1.55)), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.2, 0)), 38, 0.02);
    return { exposure: 1.02, dof: { focus: 1.7, aperture: 0.003, maxblur: 0.01 } }; },
];
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(W(1, 0.5), b[1][1], 'SPIN', 90);
  lab(W(2, 0.35), b[2][1], 'OFF-CENTRE', 60);
  lab(W(3, 0.35), W(3, 0.7), 'WITH THE AIR', 54); lab(W(3, 0.7), b[3][1], 'AGAINST IT', 58);
  lab(W(4, 0.4), b[4][1], 'AIR FLUNG SIDEWAYS', 46);
  lab(W(5, 0.25), W(5, 0.55), 'PUSH = PUSH BACK', 54);
  lab(W(6, 0.15), b[6][1], 'MAGNUS EFFECT', 60);
  lab(W(7, 0.3), W(7, 0.56), '1997 · 35 METRES', 52);
  lab(W(8, 0.4), b[8][1], 'COULD YOU? 👇', 60); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { BOY, ball, CAM, KICK, THREE };
