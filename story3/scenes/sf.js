// Lineup of the Sketchfab characters (CC-BY): checks scale, materials, rig, morph targets.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function lineup({ THREE, scene, camera, kit, opts, post }) {
  post.bloom = 0.02; post.exposure = 1.0;
  scene.background = new THREE.Color('#fbf3e6'); scene.environmentIntensity = 0.7;
  kit.hemi(scene, '#ffffff', '#d8cfc4', 1.0); kit.keyLight(scene, { energy: 2.4, pos: [2.5, 5, 5], size: 6 }); kit.rimLight(scene, '#ffffff', 1.2);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), kit.std('#f3f3f1', 0.9)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const names = opts.names || ['man_game', 'boy_hoodie', 'girl_red', 'girl_pixar', 'grandpa', 'kids_set', 'old_man', 'doctor', 'girl_toon', 'boy_asian'];
  const loader = new GLTFLoader(), info = {};
  let x = 0; const items = [];
  for (const n of names) {
    const g = await loader.loadAsync(`/story3/assets/sketchfab/${n}.glb`);
    const o = g.scene; o.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(o), size = box.getSize(new THREE.Vector3());
    const H = n.startsWith('kids') ? 1.3 : n.includes('boy') || n.includes('girl') ? 1.55 : 1.75;
    const k = H / size.y; o.scale.multiplyScalar(k);
    o.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(o), s2 = b2.getSize(new THREE.Vector3());
    o.position.x += x - b2.min.x; o.position.y -= b2.min.y; o.position.z -= (b2.min.z + b2.max.z) / 2;
    o.updateMatrixWorld(true); const b3 = new THREE.Box3().setFromObject(o);
    items.push({ o, cx: (b3.min.x + b3.max.x) / 2, top: s2.y }); x += s2.x + 0.25; scene.add(o);
    let morphs = [], bones = 0, meshes = 0, bnames = [];
    const mats = new Set(); o.traverse(m => { if (m.isMesh) { meshes++; [].concat(m.material).forEach(x => mats.add(x.name + (x.map ? '*' : ''))); m.castShadow = true; if (m.morphTargetDictionary) morphs.push(...Object.keys(m.morphTargetDictionary)); } if (m.isBone) { bones++; bnames.push(m.name); } });
    info[n] = { size: [size.x, size.y, size.z].map(v => +v.toFixed(2)), meshes, bones, anims: g.animations.map(a => a.name), morphs: [...new Set(morphs)].slice(0, 60), bnames: opts.bones ? bnames : bnames.length, mats: [...mats] };
  }
  window.__info = info; console.log('INFO ' + JSON.stringify(info));
  const cx = x / 2;
  camera.fov = 30; camera.updateProjectionMatrix();
  if (opts.focus !== undefined) { const it = items[opts.focus]; camera.fov = 40; camera.updateProjectionMatrix();
    return (t) => { camera.position.set(it.cx + 0.25, it.top * 0.86, 1.6); camera.lookAt(it.cx, it.top * 0.8, 0); }; }
  return (t) => { camera.position.set(cx, 1.0, x * 1.05 + 2); camera.lookAt(cx, 0.85, 0); };
}
