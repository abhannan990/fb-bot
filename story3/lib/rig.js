// Generic humanoid controller for downloaded characters (Character Creator "CC_Base_*", Mixamo-style "LeftArm",
// 3ds Max "Bip001_*", Rigify-style "upper_armL"). Poses are set in WORLD space (aim a bone at a direction, turn a
// bone about a world axis), so the same code works whatever the bone axes of each rig are.
// loadPerson(THREE, url, { height, tint }) -> { root, gltf, bones, rest, arm, walk, talk, say, look, nod, wave, update }
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const NAMES = {
  hips: ['cc_base_hip', 'hips', 'bip001_pelvis', 'spine'],
  spine: ['cc_base_spine01', 'spine1', 'bip001_spine', 'spine002'],
  chest: ['cc_base_spine02', 'spine2', 'bip001_spine1', 'spine003'],
  neck: ['cc_base_necktwist01', 'neck', 'bip001_neck', 'spine005'],
  head: ['cc_base_head', 'head', 'bip001_head'],
  jaw: ['cc_base_jawroot', 'jaw', 'chin'],
  eyeL: ['cc_base_l_eye', 'lefteye', 'eyel'], eyeR: ['cc_base_r_eye', 'righteye', 'eyer'],
  upL: ['cc_base_l_upperarm', 'leftarm', 'bip001_l_upperarm', 'upper_arml'], upR: ['cc_base_r_upperarm', 'rightarm', 'bip001_r_upperarm', 'upper_armr'],
  foL: ['cc_base_l_forearm', 'leftforearm', 'bip001_l_forearm', 'forearml'], foR: ['cc_base_r_forearm', 'rightforearm', 'bip001_r_forearm', 'forearmr'],
  haL: ['cc_base_l_hand', 'lefthand', 'bip001_l_hand', 'forearml_end'], haR: ['cc_base_r_hand', 'righthand', 'bip001_r_hand', 'forearmr_end'],
  thL: ['cc_base_l_thigh', 'leftupleg', 'bip001_l_thigh', 'thighl'], thR: ['cc_base_r_thigh', 'rightupleg', 'bip001_r_thigh', 'thighr'],
  caL: ['cc_base_l_calf', 'leftleg', 'bip001_l_calf', 'shinl'], caR: ['cc_base_r_calf', 'rightleg', 'bip001_r_calf', 'shinr'],
  ftL: ['cc_base_l_foot', 'leftfoot', 'bip001_l_foot', 'footl'], ftR: ['cc_base_r_foot', 'rightfoot', 'bip001_r_foot', 'footr'],
};
const norm = (n) => { let s = n.replace(/^GLTF_created_\d+_/, ''); while (/_\d+$/.test(s)) s = s.replace(/_\d+$/, ''); return s.toLowerCase(); };

