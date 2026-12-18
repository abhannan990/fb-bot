// "He Lost 25 Days in a Cave" (What If): Michel Siffre, 16 July 1962, 130 m down the Scarasson abyss (Maritime Alps), 63 days with no
// clock or daylight, below freezing; counting to 120 took ~5 min; his day drifted to ~24.5 h; told it was over on 14 Sept he thought it was 20 Aug.
// (Wikipedia; IFLScience 2024). BRIGHT look: blue-white glowing ice cave with a warm lantern camp, sunny mountain shaft entrance, body-clock dial world.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { loadCast, makeReal } from './realperson.js';
import { BEATS, CAPS, WORD } from './timing.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = t => { t = clamp(t); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const range = (t, a, d) => clamp((t - a) / d);
const L3 = (a, b, t) => a.clone().lerp(b, t);
const back = t => { t = clamp(t); const s = 1.7; return 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2); };   // overshoot then settle
export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [];

const gl = new GLTFLoader();
const PH = {};
for (const n of ['wooden_lantern_01', 'wooden_crate_01', 'binder_notebook', 'wooden_ladder'])
  PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const HAVE = {};
const WANT = ['kimodo/cv_shiver', 'kimodo/cv_count', 'kimodo/cv_phone', 'kimodo/cv_climb', 'kimodo/vb_climbdown', 'kimodo/fb_coldhands', 'kimodo/sit_shock', 'kimodo/sitphone', 'kimodo/aw_write', '13_04'];
const okClips = [];
for (const c of WANT) { const r = await fetch(c.includes('/') ? `./assets/lib/${c}.bvh` : `./assets/bvh/${c}.bvh`, { method: 'HEAD' }).catch(() => null); if (r && r.ok) { okClips.push(c); HAVE[c] = 1; } }
await loadCast(['real_teen'], okClips);
const clipOr = (...c) => c.find(x => HAVE[x]) || '56_07';
const TL = new THREE.TextureLoader();
const tex = (p, rep = 1, srgb = false) => { const t = TL.load(p); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = (n, rep, o = {}) => new THREE.MeshStandardMaterial({ map: tex(`./assets/ph/tex/${n}/Diffuse.jpg`, rep, true), normalMap: tex(`./assets/ph/tex/${n}/nor_gl.jpg`, rep),
  roughnessMap: tex(`./assets/ph/tex/${n}/Rough.jpg`, rep), ...o });
const prop = (n, pos, ry = 0, s = 1) => { const o = PH[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tx = (c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const FONT = 'Montserrat, Cap, Arial, sans-serif';
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.6, ...o });


const scene = new THREE.Scene();
scene.userData.sky = new THREE.Object3D();
scene.background = new THREE.Color(0x0b1d33);
let s0 = 5; const rnd = () => (s0 = (s0 * 16807) % 2147483647) / 2147483647;
function noisy(geo, amp, f = 2.0, seed = 1) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
  const n = Math.sin(x * f + seed) * Math.cos(y * f * 1.3 + seed * 2) + 0.5 * Math.sin(z * f * 2.1 + y * 1.7) + 0.25 * Math.sin((x + z) * f * 4.3); const l = Math.hypot(x, y, z) || 1;
  p.setXYZ(i, x + x / l * n * amp, y + y / l * n * amp, z + z / l * n * amp); } geo.computeVertexNormals(); return geo; }

// ======================= 1. the ice cave camp (bright blue-white ice + warm lantern) =======================
const C = new THREE.Group(); scene.add(C);
const rockM = pbr('mossy_stone_wall', 3, { color: 0xc8dcee, roughness: 0.7, emissive: 0x1a3550, emissiveIntensity: 0.5 });
{ const dome = new THREE.Mesh(noisy(new THREE.SphereGeometry(4.2, 96, 64), 0.35, 1.6, 3), rockM); dome.material.side = THREE.BackSide; dome.scale.set(1.2, 0.7, 1.0); dome.position.y = 0.9; dome.receiveShadow = true; C.add(dome);
  const fl = new THREE.Mesh(new THREE.CircleGeometry(4.6, 64), new THREE.MeshPhysicalMaterial({ color: 0xe8f6ff, roughness: 0.3, clearcoat: 0.8, normalMap: tex('./assets/ph/tex/worn_concrete_floor/nor_gl.jpg', 4) })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; C.add(fl);
  // ice sheets + glowing ice columns/icicles around the camp
  const iceM = new THREE.MeshPhysicalMaterial({ color: 0xcfefff, emissive: 0x5fc8ff, emissiveIntensity: 0.55, roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.88 });
  for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2 + rnd() * 0.2, r = 2.4 + rnd() * 1.2; const h = 0.6 + rnd() * 1.6;
    const ic = new THREE.Mesh(noisy(new THREE.ConeGeometry(0.12 + rnd() * 0.22, h, 10, 6), 0.03, 6, i), iceM); ic.position.set(Math.cos(a) * r, h / 2, Math.sin(a) * r); C.add(ic);
    const top = new THREE.Mesh(noisy(new THREE.ConeGeometry(0.08 + rnd() * 0.12, 0.5 + rnd() * 0.9, 8, 4), 0.02, 6, i + 50), iceM); top.rotation.x = Math.PI; top.position.set(Math.cos(a + 0.1) * (r - 0.3), 2.85 - rnd() * 0.3, Math.sin(a + 0.1) * (r - 0.3)); C.add(top); }
  const sheet = new THREE.Mesh(noisy(new THREE.SphereGeometry(1.6, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), 0.12, 2.5, 7), iceM); sheet.scale.set(1.6, 0.5, 0.6); sheet.position.set(0, 0, -3.0); C.add(sheet); }
