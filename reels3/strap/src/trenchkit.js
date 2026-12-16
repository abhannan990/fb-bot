// "The Helmet Strap That Could Break Your Neck" kit (15 Dec 2026): M1 steel helmet + chin strap fitted to the real
// MakeHuman soldier, a rainy night foxhole in Normandy (mud, sandbags, hedgerows), flares, shell blasts, wind lines,
// x-ray neck and the T-1 pressure-release buckle. Everything is code; materials get procedural grain/bump.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, glowTexture } from './textures.js';
import { headFrame } from './pilotkit.js';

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

// ---------------- M1 helmet + chin strap (on the Head bone) ----------------
const OD = '#4a4f30';
export function m1Helmet(p) {
  const F = headFrame(p), H = p.B.Head; H.updateMatrixWorld(true); const inv = H.matrixWorld.clone().invert();
  const toHead = w => w.clone().applyMatrix4(inv);
  const qHead = H.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F.right, F.up, F.fwd)));
  const W = l => F.E.clone().addScaledVector(F.right, l.x).addScaledVector(F.up, l.y).addScaledVector(F.fwd, l.z);
  // shell: lathe profile (unit), sides and back pulled lower like the real M1
  const prof = [[0, 1], [0.3, 0.975], [0.58, 0.885], [0.79, 0.72], [0.92, 0.5], [0.985, 0.25], [1.0, 0.05], [1.03, -0.03], [1.1, -0.085], [1.15, -0.11]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(prof, 72); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), rr = Math.hypot(x, z) || 1, sx = x / rr, cz = z / rr;
    const low = 1 - clamp(y / 0.9); P.setY(i, y - (0.3 * sx * sx + 0.12 * Math.max(0, -cz)) * low * 0.9); }
  g.computeVertexNormals();
  const col = noiseTex(31, OD, 0.16, 9000, 512, [2, 2]); const bump = noiseTex(32, '#808080', 0.7, 14000, 512, [3, 3], false, [0.6, 1.6]);
  const mat = new THREE.MeshStandardMaterial({ map: col, bumpMap: bump, bumpScale: 0.6, roughness: 0.82, metalness: 0.15, side: THREE.DoubleSide });
  const shell = new THREE.Mesh(g, mat); shell.castShadow = true; shell.receiveShadow = true;
  // rolled steel rim along the brim edge
  const rimPts = []; for (let k = 0; k <= 96; k++) { const a = k / 96 * Math.PI * 2, sx = Math.sin(a), cz = Math.cos(a); rimPts.push(V(sx * 1.15, -0.11 - (0.3 * sx * sx + 0.12 * Math.max(0, -cz)) * 0.9 * (1 + 0.11 / 0.9), cz * 1.15)); }
  const rim = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rimPts, true), 160, 0.012, 8, true), new THREE.MeshStandardMaterial({ color: 0x5a5a50, roughness: 0.45, metalness: 0.7 }));
  const helmet = new THREE.Group(); helmet.add(shell, rim);
  const S = [0.124, 0.108, 0.145]; shell.scale.set(...S); rim.scale.set(...S);
  // pivot group at the back of the brim so a blast can tip the helmet back
  const pivot = new THREE.Group(); const cW = W(V(0, 0.038, -0.022));
  const backW = W(V(0, 0.0, -0.17)); pivot.position.copy(toHead(backW)); pivot.quaternion.copy(qHead);
  helmet.position.copy(V(0, 0.03, -0.02 + 0.17)); helmet.rotation.x = -0.03; pivot.add(helmet); H.add(pivot);   // sits low, brim shading the brows
  // autoFitShell (16 Dec clipping test: the back of the shell sat 19 mm inside this actor's skull): grow the shell + rim
  // uniformly until every shell vertex clears the posed scalp by 4 mm
  { const bodyM = (() => { let b = null; p.root.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name)) b = o; }); return b; })();
    if (bodyM) { pivot.updateMatrixWorld(true); const c = shell.localToWorld(V()), pa = bodyM.geometry.attributes.position, sc = [], v = V();
      for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); bodyM.applyBoneTransform(i, v); v.applyMatrix4(bodyM.matrixWorld); if (v.distanceTo(c) < 0.2 && F.local(v).y > 0.03) sc.push(v.clone().sub(c)); }   // skull above the ears only (ears under the M1 sides are normal) }
      const sp = shell.geometry.attributes.position, w = V(), base = helmet.position.clone();
      const worst = () => { pivot.updateMatrixWorld(true); const c2 = shell.localToWorld(V()); let m = 0;
        for (let i = 0; i < sp.count; i += 2) { w.fromBufferAttribute(sp, i); shell.localToWorld(w); w.sub(c2); const r = w.length(), d = w.clone().divideScalar(r);
          for (const q0 of sc) { const q = q0.clone().add(c).sub(c2), rq = q.length(); if (q.dot(d) > rq * 0.995 && rq + 0.004 - r > m) m = rq + 0.004 - r; } } return m; };
      let shift = 0; for (; shift <= 0.04; shift += 0.004) { helmet.position.set(base.x, base.y + shift * 0.25, base.z - shift); if (worst() <= 0) break; }   // slide back (+ a little up) until the skull clears
      if (shift > 0.04) { helmet.position.copy(base); }
      helmet.userData.fit = shift; } }
  // ----- chin strap: projected onto the real skin of this head -----
  const body = (() => { let b = null; p.root.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name)) b = o; }); return b; })();
  const pa = body.geometry.attributes.position, skin = [], v = V();
  const jkI = body.morphTargetDictionary && body.morphTargetDictionary.jawOpen, jaw = [], JA = jkI !== undefined ? body.geometry.morphAttributes.position[jkI] : null;
  for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i); body.applyBoneTransform(i, v); const w = v.clone().applyMatrix4(body.matrixWorld); const l = F.local(w); if (l.y < 0.04 && l.y > -0.16 && l.z > -0.06) { skin.push(l); if (JA && Math.abs(JA.getY(i)) + Math.abs(JA.getZ(i)) > 0.002) jaw.push(l); } }
  const C0 = V(0, -0.02, -0.01);
  const onSkin = (l, off = 0.004) => { let best = null, bd = 1e9; for (const s of skin) { const d = s.distanceToSquared(l); if (d < bd) { bd = d; best = s; } } const n = best.clone().sub(C0).normalize(); return best.clone().addScaledVector(n, off); };
  let chin = null; for (const s of skin) if (Math.abs(s.x) < 0.012 && s.y < -0.06 && s.y > -0.15 && (!chin || s.z > chin.z)) chin = s;   // chin TIP (most forward point below the mouth), not the throat
  const cy = chin ? chin.y : -0.1, cz = chin ? chin.z : 0.05;
  // 16 Dec fix (person: strap went INSIDE the cheek): every ribbon edge point is pushed out along its ray from the head
  // centre and clamped 3-6 mm above the nearby skin (vertices within 2.5 cm, ~10 deg cone)
  const SK = skin.map(s => { const d = s.clone().sub(C0), r = d.length(); return [d.divideScalar(r), r]; });
  // surface radius along the ray = the skin vertex closest to the ray (NOT the highest nearby one: that picked the ear and floated the strap)
  // project onto the local skin surface: mean of the 8 nearest skin vertices, pushed 4 mm out from the head centre (smooth, no snapping)
  const projK = (q, off = 0.004) => { const best = []; for (const s of skin) { const d = s.distanceToSquared(q); if (best.length < 8 || d < best[7][0]) { best.push([d, s]); best.sort((a, b) => a[0] - b[0]); if (best.length > 8) best.pop(); } }
    const m = V(); best.forEach(b => m.add(b[1])); m.multiplyScalar(1 / best.length); return m.addScaledVector(m.clone().sub(C0).normalize(), off); };
  const liftOut = q => projK(q);
  const pushOut = q => projK(q);
  const ribbon = (ptsL, width, m, snug = false) => { const curve = new THREE.CatmullRomCurve3(ptsL); const N = 80, pos = [], uv = [], idx = [];
    let C = []; for (let k = 0; k <= N; k++) { const c = curve.getPoint(k / N); C.push(snug ? liftOut(c) : c); }
    if (snug) for (let pass = 0; pass < 4; pass++) C = C.map((c, k) => (k === 0 || k === N) ? c : projK(C[k - 1].clone().add(C[k + 1]).add(c.clone().multiplyScalar(2)).multiplyScalar(0.25)));
    let A = [], Bv = [];
    for (let k = 0; k <= N; k++) { const c = C[k], tg = C[Math.min(N, k + 1)].clone().sub(C[Math.max(0, k - 1)]).normalize(), n = c.clone().sub(C0).normalize(), sd = V().crossVectors(tg, n).normalize();
      let a = c.clone().addScaledVector(sd, width / 2), b = c.clone().addScaledVector(sd, -width / 2); if (snug) { a = pushOut(a); b = pushOut(b); } A.push(a); Bv.push(b); }
    const sm = P => P.map((p, k) => (k === 0 || k === N) ? p : P[k - 1].clone().add(P[k + 1]).add(p.clone().multiplyScalar(2)).multiplyScalar(0.25));
    if (snug) for (let pass = 0; pass < 4; pass++) { A = sm(A); Bv = sm(Bv); }   // smooth both edges (no jagged outline)
    for (let k = 0; k <= N; k++) { const u = k / N, a = A[k], b = Bv[k];
      pos.push(a.x, a.y, a.z, b.x, b.y, b.z); uv.push(0, u * 8, 1, u * 8); if (k < N) { const o = k * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } }
    const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); gg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); gg.setIndex(idx); gg.computeVertexNormals();
    return new THREE.Mesh(gg, m); };
  const web = canvasTex(64, 256, (x, w, h) => { x.fillStyle = '#a89a6c'; x.fillRect(0, 0, w, h); for (let i = 0; i < h; i += 3) { x.fillStyle = `rgba(0,0,0,${0.08 + 0.06 * Math.sin(i)})`; x.fillRect(0, i, w, 1); } x.fillStyle = 'rgba(0,0,0,0.25)'; x.fillRect(0, 0, 5, h); x.fillRect(w - 5, 0, 5, h); }, [1, 1]);
  web.wrapT = THREE.RepeatWrapping;
  const webMat = new THREE.MeshStandardMaterial({ map: web, roughness: 0.9, side: THREE.DoubleSide, emissive: 0xffb060, emissiveIntensity: 0.1 });
  // world->head-frame-local helper for the ribbon (built in head-frame local metres, then placed under the Head bone)
  const frameGroup = new THREE.Group(); frameGroup.position.copy(toHead(F.E)); frameGroup.quaternion.copy(qHead); H.add(frameGroup);
  // route measured on the real face (16 Dec): helmet bale in front of the ear -> down the cheek -> over the jaw -> UNDER the chin
  // (chin tip ~y -0.10, chin underside ~y -0.125; the throat starts ~y -0.135 and the strap must never go there)
  // route measured on real_dad (chin tip y -0.10, z 0.022), shifted to THIS actor's chin tip (most forward jaw-moving vertex near the midline)
  // the chin underside = where the outer midline profile drops >1.8 cm in depth (chin -> throat); dad: y -0.13, z 0.012
  let cutY = null, cutZ = null, prevZ = null;
  for (let y = -0.06; y > -0.2; y -= 0.004) { let mz = null; for (const q of skin) if (Math.abs(q.x) < 0.007 && q.y <= y && q.y > y - 0.004 && (mz === null || q.z > mz)) mz = q.z;
    if (mz === null) continue; if (prevZ !== null && prevZ - mz > 0.018) { cutY = y; cutZ = prevZ; break; } prevZ = mz; }
  const dy = cutY !== null ? clamp(cutY + 0.13, -0.035, 0.035) : 0, dz = cutZ !== null ? clamp(cutZ - 0.012, -0.03, 0.03) : 0;
  const closed = []; const side = sx => [V(sx * 0.08, 0.014, -0.03), V(sx * 0.078, -0.015, -0.027), V(sx * 0.07, -0.05 + dy * 0.5, -0.014 + dz * 0.5), V(sx * 0.056, -0.084 + dy, -0.002 + dz), V(sx * 0.034, -0.104 + dy, 0.01 + dz)];
  const L = side(1), R = side(-1); const under = V(0, -0.117 + dy, 0.014 + dz);   // just behind the chin point, not on the throat
  closed.push(...L, under, ...R.reverse());
  const strapC = ribbon(closed, 0.017, webMat, true); frameGroup.add(strapC);
  const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.012, 0.005), new THREE.MeshStandardMaterial({ color: 0x9a9a88, metalness: 0.9, roughness: 0.3 }));
  buckle.position.copy(L[3].clone().lerp(L[4], 0.5)); buckle.visible = false; frameGroup.add(buckle);   // anchor only (a box here read as a spike)
  // open: both halves hang down beside the jaw, swinging a little
  const hang = sx => { const g2 = new THREE.Group(); const top = V(sx * 0.085, 0.014, -0.04);
    const pts = [top, V(sx * 0.087, -0.02, -0.046), V(sx * 0.089, -0.07, -0.04), V(sx * 0.088, -0.12, -0.035)];
    const r2 = ribbon(pts, 0.019, webMat); r2.geometry.translate(-top.x, -top.y, -top.z); g2.add(r2); g2.position.copy(top);
    const end = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.014, 0.018), buckle.material); end.position.copy(pts[3].clone().sub(top)); g2.add(end); return g2; };
  const hL = hang(1), hR = hang(-1); frameGroup.add(hL, hR);
  const api = { pivot, helmet, shell, strapC, buckle, hL, hR, webMat, F, frame: frameGroup, under,
    strap(isClosed) { strapC.visible = isClosed; hL.visible = hR.visible = !isClosed; },
    swing(t, amp = 1) { hL.rotation.x = Math.sin(t * 2.3) * 0.18 * amp; hR.rotation.x = Math.sin(t * 2.1 + 1) * 0.18 * amp; hL.rotation.z = Math.sin(t * 1.7) * 0.06 * amp; hR.rotation.z = -Math.sin(t * 1.9) * 0.06 * amp; },
    tip(k) { pivot.rotation.x = 0; helmet.rotation.x = -0.03 - 0.45 * k; },   // k 0..1 helmet torn back (front lifts)
    glow(k) { webMat.emissiveIntensity = 0.1 + k; } };
  api.strap(true); return api;
}

