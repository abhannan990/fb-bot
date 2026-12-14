// Props for the ball-turret military reel: coded B-17-style bomber, ball turret, fighters, clouds, runway, flight gear.
// Units are metres. Bomber: nose +z, up +y. Everything is built from code (ours to use).
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const shadowAll = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
export const ALU = () => new THREE.MeshPhysicalMaterial({ color: 0xc9d0d8, metalness: 0.9, roughness: 0.32, clearcoat: 0.4 });
export const OLIVE = 0x5d6237;
export const GLASS = () => new THREE.MeshPhysicalMaterial({ color: 0xbfe6ff, metalness: 0, roughness: 0.05, transmission: 0, transparent: true, opacity: 0.1, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide });

// lathe along +z: profile = [[z, r], ...] from tail to nose
export function latheZ(profile, mat, seg = 48) {
  const pts = profile.map(([z, r]) => new THREE.Vector2(Math.max(r, 0.0001), z));
  const g = new THREE.LatheGeometry(pts, seg); g.rotateX(Math.PI / 2);
  return new THREE.Mesh(g, mat);
}
// flat outline (x, z pairs) extruded to a thin rounded slab in the x-z plane
export function slab(outline, thick, mat, bevel = 0.06) {
  const s = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, z)));
  const g = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 8 });
  g.translate(0, 0, -thick / 2); g.rotateX(Math.PI / 2);
  return new THREE.Mesh(g, mat);
}
function star(r = 0.6) {
  const g = new THREE.Group();
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 40), std(0x1d2f6b, { roughness: 0.5 }));
  g.add(disc);
  const sh = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.38 : r * 0.95; const p = [Math.cos(a) * rr, Math.sin(a) * rr]; i ? sh.lineTo(...p) : sh.moveTo(...p); }
  const s = new THREE.Mesh(new THREE.ShapeGeometry(sh), std(0xf4f4f0, { roughness: 0.5 })); s.position.z = 0.005; g.add(s);
  for (const x of [-1, 1]) { const bar = new THREE.Mesh(new THREE.PlaneGeometry(r * 1.0, r * 0.5), std(0xf4f4f0)); bar.position.set(x * r * 1.35, 0, -0.002); g.add(bar); }
  return g;
}
export function propeller(r = 1.7, blades = 3, col = 0x1a1a1a) {
  const g = new THREE.Group();
  const hub = new THREE.Mesh(new THREE.SphereGeometry(0.22, 20, 14), std(0x2a2a2a, { metalness: 0.6, roughness: 0.4 })); hub.scale.set(1, 1, 1.4); g.add(hub);
  const bl = new THREE.Group(); g.add(bl);
  for (let i = 0; i < blades; i++) {
    const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.09, r - 0.2, 4, 10), std(col, { roughness: 0.5 }));
    b.position.y = r / 2; b.scale.set(1.6, 1, 0.35);
    const p = new THREE.Group(); p.rotation.z = i * Math.PI * 2 / blades; p.add(b); bl.add(p);
    const tip = new THREE.Mesh(new THREE.CapsuleGeometry(0.091, 0.18, 4, 10), std(0xf2c200)); tip.position.y = r - 0.1; tip.scale.set(1.62, 1, 0.37); p.add(tip);
  }
  // motion disc so spinning reads on camera
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({ color: 0x222222, transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide }));
  g.add(disc);
  g.spin = (t, rps = 22) => { bl.rotation.z = t * rps * Math.PI * 2 * 0.13; disc.material.opacity = 0.12; };
  return g;
}

