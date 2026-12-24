// Soldier-life kind no. 3: why soldiers never march on a bridge (Broughton, 1831). Look: one flat colour per place, real soldiers.
// Military Short (24 Dec 2026). Sources: witness/breakstep/SOURCES.txt. Soldier model: Sketchfab, CC BY.
import * as THREE from 'three';
import { splitTurret, preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { idle: Q('q_Idle_Loop'), march: Q('q_Walk_Formal_Loop'), walk: Q('q_Walk_Loop'), wag: K('kn_wag'), fall: Q('q_Jump_Loop'), shiver: K('cv_shiver'), shock: K('ch_shock'), swim: Q('q_Swim_Idle_Loop') });
const HAS = n => fetch(K(n), { method: 'HEAD' }).then(r => r.ok).catch(() => false);
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
const B = i => BEATS[i][0], D = i => BEATS[i][1] - BEATS[i][0];
const WD = (w, i, f = 0.3) => (WORD && WORD[w] != null ? WORD[w] - B(i) : D(i) * f);   // word time inside beat i
export const LABELS = [];
const backOut = (v, s = 1.5) => { v = clamp(v); const c3 = s + 1; return 1 + c3 * (v - 1) ** 3 + s * (v - 1) ** 2; };
const addShake = (c, t, amp, seed = 0) => { const s = shake(t, amp, seed); c.position.x += s[0]; c.position.y += s[1]; c.position.z += s[2]; };
const HOOK = (W, H, t, a = 'ALWAYS<br>FIRST?', col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 ${W > H ? 64 : 68}px/1.02 Lab;color:${col};-webkit-text-stroke:6px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.6);transform:scale(${1.22 - 0.22 * backOut(range(t, 0, 0.35))})">${a}</div>`;
const DAY = (o = {}) => ({ exposure: 1.25, bloom: 0.4, ...o });
const BIG = (H, txt, t, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.28}px;text-align:center;font:900 70px/1 Lab;color:${col};-webkit-text-stroke:7px #000;paint-order:stroke fill;transform:scale(${1.25 - 0.25 * backOut(range(t, 0, 0.3))})">${txt}</div>`;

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
const surf = (T, from, dir) => { const ms = []; T.traverse(o => { if (o.isMesh && !o.userData.noClip && o.visible) ms.push(o); }); const rc = new THREE.Raycaster(T.localToWorld(from.clone()), dir.clone().transformDirection(T.matrixWorld)); const h = rc.intersectObjects(ms, false)[0]; return h ? T.worldToLocal(h.point.clone()) : null; };
const SEG = (t, cuts) => cuts.filter(x => t >= x).length;   // which edit segment we are in

const RN = seed => { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
const tbox = T => { const b = new THREE.Box3(); T.updateMatrixWorld(true); const inv = T.matrixWorld.clone().invert(); T.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.visible) { o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(inv)); } }); return b; };
const mid = b => (b.min.x + b.max.x) / 2;


const LOOK = (o = {}) => ({ exposure: 1.27, bloom: 0.35, ao: !globalThis.NOAO, film: 1, night: 0.1, ...o });
const OD = [92, 96, 62], FG = [86, 88, 80];
const at = (w, p, x, z, face, y) => { p.root.position.set(x, y ?? w.hAt(x, z), z); p.root.rotation.y = 0; p.face = face; };   // pose() turns the body itself
const gi = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: OD, height: 1.76 + (o.h || 0), helmet: 'm1', ...o });
const smk = (w, p, o = {}) => smoke(w.scene, p.toArray(), { n: 8, r: 0.5, h: 1.6, size: 1.6, color: 0x8a8680, op: 0.28, ...o });
const drift = (sm, t, sp = 0.3, h = 2, op = 0.3) => sm.children.forEach(s => { const f = (t * sp + s.userData.k) % 1; s.position.y = s.userData.base.y + f * h; s.material.opacity = op * (1 - f); });
const COUNT = (H, n, label, col = '#ffd84a') => `<div style="position:absolute;left:0;right:0;top:${H * 0.08}px;text-align:center;font:900 150px/1 Lab;color:${col};-webkit-text-stroke:8px #000;paint-order:stroke fill">${n}</div><div style="position:absolute;left:0;right:0;top:${H * 0.08 + 150}px;text-align:center;font:900 60px/1 Lab;color:#fff;-webkit-text-stroke:6px #000;paint-order:stroke fill">${label}</div>`;
const steelM = () => new THREE.MeshStandardMaterial({ color: 0x9a8a78, roughness: 0.85, metalness: 0.1, map: noiseTex('#6a6660', '#5a3a26', { rep: 1, blobs: 600, seed: 5 }) });
// ================= sets =================
const base = (makeStage, { az = 2.4, fog = 0.012, fogC = 0xb4bec4, sun = 1.6, bg = 0.85 } = {}) => { const sc = makeStage({ shadowSize: 12, sunDir: [-6, 7, 4], sun }); sc.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => { o.visible = false; });
  const key = sc.userData.key; key.color.set(0xf6efe2); key.intensity = sun; realSky(sc, 'kloofendal_overcast_puresky_2k', { az, bg, env: 0.85, key }); sc.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0xd4dee6); h.groundColor.set(0x5a6a70); h.intensity = 0.6; });
  const c = key.shadow.camera; c.left = c.bottom = -12; c.right = c.top = 12; c.far = 60; c.updateProjectionMatrix(); key.shadow.mapSize.set(2048, 2048); sc.fog = new THREE.FogExp2(fogC, fog); return { scene: sc, key }; };

