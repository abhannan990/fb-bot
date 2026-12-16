// Props for "Can You Spot a Fake $100 Bill?" — night corner shop: hero note with working security features
// (woven ribbon whose bells flip to 100s, colour-shift bell in the inkwell, backlit watermark, UV thread),
// a flat fake, counter, neon sign, UV lamp, phone, police glow, wallet, cap.
// The note art is our own stylised design (generic portrait), not a reproduction of real currency.
import * as THREE from 'three';
import { rng } from './textures.js';
import { glow, shadowAll } from './cashprops.js';
import { canvasTex, textPlate } from './shredprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); return b; };
const cyl = (rt, rb, h, m, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);

export const NW = 0.156, NH = 0.066;
// feature positions in note UV (0..1, y up)
const F = { thread: 0.25, portrait: [0.41, 0.5], ribbon: 0.565, ink: [0.665, 0.32], wm: [0.835, 0.52] };
export const FEAT = F;
const toXY = (u, v) => [(u - 0.5) * NW, (v - 0.5) * NH];

function drawBust(g, cx, cy, s, ink) {   // generic engraved bust (not a real portrait)
  g.strokeStyle = ink; g.fillStyle = ink;
  for (let i = 0; i < 26; i++) { g.globalAlpha = 0.18 + (i % 3) * 0.06; g.lineWidth = 2; g.beginPath(); g.ellipse(cx, cy, s * (1 - i * 0.02), s * 1.18 * (1 - i * 0.02), 0, 0, 7); g.stroke(); }
  g.globalAlpha = 0.85;
  g.beginPath(); g.ellipse(cx, cy - s * 0.2, s * 0.36, s * 0.44, 0, 0, 7); g.fill();                       // head
  g.beginPath(); g.ellipse(cx, cy + s * 0.85, s * 0.85, s * 0.55, 0, Math.PI, 0); g.fill();                // shoulders
  g.beginPath(); g.ellipse(cx, cy - s * 0.05, s * 0.5, s * 0.5, 0, Math.PI * 0.95, Math.PI * 0.05, true); g.lineWidth = s * 0.16; g.globalAlpha = 0.5; g.stroke(); // long hair
  g.globalAlpha = 1;
}
function noteTex(fake) {
  return canvasTex(1024, 436, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    if (fake) { gr.addColorStop(0, '#cfe0c2'); gr.addColorStop(1, '#c4d8b4'); } else { gr.addColorStop(0, '#e6ecd8'); gr.addColorStop(0.5, '#d8e2c8'); gr.addColorStop(1, '#e2e8d2'); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (!fake) { g.strokeStyle = 'rgba(200,140,60,0.18)'; g.lineWidth = 1; for (let i = 0; i < 70; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.015 + i * 0.5) * h * 0.46 * Math.cos(i * 0.13)); g.stroke(); } }
    g.strokeStyle = fake ? '#3a6a4a' : '#2d5a3f'; g.lineWidth = 14; g.strokeRect(18, 18, w - 36, h - 36);
    g.strokeStyle = 'rgba(45,90,63,0.55)'; g.lineWidth = 3; g.strokeRect(40, 40, w - 80, h - 80);
    drawBust(g, F.portrait[0] * w, (1 - F.portrait[1]) * h, 120, fake ? '#3d6a4c' : '#24452f');
    // watermark space: blank pale oval
    g.fillStyle = fake ? 'rgba(235,240,225,0.8)' : 'rgba(245,247,238,0.95)'; g.beginPath(); g.ellipse(F.wm[0] * w, (1 - F.wm[1]) * h, 74, 110, 0, 0, 7); g.fill();
    // inkwell (copper pot shape)
    const ix = F.ink[0] * w, iy = (1 - F.ink[1]) * h;
    g.fillStyle = '#b8642e'; g.beginPath(); g.roundRect(ix - 46, iy - 40, 92, 80, 18); g.fill();
    g.fillStyle = '#8a4520'; g.fillRect(ix - 30, iy - 52, 60, 14);
    g.fillStyle = '#1f4a32'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '900 86px Lab, sans-serif'; g.fillText('100', 120, 96); g.fillText('100', w - 120, 96);
    g.fillStyle = fake ? '#8a5a2a' : '#a8662e'; g.fillText('100', w - 130, h - 82);   // colour-shift corner
    g.fillStyle = '#1f4a32'; g.font = '800 26px Lab, sans-serif'; g.fillText('ONE HUNDRED', F.portrait[0] * w, h - 62);
    g.fillStyle = 'rgba(40,110,70,0.9)'; g.beginPath(); g.arc(140, h / 2 + 40, 34, 0, 7); g.fill();
    // fake: ribbon just printed on (flat blue stripe with smudged icons)
    if (fake) { g.fillStyle = '#3a6ab0'; g.fillRect(F.ribbon * w - 9, 18, 18, h - 36); g.fillStyle = 'rgba(255,255,255,0.35)'; for (let y = 40; y < h - 30; y += 34) { g.beginPath(); g.arc(F.ribbon * w, y, 5, 0, 7); g.fill(); } }
  });
}
function iconStrip(kind) {   // tall strip: repeating bells or "100"s
  const t = canvasTex(64, 512, (g, w, h) => {
    g.fillStyle = '#1d4fc8'; g.fillRect(0, 0, w, h);
    const lg = g.createLinearGradient(0, 0, w, 0); lg.addColorStop(0, 'rgba(120,200,255,0.5)'); lg.addColorStop(0.5, 'rgba(255,255,255,0)'); lg.addColorStop(1, 'rgba(120,200,255,0.5)'); g.fillStyle = lg; g.fillRect(0, 0, w, h);
    g.fillStyle = '#e8f4ff'; g.strokeStyle = '#e8f4ff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let y = 32; y < h; y += 64) {
      if (kind === 'bell') { g.beginPath(); g.moveTo(w / 2 - 16, y + 14); g.quadraticCurveTo(w / 2 - 14, y - 18, w / 2, y - 18); g.quadraticCurveTo(w / 2 + 14, y - 18, w / 2 + 16, y + 14); g.closePath(); g.fill(); g.beginPath(); g.arc(w / 2, y + 18, 5, 0, 7); g.fill(); }
      else { g.font = '900 22px Lab, sans-serif'; g.fillText('100', w / 2, y); }
    }
  });
  t.wrapT = THREE.RepeatWrapping; return t;
}
let _ghost = null;
function ghostTex() { return _ghost || (_ghost = canvasTex(256, 384, (g, w, h) => { g.clearRect(0, 0, w, h); drawBust(g, w / 2, h / 2, 96, 'rgba(40,60,35,1)'); })); }
let _bellIcon = null;
function bellIcon() { return _bellIcon || (_bellIcon = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#fff'; const y = 60; g.beginPath(); g.moveTo(w / 2 - 34, y + 30); g.quadraticCurveTo(w / 2 - 30, y - 40, w / 2, y - 40); g.quadraticCurveTo(w / 2 + 30, y - 40, w / 2 + 34, y + 30); g.closePath(); g.fill(); g.beginPath(); g.arc(w / 2, y + 40, 10, 0, 7); g.fill(); })); }
let _threadTex = null;
function threadTex() { return _threadTex || (_threadTex = (() => { const t = canvasTex(32, 512, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#555'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 16px Lab'; for (let y = 20, i = 0; y < h; y += 40, i++) { g.save(); g.translate(w / 2, y); g.rotate(-Math.PI / 2); g.fillText(i % 2 ? '100' : 'USA', 0, 0); g.restore(); } }); t.wrapT = THREE.RepeatWrapping; return t; })()); }

// heroNote({fake}).set({tilt -1..1, light 0..1 (backlit), uv 0..1, t})
export function heroNote({ fake = false } = {}) {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ map: noteTex(fake), roughness: 0.75, sheen: 0.3, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: null, emissiveIntensity: 0 });
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(NW, NH), mat); paper.castShadow = paper.receiveShadow = true; g.add(paper);
  g.paper = paper;
  const lay = (w, h, m, u, v, z = 0.0004) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); const [x, y] = toXY(u, v); p.position.set(x, y, z); g.add(p); return p; };
  let ribB, ribH, bell, ghost, thread, threadGlow;
  if (!fake) {
    const rw = 0.0075, rh = NH - 0.006;
    ribB = lay(rw, rh, new THREE.MeshStandardMaterial({ map: iconStrip('bell'), roughness: 0.25, metalness: 0.4, transparent: true, emissive: 0x2a60ff, emissiveIntensity: 0.25 }), F.ribbon, 0.5);
    ribH = lay(rw, rh, new THREE.MeshStandardMaterial({ map: iconStrip('100'), roughness: 0.25, metalness: 0.4, transparent: true, opacity: 0, emissive: 0x2a60ff, emissiveIntensity: 0.25 }), F.ribbon, 0.5, 0.0006);
    ribB.material.map.repeat.set(1, 1.4); ribH.material.map.repeat.set(1, 1.4);
    bell = lay(0.012, 0.012, new THREE.MeshStandardMaterial({ map: bellIcon(), transparent: true, color: 0xc8743e, metalness: 0.7, roughness: 0.3, emissive: 0x000000 }), F.ink[0], F.ink[1] + 0.02);
    ghost = lay(0.03, 0.045, new THREE.MeshBasicMaterial({ map: ghostTex(), transparent: true, opacity: 0, depthWrite: false }), F.wm[0], F.wm[1], 0.0003);
    thread = lay(0.0022, NH - 0.004, new THREE.MeshBasicMaterial({ map: threadTex(), transparent: true, opacity: 0.0, color: 0xffffff, depthWrite: false }), F.thread, 0.5);
    thread.material.map.repeat.set(1, 1.2);
    threadGlow = lay(0.012, NH, new THREE.MeshBasicMaterial({ color: 0xff40c0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }), F.thread, 0.5, 0.0008);
  } else {
    bell = lay(0.012, 0.012, new THREE.MeshStandardMaterial({ map: bellIcon(), transparent: true, color: 0x9a5a2a, roughness: 0.8 }), F.ink[0], F.ink[1] + 0.02);
  }
  const cop = new THREE.Color(0xd8803e), grn = new THREE.Color(0x2fb86a);
  g.set = ({ tilt = 0, light = 0, uv = 0, t = 0 } = {}) => {
    mat.emissiveIntensity = light * 0.55; mat.emissive.setRGB(1, 0.95, 0.85);
    if (uv > 0) { mat.color.setRGB(1 - uv * 0.75, 1 - uv * 0.82, 1 - uv * 0.55); } else mat.color.setRGB(1, 1, 1);
    if (fake) return;
    const ph = (tilt + 1) / 2;
    ribB.material.map.offset.y = tilt * 0.6; ribH.material.map.offset.y = tilt * 0.6;
    const k = THREE.MathUtils.smoothstep(Math.abs(tilt), 0.25, 0.6);
    ribH.material.opacity = k; ribB.material.opacity = 1 - k * 0.9;
    ribB.material.emissiveIntensity = ribH.material.emissiveIntensity = 0.25 + 0.5 * Math.abs(Math.sin(t * 3 + tilt * 4)) * (uv ? 0 : 1);
    bell.material.color.copy(cop).lerp(grn, THREE.MathUtils.smoothstep(ph, 0.35, 0.75));
    ghost.material.opacity = light * 0.95;
    thread.material.opacity = Math.max(light * 0.8, uv);
    thread.material.color.setRGB(1, 1 - uv * 0.55, 1 - uv * 0.1);
    threadGlow.material.opacity = uv * 0.85;
  };
  g.set({});
  return g;
}
// feature position in the note's local space (for cameras / arrows)
export function featPos(note, u, v) { const [x, y] = toXY(u, v); note.updateMatrixWorld(true); return note.localToWorld(new THREE.Vector3(x, y, 0)); }

// --- night corner shop ---
export function nightShop(scene) {
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std(0x2a2430, { roughness: 0.4, metalness: 0.1 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), std(0x2b2a3c, { roughness: 0.9 })); wall.position.set(0, 2.5, -2.2); scene.add(wall);
  // big front window behind the customer side (night street, lamps)
  const win = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 1.8), new THREE.MeshBasicMaterial({ map: canvasTex(512, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0a0c22'); gr.addColorStop(1, '#1c1840'); g.fillStyle = gr; g.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(255,${190 + R() * 50},120,${0.4 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, h * 0.5 + R() * h * 0.3, 3 + R() * 8, 0, 7); g.fill(); } g.fillStyle = '#05060f'; g.fillRect(0, h * 0.8, w, h * 0.2); }), toneMapped: false }));
  win.position.set(0.4, 1.7, -2.19); scene.add(win);
  const frame = std(0x15141e); for (const x of [-1.4, 0.4, 2.2]) scene.add(box(0.06, 1.9, 0.06, frame, x, 1.7, -2.17)); scene.add(box(3.7, 0.06, 0.06, frame, 0.4, 2.62, -2.17), box(3.7, 0.06, 0.06, frame, 0.4, 0.78, -2.17));
  const sign = neonSign('OPEN', 0xff3aa8); sign.position.set(-0.6, 2.2, -2.1); scene.add(sign);
  const sign2 = neonSign('24/7', 0x3ae8ff, 0.5); sign2.position.set(1.4, 2.25, -2.1); scene.add(sign2);
  // ceiling tube light
  const tube = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.04, 0.12), new THREE.MeshBasicMaterial({ color: 0xf0f6ff, toneMapped: false })); tube.position.set(0, 2.9, 0.3); scene.add(tube);
  const pl = new THREE.PointLight(0xe8f0ff, 6, 6, 1.4); pl.position.set(0, 2.7, 0.4); scene.add(pl);
  const pink = new THREE.PointLight(0xff3aa8, 3, 4, 1.6); pink.position.set(-0.6, 2.0, -1.6); scene.add(pink);
  const blue = new THREE.PointLight(0x3ae8ff, 2, 4, 1.6); blue.position.set(1.4, 2.0, -1.6); scene.add(blue);
  return { tube, pl, pink, blue, win, sign, sign2 };
}
export function neonSign(text, color, w = 0.8) {
  const g = new THREE.Group();
  const t = canvasTex(512, 200, (c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = '#fff'; c.lineWidth = 12; c.font = `900 ${Math.round(H * 0.62)}px Lab`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.strokeText(text, W / 2, H * 0.54); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * 200 / 512), new THREE.MeshBasicMaterial({ map: t, color, transparent: true, toneMapped: false })); g.add(m);
  const gl = glow(color, w * 1.6); gl.material.opacity = 0.45; gl.position.z = -0.02; g.add(gl);
  g.m = m; g.gl = gl; return g;
}
export function counter(w = 2.2) {
  const g = new THREE.Group();
  g.add(box(w, 0.95, 0.6, std(0x5a2a6a, { roughness: 0.6 }), 0, 0.475, 0));
  const top = box(w + 0.06, 0.04, 0.66, phys(0xe8e2d8, { roughness: 0.3 }), 0, 0.97, 0); g.add(top);
  const strip = box(w, 0.04, 0.01, new THREE.MeshBasicMaterial({ color: 0xff3aa8, toneMapped: false }), 0, 0.88, 0.305); g.add(strip);
  shadowAll(g); g.topY = 0.99; return g;
}
export function uvLamp() {
  const g = new THREE.Group();
  g.add(box(0.2, 0.035, 0.08, phys(0x222230), 0, 0, 0));
  const tube = box(0.16, 0.012, 0.03, new THREE.MeshBasicMaterial({ color: 0x3a2a60, toneMapped: false }), 0, -0.02, 0); g.add(tube);
  const light = new THREE.PointLight(0x9a40ff, 0, 1.2, 1.5); light.position.y = -0.08; g.add(light);
  const gl = glow(0xa050ff, 0.35); gl.position.y = -0.03; gl.material.opacity = 0; g.add(gl);
  g.set = v => { tube.material.color.setRGB(0.23 + 0.5 * v, 0.16 + 0.1 * v, 0.38 + 0.62 * v); light.intensity = v * 4; gl.material.opacity = v * 0.9; };
  shadowAll(g); return g;
}
export function phone() {
  const g = new THREE.Group();
  g.add(box(0.075, 0.15, 0.01, phys(0x111118, { roughness: 0.2 })));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.066, 0.135), new THREE.MeshBasicMaterial({ map: canvasTex(128, 256, (c, w, h) => { c.fillStyle = '#0b2a1a'; c.fillRect(0, 0, w, h); c.fillStyle = '#29e07a'; c.beginPath(); c.arc(w / 2, h * 0.78, 22, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '900 30px Lab'; c.textAlign = 'center'; c.fillText('911', w / 2, h * 0.3); }), toneMapped: false }));
  scr.position.z = 0.0055; g.add(scr); shadowAll(g); return g;
}
export function cap(color = 0x1a1a1a) {
  const g = new THREE.Group(); const m = phys(color, { roughness: 0.7 });
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.108, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), m); dome.scale.y = 0.75; g.add(dome);
  const peak = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.008, 32, 1, false, -Math.PI / 3, Math.PI / 1.5), m); peak.position.set(0, 0.004, 0.05); peak.scale.z = 1.3; g.add(peak);
  shadowAll(g); return g;
}
export function bigStamp(text = 'FAKE', color = '#e8262a') {
  const t = canvasTex(1024, 360, (c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = color; c.lineWidth = 26; c.beginPath(); c.roundRect(20, 20, W - 40, H - 40, 40); c.stroke(); c.fillStyle = color; let fs = Math.round(H * 0.6); c.font = `900 ${fs}px Lab`; while (c.measureText(text).width > W - 120 && fs > 40) { fs -= 6; c.font = `900 ${fs}px Lab`; } c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H * 0.55); });
  return new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.176), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthTest: false }));
}
export function check(ok = true, size = 0.08) {   // round green tick / red cross badge
  const t = canvasTex(256, 256, (c, W, H) => { c.fillStyle = ok ? '#22c25a' : '#e8262a'; c.beginPath(); c.arc(W / 2, H / 2, 118, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 30; c.lineCap = 'round'; c.beginPath(); if (ok) { c.moveTo(70, 132); c.lineTo(112, 176); c.lineTo(188, 86); } else { c.moveTo(82, 82); c.lineTo(174, 174); c.moveTo(174, 82); c.lineTo(82, 174); } c.stroke(); });
  return new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthTest: false }));
}
export { glow, textPlate, canvasTex };
