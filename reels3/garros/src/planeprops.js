// WWI-style single-seat biplane, sky and farmland, built from code (ours to use). Nose +z, up +y, metres.
// Cockpit coaming centre at (0, 0, 0) local so the pilot can be dropped in; fuselage hides his body. 15 Dec 2026.
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';
import { latheZ, slab } from './ballprops.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
function canvasTex(w, h, draw, rep = [1, 1]) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
// doped linen with rib tapes
function linen(base, rib = 'rgba(0,0,0,0.10)', rep = [1, 1], ribs = 14, vertical = false) {
  const r = rng(3);
  const map = canvasTex(512, 512, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${0.015 + r() * 0.03})`; x.fillRect(r() * w, r() * h, 2, 1); }
    for (let i = 0; i < ribs; i++) { const p = (i + 0.5) / ribs * (vertical ? h : w); x.fillStyle = rib; vertical ? x.fillRect(0, p - 3, w, 6) : x.fillRect(p - 3, 0, 6, h);
      x.fillStyle = 'rgba(255,255,255,0.06)'; vertical ? x.fillRect(0, p + 3, w, 2) : x.fillRect(p + 3, 0, 2, h); }
    for (let i = 0; i < 30; i++) { x.fillStyle = `rgba(60,40,20,${0.03 + r() * 0.05})`; x.beginPath(); x.ellipse(r() * w, r() * h, 10 + r() * 60, 4 + r() * 20, r() * 3, 0, 7); x.fill(); } }, rep);
  return new THREE.MeshStandardMaterial({ map, roughness: 0.78, side: THREE.DoubleSide });
}
function wood() { const r = rng(8); const map = canvasTex(256, 64, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#7a4a22'); g.addColorStop(0.5, '#a0662e'); g.addColorStop(1, '#6a3c1a'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(40,20,5,${0.1 + r() * 0.2})`; x.beginPath(); const y = r() * h; x.moveTo(0, y); x.bezierCurveTo(w / 3, y + (r() - 0.5) * 8, w * 2 / 3, y + (r() - 0.5) * 8, w, y); x.stroke(); } });
  return new THREE.MeshPhysicalMaterial({ map, roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.2 }); }
function roundel(r, cols) { const g = new THREE.Group(); cols.forEach((c, i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r * (1 - i / cols.length), 48), std(c, { roughness: 0.7 })); m.position.z = i * 0.001; g.add(m); }); return g; }
function ironCross(s) { const g = new THREE.Group(); const sh = new THREE.Shape(); const a = 0.5 * s, b = 0.13 * s, c = 0.3 * s;
  // cross pattée outline (historical WWI marking)
  const P = [[b, b], [c, a], [-c, a], [-b, b], [-a, c], [-a, -c], [-b, -b], [-c, -a], [c, -a], [b, -b], [a, -c], [a, c]]; P.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y));
  const w = new THREE.Mesh(new THREE.PlaneGeometry(s * 1.15, s * 1.15), std(0xf2efe6)); g.add(w);
  const k = new THREE.Mesh(new THREE.ShapeGeometry(sh), std(0x111111)); k.position.z = 0.002; g.add(k); return g; }

