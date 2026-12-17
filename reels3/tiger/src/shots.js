// "How the Tiger Tank Actually Worked" — Military long video (16:9). Storyboard: one key frame per chapter (t = i + 0.5).
import * as THREE from 'three';
import { preload, model, info, meshes, xray, xrayMat, armourMat, glow, toonGlow, splitTurret, ground, setSky, smoke, flare, sparks, snowfall, tags, proj, noiseTex, glowTex } from './kit.js';
const Q = new URLSearchParams(location.search);
export async function init() {
  const names = (Q.get('names') || 'tiger,kv1,t34,sherman2,pz4,churchill,shell').split(',');
  await preload(names);
  if (Q.has('tdump')) { const t = tiger(); const b = new THREE.Box3(); t.traverse(m => { if (m.isMesh && !m.name.includes('turret')) b.expandByObject(m); }); const tb = new THREE.Box3().setFromObject(t.userData.turret); console.warn('TDUMP hull ' + JSON.stringify([b.min, b.max]) + ' pivot ' + JSON.stringify(t.userData.turret.position) + ' turret ' + JSON.stringify([tb.min, tb.max])); }
  if (Q.has('dump')) for (const n of names) console.warn('MESHES ' + n + ' ' + JSON.stringify(meshes(n)));
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cam = (W, H, fov = 32) => new THREE.PerspectiveCamera(fov, W / H, 0.05, 600);
function look(c, p, t) { c.position.copy(p); c.lookAt(t); c.updateMatrixWorld(true); c.updateProjectionMatrix(); }
function tiger(opts) { const o = model('tiger', opts); const tur = splitTurret(o); o.userData.turret = tur; return o; }
const big = (t, s = '') => `<div style="position:absolute;left:0;right:0;top:${s || 40}%;text-align:center;font:400 112px/1 Anton,sans-serif;color:#fff;letter-spacing:2px;text-shadow:0 6px 30px rgba(0,0,0,.8)">${t}</div>`;

// mannequin for X-ray crew diagrams (seated)
function seated(color) {
  const g = new THREE.Group(), m = toonGlow(color, 0.95);
  const add = (geo, x, y, z, rx = 0, rz = 0) => { const k = new THREE.Mesh(geo, m); k.position.set(x, y, z); k.rotation.set(rx, 0, rz); g.add(k); };
  add(new THREE.SphereGeometry(0.11, 20, 14), 0.02, 0.92, 0);
  add(new THREE.CapsuleGeometry(0.14, 0.34, 6, 12), 0, 0.6, 0);
  add(new THREE.CapsuleGeometry(0.07, 0.36, 4, 8), 0.2, 0.33, 0.1, 0, Math.PI / 2);
  add(new THREE.CapsuleGeometry(0.07, 0.36, 4, 8), 0.2, 0.33, -0.1, 0, Math.PI / 2);
  add(new THREE.CapsuleGeometry(0.06, 0.34, 4, 8), 0.4, 0.13, 0.1);
  add(new THREE.CapsuleGeometry(0.06, 0.34, 4, 8), 0.4, 0.13, -0.1);
  add(new THREE.CapsuleGeometry(0.05, 0.28, 4, 8), 0.18, 0.62, 0.17, 0, 1.1);
  add(new THREE.CapsuleGeometry(0.05, 0.28, 4, 8), 0.18, 0.62, -0.17, 0, 1.1);
  return g;
}
function grid(scene, color = 0x1d3550) { const g = new THREE.GridHelper(80, 80, color, color); g.material.transparent = true; g.material.opacity = 0.5; scene.add(g); return g; }
function darkStudio(makeStage, { top = 0x05080d, horizon = 0x0f1a26 } = {}) {
  const scene = makeStage({ shadowSize: 8, sun: 0.4 }); setSky(scene, top, top, horizon, top);
  scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.15; }); scene.environmentIntensity = 0.25; return scene;
}

