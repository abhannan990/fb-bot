// "Why WW2 Jeeps Had a Steel Pole on the Front" kit (15 Dec 2026): coded Willys-type jeep (olive drab, white star,
// folded windshield, angle-iron wire cutter), sunny Normandy road world (dusty road, fields, hedgerows, poplars, dust),
// the neck-height trap wire that snaps, welding sparks. Everything procedural.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng, glowTexture } from './textures.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
function canvasTex(w, h, draw, repeat = null, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); } t.anisotropy = 8; return t; }
function noiseTex(seed, base, spread, n = 4000, size = 256, repeat = null, srgb = true, blob = [1, 4]) {
  const r = rng(seed);
  return canvasTex(size, size, (x, w, h) => { x.fillStyle = base; x.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { const v = (r() - 0.5) * spread; x.fillStyle = v > 0 ? `rgba(255,255,255,${v})` : `rgba(0,0,0,${-v})`; const s = blob[0] + r() * blob[1]; x.beginPath(); x.arc(r() * w, r() * h, s, 0, 7); x.fill(); } }, repeat, srgb); }
const RB = (w, h, d, r = 0.03, seg = 3) => new RoundedBoxGeometry(w, h, d, seg, r);

// ---------------- the jeep (+z forward, ground y = 0, driver on +x) ----------------
export function jeep({ cutter = true } = {}) {
  const g = new THREE.Group();
  const odC = noiseTex(51, '#4a5228', 0.12, 6000, 512, [2, 2]), odB = noiseTex(52, '#808080', 0.4, 8000, 512, [3, 3], false, [0.5, 1.5]);
  const od = new THREE.MeshStandardMaterial({ map: odC, bumpMap: odB, bumpScale: 0.3, roughness: 0.78, metalness: 0.2 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x1b1d16, roughness: 0.7 }), steel = new THREE.MeshStandardMaterial({ color: 0x6a6c66, roughness: 0.4, metalness: 0.85 });
  const rubber = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.92 }), glass = new THREE.MeshPhysicalMaterial({ color: 0xcfe4f2, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.12, clearcoat: 1 });
  const canvasM = new THREE.MeshStandardMaterial({ color: 0x5a5a3a, roughness: 0.95 });
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
  // tub: floor, sides, rear, dash (open top)
  add(RB(1.3, 0.06, 1.95, 0.02), od, 0, 0.55, -0.6);
  for (const sx of [1, -1]) add(RB(0.05, 0.48, 1.95, 0.02), od, sx * 0.63, 0.78, -0.6);
  add(RB(1.3, 0.48, 0.05, 0.02), od, 0, 0.78, -1.56);
  add(RB(1.3, 0.42, 0.06, 0.02), od, 0, 0.8, 0.36);   // dash / firewall
  // rear wheel arches inside the tub, seats (canvas cushions)
  for (const sx of [1, -1]) { add(RB(0.3, 0.1, 0.4, 0.04), canvasM, sx * 0.3, 0.78, -0.3); /* 16 Dec clip test: front edge cut into the hanging calves */ add(RB(0.42, 0.45, 0.1, 0.04), canvasM, sx * 0.32, 1.0, -0.5, -0.15); }
  add(RB(1.1, 0.1, 0.45, 0.04), canvasM, 0, 0.8, -1.2); add(RB(1.1, 0.35, 0.1, 0.04), canvasM, 0, 0.98, -1.45, -0.1);
  // hood + flat fenders + grille + bumper
  add(RB(1.05, 0.3, 1.15, 0.06, 4), od, 0, 0.88, 0.95, 0.035);
  for (const sx of [1, -1]) { add(RB(0.3, 0.035, 1.1, 0.015), od, sx * 0.66, 0.82, 1.0); add(RB(0.035, 0.22, 0.5, 0.012), od, sx * 0.78, 0.71, 1.28); }
  add(RB(1.0, 0.56, 0.06, 0.02), od, 0, 0.66, 1.53);
  for (let i = 0; i < 9; i++) add(new THREE.BoxGeometry(0.035, 0.36, 0.03), dark, -0.36 + i * 0.09, 0.7, 1.56);
  for (const sx of [1, -1]) { const hl = add(new THREE.CylinderGeometry(0.085, 0.085, 0.05, 24), steel, sx * 0.39, 0.73, 1.57, Math.PI / 2); add(new THREE.CircleGeometry(0.07, 24), new THREE.MeshStandardMaterial({ color: 0xfff6dd, emissive: 0x332a18, roughness: 0.1 }), sx * 0.39, 0.73, 1.6); }
  add(RB(1.55, 0.12, 0.1, 0.02), od, 0, 0.42, 1.66);
  // white star on the hood + bumper marks
  const star = canvasTex(256, 256, (x, w, h) => { x.clearRect(0, 0, w, h); x.fillStyle = '#ecebe2'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 46 : 118; x.lineTo(w / 2 + Math.cos(a) * r, h / 2 + 8 + Math.sin(a) * r); } x.fill(); });
  const st = add(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshStandardMaterial({ map: star, transparent: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 }), 0, 1.035, 0.98, -Math.PI / 2 + 0.035); st.visible = false;
  const mark = canvasTex(512, 64, (x, w, h) => { x.fillStyle = 'rgba(0,0,0,0)'; x.clearRect(0, 0, w, h); x.fillStyle = '#ecebe2'; x.font = 'bold 40px sans-serif'; x.fillText('3A   1-12 INF   B-7', 20, 46); });
  (add(new THREE.PlaneGeometry(1.4, 0.09), new THREE.MeshBasicMaterial({ map: mark, transparent: true, color: 0xcccccc }), 0, 0.42, 1.712)).visible = false;
  // windshield folded flat on the hood
  const ws = new THREE.Group(); ws.position.set(0, 1.06, 0.62); g.add(ws);
  const frame = (w, h) => { const f = new THREE.Group(); for (const [x, y, sw, sh] of [[0, h / 2, w, 0.04], [0, -h / 2, w, 0.04], [w / 2, 0, 0.04, h], [-w / 2, 0, 0.04, h]]) { const o = new THREE.Mesh(RB(sw, sh, 0.03, 0.01), od); o.position.set(x, y, 0); o.castShadow = true; f.add(o); } return f; };
  const wf = frame(1.2, 0.42); wf.rotation.x = -Math.PI / 2; wf.position.z = 0.22; ws.add(wf);
  const wg = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.38), glass); wg.rotation.x = -Math.PI / 2; wg.position.set(0, 0.005, 0.22); ws.add(wg); g.glass = wg;
  // steering wheel (driver +x)
  const sw = new THREE.Group(); sw.position.set(0.32, 1.12, 0.1); sw.rotation.x = -0.9; g.add(sw);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.014, 10, 40), dark); sw.add(rim); for (let i = 0; i < 3; i++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.014, 0.01), dark); sp.position.x = 0.085; const p = new THREE.Group(); p.rotation.z = i * 2.09 + 0.5; p.add(sp); sw.add(p); }
  const col = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 1, 10), dark); g.add(col); g.column = col; g.wheel = sw;
  // wheels (tread blocks), spare at the back
  const tireG = new THREE.CylinderGeometry(0.37, 0.37, 0.24, 40, 1); tireG.rotateZ(Math.PI / 2);
  const tread = canvasTex(256, 64, (x, w, h) => { x.fillStyle = '#1c1c1c'; x.fillRect(0, 0, w, h); x.fillStyle = '#0c0c0c'; for (let i = 0; i < w; i += 16) { x.fillRect(i, 0, 7, h / 2 - 3); x.fillRect(i + 8, h / 2 + 3, 7, h / 2); } }, [3, 1]);
  const tireM = new THREE.MeshStandardMaterial({ map: tread, roughness: 0.9, bumpMap: tread, bumpScale: 1.5 });
  const hubM = od; g.wheels = [];
  for (const [x, z] of [[0.62, 1.05], [-0.62, 1.05], [0.62, -1.0], [-0.62, -1.0]]) { const w = new THREE.Group(); w.position.set(x, 0.37, z); g.add(w);
    const t = new THREE.Mesh(tireG, [tireM, rubber, rubber]); t.castShadow = true; w.add(t); const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.25, 20), hubM); hub.rotation.z = Math.PI / 2; w.add(hub); g.wheels.push(w); }
  const spare = new THREE.Mesh(tireG, [tireM, rubber, rubber]); spare.rotation.y = Math.PI / 2; spare.position.set(0, 0.85, -1.72); spare.castShadow = true; g.add(spare);
  // jerrycan + shovel on the side (detail)
  add(RB(0.12, 0.4, 0.3, 0.02), od, -0.71, 0.82, -1.25);
  // the wire cutter: angle iron up from the bumper, notched hook at the top facing forward
  const cut = new THREE.Group(); cut.position.set(0.0, 0.45, 1.68); g.add(cut); g.cutter = cut;
  const L1 = new THREE.Mesh(new THREE.BoxGeometry(0.05, 1.35, 0.006), steel), L2 = new THREE.Mesh(new THREE.BoxGeometry(0.006, 1.35, 0.05), steel);
  L1.position.set(0, 0.675, 0); L2.position.set(-0.022, 0.675, 0.022); cut.add(L1, L2);
  const hook = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.26, 0.018), steel); hook.position.set(0, 1.27, 0.08); hook.rotation.x = 0.75; cut.add(hook);   // forward-leaning catcher bar
  const notch = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.03), steel); notch.position.set(0, 1.22, 0.01); cut.add(notch);
  cut.rotation.x = -0.12; cut.traverse(o => { if (o.isMesh) o.castShadow = true; }); cut.visible = cutter; cut.scale.y = 1.15;
  g.hookTipLocal = V(0, 0.45 + 1.22 * 1.15, 1.68 + 0.08);
  // driving: wheels spin, body bobs
  g.drive = (t, speed = 1) => { for (const w of g.wheels) w.rotation.x = t * 14 * speed; };
  return g;
}
export const SEAT = { driver: V(0.32, 0.58, -0.35), pass: V(-0.32, 0.58, -0.35) };   // feet spot on the floor for each front seat

