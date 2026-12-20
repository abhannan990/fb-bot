// Props for "Where Does Your Bank Put Your Savings?" — bright daytime bank lobby (marble, tall sunny windows,
// teller counter with framed glass), round vault, bank front with columns, flying bills, car + keys, shop counter,
// card, bar chart, balance scale, coins.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll, bill, billStack, billMat, BILL_W, BILL_H } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const metal = (color = 0xc8ccd2, r = 0.25) => phys(color, { metalness: 0.9, roughness: r });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

function marbleTex(base = '#efe9e0', vein = 'rgba(120,110,100,0.25)', seed = 3) {
  return canvasTex(512, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const R = rng(seed);
    for (let i = 0; i < 26; i++) { g.strokeStyle = vein; g.lineWidth = 0.6 + R() * 2; g.beginPath(); let x = R() * w, y = R() * h; g.moveTo(x, y); for (let k = 0; k < 14; k++) { x += (R() - 0.3) * 50; y += (R() - 0.5) * 40; g.lineTo(x, y); } g.stroke(); }
    g.strokeStyle = 'rgba(0,0,0,0.08)'; g.lineWidth = 2; for (let i = 0; i <= w; i += 128) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } });
}

// bright bank lobby: marble floor, cream walls, tall windows with sun shafts, counter with framed glass, vault in back
export function bankLobby(scene) {
  const ft = marbleTex(); ft.wrapS = ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(6, 6);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), phys(0xffffff, { map: ft, roughness: 0.25, clearcoat: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wallM = std(0xf2e6d2, { roughness: 0.9 });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(14, 6), wallM); back.position.set(0, 3, -3); back.receiveShadow = true; scene.add(back);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(14, 6), wallM); side.position.set(-3.5, 3, 0); side.rotation.y = Math.PI / 2; scene.add(side);
  const side2 = side.clone(); side2.position.x = 3.5; side2.rotation.y = -Math.PI / 2; scene.add(side2);
  const front = back.clone(); front.position.z = 3.5; front.rotation.y = Math.PI; scene.add(front);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), std(0xfaf4ea)); ceil.position.y = 4.4; ceil.rotation.x = Math.PI / 2; scene.add(ceil);
  const fill = new THREE.PointLight(0xfff4e0, 3, 9, 1.2); fill.position.set(0, 3.8, 1.5); scene.add(fill);
  // tall windows on the back wall: bright sky
  const skyT = canvasTex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5fb6ff'); gr.addColorStop(0.7, '#cfe9ff'); gr.addColorStop(1, '#e8f4e0'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const frameM = std(0xb88a4a, { roughness: 0.5 });
  for (const [x, z, ry] of [[-2.2, -2.99, 0], [2.2, -2.99, 0], [-1.8, 3.49, Math.PI], [1.8, 3.49, Math.PI]]) { const wg = new THREE.Group(); wg.position.z = z; wg.rotation.y = ry; scene.add(wg); const win = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 3.0), new THREE.MeshBasicMaterial({ map: skyT, toneMapped: false })); win.position.set(x * (ry ? -1 : 1), 2.4, 0); wg.add(win); const X = x * (ry ? -1 : 1);
    wg.add(box(1.2, 0.08, 0.06, frameM, X, 3.92, 0.02), box(1.2, 0.08, 0.06, frameM, X, 0.88, 0.02), box(0.06, 3.1, 0.06, frameM, X, 2.4, 0.02), box(0.08, 3.1, 0.06, frameM, X - 0.58, 2.4, 0.02), box(0.08, 3.1, 0.06, frameM, X + 0.58, 2.4, 0.02));
    if (ry) continue; const shaft = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 5), new THREE.MeshBasicMaterial({ color: 0xfff2d0, transparent: true, opacity: 0.08, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    shaft.position.set(x + 0.4, 2.0, -1.4); shaft.rotation.set(-0.9, 0, 0.15); scene.add(shaft); }
  // columns
  for (const x of [-1.2, 1.2]) { const c = cyl(0.16, 0.16, 4.2, std(0xf6f0e6, { roughness: 0.5 }), 24); c.position.set(x, 2.1, -2.6); c.castShadow = true; scene.add(c); }
  // sign
  const sign = textPlate('FIRST SAVINGS BANK', 1.6, 0.22, '#b8863a', null); sign.position.set(0, 3.6, -2.95); scene.add(sign);
  // plants
  for (const x of [-2.8, 2.8]) { const pot = cyl(0.18, 0.14, 0.4, std(0x3a3a3a, { roughness: 0.4 })); pot.position.set(x, 0.2, -2.4); scene.add(pot); const R = rng(x > 0 ? 3 : 5);
    for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 8), std(0x3f8a3a, { roughness: 0.6 })); l.scale.set(0.5, 1.4, 0.2); l.position.set(x + (R() - 0.5) * 0.3, 0.6 + R() * 0.5, -2.4 + (R() - 0.5) * 0.3); l.rotation.set(R() - 0.5, R() * 3, R() - 0.5); scene.add(l); } }
  // daylight: warm key through the windows + soft fill
  const sunL = new THREE.DirectionalLight(0xfff0d8, 2.2); sunL.position.set(2, 5, -4); sunL.castShadow = true; sunL.shadow.mapSize.set(1024, 1024);
  const sc = sunL.shadow.camera; sc.left = sc.bottom = -4; sc.right = sc.top = 4; scene.add(sunL, sunL.target);
  return {};
}
export function tellerCounter(w = 2.4) {
  const g = new THREE.Group(); const wood = phys(0x7a4a28, { roughness: 0.45, clearcoat: 0.6 });
  g.add(box(w, 1.05, 0.55, wood, 0, 0.525, 0));
  g.add(box(w + 0.06, 0.04, 0.62, phys(0x2a2a2a, { roughness: 0.25, clearcoat: 1 }), 0, 1.07, 0));
  for (let i = 0; i < 6; i++) g.add(box(0.02, 0.8, 0.01, phys(0xc8a050, { metalness: 0.8, roughness: 0.3 }), -w / 2 + 0.2 + i * (w - 0.4) / 5, 0.5, 0.28));
  shadowAll(g); g.topY = 1.09; return g;
}
export function vault() {
  const g = new THREE.Group(); const steel = metal(0xb8bec8, 0.3);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.12, 20, 64), steel); ring.position.y = 1.15; g.add(ring);
  const inside = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 1.6, 48, 1, true), std(0x4a4e56, { side: THREE.BackSide })); inside.rotation.x = Math.PI / 2; inside.position.set(0, 1.15, -0.8); g.add(inside);
  const backW = new THREE.Mesh(new THREE.CircleGeometry(0.95, 48), std(0x3a3e46)); backW.position.set(0, 1.15, -1.6); g.add(backW);
  // empty shelves inside
  for (const y of [0.75, 1.15, 1.55]) g.add(box(1.3, 0.03, 0.4, steel, 0, y, -1.3));
  const lamp = new THREE.PointLight(0xfff0d0, 2, 3, 1.5); lamp.position.set(0, 1.7, -1.0); g.add(lamp);
  // the door on a hinge at the right
  const hinge = new THREE.Group(); hinge.position.set(0.95, 1.15, 0.12); g.add(hinge);
  const door = cyl(0.94, 0.94, 0.22, steel, 64); door.rotation.x = Math.PI / 2; door.position.x = -0.95; hinge.add(door);
  const hub = cyl(0.12, 0.12, 0.08, metal(0xd8c070, 0.2), 24); hub.rotation.x = Math.PI / 2; hub.position.set(-0.95, 0, 0.15); hinge.add(hub);
  const wheel = new THREE.Group(); wheel.position.set(-0.95, 0, 0.2); hinge.add(wheel);
  for (let i = 0; i < 3; i++) { const sp = box(0.7, 0.04, 0.04, metal(0xd8c070, 0.2)); sp.rotation.z = i * Math.PI / 3; wheel.add(sp); }
  for (let i = 0; i < 8; i++) { const b = cyl(0.05, 0.05, 0.12, steel, 12); const a = i / 8 * Math.PI * 2; b.position.set(-0.95 + Math.cos(a) * 0.7, Math.sin(a) * 0.7, 0.13); b.rotation.x = Math.PI / 2; hinge.add(b); }
  shadowAll(g); g.open = v => { hinge.rotation.y = -v * 1.7; }; g.spin = a => { wheel.rotation.z = a; };
  return g;
}
export function bankFront(scene) {
  const g = new THREE.Group(); const stone = std(0xf0e8da, { roughness: 0.7 });
  g.add(box(4.4, 3.4, 1.2, stone, 0, 1.7, -0.6));
  g.add(box(4.8, 0.3, 1.6, stone, 0, 3.55, -0.4));
  const tri = new THREE.Shape(); tri.moveTo(-2.4, 0); tri.lineTo(2.4, 0); tri.lineTo(0, 0.9); tri.closePath();
  const ped = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: 0.3, bevelEnabled: false }), stone); ped.position.set(0, 3.7, 0.0); g.add(ped);
  for (let i = 0; i < 6; i++) { const c = cyl(0.16, 0.18, 3.2, stone, 20); c.position.set(-2.0 + i * 0.8, 1.6, 0.25); g.add(c); }
  g.add(box(5, 0.2, 2, stone, 0, 0.1, 0.2), box(5.2, 0.12, 2.2, stone, 0, 0.0, 0.25));
  const door = box(0.9, 1.8, 0.05, phys(0x2a3a5a), 0, 1.1, 0.01); g.add(door);
  const sign = textPlate('BANK', 1.4, 0.36, '#b8863a', null); sign.position.set(0, 3.55, 0.42); g.add(sign);
  // windows the money flies out of
  for (const x of [-1.6, 1.6]) g.add(box(0.7, 1.0, 0.05, new THREE.MeshBasicMaterial({ color: 0x1a2a3a }), x, 2.3, 0.01));
  shadowAll(g); scene.add(g); return g;
}
export function cityGround(scene) {
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), std(0x8ec46a)); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; scene.add(grass);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(80, 3), std(0x4a4e56, { roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.set(0, 0.01, 3); road.receiveShadow = true; scene.add(road);
  const R = rng(9); const cols = [0xe8c8a0, 0xd8a080, 0xa8c8e8, 0xf0e0b0];
  for (let i = 0; i < 14; i++) { const h = 1.5 + R() * 4; const b = box(1.4 + R(), h, 1.4, std(cols[i % 4]), -14 + i * 2.2 + R() * 0.5, h / 2, -6 - R() * 3); b.castShadow = true; scene.add(b); }
}
// many bills flying along arcs from A to fan-out targets; update(k) 0..1
export function billFlock(n = 60, seed = 3) {
  const g = new THREE.Group(), R = rng(seed), mat = billMat(100), F = [];
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(BILL_W * 2, BILL_H * 2), mat); g.add(m); F.push({ m, a: R() * Math.PI * 2, d: 2 + R() * 8, h: 1 + R() * 3, o: R() * 0.6, s: 2 + R() * 6 }); }
  g.update = (k, from) => F.forEach(f => { const u = Math.max(0, Math.min(1, (k - f.o * 0.5) / 0.6)); f.m.visible = u > 0 && u < 1;
    f.m.position.set(from.x + Math.cos(f.a) * f.d * u, from.y + Math.sin(u * Math.PI) * f.h, from.z + 0.5 + Math.abs(Math.sin(f.a)) * f.d * u * 0.8); f.m.rotation.set(u * f.s, u * f.s * 0.7, u * 3); });
  return g;
}
export function car(color = 0xd8262a) {
  const g = new THREE.Group(); const paint = phys(color, { roughness: 0.2, clearcoat: 1, metalness: 0.3 });
  const body = box(1.9, 0.45, 0.9, paint, 0, 0.45, 0); g.add(body);
  const cab = box(1.0, 0.38, 0.84, paint, -0.1, 0.86, 0); g.add(cab);
  const glassM = new THREE.MeshBasicMaterial({ color: 0x1a2a3a });
  g.add(box(0.02, 0.3, 0.74, glassM, 0.41, 0.86, 0), box(0.86, 0.3, 0.02, glassM, -0.1, 0.86, 0.43), box(0.86, 0.3, 0.02, glassM, -0.1, 0.86, -0.43));
  for (const x of [-0.6, 0.6]) for (const z of [-0.45, 0.45]) { const w = cyl(0.2, 0.2, 0.14, std(0x111111, { roughness: 0.6 }), 24); w.rotation.x = Math.PI / 2; w.position.set(x, 0.22, z); g.add(w); const hub = cyl(0.1, 0.1, 0.15, metal(), 16); hub.rotation.x = Math.PI / 2; hub.position.set(x, 0.22, z); g.add(hub); }
  for (const z of [-0.3, 0.3]) { const l = new THREE.Mesh(new THREE.CircleGeometry(0.07, 16), new THREE.MeshBasicMaterial({ color: 0xfff6d0, toneMapped: false })); l.position.set(0.951, 0.52, z); l.rotation.y = Math.PI / 2; g.add(l); }
  const bow = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.04, 10, 24), phys(0xffd040)); bow.position.set(-0.1, 1.1, 0); g.add(bow);
  shadowAll(g); return g;
}
export function keys() {
  const g = new THREE.Group(); const m = metal(0xd8dce2, 0.2);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.003, 8, 24), m); g.add(ring);
  const fob = box(0.03, 0.05, 0.012, phys(0x111111), 0, -0.04, 0); g.add(fob);
  const k = box(0.008, 0.045, 0.002, m, 0.02, -0.035, 0); g.add(k);
  shadowAll(g); return g;
}
export function card(color = '#1d4fc8') {
  const t = canvasTex(256, 160, (c, w, h) => { const gr = c.createLinearGradient(0, 0, w, h); gr.addColorStop(0, color); gr.addColorStop(1, '#0a1a4a'); c.fillStyle = gr; c.beginPath(); c.roundRect(0, 0, w, h, 16); c.fill();
    c.fillStyle = '#e8c060'; c.fillRect(28, 56, 40, 30); c.fillStyle = '#fff'; c.font = '700 18px Lab'; c.fillText('•••• •••• •••• 4821', 28, 122); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.0856, 0.054), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: 0.3, side: THREE.DoubleSide })); m.castShadow = true; return m;
}
export function cardReader() {
  const g = new THREE.Group(); g.add(box(0.09, 0.03, 0.16, phys(0x222228), 0, 0.015, 0));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.05), new THREE.MeshBasicMaterial({ color: 0x29e07a, toneMapped: false })); scr.rotation.x = -Math.PI / 2 + 0.3; scr.position.set(0, 0.032, -0.03); g.add(scr);
  shadowAll(g); g.scr = scr; return g;
}
// bar chart: two (or more) bars that grow; set(k)
export function bars(spec) {   // spec: [{v, color, label}], height of v=1 is 1 m
  const g = new THREE.Group(); const B = [];
  spec.forEach((s, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.26, 1, 0.26), phys(s.color, { roughness: 0.3 })); m.position.x = (i - (spec.length - 1) / 2) * 0.44; g.add(m);
    const lab = textPlate(s.label, 0.4, 0.11, '#fff', s.bg || '#1d2a44'); lab.position.set(m.position.x, 0, 0.17); g.add(lab);
    B.push({ m, lab, v: s.v }); });
  g.set = k => B.forEach((b, i) => { const h = Math.max(0.004, b.v * Math.max(0, Math.min(1, k * 1.4 - i * 0.4))); b.m.scale.y = h; b.m.position.y = h / 2; b.lab.position.y = h + 0.1; b.lab.scale.setScalar(Math.max(0.001, Math.min(1, (k * 1.4 - i * 0.4) * 2))); });
  shadowAll(g); return g;
}
// balance scale: tilt(v) -1..1 (positive = right pan down)
export function balance() {
  const g = new THREE.Group(); const brass = metal(0xd8b050, 0.25);
  g.add(cyl(0.25, 0.3, 0.06, brass, 32)); const post = cyl(0.03, 0.03, 1.1, brass, 16); post.position.y = 0.58; g.add(post);
  const beam = new THREE.Group(); beam.position.y = 1.12; g.add(beam);
  beam.add(box(1.4, 0.04, 0.05, brass));
  const pans = [];
  for (const s of [-1, 1]) { const hang = new THREE.Group(); hang.position.x = s * 0.68; beam.add(hang);
    for (const a of [0, 2.1, 4.2]) { const ch = cyl(0.003, 0.003, 0.4, brass, 6); ch.position.set(Math.cos(a) * 0.1, -0.2, Math.sin(a) * 0.1); ch.rotation.set(Math.sin(a) * 0.24, 0, -Math.cos(a) * 0.24); hang.add(ch); }
    const pan = cyl(0.22, 0.16, 0.04, brass, 32); pan.position.y = -0.42; hang.add(pan); pans.push(hang); }
  g.tilt = v => { beam.rotation.z = -v * 0.32; pans.forEach(p => { p.rotation.z = v * 0.32; }); };
  g.panPos = (i) => { g.updateMatrixWorld(true); return pans[i].localToWorld(new THREE.Vector3(0, -0.39, 0)); };
  shadowAll(g); return g;
}
export function passbook() {
  const g = new THREE.Group();
  const cov = box(0.1, 0.006, 0.14, phys(0x1d5a3a, { roughness: 0.5 })); g.add(cov);
  const pg = new THREE.Mesh(new THREE.PlaneGeometry(0.095, 0.135), new THREE.MeshStandardMaterial({ map: canvasTex(200, 284, (c, w, h) => { c.fillStyle = '#fbf6e8'; c.fillRect(0, 0, w, h); c.strokeStyle = '#c8b898'; for (let y = 30; y < h; y += 24) { c.beginPath(); c.moveTo(10, y); c.lineTo(w - 10, y); c.stroke(); } c.fillStyle = '#1d2a44'; c.font = '900 26px Lab'; c.fillText('SAVINGS', 20, 24); c.font = '700 22px Lab'; c.fillText('+ $1,000.00', 20, 70); c.fillStyle = '#29a35a'; c.fillText('+ $4.00 int.', 20, 118); }), roughness: 0.9 }));
  pg.rotation.x = -Math.PI / 2; pg.position.y = 0.0035; g.add(pg);
  shadowAll(g); return g;
}
export function coin(r = 0.03, color = 0xd8b050) { const c = cyl(r, r, r * 0.15, metal(color, 0.25), 32); c.castShadow = true; return c; }
export { glow, textPlate, canvasTex, bill, billStack, billMat, BILL_W, BILL_H };
