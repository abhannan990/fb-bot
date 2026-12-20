// Universal 2D animation engine (17 Dec 2026): imported layered character art + bone rig, procedural idle/walk/talk/blink,
// keyframed gestures, parallax backgrounds, camera, effects. Pure Canvas2D; driven by a scene JSON; rendered frame by frame.
//
// Character file (chars/<name>/char.json):
//  { "scale": 1, "parts": [ { "name": "torso", "img": "torso.png", "pivot": [x,y], "at": [x,y], "parent": null, "z": 5 }, ... ],
//    "mouths": { "rest": "m_rest.png", "a": "m_a.png", "o": "m_o.png", "e": "m_e.png", "m": "m_m.png" },
//    "eyes": { "open": "eyes_open.png", "closed": "eyes_closed.png" }, "faceSlot": "head" }
//  pivot = rotation point inside the part image (px); at = where that pivot sits in the parent's image (px).
//  "extra": [imgs] loaded for actor swaps: actor.swap = {part: [[t, img|null], ...]} (step), e.g. open palm during a gesture.
//  Bone names the procedural motions use (any missing ones are skipped): torso, head, armL, foreArmL, handL, armR, foreArmR, handR, legL, shinL, footL, legR, shinR, footR
const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('img ' + src)); i.src = src; });
const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
const lerp = (a, b, t) => a + (b - a) * t;
export function interp(keys, t, def = 0) {          // keys: [[t, v], ...] sorted; smooth between keys
  if (!keys || !keys.length) return def; if (t <= keys[0][0]) return keys[0][1]; const L = keys[keys.length - 1]; if (t >= L[0]) return L[1];
  for (let i = 0; i < keys.length - 1; i++) { const [t0, v0] = keys[i], [t1, v1] = keys[i + 1]; if (t >= t0 && t <= t1) { const k = ease((t - t0) / (t1 - t0 || 1)); return Array.isArray(v0) ? v0.map((x, j) => lerp(x, v1[j], k)) : lerp(v0, v1, k); } }
  return L[1];
}

export async function loadChar(dir) {
  const def = await (await fetch(dir + '/char.json')).json(); const img = {};
  const names = new Set(def.parts.map(p => p.img)); for (const k in def.mouths || {}) names.add(def.mouths[k]); for (const k in def.eyes || {}) names.add(def.eyes[k]); for (const n of def.extra || []) names.add(n);
  await Promise.all([...names].map(async n => { img[n] = await load(dir + '/' + n); }));
  return { def, img };
}

// pose: {bone: angleRadians}, face: {mouth, eyes, brow}
function drawChar(ctx, C, pose, face, swap = {}) {
  const P = C.def.parts, byName = Object.fromEntries(P.map(p => [p.name, p]));
  const M = {};                                   // world matrix per part
  const mat = p => { if (M[p.name]) return M[p.name]; const par = p.parent ? mat(byName[p.parent]) : new DOMMatrix();
    const m = par.translate(p.at[0], p.at[1]).rotate((pose[p.name] || 0) * 180 / Math.PI + (p.rest || 0)).translate(-p.pivot[0], -p.pivot[1]); M[p.name] = m; return m; };
  const order = [...P].sort((a, b) => (a.z ?? 0) - (b.z ?? 0));
  for (const p of order) { if (p.hidden) continue; ctx.save(); ctx.setTransform(ctx.getTransform().multiply(mat(p))); ctx.drawImage(C.img[swap[p.name] || p.img], 0, 0);
    if (p.name === (C.def.faceSlot || 'head')) { const f = C.def.face || {}; const e = C.def.eyes && C.img[C.def.eyes[face.eyes || 'open']]; if (e) ctx.drawImage(e, f.eyes[0], f.eyes[1]);
      const mo = C.def.mouths && C.img[C.def.mouths[face.mouth || 'rest']]; if (mo) ctx.drawImage(mo, f.mouth[0], f.mouth[1]); }
    ctx.restore(); }
}

