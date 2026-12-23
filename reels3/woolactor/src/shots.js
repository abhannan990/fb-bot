// "Rich or Broke" reel 1 (21 Dec 2026): Ronald Read, the Vermont gas-station attendant and janitor who left $8 million.
// Facts: see witness/read/make.py. FB audience 45+: one steady shot per idea, big captions, a map for "where", a chart for the numbers.
// Look: real photo rooms (Poly Haven CC0 HDRIs projected onto the floor), scanned props (CC0), a real MakeHuman man on library mocap.
import * as THREE from 'three';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';
import { loadCast, makeReal } from './realperson.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadWorld, realSky, prop, HDR, TEX } from './world.js';
import { STATES } from './statesdata.js';
await loadWorld({ hdris: ['old_room_2k', 'cabin_2k'], texs: ['wood_table_worn'], models: ['plastic_broom', 'dining_table', 'Rockingchair_01', 'painted_wooden_chair_01'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`;
await loadCast(['real_dad'], { mow: K('fb_mowpush'), read: K('hc_read'), count: K('cv_count'), walk_in: K('walk_in'), look: K('coin_look') });
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const W_ = (k, d) => (WORD[k] !== undefined ? WORD[k] : d);
export const LABELS = [];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
let TT = 0;
const ck = x => Math.max(0, Math.min(1, x)), eo = x => 1 - Math.pow(1 - ck(x), 3);
const HOOK = (W, H, t, a, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 80px/1.04 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.2 - 0.2 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const BIG = (H, txt, t, col = '#ffd84a', top = 0.26) => t < 0 ? '' : `<div style="position:absolute;left:0;right:0;top:${H * top}px;text-align:center;font:900 80px/1.05 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;opacity:${eo(t / 0.15)};transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;
const TAG = (c, W, H, at, text, dx = 160, dy = -160, col = '#ffd400', t0 = 0) => { c.updateMatrixWorld(true); const p = at.clone().project(c); if (p.z > 1) return ''; const ax = (p.x + 1) / 2 * W, ay = (1 - p.y) / 2 * H;
  if (ax < -50 || ax > W + 50 || ay < -50 || ay > H + 50) return ''; const age = TT - t0; if (age < 0) return '';
  const bw = String(text).replace(/<[^>]*>/g, '').length * 30 + 70; let tx = ax + dx, ty = Math.min(Math.max(ay + dy, 90), H * 0.6); const left = Math.min(Math.max(dx >= 0 ? tx - 14 : tx - bw + 14, 24), W * 0.85 - bw); tx = Math.min(Math.max(tx, left + 20), left + bw - 20);
  const kd = eo(age / 0.18), kl = eo((age - 0.08) / 0.28), kb = eo((age - 0.25) / 0.3), lx = ax + (tx - ax) * kl, ly = ay + (ty - ay) * kl;
  return `<svg style="position:absolute;left:0;top:0;overflow:visible" width="${W}" height="${H}"><circle cx="${ax}" cy="${ay}" r="${26 * kd}" fill="none" stroke="${col}" stroke-width="3" opacity="${0.6 * kd}"/>`
    + `<line x1="${ax}" y1="${ay}" x2="${lx}" y2="${ly}" stroke="${col}" stroke-width="5" stroke-linecap="round"/><circle cx="${ax}" cy="${ay}" r="${11 * kd}" fill="${col}"/></svg>`
    + `<div style="position:absolute;left:${left}px;top:${ty - 36}px;opacity:${kb};transform:translateY(${(1 - kb) * 24}px);background:rgba(14,14,12,.88);border-left:12px solid ${col};border-radius:12px;box-shadow:0 10px 26px rgba(0,0,0,.55);`
    + `color:#fff;font:900 46px/1 Lab;letter-spacing:1px;padding:14px 22px 14px 18px;white-space:nowrap">${text}</div>`; };
const money = v => '$' + Math.round(v).toLocaleString('en-US');
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;

// ---------- a real room: the HDRI photo projected onto the floor, its light on our props ----------
function room(makeStage, name, { h = 1.6, r = 14, rot = 0, env = 1.0, key = 2.0 } = {}) {
  const sc = makeStage({ shadowSize: 4, sunDir: [-3, 6, 4], sun: key }); const k = sc.userData.key;
  const sunW = realSky(sc, name, { env, key: k }); sc.backgroundRotation = new THREE.Euler(0, rot, 0); sc.environmentRotation = new THREE.Euler(0, rot, 0);
  k.position.copy(V(Math.cos(rot) * 3 + 1, 6, 4)); k.color.set(0xfff0dc);
  const sky = new GroundedSkybox(HDR[name], h, r, 96); sky.position.y = h - 0.01; sky.rotation.y = -rot; sc.add(sky); sc.background = null;
  sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.material.color.set(0x000000); o.material.opacity = 0.42; o.position.y = 0.004; });
  sc.children.filter(o => o.isHemisphereLight).forEach(o => { o.intensity = 0.55; o.color.set(0xfff2e0); o.groundColor.set(0x5a4a3a); });
  const fill = new THREE.SpotLight(0xffe8cc, 28, 14, 0.7, 0.8, 1.2); fill.position.set(2.5, 3.2, 3.0); fill.target.position.set(0, 1.0, 0); sc.add(fill, fill.target); sc.userData.fill = fill;
  return sc;
}
// ---------- Ronald: the real old man, grey hair, simple work clothes (grey) or his old navy coat ----------
function ronald(sc) {   // young Frank Woolworth, 21: real_dad model, dark hair, white shirt, dark waistcoat-grey trousers
  const p = makeReal({ who: 'real_dad', height: 1.78, idle: [0.4, 0.2], iris: 0x4a5a6a }); sc.add(p.root);
  p.root.traverse(o => { if (!o.isMesh || !o.material) return; const n = (o.name + ' ' + (o.material.name || '')).toLowerCase();
    if (o.userData.hair || /hair|brow|beard|mustache/.test(n)) return;
    if (o.material.map && /suit|shirt|jacket|pants|trous|sweater|hood|jean|top|cloth/.test(n)) { const img = o.material.map.image, cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
      const x = cv.getContext('2d'); x.filter = 'grayscale(1) brightness(1.9) contrast(0.9)'; x.drawImage(img, 0, 0); x.filter = 'none'; x.globalCompositeOperation = 'multiply';
      x.fillStyle = /pant|trous|jean/.test(n) ? '#3a3630' : '#e8e2d4'; x.fillRect(0, 0, cv.width, cv.height);
      const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.flipY = o.material.map.flipY; o.material = o.material.clone(); o.material.map = tx; o.material.color = new THREE.Color(0xffffff); o.material.roughness = 0.95; } });
  return p;
}
function face(p, t, f, seed = 1) { const R = s => Math.sin(t * (1.3 + s) + seed * 7.1) * Math.sin(t * (0.7 + s * 0.4) + seed); p.setFace({ ...f, look: [(f.look || [0, 0])[0] + R(0.9) * 0.05, (f.look || [0, 0])[1] + R(0.4) * 0.03], brow: (f.brow || 0) + R(1.1) * 0.08 }); }
const handPos = (p, s = 'r') => { p.root.updateMatrixWorld(true); return (s === 'l' ? p.j.lWr : p.j.rWr).getWorldPosition(V()); };
// the broom: scanned model, handle laid from the floor (ahead of him) up through his hands
function broom(sc) { const m = prop('plastic_broom', 1.35); const b = new THREE.Box3().setFromObject(m), s = b.getSize(V()); const g = new THREE.Group(); const inner = new THREE.Group(); inner.add(m);
  const ax = s.y >= s.x && s.y >= s.z ? 'y' : s.x >= s.z ? 'x' : 'z'; if (ax === 'x') inner.rotation.z = Math.PI / 2; if (ax === 'z') inner.rotation.x = -Math.PI / 2;
  g.add(inner); g.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(inner); inner.position.y -= b2.min.y; inner.position.x -= (b2.min.x + b2.max.x) / 2; inner.position.z -= (b2.min.z + b2.max.z) / 2;
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; if (o.material && o.material.name === 'plastic_broom') { o.material = o.material.clone(); o.material.color = new THREE.Color(0x9a6a40); o.material.metalness = 0; o.material.roughness = 0.75; o.material.metalnessMap = null; o.material.roughnessMap = null; } } }); sc.add(g); const L = Math.max(s.x, s.y, s.z);
  return { g, L, set(foot, hands) { const d = hands.clone().sub(foot); const len = d.length(); g.position.copy(foot); g.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); g.scale.setScalar(Math.max(0.6, (len + 0.28) / L)); } }; }
