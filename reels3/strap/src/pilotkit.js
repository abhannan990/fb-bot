// Real-person flight gear fitted to the MakeHuman body itself (no cartoon parts):
// skinShell() copies the actual skin triangles of a region (scalp, neck) and pushes them out along the normals, so a
// leather helmet or a silk scarf fits that exact head. Goggles/biplane/sky are built from code. 15 Dec 2026.
import * as THREE from 'three';
import { rng } from './textures.js';

const QS_DBG = new URLSearchParams(location.search).get('dbgs');
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });

// head frame in world space at build time: E = eye centre, fwd/up/right unit vectors
export function headFrame(p) {
  p.root.updateMatrixWorld(true);
  const eyes = (p.B.Head.userData.eyes || []).map(e => e.getWorldPosition(V()));
  const E = eyes.length ? eyes.reduce((a, b) => a.add(b), V()).multiplyScalar(1 / eyes.length) : p.headPos();
  const hb = p.B.Head.getWorldPosition(V());
  const up = V(0, 1, 0);
  const fwd = E.clone().sub(hb); fwd.y = 0; fwd.normalize();
  const right = V().crossVectors(fwd, up).normalize();
  const eyeSep = eyes.length === 2 ? eyes[0].distanceTo(eyes[1]) : 0.064;
  return { E, up, fwd, right, eyeSep, local: w => { const d = w.clone().sub(E); return V(d.dot(right), d.dot(up), d.dot(fwd)); } };
}

function bodyMesh(p) { let b = null; p.root.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name)) b = o; }); return b; }

