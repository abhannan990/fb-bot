// Props for "What Happens to Worn-Out Money?" — shredder, sorting machine, shreds, garden, furnace, cement mixer
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll, billMat, BILL_W, BILL_H } from './cashprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const metal = (color = 0xc8ccd2, r = 0.25) => phys(color, { metalness: 0.9, roughness: r });
export function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const rbox = (w, h, d, r, m) => { const s = new THREE.Shape(); const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - r * 2, bevelEnabled: true, bevelSize: r, bevelThickness: r, bevelSegments: 4, curveSegments: 6 }); g.translate(0, 0, -(d - r * 2) / 2); return new THREE.Mesh(g, m); };

// text plate (big readable labels inside the 3D world)
export function textPlate(text, w = 0.5, h = 0.14, fg = '#ffffff', bg = '#1d2a44', font = 900) {
  const t = canvasTex(1024, Math.round(1024 * h / w), (c, W, H) => { c.fillStyle = bg; if (bg) { c.beginPath(); c.roundRect(0, 0, W, H, H * 0.25); c.fill(); }
    c.fillStyle = fg; c.font = `${font} ${Math.round(H * 0.62)}px Lab`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H * 0.54); });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false }));
}

// ---------- worn bill: same bill art, dirtier + torn edge + ink scribble ----------
const _worn = {};
export function wornMat(d = 1, seed = 1, o = {}) {
  const k = d + '_' + seed; if (_worn[k]) return _worn[k];
  const base = billMat(d).map.image;
  const t = canvasTex(1024, 436, (c, w, h) => {
    c.drawImage(base, 0, 0, w, h); const R = rng(seed);
    c.globalAlpha = 0.35; for (let i = 0; i < 18; i++) { c.fillStyle = `rgba(${90 + R() * 40},${80 + R() * 30},${40 + R() * 30},1)`; c.beginPath(); c.ellipse(R() * w, R() * h, 20 + R() * 90, 10 + R() * 50, R() * 3, 0, 7); c.fill(); }
    c.globalAlpha = 0.5; c.strokeStyle = '#6a6252'; c.lineWidth = 3; for (let i = 0; i < 6; i++) { c.beginPath(); const y = R() * h; c.moveTo(0, y); c.lineTo(w, y + (R() - 0.5) * 80); c.stroke(); }
    c.globalAlpha = 1;
  });
  return (_worn[k] = new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.85, side: THREE.DoubleSide, ...o }));
}
export function wornBill(d = 1, seed = 1) {
  const geo = new THREE.PlaneGeometry(BILL_W, BILL_H, 12, 4); const p = geo.attributes.position, R = rng(seed + 7);
  for (let i = 0; i < p.count; i++) p.setZ(i, (R() - 0.5) * 0.004 + Math.sin(p.getX(i) * 70) * 0.002);   // crumpled
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, wornMat(d, seed)); m.castShadow = true; return m;
}

// ---------- shreds: thin strips of green paper, instanced ----------
const SH_W = 0.004, SH_L = 0.06;
let _shGeo = null, _shMat = null;
export function shredMat() { return _shMat || (_shMat = new THREE.MeshStandardMaterial({ map: canvasTex(64, 256, (c, w, h) => { const R = rng(4); for (let y = 0; y < h; y += 4) { c.fillStyle = `rgb(${150 + R() * 50},${175 + R() * 45},${140 + R() * 40})`; c.fillRect(0, y, w, 4); } c.fillStyle = 'rgba(40,90,50,0.4)'; for (let i = 0; i < 30; i++) c.fillRect(R() * w, R() * h, 3, 12); }), roughness: 0.85, side: THREE.DoubleSide })); }
export function shreds(n = 400, seed = 1) {
  _shGeo = _shGeo || (() => { const g = new THREE.PlaneGeometry(SH_W, SH_L, 1, 4); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getY(i) * 60) * 0.004); g.computeVertexNormals(); return g; })();
  const m = new THREE.InstancedMesh(_shGeo, shredMat(), n); m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false;
  const R = rng(seed); m.userData.r = Array.from({ length: n }, () => [R(), R(), R(), R(), R(), R()]);
  const o = new THREE.Object3D();
  m.setAt = (i, x, y, z, rx, ry, rz, s = 1) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); };
  m.done = () => { m.instanceMatrix.needsUpdate = true; };
  return m;
}
// a heap of shreds (static), radius r, height h
export function shredPile(r = 0.5, h = 0.3, n = 1500, seed = 2) {
  const s = shreds(n, seed);
  s.userData.r.forEach((q, i) => { const a = q[0] * 6.283, rr = Math.sqrt(q[1]) * r; const y = h * (1 - rr / r) * (0.6 + 0.4 * q[2]); s.setAt(i, Math.cos(a) * rr, y, Math.sin(a) * rr, q[3] * 3, q[4] * 6, q[5] * 3, 1.4); });
  s.done(); const g = new THREE.Group(); g.add(s);
  const core = new THREE.Mesh(new THREE.ConeGeometry(r * 0.96, h * 0.9, 32, 1, true), std(0x9fbf8f, { roughness: 1 })); core.position.y = h * 0.45; g.add(core);
  shadowAll(g); return g;
}

