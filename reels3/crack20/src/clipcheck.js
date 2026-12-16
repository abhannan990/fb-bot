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
      if (!o.isMesh || o.isSkinnedMesh || !vis(o) || (o.geometry && o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius < 0.016) || SKIP.test((o.name || '') + ' ' + ((o.material && o.material.name) || ''))) return;
      const pa = o.geometry && o.geometry.attributes.position; if (!pa) return;
      o.updateMatrixWorld(true); const step = Math.max(1, Math.floor(pa.count / maxVerts)); let worst = 0, cnt = 0, wp = null, wj = -1;
      for (let i = 0; i < pa.count; i += step) {
        p.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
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
