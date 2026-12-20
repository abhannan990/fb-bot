// Props for "What Happens If Your Dog Eats Your Cash?" (AH MARKETS): curly doodle dog, cash, scraps, kitchen, sink,
// tape, bank window, lab magnifier, case boxes, 50% meter. Everything is built in code (no outside assets).
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
function sph(r, mat, pos = [0, 0, 0], scl = [1, 1, 1], seg = 40) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.round(seg * 0.75)), mat);
  m.position.set(...pos); m.scale.set(...scl); m.castShadow = m.receiveShadow = true; return m;
}
function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function shadowAll(o) { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); }

// ================= the dog (big curly apricot doodle) =================
const FUR = 0xd99a5b;
function furCoat(mesh, n, seed, r0 = 0.028, col = FUR, keep = () => true) {
  // instanced curls sampled over a (scaled) sphere mesh; parented to the mesh's parent so they follow it
  const R = rng(seed), g = new THREE.SphereGeometry(1, 10, 8);
  const mat = new THREE.MeshPhysicalMaterial({ roughness: 0.8, color: 0xffffff, sheen: 1, sheenColor: new THREE.Color(0xffd9a8) });
  const im = new THREE.InstancedMesh(g, mat, n); im.castShadow = true; im.receiveShadow = true;
  const base = new THREE.Color(col), c = new THREE.Color(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  const r = mesh.geometry.parameters.radius, sc = mesh.scale; let k = 0, tries = 0;
  while (k < n && tries < n * 20) {
    tries++;
    const u = R() * 2 - 1, a = R() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    const d = new THREE.Vector3(s * Math.cos(a), u, s * Math.sin(a));
    if (!keep(d)) continue;
    const p = new THREE.Vector3(d.x * r * sc.x, d.y * r * sc.y, d.z * r * sc.z).multiplyScalar(0.985).add(mesh.position);
    const rr = r0 * (0.75 + R() * 0.5);
    q.setFromEuler(new THREE.Euler(R() * 6, R() * 6, R() * 6));
    m4.compose(p, q, new THREE.Vector3(rr, rr * (0.8 + R() * 0.3), rr * 0.9));
    im.setMatrixAt(k, m4);
    c.copy(base).offsetHSL((R() - 0.5) * 0.01, (R() - 0.5) * 0.04, (R() - 0.5) * 0.05); im.setColorAt(k, c);
    k++;
  }
  im.count = k; mesh.parent.add(im); return im;
}
let _curl = null;
function curlTex() {   // curly-loop fur bump + colour
  if (_curl) return _curl;
  const R = rng(17);
  const mk = (colour) => canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = colour ? '#d99a5b' : '#808080'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) {
      const x = R() * w, y = R() * h, r = 4 + R() * 7;
      c.lineWidth = 2 + R() * 2.5;
      c.strokeStyle = colour ? `rgba(${170 + R() * 70},${110 + R() * 50},${50 + R() * 40},0.55)` : `rgba(${R() < 0.5 ? 255 : 0},${R() < 0.5 ? 255 : 0},${R() < 0.5 ? 255 : 0},0.25)`;
      if (!colour) { const v = R() * 255; c.strokeStyle = `rgba(${v},${v},${v},0.5)`; }
      c.beginPath(); c.arc(x, y, r, R() * 6, R() * 6 + 4.5); c.stroke();
    }
  }, colour);
  const col = mk(true), bump = mk(false);
  for (const t of [col, bump]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); }
  _curl = { col, bump }; return _curl;
}
export function makeDog() {
  const CT = curlTex();
  const coat = new THREE.MeshPhysicalMaterial({ map: CT.col, bumpMap: CT.bump, bumpScale: 6, roughness: 0.85, sheen: 1, sheenColor: new THREE.Color(0xffd9a8), sheenRoughness: 0.6 });
  const root = new THREE.Group();
  const body = new THREE.Group(); body.position.y = 0.52; root.add(body);
  const torso = sph(0.21, coat, [0, 0.01, 0], [1.05, 1.0, 1.75]); body.add(torso);
  const chestM = sph(0.18, coat, [0, 0.03, 0.26], [1.05, 1.05, 0.9]); body.add(chestM);
  furCoat(chestM, 40, 4, 0.02, FUR, d => d.z > 0.5);
  // legs
  const legs = {};
  for (const [k, x, z] of [['fl', 0.1, 0.27], ['fr', -0.1, 0.27], ['bl', 0.11, -0.26], ['br', -0.11, -0.26]]) {
    const hip = new THREE.Group(); hip.position.set(x, -0.06, z); body.add(hip);
    const leg = sph(0.085, coat, [0, -0.2, 0], [0.9, 2.75, 0.95], 24); hip.add(leg);
    hip.add(sph(0.11, coat, [0, -0.02, z < 0 ? -0.02 : 0.01], [0.95, 1.2, 1.1], 24));   // shoulder / thigh
    
    const paw = sph(0.08, coat, [0, -0.43, 0.035], [1, 0.62, 1.3], 24); hip.add(paw);
    legs[k] = hip;
  }
  // tail (curly plume)
  const tail = new THREE.Group(); tail.position.set(0, 0.12, -0.36); body.add(tail);
  const tm = sph(0.06, coat, [0, 0.12, -0.04], [0.9, 2.2, 0.9], 24); tm.rotation.x = -0.5; tail.add(tm); furCoat(tm, 70, 31, 0.026);
  // neck + head
  const neck = new THREE.Group(); neck.position.set(0, 0.1, 0.32); body.add(neck);
  const nk = sph(0.13, coat, [0, 0.09, 0.03], [1, 1.25, 1]); neck.add(nk);
  const head = new THREE.Group(); head.position.set(0, 0.24, 0.08); neck.add(head);
  const skull = sph(0.15, coat, [0, 0.03, 0], [1, 0.95, 0.95]); head.add(skull);
  furCoat(skull, 170, 51, 0.026, FUR, d => d.y > 0.35 && d.z < 0.75);   // curly top knot   // keep the face area cleaner
  const muzzleMat = std(0xe2ab72, { roughness: 0.9 });
  const muzzle = sph(0.085, muzzleMat, [0, -0.025, 0.14], [0.95, 0.72, 1.0]); head.add(muzzle);
  
  const nose = sph(0.032, phys(0x1a1210, { roughness: 0.25, clearcoat: 1 }), [0, 0.005, 0.225], [1.3, 0.85, 0.9]); head.add(nose);
  // eyes
  const eyes = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.066, 0.06, 0.112); head.add(eg);
    const white = sph(0.034, phys(0xffffff, { roughness: 0.1, clearcoat: 1 }), [0, 0, 0]); eg.add(white);
    const iris = sph(0.022, phys(0x4a2810, { roughness: 0.15, clearcoat: 1 }), [0, 0, 0.022], [1, 1, 0.6]); eg.add(iris);
    const pup = sph(0.013, std(0x050302, { roughness: 0.2 }), [0, 0, 0.031], [1, 1, 0.5]); eg.add(pup);
    const sp = sph(0.006, new THREE.MeshBasicMaterial({ color: 0xffffff }), [0.008, 0.009, 0.037]); eg.add(sp);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.037, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(0xc98a4c, { side: THREE.DoubleSide })); lid.rotation.x = -1.2; eg.add(lid);
    const brow = sph(0.02, std(0xc98a4c), [0, 0.045, 0.012], [1.6, 0.55, 0.8], 16); eg.add(brow);
    eyes.push({ eg, iris, pup, sp, lid, brow, s });
  }
  // floppy curly ears
  const ears = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.13, 0.08, 0.0); head.add(eg);
    const ear = sph(0.06, coat, [s * 0.03, -0.1, 0], [0.55, 1.7, 1.05]); eg.add(ear); furCoat(ear, 90, 71 + s, 0.022, 0xd0904f, d => Math.abs(d.x) > 0.2);
    ears.push([eg, s]);
  }
  // lower jaw + mouth
  const jaw = new THREE.Group(); jaw.position.set(0, -0.06, 0.08); head.add(jaw);
  const jm = sph(0.06, muzzleMat, [0, -0.012, 0.06], [0.95, 0.45, 1.05]); jaw.add(jm);
  const cav = sph(0.055, std(0x4a1010, { roughness: 0.9 }), [0, 0.012, 0.07], [0.9, 0.25, 0.95]); jaw.add(cav);
  const tongue = sph(0.04, phys(0xe8607a, { roughness: 0.3, clearcoat: 0.8 }), [0, 0.02, 0.075], [0.9, 0.22, 1.3]); jaw.add(tongue);
  const hold = new THREE.Group(); hold.position.set(0, 0.03, 0.13); jaw.add(hold);   // things held in the mouth
  shadowAll(root);
  const dog = {
    root, body, neck, head, jaw, tail, legs, hold, torso,
    set(o = {}) {
      const [hp, hy, hr] = o.head || [0, 0, 0];
      head.rotation.set(hp, hy, hr);
      neck.rotation.set(o.neck || 0, 0, 0);
      jaw.rotation.x = (o.jaw || 0) * 0.5;
      tongue.position.z = 0.075 + (o.tongue || 0) * 0.05; tongue.position.y = 0.02 - (o.tongue || 0) * 0.03;
      tail.rotation.set(-0.3 + (o.tailUp || 0), 0, Math.sin((o.t || 0) * (o.wagHz || 14)) * (o.wag ?? 0.5));
      for (const [eg, s] of ears) eg.rotation.set(o.earUp ? -o.earUp * 0.8 : 0, 0, s * (0.1 + (o.earOut || 0) * 0.5) + Math.sin((o.t || 0) * 9 + s) * 0.03 * (o.earBounce || 0));
      const blink = o.blink || 0, wide = o.wide || 0, look = o.look || [0, 0];
      for (const e of eyes) {
        e.lid.rotation.x = THREE.MathUtils.lerp(-1.3 - wide * 0.4, 0.15, blink);
        e.eg.scale.setScalar(1 + wide * 0.15);
        const lx = look[0] * 0.012, ly = look[1] * 0.01;
        e.iris.position.set(lx, ly, 0.022); e.pup.position.set(lx * 1.1, ly * 1.1, 0.031); e.sp.position.set(0.008 + lx, 0.009 + ly, 0.037);
        e.brow.position.y = 0.045 + (o.brow || 0) * 0.01 + wide * 0.008; e.brow.rotation.z = e.s * (o.sad || 0) * -0.5;
      }
      // walk / trot legs
      const w = o.walk || 0, ph = (o.t || 0) * 9;
      legs.fl.rotation.x = Math.sin(ph) * 0.45 * w; legs.br.rotation.x = Math.sin(ph) * 0.45 * w;
      legs.fr.rotation.x = -Math.sin(ph) * 0.45 * w; legs.bl.rotation.x = -Math.sin(ph) * 0.45 * w;
      body.position.y = 0.52 + Math.abs(Math.sin(ph)) * 0.02 * w + (o.breath ? Math.sin((o.t || 0) * 3) * 0.006 : 0);
      body.rotation.z = Math.sin(ph) * 0.03 * w;
    },
    mouthPos() { root.updateMatrixWorld(true); return hold.getWorldPosition(new THREE.Vector3()); },
    headPos() { root.updateMatrixWorld(true); return head.localToWorld(new THREE.Vector3(0, 0.02, 0.08)); },
    bellyPos() { root.updateMatrixWorld(true); return torso.getWorldPosition(new THREE.Vector3()); },
  };
  dog.set({});
  return dog;
}

