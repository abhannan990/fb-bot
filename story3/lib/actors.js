// Real rigged characters (CC0 VRM avatars in story3/assets/avatars/) with the same pose controls as kit.character():
// arm(side, raise, fwd, bend), walk(t), talk(t), say(open, smile), blink(t), look(x, y), brows(up, tilt), breathe(t), feel(name, k).
// Poses are set on VRM "normalized" humanoid bones, so every avatar moves the same way. No spring physics: frames stay
// identical whichever machine renders them.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { VRMLoaderPlugin, VRMUtils } from '@pixiv/three-vrm';

const cache = {};
async function loadVRM(name) {
  if (!cache[name]) {
    const loader = new GLTFLoader(); loader.register(p => new VRMLoaderPlugin(p));
    cache[name] = loader.loadAsync(`/story3/assets/avatars/${name}.vrm`);
  }
  const gltf = await cache[name];
  return gltf;
}

export async function actor(name, { height = 1.75 } = {}) {
  const loader = new GLTFLoader(); loader.register(p => new VRMLoaderPlugin(p));
  const gltf = await loader.loadAsync(`/story3/assets/avatars/${name}.vrm`);
  const vrm = gltf.userData.vrm;
  VRMUtils.removeUnnecessaryVertices(gltf.scene);
  VRMUtils.rotateVRM0(vrm);                       // VRM0 avatars face -Z; make every avatar face +Z
  vrm.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
  const root = new THREE.Group(); root.add(vrm.scene);
  // normalise height
  const box = new THREE.Box3().setFromObject(vrm.scene), h = box.max.y - box.min.y;
  const s = height / Math.max(0.1, h); vrm.scene.scale.setScalar(s); vrm.scene.position.y = -box.min.y * s;
  const B = n => vrm.humanoid.getNormalizedBoneNode(n);
  const bones = ['hips', 'spine', 'chest', 'upperChest', 'neck', 'head', 'leftUpperArm', 'leftLowerArm', 'leftHand',
    'rightUpperArm', 'rightLowerArm', 'rightHand', 'leftUpperLeg', 'leftLowerLeg', 'leftFoot', 'rightUpperLeg', 'rightLowerLeg', 'rightFoot']
    .reduce((o, n) => (o[n] = B(n), o), {});
  const hips0 = bones.hips ? bones.hips.position.y : 0;
  // axis signs differ between VRM 0.x (faces -Z in its own frame) and VRM 1.0 (faces +Z)
  const f = vrm.meta && vrm.meta.metaVersion === '0' ? -1 : 1;                       // local forward = f * Z
  const dirOf = b => (bones[b] && bones[b].children[0] ? Math.sign(bones[b].children[0].position.x) || 1 : 1);
  const E = vrm.expressionManager, has = n => !!(E && E.getExpression(n));
  const ex = (n, v) => { if (has(n)) E.setValue(n, Math.max(0, Math.min(1, v))); };
  const rot = (b, x = 0, y = 0, z = 0) => { if (bones[b]) bones[b].rotation.set(x, y, z); };

  const a = { root, vrm, bones };
  a.rest = () => {
    for (const k in bones) if (bones[k]) bones[k].rotation.set(0, 0, 0);
    if (bones.hips) bones.hips.position.y = hips0;
    a.arm(0, 0.12, 0.05, 0.2); a.arm(1, 0.12, 0.05, 0.2);
    if (E) for (const n of ['aa', 'ih', 'ou', 'ee', 'oh', 'happy', 'surprised', 'angry', 'sad', 'relaxed', 'blink']) ex(n, 0);
  };
  // side 0 = left, 1 = right; raise = away from body (0 = hanging down, PI/2 = T-pose); fwd = swing forward; bend = elbow
  a.arm = (side, raise, fwd = 0, bend = 0.2, twist = 0) => {
    const L = side === 0, up = L ? 'leftUpperArm' : 'rightUpperArm', d = dirOf(up);
    const down = Math.PI / 2 - raise;            // normalized rig is in T-pose: rotate the arm down by (90deg - raise)
    rot(up, -f * fwd, 0, -d * down);
    rot(L ? 'leftLowerArm' : 'rightLowerArm', 0, -f * d * bend, 0);
    rot(L ? 'leftHand' : 'rightHand', 0, 0, -d * twist);
  };
  a.walk = (t, speed = 1, amp = 1) => {
    const p = t * 7 * speed;
    for (const [i, L] of [[0, 'left'], [1, 'right']]) {
      const ph = p + i * Math.PI;
      rot(`${L}UpperLeg`, -f * Math.sin(ph) * 0.5 * amp, 0, 0);
      rot(`${L}LowerLeg`, f * Math.max(0, -Math.sin(ph + 0.9)) * 0.9 * amp, 0, 0);
      rot(`${L}Foot`, -f * 0.1 * amp, 0, 0);
      a.arm(i, 0.1, Math.sin(ph + Math.PI) * 0.45 * amp, 0.35);
    }
    if (bones.hips) bones.hips.position.y = hips0 + Math.abs(Math.cos(p)) * 0.02 * amp;
    rot('spine', f * 0.05, Math.sin(p) * 0.08 * amp, 0);
  };
  a.breathe = (t) => { if (bones.chest) bones.chest.rotation.x = f * 0.02 * Math.sin(t * 2.4); };
  a.lean = (k) => { if (bones.spine) bones.spine.rotation.x += f * k; };   // + = forward
  a.nod = (k) => { if (bones.head) bones.head.rotation.x += f * k; };
  a.head = { get rotation() { return bones.head ? bones.head.rotation : new THREE.Euler(); } };
  a.spine = { get rotation() { return bones.spine ? bones.spine.rotation : new THREE.Euler(); } };
  a.blink = (t, period = 2.9, phase = 0) => ex('blink', ((t + phase) % period) < 0.12 ? 1 : 0);
  a.lids = k => ex('blink', k);
  a.look = (x, y) => { if (bones.head) { bones.head.rotation.y += f * x * 0.25; bones.head.rotation.x += -f * y * 0.15; } };   // x: + = to the character's left
  a.brows = (up = 0, tilt = 0) => { ex('surprised', Math.max(0, up - 0.4) * 1.2); ex('angry', Math.max(0, tilt)); };
  a.feel = (n, k) => ex(n, k);                 // happy, surprised, angry, sad, relaxed
  a.say = (open = 0, smile = 0.5) => { ex('aa', open); ex('happy', Math.max(0, smile) * 0.6 * (1 - open)); };
  a.talk = (t, on = 1, smile = 0.4) => {        // cycles visemes so the mouth shape changes like speech
    const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)) * on, k = Math.floor(t * 9) % 4;
    ex('aa', k === 0 ? v : v * 0.3); ex('oh', k === 1 ? v * 0.8 : 0); ex('ih', k === 2 ? v * 0.7 : 0); ex('ou', k === 3 ? v * 0.6 : 0);
    ex('happy', smile * 0.4);
    if (bones.head) { bones.head.rotation.x += f * 0.04 * Math.sin(t * 5.1) * on; bones.head.rotation.z += 0.03 * Math.sin(t * 3.3) * on; }
  };
  a.update = () => { vrm.humanoid.update(); if (E) E.update(); vrm.scene.updateMatrixWorld(true); };
  a.rest();
  return a;
}
