// "TWO CLICKS" - 2-minute 16:9 action film (fiction, 17 Dec 2026). D-Day night: a young paratrooper's plane is hit, he lands
// by a burning church in a flooded field, hides from a German patrol, clicks once and gets the WRONG answer from a young German
// holding a dead trooper's cricket. A shell lands; the German saves him, clicks twice and walks away. Dawn: his own men answer.
// ?pass=look|normal (normal = line pass for the cel ink lines composited in tools/comp_movie.py)
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { m1Helmet, blastFX } from './trenchkit.js';
import { flames, cloud } from './kitchen.js';
import { glowTexture, rng } from './textures.js';
import { moonWorld, parachute, c47, clicker, soundRings, m1Rifle } from './clickerkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { MT } from './mtiming.js';

await loadCast(['real_dad', 'real_teen'], { scared: './assets/kimodo/scared.bvh', walk_in: './assets/kimodo/walk_in.bvh', sprint: './assets/kimodo/fb_sprint.bvh', fall: './assets/kimodo/hc_fall.bvh', creep: './assets/kimodo/fb_creep.bvh', sneak: './assets/kimodo/sneak.bvh', grab: './assets/kimodo/tc_grab.bvh', shoved: './assets/kimodo/tc_shoved.bvh', photo: './assets/kimodo/tc_photo.bvh', drag: './assets/kimodo/tc_drag.bvh' });
const HAS = k => !!CLIPS[k];
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'look';
export const DURATION = MT.dur;
export const CAPTIONS = [];
export const LABELS = [];
export const FADES = [];

const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const blinkAt = (t, list) => list.reduce((b, x) => Math.max(b, clamp(1 - Math.abs(t - x) / 0.07)), 0);
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const antic = (u, back = 0.1, s = 1.4) => u <= 0 ? 0 : u < 0.25 ? -back * Math.sin(u / 0.25 * Math.PI / 2) : -back + (1 + back) * backOut((u - 0.25) / 0.75, s);
function turn(t, keys) { let yaw = 0, pit = 0, py = 0, pp = 0;
  for (const [t0, y, p, dur = 0.5] of keys) { if (t < t0) break; const k = antic(range(t, t0, t0 + dur)); yaw = py + (y - py) * k; pit = pp + (p - pp) * k; py = y; pp = p; }
  return [yaw, pit]; }
// face: idle micro-moves + blinks + lip sync from this speaker's voice envelope at global time T
function face(p, who, T, f = {}, seed = 1) {
  const R = s => Math.sin(T * (1.3 + s) + seed * 7.1) * Math.sin(T * (0.7 + s * 0.4) + seed);
  const E = MT.env[who] || [], i = Math.min(E.length - 1, Math.round(T * 30)), en = E[i] || 0, en2 = E[Math.max(0, i - 2)] || 0;
  const lk = f.look || [0, 0];
  p.setFace({ ...f, jaw: Math.min(0.7, en * 0.55) + (f.jaw || 0), o: Math.max(0, en2 - en) * 0.7 + 0.12 * en * (0.5 + 0.5 * Math.sin(T * 17)), brow: (f.brow || 0) + R(1.1) * 0.08 + 0.12 * en,
    look: [lk[0] + R(0.9) * 0.04, lk[1] + R(0.4) * 0.03], blink: Math.max(f.blink || 0, blinkAt((T + seed * 0.37) % 3.1, [2.4])) });
}
function trooper(who, at, ry, tint) {
  const p = makeReal({ who, height: who === 'real_teen' ? 1.76 : 1.8, idle: [0.4, 0.1], iris: tint === GREY ? 0x6a8aa8 : who === 'real_teen' ? 0x4a3220 : 0x5a3a20 });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = tint; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.9; } });
  if (p.M.skin) p.M.skin.color = new THREE.Color(tint === GREY ? 0xf4e4dc : who === 'real_dad' ? 0xe0c4ae : 0xffffff);
  const h = m1Helmet(p); h.strap(tint !== GREY); if (tint === GREY) stahlhelm(h);
  p.root.position.copy(at); p.root.rotation.y = ry; const holder = new THREE.Group(); holder.add(p.root);
  return { p, h, holder };
}
function captainBars(S) {   // two silver bars on the helmet front
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0xe8e8e0, metalness: 0.85, roughness: 0.25 });
  for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.0045, 0.03, 0.004), m); b.position.x = sx * 0.006; g.add(b); }
  g.userData.noClip = true; S.h.helmet.add(g); g.position.set(0, 0.035, 0.17); g.rotation.x = -0.35;
}
function pose(S, t, { yaw = 0, pitch = 0, lean = 0, clip = null, from = 0, speed = 1 } = {}) {
  const p = S.p; p.tick(t); p.useClip(clip, from, speed);
  if (clip) p.setPose({ ...RELAX });
  else p.setPose({ ...RELAX, spine: [lean, yaw * 0.25, 0], chest: [Math.sin(t * 2.6) * 0.025, yaw * 0.35, 0], neck: [pitch * 0.6, yaw * 0.9, 0], head: [pitch * 0.6, yaw * 0.9, 0] });
}
function hideFX(w) { if (PASS === 'normal') w.scene.traverse(o => { if (o.userData.hideN) o.visible = false; }); }
const MOON = (o = {}) => PASS === 'normal' ? { raw: true, linear: true } : ({ exposure: 1.75, bloom: 0.55, ...o });
function overBarrel(w, c, S, other, { dist = 0.95, side = 0.16, up = 0.0 } = {}) {
  const h = S.p.headPos(), o = other.p.headPos(); const dir = o.clone().sub(h).setY(0).normalize(), right = V(-dir.z, 0, dir.x);
  const pos = h.clone().addScaledVector(dir, dist).addScaledVector(right, side).add(V(0, up - 0.03, 0)); const look = h.clone().add(V(0, -0.05, 0));
  place(c, pos.toArray(), look.toArray()); w.fill.position.copy(pos).add(V(0, 0.25, 0)); w.fill.intensity = 1.6;
}
const T0 = name => MT.shots.find(s => s[2] === name)[0];

