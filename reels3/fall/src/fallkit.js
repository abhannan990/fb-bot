// Kit for "He Fell 18,000 Feet Without a Parachute" (Alkemade, March 1944): night sky over Germany, a burning RAF
// Lancaster (dark camo, twin oval fins), fire/smoke sprites, starfield, rushing cloud wisps, snowy pine forest, the wreck.
import * as THREE from 'three';
import { bomber, cloud, parachutePack } from './ballprops.js';
import { V } from './anim.js';

const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
export function glowTex(inner = 'rgba(255,220,160,1)', outer = 'rgba(255,120,40,0)', n = 128) {
  const c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d');
  const g = x.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2); g.addColorStop(0, inner); g.addColorStop(1, outer); x.fillStyle = g; x.fillRect(0, 0, n, n);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// flame tongue: teardrop with a yellow core, orange body, red transparent edge (reads as fire, not a white bloom)
function flameTex(n = 128) { const c = document.createElement('canvas'); c.width = n; c.height = n * 2; const x = c.getContext('2d');
  x.filter = 'blur(6px)'; const g = x.createRadialGradient(n / 2, n * 1.45, 2, n / 2, n * 1.3, n * 0.9);
  g.addColorStop(0, 'rgba(255,230,150,0.95)'); g.addColorStop(0.3, 'rgba(255,150,40,0.85)'); g.addColorStop(0.65, 'rgba(220,60,10,0.45)'); g.addColorStop(1, 'rgba(120,20,0,0)');
  x.fillStyle = g; x.beginPath(); x.moveTo(n / 2, n * 0.08); x.bezierCurveTo(n * 0.92, n * 0.9, n * 0.95, n * 1.75, n / 2, n * 1.9); x.bezierCurveTo(n * 0.05, n * 1.75, n * 0.08, n * 0.9, n / 2, n * 0.08); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
const FLAME = flameTex();
const FIRE = glowTex('rgba(255,236,180,1)', 'rgba(255,90,20,0)'), SMOKE = glowTex('rgba(70,62,58,0.85)', 'rgba(40,36,34,0)'), SNOWP = glowTex('rgba(245,248,255,0.95)', 'rgba(230,236,255,0)');

// night sky: deep blue gradient, stars, moon; ground stage objects hidden
export function nightSky(scene, { stars = true } = {}) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x040818); u.mid.value.set(0x0c1838); u.horizon.value.set(0x24406e); u.floorC.value.set(0x0a1020);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x7890d0); h.groundColor.set(0x141a28); h.intensity = 0.9; });
  const key = scene.userData.key; key.color.set(0xb8ccff); key.intensity = 1.5; key.position.set(-4, 9, 6);
  scene.environmentIntensity = 0.35;
  if (stars) { const r = rng(9), N = 900, p = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { const a = r() * 6.283, e = r() * 1.3 - 0.25, d = 70; p.set([Math.cos(a) * Math.cos(e) * d, Math.sin(e) * d, Math.sin(a) * Math.cos(e) * d], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
    const s = new THREE.Points(g, new THREE.PointsMaterial({ map: glowTex('rgba(255,255,255,1)', 'rgba(255,255,255,0)', 32), size: 0.5, transparent: true, depthWrite: false, fog: false })); s.frustumCulled = false; scene.add(s); }
  const moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex('rgba(240,246,255,1)', 'rgba(150,180,255,0)'), depthWrite: false, fog: false, transparent: true })); moon.scale.setScalar(12); moon.position.set(-30, 28, -50); scene.add(moon);
}

// fire: a cluster of flickering additive flame sprites + rising smoke; set(t) animates; light = orange point light
export function fire(n = 14, { size = 1.2, spread = 0.5, rise = 1.6, smoke = 10, light = 6, seed = 3 } = {}) {
  const g = new THREE.Group(), r = rng(seed), F = [], S = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: FLAME, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, color: 0xbbbbbb })); s.userData.p = [(r() - 0.5) * spread, (r() - 0.5) * spread * 0.5, (r() - 0.5) * spread, r(), 0.6 + r() * 0.8]; g.add(s); F.push(s); }
  for (let i = 0; i < smoke; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SMOKE, depthWrite: false, transparent: true, opacity: 0.6 })); s.userData.p = [(r() - 0.5) * spread, r(), (r() - 0.5) * spread, 0.6 + r() * 0.6]; g.add(s); S.push(s); }
  const L = new THREE.PointLight(0xff8a3a, light, 14, 1.6); g.add(L);
  g.set = (t, wind = V(0, 0, 0)) => {
    F.forEach(s => { const [x, y, z, ph, sp] = s.userData.p; const a = ((t * sp + ph) % 1); s.position.set(x + wind.x * a, y + a * rise * 0.5 + wind.y * a, z + wind.z * a); const sc = size * (1 - a * 0.7) * (0.7 + 0.3 * Math.sin(t * 23 + ph * 9)); s.scale.set(sc * 0.55, sc * 1.1, 1); s.material.opacity = 0.75 * (1 - a); });
    S.forEach(s => { const [x, ph, z, sp] = s.userData.p; const a = ((t * 0.35 * sp + ph) % 1); s.position.set(x + wind.x * a * 2, rise * 0.6 + a * rise * 1.6 + wind.y * a * 2, z + wind.z * a * 2); s.scale.setScalar(size * (0.8 + a * 2.2)); s.material.opacity = 0.55 * (1 - a); });
    L.intensity = light * (0.75 + 0.25 * Math.sin(t * 31) * Math.sin(t * 17));
  };
  return g;
}

