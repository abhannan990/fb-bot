// "Shoes": German tanks sank in the Russian snow, T-34s drove over it (track width) - Military Short (22 Dec 2026, winter real look; engine copied from reels3/white).
// Facts: see witness/shoes/make.py (Panzer IV 380 -> 400 mm tracks; T-34 550 mm tracks; Ostketten = wider "east tracks").
// Models: Panzer IV (tiger/assets/panzer4.glb, CC-BY), T-34/76 by Basic Hsu (Sketchfab CC BY), WW2 Panzergrenadier by britdawgmasterfunk (CC BY) on library mocap.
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
await preload(['pz4', 't34']);
await loadPros(['pzgren'], { coldhands: K('fb_coldhands'), shiver: K('cv_shiver'), lever: K('ht_lever'), kn_look: K('kn_look'), fix: Q('q_Fixing_Kneeling'), crouch: Q('q_Crouch_Idle_Loop'), idle: Q('q_Idle_Loop'), push: Q('q_Push_Loop') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [
  [B(1) + 0.1, B(1) + 1.7, 'RUSSIA, WINTER 1941', 50],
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

const tbox = T => { const b = new THREE.Box3(); T.updateMatrixWorld(true); const inv = T.matrixWorld.clone().invert(); T.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.visible) { o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv)); } }); return b; };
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
  const KEY = step + (T.userData.ty || ''); if (SNOWPTS[KEY]) { const im = SNOWPTS[KEY].clone(); T.add(im); return im; }
  const T0 = T; const sv = [T.position.clone(), T.rotation.clone()]; T.position.set(0, 0, 0); T.rotation.set(0, 0, 0); T.updateMatrixWorld(true); const ms = []; T.traverse(o => { if (o.isMesh && o.visible) ms.push(o); }); const b = new THREE.Box3(); ms.forEach(m => b.expandByObject(m));
  const rc = new THREE.Raycaster(); const rn = RN(seed); const pts = []; const ST_ = [0, 0]; const inv = T.matrixWorld.clone().invert();
  for (let x = b.min.x; x < b.max.x; x += step) for (let z = b.min.z; z < b.max.z; z += step) { const px = x + (rn() - 0.5) * step * 0.6, pz = z + (rn() - 0.5) * step * 0.6;
    rc.set(V(px, b.max.y + 1, pz), V(0, -1, 0)); const h = rc.intersectObjects(ms, false)[0]; if (!h || !h.face || h.point.y < minY) continue;
    const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); ST_[Math.abs(n.y) < 0.8 ? 1 : 0]++; if (Math.abs(n.y) < 0.8) continue; pts.push(h.point.clone().applyMatrix4(inv)); }
  const keep = pts.filter(p => pts.reduce((n, q) => n + (Math.abs(q.y - p.y) < 0.05 && Math.hypot(q.x - p.x, q.z - p.z) < step * 1.6 ? 1 : 0), 0) >= 7); pts.length = 0; pts.push(...keep);   // broad flat areas only (no lone puffs on rails)
  const g = new THREE.SphereGeometry(1, 10, 6); const im = new THREE.InstancedMesh(g, SNOWM, pts.length); const M = new THREE.Matrix4();
  pts.forEach((p, i) => { const r = step * (1.05 + rn() * 0.4), hh = 0.022 + rn() * 0.02; M.compose(p.clone().add(V(0, hh * 0.55, 0)), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rn() * 6, 0)), V(r, hh, r)); im.setMatrixAt(i, M); });
  im.castShadow = false; im.receiveShadow = true; im.userData.noClip = true; im.userData.noSnow = true; T.position.copy(sv[0]); T.rotation.copy(sv[1]); T.updateMatrixWorld(true); SNOWPTS[KEY] = im; T.add(im.clone()); return im;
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
function steppe(makeStage, { tanks = [[0, 0, 0]], az = 2.2, fog = 0.016, snowRate = 1, seed = 4, fires = [], flats = [] } = {}) {
  const sc = makeStage({ shadowSize: 16, sunDir: [-6, 4, 3], sun: 1.6 });
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xeef2fa); key.intensity = 1.6;
  realSky(sc, 'snow_field_puresky_2k', { az, bg: 0.95, env: 0.75, key });
  sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xc8d6ec); h.groundColor.set(0x9aa2b0); h.intensity = 0.45; });
  sc.children.filter(o => o.isDirectionalLight && o !== key).forEach(l => { l.intensity = 0.45; l.color.set(0xb8c8e8); });
  const c = key.shadow.camera; c.left = c.bottom = -16; c.right = c.top = 16; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 4;
  const flat = tanks.map(([x, z]) => [x, z, 9]).concat(flats);
  terrain(sc, { a: 'snow_02', b: 'snow_03', tint: 0xe6eef9, tintB: 0xdce6f2, rep: 3.4, amp: 0.9, flat, craters: 0, seed, rough: 1 });
  sc.fog = new THREE.FogExp2(0xc4cad4, fog);
  const clr = tanks.map(([x, z]) => [x, z, 8]);
  // a dark fir forest edge in the haze + single trees, rocks and a dead trunk poking out of the snow
  const rn = RN(seed + 11);
  for (let i = 0; i < 70; i++) { const a = rn() * Math.PI * 2, r = 46 + rn() * 50; const x = Math.cos(a) * r, z = Math.sin(a) * r; const tr = cardTree(i % 3 ? 'fir_tree_01' : 'pine_tree_01', 9 + rn() * 9, 0x8a9a8a); tr.position.set(x, (sc.userData.heightAt || (() => 0))(x, z) - 0.2, z); tr.rotation.y = rn() * 6; sc.add(tr); }
  scatter(sc, ['rock_07', 'rock_09'], 40, { area: [-40, 40, -30, 30], size: [0.2, 0.8], clear: clr, seed: seed + 5, sink: 0.45, tilt: 0.6, tintC: 0x8a8e96 });
  scatter(sc, ['dead_tree_trunk'], 5, { area: [-45, 45, -35, 35], size: [2, 4], clear: clr.map(([x, z, r]) => [x, z, r + 6]), seed: seed + 2, sink: 0.25, tilt: 0.4, tintC: 0x6a6460 });
  const TS = tanks.map(([x, z, ry, ty], i) => { const T = model(ty || 'pz4'); T.userData.ty = ty || 'pz4'; T.position.set(x, 0, z); T.rotation.y = ry || 0; sc.add(T); snowCoat(T, 0); T.updateMatrixWorld(true); snowLayer(T, { seed: 7 + i }); return T; });
  const T = TS[0]; const tbl = tbox(T); const TB = TS.map(tbox);
  // flying snow: fine flakes drifting on the wind + a low ground drift layer
  const sn = snowfall(sc, [0, 0, 0], { n: 3200, r: 24, h: 10, size: 0.05, seed: 2 }); sn.material.opacity = 0.85 * snowRate;
  const drift = snowfall(sc, [0, 0, 0], { n: 1400, r: 20, h: 0.7, size: 0.03, seed: 8 }); drift.material.opacity = 0.5;
  sc.userData.tick = t => { sn.position.set(((t * 1.6) % 6) - 3, -((t * 0.9) % 3), t * 0.5 % 4); drift.position.set(((t * 3.2) % 8) - 4, 0, Math.sin(t) * 0.4); };
  // gear by the tank: ammo boxes, jerrycans, a bucket, a fuel drum, an axe in the snow
  const hAt = sc.userData.heightAt || (() => 0);
  const put = (n, s, x, z, ry, tilt = 0) => { const p = prop(n, s); p.position.set(x, hAt(x, z), z); p.rotation.set(tilt, ry, 0); sc.add(p); snowCoat(p, 0.8); return p; };
  return { scene: sc, T, TS, tb: tbl, TB, put, key, hAt };
}
const tickS = (w, t) => w.scene.userData.tick && w.scene.userData.tick(t);
// German soldier (feldgrau, own helmet); winter 1941 = no winter coats, just greatcoat colours
const ger = (sc, o = {}) => { const p = makePro(sc, { who: 'pzgren', helmet: 'own', height: o.height || 1.78 }); p.root.traverse(m => { if (m.isMesh) m.userData.noSnow = true; }); return p; };
const COLD = (o = {}) => ({ exposure: 1.3, bloom: 0.5, ao: !globalThis.NOAO, film: 1, night: 0.35, ...o });
const firePos = w => w.T.localToWorld(V(w.tb.min.x + 1.5, 0, 0));


