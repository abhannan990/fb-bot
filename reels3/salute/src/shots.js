// Soldier-life kind no. 1: why nobody salutes at the front. Look: one flat colour per place (yellow = base, green = front line), real soldiers, a sniper's round view.
// Military Short (24 Dec 2026). Sources: witness/nosalute/SOURCES.txt. Soldier model: Sketchfab, CC BY.
import * as THREE from 'three';
import { splitTurret, preload, model, smoke, glowTex, smokeSprite, xray, xrayMat, toonGlow, snowfall, noiseTex, boom, muzzle, tracer, sparkBurst } from './tankkit.js';
import { lerp, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake } from './anim.js';
import { BEATS, CAPS, WORD } from './timing.js';
import { loadPros, makePro } from './pro.js';
import { loadWorld, realSky, terrain, scatter, prop, cardTree } from './world.js';
await loadWorld({ hdris: ['kloofendal_overcast_puresky_2k'] });
globalThis.NOAO = new URLSearchParams(location.search).has('noao');
const K = n => `./assets/kimodo/${n}.bvh`, Q = n => `./assets/quaternius/${n}.bvh`;
await loadPros(['pzgren'], { idle: Q('q_Idle_Loop'), walk: Q('q_Walk_Loop'), wag: K('kn_wag'), look: K('kn_look'), talk: Q('q_Idle_Talking_Loop'), nod: K('pa_nod') });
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
const priv = (sc, o = {}) => makePro(sc, { who: 'pzgren', hue: US, height: 1.76 + (o.h || 0), helmet: 'm1', grip: 0.2, ...o });
const put = (p, x, z) => p.root.position.set(x, 0, z);
// straight flat hand to the brim. k 0..1
function salute(p, k, face) { if (k <= 0) return; const h = p.headPos(), f = V(Math.sin(face), 0, Math.cos(face)), r = V(-Math.cos(face), 0, Math.sin(face)), from = p.hand('r'), el = h.clone().addScaledVector(r, 0.44).addScaledVector(f, 0.10).add(V(0, -0.10, 0)), to = h.clone().addScaledVector(r, 0.17).addScaledVector(f, 0.13).add(V(0, 0.13, 0)); const q = easeOut(k); const mid = from.clone().lerp(to, q).addScaledVector(r, 0.30 * Math.sin(q * Math.PI)).addScaledVector(f, 0.12 * Math.sin(q * Math.PI));
  p.rig.reach('RightForeArm', from.clone().lerp(el, q), 4); p.rig.reach('RightHand', mid, 10); const H = p.B.RightHand, want = h.clone().addScaledVector(r, 0.05).addScaledVector(f, 0.15).add(V(0, 0.17, 0)).sub(p.hand('r')).normalize(); const fg = H.children.find(b => /Middle/.test(b.name)) || H.children[0]; const cur = fg.getWorldPosition(V(0, 0, 0)).sub(p.hand('r')).normalize(), dq = new THREE.Quaternion().slerp(new THREE.Quaternion().setFromUnitVectors(cur, want), q), wq = H.getWorldQuaternion(new THREE.Quaternion()); H.quaternion.copy(H.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(dq.multiply(wq))); p.curl(0.35 * (1 - q), 'R'); p.root.updateMatrixWorld(true); }
