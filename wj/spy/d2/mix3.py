"""Sound of the redrawn film on the tight time line. python3 d2/mix3.py WORK (voice.wav, map.json, plan.json from tight.py) -> WORK/mix.wav"""
import os, sys, json, re; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H); import film2
W = sys.argv[1]; mp = json.load(open(f'{W}/map.json')); pl = json.load(open(f'{W}/plan.json')); END = pl['end']; at2 = dict(pl['shots'])
def M(x):
    for a, b, o in mp:
        if x < a: return o
        if x <= b: return o + x - a
    return mp[-1][2] + x - mp[-1][0]
B0 = film2.build
def build(v=True): TL, LN, _, _ = B0(False); return [(at2[s], s) for _, s in TL], [(c, i, M(s), M(e), x, [(w, M(u)) for w, u in ws]) for c, i, s, e, x, ws in LN], [], END
film2.build = build; import numpy as np, soundfile as sf
m2 = open(f'{H}/mix2.py').read().replace("t = A('G18', .45)", "t = A('G18', 1.41)").replace("(en['H5'] - at['H5']) * .66", '2.85').replace("(en['D6'] - at['D6']) * .7", '2.65').replace("A('D9', 1.55), A('D9', 2.3)", "A('D9', 1.85), A('D9', 2.45)").replace("A('D9', 1.6), .8", "A('D9', 1.9), .8"); m1 = open(f'{H}/mix.py').read()
# ---- the opening: every sound moves with its picture, the pulses are laid again on the new time
op = m1[:m1.index('# ---- one room around')].replace("W, END = sys.argv[1], float(sys.argv[2])", "pass").replace("os.path.dirname(os.path.abspath(__file__))", "H")
i = op.index('# ---- music, D minor'); head, rest = op[:i], op[i:]
out = []
for l in rest.split('\n'):
    if 'np.arange(0, 11.2, .5)' in l: l = l.replace('put(', 'putr(').replace('np.arange(0, 11.2, .5)', 'np.arange(0, M(11.2), .5)')
    elif 'np.arange(4.55, 11.3, .5)' in l: l = l.replace('put(', 'putr(').replace('np.arange(4.55, 11.3, .5)', 'np.arange(4.55, M(11.3), .5)')
    elif 'for i in range(int((27.3 - 15.25)' in l: l = re.sub(r'\b(15\.25|18\.3|20\.95|25\.5|27\.3)\b', lambda q: f'{M(float(q[1])):.3f}', l).replace('put(', 'putr(')
    out.append(l)
mapped = """
putr = put
def put(b, a, t, g=1., pan=0., fi=.003, fo=.03):
    n = len(a) / SR; t1 = M(t)
    if n > 1.3: a = a[:max(int(.4 * SR), int((M(t + n) - t1) * SR))]
    putr(b, a, t1, g, pan, fi, fo)
"""
a = m2.index("# ---- voice: opening"); b = m2.index("at = {s: a for a, s in TL}"); k = m2.index("src = open(f'{H}/mix.py')"); tail = m2.index("tail = src = open(")
exec(compile(m2[m2.index("W = sys.argv[1]"):k], 'm2a', 'exec')); H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); exec(compile(head, 'm1a', 'exec')); exec(compile(mapped, 'map', 'exec')); exec(compile('\n'.join(out), 'm1b', 'exec')); put = putr
V_ = sf.read(f'{W}/voice.wav')[0].astype(np.float32); V_ = np.pad(V_, (0, max(0, N - len(V_))))[:N]; sf.write(f'{W}/full_voice.wav', V_, SR)
exec(compile(m2[b:tail], 'm2b', 'exec'))
# ---- a bed that never stops: one long soft chord per part, each overlaps the next
ch = [(0, (26, 38)), (M(15.2), (34, 41)), (at2['S10'], (26, 33)), (at2['S12'], (31, 38)), (at2['B1'], (26, 38, 45)), (at2['B5'], (26, 33)), (at2['B7'], (31, 38, 46)), (at2['C1'], (34, 41, 50)), (at2['C5'], (31, 38, 46)), (at2['D1'], (26, 38, 41)), (at2['D4'], (26, 33)), (at2['D7'], (34, 41)), (at2['E1'], (26, 38, 45)), (at2['E5'], (26, 32)), (at2['E8'], (34, 41, 50)), (at2['E11'], (26, 33)), (at2['F1'], (26, 32)), (at2['F4'], (31, 38, 46)), (at2['G1'], (26, 33)), (at2['G4'], (26, 38)), (at2['G6'], (34, 41, 50)), (at2['G9'], (34, 41, 50)), (at2['G12'], (29, 41, 48)), (at2['G14'], (26, 33)), (at2['G16'], (26, 38, 45)), (at2['G21'], (29, 41, 48)), (at2['H1'], (26, 38, 45)), (at2['H3'], (29, 41, 48)), (at2['H5'], (34, 46, 53)), (at2['H7'], (33, 45, 52)), (at2['H8'], (26, 38, 45, 54))]
for (t, c), (t1, _) in zip(ch, ch[1:] + [(END, 0)]): a0 = max(0, t - .5); put(mus, pad(c, t1 - a0 + .6, 520), a0, .30, fi=.7, fo=1.0 if t1 < END else 2.4)
# ---- new small sounds for the new drawings
for s, o, k in [x for x in json.load(open(f'{H}/d2/pops.json'))]:
    t = at2[s] + o
    if k == 'pop': put(fx, nm(np.sin(2 * np.pi * 520 * T(.09)) * np.exp(-T(.09) * 40)), t, .22)
    elif k == 'hit': put(fx, boom(1.0, 52), t, .45)
    elif k == 'whoosh': whoosh(t, .16)
    elif k == 'gulp': put(fx, nm(np.sin(2 * np.pi * (190 * T(.16) - 380 * T(.16) ** 2)) * np.hanning(int(.16 * SR))), t, .3)
    elif k == 'heart': put(fx, heart(), t, .45)
tl = m1[m1.index('# ---- one room around'):].replace('/voice.wav', '/full_voice.wav').replace("os.environ.get('MUSV', '1.5')", "os.environ.get('MUSV', '1.6')").replace('threshold=0.01:ratio=5:attack=8:release=420', 'threshold=0.012:ratio=4:attack=8:release=220').replace('ir = np.stack', 'n_ = int(1.6 * SR); e_ = int(END * SR); mus[e_ - n_:e_] *= np.linspace(1, 0, n_)[:, None]; fx[e_ - n_:e_] *= np.linspace(1, 0, n_)[:, None]; ir = np.stack', 1)
tl = tl[:tl.index("print('bed level")]
exec(compile(tl, 'tail', 'exec'))
b = sf.read(f'{W}/bed.wav')[0].mean(1); n = len(b) // 12000; q = np.array([20 * np.log10(np.sqrt((b[i * 12000:(i + 1) * 12000] ** 2).mean()) + 1e-9) for i in range(n)]); print('bed dB per quarter second: median %.1f, quietest 5%%: %.1f, min %.1f at %.1f s' % (np.median(q[:-10]), np.percentile(q[:-10], 5), q[:-10].min(), q[:-10].argmin() / 4))
