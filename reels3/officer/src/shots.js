// Style sheet portrait (16 Dec 2026): ONE army officer (real MakeHuman actor, olive field jacket, M1 helmet with
// captain's bars) rendered as data passes; tools/stylize.py turns them into 20+ animation looks.
// ?pass= beauty | albedo | normal | depth | mask | toon | clay | thermal | xray
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal, CLIPS } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { V, cam, place, shake } from './anim.js';

await loadCast(['real_dad'], { st_duck: './assets/kimodo/st_duck.bvh', st_peek: './assets/kimodo/st_peek.bvh', scared: './assets/kimodo/scared.bvh', ch_shock: './assets/kimodo/ch_shock.bvh' });
export const DURATION = new URLSearchParams(location.search).has('reel') ? 29.78 : new URLSearchParams(location.search).has('test') ? 7.5 : 2;
export const CAPTIONS = [];
export const LABELS = [];
export const FADES = [];
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'beauty';

function officer() {
  const p = makeReal({ who: 'real_dad', height: 1.8, idle: QS.has('reel') ? [0.3, 0.08] : [0.5, 0.25], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#8f8a5c'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.9; } });
  const h = m1Helmet(p); h.strap(true);
  // captain's bars (two silver bars) painted on the helmet front, just above the brim
  const bars = new THREE.Group(); const bm = new THREE.MeshStandardMaterial({ color: 0xe8e8e0, metalness: 0.85, roughness: 0.25 });
  for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.0045, 0.03, 0.004), bm); b.position.x = sx * 0.006; bars.add(b); }
  bars.userData.noClip = true; h.helmet.add(bars); bars.position.set(0, 0.035, 0.17 + 0.0); bars.rotation.x = -0.35;
  // officer's "follow me" stripe: vertical white bar painted down the BACK of the shell (unit lathe space, child of the shell)
  const prof = [[0, 1], [0.3, 0.975], [0.58, 0.885], [0.79, 0.72], [0.92, 0.5], [0.985, 0.25], [1.0, 0.05]];
  const at = (u, a) => { let k = 0; while (k < prof.length - 2 && prof[k + 1][1] > u) k++; const [r0, y0] = prof[k], [r1, y1] = prof[k + 1], f = (u - y0) / (y1 - y0 || 1), r = r0 + (r1 - r0) * f;
    const sx = Math.sin(a), cz = -Math.cos(a), low = 1 - Math.min(1, Math.max(0, u / 0.9)); return [sx * r * 1.012, u - (0.3 * sx * sx + 0.12 * Math.max(0, -cz)) * low * 0.9, cz * r * 1.012]; };
  const P = [], I = []; const N = 24;
  for (let i = 0; i <= N; i++) { const u = 0.9 - i / N * 0.78; P.push(...at(u, -0.085), ...at(u, 0.085)); if (i) { const b = (i - 1) * 2; I.push(b, b + 1, b + 2, b + 1, b + 3, b + 2); } }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sg.setIndex(I); sg.computeVertexNormals();
  const stripe = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: 0xf2efe6, roughness: 0.7, side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0 }));
  stripe.name = 'stripe_paint'; stripe.userData.noClip = true; h.shell.add(stripe); stripe.visible = QS.has('reel');
  if (QS.has('reel')) { bars.visible = false; h.helmet.scale.multiplyScalar(1.045); }
  return { p, h, bars, stripe };
}