// copy skin triangles where pick(l) is true for all 3 corners (l = head-frame local coords in metres), offset along normals
export function skinShell(p, pick, { off = 0.006, mat, bone = 'Head', bulge = null, smoothRim = 6, rimK = 1, piping = null } = {}) {
  const body = bodyMesh(p), F = headFrame(p);
  const pa = body.geometry.attributes.position, n = pa.count, W = new Array(n), L = new Array(n), v = V();
  for (let i = 0; i < n; i++) { v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); W[i] = v.clone().applyMatrix4(body.matrixWorld); L[i] = F.local(W[i]); }
  const ix = body.geometry.index, ok = new Uint8Array(n); for (let i = 0; i < n; i++) ok[i] = pick(L[i]) ? 1 : 0;
  // weld split (uv-seam) vertices by position so the offset surface has no cracks
  const key = i => `${Math.round(W[i].x * 2e4)},${Math.round(W[i].y * 2e4)},${Math.round(W[i].z * 2e4)}`;
  const weld = new Map(), rep = new Int32Array(n); for (let i = 0; i < n; i++) { const k = key(i); if (!weld.has(k)) weld.set(k, i); rep[i] = weld.get(k); }
  const map = new Map(), pos = [], idx = [], back = [];
  const get = i => { i = rep[i]; if (!map.has(i)) { map.set(i, back.length); back.push(i); pos.push(W[i].x, W[i].y, W[i].z); } return map.get(i); };
  for (let t = 0; t < ix.count; t += 3) { const a = ix.getX(t), b = ix.getX(t + 1), c = ix.getX(t + 2); if (ok[a] && ok[b] && ok[c]) { const A = get(a), Bb = get(b), C = get(c); if (A !== Bb && Bb !== C && A !== C) idx.push(A, Bb, C); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const P = g.attributes.position, N = g.attributes.normal, M = P.count;
  // boundary: edges used once -> smooth those vertices along the rim (rounded opening instead of a triangle zig-zag)
  const ec = new Map(); const ek = (a, b) => a < b ? a + '_' + b : b + '_' + a;
  for (let t = 0; t < idx.length; t += 3) for (const [a, b] of [[idx[t], idx[t + 1]], [idx[t + 1], idx[t + 2]], [idx[t + 2], idx[t]]]) ec.set(ek(a, b), (ec.get(ek(a, b)) || 0) + 1);
  const nb = new Map(); for (const [k, c] of ec) if (c === 1) { const [a, b] = k.split('_').map(Number); if (!nb.has(a)) nb.set(a, []); if (!nb.has(b)) nb.set(b, []); nb.get(a).push(b); nb.get(b).push(a); }
  const rim = [...nb.keys()];
  for (let it = 0; it < (smoothRim || 0); it++) { const np = new Map(); for (const i of rim) { const ns = nb.get(i); if (ns.length !== 2) continue; const c = V().fromBufferAttribute(P, i).multiplyScalar(0.5);
      for (const j of ns) c.addScaledVector(V().fromBufferAttribute(P, j), 0.25); np.set(i, c); } for (const [i, c] of np) P.setXYZ(i, c.x, c.y, c.z); }
  g.computeVertexNormals();
  const Bn = p.B[bone]; Bn.updateMatrixWorld(true); const inv = Bn.matrixWorld.clone().invert();
  const isRim = new Uint8Array(M); for (const i of rim) isRim[i] = 1;
  for (let i = 0; i < M; i++) { const w = V().fromBufferAttribute(P, i), nn = V().fromBufferAttribute(N, i);
    const o = (off + (bulge ? bulge(L[back[i]]) : 0)) * (isRim[i] ? rimK : 1); w.addScaledVector(nn, o).applyMatrix4(inv); P.setXYZ(i, w.x, w.y, w.z); }
  g.computeVertexNormals();
  const uv = []; for (let i = 0; i < M; i++) { const l = L[back[i]]; uv.push(Math.atan2(l.x, l.z) / (Math.PI * 2) + 0.5, l.y * 4); } g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  // rim piping: tube along each boundary loop
  if (piping) { const seen = new Set(); for (const s0 of rim) { if (seen.has(s0) || nb.get(s0).length !== 2) continue; const loop = [s0]; seen.add(s0); let prev = s0, cur = nb.get(s0)[0];
      while (cur !== s0 && !seen.has(cur) && nb.get(cur)?.length === 2) { loop.push(cur); seen.add(cur); const nx = nb.get(cur).find(x => x !== prev); prev = cur; cur = nx; }
      if (loop.length < 12) continue; const raw = loop.map(i => V().fromBufferAttribute(P, i)), nL = raw.length, Wn = 6;
      const sm = raw.map((_, k) => { const c = V(); let cnt = 0; for (let d = -Wn; d <= Wn; d++) { const j = cur === s0 ? (k + d + nL) % nL : Math.min(nL - 1, Math.max(0, k + d)); c.add(raw[j]); cnt++; } return c.multiplyScalar(1 / cnt); });
      const pts = sm.filter((_, k) => k % 3 === 0);
      const tg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, cur === s0), pts.length * 3, piping.r, 8, cur === s0); const tm = new THREE.Mesh(tg, piping.mat); tm.castShadow = true; tm.userData.conform = 1; Bn.add(tm); } }
  const m = new THREE.Mesh(g, mat); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; Bn.add(m);
  return m;
}


// a smooth curve that hugs the real skin: for each angle around an axis, the skin vertex nearest the wanted height,
// pushed out radially by off. yAt(a) = wanted head-frame height at angle a (a = 0 straight ahead). centre = [x, z] of the axis.
export function skinCurve(p, yAt, { from = -Math.PI, to = Math.PI, steps = 64, off = 0.01, centre = [0, -0.035], bone = 'Head', win = 0.08, closed = false, out3d = null, tol = 0.012, pickMin = false } = {}) {
  const body = bodyMesh(p), F = headFrame(p), pa = body.geometry.attributes.position, v = V(), L = [], W = [];
  for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); const w = v.clone().applyMatrix4(body.matrixWorld); W.push(w); L.push(F.local(w)); }
  const Bn = p.B[bone]; Bn.updateMatrixWorld(true); const inv = Bn.matrixWorld.clone().invert(), pts = [];
  for (let k = 0; k < steps; k++) { const a = from + (to - from) * k / (closed ? steps : steps - 1), y = yAt(a); let best = 1e9, bi = -1;
    for (let i = 0; i < L.length; i++) { const l = L[i]; const aa = Math.atan2(l.x - centre[0], l.z - centre[1]); const d = Math.abs(Math.atan2(Math.sin(aa - a), Math.cos(aa - a))); if (d > win) continue;
      if (Math.abs(l.y - y) > tol) continue; const r = out3d ? Math.hypot(l.x - out3d[0], l.y - out3d[1], l.z - out3d[2]) : Math.hypot(l.x - centre[0], l.z - centre[1]); const sc2 = pickMin ? (r < 0.03 ? 1e9 : r) : -r; if (sc2 < best) { best = sc2; bi = i; } }
    if (QS_DBG) console.error('SC', a.toFixed(2), y.toFixed(3), bi, bi >= 0 ? L[bi].toArray().map(x => x.toFixed(3)).join(',') : '');
    if (bi < 0) continue; const l = L[bi], dir = out3d ? V(l.x - out3d[0], l.y - out3d[1], l.z - out3d[2]).normalize() : V(l.x - centre[0], 0, l.z - centre[1]).normalize();
    const lw = l.clone().addScaledVector(dir, off); pts.push(F.E.clone().addScaledVector(F.right, lw.x).addScaledVector(F.up, lw.y).addScaledVector(F.fwd, lw.z).applyMatrix4(inv)); }
  // smooth
  for (let it = 0; it < 4; it++) { const c = pts.map(q => q.clone()); for (let k = 0; k < pts.length; k++) { const a = c[closed ? (k - 1 + c.length) % c.length : Math.max(0, k - 1)], b = c[closed ? (k + 1) % c.length : Math.min(c.length - 1, k + 1)]; pts[k].copy(c[k]).multiplyScalar(0.5).addScaledVector(a, 0.25).addScaledVector(b, 0.25); } }
  return new THREE.CatmullRomCurve3(pts, closed);
}

