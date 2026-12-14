// MakeHuman body test: (0) MakeHuman as exported, (1) MakeHuman body + our cartoon head, (2) our current code character
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { makePerson, RELAX, SKIN } from './person.js';
import { lerp, easeInOut, range, V, cam, place } from './anim.js';
import { BEATS, CAPS } from './timing.js';
import { loadBVH, makeRig } from './mocap.js';

export const DURATION = 16;
export const CAPTIONS = CAPS;
export const FADES = [];
const QS = new URLSearchParams(location.search);
export const LABELS = [];

const ARMDOWN = -0.95; // tuned after the first still
const D = i => BEATS[i][1] - BEATS[i][0];
const WHO = new URLSearchParams(location.search).get('who') || 'mom_gum';
const GLB = await new GLTFLoader().loadAsync(`./assets/${WHO}.glb`);
const CLIP = GLB.animations.find(a => /02_01/.test(a.name)) || GLB.animations[0] || null;
const BOY = { kind: 'boy', skin: 0xe8b796, hair: 0x3a2418, hairStyle: 'tousled', shirt: 0x3b6fd1, trim: 0xffffff, pants: 0x2b3e5c, shoes: 0x333333, eyes: 0x4a3520, sleeves: 'short' };
const WOMAN = { kind: 'woman', skin: 0xe0ac8a, hair: 0x5a3420, hairStyle: 'bob', shirt: 0x2f9e8f, trim: 0xffffff, pants: 0x2b3e5c, shoes: 0x333333, eyes: 0x3a6f4a, sleeves: 'short' };
const studio = scene => { const u = scene.userData.sky.material.uniforms; u.top.value.set(0x0b78b4); u.mid.value.set(0x2fb0e6); u.horizon.value.set(0x9fe3f7); u.floorC.value.set(0xb4ecfa); };

