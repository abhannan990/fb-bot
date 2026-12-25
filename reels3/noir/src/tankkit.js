// Tiger long video kit: load Sketchfab GLBs, normalise to real metres, X-ray look, simple worlds.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const loader = new GLTFLoader();
// old Sketchfab exports use spec-gloss materials (dropped by three): map their diffuse texture/colour to the standard material
loader.register(parser => ({ name: 'KHR_materials_pbrSpecularGlossiness',
  extendMaterialParams(mi, params) { const ext = (parser.json.materials[mi].extensions || {}).KHR_materials_pbrSpecularGlossiness; if (!ext) return null;
    const P = []; if (ext.diffuseFactor) { params.color = new THREE.Color().fromArray(ext.diffuseFactor); params.opacity = ext.diffuseFactor[3]; }
    if (ext.diffuseTexture) P.push(parser.assignTexture(params, 'map', ext.diffuseTexture, THREE.SRGBColorSpace));
    params.roughness = 1 - (ext.glossinessFactor ?? 0.5) * 0.6; params.metalness = 0.15; return Promise.all(P); } }));
const cache = {};
// real hull lengths (m) without the gun overhang, used to scale each model
// [file, length m, rotY so the gun points +x, meshes to drop]
export const MODELS = {
  pfaust: ['panzerfaust', 1.0, 0],
  tiger: ['tiger1_miron', 8.45, Math.PI / 2], tigerlp: ['tiger1_lowpoly', 8.45], tigerp: ['tiger_p', 9.34], kv1: ['kv1', 6.75, Math.PI],
  t34: ['t34_76', 6.68, Math.PI / 2], cromwell: ['cromwell', 6.35], cromb: ['cromwell_b', 6.35], churchill: ['churchill_lp', 7.44, Math.PI, ['Object_18', 'Object_19', 'Object_21', 'Object_23']], sherman: ['m4a3_sherman_tosh', 5.84], sherman2: ['m4_sherman', 5.84, Math.PI / 2], pz4: ['panzer4', 7.02, Math.PI / 2, ['fender_low_hull_001_0']],
  pershing: ['pershing_jt', 8.65, Math.PI / 2], panther: ['panther_g', 8.66, Math.PI / 2],
  bike: ['bicycle', 1.75], hellcat: ['m18_hellcat', 6.65, -Math.PI / 2], shell: ['shell88', 0.87], crew: ['tank_crew', 1.75],
};
export async function preload(names) {
  await Promise.all(names.map(async n => {
    const [file] = MODELS[n];
    const g = await loader.loadAsync(`./assets/${file}.glb`);
    g.scene.updateMatrixWorld(true);
    cache[n] = g.scene;
  }));
}
// fit: longest horizontal side -> real length, sit on y=0, centred in x/z. rotY turns the model to face +x.
export function model(n, { rotY, len } = {}) {
  const src = cache[n]; const o = src.clone(true); rotY = rotY ?? MODELS[n][2] ?? 0;
  const drop = []; o.traverse(m => { if (m.isMesh && (MODELS[n][3] || []).includes(m.name)) drop.push(m); }); drop.forEach(m => m.removeFromParent());
  const wrap = new THREE.Group(); const inner = new THREE.Group(); inner.add(o); wrap.add(inner);
  inner.rotation.y = rotY; wrap.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(inner); const s = b.getSize(new THREE.Vector3());
  const k = (len || MODELS[n][1]) / (n === 'crew' ? s.y : Math.max(s.x, s.z));
  inner.scale.setScalar(k); wrap.updateMatrixWorld(true);
  const b2 = new THREE.Box3().setFromObject(inner); let big = null, bv = 0;
  inner.traverse(m => { if (m.isMesh) { const bb = new THREE.Box3().setFromObject(m), q = bb.getSize(new THREE.Vector3()), v = q.x * q.y * q.z; if (v > bv) { bv = v; big = bb; } } });
  const c = (n === 'crew' || n === 'shell' ? b2 : big).getCenter(new THREE.Vector3());
  inner.position.set(-c.x, -b2.min.y, -c.z);
  o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material) { m.material = m.material.clone(); } } });
  wrap.userData.size = b2.getSize(new THREE.Vector3());
  return wrap;
}
export function info(n) { const o = model(n); const b = new THREE.Box3().setFromObject(o); return { n, size: b.getSize(new THREE.Vector3()).toArray().map(v => +v.toFixed(2)) }; }
export function meshes(n) { const o = model(n); o.updateMatrixWorld(true); const out = [];
  o.traverse(m => { if (m.isMesh) { const b = new THREE.Box3().setFromObject(m); const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()); out.push([m.name, ...c.toArray().map(v => +v.toFixed(2)), ...s.toArray().map(v => +v.toFixed(2))]); } });
  return out; }