// camp: orange tent, crate table, lantern, notebook, field telephone
const TENT = new THREE.Group(); TENT.position.set(-1.3, 0, -0.9); TENT.rotation.y = 0.5; C.add(TENT);
{ const tm = std(0xff7a2a, { roughness: 0.75, side: THREE.DoubleSide }); const g = new THREE.ConeGeometry(0.95, 1.3, 4, 1, true); const t = new THREE.Mesh(g, tm); t.position.y = 0.65; t.rotation.y = Math.PI / 4; t.castShadow = true; TENT.add(t);
  const door = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.8), std(0x2a1a10, { roughness: 1 })); door.position.set(0, 0.4, 0.66); door.rotation.x = -0.45; TENT.add(door); }
const crate = prop('wooden_crate_01', [0.55, 0, -0.35], 0.2, 1); C.add(crate); const crateTop = new THREE.Box3().setFromObject(crate).max.y;
const lantern = prop('wooden_lantern_01', [0.4, crateTop, -0.4], 0, 1.2); C.add(lantern);
C.add(prop('binder_notebook', [0.72, crateTop, -0.25], -0.5, 1));
const lampL = new THREE.PointLight(0xffb060, 6, 6, 1.3); lampL.position.set(0.4, crateTop + 0.3, -0.4); lampL.castShadow = true; lampL.shadow.mapSize.set(1024, 1024); C.add(lampL);
const coolL = new THREE.HemisphereLight(0xdff4ff, 0x7a9cba, 2.4); C.add(coolL);
const iceGlow = new THREE.PointLight(0x7fd8ff, 4, 9, 1.2); iceGlow.position.set(0, 2.2, -2.2); C.add(iceGlow);
const keyC = new THREE.DirectionalLight(0xe8f6ff, 1.4); keyC.position.set(2, 3, 3); C.add(keyC);
const PHONE = (() => { const g = new THREE.Group(); g.position.set(0.85, crateTop, -0.5); g.rotation.y = -0.4; C.add(g);
  const b = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.1, 0.14, 3, 0.015), std(0x3a4a2a, { roughness: 0.5 })); b.position.y = 0.05; g.add(b);
  const crank = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.07, 8), std(0x222222)); crank.rotation.z = Math.PI / 2; crank.position.set(0.13, 0.06, 0); g.add(crank);
  const hs = new THREE.Group(); const hm = std(0x161616, { roughness: 0.35 });
  const bar = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.13, 6, 12), hm); bar.rotation.z = Math.PI / 2; hs.add(bar);
  for (const sx of [-0.075, 0.075]) { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.03, 16), hm); cup.position.set(sx, -0.012, 0); hs.add(cup); }
  hs.position.set(0, 0.115, 0); g.add(hs); hs.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { g, hs, ring(t, on) { g.position.y = crateTop + (on ? Math.abs(Math.sin(t * 60)) * 0.006 : 0); g.rotation.z = on ? Math.sin(t * 70) * 0.03 : 0; } }; })();
const breath = (() => { const N = 60, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.025, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.0, depthWrite: false })); m.userData.noClip = true; scene.add(m);
  return { set(at, dir, t, on) { m.material.opacity = on ? 0.3 : 0; for (let i = 0; i < N; i++) { const k = ((t * 0.8 + i / N) % 1); p[i * 3] = at.x + dir.x * (0.06 + k * 0.35) + Math.sin(i * 7) * 0.03 * k; p[i * 3 + 1] = at.y + k * 0.08 + Math.cos(i * 3) * 0.02 * k; p[i * 3 + 2] = at.z + dir.z * (0.06 + k * 0.35) + Math.cos(i * 5) * 0.03 * k; } g.attributes.position.needsUpdate = true; } }; })();
