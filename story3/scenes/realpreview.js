// Preview of the real-face host.
import { realHost } from '../lib/realhost.js';
export async function show({ THREE, scene, camera, kit, dur, opts, post }) {
  post.bloom = 0.05; post.exposure = 0.95;
  scene.background = new THREE.Color('#1d2433');
  kit.hemi(scene, '#e6eeff', '#3a2f26', 0.7); kit.keyLight(scene, { energy: 2.2, pos: [1.5, 4, 6], size: 4 }); kit.rimLight(scene, '#9fc0ff', 1.6, [-3, 3, -4]);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(4, 64), kit.std('#2b3242', 0.5)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const h = await realHost(kit, { outfit: opts.outfit || 'formal' }); scene.add(h.root);
  return (t) => {
    if (opts.close) { camera.position.set(opts.cx ?? 0, 1.78, 1.6); camera.lookAt(0, 1.7, 0); }
    else { camera.position.set(0.3, 1.3, 3.2); camera.lookAt(0, 1.1, 0); }
    h.rest(); h.breathe(t); h.root.rotation.y = opts.turn ? Math.sin(t * 0.9) * 0.45 : (opts.ry || 0);
    h.talk(t, opts.talk ?? 1, 0.3); h.blink(t, 2.6, 0.5); h.brows(opts.brow || 0);
    h.arm(1, 0.4, 0.6 + 0.2 * Math.sin(t * 2.3), 1.2 + 0.3 * Math.sin(t * 3.1)); h.arm(0, 0.15, 0.1, 0.3);
    h.update();
  };
}