// ---------------- sunny Normandy road ----------------
export function roadWorld(scene) {
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x2d6bb8); u.mid.value.set(0x6fa6dc); u.horizon.value.set(0xe8ecea); u.floorC.value.set(0x6f7a3a);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = scene.userData.key; key.color.set(0xfff0d6); key.intensity = 3.0; key.position.set(-6, 9, 5); key.shadow.camera.left = key.shadow.camera.bottom = -6; key.shadow.camera.right = key.shadow.camera.top = 6; key.shadow.camera.updateProjectionMatrix();
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xcfe2ff); h.groundColor.set(0x6a6a3a); h.intensity = 0.8; });
  scene.fog = new THREE.Fog(0xdfe6e4, 40, 260);
  const W = new THREE.Group(); scene.add(W); const r = rng(21);
  // fields + road (textures scroll to fake travel)
  const grassC = noiseTex(61, '#6b7a32', 0.28, 12000, 512, [40, 40], true, [1, 5]), grassB = noiseTex(62, '#808080', 0.6, 12000, 512, [40, 40], false, [1, 3]);
  const field = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ map: grassC, bumpMap: grassB, bumpScale: 1, roughness: 0.95 })); field.rotation.x = -Math.PI / 2; field.receiveShadow = true; W.add(field);
  const roadC = canvasTex(256, 1024, (x, w, h) => { x.fillStyle = '#b39f78'; x.fillRect(0, 0, w, h); const rr = rng(4); for (let i = 0; i < 6000; i++) { x.fillStyle = `rgba(${rr() > 0.5 ? '255,250,235' : '60,45,30'},${rr() * 0.22})`; x.fillRect(rr() * w, rr() * h, 1 + rr() * 3, 1 + rr() * 3); }
    for (const cx of [0.27, 0.73]) { const g2 = x.createLinearGradient(w * (cx - 0.08), 0, w * (cx + 0.08), 0); g2.addColorStop(0, 'rgba(90,70,45,0)'); g2.addColorStop(0.5, 'rgba(90,70,45,0.35)'); g2.addColorStop(1, 'rgba(90,70,45,0)'); x.fillStyle = g2; x.fillRect(w * (cx - 0.08), 0, w * 0.16, h); }
    const e = x.createLinearGradient(0, 0, w, 0); e.addColorStop(0, 'rgba(70,90,40,0.8)'); e.addColorStop(0.08, 'rgba(70,90,40,0)'); e.addColorStop(0.92, 'rgba(70,90,40,0)'); e.addColorStop(1, 'rgba(70,90,40,0.8)'); x.fillStyle = e; x.fillRect(0, 0, w, h); }, [1, 30]);
  const road = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 400), new THREE.MeshStandardMaterial({ map: roadC, roughness: 1 })); road.rotation.x = -Math.PI / 2; road.position.y = 0.01; road.receiveShadow = true; W.add(road);
  // hedgerows (bocage) both sides + poplars + a few bushes: placed in a 120 m loop that streams past
  const leafC = canvasTex(512, 512, (x, w, h) => { x.fillStyle = '#263a14'; x.fillRect(0, 0, w, h); const rr = rng(66);
    for (let i = 0; i < 9000; i++) { const px = rr() * w, py = rr() * h, l = 3 + rr() * 6, a = rr() * Math.PI; const g = 70 + rr() * 80, rC = 40 + rr() * 40; x.fillStyle = `rgb(${rC | 0},${g | 0},${(20 + rr() * 25) | 0})`;
      x.beginPath(); x.ellipse(px, py, l, l * 0.45, a, 0, 7); x.fill(); if (rr() > 0.7) { x.fillStyle = 'rgba(220,240,150,0.25)'; x.beginPath(); x.ellipse(px - 1, py - 1, l * 0.5, l * 0.2, a, 0, 7); x.fill(); } } }, [4, 4]);
  const leaf = new THREE.MeshStandardMaterial({ map: leafC, bumpMap: leafC, bumpScale: 2, roughness: 0.85, color: 0xffffff }), trunk = new THREE.MeshStandardMaterial({ color: 0x4a3c2c, roughness: 0.9 });
  const LOOP = 120, items = new THREE.Group(); W.add(items);
  const blob = new THREE.IcosahedronGeometry(1, 2); { const P = blob.attributes.position; for (let i = 0; i < P.count; i++) { const k = 1 + 0.12 * Math.sin(P.getX(i) * 7 + P.getY(i) * 5) * Math.sin(P.getZ(i) * 6); P.setXYZ(i, P.getX(i) * k, P.getY(i) * k, P.getZ(i) * k); } blob.computeVertexNormals(); }
  const hedge = new THREE.InstancedMesh(blob, leaf, 260); hedge.castShadow = true; hedge.receiveShadow = true; const M = new THREE.Matrix4(), Q = new THREE.Quaternion();
  const HD = []; for (let i = 0; i < 260; i++) { const sx = i % 2 ? 1 : -1, z = (i / 260) * LOOP - LOOP / 2, s = 1.0 + r() * 0.9; HD.push([sx * (6.4 + r() * 0.9), s * 0.85, z, s * (0.7 + r() * 0.35)]); }
  const placeHedge = d => { HD.forEach(([x, s, z0, sy], i) => { const z = (((z0 - d) % LOOP) + LOOP) % LOOP - LOOP / 2 + 20; M.compose(V(x, s * 0.75, z), Q, V(s * 1.1, sy, s * 1.3)); hedge.setMatrixAt(i, M); }); hedge.instanceMatrix.needsUpdate = true; };
  items.add(hedge);
  const poplarG = new THREE.SphereGeometry(1, 16, 12); const trees = [];
  for (let i = 0; i < 16; i++) { const t = new THREE.Group(); const sx = i % 2 ? 1 : -1; const h = 9 + r() * 5;
    const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.25, h * 0.5, 8), trunk); tr.position.y = h * 0.25; tr.castShadow = true; t.add(tr);
    const cr = new THREE.Mesh(poplarG, leaf); cr.scale.set(1.3, h * 0.45, 1.3); cr.position.y = h * 0.55; cr.castShadow = true; t.add(cr);
    t.position.set(sx * (7.6 + r() * 1.5), 0, (i / 16) * LOOP - LOOP / 2 + r() * 3); items.add(t); trees.push(t); }
  // distant farmhouse + church spire for depth
  const stone = new THREE.MeshStandardMaterial({ color: 0xcfc3a6, roughness: 0.9 }), roof = new THREE.MeshStandardMaterial({ color: 0x6a4a3a, roughness: 0.8 });
  const farm = new THREE.Group(); const hs = new THREE.Mesh(new THREE.BoxGeometry(8, 4, 5), stone); hs.position.y = 2; const rf = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 3.4, 2.5, 4, 1), roof); rf.rotation.y = Math.PI / 4; rf.scale.set(1.6, 1, 1); rf.position.y = 5.2; farm.add(hs, rf); farm.position.set(-30, 0, 90); W.add(farm);
  const sp = new THREE.Group(); const tw = new THREE.Mesh(new THREE.BoxGeometry(3, 12, 3), stone); tw.position.y = 6; const cone = new THREE.Mesh(new THREE.ConeGeometry(2.2, 9, 4), roof); cone.position.y = 16.5; cone.rotation.y = Math.PI / 4; sp.add(tw, cone); sp.position.set(40, 0, 160); W.add(sp);
  // dust behind the wheels
  const dustTex = glowTexture('rgba(214,196,160,0.85)', 'rgba(214,196,160,0)'); const dust = [];
  for (let i = 0; i < 26; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dustTex, transparent: true, depthWrite: false })); scene.add(s); dust.push([s, r(), r()]); }
  // world streams toward -z at `speed` m/s (the jeep sits still near the origin)
  function update(t, speed = 13, from = null) {
    const d = t * speed; roadC.offset.y = -d / (400 / 30); grassC.offset.y = -d / 10; grassB.offset.y = grassC.offset.y;
    placeHedge(d); for (const o of trees) { o.userData.z0 ??= o.position.z; o.position.z = (((o.userData.z0 - d) % LOOP) + LOOP) % LOOP - LOOP / 2 + 20; }
    for (const [s, a, b] of dust) { const life = (t * 0.9 + a) % 1; const sx = b > 0.5 ? 0.62 : -0.62; const z = (from ? from.z : -1.1) - life * speed * 0.45; s.position.set(sx + (a - 0.5) * 1.5 * life, 0.25 + life * 1.4, z); s.scale.setScalar(0.6 + life * 3.2); s.material.opacity = 0.55 * (1 - life) * Math.min(1, life * 6) * (speed > 1 ? 1 : 0); }
  }
  return { W, update, items, LOOP };
}

