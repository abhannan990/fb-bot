// CMU BVH mocap -> MakeHuman (MPFB CMU-named rig) retarget, done live in three.js.
// Method: pose the target into the source's rest (T-pose) by aligning bone directions, then
// tgtWorld(t) = srcWorld(t) * tgtAlignedRestWorld (BVH rest rotations are identity). Feet are grounded per frame.
import * as THREE from 'three';
import { BVHLoader } from 'three/addons/loaders/BVHLoader.js';

const KIDS = { LowerBack: 'Spine', Spine: 'Spine1', Spine1: 'Neck', Neck: 'Neck1', Neck1: 'Head',
  LHipJoint: 'LeftUpLeg', LeftUpLeg: 'LeftLeg', LeftLeg: 'LeftFoot', LeftFoot: 'LeftToeBase',
  RHipJoint: 'RightUpLeg', RightUpLeg: 'RightLeg', RightLeg: 'RightFoot', RightFoot: 'RightToeBase',
  LeftShoulder: 'LeftArm', LeftArm: 'LeftForeArm', LeftForeArm: 'LeftHand',
  RightShoulder: 'RightArm', RightArm: 'RightForeArm', RightForeArm: 'RightHand' };
const NOALIGN = /^(LowerBack|Spine|Spine1|Neck|Neck1|LeftShoulder|RightShoulder|LHipJoint|RHipJoint)$/;   // trunk keeps its bind pose as rest (aligning it bunched the shirt)
const cache = {};
export async function loadBVH(url) {
  if (!cache[url]) cache[url] = new BVHLoader().parse(await (await fetch(url)).text());
  return cache[url];
}
const wq = o => o.getWorldQuaternion(new THREE.Quaternion());
const wp = o => o.getWorldPosition(new THREE.Vector3());