// a studio of one single colour
function studio(makeStage, col, { floor = null, sun = 2.0, env = 0.55 } = {}) { const w = base(makeStage, { fog: 0, bg: 0, sun }), sc = w.scene, C = new THREE.Color(col); sc.background = C; sc.fog = null; sc.environmentIntensity = env; w.key.color.set(0xfff4e2); w.key.position.set(-5, 9, 7); w.key.target.position.set(0, 0.8, 0);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshBasicMaterial({ color: floor ?? col, fog: false })); wall.rotation.x = -Math.PI / 2; wall.position.y = -0.002; wall.userData.noClip = true; sc.add(wall); const sh = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.34 })); sh.rotation.x = -Math.PI / 2; sh.receiveShadow = true; sh.userData.noClip = true; sc.add(sh); return w; }
// headline: huge white capitals with a hard shadow, set flush left, words land one by one
const BIGT = (W, H, t, lines, o = {}) => `<div style="position:absolute;left:${W * 0.07}px;top:${H * (o.y ?? 0.075)}px;font:900 ${o.s ?? 96}px/0.98 Lab;letter-spacing:-2px;color:${o.c ?? '#fff'};text-align:left">${lines.map((l, i) => { const k = backOut(range(t, i * 0.09, i * 0.09 + 0.26)); return `<div style="transform:translateX(${(1 - k) * -520}px);text-shadow:5px 5px 0 rgba(0,0,0,.42);white-space:nowrap${o.hi === i ? `;color:${o.hc ?? '#ffe04a'}` : ''}">${l}</div>`; }).join('')}</div>`;
const GREEN = 0x5f8f72, YEL = 0xf0b429;
const bagG = new THREE.SphereGeometry(1, 20, 14); { const P = bagG.attributes.position; for (let i = 0; i < P.count; i++) { const f = v => Math.sign(v) * Math.pow(Math.abs(v), 0.55); P.setXYZ(i, f(P.getX(i)) * 0.31, f(P.getY(i)) * 0.10, f(P.getZ(i)) * 0.18); } bagG.computeVertexNormals(); }
function wallBags(sc, x0, x1, z, rows = 4) { const rn = RN(5), m = new THREE.MeshStandardMaterial({ color: 0xc9b487, roughness: 0.95, map: noiseTex('#f0e8d8', '#a08e6c', { seed: 8, blobs: 1500, rep: 1 }) }); for (let k = 0; k < rows; k++) for (let x = x0 + (k % 2) * 0.3; x < x1; x += 0.6) { const b = new THREE.Mesh(bagG, m); b.position.set(x, 0.1 + k * 0.18, z + (rn() - 0.5) * 0.05); b.rotation.set(0, (rn() - 0.5) * 0.2, (rn() - 0.5) * 0.08); b.castShadow = b.receiveShadow = true; b.userData.noClip = true; sc.add(b); } }
function s_base({ makeStage, W, H }) {   // base: he walks past an officer with his hands in the air, not one at his brow
  const w = studio(makeStage, YEL), a = priv(w.scene), o = priv(w.scene, { peaked: true, h: 0.05, hue: [92, 84, 62] }), c = cam(34), d = D(0), t2 = WD('trouble@l1', 0, 0.85) - 0.45; const pole = SM(0xffffff, [0.09, 7, 0.09]); pole.position.set(3.4, 3.5, -2.2); w.scene.add(pole); const fg = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.1, 24, 8), new THREE.MeshStandardMaterial({ color: 0xc23b2a, side: THREE.DoubleSide, roughness: 0.8 })); fg.position.set(4.4, 5.4, -2.2); w.scene.add(fg);
  return { scene: w.scene, camera: c, update(t) { TT = t; const P = fg.geometry.attributes.position; for (let i = 0; i < P.count; i++) P.setZ(i, 0.12 * Math.sin(P.getX(i) * 3 - t * 6) * (P.getX(i) + 0.95)); P.needsUpdate = true; put(o, 0.42, -0.25); if (t < t2) o.pose('idle', t, { face: -0.75 }); else o.pose('wag', t - t2 + 0.6, { face: -1.25 }); const x = t < t2 ? lerp(1.25, -0.42, range(t, -0.5, t2)) : -0.44; put(a, x, 0.35); if (t < t2) a.pose('walk', t, { face: -Math.PI / 2, inPlace: true, loop: true }); else a.pose('idle', t, { face: 1.35 }); const u = easeInOut(range(t, 0, t2)), q = easeInOut(range(t, t2, d)); place(c, t < t2 ? [lerp(0.95, 0.1, u), 1.5, lerp(4.7, 5.6, u)] : [lerp(-0.2, -0.05, q), 1.55, lerp(4.9, 4.4, q)], t < t2 ? [lerp(0.72, 0.1, u), 1.36, 0] : [-0.05, 1.42, 0]);
    return LOOK({ ao: true, film: 0, night: 0, exposure: 1.15, gfx: t < t2 ? BIGT(W, H, t + 0.12, ['FORGOT TO', 'SALUTE?'], { hi: 1 }) : BIGT(W, H, t - t2, ['BIG', 'TROUBLE'], { s: 118 }) }); } };
}
const ring = (c, W, H, at, r, k, col = '#ff3b2f') => { c.updateMatrixWorld(true); const p = at.clone().project(c), X = (p.x + 1) / 2 * W, Y = (1 - p.y) / 2 * H, R = r * (2.6 - 1.6 * backOut(k)); return `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}" opacity="${clamp(k * 3)}"><g stroke="${col}" stroke-width="9" fill="none" stroke-linecap="round"><circle cx="${X}" cy="${Y}" r="${R}"/>${[0, 90, 180, 270].map(a => `<line x1="${X + Math.cos(a / 57.3) * R * 0.62}" y1="${Y + Math.sin(a / 57.3) * R * 0.62}" x2="${X + Math.cos(a / 57.3) * R * 1.35}" y2="${Y + Math.sin(a / 57.3) * R * 1.35}"/>`).join('')}</g></svg>`; };
function s_front({ makeStage, W, H }) {   // the front: a salute paints a target on the officer
  const w = studio(makeStage, GREEN), a = priv(w.scene), o = priv(w.scene, { h: 0.05 }), c = cam(34), d = D(1), ts = WD('salute@l2', 1, 0.3) - 0.35, tk = WD('killed@l2', 1, 0.85) - 0.4; wallBags(w.scene, -3.2, 3.4, -1.1, 6);
  return { scene: w.scene, camera: c, update(t) { TT = t; put(a, -0.45, 0.1); a.pose('idle', t, { face: 1.25 }); salute(a, range(t, ts, ts + 0.3), 1.25); put(o, 0.42, -0.05); o.pose('idle', t + 1.3, { face: -1.1 }); const u = easeInOut(range(t, 0, tk)), q = easeInOut(range(t, tk, tk + 0.5)); place(c, [lerp(lerp(-0.4, -0.1, u), 0.3, q), lerp(1.5, 1.6, q), lerp(lerp(5.9, 5.5, u), 3.4, q)], [lerp(0, 0.36, q), lerp(1.3, 1.48, q), 0]);
    return LOOK({ ao: true, film: 0, night: 0, exposure: 1.15, gfx: (t < tk ? BIGT(W, H, t + 0.12, ['OUT HERE?', 'DON\'T.'], { hi: 1 }) : BIGT(W, H, t - tk, ['HE COULD', 'DIE'], { hi: 1, hc: '#ff5a48', s: 112 })) + (t > tk ? ring(c, W, H, o.headPos().add(V(0, 0.06, 0)), 92, range(t, tk, tk + 0.35)) : '') }); } };
}
// the sniper's round view
const scope = (W, H, X, Y, R, sway, hot) => `<svg style="position:absolute;left:0;top:0" width="${W}" height="${H}"><defs><mask id="m"><rect width="${W}" height="${H}" fill="#fff"/><circle cx="${X}" cy="${Y}" r="${R}" fill="#000"/></mask><radialGradient id="e" gradientUnits="userSpaceOnUse" cx="${X}" cy="${Y}" r="${R}"><stop offset="0.72" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".92"/></radialGradient></defs><circle cx="${X}" cy="${Y}" r="${R + 2}" fill="url(#e)"/><rect width="${W}" height="${H}" fill="#0a0c0b" mask="url(#m)"/><circle cx="${X}" cy="${Y}" r="${R}" fill="none" stroke="#2b302d" stroke-width="16"/><g transform="translate(${sway[0]} ${sway[1]})" stroke="${hot ? '#ff3b2f' : '#0b0d0c'}" stroke-width="${hot ? 7 : 5}" stroke-linecap="round"><path d="M${X - R + 14} ${Y}H${X - 30}M${X + 30} ${Y}H${X + R - 14}M${X} ${Y + R - 14}V${Y + 26}M${X} ${Y - R + 14}V${Y - 30}" fill="none"/><circle cx="${X}" cy="${Y}" r="5" fill="${hot ? '#ff3b2f' : '#0b0d0c'}"/></g></svg>`;
function line(makeStage) { const w = studio(makeStage, 0x9fb59a, { floor: 0x8ea588, sun: 2.2 }); wallBags(w.scene, -5, 5, -1.3, 4); const M = [-1.45, -0.62, 0.0, 0.66, 1.4].map((x, i) => { const p = priv(w.scene, { h: [0, 0.02, 0.01, -0.01, 0.02][i] }); return { p, x, z: [-0.1, 0.25, -0.15, 0.2, -0.05][i], f: [0.5, -0.4, 0.15, -0.6, -0.9][i] }; }); return { ...w, M, act(t, tur = 0) { M.forEach(({ p, x, z, f }, i) => { put(p, x, z); p.pose(i % 2 ? 'idle' : 'talk', t * 0.9 + i * 1.7, { face: i === 1 ? lerp(f, 1.25, tur) : i === 2 ? lerp(f, -0.9, tur) : f }); }); } }; }
function s_scope({ makeStage, W, H }) {   // everyone looks the same
  const w = line(makeStage), c = cam(36), d = D(2), t2 = WD('same@l3', 2, 0.55) - 0.15, t3 = WD('helmet@l3', 2, 0.75) - 0.15, t4 = WD('uniform@l3', 2, 0.92) - 0.2;
  return { scene: w.scene, camera: c, update(t) { TT = t; w.act(t); const x = t < t2 ? lerp(-1.1, -0.4, easeInOut(range(t, 0, t2))) : lerp(-0.4, 1.05, easeInOut(range(t, t2, d))), sw = [6 * Math.sin(t * 1.7), 7 * Math.sin(t * 2.3 + 1)]; place(c, [x * 0.92, 1.62, 5.0], [x, 1.32, 0]);
    return LOOK({ ao: true, film: 0, night: 0, exposure: 1.12, gfx: scope(W, H, 360, H * 0.475, 330, sw, false) + (t < t2 ? BIGT(W, H, t + 0.1, ['A SNIPER', 'IS WATCHING'], { s: 84, y: 0.05 }) : t < t3 ? BIGT(W, H, t - t2, ['WHO IS IN', 'CHARGE?'], { s: 90, y: 0.05, hi: 1 }) : t < t4 ? BIGT(W, H, t - t3, ['SAME', 'HELMET'], { s: 90, y: 0.05 }) : BIGT(W, H, t - t4, ['SAME', 'UNIFORM'], { s: 90, y: 0.05 })) }); } };
}
function s_hand({ makeStage, W, H }) {   // one hand goes up
  const w = line(makeStage), c = cam(36), d = D(3), th = WD('hand@l4', 3, 0.25) - 0.1, tn = WD('knows@l4', 3, 0.6) - 0.2;
  return { scene: w.scene, camera: c, update(t) { TT = t; w.act(t + 4, easeInOut(range(t, -0.2, th))); salute(w.M[1].p, range(t, th, th + 0.3), 1.25); const q = easeInOut(range(t, tn - 0.15, tn + 0.35)), x = lerp(-0.32, 0.0, q), sw = [lerp(7, 1.5, q) * Math.sin(t * 1.9), lerp(8, 1.5, q) * Math.sin(t * 2.6)]; c.fov = lerp(36, 17, q); place(c, [x * 0.92, 1.62, 5.0], [x, lerp(1.32, 1.52, q), 0]); const hot = t > tn + 0.2;
    return LOOK({ ao: true, film: 0, night: 0, exposure: 1.12, gfx: scope(W, H, 360, H * 0.475, 330, sw, hot) + (t < tn ? BIGT(W, H, t + 0.1, ['ONE HAND', 'GOES UP'], { s: 88, y: 0.05 }) : BIGT(W, H, t - tn, ['THERE', 'HE IS'], { s: 104, y: 0.05, hi: 1, hc: '#ff5a48' })) }); } };
}
function s_nothing({ makeStage, W, H }) {   // so they just walk past each other
  const w = studio(makeStage, GREEN), a = priv(w.scene), o = priv(w.scene, { h: 0.05 }), c = cam(34), d = D(4), t2 = WD('nothing@l5', 4, 0.7) - 0.2; wallBags(w.scene, -5, 5, -1.2, 6);
  return { scene: w.scene, camera: c, update(t) { TT = t; const v = 0.29, x = 0.98 - t * v; put(a, -x, 0.42); a.pose('walk', t, { face: Math.PI / 2, inPlace: true, loop: true }); put(o, x, -0.18); o.pose('walk', t + 0.45, { face: -Math.PI / 2, inPlace: true, loop: true }); const u = easeInOut(range(t, 0, d)); place(c, [lerp(-0.4, 0.3, u), 1.5, lerp(6.0, 5.6, u)], [0, 1.28, 0]);
    return LOOK({ ao: true, film: 0, night: 0, exposure: 1.15, gfx: t < t2 ? BIGT(W, H, t + 0.12, ['THE POLITE', 'THING TO DO'], { s: 88 }) : BIGT(W, H, t - t2, ['NOTHING.'], { s: 118, hi: 0 }) }); } };
}
const BUILD = [s_base, s_front, s_scope, s_hand, s_nothing];
const cutsOf = i => [[WD('trouble@l1', 0, 0.85) - 0.45], [], [], [], []][i];
export const SHOTS = BUILD.map((build, i) => ({ start: B(i), end: B(i) + D(i), build, cuts: cutsOf(i) }));
export const BUILDERS = Object.fromEntries(BUILD.map(f => [f.name, f]));