// ---------------- the trap wire (across the road at z = zw, between two posts/trees) ----------------
export function trapWire(y = 1.42) {
  const g = new THREE.Group(); const steel = new THREE.MeshStandardMaterial({ color: 0xb8bcc0, roughness: 0.25, metalness: 0.95, emissive: 0x222222 });
  const half = sx => { const h = new THREE.Group(); h.position.set(sx * 4.3, y, 0); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 4.3, 6), steel); m.rotation.z = Math.PI / 2; m.position.x = -sx * 2.15; h.add(m); g.add(h); return h; };
  const L = half(1), R = half(-1);
  const postM = new THREE.MeshStandardMaterial({ color: 0x4a3c2c, roughness: 0.9 });
  for (const sx of [1, -1]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 2.6, 10), postM); p.position.set(sx * 4.4, 1.3, 0); p.castShadow = true; g.add(p); }
  const glint = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,255,255,1)', 'rgba(255,255,255,0)'), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true })); glint.scale.setScalar(0.25); g.add(glint);
  // k: 0 taut; >0 snapped (ends whip back to the posts and droop)
  g.set = (k, t = 0, glintX = null) => { const sw = clamp(k); L.rotation.y = 0; R.rotation.y = 0;
    L.rotation.z = -1.25 * (1 - Math.exp(-sw * 6)) + Math.sin(sw * 20) * 0.15 * Math.exp(-sw * 4); R.rotation.z = 1.25 * (1 - Math.exp(-sw * 6)) - Math.sin(sw * 20 + 1) * 0.15 * Math.exp(-sw * 4);
    L.rotation.y = 0.4 * (1 - Math.exp(-sw * 5)); R.rotation.y = -0.4 * (1 - Math.exp(-sw * 5));
    glint.visible = glintX !== null && k <= 0; if (glint.visible) { glint.position.set(glintX, y, 0); glint.material.opacity = 0.7 + 0.3 * Math.sin(t * 9); } };
  g.thick = (k, gs = 0.25) => { for (const h of [L, R]) h.children[0].scale.set(k, 1, k); glint.scale.setScalar(gs); };
  g.wireY = y; g.set(0); return g;
}

