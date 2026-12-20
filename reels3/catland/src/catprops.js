// props for "Why Do Cats Always Land On Their Feet": cartoon tabby cat with a two-part twisting body,
// balcony/building, city towers, speed gauge, mini cat icons, window
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

let _gt; const gtex = () => (_gt = _gt || glowTexture());
const std = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, ...o });
const phys = (c, o = {}) => new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.4, ...o });
function sph(r, mat, pos = [0, 0, 0], sc = [1, 1, 1], seg = 32) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.max(12, seg >> 1)), mat);
  m.position.set(...pos); m.scale.set(...sc); m.castShadow = true; return m;
}

// orange tabby fur: stripes along u, soft noise, white belly band near the bottom pole
function tabbyTex(seed = 3, { base = '#f39a3c', dark = '#b85a14', belly = true, stripes = 9, top = 1 } = {}) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const x = c.getContext('2d');
  const R = rng(seed);
  x.fillStyle = base; x.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < stripes; i++) {
    const u = (i / stripes) * 1024 + R() * 20, w = 22 + R() * 18;
    const gr = x.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, dark); gr.addColorStop(top * 0.55, dark); gr.addColorStop(Math.min(1, top * 0.55 + 0.25), base); gr.addColorStop(1, base);
    x.fillStyle = gr; x.globalAlpha = 0.7;
    x.beginPath();
    for (let y = 0; y <= 512; y += 16) { const xx = u + Math.sin(y * 0.02 + i) * 10; y === 0 ? x.moveTo(xx, y) : x.lineTo(xx, y); }
    for (let y = 512; y >= 0; y -= 16) { const xx = u + w * (0.6 + 0.4 * Math.sin(y * 0.012)) + Math.sin(y * 0.02 + i) * 10; x.lineTo(xx, y); }
    x.fill();
  }
  x.globalAlpha = 1;
  if (belly) { const g = x.createLinearGradient(0, 330, 0, 512); g.addColorStop(0, 'rgba(255,246,232,0)'); g.addColorStop(0.35, 'rgba(255,246,232,1)'); x.fillStyle = g; x.fillRect(0, 330, 1024, 182); }
  for (let i = 0; i < 9000; i++) { x.fillStyle = `rgba(${R() < 0.5 ? '255,230,200' : '90,40,10'},${0.08 + R() * 0.1})`; x.fillRect(R() * 1024, R() * 512, 2, 6); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// Cat: spine along +z (head forward), legs down. Body = front half + back half that can twist around the spine.
// set({twistF, twistB, bend, tuckF, tuckB, spread, head:[p,y,r], blink, wide, earsBack, mouth, tailCurl, tailUp, t, walk, look})
export function makeCat({ seed = 3, base = '#f39a3c', dark = '#b85a14', eye = 0x6fc23a } = {}) {
  const fur = phys(0xffffff, { map: tabbyTex(seed, { base, dark }), roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffe2bf), sheenRoughness: 0.5 });
  const headFur = phys(0xffffff, { map: tabbyTex(seed + 2, { base, dark, belly: false, stripes: 14, top: 0.5 }), roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffe2bf), sheenRoughness: 0.5 });
  const furPlain = phys(0xffffff, { map: tabbyTex(seed + 1, { base, dark, belly: false, stripes: 0 }), roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffe2bf), sheenRoughness: 0.5 });
  const white = phys(0xfff6e8, { roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffffff) });
  const pink = phys(0xff8fa3, { roughness: 0.5 });
  const root = new THREE.Group();
  const body = new THREE.Group(); body.position.y = 0.2; root.add(body);
  const front = new THREE.Group(); const back = new THREE.Group(); body.add(front, back);
  // halves (rotate the striped sphere so stripes wrap over the back)
  const fT = sph(0.085, fur, [0, 0.0, 0.07], [0.95, 1.0, 1.25]); fT.rotation.z = 0; front.add(fT);
  const chest = sph(0.06, white, [0, -0.015, 0.13], [1.05, 1.1, 0.8]); front.add(chest);
  const bT = sph(0.09, fur, [0, 0.005, -0.07], [0.98, 1.02, 1.3]); back.add(bT);
  // legs: hip group -> upper -> knee group -> lower + paw
  const legs = {};
  const leg = (k, parent, x, z, upper, lower, isBack) => {
    const hip = new THREE.Group(); hip.position.set(x, -0.035, z); parent.add(hip);
    hip.add(sph(isBack ? 0.05 : 0.04, furPlain, [0, -0.01, isBack ? -0.01 : 0], [1, 1.25, 1.2], 20));
    const up = new THREE.Mesh(new THREE.CapsuleGeometry(0.028, upper, 6, 16), furPlain); up.position.y = -upper / 2; hip.add(up);
    const knee = new THREE.Group(); knee.position.set(0, -upper, 0); hip.add(knee);
    const lo = new THREE.Mesh(new THREE.CapsuleGeometry(0.023, lower, 6, 16), furPlain); lo.position.y = -lower / 2; knee.add(lo);
    const paw = sph(0.03, white, [0, -lower, 0.012], [1, 0.6, 1.25], 20); knee.add(paw);
    legs[k] = { hip, knee, paw };
  };
  leg('fl', front, 0.045, 0.12, 0.07, 0.07, false); leg('fr', front, -0.045, 0.12, 0.07, 0.07, false);
  leg('bl', back, 0.05, -0.12, 0.075, 0.075, true); leg('br', back, -0.05, -0.12, 0.075, 0.075, true);
  // tail: chain of segments
  const tail = new THREE.Group(); tail.position.set(0, 0.03, -0.18); back.add(tail);
  const segs = []; let par = tail;
  for (let i = 0; i < 12; i++) {
    const g = new THREE.Group(); g.position.z = i ? -0.026 : 0; par.add(g);
    const r = 0.022 - i * 0.0007;
    g.add(sph(r, i % 3 === 1 ? phys(0xffffff, { color: new THREE.Color(dark), roughness: 0.85 }) : furPlain, [0, 0, -0.013], [1, 1, 1.5], 16));
    segs.push(g); par = g;
  }
  // neck + head
  const neck = new THREE.Group(); neck.position.set(0, 0.04, 0.17); front.add(neck);
  neck.add(sph(0.05, furPlain, [0, 0.02, 0.0], [1, 1.1, 1]));
  const head = new THREE.Group(); head.position.set(0, 0.075, 0.03); neck.add(head);
  const skull = sph(0.095, headFur, [0, 0, 0], [1.08, 0.95, 0.95], 40); skull.rotation.x = -0.5; head.add(skull);
  head.add(sph(0.045, furPlain, [0.055, -0.03, 0.04], [1, 0.8, 0.9]), sph(0.045, furPlain, [-0.055, -0.03, 0.04], [1, 0.8, 0.9]));   // cheeks
  head.add(sph(0.028, white, [0.019, -0.035, 0.083], [1, 0.8, 0.85]), sph(0.028, white, [-0.019, -0.035, 0.083], [1, 0.8, 0.85]));   // muzzle pads
  const chin = sph(0.022, white, [0, -0.058, 0.07], [1, 0.7, 0.9]); head.add(chin);
  head.add(sph(0.011, pink, [0, -0.017, 0.1], [1.3, 0.8, 0.8], 16));   // nose
  const mouth = sph(0.012, std(0x5a1520), [0, -0.05, 0.088], [1.4, 0.1, 0.6], 16); head.add(mouth);
  // whiskers
  const wm = new THREE.MeshBasicMaterial({ color: 0xffffff });
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) {
    const wk = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0006, 0.11, 5), wm);
    wk.position.set(s * 0.075, -0.035 - i * 0.008, 0.075); wk.rotation.z = s * (Math.PI / 2 + (i - 1) * 0.15); wk.rotation.y = s * 0.3; head.add(wk);
  }
  // ears (cones), inner pink
  const ears = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.055, 0.065, -0.005); eg.rotation.z = -s * 0.35; head.add(eg);
    const outer = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.07, 24), furPlain); outer.scale.z = 0.5; outer.position.y = 0.03; outer.castShadow = true; eg.add(outer);
    const inner = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.05, 20), pink); inner.scale.z = 0.3; inner.position.set(0, 0.025, 0.01); eg.add(inner);
    ears.push({ eg, s });
  }
  // eyes: big glossy, slit pupil
  const eyes = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.038, 0.012, 0.072); head.add(eg);
    const ball = sph(0.027, phys(eye, { roughness: 0.08, clearcoat: 1, emissive: eye, emissiveIntensity: 0.15 }), [0, 0, 0], [1, 1, 0.75]); eg.add(ball);
    const pup = sph(0.02, std(0x050505, { roughness: 0.2 }), [0, 0, 0.012], [0.25, 0.95, 0.5]); eg.add(pup);
    const sp = sph(0.006, new THREE.MeshBasicMaterial({ color: 0xffffff }), [0.008, 0.01, 0.02]); eg.add(sp);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.029, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), furPlain); lid.scale.z = 0.8; eg.add(lid);
    eyes.push({ eg, pup, sp, lid, s });
  }
  root.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  const cat = {
    root, body, front, back, head, neck, legs, tail, segs, eyes, ears,
    headPos() { root.updateMatrixWorld(true); return head.getWorldPosition(new THREE.Vector3()); },
    set(o = {}) {
      const t = o.t || 0;
      front.rotation.set(-(o.bend || 0) * 0.5, 0, o.twistF || 0);
      back.rotation.set((o.bend || 0) * 0.5, 0, o.twistB || 0);
      const [hp, hy, hr] = o.head || [0, 0, 0]; head.rotation.set(hp, hy, hr); neck.rotation.x = o.neck || 0;
      // legs: walk cycle, tuck (fold to belly), spread (out sideways, parachute), reach (straight down)
      const w = o.walk || 0, ph = t * 10;
      for (const [k, L] of Object.entries(legs)) {
        const isF = k[0] === 'f', s = k[1] === 'l' ? 1 : -1;
        const tuck = isF ? (o.tuckF || 0) : (o.tuckB || 0), sp = o.spread || 0;
        const wl = Math.sin(ph + (k === 'fl' || k === 'br' ? 0 : Math.PI)) * 0.5 * w;
        L.hip.rotation.set(wl + (isF ? -1.2 : 1.1) * tuck + (isF ? -0.9 : 0.9) * sp, 0, s * 1.1 * sp);
        L.knee.rotation.set((isF ? 1.6 : -1.7) * tuck + (isF ? 0.3 : -0.3) * sp + Math.max(0, -wl) * 0.6, 0, 0);
      }
      // tail: curl (+ sways)
      const cu = o.tailCurl ?? 0.15, upk = o.tailUp ?? 0.4;
      segs.forEach((g, i) => { g.rotation.x = i === 0 ? -upk : -cu * 0.25 + Math.sin(t * 3 - i * 0.5) * 0.04 * (o.sway ?? 1); g.rotation.y = (o.tailSide || 0) * 0.12 + Math.sin(t * 2.2 - i * 0.6) * 0.06 * (o.sway ?? 1); });
      const blink = o.blink || 0, wide = o.wide || 0, look = o.look || [0, 0];
      for (const e of eyes) {
        e.lid.rotation.x = THREE.MathUtils.lerp(-1.75 - wide * 0.25, 0.1, blink);
        e.eg.scale.setScalar(1 + wide * 0.18);
        e.pup.scale.set(0.25 + wide * 0.55, 0.95, 0.5);
        e.pup.position.set(look[0] * 0.007, look[1] * 0.006, 0.012); e.sp.position.set(0.008 + look[0] * 0.007, 0.01 + look[1] * 0.006, 0.02);
      }
      for (const e of ears) e.eg.rotation.set(-(o.earsBack || 0) * 0.9, 0, -e.s * (0.35 + (o.earsBack || 0) * 0.5));
      mouth.scale.set(1.4, 0.1 + (o.mouth || 0) * 1.2, 0.6);
    },
  };
  cat.set({});
  return cat;
}

