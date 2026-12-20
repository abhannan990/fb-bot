// Football props for the AH FOOTBALL reels: night stadium, pitch, goal + net, ball, kits, boards, charts, muscle insides
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';
import { fleshMat } from './gumprops.js';

export function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const hex = c => '#' + new THREE.Color(c).getHexString();

// ---------- kits ----------
export const KIT = {
  red: { shirt: 0xd8232a, trim: 0xffffff, shorts: 0xffffff, socks: 0xd8232a, boots: 0x111111, num: '#ffffff' },
  blue: { shirt: 0x1d5fd6, trim: 0xffffff, shorts: 0x1d2f6b, socks: 0x1d5fd6, boots: 0xffd400, num: '#ffffff' },
  green: { shirt: 0x14a35a, trim: 0xffffff, shorts: 0xffffff, socks: 0x14a35a, boots: 0xff3d8b, num: '#ffffff' },
};
// person options for a footballer in a kit (legs = socks colour; shorts added by dress())
export const player = (kit, extra = {}) => ({ kind: 'man', shirt: kit.shirt, trim: kit.trim, pants: kit.socks, shoes: kit.boots, sleeves: 'short', ...extra });
export function dress(p, kit, number = '') {
  const m = new THREE.MeshStandardMaterial({ color: kit.shorts, roughness: 0.6 });
  for (const k of ['l', 'r']) {
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.098, 0.26, 24), m); s.position.y = -0.1; s.castShadow = true; p.j[k + 'Hip'].add(s);
    const kneeSkin = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.07, 0.09, 20), p.M.skin); kneeSkin.position.y = -0.4; p.j[k + 'Hip'].add(kneeSkin);
  }
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.175, 0.17, 0.09, 32), m); top.scale.set(1.13, 1, 0.68); top.position.y = -0.11; p.j.spine.add(top);
  if (number) {
    const t = canvasTex(128, 128, (g, w, h) => { g.clearRect(0, 0, w, h); g.fillStyle = kit.num; g.font = '900 96px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(number, w / 2, h / 2 + 4); });
    const n = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.17), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false }));
    n.position.set(0, 0.17, -0.142); n.rotation.y = Math.PI; p.j.chest.add(n);
  }
  return p;
}
// running cycle (ph radians, k 0..1 strength); facing +z
export function runPose(ph, k = 1, lean = 0.25) {
  const s = Math.sin(ph), c = Math.cos(ph);
  return {
    spine: [lean * k, 0, 0], chest: [0.05 * k, s * 0.12 * k, 0], neck: [-lean * 0.6 * k, 0, 0],
    lHip: [-0.85 * s * k, 0, 0.04], rHip: [0.85 * s * k, 0, -0.04],
    lKn: [(0.25 + 0.9 * Math.max(0, c)) * k, 0, 0], rKn: [(0.25 + 0.9 * Math.max(0, -c)) * k, 0, 0],
    lSh: [0.9 * s * k, 0, 0.18], rSh: [-0.9 * s * k, 0, -0.18], lEl: [-1.4 * k, 0, 0], rEl: [-1.4 * k, 0, 0],
    drop: -0.05 * k + Math.abs(c) * 0.03 * k,
  };
}

