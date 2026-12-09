// Preview of the host: three outfits, or one close-up with an expression.
import { host } from '../lib/host.js';
export async function lineup({ THREE, scene, camera, kit, dur, opts, post }) {
  window.__beardDebug = !!opts.debug;
  post.bloom = 0.06; post.exposure = 0.9;
  scene.background = new THREE.Color(opts.bg || '#1d2433');
  kit.hemi(scene, '#e6eeff', '#3a2f26', 0.55); kit.keyLight(scene, { energy: 2.6, pos: [2.5, 5, 5], size: 4 }); kit.rimLight(scene, '#9fc0ff', 1.8, [-3, 3, -4]);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(4, 64), kit.std('#2b3242', 0.5)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const outfits = (opts.outfits || 'tee,jacket,formal').split(',');
  const hs = outfits.map((o, i) => { const h = host(kit, { outfit: o }); h.root.position.x = (i - (outfits.length - 1) / 2) * 0.85; scene.add(h.root); return h; });
  const close = opts.close;
  return (t) => {
    if (close) { camera.position.set(opts.cx ?? 0.15, 1.72, 1.35); camera.lookAt(0, 1.62, 0); }
    else { camera.position.set(0, 1.25, 4.2); camera.lookAt(0, 1.0, 0); }
    hs.forEach((h, i) => {
      h.rest(); h.breathe(t); h.blink(t, 2.8, i * 0.9); h.root.rotation.y = opts.turn ? Math.sin(t * 0.9) * 0.6 : (outfits.length > 1 ? (i - 1) * 0.25 : 0);
      const pose = opts.pose || ['talk', 'point', 'wow'][i % 3];
      if (pose === 'talk') { h.talk(t, 1, 0.6); h.arm(1, 0.4, 0.6 + 0.2 * Math.sin(t * 2.3), 1.2 + 0.3 * Math.sin(t * 3.1)); h.arm(0, 0.15, 0.1, 0.3); }
      if (pose === 'point') { h.arm(0, 0.5, 1.2, 0.2); h.say(0.0, 0.8); h.brows(0.3, 0); }
      if (pose === 'wow') { h.say(0.7, 0); h.brows(1, -0.3); h.arm(0, 0.9, 0.5, 1.5); h.arm(1, 0.9, 0.5, 1.5); }
    });
  };
}
