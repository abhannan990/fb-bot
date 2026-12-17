// THE BELL (17 Dec 2026): 2D "drawn" look = real MakeHuman people + flat cel materials (2 tones) + ink lines from a normal pass.
// ?pass=flat (colour) | normal (for lines) ; ?shot=couple
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { V, cam, place } from './anim.js';

await loadCast(['real_dad', 'real_mom', 'real_grandpa', 'real_grandma', 'real_teen', 'real_girl']);
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'flat';
const SCN = QS.get('scene');
export const DURATION = SCN === 'bell1' ? 20 : QS.has('clip') ? 6 : 2;
export const CAPTIONS = [], LABELS = [], FADES = [];

const GRAD = (() => { const g = new THREE.DataTexture(new Uint8Array([120, 120, 120, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
const GRADC = (() => { const g = new THREE.DataTexture(new Uint8Array([200, 200, 200, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
// acting: ARKit face presets (MakeHuman has 22 targets; Left names drive both sides here)
export const EMO = {
  calm: {}, joy: { mouthSmileLeft: 0.75, eyeSquintLeft: 0.35, eyeSquintRight: 0.35, browOuterUpLeft: 0.2, browOuterUpRight: 0.2 },
  shock: { eyeWideLeft: 1, eyeWideRight: 1, jawOpen: 0.32, browInnerUp: 0.9, browOuterUpLeft: 0.8, browOuterUpRight: 0.8, mouthStretchLeft: 0.25 },
  fear: { eyeWideLeft: 0.7, eyeWideRight: 0.7, browInnerUp: 1, mouthStretchLeft: 0.7, mouthPressLeft: 0.3, jawOpen: 0.08, noseSneerLeft: 0.15, noseSneerRight: 0.15 },
  grief: { browInnerUp: 1, browDownLeft: 0.2, browDownRight: 0.2, mouthFrownLeft: 0.55, mouthRollLower: 0.12, mouthShrugUpper: 0.3, eyeSquintLeft: 0.45, eyeSquintRight: 0.45, eyeBlinkLeft: 0.3, eyeBlinkRight: 0.3 },
  resolve: { browDownLeft: 0.55, browDownRight: 0.55, mouthPressLeft: 0.6, eyeSquintLeft: 0.3, eyeSquintRight: 0.3, noseSneerLeft: 0.1, noseSneerRight: 0.1 } };
export const emoMix = (a, b, k) => { const o = {}; for (const n of new Set([...Object.keys(EMO[a]), ...Object.keys(EMO[b])])) o[n] = (EMO[a][n] || 0) * (1 - k) + (EMO[b][n] || 0) * k; return o; };
const curl = (p, a, ax = (QS.get('cax') || 'x')) => { for (const k of ['LeftHandFinger1', 'RightHandFinger1', 'LeftFingerBase', 'RightFingerBase']) { const b = p.B[k]; if (b) b.rotation[ax] += (/Left/.test(k) ? 1 : -1) * a * (QS.has('cneg') ? -1 : 1) * (/Base/.test(k) ? 0.3 : 1); } };
let _lace = null; const LACE = () => _lace || (_lace = (() => { const N = 512, cv = document.createElement('canvas'); cv.width = cv.height = N; const x = cv.getContext('2d'); x.fillStyle = '#f7f3ec'; x.fillRect(0, 0, N, N);
  x.strokeStyle = 'rgba(190,180,170,0.4)'; x.lineWidth = 2; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const cx = i * 64 + (j % 2) * 32 + 16, cy = j * 64 + 16; for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283; x.beginPath(); x.ellipse(cx + Math.cos(a) * 7, cy + Math.sin(a) * 7, 6, 3.5, a, 0, 6.283); x.stroke(); } x.beginPath(); x.arc(cx, cy, 2.5, 0, 6.3); x.stroke(); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(9, 9); return t; })());
const GRADS = (() => { const g = new THREE.DataTexture(new Uint8Array([185, 185, 185, 255, 255, 255, 255, 255]), 2, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true; return g; })();
const toon = (c, o = {}) => (QS.get('shade') === 'soft' ? (() => { const { gradientMap, ...r } = o; return new THREE.MeshPhongMaterial({ color: new THREE.Color(c), shininess: 18, specular: 0x222222, ...r }); })() : new THREE.MeshToonMaterial({ color: new THREE.Color(c), gradientMap: GRAD, ...o }));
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
  const SH = QS.get('shade') || 'flat';
  if (SH === 'real') { p.root.traverse(o => { if (!o.isMesh || !o.material) return; const m = o.material; o.userData.mname = m.name; const n = (o.name + ' ' + m.name).toLowerCase();
    if (m.map && /suit|shirt|pant|dress|jacket|shoe/.test(n)) { let c = null; for (const [re, cc] of cols.cloth) if (re.test(n)) { c = cc; break; } if (c === null) return;
      const img = m.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.2) contrast(0.7)'; x.drawImage(img, 0, 0); x.filter = 'none';
      x.globalCompositeOperation = 'multiply'; x.fillStyle = '#' + new THREE.Color(c).getHexString(); x.fillRect(0, 0, cv.width, cv.height);
      if (cols.lace) { x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.fillStyle = '#f2eee8'; x.fillRect(0, 0, cv.width, cv.height); }   // bride: plain ivory (no T-shirt print)
      if (cols.lace && /suit|dress|shirt/.test(n)) { x.globalCompositeOperation = 'source-over'; x.globalAlpha = 0.35; x.drawImage(LACE().image, 0, 0, cv.width, cv.height); }
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.map.flipY; tx.wrapS = m.map.wrapS; tx.wrapT = m.map.wrapT; o.material = m.clone(); o.material.map = tx; o.material.color = new THREE.Color(0xffffff); } });
    for (const eg of (p.B.Head.userData.eyes || [])) eg.children[1] && eg.children[1].material.color.set(cols.iris || 0x4a3626); return; }
  p.root.traverse(o => { if (!o.isMesh || !o.material) return; const m = o.material, n = (o.name + ' ' + m.name).toLowerCase(); o.userData.mname = m.name;
    if (/eye(?!brow|lash)|iris|cornea/.test(n) && !/brow|lash/.test(n)) { o.material = new THREE.MeshBasicMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, alphaTest: m.alphaTest || 0 }); return; }
    if (/brow|lash/.test(n)) { o.material = new THREE.MeshBasicMaterial({ color: /brow/.test(n) ? (cols.brow || 0x1e1410) : 0x1a1210, map: m.map, alphaTest: /brow/.test(n) ? 0.12 : 0.12 }); return; }
    if (/teeth|tongue/.test(n)) { o.material = toon(/teeth/.test(n) ? 0xe8e2d8 : 0xa0504a); return; }
    if (/\.(body|ears)$/.test(m.name) || /body|ears/.test(n) && !/suit|dress/.test(n)) { smoothNormals(o.geometry, 14); o.material = toon(cols.skin, { gradientMap: GRADS }); return; }
    if (/lips/.test(n)) { o.material = toon(cols.lips || cols.skin); return; }
    if (o.userData.hair || /short0|long0|bob0|ponytail|braid|afro|hair/.test(n)) { o.material = toon(cols.hair, { map: m.map, alphaTest: 0.45, side: THREE.DoubleSide }); o.material.color = new THREE.Color(cols.hair); return; }
    if (/suit|shirt|pant|dress|jacket/.test(n)) smoothNormals(o.geometry, 30);
    for (const [re, c] of cols.cloth) if (re.test(n)) { o.material = toon(c, { alphaTest: m.alphaTest || 0, gradientMap: /suit|shirt|pant|dress|jacket/.test(n) ? GRADC : GRAD }); if (cols.lace && /suit|dress/.test(n)) { o.material.map = LACE(); o.material.color.set(0xffffff); } return; }
    if (!o.name) return;
    const a = avgCol(m.map); o.material = toon(a || (m.color ? m.color : 0x888888), { alphaTest: m.alphaTest || 0 }); });
  // bold anime-style outline: inverted hull (back faces pushed out along the normal), shares skeleton + face morphs
  if (QS.has('hull')) { const TH = +(QS.get('hull') || 0.004); const list = []; p.root.traverse(o => { if (o.isSkinnedMesh && o.visible && !o.userData.hull && !/brow|lash|eye|teeth|tongue/i.test(o.name + (o.userData.mname || ''))) list.push(o); });
    for (const o of list) { const m = new THREE.MeshBasicMaterial({ color: 0x1c1418, side: THREE.BackSide, alphaTest: o.material.alphaTest || 0, map: o.material.alphaTest ? o.material.map : null });
      const th = /hair|short0|ponytail/i.test(o.name + (o.userData.mname || '')) ? TH * 0.6 : TH;
      m.onBeforeCompile = sd => { sd.vertexShader = sd.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n transformed += normalize(objectNormal) * ${th.toFixed(5)};`).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>'); };
      m.customProgramCacheKey = () => 'hull' + th;
      const h = new THREE.SkinnedMesh(o.geometry, m); h.bind(o.skeleton, o.bindMatrix); h.userData.hull = 1; h.frustumCulled = false; h.morphTargetInfluences = o.morphTargetInfluences; h.morphTargetDictionary = o.morphTargetDictionary;
      h.position.copy(o.position); h.quaternion.copy(o.quaternion); h.scale.copy(o.scale); o.parent.add(h); } }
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
  const S = [], T = []; for (let i = 0; i <= 11; i++) { const y = nk.y - 0.02 - i * 0.017; const rs = [], rt = []; for (let j = -6; j <= 6; j++) rs.push(hitF(j * 0.012, y, body, i < 4 ? 0.009 : 0.004)); for (let j = -2; j <= 2; j++) { const w = 0.011 + Math.min(i, 12) * 0.0012; rt.push(hitF(j / 2 * w, y, body, 0.007)); } S.push(rs); T.push(rt); }
  if (QS.get('shade') !== 'real') out.add(grid(S, toon(0xa89a6e, { side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 8 })), grid(T, toon(0x4a4530, { side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 })));
  // tie knot
  const kn = hitF(0, nk.y - 0.035, body, 0.012); if (kn && QS.get('shade') !== 'real') { const k = new THREE.Mesh(new THREE.SphereGeometry(0.016, 12, 8), toon(0x4a4530)); k.scale.set(1, 0.9, 0.6); k.position.copy(kn); out.add(k); }
  // brass buttons down the closed front + pocket flaps
  for (let i = 0; i < 4; i++) { const b = hitF(0.004, nk.y - 0.3 - i * 0.085, jacket, 0.003); if (!b) continue; const m = new THREE.Mesh(new THREE.SphereGeometry(0.009, 12, 8), toon(0xc9a24a)); m.scale.z = 0.5; m.position.copy(b); m.quaternion.copy(q); out.add(m); }
  for (const sx of [-1, 1]) { const R = []; for (let i = 0; i <= 3; i++) { const row = []; for (let j = 0; j <= 5; j++) row.push(hitF(sx * (0.055 + j * 0.013), nk.y - 0.17 - i * 0.012 - (j === 0 || j === 6 ? 0 : 0), jacket, 0.004)); R.push(row); } out.add(grid(R, toon(QS.get('shade') === 'real' ? 0x2c2e1c : 0x5e5d3b, { side: THREE.DoubleSide }))); }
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
// ---- painted textures (drawn in code) ----
function cvTex(w, h, draw, rep = [1, 1]) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const x = cv.getContext('2d'); draw(x, w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; }
let SD = 11; const rnd = () => (SD = (SD * 16807) % 2147483647) / 2147483647;
const planks = (base, rep) => cvTex(512, 512, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { x.fillStyle = `rgba(${rnd() > 0.5 ? '255,220,170' : '60,30,10'},0.08)`; x.fillRect(0, i * 64, w, 64); }
  x.strokeStyle = 'rgba(40,20,10,0.7)'; x.lineWidth = 3; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(0, i * 64); x.lineTo(w, i * 64); x.stroke(); let xx = rnd() * 200; while (xx < w) { x.beginPath(); x.moveTo(xx, i * 64); x.lineTo(xx, i * 64 + 64); x.stroke(); xx += 180 + rnd() * 200; } }
  x.strokeStyle = 'rgba(60,30,10,0.18)'; x.lineWidth = 1.5; for (let i = 0; i < 40; i++) { const y = rnd() * h; x.beginPath(); x.moveTo(rnd() * w, y); x.bezierCurveTo(rnd() * w, y + 6, rnd() * w, y - 6, rnd() * w, y + 2); x.stroke(); } }, rep);
const stone = (base, rep) => cvTex(512, 512, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h); x.strokeStyle = 'rgba(110,85,60,0.45)'; x.lineWidth = 2;
  for (let r = 0; r < 8; r++) { const y = r * 64; let xx = (r % 2) * 50; x.beginPath(); x.moveTo(0, y); x.lineTo(w, y); x.stroke(); while (xx < w) { const bw = 90 + rnd() * 50; x.fillStyle = `rgba(${rnd() > 0.5 ? '255,240,210' : '120,90,60'},${0.06 + rnd() * 0.06})`; x.fillRect(xx + 2, y + 2, bw - 4, 60); x.beginPath(); x.moveTo(xx, y); x.lineTo(xx, y + 64); x.stroke(); xx += bw; } } }, rep);
// stained glass: arched lancet with coloured panes + lead lines, saint-less (just a rising sun + flowers)
const glass = (seed, rose) => { SD = seed; return cvTex(256, rose ? 256 : 640, (x, w, h) => {
  const cols = ['#2f6fd0', '#e8b030', '#d23a3a', '#3fa860', '#8a4cc8', '#f2d36a', '#4cc0e0', '#e86a2a'];
  x.fillStyle = '#1a1410'; x.fillRect(0, 0, w, h);
  const pts = []; for (let i = 0; i < (rose ? 30 : 42); i++) pts.push([rnd() * w, rnd() * h]);
  const im = x.createImageData(w, h); const pc = pts.map(() => cols[Math.floor(rnd() * cols.length)]);
  const hex = c => [parseInt(c.slice(1, 3), 16), parseInt(c.slice(3, 5), 16), parseInt(c.slice(5, 7), 16)];
  for (let yy = 0; yy < h; yy++) for (let xx = 0; xx < w; xx++) { let b = 1e9, b2 = 1e9, bi = 0; for (let i = 0; i < pts.length; i++) { const d = (pts[i][0] - xx) ** 2 + (pts[i][1] - yy) ** 2; if (d < b) { b2 = b; b = d; bi = i; } else if (d < b2) b2 = d; }
    const edge = Math.sqrt(b2) - Math.sqrt(b) < 3; const c = hex(pc[bi]); const k = (yy * w + xx) * 4; const sh = 0.85 + 0.15 * Math.sin(xx * 0.05 + yy * 0.03);
    im.data[k] = edge ? 26 : c[0] * sh; im.data[k + 1] = edge ? 20 : c[1] * sh; im.data[k + 2] = edge ? 16 : c[2] * sh; im.data[k + 3] = 255; }
  x.putImageData(im, 0, 0);
  // central motif: white dove / sun disk
  x.fillStyle = '#fff4c8'; x.strokeStyle = '#1a1410'; x.lineWidth = 5; x.beginPath(); x.arc(w / 2, rose ? h / 2 : h * 0.35, w * 0.17, 0, 7); x.fill(); x.stroke();
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; x.beginPath(); x.moveTo(w / 2 + Math.cos(a) * w * 0.17, (rose ? h / 2 : h * 0.35) + Math.sin(a) * w * 0.17); x.lineTo(w / 2 + Math.cos(a) * w * 0.3, (rose ? h / 2 : h * 0.35) + Math.sin(a) * w * 0.3); x.stroke(); }
  x.lineWidth = 7; x.strokeRect(3, 3, w - 6, h - 6); }); };
function archShape(w, h) { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(-w / 2, h - w / 2); s.absarc(0, h - w / 2, w / 2, Math.PI, 0, true); s.lineTo(w / 2, 0); s.lineTo(-w / 2, 0); return s; }
function church(scene) {
  const G = new THREE.Group(); scene.add(G);
  const box = (w, h, d, c, x, y, z, o = {}) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), toon(c, o)); b.position.set(x, y, z); G.add(b); return b; };
  box(14, 0.1, 20, 0xffffff, 0, -0.05, 1, { map: planks('#a8743f', [4, 6]) });            // warm wooden floor
  box(2.0, 0.02, 14, 0xb8232b, 0, 0.01, 3); for (const s of [-1, 1]) box(0.08, 0.025, 14, 0xe0b040, s * 0.98, 0.012, 3);   // red carpet, gold edges
  box(14, 10, 0.3, 0xffffff, 0, 5, -4.2, { map: stone('#e2cfa6', [5, 4]) });               // cream stone walls
  for (const s of [-1, 1]) box(0.3, 10, 20, 0xffffff, s * 5.2, 5, 1, { map: stone('#dcc69c', [7, 4]) });
  // wooden roof beams + ceiling
  box(14, 0.2, 20, 0x6b4426, 0, 7.2, 1); for (let i = 0; i < 7; i++) { box(10.4, 0.35, 0.3, 0x5a361d, 0, 6.85, -3.6 + i * 2.6); }
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) box(0.45, 7, 0.45, 0xc9b285, s * 4.9, 3.5, -3.6 + i * 2.6);   // pillars
  // big lancet windows behind the altar + rose window
  for (const [xx, sd] of [[-1.3, 3], [1.3, 7], [0, 5]]) { const w = xx ? 0.9 : 1.2, h = xx ? 3.4 : 3.9; const m = new THREE.Mesh(new THREE.ShapeGeometry(archShape(w, h)), new THREE.MeshBasicMaterial({ map: glass(sd, false) }));
    const uv = m.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, (uv.getX(i) + w / 2) / w, uv.getY(i) / h); m.position.set(xx, 1.45, -4.04); G.add(m);
    const fr = new THREE.Mesh(new THREE.ShapeGeometry(archShape(w + 0.22, h + 0.11)), toon(0xb49a6e)); fr.position.set(xx, 1.39, -4.045); G.add(fr); }
  { const rose = new THREE.Mesh(new THREE.CircleGeometry(0.75, 48), new THREE.MeshBasicMaterial({ map: glass(9, true) })); rose.position.set(0, 6.55, -4.04); G.add(rose); const rr = new THREE.Mesh(new THREE.RingGeometry(0.75, 0.88, 48), toon(0xb49a6e)); rr.position.copy(rose.position); rr.position.z -= 0.001; G.add(rr); }
  // side windows (left/right walls)
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(new THREE.ShapeGeometry(archShape(0.8, 2.6)), new THREE.MeshBasicMaterial({ map: glass(20 + i * 3 + (s > 0 ? 1 : 0), false) })); const uv = m.geometry.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, (uv.getX(k) + 0.4) / 0.8, uv.getY(k) / 2.6);
    m.position.set(s * 5.04, 2.6, -2.3 + i * 2.6); m.rotation.y = -s * Math.PI / 2; G.add(m); }
  // sunbeams through the side windows (soft additive light shafts)
  const beams = [];
  for (let i = 0; i < 3; i++) { const g = new THREE.PlaneGeometry(1.0, 7); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffe2a0, transparent: true, opacity: 0.13, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    m.position.set(-2.8, 2.4, -2.3 + i * 2.6); m.rotation.set(0, Math.PI / 2, 0.75); m.userData.beam = 1; G.add(m); beams.push(m); }
  // altar: steps, carved wooden table with gold trim, white lace cloth
  box(5, 0.18, 2.4, 0xffffff, 0, 0.09, -3.0, { map: planks('#c9a678', [2, 1]) }); box(3.6, 0.18, 1.5, 0xffffff, 0, 0.27, -3.3, { map: planks('#c9a678', [2, 1]) });
  box(2.2, 0.95, 0.8, 0x7a4a26, 0, 0.83, -3.4); for (let i = 0; i < 3; i++) box(0.5, 0.6, 0.02, 0x8f5a30, -0.7 + i * 0.7, 0.8, -2.99); for (let i = 0; i < 3; i++) box(0.36, 0.08, 0.025, 0xe0b040, -0.7 + i * 0.7, 0.8, -2.98);
  box(2.32, 0.05, 0.92, 0xfbf8f0, 0, 1.32, -3.4); box(2.32, 0.32, 0.02, 0xfbf8f0, 0, 1.16, -2.94); box(2.32, 0.05, 0.03, 0xe0b040, 0, 1.0, -2.935);
  box(0.09, 0.9, 0.06, 0xe8b838, 0, 1.8, -3.55); box(0.46, 0.09, 0.06, 0xe8b838, 0, 2.02, -3.55);
  const flames = [];
  const flowers = (x0, y0, z0, n, rad, pal) => { for (let k = 0; k < n; k++) { const a = k * 2.399, r = rad * Math.sqrt(k / n); const f = new THREE.Mesh(new THREE.IcosahedronGeometry(rad * 0.22, 1), toon(pal[k % pal.length])); f.position.set(x0 + Math.cos(a) * r, y0 + (1 - r / rad) * rad * 0.5, z0 + Math.sin(a) * r); G.add(f); }
    for (let k = 0; k < n / 2; k++) { const a = k * 1.7; const l = new THREE.Mesh(new THREE.ConeGeometry(rad * 0.12, rad * 0.5, 5), toon(0x4f8a3a)); l.position.set(x0 + Math.cos(a) * rad * 0.95, y0 - rad * 0.05, z0 + Math.sin(a) * rad * 0.95); l.rotation.set(Math.sin(a) * 1.3, 0, -Math.cos(a) * 1.3); G.add(l); } };
  const PAL = [0xffffff, 0xf7c6d0, 0xffffff, 0xf2a0b8, 0xfff0c0];
  for (const s of [-1, 1]) { box(0.07, 1.3, 0.07, 0xe8b838, s * 0.85, 2.0, -3.5); box(0.05, 0.2, 0.05, 0xfff8e8, s * 0.85, 2.75, -3.5);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffd36a })); f.scale.y = 1.8; f.position.set(s * 0.85, 2.9, -3.5); G.add(f); flames.push(f);
    box(0.5, 1.0, 0.5, 0xffffff, s * 2.2, 0.5, -2.2, { map: stone('#efe2c4', [1, 1]) }); flowers(s * 2.2, 1.08, -2.2, 34, 0.38, PAL);
    flowers(s * 0.75, 1.4, -3.35, 12, 0.16, PAL); }
  // pews with pink ribbon bows + little bouquets on the aisle ends
  const pew = planks('#8a5a30', [1, 1]);
  for (let r = 0; r < 6; r++) for (const s of [-1, 1]) { const z = 0.4 + r * 1.3; box(3.2, 0.08, 0.45, 0xffffff, s * 2.7, 0.48, z, { map: pew }); box(3.2, 0.62, 0.07, 0xffffff, s * 2.7, 0.82, z + 0.24, { map: pew }); box(0.1, 1.05, 0.6, 0x6a4022, s * 1.1, 0.52, z + 0.05);
    box(0.02, 0.32, 0.06, 0xf2a0b8, s * 1.04, 0.9, z + 0.02); flowers(s * 1.03, 1.05, z + 0.02, 7, 0.09, PAL); }
  return { G, flames, beams };
}

function s_couple({ makeStage }) {
  const scene = makeStage({ shadowSize: 4, sunDir: [2.5, 5, -3], sun: 1.6 }); scene.traverse(o => { if (o.isMesh && o.material && o.material.isShadowMaterial) o.visible = false; }); scene.environment = null; scene.userData.sky.visible = false; scene.background = new THREE.Color(0x6b4426);
  scene.traverse(o => { if (o.isHemisphereLight) o.intensity = 0; if (o.isDirectionalLight && !o.castShadow) o.intensity = 0; });
  scene.userData.key.intensity = 1.9; scene.userData.key.color.set(0xffe2b4); scene.userData.key.castShadow = false; scene.userData.key.position.set(-4, 4.5, 2.5);
  const fill = new THREE.AmbientLight(0xc9c6ee, 1.0); scene.add(fill);
  const ch = church(scene); if (QS.has('people')) { ch.G.visible = false; scene.background = new THREE.Color(QS.get('bg') ? +('0x' + QS.get('bg')) : 0x00ff00); }
  const J = makeReal({ who: 'real_dad', height: 1.8, idle: [3.4, 0.22], iris: 0x4a3a2a });
  const C = makeReal({ who: 'real_mom', height: 1.66, idle: [3.0, 0.22], iris: 0x5a6a4a });
  flatten(J, { skin: 0xe0b498, lips: 0xc08c7a, brow: 0x1c1410, hair: 0x2b2019, iris: 0x3a2a1e, cloth: [[/shoe/, 0x3a2a1e], [/pant|trous|jeans/, 0x5d5a3c], [/suit|shirt|jacket|sweater/, 0x6b6a45]] });
  flatten(C, { skin: 0xe8bfa4, lips: 0xc98078, brow: 0x3a2418, hair: 0x6a4428, iris: 0x4a5a3a, lace: 1, cloth: [[/shoe/, 0xf2eee6], [/./, 0xf4f1ea]] });
  const sash = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.022, 10, 40), toon(0xf0c4cc)); sash.rotation.x = Math.PI / 2; sash.scale.set(1, 0.82, 1); sash.position.set(0, 1.0, 0.0);
  // bride: long skirt + veil (flat white)
  const skirtGeo = (rt, rb, h, folds = 11, amp = 0.05) => { const pts = []; for (let i = 0; i <= 24; i++) { const v = i / 24; pts.push(new THREE.Vector2(rt + (rb - rt) * Math.pow(v, 1.35), h / 2 - v * h)); }
    const g = new THREE.LatheGeometry(pts, 96); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), v = (h / 2 - y) / h, th = Math.atan2(z, x);
      const k = 1 + amp * Math.pow(v, 1.5) * (Math.sin(th * folds) + 0.4 * Math.sin(th * folds * 2.3 + 1.7)); P.setXYZ(i, x * k, y + (v > 0.97 ? 0.01 * Math.sin(th * folds) : 0), z * k); } g.computeVertexNormals(); return g; };
  const skirt = new THREE.Mesh(skirtGeo(0.14, 0.5, 1.02), toon(0xf4f1ea, { side: THREE.DoubleSide })); skirt.castShadow = true; C.root.add(skirt);
  const veil = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.34, 0.85, 32, 1, true, Math.PI * 0.62, Math.PI * 0.76), new THREE.MeshToonMaterial({ color: 0xffffff, gradientMap: GRAD, transparent: true, opacity: 0.55, side: THREE.DoubleSide, depthWrite: false }));
  scene.add(J.root, C.root);
  // wedding guests standing in the front pews (seen from behind / three-quarter)
  const GU = [['real_grandpa', -1.55, 0.15, 3.05, { skin: 0xd0a080, hair: 0xb8b0a8, cloth: [[/shoe/, 0x2a1d14], [/./, 0x2f3e6a]] }, 1.72],
    ['real_grandma', -2.2, 0.15, 3.3, { skin: 0xe2b496, hair: 0xd8d0c8, cloth: [[/shoe/, 0x3a2a20], [/./, 0x8a4c8a]] }, 1.6],
    ['real_teen', 1.55, 0.15, -3.1, { skin: 0xc89070, hair: 0x2a1c12, cloth: [[/shoe/, 0x2a1d14], [/./, 0x3a6ab0]] }, 1.7],
    ['real_girl', 2.15, 0.15, -3.35, { skin: 0xe8c0a0, hair: 0x7a4a22, cloth: [[/shoe/, 0xb83a3a], [/./, 0xe8b830]] }, 1.3],
    ['real_dad', -1.7, 1.45, 3.15, { skin: 0xc49478, hair: 0x3a2a1c, cloth: [[/shoe/, 0x2a1d14], [/./, 0x5a3a2a]] }, 1.78],
    ['real_mom', 1.75, 1.45, -3.2, { skin: 0xd8aa8a, hair: 0x2a1a12, cloth: [[/shoe/, 0x2a1d14], [/./, 0x2f8a7a]] }, 1.64]];
  const guests = GU.map(([who, x, z, ry, cols, h], i) => { const g = makeReal({ who, height: h, idle: [3.0 + i * 0.35, 0.2] }); flatten(g, { lips: cols.skin, brow: 0x2a1c14, iris: 0x3a2a1e, ...cols }); g.root.position.set(x, 0, z); g.root.rotation.y = ry; scene.add(g.root); return g; });
  { const gi = GU.findIndex(g => g[0] === 'real_girl'), h = GU[gi][5] / 1.66; const dr = new THREE.Mesh(skirtGeo(0.175 * h, 0.3 * h, 0.62 * h, 9, 0.06), toon(0xe8b830, { side: THREE.DoubleSide })); dr.position.set(0, 0.92 * h, 0); dr.scale.set(1, 1, 0.9); guests[gi].root.add(dr); }
  const bouquet = new THREE.Group(); scene.add(bouquet);
  for (let k = 0; k < 14; k++) { const a = k * 2.4, r = 0.03 + (k % 4) * 0.018; const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.03, 2), toon(k % 4 === 0 ? 0xe7b9b9 : 0xf7f3ea)); f.position.set(Math.cos(a) * r, (k % 3) * 0.012, Math.sin(a) * r); bouquet.add(f); }
  for (let k = 0; k < 6; k++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.08, 6), toon(0x5f7046)); l.position.set(Math.cos(k) * 0.08, -0.02, Math.sin(k) * 0.08); l.rotation.z = Math.cos(k) * 1.2; l.rotation.x = Math.sin(k) * 1.2; bouquet.add(l); }
  { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.012, 0.16, 8), toon(0x6f7d4c)); st.position.y = -0.1; bouquet.add(st); }
  J.root.position.set(-0.36, 0, -1.2); J.root.rotation.y = 0.95;
  C.root.position.set(0.36, 0, -1.2); C.root.rotation.y = -0.95;
  const ST = QS.has('stand'), GRP = QS.has('group');
  // group staging: everyone standing in a loose arc on the floor, facing the couple / camera (Animated Stories style full-body composition)
  const GP = GRP ? [{ x: -1.45, z: 0.35, ry: 0.55, head: [0.0, 0.1, 0], st: { hip: -0.03, knee: 0.12, free: 'r', toe: 0.08 }, gest: [-0.22, 1.22, 0.36] },
    { x: -2.05, z: -0.25, ry: 0.75, head: [0.02, 0, 0.03], st: { toe: 0.06 } },
    { x: 1.45, z: 0.35, ry: -0.6, head: [0.0, -0.1, 0], st: { hip: 0.03, knee: 0.1, free: 'l', toe: 0.08 } },
    { x: 0.95, z: 0.75, ry: -0.25, head: [0.08, 0, 0], st: { toe: 0.05 } },
    { x: -0.95, z: -0.65, ry: 0.3, head: [0.0, 0.05, 0], st: { hip: 0.02, knee: 0.08, free: 'l', toe: 0.07 } },
    { x: 1.95, z: -0.3, ry: -0.8, head: [0.03, 0, -0.03], st: { toe: 0.06 } }] : null;
  if (GRP) { GP.forEach((g, i) => { guests[i].root.position.set(g.x, 0, g.z); guests[i].root.rotation.y = g.ry; }); J.root.position.set(-0.33, 0, 0); J.root.rotation.y = 0.55; C.root.position.set(0.33, 0, 0); C.root.rotation.y = -0.55; }
  const c = cam(30); let done = false;
  return { scene, camera: c, update(t) {
    for (const p of [J, C, ...guests]) { p.tick(t); p.useClip(null, 0, 1); }
    const handsDown = (p, k = 1, fw = 0.04) => { const x = ST ? 0.235 : 0.2, y = ST ? 0.78 : 0.83; if (ST) fw = 0.0; p.reach('l', p.root.localToWorld(V(x * k, y * k, fw))); p.reach('r', p.root.localToWorld(V(-x * k, y * k, fw))); };
    GU.forEach(([, , , , , h], i) => { const g = guests[i]; const sp = GP ? GP[i] : null; g.setPose({ ...RELAX, head: sp ? [sp.head[0] - 0.35, sp.head[1], sp.head[2]] : [0.05, 0, 0], stand: ST ? (sp ? sp.st : {}) : undefined }); handsDown(g, h / 1.8, 0.06); if (sp && sp.gest) g.reach('r', g.root.localToWorld(V(...sp.gest).multiplyScalar(h / 1.8))); curl(g, ST ? 0.15 : 0.4); if (GRP) g.setFace({ smile: 0.25 + 0.1 * (i % 2), blink: 0, look: [0, -0.05] }); });
    const CL = QS.has('clip'); const sm = (a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
    const talk = (a, b) => t > a && t < b ? Math.max(0, Math.sin((t - a) * 17) * 0.5 + Math.sin((t - a) * 7.3) * 0.3) : 0;
    const blink = (...ts) => ts.some(x => Math.abs(t - x) < 0.07) ? 1 : 0;
    // ===== THE BELL scene 1 (20 s): "I do" -> war bell -> joy turns to shock, fear, grief =====
    const S1 = SCN === 'bell1', BELL = [7.0, 10.2, 13.4, 16.6];   // bell strikes
    const emoAt = (keys) => { let i = 0; while (i < keys.length - 1 && t >= keys[i + 1][0]) i++; const [t0, a] = keys[i], nx = keys[i + 1]; if (!nx) return EMO[a]; const [t1, b, d = 0.6] = nx; return emoMix(a, b, sm(t1 - d, t1)); };
    const flinch = Math.max(0, ...BELL.map(b => t > b && t < b + 0.5 ? Math.sin((t - b) / 0.5 * Math.PI) : 0));
    const actJ = () => { const turn = sm(9.0, 10.0) - sm(12.6, 13.6);          // looks back toward the doors (the bell), then back to her
      J.setPose({ ...RELAX, head: [-0.6 + 0.12 * sm(9, 10) - 0.15 * sm(13.8, 14.6) - 0.05 * flinch, -0.9 * turn, 0.04], neck: [0.02 * flinch, -0.5 * turn, 0], chest: [0, -0.15 * turn, 0], stand: { hip: 0.02, knee: 0.08, free: 'l' } });
      const e = emoAt([[0, 'calm'], [3.2, 'joy', 1.2], [7.4, 'shock', 0.35], [10.4, 'fear', 1.4], [13.8, 'resolve', 1.2], [17.5, 'grief', 1.8]]);
      J.setFace({ raw: { ...e, jawOpen: (e.jawOpen || 0) + talk(5.15, 5.95) * 0.45 + talk(14.15, 15.55) * 0.4 }, blink: blink(2.1, 6.4, 8.3, 12.0, 15.9), look: [0.3 * turn, -0.05 - 0.15 * sm(17, 18)] }); };
    const actC = () => { const turn = sm(7.6, 8.3) - sm(11.6, 12.4);
      C.setPose({ ...RELAX, head: [-0.22 + 0.05 * sm(1, 2.5) - 0.06 * flinch - 0.12 * sm(16.4, 17.2), 0.7 * turn, 0.06 - 0.1 * turn], neck: [-0.03 * flinch, 0.35 * turn, 0], stand: {} });
      const e = emoAt([[0, 'calm'], [2.2, 'joy', 1.4], [7.3, 'shock', 0.3], [10.0, 'fear', 1.2], [14.6, 'grief', 1.6]]);
      C.setFace({ raw: { ...e, jawOpen: (e.jawOpen || 0) + talk(17.15, 18.5) * 0.2 }, blink: blink(1.4, 4.8, 9.3, 13.1, 16.0), look: [-0.35 * turn, -0.05 - 0.25 * sm(15, 16) + 0.25 * sm(16.8, 17.3)] }); };
    if (S1) actJ(); else if (CL) { J.setPose({ ...RELAX, head: [-0.12 - 0.04 * sm(1, 1.8), -0.1 + 0.3 * sm(1, 1.8), 0.05 * sm(1, 1.8)], neck: [-0.04, 0.1 * sm(1, 1.8), 0] }); J.setFace({ smile: 0.05 + 0.5 * sm(2.2, 2.8) - 0.3 * sm(3.2, 3.4), jaw: talk(3.2, 4.6) * 0.5, blink: blink(0.6, 2.9, 5.2), look: [0.15 * sm(1, 1.6), -0.05] }); }
    else { const E = QS.get('emo'); J.setPose({ ...RELAX, head: [(ST ? -0.3 : 0.1) - (E === 'grief' ? 0.25 : 0), 0.0, 0], neck: [ST ? 0 : 0.05, 0, 0], stand: ST ? { hip: 0.02, knee: 0.08, free: 'l' } : undefined }); J.setFace(E ? { raw: EMO[E], look: [0.0, E === 'grief' ? -0.3 : -0.05] } : { smile: 0.15, look: [0.0, -0.05] }); } J.reach('l', J.root.localToWorld(V(0.03, 0.97, 0.17))); J.reach('r', J.root.localToWorld(V(-0.02, 0.95, 0.18)));
    if (S1) actC(); else if (CL) { C.setPose({ ...RELAX, head: [-0.3 + 0.3 * sm(1.5, 2.2), 0.05, 0.06], neck: [-0.08 + 0.06 * sm(1.5, 2.2), 0, 0] }); C.setFace({ smile: 0.15 + 0.45 * sm(2.2, 2.7), jaw: talk(4.8, 5.9) * 0.45, blink: blink(1.2, 3.6), look: [0, -0.35 + 0.35 * sm(1.5, 2.1)], wide: 0.3 * sm(3.3, 3.6) - 0.3 * sm(4.4, 4.8) }); }
    else { C.setPose({ ...RELAX, head: [ST ? -0.22 : 0.16, 0.0, 0.06], neck: [ST ? 0 : 0.06, 0, 0], stand: ST ? {} : undefined }); C.setFace({ smile: 0.3, look: [0.0, 0.0] }); }
    const bq = C.root.localToWorld(V(0, 0.98, 0.17)); C.reach('l', C.root.localToWorld(V(0.03, 0.97, 0.15))); C.reach('r', C.root.localToWorld(V(-0.03, 0.95, 0.15))); curl(C, 1.0); curl(J, 0.5); C.root.updateMatrixWorld(true); bouquet.position.copy(C.B.LeftHand.getWorldPosition(V()).add(C.B.RightHand.getWorldPosition(V())).multiplyScalar(0.5)).add(V(0, 0.03, 0.09)); bouquet.scale.setScalar(1.45);
    C.root.updateMatrixWorld(true);
    { const h = C.headPos(); veil.position.set(h.x, h.y - 0.36, h.z); veil.rotation.y = C.root.rotation.y; }
    if (!done) { done = true; const hp = C.headPos(); const loc = C.root.worldToLocal(hp.clone());
      skirt.position.set(0, 0.51, 0.0); skirt.scale.set(1, 1, 0.85);
      scene.add(veil); uniform(J, scene); if (QS.has('people')) { veil.material.opacity = ST ? 0.3 : 0.9; veil.material.transparent = !!ST; }
      if (PASS === 'normal') scene.traverse(o => { if (o.isMesh) { const m = o.material; o.material = new THREE.MeshNormalMaterial({ alphaTest: m.alphaTest || 0, map: m.alphaTest ? m.map : null, side: m.side }); if (o === veil || o.userData.beam || o.userData.hull) o.visible = false; } }); }
    const hj = J.headPos(), hc = C.headPos(), mid = hj.clone().add(hc).multiplyScalar(0.5);
    const CM = QS.get('cam') || 'wide';
    if (CM === 'group') place(c, [0, 1.45, 7.6], [0, 0.95, 0]);
    if (CM === 'wide') place(c, [mid.x + 0.6, 1.72, mid.z + 4.6], [mid.x + 0.05, 1.6, mid.z - 0.4]);
    if (CM === 'two') { const d = QS.has('clip') ? 1.85 - 0.3 * (t / 6) : 1.75; place(c, [mid.x + 0.12, mid.y - 0.05 + (QS.has('clip') ? 0.06 * t / 6 : 0), mid.z + d], [mid.x, mid.y - 0.3 + (QS.has('clip') ? 0.06 * t / 6 : 0), mid.z]); }
    if (CM === 'james') { const f = V(Math.sin(0.95), 0, Math.cos(0.95)); place(c, [hj.x + f.x * 0.9 + 0.25, hj.y - 0.05, hj.z + f.z * 0.9 + 0.2], [hj.x, hj.y - 0.12, hj.z]); }
    if (CM === 'clara') { const f = V(Math.sin(-0.95), 0, Math.cos(-0.95)); place(c, [hc.x + f.x * 0.85 - 0.25, hc.y - 0.02, hc.z + f.z * 0.85 + 0.2], [hc.x, hc.y - 0.12, hc.z]); }
    if (S1) {
      const cold = sm(7.0, 9.5), K = scene.userData.key;   // warm wedding light -> cold, dim war light
      K.color.setRGB(1.0 - 0.45 * cold, 0.89 - 0.2 * cold, 0.71 + 0.25 * cold); K.intensity = 1.9 - 0.7 * cold + 0.6 * flinch * cold; fill.intensity = 1.0 - 0.45 * cold; fill.color.setRGB(0.79 - 0.2 * cold, 0.78 - 0.1 * cold, 0.93);
      for (const f of ch.flames) f.scale.setScalar(1 + 0.15 * Math.sin(t * 13 + f.position.x * 7));
      const fj = V(Math.sin(0.95), 0, Math.cos(0.95)), fc = V(Math.sin(-0.95), 0, Math.cos(-0.95)), shake = 0.006 * flinch;
      const sh = (k) => V(Math.sin(t * 9.1 + k) * shake, Math.sin(t * 7.3 + k * 2) * shake, 0);
      let focus = 2;
      if (t < 4.6) { const k = t / 4.6; c.fov = 32; place(c, [mid.x + 0.5 - 0.2 * k, 1.62, mid.z + 5.2 - 1.6 * k], [mid.x, 1.45, mid.z]); focus = 4.5 - 1.6 * k; }            // 1 wide push-in down the aisle
      else if (t < 7.0) { const k = (t - 4.6) / 2.4, d = 0.95 - 0.15 * k; c.fov = 28; place(c, [hj.x + fj.x * d + 0.28, hj.y - 0.06, hj.z + fj.z * d + 0.22], [hj.x, hj.y - 0.1, hj.z]); focus = d + 0.1; }   // 2 James "I do"
      else if (t < 9.6) { const k = (t - 7.0) / 2.6, d = 0.85 - 0.25 * k; c.fov = 28; const o = sh(1); place(c, [hc.x + fc.x * d - 0.26 + o.x, hc.y - 0.03 + o.y, hc.z + fc.z * d + 0.2], [hc.x, hc.y - 0.1, hc.z]); focus = d + 0.1; }   // 3 BONG: Clara's smile freezes
      else if (t < 13.6) { const k = (t - 9.6) / 4.0, d = 0.8 - 0.3 * k; c.fov = 26; const o = sh(2); place(c, [hj.x + fj.x * d + 0.3 + o.x, hj.y - 0.12 + o.y, hj.z + fj.z * d + 0.32], [hj.x, hj.y - 0.08, hj.z]); focus = d + 0.12; }   // 4 James low push-in: shock -> fear
      else if (t < 16.6) { const k = (t - 13.6) / 3.0; c.fov = 30; const o = sh(3); place(c, [mid.x + 0.15 + o.x, mid.y - 0.12 + o.y, mid.z + 1.9 - 0.25 * k], [mid.x, mid.y - 0.22, mid.z]); focus = 1.9; }   // 5 two-shot: "That's the war bell."
      else { const k = (t - 16.6) / 3.4, d = 0.7 - 0.15 * k; c.fov = 26; place(c, [hc.x + fc.x * d - 0.22, hc.y - 0.06, hc.z + fc.z * d + 0.16], [hc.x, hc.y - 0.1, hc.z]); focus = d + 0.08; }       // 6 Clara grief: "Come back to me."
      c.updateProjectionMatrix();
      return { exposure: 1.0 - 0.15 * cold - 0.6 * sm(19.2, 20), bloom: 0.18, night: 0.15 + 0.6 * cold, vig: 0.25 + 0.3 * cold, dof: { focus, aperture: t < 4.6 ? 0.0012 : 0.004, maxblur: 0.01 } };
    }
    if (QS.has('people')) return { raw: true, linear: PASS === 'normal' };
    return PASS === 'normal' ? { raw: true, linear: true } : { exposure: 1.0, bloom: 0.15, night: 0, vig: 0.2 };
  } };
}
export const SHOTS = [{ start: 0, end: DURATION, build: s_couple, cuts: [] }];
export const BUILDERS = { s_couple };