const SM = (c, a, o = {}) => { const m = new THREE.Mesh(new THREE.BoxGeometry(...a), new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, metalness: 0.25, ...o })); m.castShadow = m.receiveShadow = true; m.userData.noClip = true; return m; };
function sand(sc, hAt, { wet = -99 } = {}) { const g = new THREE.PlaneGeometry(2, 2, 300, 300); g.rotateX(-Math.PI / 2); const P = g.attributes.position, f = v => Math.sign(v) * Math.pow(Math.abs(v), 1.8) * 110, uv = g.attributes.uv, C = new Float32Array(P.count * 3); const dry = new THREE.Color(0x927c58), dk = new THREE.Color(0x4a4030), q = new THREE.Color();
  for (let i = 0; i < P.count; i++) { const x = f(P.getX(i)), z = f(P.getZ(i)); P.setXYZ(i, x, hAt(x, z), z); uv.setXY(i, x / 5, z / 5); q.copy(dk).lerp(dry, wet < -50 ? 1 : clamp((x - wet - 0.8 * Math.sin(z * 0.5) - 0.5 * Math.sin(z * 1.3)) / 5)); q.toArray(C, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.computeVertexNormals();
  const bump = noiseTex('#8a8a8a', '#606060', { seed: 31, blobs: 5200, rep: 1, streak: 0 }), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: noiseTex('#ffffff', '#b8aa92', { seed: 12, blobs: 5200, rep: 1 }), bumpMap: bump, bumpScale: 5, vertexColors: true, roughness: 0.93, metalness: 0 })); m.receiveShadow = true; m.userData.noClip = true; sc.add(m); return m; }