// welding arc: sparks + flickering blue-white light at a point
export function weldFX(scene, n = 120, seed = 4) {
  const r = rng(seed); const pos = new Float32Array(n * 6); const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: 0xffd27a, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); lines.frustumCulled = false; scene.add(lines);
  const S = [...Array(n)].map(() => [r(), V((r() - 0.5) * 2, r() * 1.2 + 0.2, (r() - 0.2) * 1.6).normalize().multiplyScalar(1.2 + r() * 2.5)]);
  const L = new THREE.PointLight(0xbfd8ff, 0, 6, 1.6); scene.add(L);
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(220,235,255,1)', 'rgba(120,170,255,0)'), blending: THREE.AdditiveBlending, depthWrite: false })); scene.add(core);
  return { update(t, at, on = 1) { L.position.copy(at); core.position.copy(at); const fl = on * (0.6 + 0.4 * Math.sin(t * 73) * Math.sin(t * 31)); L.intensity = 6 * fl; core.scale.setScalar(0.12 + 0.05 * fl); core.visible = on > 0;
      for (let i = 0; i < n; i++) { const [ph, v] = S[i]; const a = ((t * 1.7 + ph) % 1) * 0.6; const p = at.clone().addScaledVector(v, a); p.y -= 4.9 * a * a; const q = p.clone().addScaledVector(v, -0.025).add(V(0, 0.01, 0)); pos.set([p.x, p.y, p.z, q.x, q.y, q.z], i * 6); }
      geo.attributes.position.needsUpdate = true; lines.visible = on > 0; } };
}