const GREY = '#5e6862', OLIVE = '#a09a70', OLIVE2 = '#8f8a62';
const R0 = rng(77);
function hideN(o) { o.userData.hideN = true; return o; }
// German Stahlhelm: swap the M1 shell for a flared coal-scuttle shape, field grey, no rim tube
function stahlhelm(h) {
  const prof = [[0, 1], [0.34, 0.97], [0.6, 0.87], [0.8, 0.68], [0.9, 0.46], [0.95, 0.24], [0.97, 0.02], [1.04, -0.14], [1.2, -0.3], [1.36, -0.38]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(prof, 72); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), rr = Math.hypot(x, z) || 1, sx = x / rr, cz = z / rr; const low = 1 - clamp(y / 0.9);
    P.setY(i, y - (0.6 * sx * sx + 0.45 * Math.max(0, -cz)) * low * 0.9 + 0.1 * Math.max(0, cz) * low); }
  g.computeVertexNormals(); h.shell.geometry = g;
  h.shell.material = new THREE.MeshStandardMaterial({ color: 0x4c5048, roughness: 0.7, metalness: 0.25, side: THREE.DoubleSide });
  h.helmet.children.forEach(o => { if (o !== h.shell) o.visible = false; }); for (const k of ['hL', 'hR', 'frame', 'strapC', 'buckle', 'under']) if (h[k] && h[k].isObject3D) h[k].visible = false;
}
function fireSprites(n = 14, w = 1, h = 1, seed = 5) {
  const g = new THREE.Group(); const r = rng(seed); const T1 = glowTexture('rgba(255,200,110,1)', 'rgba(255,80,10,0)'), T2 = glowTexture('rgba(255,120,40,0.9)', 'rgba(180,30,0,0)'); const S = [];
  for (let i = 0; i < n; i++) { const s = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: i % 3 ? T2 : T1, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }))); s.userData.p = [(r() - 0.5) * w, r(), (r() - 0.5) * w * 0.5, 0.6 + r() * 0.8, r() * 6]; g.add(s); S.push(s); }
  g.userData.update = (t, c, k = 1) => { g.visible = k > 0.01; S.forEach(s => { const [x, y0, z, sp, ph] = s.userData.p; const a = ((t * sp * 0.9 + ph) % 1); s.position.set(x * (1 - a * 0.5), a * h, z); const sc = (0.5 + 0.5 * Math.sin(a * Math.PI)) * h * 0.55 * (0.8 + 0.3 * Math.sin(t * 13 + ph)); s.scale.set(sc * 0.8, sc, 1); s.material.opacity = k * Math.sin(a * Math.PI) * 0.9; }); };
  return g;
}
// the German boy's photo of his mother (sepia, worn, handwriting)
function photoCard() {
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 340; const x = cv.getContext('2d');
  x.fillStyle = '#efe6d2'; x.fillRect(0, 0, 256, 340); const gr = x.createLinearGradient(0, 0, 0, 260); gr.addColorStop(0, '#8a7458'); gr.addColorStop(1, '#4a3a2a'); x.fillStyle = gr; x.fillRect(16, 16, 224, 250);
  x.fillStyle = '#2e2218'; x.beginPath(); x.ellipse(128, 120, 46, 58, 0, 0, 7); x.fill(); x.fillStyle = '#c8aa86'; x.beginPath(); x.ellipse(128, 128, 34, 44, 0, 0, 7); x.fill();
  x.fillStyle = '#3a2c20'; x.beginPath(); x.ellipse(128, 260, 80, 70, 0, Math.PI, 0); x.fill(); x.fillStyle = '#e8dcc0'; x.fillRect(118, 196, 20, 30);
  x.fillStyle = '#5a4030'; x.beginPath(); x.arc(114, 124, 3, 0, 7); x.arc(142, 124, 3, 0, 7); x.fill(); x.strokeStyle = '#7a4a3a'; x.lineWidth = 2; x.beginPath(); x.arc(128, 146, 9, 0.2, Math.PI - 0.2); x.stroke();
  x.font = 'italic 28px serif'; x.fillStyle = '#2a2a60'; x.fillText('Mutti, 1943', 50, 310);
  for (let i = 0; i < 1500; i++) { x.fillStyle = `rgba(80,60,40,${Math.random() * 0.08})`; x.fillRect(Math.random() * 256, Math.random() * 340, 2, 2); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.12), new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, side: THREE.DoubleSide }));
}
// torch: spot light + soft additive beam cone
function torch(scene) {
  const g = new THREE.Group(); const body = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.16, 12), new THREE.MeshStandardMaterial({ color: 0x2a2a26, roughness: 0.6, metalness: 0.5 })); body.rotation.x = Math.PI / 2; g.add(body);
  const sp = new THREE.SpotLight(0xfff1d6, 0, 24, 0.2, 0.5, 1.2); sp.castShadow = true; sp.shadow.mapSize.set(1024, 1024); sp.position.set(0, 0, 0.09); g.add(sp); const tg = new THREE.Object3D(); tg.position.set(0, 0, 5); g.add(tg); sp.target = tg;
  const L = 7, cg = new THREE.CylinderGeometry(0.03, 1.2, L, 32, 1, true); cg.translate(0, -L / 2, 0); cg.rotateX(-Math.PI / 2);
  const cm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { k: { value: 1 } },
    vertexShader: 'varying float vz; varying vec3 n; varying vec3 vv; void main(){ vz = position.z; n = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vv = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
    fragmentShader: `uniform float k; varying float vz; varying vec3 n; varying vec3 vv; void main(){ float a = (1.0 - vz / ${L.toFixed(1)}) * pow(abs(dot(n, vv)), 1.5); gl_FragColor = vec4(vec3(1.0,0.93,0.8) * a * 0.12 * k, a * 0.12 * k); }` });
  const cone = hideN(new THREE.Mesh(cg, cm)); cone.position.z = 0.08; g.add(cone); const lens = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,250,235,1)', 'rgba(255,220,160,0)'), blending: THREE.AdditiveBlending, depthWrite: false })));
  lens.scale.setScalar(0.09); lens.position.z = 0.1; g.add(lens); scene.add(g);
  g.set = (on) => { sp.intensity = 30 * on; cone.material.uniforms.k.value = on; cone.visible = lens.visible = on > 0.01 && PASS !== 'normal'; };
  g.aim = (from, to) => { g.position.copy(from); g.lookAt(to); };
  return g;
}
// stone church with a burning roof and steeple (the orange key light of the whole field)
const CH = V(-7, 0, 17);
function church(scene) {
  const g = new THREE.Group(); g.position.copy(CH); g.rotation.y = 0.35; scene.add(g);
  const stone = new THREE.MeshStandardMaterial({ color: 0x8a8378, roughness: 0.95 }), dark = new THREE.MeshStandardMaterial({ color: 0x24201c, roughness: 1 });
  const nave = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 11), stone); nave.position.y = 2.5; g.add(nave);
  const roofG = new THREE.CylinderGeometry(3.2, 3.2, 11.4, 3, 1); roofG.rotateX(Math.PI / 2); const roof = new THREE.Mesh(roofG, dark); roof.scale.set(0.95, 0.55, 1); roof.position.y = 5.9; roof.rotation.z = Math.PI / 6 * 3; g.add(roof);
  const tower = new THREE.Mesh(new THREE.BoxGeometry(2.6, 10, 2.6), stone); tower.position.set(0, 5, -6.5); g.add(tower);
  const spire = new THREE.Mesh(new THREE.ConeGeometry(1.9, 6, 4), dark); spire.position.set(0, 13, -6.5); spire.rotation.y = Math.PI / 4; g.add(spire);
  for (const z of [-3, 0, 3]) for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.2), new THREE.MeshBasicMaterial({ color: 0xff8a30 })); w.position.set(s * 2.51, 2.8, z); w.rotation.y = s * Math.PI / 2; g.add(w); }
  [nave, roof, tower, spire].forEach(m => { m.castShadow = m.receiveShadow = true; });
  const F = []; for (let i = 0; i < 6; i++) { const f = fireSprites(10, 2.2, 3.2, i + 3); f.position.set((i % 2 ? 1 : -1) * 0.8, 6.0, -4 + i * 1.7); g.add(hideN(f)); F.push(f); }
  const sf = fireSprites(10, 1.8, 3.5, 21); sf.position.set(0, 9.8, -6.5); g.add(hideN(sf)); F.push(sf);
  const smoke = []; const smT = glowTexture('rgba(30,26,24,0.8)', 'rgba(30,26,24,0)');
  for (let i = 0; i < 26; i++) { const s = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: smT, transparent: true, depthWrite: false }))); s.userData.p = [R0() * 6, (R0() - 0.5) * 3, -6 + R0() * 11, 0.5 + R0()]; g.add(s); smoke.push(s); }
  const light = new THREE.PointLight(0xff8a3a, 140, 60, 1.6); light.position.set(2, 9, 0); g.add(light); light.castShadow = true; light.shadow.mapSize.set(1024, 1024);
  const glow = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,150,60,0.7)', 'rgba(255,90,20,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false }))); glow.scale.set(26, 18, 1); glow.position.set(0, 8, -2); g.add(glow);
  return { g, light, spirePos: () => g.localToWorld(V(0, 12.2, -6.5)), update(t, c, k = 1) {
    F.forEach((f, i) => f.userData.update(t + i, c, k));
    smoke.forEach(s => { const [ph, dx, z, sp] = s.userData.p; const a = ((t * 0.12 * sp + ph / 6) % 1); s.position.set(dx + a * 6, 7 + a * 16, z); s.scale.setScalar(3 + a * 9); s.material.opacity = 0.75 * Math.sin(a * Math.PI); });
    light.intensity = k * (130 + 30 * Math.sin(t * 11) * Math.sin(t * 4.3) + 15 * Math.sin(t * 27)); glow.material.opacity = 0.18 * k; } };
}
// tracer streams: bullets as short bright lines flying from a source toward aim points
function tracers(scene, n = 40, color = 0xff7a3a) {
  const pos = new Float32Array(n * 6), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const L = hideN(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, linewidth: 2 }))); L.frustumCulled = false; scene.add(L);
  L.fire = (t, src, aimAt, { rate = 14, speed = 120, spread = 0.6, on = 1 } = {}) => {   // aimAt(tf) -> target point for a bullet fired at tf
    for (let i = 0; i < n; i++) { const tf = Math.floor(t * rate) / rate - i / rate; const a = t - tf; const tgt = aimAt(tf), d = tgt.clone().sub(src); const D = d.length(); d.normalize();
      const j = V(Math.sin(tf * 91.7), Math.sin(tf * 37.1) * 0.6, Math.sin(tf * 53.3)).multiplyScalar(spread);
      const s = a * speed; if (on < 1 && (Math.sin(tf * 13.3) * 0.5 + 0.5) > on || s > D + 1) { pos.fill(0, i * 6, i * 6 + 6); continue; }
      const p0 = src.clone().addScaledVector(d, s).add(j.clone().multiplyScalar(s / D)), p1 = p0.clone().addScaledVector(d, -2.2); pos.set([p0.x, p0.y, p0.z, p1.x, p1.y, p1.z], i * 6); }
    g.attributes.position.needsUpdate = true; };
  return L;
}
// water splashes: white puffs that jump and fall
function splashes(scene, n = 12) {
  const T = glowTexture('rgba(220,232,255,0.95)', 'rgba(200,215,240,0)'); const S = [];
  for (let i = 0; i < n; i++) { const s = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: T, transparent: true, depthWrite: false }))); scene.add(s); S.push(s); }
  return { hit(list, t) {   // list = [[t0, pos, size]]
    S.forEach((s, i) => { const h = list[i]; if (!h) { s.visible = false; return; } const a = t - h[0], sz = h[2] || 1; s.visible = a > 0 && a < 0.8; if (!s.visible) return;
      const k = a / 0.8; s.position.copy(h[1]).add(V(0, sz * 0.9 * Math.sin(k * Math.PI), 0)); s.scale.set(sz * (0.4 + k * 0.6), sz * (1.4 - k * 0.5), 1); s.material.opacity = 0.9 * (1 - k); }); } };
}
function flare(scene) {
  const L = new THREE.PointLight(0xfff0d0, 0, 120, 1.1); L.castShadow = true; L.shadow.mapSize.set(1024, 1024); scene.add(L);
  const s = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,255,240,1)', 'rgba(255,220,150,0)'), blending: THREE.AdditiveBlending, depthWrite: false, fog: false }))); scene.add(s);
  return { set(t, k, at = V(6, 22, 16)) { L.position.copy(at).add(V(-t * 0.6, -t * 0.9, 0)); s.position.copy(L.position); L.intensity = k * (650 + 110 * Math.sin(t * 23) * Math.sin(t * 9)); s.visible = k > 0.01; s.scale.setScalar(1.4 + 0.2 * Math.sin(t * 19)); } };
}
// rifle held at the shoulder, both hands on it, aimed at a point
function holdRifle(S, aim, rifle, jit = 0) {
  const sh = S.p.B.RightArm.getWorldPosition(V()), d = aim.clone().sub(sh).normalize(); const o = sh.clone().addScaledVector(d, 0.6).add(V(0, -0.04, 0));
  rifle.position.copy(o); rifle.lookAt(o.clone().add(d)); rifle.rotation.z += jit; rifle.updateMatrixWorld(true);
  S.p.reach('r', rifle.localToWorld(V(0.0, -0.03, -0.12))); S.p.reach('l', rifle.localToWorld(V(-0.02, 0.0, 0.38)));
}
// ---- flooded field world: water, reeds, burning church, the private (P) and the German (G) ----
const P0 = V(0, 0, 4), G0 = V(0.4, 0, 7.4), WATER = 0.42;
function field(makeStage, { dawn = false, ger = true, patrol = 0 } = {}) {
  const scene = makeStage({ shadowSize: 10, sunDir: [-3, 9, 7], sun: 1.2 }); const F = moonWorld(scene);
  const wn = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = 'rgb(128,128,255)'; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 900; i++) { const r = 4 + R0() * 18; const gr = x.createRadialGradient(R0() * 256, R0() * 256, 0, R0() * 256, R0() * 256, r); x.fillStyle = `rgba(${100 + R0() * 56 | 0},${100 + R0() * 56 | 0},255,0.25)`; x.beginPath(); x.arc(R0() * 256, R0() * 256, r, 0, 7); x.fill(); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 30); return t; })();
  const water = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({ color: dawn ? 0x5a6470 : 0x0b1420, roughness: 0.06, metalness: 0.85, normalMap: wn, normalScale: new THREE.Vector2(0.35, 0.35), transparent: true, opacity: 0.94 }));
  water.rotation.x = -Math.PI / 2; water.position.set(0, WATER, 18); water.receiveShadow = true; scene.add(water);
  // reeds clumps
  const rG = new THREE.PlaneGeometry(0.025, 1.1, 1, 4); rG.translate(0, 0.55, 0); { const p = rG.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setX(i, p.getX(i) * (1 - y / 1.2)); p.setZ(i, y * y * 0.15); } }
  const reeds = new THREE.InstancedMesh(rG, new THREE.MeshStandardMaterial({ color: dawn ? 0x6a7048 : 0x3a4428, roughness: 0.8, side: THREE.DoubleSide }), 3000); const M = new THREE.Matrix4(), q = new THREE.Quaternion(); let n = 0;
  for (const [cx, cz, cnt] of [[1.8, 3.2, 500], [-1.6, 6.5, 400], [2.6, 8.4, 500], [-3, 2.5, 350], [0.9, 9.6, 400], [5, 6, 400], [-5, 9, 450]]) for (let i = 0; i < cnt && n < 3000; i++) { const a = R0() * 6.28, d = Math.sqrt(R0()) * 1.1;
    q.setFromEuler(new THREE.Euler((R0() - 0.5) * 0.5, R0() * 6.28, (R0() - 0.5) * 0.3)); const s = 0.7 + R0() * 0.8; M.compose(V(cx + Math.cos(a) * d, WATER - 0.1, cz + Math.sin(a) * d), q, V(s, s, s)); reeds.setMatrixAt(n++, M); }
  reeds.count = n; reeds.castShadow = true; scene.add(reeds); const rm = []; for (let i = 0; i < n; i++) { const m = new THREE.Matrix4(); reeds.getMatrixAt(i, m); rm.push(m); }
  const Z0 = new THREE.Matrix4().makeScale(0, 0, 0), rp = V(); reeds.clearNear = (cp, rad = 2.2, fw = null, len = 7, half = 0.55) => { let fx = 0, fz = 0; if (fw) { const l = Math.hypot(fw.x, fw.z) || 1; fx = fw.x / l; fz = fw.z / l; }
    for (let i = 0; i < n; i++) { rp.setFromMatrixPosition(rm[i]); const dx = rp.x - cp.x, dz = rp.z - cp.z; let hide = Math.hypot(dx, dz) < rad;
      if (!hide && fw) { const a = dx * fx + dz * fz; if (a > 0 && a < len && Math.abs(dx * fz - dz * fx) < half + a * 0.05) hide = true; }
      reeds.setMatrixAt(i, hide ? Z0 : rm[i]); } reeds.instanceMatrix.needsUpdate = true; };
  const C = church(scene);
  const P = trooper('real_teen', P0.clone(), 0, OLIVE); scene.add(P.holder);
  const G = trooper('real_dad', G0.clone(), Math.PI, GREY); scene.add(G.holder); G.holder.visible = ger;
  const pats = []; for (let i = 0; i < patrol; i++) { const T = trooper('real_dad', V(3 + i * 1.6, 0, 9 + i), -Math.PI / 2, GREY); scene.add(T.holder); pats.push(T); }
  const rifP = m1Rifle(), rifG = m1Rifle(); scene.add(rifP, rifG); rifP.visible = rifG.visible = false;
  const fill = new THREE.PointLight(dawn ? 0xffe0c0 : 0x9ab4ff, 0, 4, 1.6); scene.add(fill);
  if (dawn) { const u = scene.userData.sky.material.uniforms; u.top.value.set(0x3a5478); u.mid.value.set(0x8a98b0); u.horizon.value.set(0xf0b890); scene.fog = new THREE.FogExp2(0xa8b0bc, 0.03);
    const key = scene.userData.key; key.color.set(0xffd2a8); key.intensity = 2.4; key.position.set(-10, 4, 12); scene.environmentIntensity = 0.7;
    scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xc0ccdc); h.intensity = 1.2; }); }
  if (PASS === 'normal') { scene.overrideMaterial = new THREE.MeshNormalMaterial(); scene.fog = null; scene.userData.sky.visible = false; scene.background = new THREE.Color(0);
    scene.traverse(o => { if (o.isSprite || o.isLine || o.isLineSegments || o.isPoints) o.userData.hideN = true; }); }
  return { scene, F, water, wn, C, P, G, pats, rifP, rifG, fill, dawn, reeds,
    tick(t, c, k = 1) { F.update(t); wn.offset.set(t * 0.01, t * 0.013); C.update(t, c, dawn ? 0.25 : k); if (dawn) C.light.intensity *= 0.3; hideFX(this); } };
}
const LOOK = (o = {}) => PASS === 'normal' ? { raw: true, linear: true } : ({ exposure: 1.6, bloom: 0.6, ...o });
const wPos = (S, side = 'r') => S.p.j[side === 'r' ? 'rWr' : 'lWr'].getWorldPosition(V());
const headOf = S => S.p.headPos();
// lying face-up in the water (cold open + after the blast): rotate the holder around the head point
function lie(S, at, yaw = 0) { S.p.root.position.set(0, 0, 0); S.p.root.rotation.y = 0; S.holder.position.copy(at); S.holder.rotation.set(-Math.PI / 2, 0, 0, 'YXZ'); S.holder.rotation.y = yaw; }
function stand(S, at, ry) { S.holder.position.set(0, 0, 0); S.holder.rotation.set(0, 0, 0); S.p.root.position.copy(at); S.p.root.rotation.y = ry; }

