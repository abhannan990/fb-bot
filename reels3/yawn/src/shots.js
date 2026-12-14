// "Why Is Yawning Contagious?" — realistic look: MakeHuman boy with real CMU mocap (13_04 seated, 56_07 yawn + stretch),
// Poly Haven room (photo HDRI + CC0 props), warm desk lamp, dust in the air, soft focus, x-ray brain + cooling blood, cold neck pack,
// HTML infographics (yawn grid, family hearts, age bar, 21/29 dogs) over the live 3D shot.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { lerp, easeInOut, easeOut, smooth, range, clamp, V, cam, place, shake } from './anim.js';
import { loadBVH, makeRig } from './mocap.js';
import { BEATS, CAPS, WORD } from './timing.js';

const QS = new URLSearchParams(location.search);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [[DURATION - 0.35, DURATION, DURATION + 1, DURATION + 2]];
export const LABELS = [];
const W = (w, lid, fb) => WORD[`${w}@${lid}`] ?? fb;          // absolute time of a spoken word
const gl = new GLTFLoader();
const [GLB, HDR, SIT, STAND] = await Promise.all([gl.loadAsync('./assets/kid_face.glb'), new RGBELoader().loadAsync('./assets/ph/hdri/fireplace_2k.hdr'),
  loadBVH('./assets/bvh/13_04.bvh'), loadBVH('./assets/bvh/56_07.bvh')]);
HDR.mapping = THREE.EquirectangularReflectionMapping;
const PH = {};
for (const n of ['wooden_crate_01', 'WoodenTable_01', 'WoodenChair_01', 'desk_lamp_arm_01', 'wooden_bookshelf_worn', 'binder_notebook', 'ceramic_vase_03', 'mantel_clock_01', 'stationery_supplies'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const prop = (scene, n, pos, ry = 0, s = 1) => { const o = PH[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); scene.add(o); return o; };
const size = o => new THREE.Box3().setFromObject(o).getSize(V());

// ---------------- the boy (MakeHuman, face units as ARKit shape keys) ----------------
const U = { jaw: { value: 0 } };
const HQ = !QS.has('lq'), BUZZ = HQ && !QS.has('cards');
// tiny skin pores + oily/dry roughness variation (procedural, tiled over the body UVs)
function poreMaps() { const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'), im = x.createImageData(N, N);
  const r = document.createElement('canvas'); r.width = r.height = N; const y = r.getContext('2d'), ir = y.createImageData(N, N);
  const h = new Float32Array(N * N); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 9000; k++) { const px = rnd() * N | 0, py = rnd() * N | 0, rad = 1 + rnd() * 1.6; for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { const d = Math.hypot(dx, dy); if (d < rad * 1.8) h[((py + dy + N) % N) * N + (px + dx + N) % N] -= Math.exp(-d * d / (rad * rad)) * 0.6; } }
  for (let i = 0; i < N * N; i++) h[i] += (rnd() - 0.5) * 0.15;
  for (let yy = 0; yy < N; yy++) for (let xx = 0; xx < N; xx++) { const i = yy * N + xx, dx = h[yy * N + (xx + 1) % N] - h[yy * N + (xx + N - 1) % N], dy = h[((yy + 1) % N) * N + xx] - h[((yy + N - 1) % N) * N + xx];
    const nx = -dx * 2, ny = -dy * 2, nz = 1, l = Math.hypot(nx, ny, nz); im.data[i * 4] = (nx / l * 0.5 + 0.5) * 255; im.data[i * 4 + 1] = (ny / l * 0.5 + 0.5) * 255; im.data[i * 4 + 2] = (nz / l * 0.5 + 0.5) * 255; im.data[i * 4 + 3] = 255;
    const g = 200 + h[i] * 60 + Math.sin(xx * 0.05) * Math.sin(yy * 0.043) * 25; ir.data[i * 4] = ir.data[i * 4 + 1] = ir.data[i * 4 + 2] = Math.max(0, Math.min(255, g)); ir.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); y.putImageData(ir, 0, 0);
  const t1 = new THREE.CanvasTexture(c), t2 = new THREE.CanvasTexture(r); for (const t of [t1, t2]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 24); t.anisotropy = 8; } return [t1, t2]; }
