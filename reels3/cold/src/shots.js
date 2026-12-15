// "Why Your Football Goes Flat in the Cold" — AH FOOTBALL reel 4 (real-people pipeline).
// ONE frosty park at sunrise (real MakeHuman teen on Kimodo mocap, breath vapour, frosted grass, bare trees in mist, a goal)
// + ONE x-ray ball set (air molecules simulated inside a see-through ball, wall hits, pressure arrows, gauge) + Z-Image photo inserts.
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

const CLIPN = ['kimodo/fb_kick', 'kimodo/fb_squeeze', 'kimodo/fb_shrug', 'kimodo/fb_coldhands', 'kimodo/fb_bounce'];
const MISSING = [];   // preview only: a clip that isn't generated yet falls back to an idle (never rendered for real: render.mjs refuses)
const CL = {}; for (const c of CLIPN) { const ok = (await fetch(`./assets/lib/${c}.bvh`, { method: 'HEAD' })).ok; CL[c] = ok ? c : 'quaternius/q_Idle_Loop'; if (!ok) MISSING.push(c); }
window.__missing = MISSING;
await loadCast([QS.get('boy') || 'real_teen'], [...new Set(Object.values(CL))]);
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
let s0 = 7; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;
const softDot = (() => { const [c, x] = canvas(64, 64); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

// ======================= the park =======================
const scene = new THREE.Scene();
const FOG = new THREE.FogExp2(0xcfd9e6, 0.032);
scene.fog = FOG;
const hdr = await new HDRLoader().loadAsync('./assets/ph/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); hdr.mapping = THREE.EquirectangularReflectionMapping;
let envDone = false;
const sky = (() => {   // soft winter sunrise gradient that follows the camera
  const m = new THREE.ShaderMaterial({ fog: false, depthWrite: false, side: THREE.BackSide, toneMapped: true,
    uniforms: { sun: { value: V(-0.55, 0.12, -0.83).normalize() } },
    vertexShader: `varying vec3 vD; void main(){ vD = (modelMatrix*vec4(position,1.)).xyz - cameraPosition; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z = gl_Position.w; }`,
    fragmentShader: `uniform vec3 sun; varying vec3 vD; void main(){ vec3 d = normalize(vD); float y = d.y;
      vec3 top = vec3(0.42,0.58,0.80), hor = vec3(0.86,0.88,0.91), warm = vec3(1.0,0.80,0.58);
      vec3 c = mix(hor, top, smoothstep(0.0, 0.55, y)); float s = max(dot(d, sun), 0.0);
      c = mix(c, warm, pow(s, 6.0) * 0.55 * (1.0 - smoothstep(0.0, 0.5, y))); c += vec3(1.0,0.9,0.75) * pow(s, 400.0) * 3.0;
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(70, 48, 24), m); s.renderOrder = -10; s.frustumCulled = false; scene.add(s); return s; })();
scene.userData.sky = sky;
{ // ground: pale frosted earth + frosty grass blades
  const gm = new THREE.MeshStandardMaterial({ map: tex('./assets/ph/tex/dry_ground_01/Diffuse.jpg', 30, true), normalMap: tex('./assets/ph/tex/dry_ground_01/nor_gl.jpg', 30), roughness: 0.95, color: 0x9aa79a });
  const g = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), gm); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  const blade = new THREE.BufferGeometry(); const h = 0.055, w = 0.006;
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-w / 2, 0, 0, w / 2, 0, 0, -w * 0.3, h * 0.55, 0.008, w * 0.3, h * 0.55, 0.008, 0, h, 0.025], 3));
  blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
  const col = [0.09, 0.17, 0.08, 0.09, 0.17, 0.08, 0.30, 0.40, 0.33, 0.30, 0.40, 0.33, 0.78, 0.84, 0.88];
  blade.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); blade.computeVertexNormals();
  const N = 220000, im = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.75, side: THREE.DoubleSide }), N);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < N; i++) { const r = Math.sqrt(rnd()) * 9, a = rnd() * 6.283, x = Math.cos(a) * r, z = Math.sin(a) * r - 1.5; e.set((rnd() - 0.5) * 0.5, rnd() * 6.283, (rnd() - 0.5) * 0.5); q.setFromEuler(e);
    const sc = 0.6 + rnd() * 0.9; m.compose(V(x, 0, z), q, V(sc, sc * (0.7 + rnd() * 0.6), sc)); im.setMatrixAt(i, m); }
  im.receiveShadow = true; scene.add(im);
  // frost sparkle: tiny bright points on the grass that catch the low sun
  const P = 5000, pg = new THREE.BufferGeometry(), pa = new Float32Array(P * 3);
  for (let i = 0; i < P; i++) { const r = Math.sqrt(rnd()) * 6, a = rnd() * 6.283; pa[i * 3] = Math.cos(a) * r; pa[i * 3 + 1] = 0.02 + rnd() * 0.07; pa[i * 3 + 2] = Math.sin(a) * r - 1; }
  pg.setAttribute('position', new THREE.BufferAttribute(pa, 3));
  scene.add(new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.006, map: softDot, transparent: true, depthWrite: false, color: 0xffffff, opacity: 0.9 })));
}
{ // bare winter trees in the mist
  const bark = new THREE.MeshStandardMaterial({ color: 0x2b241f, roughness: 0.95 });
  const tree = (pos, hgt) => { const g = new THREE.Group(); g.position.copy(pos);
    const branch = (p, dir, len, rad, d) => { const end = p.clone().addScaledVector(dir, len); const c = new THREE.Mesh(new THREE.CylinderGeometry(rad * 0.7, rad, len, 6), bark);
      c.position.copy(p).lerp(end, 0.5); c.quaternion.setFromUnitVectors(V(0, 1, 0), dir); c.castShadow = d < 2; g.add(c);
      if (d < 4) for (let k = 0; k < (d === 0 ? 4 : 3); k++) { const nd = dir.clone().add(V((rnd() - 0.5) * 1.3, 0.25 + rnd() * 0.4, (rnd() - 0.5) * 1.3)).normalize();
        branch(L3(p, end, d === 0 ? 0.5 + rnd() * 0.5 : 0.6 + rnd() * 0.4), nd, len * (0.55 + rnd() * 0.15), rad * 0.6, d + 1); } };
    branch(V(), V(0, 1, 0), hgt * 0.45, hgt * 0.035, 0); scene.add(g); };
  for (let i = 0; i < 16; i++) { const a = -2.6 + i * 0.36 + (rnd() - 0.5) * 0.2, r = 9 + rnd() * 8; tree(V(Math.cos(a) * r, 0, Math.sin(a) * r), 5 + rnd() * 3); }
  for (let i = 0; i < 6; i++) { const a = 0.9 + i * 0.25, r = 10 + rnd() * 6; tree(V(Math.cos(a) * r, 0, Math.sin(a) * r), 5 + rnd() * 3); }
}
{ // the goal behind (the ball is kicked toward +z, the goal waits at z = +9)
  const wm = new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.4 });
  const post = (x) => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.44, 16), wm); p.position.set(x, 1.22, 9); p.castShadow = true; scene.add(p); };
  post(-3.66); post(3.66); const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7.44, 16), wm); bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.44, 9); scene.add(bar);
  const pts = []; for (let x = -3.6; x <= 3.6; x += 0.18) pts.push(x, 2.44, 9, x, 0, 10.6); for (let y = 0; y <= 2.44; y += 0.18) { const z = 9 + (2.44 - y) / 2.44 * 1.6; pts.push(-3.66, y, z, 3.66, y, z); }
  const ng = new THREE.BufferGeometry(); ng.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); scene.add(new THREE.LineSegments(ng, new THREE.LineBasicMaterial({ color: 0xdfe4ea, transparent: true, opacity: 0.55 })));
}
// light: low warm winter sun from behind-left, cool sky fill, a soft face key per shot
const sun = new THREE.DirectionalLight(0xffd2a6, 2.6); sun.position.set(-5, 2.6, -7.5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 25 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xcfe0ff, 0x6c7466, 1.1); scene.add(hemi);
const faceKey = new THREE.SpotLight(0xfff1e4, 0, 8, 0.5, 0.7, 1.2); scene.add(faceKey, faceKey.target);

// ======================= the ball =======================
const R = 0.11;
const ballTex = (() => {   // white ball with navy swoosh panels + seams (equirect)
  const W = 1024, H = 512, [c, x] = canvas(W, H), im = x.createImageData(W, H);
  const C = []; const ph = (1 + Math.sqrt(5)) / 2;
  for (const [a, b] of [[1, ph], [-1, ph], [1, -ph], [-1, -ph]]) { C.push(V(0, a, b), V(a, b, 0), V(b, 0, a)); }
  C.forEach(v => v.normalize());
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const lon = i / W * Math.PI * 2, lat = (0.5 - j / H) * Math.PI, d = V(Math.cos(lat) * Math.cos(lon), Math.sin(lat), Math.cos(lat) * Math.sin(lon));
    let b1 = -2, b2 = -2, k1 = 0; C.forEach((v, k) => { const dd = d.dot(v); if (dd > b1) { b2 = b1; b1 = dd; k1 = k; } else if (dd > b2) b2 = dd; });
    const ang = Math.acos(clamp(b1, -1, 1)); let r = 244, g = 244, bb = 240;
    const wob = 0.33 + 0.018 * Math.sin(Math.atan2(d.y - C[k1].y, d.x - C[k1].x) * 5);
    if (ang < wob) { r = 22; g = 40; bb = 92; if (ang > wob - 0.035) { r = 230; g = 60; bb = 50; } }
    if (b1 - b2 < 0.012) { r *= 0.55; g *= 0.55; bb *= 0.55; }
    const n = (Math.sin(i * 12.9 + j * 78.2) * 43758.5453) % 1 * 8; const o = (j * W + i) * 4; im.data[o] = r + n; im.data[o + 1] = g + n; im.data[o + 2] = bb + n; im.data[o + 3] = 255; }
  x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; })();
const frostTex = (() => { const [c, x] = canvas(1024, 512); x.clearRect(0, 0, 1024, 512);
  for (let k = 0; k < 9000; k++) { const px = rnd() * 1024, py = rnd() * 512, l = 2 + rnd() * 7, a = rnd() * 6.28; x.strokeStyle = `rgba(235,245,255,${0.2 + rnd() * 0.5})`; x.lineWidth = 0.5 + rnd() * 0.7;
    x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); for (let b = 0; b < 2; b++) { const m = rnd(); x.moveTo(px + Math.cos(a) * l * m, py + Math.sin(a) * l * m); x.lineTo(px + Math.cos(a) * l * m + Math.cos(a + 0.8 * (b ? 1 : -1)) * l * 0.4, py + Math.sin(a) * l * m + Math.sin(a + 0.8 * (b ? 1 : -1)) * l * 0.4); } x.stroke(); }
  return new THREE.CanvasTexture(c); })();
function makeBall(rad) {
  const g = new THREE.Group(), geo = new THREE.SphereGeometry(rad, 128, 72);
  const m = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ map: ballTex, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.3 })); m.castShadow = true; m.receiveShadow = true; g.add(m);
  const fm = new THREE.MeshStandardMaterial({ map: frostTex, transparent: true, opacity: 0, depthWrite: false, roughness: 0.3, color: 0xffffff });
  const fr = new THREE.Mesh(geo, fm); fr.scale.setScalar(1.004); g.add(fr);
  const base = geo.attributes.position.array.slice();
  return { g, m, fm, fr, rad, frost(k) { fm.opacity = k; fr.visible = k > 0.01; },
    shape(squash = 0, dent = 0, dentDir = V(0, 1, 0)) {   // squash along local y (ground contact), dent = thumb pressed in at dentDir
      const p = geo.attributes.position, dd = dentDir.clone().normalize();
      for (let i = 0; i < p.count; i++) { let x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2];
        if (squash) { const k = 1 - squash; y = y * k - rad * (1 - k) * (y < 0 ? 0 : 0); x /= Math.sqrt(k); z /= Math.sqrt(k); if (y < -rad * (1 - squash * 1.4)) y = -rad * (1 - squash * 1.4); y -= rad * squash * 0.0; }
        if (dent) { const n = V(base[i * 3], base[i * 3 + 1], base[i * 3 + 2]).divideScalar(rad), c = n.dot(dd); if (c > 0.8) { const f = Math.pow((c - 0.8) / 0.2, 1.5) * dent * rad; x -= n.x * f; y -= n.y * f; z -= n.z * f; } }
        p.setXYZ(i, x, y, z); }
      p.needsUpdate = true; geo.computeVertexNormals(); } };
}
const ball = makeBall(R); scene.add(ball.g);
function ballAt(p, spin = 0, axis = V(1, 0, 0)) { ball.g.position.copy(p); ball.g.quaternion.setFromAxisAngle(axis, spin); ball.g.visible = true; }

// breath vapour: puffs from the mouth every ~1.7 s (it's freezing)
const PUFF = Array.from({ length: 14 }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot, transparent: true, depthWrite: false, opacity: 0, color: 0xf2f6ff })); scene.add(s); return s; });
function breath(P, t, every = 1.7, k = 1) {
  const mp = P.mouthPos(), q = P.B.Head.getWorldQuaternion(new THREE.Quaternion()), fwd = V(0, -0.25, 1).applyQuaternion(q).normalize();
  PUFF.forEach((s, i) => { const ph = (t + i * every / PUFF.length * 3) % (every * 3), puff = Math.floor(ph / every), a = ph - puff * every;
    if (a > 1.2 || puff > 0) { s.material.opacity = 0; return; } const age = a + (i % 5) * 0.06, spread = V(Math.sin(i * 7.1), Math.sin(i * 3.3) * 0.5 + 0.2, Math.cos(i * 5.7)).multiplyScalar(0.05 * age);
    s.position.copy(mp).addScaledVector(fwd, 0.04 + age * 0.32).add(spread); s.scale.setScalar(0.05 + age * 0.22); s.material.opacity = k * 0.32 * Math.sin(clamp(age / 1.2) * Math.PI) * (0.6 + 0.4 * ((i * 13) % 7) / 7); }); }
const noBreath = () => PUFF.forEach(s => (s.material.opacity = 0));

// ======================= the x-ray ball set (high above the park) =======================
const XR = V(0, 60, 0), XRAD = 1.0;
const xset = new THREE.Group(); xset.position.copy(XR); scene.add(xset);
const shellM = new THREE.MeshStandardMaterial({ map: ballTex, transparent: true, depthWrite: false, side: THREE.DoubleSide });
shellM.onBeforeCompile = sd => { sd.uniforms.uTint = { value: new THREE.Color(0x9fdcff) }; shellM.userData.sd = sd;
  sd.fragmentShader = 'uniform vec3 uTint;\n' + sd.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
    float fr = pow(1.0 - abs(dot(normalize(normal), normalize(vViewPosition))), 2.0);
    gl_FragColor = vec4(mix(gl_FragColor.rgb * 0.35, uTint, 0.55) * (0.5 + fr * 1.6), 0.10 + fr * 0.75);`); };
const shell = new THREE.Mesh(new THREE.SphereGeometry(XRAD, 96, 64), shellM); shell.renderOrder = 5; xset.add(shell);
const xfrost = new THREE.Mesh(new THREE.SphereGeometry(XRAD * 1.006, 96, 64), new THREE.MeshBasicMaterial({ map: frostTex, transparent: true, opacity: 0, depthWrite: false, color: 0xdff2ff, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
xfrost.renderOrder = 6; xset.add(xfrost);
const NM = 110, RIN = XRAD * 0.92;
const molGeo = (() => { const a = new THREE.SphereGeometry(0.036, 20, 14), b = a.clone(); a.translate(-0.025, 0, 0); b.translate(0.025, 0, 0);
  const g = new THREE.BufferGeometry(); const pa = [...a.attributes.position.array, ...b.attributes.position.array], na = [...a.attributes.normal.array, ...b.attributes.normal.array];
  const ia = [...a.index.array, ...b.index.array.map(i => i + a.attributes.position.count)]; g.setAttribute('position', new THREE.Float32BufferAttribute(pa, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(na, 3)); g.setIndex(ia); return g; })();
function molMat() { const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35, metalness: 0.05 }); m.userData.glow = { value: 0.3 };
  m.onBeforeCompile = sd => { sd.uniforms.uGlow = m.userData.glow; sd.fragmentShader = 'uniform float uGlow;\n' + sd.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vColor.rgb * uGlow;'); }; return m; }
const mols = new THREE.InstancedMesh(molGeo, molMat(), NM);
mols.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(NM * 3), 3); xset.add(mols);
const xKey = new THREE.PointLight(0xffffff, 6, 8, 1.5); xKey.position.set(1.5, 1.8, 2.5); xset.add(xKey);
const xFill = new THREE.PointLight(0x88aaff, 3, 8, 1.5); xFill.position.set(-2, -1, 1); xset.add(xFill);
const MOL0 = Array.from({ length: NM }, () => { let p; do p = V(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1); while (p.length() > 1); p.multiplyScalar(RIN * 0.95);
  const d = V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(); return { p, d, ax: V(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).normalize(), sp: 0.7 + rnd() * 0.6 }; });
const NH = 60, hits = new THREE.InstancedMesh(new THREE.RingGeometry(0.05, 0.075, 32), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }), NH);
hits.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(NH * 3), 3); hits.renderOrder = 7; xset.add(hits);
const NA = 26, arrows = new THREE.Group(); xset.add(arrows);
const arrowM = new THREE.MeshStandardMaterial({ color: 0xff9a3d, emissive: 0xff7a1a, emissiveIntensity: 0.8, roughness: 0.4 });
const ADIR = []; for (let i = 0; i < NA; i++) { const y = 1 - (i + 0.5) / NA * 2, r = Math.sqrt(1 - y * y), a = i * 2.39996; ADIR.push(V(Math.cos(a) * r, y, Math.sin(a) * r)); }
const ARW = ADIR.map(d => { const g = new THREE.Group(); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.2, 10), arrowM); sh.position.y = 0.1; const hd = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.1, 14), arrowM); hd.position.y = 0.25; g.add(sh, hd);
  g.quaternion.setFromUnitVectors(V(0, 1, 0), d); g.position.copy(d).multiplyScalar(XRAD * 1.02); arrows.add(g); return g; });
const HOT = new THREE.Color(0xff8a3d), COLD = new THREE.Color(0x3d8cff), ICE = new THREE.Color(0xd6ebff);
const heatCol = (h, c) => h > 0.5 ? c.copy(ICE).lerp(HOT, (h - 0.5) * 2) : c.copy(COLD).lerp(ICE, h * 2);
// deterministic sim: re-run from 0 to t with a speed curve v(t) (units / s); returns the hit list
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _c = new THREE.Color();
function molecules(t, vf, heat, o = {}) {
  const dt = 1 / 120, hitList = [];
  const st = MOL0.map(m => ({ p: m.p.clone(), d: m.d.clone() }));
  for (let s = 0, tt = 0; tt < t; s++, tt += dt) { const v = vf(tt);
    for (let i = 0; i < NM; i++) { const m = st[i]; m.p.addScaledVector(m.d, v * MOL0[i].sp * dt);
      if (m.p.length() > RIN) { const n = m.p.clone().normalize(); m.d.addScaledVector(n, -2 * m.d.dot(n)); m.p.copy(n).multiplyScalar(RIN - 1e-3); hitList.push([tt, n, v * MOL0[i].sp]); } } }
  heatCol(heat, _c);
  for (let i = 0; i < NM; i++) { const spin = t * vf(t) * 3 * MOL0[i].sp; _q.setFromAxisAngle(MOL0[i].ax, spin + i); _m.compose(st[i].p, _q, V(1, 1, 1)); mols.setMatrixAt(i, _m); mols.setColorAt(i, _c); }
  mols.instanceMatrix.needsUpdate = true; mols.instanceColor.needsUpdate = true; mols.material.userData.glow.value = 0.35 + heat * 0.35;
  const recent = hitList.filter(h => t - h[0] < 0.3).slice(-NH);
  for (let i = 0; i < NH; i++) { const h = recent[i]; if (!h || !o.hits) { _m.makeScale(0, 0, 0); hits.setMatrixAt(i, _m); continue; }
    const a = (t - h[0]) / 0.3, s = (0.6 + a * 2.2) * clamp(h[2] / 1.6, 0.35, 1.3); _q.setFromUnitVectors(V(0, 0, 1), h[1]); _m.compose(h[1].clone().multiplyScalar(XRAD * 0.995), _q, V(s, s, s)); hits.setMatrixAt(i, _m);
    hits.setColorAt(i, _c.clone().multiplyScalar((1 - a) * 1.6 * (o.hits))); }
  hits.instanceMatrix.needsUpdate = true; if (hits.instanceColor) hits.instanceColor.needsUpdate = true;
  return hitList; }
function pressureArrows(k, heat) { arrows.visible = k > 0.01; heatCol(heat, arrowM.color); heatCol(heat, arrowM.emissive);
  ARW.forEach((g, i) => { const w = 1 + 0.08 * Math.sin(i * 3.1 + performance.now() * 0); g.scale.set(1, Math.max(0.001, k * w), 1); }); }
// the pressure gauge (pushed into the valve of the park ball)
const gauge = (() => { const g = new THREE.Group();
  const brass = new THREE.MeshStandardMaterial({ color: 0xc9a25a, metalness: 0.9, roughness: 0.28 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.022, 48), new THREE.MeshStandardMaterial({ color: 0x1b1d22, roughness: 0.4 })); body.rotation.x = Math.PI / 2; g.add(body);
  const bez = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.005, 12, 48), brass); bez.position.z = 0.011; g.add(bez);
  const [c, x] = canvas(512, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  x.fillStyle = '#f4f1e8'; x.beginPath(); x.arc(256, 256, 250, 0, 7); x.fill();
  const A = v => (-225 + v / 1.2 * 270) * Math.PI / 180;    // 0..1.2 bar over 270 deg
  x.lineWidth = 26; x.strokeStyle = '#3fae5a'; x.beginPath(); x.arc(256, 256, 205, A(0.6) , A(1.1)); x.stroke();
  x.strokeStyle = '#d84a3a'; x.beginPath(); x.arc(256, 256, 205, A(0), A(0.6)); x.stroke();
  x.strokeStyle = '#111'; x.fillStyle = '#111'; x.font = `700 40px ${FONT}`; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let v = 0; v <= 1.2001; v += 0.05) { const a = A(v), big = Math.abs(v * 5 - Math.round(v * 5)) < 0.01; x.lineWidth = big ? 6 : 3; x.beginPath(); x.moveTo(256 + Math.cos(a) * (big ? 168 : 182), 256 + Math.sin(a) * (big ? 168 : 182)); x.lineTo(256 + Math.cos(a) * 222, 256 + Math.sin(a) * 222); x.stroke();
    if (big) x.fillText(v.toFixed(1), 256 + Math.cos(a) * 128, 256 + Math.sin(a) * 128); }
  x.font = `800 34px ${FONT}`; x.fillText('BAR', 256, 360);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.047, 64), new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 })); face.position.z = 0.0115; g.add(face);
  const nd = new THREE.Group(); nd.position.z = 0.013; g.add(nd);
  const needle = new THREE.Mesh(new THREE.BoxGeometry(0.0035, 0.04, 0.0015), new THREE.MeshStandardMaterial({ color: 0xc8231e, roughness: 0.4 })); needle.position.y = 0.017; nd.add(needle);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.004, 16), brass); hub.rotation.x = Math.PI / 2; nd.add(hub);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.048, 48), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.06 })); glass.position.z = 0.016; g.add(glass);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.05, 16), brass); stem.position.set(0, -0.07, 0); g.add(stem);
  const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.0022, 0.0022, 0.03, 10), new THREE.MeshStandardMaterial({ color: 0xdddddd, metalness: 1, roughness: 0.2 })); pin.position.set(0, -0.105, 0); g.add(pin);
  scene.add(g); g.visible = false;
  return { g, set(v) { nd.rotation.z = -(A(v) + Math.PI / 2); } }; })();