// apartment block wall with windows + balcony (rail top at y = top)
export function building({ floors = 3, w = 3, floorH = 1.1, color = 0xf1d9b8, top = null } = {}) {
  const g = new THREE.Group();
  const h = floors * floorH;
  const wall = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.3), std(color, { roughness: 0.9 })); wall.position.set(0, h / 2, -0.15); wall.receiveShadow = true; g.add(wall);
  const winM = phys(0x8fd6f0, { roughness: 0.05, metalness: 0.2, clearcoat: 1, emissive: 0x2a6f90, emissiveIntensity: 0.2 });
  const frM = std(0xffffff);
  for (let f = 0; f < floors; f++) for (const x of [-w * 0.3, w * 0.3]) {
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.72, 0.05), frM); fr.position.set(x, f * floorH + 0.55, 0.01); g.add(fr);
    const gl = new THREE.Mesh(new THREE.BoxGeometry(0.54, 0.64, 0.06), winM); gl.position.set(x, f * floorH + 0.55, 0.012); g.add(gl);
  }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
export function balcony(y, w = 1.6, d = 0.6) {
  const g = new THREE.Group();
  const slab = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, d), std(0xe8e2da)); slab.position.set(0, y - 0.04, d / 2); g.add(slab);
  const railM = phys(0x2d3640, { metalness: 0.8, roughness: 0.35 });
  const rail = new THREE.Mesh(new THREE.BoxGeometry(w, 0.05, 0.08), railM); rail.position.set(0, y + 0.9, d - 0.04); g.add(rail);
  for (let i = 0; i <= 10; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.9, 8), railM); b.position.set(-w / 2 + (i / 10) * w, y + 0.45, d - 0.04); g.add(b); }
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.09, 0.2, 20), std(0xd8643a)); pot.position.set(-w / 2 + 0.2, y + 0.1, 0.2); g.add(pot);
  const pl = sph(0.15, std(0x3aa04a), [-w / 2 + 0.2, y + 0.3, 0.2], [1, 1.2, 1]); g.add(pl);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.railY = y + 0.925 + 0.025; g.railZ = d - 0.04;
  return g;
}

