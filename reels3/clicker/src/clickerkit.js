// "The Toy That Saved Paratroopers on D-Day" kit (16 Dec 2026): moonlit Normandy hedgerow field (cold blue moon key,
// ground mist, distant flak), the night sky full of parachutes and C-47s, the brass cricket clicker (stamped body +
// spring-steel tongue that snaps), a foreground M1 rifle for over-the-barrel shots, sound-ring pulses.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, glowTexture } from './textures.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
function canvasTex(w, h, draw, repeat = null, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); } t.anisotropy = 8; return t; }
function noiseTex(seed, base, spread, n = 4000, size = 256, repeat = null, srgb = true, blob = [1, 4]) {
  const r = rng(seed);
  return canvasTex(size, size, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { const v = (r() - 0.5) * spread; x.fillStyle = v > 0 ? `rgba(255,255,255,${v})` : `rgba(0,0,0,${-v})`; const s = blob[0] + r() * blob[1]; x.beginPath(); x.arc(r() * w, r() * h, s, 0, 7); x.fill(); } }, repeat, srgb); }

// ---------------- moonlit hedgerow field ----------------
// soldiers stand at A = (-1.3, 0, 0) facing +x and B = (1.3, 0, 0) facing -x, in a gap of the hedge that runs along z
export const PA = V(-1.3, 0, 0), PB = V(1.3, 0, 0);
export function moonWorld(scene) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x050a1c); u.mid.value.set(0x0e1a3a); u.horizon.value.set(0x2c426e); u.floorC.value.set(0x080b0a);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x6f86c0); h.groundColor.set(0x10160f); h.intensity = 0.7; });
  const key = scene.userData.key; key.color.set(0xb4c8ff); key.intensity = 1.6; key.position.set(-3, 9, 7);   // moon, high and in front of the field
  scene.children.filter(o => o.isDirectionalLight && o !== key).forEach(d => { d.color.set(0x7088c0); d.intensity = 0.3; });
  scene.environmentIntensity = 0.3;
  scene.fog = new THREE.FogExp2(0x16223a, 0.028);
  const W = new THREE.Group(); scene.add(W); const r = rng(21);
  // dewy meadow grass
  const gC = noiseTex(51, '#27341f', 0.22, 12000, 512, [18, 18], true, [1, 3]), gB = noiseTex(52, '#808080', 0.6, 12000, 512, [18, 18], false, [1, 2]);
  const gg = new THREE.PlaneGeometry(140, 140, 120, 120); gg.rotateX(-Math.PI / 2);
  { const P = gg.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i); P.setY(i, 0.05 * Math.sin(x * 0.7) * Math.sin(z * 0.5) + (Math.hypot(x, z) > 8 ? 0.4 * Math.sin(x * 0.11 + 1) * Math.sin(z * 0.09) : 0)); } gg.computeVertexNormals(); }
  const ground = new THREE.Mesh(gg, new THREE.MeshStandardMaterial({ map: gC, bumpMap: gB, bumpScale: 1.5, roughness: 0.75 })); ground.receiveShadow = true; W.add(ground);
  // grass tufts close to the soldiers (blade cards)
  const bladeG = new THREE.PlaneGeometry(0.03, 0.32, 1, 3); bladeG.translate(0, 0.16, 0); { const P = bladeG.attributes.position; for (let i = 0; i < P.count; i++) { const y = P.getY(i); P.setX(i, P.getX(i) * (1 - y / 0.34)); P.setZ(i, y * y * 0.6); } }
  const blades = new THREE.InstancedMesh(bladeG, new THREE.MeshStandardMaterial({ color: 0x3e5530, roughness: 0.8, side: THREE.DoubleSide }), 5000);
  { const M = new THREE.Matrix4(), q = new THREE.Quaternion(); for (let i = 0; i < 5000; i++) { const a = r() * 6.28, d = 0.6 + r() * 9; q.setFromEuler(new THREE.Euler((r() - 0.5) * 0.4, r() * 6.28, 0)); const s = 0.6 + r() * 0.9; M.compose(V(Math.cos(a) * d, 0, Math.sin(a) * d), q, V(s, s, s)); blades.setMatrixAt(i, M); } }
  blades.receiveShadow = true; W.add(blades);
  // hedgerows: leafy walls along z on both sides of the gap (x = 0), and a far ring of hedges + trees
  const leafC = noiseTex(53, '#1d2a18', 0.35, 9000, 256, [2, 2], true, [1, 3]);
  const hedgeM = new THREE.MeshStandardMaterial({ map: leafC, color: 0xc8dcc0, roughness: 0.95 }); const sph = new THREE.IcosahedronGeometry(1, 3);
  { const P = sph.attributes.position; for (let i = 0; i < P.count; i++) { const v = V(P.getX(i), P.getY(i), P.getZ(i)); const k = 1 + 0.12 * Math.sin(v.x * 9) * Math.sin(v.y * 7) * Math.sin(v.z * 8); P.setXYZ(i, v.x * k, v.y * k, v.z * k); } sph.computeVertexNormals(); }
  const N = 164, hedge = new THREE.InstancedMesh(sph, hedgeM, N); const M = new THREE.Matrix4(), q = new THREE.Quaternion(); let n = 0;
  // one dense hedge wall BEHIND the two men (z ~ -2.6, along x): a dark backdrop that never blocks a camera in front
  for (let i = 0; i < 70; i++) { const x = -14 + i * 0.4 + (r() - 0.5) * 0.3, row = i % 2, s = 0.55 + r() * 0.35; M.compose(V(x, row ? 1.55 + r() * 0.5 : 0.55 + r() * 0.3, -2.6 - row * 0.25 + (r() - 0.5) * 0.3), q, V(s * 1.2, s * (1 + r() * 0.3), s)); hedge.setMatrixAt(n++, M); }
  for (; n < N; n++) { const a = r() * 6.28, d = 16 + r() * 10, s = 1.8 + r() * 2.2; M.compose(V(Math.cos(a) * d, s * 0.6, Math.sin(a) * d), q, V(s, s * (0.8 + r() * 0.6), s)); hedge.setMatrixAt(n, M); }
  hedge.castShadow = hedge.receiveShadow = true; W.add(hedge);
  // apple trees in the field, one with a parachute caught in it
  const barkM = new THREE.MeshStandardMaterial({ color: 0x2a2219, roughness: 0.95 }); const crownM = new THREE.MeshStandardMaterial({ map: leafC, color: 0x8aa080, roughness: 0.95 });
  const trees = [];
  for (const [x, z, h] of [[-6.5, -5, 3.2], [5.5, -6.5, 3.6], [-8, 6, 3.0], [7.5, 5, 3.4]]) { const t = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, h, 8), barkM); tr.position.y = h / 2; t.add(tr);
    for (let k = 0; k < 5; k++) { const c = new THREE.Mesh(sph, crownM); c.position.set((r() - 0.5) * 1.6, h + (r() - 0.2) * 0.9, (r() - 0.5) * 1.6); c.scale.setScalar(0.9 + r() * 0.6); c.castShadow = true; t.add(c); }
    tr.castShadow = true; t.position.set(x, 0, z); W.add(t); trees.push(t); }
  const caught = parachute({ color: 0xe8e2cc, trooper: false }); caught.position.set(5.6, 3.9, -6.2); caught.rotation.set(0.9, 0.4, 0.5); caught.scale.setScalar(0.85); caught.visible = false; W.add(caught);
  // moon
  const moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(240,246,255,1)', 'rgba(150,180,255,0)'), depthWrite: false, fog: false, transparent: true })); moon.scale.setScalar(9); moon.position.set(-18, 26, -55); scene.add(moon);
  const moonDisc = new THREE.Mesh(new THREE.CircleGeometry(1.6, 48), new THREE.MeshBasicMaterial({ color: 0xf4f6ff, fog: false })); moonDisc.position.copy(moon.position); moonDisc.lookAt(0, 1.6, 0); scene.add(moonDisc);
  // ground mist (soft sprites drifting low) - "something in the air"
  const mistT = glowTexture('rgba(170,190,230,0.55)', 'rgba(170,190,230,0)'); const mist = [];
  for (let i = 0; i < 70; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: mistT, transparent: true, depthWrite: false, opacity: 0.16 })); const a = r() * 6.28, d = 5 + r() * 14; s.userData.p = [Math.cos(a) * d, 0.12 + r() * 0.3, Math.sin(a) * d, 0.1 + r() * 0.2]; s.scale.set(3 + r() * 3, 0.6 + r() * 0.6, 1); scene.add(s); mist.push(s); }
  // distant flak bursts and rising tracers over the hedges
  const flakT = glowTexture('rgba(255,220,170,1)', 'rgba(255,140,60,0)'); const flak = [];
  for (let i = 0; i < 9; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flakT, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true })); const a = r() * 6.28; s.userData.p = [Math.cos(a) * 45, 14 + r() * 16, Math.sin(a) * 45, r() * 3, 1.2 + r() * 1.6]; scene.add(s); flak.push(s); }
  const TR = 14, trp = new Float32Array(TR * 6), trd = []; for (let i = 0; i < TR; i++) { const a = r() * 6.28; trd.push([Math.cos(a) * 40, Math.sin(a) * 40, (r() - 0.5) * 0.6, r() * 2]); }
  const trg = new THREE.BufferGeometry(); trg.setAttribute('position', new THREE.BufferAttribute(trp, 3));
  const tracers = new THREE.LineSegments(trg, new THREE.LineBasicMaterial({ color: 0xffb070, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); tracers.frustumCulled = false; scene.add(tracers);
  function update(t) {
    mist.forEach(s => { const [x, y, z, sp] = s.userData.p; s.position.set(x + Math.sin(t * sp + z) * 0.8 + t * sp * 0.6, y, z); });
    flak.forEach(s => { const [x, y, z, ph, per] = s.userData.p; const a = ((t + ph) % per) / per; s.position.set(x, y, z); s.scale.setScalar(a < 0.15 ? 2 + a * 20 : 0.001); s.material.opacity = a < 0.15 ? 1 - a / 0.15 : 0; });
    for (let i = 0; i < TR; i++) { const [x, z, sl, ph] = trd[i]; const a = ((t * 0.9 + ph) % 2) / 2, y = a * 40; trp.set([x * (1 - a * 0.2), y, z * (1 - a * 0.2) + sl * y, x * (1 - a * 0.2), y + 2.2, z * (1 - a * 0.2) + sl * (y + 2.2)], i * 6); }
    trg.attributes.position.needsUpdate = true;
  }
  return { W, update, moon, trees };
}

// ---------------- parachute (+ hanging trooper silhouette) ----------------
export function parachute({ color = 0xd8d2b8, trooper = true } = {}) {
  const g = new THREE.Group();
  const canG = new THREE.SphereGeometry(3, 24, 10, 0, Math.PI * 2, 0, Math.PI * 0.42); { const P = canG.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), a = Math.atan2(z, x); const k = 1 + 0.05 * Math.cos(a * 12); P.setX(i, x * k); P.setZ(i, z * k); } canG.computeVertexNormals(); }
  const can = new THREE.Mesh(canG, new THREE.MeshStandardMaterial({ color, roughness: 0.8, side: THREE.DoubleSide, emissive: 0x1a2238, emissiveIntensity: 0.4 })); can.scale.y = 0.7; can.castShadow = true; g.add(can);
  const rimY = 3 * Math.cos(Math.PI * 0.42) * 0.7, rimR = 3 * Math.sin(Math.PI * 0.42) * 1.0;
  const lp = []; for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; lp.push(Math.cos(a) * rimR, rimY, Math.sin(a) * rimR, 0, rimY - 5.2, 0); }
  const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3)); g.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: 0x9a9888, transparent: true, opacity: 0.6 })));
  if (trooper) { const m = new THREE.MeshStandardMaterial({ color: 0x5a6044, roughness: 0.85, emissive: 0x1a2030, emissiveIntensity: 0.5 }); const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.9, 4, 8), m); body.position.y = rimY - 5.9; g.add(body);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), m); head.position.y = rimY - 5.2; g.add(head);
    for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.08, 0.6, 3, 6), m); leg.position.set(s * 0.1, rimY - 6.8, 0); g.add(leg); } }
  return g;
}
// C-47 transport silhouette with glowing exhausts
export function c47() {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x1a1f2a, roughness: 0.7, metalness: 0.3 });
  const fus = new THREE.Mesh(new THREE.CapsuleGeometry(1.2, 13, 6, 14), m); fus.rotation.z = Math.PI / 2; g.add(fus);
  const wing = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.25, 29, 2, 0.1), m); wing.position.set(1.5, -0.4, 0); g.add(wing);
  const tail = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.18, 9, 2, 0.08), m); tail.position.set(-7.2, 0.3, 0); g.add(tail);
  const fin = new THREE.Mesh(new RoundedBoxGeometry(2.2, 3, 0.2, 2, 0.08), m); fin.position.set(-7.4, 1.8, 0); g.add(fin);
  const exT = glowTexture('rgba(255,170,90,1)', 'rgba(255,90,30,0)');
  for (const z of [-4.2, 4.2]) { const e = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 0.6, 3, 12), m); e.rotation.z = Math.PI / 2; e.position.set(2.4, -0.3, z); g.add(e);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: exT, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); s.scale.setScalar(1.6); s.position.set(0.6, -0.3, z); g.add(s); }
  return g;
}

