// props for "What Happens If You Get Struck By Lightning": storm, rain, bolt, steam, current paths, fern marks, EKG, house
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

let _gt;
const gtex = () => (_gt = _gt || glowTexture());

// stormy sky on the stage's sky dome
export function stormSky(scene, k = 1) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x0a1020); u.mid.value.set(0x1c2c46); u.horizon.value.set(0x40597a); u.floorC.value.set(0x1a2433);
  scene.children.filter(o => o.isDirectionalLight).forEach(o => { o.intensity *= 0.7 * k; o.color.set(0xbfd4ff); });
  scene.children.filter(o => o.isHemisphereLight).forEach(o => { o.intensity *= 0.7; o.color.set(0x9fb6e0); });
}

// wet street: dark glossy floor that reflects the flash
export function wetGround(scene, size = 30) {
  const g = new THREE.Mesh(new THREE.CircleGeometry(size, 64), new THREE.MeshPhysicalMaterial({ color: 0x2a3444, roughness: 0.18, metalness: 0.2, clearcoat: 1, clearcoatRoughness: 0.05 }));
  g.rotation.x = -Math.PI / 2; g.position.y = 0.002; g.receiveShadow = true; scene.add(g);
  // puddle rings
  return g;
}

// big soft storm clouds overhead
export function clouds(scene, { y = 9, n = 26, spread = 14, seed = 3 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0x3a4660, roughness: 1, emissive: 0x6080c0, emissiveIntensity: 0 });
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), mat);
    m.position.set((r() - 0.5) * spread, y + r() * 1.5, (r() - 0.5) * spread - 3);
    m.scale.set(1.5 + r() * 2.5, 0.8 + r() * 0.8, 1.5 + r() * 2);
    g.add(m);
  }
  g.mat = mat; scene.add(g); return g;
}

// falling rain streaks (instanced), deterministic in t
export function rain(scene, { n = 900, area = 6, h = 8, center = new THREE.Vector3(), speed = 9, seed = 5 } = {}) {
  const r = rng(seed);
  const geo = new THREE.CylinderGeometry(0.0025, 0.0025, 0.22, 4);
  const mat = new THREE.MeshBasicMaterial({ color: 0xcfe3ff, transparent: true, opacity: 0.45, depthWrite: false });
  const im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false;
  const P = []; for (let i = 0; i < n; i++) P.push([(r() - 0.5) * area, r() * h, (r() - 0.5) * area]);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.12, 0, 0.05));
  im.update = (t) => {
    for (let i = 0; i < n; i++) {
      const p = P[i]; const y = ((p[1] - t * speed) % h + h) % h;
      m4.compose(new THREE.Vector3(center.x + p[0], center.y + y, center.z + p[2]), q, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(i, m4);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  im.update(0); scene.add(im); return im;
}

// jagged lightning bolt from a to b with branches; .set(progress 0..1, brightness)
export function bolt(a, b, { seed = 7, jag = 0.25, segs = 22, branches = 5, width = 0.02, haloK = 4 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  const core = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.7, 2.2), toneMapped: false, transparent: true });
  const halo = new THREE.MeshBasicMaterial({ color: 0x9fc4ff, toneMapped: false, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false });
  const path = (p0, p1, n, j) => {
    const pts = [p0.clone()]; const d = p1.clone().sub(p0);
    for (let i = 1; i < n; i++) { const u = i / n; const p = p0.clone().addScaledVector(d, u); const s = j * d.length() / n * 2.2; p.x += (r() - 0.5) * s; p.z += (r() - 0.5) * s; p.y += (r() - 0.5) * s * 0.3; pts.push(p); }
    pts.push(p1.clone()); return pts;
  };
  const strands = [];
  const addStrand = (pts, w, from) => {
    const c = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.1);
    const m1 = new THREE.Mesh(new THREE.TubeGeometry(c, pts.length * 4, w, 6), core);
    const m2 = new THREE.Mesh(new THREE.TubeGeometry(c, pts.length * 4, w * haloK, 6), halo);
    g.add(m1, m2); strands.push({ m: [m1, m2], from, n: m1.geometry.index.count });
  };
  const main = path(a, b, segs, jag); addStrand(main, width, 0);
  for (let k = 0; k < branches; k++) {
    const i = 2 + Math.floor(r() * (segs - 6)); const p0 = main[i];
    const dir = b.clone().sub(a).normalize().multiplyScalar(a.distanceTo(b) * (0.12 + r() * 0.18));
    const p1 = p0.clone().add(dir).add(new THREE.Vector3((r() - 0.5) * 2, 0, (r() - 0.5) * 2).multiplyScalar(a.distanceTo(b) * 0.15));
    addStrand(path(p0, p1, 7, jag * 1.4), width * 0.5, i / segs);
  }
  const flare = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color: 0xcfe0ff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  flare.position.copy(b); flare.scale.setScalar(a.distanceTo(b) * 0.25); g.add(flare);
  g.set = (prog, bright = 1) => {
    for (const s of strands) {
      const u = Math.max(0, Math.min(1, (prog - s.from) / Math.max(0.05, 1 - s.from)));
      const cnt = Math.floor(s.n * u / 6) * 6;
      s.m.forEach(m => { m.geometry.setDrawRange(0, cnt); m.visible = cnt > 0 && bright > 0.01; });
    }
    core.opacity = Math.min(1, bright); halo.opacity = 0.35 * bright;
    flare.visible = prog >= 1 && bright > 0.01; flare.material.opacity = bright;
  };
  g.set(1, 1); g.main = main; return g;
}