function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

export function leatherMat(col = '#5a3a22') {
  const r = rng(11);
  const map = canvasTex(512, 512, (x, w, h) => { x.fillStyle = col; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 4000; i++) { x.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,230,200'},${0.03 + r() * 0.05})`; x.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 2); }
    for (let i = 0; i < 40; i++) { x.strokeStyle = `rgba(20,10,5,${0.1 + r() * 0.15})`; x.lineWidth = 1; x.beginPath(); const y0 = r() * h; x.moveTo(0, y0); x.bezierCurveTo(w * 0.3, y0 + (r() - 0.5) * 40, w * 0.6, y0 + (r() - 0.5) * 40, w, y0 + (r() - 0.5) * 30); x.stroke(); } }, [3, 3]);
  return new THREE.MeshPhysicalMaterial({ map, roughness: 0.55, clearcoat: 0.35, clearcoatRoughness: 0.45, sheen: 0.3, sheenColor: new THREE.Color(0.5, 0.35, 0.25), side: THREE.DoubleSide });
}
export function silkMat() {
  const map = canvasTex(256, 256, (x, w, h) => { x.fillStyle = '#f3efe6'; x.fillRect(0, 0, w, h); for (let i = 0; i < h; i += 2) { x.fillStyle = `rgba(200,190,170,${0.05 + 0.05 * Math.sin(i * 0.7)})`; x.fillRect(0, i, w, 1); } }, [6, 6]);
  return new THREE.MeshPhysicalMaterial({ map, color: 0xf2ede2, roughness: 0.45, sheen: 1, sheenColor: new THREE.Color(1, 0.95, 0.85), sheenRoughness: 0.3, specularIntensity: 0.5, side: THREE.DoubleSide });
}

