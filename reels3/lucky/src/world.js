// Real-world kit (21 Dec 2026): photo HDRI sky + matching sun, photo-scanned PBR terrain with real height,
// scanned rocks / dead trees / crates. All assets Poly Haven CC0 (reels3/ph, fetch with reels3/ph/fetch.sh).
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const PH = './assets/ph';
const hdr = {}, tex = {}, mdl = {};
const tl = new THREE.TextureLoader();

// equirect pixel -> world direction (three.js equirect convention, image row 0 = top)
function sunOf(t) {
  const { data, width: w, height: h } = t.image; let best = -1, bi = 0;
  for (let y = 0; y < h / 2; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4;
    const r = t.type === THREE.HalfFloatType ? THREE.DataUtils.fromHalfFloat(data[i]) + THREE.DataUtils.fromHalfFloat(data[i + 1]) + THREE.DataUtils.fromHalfFloat(data[i + 2]) : data[i] + data[i + 1] + data[i + 2];
    if (r > best) { best = r; bi = y * w + x; } }
  const u = (bi % w + 0.5) / w, v = 1 - (Math.floor(bi / w) + 0.5) / h;
  const phi = (u - 0.5) * 2 * Math.PI, lat = (v - 0.5) * Math.PI;
  return new THREE.Vector3(Math.cos(phi) * Math.cos(lat), Math.sin(lat), Math.sin(phi) * Math.cos(lat));
}

export async function loadWorld({ hdris = [], texs = [], models = [] } = {}) {
  const hl = new HDRLoader(), gl = new GLTFLoader();
  await Promise.all([
    ...hdris.map(async n => { const t = await hl.loadAsync(`${PH}/hdri/${n}.hdr`); t.mapping = THREE.EquirectangularReflectionMapping; t.userData.sun = sunOf(t); hdr[n] = t; }),
    ...texs.map(async n => { const [d, nr, a] = await Promise.all(['diff', 'nor', 'arm'].map(k => tl.loadAsync(`${PH}/tex/${n}/${k}.jpg`)));
      d.colorSpace = THREE.SRGBColorSpace; for (const x of [d, nr, a]) { x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = 8; } tex[n] = { d, nr, a }; }),
    ...models.map(async n => { const g = await gl.loadAsync(`${PH}/model/${n}/${n}_1k.gltf`); g.scene.updateMatrixWorld(true); mdl[n] = g.scene; }),
  ]);
}

// photo sky: background + reflections from the same HDRI, key light placed on the real sun.
// az = where the sun should sit (radians around y, 0 = +x, PI/2 = +z); returns the sun direction
export function realSky(scene, name, { az = null, bg = 1, env = 0.9, blur = 0, key = null, pmrem } = {}) {
  const t = hdr[name]; const sun = t.userData.sun.clone(); let rot = 0;
  if (az != null) { const a0 = Math.atan2(sun.z, sun.x); rot = a0 - az; }
  // three rotates the lookup by the Euler: world dir d samples texture at R^-1 d, so a texture feature at s shows at R s
  const R = new THREE.Euler(0, rot, 0); const sunW = sun.clone().applyEuler(R);
  scene.background = t; scene.backgroundIntensity = bg; scene.backgroundBlurriness = blur; scene.backgroundRotation = R.clone();
  scene.environment = pmrem ? pmrem.fromEquirectangular(t).texture : t; scene.environmentIntensity = env; scene.environmentRotation = R.clone();
  if (scene.userData.sky) scene.userData.sky.visible = false;
  if (key) { key.position.copy(sunW.clone().setY(Math.max(sunW.y, 0.12)).normalize().multiplyScalar(20)); key.target.position.set(0, 0, 0); }
  return sunW;
}

// value noise for the terrain shape
function vnoise(seed) { const p = []; let s = seed * 9301 + 49297; for (let i = 0; i < 512; i++) { s = (s * 16807) % 2147483647; p.push(s / 2147483647); }
  const h = (x, z) => p[((x * 73 + z * 151) % 512 + 512) % 512];
  const n = (x, z) => { const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
    return (h(xi, zi) * (1 - u) + h(xi + 1, zi) * u) * (1 - v) + (h(xi, zi + 1) * (1 - u) + h(xi + 1, zi + 1) * u) * v; };
  return (x, z, oct = 4) => { let a = 0, f = 1, w = 0.5; for (let i = 0; i < oct; i++) { a += w * n(x * f, z * f); f *= 2.03; w *= 0.5; } return a; }; }

