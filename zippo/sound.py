"""Sound for the Iwo Jima flame-tank real-footage Short (23 Dec 2026) -> /tmp/zippo/mix.wav
python3 zippo/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "The Tread of War" by Jonathan Shaw CC-BY 3.0 and "Emotional piano loop" by extenz CC0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(ROOT)
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/zippo/shots.json')))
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

rng = np.random.default_rng(7)
def roar(dur, gain):   # flame jet: low rumbling noise with a whoosh attack and crackle
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); y = np.zeros(n, np.float32); a = 0.0
    for k in range(0, n, 4096):   # one-pole low-pass in blocks (brown-ish rumble)
        blk = x[k:k + 4096]; o = np.empty_like(blk)
        for j, v in enumerate(blk): a = a * 0.985 + v * 0.015; o[j] = a
        y[k:k + 4096] = o
    y /= (np.abs(y).max() or 1); hi = np.convolve(x, [1, -0.9], 'same').astype(np.float32); hi /= (np.abs(hi).max() or 1)
    t = np.arange(n) / SR; env = np.minimum(1, t / 0.12) * np.minimum(1, (dur - t) / 0.25)
    z = (y * 0.85 + hi * 0.12 * (0.5 + 0.5 * np.sin(t * 37))) * env * gain; return np.stack([z, z * 0.97], 1).astype(np.float32)
def whoosh(dur, gain):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); x = np.convolve(x, np.ones(9) / 9, 'same').astype(np.float32)
    t = np.arange(n) / SR; env = np.sin(np.pi * t / dur) ** 2; x = x / (np.abs(x).max() or 1) * env * gain; return np.stack([x, x], 1)
pmus = load(os.path.join(OGA, 'piano.mp3')); tread = load(os.path.join(OGA, 'tread_of_war.mp3'))
# music: The Tread of War under the story, emotional piano for the captain's verdict, 2 s fade at the end
put(mus, tread, 0.0, 0.34, fade=1.2, length=B[6] + 0.8)
pf = int(1.0 * SR); pm = pmus[:int((END - B[6] + 0.5) * SR)].copy(); pm[:pf] *= np.linspace(0, 1, pf)[:, None]; put(mus, pm, B[6] - 0.3, 0.5, fade=2.0, length=END - B[6] + 0.3)
# hook: two flame jets
put(fx, roar(1.9, 0.75), 0.0); put(fx, fire, 0.0, 0.35, length=3.6); put(fx, roar(1.9, 0.8), 1.75)
# map + tunnels: low wind, distant guns
loop(fx, wind, B[1], B[2], 0.12); put(fx, dexp, B[1] + 2.3, 0.25); put(fx, dexp, B[1] + 5.0, 0.2)
# shells on the rock: rockets launch, barrage hits
put(fx, can, B[2] + 0.05, 0.55); put(fx, can, B[2] + 0.45, 0.4); put(fx, expl, B[2] + 1.5, 0.6); put(fx, hit, B[2] + 1.9, 0.45); put(fx, dexp, B[2] + 2.3, 0.4)
# 3D swap (6 s): barrel slides out with a scrape, falls; flame gun slides in and locks
d3 = B[4] - B[3]
put(fx, whoosh(1.4, 0.35), B[3] + 0.1 * d3); put(fx, slam, B[3] + 0.42 * d3, 0.5); put(fx, whoosh(1.2, 0.3), B[3] + 0.5 * d3)
put(fx, mh[2], B[3] + 0.8 * d3, 0.6); put(fx, clink, B[3] + 0.8 * d3 + 0.15, 0.4)
# x-ray: soft whoosh + bing as the fuel tanks light; then the real fire
put(fx, whoosh(1.0, 0.3), B[4] + 0.05); put(fx, bing, B[4] + 0.5, 0.25); put(fx, roar(1.8, 0.85), B[4] + 1.9); put(fx, fire, B[4] + 1.9, 0.3, length=1.7)
# Sherman with Marines: engine + tracks
loop(fx, eng, B[5], B[6], 0.32, 0.25)
# finale: wall of fire, burning ridge, the opening jet again
put(fx, roar(2.5, 0.8), B[6]); loop(fx, fire, B[6], END, 0.3, 0.4); put(fx, roar(2.0, 0.7), END - 1.96)
fx[-int(2.0 * SR):] *= np.linspace(1, 0, int(2.0 * SR))[:, None]
tmp = '/tmp/zippo'; os.makedirs(tmp, exist_ok=True)
import wave
def wav(p, a):
    a = np.clip(a, -1, 1); w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype('<i2').tobytes()); w.close()
wav(os.path.join(tmp, 'mus.wav'), mus * 0.9); wav(os.path.join(tmp, 'fx.wav'), fx * 0.7)
voice = os.path.join(REPO, 'previews/witness/zippo/voice.flac')
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.75,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=1.1,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.3f}', OUT], check=True)
print('mix', round(END, 2))
