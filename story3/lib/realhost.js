// The host with the owner's REAL face: a 3D face mesh rebuilt from his photo (MediaPipe Face Landmarker, 478 points,
// canonical face topology, both Apache-2.0) and textured with the photo itself, on the animated body of host.js.
// Face data lives in story3/private/host/ (face.json + face.jpg, not committed: the repo is public).
// Extra controls: say(open) opens the jaw, lids(k) blinks, brows(up) lifts the brows, smile(k) lifts the mouth corners.
import { host } from './host.js';

const R_UP = [246, 161, 160, 159, 158, 157, 173], R_LO = [7, 163, 144, 145, 153, 154, 155];
const L_UP = [466, 388, 387, 386, 385, 384, 398], L_LO = [249, 390, 373, 374, 380, 381, 382];
const BROWS = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46, 336, 296, 334, 293, 300, 285, 295, 282, 283, 276];
const CORNERS = [61, 291, 185, 409, 146, 375];

export async function realHost(kit, { outfit = 'jacket', base = '/story3/private/host' } = {}) {
  const { THREE, std } = kit;
  const d = await (await fetch(`${base}/face.json`)).json();
  const tex = await new THREE.TextureLoader().loadAsync(`${base}/face.jpg`); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const c = host(kit, { outfit });
  const H = c.head;
  // hide the cartoon face
  for (const o of [...c.face.eyes, ...c.face.brows, c.parts.nose, c.parts.mouth, c.hostParts.beard, c.hostParts.chin]) o.visible = false;
  // skin of the head sides = the photo's colour at the face edges, so the seam disappears
  const cv = document.createElement('canvas'); cv.width = tex.image.width; cv.height = tex.image.height;
  const g2 = cv.getContext('2d'); g2.drawImage(tex.image, 0, 0);
  const at = (i) => { const [u, v] = d.uv[i], px = g2.getImageData(Math.round(u * cv.width) - 4, Math.round((1 - v) * cv.height) - 4, 8, 8).data;
    let r = 0, gg = 0, b = 0; for (let k = 0; k < px.length; k += 4) { r += px[k]; gg += px[k + 1]; b += px[k + 2]; } const n4 = px.length / 4;
    return new THREE.Color(`rgb(${Math.round(r / n4)},${Math.round(gg / n4)},${Math.round(b / n4)})`); };
  const sideSkin = at(234).lerp(at(454), 0.5).lerp(at(10), 0.3);
  c.parts.skull.material = new THREE.MeshStandardMaterial({ color: sideSkin, roughness: 0.65 });
  const hostSkin = new THREE.Color('#c68e6c');
  c.root.traverse(o => { if (o.isMesh && o.material && o.material.color && o.material.color.equals(hostSkin)) o.material.color.copy(sideSkin); });
  c.arms[0].hand.material.color.copy(sideSkin);                // hands + neck share the body's skin material
  c.hostParts.beard.visible = true;                         // sideburns + jaw from the cartoon beard (hidden behind the photo at the front)
  c.hostParts.quiff.concat([c.hostParts.cap]).forEach(q => q.material.color.set('#6a6a6a')); c.parts.skull.scale.z = 0.86; c.parts.skull.position.z = -0.02;
  H.children.filter(o => o.geometry && o.geometry.type === 'SphereGeometry' && o.scale.x === 0.5).forEach(e => e.material = c.parts.skull.material);   // ears
  // beard under the jaw and on the jaw sides (the photo covers the front)
  const jaw = new THREE.Mesh(new THREE.SphereGeometry(0.272, 48, 24, 0, Math.PI * 2, Math.PI * 0.68, Math.PI * 0.32), std(d.beard2, 0.95));
  jaw.position.set(0, 0.26, -0.02); jaw.scale.set(0.975, 1.1, 0.86); H.add(jaw);

  // face mesh
  const K = 0.47;                                   // face width in world units (cartoon head is ~0.52 wide)
  const n = 468, base0 = new Float32Array(n * 3), pos = new Float32Array(n * 3), uv = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) { const v = d.v[i]; base0[i * 3] = v[0] * K; base0[i * 3 + 1] = v[1] * K; base0[i * 3 + 2] = v[2] * K;
    uv[i * 2] = d.uv[i][0]; uv[i * 2 + 1] = d.uv[i][1]; }
  // sit the face on the skull: its outer ring at the skull surface
  let zr = 0, cnt = 0; for (let i = 0; i < n; i++) if (Math.abs(base0[i * 3]) > K * 0.42) { zr += base0[i * 3 + 2]; cnt++; }
  zr /= cnt;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setIndex(d.f.flat());
  const faceM = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.62, side: THREE.DoubleSide });
  const face = new THREE.Mesh(geo, faceM); face.position.set(0, 0.255, 0.13 - zr); face.castShadow = true; H.add(face);
  // inside of the mouth (seen when the jaw opens)
  const mouthIn = new THREE.Mesh(new THREE.SphereGeometry(0.06, 20, 12), std('#2a0d0e', 0.7));
  const lipU = base0.slice(13 * 3, 13 * 3 + 3), lipL = base0.slice(14 * 3, 14 * 3 + 3);
  mouthIn.position.set(0, 0.255 + (lipU[1] + lipL[1]) / 2, 0.13 - zr + lipU[2] - 0.035); mouthIn.scale.set(1.2, 0.5, 0.5); H.add(mouthIn);
  // eyelid pairs (upper point -> lower point)
  const pairs = [...R_UP.map((u, i) => [u, R_LO[i]]), ...L_UP.map((u, i) => [u, L_LO[i]])];
  const mouthY = (lipU[1] + lipL[1]) / 2, chinY = base0[152 * 3 + 1];
  const st = { open: 0, blink: 0, brow: 0, smile: 0 };
  const apply = () => {
    pos.set(base0);
    // jaw: rotate everything below the mouth around a pivot behind it
    const ang = st.open * 0.22, py = mouthY + 0.03, pz = -0.12, ca = Math.cos(ang), sa = Math.sin(ang);
    for (let i = 0; i < n; i++) {
      const y = base0[i * 3 + 1], x = base0[i * 3];
      let w = Math.min(1, Math.max(0, (mouthY - y + 0.004) / 0.03)) * Math.min(1, Math.max(0, (K * 0.42 - Math.abs(x)) / (K * 0.12)));
      if (i === 13) w = 0; if (w <= 0) continue;
      const yy = y - py, zz = base0[i * 3 + 2] - pz;
      pos[i * 3 + 1] += w * ((yy * ca - zz * sa + py) - y); pos[i * 3 + 2] += w * ((yy * sa + zz * ca + pz) - base0[i * 3 + 2]);
    }
    for (const [u, l] of pairs) for (let k = 0; k < 3; k++) pos[u * 3 + k] += (base0[l * 3 + k] - base0[u * 3 + k]) * 0.92 * st.blink;
    for (const b of BROWS) pos[b * 3 + 1] += st.brow * 0.018;
    for (const m of CORNERS) { pos[m * 3 + 1] += st.smile * 0.008; pos[m * 3] += Math.sign(base0[m * 3]) * st.smile * 0.005; }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  };
  // controls (same names as kit.character, so scenes can use either)
  c.say = (open = 0, smile = 0) => { st.open = Math.max(0, Math.min(1, open)); st.smile = Math.max(0, smile) * (1 - st.open); };
  c.talk = (t, on = 1, smile = 0.3) => { const v = Math.abs(Math.sin(t * 12.7) * Math.sin(t * 7.9 + 1.3)); c.say(on * (0.1 + 0.9 * v), smile);
    H.rotation.x = 0.04 * Math.sin(t * 5.1) * on; H.rotation.z = 0.03 * Math.sin(t * 3.3) * on; };
  c.lids = (k) => { st.blink = Math.max(0, Math.min(1, k)); };
  c.blink = (t, period = 2.9, phase = 0) => c.lids(((t + phase) % period) < 0.12 ? 1 : 0);
  c.brows = (up = 0) => { st.brow = up; };
  c.look = () => {};
  const restBase = c.rest; c.rest = () => { restBase(); st.open = st.blink = st.brow = st.smile = 0; };
  c.update = apply;
  apply();
  return c;
}
