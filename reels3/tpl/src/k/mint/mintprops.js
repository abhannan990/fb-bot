// Props for "America Paid Almost 4 Cents for Every Penny" — dark mint factory: coil, blanking press, furnace drum,
// rim mill, striking press, coin bin, waffler, bags, piggy bank, hard hat
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const metal = (color = 0xc8ccd2, r = 0.25) => phys(color, { metalness: 0.9, roughness: r });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

export const COPPER = 0xc8743e;
export const copperMat = () => phys(COPPER, { metalness: 1, roughness: 0.28 });

// penny with our own generic face ("1¢" + year) — not a real coin design
let _pf = null;
function pennyFace() {
  return _pf || (_pf = (() => { const t = canvasTex(256, 256, (g, w, h) => {
    const gr = g.createRadialGradient(w * 0.4, h * 0.35, 10, w / 2, h / 2, 130); gr.addColorStop(0, '#f0a070'); gr.addColorStop(1, '#b8602e'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#7a3a18'; g.lineWidth = 12; g.beginPath(); g.arc(w / 2, h / 2, 112, 0, 7); g.stroke();
    g.fillStyle = '#6a2e10'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 104px Lab'; g.fillText('1¢', w / 2, h / 2 - 8);
    g.font = '900 30px Lab'; g.fillText('2025', w / 2, h / 2 + 62);
    for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * 0.3; g.font = '900 20px Lab'; g.fillText('★', w / 2 + Math.cos(a) * 88, h / 2 + Math.sin(a) * 88); }
  }); t.center.set(0.5, 0.5); t.rotation = Math.PI / 2; return t; })());
}
export function penny(r = 0.05, struck = true) {
  const edge = copperMat();
  const face = struck ? phys(0xffffff, { map: pennyFace(), metalness: 0.85, roughness: 0.3 }) : copperMat();
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.14, 48), [edge, face, face]); m.castShadow = true; return m;
}
// instanced blanks (plain copper discs)
export function blanks(n = 300, r = 0.02) {
  const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(r, r, r * 0.14, 20), copperMat(), n); m.castShadow = true; m.frustumCulled = false;
  const R = rng(n); m.userData.r = Array.from({ length: n }, () => [R(), R(), R(), R(), R(), R()]);
  const o = new THREE.Object3D();
  m.setAt = (i, x, y, z, rx, ry, rz, s = 1) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(i, o.matrix); };
  m.done = () => { m.instanceMatrix.needsUpdate = true; };
  return m;
}

// dark factory hall: floor, back wall with windows, hanging lamps that can switch on
export function factoryHall(scene) {
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), std(0x2a2e36, { roughness: 0.55, metalness: 0.2 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const stripe = new THREE.MeshBasicMaterial({ color: 0xf2c230 }); for (const x of [-1.8, 1.8]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 30), stripe); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.002, 0); scene.add(l); }
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(24, 8), std(0x1c2028, { roughness: 0.9 })); wall.position.set(0, 4, -4); scene.add(wall);
  for (let i = -3; i <= 3; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 2.2), new THREE.MeshBasicMaterial({ color: 0x2a6a8a, toneMapped: false })); w.position.set(i * 2.2, 4.2, -3.98); scene.add(w); }
  const lamps = [];
  for (let i = 0; i < 4; i++) { const g = new THREE.Group(); g.position.set(-2.4 + i * 1.6, 3.2, -0.5);
    const shade = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.22, 24, 1, true), std(0x3a3f48, { side: THREE.DoubleSide })); g.add(shade);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 10), new THREE.MeshBasicMaterial({ color: 0xffe0a0, toneMapped: false })); bulb.position.y = -0.08; g.add(bulb);
    const gl = glow(0xffd090, 0.9); gl.position.y = -0.1; g.add(gl);
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 2, 6), std(0x111111)); cord.position.y = 1.1; g.add(cord);
    const pl = new THREE.PointLight(0xffd090, 0, 7, 1.4); pl.position.y = -0.3; g.add(pl);
    scene.add(g); lamps.push({ bulb, gl, pl }); }
  return { lamps, set: (i, v) => { const L = lamps[i]; if (!L) return; L.bulb.material.color.setRGB(0.15 + 0.85 * v, 0.12 + 0.76 * v, 0.1 + 0.53 * v); L.gl.material.opacity = v; L.pl.intensity = v * 4; } };
}
// sparks: instanced glow sprites flying from a point
export function sparks(scene, n = 40, color = 0xffb040) {
  const a = []; const R = rng(n * 3);
  for (let i = 0; i < n; i++) { const s = glow(color, 0.03 + R() * 0.03); scene.add(s); a.push({ s, vx: (R() - 0.5) * 2.2, vy: 0.4 + R() * 1.6, vz: (R() - 0.2) * 1.4, o: R() }); }
  return (t, at, on = 1, life = 0.6) => a.forEach(p => { const u = ((t * 1.3 + p.o) % 1) * life; p.s.visible = on > 0; p.s.position.set(at.x + p.vx * u, at.y + p.vy * u - 4.9 * u * u, at.z + p.vz * u); p.s.material.opacity = (1 - u / life) * on; });
}