// olive undershirt in the open collar: raycast a grid over the V onto the posed body, paint those skin UVs olive
function makeTie(S, scene, h) {
  S.p.root.updateMatrixWorld(true); let body = null; S.p.root.traverse(o => { if (o.isSkinnedMesh && o.material && /\.body$/.test(o.material.name)) body = o; });
  const img = body.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height; const x = cv.getContext('2d'); x.drawImage(img, 0, 0);
  const rc = new THREE.Raycaster(), flip = body.material.map.flipY;
  const uvAt = (px, py) => { rc.set(V(h.x + px, py, h.z + 1), V(0, 0, -1)); const hit = rc.intersectObject(body, false)[0]; return hit && hit.uv ? [hit.uv.x * cv.width, (flip ? 1 - hit.uv.y : hit.uv.y) * cv.height] : null; };
  const NL = dx => h.y - 0.262 + 5 * dx * dx, ST = 0.005, NX = 18, NY = 34, G = [];
  for (let i = -NX; i <= NX; i++) { G[i + NX] = []; for (let j = 0; j <= NY; j++) { const dx = i * ST; G[i + NX][j] = uvAt(dx, NL(dx) + 0.006 - j * ST); } }
  x.fillStyle = '#4f5233'; x.strokeStyle = '#4f5233'; x.lineWidth = 1.5;
  for (let i = 0; i < 2 * NX; i++) for (let j = 0; j < NY; j++) { const q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; if (q.some(v => !v)) continue;
    x.beginPath(); q.forEach((v, k) => k ? x.lineTo(...v) : x.moveTo(...v)); x.closePath(); x.fill(); x.stroke(); }
  // ribbed collar band along the neckline
  const hem = []; for (let i = -NX * 2; i <= NX * 2; i++) { const dx = i * ST / 2, v = uvAt(dx, NL(dx) - 0.002); if (v) hem.push(v); }
  x.strokeStyle = '#3d4027'; x.lineWidth = cv.width / 260; x.lineJoin = 'round'; x.beginPath(); hem.forEach((v, k) => k ? x.lineTo(...v) : x.moveTo(...v)); x.stroke();
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = flip; tx.wrapS = body.material.map.wrapS; tx.wrapT = body.material.map.wrapT;
  body.material.map = tx; body.material.needsUpdate = true; return 1;
}