// ---------- looks ----------
const XR_V = `#include <clipping_planes_pars_vertex>
varying vec3 vN; varying vec3 vV; void main(){ vec4 w = modelMatrix * vec4(position,1.); vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); vec4 mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition;
#include <clipping_planes_vertex>
}`;
const XR_F = `#include <clipping_planes_pars_fragment>
uniform vec3 col; uniform float op, core; varying vec3 vN; varying vec3 vV; void main(){
#include <clipping_planes_fragment>
 float f = 1.0 - abs(dot(normalize(vN), normalize(vV))); float a = op * (core + pow(f, 2.2)); gl_FragColor = vec4(col * (0.6 + f), a); }`;
export function xrayMat(color = 0x5ab8ff, op = 0.55, core = 0.08) {
  return new THREE.ShaderMaterial({ uniforms: { col: { value: new THREE.Color(color) }, op: { value: op }, core: { value: core } }, vertexShader: XR_V, fragmentShader: XR_F,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, toneMapped: false });
}
export function xray(obj, color, op, core) { const m = xrayMat(color, op, core); obj.traverse(o => { if (o.isMesh) { o.material = m; o.castShadow = false; o.receiveShadow = false; } }); return m; }
// solid glowing part (engine, crew, plates)
export function glow(color, k = 1.6) { const c = new THREE.Color(color).multiplyScalar(k); return new THREE.MeshBasicMaterial({ color: c, toneMapped: false }); }
export function toonGlow(color, op = 0.85) { return new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 1.4, roughness: 0.5, transparent: op < 1, opacity: op, toneMapped: false }); }

// Tiger turret as its own pivot (turret ring centre), so it can traverse
export function splitTurret(o, name = 'turret') {
  let tm = null; o.traverse(m => { if (m.isMesh && m.name.toLowerCase().includes(name)) tm = m; }); if (!tm) return null;
  o.updateMatrixWorld(true); const pos = tm.geometry.attributes.position, v = new THREE.Vector3(); let zmin = 1e9; const pts = [];
  for (let i = 0; i < pos.count; i += 3) { v.fromBufferAttribute(pos, i).applyMatrix4(tm.matrixWorld); pts.push(v.clone()); }
  const xs = pts.map(p => p.x), minx = Math.min(...xs); const body = pts.filter(p => p.x < minx + 2.9);
  const cx = body.reduce((a, p) => a + p.x, 0) / body.length, cz = body.reduce((a, p) => a + p.z, 0) / body.length, ymin = Math.min(...body.map(p => p.y));
  const pivot = new THREE.Group(); pivot.position.set(cx, ymin, cz); o.add(pivot); o.updateMatrixWorld(true); pivot.attach(tm);
  pivot.userData.gunTip = new THREE.Vector3(Math.max(...xs), 0, 0); return pivot;
}

