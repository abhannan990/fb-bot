// Simple, clean animated people with normal proportions (about 1.75 m): smooth body, small head with a simple
// face (dot eyes, brows, small nose, mouth that talks). Same pose controls as kit.character.
// person(kit, { skin, hair: 'short'|'quiff'|'long'|'bun'|'bald', hairColor, beard, shirt, pants, shoes, sleeves: 'long'|'short', jacket, tie, height })
export function person(kit, o = {}) {
  const { THREE, std, RoundedBoxGeometry } = kit;
  const skinC = o.skin || '#e0ac88', S = std(skinC, 0.55), SH = std(o.shirt || '#3b6fd8', 0.75), P = std(o.pants || '#2a2f3a', 0.8),
    SHO = std(o.shoes || '#1c1c1f', 0.45), HC = std(o.hairColor || '#1b1410', 0.6), dark = std('#121212', 0.25);
  const JK = o.jacket ? std(o.jacket, 0.6) : null, sleeveM = JK || SH;
  const root = new THREE.Group(); root.scale.setScalar((o.height || 1.75) / 1.75);
  const hips = new THREE.Group(); hips.position.y = 0.95; root.add(hips);
  const spine = new THREE.Group(); hips.add(spine);
  const V2 = (a) => a.map(p => new THREE.Vector2(p[0], p[1]));
  const torsoProf = V2([[0, -0.06], [0.15, -0.05], [0.165, -0.02], [0.15, 0.13], [0.16, 0.29], [0.19, 0.41], [0.175, 0.475], [0.1, 0.535], [0.055, 0.555], [0, 0.56]]);
  const torso = new THREE.Mesh(new THREE.LatheGeometry(torsoProf, 40), SH); torso.scale.z = 0.62; spine.add(torso);
  const pelvis = new THREE.Mesh(new THREE.LatheGeometry(V2([[0, -0.16], [0.12, -0.15], [0.162, -0.06], [0.166, 0.02], [0, 0.03]]), 40), P); pelvis.scale.z = 0.64; spine.add(pelvis);
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.166, 0.166, 0.03, 40), dark); belt.scale.z = 0.64; belt.position.y = 0.015; spine.add(belt);
  if (JK) {
    const jk = new THREE.Mesh(new THREE.LatheGeometry(V2([[0, -0.1], [0.152, -0.1], [0.172, 0.0], [0.16, 0.15], [0.17, 0.3], [0.198, 0.41], [0.182, 0.478], [0.105, 0.538], [0.064, 0.556]]), 40, Math.PI * 0.1, Math.PI * 1.8), JK);
    jk.scale.z = 0.66; spine.add(jk);
  }
  if (o.tie) { const t = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.24, 4), std(o.tie, 0.5)); t.rotation.x = Math.PI; t.rotation.y = Math.PI / 4; t.scale.z = 0.3; t.position.set(0, 0.36, 0.11); spine.add(t); }
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.056, 0.09, 20), S); neck.position.y = 0.55; spine.add(neck);
  const head = new THREE.Group(); head.position.y = 0.565; spine.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.105, 48, 32), S); skull.scale.set(0.9, 1.13, 1.0); skull.position.y = 0.12; head.add(skull);
  const jaw = new THREE.Mesh(new THREE.SphereGeometry(0.08, 32, 20), S); jaw.scale.set(1.0, 0.8, 1.05); jaw.position.set(0, 0.07, 0.012); head.add(jaw);
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.021, 16, 12), S); e.scale.set(0.45, 1, 0.8); e.position.set(0.094 * s, 0.12, -0.005); head.add(e); }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.016, 16, 12), S); nose.scale.set(0.85, 1.05, 1.3); nose.position.set(0, 0.112, 0.104); head.add(nose);
  const face = { eyes: [], lids: [], brows: [], pupils: [] };
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(0.036 * s, 0.138, 0.09); head.add(eg);
    const ew = new THREE.Mesh(new THREE.SphereGeometry(0.0155, 20, 14), std('#f6f4f0', 0.25)); ew.scale.z = 0.6; eg.add(ew);
    const pu = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 16, 12), dark); pu.position.z = 0.006; eg.add(pu);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.0028, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffffff' })); hl.position.set(0.004, 0.004, 0.009); pu.add(hl);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.0168, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), S); lid.scale.z = 0.65; eg.add(lid);
    const br = new THREE.Mesh(new RoundedBoxGeometry(0.036, 0.0075, 0.008, 2, 0.003), HC); br.position.set(0.036 * s, 0.163, 0.098); head.add(br);
    face.eyes.push(eg); face.lids.push(lid); face.brows.push(br); face.pupils.push(pu);
  }
  const mouth = new THREE.Group(); mouth.position.set(0, 0.078, 0.1); mouth.rotation.x = -0.2; head.add(mouth);
  const inner = new THREE.Mesh(new THREE.SphereGeometry(0.017, 20, 12), std('#4a1216', 0.6)); inner.scale.z = 0.4; mouth.add(inner);
  const teeth = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.005, 0.003), std('#ffffff', 0.3)); teeth.position.set(0, 0.008, 0.006); inner.add(teeth);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.018, 0.0032, 8, 20, Math.PI), std('#8a4a40', 0.5)); lip.rotation.z = Math.PI; mouth.add(lip);
  // hair
  const hair = o.hair || 'short';
  if (hair !== 'bald') {
    // one smooth hair shell over the skull; quiff = shell pushed up and forward above the forehead
    const long = hair === 'long' || hair === 'bun';
    const TC = Math.PI * 0.5, g = new THREE.SphereGeometry(0.109, 64, 32, 0, Math.PI * 2, 0, TC);
    const P3 = g.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < P3.count; i++) {
      v.fromBufferAttribute(P3, i); const n = v.clone().normalize();
      const az = Math.atan2(n.x, n.z), fr = Math.max(0, Math.cos(az)), bk = Math.max(0, -Math.cos(az));
      const r = Math.acos(Math.min(1, n.y)) / TC;                         // 0 crown .. 1 edge
      const tmax = Math.PI * (0.46 - 0.21 * fr ** 2 + (long ? 0.1 : 0.06) * bk);  // hairline: high on the forehead, low at the back
      const th = r * tmax, R = 0.109;
      let lift = 0;
      if (hair === 'quiff') lift = 0.038 * fr ** 1.5 * Math.pow(r, 0.6) * (1 - Math.pow(r, 3.5)) + 0.008 * (1 - r);
      else if (hair === 'short') lift = 0.006 * (1 - r);
      const rr = R + lift, sn = Math.sin(th);
      v.set(rr * sn * Math.sin(az), rr * Math.cos(th), rr * sn * Math.cos(az));
      if (hair === 'quiff') v.z += lift * 0.5;
      P3.setXYZ(i, v.x, v.y, v.z);
    }
    g.computeVertexNormals();
    const cap = new THREE.Mesh(g, hairMat(kit, o.hairColor || '#1b1410')); cap.scale.set(0.93, 1.15, 1.04); cap.position.set(0, 0.122, -0.004); head.add(cap);
    if (hair === 'long') { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.085, 0.14, 8, 20), HC); b.scale.set(1.15, 1, 0.55); b.position.set(0, 0.06, -0.05); head.add(b); }
    if (hair === 'bun') { const b = new THREE.Mesh(new THREE.SphereGeometry(0.045, 20, 14), HC); b.position.set(0, 0.22, -0.07); head.add(b); }
  }
  if (o.beard) {     // short trimmed beard on the jaw + moustache
    const bm = std(o.hairColor || '#1b1410', 0.95);
    const bd = new THREE.Mesh(new THREE.SphereGeometry(0.083, 32, 20, -0.15, Math.PI + 0.3, Math.PI * 0.42, Math.PI * 0.58), bm); bd.scale.set(1.02, 0.82, 1.08); bd.position.set(0, 0.07, 0.012); head.add(bd);
        const mu = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.0055, 8, 16, Math.PI), bm); mu.position.set(0, 0.092, 0.103); mu.scale.y = 0.5; head.add(mu);
    mouth.position.z = 0.106;
  }
  // limbs
  const limb = (r, len, m) => { const x = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 16), m); x.position.y = -len / 2 - r * 0.2; return x; };
  const arms = [], legs = [], parts = { torso, skull, upper: [], fore: [], nose, mouth };
  const shortS = o.sleeves === 'short' && !JK;
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.178 * s, 0.44, 0); spine.add(sh);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.047, 20, 14), sleeveM); sh.add(ball);
    const ua = limb(0.045, 0.22, sleeveM); sh.add(ua); parts.upper.push(ua);
    if (shortS) { ua.scale.y = 0.5; ua.position.y = -0.07; const sk = limb(0.04, 0.16, S); sk.position.y = -0.17; sh.add(sk); }
    const el = new THREE.Group(); el.position.y = -0.29; sh.add(el);
    const fa = limb(0.038, 0.2, shortS ? S : sleeveM); el.add(fa); parts.fore.push(fa);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.042, 20, 14), S); hand.scale.set(0.75, 1.15, 0.55); hand.position.y = -0.28; el.add(hand);
    const th = new THREE.Mesh(new THREE.CapsuleGeometry(0.011, 0.025, 4, 8), S); th.position.set(-0.026 * s, -0.262, 0.018); th.rotation.z = 0.6 * s; el.add(th);
    arms.push({ sh, el, hand });
    const hp = new THREE.Group(); hp.position.set(0.085 * s, -0.08, 0); hips.add(hp);
    hp.add(limb(0.068, 0.34, P));
    const kn = new THREE.Group(); kn.position.y = -0.44; hp.add(kn);
    kn.add(limb(0.055, 0.33, P));
    const shoe = new THREE.Mesh(new RoundedBoxGeometry(0.1, 0.07, 0.25, 3, 0.03), SHO); shoe.position.set(0, -0.42, 0.045); kn.add(shoe);
    legs.push({ hp, kn });
  }
  root.traverse(x => { if (x.isMesh) x.castShadow = true; });
  const lerp = (a, b, k) => a + (b - a) * k, cl = (x) => Math.max(0, Math.min(1, x));
  const c = { root, hips, spine, head, arms, legs, face, parts, mouth: { inner, lip, teeth } };
  c.rest = () => { arms.forEach(({ sh, el }, i) => { const s = i ? 1 : -1; sh.rotation.set(0.04, 0, 0.08 * s); el.rotation.set(-0.2, 0, 0); });
    legs.forEach(({ hp, kn }) => { hp.rotation.set(0, 0, 0); kn.rotation.set(0, 0, 0); }); spine.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0); hips.position.y = 0.95; };
  c.arm = (side, raise, fwd, bend = 0.3, twist = 0) => { const s = side ? 1 : -1, a = arms[side]; a.sh.rotation.set(-fwd, twist * s, raise * s); a.el.rotation.set(-bend, 0, 0); };
  c.breathe = (t) => { spine.scale.y = 1 + 0.008 * Math.sin(t * 2.4); };
  c.lids = (k) => face.lids.forEach(l => { l.rotation.x = lerp(-1.75, -0.05, cl(k)); });
  c.blink = (t, period = 2.9, phase = 0) => c.lids(((t + phase) % period) < 0.12 ? 1 : 0);
  c.look = (x, y) => face.pupils.forEach(p => { p.position.x = x * 0.006; p.position.y = y * 0.006; });
  c.brows = (up = 0, tilt = 0) => face.brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = 0.163 + up * 0.01; b.rotation.z = -tilt * s * 0.4; });
  c.say = (open = 0, smile = 0.5) => { inner.visible = open > 0.05; inner.scale.set(1.1 - open * 0.2, Math.max(0.05, open) * 1.1, 0.4);
    teeth.visible = open > 0.35; lip.visible = open < 0.4; lip.scale.set(1, Math.max(0.15, smile) * (1 - open), 1);
    if (smile < 0) { lip.rotation.z = 0; lip.position.y = -0.012; } else { lip.rotation.z = Math.PI; lip.position.y = 0; } };
  c.talk = (t, on = 1, smile = 0.5) => { const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)); c.say(on * (0.15 + 0.85 * v), smile);
    head.rotation.x = 0.04 * Math.sin(t * 5.1) * on; head.rotation.z += 0.025 * Math.sin(t * 3.3) * on; };
  c.walk = (t, speed = 1, amp = 1) => { const p = t * 7 * speed;
    legs.forEach(({ hp, kn }, i) => { const ph = p + i * Math.PI; hp.rotation.x = Math.sin(ph) * 0.45 * amp; kn.rotation.x = Math.max(0, -Math.sin(ph + 0.9)) * 0.85 * amp; });
    arms.forEach(({ sh, el }, i) => { const s = i ? 1 : -1; sh.rotation.set(Math.sin(p + i * Math.PI) * 0.4 * amp, 0, 0.08 * s); el.rotation.x = -0.3; });
    hips.position.y = 0.95 + Math.abs(Math.cos(p)) * 0.025 * amp; spine.rotation.y = Math.sin(p) * 0.07 * amp; };
  c.rest(); c.say(0, 0.6); c.lids(0);
  return c;
}
// the channel owner, simple style (from his photos): medium-tan skin, swept-up dark hair, short beard, slim
export const OWNER = { skin: '#c68e6c', hair: 'quiff', hairColor: '#17120f', beard: true, height: 1.78 };

let _strands = null;
function hairMat(kit, color) {    // soft strands running front to back (bump only), so hair reads as hair, not a helmet
  const { THREE } = kit;
  if (!_strands) {
    const R = kit.rng(7), c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d');
    x.fillStyle = '#808080'; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 420; i++) { const px = R() * 256, w = 0.6 + R() * 1.6; x.strokeStyle = `rgba(${R() < 0.5 ? '255,255,255' : '0,0,0'},${0.15 + R() * 0.3})`; x.lineWidth = w;
      x.beginPath(); x.moveTo(px, 0); x.bezierCurveTo(px + 6, 90, px - 6, 170, px + 3, 256); x.stroke(); }
    _strands = new THREE.CanvasTexture(c); _strands.wrapS = _strands.wrapT = THREE.RepeatWrapping; _strands.repeat.set(6, 1);
  }
  return new THREE.MeshStandardMaterial({ color, roughness: 0.55, bumpMap: _strands, bumpScale: 1.2 });
}