export function biplane({ enemy = false } = {}) {
  const g = new THREE.Group(), r = rng(enemy ? 5 : 2);
  const skin = enemy ? linen('#5e6a3a', 'rgba(0,0,0,0.12)', [4, 1], 18) : linen('#8a7a52', 'rgba(0,0,0,0.12)', [4, 1], 18);
  const under = linen(enemy ? '#9fb2c0' : '#cfc3a0', 'rgba(0,0,0,0.08)', [4, 1], 18);
  const alu = new THREE.MeshPhysicalMaterial({ color: 0xbfc4c8, metalness: 0.9, roughness: 0.35, clearcoat: 0.3 });
  const dark = std(0x24201c, { roughness: 0.6 }), strutM = wood();
  // fuselage: 8-sided lathe (boxy WWI look), cockpit at z=0
  const fus = latheZ([[-4.2, 0.08], [-3.6, 0.22], [-1.5, 0.42], [-0.3, 0.5], [0.8, 0.52], [1.4, 0.5], [1.6, 0.48]], skin, 8); fus.rotation.z = Math.PI / 8; fus.scale.set(0.95, 1.05, 1); fus.position.y = -0.38; g.add(fus);
  // humped decking behind the cockpit
  const hump = latheZ([[-2.4, 0.02], [-1.2, 0.2], [-0.45, 0.26]], skin, 16); hump.scale.set(1, 0.7, 1); hump.position.y = 0.05; g.add(hump);
  // cockpit coaming: padded leather ring
  const coam = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.045, 12, 40), new THREE.MeshPhysicalMaterial({ color: 0x3a2214, roughness: 0.5, clearcoat: 0.4 })); coam.rotation.x = Math.PI / 2; coam.scale.set(0.95, 1.25, 1); coam.position.y = 0.02; g.add(coam);
  const deck = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.5, 40), skin); deck.rotation.x = -Math.PI / 2; deck.scale.set(0.95, 1.3, 1); deck.position.y = 0.0; g.add(deck);
  // engine: rotary in an open-bottom cowl
  const cowl = latheZ([[1.5, 0.5], [1.9, 0.56], [2.25, 0.54], [2.35, 0.44]], alu, 40); cowl.position.y = -0.38; g.add(cowl);
  const front = new THREE.Mesh(new THREE.CircleGeometry(0.44, 40), std(0x1a1714, { metalness: 0.6, roughness: 0.5 })); front.position.set(0, -0.38, 2.3); g.add(front);
  const rot = new THREE.Group(); rot.position.set(0, -0.38, 2.2); g.add(rot);
  for (let i = 0; i < 9; i++) { const cy = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.3, 12), std(0x4a4540, { metalness: 0.7, roughness: 0.45 })); const a = i / 9 * Math.PI * 2; cy.position.set(Math.cos(a) * 0.28, Math.sin(a) * 0.28, 0); cy.rotation.z = a - Math.PI / 2; rot.add(cy); }
  g.rotary = rot;
  // propeller (laminated wood) + hub
  const prop = new THREE.Group(); prop.position.set(0, -0.38, 2.45); g.add(prop); const pb = new THREE.Group(); prop.add(pb);
  for (const s of [1, -1]) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 1.1, 4, 12), strutM); b.scale.set(1.6, 1, 0.35); b.position.y = s * 0.65; b.rotation.y = s * 0.3; pb.add(b); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.14, 20), alu); hub.rotation.x = Math.PI / 2; prop.add(hub);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(1.32, 48), new THREE.MeshBasicMaterial({ color: 0x3a2a1a, transparent: true, opacity: 0.18, depthWrite: false, side: THREE.DoubleSide })); prop.add(disc);
  g.prop = prop;
  // twin machine guns on the decking ahead of the pilot
  for (const s of [-0.09, 0.09]) { const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 1.05, 14), std(0x1c1c1c, { metalness: 0.7, roughness: 0.4 })); gun.rotation.x = Math.PI / 2; gun.position.set(s, 0.16, 0.95); g.add(gun);
    const ja = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.25, 10), std(0x111111, { metalness: 0.8 })); ja.rotation.x = Math.PI / 2; ja.position.set(s, 0.16, 1.55); g.add(ja); }
  const muz = new THREE.Object3D(); muz.position.set(0, 0.16, 1.7); g.add(muz); g.muzzle = muz;
  // small windscreen
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.16), new THREE.MeshPhysicalMaterial({ color: 0xdfeff5, roughness: 0.05, transparent: true, opacity: 0.25, side: THREE.DoubleSide, depthWrite: false })); ws.position.set(0, 0.22, 0.42); ws.rotation.x = -0.4; ws.visible = false; g.add(ws);
  // wings: upper (on cabane struts) + lower, linen tops, roundels / crosses
  const wingTop = linen(enemy ? '#4f5a30' : '#8a7a52', 'rgba(0,0,0,0.14)', [1, 1], 22, false), wingUnder = under;
  const mkWing = (span, chord, y, z) => { const grp = new THREE.Group(); const w = new THREE.Mesh(new THREE.BoxGeometry(span, 0.09, chord, 1, 1, 1), [wingUnder, wingUnder, wingTop, wingUnder, wingUnder, wingUnder]); grp.add(w);
    const le = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, span, 12), wingTop); le.rotation.z = Math.PI / 2; le.position.z = chord / 2; grp.add(le); grp.position.set(0, y, z); g.add(grp); return grp; };
  const up = mkWing(8.5, 1.4, 0.95, 0.75), lo = mkWing(8.0, 1.35, -0.78, 0.55);
  for (const s of [-1, 1]) {
    const mark = enemy ? ironCross(1.0) : roundel(0.5, [0x1d3a7a, 0xf2efe6, 0xb8201a]); mark.rotation.x = -Math.PI / 2; mark.position.set(s * 3.2, 1.0, 0.75); g.add(mark);
    const m2 = mark.clone(); m2.rotation.x = Math.PI / 2; m2.position.set(s * 3.0, -0.835, 0.55); g.add(m2);
    for (const dz of [0.4, -0.35]) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.72, 10), strutM); st.position.set(s * 2.8, 0.08, 0.6 + dz); g.add(st); }
    const cab = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.95, 8), std(0x2a2a2a, { metalness: 0.5 })); cab.position.set(s * 0.3, 0.5, 1.0); cab.rotation.z = s * 0.25; g.add(cab);
    // bracing wires
    const wm = new THREE.LineBasicMaterial({ color: 0x222222 });
    const wire = (a, b) => g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(...a), V(...b)]), wm));
    wire([s * 2.8, 0.92, 1.0], [s * 0.4, -0.7, 0.85]); wire([s * 2.8, -0.74, 1.0], [s * 0.3, 0.9, 0.9]);
    // landing gear
    const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.8, 8), strutM); lg.position.set(s * 0.35, -1.15, 1.2); lg.rotation.z = s * 0.2; g.add(lg);
    const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.1, 24), dark); wh.rotation.z = Math.PI / 2; wh.position.set(s * 0.5, -1.5, 1.2); g.add(wh);
  }
  // tail
  const fin = slab([[0, -3.6], [0.0, -4.3], [0.55, -4.3], [0.5, -3.8]].map(([y, z]) => [z, y]), 0.04, enemy ? std(0x1a1a1a) : std(0xe8e4da), 0.02); fin.rotation.set(0, 0, Math.PI / 2); fin.position.set(0, -0.2, 0); fin.visible = false; g.add(fin);
  if (!enemy) { [0xb8201a, 0xf2efe6, 0x1d3a7a].forEach((c, i) => { const st = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.65), std(c, { side: THREE.DoubleSide })); st.position.set(0, 0.05, -4.05 - i * 0.16 + 0.16); st.rotation.y = Math.PI / 2; g.add(st); }); }
  else { const c = ironCross(0.5); c.rotation.y = Math.PI / 2; c.position.set(0.03, 0.05, -3.95); g.add(c); const c2 = c.clone(); c2.rotation.y = -Math.PI / 2; c2.position.x = -0.03; g.add(c2); }
  const tp = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.05, 0.7), [wingUnder, wingUnder, wingTop, wingUnder, wingUnder, wingUnder]); tp.position.set(0, -0.2, -3.9); g.add(tp);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.spin = t => { pb.rotation.z = t * 37; pb.visible = false; rot.rotation.z = t * 21; disc.material.opacity = 0.3; };   // at speed a prop is a blur disc, a frozen blade looks like a stick
  return g;
}

