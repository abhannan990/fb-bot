// Props for "That Tiny Hole in Your Pen Cap Could Save Your Life" (Factory Inside 3D)
import * as THREE from 'three';
import { rng } from './textures.js';

export const steelM = () => new THREE.MeshPhysicalMaterial({ color: 0xd9e0e8, metalness: 1, roughness: 0.25 });
const capBlue = 0x1f4fd8;

function canvasTex(w, h, draw) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// pen cap (length ~0.055*s along +y, origin at the open end). hole through the top. chew(k) squashes the tip
export function penCap(s = 1, col = capBlue) {
  const g = new THREE.Group(); const R = 0.0055 * s, L = 0.055 * s;
  const mat = new THREE.MeshPhysicalMaterial({ color: col, roughness: 0.25, clearcoat: 0.8 });
  const pts = [[R * 0.85, 0], [R, L * 0.04], [R, L * 0.78], [R * 0.92, L * 0.92], [R * 0.55, L], [R * 0.32, L]].map(p => new THREE.Vector2(p[0], p[1]));
  const shell = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), mat); shell.material.side = THREE.DoubleSide; g.add(shell);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(R * 0.32, 24), new THREE.MeshBasicMaterial({ color: 0x050510 })); hole.rotation.x = -Math.PI / 2; hole.position.y = L - 0.0002 * s; g.add(hole);
  const clip = new THREE.Mesh(new THREE.BoxGeometry(R * 0.5, L * 0.75, R * 0.35), mat); clip.position.set(0, L * 0.52, R * 1.35); g.add(clip);
  const nub = new THREE.Mesh(new THREE.SphereGeometry(R * 0.35, 12, 8), mat); nub.position.set(0, L * 0.16, R * 1.3); g.add(nub);
  const bite = new THREE.Group(); g.add(bite);    // chew marks
  for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(R * 0.5, L * 0.02, R * 0.05), new THREE.MeshStandardMaterial({ color: 0x173a9a })); m.position.set((i - 2) * R * 0.35, L * (0.06 + 0.03 * (i % 2)), R * 1.0); bite.add(m); }
  g.chewed = (k) => { bite.visible = k > 0.1; };
  g.chewed(0);
  g.L = L; g.R = R; g.hole = hole; g.mat = mat;
  return g;
}

// clear hexagonal pen with blue ink tube + side air hole. origin at the tip end (writing tip at y=0, barrel along +y)
export function pen(s = 1) {
  const g = new THREE.Group(); const L = 0.13 * s, R = 0.0045 * s;
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(R, R, L * 0.82, 6), new THREE.MeshPhysicalMaterial({ color: 0xeaf6ff, transparent: true, opacity: 0.35, roughness: 0.05, clearcoat: 1, depthWrite: false }));
  barrel.position.y = L * 0.18 + L * 0.41; g.add(barrel);
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.95, R * 0.25, L * 0.13, 6), barrel.material); cone.position.y = L * 0.115; g.add(cone);
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.25, R * 0.1, L * 0.05, 16), steelM()); tip.position.y = L * 0.025; g.add(tip);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(R * 0.12, 12, 8), steelM()); g.add(ball);
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.32, R * 0.32, L * 0.8, 16), new THREE.MeshPhysicalMaterial({ color: 0xf6f6f6, transparent: true, opacity: 0.55, roughness: 0.1 })); tube.position.y = L * 0.58; g.add(tube);
  const ink = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.28, R * 0.28, 1, 16), new THREE.MeshPhysicalMaterial({ color: capBlue, roughness: 0.2, emissive: 0x0a1a60, emissiveIntensity: 0.4 })); g.add(ink);
  const plug = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.85, R * 0.85, L * 0.04, 16), new THREE.MeshPhysicalMaterial({ color: capBlue, roughness: 0.3 })); plug.position.y = L * 0.99; g.add(plug);
  const side = new THREE.Mesh(new THREE.CircleGeometry(R * 0.22, 16), new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.DoubleSide })); side.position.set(0, L * 0.5, R * 0.87); g.add(side);
  g.inkLevel = (k) => { const h = L * 0.8 * Math.max(0.02, k); ink.scale.y = h; ink.position.y = L * 0.18 + h / 2; };
  g.inkLevel(0.7);
  g.L = L; g.R = R; g.side = side;
  return g;
}

