// "Why Football Pitches Have Stripes" — AH FOOTBALL reel 9 (real-people pipeline).
// ONE bright midday stadium pitch whose stripes are a view-dependent shader (they swap light/dark as the camera turns, like the real thing),
// a groundsman (real_dad, Quaternius push loop) with a roller mower, and ONE studio row of giant grass blades that bend away / toward the viewer.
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

const CLIPN = ['kimodo/fb_mowpush', 'quaternius/q_Walk_Loop'];
const MISSING = [];
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast(['real_dad'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 11; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;

// ======================= the sunny pitch =======================
const SU = { uFlip: { value: 0 }, uMowN: { value: 99 }, uMowZ: { value: 99 } };
const SW = 6;   // stripe width (m), stripes run along z, alternate across x
let PITCHMAT, GRASS;
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0xcfe3f2, 0.004); scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
let envDone = false;
PITCHMAT = null;
const sky = (() => { const m = new THREE.MeshBasicMaterial({ map: hdr, side: THREE.BackSide, fog: false, depthWrite: false });
  const s = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); return s; })();
scene.userData.sky = sky;
const pitchTex = (() => { const [c, x] = canvas(1024, 1024);
  for (let i = 0; i < 16; i++) { x.fillStyle = '#46943f'; x.fillRect(0, i * 64, 1024, 64); }
  const im = x.getImageData(0, 0, 1024, 1024); for (let i = 0; i < im.data.length; i += 4) { const n = (rnd() - 0.5) * 22; im.data[i] += n; im.data[i + 1] += n; im.data[i + 2] += n * 0.6; } x.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.anisotropy = 8; return t; })();
PITCHMAT = new THREE.MeshStandardMaterial({ map: pitchTex, roughness: 0.9 });
PITCHMAT.onBeforeCompile = sh => { Object.assign(sh.uniforms, SU);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; uniform float uFlip, uMowN, uMowZ;')
    .replace('#include <map_fragment>', `#include <map_fragment>
      float si = floor((vWp.x + 60.0) / 6.0); float sg = mod(si, 2.0) < 0.5 ? 1.0 : -1.0;
      float mowed = si < uMowN ? 1.0 : (si < uMowN + 1.0 ? step(sg > 0.0 ? vWp.z : -vWp.z, uMowZ) : 0.0);
      float edge = smoothstep(0.0, 0.25, abs(fract((vWp.x + 60.0) / 6.0) - 0.5) * 6.0 - 0.0);
      diffuseColor.rgb *= 1.0 + mowed * 0.42 * sg * uFlip;`); };

