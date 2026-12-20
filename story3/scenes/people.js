// Style sample: simple animated people.
import { person, OWNER } from '../lib/person.js';
export async function sample({ THREE, scene, camera, kit, dur, opts, post }) {
  post.bloom = 0.05; post.exposure = 0.95;
  scene.background = new THREE.Color('#dfe6ee');
  kit.hemi(scene, '#ffffff', '#b9a48c', 0.9); kit.keyLight(scene, { energy: 2.4, pos: [3, 6, 6], size: 4 }); kit.rimLight(scene, '#cfe0ff', 1.0);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), kit.std('#cfd6de', 0.7)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const cast = [
    person(kit, { ...OWNER, shirt: '#232a45', jacket: '#1a1a1c', pants: '#1b1d22' }),
    person(kit, { skin: '#f1c7a5', hair: 'long', hairColor: '#6b3f22', shirt: '#e2574c', pants: '#2c3e66', height: 1.66 }),
    person(kit, { skin: '#8d5a3b', hair: 'short', shirt: '#ffffff', tie: '#1f3d7a', jacket: '#2b3346', pants: '#2b3346', height: 1.8 }),
    person(kit, { skin: '#f3d2b8', hair: 'bun', hairColor: '#c9b48a', shirt: '#4fa37a', sleeves: 'short', pants: '#ece6dc', height: 1.64 }),
  ];
  cast.forEach((p, i) => { p.root.position.set((i - 1.5) * 0.5, 0, i % 2 ? -0.25 : 0); scene.add(p.root); });
  return (t) => {
    const close = opts.close || (opts.cut && t > opts.cut);
    if (opts.side) { camera.position.set(-0.2, 1.68, 0.75); camera.lookAt(-0.75, 1.62, 0); }
    else if (close) { const k = opts.cut ? Math.min(1, (t - opts.cut) * 0.15) : 0; camera.position.set(-0.52 - k * 0.08, 1.64, 1.25 - k * 0.15); camera.lookAt(-0.75, 1.6, 0); }
    else { camera.position.set(0.3 - t * 0.1, 1.1, 4.1 - t * 0.12); camera.lookAt(0, 0.95, 0); }
    cast.forEach((p, i) => { p.rest(); p.breathe(t); p.blink(t, 2.7, i * 0.8); p.root.rotation.y = (i - 1.5) * -0.15;
      if (i === 0) { p.talk(t, 1, 0.6); p.arm(1, 0.35, 0.7, 1.2); p.brows(0.3); }
      if (i === 1) { p.say(0.55, 0); p.brows(1, -0.2); p.arm(0, 0.5, 0.6, 1.6); p.arm(1, 0.5, 0.6, 1.6); }
      if (i === 2) { p.arm(1, 0.15, 0.9, 1.5); p.say(0, 0.7); }
      if (i === 3) p.walk(t);
    });
  };
}
