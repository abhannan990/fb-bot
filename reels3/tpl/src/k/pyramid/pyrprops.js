// Props for "Why Is There a Pyramid on the Dollar?" — golden desert dawn, 13-step unfinished pyramid with a glowing eye
// capstone + MDCCLXXVI on the base, Great Seal medallion (eagle / pyramid sides), dollar back with the seal, dusty archive,
// sepia 1930s office (desk, lamp, open book, nameplate), printing press.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll, bill } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };

// pyramid emblem drawn on a 2D canvas (used on the seal and the note)
export function drawPyramid(g, cx, cy, s, ink = '#2a4a2a', light = '#d8e4cc') {
  g.save(); g.translate(cx, cy);
  for (let i = 0; i < 13; i++) { const w = s * (1 - i / 16), h = s * 0.055; g.fillStyle = i % 2 ? ink : '#3a5a3a'; g.fillRect(-w / 2, -i * h, w, h * 0.92); g.fillStyle = light; for (let k = -w / 2 + 6; k < w / 2 - 6; k += s * 0.09) g.fillRect(k + (i % 2) * s * 0.045, -i * h + 2, 2, h * 0.7); }
  const top = -13 * s * 0.055, tw = s * (1 - 13 / 16);
  g.strokeStyle = '#c89a2a'; g.lineWidth = s * 0.015; g.beginPath(); g.moveTo(-tw * 0.7, top - s * 0.06); g.lineTo(tw * 0.7, top - s * 0.06); g.lineTo(0, top - s * 0.32); g.closePath(); g.stroke();
  g.fillStyle = 'rgba(255,220,120,0.5)'; g.fill();
  g.fillStyle = ink; g.beginPath(); g.ellipse(0, top - s * 0.15, s * 0.07, s * 0.035, 0, 0, 7); g.fill(); g.fillStyle = light; g.beginPath(); g.arc(0, top - s * 0.15, s * 0.02, 0, 7); g.fill();
  g.fillStyle = ink; g.font = `700 ${s * 0.06}px serif`; g.textAlign = 'center'; g.fillText('MDCCLXXVI', 0, s * 0.11);
  g.restore();
}
// Great Seal medallion: side A eagle (simple silhouette + shield), side B pyramid
export function seal(r = 0.35) {
  const g = new THREE.Group();
  const gold = new THREE.MeshPhysicalMaterial({ color: 0xe8c060, metalness: 1, roughness: 0.4 });
  const face = (fn, rot) => { const tx = canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#e6c878'; c.fillRect(0, 0, w, h); c.strokeStyle = '#8a6420'; c.lineWidth = 14; c.beginPath(); c.arc(256, 256, 236, 0, 7); c.stroke(); c.lineWidth = 4; c.beginPath(); c.arc(256, 256, 210, 0, 7); c.stroke(); fn(c); }); tx.center.set(0.5, 0.5); tx.rotation = rot; return new THREE.MeshPhysicalMaterial({ metalness: 0.6, roughness: 0.45, map: tx }); };
  const eagle = face(c => { c.fillStyle = '#6a4a14'; c.beginPath(); c.moveTo(256, 140); c.quadraticCurveTo(120, 120, 80, 250); c.quadraticCurveTo(170, 220, 220, 280); c.lineTo(256, 380); c.lineTo(292, 280); c.quadraticCurveTo(342, 220, 432, 250); c.quadraticCurveTo(392, 120, 256, 140); c.fill();
    c.fillStyle = '#f2e6c0'; c.fillRect(226, 230, 60, 80); c.fillStyle = '#8a2a2a'; for (let i = 0; i < 6; i++) c.fillRect(230 + i * 10, 260, 5, 50); c.fillStyle = '#2a3a6a'; c.fillRect(226, 230, 60, 28);
    c.fillStyle = '#6a4a14'; c.beginPath(); c.arc(256, 130, 22, 0, 7); c.fill(); c.font = '700 26px serif'; c.textAlign = 'center'; c.fillText('E PLURIBUS UNUM', 256, 430); }, Math.PI / 2);
  const pyr = face(c => { drawPyramid(c, 256, 340, 300, '#5a3e10', '#f2e0a8'); }, Math.PI / 2);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(r, r, r * 0.08, 64), [gold, eagle, pyr]); disc.rotation.x = Math.PI / 2; g.add(disc);
  // cylinder groups: 0 side, 1 top (+y -> faces +z after rotation), 2 bottom
  shadowAll(g); g.disc = disc; return g;
}
// 13-step stone pyramid (unfinished flat top), eye capstone floating above; set(k) builds steps 0..13, light(i) highlights
export function pyramid(base = 2.0, h = 1.5) {
  const g = new THREE.Group(); const R = rng(13);
  const stoneTex = canvasTex(256, 64, (c, w, hh) => { c.fillStyle = '#d8b878'; c.fillRect(0, 0, w, hh); c.strokeStyle = 'rgba(120,80,30,0.45)'; c.lineWidth = 3; for (let x = 0; x < w; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, hh); c.stroke(); } c.beginPath(); c.moveTo(0, hh - 2); c.lineTo(w, hh - 2); c.stroke(); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(90,60,20,${R() * 0.15})`; c.fillRect(R() * w, R() * hh, 2, 2); } });
  stoneTex.wrapS = THREE.RepeatWrapping;
  const steps = [];
  for (let i = 0; i < 13; i++) { const w = base * (1 - i / 16), sh = h / 13; const t = stoneTex.clone(); t.repeat.set(Math.max(1, Math.round(w * 1.5)), 1); t.needsUpdate = true;
    const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, emissive: 0xffb040, emissiveIntensity: 0 });
    const s = box(w, sh * 0.98, w, m, 0, sh * i + sh / 2, 0); s.castShadow = s.receiveShadow = true; g.add(s); steps.push(s); }
  // MDCCLXXVI carved on the front of the bottom step
  const num = new THREE.Mesh(new THREE.PlaneGeometry(base * 0.5, h / 13 * 0.7), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, map: canvasTex(512, 64, (c, w, hh) => { c.fillStyle = '#5a3a10'; c.font = '900 54px serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('MDCCLXXVI', w / 2, hh / 2 + 3); }) }));
  num.position.set(0, h / 26, base / 2 + 0.002); g.add(num);
  // eye capstone: glowing triangle + eye
  const cap = new THREE.Group(); const top = h + h * 0.18; cap.position.set(0, top, 0); g.add(cap);
  const tri = new THREE.Mesh(new THREE.ConeGeometry(base * 0.2, h * 0.3, 4), new THREE.MeshStandardMaterial({ color: 0xffd060, emissive: 0xffa020, emissiveIntensity: 1.2, transparent: true, opacity: 0.85 })); tri.rotation.y = Math.PI / 4; cap.add(tri);
  const eye = new THREE.Mesh(new THREE.PlaneGeometry(base * 0.16, base * 0.08), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, map: canvasTex(128, 64, (c) => { c.fillStyle = '#fff6d8'; c.beginPath(); c.ellipse(64, 32, 58, 26, 0, 0, 7); c.fill(); c.fillStyle = '#3a2a10'; c.beginPath(); c.arc(64, 32, 18, 0, 7); c.fill(); c.fillStyle = '#000'; c.beginPath(); c.arc(64, 32, 8, 0, 7); c.fill(); }) }));
  eye.position.set(0, -h * 0.02, base * 0.12); cap.add(eye);
  const halo = glow(0xffc040, base * 0.9); cap.add(halo);
  g.set = k => steps.forEach((s, i) => { const v = THREE.MathUtils.clamp(k * 13 - i, 0, 1); s.scale.set(1, Math.max(0.001, v), 1); s.position.y = h / 13 * i + h / 26 * v; s.visible = v > 0.001; });
  g.light = (n, amt = 1) => steps.forEach((s, i) => { s.material.emissiveIntensity = i < n ? amt * 0.35 : 0; });
  g.steps = steps; g.cap = cap; g.halo = halo; g.top = h; return g;
}
export function desert(scene) {
  const sandTex = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#e0b878'; c.fillRect(0, 0, w, h); const R = rng(2); for (let i = 0; i < 2500; i++) { c.fillStyle = `rgba(${150 + R() * 80},${100 + R() * 60},50,${R() * 0.2})`; c.fillRect(R() * w, R() * h, 2, 2); } });
  sandTex.wrapS = sandTex.wrapT = THREE.RepeatWrapping; sandTex.repeat.set(30, 30);
  const geo = new THREE.PlaneGeometry(80, 80, 120, 120); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), d = Math.hypot(x, y); p.setZ(i, d < 6 ? 0 : (Math.sin(x * 0.25) * Math.cos(y * 0.2) + 1) * 0.6 * Math.min(1, (d - 6) / 10)); }
  geo.computeVertexNormals();
  const s = new THREE.Mesh(geo, std(0xffffff, { map: sandTex, roughness: 1 })); s.rotation.x = -Math.PI / 2; s.receiveShadow = true; scene.add(s);
  const sun = new THREE.DirectionalLight(0xffc888, 3.2); sun.position.set(-6, 4, -4); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = sc.bottom = -5; sc.right = sc.top = 5; scene.add(sun, sun.target);
  const fill = new THREE.HemisphereLight(0x9ac0ff, 0xc08040, 0.8); scene.add(fill);
  const sunDisc = glow(0xffd090, 6); sunDisc.position.set(-30, 8, -40); scene.add(sunDisc);
  return { sun };
}
// back of a $1: green with the pyramid seal on the left (generic, not a copy of the real note)
let _back = null;
export function dollarBack() {
  if (!_back) _back = canvasTex(1024, 436, (g, w, h) => { g.fillStyle = '#cfdcc0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2f5a34'; g.lineWidth = 14; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = '#e2ead6'; g.beginPath(); g.arc(250, h / 2, 150, 0, 7); g.fill(); g.strokeStyle = '#2f5a34'; g.lineWidth = 5; g.stroke(); drawPyramid(g, 250, h / 2 + 70, 210);
    g.beginPath(); g.arc(w - 250, h / 2, 150, 0, 7); g.fillStyle = '#e2ead6'; g.fill(); g.stroke(); g.fillStyle = '#2f5a34'; g.font = '900 150px serif'; g.textAlign = 'center'; g.fillText('1', w / 2, h / 2 + 50);
    g.font = '900 40px serif'; g.fillText('ONE', w / 2, h - 50); g.fillText('1', 60, 80); g.fillText('1', w - 60, 80); g.fillText('1', 60, h - 40); g.fillText('1', w - 60, h - 40); });
  const b = bill(1); b.material = b.material.clone(); b.material.map = _back; return b;
}
export function office(scene) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x6a4024, { roughness: 0.5 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0xb8a888)); wall.position.set(0, 2, -1.3); scene.add(wall);
  for (let i = -4; i <= 4; i++) { const pan = box(0.04, 1.0, 0.02, std(0x7a5a34), i * 0.5, 0.5, -1.28); scene.add(pan); }
  const desk = new THREE.Group(); desk.add(box(1.5, 0.06, 0.8, std(0x5a3418, { roughness: 0.35 }), 0, 0.76, 0), box(0.4, 0.73, 0.75, std(0x4a2a12), -0.52, 0.365, 0), box(0.4, 0.73, 0.75, std(0x4a2a12), 0.52, 0.365, 0)); shadowAll(desk); scene.add(desk);
  const chair = new THREE.Group(); chair.add(box(0.6, 0.08, 0.55, std(0x3a1a10), 0, 0.5, 0), box(0.6, 0.9, 0.1, std(0x3a1a10), 0, 0.95, -0.25)); chair.position.set(0, 0, -0.75); shadowAll(chair); scene.add(chair);
  const plate = textPlate('THE PRESIDENT', 0.34, 0.06, '#e8d8a8', '#3a2410'); plate.position.set(0.3, 0.82, 0.3); plate.rotation.x = -0.4; scene.add(plate);
  const lampL = new THREE.PointLight(0xffc880, 3, 3, 1.5); lampL.position.set(-0.45, 1.25, 0.1); scene.add(lampL);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.14, 20, 1, true), new THREE.MeshStandardMaterial({ color: 0x2a6a3a, emissive: 0x1a4a2a, side: THREE.DoubleSide })); shade.position.set(-0.45, 1.15, 0.1); scene.add(shade);
  const pole = box(0.015, 0.36, 0.015, std(0xb89030, { metalness: 0.8, roughness: 0.3 }), -0.45, 0.97, 0.1); scene.add(pole);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.4), std(0xffffff, { side: THREE.DoubleSide, map: canvasTex(150, 100, (c, w, h) => { for (let i = 0; i < 13; i++) { c.fillStyle = i % 2 ? '#fff' : '#b22234'; c.fillRect(0, i * h / 13, w, h / 13 + 1); } c.fillStyle = '#3c3b6e'; c.fillRect(0, 0, w * 0.4, h * 7 / 13); }) }));
  flag.position.set(0.95, 1.7, -1.1); flag.rotation.y = -0.3; scene.add(flag);
  const fill = new THREE.HemisphereLight(0xfff0d8, 0x3a2010, 0.6); scene.add(fill);
  return { deskY: 0.79 };
}
// open book with the pyramid drawing on the right page
export function book() {
  const g = new THREE.Group();
  const pageT = canvasTex(256, 330, (c, w, h) => { c.fillStyle = '#f2e8d0'; c.fillRect(0, 0, w, h); c.fillStyle = '#6a5a40'; for (let y = 30; y < h - 20; y += 14) c.fillRect(20, y, w - 40 - (y * 7) % 50, 4); });
  const picT = canvasTex(256, 330, (c, w, h) => { c.fillStyle = '#f2e8d0'; c.fillRect(0, 0, w, h); c.strokeStyle = '#5a3e10'; c.lineWidth = 4; c.beginPath(); c.arc(w / 2, h / 2 - 10, 110, 0, 7); c.stroke(); drawPyramid(c, w / 2, h / 2 + 40, 160, '#5a3e10', '#f2e8d0'); });
  const l = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.27), new THREE.MeshStandardMaterial({ map: pageT, roughness: 0.9 })), r = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.27), new THREE.MeshStandardMaterial({ map: picT, roughness: 0.9 }));
  l.position.set(-0.1, 0, 0); l.rotation.y = 0.12; r.position.set(0.1, 0, 0); r.rotation.y = -0.12;
  const cover = box(0.42, 0.28, 0.01, std(0x5a1a14), 0, 0, -0.01);
  g.add(cover, l, r); shadowAll(g); return g;
}
export function archive(scene) {
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), std(0x3a3430)); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; scene.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(10, 4), std(0x4a443c)); wall.position.set(0, 2, -0.8); scene.add(wall);
  const wood = std(0x5a3a20);
  for (const y of [0.4, 0.9, 1.4, 1.9]) { const sh = box(2.4, 0.03, 0.4, wood, 0, y, -0.55); sh.castShadow = sh.receiveShadow = true; scene.add(sh); }
  const R = rng(7); const cols = [0x6a2a1a, 0x2a3a5a, 0x4a3a1a, 0x2a4a2a, 0x5a4a3a];
  for (const y of [0.4, 0.9, 1.4, 1.9]) { let x = -1.15; while (x < 1.15) { const w = 0.04 + R() * 0.05, hh = 0.25 + R() * 0.15; if (!(y === 0.9 && Math.abs(x) < 0.3)) { const b = box(w, hh, 0.3, std(cols[Math.floor(R() * 5)], { roughness: 0.9 }), x + w / 2, y + 0.015 + hh / 2, -0.55); b.castShadow = true; scene.add(b); } x += w + 0.005; } }
  const beam = new THREE.SpotLight(0xd8e0ff, 6, 5, 0.25, 0.6); beam.position.set(0.8, 3, 1.5); beam.target.position.set(0, 1.0, -0.5); beam.castShadow = true; scene.add(beam, beam.target);
  const fill = new THREE.HemisphereLight(0x8090b0, 0x201810, 0.4); scene.add(fill);
}
export function dust(n = 120, spread = 1.5, seed = 3) {
  const R = rng(seed); const g = new THREE.Group();
  for (let i = 0; i < n; i++) { const s = glow(0xfff0d0, 0.012 + R() * 0.01); s.material.opacity = 0.5; s.userData = { x: (R() - 0.5) * spread, y: R() * spread, z: (R() - 0.5) * spread, o: R() * 6 }; g.add(s); }
  g.tick = t => g.children.forEach(s => { const u = s.userData; s.position.set(u.x + Math.sin(t * 0.3 + u.o) * 0.05, u.y + Math.sin(t * 0.2 + u.o * 2) * 0.05, u.z); });
  return g;
}
export function press() {
  const g = new THREE.Group(); const iron = new THREE.MeshPhysicalMaterial({ color: 0x2a2e34, metalness: 0.8, roughness: 0.45 }); const brass = new THREE.MeshPhysicalMaterial({ color: 0xb89030, metalness: 1, roughness: 0.35 });
  g.add(box(0.9, 0.08, 0.6, iron, 0, 0.9, 0), box(0.08, 0.9, 0.08, iron, -0.41, 0.45, -0.26), box(0.08, 0.9, 0.08, iron, 0.41, 0.45, -0.26), box(0.08, 0.9, 0.08, iron, -0.41, 0.45, 0.26), box(0.08, 0.9, 0.08, iron, 0.41, 0.45, 0.26), box(0.9, 0.06, 0.6, iron, 0, 0.6, 0));
  const plate = box(0.7, 0.06, 0.45, brass, 0, 1.3, 0); g.add(plate); const top = box(1.0, 0.1, 0.65, iron, 0, 1.6, 0); g.add(top); const rod = box(0.06, 0.3, 0.06, brass, 0, 1.45, 0); g.add(rod);
  shadowAll(g); g.stamp = k => { plate.position.y = 1.3 - k * 0.32; rod.scale.y = 1 + k * 1.1; rod.position.y = 1.45 - k * 0.16; }; g.bedY = 0.93; return g;
}
export { glow, textPlate, canvasTex };
