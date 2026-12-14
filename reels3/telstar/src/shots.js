// "Why Was the Football Black and White?" (Telstar 1970) — AH FOOTBALL reel, three.js cast + body insides, timed to the voice
import * as THREE from 'three';
import { makePerson, RELAX, SKIN } from './person.js';
import { glow, toXray, tubeAlong, fleshMat, heart } from './gumprops.js';
import { sparks, streak } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { KIT, player, dress, runPose, pitch, stadium, nightSky, ball, goal, textPlane, ledPanel, canvasTex } from './fbprops.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0];
const w = (word, line, fb) => WORD[`${word}@${line}`] ?? fb;          // absolute time of a spoken word
const at = (abs, beat) => abs - B(beat);                                 // absolute -> local shot time
// [t0, t1, text, size]
export const LABELS = [
  [w('1970', 'l1', B(0) + 0.4), B(0) + 1.6, '1970', 110],
  [w('blackandwhite', 'l1', B(0) + 2.2), B(1) - 0.05, 'BLACK & WHITE TV', 54],
  [B(2) + 0.2, B(3) - 0.05, 'WHERE IS IT?!', 70],
  [w('thirtytwo', 'l4', B(3) + 1.6), B(4) - 0.05, '32 PANELS', 80],
  [w('twelve', 'l5', B(4) + 0.1), w('twenty', 'l5', B(4) + 1.4) - 0.05, '12 BLACK', 80],
  [w('twenty', 'l5', B(4) + 1.4), B(5) - 0.05, '20 WHITE', 80],
  [w('telstar', 'l8', B(7) + 0.9), B(8) - 0.05, 'TELSTAR', 90],
];



const DEF = { ...player(KIT.red), skin: SKIN.tan, hair: 0x1c120c, hairStyle: 'short', eyes: 0x4a3322 };
const STRIKER = { ...player(KIT.blue), skin: SKIN.brown, hair: 0x111111, hairStyle: 'short', eyes: 0x3a2a1a };
const SUB = { ...player(KIT.red), skin: SKIN.light, hair: 0xb07a2a, hairStyle: 'tousled', eyes: 0x3d6db5 };
const MID = { ...player(KIT.green), skin: SKIN.light, hair: 0x6a3a1a, hairStyle: 'tousled', eyes: 0x2f6a3a };   // the spitter (#8)
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
// living face: periodic blinks, small eye darts, brow micro-motion on top of each shot's expression
function face(p, t, f = {}) {
  const bl = Math.max(f.blink || 0, clamp(1 - Math.abs(((t + 0.7) % 2.6) - 1.3) / 0.07));
  const dart = Math.floor(t * 1.7), dx = Math.sin(dart * 12.9898) * 0.18, dy = Math.sin(dart * 78.233) * 0.08;
  const look = f.look ? [f.look[0] + dx * 0.4, f.look[1] + dy * 0.4] : [dx, dy];
  p.setFace({ ...f, blink: bl, look, brow: (f.brow || 0) + 0.12 * Math.sin(t * 3.1), worry: (f.worry || 0) + 0.08 * Math.max(0, Math.sin(t * 1.9)) });
}
const breathe = (t, k = 1, f = 2.2) => Math.sin(t * f) * 0.02 * k;
function pose(p, t, extra = {}, pant = 0) {
  const o = { ...RELAX, ...extra };
  o.chest = [(extra.chest?.[0] || 0) + breathe(t, 1 + pant * 3, 2.2 + pant * 4), extra.chest?.[1] || 0, extra.chest?.[2] || 0];
  p.setPose(o);
}
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
function arena(makeStage, opts = {}) {
  const scene = makeStage({ shadowSize: opts.shadow || 4, sunDir: [-8, 14, 9], sun: 2.2 });
  nightSky(scene); pitch(scene); const st = stadium(scene);
  scene.add(new THREE.AmbientLight(0x8fa6c8, 0.25));
  return { scene, st };
}
// bent-over, hands on knees, panting
const TIRED = pant => ({ spine: [0.55, 0, 0], chest: [0.15, 0, 0], neck: [-0.55, 0, 0], head: [-0.15, 0, 0],
  lHip: [-0.45, 0, 0.1], rHip: [-0.45, 0, -0.1], lKn: [0.45, 0, 0], rKn: [0.45, 0, 0], lAn: [-0.05, 0, -0.06], rAn: [-0.05, 0, 0.06],
  lSh: [-0.95, 0, 0.25], rSh: [-0.95, 0, -0.25], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0], drop: -0.1 + pant });
