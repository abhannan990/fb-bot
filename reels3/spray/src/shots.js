// "Why the Referee Spray Disappears" — AH FOOTBALL reel 7 (real-people pipeline).
// ONE golden-hour pitch (referee = real_grandpa in black, a wall of two real players in red, Kimodo mocap) with a foam line made of
// instanced bubbles + ONE studio (x-ray spray can with water / gas / soap, nozzle foam, macro bubbles that pop).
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

const CLIPN = ['quaternius/q_Crouch_Fwd_Loop', 'kimodo/fb_spray', 'kimodo/fb_creep', 'kimodo/fb_point', 'kimodo/fb_tired', 'quaternius/q_Walk_Loop'];
const MISSING = [];
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast(['real_teen', 'real_dad', 'real_grandpa'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 11; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;

// ======================= the sunny pitch =======================
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0xe9c9a2, 0.007); scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/qwantani_dusk_2_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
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
const GOALZ = 20;
const net = (() => { const wm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 });
  const post = (x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.44, 16), wm); p.position.set(x, 1.22, GOALZ); p.castShadow = true; scene.add(p); };
  post(-3.66); post(3.66); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7.44, 16), wm); bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.44, GOALZ); bar.castShadow = true; scene.add(bar);
  const geo = new THREE.PlaneGeometry(7.32, 2.44, 60, 24); const base = geo.attributes.position.array.slice();
  const nm = new THREE.MeshStandardMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.6, visible: false }); const m = new THREE.Mesh(geo, nm); m.position.set(0, 1.22, GOALZ + 1.6); scene.add(m);
  return { bulge(at, k) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1]; const d2 = (x - at.x) ** 2 + (y + 1.22 - at.y) ** 2; p.setZ(i, k * 0.7 * Math.exp(-d2 / 0.5)); } p.needsUpdate = true; } }; })();
const LINEZ = 9.15;   // the spray line, 9.15 m from the ball at z = 0
const sun = new THREE.DirectionalLight(0xffc27a, 3.2); sun.position.set(-9, 4.5, -6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 40 }); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.target.position.set(0, 0, 9); scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xffe2c4, 0x5a6a3a, 1.1); scene.add(hemi);
const faceKey = new THREE.SpotLight(0xfff1e4, 0, 8, 0.5, 0.7, 1.2); scene.add(faceKey, faceKey.target);
const WORLD = scene.children.filter(o => o !== sky && !o.isLight && o !== sun.target && o !== faceKey.target);   // the pitch, hidden in the studio/board shots

// ======================= the foam line: instanced bubbles in a 0.12 m band at z = LINEZ =======================
const LX0 = -2.2, LX1 = 3.2, NB = 14000;
const bubGeo = new THREE.SphereGeometry(1, 10, 8);
const foamMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.25, emissive: 0x9a9a9a, emissiveIntensity: 0.35 });
const foam = new THREE.InstancedMesh(bubGeo, foamMat, NB); foam.frustumCulled = false; foam.castShadow = false; scene.add(foam);
const FB = Array.from({ length: NB }, () => { const x = LX0 + rnd() * (LX1 - LX0), w = (rnd() - 0.5) * 0.12 * (1 + 0.3 * Math.sin(x * 7)); const r = 0.005 + rnd() ** 2 * 0.013;
  return { x, z: LINEZ + w, y: 0.012 + r * 0.7 + rnd() * 0.02 * (1 - Math.abs(w) / 0.08), r, pop: rnd() }; });
const M4 = new THREE.Matrix4(), Q0 = new THREE.Quaternion(), ZERO = V(0, 0, 0);
// drawn: foam exists for x in [drawA, drawB]; gone: 0..1, fraction of bubbles popped
function foamLine(drawA, drawB, gone = 0) { foam.visible = true; for (let i = 0; i < NB; i++) { const b = FB[i]; let s = b.r;
    if (b.x < drawA || b.x > drawB) s = 0; else { const p = clamp((gone * 1.25 - b.pop * 1.0) / 0.25); s *= p >= 1 ? 0 : 1 + 0.25 * Math.sin(p * Math.PI) - p * 0.4; }
    M4.compose(s > 0 ? V(b.x, b.y, b.z) : ZERO, Q0, V(s, s * 0.85, s)); foam.setMatrixAt(i, M4); } foam.instanceMatrix.needsUpdate = true; }

