// The channel host: CC-BY "Free Cartoon Game Man" (Canino3d) adapted to look like the owner.
import { loadPerson } from '../lib/rig.js';
export const HOST = { model: 'man_game', height: 1.78,
  maps: { 'Std_Skin_Head': '/story3/assets/host/skin_head.jpg', 'Std_Skin_Body': '/story3/assets/host/skin_body.jpg', 'Std_Skin_Arm': '/story3/assets/host/skin_arm.jpg',
          'Std_Skin_Leg': '/story3/assets/host/skin_leg.jpg', 'Std_(Eye|Cornea)_L': '/story3/assets/host/eye_L.png', 'Std_(Eye|Cornea)_R': '/story3/assets/host/eye_R.png' },
  quiff: { lift: 0.034 },
  tint: { 'Classic_Taper': '#3a3a3a', 'lambert3SG': '#c4d8f5' } };
export const loadHost = (THREE, extra = {}) => loadPerson(THREE, `/story3/assets/sketchfab/${HOST.model}.glb`, { ...HOST, ...extra });
export async function close({ THREE, scene, camera, kit, opts, post }) {
  post.bloom = 0.02; post.exposure = 1.0;
  scene.background = new THREE.Color('#fbf3e6'); scene.environmentIntensity = 0.75;
  kit.hemi(scene, '#ffffff', '#d8cfc4', 0.9); kit.keyLight(scene, { energy: 2.4, pos: [2.5, 5, 5], size: 6 }); kit.rimLight(scene, '#ffffff', 1.3);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), kit.std('#f3f3f1', 0.9)); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
  const h = await loadHost(THREE); scene.add(h.root);
  await new Promise(r => setTimeout(r, 1500));      // textures
  return (t) => {
    const shot = opts.seq ? (t < 2 ? 'full' : t < 4.5 ? 'close' : 'side') : opts.full ? 'full' : opts.side ? 'side' : 'close';
    if (shot === 'full') { camera.position.set(0.3, 1.1, 3.3 - t * 0.25); camera.lookAt(0, 0.98, 0); }
    else if (shot === 'side') { camera.position.set(0.9, 1.6, 0.85); camera.lookAt(0, 1.6, 0); }
    else { camera.position.set(0.15, 1.6, 0.95 - (opts.seq ? (t - 2) * 0.03 : 0)); camera.lookAt(0, 1.58, 0); }
    h.rest(); h.breathe(t); h.talk(t); h.arm(1, 0.25, 0.6, 1.3 + 0.2 * Math.sin(t * 3)); h.look(0.05, 0);
  };
}
