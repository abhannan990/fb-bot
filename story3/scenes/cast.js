// Test shot: several CC0 avatars side by side, waving, talking, walking in place.
export async function lineup({ THREE, scene, camera, kit, dur, opts, post }) {
  const { actor } = await import('../lib/actors.js');
  post.bloom = 0.08; post.exposure = 0.85;
  scene.background = new THREE.Color('#202533');
  kit.hemi(scene, '#dfe8ff', '#30281f', 0.5); kit.keyLight(scene, { energy: 2.4, pos: [3, 6, 6], size: 5 }); kit.rimLight(scene, '#9fc0ff', 1.5);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), kit.std('#3a3f4a', 0.6)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const names = (opts.names || 'Bizdude,Kyle,Kate,Lydia').split(',');
  const cast = [];
  for (let i = 0; i < names.length; i++) { const a = await actor(names[i]); a.root.position.x = (i - (names.length - 1) / 2) * 0.75; scene.add(a.root); cast.push(a); }
  return (t) => {
    camera.position.set(2.2, 1.4, 4.0); camera.lookAt(0, 1.0, 0);
    cast.forEach((a, i) => {
      a.rest(); a.breathe(t); a.blink(t, 2.5, i * 0.7);
      if (i === 0) { a.arm(1, 2.3, 0.2, 0.6 + 0.3 * Math.sin(t * 8)); a.talk(t, 1, 0.6); }
      if (i === 1) a.walk(t);
      if (i === 2) { a.feel('surprised', 1); a.arm(0, 0.9, 0.6, 1.4); a.arm(1, 0.9, 0.6, 1.4); }
      if (i === 3) { a.arm(1, 0.3, 1.3, 0.1); a.feel('happy', 1); a.say(0.6, 0.5); }
      a.update();
    });
  };
}