{ const g = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), PITCHMAT); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  // grass blades around the kick spot (close-ups) and in front of the goal
  const blade = new THREE.BufferGeometry(); const h = 0.05, w = 0.006;
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-w / 2, 0, 0, w / 2, 0, 0, -w * 0.3, h * 0.55, 0.006, w * 0.3, h * 0.55, 0.006, 0, h, 0.018], 3)); blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
  blade.setAttribute('color', new THREE.Float32BufferAttribute([0.12, 0.3, 0.1, 0.12, 0.3, 0.1, 0.25, 0.55, 0.18, 0.25, 0.55, 0.18, 0.42, 0.72, 0.28], 3)); blade.computeVertexNormals();
  const N = 200000, im = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }), N);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const spot = i < N * 0.6 ? V(0, 0, 0) : V(-3, 0, 2), rr = i < N * 0.6 ? 4.5 : 5; const r = Math.sqrt(rnd()) * rr, a = rnd() * 6.283;
    const px = spot.x + Math.cos(a) * r, pz = spot.z + Math.sin(a) * r, sgn = (Math.floor((px + 60) / SW) % 2) ? -1 : 1; e.set(sgn * (0.9 + (rnd() - 0.5) * 0.4), (rnd() - 0.5) * 0.6, (rnd() - 0.5) * 0.3, 'YXZ'); q.setFromEuler(e); const sc = 0.6 + rnd() * 0.9; m.compose(V(px, 0, pz), q, V(sc, sc * (0.7 + rnd() * 0.6), sc)); im.setMatrixAt(i, m); }
  im.receiveShadow = true; scene.add(im); GRASS = im;
  // pitch lines: penalty box + six-yard box + arc (z = 20 goal line)
  const lm = new THREE.MeshBasicMaterial({ color: 0xf4f6f2 }); const line = (x0, z0, x1, z1) => { const l = Math.hypot(x1 - x0, z1 - z0); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.12, l), lm); p.rotation.set(-Math.PI / 2, 0, Math.atan2(x1 - x0, z1 - z0)); p.position.set((x0 + x1) / 2, 0.006, (z0 + z1) / 2); scene.add(p); };
  line(-30, 20, 30, 20); line(-20.16, 20, -20.16, 3.5); line(20.16, 20, 20.16, 3.5); line(-20.16, 3.5, 20.16, 3.5); line(-9.16, 20, -9.16, 14.5); line(9.16, 20, 9.16, 14.5); line(-9.16, 14.5, 9.16, 14.5);
  const spot = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), lm); spot.rotation.x = -Math.PI / 2; spot.position.set(0, 0.006, -40); scene.add(spot);
  // background: ad boards, low stand, green trees
  const [bc, bx] = canvas(2048, 128); const cols = ['#1d4fa3', '#e8b82a', '#d6402e', '#1d4fa3'];
  for (let i = 0; i < 8; i++) { bx.fillStyle = cols[i % 4]; bx.fillRect(i * 256, 0, 256, 128); }
  const bt = new THREE.CanvasTexture(bc); bt.colorSpace = THREE.SRGBColorSpace; bt.wrapS = THREE.RepeatWrapping; bt.repeat.set(3, 1);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(70, 0.9), new THREE.MeshStandardMaterial({ map: bt, roughness: 0.5, emissive: 0xffffff, emissiveMap: bt, emissiveIntensity: 0.25 })); board.position.set(0, 0.45, 25); board.rotation.y = Math.PI; scene.add(board);
  for (const [x, z, ry] of [[0, -25, 0], [-35, 0, Math.PI / 2], [35, 0, -Math.PI / 2]]) { const b2 = board.clone(); b2.position.set(x, 0.45, z); b2.rotation.y = ry; scene.add(b2); }
  const leaf = new THREE.MeshStandardMaterial({ color: 0x3e6b2e, roughness: 0.9 }), trunk = new THREE.MeshStandardMaterial({ color: 0x4a3a2a });
  for (let i = 0; i < 26; i++) { const x = -40 + i * 3.2 + (rnd() - 0.5) * 2, z = 32 + rnd() * 6, hgt = 5 + rnd() * 3; const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.22, hgt * 0.5, 8), trunk); tr.position.set(x, hgt * 0.25, z); scene.add(tr);
    for (let k = 0; k < 4; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4 + rnd() * 1.1, 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.55 + rnd() * hgt * 0.4, z + (rnd() - 0.5) * 2); b.castShadow = true; scene.add(b); } }
  for (let i = 0; i < 30; i++) { const x = -40 + i * 2.8, z = -34 - rnd() * 6, hgt = 4 + rnd() * 3; for (let k = 0; k < 3; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.3 + rnd(), 1), leaf); b.position.set(x + (rnd() - 0.5) * 2, hgt * 0.6 + rnd() * 2, z); scene.add(b); } }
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

