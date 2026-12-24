// Scenes of "She Paid With a $2 Bill" (Rich or Broke reel 21). Greys only: the shader turns shade into ink lines. Red = treasury seal.
// The girl is never shown (she was a child): her tray, the officer, the shop, the bank and the bill tell the story.
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { pen, purse, kitchen } from './twoprops.js';
import { bankFront } from './bankprops.js';
import { kf, lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place } from './anim.js';
import { rng } from './textures.js';
import { B, DU, T } from './time.js';
const EXPLAIN = 'kimodo/explain', ASK = 'kimodo/ck_ask', LOOK = 'kimodo/coin_look';
await loadCast(['real_dad', 'real_grandma'], [EXPLAIN, ASK, LOOK]);
const std = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
const box = (w, h, d, m, x = 0, y = 0, z = 0) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; return b; };
const cyl = (a, b, h, m, n = 40) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(a, b, h, n), m); c.castShadow = c.receiveShadow = true; return c; };
// every prop goes grey, a bit lifted, so the ink lines carry the shade
const grey = (o, k = 1) => { o.traverse(q => { for (const m of [q.material].flat()) if (m && m.color && !m.userData.keep) { const l = m.color.r * 0.3 + m.color.g * 0.59 + m.color.b * 0.11; m.color.setScalar(Math.min(1, l * k + 0.03)); if (m.metalness) m.metalness = Math.min(m.metalness, 0.25); } }); return o; };
const img = u => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = u; });
// a bill dated 1953, drawn for this film: woven border, big 2s, red seal; only the Jefferson portrait is the public-domain engraving
const JEF = await img('assets/jefferson.jpg'); await document.fonts.load('900 40px Play');
function oldBill() { const W = 2200, H = 935, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), I = '#14231c', P = '#ece8d6', R = '#c0241c'; g.fillStyle = P; g.fillRect(0, 0, W, H); g.lineJoin = 'round';
  const rr = (i, w) => { g.lineWidth = w; g.strokeStyle = I; g.strokeRect(i, i, W - 2 * i, H - 2 * i); }; g.fillStyle = I; g.fillRect(34, 34, W - 68, H - 68); g.fillStyle = P; g.fillRect(150, 150, W - 300, H - 300); g.save(); g.beginPath(); g.rect(40, 40, W - 80, H - 80); g.rect(150, 150, W - 300, H - 300); g.clip('evenodd'); g.strokeStyle = 'rgba(236,232,214,.85)'; g.lineWidth = 2.2; for (let k = 0; k < 14; k++) for (const y0 of [94, H - 94]) { g.beginPath(); for (let x = 0; x <= W; x += 6) g.lineTo(x, y0 + Math.sin(x * 0.028 + k * 0.45) * 46 * Math.cos(x * 0.009 + k * 0.45)); g.stroke(); } for (let k = 0; k < 14; k++) for (const x0 of [94, W - 94]) { g.beginPath(); for (let y = 0; y <= H; y += 6) g.lineTo(x0 + Math.sin(y * 0.028 + k * 0.45) * 46 * Math.cos(y * 0.009 + k * 0.45), y); g.stroke(); } g.restore(); rr(22, 5); rr(150, 8); rr(166, 3);
  g.strokeStyle = 'rgba(20,50,38,.30)'; g.lineWidth = 1.6; g.save(); g.beginPath(); g.rect(170, 170, W - 340, H - 340); g.clip(); for (const x0 of [520, W - 520]) for (let k = 0; k < 44; k++) { g.beginPath(); for (let a = 0; a <= 6.3; a += 0.05) { const r = 210 + 60 * Math.sin(a * 8 + k * 0.143); g.lineTo(x0 + Math.cos(a) * r * 1.35, H / 2 + Math.sin(a) * r * 1.05); } g.stroke(); } g.restore();
  g.textAlign = 'center'; g.textBaseline = 'middle'; const cor = (x, y) => { g.fillStyle = I; g.beginPath(); g.arc(x, y, 104, 0, 7); g.fill(); g.strokeStyle = P; g.lineWidth = 5; g.beginPath(); g.arc(x, y, 93, 0, 7); g.stroke(); g.fillStyle = P; g.font = '900 150px Play'; g.fillText('2', x, y + 4); }; for (const [x, y] of [[132, 132], [W - 132, 132], [132, H - 132], [W - 132, H - 132]]) cor(x, y);
  const plate = (w, y, h) => { g.fillStyle = P; g.fillRect(W / 2 - w / 2, y - h / 2, w, h); g.strokeStyle = I; g.lineWidth = 5; g.strokeRect(W / 2 - w / 2, y - h / 2, w, h); g.fillStyle = I; }; plate(1240, 96, 92); g.font = '900 62px Play'; g.fillText('THE UNITED STATES OF AMERICA', W / 2, 100); plate(900, H - 96, 116); g.font = '900 92px Play'; g.fillText('TWO DOLLARS', W / 2, H - 92);
  g.save(); g.beginPath(); g.ellipse(W / 2, H / 2 - 4, 232, 292, 0, 0, 7); g.fillStyle = P; g.fill(); g.clip(); const k = 612 / JEF.height; g.filter = 'contrast(1.15)'; g.drawImage(JEF, W / 2 - JEF.width * k / 2 , H / 2 - 312, JEF.width * k, 612); g.restore(); g.strokeStyle = I; g.lineWidth = 12; g.beginPath(); g.ellipse(W / 2, H / 2 - 4, 236, 296, 0, 0, 7); g.stroke(); g.lineWidth = 3; g.beginPath(); g.ellipse(W / 2, H / 2 - 4, 254, 314, 0, 0, 7); g.stroke();
  const sx = W - 520, sy = H / 2 + 6; g.fillStyle = R; g.beginPath(); for (let i = 0; i <= 80; i++) { const a = i / 80 * 6.283, r = i % 2 ? 112 : 126; g.lineTo(sx + Math.cos(a) * r, sy + Math.sin(a) * r); } g.fill(); g.strokeStyle = P; g.lineWidth = 5; g.beginPath(); g.arc(sx, sy, 94, 0, 7); g.stroke(); g.beginPath(); g.moveTo(sx - 46, sy - 50); g.lineTo(sx + 46, sy - 50); g.lineTo(sx + 46, sy + 6); g.quadraticCurveTo(sx + 40, sy + 48, sx, sy + 64); g.quadraticCurveTo(sx - 40, sy + 48, sx - 46, sy + 6); g.closePath(); g.stroke(); g.beginPath(); g.moveTo(sx - 46, sy + 2); g.lineTo(sx, sy - 26); g.lineTo(sx + 46, sy + 2); g.stroke();
  g.fillStyle = R; g.font = '700 58px monospace'; g.fillText('A 19530002 A', W - 540, 236); g.fillText('A 19530002 A', 540, H - 236); g.fillStyle = 'rgba(20,50,38,.62)'; g.font = '900 300px Play'; g.fillText('2', 520, H / 2 - 10); g.fillStyle = I; g.font = '900 36px Play'; g.fillText('SERIES', DX, DY - 38); g.font = '900 54px Play'; g.fillText('1953', DX, DY + 10);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t; }