// B: target bones by name (inside group g, g must be at identity when called). Returns rig with pose(bvh, t, opt).
export function makeRig(g, B) {
  g.updateMatrixWorld(true);
  const order = []; B.Hips.traverse(o => { if (o.isBone && B[o.name] === o) order.push(o.name); });
  const bind = {}; for (const n of order) bind[n] = B[n].quaternion.clone();
  const hipsBindPos = B.Hips.position.clone();
  const PwInv = wq(B.Hips.parent).invert();  // g at identity here = model space
  const parentScale = B.Hips.parent.getWorldScale(new THREE.Vector3()).y;
  const legLen = ['LeftUpLeg', 'LeftLeg', 'LeftFoot'].reduce((s, n) => s + wp(B[n]).distanceTo(wp(B[KIDS[n]])), 0);
  const toeRest = Math.min(wp(B.LeftToeBase).y, wp(B.LeftFoot).y);
  const aligned = {};   // per source rest skeleton (cached by bvh object)
  function align(src) {
    const S = {}; src.skeleton.bones.forEach(b => S[b.name] = b);
    const qs = src.skeleton.bones.map(b => b.quaternion.clone()), ps = src.skeleton.bones.map(b => b.position.clone());
    src.skeleton.bones.forEach(b => b.quaternion.identity()); S.Hips.position.set(0, 0, 0); S.Hips.updateMatrixWorld(true);
    const srcLeg = ['LeftUpLeg', 'LeftLeg', 'LeftFoot'].reduce((s, n) => s + wp(S[n]).distanceTo(wp(S[KIDS[n]])), 0);
    for (const n of order) B[n].quaternion.copy(bind[n]);
    B.Hips.position.copy(hipsBindPos); g.updateMatrixWorld(true);
    for (const n of order) {
      const k = KIDS[n]; if (NOALIGN.test(n)) continue; if (!k || !S[n] || !S[k] || !B[k]) continue;
      const sd = wp(S[k]).sub(wp(S[n])).normalize(), td = wp(B[k]).sub(wp(B[n])).normalize();
      const q = new THREE.Quaternion().setFromUnitVectors(td, sd);
      const w = q.multiply(wq(B[n])); const pinv = wq(B[n].parent).invert();
      B[n].quaternion.copy(pinv.multiply(w)); B[n].updateMatrixWorld(true);
    }
    const rest = {}; for (const n of order) rest[n] = wq(B[n]);
    src.skeleton.bones.forEach((b, i) => { b.quaternion.copy(qs[i]); b.position.copy(ps[i]); });
    const root = new THREE.Group(); root.add(S.Hips); const mixer = new THREE.AnimationMixer(root); mixer.clipAction(src.clip).play();
    return { S, rest, scale: legLen / srcLeg, root, mixer, dur: src.clip.duration };
  }
  // opt: {yaw|face, from (s into clip), speed, loop, inPlace, travel, smooth (s, averages the mocap over +-smooth to remove tremor),
  //       ground (default true: feet on the floor), seat: {ref (clip time), y (world hips height at ref)} -> hips height follows the clip relative to ref}
  const qAvg = qs => { const r = new THREE.Quaternion(0, 0, 0, 0), q0 = qs[0];
    for (const q of qs) { const s = q.dot(q0) < 0 ? -1 : 1; r.x += q.x * s; r.y += q.y * s; r.z += q.z * s; r.w += q.w * s; } return r.normalize(); };
  function pose(src, t, opt = {}) {
    const A = aligned[src.clip.uuid] || (aligned[src.clip.uuid] = align(src));
    const clampT = x => opt.loop ? ((x % A.dur) + A.dur) % A.dur : Math.min(Math.max(x, 0), A.dur - 1e-3);
    const ct = clampT((opt.from || 0) + t * (opt.speed || 1));
    let yaw = opt.yaw || 0;
    if (opt.face !== undefined) {   // turn the clip so the body faces world angle opt.face (0 = +z, toward a camera on +z) at its start
      if (A.f0 === undefined || A.f0k !== opt.from) { A.mixer.setTime(opt.from || 0); A.root.updateMatrixWorld(true);
        const sd = wp(A.S.LeftUpLeg).sub(wp(A.S.RightUpLeg)); sd.y = 0; const f = sd.cross(new THREE.Vector3(0, 1, 0));
        A.f0 = Math.atan2(f.x, f.z); A.f0k = opt.from; }
      yaw = opt.face - A.f0;
    }
    const Y = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
    const sm = opt.smooth ?? 0.06, K = sm > 0 ? 7 : 1;
    const acc = {}, hp = [];
    for (let k = 0; k < K; k++) {
      const tt = clampT(ct + (K > 1 ? (k / (K - 1) - 0.5) * 2 * sm : 0));
      A.mixer.setTime(tt); A.root.updateMatrixWorld(true);
      for (const n of order) if (A.S[n]) (acc[n] = acc[n] || []).push(wq(A.S[n]));
      hp.push(A.S.Hips.position.clone());
    }
    const W = {};
    for (const n of order) if (acc[n]) W[n] = Y.clone().multiply(qAvg(acc[n])).multiply(A.rest[n]);
    const gInv = wq(g).invert();
    for (const n of order) {
      const b = B[n]; if (!W[n]) { b.quaternion.copy(bind[n]); continue; }
      const pm = gInv.clone().multiply(wq(b.parent));   // parent rotation in model space
      b.quaternion.copy(pm.invert().multiply(W[n])); b.updateMatrixWorld(true);
    }
    // hips travel (model space) -> parent space
    const sp = hp.reduce((a, v) => a.add(v), new THREE.Vector3()).divideScalar(hp.length);
    A.mixer.setTime(opt.from || 0); const s0 = A.S.Hips.position.clone();
    let yRef = null; if (opt.seat) { A.mixer.setTime(opt.seat.ref); yRef = A.S.Hips.position.y; }
    const d = sp.clone().sub(s0).multiplyScalar(A.scale * (opt.travel ?? 1)); d.y = 0; d.applyQuaternion(Y);
    if (opt.inPlace) d.set(0, 0, 0);
    const local = d.clone().applyQuaternion(PwInv).divideScalar(parentScale);
    B.Hips.position.copy(hipsBindPos).add(local); g.updateMatrixWorld(true);
    const gy = g.getWorldPosition(new THREE.Vector3()).y;
    let lift;
    if (opt.seat) {      // seated: hips height from the chair, plus the clip's own small up/down moves (no feet correction = no jitter)
      const want = opt.seat.y + (sp.y - yRef) * A.scale, now = wp(B.Hips).y;
      lift = new THREE.Vector3(0, want - now, 0);
    } else if (opt.ground !== false) {
      const low = Math.min(...['LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot'].map(n => wp(B[n]).y)) - gy;
      lift = new THREE.Vector3(0, toeRest - low, 0);
    } else lift = new THREE.Vector3();
    B.Hips.position.add(lift.applyQuaternion(PwInv).divideScalar(parentScale)); g.updateMatrixWorld(true);
    return d;
  }
  // two-bone CCD nudge: move the end bone's joint (e.g. RightHand) to a world target using the two parent bones
  function reach(endName, target, iters = 6) {
    const end = B[endName], mid = end.parent, root = mid.parent;
    for (let i = 0; i < iters; i++) for (const b of [mid, root]) {
      const bp = wp(b), e = wp(end).sub(bp).normalize(), tv = target.clone().sub(bp).normalize();
      const q = new THREE.Quaternion().setFromUnitVectors(e, tv);
      const w = q.multiply(wq(b)); b.quaternion.copy(wq(b.parent).invert().multiply(w)); b.updateMatrixWorld(true);
    }
  }
  // collision guard: hands may touch the face/neck but never sink in. Capsule neck (Neck1, r0) -> head centre (r1);
  // any hand point inside is pushed straight out (continuous, so no pops), then the arm is re-solved with reach().
  function guardHands(opt = {}) {
    const r0 = opt.neck ?? 0.06, r1 = opt.head ?? 0.105, up = new THREE.Vector3(0, 1, 0);
    const n = wp(B.Neck1), hq = wq(B.Head), hc = wp(B.Head).add(up.clone().applyQuaternion(hq).multiplyScalar(opt.lift ?? 0.08));
    const seg = hc.clone().sub(n), L2 = seg.lengthSq();
    for (const side of ['Left', 'Right']) {
      const hand = B[side + 'Hand'], tips = [hand, B[side + 'FingerBase'], B[side + 'HandFinger1']].filter(Boolean);
      let push = null;
      for (const b of tips) {
        const p = wp(b), u = Math.min(1, Math.max(0, p.clone().sub(n).dot(seg) / L2)), c = n.clone().addScaledVector(seg, u);
        const r = r0 + (r1 - r0) * u, d = p.distanceTo(c);
        if (d < r + 0.012) { const dir = d > 1e-4 ? p.clone().sub(c).normalize() : new THREE.Vector3(0, 0, 1); const v = dir.multiplyScalar(r + 0.012 - d); if (!push || v.length() > push.length()) push = v; }
      }
      if (push) reach(side + 'Hand', wp(hand).add(push));
    }
  }
  return { pose, bind, order, reach, guardHands };
}