// farmland far below: patchwork fields, hedges, a river
export function farmland(size = 9000, y = -900) {
  const r = rng(12);
  const map = canvasTex(2048, 2048, (x, w, h) => { x.fillStyle = '#6d7f4a'; x.fillRect(0, 0, w, h);
    const cols = ['#7f8f52', '#9a9a5a', '#5f7a42', '#b0a466', '#8a9a5e', '#6a6a3e', '#a89a62', '#56703c'];
    for (let i = 0; i < 1400; i++) { x.save(); x.translate(r() * w, r() * h); x.rotate((r() - 0.5) * 0.6); x.fillStyle = cols[Math.floor(r() * cols.length)]; x.fillRect(0, 0, 30 + r() * 90, 20 + r() * 70); x.strokeStyle = 'rgba(40,50,25,0.5)'; x.lineWidth = 2; x.strokeRect(0, 0, 30 + r() * 90, 20 + r() * 70); x.restore(); }
    x.strokeStyle = '#4d6a7a'; x.lineWidth = 9; x.beginPath(); x.moveTo(0, h * 0.3); for (let i = 1; i <= 20; i++) x.lineTo(i / 20 * w, h * 0.3 + Math.sin(i * 0.9) * 120 + i * 30); x.stroke();
    for (let i = 0; i < 260; i++) { x.fillStyle = `rgba(40,55,28,${0.3 + r() * 0.4})`; x.beginPath(); x.arc(r() * w, r() * h, 3 + r() * 8, 0, 7); x.fill(); } }, [3, 3]);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ map, roughness: 1 })); m.rotation.x = -Math.PI / 2; m.position.y = y; return m;
}
// soft billboard clouds (sprites) - cheaper and softer than ball clouds
const CT = { t: null };
function cloudTex() { if (CT.t) return CT.t; const r = rng(31); CT.t = canvasTex(256, 256, (x, w, h) => { for (let i = 0; i < 40; i++) { const px = w * (0.33 + r() * 0.34), py = h * (0.38 + r() * 0.24), rad = Math.min(30 + r() * 60, px, w - px, py, h - py); const g = x.createRadialGradient(px, py, 0, px, py, rad);
  g.addColorStop(0, 'rgba(255,255,255,0.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h); } }); CT.t.wrapS = CT.t.wrapT = THREE.ClampToEdgeWrapping; return CT.t; }
export function cloudField(n = 60, { area = 900, y = [-60, 120], size = [60, 160], seed = 4, tint = 0xffffff } = {}) {
  const g = new THREE.Group(), r = rng(seed);
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: cloudTex(), color: tint, transparent: true, depthWrite: false, opacity: 0.9, fog: true }));
    const sz = size[0] + r() * (size[1] - size[0]); s.scale.set(sz, sz * 0.55, 1); s.position.set((r() - 0.5) * area, y[0] + r() * (y[1] - y[0]), (r() - 0.5) * area); g.add(s); }
  return g;
}
// tracer streaks + muzzle flash
export function tracers(n = 10) { const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: 0xffd27a, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
  for (let i = 0; i < n; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 2.2, 6), m); b.rotation.x = Math.PI / 2; g.add(b); }
  const fl = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,230,160,1)', 'rgba(255,120,20,0)'), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); fl.scale.setScalar(0.8); g.add(fl); g.flash = fl;
  g.fire = (t, from, dir, on) => { g.visible = on; fl.position.copy(from); fl.material.opacity = (Math.sin(t * 90) > 0 ? 1 : 0.3); fl.scale.setScalar(0.5 + Math.random() * 0.5);
    g.children.forEach((b, i) => { if (b === fl) return; const s = ((t * 6 + i / n) % 1); b.position.copy(from).addScaledVector(dir, 3 + s * 60); b.lookAt(b.position.clone().add(dir)); b.rotateX(Math.PI / 2); }); };
  return g; }