// ================= cash =================
let _bill = {};
export function billTex(d = 100) {
  if (_bill[d]) return _bill[d];
  const t = canvasTex(1024, 436, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#dfe8d2'); gr.addColorStop(0.5, '#cfdcc0'); gr.addColorStop(1, '#d9e3cb');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(40,90,60,0.22)'; g.lineWidth = 1;
    for (let i = 0; i < 90; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.02 + i * 0.4) * (h * 0.48) * Math.cos(i * 0.11)); g.stroke(); }
    g.strokeStyle = '#2d5a3f'; g.lineWidth = 14; g.strokeRect(18, 18, w - 36, h - 36);
    g.strokeStyle = 'rgba(45,90,63,0.6)'; g.lineWidth = 3; g.strokeRect(40, 40, w - 80, h - 80);
    // centre oval (pattern, no portrait)
    g.fillStyle = 'rgba(70,120,85,0.35)'; g.beginPath(); g.ellipse(w / 2, h / 2, 150, 165, 0, 0, 7); g.fill();
    g.strokeStyle = '#2d5a3f'; g.lineWidth = 6; g.stroke();
    for (let i = 0; i < 18; i++) { g.strokeStyle = `rgba(30,70,45,${0.15 + (i % 3) * 0.08})`; g.lineWidth = 2; g.beginPath(); g.ellipse(w / 2, h / 2, 140 - i * 7, 155 - i * 8, 0, 0, 7); g.stroke(); }
    g.fillStyle = '#1f4a32'; g.font = '900 120px Lab, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(String(d), w / 2, h / 2 + 6);
    g.font = '900 80px Lab, sans-serif'; g.fillText(String(d), 130, 100); g.fillText(String(d), w - 130, h - 95);
    g.font = '800 34px Lab, sans-serif'; g.fillText('DOLLARS', w - 170, 100); g.fillText('DOLLARS', 170, h - 95);
    g.fillStyle = 'rgba(180,140,40,0.85)'; g.beginPath(); g.arc(w - 200, h / 2 + 20, 34, 0, 7); g.fill();   // seal
    g.fillStyle = 'rgba(40,110,70,0.9)'; g.beginPath(); g.arc(200, h / 2 + 20, 30, 0, 7); g.fill();
  });
  _bill[d] = t; return t;
}
export const BILL_W = 0.156, BILL_H = 0.066;
export function billMat(d = 100, o = {}) { return new THREE.MeshPhysicalMaterial({ map: billTex(d), roughness: 0.75, sheen: 0.3, side: THREE.DoubleSide, ...o }); }
// a bill that can bend (curl > 0 rolls it along its length)
export function bill(d = 100, segs = 16) {
  const geo = new THREE.PlaneGeometry(BILL_W, BILL_H, segs, 2);
  const m = new THREE.Mesh(geo, billMat(d)); m.castShadow = m.receiveShadow = true;
  const base = geo.attributes.position.array.slice();
  m.bend = (curl = 0, wave = 0, t = 0) => {
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = base[i * 3], y = base[i * 3 + 1];
      const a = x / BILL_W * curl * 3;
      const R = curl > 0.001 ? BILL_W / (curl * 3) : 1e6;
      p.setXYZ(i, curl > 0.001 ? Math.sin(a) * R : x, y, (curl > 0.001 ? R - Math.cos(a) * R : 0) + Math.sin(x * 60 + t * 8) * wave * 0.006);
    }
    p.needsUpdate = true; geo.computeVertexNormals();
  };
  return m;
}
// stack / bundle of bills
export function billStack(n = 20, d = 100) {
  const g = new THREE.Group(), R = rng(n + d);
  const edge = std(0xcbd6be, { roughness: 0.9 });
  const side = new THREE.Mesh(new THREE.BoxGeometry(BILL_W, n * 0.0012, BILL_H), [edge, edge, billMat(d), edge, edge, edge]);
  side.position.y = n * 0.0006; side.castShadow = side.receiveShadow = true; g.add(side);
  const band = new THREE.Mesh(new THREE.BoxGeometry(0.03, n * 0.0012 + 0.002, BILL_H + 0.002), std(0xf2c230, { roughness: 0.6 }));
  band.position.y = n * 0.0006; g.add(band);
  return g;
}
// a chewed scrap: random polygon with UVs from a random region of the bill
export function scrap(seed = 1, size = 0.025, d = 100, mat) {
  const R = rng(seed), n = 5 + Math.floor(R() * 4), pts = [];
  for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + R() * 0.5, r = size * (0.55 + R() * 0.6); pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r)); }
  const geo = new THREE.ShapeGeometry(new THREE.Shape(pts));
  const u0 = R() * 0.7 + 0.15, v0 = R() * 0.6 + 0.2, uv = geo.attributes.uv, p = geo.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, u0 + p.getX(i) / BILL_W, v0 + p.getY(i) / BILL_H);
  const m = new THREE.Mesh(geo, mat || billMat(d)); m.castShadow = true; m.receiveShadow = true; return m;
}
// paper envelope, flap torn open
export function envelope() {
  const g = new THREE.Group(); const paper = std(0xf3ead8, { roughness: 0.85, side: THREE.DoubleSide });
  const lab = canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#f3ead8'; c.fillRect(0, 0, w, h); c.fillStyle = '#1b2a6b'; c.font = 'italic 900 120px Lab, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(w / 2, h / 2); c.rotate(-0.08); c.fillText('CASH', 0, 0); c.restore();
    c.fillStyle = 'rgba(90,60,30,0.5)'; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(30 + i * 55, i % 2 ? 20 : 236, 10, 0, 7); c.fill(); } });   // tooth holes
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.006, 0.11), [paper, paper, std(0xf3ead8, { map: lab }), paper, paper, paper]); b.position.y = 0.003; g.add(b);
  const flap = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([new THREE.Vector2(-0.12, 0), new THREE.Vector2(0.12, 0), new THREE.Vector2(0.03, 0.05), new THREE.Vector2(-0.05, 0.065)])), paper);
  flap.position.set(0, 0.006, -0.055); flap.rotation.x = -2.3; flap.scale.setScalar(0.92); g.add(flap); g.flap = flap;
  const tear = std(0xe6dcc6, { side: THREE.DoubleSide });
  for (let i = 0; i < 5; i++) { const s = scrap(400 + i, 0.012, 100, tear); s.rotation.x = -Math.PI / 2; s.position.set(-0.1 + i * 0.05, 0.0075, 0.04 - (i % 2) * 0.03); g.add(s); }
  shadowAll(g); return g;
}