// ======================= the warm hallway (radiator corner), off to the side =======================
const HALL = V(40, 0, 0);
const hall = (() => { const g = new THREE.Group(); g.position.copy(HALL); scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshStandardMaterial({ map: tex('./assets/ph/tex/wood_floor_deck/Diffuse.jpg', 3, true), normalMap: tex('./assets/ph/tex/wood_floor_deck/nor_gl.jpg', 3), roughness: 0.6, color: 0xd9b89a }));
  fl.rotation.x = -Math.PI / 2; fl.position.y = 0.004; fl.receiveShadow = true; g.add(fl);
  const wm = new THREE.MeshStandardMaterial({ color: 0xe8dccb, roughness: 0.9 }); const w = new THREE.Mesh(new THREE.PlaneGeometry(4, 2.6), wm); w.position.set(0, 1.3, -0.6); w.receiveShadow = true; g.add(w);
  const sk = new THREE.Mesh(new THREE.BoxGeometry(4, 0.09, 0.015), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5 })); sk.position.set(0, 0.045, -0.59); g.add(sk);
  const rm = new THREE.MeshStandardMaterial({ color: 0xf4f4f0, roughness: 0.35, metalness: 0.1 });
  for (let i = 0; i < 14; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.6, 0.08), rm); f.position.set(-0.4 + i * 0.062, 0.48, -0.52); f.castShadow = f.receiveShadow = true; g.add(f); }
  for (const y of [0.2, 0.76]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.9, 16), rm); p.rotation.z = Math.PI / 2; p.position.set(0, y, -0.52); g.add(p); }
  const valve = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.08, 16), new THREE.MeshStandardMaterial({ color: 0xd0d0d0, metalness: 0.9, roughness: 0.25 })); valve.position.set(0.5, 0.2, -0.52); g.add(valve);
  const lampL = new THREE.PointLight(0xffb26b, 5, 6, 1.6); lampL.position.set(-0.9, 1.5, 0.6); lampL.castShadow = true; lampL.shadow.mapSize.set(1024, 1024); lampL.shadow.bias = -0.002; g.add(lampL);
  const glow = new THREE.PointLight(0xff8a4a, 0, 1.6, 2); glow.position.set(0, 0.48, -0.35); g.add(glow);
  const amb = new THREE.HemisphereLight(0xffe2c4, 0x553a2a, 0.0); g.add(amb);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.5), new THREE.MeshStandardMaterial({ color: 0x5b6f86, roughness: 0.7 })); pic.position.set(0.3, 1.55, -0.595); g.add(pic);
  const fr = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.56, 0.02), new THREE.MeshStandardMaterial({ color: 0x3a2a1e, roughness: 0.6 })); fr.position.set(0.3, 1.55, -0.6); g.add(fr);
  return { g, lampL, glow, amb }; })();