const [PORES, PORER] = poreMaps();   // lower teeth + tongue follow the jaw
function prepBoy() {
  const g = SkeletonUtils.clone(GLB.scene);
  let up = 'y';
  g.traverse(o => { if (!o.isMesh || !o.material) return; const m0 = o.material;
    if (/\.(body|ears|lips)$/.test(m0.name)) {
      const m = new THREE.MeshPhysicalMaterial({ name: m0.name, map: m0.map, normalMap: m0.normalMap, roughness: 0.52, metalness: 0, sheen: 0.7,
        sheenColor: new THREE.Color(1.0, 0.45, 0.35), sheenRoughness: 0.45, specularIntensity: 0.55, color: m0.color });
      if (m0.normalMap) m.normalScale = new THREE.Vector2(1.2, 1.2);
      if (HQ) { m.normalMap = PORES; m.normalScale = new THREE.Vector2(0.12, 0.12); m.roughnessMap = PORER; m.roughness = 0.62; m.sheen = 0.45; m.specularIntensity = 0.45; m.clearcoat = 0.06; m.clearcoatRoughness = 0.35; }
      o.material = m;
      if (/\.body$/.test(m0.name)) { o.geometry.computeBoundingBox(); const ex = o.geometry.boundingBox.getSize(V()); up = ex.y >= ex.z ? 'y' : 'z'; }
    } });
  g.traverse(o => { if (!o.isMesh) return; o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; const m = o.material; if (!m) return;
    m.side = THREE.FrontSide; if (m.transparent) { m.transparent = false; m.alphaTest = 0.5; m.depthWrite = true; }
    if (HQ && /short0/i.test(o.name + m.name)) {   // soft strand edges: alpha-to-coverage on the MSAA target (no hard cut-out hairline)
      m.alphaTest = 0.02; m.alphaToCoverage = true; m.side = THREE.DoubleSide;
      if (/short0/i.test(o.name)) { const h = new THREE.MeshPhysicalMaterial({ map: m.map, alphaTest: 0.02, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.55,
        sheen: 0.8, sheenColor: new THREE.Color(0.3, 0.22, 0.16), sheenRoughness: 0.4, specularIntensity: 0.4, color: new THREE.Color(0.52, 0.47, 0.44) }); h.name = m.name; o.material = h; } }
    if (/^Curves/.test(o.name)) o.visible = false;
    if (QS.get('hide') && new RegExp(QS.get('hide'), 'i').test(o.name)) o.visible = false;
    if (/casualsuit|short0|shoes|jeans|shirt|pants/i.test(o.name)) { m.polygonOffset = true; if (m.alphaTest) m.alphaTest = 0.05; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -8; }
    if (/teeth|tongue/i.test(o.name)) {   // lower half of the teeth (and the tongue) drop with the jaw, so an open yawn shows a real mouth
      o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, mid = (bb.min[up] + bb.max[up]) / 2 - (/tongue/i.test(o.name) ? 1 : 0), H = bb.max[up] - bb.min[up];
      const sgn = up === 'y' ? 1 : 1;
      m.onBeforeCompile = sd => { sd.uniforms.uJaw = U.jaw; sd.vertexShader = 'uniform float uJaw;\n' + sd.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
        if (position.${up} < ${mid.toFixed(5)}) { transformed.${up} -= ${sgn}.0 * uJaw * ${(QS.get('jd') ? +QS.get('jd') : 0.0).toFixed(4)}; }`); };
      m.customProgramCacheKey = () => 'jaw' + o.name; }
  });
  const B = {}; g.traverse(o => { if (o.isBone) B[o.name] = o; });
  g.updateMatrixWorld(true);
  // own eyes (spheres on the Head bone, they can look around)
  g.traverse(o => { if (o.isMesh && /high-poly/i.test(o.name)) {
    o.visible = false;
    const pa = o.geometry.attributes.position, sides = { l: [], r: [] };
    for (let i = 0; i < pa.count; i++) { const v = V().fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); (v.x > 0 ? sides.l : sides.r).push(v); }
    const H = B.Head;
    for (const k of ['l', 'r']) { const L = sides[k]; if (!L.length) continue;
      const bb = new THREE.Box3().setFromPoints(L), c = bb.getCenter(V()), r = (bb.max.y - bb.min.y) / 2;
      const eg = new THREE.Group(); H.add(eg); eg.position.copy(H.worldToLocal(c.clone()));
      const wh = new THREE.Mesh(new THREE.SphereGeometry(r * 0.9, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xf4f1ee, roughness: 0.15, clearcoat: 1 }));
      const iris = new THREE.Mesh(new THREE.SphereGeometry(r * 0.91, 32, 24, 0, Math.PI * 2, 0, 0.6), new THREE.MeshPhysicalMaterial({ color: 0x5a3a22, roughness: 0.2, clearcoat: 1 }));
      const pup = new THREE.Mesh(new THREE.SphereGeometry(r * 0.92, 32, 24, 0, Math.PI * 2, 0, 0.28), new THREE.MeshStandardMaterial({ color: 0x060606, roughness: 0.2 }));
      const fwd = H.worldToLocal(c.clone().add(V(0, 0, 1))).sub(eg.position).normalize();
      for (const m of [iris, pup]) m.quaternion.setFromUnitVectors(V(0, 1, 0), fwd);
      eg.add(wh, iris, pup); (H.userData.eyes = H.userData.eyes || []).push(eg);
    } } });
  const rig = makeRig(g, B);
  // eyebrows/eyelashes: copy each face shape from the nearest body vertex
  let body = null; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary && /\.body$/.test(o.material.name)) body = o; });
  const bp = body.geometry.attributes.position, bm = body.geometry.morphAttributes.position, keys = Object.keys(body.morphTargetDictionary);
  const cand = []; for (let i = 0; i < bp.count; i++) { for (const a of bm) if (Math.abs(a.getX(i)) + Math.abs(a.getY(i)) + Math.abs(a.getZ(i)) > 1e-5) { cand.push(i); break; } }
  g.traverse(o => { if (!o.isMesh || o.morphTargetDictionary || !/eyebrow|eyelash/i.test(o.name + o.material.name)) return;
    const gp = o.geometry.attributes.position, near = new Int32Array(gp.count);
    for (let v = 0; v < gp.count; v++) { let best = 1e9, bi = -1; const x = gp.getX(v), y = gp.getY(v), z = gp.getZ(v);
      for (const i of cand) { const d = (bp.getX(i) - x) ** 2 + (bp.getY(i) - y) ** 2 + (bp.getZ(i) - z) ** 2; if (d < best) { best = d; bi = i; } } near[v] = best < 0.0004 ? bi : -1; }
    o.geometry.morphAttributes.position = bm.map(a => { const arr = new Float32Array(gp.count * 3); for (let v = 0; v < gp.count; v++) if (near[v] >= 0) { arr[v * 3] = a.getX(near[v]); arr[v * 3 + 1] = a.getY(near[v]); arr[v * 3 + 2] = a.getZ(near[v]); } return new THREE.BufferAttribute(arr, 3); });
    o.geometry.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = { ...body.morphTargetDictionary }; o.morphTargetInfluences = new Array(keys.length).fill(0); });
  // soft hairline: skin right under the hair edge is shaded towards the hair colour (short hairs / scalp shadow) instead of a cut-out edge
  let hair = null; g.traverse(o => { if (o.isMesh && /short0/i.test(o.name)) hair = o; });
  if (HQ && hair) { const hp = hair.geometry.attributes.position, hb = new THREE.Box3().setFromBufferAttribute(hp).expandByScalar(0.03), hw = new Float32Array(bp.count), CS = 0.01, grid = new Map();
    for (let j = 0; j < hp.count; j++) { const k = `${Math.floor(hp.getX(j) / CS)},${Math.floor(hp.getY(j) / CS)},${Math.floor(hp.getZ(j) / CS)}`; (grid.get(k) || grid.set(k, []).get(k)).push(j); }
    if (QS.has('bald')) hair.visible = false;
    // where does the hair cover the head? map hair vertices to directions from the head centre (spherical grid), blur = soft hairline
    const hc0 = new THREE.Box3().setFromBufferAttribute(hp).getCenter(V()); hc0.y -= 0.02;
    const GN = +(QS.get('gn') || 40), cov = new Float32Array(GN * GN * GN), q = v => Math.min(GN - 1, Math.max(0, Math.floor((v * 0.5 + 0.5) * GN)));
    const cell = (x, y, z) => { const d = V(x - hc0.x, y - hc0.y, z - hc0.z).normalize(); return (q(d.x) * GN + q(d.y)) * GN + q(d.z); };
    { const ix = hair.geometry.index, T = ix ? ix.count / 3 : hp.count / 3, P0 = V(), P1 = V(), P2 = V(); let sd = 3; const rr = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let t3 = 0; t3 < T; t3++) { const i0 = ix ? ix.getX(t3 * 3) : t3 * 3, i1 = ix ? ix.getX(t3 * 3 + 1) : t3 * 3 + 1, i2 = ix ? ix.getX(t3 * 3 + 2) : t3 * 3 + 2;
        P0.fromBufferAttribute(hp, i0); P1.fromBufferAttribute(hp, i1); P2.fromBufferAttribute(hp, i2); const area = P1.clone().sub(P0).cross(P2.clone().sub(P0)).length() / 2;
        const n = Math.min(400, 1 + Math.ceil(area / 0.000009));
        for (let k = 0; k < n; k++) { let u = rr(), v = rr(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const p = P0.clone().addScaledVector(P1.clone().sub(P0), u).addScaledVector(P2.clone().sub(P0), v); cov[cell(p.x, p.y, p.z)] = 1; } } }
    for (let pass = 0; pass < 2; pass++) { const tmp = cov.slice(); for (let a = 0; a < GN; a++) for (let b2 = 0; b2 < GN; b2++) for (let c2 = 0; c2 < GN; c2++) { let s2 = 0, n = 0;
      for (let da = -1; da <= 1; da++) for (let db = -1; db <= 1; db++) for (let dc = -1; dc <= 1; dc++) { const A = a + da, B2 = b2 + db, C = c2 + dc; if (A < 0 || B2 < 0 || C < 0 || A >= GN || B2 >= GN || C >= GN) continue; const v = tmp[(A * GN + B2) * GN + C]; s2 += v; n++; }
      cov[(a * GN + b2) * GN + c2] = s2 / n; } }
    for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), y = bp.getY(i), z = bp.getZ(i); if (!hb.containsPoint(V(x, y, z))) continue;
      const c = cov[cell(x, y, z)]; hw[i] = QS.get('allhw') ? 1 : BUZZ ? smooth((c - +(QS.get('c0') || 0.12)) / 0.2) : 0.0; }
    if (QS.get('dbg')) { let n = 0, on = 0; for (let i = 0; i < bp.count; i++) if (hw[i] > 0) on++; const hb0 = new THREE.Box3().setFromBufferAttribute(hp), bb0 = new THREE.Box3().setFromBufferAttribute(bp); console.error('HAIR', hp.count, JSON.stringify(hb0), 'BODY', JSON.stringify(bb0), 'on', on, 'covsum', cov.reduce((a, b) => a + b, 0).toFixed(0), 'hc', JSON.stringify(hc0)); }
    body.geometry.setAttribute('hairw', new THREE.BufferAttribute(hw, 1));
    const bm0 = body.material, ob = bm0.onBeforeCompile;
    bm0.onBeforeCompile = sd => { sd.vertexShader = 'attribute float hairw; varying float vHairw;\n' + sd.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vHairw = hairw;');
      sd.fragmentShader = 'varying float vHairw;\n' + sd.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.055, 0.04, 0.03) * (0.8 + 0.4 * fract(sin(dot(floor(vMapUv * 900.0), vec2(12.9898, 78.233))) * 43758.5)), vHairw);'); };
    bm0.customProgramCacheKey = () => 'hairw'; }
  const morphs = []; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary) morphs.push(o); });
  const setFace = vals => { for (const m of morphs) { const d = m.morphTargetDictionary; for (const k in d) m.morphTargetInfluences[d[k]] = 0; for (const k in vals) if (k in d) m.morphTargetInfluences[d[k]] = vals[k]; } };
  const meshes = []; g.traverse(o => { if (o.isMesh) meshes.push(o); });
  const headRest = B.Head.getWorldQuaternion(new THREE.Quaternion()).invert();
  return { g, B, rig, setFace, meshes, eyes: () => B.Head.userData.eyes || [], headRest };
}

// ---------------- face acting ----------------
const JAWMAX = +(QS.get('jm') || 0.98);
const pulse = (t, a, d) => Math.max(0, 1 - Math.abs(t - a) / d);
// a yawn: slow inhale (jaw opens, eyes squeeze), short peak, quicker close. k in 0..1
function yawnK(t, a, open = 1.0, hold = 0.55, close = 0.6) {
  if (t < a) return 0; const u = t - a;
  if (u < open) return easeInOut(u / open) ** 1.2; if (u < open + hold) return 1; return Math.max(0, 1 - easeInOut((u - open - hold) / close));
}
function face(o) {   // o: {yawn, smile, surprise, worry, blinkAt:[], look:[x,y], shiver}
  const y = o.yawn || 0, s = o.smile || 0, w = o.worry || 0, su = o.surprise || 0;
  const blink = Math.max(0, ...(o.blinkAt || []).map(a => pulse(o.t, a, 0.09)));
  return {
    eyeBlinkLeft: Math.max(blink, 0.55 * y), eyeBlinkRight: Math.max(blink, 0.5 * y),
    eyeSquintLeft: 0.65 * y + 0.25 * s, eyeSquintRight: 0.6 * y + 0.25 * s,
    jawOpen: JAWMAX * y + 0.12 * su, mouthStretchLeft: +(QS.get('ms') ?? 0) * y, mouthFunnel: 0.18 * y + 0.12 * su, noseSneerLeft: 0.3 * y, noseSneerRight: 0.3 * y,
    browInnerUp: 0.55 * y + 0.2 * s + 0.6 * w + 0.7 * su, browOuterUpLeft: 0.25 * y + 0.6 * su, browOuterUpRight: 0.25 * y + 0.6 * su,
    mouthShrugUpper: 0.15 * y, mouthSmileLeft: 0.65 * s, mouthPressLeft: 0.4 * w, mouthFrownLeft: 0.25 * w, eyeWideLeft: 0.7 * su, eyeWideRight: 0.7 * su,
    browDownLeft: 0.2 * w, browDownRight: 0.2 * w,
  };
}

// ---------------- the room + effects (one world, every shot re-poses it) ----------------
let WORLD = null;
function world(makeStage) {
  if (WORLD) return WORLD;
  const scene = makeStage({ shadowSize: 3 });
  const P = prepBoy(); scene.add(P.g);
  const sky = new GroundedSkybox(HDR, 2.2, 14); sky.position.y = 2.2 - 0.002; sky.rotation.y = 2.6; scene.add(sky);
  scene.environment = HDR; scene.environmentIntensity = 0.22; scene.backgroundIntensity = 0.14;
  scene.userData.sky.visible = false;
  scene.traverse(o => { if (o.isLight) o.intensity = 0; });
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.ShadowMaterial({ color: 0, opacity: 0.55 })); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.001; fl.receiveShadow = true; scene.add(fl);
  // seat: natural seated hips height from the clip (feet on the floor), crate fitted under him
  P.g.position.set(0, 0, 0); P.rig.pose(SIT, 0, { from: 4.0, face: 0, smooth: 0 }); const hip = P.B.Hips.getWorldPosition(V());
  const ch = prop(scene, 'wooden_crate_01', [0, 0, 0], 0.15); ch.updateMatrixWorld(true);
  const cb = new THREE.Box3().setFromObject(ch), cc = cb.getCenter(V()), sc = (hip.y - 0.075) / cb.max.y;
  ch.scale.set(clamp(sc, 0.8, 1.1), sc, clamp(sc, 0.8, 1.1)); ch.position.set(hip.x - cc.x * ch.scale.x, 0, hip.z - 0.04 - cc.z * ch.scale.z);
  prop(scene, 'WoodenChair_01', [hip.x - 1.0, 0, hip.z - 0.9], 0.5).scale.setScalar(0.85);
  const tb = prop(scene, 'WoodenTable_01', [hip.x + 0.85, 0, hip.z - 0.05], Math.PI / 2); const top = size(tb).y;
  const lamp = prop(scene, 'desk_lamp_arm_01', [hip.x + 0.75, top, hip.z - 0.25], -2.3);
  const nb = prop(scene, 'binder_notebook', [hip.x + 0.95, top, hip.z + 0.15], 0.4);
  prop(scene, 'ceramic_vase_03', [hip.x + 1.05, top, hip.z - 0.3], 0);
  prop(scene, 'wooden_bookshelf_worn', [hip.x - 1.5, 0, hip.z - 1.9], 0.5);
  prop(scene, 'mantel_clock_01', [hip.x + 0.95, top, hip.z - 0.05], -0.6);
  prop(scene, 'stationery_supplies', [hip.x + 0.7, top, hip.z + 0.3], 1.2);
  // the page with the word on it (lies on the open notebook)
  const nbb = new THREE.Box3().setFromObject(nb), pc = nbb.getCenter(V());
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 680; const x = cv.getContext('2d');
  x.fillStyle = '#efe6d2'; x.fillRect(0, 0, 512, 680);
  x.strokeStyle = 'rgba(70,110,170,.35)'; x.lineWidth = 2; for (let yy = 90; yy < 680; yy += 34) { x.beginPath(); x.moveTo(0, yy); x.lineTo(512, yy); x.stroke(); }
  x.strokeStyle = 'rgba(200,60,60,.45)'; x.beginPath(); x.moveTo(60, 0); x.lineTo(60, 680); x.stroke();
  x.fillStyle = 'rgba(40,40,60,.55)'; for (let r = 0; r < 6; r++) for (let c = 0; c < 5; c++) { const w = 40 + ((r * 7 + c * 13) % 30); x.fillRect(75 + c * 85, 108 + r * 34, w, 7); }
  x.fillStyle = '#1b1f3a'; x.font = 'italic 700 150px Georgia, "DejaVu Serif", serif'; x.textAlign = 'center'; x.fillText('yawn', 270, 470);
  x.fillStyle = 'rgba(40,40,60,.55)'; for (let r = 0; r < 3; r++) for (let c = 0; c < 5; c++) { const w = 40 + ((r * 5 + c * 11) % 30); x.fillRect(75 + c * 85, 540 + r * 34, w, 7); }
  const ptex = new THREE.CanvasTexture(cv); ptex.colorSpace = THREE.SRGBColorSpace; ptex.anisotropy = 8;
  const page = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.226), new THREE.MeshStandardMaterial({ map: ptex, roughness: 0.85 }));
  page.rotation.x = -Math.PI / 2; page.rotation.z = 0.25; page.position.set(pc.x, nbb.max.y + 0.003, pc.z); page.receiveShadow = true; scene.add(page);
  // lamp light, fill, rim
  const lb = new THREE.Box3().setFromObject(lamp), head = V(lb.min.x + 0.05, lb.max.y - 0.06, (lb.min.z + lb.max.z) / 2);
  const spot = new THREE.SpotLight(0xffb36b, 10, 6, 0.75, 0.55, 1.6); spot.position.copy(head); spot.target.position.set(hip.x, hip.y + 0.35, hip.z + 0.1);
  spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -0.0005; spot.shadow.radius = 6; scene.add(spot, spot.target);
  const bulb = new THREE.PointLight(0xffa860, 1.2, 2.5, 2); bulb.position.copy(head); scene.add(bulb);
  const fill = new THREE.DirectionalLight(0x7f9cff, 0.35); fill.position.set(-3, 2.5, 2); scene.add(fill);
  const rim = new THREE.SpotLight(0xffc890, 3.0, 6, 0.5, 0.8, 1.5); rim.position.set(hip.x - 1.2, 2.0, hip.z - 1.6); rim.target.position.set(hip.x, hip.y + 0.4, hip.z); scene.add(rim, rim.target);
  const cold = new THREE.PointLight(0x5fb8ff, 0, 1.2, 2); scene.add(cold);   // glow of the cold pack
  const face = new THREE.SpotLight(0xffd6a8, 0, 3, 0.35, 0.9, 1.5); scene.add(face, face.target);   // soft key on the face for the frontal shots
  // dust motes (brighter in the lamp beam)
  const N = 500, pos = new Float32Array(N * 3), seed = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos[i * 3] = hip.x - 0.8 + Math.random() * 2.0; pos[i * 3 + 1] = 0.3 + Math.random() * 1.6; pos[i * 3 + 2] = hip.z - 0.8 + Math.random() * 1.9; seed[i] = Math.random() * 100; }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); dg.setAttribute('seed', new THREE.BufferAttribute(seed, 1));
  const dm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: { value: 0 }, uLamp: { value: head }, uOn: { value: 1 } },
    vertexShader: `attribute float seed; uniform float uT; uniform vec3 uLamp; uniform float uOn; varying float vA;
      void main(){ vec3 p = position + vec3(sin(uT*0.3+seed)*0.05, sin(uT*0.2+seed*1.7)*0.04 - mod(uT*0.01+seed,1.0)*0.02, cos(uT*0.25+seed)*0.05);
        vec4 mv = modelViewMatrix*vec4(p,1.0); gl_Position = projectionMatrix*mv;
        float d = distance(p, uLamp); vA = uOn * (0.05 + 0.95*exp(-d*d*3.0)) * (0.5+0.5*sin(seed*13.0+uT*2.0));
        gl_PointSize = (2.0 + mod(seed,1.0)*2.5) * (300.0 / -mv.z) * 0.022; }`,
    fragmentShader: `varying float vA; void main(){ float r = length(gl_PointCoord-0.5); if(r>0.5) discard; gl_FragColor = vec4(1.0,0.86,0.66, vA*smoothstep(0.5,0.0,r)*0.55); }` });
  const dust = new THREE.Points(dg, dm); dust.frustumCulled = false; scene.add(dust);

  // ---- x-ray: glass body with fresnel glow, a glowing brain, two neck arteries with flowing blood, air flowing into the mouth ----
  const xm = new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: 0x000000 });
  xm.onBeforeCompile = sd => { sd.fragmentShader = sd.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
    float fr = pow(1.0 - abs(dot(normalize(normal), normalize(vViewPosition))), 2.2);
    gl_FragColor = vec4(vec3(0.25,0.7,1.0) * (0.05 + 1.3*fr), 1.0);`); };
  const orig = new Map(); for (const m of P.meshes) orig.set(m, m.material);
  const brainG = new THREE.IcosahedronGeometry(1, 48), bpos = brainG.attributes.position;
  for (let i = 0; i < bpos.count; i++) { const v = V().fromBufferAttribute(bpos, i);
    const f = 0.035 * Math.sin(v.x * 17 + Math.sin(v.y * 7) * 2.2 + Math.sin(v.z * 5)) * Math.sin(v.y * 15 + v.z * 9) + 0.015 * Math.sin(v.z * 23 + v.x * 6);
    const groove = -0.08 * Math.exp(-(v.x * v.x) / 0.004) * clamp(v.y + 0.3, 0, 1);
    v.multiplyScalar(1 + f + groove); bpos.setXYZ(i, v.x, v.y, v.z); }
  brainG.computeVertexNormals();
  const brainM = new THREE.MeshStandardMaterial({ color: 0xff8a5c, emissive: 0xff4a1a, emissiveIntensity: 1.2, roughness: 0.4, transparent: true, opacity: 0.95 });
  const brain = new THREE.Mesh(brainG, brainM); brain.visible = false; scene.add(brain);
  const dotC = document.createElement('canvas'); dotC.width = dotC.height = 64; { const q = dotC.getContext('2d'), gr = q.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); q.fillStyle = gr; q.fillRect(0, 0, 64, 64); }
  const dotT = new THREE.CanvasTexture(dotC);
  const mkFlow = (n, col, sz) => { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    const pts = new THREE.Points(gg, new THREE.PointsMaterial({ map: dotT, alphaTest: 0.01, color: col, size: sz * 1.6, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true }));
    pts.frustumCulled = false; pts.visible = false; scene.add(pts); return pts; };
  const flowL = mkFlow(140, 0x4fc3ff, 0.007), flowR = mkFlow(140, 0x4fc3ff, 0.007), air = mkFlow(220, 0xcfefff, 0.005), heat = mkFlow(160, 0xff7a3a, 0.008);
  const lineM = new THREE.LineBasicMaterial({ color: 0x2a7fff, transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false });
  const artL = new THREE.Line(new THREE.BufferGeometry().setFromPoints(new Array(40).fill(V())), lineM), artR = new THREE.Line(new THREE.BufferGeometry().setFromPoints(new Array(40).fill(V())), lineM);
  artL.frustumCulled = artR.frustumCulled = false; artL.visible = artR.visible = false; scene.add(artL, artR);
  // cold gel pack on the side of the neck + frost + cold mist
  const pack = new THREE.Mesh(new RoundedBoxGeometry(0.058, 0.08, 0.024, 4, 0.01), new THREE.MeshPhysicalMaterial({ color: 0x46a8ff, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05,
    emissive: 0x0a3a80, emissiveIntensity: 0.2, transparent: true, opacity: 0.92 }));
  pack.visible = false; pack.castShadow = true; scene.add(pack);
  const frost = mkFlow(160, 0xeaf6ff, 0.0025), mist = mkFlow(120, 0xbfe4ff, 0.02); mist.material.opacity = 0.07;
  // yawn waves: rings that ripple out from his mouth ("it spreads")
  const rings = []; for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 8, 96), new THREE.MeshBasicMaterial({ color: 0xffc14d, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
    r.visible = false; scene.add(r); rings.push(r); }

  const sitOff = {};
  const W0 = {
    scene, P, hip, top, page, spot, bulb, fill, rim, cold, face, dm, sky,
    pose(mode, from, t, speed = 1) {
      P.g.position.set(0, 0, 0);
      if (mode === 'sit') {
        if (!sitOff[from]) { P.rig.pose(SIT, 0, { from, face: 0, seat: { ref: 4.0, y: hip.y } }); const h = P.B.Hips.getWorldPosition(V()); sitOff[from] = V(hip.x - h.x, 0, hip.z - h.z); }
        P.rig.pose(SIT, t, { from, speed, face: 0, seat: { ref: 4.0, y: hip.y } }); P.g.position.copy(sitOff[from]);
      } else { P.rig.pose(STAND, t, { from, speed, face: 0, inPlace: true }); P.g.position.set(hip.x - 0.05, 0, hip.z + 0.38); }
      P.g.updateMatrixWorld(true);
    },
    headTilt(k, side = 0) { P.B.Head.rotateX(-0.16 * k); P.B.Neck1.rotateX(-0.06 * k); P.B.Head.rotateZ(side); P.g.updateMatrixWorld(true); },
    hd() { const q = P.B.Head.getWorldQuaternion(new THREE.Quaternion()); return { c: P.B.Head.getWorldPosition(V()).add(V(0, 1, 0).applyQuaternion(q).multiplyScalar(0.08)), q, qr: q.clone().multiply(P.headRest) }; },
    xray(on) { for (const m of P.meshes) { m.material = on ? xm : orig.get(m); if (/teeth|tongue/i.test(m.name)) m.visible = !on; } for (const e of P.eyes()) e.visible = !on;
      for (const o of [brain, flowL, flowR, artL, artR]) o.visible = on; if (!on) { air.visible = heat.visible = false; } },
    arteries(t, amt) {   // blood flows up both sides of the neck into the brain
      const H = this.hd(), n0 = P.B.Neck.getWorldPosition(V()), n1 = P.B.Neck1.getWorldPosition(V()), f = V(0, 0, 1).applyQuaternion(H.qr), s = V(1, 0, 0).applyQuaternion(H.qr);
      for (const [k, line, pts] of [[1, artL, flowL], [-1, artR, flowR]]) {
        const c = new THREE.CatmullRomCurve3([n0.clone().addScaledVector(s, 0.03 * k).addScaledVector(f, 0.02).add(V(0, -0.06, 0)), n0.clone().addScaledVector(s, 0.026 * k).addScaledVector(f, 0.025),
          n1.clone().addScaledVector(s, 0.024 * k).addScaledVector(f, 0.02), H.c.clone().addScaledVector(s, 0.02 * k).add(V(0, -0.045, 0)), H.c.clone().addScaledVector(s, 0.012 * k).add(V(0, -0.005, 0))]);
        line.geometry.setFromPoints(c.getPoints(39));
        const a = pts.geometry.attributes.position;
        for (let i = 0; i < a.count; i++) { const u = (i / a.count + t * (0.35 + 0.9 * amt)) % 1, p = c.getPoint(u); const j = Math.sin(i * 12.9) * 0.004;
          a.setXYZ(i, p.x + j, p.y + Math.cos(i * 7.1) * 0.003, p.z + Math.sin(i * 3.3) * 0.004); }
        a.needsUpdate = true; pts.material.size = 0.006 + 0.004 * amt; }
    },
    air(t, amt) { air.visible = amt > 0.01; if (!air.visible) return; const H = this.hd(), f = V(0, 0, 1).applyQuaternion(H.qr), mouth = H.c.clone().addScaledVector(f, 0.085).add(V(0, -0.075, 0));
      const a = air.geometry.attributes.position;
      for (let i = 0; i < a.count; i++) { const u = (i / a.count * 3.7 + t * 0.8) % 1, r = 0.22 * (1 - u), ang = i * 2.399;
        const p = mouth.clone().addScaledVector(f, 0.3 * (1 - u)).add(V(Math.cos(ang) * r * 0.5, Math.sin(ang) * r * 0.4, 0)); a.setXYZ(i, p.x, p.y, p.z); }
      a.needsUpdate = true; air.material.opacity = 0.8 * amt; },
    heat(t, amt) { heat.visible = amt > 0.01; if (!heat.visible) return; const H = this.hd(); const a = heat.geometry.attributes.position;
      for (let i = 0; i < a.count; i++) { const u = (i / a.count * 5.3 + t * 0.35) % 1, ang = i * 2.399, r = 0.05 + 0.03 * Math.sin(i);
        a.setXYZ(i, H.c.x + Math.cos(ang) * r + Math.sin(t * 3 + i) * 0.01, H.c.y + 0.03 + u * 0.22, H.c.z + Math.sin(ang) * r); }
      a.needsUpdate = true; heat.material.opacity = 0.85 * amt; },
    brain(cool) { const H = this.hd(); brain.position.copy(H.c).add(V(0, 0.01, -0.005)); brain.quaternion.copy(H.qr); brain.scale.set(0.05, 0.043, 0.062);
      brainM.color.setRGB(lerp(1, 0.35, cool), lerp(0.55, 0.8, cool), lerp(0.36, 1, cool)); brainM.emissive.setRGB(lerp(1, 0.05, cool), lerp(0.28, 0.45, cool), lerp(0.08, 1, cool)); },
    pack(on, t) { pack.visible = frost.visible = mist.visible = on; cold.intensity = 0; if (!on) return;
      const n1 = P.B.Neck1.getWorldPosition(V()), H = this.hd(), s = V(1, 0, 0).applyQuaternion(H.qr), f = V(0, 0, 1).applyQuaternion(H.qr);
      pack.position.copy(n1).addScaledVector(s, -0.062).addScaledVector(f, 0.005).add(V(0, -0.035, 0)); pack.quaternion.copy(H.qr).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0.15)));
      cold.position.copy(pack.position).addScaledVector(s, -0.08);
      const a = frost.geometry.attributes.position;
      for (let i = 0; i < a.count; i++) { const v = V(Math.sin(i * 1.7) * 0.03, Math.cos(i * 2.3) * 0.042, Math.sin(i * 3.1) * 0.014).applyQuaternion(pack.quaternion).add(pack.position); a.setXYZ(i, v.x, v.y, v.z); }
      a.needsUpdate = true;
      const b = mist.geometry.attributes.position;
      for (let i = 0; i < b.count; i++) { const u = (i / b.count * 3.1 + t * 0.25) % 1, v = pack.position.clone().add(V(Math.sin(i * 4.1) * 0.05 - u * 0.06, -u * 0.25, Math.cos(i * 2.7) * 0.05)); b.setXYZ(i, v.x, v.y, v.z); }
      b.needsUpdate = true; },
    rings(t, amt) { const H = this.hd(), f = V(0, 0, 1), mouth = H.c.clone().addScaledVector(f, 0.09).add(V(0, -0.07, 0));
      rings.forEach((r, i) => { const u = ((t * 0.55 + i / rings.length) % 1); r.visible = amt > 0.01; r.position.copy(mouth).addScaledVector(f, u * 0.6);
        r.scale.setScalar(0.04 + u * 0.55); r.quaternion.identity(); r.material.opacity = amt * (1 - u) * 0.9; }); },
  };
  WORLD = W0; return W0;
}

