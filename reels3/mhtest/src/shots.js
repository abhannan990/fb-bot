// MakeHuman body test: (0) MakeHuman as exported, (1) MakeHuman body + our cartoon head, (2) our current code character
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { makePerson, RELAX, SKIN } from './person.js';
import { lerp, easeInOut, range, V, cam, place } from './anim.js';
import { BEATS, CAPS } from './timing.js';

export const DURATION = BEATS[BEATS.length - 1][1];
export const CAPTIONS = CAPS;
export const FADES = [];
export const LABELS = [
  [0.2, 3.9, 'MAKEHUMAN', 70], [4.2, 7.9, 'MAKEHUMAN + OUR HEAD', 52], [8.2, 11.9, 'CURRENT', 70],
];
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
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; if (o.material) { o.material.side = THREE.FrontSide; if (o.material.transparent) { o.material.transparent = false; o.material.alphaTest = 0.5; o.material.depthWrite = true; } } if (/^Curves/.test(o.name)) o.visible = false; } });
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
      const iris = new THREE.Mesh(new THREE.SphereGeometry(r * 0.91, 32, 24, 0, Math.PI * 2, 0, 0.6), new THREE.MeshPhysicalMaterial({ color: 0x4a6f3a, roughness: 0.2, clearcoat: 1 }));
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
  return { g, mixer, head, B };
}
// root motion: keep the walker in place (cancel the hips' forward travel)
function inPlace(P) { let hips = null; P.g.traverse(o => { if (o.isBone && /hips/i.test(o.name)) hips = hips || o; }); return () => { if (hips) { hips.position.x = 0; hips.position.z = 0; } }; }

function s_mh({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); studio(scene);
  const P = mhPerson(scene); const fix = inPlace(P);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    P.mixer.setTime(t); fix(); P.g.updateMatrixWorld(true);
    const hp = P.head ? P.head.getWorldPosition(V()) : V(0, 1.6, 0);
    const u = easeInOut(t / D(0));
    if (t < 2) place(c, [lerp(1.2, 0.9, u), 1.1, lerp(3.4, 3.0, u)], [0, 0.95, 0]);
    else place(c, [0.35, hp.y + 0.02, hp.z + 0.75], [hp.x, hp.y + 0.02, hp.z]);
    return {};
  } };
}
function s_mix({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); studio(scene);
  const P = mhPerson(scene); const fix = inPlace(P);
  const toon = makePerson(WHO.startsWith('kid')?BOY:WOMAN); const H = toon.j.head;
  // hide the MakeHuman head (shrink the head bone), mount our cartoon head on it
  P.head.add(H); H.position.set(0, 0.0, 0.01); H.rotation.set(0, 0, 0);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    P.mixer.setTime(t); fix();
    P.head.scale.setScalar(0.0001); H.scale.setScalar(1.15 / 0.0001);
    toon.setFace({ smile: 0.4 + 0.2 * Math.sin(t * 1.3), blink: Math.max(0, 1 - Math.abs(((t * 0.37) % 1) - 0.5) * 14), look: [0.3 * Math.sin(t), 0] });
    P.g.updateMatrixWorld(true);
    const hp = H.getWorldPosition(V()).add(V(0, 0.08, 0));
    const u = easeInOut(t / D(1));
    if (t < 2) place(c, [lerp(1.2, 0.9, u), 1.1, lerp(3.4, 3.0, u)], [0, 0.95, 0]);
    else place(c, [0.35, hp.y + 0.02, hp.z + 0.75], [hp.x, hp.y, hp.z]);
    return {};
  } };
}
function s_toon({ makeStage }) {
  const scene = makeStage({ shadowSize: 2 }); studio(scene);
  const p = makePerson(WHO.startsWith('kid')?BOY:WOMAN); scene.add(p.root);
  const c = cam(30);
  return { scene, camera: c, update(t) {
    const ph = t * 6.2, sw = Math.sin(ph);
    p.setPose({ ...RELAX, lHip: [0.45 * sw, 0, 0.04], rHip: [-0.45 * sw, 0, -0.04], lKn: [Math.max(0, -sw) * 0.7, 0, 0], rKn: [Math.max(0, sw) * 0.7, 0, 0],
      lSh: [-0.35 * sw, 0, 0.12], rSh: [0.35 * sw, 0, -0.12], lEl: [-0.3, 0, 0], rEl: [-0.3, 0, 0], drop: -Math.abs(Math.cos(ph)) * 0.02 });
    p.setFace({ smile: 0.4 + 0.2 * Math.sin(t * 1.3), look: [0.3 * Math.sin(t), 0] });
    const hp = p.headPos(); const u = easeInOut(t / D(2));
    if (t < 2) place(c, [lerp(1.2, 0.9, u), 1.1, lerp(3.4, 3.0, u)], [0, 0.95, 0]);
    else place(c, [0.35, hp.y + 0.02, hp.z + 0.75], [hp.x, hp.y, hp.z]);
    return {};
  } };
}
const FN = [s_mh, s_mix, s_toon];
export const INCUTS = { 0: [2], 1: [2], 2: [2] };
export const SHOTS = BEATS.map(([a, b], i) => ({ start: a, end: b, build: FN[i], cuts: INCUTS[i] || [] }));