// heat shimmer: wavy, faint warm sheets rising off the radiator
const shimmer = (() => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: 'uniform float uT; varying vec2 vUv; void main(){ float w = sin(vUv.y*18.0 - uT*4.0 + sin(vUv.x*9.0+uT)*2.0)*0.5+0.5; float a = w*0.05*(1.0-vUv.y)*smoothstep(0.0,0.2,vUv.x)*smoothstep(1.0,0.8,vUv.x); gl_FragColor = vec4(1.0,0.6,0.3,a); }' });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.8), m); p.position.set(HALL.x, 1.15, -0.45); scene.add(p); return p; })();

// ======================= Z-Image photo inserts (camera-locked card) =======================
const AI = {}; for (const n of ['frost', 'gauge', 'radiator']) { const t = TL.load(`./assets/ai/${n}.png`, undefined, undefined, () => {}); t.colorSpace = THREE.SRGBColorSpace; AI[n] = t; }
const card = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ toneMapped: false, depthTest: false, depthWrite: false, fog: false }));
card.renderOrder = 999; card.frustumCulled = false; card.visible = false; scene.add(card);
function photoShot(name, t, T, o = {}) {
  const k = smooth(t / T), z = lerp(o.z0 ?? 1.0, o.z1 ?? 1.1, k);
  CAM.fov = 40; CAM.position.set(0, 40, 0); CAM.up.set(0, 1, 0); CAM.lookAt(0, 40, -1); CAM.updateProjectionMatrix();
  const d = 0.5, h = 2 * d * Math.tan(THREE.MathUtils.degToRad(20)), w = h * 720 / 1280, img = AI[name].image, ar = img ? img.width / img.height : 0.5625;
  const cw = Math.max(w, h * ar), ch = cw / ar;
  card.position.copy(CAM.position).add(V(lerp(o.x0 ?? 0, o.x1 ?? 0, k) * w, lerp(o.y0 ?? 0, o.y1 ?? 0, k) * h, -d)).add(hand(t, 0.25)); card.quaternion.copy(CAM.quaternion); card.scale.set(cw * z, ch * z, 1);
  card.material.map = AI[name]; card.material.color.setScalar(o.bright ?? 1); card.material.needsUpdate = true; card.visible = true;
  return { exposure: 1.0, bloom: 0.3 }; }

