// props for "What Happens If You Hold In A Sneeze": pressure gauge, air blast, droplets, car, hospital bed
import * as THREE from 'three';
import { rng, glowTexture } from './textures.js';

let _gt; const gtex = () => (_gt = _gt || glowTexture());

// pressure gauge: .set(v 0..1) swings the needle from green to red
export function gauge(r = 0.3) {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d');
  x.fillStyle = '#f6f7fb'; x.beginPath(); x.arc(512, 512, 500, 0, 7); x.fill();
  const arc = (a0, a1, col) => { x.strokeStyle = col; x.lineWidth = 90; x.beginPath(); x.arc(512, 512, 380, a0, a1); x.stroke(); };
  const A0 = Math.PI * 0.75, A1 = Math.PI * 2.25, L = A1 - A0;
  arc(A0, A0 + L * 0.45, '#3bd16f'); arc(A0 + L * 0.45, A0 + L * 0.7, '#ffc63a'); arc(A0 + L * 0.7, A1, '#ff3b3b');
  x.strokeStyle = '#222'; x.lineWidth = 12;
  for (let i = 0; i <= 10; i++) { const a = A0 + L * i / 10; x.beginPath(); x.moveTo(512 + Math.cos(a) * 300, 512 + Math.sin(a) * 300); x.lineTo(512 + Math.cos(a) * 250, 512 + Math.sin(a) * 250); x.stroke(); }
  x.fillStyle = '#222'; x.font = '900 110px Montserrat, sans-serif'; x.textAlign = 'center'; x.fillText('PRESSURE', 512, 800);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CircleGeometry(r, 64), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4 })); g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(r, r * 0.08, 16, 64), new THREE.MeshPhysicalMaterial({ color: 0xc9d2dc, metalness: 1, roughness: 0.2 })); g.add(rim);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(r, 64), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0, clearcoat: 1 })); glass.position.z = 0.02; g.add(glass);
  const piv = new THREE.Group(); piv.position.z = 0.012; g.add(piv);
  const needle = new THREE.Mesh(new THREE.BoxGeometry(r * 0.05, r * 0.8, 0.008), new THREE.MeshStandardMaterial({ color: 0xe01b1b })); needle.position.y = r * 0.36; piv.add(needle);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.08, r * 0.08, 0.02, 24), new THREE.MeshStandardMaterial({ color: 0x222222 })); hub.rotation.x = Math.PI / 2; piv.add(hub);
  g.set = v => { piv.rotation.z = -(-Math.PI * 0.75 + v * Math.PI * 1.5); };
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.set(0); return g;
}

// glowing ball of air with a fading trail; .place(p, dir, k)
export function airBall(color = 0xbfefff, size = 0.05) {
  const g = new THREE.Group();
  const core = new THREE.Mesh(new THREE.SphereGeometry(size, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, transparent: true, opacity: 0.9 }));
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false }));
  halo.scale.setScalar(size * 6); g.add(core, halo);
  const trail = []; for (let i = 0; i < 10; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gtex(), color, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); g.add(s); trail.push(s); }
  g.place = (curve, u, k = 1) => {
    const p = curve.getPointAt(Math.min(1, Math.max(0, u)));
    core.position.copy(p); halo.position.copy(p); core.scale.setScalar(k); halo.scale.setScalar(size * 6 * k);
    trail.forEach((s, i) => { const uu = Math.max(0, u - (i + 1) * 0.025); s.position.copy(curve.getPointAt(Math.min(1, uu))); s.scale.setScalar(size * (4 - i * 0.3) * k); s.material.opacity = 0.5 * (1 - i / 10); });
  };
  return g;
}

// spray of droplets (instanced little spheres) from p0 along dir; .update(dt)
export function droplets(n = 160, { seed = 3, speed = 2.2, spread = 0.6, size = 0.006, gravity = -3 } = {}) {
  const r = rng(seed);
  const im = new THREE.InstancedMesh(new THREE.SphereGeometry(size, 8, 6), new THREE.MeshPhysicalMaterial({ color: 0xdff6ff, transmission: 0.6, roughness: 0.05, transparent: true, opacity: 0.85 }), n);
  im.frustumCulled = false; const V = []; for (let i = 0; i < n; i++) V.push([r() - 0.5, r() - 0.5, r() - 0.5, 0.4 + r() * 0.8]);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  im.update = (t, p0, dir) => {
    for (let i = 0; i < n; i++) {
      const v = V[i]; const tt = Math.max(0, t) * v[3];
      const d = new THREE.Vector3(dir.x + v[0] * spread, dir.y + v[1] * spread, dir.z + v[2] * spread).normalize().multiplyScalar(speed);
      const p = p0.clone().addScaledVector(d, tt).add(new THREE.Vector3(0, 0.5 * gravity * tt * tt, 0));
      const s = t < 0 ? 0.0001 : Math.max(0.0001, 1 - tt * 0.6);
      m4.compose(p, q, new THREE.Vector3(s, s, s)); im.setMatrixAt(i, m4);
    }
    im.instanceMatrix.needsUpdate = true;
  };
  return im;
}

// simple car seat + dashboard + steering wheel around a seated driver at the origin (driver faces +z)
export function carInterior() {
  const g = new THREE.Group();
  const seatM = new THREE.MeshStandardMaterial({ color: 0x2b2f3a, roughness: 0.8 });
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.12, 0.55), seatM); seat.position.set(0, 0.42, -0.05); g.add(seat);
  const back = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.75, 0.12), seatM); back.position.set(0, 0.8, -0.32); back.rotation.x = -0.15; g.add(back);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.2, 0.1), seatM); head.position.set(0, 1.3, -0.38); g.add(head);
  const dash = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.3, 0.5), new THREE.MeshStandardMaterial({ color: 0x3a3f4c, roughness: 0.6 })); dash.position.set(0, 0.85, 0.85); g.add(dash);
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.025, 12, 48), new THREE.MeshStandardMaterial({ color: 0x15171c, roughness: 0.5 })); wheel.position.set(0, 1.0, 0.5); wheel.rotation.x = -0.5; g.add(wheel);
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xaee3ff, transparent: true, opacity: 0.18, roughness: 0 });
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.7), glassM); ws.position.set(0, 1.35, 1.0); ws.rotation.x = -0.6; g.add(ws);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}

// hospital bed with sheet and pillow (patient lies along +z, head at z = -0.85)
export function hospitalBed() {
  const g = new THREE.Group();
  const frame = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.08, 2.1), new THREE.MeshPhysicalMaterial({ color: 0xd9dfe6, metalness: 0.6, roughness: 0.3 })); frame.position.y = 0.55; g.add(frame);
  const mat = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.14, 2.0), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 })); mat.position.y = 0.66; g.add(mat);
  const pillow = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 12), new THREE.MeshStandardMaterial({ color: 0xf4f7fb })); pillow.scale.set(1.2, 0.35, 0.6); pillow.position.set(0, 0.8, -0.82); g.add(pillow);
  const sheet = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.08, 1.35), new THREE.MeshStandardMaterial({ color: 0x8fd0e8, roughness: 0.9 })); sheet.position.set(0, 1.02, 0.35); g.add(sheet);
  for (const s of [-1, 1]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.25, 1.0), frame.material); rail.position.set(s * 0.5, 0.75, -0.2); g.add(rail); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