// a city of towers (window grid texture); returns group with .towers
export function city({ n = 26, spread = 30, seed = 4, near = 6 } = {}) {
  const R = rng(seed); const g = new THREE.Group();
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d');
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, 128, 256); x.fillStyle = '#7fb7d6';
  for (let r = 0; r < 16; r++) for (let k = 0; k < 4; k++) x.fillRect(8 + k * 30, 6 + r * 16, 20, 10);
  const tex = new THREE.CanvasTexture(c); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.colorSpace = THREE.SRGBColorSpace;
  const cols = [0xf2d7b6, 0xd8e4ef, 0xf6c7a8, 0xe6e0f2, 0xcfe8de, 0xffe6a8];
  for (let i = 0; i < n; i++) {
    const h = 4 + R() * 14, w = 1.6 + R() * 2;
    const t = tex.clone(); t.needsUpdate = true; t.repeat.set(w / 2.2, h / 4);
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, w), std(cols[i % cols.length], { map: t, roughness: 0.85 }));
    const a = R() * Math.PI * 2, r = near + R() * spread;
    m.position.set(Math.cos(a) * r, h / 2, -Math.abs(Math.sin(a)) * r - 2); m.castShadow = true; m.receiveShadow = true; g.add(m);
  }
  return g;
}

// speedometer: .set(kmh) needle 0-200
export function speedo(r = 0.3) {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d');
  x.fillStyle = '#10161f'; x.beginPath(); x.arc(512, 512, 500, 0, 7); x.fill();
  const A0 = Math.PI * 0.75, L = Math.PI * 1.5;
  x.strokeStyle = '#2a3a4c'; x.lineWidth = 50; x.beginPath(); x.arc(512, 512, 400, A0, A0 + L); x.stroke();
  x.fillStyle = '#ffffff'; x.font = '900 70px Montserrat, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let i = 0; i <= 10; i++) {
    const a = A0 + L * i / 10; x.strokeStyle = '#fff'; x.lineWidth = i % 2 ? 6 : 14;
    x.beginPath(); x.moveTo(512 + Math.cos(a) * 370, 512 + Math.sin(a) * 370); x.lineTo(512 + Math.cos(a) * (i % 2 ? 330 : 300), 512 + Math.sin(a) * (i % 2 ? 330 : 300)); x.stroke();
    if (i % 2 === 0) x.fillText(String(i * 20), 512 + Math.cos(a) * 230, 512 + Math.sin(a) * 230);
  }
  x.font = '900 60px Montserrat, sans-serif'; x.fillStyle = '#8fd8ff'; x.fillText('KM/H', 512, 760);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.CircleGeometry(r, 64), new THREE.MeshBasicMaterial({ map: tex })));
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.07, 16, 64), phys(0xc9d2dc, { metalness: 1, roughness: 0.2 })); g.add(rim);
  // glowing arc that fills with speed
  const arcM = new THREE.MeshBasicMaterial({ color: 0xffb02e, toneMapped: false, transparent: true, opacity: 0.95 });
  let arc = null;
  const piv = new THREE.Group(); piv.position.z = 0.01; g.add(piv);
  const needle = new THREE.Mesh(new THREE.BoxGeometry(r * 0.045, r * 0.78, 0.006), new THREE.MeshBasicMaterial({ color: 0xff3b3b, toneMapped: false })); needle.position.y = r * 0.36; piv.add(needle);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.08, r * 0.08, 0.02, 24), std(0x222222)); hub.rotation.x = Math.PI / 2; piv.add(hub);
  g.set = kmh => {
    const v = Math.max(0.001, Math.min(1, kmh / 200));
    piv.rotation.z = -(-Math.PI * 0.75 + v * Math.PI * 1.5);
    if (arc) { g.remove(arc); arc.geometry.dispose(); }
    // canvas angle a (clockwise from +x, y down) -> three angle -a; ring from start to v
    arc = new THREE.Mesh(new THREE.RingGeometry(r * 0.74, r * 0.82, 64, 1, -(A0 + L * v), L * v), arcM); arc.position.z = 0.004; g.add(arc);
  };
  g.set(0); return g;
}