// ---------------- night foxhole world ----------------
export function foxholeWorld(scene, { flare = true } = {}) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x05070f); u.mid.value.set(0x0d1322); u.horizon.value.set(0x3a2418); u.floorC.value.set(0x0b0a08);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x5a6a90); h.groundColor.set(0x1a1410); h.intensity = 0.55; });
  const key = scene.userData.key; key.color.set(0x8aa2d8); key.intensity = 0.45; key.position.set(-6, 8, -10);   // cold moon rim from behind
  scene.children.filter(o => o.isDirectionalLight && o !== key).forEach(d => { d.color.set(0x6a80b0); d.intensity = 0.35; });
  scene.environmentIntensity = 0.25;
  scene.fog = new THREE.FogExp2(0x1c1a22, 0.016);
  const W = new THREE.Group(); scene.add(W);
  const mudC = noiseTex(41, '#33281d', 0.18, 9000, 512, [10, 10], true, [2, 9]), mudB = noiseTex(42, '#808080', 0.5, 9000, 512, [10, 10], false, [2, 7]);
  const mud = new THREE.MeshStandardMaterial({ map: mudC, bumpMap: mudB, bumpScale: 1.2, roughness: 0.5, metalness: 0.0 });   // wet = lower roughness, flare glints
  // ground with the hole (radius .55)
  const sh = new THREE.Shape(); sh.moveTo(-60, -60); sh.lineTo(60, -60); sh.lineTo(60, 60); sh.lineTo(-60, 60); sh.lineTo(-60, -60);
  const hole = new THREE.Path(); hole.absarc(0, 0, 0.55, 0, Math.PI * 2, true); sh.holes.push(hole);
  const gg = new THREE.ShapeGeometry(sh, 64); gg.rotateX(-Math.PI / 2);
  { const P = gg.attributes.position, uv = gg.attributes.uv, r = rng(5); for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), d = Math.hypot(x, z); uv.setXY(i, x / 50, z / 50);
      P.setY(i, d > 0.56 ? 0.25 * Math.exp(-((d - 0.85) ** 2) / 0.05) + 0.04 * Math.sin(x * 2.1) * Math.sin(z * 1.7) : 0); } gg.computeVertexNormals(); }
  const ground = new THREE.Mesh(gg, mud); ground.receiveShadow = true; W.add(ground);
  // denser ground grid near the hole: a lumpy dirt ring (parapet)
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.55, 2.2, 96, 24), mud); ring.rotation.x = -Math.PI / 2;
  { const P = ring.geometry.attributes.position, uv = ring.geometry.attributes.uv, r = rng(8); for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), d = Math.hypot(x, y), a = Math.atan2(y, x); uv.setXY(i, x / 2, y / 2);
      P.setZ(i, 0.28 * Math.exp(-((d - 0.88) ** 2) / 0.06) * (0.8 + 0.25 * Math.sin(a * 5) + 0.1 * Math.sin(a * 13)) + 0.02 * r() + 0.002); } ring.geometry.computeVertexNormals(); }
  ring.receiveShadow = true; ring.castShadow = true; W.add(ring);
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.5, 1.6, 48, 8, true), new THREE.MeshStandardMaterial({ map: mudC, bumpMap: mudB, bumpScale: 2.5, roughness: 0.8, side: THREE.BackSide, color: 0x9a8a78 }));
  { const P = wall.geometry.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), a = Math.atan2(z, x), k = 1 + 0.06 * Math.sin(a * 7 + y * 4) + 0.03 * Math.sin(a * 17); P.setX(i, x * k); P.setZ(i, z * k); } wall.geometry.computeVertexNormals(); }
  wall.position.y = -0.8; W.add(wall);
  // sandbags along the front arc (+z = enemy side)
  const burlap = canvasTex(128, 128, (x, w, h) => { x.fillStyle = '#a08a62'; x.fillRect(0, 0, w, h); for (let i = 0; i < w; i += 4) { x.fillStyle = 'rgba(0,0,0,0.18)'; x.fillRect(i, 0, 1, h); x.fillRect(0, i, w, 1); } const r = rng(3); for (let i = 0; i < 300; i++) { x.fillStyle = `rgba(30,20,10,${r() * 0.3})`; x.fillRect(r() * w, r() * h, 3 + r() * 8, 2 + r() * 6); } }, [3, 2]);
  const bagM = new THREE.MeshStandardMaterial({ map: burlap, roughness: 0.95, color: 0xe0cca4 });
  const bagG = new THREE.BoxGeometry(0.42, 0.13, 0.24, 12, 6, 8); { const P = bagG.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i) / 0.21, y = P.getY(i) / 0.065, z = P.getZ(i) / 0.12; const k = 1 - 0.22 * (x * x * x * x) ; P.setY(i, P.getY(i) * (0.55 + 0.45 * (1 - x * x * 0.6)) * (1 - 0.15 * z * z)); P.setZ(i, P.getZ(i) * k); } bagG.computeVertexNormals(); }
  const r = rng(12);
  for (let row = 0; row < 2; row++) for (let i = 0; i < 6 - row; i++) { const a = -0.9 + (i + row * 0.5) * 0.36, R = 0.95; const b = new THREE.Mesh(bagG, bagM);
    b.position.set(Math.sin(a) * R, 0.3 + row * 0.11, Math.cos(a) * R); b.rotation.y = a + Math.PI / 2 + (r() - 0.5) * 0.15; b.rotation.z = (r() - 0.5) * 0.08; b.castShadow = b.receiveShadow = true; W.add(b); }
  // M1 rifle resting on the bags
  const wood = new THREE.MeshStandardMaterial({ color: 0x5a3418, roughness: 0.45 }), steel = new THREE.MeshStandardMaterial({ color: 0x2a2c2e, roughness: 0.35, metalness: 0.85 });
  const rifle = new THREE.Group(); const stock = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.06, 0.8), wood); stock.position.z = -0.1; const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.6, 12), steel); barrel.rotation.x = Math.PI / 2; barrel.position.set(0, 0.03, 0.45);
  const rec = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.045, 0.25), steel); rec.position.set(0, 0.035, 0.12); rifle.add(stock, barrel, rec); rifle.position.set(-0.55, 0.5, 1.15); rifle.rotation.set(0.02, -0.5, 0.05); rifle.traverse(o => { o.castShadow = true; });   // (not added: camera orbits clip it)
  // hedgerows + broken trees (silhouettes against the fire glow)
  const hedgeM = new THREE.MeshStandardMaterial({ color: 0x11140e, roughness: 1 }); const sph = new THREE.IcosahedronGeometry(1, 2);
  const hedge = new THREE.InstancedMesh(sph, hedgeM, 260); const M = new THREE.Matrix4(), q = new THREE.Quaternion();
  for (let i = 0; i < 260; i++) { const row = i % 3, x = -45 + (i / 260) * 90 + (r() - 0.5) * 2, z = 22 + row * 14 + (r() - 0.5) * 3, s = 1.5 + r() * 2; M.compose(V(x, s * 0.6 - 0.3, z), q, V(s, s * (0.8 + r() * 0.5), s)); hedge.setMatrixAt(i, M); }
  W.add(hedge);
  for (let i = 0; i < 7; i++) { const t = new THREE.Group(); const h = 4 + r() * 5; const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.22, h, 7), hedgeM); tr.position.y = h / 2; t.add(tr);
    for (let k = 0; k < 4; k++) { const br = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.06, 1.5 + r() * 2, 5), hedgeM); br.position.y = h * (0.5 + r() * 0.45); br.rotation.z = (r() - 0.5) * 2.2; br.rotation.y = r() * 6; br.position.x = Math.sin(br.rotation.z) * -0.6; t.add(br); }
    t.position.set(-25 + r() * 50, 0, 16 + r() * 18); t.rotation.z = (r() - 0.5) * 0.25; W.add(t); }
  // flare: slow drifting parachute flare = the motivated key light (warm, flickering)
  const fl = new THREE.PointLight(0xffd9a0, 0, 80, 1.3); fl.castShadow = true; fl.shadow.mapSize.set(1024, 1024); fl.shadow.bias = -0.002; scene.add(fl);
  const flS = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,240,210,1)', 'rgba(255,170,80,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); flS.scale.setScalar(3); scene.add(flS);
  const flCore = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); flCore.scale.setScalar(0.6); scene.add(flCore);
  // rain streaks around the hole, lit by the flare
  const RN = 2600, rp = new Float32Array(RN * 6), rs = []; for (let i = 0; i < RN; i++) rs.push([(r() - 0.5) * 10, r() * 7, (r() - 0.5) * 10 + 1, 0.7 + r() * 0.6]);
  const rg = new THREE.BufferGeometry(); rg.setAttribute('position', new THREE.BufferAttribute(rp, 3));
  const rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xb8c6dc, transparent: true, opacity: 0.32, depthWrite: false, blending: THREE.AdditiveBlending })); rain.frustumCulled = false; scene.add(rain);
  // shell bursts: fireball + flash light + smoke
  const booms = []; const fireTex = glowTexture('rgba(255,220,150,1)', 'rgba(255,90,20,0)'), smokeTex = glowTexture('rgba(40,38,36,0.9)', 'rgba(40,38,36,0)');
  function boom(t0, pos, size = 1, light = 40) { const g = new THREE.Group(); scene.add(g);
    const fb = new THREE.Sprite(new THREE.SpriteMaterial({ map: fireTex, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true })); g.add(fb);
    const sm = []; for (let i = 0; i < 6; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: smokeTex, depthWrite: false, transparent: true })); g.add(s); sm.push([s, r(), r()]); }
    const L = new THREE.PointLight(0xff9a4a, 0, 60 * size, 1.2); g.add(L); g.position.copy(pos); booms.push({ t0, g, fb, sm, L, size, light }); return g; }
  function update(t) {
    const ft = t * 0.35 % 1; const fx = flare ? 1 : 0;
    fl.position.set(3.5 - ft * 1.2, 9 - ft * 2.5, 7); fl.intensity = fx * (60 + 14 * Math.sin(t * 23) * Math.sin(t * 9.7) + 8 * Math.sin(t * 41));
    flS.position.copy(fl.position); flCore.position.copy(fl.position); flS.visible = flCore.visible = !!fx; flS.scale.setScalar(2.6 + 0.3 * Math.sin(t * 19));
    for (let i = 0; i < RN; i++) { const [x, y0, z, sp] = rs[i]; const y = ((y0 - t * 9 * sp) % 7 + 7) % 7 - 1; rp.set([x, y, z, x + 0.01, y + 0.18, z + 0.004], i * 6); }
    rg.attributes.position.needsUpdate = true;
    for (const b of booms) { const a = t - b.t0, on = a > 0 && a < 4; b.g.visible = on; if (!on) { b.L.intensity = 0; continue; }
      const k = clamp(a / 0.25); b.fb.scale.setScalar(b.size * (1 + 5 * k)); b.fb.material.opacity = clamp(1 - (a - 0.1) / 1.3); b.fb.position.y = b.size * 1.2 * k;
      b.L.intensity = b.light * Math.exp(-a * 5) * (a > 0 ? 1 : 0); b.L.position.y = b.size;
      for (const [s, u1, u2] of b.sm) { const e = clamp(a / 3); s.position.set((u1 - 0.5) * b.size * 3 * e, b.size * (1 + 5 * e * (0.5 + u2)), (u2 - 0.5) * b.size * 2 * e); s.scale.setScalar(b.size * (2 + 5 * e)); s.material.opacity = 0.7 * clamp(a / 0.3) * (1 - e); } }
  }
  return { W, boom, update, flareLight: fl, rain };
}

