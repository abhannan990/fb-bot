// Kitchen set + cooking props for the grease-fire reel (AH CRICKET cooking channel). Everything procedural (ours to use).
import * as THREE from 'three';
import { rng } from './textures.js';

const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });
const shadowAll = o => { o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };

// ---------- textures ----------
function canvasTex(w, h, draw, repeat = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
export function tileTex(repeat = [6, 4]) {      // white subway tiles, grey grout
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#b9c4c9'; g.fillRect(0, 0, w, h);
    const r = rng(5);
    for (let row = 0; row < 4; row++) for (let col = -1; col < 3; col++) {
      const x = col * 128 + (row % 2) * 64, y = row * 64;
      const v = 236 + Math.floor(r() * 14);
      g.fillStyle = `rgb(${v},${v + 2},${v + 4})`; g.fillRect(x + 3, y + 3, 122, 58);
      const gr = g.createLinearGradient(0, y, 0, y + 64); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(0,0,0,0.06)');
      g.fillStyle = gr; g.fillRect(x + 3, y + 3, 122, 58);
    }
  }, repeat);
}
function woodTex(repeat = [2, 1]) {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = '#b07a46'; g.fillRect(0, 0, w, h); const r = rng(9);
    for (let i = 0; i < 90; i++) { g.strokeStyle = `rgba(${90 + r() * 40},${50 + r() * 25},${20 + r() * 15},${0.15 + r() * 0.25})`; g.lineWidth = 1 + r() * 3;
      g.beginPath(); const y = r() * h; g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.02 + i) * 4 + (r() - 0.5) * 3); g.stroke(); }
    for (let i = 1; i < 4; i++) { g.fillStyle = 'rgba(60,30,10,0.35)'; g.fillRect(0, i * h / 4 - 1, w, 2); }
  }, repeat);
}
function stoneTex() {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#e9e6e1'; g.fillRect(0, 0, w, h); const r = rng(13);
    for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${120 + r() * 60},${120 + r() * 60},${120 + r() * 60},${r() * 0.18})`; g.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 3); }
    for (let i = 0; i < 12; i++) { g.strokeStyle = `rgba(150,150,160,${0.1 + r() * 0.15})`; g.lineWidth = 1 + r() * 2; g.beginPath(); let x = r() * w, y = r() * h; g.moveTo(x, y);
      for (let k = 0; k < 20; k++) { x += (r() - 0.3) * 40; y += (r() - 0.5) * 30; g.lineTo(x, y); } g.stroke(); }
  }, [2, 1]);
}

// ---------- the kitchen corner (stove at x=0, counter front edge at z=0.3, top at y=0.92) ----------
export const TOP = 0.92;
export function kitchen(scene, { ceiling = true, props = true } = {}) {
  const g = new THREE.Group(); scene.add(g);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.2), std(0xffffff, { map: tileTex([16, 8]), roughness: 0.25 }));
  wall.position.set(0, 1.6, -0.36); g.add(wall);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(4, 3.2), std(0xe9d7b8, { roughness: 0.9 })); side.rotation.y = Math.PI / 2; side.position.set(-2.4, 1.6, 1.6); g.add(side);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), std(0xffffff, { map: woodTex([6, 6]), roughness: 0.55 })); floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.001, 2.5); g.add(floor);
  // base cabinets (teal) + stone top
  const cab = std(0x2f7f8f, { roughness: 0.45 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(4.8, TOP - 0.04, 0.62), cab); base.position.set(0, (TOP - 0.04) / 2, -0.04); g.add(base);
  for (let i = -4; i <= 4; i++) {         // door seams + handles
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.01, 0.7, 0.005), std(0x1d5560)); s.position.set(i * 0.55 + 0.27, 0.45, 0.272); g.add(s);
    const hnd = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.14, 10), std(0xd8dde2, { metalness: 1, roughness: 0.25 })); hnd.position.set(i * 0.55 + 0.2, 0.74, 0.29); g.add(hnd);
  }
  const top = new THREE.Mesh(new THREE.BoxGeometry(4.9, 0.045, 0.68), std(0xffffff, { map: stoneTex(), roughness: 0.3 })); top.position.set(0, TOP - 0.022, -0.02); g.add(top);
  // glass cooktop + burner rings
  const ck = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.012, 0.5), new THREE.MeshPhysicalMaterial({ color: 0x0b0c0e, roughness: 0.08, clearcoat: 1 })); ck.position.set(0, TOP + 0.006, -0.03); g.add(ck);
  const ringM = std(0x3a3d42, { roughness: 0.3 });
  for (const [x, z, r] of [[-0.15, 0.06, 0.1], [0.16, 0.08, 0.08], [-0.15, -0.16, 0.07], [0.16, -0.16, 0.09]]) {
    const rr = new THREE.Mesh(new THREE.TorusGeometry(r, 0.0025, 6, 48), ringM); rr.rotation.x = Math.PI / 2; rr.position.set(x, TOP + 0.013, z); g.add(rr);
  }
  // front knobs
  const knobs = [];
  for (let i = 0; i < 4; i++) {
    const k = knob(); k.position.set(-0.24 + i * 0.16, TOP - 0.1, 0.275); g.add(k); knobs.push(k);
  }
  // upper cabinets either side of the stove (leave the space above the pan open, up to the ceiling)
  for (const x of [-1.35, 1.35]) {
    const u = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.75, 0.36), cab); u.position.set(x, 1.95, -0.18); g.add(u);
    const hnd = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.14, 10), std(0xd8dde2, { metalness: 1, roughness: 0.25 })); hnd.position.set(x + (x < 0 ? 0.7 : -0.7), 1.68, 0.0); g.add(hnd);
  }
  // shelf props: jars + plant (colour)
  const jarC = [0xe85d3c, 0xf2c14e, 0x6bbf59];
  jarC.forEach((c, i) => { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.14, 20), new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.2, clearcoat: 1 })); j.position.set(0.95 + i * 0.12, TOP + 0.07, -0.18); g.add(j);
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.047, 0.047, 0.02, 20), std(0xdddddd, { metalness: 0.8, roughness: 0.3 })); l.position.set(0.95 + i * 0.12, TOP + 0.15, -0.18); g.add(l); });
  if (props) {
  const board = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.02, 0.24), std(0xffffff, { map: woodTex([1, 1]) })); board.position.set(-0.75, TOP + 0.01, -0.05); board.rotation.y = 0.2; g.add(board);
  const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.055, 0.12, 20), std(0xc86b3c)); pot.position.set(-1.25, TOP + 0.06, -0.2); g.add(pot);
  for (let i = 0; i < 7; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), std(0x3f9b4a, { roughness: 0.5 })); const a = i / 7 * Math.PI * 2;
    lf.position.set(-1.25 + Math.cos(a) * 0.05, TOP + 0.17 + (i % 2) * 0.04, -0.2 + Math.sin(a) * 0.05); lf.scale.set(0.7, 1.3, 0.5); lf.rotation.z = Math.cos(a) * 0.6; g.add(lf); }
  }
  // sink to the right
  const sink = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.02, 0.36), std(0xbfc6cc, { metalness: 1, roughness: 0.25 })); sink.position.set(0.95, TOP + 0.002, 0.02); g.add(sink);
  const tapM = std(0xdfe5ea, { metalness: 1, roughness: 0.15 });
  const tap = new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.012, 10, 24, Math.PI), tapM); tap.position.set(0.95, TOP + 0.2, -0.2); tap.rotation.y = Math.PI / 2; g.add(tap);
  const tapB = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.018, 0.2, 12), tapM); tapB.position.set(0.95, TOP + 0.1, -0.29); g.add(tapB);
  let alarm = null;
  if (ceiling) {
    const ce = new THREE.Mesh(new THREE.PlaneGeometry(8, 6), std(0xf4f1ea, { roughness: 0.95 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, 2.45, 2.5); g.add(ce);
    alarm = new THREE.Group();
    const a1 = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.075, 0.03, 32), std(0xfafafa, { roughness: 0.4 })); alarm.add(a1);
    const led = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff2020 })); led.position.set(0.03, -0.016, 0.02); alarm.add(led); alarm.userData.led = led;
    alarm.position.set(0.35, 2.43, 0.6); g.add(alarm);
  }
  shadowAll(g);
  wall.castShadow = false; side.castShadow = false;
  return { g, knobs, alarm };
}

export function knob() {
  const k = new THREE.Group();
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.033, 0.03, 32), std(0x1d1f22, { roughness: 0.35, metalness: 0.4 })); b.rotation.x = Math.PI / 2; k.add(b);
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.026, 0.004), new THREE.MeshBasicMaterial({ color: 0xff6a1a })); m.position.set(0, 0.012, 0.017); k.add(m);
  return k;
}

// ---------- frying pan (lathe; cut=true -> half pan for the x-ray cutaway) ----------
export function pan({ cut = false, r = 0.14 } = {}) {
  const g = new THREE.Group();
  const prof = [];
  for (let i = 0; i <= 10; i++) prof.push(new THREE.Vector2(r * 0.86 * i / 10, 0));
  for (let i = 0; i <= 12; i++) { const a = i / 12; prof.push(new THREE.Vector2(r * 0.86 + Math.sin(a * Math.PI / 2) * r * 0.14 + a * 0.012, (1 - Math.cos(a * Math.PI / 2)) * 0.055)); }
  const inner = prof.map(v => new THREE.Vector2(v.x, v.y + 0.006)).reverse();
  const pts = [...prof.map(v => new THREE.Vector2(v.x, v.y - 0.006)), ...inner];
  const geo = new THREE.LatheGeometry(pts.map(v => new THREE.Vector2(Math.max(v.x, 0.0001), v.y)), 96, cut ? Math.PI / 2 : 0, cut ? Math.PI : Math.PI * 2);
  const body = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: 0x24262b, roughness: 0.35, metalness: 0.3, clearcoat: 0.6, side: THREE.DoubleSide }));
  g.add(body);
  if (!cut) {
    const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.2, 6, 16), std(0x111214, { roughness: 0.5 }));
    h.rotation.z = Math.PI / 2 - 0.12; h.position.set(r + 0.12, 0.05, 0); g.add(h);
    const rivet = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.03, 12), std(0x9aa0a6, { metalness: 1, roughness: 0.3 })); rivet.rotation.z = Math.PI / 2; rivet.position.set(r + 0.015, 0.04, 0); g.add(rivet);
  }
  const oilM = new THREE.MeshPhysicalMaterial({ color: 0xf0b21a, roughness: 0.05, clearcoat: 1, emissive: 0x6a3a00, emissiveIntensity: 0.4, transparent: true, opacity: 0.92 });
  const oil = cut ? new THREE.Mesh(new THREE.CylinderGeometry(r * 0.95, r * 0.86, 0.035, 64, 1, false, Math.PI / 2, Math.PI), oilM)
                  : new THREE.Mesh(new THREE.CylinderGeometry(r * 0.95, r * 0.86, 0.03, 64), oilM);
  oil.position.y = 0.022; g.add(oil);
  if (cut) {   // flat cut face of the oil so we see INTO it
    const face = new THREE.Mesh(new THREE.PlaneGeometry(r * 1.9, 0.035), new THREE.MeshPhysicalMaterial({ color: 0xf5b51c, roughness: 0.2, emissive: 0x8a4a00, emissiveIntensity: 0.5, transparent: true, opacity: 0.85, side: THREE.DoubleSide }));
    face.position.set(0, 0.022, 0.0005); g.add(face); g.userData.face = face;
  }
  g.userData.oil = oil;
  return shadowAll(g);
}

// ---------- glass lid ----------
export function lid(r = 0.15) {
  const g = new THREE.Group();
  const dome = new THREE.Mesh(new THREE.SphereGeometry(r * 1.6, 48, 16, 0, Math.PI * 2, 0, 0.66), new THREE.MeshPhysicalMaterial({ color: 0xcfe8ff, roughness: 0.05, transparent: true, opacity: 0.35, clearcoat: 1, side: THREE.DoubleSide }));
  dome.position.y = -r * 1.6 * Math.cos(0.66); g.add(dome);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r * 1.6 * Math.sin(0.66), 0.007, 10, 64), std(0xd0d5da, { metalness: 1, roughness: 0.2 })); rim.rotation.x = Math.PI / 2; g.add(rim);
  const kb = new THREE.Mesh(new THREE.SphereGeometry(0.024, 20, 12), std(0x15161a, { roughness: 0.3 })); kb.scale.set(1.3, 0.7, 1.3); kb.position.y = r * 1.6 * (1 - Math.cos(0.66)) + 0.012; g.add(kb);
  return shadowAll(g);
}

// ---------- glass of water ----------
export function cup() {
  const g = new THREE.Group();
  const gl = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.034, 0.12, 32, 1, true), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, roughness: 0.05, transparent: true, opacity: 0.28, clearcoat: 1, side: THREE.DoubleSide }));
  gl.position.y = 0.06; g.add(gl);
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.037, 0.033, 0.09, 32), new THREE.MeshPhysicalMaterial({ color: 0x46b6ff, roughness: 0.05, transparent: true, opacity: 0.75, emissive: 0x0a4a8a, emissiveIntensity: 0.4 }));
  w.position.y = 0.048; g.add(w); g.userData.water = w;
  return g;
}
export const WATER = () => new THREE.MeshPhysicalMaterial({ color: 0x3aa8ff, roughness: 0.03, clearcoat: 1, emissive: 0x0b5fb0, emissiveIntensity: 0.5 });

// ---------- noise shaders (fire tongues, fireball/steam puffs) ----------
const NOISE = `
  float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
    return mix(mix(hh(i), hh(i+vec2(1,0)), f.x), mix(hh(i+vec2(0,1)), hh(i+vec2(1,1)), f.x), f.y); }
  float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++){ s += a*vn(p); p *= 2.03; a *= 0.5; } return s; }`;
function fireMat(seed) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uInt: { value: 1 }, uSeed: { value: seed } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uTime, uInt, uSeed; varying vec2 vUv; ${NOISE}
      void main(){
        vec2 p = vUv; float y = p.y;
        float n = fbm(vec2(p.x*3.0 + uSeed*7.0, y*2.2 - uTime*3.2 + uSeed));
        float n2 = fbm(vec2(p.x*6.0 - uSeed, y*4.0 - uTime*5.0));
        float w = mix(0.36, 0.02, pow(y, 0.8));
        float d = abs(p.x - 0.5 + (n - 0.5) * 0.32 * y);
        float body = smoothstep(w, w * 0.25, d) * smoothstep(0.0, 0.06, y);
        body *= smoothstep(1.0, 0.35, y + (n2 - 0.5) * 0.55);
        float heat = clamp(body * (1.25 - y) * 1.3, 0.0, 1.0);
        vec3 c = mix(vec3(0.75,0.08,0.01), vec3(1.0,0.38,0.03), smoothstep(0.05,0.4,heat));
        c = mix(c, vec3(1.0,0.72,0.18), smoothstep(0.45,0.85,heat));
        c = mix(c, vec3(1.0,0.9,0.55), smoothstep(0.95,1.0,heat));
        gl_FragColor = vec4(c * 1.15, clamp(body * 1.6, 0.0, 0.95) * min(uInt, 1.0));
      }`,
    transparent: true, depthWrite: false, blending: THREE.NormalBlending, side: THREE.DoubleSide, toneMapped: false,
  });
}
// a burning pan: N flame tongues standing on a disc. f.update(t, camera, intensity 0..2, height m)
export function flames(n = 9, radius = 0.11, seed = 1) {
  const g = new THREE.Group(); const r = rng(seed); const T = [];
  for (let i = 0; i < n; i++) {
    const geo = new THREE.PlaneGeometry(1, 1); geo.translate(0, 0.5, 0);
    const m = new THREE.Mesh(geo, fireMat(r() * 10)); m.renderOrder = 5; m.frustumCulled = false;
    const a = r() * Math.PI * 2, d = Math.sqrt(r()) * radius;
    m.position.set(Math.cos(a) * d, 0, Math.sin(a) * d);
    T.push({ m, w: 0.12 + r() * 0.1, h: 0.7 + r() * 0.6, ph: r() * 6 }); g.add(m);
  }
  const light = new THREE.PointLight(0xff8a2a, 0, 3.5, 1.6); light.position.y = 0.2; g.add(light);
  g.userData.update = (t, camera, k = 1, H = 0.45) => {
    g.visible = k > 0.01;
    const cp = new THREE.Vector3(); camera.getWorldPosition(cp); const wp = new THREE.Vector3();
    for (const f of T) {
      f.m.getWorldPosition(wp); f.m.rotation.y = Math.atan2(cp.x - wp.x, cp.z - wp.z) - (g.rotation.y || 0);
      const fl = 0.85 + 0.15 * Math.sin(t * 9 + f.ph) + 0.08 * Math.sin(t * 23 + f.ph * 2);
      const kk = Math.min(k, 1.3); f.m.scale.set(f.w * (0.6 + 0.4 * kk) * 1.5, H * f.h * kk * fl, 1);
      f.m.material.uniforms.uTime.value = t + f.ph; f.m.material.uniforms.uInt.value = Math.min(1.2, k);
    }
    light.intensity = k * (1.6 + Math.sin(t * 13) * 0.35 + Math.sin(t * 31) * 0.2);
  };
  return g;
}