// oil droplets thrown back from the engine
export function oilSpray(n = 120) {   // glossy amber droplets stretched along their flight = a stream of oil, not pepper dots
  const geo = new THREE.SphereGeometry(1, 10, 8); const mat = new THREE.MeshStandardMaterial({ color: 0x3e2408, roughness: 0.15, metalness: 0.1, emissive: 0x120800, transparent: true, opacity: 0.85 });
  const im = new THREE.InstancedMesh(geo, mat, n); im.frustumCulled = false; const r = rng(9), seeds = [...Array(n)].map(() => [r(), r(), r(), r()]);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), Z = new THREE.Vector3(0, 0, 1);
  im.update = (t, from, to, k = 1) => { const dir = to.clone().sub(from).normalize(); Q.setFromUnitVectors(Z, dir);
    for (let i = 0; i < n; i++) { const [a, b, c, d] = seeds[i]; const u = 0.25 + 0.75 * ((t * (1.3 + a) + b) % 1); const p = from.clone().lerp(to, u); p.x += (c - 0.5) * 0.5 * u; p.y += Math.sin(a * 30 + t * 3) * 0.12 * u;
      const w = (0.0016 + 0.0022 * d) * k; S.set(w, w, w * (10 + 12 * a)); M.compose(p, Q, S); im.setMatrixAt(i, M); }
    im.instanceMatrix.needsUpdate = true; };
  return im; }