// ---------- worlds ----------
export function noiseTex(c1, c2, { seed = 3, size = 512, blobs = 1400, rep = 8, streak = 0 } = {}) {
  const cv = document.createElement('canvas'); cv.width = cv.height = size; const g = cv.getContext('2d');
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.fillStyle = c1; g.fillRect(0, 0, size, size);
  for (let i = 0; i < blobs; i++) { const x = r() * size, y = r() * size, rad = 2 + r() * r() * 40; g.globalAlpha = 0.05 + r() * 0.12; g.fillStyle = r() < 0.5 ? c2 : c1;
    g.beginPath(); if (streak) g.ellipse(x, y, rad * 3, rad * 0.5, 0, 0, 7); else g.arc(x, y, rad, 0, 7); g.fill(); }
  g.globalAlpha = 1; const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function ground(scene, c1, c2, opts = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 1, 1), new THREE.MeshStandardMaterial({ map: noiseTex(c1, c2, opts), roughness: opts.rough ?? 0.95, metalness: 0 }));
  m.rotation.x = -Math.PI / 2; m.position.y = -0.005; m.receiveShadow = true; scene.add(m); return m;
}
export function setSky(scene, top, mid, horizon, floorC) { const u = scene.userData.sky.material.uniforms; u.top.value.set(top); u.mid.value.set(mid); u.horizon.value.set(horizon); u.floorC.value.set(floorC ?? horizon); }
// soft smoke puffs (camera-facing sprites)
let smokeT = null;
function smokeTex() { if (smokeT) return smokeT; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d');
  for (let i = 0; i < 14; i++) { const x = 40 + Math.random() * 48, y = 40 + Math.random() * 48, r = 20 + Math.random() * 30; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
  smokeT = new THREE.CanvasTexture(cv); return smokeT; }
export function smoke(scene, centre, { n = 30, r = 4, h = 3, size = 5, color = 0x3a3a40, op = 0.6, seed = 2 } = {}) {
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const grp = new THREE.Group();
  for (let i = 0; i < n; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: smokeTex(), color, transparent: true, opacity: op * (0.5 + rn() * 0.5), depthWrite: false, rotation: rn() * 6 }));
    sp.position.set(centre[0] + (rn() - 0.5) * r * 2, centre[1] + rn() * h, centre[2] + (rn() - 0.5) * r * 2); sp.scale.setScalar(size * (0.6 + rn() * 0.8)); sp.userData.base = sp.position.clone(); sp.userData.k = rn(); grp.add(sp); }
  scene.add(grp); return grp;
}
export function flare(scene, pos, color = 0xffc070, size = 3, light = 30) {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  sp.position.set(...pos); sp.scale.setScalar(size); scene.add(sp);
  if (light) { const L = new THREE.PointLight(color, light, 30, 1.6); L.position.set(...pos); scene.add(L); sp.userData.light = L; }
  return sp;
}
let gT = null; export function glowTex() { if (gT) return gT; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.15, 'rgba(255,255,255,.8)'); gr.addColorStop(0.4, 'rgba(255,255,255,.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); gT = new THREE.CanvasTexture(cv); return gT; }
// spark burst (ricochet): additive line streaks out of a point along a normal
export function sparks(scene, pos, dir = [-1, 0.3, 0], { n = 60, len = 1.6, seed = 4, color = 0xffd080 } = {}) {
  if (pos.isVector3) pos = pos.toArray();
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const P = [];
  const d = new THREE.Vector3(...dir).normalize();
  for (let i = 0; i < n; i++) { const v = new THREE.Vector3(rn() - 0.5, rn() - 0.3, rn() - 0.5).multiplyScalar(1.6).add(d).normalize(); const a = rn() * len * 0.6, b = a + 0.1 + rn() * len * 0.4;
    P.push(pos[0] + v.x * a, pos[1] + v.y * a, pos[2] + v.z * a, pos[0] + v.x * b, pos[1] + v.y * b, pos[2] + v.z * b); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: new THREE.Color(color).multiplyScalar(3), transparent: true, blending: THREE.AdditiveBlending, toneMapped: false })); scene.add(l); return l;
}
export function snowfall(scene, centre, { n = 2500, r = 25, h = 12, size = 0.06, seed = 9 } = {}) {
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const P = [];
  for (let i = 0; i < n; i++) P.push(centre[0] + (rn() - 0.5) * r * 2, rn() * h, centre[2] + (rn() - 0.5) * r * 2);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size, map: glowTex(), transparent: true, depthWrite: false, opacity: 0.9 })); scene.add(p); return p;
}
// ---------- 2D overlay helpers ----------
export function proj(v, cam, W, H) { const p = (v.isVector3 ? v.clone() : new THREE.Vector3(...v)).project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; }
// label with a leader line: anchor (3D point, projected) -> text box at (tx, ty) css px
export function tags(list, cam, W, H) {
  let svg = '', html = '';
  for (const t0 of list) { const [ax, ay] = proj(t0.at, cam, W, H); const col = t0.c || '#ffcc33'; const t = { ...t0 };
    { const w = Math.max(String(t.big || '').length * 22, String(t.text || '').replace(/<[^>]*>/g, '').length * 8) + 34; if (t.x > ax) t.x = Math.min(t.x, W - 24 - w); else t.x = Math.max(t.x, 24 + w); t.y = Math.min(Math.max(t.y, 40), H - 60); }
    svg += `<line x1="${ax}" y1="${ay}" x2="${t.x}" y2="${t.y}" stroke="${col}" stroke-width="2.2"/><circle cx="${ax}" cy="${ay}" r="5" fill="${col}"/>`;
    const right = t.x > ax; html += `<div class="tg box" style="--c:${col};left:${right ? t.x : ''}px;${right ? '' : `right:${W - t.x}px;`}top:${t.y - 22}px">${t.big ? `<b>${t.big}</b>` : ''}${t.text || ''}</div>`; }
  return `<svg class="ld" viewBox="0 0 ${W} ${H}">${svg}</svg>${html}`;
}

