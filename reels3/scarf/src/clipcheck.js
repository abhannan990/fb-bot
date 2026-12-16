// Clipping test (16 Dec 2026, after the person found a helmet strap inside a cheek): at a given time, every visible
// non-skinned mesh attached to a person (helmet, strap, goggles, scarf, props on bones) is checked against that
// person's POSED skin: nearest skin vertex + its posed normal; a vertex more than 3 mm behind the skin = inside.
// Usage: window.clipAt(t) -> { t, hits: [{ mesh, depth_mm, n }] }  (render.mjs mode "clip")
import * as THREE from 'three';
const SKIP = /eye|cornea|iris|pupil|teeth|tongue|brow|lash|hair|tear|mouth/i;
const vis = o => { for (let x = o; x; x = x.parent) if (!x.visible) return false; return true; };
function rootOf(o, scene) { let r = o; while (r.parent && r.parent !== scene) r = r.parent; return r; }
function posedSkin(body) {
  const pa = body.geometry.attributes.position, na = body.geometry.attributes.normal, P = [], N = [];
  const v = new THREE.Vector3(), w = new THREE.Vector3(), n = new THREE.Vector3();
  body.updateMatrixWorld(true); if (body.skeleton) body.skeleton.update();
  for (let i = 0; i < pa.count; i++) {
    v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); v.applyMatrix4(body.matrixWorld);
    if (na) { w.fromBufferAttribute(pa, i); n.fromBufferAttribute(na, i); w.addScaledVector(n, 0.01); body.applyBoneTransform(i, w); w.applyMatrix4(body.matrixWorld); n.copy(w).sub(v).normalize(); }
    P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z);
  }
  // 1 cm hash grid
  const G = new Map(), key = (x, y, z) => `${Math.floor(x * 100)},${Math.floor(y * 100)},${Math.floor(z * 100)}`;
  for (let i = 0; i < P.length / 3; i++) { const k = key(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); let a = G.get(k); if (!a) G.set(k, a = []); a.push(i); }
  return { P, N, G };
}
export function clipScan(scene, { tol = 0.003, maxVerts = 600 } = {}) {
  const bodies = []; scene.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name || '') && vis(o)) bodies.push(o); });
  const hits = [];
  for (const body of bodies) {
    const root = rootOf(body, scene), S = posedSkin(body); const p = new THREE.Vector3();
    root.traverse(o => {
      if (!o.isMesh || (o.isSkinnedMesh && !o.userData.gear) || !vis(o) || (o.geometry && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius < 0.016) || SKIP.test((o.name || '') + ' ' + ((o.material && o.material.name) || ''))) return;
      const pa = o.geometry && o.geometry.attributes.position; if (!pa) return;
      o.updateMatrixWorld(true); const step = Math.max(1, Math.floor(pa.count / maxVerts)); let worst = 0, cnt = 0, wp = null, wj = -1;
      for (let i = 0; i < pa.count; i += step) {
        p.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, p); p.applyMatrix4(o.matrixWorld);
        const cx = Math.floor(p.x * 100), cy = Math.floor(p.y * 100), cz = Math.floor(p.z * 100); let best = -1, bd = 4e-4;   // within 2 cm
        for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -2; dz <= 2; dz++) { const a = S.G.get(`${cx + dx},${cy + dy},${cz + dz}`); if (!a) continue;
          for (const j of a) { const d = (S.P[j * 3] - p.x) ** 2 + (S.P[j * 3 + 1] - p.y) ** 2 + (S.P[j * 3 + 2] - p.z) ** 2; if (d < bd) { bd = d; best = j; } } }
        if (best < 0) continue;
        const sd = (p.x - S.P[best * 3]) * S.N[best * 3] + (p.y - S.P[best * 3 + 1]) * S.N[best * 3 + 1] + (p.z - S.P[best * 3 + 2]) * S.N[best * 3 + 2];
        if (sd < -tol) { cnt++; if (-sd > worst) { worst = -sd; wp = p.clone(); wj = best; } }
      }
      if (cnt) { const path = []; for (let x = o.parent; x && x !== root && path.length < 3; x = x.parent) path.push(x.name || x.type);
        const hb = body.skeleton && body.skeleton.bones.find(b => /^head$/i.test(b.name)); const hp = hb ? hb.getWorldPosition(new THREE.Vector3()) : null;
        hits.push({ geo: o.geometry.parameters, pos: o.position.toArray().map(v => +v.toFixed(3)), wp: wp.toArray(), who: root.name || body.name, mesh: o.name || (o.material && o.material.name) || o.geometry.type, path: path.join('<'), depth_mm: +(worst * 1000).toFixed(1), n: cnt,
          at_head: hp ? wp.clone().sub(hp).toArray().map(v => +v.toFixed(3)) : null }); }
    });
  }
  return hits;
}