// debris + shock shell for the close blast
export function blastFX(scene, pos, seed = 3) {
  const r = rng(seed), N = 90; const chunk = new THREE.DodecahedronGeometry(1, 0);
  const im = new THREE.InstancedMesh(chunk, new THREE.MeshStandardMaterial({ color: 0x2c2218, roughness: 0.9 }), N); im.frustumCulled = false; scene.add(im);
  const S = []; for (let i = 0; i < N; i++) { const a = r() * Math.PI * 2, e = 0.4 + r() * 1.0; S.push([V(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)).multiplyScalar(6 + r() * 10), 0.03 + r() * 0.12, V(r(), r(), r())]); }
  const shock = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { o: { value: 0 } },
    vertexShader: `varying vec3 n; varying vec3 vv; void main(){ n = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vv = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform float o; varying vec3 n; varying vec3 vv; void main(){ float f = pow(1.0-abs(dot(n,vv)), 3.0); gl_FragColor = vec4(vec3(1.0,0.85,0.65)*f, f*o); }` }));
  scene.add(shock); shock.position.copy(pos);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  return { update(a) { const on = a > 0; im.visible = on; shock.visible = false; if (!on) return;
      for (let i = 0; i < N; i++) { const [v0, s, rot] = S[i]; const p = pos.clone().addScaledVector(v0, a); p.y += -4.9 * a * a; p.y = Math.max(p.y, 0.02); Q.setFromEuler(new THREE.Euler(rot.x * a * 9, rot.y * a * 9, rot.z * a * 9)); M.compose(p, Q, V(s, s, s)); im.setMatrixAt(i, M); }
      im.instanceMatrix.needsUpdate = true; const R = 0.5 + a * 14; shock.scale.setScalar(R); shock.material.uniforms.o.value = clamp(1 - a / 1.1); } };
}

