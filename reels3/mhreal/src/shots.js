// Realism test: MakeHuman boy (real mocap) in a Poly Haven room at night, lit by a desk lamp, dust in the air, soft focus.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { GroundedSkybox } from 'three/addons/objects/GroundedSkybox.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { lerp, easeInOut, range, V, cam, place } from './anim.js';
import { loadBVH, makeRig } from './mocap.js';

const QS = new URLSearchParams(location.search);
const WHO = QS.get('who') || 'kid_face';
const ROOM = QS.get('room') || 'fireplace';
export const DURATION = 10;
export const CAPTIONS = [];
export const FADES = [];
export const LABELS = [];
const gl = new GLTFLoader();
const FACEGLB = QS.get('facefrom') || '';
const [GLB, HDR, BV, FG] = await Promise.all([gl.loadAsync(`./assets/${WHO}.glb`), new RGBELoader().loadAsync(`./assets/ph/hdri/${ROOM}_2k.hdr`), loadBVH('./assets/bvh/13_04.bvh'), FACEGLB ? gl.loadAsync(`./assets/${FACEGLB}.glb`) : null]);
// face shapes come from the rebuilt export (same mesh topology); the body itself stays the earlier export (its eyes/lids sit right)
if (FG) { const src = {}; FG.scene.traverse(o => { if (o.isMesh && o.morphTargetDictionary) src[o.material.name + ':' + o.geometry.attributes.position.count] = o; });
  GLB.scene.traverse(o => { if (!o.isMesh || o.morphTargetDictionary) return; const f = src[o.material.name + ':' + o.geometry.attributes.position.count]; if (!f) return;
    o.geometry.morphAttributes.position = f.geometry.morphAttributes.position; o.geometry.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = { ...f.morphTargetDictionary }; o.morphTargetInfluences = new Array(f.morphTargetInfluences.length).fill(0); o.userData.faceFrom = 1; }); }
HDR.mapping = THREE.EquirectangularReflectionMapping;
const PH = {};
for (const n of ['wooden_crate_01', 'WoodenTable_01', 'WoodenChair_01', 'desk_lamp_arm_01', 'wooden_bookshelf_worn', 'binder_notebook', 'ceramic_vase_03', 'mantel_clock_01', 'stationery_supplies']) PH[n] = (await gl.loadAsync(`./assets/ph/model/${n}/${n}.gltf`)).scene;
const prop = (scene, n, pos, ry = 0, s = 1) => { const o = PH[n].clone(true); o.position.set(...pos); o.rotation.y = ry; o.scale.setScalar(s);
  o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); scene.add(o); return o; };
const size = o => new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());