export async function loadPerson(THREE, url, o = {}) {
  const gltf = await new GLTFLoader().loadAsync(url);
  const texLoader = new THREE.TextureLoader();
  const model = gltf.scene, root = new THREE.Group(); root.add(model);
  // skinned bones first (exporters sometimes add same-named helper nodes)
  const skinned = new Set(); model.traverse(m => { if (m.isSkinnedMesh) m.skeleton.bones.forEach(b => skinned.add(b)); });
  const byName = new Map(); model.traverse(m => { if (m.isBone || m.isObject3D) { const k = norm(m.name); const prev = byName.get(k); if (!prev || (!skinned.has(prev) && skinned.has(m))) byName.set(k, m); } });
  const bones = {};
  for (const [k, list] of Object.entries(NAMES)) for (const n of list) { const b = byName.get(n); if (b && (skinned.has(b) || n.endsWith('_end'))) { bones[k] = b; break; } }
  // scale to height, feet on the floor, centred
  model.updateMatrixWorld(true);
  let box = new THREE.Box3().setFromObject(model); const size = box.getSize(new THREE.Vector3());
  model.scale.multiplyScalar((o.height || 1.75) / size.y); model.updateMatrixWorld(true);
  box = new THREE.Box3().setFromObject(model);
  model.position.x -= (box.min.x + box.max.x) / 2; model.position.y -= box.min.y; model.position.z -= (box.min.z + box.max.z) / 2;
  model.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false;
    [].concat(m.material).forEach(mt => { const t = o.tint && Object.entries(o.tint).find(([re]) => new RegExp(re, 'i').test(mt.name)); if (t) mt.color.multiply(new THREE.Color(t[1]));
      const mp = o.maps && Object.entries(o.maps).find(([re]) => new RegExp(re, 'i').test(mt.name));
      if (mp && mt.map) { const tex = texLoader.load(mp[1]); tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = mt.map.wrapS; tex.wrapT = mt.map.wrapT; tex.channel = mt.map.channel; mt.map = tex; mt.needsUpdate = true; } }); } });
  if (o.quiff) quiff(THREE, model, o.quiff);
  const rest = new Map(); Object.values(bones).forEach(b => rest.set(b, b.quaternion.clone()));
  const restHipY = bones.hips ? bones.hips.position.y : 0;
  const V = THREE.Vector3, Q = THREE.Quaternion, tmp = { a: new V(), b: new V(), q: new Q(), w: new Q(), p: new Q() };
  const rootQ = () => root.getWorldQuaternion(new Q());
  function aim(bone, child, dirLocal) {     // dirLocal: in the character's own frame (+z forward, +x its left)
    if (!bone || !child) return;
    const dir = dirLocal.clone().normalize().applyQuaternion(rootQ());
    const p0 = bone.getWorldPosition(tmp.a), p1 = child.getWorldPosition(tmp.b), cur = p1.sub(p0).normalize();
    const q = new Q().setFromUnitVectors(cur, dir), wq = bone.getWorldQuaternion(new Q()), pq = bone.parent.getWorldQuaternion(new Q());
    bone.quaternion.copy(pq.invert().multiply(q.multiply(wq))); bone.updateMatrixWorld(true);
  }
  function turn(bone, axisLocal, ang) {     // rotate a bone about an axis given in the character's frame
    if (!bone || !ang) return;
    const ax = axisLocal.clone().applyQuaternion(rootQ()), q = new Q().setFromAxisAngle(ax, ang);
    const wq = bone.getWorldQuaternion(new Q()), pq = bone.parent.getWorldQuaternion(new Q());
    bone.quaternion.copy(pq.invert().multiply(q.multiply(wq))); bone.updateMatrixWorld(true);
  }
  const X = new V(1, 0, 0), Y = new V(0, 1, 0), Z = new V(0, 0, 1);
  const c = { root, gltf, bones, model };
  c.rest = () => { rest.forEach((q, b) => b.quaternion.copy(q)); if (bones.hips) bones.hips.position.y = restHipY; root.updateMatrixWorld(true);
    c.arm(0, 0.12, 0.05, 0.15); c.arm(1, 0.12, 0.05, 0.15); };
  // side 0 = character's left. raise: out to the side (rad), fwd: forward (rad), bend: elbow (rad)
  c.arm = (side, raise = 0.1, fwd = 0, bend = 0.2) => {
    const s = side ? -1 : 1, up = side ? bones.upR : bones.upL, fo = side ? bones.foR : bones.foL, ha = side ? bones.haR : bones.haL;
    const d = new V(0, -1, 0).applyAxisAngle(Z, s * raise).applyAxisAngle(X, -fwd);
    aim(up, fo, d);
    const ax = new V().crossVectors(d, Z).normalize(); if (ax.lengthSq() < 0.01) ax.set(-s, 0, 0);
    aim(fo, ha, d.clone().applyAxisAngle(ax, bend));
  };
  c.wave = (t, side = 1) => { const s = side ? -1 : 1, up = side ? bones.upR : bones.upL, fo = side ? bones.foR : bones.foL, ha = side ? bones.haR : bones.haL;
    aim(up, fo, new V(s * 0.9, 0.35, 0.15)); aim(fo, ha, new V(s * (0.25 + 0.35 * Math.sin(t * 9)), 1, 0.1)); };
  c.look = (yaw = 0, pitch = 0) => { turn(bones.head, Y, yaw); turn(bones.head, X, pitch); };
  c.nod = (t, k = 1) => { turn(bones.neck || bones.head, X, 0.05 * k * Math.sin(t * 5.1)); turn(bones.head, Z, 0.035 * k * Math.sin(t * 3.3)); };
  c.say = (open = 0) => turn(bones.jaw, X, 0.42 * Math.max(0, Math.min(1, open)));
  c.talk = (t, on = 1) => { const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)); c.say(on * (0.1 + 0.9 * v)); c.nod(t, on); };
  c.breathe = (t) => turn(bones.chest || bones.spine, X, 0.012 * Math.sin(t * 2.4));
  c.walk = (t, speed = 1, amp = 1) => { const p = t * 7 * speed;
    [[bones.thL, bones.caL, 0], [bones.thR, bones.caR, Math.PI]].forEach(([th, ca, ph]) => { turn(th, X, -Math.sin(p + ph) * 0.45 * amp); turn(ca, X, Math.max(0, -Math.sin(p + ph + 0.9)) * 0.8 * amp); });
    c.arm(0, 0.1, Math.sin(p + Math.PI) * 0.35 * amp, 0.3); c.arm(1, 0.1, Math.sin(p) * 0.35 * amp, 0.3);
    turn(bones.spine, Y, Math.sin(p) * 0.06 * amp); root.position.y = Math.abs(Math.cos(p)) * 0.02 * amp; };
  c.hipsPose = () => { [0, 1].forEach(side => { const s = side ? -1 : 1, up = side ? bones.upR : bones.upL, fo = side ? bones.foR : bones.foL, ha = side ? bones.haR : bones.haL;
    aim(up, fo, new V(s * 0.75, -0.62, -0.2)); aim(fo, ha, new V(-s * 0.55, -0.55, 0.35)); }); };
  c.rest();
  return c;
}