// ======================= people =======================
const BOY = makeReal({ who: QS.get('boy') || 'real_teen', clip: CL['kimodo/fb_kick'], idle: [0, 1] }); scene.add(BOY.root);
BOY.root.traverse(o => { if (o.isMesh && /suit|shirt|sweater/i.test(o.name)) { o.material = o.material.clone(); o.material.color = new THREE.Color(0x24304a); } });   // a dark navy training top (cold morning)
let blinkT = [0.6, 2.3, 3.9, 5.2];
const blink = t => blinkT.some(b => t > b && t < b + 0.12) ? 1 : 0;
function boy(t, clip, o = {}) { BOY.root.visible = true; BOY.tick(t); BOY.root.position.copy(o.at || V()); BOY.root.rotation.set(0, o.ry || 0, 0);
  BOY.setPose({ clip, from: o.from ?? 0, speed: o.speed ?? 1, travel: o.travel, neck: o.neck, head: o.head });
  BOY.setFace({ blink: blink(t), ...(o.face || {}) }); }
const handsMid = () => { const l = BOY.B.LeftHand.getWorldPosition(V()), r = BOY.B.RightHand.getWorldPosition(V()); return [l.clone().add(r).multiplyScalar(0.5), l.distanceTo(r)]; };
const chestFwd = () => { const q = BOY.B.Spine1.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(BOY.root.quaternion); return f; };
// kick contact: the moment the right toe moves fastest (found from the clip itself)
const KICK = (() => { let best = 0, bt = 1, prev = null; const d = 1 / 30;
  for (let t = 0.3; t < 3.8; t += d) { BOY.tick(t); BOY.root.position.set(0, 0, 0); BOY.root.rotation.set(0, 0, 0); BOY.setPose({ clip: CL['kimodo/fb_kick'], from: 0, speed: 1, travel: true });
    const p = BOY.B.RightToeBase ? BOY.B.RightToeBase.getWorldPosition(V()) : BOY.B.RightFoot.getWorldPosition(V()); if (prev) { const v = p.distanceTo(prev) / d; if (v > best) { best = v; bt = t; } } prev = p; }
  BOY.tick(bt); BOY.setPose({ clip: CL['kimodo/fb_kick'], from: 0, speed: 1, travel: true }); const toe = (BOY.B.RightToeBase || BOY.B.RightFoot).getWorldPosition(V());
  const hips = BOY.B.Hips.getWorldPosition(V()); return { t: bt, toe, dir: V(toe.x - hips.x, 0, toe.z - hips.z).length() > 0.05 ? V(0, 0, 1) : V(0, 0, 1) }; })();
