// Pixar-like cartoon people: big head, big painted eyes, smiling mouth that talks, sculpted hair, joined limbs,
// hands with fingers, clothes with collars/cuffs/hems. All procedural (no outside assets), deterministic.
// toon(kit, { skin, eyes, hair: 'quiff'|'swoop'|'short'|'long'|'bun'|'bald', hairColor, beard, shirt, stripes, pants,
//             shoes, boots, jacket, tie, sleeves: 'long'|'short', height })
// Same pose controls as kit.character / person.js: rest, arm, breathe, lids, blink, look, brows, say, talk, walk,
// plus hips() (hands on hips) and wave(t).
export function toon(kit, o = {}) {
  const { THREE, std, RoundedBoxGeometry } = kit;
  const skinC = new THREE.Color(o.skin || '#f0c2a0');
  const S = new THREE.MeshPhysicalMaterial({ color: skinC, roughness: 0.48, sheen: 0.4, sheenColor: new THREE.Color('#ffb59a'),
    emissive: skinC.clone().multiplyScalar(0.07) });
  const SH = clothMat(kit, o.shirt || '#ffffff', o.stripes), P = cloth(kit, o.pants || '#c9b9a3', 0.85);
  const JK = o.jacket ? cloth(kit, o.jacket, 0.55) : null, sleeveM = JK || SH;
  const dark = std('#15110f', 0.3);
  const root = new THREE.Group(); root.scale.setScalar((o.height || 1.7) / 1.7);
  const KNEE = 0.38, ANK = 0.37, HIP_Y = 0.055 + KNEE + ANK + 0.05;
  const hips = new THREE.Group(); hips.position.y = HIP_Y; root.add(hips);
  const spine = new THREE.Group(); hips.add(spine);
  const V2 = (a) => a.map(p => new THREE.Vector2(p[0], p[1]));
  const lathe = (pts, m, sz = 0.66, a0 = 0, al = Math.PI * 2) => { const x = new THREE.Mesh(new THREE.LatheGeometry(V2(pts), 48, a0, al), m); x.scale.z = sz; return x; };
  // body
  const torso = lathe([[0, -0.05], [0.135, -0.045], [0.14, 0.05], [0.13, 0.17], [0.145, 0.3], [0.165, 0.38], [0.15, 0.43], [0.09, 0.47], [0.05, 0.48], [0, 0.485]], SH, 0.64); spine.add(torso);
  const pelvis = lathe([[0, -0.16], [0.11, -0.15], [0.142, -0.07], [0.142, 0.01], [0, 0.02]], P, 0.66); spine.add(pelvis);
  if (!JK && !o.tucked) { const hem = new THREE.Mesh(new THREE.TorusGeometry(0.142, 0.008, 6, 48), SH); hem.rotation.x = Math.PI / 2; hem.scale.y = 0.66; hem.position.y = -0.04; spine.add(hem); }
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.052, 0.01, 8, 32), SH); collar.rotation.x = Math.PI / 2 - 0.25; collar.position.set(0, 0.475, 0.005); spine.add(collar);
  if (JK) {   // open jacket: lathe shell with a gap at the front, lapels, hem
    const gap = 0.36, jk = lathe([[0.158, -0.22], [0.153, -0.12], [0.152, 0.05], [0.142, 0.17], [0.157, 0.3], [0.176, 0.385], [0.16, 0.44], [0.1, 0.48], [0.07, 0.49]], JK, 0.68, gap / 2, Math.PI * 2 - gap);
    JK.side = THREE.DoubleSide; spine.add(jk);
    for (const s of [-1, 1]) {   // lapel / zip edge strips
      const e = new THREE.Mesh(new THREE.CapsuleGeometry(0.009, 0.5, 4, 8), JK); e.position.set(s * 0.035, 0.17, 0.1); e.rotation.z = -s * 0.04; spine.add(e);
      const col = new THREE.Mesh(new THREE.CapsuleGeometry(0.02, 0.07, 4, 10), JK); col.position.set(s * 0.06, 0.475, 0.03); col.rotation.set(0.3, 0, s * 0.9); spine.add(col);
    }
    if (o.jacketPocket !== false) for (const s of [-1, 1]) { const pk = new THREE.Mesh(new RoundedBoxGeometry(0.07, 0.008, 0.02, 2, 0.003), JK); pk.position.set(s * 0.085, 0.02, 0.1); pk.rotation.y = -s * 0.5; spine.add(pk); }
  }
  if (o.tie) { const t = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.26, 4), std(o.tie, 0.5)); t.rotation.x = Math.PI; t.rotation.y = Math.PI / 4; t.scale.z = 0.3; t.position.set(0, 0.33, 0.095); spine.add(t); }
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.143, 0.143, 0.025, 40), std(o.belt || '#3a2a20', 0.5)); belt.scale.z = 0.66; belt.position.y = -0.005; belt.visible = !!o.tucked; spine.add(belt);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.05, 0.08, 20), S); neck.position.y = 0.5; spine.add(neck);
  // head
  const head = new THREE.Group(); head.position.y = 0.515; head.scale.setScalar(o.headScale || 1.32); spine.add(head);
  const HR = 0.142;
  // one smooth head shape (no seams): sphere with the lower half pulled down and forward into cheeks and chin
  const hg = new THREE.SphereGeometry(HR, 72, 48), HP = hg.attributes.position, hv = new THREE.Vector3();
  for (let i = 0; i < HP.count; i++) { hv.fromBufferAttribute(HP, i); const n = hv.clone().normalize(), t = Math.max(0, 0.08 - n.y) / 1.08;
    hv.y -= 0.03 * t; hv.z += 0.03 * t * Math.max(0, n.z + 0.35); hv.x *= 1 - 0.1 * t * t; HP.setXYZ(i, hv.x, hv.y, hv.z); }
  hg.computeVertexNormals();
  const skull = new THREE.Mesh(hg, S); skull.scale.set(0.93, 1.0, 0.95); skull.position.y = 0.16; head.add(skull);
  for (const s of [-1, 1]) { const ear = new THREE.Mesh(new THREE.SphereGeometry(0.03, 20, 14), S); ear.scale.set(0.5, 1, 0.75); ear.position.set(s * 0.13, 0.15, 0.0); head.add(ear); }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.026, 20, 14), S); nose.scale.set(1.05, 0.9, 1.0); nose.position.set(0, 0.128, 0.138); head.add(nose);
    // eyes: spheres with a painted iris (rotate the sphere to look)
  const face = { eyes: [], lids: [], lower: [], brows: [], pupils: [] };
  const eyeMat = new THREE.MeshPhysicalMaterial({ map: eyeTex(kit, o.eyes || '#5a3a22'), roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05 });
  const ER = 0.034;
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(0.05 * s, 0.168, 0.1); head.add(eg);
    const ball = new THREE.Mesh(new THREE.SphereGeometry(ER, 32, 24), eyeMat); eg.add(ball);
    const lid = new THREE.Group(); eg.add(lid);
    const lidM = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.07, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), S); lid.add(lidM);
    const lash = new THREE.Mesh(new THREE.TorusGeometry(ER * 1.07, 0.0028, 6, 28, Math.PI), dark); lash.rotation.x = Math.PI / 2; lid.add(lash);
    const lo = new THREE.Mesh(new THREE.SphereGeometry(ER * 1.05, 32, 8, 0, Math.PI * 2, Math.PI * 0.72, Math.PI * 0.28), S); eg.add(lo);
    const br = new THREE.Group(); br.position.set(0.052 * s, 0.214, 0); head.add(br);
    const bp = []; for (let k = 0; k <= 8; k++) { const dx = (k / 8 - 0.5) * 0.062, x = 0.052 * s + dx, y = 0.214 + 0.009 * (1 - (dx / 0.031) ** 2) - s * dx * 0.08;
      const z = 0.135 * Math.sqrt(Math.max(0, 1 - (x / 0.132) ** 2 - ((y - 0.16) / 0.142) ** 2)) + 0.003; bp.push(new THREE.Vector3(dx, y - 0.214, z)); }
    const bt = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(bp), 16, 0.0062, 8), std(o.hairColor || '#3a2616', 0.75)); br.add(bt);
    face.eyes.push(ball); face.lids.push(lid); face.lower.push(lo); face.brows.push(br); face.pupils.push(ball);
  }
  // mouth: smile line + D-shaped open mouth with teeth and tongue, bent to the face curve
  const mouth = new THREE.Group(); mouth.position.set(0, 0.07, 0.127); mouth.rotation.x = -0.18; head.add(mouth);
  const MW = 0.042;
  const innerShape = new THREE.Shape(); innerShape.moveTo(-MW, 0.012); innerShape.quadraticCurveTo(0, -0.004, MW, 0.012); innerShape.quadraticCurveTo(MW * 0.95, -0.045, 0, -0.05); innerShape.quadraticCurveTo(-MW * 0.95, -0.045, -MW, 0.012);
  const bend = (g, R = 0.11) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) - p.getX(i) ** 2 / (2 * R)); g.computeVertexNormals(); return g; };
  const inner = new THREE.Mesh(bend(new THREE.ExtrudeGeometry(innerShape, { depth: 0.006, bevelEnabled: false, curveSegments: 16 })), std('#5a1d22', 0.6)); mouth.add(inner);
  const tS = new THREE.Shape(); tS.moveTo(-MW * 0.85, 0.0095); tS.quadraticCurveTo(0, -0.0045, MW * 0.85, 0.0095); tS.lineTo(MW * 0.8, -0.004); tS.quadraticCurveTo(0, -0.016, -MW * 0.8, -0.004); tS.lineTo(-MW * 0.85, 0.0095);
  const teeth = new THREE.Mesh(bend(new THREE.ExtrudeGeometry(tS, { depth: 0.003, bevelEnabled: false, curveSegments: 12 })), std('#fbfaf6', 0.25)); teeth.position.z = 0.0045; inner.add(teeth);
  const tongue = new THREE.Mesh(new THREE.SphereGeometry(0.022, 20, 12), std('#d8606a', 0.5)); tongue.scale.set(1.1, 0.4, 0.3); tongue.position.set(0, -0.036, -0.004); inner.add(tongue);
  const lineCurve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-MW, 0.012, 0), new THREE.Vector3(0, -0.004, 0), new THREE.Vector3(MW, 0.012, 0));
  const lip = new THREE.Mesh(bend(new THREE.TubeGeometry(lineCurve, 20, 0.0032, 6)), std(o.beard ? '#3a1c18' : '#8a4038', 0.5)); lip.position.z = 0.004; mouth.add(lip);
  const lowLip = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, 0.03, 4, 10), S); lowLip.rotation.z = Math.PI / 2; lowLip.position.set(0, -0.02, -0.004); mouth.add(lowLip); lowLip.visible = false;
  // hair
  const hair = o.hair || 'short', HC = hairMat(kit, o.hairColor || '#3a2616');
  if (hair !== 'bald') {
    const long = hair === 'long' || hair === 'bun', TC = Math.PI * 0.5;
    const g = new THREE.SphereGeometry(HR * 1.05, 72, 36, 0, Math.PI * 2, 0, TC), P3 = g.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < P3.count; i++) {
      v.fromBufferAttribute(P3, i); const n = v.clone().normalize();
      const az = Math.atan2(n.x, n.z), fr = Math.max(0, Math.cos(az)), bk = Math.max(0, -Math.cos(az)), sd = Math.abs(Math.sin(az));
      const r = Math.acos(Math.min(1, n.y)) / TC;
      const tmax = Math.PI * (0.47 - 0.19 * fr ** 2 + (long ? 0.12 : 0.08) * bk - 0.02 * sd);
      const th = r * tmax; let lift = 0, R0 = HR * 1.05;
      if (hair === 'quiff') lift = 0.06 * fr ** 1.4 * Math.pow(r, 0.55) * (1 - Math.pow(r, 3)) + 0.012 * (1 - r);
      if (hair === 'swoop') lift = 0.035 * Math.max(0, Math.cos(az - 0.5)) ** 1.5 * Math.pow(r, 0.6) * (1 - Math.pow(r, 3)) + 0.018 * (1 - r);
      if (hair === 'short') lift = 0.012 * (1 - r * r);
      if (long) lift = 0.014 * (1 - r * r);
      // sculpted clumps: soft ridges running back from the hairline
      lift += 0.004 * Math.sin(az * 9 + r * 3) * r;
      const rr = R0 + lift, sn = Math.sin(th);
      v.set(rr * sn * Math.sin(az), rr * Math.cos(th), rr * sn * Math.cos(az));
      if (hair === 'quiff') v.z += lift * 0.55;
      if (hair === 'swoop') { v.z += lift * 0.4; v.x += lift * 0.4; }
      P3.setXYZ(i, v.x, v.y, v.z);
    }
    g.computeVertexNormals();
    const cap = new THREE.Mesh(g, HC); cap.scale.set(0.95, 1.0, 0.97); cap.position.set(0, 0.162, -0.004); head.add(cap);
    if (hair === 'long') { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.115, 0.17, 8, 24), HC); b.scale.set(1.1, 1, 0.6); b.position.set(0, 0.06, -0.06); head.add(b);
      for (const s of [-1, 1]) { const sdh = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.16, 6, 14), HC); sdh.position.set(s * 0.12, 0.08, 0.02); sdh.rotation.z = s * 0.1; head.add(sdh); } }
    if (hair === 'bun') { const b = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), HC); b.position.set(0, 0.3, -0.07); head.add(b); }
  }
  if (o.beard) {   // trimmed beard following the jaw + moustache
    const bm = hairMat(kit, o.hairColor || '#2a1d14', 0.9);
    const bg = new THREE.SphereGeometry(0.117, 64, 32, 0, Math.PI * 2, Math.PI * 0.3, Math.PI * 0.62), BP = bg.attributes.position, w = new THREE.Vector3();
    for (let i = 0; i < BP.count; i++) { w.fromBufferAttribute(BP, i); const n = w.clone().normalize(), az = Math.atan2(n.x, n.z), th = Math.acos(n.y) / Math.PI;
      const line = 0.36 + 0.13 * Math.cos(az) ** 2 * (Math.cos(az) > 0 ? 1 : 0);      // beard edge: high at the sideburns, down to the mouth corners
      const k = Math.min(1, Math.max(0, (th - line) / 0.025)); w.multiplyScalar(0.86 + 0.14 * k); BP.setXYZ(i, w.x, w.y, w.z); }
    bg.computeVertexNormals();
    const bd = new THREE.Mesh(bg, bm); bd.scale.set(1.0, 0.9, 1.0); bd.position.set(0, 0.097, 0.024); head.add(bd);
    for (const s of [-1, 1]) { const sb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 14, 0, Math.PI * 2, 0, Math.PI * 0.6), bm); sb.scale.set(0.35, 1.1, 0.9); sb.position.set(s * 0.118, 0.12, -0.01); sb.rotation.z = s * 0.2; head.add(sb); }
    const mc = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-0.038, -0.006, 0), new THREE.Vector3(0, 0.012, 0.004), new THREE.Vector3(0.038, -0.006, 0));
    const mu = new THREE.Mesh(bend(new THREE.TubeGeometry(mc, 16, 0.0075, 8)), bm); mu.position.set(0, 0.093, 0.137); head.add(mu);
    mouth.position.z = 0.138; lowLip.visible = false;
  }
  // limbs: joined (joint spheres match radii), sleeves with cuffs, hands with fingers
  const limb = (r1, len, m) => { const x = new THREE.Mesh(new THREE.CapsuleGeometry(r1, len, 6, 18), m); x.position.y = -len / 2 - r1 * 0.15; return x; };
  const arms = [], legs = [], parts = { torso, skull, upper: [], fore: [], nose, mouth };
  const shortS = o.sleeves === 'short' && !JK;
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.158 * s, 0.4, 0); spine.add(sh);
    sh.add(new THREE.Mesh(new THREE.SphereGeometry(0.05, 20, 14), sleeveM));
    const ua = limb(0.046, 0.2, sleeveM); sh.add(ua); parts.upper.push(ua);
    const el = new THREE.Group(); el.position.y = -0.25; sh.add(el);
    if (shortS) { ua.scale.y = 0.45; ua.position.y = -0.055; const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.047, 0.007, 6, 24), sleeveM); cuff.rotation.x = Math.PI / 2; cuff.position.y = -0.11; sh.add(cuff);
      const sk = limb(0.036, 0.14, S); sk.position.y = -0.18; sh.add(sk); }
    el.add(new THREE.Mesh(new THREE.SphereGeometry(shortS ? 0.035 : 0.043, 16, 12), shortS ? S : sleeveM));
    const fa = limb(shortS ? 0.033 : 0.04, 0.17, shortS ? S : sleeveM); el.add(fa); parts.fore.push(fa);
    if (!shortS) { const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.039, 0.008, 6, 24), JK || SH); cuff.rotation.x = Math.PI / 2; cuff.position.y = -0.215; el.add(cuff); }
    const wr = new THREE.Group(); wr.position.y = -0.235; el.add(wr);
    wr.add(new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.028, 0.04, 14), S));
    const palm = new THREE.Mesh(new RoundedBoxGeometry(0.075, 0.08, 0.032, 3, 0.014), S); palm.position.y = -0.055; wr.add(palm);
    const fingers = [];
    for (let k = 0; k < 4; k++) { const f = new THREE.Group(); f.position.set((k - 1.5) * 0.018 * -s, -0.09, 0); wr.add(f);
      const fm = new THREE.Mesh(new THREE.CapsuleGeometry(0.0085, 0.038 - Math.abs(k - 1.2) * 0.005, 4, 8), S); fm.position.y = -0.02; f.add(fm); f.rotation.x = -0.25; fingers.push(f); }
    const th = new THREE.Mesh(new THREE.CapsuleGeometry(0.0095, 0.03, 4, 8), S); th.position.set(0.038 * -s, -0.05, 0.016); th.rotation.set(0.5, 0, -0.6 * s); wr.add(th);
    arms.push({ sh, el, wr, fingers });
    const hp = new THREE.Group(); hp.position.set(0.075 * s, -0.08, 0); hips.add(hp);
    hp.add(new THREE.Mesh(new THREE.SphereGeometry(0.066, 18, 12), P));
    hp.add(limb(0.064, KNEE - 0.07, P));
    const kn = new THREE.Group(); kn.position.y = -KNEE; hp.add(kn);
    kn.add(new THREE.Mesh(new THREE.SphereGeometry(0.054, 16, 12), P));
    const shin = limb(0.052, ANK - 0.06, o.boots ? std(o.boots, 0.35) : P); kn.add(shin);
    const an = new THREE.Group(); an.position.y = -ANK; kn.add(an);
    addShoe(kit, an, o, s);
    legs.push({ hp, kn });
  }
  root.traverse(x => { if (x.isMesh) { x.castShadow = true; x.receiveShadow = true; } });
  const lerp = (a, b, k) => a + (b - a) * k, cl = (x) => Math.max(0, Math.min(1, x));
  const c = { root, hips, spine, head, arms, legs, face, parts, mouth: { inner, lip, teeth } };
  c.rest = () => { arms.forEach(({ sh, el, wr }, i) => { const s = i ? 1 : -1; sh.rotation.set(0.05, 0, 0.12 * s); el.rotation.set(-0.15, 0, 0); wr.rotation.set(0, 0, 0); });
    legs.forEach(({ hp, kn }) => { hp.rotation.set(0, 0, 0); kn.rotation.set(0, 0, 0); }); spine.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0); hips.position.y = HIP_Y; };
  c.arm = (side, raise, fwd, bend = 0.3, twist = 0) => { const s = side ? 1 : -1, a = arms[side]; a.sh.rotation.set(-fwd, twist * s, raise * s); a.el.rotation.set(-bend, 0, 0); };
  c.hipsPose = () => arms.forEach(({ sh, el, wr }, i) => { const s = i ? 1 : -1; sh.rotation.set(-0.1, 0, 0.75 * s); el.rotation.set(-0.35, 0, -1.65 * s); wr.rotation.set(0, 0, 0.3 * s); });
  c.wave = (t, side = 1) => { const s = side ? 1 : -1, a = arms[side]; a.sh.rotation.set(-0.2, 0, 2.5 * s); a.el.rotation.set(0, 0, 0.5 * s + Math.sin(t * 9) * 0.35 * s); };
  c.breathe = (t) => { spine.scale.y = 1 + 0.008 * Math.sin(t * 2.4); };
  c.lids = (k) => face.lids.forEach(l => { l.rotation.x = lerp(-0.85, 1.4, cl(k)); });
  c.blink = (t, period = 3.1, phase = 0) => c.lids(((t + phase) % period) > period - 0.13 ? 1 : 0);
  c.look = (x, y) => face.eyes.forEach(e => { e.rotation.set(-y * 0.35, x * 0.4, 0); });
  c.brows = (up = 0, tilt = 0) => face.brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = 0.214 + up * 0.012; b.rotation.z = s * tilt * 0.25; });
  c.say = (open = 0, smile = 0.6) => {
    const k = Math.max(0, open); inner.visible = k > 0.04; inner.scale.set(1 - k * 0.15 + smile * 0.1, Math.max(0.05, k), 1);
    lip.visible = true; lip.scale.set(1 + smile * 0.15, smile >= 0 ? 0.4 + smile * 0.9 : -0.6, 1); lip.position.y = smile >= 0 ? 0 : -0.01;
    };
  c.talk = (t, on = 1, smile = 0.6) => { const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)); c.say(on * (0.15 + 0.85 * v), smile);
    head.rotation.x = 0.045 * Math.sin(t * 5.1) * on; head.rotation.z += 0.03 * Math.sin(t * 3.3) * on; c.brows(0.25 * on * Math.max(0, Math.sin(t * 2.2))); };
  c.walk = (t, speed = 1, amp = 1) => { const p = t * 7 * speed;
    legs.forEach(({ hp, kn }, i) => { const ph = p + i * Math.PI; hp.rotation.x = Math.sin(ph) * 0.45 * amp; kn.rotation.x = Math.max(0, -Math.sin(ph + 0.9)) * 0.85 * amp; });
    arms.forEach(({ sh, el }, i) => { const s = i ? 1 : -1; sh.rotation.set(Math.sin(p + i * Math.PI) * 0.4 * amp, 0, 0.1 * s); el.rotation.x = -0.3; });
    hips.position.y = HIP_Y + Math.abs(Math.cos(p)) * 0.022 * amp; spine.rotation.y = Math.sin(p) * 0.07 * amp; };
  c.rest(); c.say(0, 0.7); c.lids(0); c.look(0, 0); c.brows(0);
  return c;
}
// the channel owner in this style (from his photos): tan skin, dark swept-up quiff, trimmed beard, brown eyes
export const OWNER_TOON = { skin: '#c99072', eyes: '#3b2414', hair: 'quiff', hairColor: '#1d1612', beard: true, height: 1.76 };

