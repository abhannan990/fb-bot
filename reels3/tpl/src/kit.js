// Template-mode prop kit: every object a template reel can show, by a plain name the daily script writer uses.
// "name": [engine folder under src/k, module file, export, size in metres (longest side after normalising)]
// Any object can also be "emoji:🍕" (a die-cut 3D sticker of that emoji) or "box:SALT" (a product box printed with the word).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTex } from './k/zim/shredprops.js';

export const KIT = {
  // money / markets
  'banknote': ['zim', 'cashprops', 'bill'], 'cash stack': ['zim', 'cashprops', 'billStack'], 'flying bills': ['zim', 'bankprops', 'billFlock'],
  '$100 bill': ['zim', 'noteprops', 'heroNote'], '$20 bill': ['zim', 'termprops', 'usBill'], '$10 bill': ['zim', 'zimprops', 'usTen'], '$2 bill': ['zim', 'twoprops', 'twoNote'],
  '£50 note': ['zim', 'burnprops', 'note50'], '£50 bundle': ['zim', 'burnprops', 'bundle50'], 'giant note': ['zim', 'titanprops', 'giantNote'], 'trillion note': ['zim', 'zimprops', 'zimNote'],
  'worn bill': ['zim', 'shredprops', 'wornBill'], 'burnt bill': ['zim', 'cashprops', 'burnt'], 'cash bundle': ['zim', 'termprops', 'bundle'], 'green note': ['green', 'greenprops', 'note'],
  'coin': ['coins', 'coinsprops', 'coin'], 'coin pile': ['coins', 'coinsprops', 'pile'], 'penny': ['mint', 'mintprops', 'penny'], 'pound coin': ['zim', 'titanprops', 'poundToken'],
  'piggy bank': ['mint', 'mintprops', 'piggyBank'], 'money bag': ['zim', 'shredprops', 'moneyBag'], 'wallet': ['zim', 'burnprops', 'wallet'], 'purse': ['zim', 'twoprops', 'purse'],
  'bank card': ['zim', 'bankprops', 'card'], 'card reader': ['zim', 'bankprops', 'cardReader'], 'vault door': ['zim', 'bankprops', 'vault'], 'bank window': ['zim', 'cashprops', 'bankWindow'],
  'passbook': ['zim', 'bankprops', 'passbook'], 'cash register': ['zim', 'nineprops', 'register'], 'price tag': ['zim', 'nineprops', 'priceTag'], 'shopping bag': ['zim', 'nineprops', 'shoppingBag'],
  'shop shelf': ['zim', 'nineprops', 'shopShelf'], 'sales chart': ['zim', 'nineprops', 'salesChart'], 'dress': ['zim', 'nineprops', 'dress'], 'clothes rack': ['zim', 'nineprops', 'rack'],
  'shredder': ['zim', 'shredprops', 'shredder'], 'shredded money': ['zim', 'shredprops', 'shredPile'], 'gold seal': ['pyramid', 'pyrprops', 'seal'], 'pyramid': ['pyramid', 'pyrprops', 'pyramid'],
  'treasure chest': ['zim', 'termprops', 'trunk'], 'glass case': ['zim', 'titanprops', 'glassCase'], 'gold frame': ['zim', 'zimprops', 'frame'], 'magnifier': ['zim', 'cashprops', 'magnifier'],
  'law book': ['zim', 'burnprops', 'lawBook'], 'jail bars': ['zim', 'burnprops', 'jailBars'], 'police hat': ['zim', 'burnprops', 'policeHat'], 'penny press': ['zim', 'burnprops', 'pennyPress'],
  'coin press': ['mint', 'mintprops', 'press'], 'metal coil': ['mint', 'mintprops', 'coil'], 'hard hat': ['mint', 'mintprops', 'hardHat'], 'scale': ['mint', 'mintprops', 'scale'],
  'balance scale': ['brick', 'brickprops', 'balance'], 'phone': ['zim', 'noteprops', 'phone'], 'uv lamp': ['zim', 'noteprops', 'uvLamp'], 'house': ['zim', 'termprops', 'house'],
  'car': ['zim', 'bankprops', 'car'], 'keys': ['zim', 'bankprops', 'keys'], 'candle': ['coins', 'coinsprops', 'candle'], 'scissors': ['coins', 'coinsprops', 'shears'],
  'wanted poster': ['coins', 'coinsprops', 'wanted'], 'clock': ['zim', 'burnprops', 'clock'], 'lighter': ['zim', 'burnprops', 'lighter'], 'envelope': ['zim', 'cashprops', 'envelope'],
  'old camera': ['green', 'greenprops', 'bellows'], 'sponge': ['green', 'greenprops', 'brush'], 'light bulb': ['zim', 'shredprops', 'bulb'], 'cement mixer truck': ['zim', 'shredprops', 'mixerTruck'],
  'sun hat': ['zim', 'shredprops', 'sunHat'], 'shovel': ['zim', 'shredprops', 'shovel'], 'cardboard box': ['zim', 'cashprops', 'caseBox'], 'tape roll': ['zim', 'cashprops', 'tapeRoll'],
  // food / kitchen
  'frying pan': ['grease', 'kitchen', 'pan'], 'pan lid': ['grease', 'kitchen', 'lid'], 'glass of water': ['grease', 'kitchen', 'cup'], 'fire': ['grease', 'kitchen', 'flames'],
  'kitchen timer': ['grease', 'kitchen', 'timer'], 'stove knob': ['grease', 'kitchen', 'knob'], 'pressure gauge': ['grease', 'kitchen', 'gauge'], 'loaf of bread': ['zim', 'zimprops', 'loaf'],
  'cherry': ['cake', 'cherryprops', 'cherry'], 'chocolate cherry': ['cake', 'cherryprops', 'chocCherry'], 'chocolate egg': ['egg', 'eggprops', 'egg'], 'half chocolate egg': ['egg', 'eggprops', 'eggHalf'],
  'toy capsule': ['egg', 'eggprops', 'capsule'], 'toy robot': ['egg', 'eggprops', 'toyRobot'], 'snack cake': ['cake', 'cakeprops', 'snackCake'], 'cake box': ['cake', 'cakeprops', 'cardBox'],
  'oven': ['cake', 'cakeprops', 'oven'], 'candy box': ['cake', 'cherryprops', 'candyBox'], 'potato chip': ['chips', 'chipsprops', 'chip'], 'chip bag': ['chips', 'chipsprops', 'chipBag'],
  'delivery truck': ['chips', 'chipsprops', 'truck'], 'soda can': ['soda', 'sodaprops', 'sodaCan'], 'gas tank': ['soda', 'sodaprops', 'tank'], 'tyre': ['soda', 'sodaprops', 'tyre'],
  'gum pack': ['cake', 'gumprops', 'gumPack'], 'gum piece': ['cake', 'gumprops', 'gumPiece'], 'plate': ['zim', 'cashprops', 'plate'], 'sink': ['zim', 'cashprops', 'sink'],
  'freezer': ['glow', 'glowprops', 'freezer'], 'glow stick': ['glow', 'glowprops', 'glowStick'], 'battery': ['glow', 'glowprops', 'battery'], 'calendar': ['cake', 'cherryprops', 'calendar'],
  'molecule': ['soda', 'sodaprops', 'co2'], 'water molecule': ['soda', 'sodaprops', 'h2o'], 'heart': ['cake', 'gumprops', 'heart'], 'glove': ['cake', 'gumprops', 'glove'],
  // everyday objects / factory
  'pencil': ['yellow', 'yellowprops', 'pencil'], 'colour pencils': ['yellow', 'yellowprops', 'pencilBed'], 'school desk': ['yellow', 'yellowprops', 'schoolDesk'], 'graphite': ['yellow', 'yellowprops', 'graphite'],
  'pen': ['pencap', 'pencapprops', 'pen'], 'pen cap': ['pencap', 'pencapprops', 'penCap'], 'wall clock': ['pencap', 'pencapprops', 'wallClock'], 'rule book': ['pencap', 'pencapprops', 'ruleBook'],
  'toothpaste tube': ['paste', 'pasteprops', 'tube'], 'toothbrush': ['paste', 'pasteprops', 'toothbrush'], 'yellow arrow': ['paste', 'pasteprops', 'arrow'], 'green tick': ['paste', 'washprops', 'check'],
  'brick': ['brick', 'brickprops', 'brick'], 'brick wall': ['brick', 'brickprops', 'wall'], 'kitchen scale': ['brick', 'brickprops', 'dialScale'], 'match': ['match', 'matchprops', 'match'],
  'matchbox': ['match', 'matchprops', 'matchbox'], 'bubble wrap': ['bubble', 'bubbleprops', 'bubbleSheet'], 'wooden crate': ['bubble', 'bubbleprops', 'crate'], 'old computer': ['bubble', 'bubbleprops', 'mainframe'],
  'microscope': ['velcro', 'velcroprops', 'microscope'], 'burr': ['velcro', 'velcroprops', 'burr'], 'washing machine': ['paste', 'washprops', 'washer'], 'jeans': ['paste', 'washprops', 'jeans'],
  'towel': ['paste', 'washprops', 'towel'], 'laundry basket': ['paste', 'washprops', 'basket'], 'cotton plant': ['paste', 'washprops', 'cottonPlant'], 'robot arm': ['egg', 'eggprops', 'robotArm'],
  'red x': ['zim', 'cashprops', 'redX'], 'microscope view': ['cake', 'cakeprops', 'cellMacro'], 'stopwatch': ['grease', 'kitchen', 'timer'],
  // football / sport
  'football': ['lategoals', 'fbprops', 'ball'], 'goal': ['lategoals', 'fbprops', 'goal'], 'water bottle': ['lategoals', 'fbprops', 'bottle'], 'brain': ['lategoals', 'fbprops', 'brain'],
  'energy bar': ['lategoals', 'fbprops', 'fuelGauge'], 'muscle fibres': ['lategoals', 'fbprops', 'fibreBundle'],
};
export const SETS = ['studio', 'table', 'night', 'shop', 'kitchen', 'factory', 'pitch'];

