import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { SHOTS, CAPTIONS, DURATION, FADES, LABELS } from './shots.js';

const W = 720, H = 1280;
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
const PR = Math.max(1, window.devicePixelRatio || 1); // clarity_patch: DPR=1.5 -> real 1080x1920
renderer.setPixelRatio(PR);
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('stage').prepend(renderer.domElement);

// ---------- shared environment (reflections for the metal) ----------
const SKY_FRAG = `
  uniform vec3 top, mid, horizon, floorC; varying vec3 vDir;
  void main(){
    vec3 d = normalize(vDir);
    float y = d.y;
    vec3 c = y > 0.0 ? mix(mix(horizon, mid, smoothstep(0.0,0.12,y)), top, smoothstep(0.1,0.8,y))
                     : mix(horizon, floorC, smoothstep(0.0,-0.08,y));
    gl_FragColor = vec4(c,1.0);
    #include <colorspace_fragment>
  }`;
export function skyMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: {
      top: { value: new THREE.Color(0x0f86c4) }, mid: { value: new THREE.Color(0x35b2e6) },
      horizon: { value: new THREE.Color(0x9fe3f7) }, floorC: { value: new THREE.Color(0xb4ecfa) },
    },
    vertexShader: `varying vec3 vDir; void main(){ vDir = (modelMatrix*vec4(position,1.)).xyz - cameraPosition; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z = gl_Position.w; }`,
    fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false, toneMapped: false,
  });
}
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene();
{
  const s = new THREE.Mesh(new THREE.SphereGeometry(20, 64, 32), skyMaterial());
  s.material.toneMapped = true; envScene.add(s);
  const u = s.material.uniforms;
  u.top.value.set(0x9aa6b6); u.mid.value.set(0xb7c2cf); u.horizon.value.set(0xe2e6ea); u.floorC.value.set(0x5c6066);
  const panel = (w, h, pos, inten) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(inten, inten, inten), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(0, 0, 0); envScene.add(m);
  };
  panel(8, 4, [-6, 8, 6], 3.2);   // key softbox
  panel(4, 10, [9, 3, -2], 1.6); // rim strip
  panel(10, 3, [0, 4, -9], 1.0);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshBasicMaterial({ color: 0x7d8fa6 }));
  fl.rotation.x = -Math.PI / 2; fl.position.y = -1.2; fl.material.color.set(0x55595f); envScene.add(fl);
}
const envTex = pmrem.fromScene(envScene, 0.02).texture;

export function makeStage({ shadowSize = 3, sunDir = [-3, 6, 4], sun = 2.3 } = {}) {
  const scene = new THREE.Scene();
  scene.environment = envTex;
  scene.environmentIntensity = 1.0;
  const sky = new THREE.Mesh(new THREE.SphereGeometry(80, 48, 24), skyMaterial());
  sky.frustumCulled = false; sky.renderOrder = -10;
  scene.add(sky); scene.userData.sky = sky;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ color: 0x1a3a66, opacity: 0.32 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const hemi = new THREE.HemisphereLight(0xcfe4ff, 0x7f93ad, 0.75); scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff3e6, sun);
  key.position.set(...sunDir); key.castShadow = true;
  key.shadow.mapSize.set(1536, 1536);
  const c = key.shadow.camera; c.left = c.bottom = -shadowSize; c.right = c.top = shadowSize; c.near = 0.5; c.far = 30;
  key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 4;
  scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xdbe9ff, 1.2); rim.position.set(4, 3, -5); scene.add(rim);
  scene.userData.key = key;
  return scene;
}