// share certificates: paper sheets with a printed border, stacked
let CERT = null; function certTex() { if (CERT) return CERT; const cv = document.createElement('canvas'); cv.width = 512; cv.height = 360; const g = cv.getContext('2d');
  g.fillStyle = '#efe6cc'; g.fillRect(0, 0, 512, 360); g.strokeStyle = '#2f5a3a'; g.lineWidth = 14; g.strokeRect(18, 18, 476, 324); g.lineWidth = 3; g.strokeRect(40, 40, 432, 280);
  g.fillStyle = '#2f5a3a'; g.font = '900 40px Lab, serif'; g.textAlign = 'center'; g.fillText('SHARES', 256, 120); g.font = '700 24px Lab, serif'; g.fillText('STOCK CERTIFICATE', 256, 165);
  g.beginPath(); g.arc(256, 245, 46, 0, Math.PI * 2); g.lineWidth = 6; g.stroke(); g.font = '900 30px Lab'; g.fillText('100', 256, 256);
  CERT = new THREE.CanvasTexture(cv); CERT.colorSpace = THREE.SRGBColorSpace; return CERT; }
function certs(sc, at, n = 40) { const g = new THREE.Group(); g.position.copy(at); sc.add(g); const geo = new THREE.BoxGeometry(0.3, 0.0035, 0.21); const mats = [new THREE.MeshStandardMaterial({ color: 0xe8dfc6, roughness: 0.9 })];
  const top = new THREE.MeshStandardMaterial({ map: certTex(), roughness: 0.85 }); const list = [];
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geo, [mats[0], mats[0], top, mats[0], mats[0], mats[0]]); m.castShadow = m.receiveShadow = true; m.userData.noClip = true; m.position.set(Math.sin(i * 2.1) * 0.012, i * 0.0038 + 0.002, Math.cos(i * 1.7) * 0.012); m.rotation.y = Math.sin(i * 3.3) * 0.08; g.add(m); list.push(m); }
  return { g, set(k) { list.forEach((m, i) => { m.visible = i < k * n; }); } }; }