const cache = new Map();
const mod = (e, m) => { const k = e + '/' + m; if (!cache.has(k)) cache.set(k, import(`./k/${e}/${m}.js`)); return cache.get(k); };

// a die-cut sticker of an emoji (any object the kit lacks): thick white-rimmed token, emoji on both faces
function emojiObj(ch) {
  const tex = canvasTex(512, 512, (c, W, H) => { c.clearRect(0, 0, W, H); c.font = `${Math.round(H * 0.78)}px "Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji",sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.shadowColor = '#fff'; for (const b of [28, 18, 10]) { c.shadowBlur = b; c.fillText(ch, W / 2, H * 0.54); } c.shadowBlur = 0; c.fillText(ch, W / 2, H * 0.54); });
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.35, roughness: 0.45, side: THREE.DoubleSide });
  for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), i === 5 ? m : m.clone()); p.position.z = (i - 2.5) * 0.008; if (i < 5) { p.material.color.set(i === 0 ? 0xffffff : 0xdddddd); p.material.map = tex; } g.add(p); }
  g.children.forEach((p, i) => { if (i > 0 && i < 5) p.material.emissive = new THREE.Color(0x000000); });
  return g;
}
// a product box with a printed word (SALT, VITAMIN C, ...)
const BOXC = ['#e8262a', '#1d6fe8', '#ffb400', '#1aa05a', '#8a3ad8', '#ff6a1a'];
function wordBox(word) {
  const col = BOXC[[...word].reduce((a, c) => a + c.charCodeAt(0), 0) % BOXC.length];
  const tex = canvasTex(512, 768, (c, W, H) => { c.fillStyle = col; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.fillRect(0, H * 0.32, W, H * 0.36);
    c.fillStyle = '#111'; let fs = 150; c.font = `900 ${fs}px Lab`; while (c.measureText(word).width > W - 50 && fs > 40) { fs -= 6; c.font = `900 ${fs}px Lab`; } c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(word, W / 2, H * 0.505); });
  const side = new THREE.MeshStandardMaterial({ color: col, roughness: 0.5 }), front = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.45 });
  return new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.3, 0.09, 3, 0.012), [side, side, side, side, front, front]);
}

// build an object by kit name and normalise it: longest side = size (m), centred in x/z, resting on y = 0
export async function obj(name, size = 0.3) {
  let o;
  if (name.startsWith('emoji:')) o = emojiObj(name.slice(6).trim());
  else if (name.startsWith('box:')) o = wordBox(name.slice(4).trim().toUpperCase());
  else { const e = KIT[name.toLowerCase()]; if (!e) { console.warn('kit: unknown object', name); o = wordBox(name.toUpperCase().slice(0, 14)); }
    else { const m = await mod(e[0], e[1]); o = await m[e[2]](); } }
  o.traverse(c => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } });
  const wrap = new THREE.Group(), inner = new THREE.Group(); inner.add(o); wrap.add(inner);
  o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), s = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
  const k = size / Math.max(s.x, s.y, s.z, 1e-4); inner.scale.setScalar(k); inner.position.set(-c.x * k, -b.min.y * k, -c.z * k);
  wrap.userData.h = s.y * k; wrap.userData.w = s.x * k; wrap.userData.name = name;
  return wrap;
}