const BALL0 = V(KICK.toe.x, R, KICK.toe.z + 0.06);
function deadRoll(a) { const k = 1.7, v0 = 3.4, d = a <= 0 ? 0 : v0 / k * (1 - Math.exp(-k * a)); return d; }   // the "dead" cold kick: short, heavy, stops
// bounce clip: ball in the hands while they are close together; free fall + bounce when they open (found from the clip)
const BOUNCE = (() => { const d = 1 / 30, sam = [];
  for (let t = 0; t < 6; t += d) { BOY.tick(t); BOY.root.position.set(0, 0, 0); BOY.root.rotation.set(0, 0, 0); BOY.setPose({ clip: CL['kimodo/fb_bounce'], from: 0, speed: 1 }); const [m, w] = handsMid(); sam.push({ t, m, w }); }
  const held = sam.map(s => s.w < 0.34 && s.m.y > 0.5);
  let rel = null, cat = null; for (let i = 1; i < sam.length; i++) { if (rel === null && held[i - 1] && !held[i] && sam[i].t > 0.5) rel = i - 1; if (rel !== null && cat === null && !held[i - 1] && held[i]) cat = i; }
  return { sam, rel: rel !== null ? sam[rel] : null, cat: cat !== null ? sam[cat] : null }; })();
console.log('kick contact', KICK.t.toFixed(2), 'bounce', BOUNCE.rel && BOUNCE.rel.t.toFixed(2), BOUNCE.cat && BOUNCE.cat.t.toFixed(2));

// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 200);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
function base(t, o = {}) {
  if (!envDone && window.__R) { const pm = new THREE.PMREMGenerator(window.__R); scene.environment = pm.fromEquirectangular(hdr).texture; scene.environmentIntensity = 0.55; envDone = true; }
  card.visible = false; BOY.root.visible = false; ball.g.visible = false; gauge.g.visible = false; noBreath(); faceKey.intensity = 0;
  ball.frost((o.frost ?? 0.35) * 0.45); ball.shape(0, 0); arrows.visible = false; shimmer.visible = false; hall.lampL.intensity = 0; hall.glow.intensity = 0; hall.amb.intensity = 0;
  const xr = !!o.xr; scene.fog = xr ? null : FOG; sky.visible = !xr; scene.background = xr ? new THREE.Color(0x060b16) : null; xset.visible = xr;
  sun.intensity = xr ? 0 : 2.6; hemi.intensity = xr ? 0.15 : 1.1; }
const key = (pos, look, k = 1) => { faceKey.position.copy(pos); faceKey.target.position.copy(look); faceKey.intensity = 3.2 * k; };
const lab = (t0, t1, s, size, top) => LABELS.push([t0, t1, s, size, top]);

// ======================= shots (one per voice line) =======================
const FN = [
  // 0 "A freezing morning. You kick your football... and it just dies."
  (t, T) => { base(t); const cut = T.dur * 0.62, kt0 = Math.max(0, KICK.t - 1.6);
    const ct = kt0 + t * 0.95; boy(t, CL['kimodo/fb_kick'], { from: kt0, speed: 0.95, travel: true, face: { brow: -0.2, blink: blink(t) } }); breath(BOY, t + 0.8, 1.6);
    const a = ct - KICK.t, d = deadRoll(a); ballAt(BALL0.clone().add(V(0, 0, d)), d / R); ball.frost(0.3);
    if (t < cut) { const hp = BOY.headPos(); key(hp.clone().add(V(1.5, 0.4, 2)), hp, 0.8);
      shotCam(L3(V(1.9, 0.55, BALL0.z + 1.6), V(1.7, 0.6, BALL0.z + 1.3), t / cut).add(hand(t)), V(0.15, 0.75, BALL0.z - 0.1), 40, 0.04); return { exposure: 1.0, bloom: 0.35 }; }
    const bp = ball.g.position; shotCam(V(bp.x + 0.5, 0.12, bp.z + 1.25 - (t - cut) * 0.05), V(bp.x, 0.09, bp.z), 30, -0.03);
    return { exposure: 1.0, bloom: 0.3, dof: { focus: 1.3, aperture: 0.006, maxblur: 0.014 } }; },
  // 1 "Is it flat? No. Not a single bit of air got out."
  (t, T) => { base(t); boy(t, CL['kimodo/fb_squeeze'], { from: 0.3, speed: 0.9, face: { brow: 0.35 + 0.25 * smooth(range(t, 1.2, 0.5)), worry: 0.2, look: [0, -0.35] } }); breath(BOY, t, 1.8, 0.8);
    const [m] = handsMid(); ballAt(m.clone().add(V(0, 0.0, 0.07)), 0.4); const sq = Math.max(0, Math.sin(t * 5.2)) * 0.12 * (t < 2.2 ? 1 : 0); ball.shape(0, sq, V(-0.3, 0.2, 1)); ball.frost(0.25);
    const hp = BOY.headPos(); key(hp.clone().add(V(0.8, 0.3, 1.6)), hp, 1);
    shotCam(L3(hp.clone().add(V(0.35, -0.2, 1.25)), hp.clone().add(V(0.3, -0.22, 1.0)), smooth(t / T.dur)).add(hand(t)), hp.clone().lerp(m, 0.45), 34, 0.02);
    return { exposure: 1.02, dof: { focus: 1.05, aperture: 0.003, maxblur: 0.01 } }; },
  // 2 "Inside, the ball is packed with air molecules, flying around."
  (t, T) => { base(t, { xr: true }); molecules(t + 1, () => 1.7, 1, { hits: 0.4 }); xfrost.material.opacity = 0;
    const c2 = T.dur * 0.5, k = smooth(t / c2);
    if (t < c2) shotCam(XR.clone().add(L3(V(0.6, 0.5, 3.6), V(0.15, 0.1, 1.55), k)), XR.clone().add(V(0, -0.02, 0)), 40, 0.05 * Math.sin(t * 0.7));
    else { const q = smooth((t - c2) / (T.dur - c2)); shotCam(XR.clone().add(L3(V(-0.2, -0.3, 0.55), V(-0.1, -0.25, 0.1), q)), XR.clone().add(V(0.4, 0.2, -0.8)), 55, -0.06); }
    return { exposure: 1.0, bloom: 0.75 }; },
  // 3 "They slam into the wall, and that push is the pressure."
  (t, T) => { base(t, { xr: true }); molecules(t + 3, () => 1.7, 1, { hits: 1 }); const ak = smooth(range(t, T.dur * 0.45, 0.5)); pressureArrows(ak * 1.0, 1);
    const k = smooth(t / T.dur); if (t < T.dur * 0.45) shotCam(XR.clone().add(V(0.35, 0.25, 0.25).add(V(0, 0, -0.1 * k))), XR.clone().add(V(0.9, 0.35, -0.3)), 50, 0.04);
    else shotCam(XR.clone().add(L3(V(1.6, 0.8, 2.6), V(1.9, 1.0, 3.2), k)), XR, 40, 0.03);
    return { exposure: 1.0, bloom: 0.8 }; },
  // 4 "But in the cold, they slow right down."
  (t, T) => { const cut = T.dur * 0.42;
    if (t < cut) { base(t, { frost: 0.4 }); boy(t, CL['kimodo/fb_coldhands'], { from: 0.4, speed: 1.0, face: { brow: 0.25, worry: 0.5, blink: blink(t + 1) } }); breath(BOY, t + 1.2, 1.1, 1.2);
      const hp = BOY.headPos(); key(hp.clone().add(V(-0.6, 0.3, 1.6)), hp, 1); shotCam(hp.clone().add(V(-0.35, -0.12, 1.15)).add(hand(t)), hp.clone().add(V(0, -0.14, 0)), 34, -0.03);
      return { exposure: 1.0, dof: { focus: 1.2, aperture: 0.003, maxblur: 0.01 } }; }
    base(t, { xr: true }); const a = t - cut, heat = 1 - smooth(a / 0.45); molecules(a + 5, tt => lerp(1.7, 0.45, smooth(tt - 5)), heat, { hits: 0.6 }); xfrost.material.opacity = 0.55 * smooth(a / 1.2);
    if (shellM.userData.sd) shellM.userData.sd.uniforms.uTint.value.copy(new THREE.Color(0x9fdcff)).lerp(new THREE.Color(0xd8f0ff), 1 - heat);
    shotCam(XR.clone().add(V(-0.3, 0.3, 2.3 - a * 0.15)), XR, 40, -0.04); return { exposure: 1.0, bloom: 0.6 }; },
  // 5 "Softer hits. Less push. The ball goes soft."
  (t, T) => { const cut = T.dur * 0.5;
    if (t < cut) { base(t, { xr: true }); molecules(t + 8, () => 0.45, 0, { hits: 0.7 }); pressureArrows(0.45 - 0.15 * smooth(t / cut), 0); xfrost.material.opacity = 0.55;
      shotCam(XR.clone().add(V(1.5, 0.7, 2.5)), XR, 40, 0.03); return { exposure: 1.0, bloom: 0.6 }; }
    // the cold ball is dropped on the frosty grass: a dull, squashy bounce
    base(t, { frost: 0.55 }); const a = t - cut, h0 = 0.5, g = 9.8, tf = Math.sqrt(2 * h0 / g); let y, sq = 0;
    if (a < tf) y = h0 - 0.5 * g * a * a; else { const b = a - tf, vb = Math.sqrt(2 * g * h0) * 0.32, tb = 2 * vb / g; if (b < 0.09) { sq = 0.22 * Math.sin(b / 0.09 * Math.PI); y = 0; } else { const c = (b - 0.09) % (tb + 0.09); y = c < tb ? vb * c - 0.5 * g * c * c : 0; } }
    ballAt(V(0.3, R + Math.max(0, y) - sq * R, 1.2), a * 0.6); ball.shape(sq, 0);
    shotCam(V(0.7, 0.16, 2.0), V(0.3, 0.22, 1.2), 36, 0.02); return { exposure: 1.0, dof: { focus: 1.05, aperture: 0.004, maxblur: 0.012 } }; },
  // 6 "Point eight bar drops to under point seven. And the rubber stiffens too."
  (t, T) => { base(t, { frost: 0.4 }); const cut = T.dur * 0.6; const bp = V(0.3, R, 1.2); ballAt(bp, 0.3, V(0, 1, 0));
    gauge.g.visible = true; gauge.g.position.copy(bp).add(V(0, R + 0.115, 0)); gauge.g.rotation.set(0, 0.25, 0); gauge.set(lerp(0.8, 0.68, smooth(range(t, 0.35, cut - 0.6))));
    if (t < cut) { const gp = gauge.g.position; key(gp.clone().add(V(0.3, 0.4, 0.6)), gp, 0.8); shotCam(L3(gp.clone().add(V(0.06, 0.02, 0.34)), gp.clone().add(V(0.05, 0.01, 0.25)), t / cut).add(hand(t, 0.3)), gp.clone().add(V(0, -0.005, 0)), 34, 0.02);
      return { exposure: 1.0, dof: { focus: 0.28, aperture: 0.008, maxblur: 0.012 } }; }
    gauge.g.visible = false; const a = t - cut; ball.frost(0.35 + 0.55 * smooth(a / (T.dur - cut))); key(bp.clone().add(V(0.4, 0.3, 0.5)), bp, 0.2);
    shotCam(bp.clone().add(V(0.1, 0.1, 0.42 - a * 0.05)), bp.clone().add(V(0, 0.02, 0)), 30, -0.02); return { exposure: 0.8, bloom: 0.4, dof: { focus: 0.42, aperture: 0.005, maxblur: 0.01 } }; },
  // 7 "Now bring it inside to warm up."
  (t, T) => { const cut = T.dur * 0.55;
    if (t < cut) { base(t, { frost: 0.4 * (1 - smooth(t / cut)) }); scene.fog = null; hall.lampL.intensity = 1.4; hall.amb.intensity = 0.35; hall.glow.intensity = 0.35; sun.intensity = 0; hemi.intensity = 0.2; shimmer.visible = true; shimmer.material.uniforms.uT.value = t;
      const bp = HALL.clone().add(V(0.3, R + 0.004, -0.25)); ballAt(bp, 0.6, V(0, 1, 0)); key(bp.clone().add(V(-0.3, 0.5, 0.6)), bp, 0.5);
      shotCam(L3(HALL.clone().add(V(0.85, 0.55, 1.15)), HALL.clone().add(V(0.7, 0.45, 0.85)), smooth(t / cut)).add(hand(t)), HALL.clone().add(V(0.22, 0.3, -0.4)), 38, 0.03);
      return { exposure: 0.9, bloom: 0.12, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.01 } }; }
    base(t, { xr: true }); const a = t - cut, heat = smooth(a / 0.7); molecules(a + 9, tt => lerp(0.45, 1.8, smooth(tt - 9)), heat, { hits: 0.8 }); xfrost.material.opacity = 0.55 * (1 - heat);
    if (shellM.userData.sd) shellM.userData.sd.uniforms.uTint.value.copy(new THREE.Color(0xd8f0ff)).lerp(new THREE.Color(0xffc89a), heat);
    pressureArrows(0.3 + 0.7 * heat, heat); shotCam(XR.clone().add(V(1.2, 0.5, 2.4 + a * 0.1)), XR, 42, 0.02); return { exposure: 1.0, bloom: 0.8 }; },
  // 8 "Same ball, same air. And the bounce is back."
  (t, T) => { base(t, { frost: 0 }); const from = Math.max(0, (BOUNCE.rel ? BOUNCE.rel.t : 1.5) - 1.0), ct = from + t;
    boy(t, CL['kimodo/fb_bounce'], { from, speed: 1, face: { smile: smooth(range(t, 1.2, 0.4)) * 0.9, brow: 0.2, blink: blink(t + 0.3) } }); breath(BOY, t + 0.5, 1.8, 0.6);
    let bpos; const [m] = handsMid(); const rel = BOUNCE.rel, cat = BOUNCE.cat;
    if (rel && cat && ct > rel.t && ct < cat.t) { const a = ct - rel.t, D = cat.t - rel.t, y0 = rel.m.y, y1 = cat.m.y, g = 9.8;
      const t1 = D * 0.42; // fall to the ground, then rise lively to the catch
      if (a < t1) { const v0 = (R - y0 + 0.5 * g * t1 * t1) / t1; bpos = L3(rel.m, V(rel.m.x, 0, rel.m.z), 0).setY(Math.max(R, y0 + v0 * a - 0.5 * g * a * a)); }
      else { const b = a - t1, D2 = D - t1, vup = (y1 - R + 0.5 * g * D2 * D2) / D2; bpos = L3(rel.m, cat.m, b / D2).setY(R + vup * b - 0.5 * g * b * b); }
      const sq = Math.abs(a - t1) < 0.05 ? 0.12 * (1 - Math.abs(a - t1) / 0.05) : 0; ball.shape(sq, 0); bpos.add(V(0, 0, 0.07)); }
    else bpos = m.clone().add(V(0, 0, 0.07));
    if (rel && ct > rel.t && ct < (cat ? cat.t : 99)) bpos.copy(bpos); ballAt(bpos, ct * 2);
    const hp = BOY.headPos(); key(hp.clone().add(V(0.9, 0.4, 1.8)), hp, 1);
    shotCam(L3(V(0.55, 1.05, 2.6), V(0.45, 1.1, 2.3), smooth(t / T.dur)).add(hand(t)), V(0.0, 0.85, 0.1), 40, 0.02); return { exposure: 1.02, bloom: 0.35 }; },
];
// labels (times are global, from the beats)
{ const b = BEATS; const W = (i, f) => b[i][0] + (b[i][1] - b[i][0]) * f;
  lab(W(1, 0.55), b[1][1], '0 AIR LOST', 64);
  lab(W(2, 0.35), b[2][1], 'AIR MOLECULES', 58);
  lab(W(3, 0.5), b[3][1], '= PRESSURE', 64);
  lab(W(4, 0.45), b[4][1], '0°C', 80);
  lab(W(6, 0.08), W(6, 0.3), '0.80 BAR', 60); lab(W(6, 0.36), W(6, 0.6), '0.68 BAR', 60);
  lab(W(6, 0.62), b[6][1], 'STIFF RUBBER', 58);
  lab(W(8, 0.55), b[8][1], 'DID YOURS GO FLAT? 👇', 46); }
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { return FN[Math.min(i, FN.length - 1)](lt, T); } }; } }));
window.__dbg = { BOY, ball, CAM, KICK, BOUNCE, THREE, gauge };