// leather flying helmet: scalp + back + ear flaps, from the real head; hides the hair
export function flyingHelmet(p, { col = '#4e321e' } = {}) {
  for (const m of p.meshes) if (/short0|long0|bob0|ponytail|braid|afro/i.test(m.name) || /\.ears$/.test(m.material?.name || '')) m.visible = false;
  const F = headFrame(p);
  const pick = l => (l.y > 0.042) || (l.z < -0.045 && l.y > -0.10) || (Math.abs(l.x) > 0.05 && l.z < 0.0 && l.y > -0.075);
  const bulge = l => 0.004 * Math.max(0, Math.min(1, (l.y - 0.02) / 0.06));
  const lm = leatherMat(col); const shell = skinShell(p, pick, { off: 0.0075, mat: lm, bulge, smoothRim: 40, piping: { r: 0.0045, mat: lm } }); shell.userData.conform = 1;
  // ear cups over the ear holes (from the hidden ear mesh's position)
  const H = p.B.Head; H.updateMatrixWorld(true); const inv = H.matrixWorld.clone().invert();
  for (const m of p.meshes) if (/\.ears$/.test(m.material?.name || '')) { const pa = m.geometry.attributes.position, sides = { l: [], r: [] }, v = V();
    for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); m.applyBoneTransform ? m.applyBoneTransform(i, v) : 0; const w = v.clone().applyMatrix4(m.matrixWorld); (F.local(w).x > 0 ? sides.l : sides.r).push(w); }
    for (const k of ['l', 'r']) { const L = sides[k]; if (!L.length) continue; const c = new THREE.Box3().setFromPoints(L).getCenter(V()); const sx = k === 'l' ? 1 : -1;
      const cup = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), lm); cup.scale.set(0.022, 0.036, 0.03); cup.castShadow = true;
      cup.userData.noClip = true;   /* 16 Dec: intended overlap - the padded ear cup is pressed over the ear; its hidden inner half sits under the skin and is never seen */
      const w = c.clone().addScaledVector(F.right, sx * -0.006); cup.position.copy(w.applyMatrix4(inv));
      const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F.right, F.up, F.fwd)); cup.quaternion.copy(H.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(q)); H.add(cup);
      } }
  // goggle strap band on the helmet, sloping down to the back

  return { shell, F };
}

// goggles on the Head bone: two lens cups, brass rims, strap. up=1 -> pushed up on the forehead, 0 -> over the eyes
export function goggles(p) {
  const H = p.B.Head, F = headFrame(p), g = new THREE.Group(); H.add(g);
  const brass = new THREE.MeshPhysicalMaterial({ color: 0xb08a4a, metalness: 0.85, roughness: 0.3, clearcoat: 0.6 });
  const lensM = new THREE.MeshPhysicalMaterial({ color: 0x8fa6ae, roughness: 0.04, metalness: 0.3, transparent: true, opacity: 0.55, clearcoat: 1, depthWrite: false });
  const padM = leatherMat('#2a1a10');
  const half = F.eyeSep / 2;
  const inner = new THREE.Group(); g.add(inner);
  const lenses = [];
  for (const s of [-1, 1]) {
    const cup = new THREE.Group(); cup.position.set(s * half, 0, 0.018); inner.add(cup);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.0235, 0.0026, 12, 40), brass); rim.position.z = 0.003; cup.add(rim);
    const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.0245, 0.029, 0.022, 32, 1, false), padM); pad.rotation.x = Math.PI / 2; pad.position.z = -0.009; cup.add(pad);
    const lens = new THREE.Mesh(new THREE.SphereGeometry(0.0235, 32, 16, 0, Math.PI * 2, 0, 0.5), lensM.clone()); lens.rotation.x = Math.PI / 2; lens.scale.set(1, 0.35, 1); lens.position.z = 0.0028; cup.add(lens); lenses.push(lens);
  }
  const bridge = new THREE.Mesh(new THREE.TorusGeometry(0.009, 0.0025, 8, 16, Math.PI), brass); bridge.position.set(0, -0.002, 0.016); inner.add(bridge);

  // world placement -> Head-local
  const place = (k) => { // k=1 forehead, 0 eyes
    const pos = F.E.clone().addScaledVector(F.up, 0.068 * k + 0.002).addScaledVector(F.fwd, 0.008 - 0.002 * k);
    H.updateMatrixWorld(true); const inv = H.matrixWorld.clone().invert(); g.position.copy(pos.clone().applyMatrix4(inv));
    const m = new THREE.Matrix4().makeBasis(F.right, F.up.clone().applyAxisAngle(F.right, -0.25 * k), F.fwd.clone().applyAxisAngle(F.right, -0.25 * k));
    const q = new THREE.Quaternion().setFromRotationMatrix(m); const hq = H.getWorldQuaternion(new THREE.Quaternion()).invert(); g.quaternion.copy(hq.multiply(q));
  };
  // freeze the two placements (in the creation pose the head-local frames are what we want)
  place(1); const P1 = g.position.clone(), Q1 = g.quaternion.clone(); place(0); const P0 = g.position.clone(), Q0 = g.quaternion.clone();
  const strap = (y0, y1) => { const sc = skinCurve(p, a => { const aa = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))); return y0 - (y0 - y1) * Math.max(0, (aa - 0.6) / 2.5); }, { from: 0.5, to: 2 * Math.PI - 0.5, steps: 60, off: 0.0175, centre: [0, -0.08], out3d: [0, -0.01, -0.08], win: 0.1 });
    const st = new THREE.Mesh(new THREE.TubeGeometry(sc, 120, 0.006, 8, false), QS_DBG ? std(0xff0000) : leatherMat('#24160c')); st.castShadow = true; st.userData.conform = 1; H.add(st); return st; };
  const sUp = strap(0.066, 0.016), sDown = strap(0.004, 0.0);
  g.set = k => { g.position.lerpVectors(P0, P1, k); g.quaternion.slerpQuaternions(Q0, Q1, k); sUp.visible = k > 0.5; sDown.visible = k <= 0.5; };
  // castor-oil splats on the lenses
  const r = rng(21); const oilTex = canvasTex(128, 128, (x, w, h) => { x.clearRect(0, 0, w, h); for (let i = 0; i < 26; i++) { const px = r() * w, py = r() * h, rad = 4 + r() * 18; const gr = x.createRadialGradient(px, py, 0, px, py, rad);
    gr.addColorStop(0, 'rgba(70,45,10,0.95)'); gr.addColorStop(0.6, 'rgba(110,75,20,0.7)'); gr.addColorStop(1, 'rgba(110,75,20,0)'); x.fillStyle = gr; x.fillRect(px - rad, py - rad, rad * 2, rad * 2);
    x.strokeStyle = 'rgba(80,50,10,0.6)'; x.lineWidth = 2 + r() * 3; x.beginPath(); x.moveTo(px, py); x.lineTo(px - 10 - r() * 30, py + (r() - 0.5) * 8); x.stroke(); } });
  const oils = lenses.map(l => { const o = new THREE.Mesh(new THREE.CircleGeometry(0.0232, 32), new THREE.MeshPhysicalMaterial({ map: oilTex, transparent: true, opacity: 0, roughness: 0.1, clearcoat: 1, depthWrite: false })); o.position.copy(l.position); o.position.z += 0.0085; l.parent.add(o); return o; });
  g.oil = k => { for (const o of oils) o.material.opacity = k; };
  inner.traverse(o => { if (o.isMesh && o !== bridge && !lenses.includes(o)) o.userData.conform = 1; });
  g.set(1); g.lenses = lenses; g.F = F;
  return g;
}

