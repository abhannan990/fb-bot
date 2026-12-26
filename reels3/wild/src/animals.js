// Our own 3D animals: a soft body (distance shapes melted together) -> smooth mesh -> bones, with real fur shells on top.
// Everything a warning-sign story needs can move: ears, back hair, tongue, jaw, eyelids, legs, head.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const TAU = Math.PI * 2;

// ---- distance shapes. c = capsule with two radii, e = ellipsoid ----
function sd(p, x, y, z) {
  if (p.e) { const a = (x - p.e[0]) / p.s[0], b = (y - p.e[1]) / p.s[1], c = (z - p.e[2]) / p.s[2], k0 = Math.hypot(a, b, c), k1 = Math.hypot(a / p.s[0], b / p.s[1], c / p.s[2]); return k1 < 1e-6 ? -Math.min(...p.s) : k0 * (k0 - 1) / k1; }
  const [a, b] = p.c, dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], h = clamp(((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / (dx * dx + dy * dy + dz * dz));
  return Math.hypot(x - a[0] - dx * h, y - a[1] - dy * h, z - a[2] - dz * h) - (p.r[0] + (p.r[1] - p.r[0]) * h);
}
const mirror = parts => parts.flatMap(p => { if (!p.m) return [p]; const f = v => [-v[0], v[1], v[2]]; const q = { ...p, b: p.b.replace(/L$/, 'R') }; if (p.e) q.e = f(p.e); else q.c = p.c.map(f); return [p, q]; });
function field(parts, x, y, z) { let d = 1e9; for (const p of parts) { const q = sd(p, x, y, z), k = p.k ?? 0.09; if (d > 1e8) { d = q; continue; } const h = Math.max(0, k - Math.abs(d - q)) / k; d = Math.min(d, q) - h * h * k * 0.25; } return d; }
// surface nets: one point per crossed cell, quads across crossed edges
function skinMesh(parts, C) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of parts) for (const [q, r] of p.e ? [[p.e, Math.max(...p.s)]] : [[p.c[0], p.r[0]], [p.c[1], p.r[1]]]) for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], q[i] - r - 3 * C); hi[i] = Math.max(hi[i], q[i] + r + 3 * C); }
  const n = lo.map((l, i) => Math.ceil((hi[i] - l) / C) + 1), F = new Float32Array(n[0] * n[1] * n[2]), I = (i, j, k) => (k * n[1] + j) * n[0] + i;
  for (let k = 0; k < n[2]; k++) for (let j = 0; j < n[1]; j++) for (let i = 0; i < n[0]; i++) F[I(i, j, k)] = field(parts, lo[0] + i * C, lo[1] + j * C, lo[2] + k * C);
  const id = new Int32Array(F.length).fill(-1), P = [], X = [];
  for (let k = 0; k < n[2] - 1; k++) for (let j = 0; j < n[1] - 1; j++) for (let i = 0; i < n[0] - 1; i++) { let m = 0, c = 0; const s = [0, 0, 0]; const f = []; for (let q = 0; q < 8; q++) { f[q] = F[I(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; if (f[q] < 0) m++; } if (m === 0 || m === 8) continue;
    for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) { if (a & b) continue; const u = f[a], v = f[a | b]; if ((u < 0) === (v < 0)) continue; const h = u / (u - v); s[0] += (a & 1) + (b === 1 ? h : 0); s[1] += (a >> 1 & 1) + (b === 2 ? h : 0); s[2] += (a >> 2) + (b === 4 ? h : 0); c++; }
    id[I(i, j, k)] = P.length / 3; P.push(lo[0] + (i + s[0] / c) * C, lo[1] + (j + s[1] / c) * C, lo[2] + (k + s[2] / c) * C); }
  for (let k = 1; k < n[2] - 1; k++) for (let j = 1; j < n[1] - 1; j++) for (let i = 1; i < n[0] - 1; i++) { const u = F[I(i, j, k)] < 0;
    const quad = (a, b, c, d) => u ? X.push(a, b, c, a, c, d) : X.push(a, c, b, a, d, c);
    if (u !== F[I(i + 1, j, k)] < 0) quad(id[I(i, j - 1, k - 1)], id[I(i, j, k - 1)], id[I(i, j, k)], id[I(i, j - 1, k)]);
    if (u !== F[I(i, j + 1, k)] < 0) quad(id[I(i - 1, j, k - 1)], id[I(i - 1, j, k)], id[I(i, j, k)], id[I(i, j, k - 1)]);
    if (u !== F[I(i, j, k + 1)] < 0) quad(id[I(i - 1, j - 1, k)], id[I(i, j - 1, k)], id[I(i, j, k)], id[I(i - 1, j, k)]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(X);
  const N = new Float32Array(P.length), e = C * 0.5; for (let i = 0; i < P.length; i += 3) { const [x, y, z] = [P[i], P[i + 1], P[i + 2]]; const a = field(parts, x + e, y, z) - field(parts, x - e, y, z), b = field(parts, x, y + e, z) - field(parts, x, y - e, z), c = field(parts, x, y, z + e) - field(parts, x, y, z - e), l = Math.hypot(a, b, c) || 1; N[i] = a / l; N[i + 1] = b / l; N[i + 2] = c / l; }
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
}
// fur look: hairs = tiny random cells in the resting body; upper layers keep only the longer hairs
const HASH = `float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
 float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h3(i), h3(i+vec3(1,0,0)), f.x), mix(h3(i+vec3(0,1,0)), h3(i+vec3(1,1,0)), f.x), f.y), mix(mix(h3(i+vec3(0,0,1)), h3(i+vec3(1,0,1)), f.x), mix(h3(i+vec3(0,1,1)), h3(i+vec3(1,1,1)), f.x), f.y), f.z); }`;
function furMat(layer, L, dens, raise) { const m = new THREE.MeshLambertMaterial({ vertexColors: true });
  m.onBeforeCompile = s => { s.uniforms.uRaise = raise; s.vertexShader = 'attribute vec2 fur; uniform float uRaise; varying vec3 vR; varying float vF; varying float vC;\n' + HASH + '\n' + s.vertexShader.replace('#include <begin_vertex>', `vR = position; vC = n3(position * 16.); float k = ${(layer / L).toFixed(3)}; float ln = fur.x * (1. + fur.y * uRaise * 4.2); vF = ln;
      vec3 comb = vec3(0., -.35 + .35 * fur.y * uRaise * 2., -.75 * (1. - .9 * fur.y * uRaise)); vec3 dr = normalize(normal + comb * k * .9 + vec3(0., fur.y * uRaise * .8, 0.)); vec3 transformed = position + dr * ln * k;`);
    s.fragmentShader = 'varying vec3 vR; varying float vF; varying float vC;\n' + HASH + '\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      float k = ${(layer / L).toFixed(3)}; vec3 q = vR * ${dens.toFixed(1)} * (vF < .0165 ? 1.8 : 1.); float hr = h3(floor(q)); float cl = vC; ${layer ? `vec3 f = fract(q) - .5; if (vF < .002 || hr * (.65 + .6 * cl) < k * .92 || length(f) > .62 - .32 * k) discard;` : ''}
      diffuseColor.rgb *= (.55 + .62 * k) * (.78 + .44 * hr) * (.80 + .4 * cl);`); };
  m.customProgramCacheKey = () => 'fur' + layer + '_' + L + '_' + dens; return m; }

export function beast(S) {
  const parts = mirror(S.parts), geo = skinMesh(parts, S.cell), P = geo.attributes.position, n = P.count;
  const bones = {}, list = []; for (const [name, par, pos] of S.bones.flatMap(b => b[3] ? [b, [b[0].replace(/L$/, 'R'), b[1].replace(/L$/, 'R'), [-b[2][0], b[2][1], b[2][2]]]] : [b])) { const o = new THREE.Bone(); o.name = name; o.userData.rest = V(...pos); bones[name] = o; list.push(o); if (par) { bones[par].add(o); o.position.copy(o.userData.rest).sub(bones[par].userData.rest); } else o.position.copy(o.userData.rest); }
  const bi = Object.fromEntries(list.map((b, i) => [b.name, i])), by = {}; parts.forEach(p => (by[p.b] = by[p.b] || []).push(p));
  const si = new Uint16Array(n * 4), sw = new Float32Array(n * 4), col = new Float32Array(n * 3), fur = new Float32Array(n * 2), c = new THREE.Color();
  for (let i = 0; i < n; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); const w = Object.entries(by).map(([b, ps]) => { let d = 1e9; for (const p of ps) d = Math.min(d, sd(p, x, y, z)); return [b, Math.exp(-Math.max(0, d) * (S.tight || 26))]; }).sort((a, b) => b[1] - a[1]).slice(0, 4); const t = w.reduce((a, b) => a + b[1], 0); w.forEach(([b, q], k) => { si[i * 4 + k] = bi[b]; sw[i * 4 + k] = q / t; });
    const r = S.paint(x, y, z, w[0][0], geo.attributes.normal.getY(i)); c.set(r[0]); col.set([c.r, c.g, c.b], i * 3); fur[i * 2] = r[1]; fur[i * 2 + 1] = r[2] || 0; }
  geo.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.setAttribute('fur', new THREE.BufferAttribute(fur, 2));
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body); body.add(list[0]); list[0].updateMatrixWorld(true); root.updateMatrixWorld(true); const skel = new THREE.Skeleton(list), raise = { value: 0 }, L = S.shells ?? 10;
  for (let k = 0; k <= L; k++) { const m = new THREE.SkinnedMesh(geo, furMat(k, L, S.dens || 120, raise)); m.bind(skel, new THREE.Matrix4()); m.frustumCulled = false; m.castShadow = k === 0; m.renderOrder = -k; m.receiveShadow = true; m.userData.noClip = true; body.add(m); }
  const A = { root, body, B: bones, raise, S, ears: [], lids: [], tongue: null,
    on(bone, obj, pos) { obj.position.set(...pos).sub(bones[bone].userData.rest); bones[bone].add(obj); obj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.userData.noClip = true; } }); return obj; },
    reset() { for (const b of list) b.rotation.set(0, 0, 0); body.position.set(0, 0, 0); body.rotation.set(0, 0, 0); },
    ground(y = 0) { root.updateMatrixWorld(true); let lo = 1e9; for (const f of S.feet) for (const s of ['L', 'R']) { const b = bones[f + s]; lo = Math.min(lo, b.localToWorld(V(0, -b.userData.rest.y, 0)).y); } body.position.y += (y - lo) / root.scale.y; root.updateMatrixWorld(true); },
    // gait: walk (4 beats), trot (2 beats, diagonal), run (gallop). ph = cycles
    gait(kind, ph, amp = 1) { const G = { stand: [0, 0], walk: [0.34, 0.55], trot: [0.5, 0.95], run: [0.78, 1.25] }[kind], of = { walk: [0.25, 0.75, 0, 0.5], trot: [0, 0.5, 0.5, 0], run: [0.52, 0.64, 0, 0.12], stand: [0, 0, 0, 0] }[kind]; const [h, k] = G.map(v => v * amp);
      ['FL', 'FR', 'HL', 'HR'].forEach((q, i) => { const a = (ph + of[i]) * TAU, up = bones[q[0] + 'U' + q[1]], lo = bones[q[0] + 'L' + q[1]], ft = bones[q[0] + 'F' + q[1]], sw = Math.max(0, Math.sin(a)) ** 1.3; if (!up) return; up.rotation.x += -h * -Math.cos(a) * -1 * (q[0] === 'F' ? 1 : 0.9);   // back at cos=-1, swings forward while sin>0
        up.rotation.x = -h * -Math.cos(a) * (q[0] === 'F' ? 1 : 0.9); up.rotation.x -= sw * k * (q[0] === 'F' ? 0.55 : 0.15); lo.rotation.x += (q[0] === 'F' ? 1.45 : -0.9) * sw * k; if (ft) ft.rotation.x += (q[0] === 'F' ? 0.7 : 0.9) * sw * k; });
      const b = ph * TAU; if (kind === 'walk') { bones.neck.rotation.x += 0.05 * Math.sin(b * 2) * amp; bones.chest.rotation.z += 0.02 * Math.sin(b); } if (kind === 'trot') body.position.y += 0.03 * Math.abs(Math.sin(b)); if (kind === 'run') { body.rotation.x += 0.09 * Math.sin(b + 0.6) * amp; bones.chest.rotation.x += 0.10 * Math.sin(b + 2.2) * amp; bones.neck.rotation.x -= 0.12 * Math.sin(b + 1.2) * amp; } },
    ear(b, wob = 0) { for (const [e, s] of A.ears) { e.rotation.set(-1.25 * b + 0.25 * (1 - b), s * (0.35 * (1 - b) + 1.0 * b), s * (-0.75 * (1 - b) - 0.55 * b) + wob * s); } },
    mad(m, blink = 0) { for (const [l, s] of A.lids) { l.rotation.set(THREE.MathUtils.lerp(-0.55 + 0.55 * m, 0.95, blink), 0, s * 0.55 * m); } },
    head(p) { root.updateMatrixWorld(true); return bones.head.localToWorld(V(...p).sub(bones.head.userData.rest)); } };
  return A;
}
const std = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, ...o });
const ball = (r, m, s = [1, 1, 1]) => { const o = new THREE.Mesh(new THREE.SphereGeometry(r, 28, 20), m); o.scale.set(...s); return o; };
// an eye with a dark iris, a shine and a fur-coloured lid that can close or frown
function eye(A, x, y, z, r, lid, iris = 0x2a1408) { for (const s of [1, -1]) { const g = new THREE.Group(); g.add(ball(r, new THREE.MeshPhysicalMaterial({ color: iris, roughness: 0.08, clearcoat: 1, envMapIntensity: 1.4 }))); const sh = ball(r * 0.2, new THREE.MeshBasicMaterial({ color: 0xffffff })); sh.position.set(s * r * 0.45, r * 0.5, r * 0.75); g.add(sh);
    const w = ball(r * 1.05, std(0xe9dfd0, { roughness: 0.25 })); w.position.set(-s * r * 0.10, 0, -r * 0.16); g.add(w);
    const l = new THREE.Mesh(new THREE.SphereGeometry(r * 1.17, 28, 14, 0, TAU, 0, Math.PI * 0.42), std(lid, { roughness: 0.95, side: THREE.DoubleSide })); const lg = new THREE.Group(); lg.rotation.order = 'ZXY'; lg.add(l); g.add(lg); A.lids.push([lg, s]); A.on('head', g, [s * x, y, z]); g.rotation.y = s * 0.55; } }
function earsOn(A, x, y, z, w, h, c1, c2) { const sh = new THREE.Shape(); sh.moveTo(-w * 0.35, 0); sh.bezierCurveTo(-w * 1.15, h * 0.35, -w * 0.8, h * 0.8, 0, h); sh.bezierCurveTo(w * 0.8, h * 0.8, w * 1.15, h * 0.35, w * 0.35, 0); sh.closePath(); const mk = (k, m, dz) => { const g = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3, curveSegments: 14 }); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const X = p.getX(i) * k, Y = p.getY(i) * k + h * (1 - k) * 0.5; p.setXYZ(i, X, Y, p.getZ(i) * 1 + dz - Math.pow(X / w, 2) * w * -0.55); } g.computeVertexNormals(); return new THREE.Mesh(g, m); };
  for (const s of [1, -1]) { const g = new THREE.Group(); g.rotation.order = 'YXZ'; g.add(mk(1, std(c1, { roughness: 1 }), 0), mk(0.72, std(c2, { roughness: 1 }), 0.014)); A.on('head', g, [s * x, y, z]); A.ears.push([g, s]); } }

// ---- MOOSE (a bull, about 2 m at the shoulder) ----
export function moose({ antlers = 1, cell = 0.024, shells = 10 } = {}) {
  const D = '#4a2f1e', DD = '#2c1b12', G = '#9c8a74', M = '#6d5340';
  const A = beast({ cell, shells, dens: 105, tight: 24, feet: ['FF', 'HF'], parts: [
    { b: 'chest', e: [0, 1.52, 0.42], s: [0.37, 0.47, 0.50] }, { b: 'chest', e: [0, 1.90, 0.34], s: [0.17, 0.24, 0.36], k: 0.28 }, { b: 'hips', e: [0, 1.50, -0.18], s: [0.38, 0.41, 0.62], k: 0.2 }, { b: 'hips', e: [0, 1.56, -0.70], s: [0.32, 0.36, 0.40], k: 0.2 }, { b: 'hips', c: [[0, 1.72, -1.05], [0, 1.60, -1.13]], r: [0.05, 0.035] },
    { b: 'neck', c: [[0, 1.68, 0.62], [0, 1.90, 1.16]], r: [0.31, 0.205], k: 0.24 }, { b: 'neck', c: [[0, 1.45, 0.75], [0, 1.72, 1.15]], r: [0.20, 0.13], k: 0.2 },
    { b: 'head', e: [0, 1.99, 1.27], s: [0.165, 0.175, 0.21], k: 0.14 }, { b: 'head', c: [[0, 1.93, 1.40], [0, 1.68, 1.80]], r: [0.135, 0.118], k: 0.12 }, { b: 'head', e: [0, 1.60, 1.90], s: [0.128, 0.142, 0.145], k: 0.12 }, { b: 'head', m: 1, e: [0.075, 1.60, 1.97], s: [0.062, 0.07, 0.07], k: 0.05 },
    { b: 'jaw', c: [[0, 1.74, 1.38], [0, 1.50, 1.80]], r: [0.095, 0.068], k: 0.05 }, { b: 'jaw', c: [[0, 1.62, 1.42], [0, 1.36, 1.40]], r: [0.06, 0.035], k: 0.08 },
    { b: 'FUL', m: 1, c: [[0.20, 1.45, 0.48], [0.21, 0.84, 0.50]], r: [0.19, 0.082], k: 0.14 }, { b: 'FLL', m: 1, c: [[0.21, 0.82, 0.50], [0.21, 0.22, 0.49]], r: [0.074, 0.050], k: 0.03 }, { b: 'FFL', m: 1, c: [[0.21, 0.17, 0.50], [0.21, 0.07, 0.56]], r: [0.056, 0.078], k: 0.03 },
    { b: 'HUL', m: 1, c: [[0.19, 1.45, -0.72], [0.20, 1.05, -0.66]], r: [0.25, 0.15], k: 0.16 }, { b: 'HUL', m: 1, c: [[0.20, 1.05, -0.68], [0.20, 0.72, -0.92]], r: [0.13, 0.066], k: 0.08 }, { b: 'HLL', m: 1, c: [[0.20, 0.71, -0.92], [0.20, 0.20, -0.86]], r: [0.064, 0.050], k: 0.03 }, { b: 'HFL', m: 1, c: [[0.20, 0.17, -0.85], [0.20, 0.07, -0.79]], r: [0.056, 0.076], k: 0.03 }],
    bones: [['hips', null, [0, 1.5, -0.5]], ['chest', 'hips', [0, 1.55, 0.1]], ['neck', 'chest', [0, 1.72, 0.62]], ['head', 'neck', [0, 1.92, 1.20]], ['jaw', 'head', [0, 1.76, 1.38]], ['FUL', 'chest', [0.20, 1.40, 0.48], 1], ['FLL', 'FUL', [0.21, 0.82, 0.50], 1], ['FFL', 'FLL', [0.21, 0.19, 0.49], 1], ['HUL', 'hips', [0.19, 1.40, -0.72], 1], ['HLL', 'HUL', [0.20, 0.71, -0.92], 1], ['HFL', 'HLL', [0.20, 0.19, -0.86], 1]],
    paint(x, y, z, b, ny) { if (/^[FH]F/.test(b) && y < 0.125) return ['#17110e', 0]; if (/^[FH][LF]/.test(b)) return [G, 0.010]; if (/^[FH]U/.test(b)) return [y < 1.0 ? M : D, 0.022]; if (b === 'head' && Math.hypot(Math.abs(x) - 0.135, y - 2.0, z - 1.40) < 0.075) return [DD, 0.004]; if (b === 'head' && z > 1.72) return ['#7d6450', 0.007]; if (b === 'head') return [D, 0.013]; if (b === 'jaw') return [y < 1.47 && z < 1.5 ? DD : M, y < 1.52 && z < 1.5 ? 0.045 : 0.010];
      const hump = clamp(1 - Math.abs(x) / 0.17) * clamp((y - 1.72) / 0.18) * clamp((1.02 - z) / 0.15) * clamp((z + 0.32) / 0.2); return [hump > 0.45 ? DD : y < 1.22 ? DD : D, 0.032 + 0.028 * hump, hump]; } });
  eye(A, 0.136, 2.0, 1.405, 0.047, 0x3a2416); for (const s of [1, -1]) { const o = ball(0.03, std(0x0c0705, { roughness: 0.5 }), [0.75, 1.25, 0.6]); A.on('head', o, [s * 0.085, 1.625, 2.024]); o.rotation.set(-0.35, s * 0.5, s * -0.5); } earsOn(A, 0.145, 2.045, 1.15, 0.070, 0.30, 0x86654a, 0xd3bda6);
  for (const s of [1, -1]) A.on('head', new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(s * 0.02, 1.525, 1.985), V(s * 0.085, 1.535, 1.935), V(s * 0.112, 1.575, 1.83), V(s * 0.108, 1.66, 1.70)]).clone(), 20, 0.0085, 8), std(0x1d0f0a, { roughness: 0.8 })), [0, 0, 0]);
  // tongue: comes out of the front of the mouth and curls up over the nose
  const tm = new THREE.MeshPhysicalMaterial({ color: 0xd9697a, roughness: 0.35, clearcoat: 0.6 }), T = []; for (let i = 0; i < 26; i++) { const o = ball(0.05 - i * 0.0006, tm, [1, 0.42, 1]); A.on('jaw', o, [0, 1.55, 1.8]); T.push(o); }
  A.lick = (k, side = 0) => { const jr = A.B.jaw.userData.rest; T.forEach((o, i) => { o.visible = k > 0.02; const u = i / 25 * k, a = u * 2.5; o.position.set(side * 0.09 * u, 1.525 + 0.12 * (1 - Math.cos(a)) * 0.9 - 0.02 * Math.sin(a), 1.84 + 0.215 * Math.sin(Math.min(a, 1.9)) + (a > 1.9 ? (a - 1.9) * -0.05 : 0)).sub(jr); o.rotation.x = -a; }); };
  if (antlers) for (const s of [1, -1]) { const g = new THREE.Group(), m = std(0xb79a70, { roughness: 0.75 }); const bm = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0, 0, 0), V(0.13, 0.04, -0.02), V(0.26, 0.10, 0.02)]), 12, 0.034, 12), m); g.add(bm);
    const sh = new THREE.Shape(); const pts = [[0, -0.07], [0.02, 0.06], [-0.05, 0.22], [0.06, 0.20], [0.09, 0.40], [0.17, 0.27], [0.25, 0.50], [0.31, 0.30], [0.42, 0.52], [0.45, 0.29], [0.60, 0.42], [0.55, 0.20], [0.70, 0.20], [0.55, 0.08], [0.40, -0.02], [0.20, -0.10]]; sh.moveTo(...pts[0]); sh.splineThru(pts.slice(1).map(p => new THREE.Vector2(...p))); sh.closePath();
    const eg = new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: true, bevelSize: 0.016, bevelThickness: 0.016, bevelSegments: 4, curveSegments: 40, steps: 1 }); const p = eg.attributes.position; for (let i = 0; i < p.count; i++) { const X = p.getX(i), Y = p.getY(i); p.setZ(i, p.getZ(i) + 0.55 * Y * Y + 0.16 * X * X); } eg.computeVertexNormals(); const pal = new THREE.Mesh(eg, m); pal.position.set(0.22, 0.09, 0.0); pal.rotation.set(-0.75, -0.15, 0.10); g.add(pal);
    const br = new THREE.Mesh(new THREE.ConeGeometry(0.028, 0.26, 12), m); br.position.set(0.20, 0.10, 0.12); br.rotation.x = 1.25; g.add(br); g.scale.set(s, 1, 1); A.on('head', g, [s * 0.075, 2.12, 1.24]); }
  A.nose = [0, 1.62, 2.02]; A.kind = 'moose'; A.ear(0); A.mad(0); A.lick(0); return A;
}
// ---- BROWN BEAR ----
export function bear({ cell = 0.024, shells = 10 } = {}) { const D = '#6b4022', L = '#9a6a3c', K = '#3d2414';
  const A = beast({ cell, shells, dens: 95, tight: 24, feet: ['FF', 'HF'], parts: [
    { b: 'chest', e: [0, 0.86, 0.36], s: [0.36, 0.38, 0.46] }, { b: 'chest', e: [0, 1.13, 0.34], s: [0.20, 0.19, 0.28], k: 0.2 }, { b: 'hips', e: [0, 0.82, -0.22], s: [0.39, 0.38, 0.56], k: 0.2 }, { b: 'hips', e: [0, 0.80, -0.56], s: [0.36, 0.36, 0.34], k: 0.2 }, { b: 'neck', c: [[0, 0.96, 0.62], [0, 1.02, 0.92]], r: [0.28, 0.22], k: 0.2 },
    { b: 'head', e: [0, 1.05, 1.06], s: [0.225, 0.205, 0.215], k: 0.12 }, { b: 'head', m: 1, e: [0.12, 0.99, 1.08], s: [0.12, 0.12, 0.13], k: 0.1 }, { b: 'head', c: [[0, 0.99, 1.20], [0, 0.955, 1.40]], r: [0.105, 0.078], k: 0.08 }, { b: 'jaw', c: [[0, 0.91, 1.14], [0, 0.875, 1.36]], r: [0.075, 0.05], k: 0.04 },
    { b: 'FUL', m: 1, c: [[0.22, 0.80, 0.46], [0.23, 0.42, 0.48]], r: [0.20, 0.125], k: 0.14 }, { b: 'FLL', m: 1, c: [[0.23, 0.42, 0.48], [0.23, 0.13, 0.50]], r: [0.118, 0.095], k: 0.05 }, { b: 'FFL', m: 1, c: [[0.23, 0.075, 0.50], [0.23, 0.065, 0.62]], r: [0.10, 0.085], k: 0.05 },
    { b: 'HUL', m: 1, c: [[0.21, 0.76, -0.56], [0.22, 0.44, -0.50]], r: [0.25, 0.155], k: 0.16 }, { b: 'HLL', m: 1, c: [[0.22, 0.42, -0.52], [0.22, 0.13, -0.58]], r: [0.13, 0.092], k: 0.06 }, { b: 'HFL', m: 1, c: [[0.22, 0.075, -0.58], [0.22, 0.06, -0.42]], r: [0.095, 0.08], k: 0.05 }],
    bones: [['hips', null, [0, 0.82, -0.4]], ['chest', 'hips', [0, 0.9, 0.08]], ['neck', 'chest', [0, 0.98, 0.6]], ['head', 'neck', [0, 1.02, 0.94]], ['jaw', 'head', [0, 0.93, 1.12]], ['FUL', 'chest', [0.22, 0.76, 0.46], 1], ['FLL', 'FUL', [0.23, 0.42, 0.48], 1], ['FFL', 'FLL', [0.23, 0.12, 0.50], 1], ['HUL', 'hips', [0.21, 0.72, -0.56], 1], ['HLL', 'HUL', [0.22, 0.42, -0.52], 1], ['HFL', 'HLL', [0.22, 0.12, -0.58], 1]],
    paint(x, y, z, b) { if (b === 'head' && Math.hypot(Math.abs(x) - 0.092, y - 1.09, z - 1.245) < 0.06) return [K, 0.005]; if ((b === 'head' || b === 'jaw') && z > 1.24) return [L, 0.008]; if (b === 'head' || b === 'jaw') return [D, 0.024]; if (/^[FH]F/.test(b)) return [K, 0.014]; if (/^[FH]L/.test(b)) return [K, 0.034]; return [y > 1.12 ? '#8a5a32' : D, 0.046]; } });
  eye(A, 0.095, 1.095, 1.262, 0.032, 0x5a351c); for (const s of [1, -1]) { const g = new THREE.Group(); g.add(ball(0.075, std(0x5a351c, { roughness: 1 }), [1, 1, 0.45])); const i = ball(0.05, std(0x2e1a10, { roughness: 1 }), [1, 1, 0.4]); i.position.z = 0.02; g.add(i); A.on('head', g, [s * 0.165, 1.225, 1.02]); }
  const n = ball(0.045, new THREE.MeshPhysicalMaterial({ color: 0x120b08, roughness: 0.3, clearcoat: 0.8 }), [1.15, 0.8, 0.8]); A.on('head', n, [0, 1.0, 1.468]); A.lick = () => {}; A.nose = [0, 0.98, 1.5]; A.kind = 'bear'; A.mad(0); return A; }
// ---- DOG (a golden, trotting friend) ----
export function dog({ cell = 0.0125, shells = 9 } = {}) { const D = '#c98a3e', L = '#ecca8c';
  const A = beast({ cell, shells, dens: 190, tight: 50, feet: ['FF', 'HF'], parts: [
    { b: 'chest', e: [0, 0.46, 0.15], s: [0.115, 0.145, 0.19] }, { b: 'hips', e: [0, 0.465, -0.10], s: [0.098, 0.112, 0.24], k: 0.08 }, { b: 'hips', e: [0, 0.47, -0.25], s: [0.10, 0.115, 0.12], k: 0.07 }, { b: 'neck', c: [[0, 0.52, 0.24], [0, 0.65, 0.35]], r: [0.105, 0.078], k: 0.08 }, { b: 'head', e: [0, 0.71, 0.38], s: [0.083, 0.08, 0.092], k: 0.05 }, { b: 'head', c: [[0, 0.69, 0.45], [0, 0.675, 0.545]], r: [0.048, 0.036], k: 0.04 }, { b: 'jaw', c: [[0, 0.655, 0.42], [0, 0.638, 0.52]], r: [0.032, 0.022], k: 0.015 },
    { b: 'tail', c: [[0, 0.52, -0.34], [0, 0.66, -0.56]], r: [0.035, 0.045], k: 0.04 }, { b: 'FUL', m: 1, c: [[0.075, 0.44, 0.17], [0.078, 0.24, 0.16]], r: [0.066, 0.036], k: 0.05 }, { b: 'FLL', m: 1, c: [[0.078, 0.23, 0.16], [0.078, 0.05, 0.165]], r: [0.032, 0.025], k: 0.015 }, { b: 'FFL', m: 1, c: [[0.078, 0.028, 0.168], [0.078, 0.026, 0.205]], r: [0.03, 0.028], k: 0.015 },
    { b: 'HUL', m: 1, c: [[0.07, 0.43, -0.25], [0.075, 0.28, -0.22]], r: [0.085, 0.052], k: 0.05 }, { b: 'HUL', m: 1, c: [[0.075, 0.27, -0.23], [0.075, 0.18, -0.31]], r: [0.045, 0.026], k: 0.03 }, { b: 'HLL', m: 1, c: [[0.075, 0.175, -0.31], [0.075, 0.05, -0.29]], r: [0.025, 0.023], k: 0.015 }, { b: 'HFL', m: 1, c: [[0.075, 0.028, -0.285], [0.075, 0.026, -0.25]], r: [0.03, 0.028], k: 0.015 }],
    bones: [['hips', null, [0, 0.46, -0.2]], ['chest', 'hips', [0, 0.48, 0.02]], ['neck', 'chest', [0, 0.54, 0.24]], ['head', 'neck', [0, 0.67, 0.34]], ['jaw', 'head', [0, 0.665, 0.41]], ['tail', 'hips', [0, 0.52, -0.33]], ['FUL', 'chest', [0.075, 0.41, 0.17], 1], ['FLL', 'FUL', [0.078, 0.23, 0.16], 1], ['FFL', 'FLL', [0.078, 0.05, 0.165], 1], ['HUL', 'hips', [0.07, 0.40, -0.25], 1], ['HLL', 'HUL', [0.075, 0.175, -0.31], 1], ['HFL', 'HLL', [0.075, 0.05, -0.29], 1]],
    paint(x, y, z, b) { if (b === 'head' && Math.hypot(Math.abs(x) - 0.043, y - 0.733, z - 0.462) < 0.028) return ['#8a5a26', 0.002]; if (b === 'tail') return [L, 0.035]; if (b === 'jaw' || (b === 'head' && z > 0.46)) return [L, 0.005]; if (b === 'head') return [D, 0.008]; if (/^[FH][LF]/.test(b)) return [L, 0.006]; if (y < 0.42 || (z > 0.27 && y < 0.6)) return [L, 0.024]; return [D, 0.017]; } });
  eye(A, 0.043, 0.733, 0.462, 0.0165, 0x7a4c1c); for (const s of [1, -1]) { const g = new THREE.Group(); g.add(ball(0.045, std(0xa56a26, { roughness: 1 }), [0.42, 1.25, 0.8])); A.on('head', g, [s * 0.088, 0.70, 0.36]); g.rotation.z = s * 0.18; }
  const n = ball(0.018, new THREE.MeshPhysicalMaterial({ color: 0x120b08, roughness: 0.25, clearcoat: 1 }), [1.2, 0.85, 0.8]); A.on('head', n, [0, 0.70, 0.58]); const col = new THREE.Mesh(new THREE.TorusGeometry(0.108, 0.013, 10, 32), std(0xd02a2a)); A.on('neck', col, [0, 0.60, 0.31]); col.rotation.x = 0.95 + Math.PI / 2 - 1.6; A.lick = () => {}; A.nose = [0, 0.7, 0.58]; A.kind = 'dog'; A.mad(-0.3); return A; }