// ---------- post ----------
const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(PR); composer.setSize(W, H);
const dummyScene = new THREE.Scene(), dummyCam = new THREE.PerspectiveCamera();
const renderPass = new RenderPass(dummyScene, dummyCam);
const bokeh = new BokehPass(dummyScene, dummyCam, { focus: 2, aperture: 0.002, maxblur: 0.01 });
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.25, 0.4, 1.6);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uVig: { value: 0.28 }, uTherm: { value: 0 }, uShim: { value: 0 }, uRetro: { value: 0 }, uChroma: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uVig, uTherm, uShim, uRetro, uChroma; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*7.13) * 43758.5453); }
    vec3 iron(float x){ x = clamp(x, 0.0, 1.0);
      vec3 c0=vec3(0.0,0.0,0.06), c1=vec3(0.23,0.04,0.48), c2=vec3(0.69,0.07,0.48), c3=vec3(0.91,0.25,0.10), c4=vec3(0.97,0.64,0.11), c5=vec3(1.0,0.89,0.35), c6=vec3(1.0);
      if (x<0.2) return mix(c0,c1,x/0.2); if (x<0.4) return mix(c1,c2,(x-0.2)/0.2); if (x<0.58) return mix(c2,c3,(x-0.4)/0.18);
      if (x<0.74) return mix(c3,c4,(x-0.58)/0.16); if (x<0.88) return mix(c4,c5,(x-0.74)/0.14); return mix(c5,c6,(x-0.88)/0.12); }
    void main(){ vec2 uv = vUv; uv.x += uShim * 0.006 * sin(uv.y * 40.0 + uTime * 9.0); uv.y += uShim * 0.004 * sin(uv.x * 30.0 - uTime * 7.0);
      uv += uRetro * vec2(0.0006 * sin(uTime * 23.0), 0.0009 * sin(uTime * 17.0 + 1.0));
      vec4 c = texture2D(tDiffuse, uv);
      if (uChroma > 0.0) { float o = 0.006 * uChroma; c.r = texture2D(tDiffuse, uv + vec2(o, 0.0)).r; c.b = texture2D(tDiffuse, uv - vec2(o, 0.0)).b; }
      if (uRetro > 0.0) { float l = dot(c.rgb, vec3(0.3, 0.59, 0.11)); vec3 sep = vec3(l * 1.08 + 0.03, l * 0.95 + 0.015, l * 0.78); c.rgb = mix(c.rgb, sep, 0.35 * uRetro);
        c.rgb = c.rgb * vec3(1.04, 1.0, 0.9) + vec3(0.025, 0.015, 0.0); c.rgb = mix(vec3(0.5), c.rgb, 1.06); }
      if (uTherm > 0.5) { float l = 0.0; for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) l += dot(texture2D(tDiffuse, uv + vec2(float(i), float(j)) * 0.0022).rgb, vec3(0.333));
        l /= 25.0; c.rgb = iron((l - 0.2) * 1.35) * (0.96 + 0.04 * sin(vUv.y * 640.0)); }
      vec2 q = vUv - 0.5; q.x *= 0.5625;
      c.rgb *= 1.0 - uVig * smoothstep(0.18, 0.62, length(q));
      c.rgb += (h(vUv*1280.0) - 0.5) * (0.018 + 0.03 * uRetro);
      gl_FragColor = c; }`,
});
composer.addPass(renderPass);
window.__scene = () => renderPass.scene; window.__cam = () => renderPass.camera; // clipscan hooks
composer.addPass(bokeh);
composer.addPass(bloom);
composer.addPass(new OutputPass());
composer.addPass(grade);
// swipe transition (reference editing: almost every cut is a fast motion-blurred slide)
const swipe = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uShift: { value: 0 }, uBlur: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uShift, uBlur; varying vec2 vUv;
    void main(){ vec4 acc = vec4(0.0); float wsum = 0.0;
      for (int i = 0; i < 24; i++) { float k = (float(i) / 23.0 - 0.5); vec2 uv = vUv + vec2(0.0, uShift + k * uBlur);
        uv.y = uv.y < 0.0 ? -uv.y : (uv.y > 1.0 ? 2.0 - uv.y : uv.y); float w = 1.0 - abs(k); acc += texture2D(tDiffuse, uv) * w; wsum += w; }
      gl_FragColor = acc / wsum; }`,
});
composer.addPass(swipe);
window.__R = renderer;

// ---------- timeline ----------
const capEl = document.getElementById('cap'); const gfxEl = document.getElementById('gfx');
const fadeEl = document.getElementById('fade');
const hud = document.getElementById('hud');
const labEl = document.getElementById('lab');
const flashEl = document.getElementById('flash');
const built = new Map();
function getShot(i) {
  if (!built.has(i)) built.set(i, SHOTS[i].build({ makeStage, W, H }));
  return built.get(i);
}