// ======================= people =======================
const tint = (P, col) => P.root.traverse(o => { if (o.isMesh && /suit|shirt|sweater|tshirt|jacket/i.test(o.name)) { o.material = o.material.clone(); o.material.color = new THREE.Color(col); } });
const REF = makeReal({ who: 'real_grandpa', clip: CL['quaternius/q_Crouch_Fwd_Loop'], idle: [0, 1] }); scene.add(REF.root); tint(REF, 0x1a1a1e);
const P1 = makeReal({ who: 'real_teen', clip: CL['kimodo/fb_creep'], idle: [0, 1] }); scene.add(P1.root); tint(P1, 0xc8222a);
const P2 = makeReal({ who: 'real_dad', clip: CL['kimodo/fb_creep'], idle: [0, 1] }); scene.add(P2.root); tint(P2, 0xc8222a);
const blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
function pose(P, t, clip, o = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(o.at || V()); P.root.rotation.set(0, o.ry || 0, 0);
  P.setPose({ clip, from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, neck: o.neck, head: o.head }); P.setFace({ blink: blink(t + (o.bo || 0)), ...(o.face || {}) }); }
// the small spray can in the referee's right hand
const canMat = new THREE.MeshStandardMaterial({ color: 0xf4f4f0, roughness: 0.35, metalness: 0.3 }), bandMat = new THREE.MeshStandardMaterial({ color: 0x1d9a4a, roughness: 0.4 });
const CAN = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.22, 24), canMat); CAN.add(b);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0365, 0.0365, 0.07, 24), bandMat); band.position.y = 0.02; CAN.add(band);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.016, 0.03, 16), new THREE.MeshStandardMaterial({ color: 0x222222 })); cap.position.y = -0.115; CAN.add(cap); }
scene.add(CAN);
const STREAM = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.006, 1, 16, 1, true), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3, depthWrite: false, fog: false })); scene.add(STREAM); STREAM.visible = false;
const handPos = P => (P.B.RightHand || P.B.RightForeArm).getWorldPosition(V());
function canInHand(P) { const h = handPos(P); CAN.position.copy(h).add(V(0, -0.04, 0)); CAN.rotation.set(0.1, 0, 0); CAN.visible = true; }
const SPS = 0.55;   // crouch-walk speed
// referee spray placement: sample the hand path once, place him so the can runs along the line z = LINEZ, x from +1.3 toward -1.3
const SPR = (() => { const pts = []; for (let t = 0; t <= 6; t += 0.1) { REF.tick(t); REF.root.position.set(0, 0, 0); REF.root.rotation.set(0, 0, 0); REF.setPose({ clip: CL['quaternius/q_Crouch_Fwd_Loop'], from: 0, speed: SPS, travel: true }); pts.push([t, handPos(REF)]); }
  const mid = pts[Math.floor(pts.length / 2)][1]; const dx = pts[pts.length - 1][1].x - pts[0][1].x, dz = pts[pts.length - 1][1].z - pts[0][1].z;
  const ry = Math.PI / 2 - Math.atan2(dx, dz);   // rotate so he walks toward +x (body on the ball side, can on the line)
  return { pts, ry, mid }; })();
function refSpray(t, o = {}) { const rt = SPR.ry; pose(REF, t, CL['quaternius/q_Crouch_Fwd_Loop'], { from: o.from ?? 0, speed: SPS, travel: true, ry: rt, face: { brow: 0.3, blink: blink(t) } });
  // shift so the hand is on the line and the stroke is centred on x = 0
  const h = handPos(REF); const c = SPR.mid.clone().applyAxisAngle(V(0, 1, 0), rt); REF.root.position.set(-c.x - 1.2 + t * 0.55, 0, LINEZ - 0.02 - (h.z - REF.root.position.z) + 0); REF.root.updateMatrixWorld(true);
  const h2 = handPos(REF); REF.root.position.z += LINEZ - h2.z; REF.root.updateMatrixWorld(true); canInHand(REF); const cp = CAN.position; STREAM.position.set(cp.x, cp.y / 2 - 0.06, cp.z); STREAM.scale.set(1, Math.max(0.05, cp.y - 0.12), 1); STREAM.visible = true; return cp.x; }