const M4 = new THREE.Matrix4(), Q0 = new THREE.Quaternion();
// ======================= groundsman + roller mower =======================
const MAN = makeReal({ who: 'real_dad', clip: CL['kimodo/fb_mowpush'], idle: [0, 1] }); scene.add(MAN.root);
MAN.root.traverse(o => { if (o.isMesh && /suit|shirt|sweater|tshirt|jacket/i.test(o.name)) { o.material = o.material.clone(); o.material.color = new THREE.Color(0x2f6b3a); } });   // green groundsman jacket
const blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
const MOWER = new THREE.Group(); scene.add(MOWER);
{ const red = new THREE.MeshStandardMaterial({ color: 0x9c2420, roughness: 0.8, metalness: 0.0 }), dk = new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.6 }), st = new THREE.MeshStandardMaterial({ color: 0xb8bcc2, roughness: 0.3, metalness: 0.8 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.26, 0.55), red); body.position.set(0, 0.28, 0.1); body.castShadow = true; MOWER.add(body);
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.3, 0.32), new THREE.MeshStandardMaterial({ color: 0x2b2f35, roughness: 0.7 })); box.position.set(0, 0.36, 0.52); MOWER.add(box);
  const roller = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.7, 24), st); roller.rotation.z = Math.PI / 2; roller.position.set(0, 0.11, -0.22); roller.castShadow = true; MOWER.add(roller); MOWER.userData.roller = roller;
  const fh = new THREE.Group(); MOWER.add(fh); MOWER.userData.fh = fh; fh.visible = false;
  for (const dx of [-0.22, 0.22]) { const a = V(dx, 0.42, -0.1), b2 = V(dx, 1.0, -0.8), m = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, a.distanceTo(b2), 8), st); m.position.copy(a).lerp(b2, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), b2.clone().sub(a).normalize()); fh.add(m); }
  const cb = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 10), dk); cb.rotation.z = Math.PI / 2; cb.position.set(0, 1.0, -0.8); fh.add(cb);
  const front = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.66, 20), dk); front.rotation.z = Math.PI / 2; front.position.set(0, 0.07, 0.45); MOWER.add(front);
}
const HG = (() => { const g = new THREE.CylinderGeometry(0.016, 0.016, 1, 8); g.translate(0, 0.5, 0); g.rotateX(Math.PI / 2); return g; })(), HM = new THREE.MeshStandardMaterial({ color: 0xb8bcc2, roughness: 0.3, metalness: 0.8 });
const HANDLES = [0, 1].map(() => { const m = new THREE.Mesh(HG, HM); m.userData.noClip = true; scene.add(m); m.visible = false; return m; });
const GRIP = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.5, 10), new THREE.MeshStandardMaterial({ color: 0x222222 })); GRIP.rotation.z = Math.PI / 2; scene.add(GRIP); GRIP.visible = false;
const MX = -3;   // he mows the stripe centred at x = -3
function mowAt(t, z0, o = {}) { const d = o.dir ?? 1, sp = 0.9, z = z0 + t * sp * d; MAN.root.visible = true; MAN.tick(t); MAN.root.position.set(MX, 0, z); MAN.root.rotation.set(0, d > 0 ? 0 : Math.PI, 0);
  MAN.setPose({ clip: CL['kimodo/fb_mowpush'], from: 0, speed: 1.0 }); MAN.setFace({ blink: blink(t), brow: 0.15, smile: 0.2 }); MAN.root.updateMatrixWorld(true);
  const fy = Math.min(MAN.B.LeftFoot.getWorldPosition(V()).y, MAN.B.RightFoot.getWorldPosition(V()).y); MAN.root.position.y -= fy - 0.07; MAN.root.updateMatrixWorld(true);
  const hm = MAN.B.LeftHand.getWorldPosition(V()).add(MAN.B.RightHand.getWorldPosition(V())).multiplyScalar(0.5);
  MOWER.visible = true; MOWER.position.set(MX, 0, hm.z + 0.75 * d); MOWER.rotation.y = d > 0 ? 0 : Math.PI; MOWER.userData.roller.rotation.x = t * 8;
  [-0.22, 0.22].forEach((dx, i) => { const st = V(MX + dx, 0.42, MOWER.position.z - 0.1 * d), en = V(hm.x + dx, hm.y, hm.z); const h = HANDLES[i]; h.visible = true; h.position.copy(st); h.lookAt(en); h.scale.set(1, 1, st.distanceTo(en)); });
  GRIP.position.copy(hm); return z; }

// ======================= studio: giant blades that lean away / toward the viewer =======================
const XR = V(0, 60, 0);
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const xKey = new THREE.DirectionalLight(0xfff6e0, 3.2); xKey.position.set(0, 6, -4); xset.add(xKey, xKey.target);   // sun high behind the camera (camera at -z)
const xFill = new THREE.HemisphereLight(0xdfeaff, 0x30402a, 0.35); xset.add(xFill);
const studioBg = new THREE.Color(0xa9d3f2);
const soil = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), new THREE.MeshStandardMaterial({ color: 0x3d5a2a, roughness: 0.95 })); soil.rotation.x = -Math.PI / 2; xset.add(soil);
const bladeGeo = (() => { const g = new THREE.PlaneGeometry(0.06, 0.9, 1, 8); g.translate(0, 0.45, 0); const p = g.attributes.position; const col = [];
  for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = y / 0.9; p.setX(i, p.getX(i) * (1 - k * 0.92)); p.setZ(i, k * k * 0.18); col.push(0.18 + 0.5 * k, 0.42 + 0.45 * k, 0.12 + 0.2 * k); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g; })();