// ---------- ball turret: steel ball, round window in front (+z), two guns, hatch on the back ----------
export function ballTurret(R = 0.61) {
  const yaw = new THREE.Group();                // turns around y (under the plane)
  const steel = new THREE.MeshPhysicalMaterial({ color: 0x8a939c, metalness: 0.85, roughness: 0.35, clearcoat: 0.5 });
  const mount = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.3, 32), steel); mount.position.y = R + 0.08; yaw.add(mount);
  const yokeL = new THREE.Mesh(new THREE.BoxGeometry(0.06, R * 0.9, 0.18), steel); yokeL.position.set(R + 0.03, R * 0.45, 0); yaw.add(yokeL);
  const yokeR = yokeL.clone(); yokeR.position.x = -R - 0.03; yaw.add(yokeR);
  const pitch = new THREE.Group(); yaw.add(pitch); // turns around x
  const W = 0.62;                                  // window half-angle
  const shellG = new THREE.SphereGeometry(R, 64, 48, 0, Math.PI * 2, W, Math.PI - W); shellG.rotateX(Math.PI / 2);
  const shell = new THREE.Mesh(shellG, steel); pitch.add(shell);
  shell.material.side = THREE.DoubleSide;
  const glassG = new THREE.SphereGeometry(R, 48, 16, 0, Math.PI * 2, 0, W); glassG.rotateX(Math.PI / 2);
  const glass = new THREE.Mesh(glassG, GLASS()); glass.renderOrder = 5; pitch.add(glass);
  // window frame: ring + cross bars
  const ring = new THREE.Mesh(new THREE.TorusGeometry(R * Math.sin(W), 0.025, 10, 64), steel); ring.position.z = R * Math.cos(W); pitch.add(ring);
  // guns (twin .50 cal style): from the sides of the window, pointing +z
  const guns = [];
  for (const x of [-1, 1]) {
    const gun = new THREE.Group(); gun.position.set(x * 0.2, -0.08, R * 0.75); pitch.add(gun);
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.11, 0.5), std(0x2b2d2f, { metalness: 0.7, roughness: 0.4 })); body.position.z = 0.0; gun.add(body);
    const jack = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.55, 16), std(0x3a3d40, { metalness: 0.7, roughness: 0.4 })); jack.rotation.x = Math.PI / 2; jack.position.z = 0.45; gun.add(jack);
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.75, 12), std(0x1a1b1c, { metalness: 0.8, roughness: 0.3 })); bar.rotation.x = Math.PI / 2; bar.position.z = 0.95; gun.add(bar);
    const muz = new THREE.Group(); muz.position.z = 1.33; gun.add(muz); gun.muzzle = muz;
    guns.push(gun);
  }
  // hatch on the back (-z): a round door that swings open
  const hatchHinge = new THREE.Group(); hatchHinge.position.set(0, R * 0.5, -R * 0.86); pitch.add(hatchHinge);
  const hatchG = new THREE.SphereGeometry(R + 0.01, 32, 12, 0, Math.PI * 2, 0, 0.5); hatchG.rotateX(-Math.PI / 2); hatchG.translate(0, -R * 0.5, R * 0.86);
  const hatch = new THREE.Mesh(hatchG, new THREE.MeshPhysicalMaterial({ color: 0x6f7880, metalness: 0.85, roughness: 0.4, side: THREE.DoubleSide })); hatchHinge.add(hatch);
  const seat = new THREE.Group(); pitch.add(seat);          // gunner goes in here
  const lamp = new THREE.PointLight(0xfff0dd, 1.2, 2.0, 1.5); lamp.position.set(0, -0.1, 0.5); pitch.add(lamp);
  shadowAll(yaw); glass.castShadow = false;
  return { root: yaw, yaw, pitch, guns, glass, shell, hatchHinge, seat, R };
}