// ---------------- the brass cricket clicker ----------------
export function clicker() {
  const g = new THREE.Group();
  const brassTex = noiseTex(61, '#c9a24a', 0.18, 3000, 256, [1, 1], true, [0.5, 2]);
  const brass = new THREE.MeshStandardMaterial({ map: brassTex, color: 0xffe0a0, metalness: 1, roughness: 0.28 });
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.052, 0.006, 0.022, 3, 0.0025), brass); g.add(body);
  // stamped rim ridge + rivet
  const ridge = new THREE.Mesh(new THREE.TorusGeometry(0.009, 0.0009, 8, 32), brass); ridge.rotation.x = Math.PI / 2; ridge.position.set(0.008, 0.0032, 0); ridge.scale.set(1.9, 1, 1); g.add(ridge);
  const rivet = new THREE.Mesh(new THREE.SphereGeometry(0.0022, 12, 8), brass); rivet.position.set(-0.019, 0.003, 0); rivet.scale.y = 0.5; g.add(rivet);
  // spring-steel tongue: a thin bowed strip fixed at the rivet end; press = flex down, release = snap up
  const steel = new THREE.MeshStandardMaterial({ color: 0xb8c0c8, metalness: 1, roughness: 0.2 });
  const tg = new THREE.BoxGeometry(0.036, 0.0006, 0.012, 24, 1, 1); tg.translate(0.018, 0, 0);
  const base = Float32Array.from(tg.attributes.position.array);
  const tongue = new THREE.Mesh(tg, steel); tongue.position.set(-0.016, 0.0042, 0); g.add(tongue);
  g.flex = (k) => {   // k: 0 = bowed up (rest), 1 = pressed flat/down
    const P = tg.attributes.position; for (let i = 0; i < P.count; i++) { const x = base[i * 3], u = x / 0.036; P.setY(i, base[i * 3 + 1] + (1 - k) * 0.0028 * Math.sin(u * Math.PI) - k * 0.0012 * u); } P.needsUpdate = true; tg.computeVertexNormals(); };
  g.flex(0); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// expanding sound rings (click pulses) - flat torus rings that grow and fade