// armour map: colours the real hull faces by where they point (front red, sides orange, roof green), mantlet crimson
export function armourMat({ mantletX = 1.0 } = {}) {
  return new THREE.ShaderMaterial({ uniforms: { mx: { value: mantletX } }, transparent: false, depthWrite: true, side: THREE.DoubleSide, toneMapped: false,
    vertexShader: `varying vec3 vN, vV, vW; void main(){ vec4 w = modelMatrix * vec4(position,1.); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform float mx; varying vec3 vN, vV, vW; void main(){ vec3 n = normalize(vN);
      vec3 c = vec3(0.10, 0.16, 0.24); float hit = 0.0;
      if (abs(n.x) > 0.55 && vW.x > 1.5 && vW.y > 0.95 && vW.y < 1.76) { c = vec3(1.0, 0.1, 0.06); hit = 1.0; }
      if (abs(n.z) > 0.8 && vW.y > 1.1 && vW.y < 1.8 && abs(vW.z) > 1.2) { c = vec3(1.0, 0.5, 0.0); hit = 1.0; }
      if (abs(n.y) > 0.8 && vW.y > 1.65 && vW.x < mx) { c = vec3(0.1, 0.85, 0.25); hit = 1.0; }
      if (vW.x > mx && vW.x < mx + 0.55 && vW.y > 1.85 && vW.y < 2.85 && abs(vW.z) < 0.75) { c = vec3(1.0, 0.0, 0.35); hit = 1.0; }
      float f = 1.0 - abs(dot(n, normalize(vV))); float sh = 0.45 + 0.55 * abs(dot(n, normalize(vec3(-0.3, 0.8, -0.5))));
      vec3 o = c * sh + (1.0 - hit) * f * vec3(0.2, 0.5, 0.9);
      gl_FragColor = vec4(pow(o, vec3(2.2)), 1.0); }` });
}