window.DURATION = DURATION;
window.renderAt = (t) => {
  let idx = SHOTS.findIndex(s => t >= s.start && t < s.end);
  if (idx < 0) idx = SHOTS.length - 1;
  const def = SHOTS[idx];
  const shot = getShot(idx);
  const lt = t - def.start;
  const r = shot.update(lt, t) || {};
  const cam = shot.camera;
  // editing: every cut (shot start + in-shot cuts) lands with a quick zoom punch that settles
  const cuts = [0, ...(def.cuts || [])].filter(x => x <= lt);
  const since = lt - cuts[cuts.length - 1];
  const baseFov = cam.fov;
  cam.fov = baseFov * (1 - 0.1 * Math.exp(-since * 9));
  cam.aspect = W / H; cam.updateProjectionMatrix();
  shot.scene.userData.sky.position.copy(cam.position);
  renderPass.scene = bokeh.scene = shot.scene;
  renderPass.camera = bokeh.camera = cam;
  const dof = r.dof || { focus: 3, aperture: 0, maxblur: 0 };
  bokeh.enabled = dof.aperture > 0;
  bokeh.uniforms.focus.value = dof.focus;
  bokeh.uniforms.aperture.value = dof.aperture;
  bokeh.uniforms.maxblur.value = dof.maxblur ?? 0.012;
  bokeh.uniforms.nearClip.value = cam.near; bokeh.uniforms.farClip.value = cam.far;
  bloom.strength = (r.bloom ?? 0.35) * 0.6;
  renderer.toneMappingExposure = r.exposure ?? 1.0;
  grade.uniforms.uTime.value = t; grade.uniforms.uTherm.value = r.therm && !location.search.includes('notherm') ? 1 : 0; grade.uniforms.uShim.value = r.shimmer || 0; grade.uniforms.uRetro.value = r.retro || 0; grade.uniforms.uChroma.value = r.chroma || 0; gfxEl.innerHTML = r.gfx || '';
  { const WS = 0.11, rem = def.end - t; let a = 0, sg = 0;
    if (idx < SHOTS.length - 1 && rem < WS) { a = 1 - rem / WS; sg = 1; } else if (idx > 0 && lt < WS) { a = 1 - lt / WS; sg = -1; }
    a = a * a; swipe.uniforms.uShift.value = sg * a * 0.35; swipe.uniforms.uBlur.value = a * 0.22; swipe.enabled = a > 0.001; }
  composer.render();
  cam.fov = baseFov;
  // captions + fades
  const c = CAPTIONS.filter(c => t >= c[0]).pop();
  capEl.textContent = c && (c[2] == null || t < c[2]) ? c[1] : '';
  let f = 0;
  for (const [a, b, c2, d] of FADES) if (t >= a && t < d) f = Math.max(f, t < b ? (t - a) / (b - a) : t < c2 ? 1 : (d - t) / (d - c2));
  fadeEl.style.opacity = f;
  // pop-up label (yellow, upper third): [t0, t1, text]
  const L = (LABELS || []).find(l => t >= l[0] && t < l[1]);
  if (L) {
    const a = t - L[0], b = L[1] - t;
    const sc = a < 0.12 ? 0.3 + a / 0.12 * 0.95 : a < 0.22 ? 1.25 - (a - 0.12) / 0.1 * 0.25 : 1;
    labEl.textContent = L[2]; labEl.style.fontSize = (L[3] || 64) + 'px'; labEl.style.opacity = Math.min(1, b / 0.12);
    labEl.style.transform = `translateX(-50%) scale(${sc}) rotate(-3deg)`;
  } else labEl.style.opacity = 0;
  // colour flash: shot may return {flash:[r,g,b,a]}
  flashEl.style.background = r.flash ? `rgba(${r.flash.join(',')})` : 'transparent';
  hud.textContent = `t=${t.toFixed(2)} shot ${idx}`;
  return idx;
};

// interactive preview: ?t=12.3 for a still, otherwise realtime playback
const qs = new URLSearchParams(location.search);
window.ready = document.fonts.ready.then(() => true);
if (qs.has('t')) window.ready.then(() => window.renderAt(parseFloat(qs.get('t'))));
else if (!qs.has('render')) {
  const audio = new Audio('./audio.m4a');
  let t0 = null;
  document.body.addEventListener('click', () => { audio.currentTime = 0; audio.play(); t0 = performance.now(); });
  const loop = () => { const t = t0 ? ((performance.now() - t0) / 1000) % DURATION : 0; window.renderAt(t); requestAnimationFrame(loop); };
  window.ready.then(loop);
}
