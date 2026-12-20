// Speed probe: a cartoon guard next to a glowing gold stack in a vault cage,
// camera push-in, waving arm, talking mouth, sparks. Close to a real reel's load.
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export async function build({ THREE, scene, camera, post }) {
  post.bloom = 0.25;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const std = (color, rough = 0.5, metal = 0, extra = {}) =>
    new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal, ...extra });

  // backdrop: warm gradient sky dome
  const sky = new THREE.Mesh(new THREE.SphereGeometry(80, 32, 16), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { top: { value: new THREE.Color('#1b2a4a') }, bot: { value: new THREE.Color('#6b4a2a') } },
    vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'uniform vec3 top, bot; varying vec3 p; void main(){ float k = smoothstep(-20., 40., p.y); gl_FragColor = vec4(mix(bot, top, k), 1.); }',
  }));
  scene.add(sky);

  // floor
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), std('#2a2e35', 0.45, 0.1));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

  // lights
  const key = new THREE.DirectionalLight('#fff1d6', 3.2);
  key.position.set(4, 8, 5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); key.shadow.camera.left = -6; key.shadow.camera.right = 6;
  key.shadow.camera.top = 6; key.shadow.camera.bottom = -6; key.shadow.bias = -0.0004; key.shadow.radius = 4;
  scene.add(key);
  const rim = new THREE.DirectionalLight('#7fb2ff', 2.0); rim.position.set(-5, 4, -6); scene.add(rim);
  scene.add(new THREE.HemisphereLight('#8fb4ff', '#3a2a1a', 0.5));

  // gold stack (instanced rounded bars, trapezoid look via scale)
  const gold = std('#ffc34a', 0.18, 1.0, { emissive: '#2a1800', emissiveIntensity: 0.3 });
  const barGeo = new RoundedBoxGeometry(0.42, 0.12, 0.2, 3, 0.025);
  const layers = 6, nx = 4, nz = 3, count = layers * nx * nz;
  const bars = new THREE.InstancedMesh(barGeo, gold, count);
  bars.castShadow = bars.receiveShadow = true;
  const m = new THREE.Matrix4(); let k = 0;
  for (let l = 0; l < layers; l++) for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
    const rot = l % 2 ? Math.PI / 2 : 0;
    const x = (i - (nx - 1) / 2) * 0.45, z = (j - (nz - 1) / 2) * 0.23;
    m.makeRotationY(rot).setPosition(l % 2 ? z * 1.9 : x, 0.06 + l * 0.125, l % 2 ? x * 0.55 : z);
    bars.setMatrixAt(k++, m);
  }
  bars.position.set(0.9, 0, 0); scene.add(bars);

  // cage: vertical bars + frame
  const steel = std('#9aa3ad', 0.3, 0.9);
  const cage = new THREE.Group();
  const rod = new THREE.CylinderGeometry(0.018, 0.018, 2.4, 10);
  for (let i = 0; i < 24; i++) {
    const r = new THREE.Mesh(rod, steel); r.position.set(-1.1 + i * 0.1, 1.2, -0.9); r.castShadow = true; cage.add(r);
  }
  for (const y of [0.05, 1.2, 2.38]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(2.45, 0.05, 0.05), steel); b.position.set(0.05, y, -0.9); cage.add(b);
  }
  cage.position.x = 0.9; scene.add(cage);

  // cartoon guard: rounded body, big head, eyes, eyebrows, mouth that talks, waving arm
  const guy = new THREE.Group(); guy.position.set(-0.9, 0, 0.3); guy.rotation.y = 0.35; scene.add(guy);
  const skin = std('#f1c27d', 0.6), shirt = std('#2f5fd0', 0.7), pants = std('#22262e', 0.8), white = std('#ffffff', 0.3), dark = std('#111111', 0.4);
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.72, 0.38, 4, 0.16), shirt); body.position.y = 1.05; guy.add(body);
  for (const s of [-1, 1]) {
    const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.5, 6, 12), pants); leg.position.set(0.15 * s, 0.38, 0); guy.add(leg);
    const shoe = new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.1, 0.32, 3, 0.04), dark); shoe.position.set(0.15 * s, 0.05, 0.05); guy.add(shoe);
  }
  const head = new THREE.Group(); head.position.y = 1.72; guy.add(head);
  head.add(new THREE.Mesh(new THREE.SphereGeometry(0.34, 48, 32), skin));
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.35, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2.3), shirt); head.add(cap);
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.03, 32, 1, false, -Math.PI / 2, Math.PI), shirt);
  brim.position.set(0, 0.12, 0.28); head.add(brim);
  const eyes = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), white); e.position.set(0.12 * s, 0.03, 0.28); head.add(e);
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.038, 16, 12), dark); p.position.set(0.12 * s, 0.03, 0.35); head.add(p); eyes.push(e);
    const brow = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.025, 0.03, 2, 0.01), dark); brow.position.set(0.12 * s, 0.13, 0.31); brow.rotation.z = -0.15 * s; head.add(brow);
  }
  const mouth = new THREE.Mesh(new THREE.SphereGeometry(0.08, 24, 12), std('#5a1414', 0.5)); mouth.position.set(0, -0.14, 0.29); head.add(mouth);
  const armGeo = new THREE.CapsuleGeometry(0.08, 0.42, 6, 12);
  const armL = new THREE.Group(); armL.position.set(-0.36, 1.32, 0); guy.add(armL);
  const aL = new THREE.Mesh(armGeo, shirt); aL.position.y = -0.27; armL.add(aL); armL.rotation.z = -0.15;
  const armR = new THREE.Group(); armR.position.set(0.36, 1.32, 0); guy.add(armR);
  const aR = new THREE.Mesh(armGeo, shirt); aR.position.y = -0.27; armR.add(aR);
  const hand = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), skin); hand.position.y = -0.56; armR.add(hand);
  guy.traverse(o => { if (o.isMesh) o.castShadow = true; });

  // sparks bursting off the stack
  const N = 160, sp = new Float32Array(N * 3), vel = [];
  for (let i = 0; i < N; i++) vel.push(V((Math.random() - 0.5) * 2.5, 1.5 + Math.random() * 2.5, (Math.random() - 0.5) * 2.5));
  const sGeo = new THREE.BufferGeometry(); sGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  const sparks = new THREE.Points(sGeo, new THREE.PointsMaterial({ color: '#ffd27a', size: 0.05, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  scene.add(sparks);

  const ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
  return (t) => {
    // camera push-in with a small orbit
    const k = ease(t / 3);
    camera.position.set(-0.2 + 1.3 * k, 1.5 - 0.3 * k, 6.4 - 3.4 * k);
    camera.lookAt(-0.1 + 0.9 * k, 1.1 - 0.4 * k, 0);
    // talking + waving + blinking
    mouth.scale.set(1, 0.35 + 0.65 * Math.abs(Math.sin(t * 11)), 0.6);
    armR.rotation.z = 2.3 + 0.35 * Math.sin(t * 7);
    head.rotation.y = 0.25 * Math.sin(t * 1.3) + 0.3; head.rotation.z = 0.06 * Math.sin(t * 2.1);
    const blink = (t % 1.7) < 0.08 ? 0.1 : 1; eyes.forEach(e => e.scale.y = blink);
    body.scale.y = 1 + 0.02 * Math.sin(t * 4);
    // sparks
    const st = Math.max(0, t - 0.8);
    for (let i = 0; i < N; i++) {
      const v = vel[i];
      sp[i * 3] = 0.9 + v.x * st; sp[i * 3 + 1] = 0.75 + v.y * st - 4.9 * st * st; sp[i * 3 + 2] = v.z * st;
    }
    sGeo.attributes.position.needsUpdate = true;
    sparks.material.opacity = t < 0.8 ? 0 : Math.max(0, 1 - st / 1.6);
  };
}