// ---------- the bomber ----------
export function bomber({ turret = true, engines = [-9, -4.5, 4.5, 9], paint = null } = {}) {
  const g = new THREE.Group();
  const alu = paint ? std(paint, { roughness: 0.75, metalness: 0.05 }) : ALU(), dark = std(0x23272c, { metalness: 0.4, roughness: 0.3 }), olive = std(OLIVE, { roughness: 0.7 });
  // fuselage (tail z=-11 .. nose z=+11)
  const fus = latheZ([[-11.3, 0.05], [-11, 0.35], [-8, 0.75], [-4, 1.15], [0, 1.28], [4, 1.25], [7.5, 1.1], [9.6, 0.95], [10.8, 0.75], [11.25, 0.4], [11.4, 0.05]], alu, 56);
  fus.scale.set(1, 1.08, 1); g.add(fus);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.76, 32, 20, 0, Math.PI * 2, 0, Math.PI / 2), GLASS()); nose.rotation.x = Math.PI / 2; nose.position.z = 10.85; nose.scale.set(1, 1, 0.9); g.add(nose);
  // anti-glare olive panel + cockpit glass
  const panel = new THREE.Mesh(new THREE.CylinderGeometry(1.06, 1.12, 3.0, 32, 1, true, -0.7, 1.4), olive); panel.rotation.x = Math.PI / 2; panel.position.set(0, 0.02, 8.6); g.add(panel);
  const ck = new THREE.Mesh(new THREE.SphereGeometry(0.8, 32, 16, 0, Math.PI * 2, 0, 1.2), std(0x1b2a36, { metalness: 0.2, roughness: 0.1 })); ck.scale.set(1.15, 0.55, 2.0); ck.position.set(0, 1.0, 7.2); g.add(ck);
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.62, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), GLASS()); top.position.set(0, 1.28, 5.6); g.add(top);
  { const tg2 = top.material; tg2.opacity = 0.25; const fr = std(0x3a3f45, { metalness: 0.7, roughness: 0.4 });
    const base = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.05, 10, 40), fr); base.rotation.x = Math.PI / 2; base.position.set(0, 1.28, 5.6); g.add(base);
    for (const a of [0, Math.PI / 2]) { const arc = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.022, 8, 32, Math.PI), fr); arc.position.set(0, 1.28, 5.6); arc.rotation.y = a; g.add(arc); } }
  g.waist = []; for (const z of [-3.2, -4.6]) for (const x of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.6), dark); w.position.set(x * 1.19, 0.25, z); w.rotation.y = x * Math.PI / 2; g.add(w); g.waist.push(w); }
  // wings (root chord z 3.6..-2.2, tip at x=15.8)
  for (const s of [1, -1]) {
    const w = slab([[0, 3.6], [s * 15.8, 1.0], [s * 15.8, -0.9], [0, -2.2]], 0.32, alu, 0.1); w.position.set(0, -0.35, 0); g.add(w);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), alu); tip.scale.set(0.12, 0.18, 0.95); tip.position.set(s * 15.85, -0.35, 0.05); g.add(tip);
    const st = star(0.95); st.rotation.x = s < 0 ? -Math.PI / 2 : Math.PI / 2; st.position.set(s * 11, s < 0 ? -0.06 : -0.64, 0.05); g.add(st);
  }
  // engines
  g.props = [];
  for (const x of engines) {
    const n = latheZ([[-2.2, 0.15], [-1, 0.55], [1.5, 0.75], [3.6, 0.72], [4.0, 0.6]], alu, 32); n.position.set(x, -0.25, 0); g.add(n);
    const cowl = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.1, 10, 32), dark); cowl.position.set(x, -0.25, 3.95); g.add(cowl);
    const p = propeller(1.75); p.position.set(x, -0.25, 4.25); g.add(p); g.props.push(p);
  }
  // tail fin + stabilizers
  const fin = slab([[0, -4.5], [0, -11.2], [0, -11.4], [0, -9]], 0.01, alu); // placeholder (thin)
  fin.visible = false;
  const finS = new THREE.Shape([[-4.5, 0.6], [-9.2, 4.6], [-10.6, 4.9], [-11.3, 4.4], [-11.3, 0.3]].map(([z, y]) => new THREE.Vector2(z, y)));
  const finG = new THREE.ExtrudeGeometry(finS, { depth: 0.18, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.06, bevelSegments: 3 });
  finG.translate(0, 0, -0.09); finG.rotateY(-Math.PI / 2);
  const finM = new THREE.Mesh(finG, alu); g.add(finM);
  const tri = new THREE.Mesh(new THREE.CircleGeometry(0.75, 3), std(0xf4f4f0)); tri.position.set(0.15, 3.0, -9.6); tri.rotation.set(0, Math.PI / 2, Math.PI / 2); g.add(tri);
  const tri2 = tri.clone(); tri2.position.x = -0.15; tri2.rotation.y = -Math.PI / 2; g.add(tri2);
  for (const s of [1, -1]) { const h = slab([[0, -8.3], [s * 6, -9.6], [s * 6, -10.8], [0, -11.2]], 0.2, alu, 0.06); h.position.y = 0.35; g.add(h); }
  const tg = new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 12), GLASS()); tg.scale.set(0.9, 1, 1.4); tg.position.set(0, 0.25, -11.15); g.add(tg);
  const sideStar = star(0.7); sideStar.position.set(1.2, 0.15, -6.5); sideStar.rotation.y = Math.PI / 2; g.add(sideStar);
  const sideStar2 = star(0.7); sideStar2.position.set(-1.2, 0.15, -6.5); sideStar2.rotation.y = -Math.PI / 2; g.add(sideStar2);
  // landing gear (under inner engines): set g.gear(k) 0 up .. 1 down
  const gear = [];
  for (const x of [-4.5, 4.5]) {
    const leg = new THREE.Group(); leg.position.set(x, -0.6, 1.0); g.add(leg);
    const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 1.7, 12), dark); strut.position.y = -0.85; leg.add(strut);
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.2, 14, 28), std(0x151515, { roughness: 0.9 })); wheel.rotation.y = Math.PI / 2; wheel.position.y = -1.7; leg.add(wheel);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.3, 20), dark); hub.rotation.z = Math.PI / 2; hub.position.y = -1.7; leg.add(hub);
    gear.push(leg);
  }
  g.gear = k => gear.forEach(l => { l.rotation.x = (1 - k) * -1.45; l.visible = k > 0.02; });
  g.gear(0);
  // ball turret under the belly, behind the wings
  if (turret) { const T = ballTurret(); T.root.position.set(0, -1.32 - 0.61 * 0.92 - 0.1, -2.9); g.add(T.root); g.turret = T; }
  g.spin = t => g.props.forEach((p, i) => p.spin(t + i * 0.37));
  shadowAll(g); nose.castShadow = top.castShadow = tg.castShadow = false;
  return g;
}

