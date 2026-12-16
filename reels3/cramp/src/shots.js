// "Why Do Footballers Get Cramp?" — AH FOOTBALL reel 6 (real-people pipeline, clarity-patched: true 1080x1920).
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

const CLIPN = ['kimodo/fb_sprint', 'kimodo/fb_cramp', 'kimodo/fb_stretch', 'kimodo/fb_tired', 'kimodo/fb_holdgrin'];
const MISSING = [];
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast([QS.get('boy') || 'real_teen'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 17; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;
// ======================= the night match pitch under floodlights =======================
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0x0b1424, 0.012); scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
let envDone = false;
const sky = (() => { const m = new THREE.MeshBasicMaterial({ map: hdr, side: THREE.BackSide, fog: false, depthWrite: false });
  m.color.setRGB(0.07, 0.09, 0.16); const s = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); return s; })();
scene.userData.sky = sky;
const pitchTex = (() => { const [c, x] = canvas(1024, 1024);
  for (let i = 0; i < 16; i++) { x.fillStyle = i % 2 ? '#2f7a32' : '#3a8a3c'; x.fillRect(0, i * 64, 1024, 64); }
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

// floodlights: four towers, a bright bank on each, stadium haze
const flood = []; { const pm = new THREE.MeshStandardMaterial({ color: 0x8a8f98, metalness: 0.7, roughness: 0.4 });
  for (const [x, z] of [[-26, -8], [26, -8], [-26, 30], [26, 30]]) { const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.4, 24, 10), pm); pole.position.set(x, 12, z); scene.add(pole);
    const bank = new THREE.Mesh(new THREE.BoxGeometry(4, 2.2, 0.4), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false })); bank.position.set(x * 0.98, 24.5, z); bank.lookAt(0, 0, 10); scene.add(bank);
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: (() => { const [c, g] = canvas(128, 128); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,240,1)'); r.addColorStop(0.3, 'rgba(255,250,220,0.35)'); r.addColorStop(1, 'rgba(255,250,220,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })(), transparent: true, depthWrite: false, fog: false }));
    glow.scale.setScalar(14); glow.position.copy(bank.position); scene.add(glow);
    const L = new THREE.SpotLight(0xf4f6ff, 900, 90, 0.45, 0.6, 1.4); L.position.copy(bank.position); L.target.position.set(0, 0, 8); scene.add(L, L.target); flood.push(L); }
  flood[0].castShadow = true; flood[0].shadow.mapSize.set(2048, 2048); flood[0].shadow.bias = -0.0003; flood[0].shadow.camera.near = 5; flood[0].shadow.camera.far = 80; }
const hemi = new THREE.HemisphereLight(0x5a6c99, 0x1c2a1c, 0.6); scene.add(hemi);
const faceKey = new THREE.SpotLight(0xfff1e4, 0, 8, 0.5, 0.7, 1.2); scene.add(faceKey, faceKey.target);
const WORLD = scene.children.filter(o => o !== sky && !o.isLight && !(o.parent && o.parent.isLight) && o !== faceKey.target);
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.11, 48, 32), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.4, clearcoat: 0.6 })); ball.castShadow = true; ball.position.set(1.6, 0.11, 4.2); scene.add(ball);