const snow = (() => { const N = 500, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3); for (let i = 0; i < N; i++) { p[i * 3] = (rnd() - 0.5) * 6; p[i * 3 + 1] = rnd() * 3; p[i * 3 + 2] = (rnd() - 0.5) * 6; } g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const [c, x] = canvas(64, 64); const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size: 0.015, map: new THREE.CanvasTexture(c), transparent: true, opacity: 0.8, depthWrite: false, color: 0xdff4ff })); C.add(m); return m; })();
// tear-off calendar (flies pages)
const CAL = (() => { const g = new THREE.Group(); scene.add(g); const mk = () => { const [c, x] = canvas(360, 420); const t = tx(c); return { c, x, t }; };
  const back = mk(), page = mk(); const pm = new THREE.MeshStandardMaterial({ map: page.t, roughness: 0.7 }), bm = new THREE.MeshStandardMaterial({ map: back.t, roughness: 0.7 });
  const B = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.42), bm); g.add(B); const Pg = new THREE.Group(); g.add(Pg); const P = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.42), pm); P.position.y = -0.21; Pg.add(P); Pg.position.set(0, 0.21, 0.002);
  const draw = (o, mon, day, red) => { const { x } = o; x.fillStyle = '#fbf8f0'; x.fillRect(0, 0, 360, 420); x.fillStyle = red ? '#d62828' : '#2a5bb3'; x.fillRect(0, 0, 360, 110); x.fillStyle = '#fff'; x.font = `900 70px ${FONT}`; x.textAlign = 'center'; x.fillText(mon, 180, 82);
    x.fillStyle = red ? '#d62828' : '#222'; x.font = `900 210px ${FONT}`; x.fillText(String(day), 180, 330); x.font = `700 40px ${FONT}`; x.fillStyle = '#555'; x.fillText('1962', 180, 395); o.t.needsUpdate = true; };
  const dates = []; for (let d = 16; d <= 31; d++) dates.push(['JULY', d]); for (let d = 1; d <= 31; d++) dates.push(['AUG', d]); for (let d = 1; d <= 14; d++) dates.push(['SEPT', d]);
  let last = ''; g.traverse(o => { o.userData.noClip = true; });
  return { g, dates, set(i, flip, red = false) { i = Math.max(0, Math.min(dates.length - 1, Math.floor(i))); const key = i + ':' + red; if (key !== last) { const a = dates[i], b = dates[Math.min(dates.length - 1, i + 1)]; draw(page, a[0], a[1], red && i === dates.length - 1); draw(back, b[0], b[1], red); last = key; }
    Pg.rotation.x = -flip * 2.6; P.visible = flip < 0.98; } }; })();
const idx = (mon, d) => CAL.dates.findIndex(([m, dd]) => m === mon && dd === d);

// ======================= 2. sunny mountain + the shaft (far right) =======================
const SO = V(40, 0, 0);
const top = new THREE.Group(); top.position.copy(SO); scene.add(top);
{ const sky = new THREE.Mesh(new THREE.SphereGeometry(40, 32, 16), new THREE.MeshBasicMaterial({ color: 0x7fc4f2, side: THREE.BackSide })); top.add(sky);
  const gnd = new THREE.Mesh(noisy(new THREE.PlaneGeometry(40, 40, 120, 120).rotateX(-Math.PI / 2), 0.0), pbr('grey_stone_path', 10, { color: 0xc8c2b8, roughness: 0.9 })); gnd.receiveShadow = true; top.add(gnd);
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; const m = new THREE.Mesh(noisy(new THREE.ConeGeometry(4 + rnd() * 3, 6 + rnd() * 6, 24, 8), 0.5, 0.6, i), new THREE.MeshStandardMaterial({ color: 0xa8b0ba, roughness: 0.9, flatShading: false })); m.position.set(Math.cos(a) * 20, 2, Math.sin(a) * 20 - 6); top.add(m);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(1.8, 2.2, 24), std(0xffffff, { roughness: 0.6 })); cap.position.set(Math.cos(a) * 20, 2 + (6 + rnd() * 3) / 2, Math.sin(a) * 20 - 6); top.add(cap); }
  const sun = new THREE.DirectionalLight(0xfff2dc, 3.2); sun.position.set(4, 8, 5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); top.add(sun, sun.target);
  top.add(new THREE.HemisphereLight(0xdff0ff, 0x8a8070, 1.4)); }