// ---------- plane interior ----------
function plane(makeStage) {
  const scene = makeStage({ shadowSize: 6, sunDir: [-3, 9, 7], sun: 0.4 });
  const u = scene.userData.sky.material.uniforms; u.top.value.set(0x03060f); u.mid.value.set(0x0a1226); u.horizon.value.set(0x1a2440); u.floorC.value.set(0x05070a);
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x404858); h.intensity = 0.35; }); scene.userData.key.intensity = 0.2; scene.environmentIntensity = 0.15;
  scene.children.filter(o => o.isDirectionalLight && o !== scene.userData.key).forEach(d => { d.intensity = 0.1; });
  const skin = new THREE.MeshStandardMaterial({ color: 0x4a5040, roughness: 0.85, metalness: 0.15, side: THREE.BackSide });
  for (let x = -6; x < 6; x += 0.5) { const door = x >= 2.6 && x < 3.6; const cg = door ? new THREE.CylinderGeometry(1.3, 1.3, 0.5, 40, 1, true, Math.PI + 0.7, Math.PI * 2 - 1.4) : new THREE.CylinderGeometry(1.3, 1.3, 0.5, 40, 1, true);
    cg.rotateZ(Math.PI / 2); const m = new THREE.Mesh(cg, skin); m.position.set(x + 0.25, 0.9, 0); m.receiveShadow = true; scene.add(m);
    if (!door) { const rib = new THREE.Mesh(new THREE.TorusGeometry(1.27, 0.03, 6, 40), new THREE.MeshStandardMaterial({ color: 0x2c3028, roughness: 0.85, metalness: 0.2 })); rib.rotation.y = Math.PI / 2; rib.position.set(x, 0.9, 0); scene.add(rib); } }
  const floor = new THREE.Mesh(new THREE.BoxGeometry(12, 0.1, 2.2), new THREE.MeshStandardMaterial({ color: 0x2a2a24, roughness: 0.8 })); floor.position.y = -0.05; floor.receiveShadow = true; scene.add(floor);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(8, 0.06, 0.4), new THREE.MeshStandardMaterial({ color: 0x5a4a30, roughness: 0.7 })); b.position.set(-1.5, 0.45, s * 0.95); scene.add(b); }
  const cable = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 10, 6), new THREE.MeshStandardMaterial({ color: 0x8a8a80, metalness: 0.8, roughness: 0.3 })); cable.rotation.z = Math.PI / 2; cable.position.set(-0.5, 1.95, 0.25); scene.add(cable);
  const red = new THREE.PointLight(0xff2a1a, 4, 9, 1.4); const amb = new THREE.PointLight(0x8a9ab8, 4, 10, 1.2); amb.position.set(-0.5, 1.8, 0.6); scene.add(amb); red.position.set(3.9, 1.7, -0.6); scene.add(red);
  const redS = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(255,60,40,1)', 'rgba(255,0,0,0)'), blending: THREE.AdditiveBlending, depthWrite: false }))); redS.scale.setScalar(0.35); redS.position.set(3.85, 1.75, -1.05); scene.add(redS);
  const men = []; const xs = [2.4, 1.6, 0.8, 0.0, -0.8];
  xs.forEach((x, i) => { const S = trooper(i === 1 ? 'real_teen' : 'real_dad', V(x, 0, -0.1), Math.PI / 2, i % 2 ? OLIVE : OLIVE2); scene.add(S.holder); men.push(S); });
  const SG = trooper('real_dad', V(3.75, 0, 0.45), -Math.PI / 2 - 0.5, OLIVE2); scene.add(SG.holder);
  const lines = []; for (const S of men) { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(), V()]), new THREE.LineBasicMaterial({ color: 0xc8c0a0 })); scene.add(l); lines.push(l); }
  const hit = new THREE.PointLight(0xffc080, 0, 8, 1.3); hit.position.set(1.0, 1.5, 1.2); scene.add(hit);
  const holes = []; for (let i = 0; i < 9; i++) { const s = hideN(new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture('rgba(190,210,255,1)', 'rgba(120,150,220,0)'), blending: THREE.AdditiveBlending, depthWrite: false }))); s.position.set(0.4 + R0() * 1.4, 1.1 + R0() * 0.8, 1.2); s.scale.setScalar(0.06 + R0() * 0.06); s.visible = false; scene.add(s); holes.push(s); }
  const sp = new Float32Array(60 * 3), spg = new THREE.BufferGeometry(); spg.setAttribute('position', new THREE.BufferAttribute(sp, 3)); const spk = hideN(new THREE.Points(spg, new THREE.PointsMaterial({ color: 0xffd090, size: 0.03, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }))); spk.frustumCulled = false; scene.add(spk);
  const sv = [...Array(60)].map(() => V((R0() - 0.5) * 3, R0() * 3, -R0() * 3));
  const outT = tracers(scene, 30, 0xff9a40);
  const flash = new THREE.PointLight(0xffb070, 0, 30, 1.2); flash.position.set(3, 1, -4); scene.add(flash);
  if (PASS === 'normal') { scene.overrideMaterial = new THREE.MeshNormalMaterial(); scene.fog = null; scene.userData.sky.visible = false; scene.background = new THREE.Color(0);
    scene.traverse(o => { if (o.isSprite || o.isLine || o.isLineSegments || o.isPoints) o.userData.hideN = true; }); }
  return { scene, men, SG, red, hit, holes, spk, sp, spg, sv, outT, flash,
    tick(t, T, hitAt = 99) { hideFX(this);
      men.forEach((S, i) => { if (S.holder.visible) { const p = S.p.B.RightArm.getWorldPosition(V()).add(V(0, 0.15, 0)); lines[i].geometry.setFromPoints([p, V(p.x - 0.1, 1.95, 0.25)]); lines[i].visible = PASS !== 'normal'; } else lines[i].visible = false; });
      const a = t - hitAt; hit.intensity = a > 0 ? 220 * Math.exp(-a * 6) : 0; holes.forEach(h => { h.visible = a > 0 && PASS !== 'normal'; });
      for (let i = 0; i < 60; i++) { const v = sv[i]; const p = a > 0 && a < 1.2 ? V(1.0 + v.x * a, 1.5 + v.y * a - 4.9 * a * a, 1.1 + v.z * a) : V(0, -9, 0); sp.set([p.x, p.y, p.z], i * 3); } spg.attributes.position.needsUpdate = true;
      flash.intensity = 60 * Math.max(0, Math.sin(T * 3.1) * Math.sin(T * 7.7)) ** 6;
      outT.fire(T, V(30, -40, -30), tf => V(-10 + (tf * 7 % 20), 30, -8 - (tf * 5 % 6)), { rate: 10, speed: 90, spread: 2 });
    } };
}

