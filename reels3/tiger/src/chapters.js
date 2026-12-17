// Chapter scenes for the Tiger long video. Each build gets {makeStage, W, H}; update(lt, t) uses the GLOBAL time t.
import * as THREE from 'three';
import { model, xray, xrayMat, armourMat, toonGlow, ground, setSky, smoke, flare, snowfall, tags, proj, noiseTex, glowTex,
  seg, ease, easeOut, lerp, V3, shake, muzzle, boom, tracer, sparkBurst } from './kit.js';
import { SB, tiger, seated, grid, darkStudio, look, cam } from './sb.js';
import { LINES } from './lines.js';
const T = i => LINES[i][1], E = i => LINES[i][2];
const V = V3;
const TITLES = ['', 'Cold open', 'Why it was built', 'The armour', 'The 88 mm gun', 'Engine and steering wheel', 'Wheels and two sets of tracks', 'It could drive underwater', 'Five men inside', 'The price', 'The cartoon manual', 'Tiger 131', 'Tiger or Sherman?'];
// pick the camera segment for time t: segs = [[t0, fn(u, dt)], ...]
function segs(t, list) { let k = 0; for (let i = 0; i < list.length; i++) if (t >= list[i][0]) k = i; const a = list[k][0], b = k + 1 < list.length ? list[k + 1][0] : a + 8; return list[k][1](seg(t, a, b), t - a); }
const card = (n, u) => { const a = Math.min(1, u * 4) * Math.min(1, (1 - u) * 4);
  return `<div style="position:absolute;left:70px;top:270px;opacity:${a};transform:translateX(${(1 - easeOut(Math.min(1, u * 3))) * -40}px)">
    <div style="font:600 22px/1 Oswald;letter-spacing:6px;color:#ffcc33">CHAPTER ${n - 1}</div>
    <div style="font:400 78px/1.05 Anton;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.8);margin-top:8px">${TITLES[n].toUpperCase()}</div>
    <div style="width:${120 * easeOut(Math.min(1, u * 2))}px;height:6px;background:#ffcc33;margin-top:14px"></div></div>`; };
function chapter(n, build) {
  return (ctx) => { const sh = build(ctx); const up = sh.update; const t0 = n === 1 ? 0 : LINES.find(l => l[0] === n)[1] - 3.2;
    sh.update = (lt, t) => { const r = up(lt, t) || {}; const u = t - t0;
      if (n > 1 && u < 3.1) r.gfx = (r.gfx || '') + card(n, u / 3.1);
      if (n > 1 && u < 0.35) r.flash = [0, 0, 0, 1 - u / 0.35];
      return r; };
    return sh; };
}
const LBL = (x, y, big, text, c = '#ffcc33', a = 1) => `<div class="tg box" style="left:${x}px;top:${y}px;--c:${c};opacity:${a}">${big ? `<b>${big}</b>` : ''}${text || ''}</div>`;

// ================= 1 COLD OPEN =================
const ch1 = chapter(1, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 14, sun: 1.4, sunDir: [-6, 8, -4] });
  setSky(scene, 0x03060c, 0x0a1422, 0x2a2a35, 0x0b0d10); scene.fog = new THREE.FogExp2(0x161820, 0.012);
  scene.children.forEach(o => { if (o.isHemisphereLight) { o.color.set(0x6f86b0); o.intensity = 0.7; } if (o.isDirectionalLight) o.color.set(0x8aa4ff); });
  { const rim = new THREE.DirectionalLight(0x9ab8ff, 2.2); rim.position.set(-8, 6, -10); scene.add(rim); }
  scene.environmentIntensity = 0.5;
  ground(scene, '#2a2b25', '#3b3a2e', { rep: 60 });
  const key = scene.userData.key; key.shadow.camera.left = key.shadow.camera.bottom = -14; key.shadow.camera.right = key.shadow.camera.top = 14;
  const t = tiger(); scene.add(t); const tur = t.userData.turret;
  const HY = 0.45; t.rotation.y = HY; const fwd = V(Math.cos(HY), 0, -Math.sin(HY));
  const sherPos = V(60, 0, 26); const sh = model('sherman2'); sh.position.copy(sherPos);
  const toT = V(0, 0, 0).sub(sherPos).normalize(); sh.rotation.y = Math.atan2(-toT.z, toT.x); scene.add(sh);
  const aimLocal = Math.atan2(-(sherPos.z), sherPos.x) - HY;   // turret angle (local) that points at the Sherman
  const sm = smoke(scene, [-9, 0, 2], { n: 46, r: 6, h: 3.5, size: 7, color: 0x5a5a62, op: 0.55 });
  const burn = []; for (let i = 0; i < 8; i++) { const f = flare(scene, sherPos.clone().add(V((i % 3 - 1) * 0.45, 2.3 + (i % 2) * 0.5, (i % 4 - 1.5) * 0.3)).toArray(), i % 2 ? 0xff7020 : 0xffb040, 1.4, i === 0 ? 40 : 0); burn.push(f); }
  const col = smoke(scene, sherPos.clone().setY(2).toArray(), { n: 26, r: 1.2, h: 2, size: 4, color: 0x1e1c1a, op: 0.7, seed: 21 });
  const fireL = new THREE.PointLight(0xff7a30, 60, 30, 1.6); fireL.position.set(-6, 2.5, 7); scene.add(fireL);
  const sMuz = muzzle(scene, sherPos.clone().addScaledVector(toT, 3.4).setY(2.0), toT, 0.6);
  const hitP = V(3.15, 1.35, 0.45).applyAxisAngle(V(0, 1, 0), HY);
  const spk = sparkBurst(scene, hitP, [toT.x * -1 + 0.4, 0.5, -toT.z * -1 + 0.6]);
  const tMuz = muzzle(scene, V(0, 0, 0), V(1, 0, 0), 1.0);
  const kill = boom(scene, sherPos.clone(), 1.6);
  const trc = tracer(scene, sherPos.clone().addScaledVector(toT, 3.4).setY(2.0), hitP.clone(), 0xffe0a0, 8);
  const FIRE_S = T(1) - 0.75, HIT = T(1) + 0.3, TURN0 = T(2), TURN1 = E(2) + 0.2, FIRE_T = E(3) + 0.25;
  const c = cam(W, H, 30);
  const tigerAt = tt => { const x = lerp(-9, 0, easeOut(seg(tt, 0, 13))); return fwd.clone().multiplyScalar(x); };
  // teaser (0-2.9 s): the Sherman's shell in slow motion, frozen just before it hits
  const shA = sherPos.clone().addScaledVector(toT, 3.4).setY(2.0), shD = hitP.clone().sub(shA), shL = shD.length(); shD.normalize();
  const tShell = model('shell'); tShell.scale.setScalar(1.5); tShell.quaternion.setFromUnitVectors(V(1, 0, 0), shD); scene.add(tShell);
  const tGlow = flare(scene, [0, 0, 0], 0xffb060, 0.9, 6); const TZ = 2.9;
  const gunTip = () => { tur.updateMatrixWorld(true); return V(5.45, 2.33, 0.04).applyMatrix4(t.matrixWorld); };
  return { scene, camera: c, update(lt, tt) {
    const P = tigerAt(tt); t.position.copy(P);
    tur.rotation.y = lerp(0, aimLocal, ease(seg(tt, TURN0, TURN1)));
    const rec = tt > FIRE_T ? Math.exp(-(tt - FIRE_T) * 5) * 0.35 * (tt - FIRE_T < 1.5 ? 1 : 0) : 0;      // recoil rock
    t.rotation.z = -rec * 0.05;
    sm.children.forEach((p, i) => { p.position.y = p.userData.base.y + tt * 0.08 * (0.5 + p.userData.k); p.position.x = p.userData.base.x + tt * 0.05; });
    sMuz.set(tt > FIRE_S && tt < FIRE_S + 0.18 ? 1 - (tt - FIRE_S) / 0.18 : 0);
    trc.set(seg(tt, FIRE_S, HIT));
    { const on = tt < TZ; tShell.visible = tGlow.visible = on; if (tGlow.userData.light) tGlow.userData.light.intensity = on ? 6 : 0;
      if (on) { const k = lerp(0.925, 0.968, easeOut(Math.min(1, tt / 2.3))); const pp = shA.clone().addScaledVector(shD, shL * k); tShell.position.copy(pp); tGlow.position.copy(pp).addScaledVector(shD, -0.6); } }
    spk.set(tt - HIT);
    const tip = gunTip(); const dir = tip.clone().sub(V(0, 2.33, 0).applyMatrix4(t.matrixWorld)).setY(0).normalize();
    tMuz.g.position.copy(tip); tMuz.set(tt > FIRE_T && tt < FIRE_T + 0.22 ? 1 - (tt - FIRE_T) / 0.22 : 0);
    tMuz.g.children.forEach((p, i) => { if (p.isSprite) p.position.copy(dir).multiplyScalar(i === 0 ? 0.9 : 0.3); });
    kill.set(tt - FIRE_T - 0.1);
    fireL.intensity = 16 + Math.sin(tt * 13) * 6 + Math.sin(tt * 29) * 4;
    sm.visible = tt > TZ && tt < TURN0 + 1;
    const burning = tt > FIRE_T + 0.6; burn.forEach((f, i) => { f.visible = burning; f.scale.setScalar(1.2 + 0.5 * Math.sin(tt * (9 + i) + i)); if (f.userData.light) f.userData.light.intensity = burning ? 35 + 10 * Math.sin(tt * 17) : 0; });
    col.visible = burning; col.children.forEach(p => { const k = ((tt * 0.25 + p.userData.k) % 1); p.position.y = 2 + k * 9; p.position.x = p.userData.base.x + k * 3; p.scale.setScalar(2 + k * 6); p.material.opacity = 0.7 * (1 - k); });
    let bloom = 0.55, gfx = '';
    segs(tt, [
      [0, u => { c.fov = 34; const pr = V(-shD.z, 0, shD.x); look(c, hitP.clone().addScaledVector(pr, 7.0 - u * 0.6).addScaledVector(shD, -1.6).add(V(0, 0.6, 0)), hitP.clone().addScaledVector(shD, -1.2)); }],
      [TZ, u => look(c, V(13 - u * 2.5, 0.7, 10 - u * 1.5), P.clone().setY(1.5))],
      [T(0) + 1.6, u => { c.fov = 26; const perp = V(-toT.z, 0, toT.x); look(c, sherPos.clone().addScaledVector(toT, -7.5 + u).addScaledVector(perp, 3.2).setY(2.3), sherPos.clone().addScaledVector(toT, 30).setY(1.2)); }],
      [HIT - 0.25, u => { c.fov = 30; look(c, P.clone().add(V(10.5 - u, 1.5, 6.0).applyAxisAngle(V(0, 1, 0), HY)), P.clone().add(V(1.6, 1.4, 0.3).applyAxisAngle(V(0, 1, 0), HY))); }],
      [TURN0, u => { c.fov = 34; look(c, P.clone().add(V(8.5, 1.0, -4.5 + u * 1.5).applyAxisAngle(V(0, 1, 0), HY)), P.clone().add(V(0, 2.0, 0))); }],
      [T(3), u => { c.fov = 6.5 - u * 1.5; look(c, sherPos.clone().addScaledVector(toT, 0.6).setY(2.9), P.clone().setY(1.6)); }],
      [FIRE_T - 0.5, u => { c.fov = 21; const d = sherPos.clone().sub(P).setY(0).normalize(), pp = V(-d.z, 0, d.x); look(c, P.clone().addScaledVector(d, -11 - u).addScaledVector(pp, -2.0).setY(4.2), sherPos.clone().setY(1.5)); }],
      [FIRE_T + 3.2, u => { c.fov = 32; const pp = V(-toT.z, 0, toT.x); look(c, sherPos.clone().addScaledVector(toT, -6.5 + u * 1.5).addScaledVector(pp, 4.5).setY(1.6), sherPos.clone().addScaledVector(toT, 6).setY(1.8)); }],
      [T(5) - 0.3, u => { c.fov = 30; const a = -1.0 + u * 0.8; look(c, P.clone().add(V(Math.cos(a) * 11, 2.2 + u, Math.sin(a) * 11)), P.clone().setY(1.4)); }],
      [E(5) + 0.4, u => { c.fov = 30; look(c, P.clone().add(V(11 - u * 2, 0.6 + u * 2.4, 6)), P.clone().setY(1.6 + u * 0.4)); }],
    ]);
    shake(c, tt, FIRE_T, 0.25, 1.0); shake(c, tt, HIT, 0.06, 0.5);
    if (tt < TZ) { const a = 1 - seg(tt, TZ - 0.25, TZ); gfx += `<div style="position:absolute;left:0;right:0;top:56px;text-align:center;opacity:${a};font:400 78px/1 Anton;color:#fff;text-shadow:0 4px 18px #000,0 0 3px #000">WATCH THIS SHELL</div>`; }
    if (tt > T(5) && tt < E(5) + 0.3) { const a = seg(tt, T(5), T(5) + 0.4); gfx += LBL(70, 70, '57 TONNES', 'of steel', '#ffcc33', a) + LBL(70, 160, '1,347', 'ever built', '#ff3b30', seg(tt, T(5) + 2.6, T(5) + 3.0)); }
    if (tt > E(5) + 0.4) { const u = seg(tt, E(5) + 0.4, E(5) + 1.4); gfx += `<div style="position:absolute;left:0;right:0;top:250px;text-align:center;opacity:${u};transform:scale(${1.15 - 0.15 * easeOut(u)})">
      <div style="font:600 26px/1 Oswald;letter-spacing:10px;color:#ffcc33">HOW THE</div><div style="font:400 120px/1 Anton;color:#fff;text-shadow:0 6px 30px #000">TIGER TANK</div><div style="font:600 34px/1.3 Oswald;letter-spacing:12px;color:#fff">ACTUALLY WORKED</div></div>`; }
    if (tt > FIRE_T && tt < FIRE_T + 0.12) bloom = 1.6;
    return { exposure: 1.35, bloom, gfx, flash: tt > FIRE_T && tt < FIRE_T + 0.1 ? [255, 220, 170, 0.35] : null };
  } };
});

