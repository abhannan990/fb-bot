// AH MARKETS: the gold vault under the New York Fed (story/samples/gold-vault-3js.json).
// Each export is one shot: ({THREE, scene, camera, kit, dur, post}) => update(t).

function vault(kit, scene, { w = 14, d = 26, dustN = 260 } = {}) {
  const { vaultRoom, hemi, keyLight, rimLight, dust } = kit;
  scene.background = new kit.THREE.Color('#1a1714');
  scene.fog = new kit.THREE.Fog('#141210', 12, 32);
  vaultRoom(scene, { w, d });
  hemi(scene, '#ffe2b8', '#2a2018', 0.2);
  const k = keyLight(scene, { energy: 2.0, pos: [3, 8, 5], size: 7 });
  rimLight(scene, '#8fb6ff', 1.4, [-5, 4, -6]);
  return { key: k, dust: dust(scene, { n: dustN, box: [8, 4, 12], center: [0, 2, 0] }) };
}

// 1. A street with traffic, then the camera sinks through soil and rock to the glowing vault
export async function street({ THREE, scene, camera, kit, dur, post }) {
  const { std, concrete, skyDome, keyLight, hemi, label, track, easeIO, rng, shake, gold, barStack, RoundedBoxGeometry } = kit;
  post.bloom = 0.09; post.exposure = 0.85;
  skyDome(scene, '#2c5fa8', '#f0b27a');
  hemi(scene, '#bcd4ff', '#4a3a2a', 0.6);
  keyLight(scene, { energy: 2.6, pos: [5, 10, 8], size: 9 });
  const r = rng(11);
  // street + sidewalks
  const road = new THREE.Mesh(new THREE.BoxGeometry(14, 0.3, 4), std('#2b2d31', 0.8)); road.position.y = -0.15; road.receiveShadow = true; scene.add(road);
  for (const z of [-2.4, 2.4]) { const sw = new THREE.Mesh(new THREE.BoxGeometry(14, 0.36, 1), concrete('#a29d94', 3)); sw.position.set(0, -0.12, z); sw.receiveShadow = true; scene.add(sw); }
  for (let x = -6.5; x < 7; x += 1.2) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.01, 0.08), std('#f2f2f2', 0.6)); l.position.set(x, 0.005, 0); scene.add(l); }
  // buildings with lit windows
  const winTex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d');
    g.fillStyle = '#26303d'; g.fillRect(0, 0, 128, 256);
    for (let y = 8; y < 256; y += 22) for (let x = 8; x < 128; x += 20) { g.fillStyle = r() < 0.55 ? '#ffd998' : '#3c4a5c'; g.fillRect(x, y, 12, 14); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; })();
  for (let x = -7; x < 7; x += 1.9) {
    const h = 4 + r() * 7, b = new THREE.Mesh(new THREE.BoxGeometry(1.7, h, 1.6),
      new THREE.MeshStandardMaterial({ color: '#ffffff', map: winTex, emissive: '#ffffff', emissiveMap: winTex, emissiveIntensity: 0.5, roughness: 0.7 }));
    b.material.map = winTex.clone(); b.material.map.needsUpdate = true; b.material.map.repeat.set(1, h / 4);
    b.position.set(x + r() * 0.3, h / 2 - 0.3, -4 - r() * 1.5); b.castShadow = true; scene.add(b);
  }
  // cars
  const cars = [];
  const carCols = ['#e8c547', '#d94b3d', '#3d7dd9', '#f2f2f2', '#2fae7a'];
  for (let i = 0; i < 5; i++) {
    const c = new THREE.Group(), m = std(carCols[i], 0.3, 0.3);
    const body = new THREE.Mesh(new RoundedBoxGeometry(1.1, 0.32, 0.55, 3, 0.1), m); body.position.y = 0.3; c.add(body);
    const top = new THREE.Mesh(new RoundedBoxGeometry(0.6, 0.26, 0.5, 3, 0.1), std('#1d2530', 0.15, 0.5)); top.position.set(-0.05, 0.52, 0); c.add(top);
    for (const [x, z] of [[-0.35, -0.28], [0.35, -0.28], [-0.35, 0.28], [0.35, 0.28]]) {
      const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.08, 16), std('#111', 0.7)); wh.rotation.x = Math.PI / 2; wh.position.set(x, 0.13, z); c.add(wh); }
    c.traverse(o => { if (o.isMesh) o.castShadow = true; });
    c.userData = { lane: i % 2 ? -0.9 : 0.9, dir: i % 2 ? -1 : 1, x0: -7 + i * 3.1, v: 2.2 + r() };
    scene.add(c); cars.push(c);
  }
  // ground layers (cut face at z = 2.9)
  const layers = [['#6b4a2f', 0.3, 1.6], ['#8a6a46', 1.9, 1.8], ['#6e6a66', 3.7, 2.2], ['#55534f', 5.9, 4.6]];
  for (const [col, top, th] of layers) {
    const L = new THREE.Mesh(new THREE.BoxGeometry(14, th, 5.8), concrete(col, 2, Math.round(top * 10))); L.position.set(0, -top - th / 2, 0); scene.add(L);
  }
  // the vault, carved into the bedrock: a lit recess on the cut face
  const vz = 2.95, vy = -8.2;
  const recess = new THREE.Group(); recess.position.set(0, vy, vz); scene.add(recess);
  const inner = std('#3a3631', 0.9);
  const backW = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.2), inner); backW.position.set(0, 0, -1.6); recess.add(backW);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 1.6), std('#4b4d50', 0.6)); fl.rotation.x = -Math.PI / 2; fl.position.set(0, -1.1, -0.8); fl.receiveShadow = true; recess.add(fl);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(4.4, 2.4, 0.1), std('#222', 0.6));
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.2), new THREE.MeshBasicMaterial({ colorWrite: false })); // keeps recess visible
  for (let i = 0; i < 4; i++) { const s = barStack([3, 3, 3 + (i % 3)]); s.position.set(-1.5 + i, -1.1, -0.9 + (i % 2) * 0.3); recess.add(s); }
  const glow = new THREE.PointLight('#ffc670', 18, 6, 1.5); glow.position.set(0, 0.6, -0.3); recess.add(glow);
  // carve: the rock block in front of the recess is split around it
  scene.children.filter(o => o.geometry && o.geometry.parameters && o.geometry.parameters.height === 4.6).forEach(o => {
    o.visible = false;
    const y0 = -5.9, y1 = -10.5, rockM = o.material;
    const parts = [[14, vy + 1.1 - y0 < 0 ? -(vy + 1.1 - y0) : 0.01, (y0 + vy + 1.1) / 2],
                   [14, Math.abs(vy - 1.1 - y1), (vy - 1.1 + y1) / 2]];
    for (const [w, h, y] of parts) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 5.8), rockM); m.position.set(0, y, 0); scene.add(m); }
    for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(4.9, 2.2, 5.8), rockM); m.position.set(s * 4.55, vy, 0); scene.add(m);
      const back = new THREE.Mesh(new THREE.BoxGeometry(4.2, 2.2, 4.2), rockM); back.position.set(0, vy, -1.1 - 2.1 + 0.05); scene.add(back); }
  });
  // depth marker
  const ruler = new THREE.Group(); scene.add(ruler);
  const line = new THREE.Mesh(new THREE.BoxGeometry(0.04, 8.2, 0.02), std('#ffd27a', 0.4, 0, { emissive: '#ffb84a', emissiveIntensity: 1.5 }));
  line.position.set(-1.65, -4.1, 3.0); ruler.add(line);
  const tag = label('80 FT', { h: 0.45, color: '#111', bg: '#ffd27a' }); tag.position.set(-1.05, -4.1, 3.02); ruler.add(tag);
  const cam = [[0, [0.6, 1.6, 8.5]], [dur * 0.25, [0.4, 0.6, 9.5]], [dur * 0.92, [0, -7.6, 8.2]]];
  return (t) => {
    for (const c of cars) { const u = c.userData; let x = u.x0 + u.dir * u.v * t; x = ((x + 7) % 14 + 14) % 14 - 7;
      c.position.set(x, 0, u.lane); c.rotation.y = u.dir > 0 ? 0 : Math.PI; }
    const p = track(cam, t, easeIO); camera.position.copy(p);
    camera.lookAt(0, p.y - 0.9 + Math.min(0, p.y) * 0.05, 0); shake(camera, t, 0.012);
    ruler.scale.y = 1; line.scale.y = Math.max(0.01, kit.smooth((t - dur * 0.3) / (dur * 0.6)));
    line.position.y = -line.scale.y * 4.1; tag.visible = t > dur * 0.45;
    tag.position.y = Math.max(-4.1, p.y - 0.8);
  };
}