// silk scarf: tube around the real neck + knot + a tail that flutters in the slipstream
export function silkScarf(p) {
  const mat = silkMat();
  const pick = l => l.y < -0.125 && l.y > -0.19 && Math.hypot(l.x, l.z + 0.035) < 0.085;
  const bulge = l => { const a = Math.atan2(l.x, l.z); return 0.006 + 0.004 * Math.sin(a * 4 + l.y * 30); };
  // 16 Dec: clean ring OUTSIDE the neck: per angle, the widest skin radius in a 4 cm band, + tube radius + 3 mm; low-frequency folds only
  const R0 = 0.013, body = bodyMesh(p), F0 = headFrame(p), bpa = body.geometry.attributes.position, vv = V(), LL = [];
  for (let i = 0; i < bpa.count; i++) { vv.fromBufferAttribute(bpa, i); body.applyBoneTransform(i, vv); vv.applyMatrix4(body.matrixWorld); const l = F0.local(vv); if (l.y < -0.09 && l.y > -0.2 && Math.hypot(l.x, l.z + 0.035) < 0.11) LL.push(l); }
  const NA = 72, yAt = a => -0.14 - 0.008 * Math.cos(a), rad = new Array(NA).fill(0);
  for (const l of LL) { const a = Math.atan2(l.x, l.z + 0.035); for (let k = 0; k < NA; k++) { const ak = k / NA * Math.PI * 2; const d = Math.abs(Math.atan2(Math.sin(a - ak), Math.cos(a - ak))); if (d > 0.09 || Math.abs(l.y - yAt(ak)) > 0.022) continue; rad[k] = Math.max(rad[k], Math.hypot(l.x, l.z + 0.035)); } }
  for (let k = 0; k < NA; k++) if (!rad[k]) { let a = 1, b = 1; while (!rad[(k - a + NA) % NA] && a < NA) a++; while (!rad[(k + b) % NA] && b < NA) b++; rad[k] = Math.max(rad[(k - a + NA) % NA], rad[(k + b) % NA]); }
  const rs = rad.map((_, k) => { let m = 0; for (let d = -4; d <= 4; d++) m = Math.max(m, rad[(k + d + NA) % NA]); return m; });
  const rsm = rs.map((_, k) => { let t = 0; for (let d = -3; d <= 3; d++) t += rs[(k + d + NA) % NA]; return t / 7; });
  const Nn = p.B.Neck1; Nn.updateMatrixWorld(true); const invN = Nn.matrixWorld.clone().invert();
  const ring = rsm.map((r, k) => { const a = k / NA * Math.PI * 2, rr = Math.max(r, rs[k]) + R0 * 0.6 + 0.003; const lx = Math.sin(a) * rr, lz = Math.cos(a) * rr - 0.035, ly = yAt(a);
    return F0.E.clone().addScaledVector(F0.right, lx).addScaledVector(F0.up, ly).addScaledVector(F0.fwd, lz).applyMatrix4(invN); });
  const curve = new THREE.CatmullRomCurve3(ring, true);
  const tg = new THREE.TubeGeometry(curve, 160, R0, 16, true); { const P = tg.attributes.position, c = V(); // soft low-frequency folds
    for (let i = 0; i < P.count; i++) { const u = Math.floor(i / 17) / 160, j = i % 17; const pt = curve.getPointAt(u % 1); c.fromBufferAttribute(P, i).sub(pt); c.multiplyScalar(1 + 0.1 * Math.sin(u * Math.PI * 2 * 5 + j * 0.4) + 0.06 * Math.sin(u * Math.PI * 2 * 9)); { const dd = pt.clone().setY(0).normalize(), radl = c.dot(dd); c.addScaledVector(dd, radl * -0.45); } c.y *= 1.6; P.setXYZ(i, pt.x + c.x, pt.y + c.y, pt.z + c.z); } tg.computeVertexNormals(); }
  const tube = new THREE.Mesh(tg, mat); tube.castShadow = true; p.B.Neck1.add(tube);
  const F = headFrame(p), N = p.B.Neck1; N.updateMatrixWorld(true); const inv = N.matrixWorld.clone().invert();
  const knotW = F.E.clone().addScaledVector(F.up, -0.165).addScaledVector(F.fwd, 0.035).addScaledVector(F.right, 0.02);
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.018, 20, 14), mat); knot.scale.set(1.2, 1.0, 0.7); knot.position.copy(knotW.clone().applyMatrix4(inv)); knot.visible = false; N.add(knot);
  // tail: a ribbon in world space under a group we update every frame
  const SEG = 24, Lt = 0.8, Wt = 0.065;
  const geo = new THREE.PlaneGeometry(Wt, Lt, 2, SEG); geo.translate(0, -Lt / 2, 0);
  const tail = new THREE.Mesh(geo, mat); tail.castShadow = true; tail.frustumCulled = false;
  const base = geo.attributes.position.array.slice();
  tail.anchor = new THREE.Object3D(); tail.anchor.position.copy(F.E.clone().addScaledVector(F.up, -0.15).addScaledVector(F.fwd, -0.1).addScaledVector(F.right, -0.045).applyMatrix4(inv)); N.add(tail.anchor);
  // wind: world dir the tail streams towards (backwards from the plane), flutter amplitude
  tail.flutter = (t, windDir = V(0, 0, -1), amp = 1) => {
    const a = tail.anchor.getWorldPosition(V()); tail.position.copy(a);
    const d = windDir.clone().normalize(); const side = V().crossVectors(d, V(0, 1, 0)).normalize(); const up2 = V().crossVectors(side, d).normalize();
    const P = tail.geometry.attributes.position;
    for (let i = 0; i < P.count; i++) { const bx = base[i * 3], by = base[i * 3 + 1]; const s = -by / Lt;   // 0 at knot, 1 at tip
      const wave = Math.sin(t * 17 - s * 9) * 0.07 * s * amp + Math.sin(t * 29 - s * 15) * 0.02 * s * amp;
      const twist = Math.sin(t * 11 - s * 6) * 0.6 * s * amp;
      const w = V().addScaledVector(d, s * Lt).addScaledVector(up2, wave - 0.12 * s * s).addScaledVector(side, bx * Math.cos(twist)).addScaledVector(up2, bx * Math.sin(twist));
      P.setXYZ(i, w.x, w.y, w.z); }
    P.needsUpdate = true; tail.geometry.computeVertexNormals(); };
  return { tube, knot, tail, mat };
}