// ---------- big industrial shredder ----------
export function shredder(scale = 1) {
  const g = new THREE.Group();
  const body = rbox(0.9, 1.0, 0.7, 0.05, phys(0x2f3d52, { roughness: 0.35 })); body.position.y = 0.6; g.add(body);
  const hop = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.28, 0.35, 4, 1, true), metal(0xb9c0c8)); hop.rotation.y = Math.PI / 4; hop.scale.set(1.2, 1, 0.9); hop.position.y = 1.27; hop.material.side = THREE.DoubleSide; g.add(hop);
  const throat = box(0.62, 0.02, 0.4, std(0x0a0c10), 0, 1.105, 0); g.add(throat);
  // cutter rollers in the throat
  const rolls = [];
  for (const z of [-0.07, 0.07]) { const r = new THREE.Group(); r.position.set(0, 1.08, z); g.add(r); rolls.push(r);
    for (let i = 0; i < 14; i++) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.022, 8), metal(0xdfe3e8, 0.2)); d.rotation.z = Math.PI / 2; d.position.x = -0.29 + i * 0.045; r.add(d); } }
  const stripe = box(0.902, 0.08, 0.702, std(0xf2c230, { roughness: 0.5 }), 0, 0.95, 0); g.add(stripe);
  for (let i = 0; i < 9; i++) { const s = box(0.05, 0.081, 0.704, std(0x111111), -0.4 + i * 0.1, 0.95, 0); s.rotation.z = 0.6; s.scale.x = 0.8; g.add(s); }
  const chute = box(0.5, 0.06, 0.3, metal(0x9aa2ab), 0, 0.2, 0.42); chute.rotation.x = 0.35; g.add(chute);
  const panel = box(0.22, 0.14, 0.02, std(0x111418), 0.25, 0.72, 0.36); g.add(panel);
  const led = new THREE.Mesh(new THREE.CircleGeometry(0.018, 16), new THREE.MeshBasicMaterial({ color: 0x29e07a, toneMapped: false })); led.position.set(0.19, 0.74, 0.371); g.add(led);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.02, 20), phys(0xe02a2a)); btn.rotation.x = Math.PI / 2; btn.position.set(0.29, 0.71, 0.375); g.add(btn);
  const plate = textPlate('SHREDDER', 0.36, 0.08, '#111', '#f2c230'); plate.position.set(-0.18, 0.72, 0.352); g.add(plate);
  shadowAll(g); g.scale.setScalar(scale);
  g.update = t => { rolls[0].rotation.x = t * 14; rolls[1].rotation.x = -t * 14; led.material.color.setHex(Math.sin(t * 8) > 0 ? 0x29e07a : 0x0f5a30); };
  g.mouth = new THREE.Vector3(0, 1.12 * scale, 0); g.out = new THREE.Vector3(0, 0.25 * scale, 0.55 * scale);
  return g;
}

