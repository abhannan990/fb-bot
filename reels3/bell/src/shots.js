// THE BELL (17 Dec 2026): 2D "drawn" look = real MakeHuman people + flat cel materials (2 tones) + ink lines from a normal pass.
// ?pass=flat (colour) | normal (for lines) ; ?shot=couple
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { V, cam, place } from './anim.js';

await loadCast(['real_dad', 'real_mom']);
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'flat';
export const DURATION = 2;
export const CAPTIONS = [], LABELS = [], FADES = [];

const GRAD = (() => { const g = new THREE.DataTexture(new Uint8Array([120, 120, 120, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
const GRADC = (() => { const g = new THREE.DataTexture(new Uint8Array([200, 200, 200, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
const curl = (p, a, ax = (QS.get('cax') || 'x')) => { for (const k of ['LeftHandFinger1', 'RightHandFinger1', 'LeftFingerBase', 'RightFingerBase']) { const b = p.B[k]; if (b) b.rotation[ax] += (/Left/.test(k) ? 1 : -1) * a * (QS.has('cneg') ? -1 : 1) * (/Base/.test(k) ? 0.3 : 1); } };
const GRADS = (() => { const g = new THREE.DataTexture(new Uint8Array([185, 185, 185, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
const toon = (c, o = {}) => new THREE.MeshToonMaterial({ color: new THREE.Color(c), gradientMap: GRAD, ...o });
// average colour of a texture (for flat fills)
function avgCol(tex) { const img = tex && tex.image; if (!img) return null; const cv = document.createElement('canvas'); cv.width = cv.height = 16; const x = cv.getContext('2d'); x.drawImage(img, 0, 0, 16, 16);
  const d = x.getImageData(0, 0, 16, 16).data; let r = 0, g = 0, b = 0, n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
  return n ? new THREE.Color(r / n / 255, g / n / 255, b / n / 255).convertSRGBToLinear() : null; }

// smooth vertex normals (merge UV seams by position, then Laplacian passes) so cel bands follow big shapes, not cloth noise
function smoothNormals(geo, iters) { const P = geo.attributes.position, N = geo.attributes.normal, idx = geo.index; if (!N || !idx) return; const n = P.count;
  const key = new Map(), rep = new Int32Array(n); for (let i = 0; i < n; i++) { const k = `${P.getX(i).toFixed(4)},${P.getY(i).toFixed(4)},${P.getZ(i).toFixed(4)}`; if (!key.has(k)) key.set(k, i); rep[i] = key.get(k); }
  let nx = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const r = rep[i]; nx[r * 3] += N.getX(i); nx[r * 3 + 1] += N.getY(i); nx[r * 3 + 2] += N.getZ(i); }
  const nb = Array.from({ length: n }, () => []); const I = idx.array; for (let t = 0; t < I.length; t += 3) { const a = rep[I[t]], b = rep[I[t + 1]], c = rep[I[t + 2]]; nb[a].push(b, c); nb[b].push(a, c); nb[c].push(a, b); }
  for (let it = 0; it < iters; it++) { const o = new Float32Array(n * 3); for (let i = 0; i < n; i++) { if (rep[i] !== i) continue; let x = nx[i * 3], y = nx[i * 3 + 1], z = nx[i * 3 + 2]; for (const j of nb[i]) { x += nx[j * 3] * 0.5; y += nx[j * 3 + 1] * 0.5; z += nx[j * 3 + 2] * 0.5; } const l = Math.hypot(x, y, z) || 1; o[i * 3] = x / l; o[i * 3 + 1] = y / l; o[i * 3 + 2] = z / l; } nx = o; }
  for (let i = 0; i < n; i++) { const r = rep[i]; N.setXYZ(i, nx[r * 3], nx[r * 3 + 1], nx[r * 3 + 2]); } N.needsUpdate = true; }
// flat cel version of a MakeHuman person. cols: {skin, hair, cloth: [regex, colour] list}
function flatten(p, cols) {
  p.root.traverse(o => { if (!o.isMesh || !o.material) return; const m = o.material, n = (o.name + ' ' + m.name).toLowerCase(); o.userData.mname = m.name;
    if (/eye(?!brow|lash)|iris|cornea/.test(n) && !/brow|lash/.test(n)) { o.material = new THREE.MeshBasicMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, alphaTest: m.alphaTest || 0 }); return; }
    if (/brow|lash/.test(n)) { o.material = new THREE.MeshBasicMaterial({ color: /brow/.test(n) ? (cols.brow || 0x1e1410) : 0x1a1210, map: m.map, alphaTest: /brow/.test(n) ? 0.12 : 0.3 }); return; }
    if (/teeth|tongue/.test(n)) { o.material = toon(/teeth/.test(n) ? 0xe8e2d8 : 0xa0504a); return; }
    if (/\.(body|ears)$/.test(m.name) || /body|ears/.test(n) && !/suit|dress/.test(n)) { smoothNormals(o.geometry, 6); o.material = toon(cols.skin, { gradientMap: GRADS }); return; }
    if (/lips/.test(n)) { o.material = toon(cols.lips || cols.skin); return; }
    if (o.userData.hair || /short0|long0|bob0|ponytail|braid|afro|hair/.test(n)) { o.material = toon(cols.hair, { map: m.map, alphaTest: 0.45, side: THREE.DoubleSide }); o.material.color = new THREE.Color(cols.hair); return; }
    if (/suit|shirt|pant|dress|jacket/.test(n)) smoothNormals(o.geometry, 30);
    for (const [re, c] of cols.cloth) if (re.test(n)) { o.material = toon(c, { alphaTest: m.alphaTest || 0, gradientMap: /suit|shirt|pant|dress|jacket/.test(n) ? GRADC : GRAD }); return; }
    if (!o.name) return;
    const a = avgCol(m.map); o.material = toon(a || (m.color ? m.color : 0x888888), { alphaTest: m.alphaTest || 0 }); });
  // own eye spheres: white, iris, pupil (flat)
  for (const eg of (p.B.Head.userData.eyes || [])) eg.children.forEach((m, k) => { m.material = new THREE.MeshBasicMaterial({ color: [0xeae4dc, cols.iris || 0x4a3626, 0x141010][k] ?? 0x141010 }); });
}

// uniform details fitted by raycasting onto the posed body/jacket, then parented to the chest/hip bone (moves with the actor)
function grid(G, mat) { const P = [], I = [], R = G.length, C = G[0].length; for (const row of G) for (const v of row) P.push(v ? v.x : 0, v ? v.y : 0, v ? v.z : 0);
  for (let i = 0; i < R - 1; i++) for (let j = 0; j < C - 1; j++) { const a = i * C + j, b = a + 1, c = a + C, d = c + 1; if ([G[i][j], G[i][j + 1], G[i + 1][j], G[i + 1][j + 1]].some(v => !v)) continue; I.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.userData.noClip = true; return m; }
function uniform(p, scene) {
  p.root.updateMatrixWorld(true); let body = null, jacket = null; p.root.traverse(o => { if (!o.isSkinnedMesh) return; const mn = o.userData.mname || ''; if (/\.body$/.test(mn)) body = o; if (/suit/i.test(mn)) jacket = o; }); console.log('UNI', !!body, !!jacket);
  const q = p.root.getWorldQuaternion(new THREE.Quaternion()), F = V(0, 0, 1).applyQuaternion(q), X = V(1, 0, 0).applyQuaternion(q);
  const nk = p.B.Neck.getWorldPosition(V()), hip = p.B.LowerBack.getWorldPosition(V()), rc = new THREE.Raycaster();
  const hitF = (dx, y, mesh, off) => { const o = nk.clone().addScaledVector(X, dx); o.y = y; rc.set(o.clone().addScaledVector(F, 0.6), F.clone().negate()); const h = rc.intersectObject(mesh, false)[0]; return h ? h.point.addScaledVector(F, off) : null; };
  const out = new THREE.Group();
  // khaki shirt in the V + dark olive tie
  const S = [], T = []; for (let i = 0; i <= 11; i++) { const y = nk.y - 0.02 - i * 0.017; const rs = [], rt = []; for (let j = -8; j <= 8; j++) rs.push(hitF(j * 0.012, y, body, 0.004)); for (let j = -2; j <= 2; j++) { const w = 0.011 + Math.min(i, 12) * 0.0012; rt.push(hitF(j / 2 * w, y, body, 0.007)); } S.push(rs); T.push(rt); }
  out.add(grid(S, toon(0xa89a6e, { side: THREE.DoubleSide })), grid(T, toon(0x4a4530, { side: THREE.DoubleSide })));
  // tie knot
  const kn = hitF(0, nk.y - 0.035, body, 0.012); if (kn) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.016, 12, 8), toon(0x4a4530)); k.scale.set(1, 0.9, 0.6); k.position.copy(kn); out.add(k); }
  // brass buttons down the closed front + pocket flaps
  for (let i = 0; i < 4; i++) { const b = hitF(0.004, nk.y - 0.3 - i * 0.085, jacket, 0.003); if (!b) continue; const m = new THREE.Mesh(new THREE.SphereGeometry(0.009, 12, 8), toon(0xc9a24a)); m.scale.z = 0.5; m.position.copy(b); m.quaternion.copy(q); out.add(m); }
  for (const sx of [-1, 1]) { const R = []; for (let i = 0; i <= 3; i++) { const row = []; for (let j = 0; j <= 5; j++) row.push(hitF(sx * (0.055 + j * 0.013), nk.y - 0.17 - i * 0.012 - (j === 0 || j === 6 ? 0 : 0), jacket, 0.004)); R.push(row); } out.add(grid(R, toon(0x5e5d3b, { side: THREE.DoubleSide }))); }
  // gold collar pins
  for (const sx of [-1, 1]) { const b = hitF(sx * 0.075, nk.y - 0.07, jacket, 0.004); if (b) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.003, 16), toon(0xd8b050)); m.position.copy(b); m.quaternion.setFromUnitVectors(V(0, 1, 0), F); out.add(m); } }
  // brown leather belt with brass buckle (ring around the jacket at the waist)
  const by = hip.y + 0.02, ring = [[], []]; const ctr = hip.clone();
  for (let k = 0; k <= 36; k++) { const a = -1.75 + k / 36 * 3.5, d = X.clone().multiplyScalar(Math.sin(a)).addScaledVector(F, Math.cos(a));
    for (let r = 0; r < 2; r++) { const o = ctr.clone().addScaledVector(d, 0.6); o.y = by + (r ? 0.045 : 0); rc.set(o, d.clone().negate()); const hs = rc.intersectObject(jacket, false).concat(rc.intersectObject(body, false)).filter(h => { const v = h.point.clone().sub(ctr); v.y = 0; return v.length() < 0.27; }).sort((a, b) => a.distance - b.distance); const h = hs[0]; ring[r].push(h ? h.point.addScaledVector(d, 0.006) : null); } }
  out.add(grid(ring, toon(0x5a3a22, { side: THREE.DoubleSide })));
  const bk = hitF(0, by + 0.022, jacket, 0.01); if (bk) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.045, 0.008), toon(0xc9a24a)); m.position.copy(bk); m.quaternion.copy(q); out.add(m); }
  scene.add(out); out.updateMatrixWorld(true); p.B.Spine1.attach(out); return out;
}

function stoneTex(base, rep) { const N = 512, cv = document.createElement('canvas'); cv.width = cv.height = N; const x = cv.getContext('2d'); x.fillStyle = base; x.fillRect(0, 0, N, N);
  let sd = 5; const r = () => (sd = (sd * 16807) % 2147483647) / 2147483647; x.strokeStyle = 'rgba(30,26,24,0.55)'; x.lineWidth = 2.2;
  for (let row = 0; row < 8; row++) { const y = row * 64; x.beginPath(); x.moveTo(0, y); x.lineTo(N, y); x.stroke(); let xx = (row % 2) * 48; while (xx < N) { const w = 70 + r() * 60; x.beginPath(); x.moveTo(xx, y); x.lineTo(xx, y + 64); x.stroke(); xx += w; } }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; }
function church(scene) {
  const G = new THREE.Group(); scene.add(G);
  const box = (w, h, d, c, x, y, z, o = {}) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), toon(c, o)); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; G.add(b); return b; };
  box(14, 0.1, 18, 0x6b4a34, 0, -0.05, 0);                        // wooden floor
  box(2.2, 0.02, 14, 0x7a2a2a, 0, 0.01, 2);                       // red aisle carpet
  box(14, 9, 0.3, 0xffffff, 0, 4.5, -4.2, { map: stoneTex('#6f6e6a', [5, 3.5]) });                        // back wall (stone)
  for (const s of [-1, 1]) box(0.3, 9, 18, 0xffffff, s * 6.5, 4.5, 0, { map: stoneTex('#67665f', [6, 3.5]) });
  // stone pillars + arches on the back wall
  for (const s of [-1, 1]) { box(0.6, 6, 0.6, 0x77766f, s * 2.6, 3, -3.9); }
  // tall arched window behind the altar (glowing glass, lead bars)
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 3.6), new THREE.MeshBasicMaterial({ color: 0xf3e3b8 })); win.position.set(0, 3.0, -4.04); G.add(win);
  const arch = new THREE.Mesh(new THREE.CircleGeometry(0.8, 32, 0, Math.PI), new THREE.MeshBasicMaterial({ color: 0xf3e3b8 })); arch.position.set(0, 4.8, -4.04); G.add(arch);
  for (let i = -1; i <= 1; i++) box(0.04, 4.4, 0.02, 0x3a3028, i * 0.4, 3.2, -4.02);
  for (let j = 0; j < 6; j++) box(1.6, 0.04, 0.02, 0x3a3028, 0, 1.4 + j * 0.65, -4.02);
  // altar: steps, table with white cloth, cross, candles
  box(5, 0.18, 2.2, 0x8a7d66, 0, 0.09, -2.9); box(3.6, 0.18, 1.4, 0x8a7d66, 0, 0.27, -3.2);
  box(2.0, 0.95, 0.8, 0x5a3c28, 0, 0.83, -3.3); box(2.1, 0.05, 0.9, 0xf2efe8, 0, 1.32, -3.3); box(2.1, 0.5, 0.02, 0xf2efe8, 0, 1.08, -2.85);
  box(0.08, 0.7, 0.05, 0xc9a24a, 0, 1.7, -3.45); box(0.36, 0.07, 0.05, 0xc9a24a, 0, 1.85, -3.45);
  const flames = [];
  for (const s of [-1, 1]) { box(0.06, 1.4, 0.06, 0xc9a24a, s * 1.7, 0.7, -2.6); box(0.05, 0.22, 0.05, 0xf4f0e4, s * 1.7, 1.51, -2.6);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffd36a })); f.scale.y = 1.8; f.position.set(s * 1.7, 1.66, -2.6); G.add(f); flames.push(f);
    const L = new THREE.PointLight(0xffb45a, 2.5, 4, 1.5); L.position.set(s * 1.7, 1.7, -2.5); G.add(L);
    // white flowers on stands
    box(0.5, 0.9, 0.5, 0x6d5a44, s * 2.3, 0.45, -1.9); for (let k = 0; k < 16; k++) { const fl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.06, 2), toon(k % 3 ? 0xf6f2ea : 0xe9c9c9)); fl.position.set(s * 2.3 + Math.sin(k * 2.4) * 0.16, 0.98 + (k % 3) * 0.06, -1.9 + Math.cos(k * 2.4) * 0.16); G.add(fl); } }
  // pews both sides of the aisle
  for (let r = 0; r < 6; r++) for (const s of [-1, 1]) { const z = 0.4 + r * 1.25; box(3.6, 0.08, 0.45, 0x5a3a26, s * 3.0, 0.48, z); box(3.6, 0.6, 0.06, 0x5a3a26, s * 3.0, 0.8, z + 0.25); box(0.08, 0.95, 0.55, 0x4a2f1f, s * 1.2, 0.47, z + 0.05); }
  return { G, flames };
}

