// "Frost": German crews lit fires under their own tanks, Russian winter 1941 - Military Short (21 Dec 2026, real-world look).
// Facts: see witness/frost/make.py (Battle of Moscow: vehicles heated for hours, frozen grease scraped off shells; Guderian: fires lit beneath the tanks).
// Models: Panzer IV (tiger/assets/panzer4.glb, CC-BY, credits there), WW2 Panzergrenadier 2k by britdawgmasterfunk (CC BY) on library mocap.
// Ground, sky, trees, crates, buckets: Poly Haven CC0 (snow_02, snow_03, snow_field_puresky, fir_tree_01, ...).
import * as THREE from 'three';
import { preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['snow_field_puresky_2k'], texs: ['snow_02', 'snow_03'], models: ['fir_tree_01', 'pine_tree_01', 'rock_07', 'rock_09', 'dead_tree_trunk', 'wooden_military_crate', 'metal_jerrycan_green', 'wooden_bucket_01', 'barrel_03', 'oil_tin', 'wooden_axe'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await preload(['pz4', 'shell']);
await loadPros(['pzgren'], { coldhands: K('fb_coldhands'), shiver: K('cv_shiver'), lever: K('ht_lever'), kn_look: K('kn_look'), fix: Q('q_Fixing_Kneeling'), crouch: Q('q_Crouch_Idle_Loop'), idle: Q('q_Idle_Loop'), push: Q('q_Push_Loop') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [
  [B(2) + 0.1, B(2) + 1.7, 'RUSSIA, WINTER 1941', 50],
];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'ALWAYS<br>FIRST?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 78}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.28}px;text-align:center;font:900 78px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;

// plain explainer tag: dot on the 3D point, line, solid label box (readable at phone size)
let TT = 0;   // shot-local time, set at the top of every update (drives the motion graphics)
const ck = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - ck(x), 3);
// motion-designed callout: dot pops, line draws itself, glass label slides + fades in (t0 = when it appears in the shot)
const TAG = (c, W, H, at, text, dx = 160, dy = -160, col = '#ffd400', t0 = 0) => { c.updateMatrixWorld(true); const p = at.clone().project(c); if (p.z > 1) return ''; const ax = (p.x + 1) / 2 * W, ay = (1 - p.y) / 2 * H;
  if (ax < -50 || ax > W + 50 || ay < -50 || ay > H + 50) return ''; const age = TT - t0; if (age < 0) return '';
  const bw = String(text).replace(/<[^>]*>/g, '').length * 30 + 70; let tx = ax + dx, ty = Math.min(Math.max(ay + dy, 90), H * 0.62); const left = Math.min(Math.max(dx >= 0 ? tx - 14 : tx - bw + 14, 24), W * 0.85 - bw); tx = Math.min(Math.max(tx, left + 20), left + bw - 20);
  const kd = eo(age / 0.18), kl = eo((age - 0.08) / 0.28), kb = eo((age - 0.25) / 0.3), lx = ax + (tx - ax) * kl, ly = ay + (ty - ay) * kl;
  return `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${W}" height="${H}"><defs><filter id="gl"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`
    + `<circle cx="${ax}" cy="${ay}" r="${26 * kd * (1 + 0.15 * Math.sin(age * 6))}" fill="none" stroke="${col}" stroke-width="3" opacity="${0.6 * kd}"/>`
    + `<line x1="${ax}" y1="${ay}" x2="${lx}" y2="${ly}" stroke="${col}" stroke-width="5" filter="url(#gl)" stroke-linecap="round"/><circle cx="${ax}" cy="${ay}" r="${11 * kd}" fill="${col}" filter="url(#gl)"/></svg>`
    + `<div style="position:absolute;left:${left}px;top:${ty - 36}px;opacity:${kb};transform:translateY(${(1 - kb) * 24}px) scale(${0.92 + 0.08 * kb});transform-origin:${dx >= 0 ? 'left' : 'right'} center;`
    + `background:linear-gradient(135deg,rgba(16,20,14,.9),rgba(44,50,36,.78));border:2px solid ${col}aa;border-left:12px solid ${col};border-radius:12px;box-shadow:0 0 26px ${col}55,0 10px 26px rgba(0,0,0,.55);`
    + `color:#fff;font:900 44px/1 Lab;letter-spacing:1px;padding:14px 22px 14px 18px;white-space:nowrap;text-shadow:0 2px 8px rgba(0,0,0,.6)">${text}</div>`; };
// comparison panel: glass card, bars grow and numbers count up (t0 per row)
const surf = (T, from, dir) => { const ms = []; T.traverse(o => { if (o.isMesh && !o.userData.noClip && o.visible) ms.push(o); }); const rc = new THREE.Raycaster(T.localToWorld(from.clone()), dir.clone().normalize()); const h = rc.intersectObjects(ms, false)[0]; return h ? T.worldToLocal(h.point.clone()) : null; };
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in

// ================= the Russian steppe, winter 1941 =================
const RN = seed => { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
// snow settles on every surface that faces up (world normal), frost dulls the rest; k = coverage
function snowCoat(T, k = 1) {
  T.traverse(o => { if (!o.isMesh || !o.material || o.userData.noSnow) return; const m = o.material = o.material.clone(); m.roughness = Math.max(0.6, m.roughness ?? 0.7);
    m.onBeforeCompile = sh => { sh.uniforms.uSnow = { value: k };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWN; varying vec3 vWp2;').replace('#include <project_vertex>', '#include <project_vertex>\nvWN = normalize(mat3(modelMatrix) * normal); vWp2 = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uSnow; varying vec3 vWN; varying vec3 vWp2;\nfloat sh2(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }')
        .replace('#include <map_fragment>', `#include <map_fragment>
        float nz = 0.3 * sin(vWp2.x * 9.0 + sin(vWp2.z * 7.0) * 2.0) * sin(vWp2.z * 8.0 + vWp2.y * 5.0);
        vec3 fN = normalize(cross(dFdx(vWp2), dFdy(vWp2))); fN *= sign(dot(fN, cameraPosition - vWp2));
        float sn = smoothstep(0.82, 0.95, fN.y + nz * 0.12) * uSnow;
        diffuseColor.rgb = mix(diffuseColor.rgb * vec3(0.92, 0.96, 1.04) + 0.03, vec3(0.9, 0.93, 0.97), sn);`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.85, sn);'); }; m.needsUpdate = true; });
}
// real snow on the tank: ray-cast straight down over the hull, pile soft lumps on every up-facing surface (decks, turret roof, mudguards)
const SNOWM = new THREE.MeshStandardMaterial({ color: 0xeef2f8, roughness: 0.92, metalness: 0 });
const SNOWPTS = {};
function snowLayer(T, { step = 0.07, minY = 0.9, seed = 7 } = {}) {
  if (SNOWPTS[step]) { const im = SNOWPTS[step].clone(); T.add(im); return im; }
  const T0 = T; const sv = [T.position.clone(), T.rotation.clone()]; T.position.set(0, 0, 0); T.rotation.set(0, 0, 0); T.updateMatrixWorld(true); const ms = []; T.traverse(o => { if (o.isMesh && o.visible) ms.push(o); }); const b = new THREE.Box3(); ms.forEach(m => b.expandByObject(m));
  const rc = new THREE.Raycaster(); const rn = RN(seed); const pts = []; const ST_ = [0, 0]; const inv = T.matrixWorld.clone().invert();
  for (let x = b.min.x; x < b.max.x; x += step) for (let z = b.min.z; z < b.max.z; z += step) { const px = x + (rn() - 0.5) * step * 0.6, pz = z + (rn() - 0.5) * step * 0.6;
    rc.set(V(px, b.max.y + 1, pz), V(0, -1, 0)); const h = rc.intersectObjects(ms, false)[0]; if (!h || !h.face || h.point.y < minY) continue;
    const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); ST_[Math.abs(n.y) < 0.8 ? 1 : 0]++; if (Math.abs(n.y) < 0.8) continue; pts.push(h.point.clone().applyMatrix4(inv)); }
  const keep = pts.filter(p => pts.reduce((n, q) => n + (Math.abs(q.y - p.y) < 0.05 && Math.hypot(q.x - p.x, q.z - p.z) < step * 1.6 ? 1 : 0), 0) >= 7); pts.length = 0; pts.push(...keep);   // broad flat areas only (no lone puffs on rails)
  const g = new THREE.SphereGeometry(1, 10, 6); const im = new THREE.InstancedMesh(g, SNOWM, pts.length); const M = new THREE.Matrix4();
  pts.forEach((p, i) => { const r = step * (1.05 + rn() * 0.4), hh = 0.022 + rn() * 0.02; M.compose(p.clone().add(V(0, hh * 0.55, 0)), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rn() * 6, 0)), V(r, hh, r)); im.setMatrixAt(i, M); });
  im.castShadow = false; im.receiveShadow = true; im.userData.noClip = true; im.userData.noSnow = true; T.position.copy(sv[0]); T.rotation.copy(sv[1]); T.updateMatrixWorld(true); SNOWPTS[step] = im; T.add(im.clone()); return im;
}
let FT = null; const flameTex = () => { if (FT) return FT; const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128; const g = cv.getContext('2d');
  // teardrop tongue: white-yellow root, orange body, red tip fading out; soft edge
  const gr = g.createLinearGradient(0, 128, 0, 0); gr.addColorStop(0, 'rgba(255,246,200,1)'); gr.addColorStop(0.25, 'rgba(255,196,70,1)'); gr.addColorStop(0.6, 'rgba(255,110,20,.9)'); gr.addColorStop(1, 'rgba(190,40,10,0)');
  g.filter = 'blur(4px)'; g.fillStyle = gr; g.beginPath(); g.moveTo(32, 4); g.bezierCurveTo(44, 40, 58, 78, 50, 104); g.bezierCurveTo(44, 124, 20, 124, 14, 104); g.bezierCurveTo(6, 78, 20, 40, 32, 4); g.fill(); FT = new THREE.CanvasTexture(cv); FT.colorSpace = THREE.SRGBColorSpace; return FT; };
let ST = null; const scorchTex = () => { if (ST) return ST; const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d'); const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64);
  gr.addColorStop(0, 'rgba(20,14,10,1)'); gr.addColorStop(0.5, 'rgba(40,30,24,.8)'); gr.addColorStop(1, 'rgba(60,50,44,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128); ST = new THREE.CanvasTexture(cv); return ST; };
// wood fire on the snow: crossed logs, flame sprites, embers, smoke that spreads under the hull and out of the sides, a flickering light
function campfire(scene, pos, { size = 1, smokeH = 0.5, seed = 3 } = {}) {
  const g = new THREE.Group(); g.position.copy(pos); scene.add(g); const rn = RN(seed);
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(2.2 * size, 2.2 * size), new THREE.MeshStandardMaterial({ map: scorchTex(), transparent: true, depthWrite: false, roughness: 1 })); sc.rotation.x = -Math.PI / 2; sc.position.y = 0.015; g.add(sc);
  const bark = new THREE.MeshStandardMaterial({ color: 0x2a2018, roughness: 1 }), char = new THREE.MeshStandardMaterial({ color: 0x1a1210, roughness: 1, emissive: 0xff3a08, emissiveIntensity: 0.1 });
  for (let i = 0; i < 11; i++) { const r = 0.028 + rn() * 0.02, len = 0.38 + rn() * 0.22; const l = new THREE.Mesh(new THREE.CylinderGeometry(r * size, r * 1.15 * size, len * size, 10), i % 3 ? bark : char); const a = i * 0.57 + rn() * 0.4;
    l.rotation.set(Math.PI / 2 - 0.25 - rn() * 0.3, a, 0, 'YXZ'); l.position.set(Math.cos(a) * 0.12 * size, (0.05 + rn() * 0.05) * size, Math.sin(a) * 0.12 * size); l.castShadow = true; l.userData.noClip = true; g.add(l); }
  const tg = []; for (let i = 0; i < 16; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex(), depthWrite: false, toneMapped: false, transparent: true })); const a = rn() * 6.28, rr = rn() * 0.16;
    s.userData = { x: Math.cos(a) * rr, z: Math.sin(a) * rr, h: 0.45 + rn() * 0.4 - rr, f: 7 + rn() * 6, ph: rn() * 6, w: 0.16 + rn() * 0.1 }; g.add(s); tg.push(s); }
  const fl = []; for (let i = 0; i < 26; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameTex(), depthWrite: false, toneMapped: false, transparent: true }));
    s.userData = { p: rn(), x: (rn() - 0.5) * 0.3, z: (rn() - 0.5) * 0.3, r: 1.4 + rn() * 1.0 }; g.add(s); fl.push(s); }
  const core = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff7a2a, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, opacity: 0.8 })); core.position.y = 0.15 * size; g.add(core);
  const EP = []; const EN = 40; for (let i = 0; i < EN; i++) EP.push(0, 0, 0); const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.Float32BufferAttribute(EP, 3));
  const emb = new THREE.Points(eg, new THREE.PointsMaterial({ color: new THREE.Color(0xffa040).multiplyScalar(3), size: 0.03, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); g.add(emb); const ed = Array.from({ length: EN }, () => [rn(), (rn() - 0.5), (rn() - 0.5), 0.6 + rn()]);
  const sm = []; for (let i = 0; i < 26; i++) { const s = smokeSprite(0x8a8a90); s.userData = { p: rn(), side: rn() < 0.5 ? -1 : 1, x: rn() - 0.5 }; g.add(s); sm.push(s); }
  const L = new THREE.PointLight(0xff7a30, 0, 6 * size, 1.8); L.position.y = 0.55 * size; g.add(L); const L2 = new THREE.PointLight(0xff5a1a, 0, 5 * size, 1.6); L2.position.set(0.3, 0.15, 0.2); g.add(L2);
  return { g, set(t, k = 1, sm0 = 1) { const fk = 0.82 + 0.1 * Math.sin(t * 23) + 0.08 * Math.sin(t * 37 + 1.3);
    tg.forEach(s => { const u = s.userData; const h = u.h * size * k * (0.75 + 0.18 * Math.sin(t * u.f + u.ph) + 0.1 * Math.sin(t * u.f * 2.3 + u.ph * 3)); s.scale.set(u.w * size * Math.min(1, k * 1.5), h, 1);
      s.position.set(u.x * size + Math.sin(t * 5 + u.ph) * 0.02, 0.04 * size + h * 0.45, u.z * size); s.material.rotation = Math.sin(t * 3 + u.ph) * 0.12; s.material.opacity = 0.92; s.visible = k > 0.02; });
    fl.forEach(s => { const u = s.userData, a = (t * u.r + u.p) % 1, w = (1 - a) * 0.12 * size * k + 0.01; s.position.set(u.x * size + Math.sin(t * 9 + u.p * 20) * 0.04, (0.35 + a * 0.6) * size * k, u.z * size);
      s.scale.set(w, w * 2.2, 1); s.material.opacity = Math.sin(Math.PI * a) * 0.85; s.visible = k > 0.05; });
    core.scale.setScalar(1.6 * size * k * fk); core.material.opacity = 0.45 * Math.min(1, k * 2);
    const P = eg.attributes.position; ed.forEach(([p, dx, dz, sp], i) => { const a = (t * 0.7 * sp + p) % 1; P.setXYZ(i, (dx * 0.5 + Math.sin(t * 3 + i) * 0.1) * size * (0.3 + a), a * 2.2 * size, dz * 0.5 * size * (0.3 + a)); }); P.needsUpdate = true; emb.visible = k > 0.3;
    sm.forEach(s => { const u = s.userData, a = (t * 0.16 + u.p) % 1; const y = Math.min(a * 2.4, smokeH) + Math.max(0, a * 2.4 - smokeH) * 1.1; const out = Math.max(0, a * 2.4 - smokeH * 0.6) * 1.2;
      s.position.set(u.x * 1.2 * size + a * 0.6, y, u.side * (0.2 + out * 1.6)); s.scale.setScalar((0.5 + a * 2.6) * size); s.material.opacity = 0.42 * (1 - a) * Math.min(1, a * 8) * sm0 * Math.min(1, k * 1.5); });
    L.intensity = 12 * k * fk * size; L2.intensity = 6 * k * (1.1 - fk) * size; } };
}
function steppe(makeStage, { tanks = [[0, 0, 0]], az = 2.2, fog = 0.016, snowRate = 1, seed = 4, fires = [] } = {}) {
  const sc = makeStage({ shadowSize: 16, sunDir: [-6, 4, 3], sun: 1.6 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xeef2fa); key.intensity = 1.6;
  realSky(sc, 'snow_field_puresky_2k', { az, bg: 0.95, env: 0.75, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xc8d6ec); h.groundColor.set(0x9aa2b0); h.intensity = 0.45; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.45; l.color.set(0xb8c8e8); });
  const c = key.shadow.camera; c.left = c.bottom = -16; c.right = c.top = 16; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4;
  const flat = tanks.map(([x, z]) => [x, z, 9]);
  terrain(sc, { a: 'snow_02', b: 'snow_03', tint: 0xe6eef9, tintB: 0xdce6f2, rep: 3.4, amp: 0.9, flat, craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(0xc4cad4, fog);
  const clr = tanks.map(([x, z]) => [x, z, 8]);
  // a dark fir forest edge in the haze + single trees, rocks and a dead trunk poking out of the snow
  const rn = RN(seed + 11);
  for (let i = 0; i < 70; i++) { const a = rn() * Math.PI * 2, r = 46 + rn() * 50; const x = Math.cos(a) * r, z = Math.sin(a) * r; const tr = cardTree(i % 3 ? 'fir_tree_01' : 'pine_tree_01', 9 + rn() * 9, 0x8a9a8a); tr.position.set(x, (sc.userData.heightAt || (() => 0))(x, z) - 0.2, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  scatter(sc, ['rock_07', 'rock_09'], 40, { area: [-40, 40, -30, 30], size: [0.2, 0.8], clear: clr, seed: seed + 5, sink: 0.45, tilt: 0.6, tintC: 0x8a8e96 });
  scatter(sc, ['dead_tree_trunk'], 5, { area: [-45, 45, -35, 35], size: [2, 4], clear: clr.map(([x, z, r]) => [x, z, r + 6]), seed: seed + 2, sink: 0.25, tilt: 0.4, tintC: 0x6a6460 });
  const TS = tanks.map(([x, z, ry], i) => { const T = model('pz4'); T.position.set(x, 0, z); T.rotation.y = ry || 0; sc.add(T); snowCoat(T, 0); T.updateMatrixWorld(true); snowLayer(T, { seed: 7 + i }); return T; });
  const T = TS[0];
  const tbl = new THREE.Box3(); { const inv = T.matrixWorld.clone().invert(); T.traverse(o => { if (o.isMesh) { o.geometry.computeBoundingBox(); tbl.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv)); } }); }
  // flying snow: fine flakes drifting on the wind + a low ground drift layer
  const sn = snowfall(sc, [0, 0, 0], { n: 3200, r: 24, h: 10, size: 0.05, seed: 2 }); sn.material.opacity = 0.85 * snowRate;
  const drift = snowfall(sc, [0, 0, 0], { n: 1400, r: 20, h: 0.7, size: 0.03, seed: 8 }); drift.material.opacity = 0.5;
  sc.userData.tick = t => { sn.position.set(((t * 1.6) % 6) - 3, -((t * 0.9) % 3), t * 0.5 % 4); drift.position.set(((t * 3.2) % 8) - 4, 0, Math.sin(t) * 0.4); };
  // gear by the tank: ammo boxes, jerrycans, a bucket, a fuel drum, an axe in the snow
  const hAt = sc.userData.heightAt || (() => 0);
  const put = (n, s, x, z, ry, tilt = 0) => { const p = prop(n, s); p.position.set(x, hAt(x, z), z); p.rotation.set(tilt, ry, 0); sc.add(p); snowCoat(p, 0.8); return p; };
  return { scene: sc, T, TS, tb: tbl, put, key };
}
const tickS = (w, t) => w.scene.userData.tick && w.scene.userData.tick(t);
// German soldier (feldgrau, own helmet); winter 1941 = no winter coats, just greatcoat colours
const ger = (sc, o = {}) => { const p = makePro(sc, { who: 'pzgren', helmet: 'own', height: o.height || 1.78 }); p.root.traverse(m => { if (m.isMesh) m.userData.noSnow = true; }); return p; };
const COLD = (o = {}) => ({ exposure: 1.3, bloom: 0.5, ao: !globalThis.NOAO, film: 1, night: 0.35, ...o });
const firePos = w => w.T.localToWorld(V(w.tb.min.x + 1.5, 0, 0));

// ================= whitewash: brushed-on white over the dark grey =================
// every tank mesh gets a paint mask in TANK-LOCAL x: white where uLo < x < uHi, with brush streaks and thin patches at the edge
function whitewash(T, tb) {
  const U = { uLo: { value: 99 }, uHi: { value: -99 }, uInv: { value: new THREE.Matrix4() } };
  T.updateMatrixWorld(true); U.uInv.value.copy(T.matrixWorld).invert();
  T.traverse(o => { if (!o.isMesh || o.isInstancedMesh) return; const m = o.material = o.material.clone();
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWw;').replace('#include <project_vertex>', '#include <project_vertex>\nvWw = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uLo; uniform float uHi; uniform mat4 uInv; varying vec3 vWw;')
        .replace('#include <map_fragment>', `#include <map_fragment>
        vec3 lp = (uInv * vec4(vWw, 1.0)).xyz;
        float st = 0.5 + 0.5 * sin(lp.y * 140.0 + sin(lp.x * 9.0) * 3.0) * sin(lp.z * 23.0 + lp.x * 5.0);   // brush streaks
        float edge = 0.09 * sin(lp.y * 17.0 + lp.z * 11.0);
        float wk = smoothstep(uLo - 0.06, uLo + 0.06, lp.x + edge) * (1.0 - smoothstep(uHi - 0.06, uHi + 0.06, lp.x + edge));
        float cover = wk * (0.82 + 0.18 * st) * (1.0 - 0.35 * smoothstep(0.75, 1.0, st) * smoothstep(0.3, 0.9, fract(lp.x * 3.1 + lp.y * 2.3)));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.86, 0.87, 0.85) * (0.9 + 0.1 * st), cover);`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, 0.95, step(0.5, wk));')
        .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = mix(metalnessFactor, 0.0, step(0.5, wk));'); }; });
  const x0 = tb.min.x - 0.2, x1 = tb.max.x + 0.2;
  // f = 0 grey .. 1 white, painted from the rear (min x) forward; g = washed-off share from the rear
  return { x0, x1, set(f, g = 0) { U.uLo.value = lerp(x0, x1, g); U.uHi.value = lerp(x0, x1, f); } };
}
const snowOn = (T, v) => T.children.forEach(o => { if (o.isInstancedMesh) o.visible = v; });
// a white sheet draped over the turret (sagging cloth grid, tied down at the corners)
function sheet(T, tb) { const g = new THREE.PlaneGeometry(1.5, 2.3, 22, 18); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i); const r = Math.max(Math.abs(x) / 0.75, Math.abs(y) / 1.15); P.setZ(i, -Math.pow(r, 3) * 0.2 + 0.03 * Math.sin(x * 9) * Math.sin(y * 7)); }
  g.computeVertexNormals(); const m = new THREE.MeshStandardMaterial({ color: 0xe9eae4, roughness: 0.95, side: THREE.DoubleSide });
  const s = new THREE.Mesh(g, m); s.rotation.x = -Math.PI / 2; const hit = surf(T, V(tb.min.x + 0.95, tb.max.y + 2, 0), V(0, -1, 0)); s.position.set(tb.min.x + 0.95, (hit ? hit.y : tb.max.y * 0.6) + 0.16, 0); s.castShadow = true; s.receiveShadow = true; s.userData.noClip = true; s.userData.noSnow = true; T.add(s); return s; }
// long-lens view from far away: what a Soviet gunner saw (reticle overlay)
const RET = (W, H, k = 1, col = '#ff4a3a') => `<svg style="position:absolute;left:0;top:0;opacity:${k}" width="${W}" height="${H}"><g stroke="${col}" stroke-width="3" fill="none"><circle cx="${W / 2}" cy="${H * 0.45}" r="${W * 0.28}" opacity=".7"/><line x1="${W / 2}" y1="${H * 0.45 - W * 0.36}" x2="${W / 2}" y2="${H * 0.45 - 40}"/><line x1="${W / 2}" y1="${H * 0.45 + 40}" x2="${W / 2}" y2="${H * 0.45 + W * 0.36}"/><line x1="${W / 2 - W * 0.36}" y1="${H * 0.45}" x2="${W / 2 - 40}" y2="${H * 0.45}"/><line x1="${W / 2 + 40}" y1="${H * 0.45}" x2="${W / 2 + W * 0.36}" y2="${H * 0.45}"/></g></svg>`
  + `<div style="position:absolute;left:0;right:0;top:0;bottom:0;background:radial-gradient(circle at 50% 45%, rgba(0,0,0,0) ${W * 0.42}px, rgba(0,0,0,${0.75 * k}) ${W * 0.5}px)"></div>`;
const farCam = (c, w, t, d) => { const m = w.T.localToWorld(V((w.tb.min.x + w.tb.max.x) / 2, 1.1, 0)); const u = easeInOut(range(t, 0, d)); c.fov = 15; c.updateProjectionMatrix(); place(c, [m.x - 27 + u * 1.0, 2.4, m.z + 25], [m.x, 1.05, m.z]); };   // inside the tree ring: nothing between gun and tank
const mid = w => (w.tb.min.x + w.tb.max.x) / 2;

// 0 hook: the white paint sweeps over a dark grey Panzer IV as the camera swings round it
function f_hook({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.4 }); const c = cam(W > H ? 40 : 48); const d = D(0); const P = whitewash(w.T, w.tb); snowOn(w.T, false);
  const m = w.T.localToWorld(V(mid(w), 0, 0));
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); P.set(easeInOut(range(t, 0.25, 2.0)));
    const u = easeOut(range(t, 0, d)); const ang = lerp(0.35, 1.05, u), dist = lerp(9.5, 8.2, u); place(c, [m.x - Math.cos(ang) * dist, lerp(1.4, 2.2, u), m.z + Math.sin(ang) * dist], [m.x, 1.0, m.z]);
    addShake(c, t, 0.4, 1);
    return COLD({ gfx: HOOK(W, H, t, 'WHY DID TANKS<br>TURN WHITE?') });
  } };
}
// 1 dark grey on white: the gunner's view from far away
function f_far({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.0, fog: 0.006 }); const c = cam(15); const d = D(1); whitewash(w.T, w.tb).set(0); snowOn(w.T, false);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); farCam(c, w, t, d);
    const tg = WD('spot@l2', 1, 0.6);
    return COLD({ gfx: RET(W, H, eo(t / 0.4)) + (t > 0.5 ? TAG(c, W, H, w.T.localToWorld(V(mid(w), 2.2, 0)), 'DARK GREY', 80, -260, '#ff5a3a', 0.5) : '') + (t > tg ? BIG(H, 'EASY TARGET', t - tg, '#ff6a4a') : '') });
  } };
}
// 2 1941: no white paint; two crewmen freeze beside the grey tank
function f_nopaint({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.6 }); const c = cam(W > H ? 40 : 46); const d = D(2); whitewash(w.T, w.tb).set(0);
  const r = w.T.localToWorld(V(w.tb.min.x, 0, 0)); const a = ger(w.scene), b = ger(w.scene); a.root.position.copy(r).add(V(1.2, 0, 2.2)); b.root.position.copy(r).add(V(-0.6, 0, 2.6));
  w.put('wooden_military_crate', 0.9, r.x - 1.4, r.z + 3.4, 0.3);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); a.pose('shiver', t, { from: 0.3, face: -0.3, loop: true }); b.pose('coldhands', t, { from: 0.6, face: 0.5, loop: true });
    const u = easeInOut(range(t, 0, d)); place(c, [r.x + lerp(1.0, 2.2, u), lerp(1.7, 1.6, u), r.z + lerp(8.6, 7.8, u)], [r.x + 1.6, 1.1, r.z]);
    addShake(c, t, 0.4, 2); const tn = WD('no@l3', 2, 0.6);
    return COLD({ gfx: t > tn ? BIG(H, 'NO WHITE PAINT', t - tn, '#ffffff') : '' });
  } };
}
// 3 what they had: buckets of chalk and lime by the tracks, a white bedsheet over the turret
function f_had({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.3 }); const c = cam(W > H ? 40 : 46); const d = D(3); whitewash(w.T, w.tb).set(0); snowOn(w.T, false);
  const r = w.T.localToWorld(V(mid(w), 0, 0)); const b1 = w.put('wooden_bucket_01', 0.45, r.x - 0.8, r.z + 2.1, 0.4), b2 = w.put('wooden_bucket_01', 0.45, r.x + 0.4, r.z + 2.3, 1.3);
  const wm = new THREE.MeshStandardMaterial({ color: 0xf1f1ec, roughness: 1 }); for (const b of [b1, b2]) { const top = new THREE.Mesh(new THREE.CircleGeometry(0.17, 20), wm); top.rotation.x = -Math.PI / 2; top.position.set(b.position.x, b.position.y + 0.36, b.position.z); w.scene.add(top); }
  const S = sheet(w.T, w.tb); S.userData.y0 = S.position.y; S.visible = false; const k1 = ger(w.scene); k1.root.position.set(r.x - 1.3, 0, r.z + 2.3);
  const tc = WD('chalk@l4', 3, 0.45), tl = WD('lime@l4', 3, 0.6), ts = WD('bedsheets@l4', 3, 0.85);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); k1.pose('crouch', t, { from: 0.4, face: Math.PI / 2 + 0.6, loop: true });
    const sk = easeOut(range(t, ts - 0.2, ts + 0.5)); S.visible = sk > 0; S.position.y = S.userData.y0 + (1 - sk) * 1.0; S.scale.setScalar(0.85 + 0.15 * sk);
    const u = easeInOut(range(t, 0, d)); place(c, [r.x + lerp(-1.9, -1.0, u), lerp(3.2, 3.7, u), r.z + lerp(9.8, 9.2, u)], [r.x - 1.5, lerp(0.9, 1.2, u), r.z + 0.4]);   // rear deck (the sheet) stays in frame
    addShake(c, t, 0.35, 3);
    return COLD({ gfx: TAG(c, W, H, b1.position.clone().add(V(0, 0.4, 0)), 'CHALK', -60, -220, '#ffffff', tc) + TAG(c, W, H, b2.position.clone().add(V(0, 0.4, 0)), 'LIME', 60, -300, '#ffffff', tl) + TAG(c, W, H, w.T.localToWorld(V(w.tb.min.x + 0.95, S.userData.y0 + 0.05, 0)), 'BEDSHEET', 40, -200, '#ffd400', ts + 0.3) });
  } };
}
// 4 brushed on by hand (close, the white creeps along the hull), then the gunner's view again: the tank is almost gone
function f_brush({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.2, fog: 0.006 }); const c = cam(W > H ? 40 : 46); const d = D(4); const P = whitewash(w.T, w.tb); snowOn(w.T, false);
  const r = w.T.localToWorld(V(mid(w), 0, 0)); const p = ger(w.scene); const C = [WD('faded@l5', 4, 0.5)];
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const sg = SEG(t, C);
    if (sg === 0) { const f = lerp(0.15, 0.75, easeInOut(range(t, 0, C[0]))); P.set(f); const px = lerp(P.x0, P.x1, f);
      p.root.position.copy(w.T.localToWorld(V(px - 0.3, 0, 2.05))); p.pose('crouch', t, { from: 0.2, face: Math.PI, loop: true });
      c.fov = 46; c.updateProjectionMatrix(); const q = w.T.localToWorld(V(px, 0.9, 1.4)); place(c, [q.x + 1.6, 1.5, q.z + 4.2], [q.x - 0.2, 0.95, q.z - 1]); addShake(c, t, 0.35, 4); }
    else { P.set(1); p.root.position.set(999, 0, 999); farCam(c, w, t - C[0], d - C[0]); }
    return COLD({ gfx: sg === 0 ? TAG(c, W, H, w.T.localToWorld(V(lerp(P.x0, P.x1, 0.3), 1.0, 1.4)), 'BY HAND', 60, -330, '#ffd400', 0.3) : RET(W, H, 1) + BIG(H, 'WHERE IS IT?', t - C[0] - 0.4, '#ffffff') });
  } };
}
// 5 later: issued white paint that washes off with water; a soldier sloshes a bucket, a streak runs grey
function f_wash({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.5 }); const c = cam(W > H ? 40 : 46); const d = D(5); const P = whitewash(w.T, w.tb); snowOn(w.T, true);
  const r = w.T.localToWorld(V(w.tb.min.x, 0, 0)); const s = ger(w.scene); s.root.position.copy(r).add(V(0.7, 0, 2.05)); const bk = w.put('wooden_bucket_01', 0.45, r.x - 0.2, r.z + 2.4, 0.2);
  const tw = WD('washed@l6', 5, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); P.set(1, lerp(0, 0.28, easeInOut(range(t, tw - 0.3, d)))); s.pose('crouch', t, { from: 0.4, face: Math.PI, loop: true });
    const u = easeInOut(range(t, 0, d)); place(c, [r.x + lerp(-1.6, -1.0, u), lerp(1.8, 1.6, u), r.z + lerp(5.6, 4.9, u)], [r.x + 1.0, 1.0, r.z + 0.6]); addShake(c, t, 0.35, 5);
    return COLD({ gfx: TAG(c, W, H, w.T.localToWorld(V(w.tb.min.x + 1.3, 1.1, 1.4)), 'WASHABLE PAINT', 40, -320, '#9fd8ff', 0.4) + (t > tw ? BIG(H, 'WATER ONLY', t - tw, '#d6f0ff') : '') });
  } };
}
// 6 spring: the snow stops, the white runs off from back to front, the tank stands grey again (= the first frame of the reel), crane up
function f_spring({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.4, snowRate: 0.15 }); const c = cam(W > H ? 40 : 48); const d = D(6); const P = whitewash(w.T, w.tb); const m = w.T.localToWorld(V(mid(w), 0, 0));
  const tg = WD('grey@l7', 6, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const g = easeInOut(range(t, 0.4, tg + 0.4)); P.set(1, g); snowOn(w.T, g < 0.5);
    const u = easeInOut(range(t, 0, d - 0.4)); const ang = lerp(1.05, 0.5, u), dist = lerp(8.2, 11, u); place(c, [m.x - Math.cos(ang) * dist, lerp(2.2, 4.2, u), m.z + Math.sin(ang) * dist], [m.x, 1.0, m.z]);
    return COLD({ gfx: t > tg ? BIG(H, 'GREY AGAIN', t - tg, '#ffffff') : '' });
  } };
}
const BUILD = [f_hook, f_far, f_nopaint, f_had, f_brush, f_wash, f_spring];
const CUTS = [[], [], [], [], [WD('faded@l5', 4, 0.5)], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