window.__spr = [SPR.ry.toFixed(2), SPR.pts[0][1].toArray().map(v => v.toFixed(2)).join(','), SPR.pts[SPR.pts.length - 1][1].toArray().map(v => v.toFixed(2)).join(',')];
REF.tick(1); REF.root.position.set(0,0,0); REF.root.rotation.set(0,0,0); REF.setPose({ clip: CL['quaternius/q_Crouch_Fwd_Loop'], from: 1, speed: SPS, travel: true }); console.warn('hand y', handPos(REF).y.toFixed(2));
console.warn('spray path', window.__spr.join(' | '), 'missing', MISSING.join(','));
// the wall: two players side by side behind the line, facing the ball (at z = 0, so they face -z)
function wall(t, o = {}) { const z = o.z ?? LINEZ + 0.45;
  pose(P1, t, o.clip || CL['kimodo/fb_creep'], { from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, at: V(-0.35, 0, z), ry: Math.PI, bo: 0.3, face: { brow: o.brow ?? 0.2, smile: o.smile ?? 0.1 } });
  pose(P2, t, o.clip || CL['kimodo/fb_creep'], { from: (o.from ?? 0) + 0.4, speed: o.speed ?? 1, travel: o.travel, at: V(0.42, 0, z + 0.05), ry: Math.PI, bo: 1.1, face: { brow: o.brow ?? 0.2, smile: o.smile ?? 0.1 } }); }

// ======================= the studio: x-ray can + macro bubbles =======================
const XR = V(0, 60, 0);
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const studioBg = new THREE.Color(0x1b2a3c);
const xKey = new THREE.DirectionalLight(0xffffff, 1.6); xKey.position.set(2, 4, 3); xset.add(xKey, xKey.target);
const xFill = new THREE.HemisphereLight(0xeaf2ff, 0x8a9ab0, 1.3); xset.add(xFill);
// big x-ray can (radius 0.5, height 1.6) at the studio origin
const BIG = new THREE.Group(); xset.add(BIG);
const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 1.6, 64, 1, true), new THREE.MeshBasicMaterial({ color: 0xbfe4ff, transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false })); BIG.add(shell);
const rimM = new THREE.MeshStandardMaterial({ color: 0xdfe6ee, roughness: 0.3, metalness: 0.6 });
for (const y of [-0.8, 0.8]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.025, 10, 64), rimM); r.rotation.x = Math.PI / 2; r.position.y = y; BIG.add(r); }
const dome = new THREE.Mesh(new THREE.SphereGeometry(0.5, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xbfe4ff, transparent: true, opacity: 0.12, depthWrite: false })); dome.scale.y = 0.35; dome.position.y = 0.8; BIG.add(dome);
const valve = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.16, 24), new THREE.MeshStandardMaterial({ color: 0x1d9a4a, roughness: 0.4 })); valve.position.y = 1.0; BIG.add(valve);
const nozzle = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.14, 16), new THREE.MeshStandardMaterial({ color: 0x222 })); nozzle.rotation.z = Math.PI / 2; nozzle.position.set(0.1, 1.05, 0); BIG.add(nozzle);
const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1.6, 12), new THREE.MeshStandardMaterial({ color: 0xdddddd, transparent: true, opacity: 0.5 })); tube.position.y = 0.15; BIG.add(tube);
const water = new THREE.Mesh(new THREE.CylinderGeometry(0.47, 0.47, 1.1, 64), new THREE.MeshStandardMaterial({ color: 0x2f8cff, roughness: 0.15, transparent: true, opacity: 0.55, emissive: 0x0a3a88, emissiveIntensity: 0.4, depthWrite: false })); water.position.y = -0.23; BIG.add(water);
const GAS = Array.from({ length: 70 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.02 + rnd() * 0.03, 12, 8), new THREE.MeshStandardMaterial({ color: 0xffc400, emissive: 0xff9a00, emissiveIntensity: 0.35 }));
  m.userData = { a: rnd() * 6.28, r: 0.1 + rnd() * 0.32, ph: rnd(), sp: 0.15 + rnd() * 0.2 }; BIG.add(m); return m; });
