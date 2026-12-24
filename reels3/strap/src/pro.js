// Pro Sketchfab soldiers (Mixamo skeleton) driven by our CMU/Kimodo/Quaternius mocap library (20 Dec 2026).
// "WW2 Panzergrenadier 2k" by britdawgmasterfunk (CC BY) re-dressed as a US soldier: uniform atlas re-dyed olive drab,
// German scrim + helmet + pouches hidden, a code M1 helmet on the Head bone.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { loadBVH, makeRig } from './mocap.js';

const MAP = { Hips: 'Hips', Spine: 'LowerBack', Spine1: 'Spine', Spine2: 'Spine1', Neck: 'Neck', Head: 'Head',
  LeftShoulder: 'LeftShoulder', LeftArm: 'LeftArm', LeftForeArm: 'LeftForeArm', LeftHand: 'LeftHand',
  RightShoulder: 'RightShoulder', RightArm: 'RightArm', RightForeArm: 'RightForeArm', RightHand: 'RightHand',
  LeftUpLeg: 'LeftUpLeg', LeftLeg: 'LeftLeg', LeftFoot: 'LeftFoot', LeftToeBase: 'LeftToeBase',
  RightUpLeg: 'RightUpLeg', RightLeg: 'RightLeg', RightFoot: 'RightFoot', RightToeBase: 'RightToeBase' };