// ================= places =================
export function kitchen() {
  const g = new THREE.Group();
  const woodT = canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#b98351'; c.fillRect(0, 0, w, h); const R = rng(5); for (let i = 0; i < 60; i++) { c.strokeStyle = `rgba(90,50,20,${0.1 + R() * 0.2})`; c.lineWidth = 1 + R() * 3; c.beginPath(); const y = R() * h; c.moveTo(0, y); c.bezierCurveTo(w * 0.3, y + R() * 20 - 10, w * 0.6, y + R() * 20 - 10, w, y + R() * 10); c.stroke(); } });
  const top = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.05, 0.7), new THREE.MeshPhysicalMaterial({ map: woodT, roughness: 0.35, clearcoat: 0.6 }));
  top.position.set(0, 0.92, 0); g.add(top);
  const cab = phys(0xf4f1ea, { roughness: 0.5, clearcoat: 0.3 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.36, 0.88, 0.62), cab); body.position.set(0, 0.45, -0.02); g.add(body);
  const knob = phys(0xc9a24a, { metalness: 1, roughness: 0.25 });
  for (let i = 0; i < 4; i++) {
    const door = new THREE.Mesh(new THREE.BoxGeometry(0.54, 0.74, 0.02), phys(0x7fb8c9, { roughness: 0.45 })); door.position.set(-0.87 + i * 0.58, 0.47, 0.3); g.add(door);
    g.add(sph(0.014, knob, [-0.87 + i * 0.58 + (i % 2 ? -0.2 : 0.2), 0.7, 0.32]));
  }
  const kick = new THREE.Mesh(new THREE.BoxGeometry(2.36, 0.06, 0.5), std(0x333a40)); kick.position.y = 0.03; g.add(kick);
  shadowAll(g); g.topY = 0.945; return g;
}
export function sink() {
  const g = new THREE.Group();
  const steel = phys(0xc8d0d8, { metalness: 0.9, roughness: 0.25 });
  for (const [w, d, x, z] of [[0.62, 0.06, 0, 0.2], [0.62, 0.06, 0, -0.2], [0.06, 0.46, 0.28, 0], [0.06, 0.46, -0.28, 0]]) { const r = new THREE.Mesh(new THREE.BoxGeometry(w, 0.03, d), steel); r.position.set(x, 0, z); g.add(r); }
  const inner = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.22, 0.36), new THREE.MeshPhysicalMaterial({ color: 0xaab4bf, metalness: 0.9, roughness: 0.3, side: THREE.BackSide }));
  inner.position.y = -0.1; g.add(inner);
  const water = new THREE.ShaderMaterial({
    uniforms: { uT: { value: 0 } }, transparent: true,
    vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uT; varying vec2 vU; void main(){ vec2 p=vU*vec2(5.,3.6);
      float w = sin(p.x*3.1+uT*3.)*sin(p.y*2.7-uT*2.3)+sin((p.x+p.y)*4.3+uT*4.)*0.5;
      vec3 c = mix(vec3(0.55,0.78,0.85), vec3(0.95,0.99,1.0), smoothstep(0.6,1.4,w));
      gl_FragColor = vec4(c, 0.78);
      #include <colorspace_fragment>
    }`,
  });
  const wat = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.36), water); wat.rotation.x = -Math.PI / 2; wat.position.y = -0.04; g.add(wat);
  // tap
  const tp = new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.016, 12, 32, Math.PI), steel); tp.position.set(0, 0.08, -0.22); g.add(tp);
  const tb = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, 0.1, 16), steel); tb.position.set(-0.08, 0.04, -0.22); g.add(tb);
  // foam
  const foam = new THREE.Group(), R = rng(77), fm = phys(0xffffff, { roughness: 0.2, transmission: 0.3, transparent: true, opacity: 0.9 });
  for (let i = 0; i < 70; i++) { const b = sph(0.01 + R() * 0.02, fm, [(R() - 0.5) * 0.46, -0.035, (R() - 0.5) * 0.32], [1, 0.7, 1], 12); foam.add(b); }
  g.add(foam);
  shadowAll(g); g.update = t => { water.uniforms.uT.value = t; foam.children.forEach((b, i) => { b.position.y = -0.035 + Math.sin(t * 2 + i) * 0.004; }); };
  g.waterY = -0.04; return g;
}
export function tapeStrip(len = 0.14) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(len, 0.022), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.1, transparent: true, opacity: 0.38, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.renderOrder = 3; return m;
}
export function tapeRoll() {
  const g = new THREE.Group();
  const r = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.02, 16, 40), phys(0xf3f6f8, { transmission: 0.4, roughness: 0.15, transparent: true, opacity: 0.85 }));
  r.scale.z = 1.4; g.add(r);
  const core = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.022, 32, 1, true), std(0xc9a070, { side: THREE.DoubleSide })); core.rotation.x = Math.PI / 2; g.add(core);
  shadowAll(g); return g;
}
export function tweezers() {
  const g = new THREE.Group(); const mat = phys(0xe0e4ea, { metalness: 1, roughness: 0.2 }); const arms = [];
  for (const s of [-1, 1]) { const a = new THREE.Group(); g.add(a); const b = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.13, 0.002), mat); b.position.y = -0.065; a.add(b); arms.push([a, s]); }
  g.open = v => { for (const [a, s] of arms) a.rotation.z = s * (0.005 + v * 0.05); }; g.open(0); return g;
}
export function magnifier() {
  const g = new THREE.Group();
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.01, 16, 48), phys(0x222222, { metalness: 0.6, roughness: 0.3 })); g.add(ring);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.088, 48), new THREE.MeshPhysicalMaterial({ color: 0xdfefff, roughness: 0, transmission: 1, thickness: 0.02, ior: 1.5, transparent: true, opacity: 0.25, side: THREE.DoubleSide, depthWrite: false }));
  g.add(lens);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.016, 0.16, 16), phys(0x2b2b2b)); h.position.y = -0.17; g.add(h);
  shadowAll(g); return g;
}
export function lightTable() {
  const g = new THREE.Group();
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.03, 0.7), new THREE.MeshStandardMaterial({ color: 0xc9d6e3, emissive: 0xe8f4ff, emissiveIntensity: 0.12, roughness: 0.5 }));
  top.position.y = 0.9; g.add(top);
  const frame = new THREE.Mesh(new THREE.BoxGeometry(1.24, 0.06, 0.74), phys(0x30363f, { metalness: 0.5 })); frame.position.y = 0.87; g.add(frame);
  for (const [x, z] of [[-0.55, -0.3], [0.55, -0.3], [-0.55, 0.3], [0.55, 0.3]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.85, 12), phys(0x30363f, { metalness: 0.5 })); l.position.set(x, 0.43, z); g.add(l); }
  shadowAll(g); g.topY = 0.916; return g;
}
export function burnt(seed, size = 0.03) {   // charred scrap: dark edges via vertex colours on the bill texture
  const m = scrap(seed, size, 100, billMat(100, { color: 0x9a8a70 }));
  const edge = new THREE.Mesh(m.geometry.clone().scale(1.08, 1.08, 1), std(0x1b120c, { roughness: 1, side: THREE.DoubleSide })); edge.position.z = -0.0005;
  m.add(edge); return m;
}
export function caseBox(seed = 1) {
  const R = rng(seed);
  const t = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#c69a62'; c.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { c.fillStyle = `rgba(120,80,40,${R() * 0.15})`; c.fillRect(0, R() * h, w, 2); } c.fillStyle = '#e9e2d2'; c.fillRect(60, 90, 136, 70); c.fillStyle = '#c2252b'; c.font = '900 30px Lab'; c.textAlign = 'center'; c.fillText('CASE', 128, 125); c.font = '700 20px Lab'; c.fillStyle = '#333'; c.fillText('#' + (10000 + Math.floor(R() * 89999)), 128, 150); c.fillStyle = 'rgba(240,230,180,.8)'; c.fillRect(0, 118, 50, 14); c.fillRect(206, 118, 50, 14); });
  const plain = std(0xc69a62, { roughness: 0.9 });
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.2, 0.22), [plain, plain, plain, plain, std(0xffffff, { map: t, roughness: 0.9 }), plain]);
  m.castShadow = m.receiveShadow = true; return m;
}
export function bankWindow() {
  const g = new THREE.Group();
  const wood = phys(0x2f5d8a, { roughness: 0.45 });
  const desk = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.05, 0.5), wood); desk.position.y = 0.525; g.add(desk);
  const top = new THREE.Mesh(new THREE.BoxGeometry(1.86, 0.04, 0.6), phys(0xe9edf2, { roughness: 0.2, clearcoat: 1 })); top.position.y = 1.07; g.add(top);
  const glass = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.75, 0.012), new THREE.MeshPhysicalMaterial({ color: 0xcfe8ff, roughness: 0.02, transmission: 0.9, transparent: true, opacity: 0.18, depthWrite: false }));
  glass.position.set(0, 1.5, 0); g.add(glass);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.06, 0.02), std(0x111111)); slot.position.set(0, 1.12, 0.0); g.add(slot);
  const frameM = phys(0xc9a24a, { metalness: 1, roughness: 0.3 });
  for (const x of [-0.9, 0, 0.9]) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.8, 0.04), frameM); f.position.set(x, 1.5, 0); g.add(f); }
  const tb = new THREE.Mesh(new THREE.BoxGeometry(1.84, 0.04, 0.04), frameM); tb.position.set(0, 1.88, 0); g.add(tb);
  const sign = canvasTex(512, 96, (c, w, h) => { c.fillStyle = '#0f2a47'; c.fillRect(0, 0, w, h); c.fillStyle = '#ffd54a'; c.font = '900 56px Lab'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('BANK', w / 2, h / 2 + 2); });
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.17), new THREE.MeshBasicMaterial({ map: sign })); sg.position.set(0, 2.02, 0.01); g.add(sg);
  shadowAll(g); g.topY = 1.09; return g;
}
// 0..100% meter with a glowing fill
export function meter() {
  const g = new THREE.Group();
  const frame = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.09, 0.03), phys(0x1a2433, { roughness: 0.3 })); g.add(frame);
  const fillM = new THREE.MeshStandardMaterial({ color: 0x29e07a, emissive: 0x18c060, emissiveIntensity: 1.2 });
  const fill = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.06, 0.032), fillM); fill.position.z = 0.002; g.add(fill);
  const mid = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.12, 0.04), new THREE.MeshBasicMaterial({ color: 0xffffff })); g.add(mid);
  g.set = (v, col) => { fill.scale.x = Math.max(0.001, v); fill.position.x = -0.29 + 0.29 * v; if (col) { fillM.color.set(col); fillM.emissive.set(col).multiplyScalar(0.7); } };
  g.set(0); return g;
}
export function redX(size = 0.3) {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0xff2a2a, emissive: 0xff1010, emissiveIntensity: 1.5 });
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(size, size * 0.16, 0.02), m); b.rotation.z = s * Math.PI / 4; g.add(b); }
  return g;
}
export function plate() {   // round dog bowl
  const pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12; pts.push(new THREE.Vector2(0.1 + u * 0.05, u * 0.06)); }
  const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 48), phys(0xd6332c, { side: THREE.DoubleSide })); shadowAll(m); return m;
}
export function grassStage(scene) {
  const t = canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#5fae3c'; c.fillRect(0, 0, w, h); const R = rng(9); for (let i = 0; i < 5000; i++) { c.fillStyle = `rgba(${40 + R() * 60},${120 + R() * 80},${30 + R() * 30},0.5)`; c.fillRect(R() * w, R() * h, 2, 6); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(12, 12);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), std(0xffffff, { map: t, roughness: 1 })); gr.rotation.x = -Math.PI / 2; gr.position.y = -0.001; gr.receiveShadow = true; scene.add(gr);
  return gr;
}
export function poopBag() {
  const g = new THREE.Group();
  const m = sph(0.07, phys(0x2c7be5, { roughness: 0.3, transmission: 0.2 }), [0, 0, 0], [1, 1.3, 0.9]); g.add(m);
  const knot = sph(0.02, phys(0x2c7be5), [0, 0.1, 0], [1, 1.4, 1]); g.add(knot);
  shadowAll(g); return g;
}
let _gt = null;
export function glow(color, size) {
  _gt = _gt || glowTexture();
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: _gt, color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  s.scale.setScalar(size); return s;
}
