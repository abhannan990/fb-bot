"""Sound of the spy opening: our own music (clock, low strings, piano) + effects on every cut. python3 wj/spy/mix.py WORK END -> WORK/mix.wav (needs WORK/voice.wav from longday/master.py)"""
import os, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
W, END = sys.argv[1], float(sys.argv[2]); H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; R = np.random.default_rng(7); N = int((END + .5) * SR)
mus, fx = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); T = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: R.standard_normal(int(d * SR)); nm = lambda x: x / (np.abs(x).max() or 1)
F = lambda x, k, *f: sosfilt(butter(2, f if len(f) > 1 else f[0], k, fs=SR, output='sos'), x, axis=0)
def load(p, d=None, s=0): a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); a = a / np.abs(a).max(); return a if d is None else np.tile(a, (int(d * SR) // len(a) + 2, 1))[int(s * SR):][:int(d * SR)]
def put(b, a, t, g=1., pan=0., fi=.003, fo=.03):
    a = np.stack([a * (1 - max(0, pan)), a * (1 + min(0, pan))], 1) if a.ndim == 1 else a; i = int(t * SR); a = a[:max(0, N - i)].copy(); n = len(a)
    if n < 10: return
    x, y = max(1, min(n // 2, int(fi * SR))), max(1, min(n // 2, int(fo * SR))); a[:x] *= np.linspace(0, 1, x)[:, None]; a[-y:] *= np.linspace(1, 0, y)[:, None]; b[i:i + n] += a * g
S = lambda p: f'{H}/snd/{p}.ogg'; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- instruments
def pad(ms, d, cut=700):                # slow low strings: detuned saws, soft filter
    t = T(d); o = np.zeros((len(t), 2))
    for m in ms:
        for k in range(6): f = hz(m) * (1 + (k - 2.5) * .0016); p = (f * t + .0011 * f / 5 * np.sin(2 * np.pi * (4.6 + .2 * k) * t + k) + R.random()) % 1; o[:, k % 2] += 2 * p - 1
    return nm(F(F(o, 'lowpass', cut), 'highpass', 45))
def low(m, d): t = T(d); f = hz(m); return nm(F(sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 for k in (1, 2, 3, 4)) * np.exp(-t * 7), 'lowpass', 900))           # plucked low string
def piano(m, d=3.5): t = T(d); f = hz(m); return nm(sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t) / k ** 1.5 * np.exp(-t * (1.1 + .55 * k)) for k in range(1, 9)) + .12 * F(nz(d), 'lowpass', 1800) * np.exp(-t * 60))
def boom(d=2.2, f=44): t = T(d); return nm(np.sin(2 * np.pi * (f * t + 2.4 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.3) + F(nz(d), 'lowpass', 220) * np.exp(-t * 9) * 1.1)
def tick(hi): t = T(.07); return nm(F(nz(.07), 'bandpass', *((2600, 6200) if hi else (1500, 3600))) * np.exp(-t * 130) + .5 * np.sin(2 * np.pi * (1750 if hi else 1240) * t) * np.exp(-t * 110))
def step(g=1): d = .3; t = T(d); return nm(F(nz(d), 'lowpass', 190) * np.exp(-t * 22) + .25 * F(nz(d), 'bandpass', 500, 1600) * np.exp(-t * 70)) * g
def creak(d, a=210, b=330):             # wood against wood: a train of tiny knocks whose speed bends
    t = T(d); u = t / d; r = 34 + 46 * np.sin(np.pi * u) + 9 * np.sin(2 * np.pi * 3.1 * t); ph = np.cumsum(r) / SR; k = np.diff(np.floor(ph), prepend=0) * R.uniform(.5, 1, len(t)); q = T(.05); f = (a + b) / 2; return nm(fftconvolve(k, np.exp(-q * 110) * (np.sin(2 * np.pi * f * 2.1 * q) + .6 * np.sin(2 * np.pi * f * 4.3 * q) + .3 * np.sin(2 * np.pi * f * 7.7 * q)))[:len(t)] * np.sin(np.pi * u) ** .6)
def cloth(d=.5): t = T(d); return nm(F(nz(d), 'bandpass', 500, 4200) * np.sin(np.pi * t / d) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 13 * t)))
def breath(d): t = T(d); return nm(F(nz(d), 'bandpass', 350, 1500) * np.sin(np.pi * t / d) ** 1.6)
def riser(d): t = T(d); u = t / d; return nm(F(nz(d), 'bandpass', 400, 3800) * u ** 3 + .5 * np.sin(2 * np.pi * (70 * t + 60 * t * t / d)) * u ** 2)
def heart(): t = T(.5); b = lambda s: np.where(t > s, np.sin(2 * np.pi * 48 * (t - s)) * np.exp(-np.maximum(0, t - s) * 20), 0); return nm(b(0) + .7 * b(.2))
# ---- music, D minor
put(mus, pad((26, 38, 45), 13.4, 420), 0, .42, fi=.8, fo=1.2); put(mus, pad((62, 65), 6.0, 900), 7.6, .11, fi=3.5, fo=1.6)
for i, t in enumerate(np.arange(0, 11.2, .5)): put(mus, tick(i % 2 == 0), t + .09, .30 + .016 * i, .15 if i % 2 else -.15)          # the clock of the nine seconds
for i, t in enumerate(np.arange(4.55, 11.3, .5)): put(mus, low(26 if i % 8 < 6 else 29, .5), t, .30 + .02 * i)
put(mus, pad((26, 33), 3.0, 260), 12.0, .5, fi=.8, fo=.5)
put(mus, pad((34, 41, 50), 3.2, 620), 15.25, .36, fi=.5, fo=.6); put(mus, pad((31, 38, 46), 2.9, 620), 18.3, .36, fi=.4, fo=.5); put(mus, pad((26, 38, 45, 53), 4.9, 700), 20.95, .44, fi=.5, fo=.4); put(mus, pad((34, 46, 53), 2.0, 900), 25.5, .5, fi=.3, fo=.5)
B = .305
for i in range(int((27.3 - 15.25) / B)): t = 15.25 + i * B; r = 34 if t < 18.3 else 31 if t < 20.95 else 26 if t < 25.5 else 34; put(mus, low(r + (0, 12, 7, 12, 3, 12, 7, 12)[i % 8] - (0 if r < 30 else 0), .4), t, (.46 if i % 4 == 0 else .3) * (1 + .25 * (t > 20.9)), .25 * (-1) ** i)
put(mus, pad((26, 33), 3.6, 300), 27.35, .44, fi=.3, fo=.4); put(mus, riser(1.15), 29.65, .16, fo=.01)
for t, m in ((31.62, 74), (32.30, 69), (33.02, 65), (33.80, 62), (34.75, 57)): put(mus, piano(m), t, .42, fo=.5); 
put(mus, pad((38, 45, 53), 4.9, 620), 31.55, .30, fi=.9, fo=1.4); put(mus, pad((26, 27), 2.0, 260), 34.2, .42, fi=1.0, fo=.5)
# ---- effects
put(fx, F(load(S('rainwin'), 21.2), 'lowpass', 1500), 0, .17, fi=.05, fo=.3); put(fx, load(S('rain'), 6.5), 20.95, .5, fi=.06, fo=.12); put(fx, F(load(S('rainwin'), 4.3, 3), 'lowpass', 1500), 27.35, .17, fi=.05, fo=.15)
put(fx, creak(.5), .25, .14, .2); [put(fx, step(), t, g, .2) for t, g in ((.1, .35), (.85, .4))]; put(fx, boom(1.4), 1.6, .35)
put(fx, cloth(.55), 4.5, .5); put(fx, step(), 4.95, .6); put(fx, F(nz(.5), 'bandpass', 700, 3000) * np.hanning(int(.5 * SR)) * .5, 5.15, .4)
t = T(.16); put(fx, np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 26), 6.22, .22); put(fx, load(S('paper1')), 7.10, .8); put(fx, load(S('paper2')), 7.3, .5)
put(fx, breath(1.1), 8.45, .38); put(fx, cloth(.4), 8.25, .25)
for t, g in ((8.9, .3), (9.66, .55), (10.08, .6), (10.5, .7), (10.95, .95)): put(fx, step(), t, g, -.3)
put(fx, creak(.45, 170, 240), 10.02, .22, -.3); put(fx, creak(.85), 11.33, .34, -.25); [put(fx, heart(), t, .5) for t in (11.9, 12.75, 13.6)]
put(fx, creak(.5, 260, 300), 14.55, .22, -.2); put(fx, load(S('door')), 15.03, .9, -.15); put(fx, boom(1.2, 50), 15.08, .4)
[put(fx, load(S('paper2' if i % 2 else 'paper1')), 15.3 + i * .3, .6, .3 * (i - 1)) for i in range(3)]; put(fx, boom(.9, 58), 17.62, .25)
PASS = [float(x) for x in os.environ.get('PASS', '18.55 18.81 19.07 19.33 19.59').split()]
for i, t in enumerate(PASS): put(fx, step(), t, .6, .25 * (i - 2)); put(fx, load(S('paper2')), t - .03, .4, .25 * (i - 2))
put(fx, boom(1.8), 20.95, .55); [put(fx, step(), t, .4, -.3) for t in (21.1, 21.7)]; put(fx, load(S('paper1')), 22.3, .5); put(fx, load(S('paper2')), 23.7, .6); put(fx, boom(2.0, 40), 26.50, .8)
[put(fx, step(), t, g, -.4) for t, g in ((27.5, .5), (28.0, .38), (28.5, .26), (29.0, .15))]; put(fx, breath(.9), 28.8, .25)
put(fx, load(S('paper1')), 30.25, .8); put(fx, load(S('paper2')), 30.5, .7); put(fx, boom(2.4, 38), 30.78, 1.); put(fx, heart(), 31.1, .5)
[put(fx, tick(i % 2 == 0), 31.6 + i * .5, .13, .3) for i in range(9)]; t = T(1.6); put(fx, nm(F(nz(1.6), 'bandpass', 2000, 7000)) * .5, 31.55, .05, fi=.3, fo=.6); put(fx, boom(2.0, 36), 34.25, .6)
whoo = lambda: F(nz(.3), 'bandpass', 400, 2600) * np.hanning(int(.3 * SR)); [put(fx, nm(whoo()), t - .14, .16) for t in (3.05, 17.05, 22.95, 24.25)]
# ---- one room around everything, then the same chain as longday/sound.py
ir = np.stack([F(nz(1.5), 'lowpass', 2600) * np.exp(-T(1.5) * 4.2) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); wet = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mus, fx = wet(mus, .35), wet(fx, .16); sf.write(f'{W}/mus.wav', np.clip(mus * .55, -1, 1), SR); sf.write(f'{W}/fx.wav', np.clip(fx * .6, -1, 1), SR); MV, FV = os.environ.get('MUSV', '1.5'), os.environ.get('FXV', '1.0')
fc = (f'[0:a]aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=3[v][vk][vk2];[1:a]volume={MV},equalizer=f=2800:t=q:w=1.2:g=-4[m0];[m0][vk]sidechaincompress=threshold=0.01:ratio=5:attack=8:release=420[md];[2:a]volume={FV}[f0];[f0][vk2]sidechaincompress=threshold=0.012:ratio=3:attack=5:release=200[fd];'
      '[v]highpass=f=80,acompressor=threshold=0.06:ratio=3:attack=4:release=120:makeup=2.4,equalizer=f=3000:t=q:w=1.5:g=1.5[v2];[md][fd]amix=inputs=2:normalize=0,asplit[bed][bo];[bed][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/voice.wav', '-i', f'{W}/mus.wav', '-i', f'{W}/fx.wav', '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', str(END), f'{W}/mix.wav', '-map', '[bo]', '-ar', '48000', '-t', str(END), f'{W}/bed.wav'], check=True)
v, b = sf.read(f'{W}/voice.wav')[0], sf.read(f'{W}/bed.wav')[0].mean(1); n = min(len(v), len(b)) // 2400; r = lambda x: np.sqrt((x[:n * 2400].reshape(n, 2400) ** 2).mean(1) + 1e-12); rv, rb = r(v * 2.4), r(b); k = rv > .02; q = 20 * np.log10(rv[k] / rb[k]); print(f'voice over bed median {np.median(q):.1f} dB, under 10 dB {100 * (q < 10).mean():.1f}%', 'close at', *[f'{x:.1f}' for x in np.arange(n)[k][q < 10] * .05])
print('bed level per second (dB)', *[round(20 * np.log10(x)) for x in np.sqrt((b[:len(b) // SR * SR].reshape(-1, SR) ** 2).mean(1) + 1e-9)])