// neck irritation (no scarf): red blotchy skin decal on the neck where the collar rubs
export function rawNeck(p) {
  const tex = canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); const r = rng(5);
    for (let i = 0; i < 260; i++) { const px = r() * w, py = h * (0.35 + r() * 0.4), rad = 4 + r() * 22; const gr = x.createRadialGradient(px, py, 0, px, py, rad);
      gr.addColorStop(0, `rgba(${170 + r() * 50},${20 + r() * 30},${20 + r() * 20},${0.25 + r() * 0.35})`); gr.addColorStop(1, 'rgba(160,30,30,0)'); x.fillStyle = gr; x.fillRect(px - rad, py - rad, rad * 2, rad * 2); }
    for (let i = 0; i < 30; i++) { x.strokeStyle = `rgba(120,10,10,${0.3 + r() * 0.4})`; x.lineWidth = 1 + r() * 1.5; x.beginPath(); const px = r() * w, py = h * (0.45 + r() * 0.25); x.moveTo(px, py); x.lineTo(px + 10 + r() * 30, py + (r() - 0.5) * 6); x.stroke(); } }, [3, 1]);
  const mat = new THREE.MeshPhysicalMaterial({ map: tex, transparent: true, opacity: 0, roughness: 0.35, clearcoat: 0.3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 });
  const pick = l => l.y < -0.125 && l.y > -0.19 && Math.hypot(l.x, l.z + 0.035) < 0.09;
  const m = skinnedDecal(p, pick, 0.0012, mat); m.castShadow = false;
  m.set = k => { mat.opacity = k; };
  return m;
}