const SB = [];
// 1 COLD OPEN — night field, Tiger rolls out of smoke, a Sherman round sparks off its front, the 88 fires back
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 10, sun: 0.5, sunDir: [-6, 8, -4] });
  setSky(scene, 0x03060c, 0x0a1422, 0x2a2a35, 0x0b0d10); scene.fog = new THREE.FogExp2(0x161820, 0.012);
  { const rim = new THREE.DirectionalLight(0x9ab8ff, 2.2); rim.position.set(-8, 6, -10); scene.add(rim); }
  scene.children.forEach(o => { if (o.isHemisphereLight) { o.color.set(0x6f86b0); o.intensity = 0.7; } if (o.isDirectionalLight) { o.color.set(0x8aa4ff); o.intensity = 1.4; } });
  scene.environmentIntensity = 0.5;
  ground(scene, '#2a2b25', '#3b3a2e', { rep: 30 });
  const t = tiger(); t.rotation.y = 0.45; scene.add(t); t.userData.turret.rotation.y = -0.12;
  smoke(scene, [-4, 0, -1], { n: 40, r: 5, h: 3, size: 7, color: 0x5a5a62, op: 0.55 });
  smoke(scene, [3, 0, 6], { n: 12, r: 4, h: 1.5, size: 4, color: 0x303038, op: 0.5, seed: 7 });
  // muzzle flash of the 88 and a Sherman round sparking off the front plate
  const tip = V(5.35, 2.3, 0).applyAxisAngle(V(0, 1, 0), 0.33);
  const fd = V(1, 0, 0).applyAxisAngle(V(0, 1, 0), 0.33);
  const mf = flare(scene, tip.clone().addScaledVector(fd, 0.9).toArray(), 0xffa040, 1, 8); mf.scale.set(4.2, 1.3, 1);
  const core = flare(scene, tip.clone().addScaledVector(fd, 0.3).toArray(), 0xfff2d0, 1, 0); core.scale.set(1.4, 0.8, 1);
  for (const sd of [-1, 1]) { const side = flare(scene, tip.clone().addScaledVector(fd, 0.15).toArray(), 0xff8a30, 1, 0); side.scale.set(0.7, 2.2, 1); side.material.rotation = sd * 0.5; }
  smoke(scene, tip.clone().addScaledVector(fd, 1.8).toArray(), { n: 10, r: 0.9, h: 0.6, size: 1.6, color: 0x8a8070, op: 0.45, seed: 11 });
  const hit = V(3.1, 1.3, 0.55).applyAxisAngle(V(0, 1, 0), 0.45); sparks(scene, hit.toArray(), [0.7, 0.5, 1.0], { n: 70, len: 1.6 });
  flare(scene, hit.toArray(), 0xffd890, 0.7, 4);
  const fire = new THREE.PointLight(0xff7a30, 60, 30, 1.6); fire.position.set(-5, 2.5, 6); scene.add(fire);
  const c = cam(W, H, 30);
  return { scene, camera: c, update(lt) { look(c, V(8.0, 1.0, 12.5), V(0.6, 1.5, 0)); return { exposure: 1.35, bloom: 0.55 }; } };
});
// 2 WHY IT WAS BUILT — 1941 snow: a German shell bounces off a KV-1, a T-34 races past
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 12, sun: 1.2, sunDir: [-4, 7, 6] });
  setSky(scene, 0x7d8896, 0xa7b0bb, 0xd6dbe0, 0xdfe3e8); scene.fog = new THREE.FogExp2(0xcfd5dc, 0.012);
  ground(scene, '#e9edf1', '#c9d0d8', { rep: 24 });
  const kv = model('kv1'); kv.rotation.y = 0.5; scene.add(kv);
  const t34 = model('t34'); t34.position.set(-7, 0, -3); t34.rotation.y = 0.35; scene.add(t34);
  smoke(scene, [-10.5, 0, -4.2], { n: 14, r: 3, h: 1.2, size: 3.5, color: 0xf2f4f7, op: 0.5, seed: 5 });   // snow spray behind the T-34
  sparks(scene, [2.6, 1.55, 1.25], [0.8, 0.4, 1.0], { n: 80, len: 1.8 }); flare(scene, [2.6, 1.55, 1.25], 0xffd090, 1.3, 20);
  snowfall(scene, [3, 0, 3], { n: 3000, r: 14, h: 9, size: 0.05 });
  const c = cam(W, H, 30);
  return { scene, camera: c, update() { look(c, V(11, 1.4, 9.5), V(-2.0, 1.2, -1)); return { exposure: 0.95, bloom: 0.5, gfx: `<div class="tg box" style="left:60px;top:60px;--c:#d33"><b>1941</b>SHELLS BOUNCE OFF THE KV-1</div>` }; } };
});
// 3 THE ARMOUR — X-ray hull, coloured plates with thickness
SB.push(({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); grid(scene);
  const t = tiger(); scene.add(t); const am = armourMat({ mantletX: Q.has('mx') ? +Q.get('mx') : 1.05 }); t.traverse(m => { if (m.isMesh) m.material = am; });
  const c = cam(W, H, 32);
  return { scene, camera: c, update() { look(c, V(8.5, 5.2, -8.0), V(0, 1.4, 0));
    return { exposure: 1.0, bloom: 0.7, gfx: tags([
      { at: [1.25, 2.5, -0.4], x: 900, y: 120, big: '200 MM', text: 'gun mantlet', c: '#ff2d55' },
      { at: [3.1, 1.4, -0.6], x: 980, y: 330, big: '100 MM', text: 'front plate', c: '#ff3b30' },
      { at: [-0.5, 1.4, -1.0], x: 190, y: 520, big: '80 MM', text: 'sides', c: '#ff9500' },
      { at: [-1.6, 1.8, 0.2], x: 170, y: 150, big: '25 MM', text: 'roof', c: '#34c759' }], c, W, H) }; } };
});
// 4 THE 88 — gunner's sight view: Sherman at 1,000 m in the TZF 9b reticle, the shell beside it
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 12, sun: 2.4, sunDir: [-5, 7, 3] });
  setSky(scene, 0x5d86b5, 0x9cbad8, 0xe8dcc0, 0xd8c8a0); scene.fog = new THREE.FogExp2(0xd8ccb0, 0.0004);
  { const g = ground(scene, '#8a8150', '#6d6a3c', { rep: 60 }); g.scale.setScalar(8); }
  const s = model('sherman2'); s.rotation.y = 2.6; s.position.set(0, 0, 0); scene.add(s);
  smoke(scene, [-3, 0, 2], { n: 8, r: 3, h: 0.6, size: 3, color: 0xcbb88a, op: 0.35 });
  const c = cam(W, H, 1.5); c.far = 3000;
  const tri = (x, h) => `<path d="M${x - 14} ${360 + h} L${x} 360 L${x + 14} ${360 + h}" fill="none" stroke="#111" stroke-width="3"/>`;
  let ret = ''; for (let i = -3; i <= 3; i++) ret += tri(640 + i * 70, i === 0 ? 46 : 26);
  const sight = `<svg class="ld" viewBox="0 0 1280 720"><defs><mask id="m"><rect width="1280" height="720" fill="#fff"/><circle cx="640" cy="360" r="330" fill="#000"/></mask></defs>
    ${ret}<line x1="640" y1="420" x2="640" y2="690" stroke="#111" stroke-width="3"/><rect width="1280" height="720" fill="#050505" mask="url(#m)"/>
    <circle cx="640" cy="360" r="330" fill="none" stroke="#000" stroke-width="22" opacity=".8"/></svg>
    <div class="tg" style="left:40px;top:40px;font-size:22px;color:#ddd">GUNNER'S SIGHT</div><div class="tg" style="right:40px;top:40px;font-size:22px;color:#ffcc33">8.8 CM KWK 36</div>`;
  return { scene, camera: c, update() { look(c, V(820, 2.4, 560), V(0, 1.4, 0)); return { exposure: 1.0, bloom: 0.3, gfx: sight }; } };
});
// 5 ENGINE + STEERING WHEEL — X-ray, V12 glowing at the back, driveshaft to the gearbox, the wheel in the driver's hands
SB.push(({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); grid(scene, 0x2a2016);
  const t = tiger(); scene.add(t); xray(t, 0x7fb4ff, 0.28, 0.03);
  const eng = new THREE.Group(), em = toonGlow(0xff8a1c, 0.95);
  const block = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.55, 0.7), em); block.position.y = 0.3; eng.add(block);
  for (let i = 0; i < 6; i++) for (const sd of [-1, 1]) { const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.35, 14), em); cyl.position.set(-0.5 + i * 0.2, 0.68, sd * 0.25); cyl.rotation.x = sd * 0.5; eng.add(cyl); }
  eng.position.set(-2.3, 0.55, 0); scene.add(eng);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 4.4, 10), toonGlow(0xffc04d)); shaft.rotation.z = Math.PI / 2; shaft.position.set(0.5, 0.75, 0); scene.add(shaft);
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.5, 0.9), toonGlow(0xffd23f)); box.position.set(2.75, 0.8, 0); scene.add(box);
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.035, 10, 40), toonGlow(0x4dff88)); wheel.position.set(2.55, 1.3, -0.5); wheel.rotation.y = Math.PI / 2; wheel.rotation.x = 0.0; wheel.rotation.z = 0.0;
  wheel.lookAt(V(1.6, 1.75, -0.5)); scene.add(wheel);
  const drv = seated(0x9fd4ff); drv.position.set(1.95, 0.45, -0.5); scene.add(drv);
  const c = cam(W, H, 30);
  return { scene, camera: c, update() { look(c, V(5.2, 5.8, -9.5), V(-0.2, 1.0, 0));
    return { exposure: 1.0, bloom: 0.9, gfx: tags([
      { at: [-2.3, 1.2, -0.2], x: 210, y: 130, big: 'MAYBACH V12', text: '700 hp petrol', c: '#ff8a1c' },
      { at: [2.75, 1.05, -0.3], x: 1000, y: 470, big: '8 GEARS', text: 'semi-automatic box', c: '#ffd23f' },
      { at: [2.55, 1.55, -0.5], x: 980, y: 140, big: 'A STEERING WHEEL', text: 'not levers', c: '#4dff88' }], c, W, H) }; } };
});
// 6 WHEELS + TWO SETS OF TRACKS — Tiger on a railway flatcar, too wide for the rail limit
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 12, sun: 2.0, sunDir: [-4, 8, 5] });
  setSky(scene, 0x6f8fb0, 0xa9bccf, 0xe2e2da, 0xb9b39c); scene.fog = new THREE.FogExp2(0xd3d2c8, 0.012);
  ground(scene, '#6e6656', '#57503f', { rep: 50 });
  // rails + sleepers + flatcar
  const wood = new THREE.MeshStandardMaterial({ map: noiseTex('#5a4632', '#3d2e20', { rep: 1, streak: 1 }), roughness: 0.9 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x55575a, metalness: 0.8, roughness: 0.35 });
  for (let x = -30; x < 30; x += 0.65) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.14, 2.6), wood); sl.position.set(x, 0.07, 0); sl.receiveShadow = true; scene.add(sl); }
  for (const z of [-0.72, 0.72]) { const r = new THREE.Mesh(new THREE.BoxGeometry(60, 0.15, 0.08), steel); r.position.set(0, 0.2, z); scene.add(r); }
  const car = new THREE.Group(); const deck = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.25, 3.0), wood); deck.position.y = 1.05; deck.castShadow = deck.receiveShadow = true; car.add(deck);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.4, 2.2), new THREE.MeshStandardMaterial({ color: 0x2b2a28, roughness: 0.7 })); frame.position.y = 0.75; car.add(frame);
  for (const x of [-3.4, -2.4, 2.4, 3.4]) for (const z of [-0.72, 0.72]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.12, 24), steel); w.rotation.x = Math.PI / 2; w.position.set(x, 0.65, z); car.add(w); }
  scene.add(car);
  const t = tiger(); t.position.y = 1.18; scene.add(t);
  const c = cam(W, H, 28);
  return { scene, camera: c, update() { look(c, V(1.5, 2.4, 15), V(0, 2.0, 0));
    const [lx, ly] = proj([0, 4.2, 1.83], c, W, H), [rx] = proj([0, 4.2, -1.83], c, W, H);
    return { exposure: 1.05, bloom: 0.3, gfx: `<div class="tg box" style="left:70px;top:60px;--c:#ff3b30"><b>TOO WIDE FOR TRAINS</b>3.55 m tank, 3.15 m rail limit</div>
      <div class="tg box" style="right:70px;top:560px;--c:#ffcc33"><b>2 SETS OF TRACKS</b>wide 72.5 cm for battle, narrow 52 cm for the train</div>` }; } };
});
// 7 UNDERWATER — snorkel up, the whole tank under a river
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 10, sun: 1.6, sunDir: [-2, 9, 3] });
  setSky(scene, 0x0e4a5c, 0x1b6a7c, 0x2f8a96, 0x0b2c35); scene.fog = new THREE.FogExp2(0x1d5d66, 0.075);
  scene.children.forEach(o => { if (o.isHemisphereLight) { o.color.set(0x8fe0e8); o.groundColor.set(0x1a3a3a); } });
  ground(scene, '#4a4a32', '#3a3524', { rep: 30 });
  const t = tiger(); t.rotation.y = 0.25; scene.add(t);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 2.6, 16), new THREE.MeshStandardMaterial({ color: 0x5a5a4a, roughness: 0.6, metalness: 0.4 })); pipe.position.set(-2.6, 3.6, -0.3); scene.add(pipe);
  const surf = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshBasicMaterial({ color: 0x9fe6e6, transparent: true, opacity: 0.55, side: THREE.DoubleSide })); surf.rotation.x = -Math.PI / 2; surf.position.y = 4.4; scene.add(surf);
  // bubbles
  const P = []; let s = 3; const rn = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 400; i++) { const k = rn(); P.push(-2.6 + (rn() - 0.5) * 0.6 + (k < 0.5 ? 0 : -1.5), 2 + rn() * 2.4, -0.3 + (rn() - 0.5) * 2); }
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  scene.add(new THREE.Points(bg, new THREE.PointsMaterial({ color: 0xe8ffff, size: 0.07, map: glowTex(), transparent: true, depthWrite: false })));
  // light shafts
  for (let i = 0; i < 6; i++) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.8 + i * 0.2, 9), new THREE.MeshBasicMaterial({ color: 0x9ff, transparent: true, opacity: 0.06, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); sh.position.set(-6 + i * 2.6, 2.2, -3 + (i % 3)); sh.rotation.z = 0.25; scene.add(sh); }
  const c = cam(W, H, 34);
  return { scene, camera: c, update() { look(c, V(7.5, 1.6, 7.5), V(-0.5, 2.0, 0)); return { exposure: 1.1, bloom: 0.6, gfx: tags([
    { at: [-2.6, 4.4, -0.3], x: 300, y: 70, big: 'SNORKEL', text: 'air in, exhaust out', c: '#7ff' },
    { at: [3, 4.4, 2], x: 1000, y: 120, big: '4 METRES', text: 'of water overhead', c: '#ffcc33' }], c, W, H) }; } };
});
// 8 FIVE MEN INSIDE — X-ray top view with the five crew stations
SB.push(({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); grid(scene);
  const t = tiger(); scene.add(t); xray(t, 0x58b6ff, 0.26, 0.03);
  const crew = [['DRIVER', 2.05, 0.45, -0.5, 0x4dff88], ['RADIO / MG', 2.05, 0.45, 0.5, 0x4dd2ff], ['GUNNER', 0.3, 1.0, -0.45, 0xffd23f], ['COMMANDER', -0.85, 1.35, -0.45, 0xff6b4d], ['LOADER', -0.2, 0.9, 0.6, 0xff9dd6]];
  for (const [, x, y, z, col] of crew) { const m = seated(col); m.position.set(x, y, z); scene.add(m); }
  const c = cam(W, H, 30);
  const pos = [[1060, 560], [1080, 330], [210, 560], [200, 200], [760, 90]];
  return { scene, camera: c, update() { look(c, V(6.5, 9.5, -6.5), V(0.2, 1.0, 0));
    return { exposure: 1.0, bloom: 0.8, gfx: tags(crew.map((k, i) => ({ at: [k[1] + 0.05, k[2] + 0.92, k[3]], x: pos[i][0], y: pos[i][1], big: k[0], c: '#' + k[4].toString(16).padStart(6, '0') })), c, W, H) }; } };
});
// 9 THE PRICE — one Tiger against 2.8 Panzer IVs
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 16, sun: 2.4, sunDir: [-4, 9, 6] });
  setSky(scene, 0x1c222b, 0x2a323d, 0x3a424d, 0x202328);
  ground(scene, '#3b3d40', '#2e3033', { rep: 40, rough: 0.6 });
  scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.4; });
  const t = tiger(); t.position.set(-7.5, 0, 0); t.rotation.y = -Math.PI / 2 + 0.25; scene.add(t);
  for (let i = 0; i < 3; i++) { const p = model('pz4'); p.position.set(-1.0 + i * 4.0, 0, 0); p.rotation.y = -Math.PI / 2 + 0.25; scene.add(p);
    if (i === 2) { const dir = V(Math.sin(0.25), 0, Math.cos(0.25)); const cut = -3.51 + 0.8 * 7.02;   // keep the rear 80% along the gun direction
      const keep = new THREE.Plane(dir.clone().negate(), 0).translate(p.position.clone().addScaledVector(dir, cut));
      p.traverse(m => { if (m.isMesh) m.material.clippingPlanes = [keep]; });
      const g = model('pz4'); g.position.copy(p.position); g.rotation.copy(p.rotation); const gm = xrayMat(0xffcc33, 0.4, 0.06); gm.clipping = true;
      gm.clippingPlanes = [new THREE.Plane(dir.clone(), 0).translate(p.position.clone().addScaledVector(dir, cut))]; g.traverse(m => { if (m.isMesh) { m.material = gm; m.castShadow = false; } }); scene.add(g); } }
  window.__renderer.localClippingEnabled = true;
  const spot = new THREE.SpotLight(0xfff0d8, 220, 40, 0.5, 0.6); spot.position.set(-7.5, 14, 4); spot.target.position.set(-7.5, 0, 0); scene.add(spot, spot.target);
  const c = cam(W, H, 34);
  return { scene, camera: c, update() { look(c, V(-0.5, 8.0, 20), V(-0.5, 0.8, 1));
    return { exposure: 1.0, bloom: 0.4, gfx: `<div style="position:absolute;left:0;right:0;top:36px;text-align:center;font:400 64px/1 Anton,sans-serif;color:#fff">1 TIGER <span style="color:#ffcc33">=</span> 2.8 PANZER IVs</div>
      <div class="tg box" style="left:90px;top:610px;--c:#ffcc33"><b>290,375 RM</b>each, without the gun and radio</div>` }; } };
});
// 10 THE CARTOON MANUAL — a page of our own drawn crew handbook
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 10, sun: 0 }); setSky(scene, 0xe9dfc6, 0xe9dfc6, 0xe9dfc6, 0xe9dfc6); scene.environmentIntensity = 0;
  scene.children.forEach(o => { if (o.isLight) o.intensity = 0; });
  const t = tiger(); scene.add(t);
  const white = new THREE.MeshBasicMaterial({ color: 0xe9dfc6, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const ink = new THREE.LineBasicMaterial({ color: 0x2a1d12 });
  t.updateMatrixWorld(true); const lines = [];
  t.traverse(m => { if (m.isMesh) { m.material = white; lines.push([m, new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 32), ink)]); } });
  for (const [m, l] of lines) m.add(l);
  const c = cam(W, H, 30);
  return { scene, camera: c, update() { look(c, V(7.5, 3.8, 9.5), V(0, 1.4, 0));
    return { exposure: 1.0, bloom: 0, grade: 'sepia', gfx: `<div style="position:absolute;inset:0;box-shadow:inset 0 0 120px rgba(90,60,20,.45)"></div>
      <div style="position:absolute;left:60px;top:40px;font:700 64px/1 Hand,cursive;color:#7a1a10">Tiger Primer</div>
      <div style="position:absolute;left:64px;top:110px;font:700 30px/1.15 Hand,cursive;color:#2a1d12;width:330px">Look after your Tiger and your Tiger will look after you.</div>
      <div style="position:absolute;right:60px;top:150px;font:700 34px/1.1 Hand,cursive;color:#2a1d12;width:330px;transform:rotate(-4deg)">Fuel is precious.<br>Every drop is somebody's sweat!</div>
      <svg class="ld" viewBox="0 0 1280 720"><path d="M1060 250 C 1020 300, 960 330, 900 345" stroke="#7a1a10" stroke-width="4" fill="none"/><path d="M900 345 l 20 -10 l 0 18 z" fill="#7a1a10"/></svg>
      <div style="position:absolute;left:60px;bottom:40px;font:600 18px/1 Oswald;letter-spacing:2px;color:#6b5a40">OUR DRAWING, IN THE SPIRIT OF THE 1943 "TIGERFIBEL"</div>` }; } };
});
// 11 TIGER 131 TODAY — the captured Tiger in a museum hall
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 12, sun: 0.3, sunDir: [-2, 10, 2] });
  setSky(scene, 0x121417, 0x16191d, 0x1c1f24, 0x111214); scene.environmentIntensity = 0.6;
  scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.25; });
  ground(scene, '#46443f', '#3a3834', { rep: 20, rough: 0.45 });
  const wallM = new THREE.MeshStandardMaterial({ color: 0x4a4c50, roughness: 0.9 });
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 14), wallM); wall.position.set(0, 7, -9); scene.add(wall);
  for (let x = -24; x <= 24; x += 6) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.5, 14, 0.5), new THREE.MeshStandardMaterial({ color: 0x3a3d42 })); b.position.set(x, 7, -8.7); scene.add(b); }
  const t = tiger(); t.rotation.y = 0.45; scene.add(t);
  const ch = model('churchill'); ch.position.set(-11, 0, -4); ch.rotation.y = 0.7; scene.add(ch);
  for (const [x, z, k] of [[-1, 4, 260], [3, -3, 160], [-11, 0, 120]]) { const sp = new THREE.SpotLight(0xffe6c0, k, 30, 0.42, 0.7, 1.4); sp.position.set(x, 13, z); sp.target.position.set(x * 0.5, 0, 0); sp.castShadow = x === -1; scene.add(sp, sp.target); }
  // barrier posts + sign
  const brass = new THREE.MeshStandardMaterial({ color: 0xc89b45, metalness: 0.9, roughness: 0.3 });
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 1, 12), brass); p.position.set(-4 + i * 2.2, 0.5, 5.2); scene.add(p); }
  const rope = new THREE.MeshStandardMaterial({ color: 0x8a1420, roughness: 0.7 });
  for (let i = 0; i < 5; i++) { const x0 = -4 + i * 2.2, x1 = x0 + 2.2; const cv = new THREE.QuadraticBezierCurve3(V(x0, 0.95, 5.2), V((x0 + x1) / 2, 0.7, 5.2), V(x1, 0.95, 5.2)); scene.add(new THREE.Mesh(new THREE.TubeGeometry(cv, 20, 0.025, 8), rope)); }
  for (let i = 0; i < 6; i++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), brass); k.position.set(-4 + i * 2.2, 1.0, 5.2); scene.add(k); }
  // wall banners + light pools on the wall
  for (const [x, col] of [[-8, 0x6b1d1d], [8, 0x1d3b6b]]) { const bn = new THREE.Mesh(new THREE.PlaneGeometry(3, 7), new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 })); bn.position.set(x, 6.5, -8.9); scene.add(bn); }
  for (const x of [-8, 0, 8]) { const wl = new THREE.SpotLight(0xffe2b0, 60, 16, 0.5, 0.8, 1.2); wl.position.set(x, 13, -5); wl.target.position.set(x, 5, -9); scene.add(wl, wl.target); }
  const c = cam(W, H, 32);
  return { scene, camera: c, update() { look(c, V(9, 2.2, 13), V(-1.5, 1.6, 0));
    return { exposure: 1.15, bloom: 0.4, dof: { focus: 15, aperture: 0.0012, maxblur: 0.005 }, gfx: `<div class="tg box" style="left:70px;top:60px;--c:#ffcc33"><b>TIGER 131</b>captured in Tunisia, 1943. It still runs.</div>` }; } };
});
// 12 END — Tiger and Sherman face to face at dusk
SB.push(({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 14, sun: 2.2, sunDir: [-2, 1.6, -8] });
  setSky(scene, 0x1d2540, 0x6a4a58, 0xf09a50, 0x3a2a20); scene.fog = new THREE.FogExp2(0x9a6a50, 0.012);
  scene.children.forEach(o => { if (o.isDirectionalLight && o.castShadow) o.color.set(0xffa860); if (o.isHemisphereLight) { o.color.set(0xb08090); o.intensity = 0.5; } });
  ground(scene, '#5c5238', '#463c28', { rep: 60 });
  const t = tiger(); t.position.set(-6, 0, 0); scene.add(t);
  const s = model('sherman2'); s.position.set(6, 0, 0); s.rotation.y = Math.PI; scene.add(s);
  smoke(scene, [0, 0, -10], { n: 20, r: 12, h: 2, size: 8, color: 0x8a6a5a, op: 0.35 });
  const c = cam(W, H, 30);
  return { scene, camera: c, update() { look(c, V(0, 1.4, 21), V(0, 1.7, 0));
    return { exposure: 1.1, bloom: 0.6, gfx: `<div style="position:absolute;left:0;right:0;top:50px;text-align:center;font:400 84px/1 Anton,sans-serif;color:#fff;text-shadow:0 4px 20px #000">TIGER <span style="color:#ffcc33">OR</span> SHERMAN?</div>` }; } };
});

export const SHOTS = SB.map((b, i) => ({ start: i, end: i + 1, build: b }));
export const DURATION = SB.length, CAPTIONS = [], FADES = [], LABELS = [];