// wind lines: streaks rushing from +z toward a target, deflecting upward under a brim height
export function windLines(n = 70, seed = 5) {
  const r = rng(seed); const g = new THREE.CylinderGeometry(0.0007, 0.0007, 1, 4); g.rotateX(Math.PI / 2);
  const im = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: 0xd8ecff, transparent: true, opacity: 0.4, blending: THREE.AdditiveBlending, depthWrite: false }), n); im.frustumCulled = false;
  const S = [...Array(n)].map(() => [r(), (r() - 0.5) * 0.36, (r() - 0.5) * 0.3, 0.6 + r() * 0.8]); const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  im.update = (t, target, brimY, k = 1) => { for (let i = 0; i < n; i++) { const [ph, dx, dy, sp] = S[i]; const u = (t * 1.6 * sp + ph) % 1; const z = target.z + 1.4 - u * 1.8;
      const yb = target.y + dy, lift = z < target.z + 0.25 ? (target.z + 0.25 - z) * (yb < brimY ? 1.3 : 0.3) : 0;
      const p = V(target.x + dx, yb + lift, z); Q.setFromUnitVectors(V(0, 0, 1), V(0, lift > 0 ? (yb < brimY ? 0.8 : 0.25) : 0, -1).normalize()); M.compose(p, Q, V(1, 1, 0.06 + 0.1 * sp * k)); im.setMatrixAt(i, M); }
    im.instanceMatrix.needsUpdate = true; im.material.opacity = 0.4 * k; };
  return im;
}