// ---------- currency sorting machine (long, conveyor, scanner hood, reject tray) ----------
export function sorter() {
  const g = new THREE.Group();
  const base = rbox(2.4, 0.72, 0.62, 0.04, phys(0xe6e9ee, { roughness: 0.3 })); base.position.y = 0.4; g.add(base);
  const kick = box(2.36, 0.08, 0.66, std(0x30343a), 0, 0.04, 0); g.add(kick);
  const beltT = canvasTex(512, 64, (c, w, h) => { c.fillStyle = '#23262b'; c.fillRect(0, 0, w, h); c.fillStyle = '#34383f'; for (let x = 0; x < w; x += 32) c.fillRect(x, 0, 10, h); }, true);
  beltT.wrapS = THREE.RepeatWrapping; beltT.repeat.set(6, 1);
  const belt = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 0.26), std(0xffffff, { map: beltT, roughness: 0.6 })); belt.rotation.x = -Math.PI / 2; belt.position.set(0, 0.805, 0.05); g.add(belt);
  for (const z of [-0.09, 0.19]) g.add(box(2.3, 0.03, 0.015, metal(), 0, 0.82, z));
  // scanner hood
  const hood = rbox(0.5, 0.3, 0.5, 0.05, phys(0x1d6fe0, { roughness: 0.3 })); hood.position.set(-0.15, 1.0, 0.05); g.add(hood);
  const hp = textPlate('SCANNER', 0.36, 0.08, '#fff', null); hp.position.set(-0.15, 1.03, 0.302); g.add(hp);
  const gap = box(0.5, 0.06, 0.32, std(0x05070a), -0.15, 0.85, 0.05); g.add(gap);
  const beam = new THREE.Mesh(new THREE.PlaneGeometry(0.02, 0.3), new THREE.MeshBasicMaterial({ color: 0xff2a2a, transparent: true, opacity: 0.9, toneMapped: false, side: THREE.DoubleSide })); beam.rotation.x = -Math.PI / 2; beam.position.set(-0.15, 0.81, 0.05); g.add(beam);
  const bg = glow(0xff3a3a, 0.35); bg.position.set(-0.15, 0.84, 0.2); g.add(bg);
  // screen on a stalk
  const stalk = box(0.03, 0.45, 0.03, metal(), 0.6, 1.02, -0.25); g.add(stalk);
  const scr = rbox(0.42, 0.28, 0.03, 0.012, std(0x15181e)); scr.position.set(0.6, 1.3, -0.24); scr.rotation.x = -0.1; g.add(scr);
  const scrT = canvasTex(512, 340, (c, w, h) => { c.fillStyle = '#0b1a2a'; c.fillRect(0, 0, w, h); c.fillStyle = '#29e07a'; c.font = '900 64px Lab'; c.fillText('FIT  ✓', 40, 110); c.fillStyle = '#ff4a3a'; c.fillText('UNFIT ✗', 40, 200); c.fillStyle = '#f2c230'; c.fillText('FAKE ?', 40, 290); });
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(0.38, 0.24), new THREE.MeshBasicMaterial({ map: scrT, toneMapped: false })); sc.position.set(0.6, 1.3, -0.222); sc.rotation.x = -0.1; g.add(sc);
  // output trays (green fit, red reject) at the right end
  const trayM = (c) => phys(c, { roughness: 0.4 });
  const fitT = box(0.3, 0.05, 0.3, trayM(0x1fa85a), 0.95, 0.83, 0.05); g.add(fitT);
  const rejT = box(0.3, 0.05, 0.3, trayM(0xd8262a), 0.55, 0.83, 0.05); g.add(rejT);
  shadowAll(g); beam.castShadow = false;
  g.update = t => { beltT.offset.x = -t * 1.2; beam.material.opacity = 0.6 + 0.4 * Math.abs(Math.sin(t * 20)); bg.material.opacity = 0.6 + 0.3 * Math.sin(t * 20); };
  g.beltY = 0.815; g.scanX = -0.15; g.beam = beam;
  return g;
}

// ---------- lifespan bars ----------
export function lifeBar(len = 1, color = 0x29e07a) {
  const g = new THREE.Group();
  const bg = rbox(len, 0.07, 0.04, 0.015, std(0x2a3346)); bg.position.x = len / 2; g.add(bg);
  const fill = rbox(len, 0.072, 0.045, 0.015, new THREE.MeshBasicMaterial({ color, toneMapped: false })); g.add(fill);
  g.set = v => { const w = Math.max(0.001, v); fill.scale.x = w; fill.position.x = len * w / 2; };
  g.set(0); return g;
}

