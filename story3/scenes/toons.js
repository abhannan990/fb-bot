// Style sample: Pixar-like cartoon people on a clean white studio floor.
import { toon, OWNER_TOON } from '../lib/toon.js';
export async function sample({ THREE, scene, camera, kit, dur, opts, post }) {
  post.bloom = 0.03; post.exposure = 1.0;
  scene.background = new THREE.Color('#fbf3e6'); scene.environmentIntensity = 0.6;
  kit.hemi(scene, '#ffffff', '#d8cfc4', 1.1); kit.keyLight(scene, { energy: 2.2, pos: [2.5, 5, 5], size: 6 }); kit.rimLight(scene, '#ffffff', 1.2);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), kit.std('#f3f3f1', 0.9)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const cast = [
    toon(kit, { ...OWNER_TOON, shirt: '#ffffff', stripes: '#1f2a44', jacket: '#f2c230', pants: '#b9ab98', boots: '#3d4a73' }),
    toon(kit, { skin: '#f3c9a8', eyes: '#3d6fa8', hair: 'long', hairColor: '#7a4524', shirt: '#e2574c', pants: '#34507e', height: 1.64 }),
    toon(kit, { skin: '#8a5638', eyes: '#2b1a10', hair: 'short', hairColor: '#141010', shirt: '#ffffff', tie: '#1f3d7a', jacket: '#2b3346', pants: '#2b3346', tucked: true, height: 1.8 }),
    toon(kit, { skin: '#f5d6bd', eyes: '#4f8a5a', hair: 'bun', hairColor: '#d1b27a', shirt: '#4fa37a', sleeves: 'short', pants: '#ece6dc', shoes: '#c94b3b', height: 1.62 }),
  ];
  const solo = opts.solo !== undefined;
  cast.forEach((p, i) => { p.root.position.set(solo ? 0 : (i - 1.5) * 0.55, 0, i % 2 ? -0.2 : 0); p.root.visible = !solo || i === opts.solo; scene.add(p.root); });
  return (t) => {
    const close = opts.close || (opts.cut && t > opts.cut);
    const hx = solo ? 0 : -0.825;
    if (opts.side) { camera.position.set(hx + 0.55, 1.6, 0.8); camera.lookAt(hx, 1.55, 0); }
    else if (close) { const k = opts.cut ? (t - opts.cut) : 0; camera.position.set(hx + 0.12, 1.58, 1.05 - k * 0.05); camera.lookAt(hx, 1.5, 0); }
    else if (solo) { camera.position.set(0.2, 1.0, 3.0); camera.lookAt(0, 0.88, 0); }
    else { camera.position.set(0.3 - t * 0.1, 1.05, 4.7 - t * 0.12); camera.lookAt(0, 0.9, 0); }
    cast.forEach((p, i) => { p.rest(); p.breathe(t); p.blink(t, 2.9, i * 0.8); p.root.rotation.y = solo ? 0.15 : (i - 1.5) * -0.15;
      if (i === 0) { p.hipsPose(); if (opts.open !== undefined) p.say(opts.open, 0.9); else p.talk(t, 1, 0.9); p.look(0.1, 0); }
      if (i === 1) { p.say(0.55, 0.3); p.brows(1, -0.2); p.arm(0, 0.5, 0.6, 1.6); p.arm(1, 0.5, 0.6, 1.6); }
      if (i === 2) { p.arm(1, 0.15, 0.9, 1.5); p.say(0, 0.9); }
      if (i === 3) { p.wave(t, 1); p.say(0.3, 1); }
    });
  };
}