// ================= snow shoes: narrow tracks sink, wide tracks float =================
const mid = b => (b.min.x + b.max.x) / 2;
// sink a tank into the snow (tank stays level, a white berm piles up along both sides and in front of the bow)
const BERM = new THREE.MeshStandardMaterial({ color: 0xaab6c8, roughness: 1 });
function lump(L, Hh, Wd, seed) { const g = new THREE.SphereGeometry(1, 64, 20); const P = g.attributes.position; const rn = RN(seed);
  const ph = [rn() * 6, rn() * 6, rn() * 6]; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); const n = 1 + 0.18 * Math.sin(x * 9 + ph[0]) * Math.sin(z * 6 + ph[1]) + 0.1 * Math.sin(x * 31 + ph[2]) * Math.cos(z * 13) + 0.05 * Math.sin(x * 70 + z * 40);
    P.setXYZ(i, x * L, Math.max(y, -0.2) * Hh * n, z * Wd * n); } g.computeVertexNormals(); const m = new THREE.Mesh(g, BERM); m.receiveShadow = true; m.castShadow = true; m.userData.noClip = true; return m; }
function sink(w, i, d) { const T = w.TS[i], b = w.TB[i]; const g = new THREE.Group(); w.scene.add(g); const hw = Math.max(Math.abs(b.min.z), b.max.z);
  const L = (b.max.x - b.min.x) * 0.5; for (const sd of [-1, 1]) { const m = lump(L * 1.0, d * 0.95, 0.5, 11 + sd * 3 + i); m.position.set(mid(b), 0, sd * (hw + 0.22)); g.add(m); }
  const f = lump(0.55, d * 1.0, hw * 1.0, 21 + i); f.position.set(b.max.x + 0.15, 0, 0); g.add(f);
  return { g, set(k) { T.position.y = w.hAt(T.position.x, T.position.z) - d * k; g.position.copy(T.position).setY(w.hAt(T.position.x, T.position.z)); g.rotation.y = T.rotation.y; g.scale.set(1, Math.max(0.001, k), 1); g.visible = k > 0.02; } };
}
// track marks behind a tank: two ladder strips on the snow
let LT = null; const ladderTex = () => { if (LT) return LT; const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const g = cv.getContext('2d'); g.fillStyle = 'rgba(120,132,150,.55)'; g.fillRect(4, 0, 56, 256);
  g.fillStyle = 'rgba(80,90,108,.7)'; for (let y = 0; y < 256; y += 32) g.fillRect(4, y, 56, 12); LT = new THREE.CanvasTexture(cv); LT.wrapT = THREE.RepeatWrapping; return LT; };