const ES = +(QS.get('es') || 0.9), EBACK = +(QS.get('eback') || 0);
function mhPerson(scene) {
  const g = SkeletonUtils.clone(GLB.scene); scene.add(g);
  // skin: physical material with a soft red sheen at grazing angles (reads like light scattering under real skin)
  g.traverse(o => { if (o.isMesh && o.material && /\.(body|ears|lips)$/.test(o.material.name)) { const m0 = o.material;
    const m = new THREE.MeshPhysicalMaterial({ name: m0.name, map: m0.map, normalMap: m0.normalMap, roughness: 0.52, metalness: 0,
      sheen: +(QS.get('sheen') || 0.7), sheenColor: new THREE.Color(1.0, 0.45, 0.35), sheenRoughness: 0.45, specularIntensity: 0.55, color: m0.color });
    if (m0.normalMap) m.normalScale = new THREE.Vector2(1.2, 1.2); o.material = m; } });
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; if (o.material) { o.material.side = THREE.FrontSide; if (o.material.transparent) { o.material.transparent = false; o.material.alphaTest = 0.5; o.material.depthWrite = true; } } if (/^Curves/.test(o.name)) o.visible = false; if (/\.body$/.test(o.material.name)) {   // body skin pokes through the shirt: sink the torso skin a few mm (only where clothes cover it)
        o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox, ex = bb.getSize(new THREE.Vector3());
        const up = ex.y >= ex.z ? 'y' : 'z', H = ex[up], lo = bb.min[up] + 0.46 * H, hi = bb.min[up] + 0.80 * H, cx = (bb.min.x + bb.max.x) / 2, wx = 0.11 * H;
        const sh = (+(QS.get('shrink') || 0.0000001)) * H / 1.4;   // off: the export now cuts the skin hidden under clothes
        o.material.onBeforeCompile = sd => { sd.vertexShader = sd.vertexShader.replace('#include <skinning_vertex>', `#include <skinning_vertex>
          float hh = position.${up}; float k = smoothstep(${lo.toFixed(4)}, ${(lo + 0.03 * H).toFixed(4)}, hh) * (1.0 - smoothstep(${(hi - 0.03 * H).toFixed(4)}, ${hi.toFixed(4)}, hh)) * (1.0 - smoothstep(${(wx * 0.8).toFixed(4)}, ${wx.toFixed(4)}, abs(position.x - ${cx.toFixed(4)})));
          transformed -= normalize(objectNormal) * ${sh.toFixed(5)} * k;`); };
        o.material.customProgramCacheKey = () => 'shrink' + sh; }
      if (QS.get('nobody') && /\.body$/.test(o.material.name)) o.visible = false; if (QS.get('list')) console.log('MESH', o.name, o.material && o.material.name); if (/casualsuit|short0|shoes|jeans|shirt|pants/i.test(o.name)) { o.material.polygonOffset = true; if (o.material.alphaTest) o.material.alphaTest = +(QS.get('cat') || 0.05); o.material.polygonOffsetFactor = -2; o.material.polygonOffsetUnits = -8; } } });
  const B = {}; g.traverse(o => { if (o.isBone) B[o.name] = o; });
  
  g.updateMatrixWorld(true);
  g.traverse(o => { if (o.isMesh && /high-poly/i.test(o.name)) {
    o.visible = false;
    const pa = o.geometry.attributes.position, sides = { l: [], r: [] };
    for (let i = 0; i < pa.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); (v.x > 0 ? sides.l : sides.r).push(v); }
    const H = B.Head || B.head;
    for (const k of ['l', 'r']) { const L = sides[k]; if (!L.length || !H) continue;
      const bb = new THREE.Box3().setFromPoints(L), c = bb.getCenter(new THREE.Vector3()), r = (bb.max.y - bb.min.y) / 2;
      const eg = new THREE.Group(); H.add(eg); eg.position.copy(H.worldToLocal(c.clone().add(new THREE.Vector3(0, 0, -EBACK))));
      const wh = new THREE.Mesh(new THREE.SphereGeometry(r * ES, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xf4f1ee, roughness: 0.15, clearcoat: 1 }));
      const iris = new THREE.Mesh(new THREE.SphereGeometry(r * (ES + 0.01), 32, 24, 0, Math.PI * 2, 0, 0.6), new THREE.MeshPhysicalMaterial({ color: 0x5a3a22, roughness: 0.2, clearcoat: 1 }));
      const pup = new THREE.Mesh(new THREE.SphereGeometry(r * (ES + 0.02), 32, 24, 0, Math.PI * 2, 0, 0.28), new THREE.MeshStandardMaterial({ color: 0x060606, roughness: 0.2 }));
      // face forward (+z world at rest) in head-bone space
      const fwd = H.worldToLocal(c.clone().add(new THREE.Vector3(0, 0, 1))).sub(eg.position).normalize();
      for (const m of [iris, pup]) m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), fwd);
      eg.add(wh, iris, pup); (H.userData.eyes = H.userData.eyes || []).push(eg);
    } } });
  const head = B.Head || B.head || Object.values(B).find(b => /head/i.test(b.name));
  const mixer = null;
  const rig = makeRig(g, B);
  // eyebrows/eyelashes came without face shapes: copy each body morph onto them from the nearest body vertex
  let body = null; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary && o.material && /\.body$/.test(o.material.name)) body = o; });
  if (body) {
    const bp = body.geometry.attributes.position, bm = body.geometry.morphAttributes.position, keys = Object.keys(body.morphTargetDictionary);
    const cand = []; for (let i = 0; i < bp.count; i++) { let any = false; for (const a of bm) if (Math.abs(a.getX(i)) + Math.abs(a.getY(i)) + Math.abs(a.getZ(i)) > 1e-5) { any = true; break; } if (any) cand.push(i); }
    g.traverse(o => { if (!o.isMesh || o.morphTargetDictionary || !/eyebrow|eyelash/i.test(o.name + (o.material && o.material.name))) return;
      const gp = o.geometry.attributes.position, near = new Int32Array(gp.count);
      for (let v = 0; v < gp.count; v++) { let best = 1e9, bi = -1; const x = gp.getX(v), y = gp.getY(v), z = gp.getZ(v);
        for (const i of cand) { const d = (bp.getX(i) - x) ** 2 + (bp.getY(i) - y) ** 2 + (bp.getZ(i) - z) ** 2; if (d < best) { best = d; bi = i; } } near[v] = best < 0.0004 ? bi : -1; }
      o.geometry.morphAttributes.position = bm.map(a => { const arr = new Float32Array(gp.count * 3); for (let v = 0; v < gp.count; v++) if (near[v] >= 0) { arr[v * 3] = a.getX(near[v]); arr[v * 3 + 1] = a.getY(near[v]); arr[v * 3 + 2] = a.getZ(near[v]); } return new THREE.BufferAttribute(arr, 3); });
      o.geometry.morphTargetsRelative = true; o.updateMorphTargets(); o.morphTargetDictionary = { ...body.morphTargetDictionary }; o.morphTargetInfluences = new Array(keys.length).fill(0);
      o.userData.near = near.filter(x => x >= 0).length; });
  }
  const morphs = []; g.traverse(o => { if (o.isMesh && o.morphTargetDictionary) morphs.push(o); });
  if (QS.get('dbg')) console.error('MORPHS', morphs.map(m => m.name + ':' + Object.keys(m.morphTargetDictionary).length + ':' + (m.userData.near ?? '')).join(' '));
  const setFace = (vals) => { for (const m of morphs) { const d = m.morphTargetDictionary; for (const k in d) m.morphTargetInfluences[d[k]] = 0; for (const k in vals) if (k in d) m.morphTargetInfluences[d[k]] = vals[k]; } };
  const eyes = () => (B.Head || {}).userData?.eyes || [];
  return { g, mixer, head, B, rig, setFace, eyes, morphs };
}

