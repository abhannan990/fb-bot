// WWI monoplane built from code, after planeprops.js (ours to use). Nose +z, up +y, metres.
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
function ironCross(s) { const g = new THREE.Group(); const sh = new THREE.Shape(); const a = 0.5 * s, b = 0.11 * s, c = 0.19 * s;
  // cross pattée outline (historical WWI marking)
  const P = [[b, b], [c, a], [-c, a], [-b, b], [-a, c], [-a, -c], [-b, -b], [-c, -a], [c, -a], [b, -b], [a, -c], [a, c]]; P.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y));
  const w = new THREE.Mesh(new THREE.PlaneGeometry(s * 1.15, s * 1.15), std(0xf2efe6)); g.add(w);
  const k = new THREE.Mesh(new THREE.ShapeGeometry(sh), std(0x111111)); k.position.z = 0.002; g.add(k); return g; }

// Morane-Saulnier type G look (1915): one shoulder wing held by wires from a mast, one gun, plain linen
export function mono({ wedges = true, guns = true, enemy = false } = {}) {
  const g = new THREE.Group(), r = rng(enemy ? 5 : 2);
  const skin = enemy ? linen('#5e6a3a', 'rgba(0,0,0,0.12)', [4, 1], 18) : linen('#d9c9a0', 'rgba(0,0,0,0.12)', [4, 1], 18);
  const under = linen(enemy ? '#9fb2c0' : '#e4d8b6', 'rgba(0,0,0,0.08)', [4, 1], 18);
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
  for (const s of guns ? [0] : []) { const gun = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 1.05, 14), std(0x1c1c1c, { metalness: 0.7, roughness: 0.4 })); gun.rotation.x = Math.PI / 2; gun.position.set(s, 0.16, 0.95); g.add(gun);
    const ja = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.25, 10), std(0x111111, { metalness: 0.8 })); ja.rotation.x = Math.PI / 2; ja.position.set(s, 0.16, 1.55); g.add(ja); }
  const muz = new THREE.Object3D(); muz.position.set(0, 0.16, 1.7); g.add(muz); g.muzzle = muz;
  // small windscreen
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.16), new THREE.MeshPhysicalMaterial({ color: 0xdfeff5, roughness: 0.05, transparent: true, opacity: 0.25, side: THREE.DoubleSide, depthWrite: false })); ws.position.set(0, 0.22, 0.42); ws.rotation.x = -0.4; ws.visible = false; g.add(ws);
  // wings: upper (on cabane struts) + lower, linen tops, roundels / crosses
  const wingTop = linen('#dccda6', 'rgba(0,0,0,0.14)', [1, 1], 22, false), wingUnder = under;
  const mkWing = (span, chord, y, z) => { const grp = new THREE.Group(); const w = new THREE.Mesh(new THREE.BoxGeometry(span, 0.09, chord, 1, 1, 1), [wingUnder, wingUnder, wingTop, wingUnder, wingUnder, wingUnder]); grp.add(w);
    const le = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, span, 12), wingTop); le.rotation.z = Math.PI / 2; le.position.z = chord / 2; grp.add(le); grp.position.set(0, y, z); g.add(grp); return grp; };
  for (const s of [-1, 1]) { const wg = mkWing(4.25, 1.75, -0.10, 0.55); wg.position.x = s * 2.55; wg.rotation.z = s * 0.035; const tip = new THREE.Mesh(new THREE.CylinderGeometry(0.875, 0.875, 0.09, 40, 1, false, 0, Math.PI), wingTop); tip.scale.set(0.55, 1, 1); tip.rotation.y = s > 0 ? 0 : Math.PI; tip.position.set(s * 2.125, 0, 0); wg.add(tip); const mark = enemy ? ironCross(1.25) : roundel(0.55, [0xb8201a, 0xf2efe6, 0x1d3a7a]); mark.rotation.x = -Math.PI / 2; mark.position.set(s * 1.0, 0.055, 0); wg.add(mark); const m2 = enemy ? ironCross(1.25) : roundel(0.55, [0xb8201a, 0xf2efe6, 0x1d3a7a]); m2.rotation.x = Math.PI / 2; m2.position.set(s * 1.0, -0.055, 0); wg.add(m2); }
  const wm = std(0x3a3a3a, { metalness: 0.5 }), rod = (a, b, r = 0.005, mt = wm) => { const A = V(...a), Bq = V(...b), q = new THREE.Mesh(new THREE.CylinderGeometry(r, r, A.distanceTo(Bq), 8), mt); q.position.copy(A).add(Bq).multiplyScalar(0.5); q.quaternion.setFromUnitVectors(V(0, 1, 0), Bq.sub(A).normalize()); g.add(q); };
  for (const s of [-1, 1]) { rod([s * 0.28, 0.02, 0.62], [0, 0.95, 0.72], 0.022, strutM); for (const x of [1.7, 3.3, 4.4]) for (const z of [1.2, 0.0]) { rod([0, 0.95, 0.72], [s * x, -0.04 + x * 0.035, z]); rod([0, -1.25, 0.9], [s * x, -0.16 + x * 0.035, z]); } rod([s * 0.35, -0.75, 1.35], [s * 0.62, -1.5, 1.1], 0.03, strutM); rod([s * 0.35, -0.75, 0.55], [s * 0.62, -1.5, 1.1], 0.03, strutM); const wh = new THREE.Mesh(new THREE.TorusGeometry(0.29, 0.045, 12, 36), dark); wh.rotation.y = Math.PI / 2; wh.position.set(s * 0.74, -1.5, 1.1); g.add(wh); const disc2 = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.05, 32), under); disc2.rotation.z = Math.PI / 2; disc2.position.copy(wh.position); g.add(disc2); } rod([-0.74, -1.5, 1.1], [0.74, -1.5, 1.1], 0.03, wm);
  // tail
  const fin = slab([[0, -3.6], [0.0, -4.3], [0.55, -4.3], [0.5, -3.8]].map(([y, z]) => [z, y]), 0.04, enemy ? std(0x1a1a1a) : std(0xe8e4da), 0.02); fin.rotation.set(0, 0, Math.PI / 2); fin.position.set(0, -0.2, 0); fin.visible = false; g.add(fin);
  if (!enemy) { [0xb8201a, 0xf2efe6, 0x1d3a7a].forEach((c, i) => { const st = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.65), std(c, { side: THREE.DoubleSide })); st.position.set(0, 0.05, -4.05 - i * 0.16 + 0.16); st.rotation.y = Math.PI / 2; g.add(st); }); }
  else { const c = ironCross(0.5); c.rotation.y = Math.PI / 2; c.position.set(0.03, 0.05, -3.95); g.add(c); const c2 = c.clone(); c2.rotation.y = -Math.PI / 2; c2.position.x = -0.03; g.add(c2); }
  const tp = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.05, 0.7), [wingUnder, wingUnder, wingTop, wingUnder, wingUnder, wingUnder]); tp.position.set(0, -0.2, -3.9); g.add(tp);
    const wedge = []; const ws2 = new THREE.MeshStandardMaterial({ color: 0xc8ced4, metalness: 0.75, roughness: 0.28 }); for (const s of [1, -1]) { const sh = new THREE.Shape(); sh.moveTo(-0.13, 0); sh.lineTo(0, -0.15); sh.lineTo(0.13, 0); const q = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.20, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006 }), ws2); q.rotation.x = -Math.PI / 2; const h = new THREE.Group(); h.add(q); q.position.set(0, -0.10, 0); q.rotation.set(-Math.PI / 2, 0, 0); q.scale.set(1, 1, 1); h.position.set(0, s * 0.54, 0); h.visible = wedges; pb.add(h); wedge.push(h); q.rotation.set(Math.PI / 2, 0, 0); q.position.set(0, 0.10, -0.03); } g.wedge = wedge; g.blades = pb; g.disc = disc; g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.spin = t => { pb.rotation.z = t * 37; pb.visible = false; rot.rotation.z = t * 21; disc.visible = true; disc.material.opacity = 0.25; }; g.slow = a => { pb.visible = true; disc.visible = false; pb.rotation.z = a; rot.rotation.z = a; };   // at speed a prop is a blur disc, a frozen blade looks like a stick
  return g;
}

