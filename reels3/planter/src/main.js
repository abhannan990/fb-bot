import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
const { SHOTS, CAPTIONS, DURATION, FADES, LABELS } = await import(new URLSearchParams(location.search).has('long') ? './longshots.js' : './shots.js');

const WIDE = new URLSearchParams(location.search).has('wide');
const W = WIDE ? 1280 : 720, H = WIDE ? 720 : 1280;
document.getElementById('stage').style.width = W + 'px'; document.getElementById('stage').style.height = H + 'px'; if (WIDE) document.body.classList.add('wide');
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
const PR = Math.max(1, window.devicePixelRatio || 1); // clarity_patch: DPR=1.5 -> real 1080x1920
renderer.setPixelRatio(PR);
renderer.setSize(W, H); globalThis.__renderer = renderer;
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
  uniforms: { tDiffuse: { value: null }, uAsp: { value: W / H }, uTime: { value: 0 }, uVig: { value: 0.0 }, uSepia: { value: 0 }, uNight: { value: 1 }, uFilm: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uAsp, uTime, uVig, uSepia, uNight, uFilm; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime*7.13) * 43758.5453); }
    void main(){ vec2 q = vUv - 0.5; float e = dot(q, q);
      vec4 c = texture2D(tDiffuse, vUv); c.r = texture2D(tDiffuse, vUv - q * e * 0.012).r; c.b = texture2D(tDiffuse, vUv + q * e * 0.012).b;
      float l0 = dot(c.rgb, vec3(0.2126,0.7152,0.0722));
      c.rgb = mix(c.rgb, c.rgb * vec3(0.92, 0.98, 1.08) + vec3(0.006, 0.010, 0.016), (1.0 - smoothstep(0.0, 0.35, l0)) * uFilm);   // teal shadows, lifted blacks
      c.rgb = mix(c.rgb, c.rgb * vec3(1.06, 1.0, 0.9), smoothstep(0.45, 1.0, l0) * uFilm);   // warm highlights
      c.rgb = mix(c.rgb, smoothstep(0.0, 1.0, c.rgb) * 1.04 + c.rgb * -0.02, 0.45 * uFilm);   // gentle S-curve contrast
      q.x *= uAsp;
      c.rgb *= 1.0 - uVig * smoothstep(0.18, 0.62, length(q));
      float l = dot(c.rgb, vec3(0.299,0.587,0.114)); c.rgb = mix(c.rgb, vec3(l*1.07, l*0.9, l*0.68), uSepia * 0.7);
      float lu = dot(c.rgb, vec3(0.299,0.587,0.114));
      vec3 night = mix(c.rgb * vec3(0.8, 0.92, 1.18), c.rgb * vec3(1.0, 1.02, 1.08), smoothstep(0.25, 0.8, lu));   // moonlight: blue shadows, silver highlights
      c.rgb = mix(c.rgb, night, uNight);
      c.rgb += (h(vUv*1280.0) - 0.5) * (0.022 + uSepia * 0.03 + uFilm * 0.018);
      gl_FragColor = c; }`,
});
composer.addPass(renderPass);
const gtao = new GTAOPass(dummyScene, dummyCam, W, H); gtao.blendIntensity = 0.85; gtao.updateGtaoMaterial({ radius: 0.6, distanceExponent: 1.4, thickness: 1.2, scale: 1 }); gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12 }); // AO must ignore smoke sprites, glows and other see-through things (they rendered as black blocks)
gtao._overrideVisibility = function () { const cache = this._visibilityCache; this.scene.traverse(o => { if (o.visible && (o.isPoints || o.isLine || o.isSprite || (o.material && !Array.isArray(o.material) && (o.material.transparent || o.material.isShaderMaterial)))) { o.visible = false; cache.push(o); } }); };
composer.addPass(gtao);
window.__scene = () => renderPass.scene; window.__cam = () => renderPass.camera; // clipscan hooks
composer.addPass(bokeh);
composer.addPass(bloom);
composer.addPass(new OutputPass());
composer.addPass(grade);
// ---- comic ink (24 Dec 2026): light and shade become flat inks, half shadows become printed dots, shapes get a black outline, red and straw yellow stay
const ink = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uPx: { value: new THREE.Vector2(1 / (W * PR), 1 / (H * PR)) }, uK: { value: PR }, uTint: { value: new THREE.Color(0x7fb8c8) }, uPaper: { value: new THREE.Color(0xf6ecd2) }, uDeep: { value: new THREE.Color(0x141722) }, uLo: { value: 0.14 }, uHi: { value: 0.55 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uPx; uniform float uK, uLo, uHi; uniform vec3 uTint, uPaper, uDeep; varying vec2 vUv;
    vec3 T(vec2 o){ return texture2D(tDiffuse, vUv + o*uPx).rgb; } float lu(vec3 c){ return dot(c, vec3(.3,.59,.11)); }
    void main(){ float d = 1.15*uK; vec3 c = T(vec2(0)), bl = c;
      for (int i=0;i<8;i++){ float a = float(i)*0.7854; bl += T(vec2(cos(a),sin(a))*2.6*uK); } bl /= 9.0; float L = lu(bl);
      vec3 gx = T(vec2(d,0)) - T(vec2(-d,0)), gy = T(vec2(0,d)) - T(vec2(0,-d)); float e = smoothstep(.13,.30, length(gx) + length(gy));
      vec2 p = vUv/uPx/uK; mat2 R = mat2(.7071,-.7071,.7071,.7071); vec2 q = fract(R*p/8.0) - 0.5; float dist = length(q);
      float w = smoothstep(uLo, uHi, L);                               // 0 = black ink, 1 = clean paper
      float deep = 1.0 - smoothstep(uLo*0.75, uLo*1.15, L); float r = 0.60*(1.0 - smoothstep(uLo, uLo + (uHi-uLo)*0.55, L)); float soft = smoothstep(.30,.23, vUv.y); r *= 1.0 - soft;
      float dots = 1.0 - smoothstep(r-.07, r+.07, dist); if (r < .05) dots = 0.0;
      vec3 o = mix(uTint, uPaper, smoothstep(uHi-.05, uHi+.05, L)); o = mix(o, uTint*0.62, dots*0.85 + soft*0.5*(1.0-smoothstep(uLo, uLo + (uHi-uLo)*0.55, L)));
      o = mix(o, uDeep, deep);
      float red = smoothstep(.10,.19, bl.r - max(bl.g, bl.b)*1.18); vec3 rc = mix(vec3(.42,.03,.05), vec3(.86,.12,.11), smoothstep(.10,.22,L)); o = mix(o, rc, red*0.0);
      float ye = smoothstep(.10,.22, min(bl.r, bl.g*1.18) - bl.b*1.75 - .04); vec3 yc = mix(vec3(.80,.50,.05), vec3(1.,.80,.17), smoothstep(.22,.42,L)); o = mix(o, yc, ye);   // the straw hat stays yellow
      o = mix(o, uDeep, e*0.95);
      gl_FragColor = vec4(o, 1.0); }`,
}); composer.addPass(ink);

