// "You Hear the Bullet Before the Gun" kit (16 Dec 2026): object-only military mystery. Dusk desert valley (hills from
// sines, rocks, dry scrub, warm haze, low sun), sandbag post with an empty M1 helmet ("you"), bolt rifle on a bipod on the
// far ridge (no people), copper bullet, Mach shock cone, expanding sound shell, muzzle flash + smoke, boat wake, map arrows.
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

// sound speed vs bullet speed (m/s) and the Mach half-angle
export const VS = 343, VB = 850, MU = Math.asin(VS / VB);
// world layout: "you" (helmet post) at the origin, rifle on the far ridge up the valley (-z)
export const RIFLE = V(-3.0, 3.3, -62), TARGET_MISS = V(1.4, 1.25, 0);

// valley height field: low floor along x~0, rising hills both sides, a ridge at the rifle
export function heightAt(x, z) {
  const side = 11 * (1 - Math.exp(-Math.pow(Math.max(0, Math.abs(x) - 9) / 30, 1.6)));
  const ridge = 4.2 * Math.exp(-((z + 64) ** 2) / 90);
  const bumps = (Math.sin(x * 0.21 + z * 0.13) * 0.25 + Math.sin(x * 0.07 - z * 0.19 + 1.3) * 0.5 + Math.sin(z * 0.05) * 0.4) * (0.4 + Math.min(1, Math.abs(x) / 20));
  const flat = Math.exp(-(x * x + z * z) / 30);   // the post sits on flat ground
  return (side + ridge + bumps) * (1 - flat) + 0.0;
}

