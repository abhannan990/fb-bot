// Props + body insides for "What happens if you swallow gum"
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// wet pink flesh with veins and folds
let _flesh = null;
export function fleshTex() {
  if (_flesh) return _flesh;
  const r = rng(31);
  const col = canvasTex(512, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#e2566a'); gr.addColorStop(1, '#c8384f');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,${150 + r() * 60},${160 + r() * 40},${0.05 + r() * 0.08})`; const s = 4 + r() * 22; g.beginPath(); g.arc(r() * w, r() * h, s, 0, 7); g.fill(); }
    g.lineCap = 'round';
    for (let i = 0; i < 26; i++) {           // veins
      let x = r() * w, y = r() * h, a = r() * 7; g.strokeStyle = `rgba(${120 + r() * 40},20,60,${0.25 + r() * 0.25})`; g.lineWidth = 1 + r() * 3;
      g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 14; k++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 14; y += Math.sin(a) * 14; g.lineTo(x, y); }
      g.stroke();
    }
  }, [2, 2]);
  const bump = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) { const v = 90 + r() * 90; g.fillStyle = `rgba(${v},${v},${v},0.35)`; g.beginPath(); g.ellipse(r() * w, r() * h, 3 + r() * 14, 2 + r() * 6, r() * 3, 0, 7); g.fill(); }
  }, [3, 3], false);
  _flesh = { col, bump };
  return _flesh;
}
export function fleshMat(o = {}) {
  const T = fleshTex();
  return new THREE.MeshPhysicalMaterial({ map: T.col, bumpMap: T.bump, bumpScale: 3, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.15, sheen: 0.5, sheenColor: new THREE.Color(0xff9aa8), ...o });
}

// ---------- gum ----------
export const GUM_PINK = 0xff3f8e;
export function gumMat(glow = 0.12) {
  return new THREE.MeshPhysicalMaterial({ color: GUM_PINK, roughness: 0.32, clearcoat: 0.7, clearcoatRoughness: 0.25, sheen: 0.6, sheenColor: new THREE.Color(0xffc0de), emissive: 0xff1f6e, emissiveIntensity: glow });
}
export function gumPiece(r = 0.02, seed = 3, mat = gumMat()) {
  const g = new THREE.SphereGeometry(r, 40, 28);
  const p = g.attributes.position, R = rng(seed), ph = [R() * 6, R() * 6, R() * 6];
  for (let i = 0; i < p.count; i++) {
    const v = new THREE.Vector3().fromBufferAttribute(p, i).normalize();
    const n = 1 + 0.1 * Math.sin(v.x * 5 + ph[0]) * Math.sin(v.y * 4 + ph[1]) + 0.07 * Math.sin(v.z * 7 + ph[2]) + 0.03 * Math.sin(v.x * 13 + v.y * 11);
    p.setXYZ(i, v.x * r * n * 1.1, v.y * r * n * 0.82, v.z * r * n);
  }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true;
  return m;
}
// stick of gum in a wrapper and the pack
export function gumStick(mat = gumMat(0.05)) {
  const g = new THREE.Group();
  const s = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.07, 0.003), mat); g.add(s);
  return g;
}
export function gumPack() {
  const g = new THREE.Group();
  const lbl = canvasTex(256, 128, (c, w, h) => {
    c.fillStyle = '#ff3f8e'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffffff'; c.fillRect(0, h * 0.36, w, h * 0.28);
    c.fillStyle = '#ff3f8e'; c.font = 'bold 34px sans-serif'; c.textAlign = 'center'; c.fillText('GUM', w / 2, h * 0.6);
  });
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.03, 0.02), [
    new THREE.MeshStandardMaterial({ color: 0xff3f8e }), new THREE.MeshStandardMaterial({ color: 0xff3f8e }),
    new THREE.MeshStandardMaterial({ color: 0xffffff }), new THREE.MeshStandardMaterial({ color: 0xffffff }),
    new THREE.MeshPhysicalMaterial({ map: lbl, roughness: 0.3, clearcoat: 0.6 }), new THREE.MeshPhysicalMaterial({ map: lbl, roughness: 0.3, clearcoat: 0.6 }),
  ]);
  box.castShadow = true; g.add(box);
  return g;
}

// ---------- glow helpers ----------
let _gt = null;
export function glow(color, size) {
  _gt = _gt || glowTexture();
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: _gt, color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  s.scale.setScalar(size); return s;
}