// sweat drops that fall from a head
function sweat(scene, n = 10) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xcff4ff, roughness: 0.05, transmission: 0, clearcoat: 1, emissive: 0x4fb8ff, emissiveIntensity: 0.35, transparent: true, opacity: 0.9 });
  const drops = []; for (let i = 0; i < n; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.009, 12, 10), m); d.scale.set(1, 1.5, 1); scene.add(d); drops.push(d); }
  return (head, t) => drops.forEach((d, i) => {
    const ph = (t * 0.9 + i / n) % 1, a = i * 2.39;
    const sd = i % 2 ? 1 : -1; d.position.set(head.x + sd * (0.1 + 0.015 * Math.sin(a)), head.y + 0.05 - ph * 0.3, head.z + 0.03 + 0.03 * Math.cos(a));
    d.visible = ph < 0.85;
  });
}



// ---------- the 1970 ball: white sphere, 12 black pentagons at the icosahedron's vertices, 20 hexagon seams ----------
function icoPoints() {
  const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position, verts = [], faces = [];
  const key = v => v.toArray().map(x => x.toFixed(3)).join();
  const seen = new Map();
  for (let i = 0; i < p.count; i++) { const v = V().fromBufferAttribute(p, i); if (!seen.has(key(v))) { seen.set(key(v), 1); verts.push(v.clone().normalize()); } }
  for (let i = 0; i < p.count; i += 3) faces.push(V().fromBufferAttribute(p, i).add(V().fromBufferAttribute(p, i + 1)).add(V().fromBufferAttribute(p, i + 2)).normalize());
  return { verts, faces };
}
const ICO = icoPoints();
function panelMesh(sides, r, mat) {
  const m = new THREE.Mesh(new THREE.CircleGeometry(r, sides), mat);
  const pos = m.geometry.attributes.position;           // bend the flat panel onto the sphere
  for (let i = 0; i < pos.count; i++) { const v = V(pos.getX(i), pos.getY(i), 1); v.normalize(); pos.setXYZ(i, v.x, v.y, v.z - 1.0); }
  m.geometry.computeVertexNormals(); return m;
}
function telstarBall(R = 0.5) {
  const g = new THREE.Group();
  const white = new THREE.MeshPhysicalMaterial({ color: 0xf4f1ea, roughness: 0.45, clearcoat: 0.6, side: THREE.DoubleSide });
  const black = new THREE.MeshPhysicalMaterial({ color: 0x141414, roughness: 0.4, clearcoat: 0.6, side: THREE.DoubleSide, emissive: 0xffd400, emissiveIntensity: 0 });
  const seamM = new THREE.MeshBasicMaterial({ color: 0x8a8a8a });
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.985, 64, 48), new THREE.MeshPhysicalMaterial({ color: 0x9a978f, roughness: 0.6 })); g.add(core);
  const pents = [], hexes = [];
  const place1 = (m, n, lift) => { const piv = new THREE.Group(); piv.quaternion.setFromUnitVectors(V(0, 0, 1), n); m.position.z = lift; piv.add(m); g.add(piv); return piv; };
  ICO.verts.forEach(n => { const m = panelMesh(5, 0.36, black); m.rotation.z = 0.31; pents.push(place1(m, n, 1.03)); });
  ICO.faces.forEach(n => { const m = panelMesh(6, 0.36, white); hexes.push(place1(m, n, 1.02)); });
  g.scale.setScalar(R); g.userData = { pents, hexes, black, white };
  return g;
}
// old brown leather ball (laced panels)
function brownBall(R = 0.11, col = 0x6d6a3a) {
  const t = canvasTex(256, 128, (c, W, H) => { c.fillStyle = '#' + new THREE.Color(col).getHexString(); c.fillRect(0, 0, W, H);
    c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 3; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(i * W / 6, 0); c.lineTo(i * W / 6 + 20, H); c.stroke(); } });
  return new THREE.Mesh(new THREE.SphereGeometry(R, 32, 24), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7 }));
}
// 1970 living room: wallpaper, sofa, rug, lamp, wooden TV set with a glowing screen
function livingRoom(scene) {
  const wall = canvasTex(512, 512, (c, W, H) => { c.fillStyle = '#c8742c'; c.fillRect(0, 0, W, H);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { c.fillStyle = (x + y) % 2 ? '#e09a3a' : '#a8561c'; c.beginPath(); c.arc(x * 64 + 32, y * 64 + 32, 22, 0, 7); c.fill(); c.fillStyle = '#f2c46a'; c.beginPath(); c.arc(x * 64 + 32, y * 64 + 32, 9, 0, 7); c.fill(); } }, [4, 2]);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(10, 5), new THREE.MeshStandardMaterial({ map: wall, roughness: 0.9 })); back.position.set(0, 2.5, -1.6); scene.add(back);
  const side = back.clone(); side.rotation.y = Math.PI / 2; side.position.set(-3, 2.5, 1); scene.add(side);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: 0.8 })); floor.rotation.x = -Math.PI / 2; floor.position.y = 0.002; floor.receiveShadow = true; scene.add(floor);
  const rug = new THREE.Mesh(new THREE.CircleGeometry(1.4, 48), new THREE.MeshStandardMaterial({ color: 0x3f6b3a, roughness: 1 })); rug.rotation.x = -Math.PI / 2; rug.position.set(0, 0.006, 0.9); scene.add(rug);
  const sofaM = new THREE.MeshStandardMaterial({ color: 0x7a3e1e, roughness: 0.85 });
  const sofa = new THREE.Group();
  const seat = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.42, 0.8), sofaM); seat.position.y = 0.21; sofa.add(seat);
  const bk = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.6, 0.22), sofaM); bk.position.set(0, 0.7, -0.3); sofa.add(bk);
  [-1, 1].forEach(s => { const arm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.6, 0.8), sofaM); arm.position.set(s * 1.1, 0.3, 0); sofa.add(arm); });
  sofa.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  sofa.position.set(0, 0, -0.9); scene.add(sofa);
  const lampL = new THREE.PointLight(0xffb060, 2.5, 6, 1.6); lampL.position.set(-1.6, 1.6, -0.9); scene.add(lampL);
  const shade = new THREE.Mesh(new THREE.ConeGeometry(0.25, 0.3, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xf6d080, emissive: 0xffa040, emissiveIntensity: 0.8, side: THREE.DoubleSide })); shade.position.set(-1.6, 1.6, -1.1); scene.add(shade);
  // TV: wooden cabinet, grey tube, legs
  const tv = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x6b4423, roughness: 0.5 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.7, 0.55), wood); box.position.y = 0.35; tv.add(box);
  const scrTex = canvasTex(320, 240, (c, W, H) => { c.fillStyle = '#7a7a7a'; c.fillRect(0, 0, W, H); for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? '#707070' : '#868686'; c.fillRect(0, i * H / 8, W, H / 8); }
    c.strokeStyle = '#c8c8c8'; c.lineWidth = 3; c.strokeRect(20, 20, W - 40, H - 40); c.beginPath(); c.arc(W / 2, H / 2, 30, 0, 7); c.stroke(); c.beginPath(); c.moveTo(W / 2, 20); c.lineTo(W / 2, H - 20); c.stroke(); });
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.46), new THREE.MeshBasicMaterial({ map: scrTex, toneMapped: false })); scr.position.set(-0.08, 0.37, 0.276); tv.add(scr);
  [0.3, 0.38].forEach((y, i) => { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 16), new THREE.MeshStandardMaterial({ color: 0xc0c0c0, metalness: 0.8, roughness: 0.3 })); k.rotation.x = Math.PI / 2; k.position.set(0.34, y + i * 0.08, 0.28); tv.add(k); });
  [[-0.35, -0.2], [0.35, -0.2], [-0.35, 0.2], [0.35, 0.2]].forEach(([x, z]) => { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.015, 0.35, 8), wood); l.position.set(x, -0.17, z); tv.add(l); });
  tv.position.set(0, 0.35, 1.9); tv.rotation.y = Math.PI; tv.traverse(o => { if (o.isMesh) o.castShadow = true; }); scene.add(tv);
  const glowL = new THREE.PointLight(0xbfd4ff, 3.0, 5, 1.6); glowL.position.set(0, 0.8, 1.55); scene.add(glowL);
  return { tv, scr, glowL };
}
const DAD = { kind: 'man', skin: SKIN.tan, hair: 0x2a1a10, hairStyle: 'short', shirt: 0xd8a640, pants: 0x5a4632, shoes: 0x2a1a10, eyes: 0x4a3322, sleeves: 'long' };
const KID = { kind: 'boy', skin: SKIN.light, hair: 0x7a4a1a, hairStyle: 'tousled', shirt: 0x2a7ad8, pants: 0x3a3a5a, shoes: 0x222222, eyes: 0x3d6db5 };
const SIT = { pelvis: [0, 0, 0], lHip: [-1.45, 0, 0.08], rHip: [-1.45, 0, -0.08], lKn: [1.45, 0, 0], rKn: [1.45, 0, 0], lSh: [0.25, 0, 0.12], rSh: [0.25, 0, -0.12], lEl: [-0.9, 0, 0], rEl: [-0.9, 0, 0] };
function family(scene) {
  const dad = makePerson(DAD), kid = makePerson(KID);
  dad.root.position.set(-0.45, 0.36, -0.95); kid.root.position.set(0.5, 0.36, -0.95);
  scene.add(dad.root, kid.root);
  return { dad, kid };
}
function roomScene(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [2, 5, 4], sun: 0.6 });
  scene.background = new THREE.Color(0x24140a); if (scene.userData.sky) scene.userData.sky.visible = false;
  const r = livingRoom(scene), f = family(scene);
  return { scene, ...r, ...f };
}