// ---------- timeline helpers ----------
export const clamp01 = x => Math.max(0, Math.min(1, x));
export const seg = (t, a, b) => clamp01((t - a) / (b - a));
export const ease = x => x * x * (3 - 2 * x);
export const easeOut = x => 1 - Math.pow(1 - x, 3);
export const lerp = (a, b, k) => a + (b - a) * k;
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
// camera shake: small noise offset that decays from t0
export function shake(cam, t, t0, amp = 0.15, dur = 0.8) { const k = t < t0 ? 0 : Math.exp(-(t - t0) * 6 / dur) * (t - t0 < dur ? 1 : 0); if (!k) return; cam.position.x += Math.sin(t * 91) * amp * k; cam.position.y += Math.sin(t * 77 + 1) * amp * k; cam.rotation.z += Math.sin(t * 63) * 0.02 * k; }
// muzzle flash rig at a point facing dir: call .set(k) each frame (0 = off)
export function muzzle(scene, pos, dir, size = 1) {
  const g = new THREE.Group(); scene.add(g); g.position.copy(pos);
  const mk = (c, sx, sy, rot) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: c, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, rotation: rot })); s.userData.s = [sx, sy]; g.add(s); return s; };
  const parts = [mk(0xffa040, 4.2, 1.3, 0), mk(0xfff2d0, 1.4, 0.8, 0), mk(0xff8a30, 0.7, 2.2, 0.5), mk(0xff8a30, 0.7, 2.2, -0.5)];
  const L = new THREE.PointLight(0xffa050, 0, 40, 1.5); g.add(L);
  return { g, set(k) { g.visible = k > 0.01; parts.forEach((p, i) => { p.scale.set(p.userData.s[0] * size * (0.6 + 0.4 * k), p.userData.s[1] * size * (0.6 + 0.4 * k), 1); p.material.opacity = k; p.position.copy(dir).multiplyScalar(i === 0 ? 0.9 * size : 0.3 * size); }); L.intensity = 60 * k * size; } };
}
// explosion: fireball + smoke column; .set(age) with age in s since the hit (<0 = off)
export function boom(scene, pos, size = 1, seed = 5) {
  const g = new THREE.Group(); g.position.copy(pos); scene.add(g); let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const fire = [], sm = [];
  for (let i = 0; i < 14; i++) { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: i % 3 ? 0xff7a20 : 0xffd080, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); p.userData.v = V3(rn() - 0.5, rn() * 0.9 + 0.2, rn() - 0.5); g.add(p); fire.push(p); }
  for (let i = 0; i < 22; i++) { const p = smokeSprite(0x2a2622); p.userData.v = V3((rn() - 0.5) * 0.5, 0.6 + rn() * 0.9, (rn() - 0.5) * 0.5); p.userData.r = rn(); g.add(p); sm.push(p); }
  const L = new THREE.PointLight(0xff8030, 0, 60, 1.4); L.position.y = 1.5; g.add(L);
  return { g, set(a) { g.visible = a >= 0; if (a < 0) return;
    fire.forEach(p => { const k = Math.exp(-a * 2.2); p.position.copy(p.userData.v).multiplyScalar(size * (0.5 + a * 2.5)); p.position.y += size; p.scale.setScalar(size * (2 + a * 3) * (0.4 + k)); p.material.opacity = Math.min(1, k * 1.4); });
    sm.forEach(p => { const age = Math.max(0, a - p.userData.r * 0.6); p.position.copy(p.userData.v).multiplyScalar(size * age * 1.6); p.position.y += size * 1.2; p.scale.setScalar(size * (1.2 + age * 1.3)); p.material.opacity = Math.min(0.75, age * 1.5) * (a < 0.05 ? 0 : 1); });
    L.intensity = 200 * size * Math.exp(-a * 1.5) * (0.85 + 0.15 * Math.sin(a * 40)); } };
}
export function smokeSprite(color = 0x3a3a40) { return new THREE.Sprite(new THREE.SpriteMaterial({ map: smokeTexP(), color, transparent: true, depthWrite: false })); }
let smP = null; function smokeTexP() { if (smP) return smP; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d'); let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 14; i++) { const x = 40 + r() * 48, y = 40 + r() * 48, rr = 20 + r() * 30; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(255,255,255,.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); }
  smP = new THREE.CanvasTexture(cv); return smP; }
// tracer streak along a line, .set(k) 0..1 position of the head
export function tracer(scene, a, b, color = 0xffd080, len = 6) {
  const g = new THREE.BufferGeometry().setFromPoints([a.clone(), a.clone()]); const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color: new THREE.Color(color).multiplyScalar(4), transparent: true, blending: THREE.AdditiveBlending, toneMapped: false })); scene.add(l);
  const d = b.clone().sub(a), D = d.length(); d.normalize();
  return { l, set(k) { l.visible = k > 0 && k < 1; const h = a.clone().addScaledVector(d, D * k), tl = a.clone().addScaledVector(d, Math.max(0, D * k - len)); const p = g.attributes.position; p.setXYZ(0, tl.x, tl.y, tl.z); p.setXYZ(1, h.x, h.y, h.z); p.needsUpdate = true; } };
}
// spark burst that animates: .set(age)
export function sparkBurst(scene, pos, dir, { n = 70, len = 1.8, seed = 4 } = {}) {
  const l = sparks(scene, pos, dir, { n, len, seed }); const f = flare(scene, pos, 0xffd890, 1, 8); const L = f.userData.light;
  return { l, f, set(a) { const on = a >= 0 && a < 0.7; l.visible = f.visible = on; if (!on) { L.intensity = 0; return; } const k = Math.exp(-a * 5); l.scale.setScalar(0.3 + a * 1.6); l.position.copy(pos).multiplyScalar(1 - (0.3 + a * 1.6)); l.material.opacity = k; f.scale.setScalar(0.8 * k + 0.05); L.intensity = 10 * k; } };
}