// the shaft: a dark hole with a ladder going down, depth meter on the side
const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 12, 48, 8, true), pbr('mossy_stone_wall', 2, { color: 0x8a96a2, roughness: 0.9, side: THREE.BackSide })); hole.position.set(0, -6, 0); top.add(hole);
{ const rim = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.12, 12, 48), std(0x9a948a, { roughness: 0.9 })); rim.rotation.x = Math.PI / 2; top.add(rim);
  const ropeM = std(0xd9b36a, { roughness: 0.95 }); for (const sx of [-0.2, 0.2]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 12, 8), ropeM); r.position.set(sx, -5.0, -0.55); top.add(r); }
  for (let i = 0; i < 40; i++) { const rung = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.42, 8), std(0x8a6a40)); rung.rotation.z = Math.PI / 2; rung.position.set(0, 0.5 - i * 0.3, -0.55); top.add(rung); }
  const hl = new THREE.PointLight(0xfff0d0, 2.5, 6, 1.2); hl.position.set(0, -1.0, 0.2); top.add(hl); }

// ======================= 3. body-clock world: big glowing 24 h dial on a sky that goes dark (far below) =======================
const XO = V(0, -40, 0);
const ck = new THREE.Group(); ck.position.copy(XO); scene.add(ck);
const ckBg = new THREE.Mesh(new THREE.SphereGeometry(20, 32, 16), new THREE.MeshBasicMaterial({ color: 0x5fb0ee, side: THREE.BackSide, toneMapped: false })); ck.add(ckBg);
ck.add(new THREE.HemisphereLight(0xffffff, 0x556677, 2.2)); { const d = new THREE.DirectionalLight(0xffffff, 1.6); d.position.set(1, 2, 3); ck.add(d); }
const DIAL = (() => { const g = new THREE.Group(); ck.add(g); const [c, x] = canvas(1024, 1024); const t = tx(c);
  x.fillStyle = '#fbfbf6'; x.beginPath(); x.arc(512, 512, 500, 0, 7); x.fill(); x.lineWidth = 18; x.strokeStyle = '#1d2a44'; x.stroke();
  const gr = x.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, 'rgba(255,214,90,0.35)'); gr.addColorStop(0.5, 'rgba(255,214,90,0.10)'); gr.addColorStop(0.5, 'rgba(40,60,120,0.12)'); gr.addColorStop(1, 'rgba(40,60,120,0.35)');
  x.fillStyle = gr; x.beginPath(); x.arc(512, 512, 480, 0, 7); x.fill();
  x.fillStyle = '#1d2a44'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `900 64px ${FONT}`;
  for (let h = 0; h < 24; h++) { const a = h / 24 * Math.PI * 2 + Math.PI / 2; const r = 410; if (h % 3 === 0) x.fillText(String(h), 512 + Math.cos(a) * r, 512 + Math.sin(a) * r);
    x.lineWidth = h % 3 === 0 ? 10 : 5; x.beginPath(); x.moveTo(512 + Math.cos(a) * 470, 512 + Math.sin(a) * 470); x.lineTo(512 + Math.cos(a) * 440, 512 + Math.sin(a) * 440); x.stroke(); }
  x.font = `900 54px ${FONT}`; x.fillStyle = '#d62828'; x.fillText('BODY CLOCK', 512, 330);
  const face = new THREE.Mesh(new THREE.CircleGeometry(1, 96), new THREE.MeshStandardMaterial({ map: t, roughness: 0.4 })); g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(1.02, 0.05, 16, 96), new THREE.MeshPhysicalMaterial({ color: 0xffc23a, metalness: 0.9, roughness: 0.25 })); g.add(rim);
  const handM = std(0x1d2a44, { roughness: 0.3 }); const hd = new THREE.Group(); g.add(hd); const hm = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.78, 0.03, 2, 0.01), handM); hm.position.set(0, 0.36, 0.03); hd.add(hm);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.05, 32), new THREE.MeshPhysicalMaterial({ color: 0xffc23a, metalness: 0.9, roughness: 0.25 })); cap.rotation.x = Math.PI / 2; cap.position.z = 0.05; g.add(cap);
  // ghost hand = the real (sun) time
  const gh = new THREE.Group(); g.add(gh); const gm = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.7, 0.02, 2, 0.01), new THREE.MeshBasicMaterial({ color: 0xffb020, transparent: true, opacity: 0.85, toneMapped: false })); gm.position.set(0, 0.33, 0.02); gh.add(gm);
  const sunI = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 16), new THREE.MeshBasicMaterial({ color: 0xffd23a, toneMapped: false })); g.add(sunI);
  return { g, set(hours, realHours, sunOn) { hd.rotation.z = -hours / 24 * Math.PI * 2 + Math.PI; gh.rotation.z = -realHours / 24 * Math.PI * 2 + Math.PI; gh.visible = realHours != null;
    const a = -realHours / 24 * Math.PI * 2 + Math.PI / 2 + Math.PI; sunI.position.set(Math.cos(a) * 1.35, Math.sin(a) * 1.35, 0.05); sunI.visible = sunOn > 0.05; sunI.scale.setScalar(Math.max(0.01, sunOn)); } }; })();