// ---------- garden bed with shreds mixed into soil + growing plants ----------
export function soilTex() {
  return canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#4a3020'; c.fillRect(0, 0, w, h); const R = rng(11);
    for (let i = 0; i < 4000; i++) { c.fillStyle = `rgba(${40 + R() * 50},${25 + R() * 30},${12 + R() * 20},0.8)`; c.fillRect(R() * w, R() * h, 3, 3); }
    for (let i = 0; i < 600; i++) { c.save(); c.translate(R() * w, R() * h); c.rotate(R() * 6); c.fillStyle = `rgba(${150 + R() * 50},${180 + R() * 40},${140 + R() * 30},0.85)`; c.fillRect(0, 0, 3, 18); c.restore(); } });
}
export function gardenBed(w = 1.6, d = 0.9) {
  const g = new THREE.Group();
  const wood = std(0x9a6a3a, { roughness: 0.7 });
  g.add(box(w, 0.22, 0.05, wood, 0, 0.11, d / 2), box(w, 0.22, 0.05, wood, 0, 0.11, -d / 2), box(0.05, 0.22, d, wood, w / 2, 0.11, 0), box(0.05, 0.22, d, wood, -w / 2, 0.11, 0));
  const st = soilTex(); st.wrapS = st.wrapT = THREE.RepeatWrapping; st.repeat.set(2, 1.2);
  const geo = new THREE.PlaneGeometry(w - 0.05, d - 0.05, 30, 18); const p = geo.attributes.position; const R = rng(3);
  for (let i = 0; i < p.count; i++) p.setZ(i, R() * 0.02 + Math.sin(p.getX(i) * 9) * 0.01); geo.computeVertexNormals();
  const soil = new THREE.Mesh(geo, std(0xffffff, { map: st, roughness: 1 })); soil.rotation.x = -Math.PI / 2; soil.position.y = 0.19; g.add(soil);
  shadowAll(g); g.top = 0.2; return g;
}
export function plant(seed = 1, tomatoes = 3) {
  const g = new THREE.Group(), R = rng(seed);
  const leafM = phys(0x3aa64a, { roughness: 0.5, side: THREE.DoubleSide }), stemM = std(0x2f8a3a);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.012, 0.5, 8), stemM); stem.position.y = 0.25; g.add(stem);
  const leafG = (() => { const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(0.05, 0.04, 0, 0.12); s.quadraticCurveTo(-0.05, 0.04, 0, 0); return new THREE.ShapeGeometry(s, 8); })();
  const leaves = [];
  for (let i = 0; i < 8; i++) { const l = new THREE.Mesh(leafG, leafM); const y = 0.1 + i * 0.05; l.position.set(0, y, 0); l.rotation.set(-0.9, i * 2.4, 0); g.add(l); leaves.push(l); }
  const toms = [];
  for (let i = 0; i < tomatoes; i++) { const tm = new THREE.Mesh(new THREE.SphereGeometry(0.035, 20, 14), phys(0xe8301a, { roughness: 0.25, clearcoat: 1 })); tm.scale.y = 0.85; const a = R() * 6;
    tm.position.set(Math.cos(a) * 0.05, 0.22 + i * 0.09, Math.sin(a) * 0.05); g.add(tm); toms.push(tm);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(0.015, 0.015, 5), stemM); cap.position.y = 0.03; tm.add(cap); }
  shadowAll(g);
  g.grow = v => { g.scale.set(Math.max(0.001, v), Math.max(0.001, v), Math.max(0.001, v)); };
  g.ripe = v => { toms.forEach((tm, i) => { const k = Math.max(0.001, Math.min(1, v * 1.5 - i * 0.2)); tm.scale.set(k, k * 0.85, k); tm.material.color.setRGB(0.3 + 0.61 * k, 0.65 - 0.46 * k, 0.12); }); };
  g.toms = toms; return g;
}
export function shovel() {
  const g = new THREE.Group();
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.9, 10), std(0xb07a3a)); h.position.y = 0.45; g.add(h);
  const grip = box(0.12, 0.025, 0.025, std(0x222222), 0, 0.9, 0); g.add(grip);
  const blade = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.22, 16, 1, true, -0.9, 1.8), metal(0x9aa2ab)); blade.material.side = THREE.DoubleSide; blade.position.y = -0.08; g.add(blade);
  shadowAll(g); return g;
}
export function sunHat(color = 0xe8d090) {
  const g = new THREE.Group();
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.01, 32), std(color, { roughness: 0.9 })); g.add(brim);
  const crown = new THREE.Mesh(new THREE.SphereGeometry(0.1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(color, { roughness: 0.9 })); g.add(crown);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.101, 0.101, 0.025, 24, 1, true), std(0xd8262a)); band.position.y = 0.012; g.add(band);
  shadowAll(g); return g;
}

