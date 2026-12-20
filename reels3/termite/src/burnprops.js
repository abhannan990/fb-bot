// Props for "Is It Illegal to Burn Your Own Money?" (AH MARKETS): fire, £50 notes + bundles, hearth, night island + boathouse,
// sea, clock, law book, jail bars, penny press, coins, lighter, wallet, police hat. All built in code.
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';
import { glow, shadowAll } from './cashprops.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...o });
const phys = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, clearcoat: 0.5, ...o });
function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------- fire ----------
const FIRE_V = `varying vec2 vU; varying vec3 vP; void main(){ vU = uv; vP = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const FIRE_F = `uniform float uT, uSeed; varying vec2 vU; varying vec3 vP;
  float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
  float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
    return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
  void main(){ float y = vU.y; float x = vU.x;
    float k = n(vec2(x*6.+uSeed, y*3. - uT*4.)) * 0.6 + n(vec2(x*13.+uSeed, y*7. - uT*7.)) * 0.4;
    float a = (1.0 - smoothstep(0.15, 1.0, y + k*0.55)) * smoothstep(0.0, 0.08, y) * (1.0 - smoothstep(0.3, 0.5, abs(x - 0.5)));
    vec3 c = mix(vec3(1.0,0.95,0.6), vec3(1.0,0.45,0.05), smoothstep(0.1,0.6,y+k*0.3));
    c = mix(c, vec3(0.8,0.1,0.02), smoothstep(0.55,0.95,y+k*0.2));
    gl_FragColor = vec4(c*0.9, a*0.5); }`;
export function fire(scale = 1, seed = 1) {
  const g = new THREE.Group(), R = rng(seed), flames = [];
  // cartoon flame tongues: nested teardrops (red -> orange -> yellow), each flickers on its own
  const tear = (() => { const pts = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push(new THREE.Vector2(Math.sin(Math.PI * Math.pow(u, 0.75)) * 0.5 * (1 - u * 0.35), u)); } return new THREE.LatheGeometry(pts, 24); })();
  const cols = [[0xff3a10, 0.85], [0xff8a1a, 0.9], [0xffe060, 0.95]];
  for (let i = 0; i < 7; i++) {
    const tongue = new THREE.Group(); const ang = R() * Math.PI * 2, rr = i === 0 ? 0 : 0.06 + R() * 0.07;
    tongue.position.set(Math.cos(ang) * rr, 0, Math.sin(ang) * rr * 0.7); tongue.userData = { h: (i === 0 ? 0.5 : 0.25 + R() * 0.2), ph: R() * 6, w: 0.16 + R() * 0.06 };
    cols.forEach(([c, o], k) => { const m = new THREE.Mesh(tear, new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, toneMapped: false }));
      m.scale.set(1 - k * 0.3, 1 - k * 0.32, 1 - k * 0.3); m.position.z = k * 0.004; m.renderOrder = 5 + k; tongue.add(m); });
    g.add(tongue); flames.push(tongue);
  }
  const gl = glow(0xff8a2a, 1.1); gl.position.y = 0.2; g.add(gl);
  const LI = 3 * Math.min(1, scale * scale); const light = new THREE.PointLight(0xff8a3a, LI, 6 * Math.max(0.15, scale), 1.6); light.position.y = 0.35; g.add(light);
  const embers = [];
  for (let i = 0; i < 40; i++) { const e = glow(0xffb04a, 0.025); g.add(e); embers.push({ e, x: (R() - 0.5) * 0.3, z: (R() - 0.5) * 0.2, s: 0.4 + R() * 0.8, o: R() }); }
  g.scale.setScalar(scale);
  g.update = t => {
    flames.forEach((f, i) => { const d = f.userData; const fl = 1 + 0.18 * Math.sin(t * 11 + d.ph) + 0.1 * Math.sin(t * 23 + d.ph * 2); f.scale.set(d.w * (1 - 0.08 * Math.sin(t * 13 + d.ph)), d.h * fl, d.w); f.rotation.z = 0.12 * Math.sin(t * 7 + d.ph); });
    light.intensity = LI * (1 + 0.25 * Math.sin(t * 17) + 0.15 * Math.sin(t * 29));
    gl.material.opacity = 0.75 + 0.2 * Math.sin(t * 13);
    for (const p of embers) { const u = (t * p.s + p.o) % 1; p.e.position.set(p.x + Math.sin(u * 9 + p.o * 9) * 0.05, u * 0.9, p.z); p.e.material.opacity = (1 - u) * 0.9; }
  };
  g.light = light; return g;
}

// ---------- notes ----------
let _n50 = null;
export function note50Tex() {
  if (_n50) return _n50;
  _n50 = canvasTex(1024, 540, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#f0b48a'); gr.addColorStop(0.5, '#e8946a'); gr.addColorStop(1, '#f2c09a');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(140,40,20,0.2)'; for (let i = 0; i < 70; i++) { g.beginPath(); for (let x = 0; x <= w; x += 8) g.lineTo(x, h / 2 + Math.sin(x * 0.018 + i * 0.5) * h * 0.45 * Math.cos(i * 0.13)); g.stroke(); }
    g.strokeStyle = '#8a2a18'; g.lineWidth = 12; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = 'rgba(160,50,30,0.3)'; g.beginPath(); g.ellipse(w * 0.68, h / 2, 150, 180, 0, 0, 7); g.fill();
    g.fillStyle = '#7a1e10'; g.font = '900 170px Lab, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('£50', w * 0.3, h / 2 + 10);
    g.font = '900 70px Lab, sans-serif'; g.fillText('50', w - 110, 90); g.fillText('50', 110, h - 80);
    g.font = '800 30px Lab, sans-serif'; g.fillText('FIFTY POUNDS', w * 0.3, h / 2 + 120);
  });
  return _n50;
}
export const N50_W = 0.156, N50_H = 0.082;
export function note50Mat(o = {}) { return new THREE.MeshPhysicalMaterial({ map: note50Tex(), roughness: 0.7, side: THREE.DoubleSide, ...o }); }
export function note50() { const m = new THREE.Mesh(new THREE.PlaneGeometry(N50_W, N50_H), note50Mat()); m.castShadow = true; return m; }
export function bundle50() {
  const g = new THREE.Group(); const edge = std(0xe9b090, { roughness: 0.9 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(N50_W, 0.04, N50_H), [edge, edge, note50Mat(), edge, edge, edge]); b.position.y = 0.02; g.add(b);
  const wrap = new THREE.Mesh(new THREE.BoxGeometry(N50_W + 0.004, 0.044, N50_H + 0.004), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.18, roughness: 0.05, clearcoat: 1, depthWrite: false }));
  wrap.position.y = 0.02; g.add(wrap);
  shadowAll(g); return g;
}
// charred version of a note: dark burn mask from the edges
export function charredMat(seed = 1) {
  const R = rng(seed);
  const t = canvasTex(1024, 540, (g, w, h) => {
    g.drawImage(note50Tex().image, 0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      const edge = R() < 0.5; const x = edge ? (R() < 0.5 ? 0 : w) : R() * w, y = edge ? R() * h : (R() < 0.5 ? 0 : h);
      const r = 120 + R() * 220; const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, 'rgba(10,6,4,1)'); gr.addColorStop(0.55, 'rgba(30,14,6,0.95)'); gr.addColorStop(0.75, 'rgba(120,50,10,0.6)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
    }
  });
  return new THREE.MeshPhysicalMaterial({ map: t, roughness: 0.9, side: THREE.DoubleSide });
}

// ---------- places ----------
export function stoneTex(seed = 3, base = '#6f6a63') {
  const R = rng(seed);
  const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#3a3632'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) for (let x = -(y / 42 % 2) * 40; x < w; x += 80) {
      const v = 0.8 + R() * 0.35; g.fillStyle = base; g.globalAlpha = v; g.beginPath(); g.roundRect(x + 3, y + 3, 74 + R() * 4, 36, 10); g.fill();
    }
    g.globalAlpha = 1;
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export function hearth() {
  const g = new THREE.Group();
  const st = stoneTex(4); st.repeat.set(3, 2);
  const wall = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.4, 0.2), std(0xffffff, { map: st, roughness: 0.95 })); wall.position.set(0, 1.2, -0.55); g.add(wall);
  const st2 = stoneTex(8, '#837a70'); st2.repeat.set(1.5, 1);
  for (const x of [-0.5, 0.5]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.2, 1.0, 0.3), std(0xffffff, { map: st2 })); p.position.set(x, 0.5, -0.38); g.add(p); }
  const lint = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.25, 0.3), std(0xffffff, { map: st2 })); lint.position.set(0, 0.875, -0.38); g.add(lint);
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.75, 0.05), std(0x1a100a, { roughness: 1 })); back.position.set(0, 0.375, -0.52); g.add(back);
  const mantel = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.08, 0.36), phys(0x5a3a22, { roughness: 0.6 })); mantel.position.set(0, 1.02, -0.36); g.add(mantel);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), std(0x4a3a2c, { roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; g.add(floor);
  // logs
  for (let i = 0; i < 3; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.045, 0.5, 12), std(0x3a2212)); l.rotation.set(0, (i - 1) * 0.5, Math.PI / 2); l.position.set(0, 0.12 + (i === 1 ? 0.05 : 0), -0.3); g.add(l); }
  shadowAll(g); g.fireAt = new THREE.Vector3(0, 0.12, -0.3); return g;
}
const SEA_F = `uniform float uT; varying vec2 vU; void main(){ vec2 p = vU*vec2(40.,40.);
  float w = sin(p.x*0.9+uT*1.3)*sin(p.y*1.1-uT*0.9) + 0.5*sin((p.x+p.y)*1.7+uT*2.);
  vec3 c = mix(vec3(0.02,0.06,0.12), vec3(0.12,0.22,0.36), smoothstep(0.3,1.2,w));
  c += vec3(0.6,0.7,0.8) * pow(max(0., w-1.2), 3.) * 0.6;
  gl_FragColor = vec4(c,1.);
  #include <colorspace_fragment>
}`;
export function nightIsland(scene) {
  const g = new THREE.Group(); scene.add(g);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 } }, vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: SEA_F }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = -0.05; g.add(sea);
  // shore + hills
  const grass = std(0x1f3a26, { roughness: 1 });
  const shore = new THREE.Mesh(new THREE.CylinderGeometry(6, 7, 0.4, 48), grass); shore.position.set(0, -0.05, -5); shore.scale.z = 0.8; g.add(shore);
  const R = rng(5);
  for (let i = 0; i < 6; i++) { const h = new THREE.Mesh(new THREE.SphereGeometry(4 + R() * 3, 32, 16), std(0x12241a, { roughness: 1 })); h.scale.y = 0.35 + R() * 0.2; h.position.set(-14 + i * 6, 0, -14 - R() * 6); g.add(h); }
  // boathouse
  const st = stoneTex(11, '#7b746b'); st.repeat.set(2, 1);
  const house = new THREE.Group(); house.position.set(0.6, 0.15, -2.2); g.add(house);
  const walls = new THREE.Mesh(new THREE.BoxGeometry(2.2, 1.4, 1.6), std(0xffffff, { map: st })); walls.position.y = 0.7; house.add(walls);
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, 1.35, 0.8, 4, 1), std(0x2a2f36)); roof.rotation.y = Math.PI / 4; roof.scale.set(1.15, 1, 0.85); roof.position.y = 1.8; house.add(roof);
  const chim = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.9, 0.3), std(0xffffff, { map: st })); chim.position.set(0.6, 2.0, 0.1); house.add(chim);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 0.4), new THREE.MeshBasicMaterial({ color: 0xffa040 })); win.position.set(-0.4, 0.8, 0.801); house.add(win);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.85), std(0x2a1a10)); door.position.set(0.45, 0.43, 0.801); house.add(door);
  const wg = glow(0xff9a40, 1.2); wg.position.set(-0.4, 0.8, 0.9); house.add(wg);
  // moon + stars
  const moon = new THREE.Mesh(new THREE.SphereGeometry(1.2, 32, 16), new THREE.MeshBasicMaterial({ color: 0xfff6dc })); moon.position.set(-9, 11, -30); g.add(moon);
  const mg = glow(0xfff0c0, 8); mg.position.copy(moon.position); g.add(mg);
  const sp = []; for (let i = 0; i < 160; i++) { const a = R() * Math.PI - Math.PI / 2, e = 0.15 + R() * 1.2; sp.push(Math.sin(a) * 60 * Math.cos(e), Math.sin(e) * 60, -Math.cos(a) * 60 * Math.cos(e)); }
  const stars = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)), new THREE.PointsMaterial({ color: 0xffffff, size: 2, sizeAttenuation: false })); g.add(stars);
  shadowAll(house);
  g.update = t => { sea.material.uniforms.uT.value = t; };
  g.chimneyTop = new THREE.Vector3(0.6 + 0.6, 0.15 + 2.45, -2.2 + 0.1);
  g.house = house; return g;
}
export function nightSky(scene) {
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x020512); u.mid.value.set(0x07122a); u.horizon.value.set(0x1a2a4a); u.floorC.value.set(0x05070c);
  scene.children.filter(o => o.isDirectionalLight).forEach(o => { o.intensity *= 0.25; o.color.set(0x9fb6ff); });
  scene.children.filter(o => o.isHemisphereLight).forEach(o => { o.intensity *= 0.35; });
}
export function clock() {
  const g = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 64), phys(0xfaf7ef)); face.rotation.x = Math.PI / 2; g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.02, 16, 64), phys(0xc9a24a, { metalness: 1, roughness: 0.3 })); g.add(rim);
  for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.035, 0.005), std(0x222222)); const a = i / 12 * Math.PI * 2; m.position.set(Math.sin(a) * 0.17, Math.cos(a) * 0.17, 0.018); m.rotation.z = -a; g.add(m); }
  const hh = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.1, 0.006).translate(0, 0.045, 0), std(0x111111)); hh.position.z = 0.022; g.add(hh);
  const mh = new THREE.Mesh(new THREE.BoxGeometry(0.009, 0.15, 0.006).translate(0, 0.07, 0), std(0xd02020)); mh.position.z = 0.026; g.add(mh);
  g.set = (hours) => { mh.rotation.z = -hours * Math.PI * 2; hh.rotation.z = -hours / 12 * Math.PI * 2; };
  shadowAll(g); return g;
}
export function lawBook() {
  const g = new THREE.Group();
  const cover = phys(0x7a1a1a, { roughness: 0.5 });
  const page = canvasTex(512, 640, (c, w, h) => {
    c.fillStyle = '#f7f1e1'; c.fillRect(0, 0, w, h); c.fillStyle = '#222'; c.font = '900 54px Lab'; c.textAlign = 'center'; c.fillText('18 U.S.C. § 333', w / 2, 90);
    c.font = '700 26px Lab'; c.fillStyle = '#555'; for (let i = 0; i < 14; i++) c.fillRect(60, 150 + i * 32, w - 120 - (i % 3) * 60, 12);
    c.fillStyle = '#c21d1d'; c.font = '900 46px Lab'; c.fillText('UNFIT TO BE REISSUED', w / 2, 610);
  });
  const L = new THREE.Group(), Rg = new THREE.Group(); g.add(L, Rg);
  const pm = std(0xffffff, { map: page, roughness: 0.9 }), blank = std(0xf7f1e1);
  const lp = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.5, 0.02), [blank, blank, blank, blank, blank, blank]); lp.position.x = -0.2; L.add(lp);
  const rp = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.5, 0.02), [blank, blank, blank, blank, pm, blank]); rp.position.x = 0.2; Rg.add(rp);
  const lc = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.52, 0.012), cover); lc.position.set(-0.21, 0, -0.016); L.add(lc);
  const rc = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.52, 0.012), cover); rc.position.set(0.21, 0, -0.016); Rg.add(rc);
  g.open = v => { L.rotation.y = -(1 - v) * Math.PI / 2 * 0.98; Rg.rotation.y = (1 - v) * Math.PI / 2 * 0.98; };
  g.open(1); shadowAll(g); return g;
}
export function jailBars(w = 1.6, h = 2.2) {
  const g = new THREE.Group(); const m = phys(0x30343a, { metalness: 0.9, roughness: 0.35 });
  for (let i = 0; i <= 10; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, h, 12), m); b.position.set(-w / 2 + i * w / 10, h / 2, 0); g.add(b); }
  for (const y of [0.05, h * 0.55, h - 0.05]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w + 0.04, 0.05, 0.05), m); b.position.y = y; g.add(b); }
  shadowAll(g); return g;
}
export function coin(r = 0.03, copper = true, sx = 1, sy = 1, label = copper ? 'SOUVENIR' : '25') {
  const m = phys(copper ? 0xc26a3a : 0xc7cbd1, { metalness: 1, roughness: 0.3 });
  const face = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = copper ? '#c8743e' : '#c9ced6'; g.fillRect(0, 0, w, h);
    g.strokeStyle = copper ? '#7a3a18' : '#6a707a'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, 112, 0, 7); g.stroke();
    g.lineWidth = 3; g.beginPath(); g.arc(w / 2, h / 2, 96, 0, 7); g.stroke();
    g.fillStyle = copper ? '#6a2e10' : '#555b66'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `900 ${label.length > 3 ? 40 : 110}px Lab, sans-serif`; g.fillText(label, w / 2, h / 2 + 4);
    for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * 0.35; g.font = '900 26px Lab'; g.fillText('★', w / 2 + Math.cos(a) * 75, h / 2 + Math.sin(a) * 75); }
  });
  face.center.set(0.5, 0.5); face.rotation = Math.PI / 2;
  const fm = phys(0xffffff, { map: face, metalness: 0.85, roughness: 0.35 });
  const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.004, 48), [m, fm, fm]); c.rotation.x = Math.PI / 2; c.scale.set(sx, 1, sy); c.castShadow = true; return c;
}
export function pennyPress() {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.6, 1.5, 0.45), phys(0xc8202a, { roughness: 0.35 })); body.position.y = 0.75; g.add(body);
  const top = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.12, 0.5), phys(0xf2c230, { metalness: 0.6, roughness: 0.3 })); top.position.y = 1.56; g.add(top);
  const sign = canvasTex(512, 256, (c, w, h) => { c.fillStyle = '#fff3c4'; c.fillRect(0, 0, w, h); c.fillStyle = '#c8202a'; c.font = '900 64px Lab'; c.textAlign = 'center'; c.fillText('SOUVENIR', w / 2, 100); c.font = '900 72px Lab'; c.fillText('PENNY', w / 2, 190); });
  const sg = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.25), new THREE.MeshBasicMaterial({ map: sign })); sg.position.set(0, 1.25, 0.226); g.add(sg);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.3), new THREE.MeshBasicMaterial({ color: 0xcfeaff, transparent: true, opacity: 0.1, depthWrite: false })); win.position.set(0, 0.85, 0.3); g.add(win);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.3), new THREE.MeshStandardMaterial({ color: 0x1a1d24, roughness: 0.8 })); back.position.set(0, 0.85, 0.228); g.add(back);
  const cut = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.3, 0.07), new THREE.MeshStandardMaterial({ color: 0x23262e, side: THREE.BackSide })); cut.position.set(0, 0.85, 0.26); g.add(cut);
  for (const y of [0.9, 0.79]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.3, 24), phys(0xd8dce2, { metalness: 1, roughness: 0.15 })); r.rotation.z = Math.PI / 2; r.position.set(0, y, 0.25); g.add(r); }
  const fm = phys(0xf2c230, { metalness: 0.7, roughness: 0.3 });
  for (const [w, h, x, y] of [[0.46, 0.03, 0, 1.0], [0.46, 0.03, 0, 0.7], [0.03, 0.33, -0.215, 0.85], [0.03, 0.33, 0.215, 0.85]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.03), fm); f.position.set(x, y, 0.3); g.add(f); }
  const crankG = new THREE.Group(); crankG.position.set(0.32, 0.85, 0.05); g.add(crankG);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.05, 24), phys(0xd8dce2, { metalness: 1, roughness: 0.2 })); hub.rotation.z = Math.PI / 2; crankG.add(hub);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.24, 0.03), phys(0xd8dce2, { metalness: 1, roughness: 0.2 })); arm.position.set(0.04, 0.12, 0); crankG.add(arm);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), phys(0x111111)); knob.position.set(0.08, 0.24, 0); crankG.add(knob);
  const tray = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.04, 0.12), phys(0xd8dce2, { metalness: 1, roughness: 0.2 })); tray.position.set(0, 0.42, 0.26); g.add(tray);
  shadowAll(g); g.crank = crankG; g.trayPos = new THREE.Vector3(0, 0.46, 0.26); g.winPos = new THREE.Vector3(0, 0.85, 0.28); return g;
}
export function lighter() {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.07, 0.015), phys(0x1f6fe0, { roughness: 0.3 })); g.add(b);
  const top = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.015, 0.017), phys(0xd8dce2, { metalness: 1, roughness: 0.2 })); top.position.y = 0.042; g.add(top);
  shadowAll(g); g.flameAt = new THREE.Vector3(0, 0.055, 0); return g;
}
export function wallet() {
  const g = new THREE.Group();
  const m = phys(0x5a3418, { roughness: 0.6 });
  const a = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.09, 0.008), m); a.position.z = -0.005; g.add(a);
  const flap = new THREE.Group(); g.add(flap); flap.position.x = -0.055;
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.09, 0.008), m); b.position.x = 0.055; flap.add(b);
  g.open = v => { flap.rotation.y = -v * 2.6; };
  shadowAll(g); return g;
}
export function policeHat(scale = 1) {
  const g = new THREE.Group();
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.1, 0.08, 32), phys(0x111a2e)); crown.position.y = 0.04; g.add(crown);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.102, 0.102, 0.035, 32), new THREE.MeshStandardMaterial({ map: canvasTex(256, 32, (c, w, h) => { for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) { c.fillStyle = (i + j) % 2 ? '#111' : '#eee'; c.fillRect(i * 16, j * 16, 16, 16); } }) }));
  band.position.y = 0.018; g.add(band);
  const peak = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.008, 32, 1, false, -Math.PI / 2.4, Math.PI / 1.2), phys(0x050505, { clearcoat: 1 })); peak.position.set(0, 0.0, 0.03); peak.rotation.x = 0.2; g.add(peak);
  const badge = new THREE.Mesh(new THREE.CircleGeometry(0.018, 16), phys(0xd8dce2, { metalness: 1 })); badge.position.set(0, 0.055, 0.112); g.add(badge);
  g.scale.setScalar(scale); shadowAll(g); return g;
}
export function beanie(color = 0xc8202a) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.105, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(color, { roughness: 0.95 })); m.scale.y = 0.9;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.103, 0.018, 10, 32), std(color, { roughness: 0.95 })); rim.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(m, rim); shadowAll(g); return g;
}