// glowing cervical spine inside the neck (follows the Neck/Head bones each frame)
export function neckSpine(p) {
  const g = new THREE.Group(); const verts = [];
  const vm = new THREE.MeshStandardMaterial({ color: 0x2a221a, emissive: 0xffd9a0, emissiveIntensity: 0.6, roughness: 0.5 });
  // a real-looking cervical vertebra: round body in front, arch + spinous process pointing back, two side wings
  const vgeo = () => { const parts = [];
    const body = new THREE.CylinderGeometry(0.0105, 0.0115, 0.0085, 20); body.translate(0, 0, 0.006); parts.push(body);
    const arch = new THREE.TorusGeometry(0.0075, 0.0022, 8, 20, Math.PI); arch.rotateX(Math.PI / 2); arch.rotateY(Math.PI); arch.translate(0, 0, -0.001); parts.push(arch);
    const sp = new THREE.ConeGeometry(0.0035, 0.016, 10); sp.rotateX(-Math.PI / 2 - 0.35); sp.translate(0, -0.003, -0.016); parts.push(sp);
    for (const sx of [-1, 1]) { const tp = new THREE.CapsuleGeometry(0.0022, 0.008, 4, 8); tp.rotateZ(Math.PI / 2); tp.translate(sx * 0.0125, 0, 0.0); parts.push(tp); }
    return mergeGeometries(parts.map(x => x.toNonIndexed())); };
  const G1 = vgeo(); const dm = new THREE.MeshStandardMaterial({ color: 0x223040, emissive: 0x7fd0ff, emissiveIntensity: 0.35, transparent: true, opacity: 0.55 });
  for (let i = 0; i < 7; i++) { const v = new THREE.Mesh(G1, vm.clone()); g.add(v); verts.push(v);
    if (i < 6) { const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.0105, 0.0105, 0.0028, 20), dm); disc.position.set(0, -0.0068, 0.006); v.add(disc); } }
  g.update = (hurt = 0, t = 0) => { const a = (p.B.Head).getWorldPosition(V()), nb = (p.B.Neck || p.B.Neck1).getWorldPosition(V()); const b = nb.clone().lerp(a, -0.25);
    const q = p.B.Neck1.getWorldQuaternion(new THREE.Quaternion());
    verts.forEach((v, i) => { const u = i / 6; v.position.copy(a.clone().lerp(b, u)).add(V(0, 0, -0.01)); v.quaternion.copy(q); const red = hurt * (i < 3 ? 1 : 0.4) * (0.7 + 0.3 * Math.sin(t * 20));
      v.material.emissive.setRGB(1, Math.max(0.08, 0.85 - red * 0.8), Math.max(0.05, 0.63 - red * 0.6)); v.material.emissiveIntensity = 0.85; }); };
  return g;
}

