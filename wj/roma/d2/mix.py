"""All sound: our own music (plucked strings, frame drum, low strings) + effects + voice. python mix.py WORK shots.json -> WORK/mix.wav (-14 LUFS)"""
import os, sys, json, subprocess, numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt, fftconvolve, resample
H = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(H, '../../spy'); W = sys.argv[1]; pl = json.load(open(f'{W}/plan.json')); A = {k: v[0] for k, v in json.load(open(sys.argv[2])).items()}; END = pl['end']
src = open(SP + '/mix.py').read(); i0 = src.index("mus, fx = np.zeros"); i1 = src.index('# ---- music, D minor'); SR = 48000; R = np.random.default_rng(7); N = int((END + .5) * SR); HS = SP
exec(compile(src[i0:i1].replace("{H}/snd/", "{HS}/snd/"), 'inst', 'exec')); WD = {x[0]: x for x in pl['words']}
def w(l, q, n=0): return [u for a, u in WD[l][3] if a == q][n]
# ---- instruments
def pluck(m, d=1.6, br=.5):       # a string, Karplus-Strong
    f = hz(m); p = int(SR / f); n = int(d * SR); x = F(R.uniform(-1, 1, p), 'lowpass', 2500 + 5000 * br); y = np.zeros(n); y[:p] = x
    for k in range(1, n // p): a = y[(k - 1) * p:k * p]; y[k * p:(k + 1) * p] = .5 * (a + np.roll(a, 1)) * (.9955 if m < 60 else .992)
    return nm(y * np.linspace(1, 0, n) ** .5)
PC = {}
def pk(m, d=1.6, br=.5): PC.setdefault((m, d, br), pluck(m, d, br)); return PC[(m, d, br)]
def drum(k): d = .45; t = T(d); return nm(np.sin(2 * np.pi * (78 * t + 1.6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 11) + .5 * F(nz(d), 'lowpass', 900) * np.exp(-t * 40)) if k == 'D' else nm(F(nz(.16), 'bandpass', 900, 4200) * np.exp(-T(.16) * 42) + .4 * np.sin(2 * np.pi * 320 * T(.16)) * np.exp(-T(.16) * 40))
def shk(): return nm(F(nz(.07), 'highpass', 5200) * np.hanning(int(.07 * SR)))
def flute(m, d): t = T(d); f = hz(m); v = 1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t * 3); ph = 2 * np.pi * f * np.cumsum(v) / SR; return nm((np.sin(ph) + .22 * np.sin(2 * ph) + .06 * F(nz(d), 'bandpass', f, f * 3 + 200)) * np.minimum(1, t * 14) * np.minimum(1, (d - t) * 8))
D_, K_, S_ = drum('D'), drum('K'), shk()
def groove(t0, t1, bpm, roots, pat, mel=None, g=1., dr=1., oct=12, minor=True, fade=.5):
    b = 60 / bpm / 2; n = int(np.ceil((t1 - t0) / b)); M3 = 3 if minor else 4; ch = [0, 7, 12, 12 + M3, 12, 7, 12, 7]; buf = np.zeros((N, 2), np.float32)
    for i in range(n):
        t = t0 + i * b; r = roots[(i // 8) % len(roots)]; s = i % 8
        if pat[s] != '.': put(buf, pk(r + oct + ch[s], .9, .35), t, .34 * g, .25 * (-1) ** i)
        if s in (0, 5): put(buf, low(r - 12 if r > 40 else r, .6), t, .42 * g)
        if dr and s in (0, 3): put(buf, D_, t, .40 * g * dr, -.1)
        if dr and s in (2, 4, 6): put(buf, K_, t, (.2 if s != 4 else .3) * g * dr, .2)
        if dr: put(buf, S_, t, .05 * g * dr, -.4)
        if mel and mel[i % len(mel)] is not None: put(buf, pk(mel[i % len(mel)], 1.4, .8), t, .40 * g, -.2)
    env = np.ones(N); a, z = int(t0 * SR), min(N, int(t1 * SR)); q = int(fade * SR); env[z:] = 0; env[max(0, z - q):z] = np.linspace(1, 0, z - max(0, z - q)); mus[:] += buf * env[:, None]
_ = None
# A minor-ish village tune / brighter feast tune
m1 = [69, _, 72, 71, 69, _, 64, _, 65, _, 69, 67, 65, _, 64, _, 62, _, 65, 64, 62, _, 60, _, 64, _, 62, 60, 59, _, 64, _]
m2 = [72, 74, 76, _, 76, 74, 72, _, 74, 76, 77, _, 76, _, 74, _, 72, 71, 69, _, 72, _, 76, _, 77, 76, 74, 72, 74, _, 76, _]
e = lambda k: A[k]
groove(.05, e('A8'), 116, [45, 41, 43, 45], 'x.xx.xx.', m1, .9); groove(e('A8') - .02, e('A11') + .05, 116, [41, 45, 43, 40], 'x.x.x.x.', None, .8, .8); groove(e('A11'), e('A13') + .1, 92, [45], 'x...x...', None, .7, .5)
put(mus, pad((45, 52), e('A13') - e('A11') + .5, 600), e('A11') - .2, .22, fi=.3, fo=.4); put(mus, pad((45, 52, 60), e('B1') - e('A13') + .6, 900), e('A13') - .2, .26, fi=.5, fo=.6); [put(mus, pk(m, 2.4, .6), e('A13') + .1 + i * .42, .34) for i, m in enumerate((69, 72, 76, 74, 72, 69, 72, 76, 81, 79, 76, 72, 74))]
groove(e('B1'), e('B3') + .1, 116, [40, 41], 'xxx.xxx.', None, .8, .9); put(mus, riser(1.5), e('B3') - 1.5, .12, fo=.02)
groove(e('B3'), e('B10'), 116, [45, 41, 43, 45], 'x.xx.xx.', m2, .95); groove(e('B10'), e('B13') + .05, 100, [38, 40], 'x.x.x.x.', None, .8, .7); groove(e('B13'), e('B17'), 116, [45, 41, 43, 45], 'x.xx.xx.', m1, .9)
put(mus, pad((45, 52, 57, 60), e('B14') - e('B10') + .6, 620), e('B10') - .1, .3, fi=.4, fo=.5); put(mus, pad((40, 47, 52, 55), e('C1') - e('B17') + .5, 500), e('B17') - .2, .34, fi=.3, fo=.4); groove(e('B17'), e('C1'), 92, [40], 'x...x...', None, .6, .3)
groove(e('C1'), e('F1') + .05, 126, [48, 45, 41, 43], 'x.xxx.xx', m2, 1.0, 1.1, minor=False); groove(e('F1'), e('G1'), 132, [45, 41, 43, 40], 'xxxxx.xx', m1, 1.0, 1.15)
# the warning
put(mus, pad((33, 40, 45), e('G4') - e('G1') + .5, 420), e('G1') - .1, .40, fi=.4, fo=.5); groove(e('G1'), e('G4'), 84, [45, 40], 'x...x...', None, .7, .35); groove(e('G4'), e('G5') + .1, 126, [48], 'x.xxx.xx', m2[:8], .8, 1)
ch = [('G5', (33, 40, 48)), ('G6', (29, 41, 48)), ('G8', (28, 40, 46)), ('G10', (33, 45, 52)), ('G12', (29, 41, 53)), ('G14', (28, 40, 47)), ('I1', None)]
for (a, c), (b, _c) in zip(ch, ch[1:]): put(mus, pad(c, e(b) - e(a) + .7, 560), e(a) - .15, .42, fi=.25, fo=.6)
groove(e('G5'), e('I1') + .1, 96, [45, 41, 40, 45], 'x..x..x.', None, .75, .8)
# the palace
groove(e('I1') - .2, e('I3') + .1, 104, [48, 41], 'x.xxx.xx', m2, .9, .8, minor=False); put(mus, pad((48, 55, 64), 3.6, 1100), e('I1') - .3, .22, fi=.5, fo=.6)
ST = w('rm05.2', 'stops') - .1
def sing(t0, t1, g):       # Nero sings. badly
    notes_ = [(57, .9), (59.6, .5), (62.3, 1.1), (61.2, .4), (64.7, 1.3), (60.4, .6), (57.5, .9), (66.4, 1.2), (63.8, .5), (58.3, 1.0)]; d = t1 - t0; t = T(d); m = np.zeros(len(t)); p = 0; k = 0
    while p < len(t): q = notes_[k % 10]; n = int(q[1] * SR); m[p:p + n] = q[0]; p += n; k += 1
    m = fftconvolve(np.pad(m, (6000, 6000), 'edge'), np.ones(7000) / 7000, 'same')[6000:-6000]; f = hz(m + .55 * np.sin(2 * np.pi * 5.4 * t)); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1 + .05 * nz(d)[:len(t)]; o = sum(F(x, 'bandpass', a, b) * z for a, b, z in ((620, 820, 1.), (1050, 1300, .6), (2400, 2900, .28))); am = .65 + .35 * np.abs(np.sin(np.pi * t * 1.1)); put(fx, nm(o * am), t0, g, 0, .08, .05)
sing(e('I3') + .05, e('I5'), .50); sing(e('I5'), e('I8'), .13); sing(e('I9'), ST, .42)
for i, t in enumerate(np.arange(e('I3'), ST, .29)): put(mus, pk([57, 64, 69, 72, 76, 72, 69, 64][i % 8], 1.1, .9), t, .26 if t < e('I5') or t > e('I9') else .2, .3 * (-1) ** i)
put(mus, pad((45, 52), ST - e('I3') + .3, 500), e('I3') - .2, .24, fi=.3, fo=.15); groove(e('I5'), e('I9'), 104, [45, 41], 'x...x...', None, .6, .7)
t = T(.5); put(fx, nm(pk(81, .5, 1) * np.exp(-t * 9) + .6 * F(nz(.5), 'bandpass', 2000, 6000) * np.exp(-t * 60)), ST, .5); put(fx, boom(2.2, 40), ST + .05, .6)
put(mus, pad((28, 40, 41), e('I13') - ST + .5, 360), ST - .05, .46, fi=.05, fo=.5); [put(fx, heart(), t, .42) for t in np.arange(e('I10') + .1, e('I11'), .72)]
put(mus, pad((29, 41, 48), e('I16') - e('I13') + .5, 480), e('I13') - .2, .40, fi=.3, fo=.5); put(mus, pad((28, 40, 47), e('I18') - e('I16') + .5, 440), e('I16') - .2, .42, fi=.3, fo=.5); put(mus, pad((28, 29, 40), e('J1') - e('I18') + .4, 380), e('I18') - .2, .48, fi=.3, fo=.3); groove(e('I11'), e('J1'), 76, [40, 41], 'x...x...', None, .65, .45); put(mus, riser(1.2), e('J1') - 1.2, .14, fo=.02)
# the night
groove(e('J1'), e('J6'), 152, [45, 45, 41, 40], 'xxxxxxxx', None, 1.0, 1.25, 0); put(mus, pad((33, 45, 48), e('J6') - e('J1') + .3, 520), e('J1'), .30, fi=.05, fo=.3); put(mus, pad((28, 40, 46), e('J7') - e('J6') + .3, 420), e('J6') - .1, .42, fi=.1, fo=.3); groove(e('J6'), e('J7') + .05, 92, [40], 'x...x...', None, .6, .3)
groove(e('J7'), e('J10'), 152, [45, 41, 40, 40], 'xxxxxxxx', None, .95, 1.2, 0); put(mus, pad((33, 40, 48), e('J10') - e('J7') + .2, 520), e('J7'), .30, fi=.05, fo=.3); put(mus, pad((45, 52, 60, 64), e('J13') - e('J10') + .3, 800), e('J10') - .1, .30, fi=.2, fo=.3); groove(e('J10'), e('J13'), 130, [45, 41], 'x.x.x.x.', None, .7, .5)
KI = w('rm06.6', 'kick') - .02; put(mus, pad((28, 40, 41), e('J16') - e('J13') + .4, 360), e('J13') - .1, .42, fi=.1, fo=.4); put(mus, pad((28, 40), e('K1') - e('J16') + .4, 400), e('J16') - .1, .26, fi=.3, fo=.4)
for i, t in enumerate(np.arange(e('J14') + .2, e('K1'), .5)): put(mus, pk((52, 53)[i % 4 == 3] + 12, .5, .3), t, .26, .2 * (-1) ** i); put(mus, tick(i % 2 == 0), t, .12)
# the morning, the bread, the bed
groove(e('K1'), e('K8') + .1, 120, [45, 41, 43, 40], 'x.xx.xx.', m1, .9, 1.0); groove(e('K8'), e('K10') + .1, 88, [45, 41], 'x...x...', None, .6, .4); put(mus, pad((45, 52, 57), e('K10') - e('K8') + .5, 500), e('K8') - .1, .26, fi=.3, fo=.5)
cs = [(e('K10') - .2, (41, 53, 60, 69)), (e('K11') - .1, (43, 55, 62, 71)), (e('K12') - .1, (45, 57, 64, 72)), (e('K13') - .1, (41, 53, 60, 69)), (w('rm07.4', 'and'), (43, 55, 59, 67)), (e('K14') - .3, None)]
for (a, c), (b, _c) in zip(cs, cs[1:]): put(mus, pad(c, b - a + .8, 1000), a, .32, fi=.4, fo=.8)
mm = [76, 77, 79, 76, 72, 74, 76, 81, 79, 77, 76, 74, 72, 76, 74, 71]; [put(mus, piano(m, 3), t, .34, .1, fo=.4) for m, t in zip(mm, np.arange(e('K10') + .05, e('K14') - .4, .62))]
put(mus, pad((48, 55, 64), e('K16') - e('K14') + .6, 900), e('K14') - .2, .26, fi=.4, fo=.6); groove(e('K14') + .1, e('K17'), 100, [48, 45], 'x.x.x.x.', None, .6, .35, minor=False); groove(e('K17'), END - 1.0, 112, [41, 43, 48, 48], 'x.xxx.xx', m2, .85, .8, minor=False); put(mus, pad((41, 48, 57), e('K18') - e('K17') + .8, 800), e('K17') - .3, .26, fi=.3, fo=.6); put(mus, pad((48, 55, 64, 72), END - e('K18') + .3, 1200), e('K18'), .24, fi=.8, fo=1.6); [put(mus, pk(m, 2.4, .7), END - 2.2 + i * .07, .4) for i, m in enumerate((60, 64, 67, 72, 76))]
# ---- effects
wn = lambda d, a, b: nm(F(nz(d), 'bandpass', a, b) * np.hanning(int(d * SR)))
def whoosh(t, g=.17): put(fx, wn(.3, 400, 2600), max(0, t - .14), g)
def pop(t, g=.24, f=520): q = T(.09); put(fx, nm(np.sin(2 * np.pi * f * q) * np.exp(-q * 40)), t, g)
def clink(t, g=.2, f=2350): q = T(.4); put(fx, nm(sum(np.sin(2 * np.pi * f * k * q) * np.exp(-q * (12 + 9 * i)) * z for i, (k, z) in enumerate(((1, 1), (2.76, .5), (5.4, .25))))), t, g)
def thud(t, g=.6, f=52): put(fx, boom(.9, f), t, g)
def shower(t, d, n, g=.10, lo=2100, hi=3600): [clink(t + d * u, g * R.uniform(.5, 1), R.uniform(lo, hi)) for u in np.sort(R.random(n))]
def gulp(t): put(fx, nm(np.sin(2 * np.pi * (190 * T(.16) - 380 * T(.16) ** 2)) * np.hanning(int(.16 * SR))), t, .3)
def growl(t, d=.9, g=.5): q = T(d); f = 62 + 26 * np.sin(2 * np.pi * 1.7 * q) + 14 * np.sin(2 * np.pi * 7 * q); x = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sign(np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)); put(fx, nm(F(x * (.55 + .45 * np.sin(2 * np.pi * (11 + 5 * q) * q)), 'lowpass', 700) * np.hanning(len(q)) ** .5), t, g)
def knock(t, g=.6): q = T(.16); put(fx, nm(np.sin(2 * np.pi * 165 * q) * np.exp(-q * 34) + .5 * F(nz(.16), 'lowpass', 1400) * np.exp(-q * 70)), t, g)
def stamp(t, g=.7): thud(t, g * .7, 62); knock(t, g * .6)
def crunch(t, g=.6): q = T(.35); k = (R.random(len(q)) < .012) * R.uniform(.3, 1, len(q)); put(fx, nm(F(fftconvolve(k, np.exp(-T(.01) * 500) * nz(.01), 'same'), 'bandpass', 700, 6000) * np.exp(-q * 7)), t, g)
def fire(t, d, g=.2): q = nz(d); k = (R.random(len(q)) < .0009) * R.uniform(.3, 1, len(q)); put(fx, nm(F(q, 'lowpass', 500) * .5 + F(fftconvolve(k, np.exp(-T(.02) * 300) * nz(.02), 'same'), 'highpass', 900) * 5), t, g, fi=.15, fo=.25)
VX = [subprocess.run(['ffmpeg', '-v', 'error', '-i', f"{os.environ.get('VO', '/tmp/vo')}/{k}.flac", '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout for k in ('L_11', 'S_3', 'G_11', 'L_21', 'S_11')]; VX = [nm(np.frombuffer(x, np.float32))[::-1] for x in VX]
def crowd(t, d, g=.22):       # many people at once: nobody can be understood
    b = np.zeros(int(d * SR));
    for i in range(11): x = VX[i % 5]; k = R.uniform(.85, 1.2); x = np.interp(np.arange(0, len(x), k), np.arange(len(x)), x); o = R.integers(0, max(1, len(x) - 10)); b += np.resize(np.roll(x, -o), len(b)) * R.uniform(.5, 1)
    put(fx, F(nm(b), 'bandpass', 220, 2600), t, g, fi=.15, fo=.2)
fire(e('A6'), e('A8') - e('A6'), .08); fire(e('A13'), e('A15') - e('A13'), .08)
put(fx, breath(.45), .02, .3); whoosh(.05); whoosh(e('A2')); stamp(w('rm01.0', 'ancient') + .12, .35); whoosh(e('A3')); pop(w('rm01.0', 'million') - .08); put(fx, load(S('paper2')), e('A3') + .1, .4); stamp(w('rm01.0', 'bread') - .05, .8); whoosh(e('A4'))
whoosh(e('A5') + .2); put(fx, load(S('paper1')), e('A5') + .65, .7); [put(fx, breath(.17), w('rm01.1', 'smells') + i * .2, .4) for i in (0, 1, 2)]; pop(e('A7') + .05, .15, 380); [put(fx, load(S('paper2')), e('A9') + 1.05 + i * .25, .35) for i in (0, 1)]; pop(e('A9') + 1.47); whoosh(w('rm01.3', 'green') - .1, .3); put(fx, load(S('paper2')), w('rm01.3', 'green'), .5)
growl(w('rm01.4', 'growls') - .05, 1.15, .75); whoosh(w('rm01.4', 'turns') - .05, .25); pop(w('rm01.4', 'turns') + .5, .16, 300); pop(w('rm01.4', 'turns') + .67, .16, 300); crunch(w('rm01.6', 'breaks') - .02, .7); whoosh(e('A15') + .2, .12)
H1, H2 = w('rm02.0', 'heavy'), w('rm02.0', 'very'); thud(H1 - .03, .95, 44); shower(H1, .3, 9, .1); thud(H2 + .1, .8, 40); shower(H2 + .1, .3, 9, .1); put(fx, wn(1.3, 2500, 7000), e('B2') + .1, .12); shower(e('B2') + .8, 2.1, 46, .13); pop(e('B4') + .1); a = w('rm02.1', 'eleven') - .1; [clink(a + i * .055, .09, 2000 + 70 * i) for i in range(17)]; stamp(w('rm02.1', 'eighty'), .6); put(fx, creak(.5, 120, 180), w('rm02.1', 'eighty') - .05, .25)
put(fx, creak(.7, 90, 150), e('B6') + .05, .25); put(fx, cloth(.5), e('B6') + .1, .3); clink(e('B8') + .12, .22); pop(w('rm02.2', 'forty')); put(fx, riser(1.2), w('rm02.2', 'twelve') - .8, .12, fo=.02); pop(w('rm02.2', 'twelve') + .5, .22, 660); stamp(w('rm02.3', 'one'), .6); pop(e('B12') + .25); [clink(e('B12') + .25 + i * .05, .08, 2300 + i * 90) for i in range(6)]
thud(e('B13') + .5, .4, 90); a = w('rm02.4', 'gold') + .05; clink(a, .34, 1900); clink(a + .12, .2, 2100); clink(a + .22, .12, 2200); [thud(e('B14') + .5 + i * .041, .13, 95) for i in range(26)]; pop(e('B15') + .45); [whoosh(e('B16') + .25 + i * .24, .1) for i in range(3)]; clink(e('B17') + .15, .16, 2600)
whoosh(e('C1')); q = T(1.0); put(fx, nm(F(nz(1.0), 'bandpass', 900, 2400) * np.linspace(.2, 1, len(q)) * np.exp(-np.maximum(0, q - .8) * 20)), e('C2') + .05, .2); put(fx, nm(F(nz(.9), 'bandpass', 300, 2600) * np.exp(-T(.9) * 4)), e('C3') + .02, .45); pop(w('rm03.0', 'toilet')); pop(w('rm03.0', 'kitchen'), .24, 420)
[clink(t, .1, f) for t, f in ((e('D1') + .2, 2900), (e('D1') + .9, 3200), (e('D1') + 1.3, 2700))]; [pop(e('D2') + .7 + i * .36, .25, 260 + i * 30) for i in range(3)]; a = w('rm03.1', 'mouse') - .2; clink(a, .32, 1300); whoosh(a + .1, .3); stamp(a + .2, .4); put(fx, nm(np.sin(2 * np.pi * (1700 + 500 * np.sin(T(.18) * 30)) * T(.18)) * np.hanning(int(.18 * SR))), a + .35, .14); put(fx, nm(F(np.sin(2 * np.pi * np.cumsum(170 + 90 * np.abs(np.sin(T(1.0) * 9))) / SR) * (.6 + .4 * np.sin(T(1.0) * 60)), 'lowpass', 900)), e('D4') + .05, .16)
crowd(e('F1'), e('F4') - e('F1'), .30); crowd(e('F6'), e('G1') - e('F6'), .26); stamp(w('rm03.2', 'forty'), .5); put(fx, load(S('door')), e('F1') + .25, .4); shower(w('rm03.2', 'want') - .1, .9, 22, .12); a = w('rm03.2', 'best') - .4; [pop(a + i * .18, .24, 480 + 90 * i) for i in range(3)]; put(fx, cloth(.5), e('F4') + .15, .4); [put(fx, tick(i % 2 == 0), w('rm03.4', 'eleven') - .1 + i * .25, .3) for i in range(6)]; pop(w('rm03.4', 'eleven') - .12); stamp(w('rm03.5', 'how') - .25, .6)
shower(w('rm04.0', 'not') - .15, .45, 14, .13); whoosh(e('G4'), .1); stamp(w('rm04.2', 'empty') - .04, .9); stamp(w('rm04.2', 'empty', 1) - .04, .9); put(fx, F(nz(e('G6') - e('G5')), 'bandpass', 250, 700), e('G5'), .05, fi=.5, fo=.4); put(fx, load(S('paper1')), e('G7') + .02, .6); [pop(e('G7') + .1 + i * .07, .14, 420 + i * 60) for i in range(6)]; a = w('rm04.3', 'had') - .0; [stamp(a + i * .2, .75) for i in range(6)]; thud(w('rm04.3', 'one') - .1, .9, 42); stamp(w('rm04.4', 'nero') - .05, .9)
fire(e('G11'), e('G12') - e('G11'), .5); put(fx, wn(1.0, 200, 1200), e('G11') + .2, .3); [clink(e('G12') + .1 + i * .18, .1, 2600 + i * 200) for i in range(5)]; put(fx, cloth(.3), e('G13') + .25, .4); [put(fx, wn(.05, 700, 2600), e('G13') + .65 + i * .07, .07) for i in range(11)]; put(fx, load(S('paper1')), e('G14') + .05, .8); gulp(w('rm04.5', 'you') + .25)
put(fx, creak(.8, 100, 160), e('I1') + .02, .3); put(fx, wn(1.6, 3000, 8000), e('I1') + .2, .08); clink(e('I5') + .35, .34, 1500); clink(e('I5') + .38, .2, 2300); pop(w('rm05.1', 'leave')); thud(w('rm05.1', 'dead') + .0, .95, 50); a = e('I7'); [put(fx, step(), a + i * .35, .4) for i in range(4)]; clink(a + 1.0, .2, 3100)
def clap(t, g): q = T(.09); put(fx, nm(F(nz(.09), 'bandpass', 900, 3800) * np.exp(-q * 60)), t, g, R.uniform(-.5, .5))
[clap(t, .55) for t in np.arange(e('I8') + .06, e('I9') - .1, .2416)]; [clap(t, R.uniform(.05, .14)) for t in np.sort(R.uniform(e('I8'), ST + .2, 90))]; whoosh(w('rm05.3', 'and') - .02, .3); put(fx, cloth(.3), w('rm05.4', 'gives'), .35); put(fx, load(S('paper1')), e('I14') + .05, .9); thud(w('rm05.4', 'your') - .1, .7, 44); put(fx, boom(1.8, 38), e('I15'), .7); [whoosh(w('rm05.5', 'emperor') - .45 + i * .1, .16) for i in range(3)]; clink(w('rm05.5', 'emperor') + .1, .2); put(fx, load(S('paper2')), e('I17') + .1, .4); pop(w('rm05.5', 'missing')); put(fx, cloth(.35), e('I18') + .15, .3); [put(fx, heart(), t, .5) for t in np.arange(w('rm05.6', 'friend') + .5, e('J1') - .3, .8)]
[put(fx, step(), t, .55, .2 * (-1) ** i) for i, t in enumerate(np.arange(e('J1') + .05, e('J2'), .209))]; put(fx, creak(.6, 90, 150), e('J2') + .2, .25); shower(e('J2') + .2, 1.0, 12, .09); put(fx, cloth(.5), w('rm06.0', 'and'), .35); [knock(e('J4') + .16 + i * .314, .75) for i in range(5)]; [knock(e('J5') + .08 + i * .075, .4) for i in range(13)]; put(fx, creak(.3, 260, 330), e('J6') + .0, .2); thud(e('J6') + 1.55, .7, 80); knock(e('J6') + 1.55, .8)
fire(e('J7'), e('J8') - e('J7'), .25); [put(fx, step(), t, .42, R.uniform(-.5, .5)) for t in np.arange(e('J7'), e('J9'), .17)]; put(fx, F(nz(e('J10') - e('J9')), 'bandpass', 3000, 7000), e('J9'), .07); [put(fx, heart(), t, .5) for t in np.arange(e('J9') + .1, e('J10'), .7)]; pop(w('rm06.3', 'one')); put(fx, creak(.5, 200, 300), w('rm06.4', 'opens') - .1, .3); whoosh(e('J12') + .9, .2); a = w('rm06.5', 'into') + .2; put(fx, nm(F(nz(.6), 'lowpass', 900) * np.exp(-T(.6) * 7)), a, .8)
[knock(t, .35) for t in (e('J13') + .1, e('J13') + .35)]; thud(KI, 1.0, 46); put(fx, load(S('door')), KI - .05, .9); crunch(KI, .7); [put(fx, step(), t, .45, .4) for t in np.arange(KI + .25, e('J15') + 1.8, .33)]; fire(KI, e('K1') - KI, .09); [put(fx, heart(), t, .45) for t in np.arange(e('J15') + .1, e('J16') + .3, .74)]; gulp(e('J15') + 1.3)
put(fx, nm(F(nz(.8), 'bandpass', 300, 2600) * np.exp(-T(.8) * 4)), e('K1') + .02, .35); shower(e('K2') + .1, 1.1, 36, .12); pop(e('K2') + .12); pop(w('rm07.0', 'gold') - .25); put(fx, nm(np.sin(2 * np.pi * (1700 + 500 * np.sin(T(.16) * 30)) * T(.16)) * np.hanning(int(.16 * SR))), w('rm07.0', 'mouse') - .05, .14); pop(w('rm07.0', 'mouse') - .1); [put(fx, nm(F(nz(.35), 'bandpass', 1500, 6000) * np.exp(-T(.35) * 9)), e('K4') + .5 + i * .28, .16) for i in range(4)]; fire(e('K4'), e('K5') - e('K4'), .3); thud(e('K5') + .05, .4, 90); clink(e('K5') + .05, .2, 1500); clink(w('rm07.1', 'smaller'), .22, 2400); stamp(w('rm07.1', 'smaller') - .05, .5); pop(e('K6') + .1); stamp(w('rm07.1', 'less') + .25, .5); pop(e('K7') + .45)
put(fx, cloth(.4), e('K8') + .3, .35); [put(fx, wn(.05, 700, 2600), e('K8') + .7 + i * .07, .06) for i in range(13)]; growl(w('rm07.2', 'growls') - .05, 1.1, .75); whoosh(w('rm07.2', 'turns') + .05, .25); crunch(w('rm07.3', 'breaks') - .02, .7); whoosh(e('K11') + .2, .1); pop(w('rm07.4', 'million') - .25); stamp(w('rm07.4', 'not') - .02, .5); pop(e('K13') + .25); pop(w('rm07.4', 'and') + .25)
put(fx, breath(.5), e('K14') + .38, .45); put(fx, cloth(.4), e('K14') + .3, .35); [put(fx, wn(.3, 1500, 6000), t, .16) for t in (e('K15') + .36, w('rm07.5', 'no', 1) + .32)]; shower(w('rm07.5', 'heavy') - .3, .8, 9, .13, 1500, 2400); shower(e('K17') + .05, 2.3, 70, .13, 1400, 2600); pop(e('K17') + .1); clink(w('rm07.7', 'change') + .0, .24, 1900); clink(END - 1.9, .14, 2500)
# ---- voice, room, balance
V_ = sf.read(f'{W}/voice.wav')[0].astype(np.float32); V_ = np.pad(V_, (0, max(0, N - len(V_))))[:N]; n_ = int(1.6 * SR); z = int(END * SR); mus[z - n_:z] *= np.linspace(1, 0, n_)[:, None]; mus[z:] = 0; fx[z:] = 0
ir = np.stack([F(nz(1.3), 'lowpass', 2800) * np.exp(-T(1.3) * 4.6) for _i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mus, fx = wet(mus, .28), wet(fx, .14); q = V_[np.abs(V_) > .02]; vr = np.sqrt((q ** 2).mean()); MV, FV = float(os.environ.get('MUSV', '-28')), float(os.environ.get('FXV', '.30'))
h = SR // 20; lv = np.sqrt((mus[:len(mus) // h * h].mean(1).reshape(-1, h) ** 2).mean(1)); lo = np.array([np.sqrt((lv[max(0, i - 30):i + 31] ** 2).mean()) for i in range(len(lv))]); g = np.clip(np.median(lo) / np.maximum(lo, 1e-5), .55, 1.9) ** .8; g = np.interp(np.arange(N), np.arange(len(g)) * h, g); mus *= g[:, None]; mus *= vr * 10 ** (MV / 20) / np.sqrt((mus ** 2).mean()); fx *= FV * vr * 2.2 / np.percentile(np.abs(fx), 99.9)
env = np.clip(F((np.abs(V_) > .02).astype(float), 'lowpass', 2.5), 0, 1); mus *= (1.55 - .62 * env)[:, None]; fx *= (1.0 - .45 * env)[:, None]; fx = np.tanh(fx / .5) * .5
o = (V_[:, None] + mus + fx)[:z]; sf.write(f'{W}/_mix.wav', o * .8 / max(1, np.abs(o).max()), SR, subtype='FLOAT'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/_mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', f'{W}/mix.wav'], check=True)
print('voice over music %.1f, over effects %.1f' % tuple(np.median([20 * np.log10(np.sqrt((V_[int(a * SR):int(b * SR)] ** 2).mean()) / np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean() + 1e-12)) for _s, a, b in pl['who']]) for x in (mus, fx))); bed = (mus + fx)[:z]; rm = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); D = []
for s, a, b in pl['who']: i, j = int(a * SR), int(b * SR); D.append(rm(V_[i:j]) - rm(bed[i:j]))
print('voice over bed: median %.1f dB, lowest' % np.median(D), sorted(round(float(x), 1) for x in D)[:8]); mb = [rm(mus[int(i * .25 * SR):int((i + 1) * .25 * SR)]) for i in range(int(END * 4) - 7)]; print('music per quarter second: median %.1f, quietest %.1f at %.2f s' % (np.median(mb), min(mb), .25 * int(np.argmin(mb))))