// ---------- furnace (waste-to-energy) + light bulb + power line ----------
export function furnace() {
  const g = new THREE.Group();
  const brick = phys(0x8a3a2a, { roughness: 0.8 });
  const body = rbox(1.1, 1.1, 0.7, 0.06, phys(0x8a3a2a, { roughness: 0.6 })); body.position.y = 0.6; g.add(body);
  const mouth = box(0.6, 0.45, 0.05, new THREE.MeshBasicMaterial({ color: 0xff6a1a, toneMapped: false }), 0, 0.55, 0.395); g.add(mouth);
  const frame = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.035, 8, 4), metal(0x9aa2ab)); frame.rotation.z = Math.PI / 4; frame.scale.set(1, 0.78, 1); frame.position.set(0, 0.55, 0.41); g.add(frame);
  const stack = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 1.0, 20), brick); stack.position.set(0.35, 1.6, -0.15); g.add(stack);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.6, 16), metal()); pipe.rotation.z = Math.PI / 2; pipe.position.set(0.85, 0.9, 0); g.add(pipe);
  shadowAll(g); const plate = textPlate('POWER PLANT', 0.6, 0.11, '#fff', '#2a2f38'); plate.position.set(0, 1.0, 0.43); g.add(plate);
  g.mouthPos = new THREE.Vector3(0, 0.45, 0.42); return g;
}
export function bulb() {
  const g = new THREE.Group();
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 20), new THREE.MeshStandardMaterial({ color: 0xd8dde4, emissive: 0xffc840, emissiveIntensity: 0, roughness: 0.15, metalness: 0.1 })); glass.position.y = 0.17; g.add(glass);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.07, 0.07, 20), new THREE.MeshPhysicalMaterial({ color: 0xfff6d0, roughness: 0.1, transparent: true, opacity: 0.85 })); neck.position.y = 0.06; g.add(neck);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.08, 20), metal(0xbfc4ca)); base.position.y = -0.01; g.add(base);
  const fil = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.005, 6, 16, Math.PI), new THREE.MeshBasicMaterial({ color: 0xffb040, toneMapped: false })); fil.position.y = 0.16; g.add(fil);
  const gl = glow(0xffd070, 0.9); gl.position.y = 0.17; g.add(gl);
  const light = new THREE.PointLight(0xffd070, 0, 3, 1.5); light.position.y = 0.17; g.add(light);
  g.set = v => { glass.material.emissiveIntensity = v * 0.9; gl.material.opacity = v * 0.6; gl.scale.setScalar(0.3 + v * 0.4); light.intensity = v * 0.8; fil.material.color.setRGB(0.4 + v * 0.6, 0.2 + v * 0.5, 0.1); };
  g.set(0); return g;
}
export function wirePulse(pts, color = 0xffd040) {
  const g = new THREE.Group(); const curve = new THREE.CatmullRomCurve3(pts);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 60, 0.012, 8), std(0x1a1a1a, { roughness: 0.5 })); g.add(tube);
  const sparks = []; for (let i = 0; i < 5; i++) { const s = glow(color, 0.12); g.add(s); sparks.push(s); }
  g.update = (t, on = 1) => sparks.forEach((s, i) => { const u = (t * 0.8 + i / 5) % 1; s.position.copy(curve.getPoint(u)); s.visible = on > 0; s.material.opacity = on; });
  return g;
}