const US = [96, 98, 66];
// a studio of one single colour
function studio(makeStage, col, { floor = null, sun = 2.0, env = 0.55 } = {}) { const w = base(makeStage, { fog: 0, bg: 0, sun }), sc = w.scene, C = new THREE.Color(col); sc.background = C; sc.fog = null; sc.environmentIntensity = env; w.key.color.set(0xfff4e2); w.key.position.set(-5, 9, 7); w.key.target.position.set(0, 0.8, 0);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshBasicMaterial({ color: floor ?? col, fog: false })); wall.rotation.x = -Math.PI / 2; wall.position.y = -0.002; wall.userData.noClip = true; sc.add(wall); const sh = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.34 })); sh.rotation.x = -Math.PI / 2; sh.receiveShadow = true; sh.userData.noClip = true; sc.add(sh); return w; }
// headline: huge white capitals with a hard shadow, set flush left, words land one by one
// the widest line stays inside 600 px, so no word touches the picture edge
const MEAS = document.createElement('canvas').getContext('2d');
const FIT = (lines, s) => { MEAS.font = `900 ${s}px Lab`; return Math.min(s, s * 600 / Math.max(...lines.map(l => MEAS.measureText(l).width - 2 * l.length))); };
const BIGT = (W, H, t, lines, o = {}) => `<div style="position:absolute;left:${W * 0.07}px;top:${H * (o.y ?? 0.075)}px;font:900 ${FIT(lines, o.s ?? 96)}px/0.98 Lab;letter-spacing:-2px;color:${o.c ?? '#fff'};text-align:left">${lines.map((l, i) => { const k = backOut(range(t, i * 0.09, i * 0.09 + 0.26)); return `<div style="transform:translateX(${(1 - k) * -520}px);text-shadow:5px 5px 0 rgba(0,0,0,.42);white-space:nowrap${o.hi === i ? `;color:${o.hc ?? '#ffe04a'}` : ''}">${l}</div>`; }).join('')}</div>`;
const gi_ = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: US, height: 1.76 + (o.h || 0), helmet: 'm1', grip: 0.4, ...o });
const rifM = new THREE.MeshStandardMaterial({ color: 0x5a3820, roughness: 0.6 }), barM = new THREE.MeshStandardMaterial({ color: 0x3a3c40, roughness: 0.35, metalness: 0.7 });
function rifle(p) { const r = new THREE.Group(), a = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.62, 0.075), rifM), b = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.016, 0.95, 12), barM); a.position.y = -0.2; b.position.y = 0.5; r.add(a, b); r.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); r.position.set(-0.13, 1.28, -0.19); r.rotation.z = 0.32; p.root.add(r); p.root.updateMatrixWorld(true); (p.B.Spine1 || p.B.Spine || p.B.Neck).attach(r); }
const brit = (sc, o = {}) => { const p = makePro(sc, { who: 'pzgren', hue: [44, 72, 50], height: 1.74 + (o.h || 0), shako: true, grip: 0.4, ...o }); if (o.rifle !== false) rifle(p); return p; };
const put = (p, x, y, z) => p.root.position.set(x, y, z);
// ground speed of a walk clip, read off the foot that stands on the floor, so the feet never slide
const PACE = {}; function pace(p, clip) { if (PACE[clip]) return PACE[clip]; const v = []; let a = null; for (let t = 0.3; t < 2.7; t += 0.05) { p.pose(clip, t, { face: 0, inPlace: true, loop: true }); const q = ['LeftFoot', 'RightFoot'].map(n => p.B[n].getWorldPosition(V(0, 0, 0))); if (a) { const k = q[0].y + a[0].y < q[1].y + a[1].y ? 0 : 1; v.push((a[k].z - q[k].z) / 0.05); } a = q; } v.sort((x, y) => x - y); return PACE[clip] = v[Math.floor(v.length * 0.5)]; }

