"""Sound of the whole spy film. python3 mix2.py WORK (needs WORK/voice.wav = opening voice) -> WORK/full_voice.wav, mix.wav. The opening part is mix.py, unchanged."""
import os, sys, json, numpy as np, soundfile as sf, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import film2
W = sys.argv[1]; TL, LN, parts, END = film2.build(True); SR = 48000
src = open(f'{H}/mix.py').read(); src = src[:src.index('# ---- one room around')].replace("W, END = sys.argv[1], float(sys.argv[2])", "pass"); exec(compile(src, 'mix', 'exec'))
# ---- voice: opening + narrator + mother at the same loudness
op = sf.read(f'{W}/voice.wav')[0].astype(np.float32); V_ = np.zeros(N, np.float32); k = int(36.2 * SR); V_[:min(k, len(op))] = op[:k]; rms = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); n0 = rms(op)
nar, mom = rms(np.concatenate([q for _, q, m in parts if not m])), rms(np.concatenate([q for _, q, m in parts if m])); wetm = np.exp(-np.arange(int(.5 * SR)) / SR * 9) * R.standard_normal(int(.5 * SR)); wetm /= np.sqrt((wetm ** 2).sum())
for t, q, m in parts:
    q = q * (n0 / (mom if m else nar)) * (1.02 if m else 1)
    if m: q = np.pad(q, (0, int(.5 * SR))); q = q + .10 * fftconvolve(q, wetm)[:len(q)].astype(np.float32)       # she is on a platform
    i = int(t * SR); q = q[:N - i]; V_[i:i + len(q)] += q
sf.write(f'{W}/full_voice.wav', V_, SR)
at = {s: a for a, s in TL}; S_ = [s for _, s in TL]; en = {s: b for (a, s), (b, _) in zip(TL, TL[1:] + [(END, '')])}; L = {(c, i): (a, b) for c, i, a, b, _, _ in LN}
def word(c, i, w, n=0): return [u for v, u in next(l for l in LN if l[0] == c and l[1] == i)[5] if v == w][n]
A = lambda s, o=0: at[s] + o
def strings(ms, a, b, g=.34, cut=650, fi=.8, fo=1.0): put(mus, pad(ms, b - a, cut), a, g, fi=fi, fo=fo)
def keys(t, *ns, g=.40, gap=.62):
    for i, m in enumerate(ns):
        if m: put(mus, piano(m), t + i * gap, g, .12 * (-1) ** i, fo=.5)