function mhPerson(scene) {
  const g = SkeletonUtils.clone(GLB.scene); scene.add(g);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; if (o.material) { o.material.side = THREE.FrontSide; if (o.material.transparent) { o.material.transparent = false; o.material.alphaTest = 0.5; o.material.depthWrite = true; } } if (/^Curves/.test(o.name)) o.visible = false; if (/\.body$/.test(o.material.name)) {   // body skin pokes through the shirt: sink the torso skin a few mm (only where clothes cover it)
        o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, ex = bb.getSize(new THREE.Vector3());
        const up = ex.y >= ex.z ? 'y' : 'z', H = ex[up], lo = bb.min[up] + 0.46 * H, hi = bb.min[up] + 0.80 * H, cx = (bb.min.x + bb.max.x) / 2, wx = 0.11 * H;
        const sh = (+(QS.get('shrink') || 0.006)) * H / 1.4;
        o.material.onBeforeCompile = sd => { sd.vertexShader = sd.vertexShader.replace('#include <skinning_vertex>', `#include <skinning_vertex>
          float hh = position.${up}; float k = smoothstep(${lo.toFixed(4)}, ${(lo + 0.03 * H).toFixed(4)}, hh) * (1.0 - smoothstep(${(hi - 0.03 * H).toFixed(4)}, ${hi.toFixed(4)}, hh)) * (1.0 - smoothstep(${(wx * 0.8).toFixed(4)}, ${wx.toFixed(4)}, abs(position.x - ${cx.toFixed(4)})));
          transformed -= normalize(objectNormal) * ${sh.toFixed(5)} * k;`); };
        o.material.customProgramCacheKey = () => 'shrink' + sh; }
      if (QS.get('nobody') && /\.body$/.test(o.material.name)) o.visible = false; if (QS.get('list')) console.log('MESH', o.name, o.material && o.material.name); if (/casualsuit|short0|shoes|jeans|shirt|pants/i.test(o.name)) { o.material.polygonOffset = true; if (o.material.alphaTest) o.material.alphaTest = +(QS.get('cat') || 0.05); o.material.polygonOffsetFactor = -2; o.material.polygonOffsetUnits = -8; } } });
  const B = {}; g.traverse(o => { if (o.isBone) B[o.name] = o; });
  const R0 = {}; for (const k in B) R0[k] = B[k].quaternion.clone();
  g.updateMatrixWorld(true);
  g.traverse(o => { if (o.isMesh && /high-poly/i.test(o.name)) {
    o.visible = false;
    const pa = o.geometry.attributes.position, sides = { l: [], r: [] };
    for (let i = 0; i < pa.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); (v.x > 0 ? sides.l : sides.r).push(v); }
    const H = B.Head || B.head;
    for (const k of ['l', 'r']) { const L = sides[k]; if (!L.length || !H) continue;
      const bb = new THREE.Box3().setFromPoints(L), c = bb.getCenter(new THREE.Vector3()), r = (bb.max.y - bb.min.y) / 2;
      const eg = new THREE.Group(); H.add(eg); eg.position.copy(H.worldToLocal(c.clone()));
      const wh = new THREE.Mesh(new THREE.SphereGeometry(r * 0.9, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xf4f1ee, roughness: 0.15, clearcoat: 1 }));
      const iris = new THREE.Mesh(new THREE.SphereGeometry(r * 0.91, 32, 24, 0, Math.PI * 2, 0, 0.6), new THREE.MeshPhysicalMaterial({ color: 0x5a3a22, roughness: 0.2, clearcoat: 1 }));
      const pup = new THREE.Mesh(new THREE.SphereGeometry(r * 0.92, 32, 24, 0, Math.PI * 2, 0, 0.28), new THREE.MeshStandardMaterial({ color: 0x060606, roughness: 0.2 }));
      // face forward (+z world at rest) in head-bone space
      const fwd = H.worldToLocal(c.clone().add(new THREE.Vector3(0, 0, 1))).sub(eg.position).normalize();
      for (const m of [iris, pup]) m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), fwd);
      eg.add(wh, iris, pup);
    } } });
  const head = B.Head || B.head || Object.values(B).find(b => /head/i.test(b.name));
  // procedural walk on the CMU-named rig (no mocap clip): legs, knees, arm swing, hip bob
  const rot = (n, x, y, z) => { const b = B[n]; if (!b) return; b.quaternion.copy(R0[n]).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z))); };
  const mixer = { setTime(t) {
    const ph = t * 6.0, sw = Math.sin(ph);
    rot('LeftUpLeg', -0.42 * sw, 0, 0); rot('RightUpLeg', 0.42 * sw, 0, 0);
    rot('LeftLeg', 0.75 * Math.max(0, sw), 0, 0); rot('RightLeg', 0.75 * Math.max(0, -sw), 0, 0);
    rot('LeftArm', 0, 0, ARMDOWN); rot('RightArm', 0, 0, -ARMDOWN);
    rot('LeftShoulder', 0, 0, 0); 
    if (B.LeftArm) B.LeftArm.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.35 * sw, 0, 0)));
    if (B.RightArm) B.RightArm.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.35 * sw, 0, 0)));
    rot('LeftForeArm', 0, 0, 0.25); rot('RightForeArm', 0, 0, -0.25);
    rot('Spine1', 0, 0.06 * sw, 0); rot('Head', 0, -0.05 * sw, 0);
  } };
  const rig = makeRig(g, B);
  return { g, mixer, head, B, rig };
}
// root motion: keep the walker in place (cancel the hips' forward travel)
function inPlace(P) { let hips = null; P.g.traverse(o => { if (o.isBone && /hips/i.test(o.name)) hips = hips || o; }); return () => { if (hips) { hips.position.x = 0; hips.position.z = 0; } }; }

// demo: one MakeHuman boy, real mocap in every shot, moving camera
const SPEC = [
  { clip: '02_01', from: 0.2, speed: 0.68, face: 0.35, cam: t => ({ off: [lerp(1.0, 0.6, t / 4), 1.2, 2.4], look: 1.0 }) },      // walks toward us, tracking
  { clip: '56_02', from: 4.6, face: 0.3, cam: t => ({ off: [lerp(0.5, 0.3, t / 4), -0.1, lerp(1.5, 1.2, t / 4)], look: 0, head: 1 }) }, // turns, 'huh?' hand to ear, medium close
  { clip: '56_02', from: 20.5, face: 0.1, cam: t => ({ off: [lerp(-0.9, -0.6, t / 4), 1.0, 3.0], look: 1.05 }) },                 // yawns + big stretch
  { clip: '13_04', from: 15, face: 0.5, stool: 1, cam: t => ({ off: [0.7, -0.05, lerp(1.6, 1.35, t / 4)], look: 0, head: 1 }) },  // sits, chin in hand
];
function makeStool(h) {
  const g = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.6 });
  const seat = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.035, 40), wood); seat.position.y = h; g.add(seat);
  for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + 0.785, l = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.022, h, 12), wood); l.position.set(Math.cos(a) * 0.13, h / 2, Math.sin(a) * 0.13); g.add(l); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