// ---------- enemy fighter (plain, no insignia) ----------
export function fighter(seed = 1) {
  const g = new THREE.Group();
  const body = std(0x6c7682, { metalness: 0.35, roughness: 0.45 }), belly = std(0xb9c7d2, { metalness: 0.3, roughness: 0.5 }), yel = std(0xf2c200, { roughness: 0.45 });
  const f = latheZ([[-4.6, 0.06], [-4.2, 0.28], [-1, 0.55], [1.5, 0.62], [3.0, 0.55], [3.5, 0.3]], body, 32); g.add(f);
  const nose = latheZ([[3.0, 0.56], [3.5, 0.52], [3.9, 0.3], [4.05, 0.05]], yel, 32); g.add(nose);
  const can = new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(0x223344, { metalness: 0.2, roughness: 0.08 })); can.scale.set(0.8, 0.9, 1.9); can.position.set(0, 0.45, 0.3); g.add(can);
  for (const s of [1, -1]) { const w = slab([[0, 1.4], [s * 5.2, 0.6], [s * 5.2, -0.2], [0, -0.5]], 0.14, body, 0.05); w.position.y = -0.25; g.add(w);
    const h = slab([[0, -3.4], [s * 1.9, -3.9], [s * 1.9, -4.3], [0, -4.5]], 0.08, body, 0.03); h.position.y = 0.1; g.add(h); }
  const finS = new THREE.Shape([[-3.2, 0.3], [-4.0, 1.4], [-4.6, 1.4], [-4.6, 0.2]].map(([z, y]) => new THREE.Vector2(z, y)));
  const fg = new THREE.ExtrudeGeometry(finS, { depth: 0.08, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2 }); fg.rotateY(-Math.PI / 2);
  g.add(new THREE.Mesh(fg, body));
  const bel = latheZ([[-3, 0.2], [0, 0.45], [2.5, 0.4]], belly, 24); bel.scale.set(0.9, 0.6, 1); bel.position.y = -0.18; g.add(bel);
  const p = propeller(1.35, 3, 0x111111); p.position.z = 4.05; g.add(p); g.prop = p;
  const muz = new THREE.Group(); muz.position.set(0, 0.1, 4.2); g.add(muz); g.muzzle = muz;
  shadowAll(g); g.scale.setScalar(1.0);
  return g;
}

