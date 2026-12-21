"""Sound for the "7 seconds" Magnet Mine sequel sample -> reels3/mm7/audio/mix.wav  (21 Dec 2026, real recordings)
python3 reels3/mm7/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "The Tread of War" by Jonathan Shaw CC-BY 3.0 and "Solemn March" by yubatake CC-BY 4.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/mm7/shots.json')))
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
bing = load(os.path.join(REC, 'bing.wav')); clink = load(os.path.join(REC, 'clink.wav')); fire = load(os.path.join(REC, 'fire.ogg'))
mg = load(os.path.join(OGA, 'lmg_fire01.mp3')); wind = load(os.path.join(OGA, 'wind_0.ogg')); step = load(os.path.join(OGA, 'SnowWalk.ogg'))
mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3, 4, 5)]; slam = load(os.path.join(OGA, 'metal_slam_01.ogg'))
wood = load(os.path.join(OGA, 'wood_hits.mp3')); WOOD = [2.31, 3.4, 5.43, 10.66, 12.32]   # single hits inside the CC0 montage
def wh(k): return wood[int((WOOD[k] - 0.02) * SR):int((WOOD[k] + 0.55) * SR)]
forest = load(os.path.join(OGA, 'forest_amb.mp3'))

rng = np.random.default_rng(5)
def hiss(dur, gain=0.2):   # friction igniter burning: bright crackly noise
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); x = np.convolve(x, [1, -0.85], 'same').astype(np.float32); x *= (0.6 + 0.4 * (rng.random(n) > 0.97)).astype(np.float32)
    e = np.minimum(1, np.arange(n) / (0.05 * SR)).astype(np.float32); x = x / (np.abs(x).max() or 1) * e * gain; return np.stack([x, x], 1)
def tone(dur, f, gain):   # ear ring after the blast
    n = int(dur * SR); t = np.arange(n) / SR; x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.1) * gain).astype(np.float32); return np.stack([x, x], 1)
def tick():
    return np.concatenate([clink[:int(0.08 * SR)] * 0.8, np.zeros((int(0.02 * SR), 2), np.float32)])
# wind + engine under the whole thing (louder when the tank is close)
loop(fx, wind, 0, END, 0.12, 0.3)
for i, g in [(0, 0.2), (1, 0.15), (2, 0.16), (3, 0.12), (4, 0.24), (5, 0.2), (6, 0.18)]: loop(fx, eng, B[i], B[i] + DU[i], g, 0.12)
for k in range(5): put(fx, dexp, 4.5 + k * 2.6, 0.14)
# 0 hook: magnets clank onto steel, the cord rips, igniter hisses
put(fx, mh[0], B[0] + 0.45, 1.0); put(fx, slam, B[0] + 0.46, 0.45); put(fx, wh(1), B[0] + 1.25, 0.35); put(fx, hiss(DU[0] - 1.25), B[0] + 1.25, 0.25)
# 1 waiting in the hedge: tracks squeal closer, his breath; cut to the mine
for k in range(int(DU[1] / 0.42)): put(fx, mh[k % 5], B[1] + 0.2 + k * 0.42, 0.05 + 0.08 * k / (DU[1] / 0.42))
# 2 the run: boots, MG bursts cracking past
for k in range(int(DU[2] / 0.24)): put(fx, step, B[2] + 0.05 + k * 0.24, 0.3, length=0.2)
for k in range(3): put(fx, mg, B[2] + 0.1 + k * 0.55, 0.12, length=0.45)
# 3 the red zone appears (low hit), then green (soft chime)
put(fx, dexp, B[3] + 0.2, 0.3); put(fx, bing, B[3] + 1.3, 0.22)
# 4 under the gun: engine right above him; slit view muffled
put(fx, slam, B[4] + 0.2, 0.15)
# 5 the slap + cord + hiss
put(fx, mh[0], B[5] + 0.5, 1.0); put(fx, slam, B[5] + 0.51, 0.45); put(fx, wh(1), B[5] + 1.4, 0.35); put(fx, hiss(DU[5] - 1.4), B[5] + 1.4, 0.25)
# 6 the countdown: a tick on every number, hiss, boots, the dive
put(fx, hiss(DU[6]), B[6], 0.22)
for k in range(7): put(fx, tick(), B[6] + 0.15 + k * (DU[6] - 0.1) / 7, 0.55)
tD = DU[6] - 1.25
for k in range(int(tD / 0.25)): put(fx, step, B[6] + 0.05 + k * 0.25, 0.3, length=0.2)
put(fx, wh(3), B[6] + tD + 0.35, 0.45)
# 7 the blast, then ringing ears and quiet
put(fx, expl, B[7] + 0.1, 1.0); put(fx, dexp, B[7] + 0.12, 0.6); put(fx, tone(3.5, 3400, 0.05), B[7] + 0.3)
for k in range(4): put(fx, mh[(k + 1) % 5], B[7] + 0.9 + k * 0.33, 0.12)   # debris pattering down
bat = load(os.path.join(OGA, 'tread_of_war.mp3'), 3.0, B[6] + 1.0)
f0 = int(0.05 * SR); bat[:f0] *= np.linspace(0, 1, f0)[:, None]; put(mus, bat[:int((B[6] + 0.1) * SR)], 0, 0.36, fade=0.5)
sol = load(os.path.join(OGA, 'solemnmarch.ogg'), 0.0, END - B[7] + 1)
pf = int(0.8 * SR); sol[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, sol, B[7] + 0.6, 0.55, fade=1.8, length=END - B[7] - 0.6)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/mm7/voice_clean.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.42,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.6,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