// x-ray glass: fresnel rim, nearly clear in the middle
export function xrayMat(color = 0x7fe8ff, base = 0.05, rim = 0.85) {
  return new THREE.ShaderMaterial({
    uniforms: { uC: { value: new THREE.Color(color) }, uBase: { value: base }, uRim: { value: rim } },
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uC; uniform float uBase, uRim; varying vec3 vN; varying vec3 vV;
      void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.2); gl_FragColor = vec4(uC*(0.6+f*1.4), uBase + f*uRim); }`,
    transparent: true, depthWrite: false, side: THREE.FrontSide, blending: THREE.NormalBlending,
  });
}
export function toXray(root, color) {
  const m = xrayMat(color);
  root.traverse(o => { if (o.isMesh) { o.material = m; o.castShadow = false; o.renderOrder = 2; } });
  return m;
}

// ---------- organs (sizes in metres, for the kid's body) ----------
export function heart() {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xd8102e, roughness: 0.3, clearcoat: 1, emissive: 0x900010, emissiveIntensity: 0.6 });
  const a = new THREE.Mesh(new THREE.SphereGeometry(0.03, 32, 24), mat); a.position.set(-0.016, 0.01, 0); g.add(a);
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.03, 32, 24), mat); b.position.set(0.016, 0.01, 0); g.add(b);
  const c = new THREE.Mesh(new THREE.ConeGeometry(0.041, 0.06, 32), mat); c.rotation.z = Math.PI; c.position.y = -0.024; g.add(c);
  const ao = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.007, 10, 24, Math.PI), new THREE.MeshPhysicalMaterial({ color: 0xc02040, roughness: 0.3, clearcoat: 1 }));
  ao.position.set(0.004, 0.04, 0); g.add(ao);
  g.rotation.z = -0.35;
  return g;
}
// tube along a path; returns mesh + curve
export function tubeAlong(pts, radius, mat, seg = 200, closed = false) {
  const curve = new THREE.CatmullRomCurve3(pts, closed, 'centripetal');
  const geo = new THREE.TubeGeometry(curve, seg, radius, 20, closed);
  const m = new THREE.Mesh(geo, mat); m.curve = curve; return m;
}
// stomach: a bean / J bag (unit ~ 0.1 m)
export function stomachGeo(s = 0.1) {
  const g = new THREE.SphereGeometry(1, 64, 48);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const bulge = 1 + 0.25 * Math.max(0, -y);            // fuller at the bottom
    x *= 0.95 * bulge; z *= 0.6 * bulge; y *= 0.75;
    x += 0.35 * y * y - 0.15;                             // J bend
    p.setXYZ(i, x * s, y * s, z * s);
  }
  g.computeVertexNormals();
  return g;
}
// coiled small intestine inside the belly (local frame, metres)
export function intestinePath(w = 0.17, h = 0.13, rows = 5, seed = 4) {
  const R = rng(seed), pts = [];
  for (let r = 0; r < rows; r++) {
    const y = h / 2 - (r / (rows - 1)) * h;
    const dir = r % 2 ? -1 : 1;
    for (let k = 0; k <= 6; k++) {
      const u = k / 6;
      pts.push(new THREE.Vector3(dir * (u - 0.5) * w, y + Math.sin(u * Math.PI * 3 + r) * 0.008, (R() - 0.5) * 0.03 + Math.sin(u * 7 + r) * 0.012));
    }
  }
  return pts;
}

// ---------- effects ----------
// deterministic bubbles rising from a surface (instanced spheres)
export function bubbles(n, { area = 1, rise = 0.6, size = 0.03, color = 0xb8ff6a, seed = 5, life = 1.2, y0 = 0 } = {}) {
  const R = rng(seed);
  const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.05, transmission: 0.0, transparent: true, opacity: 0.75, clearcoat: 1, emissive: color, emissiveIntensity: 0.35 });
  const mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), mat, n);
  const D = []; for (let i = 0; i < n; i++) D.push([(R() - 0.5) * area, (R() - 0.5) * area, R() * life, size * (0.4 + R()), R() * 6]);
  const M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3();
  mesh.update = (t) => {
    for (let i = 0; i < n; i++) {
      const [x, z, off, s, ph] = D[i];
      const u = ((t + off) % life) / life;
      P.set(x + Math.sin(t * 3 + ph) * 0.01, y0 + u * rise, z);
      const sc = s * Math.sin(Math.min(1, u * 1.3) * Math.PI) ;
      S.setScalar(Math.max(0.0001, sc));
      M4.compose(P, q, S); mesh.setMatrixAt(i, M4);
    }
    mesh.instanceMatrix.needsUpdate = true;
  };
  mesh.update(0); mesh.frustumCulled = false;
  return mesh;
}
// acid pool: bright green shimmering surface
export function acidPool(radius = 2) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 } },
    vertexShader: `uniform float uT; varying vec2 vP; varying float vH; void main(){ vec3 p = position; vP = p.xy;
      float h = sin(p.x*7.0+uT*2.0)*0.012 + sin(p.y*9.0-uT*2.6)*0.01 + sin((p.x+p.y)*15.0+uT*4.0)*0.005; p.z += h; vH = h;
      gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform float uT; varying vec2 vP; varying float vH;
      void main(){ float c = 0.5+0.5*sin(vP.x*22.0+uT*3.0)*sin(vP.y*19.0-uT*2.0);
        vec3 col = mix(vec3(0.15,0.75,0.05), vec3(0.75,1.0,0.25), c*0.5 + vH*20.0);
        float caust = pow(0.5+0.5*sin(vP.x*40.0+sin(vP.y*30.0+uT*3.0)*2.0+uT), 8.0);
        col += vec3(0.6,1.0,0.4)*caust*0.35;
        gl_FragColor = vec4(col*1.15, 0.93); }`,
    transparent: true,
  });
  const m = new THREE.Mesh(new THREE.CircleGeometry(radius, 128), mat);
  m.rotation.x = -Math.PI / 2;
  m.update = t => { mat.uniforms.uT.value = t; };
  return m;
}
// steel nail
export function nail() {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xb8bcc4, metalness: 1, roughness: 0.3 });
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.3, 20), mat); g.add(sh);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.04, 20), mat); tip.rotation.z = Math.PI; tip.position.y = -0.17; g.add(tip);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.01, 32), mat); hd.position.y = 0.155; g.add(hd);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
// food bits riding through the gut
export function foodBit(kind, seed = 1) {
  const R = rng(seed);
  if (kind === 'pea') return new THREE.Mesh(new THREE.SphereGeometry(0.04 + R() * 0.01, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0x5fbf2a, roughness: 0.4, clearcoat: 0.6 }));
  if (kind === 'carrot') return new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 0.06, 2, 2, 2), new THREE.MeshPhysicalMaterial({ color: 0xff8a1a, roughness: 0.45, clearcoat: 0.5 }));
  return new THREE.Mesh(new THREE.DodecahedronGeometry(0.045), new THREE.MeshPhysicalMaterial({ color: 0xf2d27a, roughness: 0.6 }));  // bread crumb
}
// cartoon toilet seen from above
export function toilet() {
  const g = new THREE.Group();
  const white = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.15, clearcoat: 1 });
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(new THREE.Vector2(0.06 + 0.16 * Math.sin(u * Math.PI / 2), -0.3 + u * 0.3)); }
  pts.push(new THREE.Vector2(0.25, 0.0), new THREE.Vector2(0.27, 0.02), new THREE.Vector2(0.27, 0.04));
  const bowl = new THREE.Mesh(new THREE.LatheGeometry(pts, 64), white); bowl.material.side = THREE.DoubleSide; bowl.scale.z = 1.25; g.add(bowl);
  const seat = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.035, 16, 64), white); seat.rotation.x = Math.PI / 2; seat.position.y = 0.05; seat.scale.y = 1.25; g.add(seat);
  const water = new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT; varying vec2 vU; void main(){ vec2 p = vU-0.5; float r = length(p)*2.0; float a = atan(p.y,p.x);
      float sw = 0.5+0.5*sin(a*3.0 + r*14.0 - uT*9.0 + 3.0/(r+0.15)*uT*0.3);
      vec3 c = mix(vec3(0.25,0.7,0.95), vec3(0.85,0.97,1.0), sw*smoothstep(0.0,0.9,r));
      c = mix(vec3(0.05,0.25,0.45), c, smoothstep(0.0,0.35,r)); gl_FragColor = vec4(c,1.); }`,
  });
  const wat = new THREE.Mesh(new THREE.CircleGeometry(0.2, 64), water); wat.rotation.x = -Math.PI / 2; wat.position.y = -0.12; wat.scale.y = 1.25; g.add(wat);
  g.update = t => { water.uniforms.uT.value = t; };
  return g;
}
// gloved hand (blue nitrile) for the doctor
export function glove(side = 1) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x5aa8ff, roughness: 0.35, clearcoat: 0.6, sheen: 0.5 });
  const palm = new THREE.Mesh(new THREE.SphereGeometry(0.045, 32, 24), mat); palm.scale.set(0.9, 1.1, 0.5); g.add(palm);
  for (let i = 0; i < 4; i++) {
    const f = new THREE.Mesh(new THREE.CapsuleGeometry(0.011, 0.045, 6, 12), mat);
    f.position.set(-0.028 + i * 0.019, 0.07 - Math.abs(i - 1.5) * 0.006, 0.006); f.rotation.x = 0.5; g.add(f);
  }
  const th = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.04, 6, 12), mat); th.position.set(side * -0.045, 0.02, 0.02); th.rotation.z = side * 0.8; g.add(th);
  const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.042, 0.06, 24), mat); cuff.position.y = -0.07; g.add(cuff);
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.055, 0.4, 24), new THREE.MeshStandardMaterial({ color: 0x2bb3a0, roughness: 0.8 })); sleeve.position.y = -0.3; g.add(sleeve);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function forceps() {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xd8dce2, metalness: 1, roughness: 0.18 });
  const arms = [];
  for (const s of [-1, 1]) {
    const a = new THREE.Group(); g.add(a);
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.22, 0.004), mat); bar.position.y = 0.11; a.add(bar);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.004, 8, 20), mat); ring.position.set(s * 0.01, -0.015, 0); a.add(ring);
    arms.push([a, s]);
  }
  g.open = (v) => { for (const [a, s] of arms) a.rotation.z = -s * (0.03 + v * 0.12); };
  g.open(0);
  return g;
}
