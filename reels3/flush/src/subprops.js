// Props for the U-1206 reel: U-boat interior (steel hull, ribs, pipes, valve wheels, gauges, caged bulbs, deck plates),
// the deep-water toilet + valve panel, batteries, water jet, gas haze, U-boat exterior, sea, RAF patrol plane, bombs, splashes.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow } from './gumprops.js';
import { latheZ, bomber } from './ballprops.js';
import { softTex } from './onodaprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const lerp = (a, b, t) => a + (b - a) * t;
function canvasTex(w, h, draw, repeat = null) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}
// ---------- materials ----------
let _steel = null, _plate = null;
function steelTex() {
  if (_steel) return _steel;
  _steel = canvasTex(256, 256, (x, w, h) => {
    x.fillStyle = '#7d8580'; x.fillRect(0, 0, w, h); const r = rng(2);
    for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${r() < 0.5 ? 40 : 200},${r() < 0.5 ? 50 : 190},${r() < 0.5 ? 40 : 170},0.06)`; x.fillRect(r() * w, r() * h, 2 + r() * 10, 1 + r() * 3); }
    x.strokeStyle = 'rgba(30,30,30,0.5)'; x.lineWidth = 2; x.strokeRect(1, 1, w - 2, h - 2);
    x.fillStyle = 'rgba(40,40,40,0.7)'; for (let i = 8; i < w; i += 24) { x.beginPath(); x.arc(i, 6, 2.5, 0, 6.3); x.arc(i, h - 6, 2.5, 0, 6.3); x.fill(); }
    x.fillStyle = 'rgba(120,70,30,0.12)'; for (let i = 0; i < 40; i++) x.fillRect(r() * w, r() * h, 3, 10 + r() * 30);   // rust streaks
  }, [6, 3]);
  return _steel;
}
function plateTex() {
  if (_plate) return _plate;
  _plate = canvasTex(256, 256, (x, w, h) => {
    x.fillStyle = '#4d4f4c'; x.fillRect(0, 0, w, h);
    x.strokeStyle = 'rgba(150,150,140,0.35)'; x.lineWidth = 3;
    for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { const px = i * 16, py = j * 16; x.beginPath(); if ((i + j) % 2) { x.moveTo(px + 3, py + 5); x.lineTo(px + 13, py + 11); } else { x.moveTo(px + 3, py + 11); x.lineTo(px + 13, py + 5); } x.stroke(); }
  }, [4, 10]);
  return _plate;
}
export const STEEL = () => std(0xffffff, { map: steelTex(), metalness: 0.6, roughness: 0.45 });
export const BRASS = () => std(0xc89a3c, { metalness: 0.9, roughness: 0.28 });
export const RED = () => std(0xa8201a, { metalness: 0.3, roughness: 0.45 });
export const PIPE = () => std(0x6a706a, { metalness: 0.7, roughness: 0.4 });

// ---------- interior pieces ----------
export function valveWheel(r = 0.12, mat = RED()) {
  const g = new THREE.Group();
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.12, 10, 32), mat); g.add(rim);
  for (let i = 0; i < 4; i++) { const s = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.06, r * 0.06, r * 2, 8), mat); s.rotation.z = i * Math.PI / 4 * 2 / 2 + i * Math.PI / 4; g.add(s); }
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.2, r * 0.2, r * 0.3, 16), BRASS()); hub.rotation.x = Math.PI / 2; g.add(hub);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.1, r * 0.1, r * 1.2, 10), PIPE()); stem.rotation.x = Math.PI / 2; stem.position.z = -r * 0.6; g.add(stem);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function gauge(r = 0.08) {
  const g = new THREE.Group();
  const face = canvasTex(256, 256, (x) => { x.fillStyle = '#efe8d4'; x.beginPath(); x.arc(128, 128, 124, 0, 6.3); x.fill(); x.strokeStyle = '#222'; x.fillStyle = '#222';
    for (let i = 0; i <= 50; i++) { const a = Math.PI * 0.75 + i / 50 * Math.PI * 1.5, big = i % 5 === 0; x.lineWidth = big ? 5 : 2; x.beginPath(); x.moveTo(128 + Math.cos(a) * (big ? 92 : 104), 128 + Math.sin(a) * (big ? 92 : 104)); x.lineTo(128 + Math.cos(a) * 116, 128 + Math.sin(a) * 116); x.stroke();
      if (i % 10 === 0) { x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(String(i * 2), 128 + Math.cos(a) * 70, 128 + Math.sin(a) * 70); } }
    x.font = 'bold 20px sans-serif'; x.textAlign = 'center'; x.fillText('TIEFE  m', 128, 222);
    x.strokeStyle = '#b81c1c'; x.lineWidth = 10; x.beginPath(); x.arc(128, 128, 110, Math.PI * 0.75 + 0.8 * Math.PI * 1.5, Math.PI * 0.75 + Math.PI * 1.5); x.stroke(); });
  const bez = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.15, r * 1.15, 0.03, 32), BRASS()); bez.rotation.x = Math.PI / 2; g.add(bez);
  const f = new THREE.Mesh(new THREE.CircleGeometry(r, 32), std(0xffffff, { map: face, roughness: 0.6 })); f.position.z = 0.016; g.add(f);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(r, 32), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.05, metalness: 0, transparent: true, opacity: 0.18, clearcoat: 1 })); glass.position.z = 0.022; g.add(glass);
  const n = new THREE.Mesh(new THREE.BoxGeometry(r * 0.07, r * 0.85, 0.006), new THREE.MeshBasicMaterial({ color: 0x8a0e0e })); n.geometry.translate(0, r * 0.4, 0); n.position.z = 0.019; g.add(n); g.needle = n;
  g.set = v => { n.rotation.z = lerp(2.35, -2.35, v); };
  g.set(0.3);
  return g;
}
export function cagedBulb(color = 0xffd29a, intensity = 2.2, dist = 5) {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshBasicMaterial({ color, toneMapped: false })); g.add(b);
  const cage = new THREE.Mesh(new THREE.SphereGeometry(0.065, 8, 6), new THREE.MeshStandardMaterial({ color: 0x222222, wireframe: true, metalness: 0.6 })); g.add(cage);
  const L = new THREE.PointLight(color, intensity, dist, 1.6); g.add(L);
  const gl = glow(color, 0.35); g.add(gl);
  g.light = L; g.bulb = b; g.glow = gl;
  g.set = (k, col) => { L.intensity = intensity * k; gl.material.opacity = 0.9 * k; if (col !== undefined) { L.color.set(col); b.material.color.set(col); gl.material.color.set(col); } b.material.color.multiplyScalar(1); };
  return g;
}
// cylindrical pressure-hull corridor along z, floor at y = 0, radius R. Returns group with .bulbs (warm), .alarms (red)
export function hull({ R = 1.35, len = 12, seed = 3 } = {}) {
  const g = new THREE.Group(), r = rng(seed);
  const cy = R - 0.35;   // hull axis height (floor is a chord)
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(R, R, len, 40, 1, true), STEEL()); shell.material.side = THREE.BackSide; shell.rotation.x = Math.PI / 2; shell.position.y = cy; shell.receiveShadow = true; g.add(shell);
  for (let z = -len / 2 + 0.3; z < len / 2; z += 0.6) { const rib = new THREE.Mesh(new THREE.TorusGeometry(R - 0.03, 0.035, 6, 40), STEEL()); rib.position.set(0, cy, z); g.add(rib); }
  const deck = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.06, len), std(0xffffff, { map: plateTex(), metalness: 0.7, roughness: 0.5 })); deck.position.y = -0.03; deck.receiveShadow = true; g.add(deck); g.deck = deck;
  // pipe runs along both walls and the ceiling
  const pm = PIPE(), cu = std(0xb5683a, { metalness: 0.85, roughness: 0.3 });
  for (const [a, rad, m] of [[0.6, 0.04, pm], [0.75, 0.025, cu], [-0.6, 0.05, pm], [-0.8, 0.03, cu], [1.4, 0.03, pm], [1.75, 0.035, cu], [-1.5, 0.04, pm]]) {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, len, 12), m); p.rotation.x = Math.PI / 2;
    const ang = Math.PI / 2 + a; p.position.set(Math.cos(ang) * (R - 0.12), cy + Math.sin(ang) * (R - 0.12), 0); p.castShadow = true; g.add(p);
  }
  const bulbs = [], alarms = [];
  for (let z = -len / 2 + 1; z < len / 2; z += 2.2) {
    const b = cagedBulb(0xffcf8a, 1.6, 4.5); b.position.set(0.0, cy + R - 0.22, z); g.add(b); bulbs.push(b);
    const a = cagedBulb(0xff2a1a, 0, 5); a.position.set(-0.75, cy + R - 0.55, z + 1.1); g.add(a); alarms.push(a);
  }
  // wall clutter: valve wheels + gauges
  for (let z = -len / 2 + 0.7; z < len / 2; z += 1.3) {
    const s = r() < 0.5 ? 1 : -1;
    const w = valveWheel(0.07 + r() * 0.05, r() < 0.5 ? RED() : BRASS()); w.position.set(s * (R - 0.32), cy + 0.2 + r() * 0.4, z); w.rotation.y = -s * Math.PI / 2; g.add(w);
    const ga = gauge(0.05 + r() * 0.03); ga.position.set(-s * (R - 0.3), cy + 0.3 + r() * 0.3, z + 0.4); ga.rotation.y = s * Math.PI / 2; ga.set(r()); g.add(ga);
  }
  g.bulbs = bulbs; g.alarms = alarms; g.cy = cy; g.R = R;
  return g;
}
// steel deep-water toilet bowl + flush lever + valve panel (3 valves numbered) on the wall behind it (+z faces the user)
export function toiletRig() {
  const g = new THREE.Group();
  const bowl = latheZ([[0, 0.08], [0.15, 0.15], [0.3, 0.19], [0.45, 0.21]], std(0xb8bcbc, { metalness: 0.85, roughness: 0.25, side: THREE.DoubleSide }), 40);
  bowl.rotation.x = -Math.PI / 2; bowl.scale.set(1, 1.15, 1); g.add(bowl);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.42, 24), std(0x9aa0a0, { metalness: 0.8, roughness: 0.3 })); ped.position.y = 0.21; g.add(ped);
  bowl.position.y = 0.42;
  const seat = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.03, 10, 32), std(0x3a2a1c, { roughness: 0.4 })); seat.rotation.x = Math.PI / 2; seat.position.y = 0.87; seat.scale.set(1, 1.15, 1); g.add(seat);
  const lidM = std(0x4a3220, { roughness: 0.35, metalness: 0.1 });
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.03, 32), lidM); lid.scale.set(1, 1, 1.15); lid.rotation.x = Math.PI / 2 - 0.15; lid.position.set(0, 1.1, -0.24); g.add(lid);
  const hinge = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.2, 10), std(0xc89a3c, { metalness: 0.9, roughness: 0.3 })); hinge.rotation.z = Math.PI / 2; hinge.position.set(0, 0.89, -0.2); g.add(hinge);
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.15, 24), new THREE.MeshPhysicalMaterial({ color: 0x406a70, roughness: 0.05, transmission: 0, metalness: 0.2 })); water.rotation.x = -Math.PI / 2; water.position.y = 0.7; g.add(water); g.water = water;
  // valve panel
  const panel = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.55, 0.04), STEEL()); panel.position.set(0, 1.62, -0.32); g.add(panel);
  const plate = canvasTex(256, 64, (x, w, h) => { x.fillStyle = '#d8c98a'; x.fillRect(0, 0, w, h); x.fillStyle = '#222'; x.font = 'bold 26px sans-serif'; x.textAlign = 'center'; x.fillText('BEDIENUNG IN REIHENFOLGE', w / 2, 40); });
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.12), std(0xffffff, { map: plate, metalness: 0.4, roughness: 0.4 })); lab.position.set(0, 1.83, -0.295); g.add(lab);
  const valves = [], nums = [];
  for (let i = 0; i < 3; i++) {
    const v = valveWheel(0.075, i === 1 ? RED() : BRASS()); v.position.set(-0.22 + i * 0.22, 1.57, -0.27); g.add(v); valves.push(v);
    const nt = canvasTex(64, 64, (x) => { x.fillStyle = '#111'; x.beginPath(); x.arc(32, 32, 30, 0, 6.3); x.fill(); x.fillStyle = '#ffd24a'; x.font = 'bold 40px sans-serif'; x.textAlign = 'center'; x.fillText(String(i + 1), 32, 46); });
    const n = new THREE.Mesh(new THREE.CircleGeometry(0.035, 24), new THREE.MeshBasicMaterial({ map: nt, toneMapped: false })); n.position.set(-0.22 + i * 0.22, 1.45, -0.296); g.add(n); nums.push(n);
  }
  const pipeUp = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.1, 12), PIPE()); pipeUp.position.set(0.38, 0.95, -0.3); g.add(pipeUp);
  const lever = new THREE.Group(); const lv = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.22, 8), BRASS()); lv.position.y = 0.11; lever.add(lv);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.025, 12, 8), std(0x111111)); knob.position.y = 0.22; lever.add(knob);
  lever.position.set(0.38, 1.1, -0.25); g.add(lever); g.lever = lever;
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.valves = valves; g.nums = nums;
  return g;
}
// battery cells under a grated floor section (x-ray view)
export function batteries(nx = 6, nz = 4) {
  const g = new THREE.Group(), cells = [];
  const cm = std(0x3a3c40, { roughness: 0.35, metalness: 0.2 }), tm = std(0xb8752e, { metalness: 0.9, roughness: 0.3 });
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
    const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.4, 0.3), cm); c.position.set((i - (nx - 1) / 2) * 0.26, -0.25, (j - (nz - 1) / 2) * 0.34); g.add(c); cells.push(c);
    for (const s of [-1, 1]) { const tt = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.04, 8), tm); tt.position.set(c.position.x + s * 0.06, -0.03, c.position.z); g.add(tt); }
  }
  g.cells = cells; return g;
}
// water jet: streaks along parabolas from origin in direction dir; .update(t, k, dir)
export function waterJet(n = 260, { speed = 7, spread = 0.12, size = 0.03 } = {}) {
  const r = rng(12), pos = new Float32Array(n * 6), S = [];
  for (let i = 0; i < n; i++) S.push([r(), (r() - 0.5) * spread, (r() - 0.5) * spread, 0.7 + r() * 0.6]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xe8f8ff, transparent: true, opacity: 0.85, depthWrite: false })); m.frustumCulled = false;
  const g = new THREE.Group(); g.add(m);
  const P = (d, dx, dy, sp, tt, o) => { o[0] = (d.x + dx) * speed * sp * tt; o[1] = (d.y + dy) * speed * sp * tt - 4.9 * tt * tt; o[2] = d.z * speed * sp * tt; return o; };
  const a = [0, 0, 0], b = [0, 0, 0];
  g.update = (t, k = 1, dir = new THREE.Vector3(0, 0, 1)) => {
    const d = dir.clone().normalize(); m.material.opacity = 0.85 * Math.min(1, k);
    for (let i = 0; i < n; i++) {
      const [ph, dx, dy, sp] = S[i]; const tt = ((t * 2.4 + ph) % 1) * 0.5;
      if (k < 0.02) { pos.fill(0, i * 6, i * 6 + 6); continue; }
      P(d, dx, dy, sp, tt, a); P(d, dx, dy, sp, Math.max(0, tt - 0.035), b);
      pos.set([a[0], a[1], a[2], b[0], b[1], b[2]], i * 6);
    }
    geo.attributes.position.needsUpdate = true;
  };
  return g;
}
// coloured haze (gas / steam) sprites drifting in a box
export function haze(n = 26, { color = 0xc8d860, box = [2, 1.6, 8], y0 = 0.3, size = 1.6, opacity = 0.35, seed = 5 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex(), color, transparent: true, opacity: 0, depthWrite: false }));
    s.userData = { p: [(r() - 0.5) * box[0], y0 + r() * box[1], (r() - 0.5) * box[2]], v: 0.2 + r() * 0.4, s: size * (0.6 + r() * 0.8), o: opacity * (0.5 + r() * 0.5), ph: r() * 6 };
    g.add(s);
  }
  g.set = (t, k = 1) => g.children.forEach(s => { const u = s.userData; s.position.set(u.p[0] + Math.sin(t * u.v + u.ph) * 0.3, u.p[1] + ((t * 0.1 * u.v) % 0.4), u.p[2] + Math.cos(t * u.v * 0.7 + u.ph) * 0.3); s.scale.setScalar(u.s * (0.8 + 0.3 * Math.sin(t + u.ph))); s.material.opacity = u.o * k; });
  g.set(0, 0); return g;
}
// floating dust motes catching the light
export function motes(n = 140, box = [2.2, 2, 8], seed = 6) {
  const r = rng(seed), pos = new Float32Array(n * 3), base = [];
  for (let i = 0; i < n; i++) base.push([(r() - 0.5) * box[0], r() * box[1], (r() - 0.5) * box[2], r() * 6]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.012, color: 0xfff0d0, transparent: true, opacity: 0.7, depthWrite: false })); m.frustumCulled = false;
  m.update = t => { base.forEach(([x, y, z, p], i) => pos.set([x + Math.sin(t * 0.3 + p) * 0.1, y + Math.sin(t * 0.2 + p * 2) * 0.08, z + Math.cos(t * 0.25 + p) * 0.1], i * 3)); geo.attributes.position.needsUpdate = true; };
  m.update(0); return m;
}
// ---------- exterior ----------
export function uboat() {
  const g = new THREE.Group(), dark = std(0x4a5258, { metalness: 0.5, roughness: 0.55 }), light = std(0x6c767c, { metalness: 0.5, roughness: 0.5 });
  const body = latheZ([[-34, 0.2], [-30, 1.4], [-18, 3.0], [0, 3.3], [18, 3.0], [30, 1.6], [34, 0.3]], dark, 40); body.scale.set(1, 0.85, 1); g.add(body);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.3, 54), light); deck.position.y = 2.75; g.add(deck);
  const tower = new THREE.Mesh(new THREE.CapsuleGeometry(1.4, 5, 6, 16), light); tower.rotation.x = Math.PI / 2; tower.scale.set(0.9, 1, 1.6); tower.position.set(0, 4.3, -1.5); g.add(tower);
  const scope = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 4, 8), dark); scope.position.set(0, 7.5, -1); g.add(scope);
  const rail = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.05, 6, 24), dark); rail.rotation.x = Math.PI / 2; rail.position.set(0, 6.1, -1.5); rail.scale.set(0.9, 2.2, 1); g.add(rail);
  for (const s of [1, -1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(5, 0.15, 1.5), dark); p.position.set(s * 2.4, 0.5, 30); g.add(p); }
  const num = canvasTex(256, 64, (x, w, h) => { x.fillStyle = 'rgba(0,0,0,0)'; x.clearRect(0, 0, w, h); x.fillStyle = '#d8dcd8'; x.font = 'bold 44px sans-serif'; x.textAlign = 'center'; x.fillText('U-1206', w / 2, 48); });
  for (const s of [1, -1]) { const n = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.6), new THREE.MeshStandardMaterial({ map: num, transparent: true, roughness: 0.6 })); n.position.set(s * 1.27, 4.6, -1.5); n.rotation.y = s * Math.PI / 2; g.add(n); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// RAF patrol bomber: reuse the bomber model, swap US stars for RAF roundels
export function rafPlane() {
  const b = bomber({ turret: false, engines: [-9, -4.5, 4.5, 9], paint: 0x4a5640 });
  b.traverse(o => { if (o.isMesh && o.material.color && o.material.color.getHex() === 0x1d2f6b) o.parent.visible = false; });
  const roundel = () => { const g = new THREE.Group(); [[0.95, 0x22356b], [0.62, 0xf2f2ee], [0.32, 0xb8201e]].forEach(([r, c], i) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 32), std(c, { roughness: 0.5 })); m.position.z = i * 0.004; g.add(m); }); return g; };
  for (const s of [1, -1]) { const r = roundel(); r.rotation.x = -Math.PI / 2; r.position.set(s * 11, 0.05, 0.2); b.add(r); }
  return b;
}
export function bomb() {
  const g = new THREE.Group(), m = std(0x2e3430, { metalness: 0.5, roughness: 0.5 });
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.25, 1.0, 6, 16), m); body.rotation.x = Math.PI / 2; g.add(body);
  for (let i = 0; i < 4; i++) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.4, 0.35), m); f.position.z = -0.75; f.rotation.z = i * Math.PI / 2; g.add(f); }
  return g;
}
// splash column: a white cone of spray that rises and falls; .set(k 0..1)
export function splash() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xf4f8fa, roughness: 0.95, transparent: true, opacity: 0.9, emissive: 0x334048, depthWrite: false });
  const pts = [[0.9, 0], [1.4, 2.5], [2.0, 6], [2.6, 10], [2.9, 12.5], [2.4, 14.5], [1.2, 15.6], [0, 16]].map(([x, y]) => new THREE.Vector2(x, y));
  const geo = new THREE.LatheGeometry(pts, 20); const pos = geo.attributes.position, r = rng(7);
  for (let i = 0; i < pos.count; i++) { const y = pos.getY(i); if (y > 1) { const f = 1 + (r() - 0.5) * 0.35; pos.setX(i, pos.getX(i) * f); pos.setZ(i, pos.getZ(i) * f); pos.setY(i, y + (r() - 0.5) * 0.8); } }
  geo.computeVertexNormals();
  const col = new THREE.Mesh(geo, m); g.add(col);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(3, 0.8, 8, 24), m); ring.rotation.x = Math.PI / 2; g.add(ring);
  const blobs = []; for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5 + r() * 0.7, 1), m); const a = r() * 6.28; b.userData.v = [Math.cos(a) * (3 + r() * 5), 10 + r() * 8, Math.sin(a) * (3 + r() * 5)]; g.add(b); blobs.push(b); }
  g.set = k => { const up = Math.sin(Math.min(1, k * 1.15) * Math.PI * 0.5) * (k > 0.6 ? 1 - (k - 0.6) / 0.4 * 0.7 : 1);
    col.scale.set(0.6 + k * 0.6, Math.max(0.001, up), 0.6 + k * 0.6); ring.scale.setScalar(0.5 + k * 2.5);
    blobs.forEach(b => { const [vx, vy, vz] = b.userData.v, tt = k * 1.6; b.position.set(vx * tt, Math.max(0, vy * tt - 9.8 * tt * tt * 0.9), vz * tt); });
    m.opacity = k <= 0 || k >= 1 ? 0 : 0.92 * (1 - k * 0.55); g.visible = k > 0 && k < 1; };
  g.set(0); return g;
}
// sailor outfits
export const SUBCREW = { kind: 'man', shirt: 0x2b2e36, trim: 0x2b2e36, pants: 0x262a30, shoes: 0x111111, sleeves: 'long' };
export const OVERALLS = { kind: 'man', shirt: 0x5a6470, trim: 0x5a6470, pants: 0x5a6470, shoes: 0x1a1a1a, sleeves: 'long' };
// soft cap (white for the commander)
export function subCap(p, col = 0xf2f2ee) {
  const m = std(col, { roughness: 0.7, side: THREE.DoubleSide });
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.13, 0.07, 32), m); c.position.set(0, 0.2, -0.01); c.rotation.x = -0.12;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.131, 0.131, 0.035, 32, 1, true), std(0x1a1a1e, { side: THREE.DoubleSide })); band.position.y = -0.04; c.add(band);
  const peak = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.008, 24, 1, false, -1.1, 2.2), std(0x111111, { roughness: 0.3, metalness: 0.2 })); peak.position.set(0, -0.055, 0.1); peak.rotation.x = -0.1; c.add(peak);
  const badge = new THREE.Mesh(new THREE.CircleGeometry(0.018, 16), std(0xd8b030, { metalness: 0.8, roughness: 0.3 })); badge.position.set(0, -0.035, 0.133); c.add(badge);
  if (p.head.P && p.head.P.H) p.head.P.H.visible = false;
  p.head.head.add(c); return c;
}
export function woolCap(p, col = 0x2a2c34) {
  const c = new THREE.Mesh(new THREE.SphereGeometry(0.13, 28, 14, 0, Math.PI * 2, 0, 1.5), std(col, { roughness: 0.95, side: THREE.DoubleSide }));
  c.position.set(0, 0.16, -0.005); c.scale.set(1.06, 0.95, 1.12);
  const roll = new THREE.Mesh(new THREE.CylinderGeometry(0.133, 0.135, 0.04, 32, 1, true), c.material); roll.position.y = 0.012; c.add(roll);
  if (p.head.P && p.head.P.H) p.head.P.H.visible = false;
  p.head.head.add(c); return c;
}