// ---------- cement: kiln + mixer truck ----------
export function mixerTruck(color = 0xf2c230) {
  const g = new THREE.Group();
  const cab = rbox(0.55, 0.55, 0.62, 0.06, phys(0xe8392b, { roughness: 0.3 })); cab.position.set(0.95, 0.55, 0); g.add(cab);
  const win = box(0.02, 0.22, 0.5, phys(0x9fd8ff, { roughness: 0.05, metalness: 0.2 }), 1.226, 0.68, 0); g.add(win);
  const chassis = box(1.9, 0.12, 0.6, std(0x30343a), 0.1, 0.3, 0); g.add(chassis);
  const drumG = new THREE.Group(); drumG.position.set(-0.1, 0.78, 0); drumG.rotation.z = 0.25; g.add(drumG);
  const pts = []; for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(new THREE.Vector2(0.06 + Math.sin(Math.PI * Math.min(1, u * 1.3)) * 0.34, (u - 0.5) * 1.2)); }
  const drumT = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#f2c230'; c.fillRect(0, 0, w, h); c.strokeStyle = '#d8262a'; c.lineWidth = 26; for (let i = -2; i < 6; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64 + 128, h); c.stroke(); } });
  const drum = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), phys(0xffffff, { map: drumT, roughness: 0.3 })); drum.rotation.z = Math.PI / 2; drumG.add(drum);
  const wm = std(0x15171a, { roughness: 0.7 });
  for (const [x, z] of [[0.95, 0.3], [0.95, -0.3], [-0.35, 0.3], [-0.35, -0.3], [-0.7, 0.3], [-0.7, -0.3]]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 20), wm); w.rotation.x = Math.PI / 2; w.position.set(x, 0.16, z); g.add(w);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.125, 12), metal()); hub.rotation.x = Math.PI / 2; hub.position.copy(w.position); g.add(hub); }
  shadowAll(g); g.update = t => { drum.rotation.y = t * 3; }; return g;
}
export function kiln() {
  const g = new THREE.Group();
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 2.2, 28), phys(0x8a929c, { metalness: 0.5, roughness: 0.4 })); tube.rotation.z = Math.PI / 2 - 0.08; tube.position.y = 0.6; g.add(tube);
  for (const x of [-0.7, 0, 0.7]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.03, 10, 32), metal(0x5a626c)); r.rotation.y = Math.PI / 2; r.position.set(x, 0.6 - x * 0.08, 0); g.add(r);
    g.add(box(0.12, 0.3, 0.5, std(0x3a3f46), x, 0.15, 0)); }
  const end = new THREE.Mesh(new THREE.CircleGeometry(0.27, 28), new THREE.MeshBasicMaterial({ color: 0xff7a1a, toneMapped: false })); end.rotation.y = -Math.PI / 2; end.position.set(-1.105, 0.69, 0); g.add(end);
  const eg = glow(0xff8a2a, 1.0); eg.position.set(-1.15, 0.69, 0); g.add(eg);
  shadowAll(g); g.update = t => { tube.rotation.x = t * 0.8; eg.material.opacity = 0.7 + 0.2 * Math.sin(t * 9); };
  return g;
}
// cement sacks
export function cementBag(seed = 1) {
  const g = new THREE.Group();
  const b = rbox(0.4, 0.12, 0.26, 0.05, std(0xd9cfb8, { roughness: 0.95 })); g.add(b);
  const p = textPlate('CEMENT', 0.26, 0.07, '#5a4a30', null); p.rotation.x = -Math.PI / 2; p.position.y = 0.061; g.add(p);
  shadowAll(g); return g;
}
// souvenir-ish money bag of shreds (clear bag)
export function moneyBag() {
  const g = new THREE.Group();
  const bag = new THREE.Mesh(new THREE.SphereGeometry(0.09, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xe8f4ff, roughness: 0.1, transparent: true, opacity: 0.35, clearcoat: 1 })); bag.scale.set(1, 1.3, 0.7); g.add(bag);
  const s = shreds(160, 9); s.userData.r.forEach((q, i) => { s.setAt(i, (q[0] - 0.5) * 0.12, (q[1] - 0.5) * 0.18, (q[2] - 0.5) * 0.07, q[3] * 3, q[4] * 6, q[5] * 3, 0.8); }); s.done(); g.add(s);
  shadowAll(g); return g;
}
export { BILL_W, BILL_H };