const DX = 2200 - 520, DY = 700;   // where the date is printed
const modern = await new THREE.TextureLoader().loadAsync('assets/bill_new.jpg'); modern.colorSpace = THREE.SRGBColorSpace; modern.anisotropy = 16;
const NW = 0.156, NH = 0.0663;
// the bill: real printed lines, so it is masked (alpha 0.5) and the engraving shader leaves it alone
function noteMat(map) { const m = new THREE.MeshStandardMaterial({ map, roughness: 0.9, side: THREE.DoubleSide, envMapIntensity: 0.6 }); m.userData.keep = 1; m.blending = THREE.NoBlending; m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n gl_FragColor.a = 0.5;'); }; return m; }
const NM = noteMat(oldBill()), NEW = noteMat(modern);
function note(w = NW) { const g = new THREE.PlaneGeometry(w, w * NH / NW, 24, 10), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.0022 * (w / NW) * Math.sin(p.getX(i) / w * 7 + 1) * Math.cos(p.getY(i) / w * 9)); g.computeVertexNormals(); const m = new THREE.Mesh(g, NM); m.castShadow = m.receiveShadow = true; return m; }
const flat = (m, r = 0) => { m.rotation.set(-Math.PI / 2, 0, r); return m; };
const lum = (m, k, add) => { const f = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { f && f.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>\n diffuseColor.rgb = vec3(dot(diffuseColor.rgb, vec3(.3,.59,.11)) * ${k.toFixed(2)} + ${add.toFixed(2)});`); }; m.customProgramCacheKey = () => 'lum' + k + add; m.needsUpdate = true; };
const plain = o => o.traverse(q => { if (/suit/.test(q.material?.name || '')) lum(q.material, 1.0, 0.03); }), lighten = m => lum(m, 1.5, 0.16);
const live = (p, f, t, s = 1) => { const n = (t + s) % 3.1; p.setFace({ ...f, blink: clamp(1 - Math.abs(n - 2.6) / 0.07), brow: (f.brow || 0) + Math.sin(t * 2.1 + s) * 0.08 }); };
function room(mk, o = {}) { const s = mk({ dir: [-1.4, 3.2, 1.6], size: 1.6, sun: 2.0, hemi: 0.3, amb: 0.42, ...o }); return s; }
function counterTop(s, y = 0.9, tone = 0xd9d9d9) { const c = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), std(tone)); c.rotation.x = -Math.PI / 2; c.position.y = y; c.receiveShadow = true; s.add(c); return c; }
// lunch: plate of chicken pieces, milk, an apple, a small bowl. Food is in .food so it can be taken away
function lunchTray() { const g = new THREE.Group(), m = std(0x8c8c8c, { roughness: 0.55 }), food = new THREE.Group(); g.add(box(0.46, 0.012, 0.34, m, 0, 0.006, 0)); for (const [w, d, x, z] of [[0.46, 0.014, 0, 0.17], [0.46, 0.014, 0, -0.17], [0.014, 0.354, 0.23, 0], [0.014, 0.354, -0.23, 0]]) g.add(box(w, 0.028, d, std(0xc4c4c4), x, 0.018, z));
  const pl = cyl(0.092, 0.066, 0.016, std(0xf2f2f2, { roughness: 0.4 }), 64); pl.position.set(-0.115, 0.022, -0.045); g.add(pl); const rim = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.004, 12, 64), std(0xffffff)); rim.rotation.x = Math.PI / 2; rim.position.set(-0.115, 0.031, -0.045); g.add(rim);
  const R = rng(9); for (let i = 0; i < 7; i++) { const q = new THREE.Mesh(new THREE.IcosahedronGeometry(0.024, 4), std(0xb4b4b4)); const P = q.geometry.attributes.position; for (let k = 0; k < P.count; k++) { const x = P.getX(k), y = P.getY(k), z = P.getZ(k), n = 1 + 0.10 * Math.sin(x * 210 + i) * Math.sin(y * 190 + i * 2) + 0.07 * Math.sin(z * 330 + x * 160); P.setXYZ(k, x * n * 1.35, y * n * 0.72, z * n); } q.geometry.computeVertexNormals(); const a = i / 6 * 6.283; q.position.set(-0.115 + (i < 6 ? Math.cos(a) * 0.046 : 0), i < 6 ? 0.046 : 0.066, -0.045 + (i < 6 ? Math.sin(a) * 0.046 : 0)); q.rotation.y = R() * 6; q.castShadow = q.receiveShadow = true; food.add(q); }
  const mk = new THREE.Group(); mk.add(box(0.066, 0.09, 0.066, std(0xf4f4f4), 0, 0.045, 0)); const rs = new THREE.Shape(); rs.moveTo(-0.033, 0); rs.lineTo(0.033, 0); rs.lineTo(0, 0.034); rs.closePath(); const rf = new THREE.Mesh(new THREE.ExtrudeGeometry(rs, { depth: 0.066, bevelEnabled: false }), std(0x6a6a6a)); rf.position.set(0, 0.09, -0.033); rf.castShadow = true; mk.add(rf, box(0.004, 0.018, 0.066, std(0xe8e8e8), 0, 0.128, 0), box(0.067, 0.022, 0.067, std(0x5a5a5a), 0, 0.05, 0)); mk.position.set(0.135, 0.012, -0.10); mk.rotation.y = 0.4; food.add(mk);
  const pr = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI; pr.push(new THREE.Vector2(Math.max(0.0001, Math.sin(a) * 0.037 * (1 + 0.10 * Math.cos(a))), -Math.cos(a) * 0.034 + (i > 20 ? -0.006 * (i - 20) / 4 : 0))); } const ap = new THREE.Mesh(new THREE.LatheGeometry(pr, 48), std(0x707070, { roughness: 0.3 })); ap.position.set(0.035, 0.046, -0.105); ap.castShadow = true; const stm = cyl(0.002, 0.003, 0.024, std(0x222222), 8); stm.position.set(0.035, 0.085, -0.105); stm.rotation.z = 0.25; food.add(ap, stm); g.add(food); g.userData.food = food; return g; }
// steel rails of a lunch line under the tray
function line(s) { counterTop(s, 0.88, 0x4a4a4a); for (let i = 0; i < 5; i++) s.add((() => { const r = cyl(0.012, 0.012, 4, std(0xe8e8e8, { roughness: 0.35 }), 20); r.rotation.z = Math.PI / 2; r.position.set(0, 0.888, -0.14 + i * 0.09); return r; })()); }

// 0: the bill slaps down on a lunch tray; at "police" the officer stands there
function s_hook(mk) {
  const s = room(mk); line(s); const tr = lunchTray(); tr.position.set(0, 0.9, 0); s.add(tr); const n = note(0.25); s.add(n);
  const P = officer(mk), c = cam(44), cut = T(0, 'ended', 0.55) - 0.08;
  return { camera: c, scene: s, update(t) {
    if (t >= cut) { c.fov = 34; return { ...P.at(c, t - cut, DU[0] - cut, 0), scene: P.scene, cuts: [cut] }; } c.fov = 44;
    const k = easeIn(range(t, 0, 0.26)), b = Math.exp(-Math.max(0, t - 0.26) * 9) * Math.sin(Math.max(0, t - 0.26) * 34) * 0.05; n.position.set(-0.012, 0.935 + (1 - k) * 0.2, 0.095); flat(n, 0.10 + (1 - k) * 1.0 + b); n.rotation.x += (1 - k) * 0.7;
    const z = easeOut(range(t, 0, cut)); place(c, [0.0, lerp(1.62, 1.50, z), lerp(0.36, 0.30, z)], [0.0, 0.9, 0.015], lerp(-0.05, 0.03, z)); return { ang: 0.42, cuts: [0], dy: 5 }; } };
}
function officer(mk) {
  const s = room(mk, { bg: 0xe9e6da, dir: [-2, 3.4, 2.4], sun: 2.9, hemi: 0.35 }); const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 5), std(0xc9c9c9)); wall.position.set(0, 1.8, -1.5); wall.receiveShadow = true; s.add(wall);
  for (let i = 0; i < 11; i++) s.add(box(0.025, 1.5, 0.03, std(0x9a9a9a), -1.2 + i * 0.24, 1.9, -1.48));   // blinds behind him
  const d = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.3], iris: 0x3a2a1a }); d.root.position.set(0, 0, -0.6); s.add(d.root);
  const badge = new THREE.Group(); { const sh = new THREE.Shape(); const n = 10; for (let i = 0; i <= n * 2; i++) { const a = i / (n * 2) * 6.283, r = i % 2 ? 0.030 : 0.036; i ? sh.lineTo(Math.sin(a) * r, Math.cos(a) * r) : sh.moveTo(0, r); } const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.006, bevelSize: 0.002, bevelThickness: 0.002, bevelSegments: 2 }), std(0xf0f0f0, { roughness: 0.3 })); badge.add(m); const q = cyl(0.016, 0.016, 0.006, std(0x707070)); q.rotation.x = Math.PI / 2; q.position.z = 0.012; badge.add(q); }
  s.add(badge); s.userData.dad = d;
  return { scene: s, d, at(c, t, TT, mode) { d.tick(t + mode * 3); d.setPose({ ...RELAX, clip: EXPLAIN, from: mode ? 0.8 : 0.2, speed: 0.9 }); live(d, { brow: -0.8, smile: -0.45, look: [0, 0] }, t, 5); const h = d.headPos(), k = easeOut(t / TT); badge.position.set(h.x + 0.11, h.y - 0.44, h.z + 0.13); badge.visible = false;
    place(c, mode ? [h.x + lerp(0.26, 0.12, k), h.y - 0.02, h.z + lerp(1.42, 1.0, k)] : [h.x - 0.2, h.y - 0.34, h.z + lerp(1.7, 1.45, k)], [h.x, h.y - (mode ? 0.08 : 0.12), h.z]); return { ang: 0.42, exp: 1.05 }; } };
}
// 1: the lunch line: the tray slides along the rails and stops; FAKE lands on the word
function s_line(mk) {
  const s = room(mk); line(s); const tr = lunchTray(); s.add(tr); const n = note(0.25); flat(n, 0.12); n.position.set(0.02, 0.037, 0.095); tr.add(n); const c = cam(48);
  const jars = []; for (let i = 0; i < 6; i++) { const p = box(0.34, 0.05, 0.24, std([0xf2f2f2, 0xbdbdbd, 0x8a8a8a][i % 3]), -0.9 + i * 0.42, 0.93, -0.42); s.add(p); jars.push(p); const R = rng(i + 3); for (let q = 0; q < 26; q++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.022 + R() * 0.012, 14, 10), std([0x9a9a9a, 0xe0e0e0, 0x6a6a6a][i % 3])); b.position.set(p.position.x + (R() - 0.5) * 0.28, 0.965 + R() * 0.02, -0.42 + (R() - 0.5) * 0.18); b.castShadow = b.receiveShadow = true; s.add(b); } }
  return { camera: c, scene: s, update(t) { const k = easeOut(range(t, 0, 1.3)); tr.position.set(lerp(-0.42, 0, k), 0.9, 0); const z = easeInOut(t / DU[1]); place(c, [lerp(-0.12, 0.06, k), lerp(1.40, 1.30, z), lerp(0.52, 0.40, z)], [lerp(-0.1, 0.04, k), 0.9, -0.03]); return { cuts: [0], ang: 0.42, dy: 0 }; } };
}
// 2: the counterfeit pen runs across the bill and leaves a mark that tells them nothing
function s_pen(mk) {
  const s = room(mk, { size: 0.5 }); counterTop(s, 0.9, 0xb5b5b5); const n = note(0.3); s.add(n); n.position.set(0, 0.906, 0); flat(n, 0.06); const P = grey(pen(), 1.3); P.scale.setScalar(1.25); s.add(P); const c = cam(43); const t0 = T(2, 'counterfeit', 0.25), t1 = T(2, 'work', 0.8);
  const N = 40, pts = []; for (let i = 0; i <= N; i++) pts.push(new THREE.Vector3(lerp(-0.075, 0.095, i / N), 0.9112, 0.012 - 0.012 * Math.sin(i / N * 9))); const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.0024, 6), new THREE.MeshBasicMaterial({ color: 0x0b1f18 })); s.add(tube); const total = tube.geometry.index.count;
  return { camera: c, scene: s, update(t) { const k = easeInOut(range(t, 0.12, t0 + 0.75)), i = k * N, a = pts[Math.floor(i)], up = easeOut(range(t, t0 + 0.8, t0 + 1.2)) * 0.12; tube.geometry.setDrawRange(0, Math.floor(total * k / 3) * 3); P.rotation.set(0.62, 0, -0.62); P.position.set(0, 0.0735 * 1.25, 0).applyEuler(P.rotation).add(a); P.position.y += up; P.position.x += up * 0.8;
    const z = easeInOut(t / DU[2]); place(c, [lerp(-0.05, 0.03, z), lerp(1.40, 1.30, z), lerp(0.30, 0.22, z)], [lerp(-0.02, 0.015, z), 0.9, 0.005], lerp(-0.12, -0.02, z)); return { cuts: [0], dy: 112 }; } };
}
function s_trouble(mk) { const P = officer(mk), c = cam(32); return { camera: c, scene: P.scene, update: t => ({ ...P.at(c, t, DU[3], 1), cuts: [0] }) }; }
// 4: shop, grandmother, bank
function shop() { const g = new THREE.Group(), w = std(0xcfcfcf); g.add(box(2.6, 2.5, 1.4, w, 0, 1.25, -0.7)); g.add(box(2.8, 0.14, 1.6, std(0x777777), 0, 2.55, -0.7));
  for (let i = 0; i < 14; i++) { const a = box(0.186, 0.03, 0.75, std(i % 2 ? 0xf6f6f6 : 0x4a4a4a), -1.21 + i * 0.186, 1.72, 0.33); a.rotation.x = 0.42; g.add(a); }
  g.add(box(1.25, 1.0, 0.04, std(0x3c3c3c, { roughness: 0.25 }), -0.5, 0.98, 0.0), box(1.35, 0.07, 0.10, std(0xf0f0f0), -0.5, 0.45, 0.03)); const R = rng(4); for (let i = 0; i < 12; i++) { const h = 0.12 + R() * 0.16; g.add(i % 3 ? box(0.10, h, 0.05, std(0xdddddd), -1.05 + i * 0.1, 0.5 + h / 2, 0.05) : (() => { const c = cyl(0.045, 0.045, h, std(0xffffff), 20); c.position.set(-1.05 + i * 0.1, 0.5 + h / 2, 0.06); return c; })()); }
  g.add(box(0.72, 1.5, 0.05, std(0x5a5a5a), 0.72, 0.75, 0.01), box(0.5, 0.7, 0.03, std(0xd8d8d8), 0.72, 1.05, 0.04)); const k = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 12), std(0xffffff)); k.position.set(0.98, 0.72, 0.08); g.add(k);
  g.add(box(2.3, 0.46, 0.08, std(0xf4f4f4), 0, 2.14, 0.03)); return g; }
function sign(txt, w, h, f = 150) { const c = document.createElement('canvas'); c.width = 1024; c.height = Math.round(1024 * h / w); const x = c.getContext('2d'); x.fillStyle = '#f3efdc'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#0c2e22'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `900 ${f}px Play`; x.fillText(txt, 512, c.height / 2 + f * 0.04); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), noteMat(t)); }
function s_trace(mk) {
  const s = mk({ dir: [-3, 5, 4], size: 5, sun: 2.7, hemi: 0.4 }); const gr = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), std(0xbdbdbd)); gr.rotation.x = -Math.PI / 2; gr.receiveShadow = true; s.add(gr); const sh = shop(); s.add(sh); const sg = sign('CORNER SHOP', 2.2, 0.38, 128); sg.position.set(0, 2.14, 0.08); s.add(sg); const n = note(0.62); s.add(n);
  const R = rng(8); for (let i = 0; i < 6; i++) s.add(box(1.6, 2.2 + R() * 2, 1.4, std(0xe2e2e2), (i < 3 ? -2.4 - i * 1.8 : 2.4 + (i - 3) * 1.8), 1.4, -1.6));
  const s2 = room(mk, { dir: [-1.6, 3, 2.2], sun: 2.6, hemi: 0.5 }); const K = kitchen(s2); grey(s2); const gm = makeReal({ who: 'real_grandma', height: 1.62, idle: [0.7, 0.3], iris: 0x4a3a2a }); gm.root.position.set(0, 0, -0.65); plain(gm.root); gm.root.traverse(q => { if (/braid|eyebrow/.test(q.material?.name || '')) lighten(q.material); }); s2.add(gm.root); const n2 = note(0.2); s2.add(n2);
  const s3 = mk({ dir: [-3.5, 3.6, 7], size: 6, sun: 2.0, hemi: 0.25, amb: 0.4 }); const s3g = sign('BANK', 1.5, 0.30, 180); s3g.position.set(0, 3.56, 0.46); s3.add(s3g); const g3 = gr.clone(); s3.add(g3); const bk = bankFront(s3); bk.traverse(q => { if (q.geometry?.type === 'PlaneGeometry') q.visible = false; }); grey(bk, 0.95); s3.background = new THREE.Color(0x9fa3a0); s3.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); const n3 = note(1.1); s3.add(n3);
  const c = cam(44), c1 = T(4, 'grandmother', 0.52) - 0.5, c2 = T(4, 'then', 0.66) - 0.06, cuts = [0, c1, c2], TT = DU[4];
  return { camera: c, scene: s, update(t) {
    if (t < c1) { const k = easeInOut(range(t, 0.1, c1)); n.position.set(lerp(1.3, 0.72, k), lerp(2.5, 1.0, k) + Math.sin(k * 3.1) * 0.15, lerp(2.3, 0.35, k)); n.rotation.set(lerp(0.7, 0, k), lerp(5.2, 0, k), 0.15 * (1 - k)); place(c, [lerp(-0.5, 0.05, k), 1.45, lerp(7.6, 6.7, k)], [0.05, 1.3, 0]); c.fov = 44; return { cuts }; }
    if (t < c2) { c.fov = 33; const q = t - c1; gm.tick(q); gm.setPose({ ...RELAX }); live(gm, { smile: 0.8, brow: 0.2, look: [0.05, -0.15] }, q, 8); const h = gm.headPos(), k = easeOut(q / (c2 - c1)); n2.position.set(h.x + 0.02, h.y - 0.36, h.z + 0.34); n2.rotation.set(-0.35, 0.1 * Math.sin(q * 3), 0.05); place(c, [h.x + 0.12, h.y - 0.04, h.z + lerp(1.35, 1.15, k)], [h.x, h.y - 0.15, h.z]); return { cuts, scene: s2, exp: 1.0 }; }
    c.fov = 40; const k = easeInOut(range(t, c2, TT)); n3.position.set(lerp(-1.9, 0, k), lerp(5.2, 1.3, k), lerp(5, 0.6, k)); n3.rotation.set(lerp(0.9, 0, k), lerp(-4.4, 0, k), 0.2 * (1 - k)); place(c, [lerp(0.9, 0, k), 1.7, lerp(12.4, 10.4, k)], [0, 2.1, 0]); return { cuts, scene: s3 }; } };
}
// 5: the bank counter: the bill under a magnifying glass, REAL, then the date
function s_bank(mk) {
  const s = room(mk, { size: 0.5 }); counterTop(s, 0.9, 0xcfcfcf); const n = note(0.3); flat(n, 0); n.position.set(0, 0.906, 0); s.add(n);
  const L = new THREE.Group(); { const r = new THREE.Mesh(new THREE.TorusGeometry(0.052, 0.005, 16, 60), std(0x6a6a6a, { roughness: 0.3 })); const h = cyl(0.007, 0.009, 0.11, std(0x3a3a3a)); h.position.set(0, -0.112, 0); L.add(r, h); L.traverse(o => o.castShadow = true); L.rotation.x = -Math.PI / 2; } s.add(L);
  const c = cam(43), a = T(5, 'real', 0.3), b = T(5, 'nineteen', 0.65), TT = DU[5];
  // date of the series on the bill (measured on the picture): u from the left, v from the top
  const D0 = [(DX / 2200 - 0.5) * 0.3, 0.9, (DY / 935 - 0.5) * 0.1275];
  return { camera: c, scene: s, update(t) { const q = easeInOut(range(t, 0, a)); L.position.set(lerp(-0.12, 0.17, easeInOut(range(t, 0, a + 0.4))), 0.94, lerp(0.02, 0.09, q)); L.rotation.z = -0.6; L.visible = t < b - 0.4;
    const k = easeInOut(range(t, b - 0.5, b + 0.5)), z = t / TT; place(c, [lerp(0.0, D0[0], k), lerp(lerp(1.42, 1.36, z), 1.045, k), lerp(0.16, D0[2] + 0.035, k)], [lerp(0, D0[0], k), 0.9, lerp(0, D0[2], k)], lerp(0.06, 0, k)); return { cuts: [0], dy: lerp(108, -60, k) }; } };
}
// 6: printing press with sheets of $2 bills, then a till with no slot for them
function s_print(mk) {
  const s = room(mk, { size: 1.6, dir: [-2, 3.5, 1.2] }); const st = std(0xbcbcbc, { roughness: 0.4 }), tx = modern.clone(); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(4, 16); tx.needsUpdate = true; const web = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.7, 1, 1), noteMat(tx)); web.rotation.x = -Math.PI / 2; web.position.set(0, 0.95, 0.2); web.receiveShadow = true; s.add(web); counterTop(s, 0.6, 0x9a9a9a);
  const rolls = [[-0.1, 1.10, 0.15, 0], [-0.5, 1.12, 0.17, 1], [0.35, 1.03, 0.08, 1]].map(([z, y, r]) => { const g = new THREE.Group(); const m = cyl(r, r, 1.16, st, 60); m.rotation.z = Math.PI / 2; g.add(m); for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, b = box(1.17, 0.006, 0.012, std(0x4c4c4c), 0, Math.cos(a) * r, Math.sin(a) * r); b.rotation.x = a; g.add(b); } g.position.set(0, y, z); s.add(g); g.userData.r = r; return g; });
  for (const x of [-0.64, 0.64]) { s.add(box(0.09, 1.0, 1.5, std(0x7c7c7c), x, 1.0, -0.1)); for (const r of rolls) { const h = cyl(r.userData.r * 0.6, r.userData.r * 0.6, 0.05, std(0xe6e6e6)); h.rotation.z = Math.PI / 2; h.position.set(x + Math.sign(x) * 0.05, r.position.y, r.position.z); s.add(h); } }
  // the till
  const s2 = room(mk, { size: 0.9 }); counterTop(s2, 0.8, 0x8f8f8f); const W0 = 0.92, dk = std(0x5b5b5b); s2.add(box(W0, 0.02, 0.44, std(0x3f3f3f), 0, 0.86, 0)); for (let i = 0; i <= 5; i++) s2.add(box(0.012, 0.09, 0.44, dk, -W0 / 2 + i * W0 / 5, 0.90, 0)); s2.add(box(W0, 0.09, 0.012, dk, 0, 0.90, 0.22), box(W0, 0.09, 0.012, dk, 0, 0.90, -0.22));
  const den = v => { const c = document.createElement('canvas'); c.width = 436; c.height = 1024; const x = c.getContext('2d'); x.fillStyle = '#eceadb'; x.fillRect(0, 0, 436, 1024); x.strokeStyle = '#1d4a38'; x.lineWidth = 3; for (let i = 0; i < 26; i++) { x.beginPath(); for (let y = 40; y < 984; y += 6) x.lineTo(218 + Math.sin(y * 0.013 + i * 0.25) * 150, y); x.stroke(); } x.lineWidth = 16; x.strokeRect(24, 24, 388, 976); x.fillStyle = '#eceadb'; x.beginPath(); x.ellipse(218, 512, 150, 190, 0, 0, 7); x.fill(); x.lineWidth = 8; x.stroke(); x.fillStyle = '#0f3427'; x.font = '900 190px Play'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(v, 218, 520); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return noteMat(t); };
  ['1', '5', '10', '20'].forEach((v, i) => { const x = -W0 / 2 + (i + 0.5) * W0 / 5, m = den(v); s2.add(box(0.155, 0.05 - i * 0.006, 0.38, std(0xdedede), x, 0.892, 0)); const p = new THREE.Mesh(new THREE.PlaneGeometry(0.155, 0.38), m); p.rotation.x = -Math.PI / 2; p.position.set(x, 0.919 - i * 0.003, 0); p.receiveShadow = true; s2.add(p); });
  const n = note(0.36); n.material = NEW; s2.add(n); const c = cam(48), cut = T(6, 'so', 0.5) - 0.06, TT = DU[6], x5 = W0 / 2 - W0 / 10;
  return { camera: c, scene: s, update(t) { const cuts = [0, cut]; if (t < cut) { tx.offset.y = t * 1.6; rolls.forEach((r, i) => { r.rotation.x = (i === 0 ? 1 : -1) * t * 0.17 / r.userData.r * 4; }); const k = t / cut; place(c, [lerp(0.55, 0.25, k), lerp(1.95, 1.8, k), lerp(1.75, 1.5, k)], [0, 0.95, 0.12]); return { cuts }; }
    const q = t - cut, k = easeInOut(range(q, 0.05, 0.8)); n.position.set(lerp(-0.1, x5, k), 0.93 + Math.sin(k * 3.14) * 0.22 + 0.10 * (1 - k), lerp(0.5, 0, k)); flat(n, Math.PI / 2 + (1 - k) * 0.8); n.scale.setScalar(0.98); n.rotation.x += Math.sin(k * 3.14) * 0.5; const z = easeInOut(range(q, 0.1, 1.5)); place(c, [lerp(0, x5 * 0.72, z), lerp(1.95, 1.62, z), lerp(0.62, 0.42, z)], [lerp(0, x5 * 0.76, z), 0.88, 0]); return { cuts, scene: s2, dy: 0 }; } };
}
// 7: the bill comes back; the lunch does not
function s_end(mk) {
  const s2 = room(mk, { dir: [-1.6, 3, 2.2], size: 0.9 }); counterTop(s2, 0.762, 0xcdcdcd); const pu = grey(purse(), 1.2); { const h = new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.006, 12, 40, Math.PI), std(0x555555)); h.position.y = 0.082; h.castShadow = true; const f = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.005, 10, 60, Math.PI), std(0xf4f4f4, { roughness: 0.3 })); f.scale.set(1.2, 0.9, 1); f.position.z = 0.001; const b1 = new THREE.Mesh(new THREE.SphereGeometry(0.011, 16, 12), std(0xffffff)); b1.position.set(-0.007, 0.096, 0); const b2 = b1.clone(); b2.position.x = 0.009; pu.add(h, f, b1, b2); for (let i = -4; i <= 4; i++) { const q = new THREE.Mesh(new THREE.TorusGeometry(0.0505, 0.0014, 6, 24, 1.5), std(0x3a3a3a)); q.rotation.set(0, -Math.PI / 2, 0); q.scale.y = 1.72 * Math.sqrt(1 - (i / 5.4) ** 2); q.scale.x = Math.sqrt(1 - (i / 5.4) ** 2); q.position.x = i * 0.0225; pu.add(q); } } pu.scale.setScalar(1.35); pu.position.set(0.045, 0.762, -0.12); s2.add(pu); const n = note(0.24); s2.add(n);
  const s = room(mk); line(s); const tr = lunchTray(); tr.position.set(0, 0.9, 0); s.add(tr); const food = tr.userData.food.children; const c = cam(44), cut = T(7, 'but', 0.55) - 0.06, gone = T(7, 'never', 0.8) - 0.1, TT = DU[7];
  return { camera: c, scene: s, update(t) { const cuts = [0, cut]; if (t < cut) { const k = easeOut(range(t, T(7, 'charges', 0.2) + 0.1, T(7, 'charges', 0.2) + 0.95)); n.position.set(lerp(-0.55, -0.03, k), 0.768 + (1 - k) * 0.22, lerp(0.35, 0.10, k)); flat(n, 0.15 + (1 - k) * 1.4); const z = t / cut; place(c, [lerp(-0.12, 0, z), lerp(1.34, 1.24, z), lerp(0.62, 0.50, z)], [0.0, 0.79, 0.0]); return { cuts, scene: s2, dy: -45 }; }
    const g = easeIn(range(t, gone, gone + 0.45)); food.forEach(o => { o.visible = g < 0.99; o.userData.x ??= o.position.x; o.userData.y ??= o.position.y; o.position.x = o.userData.x + g * 0.9; o.position.y = o.userData.y + Math.sin(g * 3.14) * 0.05; }); const z = easeOut(range(t, cut, TT)); { const e = easeInOut(range(t, gone, TT)); place(c, [-0.085 * e, lerp(1.62, 1.44, z), lerp(0.36, 0.26, z)], [-0.085 * e, 0.9, 0.015 - 0.03 * e], lerp(-0.05, 0.02, z)); } return { cuts }; } };
}
export const SHOTS = [s_hook, s_line, s_pen, s_trouble, s_trace, s_bank, s_print, s_end];
const at = (i, w, f) => B[i] + T(i, w, f);
export const HEADS = [
  { at: 0, a: 'PAID WITH THIS', b: '$2 BILL' }, { at: at(0, 'ended', 0.55) - 0.08, a: 'ENDED UP WITH', b: 'THE POLICE', red: 1 },
  { at: B[1], a: 'THE LUNCH LINE SAID', b: 'IT’S FAKE' }, { at: B[2], a: 'THE COUNTERFEIT PEN', b: 'DIDN’T WORK' }, { at: B[3], a: 'SHE COULD BE IN', b: 'BIG TROUBLE', red: 1 },
  { at: B[4], a: 'HE TRACED IT TO', b: 'THE SHOP' }, { at: at(4, 'grandmother', 0.52) - 0.5, a: 'IT CAME FROM', b: 'GRANDMA' }, { at: at(4, 'then', 0.66) - 0.06, a: 'THEN HE ASKED', b: 'THE BANK' },
  { at: B[5], a: 'THE BANK SAID', b: 'IT’S REAL' }, { at: at(5, 'nineteen', 0.65) - 0.3, a: 'IT DATED BACK TO', b: '1953' },
  { at: B[6], a: 'AMERICA', b: 'STILL PRINTS IT' }, { at: at(6, 'so', 0.5) - 0.06, a: 'BUT FEW PEOPLE', b: 'SPEND IT' },
  { at: B[7], a: 'NO CHARGES', b: 'BILL RETURNED' }, { at: at(7, 'but', 0.55) - 0.06, a: 'BUT THAT DAY', b: 'NO LUNCH', red: 1 },
];
export const MARK = [
  { s: 'FAKE', at: at(1, 'was', 0.8) + 0.05, end: B[2], x: 360, y: 440, f: 140 },
  { s: 'REAL', at: at(5, 'real', 0.3), end: at(5, 'nineteen', 0.65) - 0.55, x: 360, y: 765, f: 140, r: -0.1, c: '#0c4a33' },
];
