// The channel host: a cartoon 3D version of the owner (from his photos, 9 Dec 2026): medium-tan skin,
// tall swept-back dark hair with short sides, short full dark beard + moustache, thick brows, brown eyes, slim build.
// Outfits: 'tee' (black t-shirt), 'jacket' (black jacket over a navy shirt), 'formal' (light blue shirt).
// Same pose controls as kit.character (arm, walk, talk, say, blink, look, brows, breathe).
export function host(kit, { outfit = 'jacket', scale = 1 } = {}) {
  const { THREE, std, character } = kit;
  const skin = '#c68e6c', hairC = '#17120f', beardC = '#1d1613';
  const shirt = { tee: '#151517', jacket: '#232a45', formal: '#a9c8ec' }[outfit];
  const c = character({ skin, shirt, pants: outfit === 'formal' ? '#2b2f3a' : '#1b1d22', hair: hairC, hat: 'none', scale });
  const H = c.head, hairM = std(hairC, 0.6), beardM = std(beardC, 0.95);
  // face shape: a bit longer, slimmer body
  c.parts.skull.scale.set(0.97, 1.1, 0.98);
  c.parts.torso.scale.x = 0.9;
  // hair: cap + tall swept-back quiff (streaked) + short faded sides
  const streak = (() => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const g = cv.getContext('2d');
    g.fillStyle = '#2a211b'; g.fillRect(0, 0, 64, 256);
    for (let i = 0; i < 40; i++) { g.strokeStyle = i % 3 ? '#120e0b' : '#3a2e26'; g.lineWidth = 1 + (i % 3); g.beginPath();
      const x = (i * 37) % 64; g.moveTo(x, 0); g.bezierCurveTo(x + 6, 80, x - 6, 170, x + 3, 256); g.stroke(); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 1); return t; })();
  const quiffM = new THREE.MeshStandardMaterial({ color: '#ffffff', map: streak, roughness: 0.45, metalness: 0.05 });
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.285, 48, 20, 0, Math.PI * 2, 0, Math.PI * 0.36), quiffM);
  cap.position.set(0, 0.275, -0.015); cap.scale.set(0.98, 1.12, 1.0); cap.rotation.x = -0.1; H.add(cap);
  // quiff: a swept volume, tallest just behind the hairline, flowing back
  const qShape = [[0.0, 0.0], [0.17, 0.02], [0.2, 0.09], [0.17, 0.17], [0.09, 0.21], [0.0, 0.215]].map(p => new THREE.Vector2(p[0], p[1]));
  for (const [y, z, sx, sy, sz, rx] of [[0.47, 0.1, 1.0, 1.0, 0.85, -0.35], [0.5, 0.0, 1.05, 0.95, 0.95, -0.1], [0.49, -0.1, 1.0, 0.8, 0.9, 0.2], [0.44, -0.19, 0.95, 0.6, 0.8, 0.5]]) {
    const q = new THREE.Mesh(new THREE.LatheGeometry(qShape, 28), quiffM); q.position.set(0, y, z); q.scale.set(sx * 1.25, sy, sz * 0.8); q.rotation.x = rx; H.add(q);
  }
  // beard: short and trimmed. A shell over the lower face whose outline is painted into an alpha mask:
  // sideburns at the ears, a diagonal cheek line down to the mouth corners, moustache and chin
  const mask = (() => { const W = 512, Hh = 256, cv = document.createElement('canvas'); cv.width = W; cv.height = Hh; const g = cv.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, Hh);
    for (let i = 0; i <= 64; i++) { const u = i / 64, d = Math.abs(u - 0.5) * 2;           // d: 0 = chin centre, 1 = ear
      let top = d > 0.8 ? 0.02 : d > 0.32 ? 0.02 + (0.8 - d) / 0.48 * 0.5 : 0.52 - (0.32 - d) / 0.32 * 0.2;   // cheek line, rising to the moustache
      top += Math.sin(i * 2.7) * 0.008; g.lineTo(u * W, top * Hh); }
    g.lineTo(W, Hh); g.closePath(); g.fill();
    // keep a gap between moustache and the lower beard at the mouth corners (skin), like the photos
    g.fillStyle = '#000'; for (const x of [0.405, 0.595]) { g.beginPath(); g.ellipse(x * W, 0.47 * Hh, 0.02 * W, 0.05 * Hh, 0, 0, 7); g.fill(); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.NoColorSpace; return t; })();
  const bm = new THREE.MeshStandardMaterial({ color: (window.__beardDebug ? '#ff0000' : beardC), roughness: 0.95, alphaMap: mask, alphaTest: 0.5 });
  const beard = new THREE.Mesh(new THREE.SphereGeometry(0.279, 64, 32, 0, Math.PI, Math.PI * 0.47, Math.PI * 0.45), bm);
  beard.position.y = 0.26; beard.scale.set(0.985, 1.11, 1.0); H.add(beard);
  const chin = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), beardM); chin.scale.set(1.2, 0.7, 0.6); chin.position.set(0, 0.03, 0.21); H.add(chin);
  // mouth in front of the beard, with lips
  const m = c.parts.mouth; m.position.set(0, 0.125, 0.274);
  c.mouth.smile.material = std('#7a4a3e', 0.5);
  // eyes: brown irises with black pupils; thicker, straighter brows
  c.face.pupils.forEach(p => { p.material = std('#3b2418', 0.25); p.scale.setScalar(1.05);
    const pp = new THREE.Mesh(new THREE.SphereGeometry(0.018, 12, 10), std('#050505', 0.2)); pp.position.z = 0.02; p.add(pp); });
  c.face.brows.forEach((b, i) => { b.scale.set(1.25, 1.5, 1.2); b.material = hairM; });
  c.parts.nose.scale.set(1.0, 1.05, 1.25);
  // outfits
  if (outfit === 'tee') {
    c.parts.fore.forEach(f => f.material = std(skin, 0.55)); c.parts.cuffs.forEach(f => f.visible = false);
    const neck = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.018, 8, 24), std('#151517', 0.8)); neck.rotation.x = Math.PI / 2; neck.position.y = 0.6; c.spine.add(neck);
    for (const u of c.parts.upper) { u.scale.set(1.08, 0.75, 1.08); u.position.y += 0.03; }
    // bare upper-arm skin under the short sleeve
    c.arms.forEach(a => { const sk = new THREE.Mesh(new THREE.CapsuleGeometry(0.056, 0.12, 6, 12), std(skin, 0.55)); sk.position.y = -0.27; a.sh.add(sk); });
  }
  if (outfit === 'jacket') {
    const jm = std('#1a1a1c', 0.55, 0.05);
    const prof = [[0, -0.07], [0.205, -0.07], [0.25, 0.05], [0.265, 0.25], [0.27, 0.45], [0.235, 0.56], [0.13, 0.63]].map(p => new THREE.Vector2(p[0], p[1]));
    const jk = new THREE.Mesh(new THREE.LatheGeometry(prof, 36, Math.PI * 0.09, Math.PI * 1.82), jm); jk.scale.set(0.9, 1, 0.74); c.spine.add(jk);
    c.parts.upper.concat(c.parts.fore, c.parts.cuffs).forEach(x => x.material = jm);
    for (const s of [-1, 1]) {                    // collar flaps + silver studs
      const col = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.12, 0.02), jm); col.position.set(0.07 * s, 0.6, 0.15); col.rotation.set(-0.3, 0, 0.5 * s); c.spine.add(col);
      for (const y of [0.42, 0.25]) { const st = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 8), std('#c7ccd1', 0.25, 1)); st.position.set(0.12 * s, y, 0.2); c.spine.add(st); }
    }
  }
  if (outfit === 'formal') {
    const sm = std('#a9c8ec', 0.7);
    for (const s of [-1, 1]) { const col = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.08, 0.015), sm); col.position.set(0.065 * s, 0.6, 0.15); col.rotation.set(-0.5, 0, 0.6 * s); c.spine.add(col); }
    for (const y of [0.2, 0.32, 0.44]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.01, 8, 6), std('#eef3f8', 0.3)); b.position.set(0, y, 0.188); c.spine.add(b); }
  }
  c.hostParts = { cap, beard, chin, quiff: H.children.filter(o => o.geometry && o.geometry.type === 'LatheGeometry') };
  c.root.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return c;
}
