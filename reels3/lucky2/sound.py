"""Sound for the Lucky Short (Marine Sherman on Iwo Jima) -> reels3/lucky2/audio/mix.wav  (21 Dec 2026, real recordings)
python3 reels3/lucky2/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "The Tread of War" by Jonathan Shaw CC-BY 3.0 and "Solemn March" by yubatake CC-BY 4.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/lucky2/shots.json')))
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

# beds: battle wind + far guns on Iwo Jima (0-4), engine idle under the tank shots
loop(fx, wind, 0, B[5] + 0.3, 0.14, 0.3)
for i, g in [(0, 0.18), (1, 0.14), (3, 0.16), (4, 0.12)]: loop(fx, eng, B[i], B[i] + DU[i], g, 0.15)
for k in range(9): put(fx, dexp, 0.9 + k * 2.1, 0.18)
# 0 the charge: bow MG rakes the sand, shells land, running boots
for k in range(6): put(fx, mg, B[0] + 0.2 + k * 0.7, 0.24, length=0.5)
put(fx, expl, B[0] + 0.35, 0.5); put(fx, expl, B[0] + 1.6, 0.42)
for k in range(int(3.6 / 0.3)): put(fx, step, B[0] + 0.1 + k * 0.3, 0.32, length=0.25)
dexp = load(os.path.join(REC, 'distant_expl.wav'))
put(fx, dexp, B[0] + 3.67, 0.6)   # slow-mo insert on the mine: one deep muffled hit, steps stop
for k in range(3): put(fx, step, B[0] + 3.75 + k * 0.85, 0.18, length=0.35)   # slowed footfalls
# 1 welding the nails on: arc crackle + a fast run of clinks
loop(fx, fire, B[1] + 0.1, B[2] - 0.1, 0.22, 0.2)
for k in range(int((DU[1] - 0.4) / 0.16)): put(fx, clink, B[1] + 0.2 + k * 0.16, 0.18 + 0.1 * (k % 3 == 0))
# 2 the mine: lands on the nails, rattles, slides off, blows up in the sand
put(fx, mh[0], B[2] + 0.5, 0.9); put(fx, mh[3], B[2] + 0.85, 0.5); put(fx, mh[4], B[2] + 1.3, 0.4); put(fx, slam, B[2] + 1.95, 0.35)
put(fx, expl, B[2] + 2.75, 0.75)
# 3 planks slam on, then the track links
for k, at in enumerate((0.25, 0.42, 0.6)): put(fx, wh(k), B[3] + at, 0.9)
t1 = DU[3] * 0.42
for k in range(4): put(fx, mh[k % 3], B[3] + t1 + 0.35 + k * 0.09, 0.55)
put(fx, slam, B[3] + t1 + 0.5, 0.6)
# 4 the rescue: fire roaring on Jeannie, shells and MG, Willhite running
loop(fx, fire, B[4], B[5], 0.4, 0.2)
for at in (0.35, 1.3, 2.2): put(fx, expl, B[4] + at, 0.5)
for k in range(5): put(fx, mg, B[4] + 0.1 + k * 0.85, 0.22, length=0.45)
for k in range(int(DU[4] / 0.32)): put(fx, step, B[4] + 0.2 + k * 0.32, 0.3, length=0.25)
# 5-6 the forest years: birds and leaves; 6 scan + match
loop(fx, forest, B[5], B[7] + 0.4, 0.45, 0.5)
put(fx, bing, B[6] + 0.2, 0.22); put(fx, bing, B[6] + DU[6] * 0.62, 0.5)
# 7 museum: slow footsteps, then quiet
for k in range(5): put(fx, step, B[7] + 0.1 + k * 0.42, 0.25, length=0.3)
put(fx, mh[1], B[7] + 3.1, 0.12)   # his palm on the steel

# music: "The Tread of War" drives the battle; a beat of silence as the war ends; "Solemn March" carries the years and the reunion
bat = load(os.path.join(OGA, 'tread_of_war.mp3'), 3.0, B[5] + 1.0)
f0 = int(0.05 * SR); bat[:f0] *= np.linspace(0, 1, f0)[:, None]; put(mus, bat[:int((B[5] - 0.05) * SR)], 0, 0.5, fade=0.35)
sol = load(os.path.join(OGA, 'solemnmarch.ogg'), 0.0, END - B[5] + 1)
pf = int(0.8 * SR); sol[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, sol, B[5] + 0.4, 0.6, fade=0.6, length=END - B[5])

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/lucky2/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
fc = ('[0:a]aformat=channel_layouts=stereo,asplit=3[v][vk][vk2];[1:a]volume=0.7[m0];[m0][vk]sidechaincompress=threshold=0.02:ratio=10:attack=8:release=380[md];'
      '[2:a]volume=0.9[f0];[f0][vk2]sidechaincompress=threshold=0.03:ratio=3:attack=10:release=250[fd];'
      '[v]acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1.8[v2];'
      '[md][fd][v2]amix=inputs=3:normalize=0:weights=1 1 1,loudnorm=I=-14:TP=-1.5:LRA=9[o]')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', os.path.join(tmp, 'mix.wav')], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