// ================= 2 WHY IT WAS BUILT =================
const ch2 = chapter(2, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 16, sun: 1.2, sunDir: [-4, 7, 6] });
  setSky(scene, 0x7d8896, 0xa7b0bb, 0xd6dbe0, 0xdfe3e8); scene.fog = new THREE.FogExp2(0xcfd5dc, 0.012);
  const snowG = ground(scene, '#e9edf1', '#c9d0d8', { rep: 40 });
  const kv = model('kv1'); kv.rotation.y = 0.5; scene.add(kv);
  const t34 = model('t34'); t34.rotation.y = 0.35; scene.add(t34);
  const spray = smoke(scene, [0, 0, 0], { n: 14, r: 1.6, h: 1.0, size: 2.6, color: 0xf2f4f7, op: 0.5, seed: 5 });
  const flakes = snowfall(scene, [3, 0, 3], { n: 3500, r: 18, h: 10, size: 0.05 });
  const HY = 0.5, kvF = V(Math.cos(HY), 0, -Math.sin(HY));
  const hits = [T(8) + 1.4, T(8) + 2.6, T(8) + 3.7].map((h, i) => ({ h, b: sparkBurst(scene, V(3.2, 1.2 + i * 0.3, 0.7 - i * 0.6).applyAxisAngle(V(0, 1, 0), HY).add(V(-2, 0, 0)), [0.8, 0.4, 1.0], { seed: 4 + i, n: 120, len: 2.6 }) }));
  // drawing-board set (lines 11-12): Tiger blueprint on blue paper, Porsche petrol-electric diagram as 2D overlay
  const bp = new THREE.Group(); scene.add(bp); bp.position.set(0, 0, 200);
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(120, 70), new THREE.MeshBasicMaterial({ map: noiseTex('#16406e', '#1b4c80', { rep: 2 }) })); paper.position.set(0, 1, -3); bp.add(paper);
  const bt = tiger(); bt.traverse(m => { if (m.isMesh) { m.material = new THREE.MeshBasicMaterial({ color: 0x16406e, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 }); m.add(new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 35), new THREE.LineBasicMaterial({ color: 0xdfefff, transparent: true }))); } });
  bt.rotation.y = -Math.PI / 2 + 0.0; bp.add(bt);
  const gridL = new THREE.GridHelper(40, 40, 0x6f9ccc, 0x3d6c9e); gridL.rotation.x = Math.PI / 2; gridL.position.set(0, 1, -2.9); bp.add(gridL);
  // 1942: summer field, the first Tigers roll out
  const sf = new THREE.Group(); scene.add(sf); sf.position.set(0, 0, -300);
  const sumG = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ map: noiseTex('#6b7a3a', '#55602c', { rep: 40 }), roughness: 1 })); sumG.rotation.x = -Math.PI / 2; sumG.position.y = 0.01; sumG.receiveShadow = true; sf.add(sumG);
  const tg1 = tiger(), tg2 = tiger(); sf.add(tg1, tg2); tg2.position.set(-12, 0, -6);
  const dust = smoke(scene, [0, 0, -300], { n: 18, r: 2, h: 1, size: 3, color: 0xb0a080, op: 0.4, seed: 9 });
  const c = cam(W, H, 30);
  return { scene, camera: c, update(lt, tt) {
    const summer = tt > T(13) - 0.1, board = tt > T(11) - 0.1 && !summer;
    // T-34 races across behind the KV-1
    const tx = lerp(-30, 20, seg(tt, T(9) - 1, E(9) + 2)); t34.position.set(tx, 0, -6); t34.rotation.y = 0.0; t34.position.y = Math.sin(tt * 9) * 0.02;
    spray.position.set(tx - 4, 0, -6); spray.children.forEach(p => { p.position.x = p.userData.base.x - ((tt * 3 + p.userData.k * 4) % 4); });
    kv.position.set(-2, 0, 0);
    hits.forEach(h => h.b.set(tt - h.h));
    flakes.position.y = -((tt * 0.6) % 3);
    // summer: Tigers roll forward
    const sx = lerp(-12, 0, seg(tt, T(13) - 0.5, E(13) + 3)); tg1.position.x = sx; tg2.position.x = sx - 12;
    dust.position.set(sx - 4.5, 0, 0); dust.children.forEach(p => { p.position.x = p.userData.base.x - ((tt * 2 + p.userData.k * 3) % 3); });
    scene.fog.density = summer ? 0.006 : board ? 0 : 0.012; flakes.visible = !summer && !board; snowG.visible = !board && !summer;
    if (summer) { setSky(scene, 0x3f7fc0, 0x8ab6dd, 0xe6dcc0, 0xc8b890); scene.userData.key.color.set(0xfff0d8); scene.userData.key.intensity = 2.4; scene.fog.color.set(0xdcd2b4); }
    else { setSky(scene, 0x7d8896, 0xa7b0bb, 0xd6dbe0, 0xdfe3e8); scene.userData.key.color.set(0xfff3e6); scene.userData.key.intensity = 1.2; scene.fog.color.set(0xcfd5dc); }
    const kp = kv.position; let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(12 - u * 2, 1.2, 10 + u), V(-1, 1.2, -1)); }],
      [T(7) + 3.5, u => { c.fov = 26; look(c, kp.clone().add(V(9 - u, 1.0, 5.5)), kp.clone().add(V(1.5, 1.4, 0))); }],
      [T(8), u => { c.fov = 36; look(c, kp.clone().add(V(7.5, 0.6, 3.5 - u)), kp.clone().add(V(2.0, 1.5, 0.3))); }],
      [T(9), u => { c.fov = 30; look(c, V(lerp(-14, 6, u), 1.0, 6), V(tx, 1.2, -6)); }],
      [T(10), u => { c.fov = 32; look(c, kp.clone().add(V(-6 - u * 2, 3 + u, 8)), kp.clone().add(V(0, 1.2, 0))); }],
      [T(11), u => { c.fov = 30; const b = V(0, 0, 200); look(c, b.clone().add(V(-4 + u * 3, 5.5 - u, 10)), b.clone().add(V(0, 1.2, 0))); }],
      [T(13), u => { c.fov = 30; const b = V(0, 0, -300); look(c, b.clone().add(V(9 + u * 2, 1.0, 11)), b.clone().add(V(sx, 1.5, 0))); }],
    ]);
    if (tt > T(7) && tt < T(8)) gfx += LBL(70, 70, '1941', 'Germany invades the Soviet Union', '#d33', seg(tt, T(7), T(7) + 0.4));
    if (tt > T(8) && tt < T(9)) gfx += LBL(70, 70, 'KV-1', 'shells bounce off', '#d33', seg(tt, T(8), T(8) + 0.3));
    if (tt > T(9) && tt < T(10)) gfx += LBL(70, 70, 'T-34', 'fast, sloped, tough', '#d33', seg(tt, T(9), T(9) + 0.3));
    if (board) { const u1 = seg(tt, T(11), T(11) + 0.5), u2 = seg(tt, T(12), T(12) + 0.5), win = seg(tt, T(13) - 0.6, T(13) - 0.2);
      gfx += `<div style="position:absolute;left:70px;top:60px;opacity:${u1}">${LBL(0, 0, 'HENSCHEL', 'simple, mechanical drive', '#ffcc33')}</div>`;
      gfx += `<div style="position:absolute;right:70px;top:60px;width:360px;opacity:${u2};background:rgba(10,14,20,.8);border-left:5px solid #7fd4ff;padding:10px 14px;font:600 20px Oswald;color:#fff">
        <div style="font:400 34px Anton">PORSCHE</div>PETROL ENGINE <span style="color:#ffcc33">&rarr;</span> GENERATOR <span style="color:#ffcc33">&rarr;</span> ELECTRIC MOTORS<div style="color:#9ab">complicated</div></div>`; }
    if (summer) gfx += LBL(70, 70, '1942', 'the first Tigers go into battle', '#ffcc33', seg(tt, T(13) + 1.5, T(13) + 1.9));
    return { exposure: summer ? 1.0 : board ? 1.0 : 0.95, bloom: board ? 0.3 : 0.5, gfx };
  } };
});