// flat cat icon (head + ears) for the 9-in-10 row
export function catIcon(color = 0xffffff) {
  const s = new THREE.Shape();
  s.moveTo(-0.5, -0.35); s.quadraticCurveTo(-0.62, 0.15, -0.5, 0.6); s.lineTo(-0.22, 0.32); s.quadraticCurveTo(0, 0.4, 0.22, 0.32);
  s.lineTo(0.5, 0.6); s.quadraticCurveTo(0.62, 0.15, 0.5, -0.35); s.quadraticCurveTo(0, -0.62, -0.5, -0.35);
  const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.12, bevelEnabled: true, bevelSize: 0.04, bevelThickness: 0.04, bevelSegments: 3 }), new THREE.MeshStandardMaterial({ color, roughness: 0.4, emissive: color, emissiveIntensity: 0.0 }));
  m.castShadow = true; return m;
}

// wind streaks flying past (for falling shots); .update(t, center, speed)
export function windLines(n = 40, { area = 1.2, len = 0.5, seed = 6 } = {}) {
  const R = rng(seed); const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, depthWrite: false });
  const L = [];
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, len, 4), mat); g.add(m); L.push({ m, x: (R() - 0.5) * area, z: (R() - 0.5) * area, o: R() * 10, sp: 0.6 + R() * 0.8 }); }
  g.update = (t, c, speed = 6) => { for (const l of L) { const y = ((l.o + t * speed * l.sp) % 4) - 2; l.m.position.set(c.x + l.x, c.y + y, c.z + l.z); } };
  return g;
}