// ======================= the muscle (bright studio, high above): fibres + nerve with travelling pulses =======================
const XR = V(0, 60, 0);
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const studioBg = new THREE.Color(0x2a1830);
xset.add(new THREE.HemisphereLight(0xffe8ee, 0x402030, 1.4)); { const d = new THREE.DirectionalLight(0xffffff, 2.0); d.position.set(2, 3, 4); xset.add(d); }
const NF = 46, FL = 2.6, fibres = [];
const fibreGeo = (() => { const pts = []; for (let i = 0; i <= 16; i++) { const y = i / 16; pts.push(new THREE.Vector2(0.075 * Math.sin(Math.PI * y) ** 0.6 + 0.006, (y - 0.5) * FL)); } return new THREE.LatheGeometry(pts, 14); })();
const fibreMat = new THREE.MeshPhysicalMaterial({ color: 0xd8576a, roughness: 0.45, sheen: 0.6, sheenColor: new THREE.Color(1, 0.6, 0.6), clearcoat: 0.3, emissive: 0x400010 });
for (let i = 0; i < NF; i++) { const a = i * 2.39996, r = 0.62 * Math.sqrt((i + 0.5) / NF); const m = new THREE.Mesh(fibreGeo, fibreMat); m.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); m.userData.ph = rnd() * 6.28; xset.add(m); fibres.push(m); }
const tendonM = new THREE.MeshPhysicalMaterial({ color: 0xf3ead8, roughness: 0.35, sheen: 0.5, clearcoat: 0.4 });
const tendons = [1, -1].map(sg => { const m = new THREE.Mesh(new THREE.CylinderGeometry(sg > 0 ? 0.08 : 0.62, sg > 0 ? 0.62 : 0.08, 0.9, 32), tendonM); m.position.y = sg * (FL * 0.5 + 0.3); xset.add(m);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 1.2, 16), tendonM); c.position.y = sg * (FL * 0.5 + 1.3); xset.add(c); return [m, c]; });
const sheath = new THREE.Mesh(new THREE.CapsuleGeometry(0.78, FL * 0.55, 8, 32), new THREE.MeshPhysicalMaterial({ color: 0xffb3c0, transparent: true, opacity: 0.16, roughness: 0.2, depthWrite: false })); xset.add(sheath);
// nerve: a yellow cable coming in from the side, branching onto the fibres
const nerveMat = new THREE.MeshBasicMaterial({ color: 0xffd24a });
const nervePts = [V(-2.6, 1.6, 0.4), V(-1.6, 1.0, 0.5), V(-0.9, 0.4, 0.6), V(-0.4, 0.1, 0.62)];
const nerveCurve = new THREE.CatmullRomCurve3(nervePts); xset.add(new THREE.Mesh(new THREE.TubeGeometry(nerveCurve, 40, 0.035, 8), nerveMat));
const branches = []; for (let k = 0; k < 7; k++) { const end = fibres[(k * 6 + 3) % NF].position.clone().add(V(0, (k % 3 - 1) * 0.4, 0)); end.z += 0.05;
  const c = new THREE.CatmullRomCurve3([V(-0.4, 0.1, 0.62), L3(V(-0.4, 0.1, 0.62), end, 0.5).add(V(0, 0.1, 0.25)), end]); branches.push(c); xset.add(new THREE.Mesh(new THREE.TubeGeometry(c, 20, 0.014, 6), nerveMat)); }
