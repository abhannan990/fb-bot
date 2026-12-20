import json, numpy as np, soundfile as sf
L = json.load(open('lines.json'))
# shot list: (name, dur, [(line_idx, offset)], extra)
SH = [('sky', 12.0, []), ('tree', 6.0, []), ('ditch', 7.0, [(0, 1.8)]), ('cptA', 5.0, [(1, 0.4)]), ('pvtA', 5.5, [(2, 0.4)]),
      ('cptB', 4.5, [(3, 0.3)]), ('flak', 6.0, []), ('field', 4.0, []), ('pvtRifle', 4.0, [(4, 1.2)]), ('cptStop', 4.0, [(5, 0.3)]),
      ('pvtB', 3.0, [(6, 0.5)]), ('toy', 4.0, [(7, 1.4)]), ('click1', 2.2, []), ('pvtEyes', 5.0, []), ('field2', 4.0, []),
      ('pvtC', 2.6, [(8, 0.4)]), ('cptWait', 2.4, [(9, 0.7)]), ('click2', 3.5, []), ('stranger', 6.5, [(10, 2.2)]), ('pvtRelief', 3.6, [(11, 1.4)]),
      ('cptExplain', 5.6, [(12, 0.4)]), ('handoff', 4.2, [(13, 0.4)]), ('pvtYes', 2.6, [(14, 0.7)]), ('crane', 10.0, [])]
t = 0; shots = []; lines = []
for name, d, ls in SH:
    shots.append([round(t, 3), round(t + d, 3), name])
    for i, off in ls:
        a, sr = sf.read(f'vo/{i:02d}.wav'); lines.append([L[i][0], round(t + off, 3), round(t + off + len(a) / sr, 3), L[i][1], i])
    t += d
DUR = round(t, 3); SR = 24000
full = {w: np.zeros(int(DUR * SR) + SR) for w in ('CPT', 'PVT', 'MAN')}; mix = np.zeros(int(DUR * SR) + SR)
for who, s, e, txt, i in lines:
    a, sr = sf.read(f'vo/{i:02d}.wav'); full[who][int(s * SR):int(s * SR) + len(a)] += a; mix[int(s * SR):int(s * SR) + len(a)] += a
env = {}
for w, sig in full.items():
    e = [float(np.sqrt(np.mean(sig[int(f / 30 * SR):int((f + 1) / 30 * SR)] ** 2))) for f in range(int(DUR * 30) + 2)]
    e = np.array(e); p = np.percentile(e[e > 0.01], 90) if (e > 0.01).any() else 1; env[w] = [round(x, 3) for x in np.clip(e / p, 0, 1.2)]
json.dump({'shots': shots, 'lines': lines, 'dur': DUR, 'env': env}, open('mt.json', 'w'))
open('/home/user/fb-bot/reels3/movie/src/mtiming.js', 'w').write('export const MT = ' + json.dumps({'shots': shots, 'lines': lines, 'dur': DUR, 'env': env}) + ';\n')
sf.write('vo_full.wav', mix[:int(DUR * SR)].astype(np.float32), SR)
print(DUR, len(shots)); [print(x) for x in lines]