function s_clip(i) { return ({ makeStage }) => {
  const scene = makeStage({ shadowSize: 4 }); studio(scene);
  const P = mhPerson(scene); const S = SPEC[i];
  const c = cam(30); const hips = P.B.Hips; const sm = V(); let stool = null;
  if (S.can) { const can = new THREE.Group(), body = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.115, 32), new THREE.MeshPhysicalMaterial({ color: 0xc8102e, metalness: 0.6, roughness: 0.3, clearcoat: 1 }));
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.027, 0.03, 0.01, 32), new THREE.MeshStandardMaterial({ color: 0xcfd3d6, metalness: 1, roughness: 0.25 })); top.position.y = 0.062; can.add(body, top);
    can.traverse(o => { if (o.isMesh) o.castShadow = true; });
    const hb = P.B.RightHand; hb.add(can); const sc = hb.getWorldScale(V()).x; can.scale.setScalar(1 / sc); can.position.set(0.0, 0.08 / sc, 0.035 / sc); const CR = (QS.get('canr') || '0,-1.5708,1.5708').split(',').map(Number), CP = (QS.get('canp') || '0,0.08,0.035').split(',').map(Number); can.position.set(CP[0] / sc, CP[1] / sc, CP[2] / sc); can.rotation.set(...CR);
    for (const [n, a] of [['RightFingerBase', 0.5], ['RightHandFinger1', 1.1], ['RThumb', 0.6]]) if (P.B[n]) P.B[n].userData.curl = a; }
  if (S.stool) { P.rig.pose(BV[i], 1.5, { from: S.from, face: S.face }); const h = P.B.Hips.getWorldPosition(V()); stool = makeStool(Math.max(0.3, h.y - 0.12)); stool.position.set(h.x, 0, h.z - 0.05); scene.add(stool); }
  return { scene, camera: c, update(t) {
    P.rig.pose(BV[i], t, { from: S.from, face: S.face, speed: S.speed });
    for (const n of ['RightFingerBase', 'RightHandFinger1', 'RThumb']) { const b = P.B[n]; if (b && b.userData.curl) b.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(b.userData.curl, 0, 0))); }
    if (false) { stool = makeStool(Math.max(0.3, P.B.Hips.getWorldPosition(V()).y - 0.12)); const h = P.B.Hips.getWorldPosition(V()); stool.position.set(h.x, 0, h.z - 0.05); scene.add(stool); }
    const hp = hips.getWorldPosition(V()), hd = P.head.getWorldPosition(V());
    sm.copy(hp);
    const k = S.cam(t), tgt = k.head ? hd.clone().add(V(0, -0.05, 0)) : V(sm.x, k.look, sm.z);
    place(c, [sm.x + k.off[0], (k.head ? hd.y : 0) + k.off[1], sm.z + k.off[2]], [tgt.x, tgt.y, tgt.z]);
    return {};
  } };
}; }
if (QS.get('clips')) QS.get('clips').split(',').forEach((c, i) => SPEC[i] = { ...SPEC[i], clip: c, from: +(QS.get('from') || '').split(',')[i] || 0, face: 0, cam: () => ({ off: [1.2, 1.0, 3.4], look: 0.85 }) });
const BV = await Promise.all(SPEC.map(S => loadBVH(`./assets/bvh/${S.clip}.bvh`)));
const FN = SPEC.map((c, i) => s_clip(i));
export const INCUTS = {};
export const SHOTS = FN.map((f, i) => ({ start: i * 4, end: i * 4 + 4, build: f, cuts: [] }));
