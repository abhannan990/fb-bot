"""Sound for the Bill Millin reel (piper on Sword Beach) -> reels3/millin/audio/mix.wav  (21 Dec 2026, real recordings)
python3 reels3/millin/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
pipes "Scotland the Brave" USAF Reserve Band pipe band, public domain; CC0 piano). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/millin/shots.json')))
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

import re
TJ = open(os.path.join(ROOT, 'src/timing.js')).read(); WORD = {k: float(v) for k, v in re.findall(r"[\"']([^\"']+)[\"']:\s*([\d.]+)", TJ.split('WORD')[1].split(';')[0])}
expl, dexp = (load(os.path.join(REC, f)) for f in ['explosion.wav', 'distant_expl.wav'])
clink = load(os.path.join(REC, 'clink.wav'))
mg = load(os.path.join(OGA, 'lmg_fire01.mp3')); wind = load(os.path.join(OGA, 'wind_0.ogg')); step = load(os.path.join(OGA, 'SnowWalk.ogg'))
slam = load(os.path.join(OGA, 'metal_slam_01.ogg')); mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3)]
# surf: brown noise, low-passed, swelling every ~6 s (no free CC0 sea recording in the kit)
rng = np.random.default_rng(4); n = N; wn = rng.standard_normal(n).astype(np.float32); br = np.cumsum(wn); br -= np.convolve(br, np.ones(4410) / 4410, 'same'); br /= np.abs(br).max()
tt = np.arange(n) / SR; sw = 0.45 + 0.55 * np.clip(np.sin(2 * np.pi * tt / 6.3) * 0.5 + 0.5, 0, 1) ** 2
k = np.exp(-np.arange(200) / 40.0); k /= k.sum(); hiss = np.convolve(wn, k, 'same') * 0.35
surf = ((br * 0.8 + hiss) * sw).astype(np.float32); surf = np.stack([surf, np.roll(surf, 900)], 1); surf /= np.abs(surf).max()
put(fx, surf, 0, 0.22); loop(fx, wind, 0, END, 0.1, 0.3)
for kk in range(10): put(fx, dexp, 1.3 + kk * 2.3, 0.16)   # the landing all along the coast
# 0 hook: the ramp slams down, men pour out, MG + shells
put(fx, slam, B[0] + 0.3, 0.9); put(fx, mh[0], B[0] + 0.33, 0.5)
for kk in range(10): put(fx, step, B[0] + 0.6 + kk * 0.28, 0.3, length=0.22)
for kk in range(5): put(fx, mg, B[0] + 0.4 + kk * 0.9, 0.2, length=0.5)
put(fx, expl, B[0] + 0.15, 0.55); put(fx, expl, B[0] + 2.1, 0.22)
# 1 rule: a shell lands as he marches out
put(fx, expl, B[1] + 0.8, 0.32); put(fx, mg, B[1] + 1.4, 0.16, length=0.6)
# 2 Lovat: battle further off so the line is clear
put(fx, dexp, B[2] + 0.5, 0.3)
# 3 the march: shells, tracers, men diving
for at in (0.5, 1.7, 2.6, 4.4): put(fx, expl, B[3] + at, 0.32)
for kk in range(6): put(fx, mg, B[3] + 0.2 + kk * 0.95, 0.2, length=0.5)
# 4 sniper: bolt clicks, breath of wind
put(fx, clink, B[4] + 0.6, 0.5); put(fx, clink, B[4] + 0.75, 0.4); put(fx, mh[2], B[4] + 1.45, 0.12)
# music: the pipes start on "Only bagpipes" and play on through the battle (Scotland the Brave, USAF pipe band, public domain);
# under the sniper they drop far away; at "Today" they come back softly with a CC0 piano for the statue
t0 = WORD.get('only@l1', 3.6) - 0.15
pipes = load(os.path.join(OGA, 'scotland_brave_usaf.oga'), 5.0, END + 1)
env = np.ones(len(pipes), np.float32); ts = np.arange(len(pipes)) / SR + t0
env *= np.interp(ts, [t0, t0 + 0.25], [0, 1]); env *= np.interp(ts, [B[4] - 0.1, B[4] + 0.4, B[5] - 0.2, B[5] + 0.1, B[6] - 0.2, B[6] + 0.4], [1, 0.35, 0.35, 1, 1, 0.45])
put(mus, pipes * env[:, None], t0, 0.75, fade=0.6, length=END - t0)
pno = load(os.path.join(OGA, 'piano.mp3'), 0.0, END - B[6] + 1); pf = int(0.6 * SR); pno[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, pno, B[6] + 0.2, 0.35, fade=0.6, length=END - B[6])

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/millin/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice). Bed sits ~15 dB under the voice while he talks:
# music low + hard sidechain duck + a 2-4 kHz dip (where words live), fx ducked too; voice compressed and lifted.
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