// safety pins on the coat front (follow the chest)
function pins(p) { p.root.updateMatrixWorld(true); const ch = p.j.chest; const q = ch.getWorldQuaternion(new THREE.Quaternion()); const f = V(0, 0, 1).applyQuaternion(q); f.y = 0; f.normalize();
  const steel = new THREE.MeshStandardMaterial({ color: 0xbfc3c8, metalness: 0.9, roughness: 0.38, envMapIntensity: 0.6 }); const c0 = ch.getWorldPosition(V()); const gs = [];
  for (const [dy, dx] of [[0.06, 0.02], [-0.06, 0.03], [-0.17, 0.025]]) { const g = new THREE.Group();
    const L = 0.058, hw = 0.005, pts = [V(L / 2, 0, 0), V(-L / 2 + hw, 0, 0)];
    for (let i = 0; i <= 14; i++) { const an = -Math.PI / 2 - i / 14 * Math.PI * 2.0; pts.push(V(-L / 2 + hw * Math.cos(an) * 0.9, hw + hw * Math.sin(an), 0.0015 * Math.sin(i / 14 * Math.PI))); }
    pts.push(V(-L / 2 + hw, 2 * hw, 0), V(L / 2 - 0.004, 2 * hw, 0));
    const wire = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.1), 80, 0.0012, 6, false), steel); g.add(wire);
    const hd = new THREE.Mesh(new THREE.BoxGeometry(0.009, 2 * hw + 0.004, 0.003), steel); hd.position.set(L / 2 - 0.002, hw, 0); g.add(hd);
    const side = V(f.z, 0, -f.x).multiplyScalar(dx); const o0 = c0.clone().add(V(0, dy, 0)).add(side); const rc = new THREE.Raycaster(o0.clone().add(f.clone().multiplyScalar(0.6)), f.clone().negate(), 0, 0.6);
    const ms = []; p.root.traverse(o => { if ((o.isMesh || o.isSkinnedMesh) && o.visible && !o.userData.hair) ms.push(o); }); const hit = rc.intersectObjects(ms, false)[0];
    g.position.copy(hit ? hit.point.clone().add(f.clone().multiplyScalar(0.014)) : o0.add(f.clone().multiplyScalar(0.135))); g.lookAt(g.position.clone().add(f)); g.traverse(o => { if (o.isMesh) { o.userData.noClip = true; o.castShadow = true; } });
    p.root.add(g); p.root.updateMatrixWorld(true); ch.attach(g); gs.push(g); }
  return gs; }

