// Real MakeHuman people as a drop-in for the cartoon cast (person.js makePerson): same API the shots use
// (root, setPose, setFace, setHand, headPos, mouthPos, j.{neck,chest,spine,lWr,rWr}, head.head, head.P.mg, M.skin)
// plus tick(t) (real CMU mocap), reach(side, target) (two-bone CCD instead of the cartoon ikArm), xray(color).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { loadBVH, makeRig } from './mocap.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const gl = new GLTFLoader();
const GLBS = {};
let IDLE = null;

// procedural iris: pupil, radial fibres, lighter collarette, dark limbal ring (uv.y = 1 at the pupil centre, 0 at the limbus)
const _irisCache = {};
function irisTex(hex) { if (_irisCache[hex]) return _irisCache[hex];
  const W = 256, Hh = 128, cv = document.createElement('canvas'); cv.width = W; cv.height = Hh; const x = cv.getContext('2d'), im = x.createImageData(W, Hh);
  const R = ((hex >> 16) & 255) * 1.25, G = ((hex >> 8) & 255) * 1.25, Bc = (hex & 255) * 1.25; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const fib = new Float32Array(W); for (let u = 0; u < W; u++) fib[u] = rnd(); for (let k = 0; k < 2; k++) for (let u = 0; u < W; u++) fib[u] = (fib[u] + fib[(u + 1) % W]) / 2;
  for (let yy = 0; yy < Hh; yy++) { const rad = yy / (Hh - 1);   // 0 = centre (canvas top), 1 = limbus
    for (let u = 0; u < W; u++) { let k;
      const pupil = 1 - THREE.MathUtils.smoothstep(rad, 0.4, 0.46);
      const coll = Math.exp(-((rad - 0.55) ** 2) / 0.004) * 0.5, limb = THREE.MathUtils.smoothstep(rad, 0.8, 0.98);
      const f = 0.75 + 0.5 * fib[u] + 0.25 * Math.sin(u * 0.9 + rad * 9) * fib[(u * 7) % W];
      k = f * (1 + coll) * (1 - limb * 0.7);
      const i = (yy * W + u) * 4; im.data[i] = (R * k) * (1 - pupil) + 6 * pupil; im.data[i + 1] = (G * k) * (1 - pupil) + 5 * pupil; im.data[i + 2] = (Bc * k) * (1 - pupil) + 5 * pupil; im.data[i + 3] = 255; } }
  x.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (_irisCache[hex] = t); }