// 2. Down the aisle between gold cages
export async function hoard({ THREE, scene, camera, kit, dur, post }) {
  const { cage, track, easeIO, shake, sparks } = kit;
  post.bloom = 0.09; post.exposure = 0.8;
  const v = vault(kit, scene, { d: 30 });
  for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {
    const c = cage({ num: 40 + i * 2 + (s > 0), fill: 2, seed: i * 7 + (s > 0) });
    c.position.set(s * 2.6, 0, 6 - i * 3.2); c.rotation.y = s > 0 ? -Math.PI / 2 : Math.PI / 2; scene.add(c);
  }
  const sp = sparks(scene, { n: 120, origin: [0, 0.4, -4], up: 2, speed: 2.5, size: 0.035 });
  return (t) => {
    const p = track([[0, [0.2, 1.3, 10]], [dur, [-0.1, 1.6, 1.5]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(0.1, 0.8, p.z - 6); camera.rotation.z += Math.sin(t * 0.8) * 0.02;
    shake(camera, t, 0.008); v.dust(t); sp(t - 0.4, 2.2);
  };
}

// cast: CC0 100Avatars (story3/assets/avatars): Kate = narrator, Kyle = vault worker, Bizdude = banker
import { actor } from '../lib/actors.js';

// 3. "You'd think it's all America's gold": the guard, proud, a thought bubble
export async function guess({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, back, track, easeIO, shake, std, text3d } = kit;
  post.bloom = 0.09; post.exposure = 0.8;
  const v = vault(kit, scene);
  const c = cage({ num: 57, fill: 2, seed: 3 }); c.position.set(0.5, 0, -1.4); scene.add(c);
  const g = await actor('Kate', { height: 1.7 }); g.root.position.set(-0.35, 0, 0.6); g.root.rotation.y = 0.35; scene.add(g.root);
  const bubble = new THREE.Group(); bubble.position.set(0.55, 2.45, 0.6); scene.add(bubble);
  const cloud = new THREE.Mesh(new THREE.SphereGeometry(0.6, 32, 20), std('#fbfbf7', 0.5)); cloud.scale.set(1.35, 0.75, 0.3); bubble.add(cloud);
  for (const [x, y, r] of [[-0.55, -0.62, 0.09], [-0.75, -0.85, 0.06]]) { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), cloud.material); s.position.set(x, y, 0); bubble.add(s); }
  const txt = text3d("AMERICA'S?", { size: 0.2, depth: 0.04, mat: std('#c0392b', 0.4) }); txt.position.z = 0.2; bubble.add(txt);
  const stars = text3d('★', { size: 0.1, depth: 0.02 });
  return (t) => {
    const p = track([[0, [0.2, 1.55, 4.4]], [dur, [0.0, 1.5, 3.3]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(0.0, 1.45, 0); shake(camera, t, 0.006);
    g.rest(); g.breathe(t); g.blink(t, 2.4);
    g.arm(0, 0.55, 1.0 + 0.08 * Math.sin(t * 3), 0.25);       // left hand points at the gold behind her
    g.arm(1, 0.45, -0.25, 1.9);                               // right hand on hip
    g.head.rotation.y = 0.15 + 0.1 * Math.sin(t * 1.5); g.talk(t, t < dur - 0.3 ? 1 : 0, 0.8); g.feel('happy', 0.6);
    g.update();
    const k = back((t - 0.25) / 0.45); bubble.scale.setScalar(Math.max(0.001, k)); bubble.rotation.z = 0.05 * Math.sin(t * 2);
    v.dust(t);
  };
}

// 4. "But it isn't": snap to the surprised face, then owner tags pop over every cage
export async function but({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, back, track, easeIO, easeOut, shake, sparks, ripple, clamp, pulse } = kit;
  post.bloom = 0.09; post.exposure = 0.8;
  const v = vault(kit, scene);
  const owners = [['GOVT A', '#3d7dd9'], ['BANK B', '#d94b3d'], ['GOVT C', '#2fae7a'], ['BANK D', '#e8a33d'], ['GOVT E', '#9b59b6']];
  const tags = [];
  owners.forEach(([name, col], i) => {
    const c = cage({ fill: 2, seed: i + 20 }); const x = (i - 2) * 2.45; c.position.set(x, 0, -2.2 - Math.abs(i - 2) * 0.4); c.rotation.y = -x * 0.08; scene.add(c);
    const tg = label(name, { h: 0.42, color: '#fff', bg: col }); tg.position.set(x, 2.95, c.position.z + 0.9); scene.add(tg); tags.push(tg);
  });
  const g = await actor('Kate', { height: 1.7 }); g.root.position.set(0, 0, 1.2); scene.add(g.root);
  const sp = sparks(scene, { n: 90, origin: [0, 2.0, 1.3], speed: 3, up: 1.5, color: '#ffffff', size: 0.03 });
  return (t) => {
    // 0-0.5 s: whip in to the face; then pull back wide to show the tags
    const p = track([[0, [0.3, 1.9, 4.2]], [0.22, [0.05, 2.0, 2.45]], [0.9, [0.05, 2.0, 2.4]], [dur * 0.75, [0, 2.4, 8.6]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(0, lerpY(t), 0);
    shake(camera, t, 0.006, 0.05 * pulse(t, 0.25, 0.25));
    g.rest(); g.breathe(t); g.blink(t, 3.1, 0.5);
    const shock = clamp((t - 0.15) / 0.15);
    g.feel('surprised', shock); g.say(0.2 + 0.6 * shock, 0); g.look(0, 0.1);
    g.arm(0, 0.35 + 0.7 * shock, 0.5 * shock, 1.5 * shock); g.arm(1, 0.35 + 0.7 * shock, 0.5 * shock, 1.5 * shock);
    g.lean(-0.12 * shock); g.head.rotation.z += 0.05 * Math.sin(t * 9) * pulse(t, 0.3, 0.3);
    if (t > 1.0) { g.talk(t, 1, 0); g.feel('surprised', 0.5); g.arm(1, 0.5, 0.9, 0.4); }   // then explains, pointing at the tags
    g.update();
    tags.forEach((tg, i) => { const k = back((t - 0.9 - i * 0.18) / 0.35); tg.scale.setScalar(Math.max(0.001, k)); tg.position.y = 2.95 + 0.04 * Math.sin(t * 3 + i); });
    sp(t - 0.22, 0.9); v.dust(t);
  };
  function lerpY(t) { return t < 0.9 ? 1.95 : 1.95 - 0.35 * easeOut((t - 0.9) / (dur * 0.75 - 0.9)); }
}

// 5. The 90-ton cylinder door turns and seals
export async function door({ THREE, scene, camera, kit, dur, post }) {
  const { std, steel, concrete, track, easeIO, smooth, shake, sparks, ripple, pulse, clamp, label } = kit;
  post.bloom = 0.09; post.exposure = 0.8;
  scene.background = new THREE.Color('#141210');
  kit.hemi(scene, '#ffe2b8', '#2a2018', 0.35); kit.keyLight(scene, { energy: 2.4, pos: [4, 7, 7], size: 6 }); kit.rimLight(scene, '#8fb6ff', 1.2);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), kit.tiles('#5f6266', '#45474b', 22)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  // wall with a doorway, the cylinder sits right behind it
  const wallM = concrete('#7b766e', 3, 5), R = 1.45, H = 2.7, gapW = 1.1;
  const wall = new THREE.Group(); scene.add(wall);
  for (const [w, h, x, y] of [[6, 4.5, -3.0 - gapW / 2 + 0, 2.25], [6, 4.5, 3.0 + gapW / 2, 2.25], [gapW, 4.5 - 2.4, 0, 2.4 + (4.5 - 2.4) / 2]]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.6), wallM); b.position.set(x, y, R + 0.3); b.receiveShadow = true; wall.add(b);
  }
  // cylinder = two thick sectors with a slot between them
  const cyl = new THREE.Group(); cyl.position.y = 0; scene.add(cyl);
  const half = Math.asin((gapW / 2) / R), cm = steel('#9aa2aa', 0.26);
  for (const a0 of [0, Math.PI]) {
    const s = new THREE.Shape(); s.moveTo(Math.cos(a0 + half) * R, Math.sin(a0 + half) * R);
    s.absarc(0, 0, R, a0 + half, a0 + Math.PI - half, false); s.lineTo(Math.cos(a0 + half) * R, Math.sin(a0 + half) * R);
    const g = new THREE.ExtrudeGeometry(s, { depth: H, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 2, curveSegments: 48 });
    g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, cm); m.castShadow = m.receiveShadow = true; cyl.add(m);
  }
  // initial: slot faces the camera (open); bolts ring on top
  const bolts = new THREE.Group(); cyl.add(bolts);
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.06, 12), steel('#c9ced3', 0.3));
    b.position.set(Math.cos(a) * (R - 0.15), H + 0.04, Math.sin(a) * (R - 0.15)); bolts.add(b); }
  // warm vault light through the slot
  const glow = new THREE.PointLight('#ffc670', 14, 8, 1.4); glow.position.set(0, 1.3, -2.5); scene.add(glow);
  const backPlate = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), new THREE.MeshStandardMaterial({ color: '#ffcf80', emissive: '#ffb347', emissiveIntensity: 1.2 }));
  backPlate.position.set(0, 1.4, -3); scene.add(backPlate);
  const g = await actor('Kyle', { height: 1.78 }); g.root.position.set(0.95, 0, R + 1.6); g.root.rotation.y = -0.7; scene.add(g.root);
  const sp = sparks(scene, { n: 160, origin: [0.5, 1.2, R + 0.65], speed: 3.5, up: 2, size: 0.035 });
  const rp = ripple(scene, [0, 0.02, R + 0.8], '#ffd27a');
  const tClose0 = dur * 0.25, tClose1 = dur * 0.72;
  return (t) => {
    const k = smooth((t - tClose0) / (tClose1 - tClose0));
    cyl.rotation.y = Math.PI / 2 + k * Math.PI / 2;     // sectors start left/right of the slot; turn 90 degrees to block it
    const p = track([[0, [-1.2, 1.5, 9.5]], [dur, [-0.4, 1.4, 7.2]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(0, 1.4, 0);
    const hit = pulse(t, tClose1 + 0.05, 0.35);
    shake(camera, t, 0.006 + 0.01 * (k > 0 && k < 1 ? 1 : 0), 0.07 * hit);
    g.rest(); g.breathe(t); g.blink(t, 2.6); g.look(-1.4, 0.2);
    g.feel('surprised', clamp((t - tClose1) / 0.2)); g.say(0.5 * clamp((t - tClose1) / 0.2), 0);
    g.arm(1, 0.2 + 0.6 * hit, 0.3 + 0.5 * hit, 1.2 * hit); g.arm(0, 0.15, 0, 0.3); g.lean(-0.1 * hit);
    g.update();
    sp(t - tClose1, 1.2); rp(t - tClose1, 0.7, 4);
    glow.intensity = 14 * (1 - k * 0.85);
  };
}

// 6. Along the cages: padlock, two combination dials and a seal click into place
export async function cages({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, back, track, easeIO, shake, pulse, clamp, ripple } = kit;
  post.bloom = 0.09; post.exposure = 0.82;
  const v = vault(kit, scene);
  const row = [];
  for (let i = 0; i < 7; i++) { const c = cage({ num: 60 + i, fill: 2, seed: 40 + i }); c.position.set((i - 3) * 2.35, 0, -1); scene.add(c); row.push(c); }
  const hero = row[3], parts = hero.userData.locks.userData.parts;
  const names = ['PADLOCK', 'COMBINATION LOCK', 'COMBINATION LOCK', "AUDITOR'S SEAL"];
  const tags = parts.map((p, i) => { const l = label(names[i], { h: 0.1, color: '#fff', bg: '#1f2733' }); scene.add(l); return l; });
  const T = (i) => dur * (0.22 + i * 0.16);
  return (t) => {
    const p = track([[0, [3.2, 1.7, 5.2]], [dur * 0.35, [0.9, 1.35, 2.9]], [dur, [0.75, 1.3, 2.6]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(hero.position.x + 0.7, 1.15, 0); shake(camera, t, 0.006);
    parts.forEach((pt, i) => {
      const k = back((t - T(i)) / 0.3); pt.scale.setScalar(Math.max(0.001, k));
      if (i === 1 || i === 2) pt.userData.knob.rotation.y = -(t - T(i)) * 9 * clamp(1 - (t - T(i)) / 0.8);
      if (i === 0) pt.userData.shackle.position.y = 0.07 + 0.05 * (1 - clamp((t - T(0) - 0.25) / 0.15));
      const wp = new THREE.Vector3(); pt.getWorldPosition(wp);
      tags[i].position.set(wp.x - 0.12 - tags[i].geometry.parameters.width / 2, wp.y, wp.z + 0.05); tags[i].scale.setScalar(Math.max(0.001, back((t - T(i) - 0.1) / 0.3)));
    });
    v.dust(t);
  };
}

// 7. Storage is free: a "$0" tag swings on the cage, then a bar moves and a fee coin pops
export async function fee({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, text3d, std, gold, barGeo, back, elastic, track, easeIO, easeOut, shake, sparks, clamp } = kit;
  post.bloom = 0.09; post.exposure = 0.8;
  const v = vault(kit, scene);
  const c = cage({ num: 88, fill: 2, seed: 9 }); c.position.set(0, 0, -0.8); scene.add(c);
  const hang = new THREE.Group(); hang.position.set(0.2, 2.4, 0.05); scene.add(hang);
  const str = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.4, 6), std('#ddd', 0.5)); str.position.y = -0.2; hang.add(str);
  const tag = new THREE.Mesh(new kit.RoundedBoxGeometry(0.9, 0.55, 0.03, 2, 0.05), std('#f5e6b8', 0.6)); tag.position.y = -0.65; hang.add(tag);
  const zero = text3d('$0', { size: 0.3, depth: 0.04, mat: std('#1f8a4c', 0.4) }); zero.position.set(0, -0.65, 0.04); hang.add(zero);
  const bar = new THREE.Mesh(barGeo(), gold()); bar.castShadow = true; bar.scale.setScalar(1.6); scene.add(bar);
  const coin = new THREE.Group(); scene.add(coin);
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.06, 40), std('#e0b13a', 0.25, 1)); disc.rotation.x = Math.PI / 2; coin.add(disc);
  const fee = text3d('FEE', { size: 0.13, depth: 0.03, mat: std('#5a3d00', 0.4) }); fee.position.z = 0.045; coin.add(fee);
  const sp = sparks(scene, { n: 80, origin: [0.9, 1.6, 0.9], speed: 2, up: 1.5, size: 0.03 });
  const b = await actor('Bizdude', { height: 1.8 }); b.root.position.set(-0.75, 0, 0.75); b.root.rotation.y = 0.45; scene.add(b.root);
  const tm = dur * 0.5;
  return (t) => {
    const p = track([[0, [0.0, 1.7, 5.2]], [dur, [0.3, 1.55, 4.4]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(0.1, 1.35, 0); shake(camera, t, 0.006);
    const sw = Math.exp(-t * 1.2) * Math.sin(t * 6) * 0.5; hang.rotation.z = sw; hang.scale.setScalar(Math.max(0.001, back(t / 0.35)));
    const k = easeOut((t - tm) / 0.6); bar.position.set(-0.3 + 1.2 * k, 0.35 + 0.9 * Math.sin(Math.PI * clamp(k)) * 0.6 + k * 0.5, 0.2 + 0.7 * k); bar.rotation.y = k * 0.6;
    coin.position.set(0.7, 1.75 + 0.15 * clamp(t - tm - 0.4), 0.95); coin.rotation.y = (t - tm) * 3;
    coin.scale.setScalar(Math.max(0.001, elastic((t - tm - 0.35) / 0.6)));
    b.rest(); b.breathe(t); b.blink(t, 2.7); b.talk(t, 1, 0.6);
    if (t < tm) b.arm(1, 0.7, 0.7, 0.5); else b.arm(0, 0.5, 1.0, 0.3);      // shows the free tag, then the moving bar
    b.update();
    sp(t - tm - 0.4, 1); v.dust(t);
  };
}

// 8. A worker wheels bars from Country A's cage to Country B's cage
export async function transfer({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, cart, barStack, track, easeIO, smooth, shake } = kit;
  post.bloom = 0.09; post.exposure = 0.82;
  const v = vault(kit, scene);
  const A = cage({ fill: 1, seed: 61 }), B = cage({ fill: 1, seed: 62 });
  A.position.set(-2.2, 0, -1.2); B.position.set(2.2, 0, -1.2); scene.add(A, B);
  const la = label('COUNTRY A', { h: 0.34, color: '#fff', bg: '#3d7dd9' }); la.position.set(-2.2, 2.75, -0.3); scene.add(la);
  const lb = label('COUNTRY B', { h: 0.34, color: '#fff', bg: '#d94b3d' }); lb.position.set(2.2, 2.75, -0.3); scene.add(lb);
  const w = await actor('Kyle', { height: 1.78 }); scene.add(w.root);
  const ct = cart(); scene.add(ct);
  const load = barStack([3, 2, 2]); load.position.set(0, 0.36, 0); ct.add(load);
  const x0 = -2.2, x1 = 2.0;
  return (t) => {
    const k = smooth((t - 0.2) / (dur - 0.6)), x = x0 + (x1 - x0) * k;
    ct.position.set(x + 0.55, 0, 0.6); w.root.position.set(x - 0.35, 0, 0.6); w.root.rotation.y = Math.PI / 2;
    w.rest(); w.walk(t, 1, k > 0.01 && k < 0.99 ? 1 : 0.1); w.arm(0, 0.12, 1.15, 0.45); w.arm(1, 0.12, 1.15, 0.45);
    w.lean(0.15); w.blink(t, 2.2); w.feel('happy', 0.5); w.update();
    const p = track([[0, [-1.5, 1.8, 6.6]], [dur, [1.3, 1.7, 6.4]]], t, easeIO);
    camera.position.copy(p); camera.lookAt(p.x * 0.8, 1.0, 0); shake(camera, t, 0.007);
    la.position.y = 2.75 + 0.03 * Math.sin(t * 3); lb.position.y = 2.75 + 0.03 * Math.sin(t * 3 + 1);
    v.dust(t);
  };
}

// 9. Top-down: footprints from cage A to cage B, then PAID
export async function steps({ THREE, scene, camera, kit, dur, post }) {
  const { cage, label, cart, barStack, back, track, easeIO, shake, std, sparks, ripple, character } = kit;
  post.bloom = 0.09; post.exposure = 0.85;
  const v = vault(kit, scene);
  const A = cage({ fill: 1, seed: 61 }), B = cage({ fill: 2, seed: 62 });
  A.position.set(-2.2, 0, -1.2); B.position.set(2.2, 0, -1.2); scene.add(A, B);
  const la = label('A', { h: 0.5, color: '#fff', bg: '#3d7dd9' }); la.rotation.x = -Math.PI / 2; la.position.set(-2.2, 2.5, -1.2); scene.add(la);
  const lb = label('B', { h: 0.5, color: '#fff', bg: '#d94b3d' }); lb.rotation.x = -Math.PI / 2; lb.position.set(2.2, 2.5, -1.2); scene.add(lb);
  const ct = cart(); ct.position.set(1.4, 0, 0.6); scene.add(ct); const ld = barStack([3, 2, 2]); ld.position.y = 0.36; ct.add(ld);
  const fm = std('#ffd27a', 0.5, 0, { emissive: '#ffb84a', emissiveIntensity: 1.2 });
  const prints = [];
  for (let i = 0; i < 7; i++) { const f = new THREE.Mesh(new THREE.CircleGeometry(0.11, 20), fm); f.scale.set(0.7, 1.3, 1); f.rotation.x = -Math.PI / 2; f.rotation.z = Math.PI / 2;
    f.position.set(-1.6 + i * 0.5, 0.012, 0.6 + (i % 2 ? 0.14 : -0.14)); scene.add(f); prints.push(f); }
  const paid = label('PAID ✓', { h: 0.55, color: '#fff', bg: '#1f8a4c' }); paid.rotation.x = -Math.PI / 2; paid.position.set(2.2, 2.62, -0.4); scene.add(paid);
  const rp = ripple(scene, [2.2, 0.02, -1.2], '#4cd187');
  return (t) => {
    const a = t * 0.12;
    camera.position.set(Math.sin(a) * 0.8, 10.5 - t * 0.35, 4.2); camera.lookAt(0, 0.5, -0.5); shake(camera, t, 0.005);
    prints.forEach((f, i) => f.scale.setScalar(Math.max(0.001, back((t - 0.2 - i * 0.16) / 0.25))) || f.scale.set(f.scale.x * 0.7, f.scale.y * 1.3, 1));
    const pk = back((t - 1.5) / 0.35); paid.scale.setScalar(Math.max(0.001, pk)); rp(t - 1.5, 0.9, 3.5);
    v.dust(t);
  };
}

// 10. Outro: hero bar stamped AH MARKETS, slow orbit, sparkles
export async function outro({ THREE, scene, camera, kit, dur, post }) {
  const { gold, barGeo, text3d, std, track, easeIO, shake, dust, sparks } = kit;
  post.bloom = 0.09; post.exposure = 0.85;
  scene.background = new THREE.Color('#0f0d0b');
  kit.hemi(scene, '#ffe2b8', '#1a120a', 0.3); kit.keyLight(scene, { energy: 1.3, pos: [-3, 5, -2], size: 3 }); kit.rimLight(scene, '#8fb6ff', 1.6, [4, 2, -4]);
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.0, 1.0, 48), std('#1d1b19', 0.35, 0.3)); ped.position.y = 0.5; ped.receiveShadow = true; scene.add(ped);
  const bar = new THREE.Mesh(barGeo(), gold()); bar.scale.setScalar(3.2); bar.position.y = 1.03; bar.castShadow = true; scene.add(bar);
  const stamp = text3d('AH MARKETS', { size: 0.075, depth: 0.012, mat: std('#6b4307', 0.5, 0.6), bevel: false }); stamp.rotation.x = -Math.PI / 2; stamp.position.set(0, 1.03 + 0.06 * 3.2 + 0.006, 0); scene.add(stamp);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), std('#141210', 0.25, 0.4)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const d = dust(scene, { n: 200, box: [4, 3, 4], center: [0, 1.6, 0], size: 0.02 });
  return (t) => {
    const a = -0.6 + t * 0.35, r = 3.2 - t * 0.2;
    camera.position.set(Math.sin(a) * r, 1.9 - t * 0.08, Math.cos(a) * r); camera.lookAt(0, 1.15, 0); shake(camera, t, 0.004);
    d(t);
  };
}