// ---------- timeline ----------
const capEl = document.getElementById('cap');
const fadeEl = document.getElementById('fade');
const hud = document.getElementById('hud');
const labEl = document.getElementById('lab');
const flashEl = document.getElementById('flash');
const gfxEl = document.getElementById('gfx'); let gfxLast = null;
const built = new Map();
function getShot(i) {
  if (!built.has(i)) { for (const k of [...built.keys()]) if (Math.abs(k - i) > 1) { const sc = built.get(k).scene; sc && sc.traverse(o => { o.geometry && o.geometry.dispose(); }); built.delete(k); } built.set(i, SHOTS[i].build({ makeStage, W, H })); }
  return built.get(i);
}

window.DURATION = DURATION;
// motion blur (21 Dec): ?mb=K renders K sub-frames across a 180-degree shutter (1/48 s) and averages them on an overlay
// canvas; sub-frames never reach back across a cut, so cuts stay clean
const MB = +(new URLSearchParams(location.search).get('mb') || 0);
let mbCv = null, mbCx = null;
if (MB > 1) { mbCv = document.createElement('canvas'); mbCv.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none';
  renderer.domElement.after(mbCv); mbCx = mbCv.getContext('2d'); }
window.renderAt = (t) => {
  if (MB > 1) {
    let idx = SHOTS.findIndex(s => t >= s.start && t < s.end); if (idx < 0) idx = SHOTS.length - 1; const def = SHOTS[idx], lt = t - def.start;
    const lastCut = Math.max(0, ...[0, ...(def.cuts || [])].filter(x => x <= lt)); const t0 = Math.max(def.start + lastCut, t - 1 / 48);
    const cv = renderer.domElement; if (mbCv.width !== cv.width) { mbCv.width = cv.width; mbCv.height = cv.height; }
    let r; for (let k = 0; k < MB; k++) { r = renderOne(t0 + (t - t0) * (k / (MB - 1))); mbCx.globalAlpha = 1 / (k + 1); mbCx.drawImage(cv, 0, 0); }
    mbCx.globalAlpha = 1; return r;   // the last sub-frame is t itself, so captions/labels show t
  }
  return renderOne(t);
};
const renderOne = (t) => {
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
  shot.scene.userData.sky && shot.scene.userData.sky.position.copy(cam.position);
  renderPass.scene = bokeh.scene = gtao.scene = shot.scene;
  renderPass.camera = bokeh.camera = gtao.camera = cam;
  gtao.enabled = !!r.ao; grade.uniforms.uFilm.value = r.film ?? 0;
  const dof = r.dof || { focus: 3, aperture: 0, maxblur: 0 };
  bokeh.enabled = dof.aperture > 0;
  bokeh.uniforms.focus.value = dof.focus;
  bokeh.uniforms.aperture.value = dof.aperture;
  bokeh.uniforms.maxblur.value = dof.maxblur ?? 0.012;
  bokeh.uniforms.nearClip.value = cam.near; bokeh.uniforms.farClip.value = cam.far;
  bloom.strength = (r.bloom ?? 0.35) * 0.6;
  grade.uniforms.uSepia.value = r.grade === 'sepia' ? 1 : 0;
  renderer.toneMappingExposure = r.exposure ?? 1.0;
  if (r.ink) { ink.uniforms.uTint.value.set(r.ink[0]).convertLinearToSRGB(); ink.uniforms.uPaper.value.set(r.ink[1]).convertLinearToSRGB(); ink.uniforms.uDeep.value.set(r.ink[2]).convertLinearToSRGB(); } ink.uniforms.uLo.value = r.lo ?? 0.14; ink.uniforms.uHi.value = r.hi ?? 0.5; renderer.domElement.style.clipPath = r.clip || 'none'; renderer.domElement.style.transform = r.tf || 'none';
  grade.uniforms.uTime.value = t; grade.uniforms.uNight.value = r.night ?? 1;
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
    labEl.textContent = L[2]; labEl.style.fontSize = (L[3] || 64) + 'px'; labEl.style.top = L[4] != null ? L[4] + '%' : ''; labEl.style.opacity = Math.min(1, b / 0.12);
    labEl.style.transform = `translateX(-50%) scale(${sc})`;
  } else labEl.style.opacity = 0;
  // colour flash: shot may return {flash:[r,g,b,a]}
  flashEl.style.background = r.flash ? `rgba(${r.flash.join(',')})` : 'transparent';
  const g = r.gfx || ''; if (gfxEl && g !== gfxLast) { gfxEl.innerHTML = g; gfxLast = g; }
  hud.textContent = `t=${t.toFixed(2)} shot ${idx}`;
  return idx;
};

// clipping test (16 Dec): pose the shot at t (no render) and check every attached item against the posed skin
const { clipScan } = await import('./clipcheck.js');
window.clipAt = (t) => { let idx = SHOTS.findIndex(s => t >= s.start && t < s.end); if (idx < 0) idx = SHOTS.length - 1;
  const def = SHOTS[idx], shot = getShot(idx); shot.update(t - def.start, t); shot.scene.updateMatrixWorld(true); const hits = clipScan(shot.scene); if (window.__mark) for (const h of hits) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0xff0000, depthTest: false })); m.renderOrder = 999; m.position.fromArray(h.wp); shot.scene.add(m); }
  return { t, shot: idx, hits }; };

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