// a decal that is SKINNED with the body's own bones/weights (16 Dec): it bends with the neck exactly, so it can never sink in
export function skinnedDecal(p, pick, off, mat) {
  const body = bodyMesh(p), F = headFrame(p), g0 = body.geometry, pa = g0.attributes.position, na = g0.attributes.normal, si = g0.attributes.skinIndex, sw = g0.attributes.skinWeight;
  const v = V(), ok = new Uint8Array(pa.count); for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); v.applyMatrix4(body.matrixWorld); ok[i] = pick(F.local(v)) ? 1 : 0; }
  const ix = g0.index, map = new Map(), P = [], SI = [], SW = [], idx = [];
  const get = i => { if (!map.has(i)) { map.set(i, P.length / 3); P.push(pa.getX(i) + na.getX(i) * off, pa.getY(i) + na.getY(i) * off, pa.getZ(i) + na.getZ(i) * off); SI.push(si.getX(i), si.getY(i), si.getZ(i), si.getW(i)); SW.push(sw.getX(i), sw.getY(i), sw.getZ(i), sw.getW(i)); } return map.get(i); };
  for (let t = 0; t < ix.count; t += 3) { const a = ix.getX(t), b = ix.getX(t + 1), c = ix.getX(t + 2); if (ok[a] && ok[b] && ok[c]) idx.push(get(a), get(b), get(c)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(SI, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(SW, 4)); g.setIndex(idx); g.computeVertexNormals();
  if (g0.attributes.uv) { const uv = []; for (const [i] of [...map.entries()].sort((a, b) => a[1] - b[1])) { v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); v.applyMatrix4(body.matrixWorld); const l = F.local(v); uv.push(Math.atan2(l.x, l.z) / (Math.PI * 2) + 0.5, l.y * 4); } g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); }
  const m = new THREE.SkinnedMesh(g, mat); m.frustumCulled = false; body.parent.add(m); m.position.copy(body.position); m.quaternion.copy(body.quaternion); m.scale.copy(body.scale); m.bind(body.skeleton, body.bindMatrix);
  return m;
}