function ruts(sc, hAt, T, b, { deep = false } = {}) { const out = []; const hw = Math.max(Math.abs(b.min.z), b.max.z);
  for (const sd of [-1, 1]) { const tx = ladderTex().clone(); tx.needsUpdate = true; tx.wrapT = THREE.RepeatWrapping; const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshStandardMaterial({ map: tx, transparent: true, depthWrite: false, roughness: 1, opacity: deep ? 1 : 0.6 }));
    m.userData = { sd, noClip: true }; sc.add(m); out.push(m); }
  return { set(x0, x1, z, wd) { out.forEach(m => { const L = Math.max(0.01, x1 - x0); m.scale.set(wd, L, 1); m.position.set((x0 + x1) / 2, hAt((x0 + x1) / 2, z) + 0.02, z + m.userData.sd * (hw - wd / 2)); m.rotation.set(-Math.PI / 2, 0, Math.PI / 2); m.material.map.repeat.set(1, L / 0.6); m.visible = L > 0.05; }); } };
}
// snow kicked up by the tracks
function spray(sc, { n = 26, seed = 5, op = 0.55 } = {}) { const rn = RN(seed); const S = []; for (let i = 0; i < n; i++) { const s = smokeSprite(0xf2f5fa); s.userData = { p: rn(), sd: rn() < 0.5 ? -1 : 1, v: 0.6 + rn() }; sc.add(s); S.push(s); }
  return { set(t, pos, hw, k = 1, back = -1) { S.forEach(s => { const u = s.userData, a = (t * 1.3 * u.v + u.p) % 1; s.position.set(pos.x + back * a * 2.2, pos.y + 0.15 + a * 1.1 - a * a * 0.7, pos.z + u.sd * (hw - 0.25 + a * 0.6)); s.scale.setScalar(0.4 + a * 1.6); s.material.opacity = op * k * (1 - a) * Math.min(1, a * 6); s.visible = k > 0.01; }); } };
}
// Ostketten: steel extension plates bolted to the outer edge of the track links (bottom run + top run, both sides)
function plates(T, b) { const hw = b.max.z; const top = surf(T, V(mid(b), b.max.y + 2, hw - 0.18), V(0, -1, 0)); const ty = top && top.y < 1.1 ? top.y : 0.72;
  const g = new THREE.BoxGeometry(0.12, 0.035, 0.22); const m = new THREE.MeshStandardMaterial({ color: 0x8a8a84, roughness: 0.45, metalness: 0.75 }); const P = [];
  for (const sd of [-1, 1]) for (const y of [0.03, ty + 0.012]) for (let x = b.min.x + 0.75; x < b.max.x - 0.75; x += 0.16) P.push([x, y + 0.02, sd * (hw - 0.02)]);
  P.sort((a, c) => a[0] - c[0]);
  const im = new THREE.InstancedMesh(g, m, P.length); const M = new THREE.Matrix4(); P.forEach((p, i) => { M.makeTranslation(p[0], p[1], p[2]); im.setMatrixAt(i, M); }); im.castShadow = true; im.frustumCulled = false; im.userData.noClip = true; im.userData.noSnow = true; T.add(im);
  return { im, n: P.length, ty, set(k) { im.count = Math.round(P.length * clamp(k)); im.visible = im.count > 0; } };
}
// dimension bracket between two 3D points (SVG), label under it
const DIM = (c, W, H, a, b, text, col, t0, side = 0) => { c.updateMatrixWorld(true); const age = TT - t0; if (age < 0) return ''; const k = eo(age / 0.35), kb = eo((age - 0.2) / 0.3);
  const P = v => { const p = v.clone().project(c); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; }; const [ax, ay] = P(a), [bx, by] = P(b); const mx = (ax + bx) / 2, my = (ay + by) / 2; const ex = ax + (bx - ax) * k, ey = ay + (by - ay) * k;
  const nx = -(by - ay), ny = bx - ax, nl = Math.hypot(nx, ny) || 1, tx = nx / nl * 18, ty = ny / nl * 18;
  return `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${W}" height="${H}"><g stroke="${col}" stroke-width="7" stroke-linecap="round"><line x1="${ax}" y1="${ay}" x2="${ex}" y2="${ey}"/><line x1="${ax - tx}" y1="${ay - ty}" x2="${ax + tx}" y2="${ay + ty}"/>${k > 0.98 ? `<line x1="${bx - tx}" y1="${by - ty}" x2="${bx + tx}" y2="${by + ty}"/>` : ''}</g></svg>`
    + `<div style="position:absolute;left:${mx - 180 + side * 150}px;width:360px;white-space:nowrap;top:${my - 140}px;text-align:${side > 0 ? 'left' : side < 0 ? 'right' : 'center'};opacity:${kb};font:900 50px/1.05 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill">${text}</div>`; };