// electric current flowing along a path: bright dashes that travel; .update(t, amount)
export function currentPath(pts, { radius = 0.006, color = 0x9fe8ff, speed = 1.6, dash = 9 } = {}) {
  const curve = new THREE.CatmullRomCurve3(pts);
  const mat = new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 }, uA: { value: 1 }, uC: { value: new THREE.Color(color) }, uD: { value: dash }, uS: { value: speed } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform float uT, uA, uD, uS; uniform vec3 uC; varying vec2 vUv;
      void main(){ float f = fract(vUv.x*uD - uT*uS); float d = smoothstep(0.0,0.15,f)*smoothstep(0.7,0.25,f);
        float head = step(vUv.x, uA); gl_FragColor = vec4(uC*(1.5+2.0*d), (0.35+0.65*d)*head); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false,
  });
  const m = new THREE.Mesh(new THREE.TubeGeometry(curve, pts.length * 12, radius, 6), mat);
  m.curve = curve; m.renderOrder = 5;
  m.update = (t, a = 1) => { mat.uniforms.uT.value = t; mat.uniforms.uA.value = a; m.visible = a > 0.001; };
  return m;
}

// soft white steam puffs bursting off points; .update(dt)
export function steam(points, { n = 8, rise = 0.6, size = 0.18, seed = 9, life = 1.4 } = {}) {
  const r = rng(seed), g = new THREE.Group(), S = [];
  for (const p of points) for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color: 0xf4f8ff, transparent: true, depthWrite: false, opacity: 0 }));
    g.add(s); S.push({ s, p: p.clone(), v: new THREE.Vector3((r() - 0.5) * 0.5, rise * (0.6 + r() * 0.8), (r() - 0.5) * 0.5), d: r() * 0.35, L: life * (0.6 + r() * 0.6), z: size * (0.6 + r() * 0.8) });
  }
  g.update = (t) => {
    for (const q of S) {
      const tt = t - q.d; const u = tt / q.L;
      if (tt < 0 || u > 1) { q.s.visible = false; continue; }
      q.s.visible = true; q.s.position.copy(q.p).addScaledVector(q.v, tt * (1 - u * 0.4));
      q.s.scale.setScalar(q.z * (0.4 + u * 1.6)); q.s.material.opacity = 0.75 * Math.sin(Math.PI * Math.min(1, u * 1.3)) * (1 - u * 0.5);
    }
  };
  g.update(-1); return g;
}

// Lichtenberg "lightning flower": branching fern drawn on skin; returns {tex, draw(progress)}
export function fernTexture({ size = 1024, skin = '#a8714f', seed = 11 } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const x = c.getContext('2d'); const r = rng(seed);
  const segs = [];
  const grow = (px, py, ang, len, w, depth, t0) => {
    if (depth > 5 || len < 6) return;
    const n = 6;
    let cx = px, cy = py, a = ang, t = t0;
    for (let i = 0; i < n; i++) {
      a += (r() - 0.5) * 0.5; const nx = cx + Math.cos(a) * len / n, ny = cy + Math.sin(a) * len / n;
      segs.push([cx, cy, nx, ny, w * (1 - i / n * 0.5), t]); t += 0.02 + depth * 0.004;
      if (r() < 0.55) grow(nx, ny, a + (r() < 0.5 ? 1 : -1) * (0.5 + r() * 0.6), len * 0.55, w * 0.6, depth + 1, t);
      cx = nx; cy = ny;
    }
  };
  for (let k = 0; k < 3; k++) grow(size * (0.35 + k * 0.15), size * 0.02, Math.PI / 2 + (k - 1) * 0.25, size * 0.75, size * 0.02, 0, 0);
  const tmax = segs.reduce((m, s) => Math.max(m, s[5]), 0); console.log("fern segs", segs.length);
  // skin base with pores/freckles
  const base = document.createElement('canvas'); base.width = base.height = size; const b = base.getContext('2d');
  b.fillStyle = skin; b.fillRect(0, 0, size, size);
  for (let i = 0; i < 6000; i++) { b.fillStyle = `rgba(${r() < 0.5 ? '60,30,20' : '255,220,200'},${0.03 + r() * 0.05})`; b.beginPath(); b.arc(r() * size, r() * size, 1 + r() * 3, 0, 7); b.fill(); }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  let last = -1;
  const draw = (p) => {
    const lim = p * tmax; if (Math.abs(lim - last) < 1e-4) return; last = lim;
    x.drawImage(base, 0, 0); x.lineCap = 'round';
    for (const pass of [[1.0, 'rgba(255,70,80,0.12)', 3], [1.0, 'rgba(200,35,50,0.9)', 0.8]]) {
      x.strokeStyle = pass[1];
      for (const s of segs) { if (s[5] > lim) continue; x.lineWidth = s[4] * pass[2]; x.beginPath(); x.moveTo(s[0], s[1]); x.lineTo(s[2], s[3]); x.stroke(); }
    }
    tex.needsUpdate = true;
  };
  draw(0); return { tex, draw, canvas: c };
}