const PULSES = Array.from({ length: 24 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: (() => { const [c, g] = canvas(64, 64); const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.4, 'rgba(255,230,120,0.8)'); r.addColorStop(1, 'rgba(255,200,80,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); s.scale.setScalar(0.22); xset.add(s); return s; });
// rate: pulses per second; jitter: 0 steady .. 1 erratic; squeeze: 0 relaxed .. 1 locked short; heat: colour toward angry red
function muscle(t, o = {}) { const rate = o.rate ?? 1.2, jit = o.jit ?? 0, sq = o.squeeze ?? 0, heat = o.heat ?? 0;
  const cyc = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * (o.beat ?? 0.6));
  const c = sq > 0 ? sq : (o.pulse ? 0.35 * cyc : 0);
  fibres.forEach((f, i) => { const tr = (o.tremor ?? 0) * Math.sin(t * 60 + f.userData.ph * 7) * 0.03; f.scale.set(1 + c * 0.55 + tr, 1 - c * 0.38 + tr, 1 + c * 0.55 + tr); f.rotation.y = f.userData.ph; });
  sheath.scale.set(1 + c * 0.35, 1 - c * 0.3, 1 + c * 0.35); tendons.forEach(([m, cc], i) => { const sg = i ? -1 : 1; m.position.y = sg * (FL * 0.5 * (1 - c * 0.38) + 0.3); cc.position.y = sg * (FL * 0.5 * (1 - c * 0.38) + 1.3); });
  fibreMat.color.setRGB(lerp(0.85, 0.95, heat), lerp(0.34, 0.12, heat), lerp(0.42, 0.14, heat)); fibreMat.emissive.setRGB(0.25 * heat + 0.05, 0.02, 0.02);
  PULSES.forEach((p, i) => { const per = 1 / rate, ph0 = (i / PULSES.length) * 8 * per + (jit ? Math.sin(i * 12.9) * jit * per : 0); const a = ((t + ph0) % (per * 8)) / per;   // each pulse lives 1 "per"
    if (a > 1) { p.visible = false; return; } p.visible = true; const br = branches[i % branches.length];
    p.position.copy(a < 0.6 ? nerveCurve.getPoint(a / 0.6) : br.getPoint((a - 0.6) / 0.4)); p.scale.setScalar(0.22 * (1 + jit * 0.6 * Math.sin(t * 40 + i))); p.material.opacity = jit ? 0.6 + 0.4 * Math.sin(t * 31 + i * 3) : 1; }); }
const DROPS = Array.from({ length: 30 }, (_, i) => { const salt = i % 3 === 0; const m = new THREE.Mesh(salt ? new THREE.BoxGeometry(0.09, 0.09, 0.09) : new THREE.SphereGeometry(0.07, 18, 12),
  salt ? new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, emissive: 0x333333 }) : new THREE.MeshPhysicalMaterial({ color: 0x6fc3ff, roughness: 0.05, clearcoat: 1, emissive: 0x0a3a66 })); m.userData = { a: rnd() * 6.28, y: (rnd() - 0.5) * 2, sp: 0.4 + rnd() * 0.5, ph: rnd() * 3 }; xset.add(m); m.visible = false; return m; });
function losses(t, k) { DROPS.forEach(d => { const u = d.userData, r = 0.7 + ((t * u.sp + u.ph) % 3) * 0.9; d.position.set(Math.cos(u.a) * r, u.y, Math.sin(u.a) * r); d.rotation.set(t + u.a, t * 0.7, 0); d.visible = k > 0; d.scale.setScalar(clamp(3 - (r - 0.7)) * 0.4 + 0.6); }); }
// ======================= people =======================
const BOY = makeReal({ who: QS.get('boy') || 'real_teen', clip: CL['kimodo/fb_kick'], idle: [0, 1] }); scene.add(BOY.root);
const blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
function boy(t, clip, o = {}) { BOY.root.visible = true; BOY.tick(t); BOY.root.position.copy(o.at || V()); BOY.root.rotation.set(0, o.ry || 0, 0);
  BOY.setPose({ clip, from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, neck: o.neck, head: o.head }); BOY.setFace({ blink: blink(t), ...(o.face || {}) }); }
// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 300);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);

function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.12; envDone = true; }
  BOY.root.visible = false; faceKey.intensity = 0; calfGlow.visible = false; DROPS.forEach(d => d.visible = false);
  const xr = !!o.xr; scene.fog = xr ? null : FOG; sky.visible = !xr; scene.background = xr ? studioBg : null; xset.visible = xr; WORLD.forEach(w => w.visible = !xr); ball.visible = !xr;
  flood.forEach(L => L.intensity = xr ? 0 : 900); hemi.intensity = xr ? 0 : 0.6; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.0 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);
// red glow on the calf while it cramps
const calfGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: (() => { const [c, g] = canvas(128, 128); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,60,40,0.95)'); r.addColorStop(1, 'rgba(255,20,20,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
calfGlow.material.depthTest = false; calfGlow.renderOrder = 50; scene.add(calfGlow);
function glowCalf(t, k = 1) { const p = BOY.B.RightLeg.getWorldPosition(V()).lerp(BOY.B.RightFoot.getWorldPosition(V()), 0.35); calfGlow.position.copy(p); calfGlow.scale.setScalar(0.5 + 0.08 * Math.sin(t * 14)); calfGlow.material.opacity = k * (0.75 + 0.25 * Math.sin(t * 9)); calfGlow.visible = k > 0.01; }
// sweat drops sliding off the face
const SWEAT = Array.from({ length: 8 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.0045, 10, 8), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, transmission: 0, clearcoat: 1, metalness: 0.2 })); scene.add(m); return m; });
function sweat(t) { const hp = BOY.headPos(), q = BOY.B.Head.getWorldQuaternion(new THREE.Quaternion());
  SWEAT.forEach((s, i) => { const ph = (t * 0.7 + i * 0.37) % 1.6; const side = (i % 2 ? 1 : -1) * (0.035 + (i % 4) * 0.008); const loc = V(side, 0.04 - ph * 0.09, 0.075 - ph * 0.01).applyQuaternion(q);
    s.position.copy(hp).add(loc); if (ph > 1.0) s.position.y -= (ph - 1.0) ** 2 * 3; s.visible = true; }); }
const SPOT = V(0, 0, 0);   // where he goes down