// 0 the five-cent table: young Frank behind a table of cheap goods in an old shop, sign "ANY ARTICLE 5 CENTS", counting
function signTex() { const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 300; const g = cv.getContext('2d'); g.fillStyle = '#f1e6c8'; g.fillRect(0, 0, 1024, 300);
  g.strokeStyle = '#7a1e14'; g.lineWidth = 12; g.strokeRect(14, 14, 996, 272); g.fillStyle = '#7a1e14'; g.textAlign = 'center'; g.font = '900 120px Lab, serif'; g.fillText('ANY ARTICLE', 512, 140); g.font = '900 110px Lab, serif'; g.fillText('5 CENTS', 512, 262);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
function goods(sc, top) {   // tin cups, spools, small boxes, combs: simple shapes in old colours
  const cols = [0xa8a49a, 0x8a6a4a, 0xc8b896, 0x2a3a5a, 0x8a2a20, 0xa8a49a, 0x6a5a3a]; const g = new THREE.Group(); sc.add(g); let k = 0;
  for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) { k++; const c = cols[(i * 3 + j) % cols.length]; const m = new THREE.MeshStandardMaterial({ color: c, roughness: 0.55 + 0.3 * ((k * 7) % 3) / 3, metalness: (c === 0xa8a49a) ? 0.85 : 0 });
    const kind = k % 3; const geo = kind === 0 ? new THREE.CylinderGeometry(0.035, 0.03, 0.07, 18) : kind === 1 ? new THREE.BoxGeometry(0.08, 0.04, 0.06) : new THREE.CylinderGeometry(0.025, 0.025, 0.05, 12);
    const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; o.userData.noClip = true; o.position.set(-0.5 + i * 0.125 + ((j * 5) % 3) * 0.01, top + (kind === 1 ? 0.02 : kind === 0 ? 0.035 : 0.025), 0.15 - j * 0.17); o.rotation.y = (k * 1.7) % 3; g.add(o); }
  return g; }
