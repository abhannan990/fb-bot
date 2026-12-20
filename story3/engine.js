// Frame-by-frame three.js renderer driven from render.mjs (Playwright).
// window.setup(w, h) once; window.load("module:scene", dur, opts) per beat; window.frame(t) -> JPEG data URL.
// A scene function gets {THREE, scene, camera, renderer, kit, dur, opts, post} and returns update(t).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as kit from './lib/kit.js';

let R, composer, renderPass, bloom, update, scene, camera, envTex, W, H;

window.setup = async (w, h) => {
  W = w; H = h;
  R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(w, h);
  R.toneMapping = THREE.NeutralToneMapping;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
  document.body.appendChild(R.domElement);
  envTex = new THREE.PMREMGenerator(R).fromScene(studioEnv(), 0.02).texture;
  const ff = new FontFace('Anton', 'url(/assets/fonts/Anton-Regular.ttf)'); await ff.load(); document.fonts.add(ff);
  await kit.loadFont();
  composer = new EffectComposer(R);
  renderPass = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
  bloom = new UnrealBloomPass(new THREE.Vector2(w, h), 0.25, 0.5, 0.95);
  composer.addPass(renderPass); composer.addPass(bloom); composer.addPass(new OutputPass());
  const gl = R.getContext(), dbg = gl.getExtension('WEBGL_debug_renderer_info');
  return { ok: true, gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown' };
};

// reflection world for metals: a dark room with a few soft light panels (gold reads as gold, not as a lamp)
function studioEnv() {
  const s = new THREE.Scene();
  const room = new THREE.Mesh(new THREE.BoxGeometry(20, 10, 20), new THREE.MeshBasicMaterial({ color: '#3a3530', side: THREE.BackSide }));
  room.position.y = 3; s.add(room);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.MeshBasicMaterial({ color: '#4a423a' }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.9; s.add(floor);
  const panel = (w, h, color, k, pos, look) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(...look); s.add(m); };
  panel(8, 1.6, '#fff1dc', 5, [0, 7.8, 0], [0, 0, 0]);
  panel(3, 6, '#ffd9a8', 5, [9.5, 3, 2], [0, 2, 0]);
  panel(3, 6, '#a8c8ff', 3, [-9.5, 3, -2], [0, 2, 0]);
  panel(7, 2.5, '#ffffff', 4, [0, 3, -9.8], [0, 2, 0]);
  panel(6, 1.5, '#ffe2b8', 3, [0, 1, 9.8], [0, 2, 0]);
  return s;
}

function dispose(s) {
  s?.traverse(o => { o.geometry?.dispose?.();
    for (const m of [].concat(o.material || [])) { for (const k in m) if (m[k]?.isTexture) m[k].dispose(); m.dispose?.(); } });
}

window.load = async (name, dur, opts = {}) => {
  dispose(scene);
  scene = new THREE.Scene(); scene.environment = envTex; scene.environmentIntensity = 1.0;
  camera = new THREE.PerspectiveCamera(50, W / H, 0.05, 500);
  const post = { bloom: 0.18, threshold: 0.9, radius: 0.4, exposure: 0.75 };
  const [file, fn] = name.includes(':') ? name.split(':') : [name, 'build'];
  const mod = await import(`./scenes/${file}.js`);
  if (!mod[fn]) throw new Error(`scene ${name} not found`);
  update = await mod[fn]({ THREE, scene, camera, renderer: R, kit, dur, opts, post });
  bloom.strength = post.bloom; bloom.threshold = post.threshold; bloom.radius = post.radius;
  R.toneMappingExposure = post.exposure;
  renderPass.scene = scene; renderPass.camera = camera;
  return true;
};

window.frame = (t) => {
  update(t);
  composer.render();
  return R.domElement.toDataURL('image/jpeg', 0.93);
};