const bladeMat = new THREE.MeshStandardMaterial({ color: 0xa8e08a, vertexColors: true, roughness: 0.28, metalness: 0.0, side: THREE.DoubleSide });
const NBL = 2600, BL = new THREE.InstancedMesh(bladeGeo, bladeMat, NBL); xset.add(BL);
const BLD = Array.from({ length: NBL }, () => ({ x: (rnd() - 0.5) * 7, z: (rnd() - 0.5) * 5 + 1.2, ry: (rnd() - 0.5) * 0.35, j: (rnd() - 0.5) * 0.18, s: 0.75 + rnd() * 0.5 }));
// lean: +1 = bent AWAY from the camera (toward +z), -1 = toward
function blades(lean) { const e = new THREE.Euler(); for (let i = 0; i < NBL; i++) { const b = BLD[i]; e.set(lean * 0.95 + b.j, b.ry, 0, 'YXZ'); Q0.setFromEuler(e); M4.compose(V(b.x, 0, b.z), Q0, V(b.s, b.s, b.s)); BL.setMatrixAt(i, M4); } BL.instanceMatrix.needsUpdate = true; }
// little "eye" marker = where the viewer stands
const EYE = (() => { const [c, x] = canvas(256, 128); x.fillStyle = '#fff'; x.beginPath(); x.ellipse(128, 64, 110, 52, 0, 0, 6.3); x.fill(); x.fillStyle = '#2a6fd8'; x.beginPath(); x.arc(128, 64, 38, 0, 6.3); x.fill(); x.fillStyle = '#000'; x.beginPath(); x.arc(128, 64, 18, 0, 6.3); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false })); s.scale.set(0.5, 0.25, 1); s.renderOrder = 60; xset.add(s); return s; })();

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 400);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix();
  const f = look.clone().sub(pos); f.y = 0; f.normalize(); SU.uFlip.value = f.z; }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.6; envDone = true; }
  MAN.root.visible = false; MOWER.visible = false; MOWER.userData.fh.visible = false; HANDLES.forEach(h => h.visible = false); GRIP.visible = false; faceKey.intensity = 0; SU.uMowN.value = 99; SU.uMowZ.value = 99; EYE.visible = false;
  const xr = !!o.xr; scene.fog = xr ? null : FOG; sky.visible = !xr; scene.background = xr ? studioBg : null; xset.visible = xr; WORLD.forEach(w => w.visible = !xr); GRASS.visible = !xr && !!o.grass;
  sun.intensity = xr ? 0 : 3.2; hemi.intensity = xr ? 0 : 1.1; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.0 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);
const orbit = (th, r, h) => V(Math.sin(th) * r, h, Math.cos(th) * r);
const TH0 = -0.35;   // frame-1 orbit angle (camera on the -z side looking +z... cos<0 handled below)

