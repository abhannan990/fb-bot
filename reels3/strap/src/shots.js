// Soldier-life kind no. 2: why WW2 soldiers left their helmet straps open. Look: one flat colour per place, real soldiers.
// Military Short (24 Dec 2026). Sources: witness/chinstrap/SOURCES.txt. Soldier model: Sketchfab, CC BY.
import * as THREE from 'three';
import { splitTurret, preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { idle: Q('q_Idle_Loop'), march: Q('q_Walk_Formal_Loop'), walk: Q('q_Walk_Loop'), wag: K('kn_wag'), fall: Q('q_Jump_Loop'), talk: Q('q_Idle_Talking_Loop'), look: K('kn_look'), sneak: K('sneak') });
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

const FL = o => LOOK({ ao: true, film: 0, night: 0, exposure: 1.15, ...o });
const YEL = 0xf0b429, ORA = 0xe9965a, GREEN = 0x5f8f72, flat0 = () => 0;
const openAir = (makeStage, col, floor = false) => { const w = studio(makeStage, col, { sun: 2.2 }); if (!floor) w.scene.children.filter(o => o.isMesh && o.geometry.type === 'PlaneGeometry' && o.rotation.x < -1).forEach(o => { o.visible = false; }); const k = w.key.shadow.camera; k.left = k.bottom = -16; k.right = k.top = 16; k.updateProjectionMatrix(); return w; };