// conform (16 Dec): push every vertex of worn gear that sits inside (or closer than clr to) the posed skin out along the
// skin normal, using the same nearest-vertex test as clipScan, so the gear rests ON the skin instead of in it.
// clrOf(mesh) -> clearance in metres (or null to skip the mesh).
export function conformGear(root, clrOf, passes = 2) {
  let body = null; root.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name || '')) body = o; });
  if (!body) return 0; root.updateMatrixWorld(true); const S = posedSkin(body), p = new THREE.Vector3(); let moved = 0;
  const meshes = []; root.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o.geometry && o.geometry.attributes.position && !SKIP.test((o.name || '') + ' ' + ((o.material && o.material.name) || ''))) meshes.push(o); });
  for (const o of meshes) {
    const clr = clrOf(o); if (clr == null) continue; const pa = o.geometry.attributes.position, inv = o.matrixWorld.clone().invert(); let ch = false;
    for (let it = 0; it < passes; it++) for (let i = 0; i < pa.count; i++) {
      p.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
      const cx = Math.floor(p.x * 100), cy = Math.floor(p.y * 100), cz = Math.floor(p.z * 100); let best = -1, bd = 6.25e-4;
      for (let dx = -3; dx <= 3; dx++) for (let dy = -3; dy <= 3; dy++) for (let dz = -3; dz <= 3; dz++) { const a = S.G.get(`${cx + dx},${cy + dy},${cz + dz}`); if (!a) continue;
        for (const j of a) { const d = (S.P[j * 3] - p.x) ** 2 + (S.P[j * 3 + 1] - p.y) ** 2 + (S.P[j * 3 + 2] - p.z) ** 2; if (d < bd) { bd = d; best = j; } } }
      if (best < 0) continue;
      const nx = S.N[best * 3], ny = S.N[best * 3 + 1], nz = S.N[best * 3 + 2];
      const sd = (p.x - S.P[best * 3]) * nx + (p.y - S.P[best * 3 + 1]) * ny + (p.z - S.P[best * 3 + 2]) * nz;
      if (sd < clr) { p.x += nx * (clr - sd); p.y += ny * (clr - sd); p.z += nz * (clr - sd); p.applyMatrix4(inv); pa.setXYZ(i, p.x, p.y, p.z); ch = true; moved++; }
    }
    if (ch) { pa.needsUpdate = true; o.geometry.computeVertexNormals(); o.geometry.computeBoundingSphere(); }
  }
  return moved;
}

// skinBind (16 Dec): turn a rigid worn mesh (scarf around the neck) into a SkinnedMesh that copies the bone weights of
// the nearest skin vertex, so it follows the neck skin when the head turns instead of cutting into it.
export function skinBind(o, body) {
  body.updateMatrixWorld(true); o.updateMatrixWorld(true); body.skeleton.update();
  const g0 = body.geometry, bp = g0.attributes.position, si = g0.attributes.skinIndex, sw = g0.attributes.skinWeight, n = bp.count;
  const W = new Float32Array(n * 3), v = new THREE.Vector3();
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(bp, i); body.applyBoneTransform(i, v); v.applyMatrix4(body.matrixWorld); W[i * 3] = v.x; W[i * 3 + 1] = v.y; W[i * 3 + 2] = v.z; }
  const G = new Map(), key = (x, y, z) => `${Math.floor(x * 50)},${Math.floor(y * 50)},${Math.floor(z * 50)}`;
  for (let i = 0; i < n; i++) { const k = key(W[i * 3], W[i * 3 + 1], W[i * 3 + 2]); let a = G.get(k); if (!a) G.set(k, a = []); a.push(i); }
  const g = o.geometry.clone(), pa = g.attributes.position, m = pa.count, SI = new Uint16Array(m * 4), SW = new Float32Array(m * 4);
  const bones = body.skeleton.bones, inv = body.skeleton.boneInverses, toLocal = body.matrixWorld.clone().invert(), M = new THREE.Matrix4(), T = new THREE.Matrix4(), BI = body.bindMatrixInverse, BM = body.bindMatrix;
  for (let i = 0; i < m; i++) {
    v.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
    const cx = Math.floor(v.x * 50), cy = Math.floor(v.y * 50), cz = Math.floor(v.z * 50); let best = -1, bd = 1e9;
    for (let r = 1; r <= 4 && best < 0; r++) for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) for (let dz = -r; dz <= r; dz++) { const a = G.get(`${cx + dx},${cy + dy},${cz + dz}`); if (!a) continue;
      for (const j of a) { const d = (W[j * 3] - v.x) ** 2 + (W[j * 3 + 1] - v.y) ** 2 + (W[j * 3 + 2] - v.z) ** 2; if (d < bd) { bd = d; best = j; } } }
    M.set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    for (let c = 0; c < 4; c++) { const b = si.getComponent(best, c), w = sw.getComponent(best, c); SI[i * 4 + c] = b; SW[i * 4 + c] = w; if (!w) continue;
      T.multiplyMatrices(bones[b].matrixWorld, inv[b]); for (let e = 0; e < 16; e++) M.elements[e] += T.elements[e] * w; }
    // world = body.matrixWorld * BI * M * BM * p  ->  p = BM^-1 * M^-1 * BI^-1 * body.matrixWorld^-1 * world
    T.copy(BI).multiply(M).multiply(BM).premultiply(body.matrixWorld).invert(); v.applyMatrix4(T); pa.setXYZ(i, v.x, v.y, v.z);
  }
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(SI, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(SW, 4)); g.computeVertexNormals();
  const s = new THREE.SkinnedMesh(g, o.material); s.castShadow = o.castShadow; s.frustumCulled = false; s.userData.gear = true; s.name = o.name;
  body.parent.add(s); s.position.copy(body.position); s.quaternion.copy(body.quaternion); s.scale.copy(body.scale); s.updateMatrixWorld(true); s.bind(body.skeleton, body.bindMatrix);
  o.parent.remove(o); return s;
}