const MOCAP_FROM = 15;
const mt = T => T < 3.5 ? { from: 0.3, t: T } : { from: MOCAP_FROM, t: (T - 3.5) * 0.45 };
// the room: HDRI photo as background (projected onto a ground so the floor has parallax) + real props + lamp light
function room(scene, P) {
  const sky = new GroundedSkybox(HDR, 2.2, 14); sky.position.y = 2.2 - 0.002; sky.rotation.y = +(QS.get('roomr') || 2.6); scene.add(sky);
  scene.environment = HDR; scene.environmentIntensity = 0.22; scene.backgroundIntensity = 0.14; scene.backgroundBlurriness = 0.0;
  scene.userData.sky.visible = false;
  scene.traverse(o => { if (o.isLight) o.intensity *= 0.0; });
  // floor that catches shadows (the photo floor is the background)
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.ShadowMaterial({ color: 0x000000, opacity: 0.55 })); fl.rotation.x = -Math.PI / 2; fl.position.y = 0.001; fl.receiveShadow = true; scene.add(fl);
  // seat the boy: chair under his hips (pose at t=0)
  // segment 1 (sit down, feet grounded) ends seated; the chair is fitted under his hips at that moment;
  // segment 2 (chin in hand) keeps the hips on the seat (no feet correction while seated)
  P.g.position.set(0, 0, 0);
  let M = mt(3.49); P.rig.pose(BV, M.t, { from: M.from, face: 0 }); const hip = P.B.Hips.getWorldPosition(V());
  M = mt(3.5); P.rig.pose(BV, M.t, { from: M.from, face: 0, seat: { ref: MOCAP_FROM, y: hip.y } }); const h2 = P.B.Hips.getWorldPosition(V());
  P.seg2 = V(hip.x - h2.x, 0, hip.z - h2.z); P.seatY = hip.y;
  // low seat (the actor sat on a low step-stool): an old wooden crate, scaled so its lid is right under him
  const ch = prop(scene, 'wooden_crate_01', [0, 0, 0], 0.15); ch.updateMatrixWorld(true);
  const cb = new THREE.Box3().setFromObject(ch), cc = cb.getCenter(V()), seatH = cb.max.y;
  const sc = (hip.y - 0.075) / seatH; ch.scale.set(Math.min(1.1, Math.max(sc, 0.8)), sc, Math.min(1.1, Math.max(sc, 0.8)));
  ch.position.set(hip.x - cc.x * ch.scale.x, 0, hip.z - 0.04 - cc.z * ch.scale.z);
  prop(scene, 'WoodenChair_01', [hip.x - 1.0, 0, hip.z - 0.9], 0.5).scale.setScalar(0.85);
  P.chairInfo = { seatH, sc };
  const tb = prop(scene, 'WoodenTable_01', [hip.x + 0.85, 0, hip.z - 0.05], Math.PI / 2); const ts = size(tb);
  const top = ts.y;
  const lamp = prop(scene, 'desk_lamp_arm_01', [hip.x + 0.75, top, hip.z - 0.25], -2.3);
  prop(scene, 'binder_notebook', [hip.x + 0.95, top, hip.z + 0.15], 0.4);
  prop(scene, 'ceramic_vase_03', [hip.x + 1.05, top, hip.z - 0.3], 0);
  prop(scene, 'wooden_bookshelf_worn', [hip.x - 1.5, 0, hip.z - 1.9], 0.5);
  prop(scene, 'mantel_clock_01', [hip.x + 0.95, top, hip.z - 0.05], -0.6);
  const lb = new THREE.Box3().setFromObject(lamp), head = V(lb.min.x + 0.05, lb.max.y - 0.06, (lb.min.z + lb.max.z) / 2);
  // lamp: warm spot from the lamp head onto the boy, a small bulb glow, a weak cool fill from the 'window' side
  const spot = new THREE.SpotLight(0xffb36b, 0, 6, 0.75, 0.55, 1.6); spot.position.copy(head); spot.target.position.set(hip.x, hip.y + 0.35, hip.z + 0.1);
  spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -0.0005; spot.shadow.radius = 6; scene.add(spot, spot.target);
  const bulb = new THREE.PointLight(0xffa860, 0, 2.5, 2); bulb.position.copy(head); scene.add(bulb);
  const fill = new THREE.DirectionalLight(0x7f9cff, 0.35); fill.position.set(-3, 2.5, 2); scene.add(fill);
  const rimL = new THREE.SpotLight(0xffc890, 3.0, 6, 0.5, 0.8, 1.5); rimL.position.set(hip.x - 1.2, 2.0, hip.z - 1.6); rimL.target.position.set(hip.x, hip.y + 0.4, hip.z); scene.add(rimL, rimL.target);
  // dust motes floating in the air (brighter inside the lamp beam)
  const N = 450, pos = new Float32Array(N * 3), seed = new Float32Array(N);
  for (let i = 0; i < N; i++) { pos[i * 3] = hip.x - 0.6 + Math.random() * 1.8; pos[i * 3 + 1] = 0.4 + Math.random() * 1.4; pos[i * 3 + 2] = hip.z - 0.8 + Math.random() * 1.6; seed[i] = Math.random() * 100; }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); dg.setAttribute('seed', new THREE.BufferAttribute(seed, 1));
  const dm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uT: { value: 0 }, uLamp: { value: head }, uOn: { value: 0 } },
    vertexShader: `attribute float seed; uniform float uT; uniform vec3 uLamp; uniform float uOn; varying float vA;
      void main(){ vec3 p = position + vec3(sin(uT*0.3+seed)*0.05, sin(uT*0.2+seed*1.7)*0.04 - mod(uT*0.01+seed,1.0)*0.02, cos(uT*0.25+seed)*0.05);
        vec4 mv = modelViewMatrix*vec4(p,1.0); gl_Position = projectionMatrix*mv;
        float d = distance(p, uLamp); vA = uOn * (0.04 + 0.96*exp(-d*d*3.0)) * (0.5+0.5*sin(seed*13.0+uT*2.0));
        gl_PointSize = (2.0 + mod(seed,1.0)*2.5) * (300.0 / -mv.z) * 0.022; }`,
    fragmentShader: `varying float vA; void main(){ float r = length(gl_PointCoord-0.5); if(r>0.5) discard; gl_FragColor = vec4(1.0,0.86,0.66, vA*smoothstep(0.5,0.0,r)*0.55); }` });
  const dust = new THREE.Points(dg, dm); dust.frustumCulled = false; scene.add(dust);
  return { hip, head, spot, bulb, dm, setOn(v) { spot.intensity = 10 * v; bulb.intensity = 1.2 * v; dm.uniforms.uOn.value = v; scene.environmentIntensity = 0.12 + 0.12 * v; } };
}
// lamp switch: off, a flicker, then on (anticipation before the light settles)
const lampOn = T => T < 0.55 ? 0 : T < 0.62 ? 0.7 : T < 0.7 ? 0.15 : T < 0.78 ? 0.9 : T < 0.86 ? 0.5 : Math.min(1, 0.85 + (T - 0.86) * 0.6);
// face acting (ARKit face units): blinks, a thinking mouth, anticipation then surprise, then a slow smile
const pulse = (T, a, d) => Math.max(0, 1 - Math.abs(T - a) / d);
const env = (T, a, b, r = 0.25) => Math.min(1, Math.max(0, (T - a) / r)) * Math.min(1, Math.max(0, (b - T) / r));
function faceAt(T) {
  const blink = Math.max(...[1.2, 2.9, 4.4, 5.2, 7.6, 9.3].map(a => pulse(T, a, 0.09)));
  const think = env(T, 3.6, 5.85, 0.4), surp = env(T, 6.05, 7.4, 0.12), smile = env(T, 7.7, 10.5, 0.6), antic = pulse(T, 5.95, 0.12);
  const LID = +(QS.get('lid') || 0) * (1 - surp);   // relaxed upper lids (the rebuilt face rests with the lids a bit too open)
  const f = { eyeBlinkLeft: Math.max(blink, antic * 0.5, LID), eyeBlinkRight: Math.max(blink, antic * 0.5, LID),
    mouthPressLeft: 0.45 * think, browDownLeft: 0.25 * think, browDownRight: 0.25 * think, mouthRollLower: 0.2 * think,
    browInnerUp: 0.9 * surp + 0.15 * smile + 0.25 * think, browOuterUpLeft: 0.75 * surp, browOuterUpRight: 0.75 * surp, eyeWideLeft: 0.8 * surp, eyeWideRight: 0.8 * surp,
    jawOpen: (0.28 - 0.1 * Math.min(1, Math.max(0, T - 6.3))) * surp, mouthFunnel: 0.15 * surp,
    mouthSmileLeft: 0.6 * smile, eyeSquintLeft: 0.2 * smile, eyeSquintRight: 0.2 * smile };
  // eye darts (saccades): quick jumps between held looks
  const looks = [[0, 0.15, -0.05], [2.2, -0.12, 0], [4.0, 0.08, -0.08], [5.0, -0.05, 0.02], [6.0, 0.0, 0.06], [7.8, 0.18, 0.0], [9.0, 0.05, -0.02]];
  let ly = 0, lx = 0; for (const [a, y, x] of looks) if (T >= a) { const k = Math.min(1, (T - a) / 0.05); ly = ly + (y - ly) * k; lx = lx + (x - lx) * k; }
  return { f, ly, lx };
}
const SPEC = [
  { t0: 0, t1: 3.5, cam: (t, R, hd) => ({ p: [R.hip.x + lerp(1.1, 0.75, easeInOut(t / 3.5)), lerp(1.25, 1.15, t / 3.5), R.hip.z + lerp(3.2, 2.5, easeInOut(t / 3.5))], l: [lerp(R.cur.x, R.hip.x, 0.4) + 0.3, 0.8, R.hip.z], fov: 36, f: 0 }) },
  { t0: 3.5, t1: 7, cam: (t, R, hd) => ({ p: [hd.x + lerp(0.42, 0.34, t / 3.5), hd.y + 0.02, hd.z + lerp(0.95, 0.8, t / 3.5)], l: [hd.x, hd.y - 0.02, hd.z], fov: 30, f: 1 }) },
  { t0: 7, t1: 10, cam: (t, R, hd) => ({ p: [hd.x - lerp(0.22, 0.3, t / 3), hd.y - 0.1, hd.z + lerp(0.8, 0.68, t / 3)], l: [hd.x + 0.02, hd.y - 0.03, hd.z], fov: 32, f: 1 }) },
];
function shot(i) { return ({ makeStage }) => {
  const scene = makeStage({ shadowSize: 3 });
  const P = mhPerson(scene); const R = room(scene, P); const S = SPEC[i];
  const c = cam(S.fov || 32);
  return { scene, camera: c, update(t, T) {
    const M = mt(T); P.g.position.set(0, 0, 0);
    P.rig.pose(BV, M.t, T < 3.5 ? { from: M.from, face: 0 } : { from: M.from, face: 0, seat: { ref: MOCAP_FROM, y: P.seatY } });
    if (T >= 3.5) { P.g.position.copy(P.seg2); P.g.updateMatrixWorld(true); }
    { // keep the hand on the chin, never inside the neck: push it forward (along the face direction) when it gets close
      const hb = P.B.Head.getWorldPosition(V()), ey = P.eyes(); const fw = ey.length ? ey[0].getWorldPosition(V()).add(ey[1] ? ey[1].getWorldPosition(V()) : ey[0].getWorldPosition(V())).multiplyScalar(0.5).sub(hb) : V(0, 0, 1);
      fw.y = 0; fw.normalize();
      for (const n of ['LeftHand', 'RightHand']) { const h = P.B[n].getWorldPosition(V()), rel = h.clone().sub(hb), ahead = rel.dot(fw), dist = Math.hypot(rel.x, rel.z);
        if (T >= 7.0 && h.y > hb.y - 0.28 && dist < 0.16 && ahead < 0.075) P.rig.reach(n, h.clone().add(fw.clone().multiplyScalar(0.075 - ahead))); } }
    if (QS.get('dbg')) { const hd0 = P.B.Head.getWorldPosition(V()), n1 = P.B.Neck1.getWorldPosition(V());
      console.error('DBG', T.toFixed(2), JSON.stringify(P.chairInfo), ['RightHand', 'LeftHand'].map(n => { const h = P.B[n].getWorldPosition(V()); return n + ' head ' + h.distanceTo(hd0).toFixed(3) + ' neck1 ' + h.distanceTo(n1).toFixed(3) + ' dy ' + (h.y - hd0.y).toFixed(3) + ' dz ' + (h.z - hd0.z).toFixed(3); }).join(' | ')); }
    R.setOn(lampOn(T)); R.dm.uniforms.uT.value = T;
    const F = faceAt(T); P.setFace(QS.get('noface') ? {} : QS.get('only') ? { [QS.get('only')]: +(QS.get('ov') || 1) } : F.f); for (const e of P.eyes()) e.rotation.set(F.lx, F.ly, 0);
    const hd = P.head.getWorldPosition(V()); R.cur = P.B.Hips.getWorldPosition(V());
    const k = S.cam(t, R, hd); c.fov = S.fov || 32; place(c, k.p, k.l);
    const focus = c.position.distanceTo(k.f ? hd : V(R.hip.x, 0.9, R.hip.z));
    return { dof: { focus, aperture: k.f ? 0.012 : 0.006, maxblur: 0.012 } };
  } };
}; }
export const SHOTS = SPEC.map((s, i) => ({ start: s.t0, end: s.t1, build: shot(i), cuts: [] }));