// ---------------- HTML infographics ----------------
const person = (yawn, lit) => `<svg width="96" height="118" viewBox="0 0 96 118"><circle cx="48" cy="34" r="27" fill="${lit ? '#ffd84a' : '#5d6a80'}" stroke="#111" stroke-width="5"/>
  ${yawn ? `<ellipse cx="48" cy="44" rx="${7 + 3 * yawn}" ry="${3 + 10 * yawn}" fill="#3a1206"/><path d="M33 ${29 + 3 * yawn} q5 -4 10 0 M53 ${29 + 3 * yawn} q5 -4 10 0" stroke="#111" stroke-width="3.5" fill="none"/>`
    : `<circle cx="39" cy="30" r="3.5" fill="#111"/><circle cx="57" cy="30" r="3.5" fill="#111"/><path d="M40 45 q8 4 16 0" stroke="#111" stroke-width="3.5" fill="none"/>`}
  <path d="M10 116 q0 -44 38 -44 q38 0 38 44z" fill="${lit ? '#ffb02e' : '#3e4859'}" stroke="#111" stroke-width="5"/></svg>`;
const pop = (t, a, d = 0.18) => { const u = (t - a) / d; return u <= 0 ? 0 : u >= 1.6 ? 1 : u < 1 ? 1.18 * easeOut(u) : 1.18 - 0.18 * (u - 1) / 0.6; };
function gridGfx(t, dur) {   // 10 adults, 5 catch the yawn one after another
  const order = [1, 7, 3, 9, 5], cells = [];
  for (let i = 0; i < 10; i++) { const k = order.indexOf(i), a = 0.55 + k * 0.32, y = k >= 0 ? clamp((t - a) / 0.3) * (1 - clamp((t - a - 1.2) / 0.5) * 0.4) : 0, s = 0.25 + 0.75 * pop(t, 0.05 * i, 0.22);
    cells.push(`<div style="display:inline-block;margin:6px 8px;transform:scale(${(s * (1 + 0.12 * y)).toFixed(3)});opacity:${clamp(t / 0.15)}">${person(y, k >= 0 && t > a)}</div>`); }
  const big = pop(t, 2.1);
  return `<div class="pan chip" style="top:150px;width:600px;text-align:center;opacity:${clamp(t / 0.15) * clamp((dur - t) / 0.15)}">${cells.slice(0, 5).join('')}<br>${cells.slice(5).join('')}
    <div class="big" style="margin-top:6px;transform:scale(${big});opacity:${big > 0 ? 1 : 0}">1 IN 2</div></div>`;
}
function familyGfx(t, dur) {
  const fam = clamp((t - 0.35) / 0.9), str = clamp((t - 0.9) / 0.5) * 0.22, op = clamp(t / 0.15) * clamp((dur - t) / 0.15);
  const bar = (lab, v, col) => `<div style="display:flex;align-items:center;gap:14px;margin:12px 0"><div class="mid" style="width:240px;text-align:right;font-size:40px">${lab}</div>
    <div style="width:300px;height:44px;border:4px solid #111;border-radius:24px;background:rgba(255,255,255,.12);overflow:hidden"><div style="width:${(v * 100).toFixed(1)}%;height:100%;background:${col};box-shadow:0 0 20px ${col}"></div></div></div>`;
  return `<div class="pan chip" style="top:170px;width:600px;opacity:${op}"><div class="big" style="font-size:66px;text-align:center;color:#ff6b8b">❤ CLOSE = CATCH</div>
    ${bar('FAMILY', fam, '#ff5f86')}${bar('FRIENDS', clamp((t - 0.6) / 0.8) * 0.62, '#ffb02e')}${bar('STRANGERS', str, '#7d8aa3')}</div>`;
}
function ageGfx(t, dur) {
  const op = clamp(t / 0.15) * clamp((dur - t) / 0.15), sweep = clamp((t - 0.2) / 1.4);
  let ticks = ''; for (let a = 0; a <= 10; a++) { const x = 20 + a * 52, on = a >= 4 && sweep * 10 >= a, dim = a < 4;
    ticks += `<div style="position:absolute;left:${x}px;top:0;width:44px;height:${dim ? 40 : 40 + (on ? 50 : 0)}px;margin-top:${dim ? 50 : 50 - (on ? 50 : 0)}px;border-radius:10px;border:3px solid #111;background:${dim ? '#4a5263' : on ? '#ffd84a' : '#4a5263'};box-shadow:${on ? '0 0 18px #ffd84a' : 'none'}"></div>
      <div class="mid" style="position:absolute;left:${x - 4}px;top:100px;width:52px;text-align:center;font-size:32px">${a}</div>`; }
  return `<div class="pan chip" style="top:200px;width:600px;height:330px;opacity:${op}"><div class="mid" style="text-align:center;font-size:44px">AGE</div>
    <div style="position:relative;height:160px;margin-top:16px">${ticks}</div>
    <div style="display:flex;justify-content:space-between;margin-top:-6px"><div class="mid" style="font-size:34px;color:#9aa6bd">UNDER 4: RARELY</div><div class="mid" style="font-size:34px;color:#ffd84a;opacity:${clamp((t - 1.2) / 0.3)}">CATCH IT ✓</div></div></div>`;
}
const paw = lit => `<svg width="62" height="62" viewBox="0 0 62 62"><g fill="${lit ? '#ffd84a' : '#4a5263'}" stroke="#111" stroke-width="3.5"><ellipse cx="31" cy="40" rx="14" ry="12"/><circle cx="14" cy="25" r="6.5"/><circle cx="24" cy="13" r="6.5"/><circle cx="38" cy="13" r="6.5"/><circle cx="48" cy="25" r="6.5"/></g></svg>`;
function dogGfx(t, dur) {
  const op = clamp(t / 0.15) * clamp((dur - t) / 0.15), n = Math.min(21, Math.floor(clamp((t - 0.6) / 2.0) * 21 + 0.001));
  let cells = ''; for (let i = 0; i < 29; i++) cells += `<div style="display:inline-block;margin:3px;transform:scale(${(0.3 + 0.7 * pop(t, i * 0.02, 0.2)).toFixed(3)})${i < n ? ' rotate(-8deg)' : ''}">${paw(i < n)}</div>`;
  return `<div class="pan chip" style="top:170px;width:600px;text-align:center;opacity:${op}"><div class="mid" style="font-size:42px;margin-bottom:8px">🐕 DOGS WHO YAWNED</div>${cells}
    <div class="big" style="margin-top:10px">${n} / 29</div></div>`;
}
function commentGfx(t) {
  const s = pop(t, 0.9, 0.22);
  return `<div class="pan" style="top:200px;transform:translateX(-50%) scale(${s});opacity:${s > 0 ? 1 : 0}"><div class="chip" style="display:flex;align-items:center;gap:16px;border-color:#fff">
    <div style="width:62px;height:62px;border-radius:50%;background:#ffd84a;border:4px solid #111;display:grid;place-items:center;font-size:40px">🥱</div>
    <div class="mid" style="font-size:44px">DID YOU YAWN? 👇</div></div></div>`;
}
function label(t, a, text, top = 190, col = '#ffd84a', size = 74) { const s = pop(t, a, 0.16); if (s <= 0) return '';
  return `<div class="pan big" style="text-align:center;top:${top}px;font-size:${size}px;color:${col};transform:translateX(-50%) scale(${s.toFixed(3)}) rotate(-3deg)">${text}</div>`; }

