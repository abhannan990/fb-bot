"""Sound for the Cobra King Short -> reels3/cobra/audio/mix.wav  (20 Dec 2026 rebuild: real recordings, not synth)
python3 reels3/cobra/sound.py
Recordings: vb/sfx_rec (tank engine, cannon fire/hit, explosions, bing) + reels3/sfx_oga (MG, metal hits, wind, snow steps,
battle music "Battle in the winter" CC-BY 3.0, CC0 piano). Credits in those folders' CREDITS.txt.
Music builds through the dash, cuts to silence + wind on "Then the tank was forgotten", piano carries the twist.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/cobra/shots.json')))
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

eng, can, hit, expl, dexp = (load(os.path.join(REC, f)) for f in ['engine_heavy.wav', 'cannon_fire.ogg', 'cannon_hit.ogg', 'explosion.wav', 'distant_expl.wav'])
bing = load(os.path.join(REC, 'bing.wav')); mg = load(os.path.join(OGA, 'lmg_fire01.mp3')); wind = load(os.path.join(OGA, 'wind_0.ogg')); step = load(os.path.join(OGA, 'SnowWalk.ogg'))
mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3)]; slam = load(os.path.join(OGA, 'metal_slam_01.ogg'))

# beds: engine while the Jumbo is on screen, winter wind under the Ardennes beats
for i, g in [(0, 0.34), (2, 0.16), (3, 0.34), (4, 0.18), (5, 0.12)]: loop(fx, eng, B[i], B[i] + DU[i], g, 0.15)
loop(fx, wind, 0, B[6] + 0.6, 0.12, 0.4); loop(fx, wind, B[6], B[7], 0.16, 0.3)
# 0 dash: two 75 mm shots, MG bursts, two hits in the trees
for f in (0.12, 2.1): put(fx, can, B[0] + f, 0.95)
for k in range(5): put(fx, mg, B[0] + 0.4 + k * 0.62, 0.22, length=0.5)
put(fx, expl, B[0] + 0.55, 0.55); put(fx, expl, B[0] + 2.5, 0.45)
# 1 surrounded: distant German guns
put(fx, dexp, B[1] + 0.3, 0.5); put(fx, dexp, B[1] + 1.6, 0.4)
# 2 the plate drops onto the Jumbo
put(fx, slam, B[2] + 0.88, 0.8); put(fx, mh[0], B[2] + 0.95, 0.5)
# 3 Boggess, all guns firing
for f in (0.6, 1.9): put(fx, can, B[3] + f, 0.95)
for k in range(5): put(fx, mg, B[3] + 0.1 + k * 0.55, 0.26, length=0.45)
put(fx, expl, B[3] + 0.85, 0.55); put(fx, expl, B[3] + 2.15, 0.45)
# 4 shots bounce off: shot, clang, ricochet
put(fx, can, B[4] + 0.75, 0.35); put(fx, hit, B[4] + 1.13, 0.6); put(fx, mh[1], B[4] + 1.14, 0.9); put(fx, mh[2], B[4] + 1.86, 0.7)
# 5 footsteps in snow, then quiet for the handshake
for k in range(5): put(fx, step, B[5] + 0.15 + k * 0.48, 0.5)
# 7 serial number scan + match
put(fx, bing, B[7] + 0.15, 0.25); put(fx, bing, B[7] + DU[7] * 0.38, 0.5)

# music: battle theme up to the twist, 0.4 s of nothing, then piano
bat = load(os.path.join(OGA, 'winter.ogg'), 20.0, B[6] + 1.0)
bat[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]; put(mus, bat[:int((B[6] - 0.05) * SR)], 0, 0.5, fade=0.25)
pia = load(os.path.join(OGA, 'piano.mp3'))
pf = int(0.6 * SR); pia[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, np.tile(pia, (2, 1)), B[6] + 0.35, 0.55, fade=0.6, length=END - B[6] + 0.2)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/cobra/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
fc = ('[0:a]aformat=channel_layouts=stereo,asplit=3[v][vk][vk2];[1:a]volume=0.7[m0];[m0][vk]sidechaincompress=threshold=0.02:ratio=10:attack=8:release=380[md];'
      '[2:a]volume=0.9[f0];[f0][vk2]sidechaincompress=threshold=0.03:ratio=3:attack=10:release=250[fd];'
      '[v]acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1.8[v2];'
      '[md][fd][v2]amix=inputs=3:normalize=0:weights=1 1 1,loudnorm=I=-14:TP=-1.5:LRA=9[o]')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', os.path.join(tmp, 'mix.wav')], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