// ================= 3 THE ARMOUR =================
const ch3 = chapter(3, ({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); const gr = grid(scene);
  const t = tiger(); scene.add(t);
  const xm = xrayMat(0x58b6ff, 0.35, 0.04), am = armourMat({ mantletX: 1.05 });
  const metal = []; t.traverse(m => { if (m.isMesh) metal.push([m, m.material]); });
  // shells that fly in and glance off the front
  const shells = [0, 1, 2, 3].map(i => { const s = model('shell'); s.scale.setScalar(0.9); scene.add(s); return s; });
  const bursts = [0, 1, 2, 3].map(i => sparkBurst(scene, V(3.1, 1.25 + (i % 2) * 0.3, -0.6 + i * 0.4), [1, 0.5, (i - 1.5) * 0.5], { seed: 3 + i, n: 130, len: 2.8 }));
  const SH = [E(21) - 5.6, E(21) - 4.2, T(22) - 0.2, T(22) + 1.3];
  const c = cam(W, H, 32);
  return { scene, camera: c, update(lt, tt) {
    const mode = tt < T(16) ? 'real' : tt < T(17) - 0.3 ? 'xray' : 'armour';
    metal.forEach(([m, orig]) => { m.material = mode === 'real' ? orig : mode === 'xray' ? xm : am; });
    shells.forEach((s, i) => { const a = tt - SH[i]; const dir = V(-1, 0, 0.15 * (i - 1.5)).normalize(); const hit = V(3.15, 1.3 + (i % 2) * 0.3, -0.6 + i * 0.4);
      if (a < -0.6 || a > 0.9) { s.visible = false; return; } s.visible = true;
      if (a < 0) { s.position.copy(hit).addScaledVector(dir, a * 30); s.rotation.set(0, Math.atan2(dir.z, -dir.x) + Math.PI, 0); }
      else { const out = V(0.7, 0.55, (i - 1.5) * 0.6).normalize(); s.position.copy(hit).addScaledVector(out, a * 18); s.rotation.set(a * 20, a * 9, a * 14); } });
    bursts.forEach((b, i) => b.set(tt - SH[i]));
    let gfx = '';
    const orb = (a0, a1, r, h, u, tgt = V(0, 1.4, 0)) => { const a = lerp(a0, a1, u); look(c, V(Math.cos(a) * r, h, Math.sin(a) * r), tgt); };
    segs(tt, [
      [0, u => orb(-0.9, -0.5, 11, 2.2, u)],
      [T(15), u => orb(-1.6, -1.2, 10, 6, u)],
      [T(16), u => orb(0.3, 0.8, 11, 3.5, u)],
      [T(17), u => { c.fov = 30; look(c, V(8.5 - u, 1.6, 2.5), V(2.8, 1.4, 0)); }],
      [T(18), u => { c.fov = 30; look(c, V(lerp(-3, 1, u), 1.6, 9), V(0, 1.4, -1.6)); }],
      [T(19), u => { c.fov = 32; look(c, V(-7 + u, 9.5, 6), V(-0.3, 1.7, 0)); }],
      [T(20), u => { c.fov = 26; look(c, V(7, 3.2 - u * 0.5, -4 + u * 2), V(1.3, 2.3, 0)); }],
      [T(21), u => { c.fov = 32; orb(-0.95, -0.6, 12, 2.0, u, V(1, 1.3, 0)); }],
      [T(22), u => { c.fov = 26; look(c, V(9, 1.2, -5.5 + u), V(2.8, 1.4, -0.2)); }],
    ]);
    c.updateMatrixWorld(true);
    const showTag = (i, at, x, y, big, txt, col) => tt > T(i) ? tags([{ at, x, y, big, text: txt, c: col }], c, W, H).replace('<svg', `<svg style="opacity:${seg(tt, T(i), T(i) + 0.3)}"`) : '';
    if (tt > T(17) && tt < T(21)) {
      const k = tt < T(18) ? 17 : tt < T(19) ? 18 : tt < T(20) ? 19 : 20;
      if (k === 17) gfx += showTag(17, [3.1, 1.45, -0.4], 900, 140, '100 MM', 'front plate', '#ff3b30');
      if (k === 18) gfx += showTag(18, [0, 1.45, -1.8], 880, 120, '80 MM', 'sides', '#ff9500');
      if (k === 19) gfx += showTag(19, [-1.2, 1.79, 0.4], 900, 120, '25 MM', 'roof', '#34c759');
      if (k === 20) gfx += showTag(20, [1.25, 2.4, -0.3], 900, 110, '200 MM', 'gun mantlet', '#ff2d55'); }
    if (tt > T(15) && tt < T(16)) gfx += LBL(70, 70, 'NOT SLOPED', 'flat, upright plates', '#ff9500', seg(tt, T(15) + 2.4, T(15) + 2.8));
    if (tt > T(16) && tt < T(17)) gfx += LBL(70, 70, 'A STEEL BOX', 'too thick to break', '#ffcc33', seg(tt, T(16) + 0.3, T(16) + 0.7));
    return { exposure: 1.0, bloom: mode === 'real' ? 0.4 : 0.8, gfx };
  } };
});

// ================= 4 THE 88 =================
const ch4 = chapter(4, ({ makeStage, W, H }) => {
  // set A (studio): Tiger + floating shell + flak 88 ghost; set B (far, x+2000): field with Sherman for the sight + side shot
  const scene = darkStudio(makeStage); grid(scene, 0x2a2016);
  const t = tiger(); scene.add(t); const tur = t.userData.turret;
  const sh = model('shell'); sh.scale.setScalar(2.2); sh.position.set(0, 1.6, 4.5); scene.add(sh);
  // simple Flak 88 (procedural): long barrel on a cruciform platform, X-ray yellow
  const flak = new THREE.Group(); const fm = xrayMat(0xffcc33, 0.6, 0.12);
  const add = (geo, x, y, z, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(geo, fm); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); flak.add(m); };
  add(new THREE.BoxGeometry(6, 0.18, 0.4), 0, 0.3, 0); add(new THREE.BoxGeometry(0.4, 0.18, 6), 0, 0.3, 0);
  add(new THREE.CylinderGeometry(0.5, 0.6, 0.9, 20), 0, 0.8, 0); add(new THREE.BoxGeometry(1.4, 0.7, 0.8), 0, 1.4, 0);
  add(new THREE.CylinderGeometry(0.07, 0.1, 5, 14), 2.0, 2.9, 0, 0, 0, -1.0); add(new THREE.CylinderGeometry(0.15, 0.15, 1.4, 14), 0.4, 1.8, 0, 0, 0, -1.0);
  flak.position.set(-12, 0, 0); scene.add(flak);
  const plane = new THREE.Group(); const pm = xrayMat(0x9fd4ff, 0.7, 0.2);
  [[new THREE.BoxGeometry(3, 0.25, 0.25), 0, 0, 0], [new THREE.BoxGeometry(0.4, 0.05, 4), 0.3, 0, 0], [new THREE.BoxGeometry(0.3, 0.05, 1.4), -1.3, 0, 0]].forEach(([g, x]) => { const m = new THREE.Mesh(g, pm); m.position.x = x; plane.add(m); });
  plane.position.set(-6, 14, -6); scene.add(plane);
  // field set far away
  const F = V(2000, 0, 0); const field = new THREE.Group(); field.position.copy(F); scene.add(field);
  const fg = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ map: noiseTex('#8a8150', '#6d6a3c', { rep: 400 }), roughness: 1 })); fg.rotation.x = -Math.PI / 2; fg.receiveShadow = true; field.add(fg);
  const sher = model('sherman2'); sher.position.set(900, 0, 0); sher.rotation.y = Math.PI + 0.5; field.add(sher);
  const ft = tiger(); field.add(ft);
  const sun = new THREE.DirectionalLight(0xfff0d8, 0); sun.position.set(-5, 7, 3); field.add(sun);
  const kill = boom(scene, F.clone().add(V(900, 0, 0)), 1.6);
  const trace = tracer(scene, F.clone().add(V(5.5, 2.33, 0)), F.clone().add(V(900, 1.4, 0)), 0xffe0a0, 60);
  const ftMuz = muzzle(scene, F.clone().add(V(5.5, 2.33, 0)), V(1, 0, 0), 1.0);
  const FIRE = T(27) + 4.2, IMP = FIRE + 1.2;
  // loader: X-ray turret close-up with a shell sliding into the breech
  const ld = seated(0xff9dd6); ld.position.set(-0.4, 0.95, 0.6); ld.rotation.y = Math.PI / 2; scene.add(ld); ld.visible = false;
  const round = model('shell'); scene.add(round); round.visible = false;
  const xm = xrayMat(0x58b6ff, 0.3, 0.03); const metal = []; t.traverse(m => { if (m.isMesh) metal.push([m, m.material]); });
  const c = cam(W, H, 30); c.far = 4000;
  const fly = model('shell'); scene.add(fly);
  return { scene, camera: c, update(lt, tt) {
    flak.visible = plane.visible = tt > T(25) - 0.1 && tt < T(26);
    const inField = tt > T(26) && tt < T(28) || tt > T(29);
    const xr = tt > T(28) && tt < T(29);
    metal.forEach(([m, o]) => m.material = xr ? xm : o); ld.visible = round.visible = xr;
    if (xr) { const u = ease(seg(tt, T(28) + 0.8, T(28) + 3.2)); round.position.set(lerp(-1.4, 0.4, u), 2.3, 0.35); round.rotation.set(0, 0, 0); }
    sh.rotation.y = tt * 0.6; sh.rotation.z = Math.PI / 2;
    plane.position.x = -20 + ((tt * 6) % 30);
    scene.userData.sky.visible = true; sun.intensity = inField ? 2.4 : 0;
    if (inField) { setSky(scene, 0x5d86b5, 0x9cbad8, 0xe8dcc0, 0xd8c8a0); scene.fog = new THREE.FogExp2(0xd8ccb0, 0.0004); scene.environmentIntensity = 0.8; scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.7; }); }
    else { setSky(scene, 0x05080d, 0x05080d, 0x0f1a26, 0x05080d); scene.fog = null; scene.environmentIntensity = 0.25; scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.15; }); }
    ftMuz.set(tt > FIRE && tt < FIRE + 0.2 ? 1 - (tt - FIRE) / 0.2 : 0); trace.set(seg(tt, FIRE, IMP)); kill.set(tt - IMP);
    let gfx = '', sight = false; fly.visible = false;
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(9 + u, 2.2, 5 - u * 2), V(3.5, 2.2, 0)); }],
      [T(24), u => { c.fov = 26; look(c, V(1.5 - u, 2.2, 8.5), V(0.5, 1.7, 4.5)); }],
      [T(25), u => { c.fov = 30; look(c, V(-12 + 10 - u * 2, 3, 12), V(-10, 3, 0)); }],
      [T(26), u => { c.fov = 30; const x = 20 + u * 700; fly.visible = true; fly.position.copy(F).add(V(x, 2.3 - u * 0.4, 0)); fly.rotation.set(u * 40, 0, 0); look(c, F.clone().add(V(x - 3.2, 2.7, 2.6)), fly.position); }],
      [T(27), u => { sight = true; c.fov = 1.5; look(c, F.clone().add(V(6.5, 2.35, 0)), F.clone().add(V(900, 1.4 + (1 - ease(Math.min(1, u * 1.6))) * 4, (1 - ease(Math.min(1, u * 1.6))) * 10))); }],
      [T(28), u => { c.fov = 34; look(c, V(1.5, 4.8 - u * 0.5, 4.5), V(0, 2.2, 0.3)); }],
      [T(29), u => { c.fov = 24; look(c, F.clone().add(V(-6, 1.6 + u, 7 + u * 2)), F.clone().add(V(4, 2, 0))); }],
    ]);
    if (sight) { const k = FIRE < tt && tt < FIRE + 0.25 ? 1 : 0;
      let ret = ''; for (let i = -3; i <= 3; i++) { const x = 640 + i * 70, h = i === 0 ? 46 : 26; ret += `<path d="M${x - 14} ${360 + h} L${x} 360 L${x + 14} ${360 + h}" fill="none" stroke="#111" stroke-width="3"/>`; }
      gfx += `<svg class="ld" viewBox="0 0 1280 720"><defs><mask id="m"><rect width="1280" height="720" fill="#fff"/><circle cx="640" cy="360" r="330" fill="#000"/></mask></defs>${ret}<line x1="640" y1="420" x2="640" y2="690" stroke="#111" stroke-width="3"/><rect width="1280" height="720" fill="#050505" mask="url(#m)"/><circle cx="640" cy="360" r="330" fill="none" stroke="#000" stroke-width="22" opacity=".8"/></svg>
        <div class="tg" style="left:40px;top:40px;font-size:22px;color:#ddd">GUNNER'S SIGHT</div><div class="tg" style="right:40px;top:40px;font-size:22px;color:#ffcc33">RANGE 900 M</div>`; }
    if (tt > T(24) && tt < T(25)) gfx += LBL(70, 70, '8.8 CM KWK 36', 'the Tiger\'s main gun', '#ffcc33', seg(tt, T(24), T(24) + 0.3));
    if (tt > T(25) && tt < T(26)) gfx += LBL(70, 70, 'FLAK 88', 'anti-aircraft gun', '#ffcc33', seg(tt, T(25) + 0.3, T(25) + 0.6));
    if (tt > T(26) && tt < T(27)) { const u = seg(tt, T(26), E(26)); gfx += LBL(70, 70, 'FLAT + FAST', 'nearly 2,800 km/h', '#ffcc33', seg(tt, T(26) + 0.3, T(26) + 0.6)); }
    if (xr) gfx += LBL(70, 70, 'LOADER', 'every round by hand', '#ff9dd6', seg(tt, T(28) + 0.3, T(28) + 0.7));
    return { exposure: inField ? 1.0 : 1.0, bloom: 0.6, gfx, dof: !inField && tt > T(24) && tt < T(25) ? { focus: 4.2, aperture: 0.004, maxblur: 0.01 } : null,
      flash: sight && tt > FIRE && tt < FIRE + 0.15 ? [255, 230, 180, 0.6] : null };
  } };
});