// ---------- shot builders (local time t) ----------
const SHOTB0 = {
  coldFace({ makeStage }) {   // a face half under black water; a torch beam crawls toward it
    const w = field(makeStage, { patrol: 0 }); const c = cam(30); const T = torch(w.scene); const t0 = T0('coldFace');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 50, c, 0.8);
      lie(w.P, V(0, WATER - 0.06, 4.2)); pose(w.P, t, { pitch: -0.1 }); face(w.P.p, 'PVT', t0 + t, { wide: 0.7, brow: -0.4, worry: 0.6, look: [0.2, 0.25], jaw: 0.0 }, 2);
      stand(w.G, V(0.55, 0, 3.6), -Math.PI / 2 - 0.4); pose(w.G, t, { pitch: 0.45 });
      const h = headOf(w.P); const beam = h.clone().add(V(lerp(1.6, 0.05, easeInOut(range(t, 0, 3.4))), 0, lerp(0.9, 0, easeInOut(range(t, 0, 3.4)))));
      T.aim(wPos(w.G).add(V(0, 0.05, 0)), beam); w.G.p.reach('r', V(0.55, 1.15, 3.85)); T.aim(wPos(w.G), beam); T.set(0.3);
      c.up.set(0, 0, -1); place(c, [h.x + 0.08, h.y + lerp(0.62, 0.45, easeInOut(range(t, 0, 3.5))), h.z + 0.22], [h.x, h.y, h.z + 0.02]); addShake(c, t, 0.3, 1);
      w.fill.intensity = 0; return LOOK({ exposure: 1.4, dof: { focus: 0.7, aperture: 0.003, maxblur: 0.012 } }); } };
  },
  coldBoot({ makeStage }) {   // water level: a German boot plants beside his head, the torch light above
    const w = field(makeStage); const c = cam(34); const T = torch(w.scene);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 54, c, 0.8);
      lie(w.P, V(0, WATER - 0.06, 4.2)); pose(w.P, t); stand(w.G, V(0.55, 0, lerp(3.2, 3.6, easeOut(range(t, 0, 0.8)))), -Math.PI / 2 - 0.4); pose(w.G, t, { clip: 'sneak', from: 1.0, speed: 0.6, pitch: 0.4 });
      T.aim(wPos(w.G), headOf(w.P).add(V(0.3, 0, 0.2))); T.set(1);
      const h = headOf(w.P); place(c, [h.x - 0.9, WATER + 0.12, h.z + 0.9], [0.5, 0.75, 3.6]); addShake(c, t, 0.4, 2);
      return LOOK({ exposure: 1.45 }); } };
  },
  coldBeam({ makeStage }) {   // top-down: the beam slides over his face; he does not breathe
    const w = field(makeStage); const c = cam(28); const T = torch(w.scene); const t0 = T0('coldBeam');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 57, c, 0.8);
      lie(w.P, V(0, WATER - 0.06, 4.2)); pose(w.P, t); face(w.P.p, 'PVT', t0 + t, { wide: 0.8, brow: -0.3, worry: 0.7, look: [0.0, 0.3] }, 2);
      stand(w.G, V(0.55, 0, 3.6), -Math.PI / 2 - 0.4); pose(w.G, t, { pitch: 0.5 });
      const h = headOf(w.P); T.aim(wPos(w.G), h.clone().add(V(lerp(-0.5, 0.6, range(t, 0, 2.5)), 0, 0.15))); T.set(0.35);
      place(c, [h.x + 0.05, h.y + 1.0, h.z + 0.25], [h.x, h.y, h.z]); c.fov = lerp(30, 22, easeInOut(range(t, 0, 2.5)));
      return LOOK({ exposure: 1.35 }); } };
  },
  planeA({ makeStage }) {   // C-47 interior, red light, men hook up, flak flashes in the door
    const w = plane(makeStage); const c = cam(40); const t0 = T0('planeA');
    return { scene: w.scene, camera: c, update(t) { w.tick(t, t0 + t);
      w.men.forEach((S, i) => { pose(S, t + i, { pitch: 0.05 * Math.sin(t * 3 + i), yaw: 0.1 * Math.sin(t * 2 + i * 2) }); face(S.p, 'X', t0 + t, { brow: -0.4, worry: 0.3 }, i); });
      pose(w.SG, t, { yaw: 0.1 }); face(w.SG.p, 'SGT', t0 + t, { brow: -0.6, wide: 0.3 }, 5);
      const k = easeInOut(range(t, 0, 5)); place(c, [lerp(-2.6, -2.0, k), 1.55, lerp(0.75, 0.6, k)], [3.2, 1.35, -0.3]); addShake(c, t, 2.2, 3);
      return LOOK({ exposure: 1.5, bloom: 0.7 }); } };
  },
  planeFace({ makeStage }) {   // the private: sweat, eyes on the red light
    const w = plane(makeStage); const c = cam(30); const t0 = T0('planeFace'); const S = w.men[1];
    return { scene: w.scene, camera: c, update(t) { w.tick(t, t0 + t); w.men.forEach((M, i) => pose(M, t + i)); pose(w.SG, t);
      pose(S, t, { pitch: -0.08, yaw: 0.15 * Math.sin(t * 1.3) }); face(S.p, 'PVT', t0 + t, { brow: -0.3, worry: 0.8, wide: 0.4, look: [0.15, 0.1] }, 2);
      const h = headOf(S); place(c, [h.x + 0.62, h.y + 0.02, h.z + 0.28], [h.x, h.y - 0.02, h.z]); addShake(c, t, 1.4, 4); w.men[0].holder.visible = false;
      return LOOK({ exposure: 1.6, dof: { focus: 0.68, aperture: 0.004, maxblur: 0.012 } }); } };
  },
  planeHit({ makeStage }) {   // flak punches through the fuselage: sparks, moonlight holes, the man in front drops
    const w = plane(makeStage); const c = cam(36); const t0 = T0('planeHit'); const HIT = 0.7;
    return { scene: w.scene, camera: c, update(t) { w.tick(t, t0 + t, HIT); const a = t - HIT;
      w.men.forEach((S, i) => pose(S, t + i, a > 0 ? { clip: i === 0 ? 'fall' : 'scared', from: i === 0 ? 0.2 : -0.1 * i, speed: i === 0 ? 1.3 : 1 } : {}));
      face(w.men[1].p, 'PVT', t0 + t, { brow: -0.8, wide: a > 0 ? 0.9 : 0.3, worry: 0.6 }, 2); pose(w.SG, t, a > 0 ? { clip: 'scared', from: 0 } : {});
      place(c, [-1.6, 1.45, 0.7], [2.2, 1.2, 0.0]); addShake(c, t, 1.5 + (a > 0 ? 14 * Math.exp(-a * 2.5) : 0), 5);
      return LOOK({ exposure: 1.5, bloom: 0.9 }); } };
  },
  planeDoor({ makeStage }) {   // the sergeant screams GO; the private goes out the door into tracer fire
    const w = plane(makeStage); const c = cam(34); const t0 = T0('planeDoor'); const S = w.men[1];
    return { scene: w.scene, camera: c, update(t) { w.tick(t, t0 + t, -5); w.men[0].holder.visible = false;
      const k = easeIn(range(t, 1.5, 2.6)); const p = V(lerp(2.0, 3.1, easeInOut(range(t, 0.2, 1.5))), -2.5 * k * k, lerp(-0.1, -0.5, range(t, 0.2, 1.5)) - 3 * k);
      S.p.root.position.copy(p); S.p.root.rotation.y = lerp(Math.PI / 2, Math.PI, range(t, 0.8, 1.6)); pose(S, t, { pitch: -0.1 }); face(S.p, 'PVT', t0 + t, { brow: -0.8, wide: 0.6 }, 2);
      w.men.slice(2).forEach((M, i) => pose(M, t + i)); pose(w.SG, t, { yaw: -0.3, pitch: 0.1 }); face(w.SG.p, 'SGT', t0 + t, { brow: -0.8, wide: 0.5 }, 5);
      place(c, [1.4, 1.5, 0.75], [3.4, 1.25, -0.6]); addShake(c, t, 2.5, 6);
      return LOOK({ exposure: 1.5, bloom: 0.8 }); } };
  },
  fall({ makeStage }) {   // under the canopy: tracers rise around him, a burning C-47 roars overhead
    const w = field(makeStage, { ger: false }); const c = cam(42); const t0 = T0('fall'); const L = parachute({ color: 0xd8d2b8, trooper: false }); L.scale.setScalar(0.75); w.scene.add(L);
    const pl = c47(); w.scene.add(pl); const pf = fireSprites(12, 1.5, 3, 9); pl.add(hideN(pf)); pf.position.set(2.4, 0.2, 4.2);
    const tr = tracers(w.scene, 50, 0xff8a40); const tr2 = tracers(w.scene, 30, 0x9aff9a);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 60, c);
      const y = lerp(22, 15, t / 5.5); L.position.set(3 - t * 0.3, y, 6); L.rotation.z = Math.sin(t * 1.5) * 0.1;
      stand(w.P, V(L.position.x, y - 4.96, 6), -0.4); w.P.p.root.rotation.z = -L.rotation.z; pose(w.P, t, { pitch: 0.4, yaw: Math.sin(t * 1.3) * 0.6 }); face(w.P.p, 'PVT', t0 + t, { brow: -0.7, wide: 0.8, worry: 0.6, look: [0, 0.4] }, 2);
      pl.position.set(-40 + t * 18, y + 9, 2); pl.rotation.z = -0.15;
      tr.fire(t + 3, V(20, 0, 30), tf => V(L.position.x + Math.sin(tf * 3) * 6, y + 2 + Math.cos(tf * 2) * 4, 6 + Math.sin(tf * 5) * 3), { rate: 14, speed: 70, spread: 3 });
      tr2.fire(t + 1, V(-25, 0, 35), tf => V(L.position.x - 4, y + 6, 4), { rate: 9, speed: 70, spread: 5 });
      const h = headOf(w.P); pf.userData.update(t, c, 1);
      place(c, [h.x - 2.2, h.y - 0.6, h.z + 2.6], [h.x, h.y + 0.6, h.z]); addShake(c, t, 2.5, 7);
      return LOOK({ exposure: 1.55, bloom: 0.9 }); } };
  },
  church({ makeStage }) {   // the canopy drifts into the burning steeple and snags
    const w = field(makeStage, { ger: false }); const c = cam(40); const L = parachute({ color: 0xd8d2b8, trooper: false }); L.scale.setScalar(0.75); w.scene.add(L);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 66, c);
      const sp = w.C.spirePos(); const k = easeOut(range(t, 0, 3.0)); const snag = t > 3.0;
      const top = V(lerp(sp.x + 7, sp.x + 0.6, k), lerp(sp.y + 6, sp.y + 1.2, k), lerp(sp.z + 5, sp.z + 0.5, k)); L.position.copy(top).add(V(0, -1, 0));
      L.rotation.set(snag ? 0.9 : 0, 0, snag ? -0.6 * easeOut(range(t, 3, 3.6)) : Math.sin(t) * 0.1);
      const sw = snag ? Math.sin((t - 3) * 3.2) * 0.25 * Math.exp(-(t - 3) * 0.8) : 0; stand(w.P, V(top.x + sw * 2 + 0.5, top.y - 4.6 - (snag ? 0.6 * easeOut(range(t, 3, 3.4)) : 0), top.z + 0.8), -0.8);
      pose(w.P, t, snag ? { clip: 'scared', from: -3 } : { pitch: 0.3 }); const h = headOf(w.P);
      place(c, [sp.x + 9, sp.y - 3.5, sp.z + 11], [lerp(top.x, sp.x, 0.5), sp.y - 2, sp.z]); addShake(c, t, 1.4 + (t > 3 && t < 3.5 ? 6 : 0), 8);
      return LOOK({ exposure: 1.5, bloom: 0.85 }); } };
  },
  hang({ makeStage }) {   // hanging off the steeple, fire roaring above: he jerks at the risers
    const w = field(makeStage, { ger: false }); const c = cam(32); const t0 = T0('hang');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 71, c);
      const sp = w.C.spirePos(); const sw = Math.sin(t * 4.5) * 0.08 + (t > 2.5 ? Math.sin(t * 13) * 0.04 : 0); stand(w.P, V(sp.x + 1.0 + sw, sp.y - 5.4, sp.z + 1.2), -0.7);
      pose(w.P, t, { pitch: 0.5, yaw: Math.sin(t * 3) * 0.3 }); face(w.P.p, 'PVT', t0 + t, { brow: -0.9, worry: 0.5, look: [0, 0.5] }, 2);
      w.P.p.reach('r', headOf(w.P).add(V(0.12, 0.45, 0.05))); w.P.p.reach('l', headOf(w.P).add(V(-0.12, 0.42 + sw, 0.05)));
      const h = headOf(w.P); place(c, [h.x + 0.9, h.y - 0.8, h.z + 1.0], [h.x, h.y + 0.25, h.z]); addShake(c, t, 1.2, 9);
      return LOOK({ exposure: 1.45, bloom: 0.85, dof: { focus: 1.9, aperture: 0.002, maxblur: 0.01 } }); } };
  },
  drop({ makeStage }) {   // the risers give: he falls into black water, a column of spray
    const w = field(makeStage, { ger: false }); const c = cam(38); const SP = splashes(w.scene, 6);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 75, c);
      const sp = w.C.spirePos(); const k = range(t, 0.3, 1.25); const y = sp.y - 5.4 - (sp.y - 5.4 - (WATER - 1.6)) * k * k;
      stand(w.P, V(sp.x + 1.0, Math.max(y, WATER - 1.6), sp.z + 1.2), -0.7); pose(w.P, t, { clip: 'scared', from: 0.5 });
      const hz = V(sp.x + 1.0, WATER, sp.z + 1.2), ts = 1.25;
      SP.hit([[ts, hz, 1.6], [ts + 0.05, hz.clone().add(V(0.4, 0, 0.2)), 1.1], [ts + 0.08, hz.clone().add(V(-0.4, 0, -0.2)), 1.2], [ts + 0.15, hz.clone().add(V(0, 0, 0.5)), 0.8]], t);
      place(c, [hz.x + 5, WATER + 0.6, hz.z - 4], [hz.x, lerp(sp.y - 4, WATER + 0.6, easeInOut(range(t, 0, 1.4))), hz.z]); addShake(c, t, 1 + (t > ts && t < ts + 0.4 ? 8 : 0), 10);
      return LOOK({ exposure: 1.5, bloom: 0.8 }); } };
  },
  flare({ makeStage }) {   // he stands up soaked; a flare pops and the whole field turns white
    const w = field(makeStage, { ger: false }); const c = cam(34); const t0 = T0('flare'); const FL = flare(w.scene);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 78, c); FL.set(t, easeOut(range(t, 0.6, 1.0)));
      stand(w.P, P0.clone(), 0.3); pose(w.P, t, { pitch: lerp(0, 0.55, easeOut(range(t, 0.8, 1.4))), yaw: 0.2 }); face(w.P.p, 'PVT', t0 + t, { brow: -0.6, wide: 0.9, worry: 0.6, look: [0.1, 0.5] }, 2);
      const h = headOf(w.P); place(c, [h.x + 0.8, h.y - 0.35, h.z + 1.3], [h.x, h.y + 0.05, h.z]); c.fov = lerp(34, 28, range(t, 0, 4)); addShake(c, t, 1, 11);
      return LOOK({ exposure: lerp(1.5, 1.0, range(t, 0.6, 1.2)), bloom: 0.6 }); } };
  },
  mgRun({ makeStage }) {   // machine gun from the hedge: bullets walk across the water after him as he runs
    const w = field(makeStage, { ger: false }); const c = cam(40); const FL = flare(w.scene); const tr = tracers(w.scene, 40, 0xff6a2a); const SP = splashes(w.scene, 24);
    const src = V(-12, 1.2, 24);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 82, c); FL.set(t + 4, 1);
      const x = lerp(1.2, -4.6, t / 5.5); stand(w.P, V(x, 0, 4.6 + Math.sin(t * 2) * 0.2), -Math.PI / 2); pose(w.P, t, { clip: 'sprint', from: 0.2, speed: 0.85 });
      const aim = tf => V(lerp(1.2, -4.6, tf / 5.5) + 1.8 - Math.min(1.6, tf * 0.35), WATER, 4.6 + Math.sin(tf * 9) * 0.6);
      tr.fire(t, src, aim, { rate: 16, speed: 110, spread: 0.2 });
      const hits = []; for (let i = 0; i < 24; i++) { const tf = Math.floor(t * 16) / 16 - i / 16 + 0.2; hits.push([tf + 0.25, aim(tf), 0.7]); } SP.hit(hits, t);
      place(c, [x + 1.6, 1.15, 0.9], [x - 0.6, 0.9, 4.6]); addShake(c, t, 2.4, 12);
      return LOOK({ exposure: 1.2, bloom: 0.85 }); } };
  },
  dive({ makeStage }) {   // he throws himself flat into the reeds; torches appear on the hedge line
    const w = field(makeStage, { ger: false, patrol: 2 }); const c = cam(36); const SP = splashes(w.scene, 6); const T1 = torch(w.scene), T2 = torch(w.scene);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 88, c);
      const k = easeIn(range(t, 0.2, 0.8)); stand(w.P, V(-4.6, -1.3 * k, 4.6), -Math.PI / 2); pose(w.P, t, { clip: 'scared', from: 0.3 }); SP.hit([[0.75, V(-4.6, WATER, 4.6), 2.2], [0.8, V(-4.3, WATER, 4.8), 1.5]], t);
      w.pats.forEach((S, i) => { stand(S, V(2 - i * 1.4, 0, 11 + i * 0.6), Math.PI + 0.4); pose(S, t + i, { clip: 'sneak', from: i, speed: 0.5 }); });
      T1.aim(wPos(w.pats[0]), V(-3 + t, WATER, 6)); T1.set(range(t, 1.0, 1.4)); T2.aim(wPos(w.pats[1]), V(-5 + t * 0.6, WATER, 7)); T2.set(range(t, 1.3, 1.7));
      place(c, [-2.3, 1.15, 2.4], [-4.6, 0.85, 5.2]); addShake(c, t, 1.4 + (t > 0.75 && t < 1 ? 5 : 0), 13);
      return LOOK({ exposure: 1.45, bloom: 0.8 }); } };
  },
  beamOver({ makeStage }) {   // wide: the patrol wades past, beams sweeping the reeds; one stops right above him (the cold open)
    const w = field(makeStage, { ger: false, patrol: 2 }); const c = cam(34); const T1 = torch(w.scene), T2 = torch(w.scene);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 92, c);
      lie(w.P, V(-4.6, WATER - 0.1, 4.8), Math.PI / 2); pose(w.P, t);
      w.pats.forEach((S, i) => { stand(S, V(lerp(-0.6, -3.8, t / 4.5) - i * 1.5, 0, 6.8 + i * 1.2), -Math.PI / 2 - 0.3); pose(S, t + i, { clip: 'sneak', from: 1 + i, speed: 0.55 }); });
      const h = headOf(w.P); T1.aim(wPos(w.pats[0]), h.clone().add(V(lerp(2.5, 0.2, easeInOut(range(t, 0, 4))), 0, 0.3))); T1.set(1);
      T2.aim(wPos(w.pats[1]), V(-2 + Math.sin(t) * 2, WATER, 9)); T2.set(1);
      place(c, [-2.4, 1.7, 2.4], [-3.4, 0.6, 6.4]); addShake(c, t, 0.8, 14);
      return LOOK({ exposure: 1.45, bloom: 0.75 }); } };
  },
  surface({ makeStage }) {   // the beams move off; he comes up gasping
    const w = field(makeStage, { ger: false }); const c = cam(30); const t0 = T0('surface');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 97, c);
      const k = easeOut(range(t, 0.4, 1.3)); stand(w.P, V(-4.6, lerp(-1.25, -0.45, k), 4.8), 0.2); pose(w.P, t, { pitch: lerp(0.3, -0.05, k), yaw: Math.sin(t * 1.6) * 0.35 });
      face(w.P.p, 'PVT', t0 + t, { jaw: 0.35 * k * (0.6 + 0.4 * Math.sin(t * 7)), brow: -0.4, wide: 0.5, worry: 0.6 }, 2);
      const h = headOf(w.P); place(c, [h.x + 0.5, WATER + 0.1, h.z + 1.1], [h.x, h.y - 0.05, h.z]); addShake(c, t, 1.0, 15);
      return LOOK({ exposure: 1.55, dof: { focus: 1.2, aperture: 0.003, maxblur: 0.01 } }); } };
  },
  click1({ makeStage }) { return clickShot(makeStage, 'click1'); },
  gerClick({ makeStage }) { return clickShot(makeStage, 'gerClick'); },
  answer({ makeStage }) {   // ONE click comes back from the reeds (red ring): wrong answer
    const w = field(makeStage); const c = cam(30); const t0 = T0('answer'); const R1 = soundRings(1, 0xff5040); R1.position.set(G0.x, 0.8, G0.z); w.scene.add(R1);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 100, c); R1.visible = PASS !== 'normal'; R1.set([0.35], t, 0.9);
      stand(w.P, V(0, -0.35, 4.0), 0); stand(w.G, V(G0.x, -1.6, G0.z), Math.PI); pose(w.G, t);
      const [yaw] = turn(t, [[0.5, 0.2, 0, 0.3]]); pose(w.P, t, { yaw }); face(w.P.p, 'PVT', t0 + t, { brow: -0.7, wide: 0.6 * range(t, 0.4, 0.6), worry: 0.6, look: [0.2, 0] }, 2);
      const h = headOf(w.P); place(c, [h.x - 0.35, h.y - 0.02, h.z + 0.75], [h.x, h.y - 0.02, h.z]); addShake(c, t, 1.0, 16);
      return LOOK({ exposure: 1.6, dof: { focus: 0.8, aperture: 0.004, maxblur: 0.014 } }); } };
  },
  gerRise({ makeStage }) {   // a young German rises from the reeds three metres away, rifle up
    const w = field(makeStage); const c = cam(32);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 104, c);
      stand(w.P, V(0, -0.35, 4.0), 0); pose(w.P, t, { yaw: 0.1 });
      const k = easeOut(range(t, 0.3, 1.8)); stand(w.G, V(G0.x, lerp(-1.5, 0, k), G0.z), Math.PI); pose(w.G, t, { pitch: 0.05 }); face(w.G.p, 'GER', T0('gerRise') + t, { brow: -0.5, wide: 0.7, worry: 0.7 }, 4);
      w.rifG.visible = k > 0.4; if (w.rifG.visible) holdRifle(w.G, headOf(w.P).add(V(0.6, -0.25, 0)), w.rifG, Math.sin(t * 20) * 0.01);
      const h = headOf(w.P); place(c, [h.x - 0.4, h.y + 0.05, h.z - 0.4], [G0.x, lerp(0.6, 1.55, k), G0.z]); addShake(c, t, 1.2, 17);
      return LOOK({ exposure: 1.55, dof: { focus: 3.5, aperture: 0.002, maxblur: 0.01 } }); } };
  },
  standoff({ makeStage }) {   // side-on two shot: two boys, two rifles, three metres of water
    const w = field(makeStage); const c = cam(34); const t0 = T0('standoff');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 109, c);
      stand(w.P, V(0, -0.35, 4.0), 0); stand(w.G, G0.clone(), Math.PI); pose(w.P, t, { pitch: 0.02 }); pose(w.G, t + 1, { pitch: 0.02 });
      w.rifP.visible = w.rifG.visible = true; holdRifle(w.P, headOf(w.G), w.rifP, Math.sin(t * 17) * 0.012); holdRifle(w.G, headOf(w.P), w.rifG, Math.sin(t * 19) * 0.012);
      face(w.P.p, 'PVT', t0 + t, { brow: -0.4, worry: 0.9 }, 2); face(w.G.p, 'GER', t0 + t, { brow: -0.5, worry: 0.8, wide: 0.4 }, 4);
      const k = easeInOut(range(t, 0, 5)); place(c, [lerp(4.6, 3.6, k), 1.35, 5.7], [0.2, 1.2, 5.7]); addShake(c, t, 0.9, 18);
      return LOOK({ exposure: 1.55 }); } };
  },
  fight({ makeStage }) {   // he lunges: they grab each other in the water, the German's rifle goes under
    const w = field(makeStage); const c = cam(32); const t0 = T0('fight'); const SP = splashes(w.scene, 10);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 112, c);
      const k = easeInOut(range(t, 0.2, 0.9)); const mid = V(0.2, 0, 5.7);
      stand(w.G, V(lerp(G0.x, 0.25, k), 0, lerp(G0.z, 6.15, k)), Math.PI + Math.sin(t * 2.3) * 0.25); stand(w.P, V(lerp(0, 0.15, k), -0.35 * (1 - k), lerp(4.0, 5.25, k)), Math.sin(t * 2.7) * 0.25);
      pose(w.G, t, HAS('grab') ? { clip: 'grab', from: 0.3 } : { clip: 'scared', from: 0 }); pose(w.P, t, HAS('shoved') ? { clip: 'shoved', from: 0.3 } : { clip: 'scared', from: 0.2 });
      if (!HAS('grab')) { const gp = headOf(w.P).add(V(0, -0.28, 0.12)); w.G.p.reach('r', gp.clone().add(V(0.12, 0, 0))); w.G.p.reach('l', gp.clone().add(V(-0.12, 0, 0))); }
      face(w.P.p, 'PVT', t0 + t, { brow: -0.9, jaw: 0.3, worry: 0.4 }, 2); face(w.G.p, 'GER', t0 + t, { brow: -0.9, jaw: 0.35 }, 4);
      w.rifG.visible = t < 1.6; if (w.rifG.visible) { const rp = V(0.6, lerp(1.1, 0.2, range(t, 0.6, 1.6)), 6.3); w.rifG.position.copy(rp); w.rifG.rotation.set(range(t, 0.6, 1.6) * 1.2, 0.6, 0.8); }
      const hs = []; for (let i = 0; i < 10; i++) { const tt = 0.5 + i * 0.35; hs.push([tt, mid.clone().add(V(Math.sin(i * 7) * 0.5, WATER, Math.cos(i * 5) * 0.4)), 0.6 + (i % 3) * 0.2]); } SP.hit(hs, t);
      const a = t * 0.3; place(c, [mid.x + Math.cos(a + 0.2) * 3.4, 1.5, mid.z + Math.sin(a + 0.2) * 3.4 - 0.6], [mid.x, 1.1, mid.z]); addShake(c, t, 3.0, 23);
      return LOOK({ exposure: 1.55, bloom: 0.8 }); } };
  },
  photo({ makeStage }) {   // at dawn: a photo floats by; he lifts it out - a woman, "Mutti 1943"
    const w = field(makeStage, { dawn: true, ger: false }); const c = cam(30); const ph = photoCard(); w.scene.add(ph);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 143, c);
      stand(w.P, V(-1.2, 0, 3.2), 0.2); pose(w.P, t, HAS('photo') ? { clip: 'photo', from: 0.4, speed: 0.9 } : { pitch: 0.5, lean: 0.4 });
      const fp = V(-1.05 + t * 0.03, WATER + 0.005, 3.75); const k = range(t, 1.6, 2.6);
      if (!HAS('photo')) w.P.p.reach('r', t < 1.6 ? fp.clone().add(V(0.1, 0.35 * (1 - range(t, 0.4, 1.6)), 0)) : fp.clone().lerp(headOf(w.P).add(V(0.05, -0.25, 0.32)), k));
      const hp = wPos(w.P); if (t < 1.6) { ph.position.copy(fp); ph.rotation.set(-Math.PI / 2, 0, 0.3 + t * 0.05); } else { ph.position.copy(hp).add(V(0, 0.02, 0.05)); ph.rotation.set(lerp(-Math.PI / 2, -0.25, k), 0.2, 0); }
      const tgt = t < 1.8 ? fp : ph.position; place(c, [tgt.x + 0.25, tgt.y + lerp(0.7, 0.35, range(t, 1.6, 3)), tgt.z + 0.45], tgt.toArray());
      return LOOK({ exposure: 1.3, bloom: 0.45, dof: { focus: 0.7, aperture: 0.004, maxblur: 0.012 } }); } };
  },
  gerFace({ makeStage }) {   // the German, close: he is a kid too; a whistle grows overhead
    const w = field(makeStage); const c = cam(30); const t0 = T0('gerFace');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 114, c);
      stand(w.P, V(0, -0.35, 4.0), 0); stand(w.G, G0.clone(), Math.PI); pose(w.P, t); const [yaw, pit] = turn(t, [[2.2, 0.3, 0.35, 0.3]]); pose(w.G, t, { yaw, pitch: pit });
      w.rifG.visible = true; holdRifle(w.G, headOf(w.P), w.rifG, Math.sin(t * 21) * 0.014); face(w.G.p, 'GER', t0 + t, { brow: -0.2, worry: 1.0, wide: t > 2.2 ? 0.9 : 0.3, look: [yaw, pit] }, 4);
      const h = headOf(w.G); place(c, [h.x + 0.3, h.y, h.z - 0.85], [h.x, h.y - 0.03, h.z]); addShake(c, t, 0.8, 19);
      return LOOK({ exposure: 1.6, dof: { focus: 0.9, aperture: 0.004, maxblur: 0.014 } }); } };
  },
  shell({ makeStage }) {   // a shell lands between them: fireball, water column, both thrown
    const w = field(makeStage); const c = cam(38); const B = blastFX(w.scene, V(1.6, WATER, 5.2)); const SP = splashes(w.scene, 8); const fb = cloud(26, 'fire', 7); w.scene.add(hideN(fb)); fb.position.set(1.6, WATER, 5.2);
    const fl = new THREE.PointLight(0xffa050, 0, 40, 1.3); fl.position.set(1.6, 1.5, 5.2); w.scene.add(fl);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 118, c); const a = t - 0.25;
      stand(w.P, V(0, -0.35, 4.0), 0); stand(w.G, G0.clone(), Math.PI); pose(w.P, t, a > 0 ? { clip: 'scared', from: 0 } : {}); pose(w.G, t, a > 0 ? { clip: 'scared', from: 0.1 } : {});
      B.update(a); fb.userData.update(t, c, clamp(a / 1.6), 3.5, 2.0); fl.intensity = a > 0 ? 900 * Math.exp(-a * 2.5) : 0;
      SP.hit([[0.25, V(1.6, WATER, 5.2), 6], [0.3, V(2.2, WATER, 5.6), 4], [0.32, V(1.0, WATER, 4.9), 4.5]], t);
      place(c, [3.0, 1.35, 2.6], [0.8, 1.1, 5.5]); addShake(c, t, 1 + (a > 0 ? 20 * Math.exp(-a * 2) : 0), 20);
      return LOOK({ exposure: 1.45, bloom: 1.0 }); } };
  },
  drag({ makeStage }) {   // the private on his back in burning water; the German stands over him and hauls him out
    const w = field(makeStage); const c = cam(32); const t0 = T0('drag'); const fl = fireSprites(16, 2.0, 1.6, 33); fl.position.set(1.6, WATER, 5.6); w.scene.add(hideN(fl)); const fL = new THREE.PointLight(0xff8a3a, 40, 12, 1.5); fL.position.set(1.6, 1.2, 5.6); w.scene.add(fL);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 121, c); fl.userData.update(t, c, 1);
      const k = easeInOut(range(t, 1.6, 4.5)); lie(w.P, V(lerp(0.2, -1.2, k), WATER - 0.05, lerp(4.6, 3.2, k)), 0.4); pose(w.P, t); face(w.P.p, 'PVT', t0 + t, { brow: -0.3, worry: 0.5, blink: t < 1 ? 0.6 : 0 }, 2);
      const hp = headOf(w.P); stand(w.G, V(hp.x + 0.05, -0.3, hp.z - 0.7), 0.05); pose(w.G, t, { pitch: -0.6 }); w.G.p.reach('r', hp.clone().add(V(0.05, 0.12, 0.05 + 0.15 * Math.sin(t * 2))));
      face(w.G.p, 'GER', t0 + t, { brow: -0.6, worry: 0.6 }, 4);
      const gh = headOf(w.G); place(c, [hp.x + 0.7 - t * 0.06, hp.y + 0.12, hp.z + 0.6], [gh.x, gh.y - 0.2, gh.z]); addShake(c, t, 1.0, 21);
      return LOOK({ exposure: 1.5, bloom: 0.9 }); } };
  },
  walkAway({ makeStage }) {   // the German walks away into the smoke; the private watches from the water
    const w = field(makeStage); const c = cam(34); const fl = fireSprites(16, 2.0, 1.6, 33); fl.position.set(1.6, WATER, 5.6); w.scene.add(hideN(fl)); const fL = new THREE.PointLight(0xff8a3a, 40, 12, 1.5); fL.position.set(1.6, 1.2, 5.6); w.scene.add(fL);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 130, c); fl.visible = false; fL.intensity = 6;
      stand(w.P, V(-1.2, -0.5, 3.2), 0.4); pose(w.P, t, { yaw: 0.3 }); stand(w.G, V(lerp(0.4, 1.8, t / 4), 0, lerp(4.6, 10, t / 4)), 0.2); pose(w.G, t, { clip: 'walk_in', from: 0.5, speed: 1 });
      place(c, [-1.6, 1.6, 0.6], [0.8, 1.0, 7.0]); addShake(c, t, 0.8, 22); { const k = range(t, 0.6, 1.4), g = w.G.p.root.position; if (!this.ph) { this.ph = photoCard(); this.ph.scale.setScalar(2.5); w.scene.add(this.ph); } this.ph.position.set(lerp(0.6, 0.75, k), lerp(1.1, WATER + 0.01, k * k), lerp(5.3, 5.4, k)); this.ph.rotation.set(-Math.PI / 2 * k, t * 2 * (1 - k), 0.3); }
      return LOOK({ exposure: 1.5, bloom: 0.85 }); } };
  },
  dawn({ makeStage }) {   // dawn fog; he stands alone in the water and clicks once
    const w = field(makeStage, { dawn: true, ger: false }); const c = cam(34); const K = clicker(); w.scene.add(K); const R1 = soundRings(1); w.scene.add(R1);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 140, c);
      stand(w.P, V(-1.2, 0, 3.2), 0.2); pose(w.P, t, { pitch: 0.05 }); const hand = headOf(w.P).add(V(0.2, -0.35, 0.3)); w.P.p.reach('r', hand);
      K.position.copy(wPos(w.P)).add(V(0, 0.03, 0.05)); K.flex(t > 3.2 && t < 3.4 ? 1 : 0); R1.position.copy(K.position); R1.set([3.4], t, 0.5); R1.visible = PASS !== 'normal';
      const k = easeInOut(range(t, 0, 5.5)); place(c, [lerp(-5.5, -3.8, k), 1.4, lerp(8, 6.5, k)], [-1.2, 1.1, 3.2]);
      return LOOK({ exposure: 1.25, bloom: 0.5 }); } };
  },
  dawnAnswer({ makeStage }) {   // two clicks from the fog; American helmets come out of it
    const w = field(makeStage, { dawn: true, ger: false }); const c = cam(30); const t0 = T0('dawnAnswer'); const R2 = soundRings(2, 0x8dffb0); R2.position.set(-1.0, 1.2, 12); w.scene.add(R2);
    const A1 = trooper('real_dad', V(-1.6, 0, 14), Math.PI, OLIVE2); w.scene.add(A1.holder);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 146, c); R2.set([0.4, 0.75], t, 1.4); R2.visible = PASS !== 'normal';
      stand(w.P, V(-1.2, 0, 3.2), 0.2); pose(w.P, t); stand(A1, V(-1.4, 0, lerp(14, 9.5, range(t, 1.0, 5))), Math.PI); pose(A1, t, { clip: 'walk_in', from: 0.2 }); face(A1.p, 'MAN', t0 + t, {}, 6);
      place(c, [-0.2, 1.7, 1.0], [-1.3, 1.2, 10]); c.fov = lerp(30, 24, easeInOut(range(t, 0, 5)));
      return LOOK({ exposure: 1.25, bloom: 0.5 }); } };
  },
  final({ makeStage }) {   // his face at dawn: he lets out a breath
    const w = field(makeStage, { dawn: true, ger: false }); const c = cam(28); const t0 = T0('final');
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 151, c);
      stand(w.P, V(-1.2, 0, 3.2), 0.2); pose(w.P, t, { pitch: 0.0 }); face(w.P.p, 'PVT', t0 + t, { brow: 0.1, worry: 0.4, smile: 0.12 * range(t, 2.6, 3.4) }, 2);
      const h = headOf(w.P); place(c, [h.x + 0.2, h.y, h.z + 0.85], [h.x, h.y - 0.02, h.z]);
      return LOOK({ exposure: 1.3, bloom: 0.5, dof: { focus: 0.85, aperture: 0.004, maxblur: 0.014 } }); } };
  },
  crane({ makeStage }) {   // crane up: the flooded field at dawn, the burnt church smoking, he walks off with his men
    const w = field(makeStage, { dawn: true, ger: false }); const c = cam(40); const A1 = trooper('real_dad', V(-1.4, 0, 6), Math.PI, OLIVE2); w.scene.add(A1.holder);
    return { scene: w.scene, camera: c, update(t) { w.tick(t + 155, c);
      stand(w.P, V(-1.2, 0, 3.2 + t * 0.5), 0); pose(w.P, t, { clip: 'walk_in', from: 0.3 }); stand(A1, V(-0.6, 0, 3.6 + t * 0.5), 0); pose(A1, t, { clip: 'walk_in', from: 0.8 });
      const k = easeInOut(range(t, 0, 7)); place(c, [lerp(-3, -6, k), lerp(1.6, 12, k), lerp(0, -8, k)], [-1.0, lerp(1.2, 0, k), lerp(4.5, 10, k)]);
      return LOOK({ exposure: 1.25, bloom: 0.5 }); } };
  },
};
function clickShot(makeStage, name) {   // close on the open palm with the brass cricket (the private's in click1, the German's in gerClick)
  const w = field(makeStage); const K = clicker(); w.scene.add(K); const R = soundRings(3, name === 'gerClick' ? 0x8dffb0 : 0xffd27a); w.scene.add(R); const c = cam(26); const t0 = T0(name);
  return { scene: w.scene, camera: c, update(t) { w.tick(t + (name === 'click1' ? 99 : 125), c); R.visible = PASS !== 'normal';
    stand(w.P, V(0, -0.35, 4.0), 0); stand(w.G, G0.clone(), Math.PI);
    const S = name === 'click1' ? w.P : w.G; if (name === 'click1') w.G.holder.visible = false;
    pose(w.P, t, { pitch: 0.25 }); pose(w.G, t, { pitch: 0.25 }); const hh = headOf(S); const fwd = name === 'click1' ? 1 : -1;
    S.p.reach('r', V(hh.x + 0.12, hh.y - 0.42, hh.z + 0.3 * fwd));
    { const Bn = S.p.B; Bn.RightHand.rotation.y += 3.0; Bn.RightFingerBase.rotation.x += 0.15; Bn.RightHandFinger1.rotation.x += 0.25; S.p.root.updateMatrixWorld(true);
      const hp = S.p.j.rWr.getWorldPosition(V()), fb = Bn.RightFingerBase.getWorldPosition(V()), th = Bn.RThumb.getWorldPosition(V());
      const ax1 = fb.clone().sub(hp).normalize(), n = ax1.clone().cross(th.clone().sub(hp)).normalize(); if (n.y < 0) n.negate();
      K.position.copy(fb).addScaledVector(ax1, 0.03).addScaledVector(n, 0.03); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), n); K.quaternion.copy(q);
      const xNow = V(1, 0, 0).applyQuaternion(q), tgtX = ax1.clone().sub(n.clone().multiplyScalar(ax1.dot(n))).normalize(); K.quaternion.premultiply(new THREE.Quaternion().setFromUnitVectors(xNow, tgtX)); K.scale.setScalar(1.25); }
    const P = K.position; const clicks = name === 'click1' ? [1.2] : [0.8, 1.25];
    const fk = clicks.reduce((m, tc) => Math.max(m, t > tc - 0.25 && t < tc ? range(t, tc - 0.25, tc) : t >= tc && t < tc + 0.04 ? 1 - (t - tc) / 0.04 : 0), 0); K.flex(fk); R.set(clicks, t, 0.07); R.position.copy(P);
    if (name === 'gerClick') face(w.G.p, 'GER', t0 + t, { brow: 0.1, worry: 0.6 }, 4);
    const k = easeOut(range(t, 0, 3)); const side = name === 'click1' ? -1 : 1;
    if (name === 'gerClick' && t > 2.0) { const h = headOf(w.G); place(c, [h.x + 0.25, h.y + 0.02, h.z - 0.85], [h.x, h.y - 0.03, h.z]); }
    else place(c, [P.x + side * 0.08, P.y + 0.12, P.z + fwd * lerp(0.55, 0.45, k)], P.toArray());
    w.fill.position.set(P.x + 0.3, P.y + 0.5, P.z - 0.3 * fwd); w.fill.intensity = 0.5;
    return LOOK({ exposure: 1.35, bloom: 0.3, dof: { focus: c.position.distanceTo(P), aperture: 0.02, maxblur: 0.02 } });
  } };
}
// every field shot: clear reeds right around the camera after the shot positioned it
const SHOTB = {}; for (const [k, b] of Object.entries(SHOTB0)) SHOTB[k] = (o) => { const sh = b(o); const lane = ['mgRun', 'dive', 'beamOver'].includes(k); const u = sh.update; sh.update = t => { const r = u.call(sh, t); sh.scene.traverse(x => { if (x.isInstancedMesh && x.clearNear) { const fw = new THREE.Vector3(); sh.camera.getWorldDirection(fw); x.clearNear(sh.camera.position, 2.2, lane ? fw : null); } }); return r; }; return sh; };
export const SHOTS = MT.shots.map(([s, e, name]) => ({ start: s, end: e, build: SHOTB[name], cuts: [] }));
export const BUILDERS = SHOTB;