// photo-scanned terrain: two scanned textures blended by a large-scale mask (no visible tiling), real dips,
// shell craters with raised lips, flat where the action is (flat = [[x, z, r], ...]).
export function terrain(scene, { a = 'rock_ground', b = 'burned_ground_01', size = 260, seg = 320, rep = 3.2, amp = 1.4, flat = [[0, 0, 9]], craters = 24, seed = 5, tint = 0xffffff, tintB = 0xffffff, rough = 1 } = {}) {
  const N = vnoise(seed); let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const cr = []; for (let i = 0; i < craters; i++) cr.push([(rn() - 0.5) * 120, (rn() - 0.5) * 120, 1.2 + rn() * 2.6]);
  const flatK = (x, z) => { let k = 1; for (const [fx, fz, r] of flat) { const d = Math.hypot(x - fx, z - fz); k = Math.min(k, THREE.MathUtils.smoothstep(d, r, r * 2.2)); } return k; };
  const heightAt = (x, z) => { let y = (N(x * 0.035, z * 0.035) - 0.5) * 2 * amp + (N(x * 0.18 + 40, z * 0.18) - 0.5) * 0.35;
    for (const [cx, cz, r] of cr) { const d = Math.hypot(x - cx, z - cz) / r; if (d < 1.6) y += d < 1 ? -0.55 * r * 0.4 * (1 - d * d) : 0.18 * r * 0.4 * Math.sin((d - 1) / 0.6 * Math.PI); }
    const far = THREE.MathUtils.smoothstep(Math.hypot(x, z), 50, 120); y += far * (N(x * 0.012 + 9, z * 0.012) * 9);
    return y * flatK(x, z); };
  const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) P.setY(i, heightAt(P.getX(i), P.getZ(i)));
  g.computeVertexNormals(); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, P.getX(i) / rep, P.getZ(i) / rep); g.setAttribute('uv1', uv.clone());
  const A = tex[a], Bt = tex[b];
  const m = new THREE.MeshStandardMaterial({ map: A.d, normalMap: A.nr, roughnessMap: A.a, aoMap: A.a, aoMapIntensity: 1, roughness: rough, metalness: 0, color: tint, normalScale: new THREE.Vector2(1.4, 1.4) });
  m.onBeforeCompile = sh => { sh.uniforms.mapB = { value: Bt.d }; sh.uniforms.norB = { value: Bt.nr }; sh.uniforms.tintB = { value: new THREE.Color(tintB) };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D mapB; uniform sampler2D norB; uniform vec3 tintB; varying vec3 vWp;
      float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x), mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x), f.y); }
      float fb(vec2 p){ return vn(p)*0.55 + vn(p*2.1)*0.28 + vn(p*4.3)*0.17; }`)
      .replace('#include <map_fragment>', `
      float mk = smoothstep(0.42, 0.62, fb(vWp.xz * 0.06));
      vec2 uvB = vMapUv * 0.73 + vec2(0.31, 0.17);
      vec4 cA = texture2D(map, vMapUv), cB = texture2D(mapB, uvB) * vec4(tintB, 1.0);
      // break up repeats: macro brightness + a rotated second sample of the base texture
      vec4 cA2 = texture2D(map, mat2(0.8,-0.6,0.6,0.8) * vMapUv * 0.37);
      cA = mix(cA, cA2, 0.35 * fb(vWp.xz * 0.11));
      vec4 sampledDiffuseColor = mix(cA, cB, mk);
      sampledDiffuseColor.rgb *= 0.78 + 0.44 * fb(vWp.xz * 0.025);
      diffuseColor *= sampledDiffuseColor;`)
      .replace('#include <normal_fragment_maps>', `
      vec3 mapN = mix(texture2D(normalMap, vNormalMapUv).xyz, texture2D(norB, vNormalMapUv * 0.73 + vec2(0.31, 0.17)).xyz, mk) * 2.0 - 1.0;
      mapN.xy *= normalScale;
      normal = normalize(tbn * mapN);`);
  };
  const t = new THREE.Mesh(g, m); t.receiveShadow = true; scene.add(t); t.userData.heightAt = heightAt; scene.userData.heightAt = heightAt; return t;
}

// scanned model, normalised to a target size (longest side, metres); returns a fresh clone
export function prop(n, size = 1) { const o = mdl[n].clone(true); const b = new THREE.Box3().setFromObject(o), q = b.getSize(new THREE.Vector3());
  const k = size / Math.max(q.x, q.y, q.z); const g = new THREE.Group(); o.scale.setScalar(k); o.position.set(-(b.min.x + q.x / 2) * k, -b.min.y * k, -(b.min.z + q.z / 2) * k); g.add(o);
  g.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } }); return g; }

// scatter props on the terrain, keeping clear zones ([[x, z, r]]) free
export function scatter(scene, names, n, { area = [-60, 60, -60, 60], size = [0.4, 1.4], clear = [[0, 0, 7]], seed = 3, sink = 0.15, tilt = 0.25, tintC = null } = {}) {
  let s = seed; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647; const hAt = scene.userData.heightAt || (() => 0); const out = [];
  for (let i = 0, tries = 0; i < n && tries < n * 20; tries++) { const x = area[0] + rn() * (area[1] - area[0]), z = area[2] + rn() * (area[3] - area[2]);
    if (clear.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r)) continue;
    const sz = size[0] + rn() * (size[1] - size[0]); const p = prop(names[i % names.length], sz); p.position.set(x, hAt(x, z) - sink * sz, z); p.rotation.set((rn() - 0.5) * tilt, rn() * 6.28, (rn() - 0.5) * tilt);
    if (tintC) p.traverse(m => { if (m.isMesh && m.material) { m.material = m.material.clone(); m.material.color.multiply(new THREE.Color(tintC)); } });
    scene.add(p); out.push(p); i++; }
  return out; }