const WT_ = (k, f) => (WORD && WORD[k] != null ? WORD[k] : f), STEP = [0.0, 0.31, 0.74, 0.16, 0.55, 0.9, 0.42, 0.66, 0.08, 0.83, 0.25, 0.6];
const RED = 0xc9543f, NIGHT = 0x3d5a80, SAND = 0xd9b36c;
const gs = (sc, o = {}) => gi_(sc, { strap: 'open', ...o });
// loose straps swing: a is how hard the head has just moved
const swing = (p, t, k = 0.35, seed = 0) => p.straps.forEach(({ g, k: s }) => { g.rotation.x = k * Math.sin(t * 5.2 + s * 0.7 + seed); g.rotation.z = -s * (0.04 + 0.10 * k * Math.sin(t * 4.1 + seed)); });
const strapAt = (p, i = 0) => p.straps[i].g.localToWorld(V(0, -0.09, 0));
const tiltHead = (p, x, z = 0) => { const h = p.B.Head; h.rotateX(x); h.rotateZ(z); p.root.updateMatrixWorld(true); };
const circ = (c, W, H, at, r, k, col = '#ff3b2f') => { c.updateMatrixWorld(true); const p = at.clone().project(c), X = (p.x + 1) / 2 * W, Y = (1 - p.y) / 2 * H, L = 2 * Math.PI * r; return `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}"><ellipse cx="${X}" cy="${Y}" rx="${r}" ry="${r * 1.15}" fill="none" stroke="${col}" stroke-width="11" stroke-linecap="round" stroke-dasharray="${L * 1.1}" stroke-dashoffset="${L * 1.1 * (1 - easeOut(k))}" transform="rotate(-70 ${X} ${Y})"/></svg>`; };
// turn the left hand so its fingers point along dir
function palm(p, dir, k) { const H = p.B.LeftHand, w = p.hand('l'), fg = H.children.find(b => /Middle/.test(b.name)) || H.children[0], cur = fg.getWorldPosition(V(0, 0, 0)).sub(w).normalize(), dq = new THREE.Quaternion().slerp(new THREE.Quaternion().setFromUnitVectors(cur, dir.clone().normalize()), k), wq = H.getWorldQuaternion(new THREE.Quaternion()); H.quaternion.copy(H.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(dq.multiply(wq))); }
function s_photo({ makeStage, W, H }) {   // any old photo of them
  const w = openAir(makeStage, SAND, true), P = [[-0.95, -0.5, 0.3], [-0.32, 0.05, 0.12], [0.36, -0.1, -0.15], [1.0, -0.55, -0.35], [0.02, -1.0, 0]].map(([x, z, f], i) => ({ p: gs(w.scene, { h: [0, 0.03, -0.03, 0.02, 0.06][i] }), x, z, f, i })), c = cam(33), d = D(0), t2 = 1.7;
  return { scene: w.scene, camera: c, update(t) { TT = t; P.forEach(({ p, x, z, f, i }) => { put(p, x, 0, z); p.pose(i % 2 ? 'idle' : 'talk', t * 0.9 + i * 1.3, { face: f }); swing(p, t, 0.25, i); }); const u = easeInOut(range(t, 0, d)); place(c, [lerp(0.7, -0.35, u), 1.55, lerp(4.9, 3.7, u)], [lerp(0.15, -0.05, u), lerp(1.3, 1.5, u), -0.2]);
    const fr = 26, fl = Math.max(0, 1 - t / 0.35); const fb = `<div style="position:absolute;inset:0;box-shadow:inset 0 0 0 ${fr}px #f4ecd8,inset 0 0 90px rgba(60,40,10,.55)"></div><div style="position:absolute;inset:0;background:#fff;opacity:${0.75 * fl}"></div>`;
    return FL({ gfx: fb + BIGT(W, H, t + 0.15, ['LOOK AT', 'HIS HELMET'], { hi: 1, s: 92 }) }); } };
}
function s_open({ makeStage, W, H }) {   // the strap
  const w = openAir(makeStage, SAND, true), p = gs(w.scene), c = cam(24), d = D(1), tw = WT_('why@l1', 6.03) - B(1) - 0.1;
  return { scene: w.scene, camera: c, update(t) { TT = t; put(p, 0, 0, 0); p.pose('idle', t * 0.8, { face: 0.62 }); p.B.Head.rotateY(0.16 * Math.sin(t * 2.4)); p.root.updateMatrixWorld(true); swing(p, t, 0.5); const h = p.headPos(), u = easeInOut(range(t, 0, d)); place(c, [lerp(0.5, 0.15, u), h.y + 0.02, lerp(2.5, 2.05, u)], [h.x + 0.02, h.y + 0.055, h.z]);
    return FL({ gfx: circ(c, W, H, strapAt(p, 0), 105, range(t, 0.25, 0.75)) + (t < tw ? BIGT(W, H, t + 0.12, ['STRAP', 'HANGING OPEN'], { hi: 1, s: 80 }) : BIGT(W, H, t - tw, ['WHY?'], { s: 190, hi: 0 })) }); } };
}
function s_rumour({ makeStage, W, H }) {   // it goes from ear to ear
  const w = openAir(makeStage, GREEN, true), a = gs(w.scene), o = gs(w.scene, { h: 0.04 }), e = gs(w.scene, { h: -0.02 }), c = cam(33), d = D(2);
  return { scene: w.scene, camera: c, update(t) { TT = t; put(a, -0.40, 0, 0.1); a.pose('talk', t * 1.2, { face: 1.15 }); put(o, 0.36, 0, 0); o.pose('idle', t, { face: -1.0 }); put(e, 0.02, 0, -0.75); e.pose('idle', t + 2, { face: 0.35 }); [a, o, e].forEach((p, i) => swing(p, t, 0.3, i)); const u = easeInOut(range(t, 0, d)); place(c, [lerp(0.35, -0.2, u), 1.55, lerp(3.9, 3.4, u)], [0, 1.42, 0]);
    const h = a.headPos().add(V(0.12, 0.03, 0.12)); c.updateMatrixWorld(true); const q = h.project(c), X = (q.x + 1) / 2 * W, Y = (1 - q.y) / 2 * H; const arcs = [0, 1, 2].map(i => { const k = ((t * 1.6 - i * 0.33) % 1 + 1) % 1; return `<path d="M${X + 18 + k * 70} ${Y - 16 - k * 30}Q${X + 34 + k * 92} ${Y + 6} ${X + 18 + k * 70} ${Y + 28 + k * 30}" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="${1 - k}"/>`; }).join('');
    return FL({ gfx: `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}">${arcs}</svg>` + BIGT(W, H, t + 0.12, ['THEY HEARD', 'A RUMOUR'], { hi: 1, s: 92 }) }); } };
}
function s_blast({ makeStage, W, H }) {   // what they were afraid of
  const w = openAir(makeStage, RED, true), p = gs(w.scene, { strap: 'shut' }), c = cam(30), d = D(3), tb = WT_('blast@l2', 10.12) - B(3) - 0.1, tc = WT_('catch@l2', 10.66) - B(3) - 0.05, tn = WT_('break@l2', 12.22) - B(3) - 0.15; const sm = Array.from({ length: 16 }, (_, i) => { const s = smokeSprite(i % 3 ? 0xffd9a0 : 0xffffff); w.scene.add(s); return s; }), hat0 = new THREE.Vector3(); let h0 = null;
  return { scene: w.scene, camera: c, update(t) { TT = t; const a = t - tb, k = a > 0 ? Math.exp(-a * 1.6) : 0, pull = easeOut(range(t, tc, tc + 0.35)); put(p, 0, 0, 0); p.pose('idle', t, { face: 0.75 }); tiltHead(p, -0.42 * pull, 0.10 * pull); if (!h0) h0 = p.hat.position.clone(); p.hat.position.copy(h0); p.root.updateMatrixWorld(true);
    // the blast comes in low from the left and lifts the rim
    sm.forEach((s, i) => { s.visible = a > 0; if (a <= 0) return; const q = (a * 1.5 + i * 0.13) % 2.2, y = 0.9 + (i % 5) * 0.24; s.position.set(-2.0 + q * 2.2, y + q * 0.35, -0.5 - (i % 4) * 0.22); s.scale.setScalar(0.5 + q * 0.7); s.material.opacity = 0.75 * k * (1 - q / 2.2); });
    const h = p.headPos(), u = easeInOut(range(t, 0, tb)), sh = k * 0.05; place(c, [lerp(0.6, 0.35, u) + sh * Math.sin(t * 60), 1.55 + sh * Math.cos(t * 53), lerp(3.0, 2.45, u)], [0.0, 1.52, 0]);
    const ar = t > tc ? [-1, 0, 1].map(i => { const z = range(t, tc + 0.1 + 0.05 * (i + 1), tc + 0.45 + 0.05 * (i + 1)), X = 360 + i * 95, Y = 505 - 0 * i; return `<path d="M${X} ${Y}V${Y - 95 * z}M${X - 26} ${Y - 95 * z + 28}L${X} ${Y - 95 * z}L${X + 26} ${Y - 95 * z + 28}" stroke="#ffe04a" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" fill="none" opacity="${z ? 1 : 0}"/>`; }).join('') : '';
    return FL({ exposure: 1.15 + 0.9 * (a > 0 ? Math.exp(-a * 9) : 0), gfx: `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}">${ar}</svg>` + (t < tb ? BIGT(W, H, t + 0.12, ['A SHELL', 'LANDS CLOSE'], { s: 86 }) : t < tn ? BIGT(W, H, t - tb, ['IT CATCHES', 'THE HELMET'], { s: 90, hi: 1 }) : BIGT(W, H, t - tn, ['BROKEN', 'NECK?'], { s: 116, hi: 1, hc: '#ffe04a' })) }); } };
}
function s_behind({ makeStage, W, H }) {   // the man behind
  const w = openAir(makeStage, NIGHT, true), p = gs(w.scene, { strap: 'shut' }), e = makePro(w.scene, { who: 'pzgren', hue: [104, 108, 104], height: 1.80, helmet: 'own', grip: 0.2 }), c = cam(31), d = D(4), t1 = WT_('one@l3', 15.41) - B(4) - 0.1, tp = WT_('pull@l3', 16.88) - B(4) - 0.05, tg = WT_('goes@l3', 17.83) - B(4) - 0.15;
  w.key.intensity = 1.6; return { scene: w.scene, camera: c, update(t) { TT = t; const near = easeInOut(range(t, 0, t1 - 0.1)), g = easeOut(range(t, t1 - 0.1, t1 + 0.3)), pl = easeOut(range(t, tp, tp + 0.28)); put(p, 0.06, 0, 0); p.pose('idle', t, { face: 0.18 }); if (pl) tiltHead(p, -0.62 * pl); put(e, lerp(-0.85, -0.27, near), 0, lerp(-1.7, -0.42, near)); e.pose(near < 1 ? 'walk' : 'idle', near < 1 ? t * 0.7 : t, { face: 0.18, inPlace: true, loop: true });
    if (g) { const top = p.hat.getWorldPosition(V(0, 0, 0)).add(V(-0.03, 0.315 - 0.07 * pl, 0.05).applyAxisAngle(V(1, 0, 0), -0.55 * pl)), h0 = e.hand('l'), hd = h0.clone().lerp(top, g).add(V(0, 0.10 * Math.sin(g * Math.PI), 0)), el = h0.clone().lerp(top.clone().add(V(-0.12, -0.14, -0.26)), g); e.rig.reach('LeftForeArm', el, 4); e.rig.reach('LeftHand', hd, 12); palm(e, V(0.35, -0.22, 0.88).applyAxisAngle(V(1, 0, 0), -0.6 * pl), g); e.curl(0.15 + 0.35 * range(t, tp - 0.2, tp), 'L'); e.root.updateMatrixWorld(true); }
    const u = easeInOut(range(t, 0, t1)), q = easeInOut(range(t, tp - 0.1, tp + 0.3)); place(c, [lerp(0.55, 0.75, u) + 0.0 * q, 1.62, lerp(lerp(3.9, 3.0, u), 2.6, q)], [-0.06, lerp(1.46, 1.55, q), -0.1]);
    return FL({ exposure: 1.05, gfx: t < t1 ? BIGT(W, H, t + 0.12, ['A MAN', 'BEHIND YOU'], { hi: 1, s: 92 }) : t < tp ? BIGT(W, H, t - t1, ['ONE HAND'], { s: 100 }) : BIGT(W, H, t - tp, ['ONE PULL'], { s: 112, hi: 0, hc: '#ff5a48' }) }); } };
}
function s_buckle({ makeStage, W, H }) {   // the new buckle: a ball in a spring catch that lets go under a hard pull
  const w = openAir(makeStage, GREEN), sc = w.scene, c = cam(30), d = D(5), tp = WT_('pull@l4', 20.25) - B(5), tx = WT_('pops@l4', 21.17) - B(5) - 0.03; const webm = new THREE.MeshStandardMaterial({ color: 0x5d6238, roughness: 0.95, map: noiseTex('#ffffff', '#c8bc9a', { seed: 4, blobs: 2600, rep: 3 }) }), br = new THREE.MeshStandardMaterial({ color: 0xc9a24a, roughness: 0.32, metalness: 0.75 }), dk = new THREE.MeshStandardMaterial({ color: 0x5a4a22, roughness: 0.5, metalness: 0.6 }); const M = (g, m, x, y, z, par) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = true; q.userData.noClip = true; par.add(q); return q; };
  const A = new THREE.Group(), Bb = new THREE.Group(); sc.add(A, Bb); const rb = (w_, h_, r, dep) => { const s = new THREE.Shape(), x = -w_ / 2, y = -h_ / 2; s.moveTo(x + r, y); s.lineTo(x + w_ - r, y); s.absarc(x + w_ - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w_, y + h_ - r); s.absarc(x + w_ - r, y + h_ - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h_); s.absarc(x + r, y + h_ - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return new THREE.ExtrudeGeometry(s, { depth: dep, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3, curveSegments: 12 }); };
  M(new THREE.BoxGeometry(3, 0.52, 0.05), webm, -1.95, 0, 0, A); M(rb(0.62, 0.72, 0.1, 0.12), br, -0.52, 0, -0.03, A); M(rb(0.30, 0.13, 0.05, 0.08), br, -0.18, 0.17, 0, A); M(rb(0.30, 0.13, 0.05, 0.08), br, -0.18, -0.17, 0, A); const jaw = [1, -1].map(s => { const g = new THREE.Group(); g.position.set(-0.30, s * 0.15, 0.04); A.add(g); M(rb(0.52, 0.09, 0.04, 0.09), dk, 0.24, 0, -0.02, g); const tip = M(new THREE.SphereGeometry(0.065, 20, 14), dk, 0.48, -s * 0.05, 0.03, g); tip.scale.z = 0.9; return { g, s }; });
  M(new THREE.BoxGeometry(3, 0.52, 0.05), webm, 2.15, 0, 0, Bb); M(rb(0.34, 0.72, 0.1, 0.12), br, 0.72, 0, -0.03, Bb); M(new THREE.CylinderGeometry(0.045, 0.045, 0.5, 20), br, 0.33, 0, 0.05, Bb).rotation.z = Math.PI / 2; M(new THREE.SphereGeometry(0.13, 32, 22), br, 0.05, 0, 0.05, Bb);
  return { scene: sc, camera: c, update(t) { TT = t; const s = easeIn(range(t, tp, tx)), a = t - tx, pp = a > 0 ? 1 : 0, st = 0.045 * s * (1 + 0.15 * Math.sin(t * 60)); A.position.set(-st - pp * 0.30 * easeOut(range(a, 0, 0.3)), pp * 0.05, 0); Bb.position.set(st + pp * 0.30 * easeOut(range(a, 0, 0.3)), -pp * 0.08 * easeOut(range(a, 0, 0.3)), 0); A.rotation.z = pp * 0.14 * Math.sin(a * 16) * Math.exp(-a * 4); Bb.rotation.z = -pp * 0.18 * Math.sin(a * 14) * Math.exp(-a * 4); jaw.forEach(j => { j.g.rotation.z = j.s * (0.16 * s + (pp ? 0.10 * Math.exp(-a * 6) * Math.cos(a * 40) - 0.16 : 0)); });
    const u = easeInOut(range(t, 0, d)), k = pp * Math.exp(-a * 8); place(c, [lerp(-0.55, 0.35, u) + 0.05 * k * Math.sin(t * 70), 0.35, lerp(6.9, 6.4, u)], [0.03, 0.02, 0]); c.up.set(Math.sin(0.35), Math.cos(0.35), 0); c.lookAt(0.03, 0.02, 0);
    const ar = t > tp && a < 0 ? [-1, 1].map(q => { const X = 360 + q * (190 + 40 * s), Y = 610 + q * 70; return `<path d="M${X - q * 60} ${Y - q * 22}L${X + q * 40} ${Y + q * 14}M${X + q * 8} ${Y + q * 34 - 0}L${X + q * 40} ${Y + q * 14}L${X + q * 26} ${Y - q * 24}" stroke="#ffe04a" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`; }).join('') : '';
    return FL({ exposure: 1.2, gfx: `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}">${ar}</svg>` + (t < tp ? BIGT(W, H, t + 0.12, ['A NEW', 'BUCKLE'], { hi: 1, s: 118 }) : a < 0 ? BIGT(W, H, t - tp, ['PULL HARD'], { s: 98 }) : BIGT(W, H, a, ['POP!'], { s: 200, hi: 0 })) }); } };
}
function s_hang({ makeStage, W, H }) {   // they never closed it again
  const w = openAir(makeStage, YEL, true), C = [[-0.55, 0], [0.55, -0.45], [-0.5, -1.5], [0.6, -2.0], [-0.55, -3.1], [0.55, -3.6]].map(([x, z], i) => ({ p: gs(w.scene, { h: [0, 0.03, -0.02, 0.02][i % 4] }), x, z, i })), c = cam(32), d = D(6), tj = WT_('just@l5', 25.16) - B(6) - 0.12;
  return { scene: w.scene, camera: c, update(t) { TT = t; const v = pace(C[0].p, 'walk'), z0 = v * t; C.forEach(({ p, x, z, i }) => { put(p, x, 0, z0 + z); p.pose('walk', t + STEP[i] * 1.1, { face: 0, inPlace: true, loop: true }); swing(p, t, 0.55, i); }); const q = easeInOut(range(t, tj - 0.1, tj + 0.5)); place(c, [lerp(0.75, -0.25, q), lerp(1.6, 1.62, q), z0 + lerp(4.7, 2.7, q)], [lerp(0, -0.42, q), lerp(1.25, 1.6, q), z0 - 0.2]);
    return FL({ gfx: (t > tj + 0.45 ? circ(c, W, H, strapAt(C[0].p, 0), 90, range(t, tj + 0.45, tj + 0.9)) : '') + (t < tj ? BIGT(W, H, t + 0.12, ['TOO LATE'], { s: 118 }) : BIGT(W, H, t - tj, ['LEFT IT', 'HANGING'], { s: 112, hi: 1 })) }); } };
}
const BUILD = [s_photo, s_open, s_rumour, s_blast, s_behind, s_buckle, s_hang];
const cutsOf = () => [];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