const SOAP = Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.008, 6, 16), new THREE.MeshStandardMaterial({ color: 0xff3fa0, emissive: 0xff1a80, emissiveIntensity: 0.3 }));
  m.userData = { a: rnd() * 6.28, r: 0.08 + rnd() * 0.35, y: -0.75 + rnd() * 1.0, ph: rnd() * 6 }; BIG.add(m); return m; });
function canX(t, kG = 1, kS = 1) { BIG.visible = true; BIG.rotation.y = t * 0.25;
  GAS.forEach(g => { const u = g.userData, y = -0.75 + ((t * u.sp + u.ph) % 1) * 1.05; g.position.set(Math.cos(u.a + t * 0.3) * u.r, y, Math.sin(u.a + t * 0.3) * u.r); g.visible = kG > 0.01; g.scale.setScalar(Math.max(0.01, kG)); });
  SOAP.forEach(s => { const u = s.userData; s.position.set(Math.cos(u.a + t * 0.5) * u.r, u.y + 0.04 * Math.sin(t * 2 + u.ph), Math.sin(u.a + t * 0.5) * u.r); s.rotation.set(t + u.ph, t * 0.7, 0); s.visible = kS > 0.01; s.scale.setScalar(Math.max(0.01, kS)); }); }
// foam jet out of the nozzle: bubbles grow as the gas expands
const JET = new THREE.InstancedMesh(bubGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.2, emissive: 0xaaaaaa, emissiveIntensity: 0.3 }), 900); JET.frustumCulled = false; xset.add(JET);
const JB = Array.from({ length: 900 }, () => ({ ph: rnd(), dy: (rnd() - 0.5), dz: (rnd() - 0.5), g: 0.6 + rnd() * 0.8 }));
function jet(t, k = 1) { JET.visible = k > 0.01; for (let i = 0; i < JB.length; i++) { const b = JB[i], u = (t * 0.9 + b.ph) % 1, d = u * 1.6; const r = (0.004 + u * 0.03) * b.g * k;
    M4.compose(V(0.17 + d, 1.05 + b.dy * d * 0.35 - d * d * 0.15, b.dz * d * 0.35), Q0, V(r, r, r)); JET.setMatrixAt(i, M4); } JET.instanceMatrix.needsUpdate = true; }
// macro bubbles on grass blades (separate spot in the studio, x = 6)
const MAC = V(6, 0, 0);
const macG = new THREE.Group(); macG.position.copy(MAC); xset.add(macG);
{ const gm = new THREE.MeshStandardMaterial({ color: 0x4f9a3c, roughness: 0.7, side: THREE.DoubleSide }); for (let i = 0; i < 60; i++) { const bl = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.6 + rnd() * 0.6), gm); bl.position.set((rnd() - 0.5) * 3, 0.3, (rnd() - 0.5) * 1.5 - 0.4); bl.rotation.set((rnd() - 0.5) * 0.3, rnd() * 3, (rnd() - 0.5) * 0.4); macG.add(bl); }
  const soil = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), new THREE.MeshStandardMaterial({ color: 0x3c6a2c, roughness: 0.9 })); soil.rotation.x = -Math.PI / 2; macG.add(soil); }
const bubM = () => new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.32, iridescence: 1, iridescenceIOR: 1.3, iridescenceThicknessRange: [200, 700], clearcoat: 1, depthWrite: false, side: THREE.DoubleSide });
const MB = Array.from({ length: 48 }, (_, i) => { const r = 0.08 + rnd() ** 1.5 * 0.22; const m = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), bubM());
  m.userData = { p: V((rnd() - 0.5) * 2.4, r + rnd() * 0.35, (rnd() - 0.5) * 0.9), r, pop: rnd() }; macG.add(m); return m; });