// ================= 5 ENGINE + STEERING WHEEL =================
const ch5 = chapter(5, ({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); grid(scene, 0x2a2016);
  const t = tiger(); scene.add(t);
  const xm = xrayMat(0x7fb4ff, 0.28, 0.03); const metal = []; t.traverse(m => { if (m.isMesh) metal.push([m, m.material]); });
  const inner = new THREE.Group(); scene.add(inner);
  const em = toonGlow(0xff8a1c, 0.95); const eng = new THREE.Group(); inner.add(eng);
  const block = new THREE.Mesh(new THREE.BoxGeometry(1.25, 0.5, 0.62), em); block.position.y = 0.3; eng.add(block);
  const pist = []; for (let i = 0; i < 6; i++) for (const sd of [-1, 1]) { const g = new THREE.Group(); g.position.set(-0.5 + i * 0.2, 0.62, sd * 0.2); g.rotation.x = sd * 0.5; const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.3, 14), em); g.add(cyl); eng.add(g); pist.push([cyl, i * 1.1 + (sd > 0 ? 0.5 : 0)]); }
  eng.position.set(-2.3, 0.5, 0);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 4.4, 10), toonGlow(0xffc04d)); shaft.rotation.z = Math.PI / 2; shaft.position.set(0.5, 0.75, 0); inner.add(shaft);
  const pulse = []; for (let i = 0; i < 4; i++) { const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xffe080, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); f.scale.setScalar(0.6); inner.add(f); pulse.push(f); }
  const gb = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.5, 0.9), toonGlow(0xffd23f)); gb.position.set(2.75, 0.8, 0); inner.add(gb);
  const wheelG = new THREE.Group(); wheelG.position.set(2.55, 1.3, -0.5); wheelG.lookAt(V(1.6, 1.75, -0.5)); inner.add(wheelG);
  const wheel = new THREE.Group(); wheelG.add(wheel); const wm = toonGlow(0x4dff88);
  wheel.add(new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.035, 10, 40), wm)); for (let i = 0; i < 3; i++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.03, 0.03), wm); sp.rotation.z = i * Math.PI / 3; wheel.add(sp); }
  const drv = seated(0x9fd4ff); drv.position.set(1.95, 0.45, -0.5); inner.add(drv);
  // driving set far away: dirt road, Tiger at speed
  const D = V(-3000, 0, 0); const road = new THREE.Group(); road.position.copy(D); scene.add(road);
  const rg = new THREE.Mesh(new THREE.PlaneGeometry(4000, 600), new THREE.MeshStandardMaterial({ map: noiseTex('#7d7350', '#5f5838', { rep: 300 }), roughness: 1 })); rg.rotation.x = -Math.PI / 2; rg.receiveShadow = true; road.add(rg);
  const strip = new THREE.Mesh(new THREE.PlaneGeometry(4000, 7), new THREE.MeshStandardMaterial({ map: noiseTex('#a09070', '#857456', { rep: 200, streak: 1 }), roughness: 1 })); strip.rotation.x = -Math.PI / 2; strip.position.y = 0.01; road.add(strip);
  for (let i = 0; i < 60; i++) { const tr = new THREE.Mesh(new THREE.ConeGeometry(1.6, 6, 8), new THREE.MeshStandardMaterial({ color: 0x2f4a24, roughness: 1 })); tr.position.set(-300 + i * 13 + (i % 3) * 3, 3, (i % 2 ? -1 : 1) * (14 + (i * 7) % 10)); road.add(tr); }
  const dt = tiger(); road.add(dt); const dust = smoke(scene, D.toArray(), { n: 24, r: 2, h: 1.2, size: 3.5, color: 0xb8a882, op: 0.45, seed: 12 });
  const sun = new THREE.DirectionalLight(0xfff0d8, 0); sun.position.set(-5, 8, 4); road.add(sun);
  const c = cam(W, H, 30); c.far = 2000;
  return { scene, camera: c, update(lt, tt) {
    const drive = tt > T(37) - 0.1, xr = tt > T(31) - 0.2 && !drive;
    metal.forEach(([m, o]) => m.material = xr ? xm : o); inner.visible = xr;
    pist.forEach(([p, ph]) => p.position.y = Math.sin(tt * 18 + ph) * 0.06);
    pulse.forEach((f, i) => { const k = ((tt * 0.9 + i / 4) % 1); f.position.set(lerp(-1.7, 2.6, k), 0.75, 0); f.visible = tt > T(32); });
    gb.material.emissiveIntensity = tt > T(33) && tt < T(34) ? 0.55 + Math.sin(tt * 10) * 0.15 : 1.4;
    wheel.rotation.z = Math.sin(tt * 1.6) * 1.2;
    // drive scene
    const dx = (tt - T(37)) * 12.5; dt.position.x = dx; dt.position.y = Math.abs(Math.sin(tt * 7)) * 0.02;
    dust.position.set(D.x + dx - 4.8, 0, 0); dust.children.forEach(p => { p.position.x = p.userData.base.x - ((tt * 4 + p.userData.k * 5) % 5); });
    dust.visible = drive; sun.intensity = drive ? 2.4 : 0;
    if (drive) { setSky(scene, 0x4a86c5, 0x8db8df, 0xe7dfc4, 0xc8b890); scene.environmentIntensity = 0.8; scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.7; }); }
    else { setSky(scene, 0x05080d, 0x05080d, 0x0f1a26, 0x05080d); scene.environmentIntensity = 0.25; scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.15; }); }
    let gfx = '';
    const orb = (a0, a1, r, h, u, tgt = V(0, 1.2, 0)) => { const a = lerp(a0, a1, u); look(c, V(Math.cos(a) * r, h, Math.sin(a) * r), tgt); };
    segs(tt, [
      [0, u => { c.fov = 30; orb(0.6, 1.1, 12, 2.0, u); }],
      [T(31), u => { c.fov = 28; look(c, V(-5.5 + u, 3.2, -5), V(-2.3, 0.8, 0)); }],
      [T(31) + 6.5, u => { c.fov = 24; look(c, V(-2.3 + u, 2.4, -3.2), V(-2.3, 0.9, 0)); }],
      [T(32), u => { c.fov = 30; look(c, V(lerp(-4, 4, u), 5.5, -8), V(0.3, 0.8, 0)); }],
      [T(33), u => { c.fov = 26; look(c, V(5.5, 2.6, -3.5 + u), V(2.75, 0.8, 0)); }],
      [T(34), u => { c.fov = 30; look(c, V(6.5, 4.5, -5.5), V(2.0, 1.0, -0.4)); }],
      [T(35), u => { c.fov = 22; look(c, V(3.9 - u * 0.4, 1.9, -1.6), V(2.5, 1.3, -0.5)); }],
      [T(36), u => { c.fov = 30; orb(-0.6, -1.1, 10, 3.5, u, V(1, 1, 0)); }],
      [T(37), u => { c.fov = 30; const x = D.x + (tt - T(37)) * 12.5; look(c, V(x + 4, 1.6, 10 - u * 2), V(x, 1.5, 0)); }],
      [T(37) + 4.5, u => { c.fov = 26; const x = D.x + (tt - T(37)) * 12.5; look(c, V(x + 14, 0.9, -5), V(x + 2, 1.6, 0)); }],
    ]);
    if (xr && tt < T(32)) { const hp = tt > T(31) + 6.5 ? 700 : 650; gfx += LBL(70, 70, 'MAYBACH V12', 'petrol engine', '#ff8a1c', seg(tt, T(31), T(31) + 0.4)) + LBL(70, 160, hp + ' HP', hp === 700 ? 'from tank no. 251' : 'early Tigers', '#ffcc33', seg(tt, T(31) + 2.2, T(31) + 2.6)); }
    if (tt > T(32) && tt < T(33)) gfx += LBL(70, 70, 'POWER', 'engine at the back, gearbox at the front', '#ffc04d', seg(tt, T(32), T(32) + 0.4));
    if (tt > T(33) && tt < T(34)) gfx += LBL(70, 70, '8 FORWARD', '4 reverse, semi-automatic', '#ffd23f', seg(tt, T(33), T(33) + 0.4));
    if (tt > T(34) && tt < T(35)) gfx += LBL(70, 70, 'NO LEVERS', 'most tanks were steered with two big levers', '#ff3b30', seg(tt, T(34) + 0.4, T(34) + 0.8));
    if (tt > T(35) && tt < T(37)) gfx += LBL(70, 70, 'A STEERING WHEEL', 'like a car', '#4dff88', seg(tt, T(35), T(35) + 0.3));
    if (drive) { const sp = tt < T(37) + 5.0 ? Math.round(45 * easeOut(seg(tt, T(37) + 0.3, T(37) + 3.2))) : Math.round(lerp(45, 38, ease(seg(tt, T(37) + 5.2, T(37) + 6.4))));
      const late = tt > T(37) + 5.0; gfx += `<div style="position:absolute;right:70px;bottom:120px;text-align:right;background:rgba(10,14,20,.75);padding:12px 20px;border-right:6px solid ${late ? '#ff3b30' : '#ffcc33'}">
        <div style="font:400 92px/1 Anton;color:#fff">${sp}<span style="font-size:36px"> KM/H</span></div><div style="font:600 20px Oswald;color:#ccd;letter-spacing:2px">${late ? 'LIMITED FROM NOV 1943' : 'TOP SPEED ON A ROAD'}</div></div>`; }
    return { exposure: 1.0, bloom: xr ? (tt > T(33) && tt < T(34) ? 0.35 : 0.9) : 0.45, gfx };
  } };
});