// T-1 pressure-release buckle (ball stud + spring socket) for the macro shot
export function t1Buckle() {
  const g = new THREE.Group(); const chrome = new THREE.MeshStandardMaterial({ color: 0xc8ccd0, metalness: 1, roughness: 0.22 });
  const web = new THREE.MeshStandardMaterial({ color: 0x6f6646, roughness: 0.95, map: canvasTex(64, 256, (x, w, h) => { x.fillStyle = '#6f6646'; x.fillRect(0, 0, w, h); for (let i = 0; i < h; i += 3) { x.fillStyle = 'rgba(0,0,0,0.14)'; x.fillRect(0, i, w, 1); } }) });
  const left = new THREE.Group(), right = new THREE.Group(); g.add(left, right);
  const strapL = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.022, 0.003), web); strapL.position.x = -0.095; left.add(strapL);
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.026, 0.004), chrome); plate.position.x = -0.006; left.add(plate);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.008, 12), chrome); stem.rotation.z = Math.PI / 2; stem.position.x = 0.012; left.add(stem);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 24, 16), chrome); ball.position.x = 0.018; left.add(ball);
  for (const y of [-0.007, 0.007]) { const rv = new THREE.Mesh(new THREE.SphereGeometry(0.0022, 12, 8), chrome); rv.position.set(-0.014, y, 0.003); left.add(rv); }
  const strapR = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.022, 0.003), web); strapR.position.x = 0.105; right.add(strapR);
  const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.016, 24, 1, true), chrome); sock.rotation.z = Math.PI / 2; sock.position.x = 0.02; right.add(sock);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.0085, 0.0018, 10, 28), chrome); lip.rotation.y = Math.PI / 2; lip.position.x = 0.012; right.add(lip);
  const tab = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.024, 0.004), chrome); tab.position.x = 0.036; right.add(tab);
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  g.set = (pull, pop) => { const sep = pop > 0 ? 0.002 + pop * 0.016 : pull * 0.0012; left.position.x = -sep; right.position.x = sep; left.rotation.z = pop * 0.35; right.rotation.z = -pop * 0.3; };
  return g;
}

// dirt clods + mud spray raining down around a point after a close blast (a = seconds since the blast)
export function dirtRain(scene, centre, { n = 120, r = 1.2, seed = 6 } = {}) {
  const R = rng(seed); const im = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color: 0x6a5238, roughness: 0.8 }), n); im.frustumCulled = false; scene.add(im);
  const S = [...Array(n)].map(() => [(R() - 0.5) * 2 * r, (R() - 0.5) * 2 * r, 0.6 + R() * 2.0, 0.01 + R() * 0.026, R() * 0.7, V(R(), R(), R())]);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  return { update(a) { im.visible = a > 0; if (a <= 0) return; for (let i = 0; i < n; i++) { const [dx, dz, h0, s, delay, rot] = S[i]; const u = Math.max(0, a - delay); const y = centre.y + h0 - 4.9 * u * u - 1.5 * u;
      Q.setFromEuler(new THREE.Euler(rot.x * u * 8, rot.y * u * 8, 0)); M.compose(V(centre.x + dx, Math.max(y, centre.y - 0.6), centre.z + dz), Q, V(s, s * 0.8, s)); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true; } };
}
