// props for "What Happens If You Get Struck By Lightning": storm, rain, bolt, steam, current paths, fern marks, EKG, house
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';
let _gt; const gtex = () => (_gt = _gt || glowTexture());


// stormy sky on the stage's sky dome
export function bolt(a, b, { seed = 7, jag = 0.25, segs = 22, branches = 5, width = 0.02, haloK = 4 } = {}) {
  const r = rng(seed), g = new THREE.Group();
  const core = new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.7, 2.2), toneMapped: false, transparent: true });
  const halo = new THREE.MeshBasicMaterial({ color: 0x9fc4ff, toneMapped: false, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false });
  const path = (p0, p1, n, j) => {
    const pts = [p0.clone()]; const d = p1.clone().sub(p0);
    for (let i = 1; i < n; i++) { const u = i / n; const p = p0.clone().addScaledVector(d, u); const s = j * d.length() / n * 2.2; p.x += (r() - 0.5) * s; p.z += (r() - 0.5) * s; p.y += (r() - 0.5) * s * 0.3; pts.push(p); }
    pts.push(p1.clone()); return pts;
  };
  const strands = [];
  const addStrand = (pts, w, from) => {
    const c = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.1);
    const m1 = new THREE.Mesh(new THREE.TubeGeometry(c, pts.length * 4, w, 6), core);
    const m2 = new THREE.Mesh(new THREE.TubeGeometry(c, pts.length * 4, w * haloK, 6), halo);
    g.add(m1, m2); strands.push({ m: [m1, m2], from, n: m1.geometry.index.count });
  };
  const main = path(a, b, segs, jag); addStrand(main, width, 0);
  for (let k = 0; k < branches; k++) {
    const i = 2 + Math.floor(r() * (segs - 6)); const p0 = main[i];
    const dir = b.clone().sub(a).normalize().multiplyScalar(a.distanceTo(b) * (0.12 + r() * 0.18));
    const p1 = p0.clone().add(dir).add(new THREE.Vector3((r() - 0.5) * 2, 0, (r() - 0.5) * 2).multiplyScalar(a.distanceTo(b) * 0.15));
    addStrand(path(p0, p1, 7, jag * 1.4), width * 0.5, i / segs);
  }
  const flare = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color: 0xcfe0ff, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  flare.position.copy(b); flare.scale.setScalar(a.distanceTo(b) * 0.25); g.add(flare);
  g.set = (prog, bright = 1) => {
    for (const s of strands) {
      const u = Math.max(0, Math.min(1, (prog - s.from) / Math.max(0.05, 1 - s.from)));
      const cnt = Math.floor(s.n * u / 6) * 6;
      s.m.forEach(m => { m.geometry.setDrawRange(0, cnt); m.visible = cnt > 0 && bright > 0.01; });
    }
    core.opacity = Math.min(1, bright); halo.opacity = 0.35 * bright;
    flare.visible = prog >= 1 && bright > 0.01; flare.material.opacity = bright;
  };
  g.set(1, 1); g.main = main; return g;
}