// ======================= people =======================
const MAN = makeReal({ who: 'real_teen', idle: [0.3, 0.35] }); scene.add(MAN.root);
MAN.root.traverse(o => { if (o.isMesh && /casualsuit/i.test(o.name)) { o.material = o.material.clone(); o.material.map = null; o.material.normalMap = null; o.material.color.set(0x2f5d8c); o.material.roughness = 0.9; o.material.needsUpdate = true; } });
function place(P, t, at, ry, clip, from = 0, speed = 1, extra = {}) { P.root.visible = true; P.tick(t); P.root.position.copy(at); P.root.quaternion.setFromEuler(new THREE.Euler(0, ry, 0)); P.setPose({ clip, from, speed, ...extra }); }
const handset = PHONE.hs;
function holdHandset(on) {   // world-space: the handset sits in whichever hand is up at the ear, bar pointing from ear to mouth
  if (!on) { if (handset.parent !== PHONE.g) { PHONE.g.add(handset); handset.position.set(0, 0.115, 0); handset.rotation.set(0, 0, 0); } return; }
  if (handset.parent !== C) C.add(handset);
  MAN.root.updateMatrixWorld(true); const hp = MAN.headPos(), lh = MAN.B.LeftHand.getWorldPosition(V()), rh = MAN.B.RightHand.getWorldPosition(V());
  const h = lh.distanceTo(hp) < rh.distanceTo(hp) ? MAN.B.LeftHand : MAN.B.RightHand; const hw = h.getWorldPosition(V());
  const mid = h.children[0] ? h.children[0].getWorldPosition(V()) : hw; const at = hw.clone().lerp(mid, 0.6); at.addScaledVector(at.clone().sub(MAN.B.Head.getWorldPosition(V())).normalize(), 0.045);
  handset.position.copy(at); const mo = MAN.mouthPos(); handset.lookAt(mo); handset.rotateY(Math.PI / 2); }
// ======================= cameras / helpers =======================
const CAM = new THREE.PerspectiveCamera(40, 720 / 1280, 0.02, 120);
function shotCam(pos, look, fov = 40, roll = 0) { CAM.fov = fov; CAM.position.copy(pos); CAM.up.set(Math.sin(roll), Math.cos(roll), 0); CAM.lookAt(look); CAM.updateProjectionMatrix(); }
const hand = (t, k = 1) => V(Math.sin(t * 1.3) * 0.004 * k, Math.sin(t * 1.9 + 1) * 0.003 * k, 0);
const faceKey = new THREE.SpotLight(0xfff0e0, 0, 5, 0.5, 0.7, 1.5); scene.add(faceKey, faceKey.target);
function base(t, w = 'cave') { MAN.root.visible = false; C.visible = w === 'cave'; top.visible = w === 'top'; ck.visible = w === 'clock'; faceKey.intensity = 0; CAL.g.visible = false; holdHandset(false); PHONE.ring(t, false);
  breath.set(V(), V(), t, false); snow.rotation.y = t * 0.02; snow.position.y = -((t * 0.15) % 0.5); lampL.intensity = 6 + Math.sin(t * 9) * 0.4 + Math.sin(t * 23) * 0.2; }
function fwd(P) { const f = P.mouthPos().sub(P.headPos()); f.y = 0; return f.normalize(); }
function faceCam(P, t, d, side = 0.3, fov = 28, look = 0, up = 0) { const hp = P.headPos(), f = fwd(P), sv = V(-f.z, 0, f.x);
  shotCam(hp.clone().addScaledVector(f, d).addScaledVector(sv, d * side).add(V(0, up, 0)).add(hand(t, 1.5)), hp.clone().add(V(0, look, 0)), fov, 0.02);
  faceKey.position.copy(hp).addScaledVector(f, 0.7).addScaledVector(sv, 0.3).add(V(0, 0.3, 0)); faceKey.target.position.copy(hp); faceKey.intensity = 1.6; return hp; }