const GL = {}, CL = {};
export async function loadPros(names, clips = {}) {
  for (const n of names) if (!GL[n]) GL[n] = await new GLTFLoader().loadAsync(`./assets/${n}.glb`);
  for (const k in clips) CL[k] = await loadBVH(clips[k]);
  if (!CLEAN) CLEAN = await new THREE.TextureLoader().loadAsync('./assets/pz_tunic_clean.png').catch(() => null);
}
let CLEAN = null;   // uniform atlas with the German eagle, collar tabs and sleeve chevron painted out (for British/US soldiers)
const dyed = {};
// re-dye grey-green wool to US olive drab; skin, leather, metal, eyes keep their colours
function odTexture(tex, hue) {
  const key = tex.uuid + hue; if (dyed[key]) return dyed[key];
  const img = tex.image, c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height), a = d.data; const [R, G, B] = hue;
  for (let i = 0; i < a.length; i += 4) { const r = a[i], g = a[i + 1], b = a[i + 2], mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    const skin = r > g + 18 && r > b + 30; const dark = mx < 40; if (skin || dark || mx - mn > 46) continue;
    const l = (r * 0.3 + g * 0.55 + b * 0.15) / 128; a[i] = Math.min(255, R * l); a[i + 1] = Math.min(255, G * l); a[i + 2] = Math.min(255, B * l); }
  x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = tex.flipY; t.wrapS = tex.wrapS; t.wrapT = tex.wrapT; t.anisotropy = 8; return dyed[key] = t;
}
function m1Shell() {
  const prof = [[0, 1], [0.3, 0.975], [0.58, 0.885], [0.79, 0.72], [0.92, 0.5], [0.985, 0.25], [1.0, 0.05], [1.03, -0.03], [1.1, -0.085], [1.15, -0.11]].map(([r, y]) => new THREE.Vector2(r, y));
  const g = new THREE.LatheGeometry(prof, 64); const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), rr = Math.hypot(x, z) || 1, sx = x / rr, cz = z / rr; const low = 1 - Math.min(1, Math.max(0, y / 0.9));
    P.setY(i, y - (0.3 * sx * sx + 0.12 * Math.max(0, -cz)) * low * 0.9); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x4f5232, roughness: 0.78, metalness: 0.2, side: THREE.DoubleSide })); m.castShadow = true; return m;
}
// opts: {who, height, hue [r,g,b] OD dye, helmet: 'm1'|'none'|'own', cap: true (tanker soft cap)}
export function makePro(scene, opts = {}) {
  const src = GL[opts.who || 'pzgren']; const m = SkeletonUtils.clone(src.scene); const g = new THREE.Group(); g.add(m);
  const B = {}; let helmet = null, hat = null, straps = [];
  m.traverse(o => { if (o.isBone) { const mm = o.name.match(/mixamorig:?([A-Za-z]+?)(_\d+)?$/); if (mm && MAP[mm[1]] && !B[MAP[mm[1]]]) B[MAP[mm[1]]] = o; }
    if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; const mn = (o.material && o.material.name) || '';
      if (/scrim|ammopouches/.test(mn)) o.visible = false;
      if (/helmet/.test(mn)) { helmet = o; if (opts.helmet !== 'own') o.visible = false; }
      if (/Material\.003/.test(mn) && o.material.map && opts.hue) { o.material = o.material.clone(); const src = (opts.clean !== false && CLEAN) ? { uuid: 'clean', image: CLEAN.image, flipY: o.material.map.flipY, wrapS: o.material.map.wrapS, wrapT: o.material.map.wrapT } : o.material.map; o.material.map = odTexture(src, opts.hue); }
      if (o.material) { o.material = o.material.clone(); o.material.roughness = Math.max(0.6, o.material.roughness ?? 0.8); o.material.metalness = Math.min(0.1, o.material.metalness ?? 0); } } });
  g.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(m); m.scale.multiplyScalar((opts.height || 1.78) / (bb.max.y - bb.min.y)); g.updateMatrixWorld(true);
  // code helmet where the German one sat (same centre/size), parented to the Head bone
  if (helmet && opts.helmet !== 'own' && opts.helmet !== 'none') {
    const hb = new THREE.Box3().setFromObject(helmet), c = hb.getCenter(new THREE.Vector3()), s = hb.getSize(new THREE.Vector3());
    const H = B.Head; if (opts.beret) {   // commando beret: soft flattened crown pulled to the right, leather band
      const bw = new THREE.Group(); const cl = new THREE.MeshStandardMaterial({ color: opts.beret, roughness: 0.95 });
      const crown = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), cl); crown.scale.set(s.x * 0.5, s.y * 0.13, s.z * 0.5); crown.position.set(-s.x * 0.08, s.y * 0.15, -s.z * 0.02); crown.rotation.z = 0.38; bw.add(crown);
      const band = new THREE.Mesh(new THREE.TorusGeometry(1, 0.08, 8, 40), new THREE.MeshStandardMaterial({ color: 0x1c1610, roughness: 0.6 })); band.rotation.x = Math.PI / 2; band.scale.set(s.x * 0.395, s.z * 0.42, s.y * 0.22); band.position.y = 0; bw.add(band);
      const badge = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), new THREE.MeshStandardMaterial({ color: 0xc8b070, metalness: 0.9, roughness: 0.35 })); badge.scale.set(s.x * 0.06, s.y * 0.07, s.z * 0.02); badge.position.set(s.x * 0.15, s.y * 0.06, s.z * 0.4); bw.add(badge);
      bw.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.noClip = true; } }); bw.position.copy(c).add(new THREE.Vector3(0, s.y * (opts.beretY ?? 0.12), s.z * 0.02)); H.updateMatrixWorld(true); H.attach(bw); }
    else if (opts.shako) {   // 1830s rifleman's shako: tall black cap a little wider at the top, leather peak, brass plate, green plume
      const bw = new THREE.Group(), R = s.x * 0.40, blk = new THREE.MeshStandardMaterial({ color: 0x1b1c1e, roughness: 0.75 }), lea = new THREE.MeshStandardMaterial({ color: 0x0d0c0c, roughness: 0.25 }), bra = new THREE.MeshStandardMaterial({ color: 0xd8b04a, metalness: 0.8, roughness: 0.3 }), add = (ge, m, x, y, z, rx = 0) => { const q = new THREE.Mesh(ge, m); q.position.set(x, y, z); q.rotation.x = rx; q.castShadow = true; q.userData.noClip = true; bw.add(q); return q; };
      const h = s.x * 0.62; add(new THREE.CylinderGeometry(R * 1.16, R, h, 48), blk, 0, h * 0.42, 0).scale.z = 1.12; add(new THREE.CylinderGeometry(R * 1.19, R * 1.19, h * 0.07, 48), lea, 0, h * 0.92, 0).scale.z = 1.12; add(new THREE.CylinderGeometry(R * 1.03, R * 1.03, h * 0.10, 48), lea, 0, -h * 0.03, 0).scale.z = 1.12;
      add(new THREE.CylinderGeometry(R * 1.02, R * 1.18, 0.014, 40, 1, false, -1.05, 2.1), lea, 0, -h * 0.10, R * 0.42, 0.30); const pl = add(new THREE.CylinderGeometry(R * 0.30, R * 0.24, R * 0.10, 8), bra, 0, h * 0.42, R * 1.22, Math.PI / 2); pl.scale.x = 0.9; add(new THREE.SphereGeometry(R * 0.20, 16, 12), new THREE.MeshStandardMaterial({ color: 0x3f8a4a, roughness: 0.95 }), 0, h * 1.08, R * 1.10).scale.y = 1.7;
      bw.position.copy(c).add(new THREE.Vector3(0, s.y * 0.10, 0)); H.updateMatrixWorld(true); H.attach(bw); }
    else if (opts.peaked) {   // officer's peaked cap: band, wide crown raised at the front, black visor, brass badge
      const bw = new THREE.Group(), cl = new THREE.MeshStandardMaterial({ color: 0x5f5638, roughness: 0.85 }), blk = new THREE.MeshStandardMaterial({ color: 0x14110e, roughness: 0.25 }), add = (ge, m, x, y, z, rx = 0) => { const q = new THREE.Mesh(ge, m); q.position.set(x, y, z); q.rotation.x = rx; q.castShadow = true; q.userData.noClip = true; bw.add(q); return q; };
      const R = s.x * 0.40; add(new THREE.CylinderGeometry(R, R * 0.98, s.y * 0.26, 48), cl, 0, 0, 0).scale.z = 1.12; const cr = add(new THREE.SphereGeometry(R * 1.32, 40, 20), cl, 0, s.y * 0.20, 0, -0.16); cr.scale.set(1, 0.28, 1.08); const vz = add(new THREE.CylinderGeometry(R * 1.02, R * 1.16, 0.012 / 1, 40, 1, false, -1.05, 2.1), blk, 0, -s.y * 0.10, R * 0.42, 0.22); vz.scale.y = s.y * 0.6; const bd = add(new THREE.SphereGeometry(R * 0.17, 16, 10), new THREE.MeshStandardMaterial({ color: 0xd8b04a, metalness: 0.8, roughness: 0.3 }), 0, s.y * 0.14, R * 1.24); bd.scale.z = 0.4;
      bw.position.copy(c).add(new THREE.Vector3(0, s.y * 0.16, 0)); H.updateMatrixWorld(true); H.attach(bw); }
    else { const sh = m1Shell(); if (opts.cap) { sh.material.color.set(0x3a3424); } if (opts.helmetColor) { sh.material = sh.material.clone(); sh.material.color.set(opts.helmetColor); }
    const w = new THREE.Group(); w.add(sh); sh.scale.set(s.x * 0.47, s.y * 0.62, s.z * 0.44); sh.position.y = s.y * 0.10;
    if (opts.strap) {   // chin strap: two webbing strips from the rim, hanging open or shut under the chin
      const web = new THREE.MeshStandardMaterial({ color: opts.strapColor ?? 0xb09a60, roughness: 0.95, emissive: opts.strapColor ?? 0xb09a60, emissiveIntensity: 0.12 }), met = new THREE.MeshStandardMaterial({ color: 0xc9a24a, roughness: 0.35, metalness: 0.7 }), box = (a, m, par, x, y, z) => { const q = new THREE.Mesh(new THREE.BoxGeometry(...a), m); q.position.set(x, y, z); q.castShadow = true; q.userData.noClip = true; par.add(q); return q; };
      straps = [-1, 1].map(k => { const g = new THREE.Group(); g.position.set(k * s.x * 0.40, -s.y * 0.16, s.z * 0.02); const len = opts.strap === 'open' ? (k < 0 ? 0.15 : 0.12) : 0.14; box([0.007, len, 0.026], web, g, 0, -len / 2, 0); if (opts.strap === 'open') box(k < 0 ? [0.012, 0.030, 0.036] : [0.012, 0.018, 0.034], met, g, 0, -len, 0); w.add(g); return { g, k }; });
      if (opts.strap === 'shut') { straps.forEach(({ g, k }) => { g.rotation.z = -k * 0.30; g.rotation.x = -0.42; }); const u = box([s.x * 0.44, 0.007, 0.026], web, w, 0, -s.y * 0.16 - 0.128, s.z * 0.02 + 0.058); box([0.036, 0.014, 0.034], met, w, s.x * 0.12, -s.y * 0.16 - 0.128, s.z * 0.02 + 0.058); } }
    hat = w; w.position.copy(c); H.updateMatrixWorld(true); H.attach(w); } }
  const FING = { L: [], R: [] }; m.traverse(o => { const f = o.isBone && o.name.match(/mixamorig:?(Left|Right)Hand(Index|Middle|Ring|Pinky)[123]/); if (f) FING[f[1][0]].push(o); });
  const curl = (amt, side = 'LR') => { for (const k of side) for (const b of FING[k]) { b.userData.q0 = b.userData.q0 || b.quaternion.clone(); b.quaternion.copy(b.userData.q0).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), (k === 'L' ? 1 : -1) * amt * (opts.curlSign ?? 1))); } };
  curl(opts.grip ?? 0.35);
  for (const n in B) B[n].name = n;
  const rig = makeRig(g, B); scene.add(g);
  return { root: g, B, rig, curl, get hat() { return hat; }, straps,
    pose(clip, t, o = {}) { rig.pose(CL[clip], t, o); g.updateMatrixWorld(true); },
    headPos() { return B.Head.getWorldPosition(new THREE.Vector3()); },
    hand(s = 'r') { return (s === 'l' ? B.LeftHand : B.RightHand).getWorldPosition(new THREE.Vector3()); } };
}
export const OD = [104, 100, 64], OD_DARK = [86, 82, 54];