// comparison card: two bars grow, numbers count up
const BARS = (W, H, t, rows) => { const k = eo(t / 0.4); let h = `<div style="position:absolute;left:${W * 0.06}px;top:${H * 0.1}px;width:${W * 0.78}px;opacity:${k};transform:translateY(${(1 - k) * -30}px);background:linear-gradient(135deg,rgba(16,20,14,.88),rgba(44,50,36,.75));border-radius:18px;padding:22px 26px;border:2px solid #ffffff44;box-sizing:border-box">`
  + `<div style="font:900 34px/1 Lab;color:#cfd6c4;letter-spacing:2px;margin-bottom:16px">TRACK WIDTH</div>`;
  rows.forEach(([name, v, max, col, t0]) => { const u = eo((t - t0) / 0.7); h += `<div style="display:flex;align-items:center;margin:12px 0"><div style="width:190px;white-space:nowrap;font:900 32px/1 Lab;color:#fff">${name}</div><div style="flex:1;height:40px;background:#ffffff18;border-radius:8px;overflow:hidden"><div style="width:${100 * v / max * u}%;height:100%;background:${col};border-radius:8px"></div></div><div style="width:150px;white-space:nowrap;text-align:right;font:900 46px/1 Lab;color:${col}">${u > 0.01 ? Math.round(v * u) + ' cm' : ''}</div></div>`; });
  return h + '</div>'; };