const blinkAt = (t, p = 2.3) => (t % p < 0.12 ? 1 : 0);
const sCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(SO), look.clone().add(SO), fov, roll);
const cCam = (pos, look, fov = 34, roll = 0) => shotCam(pos.clone().add(XO), look.clone().add(XO), fov, roll);
const gfxBox = (html, top = 14) => `<div style="position:absolute;left:0;right:0;top:${top}%;text-align:center">${html}</div>`;
const chip = (s, bg = '#ffd23f', col = '#111', size = 64) => `<span style="display:inline-block;font:900 ${size}px Montserrat,Cap,sans-serif;background:${bg};color:${col};padding:10px 26px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.35)">${s}</span>`;
const pop = (t, at) => 1 + 0.25 * Math.exp(-Math.max(0, t - at) * 10);
const Q = (t) => `<div style="position:absolute;left:10px;right:10px;top:6%;text-align:center;white-space:nowrap;font:900 66px/1.08 Montserrat,Cap,sans-serif;color:#ffe11a;-webkit-text-stroke:6px #000;paint-order:stroke fill;transform:scale(${1 + 0.12 * Math.exp(-t * 8)})">LOST 25 DAYS<br>IN A CAVE?!</div>`;
const SEAT = V(0.15, 0, 0.05);   // sitting by the crate, facing +z-ish
function calCam(dx = 0.052, dy = 0.0, d = 0.5, sc = 0.22) { CAL.g.visible = true; const f = V(); CAM.getWorldDirection(f); const r = V().crossVectors(f, CAM.up).normalize(); const u = V().crossVectors(r, f).normalize();
  const halfW = d * Math.tan(CAM.fov * Math.PI / 360) * CAM.aspect; dx = Math.min(dx, halfW - 0.18 * sc - 0.012);
  CAL.g.position.copy(CAM.position).addScaledVector(f, d).addScaledVector(r, dx).addScaledVector(u, dy); CAL.g.scale.setScalar(sc); CAL.g.quaternion.copy(CAM.quaternion); }
function calAt(P, t, k, i0, i1, red = false, dist = 0.55) { CAL.g.visible = true; const hp = P.headPos(); CAL.g.position.copy(hp).add(V(0.0, -0.05, dist)); CAL.g.lookAt(CAM.position); const f = (k * (i1 - i0)); CAL.set(i0 + Math.floor(f), f % 1, red); }