function s_portrait({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-4, 3, 2.2], sun: 2.6 }); scene.environmentIntensity = 0.7;
  const rimW = new THREE.DirectionalLight(0xffc890, 1.6); rimW.position.set(3, 2, -2.5); scene.add(rimW);
  const S = officer(); scene.add(S.p.root);
  // soft studio backdrop
  const bd = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshStandardMaterial({ color: 0x55606a, roughness: 1 })); bd.position.set(0, 1, -2.2); bd.receiveShadow = true; scene.add(bd);
  const c = cam(28);
  let swapped = false;
  const swap = () => { swapped = true; const meshes = []; S.p.root.traverse(o => { if (o.isMesh) meshes.push(o); });
    const kind = o => { const n = (o.name + ' ' + (o.material && o.material.name)).toLowerCase(); if (/body|ears|lips/.test(n)) return 'skin'; if (/eye|brow|lash/.test(n)) return 'eye'; if (/teeth|tongue/.test(n)) return 'teeth'; if (/hair|short0/.test(n)) return 'hair'; if (/suit|shirt|jacket|pant|shoe/.test(n)) return 'cloth'; return 'metal'; };
    if (PASS === 'albedo') { for (const o of meshes) { const m = o.material; o.material = new THREE.MeshBasicMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, alphaTest: m.alphaTest || 0, side: m.side }); } bd.visible = false; scene.userData.sky.visible = false; }
    if (PASS === 'normal' || PASS === 'depth' || PASS === 'mask') { bd.visible = false; scene.userData.sky.visible = false;
      const mk = m => PASS === 'normal' ? new THREE.MeshNormalMaterial({ alphaTest: m.alphaTest || 0, map: m.alphaTest ? m.map : null }) : PASS === 'mask' ? new THREE.MeshBasicMaterial({ color: 0xffffff, alphaTest: m.alphaTest || 0, map: m.alphaTest ? m.map : null }) : new THREE.MeshDepthMaterial({ alphaTest: m.alphaTest || 0, map: m.alphaTest ? m.map : null });
      for (const o of meshes) o.material = mk(o.material);
      if (PASS === 'mask') for (const o of meshes) { o.material.color.set(0xffffff); if (o.material.map) { o.material.map = o.material.map; } } }
    if (PASS === 'toon') { const g = new THREE.DataTexture(new Uint8Array([90, 90, 90, 255, 175, 175, 175, 255, 255, 255, 255, 255]), 3, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true;
      for (const o of meshes) { const m = o.material; o.material = new THREE.MeshToonMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, gradientMap: g, alphaTest: m.alphaTest || 0, side: m.side }); } }
    if (PASS === 'clay') { const cl = { skin: 0xd9a27a, cloth: 0x6f7a45, metal: 0x55603a, eye: 0xffffff, hair: 0x3a2a20, teeth: 0xeeeeee };
      const nT = (() => { const N = 256, cv = document.createElement('canvas'); cv.width = cv.height = N; const x = cv.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, N, N); let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
        for (let i = 0; i < 900; i++) { x.strokeStyle = `rgba(${r() > 0.5 ? 160 : 96},${r() > 0.5 ? 160 : 96},255,0.35)`; x.lineWidth = 1 + r() * 2; x.beginPath(); const cx = r() * N, cy = r() * N, rr = 3 + r() * 8; x.arc(cx, cy, rr, r() * 6, r() * 6 + 2); x.stroke(); }
        const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); return t; })();
      for (const o of meshes) { const k = kind(o), m = o.material; if (k === 'eye' && /brow|lash/i.test(o.name)) { o.visible = false; continue; }
        o.material = new THREE.MeshPhysicalMaterial({ color: cl[k] ?? 0x888888, roughness: 0.75, sheen: 0.3, normalMap: nT, normalScale: new THREE.Vector2(0.07, 0.07), alphaTest: m.alphaTest || 0, map: k === 'hair' ? m.map : null }); }
      S.bars.children.forEach(b => b.material = new THREE.MeshStandardMaterial({ color: 0xdddddd, roughness: 0.6 })); }
    if (PASS === 'thermal') { bd.material = new THREE.MeshBasicMaterial({ color: 0x151515 }); scene.userData.sky.visible = false;
      const T = { skin: 0.92, eye: 0.97, teeth: 0.8, cloth: 0.55, hair: 0.5, metal: 0.25 };
      for (const o of meshes) { const k = kind(o), v = T[k] ?? 0.3, m = o.material; const mm = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, color: new THREE.Color(v, v, v), alphaTest: m.alphaTest || 0, map: k === 'hair' ? m.map : null }); if (k === 'hair') o.visible = false; o.material = mm; }
      S.bars.children.forEach(b => b.material = new THREE.MeshLambertMaterial({ color: 0x404040 })); }
    if (PASS === 'xray') { scene.userData.sky.visible = false; bd.material = new THREE.MeshBasicMaterial({ color: 0x020814 }); S.p.xray(0x7fe8ff);
      S.h.shell.material = S.p.meshes[0].material; }
  };
  return { scene, camera: c, update(t) {
    const p = S.p; p.tick(0.5); p.useClip(null, 0, 1);
    p.setPose({ ...RELAX, spine: [0, -0.18, 0], chest: [0, -0.12, 0], neck: [0.02, 0.14, 0], head: [0.03, 0.14, 0] });
    p.setFace({ brow: -0.35, look: [0.05, 0.02], smile: 0.0 });
    const h = p.headPos(); place(c, [h.x + 0.42, h.y - 0.1, h.z + 1.6], [h.x + 0.0, h.y - 0.24, h.z]);
    if (!S.tie) S.tie = makeTie(S, scene, h);
    if (!swapped) swap();
    const raw = ['albedo', 'normal', 'depth', 'mask'].includes(PASS);
    if (PASS === 'depth') { c.near = 0.9; c.far = 1.9; c.updateProjectionMatrix(); }
    const out = raw ? { raw: true, linear: PASS !== 'albedo' } : { exposure: PASS === 'thermal' ? 1.0 : 1.15, bloom: PASS === 'xray' ? 1.2 : 0.3, night: 0, vig: 0.25 };
    if (PASS === 'thermal') { out.bloom = 0; out.vig = 0; out.raw = true; out.linear = false; }
    return out;
  } };
}
// ===== 7.5 s moving style test (?test=1&pass=look|normal): ink -> cel wipe, peek, shell flash, thermal duck, cel close-up =====
function s_test({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-4, 3, 2.2], sun: 2.6 }); scene.environmentIntensity = 0.7;
  const rimW = new THREE.DirectionalLight(0xffc890, 1.6); rimW.position.set(3, 2, -2.5); scene.add(rimW);
  const S = officer(); scene.add(S.p.root);
  const bd = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshStandardMaterial({ color: 0x55606a, roughness: 1 })); bd.position.set(0, 1, -2.2); bd.receiveShadow = true; scene.add(bd);
  const c = cam(28); let ready = false; const sets = {};
  const kind = o => { const n = (o.name + ' ' + (o.material && o.material.name)).toLowerCase(); if (/body|ears|lips/.test(n)) return 'skin'; if (/eye|brow|lash/.test(n)) return 'eye'; if (/teeth|tongue/.test(n)) return 'teeth'; if (/hair|short0/.test(n)) return 'hair'; if (/suit|shirt|jacket|pant|shoe/.test(n)) return 'cloth'; return 'metal'; };
  const prep = () => { ready = true; const meshes = []; S.p.root.traverse(o => { if (o.isMesh) meshes.push(o); });
    const g = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 205, 205, 205, 255, 255, 255, 255, 255]), 3, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true;
    const T = { skin: 0.92, eye: 0.97, teeth: 0.8, cloth: 0.55, hair: 0.5, metal: 0.25 };
    for (const o of meshes) { const m = o.material, k = kind(o);
      o.userData.m = { toon: new THREE.MeshToonMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, gradientMap: g, alphaTest: m.alphaTest || 0, side: m.side }),
        thermal: new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, color: new THREE.Color().setScalar(T[k] ?? 0.3), alphaTest: m.alphaTest || 0 }),
        normal: new THREE.MeshNormalMaterial({ alphaTest: m.alphaTest || 0, side: m.side }) }; o.userData.k = k; o.userData.vis0 = o.visible; }
    sets.meshes = meshes; };
  const look = name => { for (const o of sets.meshes) { o.material = o.userData.m[name]; o.visible = o.userData.vis0 && !(o.userData.k === 'hair' && name === 'thermal'); }
    bd.visible = name !== 'normal'; scene.userData.sky.visible = name === 'toon'; bd.material.color.set(name === 'thermal' ? 0x151515 : 0x55606a); };
  const PEEK = !!CLIPS.st_peek, DUCK = !!CLIPS.st_duck;
  return { scene, camera: c, update(t) {
    const p = S.p; p.tick(t);
    const seg = t < 4.0 ? 'a' : t < 6.0 ? 'b' : 'c';
    if (seg === 'b') p.useClip(QS.get('clip') || 'scared', +(QS.get('cf') || 0) - 4.0, 1.0); else p.useClip(null, 0, 1);
    // idle mocap + anticipation head turns: scans the horizon, then finds the lens
    const keys = seg === 'a' ? [[0, -0.35, 0.05], [1.9, 0.12, 0.0], [3.2, 0.3, 0.06]] : [[6.0, -0.25, 0.08], [6.45, 0.12, 0.0]];
    let yaw = 0, pit = 0, py = 0, pp = 0; for (const [t0, y, q] of keys) { if (t < t0) break; const u = Math.min(1, (t - t0) / 0.45), k = u * u * (3 - 2 * u); yaw = py + (y - py) * k; pit = pp + (q - pp) * k; py = y; pp = q; }
    if (seg === 'b') p.setPose({ ...RELAX }); else p.setPose({ ...RELAX, spine: [0, -0.18 + yaw * 0.2, 0], chest: [Math.sin(t * 2.4) * 0.02, -0.12 + yaw * 0.3, 0], neck: [pit * 0.6, 0.14 + yaw * 0.9, 0], head: [pit * 0.6, 0.14 + yaw * 0.9, 0] });
    p.setFace({ brow: seg === 'b' ? -0.7 : -0.35, wide: seg === 'b' ? 0.5 : 0, look: [0.05, 0.02] });
    S.p.root.updateMatrixWorld(true); const h = p.headPos();
    if (!S.tie) S.tie = makeTie(S, scene, h);
    if (!ready) prep();
    const PASS2 = QS.get('pass') || 'look';
    look(PASS2 === 'normal' ? 'normal' : seg === 'b' ? 'thermal' : 'toon');
    const e = x => x * x * (3 - 2 * x), r = (a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
    let pos, tgt;
    if (seg === 'a') { const k = e(r(0, 4)); pos = [h.x + 0.6 - 0.25 * k, h.y - 0.1, h.z + 1.75 - 0.25 * k]; tgt = [h.x, h.y - 0.24 + 0.04 * k, h.z]; }
    else if (seg === 'b') { const k = e(r(4, 6)); pos = [h.x + 0.35 - 0.1 * k, h.y - 0.35, h.z + 1.25 - 0.15 * k]; tgt = [h.x, h.y - 0.2, h.z]; }
    else { const k = e(r(6, 7.5)); pos = [h.x + 0.12, h.y - 0.02, h.z + 1.3 - 0.2 * k]; tgt = [h.x, h.y - 0.11, h.z]; }
    place(c, pos, tgt); if (seg === 'b') { const sk = shake(t, 1 + 8 * Math.exp(-(t - 4) * 3), 3); c.position.x += sk[0]; c.position.y += sk[1]; }
    if (PASS2 === 'normal') return { raw: true, linear: true };
    return seg === 'b' ? { raw: true, linear: false } : { exposure: 1.15, bloom: 0.3, night: 0, vig: 0.25 };
  } };
}
// ===== 30 s talking reel (?reel=1&pass=look|normal): why officers wore a white stripe on the BACK of the helmet =====
import { RT } from './reel_timing.js';
export const SEGS = [0, 3.30, 6.33, 9.60, 11.16, 13.45, 17.10, 21.18, 24.78, RT.dur];
function s_reel({ makeStage }) {
  const scene = makeStage({ shadowSize: 2, sunDir: [-4, 3, 2.2], sun: 2.6 }); scene.environmentIntensity = 0.7;
  const rimW = new THREE.DirectionalLight(0xffc890, 1.6); rimW.position.set(3, 2, -2.5); scene.add(rimW);
  const back = new THREE.DirectionalLight(0xffffff, 1.3); back.position.set(-1, 2.5, -4); scene.add(back);
  const S = officer(); scene.add(S.p.root);
  const c = cam(28); let ready = false; const meshes = [];
  const kind = o => { const n = (o.name + ' ' + (o.material && o.material.name)).toLowerCase(); if (/body|ears|lips/.test(n)) return 'skin'; if (/eye|brow|lash/.test(n)) return 'eye'; if (/teeth|tongue/.test(n)) return 'teeth'; if (/hair|short0/.test(n)) return 'hair'; if (/stripe/.test(n)) return 'stripe'; if (/suit|shirt|jacket|pant|shoe/.test(n)) return 'cloth'; return 'metal'; };
  const prep = () => { ready = true; S.p.root.traverse(o => { if (o.isMesh) meshes.push(o); });
    const g = new THREE.DataTexture(new Uint8Array([150, 150, 150, 255, 205, 205, 205, 255, 255, 255, 255, 255]), 3, 1); g.minFilter = g.magFilter = THREE.NearestFilter; g.needsUpdate = true;
    const T = { skin: 0.92, eye: 0.97, teeth: 0.8, cloth: 0.55, hair: 0.5, metal: 0.25, stripe: 0.3 };
    for (const o of meshes) { const m = o.material, k = kind(o);
      o.userData.m = { toon: new THREE.MeshToonMaterial({ map: m.map || null, color: m.color ? m.color.clone() : 0xffffff, gradientMap: g, alphaTest: m.alphaTest || 0, side: m.side }),
        thermal: new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, color: new THREE.Color().setScalar(T[k] ?? 0.3), alphaTest: m.alphaTest || 0 }),
        normal: new THREE.MeshNormalMaterial({ alphaTest: m.alphaTest || 0, side: m.side }) };
      if (k === 'stripe') o.userData.m.toon = new THREE.MeshBasicMaterial({ color: 0xf4f1e8, side: THREE.DoubleSide });
      o.userData.k = k; o.userData.vis0 = o.visible; } };
  const look = name => { for (const o of meshes) { o.material = o.userData.m[name]; o.visible = o.userData.vis0 && !(o.userData.k === 'hair' && name === 'thermal'); }
    scene.userData.sky.visible = name === 'toon'; };
  const PASS2 = QS.get('pass') || 'look';
  return { scene, camera: c, update(t) {
    const p = S.p; p.tick(t);
    let sg = 0; while (sg < SEGS.length - 2 && t >= SEGS[sg + 1]) sg++;
    const st = t - SEGS[sg], sd = SEGS[sg + 1] - SEGS[sg], e = x => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }, k = e(st / sd);
    if (sg === 3) p.useClip('scared', -SEGS[3] + 0.1, 1.0); else p.useClip(null, 0, 1);
    // head turns (anticipation-free smooth keys on top of the idle mocap); S1 = turns over his shoulder toward the camera
    const KEYS = { 0: [[0, 0, 0], [1.4, -0.85, 0.05]], 1: [[3.3, -0.1, 0.02], [5.2, 0.08, 0]], 2: [[6.33, 0.0, 0.0], [8.6, 0.12, 0.04]], 4: [[11.16, -0.05, 0], [12.4, 0.06, 0.02]],
      5: [[13.45, 0.25, 0.04], [15.2, -0.2, 0.06]], 6: [[17.1, 0.0, 0.05], [19.6, 0.15, 0.0]], 7: [[21.18, 0, 0]], 8: [[24.78, 0.3, 0.05], [27.2, 0.75, 0.02]] };
    let yaw = 0, pit = 0, py = 0, pp = 0; for (const [t0, y, q] of (KEYS[sg] || [])) { if (t < t0) break; const u = Math.min(1, (t - t0) / 0.6), kk = u * u * (3 - 2 * u); yaw = py + (y - py) * kk; pit = pp + (q - pp) * kk; py = y; pp = q; }
    if (sg === 3) p.setPose({ ...RELAX }); else p.setPose({ ...RELAX, spine: [0, yaw * 0.2, 0], chest: [Math.sin(t * 2.4) * 0.02, yaw * 0.3, 0], neck: [pit * 0.6, yaw * 0.6, 0], head: [pit * 0.6, yaw * 0.6, 0] });
    // lip sync from the voice loudness (30 fps envelope), small 'o' variation, natural blinks
    const fi = Math.min(RT.env.length - 1, Math.round(t * 30)), en = RT.env[fi] || 0, en2 = RT.env[Math.max(0, fi - 2)] || 0;
    const blink = [1.1, 4.6, 7.9, 12.2, 15.8, 19.3, 23.1, 26.4, 28.9].reduce((b, x) => Math.max(b, Math.max(0, 1 - Math.abs(t - x) / 0.08)), 0);
    p.setFace({ jaw: Math.min(0.75, en * 0.6), o: Math.max(0, en2 - en) * 0.8 + 0.15 * en * (0.5 + 0.5 * Math.sin(t * 17)), brow: sg === 3 ? -0.7 : -0.25 + 0.2 * en, wide: sg === 3 ? 0.5 : 0, blink, look: [0.03, 0.02] });
    S.p.root.updateMatrixWorld(true); const h = p.headPos();
    if (!S.tie) S.tie = makeTie(S, scene, h);
    if (!ready) prep();
    look(PASS2 === 'normal' ? 'normal' : sg === 3 ? 'thermal' : 'toon');
    S.stripe.material.emissiveIntensity = 0;
    let pos, tgt, fov = 28;
    if (sg === 0) { const a = 0.1 + 1.9 * k, R = 0.85 + 0.15 * k; pos = [h.x + Math.sin(a) * R, h.y + 0.02 - 0.06 * k, h.z - Math.cos(a) * R]; tgt = [h.x, h.y - 0.03 - 0.06 * k, h.z]; }
    else if (sg === 1) { pos = [h.x + 0.35, h.y - 0.1, h.z + 1.5 - 0.2 * k]; tgt = [h.x, h.y - 0.22, h.z]; }
    else if (sg === 2) { fov = 2.4; const wob = 1 - e(st / 2.2); pos = [h.x + 0.5, h.y + 0.25, h.z + 14]; tgt = [h.x + 0.22 * wob * Math.sin(t * 2.1), h.y + 0.02 - 0.25 * wob * Math.cos(t * 1.7), h.z]; }
    else if (sg === 3) { pos = [h.x + 0.3, h.y - 0.35, h.z + 1.2]; tgt = [h.x, h.y - 0.2, h.z]; }
    else if (sg === 4) { pos = [h.x + 0.1, h.y - 0.02, h.z + 1.3 - 0.15 * k]; tgt = [h.x, h.y - 0.1, h.z]; }
    else if (sg === 5) { pos = [h.x - 0.3, h.y - 0.12, h.z - 1.75 + 0.25 * k]; tgt = [h.x + 0.05, h.y - 0.08, h.z + 1]; }
    else if (sg === 6) { pos = [h.x + 0.2, h.y + 0.02, h.z - 1.1 + 0.15 * k]; tgt = [h.x, h.y - 0.02, h.z]; }
    else if (sg === 7) { pos = [h.x, h.y + 0.06, h.z - 1.25 + 0.06 * k]; tgt = [h.x, h.y + 0.0, h.z]; }
    else { pos = [h.x - 0.55 + 0.1 * k, h.y - 0.05, h.z - 0.95 + 0.15 * k]; tgt = [h.x, h.y - 0.08, h.z]; }
    c.fov = fov; place(c, pos, tgt); if (sg === 3) { const sk = shake(t, 1 + 8 * Math.exp(-st * 3), 3); c.position.x += sk[0]; c.position.y += sk[1]; }
    if (PASS2 === 'normal') return { raw: true, linear: true };
    return sg === 3 ? { raw: true, linear: false } : { exposure: 1.15, bloom: 0.3, night: 0, vig: 0.25 };
  } };
}
export const SHOTS = QS.has('reel') ? [{ start: 0, end: RT.dur, build: s_reel, cuts: [] }] : QS.has('test') ? [{ start: 0, end: 7.5, build: s_test, cuts: [] }] : [{ start: 0, end: 2, build: s_portrait, cuts: [] }];
export const BUILDERS = { s_portrait };