// ================= 6 WHEELS + TWO SETS OF TRACKS =================
const ch6 = chapter(6, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 12, sun: 2.0, sunDir: [-4, 8, 5] });
  setSky(scene, 0x6f8fb0, 0xa9bccf, 0xe2e2da, 0xb9b39c); scene.fog = new THREE.FogExp2(0xd3d2c8, 0.012);
  const gnd = ground(scene, '#6e6656', '#57503f', { rep: 50 });
  const wood = new THREE.MeshStandardMaterial({ map: noiseTex('#5a4632', '#3d2e20', { rep: 1, streak: 1 }), roughness: 0.9 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x55575a, metalness: 0.8, roughness: 0.35 });
  const R0 = V(0, 0, 60);   // railway set
  const rail = new THREE.Group(); rail.position.copy(R0); scene.add(rail);
  for (let x = -40; x < 40; x += 0.65) { const sl = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.14, 2.6), wood); sl.position.set(x, 0.07, 0); sl.receiveShadow = true; rail.add(sl); }
  for (const z of [-0.72, 0.72]) { const r = new THREE.Mesh(new THREE.BoxGeometry(80, 0.15, 0.08), steel); r.position.set(0, 0.2, z); rail.add(r); }
  const car = new THREE.Group(); const deck = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.25, 3.0), wood); deck.position.y = 1.05; deck.castShadow = deck.receiveShadow = true; car.add(deck);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.4, 2.2), new THREE.MeshStandardMaterial({ color: 0x2b2a28, roughness: 0.7 })); frame.position.y = 0.75; car.add(frame);
  for (const x of [-3.4, -2.4, 2.4, 3.4]) for (const z of [-0.72, 0.72]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.12, 24), steel); w.rotation.x = Math.PI / 2; w.position.set(x, 0.65, z); car.add(w); }
  rail.add(car); const rt = tiger(); rt.position.y = 1.18; rail.add(rt);
  // rail-limit planes (3.15 m) in translucent red
  const lim = []; for (const z of [-1.575, 1.575]) { const pl = new THREE.Mesh(new THREE.PlaneGeometry(14, 5.5), new THREE.MeshBasicMaterial({ color: 0xff3030, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false })); pl.position.set(0, 2.75, z); rail.add(pl); lim.push(pl);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(pl.geometry), new THREE.LineBasicMaterial({ color: 0xff5050 })); pl.add(edge); }
  const t = tiger(); scene.add(t);
  const snowF = snowfall(scene, [0, 0, 0], { n: 2500, r: 14, h: 8, size: 0.05 });
  // frost: white clumps packed between the wheels
  const frost = new THREE.Group(); scene.add(frost); let sd = 3; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const fm = new THREE.MeshStandardMaterial({ color: 0xdfe6ee, roughness: 0.7 }); for (let i = 0; i < 260; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.035 + rn() * 0.05, 1), fm); m.position.set(-2.8 + rn() * 5.6, 0.15 + rn() * 0.75, (rn() < 0.5 ? -1 : 1) * (1.5 + rn() * 0.3)); m.userData.sy = 0.5 + rn() * 0.4; frost.add(m); }
  const c = cam(W, H, 30);
  return { scene, camera: c, update(lt, tt) {
    const onRail = tt > T(42) - 0.1; const winter = tt > T(40) && tt < T(41);
    frost.visible = false; snowF.visible = winter; gnd.material.color.set(winter ? 0xdfe6ee : 0xffffff); frost.children.forEach((m, i) => { const k = easeOut(seg(tt, T(40) + (i % 40) * 0.04, T(40) + 1 + (i % 40) * 0.04)); m.scale.set(k, k * m.userData.sy, k); });
    if (winter) { setSky(scene, 0x8f9aa8, 0xb8c2cc, 0xe0e6ec, 0xd8dee6); scene.fog.color.set(0xdfe5ea); } else { setSky(scene, 0x6f8fb0, 0xa9bccf, 0xe2e2da, 0xb9b39c); scene.fog.color.set(0xd3d2c8); }
    lim.forEach(p => p.visible = tt > T(43) && tt < T(44));
    if (!onRail) t.position.x = lerp(-1.5, 1.5, seg(tt, T(38) - 3, T(40)));
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(lerp(-4, 3, u), 0.7, 6.5), V(lerp(-3, 2, u), 0.6, 1.6)); }],
      [T(38) + 2.2, u => { c.fov = 24; look(c, V(1 + u, 1.0, 5.2), V(0, 0.6, 1.6)); }],
      [T(39), u => { c.fov = 30; look(c, V(0, 1.2 + u, 10.5), V(0, 0.9, 0)); }],
      [T(40), u => { c.fov = 26; look(c, V(-1 - u, 0.6, 4.8), V(0.5, 0.6, 1.6)); }],
      [T(41), u => { c.fov = 40; look(c, V(0, 6, 9), V(0, 0.8, 0)); }],
      [T(42), u => { c.fov = 30; look(c, R0.clone().add(V(-30 + u * 20, 3.5, 22)), R0.clone().add(V(0, 1.8, 0))); }],
      [T(43), u => { c.fov = 34; look(c, R0.clone().add(V(14 - u, 2.4, 0.4)), R0.clone().add(V(0, 2.2, 0))); }],
      [T(44), u => { c.fov = 28; look(c, R0.clone().add(V(1.5, 2.4, 15)), R0.clone().add(V(0, 2.0, 0))); }],
      [T(46), u => { c.fov = 30; look(c, R0.clone().add(V(8 - u * 3, 4.5, 9)), R0.clone().add(V(0, 1.6, 0))); }],
    ]);
    if (tt > T(38) && tt < T(39)) gfx += LBL(70, 70, 'OVERLAPPING WHEELS', 'stacked like plates in a rack', '#ffcc33', seg(tt, T(38), T(38) + 0.4));
    if (tt > T(39) && tt < T(40)) { let ar = ''; for (let i = 0; i < 8; i++) { const x = 300 + i * 90, y = 330 + Math.sin(tt * 3 + i) * 6; ar += `<path d="M${x} ${y} l0 60 m-12 -14 l12 14 l12 -14" stroke="#ffcc33" stroke-width="5" fill="none" opacity="${seg(tt, T(39) + i * 0.08, T(39) + 0.4 + i * 0.08)}"/>`; }
      gfx += `<svg class="ld" viewBox="0 0 1280 720">${ar}</svg>` + LBL(70, 70, 'WEIGHT SPREAD OUT', 'a smoother ride', '#ffcc33'); }
    if (winter) gfx += LBL(70, 70, 'FROZEN SOLID', 'mud and snow packed between the wheels', '#9fd4ff', seg(tt, T(40) + 0.5, T(40) + 0.9));
    if (tt > T(41) && tt < T(42)) { // top-down diagram: 3 rows of interleaved wheels, 1 inner wheel broken, 9 to remove
      let cs = ''; const u = tt - T(41); let k = 0;
      for (let i = 0; i < 8; i++) for (let r = 0; r < 3; r++) { const x = 340 + i * 75 + (r === 1 ? 37 : 0), y = 300 + r * 62; if (r === 1 && i === 7) continue;
        const target = r === 0 && i === 4; const block = !target && Math.abs(x - (340 + 4 * 75)) < 130 && r > 0; let col = '#556';
        if (target) col = '#ff3b30'; else if (block) { k++; if (u > 1 + k * 0.35) col = '#ffcc33'; }
        cs += `<circle cx="${x}" cy="${y}" r="34" fill="${col}" stroke="#222" stroke-width="3" opacity="${block && u > 1 + k * 0.35 ? 0.85 : 1}"/>`; }
      const n = Math.min(9, Math.max(0, Math.floor((u - 1) / 0.35)));
      gfx += `<div style="position:absolute;inset:0;background:rgba(8,10,14,.82)"></div><svg class="ld" viewBox="0 0 1280 720">${cs}</svg>` + LBL(70, 70, 'BROKEN INNER WHEEL', 'reach it by removing the others', '#ff3b30') + LBL(70, 470, n + ' / 9', n >= 9 ? 'up to ten hours of work' : 'wheels off', '#ffcc33'); }
    if (tt > T(43) && tt < T(44)) gfx += LBL(70, 70, '3.55 M TANK', 'rail limit 3.15 m', '#ff3b30', seg(tt, T(43), T(43) + 0.4));
    if (tt > T(45)) { const u = seg(tt, T(45), T(45) + 0.6), u2 = seg(tt, T(45) + 4, T(45) + 4.6);
      gfx += `<div style="position:absolute;right:70px;top:70px;background:rgba(10,14,20,.8);padding:14px 18px;font:600 20px Oswald;color:#fff;letter-spacing:1px">
        <div style="font:400 34px Anton">TWO SETS OF TRACKS</div>
        <div style="margin-top:10px;opacity:${u}"><div style="display:inline-block;width:${72.5 * 3}px;height:22px;background:#ffcc33"></div> BATTLE 72.5 CM</div>
        <div style="margin-top:8px;opacity:${u2}"><div style="display:inline-block;width:${52 * 3}px;height:22px;background:#7fd4ff"></div> TRAIN 52 CM</div></div>`; }
    if (tt > T(46)) gfx += LBL(70, 70, 'SWAP', 'before the train, and back again after', '#ffcc33', seg(tt, T(46) + 0.2, T(46) + 0.6));
    return { exposure: 1.05, bloom: 0.3, gfx };
  } };
});

