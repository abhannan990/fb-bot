// Props for "Why Do Coins Have Ridges?" — candlelit 1600s clipper workshop (table, candle, coin piles, shears, file,
// framed portrait + wanted notice) and a modern coin macro (reeded dime/quarter with real ridge counts, smooth cent/nickel).
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const metal = (color, r = 0.3) => new THREE.MeshPhysicalMaterial({ color, metalness: 1, roughness: r, clearcoat: 0.3 });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
export const SILVER = 0xd8dce2, GOLD = 0xf0c050, COPPER = 0xc8784a, NICKEL = 0xb8bcc0;

// coin face texture: rim ring, a simple profile or a big number, a year
function faceTex(kind, color, seed) {
  return canvasTex(256, 256, (g, w, h) => {
    const c = new THREE.Color(color), hex = '#' + c.getHexString(), dark = '#' + c.clone().multiplyScalar(0.55).getHexString();
    g.fillStyle = hex; g.fillRect(0, 0, w, h);
    g.strokeStyle = dark; g.lineWidth = 8; g.beginPath(); g.arc(128, 128, 112, 0, 7); g.stroke();
    g.fillStyle = dark;
    if (kind === 'old') { // hammered: uneven crude profile + dots
      g.beginPath(); g.ellipse(128, 120, 42, 52, 0, 0, 7); g.fill(); g.fillStyle = hex; g.beginPath(); g.ellipse(146, 112, 30, 40, 0, 0, 7); g.fill();
      g.fillStyle = dark; const R = rng(seed); for (let i = 0; i < 40; i++) { const a = i / 40 * 6.28; g.fillRect(128 + Math.cos(a) * 96 - 3, 128 + Math.sin(a) * 96 - 3, 6, 6 + R() * 3); }
      g.font = '900 30px serif'; g.textAlign = 'center'; g.fillText('1690', 128, 210);
    } else { g.font = '900 96px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(kind, 128, 120); g.font = '700 28px sans-serif'; g.fillText('2026', 128, 200); }
  });
}
// coin: radius r, thickness th; opts {kind, color, reeds (0 = smooth), clip (0..1 bite taken out of one side)}
export function coin(r = 0.03, th = 0.004, o = {}) {
  const g = new THREE.Group(); const col = o.color ?? SILVER; const m = metal(col, o.rough ?? 0.28);
  const fm = new THREE.MeshPhysicalMaterial({ map: faceTex(o.kind || 'old', col, o.seed || 1), metalness: 0.85, roughness: 0.35 });
  const seg = 96, sh = new THREE.Shape();
  const clipR = a => { const d = Math.atan2(Math.sin(a - 0.3), Math.cos(a - 0.3)); return 1 - (o.clip || 0) * 0.12 * Math.max(0, 1 - Math.abs(d) / 0.9); };
  for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2, rr = r * clipR(a); i ? sh.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : sh.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: th, bevelEnabled: true, bevelSize: th * 0.15, bevelThickness: th * 0.15, bevelSegments: 2, curveSegments: 96 }), [fm, m]);
  // ExtrudeGeometry UVs are in shape units -> remap to 0..1 over the face
  const uv = body.geometry.attributes.uv, p = body.geometry.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / (2 * r) + 0.5, p.getY(i) / (2 * r) + 0.5);
  body.position.z = -th / 2; g.add(body);
  if (o.reeds) { const ridge = new THREE.InstancedMesh(new THREE.BoxGeometry(r * 0.03, r * 0.022, th * 1.02), metal(new THREE.Color(col).multiplyScalar(0.7).getHex(), 0.3), o.reeds); const M = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(1, 1, 1);
    for (let i = 0; i < o.reeds; i++) { const a = i / o.reeds * Math.PI * 2; q.setFromAxisAngle(new THREE.Vector3(0, 0, 1), a); M.compose(new THREE.Vector3(Math.cos(a) * r * 1.005, Math.sin(a) * r * 1.005, 0), q, s); ridge.setMatrixAt(i, M); }
    g.add(ridge); g.ridge = ridge; }
  shadowAll(g); g.r = r; return g;
}
// a reeded coin with a shaved patch (ridges missing over an arc) for "everyone can see it"
export function shavedCoin(r = 0.03, th = 0.004, reeds = 118) {
  const g = coin(r, th, { kind: '25', color: SILVER, reeds, clip: 0.6 });
  const M = new THREE.Matrix4(); for (let i = 0; i < reeds; i++) { const a = i / reeds * Math.PI * 2; const d = Math.atan2(Math.sin(a - 0.3), Math.cos(a - 0.3)); if (Math.abs(d) < 0.7) { g.ridge.getMatrixAt(i, M); M.scale(new THREE.Vector3(0.001, 0.001, 0.001)); g.ridge.setMatrixAt(i, M); } }
  return g;
}
export function pile(n = 40, seed = 3, colors = [SILVER, SILVER, GOLD]) {
  const g = new THREE.Group(), R = rng(seed);
  for (let i = 0; i < n; i++) { const c = coin(0.018 + R() * 0.006, 0.003, { color: colors[i % colors.length], seed: i, clip: R() * 0.6 }); const a = R() * 6.28, d = Math.sqrt(R()) * 0.12;
    c.position.set(Math.cos(a) * d, 0.003 + (0.12 - d) * 0.25 * R(), Math.sin(a) * d); c.rotation.set(-Math.PI / 2 + (R() - 0.5) * 0.5, 0, R() * 6.28); g.add(c); }
  return g;
}
export function shavings(n = 60, seed = 5) {
  const g = new THREE.Group(), R = rng(seed), m = metal(SILVER, 0.2);
  for (let i = 0; i < n; i++) { const s = new THREE.Mesh(new THREE.TorusGeometry(0.004 + R() * 0.004, 0.0007, 4, 10, 1.5 + R() * 2), m); s.userData = { x: (R() - 0.5) * 0.08, z: (R() - 0.5) * 0.08, o: R() }; s.rotation.set(R() * 6, R() * 6, R() * 6); g.add(s); }
  return g;
}
export function candle() {
  const g = new THREE.Group();
  const wax = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.024, 0.16, 20), std(0xf2e6c8, { roughness: 0.6 })); wax.position.y = 0.08; g.add(wax);
  const dish = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 0.012, 24), metal(0x8a6a3a, 0.4)); dish.position.y = 0.006; g.add(dish);
  const fl = new THREE.Mesh(new THREE.SphereGeometry(0.008, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffd080, toneMapped: false })); fl.scale.set(1, 2.4, 1); fl.position.y = 0.182; g.add(fl);
  const gl = glow(0xffa040, 0.25); gl.position.y = 0.18; g.add(gl);
  const L = new THREE.PointLight(0xffa850, 3.5, 3.5, 1.6); L.position.y = 0.2; L.castShadow = true; L.shadow.mapSize.set(512, 512); g.add(L);
  shadowAll(g); wax.castShadow = false;
  g.tick = t => { const f = 1 + Math.sin(t * 17) * 0.06 + Math.sin(t * 7.3) * 0.08; L.intensity = 3.5 * f; fl.scale.set(1, 2.4 * f, 1); fl.position.x = Math.sin(t * 5) * 0.0015; gl.scale.setScalar(0.25 * f); };
  return g;
}
export function workshop(scene) {
  const wood = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a2e18'; g.fillRect(0, 0, w, h); for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(${20 + (i * 37) % 40},${12 + (i * 13) % 20},6,0.5)`; g.lineWidth = 1 + (i % 3); g.beginPath(); const y = (i * 53) % h; g.moveTo(0, y); g.bezierCurveTo(w / 3, y + 6, w * 2 / 3, y - 6, w, y + 2); g.stroke(); } });
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping; wood.repeat.set(2, 2);
  const table = box(1.6, 0.05, 0.9, std(0xffffff, { map: wood, roughness: 0.55 }), 0, 0.75, 0); table.receiveShadow = true; scene.add(table);
  const stone = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#5a5048'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3a322c'; g.lineWidth = 5; for (let y = 0; y < h; y += 42) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let x = ((y / 42) % 2) * 40; x < w; x += 80) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 42); g.stroke(); } } });
  stone.wrapS = stone.wrapT = THREE.RepeatWrapping; stone.repeat.set(4, 2);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 3), std(0xffffff, { map: stone, roughness: 0.95 })); wall.position.set(0, 1.5, -0.6); wall.receiveShadow = true; scene.add(wall);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), std(0x2a1e14)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const amb = new THREE.HemisphereLight(0x5a6a8a, 0x1a1008, 0.35); scene.add(amb);
  return { topY: 0.775 };
}
export function shears() {
  const g = new THREE.Group(); const iron = metal(0x6a6a70, 0.5);
  for (const s of [-1, 1]) { const b = new THREE.Group(); const blade = new THREE.Mesh(new THREE.ConeGeometry(0.009, 0.12, 4), iron); blade.rotation.z = -Math.PI / 2; blade.scale.set(1, 1, 0.3); blade.position.set(0.06, 0, 0); const arm = box(0.06, 0.005, 0.006, iron, -0.03, 0, s * 0.006); const handle = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.004, 8, 20), iron); handle.rotation.x = Math.PI / 2; handle.position.set(-0.07, 0, s * 0.014); b.add(blade, arm, handle); b.rotation.y = s * 0.12; b.userData.s = s; g.add(b); }
  g.snip = k => g.children.forEach(b => { b.rotation.y = b.userData.s * 0.25 * (1 - k); });
  shadowAll(g); return g;
}
// framed silhouette portrait (wig + coat) + caption plate, for the Newton beat
export function portrait() {
  const g = new THREE.Group();
  const frame = box(0.5, 0.62, 0.03, metal(0xb08a3a, 0.45)); g.add(frame);
  const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.54), new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTex(256, 330, (c, w, h) => {
    const gr = c.createRadialGradient(w / 2, h * 0.4, 20, w / 2, h / 2, w); gr.addColorStop(0, '#8a6a3a'); gr.addColorStop(1, '#2a1a0c'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = '#120a04'; c.beginPath(); c.ellipse(w / 2, h * 0.38, 46, 58, 0, 0, 7); c.fill();                       // head
    c.beginPath(); c.ellipse(w / 2 - 40, h * 0.48, 30, 70, 0.15, 0, 7); c.fill(); c.beginPath(); c.ellipse(w / 2 + 40, h * 0.48, 30, 70, -0.15, 0, 7); c.fill();   // long wig
    c.beginPath(); c.moveTo(20, h); c.quadraticCurveTo(w / 2, h * 0.55, w - 20, h); c.fill();                           // coat
    }) }));
  pic.position.z = 0.016; g.add(pic);
  const plate = textPlate('ISAAC NEWTON', 0.36, 0.06, '#2a1a0c', '#d8b860'); plate.position.set(0, -0.36, 0.02); g.add(plate);
  shadowAll(g); return g;
}
export function wanted() {
  return new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.36), new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide, map: canvasTex(256, 330, (c, w, h) => {
    c.fillStyle = '#e8d8b0'; c.fillRect(0, 0, w, h); c.fillStyle = '#3a2410'; c.textAlign = 'center'; c.font = '900 44px serif'; c.fillText('WANTED', w / 2, 60);
    c.font = '700 24px serif'; c.fillText('COIN CLIPPERS', w / 2, 100); c.font = '20px serif'; for (let i = 0; i < 6; i++) c.fillRect(30, 140 + i * 26, w - 60 - (i * 23) % 60, 6);
    c.font = '700 22px serif'; c.fillText('BY ORDER OF THE MINT', w / 2, 315); }) }));
}
// modern macro: navy velvet floor
export function velvet(scene, color = 0x14223a) {
  const v = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshPhysicalMaterial({ color, roughness: 1, sheen: 1, sheenColor: new THREE.Color(0x3a5a8a), sheenRoughness: 0.5 })); v.rotation.x = -Math.PI / 2; v.receiveShadow = true; scene.add(v);
  const key = new THREE.SpotLight(0xffffff, 8, 4, 0.5, 0.5); key.position.set(0.4, 1.2, 0.8); key.castShadow = true; scene.add(key, key.target);
  const rim = new THREE.PointLight(0x8ac8ff, 2, 3, 1.2); rim.position.set(-0.5, 0.4, -0.6); scene.add(rim);
  return { key };
}
export { glow, textPlate, canvasTex };
