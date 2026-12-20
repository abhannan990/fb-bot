import json, numpy as np, soundfile as sf
L = json.load(open('lines.json'))
# shot list: (name, dur, [(line_idx, offset)], extra)
SH = [('coldFace', 3.5, []), ('coldBoot', 2.5, []), ('coldBeam', 2.5, []),
      ('planeA', 5.0, [(0, 1.0)]), ('planeFace', 3.0, []), ('planeHit', 3.5, []), ('planeDoor', 3.5, [(1, 0.4)]),
      ('fall', 5.5, []), ('church', 5.0, []), ('hang', 4.0, [(2, 1.0)]), ('drop', 2.5, []),
      ('flare', 4.0, [(3, 1.4)]), ('mgRun', 5.5, []), ('dive', 2.5, []), ('beamOver', 4.5, []), ('surface', 3.0, []),
      ('click1', 3.0, []), ('answer', 3.5, [(4, 1.6)]), ('gerRise', 4.5, []), ('standoff', 4.5, [(5, 1.6)]), ('fight', 4.5, []), ('gerFace', 3.0, []),
      ('shell', 3.0, []), ('drag', 4.5, []), ('gerClick', 4.0, [(6, 2.6)]), ('walkAway', 4.0, []),
      ('dawn', 5.0, []), ('photo', 4.0, []), ('dawnAnswer', 5.0, [(7, 2.4)]), ('final', 4.0, [(8, 0.8)]), ('crane', 6.0, [])]
t = 0; shots = []; lines = []
for name, d, ls in SH:
    shots.append([round(t, 3), round(t + d, 3), name])
    for i, off in ls:
        a, sr = sf.read(f'vo/{i:02d}.wav'); lines.append([L[i][0], round(t + off, 3), round(t + off + len(a) / sr, 3), L[i][1], i])
    t += d
DUR = round(t, 3); SR = 24000
full = {w: np.zeros(int(DUR * SR) + SR) for w in ('SGT', 'PVT', 'GER', 'MAN')}; mix = np.zeros(int(DUR * SR) + SR)
for who, s, e, txt, i in lines:
    a, sr = sf.read(f'vo/{i:02d}.wav'); full[who][int(s * SR):int(s * SR) + len(a)] += a; mix[int(s * SR):int(s * SR) + len(a)] += a
env = {}
for w, sig in full.items():
    e = [float(np.sqrt(np.mean(sig[int(f / 30 * SR):int((f + 1) / 30 * SR)] ** 2))) for f in range(int(DUR * 30) + 2)]
    e = np.array(e); p = np.percentile(e[e > 0.01], 90) if (e > 0.01).any() else 1; env[w] = [round(x, 3) for x in np.clip(e / p, 0, 1.2)]
json.dump({'shots': shots, 'lines': lines, 'dur': DUR, 'env': env}, open('mt.json', 'w'))
open('/home/user/fb-bot/reels3/clicks/src/mtiming.js', 'w').write('export const MT = ' + json.dumps({'shots': shots, 'lines': lines, 'dur': DUR, 'env': env}) + ';\n')
sf.write('vo_full.wav', mix[:int(DUR * SR)].astype(np.float32), SR)
print(DUR, len(shots)); [print(x) for x in lines]