// Swept-up quiff: push the top-front of a hair mesh up and forward (done in world space at bind pose, written back to
// the geometry), so a short taper becomes a tall swept-back style.
function quiff(THREE, model, { match = 'Classic_Taper$', lift = 0.05, fwd = 0.35, back = 0.4 } = {}) {
  model.updateMatrixWorld(true);
  model.traverse(m => {
    if (!m.isMesh || ![].concat(m.material).some(mt => new RegExp(match, 'i').test(mt.name))) return;
    const g = m.geometry, P = g.attributes.position, mw = m.matrixWorld, inv = new THREE.Matrix3().setFromMatrix4(mw).invert();
    const v = new THREE.Vector3(), box = new THREE.Box3();
    for (let i = 0; i < P.count; i++) box.expandByPoint(v.fromBufferAttribute(P, i).applyMatrix4(mw));
    const c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
    const sm = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i); const w = v.clone().applyMatrix4(mw);
      const u = (w.x - c.x) / (sz.x / 2), h = (w.y - box.min.y) / sz.y, f = (w.z - c.z) / (sz.z / 2);
      const k = sm(0.55, 1.0, h) * sm(-0.7, 0.5, f) * (1 - 0.35 * u * u);
      const d = new THREE.Vector3(0, lift * k, lift * k * fwd - lift * back * sm(0.75, 1, h) * sm(0.3, 1, f) * 0.3).applyMatrix3(inv);
      P.setXYZ(i, v.x + d.x, v.y + d.y, v.z + d.z);
    }
    P.needsUpdate = true; g.computeVertexNormals(); g.computeBoundingSphere();
  });
}
