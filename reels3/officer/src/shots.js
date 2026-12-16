// Style sheet portrait (16 Dec 2026): ONE army officer (real MakeHuman actor, olive field jacket, M1 helmet with
// captain's bars) rendered as data passes; tools/stylize.py turns them into 20+ animation looks.
// ?pass= beauty | albedo | normal | depth | mask | toon | clay | thermal | xray
import * as THREE from 'three';
import { RELAX } from './person.js';
import { loadCast, makeReal } from './realperson.js';
import { m1Helmet } from './trenchkit.js';
import { V, cam, place } from './anim.js';

await loadCast(['real_dad'], {});
export const DURATION = 2;
export const CAPTIONS = [];
export const LABELS = [];
export const FADES = [];
const QS = new URLSearchParams(location.search), PASS = QS.get('pass') || 'beauty';

function officer() {
  const p = makeReal({ who: 'real_dad', height: 1.8, idle: [0.5, 0.0], iris: 0x4a5a6a });
  p.meshes.forEach(m => { if (m.material && m.material.map && /suit|shirt|jacket|pants|trous/i.test(m.name + m.material.name)) { const img = m.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
    const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(2.4) contrast(0.8)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply'; x.fillStyle = '#8f8a5c'; x.fillRect(0, 0, cv.width, cv.height);
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = m.material.map.flipY; tx.wrapS = m.material.map.wrapS; tx.wrapT = m.material.map.wrapT; m.material = m.material.clone(); m.material.map = tx; m.material.color = new THREE.Color(0xffffff); m.material.roughness = 0.9; } });
  const h = m1Helmet(p); h.strap(true);
  // captain's bars (two silver bars) painted on the helmet front, just above the brim
  const bars = new THREE.Group(); const bm = new THREE.MeshStandardMaterial({ color: 0xe8e8e0, metalness: 0.85, roughness: 0.25 });
  for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.0045, 0.03, 0.004), bm); b.position.x = sx * 0.006; bars.add(b); }
  bars.userData.noClip = true; h.helmet.add(bars); bars.position.set(0, 0.035, 0.17 + 0.0); bars.rotation.x = -0.35;
  return { p, h, bars };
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
export const SHOTS = [{ start: 0, end: 2, build: s_portrait, cuts: [] }];
export const BUILDERS = { s_portrait };