// window frame with sliding pane (open 0..1) for the ending
export function slidingWindow(w = 1.2, h = 1.0) {
  const g = new THREE.Group();
  const frM = std(0xffffff, { roughness: 0.5 });
  const bar = (sx, sy, x, y) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, 0.08), frM); m.position.set(x, y, 0); m.castShadow = true; g.add(m); };
  bar(w + 0.1, 0.06, 0, 0); bar(w + 0.1, 0.06, 0, h); bar(0.06, h, -w / 2, h / 2); bar(0.06, h, w / 2, h / 2);
  const pane = new THREE.Group(); g.add(pane);
  const gl = new THREE.Mesh(new THREE.BoxGeometry(w / 2, h - 0.04, 0.02), phys(0x9fd8ff, { transparent: true, opacity: 0.45, roughness: 0.02, clearcoat: 1 })); pane.add(gl);
  const pf = new THREE.Mesh(new THREE.BoxGeometry(w / 2 + 0.02, h - 0.02, 0.03), frM); pf.scale.set(1, 1, 1);
  const edge = (sx, sy, x, y) => { const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, 0.04), frM); m.position.set(x, y, 0); pane.add(m); };
  edge(w / 2, 0.06, 0, h / 2 - 0.03); edge(w / 2, 0.06, 0, -h / 2 + 0.03); edge(0.06, h, -w / 4, 0); edge(0.06, h, w / 4, 0);
  const handle = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.14, 0.04), std(0x8a8f99, { metalness: 0.6, roughness: 0.3 })); handle.position.set(-w / 4 + 0.05, 0, 0.04); pane.add(handle);
  pane.position.set(-w / 4, h / 2, 0.06);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(w + 0.3, 0.05, 0.35), frM); sill.position.set(0, -0.03, 0.12); sill.receiveShadow = true; g.add(sill);
  g.set = open => { pane.position.x = -w / 4 + open * w / 2; };
  g.set(1); return g;
}

export function glowSpr(color, size) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  s.scale.setScalar(size); return s;
}