// ---------- stadium ----------
let _pitch = null;
export function pitchTex() {
  if (_pitch) return _pitch;
  _pitch = canvasTex(2048, 1324, (g, w, h) => {
    const s = w / 115;                                     // 115 x 74 m incl. run-off
    for (let i = 0; i < 22; i++) { g.fillStyle = i % 2 ? '#2f9a3e' : '#38aa47'; g.fillRect(i * w / 22, 0, w / 22 + 1, h); }
    const r = rng(5); for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '0,40,0'},${0.03 + r() * 0.04})`; g.fillRect(r() * w, r() * h, 2, 5); }
    g.strokeStyle = 'rgba(255,255,255,0.92)'; g.lineWidth = 0.14 * s;
    const X = x => (x + 5) * s, Y = y => (y + 3) * s;
    g.strokeRect(X(0), Y(0), 105 * s, 68 * s);
    g.beginPath(); g.moveTo(X(52.5), Y(0)); g.lineTo(X(52.5), Y(68)); g.stroke();
    g.beginPath(); g.arc(X(52.5), Y(34), 9.15 * s, 0, 7); g.stroke();
    for (const side of [0, 1]) {
      const x0 = side ? X(105 - 16.5) : X(0), x1 = side ? X(105 - 5.5) : X(0);
      g.strokeRect(x0, Y(34 - 20.16), 16.5 * s, 40.32 * s); g.strokeRect(x1, Y(34 - 9.16), 5.5 * s, 18.32 * s);
      g.beginPath(); g.arc(side ? X(94) : X(11), Y(34), 9.15 * s, side ? Math.PI * 0.7 : -Math.PI * 0.3, side ? Math.PI * 1.3 : Math.PI * 0.3); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(side ? X(94) : X(11), Y(34), 0.3 * s, 0, 7); g.fill();
    }
    g.fillStyle = '#fff'; g.beginPath(); g.arc(X(52.5), Y(34), 0.3 * s, 0, 7); g.fill();
  });
  return _pitch;
}
// pitch centred on origin: x along length (-52.5..52.5), z across (-34..34). y = 0
export function pitch(scene) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(115, 74), new THREE.MeshStandardMaterial({ map: pitchTex(), roughness: 0.9 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true; scene.add(m); return m;
}
let _crowd = null;
function crowdTex() {
  if (_crowd) return _crowd;
  const r = rng(12);
  _crowd = canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#10141f'; g.fillRect(0, 0, w, h);
    const cols = ['#d8232a', '#ffffff', '#1d5fd6', '#f5c400', '#e0e0e0', '#d8232a', '#2b2b2b', '#ff8a3d'];
    for (let y = 6; y < h; y += 9) for (let x = (y % 18) / 2; x < w; x += 8) {
      g.fillStyle = cols[(r() * cols.length) | 0]; g.globalAlpha = 0.55 + r() * 0.45; g.beginPath(); g.arc(x + r() * 2, y + r() * 2, 2.6, 0, 7); g.fill();
      g.fillStyle = '#e8b89a'; g.globalAlpha = 0.6; g.beginPath(); g.arc(x + r() * 2, y - 3.5, 1.8, 0, 7); g.fill();
    }
    g.globalAlpha = 1;
  }, [8, 1]);
  return _crowd;
}
// stands all round + LED boards + floodlight glows; returns {boards, flash(k)}
export function stadium(scene, { board = 'AH FOOTBALL', home = 0xd8232a } = {}) {
  const g = new THREE.Group(); scene.add(g);
  const crowd = new THREE.MeshStandardMaterial({ map: crowdTex(), roughness: 1, emissive: 0xffffff, emissiveMap: crowdTex(), emissiveIntensity: 0.18 });
  const ring = (y0, rise, depth) => {
    for (const [ry, d, len] of [[0, 41, 130], [Math.PI, 41, 130], [Math.PI / 2, 60, 96], [-Math.PI / 2, 60, 96]]) {
      const side = new THREE.Group(); side.rotation.y = ry; g.add(side);
      const m = new THREE.Mesh(new THREE.PlaneGeometry(len, Math.hypot(depth, rise)), crowd);
      m.rotation.x = -Math.atan2(depth, rise); m.position.set(0, y0 + rise / 2, -d - depth / 2); side.add(m);
    }
  };
  ring(1.2, 22, 26);
  const boardTex = canvasTex(1024, 64, (c, w, h) => {
    const items = [[board, '#00e5ff'], ['LIVE', '#ff3b3b'], ['SUBSCRIBE', '#ffd400'], [board, '#ffffff']];
    let x = 0; c.fillStyle = '#05070d'; c.fillRect(0, 0, w, h); c.font = '900 40px sans-serif'; c.textBaseline = 'middle';
    while (x < w) for (const [s, col] of items) { c.fillStyle = col; c.fillText(s, x + 20, h / 2); x += c.measureText(s).width + 60; }
  }, [6, 1]);
  const boardMat = new THREE.MeshBasicMaterial({ map: boardTex, toneMapped: false });
  for (const [px, pz, ry, len] of [[0, -38, 0, 115], [0, 38, Math.PI, 115]]) {
    const b = new THREE.Mesh(new THREE.PlaneGeometry(len, 0.9), boardMat); b.position.set(px, 0.45, pz); b.rotation.y = ry; g.add(b);
  }
  const gt = glowTexture();
  const lights = [];
  for (const [x, z] of [[-60, -48], [60, -48], [-60, 48], [60, 48]]) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gt, color: 0xfff4dc, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
    s.scale.setScalar(26); s.position.set(x, 42, z); g.add(s); lights.push(s);
  }
  return { group: g, boardTex, lights };
}
export function nightSky(scene) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x02040c); u.mid.value.set(0x07142a); u.horizon.value.set(0x1a2f52); u.floorC.value.set(0x0a1a10);
  scene.environmentIntensity = 0.7;
  scene.userData.key.intensity = 2.0; scene.userData.key.color.set(0xfff2e0);
}

// ---------- ball ----------
let _ballT = null;
export function ball(r = 0.11) {
  _ballT = _ballT || canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = '#f7f7f7'; g.fillRect(0, 0, w, h);
    const R = rng(3);
    for (let i = 0; i < 14; i++) { const x = (i % 7) * w / 7 + (i > 6 ? w / 14 : 0), y = i > 6 ? h * 0.7 : h * 0.3; g.fillStyle = '#16161a'; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k / 5 * 6.283 - 1.57; g.lineTo(x + Math.cos(a) * 26, y + Math.sin(a) * 26 * 0.9); } g.fill(); }
    g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 2; for (let i = 0; i < 30; i++) { g.beginPath(); g.moveTo(R() * w, R() * h); g.lineTo(R() * w, R() * h); g.stroke(); }
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 40, 28), new THREE.MeshPhysicalMaterial({ map: _ballT, roughness: 0.35, clearcoat: 0.6 }));
  m.castShadow = true; return m;
}

// ---------- goal with a net that bulges ----------
export function goal() {
  const g = new THREE.Group();
  const post = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, emissive: 0xffffff, emissiveIntensity: 0.15 });
  const W = 7.32, Hh = 2.44, D = 2.0, R = 0.06;
  const cyl = (a, b) => { const v = b.clone().sub(a); const m = new THREE.Mesh(new THREE.CylinderGeometry(R, R, v.length(), 16), post); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize()); m.castShadow = true; g.add(m); };
  const P = (x, y, z) => new THREE.Vector3(x, y, z);
  cyl(P(-W / 2, 0, 0), P(-W / 2, Hh, 0)); cyl(P(W / 2, 0, 0), P(W / 2, Hh, 0)); cyl(P(-W / 2, Hh, 0), P(W / 2, Hh, 0));
  const netT = canvasTex(256, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 3; for (let i = 0; i <= w; i += 16) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); } }, [12, 4]);
  const netM = new THREE.MeshBasicMaterial({ map: netT, transparent: true, side: THREE.DoubleSide, depthWrite: false });
  const back = new THREE.PlaneGeometry(W, Hh, 40, 16); back.translate(0, Hh / 2, -D);
  const backM = new THREE.Mesh(back, netM); g.add(backM);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(W, D), netM); top.rotation.x = -Math.PI / 2; top.position.set(0, Hh, -D / 2); g.add(top);
  for (const s of [-1, 1]) { const sd = new THREE.Mesh(new THREE.PlaneGeometry(D, Hh), netM); sd.rotation.y = Math.PI / 2; sd.position.set(s * W / 2, Hh / 2, -D / 2); g.add(sd); }
  const base = back.attributes.position.array.slice();
  // bulge(x, y, k): push the back net out around (x, y)
  g.bulge = (bx, by, k) => {
    const p = back.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = base[i * 3], y = base[i * 3 + 1];
      const d = Math.exp(-((x - bx) ** 2 + (y - by) ** 2) / 1.2);
      p.setZ(i, base[i * 3 + 2] - d * k);
    }
    p.needsUpdate = true;
  };
  return g;
}

// ---------- text on a plane (labels in the 3D world) ----------
export function textPlane(text, { w = 2, h = 0.5, color = '#ffffff', bg = null, font = '900 80px sans-serif', px = 512 } = {}) {
  const t = canvasTex(px, Math.round(px * h / w), (c, W, H) => {
    c.clearRect(0, 0, W, H); if (bg) { c.fillStyle = bg; c.fillRect(0, 0, W, H); }
    c.fillStyle = color; c.font = font; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2 + 4);
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: false }));
  return m;
}
// a scoreboard / LED panel whose text can change every frame
export function ledPanel(w = 3, h = 1.2, px = 600) {
  const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, toneMapped: false }));
  let last = '';
  m.set = (lines, col = '#ffd400', bg = '#05070d') => {
    const key = JSON.stringify([lines, col]); if (key === last) return; last = key;
    const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, c.width, c.height);
    g.strokeStyle = '#22314f'; g.lineWidth = 10; g.strokeRect(5, 5, c.width - 10, c.height - 10);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    lines.forEach((ln, i) => { g.fillStyle = Array.isArray(col) ? col[i] : col; g.font = `900 ${ln[1]}px sans-serif`; g.fillText(ln[0], c.width / 2, c.height * (i + 1) / (lines.length + 1)); });
    t.needsUpdate = true;
  };
  return m;
}

// ---------- muscle insides ----------
// a bundle of muscle fibres along +z, each with glowing glycogen pellets; set(level, t) empties them
export function fibreBundle(n = 19, len = 3, seed = 4) {
  const r = rng(seed), g = new THREE.Group();
  const fibreMat = fleshMat({ transparent: true, opacity: 0.55, roughness: 0.25, depthWrite: false });
  const pellet = new THREE.SphereGeometry(0.035, 14, 10);
  const full = new THREE.Color(0x7dff4a), empty = new THREE.Color(0xff2a2a);
  const fibres = [];
  const pts = [[0, 0]]; for (let ring = 1; ring <= 2; ring++) for (let k = 0; k < ring * 6; k++) { const a = k / (ring * 6) * 6.283; pts.push([Math.cos(a) * ring * 0.26, Math.sin(a) * ring * 0.26]); }
  pts.slice(0, n).forEach(([x, y], i) => {
    const f = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.115, len, 28, 1, true), fibreMat); f.rotation.x = Math.PI / 2; f.position.set(x, y, 0); f.renderOrder = 2; g.add(f);
    const pm = new THREE.MeshStandardMaterial({ color: full, emissive: full, emissiveIntensity: 1.4, roughness: 0.3 });
    const m = new THREE.InstancedMesh(pellet, pm, 26); const M = new THREE.Matrix4();
    for (let k = 0; k < 26; k++) { M.makeTranslation(x + (r() - 0.5) * 0.12, y + (r() - 0.5) * 0.12, (k / 26 - 0.5) * len * 0.96); m.setMatrixAt(k, M); }
    g.add(m);
    fibres.push({ f, m, pm, drain: r(), x, y });
  });
  g.fibres = fibres;
  // level 1 = all full; 0.5 = half the fibres empty (red, dim)
  g.set = (level, t = 0) => {
    for (const F of fibres) {
      const e = F.drain > level ? 1 : 0;
      F.pm.color.copy(full).lerp(empty, e); F.pm.emissive.copy(full).lerp(empty, e);
      F.pm.emissiveIntensity = e ? 0.25 + 0.5 * Math.max(0, Math.sin(t * 12)) : 1.4 + 0.3 * Math.sin(t * 4 + F.x * 9);
      F.m.scale.setScalar(1); F.m.visible = true;
      F.m.count = e ? 3 : 26;
    }
  };
  g.set(1);
  return g;
}
// battery-style fuel gauge (vertical), set(level 0..1)
export function fuelGauge() {
  const g = new THREE.Group();
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 1.6, 40, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 0.0, transparent: true, opacity: 0.18, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false }));
  glass.position.y = 0.8; g.add(glass);
  const capM = new THREE.MeshStandardMaterial({ color: 0xdde3ea, metalness: 0.9, roughness: 0.25 });
  const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.08, 40), capM); g.add(c1);
  const c2 = c1.clone(); c2.position.y = 1.6; g.add(c2);
  const nub = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.1, 30), capM); nub.position.y = 1.69; g.add(nub);
  const fm = new THREE.MeshStandardMaterial({ color: 0x7dff4a, emissive: 0x7dff4a, emissiveIntensity: 0.55, roughness: 0.3 });
  const fill = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 1, 40), fm); g.add(fill);
  const G = new THREE.Color(0x7dff4a), Y = new THREE.Color(0xffd400), R = new THREE.Color(0xff2a2a);
  g.set = (k, t = 0) => {
    const h = Math.max(0.01, k * 1.52); fill.scale.y = h; fill.position.y = 0.04 + h / 2;
    const col = k > 0.6 ? G.clone() : k > 0.35 ? Y.clone().lerp(G, (k - 0.35) / 0.25) : R.clone().lerp(Y, k / 0.35);
    fm.color.copy(col); fm.emissive.copy(col); fm.emissiveIntensity = k < 0.55 ? 0.35 + 0.45 * Math.max(0, Math.sin(t * 10)) : 0.55;
  };
  g.set(1);
  return g;
}
// 2-litre water bottle with a level
export function bottle() {
  const g = new THREE.Group();
  const prof = [[0, 0], [0.09, 0], [0.1, 0.02], [0.1, 0.27], [0.085, 0.31], [0.04, 0.35], [0.035, 0.38], [0, 0.38]].map(([x, y]) => new THREE.Vector2(x, y));
  const shell = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), new THREE.MeshPhysicalMaterial({ color: 0xdff6ff, roughness: 0.05, transparent: true, opacity: 0.3, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide }));
  g.add(shell);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.035, 30), new THREE.MeshStandardMaterial({ color: 0x1d5fd6, roughness: 0.4 })); cap.position.y = 0.395; g.add(cap);
  const wm = new THREE.MeshPhysicalMaterial({ color: 0x3fc2ff, emissive: 0x0a6fb0, emissiveIntensity: 0.6, roughness: 0.1, transparent: true, opacity: 0.85 });
  const water = new THREE.Mesh(new THREE.CylinderGeometry(0.093, 0.093, 1, 40), wm); g.add(water);
  g.set = k => { const h = Math.max(0.002, k * 0.27); water.scale.y = h; water.position.y = 0.01 + h / 2; };
  g.set(1);
  return g;
}
// glowing brain (two lobes, folds), set(bright 0..1)
export function brain() {
  const g = new THREE.Group();
  const mat = new THREE.MeshPhysicalMaterial({ color: 0xff9ab8, emissive: 0xff5a8a, emissiveIntensity: 0.6, roughness: 0.35, clearcoat: 1 });
  for (const s of [-1, 1]) {
    const geo = new THREE.SphereGeometry(0.06, 48, 32), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(p, i); const n = 1 + 0.07 * Math.sin(v.x * 160 + v.y * 90) * Math.sin(v.z * 150 - v.y * 70); p.setXYZ(i, v.x * n * 0.85, v.y * n * 0.8, v.z * n * 1.15); }
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat); m.position.x = s * 0.042; g.add(m);
  }
  g.set = k => { mat.emissiveIntensity = 0.15 + 0.9 * k; mat.color.setRGB(0.5 + 0.5 * k, 0.45 + 0.15 * k, 0.55 + 0.2 * k); };
  return g;
}