function s_couple({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [2.5, 5, -3], sun: 1.6 }); scene.traverse(o => { if (o.isMesh && o.material && o.material.isShadowMaterial) o.visible = false; }); scene.environment = null; scene.userData.sky.visible = false; scene.background = new THREE.Color(0x2a2420);
  scene.traverse(o => { if (o.isHemisphereLight) o.intensity = 0; if (o.isDirectionalLight && !o.castShadow) o.intensity = 0; });
  scene.userData.key.intensity = 1.5; scene.userData.key.castShadow = false; scene.userData.key.position.set(-2.5, 4, 3.5);
  const fill = new THREE.AmbientLight(0xd8dcef, 1.15); scene.add(fill);
  const ch = church(scene);
  const J = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.25], iris: 0x4a3a2a });
  const C = makeReal({ who: 'real_mom', height: 1.66, idle: [3.0, 0.22], iris: 0x5a6a4a });
  flatten(J, { skin: 0xd9a888, lips: 0xc08c7a, brow: 0x1c1410, hair: 0x2b2019, iris: 0x3a2a1e, cloth: [[/shoe/, 0x3a2a1e], [/pant|trous|jeans/, 0x5d5a3c], [/suit|shirt|jacket|sweater/, 0x6b6a45]] });
  flatten(C, { skin: 0xe8bfa4, lips: 0xc98078, brow: 0x3a2418, hair: 0x6a4428, iris: 0x4a5a3a, cloth: [[/shoe/, 0xf2eee6], [/./, 0xf4f1ea]] });
  // bride: long skirt + veil (flat white)
  const skirt = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.5, 1.02, 48, 1, true), toon(0xf4f1ea, { side: THREE.DoubleSide })); skirt.castShadow = true; C.root.add(skirt);
  const veil = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.34, 0.85, 32, 1, true, Math.PI * 0.62, Math.PI * 0.76), new THREE.MeshToonMaterial({ color: 0xffffff, gradientMap: GRAD, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }));
  scene.add(J.root, C.root);
  const bouquet = new THREE.Group(); scene.add(bouquet);
  for (let k = 0; k < 14; k++) { const a = k * 2.4, r = 0.03 + (k % 4) * 0.018; const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.03, 2), toon(k % 4 === 0 ? 0xe7b9b9 : 0xf7f3ea)); f.position.set(Math.cos(a) * r, (k % 3) * 0.012, Math.sin(a) * r); bouquet.add(f); }
  for (let k = 0; k < 6; k++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.08, 6), toon(0x5f7046)); l.position.set(Math.cos(k) * 0.08, -0.02, Math.sin(k) * 0.08); l.rotation.z = Math.cos(k) * 1.2; l.rotation.x = Math.sin(k) * 1.2; bouquet.add(l); }
  { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.012, 0.16, 8), toon(0x6f7d4c)); st.position.y = -0.1; bouquet.add(st); }
  J.root.position.set(-0.36, 0, -1.2); J.root.rotation.y = 0.95;
  C.root.position.set(0.36, 0, -1.2); C.root.rotation.y = -0.95;
  const c = cam(30); let done = false;
  return { scene, camera: c, update(t) {
    for (const p of [J, C]) { p.tick(t); p.useClip(null, 0, 1); }
    J.setPose({ ...RELAX, head: [0.1, 0.0, 0], neck: [0.05, 0, 0] }); J.setFace({ smile: 0.15, look: [0.0, -0.05] });
    C.setPose({ ...RELAX, head: [0.16, 0.0, 0.06], neck: [0.06, 0, 0] }); C.setFace({ smile: 0.3, look: [0.0, 0.0] });
    const bq = C.root.localToWorld(V(0, 0.98, 0.17)); C.reach('l', C.root.localToWorld(V(0.03, 0.97, 0.15))); C.reach('r', C.root.localToWorld(V(-0.03, 0.95, 0.15))); curl(C, 1.0); curl(J, 0.5); C.root.updateMatrixWorld(true); bouquet.position.copy(C.B.LeftHand.getWorldPosition(V()).add(C.B.RightHand.getWorldPosition(V())).multiplyScalar(0.5)).add(V(0, 0.03, 0.09)); bouquet.scale.setScalar(1.45);
    C.root.updateMatrixWorld(true);
    { const h = C.headPos(); veil.position.set(h.x, h.y - 0.36, h.z); veil.rotation.y = C.root.rotation.y; }
    if (!done) { done = true; const hp = C.headPos(); const loc = C.root.worldToLocal(hp.clone());
      skirt.position.set(0, 0.51, 0.0); skirt.scale.set(1, 1, 0.85);
      scene.add(veil); uniform(J, scene);
      if (PASS === 'normal') scene.traverse(o => { if (o.isMesh) { const m = o.material; o.material = new THREE.MeshNormalMaterial({ alphaTest: m.alphaTest || 0, map: m.alphaTest ? m.map : null, side: m.side }); if (o === veil) o.visible = false; } }); }
    const hj = J.headPos(), hc = C.headPos(), mid = hj.clone().add(hc).multiplyScalar(0.5);
    const CM = QS.get('cam') || 'two';
    if (CM === 'two') place(c, [mid.x + 0.12, mid.y - 0.05, mid.z + 1.75], [mid.x, mid.y - 0.3, mid.z]);
    if (CM === 'james') { const f = V(Math.sin(0.95), 0, Math.cos(0.95)); place(c, [hj.x + f.x * 0.9 + 0.25, hj.y - 0.05, hj.z + f.z * 0.9 + 0.2], [hj.x, hj.y - 0.12, hj.z]); }
    if (CM === 'clara') { const f = V(Math.sin(-0.95), 0, Math.cos(-0.95)); place(c, [hc.x + f.x * 0.85 - 0.25, hc.y - 0.02, hc.z + f.z * 0.85 + 0.2], [hc.x, hc.y - 0.12, hc.z]); }
    return PASS === 'normal' ? { raw: true, linear: true } : { exposure: 1.0, bloom: 0.15, night: 0, vig: 0.2 };
  } };
}
export const SHOTS = [{ start: 0, end: 2, build: s_couple, cuts: [] }];
export const BUILDERS = { s_couple };