export function duskWorld(scene, { sun = 2.6 } = {}) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x1f2c55); u.mid.value.set(0x7c5a7e); u.horizon.value.set(0xffa860); u.floorC.value.set(0x5a4030);
  scene.fog = new THREE.FogExp2(0x9a6a55, 0.012);
  const key = scene.userData.key; key.color.set(0xff9a58); key.intensity = sun * 0.8; key.position.set(-14, 7, -40);
  key.shadow.camera.left = key.shadow.camera.bottom = -12; key.shadow.camera.right = key.shadow.camera.top = 12; key.shadow.camera.far = 90; key.shadow.camera.updateProjectionMatrix();
  scene.traverse(o => { if (o.isHemisphereLight) { o.color.set(0x9fb0d8); o.groundColor.set(0x8a5a3a); o.intensity = 0.6; } if (o.isDirectionalLight && o !== key) { o.color.set(0x8fa6ff); o.intensity = 0.5; } });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  // terrain
  const g = new THREE.PlaneGeometry(260, 260, 220, 220); g.rotateX(-Math.PI / 2); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) P.setY(i, heightAt(P.getX(i), P.getZ(i)));
  g.computeVertexNormals();
  const col = noiseTex(71, '#6e5640', 0.16, 16000, 512, [50, 50], true, [1, 3]), bmp = noiseTex(72, '#808080', 0.7, 16000, 512, [60, 60], false, [0.5, 2]);
  const ground = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: col, bumpMap: bmp, bumpScale: 1.2, roughness: 0.97 }));
  ground.receiveShadow = true; scene.add(ground);
  // rocks + dry scrub
  const r = rng(9); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  const rock = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0x6a5444, roughness: 0.92, flatShading: true }), 420);
  for (let i = 0; i < 420; i++) { const x = (r() - 0.5) * 120, z = -r() * 150 + 20; const dd = Math.hypot(x, z); if (dd < 7) { i--; continue; } const s = (0.1 + r() ** 3 * 1.2) * Math.min(1, 0.3 + dd / 40);
    Q.setFromEuler(E.set(r() * 3, r() * 3, r() * 3)); M.compose(V(x, heightAt(x, z) + s * 0.25, z), Q, V(s * (0.8 + r() * 0.6), s * (0.5 + r() * 0.4), s)); rock.setMatrixAt(i, M); }
  rock.castShadow = rock.receiveShadow = true; scene.add(rock);
  const scrub = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0x5b5a34, roughness: 1, flatShading: true }), 520);
  for (let i = 0; i < 520; i++) { const x = (r() - 0.5) * 110, z = -r() * 150 + 25; if (Math.hypot(x, z) < 5) { i--; continue; } const s = 0.2 + r() * 0.4;
    M.compose(V(x, heightAt(x, z) + s * 0.3, z), Q.identity(), V(s * 1.3, s * 0.65, s * 1.2)); scrub.setMatrixAt(i, M); }
  scrub.castShadow = true; scene.add(scrub);
  // low sun disc + glow on the horizon behind the rifle ridge
  const sunS = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,236,190,1)', 'rgba(255,150,70,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  sunS.position.set(-60, 22, -200); sunS.scale.setScalar(70); scene.add(sunS);
  // dust motes in the low light
  const n = 500, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) pos.set([(r() - 0.5) * 16, r() * 4, (r() - 0.5) * 16 - 2], i * 3);
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({ size: 0.035, map: glowTexture('rgba(255,220,170,1)', 'rgba(255,200,150,0)'), transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(dust);
  return { ground, update(t) { dust.position.set(Math.sin(t * 0.3) * 0.3, Math.sin(t * 0.21) * 0.1, t * 0.12 % 2); } };
}

// sandbag post with an empty helmet on top (the listener, "you")
export function post() {
  const g = new THREE.Group(); const r = rng(14);
  const sackC = noiseTex(21, '#b39a72', 0.2, 9000, 256, [2, 2]); const sackB = noiseTex(22, '#808080', 0.8, 9000, 256, [3, 3], false, [0.5, 1.2]);
  const sm = new THREE.MeshStandardMaterial({ map: sackC, bumpMap: sackB, bumpScale: 1.2, roughness: 0.95 });
  const bag = new RoundedBoxGeometry(0.62, 0.22, 0.34, 4, 0.1);
  for (let row = 0; row < 4; row++) for (let k = 0; k < 5; k++) { const m = new THREE.Mesh(bag, sm); const a = (k - 2 + (row % 2) * 0.5) * 0.19;
    m.position.set(Math.sin(a) * 1.6, 0.11 + row * 0.2, -Math.cos(a) * 1.6 + 1.6); m.rotation.y = -a + (r() - 0.5) * 0.12; m.rotation.z = (r() - 0.5) * 0.06; m.castShadow = m.receiveShadow = true; g.add(m); }
  const hel = helmet(); hel.position.set(0, 0.92, 0.02); hel.rotation.set(-0.08, 0.5, 0.04); g.add(hel); g.helmet = hel;
  return g;
}
export function helmet() {
  const prof = [[0, 1], [0.3, 0.975], [0.58, 0.885], [0.79, 0.72], [0.92, 0.5], [0.985, 0.25], [1.0, 0.05], [1.03, -0.03], [1.1, -0.085], [1.15, -0.11]].map(([r, y]) => new THREE.Vector2(r, y));
  const geo = new THREE.LatheGeometry(prof, 64);
  const col = noiseTex(31, '#6b7440', 0.14, 9000, 512, [2, 2]); const bump = noiseTex(32, '#808080', 0.7, 14000, 512, [3, 3], false, [0.6, 1.6]);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: col, bumpMap: bump, bumpScale: 0.6, roughness: 0.55, metalness: 0.35, side: THREE.DoubleSide })); m.castShadow = true;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.15, 0.035, 8, 64), new THREE.MeshStandardMaterial({ color: 0x8a8a70, roughness: 0.35, metalness: 0.8 })); rim.rotation.x = Math.PI / 2; rim.position.y = -0.11;
  const inner = new THREE.Group(); inner.add(m, rim); inner.scale.set(0.15, 0.13, 0.17);
  const h = new THREE.Group(); h.add(inner); return h;
}