// ================= 7 UNDERWATER =================
const ch7 = chapter(7, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 14, sun: 1.8, sunDir: [-3, 9, 3] });
  setSky(scene, 0x4f86b8, 0x8fb6d8, 0xdfe6e4, 0x9fb0a0);
  const WL = 4.4;   // water level; river bed at y 0, banks at y 4.2 for x < -14, ramp to the bed between -14 and -6
  const hAt = x => x < -20 ? 6.0 : x < -4 ? lerp(6.0, 0, (x + 20) / 16) : 0;
  const bed = ground(scene, '#4a4a32', '#3a3524', { rep: 40 });
  const bankM = new THREE.MeshStandardMaterial({ map: noiseTex('#5d6a33', '#4a5528', { rep: 20 }), roughness: 1 });
  const bank = new THREE.Mesh(new THREE.BoxGeometry(120, 6.0, 200), bankM); bank.position.set(-80, 3.0, 0); bank.receiveShadow = true; scene.add(bank);
  const ramp = new THREE.Mesh(new THREE.PlaneGeometry(Math.hypot(16, 6.0), 200), bankM); ramp.rotation.x = -Math.PI / 2; ramp.rotation.y = Math.atan2(6.0, 16); ramp.position.set(-12, 3.0, 0); ramp.receiveShadow = true; scene.add(ramp);
  const surf = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), new THREE.MeshStandardMaterial({ color: 0x3f7f86, roughness: 0.15, metalness: 0.2, transparent: true, opacity: 0.72, side: THREE.DoubleSide, depthWrite: false })); surf.rotation.x = -Math.PI / 2; surf.position.set(140 - 8.3, WL, 0); scene.add(surf);
  // wooden bridge across the river
  const brM = new THREE.MeshStandardMaterial({ map: noiseTex('#6a5238', '#4a3824', { rep: 2, streak: 1 }), roughness: 0.9 });
  const br = new THREE.Mesh(new THREE.BoxGeometry(60, 0.4, 3), brM); br.position.set(10, 6.2, -22); scene.add(br);
  for (let x = -14; x < 36; x += 6) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 6.2, 8), brM); p.position.set(x, 3.1, -22); scene.add(p); }
  const t = tiger(); scene.add(t);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 1, 16), new THREE.MeshStandardMaterial({ color: 0x5a5a4a, roughness: 0.6, metalness: 0.4 })); t.add(pipe); pipe.position.set(-2.6, 2.4, -0.3);
  const P = []; let sd = 3; const rn = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 500; i++) P.push((rn() - 0.5) * 3, rn(), (rn() - 0.5) * 2.5);
  const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  const bub = new THREE.Points(bg, new THREE.PointsMaterial({ color: 0xe8ffff, size: 0.07, map: glowTex(), transparent: true, depthWrite: false })); scene.add(bub);
  const shafts = []; for (let i = 0; i < 6; i++) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.8 + i * 0.2, 9), new THREE.MeshBasicMaterial({ color: 0x99ffff, transparent: true, opacity: 0.06, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); sh.rotation.z = 0.25; scene.add(sh); shafts.push([sh, -6 + i * 2.6, -3 + (i % 3)]); }
  const FOGW = new THREE.FogExp2(0x1d5d66, 0.045);
  const c = cam(W, H, 30);
  const xAt = tt => tt < T(49) + 3.5 ? lerp(-36, -22, seg(tt, T(47) - 2, T(49) + 3.5)) : tt < T(50) + 0.6 ? lerp(-22, -3, ease(seg(tt, T(49) + 3.5, T(50) + 0.6))) : lerp(-3, 26, seg(tt, T(50) + 0.6, E(51) + 3));
  return { scene, camera: c, update(lt, tt) {
    const x = xAt(tt), h = hAt(x), h2 = hAt(x + 2.5); t.position.set(x, h, 0); t.rotation.z = Math.atan2(h2 - h, 2.5) * -1 * -1;
    pipe.scale.y = lerp(0.4, 2.6, ease(seg(tt, T(49) + 0.5, T(49) + 3.5))); pipe.position.y = 2.2 + pipe.scale.y / 2;
    const sub = t.position.y + 2.9 < WL;
    bub.visible = sub && tt > T(50) - 1; bub.position.set(x - 2.6, 2.2, -0.3); const pa = bg.attributes.position; for (let i = 0; i < pa.count; i++) pa.setY(i, ((P[i * 3 + 1] + tt * 0.35 + i * 0.013) % 1) * (WL - 2.2)); pa.needsUpdate = true;
    shafts.forEach(([s, ox, oz]) => { s.position.set(x + ox, 2.2, oz); });
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 32; look(c, V(x - 12 + u * 2, 9.5, 12), V(x - 1, 6.0, -5)); }],
      [T(48), u => { c.fov = 34; look(c, V(30, 9, 16), V(10, 5, -18)); }],
      [T(48) + 3.6, u => { c.fov = 30; look(c, V(x + 7, h + 2.6, 7), V(x, h + 1.5, 0)); }],
      [T(49), u => { c.fov = 30; look(c, V(x - 10, h + 5.5, 9), V(x - 1.5, h + 2.6, -0.3)); }],
      [T(50), u => { c.fov = 34; look(c, V(x + 8, 1.6, 8), V(x, 2.0, 0)); }],
      [T(50) + 3.2, u => { c.fov = 30; look(c, V(x + 5, WL + 0.9, 6), V(x - 2.6, WL, -0.3)); }],
      [T(51), u => { c.fov = 34; look(c, V(x + 7, 1.4, -7), V(x, 2.0, 0)); }],
    ]);
    const under = c.position.y < WL;
    scene.fog = under ? FOGW : null;
    if (under) setSky(scene, 0x0e4a5c, 0x1b6a7c, 0x2f8a96, 0x0b2c35); else setSky(scene, 0x4f86b8, 0x8fb6d8, 0xdfe6e4, 0x9fb0a0);
    scene.children.forEach(o => { if (o.isHemisphereLight) { o.color.set(under ? 0x8fe0e8 : 0xcfe4ff); } });
    shafts.forEach(([s]) => s.visible = under);
    if (tt > T(48) && tt < T(48) + 3.6) gfx += LBL(70, 70, '57 TONNES', 'too heavy for many bridges', '#ff3b30', seg(tt, T(48) + 0.3, T(48) + 0.7));
    if (tt > T(49) && tt < T(50)) { c.updateMatrixWorld(true); gfx += tags([{ at: [x - 2.6, h + 2.2 + pipe.scale.y, -0.3], x: 900, y: 120, big: 'SNORKEL', text: 'air for the engine', c: '#7ff' }], c, W, H); }
    if (tt > T(50) && tt < T(51)) gfx += LBL(70, 70, '4 METRES', 'of water, fully under', '#ffcc33', seg(tt, T(50) + 0.4, T(50) + 0.8));
    if (tt > T(51)) { const n = Math.round(495 * easeOut(seg(tt, T(51) + 2.4, T(51) + 4.4))); gfx += LBL(70, 70, 'FIRST ' + n, 'Tigers only', '#ffcc33', seg(tt, T(51) + 2.2, T(51) + 2.5)); }
    return { exposure: 1.05, bloom: 0.5, gfx };
  } };
});

// ================= 8 FIVE MEN INSIDE =================
const ch8 = chapter(8, ({ makeStage, W, H }) => {
  const scene = darkStudio(makeStage); grid(scene);
  const t = tiger(); scene.add(t); const tur = t.userData.turret;
  const xm = xrayMat(0x58b6ff, 0.26, 0.03); const metal = []; t.traverse(m => { if (m.isMesh) metal.push([m, m.material]); });
  const crewD = [['DRIVER', 2.05, 0.45, -0.5, 0x4dff88, 53], ['RADIO / MG', 2.05, 0.45, 0.5, 0x4dd2ff, 54], ['GUNNER', 0.3, 1.0, -0.45, 0xffd23f, 55], ['COMMANDER', -0.85, 1.35, -0.45, 0xff6b4d, 55], ['LOADER', -0.2, 0.9, 0.6, 0xff9dd6, 55]];
  const crew = crewD.map(([n, x, y, z, col]) => { const m = seated(col); m.position.set(x, y, z); scene.add(m); return m; });
  // Sherman flanking set (top view): same studio, Sherman drives round
  const sh = model('sherman2'); scene.add(sh); sh.visible = false;
  // top-view set: lit concrete pad, turret sweep wedge, Sherman path ring
  const top = new THREE.Group(); scene.add(top); top.visible = false;
  const pad = new THREE.Mesh(new THREE.CircleGeometry(30, 64), new THREE.MeshStandardMaterial({ map: noiseTex('#6a6c66', '#585a55', { rep: 10 }), roughness: 0.9 })); pad.rotation.x = -Math.PI / 2; pad.position.y = 0.01; pad.receiveShadow = true; top.add(pad);
  const path = new THREE.Mesh(new THREE.RingGeometry(10.85, 11.15, 96), new THREE.MeshBasicMaterial({ color: 0x7fb4ff, transparent: true, opacity: 0.5 })); path.rotation.x = -Math.PI / 2; path.position.y = 0.03; top.add(path);
  const wedgeM = new THREE.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: 0.45, side: THREE.DoubleSide }); let wedge = null;
  const topL = new THREE.DirectionalLight(0xfff4e6, 2.2); topL.position.set(-6, 30, 8); top.add(topL); const topA = new THREE.HemisphereLight(0xdde6f0, 0x404040, 0.9); top.add(topA);
  const c = cam(W, H, 30);
  return { scene, camera: c, update(lt, tt) {
    const real = tt > T(56) - 0.1; top.visible = tt > T(57) - 0.1; metal.forEach(([m, o]) => m.material = real ? o : xm); crew.forEach(m => m.visible = !real);
    // highlight: dim others
    const focus = tt < T(53) ? -1 : tt < T(54) ? 0 : tt < T(55) ? 1 : tt < T(56) ? 2 : -1;
    crew.forEach((m, i) => m.children.forEach(k => k.material.opacity = focus < 0 || i === focus || (focus === 2 && i > 2) ? 0.95 : 0.18));
    // slow turret: 6 deg/s (about a minute per circle)
    const turnT = Math.max(0, tt - (T(57) - 0.5)); tur.rotation.y = tt > T(56) ? -turnT * (Math.PI * 2 / 60) : 0;
    if (top.visible) { const ang = Math.max(0.001, turnT * (Math.PI * 2 / 60)); if (wedge) { top.remove(wedge); wedge.geometry.dispose(); }
      wedge = new THREE.Mesh(new THREE.CircleGeometry(9, 48, Math.PI / 2 - 0.0, -ang), wedgeM); wedge.rotation.x = -Math.PI / 2; wedge.position.y = 0.04; wedge.rotation.z = -Math.PI / 2; top.add(wedge); }
    sh.visible = tt > T(58) - 0.1; const a = -0.6 - (tt - T(58)) * 0.32; sh.position.set(Math.cos(a) * 11, 0, Math.sin(a) * 11); sh.rotation.y = Math.atan2(Math.cos(a), Math.sin(a));
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(7 - u, 9.5, -7), V(0.2, 1.0, 0)); }],
      [T(53), u => { c.fov = 28; look(c, V(7.5, 6.5, -5 + u), V(2.0, 0.9, -0.4)); }],
      [T(54), u => { c.fov = 28; look(c, V(7.5, 6.5, 5 - u), V(2.0, 0.9, 0.4)); }],
      [T(55), u => { c.fov = 30; const an = lerp(-2.2, -0.9, u); look(c, V(Math.cos(an) * 7, 6.5, Math.sin(an) * 7), V(-0.2, 1.3, 0)); }],
      [T(56), u => { c.fov = 30; look(c, V(9, 4 + u, 9), V(0, 1.6, 0)); }],
      [T(57), u => { c.fov = 40; look(c, V(0.01, 37 - u * 2, 3), V(0, 0, 0.5)); }],
    ]);
    c.updateMatrixWorld(true);
    if (tt > T(53) && tt < T(56)) { const list = focus === 2 ? [2, 3, 4] : [focus]; const pos = { 0: [880, 160], 1: [880, 160], 2: [900, 120], 3: [180, 150], 4: [900, 520] };
      gfx += tags(list.map(i => ({ at: [crewD[i][1] + 0.05, crewD[i][2] + 0.92, crewD[i][3]], x: pos[i][0], y: pos[i][1], big: crewD[i][0], c: '#' + crewD[i][4].toString(16).padStart(6, '0') })), c, W, H); }
    if (tt < T(53)) gfx += LBL(70, 70, '5 MEN', 'shoulder to shoulder', '#ffcc33', seg(tt, T(52) + 0.3, T(52) + 0.7));
    if (tt > T(56) && tt < T(57)) gfx += LBL(70, 70, 'WEAKNESS', 'a heavy, slow turret', '#ff3b30', seg(tt, T(56) + 0.3, T(56) + 0.7));
    if (tt > T(57)) { const s = Math.min(60, turnT); const deg = Math.round(s * 6);
      gfx += `<div style="position:absolute;right:70px;top:70px;background:rgba(10,14,20,.8);padding:10px 18px;border-right:6px solid #ff3b30;text-align:right"><div style="font:400 64px/1 Anton;color:#fff">0:${String(Math.floor(s)).padStart(2, '0')}</div><div style="font:600 20px Oswald;color:#ccd;letter-spacing:2px">TURRET AT ${deg}&deg; OF 360&deg;</div></div>`; }
    if (tt > T(58)) gfx += LBL(70, 70, 'TOO SLOW', 'a faster tank gets round the side', '#ff3b30', seg(tt, T(58) + 0.3, T(58) + 0.7));
    return { exposure: 1.0, bloom: real ? 0.4 : 0.8, gfx };
  } };
});

