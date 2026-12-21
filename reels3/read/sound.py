"""Sound for the Rich or Broke reel 1 (Ronald Read, the $8M janitor) -> reels3/read/audio/mix.wav  (21 Dec 2026, real recordings)
python3 reels3/read/sound.py
Music "Emotional piano loop" by extenz (CC0, reels3/sfx_oga); chime synthesized here, steps + wood hits (CC0);
broom/paper/room tone are filtered noise made here. Voice-first mix as in millin/lucky2.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/read/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')

def load(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(start), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    pk = np.abs(a).max() or 1.0; return a / pk
N = int((END + 0.6) * SR); fx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
def put(buf, a, at, gain=1.0, fade=0.01, length=None):
    i = int(at * SR); a = a if length is None else a[:int(length * SR)]
    if i >= N or len(a) == 0: return
    a = a[:N - i].copy(); f = max(1, int(fade * SR)); a[-f:] *= np.linspace(1, 0, min(f, len(a)))[:, None]; buf[i:i + len(a)] += a * gain
def loop(buf, a, t0, t1, gain, fade=0.3):
    n = int((t1 - t0) * SR); rep = np.tile(a, (n // len(a) + 2, 1))[:n].copy(); f = int(fade * SR)
    if f and n > 2 * f: rep[:f] *= np.linspace(0, 1, f)[:, None]; rep[-f:] *= np.linspace(1, 0, f)[:, None]
    put(buf, rep, t0, gain, fade=0.01)

rng = np.random.default_rng(7)
def noise(sec, lo, hi, env):
    """band-limited noise shaped by env(x in 0..1): broom swish, paper rustle, room tone (made here, no licence)"""
    n = int(sec * SR); w = rng.standard_normal(n).astype(np.float32); F = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / SR)
    F[(f < lo) | (f > hi)] = 0; w = np.fft.irfft(F, n).astype(np.float32); w /= np.abs(w).max() or 1; x = np.linspace(0, 1, n, dtype=np.float32)
    w *= env(x); return np.stack([w, w * 0.92], 1)
def chime(f=1320, sec=1.2):
    x = np.arange(int(sec * SR)) / SR; w = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * d) for m, a, d in [(1, 1, 4), (2.76, 0.4, 7), (5.4, 0.15, 11)])
    w = (w * np.minimum(1, x / 0.004)).astype(np.float32); w /= np.abs(w).max(); return np.stack([w, w], 1)
bing = chime(); step = load(os.path.join(OGA, 'SnowWalk.ogg')); wood = load(os.path.join(OGA, 'wood_hits.mp3'))
def wh(t0): return wood[int((t0 - 0.02) * SR):int((t0 + 0.5) * SR)]
# room tone under everything (quiet house)
put(fx, noise(END + 0.5, 60, 900, lambda x: np.ones_like(x)), 0, 0.03)
# 0 hook: broom swishes on a wood floor, slow steps
for k in range(int(DU[0] / 0.75)): put(fx, noise(0.5, 1500, 7000, lambda x: np.sin(np.pi * x) ** 2), B[0] + 0.1 + k * 0.75, 0.22)
for k in range(int(DU[0] / 0.75)): put(fx, step, B[0] + 0.45 + k * 0.75, 0.14, length=0.25)
# 1 map: pin drop
put(fx, wh(2.31), B[1] + 1.0, 0.35)
# 2 coat: cloth rustle, then a small tick on the safety pin push-in
put(fx, noise(0.9, 300, 3000, lambda x: np.sin(np.pi * x)), B[2] + 0.2, 0.12)
put(fx, bing, B[2] + DU[2] * 0.55, 0.06, length=0.4)
# 3 shares: paper sheets landing on the stack (one per ~0.35 s), newspaper rustle
for k in range(int((DU[3] - 0.5) / 0.38)): put(fx, noise(0.18, 800, 6000, lambda x: np.exp(-x * 6)), B[3] + 0.25 + k * 0.38, 0.16)
put(fx, noise(1.2, 400, 4000, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 40))), B[3] + 0.6, 0.1)
# 4 growth: soft rising whoosh under the chart, a bright bing at the top
put(fx, noise(DU[4], 200, 3000, lambda x: x ** 2), B[4], 0.12)
put(fx, bing, B[4] + DU[4] - 0.35, 0.22)
# 5 gift: two soft bings as the bars land
put(fx, bing, B[5] + 1.2, 0.14); put(fx, bing, B[5] + 3.0, 0.14)
# 6 end: one creak of the empty rocking chair
put(fx, wh(3.4), B[6] + 0.4, 0.15)
# music: CC0 "Emotional piano loop" (extenz) the whole way, swells a little for the gift
pn = load(os.path.join(OGA, 'piano.mp3'))
pn = np.tile(pn, (int(END * SR) // len(pn) + 2, 1))[:int((END + 0.5) * SR)].copy(); g = np.ones(len(pn), np.float32) * 0.55
i5 = int(B[5] * SR); g[i5:] = 0.75; f0 = int(0.3 * SR); pn[:f0] *= np.linspace(0, 1, f0)[:, None]; pn *= g[:, None]
put(mus, pn, 0, 1.0, fade=0.6)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/read/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.42,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.6,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