const drive = (w, i, x, z, bob = 0.02, t = 0) => { const T = w.TS[i]; T.position.set(x, w.hAt(x, z) + Math.sin(t * 9) * bob, z); T.rotation.z = Math.sin(t * 5.3) * 0.006; };
const hwOf = b => Math.max(Math.abs(b.min.z), b.max.z);

// 0 hook: a Panzer IV stuck to its hull in deep snow, tracks churning; behind it a T-34 drives straight past on top of the snow
function f_hook({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.3, tanks: [[0, 0, 0, 'pz4'], [-6, -10, 0, 't34']], flats: [[-12, -10, 7], [6, -10, 7]] }); const c = cam(W > H ? 40 : 50); const d = D(0);
  const S = sink(w, 0, 0.62); S.set(1); const sp = spray(w.scene, { seed: 3 }); const R = ruts(w.scene, w.hAt, w.TS[1], w.TB[1]); const b1 = w.TB[1];
  const m = w.T.localToWorld(V(mid(w.tb), 0, 0));
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const x = lerp(-5, 2.5, t / (d + 2.2)); drive(w, 1, x, -10, 0.02, t); R.set(-30, x + b1.min.x + 0.3, -10, 0.55);
    S.set(1); w.T.position.y += Math.sin(t * 13) * 0.012; w.T.rotation.x = Math.sin(t * 7) * 0.006; sp.set(t, w.T.localToWorld(V(w.tb.min.x + 0.6, -0.3, 0)), hwOf(w.tb), 1);
    const C0 = WD('soviet@l1', 0, 0.5) - 0.1; let gfx = HOOK(W, H, t, 'WHY DID THIS<br>TANK SINK?');
    if (t < C0) { const u = easeOut(range(t, 0, C0)); const ang = lerp(0.35, 0.75, u), dist = lerp(9.4, 7.6, u); place(c, [m.x + Math.cos(ang) * dist, lerp(1.2, 1.6, u), m.z + Math.sin(ang) * dist], [m.x - 1.0, 0.7, m.z - 2.5]); }
    else { const k = t - C0, u = easeInOut(range(k, 0, d - C0)); place(c, [x + lerp(5.5, 3.5, u), 0.9, -10 + 6.2], [x + 0.8, 0.9, -10]); const tr = WD('right@l1', 0, 0.8);
      gfx = (t > tr ? BIG(H, 'DROVE RIGHT OVER', t - tr, '#7dffa0') : ''); }
    addShake(c, t, 0.4, 1);
    return COLD({ gfx });
  } };
}
// 1 the difference is under the tank: low along the buried track, snow packed up to the fenders
function f_under({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.0, tanks: [[0, 0, 0, 'pz4']] }); const c = cam(W > H ? 40 : 46); const d = D(1); const S = sink(w, 0, 0.45); S.set(1);
  const sp = spray(w.scene, { seed: 9, op: 0.4 }); const hw = w.tb.max.z; const tt = WD('tracks@l2', 1, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); S.set(1); w.T.position.y += Math.sin(t * 13) * 0.01; sp.set(t, w.T.localToWorld(V(w.tb.min.x + 0.6, -0.25, 0)), hw, 0.7);
    const u = easeInOut(range(t, 0, d)); const q = w.T.localToWorld(V(lerp(w.tb.max.x + 0.6, w.tb.max.x - 0.6, u), 0, hw + 3.4));
    place(c, [q.x, 1.0, q.z], [w.T.position.x + lerp(0.6, -0.4, u), 0.2, hw]); addShake(c, t, 0.3, 2);
    return COLD({ gfx: t > tt ? TAG(c, W, H, w.T.localToWorld(V(w.tb.max.x - 1.4, 0.0, hw + 0.05)), 'THE TRACKS', -40, -320, '#ffd400', tt) : '' });
  } };
}
// 2 measured: both tanks nose to camera on hard snow, a bracket across each track + a bar card that counts up
function f_width({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.5, tanks: [[0, -1.75, 0, 'pz4'], [0.4, 1.75, 0, 't34']] }); const c = cam(W > H ? 40 : 44); const d = D(2);
  const [bp, bt] = w.TB; const tp = WD('forty@l3', 2, 0.25), tt = WD('fifty-five@l3', 2, 0.7);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(9.2, 8.6, u), lerp(1.3, 1.4, u), lerp(-0.3, -0.15, u)], [0.4, 0.75, 0]); addShake(c, t, 0.25, 3);
    const P = w.TS[0], T3 = w.TS[1]; const xp = P.position.x + bp.max.x - 0.25, xt = T3.position.x + bt.max.x - 0.25;
    const a1 = V(xp, 0.5, P.position.z + bp.max.z - 0.40), a2 = V(xp, 0.5, P.position.z + bp.max.z), b1 = V(xt, 0.5, T3.position.z + bt.min.z), b2 = V(xt, 0.5, T3.position.z + bt.min.z + 0.55);
    return COLD({ gfx: DIM(c, W, H, a1, a2, 'PANZER IV<br>40 cm', '#ff6a4a', tp, 1) + DIM(c, W, H, b1, b2, 'T-34<br>55 cm', '#7dffa0', tt, -1) + (t > tp ? BARS(W, H, t - tp, [['PANZER IV', 40, 55, '#ff6a4a', 0.1], ['T-34', 55, 55, '#7dffa0', tt - tp]]) : '') });
  } };
}
// 3 why it works: tanks turn to x-ray ghosts, weight pushes down, the snow under each track lights up (narrow = red, wide = green)
function f_spread({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.5, tanks: [[0, -2.4, 0, 'pz4'], [0.4, 2.4, 0, 't34']], snowRate: 0.5 }); const c = cam(W > H ? 40 : 44); const d = D(3);
  const gh = w.TS.map(T => { const ms = []; T.traverse(o => { if (o.isMesh && !o.isInstancedMesh) ms.push([o, o.material]); }); return ms; }); const XM = [xrayMat(0xff7a5a, 0.4, 0.06), xrayMat(0x7dffa0, 0.4, 0.06)];
  const pads = w.TS.map((T, i) => { const b = w.TB[i], wd = i ? 0.55 : 0.40, col = i ? 0x5dff8a : 0xff4a2a; const g = new THREE.Group(); w.scene.add(g); const hw = hwOf(b);
    for (const sd of [-1, 1]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(b.max.x - b.min.x - 1.0, wd), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
      m.rotation.x = -Math.PI / 2; m.position.set(T.position.x + mid(b), w.hAt(T.position.x, T.position.z) + 0.04, T.position.z + sd * (hw - wd / 2)); g.add(m); } return g; });
  const ar = w.TS.map((T, i) => { const g = new THREE.Group(); const mm = toonGlow(i ? 0x7dffa0 : 0xff7a5a, 0.9); const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.2, 12), mm), hd = new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.45, 16), mm); hd.rotation.x = Math.PI; sh.position.y = 0.6; hd.position.y = -0.2; g.add(sh, hd); g.position.set(T.position.x + mid(w.TB[i]), 3.6, T.position.z); w.scene.add(g); return g; });
  const ts = WD('snowshoes@l4', 3, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const xk = range(t, 0.2, 0.8);
    gh.forEach((ms, i) => ms.forEach(([o, m0]) => { o.material = xk > 0.5 ? XM[i] : m0; })); w.TS.forEach(T => T.children.forEach(o => { if (o.isInstancedMesh) o.visible = xk < 0.5; }));
    ar.forEach(g => { const k = easeOut(range(t, 0.5, 1.2)); g.visible = k > 0; g.position.y = 3.9 - k * 0.6 + Math.sin(t * 4) * 0.05; });
    pads.forEach((g, i) => g.children.forEach(m => { m.material.opacity = 0.75 * easeInOut(range(t, 0.9 + i * 0.3, 1.6 + i * 0.3)) * (0.85 + 0.15 * Math.sin(t * 6)); }));
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(12.5, 11.5, u), lerp(9.5, 10.0, u), lerp(-5.0, -4.2, u)], [-0.6, 0, 0]); addShake(c, t, 0.2, 4);
    const P0 = w.TS[0].position, P1 = w.TS[1].position;
    return COLD({ gfx: (t > ts ? '' : TAG(c, W, H, V(P0.x + mid(w.TB[0]), 0.1, P0.z + w.TB[0].max.z - 0.2), 'PRESSES DEEP', 40, -250, '#ff6a4a', 1.2) + TAG(c, W, H, V(P1.x + mid(w.TB[1]), 0.1, P1.z + w.TB[1].min.z + 0.27), 'SPREADS OUT', -40, -430, '#7dffa0', 1.6)) + (t > ts ? BIG(H, 'LIKE SNOWSHOES', t - ts, '#ffffff') : '') });
  } };
}
// 4 the T-34 rolls past the camera on top of the snow, leaving light prints; the stuck Panzer behind it
function f_top({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.1, tanks: [[0, 0, 0, 't34'], [-4, -9, 0.3, 'pz4']], flats: [[-10, 0, 7], [10, 0, 7]] }); const c = cam(W > H ? 40 : 46); const d = D(4); const b = w.TB[0];
  const S = sink(w, 1, 0.6); S.set(1); const R = ruts(w.scene, w.hAt, w.TS[0], b); const sp = spray(w.scene, { seed: 4, op: 0.3 }); const tt = WD('top@l5', 4, 0.75);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); S.set(1); const x = lerp(-5.5, 2.5, t / d); drive(w, 0, x, 0, 0.025, t); R.set(-30, x + b.min.x + 0.3, 0, 0.55);
    sp.set(t, V(x + b.min.x + 0.4, 0, 0), hwOf(b), 0.6);
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-1.0, 3.0, u), 1.4, 8.8], [x + 0.4, 0.8, 0]); addShake(c, t, 0.35, 5);
    return COLD({ gfx: TAG(c, W, H, V(x + mid(b), 0.02, b.max.z), 'BARELY SINKS', -40, -420, '#7dffa0', 0.8) + (t > tt ? BIG(H, 'STAYED ON TOP', t - tt, '#7dffa0') : '') });
  } };
}
// 5 the Germans copy it: a crewman bolts wide steel plates onto the Panzer IV track links ("east tracks")
function f_ost({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.6, tanks: [[0, 0, 0, 'pz4']] }); const c = cam(W > H ? 40 : 46); const d = D(5); const hw = w.tb.max.z; const PL = plates(w.T, w.tb); PL.set(0);
  const p = ger(w.scene); const tb2 = WD('bolted@l6', 5, 0.35), te = WD('east@l6', 5, 0.8);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const k = easeInOut(range(t, tb2 - 0.2, d - 0.3)); PL.set(k); const px = lerp(w.tb.min.x + 0.9, w.tb.max.x - 0.9, k);
    p.root.position.copy(w.T.localToWorld(V(px + 0.6, 0, hw + 0.8))); p.pose('crouch', t, { from: 0.2, face: Math.PI, loop: true });
    const u = easeInOut(range(t, 0, d)); const fx = w.T.localToWorld(V(px, 0, 0)).x; place(c, [fx + 1.6, 1.9, hw + 4.2], [fx - 0.4, 0.4, hw]); addShake(c, t, 0.3, 6);
    return COLD({ gfx: (t > tb2 && t < te ? TAG(c, W, H, w.T.localToWorld(V(Math.max(w.tb.min.x + 0.9, px - 0.9), 0.06, hw + 0.12)), 'WIDER PLATES', -40, -330, '#ffd400', tb2 + 0.2) : '') + (t > te ? BIG(H, 'EAST TRACKS', t - te, '#ffd84a') : '') });
  } };
}
// 6 payoff = the hook again: the same Panzer IV, now on wide tracks, rolls over the snow beside a T-34; crane up, hold
function f_end({ makeStage, W, H }) {
  const w = steppe(makeStage, { az: 2.3, tanks: [[0, 0, 0, 'pz4'], [-6, -7, 0, 't34']], snowRate: 0.6, flats: [[-12, -7, 7], [6, -7, 7], [8, 0, 7]] }); const c = cam(W > H ? 40 : 50); const d = D(6);
  const PL = plates(w.T, w.tb); PL.set(1); const R = ruts(w.scene, w.hAt, w.TS[0], w.tb); const R2 = ruts(w.scene, w.hAt, w.TS[1], w.TB[1]); const tb = WD('bigger@l7', 6, 0.6);
  return { scene: w.scene, camera: c, update(t) { TT = t; tickS(w, t); const x = lerp(-1.5, 4.5, t / (d + 0.5)), x2 = lerp(-6, 0.5, t / (d + 0.5)); drive(w, 0, x, 0, 0.02, t); drive(w, 1, x2, -7, 0.02, t + 1);
    R.set(-30, x + w.tb.min.x + 0.3, 0, 0.4); R2.set(-30, x2 + w.TB[1].min.x + 0.3, -7, 0.55);
    const u = easeInOut(range(t, 0, d)); const m = V(x + 1.0, 0, -2.5); const ang = lerp(0.5, 0.95, u), dist = lerp(9.5, 13, u); place(c, [m.x + Math.cos(ang) * dist, lerp(1.6, 4.6, u), m.z + Math.sin(ang) * dist], [m.x - 0.5, 0.8, m.z]);
    return COLD({ gfx: t > tb ? BIG(H, 'BIGGER SHOES', t - tb, '#ffd84a') : '' });
  } };
}
const BUILD = [f_hook, f_under, f_width, f_spread, f_top, f_ost, f_end];
const CUTS = [[WD('soviet@l1', 0, 0.5) - 0.1], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