def groove(a, b, roots, B=.305, g=.40, bar=8, pat=(0, 12, 7, 12, 3, 12, 7, 12), grow=.3, kick=0):
    n = int((b - a) / B)
    for i in range(n): r = roots[(i // bar) % len(roots)]; u = i / max(1, n); put(mus, low(r + pat[i % len(pat)], .42), a + i * B, (g if i % 4 == 0 else g * .64) * (1 + grow * u), .25 * (-1) ** i); (put(mus, boom(.35, 48), a + i * B, kick * (1 + grow * u)) if kick and i % 4 == 0 else None)
def clock(a, b, B=.5, g=.15):
    for i, t in enumerate(np.arange(a, b, B)): put(mus, tick(i % 2 == 0), t, g, .2 * (-1) ** i)
def room(a, b, f=420, g=.05): put(fx, F(nz(b - a), 'lowpass', f), a, g / 3, fi=.15, fo=.2)
def rain_(a, b, g=.34, k='rain', lp=None, s=0): x = load(S(k), b - a, s); put(fx, F(x, 'lowpass', lp) if lp else x, a, g, fi=.08, fo=.15)
def hum(a, b, f=52, g=.10): t = T(b - a); put(fx, nm(sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3, 5)) * (1 + .15 * np.sin(2 * np.pi * 7 * t)) + .4 * F(nz(b - a), 'lowpass', 300)), a, g, fi=.25, fo=.35)
def clink(t, g=.2, f=2350): q = T(.35); put(fx, nm(sum(np.sin(2 * np.pi * f * k * q) * np.exp(-q * (14 + 9 * i)) * w for i, (k, w) in enumerate(((1, 1), (2.76, .5), (5.4, .25))))), t, g)
def beep(t, g=.2, f=1320): q = T(.16); put(fx, np.sin(2 * np.pi * f * q) * np.exp(-q * 26), t, g)
def whoosh(t, g=.16): x = F(nz(.3), 'bandpass', 400, 2600) * np.hanning(int(.3 * SR)); put(fx, nm(x), t - .14, g)
def pen(a, b, g=.16): q = T(b - a); put(fx, nm(F(nz(b - a), 'bandpass', 1800, 6500)) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 4.3 * q))), a, g)
def steps(ts, g=.5, pan=0.): [put(fx, step(), t, g, pan) for t in ts]
def paper(t, g=.7, k=1): put(fx, load(S(f'paper{k}')), t, g)
def engine(a, b, g=.2, up=0): q = T(b - a); f = 38 + up * q; put(fx, nm(F(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + .3 * nz(b - a), 'lowpass', 240)), a, g, fi=.15, fo=.4)
# ================= 2 breakfast: too quiet, one clock
a, b = A('B1'), A('C1'); room(a, b); clink(a + .5); clink(a + 1.7, .14, 2900); clink(a + 3.1, .12, 2100); clock(a, A('B6'), 1.0, .17); strings((26, 38), a, A('B5'), .24, 300); keys(a + .2, 62, 0, 65, 0, 69, 0, 0, 68, g=.24, gap=.6)
whoosh(A('B3')); whoosh(A('B4')); [beep(t, .08, 2100) for t in (A('B3', .15), A('B4', .15))]; put(fx, boom(1.2, 46), A('B5'), .5); beep(A('B5', .25)); beep(A('B5', .55)); strings((26, 33, 38), A('B5'), A('B7'), .36, 420, .3, .3); put(mus, riser(1.6), A('B6', (en['B6'] - at['B6']) * .56) - 1.6, .10, fo=.01)
t = A('B6', (en['B6'] - at['B6']) * .56); put(fx, boom(2.2, 38), t, .95); put(fx, heart(), t + .9, .5); put(fx, heart(), t + 1.75, .4); put(fx, F(nz(.9), 'bandpass', 300, 1800) * np.linspace(0, 1, int(.9 * SR)) ** 2 * .3, A('B7', .7), .3); clink(A('B7', 1.5), .16); put(fx, heart(), A('B8', .1), .45); put(fx, breath(.9), A('B8', .3), .28); keys(A('B7', .2), 57, 0, 56, g=.26)
# ================= 3 school: light and careful
a, b = A('C1'), A('D1'); groove(a, A('C6'), (38, 34, 41, 36), .36, .30); strings((50, 57, 65), a, A('C3'), .17, 1100); strings((46, 53, 62), A('C3'), A('C6'), .18, 1100); room(a, A('C5'), 700, .07); pen(A('C2', 1.55), A('C2', 2.3)); paper(A('C2', 2.9), .35, 2); put(fx, boom(.8, 60), A('C2', 2.9), .35); steps(np.arange(A('C3', .15), en['C3'], .46), .45, .2); put(fx, load(S('door')), A('C3') - .05, .30, .5)
put(fx, breath(1.3), A('C4', .5), .26); put(fx, step(), A('C4', 1.35), .4); d = (en['C5'] - at['C5']) * .35; pen(A('C5', d), A('C5', d + 1.5), .2); [put(fx, boom(.5, 62), A('C5', .2 + i * .0), .25) for i in (0,)]
t = A('C6', (en['C6'] - at['C6']) * .55); strings((26, 32, 38), A('C6'), A('D1', .3), .36, 380, .5, .4); put(fx, boom(1.9, 40), t, .75); keys(t + .05, 56, 57, g=.3, gap=.9)
# ================= 4 father: a chase, then four empty hours
a = A('D1'); pen(a + .15, a + .85); pen(a + 1.0, a + 1.9); paper(a, .5); put(fx, boom(1.2, 48), a, .5); groove(a + .05, A('D5'), (26, 26, 34, 31), .305, .42, kick=.16); strings((38, 45, 53), A('D2'), A('D4'), .24, 800); whoosh(A('D2', 2.3)); steps((A('D2', .3), A('D2', .85), A('D2', 1.4)), .35, -.2); put(fx, load(S('door')), A('D2', 2.35), .22)
[clink(A('D3', 1.55 + i * .09), .13, 3300 + 500 * i) for i in range(4)]; rain_(A('D4'), A('D9'), .36); engine(A('D4'), A('D5', .2), .34, 14); steps((A('D4', .3), A('D4', .75), A('D4', 1.2), A('D4', 1.65), A('D4', 2.1)), .5, -.3); strings((26, 38, 45, 53), A('D4'), A('D6'), .36, 700, .3, .5); engine(A('D5'), A('D8'), .18); engine(A('D6'), A('D6', (en['D6'] - at['D6']) * .7), .2)
t = A('D6', (en['D6'] - at['D6']) * .7); put(fx, load(S('door'))[:int(.25 * SR)], t, .3); put(fx, boom(1.6, 40), t, .6); strings((26, 33), t, A('D9', .2), .40, 260, .3, .4); clock(A('D7'), A('D9'), .5, .26); put(mus, riser(1.6), A('D9') - 1.6, .09, fo=.01); pen(A('D9', .9), A('D9', 1.5), .22); pen(A('D9', 1.55), A('D9', 2.3), .28); put(fx, boom(2.0, 38), A('D9', 1.6), .8); strings((26, 32), A('D9', .9), A('E1', .4), .32, 420, .3, .6)
# ================= 5 mother: forty minutes, then the attic
a = A('E1'); clock(a + .2, A('E5'), .25, .17); groove(a + .1, A('E5'), (38, 38, 34, 36), .25, .34, grow=.6); steps(np.arange(a + .2, en['E1'], .52), .34, .2); put(fx, load(S('door')), A('E1', 3.5), .30, .4)
for s, n in (('E2', 2), ('E3', 3)): [put(fx, creak(.3, 240, 300) if s == 'E2' else load(S('paper2')), A(s, .15 + i * .42), .3 if s == 'E2' else .5) for i in range(n)]; whoosh(A(s))
whoosh(A('E4')); put(fx, step(), A('E4', .8), .4); put(fx, step(), A('E4', 1.7), .4); put(mus, riser(1.1), A('E5') - 1.1, .13, fo=.01); strings((26, 33), A('E5'), A('E8'), .40, 300, .4, .4); put(fx, creak(1.2, 150, 210), A('E5', (en['E5'] - at['E5']) * .45), .42); put(fx, boom(1.6, 42), A('E5', (en['E5'] - at['E5']) * .45 + .9), .5); steps((A('E6', .3), A('E6', .95), A('E6', 1.55)), .5); put(fx, creak(.5), A('E6', 1.0), .25); paper(A('E7', .1), .5)
strings((34, 41, 50), A('E8'), A('E9'), .28, 800, .5, .5); strings((31, 38, 46), A('E9'), A('E10'), .28, 800, .3, .5); strings((26, 38, 41, 50), A('E10'), A('E11'), .34, 800, .3, .5); keys(A('E8', .1), 74, 69, 65, 62, g=.34, gap=.72); keys(A('E9', .2), 70, 67, 62, g=.34, gap=.72); paper(A('E8'), .6); paper(A('E9', .05), .5, 2); paper(A('E10', .05), .7); keys(A('E10', .6), 69, 0, 65, g=.32, gap=.7)
t = word('spy05', 6, 'grey') - .1; put(fx, boom(2.2, 38), t, .9); strings((26, 27, 33), t, A('F1'), .40, 420, .2, .5); put(fx, heart(), A('E11', .4), .55); put(fx, heart(), A('E11', 1.25), .55); put(fx, breath(.9), A('E11', .5), .3); rain_(A('E12'), A('F1'), .4); put(fx, boom(1.6, 44), A('E12'), .7)
# ================= 6 third night
a = A('F1'); beep(a + .5); beep(a + .8, .24); rain_(a, A('F2'), .15, 'rainwin', 1500); strings((26, 33), a, A('F4'), .42, 300, .5, .4); put(fx, boom(1.3, 44), a + .5, .5); [put(fx, heart(), t, .42) for t in np.arange(a + 1.3, A('F2'), .9)]
t = A('F2', (en['F2'] - at['F2']) * .48); put(mus, riser(1.2), t - 1.2, .1, fo=.01); put(fx, boom(2.0, 40), t, .85); rain_(A('F3'), A('F4'), .5); steps(np.arange(A('F3', .1), en['F3'], .48), .75); steps(np.arange(A('F3', .2), en['F3'], .5), .4, .4); groove(A('F3'), A('F6', .2), (26, 27, 26, 31), .305, .44, kick=.22)
rain_(A('F4'), A('G1'), .18, 'rainwin', 1700); [put(fx, tick(0), A('F5', .2 + i * .14), .22) for i in range(11)]; beep(A('F5', 1.5), .22, 990); strings((34, 41, 50), A('F4'), A('F6'), .32, 800, .3, .4); strings((26, 38, 45, 53), A('F6'), A('G1', .3), .44, 800, .2, .9); put(fx, cloth(.5), A('F6', .6), .4); put(fx, creak(.4, 260, 320), A('F6', .3), .22); t = A('F6', (en['F6'] - at['F6']) * .62); put(fx, cloth(.5), t, .5); put(fx, step(), t + .8, .6); put(mus, riser(1.2), en['F6'] - 1.2, .1, fo=.01)
# ================= 7 the station: rain, almost no music, then the truth
a = A('G1'); rain_(a, A('G6'), .30); rain_(A('G6'), A('G8'), .5, s=3); put(fx, boom(2.4, 36), a, .8); hum(a, A('G6'), 50, .06); strings((26,), a, A('G4'), .26, 200, .8, .4); t = L['spy07', 1][0]; put(fx, creak(.5, 180, 230), t + .55, .24); keys(t + .1, 62, g=.3)
t = word('spy07', 3, 'magpie') - .05; put(fx, boom(1.8, 40), t, .7); put(fx, heart(), t + .9, .45); put(fx, heart(), t + 1.8, .45); strings((26, 27, 38), A('G4'), A('G5'), .34, 420, .4, .4); strings((34, 41, 50, 57), A('G5'), A('G6'), .30, 900, .4, .4); keys(L['spy07', 4][1] - .1, 69, 74, g=.34, gap=.35)
groove(A('G6'), A('G9'), (26, 34, 31, 33), .305, .44, kick=.18); strings((38, 45, 53), A('G6'), A('G7'), .30, 800, .2, .3); strings((34, 41, 50, 58), A('G7'), A('G8'), .34, 900, .2, .3); strings((31, 38, 46, 55), A('G8'), A('G9'), .28, 800, .2, .3); steps(np.arange(A('G6', .1), en['G6'], .5), .5); steps(np.arange(A('G7', .05), en['G7'], .33), .55); put(fx, cloth(.5), A('G7', .2), .3)
[paper(A('G8', .1 + i * .6), .5, 1 + i % 2) for i in range(int((en['G8'] - at['G8']) / .6))]; t = A('G9', .8); put(fx, boom(1.6, 44), t, 1.); put(fx, step(), t, .9); rain_(A('G9'), A('G12'), .16, 'rainwin', 1600); strings((34, 41, 50, 57), A('G11'), A('G10', .3), .30, 850, .5, .5); keys(A('G11', .3), 74, 0, 69, 0, 65, g=.28, gap=.6); keys(A('G10', .2), 62, 65, 69, g=.34, gap=.7)
rain_(A('G12'), A('G14'), .34); strings((29, 41, 48, 57), A('G12'), A('G13'), .36, 850, .6, .5); strings((34, 46, 53, 62), A('G13'), A('G14'), .42, 950, .4, .7); keys(A('G12', .2), 69, 72, 77, g=.36, gap=.75); keys(A('G13', .2), 74, 70, 65, 62, g=.38, gap=.8)
rain_(A('G14'), A('G18'), .30, s=2); strings((26, 27, 33), A('G14'), A('G16'), .44, 300, .5, .5); steps(np.arange(A('G14', .2), en['G14'], .56), .8); [put(fx, heart(), t, .42) for t in np.arange(A('G14', 1.2), A('G15'), .92)]; paper(A('G15', .45), .8); paper(A('G15', 1.1), .5, 2)
strings((26, 38, 45), A('G16'), A('G17'), .30, 600, .6, .3); strings((34, 41, 50, 53), A('G17'), A('G18'), .36, 800, .3, .2); groove(A('G16', 1.5), A('G18'), (26, 34), .305, .26, grow=1.2); put(mus, riser(1.5), A('G18', .45) - 1.5, .12, fo=.01)
t = A('G18', .45); put(fx, boom(2.6, 36), t, 1.1); put(fx, load(S('door'))[:int(.3 * SR)], t, .35); rain_(A('G18'), A('H1'), .46, s=1); engine(t, A('G20'), .30); strings((26, 38, 45, 53), t, A('G21'), .46, 800, .05, .4); put(fx, boom(1.4, 46), A('G19'), .6); strings((34, 41, 50), A('G21'), A('G20'), .36, 700, .2, .4); strings((29, 41, 48, 57), A('G20'), A('H1', .4), .42, 900, .4, 1.2); steps(np.arange(A('G20', .15), en['G20'], .52), .5); keys(A('G20', .3), 69, 72, 77, g=.36, gap=.8)
# ================= 8 the same night again, warm this time
a = A('H1'); rain_(a, A('H5'), .17, 'rainwin', 1600); room(a, A('H7'), 400, .05)
CH = (('H1', (38, 45, 53), (62, 0, 65, 0, 69)), ('H2', (34, 46, 53), (70, 0, 69, 0, 65)), ('H3', (29, 41, 48, 57), (69, 0, 72, 0, 77, 0)), ('H4', (36, 48, 55, 64), (76, 0, 72, 0, 67)), ('H5', (34, 46, 53, 62), (74, 0, 70, 0, 65)), ('H6', (31, 43, 50, 58), (70, 0, 67)), ('H7', (33, 45, 52, 61), (69, 0, 73, 0)), ('H8', (38, 45, 54, 62), (74, 0, 78, 0, 81, 0, 0, 74)))
for i, (s, c, k_) in enumerate(CH): strings(c, A(s), en[s] + (.5 if s != 'H8' else -.1), .28 + .028 * i, 750 + 60 * i, .5, .9 if s != 'H8' else 1.6); keys(A(s, .15), *k_, g=.38 + .01 * i, gap=.5)
put(fx, creak(.4, 300, 360), A('H2', 1.4), .22); clink(A('H3', 2.6), .1, 2100); put(fx, nm(F(nz(3.4), 'bandpass', 500, 2400)) * (.5 + .5 * np.sin(2 * np.pi * .7 * T(3.4))) ** 2, A('H4', .3), .14); rain_(A('H5'), A('H6'), .36); engine(A('H5'), A('H5', 2.0), .08); put(fx, load(S('door'))[:int(.15 * SR)], A('H5', (en['H5'] - at['H5']) * .66), .22); rain_(A('H6'), A('H7', .2), .16, 'rainwin', 1600); clink(A('H7', .6), .12); clink(A('H8', .4), .10, 2800); put(mus, low(26, 2.0), A('H8', 2.0), .5); put(mus, pad((26, 38), END - A('H8', 2.0) - .1, 300), A('H8', 2.0), .30, fi=.6, fo=1.5)
tail = src = open(f'{H}/mix.py').read(); tail = tail[tail.index('# ---- one room around'):].replace('/voice.wav', '/full_voice.wav'); tail = tail[:tail.index("print('bed level")]
exec(compile(tail, 'mix tail', 'exec'))
print('END', END)