function r_hook({ makeStage, W, H }) {
  const sc = room(makeStage, 'old_room_2k', { h: 1.7, r: 10, rot: 0.4, env: 1.1, key: 1.6 }); const c = cam(40); const d = D(0);
  const p = ronald(sc); p.root.visible = false;
  const tb = prop('dining_table', 1.6); tb.position.set(0, 0, 0.75); tb.rotation.y = Math.PI / 2; sc.add(tb); tb.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.userData.noClip = true; } });
  const bb = new THREE.Box3().setFromObject(tb); const top = bb.max.y; goods(sc, top).position.z = 0.75;
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.27), new THREE.MeshStandardMaterial({ map: signTex(), roughness: 0.8 })); sg.position.set(0, top + 0.2, 0.75 + (bb.max.z - bb.min.z) / 2 + 0.01); sg.rotation.x = -0.25; sg.userData.noClip = true; sc.add(sg);
  const stand = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.012, 0.05), new THREE.MeshStandardMaterial({ color: 0x4a3020, roughness: 0.8 })); stand.position.copy(sg.position).add(V(0, -0.14, -0.02)); sc.add(stand);
  const nick = new THREE.MeshStandardMaterial({ color: 0xc8c4b8, metalness: 0.95, roughness: 0.3 }); const coins = [];
  for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.021, 0.021, 0.004, 32), nick); m.castShadow = true; m.userData.noClip = true; sc.add(m); coins.push(m); }
  return { scene: sc, camera: c, update(t) { coins.forEach((m, i) => { const t0 = 0.8 + i * 0.7, k = clamp((t - t0) / 0.35); const x = -0.25 + i * 0.12, z = 0.75 - 0.05; m.visible = t > t0; m.position.set(x, top + 0.002 + (1 - k * k) * 0.5 + Math.abs(Math.sin(clamp((t - t0 - 0.35) / 0.25) * Math.PI)) * 0.015 * (t > t0 + 0.35 && t < t0 + 0.6 ? 1 : 0), z); m.rotation.set(k < 1 ? t * 9 : 0, 0, k < 1 ? t * 5 : 0); });
    TT = t; p.tick(t); p.root.position.set(0, 0, -0.55); p.root.rotation.y = 0; p.useClip('look', 0.2 + t * 0.8, 0.8); face(p, t, { brow: 0.15, smile: 0.12, look: [0, -0.25] }, 2); p.root.updateMatrixWorld(true);
    const u = easeInOut(range(t, 0, d)); const hp = p.headPos(); place(c, [lerp(-0.7, 0.3, u), lerp(1.95, 1.75, u), lerp(3.3, 2.8, u)], [lerp(-0.1, 0.05, u), 0.95, 0.7]);
    return { exposure: 1.35, bloom: 0.25, ao: !globalThis.NOAO, film: 1, gfx: '' };
  } };
}
// 1 where: New England map, Vermont lights up, pin on Brattleboro
function r_map({ W, H, makeStage }) {
  const sc = new THREE.Scene(); const c = cam(46); const d = D(1);
  return { scene: sc, camera: c, update(t) { TT = t; const z = easeInOut(range(t, 0, d * 0.75));
    const cx = lerp(-72.6, -72.6, z), cy = lerp(43.6, 43.3, z), span = lerp(11, 5.2, z); const s = W / span; const P = (lo, la) => [(lo - cx) * s * Math.cos(cy * Math.PI / 180) + W / 2, (cy - la) * s + H * 0.47];
    let paths = ''; for (const st of STATES) { const vt = st.n === 'Vermont'; const dd = st.r.map(r => 'M' + r.map(([x, y]) => P(x, y).map(v => v.toFixed(1)).join(',')).join('L') + 'Z').join('');
      const can = ['Ontario', 'New Brunswick'].includes(st.n); paths += `<path d="${dd}" fill="${vt ? `rgba(255,212,0,${0.35 + 0.6 * eo((t - 0.4) / 0.5)})` : can ? '#c8c2b0' : '#e2dac4'}" stroke="${vt ? '#8a6a00' : '#7a7060'}" stroke-width="${vt ? 5 : 2.5}"/>`; }
    const lab = (lo, la, txt, sz, col = '#3a3222', a = 1) => { const [x, y] = P(lo, la); return `<text x="${x}" y="${y}" font-family="Lab" font-weight="900" font-size="${sz}" fill="${col}" text-anchor="middle" letter-spacing="3" opacity="${a}">${txt}</text>`; };
    const [bx, by] = P(-72.558, 42.85); const pk = eo((t - 1.0) / 0.4); const ring = ((t * 1.6) % 1);
    const pin = t > 1.0 ? `<circle cx="${bx}" cy="${by}" r="${12 + 50 * ring}" fill="none" stroke="#e02a2a" stroke-width="5" opacity="${1 - ring}"/><circle cx="${bx}" cy="${by}" r="${15 * pk}" fill="#e02a2a" stroke="#fff" stroke-width="5"/>`
      + `<g opacity="${pk}" transform="translate(${bx},${by + 92})"><rect x="-230" y="-46" width="460" height="68" rx="12" fill="#111" stroke="#ffd400" stroke-width="4"/><text x="0" y="0" font-family="Lab" font-weight="900" font-size="40" fill="#ffd400" text-anchor="middle">BRATTLEBORO</text></g>` : '';
    const svg = `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="#9fc0d6"/>${paths}${lab(-74.4, 44.55, 'VERMONT', 60, '#4a3a00')}${lab(-74.6, 43.0, 'NEW YORK', 40, '#6a6050', 0.9)}${pin}</svg>`;
    return { exposure: 1, bloom: 0, film: 0, gfx: svg };
  } };
}
// 2 how he lived: in his old navy coat by the window; push in to the safety pins holding it shut
function r_coat({ makeStage, W, H }) {
  const sc = room(makeStage, 'lythwood_room_2k', { h: 1.6, r: 9, rot: 2.6, env: 1.0, key: 1.8 }); const c = cam(44); const d = D(2);
  const p = ronald(sc, { coat: true }); p.root.position.set(0, 0, 0); p.root.rotation.y = 0.35; p.tick(0); p.useClip('look', 0.2, 0.5); p.root.updateMatrixWorld(true); const pg = pins(p); pg[1].visible = false;
  const C = [W_('safety@l3', B(2) + 2.2) - B(2) - 0.25];
  return { scene: sc, camera: c, update(t) { TT = t; p.tick(t); p.useClip('look', 0.2 + t * 0.5, 0.5); face(p, t, { brow: 0.15, smile: 0.12, look: [0.1, 0.05] }, 3); p.root.updateMatrixWorld(true);
    const hp = p.headPos(); const sg = SEG(t, C); const fw = V(Math.sin(p.root.rotation.y), 0, Math.cos(p.root.rotation.y));
    if (sg === 0) { const u = easeOut(range(t, 0, C[0])); const e = hp.clone().add(fw.clone().multiplyScalar(lerp(2.6, 2.2, u))).add(V(0.5, -0.2, 0)); place(c, [e.x, e.y, e.z], [hp.x, hp.y - 0.12, hp.z]); }
    else { const pp = pg[0].getWorldPosition(V()); const u = easeOut(range(t, C[0], d)); const e = pp.clone().add(fw.clone().multiplyScalar(lerp(0.42, 0.3, u))).add(V(0.12, 0.02, 0)); place(c, [e.x, e.y, e.z], [pp.x, pp.y - 0.02, pp.z]); }
    return { exposure: 1.45, bloom: 0.3, ao: !globalThis.NOAO, film: 1, dof: sg ? { focus: 0.7, aperture: 0.01, maxblur: 0.01 } : undefined,
      gfx: sg ? TAG(c, W, H, pg[0].getWorldPosition(V()), 'SAFETY PINS', -60, -300, '#ffd400', C[0] + 0.1) : BIG(H, 'SPENT ALMOST<br>NOTHING', t - 0.3, '#ffd84a', 0.2) };
  } };
}
// 3 what he did: every month another share certificate on the table, he reads the stock pages; "NEVER SOLD"
function r_shares({ makeStage, W, H }) {
  const sc = room(makeStage, 'lythwood_room_2k', { h: 1.6, r: 9, rot: 0.9, env: 1.0, key: 1.8 }); const c = cam(44); const d = D(3);
  const tb = prop('dining_table', 2.0); tb.position.set(0, 0, 0); sc.add(tb); const tbb = new THREE.Box3().setFromObject(tb); const ty = tbb.max.y;
  const ch = prop('painted_wooden_chair_01', 0.95); ch.position.set(0.95, 0, 0.1); ch.rotation.y = -Math.PI / 2; sc.add(ch);
  const st = certs(sc, V(-0.25, ty, 0.05), 46); const p = ronald(sc); p.root.position.set(0.15, 0, 0.75); p.root.rotation.y = Math.PI;
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.3), new THREE.MeshStandardMaterial({ map: newsTex(), roughness: 0.9, side: THREE.DoubleSide })); paper.userData.noClip = true; paper.visible = false; sc.add(paper);
  const tN = W_('never@l4', B(3) + 3.3) - B(3);
  return { scene: sc, camera: c, update(t) { TT = t; p.tick(t); p.useClip('read', 0.3 + t * 0.6, 0.6); face(p, t, { brow: 0.25, look: [0, -0.25] }, 4); p.root.updateMatrixWorld(true);
    const hl = handPos(p, 'l'), hr = handPos(p, 'r'); paper.position.copy(hl.clone().lerp(hr, 0.5)).add(V(0, 0.07, -0.05)); paper.lookAt(p.headPos());
    st.set(0.12 + 0.88 * easeInOut(range(t, 0.2, d - 0.3)));
    const u = easeInOut(range(t, 0, d)); place(c, [lerp(-1.7, -1.35, u), lerp(1.55, 1.45, u), lerp(-1.25, -0.95, u)], [-0.05, 0.95, 0.25]);
    return { exposure: 1.45, bloom: 0.3, ao: !globalThis.NOAO, film: 1, gfx: TAG(c, W, H, V(-0.25, ty + 0.12, 0.05), 'SHARES', -40, -260, '#7dff6a', 0.5) + BIG(H, 'NEVER SOLD', t - tN, '#7dff6a', 0.16) };
  } };
}
function newsTex() { const cv = document.createElement('canvas'); cv.width = 512; cv.height = 360; const g = cv.getContext('2d'); g.fillStyle = '#e8e4d8'; g.fillRect(0, 0, 512, 360);
  g.fillStyle = '#222'; g.font = '900 44px Lab, serif'; g.fillText('STOCKS', 24, 56); g.fillRect(24, 70, 464, 4);
  for (let r = 0; r < 26; r++) for (let col = 0; col < 3; col++) { g.fillStyle = r % 5 ? '#555' : '#222'; g.fillRect(24 + col * 158, 88 + r * 10.4, 60 + ((r * 7 + col * 13) % 70), 4); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; }
// 4 how it grew: a year counter and a line that climbs to $8 million (behind it, the room softly out of focus)
function r_grow({ makeStage, W, H }) {
  const sc = room(makeStage, 'lythwood_room_2k', { h: 1.6, r: 9, rot: 0.9, env: 1.0, key: 1.8 }); const c = cam(44); const d = D(4);
  const tb = prop('dining_table', 2.0); sc.add(tb); const ty = new THREE.Box3().setFromObject(tb).max.y; const st = certs(sc, V(-0.25, ty, 0.05), 46); st.set(1);
  const p = ronald(sc); p.root.position.set(0.15, 0, 0.75); p.root.rotation.y = Math.PI;
  return { scene: sc, camera: c, update(t) { TT = t; p.tick(t); p.useClip('count', 0.2 + t * 0.7, 0.7); face(p, t, { brow: 0.2, look: [0, -0.3] }, 5); place(c, [-0.95 + t * 0.03, ty + 0.55, -0.75 + t * 0.02], [-0.2, ty + 0.02, 0.1]);
    const k = easeInOut(range(t, 0.15, d - 0.25)); const yr = Math.round(lerp(1960, 2014, k)); const f = x => (Math.exp(3.4 * x) - 1) / (Math.exp(3.4) - 1);
    const X0 = 110, X1 = W - 90, Y0 = H * 0.5, Y1 = H * 0.17; let pts = ''; const N = 60; for (let i = 0; i <= N * k; i++) { const x = i / N; pts += `${X0 + (X1 - X0) * x},${Y0 - (Y0 - Y1) * f(x)} `; }
    const tip = [X0 + (X1 - X0) * k, Y0 - (Y0 - Y1) * f(k)];
    const panel = `<div style="position:absolute;left:40px;right:40px;top:${H * 0.07}px;height:${H * 0.5}px;background:rgba(10,12,10,.82);border-radius:22px;border-top:10px solid #7dff6a"></div>`
      + `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}"><line x1="${X0}" y1="${Y0}" x2="${X1}" y2="${Y0}" stroke="#666" stroke-width="3"/><polyline points="${pts}" fill="none" stroke="#7dff6a" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>`
      + `<circle cx="${tip[0]}" cy="${tip[1]}" r="16" fill="#fff" stroke="#7dff6a" stroke-width="6"/><text x="${X0}" y="${Y0 + 60}" font-family="Lab" font-weight="900" font-size="44" fill="#ddd">1960s</text><text x="${X1}" y="${Y0 + 60}" font-family="Lab" font-weight="900" font-size="44" fill="#ddd" text-anchor="end">2014</text></svg>`
      + `<div style="position:absolute;left:0;right:0;top:${H * 0.095}px;text-align:center;font:900 92px/1 Lab;color:#7dff6a;-webkit-text-stroke:5px #000;paint-order:stroke fill">${money(8000000 * f(k))}</div>`
      + `<div style="position:absolute;left:0;right:0;top:${H * 0.095 + 104}px;text-align:center;font:900 52px/1 Lab;color:#fff">YEAR ${yr}</div>`;
    return { exposure: 1.4, bloom: 0.2, ao: !globalThis.NOAO, film: 1, dof: { focus: 0.4, aperture: 0.02, maxblur: 0.012 }, gfx: panel };
  } };
}
// 5 the gift: where the money went, two bars that count up (hospital, library) over his empty chair by the window
function r_gift({ makeStage, W, H }) {
  const sc = room(makeStage, 'lythwood_room_2k', { h: 1.6, r: 9, rot: 2.6, env: 1.0, key: 1.8 }); const c = cam(44); const d = D(5);
  const rc = prop('Rockingchair_01', 1.05); rc.position.set(0, 0, 0); rc.rotation.y = 0.4; sc.add(rc);
  const t1 = W_('four@l6', B(5) + 2.0) - B(5), t2 = W_('one@l6', B(5) + 3.6) - B(5);
  return { scene: sc, camera: c, update(t) { TT = t; rc.rotation.x = Math.sin(t * 1.6) * 0.04; const u = easeInOut(range(t, 0, d)); place(c, [lerp(1.9, 1.6, u), 1.25, lerp(2.4, 2.0, u)], [0, 0.75, 0]);
    const row = (lab, v, max, col, t0) => { if (t < t0) return ''; const k = eo((t - t0) / 0.7);
      return `<div style="margin:10px 0 26px;opacity:${eo((t - t0) / 0.2)}"><div style="font:900 50px/1 Lab;color:${col};letter-spacing:2px">${lab}</div><div style="display:flex;align-items:center;margin-top:16px"><div style="height:64px;width:${v / max * 640 * k}px;border-radius:10px;background:${col}"></div><span style="margin-left:18px;font:900 60px/1 Lab;color:#fff">${money(v * k).replace(/,\d{3}$/, ',000')}</span></div></div>`; };
    const panel = `<div style="position:absolute;left:40px;right:40px;top:${H * 0.08}px;background:rgba(10,12,10,.85);border-radius:22px;border-top:10px solid #ffd400;padding:34px 36px 10px">`
      + `<div style="font:900 46px/1 Lab;color:#ffd400;margin-bottom:24px;opacity:${eo(t / 0.3)}">HE LEFT HIS TOWN</div>` + row('THE HOSPITAL', 4800000, 4800000, '#7dff6a', t1) + row('THE LIBRARY', 1200000, 4800000, '#6ac8ff', t2) + `</div>`;
    return { exposure: 1.45, bloom: 0.35, ao: !globalThis.NOAO, film: 1, gfx: panel };
  } };
}
// 6 the man nobody noticed: his broom leans by the door, the empty chair rocks, light through the window
function r_end({ makeStage, W, H }) {
  const sc = room(makeStage, 'lythwood_room_2k', { h: 1.6, r: 9, rot: 3.3, env: 1.05, key: 1.9 }); const c = cam(44); const d = D(6);
  const rc = prop('Rockingchair_01', 1.05); rc.position.set(0.2, 0, 0); rc.rotation.y = -0.5; sc.add(rc); const br = broom(sc); br.set(V(-0.75, 0, -0.35), V(-0.95, 1.4, -0.55));
  return { scene: sc, camera: c, update(t) { TT = t; rc.rotation.x = Math.sin(t * 1.4) * 0.05; const u = easeOut(range(t, 0, d)); place(c, [lerp(1.6, 1.3, u), lerp(1.15, 1.05, u), lerp(2.6, 2.1, u)], [-0.1, 0.8, -0.1]);
    return { exposure: 1.0, bloom: 0.2, ao: !globalThis.NOAO, film: 1, gfx: BIG(H, 'THE MAN<br>NOBODY NOTICED', t - 0.35, '#ffd84a', 0.16) };
  } };
}
const BUILD = [r_hook];
const CUTS = [[], [], [], [], [], [], []];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: CUTS[i] }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
