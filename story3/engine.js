// Frame-by-frame three.js renderer driven from render.mjs (Playwright).
// window.setup(sceneName, w, h, opts) -> {ok, info}; window.frame(t) -> JPEG data URL.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

let R, composer, update, scene, camera;

window.setup = async (name, w, h, opts = {}) => {
  R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1);
  R.setSize(w, h);
  R.toneMapping = THREE.AgXToneMapping;
  R.toneMappingExposure = opts.exposure ?? 0.75;
  R.shadowMap.enabled = true;
  R.shadowMap.type = THREE.PCFShadowMap;
  document.body.appendChild(R.domElement);

  scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(R);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = opts.env ?? 0.6;
  camera = new THREE.PerspectiveCamera(35, w / h, 0.05, 500);

  const mod = await import(`./scenes/${name}.js`);
  update = await mod.build({ THREE, scene, camera, renderer: R, w, h, opts });

  composer = new EffectComposer(R);
  composer.addPass(new RenderPass(scene, camera));
  if (opts.bloom !== 0) composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), opts.bloom ?? 0.25, 0.5, 0.95));
  composer.addPass(new OutputPass());
  const gl = R.getContext();
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  return { ok: true, gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : 'unknown' };
};

window.frame = (t) => {
  update(t);
  composer.render();
  return R.domElement.toDataURL('image/jpeg', 0.92);
};