const CLIPS = {};
export async function loadCast(names, clips = []) {
  IDLE = await loadBVH('./assets/bvh/56_07.bvh'); CLIPS['56_07'] = IDLE;
  for (const c of clips) if (!CLIPS[c]) CLIPS[c] = await loadBVH(c.includes("/") ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`);
  for (const n of names) if (!GLBS[n]) GLBS[n] = await gl.loadAsync(`./assets/${n}.glb`);
}

// skin pores + oily/dry roughness (procedural, tiled)
function poreMaps() { const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'), im = x.createImageData(N, N);
  const r = document.createElement('canvas'); r.width = r.height = N; const y = r.getContext('2d'), ir = y.createImageData(N, N);
  const h = new Float32Array(N * N); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 9000; k++) { const px = rnd() * N | 0, py = rnd() * N | 0, rad = 1 + rnd() * 1.6; for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) { const d = Math.hypot(dx, dy); if (d < rad * 1.8) h[((py + dy + N) % N) * N + (px + dx + N) % N] -= Math.exp(-d * d / (rad * rad)) * 0.6; } }
  for (let i = 0; i < N * N; i++) h[i] += (rnd() - 0.5) * 0.15;
  for (let yy = 0; yy < N; yy++) for (let xx = 0; xx < N; xx++) { const i = yy * N + xx, dx = h[yy * N + (xx + 1) % N] - h[yy * N + (xx + N - 1) % N], dy = h[((yy + 1) % N) * N + xx] - h[((yy + N - 1) % N) * N + xx];
    const nx = -dx * 2, ny = -dy * 2, l = Math.hypot(nx, ny, 1); im.data[i * 4] = (nx / l * 0.5 + 0.5) * 255; im.data[i * 4 + 1] = (ny / l * 0.5 + 0.5) * 255; im.data[i * 4 + 2] = (1 / l * 0.5 + 0.5) * 255; im.data[i * 4 + 3] = 255;
    const g = 200 + h[i] * 60 + Math.sin(xx * 0.05) * Math.sin(yy * 0.043) * 25; ir.data[i * 4] = ir.data[i * 4 + 1] = ir.data[i * 4 + 2] = Math.max(0, Math.min(255, g)); ir.data[i * 4 + 3] = 255; }
  x.putImageData(im, 0, 0); y.putImageData(ir, 0, 0);
  const t1 = new THREE.CanvasTexture(c), t2 = new THREE.CanvasTexture(r); for (const t of [t1, t2]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(24, 24); t.anisotropy = 8; } return [t1, t2]; }
let PORES = null;

// opts: {who: glb name, height: wanted head-top height in metres (matches the cartoon framing), idle: [from, speed], hair: rgb hex for scalp shading}
export function makeReal(opts = {}) {
  if (!PORES) PORES = poreMaps();
  const g = SkeletonUtils.clone(GLBS[opts.who].scene);
  const root = new THREE.Group(); root.add(g);
  let up = 'y', skinMat = null;
  g.traverse(o => { if (!o.isMesh || !o.material) return; const m0 = o.material;
    if (/\.(body|ears|lips)$/.test(m0.name)) {
      const m = new THREE.MeshPhysicalMaterial({ name: m0.name, map: m0.map, roughness: 0.62, metalness: 0, sheen: 0.45, sheenColor: new THREE.Color(1.0, 0.45, 0.35), sheenRoughness: 0.45,
        specularIntensity: 0.45, clearcoat: 0.06, clearcoatRoughness: 0.35, color: m0.color, normalMap: PORES[0], normalScale: new THREE.Vector2(0.12, 0.12), roughnessMap: PORES[1] });
      o.material = m; if (/\.body$/.test(m0.name)) { skinMat = m; o.geometry.computeBoundingBox(); const ex = o.geometry.boundingBox.getSize(V()); up = ex.y >= ex.z ? 'y' : 'z'; }
    } });
  g.traverse(o => { if (!o.isMesh) return; o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; const m = o.material; if (!m) return;
    m.side = THREE.FrontSide; if (m.transparent) { m.transparent = false; m.alphaTest = 0.5; m.depthWrite = true; }
    if (/^Curves/.test(o.name)) o.visible = false;
    if (/casualsuit|sportsuit|elegantsuit|sweater|suit|dress|short0|shoes|jeans|shirt|pants/i.test(o.name)) { m.polygonOffset = true; if (m.alphaTest) m.alphaTest = 0.05; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -8; }
    if (/short0|long0|bob0|ponytail|braid|afro/i.test(o.name)) { const h = new THREE.MeshPhysicalMaterial({ map: m.map, alphaTest: 0.02, alphaToCoverage: true, side: THREE.DoubleSide, roughness: 0.55,
      sheen: 0.8, sheenColor: new THREE.Color(0.3, 0.22, 0.16), sheenRoughness: 0.4, specularIntensity: 0.4, color: new THREE.Color(0.52, 0.47, 0.44) }); h.name = m.name; o.material = h; o.userData.hair = 1;
      const HB = +(QS.get('hbias') || 1.8);   // softer strand edges: alpha from a blurrier mip level (alpha-to-coverage turns it into a soft fade)
      h.onBeforeCompile = sd => { sd.fragmentShader = sd.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
        diffuseColor.a = min(diffuseColor.a, texture2D(map, vMapUv, ${HB.toFixed(2)}).a * 1.15);`); }; h.customProgramCacheKey = () => 'hairsoft' + HB; } });
  // soft edges (Zack-level hairline, brows, lashes): solid core pass + a blended pass for the thin wispy ends, instead of a hard cut-out
  if (!QS.get('nosoft')) { const add = [];
    g.traverse(o => { if (!o.isMesh || !o.material || !o.material.map) return; const n = o.name + ' ' + o.material.name;
      const isHair = !!o.userData.hair, isBrow = /eyebrow/i.test(n), isLash = /eyelash/i.test(n); if (!isHair && !isBrow && !isLash) return;
      const core = o.material; core.alphaToCoverage = false; core.alphaTest = isHair ? +(QS.get('hcore') || 0.95) : 0.75;
      if (isBrow || isLash) { core.color = new THREE.Color(isBrow ? 0x3a2a20 : 0x1a120e); }
      const soft = core.clone(); soft.alphaTest = 0.01; soft.transparent = true; soft.depthWrite = false; soft.alphaToCoverage = false;
      if (isBrow || isLash) soft.opacity = isBrow ? 0.8 : 0.7;
      if (core.onBeforeCompile) { soft.onBeforeCompile = core.onBeforeCompile; soft.customProgramCacheKey = () => core.customProgramCacheKey() + 'soft'; }
      const c = o.clone(); c.material = soft; c.renderOrder = isHair ? 1 : 2; c.castShadow = false; c.userData = { softOf: o }; add.push([o.parent, c]);
      if (isLash || isBrow) { o.userData.softTwin = c; } });
    for (const [p, c] of add) p.add(c); }
  const B = {}; g.traverse(o => { if (o.isBone) B[o.name] = o; });
  g.updateMatrixWorld(true);
  // own eyes on the Head bone (can look around)
  g.traverse(o => { if (o.isMesh && /high-poly/i.test(o.name)) {
    o.visible = false; const pa = o.geometry.attributes.position, sides = { l: [], r: [] };
    for (let i = 0; i < pa.count; i++) { const v = V().fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); (v.x > 0 ? sides.l : sides.r).push(v); }
    const H = B.Head;
    for (const k of ['l', 'r']) { const L = sides[k]; if (!L.length) continue;
      const bb = new THREE.Box3().setFromPoints(L), c = bb.getCenter(V()), r = (bb.max.y - bb.min.y) / 2;
      const eg = new THREE.Group(); eg.name = 'eyeGroup'; H.add(eg); eg.position.copy(H.worldToLocal(c.clone()));
      const wh = new THREE.Mesh(new THREE.SphereGeometry(r * 0.9, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xf4f1ee, roughness: 0.15, clearcoat: 1 }));
      const real = !QS.get('oldeyes');
      const iris = new THREE.Mesh(new THREE.SphereGeometry(r * 0.91, 48, 24, 0, Math.PI * 2, 0, real ? 0.6 : 0.57), real ? new THREE.MeshPhysicalMaterial({ map: irisTex(opts.iris ?? 0x4a3322), roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05 }) : new THREE.MeshPhysicalMaterial({ color: opts.iris ?? 0x4a3322, roughness: 0.2, clearcoat: 1 }));
      const pup = new THREE.Mesh(new THREE.SphereGeometry(r * 0.92, 32, 24, 0, Math.PI * 2, 0, 0.28), new THREE.MeshStandardMaterial({ color: 0x060606, roughness: 0.2 })); pup.visible = !real;
      if (real) { wh.material.color.set(0xece3dc); wh.material.roughness = 0.12;
        // lid shadow: a still shell (does not turn with the eye), dark at the top and the corners, like the upper lid and lashes shading a real eye
        const sg = new THREE.SphereGeometry(r * 0.935, 40, 30), sp = sg.attributes.position, col = new Float32Array(sp.count * 4);
        for (let i = 0; i < sp.count; i++) { const y = sp.getY(i) / r, x = sp.getX(i) / r, z = sp.getZ(i) / r;
          const top = THREE.MathUtils.smoothstep(y, -0.05, 0.55), side = THREE.MathUtils.smoothstep(Math.abs(x), 0.35, 0.8), bot = THREE.MathUtils.smoothstep(-y, 0.35, 0.8);
          col[i * 4 + 3] = Math.min(0.85, top * 0.8 + side * 0.4 + bot * 0.2) * (z > -0.2 ? 1 : 0); }
        sg.setAttribute('color', new THREE.BufferAttribute(col, 4));
        const sh = new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0x1a0d08, vertexColors: true, transparent: true, depthWrite: false })); sh.userData.noClip = true;
        const shp = new THREE.Group(); H.add(shp); shp.position.copy(eg.position); shp.add(sh); sh.renderOrder = 3;
        const fz = H.worldToLocal(c.clone().add(V(0, 0, 1))).sub(eg.position).normalize(), fy = H.worldToLocal(c.clone().add(V(0, 1, 0))).sub(eg.position).normalize();
        shp.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(fy, fz).normalize(), fy, fz)); (H.userData.shells = H.userData.shells || []).push(shp); }
      const fwd = H.worldToLocal(c.clone().add(V(0, 0, 1))).sub(eg.position).normalize();
      for (const m of [iris, pup]) m.quaternion.setFromUnitVectors(V(0, 1, 0), fwd);
      eg.add(wh, iris, pup); (H.userData.eyes = H.userData.eyes || []).push(eg);
    } } });
  const rig = makeRig(g, B);
  // brows/lashes get the face shapes from the nearest body vertex
  let body = null; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary && /\.body$/.test(o.material.name)) body = o; });
  if (QS.get('dbg')) { const L = []; g.traverse(o => { if (o.isMesh) L.push(o.name + ':' + (o.material && o.material.name) + ':' + !!o.morphTargetDictionary); }); console.error('MESHES', L.join(' | ')); }
  if (body) {
    const bp = body.geometry.attributes.position, bm = body.geometry.morphAttributes.position, keys = Object.keys(body.morphTargetDictionary);
    const cand = []; for (let i = 0; i < bp.count; i++) { for (const a of bm) if (Math.abs(a.getX(i)) + Math.abs(a.getY(i)) + Math.abs(a.getZ(i)) > 1e-5) { cand.push(i); break; } }
    g.traverse(o => { if (!o.isMesh || o.morphTargetDictionary || !/eyebrow|eyelash/i.test(o.name + o.material.name)) return;
      const gp = o.geometry.attributes.position, near = new Int32Array(gp.count);
      for (let v = 0; v < gp.count; v++) { let best = 1e9, bi = -1; const x = gp.getX(v), y = gp.getY(v), z = gp.getZ(v);
        for (const i of cand) { const d = (bp.getX(i) - x) ** 2 + (bp.getY(i) - y) ** 2 + (bp.getZ(i) - z) ** 2; if (d < best) { best = d; bi = i; } } near[v] = best < 0.0004 ? bi : -1; }
      o.geometry.morphAttributes.position = bm.map(a => { const arr = new Float32Array(gp.count * 3); for (let v = 0; v < gp.count; v++) if (near[v] >= 0) { arr[v * 3] = a.getX(near[v]); arr[v * 3 + 1] = a.getY(near[v]); arr[v * 3 + 2] = a.getZ(near[v]); } return new THREE.BufferAttribute(arr, 3); });
      o.geometry.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = { ...body.morphTargetDictionary }; o.morphTargetInfluences = new Array(keys.length).fill(0); });
    // teeth: warm ivory enamel, soft sheen, darker toward the back of the mouth (not the cold grey of the default material)
    g.traverse(o => { if (!o.isMesh || !o.material || !/teeth/i.test(o.name + o.material.name)) return;
      const m = new THREE.MeshPhysicalMaterial({ map: o.material.map || null, color: new THREE.Color(QS.get('tc') || 0xfff3df), roughness: 0.32, clearcoat: 0.5, clearcoatRoughness: 0.2, sheen: 0.3, sheenColor: new THREE.Color(1, 0.9, 0.8) });
      o.geometry.computeBoundingBox(); const zb = o.geometry.boundingBox, zmin = zb.min.z, zmax = zb.max.z, pa = o.geometry.attributes.position, col = new Float32Array(pa.count * 3);
      for (let i = 0; i < pa.count; i++) { const k = 0.35 + 0.65 * THREE.MathUtils.smoothstep((pa.getZ(i) - zmin) / (zmax - zmin), 0.2, 0.85); col[i * 3] = k; col[i * 3 + 1] = k * 0.97; col[i * 3 + 2] = k * 0.93; }
      o.geometry.setAttribute('color', new THREE.BufferAttribute(col, 3)); m.vertexColors = true; m.name = o.material.name; o.material = m; o.castShadow = false; });
    // lower teeth + tongue drop with the jaw (lesson 15 Dec: an open mouth must never show still lower teeth)
    const jk = body.morphTargetDictionary.jawOpen;
    if (jk !== undefined && !QS.get('nojawteeth')) { const ja = bm[jk];
      const jc = []; for (const i of cand) if (Math.abs(ja.getY(i)) + Math.abs(ja.getZ(i)) > 0.002) jc.push(i);
      g.traverse(o => { if (!o.isMesh || o.morphTargetDictionary || !/teeth|tongue/i.test(o.name + o.material.name)) return;
        const gp = o.geometry.attributes.position, tg = /tongue/i.test(o.name + o.material.name); o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, mid = (bb.min.y + bb.max.y) / 2;
        const arrs = bm.map(() => new Float32Array(gp.count * 3)), A = arrs[jk];
        // islands (union-find over triangles): each lower island moves rigidly, so nothing stretches between the rows
        const par = new Int32Array(gp.count).map((_, i) => i), f = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
        const ix = o.geometry.index; if (ix) for (let t = 0; t < ix.count; t += 3) { const r0 = f(ix.getX(t)); par[f(ix.getX(t + 1))] = r0; par[f(ix.getX(t + 2))] = r0; }
        const isl = new Map(); for (let v = 0; v < gp.count; v++) { const r = f(v); if (!isl.has(r)) isl.set(r, []); isl.get(r).push(v); }
        let ylo = 1e9, yhi = -1e9; for (const vs of isl.values()) { let y = 0; for (const v of vs) y += gp.getY(v); y /= vs.length; ylo = Math.min(ylo, y); yhi = Math.max(yhi, y); }
        const split = (ylo + yhi) / 2 + +(QS.get('tsp') || -0.001);   // between the lower and upper rows (bbox centre is skewed by the gums)
        for (const vs of isl.values()) { let cx = 0, cy = 0, cz = 0; for (const v of vs) { cx += gp.getX(v); cy += gp.getY(v); cz += gp.getZ(v); } cx /= vs.length; cy /= vs.length; cz /= vs.length;
          if (QS.get('dbg') && !tg) console.error('TI', vs.length, cx.toFixed(3), cy.toFixed(3), cz.toFixed(3), 'mid', mid.toFixed(3));
          if (!tg && cy > split) { const uy = +(QS.get('uy') || 0.006), uz = +(QS.get('uz') || 0.001); for (const v of vs) { A[v * 3 + 1] = -uy; A[v * 3 + 2] = uz; } continue; }   // upper row peeks below the lip when the mouth opens
          // rigid: follow the lower-lip/chin vertex that drops the most near this island's x
          let best = -1, bi = -1; for (const i of jc) { if (Math.abs(bp.getX(i) - cx) > 0.01 || bp.getY(i) > cy + 0.01) continue; const m = -ja.getY(i); if (m > best) { best = m; bi = i; } }
          if (bi < 0) continue; const k = (tg ? +(QS.get('tgk') || 1.05) : 1) * +(QS.get('tk') || 0.8);
          if (QS.get('dbg')) console.error('ISL', o.name, vs.length, cy.toFixed(3), 'dy', ja.getY(bi).toFixed(4), ja.getZ(bi).toFixed(4));
          for (const v of vs) { A[v * 3 + 1] = ja.getY(bi) * k - (tg ? 0.003 : 0); A[v * 3 + 2] = ja.getZ(bi) * k - (tg ? 0.006 : 0); } }
        if (QS.get('dbg')) console.error('TEETH', o.name, isl.size, 'islands');
        o.geometry.morphAttributes.position = arrs.map(a => new THREE.BufferAttribute(a, 3));
        o.geometry.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = { ...body.morphTargetDictionary }; o.morphTargetInfluences = new Array(keys.length).fill(0); }); }
    // soft hairline: scalp under the hair cards shaded dark (hair-card coverage in a 3D direction grid around the head)
    let hair = null; g.traverse(o => { if (o.isMesh && o.userData.hair) hair = o; }); if (QS.get('dbg')) console.error('HAIR?', !!hair, body.material.name);
    if (hair) { const hp = hair.geometry.attributes.position, hb = new THREE.Box3().setFromBufferAttribute(hp).expandByScalar(0.03), hw = new Float32Array(bp.count);
      const hc0 = new THREE.Box3().setFromBufferAttribute(hp).getCenter(V()); hc0.y -= 0.02;
      const GN = +(QS.get('gn') || 48), cov = new Float32Array(GN * GN * GN), q = v => Math.min(GN - 1, Math.max(0, Math.floor((v * 0.5 + 0.5) * GN)));
      const cell = (x, y, z) => { const d = V(x - hc0.x, y - hc0.y, z - hc0.z).normalize(); return (q(d.x) * GN + q(d.y)) * GN + q(d.z); };
      // only where the hair texture is actually opaque (cards are bigger than the hair you see)
      let AP = null, AW = 0, AH = 0; const huv = hair.geometry.attributes.uv; const img = hair.material.map && hair.material.map.image;
      if (img && huv) { const cv = document.createElement('canvas'); AW = cv.width = Math.min(1024, img.width); AH = cv.height = Math.min(1024, img.height); const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0, AW, AH); AP = cx.getImageData(0, 0, AW, AH).data; }
      const ix = hair.geometry.index, T = ix ? ix.count / 3 : hp.count / 3, P0 = V(), P1 = V(), P2 = V(); let sd = 3; const rr = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
      for (let t3 = 0; t3 < T; t3++) { const i0 = ix ? ix.getX(t3 * 3) : t3 * 3, i1 = ix ? ix.getX(t3 * 3 + 1) : t3 * 3 + 1, i2 = ix ? ix.getX(t3 * 3 + 2) : t3 * 3 + 2;
        P0.fromBufferAttribute(hp, i0); P1.fromBufferAttribute(hp, i1); P2.fromBufferAttribute(hp, i2); const area = P1.clone().sub(P0).cross(P2.clone().sub(P0)).length() / 2;
        const n = Math.min(400, 1 + Math.ceil(area / 0.000009));
        for (let k = 0; k < n; k++) { let u = rr(), v = rr(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const p = P0.clone().addScaledVector(P1.clone().sub(P0), u).addScaledVector(P2.clone().sub(P0), v);
          if (AP) { const ua = huv.getX(i0) + (huv.getX(i1) - huv.getX(i0)) * u + (huv.getX(i2) - huv.getX(i0)) * v, va = huv.getY(i0) + (huv.getY(i1) - huv.getY(i0)) * u + (huv.getY(i2) - huv.getY(i0)) * v;
            const px = Math.min(AW - 1, Math.max(0, Math.floor(((ua % 1) + 1) % 1 * AW))), py = Math.min(AH - 1, Math.max(0, Math.floor(((va % 1) + 1) % 1 * AH)));
            if (AP[(py * AW + px) * 4 + 3] < 128) continue; }
          cov[cell(p.x, p.y, p.z)] = 1; } }
      for (let pass = 0; pass < +(QS.get('bp') || 6); pass++) { const tmp = cov.slice(); for (let a = 0; a < GN; a++) for (let b2 = 0; b2 < GN; b2++) for (let c2 = 0; c2 < GN; c2++) { let s2 = 0, n = 0;
        for (let da = -1; da <= 1; da++) for (let db = -1; db <= 1; db++) for (let dc = -1; dc <= 1; dc++) { const A = a + da, B2 = b2 + db, C = c2 + dc; if (A < 0 || B2 < 0 || C < 0 || A >= GN || B2 >= GN || C >= GN) continue; s2 += tmp[(A * GN + B2) * GN + C]; n++; }
        cov[(a * GN + b2) * GN + c2] = s2 / n; } }
      for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), y = bp.getY(i), z = bp.getZ(i); if (!hb.containsPoint(V(x, y, z))) continue; hw[i] = 0.8 * smooth((cov[cell(x, y, z)] - +(QS.get('c0') || 0)) / +(QS.get('cw') || 0.12)); }
      if (QS.get('dbg')) { let on = 0; for (const x of hw) if (x > 0.01) on++; console.error('HAIRW', opts.who, hp.count, on, bp.count); }
      body.geometry.setAttribute('hairw', new THREE.BufferAttribute(hw, 1));
      const hcol = new THREE.Color(opts.scalp ?? 0x0e0a08);
      body.material.onBeforeCompile = sd2 => { sd2.vertexShader = 'attribute float hairw; varying float vHairw;\n' + sd2.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vHairw = hairw;');
        sd2.fragmentShader = 'varying float vHairw;\n' + sd2.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(${hcol.r.toFixed(3)}, ${hcol.g.toFixed(3)}, ${hcol.b.toFixed(3)}) * (0.8 + 0.4 * fract(sin(dot(floor(vMapUv * 900.0), vec2(12.9898, 78.233))) * 43758.5)), vHairw);`); };
      body.material.customProgramCacheKey = () => 'hairw' + opts.who; }
  }
  if (QS.get('hide')) g.traverse(o => { if (o.isMesh && new RegExp(QS.get('hide'), 'i').test(o.name + ' ' + (o.material && o.material.name))) o.visible = false; });
  const morphs = []; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary) morphs.push(o); });
  const meshes = []; g.traverse(o => { if (o.isMesh) meshes.push(o); });
  // size: scale so the top of the head is at opts.height (cartoon framings stay valid)
  rig.pose(IDLE, 0, { from: 0.3, face: 0, inPlace: true }); g.updateMatrixWorld(true);
  const top = B.Head.getWorldPosition(V()).y + 0.12; const S = opts.height ? opts.height / top : 1; g.scale.setScalar(S);
  // the mouth anchor (gum sits here) and head anchor
  const mg = new THREE.Group(); B.Head.add(mg);
  const headRestInv = B.Head.getWorldQuaternion(new THREE.Quaternion()).invert();
  let tNow = 0, look = [0, 0];
  const idle = opts.idle || [0.3, 0.35];
  const P = {
    real: true, root, B, rig, meshes, M: { skin: skinMat },
    j: { neck: B.Neck1, chest: B.Spine1, spine: B.Spine, lWr: B.LeftHand, rWr: B.RightHand },
    head: { head: B.Head, P: { mg } },
    tick(t) { tNow = t; },
    // cartoon pose dict: only the trunk/neck/head leans are applied on top of the real idle mocap (arms come from mocap or reach())
    setPose(o = {}) {
      const r = root.position.clone(), rq = root.quaternion.clone(); root.position.set(0, 0, 0); root.quaternion.identity(); root.updateMatrixWorld(true);
      const clip = CLIPS[o.clip || opts.clip || '56_07'], fr = o.from ?? idle[0], sp = o.speed ?? idle[1];
      rig.pose(clip, tNow, { from: fr, speed: sp, face: o.face ?? 0, inPlace: !o.travel, loop: !!o.loop, ...(o.seat ? { seat: o.seat } : {}) });
      root.position.copy(r); root.quaternion.copy(rq); root.updateMatrixWorld(true);
      const add = (bone, a, k) => { if (!a || !bone) return; bone.rotateX(-(a[0] || 0) * k); bone.rotateY((a[1] || 0) * k); bone.rotateZ((a[2] || 0) * k); };
      add(B.Spine, o.spine, 0.6); add(B.Spine1, o.chest, 0.4); add(B.Neck1, o.neck, 0.5); add(B.Head, o.head, 0.5);
      root.updateMatrixWorld(true); rig.guardHands(); rig.guardHands();
      // eyes follow the look
      for (const e of B.Head.userData.eyes || []) e.rotation.set(-look[1] * 0.35, look[0] * 0.45, 0);
    },
    // cartoon face dict -> ARKit face units
    setFace(f = {}) {
      const jaw = f.jaw || 0, o = f.o || 0, wide = f.wide || 0, brow = f.brow || 0, sm = f.smile || 0, bl = f.blink || 0, worry = f.worry || 0, puff = f.puff || 0;
      look = f.look || [0, 0];
      const v = { jawOpen: clamp(jaw * 0.85 + o * 0.35), mouthFunnel: o * 0.6 + puff * 0.2, mouthPucker: puff * 0.5,
        eyeWideLeft: wide * +(QS.get('ew') || 0.25), eyeWideRight: wide * +(QS.get('ew') || 0.25), eyeBlinkLeft: Math.max(bl, sm > 0.5 ? (sm - 0.5) * 0.4 : 0), eyeBlinkRight: Math.max(bl, sm > 0.5 ? (sm - 0.5) * 0.4 : 0),
        browInnerUp: Math.max(0, brow) * 0.8 + worry * 0.6, browOuterUpLeft: Math.max(0, brow) * 0.6 + wide * 0.3, browOuterUpRight: Math.max(0, brow) * 0.6 + wide * 0.3,
        browDownLeft: Math.max(0, -brow) * 0.9, browDownRight: Math.max(0, -brow) * 0.9,
        mouthSmileLeft: Math.max(0, sm) * 0.75, mouthFrownLeft: Math.max(0, -sm) * 0.8 + worry * 0.25, mouthPressLeft: Math.max(0, -brow) * 0.3,
        eyeSquintLeft: Math.max(0, sm) * 0.3 + Math.max(0, -brow) * 0.3, eyeSquintRight: Math.max(0, sm) * 0.3 + Math.max(0, -brow) * 0.3, noseSneerLeft: Math.max(0, -brow) * 0.25, noseSneerRight: Math.max(0, -brow) * 0.25 };
      for (const m of morphs) { const d = m.morphTargetDictionary; for (const k in d) m.morphTargetInfluences[d[k]] = 0; for (const k in v) if (k in d) m.morphTargetInfluences[d[k]] = v[k]; }
    },
    setHand() {},
    reach(side, target) { root.updateMatrixWorld(true); rig.reach(side === 'l' ? 'LeftHand' : 'RightHand', target); },
    headPos() { root.updateMatrixWorld(true); const q = B.Head.getWorldQuaternion(new THREE.Quaternion()); return B.Head.getWorldPosition(V()).add(V(0, 0.075 * S, 0.0).applyQuaternion(q.clone().multiply(headRestInv)).add(V(0, 0, 0.02 * S))); },
    mouthPos() { root.updateMatrixWorld(true); const q = B.Head.getWorldQuaternion(new THREE.Quaternion()).multiply(headRestInv); return B.Head.getWorldPosition(V()).add(V(0, -0.025 * S, 0.085 * S).applyQuaternion(q)); },
    xray(color = 0x7fe8ff) {
      const xm = new THREE.MeshStandardMaterial({ transparent: true, depthWrite: false, color: 0 });
      const c = new THREE.Color(color);
      xm.onBeforeCompile = sd => { sd.fragmentShader = sd.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
        float fr = pow(1.0 - abs(dot(normalize(normal), normalize(vViewPosition))), 2.2);
        gl_FragColor = vec4(vec3(${c.r.toFixed(3)}, ${c.g.toFixed(3)}, ${c.b.toFixed(3)}) * (0.6 + fr * 1.4), 0.05 + fr * 0.85);`); };
      for (const m of meshes) { m.material = xm; m.castShadow = false; m.renderOrder = 2; if (/teeth|tongue/i.test(m.name)) m.visible = false; }
      for (const e of B.Head.userData.eyes || []) e.visible = false; for (const e of B.Head.userData.shells || []) e.visible = false;
      return xm;
    },
  };
  root.traverse(o => { if (!o.isMesh) return; for (let a = o.parent; a; a = a.parent) if (a.name === 'eyeGroup') { o.userData.noClip = true; break; } });   // eyeballs sit in their sockets by design (clipscan)
  return P;
}
