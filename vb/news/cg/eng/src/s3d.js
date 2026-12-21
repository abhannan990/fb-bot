// Studio cut-away of the machine (Blue Paw Print-style): black glossy floor, one spotlight, cyan x-ray highlight.
// window.renderAt(t) draws one frame; window.marks(t) returns the 5 crew stations projected to screen (0..1).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
const W = innerWidth, H = innerHeight;
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(devicePixelRatio); R.setSize(W, H); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; document.body.appendChild(R.domElement);
const S = new THREE.Scene(); S.background = new THREE.Color(0x020304); S.fog = new THREE.Fog(0x020304, 9, 22);
const C = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
// floor: mirror + dark satin layer on top = glossy black studio floor
const mir = new Reflector(new THREE.CircleGeometry(30, 64), { textureWidth: W * devicePixelRatio * 0.5, textureHeight: H * devicePixelRatio * 0.5, color: 0x777777 });
mir.rotation.x = -Math.PI / 2; S.add(mir);
const sat = new THREE.Mesh(new THREE.CircleGeometry(30, 64), new THREE.MeshStandardMaterial({ color: 0x050607, roughness: 0.55, metalness: 0, transparent: true, opacity: 0.82 }));
sat.rotation.x = -Math.PI / 2; sat.position.y = 0.002; sat.receiveShadow = true; S.add(sat);
// light pool on the floor under the tank
const pool = new THREE.Mesh(new THREE.CircleGeometry(4.2, 64), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  map: (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); const g = x.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, 'rgba(120,130,140,.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c); })() }));
pool.rotation.x = -Math.PI / 2; pool.position.y = 0.004; S.add(pool);
const key = new THREE.SpotLight(0xfff1dc, 260, 30, 0.42, 0.65, 1.6); key.position.set(1.5, 9, 2.5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; S.add(key); S.add(key.target);
const rim = new THREE.DirectionalLight(0x9fd8ff, 1.4); rim.position.set(-6, 3, -6); S.add(rim);
const fill = new THREE.HemisphereLight(0x5a6470, 0x050505, 0.55); S.add(fill);
// ghost (x-ray) material: fresnel cyan, additive
const ghost = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  uniforms: { a: { value: 0 }, col: { value: new THREE.Color(0x35d6ff) } },
  vertexShader: 'varying vec3 n; varying vec3 v; void main(){ vec4 p = modelViewMatrix*vec4(position,1.); n = normalize(normalMatrix*normal); v = normalize(-p.xyz); gl_Position = projectionMatrix*p; }',
  fragmentShader: 'uniform float a; uniform vec3 col; varying vec3 n; varying vec3 v; void main(){ float f = pow(1.-abs(dot(normalize(n),normalize(v))),2.2); gl_FragColor = vec4(col*(0.015+0.42*f)*a, 1.); }' });
const T = new THREE.Group(); S.add(T); const solids = [], ghosts = [];
const gltf = await new GLTFLoader().loadAsync('models/' + (new URLSearchParams(location.search).get('m') || 'm4_sherman') + '.glb');
const m = gltf.scene; m.updateMatrixWorld(true);
let box = new THREE.Box3().setFromObject(m), sz = box.getSize(new THREE.Vector3());
// longest horizontal axis = length; turn it to +x, gun forward decided by ?flip
if (sz.z > sz.x) m.rotation.y = Math.PI / 2;
if (new URLSearchParams(location.search).get('flip')) m.rotation.y += Math.PI;
m.updateMatrixWorld(true); box = new THREE.Box3().setFromObject(m); sz = box.getSize(new THREE.Vector3());
const sc = 6.27 / sz.x; m.scale.multiplyScalar(sc); m.updateMatrixWorld(true); box = new THREE.Box3().setFromObject(m);
const ctr = box.getCenter(new THREE.Vector3()); m.position.sub(new THREE.Vector3(ctr.x, box.min.y, ctr.z)); T.add(m); m.updateMatrixWorld(true);
box = new THREE.Box3().setFromObject(m); window.BOX = [box.min.toArray(), box.max.toArray()];
const meshes = []; m.traverse(o => { if (o.isMesh) meshes.push(o); });
meshes.forEach(o => { o.castShadow = o.receiveShadow = true;
  const mats = Array.isArray(o.material) ? o.material : [o.material]; mats.forEach(q => { q.transparent = true; q.envMapIntensity = 1; solids.push(q); });
  const gm = new THREE.Mesh(o.geometry, ghost); o.add(gm); ghosts.push(gm); });
// crew stations (US Sherman: driver front-left, bow gunner front-right, gunner turret right-front, commander turret right-rear, loader turret left)
const L = box.max.x - box.min.x, Wd = box.max.z - box.min.z, Hh = box.max.y;
const P = (fx, fy, fz) => new THREE.Vector3(box.min.x + fx * L, fy * Hh, box.min.z + fz * Wd);
const ST = [['DRIVER', P(0.75, 0.40, 0.32)], ['BOW GUNNER', P(0.75, 0.40, 0.68)], ['GUNNER', P(0.52, 0.62, 0.64)], ['LOADER', P(0.44, 0.62, 0.34)], ['COMMANDER', P(0.41, 0.70, 0.62)]];
const dots = ST.map(([n, p]) => { const d = new THREE.Mesh(new THREE.SphereGeometry(0.11, 24, 16), new THREE.MeshBasicMaterial({ color: 0x9ff0ff, transparent: true, depthTest: false, blending: THREE.AdditiveBlending })); d.position.copy(p); d.renderOrder = 9; S.add(d); return d; });
// timeline (seconds within the clip): orbit the whole time; x-ray from XR0 to XR1; stations appear after
const q = new URLSearchParams(location.search), DUR = +(q.get('dur') || 8), XR0 = +(q.get('xr0') || 2.2), XR1 = +(q.get('xr1') || 3.4);
const ss = x => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); };
function setT(t) {
  const k = t / DUR, ang = -0.95 + 0.55 * ss(k) + 0.04 * k, rad = 10.2 - 1.3 * ss(k), el = 3.1 - 0.4 * ss(k);
  C.position.set(Math.cos(ang) * rad, el, Math.sin(ang) * rad); C.lookAt(0.0, 1.2, 0); C.updateMatrixWorld();
  const x = ss((t - XR0) / (XR1 - XR0)); ghost.uniforms.a.value = x * 1.0;
  solids.forEach(q => { q.opacity = 1 - 0.82 * x; q.depthWrite = x < 0.5; });
  dots.forEach((d, i) => { const a = ss((t - XR1 - 0.15 * i) / 0.4); d.material.opacity = a; d.scale.setScalar(0.4 + 0.6 * a); });
  return x;
}
window.renderAt = t => { setT(t); R.render(S, C); };
window.marks = t => { setT(t); return ST.map(([n, p], i) => { const v = p.clone().project(C); return { n, x: (v.x + 1) / 2, y: (1 - v.y) / 2 }; }); };
window.DURATION = DUR; window.ready = true;