// ======================= shots =======================
const FN = [
  // 0 FRAME 1 "Watch these stripes swap colours as we turn around." — drone orbit over the pitch; the stripes flip light/dark mid-turn
  (t, T) => { base(t); const k = t / T.dur, th = Math.PI + TH0 + k * Math.PI * 1.05, c = T.dur * 0.5;
    if (t < c) shotCam(orbit(th, 26, 15), V(0, 0, 0), 40, 0); else shotCam(orbit(th, 20, 8), V(0, 0, 0), 40, 0);
    return { exposure: 1.0, bloom: 0.25 }; },
  // 1 "It's all the same grass. There's no paint." — low macro across a stripe edge, blades leaning opposite ways
  (t, T) => { base(t, { grass: true }); const c = T.dur * 0.5;
    if (t < c) shotCam(V(-0.9 + t * 0.2, 0.22, -0.6), V(0.4 + t * 0.2, 0.0, 0.5), 38, 0.03); else shotCam(V(0.0, 0.5 + t * 0.05, -1.2), V(0, 0, 0.6), 40, -0.02);
    return { exposure: 1.0, bloom: 0.25, dof: { focus: 0.9, aperture: 0.003, maxblur: 0.008 } }; },
  // 2 "The mower drags a heavy roller that bends the blades flat." — low: mower + his walking legs (hands out of frame); then on the roller
  (t, T) => { base(t, { grass: true }); const z = mowAt(t, -2.2), c = T.dur * 0.5; SU.uMowN.value = 9; SU.uMowZ.value = MOWER.position.z - 0.25;
    const mz = MOWER.position.z;
    if (t < c) shotCam(V(MX + 0.9, 0.9, mz + 1.3).add(hand(t)), V(MX - 0.05, 0.0, mz - 0.6), 40, 0.02);
    else shotCam(V(MX + 1.1, 0.3, mz - 0.9), V(MX, 0.1, mz - 0.25), 40, -0.03);
    return { exposure: 0.95, bloom: 0.05 }; },
  // 3 "Blades bent away from you show their shiny flat side, so they look light." — studio lawn; blades fall away from us and shine
  (t, T) => { base(t, { xr: true }); blades(smooth(range(t, 0.15, 0.7))); const c1 = T.dur * 0.34, c2 = T.dur * 0.68;
    if (t < c1) shotCam(XR.clone().add(V(0, 2.6, -3.4 + t * 0.15)), XR.clone().add(V(0, 0.2, 1.3)), 40, 0);
    else if (t < c2) shotCam(XR.clone().add(V(-0.8, 1.0, -1.4)), XR.clone().add(V(0.1, 0.35, 0.9)), 40, -0.02);
    else shotCam(XR.clone().add(V(0, 3.4 - (t - c2) * 0.1, -4.2)), XR.clone().add(V(0, 0.0, 1.2)), 40, 0.01);
    return { exposure: 0.85, bloom: 0.12 }; },
  // 4 "Blades bent toward you show their shadowy tips, so they look dark." — they swing over to lean toward us and go dark
  (t, T) => { base(t, { xr: true }); blades(1 - 2 * smooth(range(t, 0.1, 0.8))); const c1 = T.dur * 0.34, c2 = T.dur * 0.68;
    if (t < c1) shotCam(XR.clone().add(V(0, 2.6, -3.4)), XR.clone().add(V(0, 0.2, 1.3)), 40, 0);
    else if (t < c2) shotCam(XR.clone().add(V(0.8, 1.0, -1.4)), XR.clone().add(V(-0.1, 0.35, 0.9)), 40, 0.02);
    else shotCam(XR.clone().add(V(0, 3.4 - (t - c2) * 0.1, -4.2)), XR.clone().add(V(0, 0.0, 1.2)), 40, -0.01);
    return { exposure: 1.0, bloom: 0.2 }; },
  // 5 "Mow up and down in rows, and you get stripes." — follow the mower laying a stripe, then a high time-lapse of rows
  (t, T) => { base(t); const c = T.dur * 0.45; let ri, zz, sg;
    if (t < c) { ri = 0; sg = 1; zz = -14 + (t / c) * 16; } else { const k = (t - c) / (T.dur - c), rf = 1 + k * 3; ri = Math.floor(rf); const f = rf - ri; sg = ri % 2 ? -1 : 1; zz = sg > 0 ? -24 + f * 48 : 24 - f * 48; }
    SU.uMowN.value = 8 + ri; SU.uMowZ.value = sg > 0 ? zz : -zz;
    const mx = (8 + ri) * 6 - 60 + 3; MOWER.visible = true; MOWER.userData.fh.visible = true; MOWER.position.set(mx, 0, zz); MOWER.rotation.y = sg > 0 ? 0 : Math.PI; MOWER.scale.setScalar(t < c ? 1.6 : 2.6);
    if (t < c) shotCam(V(mx + 4.5, 5.5, zz - 8), V(mx - 0.5, 0, zz + 2), 40, 0.01); else shotCam(V(2, 30, -30), V(-4, 0, 0), 40, 0.02);
    return { exposure: 1.0, bloom: 0.2 }; },
  // 6 LOOP "Now walk to the other end of the pitch..." — low look along the stripes, then rise into the frame-1 drone position
  (t, T) => { base(t); MOWER.scale.setScalar(1); const c = T.dur * 0.45, th = Math.PI + TH0;
    if (t < c) shotCam(V(-1 + t * 0.6, 1.4, -22), V(-1 + t * 0.6, 0, 6), 40, 0);
    else { const k = smooth((t - c) / (T.dur - c)); const p0 = V(Math.sin(th) * 10, 4, Math.cos(th) * 10), p1 = orbit(th, 26, 15); shotCam(L3(p0, p1, k).add(hand(t, 2)), V(0, 0, 0), 40, 0); }
    return { exposure: 1.0, bloom: 0.25 }; },
];
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(-0.3, b[1][0], 'WHY DO THEY SWAP?', 54, 5);
  lab(W(1, 0.5), b[1][1], 'NO PAINT', 70);
  lab(W(2, 0.3), b[2][1], 'HEAVY ROLLER', 60);
  lab(W(3, 0.3), b[3][1], 'BENT AWAY = LIGHT', 50);
  lab(W(4, 0.3), b[4][1], 'BENT TOWARD = DARK', 48);
  lab(W(5, 0.2), b[5][1], 'UP AND DOWN', 60); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { MAN, CAM, THREE };