// ---- procedural motions ----
function walkPose(ph, amt) { const s = Math.sin(ph), c = Math.cos(ph);
  return { legL: 0.45 * s * amt, shinL: Math.max(0, -c) * 0.6 * amt, footL: -0.2 * s * amt, legR: -0.45 * s * amt, shinR: Math.max(0, c) * 0.6 * amt, footR: 0.2 * s * amt,
    armL: -0.35 * s * amt, foreArmL: -0.25 * amt, armR: 0.35 * s * amt, foreArmR: -0.25 * amt, torso: 0.03 * amt, head: -0.02 * Math.sin(ph * 2) * amt }; }
function idlePose(t, seed) { const b = Math.sin(t * 1.6 + seed); return { torso: 0.012 * b, head: 0.02 * Math.sin(t * 0.7 + seed * 2), armL: 0.03 * b, armR: -0.03 * b, foreArmL: -0.06, foreArmR: -0.06 }; }
const blinkAt = (t, seed) => { const p = (t + seed * 1.37) % 3.7; return p < 0.12; };
// mouth from voice loudness envelope (and optional viseme track)
function mouthAt(line, t) { if (!line || t < line.t || t > line.t + line.dur) return 'rest'; const env = line.env, i = Math.floor((t - line.t) * line.fps); const v = env[i] || 0;
  if (v < 0.08) return 'm'; if (v < 0.25) return 'e'; const j = (i >> 1) % 3; return v > 0.55 ? (j ? 'a' : 'o') : (j === 1 ? 'o' : 'e'); }

export function makeScene(S, chars, bgs) {
  const W = S.w || 1920, H = S.h || 1080;
  return function draw(ctx, t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, W, H);
    const cam = { x: interp(S.camera?.x, t, 0), y: interp(S.camera?.y, t, 0), zoom: interp(S.camera?.zoom, t, 1), shake: interp(S.camera?.shake, t, 0) };
    const sx = cam.shake ? (Math.sin(t * 61) + Math.sin(t * 37)) * cam.shake : 0, sy = cam.shake ? (Math.sin(t * 53) + Math.cos(t * 29)) * cam.shake : 0;
    const layers = [];
    for (const L of S.layers || []) layers.push({ z: L.z, depth: L.depth ?? 1, fn: c => { const im = bgs[L.img]; c.drawImage(im, L.x || 0, L.y || 0, L.w || im.width, L.h || im.height); } });
    for (const A of S.actors || []) { const C = chars[A.char]; layers.push({ z: A.z ?? 10, depth: 1, fn: c => {
        const x = interp(A.x, t, 0), y = interp(A.y, t, 0), s = A.scale || 1, flip = interp(A.flip, t, 0) > 0.5 ? -1 : 1;
        const walking = interp(A.walk, t, 0); const ph = t * (A.walkSpeed || 6);
        const pose = { ...idlePose(t, A.seed || 0) }; if (walking > 0.01) { const w = walkPose(ph, walking); for (const k in w) pose[k] = (pose[k] || 0) * (1 - walking) + w[k]; }
        for (const k in A.pose || {}) pose[k] = (pose[k] || 0) + interp(A.pose[k], t, 0);       // keyframed gestures
        const line = (S.lines || []).find(l => l.who === A.id && t >= l.t && t <= l.t + l.dur);
        const face = { eyes: blinkAt(t, A.seed || 0) ? 'closed' : 'open', mouth: mouthAt(line, t) };
        const bob = walking > 0.01 ? -Math.abs(Math.sin(ph)) * 8 * walking : 0;
        c.save(); c.translate(x, y + bob); c.scale(s * flip, s); c.translate(-C.def.origin[0], -C.def.origin[1]); const swap = {}; for (const k in A.swap || {}) { let v = null; for (const [tt, im] of A.swap[k]) if (t >= tt) v = im; if (v) swap[k] = v; }
        drawChar(c, C, pose, face, swap); c.restore(); } }); }
    for (const F of S.fx || []) layers.push({ z: F.z ?? 50, depth: F.depth ?? 1, fn: c => FX[F.type]?.(c, t, F, W, H) });
    layers.sort((a, b) => a.z - b.z);
    for (const L of layers) { ctx.save(); ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(cam.zoom, cam.zoom); ctx.translate(-W / 2 - cam.x * L.depth, -H / 2 - cam.y * L.depth); L.fn(ctx); ctx.restore(); }
    // subtitles
    const ln = (S.lines || []).find(l => t >= l.t && t <= l.t + l.dur + 0.3);
    if (ln && S.subtitles !== false) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = '600 46px "Archivo Black", Arial'; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = 9; ctx.strokeStyle = '#000'; ctx.fillStyle = '#fff'; ctx.strokeText(ln.text, W / 2, H - 70); ctx.fillText(ln.text, W / 2, H - 70); }
  };
}