// ---------- clouds ----------
const CLOUD_MAT = () => new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, emissive: 0xc8d8ea, emissiveIntensity: 0.35, flatShading: false });
export function cloud(seed = 1, size = 10) {
  const r = rng(seed), g = new THREE.Group(), m = CLOUD_MAT();
  const n = 7 + Math.floor(r() * 5);
  for (let i = 0; i < n; i++) {
    const s = size * (0.25 + r() * 0.3);
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 3), m);
    b.position.set((r() - 0.5) * size * 1.6, (r() - 0.3) * size * 0.35, (r() - 0.5) * size * 0.9);
    b.scale.y = 0.65; g.add(b);
  }
  return g;
}
// soft cloud carpet far below: big plane with a blotchy texture
export function cloudCarpet(size = 6000, y = -400, seed = 3) {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d');
  x.fillStyle = '#9fbfd8'; x.fillRect(0, 0, 1024, 1024);
  const r = rng(seed);
  for (let i = 0; i < 900; i++) {
    const px = r() * 1024, py = r() * 1024, rad = 10 + r() * 60, a = 0.25 + r() * 0.5;
    const gr = x.createRadialGradient(px, py, 0, px, py, rad); gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = gr; x.fillRect(px - rad, py - rad, rad * 2, rad * 2);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, fog: true }));
  m.rotation.x = -Math.PI / 2; m.position.y = y; return m;
}