// ======================= shots =======================
const FN = [
  // 0 HOOK: frame 1 = calendar pages ripping off in front of him (AUG 20 -> SEPT 14) in the glowing ice cave + yellow question; push in on his shocked face
  (t, T) => { base(t); place(MAN, t, SEAT, 0.25, clipOr('kimodo/sit_shock', 'kimodo/cv_phone'), 0.6 + t * 0.2, 1.0); MAN.setFace({ wide: 0.9, brow: 0.8, jaw: 0.25, blink: 0, look: [0, 0] });
    const hp = MAN.headPos(); const k = smooth(t / T.dur);
    shotCam(L3(hp.clone().add(V(0.35, 0.02, 1.6)), hp.clone().add(V(0.2, 0.0, 1.05)), k).add(hand(t, 2)), hp.clone().add(V(0.07, -0.12, 0)), 36, 0.03);
    faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.8;
    calCam(); const f = smooth(range(t, 0.0, 1.6)) * (idx('SEPT', 14) - idx('AUG', 20)); CAL.set(idx('AUG', 20) + Math.floor(f), t < 1.6 ? f % 1 : 0, t >= 1.6);
    return { exposure: 1.1, bloom: 0.4, gfx: Q(t) }; },
  // 1 1962: he climbs down a ladder into the shaft (sunny mountain), depth counter 0 -> 130 m
  (t, T) => { base(t, 'top'); const y = lerp(0.2, -3.6, smooth(t / T.dur)); place(MAN, t, SO.clone().add(V(0, y, -0.2)), Math.PI, clipOr('kimodo/cv_climb', 'kimodo/vb_climbdown'), 0.2, 1.0); MAN.setFace({ brow: 0.1, blink: blinkAt(t), look: [0, -0.4] });
    const k = smooth(t / T.dur); sCam(V(0.35, y - 1.3, 0.45).add(hand(t, 2)), V(0, y + 0.9, -0.3), 60, 0.04 - 0.08 * k);
    return { exposure: 1.05, gfx: gfxBox(chip('1962', '#fff', '#1d4fa0', 60) + '<br><br>' + chip(Math.round(130 * smooth(range(t, 0.3, T.dur - 0.4))) + ' m DOWN', '#ffd23f', '#111', 84), 10) }; },
  // 2 no clock, no sunlight, freezing ice: wide of the glowing cave, he hugs himself and shivers, breath fog
  (t, T) => { base(t); place(MAN, t, V(0.0, 0, 0.6), 0.3, clipOr('kimodo/cv_shiver', 'kimodo/fb_coldhands'), 0.3, 1.0); MAN.setFace({ worry: 0.7, brow: 0.3, jaw: 0.15 + 0.1 * Math.sin(t * 30), blink: blinkAt(t), look: [0, 0] });
    const hp = MAN.headPos(); breath.set(MAN.mouthPos(), fwd(MAN), t, true); const k = smooth(t / T.dur);
    shotCam(L3(V(1.3, 1.5, 3.0), V(1.0, 1.45, 2.4), k).add(hand(t, 2)), hp.clone().add(V(-0.2, -0.35, 0)), 44, 0.02);
    const chips = [t > 0.0 ? chip('NO CLOCK', '#ff4d4d', '#fff', 56 * pop(t, 0)) : '', t > 0.7 ? chip('NO SUN', '#ff4d4d', '#fff', 56 * pop(t, 0.7)) : '', t > 1.4 ? chip('BELOW 0 °C', '#7fd8ff', '#111', 56 * pop(t, 1.4)) : ''].filter(Boolean).join('<br><br>');
    return { exposure: 1.1, bloom: 0.4, gfx: gfxBox(chips, 10) }; },
  // 3 counting to 120 took him 5 whole minutes: he counts on his fingers; count crawls, stopwatch races
  (t, T) => { base(t); place(MAN, t, SEAT, 0.25, clipOr('kimodo/cv_count', 'kimodo/aw_write'), 0.4, 1.0); MAN.setFace({ brow: -0.1, jaw: 0.12 * (Math.sin(t * 9) > 0 ? 1 : 0), blink: blinkAt(t * 0.6), look: [0, -0.1] });
    const k = smooth(t / T.dur); const hp = MAN.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.6;
    shotCam(L3(hp.clone().add(V(0.3, -0.3, 1.3)), hp.clone().add(V(0.22, -0.3, 1.05)), k).add(hand(t, 2)), hp.clone().add(V(0, -0.18, 0)), 40, 0.02); const n = Math.round(120 * k), sec = Math.round(300 * k);
    return { exposure: 1.1, gfx: gfxBox(chip('COUNT: ' + n, '#fff', '#1d4fa0', 66) + '<br><br>' + chip(`${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`, '#111', '#ffd23f', 92), 10) }; },
  // 4 without the sun his body clock drifted, days got longer: dial world, sun fades, his hand drifts behind the real time
  (t, T) => { base(t, 'clock'); const k = range(t, 0, T.dur); const real = 8 + 30 * k, body = 8 + 30 * k / (24.5 / 24) - 5 * smooth(range(t, T.dur * 0.3, T.dur * 0.7)); const sunK = 1 - smooth(range(t, 0.2, 0.8));
    DIAL.set(body, real, sunK); ckBg.material.color.setRGB(lerp(0.12, 0.37, sunK), lerp(0.25, 0.69, sunK), lerp(0.48, 0.93, sunK));
    cCam(L3(V(0.5, -0.3, 4.6), V(0.1, -0.05, 3.9), smooth(k)).add(hand(t, 3)), V(0, 0, 0), 40, 0.05 - 0.08 * k);
    return { exposure: 1.1, bloom: 0.5, gfx: gfxBox(t > T.dur * 0.45 ? chip('1 DAY = 24.5 h', '#ffd23f', '#111', 70 * pop(t, T.dur * 0.45)) : chip('NO SUN', '#ff4d4d', '#fff', 70), 10) }; },
  // 5 the team called him up: the field phone rings and shakes, he grabs it; "HE THOUGHT: AUG 20"
  (t, T) => { base(t); const H = Math.min(1.1, T.dur * 0.4);
    if (t < H) { PHONE.ring(t, true); const pp = PHONE.g.position.clone(); shotCam(pp.clone().add(V(-0.2 + 0.08 * t, 0.4, 0.85 - 0.15 * t)).add(hand(t, 3)), pp.clone().add(V(-0.15, 0.08, 0)), 38, 0.04);
      place(MAN, t, SEAT, 0.25, clipOr('kimodo/cv_count', 'kimodo/aw_write'), 0.4, 1.0); return { exposure: 1.1, gfx: gfxBox(chip('RING RING!', '#ff4d4d', '#fff', 80 * pop(t, 0)), 12) }; }
    place(MAN, t, SEAT, 0.25, clipOr('kimodo/sit_shock', 'kimodo/cv_count'), 0.1, 0.3); MAN.setFace({ smile: 0.3, brow: 0.2, blink: blinkAt(t), look: [0.3, -0.1] }); PHONE.ring(t, t < H + 0.6);
    const hp = MAN.headPos(), pp = PHONE.g.position.clone(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.6;
    shotCam(L3(hp.clone().add(V(0.25, 0.0, 1.45)), hp.clone().add(V(0.18, 0.0, 1.15)), smooth(range(t, H, T.dur - H))).add(hand(t, 2)), hp.clone().add(V(0, -0.15, 0)), 38, 0.02);
    return { exposure: 1.1, gfx: gfxBox(chip('HE THOUGHT:', '#fff', '#1d4fa0', 54) + '<br><br>' + chip('AUG 20', '#2a5bb3', '#fff', 96 * pop(t, H)), 10) }; },
  // 6 It was September 14th: calendar slams to SEPT 14 (red), his shock (head jerk)
  (t, T) => { base(t); place(MAN, t, SEAT, 0.25, clipOr('kimodo/sit_shock', 'kimodo/cv_phone'), 1.0 + t * 0.6, 1.0); MAN.setFace({ wide: 1.0, brow: 0.9, jaw: 0.35, blink: 0, look: [0, 0] });
    const hp = MAN.headPos(); faceCam(MAN, t, 0.95 - 0.25 * smooth(t / T.dur), 0.3, 34, -0.12, 0.0);
    
    return { exposure: 1.1, flash: t < 0.1 ? [255, 255, 255, 0.4] : null, gfx: gfxBox(chip('SEPT 14', '#d62828', '#fff', 110 * pop(t, 0)) + '<br><br>' + chip('25 DAYS LOST', '#ffd23f', '#111', 60), 10) }; },
  // 7 END: your brain can't count days without the sun: slow crane up from the camp to the glowing ice roof; he sits small by the lantern (loops to the calendar)
  (t, T) => { base(t); place(MAN, t, SEAT, 0.25, clipOr('kimodo/cv_count', 'kimodo/aw_write'), 0.4 + t * 0.3, 0.8); MAN.setFace({ worry: 0.3, blink: blinkAt(t), look: [0, -0.1] });
    if (t < 2.2) { const k = smooth(t / 2.2); shotCam(L3(V(1.0, 1.0, 1.8), V(1.6, 2.0, 2.6), k).add(hand(t, 2)), L3(V(0.2, 0.8, -0.1), V(0, 0.9, -0.6), k), 44, 0.02); return { exposure: 1.1, bloom: 0.45 }; }
    const hp = MAN.headPos(); faceKey.position.copy(hp).add(V(0.3, 0.3, 0.9)); faceKey.target.position.copy(hp); faceKey.intensity = 1.6; const k = smooth(range(t, 2.2, T.dur - 2.2));
    shotCam(L3(hp.clone().add(V(0.3, 0.0, 1.5)), hp.clone().add(V(0.2, 0.0, 1.2)), k).add(hand(t, 2)), hp.clone().add(V(0.07, -0.12, 0)), 36, 0.02);
    calCam(); const f = k * 12; CAL.set(Math.floor(f), f % 1);
    return { exposure: 1.1, bloom: 0.4 }; },
];
const CUTS = { 1: [1.4, 2.8], 2: [1.2, 2.2], 3: [1.3], 4: [1.5, 3.0], 5: [1.1, 2.3], 7: [2.2] };
const PUNCH = { 1: [[1.4, 0.8], [2.8, 0.8]], 2: [[1.2, 0.72], [2.2, 0.85]], 3: [[1.3, 0.8]], 4: [[1.5, 0.82], [3.0, 0.8]], 5: [[2.3, 0.8]] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, cuts: CUTS[i] || [], build: () => {
  const T = { dur: b - a };
  return { scene, camera: CAM, update(lt) { const r = FN[i](lt, T) || {}; for (const [c, k] of PUNCH[i] || []) if (lt >= c) { CAM.fov *= k; CAM.updateProjectionMatrix(); } return r; } }; } }));
window.__dbg = { MAN, CAM, scene, THREE, HAVE };
scene.traverse(o => { if (!o.isMesh || o.isSkinnedMesh || o.geometry.type !== 'SphereGeometry') return; for (let p = o.parent; p; p = p.parent) if (/head/i.test(p.name) && p.isBone) { o.userData.noClip = true; break; } });