// classroom: wall with a chalkboard, desk. returns { desk, board }
export function classroom(scene) {
  const g = new THREE.Group(); scene.add(g);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 4), new THREE.MeshStandardMaterial({ color: 0xf1dfc0, roughness: 0.9 })); wall.position.set(0, 2, -1.6); g.add(wall);
  const boardTex = canvasTex(1024, 512, (c, W, H) => { c.fillStyle = '#1f4a3a'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 6; c.font = '600 80px sans-serif'; c.fillStyle = 'rgba(255,255,255,0.9)'; c.fillText('7 x 8 = ?', 80, 170); c.fillText('SCIENCE TEST', 80, 330); c.beginPath(); c.moveTo(80, 380); c.lineTo(600, 380); c.stroke(); });
  const board = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.2), new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.85 })); board.position.set(0, 1.75, -1.59); g.add(board);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(2.5, 1.3, 0.03), new THREE.MeshStandardMaterial({ color: 0x8a5a2c })); frame.position.set(0, 1.75, -1.62); g.add(frame);
  const wood = new THREE.MeshStandardMaterial({ color: 0xc9884a, roughness: 0.55 });
  const desk = new THREE.Group(); desk.position.set(0, 0, 0.35); g.add(desk);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.035, 0.5), wood); top.position.y = 0.72; top.castShadow = top.receiveShadow = true; desk.add(top);
  for (const [x, z] of [[-0.45, -0.2], [0.45, -0.2], [-0.45, 0.2], [0.45, 0.2]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.72, 0.035), steelM()); l.position.set(x, 0.36, z); desk.add(l); }
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), new THREE.MeshStandardMaterial({ map: canvasTex(256, 340, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.strokeStyle = '#9ab8e8'; c.lineWidth = 2; for (let y = 40; y < H; y += 22) { c.beginPath(); c.moveTo(10, y); c.lineTo(W - 10, y); c.stroke(); } c.fillStyle = '#1f4fd8'; c.font = '600 20px sans-serif'; c.fillText('1. ...', 20, 60); }), roughness: 0.9 })); paper.rotation.x = -Math.PI / 2; paper.position.set(-0.15, 0.739, 0.05); desk.add(paper);
  return { g, desk, board, deskY: 0.74 };
}

// x-ray windpipe: trachea down to a split into two bronchi. glass-pink. update(t, block 0..1, holeFlow 0..1)
export function windpipe(xrayMat, scale = 1) {
  const g = new THREE.Group(); g.scale.setScalar(scale);
  const pts = [new THREE.Vector3(0, 0.9, 0), new THREE.Vector3(0, 0.55, 0.01), new THREE.Vector3(0, 0.25, 0), new THREE.Vector3(0, 0.05, 0)];
  const curve = new THREE.CatmullRomCurve3(pts);
  const tr = new THREE.Mesh(new THREE.TubeGeometry(curve, 60, 0.07, 32, false), xrayMat(0xff7a9a, 0.06, 0.9)); g.add(tr);
  const ringsM = new THREE.MeshBasicMaterial({ color: 0xffc0d0, transparent: true, opacity: 0.35, depthWrite: false });
  for (let i = 0; i < 10; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.072, 0.006, 8, 40), ringsM); r.rotation.x = Math.PI / 2; r.position.y = 0.1 + i * 0.08; g.add(r); }
  const bronch = [-1, 1].map(s => { const c = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.07, 0), new THREE.Vector3(s * 0.12, -0.08, 0), new THREE.Vector3(s * 0.28, -0.3, 0)]); const m = new THREE.Mesh(new THREE.TubeGeometry(c, 30, 0.045, 24, false), xrayMat(0xff7a9a, 0.06, 0.9)); g.add(m); return c; });
  // lungs (soft glowing blobs)
  const lungM = xrayMat(0xff4d7a, 0.05, 0.6);
  const lungs = [-1, 1].map(s => { const l = new THREE.Mesh(new THREE.SphereGeometry(0.28, 32, 24), lungM); l.scale.set(0.75, 1.15, 0.6); l.position.set(s * 0.36, -0.45, 0); g.add(l); return l; });
  // air particles
  const N = 70, airM = new THREE.MeshBasicMaterial({ color: 0x7fd8ff, toneMapped: false });
  const air = []; const R = rng(4);
  for (let i = 0; i < N; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), airM); g.add(m); air.push([m, R(), (R() - 0.5) * 0.08, (R() - 0.5) * 0.08, R() < 0.5 ? 0 : 1]); }
  g.update = (t, block = 0, hole = 0, capY = 0.4) => {
    lungs.forEach(l => { const b = 1 + 0.06 * Math.sin(t * 3) * (1 - block * (1 - hole * 0.7)); l.scale.set(0.75 * b, 1.15 * b, 0.6 * b); });
    air.forEach(([m, ph, ox, oz, side]) => {
      const u = (t * 0.45 + ph) % 1;                    // 0 at the mouth (top) .. 1 deep in the lungs
      let y = 0.9 - u * 1.2, x = ox, z = oz, vis = true;
      if (block > 0.5) {
        const through = hole > 0.3 && Math.abs(ox) < 0.025 && Math.abs(oz) < 0.03;   // only the central stream fits through the hole
        if (!through && y < capY + 0.05) { y = capY + 0.05 + (u * 7 % 1) * 0.04; vis = R() < 0.7; }
        if (through && Math.abs(y - capY) < 0.06) { x *= 0.3; z *= 0.3; }
      }
      if (y < 0.06) { const c = bronch[side]; const p = c.getPoint(Math.min(1, (0.06 - y) / 0.4)); x += p.x; y = p.y; }
      m.position.set(x, y, z); m.visible = vis;
    });
  };
  return g;
}