// bolt-action rifle on a bipod, muzzle toward +z (local), muzzle point at h.muzzle
export function rifle() {
  const g = new THREE.Group();
  const steel = new THREE.MeshStandardMaterial({ color: 0x2b2c2e, roughness: 0.35, metalness: 0.85 });
  const wood = new THREE.MeshStandardMaterial({ map: canvasTex(256, 64, (x, w, h) => { const gr = x.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7a4a26'); gr.addColorStop(1, '#4e2c14'); x.fillStyle = gr; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { x.strokeStyle = `rgba(30,15,5,${0.1 + Math.random() * 0.2})`; x.beginPath(); const y = Math.random() * h; x.moveTo(0, y); x.bezierCurveTo(w * 0.3, y + 6, w * 0.6, y - 6, w, y + 3); x.stroke(); } }), roughness: 0.55 });
  const cyl = (r1, r2, l, m) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, l, 20), m); c.rotation.x = Math.PI / 2; c.castShadow = true; return c; };
  const barrel = cyl(0.011, 0.015, 0.72, steel); barrel.position.set(0, 0.06, 0.36); g.add(barrel);
  const rec = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.06, 0.26, 3, 0.012), steel); rec.position.set(0, 0.055, -0.08); g.add(rec);
  const sh = new THREE.Shape(); sh.moveTo(-0.62, 0.0); sh.lineTo(-0.62, -0.13); sh.quadraticCurveTo(-0.45, -0.1, -0.3, -0.05); sh.lineTo(-0.2, -0.06); sh.lineTo(0.35, 0.005); sh.lineTo(0.35, 0.05); sh.lineTo(-0.35, 0.05); sh.quadraticCurveTo(-0.5, 0.04, -0.62, 0.0);
  const stock = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.045, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.008, bevelSegments: 2 }), wood);
  stock.rotation.y = -Math.PI / 2; stock.position.set(0.0225, 0.02, 0); stock.castShadow = true; g.add(stock);
  const scope = cyl(0.018, 0.018, 0.3, steel); scope.position.set(0, 0.13, -0.06); g.add(scope);
  for (const z of [-0.23, 0.11]) { const b = cyl(0.025, 0.022, 0.07, steel); b.position.set(0, 0.13, z); g.add(b); }
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.02, 20), new THREE.MeshStandardMaterial({ color: 0x223355, roughness: 0.05, metalness: 0.9, emissive: 0x553311, emissiveIntensity: 0.6 })); lens.position.set(0, 0.13, 0.146); g.add(lens);
  const bolt = cyl(0.007, 0.007, 0.07, steel); bolt.rotation.set(0, 0, Math.PI / 2); bolt.position.set(0.05, 0.07, -0.1); g.add(bolt);
  for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.26, 8), steel); leg.position.set(s * 0.06, -0.06, 0.48); leg.rotation.z = s * 0.45; leg.castShadow = true; g.add(leg); }
  g.muzzle = V(0, 0.06, 0.73);
  // muzzle flash: glow sprite + star of streaks + light
  const fl = new THREE.Group(); fl.position.copy(g.muzzle); g.add(fl);
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,240,200,1)', 'rgba(255,140,40,0)'), blending: THREE.AdditiveBlending, depthWrite: false })); fl.add(core);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.4, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffb050, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  cone.rotation.x = -Math.PI / 2; cone.position.z = 0.2; fl.add(cone);
  const L = new THREE.PointLight(0xffa040, 0, 8, 1.5); fl.add(L);
  const smoke = [...Array(14)].map((_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(200,190,175,0.8)', 'rgba(200,190,175,0)'), transparent: true, depthWrite: false })); s.userData.d = V(Math.sin(i * 2.3) * 0.3, 0.15 + (i % 4) * 0.06, 0.4 + (i % 5) * 0.18); fl.add(s); return s; });
  g.fire = (tf) => {   // tf: seconds since the shot (negative = not yet)
    const on = tf >= 0 && tf < 0.09; core.visible = cone.visible = on; L.intensity = on ? 40 : 0; core.scale.setScalar(on ? 0.5 + Math.random() * 0.2 : 0); cone.scale.set(1, on ? 1 + Math.random() * 0.4 : 1, 1);
    smoke.forEach(s => { const a = tf - 0.02; s.visible = a > 0 && a < 3; if (!s.visible) return; const k = 1 - Math.exp(-a * 2.5); s.position.copy(s.userData.d).multiplyScalar(k * 1.4); s.position.y += a * 0.12; s.scale.setScalar(0.15 + a * 0.35); s.material.opacity = 0.55 * Math.exp(-a * 1.1); });
    g.position.z += 0;   // recoil is applied by the shot
  };
  g.fire(-1); return g;
}

export function bullet() {
  const pts = [[0, 0.016], [0.0028, 0.0135], [0.0042, 0.009], [0.0046, 0.004], [0.0046, -0.008], [0.0043, -0.0125], [0, -0.0125]].map(([r, y]) => new THREE.Vector2(r, y));
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), new THREE.MeshStandardMaterial({ color: 0xc8743c, roughness: 0.3, metalness: 0.85, emissive: 0x6a2a08 }));
  m.rotation.x = Math.PI / 2;   // nose toward +z
  const g = new THREE.Group(); g.add(m); m.castShadow = true;
  const trail = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.0005, 1, 10, 1, true), new THREE.MeshBasicMaterial({ color: 0xffd8a0, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
  trail.rotation.x = Math.PI / 2; g.add(trail); g.trail = trail;
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,230,180,1)', 'rgba(255,140,60,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); g.add(glow); g.glow = glow; glow.scale.setScalar(0.0001);
  g.setTrail = (len, wd = 1) => { trail.scale.x = trail.scale.z = wd; trail.scale.y = Math.max(0.001, len); trail.position.z = -len / 2 - 0.012; };
  g.setTrail(0.3); return g;
}