// ---- effects drawn in code ----
const FX = {
  rays(c, t, F, W, H) { c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < (F.n || 5); i++) { const x = F.x + i * (F.gap || 120); const g = c.createLinearGradient(x, 0, x + F.slant, H); g.addColorStop(0, `rgba(255,230,170,${0.16 + 0.05 * Math.sin(t + i)})`); g.addColorStop(1, 'rgba(255,230,170,0)');
    c.fillStyle = g; c.beginPath(); c.moveTo(x, -50); c.lineTo(x + (F.width || 60), -50); c.lineTo(x + F.slant + (F.width || 60) * 2.5, H); c.lineTo(x + F.slant, H); c.fill(); } c.restore(); },
  dust(c, t, F, W, H) { c.save(); c.fillStyle = 'rgba(255,240,200,0.55)'; for (let i = 0; i < (F.n || 60); i++) { const sx = (i * 977 % W), sy = (i * 571 % H); const x = (sx + Math.sin(t * 0.3 + i) * 40 + t * 8) % W, y = (sy + Math.cos(t * 0.25 + i * 1.3) * 30) % H; c.beginPath(); c.arc(x, y, 1.5 + (i % 3), 0, 7); c.fill(); } c.restore(); },
  rain(c, t, F, W, H) { c.save(); c.strokeStyle = 'rgba(200,215,255,0.5)'; c.lineWidth = 2; for (let i = 0; i < (F.n || 300); i++) { const x = (i * 613 % W + t * 200) % W, y = ((i * 389 % H) + t * 1400) % H; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 8, y + 30); c.stroke(); } c.restore(); },
  smoke(c, t, F) { c.save(); for (let i = 0; i < 14; i++) { const p = ((t * 0.25 + i / 14) % 1); const x = F.x + Math.sin(i * 3 + t) * 30 + p * 80, y = F.y - p * 500, r = 30 + p * 140; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(70,65,60,${0.35 * (1 - p)})`); g.addColorStop(1, 'rgba(70,65,60,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.restore(); },
  fire(c, t, F) { c.save(); c.globalCompositeOperation = 'lighter'; for (let i = 0; i < 40; i++) { const p = ((t * 1.3 + i / 40) % 1); const x = F.x + Math.sin(i * 5 + t * 6) * 25 * (1 - p), y = F.y - p * (F.h || 180), r = (1 - p) * 40 + 6; const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(255,${200 - p * 150},60,${0.5 * (1 - p)})`); g.addColorStop(1, 'rgba(255,80,0,0)'); c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); } c.restore(); },
  flash(c, t, F, W, H) { const k = Math.max(0, 1 - Math.abs(t - F.t) / (F.d || 0.25)); if (k <= 0) return; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = `rgba(255,245,220,${k * 0.85})`; c.fillRect(0, 0, W, H); c.restore(); },
  vignette(c, t, F, W, H) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); const g = c.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.95); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${F.a || 0.45})`); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); },
};