const DROP = Array.from({ length: 48 * 6 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff2ff, emissive: 0x88aacc, emissiveIntensity: 0.5 })); macG.add(m); m.visible = false; return m; });
// gone 0..1: share of bubbles popped; each pop = quick swell + six droplets flung out
function macro(gone) { macG.visible = true; MB.forEach((m, i) => { const u = m.userData, p = (gone * 1.3 - u.pop) / 0.06; m.position.copy(u.p); m.visible = p < 1;
    m.scale.setScalar(u.r * (p > 0 ? 1 + 0.15 * p : 1));
    for (let k = 0; k < 6; k++) { const d = DROP[i * 6 + k]; const q = (gone * 1.3 - u.pop - 0.06) / 0.08; d.visible = q > 0 && q < 1; if (!d.visible) continue; const a = k / 6 * 6.283;
      d.position.copy(u.p).add(V(Math.cos(a), 0.6 * Math.sin(a * 2), Math.sin(a)).multiplyScalar(u.r * (1 + q * 1.5))).add(V(0, -q * q * 0.1, 0)); } }); }

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 300);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.55; envDone = true; }
  [REF, P1, P2].forEach(P => P.root.visible = false); CAN.visible = false; STREAM.visible = false; foam.visible = false; faceKey.intensity = 0;
  const xr = !!o.xr; scene.fog = xr ? null : FOG; sky.visible = !xr; scene.background = xr ? studioBg : null; xset.visible = xr; WORLD.forEach(w => w.visible = !xr);
  BIG.visible = false; JET.visible = false; macG.visible = false; sun.intensity = xr ? 0 : 3.2; hemi.intensity = xr ? 0 : 1.1; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.0 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);