// Mach cone: apex at the group origin, opening backwards (-z). len = slant length along the axis
const CONE_VS = `varying vec3 vN, vV; varying float vA; void main(){ vec4 wp = modelMatrix*vec4(position,1.); vN = normalize(mat3(modelMatrix)*normal); vV = normalize(cameraPosition-wp.xyz); vA = uv.y; gl_Position = projectionMatrix*viewMatrix*wp; }`;
const CONE_FS = `uniform float uT, uOp; uniform vec3 uC; varying vec3 vN, vV; varying float vA;
  void main(){ float rim = pow(1.0-abs(dot(vN,vV)), 2.2); float rings = 0.55+0.45*sin(vA*60.0 - uT*30.0); float fade = smoothstep(0.0,0.08,1.0-vA)*smoothstep(0.0,0.6,vA+0.15);
    float a = (0.12 + 0.88*rim) * rings * fade * uOp; gl_FragColor = vec4(uC*a, a); }`;
export function machCone(color = 0xbfe4ff) {
  const geo = new THREE.CylinderGeometry(0.0001, 1, 1, 64, 24, true); geo.translate(0, -0.5, 0); geo.rotateX(Math.PI / 2);  // apex at 0, opens to -z
  const mat = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uOp: { value: 1 }, uC: { value: new THREE.Color(color) } }, vertexShader: CONE_VS, fragmentShader: CONE_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false;
  const g = new THREE.Group(); g.add(m);
  g.set = (len, t, op = 1) => { const R = len * Math.tan(MU); m.scale.set(R, R, len); mat.uniforms.uT.value = t; mat.uniforms.uOp.value = op; };
  g.set(1, 0); return g;
}
// expanding sound shell (muzzle blast) - rim-lit sphere
const SH_FS = `uniform float uT, uOp; uniform vec3 uC; varying vec3 vN, vV; varying float vA;
  void main(){ float rim = pow(1.0-abs(dot(vN,vV)), 1.6); float a = (0.02 + 1.3*pow(rim,2.0)) * uOp; gl_FragColor = vec4(uC*a, a); }`;