export function soundRings(n = 3, color = 0xffd27a) {
  const g = new THREE.Group(); const rs = [];
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 8, 64), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); g.add(m); rs.push(m); }
  g.set = (times, t, size = 1) => rs.forEach((m, i) => { const a = t - (times[i] ?? 1e9); const on = a > 0 && a < 0.9; m.visible = on; if (!on) return; const k = a / 0.9; m.scale.setScalar(size * (0.1 + k)); m.material.opacity = (1 - k) * 0.9; });
  return g;
}

// ---------------- foreground M1 rifle (seen over the barrel; hands stay out of frame) ----------------
export function m1Rifle() {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: canvasTex(256, 64, (x, w, h) => { const gr = x.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6a3e1e'); gr.addColorStop(1, '#3e2210'); x.fillStyle = gr; x.fillRect(0, 0, w, h);
    const r = rng(9); for (let i = 0; i < 40; i++) { x.strokeStyle = `rgba(20,10,4,${0.1 + r() * 0.2})`; x.beginPath(); const y = r() * h; x.moveTo(0, y); x.bezierCurveTo(w * 0.3, y + 6, w * 0.6, y - 6, w, y + 3); x.stroke(); } }), roughness: 0.5 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x6a7078, roughness: 0.3, metalness: 0.85, emissive: 0x0b0e14, emissiveIntensity: 0.6 });
  const stock = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.07, 0.95, 3, 0.015), wood); stock.position.set(0, -0.01, -0.15); g.add(stock);
  const hand = new THREE.Mesh(new RoundedBoxGeometry(0.045, 0.035, 0.4, 3, 0.012), wood); hand.position.set(0, 0.035, 0.42); g.add(hand);
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.0095, 0.011, 0.62, 16), steel); barrel.rotation.x = Math.PI / 2; barrel.position.set(0, 0.04, 0.6); g.add(barrel);
  const rec = new THREE.Mesh(new RoundedBoxGeometry(0.042, 0.05, 0.22, 2, 0.01), steel); rec.position.set(0, 0.04, 0.1); g.add(rec);
  const sight = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.012, 0.008), steel); sight.position.set(0, 0.054, 0.9); g.add(sight);
  const rear = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.025, 0.015), steel); rear.position.set(0, 0.075, 0.0); g.add(rear);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