// RAF Lancaster look on the bomber hull: black underside/sides, dark earth + green upper, roundels, twin oval fins
export function lancaster() {
  const g = bomber({ turret: false });
  const black = new THREE.MeshStandardMaterial({ color: 0x15171a, roughness: 0.75, metalness: 0.2 }), camo = new THREE.MeshStandardMaterial({ color: 0x3a3a26, roughness: 0.8, metalness: 0.1 });
  g.traverse(o => { if (!o.isMesh || !o.material) return; const m = o.material; if (m.transparent || m.opacity < 1) return;
    if (o.geometry.type === 'ExtrudeGeometry') { o.geometry.computeBoundingBox(); if (o.geometry.boundingBox.max.y > 3) { o.visible = false; return; } }
    const c = m.color ? m.color.getHSL({}) : null; if (c && c.l > 0.85 && c.s < 0.1 && o.geometry.type === 'CircleGeometry') { o.visible = false; return; }
    o.material = o.position.y > 0.2 ? camo : black; });
  const ov = new THREE.SphereGeometry(1, 24, 16); ov.scale(0.12, 1.5, 1.1);
  for (const s of [1, -1]) { const f = new THREE.Mesh(ov, black); f.position.set(s * 6, 1.4, -10.2); f.castShadow = true; g.add(f); }
  // RAF roundels (blue/red) on the fuselage sides
  const ring = (r, col) => new THREE.Mesh(new THREE.CircleGeometry(r, 40), new THREE.MeshBasicMaterial({ color: col }));
  for (const s of [1, -1]) { const R = new THREE.Group(); R.add(ring(0.62, 0x1c2c58)); const red = ring(0.28, 0x8a1a1a); red.position.z = 0.002; R.add(red); R.position.set(s * 1.26, 0.2, -5.6); R.rotation.y = s * Math.PI / 2; g.add(R); }
  // rear turret (bigger perspex dome at the very tail)
  const tur = new THREE.Mesh(new THREE.SphereGeometry(0.62, 28, 18), new THREE.MeshPhysicalMaterial({ color: 0xbad0e8, transparent: true, opacity: 0.35, roughness: 0.05, metalness: 0 })); tur.position.set(0, 0.25, -11.7); g.add(tur);
  return g;
}

// rushing cloud wisps / speed streaks around a falling camera
export function streaks(n = 140, seed = 5) {
  const r = rng(seed), p = new Float32Array(n * 6), d = [];
  for (let i = 0; i < n; i++) d.push([(r() - 0.5) * 16, (r() - 0.5) * 16, r() * 40, 0.8 + r() * 2]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const L = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xcfe0ff, transparent: true, opacity: 0.55, depthWrite: false, fog: false })); L.frustumCulled = false;
  L.set = (t, centre, speed = 40) => { for (let i = 0; i < n; i++) { const [x, z, ph, len] = d[i]; const y = ((ph + t * speed) % 40) - 20; p.set([centre.x + x, centre.y + y, centre.z + z, centre.x + x, centre.y + y - len, centre.z + z], i * 6); } g.attributes.position.needsUpdate = true; };
  return L;
}
export function cloudWisps(n = 12, seed = 2) {
  const g = new THREE.Group(); const r = rng(seed);
  for (let i = 0; i < n; i++) { const c = cloud(i + seed, 6 + r() * 6); c.userData.p = [(r() - 0.5) * 60, (r() - 0.5) * 60, (r() - 0.5) * 60]; c.traverse(o => { if (o.material) { o.material = o.material.clone(); o.material.color && o.material.color.set(0x5a6a8c); o.material.emissiveIntensity = 0.05; o.material.transparent = true; o.material.opacity = 0.55; } }); g.add(c); }
  return g;
}