export function soundShell(color = 0xffd9a0) {
  const mat = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 }, uOp: { value: 1 }, uC: { value: new THREE.Color(color) } }, vertexShader: CONE_VS, fragmentShader: SH_FS, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  const outer = new THREE.Mesh(new THREE.SphereGeometry(1, 72, 40), mat); outer.frustumCulled = false;
  const g = new THREE.Group(); g.add(outer);
  const ringM = new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, side: THREE.DoubleSide });
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.97, 1, 128), ringM); ring.rotation.x = -Math.PI / 2; ring.renderOrder = 6; ring.frustumCulled = false; g.add(ring);
  g.groundY = 0;   // world ground height under the centre (set by the shot)
  g.set = (r, op = 1) => { outer.visible = r > 0.001; outer.scale.setScalar(Math.max(r, 0.001)); mat.uniforms.uOp.value = op;
    const dy = g.position.y - g.groundY + 0.3, rr = r > dy ? Math.sqrt(r * r - dy * dy) : 0; ring.visible = rr > 0.05 && op > 0; ring.position.y = -dy + 0.3; ring.scale.setScalar(Math.max(rr, 0.01)); ringM.opacity = 0.9 * op;
    ring.geometry.dispose(); ring.geometry = new THREE.RingGeometry(Math.max(0, 1 - 0.6 / Math.max(rr, 0.6)), 1, 128); };
  g.set(0); return g;
}
// crack ring flash at a point (the moment the cone passes)
export function crackRing() {
  const m = new THREE.Mesh(new THREE.RingGeometry(0.8, 1, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  const g = new THREE.Group(); g.add(m);
  g.set = (k, cam) => { m.visible = k > 0 && k < 1; if (!m.visible) return; m.scale.setScalar(0.1 + k * 1.6); m.material.opacity = (1 - k) * 0.9; if (cam) g.quaternion.copy(cam.quaternion); };
  g.set(0); return g;
}

// water + boat + V wake (the "like a boat" comparison)
export function boatScene(scene) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x1f2c55); u.mid.value.set(0x7c5a7e); u.horizon.value.set(0xffa860); u.floorC.value.set(0x1a2a3a);
  scene.fog = new THREE.FogExp2(0xc99070, 0.012);
  const key = scene.userData.key; key.color.set(0xffb070); key.intensity = 2.4; key.position.set(-14, 7, -40);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(300, 300, 1, 1), new THREE.MeshStandardMaterial({ color: 0x1d3446, roughness: 0.35, metalness: 0.2, envMapIntensity: 0.4, normalMap: noiseTex(81, '#8080ff', 0.25, 14000, 512, [30, 30], false, [1, 3]), normalScale: new THREE.Vector2(0.4, 0.4) }));
  water.rotation.x = -Math.PI / 2; scene.add(water);
  const boat = new THREE.Group(); const hullM = new THREE.MeshStandardMaterial({ color: 0x55604a, roughness: 0.6 });
  const hull = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.6, 4, 16, 1), new THREE.MeshStandardMaterial({ color: 0xd8d2c0, roughness: 0.5 })); hull.rotation.x = Math.PI / 2; hull.scale.set(1, 1, 0.45); hull.position.y = 0.1; boat.add(hull);
  const cab = new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.5, 1.0, 3, 0.08), new THREE.MeshStandardMaterial({ color: 0x6b7558, roughness: 0.7 })); cab.position.set(0, 0.5, -0.4); boat.add(cab);
  scene.add(boat);
  const wakeM = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false });
  const wakes = [-1, 1].map(s => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 1, 1), wakeM); m.rotation.x = -Math.PI / 2; scene.add(m); return [m, s]; });
  const foam = [...Array(60)].map((_, i) => { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,255,255,0.9)', 'rgba(255,255,255,0)'), transparent: true, depthWrite: false })); scene.add(sp); return sp; });
  const ang = 19.5 * Math.PI / 180;   // Kelvin wake half-angle
  return { boat, update(t, z) { boat.position.set(0, 0, z); boat.rotation.z = Math.sin(t * 2) * 0.02;
    wakes.forEach(([m, s]) => { const L = 26; m.scale.set(0.12, L, 1); m.position.set(s * Math.sin(ang) * L / 2, 0.02, z - 1.6 - Math.cos(ang) * L / 2); m.rotation.z = -s * ang; });
    foam.forEach((f, i) => { const d = (i % 30) / 30 * 26, s = i < 30 ? -1 : 1; f.position.set(s * Math.sin(ang) * d + Math.sin(i * 7 + t * 3) * 0.1, 0.05, z - 1.6 - Math.cos(ang) * d); f.scale.setScalar(0.4 + d * 0.06); f.material.opacity = 0.7 * Math.exp(-d / 18); }); } };
}

// flat 3D arrow for the map view (lies on y = 0 plane, from a to b)
export function arrow(color, width = 0.6) {
  const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color, transparent: true, depthTest: false });
  const shaft = new THREE.Mesh(new THREE.BoxGeometry(1, 0.05, 1), m); g.add(shaft);
  const hg = new THREE.ConeGeometry(1, 1, 3); hg.rotateX(Math.PI / 2); hg.scale(1, 0.05, 1); const head = new THREE.Mesh(hg, m); g.add(head);
  shaft.renderOrder = head.renderOrder = 8;
  g.set = (a, b, k = 1) => { const d = b.clone().sub(a); const L = d.length() * k; g.position.copy(a); g.rotation.set(0, Math.atan2(d.x, d.z), 0);
    const hl = width * 2.2; shaft.scale.set(width, 1, Math.max(0.001, L - hl)); shaft.position.set(0, 0, (L - hl) / 2); head.scale.set(width * 1.6, 1, hl); head.position.set(0, 0, L - hl / 2);
    g.visible = k > 0.01; m.opacity = Math.min(1, k * 3); };
  return g;
}
