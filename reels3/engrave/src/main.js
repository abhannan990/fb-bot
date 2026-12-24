// THE BANKNOTE (24 Dec 2026): a 3D film engraved in green ink. The scene is rendered in 3D, then a shader redraws its light and shade as
// engraved lines (one set of lines for light tones, crossed lines for darker ones), red things stay red like a treasury seal, and the
// picture sits in the frame of a bill. src/shots.js holds the scenes; the note itself keeps its own printed lines (alpha mask).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { SHOTS, HEADS, MARK } from './shots.js';
import { B, DU, END, CAPS } from './time.js';
const W = 720, H = 1280, PR = Math.max(1, window.devicePixelRatio || 1);
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, alpha: true });
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.setClearColor(0xffffff, 1);
document.getElementById('stage').prepend(renderer.domElement);
const pm = new THREE.PMREMGenerator(renderer), es = new THREE.Scene();
{ es.background = new THREE.Color(0x8a8f94); const p = (w, h, pos, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(k, k, k), side: THREE.DoubleSide })); m.position.set(...pos); m.lookAt(0, 0, 0); es.add(m); }; p(8, 4, [-6, 8, 6], 3.2); p(4, 10, [9, 3, -2], 1.6); p(10, 3, [0, 4, -9], 1); }
const env = pm.fromScene(es, 0.02).texture;
function makeStage({ bg = 0xf4f1e6, sun = 2.4, dir = [-3, 6, 4], size = 2, hemi = 0.7, amb = 0.6 } = {}) {
  const s = new THREE.Scene(); s.environment = env; s.environmentIntensity = amb; s.background = new THREE.Color(bg); s.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, hemi));
  const k = new THREE.DirectionalLight(0xffffff, sun); k.position.set(...dir); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); const c = k.shadow.camera; c.left = c.bottom = -size; c.right = c.top = size; c.near = 0.3; c.far = 30; k.shadow.bias = -0.0004; k.shadow.normalBias = 0.015; s.add(k, k.target); s.userData.key = k; return s;
}
const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType }), comp = new EffectComposer(renderer, rt); comp.setPixelRatio(PR); comp.setSize(W, H);
const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera()); comp.addPass(rp); comp.addPass(new OutputPass());
const eng = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uRes: { value: new THREE.Vector2(W * PR, H * PR) }, uIn: { value: 1 }, uAng: { value: 0.5 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uRes; uniform float uIn, uAng; varying vec2 vUv;
    float lum(vec2 u){ return dot(texture2D(tDiffuse, u).rgb, vec3(.3,.59,.11)); }
    // one family of engraved lines: thickness follows the shade, and the lines bend a little with the light, so they wrap round forms
    float lines(vec2 p, float a, float per, float dark, float bend){ float d = p.x*sin(a) + p.y*cos(a) + bend; float f = abs(fract(d/per) - 0.5)*per; float w = dark*per*0.5; return mix(1.0, smoothstep(w - 0.75, w + 0.75, f), smoothstep(0.02, 0.10, dark)); }
    void main(){ vec2 px = 1.0/uRes, p = vUv*uRes; vec4 c = texture2D(tDiffuse, vUv); float L = lum(vUv);
      float S = (lum(vUv+px*vec2(5,0)) + lum(vUv-px*vec2(5,0)) + lum(vUv+px*vec2(0,5)) + lum(vUv-px*vec2(0,5)) + lum(vUv+px*vec2(11,11)) + lum(vUv-px*vec2(11,11)) + lum(vUv+px*vec2(11,-11)) + lum(vUv-px*vec2(11,-11)))/8.0;
      float gx = lum(vUv+px*vec2(1.6,0)) - lum(vUv-px*vec2(1.6,0)), gy = lum(vUv+px*vec2(0,1.6)) - lum(vUv-px*vec2(0,1.6)); float e = smoothstep(0.10, 0.34, length(vec2(gx,gy)));
      vec3 ink = vec3(.045,.17,.125), pap = vec3(.955,.94,.865), redI = vec3(.74,.10,.09);
      float isRed = smoothstep(.36,.50, c.r - max(c.g, c.b)); vec3 I = mix(ink, redI, isRed); float LL = clamp((L - S)*0.7 + L, 0., 1.); if (isRed > .5) LL = LL*0.55 + 0.05;
      float dk = 1.0 - LL; float per = 7.6; float bend = S*34.0;
      float a = lines(p, uAng, per, clamp((dk - .10)*0.98, 0., .93), bend);
      float b = lines(p, uAng + 1.15, per, clamp((dk - .52)*1.5, 0., .8), -bend*0.6);
      float d = lines(p, uAng - 0.95, per*0.9, clamp((dk - .78)*2.2, 0., .8), bend*0.4);
      float m = min(a, min(b, d)); m = min(m, 1.0 - e*0.95);
      vec3 wash = mix(I, pap, 0.30 + 0.70*smoothstep(0.02, .80, LL));     // soft tint under the lines so the picture reads on a small phone
      vec3 o = mix(I, wash, m);
      vec3 note = mix(I, pap, smoothstep(.06,.80,L)); if (isRed > .5) note = mix(redI, pap, smoothstep(.35,.95,L)); o = mix(o, note, step(c.a, .75));   // the bill keeps its own printed lines
      // the engraving fades to a plain tint low down, where the phone app draws its own title and buttons (like the soft edge of a vignette)
      float low = smoothstep(.235, .30, vUv.y); low = min(low, 1.0 - smoothstep(.79, .88, vUv.x)*smoothstep(.57, .47, vUv.y)); vec3 plain = mix(I, pap, 0.22 + 0.70*smoothstep(.02, .85, S)); o = mix(plain, o, low);
      gl_FragColor = vec4(mix(pap, o, uIn), 1.0); }`,
}); comp.addPass(eng);
// ---- the frame of the bill, headline and captions
const ov = document.getElementById('over'); ov.width = W * PR; ov.height = H * PR; const g = ov.getContext('2d'); g.scale(PR, PR);
await Promise.all([document.fonts.load('900 60px Play'), document.fonts.load('900 60px Sans')]);
const INK = '#0c2e22', PAP = '#f3efdc', RED = '#b8211c', X0 = 46, X1 = 674, Y0 = 262, Y1 = 1212;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), eout = v => 1 - Math.pow(1 - clamp(v), 3);
function windowPath(c, i = 0) { const r = 46 - i * 0.4, a = X0 + i, b = X1 - i, t = Y0 + i, d = Y1 - i; c.moveTo(a + r, t); c.lineTo(b - r, t); c.arc(b, t, r, Math.PI, Math.PI / 2, true); c.lineTo(b, d - r); c.arc(b, d, r, -Math.PI / 2, Math.PI, true); c.lineTo(a + r, d); c.arc(a, d, r, 0, -Math.PI / 2, true); c.lineTo(a, t + r); c.arc(a, t, r, Math.PI / 2, 0, true); c.closePath(); }
const fr = document.createElement('canvas'); fr.width = W * PR; fr.height = H * PR; { const c = fr.getContext('2d'); c.scale(PR, PR); c.fillStyle = PAP; c.beginPath(); c.rect(0, 0, W, H); windowPath(c); c.fill('evenodd');
  // woven border lines (guilloche): long unbroken curves only
  c.save(); c.beginPath(); c.rect(0, 0, W, H); windowPath(c, -8); c.clip('evenodd'); c.lineWidth = 0.9; c.strokeStyle = 'rgba(20,80,58,.34)';
  for (let k = 0; k < 26; k++) { const ph = k / 26 * 6.283; for (const [x0, y0, x1, y1] of [[23, 0, 23, H], [W - 23, 0, W - 23, H], [0, 1246, W, 1246]]) { c.beginPath(); const v = x0 === x1, n = v ? y1 : x1; for (let s = 0; s <= n; s += 4) { const o = Math.sin(s * 0.031 + ph) * 17 * Math.cos(s * 0.0075 + ph * 2); v ? c.lineTo(x0 + o, s) : c.lineTo(s, y0 + o); } c.stroke(); } }
  c.restore(); c.strokeStyle = INK; c.lineWidth = 5; c.beginPath(); windowPath(c, -3); c.stroke(); c.lineWidth = 1.6; c.beginPath(); windowPath(c, -10); c.stroke(); c.lineWidth = 3; c.strokeRect(9, 9, W - 18, H - 18); }
function fit(s, f, w) { g.font = `900 ${f}px Play`; while (g.measureText(s).width > w) g.font = `900 ${--f}px Play`; return f; }
function headline(t) { const h = HEADS.filter(h => t >= h.at - 0.02).pop(); if (!h) return; const k = eout((t - h.at) / 0.22), one = h.b == null; g.save(); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.translate(360, 150); const s = 0.9 + 0.1 * k; g.scale(s, s); g.globalAlpha = h.at <= 0 ? 1 : clamp(0.45 + (t - h.at) / 0.1);
  if (one) { const f = fit(h.a, 112, 610); g.fillStyle = h.red ? RED : INK; g.fillText(h.a, 0, f * 0.36 + 8); } else { fit(h.a, 60, 600); g.fillStyle = INK; g.fillText(h.a, 0, -22); const f = fit(h.b, 104, 610); g.fillStyle = h.red ? RED : INK; g.fillText(h.b, 0, 8 + f * 0.72); } g.restore(); }
// rubber stamp / seal in red over the picture
function marks(t) { for (const m of MARK) { if (t < m.at || t > m.end) continue; const q = t - m.at, s = q < 0.12 ? 2.1 - 1.15 * (q / 0.12) : q < 0.2 ? 0.95 + 0.05 * (q - 0.12) / 0.08 : 1; g.save(); g.translate(m.x, m.y); g.rotate(m.r ?? -0.14); g.scale(s, s); g.globalAlpha = Math.min(1, q / 0.06); g.textAlign = 'center'; g.textBaseline = 'middle'; const f = m.f || 120; g.font = `900 ${f}px Play`; const w = g.measureText(m.s).width / 2 + 30, h = f * 0.66, col = m.c || RED; g.fillStyle = 'rgba(243,239,220,.90)'; g.fillRect(-w, -h, 2 * w, 2 * h); g.strokeStyle = col; g.lineWidth = 9; g.strokeRect(-w, -h, 2 * w, 2 * h); g.lineWidth = 2.5; g.strokeRect(-w + 11, -h + 11, 2 * w - 22, 2 * h - 22); g.fillStyle = col; g.fillText(m.s, 0, f * 0.04); g.restore(); } }
function caption(t) { const c = CAPS.find(c => t >= c.s - 0.04 && t < c.e - 0.04); if (!c) return; g.save(); g.lineJoin = 'round'; let f = 54; g.font = `900 ${f}px Sans`; while (g.measureText(c.t).width > 500) g.font = `900 ${--f}px Sans`; g.textAlign = 'center'; g.lineWidth = 13; g.strokeStyle = '#06170f'; g.strokeText(c.t, 360, 962); g.fillStyle = '#fff'; g.fillText(c.t, 360, 962); g.restore(); }
const built = new Map(); window.DURATION = END;
window.renderAt = t => { let i = Math.max(0, B.findLastIndex(b => t >= b - 0.001)); if (!built.has(i)) built.set(i, SHOTS[i](makeStage)); const sh = built.get(i), lt = t - B[i], r = sh.update(lt) || {}; const cam = sh.camera; cam.aspect = W / H; cam.setViewOffset(W, H, 0, r.dy ?? -97, W, H); cam.updateProjectionMatrix(); rp.scene = r.scene || sh.scene; rp.camera = cam; renderer.toneMappingExposure = r.exp ?? 1; eng.uniforms.uAng.value = r.ang ?? 0.42; comp.render();
  g.clearRect(0, 0, W, H); 
  const since = lt - Math.max(0, ...(r.cuts || []).filter(c => c <= lt)); const cut = t > 0.3 ? clamp(0.8 - since / 0.22) : 0; if (cut > 0) { g.fillStyle = PAP; const h2 = (Y1 - Y0) * eout(cut) * 0.5; for (let q = 0; q < 24; q++) { const hh = (Y1 - Y0) / 24; g.fillRect(X0 - 4, Y0 + q * hh, X1 - X0 + 8, hh * cut); } }   // a new plate is printed: the lines open
  marks(t); g.drawImage(fr, 0, 0, W, H); headline(t); caption(t); };
window.clipAt = () => {}; window.ready = true;