// ================= 9 THE PRICE =================
const ch9 = chapter(9, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 16, sun: 2.4, sunDir: [-4, 9, 6] });
  setSky(scene, 0x1c222b, 0x2a323d, 0x3a424d, 0x202328);
  ground(scene, '#3b3d40', '#2e3033', { rep: 40, rough: 0.6 });
  scene.children.forEach(o => { if (o.isHemisphereLight) o.intensity = 0.4; });
  window.__renderer.localClippingEnabled = true;
  const t = tiger(); t.position.set(-7.5, 0, 0); t.rotation.y = -Math.PI / 2 + 0.25; scene.add(t);
  const pz = []; const dir = V(Math.sin(0.25), 0, Math.cos(0.25)); const cut = -3.51 + 0.8 * 7.02;
  for (let i = 0; i < 3; i++) { const p = model('pz4'); p.rotation.y = -Math.PI / 2 + 0.25; scene.add(p); pz.push(p); }
  const keep = new THREE.Plane(), ghostP = new THREE.Plane();
  pz[2].traverse(m => { if (m.isMesh) m.material.clippingPlanes = [keep]; });
  const g = model('pz4'); g.rotation.copy(pz[2].rotation); const gm = xrayMat(0xffcc33, 0.4, 0.06); gm.clipping = true; gm.clippingPlanes = [ghostP]; g.traverse(m => { if (m.isMesh) { m.material = gm; m.castShadow = false; } }); scene.add(g);
  const spot = new THREE.SpotLight(0xfff0d8, 220, 40, 0.5, 0.6); spot.position.set(-7.5, 14, 4); spot.target.position.set(-7.5, 0, 0); scene.add(spot, spot.target);
  const c = cam(W, H, 34);
  return { scene, camera: c, update(lt, tt) {
    pz.forEach((p, i) => { const k = easeOut(seg(tt, T(61) + i * 0.5, T(61) + 1.6 + i * 0.5)); p.position.set(-1.0 + i * 4.0 + (1 - k) * 30, 0, 0); p.visible = tt > T(61) - 0.2; });
    g.position.copy(pz[2].position); g.visible = pz[2].visible;
    const base = pz[2].position.clone().addScaledVector(dir, cut);
    keep.setFromNormalAndCoplanarPoint(dir.clone().negate(), base); ghostP.setFromNormalAndCoplanarPoint(dir.clone(), base);
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(-7.5 + 9 - u * 2, 2.2, 9), V(-7.5, 1.4, 0)); }],
      [T(61), u => { c.fov = 34; look(c, V(-0.5, 8.0, 20 - u * 2), V(-0.5, 0.8, 1)); }],
      [T(62), u => { c.fov = 30; look(c, V(-7.5 + 7, 1.2, 6 + u), V(-7.5, 1.6, 0)); }],
      [T(63), u => { c.fov = 34; look(c, V(-7.5 - 2, 10 + u * 3, 14), V(-7.5, 0.5, 0)); }],
    ]);
    if (tt > T(60) - 0.5 && tt < T(62)) { const n = Math.round(290375 * easeOut(seg(tt, T(60) + 0.3, T(60) + 3.0)));
      gfx += `<div style="position:absolute;left:70px;top:60px;background:rgba(10,14,20,.8);padding:12px 20px;border-left:6px solid #ffcc33"><div style="font:400 72px/1 Anton;color:#fff">${n.toLocaleString('en-US')} <span style="font-size:36px;color:#ffcc33">RM</span></div><div style="font:600 20px Oswald;color:#ccd;letter-spacing:2px">ONE TIGER</div></div>`; }
    if (tt > T(61) + 1.6 && tt < T(62)) gfx += `<div style="position:absolute;left:0;right:0;top:600px;text-align:center;font:400 54px/1 Anton;color:#fff;text-shadow:0 3px 14px #000">= 2.8 PANZER IVs</div>`;
    if (tt > T(62) && tt < T(63)) { const fuel = 1 - seg(tt, T(62) + 2.5, E(62)); const r1 = seg(tt, T(62) + 3.5, T(62) + 7.0), r2 = seg(tt, T(62) + 8.0, E(62));
      gfx += `<div style="position:absolute;right:70px;top:60px;width:440px;background:rgba(10,14,20,.85);padding:14px 18px;font:600 20px Oswald;color:#fff">
        <div style="font:400 34px Anton">540 LITRES</div><div style="height:16px;background:#333;margin:8px 0 14px"><div style="height:16px;width:${fuel * 100}%;background:${fuel > 0.25 ? '#ffcc33' : '#ff3b30'}"></div></div>
        <div>ROAD</div><div style="height:12px;width:${195 * 2 * r1}px;background:#7fd4ff;margin:4px 0 2px"></div><div style="color:#9ab">${Math.round(195 * r1)} KM</div>
        <div style="margin-top:8px">CROSS-COUNTRY</div><div style="height:12px;width:${110 * 2 * r2}px;background:#ff9500;margin:4px 0 2px"></div><div style="color:#9ab">${Math.round(110 * r2)} KM</div></div>`; }
    if (tt > T(63)) { const a0 = seg(tt, T(63), T(63) + 0.4), u = seg(tt, T(63) + 2.2, T(63) + 6.0); const n = Math.floor(200 * easeOut(u));
      let ic = `<rect x="150" y="150" width="980" height="420" rx="10" fill="rgba(10,14,20,0.84)" opacity="${a0}"/>`;
      for (let i = 0; i < 3; i++) ic += `<rect x="${215 + i * 44}" y="300" width="34" height="22" rx="3" fill="#ffcc33" opacity="${seg(tt, T(63) + 0.3 + i * 0.25, T(63) + 0.5 + i * 0.25)}"/>`;
      for (let i = 0; i < n; i++) ic += `<rect x="${470 + (i % 20) * 31}" y="${210 + Math.floor(i / 20) * 30}" width="24" height="16" rx="3" fill="#7fb4ff"/>`;
      ic += `<line x1="430" y1="190" x2="430" y2="540" stroke="#556" stroke-width="2" opacity="${a0}"/><text x="640" y="555" fill="#9aa" font-family="Oswald" font-size="18" text-anchor="middle" opacity="${a0}">EACH BLOCK = ABOUT 500 TANKS</text>`;
      gfx += `<svg class="ld" viewBox="0 0 1280 720">${ic}</svg>` + `<div class="tg box" style="left:200px;top:180px;--c:#ffcc33;opacity:${a0}"><b>1,347 TIGERS</b>Germany</div>` + `<div class="tg box" style="left:470px;top:150px;transform:translateY(-100%);--c:#7fb4ff;opacity:${seg(tt, T(63) + 2.2, T(63) + 2.6)}"><b>OVER 100,000</b>Allied tanks (Shermans + T-34s alone)</div>`; }
    return { exposure: 1.0, bloom: 0.4, gfx };
  } };
});

// ================= 10 THE CARTOON MANUAL =================
const ch10 = chapter(10, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 10, sun: 0 }); setSky(scene, 0xe9dfc6, 0xe9dfc6, 0xe9dfc6, 0xe9dfc6); scene.environmentIntensity = 0;
  scene.children.forEach(o => { if (o.isLight) o.intensity = 0; });
  const t = tiger(); scene.add(t);
  const white = new THREE.MeshBasicMaterial({ color: 0xe9dfc6, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const ink = new THREE.LineBasicMaterial({ color: 0x2a1d12 }); const lines = [];
  t.traverse(m => { if (m.isMesh) { m.material = white; const l = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry, 32), ink); m.add(l); lines.push(l); } });
  const c = cam(W, H, 30);
  const notes = [[T(65) + 1.0, `<div style="position:absolute;left:64px;top:110px;font:700 30px/1.15 Hand;color:#2a1d12;width:330px">Look after your Tiger and your Tiger will look after you.</div>`],
    [T(67), `<div style="position:absolute;right:60px;top:150px;font:700 34px/1.1 Hand;color:#2a1d12;width:330px;transform:rotate(-4deg)">Fuel is precious.<br>Every drop is somebody's sweat!</div>`],
    [T(67) + 1.6, `<div style="position:absolute;right:90px;top:400px;font:700 34px/1.1 Hand;color:#7a1a10;width:300px;transform:rotate(3deg)">Aim first,<br>then fire!</div>`]];
  return { scene, camera: c, update(lt, tt) {
    const k = easeOut(seg(tt, T(64) - 2.5, T(65) + 1)); lines.forEach(l => l.geometry.setDrawRange(0, Math.floor(l.geometry.attributes.position.count * k / 2) * 2));
    t.visible = true; let gfx = `<div style="position:absolute;inset:0;box-shadow:inset 0 0 120px rgba(90,60,20,.45)"></div>`;
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(7.5 + u, 3.8, 9.5 - u), V(0, 1.4, 0)); }],
      [T(66), u => { c.fov = 28; look(c, V(-6 - u, 3.4, 9), V(0, 1.4, 0)); }],
      [T(67), u => { c.fov = 30; look(c, V(7.5, 3.8, 9.5 - u), V(0, 1.4, 0)); }],
    ]);
    gfx += `<div style="position:absolute;left:60px;top:40px;font:700 64px/1 Hand;color:#7a1a10;opacity:${seg(tt, T(66), T(66) + 0.5)}">Tiger Primer</div>`;
    notes.forEach(([a, h]) => { if (tt > a) gfx += `<div style="opacity:${seg(tt, a, a + 0.4)}">${h}</div>`; });
    gfx += `<div style="position:absolute;left:60px;bottom:110px;font:600 16px/1 Oswald;letter-spacing:2px;color:#6b5a40">OUR DRAWING, IN THE SPIRIT OF THE 1943 "TIGERFIBEL"</div>`;
    return { exposure: 1.0, bloom: 0, grade: 'sepia', gfx };
  } };
});