// giant copper coil (unrolls: set(u) shortens the roll and lengthens the strip)
export function coil() {
  const g = new THREE.Group();
  const roll = cyl(0.7, 0.7, 0.45, copperMat(), 64); roll.rotation.x = Math.PI / 2; roll.position.y = 0.72; g.add(roll);
  const ringsT = canvasTex(512, 512, (c, w, h) => { const gr = c.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w / 2); gr.addColorStop(0, '#3a2a20'); gr.addColorStop(0.18, '#3a2a20'); gr.addColorStop(0.2, '#d8844e'); gr.addColorStop(1, '#b8602e'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(90,40,15,0.5)'; for (let r = 55; r < 256; r += 5) { c.lineWidth = 1.2; c.beginPath(); c.arc(w / 2, h / 2, r, 0, 7); c.stroke(); } });
  const capM = phys(0xffffff, { map: ringsT, metalness: 0.7, roughness: 0.35 });
  for (const z of [-0.226, 0.226]) { const cap = new THREE.Mesh(new THREE.CircleGeometry(0.7, 64), capM); cap.position.set(0, 0.72, z); if (z < 0) cap.rotation.y = Math.PI; g.add(cap); }
  const strip = box(1, 0.01, 0.42, copperMat(), 0, 0, 0); g.add(strip);
  const stand = box(0.2, 0.75, 0.6, metal(0x3a3f48, 0.5), 0, 0.37, 0); stand.position.z = 0; g.add(stand);
  shadowAll(g);
  g.set = (u, len = 2.2) => { const s = 1 - u * 0.25; roll.scale.set(s, 1, s); g.children.filter(c => c.material === capM).forEach(c => c.scale.setScalar(s)); const L = 0.2 + u * len; strip.scale.x = L; strip.position.set(0.7 * s - 0.0 + L / 2 - 0.02, 0.72 - 0.7 * s + 0.005, 0); };
  g.roll = roll; return g;
}

// generic heavy press (blanking or striking): frame, ram that moves down, bed
export function press(color = 0x1d6fe0, label = 'PRESS') {
  const g = new THREE.Group();
  const frameM = phys(color, { roughness: 0.35 });
  g.add(box(1.0, 0.35, 0.8, frameM, 0, 0.175, 0));
  for (const x of [-0.42, 0.42]) g.add(box(0.16, 1.9, 0.7, frameM, x, 1.1, 0));
  g.add(box(1.0, 0.4, 0.8, frameM, 0, 2.15, 0));
  const bed = box(0.5, 0.08, 0.5, metal(0x9aa2ab), 0, 0.85, 0); g.add(bed);
  const ped = box(0.4, 0.5, 0.4, metal(0x5a626c), 0, 0.6, 0); g.add(ped);
  const ram = new THREE.Group(); g.add(ram);
  const rod = cyl(0.09, 0.09, 0.9, metal(0xdfe3e8, 0.15)); rod.position.y = 0.45; ram.add(rod);
  const die = cyl(0.14, 0.14, 0.12, metal(0x8a929c, 0.2)); ram.add(die);
  const warn = canvasTex(256, 32, (c, w, h) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? '#111' : '#f2c230'; c.beginPath(); c.moveTo(i * 20, h); c.lineTo(i * 20 + 16, 0); c.lineTo(i * 20 + 36, 0); c.lineTo(i * 20 + 20, h); c.fill(); } });
  const band = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.1), new THREE.MeshBasicMaterial({ map: warn })); band.position.set(0, 1.9, 0.405); g.add(band);
  const plate = textPlate(label, 0.6, 0.12, '#fff', '#111'); plate.position.set(0, 2.15, 0.405); g.add(plate);
  shadowAll(g);
  g.set = v => { ram.position.y = 0.95 + (1 - v) * 0.6; };   // v=1 -> ram down on the bed
  g.set(0); g.bedY = 0.89; return g;
}