// a chain bridge. f(z) = how far the deck is off its place there
const L_ = 26, HW = 1.55, IRON = new THREE.MeshStandardMaterial({ color: 0x2b2f36, roughness: 0.55, metalness: 0.4 });
const rod = (sc, r = 0.03, m = IRON) => { const q = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 8), m); q.castShadow = true; q.userData.noClip = true; sc.add(q); return q; };
const span = (q, a, b) => { const d = b.clone().sub(a), l = d.length(); q.position.copy(a).addScaledVector(d, 0.5); q.scale.set(1, l, 1); q.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); };
function bridge(sc, { bank = 0x8a5a34, water = 0x2f7f92, wy = -3 } = {}) {
  const n = 44, dz = L_ / n, planks = [], wm = [0x9b7046, 0x8d6540, 0xa87c50].map(c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9 }));
  for (let i = 0; i < n; i++) { const q = new THREE.Mesh(new THREE.BoxGeometry(HW * 2 + 0.3, 0.14, dz * 0.93), wm[i * 7 % 3]); q.castShadow = q.receiveShadow = true; q.userData.noClip = true; sc.add(q); planks.push(q); }
  const m = 26, rows = [-1, 1].map(s => ({ s, ch: Array.from({ length: m }, () => rod(sc, 0.055)), ha: Array.from({ length: m + 1 }, () => rod(sc, 0.02)), ra: Array.from({ length: m }, () => rod(sc, 0.03)) }));
  for (const e of [-1, 1]) { for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.24, 8.4, 20), IRON); c.position.set(s * HW, 1.0, e * (L_ / 2 + 0.2)); c.castShadow = true; c.userData.noClip = true; sc.add(c); const k = new THREE.Mesh(new THREE.SphereGeometry(0.3, 20, 14), IRON); k.position.set(s * HW, 5.35, e * (L_ / 2 + 0.2)); k.userData.noClip = true; sc.add(k); const st = rod(sc, 0.055); span(st, V(s * HW, 5.1, e * (L_ / 2 + 0.2)), V(s * HW, 0, e * (L_ / 2 + 7))); }
    const b = new THREE.Mesh(new THREE.BoxGeometry(HW * 2 + 0.5, 0.22, 0.22), IRON); b.position.set(0, 4.6, e * (L_ / 2 + 0.2)); b.userData.noClip = true; sc.add(b);
    const g = new THREE.Mesh(new THREE.BoxGeometry(80, 6, 40), new THREE.MeshStandardMaterial({ color: bank, roughness: 1 })); g.position.set(0, -2.95, e * (L_ / 2 + 20)); g.receiveShadow = true; g.userData.noClip = true; sc.add(g); }
  const wa = new THREE.Mesh(new THREE.PlaneGeometry(90, L_ + 1), new THREE.MeshStandardMaterial({ color: water, roughness: 0.35, metalness: 0.1 })); wa.rotation.x = -Math.PI / 2; wa.position.y = wy; wa.receiveShadow = true; wa.userData.noClip = true; sc.add(wa);
  const wv = []; const rn = RN(9), wmat = new THREE.MeshBasicMaterial({ color: 0xd8f0f2, transparent: true, opacity: 0.55 }); for (let i = 0; i < 70; i++) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.5 + rn() * 1.6, 0.01, 0.05), wmat); q.position.set((rn() - 0.5) * 40, wy + 0.02, (rn() - 0.5) * L_); q.userData.x = q.position.x; q.userData.noClip = true; sc.add(q); wv.push(q); }
  const chY = z => 1.15 + 3.95 * (2 * z / L_) ** 2;
  return { set(f, t = 0, cut = 0) { planks.forEach((q, i) => { const z = -L_ / 2 + (i + 0.5) * dz, a = f(z - dz / 2), b = f(z + dz / 2); q.position.set(0, (a + b) / 2 - 0.07, z); q.rotation.x = -Math.atan2(b - a, dz); });
      wv.forEach((q, i) => { q.position.x = ((q.userData.x + t * (0.5 + (i % 5) * 0.12) + 20) % 40) - 20; });
      for (const r of rows) { const pt = i => { const z = -L_ / 2 + i * L_ / m; return V(r.s * HW, chY(z) * (1 - 0.8 * cut * clamp((z + L_ / 2) / L_)) + f(z), z); }, dk = i => { const z = -L_ / 2 + i * L_ / m; return V(r.s * HW, f(z), z); }; for (let i = 0; i <= m; i++) { const a = pt(i); span(r.ha[i], dk(i), a); if (i < m) { span(r.ch[i], a, pt(i + 1)); span(r.ra[i], dk(i).add(V(0, 0.95, 0)), dk(i + 1).add(V(0, 0.95, 0))); } } } } };
}
const STEP = [0.0, 0.31, 0.74, 0.16, 0.55, 0.9, 0.42, 0.66, 0.08, 0.83, 0.25, 0.6];   // every man on his own foot
// a column two abreast marching toward +z. brk 0..1 = how far they are out of step
const column = (sc, mk, n, gap = 1.35) => Array.from({ length: n }, (_, i) => { const p = mk(sc, { h: [0, 0.03, -0.02, 0.02][i % 4] }); return { p, x: i % 2 ? 0.62 : -0.62, z: -Math.floor(i / 2) * gap, i }; });
const march = (C, t, z0, f, brk = 0, clip = 'march') => { const v = pace(C[0].p, clip); C.forEach(({ p, x, z, i }) => { const zz = z0 + z + v * t; put(p, x, f(zz), zz); p.pose(clip, t + brk * STEP[i % 12] * 1.1, { face: 0, inPlace: true, loop: true }); }); return z0 + v * t; };
const FL = o => LOOK({ ao: true, film: 0, night: 0, exposure: 1.15, ...o });
const YEL = 0xf0b429, ORA = 0xe9965a, GREEN = 0x5f8f72, flat0 = () => 0;
const openAir = (makeStage, col, floor = false) => { const w = studio(makeStage, col, { sun: 2.2 }); if (!floor) w.scene.children.filter(o => o.isMesh && o.geometry.type === 'PlaneGeometry' && o.rotation.x < -1).forEach(o => { o.visible = false; }); const k = w.key.shadow.camera; k.left = k.bottom = -16; k.right = k.top = 16; k.updateProjectionMatrix(); return w; };
function s_step({ makeStage, W, H }) {   // everywhere: one step, one beat
  const w = openAir(makeStage, YEL, true), C = column(w.scene, gi_, 8), c = cam(34), d = D(0), t2 = 1.02;
  return { scene: w.scene, camera: c, update(t) { TT = t; const z = march(C, t + 0.4, -1.6, flat0); if (t < t2) place(c, [lerp(1.5, 1.2, t / t2), 0.42, z + 2.7], [-0.1, 0.55, z - 1]); else { const u = easeInOut(range(t, t2, d)); place(c, [lerp(1.0, 0.3, u), 1.9, z + lerp(5.4, 5.0, u)], [0, 1.12, z - 0.6]); }
    return FL({ gfx: BIGT(W, H, t + 0.15, ['ALWAYS', 'IN STEP'], { hi: 1, s: 110 }) }); } };
}
function s_except({ makeStage, W, H }) {   // except here
  const w = openAir(makeStage, YEL), b = bridge(w.scene, { bank: 0xc98d2a }), C = column(w.scene, gi_, 8), c = cam(40), d = D(1);
  return { scene: w.scene, camera: c, update(t) { TT = t; b.set(flat0, t); const z = march(C, t, 1.5, flat0, 1, 'walk'), u = easeInOut(range(t, -0.2, d)); place(c, [lerp(3.0, 2.4, u), lerp(3.6, 3.1, u), lerp(13.5, 12.6, u)], [0, 0.9, 1]);
    return FL({ gfx: BIGT(W, H, t + 0.12, ['EXCEPT', 'ON A BRIDGE'], { hi: 1, hc: '#ff4a3a', s: 84 }) }); } };
}
function s_1831({ makeStage, W, H }) {   // 74 riflemen come over the river
  const w = openAir(makeStage, ORA), b = bridge(w.scene), C = column(w.scene, brit, 12), c = cam(38), d = D(2), t74 = WD('seventy@l2', 2, 0.4) - 0.1;
  return { scene: w.scene, camera: c, update(t) { TT = t; b.set(flat0, t); const z = march(C, t, 1.0, flat0), u = easeInOut(range(t, 0, d)); place(c, [lerp(7.5, 2.6, u), lerp(4.2, 2.6, u), lerp(15, 13.2, u)], [lerp(0.4, 0, u), lerp(1.5, 1.0, u), lerp(1, 3, u)]);
    return FL({ gfx: t < t74 ? BIGT(W, H, t + 0.12, ['1831'], { s: 190 }) : BIGT(W, H, t - t74, ['74 BRITISH', 'SOLDIERS'], { s: 100, hi: 1 }) }); } };
}
function s_boots({ makeStage, W, H }) {   // left, right
  const w = openAir(makeStage, ORA), b = bridge(w.scene), C = column(w.scene, brit, 8), c = cam(30), d = D(3), T = [0.12, 0.68, 0.92, 1.2]; 
  return { scene: w.scene, camera: c, update(t) { TT = t; const f = z => 0.03 * Math.sin(Math.PI * (z / L_ + 0.5)) * Math.sin(t * 11); b.set(f, t); const z = march(C, t + 0.2, 5, f); place(c, [4.6, 0.62, z + 1.3 + t * 0.2], [0, 0.62, z - 1.0]); const k = T.filter(x => t >= x).length;
    return FL({ gfx: k ? BIGT(W, H, t - T[k - 1] + 0.08, [k % 2 ? 'LEFT' : 'RIGHT'], { s: 170, c: k % 2 ? '#ffffff' : '#ffe04a' }) : BIGT(W, H, t + 0.1, ['IN STEP'], { s: 120 }) }); } };
}
const note = (x, y, s, o) => `<g transform="translate(${x} ${y}) scale(${s}) rotate(${-8})" opacity="${o}" fill="#fff" stroke="#3a1c08" stroke-width="3" paint-order="stroke"><ellipse cx="0" cy="0" rx="15" ry="11" transform="rotate(-22)"/><path d="M10 -4V-62C22 -50 38 -48 34 -26C32 -36 22 -40 17 -40V-2Z"/></g>`;
function s_bounce({ makeStage, W, H }) {   // the bridge answers, and they enjoy it
  const w = openAir(makeStage, ORA), b = bridge(w.scene), C = column(w.scene, brit, 10), c = cam(38), d = D(4), tl = WD('liked@l3', 4, 0.4) - 0.3, tw = WD('whistle@l3', 4, 0.8) - 0.2;
  return { scene: w.scene, camera: c, update(t) { TT = t; const A = lerp(0.24, 0.55, range(t, 0, d)), f = z => A * Math.sin(2 * Math.PI * (z / L_ + 0.5)) * Math.sin(t * 6.6); b.set(f, t); const z = march(C, t, t < tl ? 2.5 : 1.2, f), u = range(t, tl, d);
    if (t < tl) place(c, [9.2, 1.9, 9.5 - t * 0.3], [0, 0.8, 1.5]); else place(c, [lerp(1.3, 0.7, u), 1.95, z + lerp(4.6, 4.0, u)], [0, 1.35, z - 0.8]);
    c.updateMatrixWorld(true); let nn = ''; if (t > tw) for (let i = 0; i < 7; i++) { const a = t - tw - i * 0.14; if (a < 0) continue; const m = C[[0, 1, 0, 1, 2, 1, 0][i]].p.headPos().project(c); nn += note((m.x + 1) / 2 * W + 60 * Math.sin(i * 2.1) + 14 * Math.sin(a * 7), (1 - m.y) / 2 * H - 60 - a * 190, 1.25 * backOut(range(a, 0, 0.25)), 1 - range(a, 0.75, 1.1)); }
    return FL({ gfx: (nn ? `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}">${nn}</svg>` : '') + (t < tl ? BIGT(W, H, t + 0.12, ['IT BEGAN', 'TO BOUNCE'], { hi: 1, s: 94 }) : BIGT(W, H, t - tl, ['THEY', 'LIKED IT'], { s: 116, hi: 1 })) }); } };
}
function s_bolt({ makeStage, W, H }) {   // one iron bolt
  const w = openAir(makeStage, ORA), sc = w.scene, c = cam(30), d = D(5), tb = WD('gunshot@l4', 5, 0.5), ts = tb + 0.02; const ir = new THREE.MeshStandardMaterial({ color: 0x6a7078, roughness: 0.45, metalness: 0.55 }), dk = new THREE.MeshStandardMaterial({ color: 0x343a42, roughness: 0.55, metalness: 0.5 });
  const M = (g, m, x, y, z, par = sc) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; q.userData.noClip = true; par.add(q); return q; }; const col = M(new THREE.CylinderGeometry(0.62, 0.66, 9, 48), dk, -0.15, 0, -0.9);
  const plate = (y, z) => { const s = new THREE.Shape(); s.moveTo(-0.5, -0.34); s.lineTo(0.3, -0.34); s.absarc(0.3, 0, 0.34, -Math.PI / 2, Math.PI / 2); s.lineTo(-0.5, 0.34); const h = new THREE.Path(); h.absarc(0.3, 0, 0.12, 0, 6.283); s.holes.push(h); return M(new THREE.ExtrudeGeometry(s, { depth: 0.1, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2, curveSegments: 24 }), ir, 0, y, z); }; plate(0, -0.27); plate(0, 0.17);
  const chain = new THREE.Group(); sc.add(chain); chain.position.set(0.3, 0, 0); for (let i = 0; i < 5; i++) { const g = new THREE.Group(); g.position.set(i * 1.0, 0, 0); chain.add(g); const s = new THREE.Shape(); s.absarc(0, 0, 0.25, Math.PI / 2, Math.PI * 1.5); s.lineTo(1.0, -0.25); s.absarc(1.0, 0, 0.25, -Math.PI / 2, Math.PI / 2); s.lineTo(0, 0.25); const q = M(new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2, curveSegments: 20 }), ir, 0, 0, i % 2 ? -0.16 : -0.02, g); if (i) { const p = M(new THREE.CylinderGeometry(0.09, 0.09, 0.46, 20), dk, 0, 0, 0, g); p.rotation.x = Math.PI / 2; } }
  const bolt = new THREE.Group(), stub = new THREE.Group(); sc.add(bolt, stub); for (const [g, z0, z1] of [[bolt, 0.05, 0.42], [stub, -0.42, 0.05]]) { const q = M(new THREE.CylinderGeometry(0.115, 0.115, z1 - z0, 28), new THREE.MeshStandardMaterial({ color: 0xb04a28, roughness: 0.6, metalness: 0.4 }), 0, 0, (z0 + z1) / 2, g); q.rotation.x = Math.PI / 2; } const hd = M(new THREE.CylinderGeometry(0.2, 0.2, 0.13, 6), new THREE.MeshStandardMaterial({ color: 0xc8542c, roughness: 0.55, metalness: 0.4 }), 0, 0, 0.47, bolt); hd.rotation.x = Math.PI / 2;
  const sb = Array.from({ length: 14 }, (_, i) => M(new THREE.BoxGeometry(0.05, 0.05, 0.05), new THREE.MeshBasicMaterial({ color: i % 2 ? 0xffe9a0 : 0xffb040 }), 0, 0, 0)), rn = RN(4), dir = sb.map(() => V(rn() * 2 - 0.7, rn() * 1.6 - 0.3, rn() * 1.4 + 0.4));
  return { scene: sc, camera: c, update(t) { TT = t; const a = t - ts, sh = a < 0 ? 0.012 * (0.4 + range(t, 0, ts)) * Math.sin(t * 58) : 0, pull = a < 0 ? 0 : 1; chain.position.set(0.3 + sh + (a > 0 ? 1.6 * easeIn(range(a, 0, 0.5)) + a * 0.8 : 0), sh * 0.6 - (a > 0 ? 3.4 * a * a : 0), 0); chain.rotation.z = -0.16 - (a > 0 ? a * 1.2 : 0); bolt.position.set(0.3 + (a > 0 ? a * 2.4 : 0), a > 0 ? 1.5 * a - 4 * a * a : sh * 0.4, a > 0 ? a * 2.0 : 0); bolt.rotation.set(a > 0 ? a * 9 : 0, 0, a > 0 ? a * 6 : 0.06 * Math.sin(t * 40)); stub.position.set(0.3, 0, 0); sb.forEach((q, i) => { q.visible = a > 0 && a < 0.5; q.position.set(0.3, 0, 0.1).addScaledVector(dir[i], a * 3.2); q.scale.setScalar(Math.max(0.01, 1 - a * 2)); });
    const k = a > 0 ? Math.exp(-a * 7) : 0, u = easeInOut(range(t, 0, ts)); c.fov = 30; place(c, [lerp(1.7, 1.15, u) + k * 0.10 * Math.sin(t * 70), 0.55 + k * 0.1 * Math.cos(t * 61), lerp(4.6, 3.9, u)], [0.38, -0.02, 0]);
    return FL({ exposure: 1.2, gfx: a > 0 ? BIGT(W, H, a, ['BANG!'], { s: 172, hi: 0, hc: '#ffe04a' }) : BIGT(W, H, t + 0.12, ['THEN', 'A SOUND'], { s: 104 }) }); } };
}
function s_down({ makeStage, W, H }) {   // the far end lets go
  const w = openAir(makeStage, ORA), sc = w.scene, b = bridge(sc), C = column(sc, brit, 12, 1.5), c = cam(42), d = D(6), tf = WD('went@l4', 6, 0.2) - 0.05, wy = -3; const drop = z => 3.5 * clamp((z + L_ / 2) / L_);
  const spl = C.map((m, i) => Array.from({ length: 7 }, (_, k) => { const s = smokeSprite(0xffffff); s.userData.a = k / 7 * 6.283 + i; sc.add(s); return s; }));
  return { scene: sc, camera: c, update(t) { TT = t; const a = t - tf, q = a < 0 ? 0 : a < 0.55 ? (a / 0.55) ** 2 : 1 - 0.10 * Math.abs(Math.sin((a - 0.55) * 9)) * Math.exp(-(a - 0.55) * 5); const f = z => (a < 0 ? 0.3 * Math.sin(2 * Math.PI * (z / L_ + 0.5)) * Math.sin(t * 7) : 0) - q * drop(z); b.set(f, t, q); const v = pace(C[0].p, 'march');
    C.forEach(({ p, x, z, i }) => { const z0 = 8.5 + z + v * Math.min(t, tf + 0.1), lag = 0.06 + 0.03 * (i % 5), a2 = a - lag; if (a2 < 0) { put(p, x, f(z0), z0); p.root.rotation.set(0, 0, 0); p.pose('march', t, { face: 0, inPlace: true, loop: true }); spl[i].forEach(s => { s.visible = false; }); return; }
      const side = i % 2 ? 1 : -1, zz = z0 + 1.6 * a2 * (0.6 + 0.1 * (i % 4)), up = 1.4 * a2 - 5.4 * a2 * a2, fl = wy - 1.05, y0 = f(z0 - 0.0) * 0 , y = Math.max(fl, y0 + up), xx = x + side * (0.9 + 0.25 * (i % 3)) * Math.min(a2, 1.0) * 1.3, th = (1.4 + Math.sqrt(1.96 + 21.6 * -fl)) / 10.8, aw = a2 - th; put(p, xx, y + (aw > 0 ? 0.12 * Math.sin(aw * 4 + i) : 0), zz); p.root.rotation.set(0, 0, 0); p.pose(aw > 0.05 ? 'shiver' : 'fall', t * 1.3 + i * 0.3, { face: 0.35 * side, inPlace: true, loop: true }); if (aw < 0.05) { p.root.rotation.z = -side * Math.min(0.5, a2 * 0.7); p.root.rotation.x = 0.25 * Math.sin(i * 2 + a2 * 3); }
      spl[i].forEach((s, k) => { s.visible = aw > 0 && aw < 0.8; if (!s.visible) return; const r = 0.3 + aw * 1.5, A = s.userData.a; s.position.set(xx + Math.cos(A) * r, wy + 0.2 + (k % 2 ? 2.6 : 1.7) * aw - 3.2 * aw * aw, zz + Math.sin(A) * r); s.scale.setScalar(0.7 + aw * 1.1); s.material.opacity = 0.85 * (1 - aw / 0.8); }); });
    const u = easeInOut(range(t, 0, d)), k = a > 0.5 ? Math.exp(-(a - 0.5) * 6) : 0; place(c, [lerp(14.5, 11.5, u), lerp(2.4, 0.2, u) + k * 0.12 * Math.sin(t * 50), lerp(11.5, 12.3, u)], [0, lerp(1.0, -1.2, u), lerp(5.5, 7.5, u)]);
    return FL({ gfx: a < 0 ? BIGT(W, H, t + 0.12, ['A BOLT', 'HAD SNAPPED'], { s: 80 }) : BIGT(W, H, a, ['DOWN', 'IT WENT'], { s: 120, hi: 0, hc: '#ff4a3a' }) }); } };
}
function s_wet({ makeStage, W, H }) {   // cold, wet, alive
  const w = openAir(makeStage, ORA), sc = w.scene, b = bridge(sc), c = cam(34), d = D(7); const P = [[-0.95, 9.6, 0.25], [0.1, 10.0, 0], [1.05, 9.5, -0.3], [-0.5, 8.2, 0.2], [0.75, 8.0, -0.1]].map(([x, z, f], i) => ({ p: brit(sc, { h: [0, 0.03, -0.03, 0.02, 0][i], rifle: false }), x, z, f, i })); const f = z => -3.5 * clamp((z + L_ / 2) / L_);
  return { scene: sc, camera: c, update(t) { TT = t; b.set(z => f(z) + 0.0, t, 1); P.forEach(({ p, x, z, f, i }) => { put(p, x + 2.9, -3.95 + 0.03 * Math.sin(t * 2.2 + i), z + 2.2); p.pose('shiver', t + i * 0.7, { face: f, inPlace: true, loop: true }); }); const u = easeInOut(range(t, 0, d)); place(c, [lerp(3.5, 3.1, u), -1.45, lerp(17.0, 16.4, u)], [2.95, -2.35, 11.5]);
    return FL({ gfx: BIGT(W, H, t + 0.12, ['NOBODY', 'DIED'], { s: 122, hi: 1 }) }); } };
}
function s_order({ makeStage, W, H }) {   // the new order
  const w = openAir(makeStage, GREEN, true), o = brit(w.scene, { h: 0.04, rifle: false }), S = [-1.05, -0.35, 0.35, 1.05].map((x, i) => ({ p: brit(w.scene, { h: [0, 0.02, -0.02, 0.01][i] }), x })), c = cam(34), d = D(8);
  return { scene: w.scene, camera: c, update(t) { TT = t; put(o, 0.55, 0, 1.2); o.pose('wag', t + 0.5, { face: -0.5 }); S.forEach(({ p, x }, i) => { put(p, x - 0.35, 0, -0.9); p.pose('idle', t + i * 0.9, { face: 0.12 }); }); const u = easeInOut(range(t, 0, d)); place(c, [lerp(-0.5, -0.1, u), 1.55, lerp(6.4, 5.8, u)], [0.05, 1.25, 0]);
    return FL({ gfx: BIGT(W, H, t + 0.12, ['A NEW', 'ORDER'], { s: 122 }) }); } };
}
function s_break({ makeStage, W, H }) {   // on a bridge, everyone on his own foot
  const w = openAir(makeStage, YEL), b = bridge(w.scene, { bank: 0xc98d2a }), C = column(w.scene, gi_, 8), c = cam(36), d = D(9), tb = WD('break@l5', 9, 0.4) - 0.1;
  return { scene: w.scene, camera: c, update(t) { TT = t; b.set(flat0, t); const z = march(C, t, 1.5, flat0, easeInOut(range(t, tb - 0.2, tb + 0.5)), 'march'), u = easeInOut(range(t, 0, d)); place(c, [lerp(1.7, 1.1, u), lerp(1.6, 1.3, u), z + lerp(5.8, 5.0, u)], [0, 1.05, z - 0.8]);
    return FL({ gfx: t < tb ? BIGT(W, H, t + 0.12, ['ON A', 'BRIDGE?'], { s: 116 }) : BIGT(W, H, t - tb, ['BREAK', 'STEP'], { s: 150, hi: 1 }) }); } };
}
const BUILD = [s_step, s_except, s_1831, s_boots, s_bounce, s_bolt, s_down, s_wet, s_order, s_break];
const cutsOf = i => [[1.02], [], [], [], [WD('liked@l3', 4, 0.4) - 0.3], [], [], [], [], []][i];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
