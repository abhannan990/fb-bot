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

# v3 (7 beats): hook nails / charge / danger on a plain tank / welding / mine can't stick / it worked / reunion
loop(fx, wind, 0, B[6] + 0.3, 0.14, 0.3)
for i, g in [(0, 0.12), (2, 0.16), (3, 0.12), (4, 0.12), (5, 0.3)]: loop(fx, eng, B[i], B[i] + DU[i], g, 0.15)
for k in range(11): put(fx, dexp, 0.9 + k * 2.2, 0.16)
# 0 hook: gliding over the nail points; metal ticks, one heavy settle as we rise
for k in range(6): put(fx, mh[k % 5], B[0] + 0.2 + k * 0.35, 0.1)
put(fx, slam, B[0] + 2.45, 0.35)
# 1 the charge: MG rakes the sand, shells, boots; slow-mo insert on the mine at C0[1]
for k in range(7): put(fx, mg, B[1] + 0.2 + k * 0.7, 0.12, length=0.5)
put(fx, expl, B[1] + 0.35, 0.28); put(fx, expl, B[1] + 1.6, 0.24)
for k in range(int(5.3 / 0.3)): put(fx, step, B[1] + 0.1 + k * 0.3, 0.3, length=0.25)
put(fx, dexp, B[1] + 5.4, 0.6)
for k in range(2): put(fx, step, B[1] + 5.5 + k * 0.7, 0.18, length=0.35)
# 2 danger: the mine clamps flat on bare steel (hard clank), a beat, then it blows
put(fx, mh[0], B[2] + 0.45, 1.0); put(fx, slam, B[2] + 0.47, 0.5); put(fx, expl, B[2] + DU[2] - 0.55, 0.5)
# 3 welding the nails on
loop(fx, fire, B[3] + 0.1, B[4] - 0.1, 0.22, 0.2)
for k in range(int((DU[3] - 0.4) / 0.16)): put(fx, clink, B[3] + 0.2 + k * 0.16, 0.12 + 0.06 * (k % 3 == 0))
# 4 the mine lands on the nails, rattles, slides off, blows up in the sand
put(fx, mh[0], B[4] + 0.5, 0.9); put(fx, mh[3], B[4] + 0.95, 0.5); put(fx, mh[4], B[4] + 1.6, 0.4); put(fx, mh[2], B[4] + 2.3, 0.3); put(fx, slam, B[4] + 3.0, 0.35)
put(fx, expl, B[4] + 3.9, 0.4)
# 5 it worked: Lucky rolls out of the smoke
put(fx, dexp, B[5] + 0.1, 0.22); put(fx, can, B[5] + 1.2, 0.2)
# 6 museum: slow footsteps, then his palm on the steel
for k in range(9): put(fx, step, B[6] + 0.1 + k * 0.46, 0.22, length=0.3)
put(fx, mh[1], B[6] + 4.75, 0.12)
bat = load(os.path.join(OGA, 'tread_of_war.mp3'), 3.0, B[6] + 1.0)
f0 = int(0.05 * SR); bat[:f0] *= np.linspace(0, 1, f0)[:, None]; put(mus, bat[:int((B[6] - 0.05) * SR)], 0, 0.5, fade=0.35)
sol = load(os.path.join(OGA, 'solemnmarch.ogg'), 0.0, END - B[6] + 1)
pf = int(0.8 * SR); sol[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, sol, B[6] + 0.2, 0.6, fade=0.6, length=END - B[6])

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/lucky2/voice.flac')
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