// rotating furnace drum (annealing): glowing mouth + heat haze glows
export function furnaceDrum() {
  const g = new THREE.Group();
  const shell = cyl(0.55, 0.55, 2.6, phys(0x5a626c, { metalness: 0.6, roughness: 0.4 }), 40); shell.rotation.z = Math.PI / 2 - 0.06; shell.position.y = 0.9; g.add(shell);
  for (const x of [-0.9, 0, 0.9]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.57, 0.04, 10, 40), metal(0x3a3f48)); r.rotation.y = Math.PI / 2; r.position.set(x, 0.9 - x * 0.06, 0); g.add(r); g.add(box(0.14, 0.4, 0.8, std(0x2a2e36), x, 0.2, 0)); }
  const mouth = new THREE.Mesh(new THREE.CircleGeometry(0.48, 40), new THREE.MeshBasicMaterial({ color: 0xff6a1a, toneMapped: false })); mouth.rotation.y = Math.PI / 2; mouth.position.set(1.305, 0.82, 0); g.add(mouth);
  const inner = new THREE.Mesh(new THREE.CircleGeometry(0.3, 40), new THREE.MeshBasicMaterial({ color: 0xffd060, toneMapped: false })); inner.rotation.y = Math.PI / 2; inner.position.set(1.31, 0.82, 0); g.add(inner);
  const gl = glow(0xff7a2a, 2.0); gl.position.set(1.45, 0.82, 0); g.add(gl);
  const light = new THREE.PointLight(0xff7a2a, 3, 4, 1.6); light.position.set(1.7, 0.9, 0.2); g.add(light);
  const plate = textPlate('1,600°F', 0.5, 0.13, '#fff', '#d8262a'); plate.position.set(-0.3, 1.5, 0.3); plate.rotation.y = 0; g.add(plate);
  shadowAll(g);
  g.update = t => { shell.rotation.x = t * 1.2; gl.material.opacity = 0.75 + 0.2 * Math.sin(t * 9); light.intensity = 3 + Math.sin(t * 13) * 0.6; };
  g.mouthPos = new THREE.Vector3(1.32, 0.82, 0); return g;
}

// rim mill: a coin rolls between a wheel and a curved rail
export function rimMill() {
  const g = new THREE.Group();
  g.add(box(1.0, 0.7, 0.6, phys(0x2f8a4a, { roughness: 0.35 }), 0, 0.35, 0));
  const wheel = cyl(0.3, 0.3, 0.08, metal(0xdfe3e8, 0.2), 48); wheel.rotation.x = Math.PI / 2; wheel.position.set(0, 1.15, 0); g.add(wheel);
  for (let i = 0; i < 12; i++) { const s = box(0.04, 0.12, 0.085, metal(0x9aa2ab), 0, 0, 0); const a = i / 12 * Math.PI * 2; s.position.set(Math.cos(a) * 0.2, Math.sin(a) * 0.2, 0); s.rotation.z = a; wheel.add(s); }
  const rail = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.03, 10, 40, Math.PI), metal(0x5a626c)); rail.rotation.z = Math.PI; rail.position.set(0, 1.15, 0); g.add(rail);
  const plate = textPlate('RIM MILL', 0.5, 0.1, '#fff', '#111'); plate.position.set(0, 0.45, 0.305); g.add(plate);
  shadowAll(g); g.update = t => { wheel.rotation.z = -t * 5; }; g.center = new THREE.Vector3(0, 1.15, 0); return g;
}

// coin bin (fills up)
export function coinBin() {
  const g = new THREE.Group(); const m = metal(0x9aa2ab, 0.35);
  g.add(box(0.8, 0.05, 0.6, m, 0, 0.3, 0)); g.add(box(0.8, 0.4, 0.03, m, 0, 0.5, 0.3)); g.add(box(0.8, 0.4, 0.03, m, 0, 0.5, -0.3)); g.add(box(0.03, 0.4, 0.6, m, 0.4, 0.5, 0)); g.add(box(0.03, 0.4, 0.6, m, -0.4, 0.5, 0));
  for (const x of [-0.35, 0.35]) for (const z of [-0.25, 0.25]) g.add(box(0.04, 0.3, 0.04, m, x, 0.15, z));
  const fill = box(0.76, 1, 0.56, copperMat(), 0, 0.33, 0); g.add(fill);
  const heapT = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#b8602e'; c.fillRect(0, 0, w, h); const R = rng(4); for (let i = 0; i < 260; i++) { c.fillStyle = `rgb(${190 + R() * 50},${100 + R() * 40},${50 + R() * 30})`; c.beginPath(); c.arc(R() * w, R() * h, 10, 0, 7); c.fill(); c.strokeStyle = 'rgba(90,40,15,0.6)'; c.stroke(); } });
  const top = new THREE.Mesh(new THREE.PlaneGeometry(0.76, 0.56), std(0xffffff, { map: heapT, metalness: 0.6, roughness: 0.4 })); top.rotation.x = -Math.PI / 2; g.add(top);
  shadowAll(g);
  g.set = v => { const h = Math.max(0.001, v * 0.36); fill.scale.y = h; fill.position.y = 0.325 + h / 2; top.position.y = 0.326 + h; };
  g.set(0.1); return g;
}