// ================= 11 TIGER 131 =================
const ch11 = chapter(11, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 14, sun: 2.4, sunDir: [-4, 9, 4] });
  const desert = ground(scene, '#c9a970', '#b08f58', { rep: 60 });
  // wreck (line 68): blackened Tiger in smoke
  const wr = tiger(); wr.position.set(0, 0, -150); wr.rotation.y = 0.8; wr.userData.turret.rotation.y = 0.6; scene.add(wr);
  wr.traverse(m => { if (m.isMesh) { m.material = m.material.clone(); m.material.color.multiplyScalar(0.25); } });
  const wsm = smoke(scene, [0, 0, -150], { n: 24, r: 2, h: 3, size: 5, color: 0x222020, op: 0.6, seed: 31 });
  // Tunisia: Tiger + Churchill
  const t = tiger(); t.rotation.y = Math.PI - 0.3; scene.add(t);
  const ch = model('churchill'); ch.position.set(-40, 0, -14); ch.rotation.y = Math.atan2(-14, 40) * -1; scene.add(ch);
  const toT = V(40, 0, 14).normalize(); const muz = muzzle(scene, V(-40, 0, -14).addScaledVector(toT, 3.8).setY(2.0), toT, 0.7);
  const ringHit = V(0.9, 1.85, -1.0).applyAxisAngle(V(0, 1, 0), Math.PI - 0.3);
  const hit = sparkBurst(scene, ringHit, [-1, 0.5, -0.3], { n: 120, len: 2.4 });
  const SH = T(70) + 4.2;
  // museum hall far away
  const M = V(0, 0, 300); const hall = new THREE.Group(); hall.position.copy(M); scene.add(hall);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(80, 60), new THREE.MeshStandardMaterial({ map: noiseTex('#46443f', '#3a3834', { rep: 20 }), roughness: 0.45 })); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.02; fl.receiveShadow = true; hall.add(fl);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(80, 16), new THREE.MeshStandardMaterial({ color: 0x4a4c50, roughness: 0.9 })); wall.position.set(0, 8, -9); hall.add(wall);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(80, 60), new THREE.MeshStandardMaterial({ color: 0x1a1b1e, side: THREE.DoubleSide })); ceil.rotation.x = Math.PI / 2; ceil.position.y = 15; hall.add(ceil);
  const brass0 = new THREE.MeshStandardMaterial({ color: 0xc89b45, metalness: 0.6, roughness: 0.4 });
  for (const [x, col] of [[-8, 0x6b1d1d], [8, 0x1d3b6b]]) { const bn = new THREE.Mesh(new THREE.PlaneGeometry(3, 11.5), new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 })); bn.position.set(x, 9.25, -8.9); hall.add(bn); const tr = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.25), brass0); tr.position.set(x, 3.6, -8.88); hall.add(tr); const tr2 = tr.clone(); tr2.position.y = 14.6; hall.add(tr2); }
  const brass = new THREE.MeshStandardMaterial({ color: 0xc89b45, metalness: 0.9, roughness: 0.3 }), rope = new THREE.MeshStandardMaterial({ color: 0x8a1420, roughness: 0.7 });
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 1, 12), brass); p.position.set(-4 + i * 2.2, 0.5, 5.2); hall.add(p); if (i < 5) { const x0 = -4 + i * 2.2, x1 = x0 + 2.2; hall.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(x0, 0.95, 5.2), V((x0 + x1) / 2, 0.7, 5.2), V(x1, 0.95, 5.2)), 20, 0.025, 8), rope)); } }
  const mt = tiger(); mt.rotation.y = 0.45; hall.add(mt);
  const spots = []; for (const [x, z, k] of [[-1, 4, 260], [3, -3, 160], [-10, 0, 120]]) { const sp = new THREE.SpotLight(0xffe6c0, k, 30, 0.42, 0.7, 1.4); sp.position.set(x, 13, z); sp.target.position.set(x * 0.5, 0, 0); hall.add(sp, sp.target); spots.push([sp, k]); }
  const c = cam(W, H, 30); c.far = 1200;
  return { scene, camera: c, update(lt, tt) {
    const museum = tt > T(72) - 0.1, desertOn = tt > T(70) - 0.1 && !museum, wreckOn = tt < T(70) - 0.1;
    wsm.children.forEach(p => { const k = ((tt * 0.2 + p.userData.k) % 1); p.position.y = 1 + k * 8; p.scale.setScalar(2 + k * 5); p.material.opacity = 0.6 * (1 - k); });
    muz.set(tt > SH - 0.25 && tt < SH - 0.05 ? 1 - (tt - SH + 0.25) / 0.2 : 0); hit.set(tt - SH);
    // museum: lights come up, then (Tiger Day) it drives forward
    spots.forEach(([sp, k]) => sp.intensity = k * ease(seg(tt, T(72) - 0.1, T(72) + 1.2)));
    mt.position.x = lerp(0, 4, ease(seg(tt, T(73) + 1, E(73) + 1))) * Math.cos(0.45); mt.position.z = -lerp(0, 4, ease(seg(tt, T(73) + 1, E(73) + 1))) * Math.sin(0.45);
    if (museum) { setSky(scene, 0x121417, 0x16191d, 0x1c1f24, 0x111214); scene.environmentIntensity = 0.6; scene.userData.key.intensity = 0.3; scene.fog = null; }
    else if (wreckOn) { setSky(scene, 0x4a4e55, 0x6a6e75, 0x9a9890, 0x6a6a60); scene.userData.key.intensity = 1.2; scene.fog = new THREE.FogExp2(0x8a8880, 0.02); }
    else { setSky(scene, 0x4f8fd0, 0x93c0e6, 0xf2e2c0, 0xd8bc88); scene.userData.key.intensity = 2.6; scene.fog = new THREE.FogExp2(0xe8d8b8, 0.006); }
    desert.visible = !museum;
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(9 - u * 2, 2, -150 + 9), V(0, 1.2, -150)); }],
      [T(69), u => { c.fov = 30; look(c, V(-12 + u * 3, 1.5, 8), V(0, 1.6, 0)); }],
      [T(70), u => { c.fov = 26; look(c, V(-40, 0, -14).add(V(-8, 3.0, -4)), V(0, 1.5, 0)); }],
      [SH - 0.05, u => { c.fov = 30; look(c, V(-9 + u, 3.5, -6), ringHit.clone()); }],
      [SH + 2.2, u => { c.fov = 34; look(c, V(10 - u * 2, 2.0, -9), V(0, 1.6, 0)); }],
      [T(71), u => { c.fov = 30; look(c, V(9 + u, 1.4, 10), V(0, 1.6, 0)); }],
      [T(72), u => { c.fov = 32; look(c, M.clone().add(V(9 - u, 2.2, 13)), M.clone().add(V(-1.5, 1.6, 0))); }],
      [T(73), u => { c.fov = 26; look(c, M.clone().add(V(4, 1.2, 9)), M.clone().add(V(2, 1.5, 0))); }],
      [T(74), u => { c.fov = 30; look(c, M.clone().add(V(-6 + u, 3, 10)), M.clone().add(V(1, 1.5, 0))); }],
    ]);
    if (wreckOn && tt < T(69)) gfx += LBL(70, 70, 'ALMOST ALL DESTROYED', '', '#ff3b30', seg(tt, T(68) + 2.5, T(68) + 2.9));
    if (desertOn) gfx += LBL(70, 70, 'TUNISIA', 'April 1943', '#ffcc33', seg(tt, T(70), T(70) + 0.4));
    if (tt > SH && tt < T(71)) gfx += LBL(70, 160, 'TURRET JAMMED', 'the crew climbs out', '#ff3b30', seg(tt, SH + 0.3, SH + 0.7));
    if (tt > T(71) && tt < T(72)) gfx += LBL(70, 70, 'TIGER 131', 'captured almost undamaged', '#ffcc33', seg(tt, T(71) + 2.5, T(71) + 2.9));
    if (tt > T(72) && tt < T(73)) gfx += LBL(70, 70, 'THE TANK MUSEUM', 'England, the only running Tiger', '#ffcc33', seg(tt, T(72) + 0.4, T(72) + 0.8));
    if (tt > T(74)) gfx += `<div style="position:absolute;left:70px;top:70px;opacity:${seg(tt, T(74) + 0.2, T(74) + 0.6)};background:#111;padding:10px 26px;border-top:8px dashed #444;border-bottom:8px dashed #444;font:400 48px/1 Anton;color:#fff">FURY <span style="color:#ffcc33;font-size:30px">2014</span></div>`;
    return { exposure: museum ? 1.15 : 1.0, bloom: 0.4, gfx, dof: museum ? { focus: 15, aperture: 0.001, maxblur: 0.004 } : null };
  } };
});

// ================= 12 END =================
const ch12 = chapter(12, ({ makeStage, W, H }) => {
  const scene = makeStage({ shadowSize: 14, sun: 2.2, sunDir: [-2, 1.6, -8] });
  setSky(scene, 0x1d2540, 0x6a4a58, 0xf09a50, 0x3a2a20); scene.fog = new THREE.FogExp2(0x9a6a50, 0.012);
  scene.children.forEach(o => { if (o.isDirectionalLight && o.castShadow) o.color.set(0xffa860); if (o.isHemisphereLight) { o.color.set(0xb08090); o.intensity = 0.5; } });
  ground(scene, '#5c5238', '#463c28', { rep: 60 });
  const t = tiger(); t.position.set(-6, 0, 0); scene.add(t);
  const s = model('sherman2'); s.position.set(6, 0, 0); s.rotation.y = Math.PI; scene.add(s);
  const sm = smoke(scene, [0, 0, -10], { n: 20, r: 12, h: 2, size: 8, color: 0x8a6a5a, op: 0.35 });
  const END = E(77) + 0.6;
  const c = cam(W, H, 30);
  return { scene, camera: c, update(lt, tt) {
    sm.children.forEach(p => { p.position.x = p.userData.base.x + tt * 0.3; });
    let gfx = '';
    segs(tt, [
      [0, u => { c.fov = 30; look(c, V(-6 + 8, 1.0, 6 + u), V(-6, 1.6, 0)); }],
      [T(76), u => { c.fov = 30; look(c, V(0, 1.4, 24 - u * 3), V(0, 1.7, 0)); }],
      [END, u => { c.fov = 30; look(c, V(0, 1.4 + u * 4, 21 + u * 6), V(0, 1.7, 0)); }],
    ]);
    if (tt > T(75) && tt < T(76)) gfx += LBL(70, 70, 'HEAVY', 'slow to turn, expensive', '#ffcc33', seg(tt, T(75), T(75) + 0.4)) + LBL(70, 170, 'BUT', 'almost impossible to stop from the front', '#ff3b30', seg(tt, T(75) + 3, T(75) + 3.4));
    if (tt > T(76) && tt < END) gfx += `<div style="position:absolute;left:0;right:0;top:50px;text-align:center;font:400 84px/1 Anton;color:#fff;text-shadow:0 4px 20px #000;opacity:${seg(tt, T(76) + 2.2, T(76) + 2.6)}">TIGER <span style="color:#ffcc33">OR</span> SHERMAN?</div>`;
    if (tt > END) { const u = seg(tt, END, END + 1); gfx += `<div style="position:absolute;inset:0;background:rgba(0,0,0,${0.55 * u})"></div><div style="position:absolute;left:0;right:0;top:230px;text-align:center;opacity:${u}">
      <div style="font:600 24px Oswald;letter-spacing:8px;color:#ffcc33">NEXT IN "HOW IT WORKS"</div><div style="font:400 72px/1.1 Anton;color:#fff;margin-top:10px">SUBSCRIBE SO YOU DON'T MISS IT</div>
      <div style="font:500 16px Oswald;color:#aab;margin-top:60px;letter-spacing:1px">3D tank models from Sketchfab (CC BY), credited in the description. No AI images.</div></div>`; }
    return { exposure: 1.1, bloom: 0.6, gfx, flash: tt > END + 7.6 ? [0, 0, 0, seg(tt, END + 7.6, END + 8.4)] : null };
  } };
});
// chapters 5-12: storyboard frames with a slow camera drift until they are built
const drift = (n, i) => chapter(n, (ctx) => { const sh = SB[i](ctx); const up = sh.update; const c = sh.camera;
  sh.update = (lt, t) => { const r = up(0.5, t) || {}; const p0 = c.position.clone(); c.position.lerp(V(0, 1.5, 0), Math.min(0.15, lt * 0.004)); c.updateMatrixWorld(true); return r; }; return sh; });
export const CHAPTERS = [ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8, ch9, ch10, ch11, ch12];
