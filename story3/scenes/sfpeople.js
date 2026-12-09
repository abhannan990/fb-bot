// Test: downloaded (CC-BY) characters posed by lib/rig.js: host (tinted) talking, others reacting.
import { loadPerson } from '../lib/rig.js';
export async function cast({ THREE, scene, camera, kit, opts, post }) {
  post.bloom = 0.02; post.exposure = 1.0;
  scene.background = new THREE.Color('#fbf3e6'); scene.environmentIntensity = 0.75;
  kit.hemi(scene, '#ffffff', '#d8cfc4', 0.9); kit.keyLight(scene, { energy: 2.4, pos: [2.5, 5, 5], size: 6 }); kit.rimLight(scene, '#ffffff', 1.3);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), kit.std('#f3f3f1', 0.9)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const A = (n) => `/story3/assets/sketchfab/${n}.glb`;
  const host = await loadPerson(THREE, A('man_game'), { height: 1.78, tint: { 'Std_Skin': '#f4e4da', 'Classic_Taper': '#4a4a4a' } });
  const p2 = await loadPerson(THREE, A('girl_pixar'), { height: 1.62 });
  const p3 = await loadPerson(THREE, A('boy_hoodie'), { height: 1.6 });
  const p4 = await loadPerson(THREE, A('grandpa'), { height: 1.6 });
  const people = [host, p2, p3, p4];
  const xs = [-0.85, -0.2, 0.42, 1.05];
  people.forEach((p, i) => { p.root.position.x = xs[i]; p.root.position.z = i % 2 ? -0.3 : 0; p.root.rotation.y = -xs[i] * 0.15; scene.add(p.root); });
  window.__bones = Object.fromEntries(people.map((p, i) => [i, Object.keys(p.bones)])); console.log('BONES ' + JSON.stringify(window.__bones));
  return (t) => {
    const close = opts.close || (opts.cut && t > opts.cut);
    if (close) { camera.position.set(-0.7, 1.6, 1.25 - (t - (opts.cut || 0)) * 0.04); camera.lookAt(-0.85, 1.48, 0); }
    else { camera.position.set(0.1, 1.1, 5.4 - t * 0.12); camera.lookAt(0.1, 0.92, 0); }
    people.forEach(p => { p.rest(); p.breathe(t); });
    host.talk(t); host.arm(1, 0.25, 0.6, 1.3 + 0.2 * Math.sin(t * 3)); host.look(0.15, 0);
    p2.hipsPose(); p2.look(-0.3, 0.05);
    p3.wave(t, 1); p3.look(-0.2, 0);
    p4.say(0.5); p4.look(-0.25, 0.1);
  };
}