function puffMat(seed, additive) {
  return new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 }, uHeat: { value: 1 }, uA: { value: 1 }, uSeed: { value: seed }, uTint: { value: new THREE.Color(1, 1, 1) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float uTime, uHeat, uA, uSeed; uniform vec3 uTint; varying vec2 vUv; ${NOISE}
      void main(){
        vec2 q = vUv - 0.5; float d = length(q) * 2.0;
        float n = fbm(q * 3.2 + vec2(uSeed, uSeed * 1.7) + vec2(0.0, -uTime * 0.8));
        float a = smoothstep(1.0, 0.35, d + (n - 0.5) * 0.9);
        float core = smoothstep(0.75, 0.0, d + (n - 0.5) * 0.6);
        vec3 fire = mix(vec3(0.85,0.12,0.02), vec3(1.0,0.55,0.08), core);
        fire = mix(fire, vec3(1.0,0.93,0.6), smoothstep(0.55, 1.0, core * uHeat));
        vec3 smoke = mix(vec3(0.16,0.15,0.15), vec3(0.42,0.4,0.38), n);
        vec3 c = mix(smoke, fire * 1.05, clamp(uHeat, 0.0, 1.0)) * uTint;
        gl_FragColor = vec4(c, a * uA);
      }`,
    transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
}
// a cloud of camera-facing puffs. kind 'fire' | 'steam'. update(t, camera, life 0..1, origin, size)
export function cloud(n = 26, kind = 'fire', seed = 3) {
  const g = new THREE.Group(); const r = rng(seed); const P = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), puffMat(r() * 20, kind === 'fire' && i % 4 === 0));
    m.renderOrder = 6 + i; m.frustumCulled = false; g.add(m);
    const dir = new THREE.Vector3(r() - 0.5, 0.7 + r() * 0.8, r() - 0.5).normalize();
    P.push({ m, dir, sp: 0.5 + r() * 0.7, sz: 0.5 + r() * 0.7, delay: r() * 0.18, rot: r() * 6 });
  }
  const light = kind === 'fire' ? new THREE.PointLight(0xff7a1a, 0, 6, 1.2) : null; if (light) g.add(light);
  g.userData.update = (t, camera, life, height = 1.4, width = 0.7) => {
    g.visible = life > 0 && life < 1.2;
    for (const p of P) {
      const u = Math.max(0, life - p.delay) / (1 - p.delay);
      p.m.visible = u > 0;
      const e = 1 - (1 - Math.min(u, 1)) ** 2.4;
      p.m.position.set(p.dir.x * width * e * p.sp, p.dir.y * height * e * p.sp, p.dir.z * width * e * p.sp);
      const s = (0.12 + e * 0.75) * p.sz * height * 0.55;
      p.m.scale.set(s, s, s); p.m.quaternion.copy(camera.quaternion); p.m.rotateZ(p.rot + t * 0.4);
      const U = p.m.material.uniforms; U.uTime.value = t;
      if (kind === 'fire') { U.uHeat.value = Math.max(0, 1.15 - u * 1.25); U.uA.value = Math.min(1, u * 8) * (1 - Math.max(0, u - 0.75) * 4); }
      else { U.uHeat.value = 0; if (!g.userData.keepTint) U.uTint.value.setRGB(2.9, 2.95, 3.0); U.uA.value = Math.min(1, u * 6) * 1.0 * (1 - Math.max(0, u - 0.8) * 5); }
    }
    if (light) light.intensity = 5 * Math.max(0, 1 - life) * Math.min(1, life * 10);
  };
  return g;
}

// ---------- dial gauge (temperature) ----------
export function gauge({ max = 400, step = 100, unit = '°C', zones = [[0, 100, '#3fae5a'], [100, 250, '#f2b21b'], [250, 400, '#e2352b']] } = {}) {
  const g = new THREE.Group();
  const face = canvasTex(512, 512, (c, w, h) => {
    c.fillStyle = '#fbfbf6'; c.beginPath(); c.arc(256, 256, 250, 0, Math.PI * 2); c.fill();
    const arc = (a0, a1, col) => { c.strokeStyle = col; c.lineWidth = 34; c.beginPath(); c.arc(256, 256, 200, a0, a1); c.stroke(); };
    const A = v => Math.PI * 0.75 + v / max * Math.PI * 1.5;
    for (const [a0, a1, col] of zones) arc(A(a0), A(a1), col);
    c.fillStyle = '#111'; c.font = 'bold 44px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let v = 0; v <= max; v += step) { const a = A(v); c.fillText(String(v), 256 + Math.cos(a) * 140, 256 + Math.sin(a) * 140); }
    for (let v = 0; v <= max; v += step / 5) { const a = A(v); c.lineWidth = v % step ? 3 : 7; c.strokeStyle = '#222'; c.beginPath();
      c.moveTo(256 + Math.cos(a) * 218, 256 + Math.sin(a) * 218); c.lineTo(256 + Math.cos(a) * (v % step ? 196 : 186), 256 + Math.sin(a) * (v % step ? 196 : 186)); c.stroke(); }
    c.font = 'bold 54px sans-serif'; c.fillText(unit, 256, 360);
  });
  face.wrapS = face.wrapT = THREE.ClampToEdgeWrapping;
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.05, 64), std(0xc9ced4, { metalness: 1, roughness: 0.22 })); body.rotation.x = Math.PI / 2; g.add(body);
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.18, 64), new THREE.MeshStandardMaterial({ map: face, roughness: 0.4 })); f.position.z = 0.026; g.add(f);
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.19, 48, 12, 0, Math.PI * 2, 0, 0.35), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0, clearcoat: 1 }));
  glass.rotation.x = Math.PI / 2; glass.position.z = -0.15; g.add(glass);
  const needle = new THREE.Group(); needle.position.z = 0.032; g.add(needle);
  const nm = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.15, 0.004), new THREE.MeshBasicMaterial({ color: 0xd11a1a })); nm.position.y = 0.06; needle.add(nm);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, 0.01, 20), std(0x222222)); hub.rotation.x = Math.PI / 2; needle.add(hub);
  // value 0..400 -> needle angle (canvas angle A measured clockwise from +x on a y-down canvas)
  g.userData.set = v => { const a = Math.PI * 0.75 + v / max * Math.PI * 1.5; needle.rotation.z = -a - Math.PI / 2; };
  return shadowAll(g);
}

// ---------- kitchen timer (clock face with a sweeping hand) ----------
export function timer() {
  const g = new THREE.Group();
  const face = canvasTex(256, 256, (c) => {
    c.fillStyle = '#fff'; c.beginPath(); c.arc(128, 128, 124, 0, Math.PI * 2); c.fill();
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2; c.strokeStyle = '#333'; c.lineWidth = i % 5 ? 2 : 5; c.beginPath();
      c.moveTo(128 + Math.cos(a) * 118, 128 + Math.sin(a) * 118); c.lineTo(128 + Math.cos(a) * (i % 5 ? 108 : 98), 128 + Math.sin(a) * (i % 5 ? 108 : 98)); c.stroke(); }
  });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.12, 40, 24), new THREE.MeshPhysicalMaterial({ color: 0xe8392b, roughness: 0.3, clearcoat: 1 })); body.scale.set(1, 1, 0.55); g.add(body);
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.09, 48), new THREE.MeshStandardMaterial({ map: face })); f.position.z = 0.066; g.add(f);
  const hand = new THREE.Group(); hand.position.z = 0.07; g.add(hand);
  const hm = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.075, 0.003), new THREE.MeshBasicMaterial({ color: 0x111111 })); hm.position.y = 0.035; hand.add(hm);
  const bell = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 10), std(0xd9dde2, { metalness: 1, roughness: 0.2 })); bell.position.y = 0.125; g.add(bell);
  g.userData.hand = hand;
  return shadowAll(g);
}

// small blue O2 molecules for the "no air" x-ray
export function oxygen(n = 22, seed = 4) {
  const g = new THREE.Group(); const r = rng(seed); const M = new THREE.MeshBasicMaterial({ color: 0x6fd8ff });
  const items = [];
  for (let i = 0; i < n; i++) {
    const o = new THREE.Group();
    const a = new THREE.Mesh(new THREE.SphereGeometry(0.011, 12, 8), M), b = a.clone(); a.position.x = -0.009; b.position.x = 0.009; o.add(a, b);
    o.userData = { x: (r() - 0.5) * 0.5, y: 0.05 + r() * 0.35, z: (r() - 0.5) * 0.25, ph: r() * 6, sp: 0.5 + r() };
    g.add(o); items.push(o);
  }
  g.userData.items = items;
  return g;
}

// ================= microwave-egg kit =================
export const WHITE = () => new THREE.MeshPhysicalMaterial({ color: 0xfbf8f2, roughness: 0.35, clearcoat: 0.5, sheen: 0.4, sheenColor: new THREE.Color(0xffffff) });
export const YOLK = () => new THREE.MeshPhysicalMaterial({ color: 0xffb21a, roughness: 0.45, emissive: 0x5a2a00, emissiveIntensity: 0.25 });
// peeled boiled egg (white + hidden yolk), long axis = y
export function egg(s = 1) {
  const g = new THREE.Group();
  const geo = new THREE.SphereGeometry(0.022, 40, 28); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y * 1.32); const k = 1 - 0.12 * (y / 0.022); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); }
  geo.computeVertexNormals();
  const w = new THREE.Mesh(geo, WHITE()); g.add(w); g.userData.white = w;
  g.scale.setScalar(s); return shadowAll(g);
}
export function bowl() {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI / 2; pts.push(new THREE.Vector2(0.075 * Math.sin(a) + 0.0001, -0.05 * Math.cos(a) + 0.05)); }
  const out = pts.map(v => new THREE.Vector2(v.x + 0.004, v.y - 0.003));
  const geo = new THREE.LatheGeometry([...out, ...pts.slice().reverse()], 64);
  g.add(new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.15, clearcoat: 1, side: THREE.DoubleSide })));
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.066, 48), new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.02, transparent: true, opacity: 0.6, clearcoat: 1 }));
  water.rotation.x = -Math.PI / 2; water.position.y = 0.032; g.add(water);
  return shadowAll(g);
}
export function fork() {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0xdfe4ea, metalness: 1, roughness: 0.18 });
  const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.004, 0.11, 4, 10), m); h.rotation.x = Math.PI / 2; h.scale.set(1.8, 1, 0.6); h.position.z = 0.085; g.add(h);
  const neck = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.004, 0.03), m); neck.position.z = 0.012; g.add(neck);
  for (let i = 0; i < 4; i++) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0017, 0.035, 8), m); t.rotation.x = Math.PI / 2; t.position.set(-0.0075 + i * 0.005, 0, -0.02); g.add(t); }
  return shadowAll(g);   // tines point to -z
}
// microwave on the counter: door hinged on the left (x-), glowing cavity, spinning plate. update(t, open 0..1, on)
export function microwave() {
  const g = new THREE.Group();
  const body = std(0xe8eaed, { roughness: 0.35, metalness: 0.2 });
  const W = 0.5, H = 0.3, D = 0.38;
  const back = new THREE.Mesh(new THREE.BoxGeometry(W, H, 0.02), body); back.position.set(0, H / 2, -D / 2); g.add(back);
  const top = new THREE.Mesh(new THREE.BoxGeometry(W, 0.02, D), body); top.position.set(0, H, 0); g.add(top);
  const bot = new THREE.Mesh(new THREE.BoxGeometry(W, 0.02, D), body); bot.position.set(0, 0.01, 0); g.add(bot);
  const left = new THREE.Mesh(new THREE.BoxGeometry(0.02, H, D), body); left.position.set(-W / 2, H / 2, 0); g.add(left);
  const panel = new THREE.Mesh(new THREE.BoxGeometry(0.12, H, D), std(0x2a2e35, { roughness: 0.3 })); panel.position.set(W / 2 - 0.06, H / 2, 0); g.add(panel);
  const disp = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.03), new THREE.MeshBasicMaterial({ color: 0x5cff9a })); disp.position.set(W / 2 - 0.06, H - 0.05, D / 2 + 0.001); g.add(disp);
  for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.016, 0.004), std(0x4a4f58)); b.position.set(W / 2 - 0.085 + (i % 3) * 0.025, H - 0.1 - Math.floor(i / 3) * 0.024, D / 2 + 0.002); g.add(b); }
  const cav = new THREE.Mesh(new THREE.BoxGeometry(W - 0.15, H - 0.04, D - 0.04), new THREE.MeshStandardMaterial({ color: 0xfff3c4, emissive: 0xffc860, emissiveIntensity: 0.0, side: THREE.BackSide, roughness: 0.6 }));
  cav.position.set(-0.06, H / 2, 0); g.add(cav);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.008, 48), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, roughness: 0.05, clearcoat: 1 })); plate.position.set(-0.06, 0.03, 0); g.add(plate);
  const lamp = new THREE.PointLight(0xffd27a, 0, 0.8, 1.5); lamp.position.set(-0.06, H - 0.05, 0); g.add(lamp);
  const hinge = new THREE.Group(); hinge.position.set(-W / 2, H / 2, D / 2); g.add(hinge);
  const door = new THREE.Mesh(new THREE.BoxGeometry(W - 0.12, H - 0.01, 0.02), std(0x23262b, { roughness: 0.25 })); door.position.set((W - 0.12) / 2, 0, 0.01); hinge.add(door);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.22, H - 0.1), new THREE.MeshPhysicalMaterial({ color: 0x111111, transparent: true, opacity: 0.35, roughness: 0.05 })); win.position.set((W - 0.12) / 2 - 0.02, 0, 0.0215); hinge.add(win);
  door.material.transparent = true;
  g.userData = { plate, cav, lamp, hinge, door, disp, inside: new THREE.Vector3(-0.06, 0.035, 0) };
  g.userData.update = (t, open = 0, on = false) => {
    hinge.rotation.y = -open * 1.9; plate.rotation.y = on ? t * 2 : plate.rotation.y;
    cav.material.emissiveIntensity = on ? 0.5 : 0.08; lamp.intensity = on ? 1.2 : 0.2;
    door.material.opacity = 0.75;
  };
  return shadowAll(g);
}
// x-ray egg: translucent white, yolk, glowing superheated pockets. update(t, heat 0..1, burst 0..1)
export function xrayEgg(n = 14, seed = 6) {
  const g = new THREE.Group(); const r = rng(seed);
  const geo = new THREE.SphereGeometry(0.3, 64, 48); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setY(i, y * 1.32); const k = 1 - 0.12 * (y / 0.3); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); }
  geo.computeVertexNormals();
  const white = new THREE.Mesh(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.FrontSide, toneMapped: false,
    uniforms: { uCol: { value: new THREE.Color(0xbfe6ff) } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
    fragmentShader: 'uniform vec3 uCol; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1. - abs(dot(normalize(vN), normalize(vV))), 2.2); gl_FragColor = vec4(uCol * (0.7 + 0.8 * f), 0.05 + 0.85 * f); }' }));
  g.add(white);
 
  const yolk = new THREE.Mesh(new THREE.SphereGeometry(0.16, 48, 32), new THREE.MeshStandardMaterial({ color: 0xff9a00, roughness: 0.5, emissive: 0xff7a00, emissiveIntensity: 0.35 })); yolk.position.y = -0.02; g.add(yolk);
  const pockets = [];
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.018 + r() * 0.014, 16, 12), new THREE.MeshBasicMaterial({ color: 0x3fb0ff, toneMapped: false }));
    m.renderOrder = 3;
    const u = (r() - 0.5) * 2.4, v = (r() - 0.5) * 2.2, d = 0.155;
    m.position.set(Math.sin(u) * Math.cos(v) * d, -0.02 + Math.sin(v) * d, Math.cos(u) * Math.cos(v) * d);
    m.userData = { p: m.position.clone(), ph: r() * 6 }; g.add(m); pockets.push(m);
  }
  g.userData = { white, yolk, pockets };
  g.userData.update = (t, heat, shiver = 0) => {
    yolk.material.emissive.setRGB(1, 0.48 - 0.15 * heat, 0); yolk.material.emissiveIntensity = 0.35 + heat * 0.3;
    for (const m of pockets) { const h = Math.min(1, heat), b = 1 + h * (1.4 + 0.5 * Math.sin(t * 9 + m.userData.ph)); m.material.color.setRGB((0.25 + 0.75 * h) * b, (0.69 - 0.47 * h) * b, (1 - 0.95 * h) * b);
      m.position.copy(m.userData.p).add(new THREE.Vector3(Math.sin(t * 40 + m.userData.ph), Math.cos(t * 37 + m.userData.ph), 0).multiplyScalar(0.003 * shiver)); }
  };
  return g;
}
// yolk + white bits flying out (burst). update(t since burst)
export function splat(n = 70, seed = 12, speed = 1.6, size = 1, yolkEvery = 3, grav = 4.9) {
  const g = new THREE.Group(); const r = rng(seed); const bits = [];
  const yM = YOLK(), wM = WHITE();
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry((0.004 + r() * 0.008) * size, 1), i % yolkEvery ? wM : yM);
    const d = new THREE.Vector3(r() - 0.5, r() * 0.9 + 0.1, r() - 0.5).normalize().multiplyScalar(speed * (0.4 + r()));
    m.userData = { d, rot: new THREE.Vector3(r(), r(), r()).multiplyScalar(20) }; g.add(m); bits.push(m);
  }
  g.userData.update = tt => { g.visible = tt > 0; for (const m of bits) { const d = m.userData.d;
    m.position.set(d.x * tt, d.y * tt - grav * tt * tt, d.z * tt); m.rotation.set(m.userData.rot.x * tt, m.userData.rot.y * tt, 0); } };
  return g;
}

// ================= onion reel props =================
// whole onion (golden skin, pointed top, root tuft) or a half with rings on the cut face (+z). r = radius (m)
export function onion(r = 0.045, { half = false } = {}) {
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 24; i++) { const u = i / 24, a = u * Math.PI; const rr = Math.sin(a) * (1 - 0.35 * u * u * (u > 0.7 ? 1 : 0)); pts.push(new THREE.Vector2(Math.max(0.0005, rr * r * (u > 0.85 ? 1 - (u - 0.85) * 3.5 : 1)), -Math.cos(a) * r * 1.02 + (u > 0.8 ? (u - 0.8) * r * 1.2 : 0))); }
  const skin = new THREE.MeshPhysicalMaterial({ color: 0xc98a3a, roughness: 0.5, clearcoat: 0.6, sheen: 0.6, sheenColor: new THREE.Color(0xffd28a), side: THREE.DoubleSide });
  const geo = new THREE.LatheGeometry(pts, 48, 0, half ? Math.PI : Math.PI * 2);
  const body = new THREE.Mesh(geo, skin); g.add(body);
  if (half) {   // flat cut face with concentric rings (canvas texture)
    body.rotation.y = -Math.PI / 2;
    const tex = canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#f6efd9'; c.fillRect(0, 0, w, h);
      for (let k = 9; k >= 1; k--) { c.strokeStyle = k % 2 ? '#e6d8b0' : '#efe5c6'; c.lineWidth = 9; c.beginPath(); c.ellipse(128, 136, k * 13, k * 14.5, 0, 0, Math.PI * 2); c.stroke(); } });
    tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    const shape = new THREE.Shape(pts.map(p => new THREE.Vector2(p.x, p.y)).concat(pts.slice().reverse().map(p => new THREE.Vector2(-p.x, p.y))));
    const face = new THREE.Mesh(new THREE.ShapeGeometry(shape, 24), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.25, side: THREE.DoubleSide }));
    const uv = face.geometry.attributes.uv, P = face.geometry.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, P.getX(i) / (2.1 * r) + 0.5, P.getY(i) / (2.1 * r) + 0.5);
    g.add(face); g.userData.face = face;
  }
  const tuft = new THREE.Mesh(new THREE.ConeGeometry(r * 0.12, r * 0.35, 10), std(0x8a6a3a)); tuft.position.y = r * 1.25; g.add(tuft);
  const root = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.18, r * 0.12, r * 0.08, 12), std(0x6b5434, { roughness: 1 })); root.position.y = -r * 1.03; g.add(root);
  return shadowAll(g);
}
export function board() {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.022, 0.27), new THREE.MeshStandardMaterial({ color: 0xc58b52, roughness: 0.55 }));
  m.castShadow = m.receiveShadow = true; return m;
}
// chef knife: blade toward -z, edge down. dull = rounded grey butter-knife look
export function knife({ dull = false } = {}) {
  const g = new THREE.Group();
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(0.17, 0); s.quadraticCurveTo(0.2, 0.0, 0.205, dull ? 0.03 : 0.01); s.quadraticCurveTo(0.12, 0.045, 0, 0.042); s.lineTo(0, 0);
  const bg = new THREE.ExtrudeGeometry(s, { depth: dull ? 0.004 : 0.0018, bevelEnabled: true, bevelThickness: dull ? 0.0015 : 0.0006, bevelSize: dull ? 0.002 : 0.0006, bevelSegments: 2 });
  bg.translate(0, 0, -0.001); bg.rotateY(Math.PI / 2);
  const blade = new THREE.Mesh(bg, new THREE.MeshStandardMaterial({ color: dull ? 0x8d9196 : 0xe8edf2, metalness: 1, roughness: dull ? 0.55 : 0.12 })); g.add(blade);
  const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.012, 0.09, 4, 10), std(dull ? 0x5a4636 : 0x1d1f22, { roughness: 0.4 })); h.rotation.x = Math.PI / 2; h.position.set(0, 0.018, 0.06); g.add(h);
  return shadowAll(g);   // blade spans z 0 .. -0.205, spine at y 0.042
}
// x-ray cell wall grid: each cell has a blue sac (sulfur compound) and red enzyme dots, kept apart.
// update(t, smash 0..1 along x (left->right), mix 0..1) : broken cells turn green and leak gas
export function cells(nx = 4, ny = 6, size = 0.16, seed = 2) {
  const g = new THREE.Group(); const r = rng(seed); const C = [];
  const wallM = () => new THREE.MeshStandardMaterial({ color: 0x9fe8a0, emissive: 0x1f8a40, emissiveIntensity: 0.5, transparent: true, opacity: 0.12, roughness: 0.4, depthWrite: false });
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const c = new THREE.Group(); c.position.set((i - (nx - 1) / 2) * size, (j - (ny - 1) / 2) * size * 0.62, 0); g.add(c);
    const wall = new THREE.Mesh(new THREE.BoxGeometry(size * 0.94, size * 0.58, size * 0.5, 2, 2, 2), wallM());
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(wall.geometry), new THREE.LineBasicMaterial({ color: 0x8dff9a, toneMapped: false })); c.add(wall, edges);
    const sac = new THREE.Mesh(new THREE.SphereGeometry(size * 0.17, 20, 14), new THREE.MeshBasicMaterial({ color: 0x3aa0ff, toneMapped: false })); sac.position.set(-size * 0.2, 0, size * 0.12); c.add(sac);
    const dots = []; for (let k = 0; k < 5; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(size * 0.06, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff1a10, toneMapped: false }));
      d.userData.p = new THREE.Vector3(size * (0.12 + r() * 0.2), size * (r() - 0.5) * 0.36, size * 0.29); d.position.copy(d.userData.p); c.add(d); dots.push(d); }
    C.push({ c, wall, edges, sac, dots, x: c.position.x, y: c.position.y, ph: r() * 6, rot: new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5) });
  }
  const span = nx * size, spanY = ny * size * 0.62;
  g.userData.update = (t, smash = 0, mix = 0) => {
    for (const q of C) {
      const hit = (0.5 - q.y / spanY) < smash ? 1 : 0;
      const k = hit * mix;
      q.wall.material.opacity = 0.55 * (1 - 0.7 * k); q.edges.material.opacity = 1; q.edges.visible = k < 0.6;
      q.wall.scale.set(1 + 0.1 * k, 1 - 0.25 * k, 1); q.c.rotation.set(q.rot.x * 0.6 * k, q.rot.y * 0.6 * k, q.rot.z * 0.6 * k);
      const g2 = Math.min(1, k * 1.4);   // mixed -> green
      q.sac.material.color.setRGB(0.23 * (1 - g2) + 0.45 * g2, 0.63 * (1 - g2) + 1.0 * g2, 1.0 * (1 - g2) + 0.2 * g2);
      q.sac.scale.setScalar(1 + 0.4 * k + 0.12 * Math.max(0, Math.sin(t * 6 + q.ph)));
      q.dots.forEach((d, i) => { d.position.copy(d.userData.p).lerp(new THREE.Vector3(-0.2 * 0.16 + Math.cos(i + t * 4) * 0.02, Math.sin(i * 2 + t * 4) * 0.02, 0.03), k);
        d.position.x += 0.003 * Math.sin(t * 13 + i); d.material.color.setRGB(1 - 0.5 * g2, 0.1 + 0.8 * g2, 0.06 + 0.1 * g2); });
    }
  };
  return g;
}
// big eye cut-away (side view): eyeball, cornea, iris/pupil, nerve to the brain, tear gland above. update(t, sting 0..1, tears 0..1)
export function eyeCut() {
  const g = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.24, 64, 48), new THREE.MeshPhysicalMaterial({ color: 0xfaf6f2, roughness: 0.3, clearcoat: 1, sheen: 0.3 })); g.add(ball);
  for (let i = 0; i < 7; i++) {   // little red veins
    const a = (i / 7) * Math.PI * 2; const pts = []; for (let k = 0; k <= 8; k++) { const u = k / 8; const v = new THREE.Vector3(Math.cos(a) * 0.12 * (1 + u), Math.sin(a) * 0.12 * (1 + u) + Math.sin(u * 9 + i) * 0.01, 0); v.z = Math.sqrt(Math.max(0, 0.2425 ** 2 - v.x * v.x - v.y * v.y)); pts.push(v); }
    const vein = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.0025, 5), new THREE.MeshStandardMaterial({ color: 0xd9383a, transparent: true, opacity: 0 })); g.add(vein); (g.userData.veins = g.userData.veins || []).push(vein);
  }
  const iris = new THREE.Mesh(new THREE.CircleGeometry(0.1, 48), new THREE.MeshStandardMaterial({ color: 0x5a3a20, roughness: 0.5 })); iris.position.z = 0.222; g.add(iris);
  const pupil = new THREE.Mesh(new THREE.CircleGeometry(0.045, 40), new THREE.MeshBasicMaterial({ color: 0x050505 })); pupil.position.z = 0.224; g.add(pupil);
  const cornea = new THREE.Mesh(new THREE.SphereGeometry(0.135, 48, 24, 0, Math.PI * 2, 0, 0.75), new THREE.MeshPhysicalMaterial({ color: 0xcfefff, transparent: true, opacity: 0.25, roughness: 0, clearcoat: 1, emissive: 0xff3a1a, emissiveIntensity: 0 }));
  cornea.rotation.x = Math.PI / 2; cornea.position.z = 0.12; g.add(cornea);
  // nerve: from the cornea edge around the ball to the brain (+x back, up)
  const np = [new THREE.Vector3(0.07, 0.1, 0.2), new THREE.Vector3(0.2, 0.15, 0.06), new THREE.Vector3(0.24, 0.05, -0.15), new THREE.Vector3(0.45, 0.12, -0.35), new THREE.Vector3(0.75, 0.35, -0.45)];
  const curve = new THREE.CatmullRomCurve3(np);
  const nerve = new THREE.Mesh(new THREE.TubeGeometry(curve, 64, 0.012, 8), new THREE.MeshBasicMaterial({ color: 0xffe9a0, toneMapped: false })); g.add(nerve);
  const pulse = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff27a, toneMapped: false })); g.add(pulse);
  const bgeo = new THREE.IcosahedronGeometry(0.16, 5); { const p = bgeo.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(); const f = 1 + 0.06 * Math.sin(n.x * 22 + Math.sin(n.y * 9) * 3) * Math.cos(n.z * 19 + n.y * 7) - 0.12 * Math.exp(-n.x * n.x * 400); v.copy(n.multiplyScalar(0.16 * f)); v.x *= 1.25; p.setXYZ(i, v.x, v.y, v.z); } bgeo.computeVertexNormals(); }
  const brain = new THREE.Mesh(bgeo, new THREE.MeshStandardMaterial({ color: 0xf2a0b4, roughness: 0.5, emissive: 0xff4060, emissiveIntensity: 0 }));
  brain.position.set(0.82, 0.42, -0.5); g.add(brain);
  // tear gland (pink lobe above the eye) + duct, tears flowing over the front
  const gland = new THREE.Mesh(new THREE.SphereGeometry(0.06, 24, 16), new THREE.MeshStandardMaterial({ color: 0xff8fa8, roughness: 0.4, emissive: 0xff3a70, emissiveIntensity: 0 }));
  gland.scale.set(1.4, 0.8, 1); gland.position.set(0.12, 0.27, 0.1); g.add(gland);
  const drops = []; const r = rng(31);
  for (let i = 0; i < 26; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.014 + r() * 0.01, 14, 10), new THREE.MeshPhysicalMaterial({ color: 0x7fd0ff, transparent: true, opacity: 0.85, roughness: 0, clearcoat: 1, emissive: 0x1a6ad0, emissiveIntensity: 0.5 }));
    d.scale.set(1, 1.4, 1); d.userData = { ph: r(), x: 0.12 - r() * 0.22 }; g.add(d); drops.push(d); }
  g.userData.update = (t, sting = 0, tears = 0, nerveP = 0) => {
    cornea.material.emissiveIntensity = sting * (0.8 + 0.3 * Math.sin(t * 20));
    g.userData.veins.forEach(v => { v.material.opacity = sting; });
    nerve.material.color.setRGB(1, 0.9 - 0.5 * sting, 0.6 - 0.4 * sting);
    pulse.visible = nerveP > 0 && nerveP < 1; pulse.position.copy(curve.getPoint(Math.min(1, nerveP)));
    brain.material.emissiveIntensity = nerveP >= 1 ? 0.6 + 0.3 * Math.sin(t * 14) : 0;
    gland.material.emissiveIntensity = tears * (0.5 + 0.4 * Math.sin(t * 10)); gland.scale.set(1.4 * (1 + 0.15 * tears * Math.sin(t * 10)), 0.8, 1);
    drops.forEach((d, i) => { const u = ((t * 0.8 + d.userData.ph) % 1);
      d.visible = tears > 0.05 && i < 26 * tears;
      const ang = 0.9 - u * 1.8; d.position.set(d.userData.x, Math.sin(ang) * 0.255 - (u > 0.9 ? (u - 0.9) * 2 : 0), Math.cos(ang) * 0.255 + 0.01); });
  };
  return g;
}
// desk fan (blows toward +z). update(t)
export function fan() {
  const g = new THREE.Group(); const m = std(0x2fa6d8, { roughness: 0.35 }); const metal = std(0xdfe4ea, { metalness: 1, roughness: 0.25 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.09, 0.02, 32), m); g.add(base);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.2, 12), metal); pole.position.y = 0.11; g.add(pole);
  const head = new THREE.Group(); head.position.y = 0.24; g.add(head);
  const motor = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.05, 4, 12), m); motor.rotation.x = Math.PI / 2; motor.position.z = -0.04; head.add(motor);
  const cage = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.005, 8, 48), metal); cage.position.z = 0.02; head.add(cage);
  for (let i = 0; i < 8; i++) { const s = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.0018, 4, 24, Math.PI), metal); s.rotation.set(0, Math.PI / 2, i * Math.PI / 8); s.scale.z = 0.25; s.position.z = 0.02; head.add(s); }
  const rotor = new THREE.Group(); rotor.position.z = 0.025; head.add(rotor);
  for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.CircleGeometry(0.05, 20), new THREE.MeshStandardMaterial({ color: 0xf2f6fa, transparent: true, opacity: 0.85, side: THREE.DoubleSide }));
    b.scale.set(1.9, 0.75, 1); b.position.set(Math.cos(i * 2.09) * 0.055, Math.sin(i * 2.09) * 0.055, 0); b.rotation.z = i * 2.09; b.rotation.y = 0.3; rotor.add(b); }
  g.userData.update = t => { rotor.rotation.z = -t * 28; };
  return shadowAll(g);
}
// swimming goggles to put on a head (two lenses + strap). attach to person.head.head
export function goggles() {
  const g = new THREE.Group();
  const frameM = new THREE.MeshStandardMaterial({ color: 0xff3d7f, roughness: 0.35 });
  for (const s of [-1, 1]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 10, 32), frameM); ring.position.set(s * 0.038, 0, 0); g.add(ring);
    const lens = new THREE.Mesh(new THREE.SphereGeometry(0.031, 24, 12, 0, Math.PI * 2, 0, 1.0), new THREE.MeshPhysicalMaterial({ color: 0x9fe0ff, transparent: true, opacity: 0.45, roughness: 0, clearcoat: 1 }));
    lens.rotation.x = Math.PI / 2; lens.position.set(s * 0.038, 0, -0.012); lens.scale.z = 0.6; g.add(lens);
  }
  const bridge = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.02, 8), frameM); bridge.rotation.z = Math.PI / 2; g.add(bridge);
  const strap = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.006, 6, 48), new THREE.MeshStandardMaterial({ color: 0x1f2a44 })); strap.rotation.x = Math.PI / 2; strap.scale.set(1, 1.05, 1); strap.position.set(0, 0, -0.085); g.add(strap);
  return shadowAll(g);
}
// tear streaks for a person's cheeks: returns group to add to person.head.head; update(t, amount)
export function cheekTears() {
  const g = new THREE.Group(); const D = [];
  const mat = new THREE.MeshPhysicalMaterial({ color: 0x9fdcff, transparent: true, opacity: 0.9, roughness: 0, clearcoat: 1, emissive: 0x3a8ad0, emissiveIntensity: 0.35 });
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 12, 8), mat); d.scale.set(1, 1.5, 0.7); d.userData = { s, ph: i / 3 }; g.add(d); D.push(d); }
  g.userData.update = (t, k = 1) => { D.forEach(d => { const u = (t * 0.9 + d.userData.ph) % 1; d.visible = k > 0.1;
    d.position.set(d.userData.s * (0.04 + u * 0.008), 0.096 - u * 0.08, 0.092 - u * 0.008); d.scale.setScalar(k); d.scale.y *= 1.5; }); };
  return g;
}