// ---------------- shots ----------------
const D = i => BEATS[i][1] - BEATS[i][0];
const looks = (t, L) => { let lx = 0, ly = 0; for (const [a, y, x] of L) if (t >= a) { const k = Math.min(1, (t - a) / 0.06); ly += (y - ly) * k; lx += (x - lx) * k; } return [lx, ly]; };
// each shot: {pose:[mode, from, speed], cam(t, w, H), act(t, T, w) -> {face, tilt, look, gfx, ...}}
const SPEC = [
  { // 0 hook: he is already mid-yawn, camera creeps in
    pose: ['sit', 3.7, 0.5],
    act: t => ({ y: Math.max(yawnK(t, -0.35, 1.1, 0.6, 0.65)), blinkAt: [2.05], look: [[0, 0.05, 0.05]] }),
    cam: (t, w, H) => ({ p: [H.c.x + 0.07, H.c.y - 0.045, H.c.z + lerp(0.62, 0.5, easeInOut(t / D(0)))], l: [H.c.x, H.c.y - 0.035, H.c.z], fov: 30, f: 1 }),
  },
  { // 1 wide: he stands and stretches, yawn waves ripple out of the room
    pose: ['stand', 3.3, 0.85],
    act: t => ({ y: yawnK(t, 0.15, 0.9, 0.7, 0.6), rings: clamp((t - 0.6) / 0.3) * clamp((D(1) - t) / 0.4), blinkAt: [2.1] }),
    cam: (t, w) => { const k = easeInOut(t / D(1)); return { p: [w.hip.x + lerp(1.2, 0.85, k), lerp(1.0, 1.2, k), w.hip.z + lerp(2.6, 2.25, k)], l: [w.hip.x, 1.05, w.hip.z + 0.38], fov: 36, f: 1 }; },
  },
  { // 2 grid of 10 adults; behind it he catches a yawn
    pose: ['stand', 0.4, 0.6],
    act: t => ({ y: yawnK(t, 1.2, 0.8, 0.5, 0.55) * 0.8, gfx: gridGfx(t, D(2)), blinkAt: [0.5, 2.6], look: [[0, -0.1, 0], [1.0, 0.12, 0.03]] }),
    cam: (t, w, H) => ({ p: [H.c.x - 0.3 + 0.06 * t, H.c.y - 0.05, H.c.z + 1.05], l: [H.c.x, H.c.y + 0.13, H.c.z], fov: 32, f: 1, ap: 0.02 }),
    dark: 0.55,
  },
  { // 3 macro on the page "yawn" -> cut to his face reading it, the yawn starts
    pose: ['sit', 5.0, 0.5], cuts: [1.15],
    act: t => ({ y: t > 1.15 ? yawnK(t, 1.55, 0.85, 0.5, 0.6) : 0, blinkAt: [1.3], look: [[0, 0.3, 0.2], [1.9, 0.15, 0.05]], tilt: t > 1.15 ? 0.06 : 0, turn: t > 1.15 ? 0.45 : 0 }),
    cam: (t, w, H) => { if (t < 1.15) { const p = w.page.position, k = easeInOut(t / 1.15); return { p: [p.x - 0.05 + 0.04 * k, p.y + lerp(0.3, 0.2, k), p.z + lerp(0.18, 0.12, k)], l: [p.x, p.y, p.z], fov: 34, fp: p, ap: 0.03 }; }
      const k = easeInOut((t - 1.15) / (D(3) - 1.15)); return { p: [H.c.x + lerp(0.22, 0.16, k), H.c.y - 0.1, H.c.z + lerp(0.58, 0.48, k)], l: [H.c.x, H.c.y - 0.03, H.c.z], fov: 30, f: 1 }; },
  },
  { // 4 x-ray: the brain runs hot
    pose: ['sit', 6.2, 0.5], xray: 1,
    act: t => ({ heat: clamp((t - 0.2) / 0.4), cool: 0, gfx: label(t, 0.9, 'BRAIN COOLER?', 170, '#7fd8ff', 72), blinkAt: [] }),
    cam: (t, w, H) => { const a = lerp(0.9, 0.55, easeInOut(t / D(4))); return { p: [H.c.x + Math.sin(a) * 0.5, H.c.y + 0.0, H.c.z + Math.cos(a) * 0.5], l: [H.c.x, H.c.y - 0.06, H.c.z], fov: 32, f: 1 }; },
    dark: 0.2, bloom: 1.1,
  },
  { // 5 x-ray: the yawn pulls air in, cool blood races up the neck, brain turns blue
    pose: ['sit', 23.0, 0.5], xray: 1,
    act: t => { const y = yawnK(t, 0.1, 0.9, 0.9, 0.7); return { y, air: clamp((t - 0.15) / 0.3) * clamp((2.1 - t) / 0.4), flow: clamp((t - 0.6) / 0.6), cool: smooth(clamp((t - 0.9) / 1.4)), heat: 1 - clamp((t - 0.6) / 0.9),
      gfx: label(t, 1.5, 'COOL BLOOD ↑', 170, '#7fd8ff', 72) }; },
    cam: (t, w, H) => { const k = easeInOut(t / D(5)); return { p: [H.c.x + lerp(0.5, 0.42, k), H.c.y - lerp(0.12, 0.05, k), H.c.z + lerp(0.38, 0.3, k)], l: [H.c.x, H.c.y - lerp(0.12, 0.05, k), H.c.z], fov: 34, f: 1 }; },
    dark: 0.2, bloom: 1.1,
  },
  { // 6 cold pack on the neck: a yawn starts... and fizzles
    pose: ['sit', 24.3, 0.5], pack: 1,
    act: t => ({ y: yawnK(t, 0.9, 0.7, 0.1, 0.5) * 0.35, worry: clamp((t - 0.05) / 0.3) * 0.6 * (1 - clamp((t - 1.0) / 0.4)), shiver: t < 0.8 ? 1 - t / 0.8 : 0, blinkAt: [0.35, 2.4],
      gfx: label(t, 1.75, 'COLD NECK =<br>FEWER YAWNS', 170, '#9fe2ff', 62) }),
    cam: (t, w, H) => { const a = lerp(-0.75, -0.95, easeInOut(t / D(6))); return { p: [H.c.x + Math.sin(a) * 0.66, H.c.y - 0.07, H.c.z + Math.cos(a) * 0.66], l: [H.c.x, H.c.y - 0.1, H.c.z], fov: 32, f: 1 }; },
  },
  { // 7 empathy: warm smile, family bars
    pose: ['sit', 5.6, 0.4], cuts: [2.0],
    act: t => ({ smile: clamp((t - 0.3) / 0.6), gfx: t < 2.0 ? familyGfx(t, 2.0) : label(t, 2.05, '❤ FAMILY', 190, '#ff6b8b', 80), blinkAt: [1.1, 2.4], look: [[0, -0.15, 0.02]], tilt: -0.05 }),
    cam: (t, w, H) => { if (t >= 2.0) { const k = easeInOut((t - 2) / (D(7) - 2)); return { p: [H.c.x - 0.12, H.c.y - 0.05, H.c.z + lerp(0.62, 0.52, k)], l: [H.c.x, H.c.y - 0.04, H.c.z], fov: 30, f: 1 }; }
      const k = easeInOut(t / 2.0); return { p: [H.c.x - lerp(0.55, 0.42, k), H.c.y - 0.03, H.c.z + lerp(1.0, 0.88, k)], l: [H.c.x, H.c.y + 0.14, H.c.z], fov: 32, f: 1, ap: 0.02 }; },
    dark: 0.5,
  },
  { // 8 little kids: age bar, crane down on the room
    pose: ['stand', 0.9, 0.6],
    act: t => ({ gfx: ageGfx(t, D(8)), blinkAt: [0.8, 2.0], look: [[0, 0.1, 0]] }),
    cam: (t, w) => { const k = easeInOut(t / D(8)); return { p: [w.hip.x - 0.4, lerp(1.9, 1.45, k), w.hip.z + 2.4], l: [w.hip.x + 0.1, lerp(0.8, 0.95, k), w.hip.z], fov: 38, f: 1, ap: 0.012 }; },
    dark: 0.55,
  },
  { // 9 dogs 21/29: he grins at the number
    pose: ['sit', 3.9, 0.5], cuts: [3.0],
    act: t => ({ front: t >= 3.0 ? 1 : 0, smile: clamp((t - 2.9) / 0.4), surprise: clamp((t - 2.4) / 0.2) * (1 - clamp((t - 3.0) / 0.3)), gfx: t < 3.0 ? dogGfx(t, 3.0) : label(t, 3.05, '21 / 29 🐕', 190, '#ffd84a', 96), blinkAt: [0.4, 2.5, 3.6], look: [[0, 0.08, -0.04]] }),
    cam: (t, w, H) => { if (t >= 3.0) { const k = easeInOut((t - 3) / (D(9) - 3)); return { p: [H.c.x + 0.1, H.c.y - 0.04, H.c.z + lerp(0.6, 0.5, k)], l: [H.c.x, H.c.y - 0.03, H.c.z], fov: 30, f: 1 }; }
      const k = easeInOut(t / 3.0); return { p: [H.c.x + 0.25, H.c.y - 0.03, H.c.z + lerp(1.05, 0.92, k)], l: [H.c.x, H.c.y + 0.12, H.c.z], fov: 32, f: 1, ap: 0.02 }; },
    dark: 0.5,
  },
  { // 10 ending: straight to camera, catches one more yawn, then grins
    pose: ['stand', 0.2, 0.6],
    act: (t, T) => { const ya = W('yawn', 'l11', BEATS[10][0] + 0.9) - BEATS[10][0] - 0.3;
      return { y: yawnK(t, ya, 0.85, 0.45, 0.55), smile: clamp((t - ya - 1.75) / 0.4), look: [[0, 0, 0]], blinkAt: [0.3], gfx: commentGfx(t), front: 1 }; },
    cam: (t, w, H) => { const k = easeInOut(t / D(10)); return { p: [H.c.x + 0.02, H.c.y - 0.03, H.c.z + lerp(0.85, 0.62, k)], l: [H.c.x, H.c.y - 0.06, H.c.z], fov: 32, f: 1 }; },
  },
];