// ============ 0: 1970 living room, family glued to the black-and-white TV ============
function s_room({ makeStage }) {
  const R = roomScene(makeStage);
  const c = cam(40);
  const cut = 1.5;
  return { scene: R.scene, camera: c, update(t) {
    pose(R.dad, t, { ...SIT, spine: [0.25, 0, 0], neck: [0.1, 0, 0], lSh: [-0.4, 0, 0.1], lEl: [-1.6, 0, 0] });
    pose(R.kid, t, { ...SIT, spine: [0.35 + 0.05 * Math.sin(t * 3), 0, 0], lSh: [-0.6, 0, 0.2], rSh: [-0.6, 0, -0.2], lEl: [-1.4, 0, 0], rEl: [-1.4, 0, 0] });
    face(R.dad, t, { jaw: 0.1, brow: 0.2, look: [0.05, -0.1] });
    face(R.kid, t + 0.6, { jaw: 0.25, wide: 0.6, look: [-0.05, -0.1], o: 0.3 });
    R.glowL.intensity = 2.6 + 0.6 * Math.sin(t * 23) * Math.sin(t * 7);
    if (t < cut) { const k = smooth(t / cut);                  // from behind the TV: two lit faces
      place(c, [lerp(1.0, 0.8, k), 1.2, lerp(2.9, 2.5, k)], [0, 1.0, -0.9]); c.fov = 44; return { bloom: 0.6 }; }
    if (t > 3.4) {                                             // kid's face, lit by the flickering screen
      const hp = R.kid.headPos(), k2 = smooth(range(t, 3.4, 5.4));
      place(c, [hp.x - 0.15, hp.y - 0.05, hp.z + lerp(0.9, 0.7, k2)], [hp.x, hp.y - 0.04, hp.z]); c.fov = 32;
      return { bloom: 0.7 };
    }
    const k = smooth(range(t, cut, cut + 1.6));                // over the dad's shoulder onto the screen
    place(c, [0.02, 1.45, lerp(-1.45, -1.25, k)], [0, 0.72, 1.9]); c.fov = lerp(36, 28, k);
    return { bloom: 0.7 };
  } };
}
// pitch scene as seen ON the 1970 TV (graded b&w + scanlines in main.js)
function tvPitch(makeStage) {
  const scene = makeStage({ shadowSize: 8, sunDir: [-6, 12, 5], sun: 2.6 });
  pitch(scene); stadium(scene); scene.add(new THREE.AmbientLight(0xffffff, 0.3));
  return scene;
}
// ============ 1: on TV: brown ball melts into the grey grass ============
function s_tvgrey({ makeStage }) {
  const scene = tvPitch(makeStage);
  const p = dress(makePerson({ ...player(KIT.red), skin: SKIN.light, hair: 0x2a1a10, hairStyle: 'short' }), KIT.red, '9'); scene.add(p.root);
  const b = brownBall(0.13, 0x5b8a3a);                         // its grey tone on b&w = the grass tone: it vanishes
  scene.add(b);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    pose(p, t, runPose(t * 12, 0.9, 0.2), 0.5);
    p.root.position.set(-3 + t * 3.2, 0, 0); p.root.rotation.y = Math.PI / 2;
    const kick = 0.6;
    b.position.set(t < kick ? p.root.position.x + 0.45 : -3 + kick * 3.2 + 0.45 + (t - kick) * 9, 0.13, 0.05); b.rotation.z = -t * 20;
    const px = p.root.position.x; place(c, [px - 0.5, 3.0, 9.0], [px + 1.2, 0.4, 0]); c.fov = 26;
    return { bw: 1, tv: 1, bloom: 0.2 };
  } };
}
// ============ 2: "Where is it?": dad squints, leans at the screen, kid shrugs ============
function s_squint({ makeStage }) {
  const R = roomScene(makeStage);
  const c = cam(30);
  return { scene: R.scene, camera: c, update(t) {
    const lean = easeInOut(range(t, 0.1, 0.9));
    pose(R.dad, t, { ...SIT, spine: [0.25 + 0.45 * lean, 0, 0], neck: [0.15 * lean, 0, 0], head: [0, 0.1 * Math.sin(t * 5) * lean, 0], lSh: [-0.6, 0, 0.3], lEl: [-1.2, 0, 0] });
    pose(R.kid, t, { ...SIT, lSh: [-0.2, 0, 0.55 * lean], rSh: [-0.2, 0, -0.55 * lean], lEl: [-1.2, 0, 0], rEl: [-1.2, 0, 0], neck: [0, -0.3 * lean, 0.15 * lean] });
    face(R.dad, t, { brow: -0.9 * lean, worry: 0.3, jaw: 0.05, blink: 0.55 * lean, puff: 0 });
    face(R.kid, t + 1, { worry: 0.8 * lean, brow: 0.6 * lean, jaw: 0.15, look: [-0.5 * lean, 0] });
    R.glowL.intensity = 2.6 + 0.6 * Math.sin(t * 23) * Math.sin(t * 7);
    const hp = R.dad.headPos();
    place(c, [hp.x + 0.25, hp.y - 0.2, hp.z + lerp(1.5, 1.0, smooth(t / 2.2))], [hp.x, hp.y - 0.06, hp.z]); c.fov = 32;
    return { bloom: 0.6 };
  } };
}
// ============ 3: 32 panels fly in and build the new ball ============
function studio(makeStage) {
  const scene = makeStage({ shadowSize: 3, sunDir: [-3, 6, 4], sun: 2.2 });
  scene.background = new THREE.Color(0x0b1220); if (scene.userData.sky) scene.userData.sky.visible = false;
  const spot = glow(0x3a6cff, 6); spot.position.set(0, 0.6, -3); scene.add(spot);
  return scene;
}
function s_build({ makeStage }) {
  const scene = studio(makeStage);
  const b = telstarBall(0.55); b.position.set(0, 0.75, 0); scene.add(b);
  const all = [...b.userData.pents, ...b.userData.hexes];
  const start = all.map((p, i) => ({ q: p.quaternion.clone(), off: V(Math.sin(i * 2.1) * 6, Math.cos(i * 1.3) * 5, Math.sin(i * 0.7) * 4), d: (i % 32) / 32 }));
  const core = b.children[0];
  const c = cam(36);
  const tN = at(w('thirtytwo', 'l4', B(3) + 1.6), 3);
  return { scene, camera: c, update(t) {
    all.forEach((p, i) => { const s = start[i], u = easeOut(range(t, 0.1 + s.d * 1.3, 0.6 + s.d * 1.3));
      p.position.copy(s.off).multiplyScalar((1 - u) * 0.7); p.rotation.set(0, 0, 0); p.quaternion.copy(s.q); p.rotateZ((1 - u) * 6); });
    core.visible = t > 1.4;
    b.rotation.set(0.3, t * 0.9, 0.1);
    b.scale.setScalar(0.55 * (1 + 0.08 * Math.max(0, 1 - Math.abs(t - tN) / 0.2)));
    place(c, [0, 0.95, lerp(4.2, 3.2, smooth(t / 2.6))], [0, 0.75, 0]); c.fov = 36;
    return { bloom: 0.9 };
  } };
}
// ============ 4: 12 black pentagons glow, then 20 white hexagons pop ============
function s_count({ makeStage }) {
  const scene = studio(makeStage);
  const b = telstarBall(0.62); b.position.set(0, 0.75, 0); scene.add(b);
  const c = cam(34);
  const t12 = at(w('twelve', 'l5', B(4) + 0.1), 4), t20 = at(w('twenty', 'l5', B(4) + 1.4), 4);
  return { scene, camera: c, update(t) {
    b.rotation.set(0.35, t * 1.1 + 0.4, 0.1);
    const pk = range(t, t12, t12 + 0.15) * (1 - range(t, t20 - 0.1, t20 + 0.2));
    b.userData.black.emissiveIntensity = 0.9 * pk * (0.7 + 0.3 * Math.sin(t * 14));
    b.userData.pents.forEach((p, i) => p.children[0].scale.setScalar(1 + 0.25 * pk * Math.max(0, Math.sin(t * 9 - i))));
    b.userData.hexes.forEach((p, i) => { const k = range(t, t20 + i * 0.02, t20 + 0.2 + i * 0.02); p.children[0].position.z = 1.02 + 0.12 * Math.sin(k * Math.PI); });
    place(c, [0.4, 0.95, 2.9], [0, 0.75, 0]); c.fov = 34;
    return { bloom: 1.0 };
  } };
}
// ============ 5: on TV again: the new ball flickers as it spins - easy to follow ============
function s_tvspin({ makeStage }) {
  const scene = tvPitch(makeStage);
  const p = dress(makePerson({ ...player(KIT.blue), skin: SKIN.brown, hair: 0x111111, hairStyle: 'short' }), KIT.blue, '10'); scene.add(p.root);
  const b = telstarBall(0.13); scene.add(b);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    pose(p, t, runPose(t * 12, 0.9, 0.2), 0.5);
    p.root.position.set(-3 + t * 3.0, 0, 0.3); p.root.rotation.y = Math.PI / 2;
    b.position.set(p.root.position.x + 0.5 + 0.25 * Math.abs(Math.sin(t * 6)), 0.13, 0.35); b.rotation.set(0, 0, -t * 14);
    place(c, [b.position.x - 0.6, 1.4, 4.2], [b.position.x, 0.3, 0.3]); c.fov = 24;
    return { bw: 1, tv: 1, bloom: 0.2 };
  } };
}
// ============ 6: back in the room: they can follow it! kid cheers, dad grins ============
function s_found({ makeStage }) {
  const R = roomScene(makeStage);
  const c = cam(36);
  return { scene: R.scene, camera: c, update(t) {
    const up = easeOut(range(t, 0.15, 0.6));
    pose(R.kid, t, { ...SIT, spine: [-0.1 * up, 0, 0], lSh: [-2.6 * up, 0, 0.3], rSh: [-2.6 * up, 0, -0.3], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0] });
    R.kid.root.position.y = 0.36 + 0.06 * Math.abs(Math.sin(t * 8)) * up;
    pose(R.dad, t, { ...SIT, spine: [0.1, 0, 0], rSh: [-1.2 * up, 0, -0.2], rEl: [-0.4, 0, 0] });
    face(R.kid, t, { smile: 1 * up, jaw: 0.6 * up, wide: 0.5, brow: 0.6 * up });
    face(R.dad, t + 0.4, { smile: 0.8 * range(t, 0.4, 0.9), brow: 0.4, jaw: 0.2 * up });
    R.glowL.intensity = 2.8 + 0.6 * Math.sin(t * 23);
    place(c, [0.55, 1.0, lerp(2.5, 2.1, smooth(t / 2))], [0.25, 1.0, -0.95]); c.fov = 40;
    return { bloom: 0.7 };
  } };
}
// ============ 7: Telstar satellite over the Earth beaming TV ============
function s_sat({ makeStage }) {
  const scene = makeStage({ shadowSize: 3, sunDir: [5, 3, 4], sun: 2.6 });
  scene.background = new THREE.Color(0x02030a); if (scene.userData.sky) scene.userData.sky.visible = false;
  const stars = new THREE.Points(new THREE.BufferGeometry().setFromPoints(Array.from({ length: 900 }, (_, i) => V(Math.sin(i * 12.9) * 40, Math.sin(i * 78.2) * 40, -30 - (i % 7) * 3))), new THREE.PointsMaterial({ color: 0xffffff, size: 0.12 }));
  scene.add(stars);
  const earthT = canvasTex(1024, 512, (c, W, H) => { c.fillStyle = '#1c5fbf'; c.fillRect(0, 0, W, H); c.fillStyle = '#3f9a4a';
    for (let i = 0; i < 26; i++) { c.beginPath(); c.ellipse((i * 137) % W, 80 + (i * 61) % (H - 160), 40 + (i % 5) * 18, 25 + (i % 3) * 15, i, 0, 7); c.fill(); }
    c.fillStyle = 'rgba(255,255,255,0.55)'; for (let i = 0; i < 40; i++) { c.beginPath(); c.ellipse((i * 97) % W, (i * 53) % H, 50, 8, 0, 0, 7); c.fill(); } });
  const earth = new THREE.Mesh(new THREE.SphereGeometry(4, 64, 48), new THREE.MeshStandardMaterial({ map: earthT, roughness: 0.8 })); earth.position.set(0, -4.6, -2); scene.add(earth);
  const atm = glow(0x6fb6ff, 10.5); atm.position.copy(earth.position); scene.add(atm);
  // Telstar 1: a faceted sphere with a band of solar cells and an antenna
  const sat = new THREE.Group();
  const body = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35, 1), new THREE.MeshPhysicalMaterial({ color: 0x2a3a6a, metalness: 0.6, roughness: 0.3, flatShading: true })); sat.add(body);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.08, 32), new THREE.MeshStandardMaterial({ color: 0xc8c8d0, metalness: 0.9, roughness: 0.2 })); sat.add(band);
  const ant = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 0.01, 0.4, 8), band.material); ant.position.y = 0.5; sat.add(ant);
  sat.position.set(0.2, 1.1, 0); scene.add(sat);
  const beams = []; for (let i = 0; i < 10; i++) { const s = streak(0x9ff0ff); scene.add(s); beams.push(s); }
  const c = cam(40);
  return { scene, camera: c, update(t) {
    sat.rotation.set(0.3, t * 1.2, 0.2); earth.rotation.y = t * 0.05;
    beams.forEach((s, i) => { const u = ((t * 1.4 + i / 10) % 1), a = sat.position, bP = V(-1.2 + i * 0.25, -0.2, -0.8);
      const p0 = a.clone().lerp(bP, u), p1 = a.clone().lerp(bP, Math.min(1, u + 0.12)); s.set(p0, p1, 0.008, 0.9 * Math.sin(u * Math.PI)); });
    place(c, [lerp(1.6, 1.2, smooth(t / 2.6)), 1.4, lerp(3.4, 2.8, smooth(t / 2.6))], [0.1, 0.7, 0]); c.fov = 40;
    return { bloom: 1.0 };
  } };
}
// ============ 8: the black-and-white ball becomes the picture of football: icons pop around the hero ball ============
function iconTex(kind) {
  return canvasTex(256, 256, (c, W, H) => {
    const ball = (x, y, r) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.fillStyle = '#111';
      const pent = (px, py, pr) => { c.beginPath(); for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + k * 2 * Math.PI / 5; c.lineTo(px + Math.cos(a) * pr, py + Math.sin(a) * pr); } c.fill(); };
      pent(x, y, r * 0.3); for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + k * 2 * Math.PI / 5; pent(x + Math.cos(a) * r * 0.78, y + Math.sin(a) * r * 0.78, r * 0.2); }
      c.strokeStyle = '#111'; c.lineWidth = r * 0.06; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); };
    if (kind === 'sign') { c.fillStyle = '#1a5fd0'; c.fillRect(16, 16, W - 32, H - 32); c.strokeStyle = '#fff'; c.lineWidth = 10; c.strokeRect(26, 26, W - 52, H - 52); ball(W / 2, H / 2, 70); }
    else if (kind === 'phone') { c.fillStyle = '#222'; c.fillRect(64, 8, 128, 240); c.fillStyle = '#3fae5a'; c.fillRect(74, 30, 108, 196); ball(W / 2, H / 2, 40); }
    else if (kind === 'cake') { c.fillStyle = '#f6c6d8'; c.fillRect(30, 130, 196, 100); c.fillStyle = '#fff'; c.fillRect(30, 120, 196, 20); ball(W / 2, 90, 55); }
    else if (kind === 'pin') { c.fillStyle = '#d8232a'; c.beginPath(); c.arc(W / 2, H / 2, 110, 0, 7); c.fill(); ball(W / 2, H / 2, 80); }
    else { c.fillStyle = '#ffd400'; c.beginPath(); c.arc(W / 2, H / 2, 110, 0, 7); c.fill(); ball(W / 2, H / 2, 80); }
  });
}
function s_icon({ makeStage }) {
  const scene = studio(makeStage);
  const b = telstarBall(0.5); b.position.set(0, 0.8, 0); scene.add(b);
  const kinds = ['sign', 'phone', 'cake', 'pin', 'badge', 'sign', 'pin', 'badge'];
  const icons = kinds.map((k, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(0.55, 0.55), new THREE.MeshBasicMaterial({ map: iconTex(k), transparent: true, toneMapped: false }));
    const a = i / kinds.length * Math.PI * 2; m.userData.p = V(Math.cos(a) * 1.05, 0.8 + Math.sin(a) * 1.55, -0.2); scene.add(m); return m; });
  const c = cam(40);
  return { scene, camera: c, update(t) {
    b.rotation.set(0.3, t * 1.3, 0.1);
    icons.forEach((m, i) => { const u = easeOut(range(t, 0.2 + i * 0.18, 0.5 + i * 0.18)); m.position.copy(b.position).lerp(m.userData.p, u); m.scale.setScalar(Math.max(0.001, u * (1 + 0.06 * Math.sin(t * 5 + i)))); m.rotation.z = 0.15 * Math.sin(t * 2 + i); });
    place(c, [0, 0.85, lerp(4.4, 3.9, smooth(t / 3))], [0, 0.8, 0]); c.fov = 40;
    return { bloom: 0.9 };
  } };
}

const FN = [s_room, s_tvgrey, s_squint, s_build, s_count, s_tvspin, s_found, s_sat, s_icon];
// in-shot cuts (local seconds): each gets a zoom punch + whoosh
export const INCUTS = { 0: [1.5, 3.4] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