// heart monitor screen (canvas): beats then flatline; .draw(t, stopAt)
export function ekgScreen(w = 0.9, h = 0.5) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 560; const x = c.getContext('2d');
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  const frame = new THREE.Mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.04), new THREE.MeshPhysicalMaterial({ color: 0xdfe6ee, roughness: 0.3, clearcoat: 1 }));
  frame.position.z = -0.025; m.add(frame);
  const beat = (u) => { const f = u % 1; return f < 0.08 ? Math.sin(f / 0.08 * Math.PI) * 0.08 : f < 0.12 ? -(f - 0.08) / 0.04 * 0.15 : f < 0.16 ? -0.15 + (f - 0.12) / 0.04 * 1.15 : f < 0.2 ? 1 - (f - 0.16) / 0.04 * 1.25 : f < 0.24 ? -0.25 + (f - 0.2) / 0.04 * 0.25 : f > 0.4 && f < 0.55 ? Math.sin((f - 0.4) / 0.15 * Math.PI) * 0.18 : 0; };
  m.draw = (t, stopAt = 99, sweep = 2.2) => {
    x.fillStyle = '#04140e'; x.fillRect(0, 0, 1024, 560);
    x.strokeStyle = 'rgba(40,255,140,0.08)'; x.lineWidth = 2;
    for (let i = 0; i < 1024; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 560); x.stroke(); }
    for (let i = 0; i < 560; i += 64) { x.beginPath(); x.moveTo(0, i); x.lineTo(1024, i); x.stroke(); }
    const dead = t > stopAt;
    x.shadowColor = dead ? '#ff3040' : '#30ff90'; x.shadowBlur = 24; x.strokeStyle = dead ? '#ff5060' : '#4dff9e'; x.lineWidth = 7; x.beginPath();
    for (let i = 0; i <= 1024; i += 4) {
      const tt = t - (1024 - i) / 1024 * sweep; const y = tt > stopAt ? 0 : beat(tt * 1.3);
      const py = 300 - y * 220; i ? x.lineTo(i, py) : x.moveTo(i, py);
    }
    x.stroke(); x.shadowBlur = 0;
    x.fillStyle = dead ? '#ff5060' : '#4dff9e'; x.font = '900 86px Montserrat, sans-serif'; x.fillText(dead ? '0' : '72', 820, 110);
    x.font = '700 40px Montserrat, sans-serif'; x.fillText('BPM', 840, 160);
    tex.needsUpdate = true;
  };
  m.draw(0); return m;
}

// little house with a glowing open doorway and a door that can swing shut (door.set(0 open..1 shut))
export function house() {
  const g = new THREE.Group();
  const wall = new THREE.MeshStandardMaterial({ color: 0xe9d9c0, roughness: 0.8 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(3, 2.4, 2.4), wall); body.position.y = 1.2; g.add(body);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.3, 4), new THREE.MeshStandardMaterial({ color: 0xb4432e, roughness: 0.6 })); roof.position.y = 3.05; roof.rotation.y = Math.PI / 4; roof.scale.set(1.0, 1, 0.8); g.add(roof);
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.9), new THREE.MeshBasicMaterial({ color: 0xffc46a, toneMapped: false })); hole.position.set(0, 0.95, 1.205); g.add(hole);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), new THREE.MeshBasicMaterial({ color: 0xffd38a, toneMapped: false })); win.position.set(0.95, 1.4, 1.205); g.add(win);
  const pivot = new THREE.Group(); pivot.position.set(-0.45, 0, 1.21); g.add(pivot);
  const door = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.9, 0.06), new THREE.MeshPhysicalMaterial({ color: 0x2f6fd0, roughness: 0.4, clearcoat: 0.6 })); door.position.set(0.45, 0.95, 0); pivot.add(door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.04, 12, 8), new THREE.MeshStandardMaterial({ color: 0xffd24a, metalness: 1, roughness: 0.3 })); knob.position.set(0.35, 0, 0.05); door.add(knob);
  const light = new THREE.PointLight(0xffb060, 4, 6, 1.5); light.position.set(0, 1.2, 1.6); g.add(light);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.set = (u) => { pivot.rotation.y = -1.9 * (1 - u); light.intensity = 4 * (1 - u); };
  g.set(0); return g;
}