function shot(i) { return ({ makeStage }) => {
  const w = world(makeStage), S = SPEC[i], c = cam(S.fov || 32);
  return { scene: w.scene, camera: c, update(t, T) {
    const [mode, from, speed] = S.pose; w.pose(mode, from, t, speed);
    w.P.rig.guardHands(); w.P.rig.guardHands();
    const A = S.act(t, T) || {};
    const sh = A.shiver ? Math.sin(t * 55) * 0.05 * A.shiver : 0;
    w.headTilt((A.y || 0) + (A.tilt || 0), sh); if (A.turn) { w.P.B.Neck1.rotateY(A.turn * 0.5); w.P.B.Head.rotateY(A.turn * 0.5); w.P.g.updateMatrixWorld(true); }
    w.P.rig.guardHands();
    U.jaw.value = (A.y || 0);
    w.P.setFace(face({ ...A, yawn: A.y || 0, t }));
    const [lx, ly] = looks(t, A.look || [[0, 0, 0]]); for (const e of w.P.eyes()) e.rotation.set(lx, ly, 0);
    w.xray(!!S.xray);
    if (S.xray) { w.brain(A.cool || 0); w.arteries(t, A.flow || 0); w.air(t, A.air || 0); w.heat(t, A.heat || 0); }
    w.pack(!!S.pack, t); w.rings(t, A.rings || 0);
    w.dm.uniforms.uT.value = T;
    const dk = S.dark ?? 1; w.spot.intensity = 10 * (S.xray ? 0.25 : 1); w.bulb.intensity = 1.2; w.scene.environmentIntensity = S.xray ? 0.05 : 0.24; w.scene.backgroundIntensity = S.xray ? 0.05 : 0.14;
    const H = w.hd();
    // face fill for the frontal close-ups (brightest spot stays on his face)
    w.face.intensity = A.front || i === 0 ? 2.2 : [2, 7, 8, 9].includes(i) ? 1.6 : 0; w.face.position.copy(H.c).add(V(0.5, 0.25, 1.0)); w.face.target.position.copy(H.c);
    const k = S.cam(t, w, H); const hs = shake(T, 0.6, i);
    c.fov = k.fov || 32; place(c, [k.p[0] + hs[0], k.p[1] + hs[1], k.p[2] + hs[2]], k.l);
    const fp = k.fp || H.c;
    return { dof: { focus: c.position.distanceTo(fp), aperture: k.ap || 0.012, maxblur: k.ap ? 0.016 : 0.012 }, gfx: A.gfx || '', bloom: S.bloom ?? 0.45, exposure: dk < 1 && A.gfx ? 0.85 : 1.0 };
  } };
}; }
export const SHOTS = SPEC.map((s, i) => ({ start: BEATS[i][0], end: BEATS[i][1], build: shot(i), cuts: s.cuts || [] }));