function addShoe(kit, an, o, s) {
  const { THREE, std, RoundedBoxGeometry } = kit;
  if (o.boots) {
    const bm = std(o.boots, 0.35), b = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.056, 0.16, 20), bm); b.position.y = 0.04; an.add(b);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.009, 6, 24), std('#e8e8e8', 0.4)); rim.rotation.x = Math.PI / 2; rim.position.y = 0.12; an.add(rim);
    const toe = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.08, 0.2, 3, 0.035), bm); toe.position.set(0, -0.025, 0.04); an.add(toe);
    const sole = new THREE.Mesh(new RoundedBoxGeometry(0.115, 0.02, 0.205, 2, 0.008), std('#e8e8e8', 0.6)); sole.position.set(0, -0.065, 0.04); an.add(sole);
    return;
  }
  const sm = std(o.shoes || '#2a2420', 0.45);
  const up = new THREE.Mesh(new THREE.SphereGeometry(0.06, 20, 14), sm); up.scale.set(0.95, 0.75, 1.9); up.position.set(0, -0.02, 0.05); an.add(up);
  const sole = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.022, 0.235, 2, 0.009), std(o.sole || '#f1efe9', 0.6)); sole.position.set(0, -0.06, 0.05); an.add(sole);
}
function cloth(kit, color, rough = 0.8) {
  const { THREE } = kit;
  return new THREE.MeshPhysicalMaterial({ color, roughness: rough, sheen: 0.6, sheenRoughness: 0.6, sheenColor: new THREE.Color(color).lerp(new THREE.Color('#ffffff'), 0.4) });
}
function clothMat(kit, color, stripes) {
  if (!stripes) return cloth(kit, color);
  const { THREE } = kit, c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d');
  x.fillStyle = color; x.fillRect(0, 0, 64, 256); x.fillStyle = stripes;
  for (let y = 0; y < 256; y += 32) x.fillRect(0, y, 64, 14);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 3);
  const m = cloth(kit, '#ffffff'); m.map = t; return m;
}
function eyeTex(kit, iris) {
  const { THREE } = kit, W = 512, H = 256, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#fbfbf8'; x.fillRect(0, 0, W, H);
  const cx = W * 0.25, cy = H * 0.5, r = H * 0.2;     // +z of a SphereGeometry is u=0.25 (we turn the ball so it faces forward)
  const g = x.createRadialGradient(cx, cy, r * 0.2, cx, cy, r);
  const ic = new THREE.Color(iris); const light = ic.clone().lerp(new THREE.Color('#ffffff'), 0.35).getStyle(), deep = ic.clone().multiplyScalar(0.6).getStyle();
  g.addColorStop(0, light); g.addColorStop(0.75, ic.getStyle()); g.addColorStop(1, deep);
  x.fillStyle = g; x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.fill();
  x.strokeStyle = 'rgba(0,0,0,0.55)'; x.lineWidth = r * 0.1; x.stroke();
  x.fillStyle = '#0b0807'; x.beginPath(); x.arc(cx, cy, r * 0.45, 0, Math.PI * 2); x.fill();
  x.fillStyle = '#ffffff'; x.beginPath(); x.arc(cx - r * 0.3, cy - r * 0.35, r * 0.17, 0, Math.PI * 2); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
let _strands = null;
function hairMat(kit, color, rough = 0.5) {
  const { THREE } = kit;
  if (!_strands) {
    const R = kit.rng(11), c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d');
    x.fillStyle = '#808080'; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 300; i++) { const px = R() * 256; x.strokeStyle = `rgba(${R() < 0.5 ? '255,255,255' : '0,0,0'},${0.1 + R() * 0.25})`; x.lineWidth = 1 + R() * 3;
      x.beginPath(); x.moveTo(px, 0); x.bezierCurveTo(px + 8, 90, px - 8, 170, px + 4, 256); x.stroke(); }
    _strands = new THREE.CanvasTexture(c); _strands.wrapS = _strands.wrapT = THREE.RepeatWrapping; _strands.repeat.set(5, 1);
  }
  return new THREE.MeshPhysicalMaterial({ color, roughness: rough, bumpMap: _strands, bumpScale: 0.8, sheen: 0.5, sheenColor: new THREE.Color(color).lerp(new THREE.Color('#ffffff'), 0.5) });
}