// ======================= shots (one per voice line, each split into ~1.2 s angles) =======================
const FN = [
  // 0 FRAME 1 "This white line is about to vanish." — low macro along the foam line, bubbles already popping; then the wall behind it
  (t, T) => { base(t); const c = Math.min(1.0, T.dur * 0.5); foamLine(LX0, LX1, 0.15 + 0.55 * (t / T.dur)); wall(t + 2.5, { clip: CL['kimodo/fb_creep'], from: 0.2, speed: 0.6 });
    if (t < c) { shotCam(V(1.0 + t * 0.25, 0.16, LINEZ - 0.5).add(hand(t)), V(2.2 + t * 0.25, 0.02, LINEZ + 0.05), 34, 0.03); return { exposure: 1.0, bloom: 0.35, dof: { focus: 0.8, aperture: 0.004, maxblur: 0.01 } }; }
    shotCam(L3(V(0.6, 0.9, LINEZ - 3.6), V(0.5, 0.85, LINEZ - 3.2), smooth((t - c) / (T.dur - c))).add(hand(t)), V(0, 1.05, LINEZ + 0.3), 40, -0.02); return { exposure: 1.0, bloom: 0.3 }; },
  // 1 "Players in a free-kick wall kept creeping closer." — no line yet: the wall shuffles toward the ball; low on their boots
  (t, T) => { base(t); const c = T.dur * 0.5; wall(t, { travel: true, from: 0.3, z: LINEZ + 0.6, smile: 0.35, brow: 0.1 });
    const hp = P1.headPos(); key(hp.clone().add(V(0.6, 0.5, -1.6)), hp, 0.8);
    if (t < c) { shotCam(V(1.4, 1.5, LINEZ - 3.6).add(hand(t)), V(0, 1.0, LINEZ), 40, 0.02); return { exposure: 1.0, bloom: 0.3 }; }
    const hz = P1.B.Hips.getWorldPosition(V()); shotCam(V(3.2, 1.0, hz.z - 0.6), V(0, 0.85, hz.z), 40, -0.03); return { exposure: 1.0, bloom: 0.3 }; },
  // 2 "So the referee sprays a line, nine point one five metres out." — referee bends and sprays; the line grows behind the can
  (t, T) => { base(t); const c = T.dur * 0.5; const from = 0.5 + t * 0.95; const x = refSpray(t, { from: 0.5 }); foamLine(LX0 * 0.75, x, 0);
    wall(t + 1, { clip: CL['kimodo/fb_creep'], from: 0, speed: 0.15, z: LINEZ + 0.7 });
    const hp = REF.headPos(); key(hp.clone().add(V(0.8, 0.6, -1.6)), hp, 0.9);
    if (t < c) { shotCam(V(hp.x + 1.2, 1.0, LINEZ - 2.4).add(hand(t)), V(hp.x, 0.6, LINEZ), 40, 0.02); return { exposure: 1.0, bloom: 0.3 }; }
    shotCam(V(x + 0.75, 0.16, LINEZ - 0.55), V(x - 0.15, 0.1, LINEZ), 38, -0.03); return { exposure: 1.0, bloom: 0.35, dof: { focus: 0.9, aperture: 0.003, maxblur: 0.008 } }; },
  // 3 "Inside the can: mostly water, a little gas, and soap." — x-ray can, layers appear as they are named
  (t, T) => { base(t, { xr: true }); const k1 = smooth(range(t, T.dur * 0.35, 0.3)), k2 = smooth(range(t, T.dur * 0.7, 0.3)); canX(t, k1, k2); const c = T.dur * 0.5;
    if (t < c) shotCam(XR.clone().add(L3(V(1.2, 0.8, 4.4), V(1.0, 0.7, 3.9), smooth(t / c))), XR.clone().add(V(0, 0.15, 0)), 40, 0.03);
    else shotCam(XR.clone().add(L3(V(-0.9, 0.1, 1.6), V(-0.75, 0.05, 1.35), smooth((t - c) / (T.dur - c)))), XR.clone().add(V(0, -0.15, 0)), 40, -0.03);
    return { exposure: 1.0, bloom: 0.2 }; },
  // 4 "The gas puffs the soapy water into millions of tiny bubbles." — nozzle macro, the foam jet swells
  (t, T) => { base(t, { xr: true }); canX(t + 3, 1, 1); jet(t, smooth(range(t, 0, 0.3))); const c = T.dur * 0.5;
    if (t < c) shotCam(XR.clone().add(L3(V(0.6, 1.25, 1.3), V(0.55, 1.2, 1.05), smooth(t / c))), XR.clone().add(V(0.6, 1.05, 0)), 40, 0.02);
    else shotCam(XR.clone().add(V(1.0, 1.2, 1.2)), XR.clone().add(V(1.1, 1.0, 0)), 40, -0.02);
    return { exposure: 1.0, bloom: 0.5 }; },
  // 5 "Then the bubbles pop, one by one." — macro bubbles on the grass, popping
  (t, T) => { base(t, { xr: true }); macro(0.1 + 0.55 * (t / T.dur)); const c = T.dur * 0.5;
    if (t < c) shotCam(MAC.clone().add(XR).add(L3(V(0.2, 0.45, 3.0), V(0.15, 0.4, 2.6), smooth(t / c))), MAC.clone().add(XR).add(V(0, 0.25, 0)), 40, 0.03);
    else shotCam(MAC.clone().add(XR).add(V(-0.9, 0.3, 1.7)), MAC.clone().add(XR).add(V(-0.3, 0.2, 0)), 40, -0.02);
    return { exposure: 1.0, bloom: 0.45 }; },
  // 6 "In about a minute, the line is gone." — the line fades from the pitch, the wall looks down; ends on bare grass
  (t, T) => { base(t); const k = smooth(t / T.dur); foamLine(LX0, LX1, 0.45 + 0.6 * k); wall(t + 0.5, { clip: CL['kimodo/fb_creep'], from: 0, speed: 0.2, z: LINEZ + 0.45, smile: 0.4 });
    const c = T.dur * 0.5; if (t < c) { shotCam(V(0.3, 1.7, LINEZ - 3.4), V(0, 0.75, LINEZ), 40, 0.02); return { exposure: 1.0, bloom: 0.3 }; }
    shotCam(V(1.0 + t * 0.2, 0.16, LINEZ - 0.5), V(2.2 + t * 0.2, 0.02, LINEZ + 0.05), 34, 0.03); return { exposure: 1.0, bloom: 0.35, dof: { focus: 0.8, aperture: 0.004, maxblur: 0.01 } }; },
];
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(-0.3, b[1][0], 'WHY DOES IT VANISH?', 46, 5);
  lab(W(2, 0.3), b[2][1], '9.15 METRES', 60);
  lab(W(3, 0.05), W(3, 0.35), 'WATER', 64); lab(W(3, 0.35), W(3, 0.7), 'WATER + GAS', 58); lab(W(3, 0.7), b[3][1], 'WATER + GAS + SOAP', 50);
  lab(W(4, 0.3), b[4][1], 'TINY BUBBLES', 60);
  lab(W(5, 0.2), b[5][1], 'POP!', 80); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { REF, P1, P2, CAM, THREE };