// snowy pine forest: instanced cone layers with snow tips; returns {group, bend(t, pos)} where branches near pos flex
export function pineForest({ n = 90, area = 34, seed = 7, ground = true } = {}) {
  const g = new THREE.Group(), r = rng(seed);
  const needle = new THREE.MeshStandardMaterial({ color: 0x1d3524, roughness: 0.9 }), snow = new THREE.MeshStandardMaterial({ color: 0xe8eef8, roughness: 0.6 }), bark = new THREE.MeshStandardMaterial({ color: 0x2b2119, roughness: 0.95 });
  const trees = [];
  const mk = (x, z, h) => { const t = new THREE.Group(); const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.16, h, 8), bark); tr.position.y = h / 2; t.add(tr); t.layers_ = [];
    const L = 6; for (let k = 0; k < L; k++) { const y = h * (0.28 + k * 0.12), rad = (1 - k / L) * h * 0.26 + 0.25; const piv = new THREE.Group(); piv.position.y = y; t.add(piv);
      const cone = new THREE.Mesh(new THREE.ConeGeometry(rad, h * 0.2, 9, 1, true), needle); cone.position.y = h * 0.06; piv.add(cone);
      const cap = new THREE.Mesh(new THREE.ConeGeometry(rad * 0.82, h * 0.08, 9, 1, true), snow); cap.position.y = h * 0.12; piv.add(cap); t.layers_.push(piv); }
    t.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); t.position.set(x, 0, z); g.add(t); trees.push(t); return t; };
  for (let i = 0; i < n; i++) { const a = r() * 6.283, d = 1.5 + r() * area, x = Math.cos(a) * d, z = Math.sin(a) * d; if (Math.hypot(x - 0.9, z - 0.2) < 5) continue; mk(x, z, 7 + r() * 6); }
  const hero = mk(0.9, 0.2, 11);   // the tree he falls through
  if (ground) { const gg = new THREE.PlaneGeometry(160, 160, 80, 80); gg.rotateX(-Math.PI / 2); const P = gg.attributes.position; for (let i = 0; i < P.count; i++) P.setY(i, 0.15 * Math.sin(P.getX(i) * 0.6) * Math.sin(P.getZ(i) * 0.5)); gg.computeVertexNormals();
    const gm = new THREE.Mesh(gg, new THREE.MeshStandardMaterial({ color: 0xdfe7f4, roughness: 0.85 })); gm.receiveShadow = true; g.add(gm); }
  g.hero = hero; g.trees = trees;
  g.bend = (t, pos) => { for (const tr of [hero]) tr.layers_.forEach((piv, k) => { const wy = tr.position.y + piv.position.y; const d = Math.abs(pos.y - wy); const k2 = Math.max(0, 1 - d / 1.2); piv.rotation.z = -0.5 * k2 * Math.sin(Math.min(1, k2) * 2.4); piv.rotation.x = 0.25 * k2; }); };
  return g;
}

// snow burst: sprites thrown up and out from a point; set(t) with t since impact
export function snowBurst(n = 60, seed = 4) {
  const g = new THREE.Group(), r = rng(seed), S = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: SNOWP, transparent: true, depthWrite: false })); const a = r() * 6.283, sp = 1 + r() * 3; s.userData.v = [Math.cos(a) * sp, 2 + r() * 4, Math.sin(a) * sp, 0.2 + r() * 0.5]; g.add(s); S.push(s); }
  g.set = t => S.forEach(s => { const [vx, vy, vz, sz0] = s.userData.v; const sz = sz0 * 0.2; const k = Math.max(0, t); s.position.set(vx * k * 0.6, vy * k - 4.9 * k * k * 0.5, vz * k * 0.6); s.position.y = Math.max(0, s.position.y); s.scale.setScalar(sz * (1 + k)); s.material.opacity = t < 0 ? 0 : Math.max(0, 0.95 - k * 0.6); });
  return g;
}

// charred parachute pack with glowing embers (the proof)
export function burntPack() {
  const p = parachutePack(); p.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.material.color && o.material.color.lerp(new THREE.Color(0x141010), 0.45); o.material.roughness = 1; } });
  const em = new THREE.Group(); const r = rng(11);
  for (let i = 0; i < 26; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: FIRE, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); s.position.set((r() - 0.5) * 0.3, (r() - 0.3) * 0.25, (r() - 0.5) * 0.12 + 0.07); s.scale.setScalar(0.015 + r() * 0.03); s.userData.ph = r() * 6; em.add(s); }
  const sg = new THREE.IcosahedronGeometry(0.13, 5), sp = sg.attributes.position, r2 = rng(5); for (let i = 0; i < sp.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(sp, i); v.multiplyScalar(0.85 + 0.18 * Math.sin(v.x * 22 + 1.3) * Math.cos(v.z * 19 + 0.4) + 0.06 * Math.sin(v.y * 50)); v.y *= 0.55; sp.setXYZ(i, v.x, v.y, v.z); } sg.computeVertexNormals();
  const silk = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: 0xece6d8, roughness: 0.55, emissive: 0x2a0c00 })); silk.position.set(0.05, 0.17, 0.02); silk.scale.set(1.3, 1, 0.9); p.add(silk);
  const burn = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: 0x120c08, roughness: 1 })); burn.position.set(-0.08, 0.15, 0.03); burn.scale.set(0.8, 0.9, 0.8); p.add(burn);
  p.add(em); p.embers = t => em.children.forEach(s => { s.material.opacity = 0.5 + 0.5 * Math.sin(t * 3 + s.userData.ph); });
  return p;
}