const FN = [
  // 0 "Ninety minutes in, he sprints... and his calf locks solid."
  (t, T) => { base(t); const cut = T.dur * 0.42;
    if (t < cut) { boy(t, CL['kimodo/fb_sprint'], { from: 0.3, speed: 1, travel: true, at: V(0, 0, -3.5), face: { brow: -0.4, jaw: 0.25, blink: blink(t) } });
      const hp = BOY.headPos(); key(hp.clone().add(V(1.2, 0.5, 2)), hp, 0.7); const hz = BOY.B.Hips.getWorldPosition(V());
      shotCam(V(hz.x + 1.6, 1.25, hz.z + 3.4).add(hand(t, 2)), V(hz.x, 1.05, hz.z), 40, 0.03); return { exposure: 1.0, bloom: 0.45 }; }
    const a = t - cut; boy(a, CL['kimodo/fb_cramp'], { from: 2.4, speed: 0.95, travel: true, at: SPOT, face: { brow: 0.6, worry: 0.9, jaw: 0.3, blink: 0 } }); glowCalf(a, smooth(range(a, 0.3, 0.3)));
    const hp = BOY.headPos(); key(hp.clone().add(V(0.8, 0.6, 1.8)), hp, 1); const hz = BOY.B.Hips.getWorldPosition(V());
    shotCam(V(hz.x + 1.2, 0.85, hz.z + 2.6).add(hand(a, 2.5)), V(hz.x, 0.65, hz.z), 40, -0.05); return { exposure: 1.0, bloom: 0.5 }; },
  // 1 "That's a cramp." — on the grass, holding the calf
  (t, T) => { base(t); boy(t, CL['kimodo/fb_cramp'], { from: 4.6, speed: 0.4, travel: true, at: SPOT, face: { brow: 0.7, worry: 1, jaw: 0.35, blink: blink(t) } }); glowCalf(t, 1);
    const hz = BOY.B.Hips.getWorldPosition(V()), hp = BOY.headPos(); key(hp.clone().add(V(0.6, 0.6, 1.2)), hp, 1);
    shotCam(L3(V(hz.x + 0.9, 0.75, hz.z + 1.5), V(hz.x + 0.75, 0.7, hz.z + 1.25), smooth(t / T.dur)), L3(hp, calfGlow.position, 0.5), 38, 0.03); return { exposure: 1.0, bloom: 0.55 }; },
  // 2 "Inside the muscle, millions of fibres pull and relax, on command from nerves."
  (t, T) => { base(t, { xr: true }); muscle(t, { rate: 1.3, pulse: true, beat: 0.8 }); const k = smooth(t / T.dur);
    const c2 = T.dur * 0.5; if (t < c2) shotCam(XR.clone().add(L3(V(3.6, 1.8, 7.0), V(2.6, 1.2, 5.8), smooth(t / c2))), XR.clone().add(V(-0.4, 0.2, 0)), 40, 0.03);
    else shotCam(XR.clone().add(L3(V(-1.2, 0.5, 2.2), V(-0.9, 0.35, 1.8), smooth((t - c2) / (T.dur - c2)))), XR.clone().add(V(-0.45, 0.15, 0.55)), 40, -0.04); return { exposure: 1.0, bloom: 0.6 }; },
  // 3 "After a long, hard match, those nerves get tired and jumpy." — tired player, then erratic pulses
  (t, T) => { const cut = T.dur * 0.45;
    if (t < cut) { base(t); boy(t, CL['kimodo/fb_tired'], { from: 0.3, speed: 0.8, at: V(0, 0, 3), face: { brow: 0.3, worry: 0.6, jaw: 0.3, blink: blink(t) } }); 
      const hp = BOY.headPos(); key(hp.clone().add(V(0.6, 0.5, 1.5)), hp, 1.1); shotCam(hp.clone().add(V(0.35, -0.05, 1.1)).add(hand(t)), hp.clone().add(V(0, -0.05, 0)), 36, 0.02); return { exposure: 1.0, dof: { focus: 1.15, aperture: 0.003, maxblur: 0.01 } }; }
    base(t, { xr: true }); muscle(t, { rate: 2.2, jit: 1, pulse: true, beat: 1.2, heat: 0.3 });
    shotCam(XR.clone().add(V(-3.4, 1.6, 4.4)), XR.clone().add(V(-0.8, 0.4, 0.3)), 40, -0.03); return { exposure: 1.0, bloom: 0.7 }; },
  // 4 "They keep firing... and the muscle can't switch off." — locked short, trembling, red
  (t, T) => { base(t, { xr: true }); const k = smooth(range(t, 0.2, 0.8)); muscle(t, { rate: 4, jit: 0.8, squeeze: 0.2 + 0.8 * k, tremor: k, heat: k });
    shotCam(XR.clone().add(L3(V(2.6, 0.6, 5.6), V(2.0, 0.4, 4.6), smooth(t / T.dur))).add(hand(t, 3 * k)), XR, 40, 0.04); return { exposure: 1.0, bloom: 0.7 }; },
  // 5 "Losing lots of sweat may make it worse." — water drops and salt crystals drift out of the muscle
  (t, T) => { base(t, { xr: true }); muscle(t, { rate: 2.4, jit: 0.6, pulse: true, beat: 1, heat: 0.5 }); losses(t, 1);
    shotCam(XR.clone().add(L3(V(-1.6, 0.8, 6.2), V(-1.2, 0.6, 5.4), smooth(t / T.dur))), XR.clone().add(V(0.6, 0.2, 0)), 40, -0.03); return { exposure: 1.0, bloom: 0.6 }; },
  // 6 "The fix? Stretch it. Pull the toes up, and the muscle lets go." — stretch on the grass, then the fibres relax
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t); boy(t, CL['kimodo/fb_stretch'], { from: 0.6, speed: 0.9, at: SPOT, face: { brow: 0.4, worry: 0.6 * (1 - smooth(range(t, 1.0, 0.6))), blink: blink(t) } }); glowCalf(t, 1 - smooth(range(t, 0.6, 0.8)));
      const hz = BOY.B.Hips.getWorldPosition(V()), hp = BOY.headPos(); key(hp.clone().add(V(0.8, 0.8, 1.4)), hp, 1); shotCam(V(hz.x + 1.6, 0.7, hz.z + 1.0).add(hand(t)), L3(hp, BOY.B.RightFoot.getWorldPosition(V()), 0.5), 40, 0.02);
      return { exposure: 1.0, bloom: 0.45 }; }
    base(t, { xr: true }); const k = smooth(range(t - cut, 0, 0.9)); muscle(t, { rate: 1.0, squeeze: Math.max(0.001, 1 - k), heat: 1 - k, tremor: 1 - k });
    shotCam(XR.clone().add(V(3.0, 0.8, 5.4)), XR, 40, 0.02); return { exposure: 1.0, bloom: 0.55 }; },
  // 7 "Then rest, and drink."
  (t, T) => { base(t); boy(t + 2.6, CL['kimodo/fb_tired'], { from: 0.3, speed: 0.8, at: V(0, 0, 3), face: { brow: 0.2, smile: 0.2, blink: blink(t) } });
    const hp = BOY.headPos(); key(hp.clone().add(V(0.6, 0.6, 1.6)), hp, 1); const hz = BOY.B.Hips.getWorldPosition(V());
    shotCam(V(hz.x + 0.7, 1.25, hz.z + 2.4), V(hz.x, 1.05, hz.z), 40, 0.02); return { exposure: 1.0, bloom: 0.4 }; },
  // 8 "Ever had one mid-game? Tell me below."
  (t, T) => { base(t); boy(t, CL['kimodo/fb_holdgrin'], { from: 0.6, speed: 0.9, at: V(0, 0, 3), face: { smile: 0.3 + 0.6 * smooth(range(t, 0.4, 0.6)), brow: 0.25, blink: blink(t + 0.4) } });
    const hp = BOY.headPos(); key(hp.clone().add(V(0.5, 0.5, 1.8)), hp, 1.1);
    shotCam(L3(hp.clone().add(V(0.25, -0.2, 1.9)), hp.clone().add(V(0.22, -0.2, 1.55)), smooth(t / T.dur)).add(hand(t)), hp.clone().add(V(0, -0.22, 0)), 38, 0.02);
    return { exposure: 1.02, dof: { focus: 1.7, aperture: 0.003, maxblur: 0.01 } }; },
];
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(W(1, 0.3), b[1][1], 'CRAMP', 90);
  lab(W(2, 0.55), b[2][1], 'NERVE → FIBRES', 52);
  lab(W(3, 0.5), b[3][1], 'TIRED NERVES', 60);
  lab(W(4, 0.35), b[4][1], "CAN'T SWITCH OFF", 52);
  lab(W(5, 0.3), b[5][1], 'WATER + SALT LOST', 50);
  lab(W(6, 0.2), W(6, 0.55), 'STRETCH IT', 64); lab(W(6, 0.6), b[6][1], 'MUSCLE LETS GO', 56);
  lab(W(7, 0.2), b[7][1], 'REST + DRINK', 60);
  lab(W(8, 0.4), b[8][1], 'EVER HAD ONE? 👇', 56); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { BOY, CAM, THREE };