// ---------- airfield ----------
export function runway() {
  const g = new THREE.Group();
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), std(0x6fae4a, { roughness: 1 })); grass.rotation.x = -Math.PI / 2; grass.receiveShadow = true; g.add(grass);
  const c = document.createElement('canvas'); c.width = 128; c.height = 1024; const x = c.getContext('2d');
  x.fillStyle = '#6b6e72'; x.fillRect(0, 0, 128, 1024);
  const r = rng(5); for (let i = 0; i < 3000; i++) { x.fillStyle = `rgba(${r() < 0.5 ? 0 : 255},${r() < 0.5 ? 0 : 255},${r() < 0.5 ? 0 : 255},0.05)`; x.fillRect(r() * 128, r() * 1024, 2, 2); }
  x.fillStyle = '#f2f2f2'; for (let y = 0; y < 1024; y += 128) x.fillRect(61, y, 6, 64);
  x.fillRect(4, 0, 4, 1024); x.fillRect(120, 0, 4, 1024);
  const t = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 12); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const rw = new THREE.Mesh(new THREE.PlaneGeometry(45, 1200), new THREE.MeshStandardMaterial({ map: t, roughness: 0.85, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); rw.rotation.x = -Math.PI / 2; rw.position.y = 0.02; rw.receiveShadow = true; g.add(rw);
  return g;
}

// ---------- flight gear ----------
// leather flying helmet + goggles, attached to person.head.head
export function flightHelmet(p, col = 0x5a3a22) {
  const h = p.head.head;
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.15, 40, 24, 0, Math.PI * 2, 0, 1.55), std(col, { roughness: 0.55 }));
  cap.visible = false;
  for (const s of [1, -1]) { const flap = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), std(col, { roughness: 0.55 })); flap.visible = false; }
  const strap = new THREE.Mesh(new THREE.TorusGeometry(0.127, 0.008, 6, 40), std(0x2a2a2a)); strap.position.set(0, 0.1, 0); strap.rotation.x = Math.PI / 2 - 0.45; 
  const gog = new THREE.Group(); gog.position.set(0, 0.165, 0.085); gog.rotation.x = -0.9; h.add(gog);
  for (const s of [1, -1]) {
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.009, 8, 24), std(0x9a7a40, { metalness: 0.8, roughness: 0.3 })); rim.position.x = s * 0.04; gog.add(rim);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.03, 24), new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, metalness: 0.5, roughness: 0.05, clearcoat: 1 })); lens.position.set(s * 0.04, 0, 0.004); gog.add(lens);
  }
  shadowAll(cap);
  return { cap, gog };
}
// sheepskin collar on the jacket
export function collar(p, col = 0xe9dcc3) {
  const c = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.032, 12, 32), std(col, { roughness: 1 })); c.rotation.x = Math.PI / 2 - 0.2; c.position.set(0, 0.35, 0.0); c.scale.set(1.1, 0.95, 1);
  p.j.chest.add(c); return c;
}
export function parachutePack() {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.3, 0.16, 4, 4, 4), std(0x6a6b44, { roughness: 0.9 }));
  // round the box
  const pos = b.geometry.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); const n = v.clone().multiply(new THREE.Vector3(1 / 0.21, 1 / 0.15, 1 / 0.08)); const l = Math.max(Math.abs(n.x), Math.abs(n.y), Math.abs(n.z)); v.multiplyScalar(0.82 + 0.18 * Math.min(1, n.length() / l / 1.25)); pos.setXYZ(i, v.x, v.y, v.z); }
  b.geometry.computeVertexNormals(); g.add(b);
  for (const x of [-0.12, 0.12]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.32, 0.17), std(0xd9cfae)); s.position.x = x; g.add(s); }
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.008, 8, 20), std(0xd8d8d8, { metalness: 1, roughness: 0.2 })); ring.position.set(0.0, 0.0, 0.09); g.add(ring);
  return shadowAll(g);
}
export function redX(size = 0.6) {
  const g = new THREE.Group(), m = new THREE.MeshBasicMaterial({ color: 0xff1a1a, toneMapped: false });
  for (const a of [0.785, -0.785]) { const b = new THREE.Mesh(new THREE.BoxGeometry(size, size * 0.16, 0.02), m); b.rotation.z = a; g.add(b); }
  return g;
}
// frost texture for the glass: white crystals from the edges
export function frostTexture(seed = 4) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  const r = rng(seed);
  x.clearRect(0, 0, 512, 512); x.strokeStyle = 'rgba(255,255,255,0.8)';
  for (let i = 0; i < 260; i++) {
    let px = r() * 512, py = r() * 512; x.lineWidth = 0.6 + r() * 1.6;
    for (let k = 0; k < 6; k++) { const a = r() * Math.PI * 2, l = 6 + r() * 26; x.beginPath(); x.moveTo(px, py); px += Math.cos(a) * l; py += Math.sin(a) * l; x.lineTo(px, py); x.stroke(); }
  }
  const gr = x.createRadialGradient(256, 256, 60, 256, 256, 300); gr.addColorStop(0, 'rgba(230,245,255,0.0)'); gr.addColorStop(1, 'rgba(230,245,255,0.75)');
  x.fillStyle = gr; x.fillRect(0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// soft puffs (breath, smoke) - returns {group, update(t)}
export function puffs(n, { color = 0xffffff, size = 0.05, life = 1.0, dir = new THREE.Vector3(0, 0.3, 1), spread = 0.3, speed = 0.3, seed = 3, opacity = 0.5 } = {}) {
  const r = rng(seed), g = new THREE.Group(), tex = glowTexture();
  const items = [];
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color, transparent: true, depthWrite: false, opacity: 0 }));
    g.add(s); items.push([s, r() * life, new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(spread).add(dir).multiplyScalar(speed * (0.6 + r() * 0.8))]);
  }
  g.update = (t, on = 1) => items.forEach(([s, ph, v]) => {
    const u = ((t + ph) % life) / life;
    s.position.copy(v).multiplyScalar(u * life); s.scale.setScalar(size * (0.4 + u * 1.6));
    s.material.opacity = on * opacity * Math.sin(u * Math.PI);
  });
  return g;
}
