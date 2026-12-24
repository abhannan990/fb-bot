// Open sea for the D-Day swimming tanks (24 Dec 2026): GPU wave surface with the same height function in JS (so tanks ride the waves),
// holes cut where a canvas screen keeps the water out, foam on crests and round the hulls. Plus the canvas flotation screen itself.
import * as THREE from 'three';
import { noiseTex } from './tankkit.js';
const G = 9.81, WV = [[1, 0.25, 0.30, 0.42, 0.0], [0.85, -0.5, 0.47, 0.22, 1.7], [0.4, 0.9, 0.72, 0.13, 4.1], [-0.3, 0.95, 1.15, 0.07, 2.2], [0.95, 0.6, 1.9, 0.035, 5.0]].map(([x, z, k, a, p]) => { const l = Math.hypot(x, z); return [x / l, z / l, k, a, p]; });
const pk = s => 2 * Math.pow((s + 1) / 2, 1.5) - 0.85;   // sharper crests, flat troughs
export const waveAt = (x, z, t, A = 1) => { let y = 0; for (const [dx, dz, k, a, p] of WV) y += a * pk(Math.sin(k * (dx * x + dz * z) - Math.sqrt(G * k) * t + p)); return y * A; };
export const AX = 3.35, BZ = 1.72, NE = 3.0;   // canvas footprint (superellipse)
export function sea(scene, { A = 1, color = 0x1d3436, op = 1, holes = 6, size = 330 } = {}) {
  const S = 230, g = new THREE.PlaneGeometry(2, 2, S, S); g.rotateX(-Math.PI / 2); const P = g.attributes.position; const f = v => Math.sign(v) * Math.pow(Math.abs(v), 2.3) * size;
  for (let i = 0; i < P.count; i++) P.setXYZ(i, f(P.getX(i)), 0, f(P.getZ(i))); g.computeBoundingSphere(); g.boundingSphere.radius = 1e4;
  const U = { uT: { value: 0 }, uA: { value: A }, uO: { value: new THREE.Vector2() }, uH: { value: [...Array(holes)].map(() => new THREE.Vector4(0, 0, 0, 0)) } };
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: 0.16, metalness: 0, ior: 1.33, transparent: true, opacity: op, envMapIntensity: 0.9, side: THREE.DoubleSide });
  const W = WV.map(([dx, dz, k, a, p]) => `{ float s = sin(${k.toFixed(4)} * dot(vec2(${dx.toFixed(4)}, ${dz.toFixed(4)}), p) - ${Math.sqrt(G * k).toFixed(4)} * uT + ${p.toFixed(3)}); y += ${a.toFixed(4)} * (2.0 * pow((s + 1.0) * 0.5, 1.5) - 0.85); }`).join('\n');
  m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\nuniform float uT, uA; uniform vec2 uO; varying vec3 vP; float wv(vec2 p){ float y = 0.0; ${W} return y * uA; }`)
      .replace('#include <beginnormal_vertex>', 'vec2 wp = position.xz + uO; float fd = 1.0 - smoothstep(60.0, 190.0, length(position.xz)); float h0 = wv(wp) * fd; vec3 objectNormal = normalize(vec3(-(wv(wp + vec2(0.08, 0.0)) * fd - h0) / 0.08, 1.0, -(wv(wp + vec2(0.0, 0.08)) * fd - h0) / 0.08));')
      .replace('#include <begin_vertex>', 'vec3 transformed = vec3(wp.x, h0, wp.y); vP = transformed;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uT, uA; uniform vec4 uH[${holes}]; varying vec3 vP;
      float hh(vec2 p){ p = fract(p * vec2(0.1031, 0.1137)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }
      float rip(vec2 p){ return vn(p * 1.7 + uT * vec2(0.9, 0.35)) * 0.6 + vn(p * 4.1 - uT * vec2(0.6, 1.1)) * 0.3; }
      float foamK = 0.0;`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
      for (int i = 0; i < ${holes}; i++) { if (uH[i].w < 0.5) continue; vec2 d = vP.xz - uH[i].xy; float c = cos(uH[i].z), s = sin(uH[i].z); vec2 l = vec2(c * d.x - s * d.y, s * d.x + c * d.y); float e = pow(pow(abs(l.x) / ${AX.toFixed(2)}, ${NE.toFixed(1)}) + pow(abs(l.y) / ${BZ.toFixed(2)}, ${NE.toFixed(1)}), ${(1 / NE).toFixed(4)});
        if (e < 1.035) discard; float br = vn(vP.xz * 3.2 + uT * 0.8); float lace = vn(vP.xz * 6.5 - uT * 0.7) * 0.6 + vn(vP.xz * 14.0 + uT) * 0.4; foamK = max(foamK, (1.0 - smoothstep(1.03, 1.10 + 0.30 * br, e)) * smoothstep(0.25, 0.62, lace + 0.35 * (1.0 - smoothstep(1.03, 1.12, e))) * 0.9); float wk = (1.0 - smoothstep(0.0, 1.3 + 0.10 * max(0.0, -l.x - 3.0), abs(l.y))) * step(l.x, -2.9) * exp((l.x + 2.9) * 0.16); foamK = max(foamK, wk * smoothstep(0.38, 0.75, lace) * 0.75); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
      float cr = smoothstep(0.42, 0.95, vP.y / max(uA, 0.25)) * uA; float pat = vn(vP.xz * 1.1 + uT * 0.25) * 0.6 + vn(vP.xz * 4.7) * 0.4; pat = pat * 0.6 + vn(vP.xz * 11.0) * 0.4; foamK = max(foamK, cr * smoothstep(0.5, 0.74, pat) * 0.8);
      float dF = length(cameraPosition - vP); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 2.1 + vec3(0.0, 0.03, 0.025), clamp(vP.y * 0.55 + 0.2, 0.0, 1.0)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.84, 0.84), clamp(foamK, 0.0, 1.0)); diffuseColor.a = max(diffuseColor.a, foamK);`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.9, clamp(foamK, 0.0, 1.0));')
      .replace('#include <normal_fragment_maps>', `float ra = 0.30 * exp(-length(vViewPosition) * 0.03); float r0 = rip(vP.xz); vec3 rn = vec3(-(rip(vP.xz + vec2(0.06, 0.0)) - r0) / 0.06 * ra, 0.0, -(rip(vP.xz + vec2(0.0, 0.06)) - r0) / 0.06 * ra); normal = normalize(normal + (viewMatrix * vec4(rn, 0.0)).xyz);`); };
  m.customProgramCacheKey = () => `sea${holes}`;
  const M = new THREE.Mesh(g, m); M.frustumCulled = false; M.receiveShadow = true; M.renderOrder = -5; M.userData.noClip = true; scene.add(M);
  return { M, U, h: (x, z) => waveAt(x, z, U.uT.value, U.uA.value), tick(t, cx = 0, cz = 0) { U.uT.value = t; U.uO.value.set(Math.round(cx), Math.round(cz)); }, hole(i, x, z, ry, on = 1) { U.uH.value[i].set(x, z, ry, on); } };
}

// ---------- the canvas screen: boat-shaped wall, steel hoops, rubber air tubes. set(h 0..1 raised, fold 0..1 caved in, t) ----------
const NU = 96, NR = 12, Y0 = 1.28, HH = 1.78;
const foot = a => { const c = Math.cos(a), s = Math.sin(a); return [AX * Math.sign(c) * Math.pow(Math.abs(c), 2 / NE), BZ * Math.sign(s) * Math.pow(Math.abs(s), 2 / NE)]; };
export function screen({ color = 0x7c7a52 } = {}) {
  const g = new THREE.Group(), st = { h: 1, fold: 0, t: 0 };
  const pt = (a, v, out) => { const [x, z] = foot(a); const bul = 1 + 0.028 * Math.abs(Math.sin(v * Math.PI * 3)) * st.h; const side = Math.max(0, Math.cos(a - 1.15)), f = st.fold, k = f * v * v * (0.25 + 0.95 * side); const flut = 0.03 * v * Math.sin(a * 9 + st.t * 9) * (0.25 + f * 2.2);
    const kx = (1 - (1 - v) * 0.10 * 0 - k * 0.62) * bul, y = Y0 + HH * v * (0.09 + 0.91 * st.h) * (1 - k * 0.62) + flut * 0.6; return out.set(x * kx + (f ? -k * 0.5 : 0), y, z * kx - k * 1.05 + flut); };
  const geo = new THREE.BufferGeometry(), N = (NU + 1) * (NR + 1), P = new Float32Array(N * 3), uv = new Float32Array(N * 2), ix = [];
  for (let j = 0; j <= NR; j++) for (let i = 0; i <= NU; i++) { const q = j * (NU + 1) + i; uv[q * 2] = i / NU * 8; uv[q * 2 + 1] = j / NR; if (i < NU && j < NR) ix.push(q, q + NU + 1, q + 1, q + 1, q + NU + 1, q + NU + 2); }
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(ix);
  const mat = new THREE.MeshStandardMaterial({ color, map: noiseTex('#d8d4c0', '#a8a48c', { seed: 21, blobs: 1500, rep: 1, streak: 1 }), roughness: 0.92, metalness: 0, side: THREE.DoubleSide, transparent: false });
  const cloth = new THREE.Mesh(geo, mat); cloth.castShadow = cloth.receiveShadow = true; cloth.frustumCulled = false; g.add(cloth);
  { const sh = new THREE.Shape(); for (let i = 0; i <= 72; i++) { const [x, z] = foot(i / 72 * 6.28319); sh[i ? 'lineTo' : 'moveTo'](x, -z); } const fl = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshStandardMaterial({ color: 0x3a3c28, roughness: 0.95, side: THREE.DoubleSide })); fl.rotation.x = -Math.PI / 2; fl.position.y = Y0 + 0.01; fl.receiveShadow = true; g.add(fl); }   // sealed to the hull all round
  const steel = new THREE.MeshStandardMaterial({ color: 0x4a4a34, roughness: 0.6, metalness: 0.5 }), rub = new THREE.MeshStandardMaterial({ color: 0x24241f, roughness: 0.6, emissive: 0x3ab4ff, emissiveIntensity: 0 });
  const cyl = new THREE.CylinderGeometry(1, 1, 1, 8), hoops = new THREE.InstancedMesh(cyl, steel, NU * 3), tubes = new THREE.InstancedMesh(cyl, rub, 36 * 8); for (const o of [hoops, tubes]) { o.frustumCulled = false; o.castShadow = true; g.add(o); }
  const A = new THREE.Vector3(), B = new THREE.Vector3(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), D = new THREE.Vector3(), M = new THREE.Matrix4(), S = new THREE.Vector3(), C = new THREE.Vector3();
  const rod = (im, n, r) => { D.copy(B).sub(A); const L = D.length() || 1e-4; Q.setFromUnitVectors(UP, D.divideScalar(L)); M.compose(C.copy(A).lerp(B, 0.5), Q, S.set(r, L * 1.03, r)); im.setMatrixAt(n, M); };
  g.traverse(o => { o.userData.noClip = true; });
  const set = (h, fold = 0, t = 0, { glow = 0, clear = 0 } = {}) => { st.h = h; st.fold = fold; st.t = t; let q = 0; for (let j = 0; j <= NR; j++) for (let i = 0; i <= NU; i++) { pt(i / NU * Math.PI * 2, j / NR, A); P[q++] = A.x; P[q++] = A.y; P[q++] = A.z; } geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
    let n = 0; for (const v of [0.34, 0.67, 1]) for (let i = 0; i < NU; i++) { pt(i / NU * 6.28319, v, A); pt((i + 1) / NU * 6.28319, v, B); rod(hoops, n++, v === 1 ? 0.034 : 0.02); }
    n = 0; for (let i = 0; i < 36; i++) for (let j = 0; j < 8; j++) { const a = i / 36 * 6.28319; pt(a, j / 8, A); pt(a, (j + 1) / 8, B); const f = foot(a), ox = f[0] * 0.026, oz = f[1] * 0.045; A.x -= ox; B.x -= ox; A.z -= oz; B.z -= oz; rod(tubes, n++, 0.045); }
    hoops.instanceMatrix.needsUpdate = tubes.instanceMatrix.needsUpdate = true; rub.emissiveIntensity = glow; mat.transparent = clear > 0; mat.opacity = 1 - clear; mat.depthWrite = clear < 0.05; mat.needsUpdate = mat.userData.c !== (clear > 0); mat.userData.c = clear > 0; };
  set(1); return { g, set, top: Y0 + HH };
}
// two bronze propellers at the stern
export function props() { const g = new THREE.Group(), R = []; const br = new THREE.MeshStandardMaterial({ color: 0xc08a3a, metalness: 0.85, roughness: 0.32, side: THREE.DoubleSide }), st = new THREE.MeshStandardMaterial({ color: 0x3c3c30, metalness: 0.5, roughness: 0.6 });
  const sh = new THREE.Shape(); sh.moveTo(0.02, 0); sh.bezierCurveTo(0.16, 0.1, 0.17, 0.3, 0.03, 0.36); sh.bezierCurveTo(-0.1, 0.32, -0.1, 0.12, -0.03, 0); const bg = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: false });
  for (const z of [-0.62, 0.62]) { const p = new THREE.Group(); p.position.set(-3.28, 0.72, z); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.22, 20), br); hub.rotation.z = Math.PI / 2; p.add(hub); for (let i = 0; i < 3; i++) { const w = new THREE.Group(); w.rotation.x = i * 2.0944; const b = new THREE.Mesh(bg, br); b.rotation.y = Math.PI / 2 + 0.55; b.castShadow = true; w.add(b); p.add(w); }
    const ax = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.6, 12), st); ax.rotation.z = Math.PI / 2; ax.position.set(-2.95, 0.72, z); g.add(ax); const gd = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.022, 10, 40), st); gd.rotation.y = Math.PI / 2; gd.position.copy(p.position); g.add(gd); g.add(p); R.push(p); }
  g.traverse(o => { o.userData.noClip = true; }); return { g, spin(t) { R.forEach((p, i) => { p.rotation.x = t * (i ? 13 : -13); }); } }; }
