// The War This Week ep1 - three.js shots. ?shot=s_search|s_drone|s_mines|s_grid ; window.renderAt(t) renders time t (s)
import * as THREE from 'three';
const Q = new URLSearchParams(location.search); const SHOT = Q.get('shot') || 's_search';
const W = 1920, H = 1080; const stage = document.getElementById('stage');
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H); R.setPixelRatio(1); stage.appendChild(R.domElement);
R.toneMapping = THREE.ACESFilmicToneMapping; R.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(); const cam = new THREE.PerspectiveCamera(40, W / H, 0.1, 5000);
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)); const ez = x => { x = cl(x); return x * x * (3 - 2 * x); }; const eo = x => 1 - Math.pow(1 - cl(x), 3);
const eob = (x, k = 1.7) => { x = cl(x) - 1; return 1 + x * x * ((k + 1) * x + k); };
const lerp = (a, b, t) => a + (b - a) * t; const V = (x, y, z) => new THREE.Vector3(x, y, z);
// ---------- DOM labels projected from 3D
const labs = [];
function label(text, pos, t0, opts = {}) { const d = document.createElement('div'); d.className = 'lab'; d.innerHTML = text; if (opts.col) d.style.borderLeftColor = opts.col; stage.appendChild(d); labs.push({ d, pos, t0, t1: opts.t1 ?? 99, dx: opts.dx ?? 0, dy: opts.dy ?? 0, obj: opts.obj }); return d; }
function big(text, y, t0, t1, col = '#fff', kind = 'slam') { const d = document.createElement('div'); d.className = 'big'; d.style.top = y + 'px'; d.style.color = col; d.innerHTML = text; stage.appendChild(d); labs.push({ d, big: true, t0, t1, kind }); return d; }
function placeLabels(t) {
  for (const L of labs) {
    const u = t - L.t0, left = L.t1 - t; if (u < 0 || left < 0) { L.d.style.opacity = 0; continue; }
    const p = eob(u / 0.35), a = Math.min(1, u / 0.15) * Math.min(1, left / 0.2);
    if (L.big) { const s = L.kind === 'slam' ? 1.5 - 0.5 * p : 1; const dy = L.kind === 'rise' ? 50 * (1 - p) : 0; L.d.style.opacity = a; L.d.style.transform = `translateY(${dy}px) scale(${s})`; continue; }
    const w = (L.obj ? L.obj.localToWorld(L.pos.clone()) : L.pos.clone()).project(cam);
    const x = (w.x * 0.5 + 0.5) * W + L.dx - 140 * (1 - p), y = (-w.y * 0.5 + 0.5) * H + L.dy;
    L.d.style.left = x + 'px'; L.d.style.top = y + 'px'; L.d.style.opacity = a;
  }
}
// ---------- shared pieces
function terrainMesh(size, seg, amp, col, wire) {
  const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, amp * (Math.sin(x * 0.013) * Math.cos(z * 0.017) + 0.5 * Math.sin(x * 0.031 + z * 0.023) + 0.25 * Math.cos(x * 0.07 - z * 0.05))); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: col, roughness: 0.95, flatShading: false }));
  if (wire) { const wm = new THREE.LineSegments(new THREE.WireframeGeometry(g), new THREE.LineBasicMaterial({ color: wire, transparent: true, opacity: 0.35 })); wm.position.y = 0.05; m.add(wm); }
  return m;
}
function hAt(x, z, amp) { return amp * (Math.sin(x * 0.013) * Math.cos(z * 0.017) + 0.5 * Math.sin(x * 0.031 + z * 0.023) + 0.25 * Math.cos(x * 0.07 - z * 0.05)); }
function droneModel(col = 0x22262b, glow = 0xff3b30, s = 1) {
  const g = new THREE.Group(); const M = new THREE.MeshStandardMaterial({ color: col, roughness: 0.45, metalness: 0.3 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.7, 1.4), M); g.add(body);
  const bat = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.4, 1.0), M); bat.position.y = 0.55; g.add(bat);
  const camb = new THREE.Mesh(new THREE.SphereGeometry(0.35, 20, 14), new THREE.MeshStandardMaterial({ color: 0x0a0a0a, roughness: 0.2, metalness: 0.6 })); camb.position.set(1.3, -0.35, 0); g.add(camb);
  g.props = [];
  for (let k = 0; k < 4; k++) {
    const a = Math.PI / 4 + k * Math.PI / 2, ax = 2.4 * Math.cos(a), az = 2.4 * Math.sin(a);
    const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 2.4, 10), M); arm.rotation.z = Math.PI / 2; arm.rotation.y = -a; arm.position.set(ax / 2, 0, az / 2); g.add(arm);
    const mot = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.4, 16), new THREE.MeshStandardMaterial({ color: 0x555a60, metalness: 0.8, roughness: 0.3 })); mot.position.set(ax, 0.2, az); g.add(mot);
    const disc = new THREE.Mesh(new THREE.CircleGeometry(1.15, 32), new THREE.MeshBasicMaterial({ color: 0xaaaaaa, transparent: true, opacity: 0.18, side: THREE.DoubleSide })); disc.rotation.x = -Math.PI / 2; disc.position.set(ax, 0.45, az); g.add(disc);
    const bl = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.04, 0.18), new THREE.MeshStandardMaterial({ color: 0x111111 })); bl.position.set(ax, 0.47, az); g.add(bl); g.props.push(bl);
    const led = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 6), new THREE.MeshBasicMaterial({ color: k < 2 ? glow : 0x30ff60 })); led.position.set(ax, -0.15, az); g.add(led);
  }
  g.scale.setScalar(s); return g;
}
function cone(len, rad, col, op = 0.18) {
  const g = new THREE.ConeGeometry(rad, len, 40, 1, true); g.translate(0, -len / 2, 0);
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: op, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
}
function ring(r, col, w = 0.6) { const m = new THREE.Mesh(new THREE.RingGeometry(r - w, r, 48), new THREE.MeshBasicMaterial({ color: col, transparent: true, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; return m; }
function person(col = 0xffffff, h = 1.8) {
  const g = new THREE.Group(); const M = new THREE.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.5, roughness: 0.6 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.25 * h / 1.8, 0.75 * h / 1.8, 6, 12), M); b.position.y = 0.75 * h / 1.8; g.add(b);
  const hd = new THREE.Mesh(new THREE.SphereGeometry(0.16 * h / 1.8, 14, 10), M); hd.position.y = 1.55 * h / 1.8; g.add(hd); return g;
}
let update = t => {};
// =============== shots
if (SHOT === 's_search') {   // drones mow the zone; a man steps out; found in minutes
  scene.background = new THREE.Color(0x0b0f14); scene.fog = new THREE.Fog(0x0b0f14, 160, 520);
  scene.add(new THREE.HemisphereLight(0xbfd4ff, 0x202020, 1.6)); const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-100, 200, 80); scene.add(sun);
  const AMP = 4; const T = terrainMesh(600, 160, AMP, 0xc9d2dc, 0x4c6a88); scene.add(T);
  const drones = []; const paths = [[-90, -40], [0, 30], [80, -20]];
  for (let i = 0; i < 3; i++) { const d = droneModel(0x1a1d22, 0xff3b30, 1.6); const c = cone(46, 14, 0x9fe8ff, 0.16); d.add(c); d.cone = c; scene.add(d); drones.push(d); }
  const man = person(0x1b1f24, 3); man.position.set(18, hAt(18, 12, AMP), 12); scene.add(man);
  const hole = new THREE.Mesh(new THREE.BoxGeometry(5, 0.4, 4), new THREE.MeshStandardMaterial({ color: 0x15120f })); hole.position.set(18, hAt(18, 16, AMP) + 0.1, 16); scene.add(hole);
  const rg = ring(6, 0xff3b30, 0.9); scene.add(rg); rg.position.set(18, hAt(18, 12, AMP) + 0.4, 12);
  const timer = big('', 900, 0.4, 99, '#ffbe3c', 'rise'); timer.style.font = '72px Anton';
  const found = big('FOUND', 140, 99, 99, '#ff4b40', 'slam');
  label('SOMEONE STEPS OUTSIDE', V(18, 10, 12), 1.0, { dx: 260, dy: -60, t1: 2.9 });
  update = t => {
    const fT = 2.6;   // the moment a cone covers him
    for (let i = 0; i < 3; i++) {
      const d = drones[i]; const [x0, z0] = paths[i]; const ph = t * 0.35 + i * 0.7;
      let x = x0 + 50 * Math.sin(ph), z = z0 + 40 * Math.sin(ph * 2.0) * 0.5;
      if (i === 1) { const u = ez((t - 1.2) / 1.4); x = lerp(x, 18, u); z = lerp(z, 12, u); }
      d.position.set(x, 46 + 2 * Math.sin(t * 2 + i), z); d.rotation.y = -ph; d.props.forEach((p, k) => p.rotation.y = t * 60 * (k % 2 ? 1 : -1));
      d.cone.material.color.set(i === 1 && t > fT ? 0xff4b40 : 0x9fe8ff);
    }
    man.position.y = hAt(18, 12, AMP) + 0.2 * ez(t / 0.6);
    rg.visible = t > fT; rg.scale.setScalar(1 + 0.25 * Math.sin(t * 10)); found.style.display = t > fT ? 'block' : 'none'; labs.find(l => l.d === found).t0 = fT;
    const secs = Math.min(t, fT) * 70; timer.innerHTML = `TIME IN THE OPEN&nbsp; ${String(Math.floor(secs / 60)).padStart(2, '0')}:${String(Math.floor(secs % 60)).padStart(2, '0')}`;
    const u = ez(t / 4); cam.position.set(lerp(-60, -10, u), lerp(120, 70, u), lerp(140, 85, u)); cam.lookAt(lerp(0, 16, u), 0, lerp(0, 11, u));
  };
} else if (SHOT === 's_drone') {   // the drone: built to find and strike -> now it leads
  scene.background = new THREE.Color(0x05080c); scene.add(new THREE.HemisphereLight(0x9ec8ff, 0x101010, 1.2));
  const key = new THREE.DirectionalLight(0xffffff, 2.4); key.position.set(30, 40, 20); scene.add(key); const rim = new THREE.DirectionalLight(0x6fd0ff, 2.0); rim.position.set(-40, 10, -30); scene.add(rim);
  const d = droneModel(0x2a2f36, 0xff3b30, 4); scene.add(d);
  d.traverse(o => { if (o.isMesh && o.geometry.type !== 'CircleGeometry') { const e = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 25), new THREE.LineBasicMaterial({ color: 0x7fe0ff, transparent: true, opacity: 0.8 })); o.add(e); } });
  const grid = new THREE.GridHelper(400, 40, 0x1f6f8f, 0x12323f); grid.position.y = -9; scene.add(grid);
  const scan = new THREE.Mesh(new THREE.PlaneGeometry(60, 0.6), new THREE.MeshBasicMaterial({ color: 0x6fe0ff, transparent: true, opacity: 0.6, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })); scan.rotation.x = -Math.PI / 2; /* no scan bar */
  const l1 = label('BUILT TO: <b>FIND</b>', V(0, 0, 0), 0.4, { obj: d, dx: 780, dy: -40 });
  const l2 = label('BUILT TO: <b>STRIKE</b>', V(0, 0, 0), 0.9, { obj: d, dx: 780, dy: 50 });
  const l3 = big('NOW IT LEADS', 860, 99, 99, '#7dffa8', 'slam');
  update = t => {
    d.rotation.y = 0.6 + t * 0.35; d.position.y = Math.sin(t * 2) * 0.6; d.props.forEach((p, k) => p.rotation.y = t * 50 * (k % 2 ? 1 : -1));
    if (t > 1.6) { l1.classList.add('strike'); l2.classList.add('strike'); }
    labs.find(l => l.d === l3).t0 = 1.8;
    const u = ez(t / 3.2); cam.position.set(lerp(26, 18, u), lerp(18, 13, u), lerp(30, 22, u)); cam.lookAt(3.5, 1.0, 0);
  };
} else if (SHOT === 's_mines') {   // x-ray of the ground: mines under the snow, the path weaves between them
  scene.background = new THREE.Color(0x0a0d12); scene.add(new THREE.HemisphereLight(0xdfe8ff, 0x202020, 1.4)); const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-30, 60, 40); scene.add(sun);
  const L = 80, D = 40;
  const snow = new THREE.Mesh(new THREE.BoxGeometry(L, 1.2, D), new THREE.MeshStandardMaterial({ color: 0xe8eef4, roughness: 0.9, transparent: true, opacity: 0.55 })); snow.position.y = -0.6; scene.add(snow);
  const earth = new THREE.Mesh(new THREE.BoxGeometry(L, 8, D), new THREE.MeshStandardMaterial({ color: 0x8a6a4c, roughness: 1, transparent: true, opacity: 0.5 })); earth.position.y = -5.2; scene.add(earth);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(L, 9.2, D)), new THREE.LineBasicMaterial({ color: 0x8fb8d8 })); edges.position.y = -4.6; scene.add(edges);
  const mines = []; const MM = new THREE.MeshStandardMaterial({ color: 0x3a4a2a, emissive: 0xff2a20, emissiveIntensity: 0.0, metalness: 0.4, roughness: 0.5 });
  const spots = [[-28, 8], [-20, -6], [-12, 10], [-6, -10], [2, 4], [8, -12], [14, 9], [20, -4], [28, 10], [-30, -12], [24, 14], [-2, 14], [6, -2]];
  for (const [x, z] of spots) { const m = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.0, 0.5, 24), MM.clone()); m.position.set(x, -1.7, z); scene.add(m); const r = ring(2.4, 0xff3b30, 0.25); r.position.set(x, 0.05, z); r.material.opacity = 0; scene.add(r); m.r = r; mines.push(m); }
  const path = [[-40, -1], [-30, 1], [-24, 2], [-16, 0], [-10, 2], [-2, -4], [4, -6], [10, 1], [18, 3], [26, -1], [40, 0]].map(([x, z]) => V(x, 0.1, z));
  const curve = new THREE.CatmullRomCurve3(path); const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 200, 0.25, 8), new THREE.MeshBasicMaterial({ color: 0x7dffa8 })); scene.add(tube);
  tube.geometry.setDrawRange(0, 0);
  const walkers = []; for (let k = 0; k < 4; k++) { const p = person(0x22262b, 1.9); scene.add(p); walkers.push(p); }
  const dr = droneModel(0x22262b, 0xff3b30, 0.6); scene.add(dr);
  label('MINES UNDER THE SNOW', V(-20, -1.7, -6), 1.2, { dx: -40, dy: 110, col: '#ff4b40' });
  label('ONE SAFE WAY THROUGH', V(10, 0.3, 1), 2.4, { dx: 40, dy: -120, col: '#7dffa8' });
  update = t => {
    const ux = cl(t / 3.6); const n = Math.floor(ux * tube.geometry.index.count / 3) * 3; tube.geometry.setDrawRange(0, n);
    mines.forEach((m, i) => { const a = cl((t - 0.5 - i * 0.07) / 0.3); m.material.emissiveIntensity = a * (0.6 + 0.4 * Math.sin(t * 6 + i)); m.r.material.opacity = a * 0.8; });
    for (let k = 0; k < 4; k++) { const s = cl(ux * 0.95 - 0.05 - k * 0.04); const p = curve.getPoint(s); walkers[k].position.copy(p); walkers[k].visible = ux > 0.08 + k * 0.04; }
    const pd = curve.getPoint(cl(ux * 0.95 + 0.02)); dr.position.set(pd.x, 3.2 + 0.2 * Math.sin(t * 3), pd.z); dr.props.forEach((p, k) => p.rotation.y = t * 60 * (k % 2 ? 1 : -1));
    const u = ez(t / 4); cam.position.set(lerp(-46, -30, u), lerp(26, 20, u), lerp(52, 44, u)); cam.lookAt(lerp(-12, 2, u), -2, 0);
  };
} else if (SHOT === 's_grid') {   // machines watch every metre: night grid, dozens of drones, crane out
  scene.background = new THREE.Color(0x03060b); scene.fog = new THREE.FogExp2(0x03060b, 0.0011);
  scene.add(new THREE.HemisphereLight(0x8ab0e0, 0x000000, 2.2));
  const AMP = 6; const T = terrainMesh(1200, 200, AMP, 0x1a2a3c, 0x5ab0ff); T.children[0].material.opacity = 0.7; scene.add(T);
  const ds = [];
  for (let i = 0; i < 46; i++) { const d = droneModel(0x8a96a6, 0xff3b30, 2.0); const c = cone(52, 12, i % 5 === 0 ? 0xff5a4a : 0x6fd0ff, 0.26); d.add(c); scene.add(d);
    d.o = [(Math.random() - 0.5) * 700, (Math.random() - 0.5) * 700, Math.random() * 6, 30 + Math.random() * 40]; ds.push(d); }
  const t1 = big('EVERY METRE', 120, 0.6, 99, '#ffffff', 'slam'); t1.style.fontSize = '120px';
  update = t => {
    for (const d of ds) { const [x0, z0, ph, r] = d.o; d.position.set(x0 + r * Math.sin(t * 0.3 + ph), 52, z0 + r * Math.cos(t * 0.27 + ph)); d.rotation.y = t * 0.3 + ph; d.props.forEach((p, k) => p.rotation.y = t * 60 * (k % 2 ? 1 : -1)); }
    const u = ez(t / 4.5); cam.position.set(lerp(0, 40, u), lerp(70, 340, u), lerp(120, 420, u)); cam.lookAt(0, 0, lerp(0, -60, u));
  };
}
window.renderAt = t => { update(t); R.render(scene, cam); placeLabels(t); };
window.ready = true;
