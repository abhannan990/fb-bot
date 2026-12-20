// Motion lab: test new free mocap banks on our real MakeHuman cast (before = old CMU-only library, after = new clips).
// Each segment = one person + one clip in a grey studio. ?only=3 renders one segment; ?seg=4.5 sets the length.
import * as THREE from 'three';
import { loadCast, makeReal } from './realperson.js';

const QS = new URLSearchParams(location.search);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const SEG = +(QS.get('seg') || 4.5);
// [who, clip, label, opts]  opts: from, speed, loop, face, walk (m/s along +x), stool, cam ('full'|'mid'|'side')
const Q = 'quaternius/q_';
const PROGRAM = [
  ['real_teen', '56_07', 'BEFORE: OLD LIBRARY', { from: 0.3, speed: 0.35, sub: 'CMU idle (what every reel used)' }],
  ['real_teen', Q + 'Walk_Loop', 'NEW: WALK', { loop: 1, face: Math.PI / 2, walk: 1.25, cam: 'side', sub: 'Quaternius UAL (CC0)' }],
  ['real_dad', Q + 'Jog_Fwd_Loop', 'NEW: JOG', { loop: 1, face: Math.PI / 2, walk: 2.6, cam: 'side', sub: 'Quaternius UAL (CC0)' }],
  ['real_mom', Q + 'Idle_Talking_Loop', 'NEW: TALKING', { loop: 1, face: 0.35, cam: 'mid', sub: 'Quaternius UAL (CC0)' }],
  ['real_girl', Q + 'Sitting_Talking_Loop', 'NEW: SIT + TALK', { loop: 1, face: 0.5, stool: 1, sub: 'Quaternius UAL (CC0)' }],
  ['real_grandpa', Q + 'PickUp_Table', 'NEW: PICK UP', { face: 0.6, sub: 'Quaternius UAL (CC0)' }],
  ['real_teen', Q + 'Hit_Chest', 'NEW: GET HIT', { face: 0.3, speed: 0.8, sub: 'Quaternius UAL (CC0)' }],
  ['real_dad', Q + 'Fixing_Kneeling', 'NEW: KNEEL + FIX', { loop: 1, face: 0.9, sub: 'Quaternius UAL (CC0)' }],
  ['real_grandma', Q + 'Walk_Formal_Loop', 'NEW: CALM WALK', { loop: 1, face: Math.PI / 2, walk: 1.0, cam: 'side', sub: 'Quaternius UAL (CC0)' }],
  ['real_teen', Q + 'Dance_Loop', 'NEW: DANCE', { loop: 1, face: 0.2, sub: 'Quaternius UAL (CC0)' }],
];
const only = QS.get('only'); const LIST = only != null ? only.split(',').map(i => PROGRAM[+i]) : PROGRAM;
const KIM = [
  ['real_teen', 'kimodo/yawn_00', 'AI MOTION: YAWN', { face: 0.3, sub: 'typed: yawns, rubs eyes' }],
  ['real_teen', 'kimodo/scared', 'AI MOTION: SCARED', { face: 0.4, sub: 'typed: looks at phone, gets scared, steps back' }],
  ['real_dad', 'kimodo/sneak', 'AI MOTION: SNEAK', { face: 0.9, inPlace: 1, sub: 'typed: tiptoes, looks around nervously' }],
  ['real_mom', 'kimodo/explain', 'AI MOTION: EXPLAIN', { face: 0.3, cam: 'mid', sub: 'typed: talks excitedly, points forward' }],
];
if (QS.get('kimodo')) { LIST.length = 0; LIST.push(...KIM); }
if (QS.get('clips')) {   // ?clips=a,b&who=real_teen -> quick audition of any clips
  LIST.length = 0; for (const c of QS.get('clips').split(',')) LIST.push([QS.get('who') || 'real_teen', c, c.replace(/^.*\//, '').replace(/^q_/, ''), { loop: 1, face: 0.4 }]);
}
await loadCast([...new Set(LIST.map(p => p[0]))], [...new Set(LIST.map(p => p[1]))]);
const { loadBVH } = await import('./mocap.js');
const CL = {}; for (const p of LIST) CL[p[1]] = await loadBVH(`./assets/bvh/${p[1]}.bvh`);

export const DURATION = LIST.length * SEG;
export const CAPTIONS = LIST.map((p, i) => [i * SEG + 0.2, p[3].sub || '', (i + 1) * SEG - 0.1]);
export const FADES = [];
export const LABELS = LIST.map((p, i) => [i * SEG + 0.15, i * SEG + 2.4, p[2], 54]);

function studio(makeStage) {
  const s = makeStage({ shadowSize: 6, sunDir: [-3, 6, 5], sun: 2.2 });
  const u = s.userData.sky.material.uniforms; u.top.value.set(0x2a2d33); u.mid.value.set(0x3d4149); u.horizon.value.set(0x5a5f68); u.floorC.value.set(0x6a6e75);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: 0x8a8d92, roughness: 0.85 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.001; floor.receiveShadow = true; s.add(floor);
  // floor grid so travel reads (feet sliding shows up too)
  const grid = new THREE.GridHelper(80, 80, 0x6f7277, 0x777a80); grid.position.y = 0.001; s.add(grid);
  return s;
}
const people = {};
function person(who, scene) { const k = who; if (!people[k]) { people[k] = makeReal({ who }); } scene.add(people[k].root); return people[k]; }

export const SHOTS = LIST.map(([who, clip, , o], i) => ({ start: i * SEG, end: (i + 1) * SEG, cuts: [], build: ({ makeStage }) => {
  const scene = studio(makeStage), P = person(who, scene);
  const cam = new THREE.PerspectiveCamera(30, 720 / 1280, 0.05, 200);
  const stool = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.22, 1, 32), new THREE.MeshStandardMaterial({ color: 0x5a4030, roughness: 0.6 }));
  stool.castShadow = stool.receiveShadow = true; stool.visible = !!o.stool; scene.add(stool);
  return { scene, camera: cam, update(lt) {
    scene.add(P.root);   // same person object may be shared by segments
    const R = P.root; R.position.set(0, 0, 0); R.quaternion.identity(); R.updateMatrixWorld(true);
    P.rig.pose(CL[clip], lt, { from: o.from || 0, speed: o.speed || 1, loop: !!o.loop, face: o.face ?? 0, inPlace: true });
    const x = (o.walk || 0) * (lt - SEG / 2); R.position.set(x, 0, 0); R.updateMatrixWorld(true);
    P.rig.guardHands(); P.rig.guardHands();
    P.setFace({ blink: (lt % 3.1) < 0.12 ? 1 : 0, smile: /Talk|Dance/.test(clip) ? 0.3 : 0, jaw: /Talk/.test(clip) ? 0.15 + 0.15 * Math.sin(lt * 11) * Math.sin(lt * 3.7) : 0 });
    const hips = P.B.Hips.getWorldPosition(V());
    if (o.stool) { const top = hips.y - 0.07; stool.scale.y = top; stool.position.set(hips.x, top / 2, hips.z - 0.04); }
    const head = P.B.Head.getWorldPosition(V());
    const tgt = V(hips.x, (o.cam === 'mid' ? head.y - 0.25 : 0.85), hips.z);
    const orbit = 0.35 + lt * 0.05, dist = o.cam === 'mid' ? 2.6 : 4.6;
    const pos = o.cam === 'side' ? V(hips.x + 0.6, 1.2, dist) : V(Math.sin(orbit) * dist, o.cam === 'mid' ? 1.45 : 1.1, Math.cos(orbit) * dist);
    cam.position.copy(pos); cam.lookAt(tgt);
    return { exposure: 1.05, bloom: 0.2 };
  } };
} }));