// the waffler: two ridged rollers; coins come out wavy
export function waffler() {
  const g = new THREE.Group();
  g.add(box(1.0, 0.8, 0.7, phys(0xd8262a, { roughness: 0.35 }), 0, 0.4, 0));
  const rolls = [];
  for (const z of [-0.09, 0.09]) { const r = new THREE.Group(); r.position.set(0, 0.92, z); g.add(r); rolls.push(r);
    const core = cyl(0.08, 0.08, 0.6, metal(0xc8ccd2, 0.2)); core.rotation.z = Math.PI / 2; r.add(core);
    for (let i = 0; i < 8; i++) { const ridge = box(0.6, 0.03, 0.03, metal(0x9aa2ab), 0, 0, 0); const a = i / 8 * Math.PI * 2; ridge.position.set(0, Math.cos(a) * 0.085, Math.sin(a) * 0.085); r.add(ridge); } }
  const plate = textPlate('WAFFLER', 0.6, 0.13, '#fff', '#111'); plate.position.set(0, 0.5, 0.355); g.add(plate);
  shadowAll(g); g.update = t => { rolls[0].rotation.x = t * 8; rolls[1].rotation.x = -t * 8; }; g.top = new THREE.Vector3(0, 0.95, 0); return g;
}
// a wavy, crushed coin
export function wavyCoin(r = 0.05) {
  const geo = new THREE.CylinderGeometry(r, r, r * 0.14, 40, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + Math.sin(p.getX(i) / r * 6) * r * 0.18);
  geo.computeVertexNormals(); const m = new THREE.Mesh(geo, copperMat()); m.castShadow = true; return m;
}
// canvas money sack
export function sack(label = 'FEDERAL RESERVE') {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push(new THREE.Vector2(0.18 * Math.sin(Math.PI * Math.min(1, u * 1.15)) + (u > 0.85 ? 0.03 : 0), u * 0.45)); }
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), std(0xcdb88e, { roughness: 1 })); g.add(body);
  const tie = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 8, 20), std(0x8a5a2a)); tie.rotation.x = Math.PI / 2; tie.position.y = 0.4; g.add(tie);
  const p = textPlate(label, 0.26, 0.06, '#3a2a10', null); p.position.set(0, 0.22, 0.175); g.add(p);
  shadowAll(g); return g;
}
export function piggyBank(color = 0xf28ab0) {
  const g = new THREE.Group(); const m = phys(color, { roughness: 0.3, clearcoat: 1 });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 24), m); body.scale.set(1.25, 1, 1); g.add(body);
  const snout = cyl(0.045, 0.05, 0.05, m, 24); snout.rotation.z = Math.PI / 2; snout.position.x = 0.16; g.add(snout);
  for (const z of [-0.025, 0.025]) { const n = new THREE.Mesh(new THREE.CircleGeometry(0.01, 12), std(0x8a3a5a)); n.rotation.y = Math.PI / 2; n.position.set(0.186, 0, z); g.add(n); }
  for (const z of [-0.06, 0.06]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.05, 12), m); e.position.set(0.08, 0.11, z); g.add(e); const eye = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), std(0x111111)); eye.position.set(0.135, 0.04, z * 0.8); g.add(eye); }
  for (const x of [-0.07, 0.07]) for (const z of [-0.05, 0.05]) { const l = cyl(0.025, 0.025, 0.06, m, 12); l.position.set(x, -0.11, z); g.add(l); }
  const slot = box(0.06, 0.004, 0.012, std(0x3a1a2a), 0, 0.12, 0); g.add(slot);
  shadowAll(g); g.slot = new THREE.Vector3(0, 0.13, 0); return g;
}
export function hardHat(color = 0xf2c230) {
  const g = new THREE.Group(); const m = phys(color, { roughness: 0.3 });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.115, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), m); dome.scale.y = 0.85; g.add(dome);
  const brim = cyl(0.13, 0.13, 0.012, m, 32); brim.scale.z = 1.15; brim.position.z = 0.015; g.add(brim);
  const ridge = box(0.02, 0.03, 0.2, m, 0, 0.09, 0); g.add(ridge);
  shadowAll(g); return g;
}
export function scale() {
  const g = new THREE.Group();
  g.add(box(0.36, 0.06, 0.26, phys(0xe8e8ec), 0, 0.03, 0));
  const pan = cyl(0.12, 0.12, 0.012, metal(0xdfe3e8, 0.2)); pan.position.y = 0.07; g.add(pan);
  shadowAll(g); g.panY = 0.08; return g;
}
export { glow, textPlate };
