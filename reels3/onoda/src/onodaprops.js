// Props for the Onoda reel: jungle (palms, ferns, banana plants, vines), god rays, mist, rain, leaflets,
// Arisaka-style rifle, field cap with neck flaps, campfire, island, glasses, backpack.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow } from './gumprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, ...o });
const lerp = (a, b, t) => a + (b - a) * t;

// ---------- textures ----------
function canvasTex(w, h, draw, { repeat = null, alpha = false } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); draw(x, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
let _frond = null, _banana = null, _litter = null, _soft = null;
// palm / fern frond: midrib + many leaflets, alpha cut-out (top of texture = tip)
function frondTex() {
  if (_frond) return _frond;
  _frond = canvasTex(256, 512, (x, w, h) => {
    x.clearRect(0, 0, w, h); const r = rng(3);
    for (let i = 0; i < 46; i++) {
      const y = h - 12 - i * (h - 30) / 46, L = (w / 2 - 8) * Math.sin(Math.PI * (0.12 + 0.88 * (i / 46))) * (0.85 + r() * 0.15);
      for (const s of [-1, 1]) {
        const g = 70 + r() * 40 | 0; x.fillStyle = `rgb(${30 + r() * 30 | 0},${g + 60},${25 + r() * 20 | 0})`;
        x.beginPath(); x.moveTo(w / 2, y); x.quadraticCurveTo(w / 2 + s * L * 0.5, y - 14, w / 2 + s * L, y - 30 - r() * 8);
        x.quadraticCurveTo(w / 2 + s * L * 0.55, y - 4, w / 2, y + 6); x.fill();
      }
    }
    x.strokeStyle = '#a8a060'; x.lineWidth = 4; x.beginPath(); x.moveTo(w / 2, h); x.lineTo(w / 2, 8); x.stroke();
  });
  return _frond;
}
function bananaTex() {
  if (_banana) return _banana;
  _banana = canvasTex(256, 512, (x, w, h) => {
    x.clearRect(0, 0, w, h); const r = rng(5);
    x.fillStyle = '#4d9a32'; x.beginPath(); x.moveTo(w / 2, h); x.bezierCurveTo(0, h * 0.75, 4, h * 0.2, w / 2, 0); x.bezierCurveTo(w - 4, h * 0.2, w, h * 0.75, w / 2, h); x.fill();
    x.strokeStyle = 'rgba(30,70,20,0.5)'; x.lineWidth = 1.5;
    for (let i = 0; i < 60; i++) { const y = 20 + i * 8; x.beginPath(); x.moveTo(w / 2, y); x.lineTo(w / 2 - 110, y - 40); x.moveTo(w / 2, y); x.lineTo(w / 2 + 110, y - 40); x.stroke(); }
    x.globalCompositeOperation = 'destination-out';      // wind tears
    for (let i = 0; i < 7; i++) { const y = 60 + r() * (h - 120), s = r() < 0.5 ? -1 : 1; x.beginPath(); x.moveTo(w / 2 + s * 140, y - 40); x.lineTo(w / 2 + s * 10, y); x.lineTo(w / 2 + s * 140, y - 34); x.lineWidth = 3; x.stroke(); }
    x.globalCompositeOperation = 'source-over';
    x.strokeStyle = '#c7d27a'; x.lineWidth = 5; x.beginPath(); x.moveTo(w / 2, h); x.lineTo(w / 2, 4); x.stroke();
  });
  return _banana;
}
function litterTex() {
  if (_litter) return _litter;
  _litter = canvasTex(512, 512, (x, w, h) => {
    x.fillStyle = '#3b3120'; x.fillRect(0, 0, w, h); const r = rng(11);
    for (let i = 0; i < 2200; i++) {
      const c = [[92, 70, 38], [70, 88, 40], [120, 92, 50], [48, 62, 30], [140, 110, 60]][r() * 5 | 0];
      x.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${0.5 + r() * 0.5})`;
      x.save(); x.translate(r() * w, r() * h); x.rotate(r() * 6.3); x.beginPath(); x.ellipse(0, 0, 4 + r() * 10, 2 + r() * 4, 0, 0, 6.3); x.fill(); x.restore();
    }
  }, { repeat: [24, 24] });
  return _litter;
}
export function softTex() {
  if (_soft) return _soft;
  _soft = canvasTex(256, 256, (x, w, h) => {
    const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g; x.fillRect(0, 0, w, h);
  });
  return _soft;
}

// bent leaf plane: base at origin, grows along +Y then droops; texture tip at top
function leafGeo(len, wid, droop, seg = 10, fold = 0.25) {
  const g = new THREE.PlaneGeometry(wid, len, 4, seg); g.translate(0, len / 2, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i), u = y / len, xx = p.getX(i);
    const a = u * droop;
    p.setXYZ(i, xx, Math.sin(a) * y / Math.max(a, 1e-3) * (a > 1e-3 ? a : 1) * 0 + y * Math.cos(a * 0.9), y * Math.sin(a * 0.9) * 0.9 + Math.abs(xx) * fold);
  }
  g.computeVertexNormals(); return g;
}
export function bigLeaf(len = 1.6, wid = 0.7, droop = 0.6) { const m = new THREE.Mesh(leafGeo(len, wid, droop, 12, 0.05), bananaMat()); m.castShadow = true; return m; }
const frondMat = () => new THREE.MeshStandardMaterial({ map: frondTex(), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.75 });
const bananaMat = () => new THREE.MeshStandardMaterial({ map: bananaTex(), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.6 });

// ---------- plants (each returns group with .sway(t)) ----------
export function palm(seed = 1, h = 9) {
  const r = rng(seed), g = new THREE.Group();
  const bend = (r() - 0.5) * 2.2, pts = [];
  for (let i = 0; i <= 10; i++) { const u = i / 10; pts.push(new THREE.Vector3(bend * u * u, h * u, bend * 0.3 * u * u)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const bark = canvasTex(64, 256, (x, w, H) => { x.fillStyle = '#6b5a44'; x.fillRect(0, 0, w, H); for (let y = 0; y < H; y += 10) { x.fillStyle = '#4a3d2e'; x.fillRect(0, y, w, 3); } }, { repeat: [3, h * 1.5] });
  const trunk = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, 0.17, 10), std(0xffffff, { map: bark, roughness: 0.9 })); trunk.castShadow = true; g.add(trunk);
  const crown = new THREE.Group(); crown.position.copy(pts[10]); g.add(crown);
  const leaves = [];
  for (let i = 0; i < 11; i++) {
    const L = new THREE.Group(); const m = new THREE.Mesh(leafGeo(3.4 + r() * 0.8, 1.3, 1.6 + r() * 0.6), frondMat()); m.castShadow = true;
    m.rotation.x = -0.35 - r() * 0.4; L.add(m); L.rotation.y = i / 11 * Math.PI * 2 + r() * 0.3; crown.add(L); leaves.push([L, m, r() * 6]);
  }
  g.sway = t => { crown.rotation.z = Math.sin(t * 0.9 + seed) * 0.04; leaves.forEach(([L, m, p]) => { m.rotation.x = -0.5 + Math.sin(t * 1.6 + p) * 0.06; }); };
  return g;
}
export function fern(seed = 1, s = 1) {
  const r = rng(seed * 7 + 1), g = new THREE.Group(), fr = [];
  for (let i = 0; i < 9; i++) {
    const L = new THREE.Group(); const m = new THREE.Mesh(leafGeo(1.1 * s * (0.8 + r() * 0.4), 0.45 * s, 1.5 + r() * 0.5), frondMat());
    m.rotation.x = -0.6 - r() * 0.5; L.add(m); L.rotation.y = i / 9 * Math.PI * 2 + r() * 0.4; g.add(L); fr.push([m, r() * 6]);
  }
  g.sway = t => fr.forEach(([m, p]) => { m.rotation.x = -0.8 + Math.sin(t * 2 + p) * 0.05; });
  return g;
}
export function bananaPlant(seed = 1, h = 2.6, fruit = false) {
  const r = rng(seed * 3 + 2), g = new THREE.Group();
  const st = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.16, h, 12), std(0x6f8a3a, { roughness: 0.8 })); st.position.y = h / 2; st.castShadow = true; g.add(st);
  const lv = [];
  for (let i = 0; i < 7; i++) {
    const L = new THREE.Group(); L.position.y = h * (0.85 + r() * 0.15);
    const m = new THREE.Mesh(leafGeo(2.0 + r() * 0.6, 0.75, 1.2 + r() * 0.8, 12, 0.1), bananaMat()); m.castShadow = true;
    m.rotation.x = -0.3 - r() * 0.6; L.add(m); L.rotation.y = i / 7 * Math.PI * 2 + r() * 0.5; g.add(L); lv.push([m, r() * 6]);
  }
  if (fruit) { const b = bananaBunch(); b.position.set(0.18, h * 0.8, 0); b.rotation.z = 0.4; g.add(b); g.bunch = b; }
  g.sway = t => lv.forEach(([m, p]) => { m.rotation.x = -0.6 + Math.sin(t * 1.3 + p) * 0.08; });
  return g;
}
export function bananaBunch(n = 14) {
  const g = new THREE.Group(), r = rng(4), m = std(0xd8c43a, { roughness: 0.55 });
  for (let i = 0; i < n; i++) {
    const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.16, 4, 10), m);
    const a = i / n * Math.PI * 2 * 2.3, y = -i * 0.022;
    c.position.set(Math.cos(a) * 0.08, y, Math.sin(a) * 0.08); c.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9 + 0.3); g.add(c);
  }
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.45, 8), std(0x5d6b2c)); stem.position.y = -0.1; g.add(stem);
  return g;
}
export function vine(len = 6, seed = 1) {
  const r = rng(seed), pts = [];
  for (let i = 0; i <= 12; i++) pts.push(new THREE.Vector3(Math.sin(i * 0.9 + seed) * 0.15, -i / 12 * len, Math.cos(i * 0.7) * 0.1));
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.02, 6), std(0x4a5a2a)));
  const lm = std(0x3f8a34, { side: THREE.DoubleSide });
  for (let i = 0; i < 16; i++) { const l = new THREE.Mesh(new THREE.CircleGeometry(0.07, 8), lm); l.scale.y = 1.6; const u = r(); l.position.set(Math.sin(u * 10 + seed) * 0.15, -u * len, 0.03); l.rotation.set(r(), r() * 3, r()); g.add(l); }
  g.sway = t => { g.rotation.z = Math.sin(t * 0.8 + seed) * 0.03; };
  return g;
}
export function floor(size = 400) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), std(0xffffff, { map: litterTex(), roughness: 0.95 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m;
}
// scatter a jungle around the origin, keeping a clearing of radius `clear` (and optionally a path along -z)
export function jungle(scene, { seed = 1, radius = 30, clear = 3, palms = 26, ferns = 60, bananas = 14, vines = 8, path = false } = {}) {
  const r = rng(seed), list = [];
  const ok = (x, z) => Math.hypot(x, z) > clear && !(path && Math.abs(x) < 1.6 && z < 0);
  const put = (o, x, z) => { o.position.set(x, 0, z); o.rotation.y = r() * 6.3; scene.add(o); list.push(o); };
  for (let i = 0; i < palms; i++) { const a = r() * 6.3, d = lerp(clear + 2, radius, Math.sqrt(r())), x = Math.cos(a) * d, z = Math.sin(a) * d; if (ok(x, z)) put(palm(seed * 50 + i, 7 + r() * 6), x, z); }
  for (let i = 0; i < ferns; i++) { const a = r() * 6.3, d = lerp(clear, radius * 0.7, Math.sqrt(r())), x = Math.cos(a) * d, z = Math.sin(a) * d; if (ok(x, z)) put(fern(seed * 90 + i, 0.8 + r() * 0.9), x, z); }
  for (let i = 0; i < bananas; i++) { const a = r() * 6.3, d = lerp(clear + 1, radius * 0.6, Math.sqrt(r())), x = Math.cos(a) * d, z = Math.sin(a) * d; if (ok(x, z)) put(bananaPlant(seed * 30 + i, 2.2 + r() * 1.2), x, z); }
  for (let i = 0; i < vines; i++) { const v = vine(4 + r() * 3, i + seed); const a = r() * 6.3, d = lerp(clear + 1, radius * 0.5, r()); v.position.set(Math.cos(a) * d, 7 + r() * 2, Math.sin(a) * d); scene.add(v); list.push(v); }
  return t => list.forEach(o => o.sway && o.sway(t));
}
// jungle stage: warm green light, mist, god rays, litter floor
export function jungleStage(makeStage, { sun = 2.2, sunDir = [-8, 20, -6], fog = 0x6f8a62, near = 6, far = 60, sky = [0x8fb6a0, 0xb9d3a8, 0xe8e2b0] } = {}) {
  const scene = makeStage({ shadowSize: 14, sunDir, sun });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const k = scene.userData.key; k.color.set(0xffe2a8); k.shadow.camera.far = 80; k.shadow.camera.updateProjectionMatrix();
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd8f0c0); h.groundColor.set(0x3a4a26); h.intensity = 0.9; });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(sky[0]); u.mid.value.set(sky[1]); u.horizon.value.set(sky[2]); u.floorC.value.set(0x4a5a34);
  scene.fog = new THREE.Fog(fog, near, far);
  scene.add(floor());
  return scene;
}
export function godRays(n = 5, seed = 2, { color = 0xfff0c0, opacity = 0.14, spread = 8, h = 16 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  const tex = canvasTex(64, 256, (x, w, H) => { const gr = x.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, w, H); const v = x.createLinearGradient(0, 0, 0, H); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(0.2, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,1)'); x.globalCompositeOperation = 'destination-out'; x.fillStyle = v; x.fillRect(0, 0, w, H); });
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.8 + r() * 1.6, h), new THREE.MeshBasicMaterial({ map: tex, color, transparent: true, opacity: opacity * (0.6 + r() * 0.6), blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }));
    m.position.set((r() - 0.5) * spread, h / 2, (r() - 0.5) * spread); m.rotation.set(0, r() * 3, 0.32); g.add(m);
  }
  g.face = c => g.children.forEach(m => { m.rotation.y = Math.atan2(c.position.x - m.position.x, c.position.z - m.position.z); });
  return g;
}
export function mist(n = 10, seed = 4, { area = 30, y = [0.3, 2.5], size = 8, opacity = 0.25, color = 0xdfe8d0 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color, transparent: true, opacity: opacity * (0.5 + r() * 0.5), depthWrite: false, fog: false }));
    s.position.set((r() - 0.5) * area, lerp(y[0], y[1], r()), (r() - 0.5) * area); s.scale.set(size * (0.6 + r()), size * 0.4, 1); s.userData.v = 0.2 + r() * 0.3; s.userData.x0 = s.position.x; g.add(s);
  }
  g.drift = t => g.children.forEach(s => { s.position.x = s.userData.x0 + Math.sin(t * s.userData.v) * 1.5; });
  return g;
}
// rain streaks in a box around `center` (falls fast, slanted)
export function rain(n = 900, { box = [16, 12, 16], color = 0xcfe0ff, opacity = 0.5 } = {}) {
  const pos = new Float32Array(n * 6), seeds = [], r = rng(8);
  for (let i = 0; i < n; i++) seeds.push([r(), r(), r(), 0.7 + r() * 0.6]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false })); m.frustumCulled = false;
  m.update = (t, c = new THREE.Vector3()) => {
    for (let i = 0; i < n; i++) {
      const [a, b, d, sp] = seeds[i];
      const y = c.y + box[1] / 2 - (((b * box[1] + t * 14 * sp) % box[1]) + box[1]) % box[1];
      const x = c.x + (a - 0.5) * box[0], z = c.z + (d - 0.5) * box[2];
      pos.set([x, y, z, x + 0.06, y + 0.55, z], i * 6);
    }
    geo.attributes.position.needsUpdate = true;
  };
  return m;
}
// paper leaflet: "THE WAR IS OVER"
export function leaflet(seed = 1) {
  const t = canvasTex(256, 360, (x, w, h) => {
    x.fillStyle = '#efe6cf'; x.fillRect(0, 0, w, h);
    x.fillStyle = '#b81c1c'; x.fillRect(16, 16, w - 32, 10);
    x.fillStyle = '#1a1a1a'; x.font = 'bold 40px sans-serif'; x.textAlign = 'center'; x.fillText('THE WAR', w / 2, 80); x.fillText('IS OVER', w / 2, 124);
    x.fillStyle = '#b81c1c'; x.beginPath(); x.arc(w / 2, 190, 36, 0, 6.3); x.fill();
    x.fillStyle = '#333'; for (let i = 0; i < 8; i++) x.fillRect(30, 250 + i * 12, w - 60 - (i % 3) * 30, 5);
    x.fillStyle = 'rgba(120,90,40,0.15)'; x.fillRect(0, 0, w, h);
  });
  const g = new THREE.PlaneGeometry(0.21, 0.3, 4, 4);
  const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 14 + seed) * 0.008);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, side: THREE.DoubleSide, roughness: 0.9 })); m.castShadow = true;
  return m;
}
// Arisaka-style rifle along +Z (muzzle +Z), grip at origin
export function rifle() {
  const g = new THREE.Group(); const wood = std(0x7a4a26, { roughness: 0.55 }), steel = std(0x2b2e33, { roughness: 0.35, metalness: 0.8 });
  const stock = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.07, 0.95), wood); stock.position.set(0, -0.01, 0.3); g.add(stock);
  const butt = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.14, 0.32), wood); butt.position.set(0, -0.05, -0.3); butt.rotation.x = 0.12; g.add(butt);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.012, 1.2, 10), steel); bar.rotation.x = Math.PI / 2; bar.position.set(0, 0.03, 0.55); g.add(bar);
  const rec = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.2), steel); rec.position.set(0, 0.035, 0.05); g.add(rec);
  const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.08, 8), steel); bolt.rotation.z = Math.PI / 2; bolt.position.set(0.05, 0.04, 0.0); g.add(bolt);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.014, 10, 8), steel); knob.position.set(0.09, 0.04, 0); g.add(knob);
  const strap = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.006, 4, 24, Math.PI), std(0x5a4630)); strap.rotation.set(0, Math.PI / 2, Math.PI); strap.position.set(-0.03, -0.05, 0.15); strap.scale.set(1, 0.3, 1); g.add(strap);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
// Japanese field cap with a star and neck flaps (head-local: eyes at y 0.112, z 0.076). Hides the hair.
export function capWithFlaps(p, col = 0x7d7148, { flaps = true, peakCol = 0x3a2a18 } = {}) {
  const m = std(col, { roughness: 0.85, side: THREE.DoubleSide });
  const c = new THREE.Mesh(new THREE.SphereGeometry(0.128, 32, 14, 0, Math.PI * 2, 0, 1.5), m); c.position.set(0, 0.158, -0.004); c.scale.set(1.06, 0.92, 1.12);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.129, 0.13, 0.03, 32, 1, true), std(col * 0 + 0x5a5034, { roughness: 0.8, side: THREE.DoubleSide })); band.position.y = 0.012; c.add(band);
  const peak = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.008, 24, 1, false, -1.1, 2.2), std(peakCol, { roughness: 0.85 })); peak.position.set(0, 0.0, 0.1); peak.rotation.x = -0.15; c.add(peak);
  const star = new THREE.Mesh(new THREE.CircleGeometry(0.013, 5), std(0xd8b030, { metalness: 0.6, roughness: 0.3 })); star.position.set(0, 0.045, 0.121); star.rotation.set(-0.35, 0, Math.PI / 2); c.add(star);
  if (flaps) for (let i = 0; i < 4; i++) {
    const f = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.12), m); const a = Math.PI + (i - 1.5) * 0.45;
    f.position.set(Math.sin(a) * 0.128, -0.055, Math.cos(a) * 0.128); f.rotation.y = a; f.rotation.x = 0.1; c.add(f);
  }
  if (p.head.P && p.head.P.H) p.head.P.H.visible = false;
  p.head.head.add(c); return c;
}
export function glasses(p) {
  const m = std(0x1a1a1a, { roughness: 0.3, metalness: 0.5 }), g = new THREE.Group();
  for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.0035, 6, 24), m); r.position.set(s * 0.037, 0.112, 0.1); g.add(r); }
  const br = new THREE.Mesh(new THREE.BoxGeometry(0.024, 0.004, 0.004), m); br.position.set(0, 0.118, 0.104); g.add(br);
  p.head.head.add(g); return g;
}
export function backpack(col = 0xc86a2a) {
  const g = new THREE.Group(), m = std(col, { roughness: 0.8 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.48, 0.2), m); g.add(b);
  const roll = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.42, 14), std(0x3a5a8a)); roll.rotation.z = Math.PI / 2; roll.position.y = 0.3; g.add(roll);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.04, 0.04), std(0x9aa0a6, { metalness: 0.7 })); frame.position.set(0, -0.26, 0.06); g.add(frame);
  return g;
}
export function campfire() {
  const g = new THREE.Group(), wood = std(0x4a3020, { roughness: 0.9 });
  for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.6, 8), wood); l.rotation.set(1.2, i / 5 * 6.3, 0); l.position.y = 0.08; g.add(l); }
  const fl = []; const fm = c => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.08 + (i % 2) * 0.04, 0.4, 10), fm(i % 2 ? 0xffb030 : 0xff6a1a)); f.position.set(Math.sin(i * 2.1) * 0.06, 0.25, Math.cos(i * 2.1) * 0.06); g.add(f); fl.push(f); }
  const L = new THREE.PointLight(0xff9a40, 2.2, 8, 1.6); L.position.y = 0.5; g.add(L);
  const gl = glow(0xffa040, 0.8); gl.position.y = 0.3; g.add(gl);
  g.flicker = t => { fl.forEach((f, i) => { f.scale.y = 0.8 + 0.4 * Math.abs(Math.sin(t * (7 + i) + i)); f.rotation.y = t * (1 + i * 0.3); }); L.intensity = 2.2 + 0.8 * Math.sin(t * 17) * Math.sin(t * 7.3); };
  return g;
}
// tropical island in a day sea: green hump + sand ring
export function island(seed = 2) {
  const g = new THREE.Group(), r = rng(seed);
  const sand = new THREE.Mesh(new THREE.CylinderGeometry(260, 280, 4, 40), std(0xe8d7a0, { roughness: 1 })); sand.position.y = -1.5; sand.scale.z = 0.55; g.add(sand);
  const geo = new THREE.SphereGeometry(240, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const n = Math.sin(x * 0.03 + seed) * Math.cos(z * 0.04) * 18 + Math.sin(x * 0.11) * 4; p.setY(i, y * 0.28 + (y > 2 ? n : 0)); }
  geo.computeVertexNormals();
  const hill = new THREE.Mesh(geo, std(0x2f6a2a, { roughness: 1, flatShading: true })); hill.scale.z = 0.5; g.add(hill);
  return g;
}
export function boat() {
  const g = new THREE.Group(), m = std(0x5c6650, { roughness: 0.7 });
  const hull = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1, 6), m); hull.position.y = 0.3; g.add(hull);
  const ramp = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.2, 0.12), m); ramp.position.set(0, 0.5, 3.05); g.add(ramp);
  return g;
}
// outfits (person.js)
export const ONODA = { kind: 'man', shirt: 0x7d7148, trim: 0x6a5f3c, pants: 0x6a6040, shoes: 0x2a2218, sleeves: 'long', hair: 0x141414, hairStyle: 'short' };
export const SUIT = { kind: 'man', shirt: 0x3a3e46, trim: 0xf2f2f2, pants: 0x30333a, shoes: 0x111111, sleeves: 'long', hair: 0x9a9a9a, hairStyle: 'short' };
export const TRAVELLER = { kind: 'man', shirt: 0xc0503a, trim: 0xc0503a, pants: 0x3c5a85, shoes: 0x5a3a22, sleeves: 'long', hair: 0x1a1410, hairStyle: 'tousled' };
// patches on a worn uniform
export function patches(p, seed = 3) {
  const r = rng(seed), cols = [0x5d5638, 0x8f8460, 0x4d4a33];
  [[p.j.chest, [0.08, 0.2, 0.13]], [p.j.chest, [-0.1, 0.05, 0.14]], [p.j.lKn, [0, -0.05, 0.07]], [p.j.rEl, [0, -0.1, 0.05]]].forEach(([par, pos], i) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.07 + r() * 0.04, 0.06 + r() * 0.04), std(cols[i % 3], { roughness: 0.9, side: THREE.DoubleSide }));
    m.position.set(...pos); m.rotation.z = r() - 0.5; par.add(m);
  });
}