// rule book cover "ISO 11540"
export function ruleBook() {
  const g = new THREE.Group();
  const tex = canvasTex(512, 680, (c, W, H) => { c.fillStyle = '#123a7a'; c.fillRect(0, 0, W, H); c.fillStyle = '#ffd21a'; c.fillRect(0, 90, W, 12); c.fillStyle = '#fff'; c.font = '900 92px sans-serif'; c.textAlign = 'center'; c.fillText('ISO', W / 2, 260); c.fillText('11540', W / 2, 370); c.font = '700 40px sans-serif'; c.fillText('PEN CAP SAFETY', W / 2, 480); c.font = '600 30px sans-serif'; c.fillText('INTERNATIONAL STANDARD', W / 2, 560); });
  const side = new THREE.MeshStandardMaterial({ color: 0xf4f0e6 }), cover = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.6 }), back = new THREE.MeshStandardMaterial({ color: 0x123a7a });
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.4, 0.04), [side, back, side, side, cover, back]); b.castShadow = true; g.add(b);
  return g;
}

// big round wall clock: set(minutes)
export function wallClock(r = 0.2) {
  const g = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshStandardMaterial({ map: canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill(); c.fillStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(128 + Math.sin(a) * 100 - 4, 128 - Math.cos(a) * 100 - 10, 8, 20); } }) })); g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.08, 12, 48), new THREE.MeshPhysicalMaterial({ color: 0xe4002b, roughness: 0.3 })); g.add(rim);
  const hm = new THREE.MeshStandardMaterial({ color: 0x111111 });
  const hour = new THREE.Mesh(new THREE.BoxGeometry(r * 0.08, r * 0.5, 0.004), hm); hour.geometry.translate(0, r * 0.22, 0); hour.position.z = 0.004; g.add(hour);
  const min = new THREE.Mesh(new THREE.BoxGeometry(r * 0.05, r * 0.78, 0.004), hm); min.geometry.translate(0, r * 0.36, 0); min.position.z = 0.008; g.add(min);
  const sec = new THREE.Mesh(new THREE.BoxGeometry(r * 0.02, r * 0.85, 0.003), new THREE.MeshBasicMaterial({ color: 0xe4002b })); sec.geometry.translate(0, r * 0.38, 0); sec.position.z = 0.011; g.add(sec);
  g.set = (minutes) => { min.rotation.z = -minutes / 60 * Math.PI * 2; hour.rotation.z = -minutes / 720 * Math.PI * 2 - 1; sec.rotation.z = -minutes * Math.PI * 2; };
  return g;
}
